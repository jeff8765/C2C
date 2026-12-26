# -*- coding: utf-8 -*-
"""Private helpers of round-7 modeller D (map resources nitre, guano, alabaster).

Nothing here belongs to the kit. Geometry: heightfields on non-uniform axes (crisp cut steps from paired grid lines),
polar mounds that slope under the ground on every side, small props. Texturing: one 256 atlas per model with a swatch
strip at the bottom for small props. Checks: one sheet per model with the terrains of its row, rough ground (drop 0 /
6 / 12), a hill check (rim hang over the game's hill tiles) and the game zoom next to a live resource (geode).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
sys.path.insert(0, ART)
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

PLOT = 180.0
OUT = os.path.join(ART, 'out')
PROBE_MODELS = os.path.join(os.path.dirname(ART), 'content', 'r7', 'bonus_probe', 'models')
GEODE = os.path.join(PROBE_MODELS, 'art__terrain__resources__geode', 'stach1.nif')
STRIP = 0.125            # bottom 32 texel rows of a 256 atlas: plain-colour ramps for small props


# ================================================================================================ geometry
def axis(lo, hi, n, cuts=(), eps=0.3, clear=1.5):
    """Grid axis from lo to hi with about n lines, plus a PAIR of lines at every cut (c - eps, c + eps): a heightfield
    that jumps between the pair gets a crisp near-vertical face with a straight top edge (quarry steps)."""
    a = np.linspace(lo, hi, n)
    for c in cuts:
        a = a[np.abs(a - c) > clear]
    extra = [[c - eps, c + eps] for c in cuts]
    return np.unique(np.concatenate([a] + [np.asarray(e, np.float64) for e in extra]))


def grid_mesh(xs, ys, hfun):
    """Face-up heightfield over the axes xs (east) and ys (north), z = hfun(X, Y); no skirt (slope it yourself)."""
    X, Y = np.meshgrid(xs, ys)
    Z = np.asarray(hfun(X, Y), np.float64)
    v = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    return mk.Mesh(v, mk._grid_faces(len(xs), len(ys))).smooth_normals()


def polar_mesh(radii, nseg, hfun, rot=0.0):
    """Polar heightfield (centre + rings), no skirt."""
    return mk.polar_heightfield(radii, nseg, hfun, skirt=0, rot=rot)


def outline_r(theta, seed, amp=0.12, freq=1.6):
    """Smooth irregular radius factor around a circle (1 +- amp)."""
    P = np.stack([np.cos(theta) * freq, np.sin(theta) * freq, np.full(np.shape(theta), seed * 3.17)], -1)
    sh = np.shape(theta)
    return 1.0 + amp * (2 * tk.fbm(P.reshape(-1, 3), 1.0, 3, seed).reshape(sh) - 1)


def sink(z, rn, r_edge=1.0, slope=40.0, floor=-34.0):
    """Beyond the normalised radius r_edge the surface keeps falling: z - slope * (rn - r_edge), never below floor."""
    return np.maximum(floor, np.where(rn > r_edge, np.minimum(z, z - slope * (rn - r_edge)), z))


def tag(m, *vals):
    c = list(vals) + [0.0] * (4 - len(vals))
    m.c = np.tile(np.asarray(c[:4], np.float64), (m.nvert, 1))
    return m


def needle(h, r, seg=4, lean=(0.0, 0.0), z0=-3.0, seed=0):
    """A pointed crystal prism: seg sides from z0 to a point at h, its tip shifted by lean (dx, dy)."""
    rng = np.random.default_rng(seed)
    a = 2 * np.pi * (np.arange(seg) + rng.uniform(-0.1, 0.1, seg)) / seg + rng.uniform(0, np.pi)
    ring0 = np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, z0)], 1)
    k = 0.72                                                         # the prism runs straight, then the point
    zs = z0 + (h - z0) * k
    ring1 = np.stack([r * 0.92 * np.cos(a) + lean[0] * k, r * 0.92 * np.sin(a) + lean[1] * k, np.full(seg, zs)], 1)
    tip = np.array([[lean[0], lean[1], h]])
    v = np.vstack([ring0, ring1, tip])
    f = []
    for j in range(seg):
        jn = (j + 1) % seg
        f += [(j, jn, seg + jn), (j, seg + jn, seg + j), (seg + j, seg + jn, 2 * seg)]
    m = mk.Mesh(v, f)
    mk.orient_outward(m)
    return m.flat_normals()


# ================================================================================================ swatch strip
def squeeze(m, frac=STRIP):
    m.uv = m.uv * np.array([1.0, 1.0 - frac])
    return m


def strip_uv(m, u0, u1, t, frac=STRIP):
    """uvs inside the swatch strip: u from u0 (t = 0) to u1 (t = 1), v in the strip's middle row."""
    t = np.clip(np.asarray(t, np.float64), 0, 1)
    m.uv = np.stack([u0 + (u1 - u0) * t, np.full(m.nvert, 1 - frac / 2)], 1)
    return m


def paint_strip(img, swatches, frac=STRIP):
    """swatches = [(u0, u1, stops), ...]: ramps painted into the strip rows. stops: [(pos 0..1, colour), ...] as
    tk.ramp, or plain colours spaced evenly."""
    S = img.shape[0]
    r0 = int(round(S * (1 - frac)))
    xs = (np.arange(S) + 0.5) / S
    for u0, u1, stops in swatches:
        if not isinstance(stops[0], tuple):
            stops = [(k / max(len(stops) - 1, 1), c) for k, c in enumerate(stops)]
        sel = (xs >= u0 - 1.5 / S) & (xs <= u1 + 1.5 / S)
        t = np.clip((xs[sel] - u0) / max(u1 - u0, 1e-6), 0, 1)
        row = tk.ramp(t, stops)
        img[r0:, sel, :3] = row[None, :, :]
        img[r0:, sel, 3] = 1.0
    return img


