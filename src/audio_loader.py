from pathlib import Path

import librosa
import numpy as np

SUPPORTED = {".mp3", ".wav", ".ogg", ".flac"}

class Audio:
    def __init__(self, samples: np.ndarray, srate: int, path: str):
        self.samples = samples
        self.srate = srate
        self.path = path
    
    def duration(self) -> float:
        return len(self.samples) / self.srate
    
    def __repr__(self):
        return f"Audio(sr={self.srate}, path={self.path})"
    
def load_audio(path, srate=44100) -> Audio:
    path = Path(path)
    
    if not path.is_file():
        raise FileNotFoundError(path)
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported Audio File: {path.suffix}")
    
    (x,srate) = librosa.load(path, sr=srate, mono=True)
    if x.size == 0:
        raise ValueError(f"No audio data in {path}")
    return Audio(samples=x, srate=srate, path=path)