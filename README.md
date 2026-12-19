# lapro-content

Instagram content pipeline for LAPRO (@lapro.app). It lives apart from the app repo.

| Folder | What |
|---|---|
| `directives/` | SOPs: `daily_content.md` (daily drafts), `lead_monitor.md` (comment → DM) |
| `content/style-guide.md` | the LAPRO Instagram look |
| `content/posts/YYYY-MM-DD/<slug>/` | each post: json spec, sources, credits, renders, approval status |
| `content/assets/` | `manifest.json` + `credits.csv` (licensed stock), `derived/` (engravings), `screens/` (LAPRO app) |
| `execution/` | `fetch_assets.py`, `engrave.py`, `build_reel.py` (Kokoro voice + SFX + timing) |
| `studio/` | Remotion project: `render.mjs <post folder>` renders slides and reel |
| `scripts/comment_monitor.py` + `.github/workflows/lead-monitor.yml` | lead automation |

## Make a post by hand
```
python -I execution/fetch_assets.py content/assets/manifest.json
.venv/Scripts/python -I execution/build_reel.py content/posts/<date>/<slug>/reel.json
cd studio && node render.mjs ../content/posts/<date>/<slug>
```

Scheduled tasks in the desktop app make one reel at 7, 11, 15 and 18h and one carousel at 12 and 17h. Each one **publishes automatically** through `execution/publish_post.py` once its quality gate passes.

Local-only (gitignored): `.venv/`, `.models/` (Kokoro model, 340 MB), `content/assets/stock/` (re-fetch with `fetch_assets.py`).
