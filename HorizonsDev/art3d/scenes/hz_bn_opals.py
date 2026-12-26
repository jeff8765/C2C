# -*- coding: utf-8 -*-
"""Opals (map resource BONUS_HZ_OPALS; brief: staging/TR/art_TR.tsv row hz_bn_opals).

A low heap of pale cream and orange-red spoil (the Coober Pedy look) thrown up behind a small square shaft opening:
a dark square hole in a timber collar with a short wooden windlass over it (two posts, a roller, a crank, the rope
going down), and pieces of rock flashing green, blue, orange and red lying on the heap. Silhouette: a pale lumpy cone
with a dark wooden frame in front (the other stones of this set: a tall split grey block with a blue face, a round
brown hump with green bubbles, a granite tor with silver plates).
May stand on hills: every flank slopes out under the ground to z = -34. Two parts sharing one 256 texture (DXT1):
'opals' (opaque) and 'opal_fire' (the opal pieces, opaque with a little emissive so the colours flash).
"""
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
import _r7_mod_c_common as cc  # noqa: E402

NAME = 'hz_bn_opals'
TERRAINS = ['desert', 'scrub', 'badland', 'dunes', 'barren']
S = cc.SINK
T_SPOIL, T_PAD, T_WOOD, T_ROPE, T_OPAL = 0.1, 0.2, 0.3, 0.4, 0.5
HOLE = (-2.0, -16.0, 6.0)         # centre of the shaft opening, half-size


def build_mesh():
    # main heap behind the shaft and two lower lobes round it
    # v2: straight-sided conical spoil heaps (v1's curved profiles read as white puffballs)
    def cone(w, h, top, cx, cy, seed, n=16):
        k = (0.5 * min(w, h) - 7.0) / top                 # offset falls linearly: a cone with a small blunt top
        prof = [(S, 0.6 * k * -S, 0)] + [(z, -k * z, 1.8 if z < top - 1 else 0.8) for z in np.linspace(0, top, 6)]
        return cc.body(w, h, prof, cx=cx, cy=cy, n=n, power=2.0, noise=0.14, freq=3.5, seed=seed, top='dome',
                       top_h=1.0, top_r=0.4, rfreq=1 / 6.0)
    heap = mk.merge([cone(72, 60, 26.0, 6, 16, 61), cone(46, 40, 15.0, -26, 2, 62, 14), cone(36, 32, 10.0, 30, -8, 63, 12)])
    heap = cc.tag(heap.crease_normals(55.0), T_SPOIL)
    # the trodden pad round the shaft: low, ragged, slopes away under the ground
    pad = cc.body(56, 40, [(S, 14, 0), (-8, 6, 1.0), (0, 1.5, 1.5), (3.0, -6, 1.5)], cx=0, cy=-14, n=14, power=1.8,
                  noise=0.22, freq=4.0, seed=64, top='dome', top_h=0.6, top_r=0.6)
    pad = cc.tag(pad.crease_normals(60.0), T_PAD)
    probe = tk.HeightProbe(mk.merge([heap, pad]), res=160)
    hx, hy, hs = HOLE
    zc = cc.on(probe, hx, hy)
    wood = []
    # timber collar: four logs round the hole
    for (p0, p1) in [((-hs - 1, -hs - 1), (hs + 1, -hs - 1)), ((hs + 1, -hs - 1), (hs + 1, hs + 1)),
                     ((hs + 1, hs + 1), (-hs - 1, hs + 1)), ((-hs - 1, hs + 1), (-hs - 1, -hs - 1))]:
        a = np.array([hx + p0[0], hy + p0[1], zc + 0.6])
        b = np.array([hx + p1[0], hy + p1[1], zc + 0.6])
        d = (b - a) / np.linalg.norm(b - a)
        wood.append(cc.limb(a - d * 1.8, b + d * 1.8, 1.3, 1.3, seg=5))
    # windlass: two posts east and west of the hole, roller, crank
    top_z = zc + 17.0
    for sx in (-1, 1):
        x = hx + sx * (hs + 3.5)
        wood.append(cc.limb((x, hy, zc - 8.0), (x, hy, top_z + 1.5), 1.4, 1.2, seg=5))
        wood.append(cc.limb((x, hy - 1.8, zc - 3.0), (x, hy + 0.2, top_z - 4), 0.7, 0.6, seg=4))   # brace
    wood.append(cc.limb((hx - hs - 5.5, hy, top_z), (hx + hs + 5.5, hy, top_z), 1.6, 1.6, seg=6))  # roller
    wood.append(cc.limb((hx + hs + 5.5, hy, top_z), (hx + hs + 7.5, hy - 3.5, top_z + 0.5), 0.6, 0.6, seg=4))
    wood.append(cc.limb((hx + hs + 7.5, hy - 3.5, top_z + 0.5), (hx + hs + 10.0, hy - 3.5, top_z + 0.5), 0.6, 0.6, seg=4))
    wood = cc.tag(mk.merge(wood), T_WOOD)
    rope = cc.tag(cc.limb((hx + 1.0, hy - 1.2, top_z - 0.5), (hx + 1.0, hy - 1.0, zc - 6.0), 0.4, 0.4, seg=4), T_ROPE)
    # opal pieces on the heap and the pad
    rng = np.random.default_rng(9)
    opals = []
    for i, (x, y, r) in enumerate([(-12, 4, 5.5), (16, 2, 5.0), (6, 10, 4.6), (22, -20, 4.4), (-24, -16, 4.6),
                                   (-26, 6, 4.2), (32, -4, 3.8), (12, -32, 3.8), (-12, -34, 3.4)]):
        # welded for the atlas (flat-shaded triangles each became a 2-texel chart: DXT1 PSNR 29 dB); the facets are
        # made flat again after the unwrap
        c = mk.weld(cc.chunk(r, 300 + i, squash=0.55, seg=7, rings=4, jitter=0.18), eps=1e-4).smooth_normals()
        cc.orient(c, cc.surface_normal(probe, x, y) + [0, -0.5, 0])
        opals.append(c.translate(x, y, cc.on(probe, x, y, 0.12 * r)))
    opals = cc.tag(mk.merge(opals), T_OPAL)
    return mk.merge([heap, pad, wood, rope]), opals


