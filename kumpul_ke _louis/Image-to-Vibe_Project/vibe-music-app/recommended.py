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
    return

  sub["artist"] = sub["artist"].fillna("Unknown")
  sub["youtube_link"] = sub["youtube_link"].fillna("")

  main_song = sub.sample(n=1)
  others = sub.drop(main_song.index).reset_index(drop=True)
  main_song = main_song.iloc[0]

  print("\n1 main song:")
  print(
      f"  - {main_song['title']} - {main_song['artist']} |"
      f" {main_song['energy']} | {main_song['youtube_link']}\n"
  )
  print("Other songs:")
  for i, r in others.iterrows():
    print(
        f"  {i+1}. {r['title']} - {r['artist']} | {r['energy']} |"
        f" {r['youtube_link']}"
    )


recommend_songs(final_df, "party")