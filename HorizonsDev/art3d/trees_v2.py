# -*- coding: utf-8 -*-
"""trees_v2 - trees that stand on sculpted landmarks.

Built like the game's own trees: a thin trunk and a stack of leaf rosettes seen from above, cut out by alpha test
(kind 'cutout_nb': no blending, so no sorting trouble). The rosettes are painted here, sharper than the game's; volume
comes from vertex colours (dark and low inside, bright on top and on the sunny side). All normals point up.

    F = Foliage(NAME, ['conifer', 'conifer', 'leafy'], seed=3)      up to 4 rosettes (128 px) + bark in a 256 texture
    F.conifer(x, y, z, height, radius, layers=6)    F.leafy(...)    F.umbrella(...)    F.palm(...)    F.bush(...)
    col = F.shade(L, col)                           BEFORE L.finish: soft shadows of all trees on the ground colour
    parts, tex = L.finish(...);   F.finish(parts, tex)
    dead_trees(...), tube(...)                      bare forked trees, bent tapering tubes with bark
Numbers: a tree costs 25 to 60 triangles; keep a landmark under about 7,000 in all.
"""
import math

import numpy as np

import meshkit as mk
import nifkit
import sculpt as sc

UP = np.array([0.0, 0.0, 1.0])
KIND = {        # dark, light, twig colour
    'conifer': ('#16291a', '#5f7f45', '#3a2d22'), 'spruce': ('#13261d', '#4f7550', '#33291f'), 'sequoia': ('#1f3520', '#7c9552', '#5a3522'),
    'leafy': ('#22361a', '#83a04a', '#4a3a28'), 'acacia': ('#3c4a22', '#a3a85c', '#5a4a36'), 'baobab': ('#3a5a1c', '#a0bf48', '#7a6650'),
    'jungle': ('#143018', '#5f9a3e', '#3d3324'), 'palm': ('#234a1c', '#93b04a', '#6d5a38'), 'autumn': ('#5a2f14', '#d08a34', '#40301f'),
    'snowy': ('#24382c', '#dfe8ee', '#33291f'), 'larch': ('#3f5c22', '#a6c44e', '#5a4632'), 'larch_gold': ('#8a5a1a', '#e2b042', '#5a4632'),
    'birch': ('#5c7420', '#cdca4e', '#d8d2c4'), 'apple': ('#3f6226', '#a8c052', '#5f4a34'), 'hedge': ('#1f3a1c', '#5f8238', '#3a2f22')}


