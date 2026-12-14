import subprocess
import sys
from pathlib import Path

import streamlit as st
from streamlit import runtime

if not runtime.exists():
    app_folder = Path(__file__).parent
    subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"], cwd=app_folder)
    sys.exit()

import helpers

st.set_page_config(page_title="VibeLens", layout="wide") # knp hrs muncul pertama kali

helpers.load_css() # load the css style for the UI

if "result" not in st.session_state:
    st.session_state.result = None # filled in after a photo is analysed
if "liked" not in st.session_state:
    st.session_state.liked = helpers.load_liked() # saving songs to the History Page

# 4 pages from the application, shown as a navigation bar at the top
home = st.Page("pages/home_page.py", title="Home", icon=":material/home:", default=True)
detect = st.Page("pages/detect_page.py", title="Detect Vibe", icon=":material/photo_camera:")
explore = st.Page("pages/explore_page.py", title="Explore", icon=":material/headphones:")
history = st.Page("pages/history_page.py", title="History", icon=":material/favorite:")

page = st.navigation([home, detect, explore, history], position="top")
page.run()

# Footer on every page
st.divider()
st.caption("VibeLens - AIT102 Python & TensorFlow Programming Project - Xiamen University Malaysia")
