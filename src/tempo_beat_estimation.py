from madmom.features.beats import RNNBeatProcessor, DBNBeatTrackingProcessor
from madmom.features.tempo import TempoEstimationProcessor
from src.audio_loader import Audio

import scipy.signal
import numpy as np
import librosa
import scipy

MIN_BPM = 50
MAX_BPM = 300
FPS = 100

class TBEstimate:
    def __init__(self, bpm: float, beats: np.ndarray, offset: float, method: str):
        self.beats = beats
        self.raw_bpm = bpm
        self.raw_offset = float(offset)
        self.rounded_bpm = int(round(self.raw_bpm))
        self.grid_offset = compute_grid_offset(self.beats, self.rounded_bpm)
        self.method = method

def mm_e(audio: Audio) -> TBEstimate:
    # pretrained rnn (recurrent neuralnetwork)
    # reads spectrogram features and outputs how likely each moment is to be a beat
    # used in tempo estimation to find how often each moment is repeated using a comb filter
    # used in beat tracking estimation with the HMM to pick beat times
    act = RNNBeatProcessor()(str(audio.path))

    # returned is several tempo candidates sorted by strength [bpm, strength], pick strongest one
    tempo = TempoEstimationProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    bpm = float(tempo[0, 0])

    # returned is an array of positions of beats in seconds
    beats = DBNBeatTrackingProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    
    return TBEstimate(bpm, beats, compute_offset(beats), "madmom")

def lbr_e(audio: Audio) -> TBEstimate:
    # computes onset strength
    # gets tempo using auto corr weighted towards 120bpm
    # gets beat tracking with dynamic programming to pick beats approximately consistent with estimated tempo
    tempo, beats = librosa.beat.beat_track(y=audio.samples, sr=audio.srate, units="time")
    # since we force mono on audio returned array only has 1 element being the tempo
    bpm = tempo[0]

    return TBEstimate(bpm, beats, compute_offset(beats), "librosa")

