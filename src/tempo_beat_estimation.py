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
    act = RNNBeatProcessor()(str(audio.path))

    tempo = TempoEstimationProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    bpm = float(tempo[np.argmax(tempo[:,1]), 0])

    beats = DBNBeatTrackingProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    
    return TBEstimate(bpm, beats, compute_offset(beats), "madmom")

def lbr_e(audio: Audio) -> TBEstimate:
    tempo, beats = librosa.beat.beat_track(y=audio.samples, sr=audio.srate, units="time")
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

    X = np.abs(np.fft.rfft(oss_frames * np.hamming(oss_win), axis=1))
    Lp = np.log(1 + 1000.0 * X)

    dX = np.diff(X, axis=0)
    dLp = np.diff(Lp, axis = 0)
    flux = np.sum(dLp[:, 1:] * (dX[:, 1:] > 0), axis=1)
    flux = np.concatenate([[0,0], flux])

    cutoff = 2*MAX_BPM/60 # in the paper its 7hz
    fir = scipy.signal.firwin(15, cutoff=cutoff, window="hamming", fs=fs)
    oss = scipy.signal.lfilter(fir, 1.0, flux)

    # Beat Period Detection
    acc_frames = np.lib.stride_tricks.sliding_window_view(oss, auto_corr_win)[::hop]
    
    c = 0.5
    dft_oss = np.abs(np.fft.rfft(acc_frames, n=auto_corr_win*2, axis=1)) ** c
    Am = np.fft.irfft(dft_oss, n=auto_corr_win*2, axis=1)[:, :auto_corr_win]
    
    t = np.arange(max_lag+1)
    eac = Am[:, t] + Am[:, 2*t] + Am[:, 4*t]

    cands = []
    for row in eac:
        seg = row[min_lag:max_lag+1]
        i, _ = scipy.signal.find_peaks(seg)
        i = i[np.argsort(seg[i])[::-1][:10]]
        cands.append(i+min_lag)

    def pulse_scores(oss_win, P):
        win = len(oss_win)
        offset = []
        weight = []
        for v, w in ((1.0, 1.0), (1.5, 0.5), (2.0, 0.5)):
            for B in range(4):
                offset.append(int(round(v*B*P)))
                weight.append(w)
        offset = np.array(offset)
        weight = np.array(weight)

        phi = np.arange(P)
        i = phi[:, None] + offset[None, :]
        val = np.where(i < win, oss_win[np.minimum(i, win-1)], 0.0)
        rho = (val * weight).sum(axis=1)
        return rho.max(), rho.var(), np.argmax(rho)

    def best_lag(oss_win, cand):
        scores = [pulse_scores(oss_win, int(P)) for P in cand]
        sc = np.array([s[:2] for s in scores])
        sc = sc/np.maximum(sc.sum(axis=0), 1e-12)

        total = sc.sum(axis=1)
        best = np.argmax(total)
        return int(cand[best]), scores[best][2]

    results = [(i, *best_lag(w, cand)) for i, (w, cand) in enumerate(zip(acc_frames, cands)) if len(cand)]
    L = [P for _,P,_ in results]

    # Accumulation and overall estimate
    def gaus_accumulate(L, sigma=10.0):
        x = np.arange(max_lag+1)
        G = np.zeros(max_lag+1)
        for m in L:
            G += 1/(sigma*np.sqrt(2*np.pi)) * np.exp(-(x-m)**2/(2*sigma**2)) 
        return G
    
    L = int(np.argmax(gaus_accumulate(L)))
    bpm = 60*fs / L
    
    # Beat Tracking
    period = 60*fs / bpm

    ang = []
    for i,P,phi in results:
        if abs(P-L) <= 0.05*L and i*hop < 30*fs:
            ang.append(2*np.pi*((i*hop + phi)%period) / period)

    if not ang:
        return TBEstimate(bpm, np.array([]), 0.0, "stem")
    
    ang = np.angle(np.mean(np.exp(1j * np.array(ang))))
    phase = (ang%(2*np.pi)) * period / (2*np.pi)

    k = np.arange(0, int((len(oss)-phase)/period))
    beat_i = phase + k*period
    beats = (beat_i - 7) / fs + (oss_win/2) / audio.srate

    return TBEstimate(bpm, beats, compute_offset(beats), "stem")

def compute_offset(beats: np.ndarray) -> float:
    if len(beats) < 2:
        return 0.0
    
    period = np.median(np.diff(beats))

    steps = np.round(np.diff(beats) / period)
    n = np.concatenate([[0], np.cumsum(steps)])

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