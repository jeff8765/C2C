# -*- coding: utf-8 -*-
"""Mica (map resource BONUS_HZ_MICA; brief: staging/TR/art_TR.tsv row hz_bn_mica).

A pale pinkish-grey granite tor (a boxy rounded "woolsack" boulder with a second one resting on it) split by a broad
vein of mica: a cluster of hexagonal crystal "books" - thin silvery and bronze sheets stacked like books - jutting
from the south face and the top at many angles, the vein between them glittering; a few loose sheets lie on the
gravel at the foot. Silhouette: a rounded tor bristling with angular hexagonal plates (the other stones of this set:
a tall split grey block with a blue face, a pale spoil cone with a windlass, a round brown hump with green bubbles).
May stand on hills: every flank slopes out under the ground to z = -34. Two parts sharing one 256 texture (DXT1):
'mica' (opaque) and 'mica_books' (opaque with a little emissive so the sheets glint on the pale cold grounds).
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

NAME = 'hz_bn_mica'
TERRAINS = ['tundra', 'taiga', 'jagged', 'permafrost', 'rocky']
S = cc.SINK
T_GRANITE, T_VEIN, T_APRON, T_BOOK = 0.1, 0.2, 0.3, 0.4
Y0, LEAN = -14.0, 0.5
BOOKS = []                    # (centre, axis, bronze?) per book


def book(c, axis, r, h, idx, bronze, seed):
    rng = np.random.default_rng(seed)
    m = mk.cylinder(r, h, seg=6, z0=-h / 2, smooth=False)
    m.rotate_z(rng.uniform(0, 60))
    # a slightly splayed stack: the top sheet a little wider
    top = m.v[:, 2] > 0
    m.v[top, :2] *= 1.08
    cc.orient(m, axis)
    m.translate(*c)
    a = np.asarray(axis, np.float64)
    BOOKS.append((np.asarray(c, np.float64), a / np.linalg.norm(a), bronze))
    return cc.tag(m.crease_normals(30.0), T_BOOK, (idx + 1) / 256.0, 1.0 if bronze else 0.0)


def build_mesh():
    tor = cc.body(80, 60, [(S, 14, 0), (-10, 7, 1.0), (-1, 3, 1.2), (6, 1, 1.5), (14, -1.5, 1.5), (20, -6, 1.0),
                           (23, -13, 0.5)], cy=6, n=16, power=3.0, noise=0.08, freq=3.0, seed=71, top='dome',
                  top_h=2.5, top_r=0.5, rfreq=1 / 10.0)
    tor, _ = cc.cut_face(tor, Y0, LEAN, depth_noise=0.8, seed=2)
    tor = tor.crease_normals(45.0)
    vein = (tor.v[:, 1] <= Y0 + LEAN * tor.v[:, 2] + 1.0)
    tor.c = np.tile([T_GRANITE, 0, 0, 1.0], (tor.nvert, 1))
    tor.c[vein, 0] = T_VEIN
    cap = cc.body(42, 30, [(15, -3, 0), (19, 2, 0.5), (27, 1.5, 1.0), (33, -4, 1.0), (36, -10, 0.5)], cx=-12, cy=14,
                  n=14, power=3.0, noise=0.1, seed=72, top='dome', top_h=1.5, top_r=0.5, rot=15)
    cap = cc.tag(cap.crease_normals(45.0), T_GRANITE)
    apron = cc.body(100, 80, [(S, 14, 0), (-10, 6, 1.5), (-1, 1, 2.5), (2.0, -9, 3.0)], cy=-4, n=20, power=1.6,
                    noise=0.28, freq=4.5, seed=73, top='dome', top_h=1.5, top_r=0.55)
    apron = cc.tag(apron.crease_normals(60.0), T_APRON)
    probe = tk.HeightProbe(mk.merge([tor, cap, apron]), res=160)
    books = []
    k = 0
    fn = np.array([0.0, -1.0, LEAN])
    rng = np.random.default_rng(5)
    # books jutting from the planed south face (axes near the face normal, some tipped up to show their silver face)
    for (x, z, r, h, up, br) in [(-16, 8, 7.5, 7.0, 0.6, False), (-4, 12, 8.5, 8.0, 1.2, True), (9, 7, 7.0, 6.0, 0.3, False),
                                 (19, 13, 6.0, 5.5, 1.5, True), (-25, 15, 5.5, 5.0, 0.9, True), (3, 19, 6.5, 6.0, 2.0, False),
                                 (-10, 20, 5.0, 4.5, 1.8, False)]:
        y = Y0 + LEAN * z
        ax = fn + np.array([rng.uniform(-0.6, 0.6), 0, 0.6 * up])         # v2: thicker, more tipped: layers show
        books.append(book((x, y - 0.5, z), ax, 1.25 * r, 1.4 * h, k, br, 400 + k)); k += 1   # v3: larger
    # on the top
    for (x, y, r, h, br) in [(14, 14, 6.0, 5.0, True), (-28, 2, 5.0, 4.0, False), (24, 0, 5.0, 4.5, False)]:
        z = cc.on(probe, x, y)
        n = cc.surface_normal(probe, x, y) + rng.uniform(-0.5, 0.5, 3) * [1, 1, 0]
        books.append(book((x, y, z), n, 1.25 * r, 1.4 * h, k, br, 400 + k)); k += 1
    # loose sheets on the gravel at the foot
    for (x, y, r, br) in [(-6, -38, 4.5, False), (14, -34, 3.8, True), (-30, -26, 3.6, False), (32, -22, 3.2, False),
                          (-40, -6, 3.0, True)]:
        z = cc.on(probe, x, y)
        n = cc.surface_normal(probe, x, y) + rng.uniform(-0.6, 0.6, 3) * [1, 1, 0]
        books.append(book((x, y, z + 0.2), n, r, 1.0, k, br, 400 + k)); k += 1
    return mk.merge([tor, cap, apron]), mk.merge(books)


def shader(Sm):
    P, N, C = Sm['P'], Sm['N'], Sm['C']
    K = len(P)
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.9)
    n1 = tk.fbm(P, 1 / 9.0, 3, 1)
    # pinkish-grey granite: black biotite and white feldspar specks, grey lichen
    gr = tk.mix(np.tile(tk.C('#a8928a'), (K, 1)), tk.C('#c0aca2'), tk.smoothstep(0.3, 0.7, n1))
    gr = tk.mix(gr, tk.C('#2e2a2a'), cc.speck(P, 1 / 1.2, 0.82, 3) * 0.7)
    gr = tk.mix(gr, tk.C('#ece6e0'), cc.speck(P, 1 / 1.4, 0.84, 4) * 0.6)
    gr = tk.mix(gr, tk.C('#6a6e66'), tk.smoothstep(0.6, 0.78, tk.fbm(P, 1 / 4.0, 2, 19)) * 0.55)
    col = gr.copy()
    # the vein on the planed face: dark schist with glittering mica flakes
    v = (C[:, 0] < 0.25) & (P[:, 1] <= Y0 + LEAN * P[:, 2] + 1.8) & (N[:, 1] < -0.4)     # v2: per texel
    vn = tk.mix(np.tile(tk.C('#5a5048'), (K, 1)), tk.C('#8a7860'), tk.noise3(P, 1 / 2.0, 5))
    vn = tk.mix(vn, tk.C('#e8e4dc'), cc.speck(P, 1 / 1.1, 0.74, 6))
    vn = tk.mix(vn, tk.C('#d4a860'), cc.speck(P, 1 / 1.2, 0.8, 7))
    band = tk.smoothstep(1.0, 3.5, P[:, 2] + 3 * (tk.fbm(P, 1 / 6.0, 2, 3) - 0.5)) * \
        tk.smoothstep(32.0, 25.0, np.abs(P[:, 0] + 2) + 5 * (tk.fbm(P, 1 / 7.0, 2, 9) - 0.5))
    col[v] = tk.mix(gr[v], vn[v], band[v])
    ap = cc.is_tag(C, T_APRON)
    g = tk.mix(np.tile(tk.C('#7d7470'), (K, 1)), tk.C('#958a84'), tk.noise3(P, 1 / 1.8, 5))
    g = tk.mix(g, tk.C('#4e4846'), cc.speck(P, 1 / 2.2, 0.78, 15) * 0.7)
    g = tk.mix(g, tk.C('#e0dcd4'), cc.speck(P, 1 / 1.6, 0.86, 16) * 0.8)
    col[ap] = g[ap]
    b = cc.is_tag(C, T_BOOK)
    if b.any():
        idx = np.clip(np.round(C[b, 1] * 256).astype(int) - 1, 0, len(BOOKS) - 1)
        cen = np.array([BOOKS[i][0] for i in idx])
        ax = np.array([BOOKS[i][1] for i in idx])
        bronze = C[b, 2] > 0.5
        s = np.einsum('ij,ij->i', P[b] - cen, ax)
        facing = np.abs(np.einsum('ij,ij->i', N[b], ax))
        # v2: darker metal with a sheen gradient (v1's faces were flat white stickers, like snow on permafrost)
        sheen = tk.fbm(P[b] * [1, 1, 0.5], 1 / 4.0, 2, 31)
        silver = tk.ramp(sheen, [(0.0, '#7c8490'), (0.45, '#aab2be'), (0.7, '#d4dae4'), (1.0, '#f0f4fa')])
        brz = tk.ramp(sheen, [(0.0, '#6a4420'), (0.45, '#a0682e'), (0.7, '#c89450'), (1.0, '#ecc480')])
        base = np.where(bronze[:, None], brz, silver)
        # edges: stacked sheets = dark lines across the axis
        lines = tk.smoothstep(0.45, 0.85, 0.5 + 0.5 * np.sin(s * 2 * np.pi / 1.6))
        edge = tk.mix(base * 0.8, tk.C('#2a2622'), lines * 0.65)
        face = tk.mix(base, tk.C('#ffffff'), tk.smoothstep(0.8, 0.95, tk.noise3(P[b], 1 / 2.0, 33)) * 0.5)
        col[b] = tk.mix(edge, face, tk.smoothstep(0.6, 0.85, facing))
    lo = np.where(b, 0.8, 0.5)
    return np.clip(col * (lo + (1 - lo) * ao)[:, None], 0, 1)


def build():
    global PROBE
    m, books = build_mesh()
    m = mk.drop_sunk(m, -33.9)
    both = mk.box_unwrap(mk.merge([m, books]), texels=256, pad_px=2)
    PROBE = tk.HeightProbe(both, res=200)
    img = tk.bake(both, 256, shader, ss=2)
    parts_m = []
    for sel in (~cc.is_tag(both.c[both.f[:, 0]], T_BOOK), cc.is_tag(both.c[both.f[:, 0]], T_BOOK)):
        f = both.f[sel]
        used = np.unique(f)
        remap = -np.ones(both.nvert, np.int64)
        remap[used] = np.arange(len(used))
        parts_m.append(mk.Mesh(both.v[used], remap[f], both.uv[used], both.n[used]))
    print(mk.budget(parts_m), '| charts %d, %.2f texels per unit' % (both.charts, both.texel_density))
    parts = [nifkit.Part('mica', parts_m[0], NAME + '.dds', kind='opaque'),
             nifkit.Part('mica_books', parts_m[1], NAME + '.dds', kind='opaque', emissive=(0.12, 0.12, 0.12))]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=())
    if '--nocheck' not in sys.argv:
        cc.checks(NAME, 'tundra', ['permafrost', 'taiga'])


if __name__ == '__main__':
    build()
