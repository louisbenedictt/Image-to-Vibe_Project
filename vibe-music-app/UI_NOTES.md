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

Put `Predictor.py`, `vibe_model.keras`, `class_names.json` and `songs.csv` in the same folder.
Until they are there, the app runs in demo mode with made-up scores.

## Run

```
pip install streamlit tensorflow pillow pandas
streamlit run main.py
```

## songs.csv

| Column | Needed? | Example |
|---|---|---|
| `title` | yes | Golden Hour |
| `artist` | yes | JVKE |
| `vibe` | yes | `sunset` (several: `sunset;nature`) |
| `youtube_link` | for the video | `https://www.youtube.com/watch?v=...` |
| `start_sec` | no | `45` (start the video at the chorus) |

If the team writes `recommender.py` with `recommend(vibes, how_many)`, the app uses it automatically.

## Streamlit features used

`st.title`, `st.header`, `st.write`, `st.columns`, `st.container(border=True)`, `st.expander`,
`st.file_uploader`, `st.image`, `st.progress`, `st.button`, `st.link_button`, `st.video`,
`st.session_state`, `st.navigation` / `st.Page`, `st.switch_page`.
