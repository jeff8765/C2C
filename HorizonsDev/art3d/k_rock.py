# -*- coding: utf-8 -*-
"""k_rock - helpers for the rock and pillar wonders (bear_lodge, zhangjiajie, cappadocia, bungle_bungle, tsingy,
torres_del_paine, chocolate_hills, twelve_apostles, ha_long_bay). Everything here works on the maps of sculpt.Land and
extras.Turned.

    u, k, w = joints(theta, n, seed)      n unequal columns round a body: u -1..1 across one, k its number, w its angle
    v, k, t = beds(z, thick, seed)        unequal layers up a body: v -1..1 across one, k its number, t its thickness
    dice(n, seed)[k]                      one random number 0..1 per column / layer
    at(L, x, y)                           height of the ground at a point
    card(...)                             a soft horizontal or camera-facing picture: mist, foam, shallows
    mist_image(...)                       a wide veil
    leaves(T, spacing, ...)               crowns of trees as relief + colour on the top of a turned body
"""
import math

import numpy as np

import meshkit as mk
import nifkit
import sculpt as sc
from sculpt import sstep, fbm, cells, lerp, tint

UP = np.array([0.0, 0.0, 1.0])
FLAT = 0.62                                   # normal z of ground that a texture from above serves well


def dice(n, seed=0):
    return np.random.default_rng(seed * 7919 + 13).random(n)


def _split(t, b, per):
    """interval number and place 0..1 of t in the sorted borders b, closed with period per"""
    n = len(b)
    k = np.searchsorted(b, t, side='right') - 1
    lo = np.where(k < 0, b[-1] - per, b[k])
    hi = np.where(k + 1 >= n, b[0] + per, b[(k + 1) % n])
    return k % n, (t - lo) / np.maximum(hi - lo, 1e-9), hi - lo


def joints(theta, n, seed=0, jitter=0.75):
    """n columns of unequal width round the circle: (u -1..1 across the column, its number, its width in radians)."""
    b = np.sort(((np.arange(n) + jitter * (dice(n, seed) - 0.5)) * 2 * np.pi / n) % (2 * np.pi))
    k, u, w = _split(np.mod(theta, 2 * np.pi), b, 2 * np.pi)
    return 2 * u - 1, k, w


def beds(z, thick, seed=0, jitter=0.75, n=64):
    """Layers of unequal thickness (mean `thick`): (v -1..1 across the layer from below, its number, its thickness)."""
    b = np.sort((np.arange(n) + jitter * (dice(n, seed + 50) - 0.5)) * thick)
    k, v, t = _split(np.mod(z, n * thick), b, n * thick)
    return 2 * v - 1, k, t


def at(L, x, y):
    n = L.n
    return float(L.H[int(np.clip((L.size / 2 - y) / L.dx, 0, n - 1)), int(np.clip((x + L.size / 2) / L.dx, 0, n - 1))])


def card(centre, w, h, face='flat', turn=0.0, nx=2, ny=2, uv=(0.0, 0.0, 1.0, 1.0)):
    """Picture of w x h units lying flat (face 'flat', v runs south) or facing the game's camera ('view')."""
    c, s = math.cos(turn), math.sin(turn)
    ex = np.array([c, s, 0.0])
    if face == 'flat':
        ey = np.array([-s, c, 0.0])
    else:
        ey = np.array([-s * math.sin(math.radians(50)), c * math.sin(math.radians(50)), math.cos(math.radians(50))])
    V, UV, F = [], [], []
    for i in range(ny + 1):
        for j in range(nx + 1):
            a, b = j / nx, i / ny
            V.append(np.asarray(centre, float) + ex * (a - 0.5) * w + ey * (0.5 - b) * h)
            UV.append((uv[0] + a * (uv[2] - uv[0]), uv[1] + b * (uv[3] - uv[1])))
    for i in range(ny):
        for j in range(nx):
            q = i * (nx + 1) + j
            F += [(q + nx + 1, q + nx + 2, q + 1), (q + nx + 1, q + 1, q)]
    return mk.Mesh(np.array(V), np.array(F), np.array(UV), np.tile(UP, (len(V), 1)))


def mist_image(n=256, seed=3, dens=1.0, light=(0.93, 0.96, 0.99)):
    """RGBA: two long torn veils in one picture (upper and lower half), soft on every side."""
    y, x = np.mgrid[0:n, 0:n] / float(n)
    out = np.zeros((n, n, 4))
    out[..., :3] = np.array(light)
    v = np.mod(y * 2, 1.0)
    s = seed + 40 * (y >= 0.5)
    a = np.zeros((n, n))
    for q in (seed, seed + 40):
        m = s == q
        wx, wy = x + 0.10 * fbm(x, v, 3.0, 4, q + 1), v + 0.22 * fbm(x, v, 2.2, 4, q + 2)
        body = sstep(1.0, 0.15, np.hypot((wx - 0.5) / 0.47, (wy - 0.5) / 0.36))
        wisps = 0.55 + 0.75 * fbm(wx * 1.0, wy * 0.6, 5.0, 5, q + 3)
        a = np.where(m, body * np.clip(wisps, 0, 1.2), a)
    edge = sstep(0.0, 0.22, x) * sstep(1.0, 0.78, x) * sstep(0.02, 0.32, v) * sstep(0.98, 0.68, v)
    out[..., 3] = np.clip(a * edge * dens, 0, 1)
    out[..., :3] *= (0.94 + 0.08 * fbm(x, y, 7.0, 4, seed + 9))[..., None]
    return np.clip(out, 0, 1)


