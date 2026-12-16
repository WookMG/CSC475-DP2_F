from src.audio_loader import Audio
from pathlib import Path
import json

CHROMAPPER_VER = "0.13.892"
MAP_VER = "2.1.0"

def create_info(audio: Path, name, sub_name, author, creator, bpm) -> dict:
    return {
        "_version" : MAP_VER,
        "_songName" : name,
        "_songSubName" : sub_name,
        "_songAuthorName" : author,
        "_levelAuthorName" : creator,
        "_beatsPerMinute" : bpm,
        "_songTimeOffset" : 0,
        "_shuffle" : 0,
        "_shufflePeriod" : 0,
        "_previewStartTime" : 12,
        "_previewDuration" : 10,
        "_songFilename" : audio.name,
        "_coverImageFilename" : "cover.png",
        "_environmentName" : "DefaultEnvironment",
        "_allDirectionsEnvironmentName" : "GlassDesertEnvironment",
        "_environmentNames" : [
            "DefaultEnvironment"
        ],
        "_colorSchemes" : [
        ],
        "_difficultyBeatmapSets" : [
        ],
        "_customData" : {
            "_editors" : {
            "_lastEditedBy" : "ChroMapper",
            "ChroMapper" : {
                "version" : CHROMAPPER_VER
            }
            }
        }
    }

def create_dat(audio: Audio, properties: dict, out: str):
    path = Path(audio.path)
    info = create_info(
        path,
        name=properties.get("name") or path.stem,
        sub_name=properties.get("sub_name", ""),
        author=properties.get("author", ""),
        creator=properties.get("creator", ""),
        bpm=properties.get("bpm", "120"))

    f = Path(out) / "info.dat"
    with open(f, mode='w', encoding='utf-8') as file:
        json.dump(info, file, indent=2)
