"""History page: the songs the user liked."""
import streamlit as st

import helpers
from helpers import VIBES

st.title("History")
st.write("Revisit the songs you liked on VibeLens.")

liked = st.session_state.liked
if len(liked) == 0:
    st.info("No liked songs yet. Press Like on the Explore page and they will show up here.")
    st.stop()

# Filter buttons: All / Party / Rainy / Sunset / Nature
options = ["All"] + [v["name"] for v in VIBES.values()]
choice = st.segmented_control("Show", options, default="All")

st.write(f"You have liked **{len(liked)}** songs.")

for song in reversed(liked):  # newest first
    vibe = VIBES.get(song["vibe"], {"name": "Other"})
    if choice not in (None, "All") and vibe["name"] != choice:
        continue  # skip songs that don't match the filter

    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([3, 1.5, 1.5, 1], vertical_alignment="center")
        col1.markdown(f"**{song['title']}**  \n{song['artist']}")
        col2.write(vibe["name"])
        col3.link_button("YouTube", song["link"], icon=":material/play_arrow:")
        if col4.button("Remove", key="remove_" + helpers.song_id(song)):
            helpers.toggle_like(song, song["vibe"])
            st.rerun()