# ================================================================================================ decals
def decal(size, z, cx=0.0, cy=0.0, n=10):
    m = mk.grid(n, n, size)
    m.v[:, 2] = z
    m.translate(cx, cy, 0)
    mk.planar_uv(m, extent=(cx - size / 2, cx + size / 2, cy - size / 2, cy + size / 2))
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def decal_points(res, size, cx=0.0, cy=0.0):
    yy, xx = (np.mgrid[0:res, 0:res] + 0.5) / res
    return np.stack([(cx - size / 2 + xx * size).ravel(), (cy + size / 2 - yy * size).ravel(), np.zeros(res * res)], 1)


# ================================================================================================ checks
def _game_cam(ss, W, H):
    dist = 1700.0
    for _ in range(3):
        cam = preview.oblique(target=(0, 0, 0), dist=dist, pitch=50, W=640 * ss, H=420 * ss, fov=40)
        p = cam.project(np.array([[-PLOT / 2, 0, 0], [PLOT / 2, 0, 0]]))
        dist *= (abs(p[0][1] - p[0][0]) / ss) / 120.0
    cam.W, cam.H = W * ss, H * ss
    return cam


def _close_cam(ss, W, H, z=10.0, dist=1.5):
    return preview.oblique(target=(0, 0, z), dist=PLOT * dist, pitch=45, W=W * ss, H=H * ss, fov=38)


def _im(models, cam, t, ss):
    return preview._to_im(preview._downsample(preview.render(models, cam, t), ss))


def check_sheet(name, terrains, ss=2, cw=300, ch=220):
    """One row per terrain: flat close-up | rough drop 0 | rough drop 6 | rough drop 12 | game zoom (with the live geode
    one plot east) | game zoom enlarged x2. Written to out/<name>/<name>_check.png."""
    nif = os.path.join(OUT, name, name + '.nif')
    m = preview.Model(nif, 1.0)
    refs = [preview.Model(GEODE, 1.0, (PLOT, 0, 0), label='geode')] if os.path.exists(GEODE) else []
    rows = []
    for t in terrains:
        row = [_im([m], _close_cam(ss, cw, ch), t, ss)]
        for drop in (0.0, 6.0, 12.0):
            g = preview.RoughGround(t, 16.0, 1, 200.0, drop)
            row.append(_im([m, g], _close_cam(ss, cw, ch), t, ss))
        gz = _im([m] + refs, _game_cam(ss, cw, ch), t, ss)
        row.append(gz)
        c = gz.crop((cw // 2 - 75, ch // 2 - 70, cw // 2 + 75, ch // 2 + 40)).resize((300, 220), Image.LANCZOS)
        row.append(c)
        rows.append((t, row))
        print('  check: %s on %s' % (name, t))
        sys.stdout.flush()
    labels = ['flat ground, close', 'rough, drop 0 (inland)', 'rough, drop 6 (coast)', 'rough, drop 12 (low coast)',
              'game zoom (geode one plot east)', 'game zoom x2']
    W = 6 + len(labels) * (cw + 6)
    H = 40 + len(rows) * (ch + 22)
    im = Image.new('RGB', (W, H), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    dr.text((6, 6), '%s - check sheet (rough ground relief 16)' % name, fill=(235, 235, 235))
    for k, lab in enumerate(labels):
        dr.text((6 + k * (cw + 6), 22), lab, fill=(200, 200, 200))
    y = 40
    for t, row in rows:
        dr.text((6, y), t, fill=(235, 235, 120))
        for k, img in enumerate(row):
            im.paste(img, (6 + k * (cw + 6), y + 14))
        y += ch + 22
    p = os.path.join(OUT, name, name + '_check.png')
    im.save(p)
    print(p)
    return p


def hill_check(name):
    """Rim hang over the game's 15 hill tiles (review.py's two layouts): how far the model's lowest rim geometry
    stays ABOVE the hill ground (a gap shows if > ~2), and the share of the footprint the hill buries."""
    import review
    nif = os.path.join(OUT, name, name + '.nif')
    tiles = review._hill_tiles()
    n, half = 90, PLOT / 2
    ztop, zbot = review._topdown(nif, n, half)
    foot = np.isfinite(ztop)
    out = np.zeros_like(foot)
    out[0, :], out[-1, :], out[:, 0], out[:, -1] = ~foot[0, :], ~foot[-1, :], ~foot[:, 0], ~foot[:, -1]
    while True:
        p = np.pad(out, 1)
        grow = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~foot & ~out
        if not grow.any():
            break
        out |= grow
    po = np.pad(out, 1, constant_values=True)
    rim = foot & (po[:-2, 1:-1] | po[2:, 1:-1] | po[1:-1, :-2] | po[1:-1, 2:])
    vis = foot & (ztop > 0.5)
    hang, bur = -99.0, (0.0, 0.0)
    for t in tiles:
        for lab, g in review._layouts(t, n):
            hang = max(hang, float((zbot - g)[rim].max()))
            over = (g - ztop)[vis]
            share = float((over > 0).mean()) if over.size else 0.0
            if share > bur[0]:
                bur = (share, float(over.max()))
    s = '%s hill check: rim bottom z %.1f..%.1f, worst HANG %.1f units (gap if > ~2), worst BURIED %.0f %% of the visible footprint (up to %.1f units)' % (
        name, zbot[rim].min(), zbot[rim].max(), hang, bur[0] * 100, bur[1])
    print(s)
    return s
