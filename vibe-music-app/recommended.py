
from load_songs import load_songs


def recommend_songs(df, target_vibe, how_many=5):
#1 random main song from the vibe, then up to how_many - 1 others.
#Returns a list of song dictionaries (main song first), or [] if the vibe has no songs.
    
    sub = df[df["vibes"].str.lower() == target_vibe.lower()].copy()

    if sub.empty:
        return []

    main_song = sub.sample(n=1)
    others = sub.drop(main_song.index)
    others = others.sample(n=min(how_many - 1, len(others)))   #random

    return main_song.to_dict("records") + others.to_dict("records")

def recommend(vibes, how_many=5):
    top_vibe = list(vibes)[0]
    return recommend_songs(load_songs(), top_vibe, how_many)


def print_songs(songs):
#Print the list the same way the original script did.
    if not songs:
        print("No songs for this vibe.")
        return
    main_song, others = songs[0], songs[1:]
    print("\n1 main song:")
    print(f"  - {main_song['title']} - {main_song['artist']} |"
          f" {main_song['energy']} | {main_song['youtube_link']}\n")
    print("Other songs:")
    for i, r in enumerate(others, start=1):
        print(f"  {i}. {r['title']} - {r['artist']} | {r['energy']} | {r['youtube_link']}")


if __name__ == "__main__":
    import sys

    vibe = sys.argv[1] if len(sys.argv) > 1 else "party"
    print_songs(recommend({vibe: 100.0}))