# ================================================================================================ pictures
def rosette(kind, n=128, seed=1, palette=None):
    """RGBA picture (n, n, 4) of one layer of a crown, from above."""
    import cv2
    rng = np.random.default_rng(seed * 101 + 7)
    dark, light, twig = [sc.C(c) for c in (palette or KIND[kind])]
    q = 4
    S = n * q
    img = np.zeros((S, S, 3), np.float32) + (0.5 * (dark + light)).astype(np.float32)
    al = np.zeros((S, S), np.float32)
    c, R = S / 2.0, S / 2.0 - 2 * q

    def line(p0, p1, col, w):
        a, b = (int(p0[0] * 8), int(p0[1] * 8)), (int(p1[0] * 8), int(p1[1] * 8))
        cv2.line(img, a, b, [float(v) for v in col], int(max(w, 1)), cv2.LINE_8, 3)
        cv2.line(al, a, b, 1.0, int(max(w, 1)), cv2.LINE_8, 3)

    def leaf(x, y, ang, l, w, col):
        cv2.ellipse(img, (int(x * 8), int(y * 8)), (int(l * 8), int(w * 8)), math.degrees(ang), 0, 360, [float(v) for v in col], -1, cv2.LINE_8, 3)
        cv2.ellipse(al, (int(x * 8), int(y * 8)), (int(l * 8), int(w * 8)), math.degrees(ang), 0, 360, 1.0, -1, cv2.LINE_8, 3)

    def tone(t):
        t = np.clip(t + rng.normal(0, 0.16), 0, 1)
        return (dark + (light - dark) * t) * (1 + rng.normal(0, 0.05, 3))

    if kind in ('conifer', 'spruce', 'sequoia', 'snowy', 'larch', 'larch_gold'):
        nb = {'conifer': 15, 'spruce': 13, 'sequoia': 11, 'snowy': 13, 'larch': 12, 'larch_gold': 12}[kind]
        full = 1.35 if kind == 'sequoia' else 1.0
        for sweep in (0.0, 0.5):                                    # two whorls, the lower one darker
            order = rng.permutation(nb)
            for b in order:
                a = 2 * math.pi * (b + sweep + rng.normal(0, 0.16)) / nb
                Lb = R * (0.72 + 0.28 * rng.random()) * (0.92 if sweep == 0 else 1.0)
                bend = rng.normal(0, 0.22)
                line((c, c), (c + 0.8 * Lb * math.cos(a), c + 0.8 * Lb * math.sin(a)), twig, 1.6 * q)
                for t in np.linspace(0.10, 1.0, 34):
                    x, y = c + Lb * t * math.cos(a + bend * t), c + Lb * t * math.sin(a + bend * t)
                    ln = R * 0.19 * full * (1.15 - 0.75 * t) * (0.8 + 0.5 * rng.random())
                    for sgn in (-1, 1):
                        ang = a + bend * t + sgn * (0.75 + 0.35 * rng.random())
                        k = 0.10 + 0.62 * t + 0.22 * sweep
                        if kind == 'snowy':
                            k = 0.05 + (0.95 if rng.random() < 0.30 + 0.5 * sweep else 0.12)
                        line((x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang)), tone(k), (1.7 if full > 1 else 1.25) * q)
    elif kind == 'palm':
        for b in range(11):
            a = 2 * math.pi * (b + rng.normal(0, 0.15)) / 11
            Lb, bend = R * (0.82 + 0.18 * rng.random()), rng.normal(0, 0.35)
            for t in np.linspace(0.06, 1.0, 44):
                x, y = c + Lb * t * math.cos(a + bend * t), c + Lb * t * math.sin(a + bend * t)
                ln = R * 0.26 * math.sin(min(1.0, t * 1.25 + 0.15) * math.pi * 0.92 + 0.12) + 1
                for sgn in (-1, 1):
                    ang = a + bend * t + sgn * (0.95 - 0.35 * t)
                    line((x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang)), tone(0.15 + 0.35 * t + 0.35 * (sgn > 0)), 1.15 * q)
            line((c, c), (c + 0.9 * Lb * math.cos(a + bend * 0.6), c + 0.9 * Lb * math.sin(a + bend * 0.6)), light, 0.9 * q)
    else:                                                           # broad leaves: clumps on forking twigs
        n1, spread, ring, m = {'leafy': (11, 0.27, 0.66, 95), 'autumn': (11, 0.27, 0.66, 95), 'acacia': (12, 0.22, 0.72, 80),
                               'jungle': (10, 0.30, 0.62, 110), 'baobab': (15, 0.17, 0.78, 72), 'birch': (12, 0.25, 0.68, 84),
                               'apple': (10, 0.29, 0.62, 100), 'hedge': (12, 0.30, 0.66, 100)}[kind]
        spots = [(2 * math.pi * (i + rng.normal(0, 0.2)) / n1, ring * (0.88 + 0.24 * rng.random())) for i in range(n1)]
        spots += [(rng.random() * 6.28, 0.42 * rng.random() + (0.12 if kind != 'baobab' else 0.35)) for _ in range(n1 // 2)]
        for a, d in spots:
            x, y = c + R * d * math.cos(a), c + R * d * math.sin(a)
            line((c, c), (x, y), twig * (0.8 + 0.4 * rng.random()), (3.4 if kind == 'baobab' else 1.7) * q)
            for _ in range(3 if kind == 'baobab' else 2):
                b = a + rng.normal(0, 0.7)
                line((x - 0.3 * (x - c), y - 0.3 * (y - c)), (x + 0.16 * R * math.cos(b), y + 0.16 * R * math.sin(b)), twig, (1.6 if kind == 'baobab' else 1.0) * q)
        lay = []
        for a, d in spots:
            x, y = c + R * d * math.cos(a), c + R * d * math.sin(a)
            for _ in range(m):
                r, b = spread * R * math.sqrt(rng.random()) * (0.75 + 0.35 * rng.random()), rng.random() * 6.28
                lay.append((rng.random(), x + r * math.cos(b), y + r * math.sin(b)))
        lay.sort()
        for t, x, y in lay:                                          # painted from dark below to light on top
            if math.hypot(x - c, y - c) < R - 1.5 * q:
                leaf(x, y, rng.random() * 3.14, (2.0 + 1.1 * rng.random()) * q * n / 128.0, (1.05 + 0.4 * rng.random()) * q * n / 128.0, tone(0.05 + 0.9 * t))
        if kind == 'apple':                                          # red fruit among the leaves
            for _ in range(46):
                b, r = rng.random() * 6.28, R * 0.88 * math.sqrt(rng.random())
                p = (int(c + r * math.cos(b)), int(c + r * math.sin(b)))
                if al[p[1], p[0]] > 0:
                    cv2.circle(img, p, int(4.4 * q * n / 128.0), [float(v) for v in sc.C('#a81f18')], -1)
                    cv2.circle(img, (p[0] + q // 2, p[1] - q // 2), int(2.8 * q * n / 128.0), [float(v) for v in sc.C('#f04a30')], -1)
    a = cv2.resize(al, (n, n), interpolation=cv2.INTER_AREA)
    rgb = cv2.resize(img * al[..., None], (n, n), interpolation=cv2.INTER_AREA) / np.maximum(a, 1e-3)[..., None]
    fill = cv2.blur(rgb * (a > 0.05)[..., None].astype(np.float32), (9, 9)) / np.maximum(cv2.blur((a > 0.05).astype(np.float32), (9, 9)), 1e-3)[..., None]
    rgb = np.where((a > 0.05)[..., None], rgb, np.where(fill.sum(-1, keepdims=True) > 0, fill, 0.5 * (dark + light)))
    a = np.clip(a * 1.7, 0, 1)                                       # small mips would thin the needles out
    a[[0, -1]], a[:, [0, -1]] = 0, 0
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def bark_image(n=64, h=128, base='#4a3a2e', seed=3, rough=0.35):
    """Bark, u around the trunk, RGB; lit where a tube shows its u = 0.5 side (south-east, the sun)."""
    y, x = np.mgrid[0:h, 0:n] / np.array([h, n]).reshape(2, 1, 1)
    g = sc.ridge(x * 6, y * 3.2, 1.0, 4, seed)
    k = 0.80 + rough * (g - 0.45) + 0.12 * sc.fbm(x * 4, y * 8, 1.0, 3, seed + 5)
    return np.clip(sc.C(base) * k[..., None], 0, 1)


def _lit_bark(n, h, base, seed):
    img = bark_image(n, h, base, seed)
    x = (np.arange(n) + 0.5) / n
    return np.clip(img * (0.74 + 0.55 * np.clip(np.cos((x - 0.5) * 2 * math.pi), -0.4, 1))[None, :, None], 0, 1)


# ================================================================================================ shapes
def _mesh(V, F, UV, C=None):
    return mk.Mesh(np.array(V), np.array(F), np.array(UV), np.tile(UP, (len(V), 1)), C)


def tube(path, radii, seg=6, uv=(0.0, 0.0, 1.0, 1.0)):
    """Bent tapering tube along path (K,3); uv box: u around, v along (v0 at the tip end)."""
    P = np.asarray(path, np.float64)
    d = np.gradient(P, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    ref = np.array([0.31, 0.95, 0.05])
    a = np.cross(d, ref)
    a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    b = np.cross(d, a)
    V, UV, F = [], [], []
    K = len(P)
    for k in range(K):
        for j in range(seg + 1):
            t = 2 * math.pi * j / seg
            V.append(P[k] + radii[k] * (math.cos(t) * a[k] + math.sin(t) * b[k]))
            UV.append((uv[0] + (uv[2] - uv[0]) * j / seg, uv[3] + (uv[1] - uv[3]) * k / (K - 1)))
    for k in range(K - 1):
        for j in range(seg):
            i0, i1 = k * (seg + 1) + j, k * (seg + 1) + j + 1
            j0, j1 = i0 + seg + 1, i1 + seg + 1
            F += [(i0, j1, i1), (i0, j0, j1)]
    return V, F, UV


def outward(V, F, UV):
    m = _mesh(V, F, UV)
    c = m.v.mean(0)
    fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
    if ((m.v[m.f].mean(1) - c) * fn).sum() < 0:
        m.f = m.f[:, ::-1].copy()
    return m


class Foliage(object):
    def __init__(self, name, kinds, seed=1, bark='#5a4636', palettes=None, n=256):
        self.fn, self.seed, self.rng = name + '_t.dds', seed, np.random.default_rng(seed)
        self.kinds, self.ms, self.spots = list(kinds), [], []
        s = n * 7 // 16                                              # 112 px each in a 256 texture, bark strip at the right
        self.img = np.zeros((n, n, 4))
        self.box = []
        for i, k in enumerate(self.kinds):
            x, y = (i % 2) * s, (i // 2) * s
            r = rosette(k, s, seed * 13 + i, (palettes or {}).get(i))
            self.img[y:y + s, x:x + s] = r
            self.box.append((x / n, y / n, (x + s) / n, (y + s) / n))
        w = n - 2 * s
        self.img[:, 2 * s:, :3] = _lit_bark(w, n, bark, seed)
        self.img[:, 2 * s:, 3] = 1
        e = 1.5 / n
        self.bark = (2.0 * s / n + e, e, 1 - e, 1 - e)

    # -- pieces
    def trunk(self, path, radii, seg=5, tone=1.0):
        m = outward(*tube(path, radii, seg, self.bark))
        m.c = np.tile([tone, tone, tone, 1.0], (len(m.v), 1))
        self.ms.append(m)

    def disc(self, p, r, which=0, droop=0.3, tone=1.0, side=0.22, tilt=0.12):
        """One rosette at p: centre raised (droop > 0) or sunk, corners at r; bright towards the sun."""
        rng = self.rng
        a = rng.random() * 2 * math.pi
        tx, ty = rng.normal(0, tilt, 2)
        u0, v0, u1, v1 = self.box[which]
        V, UV, C = [np.array(p, float)], [((u0 + u1) / 2, (v0 + v1) / 2)], [tone * 0.93]
        for k, (du, dv) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            b = a + math.pi / 4 + k * math.pi / 2
            x, y = math.cos(b), math.sin(b)
            V.append(np.array([p[0] + 1.414 * r * x, p[1] + 1.414 * r * y, p[2] - 1.414 * r * droop + r * (tx * x + ty * y)]))
            UV.append((u0 + du * (u1 - u0), v0 + dv * (v1 - v0)))
            C.append(tone * (1 + side * (x * 0.79 - y * 0.61)))
        F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)]
        c = np.clip(np.array(C), 0, 1)
        self.ms.append(_mesh(V, F, UV, np.stack([c, c, c, np.ones(5)], 1)))

    # -- trees
    def conifer(self, x, y, z, h, r, layers=6, which=0, start=0.18, tone=1.0, trunk=None):
        rng = self.rng
        self.spots.append((x, y, h, r, 0.55))
        self.trunk([(x, y, z - 2), (x, y, z + h * 0.8)], [trunk or h * 0.022 + 0.15, 0.12], 4)
        for k in range(layers):
            t = start + (0.97 - start) * (k / (layers - 1.0)) ** 0.92
            q = (1 - t) / (1 - start)
            self.disc((x + rng.normal(0, 0.02 * r), y + rng.normal(0, 0.02 * r), z + h * (t + 0.03)), r * (0.12 + 0.88 * q ** 0.85) * (0.92 + 0.16 * rng.random()), which,
                      droop=0.42, tone=tone * (0.62 + 0.38 * (k / (layers - 1.0)) ** 0.7))

    def leafy(self, x, y, z, h, r, layers=5, which=0, start=0.38, tone=1.0, trunk=None):
        rng = self.rng
        self.spots.append((x, y, h, r, 0.7))
        self.trunk([(x, y, z - 2), (x + rng.normal(0, 0.05 * h), y, z + h * 0.72)], [trunk or h * 0.03 + 0.2, h * 0.012 + 0.1], 5)
        for k in range(layers):
            t = k / (layers - 1.0)
            q = math.sqrt(max(0.0, 1 - (1.7 * t - 0.62) ** 2))
            self.disc((x + rng.normal(0, 0.10 * r), y + rng.normal(0, 0.10 * r), z + h * (start + (0.99 - start) * t)), r * max(0.35, q) * (0.88 + 0.2 * rng.random()), which,
                      droop=0.20 + 0.18 * t, tone=tone * (0.60 + 0.40 * t ** 0.8))

    def umbrella(self, x, y, z, h, r, which=0, layers=3, tone=1.0, trunk=None, lift=-0.10):
        """Flat crown (acacia, baobab: lift < 0 = branches rise to the rim)."""
        rng = self.rng
        self.spots.append((x, y, h, r, 0.75))
        if trunk != 0:
            self.trunk([(x, y, z - 2), (x + rng.normal(0, 0.06 * h), y, z + h * 0.55), (x, y, z + h * 0.93)], [trunk or h * 0.03 + 0.2, h * 0.02 + 0.12, 0.12], 5)
        for k in range(layers):
            t = k / max(layers - 1.0, 1)
            self.disc((x + rng.normal(0, 0.08 * r), y + rng.normal(0, 0.08 * r), z + h * (0.86 + 0.14 * t)), r * (1.0 - 0.28 * t), which, droop=lift, tone=tone * (0.70 + 0.30 * t), tilt=0.08)

    def palm(self, x, y, z, h, r, which=0, tone=1.0):
        rng = self.rng
        self.spots.append((x, y, h, r, 0.6))
        a, k = rng.random() * 6.28, 0.10 * h
        top = (x + k * math.cos(a), y + k * math.sin(a))
        self.trunk([(x, y, z - 2), (x + 0.35 * k * math.cos(a), y + 0.35 * k * math.sin(a), z + 0.5 * h), top + (z + h,)], [0.045 * h, 0.032 * h, 0.028 * h], 5)
        for t, d in ((0.98, 0.55), (1.03, 0.28)):
            self.disc(top + (z + h * t,), r, which, droop=d, tone=tone * (0.75 if d > 0.4 else 1.0))

    def bush(self, x, y, z, r, which=0, tone=0.9):
        self.spots.append((x, y, r, r, 0.6))
        self.disc((x, y, z + 0.75 * r), r, which, droop=0.45, tone=tone * 0.75)
        self.disc((x, y, z + 1.05 * r), 0.72 * r, which, droop=0.35, tone=tone)

    # -- light and output
    def shade(self, L, col, strength=0.5):
        """Shadows of all trees so far on the ground colours (the light bake only knows the height map)."""
        s = np.zeros(L.H.shape)
        k = math.hypot(sc.SUN[0], sc.SUN[1]) / sc.SUN[2]
        ux, uy = -sc.SUN[0] / math.hypot(sc.SUN[0], sc.SUN[1]), -sc.SUN[1] / math.hypot(sc.SUN[0], sc.SUN[1])
        nz = 0.35 * L.noise(4, 3, 77)
        for x, y, h, r, mid in self.spots:
            m = h * mid * k
            dx, dy = L.X - x - ux * m, L.Y - y - uy * m
            t, w = dx * ux + dy * uy, dx * -uy + dy * ux
            d = np.hypot(t / (r * 0.8 + 0.30 * h), w / (r * 0.95)) + nz
            s = np.maximum(s, sc.sstep(1.15, 0.45, d))
        return sc.tint(col, 1 - strength * s)

    def finish(self, parts, tex, name='trees'):
        m = mk.merge(self.ms)
        m.n = np.tile(UP, (len(m.v), 1))
        parts.append(nifkit.Part(name, m, self.fn, kind='cutout_nb', double_sided=True, threshold=96))
        tex[self.fn] = (self.img, 'dxt5')


def dead_trees(spots, z, tex, name='trees', fn='hz_v2_deadwood.dds', base='#2e2521', seed=5):
    """Bare forked trees: spots = [(x, y, height)], z = ground height. Adds a small bark texture to tex."""
    rng = np.random.default_rng(seed)
    ms = []

    def limb(p, d, L, r, depth):
        k = 4
        pts = [p]
        q = p.copy()
        dd = d.copy()
        for _ in range(k):
            dd = dd + rng.normal(0, 0.22, 3) + np.array([0, 0, 0.05])
            dd /= np.linalg.norm(dd)
            q = q + dd * L / k
            pts.append(q.copy())
        rad = np.linspace(r, r * 0.45, k + 1)
        ms.append(outward(*tube(pts, rad, 5 if depth == 0 else 3, (0, 0, 1, 1))))
        if depth < 2:
            for _ in range(3 if depth == 0 else 2):
                a = rng.random() * 2 * math.pi
                nd = dd * 0.62 + np.array([math.cos(a), math.sin(a), 0.25 + 0.3 * rng.random()]) * 0.75
                i = 2 + int(rng.random() * (k - 1))
                limb(pts[i].copy(), nd / np.linalg.norm(nd), L * (0.62 + 0.2 * rng.random()), rad[i] * 0.72, depth + 1)
    for x, y, h in spots:
        a = rng.random() * 2 * math.pi
        limb(np.array([x, y, z - 1.5]), np.array([0.18 * math.cos(a), 0.18 * math.sin(a), 1.0]), h * 0.55, h * 0.075, 0)
    m = mk.merge(ms)
    m.n = np.tile(UP, (len(m.v), 1))
    tex[fn] = (_lit_bark(64, 64, base, seed), 'dxt1')
    return [nifkit.Part(name, m, fn, kind='opaque')]


def shadows(L, spots, length=1.0, width=0.10):
    """0..1 shadow strokes of thin bare trees on flat ground."""
    s = np.zeros(L.H.shape)
    ux, uy = -sc.SUN[0], -sc.SUN[1]
    q = math.hypot(ux, uy)
    ux, uy = ux / q, uy / q
    for x, y, h in spots:
        dx, dy = L.X - x, L.Y - y
        t = dx * ux + dy * uy
        w = np.abs(dx * -uy + dy * ux)
        Ls = h * length
        a = sc.sstep(-0.3, 0.3, t) * sc.sstep(Ls, Ls * 0.55, t)
        crown = np.exp(-((t - 0.62 * Ls) / (0.34 * Ls)) ** 2) * sc.sstep(0.40 * h, 0.12 * h, w + 0.35 * L.noise(1.6, 3, 77)) * 0.55
        s = np.maximum(s, np.maximum(a * sc.sstep(width * h * 1.6, width * h * 0.5, w) * 0.8, crown))
    return s
