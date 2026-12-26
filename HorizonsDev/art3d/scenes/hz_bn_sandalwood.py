# -*- coding: utf-8 -*-
"""Sandalwood (map resource, round 7 batch TR): two slender sandalwood trees and a stack of golden heartwood billets.

* Trees: thin dark grey-brown trunks (52 and 44 high), a few rising-then-drooping branches, open crowns of small dull
  olive clumps - rounded and drooping, unlike the flat-topped savanna acacias the plot may carry.
* Billets: nine debarked logs in three rows on a low mound of red earth in front (south-east) of the trees, their
  cut ends golden with darker rings and a pale rim: the signature colour, as a big patch facing the camera.
* Ground (RULE): trunks run down to z -22; the logs lie on the mound, which slopes under the ground on every side
  (z -22 at its ragged outline), so nothing floats on a low coast plot.
One opaque part, one 256 DXT1 atlas.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _r7_mod_a_common as ca  # noqa: E402

NAME = 'hz_bn_sandalwood'
SINK = -22.0
TRUNK, CROWN, LOG, LOGEND, MOUND = 0.10, 0.30, 0.50, 0.60, 0.80
TREES = [(-28, 12, 56, 3.4, 0), (18, 30, 46, 2.8, 1)]        # x, y, height, base radius, seed
PILE = (14.0, -14.0, 74.0)                                    # x, y, heading of the logs (degrees)


def tree(x, y, h, r, seed):
    rng = np.random.default_rng(seed + 11)
    lean = rng.uniform(0, 2 * np.pi)
    zs = np.array([SINK, 0.0, h * 0.3, h * 0.6, h * 0.85, h])
    bend = 3.0 * (np.clip(zs, 0, h) / h) ** 2
    pts = np.stack([x + bend * math.cos(lean), y + bend * math.sin(lean), zs], 1)
    rad = r * np.array([1.05, 1.0, 0.8, 0.6, 0.45, 0.3])
    parts = [ca.set_kind(ca.trunk(pts, rad, seg=6), TRUNK)]
    crowns = []
    nb = 5
    a0 = rng.uniform(0, 360)
    for k in range(nb):
        zb = h * (0.5 + 0.38 * k / (nb - 1))
        a = math.radians(a0 + 137.5 * k)
        L = h * rng.uniform(0.28, 0.36) * (1 - 0.3 * k / nb)
        tt = np.interp(zb, zs, np.arange(len(zs)))
        base = np.array([np.interp(tt, np.arange(len(zs)), pts[:, 0]), np.interp(tt, np.arange(len(zs)), pts[:, 1]), zb])
        mid = base + [L * 0.55 * math.cos(a), L * 0.55 * math.sin(a), L * 0.45]
        end = base + [L * math.cos(a), L * math.sin(a), L * 0.35]
        parts.append(ca.set_kind(ca.trunk([base, mid, end], [r * 0.32, r * 0.2, r * 0.1], seg=4), TRUNK))
        crowns.append(end + [0, 0, -1.5])
        crowns.append(mid + [0, 0, 1.0])
    crowns.append(pts[-1] + [0, 0, 2.0])
    for j, c in enumerate(crowns):
        s = rng.uniform(1.0, 1.35)
        cl = ca.lumpy(7.5 * s, 7.0 * s, 4.6 * s, 1.6 * s, seed=seed * 50 + j, seg=7, rings=4, scale=1 / 3.0)
        cl.v[:, 2] -= 0.35 * np.hypot(cl.v[:, 0], cl.v[:, 1]) * (cl.v[:, 2] < 0)      # drooping lower edge
        cl.smooth_normals()
        cl.translate(*c)
        parts.append(ca.tag(cl, CROWN, j / 20.0))
    return parts


def pile():
    px, py, hd = PILE
    parts = []
    md = ca.mound(44, 38, 2.5, depth=SINK, r_flat=0.3, seed=4, nseg=22, rings=8, cx=px, cy=py, rot=hd)
    parts.append(ca.tag(md, MOUND))
    r, L = 4.0, 30.0
    rows = [(4, 2.4 + r * 0.8), (3, 2.4 + r * 0.8 + 2 * r * 0.88), (2, 2.4 + r * 0.8 + 4 * r * 0.88)]
    a = math.radians(hd)
    across = np.array([-math.sin(a), math.cos(a), 0.0])
    along = np.array([math.cos(a), math.sin(a), 0.0])
    rng = np.random.default_rng(5)
    n = 0
    for cnt, z in rows:
        for i in range(cnt):
            off = (i - (cnt - 1) / 2) * 2 * r * 1.02
            c = np.array([px, py, z]) + across * off + along * rng.uniform(-1.5, 1.5)
            rr = r * rng.uniform(0.9, 1.05)
            side, caps = ca.log(L * rng.uniform(0.9, 1.0), rr, seg=8, axis_heading=hd + rng.uniform(-3, 3), at=c)
            ca.tag(side, LOG, n / 20.0)
            # cap tags: idx = log number, third channel = radial coordinate (0 centre .. 1 rim)
            caps.c = np.zeros((caps.nvert, 4))
            caps.c[:, 0], caps.c[:, 1], caps.c[:, 3] = LOGEND, n / 20.0, 1.0
            cen = np.zeros(caps.nvert, bool)
            seg = (caps.nvert // 2) - 1
            cen[0] = cen[seg + 1] = True
            caps.c[~cen, 2] = 1.0
            parts += [side, caps]
            n += 1
    return parts


def build_mesh():
    parts = []
    for t in TREES:
        parts += tree(*t)
    parts += pile()
    ca.assert_sunk([('trunk', p) for p in parts if abs(p.c[0, 0] - TRUNK) < 0.01 and p.v[:, 2].min() < -5], -20.0, NAME)
    ca.assert_sunk([('mound', p) for p in parts if abs(p.c[0, 0] - MOUND) < 0.01], -20.0, NAME)
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    K = len(P)
    kind, rr = C[:, 0], C[:, 2]
    n1 = tk.fbm(P, 1 / 5.0, 3, 7)
    bark = tk.mix(np.tile(tk.C('#4a3e34'), (K, 1)), tk.C('#6b5c4e'), tk.smoothstep(0.4, 0.7, tk.fbm(P * [1, 1, 0.15], 1 / 1.5, 2, 8)))
    crown = tk.mix(np.tile(tk.C('#5d6d34'), (K, 1)), tk.C('#7f8c4a'), n1)
    crown = tk.mix(crown, tk.C('#3c4a24'), tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 2.0, 2, 9)) * 0.7)
    crown = tk.mix(crown, tk.C('#93a05a'), tk.smoothstep(0.3, 0.9, N[:, 2]) * 0.3)
    grain = tk.fbm(P, 1 / 2.5, 3, 10)
    side = tk.mix(np.tile(tk.C('#c98f45'), (K, 1)), tk.C('#e2b060'), grain)
    side = tk.mix(side, tk.C('#9a6a34'), tk.smoothstep(0.62, 0.75, tk.fbm(P, 1 / 1.2, 2, 11)) * 0.6)
    rings = 0.5 + 0.5 * np.sin(rr * 22.0 + 2 * tk.fbm(P, 1 / 3.0, 2, 12))
    end = tk.mix(np.tile(tk.C('#eaa83a'), (K, 1)), tk.C('#b8762c'), rings * 0.55)
    end = tk.mix(end, tk.C('#a8682c'), tk.smoothstep(0.25, 0.0, rr) * 0.7)
    end = tk.mix(end, tk.C('#f0d49a'), tk.smoothstep(0.85, 0.95, rr) * 0.7)
    earth = tk.mix(np.tile(tk.C('#8c4a2a'), (K, 1)), tk.C('#a8643a'), n1)
    earth = tk.mix(earth, tk.C('#8a7a46'), tk.smoothstep(0.62, 0.72, tk.fbm(P, 1 / 4.0, 2, 13)) * 0.6)   # dry grass tufts
    earth = tk.mix(earth, tk.flat_look(tk.C('#a08a54'), N, 0.8), tk.smoothstep(0.5, -5.0, P[:, 2] + 2 * n1))       # lower slope: dull soil
    col = bark
    for k, c in ((CROWN, crown), (LOG, side), (LOGEND, end), (MOUND, earth)):
        col = tk.mix(col, c, ca.is_kind(C, k, 0.05))
    ao = PROBE.ao(P, N, radius=18, dirs=8, steps=6, strength=0.8)
    lift = np.where(np.abs(kind - LOGEND) < 0.05, 0.8, np.where((np.abs(kind - MOUND) < 0.05) & (P[:, 2] < 0), 0.85, 0.55))
    col = col * (lift + (1 - lift) * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 256, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    m.c = None
    parts = [nifkit.Part('sandalwood', m, NAME + '.dds', kind='opaque')]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')},
                           terrain=['plains', 'grassland', 'scrub', 'rocky'], refs=())


if __name__ == '__main__':
    build()
    print('END-OF-JOB')
