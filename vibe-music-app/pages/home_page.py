"Home page: Introduction to the system and features"
import streamlit as st
from helpers import VIBES

# Hero Banner
st.markdown(
    """
    <div class="hero">
        <h1>Get your best photo the best music</h1>
        <p>Upload a photo, let our TensorFlow model read its mood, and get songs that match it.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")
left, middle, right = st.columns([2, 1, 2])
with middle:
    if st.button("Get started", type="primary", icon=":material/arrow_forward:", width="stretch"):
        st.switch_page("pages/detect_page.py")

# How it works
st.header("How it works")

steps = [
    ("1. Upload a photo", "Pick any JPG or PNG photo that needs a soundtrack."),
    ("2. TensorFlow reads it", "Our model scores the photo on 4 vibes."),
    ("3. Get your songs", "We pick 5 songs that match the strongest vibe."),
]
columns = st.columns(3)
for column, (title, text) in zip(columns, steps):
    with column:
        with st.container(border=True):
            st.subheader(title)
            st.write(text)

# Supported Vibes
st.header("Supported vibes")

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
            unsafe_allow_html=True,
        )
        with st.expander("What does it look like?"):
            st.write(vibe["description"])
            st.caption(vibe["music"])

# Tools 
st.header("This project uses")

tools = [
    ("Python", "The language for the whole app"),
    ("Ms.Excel", "To collect song list and the dataset"),
    ("TensorFlow", "Trains the MobileNetV2 vibe model"),
    ("Streamlit", "Turns our Python code into a website"),
    ("Figma", "Where we designed the UI"),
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
    "VibeLens is our AIT102 Python & TensorFlow group project at Xiamen University "
    "Malaysia. A photo already carries a mood. Our TensorFlow model reads that mood "
    "and turns it into a playlist, so your memories get a soundtrack."
)
