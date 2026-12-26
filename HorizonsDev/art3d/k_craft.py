# -*- coding: utf-8 -*-
"""k_craft - hardware that floats in space (satellites, rocket stages, telescopes): ray-traced pictures on simple solids.

Features and resources of the map are never turned, and the camera always looks north and down. So a craft is ray-traced once from
the camera's side (shadows, foil, solar cells, scorched paint) and this picture is projected back onto its real solids: boxes,
drums, dishes and rods. The solids are a little larger than the shapes in the picture; alpha test cuts the round outline.

    c = Craft((-34, 20, 0), ks.spin(-35, 25, 20), size=1.3)          place (right, up, near), turn, size on the map
    c.add('box', (5, 4, 6.5, 0.4), foil(), at=(0, 0, 0))            solids in the craft's own axes; cut=True takes a shape out
    c.rod((5, 0, 0), (8, 0, 0), 0.4, steel())
    parts, tex = assemble(NAME, [(c, (0, 0, 256)), ...], AT)         (x, y, size) = its square in the 512 texture

The picture lands on everything that lies behind it too. What stands far in front of the rest (a boom, the second mirror of a telescope)
would be seen twice: give it a Craft of its own with the same place and turn, and add the other solids there after c.ghost = True.

Solids: box (half sizes, rounding) - drum (radius below, above, half height, rounding) - ball (radius) - dish (ball radius, depth, half
thickness; opens to +z) - rod (radius, half length) - hoop (radius, thickness) - hexa (half width, half height) - kite (half diagonals,
half thickness). Axis of all of them = z.
"""
import math

import numpy as np

import k_craft_nb as nb
import k_space as ks
import meshkit as mk
import nifkit
from sculpt import C, lerp, sstep, tint

KIND = dict(box=0, drum=1, ball=2, dish=3, rod=4, hoop=5, hexa=6, kite=7)
EARTH = np.array([-0.45, -0.80, 0.38]) / np.linalg.norm([-0.45, -0.80, 0.38])          # a planet fills the sky below: blue light from there


def along(d):
    """Rotation whose z axis points along d."""
    z = np.asarray(d, float) / np.linalg.norm(d)
    x = np.cross([0.0, 1.0, 0.0] if abs(z[1]) < 0.9 else [1.0, 0.0, 0.0], z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z], 1)


# ================================================================================================ materials
# a material: f(q, nl, seed) -> colour, bump (added to the normal, own axes), metal 0..1, gloss (0 = chalk)
def _flat(q, col, metal=0.0, gloss=0.0):
    return np.tile(C(col), (len(q), 1)) if isinstance(col, str) else col, np.zeros((len(q), 3)), metal, gloss


def foil(col='#c98b32', size=1.15, crumple=0.62, dull=0.0, quilt=4.4):
    """crinkled insulation foil: gold, or any colour; quilt = distance of the taped seams (0 = none)"""
    def f(q, nl, seed):
        w = q + 0.35 * size * np.stack([nb.value(q, size * 1.3, 2, seed + 20 + i) for i in range(3)], 1) * 2
        e1, r1 = nb.facets(w * np.array([1.0, 1.0, 0.62]), size, seed)
        e2, r2 = nb.facets(w, size * 0.45, seed + 50)
        b = crumple * (2 * r1 - 1) + 0.55 * crumple * (2 * r2 - 1)
        k = (0.84 + 0.26 * r1[:, 0] + 0.16 * r2[:, 0]) * (1 - 0.16 * sstep(0.10 * size, 0.0, e1))
        c = C(col)[None] * k[:, None]
        if quilt:
            u = np.where(np.abs(nl[:, 0]) > 0.7, q[:, 1], q[:, 0])
            g = np.minimum(np.abs((u / quilt + 0.5) % 1 - 0.5), np.abs((q[:, 2] / quilt + 0.31) % 1 - 0.5)) * quilt
            seam = sstep(0.34, 0.20, g)
            c, b = lerp(c, '#b8a27a', 0.45 * seam), b * (1 - 0.7 * seam)[:, None]
        if dull:
            c = lerp(c, '#6d675e', dull * sstep(-0.2, 0.35, nb.value(q, 5.0, 3, seed + 3)))
        return c, b, 0.80 * (1 - 0.6 * dull), 0.55
    return f


