from pathlib import Path
from src.audio_loader import Audio
from src import ogg_converter, wip_dat

def create_wip(audio: Audio, offset, properties: dict, out_path):
    name = properties.get("name") or Path(audio.path).stem
    out_path = Path(out_path) / name  
    out_path.mkdir(parents=True, exist_ok=True)

    ogg_audio = ogg_converter.convert_audio_ogg(audio, offset)
    audio_path = out_path / Path(ogg_audio.path).name
    ogg_converter.write_ogg(ogg_audio, audio_path)

    wip_dat.create_dat(ogg_audio, properties, out_path)