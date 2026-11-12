from madmom.features.beats import RNNBeatProcessor, DBNBeatTrackingProcessor
from madmom.features.tempo import TempoEstimationProcessor
from src.audio_loader import Audio

import numpy as np
import aubio

class TBAnalysis:
    def __init__(self, bpm: float, beats: np.ndarray, offset: float, method: str):
        self.bpm = bpm
        self.beats = beats
        self.offset = offset
        self.method = method
    
    def __repr__(self):
        return f"TBAnalysis(bpm={self.bpm}, beats={len(self.beats)}, offset={self.offset}ms, method={self.method})"

def mme(audio: Audio) -> TBAnalysis:
    act = RNNBeatProcessor()(str(audio.path))

    tempo = TempoEstimationProcessor(fps=100)(act)
    bpm = float(tempo[np.argmax(tempo[:,1]), 0])

    beats = DBNBeatTrackingProcessor(fps=100)(act)
    
    return TBAnalysis(bpm, beats, 0, "madmom")

def aube(audio, hop=512, window=1024) -> TBAnalysis:
    pass