# -*- coding: utf-8 -*-
"""extras - things that stand on or rise from a sculpted landmark: plumes, foliage cards, turned bodies.

    plume(...)      steam, smoke, geyser jets: a soft ribbon that faces the game's camera (it always looks north,
                    about 50 degrees down), kind 'blend'
    Turned(...)     a body of revolution with free relief (pillars, towers, trunks, comets): the surface is a dense
                    image over (angle, way up the profile), so walls get as much texture as tops; same baked light
    Atlas(...)      packs the pictures of several turned bodies into one texture
All parts carry normals that point straight up (see sculpt.py: the light is in the texture).
"""
import math

import numpy as np
from scipy import ndimage as ndi

import meshkit as mk
import nifkit
import sculpt as sc

UP = np.array([0.0, 0.0, 1.0])
VIEW = np.array([0.0, -math.cos(math.radians(50)), math.sin(math.radians(50))])     # towards the camera


def _up(v, f, uv):
    return mk.Mesh(v, f, uv, np.tile(UP, (len(v), 1)))


# ================================================================================================ plumes
def plume_image(kind='steam', n=256, seed=1, dens=1.0):
    """RGBA picture: v = 0 at the top end of the plume, 1 at its mouth."""
    y, x = np.mgrid[0:n, 0:n] / float(n)
    t = 1 - y                                                     # 0 at the mouth .. 1 at the end
    u = (x - 0.5) * 2
    wx = u + 0.30 * sc.fbm(x, y, 3.0, 4, seed) * (0.25 + t)
    wy = y + 0.10 * sc.fbm(x, y, 4.0, 4, seed + 9)
    body = {'steam': 0.30 + 0.60 * t, 'smoke': 0.34 + 0.56 * t, 'jet': 0.20 + 0.42 * t ** 1.4, 'dust': 0.40 + 0.45 * t}[kind]
    b = sc.billow(wx * 0.5, wy * 1.15, 4.5, 5, seed + 3) * 0.5 + 0.5
    prof = np.clip(1 - (np.abs(wx) / body) ** 2, 0, 1)
    a = prof ** 0.8 * (0.35 + 0.95 * b) * sc.sstep(0.0, 0.06, t) * sc.sstep(1.0, 0.45 if kind != 'jet' else 0.6, t)
    a = np.clip(a * dens * (1.15 - 0.45 * t), 0, 1)
    a = a * sc.sstep(1.0, 0.82, np.abs(u))
    h = ndi.gaussian_filter(prof * (0.5 + b), n / 90.0)          # light the puffs from the right and above
    gy, gx = np.gradient(h * 34 * n / 256.0)
    lit = np.clip(0.80 - 0.42 * gx + 0.30 * gy, 0.45, 1.12)
    base = {'steam': (0.97, 0.98, 1.0), 'smoke': (0.50, 0.48, 0.47), 'jet': (0.93, 0.97, 1.0), 'dust': (0.42, 0.36, 0.36)}[kind]
    rgb = np.clip(lit[..., None] * np.array(base), 0, 1)
    return np.concatenate([rgb, a[..., None]], -1)


def ribbon(pts, width, k=1.0, face=VIEW):
    """Strip along pts (K,3), width (K,) units, turned towards the camera. uv: u across, v = 1 at the first point."""
    P = np.asarray(pts, np.float64)
    w = np.broadcast_to(np.asarray(width, np.float64), (len(P),))
    d = np.gradient(P, axis=0)
    s = np.cross(d, face)
    s /= np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
    if s[:, 0].sum() < 0:
        s = -s
    a, b = P - s * w[:, None] / 2, P + s * w[:, None] / 2
    q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = 1 - q / q[-1]
    v = np.empty((2 * len(P), 3))
    v[0::2], v[1::2] = a, b
    uv = np.empty((2 * len(P), 2))
    uv[0::2] = np.stack([np.zeros(len(P)), q], 1)
    uv[1::2] = np.stack([np.ones(len(P)), q], 1)
    f = []
    for i in range(len(P) - 1):
        f += [(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)]
    return _up(v, np.array(f), uv)


def plume(name, tex, start, rise=60.0, drift=(18.0, 10.0), width=(6.0, 34.0), n=9, bend=1.6, alpha=1.0, power=0.8):
    """Part: a plume that leaves `start`, climbs `rise` units and leans to `drift` (x, y)."""
    t = np.linspace(0, 1, n)
    p = np.stack([start[0] + drift[0] * t ** bend, start[1] + drift[1] * t ** bend, start[2] + rise * t], 1)
    w = width[0] + (width[1] - width[0]) * t ** power
    return nifkit.Part(name, ribbon(p, w), tex, kind='blend', double_sided=True, alpha=alpha)


