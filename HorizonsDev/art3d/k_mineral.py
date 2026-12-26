# -*- coding: utf-8 -*-
"""k_mineral - outcrops for mineral resources: broken rock made of tilted blocks, rubble, ore masks, small tools.

    O = Ore(NAME, seed, n, size=166, r=64)       L = O.L (sculpt.Land), T = O.T (patch.Tile), B = O.build()
    O.block(cx, cy, r, h, tag=0, tilt=0.25)      one broken block; tag marks what it is made of (0 = plain rock)
    O.rubble(26, 1.4, 3.6, 18, 46, tag=0)        loose stones between two distances from the middle
    H = O.land()                                 ground and rock with cracks and grain -> O.L.H
    col = O.rock('#6d6459', '#a89e90')           albedo of the rock; O.mix(...) lays ground under it
    return O.finish(col, B, nvert=700)
Resources are never rotated by the game: the light is baked for the fixed sun. 90 to 110 units wide, 25 to 45 high."""
import math

import numpy as np

import patch
import sculpt as sc
from sculpt import C, lerp, sstep, tint, normals


class Ore(object):
    def __init__(self, name, seed, n, size=166.0, r=64.0, wobble=0.24):
        self.name, self.seed = name, seed
        self.L = L = sc.Land(min(n, 640), size, seed)
        self.T = patch.Tile(name, seed, n=L.n, half=size / 2.0)
        self.T.L = L
        self.X, self.Y = L.X, L.Y
        self.ins = L.outline(r, wobble, 1 / 30.0)
        self.G = 1.0 + 0.8 * L.noise(15, 4, 1)
        self.R, self.id, self.tag = np.full(L.X.shape, -50.0), np.zeros(L.X.shape), np.zeros(L.X.shape, int)
        self.rng = np.random.default_rng(seed * 7 + 3)

    # -- bodies
    def _win(self, cx, cy, r):
        L = self.L
        i0, i1 = int((L.size / 2 - cy - r) / L.dx), int((L.size / 2 - cy + r) / L.dx) + 2
        j0, j1 = int((cx - r + L.size / 2) / L.dx), int((cx + r + L.size / 2) / L.dx) + 2
        return slice(max(i0, 0), max(min(i1, L.n), 0)), slice(max(j0, 0), max(min(j1, L.n), 0))

    def put(self, w, z, tag, idd=None):
        """Lays a height field z (in window w) over what is there."""
        up = z > self.R[w]
        self.R[w] = np.where(up, z, self.R[w])
        self.id[w] = np.where(up, self.rng.random() if idd is None else idd, self.id[w])
        self.tag[w] = np.where(up, tag, self.tag[w])

    def block(self, cx, cy, r, h, tag=0, tilt=0.25, k=6, steep=(2.0, 5.0), base=0.0, bevel=2):
        """Convex broken block: a tilted top cut by k steep planes and a few bevels."""
        rng = self.rng
        w = self._win(cx, cy, 1.7 * r + 2)
        x, y = self.X[w] - cx, self.Y[w] - cy
        a, t = rng.random() * 6.28, tilt * (0.4 + 0.9 * rng.random())
        z = base + h + t * (x * math.cos(a) + y * math.sin(a))
        a0 = rng.random() * 6.28
        for i in range(k):
            a, d = a0 + 6.283 * i / k + rng.normal(0, 0.25), r * (0.78 + 0.44 * rng.random())
            z = np.minimum(z, base - 2 + rng.uniform(*steep) * (d + 2.0 / 3.5 - x * math.cos(a) - y * math.sin(a)))
        for i in range(bevel):
            a, d = rng.random() * 6.28, r * (0.25 + 0.4 * rng.random())
            z = np.minimum(z, base + h + rng.uniform(0.7, 1.5) * (d - x * math.cos(a) - y * math.sin(a)))
        z = np.where(np.hypot(x, y) < 1.65 * r, z, -50.0)
        self.put(w, z, tag)

    def dome(self, cx, cy, r, h, tag=0, base=0.0, power=2.0):
        w = self._win(cx, cy, r + 1)
        q = np.hypot(self.X[w] - cx, self.Y[w] - cy) / r
        self.put(w, np.where(q < 1, base + h * np.clip(1 - q ** power, 0, 1) ** (1 / power), -50.0), tag)

    def rubble(self, m, r0, r1, near, far, tag=0, where=None, flat=0.8):
        """m loose stones of size r0..r1 at near..far from the middle (small ones more often)."""
        out = []
        for _ in range(m * 30):
            if len(out) >= m:
                break
            a, d = self.rng.random() * 6.283, near + (far - near) * self.rng.random() ** 0.7
            x, y = d * math.cos(a), d * math.sin(a)
            r = r0 + (r1 - r0) * self.rng.random() ** 2.2
            if (where is not None and not where(x, y)) or any(math.hypot(x - p, y - q) < 0.8 * (r + s) for p, q, s in out):
                continue
            out.append((x, y, r))
            self.block(x, y, r, r * flat * (0.8 + 0.5 * self.rng.random()) + 0.6, tag, 0.35, 5, (1.6, 4.0), 0.4, 1)
        return out

    # -- surface
    def land(self, crack=0.7, grain=0.45, period=9.0):
        """Heights of everything; O.on = 0..1 where rock shows."""
        L = self.L
        f1, f2, _ = sc.cells(self.X + 1.5 * L.noise(6, 3, 21), self.Y + 1.5 * L.noise(6, 3, 22), 1.0 / period, self.seed + 5, 1.0)
        self.crk = sstep(0.10, 0.0, f2 - f1)
        R = self.R + grain * (0.9 * L.noise(3.2, 4, 23) + 1.2 * (L.ridges(8, 4, 24) - 0.5)) - crack * self.crk
        self.on = sstep(-0.3, 0.3, R - self.G)
        L.H = np.maximum(self.G + 0.18 * L.noise(2.6, 3, 25), R)
        self.N = normals(L.H, L.dx, 0.5)
        return L.H

    def rock(self, dark, light, photo='crag', size=26.0, vary=0.16, beds=None):
        """Albedo of the rock: every block a little different, tops light, sides and cracks dark. beds = (period, strength) of layers."""
        L = self.L
        k = 0.55 + 0.75 * L.noise(9, 5, 31) + 0.55 * (self.N[..., 2] - 0.75) + 0.9 * (self.id - 0.5) * vary / 0.16
        c = tint(lerp(dark, light, np.clip(k, 0, 1)), 1 + 0.30 * L.photo(photo, size) - 0.35 * self.crk)
        if beds:
            c = tint(c, 1 + beds[1] * np.sin(6.283 * (L.H + 0.8 * L.noise(14, 3, 32) + 0.12 * self.X) / beds[0]))
        return c

    def ground(self, dark, light, photo='earth', size=30.0):
        L = self.L
        return tint(lerp(dark, light, np.clip(0.5 + 0.9 * L.noise(11, 5, 41), 0, 1)), 1 + 0.26 * L.photo(photo, size) + 0.12 * L.noise(2.4, 3, 42))

    def mix(self, ground, rock, dust=0.35):
        """Ground under rock; some of the ground's dust lies on flat rock near the foot."""
        d = dust * sstep(0.80, 0.97, self.N[..., 2]) * sstep(9.0, 1.0, self.L.H) * self.on
        return lerp(lerp(ground, rock, self.on), ground, d)

    def build(self, z=2.0, n=256):
        self.T.H = self.L.H
        return patch.Build(self.T, n=n, z=z, base=None)

    def at(self, x, y):
        return self.T.at(self.L.H, x, y)

    def finish(self, col, B=None, F=None, nvert=700, ambient=0.50, ao_radius=11.0, ao_strength=0.85, tex=512, foot=21.0, emissive=None, vweight=None, **kw):
        L = self.L
        L.foot(self.ins, foot, top=2.5, low=0.8, rise=1.6, curve=0.35, grit=0.8)                 # resources stand on z = 0 in the game: the rim must fade out ABOVE the ground
        L.D = self.T.B
        if F is not None:
            col = F.shade(L, col, 0.42)
        w = 1 + 2.0 * self.on
        parts, t = L.finish(self.name, col, nvert=nvert, tex=tex, ambient=ambient, ao_radius=ao_radius, ao_strength=ao_strength, fit_sigma=0.35, emissive=emissive,
                            vweight=w if vweight is None else w * vweight, **kw)
        if B is not None:
            B.finish(parts, t)
        if F is not None:
            F.finish(parts, t)
        return parts, t


