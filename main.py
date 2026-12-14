"""VibeLens: start here.

Run the app with:
    streamlit run main.py
or press VS Code's Run button (it does the same thing, see below).

This file sets up the page, loads our CSS, remembers data between clicks
(st.session_state) and adds the navigation bar at the top.

AI disclosure: written with help from Claude (Anthropic), reviewed by the team.
"""
import subprocess
import sys
from pathlib import Path

import streamlit as st
from streamlit import runtime

# If you start this file with plain Python (VS Code's Run button or
# "python main.py"), Streamlit is not running yet. So we start
# "streamlit run main.py" for you, from this folder, and stop here.
if not runtime.exists():
    app_folder = Path(__file__).parent
    subprocess.run([sys.executable, "-m", "streamlit", "run", "main.py"], cwd=app_folder)
    sys.exit()

import helpers

# Must be the first Streamlit command.
st.set_page_config(page_title="VibeLens", layout="wide")

helpers.load_css()

# st.session_state keeps values while the user clicks around the app.
if "result" not in st.session_state:
    st.session_state.result = None              # filled in after a photo is analysed
if "liked" not in st.session_state:
    st.session_state.liked = helpers.load_liked()   # songs saved on the History page

# The 4 pages, shown as a navigation bar at the top.
home = st.Page("pages/home_page.py", title="Home", icon=":material/home:", default=True)
detect = st.Page("pages/detect_page.py", title="Detect Vibe", icon=":material/photo_camera:")
explore = st.Page("pages/explore_page.py", title="Explore", icon=":material/headphones:")
history = st.Page("pages/history_page.py", title="History", icon=":material/favorite:")

page = st.navigation([home, detect, explore, history], position="top")
page.run()

# Footer, shown under every page.
st.divider()
st.caption("VibeLens · AIT102 Python & TensorFlow group project · Xiamen University Malaysia")
