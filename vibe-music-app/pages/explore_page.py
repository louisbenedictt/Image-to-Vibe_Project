# Explore page: the songs picked for the uploaded photo
import streamlit as st

import helpers
from helpers import VIBES

st.title("Your Vibe and Music")

result = st.session_state.result
if result is None:
    st.info("You have not uploaded a photo yet")
    if st.button("Detect a photo's vibe", type="primary", icon=":material/photo_camera:"):
        st.switch_page("pages/detect_page.py")
    st.stop()

top_vibe = list(result["vibes"])[0]
vibe = VIBES[top_vibe]
songs = result["songs"]

# Top pick
vibes, song = st.columns([1, 2], gap="large")
with vibes:
    st.image(result["photo"], width="stretch")
    helpers.vibe_banner(top_vibe, f"{vibe['name']} vibes")
with song:
    st.caption("RECOMMENDED SONG")
    helpers.show_song(songs[0], top_vibe, key="like_0", autoplay=True)

# Other recommendations
st.divider()
st.header("Explore more songs for you")

columns = st.columns(2, gap="large")
for i, song in enumerate(songs[1:]):
    with columns[i % 2]:
        with st.container(border=True):
            helpers.show_song(song, top_vibe, key=f"like_{i + 1}")
