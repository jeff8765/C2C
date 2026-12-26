"""Round 15 "The Long Voyages" - batch LO: the sky chart's background plate (content/r15/staging/LO/_work/art_LO.tsv).
Painter r14-art-t5, 2026-12-06. Not a kit picture: a plain numpy plate, 1024 x 1024 master PNG plus a 512 x 512 copy
in out/r15_lo/. The DDS (Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds) is made by the art build, not here.

Deep blue-black; a faint even sprinkle of tiny dim stars (none above mid grey); a barely visible Milky Way haze from
lower left to upper right; centre and edge equally dark; a slight vignette to near black at the corners. No rings,
grid, text or bright spot.

    python icons_r15_lo.py
"""
import os

import numpy as np
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'r15_lo')


def blur(a, r):
    # separable box blur, three passes ~ gaussian
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in range(2)], mode='edge'), axis=ax)
            a = (np.take(c, range(2 * r + 1, c.shape[ax]), axis=ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), axis=ax)) / (2 * r + 1)
    return a


def plate():
    rng = np.random.default_rng(1505)
    y, x = np.mgrid[0:N, 0:N] / (N - 1.0)
    base = np.array([0.020, 0.026, 0.060])                          # deep blue-black
    img = np.ones((N, N, 3)) * base
    # Milky Way haze: a soft band along the lower-left -> upper-right diagonal, broken by low-frequency mottling
    d = ((x - 0.5) + (y - 0.5)) / np.sqrt(2)                        # distance from the diagonal x + y = 1
    band = np.exp(-(d / 0.16) ** 2)
    mott = blur(rng.random((N, N)), 40)
    mott = (mott - mott.min()) / (mott.max() - mott.min())
    haze = band * (0.55 + 0.45 * mott)
    img += haze[..., None] * np.array([0.030, 0.032, 0.046])
    # stars: tiny, dim, evenly spread (a few more inside the haze), none above mid grey (0.5)
    stars = np.zeros((N, N))
    n = 2600
    sx, sy = rng.integers(0, N, n), rng.integers(0, N, n)
    keep = rng.random(n) < 0.55 + 0.45 * haze[sy, sx] / max(haze.max(), 1e-6)
    sx, sy = sx[keep], sy[keep]
    lum = 0.10 + 0.30 * rng.random(sx.size) ** 2.5                  # 0.10 .. 0.40 peak
    stars[sy, sx] = lum
    stars = np.maximum(stars, blur(stars, 1) * 2.2)                 # a one-pixel soft edge so they survive 512 px
    tint = np.where(rng.random((N, N)) < 0.5, 1.0, 0.0)[..., None] * np.array([0.0, 0.02, 0.06]) + np.array([0.96, 0.96, 0.96])
    img = img + stars[..., None] * tint
    # vignette: flat over the chart (centre and edge alike), falling to near black only in the corners
    r = np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2) / np.sqrt(0.5)       # 1 at a corner
    vig = 1.0 - 0.65 * np.clip((r - 0.72) / 0.28, 0, 1) ** 1.6
    img *= vig[..., None]
    img = np.clip(img, 0, 0.5)
    noise = (rng.random((N, N, 1)) - 0.5) / 255.0                   # dither against banding
    return np.clip(img + noise, 0, 1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    a = (plate() * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(a, 'RGB')
    im.save(os.path.join(OUT, 'hz_lo_sky_chart_1024.png'))
    im.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'hz_lo_sky_chart.png'))
    print('plate: max %d, mean %.1f, centre mean %.1f, edge-mid mean %.1f' %
          (a.max(), a.mean(), a[448:576, 448:576].mean(), a[448:576, 0:128].mean()))
