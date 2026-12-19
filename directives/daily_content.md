# Directive: daily LAPRO Instagram content (2 carousels + 4 reels)

**Goal:** each morning, make 6 pieces for @lapro.app in the LAPRO style, ready for the user to approve. **Never post.** Posting happens only in a separate step after the user says yes in chat, piece by piece, until they say otherwise.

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
   - `viral-hook-writer` + `ab-hook-tester`: write hooks, plus the alternate hooks for trial-reel testing.
   - `analytics-readout` on our own results: read-only Composio calls `INSTAGRAM_GET_IG_USER_MEDIA` (fields incl. `like_count,comments_count,saved_count,shares_count,total_views_count`) and `INSTAGRAM_GET_USER_INSIGHTS`. Note what's working on @lapro.app and lean into it.
   - Cite every outlier you learned from (URL plus what you took from it). Take **structure and pacing only**. Never copy another creator's words, visuals, footage or audio.
   - **Not allowed:** Agent Reach (the user chose to skip it), cookie or login scraping, paid Composio "instant" tools or Apify runs without the user's approval, and any Instagram write tool.
1. **Pick 6 topics** across the series (RACE LAB, TAPER SCIENCE, SPLIT SCHOOL, POOL NOTES): 2 for carousels and 4 for reels, grounded in research.md. Reels 1–4 can share one body and test different hooks (the trial-reels method), or cover different topics.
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
   - `.venv/Scripts/python -I execution/build_reel.py <post>/reel.json` (Kokoro voice `af_heart`, synthesised SFX, **no music**: the user adds their own)
   - `cd studio && node render.mjs ../<post>`. If the first render fails with a CancelledError, run it once more (the fonts sometimes load slowly).
6. **Check every output yourself**: look at every slide and a frame sheet of every reel. Look for text overflow, text in the bottom 380 px of a reel, more than one accent per frame, and missing source lines. Fix and re-render.
7. **Write** `credits.csv`, `caption.txt` and `status.<kind>.json` = `{"state":"awaiting_approval"}` for each piece.
8. **Write** `content/posts/YYYY-MM-DD/APPROVAL.md`: a short "what research said" summary (top 3 findings with links), then a table of the 6 pieces (file paths, caption, sources, the CTA keyword if any) and the line "Reply 'approve <slug>' to post, or tell me what to change." End the run by summarising that file.

## CTA keywords
A carousel CTA keyword must have a matching rule in `content/metrics/auto_responses.json`, and its DM resource must exist. If no resource exists, skip the CTA slide and use a plain "save this for taper week" ending.

## Audience rules
LAPRO users include swimmers aged 13–17. No body image, weight, diet, supplements or medical claims. No fake testimonials, user counts or "#1" claims.

## Learnings
- 2026-12-19: Remotion's first `renderStill` can fail with CancelledError while Google fonts load; a rerun passes.
- 2026-12-19: Kokoro reads lines at about 2.7 words/s. A 60-word script is about 22 s with padding.
