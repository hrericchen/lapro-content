"""Turn a licensed photo into an etched / engraved line illustration (transparent PNG).

Usage:
    python execution/engrave.py IN.jpg OUT.png [--crop x0,y0,x1,y1] [--width 1600]
        [--period 7] [--angle 18] [--lift 0.25] [--fade 0.75] [--bg-cut 0.2] [--edge 0.1]

How it works (deterministic, no AI):
  1. grayscale + local contrast, optional crop and resize
  2. a line screen: ink where the tone is darker than a sine wave along `angle`,
     so dark areas get thick lines and light areas thin ones (classic engraving)
  3. edge strokes from a Sobel filter, for outlines
  4. an elliptical fade to transparent so the image sits on paper
`--lift` brightens the darkest tones so big black backgrounds don't become
solid ink. The source photo stays credited in credits.csv.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter, ImageOps


def engrave(src, crop=None, width=1600, period=7.0, angle=18.0, lift=0.25, fade=0.75, bg_cut=0.0, edge=0.10):
    im = Image.open(src).convert("L")
    if crop:
        im = im.crop(crop)
    h = round(im.height * width / im.width)
    im = im.resize((width, h), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=1)
    raw = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255.0
    # very dark backgrounds (pool walls, night) become paper instead of solid ink
    paper = raw < bg_cut
    g = lift + (1 - lift) * raw  # lift shadows
    yy, xx = np.mgrid[0:h, 0:width].astype(np.float32)
    # elliptical fade: lines thin out towards the edge so the image melts into the paper
    cx, cy = width / 2, h / 2
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    fade_mask = np.clip((1.0 - r) / (1.0 - fade), 0, 1) if fade < 1 else np.ones_like(r)
    darkness = ((1 - g) ** 1.35) * fade_mask  # gamma keeps mid-tones (water) light
    t = np.deg2rad(angle)
    # gently warp the lines with the image tone so they follow form
    phase = (yy * np.cos(t) + xx * np.sin(t)) / period + 0.6 * g
    wave = (np.sin(2 * np.pi * phase) + 1) / 2  # 0..1
    ink = (wave < darkness) & ~paper  # darker tone -> thicker line
    # edges (outlines), also faded
    e = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES), dtype=np.float32) / 255.0
    ink |= (e * fade_mask) > edge
    a = ink.astype(np.uint8) * 255
    out = np.zeros((h, width, 4), dtype=np.uint8)
    out[..., :3] = (21, 24, 29)  # LAPRO Ink #15181D
    out[..., 3] = a
    return Image.fromarray(out, "RGBA")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("out")
    p.add_argument("--crop", type=lambda s: tuple(int(v) for v in s.split(",")))
    p.add_argument("--width", type=int, default=1600)
    p.add_argument("--period", type=float, default=7.0)
    p.add_argument("--angle", type=float, default=18.0)
    p.add_argument("--lift", type=float, default=0.25)
    p.add_argument("--fade", type=float, default=0.75)
    p.add_argument("--bg-cut", type=float, default=0.0, help="tones below this become paper")
    p.add_argument("--edge", type=float, default=0.10, help="edge threshold for outlines")
    a = p.parse_args()
    engrave(a.src, a.crop, a.width, a.period, a.angle, a.lift, a.fade, a.bg_cut, a.edge).save(a.out)
    print("wrote", a.out)
