# Arsser

Static RSS feed dashboard powered by [feedparser](https://feedparser.readthedocs.io/).

## Quick start

1. Create a Python virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Customize the RSS sources listed in `feeds.json`.
3. Generate the static page:
   ```bash
   python scripts/build_feed.py
   ```
4. Open `dist/index.html` in your browser.

## Configuration

- `feeds.json` – list of feed objects with `name`, `url`, and optional `max_items` keys.
- `scripts/build_feed.py` – pulls the feeds, normalizes entries, and writes the HTML dashboard.

Regenerate the page whenever the feed list changes or you want fresh content.
