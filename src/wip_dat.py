from src.audio_loader import Audio
from pathlib import Path
import json

CHROMAPPER_VER = "0.13.892"

def create_info(audio: Path, bpm: float) -> dict:
    return {
        "_version" : "2.1.0",
        "_songName" : audio.stem,
        "_songSubName" : "",
        "_songAuthorName" : "",
        "_levelAuthorName" : "",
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

def create_dat(audio: Audio, bpm: float, out: str):
    info = create_info(Path(audio.path), bpm)

    f = Path(out) / "info.dat"
    print(f)
    with open(f, mode='w', encoding='utf-8') as file:
        json.dump(info, file, indent=2)
