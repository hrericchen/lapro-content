# LAPRO Instagram style guide

This guide covers carousels and reels for LAPRO's Instagram. It takes its layout and pacing from the "trial reels" carousels the user shared, and its colours and type from LAPRO's own brand (`LAPRO/DESIGN.md`). Where the two disagree, LAPRO's brand rules win.

---

## 1. Brand tokens

| Role | Name | Hex | Use on Instagram |
|---|---|---|---|
| Ground | **Pool Paper** | `#EEEDE8` | Every carousel background. It's a warm off-white with a faint paper grain at 4% opacity. |
| Text | **Ink** | `#15181D` | Headlines, body text and the engraving. |
| Accent | **Flag Orange** | `#FF5B1F` | Parentheses, one accent word or number, and the brush stroke. Nothing else. |
| Small accent text | **Flag Orange Ink** | `#C2410C` | Orange text under 24 px, so it stays readable. |
| Secondary | **Lane Blue** | `#1F4BFF` | Reels only. Use it for the one "LAPRO app" UI moment per reel, never on carousels. |
| Muted | **Muted** | `#5F6773` | Source lines and small print. |
| Dark ground | **Night** | `#0F1316` | Reel end cards and the dark title cards. |

- **One accent per frame.** The orange parentheses and the orange word count as a single accent because they read as one unit. Don't add a second orange element anywhere else.
- **No gradients**, except the soft radial paper vignette described under section 5.

## 2. Type

| Use | Face | Setting |
|---|---|---|
| Hero headline | **Archivo**, weight 600, width 100, lowercase | 150–190 px on 1080 wide, tracking −4%, leading 0.92 |
| Headline parentheses | Archivo, weight 300 | Same size as the headline, in Flag Orange |
| Stat numbers | Archivo, weight 600, width 87 (condensed) | 120–160 px. Use Ink, or Flag Orange for the single accent stat. |
| Body and captions | **Geist**, weight 400 | 34–40 px, Ink |
| Source lines | Geist, weight 400 | 22–24 px, Muted |
| Header and footer | Geist, weight 500, uppercase | 24 px, tracking +12% |
| Times and splits | **Geist Mono** | Race-sheet tables only |

Headlines are **lowercase**, as in the reference. Times are never lowercase: write `1:02.34`, not `1:02.34s`.

## 3. Carousel frame (1080 × 1350, 4:5)

```
+                DEC 2026 · LAPRO · RACE LAB                +
                                                            
         (headline in black, accent word orange)            
                         (lapro)                            
                                                            
   [ engraving / stat block / list ]                        
                                                            
   ──────────────────────────────────────────────           
            short | three-part | footer                    
+                                                           +
```

- **Corner marks:** a 2 px "+" in Ink, 28 px across, placed 44 px in from each corner.
- **Header:** `MON YYYY · LAPRO · <SERIES>`, centred, 52 px from the top. The current series are `RACE LAB` (race data), `TAPER SCIENCE`, `SPLIT SCHOOL` and `POOL NOTES`.
- **Sign-off:** a small Flag Orange `(lapro)` under the headline on inner slides, in the spot where the reference has `(kai)`.
- **Footer:** a 1 px Ink rule at 75% width, then three short phrases split by ` | `, e.g. `one race | three splits | one fix`.
- **Margins:** 72 px on the sides. Keep a 120 px safe area at the bottom so Instagram's dots never cover anything.

### Slide types

1. **Cover.** A small lowercase line ("the art of"), a two-line hero headline in parentheses, the engraving with an orange brush stroke across the main subject, a Flag Orange subline (e.g. `with LAPRO · free for swimmers`) and the footer. You can fan 3–6 inner slides behind the engraving at ±8°, scaled to 22%, as the reference does.
2. **Stat stack.** A headline in parentheses, then 2–3 big numbers. Each number gets a one-line meaning in Geist 36 px and a **source line** in Geist 22 px Muted. Add one etched icon per stat (stopwatch, trophy, lane rope or flag), placed alternately left and right.
3. **Numbered list.** A headline in parentheses, then 3–5 rows. Each row has a number in Flag Orange, a line in Ink and a small etched icon on the right.
4. **Comparison table.** A headline in parentheses, then a Geist Mono table with one row highlighted by a Flag Orange fill (`#FF5B1F`, white text).
5. **Card grid.** A headline in parentheses, then 2×2 or 3×2 rounded cards (radius 18, 1 px Line `#D9D7D0`), each with one short tip.
6. **CTA, the last slide.** `(comment "SPLITS")` as the headline, followed by `I'll DM you the free <resource>`. **No links on the slide or in public replies.**

## 4. Illustrations

- **The etched look:** black line or hatching, like an old engraving, on transparent paper, with **one** Flag Orange brush stroke on top at 85% opacity. Use multiply blend, a rough dry-brush edge and a slight angle.
- **Sources, in order of preference:**
  1. Licensed stock photos of swimmers (Pexels, Unsplash or Pixabay) turned into engravings locally by `execution/engrave.py`. The original photo is still listed in `credits.csv`.
  2. Public-domain engravings (Wikimedia Commons PD-old, Old Book Illustrations), with their page URL logged.
  3. Etched icons drawn as SVG in-house.
- **Never** use real named athletes, broadcast stills, race photos from meets, or any face you can recognise as a specific public figure. Stock models, or swimmers you see from behind, underwater or in silhouette, are fine.

## 5. Reel grammar (1080 × 1920, 9:16)

This is taken from the four reference screen recordings.

