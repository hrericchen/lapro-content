"""List or add licensed music for reels from Mixkit (Stock Music Free License).

Usage:
    python -I execution/find_music.py list energetic hip-hop      # moods/genres to browse
    python -I execution/find_music.py add 1004                    # add track 1004 to the manifest, then run fetch_assets.py

Why Mixkit: its Stock Music Free License (checked 2026-12-19 at https://mixkit.co/license/#musicFree) allows
"Social Media video posts" and "Online marketing ads", commercially, with no attribution. Not allowed: remixing a
track into a music-only track, claiming it, or registering it on a rights-management service (Content ID).
Pixabay music would also be licensed, but its pages refuse automated requests (403), so it is not used.

Instagram's in-app music library (the "trending audio") can't be attached through the publishing API, so the
music is mixed into the mp4 itself. Pick tracks that match the mood/genre research.md says is trending.

Slugs that exist: moods  upbeat energetic motivating lively uplifting happy dramatic
                  genres hip-hop edm electronica house funk pop trap (as /free-stock-music/<genre>/)
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "assets" / "manifest.json"
MOODS = {"upbeat", "energetic", "motivating", "lively", "uplifting", "happy", "dramatic", "driving", "positive"}
LICENCE = "Mixkit Stock Music Free License"
LICENCE_URL = "https://mixkit.co/license/#musicFree"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (lapro-content music-finder)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def parse(page: str, source_url: str) -> list[dict]:
    out = []
    for card in re.split(r'<div class="item-grid-card[ "]', page)[1:]:
        mid = re.search(r'data-audio-player-item-id-value="(\d+)"', card)
        mp3 = re.search(r'data-audio-player-preview-url-value="(https://assets\.mixkit\.co/music/[^"]+\.mp3)"', card)
        title = re.search(r'item-grid-card__title">\s*(.*?)\s*</h2>', card, re.S)
        author = re.search(r'music-preview__author">\s*by\s*(.*?)\s*</p>', card, re.S)
        tags = re.findall(r'class="meta-links__link"[^>]*>([^<]+)</a>', card)
        dur = re.search(r'>\s*(\d{1,2}:\d{2})\s*<', card)
        if mid and mp3 and title:
            out.append({"id": mid.group(1), "title": html.unescape(title.group(1)),
                        "artist": html.unescape(author.group(1)) if author else "",
                        "tags": [html.unescape(t) for t in tags][:6], "duration": dur.group(1) if dur else "",
                        "file_url": mp3.group(1), "page_url": source_url})
    return out


def listing(slugs: list[str]) -> list[dict]:
    seen, tracks = set(), []
    for s in slugs or ["energetic"]:
        url = f"https://mixkit.co/free-stock-music/{'mood/' if s in MOODS else ''}{s}/"
        try:
            for t in parse(get(url), url):
                if t["id"] not in seen:
                    seen.add(t["id"])
                    tracks.append(t)
        except Exception as e:  # a bad slug shouldn't stop the run
            print(f"skip {url}: {e}", file=sys.stderr)
    return tracks


def add(track_id: str) -> None:
    items = json.loads(MANIFEST.read_text(encoding="utf-8"))
    asset = f"music-mixkit-{track_id}.mp3"
    if any(i["asset"] == asset for i in items):
        print(f"{asset} already in manifest")
        return
    found = next((t for t in listing(["energetic", "upbeat", "motivating", "hip-hop", "edm", "electronica"])
                  if t["id"] == track_id), None)
    items.append({
        "asset": asset, "source_site": "Mixkit",
        "page_url": found["page_url"] if found else "https://mixkit.co/free-stock-music/",
        "file_url": f"https://assets.mixkit.co/music/{track_id}/{track_id}.mp3",
        "creator": (f'{found["title"]} by {found["artist"]}' if found else f"Mixkit track {track_id}"),
        "licence": LICENCE, "licence_url": LICENCE_URL,
    })
    MANIFEST.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"added {asset}; now run: python -I execution/fetch_assets.py content/assets/manifest.json")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "list":
        print(json.dumps(listing(sys.argv[2:]), indent=1, ensure_ascii=False))
    elif len(sys.argv) == 3 and sys.argv[1] == "add":
        add(sys.argv[2])
    else:
        sys.exit(__doc__)