def leaves(T, spacing=2.4, radius=1.5, height=1.6, seed=0, dark='#22381a', light='#5f8038', walls=None):
    """Crowns on a turned body: raises T.z (tops) and T.rad (walls); returns (colour, cover 0..1). walls = 0..1 map,
    1 where the surface is steep (there the crowns are laid out over angle and height)."""
    x, y = T.rad * np.cos(T.TH), T.rad * np.sin(T.TH)
    f1, f2, idd = cells(x, y, 1.0 / spacing, T.seed * 31 + seed, 1.0)
    if walls is not None:
        r0 = max(float(np.percentile(T.rad, 80)), 1.0)
        m = max(int(round(2 * np.pi * r0 / spacing)), 3)                       # whole number of cells round the body
        g1, g2, idg = cells(np.mod(T.TH / (2 * np.pi) * m, m), T.z / spacing, 1.0, T.seed * 31 + seed + 5, 0.8)
        f1, idd = np.where(walls > 0.5, g1, f1), np.where(walls > 0.5, idg, idd)
    rad = radius * (0.72 + 0.56 * ((idd * 7.13) % 1.0)) / spacing
    t = np.clip(1 - (f1 / rad) ** 2, 0, 1)
    h = np.sqrt(t) * height
    k = np.clip(0.20 + 0.45 * idd + 0.42 * t + 0.25 * T.ring(9, 0.10, 3, seed + 9), 0, 1)
    return lerp(dark, light, k), sstep(0.0, 0.25, t), h


def part(name, mesh, tex, kind='blend', alpha=1.0, emissive=(0.0, 0.0, 0.0), threshold=None):
    mesh.n = np.tile(UP, (len(mesh.v), 1))
    return nifkit.Part(name, mesh, tex, kind=kind, double_sided=True, alpha=alpha, emissive=emissive, threshold=threshold)


def calm(img, want=30.6):
    """The kit refuses a texture whose DXT1 copy differs too much from the original (under 30 dB): takes away just enough of
    the finest grain, and nothing when the picture is good as it is."""
    import texkit as tk
    from scipy import ndimage as ndi
    a = np.clip(img, 0, 1)
    soft = ndi.gaussian_filter(a, (0.8, 0.8, 0))
    for k in (0.0, 0.08, 0.16, 0.24, 0.34, 0.46, 0.6, 0.8):
        b = a * (1 - k) + soft * k
        u = tk._u8(np.concatenate([b, np.ones(b.shape[:2] + (1,))], -1))
        d = tk._decode_blocks(tk._encode_level(u, 'dxt1'), u.shape[1], u.shape[0], 'DXT1')[0]
        if 10 * math.log10(255.0 ** 2 / max(((u[..., :3].astype(float) - d[..., :3]) ** 2).mean(), 1e-9)) >= want:
            break
    return b


