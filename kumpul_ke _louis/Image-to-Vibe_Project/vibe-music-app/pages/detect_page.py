"""Detect Vibe page: upload a photo and see how much of each vibe it has."""
import streamlit as st
from PIL import Image, UnidentifiedImageError

import helpers
from helpers import VIBES

st.title("Detect your photo's vibe")
st.write("Upload a photo and our TensorFlow model will tell you its mood.")

left, right = st.columns(2, gap="large")

# ----- Left side: upload the photo -----
with left:
    uploaded = st.file_uploader("Choose a photo", type=["jpg", "jpeg", "png"])

    if uploaded is not None:
        old_result = st.session_state.result
        # Streamlit runs this file again after every click,
        # so we only analyse the photo when it is a NEW one.
        if old_result is None or old_result["file_id"] != uploaded.file_id:
            try:
                photo = Image.open(uploaded)
            except UnidentifiedImageError:
                st.error("This file is not a working photo. Please try another one.")
                st.stop()

            with st.spinner("Listening to your photo..."):
                vibes = helpers.predict(photo)
                songs = helpers.recommend(vibes)

            # Save everything so the Explore page can use it too.
            st.session_state.result = {
                "file_id": uploaded.file_id,
                "photo": uploaded.getvalue(),
                "vibes": vibes,
                "songs": songs,
            }

    result = st.session_state.result
    if result is not None:
        st.image(result["photo"], width="stretch")

# ----- Right side: the results -----
with right:
    if result is None:
        st.info("Upload a photo on the left to see its vibe.")
    else:
        top_vibe = list(result["vibes"])[0]
        top_score = result["vibes"][top_vibe]
        vibe = VIBES[top_vibe]

        helpers.vibe_banner(top_vibe, f"{vibe['name']} · {top_score:.0f}%")

        if top_score >= 50:
            st.success(f"Mood matched! This photo has **{vibe['name']}** vibes.")
        else:
            st.warning(f"Mixed mood. This photo is closest to **{vibe['name']}**.")

        st.subheader("All 4 vibes")
        for vibe_key, score in result["vibes"].items():
            name = VIBES[vibe_key]["name"]
            st.progress(score / 100, text=f"{name}: {score:.0f}%")

        st.write("")
        if st.button("Explore your music", type="primary", icon=":material/headphones:",
                     width="stretch"):
            st.switch_page("pages/explore_page.py")

if not helpers.model_is_ready():
    st.caption("Demo mode: Predictor.py or vibe_model.keras is missing, so the scores are made up.")