def stem_e(audio: Audio) -> TBEstimate:
    oss_win = 1024
    auto_corr_win = 2048
    hop = 128
    fs = audio.srate/hop

    min_lag = int(np.floor(60 * fs / MAX_BPM))
    max_lag = int(np.floor(60 * fs / MIN_BPM)) + 1

    # OSS
    oss_frames = np.lib.stride_tricks.sliding_window_view(audio.samples, oss_win)[::hop]

    # magnitude spectrum with DFF on frames * hamming
    # returned arrays have frame n on axis 0 and freq bin k on axis 1
    X = np.abs(np.fft.rfft(oss_frames * np.hamming(oss_win), axis=1))
    Lp = np.log(1 + 1000.0 * X)

    # spectrul flux
    dX = np.diff(X, axis=0)
    dLp = np.diff(Lp, axis=0)
    flux = np.sum(dLp[:, 1:] * (dX[:, 1:] > 0), axis=1) #[:, 1:] = drop bin 0
    flux = np.concatenate([[0,0], flux])

    # low-pass filter
    # papers max BPM was 210 resulting in 7hz, here it is 10hz
    # filter order + 1 = 15
    cutoff = 2*MAX_BPM/60 
    fir = scipy.signal.firwin(15, cutoff=cutoff, window="hamming", fs=fs)
    oss = scipy.signal.lfilter(fir, 1.0, flux)

    # Beat Period Detection
    acc_frames = np.lib.stride_tricks.sliding_window_view(oss, auto_corr_win)[::hop]
    
    c = 0.5
    dft_oss = np.abs(np.fft.rfft(acc_frames, n=auto_corr_win*2, axis=1)) ** c
    # returned array has window n on axis 0 and lag t on axis 1
    Am = np.fft.irfft(dft_oss, n=auto_corr_win*2, axis=1)[:, :auto_corr_win]
    
    #enhanced auto corr by summing every lag t with lag 2t and 4t since real beats line up
    t = np.arange(max_lag+1)
    eac = Am[:, t] + Am[:, 2*t] + Am[:, 4*t]

    # top 10 peaks from each window in eac extracted for scoring
    cands = []
    for row in eac:
        seg = row[min_lag:max_lag+1]
        i, _ = scipy.signal.find_peaks(seg)
        i = i[np.argsort(seg[i], descending=True)[:10]]
        cands.append(i+min_lag) # i + minlag = window n

    #Scoring peaks using pulse trains
    def pulse_scores(acc_frame, P):
        offsets = []
        weights = []
        for v, weight in ((1.0, 1.0), (1.5, 0.5), (2.0, 0.5)):
            for B in range(4):
                offsets.append(int(round(v*B*P)))
                weights.append(weight)
        offsets = np.array(offsets)
        weights = np.array(weights)

        phases = np.arange(P)
        positions = phases[:, None] + offsets[None, :]
        onset_values = np.where(positions < len(acc_frame), acc_frame[np.minimum(positions, len(acc_frame)-1)], 0.0)
        phase_scores = (onset_values * weights).sum(axis=1)
        return phase_scores.max(), phase_scores.var(), np.argmax(phase_scores)

    def best_lag(acc_frame, cand_lags):
        results_per_lag = [pulse_scores(acc_frame, int(P)) for P in cand_lags]
        score_table = np.array([r[:2] for r in results_per_lag])
        score_table = score_table/np.maximum(score_table.sum(axis=0), 1e-12)

        total = score_table.sum(axis=1)
        best = np.argmax(total)
        return int(cand_lags[best]), results_per_lag[best][2]

    results = [(n, *best_lag(acc_frame, cand_lags)) for n, (acc_frame, cand_lags) in enumerate(zip(acc_frames, cands)) if len(cand_lags)]
    best_lags = [t for _,t,_ in results]

    # Accumulation and overall estimate
    def gaus_accumulate(best_lags, sigma=10.0):
        x = np.arange(max_lag+1)
        G = np.zeros(max_lag+1)
        for l in best_lags:
            G += 1/(sigma*np.sqrt(2*np.pi)) * np.exp(-(x-l)**2/(2*sigma**2)) 
        return G
    
    L = int(np.argmax(gaus_accumulate(best_lags)))
    bpm = 60*fs / L
    
    # Beat Tracking
    period = 60*fs / bpm

    best_score = -1.0
    # check 100 beat grids in a 2% area for each sample
    for p in np.linspace(0.98*period, 1.02*period, 101):
        for ph in np.arange(0, p):
            grid = np.arange(ph, len(oss)-1, p)
            idx = np.round(grid).astype(int)
            score = oss[idx].mean()  
            if score > best_score:
                best_score = score
                best_period = p
                phase = ph
    
    # creating winning beat grid, k = beat number
    bpm = 60*fs / best_period
    k = np.arange(0, int(np.ceil((len(oss)-phase)/best_period)))
    beat_i = phase + k*best_period

    # convert samples back to seconds and undo lowpass filter delay
    beats = (beat_i - 7) / fs + (oss_win/2) / audio.srate
    beats = beats[beats >= 0]

    return TBEstimate(bpm, beats, compute_offset(beats), "stem")

# unused, raw offset
def compute_offset(beats: np.ndarray) -> float:
    if len(beats) < 2:
        return 0.0
    
    period = np.median(np.diff(beats))

    steps = np.round(np.diff(beats) / period)
    n = np.concatenate([[0], np.cumsum(steps)])

    # least squares fit of beats, phase = time of beat 0
    period, phase = np.polyfit(n, beats, 1)
    return float((-phase)%period)

def compute_grid_offset(beats: np.ndarray, bpm: int) -> float:
    if len(beats) < 2 or bpm <= 0:
        return 0.0

    period = 60.0 / bpm

    early_beats = beats[beats <= beats[0] + 30]
    phase_angles = 2 * np.pi * early_beats / period
    phase = np.angle(np.mean(np.exp(1j * phase_angles)))
    phase = (phase % (2 * np.pi)) * period / (2 * np.pi)

    return float((-phase)%period)

def estimate_method(method: str, audio: Audio) -> TBEstimate:
    match method:
        case "madmom": return mm_e(audio)
        case "librosa": return lbr_e(audio)
        case "stem": return stem_e(audio)