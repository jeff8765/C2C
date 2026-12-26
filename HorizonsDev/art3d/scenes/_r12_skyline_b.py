# -*- coding: ascii -*-
"""Private helpers of round-12 modeller r12-model-b (batch VL), on top of `_r12_skyline_common.py` (read only).

    rail()        a square post between two points on a caller-given swatch (ladders, poles)
    tapered()     a faceted column of n sides tapering from r0 to r1 (shafts, towers), flat-shaded
    pyramid()     a square pyramid with an optional flat top, sides battered, run on into the ground
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402


def rail(B, A, part, p0, p1, r, cell):
    """A square post from p0 to p1 (world frame of the builder), four faces on `cell`."""
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    d = p1 - p0
    d = d / np.linalg.norm(d)
    a = np.cross(d, [0, 0, 1.0])
    if np.linalg.norm(a) < 1e-6:
        a = np.array([1.0, 0, 0])
    a = a / np.linalg.norm(a)
    b = np.cross(d, a)
    ring0 = [p0 + r * (sa * a + sb * b) for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ring1 = [p1 + r * (sa * a + sb * b) for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    c = (p0 + p1) / 2
    for i in range(4):
        j = (i + 1) % 4
        pts = np.array([ring0[i], ring0[j], ring1[j], ring1[i]])
        out = pts.mean(0) - c
        B.poly(part, pts, G.quad_uv(A.uv(cell)), out=out)


def tapered(B, A, part, x, y, r0, r1, z0, z1, cell, seg=8, rot=0.0, cap=None, u_rep=1.0):
    """A faceted upright shaft of `seg` sides from radius r0 at z0 to r1 at z1 (flat-shaded); u runs once (or u_rep
    times) around the swatch, v from the top (0) to the bottom (1). cap: swatch of a flat top."""
    u0, v0, u1, v1 = A.uv(cell)
    ang = np.linspace(0, 2 * np.pi, seg + 1) + math.radians(rot)
    for i in range(seg):
        a, b = ang[i], ang[i + 1]
        pts = np.array([[x + r0 * math.cos(a), y + r0 * math.sin(a), z0], [x + r0 * math.cos(b), y + r0 * math.sin(b), z0],
                        [x + r1 * math.cos(b), y + r1 * math.sin(b), z1], [x + r1 * math.cos(a), y + r1 * math.sin(a), z1]])
        fa = (i * u_rep / seg) % 1.0
        ua = u0 + (u1 - u0) * fa
        ub = ua + (u1 - u0) * (u_rep / seg)
        m = (a + b) / 2
        B.poly(part, pts, np.array([[ua, v1], [ub, v1], [ub, v0], [ua, v0]]),
               out=(math.cos(m), math.sin(m), (r0 - r1) / max(z1 - z0, 1e-6)), local=False)
    if cap:
        a = ang[:-1]
        pts = np.stack([x + r1 * np.cos(a), y + r1 * np.sin(a), np.full(seg, z1)], 1)
        B.poly(part, pts, G.rect_uv(A.uv(cap), 0.5 + 0.5 * np.cos(a), 0.5 - 0.5 * np.sin(a)), out=(0, 0, 1), local=False)


def pyramid(B, A, part, cx, cy, b, h, side, z0=0.0, top=0.0, top_cell=None, base=G.BASE, under=None):
    """A square pyramid of base b at z0 and height h (to the apex, or to a flat top of width `top`), sides on `side`
    (a swatch or dict n/s/e/w; v 0 at the top), continued at the same slope down to z = base on `under`."""
    k = (b - top) / 2.0 / h                          # inward run per unit of height
    zt = z0 + h
    bb = b + 2 * k * (z0 - (base if base is not None else z0))
    corners = lambda s, z: {'sw': (cx - s / 2, cy - s / 2, z), 'se': (cx + s / 2, cy - s / 2, z),
                            'ne': (cx + s / 2, cy + s / 2, z), 'nw': (cx - s / 2, cy + s / 2, z)}
    lo, hi, dp = corners(b, z0), corners(top, zt), corners(bb, base)
    order = {'s': ('sw', 'se', (0, -1, k)), 'e': ('se', 'ne', (1, 0, k)), 'n': ('ne', 'nw', (0, 1, k)), 'w': ('nw', 'sw', (-1, 0, k))}
    for f, (a, c, out) in order.items():
        cell = side[f] if isinstance(side, dict) else side
        if top:
            pts = np.array([lo[a], lo[c], hi[c], hi[a]])
            uv = G.quad_uv(A.uv(cell))
        else:
            pts = np.array([lo[a], lo[c], hi[c]])
            uv = G.rect_uv(A.uv(cell), [0, 1, 0.5], [1, 1, 0])
        B.poly(part, pts, uv, out=out, local=False)
        if base is not None and base < z0:
            B.poly(part, np.array([dp[a], dp[c], lo[c], lo[a]]), G.quad_uv(A.uv(under or cell)), out=out, local=False)
    if top and top_cell:
        B.poly(part, np.array([hi['sw'], hi['se'], hi['ne'], hi['nw']]), G.quad_uv(A.uv(top_cell)), out=(0, 0, 1), local=False)
    return zt