# ================================================================================================ rock seen from the camera
class Front(object):
    """Second texture for steep rock of a height map, projected along the game's fixed line of sight instead of from
    above: every wall that the player can see gets as many texels as flat ground (a plan texture smears on walls).

        f = Front(L, mask, light=dict(ambient=0.47, ...))      after L.H and L.D are final; mask = the rock, H x W
        P, N = f.P, f.N; f.see(map)                            positions, normals, any plan map at the texels of the picture
        f.paint(albedo)                                        albedo (tex, tex, 3) at those texels
        parts, tex = L.finish(NAME, col, ...)                  the same light is used again, not computed twice
        f.finish(parts, tex, NAME)                             moves the triangles inside the mask to the new texture
    What is hidden from the camera has no texels of its own and borrows those of the rock in front of it. The game's camera is
    a perspective one, so a wonder at the side of the screen shows a little of that; for bodies that stand free in the sea
    finish(..., cut=True) gives hidden walls the first colour that is visible above them instead (on land it does more harm
    than good: mist and undergrowth get holes)."""

    def __init__(self, L, mask, light=None, tex=512, pitch=50.0, pad=1.5, wall=0.0, crop=None, cap=None):
        """wall = extra light on steep faces: a sheer south wall gets only 0.6 of the light of open ground, and pale
        rock would look like slate; 0.3 lifts it to 0.75. crop = map of what the player can see at all (default: mask);
        the picture is cut to it. cap = most light a face may get (1.3): the rims of flat tops, half turned to the sun, else
        run into white lines."""
        from scipy import ndimage as ndi
        self.L, self.tex, self.mask = L, tex, np.asarray(mask) > 0.5
        self.si, self.co = math.sin(math.radians(pitch)), math.cos(math.radians(pitch))
        lit = L.light(L.H + L.D, **(light or {}))
        if wall:
            lit = lit * (1 + wall * np.clip(1.25 * (1 - sc.normals(L.H, L.dx, 0.8)[..., 2]), 0, 1))[..., None]
        if cap:
            m = lit.max(-1)
            lit = lit * (np.where(m > cap - 0.2, cap - 0.2 + 0.2 * np.tanh((m - cap + 0.2) / 0.2), m) / np.maximum(m, 1e-6))[..., None]
        self.lit = lit
        L.light = lambda *a, **k: lit
        n, dx = L.n, L.dx
        S = L.Y * self.si + L.H * self.co
        m = ndi.binary_dilation(self.mask, iterations=2) if crop is None else np.asarray(crop) > 0.5
        self.x0, self.x1 = float(L.X[m].min()) - pad, float(L.X[m].max()) + pad
        self.s0, self.s1 = float(S[m].min()) - pad, float(S[m].max()) + pad
        cx = (self.x0 + (np.arange(tex) + 0.5) / tex * (self.x1 - self.x0) + L.size / 2) / dx - 0.5       # columns of the height map
        v = self.s1 - (np.arange(tex) + 0.5) / tex * (self.s1 - self.s0)
        lo = np.clip(np.floor(cx).astype(int), 0, n - 2)
        w = np.clip(cx - lo, 0, 1)
        Hx = L.H[:, lo] * (1 - w) + L.H[:, lo + 1] * w
        y = L.Y[:, 0][::-1]                                                                              # from the south
        s = y[:, None] * self.si + Hx[::-1] * self.co
        run = np.maximum.accumulate(s, axis=0) + 1e-7 * np.arange(n)[:, None]
        q = np.empty((tex, tex))
        idx = np.arange(n, dtype=np.float64)
        d = 0.9                                                                                          # crests keep their colour a little beyond the edge
        hid = s < run - 1e-3                                                                             # hidden behind something nearer
        first = hid & ~np.vstack([np.zeros((1, tex), bool), hid[:-1]])
        top = np.maximum.accumulate(np.where(first, np.arange(n)[:, None] - 1, -1), axis=0)              # the last crest before a row
        for j in range(tex):
            a = np.interp(v, run[:, j], idx)
            k = top[np.clip(np.ceil(a).astype(int), 0, n - 1), j]
            q[:, j] = np.where((k >= 0) & (v - s[np.maximum(k, 0), j] < d) & (a - k > 2.0 / dx), np.maximum(k - 0.45 / dx, 0), a)      # (just before it turns away)
        R = np.maximum.accumulate((L.Y * self.si + L.H * self.co)[::-1], axis=0)[::-1]                    # highest line of sight in front of every point
        k = max(int(1.2 / dx), 1)
        self.front = np.vstack([R[k:], np.repeat(R[-1:], k, 0)])
        self.front2 = ndi.maximum_filter1d(self.front, 2 * int(1.8 / dx) + 1, axis=1)
        self.row, self.colm = (n - 1) - q, np.broadcast_to(cx, (tex, tex))
        self._nd = ndi
        X = self.see(L.X)
        self.P = np.stack([X, self.see(L.Y), self.see(L.H)], -1)
        N = self.see(sc.normals(L.H + L.D, dx, 0.5))
        self.N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)

    def see(self, a):
        a = np.asarray(a, np.float64)
        if a.ndim == 3:
            return np.stack([self.see(a[..., k]) for k in range(a.shape[2])], -1)
        return self._nd.map_coordinates(a, [self.row, self.colm], order=1, mode='nearest')

    def photo(self, name, size=60.0, seed=0, sharp=4.0):
        import photos
        return photos.sample(name, self.P, self.N, size, seed + self.L.seed, False, sharp)

    def noise3(self, period, octaves=4, seed=0, mode=0, flat=1.0):
        """3D noise on the rock; flat > 1 = layers, < 1 = streaks that run down."""
        return sc.fbm3(self.P, (1.0 / period, 1.0 / period, flat / period), octaves, self.L.seed * 13 + seed, mode=mode)

    def crowns(self, spacing=2.2, radius=1.5, seed=0, dark='#22401c', light='#7ba348', depth=0.55):
        """Trees as the camera sees them, for steep rock: (colour, cover). Laid out in the picture, so they stay round on
        walls; lit from the right and above like everything else."""
        s = self.P[..., 1] * self.si + self.P[..., 2] * self.co
        x = self.P[..., 0]
        x, s = x + 0.5 * sc.fbm(x, s, 0.33, 3, seed + 5), s + 0.5 * sc.fbm(x, s, 0.33, 3, seed + 6)
        hs, cs, ks = [], [], []
        for q, (sp, r) in enumerate(((spacing, radius), (0.74 * spacing, 0.78 * radius))):
            f1, _, idd = cells(x / sp + 3.7 * q, s / (0.86 * sp), 1.0, seed + 31 * q, 1.0)
            t = np.clip(1 - (f1 * sp / (r * (0.75 + 0.5 * ((idd * 7.13) % 1.0)))) ** 2, 0, 1)
            hs.append(np.sqrt(t) * (r + 0.35 * r * idd)), cs.append(sstep(0.0, 0.22, t)), ks.append(idd)
        top = hs[1] > hs[0]
        h, k = np.maximum(*hs), np.where(top, ks[1], ks[0])
        px = (self.x1 - self.x0) / self.tex
        gy, gx = np.gradient(self._nd.gaussian_filter(h, 0.6), px)
        nr = np.sqrt(1 + gx * gx + gy * gy)                                    # sun and sky in the camera's frame (right, up, towards it)
        lit = 0.62 * np.clip((0.86 - 0.51 * gx + 0.06 * gy) / nr, 0, 1) + 0.42 * np.clip((0.77 + 0.64 * gy) / nr, 0, 1)
        speck = sc.fbm(x, s, 0.9, 3, seed + 7)                                                  # leaves, not moss
        lit = np.clip(0.56 + (lit - 0.72) * (1.0 + 1.6 * depth) + 0.42 * (k - 0.5) + 0.42 * speck - 0.42 * sstep(0.45, 0.15, h / radius), 0, 1)
        return lerp(dark, light, lit), np.maximum(*cs)

    def veil(self, x, s, a, b, seed=0, wisp=0.6):
        """0..1 patch of mist in the picture, centred on the place that the ground point (x, s / sin 50) has there; half
        axes a, b in units. Multiply it by a function of the height, so that pillars rise out of it."""
        u, v = self.P[..., 0], self._s()
        wu = u + 0.22 * a * sc.fbm(u, v, 1.6 / a, 4, seed + 1)
        wv = v + 0.55 * b * sc.fbm(u, v, 1.6 / a, 4, seed + 2)
        body = sstep(1.0, 0.0, np.hypot((wu - x) / a, (wv - s) / b))
        return np.clip(body * (1 - wisp * (0.5 - 0.9 * sc.fbm(wu * 0.6, wv, 1 / 7.0, 5, seed + 3))), 0, 1)

    def _s(self):
        return self.s1 - (np.arange(self.tex) + 0.5)[:, None] / self.tex * (self.s1 - self.s0) * np.ones((1, self.tex))

    def paint(self, albedo, sharpen=0.35, over=None, floor=None):
        """over = (colour, alpha): laid over the lit picture, for mist and spray. floor = height below which nothing is ever
        seen (the sea bed): its texels take the colour of the nearest rock, or it would shine through at every crest"""
        img = np.clip(albedo, 0, 1) * self.see(self.lit)
        if sharpen:
            img = img + sharpen * (img - self._nd.gaussian_filter(img, (1.2, 1.2, 0)))
        self.img = sc.shoulder(np.clip(img, 0, None))
        if over is not None:
            self.img = lerp(self.img, over[0], over[1])
        if floor is not None:
            i, j = self._nd.distance_transform_edt(self.P[..., 2] < floor, return_distances=False, return_indices=True)
            self.img = self.img[i, j]

    def _ahead(self, P, a=None):
        """highest line of sight in front of the points P"""
        L, a = self.L, self.front if a is None else a
        return a[np.clip(((L.size / 2 - P[..., 1]) / L.dx).astype(int), 0, L.n - 1), np.clip(((P[..., 0] + L.size / 2) / L.dx).astype(int), 0, L.n - 1)]

    def _cut(self, v, uv, f, plan, deep=-0.3):
        """Cuts the triangles that face the camera and vanish behind something exactly there: the visible part keeps its
        picture, the hidden part can get another. plan: flat ground has a texture from above and is not cut. Returns v, uv, f,
        number of the old triangle, hidden vertices, number of the first new vertex."""
        s = lambda P: P[..., 1] * self.si + P[..., 2] * self.co
        hid = self._ahead(v) - s(v) > deep
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        ln = np.maximum(np.linalg.norm(n, axis=1), 1e-9)
        faces = (n[:, 2] * self.si - n[:, 1] * self.co) > 0.04 * ln
        if plan:
            faces &= np.abs(n[:, 2]) <= FLAT * ln
        N, cut = len(v), {}
        for t in np.nonzero(faces & (hid[f].sum(1) % 3 > 0))[0]:
            for k in range(3):
                a, b = int(f[t, k]), int(f[t, (k + 1) % 3])
                if hid[a] != hid[b]:
                    cut[(b, a) if hid[a] else (a, b)] = -1                                   # (visible, hidden)
        if not cut:
            return v, uv, f, np.arange(len(f)), hid, N
        E = np.array(list(cut))
        t = np.linspace(0, 1, 41)[None, :, None]
        P = v[E[:, 0]][:, None] * (1 - t) + v[E[:, 1]][:, None] * t
        gone = self._ahead(P) - s(P) > -0.5
        gone[:, 0], gone[:, -1] = False, True
        keep = np.cumprod(gone[:, ::-1], axis=1).sum(1)                                      # hidden to the very end from here on
        w = np.clip(1 - keep / 40.0, 0.03, 0.97)[:, None]
        v = np.concatenate([v, v[E[:, 0]] * (1 - w) + v[E[:, 1]] * w])
        uv = np.concatenate([uv, uv[E[:, 0]] * (1 - w) + uv[E[:, 1]] * w])
        for i, e in enumerate(map(tuple, E.tolist())):
            cut[e] = N + i
        F, own = [], []
        for t, (a, b, c) in enumerate(f.tolist()):
            m = [cut.get((p, q) if not hid[p] else (q, p), -1) if hid[p] != hid[q] else -1 for p, q in ((a, b), (b, c), (c, a))]
            k = sum(x >= 0 for x in m)
            if k == 0:
                T = [(a, b, c)]
            elif k == 1:
                while m[0] < 0:
                    (a, b, c), m = (b, c, a), m[1:] + m[:1]
                T = [(a, m[0], c), (m[0], b, c)]
            else:
                while m[1] >= 0:                                                              # the uncut edge is b - c, a stands alone
                    (a, b, c), m = (b, c, a), m[1:] + m[:1]
                T = [(a, m[0], m[2]), (m[0], b, c), (m[0], c, m[2])]
            F += T
            own += [t] * len(T)
        return v, uv, np.array(F), np.array(own), np.concatenate([hid, np.zeros(len(E), bool)]), N

    def finish(self, parts, tex, name, tag='rock', cut=False):
        L, out = self.L, []
        for p in parts:
            if p.name != 'core':
                out.append(p)
                continue
            c = np.clip(((p.v[:, 0] + L.size / 2) / L.dx).astype(int), 0, L.n - 1)
            r = np.clip(((L.size / 2 - p.v[:, 1]) / L.dx).astype(int), 0, L.n - 1)
            on = self.mask[r, c][p.f].all(1)
            if cut:
                v_, uv_, f_, own, hid, new = self._cut(p.v, p.uv, p.f, bool(p.texture))
                p = nifkit.Part(p.name, mk.Mesh(v_, f_, uv_, np.tile(UP, (len(v_), 1))), p.texture, kind=p.kind)
                on = on[own]
            else:
                hid, new = np.zeros(len(p.v), bool), len(p.v)
            sv = p.v[:, 1] * self.si + p.v[:, 2] * self.co
            sv = np.where(hid, np.clip(self._ahead(p.v, self.front2) + 1.7, sv, self.s1 - 0.5), sv)          # 1.7: a crest colours the first unit beyond it
            sv[new:] = np.maximum(sv[new:], np.minimum(self._ahead(p.v[new:]) + 1.5, sv[new:] + 1.5))
            if cut and p.texture:
                a, b, d = p.v[p.f[:, 0]], p.v[p.f[:, 1]], p.v[p.f[:, 2]]
                m = np.cross(b - a, d - a)
                q = (a + b + d) / 3
                lost = hid[p.f].any(1) | (self._ahead(q) > q[:, 1] * self.si + q[:, 2] * self.co + 0.8)
                on &= ~(lost & (np.abs(m[:, 2]) > FLAT * np.maximum(np.linalg.norm(m, axis=1), 1e-9)))           # flat ground that is partly hidden: plan texture
            for sel, view in ((~on, False), (on, True)):
                if not sel.any():
                    continue
                idx, inv = np.unique(p.f[sel].ravel(), return_inverse=True)
                v, uv = p.v[idx], p.uv[idx]
                if view:
                    uv = np.stack([(v[:, 0] - self.x0) / (self.x1 - self.x0), (self.s1 - sv[idx]) / (self.s1 - self.s0)], 1)
                m = mk.Mesh(v, inv.reshape(-1, 3), uv, np.tile(UP, (len(v), 1)))
                out.append(nifkit.Part(tag if view else 'core', m, name + '_b.dds' if view else p.texture, kind='opaque'))
        parts[:] = out
        tex[name + '_b.dds'] = (calm(self.img) if self.L.n >= 700 else np.clip(self.img, 0, 1), 'dxt1')


