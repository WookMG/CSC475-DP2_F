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
GTZAN Tempo and Beat Annotations Dataset - Collection of tempo annotations for the GTZAn Genre Collection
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
- madmom - Music information retrieval algorithms for tempo estimation and beat tracking
- ChroMapper - Beat Saber Mapping tool that allows the editing of map metadata through a visual interface

## 6. Evaluation Metrics
- Estimated BPM Accurary
- Half-time/Double-time Error Rate
- Estimated Silence Offset Accuracy
- Integrity of WIP folder structure and file structure
   
## 7. Timeline
Weeks 1-2: Dataset preparation and basic audio extraction implementation\
Weeks 3-4: Beat tracking and algorithm evaluation\
Week 5: Beat Saber WIP automation\
Week 6: Final testing and presentation preperation\

## 8. Related Work

(Discussion of 15–20 papers to be added during semester)

## 9. Individual Objectives

### Martin Arano Gabelsberger
Martin Arano Gabelsberger
Objective 1: Implement a tempo estimation system to detect BPM and beat timestamps in audio files

PI1 (basic): Load and preprocess audio files\
PI2 (basic): Integrate existing beat tracking algorithms, such as madmom, to estimate BPM and detect beat timestamps\
PI3 (expected): generate a beat grid from the estimated beat timestamps and visualize it\
PI4 (expected): Generate a silence offset to align audio with beat grid\
PI5 (advanced): Implement half-time and double-time error detection\

Objective 2: Implement a pipeline that creates template Beat Saber WIP folders

PI1 (basic): Automatically create a template folder with the required metadata and file structure with the intended ChroMapper workflow\
PI2 (basic): Convert supported audio files to the OGG format and add it to the project\
PI3 (expected): Apply the estimated offset during conversion to preserve correct beat alignment\
PI4 (expected): Insert the estimated BPM into the appropiate song metadata in the project files\
PI5 (advanced): Create a visual menu to customize project names, output directories, and metadata options\

## 10. References

(To Be Added)
