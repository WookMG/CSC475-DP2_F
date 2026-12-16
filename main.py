from argparse import ArgumentParser
from pathlib import Path
from src import audio_loader, tempo_beat_estimation, beat_saber, gui

import warnings

DEFAULT_OUT_PATH = 'C:/Users/Martin Arano/Documents/BSManager/BSInstances/1.40.8/Beat Saber_Data/CSC475WIPs'

def main(args):

    if args.g:
        gui.run()
    else:
        if args.path is None: return
        print(f"Loading and analysing {Path(args.path).name}")

        audio = audio_loader.load_audio(args.path)
        tbe = tempo_beat_estimation.estimate_method(args.method, audio)

        print(f"Estimated BPM = {tbe.raw_bpm:.2f}, rounded to {tbe.rounded_bpm}. Computed Offset = {tbe.grid_offset * 1000:.2f}ms")

        print(f"\nCreating WIP folder and metadata at {Path(args.out_path) / Path(args.path).stem}")
        properties = {"bpm": tbe.rounded_bpm}
        beat_saber.create_wip(audio, tbe.grid_offset, properties, args.out_path)
        
        print(f"Finished creating WIP folder")

if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--path', '-p', type=str)
    parser.add_argument('--out_path', type=str, default=DEFAULT_OUT_PATH)
    parser.add_argument('--g', action="store_true")
    parser.add_argument('--method', '-m', type=str, default='madmom', choices=['madmom', 'librosa', 'stem'])

    args = parser.parse_args()

    warnings.filterwarnings("ignore", module="madmom.*") #madmom cries about deprication in warnings
    
    main(args)
    