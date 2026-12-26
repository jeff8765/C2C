# -*- coding: utf-8 -*-
"""Camphor (map resource, round 7 batch TR): one broad camphor laurel and a heap of pale wood chips at its foot.

* Tree: a thick grey, furrowed trunk rising from the south part of the clump and leaning north, forking into four
  big limbs; a broad dense dome of lumpy crown masses (about 105 across, top at 60) in a fresh, glossy light green
  with bronze-red patches of new leaves on top - lighter and broader than the game's dark forest and bamboo, so it
  reads on lush ground and inside a forest.
* Chips: a low cream heap of wood chips with two short cut logs (cream ends) in front (south-east), the cue that the
  wood is worked.
* Ground (RULE): trunk to z -22; the heap slopes under the ground on every side; the logs lie on the heap.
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

NAME = 'hz_bn_camphor'
SINK = -22.0
TRUNK, CROWN, CHIPS, LOG, LOGEND = 0.10, 0.30, 0.50, 0.65, 0.80
BASE = np.array([6.0, -24.0])          # trunk foot
CROWN_C = np.array([-4.0, 10.0])       # crown centre
PILE = (34.0, -42.0)


def tree():
    rng = np.random.default_rng(31)
    parts = []
    fork = np.array([BASE[0] - 2.5, BASE[1] + 9.0, 25.0])
    tr = ca.trunk([[BASE[0], BASE[1], SINK], [BASE[0], BASE[1], 0.0], [BASE[0] - 0.5, BASE[1] + 2.5, 11.0], fork],
                  [6.2, 6.0, 5.0, 4.2], seg=9)
    parts.append(ca.tag(tr, TRUNK))
    tips = []
    for k, (a, L, up) in enumerate(((60, 30, 0.75), (150, 32, 0.6), (240, 26, 0.7), (330, 30, 0.6))):
        aa = math.radians(a)
        d = np.array([math.cos(aa), math.sin(aa), 0.0])
        end = fork + d * L + [CROWN_C[0] - BASE[0], CROWN_C[1] - BASE[1], 0] * np.array([0.5, 0.5, 0]) + [0, 0, L * up]
        mid = (fork + end) / 2 + [0, 0, 3.0]
        parts.append(ca.tag(ca.trunk([fork, mid, end], [3.4, 2.4, 1.4], seg=6), TRUNK))
        tips.append(end)
    # crown masses on a broad dome
    cz = 36.0
    spots = []
    for i in range(8):
        a = 2 * math.pi * i / 8 + rng.uniform(-0.2, 0.2)
        spots.append((CROWN_C[0] + 38 * math.cos(a), CROWN_C[1] + 33 * math.sin(a), cz - 1 + rng.uniform(-2, 2), 17.0))
    for i in range(5):
        a = 2 * math.pi * (i + 0.5) / 5
        spots.append((CROWN_C[0] + 19 * math.cos(a), CROWN_C[1] + 17 * math.sin(a), cz + 10 + rng.uniform(-1, 1), 17.5))
    spots.append((CROWN_C[0], CROWN_C[1], cz + 17, 14.0))
    for j, (x, y, z, r) in enumerate(spots):
        s = rng.uniform(0.9, 1.08)
        cl = ca.lumpy(r * s, r * s * 0.95, r * 0.68 * s, 4.2, seed=200 + j, seg=9, rings=5, scale=1 / 6.0)
        cl.translate(x, y, z)
        parts.append(ca.tag(cl, CROWN, j / 20.0))
    return parts


def pile():
    px, py = PILE
    parts = [ca.tag(ca.mound(38, 30, 5.0, depth=SINK, r_flat=0.3, seed=7, nseg=20, rings=7, cx=px, cy=py, rot=-20), CHIPS)]
    for k, (dx, dy, hd, L, r) in enumerate(((-3, 3, 20, 20, 3.6), (4, -4, -12, 16, 3.2))):
        side, caps = ca.log(L, r, seg=8, axis_heading=hd, at=(px + dx, py + dy, 6.0 + r * 0.5 - 1.5 * k), tilt=4 * (k - 0.5))
        parts += [ca.tag(side, LOG), ca.tag(caps, LOGEND)]
    return parts


def build_mesh():
    parts = tree() + pile()
    ca.assert_sunk([('trunk', parts[0]), ('heap', [p for p in parts if abs(p.c[0, 0] - CHIPS) < 0.01][0])], -20.0, NAME)
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    K = len(P)
    kind = C[:, 0]
    n1 = tk.fbm(P, 1 / 6.0, 3, 41)
    fur = tk.fbm(P * [1, 1, 0.12], 1 / 1.3, 3, 42)
    bark = tk.mix(np.tile(tk.C('#8a8478'), (K, 1)), tk.C('#a49e90'), tk.smoothstep(0.45, 0.65, fur))
    bark = tk.mix(bark, tk.C('#4a463e'), tk.smoothstep(0.4, 0.28, fur) * 0.85)
    leaf = tk.mix(np.tile(tk.C('#6aa83a'), (K, 1)), tk.C('#8cc44a'), n1)
    gaps = tk.smoothstep(0.58, 0.7, tk.fbm(P, 1 / 2.4, 2, 43))
    leaf = tk.mix(leaf, tk.C('#3f6e26'), gaps * 0.55)
    leaf = tk.mix(leaf, tk.C('#b8dc6a'), tk.smoothstep(0.6, 0.95, N[:, 2]) * tk.smoothstep(0.5, 0.7, tk.fbm(P, 1 / 1.6, 2, 44)) * 0.6)
    flush = tk.smoothstep(0.62, 0.7, tk.fbm(P, 1 / 7.0, 2, 45)) * tk.smoothstep(0.4, 0.8, N[:, 2])
    leaf = tk.mix(leaf, tk.C('#b0663a'), flush * 0.75)
    chips = tk.mix(np.tile(tk.C('#e2d2a8'), (K, 1)), tk.C('#c8b080'), tk.smoothstep(0.4, 0.7, tk.fbm(P, 1 / 1.2, 2, 46)))
    chips = tk.mix(chips, tk.C('#8a7450'), tk.smoothstep(0.66, 0.74, tk.fbm(P, 1 / 0.8, 2, 47)) * 0.6)
    chips = tk.mix(chips, tk.flat_look(tk.C('#5a4a2c'), N, 0.8), tk.smoothstep(1.0, -5.0, P[:, 2] + 2 * n1))   # lower slope: dark soil
    logside = tk.mix(np.tile(tk.C('#7e786c'), (K, 1)), tk.C('#5a554a'), fur)
    logend = tk.mix(np.tile(tk.C('#ecdcb4'), (K, 1)), tk.C('#c8aa78'), 0.5 + 0.5 * np.sin(np.hypot(P[:, 0] - PILE[0], P[:, 1] - PILE[1]) * 5.0))
    col = bark
    for k, c in ((CROWN, leaf), (CHIPS, chips), (LOG, logside), (LOGEND, logend)):
        col = tk.mix(col, c, ca.is_kind(C, k, 0.05))
    ao = PROBE.ao(P, N, radius=26, dirs=8, steps=6, strength=0.85)
    w = np.where(np.abs(kind - CROWN) < 0.05, 0.32, np.where((np.abs(kind - CHIPS) < 0.05) & (P[:, 2] < 0), 0.15, 0.5))
    col = col * ((1 - w) + w * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 256, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    m.c = None
    parts = [nifkit.Part('camphor', m, NAME + '.dds', kind='opaque')]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')},
                           terrain=['lush', 'muddy', 'grassland'], refs=())


if __name__ == '__main__':
    build()
    print('END-OF-JOB')
