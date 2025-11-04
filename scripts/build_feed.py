#!/usr/bin/env python3
"""Generate a static RSS dashboard page using feedparser."""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from html import escape
from pathlib import Path
from time import mktime
from typing import Any, Dict, List, Sequence

import feedparser

ROOT = Path(__file__).resolve().parents[1]
FEEDS_FILE = ROOT / "feeds.json"
OUTPUT_DIR = ROOT / "dist"
OUTPUT_FILE = OUTPUT_DIR / "index.html"


@dataclass
class Entry:
    title: str
    link: str
    published: str
    summary: str


@dataclass
class FeedSection:
    name: str
    home_url: str
    entries: List[Entry]


def load_feeds_config() -> Sequence[Dict[str, Any]]:
    if not FEEDS_FILE.exists():
        raise FileNotFoundError(f"Missing feeds configuration: {FEEDS_FILE}")

    with FEEDS_FILE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, list):
        raise ValueError("feeds.json must contain a list of feeds")

    return data


def parse_feed(feed_cfg: Dict[str, Any]) -> FeedSection:
    name = feed_cfg.get("name", "Untitled Feed")
    url = feed_cfg.get("url")
    if not url:
        raise ValueError(f"Feed '{name}' is missing a 'url' property")

    max_items = int(feed_cfg.get("max_items", 20))
    parsed = feedparser.parse(url)

    if getattr(parsed, "bozo", False):
      print(
        f"Warning: Feed '{name}' raised a parsing error: {parsed.bozo_exception}",
        file=sys.stderr,
      )

    status = getattr(parsed, "status", None)
    if status and status >= 400:
      print(
        f"Warning: Feed '{name}' responded with HTTP {status}",
        file=sys.stderr,
      )

    feed_link = getattr(parsed.feed, "link", url)
    entries: List[Entry] = []

    for entry in parsed.entries[:max_items]:
        title = entry.get("title", "No title")
        link = entry.get("link", url)
        published = format_published(entry)
        summary = clean_summary(entry.get("summary") or entry.get("description") or "")

        entries.append(Entry(title=title, link=link, published=published, summary=summary))

    return FeedSection(name=name, home_url=feed_link, entries=entries)


def format_published(entry: Dict[str, Any]) -> str:
    time_struct = entry.get("published_parsed") or entry.get("updated_parsed")
    if not time_struct:
        return ""

    dt = datetime.fromtimestamp(mktime(time_struct))
    return dt.strftime("%Y-%m-%d %H:%M")


def clean_summary(raw: str) -> str:
    if not raw:
        return ""

    no_tags = re.sub(r"<[^>]+>", "", raw)
    collapsed = re.sub(r"\s+", " ", no_tags).strip()
    if len(collapsed) > 320:
        return f"{collapsed[:317]}..."
    return collapsed


def render_feed_sections(sections: Sequence[FeedSection]) -> str:
    rendered: List[str] = []
    for section in sections:
        rendered.append(
            """
            <section class="feed-section" data-feed="{feed_name}">
              <header class="feed-section__header">
                <h2><a href="{feed_home}" target="_blank" rel="noopener noreferrer">{feed_title}</a></h2>
                <span class="feed-section__count">{count} items</span>
              </header>
              <div class="feed-section__entries">
                {entries}
              </div>
            </section>
            """.format(
                feed_name=escape(section.name),
                feed_home=escape(section.home_url or "#"),
                feed_title=escape(section.name),
                count=len(section.entries),
                entries="\n".join(render_entry(section.name, entry) for entry in section.entries)
                or '<p class="feed-empty">No items available.</p>',
            )
        )
    return "\n".join(rendered)


def render_entry(feed_name: str, entry: Entry) -> str:
    published = f'<time class="feed-entry__date">{escape(entry.published)}</time>' if entry.published else ""
    summary = f'<p class="feed-entry__summary">{escape(entry.summary)}</p>' if entry.summary else ""
    return (
        """
        <article class="feed-entry" data-feed="{feed_name}">
          <h3 class="feed-entry__title"><a href="{link}" target="_blank" rel="noopener noreferrer">{title}</a></h3>
          {published}
          {summary}
        </article>
        """
    ).format(
        feed_name=escape(feed_name),
        link=escape(entry.link),
        title=escape(entry.title),
        published=published,
        summary=summary,
    )


