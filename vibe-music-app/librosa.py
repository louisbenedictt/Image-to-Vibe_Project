import os
import warnings
import librosa
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

warnings.filterwarnings("ignore")

audio_dir = (
    r"D:\University\Semester 4\Phyton and Tensorflow\assignment project\music"
)
output_dir = (
    r"D:\University\Semester 4\Phyton and Tensorflow\assignment project"
)
source_csv = r"D:\University\Semester 4\Phyton and Tensorflow\assignment project\songs-clean.csv"
exts = (".mp3", ".wav", ".ogg", ".flac", ".m4a")


def get_energy(file_path, duration=30.0):  # function to count RMS
  audio, _ = librosa.load(file_path, sr=22050, duration=duration)
  rms = librosa.feature.rms(y=audio)[0]
  return round(float(np.clip(np.mean(rms) * 5.0, 0.0, 1.0)), 4)


rows = []
for f in sorted(os.listdir(audio_dir)):
  if f.lower().endswith(exts):
    path = os.path.join(audio_dir, f)
    energy = get_energy(path)
    rows.append({
        "title": os.path.splitext(f)[0],
        "energy": energy,
    })
    print(f"[OK] {f} -> energy: {energy}")

songs_df = pd.DataFrame(rows)
print("\nTotal processed songs:", len(songs_df), "\n")

kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
songs_df["cluster"] = kmeans.fit_predict(songs_df[["energy"]])

vibe_labels = ["nature", "rainy", "sunset", "party"]
order = songs_df.groupby("cluster")["energy"].mean().sort_values().index.tolist()
songs_df["vibes"] = songs_df["cluster"].map(
    {cid: vibe_labels[i] for i, cid in enumerate(order)}
)

summary = (
    songs_df.groupby("vibes")["energy"]
    .agg(count="count", min="min", max="max", mean="mean")
    .reindex(vibe_labels)
)
print(summary)


def load_clean_info(csv_path):
  raw_df = pd.read_csv(csv_path)
  if len(raw_df.columns) == 1:
    first_col = raw_df.columns[0]
    parts = raw_df[first_col].astype(str).str.split(",", n=2, expand=True)
    return pd.DataFrame({
        "title": parts[0].str.strip().str.strip('"'),
        "artist": (
            parts[1].str.strip().str.strip('"')
            if parts.shape[1] > 1
            else "Unknown"
        ),
        "youtube_link": (
            parts[2].str.strip().str.strip('"') if parts.shape[1] > 2 else ""
        ),
    })
  return raw_df


def match_song_info(song_title, ref_df):
  clean_title = " ".join(str(song_title).lower().strip().split())

  for _, row in ref_df.iterrows():
    ref_title = " ".join(str(row.get("title", "")).lower().strip().split())
    if ref_title and (ref_title == clean_title or ref_title in clean_title):
      artist = str(row.get("artist", "Unknown")).strip() or "Unknown"
      link = str(row.get("youtube_link", "")).strip()
      return artist, link

  return "Unknown", ""


info_df = load_clean_info(source_csv)
matched = [match_song_info(t, info_df) for t in songs_df["title"]]
songs_df["artist"] = [m[0] for m in matched]
songs_df["youtube_link"] = [m[1] for m in matched]

final_cols = ["title", "artist", "youtube_link", "vibes", "energy"]
final_df = songs_df[final_cols].copy()
output_csv = os.path.join(output_dir, "songs_with_vibes.csv")
final_df.to_csv(output_csv, index=False)
print("\nSaved CSV to:", output_csv)