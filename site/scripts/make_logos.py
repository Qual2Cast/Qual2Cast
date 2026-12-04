"""Make the margin logos (Columbia x Rational AI, under each page's table of contents) from the pasted source images.

    uv run python site/scripts/make_logos.py

Reads site/images/logos/source/<name>.png (the images as Michael pasted them, 2026-12-04), turns its flat background
transparent, keeps Columbia's crown without the name, crops each to what is left and writes
site/images/logos/<name>.png. The page shows the result in the
logo's own colours; dark mode turns it light with a CSS filter (theme.scss, "Margin logos").
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

LOGOS = Path(__file__).resolve().parents[1] / "images" / "logos"
PAD = 2  # px of clear space kept around the mark after the crop
NOISE = 0.04  # alpha below this is background noise from the screenshot, made fully clear
GAP = 12  # px: a blank run this wide ends a mark (Columbia's crown and its name are 26 px apart)


def to_alpha(rgb: np.ndarray, bg: np.ndarray) -> np.ndarray:
    """Colour to alpha (as GIMP does it): the least opaque colour that, laid over bg, gives the pixel back.

    Both marks are darker than their light ground, so a pixel lighter than the ground is screenshot noise (counting
    it, as GIMP would, makes a 3-level speck near white half opaque) and is left clear.
    """
    p, b = rgb / 255.0, bg / 255.0
    alpha = np.where(p < b, (b - p) / np.maximum(b, 1e-6), 0).max(axis=2)
    alpha = np.where(alpha < NOISE, 0, alpha)
    safe = np.where(alpha > 0, alpha, 1)[..., None]
    fg = np.clip((p - b) / safe + b, 0, 1)
    return np.dstack([fg, alpha[..., None]])


def first_mark(alpha: np.ndarray, gap: int = GAP) -> np.ndarray:
    """Clear everything right of the first blank gap at least `gap` columns wide (Columbia: the crown, not the name)."""
    used = alpha.max(axis=0) > 0
    start = int(np.argmax(used))
    blank = 0
    for x in range(start, used.size):
        blank = 0 if used[x] else blank + 1
        if blank >= gap:
            alpha = alpha.copy()
            alpha[:, x:] = 0
            break
    return alpha


def make(name: str, mark_only: bool) -> None:
    rgb = np.asarray(Image.open(LOGOS / "source" / f"{name}.png").convert("RGB")).astype(float)
    bg = np.median(np.stack([rgb[0, 0], rgb[0, -1], rgb[-1, 0], rgb[-1, -1]]), axis=0)  # the corners' colour
    rgba = to_alpha(rgb, bg)
    if mark_only:
        rgba[..., 3] = first_mark(rgba[..., 3])
    ys, xs = np.nonzero(rgba[..., 3])
    y0, y1 = max(ys.min() - PAD, 0), min(ys.max() + PAD + 1, rgb.shape[0])
    x0, x1 = max(xs.min() - PAD, 0), min(xs.max() + PAD + 1, rgb.shape[1])
    out = (rgba[y0:y1, x0:x1] * 255).round().astype(np.uint8)
    Image.fromarray(out, "RGBA").save(LOGOS / f"{name}.png", optimize=True)
    print(f"{name}.png  {x1 - x0}x{y1 - y0}")


if __name__ == "__main__":
    # Columbia: the crown alone, without the name; Rational AI: the cube and the name (Michael, 2026-12-04).
    make("columbia", mark_only=True)
    make("rational_ai", mark_only=False)
