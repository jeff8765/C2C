# -*- coding: utf-8 -*-
"""k_sea - tidal flats, shallows, foam and boats for tile improvements on the sea. T = patch.Tile, B = patch.Build.

For tile improvements the game's sea surface lies at z = 0 (measured in game run v2impr1, 2026-12-22, on the salt heaps; natural
wonders are placed differently, see SCULPT_GUIDE) and hides all that lies lower. The picture of a sea improvement lies just above it (Z)
and writes depth. glview draws a half transparent sea last of all: end a scene with  return ks.lift(parts, tex, n)  - draft builds
(n < 700) get the game's opaque sea; saved models stay as they are."""
import math

import numpy as np
from scipy import ndimage as ndi

import meshkit as mk
import nifkit
import sculpt as sc
from sculpt import lerp, sstep, tint

Z = 1.4                    # above the water: near enough to look flat, far enough not to flicker with it


def lift(parts, tex, n, terrain='coast'):
    for p in parts:
        if p.name == 'ground':
            p.kind = 'blend_zw'                          # else the water is drawn over it
    if n < 700:
        import terrains
        for p in parts:
            p.v = p.v + np.array([0.0, 0.0, 0.4])
        w = terrains.water_plane()
        a = np.asarray(w['img'])[..., :3]
        t = np.tile(np.asarray(terrains.get(terrain)['tiles'][0]), (3, 3, 1))
        fl = np.stack([ndi.zoom(t[..., k], a.shape[0] / t.shape[0], order=1) for k in range(3)], -1)[:a.shape[0], :a.shape[1]]
        s, u = 7.5 * float(w['repeat_units']), 15.0
        v = np.array([[-s, -s, 0.05], [s, -s, 0.05], [s, s, 0.05], [-s, s, 0.05]])
        m = mk.Mesh(v, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, u], [u, u], [u, 0], [0, 0.0]]), np.tile([0.0, 0.0, 1.0], (4, 1)))
        parts = parts + [nifkit.Part('preview_sea', m, 'preview_sea.dds', emissive=(0.035, 0.035, 0.035))]
        tex = dict(tex, **{'preview_sea.dds': (np.clip(a * w['alpha'] + fl * (1 - w['alpha']), 0, 1), 'dxt1')})
    return parts, tex


def shore(T, col, sd, wide=17.0, shallow=('#4f9a98', '#2f7488'), foam=0.85, strength=0.62):
    """Lets a picture end in the sea. sd = distance to the water line in units, positive = dry; col = colours of the dry part.
    Outside: a foam line, then shallows that fade into the open sea. Returns (colour, cover)."""
    w = T.noise(16, 4, 501)
    far = np.clip(-sd / (wide * (1 + 0.35 * w)), 0, 1)
    out = tint(lerp(shallow[0], shallow[1], far ** 0.8), 1 + 0.10 * T.noise(5, 4, 502))
    a = strength * (1 - far) ** 1.25
    r = 0.6 * T.noise(6, 4, 503)
    line = np.exp(-((sd + 0.7 + r) / 0.55) ** 2) + 0.55 * np.exp(-((sd + 4.4 + 2.2 * r) / 0.6) ** 2) * sstep(-0.05, 0.25, T.noise(12, 4, 504))
    line = np.clip(line * (0.55 + 0.75 * T.noise(3.2, 3, 505) + 0.25), 0, 1) * foam
    dry = sstep(-0.5, 0.5, sd)
    c = lerp(out, col, dry)
    c = lerp(c, '#eef5f4', line)
    a = np.maximum(np.maximum(a, dry), 0.92 * line)
    return c, a * sstep(92.5, 88, np.maximum(np.abs(T.X), np.abs(T.Y)))