def cells(col='#1b2a5c', pitch=1.55, wrap=0.0, dead=0.0, back='#a3a19b', fade=0.0):
    """solar cells on the +z side of a plate, or (wrap = radius) round a drum; dead = share of cells that are gone"""
    def f(q, nl, seed):
        if wrap:
            u, v, face = np.arctan2(q[:, 1], q[:, 0]) * wrap, q[:, 2], np.hypot(nl[:, 0], nl[:, 1])
        else:
            u, v, face = q[:, 0], q[:, 1], nl[:, 2]
        i, j = np.floor(u / pitch), np.floor(v / pitch)
        a, b = np.abs(u / pitch - i - 0.5) * 2, np.abs(v / pitch - j - 0.5) * 2
        P = np.stack([i * 1.37 + 0.5, j * 1.91 + 0.5, np.zeros(len(q))], 1)
        h = np.clip(nb.value(P, 0.7, 1, seed) * 1.2 + 0.5, 0, 1)
        c = tint(col, 0.70 + 0.75 * h)
        c = lerp(c, '#c3cde4', 0.75 * sstep(0.86, 0.95, np.maximum(a, b)))
        if fade:
            c = lerp(c, '#7d7f86', fade * np.clip(0.6 + 1.2 * nb.value(q, 6.0, 3, seed + 5), 0, 1))
        if dead:
            c = lerp(c, '#8d7a52', (np.clip(nb.value(P, 1.6, 2, seed + 9) + 0.5, 0, 1) < dead) * 1.0)
        m, g = np.full(len(q), 0.38), np.full(len(q), 0.75)
        off = face < 0.6                                                                    # back and edges
        rib = 1 - 0.25 * (np.abs(((q[:, 0] if not wrap else q[:, 2]) / 3.1) % 1 - 0.5) > 0.42)
        c = np.where(off[:, None], C(back)[None] * rib[:, None] * (0.92 + 0.3 * nb.value(q, 4.0, 3, seed + 7))[:, None], c)
        m, g = np.where(off, 0.10, m), np.where(off, 0.15, g)
        return c, np.zeros((len(q), 3)), m, g
    return f


def paint(col='#d6d2c8', bands=(), soot=0.0, worn=0.35, lines=0.0):
    """painted metal; bands = [(z0, z1, colour)]; soot = scorched from below; lines = distance of the seams"""
    def f(q, nl, seed):
        s = q * np.array([1.0, 1.0, 0.16])
        c = tint(col, 1 + 0.30 * nb.value(s, 1.6, 4, seed) + 0.18 * nb.value(q, 5.0, 3, seed + 1))
        for z0, z1, b in bands:
            c = lerp(c, b, 0.94 * ((q[:, 2] > z0) & (q[:, 2] < z1)))
        c = lerp(c, '#7a6f63', worn * sstep(0.10, 0.34, nb.value(q, 3.2, 4, seed + 2)))
        if lines:
            c = lerp(c, '#6c6a68', 0.65 * (np.abs((q[:, 2] / lines) % 1 - 0.5) > 0.475))
        if soot:
            z = (q[:, 2] - q[:, 2].min()) / max(np.ptp(q[:, 2]), 1e-6)
            c = lerp(c, '#2b2624', soot * sstep(0.62, 0.05, z + 0.55 * nb.value(s, 2.2, 3, seed + 4)))
        return c, np.zeros((len(q), 3)), 0.06, 0.30
    return f