# ================================================================================================ meshes that keep given edges
def _rings(rings, m, dx, step):
    """adds the outlines of the map m to rings: [pixels of the outline in order, places of the mesh points on it]"""
    import cv2
    for c in cv2.findContours(np.asarray(m).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        c = c[:, 0, :].astype(np.int64)
        if len(c) * dx > 6:
            rings.append([c, sorted(set(np.linspace(0, len(c), max(6, int(len(c) * dx / step)), endpoint=False).astype(int).tolist()))])


def _fit(H, W, lab, P, rings, nvert):
    """Points (col, row) and triangles over the patches lab > 0 of the height map H, like sculpt.fit, but every ring stays
    an edge of the mesh (points are added on it until it does) and no triangle joins two patches."""
    from scipy.spatial import Delaunay
    if rings:
        P = np.concatenate([P.reshape(-1, 2)] + [c[i] for c, i in rings]).astype(np.int64)
    P = np.unique(P, axis=0)
    used = np.zeros(H.shape, np.uint8)
    used[P[:, 1], P[:, 0]] = 1

    def split(T):
        num = np.full(H.shape, -1, np.int64)
        num[P[:, 1], P[:, 0]] = np.arange(len(P))
        N = len(P)
        e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1)
        have = set((e[:, 0] * N + e[:, 1]).tolist())
        new = []
        for r in rings:
            c, i = r
            for a, b in zip(i, i[1:] + [i[0] + len(c)]):
                p, q = c[a], c[b % len(c)]
                x, y = sorted((int(num[p[1], p[0]]), int(num[q[1], q[0]])))
                if b - a > 3 and x * N + y not in have:
                    m = ((a + b) // 2) % len(c)
                    if not used[c[m][1], c[m][0]]:
                        new.append((r, m))
        for r, m in new:
            r[1] = sorted(set(r[1] + [m]))
            used[r[0][m][1], r[0][m][0]] = 1
        return np.unique(np.array([r[0][m] for r, m in new]), axis=0) if new else None
    late = 0
    while True:
        T = Delaunay(P.astype(np.float64)).simplices.astype(np.int64)
        add = split(T) if rings and late < 5 else None
        if add is not None:
            P = np.vstack([P, add])
            late += len(P) >= nvert
            continue
        c, r = P[T, 0].mean(1).round().astype(int), P[T, 1].mean(1).round().astype(int)
        own = lab[P[:, 1], P[:, 0]][T]
        T = T[(lab[r, c] > 0) & (own == own[:, :1]).all(1)]
        if len(P) >= nvert:
            break
        e, ei, ej = sc._fit_err(P[:, 0].astype(np.float64), P[:, 1].astype(np.float64), H[P[:, 1], P[:, 0]], T, H, W, used)
        m = min(nvert - len(P), max(60, len(P) // 3))
        pick = np.argsort(-e)[:m]
        pick = pick[e[pick] > 1e-3]
        new = np.unique(np.stack([ej[pick], ei[pick]], 1), axis=0).astype(np.int64)
        new = new[(used[new[:, 1], new[:, 0]] == 0) & (lab[new[:, 1], new[:, 0]] > 0)]
        if not len(new):
            break
        used[new[:, 1], new[:, 0]] = 1
        P = np.vstack([P, new])
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    return P, np.where((s > 0)[:, None], T[:, ::-1], T)[np.abs(s) > 0]


class rims(object):
    """with kr.rims(L, [map, ...], step=5): parts, tex = L.finish(...)      the outlines of the maps (0/1), for instance the
    flat tops and the feet of pillars, become edges of the mesh, so sheer walls stay clean."""

    def __init__(self, L, maps, step=5.0):
        self.L, self.maps, self.step = L, maps, step

    def __enter__(self):
        self.old = sc.fit

        def fit(H, mask, nvert, weight=None, coarse=13):
            n = H.shape[0]
            rings = []
            g = np.linspace(0, n - 1, coarse).round().astype(int)
            P = np.array([(j, i) for i in g for j in g if mask[i, j]], np.int64)
            _rings(rings, mask, self.L.dx, 6.5)
            for m in self.maps:
                _rings(rings, (np.asarray(m) > 0.5) & mask, self.L.dx, self.step)
            W = np.ones(H.shape) if weight is None else np.ascontiguousarray(weight).astype(np.float64)
            return _fit(np.ascontiguousarray(H).astype(np.float64), W, mask.astype(np.int64), P, rings, nvert)
        sc.fit = fit
        return self

    def __exit__(self, *a):
        sc.fit = self.old


def rock_mesh(L, nvert=1500, floor=-13.0, drop=-7.5, step=5.5, sigma=0.4, rims=(), weight=None, water=2.2):
    """[Part 'core'] of free-standing rocks: every patch of L.H above `floor` gets an outline of its own, so there are no
    webs between neighbours; triangles wholly below `drop` (hidden by the game's water) are left out. rims = maps
    (0/1) whose outlines must become edges of the mesh, for instance the flat top of a stack; the contour at height
    `water` always is one, or the rocks would meet the sea in teeth. For Front.finish."""
    from scipy import ndimage as ndi
    H, dx = np.ascontiguousarray(L.H).astype(np.float64), L.dx
    lab, k = ndi.label(H > floor)
    area = ndi.sum(np.ones(H.shape), lab, np.arange(1, k + 1)) * dx * dx
    lab[np.isin(lab, 1 + np.nonzero(area < 5.0)[0])] = 0
    Hf = ndi.gaussian_filter(H, sigma / dx)
    Hf = np.where(np.abs(H - Hf) > 2.5, H, Hf)
    W = np.ascontiguousarray(np.clip(sc.normals(H, dx, 1.0)[..., 2], 0.15, 1) ** 0.8 * (1 if weight is None else weight))
    rings = []
    for q in np.unique(lab[lab > 0]):
        _rings(rings, lab == q, dx, step)
    for m, k in [(H > water, 0.70)] + [(np.asarray(m) > 0.5, 0.75) for m in rims]:
        _rings(rings, m & (lab > 0), dx, k * step)
    P, T = _fit(Hf, W, lab.astype(np.int64), np.empty((0, 2), np.int64), rings, nvert)
    z = Hf[P[:, 1], P[:, 0]]
    T = T[z[T].max(1) > drop]
    V = np.stack([-L.size / 2 + (P[:, 0] + 0.5) * dx, L.size / 2 - (P[:, 1] + 0.5) * dx, z], 1)
    idx, inv = np.unique(T.ravel(), return_inverse=True)
    m = mk.Mesh(V[idx], inv.reshape(-1, 3), np.zeros((len(idx), 2)), np.tile(UP, (len(idx), 1)))
    return [nifkit.Part('core', m, '', kind='opaque')]


# ================================================================================================ sea drafts
SEA = -5.8                                    # height of the game's water surface (opaque) against the model's origin


def fake_sea(parts, tex):
    """DRAFTS ONLY: shows a sea wonder as the game does - the previewer's own water is half transparent and too high.
    Lifts the model by 5.8 and lays an opaque piece of the game's water just above the previewer's."""
    import terrains
    w = terrains.water_plane()
    img = np.clip(np.asarray(w['img'], np.float64)[..., :3], 0, 1)
    img = np.clip(0.52 * img + 0.48 * np.array([0.17, 0.30, 0.52]), 0, 1)
    for p in parts:
        p.v[:, 2] -= SEA
    m = card((0, 0, 0.12), 1500, 1500, 'flat', nx=1, ny=1, uv=(0, 0, 1500.0 / w['repeat_units'], 1500.0 / w['repeat_units']))
    parts.append(nifkit.Part('sea', m, 'draft_sea.dds', kind='opaque'))
    tex['draft_sea.dds'] = (img, 'dxt1')
    return parts, tex


# ================================================================================================ faceted rock
def tower(X, Y, centre, zref, faces, summit):
    """Height map of a sheer rock tower with flat faces: faces = [(angle in degrees of the outward normal, distance from
    the centre at height zref, slope rise / run)], summit = [(angle, height above the centre, slope)]. The lowest plane
    wins, so the edges between the faces are sharp. Warp X, Y a little for flutes."""
    x, y = X - centre[0], Y - centre[1]
    z = np.full(X.shape, 1e9)
    for a, d, s in faces:
        a = math.radians(a)
        z = np.minimum(z, zref + s * (d - x * math.cos(a) - y * math.sin(a)))
    for a, h, s in summit:
        a = math.radians(a)
        z = np.minimum(z, h - s * (x * math.cos(a) + y * math.sin(a)))
    return z


def block(L, H, x, y, a, b, turn, top, seed, base=0.0, steep=(14.0, 34.0), tilt=0.10, zref=0.55, wx=None, wy=None, sides=(5, 8), cut=(0.84, 1.08)):
    """Raises H (in place) by one sheer block of jointed rock: 5 to 7 flat faces in the plan of an ellipse (half axes a, b at
    the height zref between base and top), a flat top that dips a little. Returns (window, height map of the block there)."""
    rng = np.random.default_rng(seed)
    m, q0 = int(rng.integers(*sides)), math.radians(turn)
    ang = q0 + (np.arange(m) + 0.55 * (rng.random(m) - 0.5)) * 2 * np.pi / m
    d = 1.0 / np.sqrt((np.cos(ang - q0) / a) ** 2 + (np.sin(ang - q0) / b) ** 2) * rng.uniform(*cut, size=m)
    lean = rng.uniform(*steep, size=m)
    lean[rng.integers(0, m)] *= 0.5                                              # one side is not so sheer
    q = rng.uniform(0, 360)
    summit = [(q, top, tilt * rng.uniform(0.3, 1.2)), (q + 140, top + 0.05 * a, 0.22), (q + 230, top + 0.08 * a, 0.30)]
    R = 1.35 * max(a, b) + zref * (top - base) / (0.5 * steep[0]) + 3
    i0, i1 = [int(np.clip((L.size / 2 - v) / L.dx, 0, L.n)) for v in (y + R, y - R)]
    j0, j1 = [int(np.clip((v + L.size / 2) / L.dx, 0, L.n)) for v in (x - R, x + R)]
    w = (slice(i0, i1), slice(j0, j1))
    T = tower((L.X if wx is None else wx)[w], (L.Y if wy is None else wy)[w], (x, y), base + zref * (top - base), [(math.degrees(u), v, c) for u, v, c in zip(ang, d, lean)], summit)
    H[w] = np.maximum(H[w], T)
    return w, T


# ================================================================================================ sea: surf, shallows, shadows
class Decal(object):
    """Flat blended picture on the sea, 512 x 512 over the plot (north up, like every map of a Land): layers are laid
    over each other, part() returns a sheet at height z without its empty squares."""

    def __init__(self, L):
        self.L = L
        self.rgb, self.a = np.zeros(L.X.shape + (3,)), np.zeros(L.X.shape)

    def over(self, colour, alpha):
        c = sc.C(colour) if isinstance(colour, (str, tuple)) else np.asarray(colour, np.float64)
        a = np.clip(alpha, 0, 1)
        out = a + self.a * (1 - a)
        self.rgb = (c * a[..., None] + self.rgb * (self.a * (1 - a))[..., None]) / np.maximum(out, 1e-6)[..., None]
        self.a = out

    def part(self, tex, name, z=1.4, grid=12, n=512, tag='sea', emissive=(0.0, 0.0, 0.0)):
        from scipy import ndimage as ndi
        L = self.L
        edge = sstep(L.size / 2 - 1, L.size / 2 - 9, np.maximum(np.abs(L.X), np.abs(L.Y)))
        a = self.a * edge
        soft = ndi.gaussian_filter(a, 3.0)[..., None] + 1e-4                                       # colour of the nearest foam under the clear parts
        fill = np.stack([ndi.gaussian_filter(self.rgb[..., k] * a, 3.0) for k in range(3)], -1) / soft
        rgb = np.where(a[..., None] > 0.02, self.rgb, np.where(soft > 2e-4, fill, 0.5))
        tex[name] = (sc.resize(np.concatenate([rgb, a[..., None]], -1), n), 'dxt5')
        m = card((0, 0, z), L.size, L.size, 'flat', nx=grid, ny=grid)
        q = L.n // grid
        keep = []
        for i in range(grid):
            for j in range(grid):
                if a[max(i * q - 2, 0):(i + 1) * q + 2, max(j * q - 2, 0):(j + 1) * q + 2].max() > 0.02:
                    k = 2 * (i * grid + j)
                    keep += [k, k + 1]
        f = m.f[keep]
        idx, inv = np.unique(f.ravel(), return_inverse=True)
        return part(tag, mk.Mesh(m.v[idx], inv.reshape(-1, 3), m.uv[idx], None), name, kind='blend', emissive=emissive)


def lace(L, size=3.4, seed=0, thin=0.16):
    """0..1 net of foam: ragged cells with thin white walls"""
    x, y = L.X + 1.3 * L.noise(3.0 * size, 3, 601 + seed), L.Y + 1.3 * L.noise(3.0 * size, 3, 602 + seed)
    f1, f2, _ = cells(x / size, y / size, 1.0, 603 + seed, 1.0)
    g1, g2, _ = cells(x / (0.52 * size), y / (0.52 * size), 1.0, 604 + seed, 1.0)
    return np.maximum(sstep(thin, 0.03, f2 - f1), 0.75 * sstep(thin, 0.03, g2 - g1))


def surf(L, d, width=8.0, seed=0, face=None):
    """0..1 white water round rocks: d = distance (units) from the foot; dense at the rock, a torn net further out.
    face 0..1 = where the swell comes in (wider there)."""
    w = width * (0.75 if face is None else 0.45 + 0.75 * face) * (1 + 0.55 * L.noise(11, 3, 611 + seed))
    t = d / np.maximum(w, 0.5)
    q = 1.05 - 1.15 * t + 0.62 * L.noise(5.0, 5, 612 + seed)                                            # torn sheets of foam ...
    f1, _, idd = cells(L.X + 0.6 * L.noise(3, 3, 616 + seed), L.Y + 0.6 * L.noise(3, 3, 617 + seed), 1 / 2.1, 618 + seed, 1.0)
    hole = sstep(0.50, 0.28, f1) * (idd > 0.30) * sstep(0.12, 0.55, t)                                  # ... with holes in them, more of them further out
    sheet = sstep(0.42, 0.72, q) * (1 - 0.85 * hole)
    net = sstep(1.05, 0.35, t + 0.25 * L.noise(8, 4, 613 + seed)) * lace(L, 3.4, seed, 0.20) * sstep(-0.35, 0.30, L.noise(6, 3, 614 + seed))
    return np.clip(np.maximum(sheet * (0.88 + 0.22 * L.noise(1.6, 3, 615 + seed)), 0.55 * net) * sstep(1.25, 0.9, t), 0, 1)