def shader(Sm):
    P, N, C = Sm['P'], Sm['N'], Sm['C']
    K = len(P)
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.9)
    n1 = tk.fbm(P, 1 / 8.0, 3, 1)
    # cream spoil with orange-red streaks and patches, pale clods
    # v2: coarser grain (per-texel noise fails the DXT1 PSNR check at 30 dB)
    sp = tk.mix(np.tile(tk.C('#d6c29c'), (K, 1)), tk.C('#e8dab8'), tk.noise3(P, 1 / 4.0, 3))
    red = tk.smoothstep(0.55, 0.72, tk.fbm(P * [1, 1, 2.5], 1 / 7.0, 3, 6))
    sp = tk.mix(sp, tk.C('#c8683e'), red * 0.85)
    sp = tk.mix(sp, tk.C('#a8957a'), cc.speck(P, 1 / 3.0, 0.8, 11) * 0.5)
    col = sp.copy()
    pad = cc.is_tag(C, T_PAD)
    pd = tk.mix(np.tile(tk.C('#c9a37a'), (K, 1)), tk.C('#d8bf98'), n1)
    pd = tk.mix(pd, tk.C('#b0603a'), tk.smoothstep(0.6, 0.75, tk.fbm(P, 1 / 5.0, 2, 8)) * 0.6)
    hx, hy, hs = HOLE
    hole = tk.smoothstep(hs + 0.4, hs - 0.6, np.maximum(np.abs(P[:, 0] - hx), np.abs(P[:, 1] - hy)))
    pd = tk.mix(pd, tk.C('#120d0a'), hole)
    col[pad] = pd[pad]
    w = cc.is_tag(C, T_WOOD)
    wd = tk.mix(np.tile(tk.C('#7b6450'), (K, 1)), tk.C('#9a8670'), tk.fbm(P * [1, 1, 3], 1 / 3.0, 2, 7))
    wd = tk.mix(wd, tk.C('#4a3a2c'), tk.smoothstep(0.6, 0.75, tk.fbm(P, 1 / 1.5, 2, 17)) * 0.6)
    col[w] = wd[w]
    col[cc.is_tag(C, T_ROPE)] = tk.C('#b7a27c')
    # opal: milky body with play-of-colour patches
    o = cc.is_tag(C, T_OPAL)
    if o.any():
        Po = P[o]
        # v2: uniform patch hues, weighted to green and blue (v1 came out orange-red, lost on the desert)
        f = (tk.noise3(Po, 1 / 2.2, 21) * 9.7 + tk.noise3(Po, 1 / 14.0, 24) * 7.0) % 1.0   # v3: + a coarse term: stones differ             # patches of 2-3 texels (finer fails DXT1)
        k = np.floor(f * 7).astype(int) % 7
        pal = np.array([tk.C('#18d060'), tk.C('#2a70ff'), tk.C('#30e8d8'), tk.C('#20b0ff'), tk.C('#8cf040'),
                        tk.C('#ff8a1c'), tk.C('#ee2a5a')])
        oc = pal[k]
        oc = tk.mix(oc, tk.C('#f4f0ff'), tk.smoothstep(0.75, 0.95, tk.noise3(Po, 1 / 2.0, 23)) * 0.5)
        col[o] = oc
    lo = np.where(o, 0.85, 0.55)
    return np.clip(col * (lo + (1 - lo) * ao)[:, None], 0, 1)


def build():
    global PROBE
    m, opals = build_mesh()
    m = mk.drop_sunk(m, -33.9)
    n0 = m.nvert
    both = mk.box_unwrap(mk.merge([m, opals]), texels=256, pad_px=2)
    PROBE = tk.HeightProbe(both, res=200)
    img = tk.bake(both, 256, shader, ss=2)
    # split the atlas mesh back into the two parts by tag
    ft = both.c[both.f[:, 0], 0]
    parts_m = []
    for sel in (~cc.is_tag(both.c[both.f[:, 0]], T_OPAL), cc.is_tag(both.c[both.f[:, 0]], T_OPAL)):
        f = both.f[sel]
        used = np.unique(f)
        remap = -np.ones(both.nvert, np.int64)
        remap[used] = np.arange(len(used))
        parts_m.append(mk.Mesh(both.v[used], remap[f], both.uv[used], both.n[used]))
    parts_m[1] = parts_m[1].flat_normals()
    print(mk.budget(parts_m), '| charts %d, %.2f texels per unit' % (both.charts, both.texel_density))
    parts = [nifkit.Part('opals', parts_m[0], NAME + '.dds', kind='opaque'),
             nifkit.Part('opal_fire', parts_m[1], NAME + '.dds', kind='opaque', emissive=(0.3, 0.3, 0.3))]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=())
    if '--nocheck' not in sys.argv:
        cc.checks(NAME, 'desert', ['dunes', 'barren'])


if __name__ == '__main__':
    build()
