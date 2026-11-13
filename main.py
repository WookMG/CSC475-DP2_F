from argparse import ArgumentParser
from pathlib import Path
from src import audio_loader, tempo_beat_estimation, beat_saber

import warnings

DEFAULT_OUT_PATH = 'C:/Users/Martin Arano/Documents/BSManager/BSInstances/1.40.8/Beat Saber_Data/CSC475WIPs'

def main(args):
    print(f"Loading and analysing {Path(args.path).name}")

    audio = audio_loader.load_audio(args.path)
    tbe = tempo_beat_estimation.estimate_method("madmom", audio)

    print(f"Estimated BPM = {tbe.bpm}, rounded to {round(tbe.bpm)}. Computed Offset = {tbe.offset * 1000}ms\n")
    tbe.bpm = round(tbe.bpm)

    print(f"Creating WIP folder and metadata at {args.out_path + Path(args.path).name}")
    beat_saber.create_wip(args, audio, tbe)

    print(f"Finished creating WIP folder")

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--path', '-p', type=str, required=True)
    parser.add_argument('--out_path', type=str, default=DEFAULT_OUT_PATH)

    args = parser.parse_args()

    warnings.filterwarnings("ignore", module="madmom.*") #madmom cries about deprication in warnings
    
    main(args)
    