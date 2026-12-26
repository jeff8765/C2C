# -*- coding: utf-8 -*-
"""Malachite (map resource BONUS_HZ_MALACHITE; brief: staging/TR/art_TR.tsv row hz_bn_malachite).

A broad, rounded, weathered brown rock hump whose broken south face (toward the camera) and shoulders carry
clusters of rounded bulges of vivid green malachite with concentric light and dark bands (botryoidal "kidney"
growths), the planed face banded too; a few green lumps lie at its foot and a small cone of grey spoil stands to the
east. Silhouette: a low round hump crusted with green bubbles (the other stones of this set: a tall split grey block
with a blue face, a pale spoil cone with a windlass, a granite tor with silver plates).
Hill resource: every flank slopes out under the ground to z = -34. One opaque part, one 256 texture (DXT1).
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

NAME = 'hz_bn_malachite'
TERRAINS = ['desert', 'scrub', 'plains', 'grassland', 'taiga', 'rocky']
S = cc.SINK
T_ROCK, T_FACE, T_APRON, T_BUB, T_SPOIL = 0.1, 0.2, 0.3, 0.4, 0.5
Y0, LEAN = -15.0, 0.55                        # the broken face: y = Y0 + LEAN * z
BUBS = []                                     # (centre, pole direction, radius) per bubble
FACE_C = np.array([[-14.0, -12.0, 8.0], [10.0, -9.0, 14.0], [-2.0, -6.0, 22.0]])   # band centres on the face


def bubble(c, nrm, r, idx, seed):
    nrm = np.asarray(nrm, np.float64) / np.linalg.norm(nrm)
    # v2: an open dome whose rim lies inside the rock (v1's full spheres cost 2,600 triangles in all)
    rng = np.random.default_rng(seed)
    m = mk.ellipsoid(r, r * rng.uniform(0.85, 1.0), r * 0.85, seg=9, rings=4, z0=-0.3 * r, upper_only=True)
    m.rotate_z(rng.uniform(0, 360))
    # turn the bubble's z axis onto the surface normal
    z = np.array([0, 0, 1.0])
    v = np.cross(z, nrm)
    s, co = np.linalg.norm(v), float(z @ nrm)
    if s > 1e-9:
        vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        m._rot(np.eye(3) + vx + vx @ vx * ((1 - co) / s ** 2))
    m.translate(*c)
    BUBS.append((np.asarray(c, np.float64), nrm, r))
    return cc.tag(m, T_BUB, (idx + 1) / 256.0)


def build_mesh():
    hump = cc.body(86, 64, [(S, 18, 0), (-10, 9, 1.5), (-1, 4, 2.5), (8, 0.5, 3.0), (17, -4.5, 3.0), (24, -11, 2.5)],
                   cy=4, n=18, power=2.0, noise=0.12, seed=31, top='dome', top_h=4.5, top_r=0.5, rfreq=1 / 11.0)
    hump = mk.displace(hump.smooth_normals(), 1.6, 1 / 10.0, 3, seed=4)
    hump, sel = cc.cut_face(hump, Y0, LEAN, depth_noise=0.8, seed=8)
    hump = hump.crease_normals(42.0)
    face = hump.v[:, 1] <= (Y0 + LEAN * hump.v[:, 2] + 1.0)
    hump.c = np.tile([T_ROCK, 0, 0, 1.0], (hump.nvert, 1))
    hump.c[face, 0] = T_FACE
    apron = cc.body(104, 82, [(S, 14, 0), (-10, 6, 1.5), (-1, 1, 2.5), (2.0, -9, 3.0)], cy=-4, n=20, power=1.6,
                    noise=0.28, freq=4.5, seed=41, top='dome', top_h=1.5, top_r=0.55)
    apron = cc.tag(apron.crease_normals(60.0), T_APRON)
    # v2: a straight-sided gravel cone (v1 read as a white egg)
    spoil = cc.body(30, 26, [(S, 18, 0), (0, 0, 1.0), (4, -4.5, 1.0), (8, -9, 0.8)], cx=34, cy=-24, n=12, power=2.0,
                    noise=0.12, seed=51, top='dome', top_h=1.5, top_r=0.4)
    spoil = cc.tag(spoil.crease_normals(55.0), T_SPOIL)
    probe = tk.HeightProbe(mk.merge([hump, apron]), res=160)
    # bubble clusters: on the face (normal of the leaning plane) and on the shoulders (probe normals)
    fn = np.array([0.0, -1.0, LEAN])
    bubs = []
    k = 0
    rng = np.random.default_rng(3)
    for (x, z, r) in [(-20, 6, 7.5), (-12, 9, 6.0), (-24, 14, 5.0), (-16, 17, 4.2), (6, 12, 8.0), (14, 8, 6.5),
                      (10, 19, 5.5), (19, 15, 4.5), (-3, 3, 4.8), (-4, 20, 4.0)]:
        y = Y0 + LEAN * z
        bubs.append(bubble((x, y + 0.3 * r, z), fn + rng.uniform(-0.25, 0.25, 3), 1.2 * r, k, 200 + k)); k += 1   # v3: x1.2
    for (x, y, r) in [(-22, 4, 7.0), (-6, 2, 6.5), (16, -2, 7.5), (27, 6, 5.5), (-30, -4, 5.4), (4, 12, 5.5),
                      (-14, 16, 5.0), (14, 14, 5.0), (30, -8, 4.5), (-36, 6, 4.0)]:
        z = cc.on(probe, x, y, 0.0)
        hx = cc.on(probe, x + 2, y, 0.0) - cc.on(probe, x - 2, y, 0.0)
        hy = cc.on(probe, x, y + 2, 0.0) - cc.on(probe, x, y - 2, 0.0)
        nrm = np.array([-hx / 4, -hy / 4, 1.0])
        bubs.append(bubble((x, y, z - 0.35 * r), nrm, r, k, 200 + k)); k += 1
    # green lumps at the foot (on the apron)
    for (x, y, r) in [(-8, -34, 4.4), (8, -38, 3.6), (-30, -28, 3.8), (20, -36, 3.0), (-42, -14, 3.2)]:
        z = cc.on(probe, x, y, 0.0)
        bubs.append(bubble((x, y, z - 0.3 * r), (0.2, -0.3, 1.0), r, k, 200 + k)); k += 1
    return mk.merge([hump, apron, spoil] + bubs)


def green_bands(d, scale):
    """Malachite's concentric banding as a function of distance d: vivid / dark green alternating."""
    w = 0.5 + 0.5 * np.sin(d * scale + 0.6 * np.sin(d * scale * 0.37))
    col = tk.ramp(w, [(0.0, '#0c5a30'), (0.35, '#169a52'), (0.7, '#2fcc72'), (1.0, '#7ae8aa')])
    return col


