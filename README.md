# CSC475-DP2_F
Project of CSC475 on Beat Tracking and Tempo Estimation.

# CSC 475 - Beat Tracking and Tempo Estimation

## 1. Project Overview
The goal of this project is to build an automated Tempo Estimation system that accepts audio files (MP3, WAV, OGG, FLAC, etc.) and estimates the tempo of the audio in beats per minute (BPM). In addition, the system will also identify individual beats and generate a beat grid, this means the system will provide an offset of silence in milliseconds (ms) to align the audio to the beat grid.

The project will also explore the automation of creating Beat Saber Mapping project folders. Using the inputted audio, the system will project template including the source audio with the offset silence converted to ogg and the estimated BPM inside the metadata of the project info.

## 2. Problem Statement
Primary Goal:
- Develop an automated system that estimates the BPM of an audio file and creates a beat grid and silence offset using audio signal proccessing and beat tracking algorithms.

Additional Goals:
- Support a wide variety of audio file formats (MP3, WAV, OGG, FLAC, etc.)
- Create a visual application to display the beat timeline and spectogram of the audio
- Automatically create a Beat Saber WIP template folder containing the source audio converted to be used by Chromapper, and the estimated BPM
  
## 3. Dataset Description
GTZAN Tempo and Beat Annotations Dataset - Collection of tempo annotations for the GTZAN Genre Collection https://github.com/TempoBeatDownbeat/gtzan_tempo_beat
GiantSteps Tempo Dataset - Collection of tempo annotations for 664 electronic dance music audio previews from www.beatport.com

## 4. Proposed Methodology
- Audio Preprocessing
- Feature extraction
- Tempo Estimation
- Beat Grid Generation
- Folder Structure Generation
- User Interface
  
## 5. Tools and Technologies
- Python - Main programming language
- madmom - MIR algorithm for tempo estimation and beat tracking
- librosa - Audio importation, MIR algorithm for tempo estimation and beat tracking
- PySide6 - GUI
- soundfile - Audio conversion
- sounddevice - Audio playback
- ChroMapper - Beat Saber Mapping tool that allows the editing of map metadata through a visual interface

## 6. Evaluation Metrics
- Estimated BPM Accurary
- Half-time/Double-time Error Rate
- Estimated Silence Offset Accuracy
- Integrity of WIP folder structure and file structure

## 7. Individual Objectives

### Martin Arano Gabelsberger
Martin Arano Gabelsberger
Objective 1: Implement a tempo estimation system to detect BPM and beat timestamps in audio files

PI1 (basic): Load and preprocess audio files\
PI2 (basic): Integrate existing beat tracking algorithms, such as madmom, to estimate BPM and detect beat timestamps\
PI3 (expected): generate a beat grid from the estimated beat timestamps and visualize it\
PI4 (expected): Generate a silence offset to align audio with beat grid\
PI5 (advanced): Implement half-time and double-time error detection

Objective 2: Implement a pipeline that creates template Beat Saber WIP folders

PI1 (basic): Automatically create a template folder with the required metadata and file structure with the intended ChroMapper workflow\
PI2 (basic): Convert supported audio files to the OGG format and add it to the project\
PI3 (expected): Apply the estimated offset during conversion to preserve correct beat alignment\
PI4 (expected): Insert the estimated BPM into the appropiate song metadata in the project files\
PI5 (advanced): Create a visual menu to customize project names, output directories, and metadata options

## 8. References
[1]	F. Gouyon, A. Klapuri, S. Dixon, M. Alonso, G. Tzanetakis, C. Uhle, and P. Cano, "An experimental comparison of audio tempo induction algorithms," IEEE Trans. Audio, Speech, Language Process., vol. 14, no. 5, pp. 1832–1844, Sep. 2006.\
[2]	H. Schreiber, J. Urbano, and M. Müller, “Music Tempo Estimation: Are We Done Yet?,” Trans. Int. Soc. Music Inf. Retr., vol 3, no.1, pp. 111-125, Jul. 2020.\
[3]	B. van de Wetering, "ArrowVortex," 2025. [Online]. Available: https://arrowvortex.ddrnl.com/overview.html (ac-cessed Nov. 13, 2026).\
[4]	P. M. Brossier, "Automatic annotation of musical audio for interactive applications," Ph.D. disserta-tion, Centre for Digital Music, Queen Mary, Univ. London, London, U.K., 2006.\
[5]	ChroMapper contributors, "ChroMapper: A Beat Saber level editor," version 0.13.892, GitHub, 2024. [Online]. Available: https://github.com/Caeden117/ChroMapper (ac-cessed Nov. 13, 2026).\
[6]	S. Böck, F. Korzeniowski, J. Schlüter, F. Krebs, and G. Widmer, "madmom: A new Python audio and music signal processing library," in Proc. 24th ACM Int. Conf. Multimedia, Amsterdam, The Nether-lands, pp. 1174–1178. Oct. 2016.\
[7]	S. Böck, F. Krebs, and G. Widmer, “Accurate tempo estimation based on recurrent neural networks and resonating comb filters,” in Proc. 16th Int. Soc. Mu-sic Inf. Retrieval Conf. (ISMIR), Málaga, Spain, Oct. 2015, pp. 625–631.\
[8]	S. Böck, F. Krebs, and G. Widmer, "Joint beat and downbeat tracking with recurrent neural networks," in Proceedings of the 17th International Society for Music Information Retrieval Conference (ISMIR), New York City, USA, Aug. 2016, pp. 281–287.\
[9]	B. McFee et al., "librosa: Audio and music signal analysis in Python," in Proc. 14th Python Sci. Conf. (SciPy), Austin, TX, USA, 2015, pp. 18–25.\
[10]	D. P. W. Ellis, “Beat Tracking by Dynamic Pro-gramming,” Journal of New Music Research, vol. 36, no. 1, pp. 51–60, Mar. 2007.\
[11]	G. Percival and G. Tzanetakis, “Streamlined Tempo Estimation Based on Autocorrelation and Cross-Correlation With Pulses,” IEEE/ACM Transactions on Audio, Speech, and Language Processing, vol. 22, no. 12, pp. 1765–1776, Dec. 2014.\
[12]	P. Knees, Á. Faraldo, P. Herrera, R. Vogl, S. Böck, F. Hörschläger, and M. Le Goff, "Two data sets for tempo estimation and key detection in electronic dance music annotated from user corrections," in Proc. 16th Int. Society for Music Information Re-trieval Conf. (ISMIR), Málaga, Spain, pp. 364–370, Oct. 2015.\
[13]	G. Tzanetakis and P. Cook, “Musical genre classifi-cation of audio signals,” IEEE Trans. Speech Audio Process., vol. 10, no. 5, pp. 293–302, Jul. 2002.\
[14]	J. Zapata and E. Gómez, “Comparative evaluation and combination of audio tempo estimation ap-proaches,” in Proc. AES Conf. Semantic Audio, Jul. 2011.\
[15]	C. J. van Rijsbergen, Information Retrieval, 2nd ed. London, U.K.: Butterworths, 1979.

