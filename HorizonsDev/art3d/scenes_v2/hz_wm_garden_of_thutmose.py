# -*- coding: utf-8 -*-
"""Botanical Garden of Thutmose (city wonder, lot 54 x 54): a walled Egyptian garden - lotus pool, date palms, sycomore figs,
pomegranates, flower beds - with a columned festival hall behind it and a small pylon gate; the walls carry the famous reliefs
of foreign plants. The garden is 38 x 34 units; on a hill it stands as a terrace of mud brick."""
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

NAME = 'hz_wm_garden_of_thutmose'
HX, HY = 19.0, 17.0                                    # half size of the garden
POOL = (-7.6, 7.6, -7.6, 2.0)
RED, BLUE, GREEN, GOLD = '#cc4f34', '#3f78c0', '#4f9c58', '#f0c45a'
BEDS = [(-17.2, -10.6, -14.8, -9.6, 'poppy'), (-9.6, -3.6, -14.8, -10.4, 'corn'), (3.6, 9.6, -14.8, -10.4, 'daisy'), (10.6, 17.2, -14.8, -9.6, 'lily'),
        (-17.2, -10.4, -7.6, -1.2, 'corn'), (10.4, 17.2, -7.6, -1.2, 'poppy'), (-17.2, -10.4, 0.8, 6.4, 'lily'), (10.4, 17.2, 0.8, 6.4, 'daisy')]


def floor(n=512):
    """The garden from above: x -HX..HX, y HY (top row) .. -HY."""
    import cv2
    rng = np.random.default_rng(6)
    X, Y = np.meshgrid((np.arange(n) + 0.5) / n * 2 * HX - HX, HY - (np.arange(n) + 0.5) / n * 2 * HY)
    f = lambda k, s, o=3: sc.fbm(X, Y, k, o, s)
    img = sc.C('#e6cd9c') * (1 + 0.10 * f(0.25, 1) + 0.07 * f(1.6, 2))[..., None]
    img = img.astype(np.float32)
    px = lambda x, y: (int((x + HX) / (2 * HX) * n), int((HY - y) / (2 * HY) * n))
    k = n / (2 * HX)
    flowers = dict(poppy=('#e0402a', '#f2f0e4'), corn=('#4a78e0', '#8fb0f5'), daisy=('#fdf6e0', '#f2c230'), lily=('#f08ab0', '#fbe6ee'))
    for x0, x1, y0, y1, kind in BEDS:
        a, b = px(x0, y1), px(x1, y0)
        cv2.rectangle(img, a, b, [float(v) for v in sc.C('#f3e6c6')], -1)
        q = int(0.32 * k)
        a, b = (a[0] + q, a[1] + q), (b[0] - q, b[1] - q)
        cv2.rectangle(img, a, b, [float(v) for v in sc.C('#7a5a38')], -1)
        c0 = [sc.C(c) for c in flowers[kind]]
        for i in range(int(330 * (x1 - x0) * (y1 - y0) / 32.0)):
            x, y = rng.integers(a[0] + 3, b[0] - 2), rng.integers(a[1] + 3, b[1] - 2)
            t = rng.random()
            g = sc.C('#4a7a30') * (1 - t) + sc.C('#a5cc5c') * t
            cv2.circle(img, (int(x), int(y)), int(rng.integers(2, 5)), [float(v) for v in g], -1, cv2.LINE_AA)
        for i in range(int(120 * (x1 - x0) * (y1 - y0) / 32.0)):
            x, y = rng.integers(a[0] + 4, b[0] - 3), rng.integers(a[1] + 4, b[1] - 3)
            c = c0[int(rng.random() < 0.25)]
            cv2.circle(img, (int(x), int(y)), int(rng.integers(3, 6)), [float(v) for v in c], -1, cv2.LINE_AA)
    # the pool: Egyptian zigzag ripples, lotus leaves and flowers
    x0, x1, y0, y1 = POOL
    m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
    d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y))
    w = sc.C('#3fb0ac') + (sc.C('#1c6f8c') - sc.C('#3fb0ac')) * sc.sstep(0.0, 3.0, d)[..., None]
    zig = np.abs(np.mod(X * 1.1, 1) - 0.5) * 2
    w = w * (1 + 0.16 * sc.sstep(0.30, 0.10, np.abs(np.mod(Y * 1.25 + 0.45 * zig, 1) - 0.5)) + 0.05 * f(0.7, 9))[..., None]
    img = np.where(m[..., None], w, img).astype(np.float32)
    pts = []
    for _ in range(2000):
        x, y = x0 + 0.7 + rng.random() * (x1 - x0 - 1.4), y0 + 0.7 + rng.random() * (y1 - y0 - 1.4)
        if len(pts) < 34 and min(x - x0, x1 - x, y - y0, y1 - y) < 2.7 and all((x - u) ** 2 + (y - v) ** 2 > 0.85 for u, v in pts):
            pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        c = px(x, y)
        r = int((0.42 + 0.18 * rng.random()) * k)
        a = int(rng.integers(360))
        cv2.ellipse(img, c, (r, r), a, 18, 342, [float(v) for v in sc.C(('#4f8f3c', '#3f7a34', '#6aa548')[i % 3])], -1, cv2.LINE_AA)
        if i % 3 == 0:
            cv2.circle(img, c, int(0.24 * k), [float(v) for v in sc.C('#fbe3ee' if i % 2 else '#ffffff')], -1, cv2.LINE_AA)
            cv2.circle(img, c, int(0.09 * k), [float(v) for v in sc.C('#f2c230')], -1, cv2.LINE_AA)
    return np.clip(img, 0, 1)