| Beat | Time | What's on screen |
|---|---|---|
| **Hook** | 0–2.5 s | Full-bleed swim footage, graded black and white with lifted blacks. One bold white caption line sits centred in the upper third, e.g. *"You can't swim faster by swimming more"*. A hard cut lands on the first word of the voiceover. |
| **Kinetic word** | 2.5–5 s | A single lowercase Archivo word, 220 px, centred on a Pool Paper or Night ground with a soft radial vignette. Words swap on each cut (`taper` → `splits` → `data`). |
| **Rolling list** | 5–9 s | A vertical list of 4–6 items in grey (`#B9BCC2`). The active item turns Ink, grows 8% and gets a Flag Orange dot on its left. The list scrolls up one row on each voiceover beat. |
| **Proof** | 9–18 s | Black-and-white footage cuts with small Geist captions, 30 px, white, centred in the lower third, **one phrase at a time** (3–5 words), timed to the voiceover. **No sources on screen** (the user's rule); every stat still needs its source in `sources.md`. |
| **App moment** | about 3 s | One clean LAPRO UI moment, such as a toggle flipping or a PB chart drawing in Lane Blue. Use real app screens from `LAPRO/demo-screenshots`, marked "sample data" if they show sample data. |
| **End card** | 2–3 s | Night ground. One small white line ("for swimmers who race.") and then `lapro.fit`. No CTA buttons. |

- **Cuts:** every 0.8–1.6 s. Use no transitions other than hard cuts and a 6-frame opacity fade on the kinetic words.
- **Sound:** voiceover plus sound effects (whoosh on kinetic words, soft tick on list steps, water splash on the hook, click on the app moment) plus **a licensed music bed in every reel**. Pick it with `execution/find_music.py` (Mixkit Stock Music Free License, social posts allowed, no credit needed) in the mood/genre that `research.md` says is trending: energetic, driving, hip-hop, house or funk-rock, usually. Set `"music": {"asset": "music-mixkit-<id>.mp3", "start": <sec of the drop>, "volume": 0.14–0.2}` in reel.json, so the voice stays clearly on top (voice peaks around −6 dB, music around −22 dB mean). Don't use the same track two reels in a row.
- Instagram's in-app trending audio can't be attached by the publishing API, so music is baked into the mp4. Never bake in a commercial song (it gets muted or removed).
- **Captions:** no sources, no "et al." in reel captions. Hook line, one line of value, `(lapro)`, 3–5 hashtags.

### Inspiration reels (`inspiration/`, from the user; borrow structure and motion only, never their words, logos or footage)
1. **Rolling list with a dot** (agency reel): a stacked list on a white ground, inactive items light grey, the active item black with an orange dot that steps down the list while a gradient-framed UI card swaps beside it. Use it for "4 things" beats, with a LAPRO screen in the card.
2. **Toggle moment**: a big iOS-style switch flips from off to on ("autopilot") and the frame floods with a collage. Use it for "turn on race mode" or "taper: on".
3. **One word per beat** (kinetic reel): one huge bold word centred, backgrounds alternating Ink/Night and Pool Paper on every cut, blur-in transitions, a word typed out in 2 steps ("laun." → "launch."), and a turn line ("we don't just…"). Cut on every syllable of the voiceover.
4. **Dark cinematic build** (builders reel): black-and-white footage, tiny centred subtitles one phrase at a time, a rolling-digit counter ticking up, a cursor clicking a glowing button, and an end card of one short line plus the logo. Use B&W swim footage and LAPRO screens (dark mode), never real named people.
5. **Day-to-night desk scene**: a static product shot that darkens from day to night under a changing label ("all day" → "all night"). Use it for "morning set" → "night before the meet".
6. **Brand-mark montage** (identity reel): fast cuts of monochrome photos (a wall, a card in a hand, a cap, a helmet) where the one coloured element is the brand mark. Use B&W pool shots with only the Flag Orange `(lapro)` mark in colour.
Rotate these so two reels in a row never share a structure.
- **Captions:** burned in, one phrase at a time, never more than 2 lines, and kept clear of the bottom 380 px where Instagram's UI sits.
- **Voice:** local Kokoro TTS (`af_heart` or `am_michael`, whichever the user picks), or the user's own recording. Never clone anyone's voice.
- **Length:** 15–25 s. Trial reels test **5 different hooks on the same body**: the first 2.5 s changes and the rest stays the same.

## 6. Copy voice

- Write lowercase headlines in plain words, as you'd say them to a swimmer on deck. Use swimming terms correctly (taper, negative split, SCY/LCM, PB, DPS).
- **Carousels: every number has a source** printed under it (reels: sources live only in `sources.md`): the organisation or author plus the publication, e.g. `Mujika & Padilla, Med Sci Sports Exerc 2003`. Log the full URL in `credits.csv`. If a number has no source, the slide doesn't ship.
- **No invented testimonials, no fake user counts, no "#1 app"** claims.
- The audience includes swimmers aged 13–17. Use no body-image or weight-loss angles, no diet advice and no medical claims. Keep the focus on training, racing and data.
- **Caption format:** a short first line (`taper smarter.`), a blank line, `(lapro)`, a blank line, then 4–6 hashtags (`#swimming #competitiveswimming #swimtraining #taper #swimmer`).

## 7. Files and credits

Every piece lives in `content/posts/YYYY-MM-DD/<slug>/` with these files:
- `slides/*.png` or `reel.mp4`
- `caption.txt`
- `sources.md`: each stat, its quote, and the URL
- `credits.csv`: `asset, source_site, url, creator, licence, licence_url, downloaded_on, used_in`
- `status.<kind>.json`: `{"state": "ready" | "needs_fix" | "publishing" | "posted"}`. Pieces publish automatically once `execution/publish_post.py`'s gate passes.
