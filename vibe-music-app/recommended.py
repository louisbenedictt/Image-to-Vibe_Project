"""Pick songs for a vibe: 1 main song + other songs from the same vibe.

Used by the app through helpers.recommend(), which calls recommend(vibes, how_many).
The Explore page shows the first song as the main song and the rest under
"More songs for you".

Test it on its own:  python recommended.py party

AI disclosure: restructured with help from Claude (Anthropic) for the app, based on the team's original script; reviewed by the team.
"""
from load_songs import load_songs


def recommend_songs(df, target_vibe, how_many=5):
    """1 random main song from the vibe, then up to how_many - 1 others.

    Returns a list of song dictionaries (main song first), or [] if the vibe has no songs.
    """
    sub = df[df["vibes"].str.lower() == target_vibe.lower()].copy()

    if sub.empty:
        return []

    main_song = sub.sample(n=1)
    others = sub.drop(main_song.index)
    others = others.sample(n=min(how_many - 1, len(others)))   # random, no repeats

    return main_song.to_dict("records") + others.to_dict("records")


def recommend(vibes, how_many=5):
    """What the app calls. vibes is the scores dict from helpers.predict(),
    highest first, e.g. {"party": 81.0, "sunset": 12.0, ...}. Uses the top vibe."""
    top_vibe = list(vibes)[0]
    return recommend_songs(load_songs(), top_vibe, how_many)


def print_songs(songs):
    """Print the list the same way the original script did."""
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
