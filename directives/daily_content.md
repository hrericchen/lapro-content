# Directive: daily LAPRO Instagram content (2 carousels + 4 reels)

**Goal:** make 6 pieces a day for @lapro.app in the LAPRO style, **one piece per scheduled run**, then **publish it automatically** once it passes every check (the user switched off manual approval on 2026-12-19).

## Run cadence (desktop scheduled tasks, local time)
| Time | Task | Makes |
|---|---|---|
| 07:00, 11:00, 15:00, 18:00 | `lapro-daily-instagram` (reels) | 1 reel per run |
| 12:00, 17:00 | `lapro-carousel-drafts` | 1 carousel per run |

- **Research once a day.** The first run of the day writes `content/posts/YYYY-MM-DD/research.md` (step 0). Later runs read it and add to it only if they need more, e.g. the first carousel run adds carousel-specific outliers.
- **Each run makes exactly one piece**, then adds a row for it to `content/posts/YYYY-MM-DD/APPROVAL.md` (create the file if it's missing). Check today's folder, `topics.md` and `hooks.md` first, so it never repeats anything made earlier today.
- Reels made the same day may share a topic only as trial-reel hook variants (same body, new first 2.5 s). Otherwise each run takes a new topic.

Each run ends by publishing its piece with `execution/publish_post.py` (see step 9). The script's gate blocks anything incomplete.

## Inputs
- `content/style-guide.md`: layout, colours, type, reel grammar, copy voice. Follow it exactly.
- `content/topics.md` and `content/hooks.md`: topics and hooks already used (append each day).
- Licensed footage in `content/assets/stock/` plus `content/assets/manifest.json` and `credits.csv`.
- LAPRO's own app screens in `content/assets/screens/` (always marked sample data when they show sample data).

## Steps
0. **Research first. Write the findings to `content/posts/YYYY-MM-DD/research.md`** before you pick anything. Use the content skills the user installed (plugin `claude-content-skills`):
   - `trend-spotter`: formats, angles and sounds breaking in swimming / endurance-sport / sports-app content this week. Note which fit LAPRO and which to skip.
   - `content-research` and `viral-carousel`: find outlier reels and carousels in the niche (swim coaches, swim clubs, swim-training apps, endurance-training creators). Record each one's hook, format, length and why it worked. Use public pages via WebSearch. Use `reel-analyzer` on a public reel link when you can open it.
   - `virality` and `going-viral`: decide the goal (saves, shares or follows) and the emotion for each piece.
   - **`viral-hooks`** (the user's chosen hook skill; `~/.claude/skills/viral-hooks`, 100 formulas) for every reel hook: get its 3 variants, pick one, and use the others as trial-reel alternates. Fill each formula with LAPRO's own sourced facts. Never use its health, diet or invented-stat example templates (e.g. ferritin, protein, "a stranger sent me $10,000"). `viral-hook-writer` + `ab-hook-tester` are backups.
   - Watch `inspiration/` (the user's reference reels) and match one of the structures listed in the style guide's "Inspiration reels".
   - `analytics-readout` on our own results: read-only Composio calls `INSTAGRAM_GET_IG_USER_MEDIA` (fields incl. `like_count,comments_count,saved_count,shares_count,total_views_count`) and `INSTAGRAM_GET_USER_INSIGHTS`. Note what's working on @lapro.app and lean into it.
   - Cite every outlier you learned from (URL plus what you took from it). Take **structure and pacing only**. Never copy another creator's words, visuals, footage or audio.
   - **Not allowed:** Agent Reach (the user chose to skip it), cookie or login scraping, paid Composio "instant" tools or Apify runs without the user's approval, and any Instagram write tool.
1. **Pick this run's topic** from the series (RACE LAB, TAPER SCIENCE, SPLIT SCHOOL, POOL NOTES), grounded in research.md. Rotate the series across the day.
   **Every piece must be unique.** Check `content/topics.md` and `content/hooks.md` first:
   - no topic repeated within 30 days, and no hook line ever reused (log every hook in `content/hooks.md`);
   - vary the format: don't use the same carousel slide-type order two days running, rotate the reel structure (beat order, kinetic vs list vs proof emphasis, ground colour), and change the cover kicker ("the art of" is not the default);
   - no footage clip used as a hook clip twice in 14 days; fetch new licensed clips when the library runs thin;
   - a different stat set each day (a source may repeat, the same claim may not).
2. **Research the facts.** Every number needs a real, checkable source: a peer-reviewed paper, a governing body (World Aquatics, USA Swimming, Swimming Canada, British Swimming), or a published book. Open the source and confirm the number. If you can't confirm it, drop the stat. Write `sources.md` for each piece.
3. **Footage.** Reuse clips in `content/assets/stock/` where they fit. If new clips are needed, take them only from Pexels, Pixabay or Unsplash. Add them to `manifest.json` and run `python -I execution/fetch_assets.py content/assets/manifest.json`, which logs `credits.csv`. Rules:
   - No real named athletes, no meet/broadcast footage, no recognisable faces implying endorsement (Pexels licence). Prefer swimmers in caps and goggles, underwater, from behind or in silhouette.
   - Under-18-looking subjects only in neutral training shots.
4. **Write the data files** in `content/posts/YYYY-MM-DD/<slug>/`:
   - carousels: `carousel.json` (see `content/posts/2026-12-19/taper-week/carousel.json`). Cover illustrations come from `execution/engrave.py` on a licensed photo.
   - reels: `reel.json` (see the same folder). 15–25 s. `vo` is the spoken text (numbers written as words); captions show the digits.
5. **Build and render**:
   - `.venv/Scripts/python -I execution/build_reel.py <post>/reel.json` (Kokoro voice `af_heart`, synthesised SFX, plus a licensed music bed: `python -I execution/find_music.py list <mood/genre>` → `find_music.py add <id>` → `fetch_assets.py`, then set `music` in reel.json)
   - `cd studio && node render.mjs ../<post>`. If the first render fails with a CancelledError, run it once more (the fonts sometimes load slowly).
6. **Check every output yourself**: look at every slide and a frame sheet of every reel. Look for text overflow, text in the bottom 380 px of a reel, more than one accent per frame, missing source lines on carousels, and **any source text on a reel** (reels show no sources). Fix and re-render.
7. **Write** `credits.csv`, `caption.<kind>.txt` and `status.<kind>.json` = `{"state":"ready"}` for each piece.
8. **Write** `content/posts/YYYY-MM-DD/APPROVAL.md`: a short "what research said" summary (top 3 findings with links), then a table of the 6 pieces (file paths, caption, sources, the CTA keyword if any) and, after step 9, its posted link or why it was held. End the run by summarising that file.

9. **Publish**: `python -I execution/publish_post.py <post folder> reel|carousel`. It runs a gate (sources, credits, caption, slide count, reel size and length, CTA rule, quota, not already posted), uploads through Composio, publishes, and writes the permalink to `status.<kind>.json` and `content/metrics/posted.csv`, then commits and pushes **only** `posted.csv` to GitHub (the user wants it stored there). A reel caption that mentions sources fails the gate.
   - If the gate fails, fix what it lists and run it once more. If it still fails, leave the piece `needs_fix` and say so in APPROVAL.md. Never bypass the gate.
   - If a publish is left in state `publishing`, don't retry: check @lapro.app for the post first, or it may double-post.

## CTA keywords
A carousel CTA keyword must have a matching rule in `content/metrics/auto_responses.json`, and its DM resource must exist. If no resource exists, skip the CTA slide and use a plain "save this for taper week" ending.

## Audience rules
LAPRO users include swimmers aged 13–17. No body image, weight, diet, supplements or medical claims. No fake testimonials, user counts or "#1" claims.

## Learnings
- 2026-12-19: Remotion's first `renderStill` can fail with CancelledError while Google fonts load; a rerun passes.
- 2026-12-19: Kokoro reads lines at about 2.7 words/s. A 60-word script is about 22 s with padding.
- 2026-12-21: WebFetch can't parse PDFs (returns raw bytes); the file is saved under the session's tool-results folder, and `pdftotext -layout` (on PATH in Git Bash) extracts it. Composio INSTAGRAM_* read tools may not be exposed in a scheduled session; note it in research.md rather than guessing.
- 2026-12-21: carousel.json only supports slide kinds cover, stats, list, table, cta. For a no-CTA "save this" ending, use a final `list` slide.
