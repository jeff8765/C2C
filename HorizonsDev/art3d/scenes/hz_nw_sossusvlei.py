# -*- coding: utf-8 -*-
"""Sossusvlei: towering red star dunes with knife-edge crests around a white clay pan with dead black trees.

One opaque part, one 512 DXT1 texture.
* Dunes: not a heightfield (a grid saws a diagonal crest into a zigzag) but "roofs" built along curved crest lines -
  every arm of a star dune is a crest polyline with a concave flank hanging from each side down to z = -3 and hipped
  ends; three or four arms meet at each peak and simply interpenetrate (opaque + depth write: the union draws clean).
  That gives razor-sharp crests for few triangles. Each flank carries a tag: the side facing away from the game's sun
  (ESE) is baked deep red-brown, the sunward side bright apricot - the famous half-light / half-shadow look, made
  stronger than the game's lighting alone would make it.
* Pan: an oval, slightly domed sheet 2 units above ground whose rim sinks below the terrain; bone-white cracked clay
  with baked shadows of the trees.
* Trees: six dead camel-thorn trees, black, exaggerated to 13-16 units (they would be 1-2 px at true size).
Everything that would be "just ground" (between the dunes) is left out, so the desert / dunes terrain shows.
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
import _m3_common as m3  # noqa: E402

NAME = 'hz_nw_sossusvlei'
SUN2 = np.array([0.567, -0.434]) / np.hypot(0.567, -0.434)
EDGE = 86.0
PAN_C, PAN_R = np.array([-2.0, -32.0]), (36.0, 23.0)

# star dunes: peak, height, arms (each a list of control points after the peak)
DUNES = [
    ((-4.0, 36.0), 56.0, [[(20, 26), (46, 6)], [(-28, 26), (-58, 6)], [(10, 58), (22, 80)], [(-24, 56), (-50, 76)]]),
    ((52.0, -26.0), 34.0, [[(60, -52), (70, -78)], [(66, -2), (78, 28)], [(34, -40), (22, -62)]]),
    ((-56.0, -30.0), 30.0, [[(-50, -58), (-38, -80)], [(-72, -8), (-80, 22)], [(-38, -16), (-32, 4)]]),
]


def edge_room(x, y):
    return EDGE - np.maximum(np.abs(x), np.abs(y))


def arm(peak, ctrl, h, n=18, rows=4, slope_top=1.15, p=1.55, seed=0):
    """One dune arm: a roof along the crest from the peak to the tip, flanks to z = -3, hipped at both ends.
    Vertex colours = tags (kind 0 = dune, lit side 0/1, relative height 0..1, 1)."""
    rng = np.random.default_rng(seed)
    pts = np.vstack([peak, ctrl])
    path = mk.spline(pts, n=200)
    seglen = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seglen)]
    s /= s[-1]
    t = np.linspace(0, 1, n)
    Q = np.stack([np.interp(t, s, path[:, 0]), np.interp(t, s, path[:, 1])], 1)
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    chord = (Q[-1] - Q[0]) / np.linalg.norm(Q[-1] - Q[0])
    T = 0.45 * T + 0.55 * chord                               # flanks fan gently: no folds on the inside of a bend
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nl = np.stack([-T[:, 1], T[:, 0]], 1)                     # left of the walking direction
    c = h * (1 - t) ** 0.8 * (1 + 0.09 * np.sin(t * 8 + seed)) + 1.0
    c = np.minimum(c, 1.1 * edge_room(Q[:, 0], Q[:, 1]))     # never spill over the plot edge
    c = np.maximum(c, 0.5)
    lit_left = float(np.mean(Nl @ SUN2) > 0)
    verts, cols, faces = [], [], []
    for side, sgn in ((0, 1.0), (1, -1.0)):
        lit = lit_left if side == 0 else 1 - lit_left
        base = len(verts)
        for i in range(n):
            D = p * (c[i] + 3.0) / slope_top * (1.0 if lit else 0.8)     # the shadow side is the steep slip face
            for k in range(rows + 1):
                u = k / rows
                d = D * u
                z = -3.0 + (c[i] + 3.0) * (1 - u) ** p
                xy = Q[i] + sgn * Nl[i] * d
                verts.append((xy[0], xy[1], z))
                cols.append((0.0, lit, max(z, 0) / max(c.max(), 1), 1.0))
        for i in range(n - 1):
            for k in range(rows):
                a = base + i * (rows + 1) + k
                b = a + rows + 1
                if sgn > 0:
                    faces += [(a, a + 1, b + 1), (a, b + 1, b)]
                else:
                    faces += [(a, b + 1, a + 1), (a, b, b + 1)]
    # hipped ends: a point beyond each end on the ground, joined to the end cross-sections of both sides
    for i, dirn in ((0, -1.0), (n - 1, 1.0)):
        apex = Q[i] + dirn * T[i] * (p * (c[i] + 3.0) / slope_top * 0.9)
        ai = len(verts)
        verts.append((apex[0], apex[1], -3.0))
        cols.append((0.0, 0.5, 0.0, 1.0))
        L = [i * (rows + 1) + k for k in range(rows + 1)]
        R = [n * (rows + 1) + i * (rows + 1) + k for k in range(rows + 1)]
        ring = L[::-1] + R[1:]                                  # left foot .. crest .. right foot
        for k in range(len(ring) - 1):
            fa = (ring[k], ring[k + 1], ai) if dirn > 0 else (ring[k + 1], ring[k], ai)
            faces.append(fa)
    m = mk.Mesh(np.array(verts), np.array(faces), c=np.array(cols))
    # make sure every face winds outward (up)
    fn = m.face_normals()
    flip = fn[:, 2] < 0
    m.f[flip] = m.f[flip][:, ::-1]
    return m


def pan_mesh(seg=40, rings=7):
    v = [np.array([0.0, 0.0, 2.2])]
    for k in range(1, rings + 1):
        r = k / rings * 1.18
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        wob = 1 + 0.07 * np.sin(3 * a + 1) + 0.04 * np.sin(5 * a)
        z = np.interp(r, [0, 0.82, 1.0, 1.18], [2.2, 2.0, 0.6, -3.0])
        v.append(np.stack([PAN_C[0] + PAN_R[0] * r * wob * np.cos(a), PAN_C[1] + PAN_R[1] * r * wob * np.sin(a), np.full(seg, z)], 1))
    v = np.vstack(v)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(v, f).smooth_normals()
    return m.colors((0.5, 0, 0, 1))


TREES = [(-20, -26, 16.0), (-6, -38, 14.0), (10, -26, 17.0), (-26, -42, 13.0), (16, -42, 14.5), (-2, -20, 13.0)]


def trees_mesh():
    out = []
    for i, (x, y, h) in enumerate(TREES):
        t = m3.dead_tree(40 + i, h=h, r=1.25, branches=4)
        t.translate(x, y, 1.8)
        out.append(t.colors((1, 0, 0, 1)))
    return mk.merge(out)


def build_mesh():
    parts = []
    for di, (peak, h, arms) in enumerate(DUNES):
        for ai, ctrl in enumerate(arms):
            hh = h * (1.0 if ai < 3 else 0.75)
            parts.append(arm(np.array(peak), np.array(ctrl, float), hh, seed=10 * di + ai))
    dunes = mk.merge(parts).crease_normals(38)
    m = mk.merge([dunes, pan_mesh(), trees_mesh()])
    m.v[:, 0] = np.clip(m.v[:, 0], -EDGE - 2, EDGE + 2)
    m.v[:, 1] = np.clip(m.v[:, 1], -EDGE - 2, EDGE + 2)
    return m


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind, lit, rel = C[:, 0], C[:, 1], C[:, 2]
    K = len(P)
    # ---- dune sand
    lit_c = tk.mix(np.tile(tk.C('#ea6d32'), (K, 1)), tk.C('#f08a48'), tk.fbm(P, 1 / 18.0, 3, 5))
    sh_c = tk.mix(np.tile(tk.C('#a2361f'), (K, 1)), tk.C('#8a2c18'), tk.fbm(P, 1 / 14.0, 3, 6))
    sand = tk.mix(sh_c, lit_c, tk.smoothstep(0.35, 0.65, lit))
    # wind ripples on the sunward faces, fine streaks of shade
    rip = 0.5 + 0.5 * np.sin(P[:, 0] * 1.3 + P[:, 1] * 0.7 + 3 * tk.fbm(P, 1 / 10.0, 2, 9))
    sand = sand * (1 - 0.07 * rip * lit)[:, None]
    # the crest itself: a thin bright line on the lit side
    sand = tk.mix(sand, tk.C('#f3b070'), tk.smoothstep(0.86, 0.97, rel) * lit * 0.5)
    # feet: paler, browner sand that melts into the desert terrain
    foot = tk.smoothstep(0.12, 0.0, rel)
    sand = tk.mix(sand, tk.C('#c9955f'), foot * 0.75)
    # ---- clay pan: bone white, crack network, sandy rim, tree shadows
    pr = np.hypot((P[:, 0] - PAN_C[0]) / PAN_R[0], (P[:, 1] - PAN_C[1]) / PAN_R[1])
    clay = np.tile(tk.C('#ece7d8'), (K, 1)) * (0.94 + 0.06 * tk.fbm(P, 1 / 6.0, 3, 21))[:, None]
    crack = tk.smoothstep(0.86, 0.95, tk.ridged(P * np.array([1, 1, 0]), 1 / 3.5, 2, 23))
    clay = tk.mix(clay, tk.C('#b6ad98'), crack * 0.7)
    clay = tk.mix(clay, tk.C('#c9955f'), tk.smoothstep(0.85, 1.05, pr))
    shade = np.zeros(K)
    away = -SUN2
    for x, y, h in TREES:
        q = P[:, :2] - [x, y]
        along = q @ away
        across = np.abs(q @ np.array([-away[1], away[0]]))
        w = 1.1 + 2.2 * tk.smoothstep(h * 0.35, h * 0.9, along)    # trunk shadow, then the branches fan out
        shade = np.maximum(shade, (along > -0.5) * (along < h * 1.15) * tk.smoothstep(w, w * 0.5, across))
    clay = clay * (1 - 0.45 * shade)[:, None]
    # ---- dead trees
    wood = np.tile(tk.C('#2a1d16'), (K, 1)) * (0.85 + 0.3 * tk.fbm(P, 1 / 1.5, 2, 31))[:, None]
    col = sand
    col = tk.mix(col, clay, tk.smoothstep(0.3, 0.45, kind) * tk.smoothstep(0.7, 0.55, kind))
    col = tk.mix(col, wood, tk.smoothstep(0.75, 0.9, kind))
    ao = PROBE.ao(P, N, radius=30, dirs=10, steps=8, strength=0.7)
    col = col * (0.6 + 0.4 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('dunes', m, NAME + '.dds', kind='opaque')]
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=['dunes', 'desert'], refs=['everest', 'uluru'])
    return d


if __name__ == '__main__':
    build()
