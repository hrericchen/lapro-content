"""Publish one rendered LAPRO post (reel or carousel) to @lapro.app through Composio.

Usage:
    python -I execution/publish_post.py content/posts/2026-12-19/taper-week reel     [--dry-run | --container-only]
    python -I execution/publish_post.py content/posts/2026-12-19/taper-week carousel [--dry-run | --container-only]

  --dry-run         run every check and prepare files, call nothing on Instagram except read-only quota
  --container-only  upload and create the Instagram media container but DO NOT publish (tests the upload path;
                    unpublished containers expire on their own after 24 h)

The user turned on fully automatic posting on 2026-12-19, so the scheduled tasks call this without asking.
That makes the GATE below the only thing between a draft and the public feed. It refuses to post when:
  - the piece was already posted, or a previous publish is half-finished (state "publishing")
  - sources.md or credits.csv is missing or empty, or the caption is missing
  - the caption has a {{placeholder}}, is over 2,200 characters or has more than 30 hashtags
  - a carousel has fewer than 2 or more than 10 slides, or a CTA keyword with no rule in auto_responses.json
  - a reel is missing, not 9:16, or not 3-90 seconds long
  - today's Instagram publishing quota is used up
Uses the local, logged-in `composio` CLI (files must sit under the working directory, so we run from the post folder).
Never prints secrets.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "content" / "metrics" / "auto_responses.json"
POSTED_LOG = ROOT / "content" / "metrics" / "posted.csv"
FFPROBE = shutil.which("ffprobe") or next(
    iter(Path.home().glob("AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg*/*/bin/ffprobe.exe")), None)
COMPOSIO = shutil.which("composio") or str(Path.home() / ".composio" / "composio.exe")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def tool(slug: str, args: dict, cwd: Path) -> dict:
    p = subprocess.run([COMPOSIO, "execute", slug, "-d", json.dumps(args)], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8")
    try:
        out = json.loads(p.stdout)
    except json.JSONDecodeError:
        out = {"successful": False, "error": (p.stderr or p.stdout)[-800:]}
    return out


def inner(resp: dict) -> dict:
    d = resp.get("data") or {}
    while isinstance(d, dict) and isinstance(d.get("data"), dict):
        d = d["data"]
    return d if isinstance(d, dict) else {}


def find_id(resp: dict) -> str | None:
    d = inner(resp)
    for k in ("id", "creation_id", "ig_media_id", "media_id"):
        if d.get(k):
            return str(d[k])
    m = re.search(r'"(?:id|creation_id)"\s*:\s*"?(\d{6,})', json.dumps(resp))
    return m.group(1) if m else None


def status_path(post: Path, kind: str) -> Path:
    return post / f"status.{kind}.json"


def set_status(post: Path, kind: str, **fields) -> None:
    p = status_path(post, kind)
    cur = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    cur.update(fields, updated_at=dt.datetime.now().isoformat(timespec="seconds"))
    p.write_text(json.dumps(cur, indent=2), encoding="utf-8")


def caption_for(post: Path, kind: str) -> str:
    """caption.<kind>.txt, else the "caption" in <kind>.json, else caption.txt (only if there's one piece)."""
    for cap in (post / f"caption.{kind}.txt",):
        if cap.exists() and cap.read_text(encoding="utf-8").strip():
            return cap.read_text(encoding="utf-8").strip()
    spec = post / f"{kind}.json"
    if spec.exists() and json.loads(spec.read_text(encoding="utf-8")).get("caption", "").strip():
        return json.loads(spec.read_text(encoding="utf-8"))["caption"].strip()
    other = "reel" if kind == "carousel" else "carousel"
    cap = post / "caption.txt"
    if cap.exists() and not (post / f"{other}.json").exists():
        return cap.read_text(encoding="utf-8").strip()
    return ""


def gate(post: Path, kind: str) -> tuple[list[str], dict]:
    errs, info = [], {}
    st = json.loads(status_path(post, kind).read_text(encoding="utf-8")) if status_path(post, kind).exists() else {}
    if st.get("state") == "posted":
        errs.append(f"already posted ({st.get('permalink')})")
    if st.get("state") == "publishing":
        errs.append("a previous publish did not finish; check @lapro.app by hand, then reset status")
    for f in ("sources.md", "credits.csv"):
        if not (post / f).exists() or len((post / f).read_text(encoding="utf-8").strip()) < 20:
            errs.append(f"{f} missing or empty")
    cap = caption_for(post, kind)
    info["caption"] = cap
    if not cap:
        errs.append("caption missing")
    if "{{" in cap:
        errs.append("caption has an unfilled {{placeholder}}")
    if len(cap) > 2200:
        errs.append("caption over 2,200 characters")
    if len(re.findall(r"#\w+", cap)) > 30:
        errs.append("more than 30 hashtags")
    if kind == "carousel":
        slides = sorted((post / "slides").glob("*.png"))
        info["slides"] = slides
        if not 2 <= len(slides) <= 10:
            errs.append(f"carousel needs 2-10 slides, found {len(slides)}")
        spec = json.loads((post / "carousel.json").read_text(encoding="utf-8"))
        rules = json.loads(RULES.read_text(encoding="utf-8"))
        for s in spec.get("slides", []):
            if s.get("kind") == "cta":
                kw = s.get("keyword", "").lower()
                if not any(r["match_text"].lower() == kw for r in rules):
                    errs.append(f"CTA keyword {kw!r} has no rule in auto_responses.json")
    else:
        if re.search(r"\bsources?\b|\bet al\b", cap, re.I):
            errs.append("reel caption mentions sources; the user wants them only in sources.md")
        mp4 = post / "reel.mp4"
        info["video"] = mp4
        if not mp4.exists():
            errs.append("reel.mp4 missing")
        elif FFPROBE:
            out = subprocess.run([str(FFPROBE), "-v", "error", "-select_streams", "v:0", "-show_entries",
                                  "stream=width,height:format=duration", "-of", "json", str(mp4)],
                                 capture_output=True, text=True).stdout
            j = json.loads(out or "{}")
            w, h = j.get("streams", [{}])[0].get("width"), j.get("streams", [{}])[0].get("height")
            d = float(j.get("format", {}).get("duration", 0))
            if not (w and h and abs(w / h - 9 / 16) < 0.02):
                errs.append(f"reel is {w}x{h}, not 9:16")
            if not 3 <= d <= 90:
                errs.append(f"reel is {d:.1f}s, needs 3-90s")
    return errs, info


def quota_ok(ig_id: str, cwd: Path) -> tuple[bool, str]:
    r = tool("INSTAGRAM_GET_IG_USER_CONTENT_PUBLISHING_LIMIT", {"ig_user_id": ig_id, "fields": "quota_usage,config"}, cwd)
    s = json.dumps(r)
    used = re.search(r'"quota_usage"\s*:\s*(\d+)', s)
    total = re.search(r'"quota_total"\s*:\s*(\d+)', s)
    if not used:
        return True, "quota unknown (continuing)"
    u, t = int(used.group(1)), int(total.group(1)) if total else 25
    return u < t, f"{u}/{t} posts used in the last 24 h"


def save_log_to_github() -> None:
    """Commit and push ONLY content/metrics/posted.csv (the user asked for it to live in GitHub).

    `git commit -- <path>` commits just that file even if other changes are staged. A failure here never
    undoes the post; it is printed and the next post's commit picks the row up.
    """
    rel = str(POSTED_LOG.relative_to(ROOT)).replace("\\", "/")
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, env=env)
    run("add", "--", rel)
    c = run("commit", "-m", "Log Instagram post in posted.csv\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", "--", rel)
    if c.returncode != 0 and "nothing" not in (c.stdout + c.stderr):
        print("posted.csv commit failed:", (c.stderr or c.stdout).strip()[-300:])
        return
    p = run("push", "origin", "HEAD")
    print("posted.csv pushed to GitHub" if p.returncode == 0 else f"posted.csv push failed: {p.stderr.strip()[-300:]}")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if len(args) != 2 or args[1] not in ("reel", "carousel"):
        sys.exit(__doc__)
    post, kind = Path(args[0]).resolve(), args[1]
    dry, container_only = "--dry-run" in flags, "--container-only" in flags

    errs, info = gate(post, kind)
    if errs:
        print("GATE FAILED, not posting:\n  - " + "\n  - ".join(errs))
        if not any("already posted" in e or "did not finish" in e for e in errs):
            set_status(post, kind, state="needs_fix", gate_errors=errs)
        sys.exit(2)
    print("gate passed")

    me = inner(tool("INSTAGRAM_GET_USER_INFO", {}, post))
    ig_id = me.get("id")
    if not ig_id:
        sys.exit("could not read the Instagram account id")
    ok, msg = quota_ok(ig_id, post)
    print("quota:", msg)
    if not ok:
        sys.exit("publishing quota used up; try later")

    cap = info["caption"]
    if kind == "carousel":
        jpg_dir = post / "slides_jpg"
        jpg_dir.mkdir(exist_ok=True)
        files = []
        for png in info["slides"]:
            jpg = jpg_dir / (png.stem + ".jpg")
            Image.open(png).convert("RGB").save(jpg, "JPEG", quality=92)
            files.append(str(jpg.relative_to(post)).replace("\\", "/"))
        call = ("INSTAGRAM_CREATE_CAROUSEL_CONTAINER", {"ig_user_id": ig_id, "caption": cap, "child_image_files": files})
    else:
        call = ("INSTAGRAM_POST_IG_USER_MEDIA", {"ig_user_id": ig_id, "media_type": "REELS", "video_file": "reel.mp4",
                                                 "caption": cap, "share_to_feed": True})
    shown = {k: (v if k != "caption" else v[:60] + "…") for k, v in call[1].items()}
    print("container call:", call[0], json.dumps(shown, ensure_ascii=False))
    if dry:
        print("dry run: nothing uploaded or published")
        return

    r = tool(*call, post)
    cid = find_id(r)
    if not cid or r.get("successful") is False:
        set_status(post, kind, state="needs_fix", gate_errors=[f"container failed: {str(r.get('error'))[:300]}"])
        sys.exit(f"container creation failed: {str(r.get('error'))[:500]}")
    print("container created:", cid)
    if container_only:
        print("container-only: NOT published (the container expires unused after 24 h)")
        return

    set_status(post, kind, state="publishing", creation_id=cid)
    pub = tool("INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH",
               {"ig_user_id": ig_id, "creation_id": cid, "max_wait_seconds": 300, "poll_interval_seconds": 5}, post)
    mid = find_id(pub)
    if pub.get("successful") is False or not mid:
        set_status(post, kind, state="needs_fix", gate_errors=[f"publish failed: {str(pub.get('error'))[:300]}"])
        sys.exit(f"publish failed: {str(pub.get('error'))[:500]}")
    meta = inner(tool("INSTAGRAM_GET_IG_MEDIA", {"ig_media_id": mid, "fields": "id,permalink,caption,timestamp"}, post))
    link = meta.get("permalink", "")
    set_status(post, kind, state="posted", media_id=mid, permalink=link, posted_at=meta.get("timestamp"))
    new = not POSTED_LOG.exists()
    with open(POSTED_LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["posted_at", "kind", "post", "media_id", "permalink"])
        w.writerow([meta.get("timestamp", ""), kind, str(post.relative_to(ROOT)).replace("\\", "/"), mid, link])
    got = meta.get("caption") or ""
    if "%23" in got or len(got) < len(cap) - 5:
        print("WARNING: posted caption differs from ours (hashtags encoded or cut off); fix caption handling in publish_post.py")
        set_status(post, kind, caption_warning=True)
    print("POSTED:", link)
    save_log_to_github()


if __name__ == "__main__":
    main()