def blob(T, r=74.0, p=3.4, wobble=0.13, seed=1, sx=1.0, sy=1.0):
    """Signed distance (roughly, units) of a rounded, ragged island: positive inside."""
    a = np.arctan2(T.Y / sy, T.X / sx)
    q = (np.abs(T.X / sx) ** p + np.abs(T.Y / sy) ** p) ** (1.0 / p)
    k = r * (1 + wobble * sc.fbm(np.cos(a) * 1.9, np.sin(a) * 1.9, 1.0, 4, T.seed * 5 + seed))
    return (k - q) + 2.6 * T.noise(13, 4, 510 + seed)


def flats(T, wet=0.45, dry=('#b9a27c', '#d2be98'), dark=('#83765c', '#9c8d70'), sky=('#6f9aa6', '#a7c4cb'), seed=0):
    """Tidal sand with ripples and standing water. Returns (colour, relief, pools 0..1)."""
    g = T.noise(32, 5, 520 + seed)
    damp = sstep(-0.35, 0.40, g + (wet - 0.5) * 1.2)
    pools = sstep(0.16, 0.30, g + (wet - 0.5) * 0.9 + 0.05 * T.noise(6, 3, 521 + seed))
    y = T.Y + 5.0 * T.noise(34, 3, 522 + seed) + 0.9 * T.noise(9, 3, 523 + seed)
    rip = np.sin(y * 2 * math.pi / 2.6)
    c = lerp(lerp(dry[0], dry[1], 0.5 + 0.35 * rip), lerp(dark[0], dark[1], 0.5 + 0.35 * rip), damp)
    c = tint(c, 1 + 0.13 * T.photo('sand', 30))
    pool = lerp(sky[0], sky[1], sstep(-0.2, 0.5, T.noise(18, 3, 524 + seed)))
    c = lerp(c, pool, 0.82 * pools)
    return c, 0.35 * rip * (1 - pools) - 0.35 * pools, pools


def boat(B, x, y, rot, L=15.0, W=5.0, H=2.4, hull='hull', deck='deck', cabin=None, z=None, tone=1.0):
    """Open work boat: pointed bow, flat stern, a deck a little below the rim; cabin = key of a small wheelhouse."""
    f = B.frame(x, y, rot)
    z = B.z if z is None else z
    out = [(-0.5, -0.42), (0.10, -0.50), (0.36, -0.30), (0.5, 0.0), (0.36, 0.30), (0.10, 0.50), (-0.5, 0.42)]
    P = [(u * L, v * W) for u, v in out]
    m = len(P)
    for k in range(m):
        p, q = P[k], P[(k + 1) % m]
        rise = [H * (1.0 + (0.35 if e[0] > 0.3 * L else 0.0)) for e in (p, q)]
        lo = 0.80
        B.poly([f(p[0] * lo, p[1] * lo, z - 1.5), f(q[0] * lo, q[1] * lo, z - 1.5), f(q[0], q[1], z + rise[1]), f(p[0], p[1], z + rise[0])],
               [(k / m, 1), ((k + 1) / m, 1), ((k + 1) / m, 0), (k / m, 0)], hull, tone)
    B.poly([f(p[0] * 0.98, p[1] * 0.98, z + H * 0.82) for p in P], [(0.5 + p[0] / L, 0.5 - p[1] / W) for p in P], deck, tone)
    if cabin:
        cx, cy, _ = f(-0.26 * L, 0, 0)
        B.box3(cx, cy, rot, 0.24 * L, 0.62 * W, 3.0, cabin, cabin, z=z + H * 0.8, base=False, stamp=False)
    B.stamp(x, y, rot, L * 0.9, W, H)


def buoys(B, pts, key, r=0.9, h=1.3):
    for x, y in pts:
        B.post(x, y, h, r, key, seg=5, r1=r * 0.55, base=False, stamp=False)


def poles(T, xs, y, h, r=0.55):
    """Lets the light see a row of thin poles (their shadows on the sand)."""
    for x in xs:
        T.B = np.where(np.hypot(T.X - x, T.Y - y) < r, h, T.B)
