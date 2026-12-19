"""Build a reel timeline: voiceover (local Kokoro TTS), sound effects, caption timing.

Usage (run with the project venv):
    .venv/Scripts/python execution/build_reel.py content/posts/2026-12-19/taper-week/reel.json

Output:
    studio/public/<slug>/vo_<n>.wav        one voiceover clip per segment
    studio/public/<slug>/<media files>     footage / screenshots copied from content/assets
    studio/public/sfx/*.wav                synthesised sound effects (made in-house, no licence needed)
    studio/props/<slug>.reel.json          Remotion input props, all timings in frames

The voice is Kokoro (Apache-2.0 model, runs on this machine; nothing leaves it).
Never point this at a cloned voice of a real person.
Music: optional licensed bed from the manifest (spec "music": {"asset", "start", "volume"}), mixed under the voice.
Sources are NOT shown on screen or in the caption; they live in sources.md only.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
STOCK = ROOT / "content" / "assets" / "stock"
DERIVED = ROOT / "content" / "assets" / "derived"
SCREENS = ROOT / "content" / "assets" / "screens"
PUBLIC = ROOT / "studio" / "public"
PROPS = ROOT / "studio" / "props"
MODELS = ROOT / ".models"
PAD = 0.35  # seconds of air after each voiceover line
MIN_LEN = {"hook": 2.5, "kinetic": 3.0, "list": 3.0, "proof": 4.0, "app": 2.5, "end": 2.5}
SR = 48000


# ---------- sound effects (deterministic synthesis) ----------
def _env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(t / max(attack, 1e-4), 1.0) * np.exp(-t / decay)


def _lowpass(x, alpha):
    """One-pole low-pass; alpha may be an array (time-varying cutoff)."""
    y = np.empty_like(x)
    acc = 0.0
    a = np.broadcast_to(alpha, x.shape)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def make_sfx(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    # whoosh: noise through a sweeping low-pass, swelling then fading
    n = int(0.5 * SR)
    t = np.linspace(0, 1, n)
    sweep = 0.02 + 0.25 * np.sin(np.pi * t) ** 2
    w = _lowpass(rng.standard_normal(n), sweep) * np.sin(np.pi * t) ** 1.5
    # tick: short bright tone with fast decay
    n = int(0.06 * SR)
    tt = np.arange(n) / SR
    tick = np.sin(2 * np.pi * 2200 * tt) * _env(n, 0.001, 0.012)
    # click: tiny noise burst + tone (UI tap)
    n = int(0.05 * SR)
    tt = np.arange(n) / SR
    click = (0.6 * rng.standard_normal(n) * _env(n, 0.0005, 0.003)
             + np.sin(2 * np.pi * 3200 * tt) * _env(n, 0.0005, 0.008))
    # splash: high-passed noise body + random droplets
    n = int(1.1 * SR)
    noise = rng.standard_normal(n)
    hp = noise - _lowpass(noise, 0.08)
    body = hp * _env(n, 0.01, 0.28)
    tt = np.arange(n) / SR
    drops = np.zeros(n)
    for _ in range(40):
        s = int(rng.uniform(0.02, 0.9) * SR)
        f = rng.uniform(900, 3500)
        m = min(int(0.04 * SR), n - s)
        drops[s:s + m] += 0.3 * np.sin(2 * np.pi * f * tt[:m] * (1 + 2 * tt[:m])) * _env(m, 0.001, 0.01)
    splash = body + drops
    for name, x in {"whoosh": w, "tick": tick, "click": click, "splash": splash}.items():
        x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
        sf.write(out_dir / f"{name}.wav", x.astype(np.float32), SR)
    return ["whoosh", "tick", "click", "splash"]


# ---------- voiceover ----------
def tts(lines, voice, out_dir: Path):
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    lengths = []
    for i, text in enumerate(lines):
        samples, sr = k.create(text, voice=voice, speed=1.0, lang="en-us")
        sf.write(out_dir / f"vo_{i}.wav", samples, sr)
        lengths.append(len(samples) / sr)
    return lengths


def split_by_chars(items, total, start=0.0):
    """Give each phrase a share of `total` seconds proportional to its length."""
    weights = np.array([max(len(s), 4) for s in items], dtype=float)
    shares = weights / weights.sum() * total
    out, t = [], start
    for s, d in zip(items, shares):
        out.append((s, t, d))
        t += d
    return out


def copy_media(name, dest: Path):
    for d in (STOCK, DERIVED, SCREENS):
        if (d / name).exists():
            target = dest / name
            if not target.exists() or target.stat().st_size != (d / name).stat().st_size:
                shutil.copy2(d / name, target)
            return
    raise SystemExit(f"media not found in assets: {name}")


def main(path):
    spec = json.loads(Path(path).read_text(encoding="utf-8"))
    fps = spec.get("fps", 30)
    slug = spec["slug"]
    out = PUBLIC / slug
    out.mkdir(parents=True, exist_ok=True)
    PROPS.mkdir(parents=True, exist_ok=True)
    make_sfx(PUBLIC / "sfx")
    segs = spec["segments"]
    lengths = tts([s["vo"] for s in segs], spec.get("voice", "af_heart"), out)

    f = lambda sec: int(round(sec * fps))
    timeline, cursor = [], 0
    for i, (s, vo_len) in enumerate(zip(segs, lengths)):
        dur = max(MIN_LEN.get(s["kind"], 2.5), vo_len + PAD)
        seg = {k: v for k, v in s.items() if k not in ("vo", "sfx", "source")}  # no on-screen sources
        seg.update({"from": cursor, "duration": f(dur), "vo": f"{slug}/vo_{i}.wav", "sfx": []})
        if s["kind"] == "kinetic":
            seg["words"] = [{"text": w, "from": f(t), "duration": f(d)} for w, t, d in split_by_chars(s["words"], vo_len)]
        if s["kind"] == "list":
            seg["steps"] = [f(t) for _, t, _ in split_by_chars(s["items"], vo_len)]
        if "captions" in s:
            seg["captions"] = [{"text": c, "from": f(t), "duration": f(d)} for c, t, d in split_by_chars(s["captions"], vo_len)]
        if s["kind"] == "proof":
            clips = s["footage"]
            each = f(dur) // len(clips)
            seg["footage"] = [{"src": f"{slug}/{c['file']}", "trim": f(c.get("trim", 0)), "from": j * each,
                               "duration": each if j < len(clips) - 1 else f(dur) - each * j} for j, c in enumerate(clips)]
            for c in clips:
                copy_media(c["file"], out)
        elif isinstance(s.get("footage"), str):
            copy_media(s["footage"], out)
            seg["footage"] = f"{slug}/{s['footage']}"
            seg["trim"] = f(s.get("trim", 0))
        if "screenshot" in s:
            copy_media(s["screenshot"], out)
            seg["screenshot"] = f"{slug}/{s['screenshot']}"
        for fx in s.get("sfx", []):
            if fx.get("each_word"):
                seg["sfx"] += [{"src": f"sfx/{fx['name']}.wav", "at": w["from"]} for w in seg["words"]]
            elif fx.get("each_item"):
                seg["sfx"] += [{"src": f"sfx/{fx['name']}.wav", "at": st} for st in seg["steps"]]
            else:
                seg["sfx"].append({"src": f"sfx/{fx['name']}.wav", "at": f(fx.get("at", 0))})
        timeline.append(seg)
        cursor += f(dur)

    props = {"fps": fps, "durationInFrames": cursor, "segments": timeline}
    m = spec.get("music")
    if isinstance(m, dict) and m.get("asset"):
        copy_media(m["asset"], out)
        props["music"] = {"src": f"{slug}/{m['asset']}", "trimBefore": f(m.get("start", 0)),
                          "volume": float(m.get("volume", 0.16))}
        print(f"music: {m['asset']} from {m.get('start', 0)}s at volume {props['music']['volume']}")
    dest = PROPS / f"{slug}.reel.json"
    dest.write_text(json.dumps(props, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"voiceover lengths: {[round(x, 2) for x in lengths]}")
    print(f"total: {cursor / fps:.1f}s ({cursor} frames) -> {dest}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
