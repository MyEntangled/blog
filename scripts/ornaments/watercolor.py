"""Procedural watercolor splashes for the MyEntangled blog (written to public/ornaments/).

Each splash is a few translucent glazes of one pigment: a ragged blob shape, darker pigment
pooled along the edges, blotchy density inside and a fine paper grain. The output is a WebP
file with transparency. Change PIGMENTS or SPLASHES and run:

    python3 scripts/ornaments/watercolor.py
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("ORNAMENT_OUT", os.path.join(HERE, "..", "..", "public", "ornaments"))

PIGMENTS = {
    "teal": "#5f9592",
    "mauve": "#b07f97",
    "ochre": "#d6a94f",
    "blue": "#6f93c8",
    "sage": "#86ad8d",
    "clay": "#cf8a6d",
    "fur": "#a89a8d",
}

# name: (pigment, width, height, kind, seed, strength)
SPLASHES = {
    "wash-teal": ("teal", 520, 430, "blob", 3, 0.55),
    "wash-mauve": ("mauve", 520, 420, "blob", 11, 0.50),
    "wash-ochre": ("ochre", 480, 400, "blob", 5, 0.55),
    "wash-blue": ("blue", 480, 400, "blob", 8, 0.50),
    "wash-sage": ("sage", 480, 400, "blob", 21, 0.52),
    "wash-clay": ("clay", 480, 400, "blob", 17, 0.50),
    "swash-ochre": ("ochre", 720, 120, "stroke", 12, 0.66),
    "dot-teal": ("teal", 120, 120, "dot", 1, 0.62),
    "dot-mauve": ("mauve", 120, 120, "dot", 2, 0.62),
    "dot-ochre": ("ochre", 120, 120, "dot", 3, 0.70),
    "dot-blue": ("blue", 120, 120, "dot", 4, 0.62),
    "dot-sage": ("sage", 120, 120, "dot", 5, 0.62),
    "dot-clay": ("clay", 120, 120, "dot", 6, 0.62),
}


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def smooth_noise(shape, sigma, rng):
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode="wrap")
    n -= n.min()
    return n / max(n.max(), 1e-9)


def periodic_noise(n, sigma, rng):
    v = ndimage.gaussian_filter1d(rng.standard_normal(n), sigma, mode="wrap")
    return v / (np.abs(v).max() + 1e-9)


def warp(x, y, rng, amp, sigma):
    """Domain warp: shifts the sampling grid by smooth random offsets (organic shapes)."""
    h, w = x.shape
    wx = ndimage.gaussian_filter(rng.standard_normal((h, w)), sigma, mode="wrap")
    wy = ndimage.gaussian_filter(rng.standard_normal((h, w)), sigma, mode="wrap")
    wx /= np.abs(wx).max() + 1e-9
    wy /= np.abs(wy).max() + 1e-9
    return x + amp * wx, y + amp * wy


def blob_mask(w, h, rng, cx, cy, rx, ry, rough=1.0):
    """Soft mask of an irregular blob: smooth random radius along the angle plus a domain warp."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    x, y = warp(x, y, rng, amp=0.04 * w * rough, sigma=w / 14)
    dx, dy = (x - cx) / rx, (y - cy) / ry
    th = np.arctan2(dy, dx)
    r = np.hypot(dx, dy)
    n = 720
    edge = 1 + 0.10 * periodic_noise(n, 30, rng) + 0.05 * periodic_noise(n, 9, rng) + 0.018 * rough * periodic_noise(n, 2.5, rng)
    idx = ((th + np.pi) / (2 * np.pi) * n).astype(int) % n
    t = r / edge[idx]
    return np.clip((1.0 - t) / 0.012, 0, 1)


