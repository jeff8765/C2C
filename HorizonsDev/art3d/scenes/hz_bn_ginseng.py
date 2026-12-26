# -*- coding: utf-8 -*-
"""Ginseng (map resource, round 7 batch TR): a low clump of ginseng plants on a patch of leaf litter.

Seven plants, each a single thin stem carrying a whorl of three or four palmate leaves (five leaflets, the middle
three large) and, on a short stalk from the centre of the whorl, a bunch of bright red berries - exaggerated to
about twice life size against the plants so that the red reads at game zoom. Two small clumps of fern fronds behind
(north of) the plants, a soft blended patch of dark leaf mould under them.

Ground (brief + RULE): no plate. Stems and fern stipes run straight down to z -22; the litter is a blended decal at
z 3 with a ragged alpha edge, smaller than the clump.
Parts: 'stems' (opaque: stems, stalks, berries), 'leaves' (opaque, double-sided single-surface blades and fronds),
both on one 256 DXT1 atlas; 'litter' (blend) on its own 128 DXT5 texture.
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

NAME = 'hz_bn_ginseng'
SINK = -22.0
STEM, BERRY, LEAF, FERN, STIPE = 0.10, 0.30, 0.50, 0.70, 0.15
# x, y, whorl height, size, leaves, first heading
PLANTS = [(0, 2, 19, 1.15, 4, 10), (-24, -10, 15, 1.0, 3, 70), (22, -12, 16, 1.0, 3, 20), (-14, 24, 17, 0.95, 3, 40),
          (20, 22, 14, 0.9, 3, 95), (-34, 14, 12, 0.8, 3, 0), (36, 6, 12, 0.8, 3, 60)]
FERNS = [(-30, 34, 4, 200.0), (34, 32, 3, 250.0)]          # x, y, fronds, heading of the first frond


def plant(x, y, h, s, nl, h0, rng, i):
    parts = []
    lean = rng.uniform(-1.5, 1.5, 2)
    top = np.array([x + lean[0], y + lean[1], h])
    stem = ca.trunk([[x, y, SINK], [x, y, 0.0], [x + lean[0] * 0.5, y + lean[1] * 0.5, h * 0.6], top],
                    [0.75 * s, 0.7 * s, 0.6 * s, 0.5 * s], seg=4)
    parts.append(ca.set_kind(stem, STEM))
    for k in range(nl):
        hd = h0 + 360.0 * k / nl + rng.uniform(-12, 12)
        a = math.radians(hd)
        pl = 5.5 * s
        end = top + np.array([pl * math.cos(a), pl * math.sin(a), 1.2 * s])
        pet = ca.trunk([top, (top + end) / 2 + [0, 0, 0.6], end], [0.4 * s, 0.35 * s, 0.3 * s], seg=3)
        parts.append(ca.set_kind(pet, STEM))
        leaf = ca.palmate(5, L=11.0 * s, W=5.0 * s, spread=150, seg=3, droop=0.22)
        ca.turn(leaf, heading=hd, pitch=8, at=end)
        parts.append(ca.set_kind(leaf, LEAF))
    # berry bunch on a stalk from the whorl
    st_top = top + [rng.uniform(-1, 1), rng.uniform(-1, 1), 7.5 * s]
    parts.append(ca.set_kind(ca.trunk([top, st_top], [0.4 * s, 0.32 * s], seg=3), STEM))
    b = ca.lumpy(4.2 * s, 4.0 * s, 3.4 * s, 0.9 * s, seed=40 + i, seg=8, rings=5, scale=1 / 2.2)
    b.translate(*(st_top + [0, 0, 2.6 * s]))
    parts.append(ca.tag(b, BERRY))
    return parts


def fern_clump(x, y, n, h0, rng, i):
    parts = []
    st = ca.trunk([[x, y, SINK], [x, y, 0.5], [x, y, 2.5]], [1.6, 1.4, 1.0], seg=5)
    parts.append(ca.set_kind(st, STIPE))
    for k in range(n):
        hd = h0 + (k - (n - 1) / 2) * 38 + rng.uniform(-8, 8)
        fr = ca.frond(L=rng.uniform(30, 36), H=rng.uniform(12, 16), pairs=9, pinna=8.0, seed=10 * i + k)
        ca.turn(fr, heading=hd, pitch=0, at=(x, y, 2.0))
        parts.append(ca.set_kind(fr, FERN))
    return parts


def build_mesh():
    rng = np.random.default_rng(3)
    parts = []
    for i, p in enumerate(PLANTS):
        x, y, h, sz, nl, h0 = p
        parts += plant(x * 1.2, y * 1.2, h * 1.1, sz * 1.12, nl, h0, rng=rng, i=i)
    for i, f in enumerate(FERNS):
        parts += fern_clump(f[0] * 1.2, f[1] * 1.15, f[2], f[3], rng=rng, i=i)
    grounded = [('stem %d' % i, p) for i, p in enumerate(parts) if abs(p.c[0, 0] - STEM) < 0.01 and p.v[:, 2].min() < -5]
    grounded += [('fern stipe', p) for p in parts if abs(p.c[0, 0] - STIPE) < 0.01]
    ca.assert_sunk(grounded, -20.0, NAME)
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    K = len(P)
    kind, t, lat = C[:, 0], C[:, 1], C[:, 2]
    n1 = tk.fbm(P, 1 / 6.0, 3, 5)
    # leaflets: bright cool green, pale midrib, darker rim, a little yellow towards the tips
    leaf = tk.mix(np.tile(tk.C('#2f8f34'), (K, 1)), tk.C('#46a83c'), n1)
    leaf = tk.mix(leaf, tk.C('#9fd27a'), tk.smoothstep(0.16, 0.04, lat) * tk.smoothstep(0.02, 0.15, t) * 0.75)
    leaf = tk.mix(leaf, tk.C('#1f5f22'), tk.smoothstep(0.7, 1.0, lat) * 0.6)
    leaf = tk.mix(leaf, tk.C('#7fae36'), tk.smoothstep(0.75, 1.0, t) * 0.35)
    # berries: glossy scarlet with dark crevices between the drupes and pale highlights on top
    bump = tk.fbm(P, 1 / 1.3, 2, 9)
    berry = tk.mix(np.tile(tk.C('#e01e16'), (K, 1)), tk.C('#8a0c0c'), tk.smoothstep(0.42, 0.28, bump))
    berry = tk.mix(berry, tk.C('#ff7a5a'), tk.smoothstep(0.66, 0.78, bump) * tk.smoothstep(0.3, 0.8, N[:, 2]) * 0.8)
    # stems: green, purplish towards the ground
    stem = tk.mix(np.tile(tk.C('#6f8a34'), (K, 1)), tk.C('#6a3b38'), tk.smoothstep(10, 0, P[:, 2]))
    # ferns: lighter yellow-green, darker rachis
    fern = tk.mix(np.tile(tk.C('#6c9a2e'), (K, 1)), tk.C('#8fb84a'), n1 * tk.smoothstep(0.05, 0.6, lat))
    fern = tk.mix(fern, tk.C('#4a5e22'), tk.smoothstep(0.12, 0.0, lat) * 0.8)
    stipe = np.tile(tk.C('#4a3a22'), (K, 1))
    col = stem
    for k, c in ((BERRY, berry), (LEAF, leaf), (FERN, fern), (STIPE, stipe)):
        col = tk.mix(col, c, ca.is_kind(C, k, 0.05))
    ao = PROBE.ao(P, N, radius=14, dirs=8, steps=6, strength=0.8)
    lift = np.where(np.abs(kind - BERRY) < 0.05, 0.75, 0.55)      # keep the berries' red out of the shade
    col = col * (lift + (1 - lift) * ao)[:, None]
    return np.clip(col, 0, 1)


def litter_shader(S):
    P = S['P']
    K = len(P)
    n = tk.fbm(P, 1 / 4.0, 3, 61)
    col = tk.mix(np.tile(tk.C('#3a2716'), (K, 1)), tk.C('#5c3c20'), n)
    flecks = tk.smoothstep(0.62, 0.7, tk.fbm(P, 1 / 2.2, 2, 62))
    col = tk.mix(col, tk.C('#9a6630'), flecks * 0.7)
    moss = tk.smoothstep(0.6, 0.7, tk.fbm(P, 1 / 9.0, 3, 63))
    col = tk.mix(col, tk.C('#3e5a22'), moss * 0.6)
    a = ca.decal_alpha(P, LITTER_R, seed=64) * 0.92
    return np.concatenate([np.clip(col, 0, 1), a[:, None]], 1)


LITTER_R = 46.0


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 256, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    solid = ca.split(m, [STEM, BERRY, STIPE])
    leaves = ca.split(m, [LEAF, FERN])
    solid.c = None
    leaves.c = None
    lit = ca.decal_disc(LITTER_R, z=3.0, seg=20)
    limg = tk.bake(lit, 128, litter_shader, ss=2)
    parts = [nifkit.Part('stems', solid, NAME + '.dds', kind='opaque'),
             nifkit.Part('leaves', leaves, NAME + '.dds', kind='opaque', double_sided=True),
             nifkit.Part('litter', lit, NAME + '_litter.dds', kind='blend')]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_litter.dds': (limg, 'dxt5')},
                           terrain=['grassland', 'taiga', 'plains', 'lush'], refs=())


if __name__ == '__main__':
    build()
    print('END-OF-JOB')