def shader(Sm):
    P, N, C = Sm['P'], Sm['N'], Sm['C']
    t = C[:, 0]
    K = len(P)
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.9)
    n1 = tk.fbm(P, 1 / 9.0, 3, 1)
    # weathered brown rock (cooler than the desert ground), rust and dark streaks
    rock = tk.mix(np.tile(tk.C('#6f5a46'), (K, 1)), tk.C('#8d7458'), tk.smoothstep(0.3, 0.7, n1))
    rock = tk.mix(rock, tk.C('#4a3a2c'), tk.smoothstep(0.58, 0.78, tk.fbm(P * [1, 1, 0.2], 1 / 4.0, 3, 9)) * 0.6)
    rock = tk.mix(rock, tk.C('#3f7a52'), tk.smoothstep(0.66, 0.8, tk.fbm(P, 1 / 3.5, 2, 21)) * 0.45)   # green stain
    col = rock.copy()
    # the planed face: banded green round three centres, brown rind at the rim and low down
    # v2: the face is found per texel (vertex tags blur across the hump's big triangles)
    face = (C[:, 0] < 0.25) & (P[:, 1] <= Y0 + LEAN * P[:, 2] + 1.8) & (N[:, 1] < -0.4)
    if face.any():
        Pf = P[face]
        d = np.min(np.linalg.norm(Pf[:, None, :] - FACE_C[None, :, :], axis=2), axis=1)
        d = d + 2.5 * tk.fbm(Pf, 1 / 6.0, 2, 5)
        g = green_bands(d, 1.25)
        keep = tk.smoothstep(1.0, 4.0, Pf[:, 2] + 3 * (tk.fbm(Pf, 1 / 6.0, 2, 3) - 0.5)) * \
            tk.smoothstep(32.0, 24.0, np.abs(Pf[:, 0] - 0) + 4 * (tk.fbm(Pf, 1 / 7.0, 2, 7) - 0.5))
        col[face] = tk.mix(rock[face], g, keep * 0.95)
    # bubbles: bands round each bubble's outer pole
    b = cc.is_tag(C, T_BUB)
    if b.any():
        idx = np.clip(np.round(C[b, 1] * 256).astype(int) - 1, 0, len(BUBS) - 1)
        cen = np.array([BUBS[i][0] for i in idx])
        pol = np.array([BUBS[i][1] for i in idx])
        rad = np.array([BUBS[i][2] for i in idx])
        pole = cen + pol * rad[:, None] * 0.55
        d = np.linalg.norm(P[b] - pole, axis=1) / rad
        col[b] = green_bands(d * 7.0, 1.0)
        col[b] = tk.mix(col[b], tk.C('#a8f0c8'), tk.smoothstep(0.25, 0.0, d) * 0.5)
    ap = cc.is_tag(C, T_APRON)
    g = tk.mix(np.tile(tk.C('#6f6352'), (K, 1)), tk.C('#857762'), tk.noise3(P, 1 / 1.8, 5))
    g = tk.mix(g, tk.C('#5e5040'), cc.speck(P, 1 / 2.2, 0.8, 15) * 0.7)
    g = tk.mix(g, tk.C('#1f9a55'), cc.speck(P, 1 / 2.0, 0.84, 77) * tk.smoothstep(40, 20, np.hypot(P[:, 0], P[:, 1] + 20)))
    col[ap] = g[ap]
    sp = cc.is_tag(C, T_SPOIL)
    s = tk.mix(np.tile(tk.C('#5c5c58'), (K, 1)), tk.C('#767570'), tk.noise3(P, 1 / 1.5, 9))
    s = tk.mix(s, tk.C('#62625e'), cc.speck(P, 1 / 1.8, 0.78, 19) * 0.8)
    col[sp] = s[sp]
    green = face | b
    lo = np.where(green, 0.75, 0.5)
    return np.clip(col * (lo + (1 - lo) * ao)[:, None], 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.drop_sunk(m, -33.9)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=200)
    img = tk.bake(m, 256, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('malachite', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=())
    if '--nocheck' not in sys.argv:
        cc.checks(NAME, 'rocky', ['desert', 'grassland', 'taiga'])


if __name__ == '__main__':
    build()