def stroke_mask(w, h, rng):
    """A horizontal brush stroke: full in the middle, thinner and broken at the ends."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    x, y = warp(x, y, rng, amp=0.06 * h, sigma=h / 5)
    u = np.clip(x / w, 0, 1)
    centre = h * (0.5 + 0.07 * np.sin(2 * np.pi * (u * 0.7 + rng.uniform(0, 1))))
    # blunt, loaded start on the left; thinning, dry tail on the right
    prof = np.clip(u / 0.04, 0, 1) ** 0.5 * np.clip((1 - u) / 0.35, 0, 1) ** 0.45
    wob = 1 + 0.12 * np.sin(2 * np.pi * (u * 2.1 + rng.uniform(0, 1))) + 0.06 * np.sin(2 * np.pi * (u * 5.3 + rng.uniform(0, 1)))
    half = h * 0.33 * prof * wob
    d = np.abs(y - centre) / np.maximum(half, 1e-3)
    m = np.clip((1 - d) / 0.08, 0, 1)
    streak = ndimage.gaussian_filter(rng.standard_normal((h, w)), (1.0, 45), mode="wrap")
    streak = (streak - streak.min()) / (streak.max() - streak.min())
    dry = np.clip((u - 0.55) / 0.45, 0, 1)  # bristle gaps grow towards the tail
    m *= np.clip(1.0 - dry * 1.6 * (1 - streak) - 0.25 * (1 - streak), 0, 1)
    return m


def paint(name, pigment, w, h, kind, seed, strength):
    rng = np.random.default_rng(seed)
    S = 2  # supersample for smoother edges
    W, H = w * S, h * S
    density = np.zeros((H, W))
    layers = 1 if kind == "stroke" else (2 if kind == "dot" else 3)
    for i in range(layers):
        if kind == "stroke":
            m = stroke_mask(W, H, rng)
        else:
            jitter = 0.03 if kind == "dot" else 0.06
            cx = W * (0.5 + rng.uniform(-jitter, jitter))
            cy = H * (0.5 + rng.uniform(-jitter, jitter))
            scale = ([0.37, 0.31, 0.25] if kind != "dot" else [0.38, 0.30])[i]
            m = blob_mask(W, H, rng, cx, cy, W * scale, H * scale * rng.uniform(0.9, 1.1), rough=1.0 if kind != "dot" else 0.5)
        inside = m > 0.5
        dist = ndimage.distance_transform_edt(inside)
        rim_w = (3.5 if kind == "dot" else 5.5) * S
        rim = np.exp(-dist / rim_w) * inside
        blotch = smooth_noise((H, W), sigma=(W / 14), rng=rng)
        body = 0.30 + 0.42 * blotch
        layer = m * body + 0.42 * rim * m
        density = 1 - (1 - density) * (1 - np.clip(layer * (0.8 if i else 1.0), 0, 1))
    # backruns: irregular paler patches with a darker cauliflower edge
    if kind == "blob":
        field = smooth_noise((H, W), sigma=W / 22, rng=rng)
        pale = np.clip((field - 0.74) / 0.05, 0, 1)
        edge = np.exp(-((field - 0.73) / 0.012) ** 2)
        density *= 1 - 0.18 * pale
        density += 0.08 * edge * (density > 0.05)
    grain = smooth_noise((H, W), sigma=1.0 * S, rng=rng)
    density *= 0.84 + 0.32 * grain
    density = np.clip(density, 0, 1)
    img = np.zeros((H, W, 4))
    base = hex_rgb(PIGMENTS[pigment])
    shade = density[..., None]
    img[..., :3] = base * (1.08 - 0.26 * shade)  # denser pigment reads darker
    img[..., 3] = np.clip(density * strength * 255 / 0.8, 0, 255)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA").resize((w, h), Image.LANCZOS)
    path = os.path.join(OUT, f"{name}.webp")
    im.save(path, "WEBP", quality=70, method=6)
    return path, os.path.getsize(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(SPLASHES)
    for n in names:
        p, size = paint(n, *SPLASHES[n])
        print(f"{os.path.relpath(p)}  {size / 1024:.1f} KB")
