"""Build songs.csv from music files, and read it back for the app.

Two jobs:
  1. build_songs()  run once, offline:  python load_songs.py
       music files -> energy (RMS) -> KMeans into 4 vibes -> add artist/link -> songs.csv
  2. load_songs()   used by the app (recommended.py): reads songs.csv into a table

librosa and scikit-learn are only needed for job 1, so they are imported
inside build_songs(). The app can read songs.csv without them installed.

AI disclosure: restructured with help from Claude (Anthropic) for the app, based on the team's original script; reviewed by the team.
"""
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

# All paths start from this file's folder, so it works on every computer.
APP_FOLDER = Path(__file__).parent
AUDIO_DIR = APP_FOLDER / "music"              # put the .mp3/.wav files here
SOURCE_CSV = APP_FOLDER / "songs-clean.csv"   # title, artist, youtube_link
SONGS_FILE = APP_FOLDER / "songs.csv"         # the file the app reads
EXTS = (".mp3", ".wav", ".ogg", ".flac", ".m4a")

VIBE_LABELS = ["nature", "rainy", "sunset", "party"]   # lowest energy -> highest
COLUMNS = ["title", "artist", "youtube_link", "vibes", "energy"]


# ---------------------------------------------------------------------------
# 1. Building songs.csv (offline)
# ---------------------------------------------------------------------------
def get_energy(file_path, duration=30.0):
    """Average loudness (RMS) of the first 30 seconds, scaled to 0..1."""
    import librosa

    audio, _ = librosa.load(file_path, sr=22050, duration=duration)
    rms = librosa.feature.rms(y=audio)[0]
    return round(float(np.clip(np.mean(rms) * 5.0, 0.0, 1.0)), 4)


def scan_music(audio_dir=AUDIO_DIR):
    """Energy of every music file in the folder. Returns a table: title, energy."""
    rows = []
    for f in sorted(os.listdir(audio_dir)):
        if f.lower().endswith(EXTS):
            energy = get_energy(os.path.join(audio_dir, f))
            rows.append({"title": os.path.splitext(f)[0], "energy": energy})
            print(f"[OK] {f} -> energy: {energy}")
    return pd.DataFrame(rows)


def add_vibes(songs_df):
    """Group songs into 4 clusters by energy, then name them nature < rainy < sunset < party."""
    from sklearn.cluster import KMeans

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    songs_df["cluster"] = kmeans.fit_predict(songs_df[["energy"]])

    order = songs_df.groupby("cluster")["energy"].mean().sort_values().index.tolist()
    songs_df["vibes"] = songs_df["cluster"].map(
        {cid: VIBE_LABELS[i] for i, cid in enumerate(order)}
    )
    return songs_df


def load_clean_info(csv_path=SOURCE_CSV):
    """Read songs-clean.csv. Also handles a file where everything is in one column."""
    raw_df = pd.read_csv(csv_path)
    if len(raw_df.columns) == 1:
        first_col = raw_df.columns[0]
        parts = raw_df[first_col].astype(str).str.split(",", n=2, expand=True)
        return pd.DataFrame({
            "title": parts[0].str.strip().str.strip('"'),
            "artist": parts[1].str.strip().str.strip('"') if parts.shape[1] > 1 else "Unknown",
            "youtube_link": parts[2].str.strip().str.strip('"') if parts.shape[1] > 2 else "",
        })
    return raw_df


def match_song_info(song_title, ref_df):
    """Find the artist and YouTube link for a music file name."""
    clean_title = " ".join(str(song_title).lower().strip().split())

    for _, row in ref_df.iterrows():
        ref_title = " ".join(str(row.get("title", "")).lower().strip().split())
        if ref_title and (ref_title == clean_title or ref_title in clean_title):
            artist = str(row.get("artist", "Unknown")).strip() or "Unknown"
            link = str(row.get("youtube_link", "")).strip()
            return artist, link

    return "Unknown", ""


def build_songs(audio_dir=AUDIO_DIR, source_csv=SOURCE_CSV, output_csv=SONGS_FILE):
    """Full pipeline: music files -> songs.csv. Returns the final table."""
    songs_df = scan_music(audio_dir)
    print("\nTotal processed songs:", len(songs_df), "\n")

    songs_df = add_vibes(songs_df)
    summary = (
        songs_df.groupby("vibes")["energy"]
        .agg(count="count", min="min", max="max", mean="mean")
        .reindex(VIBE_LABELS)
    )
    print(summary)

    info_df = load_clean_info(source_csv)
    matched = [match_song_info(t, info_df) for t in songs_df["title"]]
    songs_df["artist"] = [m[0] for m in matched]
    songs_df["youtube_link"] = [m[1] for m in matched]

    final_df = songs_df[COLUMNS].copy()
    final_df.to_csv(output_csv, index=False)
    print("\nSaved CSV to:", output_csv)
    return final_df


# ---------------------------------------------------------------------------
# 2. Reading songs.csv (used by the app)
# ---------------------------------------------------------------------------
def load_songs(csv_path=SONGS_FILE):
    """Read songs.csv. Columns: title, artist, youtube_link, vibes, energy."""
    if not Path(csv_path).exists():
        return pd.DataFrame(columns=COLUMNS)
    songs = pd.read_csv(csv_path)
    songs.columns = songs.columns.str.strip().str.lower()
    songs["artist"] = songs["artist"].fillna("Unknown")
    songs["youtube_link"] = songs["youtube_link"].fillna("")
    return songs


if __name__ == "__main__":
    build_songs()
