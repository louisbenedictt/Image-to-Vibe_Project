MUSIC VIBE CLASSIFICATION & RECOMMENDATION - USER MANUAL

1. OVERVIEW & HOW THE PROGRAM WORKS
This program categorizes music tracks into mood/vibe groups and recommends
songs based on a chosen vibe. It is divided into two parts:
Part 1 (Audio Analysis, Vibe Clustering & Dataset Export):
Reads audio files from the music folder, calculates each song's energy level using RMS energy analysis (via librosa), and groups the songs into four vibes (nature, rainy, sunset, party) using K-Means clustering ordered from lowest to highest average energy. It then matches each song with its artist and YouTube link from the reference CSV file and saves the combined result into songs_with_vibes.csv with columns: title, artist, youtube_link, vibes, energy.

Part 2 (Vibe Filtering & Randomized Recommendation): 
Opens songs_with_vibes.csv, filters songs that match the requested vibe, and randomly selects one main song along with the remaining songs in that vibe so the user gets varied recommendations.

2. PROJECT FILES NEEDED
- music/		: Folder containing the audio files (.mp3, .wav,.ogg, .flac, .m4a).
- songs-clean.csv	: Reference CSV containing song metadata (title, artist, youtube_link).
- Part 1 script		: Generates and exports songs_with_vibes.csv.
- Part 2 script		: Reads songs_with_vibes.csv and outputs randomized recommendations.

3. USER REQUIREMENTS
Software & Environment:
The software that is needed for the tasks is Python with requirement libraries such as librosa, numpy, panda, scikit, and need to install  Visual Studio Code to run the scripts. 
To set up the input requirement, it is important to place the audio files inside the target music folder and make sure the files have clear titles that can be matched with songs clean csv.
File and folder paths in the scripts must point to the correct locations on the computer.
Close song-clean.csv or songs_with_vibes.csv in Excel or other programs to prevent file access error before running the scripts.

 Setup & Input Requirements:
Python installed on your computer.
Visual Studio Code (or a terminal/command prompt) to run the scripts.
Required Python Packages: librosa, numpy, pandas, scikit-learn, pillow, tensorflow, streamlit.
Audio files must be placed inside the target music folder and have clear titles that can be matched with songs-clean.csv.
File and folder paths in the scripts must point to the correct locations on your computer.
Close songs-clean.csv or songs_with_vibes.csv in Excel or other programs before running the scripts to prevent file access errors.

4. HOW TO RUN THE PROGRAM 
Step 1: Install the required libraries in the terminal: pip install librosa numpy pandas scikit-learn, streamlit, tensorflow, pillow.
Step 2: Open the scripts in VS Code, select the proper Python interpreter, and verify that the folder and CSV file paths match your setup.
Step 3: Change directory in the terminal “cd vice-music-app”
Step 4: Run the main.py by “streamlit run main.py” in the terminal

5. HOW TO USE THE PROGRAM
Step 1: Upload a photo on the website to detect its vibe and view the matching song recommendations.
Step 2: Open the Explore page to browse the song library, can click the like button on any recommended song, and can open the songs in youtube platform. 
Step 3: Open the History section to view liked songs. 

## Project Structure 

Image-to-Vibe_Project/
├── vibe-music-app/
│   ├── .streamlit/
│   │   └── config.toml
│   ├── dataset_final/
│   │   ├── test/
│   │   │   ├── nature/          # 11 images (.jpg)
│   │   │   ├── party/           # 11 images (.jpg)
│   │   │   ├── rainy/           # 11 images (.jpg)
│   │   │   └── sunset/          # 11 images (.jpg)
│   │   ├── train/
│   │   │   ├── nature/          # 48 images (.jpg)
│   │   │   ├── party/           # 44 images (.jpg)
│   │   │   ├── rainy/           # 46 images (.jpg)
│   │   │   └── sunset/          # 47 images (.jpg)
│   │   └── val/
│   │       ├── nature/          # 10 images (.jpg)
│   │       ├── party/           # 9 images (.jpg)
│   │       ├── rainy/           # 10 images (.jpg)
│   │       └── sunset/          # 10 images (.jpg)
│   ├── pages/
│   │   ├── detect_page.py
│   │   ├── explore_page.py
│   │   ├── history_page.py
│   │   └── home_page.py
│   ├── accuracy.png
│   ├── check_images.py
│   ├── check_songs.py
│   ├── class_names.json
│   ├── helpers.py
│   ├── load_songs.py
│   ├── loss.png
│   ├── main.py
│   ├── Predictor.py
│   ├── recommended.py
│   ├── requirements.txt
│   ├── songs-clean.csv
│   ├── songs.csv
│   ├── split_data.py
│   ├── style.css
│   ├── train_model.py
│   ├── vibe_model.keras
│   └── wrong_predictions.png
└── README.md