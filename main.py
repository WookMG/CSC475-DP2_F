from argparse import ArgumentParser

from src import audio_loader, beat_analysis

DEFAULT_OUT_PATH = 'C:/Users/Martin Arano/Documents/BSManager/BSInstances/1.40.8/Beat Saber_Data/CSC475WIPs'

def main():
    parser = ArgumentParser()

    parser.add_argument('--path', type=str, required=True)
    parser.add_argument('--out_path', type=str, default=DEFAULT_OUT_PATH)

    args = parser.parse_args()

    audio = audio_loader.load_audio(args.path)
    result = beat_analysis.mme(audio)
    print(result)

if __name__ == '__main__':
    main()