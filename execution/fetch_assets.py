"""Download licensed stock assets listed in a manifest and record their credits.

Usage:
    python execution/fetch_assets.py content/assets/manifest.json

The manifest is a JSON list of objects:
    {"asset": "starting-block.mp4", "source_site": "Pexels", "page_url": "...",
     "file_url": "...", "creator": "cottonbro", "licence": "Pexels License",
     "licence_url": "https://www.pexels.com/license/"}

Files land in content/assets/stock/. Existing files are skipped, so the script
is safe to re-run. Every asset is written to content/assets/credits.csv
(one row per asset, rewritten each run from the manifest).
Only add hosts you trust to ALLOWED_HOSTS.
"""
import csv
import datetime as dt
import json
import sys
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

ALLOWED_HOSTS = {"videos.pexels.com", "images.pexels.com", "cdn.pixabay.com", "images.unsplash.com", "assets.mixkit.co"}
ROOT = Path(__file__).resolve().parent.parent
STOCK = ROOT / "content" / "assets" / "stock"
CREDITS = ROOT / "content" / "assets" / "credits.csv"
FIELDS = ["asset", "source_site", "page_url", "file_url", "creator", "licence", "licence_url", "downloaded_on"]


def download(url: str, dest: Path) -> None:
    host = urlparse(url).hostname
    if host not in ALLOWED_HOSTS:
        raise SystemExit(f"Refusing host {host!r}: not in ALLOWED_HOSTS")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (asset-fetch)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


def main(manifest_path: str) -> None:
    items = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    STOCK.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    rows = []
    for it in items:
        dest = STOCK / it["asset"]
        if dest.exists() and dest.stat().st_size > 0:
            print(f"skip  {it['asset']} (exists)")
        else:
            print(f"get   {it['asset']} <- {it['file_url']}")
            download(it["file_url"], dest)
        print(f"      {dest.stat().st_size / 1e6:.1f} MB")
        rows.append({k: it.get(k, "") for k in FIELDS} | {"downloaded_on": it.get("downloaded_on", today)})
    with open(CREDITS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"credits -> {CREDITS} ({len(rows)} rows)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
