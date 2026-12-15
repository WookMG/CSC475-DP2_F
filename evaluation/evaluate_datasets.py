from src.audio_loader import load_audio
from src.tempo_beat_estimation import estimate_method
from pathlib import Path
from argparse import ArgumentParser
from collections import defaultdict

import mir_eval
import warnings
import csv
import numpy as np

AUDIO_SUFFIX = [".mp3", ".wav", ".ogg", ".flac"]
METHODS = ["madmom", "librosa", "stem"]
DATASETS = ["GiantSteps", "GTZAN"]
TOL = 0.04

def acc1(ref, est, tol=TOL):
    return abs(est-ref) <= tol*ref

def acc2(ref, est, tol=TOL):
    return any(abs(est - f*ref) <= tol*f*ref for f in (1,2,3,1/2,1/3))

def main(args):
    rows = []

    for d in DATASETS:
        dset_path = Path(args.path) / d
        audio_path = dset_path / "audio"
        tempo_path = dset_path / "annotations" / "tempo"
        beat_path = dset_path / "annotations" / "beats"

        if not audio_path.is_dir():
            print(f"Skipped dataset {d}: {audio_path} not found")
            continue

        audio_files = sorted(p for p in audio_path.iterdir() if p.suffix.lower() in AUDIO_SUFFIX)
        if args.max_audios != 0:
            audio_files = audio_files[:args.max_audios]

        print(f"\nEVALUATING DATSET: {d}")
        for i, afile in enumerate(audio_files, 1):
            tempo_ref = None 
            beats_ref = None

            if args.tempo:
                tempo_file = Path(tempo_path) / (afile.stem + ".bpm")
                if tempo_file.exists():
                    tempo_ref = float(tempo_file.read_text().split()[0]) #bpm inside anno file

            if args.beats:
                beats_file = Path(beat_path) / (afile.stem + ".beats")
                if beats_file.exists():
                    beats_ref = np.loadtxt(beats_file, ndmin=2, usecols=0)
            
            if tempo_ref is None and beats_ref is None:
                print(f"Skipped {afile.stem}: NO ANNOTATION")
                continue

            try:
                audio = load_audio(afile)
            except Exception:
                print(f"Skipped {afile.stem}: ERROR LOADING AUDIO") 
                continue
            
            for method in METHODS:
                result = estimate_method(method, audio)
                row = {"audio": afile.stem, "dataset": d, "method": method,
                       "ref": tempo_ref, "est": result.raw_bpm,
                       "acc1": None, "acc2": None, "fscore": None}

                if tempo_ref is not None:
                    row["acc1"] = acc1(tempo_ref, result.raw_bpm)
                    row["acc2"] = acc2(tempo_ref, result.raw_bpm)

                if beats_ref is not None:
                    row["fscore"] = mir_eval.beat.f_measure(
                        mir_eval.beat.trim_beats(beats_ref),
                        mir_eval.beat.trim_beats(np.asarray(result.beats, dtype=float)))

                rows.append(row)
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
        summary[(row["dataset"], row["method"])].append(row)
        summary[("ALL", row["method"])].append(row)

    def mean(rs, key):
        values = [r[key] for r in rs if r[key] is not None]
        return f"{np.mean(values):.3f}" if values else "-"

    keys = (["acc1", "acc2"] if args.tempo else []) + (["fscore"] if args.beats else [])

    print(f"\n{'dataset':<15}{'method':<10}{'files':>5}" + "".join(f"{k:>8}" for k in keys))
    for (dataset, method), rs in sorted(summary.items()):
        print(f"{dataset:<15}{method:<10}{len(rs):>5}" + "".join(f"{mean(rs, k):>8}" for k in keys))

    print(f"\nSaved {args.out_path}") 
    
if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument('--path', type=str, default="data")
    parser.add_argument('--out_path', type=str, default="results/tempo_eval.csv")
    parser.add_argument('--t', dest="tempo", action="store_false")
    parser.add_argument('--b', dest="beats", action="store_false")
    parser.add_argument('--max_audios', type=int, default=0)

    args = parser.parse_args()

    warnings.filterwarnings("ignore", module="madmom.*") #madmom cries about deprication in warnings

    main(args)