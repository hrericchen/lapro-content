# Directive: daily LAPRO Instagram content (2 carousels + 4 reels)

**Goal:** each morning, make 6 pieces for @lapro.app in the LAPRO style, ready for the user to approve. **Never post.** Posting happens only in a separate step after the user says yes in chat, piece by piece, until they say otherwise.

## Inputs
- `content/style-guide.md`: layout, colours, type, reel grammar, copy voice. Follow it exactly.
- `content/topics.md`: topics already used (append each day; don't repeat a topic within 30 days).
- Licensed footage in `content/assets/stock/` plus `content/assets/manifest.json` and `credits.csv`.
- LAPRO's own app screens in `content/assets/screens/` (always marked sample data when they show sample data).

## Steps
1. **Pick 6 topics** across the series (RACE LAB, TAPER SCIENCE, SPLIT SCHOOL, POOL NOTES): 2 for carousels and 4 for reels. Reels 1–4 can share one body and test different hooks (the trial-reels method), or cover different topics.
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
8. **Write** `content/posts/YYYY-MM-DD/APPROVAL.md`: a table of the 6 pieces (file paths, caption, sources, the CTA keyword if any) and the line "Reply 'approve <slug>' to post, or tell me what to change." End the run by summarising that file.

## CTA keywords
A carousel CTA keyword must have a matching rule in `content/metrics/auto_responses.json`, and its DM resource must exist. If no resource exists, skip the CTA slide and use a plain "save this for taper week" ending.

## Audience rules
LAPRO users include swimmers aged 13–17. No body image, weight, diet, supplements or medical claims. No fake testimonials, user counts or "#1" claims.

## Learnings
- 2026-12-19: Remotion's first `renderStill` can fail with CancelledError while Google fonts load; a rerun passes.
- 2026-12-19: Kokoro reads lines at about 2.7 words/s. A 60-word script is about 22 s with padding.