# ================================================================================================ small things
def beam(B, p, q, w, key, tone=1.0, h=None, ends=True, stamp=0.0):
    """Squared timber, handle or bar from p to q (x, y, z), w wide, h high."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    s = np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (0, 1.0, 0))
    s /= np.linalg.norm(s)
    u = np.cross(s, d)
    a, b = s * w / 2.0, u * (h or w) / 2.0
    c = [-a - b, a - b, a + b, -a + b]

    def face(P, uv, out):
        n = np.cross(P[1] - P[0], P[2] - P[0])
        if n @ out < 0:
            P, uv = P[::-1], uv[::-1]
        B.poly(P, uv, key, tone, light=out / np.linalg.norm(out))
    for i in range(4):
        e, f = c[i], c[(i + 1) % 4]
        face([p + e, p + f, q + f, q + e], [(0, 1), (0, 0), (1, 0), (1, 1)], e + f)
    if ends:
        face([p + e for e in c], [(0, 1), (1, 1), (1, 0), (0, 0)], -d)
        face([q + e for e in c], [(0, 1), (1, 1), (1, 0), (0, 0)], d)
    if stamp:
        T = B.T
        for t in np.linspace(0, 1, 12):
            m = p + (q - p) * t
            T.B = np.where(np.hypot(T.X - m[0], T.Y - m[1]) < stamp, np.maximum(T.B, m[2] - T.at(T.H, m[0], m[1])), T.B)


def pick(B, foot, top, wood='wood', iron='iron', head=9.0, w=0.9, turn=0.3):
    """Pickaxe leaning with its head up: foot and top of the handle (x, y, z)."""
    p, q = np.asarray(foot, float), np.asarray(top, float)
    beam(B, p, q, w, wood, 1.1)                          # no stamp: a height map would give a handle the shadow of a wall
    d = (q - p) / np.linalg.norm(q - p)
    s = np.cross(d, (math.sin(turn), -math.cos(turn), 0.4))
    s /= np.linalg.norm(s)
    m = q - d * 0.8
    for e in (1, -1):
        beam(B, m, m + e * s * head * 0.30, 1.3, iron, 1.05)
        beam(B, m + e * s * head * 0.29, m + e * s * head * 0.55 - d * 1.1, 0.8, iron, 1.05)


def crystal(B, x, y, z, h, r, key, lean=(0.0, 0.0), seg=6, tip=0.72, turn=0.0, tone=1.0):
    """Prism with a pointed end; lean = shift of the tip."""
    ax = np.array([lean[0], lean[1], h])
    P = []
    for t, k in ((0.0, 1.0), (tip, 0.92)):
        P.append([np.array([x, y, z]) + ax * t + r * k * np.array([math.cos(turn + 6.283 * i / seg), math.sin(turn + 6.283 * i / seg), 0]) for i in range(seg)])
    end = np.array([x, y, z]) + ax
    for i in range(seg):
        j = (i + 1) % seg
        out = np.array([math.cos(turn + 6.283 * (i + 0.5) / seg), math.sin(turn + 6.283 * (i + 0.5) / seg), 0.12])
        B.poly([P[0][i], P[0][j], P[1][j], P[1][i]], [(i / seg, 1), ((i + 1) / seg, 1), ((i + 1) / seg, 1 - tip), (i / seg, 1 - tip)], key, tone * 0.98, light=out, ao=(0.72, 0.72, 1, 1))
        B.poly([P[1][i], P[1][j], end], [(i / seg, 1 - tip), ((i + 1) / seg, 1 - tip), ((i + 0.5) / seg, 0)], key, tone * 1.10, light=out + (0, 0, 0.9))


def plates(B, x, y, z, r, m, th, top, side, tilt=0.35, az=0.0, seg=6, turn=0.0, shift=0.8, seed=1, shrink=0.75):
    """Book of thin mica plates: m six-sided sheets on one another, tilted by `tilt` towards azimuth az."""
    rng = np.random.default_rng(seed + 60)
    n = np.array([math.sin(tilt) * math.cos(az), math.sin(tilt) * math.sin(az), math.cos(tilt)])
    a = np.cross(n, (0.2, 1.0, 0.0))
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    c = np.array([x, y, z], float)
    wob = 0.82 + 0.36 * rng.random(seg)                                       # no two books have the same outline
    for k in range(m):
        q = 1 - (1 - shrink) * (k / max(m - 1.0, 1)) ** 1.4
        R = r * q * (0.90 + 0.16 * rng.random())
        o = c + n * th * k + (a * rng.normal() + b * rng.normal()) * shift * 0.4
        t = turn + rng.normal(0, 0.06)
        ring = [o + R * wob[i] * (math.cos(t + 6.283 * i / seg) * a + math.sin(t + 6.283 * i / seg) * b) for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg
            out = math.cos(t + 6.283 * (i + 0.5) / seg) * a + math.sin(t + 6.283 * (i + 0.5) / seg) * b
            if out @ np.array([0.25, -0.75, 0.60]) > -0.35:                      # sides the camera can see
                B.poly([ring[i] - n * th * 0.96, ring[j] - n * th * 0.96, ring[j], ring[i]], [(0, 1), (1, 1), (1, 0), (0, 0)], side, 0.86 + 0.28 * rng.random(), light=out + 0.2 * n)
        B.poly(ring, [(0.5 + 0.49 * math.cos(6.283 * i / seg), 0.5 - 0.49 * math.sin(6.283 * i / seg)) for i in range(seg)], top, 0.92 + 0.16 * rng.random(), light=n)


def solid(img):
    return np.concatenate([np.clip(img, 0, 1), np.ones(img.shape[:2] + (1,))], -1)


def grid(h, w):
    return [q / np.array([h, w]).reshape(2, 1, 1)[k] for k, q in enumerate(np.mgrid[0:h, 0:w] + 0.5)]


def opal(n=96, seed=1, base='#cfe2ea', scale=7.0):
    """Play of colour: flakes of green, blue, violet and fire in milky stone."""
    y, x = grid(n, n)
    x, y = x + 0.03 * sc.fbm(x * 6, y * 6, 1.0, 3, seed), y + 0.03 * sc.fbm(x * 6, y * 6, 1.0, 3, seed + 1)
    f1, f2, idd = sc.cells(x * 1.0, y * 1.0, scale, seed + 11, 1.0)
    pal = np.stack([C(c) for c in ('#1fc7a4', '#2f86e8', '#36d36a', '#7a52e0', '#ff7a2a', '#f03a5a', '#28b7ee', '#f2d23a')])
    flake = pal[(np.clip(idd, 0, 0.999) * len(pal)).astype(int)]
    k = np.clip(0.62 - 0.70 * sc.fbm(x * 9, y * 9, 1.0, 3, seed + 5) - 0.35 * sstep(0.22, 0.0, f2 - f1), 0, 0.92)
    c = lerp(base, flake, k)
    return tint(c, 0.98 + 0.26 * sstep(0.7, 0.15, f1))


def mica_sheet(n=96, seed=1, col=('#a9946a', '#f4ead0')):
    """Glossy six-sided sheet: broad soft gleams, a few cleavage lines."""
    y, x = grid(n, n)
    g = 0.5 + 0.5 * np.sin(7.0 * (x * 0.8 + y) + 1.5 * sc.fbm(x * 3, y * 3, 1.0, 3, seed))
    c = lerp(col[0], col[1], np.clip(0.25 + 0.75 * g ** 1.6, 0, 1))
    for a in (0.3, 1.35, 2.4):
        t = np.mod((x * math.cos(a) + y * math.sin(a)) * 7 + seed, 1.0)
        c = tint(c, 1 - 0.16 * sstep(0.05, 0.0, np.abs(t - 0.5)))
    r = np.hypot(x - 0.5, y - 0.5)
    return tint(c, 1.0 + 0.10 * sstep(0.35, 0.5, r))


def edges(h=32, w=64, seed=1, col=('#5d4a2e', '#e3cf9a')):
    """Side of a book of sheets: fine bright and dark lines."""
    y, x = grid(h, w)
    g = np.clip(0.5 + 0.9 * sc.fbm(x * 1.5, y * 22, 1.0, 3, seed), 0, 1)
    return lerp(col[0], col[1], g)


def bird(n=96, wing='#1f1f22', body='#f7f5ee', beak='#e8a63a', left=False):
    """Standing seabird from the side and a little above, RGBA."""
    import k_plant
    p = k_plant.Pic(n, 3, body)
    e = [(0.52 * math.cos(t), 0.30 * math.sin(t)) for t in np.linspace(0, 6.283, 24, endpoint=False)]
    s = -1.0 if left else 1.0

    def rot(P, a, dx, dy):
        return [(s * (x * math.cos(a) - y * math.sin(a) + dx), x * math.sin(a) + y * math.cos(a) + dy) for x, y in P]
    for x in (-0.05, 0.12):
        p.line((s * x, -0.40), (s * x, -0.88), C('#c98a34'), 0.06)
    p.poly(rot(e, 0.42, 0.0, -0.12), C('#cfcac0'))
    p.poly(rot([(1.0 * x, 0.9 * y) for x, y in e], 0.42, 0.01, -0.07), C(body))
    p.poly(rot([(0.72 * x, 0.52 * y) for x, y in e], 0.36, -0.10, -0.06), C('#dcd8cf'))                      # folded wing
    p.poly(rot([(-0.30, 0.07), (-0.86, -0.02), (-0.36, -0.13)], 0.36, 0.0, -0.10), C(wing))                 # dark tip
    p.poly(rot([(0.24, -0.02), (0.50, 0.10), (0.58, 0.62), (0.36, 0.64), (0.26, 0.30)], 0.0, -0.02, 0.0), C(body))         # neck
    p.poly(rot([(0.17 * math.cos(t), 0.15 * math.sin(t)) for t in np.linspace(0, 6.283, 16, endpoint=False)], 0.0, 0.46, 0.66), C(body))
    p.poly(rot([(0.58, 0.72), (0.93, 0.58), (0.56, 0.56)], 0.0, 0.0, 0.0), C(beak))
    p.ball(s * 0.50, 0.70, 0.035, '#15151a')
    return p.done()


def gull(n=96, body='#f7f5ee', wing='#26262a', bank=0.2):
    """Gliding seabird from above, RGBA."""
    import k_plant
    p = k_plant.Pic(n, 4, body)
    for s in (1, -1):
        p.poly([(0.0, 0.16), (s * 0.40, 0.34 + bank * s * 0.2), (s * 0.96, 0.02), (s * 0.44, 0.10), (0.0, -0.10)], C('#e6e3da') if s > 0 else C('#fbfaf5'))
        p.poly([(s * 0.66, 0.22), (s * 0.97, 0.01), (s * 0.68, 0.06)], C(wing))
    p.poly([(-0.07, 0.42), (0.0, 0.55), (0.07, 0.42), (0.09, 0.0), (0.05, -0.38), (0.11, -0.55), (-0.11, -0.55), (-0.05, -0.38), (-0.09, 0.0)], C(body))
    p.poly([(-0.03, 0.52), (0.0, 0.70), (0.03, 0.52)], C('#e8a63a'))
    return p.done()


def perch(B, x, y, z, w, key, flip=False):
    """Picture of a bird that faces the camera and leans back."""
    u0, u1 = (1, 0) if flip else (0, 1)
    h = w
    B.poly([(x - w / 2, y, z - 0.2), (x + w / 2, y, z - 0.2), (x + w / 2, y + 0.5 * h, z + 0.86 * h), (x - w / 2, y + 0.5 * h, z + 0.86 * h)],
           [(u0, 1), (u1, 1), (u1, 0), (u0, 0)], key, 1.12, light=(0.5, -0.4, 0.75), cut=True)


def glide(B, x, y, z, w, key, turn=0.0, bank=0.25):
    """Gliding bird: a flat picture in the air, turned and banked."""
    c, s = math.cos(turn), math.sin(turn)
    P = [(-w / 2, -w / 2, -bank * w / 2), (w / 2, -w / 2, bank * w / 2), (w / 2, w / 2, bank * w / 2), (-w / 2, w / 2, -bank * w / 2)]
    B.poly([(x + u * c - v * s, y + u * s + v * c, z + q) for u, v, q in P], [(0, 1), (1, 1), (1, 0), (0, 0)], key, 1.12, light=(0.3, -0.2, 0.9), cut=True)
