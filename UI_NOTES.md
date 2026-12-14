# VibeLens UI notes

AI disclosure: the UI code was written with help from Claude (Anthropic) and reviewed by the team.

## Files

```
vibe-music-app/
├── main.py                 start here: page setup + navigation bar
├── helpers.py              vibes, model, songs, like button (shared by all pages)
├── style.css               hero banner, vibe cards, vibe banner
├── pages/
│   ├── home_page.py
│   ├── detect_page.py      upload a photo, see the vibe scores
│   ├── explore_page.py     the recommended songs
│   └── history_page.py     liked songs
└── .streamlit/config.toml  colours + font of the whole app
```

The app also needs `Predictor.py`, `vibe_model.keras`, `class_names.json`, `songs.csv`,
`recommended.py` and `load_songs.py` in the same folder.
If the model is missing, the app runs in demo mode with made-up scores.

## Run

```
pip install -r requirements.txt
streamlit run main.py
```

## songs.csv

Made by `load_songs.py`. Columns: `title`, `artist`, `youtube_link`, `vibes`, `energy`
(`start_sec` is optional: where the video starts, in seconds).

`helpers.recommend()` calls `recommended.recommend(vibes, how_many)`, which reads
`songs.csv` through `load_songs.load_songs()` and returns the main song first.

## Streamlit features used

`st.title`, `st.header`, `st.write`, `st.columns`, `st.container(border=True)`, `st.expander`,
`st.file_uploader`, `st.image`, `st.progress`, `st.button`, `st.link_button`, `st.video`,
`st.session_state`, `st.navigation` / `st.Page`, `st.switch_page`.
