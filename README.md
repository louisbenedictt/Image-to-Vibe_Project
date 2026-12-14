# Image-to-Vibe (VibeLens)

AIT102 Python & TensorFlow group project, Xiamen University Malaysia.

Upload a photo, a TensorFlow model reads its mood (nature, rainy, sunset or party),
and the app recommends songs with the same vibe.

## Run the app

```
cd vibe-music-app
pip install -r requirements.txt
streamlit run main.py
```

## How it works

1. **Image model** (`train_model.py` → `vibe_model.keras`): MobileNetV2 trained on our
   photos in `dataset_final/` (train / val / test).
2. **Song vibes** (`load_songs.py` → `songs.csv`): each song's loudness (RMS energy) is
   measured with librosa, then KMeans groups the songs into 4 vibes from quiet to loud:
   nature < rainy < sunset < party.
3. **Recommendation** (`recommended.py`): takes the photo's top vibe and picks
   1 main song + 4 others from that vibe.
4. **App** (`main.py`, `helpers.py`, `pages/`): Streamlit UI that connects the steps.

## Files

| File | What it does |
|---|---|
| `check_images.py`, `split_data.py` | clean the photos, split into train / val / test |
| `train_model.py` | train the image model, save `vibe_model.keras` + plots |
| `Predictor.py` | load the model and predict a photo's vibe (`python Predictor.py photo.jpg`) |
| `load_songs.py` | build `songs.csv` from music files (`python load_songs.py`) |
| `check_songs.py` | check `songs.csv` for missing columns and too few songs per vibe |
| `recommended.py` | pick songs for a vibe (`python recommended.py rainy`) |
| `main.py`, `helpers.py`, `pages/` | the Streamlit app |

## AI disclosure

Parts of the code were written with help from Claude (Anthropic) and reviewed by the
team. Files with AI help say so at the top.
