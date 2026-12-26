# -*- coding: utf-8 -*-
"""Aerostat Habitat (batch WI, IMPROVEMENT_HZ_AEROSTAT_HABITAT) - tile improvement on Venus (VENUS, VENUS_LOWLANDS,
VENUS_HIGHLANDS - space-body land plots of the Sol map).

Row brief (art_WI.tsv): a floating town, about 0.6 plot across, hovering well above the ground - three to five large
pale gold spheres or rounded envelopes joined by thin gangways, a glass-walled gondola town hanging under the largest,
small solar panels on top; recognisable as balloons carrying a town; must not touch the ground; no ground plate.

What stands on the plot: four pale gold envelopes (radius 21, 15, 14, 13) floating with their centres at z 56-62 (the
mod's asteroids float at 31-70), about 100 units across, with dark gore seams, a darker band at the equator and solar
arrays (dark blue panels) on their tops; tube gangways from the big envelope to the three small ones; under the big
one, on six cables, a two-tier glass-walled gondola town (z 18-33) with lit windows (a little emissive) and a dark
keel. Nothing reaches lower than z 12. On the ground only a faint soft shadow disc (blended, z 2.5, alpha at most
0.32) so the eye places the town over its plot (README, bodies in open space). Budget: about 1,400 triangles, one
256 x 256 DXT5 texture.

    python scenes\\hz_impr_aerostat_habitat.py [quick|full|stage]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_impr_aerostat_habitat'
BATCH = 'WI'

A = G.Atlas(256)
A.grid(['env_top', 'env_low', 'glass', 'shadow'], 0, 0, 4, 64)
A.grid(['frame', 'keel', 'steel', 'deck'], 0, 64, 4, 64)


def p_env(top):
    def f(U, V, iw, ih):
        du, dv = U - 0.5, V - 0.5
        r = np.hypot(du, dv) * 2                                   # 0 at the pole, 1 at the equator
        a = np.arctan2(dv, du)
        base = '#e4d39b' if top else '#c9b67c'
        col = G.fill(U, base) * (0.95 + 0.08 * G.noise_img(U, V, iw, ih, 0.15, 3 if top else 4))[..., None]
        gore = np.abs(np.modf(a / (2 * np.pi) * 16 + 0.5)[0] - 0.5) < 0.035
        col = G.lay(col, C(base) * 0.72, (gore & (r > 0.25)).astype(np.float64))
        col = G.lay(col, '#7c6f55', (r > 0.90).astype(np.float64))                # the equator band
        if top:                                                                   # the solar array round the top
            sq = (np.abs(du) < 0.10) & (np.abs(dv) < 0.10)                     # small panels, not a screen
            cell = (np.modf((du + 0.10) / 0.20 * 3)[0] > 0.12) & (np.modf((dv + 0.10) / 0.20 * 3)[0] > 0.12)
            col = G.lay(col, '#1d2c52', (sq & cell).astype(np.float64))
            col = G.lay(col, '#9aa0a6', (sq & ~cell).astype(np.float64))
        return col
    return f


def p_shadow(U, V, iw, ih):
    r = np.hypot(U - 0.5, V - 0.5) * 2
    al = 0.32 * tk.smoothstep(1.0, 0.25, r) * (0.85 + 0.3 * G.noise_img(U, V, iw, ih, 0.1, 5))
    return np.concatenate([G.fill(U, '#1a1410'), np.clip(al, 0, 0.32)[..., None]], -1)


def p_town_glass(U, V, iw, ih):
    """Glass walls of the gondola town: tall lit windows (warm), white frames, floor bands."""
    col = tk.ramp(V.ravel(), [(0, '#cfe3e8'), (1, '#8fb3bf')]).reshape(U.shape + (3,))
    lit = (G.h1(np.floor(U * 14) * 3 + np.floor(V * 3), 6) < 0.45)
    col = np.where(lit[..., None], G.mix_rgb(col, C('#f2d58c'), 0.55), col)
    frame = (np.modf(U * 14)[0] < 0.10) | (np.modf(V * 3)[0] < 0.08)
    return G.lay(col, '#f4f2ec', frame.astype(np.float64))


A.paint('env_top', p_env(True))
A.paint('env_low', p_env(False))
A.paint('glass', p_town_glass)
A.paint('shadow', p_shadow)
A.paint('frame', G.p_flat('#e8e6e0', 0.04, 7))
A.paint('keel', G.p_flat('#4a4f55', 0.08, 8))
A.paint('steel', G.p_flat('#8c939a', 0.06, 9))
A.paint('deck', G.p_flat('#b9b7b0', 0.06, 10))

B = G.Builder()


def envelope(cx, cy, cz, r, seg, rings, squash=0.96):
    """Two half domes (upper on env_top with the solar array, lower on env_low), top-down planar uvs each."""
    for top in (True, False):
        m = mk.dome(r, r, r * squash, seg=seg, rings=rings, z0=0.0)
        if not top:
            m.rotate_x(180)
        cell = 'env_top' if top else 'env_low'
        u0, v0, u1, v1 = A.uv(cell)
        m.uv = np.stack([u0 + (u1 - u0) * np.clip(0.5 + m.v[:, 0] / (2 * r), 0, 1),
                         v0 + (v1 - v0) * np.clip(0.5 - m.v[:, 1] / (2 * r), 0, 1)], 1)
        m.translate(cx, cy, cz)
        B.add_mesh('buildings', m, local=False)


ENV = [(0.0, 4.0, 62.0, 21.0, 18, 7), (-37.0, -13.0, 56.0, 14.0, 14, 5), (35.0, -17.0, 58.0, 15.0, 14, 5),
       (5.0, 39.0, 60.0, 13.0, 14, 5)]
for (x, y, z, r, seg, rings) in ENV:
    envelope(x, y, z, r, seg, rings)


def tube(p0, p1, r, cell, part='buildings'):
    d = p1 - p0
    L = np.linalg.norm(d)
    t = d / L
    nrm = np.cross(t, [0, 0, 1.0])
    if np.linalg.norm(nrm) < 1e-6:
        nrm = np.array([1.0, 0, 0])
    nrm /= np.linalg.norm(nrm)
    up = np.cross(nrm, t)
    ring0 = [p0 + r * (math.cos(k * math.pi / 2 + math.pi / 4) * nrm + math.sin(k * math.pi / 2 + math.pi / 4) * up) for k in range(4)]
    ring1 = [p1 + r * (math.cos(k * math.pi / 2 + math.pi / 4) * nrm + math.sin(k * math.pi / 2 + math.pi / 4) * up) for k in range(4)]
    for k in range(4):
        kn = (k + 1) % 4
        quad = np.array([ring0[k], ring0[kn], ring1[kn], ring1[k]])
        B.poly(part, quad, G.quad_uv(A.uv(cell)), out=quad.mean(0) - (p0 + p1) / 2, local=False)


# gangways from the big envelope to the small ones (a little sag in the middle)
c0 = np.array(ENV[0][:3])
for (x, y, z, r, seg, rings) in ENV[1:]:
    ci = np.array([x, y, z])
    d = ci - c0
    dh = d / np.linalg.norm(d)
    pa = c0 + dh * ENV[0][3] * 0.97 + np.array([0, 0, -4.0])
    pb = ci - dh * r * 0.97 + np.array([0, 0, -3.0])
    mid = (pa + pb) / 2 + np.array([0, 0, -2.0])
    tube(pa, mid, 0.9, 'steel')
    tube(mid, pb, 0.9, 'steel')
# the gondola town under the big envelope: two glass tiers, decks, a keel, six cables
gx, gy = c0[0], c0[1]
for (z0, h, r, seg) in ((18.0, 9.0, 10.5, 14), (27.0, 6.0, 7.0, 12)):
    side = mk.cylinder(r, h, seg=seg, caps=False, z0=z0, smooth=False)
    ang = (np.arctan2(side.v[:, 1], side.v[:, 0]) / (2 * np.pi)) % 1.0
    u0, v0, u1, v1 = A.uv('glass')
    side.uv = np.stack([u0 + (u1 - u0) * ang, v0 + (v1 - v0) * (z0 + h - side.v[:, 2]) / h], 1)
    side.translate(gx, gy, 0)
    B.add_mesh('glass', side, local=False)
    deck = mk.disc(r + 0.6, seg=seg, z=z0 + h)
    deck.uv = G.rect_uv(A.uv('deck'), 0.5 + deck.v[:, 0] / (2 * r + 1.2), 0.5 - deck.v[:, 1] / (2 * r + 1.2))
    deck.translate(gx, gy, 0)
    B.add_mesh('buildings', deck, local=False)
keel = mk.cylinder(2.0, 6.0, seg=14, r_top=10.5, caps=False, z0=12.0, smooth=True)
keel.uv = G.rect_uv(A.uv('keel'), 0.5 + keel.v[:, 0] / 24.0, 0.5 - keel.v[:, 1] / 24.0)
keel.translate(gx, gy, 0)
B.add_mesh('buildings', keel, local=False)
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    p0 = np.array([gx + 6.2 * math.cos(a), gy + 6.2 * math.sin(a), 33.0])
    p1 = np.array([gx + 9.5 * math.cos(a), gy + 9.5 * math.sin(a), c0[2] - ENV[0][3] * 0.93])
    tube(p0, p1, 0.28, 'steel')
# the faint shadow disc on the ground, straight below (not sun-true: it only places the town over its plot)
sh = G.decal_mesh(46.0, 2.5, A, 'shadow', rings=3, seg=28)
sh.translate(c0[0] - 2.0, c0[1] + 2.0, 0)
B.add_mesh('ground', sh, local=False)

PARTS = [('buildings', 'opaque', {}), ('glass', 'opaque', {'emissive': (0.22, 0.20, 0.15)}), ('ground', 'blend', {})]
NOTES = ('Aerostat Habitat: 4 pale gold envelopes (r 21/15/14/13, centres z 56-62) with gore seams, equator band and '
         'solar arrays on top; tube gangways; a two-tier lit glass gondola town on 6 cables under the big one (z 12-33); '
         'a faint shadow disc on the ground (blend, alpha <= 0.32). Nothing lower than z 12.')

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'quick'
    if mode == 'stage':
        G.stage(NAME, BATCH)
    elif mode == 'full':
        G.finish(NAME, B, A, PARTS, terrains=('venus', 'venus_highlands', 'venus_lowlands'), notes=NOTES)
        G.review(NAME, 'venus')
    else:
        G.quick(NAME, B, A, PARTS, terrain='venus', dist=340, target_z=30.0)
