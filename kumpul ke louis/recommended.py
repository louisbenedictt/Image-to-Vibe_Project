import os
import pandas as pd

output_dir = (
    r"D:\University\Semester 4\Phyton and Tensorflow\assignment project"
)
output_csv = os.path.join(output_dir, "songs_with_vibes.csv")
final_df = pd.read_csv(output_csv)


def recommend_songs(df, target_vibe):
  sub = df[df["vibes"].str.lower() == target_vibe.lower()].copy()

  if sub.empty:
    print(f"No songs for vibe: {target_vibe}")