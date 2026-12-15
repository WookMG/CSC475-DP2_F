from pathlib import Path
from src.audio_loader import Audio

import librosa
import numpy as np
import soundfile

def convert_audio_ogg(audio: Audio, offset: float) ->  Audio:
    (x,sr) = librosa.load(audio.path, sr=audio.srate, mono=False)
    shift = round(offset * sr)
    
    # add silence
    # if stereo/multi channel, transpose
    
    if shift >= 0:
        pad = (shift, 0) if x.ndim == 1 else ((0, 0), (shift, 0))
        x = np.pad(x, pad, mode="constant")
    else:
        x = x[..., -shift:]
    
    if x.ndim > 1:
        x = np.ascontiguousarray(x.T)

    audio_path = Path(audio.path).stem + ".ogg"
    return Audio(x, sr, audio_path)

def write_ogg(audio: Audio, path: Path, block=4096):
    # soundfile.write crashes when trying to write to ogg when there are more than 2^21 samples
    # so write in chunks to avoid crash
    channels = audio.samples.shape[1] if audio.samples.ndim == 2 else 1
    with soundfile.SoundFile(path, mode="w", samplerate=audio.srate, channels=channels, format="OGG", subtype="VORBIS") as file:
        for i in range(0, len(audio.samples), block):
            file.write(audio.samples[i:i + block])
