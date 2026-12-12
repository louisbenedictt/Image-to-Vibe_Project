"""Code shared by all VibeLens pages.

  1. VIBES          the 4 vibes: colours and descriptions
  2. load_css()     adds style.css to the page
  3. predict()      photo in, vibe scores out (uses the team's model)
  4. recommend()    picks songs from songs.csv
  5. show_song()    draws one song: title, YouTube video, buttons
  6. liked songs    saves and removes songs for the History page

AI disclosure: written with help from Claude (Anthropic), reviewed by the team.
"""
import json
import random
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# File paths start from this file's folder, so the app works from anywhere.
APP_FOLDER = Path(__file__).parent
MODEL_FILE = APP_FOLDER / "vibe_model.keras"
CLASS_NAMES_FILE = APP_FOLDER / "class_names.json"
SONGS_FILE = APP_FOLDER / "songs.csv"
HISTORY_FILE = APP_FOLDER / "user_data" / "history.json"


# ---------------------------------------------------------------------------
# 1. The 4 vibes (colours from our Figma design)
# ---------------------------------------------------------------------------
VIBES = {
    "party": {
        "name": "Party",
        "colors": ("#8a00ff", "#d6a6ff"),
        "description": "Crowds, concerts, neon lights and people dancing.",
        "music": "Upbeat, high-energy songs with a strong beat.",
    },
    "rainy": {
        "name": "Rainy",
        "colors": ("#1619c0", "#4185a0"),
        "description": "Grey skies, wet windows and a quiet coffee by the glass.",
        "music": "Soft, mellow songs for staying in and thinking.",
    },
    "sunset": {
        "name": "Sunset",
        "colors": ("#ff5500", "#ffd400"),
        "description": "Golden hour, orange skies, the beach or a road trip.",
        "music": "Warm, chill songs with an easy groove.",
    },
    "nature": {
        "name": "Nature",
        "colors": ("#0d5c13", "#79db6e"),
        "description": "Forests, mountains, rivers and open daylight.",
        "music": "Calm, acoustic songs that leave room to breathe.",
    },
}


# ---------------------------------------------------------------------------
# 2. CSS
# ---------------------------------------------------------------------------
def load_css():
    """Read style.css and add it to the page."""
    css = (APP_FOLDER / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def vibe_banner(vibe, text):
    """A box filled with the vibe's colours (the .vibe-banner style is in style.css)."""
    start, end = VIBES[vibe]["colors"]
    st.markdown(
        f'<div class="vibe-banner" style="background: linear-gradient(120deg, {start}, {end})">'
        f"{text}</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# 3. Predicting the vibe of a photo
# ---------------------------------------------------------------------------
def model_is_ready():
    """True when Predictor.py and vibe_model.keras are in the app folder."""
    return (APP_FOLDER / "Predictor.py").exists() and MODEL_FILE.exists()


@st.cache_resource  # load the model only once, because TensorFlow is slow to load
def load_model():
    import Predictor
    return Predictor.load_model(str(MODEL_FILE), str(CLASS_NAMES_FILE))


def predict(photo):
    """Return the vibe scores of a photo in percent, highest first.

    photo is a PIL image. Example result: {"sunset": 80.0, "nature": 12.0, ...}
    """
    if model_is_ready():
        import Predictor
        model, class_names = load_model()
        scores = Predictor.predict_vibes(model, class_names, photo)   # values from 0 to 1
    else:
        scores = demo_scores(photo)

    percents = {}
    for vibe, score in scores.items():
        percents[vibe.lower()] = float(score) * 100

    # Sort by score, biggest first.
    return dict(sorted(percents.items(), key=lambda item: item[1], reverse=True))


def demo_scores(photo):
    """Made-up scores so we can test the app before the model is finished."""
    random.seed(photo.width * photo.height)         # same photo -> same scores
    numbers = [random.random() ** 3 for _ in VIBES]
    total = sum(numbers)
    return {vibe: number / total for vibe, number in zip(VIBES, numbers)}


# ---------------------------------------------------------------------------
# 4. Songs
# ---------------------------------------------------------------------------
def load_songs():
    """Read songs.csv. Columns: title, artist, vibe, youtube_link (start_sec is optional)."""
    if not SONGS_FILE.exists():
        return pd.DataFrame(columns=["title", "artist", "vibe", "youtube_link"])
    songs = pd.read_csv(SONGS_FILE)
    songs.columns = songs.columns.str.strip().str.lower()
    return songs.fillna("")                         # empty cells become ""


def recommend(vibes, how_many=5):
    """Pick songs for the photo's vibes. Returns a list of song dictionaries."""
    # If the team's recommender.py exists, use it.
    if (APP_FOLDER / "recommender.py").exists():
        import recommender
        result = recommender.recommend(vibes, how_many)
        return pd.DataFrame(result).fillna("").to_dict("records")

    # Otherwise: random songs from songs.csv that have the photo's top vibe.
    top_vibe = list(vibes)[0]
    songs = load_songs()
    matching = songs[songs["vibe"].str.contains(top_vibe, case=False)]

    if len(matching) == 0:
        return [{"title": f"Demo song {i}", "artist": "Add songs to songs.csv"}
                for i in range(1, how_many + 1)]
    return matching.sample(min(how_many, len(matching))).to_dict("records")


def youtube_search_link(song):
    """A YouTube search for the song, used when songs.csv has no link."""
    words = f"{song['title']} {song['artist']}".replace(" ", "+")
    return "https://www.youtube.com/results?search_query=" + words


# ---------------------------------------------------------------------------
# 5. Showing one song
# ---------------------------------------------------------------------------
def show_song(song, vibe, key, autoplay=False):
    """Title, artist, YouTube video and the Open / Like buttons for one song."""
    st.subheader(song["title"])
    st.caption(song["artist"])

    link = song.get("youtube_link", "")
    if link:
        start = int(song.get("start_sec") or 0)     # where the video starts, in seconds
        st.video(link, start_time=start, autoplay=autoplay)
    else:
        st.info("No YouTube link for this song yet.")

    col1, col2 = st.columns(2)
    with col1:
        st.link_button("Open on YouTube", link or youtube_search_link(song),
                       icon=":material/open_in_new:", width="stretch")
    with col2:
        label = "Liked" if is_liked(song) else "Like"
        if st.button(label, key=key, width="stretch"):
            toggle_like(song, vibe)
            st.rerun()                              # redraw so the heart changes


# ---------------------------------------------------------------------------
# 6. Liked songs (saved in user_data/history.json)
# ---------------------------------------------------------------------------
def load_liked():
    """Read the liked songs from history.json. Returns a list of song dictionaries."""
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
    """Like the song if it is not liked yet, otherwise remove it."""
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
