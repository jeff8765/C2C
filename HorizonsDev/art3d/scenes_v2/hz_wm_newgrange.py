# -*- coding: utf-8 -*-
"""Newgrange (city wonder, lot 54 x 54): the great grass-topped mound behind its wall of white quartz studded with dark
cobbles, the kerbstones, the passage with the roof-box and the midwinter sun in it, the carved entrance stone, the circle of
standing stones. The wall runs round the front and both sides; at the back the grass comes down to the kerb."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math               # noqa: E402
import numpy as np        # noqa: E402
import meshkit as mk      # noqa: E402
import nifkit             # noqa: E402
import sculpt as sc       # noqa: E402
import statue as st       # noqa: E402
from patch import Paint   # noqa: E402

NAME = 'hz_wm_newgrange'
TOP = 13.6


def away(th):
    """Angle from the entrance (which looks to -y), -pi..pi."""
    return np.mod(th + math.pi / 2 + math.pi, 2 * math.pi) - math.pi


def outline(th):
    d = away(th)
    return 18.8 * (1 + 0.030 * np.cos(2 * th + 0.6) + 0.018 * np.cos(3 * th + 1.1)) - 2.9 * np.exp(-(d / 0.30) ** 2)


def wall_top(th):
    d = np.abs(away(th))
    return 1.5 + 6.6 * sc.sstep(2.60, 2.05, d) + 0.7 * np.exp(-(d / 0.5) ** 2) + 0.12 * np.sin(7 * th) + 0.10 * np.sin(13 * th + 1)


def height(r, th):
    """Grass top: r = 0 centre .. 1 rim."""
    zw = wall_top(th)
    return zw + (TOP - zw) * (1 - np.clip(r, 0, 1) ** 2.3) + 0.25 * np.sin(3 * th + 5 * r) * r * (1 - r)


def grass_tile(n=256, seed=3):
    """Meadow from above, repeats without a seam; mean colour a fresh Irish green."""
    import cv2
    import scipy.ndimage as ndi
    rng = np.random.default_rng(seed)

    def per(s):
        a = ndi.gaussian_filter(rng.normal(size=(n, n)), s, mode='wrap')
        return (a / a.std())[..., None]
    img = (np.array([0.47, 0.60, 0.22]) * (1 + 0.10 * per(n / 14.0)) + np.array([0.10, 0.05, -0.02]) * 0.35 * per(n / 24.0)).astype(np.float32)
    for k in range(5200):
        x, y, a, L = rng.random() * n, rng.random() * n, rng.normal(1.2, 0.5), 3.0 + 4.0 * rng.random()
        t = rng.random()
        c = np.array([0.30, 0.42, 0.13]) * (1 - t) + np.array([0.66, 0.76, 0.34]) * t
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                p, q = (int((x + ox) * 8), int((y + oy) * 8)), (int((x + ox + L * math.cos(a)) * 8), int((y + oy - L * math.sin(a)) * 8))
                if max(p[0], q[0]) > -80 and min(p[0], q[0]) < 8 * n + 80 and max(p[1], q[1]) > -80 and min(p[1], q[1]) < 8 * n + 80:
                    cv2.line(img, p, q, [float(v) for v in c], 1, cv2.LINE_AA, 3)
    for k in range(120):                                                                        # daisies and buttercups
        x, y = int(rng.integers(2, n - 2)), int(rng.integers(2, n - 2))
        cv2.circle(img, (x, y), 1, (0.97, 0.96, 0.86) if rng.random() < 0.6 else (0.95, 0.82, 0.22), -1)
    return np.clip(img, 0, 1)


def quartz(P, h=96, w=512):
    """White quartz blocks, shaded joints, scattered dark round cobbles; v 0 = top."""
    y, x = np.mgrid[0:h, 0:w].astype(float)
    f1, f2, idd = sc.cells(x / 9.0, y / 7.0, 1.0, 71, 0.9)
    f1b, f2b, idb = sc.cells(np.mod(x, w) / 9.0 - w / 9.0, y / 7.0, 1.0, 71, 0.9)
    m = sc.sstep(w - 30.0, w - 2.0, x)
    f1, f2, idd = f1 * (1 - m) + f1b * m, f2 * (1 - m) + f2b * m, idd * (1 - m) + idb * m
    img = np.array([0.985, 0.975, 0.945]) * (0.92 + 0.10 * idd)[..., None]
    img = img * (0.80 + 0.20 * sc.sstep(0.02, 0.16, f2 - f1))[..., None]
    rng = np.random.default_rng(9)
    pts = []
    for _ in range(900):                                                                        # as many as find room
        p = (rng.random() * w, 10 + rng.random() * (h - 20))
        if len(pts) < 30 and all(min(abs(p[0] - q[0]), w - abs(p[0] - q[0])) ** 2 + (p[1] - q[1]) ** 2 > 26 ** 2 for q in pts):
            pts.append(p)
    for cx, cy in pts:
        dx = np.mod(x - cx + w / 2, w) - w / 2
        d = np.hypot(dx / (5.2 + 1.6 * rng.random()), (y - cy) / 4.6)
        img = np.where((d < 1)[..., None], np.array([0.33, 0.33, 0.34]) * (1.35 - 0.55 * d - 0.25 * (y - cy) / 5)[..., None], img)
    img[:5] *= np.array([0.62, 0.72, 0.42])                                                     # the turf hangs over the edge
    return np.clip(img, 0, 1)


def spirals(P, h=80, w=208):
    """The entrance stone: a triple spiral, spirals and lozenges pecked in pale lines into green-grey stone."""
    img = P._base('#8d9187', h, w, 0.16, 12, 6)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    line = np.zeros((h, w))
    for cx, cy, r, s in ((56, 30, 23, 1), (34, 56, 17, -1), (80, 56, 18, -1), (128, 34, 25, 1), (166, 50, 21, -1), (120, 66, 12, 1), (192, 24, 13, 1)):
        d, a = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
        t = np.mod(d / 7.0 + s * a / (2 * np.pi), 1)
        line = np.maximum(line, (d < r) * sc.sstep(0.36, 0.18, np.abs(t - 0.5)))
    img = img * (1 - 0.35 * (line < 0.5))[..., None] + 0.42 * line[..., None]
    return np.clip(img, 0, 1)


def slab(W, x, y, rot, w, d, h, key, seed, down=True, uv=(0, 0, 1, 1), col='#ffffff'):
    """A rough upright or lying block: corners shaken, top a little domed."""
    r = np.random.default_rng(seed)
    G = W.frame(x, y, rot)
    j = lambda s: s * r.normal()
    b = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    lo = [G(u + j(0.05 * w), v + j(0.05 * d), 0.0) for u, v in b]
    mid = [G(0.98 * u + j(0.03 * w), 0.96 * v + j(0.04 * d), h * 0.72 + j(0.04 * h)) for u, v in b]
    hi = [G(0.80 * u + j(0.05 * w), 0.70 * v + j(0.05 * d), h * (1.0 + 0.06 * r.normal())) for u, v in b]
    u0, v0, u1, v1 = uv
    for i in range(4):
        k = (i + 1) % 4
        W.face([lo[i], lo[k], mid[k], mid[i]], key, [(u0, v1), (u1, v1), (u1, v0 + 0.3 * (v1 - v0)), (u0, v0 + 0.3 * (v1 - v0))], 1.0, (0.55, 0.55, 1, 1), col=col)
        W.face([mid[i], mid[k], hi[k], hi[i]], key, [(u0, v0 + 0.3 * (v1 - v0)), (u1, v0 + 0.3 * (v1 - v0)), (u1, v0), (u0, v0)], 1.0, col=col)
        if down:
            a, b_ = (lo[i][0], lo[i][1], W.base), (lo[k][0], lo[k][1], W.base)
            W.face([a, b_, lo[k], lo[i]], key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], 1.0, (0.4, 0.4, 0.55, 0.55), col=col)
    W.face(hi, key, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], 1.0, col=col)


def build():
    P = Paint(7)
    W = st.City(NAME, 256)
    W.cell('quartz', quartz(P), 256, 52, wrap=True)
    W.cell('spiral', spirals(P), 132, 52)
    W.cell('granite', P.stone('#989a93', 96, 96, 3, 0.80, 0.10), 60, 52)
    g = np.zeros((96, 64, 3))
    y, x = np.mgrid[0:96, 0:64].astype(float)
    glow = np.exp(-((x - 32) / 15.0) ** 2 - ((y - 60) / 34.0) ** 2)
    g[:] = np.array([0.05, 0.035, 0.03]) + glow[..., None] * np.array([1.0, 0.62, 0.20])
    W.cell('door', np.clip(g, 0, 1), 40, 52)
    W.cell('bark', P._base('#6a4a30', 32, 32, 0.2, 4, 4), 20, 20)
    ms = []
    # ---- the grass top
    nr, nt = 13, 84
    th = np.linspace(0, 2 * np.pi, nt + 1)
    r = np.r_[0.0, np.linspace(0.12, 1.0, nr) ** 0.85]
    r[-1] = 1.015
    RR, TH = np.meshgrid(r, th, indexing='ij')
    Ro = outline(TH) - 0.55
    X, Y, Z = RR * Ro * np.cos(TH), RR * Ro * np.sin(TH), height(RR, TH)
    import texkit
    q = np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)
    n1 = (texkit.fbm(q, 0.10, 3, 5) - 0.5).reshape(X.shape)
    n2 = (texkit.fbm(q, 0.35, 3, 8) - 0.5).reshape(X.shape)
    C = np.array([0.86, 0.90, 0.80]) * (1 + 0.5 * n1 + 0.30 * n2)[..., None]
    C = C * (1 + 0.16 * sc.sstep(0.80, 0.99, RR))[..., None]                                     # the rim catches the light
    C = C + np.array([0.16, 0.08, -0.05]) * np.clip(1.6 * n1, 0, 1)[..., None]
    i = np.arange(nr)[:, None] * (nt + 1) + np.arange(nt)[None, :]
    i = i.ravel()
    F = np.concatenate([np.stack([i, i + nt + 1, i + nt + 2], 1), np.stack([i, i + nt + 2, i + 1], 1)])
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    F = F[np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) > 1e-6]
    N = nifkit.vertex_normals(V, F)
    N[:nt + 1] = (0, 0, 1)
    a, b = np.arange(nr + 1) * (nt + 1), np.arange(nr + 1) * (nt + 1) + nt                        # the seam
    N[a] = N[b] = (N[a] + N[b]) / np.linalg.norm(N[a] + N[b], axis=1, keepdims=True)
    UV = V[:, :2] * 0.075
    top = mk.Mesh(V, F, UV, N, np.concatenate([np.clip(C.reshape(-1, 3), 0, 1), np.ones((X.size, 1))], 1))
    # ---- the bank that carries the mound (only a hill shows it)
    rows = [(1.6, 0.25, 0.80), (2.3, -0.6, 0.72), (5.5, -8.0, 0.60), (8.5, -20.0, 0.45)]
    V, N, C = [], [], []
    for dr, z, br in rows:
        Rb = outline(th) + dr
        V.append(np.stack([Rb * np.cos(th), Rb * np.sin(th), np.full(nt + 1, z)], 1))
        N.append(np.stack([0.85 * np.cos(th), 0.85 * np.sin(th), np.full(nt + 1, 0.53)], 1))
        C.append(np.tile([br, br * 1.0, br * 0.9, 1.0], (nt + 1, 1)))
    j = np.arange(nt)
    F = np.concatenate([np.concatenate([np.stack([k * (nt + 1) + j, k * (nt + 1) + j + nt + 1, k * (nt + 1) + j + nt + 2], 1),
                                        np.stack([k * (nt + 1) + j, k * (nt + 1) + j + nt + 2, k * (nt + 1) + j + 1], 1)]) for k in range(len(rows) - 1)])
    V = np.concatenate(V)
    bank = mk.Mesh(V, F, np.stack([np.tile(th * 1.6, len(rows)), V[:, 2] * 0.075], 1), np.concatenate(N), np.concatenate(C))
    # ---- the white wall
    n = 96
    th = np.linspace(0, 2 * np.pi, n + 1)
    Rw, zt = outline(th), wall_top(th)
    for k in range(n):
        if abs(away((th[k] + th[k + 1]) / 2)) < 0.085:
            continue                                                                             # the passage
        A = np.array([Rw[k] * math.cos(th[k]), Rw[k] * math.sin(th[k])])
        B = np.array([Rw[k + 1] * math.cos(th[k + 1]), Rw[k + 1] * math.sin(th[k + 1])])
        lean = 0.965
        u0, u1 = (th[k] / (2 * np.pi) * 3) % 1.0, 0
        u1 = u0 + 3.0 / n
        nA, nB = [np.array([math.cos(t), math.sin(t), 0.22]) for t in (th[k], th[k + 1])]
        vt = 1 - (zt[k] + 0.1) / 9.0, 1 - (zt[k + 1] + 0.1) / 9.0
        zm = 0.45
        W.face([(*A, 0.0), (*B, 0.0), (*(B * (1 - (1 - lean) * zm)), zt[k + 1] * zm), (*(A * (1 - (1 - lean) * zm)), zt[k] * zm)], 'quartz',
               [(u0, 1), (u1, 1), (u1, 1 - zm * (1 - 0.0)), (u0, 1 - zm)], 1.0, (0.50, 0.50, 0.96, 0.96), n=[nA, nB, nB, nA])
        W.face([(*(A * (1 - (1 - lean) * zm)), zt[k] * zm), (*(B * (1 - (1 - lean) * zm)), zt[k + 1] * zm), (*(B * lean), zt[k + 1]), (*(A * lean), zt[k])], 'quartz',
               [(u0, 1 - zm), (u1, 1 - zm), (u1, 0), (u0, 0)], 1.0, (0.96, 0.96, 1, 1), n=[nA, nB, nB, nA])
    # ---- kerbstones
    n = 40
    for k in range(n):
        t = 2 * math.pi * (k + 0.5) / n
        d = float(away(np.array(t)))
        if abs(d) < 0.16:
            continue
        R0 = float(outline(np.array(t))) + 0.9
        e = 1e-3
        dR = (float(outline(np.array(t + e))) - float(outline(np.array(t - e)))) / (2 * e)
        rot = math.degrees(t + math.pi / 2 - math.atan2(dR, R0))
        rng = np.random.default_rng(100 + k)
        slab(W, R0 * math.cos(t), R0 * math.sin(t), rot, 2 * math.pi * R0 / n * 0.95, 1.3, 1.35 + 0.35 * rng.random(), 'granite', 200 + k, col=('#c9ccc4', '#b4b8b2', '#d8d6cb')[int(rng.integers(3))])
    # ---- the passage: portal, roof-box, the light in it, the carved stone
    ye = -float(outline(np.array(-math.pi / 2)))
    for s in (-1, 1):
        slab(W, s * 1.75, ye - 0.35, 0, 1.15, 1.7, 3.7, 'granite', 300 + s, col='#a9aca6')
        slab(W, s * 3.1, ye + 0.05 - 0.45, 8 * s, 1.5, 1.3, 2.9, 'granite', 310 + s, col='#bcbfb8')
    W.box(0, ye - 0.25, 0, 4.9, 1.9, 3.45, 4.15, 'granite', 'granite', foot=0.9, col='#b9bcb5')
    W.box(0, ye - 0.05, 0, 3.7, 1.7, 5.05, 5.65, 'granite', 'granite', foot=0.9, col='#c6c8c0')
    for s in (-1, 1):
        W.box(s * 1.35, ye - 0.05, 0, 0.85, 1.6, 4.15, 5.05, 'granite', 'granite', foot=0.9, col='#a9aca6')
    W.face([(-1.3, ye + 0.15, 0.0), (1.3, ye + 0.15, 0.0), (1.3, ye + 0.15, 3.5), (-1.3, ye + 0.15, 3.5)], 'door', n=(0, -0.5, 0.86))
    W.face([(-0.95, ye - 0.1, 4.12), (0.95, ye - 0.1, 4.12), (0.95, ye - 0.1, 5.08), (-0.95, ye - 0.1, 5.08)], 'door', [(0.25, 0.85), (0.75, 0.85), (0.75, 0.45), (0.25, 0.45)], n=(0, -0.5, 0.86))
    slab(W, 0, ye - 4.2, 0, 5.8, 1.5, 2.15, 'spiral', 77, uv=(0.01, 0.02, 0.99, 0.98), col='#f2f4ea')
    # ---- the circle of standing stones
    for k in range(12):
        t = 2 * math.pi * (k + 0.5) / 12 + 0.03
        rng = np.random.default_rng(500 + k)
        R0 = 25.0 + 0.5 * rng.normal()
        h = 4.6 + 2.2 * rng.random()
        m = mk.column(1.15 + 0.3 * rng.random(), h, seg=7, rings=4, taper=0.62, jitter=0.16, bend=0.05, seed=k + 3, cap='dome', cap_h=0.5, z0=0.0)
        low = m.v[:, 2] < 0.01
        m.v[:, 1] *= 0.72
        a = math.degrees(t) + 90 + 12 * rng.normal()
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.v = np.stack([m.v[:, 0] * c - m.v[:, 1] * s + R0 * math.cos(t), m.v[:, 0] * s + m.v[:, 1] * c + R0 * math.sin(t), m.v[:, 2]], 1)
        m.v[low, 2] = -20.0
        m.n = nifkit.vertex_normals(m.v, m.f)
        m.uv = np.stack([(m.v[:, 0] * 0.7 + m.v[:, 1]) * 0.10, m.v[:, 2] * 0.10], 1)
        ms.append(st.tinted(m, ('#b9bab2', '#a8aaa4', '#c8c5b8')[k % 3], np.where(m.v[:, 2] < 0.5, 0.55, 0.80 + 0.20 * np.clip(m.v[:, 2] / h, 0, 1))))
    # ---- people with torches come to the stone
    A = st.Solid()
    for px, py, f, col in ((-2.3, ye - 6.6, 170, '#efe6d2'), (0.6, ye - 7.4, 185, '#b5532c'), (2.9, ye - 6.4, 200, '#efe6d2')):
        st.person(A, (px, py, 0.4), f, 3.7, skin='#c08a62', kilt=col, shirt=col, hair='#4a2e1c', fat=1.4, stride=0.04)
    ms.append(A.mesh(0.48, blend=0.14, texel=0.10, reach=1.0, soft=0.07, floor=0.25, ao=0.65))
    ms.append(st.road([(0, ye - 3.2), (0, ye - 7.0), (0.3, ye - 9.4)], [3.1, 3.7, 2.2], z=0.35, col='#cdbd98', seed=6, step=1.1, rough=0.45, batter=0.3))
    parts = [nifkit.Part('grass', mk.merge([top, bank]), NAME + '_g.dds', kind='opaque', emissive=(0.06, 0.07, 0.05)), nifkit.Part('solid', mk.merge(ms), NAME + '.dds', kind='opaque', emissive=st.GLOW)]
    tex = {NAME + '_g.dds': (grass_tile(256), 'dxt1'), NAME + '.dds': (st.stone_tile(128, 5, 0.13), 'dxt1')}
    W.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    import cityview
    cityview.main(NAME, build, lot=54.0, zoom=4.2)
