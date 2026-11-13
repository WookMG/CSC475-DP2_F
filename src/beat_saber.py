from pathlib import Path
from src.audio_loader import Audio
from src.tempo_beat_estimation import TBEstimate
from src import ogg_converter, wip_dat

def create_wip(args, audio: Audio, tbe: TBEstimate):
    out_path = Path(args.out_path) / Path(audio.path).stem   
    out_path.mkdir(parents=True, exist_ok=True)

    ogg_audio = ogg_converter.convert_audio_ogg(audio, tbe.offset)
    audio_path = out_path / Path(ogg_audio.path).name
    ogg_converter.write_ogg(ogg_audio, audio_path)

    wip_dat.create_dat(ogg_audio, tbe.bpm, out_path)