def build_html(sections: Sequence[FeedSection]) -> str:
    generated_at = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    feed_sections_html = render_feed_sections(sections)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Arsser Feed Board</title>
  <style>
    :root {{
      color-scheme: light dark;
      --bg: #f6f7f9;
      --card-bg: #ffffff;
      --accent: #0a65ff;
      --text: #1c1f26;
      --muted: #606774;
      --border: rgba(28, 31, 38, 0.08);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100vh;
    }}
    header.page-header {{
      padding: 24px;
      background: linear-gradient(135deg, #0a65ff, #6a8dff);
      color: #ffffff;
    }}
    header.page-header h1 {{ margin: 0 0 12px; font-size: 2rem; }}
    header.page-header p {{ margin: 0; opacity: 0.9; }}
    main {{
      padding: 24px;
      max-width: 1200px;
      margin: 0 auto;
      display: grid;
      gap: 24px;
    }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;
    }}
    .toolbar input[type="search"],
    .toolbar select {{
      padding: 10px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: #ffffff;
      min-width: 200px;
      font-size: 0.95rem;
    }}
    .feed-section {{
      background: var(--card-bg);
      border-radius: 16px;
      border: 1px solid var(--border);
      padding: 20px;
      box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
    }}
    .feed-section__header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 12px;
      margin-bottom: 16px;
    }}
    .feed-section__header h2 {{
      margin: 0;
      font-size: 1.3rem;
    }}
    .feed-section__header a {{
      color: var(--accent);
      text-decoration: none;
    }}
    .feed-section__header a:hover {{ text-decoration: underline; }}
    .feed-section__count {{
      color: var(--muted);
      font-size: 0.85rem;
    }}
    .feed-entry {{
      padding: 14px 16px;
      border-radius: 12px;
      transition: background 0.2s ease;
    }}
    .feed-entry:hover {{
      background: rgba(10, 101, 255, 0.06);
    }}
    .feed-entry__title {{
      margin: 0 0 6px;
      font-size: 1.1rem;
    }}
    .feed-entry__title a {{
      color: inherit;
      text-decoration: none;
    }}
    .feed-entry__title a:hover {{ text-decoration: underline; }}
    .feed-entry__date {{
      display: inline-block;
      font-size: 0.85rem;
      color: var(--muted);
      margin-bottom: 8px;
    }}
    .feed-entry__summary {{
      margin: 0;
      line-height: 1.4;
      color: var(--muted);
    }}
    .feed-empty {{
      margin: 0;
      color: var(--muted);
      font-style: italic;
    }}
    footer {{
      padding: 24px;
      text-align: center;
      color: var(--muted);
      font-size: 0.85rem;
    }}
    @media (max-width: 768px) {{
      main {{ padding: 16px; }}
      header.page-header {{ padding: 20px; }}
    }}
  </style>
</head>
<body>
  <header class="page-header">
    <h1>Arsser Feed Board</h1>
    <p>Personalized snapshot across your RSS sources. Updated {generated_at}.</p>
  </header>
  <main>
    <div class="toolbar">
      <input id="search" type="search" placeholder="Search titles and summaries" aria-label="Search entries">
      <select id="feed-filter" aria-label="Filter by feed">
        <option value="all">All feeds</option>
        {''.join(f'<option value="{escape(section.name)}">{escape(section.name)}</option>' for section in sections)}
      </select>
    </div>
    {feed_sections_html}
  </main>
  <footer>
    Built with <a href="https://feedparser.readthedocs.io/en/latest/" target="_blank" rel="noopener noreferrer">feedparser</a>. Customize feeds in <code>feeds.json</code> and regenerate via <code>python scripts/build_feed.py</code>.
  </footer>
  <script>
    const searchInput = document.getElementById('search');
    const feedFilter = document.getElementById('feed-filter');
    const entries = Array.from(document.querySelectorAll('.feed-entry'));
    const sections = Array.from(document.querySelectorAll('.feed-section'));

    function applyFilters() {{
      const query = searchInput.value.trim().toLowerCase();
      const feed = feedFilter.value;

      entries.forEach(entry => {{
        const matchesFeed = feed === 'all' || entry.dataset.feed === feed;
        const text = entry.innerText.toLowerCase();
        const matchesSearch = !query || text.includes(query);
        entry.style.display = matchesFeed && matchesSearch ? '' : 'none';
      }});

      sections.forEach(section => {{
        const visibleEntries = Array.from(section.querySelectorAll('.feed-entry')).some(entry => entry.style.display !== 'none');
        section.style.display = visibleEntries ? '' : 'none';
      }});
    }}

    searchInput.addEventListener('input', applyFilters);
    feedFilter.addEventListener('change', applyFilters);
  </script>
</body>
</html>
"""


def main() -> None:
    feeds_config = load_feeds_config()
    sections = [parse_feed(feed_cfg) for feed_cfg in feeds_config]

    html_output = build_html(sections)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(html_output, encoding="utf-8")
    print(f"Generated {OUTPUT_FILE.relative_to(ROOT)} with {sum(len(section.entries) for section in sections)} entries.")


if __name__ == "__main__":
    main()