def steel(col='#9b9da3', metal=0.65, gloss=0.6, heat=False):
    def f(q, nl, seed):
        c = tint(col, 1 + 0.25 * nb.value(q, 2.2, 3, seed))
        if heat:                                                                            # nozzle: straw, violet and blue bands of hot metal
            z = (q[:, 2] - q[:, 2].min()) / max(np.ptp(q[:, 2]), 1e-6)
            c = lerp(lerp('#4d4746', '#8d7258', sstep(0.0, 0.5, z)), '#5b6688', sstep(0.55, 0.95, z)) * (1 + 0.2 * nb.value(q, 1.5, 2, seed))[:, None]
        return c, np.zeros((len(q), 3)), metal, gloss
    return f


def mirror(col='#e6e8ee', metal=0.97):
    return lambda q, nl, seed: (np.tile(C(col), (len(q), 1)), 0.05 * (nb.facets(q, 3.0, seed)[1] - 0.5), metal, 1.0)


def white(col='#b4b5b1', inner=None):
    """smooth dish: a little darker rings, inside another colour"""
    def f(q, nl, seed):
        r = np.hypot(q[:, 0], q[:, 1])
        c = tint(col, 0.97 + 0.05 * np.cos(r * 5.0) + 0.12 * nb.value(q, 3.5, 3, seed))
        if inner:
            c = np.where((nl[:, 2] > 0)[:, None], c, C(inner)[None])
        return c, np.zeros((len(q), 3)), 0.12, 0.35
    return f


def dark(col='#1d1a1a'):
    return lambda q, nl, seed: (tint(col, 1 + 0.8 * nb.value(q, 1.4, 3, seed)), np.zeros((len(q), 3)), 0.0, 0.0)


