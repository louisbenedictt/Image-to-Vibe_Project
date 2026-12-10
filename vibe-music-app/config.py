import os
import warnings
import librosa
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

warnings.filterwarnings("ignore")

audio_dir = r"D:\University\Semester 4\Phyton and Tensorflow\assignment project\music"
output_dir = r"D:\University\Semester 4\Phyton and Tensorflow\assignment project"
source_csv = os.path.join(output_dir, "music_dataset_80_no_vibe.csv")
exts = (".mp3", ".wav", ".ogg", ".flac", ".m4a")


def get_energy(file_path, duration=30.0):
    audio, _ = librosa.load(file_path, sr=22050, duration=duration)
    rms = librosa.feature.rms(y=audio)[0]
    return round(float(np.clip(np.mean(rms) * 5.0, 0.0, 1.0)), 4)


rows = []

for f in sorted(os.listdir(audio_dir)):
    if f.lower().endswith(exts):
        path = os.path.join(audio_dir, f)
        energy= get_energy(path)
        rows.append({
            "title": os.path.splitext(f)[0],
            "energy": get_energy(path),
        })
        print(f"[OK] {f} -> energy: {energy}")

songs_df = pd.DataFrame(rows)
print("\nTotal processed songs:", len(songs_df), "\n")

kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
songs_df["cluster"] = kmeans.fit_predict(songs_df[["energy"]])

vibes = ["nature", "rainy", "sunset", "party"]
order = songs_df.groupby("cluster")["energy"].mean().sort_values().index.tolist()
songs_df["vibe"] = songs_df["cluster"].map({cid: vibes[i] for i, cid in enumerate(order)})

summary = (songs_df.groupby("vibe")["energy"].agg(count="count", min="min", max="max", mean="mean").reindex(vibes))

display(summary)

def match_song_info(song_title, ref_df):
  if ref_df is None or ref_df.empty:
    return "Unknown", ""

  clean_title = str(song_title).lower().strip()

  # 1. Cek cocok persis dulu
  exact = ref_df[ref_df["title"].astype(str).str.lower().str.strip() == clean_title]
  if not exact.empty:
    row = exact.iloc[0]
    return row.get("singer", "Unknown"), row.get("youtube_link", "")

  # 2. Kalau tidak persis, cek apakah judul di CSV ada di dalam nama file lagu
  for _, row in ref_df.iterrows():
    ref_title = str(row["title"]).lower().strip()
    if ref_title and ref_title in clean_title:
      return row.get("singer", "Unknown"), row.get("youtube_link", "")

  return "Unknown", ""

def recommend_songs(df, target_vibe, info_df=None):
  sub = df[df["vibe"].str.lower() == target_vibe.lower()].copy()

  if sub.empty:
    print(f"No songs for vibe: {target_vibe}")
    return

  matched = [match_song_info(t, info_df) for t in sub["title"]]
  sub["singer"] = [m[0] for m in matched]
  sub["youtube_link"] = [m[1] for m in matched]

  main_song = sub.sample(n=1)
  others = sub.drop(main_song.index).reset_index(drop=True)
  main_song = main_song.iloc[0]

  print("1 main song:")
  print(f"  - {main_song['title']} - {main_song['singer']} | {main_song['energy']} | {main_song['youtube_link']}\n")
  print("Other songs:")
  for i, r in others.iterrows():
    print(f"  {i+1}. {r['title']} - {r['singer']} | {r['energy']} | {r['youtube_link']}")

info_df = pd.read_csv(source_csv)
recommend_songs(songs_df, "party", info_df)