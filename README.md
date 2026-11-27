# Sriram Teja Tube (own build)
YouTube videos recommended in Hacker News comments, wrapped in a YouTube-style UI. No accounts; taste is stored in localStorage.

    python3 pipeline/fetch_hn.py 2007   # ~10-30 min, writes data/raw_comments.jsonl
    python3 pipeline/build.py 2         # min distinct recommenders; writes site/data.json
    cd site && python3 -m http.server 8000

Keys: arrows/hjkl move, Enter play, Esc close, / search, r reshuffle.
Next steps: LLM spam filter + topic tagging (Claude), YouTube Data API for views/duration, deploy site/ as static files.
