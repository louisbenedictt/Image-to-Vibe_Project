"""Home page: what VibeLens does, the 4 vibes, tools used and about us."""
import streamlit as st

from helpers import VIBES

# ----- Hero banner (its moving colours are in style.css) -----
st.markdown(
    """
    <div class="hero">
        <h1>Get your best photo the best music</h1>
        <p>Upload a photo, let our TensorFlow model read its mood, and get songs that match it.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write("")  # a bit of empty space
left, middle, right = st.columns([2, 1, 2])
with middle:
    if st.button("Get started", type="primary", icon=":material/arrow_forward:", width="stretch"):
        st.switch_page("pages/detect_page.py")

# ----- How it works: 3 steps side by side -----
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

# ----- The 4 vibes: a coloured card each -----
st.header("Supported vibes")

columns = st.columns(4)
for column, vibe in zip(columns, VIBES.values()):
    start, end = vibe["colors"]
    with column:
        st.markdown(
            f"""
            <div class="vibe-card" style="background: linear-gradient(135deg, {start}, {end})">
                <h3>{vibe['name']}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.expander("What does it look like?"):
            st.write(vibe["description"])
            st.caption(vibe["music"])

# ----- Tools we used -----
st.header("This project uses")

tools = [
    ("Python", "The language for the whole app"),
    ("TensorFlow", "Trains the MobileNetV2 vibe model"),
    ("Streamlit", "Turns our Python code into a website"),
    ("Figma", "Where we designed the UI"),
    ("Claude AI", "Helped write and review the UI code"),
]
columns = st.columns(len(tools))
for column, (name, text) in zip(columns, tools):
    with column:
        with st.container(border=True):
            st.markdown(f"**{name}**")
            st.caption(text)

# ----- About us -----
st.header("About us")
st.write(
    "VibeLens is our AIT102 Python & TensorFlow group project at Xiamen University "
    "Malaysia. A photo already carries a mood. Our TensorFlow model reads that mood "
    "and turns it into a playlist, so your memories get a soundtrack."
)
