from src.audio_loader import load_audio
from src.tempo_beat_estimation import estimate_method
from pathlib import Path
from argparse import ArgumentParser
from collections import defaultdict

import warnings
import csv

AUDIO_SUFFIX = [".mp3", ".wav", ".ogg", ".flac"]
METHODS = ["madmom", "librosa", "stem"]
TOL = 0.04

def acc1(ref, est, tol=TOL):
    return abs(est-ref) <= tol*ref

def acc2(ref, est, tol=TOL):
    return any(abs(est - f*ref) <= tol*f*ref for f in (1,2,3,1/2,1/3))

def main(args):

    audio_path = args.path + '/audio'
    ann_path = args.path + '/annotations/tempo'

    audio_files = sorted(p for p in Path(audio_path).iterdir() if p.suffix.lower() in AUDIO_SUFFIX)
    if args.max_audios != 0:
        audio_files = audio_files[:args.max_audios]

    rows = []
    for i, afile in enumerate(audio_files, 1):
        ann = Path(ann_path) / (afile.stem + ".bpm")
        if not ann.exists():
            print(f"Skipped {afile.stem}: NO ANNOTATION") 
            continue

        ref = float(ann.read_text().split()[0]) #bpm inside anno file

        try:
            audio = load_audio(afile)
        except Exception:
            print(f"Skipped {afile.stem}: ERROR LOADING AUDIO") 
            continue
        
        for method in METHODS:
            est = estimate_method(method, audio).bpm
            rows.append({"audio": afile.stem, "method": method, "ref": ref, "est": est,
                        "acc1": acc1(ref, est), "acc2": acc2(ref, est)})
        print(f"{i}/{len(audio_files)} {afile.name}")

    if not rows:
        print(f"No Data Found")
        return

    Path(args.out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out_path, "w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    
    summary = defaultdict(list)
    for row in rows:
        summary[row["method"]].append(row)

    print(f"\n{'method':<10}{'files':>5}{'Acc1':>8}{'Acc2':>8}\n")

    for method, rs in summary.items():
        files = len(rs)
        print(f"{method:<10}{files:>5}"
              f"{sum(row['acc1'] for row in rs) / files:>8.3f}"
              f"{sum(row['acc2'] for row in rs) / files:>8.3f}")
        
    print(f"\nSaved {args.out_path}")      
    
if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument('--path', type=str, default="data/giantsteps-tempo-dataset")
    parser.add_argument('--out_path', type=str, default="results/tempo_eval.csv")
    parser.add_argument('--max_audios', type=int, default=0)

    args = parser.parse_args()

    warnings.filterwarnings("ignore", module="madmom.*") #madmom cries about deprication in warnings

    main(args)