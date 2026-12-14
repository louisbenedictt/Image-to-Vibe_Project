"""Explore page: the songs picked for the uploaded photo."""
import streamlit as st

import helpers
from helpers import VIBES

st.title("Your music")

result = st.session_state.result
if result is None:
    st.info("You have not uploaded a photo yet.")
    if st.button("Detect a photo's vibe", type="primary", icon=":material/photo_camera:"):
        st.switch_page("pages/detect_page.py")
    st.stop()  # nothing else to show on this page

top_vibe = list(result["vibes"])[0]
vibe = VIBES[top_vibe]
songs = result["songs"]

# ----- Top pick: the photo on the left, the first song on the right -----
left, right = st.columns([1, 2], gap="large")
with left:
    st.image(result["photo"], width="stretch")
    helpers.vibe_banner(top_vibe, f"{vibe['name']} vibes")
with right:
    st.caption("TOP PICK")
    helpers.show_song(songs[0], top_vibe, key="like_0", autoplay=True)

# ----- The other songs, 2 per row -----
st.divider()
st.header("More songs for you")

columns = st.columns(2, gap="large")
for i, song in enumerate(songs[1:]):
    with columns[i % 2]:              # 0 -> left, 1 -> right, 2 -> left, ...
        with st.container(border=True):
            helpers.show_song(song, top_vibe, key=f"like_{i + 1}")