# ================================================================================================ one craft
class Craft(object):
    def __init__(self, centre, turn, size=1.0, seed=1):
        self.C, self.turn, self.size, self.seed, self.p = np.asarray(centre, float), np.asarray(turn, float), float(size), seed, []
        self.o, self.half, self.ghost = None, None, False

    def fit(self, k):
        """picture frame = square round everything, with one pixel to spare (k = pixels)"""
        V = self._all()[0]
        a, b = V[:, :2].min(0), V[:, :2].max(0)
        self.o, self.half = (a + b) / 2, (b - a).max() / 2 * (1 + 3.0 / k)

    def add(self, kind, a, mat, at=(0, 0, 0), rot=None, cut=False, seg=14):
        """self.ghost = True: what follows only throws shadows (it belongs to another layer of the same craft)"""
        self.p.append(dict(ghost=self.ghost, kind=kind, a=(list(a) + [0.0] * 4)[:4], mat=mat, t=np.asarray(at, float), R=np.eye(3) if rot is None else np.asarray(rot, float), cut=cut, seg=seg))
        return self

    def rod(self, a, b, r, mat):
        a, b = np.asarray(a, float), np.asarray(b, float)
        return self.add('rod', (r, np.linalg.norm(b - a) / 2), mat, (a + b) / 2, along(b - a))

    # ---- the picture
    def render(self, k, ss=2, ambient=0.30, key=1.18, rim=0.22):
        n = int(k * ss)
        self.fit(k)
        c = ((np.arange(n) + 0.5) / n * 2 - 1) * self.half
        X, Y = np.meshgrid(c + self.o[0], self.o[1] - c)
        S = ks.sunlight()
        R = np.stack([self.turn @ p['R'] for p in self.p])
        T = np.stack([self.turn @ p['t'] for p in self.p])
        Z, ID, N, Q, NL, SH, AO = nb.march(X, Y, 3.0 * self.half, np.array([KIND[p['kind']] for p in self.p]), np.array([p['a'] for p in self.p], float), R, T,
                                           np.array([1 if p['cut'] else 2 if p['ghost'] else 0 for p in self.p]), S)
        out = np.zeros((n, n, 4))
        for i, p in enumerate(self.p):
            m = ID == i
            if not m.any():
                continue
            q, nl = Q[m], NL[m]
            col, bump, metal, gloss = p['mat'](q, nl, self.seed * 100 + i)
            nn = N[m] + np.asarray(bump) @ R[i].T
            nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
            metal, gloss = np.broadcast_to(metal, (len(q),))[:, None], np.broadcast_to(gloss, (len(q),))[:, None]
            sh, ao = SH[m][:, None], AO[m][:, None]
            sunny = np.clip(nn @ S, 0, 1)[:, None] * sh
            earth = np.clip(nn @ EARTH, 0, 1)[:, None] * ao
            r = 2 * nn[:, 2:3] * nn - np.array([0.0, 0.0, 1.0])                                    # what the surface mirrors
            rs, re = (r @ S)[:, None], (r @ EARTH)[:, None]
            env = 0.13 * ao + 0.62 * sstep(0.0, 0.9, re[:, 0])[:, None] * np.array([0.62, 0.80, 1.05]) * ao
            env = env + sh * (0.95 * np.exp(-(1 - rs) / 0.32) + 2.2 * np.exp(-(1 - rs) / 0.030)) * ks.SUNLIT
            dull = ambient * ao * ks.COOL + 0.20 * earth * np.array([0.60, 0.80, 1.10]) + key * sunny * ks.SUNLIT
            lit = col * ((1 - metal) * dull + metal * (env + (0.38 - 0.22 * gloss) * dull))
            lit = lit + (1 - metal) * gloss * 0.55 * sh * np.exp(-(1 - rs) / 0.040) * ks.SUNLIT
            lit = lit + rim * (1 - np.clip(nn[:, 2:3], 0, 1)) ** 3 * np.array([0.55, 0.70, 0.95]) * (0.3 + 0.7 * ao)
            out[m] = np.concatenate([np.clip(lit, 0, None), np.ones((len(q), 1))], 1)
        rgb = 1 - np.exp(-out[..., :3] * 1.35)                                                     # soft shoulder: highlights keep their colour
        rgb = rgb / (1 - math.exp(-1.35))
        a = out[..., 3]
        small = lambda f: f.reshape((k, ss, k, ss) + f.shape[2:]).mean((1, 3))
        A = small(a)
        rgb = small(rgb * a[..., None]) / np.maximum(A, 1e-3)[..., None]
        return np.dstack([np.clip(bleed(rgb, A), 0, 1), A])

    # ---- the solids
    def _solid(self, p, pad=0.22):
        a, k = p['a'], p['kind']
        seg = p['seg']
        if k == 'box':
            V = np.array([(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float) * (np.array(a[:3]) + pad)
            F = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]
            return V, F, True
        if k in ('drum', 'hexa', 'kite'):
            if k == 'kite':
                ring = np.array([(a[0], 0), (0, a[1]), (-a[0], 0), (0, -a[1])]) * (1 + 2.0 * pad / min(a[0], a[1]))
                r0 = r1 = ring
                h, seg = a[2] + pad * 0.5, 4
            else:
                seg = 6 if k == 'hexa' else seg
                t = 2 * np.pi * (np.arange(seg) + 0.5) / seg if k == 'drum' else np.radians(30 + 60 * np.arange(6))
                ring = np.stack([np.cos(t), np.sin(t)], 1) / math.cos(math.pi / seg)
                r0, r1, h = (ring * (a[0] + pad), ring * (a[1] + pad), a[2] + pad) if k == 'drum' else (ring * (a[0] + pad), ring * (a[0] + pad), a[1] + pad)
            V = np.concatenate([np.c_[r0, np.full(seg, -h)], np.c_[r1, np.full(seg, h)], [(0, 0, -h), (0, 0, h)]])
            F = []
            for i in range(seg):
                j = (i + 1) % seg
                F += [(i, j, seg + j), (i, seg + j, seg + i), (2 * seg, j, i), (2 * seg + 1, seg + i, seg + j)]
            return V, F, True
        if k in ('ball', 'dish'):
            rings = 7 if k == 'ball' else 4
            top = math.pi if k == 'ball' else math.acos(max(1 - a[1] / a[0], -1.0)) * 1.05
            R = (a[0] + pad) / (math.cos(math.pi / seg) if k == 'ball' else 1.0)
            V, F = [], []
            for i in range(rings + 1):
                t = top * i / rings
                for j in range(seg):
                    b = 2 * np.pi * j / seg
                    V.append((R * math.sin(t) * math.cos(b), R * math.sin(t) * math.sin(b), (a[0] if k == 'dish' else 0) - R * math.cos(t)))
            for i in range(rings):
                for j in range(seg):
                    q, w = i * seg + j, i * seg + (j + 1) % seg
                    F += [(q, w, w + seg), (q, w + seg, q + seg)]
            return np.array(V), F, k == 'ball'
        return None

    def _all(self):
        """vertices (turned, own units) and triangles of all solids"""
        V_, F_, n = [], [], 0
        for p in self.p:
            if p['cut'] or p['ghost']:
                continue
            if p['kind'] in ('rod', 'hoop'):                                                        # a band that faces the camera
                a = p['a']
                if p['kind'] == 'rod':
                    P = np.array([(0, 0, -a[1] - a[0]), (0, 0, a[1] + a[0])], float)
                    w = a[0]
                else:
                    t = np.linspace(0, 2 * np.pi, 29)
                    P, w = np.stack([a[0] * np.cos(t), a[0] * np.sin(t), 0 * t], 1), a[1]
                P = (P @ p['R'].T + p['t']) @ self.turn.T
                d = np.gradient(P, axis=0) if len(P) > 2 else np.tile(P[1] - P[0], (2, 1))
                e = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 0]], 1)
                L = np.linalg.norm(e, axis=1, keepdims=True)
                e = np.where(L > 1e-6, e / np.maximum(L, 1e-9), np.array([1.0, 0, 0])) * (w * 1.15 + 0.22)
                V = np.concatenate([P + e, P - e]) + [0, 0, w]
                m = len(P)
                F = [(i, i + m, i + 1) for i in range(m - 1)] + [(i + 1, i + m, i + m + 1) for i in range(m - 1)]
            else:
                V, F, closed = self._solid(p)
                V = (V @ p['R'].T + p['t']) @ self.turn.T
                F = np.array(F)
                nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
                ok = np.linalg.norm(nrm, axis=1) > 1e-6
                F, nrm = F[ok], nrm[ok]
                if closed:                                                                          # only what the camera sees
                    mid = V.mean(0)
                    flip = ((V[F].mean(1) - mid) * nrm).sum(1) < 0
                    F[flip], nrm[flip] = F[flip][:, ::-1], -nrm[flip]
                    F = F[nrm[:, 2] > 0.02 * np.linalg.norm(nrm, axis=1)]
            F = np.array(F)
            if not len(F):
                continue
            use, inv = np.unique(F, return_inverse=True)
            V_.append(V[use])
            F_.append(inv.reshape(-1, 3) + n)
            n += len(use)
        return np.concatenate(V_), np.concatenate(F_)

    def mesh(self, box, at, centre=None, roll=0.0, size=1.0, atlas=512.0):
        """centre, roll (degrees, on the screen), size: for a copy somewhere else"""
        V, F = self._all()
        q = (V[:, :2] - self.o) / self.half
        uv = np.stack([box[0] + (0.5 + 0.5 * q[:, 0]) * box[2], box[1] + (0.5 - 0.5 * q[:, 1]) * box[2]], 1) / atlas
        V = V * self.size * size @ ks.spin(0, 0, roll).T + (self.C if centre is None else np.asarray(centre, float))
        return mk.Mesh(ks.to_world(V, at), F, uv, np.tile([0.0, 0.0, 1.0], (len(V), 1)))