# ================================================================================================ turned bodies
class Turned(object):
    """Surface P(angle, s): s = 0 at the foot, 1 at the top centre.
        T = Turned(w=512, h=256, profile=[(r, z), ...])      profile from foot to the axis (last r = 0)
        T.rad = T.rad * (1 + relief)                         free relief on the radius (h, w)
        T.build(centre=(x, y, 0), lean=(dx, dy))             fills T.P, T.N, T.dens
    Row 0 of every map is the TOP (s = 1), column 0 looks east and angles run counter-clockwise."""

    def __init__(self, profile, w=384, h=256, seed=1, smooth=True):
        self.w, self.h, self.seed = w, h, seed
        pr = np.asarray(profile, np.float64)
        L = np.r_[0, np.cumsum(np.hypot(np.diff(pr[:, 0]), np.diff(pr[:, 1])))]
        self.length = L[-1]
        s = (1 - (np.arange(h) + 0.5) / h) * L[-1]
        self.r0, self.z0 = np.interp(s, L, pr[:, 0]), np.interp(s, L, pr[:, 1])
        if smooth:
            self.r0, self.z0 = ndi.gaussian_filter1d(self.r0, h / 90.0, mode='nearest'), ndi.gaussian_filter1d(self.z0, h / 90.0, mode='nearest')
        self.S = np.repeat((s / L[-1])[:, None], w, 1)
        th = (np.arange(w) + 0.5) / w * 2 * np.pi
        self.TH = np.repeat(th[None, :], h, 0)
        self.rad = np.repeat(self.r0[:, None], w, 1)
        self.z = np.repeat(self.z0[:, None], w, 1)
        self.colour = None

    def ring(self, k_ang, k_z, octaves=4, seed=0, mode=0):
        """Noise that closes around the body: k_ang features around, k_z features per unit of height."""
        q = np.stack([np.cos(self.TH) * k_ang / 6.28, np.sin(self.TH) * k_ang / 6.28, self.z * k_z], -1)
        return sc.fbm3(q, 1.0, octaves, self.seed * 17 + seed, mode=mode)

    def flat(self, period, octaves=4, seed=0):
        """Noise seen from above (-1..1): for tops, where ring() would run together into a star."""
        return sc.fbm(self.rad * np.cos(self.TH), self.rad * np.sin(self.TH), 1.0 / period, octaves, self.seed * 17 + seed)

    def plan(self, a=1.0, b=1.0, p=4.0, turn=0.0):
        """Give the round body another ground plan: half axes a, b (times the profile's radius), p = 2 ellipse .. 6 block,
        turned by `turn` radians."""
        c, s = np.abs(np.cos(self.TH - turn)) / a, np.abs(np.sin(self.TH - turn)) / b
        self.rad = self.rad * (c ** p + s ** p + 1e-9) ** (-1.0 / p)
        return self

    def build(self, centre=(0, 0, 0), lean=(0, 0), squash=(1.0, 1.0)):
        self.centre, self.squash = centre, squash
        x = self.rad * np.cos(self.TH) * squash[0]
        y = self.rad * np.sin(self.TH) * squash[1]
        zt = max(self.z.max(), 1e-6)
        self.P = np.stack([centre[0] + x + lean[0] * (self.z / zt) ** 1.5, centre[1] + y + lean[1] * (self.z / zt) ** 1.5, centre[2] + self.z], -1)
        pu = np.roll(self.P, -1, 1) - np.roll(self.P, 1, 1)
        pv = np.empty_like(self.P)
        pv[1:-1] = self.P[:-2] - self.P[2:]                       # towards the top
        pv[0], pv[-1] = self.P[0] - self.P[1], self.P[-2] - self.P[-1]
        N = np.cross(pu, pv)
        ln = np.linalg.norm(N, axis=-1, keepdims=True)
        self.N = np.where(ln > 1e-9, N / np.maximum(ln, 1e-9), UP)
        return self

    def stamp(self, L, shrink=0.93):
        """Height map of the body on the grid of a Land (-1e9 outside it), a little slimmer than the body itself."""
        dx, dy = (L.X - self.centre[0]) / self.squash[0] / shrink, (L.Y - self.centre[1]) / self.squash[1] / shrink
        r = np.hypot(dx, dy)
        out = np.full(r.shape, -1e9)
        sel = r < self.rad.max()
        j = ((np.arctan2(dy[sel], dx[sel]) % (2 * np.pi)) / (2 * np.pi) * self.w).astype(int) % self.w
        q, mono = r[sel], np.maximum.accumulate(self.rad, axis=0)              # widest radius from the top down
        lo, hi = np.zeros(len(q), int), np.full(len(q), self.h - 1)
        for _ in range(int(math.log2(self.h)) + 2):
            mid = (lo + hi) // 2
            ok = mono[mid, j] >= q
            hi, lo = np.where(ok, mid, hi), np.where(ok, lo, np.minimum(mid + 1, self.h - 1))
        out[sel] = np.where(mono[-1, j] >= q, self.centre[2] + self.z[hi, j], -1e9)
        return out

    def light(self, ground=None, dx=None, size=None, ambient=0.50, sky=(0.84, 0.97, 1.16), sun=(1.05, 1.0, 0.90), ao=0.75, bounce=0.06):
        """RGB light; ground = dense height map (sculpt convention) of everything around, for cast shadows and AO."""
        N = self.N
        nl = np.clip(N @ sc.SUN, 0, None)
        A = np.ones(N.shape[:2])
        S = np.ones(N.shape[:2])
        if ground is not None:
            A, S = probe(self.P, N, ground, dx, size)
        A = 1 - ao * (1 - A)
        warm = np.array([1.1, 1.0, 0.85])
        L = (ambient * A * (0.62 + 0.38 * N[..., 2]))[..., None] * np.asarray(sky)
        L = L + (sc.DIF * nl * S * (0.5 + 0.5 * A))[..., None] * np.asarray(sun)
        L = L + (bounce * np.clip(0.35 - N[..., 0] * 0.6 - N[..., 2] * 0.2, 0, 1) * A)[..., None] * warm
        flat = ambient * np.asarray(sky) + sc.DIF * sc.SUN[2] * np.asarray(sun) + bounce * 0.2 * warm
        return L / flat.mean()

    def rim(self):
        """Row where a flat top ends (None when the body has no flat top)."""
        r, z = self.rad.mean(1), self.z.mean(1)
        st = np.nonzero(np.abs(np.gradient(z)) > np.abs(np.gradient(r)))[0]
        return int(st[0]) if len(st) and st[0] > 5 and r[0] < 0.15 * r[st[0]] else None

    def cap_image(self, img, m):
        """The flat top of the finished picture img (h, w, c) as seen from above, m x m texels; sets self.cap_r."""
        i = self.rim()
        R = self.cap_r = float(self.rad[:i + 1].max()) * 1.04
        y, x = np.mgrid[0:m, 0:m]
        x, y = ((x + 0.5) / m * 2 - 1) * R, (1 - (y + 0.5) / m * 2) * R
        j = (np.arctan2(y, x) % (2 * np.pi)) / (2 * np.pi) * self.w - 0.5
        mono = np.maximum.accumulate(self.rad[:i + 1], axis=0)
        q, jj = np.hypot(x, y), np.round(j).astype(int) % self.w
        row = np.array([np.searchsorted(mono[:, b], a) for a, b in zip(q.ravel(), jj.ravel())]).reshape(q.shape)
        row = np.clip(row, 0, i)
        # near the middle one texel covers many columns: average over them
        blur = ndi.gaussian_filter1d(img[:i + 1], max(self.w / 40.0, 1.0), axis=1, mode='wrap')
        k = np.clip(1.6 * m / 8.0 / np.maximum(q / R * m / 2, 0.5) - 0.4, 0, 1)[..., None]
        return img[row, jj] * (1 - k) + blur[row, jj] * k

    def mesh(self, seg=16, rows=None, nrow=10, box=(0, 0, 1, 1), capbox=None):
        """Light mesh: seg columns x rows (chosen along the profile where it bends) inside the atlas box (u0,v0,u1,v1);
        capbox = atlas box of the picture from cap_image() for a flat top."""
        h, w = self.h, self.w
        if rows is None:
            r, z = self.rad.mean(1), self.z.mean(1)
            pts = np.stack([r, z], 1)
            keep = [0, h - 1]
            while len(keep) < nrow:
                best, bi = 0, None
                ks = sorted(keep)
                for a, b in zip(ks[:-1], ks[1:]):
                    if b - a < 2:
                        continue
                    p, q = pts[a], pts[b]
                    d = q - p
                    i = np.arange(a + 1, b)
                    e = np.abs((pts[i, 0] - p[0]) * d[1] - (pts[i, 1] - p[1]) * d[0]) / max(np.hypot(*d), 1e-6) + 0.004 * (b - a)
                    k = int(e.argmax())
                    if e[k] > best:
                        best, bi = e[k], int(i[k])
                if bi is None:
                    break
                keep.append(bi)
            r, z = self.rad.mean(1), self.z.mean(1)                  # flat tops: rings of their own, or the picture runs into a star
            st = np.nonzero(np.abs(np.gradient(z)) > np.abs(np.gradient(r)))[0]
            if len(st) and st[0] > 6 and r[0] < 0.1 * r[st[0]]:
                keep += [int(np.abs(r[:st[0]] - q * r[st[0]]).argmin()) for q in (0.07, 0.28, 0.62)]
            rows = sorted(set(keep))
        cols = np.linspace(0, w, seg + 1).round().astype(int)
        V, UV = [], []
        for i in rows:
            for j in cols:
                V.append(self.P[i, j % w])
                UV.append(((j) / w, (i + 0.5) / h))
        V, UV = np.array(V), np.array(UV)
        if self.rad[rows[0]].mean() < 0.12 * self.rad.max():      # close the top on the axis
            V[:seg + 1] = V[:seg + 1].mean(0)
        f = []
        for a in range(len(rows) - 1):
            for j in range(seg):
                t0, t1 = a * (seg + 1) + j, a * (seg + 1) + j + 1
                b0, b1 = t0 + seg + 1, t1 + seg + 1
                f += [(b0, b1, t1), (b0, t1, t0)]
        P0, f = V.copy(), np.array(f)
        UV = np.stack([box[0] + UV[:, 0] * (box[2] - box[0]), box[1] + UV[:, 1] * (box[3] - box[1])], 1)
        i = self.rim() if capbox is not None else None
        if i is not None:
            a = int(np.abs(np.array(rows) - i).argmin())              # rows 0..a are the top: a second set of points
            top = np.arange((a + 1) * (seg + 1))
            r0 = np.array([[self.rad[rows[k // (seg + 1)], cols[k % (seg + 1)] % w] for k in top], [self.TH[0, cols[k % (seg + 1)] % w] for k in top]])
            r0[0, :seg + 1] = 0 if self.rad[rows[0]].mean() < 0.12 * self.rad.max() else r0[0, :seg + 1]
            cu, cv = 0.5 + 0.5 * r0[0] * np.cos(r0[1]) / self.cap_r, 0.5 - 0.5 * r0[0] * np.sin(r0[1]) / self.cap_r
            uv2 = np.stack([capbox[0] + cu * (capbox[2] - capbox[0]), capbox[1] + cv * (capbox[3] - capbox[1])], 1)
            on = (f < len(top)).all(1)
            f[on] += len(V)
            V, UV = np.concatenate([V, P0[top]]), np.concatenate([UV, uv2])
        return _up(V, f, UV)


def probe(P, N, H, dx, size, radius=26.0, dirs=12, steps=8, length=150.0):
    """(AO, sun visibility) of free points against a dense height map."""
    n = H.shape[0]

    def at(x, y):
        c = np.clip((x + size / 2) / dx - 0.5, 0, n - 1)
        r = np.clip((size / 2 - y) / dx - 0.5, 0, n - 1)
        return H[np.round(r).astype(int), np.round(c).astype(int)]
    Q = P + N * 1.2
    occ = np.zeros(P.shape[:-1])
    for k in range(dirs):
        a = 2 * np.pi * (k + 0.5) / dirs
        best = np.zeros(P.shape[:-1])
        for s in range(1, steps + 1):
            r = radius * (s / steps) ** 1.6 + 1.0
            best = np.maximum(best, (at(Q[..., 0] + np.cos(a) * r, Q[..., 1] + np.sin(a) * r) - Q[..., 2]) / r)
        occ += best / np.sqrt(1 + best * best)
    A = 1 - occ / dirs
    vis = np.ones(P.shape[:-1])
    hl = np.hypot(sc.SUN[0], sc.SUN[1])
    for t in np.linspace(3.0 ** 0.6, length ** 0.6, 26) ** (1 / 0.6):
        z = Q[..., 2] + t * sc.SUN[2] / hl
        g = z - at(Q[..., 0] + t * sc.SUN[0] / hl, Q[..., 1] + t * sc.SUN[1] / hl)
        vis = np.minimum(vis, np.clip(g / (0.08 * t + 0.6) + 0.5, 0, 1))
    return A, vis


class Crowd(object):
    """Many turned bodies on one Land, in one texture, with shadows on the ground and on each other:
        crowd = Crowd(L, NAME)
        crowd.add(T, colour, tex=(170, 128), seg=16, nrow=10)      T built; colour (h, w, 3) = albedo of its surface
        crowd.cast()                                               BEFORE L.finish: the ground gets their shadows
        parts, tex = L.finish(...);  crowd.finish(parts, tex, ambient=...)      adds the bodies to parts and tex
    tex = texels in the 512 atlas (the sum must fit), seg x nrow = mesh columns and rows."""

    def __init__(self, L, name, n=512):
        self.L, self.fn, self.n, self.items = L, name + '_b.dds', n, []

    def add(self, T, colour, tex=(128, 128), seg=14, nrow=9, name='body'):
        self.items.append((T, np.asarray(colour), tex, seg, nrow, name))

    def cast(self):
        L = self.L
        self.top = L.H.copy()
        for T, _, _, _, _, _ in self.items:
            self.top = np.maximum(self.top, T.stamp(L))
        L.D = np.where(self.top > L.H + 0.05, self.top - L.H, L.D)

    def finish(self, parts, tex, sharpen=0.35, texture_n=None, **light):
        at, ms, caps = Atlas(self.n), [], []
        for T, col, (w, h), seg, nrow, name in sorted(self.items, key=lambda q: -q[2][1]):
            img = np.clip(col, 0, 1) * T.light(self.top, self.L.dx, self.L.size, **light)
            if sharpen:
                img = img + sharpen * (img - ndi.gaussian_filter(img, (1.2, 1.2, 0), mode=('nearest', 'wrap', 'nearest')))
            img = sc.shoulder(np.clip(img, 0, None))
            box, capbox = at.add(img, w, h), None
            if T.rim() is not None:
                m = int(np.clip(2.4 * T.rad[T.rim()].max() * h / T.length, 14, 96)) + 2 * at.pad
                caps.append((len(ms), T.cap_image(img, 2 * m), m))
            ms.append([T, seg, nrow, box, capbox])
        for k, img, m in sorted(caps, key=lambda q: -q[2]):
            ms[k][4] = at.add(img, m, m, wrap=False)
        ms = [T.mesh(seg=seg, nrow=nrow, box=box, capbox=cb) for T, seg, nrow, box, cb in ms]
        m = mk.merge(ms)
        m.n = np.tile(UP, (len(m.v), 1))
        parts.append(nifkit.Part('bodies', m, self.fn, kind='opaque'))
        tex[self.fn] = (at.image(), 'dxt1')


class Atlas(object):
    """One texture for several pictures: at = atlas.add(img) returns the uv box; atlas.image() the finished picture."""

    def __init__(self, n=512, pad=3):
        self.n, self.pad, self.items, self.x, self.y, self.row = n, pad, [], 0, 0, 0

    def add(self, img, w, h, wrap=True):
        """Place img resized to w x h texels (padding included); wrap = left and right edge meet (turned bodies)."""
        import cv2
        p = self.pad
        if self.x + w > self.n:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        assert self.y + h <= self.n, 'atlas full'
        iw, ih = w - 2 * p, h - 2 * p
        a = np.asarray(img, np.float32)
        s = cv2.resize(a, (iw, ih), interpolation=cv2.INTER_AREA if a.shape[0] > ih else cv2.INTER_LINEAR)
        s = np.pad(s, ((p, p), (0, 0), (0, 0)), 'edge')
        s = np.concatenate([s[:, -p:], s, s[:, :p]], 1) if wrap else np.pad(s, ((0, 0), (p, p), (0, 0)), 'edge')
        self.items.append((self.x, self.y, s))
        box = ((self.x + p) / self.n, (self.y + p) / self.n, (self.x + p + iw) / self.n, (self.y + p + ih) / self.n)
        self.x += w
        self.row = max(self.row, h)
        return box

    def image(self):
        ch = self.items[0][2].shape[2]
        out = np.full((self.n, self.n, ch), 0.4, np.float32)
        for x, y, s in self.items:
            out[y:y + s.shape[0], x:x + s.shape[1]] = s
        return np.clip(out, 0, 1)
