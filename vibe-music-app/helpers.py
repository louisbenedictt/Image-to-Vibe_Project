import json
import random
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# Setup
APP_FOLDER = Path(__file__).parent
MODEL_FILE = APP_FOLDER / "vibe_model.keras"
CLASS_NAMES_FILE = APP_FOLDER / "class_names.json"
SONGS_FILE = APP_FOLDER / "songs.csv"
HISTORY_FILE = APP_FOLDER / "user_data" / "history.json"

# 4 vibes design and description
VIBES = {
    "party": {
        "name": "Party",
        "colors": ("#8a00ff", "#d6a6ff"),
        "description": "Crowds, concerts, neon lights, and people dancing",
        "music": "Upbeat and high energy songs",
    },
    "rainy": {
        "name": "Rainy",
        "colors": ("#1619c0", "#4185a0"),
        "description": "Grey skies, wet windows, and raindrops",
        "music": "Ballad, mellow, and pensive songs",
    },
    "sunset": {
        "name": "Sunset",
        "colors": ("#ff5500", "#ffd400"),
        "description": "Golden hour, orange skies, and sunsets",
        "music": "Warm, chill, and soothing songs",
    },
    "nature": {
        "name": "Nature",
        "colors": ("#0d5c13", "#79db6e"),
        "description": "Forests, mountains, and open daylight",
        "music": "Calm, relaxing acoustic songs",
    },
}

# Loading CSS styles for the pages
def load_css():
    css = (APP_FOLDER / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

def vibe_banner(vibe, text):
    # box with the unique colours for each vibe
    start, end = VIBES[vibe]["colors"]
    st.markdown(
        f'<div class="vibe-banner" style="background: linear-gradient(120deg, {start}, {end})" > {text}</div>', unsafe_allow_html=True
    )

# Predicting vibe from the photo
def model_is_ready():
    # True when Predictor.py and vibe_model.keras are in the app folder
    return (APP_FOLDER / "Predictor.py").exists() and MODEL_FILE.exists()

@st.cache_resource  # load the model only once
def load_model():
    import Predictor
    return Predictor.load_model(str(MODEL_FILE), str(CLASS_NAMES_FILE))

def predict(photo):
    # Return the vibe scores of a photo in %
    if model_is_ready():
        import Predictor # Uses function from the Predictor.py file 
        model, class_names = load_model()
        scores = Predictor.predict_vibes(model, class_names, photo)
    else:
        scores = demo_scores(photo)

    percents = {}
    for vibe, score in scores.items():
        percents[vibe.lower()] = float(score) * 100

    # Sort by score, in descending order
    return dict(sorted(percents.items(), key=lambda item: item[1], reverse=True))

def demo_scores(photo):
    # Made up scores
    random.seed(photo.width * photo.height) # same photo -> same scores
    numbers = [random.random() ** 3 for _ in VIBES]
    total = sum(numbers)
    return {vibe: number / total for vibe, number in zip(VIBES, numbers)}

# Pick the songs for each vibe
def load_songs():
    # read songs.csv from the load_songs.py file
    import load_songs as songs_loader
    return songs_loader.load_songs(SONGS_FILE).fillna("")

def recommend(vibes, how_many=5):
    # pick songs for the photo's vibes from recommended.py file
    # returns a list of song (main song first, then the others (shuffled))
    import recommended
    result = recommended.recommend(vibes, how_many)

    if not result: # Placeholder if the result will not be shown
        return [{"title": f"Demo song {i}", "artist": "Add songs to songs.csv"}
                for i in range(1, how_many + 1)]
        
    return pd.DataFrame(result).fillna("").to_dict("records")

def youtube_search_link(song):
    # alternative for songs that do not have link
    words = f"{song['title']} {song['artist']}".replace(" ", "+")
    return "https://www.youtube.com/results?search_query=" + words

# Showing one song
def show_song(song, vibe, key, autoplay=False):
    # show title, artist, and the YouTube video with its link of the song and the like button to the History Page  
    st.subheader(song["title"])
    st.caption(song["artist"])

    link = song.get("youtube_link", "")
    if link:
        start = int(song.get("start_sec") or 30) # automatically starting the YouTube video (not fix)
        st.video(link, start_time=start, autoplay=autoplay)
    else:
        st.info("No YouTube link for this song yet")

    col1, col2 = st.columns(2) # Creating the buttons
    with col1:
        st.link_button("Open on YouTube", link or youtube_search_link(song),
                       icon=":material/open_in_new:", width="stretch")
    with col2:
        label = "Liked" if is_liked(song) else "Like"
        if st.button(label, key=key, width="stretch"):
            toggle_like(song, vibe)
            st.rerun() # redraw so the like changes

# Liked songs (saves and removes songs for the History page)
def load_liked():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []

def save_liked():
    HISTORY_FILE.parent.mkdir(exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(st.session_state.liked, indent=2), encoding="utf-8")

def song_id(song):
    return f"{song['title']} - {song['artist']}"

def is_liked(song):
    liked_ids = [song_id(s) for s in st.session_state.liked]
    return song_id(song) in liked_ids

def toggle_like(song, vibe):
    # like the song if it is not liked yet, otherwise use remove button in the History Page
    if is_liked(song):
        st.session_state.liked = [s for s in st.session_state.liked if song_id(s) != song_id(song)]
    else:
        st.session_state.liked.append({
            "title": str(song["title"]),
            "artist": str(song["artist"]),
            "vibe": vibe,
            "link": song.get("youtube_link") or youtube_search_link(song),
            "liked_at": datetime.now().strftime("%d %b %Y"),
        })
    save_liked()