# ================================================================================================ light: cards, sheets, soft noise
def noise(q, period, octaves=3, seed=0):
    """soft solid noise, about -0.5 .. 0.5; q = points (..., 2 or 3)"""
    q = np.asarray(q, float)
    p = q.reshape(-1, q.shape[-1])
    if p.shape[1] == 2:
        p = np.c_[p, np.full(len(p), 0.37)]
    return nb.value(np.ascontiguousarray(p), float(period), octaves, seed).reshape(q.shape[:-1])


def sheet(P, box, at):
    """grid of points P[i, j] (camera axes); i runs along u, j along v of the box (x0, y0, x1, y1 in pixels of a 512 texture)"""
    P = np.asarray(P, float)
    n, m = P.shape[:2]
    e = 0.75
    u = np.linspace(box[0] + e, box[2] - e, n) / 512.0
    v = np.linspace(box[1] + e, box[3] - e, m) / 512.0
    uv = np.stack(np.meshgrid(u, v, indexing='ij'), -1).reshape(-1, 2)
    i, j = (g.ravel() for g in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij'))
    a = i * m + j
    f = np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
    return mk.Mesh(ks.to_world(P.reshape(-1, 3), at), f, uv, np.tile([0.0, 0.0, 1.0], (n * m, 1)))


def card(centre, w, h, box, at, e1=(1.0, 0.0, 0.0), e2=(0.0, 1.0, 0.0)):
    """one picture, e1 = its right, e2 = its up"""
    c, a, b = np.asarray(centre, float), np.asarray(e1, float) * w / 2, np.asarray(e2, float) * h / 2
    return sheet([[c - a + b, c - a - b], [c + a + b, c + a - b]], box, at)


def shrink(col, A, f, back):
    """colour and alpha painted f times too large -> RGBA; back = colour where there is nothing"""
    k, m = A.shape[0] // f, A.shape[1] // f
    A = np.clip(A, 0, 1)
    a = A.reshape(k, f, m, f).mean((1, 3))
    c = (np.clip(col, 0, 1) * A[..., None]).reshape(k, f, m, f, 3).mean((1, 3)) / np.maximum(a, 1e-3)[..., None]
    return np.dstack([np.where(a[..., None] > 0.004, c, C(back)), a])


def glow(name, meshes, emissive=1.0):
    return nifkit.Part('light', mk.merge(meshes), name + '.dds', kind='blend', double_sided=True, emissive=(emissive,) * 3)


def bleed(rgb, a, steps=6):
    """colours run on under the cut edge (mip levels and filtering would drag in black)"""
    rgb, w = rgb.copy(), (a > 0.35).astype(float)
    for _ in range(steps):
        s, t = np.zeros_like(rgb), np.zeros_like(w)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            s += np.roll(rgb * w[..., None], (dy, dx), (0, 1))
            t += np.roll(w, (dy, dx), (0, 1))
        new = (w == 0) & (t > 0)
        rgb[new] = s[new] / t[new][:, None]
        w[new] = 1.0
    return rgb


def assemble(name, crafts, at, emissive=0.05, tex=None, copies=()):
    """crafts = [(Craft, (x, y, size))]; copies = [(index of a craft, centre, roll, size)] = the same thing once more somewhere else.
    Returns (part, 512 texture HxWx4)."""
    tex = np.zeros((512, 512, 4)) if tex is None else tex
    ms = []
    for c, box in crafts:
        tex[box[1]:box[1] + box[2], box[0]:box[0] + box[2]] = c.render(box[2])
        ms.append(c.mesh(box, at))
    for i, centre, roll, size in copies:
        ms.append(crafts[i][0].mesh(crafts[i][1], at, centre, roll, size))
    return nifkit.Part('craft', mk.merge(ms), name + '.dds', kind='cutout_nb', double_sided=True, emissive=(emissive,) * 3), tex
