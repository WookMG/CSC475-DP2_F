from madmom.features.beats import RNNBeatProcessor, DBNBeatTrackingProcessor
from madmom.features.tempo import TempoEstimationProcessor
from src.audio_loader import Audio

import numpy as np
import librosa

MIN_BPM = 50
MAX_BPM = 300
FPS = 100

class TBEstimate:
    def __init__(self, bpm: float, beats: np.ndarray, offset: float, method: str):
        self.bpm = bpm
        self.beats = beats
        self.offset = offset
        self.method = method
    
    def __repr__(self):
        return f"TBAnalysis(bpm={self.bpm}, beats={len(self.beats)}, offset={self.offset}ms, method={self.method})"

def mm_e(audio: Audio) -> TBEstimate:
    act = RNNBeatProcessor()(str(audio.path))

    tempo = TempoEstimationProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    bpm = float(tempo[np.argmax(tempo[:,1]), 0])

    beats = DBNBeatTrackingProcessor(min_bpm=MIN_BPM, max_bpm=MAX_BPM, fps=FPS)(act)
    
    return TBEstimate(bpm, beats, compute_offset(bpm, beats), "madmom")

def lbr_e(audio: Audio) -> TBEstimate:
    tempo, beats = librosa.beat.beat_track(y=audio.samples, sr=audio.srate)
    bpm = tempo[0]

    return TBEstimate(bpm, beats, compute_offset(bpm, beats), "librosa")

def stem_e(audio: Audio) -> TBEstimate:
    window = 1024
    hop = 128
    oss = librosa.onset.onset_strength(y=audio.samples, sr=audio.srate, win_length=window, hop_length=hop)

def compute_offset(bpm: float, beats: np.ndarray) -> float:
    if len(beats) < 2:
        return 0.0
    
    period = np.median(np.diff(beats))

    steps = np.round(np.diff(beats) / period)
    n = np.concatenate([[0], np.cumsum(steps)])

    period, phase = np.polyfit(n, beats, 1)
    return float((-phase)%period)

def estimate_method(method: str, audio: Audio) -> TBEstimate:
    match method:
        case "madmom": return mm_e(audio)
        case "librosa": return lbr_e(audio)
        case "stem": return stem_e()