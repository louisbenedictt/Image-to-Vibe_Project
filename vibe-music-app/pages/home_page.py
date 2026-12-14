# Home page: Introduction to the system and features
import streamlit as st
from helpers import VIBES

# Hero Banner
st.markdown(
    """
    <div class="hero">
        <h1>Get your best photo the best music</h1>
        <p>Upload your photo, using TensorFlow model predicting its vibe, and get songs that match with it!</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.write("")
left, middle, right = st.columns([2, 1, 2])
with middle:
    if st.button("Get started!", type="primary", icon=":material/arrow_forward:", width="stretch"):
        st.switch_page("pages/detect_page.py")

# How it works
st.header("How It Works")

steps = [
    ("1. Upload a Photo", "Pick any JPG or PNG photo that need a song!"),
    ("2. TensorFlow Model", "Using MobileNetV2 as its base, scoring the photo on 4 vibes."),
    ("3. Get your Songs", "Like the recommended songs that match the strongest vibe!"),
]
columns = st.columns(3)
for column, (title, text) in zip(columns, steps):
    with column:
        with st.container(border=True):
            st.subheader(title)
            st.write(text)

# Supported Vibes
st.header("Supported Vibes")

columns = st.columns(4)
for column, vibe in zip(columns, VIBES.values()):
    start, end = vibe["colors"]
    with column:
        st.markdown(
            f"""
            <div class="vibe-card" style="background: linear-gradient(135deg, {start}, {end})">
                <div style="font-size: 1.5rem; font-weight: 700; color: white;">{vibe['name']}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        with st.expander("What kind of photo and music?"):
            st.write(vibe["description"])
            st.caption(vibe["music"])

# Tools 
st.header("The Project Uses")

tools = [
    ("Python", "The language used for the whole app"),
    ("Ms. Excel", "To collect songs and images dataset"),
    ("TensorFlow", "Trains the MobileNetV2 vibe model"),
    ("Streamlit", "Connects the backend logic with the UI"),
    ("Figma", "Designs the UI"),
]
columns = st.columns(len(tools))
for column, (name, text) in zip(columns, tools):
    with column:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(text)

# About Us
st.header("About us")
st.write(
    "VibeLens is the project for AIT102 Python & TensorFlow Programming course at Xiamen University Malaysia. A photo already carries a mood. Our TensorFlow model reads the mood and turns it into choice of songs, Leaving trace of memories for your photos!"
)