def relief(P, h=128, w=320, tall=False):
    """White wall with a striped frieze and rows of painted plants (the 'botanical garden' reliefs)."""
    import cv2
    img = P._base('#faeed2', h, w, 0.04, 9, 5)[..., :3].astype(np.float32)
    col = lambda c: [float(v) for v in sc.C(c)]
    b = h // 16
    for i, c in enumerate((BLUE, GOLD, RED, GREEN)):
        img[b * i // 1:b * i + b - 1] = sc.C(c)
    base = int(h * 0.90)
    img[base:base + 3] = sc.C(RED)
    n = max(2, int(round(w / 46.0)))
    for i in range(n):
        x = int((i + 0.5) * w / n)
        y0, y1 = int(h * (0.40 if i % 2 else 0.33)), base
        g = '#5aa05a' if i % 3 else '#4f9a8c'
        cv2.line(img, (x, y1), (x, y0), col(g), 2, cv2.LINE_AA)
        for j in range(3):
            y = int(y0 + (y1 - y0) * (0.30 + 0.24 * j))
            r = int(h * (0.10 + 0.02 * j))
            for s in (-1, 1):
                cv2.ellipse(img, (x + s * int(r * 0.8), y - int(r * 0.5)), (r, max(2, r // 4)), -35 * s, 0, 360, col(g), -1, cv2.LINE_AA)
        c = (RED, BLUE, '#e07a2a')[i % 3]
        if i % 2:
            cv2.ellipse(img, (x, y0), (int(h * 0.085), int(h * 0.10)), 0, 180, 360, col(c), -1, cv2.LINE_AA)
        else:
            cv2.circle(img, (x, y0), int(h * 0.075), col(c), -1, cv2.LINE_AA)
            cv2.circle(img, (x, y0), int(h * 0.03), col(GOLD), -1, cv2.LINE_AA)
    return np.clip(img, 0, 1)


def stripes(P, h=48, w=192):
    """Cavetto cornice: upright leaves in red, blue and green on white, a gold torus below."""
    img = P._base('#f6ead0', h, w, 0.04, 9, 3)[..., :3]
    y, x = np.mgrid[0:h, 0:w]
    k = (x // 8) % 4
    u = np.abs((x % 8) - 3.5)
    for i, c in enumerate((RED, BLUE, GREEN, BLUE)):
        img = np.where(((k == i) & (u < 3.0) & (y > 7) & (y < h - 11))[..., None], sc.C(c), img)
    img[h - 9:h - 2] = sc.C(GOLD)
    return img


def column(P, h=160, w=64):
    """Papyrus column, v 0 = top: capital with sepals, bands, a green-white shaft, red foot leaves."""
    img = P._base('#f2e4c2', h, w, 0.05, 6, 9)[..., :3]
    y, x = (np.mgrid[0:h, 0:w] + 0.5) / np.array([h, w]).reshape(2, 1, 1)
    rib = np.abs(np.mod(x * 8, 1) - 0.5) * 2
    img = np.where(((y < 0.20) & (rib < 0.42 + 1.6 * (0.20 - y)))[..., None], sc.C(GREEN), img)
    img = np.where(((y < 0.045))[..., None], sc.C(BLUE), img)
    for i, c in enumerate((RED, GOLD, BLUE, GOLD, RED)):
        img = np.where(((y > 0.21 + 0.022 * i) & (y < 0.229 + 0.022 * i))[..., None], sc.C(c), img)
    img = np.where(((y > 0.80) & (rib < (y - 0.80) * 6))[..., None], sc.C(RED), img)
    img = img * (1 - 0.18 * sc.sstep(0.75, 1.0, rib) * (y > 0.33) * (y < 0.80))[..., None]
    return img


def cavetto(W, x, y, w, d, z, h=0.95, out=0.55, top='roof'):
    """Egyptian cornice round a roof edge, then the roof itself."""
    W.frustum(x, y, 0, (w, d), (w + 2 * out, d + 2 * out), z, z + h, 'stripes', None, foot=0.86)
    W.box(x, y, 0, w + 2 * out, d + 2 * out, z + h, z + h + 0.25, 'plain', top)


def build():
    P = Paint(12)
    W = st.City(NAME, 512)
    W.cell('relief', relief(P), 256, 104)
    W.cell('pylon', relief(P, 160, 112), 92, 128)
    W.cell('brick', P.stone('#b98f5e', 96, 192, 9, 0.70, 0.10), 160, 84)
    W.cell('stripes', stripes(P), 192, 44)
    W.cell('column', column(P), 64, 132, wrap=True)
    W.cell('plain', P._base('#f7ecd0', 32, 32, 0.05, 4, 4), 28, 28)
    W.cell('dark', P._base('#4a3426', 32, 32, 0.10, 4, 4), 28, 28)
    r = P._base('#e9d3a4', 96, 128, 0.06, 7, 7)[..., :3]
    y, x = np.mgrid[0:96, 0:128]
    e = np.minimum(np.minimum(x, 127 - x), np.minimum(y, 95 - y))
    r = np.where(((e > 5) & (e < 9))[..., None], sc.C('#c9793f'), r)
    W.cell('roof', r, 108, 84)
    W.cell('gold', P._base(GOLD, 32, 32, 0.08, 4, 4), 24, 24)
    W.cell('red', P._base('#c8452c', 32, 32, 0.08, 4, 4), 24, 24)
    W.cell('papyrus', P.blades('#2f6a30', '#8cc060', 96, 96, 26, 0.35, '#b9d86a', 22, 1.6), 84, 84)
    # ---- the terrace below, only seen on a hill
    n = 4
    for s in range(4):
        hx, hy = (HX, HY) if s % 2 == 0 else (HY, HX)
        G = W.frame(0, 0, 90 * s)
        for k in range(n):
            u0, u1 = -hx + 2 * hx * k / n, -hx + 2 * hx * (k + 1) / n
            f = 1.10
            W.face([G(u0 * f, -hy * f, W.base), G(u1 * f, -hy * f, W.base), G(u1, -hy, 0.1), G(u0, -hy, 0.1)], 'brick', tone=1.0, ao=(0.5, 0.5, 0.92, 0.92))
    # ---- walls with the reliefs outside and inside, a pale coping; the gate is in the middle of the front
    t, h = 1.15, 3.5
    runs = [((-HX, -HY + t / 2), (-4.9, -HY + t / 2)), ((4.9, -HY + t / 2), (HX, -HY + t / 2)), ((HX - t / 2, -HY), (HX - t / 2, HY)), ((HX, HY - t / 2), (-HX, HY - t / 2)), ((-HX + t / 2, HY), (-HX + t / 2, -HY))]
    for a, b in runs:
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        o = np.array([d[1], -d[0]]) * t / 2                                      # outside is to the right of a -> b
        k = max(1, int(round(L / 9.5)))
        for i in range(k):
            p, q = a + d * L * i / k, a + d * L * (i + 1) / k
            W.face([(*(p + o), 0.0), (*(q + o), 0.0), (*(q + o), h), (*(p + o), h)], 'relief', ao=(0.70, 0.70, 1, 1))
            W.face([(*(q - o), 0.3), (*(p - o), 0.3), (*(p - o), h), (*(q - o), h)], 'relief', ao=(0.62, 0.62, 0.95, 0.95))
        c = (a + b) / 2
        rot = math.degrees(math.atan2(d[1], d[0]))
        W.box(c[0], c[1], rot, L + 0.3, t + 0.5, h, h + 0.35, 'plain', 'plain', foot=0.85)
    for x, y in ((-HX, -HY), (HX, -HY), (HX, HY), (-HX, HY)):                    # corner posts
        W.box(x * 0.965, y * 0.96, 0, 2.0, 2.0, 0.0, h + 0.9, 'plain', 'plain', foot=0.7)
    # ---- the pylon gate with its flag masts
    for s in (-1, 1):
        W.frustum(s * 3.75, -HY + 0.3, 0, (4.3, 2.9), (3.7, 2.2), 0.0, 7.2, dict(s='pylon', n='pylon', e='plain', w='plain'), None, foot=0.72)
        cavetto(W, s * 3.75, -HY + 0.3, 3.7, 2.2, 7.2, 0.7, 0.4, 'plain')
        W.drum(s * 4.6, -HY - 1.45, [(0.15, 0.0), (0.11, 10.6)], 'gold', seg=4, ao=[0.7, 1])
        for zz in (0.0, -1.1):
            W.face([(s * 4.6, -HY - 1.45, 10.4 + zz), (s * 4.6 + 2.6, -HY - 1.9, 10.0 + zz), (s * 4.6 + 2.6, -HY - 1.9, 9.3 + zz), (s * 4.6, -HY - 1.45, 9.4 + zz)][::-1], 'red' if zz == 0 else 'plain',
                   n=(0, 0, 1.0), cut=True)
    W.box(0, -HY + 0.3, 0, 3.4, 1.8, 4.6, 5.5, 'stripes', 'plain', foot=0.85)
    # ---- the festival hall: platform, columns, high middle nave
    hy = 12.2
    W.box(0, hy - 0.2, 0, 21.0, 7.4, 0.2, 0.9, 'plain', 'plain', foot=0.7)
    W.box(0, hy + 2.6, 0, 19.6, 0.9, 0.9, 6.4, 'relief', None, foot=0.6, sides='s')
    for s in (-1, 1):
        W.box(s * 9.4, hy + 0.9, 0, 0.9, 4.0, 0.9, 6.4, 'pylon', None, foot=0.6)
    W.face([(-9.4, hy + 2.05, 0.9), (9.4, hy + 2.05, 0.9), (9.4, hy + 2.05, 6.4), (-9.4, hy + 2.05, 6.4)], 'relief', ao=(0.40, 0.40, 0.62, 0.62))
    W.face([(-9.4, hy - 3.2, 0.92), (9.4, hy - 3.2, 0.92), (9.4, hy + 2.05, 0.92), (-9.4, hy + 2.05, 0.92)], 'roof', ao=(0.95, 0.95, 0.40, 0.40))
    for x in (-8.7, -5.2, -1.9, 1.9, 5.2, 8.7):
        W.drum(x, hy - 2.7, [(0.62, 0.9), (0.80, 1.3), (0.72, 3.4), (0.58, 5.0), (0.66, 5.3), (1.12, 6.4)], 'column', seg=9, ao=[0.6, 0.85, 1, 1, 1, 0.9])
    cavetto(W, 0, hy - 0.1, 19.8, 6.6, 6.4)
    W.box(0, hy - 0.1, 0, 8.2, 4.8, 7.55, 9.1, 'relief', None, foot=0.75)
    cavetto(W, 0, hy - 0.1, 8.2, 4.8, 9.1, 0.8, 0.45)
    # ---- the pool's kerb
    x0, x1, y0, y1 = POOL
    for x, y, w, d in (((x0 + x1) / 2, y0 - 0.35, x1 - x0 + 1.4, 0.7), ((x0 + x1) / 2, y1 + 0.35, x1 - x0 + 1.4, 0.7), (x0 - 0.35, (y0 + y1) / 2, 0.7, y1 - y0), (x1 + 0.35, (y0 + y1) / 2, 0.7, y1 - y0)):
        W.box(x, y, 0, w, d, 0.2, 0.95, 'plain', 'plain', foot=0.75)
    for x, y, r in ((x0 + 1.0, y1 - 1.0, 3.0), (x1 - 1.0, y1 - 1.1, 2.7), (x1 - 1.1, y0 + 1.0, 2.5), (x0 + 2.5, y1 - 0.8, 2.2)):
        for a in (0.4, 1.45, 2.5):
            c, s = math.cos(a) * r * 0.5, math.sin(a) * r * 0.5
            W.card((x - c, y - s), (x + c, y + s), 0.3, 0.3 + r * 1.35, 'papyrus', foot=0.62)
    # ---- trees
    F = st.city_foliage(NAME, ['palm', 'leafy', 'apple', 'hedge'], seed=4, bark='#8a6c4c',
                        palettes={0: ('#2f6420', '#b2cc5c', '#8a7048'), 1: ('#27501f', '#8fb352', '#5a4632'), 2: ('#4a7a2a', '#bcd45c', '#5f4a34'), 3: ('#2f5a24', '#86b04c', '#3a2f22')})
    spots = []
    for x, y, hh, r in ((-16.0, -12.6, 14.0, 4.3), (-15.2, -4.6, 16.5, 4.6), (-16.2, 3.0, 13.6, 4.2), (16.0, -12.4, 15.0, 4.4), (15.4, -4.2, 13.4, 4.2), (16.2, 3.4, 16.2, 4.6), (-10.0, -16.0 + 2.2, 11.5, 3.8), (10.4, -13.6, 12.2, 3.9)):
        F.palm(x, y, 0.4, hh, r, 0)
        spots.append((x, y, 2.6, 2.6))
    for x, y, hh, r in ((-10.6, 5.6, 8.6, 3.9), (10.8, 5.4, 9.0, 4.0), (-15.4, 12.0, 9.4, 4.3), (15.6, 12.2, 8.8, 4.1)):
        F.leafy(x, y, 0.4, hh, r, 5, 1, start=0.34)
        spots.append((x, y, 3.6, 3.6))
    for x, y in ((-6.6, -12.6), (6.6, -12.4), (-13.6, -7.8), (13.4, -8.2), (-12.2, -1.2), (12.4, -0.9), (-3.0, 4.6), (3.0, 4.6)):
        F.leafy(x, y, 0.4, 4.9, 2.1, 4, 2, start=0.36)
        spots.append((x, y, 2.0, 2.0))
    for x, y in ((-9.0, -7.0), (-9.1, -4.2), (-9.0, -1.4), (9.0, -7.0), (9.1, -4.2), (9.0, -1.4), (-5.6, 7.2), (5.6, 7.2), (-2.2, -9.6), (2.2, -9.6)):
        F.bush(x, y, 0.4, 0.95, 3, tone=1.05)
        spots.append((x, y, 1.1, 1.1))
    # ---- people at work
    A = st.Solid()
    for px, py, f, col in ((-1.2, -13.0, 20, '#fbf5e6'), (1.4, -12.4, -30, '#fbf5e6'), (-8.8, -10.0, 100, '#e6b45c'), (8.4, 3.6, 250, '#fbf5e6')):
        st.person(A, (px, py, 0.4), f, 3.6, skin='#b0703f', kilt=col, hair='#2c2018', fat=1.45, stride=0.06, shirt=col if f > 0 else None)
    people = A.mesh(0.48, blend=0.14, texel=0.10, reach=1.0, soft=0.07, floor=0.35, ao=0.65)
    # ---- the garden's floor
    nx, ny = 39, 35
    X, Y = np.meshgrid(np.linspace(-HX, HX, nx), np.linspace(-HY, HY, ny))
    d = np.minimum(HX - 0.6 - np.abs(X), HY - 0.6 - np.abs(Y))
    C = np.ones((ny, nx, 3)) * (0.68 + 0.32 * sc.sstep(-0.4, 2.0, d))[..., None]
    C = st.occlude(C, X, Y, spots, 0.36)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None, :]).ravel()
    m = mk.Mesh(np.stack([X.ravel(), Y.ravel(), np.full(X.size, 0.35)], 1), np.concatenate([np.stack([i, i + 1, i + nx + 1], 1), np.stack([i, i + nx + 1, i + nx], 1)]),
                np.stack([(X.ravel() + HX) / (2 * HX), (HY - Y.ravel()) / (2 * HY)], 1), np.tile([0.0, 0, 1.0], (X.size, 1)), np.concatenate([C.reshape(-1, 3), np.ones((X.size, 1))], 1))
    parts = [nifkit.Part('floor', m, NAME + '_f.dds', kind='opaque', emissive=st.GLOW), nifkit.Part('people', people, NAME + '.dds', kind='opaque', emissive=st.GLOW)]
    tex = {NAME + '_f.dds': (sc.resize(floor(1024), 256), 'dxt1'), NAME + '.dds': (st.stone_tile(64, 5, 0.09), 'dxt1')}
    W.finish(parts, tex)
    F.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    import cityview
    cityview.main(NAME, build, lot=54.0, zoom=4.2, terrains_=('DESERT', 'GRASSLAND'))
