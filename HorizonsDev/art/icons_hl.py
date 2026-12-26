"""Horizons batch HL: legacy National Wonders (awarded for owning a set of related World Wonders), 12 scenes.

Scene id = building type in lower case without the leading 'building_'. All finish with fin(cv, 'silver', 'silver').
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from paint import *
import kit as K
import kit_extra as X
import cv2
import kit_people as KP
import kit_scenery as KS
import paint as PT
import paint_light as LT


class Clay:
    """A small sculptor.  Solid parts (ellipsoids, limbs, free surfaces) are pressed into one height field inside a window of the picture and
    melt into each other (k = width of the seam).  fire() lights the finished piece as a whole: key light with the shadows that the parts throw
    on each other, light from the sky and from the ground, dark hollows, gloss or metal.  Units: picture heights; z comes towards the viewer."""

    def __init__(s, x0, y0, x1, y1, col='#c8a878'):
        s.j, s.i = max(0, int(PT.X0 + x0 * PT.U)), max(0, int(y0 * PT.U))
        j1, i1 = min(PT.W, int(PT.X0 + x1 * PT.U) + 1), min(PT.H, int(y1 * PT.U) + 1)
        s.X, s.Y = PT.XN[s.i:i1, s.j:j1], PT.YN[s.i:i1, s.j:j1]
        s.z = np.full(s.X.shape, -9.0, np.float32)
        s.c = np.ones(s.X.shape + (3,), np.float32) * PT.C(col)
        s.m = np.zeros(s.X.shape, np.float32)

    # ------------------------------------------------------------------------------------------------ parts
    def _w(s, x0, y0, x1, y1):
        h, w = s.z.shape
        a, b = max(0, int(PT.X0 + x0 * PT.U) - s.j - 1), min(w, int(PT.X0 + x1 * PT.U) - s.j + 2)
        c, d = max(0, int(y0 * PT.U) - s.i - 1), min(h, int(y1 * PT.U) - s.i + 2)
        return (slice(c, d), slice(a, b)) if a < b and c < d else None

    def put(s, w, zz, k=0.0, col=None, mt=None):
        """press the heights zz (-9 = nothing) into the window w; col = colour or h x w x 3, mt = metal 0..1"""
        z = s.z[w]
        zz = np.asarray(zz, np.float32)
        if k > 0:
            h = np.clip(0.5 + 0.5 * (zz - z) / k, 0, 1)
            s.z[w] = z + (zz - z) * h + np.where(zz > -5, k * h * (1 - h), 0) * (z > -5)
        else:
            h = (zz > z).astype(np.float32)
            s.z[w] = np.maximum(z, zz)
        if col is not None:
            q = col if isinstance(col, np.ndarray) and col.ndim == 3 else PT.C(col)
            s.c[w] += (q - s.c[w]) * h[..., None]
        if mt is not None:
            s.m[w] += (mt - s.m[w]) * h

    def ell(s, x, y, z, rx, ry=None, rz=None, ang=0.0, k=0.0, col=None, mt=None, p=2.0):
        """ellipsoid; ang turns it clockwise on the screen; p > 2 = boxier"""
        ry = rx if ry is None else ry
        rz = min(rx, ry) if rz is None else rz
        r = max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        if ang:
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            dx, dy = dx * ca + dy * sa, dy * ca - dx * sa
        u, v = np.abs(dx / rx), np.abs(dy / ry)
        q = 1 - (u * u + v * v if p == 2.0 else u ** p + v ** p)
        s.put(w, np.where(q > 0, z + rz * np.sqrt(np.maximum(q, 0)), -9.0), k, col, mt)

    @staticmethod
    def way(P, n=5):
        """smooth way through the points (any number of columns)"""
        P = np.array(P, np.float64)
        if len(P) < 3 or n < 2:
            return P
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        out = []
        for i in range(1, len(Q) - 2):
            a, b, c, d = Q[i - 1:i + 3]
            for t in np.arange(n) / n:
                out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        out.append(P[-1])
        return np.array(out)

    def limb(s, pts, k=0.0, col=None, n=5, flat=1.0, mt=None):
        """a rounded limb along points (x, y, z, radius); flat < 1 = pressed flat"""
        q = 6
        F = s.way(pts, n * q) if len(pts) > 2 else np.array(pts[0], np.float64) + np.linspace(0, 1, q + 1)[:, None] * (np.array(pts[1], np.float64) - np.array(pts[0], np.float64))
        F[:, 3] = np.maximum(F[:, 3], 0.0004)
        P, way = F[::q], np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(F[:, 0]), np.diff(F[:, 1])) + 1e-9)])          # radius and height run smoothly along the way
        r = F[:, 3].max()
        w = s._w(F[:, 0].min() - r, F[:, 1].min() - r, F[:, 0].max() + r, F[:, 1].max() + r)
        if w is None:
            return
        X_, Y_ = s.X[w], s.Y[w]
        zz = np.full(X_.shape, -9.0, np.float32)
        ox, oy = float(X_[0, 0]) * PT.U, float(Y_[0, 0]) * PT.U
        for i in range(len(P) - 1):
            (xa, ya), (xb, yb) = P[i, :2], P[i + 1, :2]
            dx, dy = xb - xa, yb - ya
            rm = F[i * q:i * q + q + 1, 3].max()
            a0, a1 = max(0, int((min(xa, xb) - rm) * PT.U - ox) - 1), min(X_.shape[1], int((max(xa, xb) + rm) * PT.U - ox) + 3)
            b0, b1 = max(0, int((min(ya, yb) - rm) * PT.U - oy) - 1), min(X_.shape[0], int((max(ya, yb) + rm) * PT.U - oy) + 3)
            if a1 <= a0 or b1 <= b0:
                continue
            o = (slice(b0, b1), slice(a0, a1))
            px, py = X_[o] - xa, Y_[o] - ya
            t = (px * dx + py * dy) / (dx * dx + dy * dy + 1e-12)
            ok = np.ones(t.shape, bool) if i == 0 else t >= 0                          # round ends only at the two ends and in the outer corner of a bend
            if i < len(P) - 2:
                ok &= (t <= 1) | ((px - dx) * (P[i + 2, 0] - xb) + (py - dy) * (P[i + 2, 1] - yb) < 0)
            t = np.clip(t, 0, 1)
            g = way[i * q] + (way[i * q + q] - way[i * q]) * t
            d2 = np.where(ok, np.interp(g, way, F[:, 3]) ** 2 - (px - dx * t) ** 2 - (py - dy * t) ** 2, -1.0)
            zz[o] = np.maximum(zz[o], np.where(d2 > 0, np.interp(g, way, F[:, 2]) + flat * np.sqrt(np.maximum(d2, 0)), -9.0))
        s.put(w, zz, k, col, mt)

    def skirt(s, x, y0, y1, w0, w1, z=0.0, deep=0.8, col=None, n=7, amp=0.10, lean=0.0, ph=0.0, hem=0.12, k=0.0, mt=None, bell=1.0, top=0.0):
        """cloth that hangs from y0 to y1, half as wide as w0 .. w1, with n folds; hem = how far the edge sags towards the viewer"""
        def fn(X_, Y_):
            t = np.clip((Y_ - y0) / (y1 - y0), 0, 1)
            w = w0 + (w1 - w0) * t ** bell
            u = (X_ - x - lean * (Y_ - y0)) / w
            c = np.sqrt(np.clip(1 - u * u, 0, 1))
            a = np.arcsin(np.clip(u, -1, 1))
            f = np.cos(n * a + ph) + 0.45 * np.cos(2.1 * n * a + 1.7 + 2 * ph)
            zz = z + deep * w * c + amp * w * f * t ** 0.8 * (0.25 + 0.75 * c)
            return np.where((np.abs(u) < 1) & (Y_ > y0 - top * w0 * c) & (Y_ < y1 + hem * w1 * (c - 0.5) + 0.05 * w1 * f), zz, -9.0)
        q = max(w0, w1) + abs(lean) * (y1 - y0) + 0.01
        s.field(x - q, y0 - top * w0, x + q, y1 + 0.6 * abs(hem) * w1 + 0.12 * w1, fn, k, col, mt)

    def field(s, x0, y0, x1, y1, fn, k=0.0, col=None, mt=None):
        """a free surface: fn(X, Y) -> heights, -9 where there is nothing"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.put(w, fn(s.X[w], s.Y[w]), k, col, mt)

    def push(s, x, y, rx, ry, dz, ang=0.0, p=2.0):
        """a soft hollow (dz < 0) or swelling"""
        r = 2.2 * max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        dx, dy = (dx * ca + dy * sa) / rx, (dy * ca - dx * sa) / ry
        s.z[w] += dz * np.exp(-(dx * dx + dy * dy) ** (p / 2)) * (s.z[w] > -5)

    def wave(s, fn, x0=-9, y0=-9, x1=9, y1=9):
        """heights + fn(X, Y) wherever there is a piece already"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.z[w] += (fn(s.X[w], s.Y[w]) * (s.z[w] > -5)).astype(np.float32)

    def tint(s, x, y, rx, ry, col, a=1.0, ang=0.0, soft=0.35, mt=None):
        """a patch of colour on the piece"""
        r = 1.3 * max(rx, ry)
        w = s._w(x - r, y - r, x + r, y + r)
        if w is None:
            return
        dx, dy = s.X[w] - x, s.Y[w] - y
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        q = np.sqrt(((dx * ca + dy * sa) / rx) ** 2 + ((dy * ca - dx * sa) / ry) ** 2)
        q = np.clip((1 + soft * 0.5 - q) / max(soft, 1e-3), 0, 1) * a
        s.c[w] += (PT.C(col) - s.c[w]) * q[..., None]
        if mt is not None:
            s.m[w] += (mt - s.m[w]) * q

    def ink(s, m, col, a=1.0, dz=0.0):
        """colour (and depth) by a mask of the whole picture"""
        q = np.asarray(m[s.i:s.i + s.z.shape[0], s.j:s.j + s.z.shape[1]], np.float32) * a
        s.c += (PT.C(col) - s.c) * q[..., None]
        if dz:
            s.z += dz * q * (s.z > -5)

    def soft(s, r):
        """smooth the whole form (r in picture heights); the outline stays"""
        on = (s.z > -5).astype(np.float32)
        q = LT.gauss(np.ascontiguousarray(np.where(on > 0, s.z, 0).astype(np.float32)), r * PT.U) / np.maximum(LT.gauss(on, r * PT.U), 1e-3)
        s.z = np.where(on > 0, q, -9.0).astype(np.float32)

    def stain(s, fn, x0=-9, y0=-9, x1=9, y1=9):
        """colours x (1 + fn(X, Y)) in a part of the window"""
        w = s._w(x0, y0, x1, y1)
        if w is not None:
            s.c[w] *= np.clip(1 + fn(s.X[w], s.Y[w]), 0, 3)[..., None].astype(np.float32)

    def at(s, x, y, other=0.0):
        """height of the piece at a point"""
        i, j = int(y * PT.U) - s.i, int(PT.X0 + x * PT.U) - s.j
        h, w = s.z.shape
        return float(s.z[i, j]) if 0 <= i < h and 0 <= j < w and s.z[i, j] > -5 else other

    # ------------------------------------------------------------------------------------------------ light
    def fire(s, cv, light=(-0.50, -0.62, 0.60), key='#fff0d8', sky='#9db8e0', low='#c09a68', kk=0.95, ks=0.40, kl=0.22, gloss=0.12, shine=20, ao=0.80,
             cast=0.75, reach=0.12, metal=0.0, line=0.5, rim=None, haze=None, a=1.0, fade=None, mirror=None):
        """light the piece and set it into the picture.  rim = (colour, strength, x, y): light from behind; haze = (colour, share);
        fade = mask of the whole picture that the piece is multiplied with; mirror = (above, beside, below, hardness): what polished metal reflects"""
        on = s.z > -5
        if s.z.size == 0 or not on.any():
            return s
        U_ = PT.U
        f = U_ / 960.0
        ys, xs = np.nonzero(on.any(1))[0], np.nonzero(on.any(0))[0]
        pad = int(0.012 * U_) + 2
        i0, i1 = max(0, ys[0] - pad), min(on.shape[0], ys[-1] + pad + 1)
        j0, j1 = max(0, xs[0] - pad), min(on.shape[1], xs[-1] + pad + 1)
        on, z, c, mt = on[i0:i1, j0:j1], s.z[i0:i1, j0:j1], s.c[i0:i1, j0:j1], np.maximum(s.m[i0:i1, j0:j1], metal)
        h, w = z.shape
        lowest = float(z[on].min()) - 0.02
        zf = np.ascontiguousarray(np.where(on, z, lowest), np.float32)

        def slope(ax):
            q = np.diff(z, axis=ax) * U_
            pad_ = [(0, 0), (0, 0)]
            pad_[ax] = (1, 0)
            l_ = np.pad(q, pad_, constant_values=99.0)
            pad_[ax] = (0, 1)
            r_ = np.pad(q, pad_, constant_values=99.0)
            g = np.where((np.abs(l_) < 5) & (np.abs(r_) < 5), 0.5 * (l_ + r_), np.where(np.abs(l_) < np.abs(r_), l_, r_))
            return LT.gauss(np.clip(g, -5, 5).astype(np.float32), 0.75 * f)
        gx, gy = slope(1), slope(0)
        q = 1 / np.sqrt(1 + gx * gx + gy * gy)
        nx, ny, nz = -gx * q, -gy * q, q
        l0, l1, l2 = np.array(light, np.float64) / math.sqrt(sum(t * t for t in light))
        raw = nx * l0 + ny * l1 + nz * l2
        shd = np.zeros_like(zf)
        if cast:                                           # what stands between a point and the light
            st = math.hypot(l0, l1) + 1e-6
            ux, uy, rise = l0 / st, l1 / st, l2 / st
            d = 2.5 / U_
            while d < reach:
                M = np.float32([[1, 0, ux * d * U_], [0, 1, uy * d * U_]])
                zs = cv2.warpAffine(zf, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=lowest)
                np.maximum(shd, np.clip((zs - zf - rise * d) / (0.22 * d + 0.0015), 0, 1), out=shd)
                d *= 1.22
            shd = LT.gauss(shd, 1.3 * f) * cast
        occ = np.zeros_like(zf)                            # hollows
        for (sc, wt) in ((0.004, 0.45), (0.013, 0.50), (0.042, 0.45)):
            occ += wt * np.clip((LT.gauss(zf, sc * U_) - zf) / (1.15 * sc), 0, 1)
        edge = np.clip((zf - LT.gauss(zf, 0.0035 * U_)) / 0.0035, 0, 1) * on
        occ = np.clip(occ, 0, 1) * ao
        dif = np.clip(raw, 0, 1) * (1 - shd)
        dif = 0.88 * dif + 0.12 * np.clip(0.5 + 0.5 * raw, 0, 1)
        up = 0.5 - 0.5 * ny
        lit = PT.C(key) * (kk * dif)[..., None] + PT.C(sky) * (ks * up)[..., None] + PT.C(low) * (kl * (1 - up))[..., None]
        rgb = c * lit * (1 - occ)[..., None] * (1 + 0.16 * edge)[..., None]
        hn = math.sqrt(l0 * l0 + l1 * l1 + (l2 + 1) ** 2)
        sp = np.clip((nx * l0 + ny * l1 + nz * (l2 + 1)) / hn, 0, 1)
        rgb = rgb + PT.C(key) * (gloss * sp ** shine * (1 - shd))[..., None]
        if mt.max() > 0:                                   # metal mirrors: bright sky, dark band at the horizon, light from the ground, the lamp itself
            rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
            e = 0.30 + 0.34 * KS.step(-0.05, 0.80, -ry) + 0.13 * KS.step(0.25, 0.95, ry) - 0.17 * np.exp(-((ry - 0.12) / 0.17) ** 2)
            ld = np.clip(rx * l0 + ry * l1 + rz * l2, -1, 1)
            e = e + 0.62 * np.exp(-((1 - ld) / 0.085)) + 0.24 * np.exp(-((1 - ld) / 0.40)) + 0.10 * np.clip(-rx, 0, 1)
            if mirror is not None:
                e = 0.46 + (e - 0.50) * mirror[3]
            t = np.clip((e * (1 - 0.55 * shd) + 0.16 * dif) * (1 - 0.85 * occ) + 0.06 * edge, 0, 1.15)[..., None]
            dark, mid, hot = c * 0.13, c * 0.98, c * 0.25 + PT.C(key) * 0.80
            mc = np.where(t < 0.5, dark + (mid - dark) * np.clip(t / 0.5, 0, 1) ** 1.15, mid + (hot - mid) * np.clip((t - 0.5) / 0.55, 0, 1))
            if mirror is not None:
                a_, b_ = KS.step(-0.05, 0.75, -ry), KS.step(0.05, 0.80, ry)
                mc = mc * (PT.C(mirror[0]) * a_[..., None] + PT.C(mirror[2]) * b_[..., None] + PT.C(mirror[1]) * (1 - a_ - b_)[..., None])
            rgb = rgb + (mc - rgb) * mt[..., None]
        if rim is not None:
            rgb = rgb + PT.C(rim[0]) * (rim[1] * np.clip(nx * rim[2] + ny * rim[3], 0, 1) ** 2 * (1 - nz) * (1 - occ))[..., None]
        if haze is not None:
            rgb = rgb + (PT.C(haze[0]) - rgb) * haze[1]
        rgb = np.clip(rgb, 0, 1).astype(np.float32)
        of = on.astype(np.float32)
        q = LT.gauss(of, 1.4)
        ext = LT.gauss(np.ascontiguousarray(rgb * of[..., None]), 1.4) / np.maximum(q, 1e-3)[..., None]
        rgb = np.where(on[..., None], rgb, ext)
        m = LT.gauss(of, max(0.35, 0.8 * f)) * a
        if fade is not None:
            m = m * fade[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
        v = cv._own()[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
        if line:
            r = max(1, int(round(1.6 * f)))
            o = LT.gauss(cv2.dilate(of, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), max(0.4, 1.1 * f)) * a
            if fade is not None:
                o = o * fade[s.i + i0:s.i + i1, s.j + j0:s.j + j1]
            v *= (1 - line * o)[..., None]
        LT.over(v, np.ascontiguousarray(rgb, np.float32), np.ascontiguousarray(m, np.float32))
        return s

    def mask(s):
        """the outline of the piece as a mask of the whole picture"""
        m = PT.Z()
        m[s.i:s.i + s.z.shape[0], s.j:s.j + s.z.shape[1]] = s.z > -5
        return LT.gauss(m, 0.8 * PT.U / 960.0)

    # ------------------------------------------------------------------------------------------------ people
    def folk(s, x, base, h, d=1, top='#c86a30', low=None, skin='#8a5a3c', hair='#1c1612', hat='hair', hatc='#f0e4c8', arm=None, arm2=None, lean=0.0, stride=0.10,
             robe=None, sit=False, back=False, bare=False, sash=None, beard=None, z=0.0, slim=1.0, sleeve=1.0, wide=1.0):
        """a small person, h tall (standing).  d = 1 looks to the right, -1 to the left, back = seen from behind.  arm / arm2 = near and far arm:
        ((elbow), (hand)) as (forward, up) in parts of h.  robe = height of the hem or None (legs).  bare = bare chest.  -> place of the near hand"""
        low = top if low is None else low
        P = lambda a, b: (x + d * a * h, base - b * h)
        up = 0.0 if not sit else -0.42
        neck = (lean * 0.32, 0.795 + up)
        hd = (lean * 0.38 + (0.012 if not back else 0.0), 0.895 + up)
        body = skin if bare else top

        def L(pts, k, col, zz=0.0, mt=None):
            s.limb([P(a, b) + (z + (c_ + zz) * h, r * h * slim) for (a, b, c_, r) in pts], k * h, col, 4, mt=mt)
        if sit:
            for (g, e) in ((-1, -0.02), (1, 0.03)):
                L([(0.02 * g, 0.075, e, 0.066), (0.15 * g, 0.060, e + 0.03, 0.050), (0.02 * g + 0.04, 0.035, e + 0.05, 0.036)], 0.02, low)
            s.ell(*P(0, 0.085), z, 0.105 * h, 0.065 * h, 0.09 * h, k=0.03 * h, col=low)
        elif robe is None:
            for (g, e) in ((-1, -0.045), (1, 0.02)):
                f = stride * 0.5 * g
                L([(0.0, 0.50, e, 0.066), (f * 0.62 + 0.022, 0.27, e + 0.01, 0.047), (f, 0.055, e, 0.030)], 0.015, low)
                s.ell(*P(f + 0.022, 0.020), z + e * h, 0.044 * h, 0.020 * h, 0.03 * h, col='#3a281c' if low != skin else skin)
        else:
            for (g, e) in ((-1, -0.04), (1, 0.01)):
                f = stride * 0.42 * g
                L([(f * 0.8, robe + 0.10, e, 0.034), (f, 0.045, e, 0.025)], 0.0, skin)
                s.ell(*P(f + 0.024, 0.018), z + e * h, 0.040 * h, 0.018 * h, 0.03 * h, col=skin)
            fx, fy = P(0.0, 0.0)
            s.skirt(fx, fy - 0.585 * h, fy - robe * h, 0.074 * h * slim, (0.104 + 0.22 * stride) * h * slim, z, 0.85, low, 6, 0.10, d * 0.012, 0.8 * d, 0.22, 0.030 * h)
        # far arm, trunk, head, near arm
        sh = (neck[0] + 0.012, neck[1] - 0.045)
        A2 = arm2 if arm2 is not None else ((sh[0] + 0.045, sh[1] - 0.18), (sh[0] + 0.075, sh[1] - 0.33))
        L([(sh[0], sh[1], -0.055, 0.037), (A2[0][0], A2[0][1], -0.06, 0.029), (A2[1][0], A2[1][1], -0.05, 0.022)], 0.0, body if sleeve > 0.6 else skin)
        s.ell(*P(A2[1][0] + 0.008, A2[1][1]), z - 0.05 * h, 0.026 * h, 0.024 * h, col=skin)
        hip = 0.50 + up
        L([(0.0, hip, 0, 0.080), (lean * 0.15, hip + 0.12, 0.004, 0.073), (lean * 0.26, hip + 0.215, 0.004, 0.084)], 0.03, body)
        L([(neck[0] - 0.056, neck[1] - 0.052, 0.0, 0.042), (neck[0], neck[1] - 0.030, 0.0, 0.050), (neck[0] + 0.056, neck[1] - 0.052, 0.0, 0.042)], 0.04, body)
        if sash is not None:                               # a cloth over one shoulder, the other stays bare
            L([(neck[0] - 0.05, neck[1] - 0.01, 0.075, 0.034 * wide), (lean * 0.2 + 0.01, hip + 0.15, 0.080, 0.045 * wide), (0.05, hip + 0.02, 0.070, 0.042 * wide)], 0.02, sash)
            L([(neck[0] - 0.07, neck[1] - 0.02, 0.03, 0.036 * wide), (lean * 0.1 - 0.06, hip + 0.10, 0.03, 0.050 * wide), (-0.03, hip - 0.02, 0.05, 0.056 * wide)], 0.02, sash)
        L([(neck[0], neck[1] - 0.02, 0.0, 0.034), (hd[0] - 0.004, hd[1] - 0.05, 0.0, 0.031)], 0.02, skin)
        hx, hy = P(*hd)
        r = 0.060 * h
        s.ell(hx, hy, z + 0.02 * h, r * 0.96, r * 1.22, r, k=0.012 * h, col=skin)
        if not back:
            s.ell(hx + d * r * 0.62, hy + r * 0.10, z + 0.055 * h, r * 0.26, r * 0.22, r * 0.25, k=0.010 * h, col=skin)          # nose
            s.ell(hx + d * r * 0.35, hy + r * 0.78, z + 0.035 * h, r * 0.42, r * 0.36, r * 0.40, k=0.012 * h, col=beard or skin)  # chin
            if beard:
                s.ell(hx + d * r * 0.30, hy + r * 1.05, z + 0.045 * h, r * 0.40, r * 0.55, r * 0.40, k=0.010 * h, col=beard)
            if r * PT.U > 6:
                s.tint(hx + d * r * 0.42, hy - r * 0.10, r * 0.13, r * 0.10, '#1c1210', 0.9)
                s.tint(hx + d * r * 0.40, hy - r * 0.32, r * 0.24, r * 0.07, '#241812', 0.7)
                s.tint(hx + d * r * 0.50, hy + r * 0.52, r * 0.20, r * 0.06, '#5a2c22', 0.7)
        if hat != 'bald' and back:
            s.ell(hx, hy - r * 0.16, z + 0.045 * h, r * 1.03, r * 1.20, r * 1.04, col=hair)
        elif hat != 'bald':
            s.ell(hx - d * 0.10 * r, hy - r * 0.62, z + 0.020 * h, r * 1.03, r * 0.80, r * 1.04, col=hair)
            s.ell(hx - d * 0.52 * r, hy - r * 0.10, z + 0.024 * h, r * 0.66, r * 1.00, r * 0.98, k=0.006 * h, col=hair)
        else:
            s.ell(hx - d * r * 0.18, hy + r * 0.12, z + 0.078 * h, r * 0.16, r * 0.26, r * 0.12, col=skin)
        if hat == 'bun':
            s.ell(hx - d * r * 1.05, hy + r * 0.18, z + 0.03 * h, r * 0.50, col=hair)
        elif hat == 'knot':
            s.ell(hx - d * r * 0.1, hy - r * 1.45, z + 0.03 * h, r * 0.46, r * 0.42, col=hair)
        elif hat == 'long':
            L([(hd[0] - 0.045, hd[1], 0.035, 0.040), (hd[0] - 0.065, hd[1] - 0.12, 0.045, 0.036), (hd[0] - 0.060, hd[1] - 0.24, 0.050, 0.016)], 0.01, hair)
        elif hat == 'turban':
            s.ell(hx - d * r * 0.10, hy - r * 0.62, z + 0.030 * h, r * 1.34, r * 0.66, r * 1.25, ang=-10 * d, col=hatc)
            s.ell(hx - d * r * 0.20, hy - r * 0.98, z + 0.035 * h, r * 1.02, r * 0.52, r * 1.05, ang=14 * d, k=0.006 * h, col=hatc)
            s.ell(hx + d * r * 0.42, hy - r * 1.05, z + 0.075 * h, r * 0.34, r * 0.32, r * 0.32, k=0.004 * h, col=hatc)
        elif hat == 'veil' and back:
            s.ell(hx, hy - r * 0.10, z + 0.080 * h, r * 1.16, r * 1.36, r * 1.10, col=hatc)
            s.skirt(hx, hy + r * 0.5, hy + 0.42 * h, r * 1.05, 0.135 * h, z + 0.07 * h, 0.9, hatc, 6, 0.09, 0.0, 0.4, 0.2, 0.02 * h)
        elif hat == 'veil':
            s.ell(hx - d * r * 0.30, hy - r * 0.14, z + 0.030 * h, r * 1.20, r * 1.34, r * 1.12, col=hatc)
            L([(hd[0] - 0.05, hd[1] - 0.02, 0.02, 0.050), (hd[0] - 0.07, hd[1] - 0.17, 0.02, 0.066), (hd[0] - 0.07, hd[1] - 0.34, 0.02, 0.058)], 0.02, hatc)
        elif hat == 'fur':                                 # Mongol hat: fur brim, pointed crown
            s.ell(hx, hy - r * 1.05, z + 0.02 * h, r * 0.86, r * 0.80, r * 0.8, k=0.004 * h, col=hatc)
            s.ell(hx, hy - r * 1.80, z + 0.02 * h, r * 0.24, r * 0.34, r * 0.24, k=0.012 * h, col=hatc)
            s.ell(hx, hy - r * 0.66, z + 0.030 * h, r * 1.30, r * 0.42, r * 1.25, col='#4a3422')
        elif hat == 'straw':
            s.ell(hx, hy - r * 0.62, z + 0.03 * h, r * 1.95, r * 0.40, r * 1.5, col=hatc)
            s.ell(hx, hy - r * 0.98, z + 0.05 * h, r * 0.86, r * 0.62, r * 0.85, k=0.01 * h, col=hatc)
        elif hat == 'cap':
            s.ell(hx - d * r * 0.05, hy - r * 0.55, z + 0.035 * h, r * 1.10, r * 0.86, r * 1.08, col=hatc)
        if hat == 'veil' and back:
            return P(0, 0.5)
        A = arm if arm is not None else ((sh[0] - 0.045, sh[1] - 0.17), (sh[0] + 0.010, sh[1] - 0.33))
        if sleeve > 0.6 or sleeve <= 0:
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.070, 0.040), (A[0][0], A[0][1], 0.095, 0.031), (A[1][0], A[1][1], 0.105, 0.023)], 0.012, body if sleeve > 0 else skin)
        else:
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.070, 0.034), (A[0][0], A[0][1], 0.095, 0.027), (A[1][0], A[1][1], 0.105, 0.021)], 0.012, skin)
            L([(sh[0] - 0.02, sh[1] + 0.005, 0.072, 0.043), (sh[0] - 0.02 + 0.6 * (A[0][0] - sh[0]), sh[1] + 0.6 * (A[0][1] - sh[1]), 0.090, 0.040)], 0.012, body)
        hx2, hy2 = P(*A[1])
        s.ell(hx2, hy2, z + 0.110 * h, 0.026 * h, 0.024 * h, 0.022 * h, col=skin)
        ux, uy = A[1][0] - A[0][0], A[1][1] - A[0][1]                                       # fingers and thumb
        q = math.hypot(ux, uy) or 1.0
        ux, uy = ux / q, uy / q
        L([(A[1][0], A[1][1], 0.112, 0.019), (A[1][0] + 0.042 * ux, A[1][1] + 0.042 * uy, 0.112, 0.013), (A[1][0] + 0.066 * ux, A[1][1] + 0.066 * uy, 0.108, 0.008)], 0.004, skin)
        L([(A[1][0], A[1][1], 0.120, 0.011), (A[1][0] + 0.024 * ux + 0.022 * abs(uy), A[1][1] + 0.024 * uy + 0.022 * abs(ux), 0.120, 0.008)], 0.004, skin)
        return hx2, hy2


def strokes3(segs, w):
    """many thin strokes ((x0, y0), (x1, y1)) as one mask of the whole picture"""
    m = np.zeros((PT.H, PT.W), np.uint8)
    q = lambda p: (int(round((PT.X0 + p[0] * PT.U) * 8)), int(round(p[1] * PT.U * 8)))
    for (a, b) in segs:
        cv2.line(m, q(a), q(b), 255, max(1, int(round(w * PT.U))), cv2.LINE_AA, 3)
    return LT.gauss(m.astype(np.float32) / 255.0, 0.5 * PT.U / 960.0)


def dots3(cv, L):
    """many small round spots (x, y, rx, ry, colour), painted directly (quick)"""
    im = cv._own()
    for (x, y, rx, ry, col) in L:
        cv2.ellipse(im, (int((PT.X0 + x * PT.U) * 16), int(y * PT.U * 16)), (max(8, int(rx * PT.U * 16)), max(8, int(ry * PT.U * 16))), 0, 0, 360, tuple(float(t) for t in PT.C(col)), -1, cv2.LINE_8, 4)


def firs3(cv, L, seed=3, haze='#c4d6de', share=0.0):
    """a wood of firs (x, base, height, colour): tiers of hanging boughs with a lit side, painted directly (quick)"""
    r = np.random.default_rng(seed)
    im = cv._own()

    def pol(pts, c):
        q = np.round(np.array([[(PT.X0 + x * PT.U) * 8, y * PT.U * 8] for (x, y) in pts])).astype(np.int32)
        cv2.fillPoly(im, [q], tuple(float(t) for t in c), cv2.LINE_8, 3)
    for (x, y, s, leaf) in L:
        t_ = lambda c, d: PT.C(c) * d + (PT.C(haze) - PT.C(c) * d) * share
        pol([(x - 0.018 * s, y), (x + 0.018 * s, y), (x + 0.010 * s, y - 0.3 * s), (x - 0.010 * s, y - 0.3 * s)], t_('#6a4c36', 0.9))
        n = 8
        for j in range(n):
            t = j / n
            w = 0.265 * s * (1 - t) ** 0.88 * (0.90 + 0.20 * r.random())
            yb, yt = y - s * (0.085 + 0.80 * t), y - s * min(1.0, 0.34 + 0.80 * t)
            m = 9
            low = [(x - w + 2 * w * i / m, yb - 0.045 * s * (1 - abs(2.0 * i / m - 1)) * 0 + (0.030 if i % 2 else -0.012) * s * (0.6 + 0.8 * r.random()) - 0.030 * s * abs(2.0 * i / m - 1) ** 2 * -0.6) for i in range(m + 1)]
            d = 0.80 + 0.25 * t
            pol([(x, yt)] + low, t_(leaf, 0.58 * d))
            k = 4
            pol([(x, yt)] + low[:k] + [(x - 0.16 * w, yb - 0.075 * s)], t_(leaf, 1.12 * d))
            pol([(x, yt), low[0], low[1], (x - 0.42 * w, yb - 0.085 * s)], t_(leaf, 1.42 * d))


def dusk3(cv, pts, a=0.35, soft=0.006):
    """a cast shadow on the ground: polygon, soft edge"""
    cv.mul(PT.blur(PT.poly(pts), soft), a)


def lean3(cv, x, base, w, l, slope=0.30, a=0.35, soft=0.006):
    """the long shadow of something w wide that stands at (x, base): it falls l to the side and slope * |l| towards us"""
    dusk3(cv, [(x - w, base - 0.35 * w), (x + w, base - 0.35 * w), (x + w * 0.9 + l, base + slope * abs(l)), (x - w * 0.9 + l, base + slope * abs(l) + 0.4 * w)], a, soft)


def shaft3(cl, x, y0, y1, w0, w1, col='#dcb988', z0=0.0):
    """the round shaft of a pillar, w0 / w1 = half its width at the top and at the foot"""
    def fn(X_, Y_):
        w = w0 + (w1 - w0) * np.clip((Y_ - y0) / (y1 - y0), 0, 1)
        u = (X_ - x) / w
        c = np.sqrt(np.clip(1 - u * u, 0, 1))
        return np.where((np.abs(u) < 1) & (Y_ > y0) & (Y_ < y1 + 0.22 * w * c), z0 + 0.95 * w * c, -9.0)
    q = max(w0, w1)
    cl.field(x - q, y0, x + q, y1 + 0.3 * q, fn, 0.0, col)


def marks3(x, y0, y1, w0, w1, ya, yb, dy, seed=3, h=0.62):
    """rows of small invented signs round a shaft (see shaft3) between ya and yb"""
    arc_ = lambda x_, y_, r_, a0, a1, n=8: [(x_ + r_ * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y_ + r_ * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    chain = lambda q: [q[i] + q[i + 1] for i in range(len(q) - 1)]
    G = (chain(arc_(0, 0, 0.62, 0, 360)), chain(arc_(0, -0.45, 0.45, 0, 360)) + [(0, 0.0, 0, 1)], [(0, -0.8, 0, 0.8), (-0.7, 0, 0.7, 0)], chain([(-0.6, 0.9), (0, -0.7), (0.6, 0.9)]),
         [(-0.7, 0.8, 0.7, 0.8), (0, -0.8, 0, 0.8)], chain(arc_(0, 0.1, 0.70, 180, 360)) + [(0, 0.1, 0, 0.9)], chain(arc_(0, -0.2, 0.60, 0, 180)) + chain(arc_(0, 0.62, 0.10, 0, 360, 4)),
         chain(arc_(0, -0.42, 0.42, 200, 450)) + chain(arc_(0, 0.42, 0.42, 270, 20)), [(0, -0.9, 0, 0.9), (-0.55, -0.35, -0.55, 0.35), (0.55, -0.35, 0.55, 0.35)],
         chain(arc_(-0.45, -0.5, 0.12, 0, 360, 4)) + chain(arc_(0.45, -0.5, 0.12, 0, 360, 4)) + chain(arc_(0, 0.5, 0.12, 0, 360, 4)), chain(arc_(0.1, 0, 0.6, 60, 300)) + [(-0.5, 0, 0.6, 0)])
    r = np.random.default_rng(seed)
    out = []
    y = ya
    while y < yb:
        w = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
        a = -1.20 + 0.08 * r.random()
        while a < 1.18:
            for (p, q, u, v) in G[int(r.integers(len(G)))]:
                f = 0.50 * h * dy
                sag = 0.10 * w * math.cos(a)
                out.append(((x + w * math.sin(a + p * f * 0.62 / w), y + q * f + sag), (x + w * math.sin(a + u * f * 0.62 / w), y + v * f + sag)))
            a += (1.05 if r.random() < 0.85 else 1.7) * h * dy / w
        y += dy
    return out


def hound3(cl, x, base, h, d=1, col='#a8703c', z0=0.0):
    """A village dog that sits and listens."""
    dk = darken(col, 0.35)

    def J(pts, k=0.0, c=None, n=4):
        cl.limb([(x + d * a * h, base - b * h, z0 + e * h, q * h) for (a, b, e, q) in pts], k * h, c, n)
    J([(-0.30, 0.06, -0.02, 0.040), (-0.52, 0.08, 0.0, 0.035), (-0.62, 0.22, 0.0, 0.020)], 0.0, dk)
    J([(-0.16, 0.22, 0.0, 0.200), (-0.02, 0.46, 0.0, 0.165), (0.10, 0.66, 0.0, 0.120)], 0.0, col)
    J([(0.12, 0.50, -0.05, 0.065), (0.17, 0.25, -0.05, 0.045), (0.16, 0.03, -0.05, 0.040)], 0.02, dk)
    J([(-0.20, 0.20, 0.10, 0.130), (0.00, 0.10, 0.12, 0.080), (0.10, 0.04, 0.12, 0.050)], 0.04, col)
    J([(0.08, 0.52, 0.08, 0.075), (0.12, 0.26, 0.09, 0.048), (0.13, 0.04, 0.09, 0.042)], 0.03, col)
    J([(0.10, 0.70, 0.02, 0.110), (0.16, 0.84, 0.03, 0.115)], 0.04, col)
    J([(0.18, 0.86, 0.04, 0.100), (0.32, 0.88, 0.05, 0.060), (0.42, 0.89, 0.05, 0.044)], 0.03, col)
    cl.ell(x + d * 0.46 * h, base - 0.905 * h, z0 + 0.06 * h, 0.028 * h, col='#1a1210')
    J([(0.08, 0.92, 0.10, 0.045), (0.03, 0.98, 0.10, 0.035), (0.00, 0.86, 0.12, 0.026)], 0.01, dk)
    cl.tint(x + d * 0.24 * h, base - 0.905 * h, 0.020 * h, 0.018 * h, '#120c0a', 0.95)


def bar3(cl, x0, y0, x1, y1, w0, w1, col, z0=0.0, square=False, k=0.0):
    """a round (or squared) beam with sawn ends from (x0, y0) to (x1, y1), w0 / w1 = half its width"""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n

    def fn(X_, Y_):
        t = ((X_ - x0) * ux + (Y_ - y0) * uy) / n
        w = w0 + (w1 - w0) * np.clip(t, 0, 1)
        u = ((Y_ - y0) * ux - (X_ - x0) * uy) / w
        c = np.sqrt(np.clip(1 - u * u, 0, 1)) if not square else np.clip((1 - np.abs(u)) / 0.22, 0, 1) ** 0.5 * 0.55 + 0.25
        return np.where((np.abs(u) < 1) & (t > 0) & (t < 1), z0 + w * c, -9.0)
    q = max(w0, w1)
    cl.field(min(x0, x1) - q, min(y0, y1) - q, max(x0, x1) + q, max(y0, y1) + q, fn, k, col)


def rope3(cl, pts, w, col='#cdab74', sag=0.0, z0=0.0, n=10):
    """a laid rope through points (x, y); sag = how far each piece hangs through"""
    out = []
    for (a, b) in zip(pts[:-1], pts[1:]):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        for i in range(n):
            t = i / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 4 * sag * L_ * t * (1 - t), z0, w))
    out.append((pts[-1][0], pts[-1][1], z0, w))
    cl.limb(out, 0, col, 1)


def wrap3(cl, x, y, ux, uy, w, r, col='#cdab74', turns=3, z0=0.0):
    """turns of rope round a beam: (x, y) on its axis, (ux, uy) = its direction, w = half its width"""
    for i in range(turns):
        a, b = x + ux * r * 1.8 * (i - (turns - 1) / 2), y + uy * r * 1.8 * (i - (turns - 1) / 2)
        cl.limb([(a - uy * w * 1.04 * math.sin(f), b + ux * w * 1.04 * math.sin(f), z0 + w * math.cos(f), r) for f in np.linspace(-1.5, 1.5, 9)], 0, col, 2)


def heap3(cl, x, base, rx, ry, col, seed=1, rough=0.10, z0=0.0, top=None):
    """a heap of earth or stones with a broken surface"""
    ph = np.random.default_rng(seed).random(2)
    a, b = KS.tile(1.5, 93), KS.tile(1.0, 94)

    def fn(X_, Y_):
        u, v = (X_ - x) / rx, (base - Y_) / ry
        n_ = KS.samp(a, X_ * 0.9 / max(ry, 0.02) * 0.06 + ph[0], Y_ * 0.9 / max(ry, 0.02) * 0.06 + ph[1])
        m_ = KS.samp(b, X_ * 1.6 + ph[1], Y_ * 1.6 + ph[0])
        q = 1 - np.abs(u) ** 2.2 - np.clip(v, 0, 9) ** 1.8 - np.clip(-v, 0, 9) ** 2 * 4 + rough * n_
        return np.where(q > 0, z0 + 0.8 * ry * np.sqrt(np.clip(q, 0, 2)) + 0.10 * ry * n_ + 0.03 * ry * m_, -9.0)
    cl.field(x - 1.25 * rx, base - 1.4 * ry, x + 1.25 * rx, base + 0.6 * ry, fn, 0.0, col)


def figtree3(cv, x, base, s, leaf='#4f7a34', bark='#7a624c', seed=7, haze=None, st=None):
    """A banyan: a bundle of trunks, wide arms, roots that hang down from the arms, a broad crown.  s = its height."""
    st = st or {}
    r = np.random.default_rng(seed)
    P = lambda a, b: (x + a * s, base - b * s)
    back = [(P(-0.62 + 1.24 * r.random(), 0) [0], base - s * (0.66 + 0.22 * r.random()), s * (0.085 + 0.05 * r.random()), 0.3 * r.random()) for _ in range(20)]
    KS.crown(cv, back, darken(leaf, 0.35), seed + 1, 0.36, 0.60, 0.16)
    t = Clay(x - 0.85 * s, base - 1.0 * s, x + 0.85 * s, base + 0.06 * s, bark)
    hang = [(-0.60, 0.70), (-0.50, 0.68), (-0.42, 0.67), (-0.33, 0.64), (0.31, 0.64), (0.40, 0.66), (0.47, 0.68), (0.58, 0.70), (0.64, 0.72), (-0.25, 0.62), (0.24, 0.62)]
    for i, (a, b) in enumerate(hang):
        q = 0.006 + 0.010 * (i % 3 == 0)
        e = 0.0 if i % 3 == 0 else 0.10 + 0.32 * r.random()
        t.limb([P(a, b) + (-0.02 * s, q * s), P(a + 0.012 * (r.random() - 0.5), (b + e) / 2) + (-0.02 * s, q * s * 0.8), P(a + 0.02 * (r.random() - 0.5), e) + (-0.02 * s, q * s * (1.3 if e == 0 else 0.4))], 0, darken(bark, 0.12), 3)
    for (a, b, u, v, q) in ((-0.10, 0.44, -0.62, 0.74, 0.045), (0.10, 0.44, 0.62, 0.74, 0.045), (-0.04, 0.46, -0.30, 0.82, 0.040), (0.05, 0.46, 0.26, 0.84, 0.040)):
        t.limb([P(a, b) + (0.02 * s, q * s), P(0.55 * a + 0.45 * u, 0.42 * b + 0.58 * v) + (0.02 * s, 0.8 * q * s), P(u, v) + (0, 0.4 * q * s)], 0.02 * s)
    for (a, q, l_) in ((-0.115, 0.050, -0.05), (-0.045, 0.070, 0.0), (0.040, 0.066, 0.01), (0.110, 0.046, 0.05), (0.0, 0.055, 0.0)):
        t.limb([P(a * 1.5, -0.01) + (0.0, q * 1.35 * s), P(a, 0.12) + (0.02 * s, q * s), P(a * 0.75 + 0.3 * l_, 0.32) + (0.02 * s, 0.85 * q * s), P(a * 1.2 + l_, 0.50) + (0.0, 0.8 * q * s)], 0.022 * s)
    t.wave(lambda X_, Y_: 0.008 * s * np.sin(X_ / s * 150 + 5 * KS.samp(KS.tile(1.6, 91), X_ / s * 0.4, Y_ / s * 0.15)))
    t.fire(cv, line=0.35, haze=haze, **st)
    front = [(x + s * (-0.66 + 1.32 * r.random()), base - s * (0.76 + 0.20 * r.random() ** 1.5), s * (0.080 + 0.055 * r.random()), r.random()) for _ in range(34)]
    front = [(a, b + 0.35 * abs(a - x) ** 2 / s, c, d) for (a, b, c, d) in front]
    KS.crown(cv, front, leaf, seed + 2, 0.36, 0.58, 0.34)


def clasp3(cl, x, y, s, g=1, skin='#c08a60', z0=0.0, sleeve='#3f62a8', nail=None):
    """One of two hands that hold a ball of earth between them, seen from outside: (x, y) = middle of the ball, s = size, g = 1 the hand that comes
    from the lower left, -1 from the lower right.  The four fingers lie one below the other round the front of the ball, the thumb on its rim."""
    P = lambda a, b, c=0.0, q=0.0: (x - g * a * s, y + b * s, z0 + c * s, q * s)
    J = lambda pts, k=0.0, col=skin, n=6, flat=1.0: cl.limb([P(*p) for p in pts], k * s, col, n, flat)
    E = lambda a, b, c, rx, ry, rz, ang=0.0, k=0.0, col=skin: cl.ell(*P(a, b, c)[:3], rx * s, ry * s, rz * s, g * ang, k * s, col)
    nail = nail or mix(lighten(skin, 0.30), '#f0b8a8', 0.45)
    dark = darken(skin, 0.45)
    if sleeve is not None:                                                                          # sleeve with folds, cuff
        J([(0.78, 0.60, -0.02, 0.190), (0.56, 0.395, -0.01, 0.165), (0.385, 0.245, 0.0, 0.135)], 0.0, sleeve, 6)
        a0, b0, a1, b1 = 0.78, 0.60, 0.385, 0.245
        n_ = math.hypot(a1 - a0, b1 - b0)
        ux, uy = (a1 - a0) / n_, (b1 - b0) / n_

        def folds(X_, Y_):
            a, b = -g * (X_ - x) / s - a0, (Y_ - y) / s - b0
            t, u = a * ux + b * uy, b * ux - a * uy
            q = 0.0095 * np.cos(27 * t + 5 * np.sin(u * 5 + 1) + 16 * u * u) + 0.0045 * np.cos(52 * t - 9 * u + 2)
            return s * q * np.clip((n_ * 0.90 - t) / 0.06, 0, 1)
        cl.wave(folds)
        c = (a1 - 0.012, b1 - 0.010)
        cl.limb([P(c[0] - uy * u, c[1] + ux * u, 0.140 * math.sqrt(max(0.0, 1 - (u / 0.134) ** 2)) - 0.01, 0.025) for u in np.linspace(-0.126, 0.126, 11)], 0.004 * s, darken(sleeve, 0.10), 3)
    J([(0.400, 0.255, -0.02, 0.086), (0.315, 0.180, 0.0, 0.083), (0.255, 0.120, 0.01, 0.092)], 0.0)                 # wrist
    E(0.215, 0.068, 0.010, 0.128, 0.098, 0.085, -38, 0.05)                                          # back of the hand
    E(0.235, 0.020, -0.005, 0.070, 0.060, 0.060, -40, 0.04)
    # thumb: over the far rim of the ball
    J([(0.270, 0.055, 0.02, 0.052), (0.262, -0.030, 0.030, 0.043), (0.222, -0.095, 0.035, 0.038), (0.176, -0.128, 0.030, 0.029)], 0.030)
    F = (((0.180, -0.006, 0.050, 0.0385), (0.105, 0.004, 0.098, 0.0355), (0.036, 0.026, 0.110, 0.0325), (-0.022, 0.044, 0.094, 0.0250)),
         ((0.158, 0.054, 0.062, 0.0395), (0.080, 0.068, 0.112, 0.0365), (0.004, 0.090, 0.120, 0.0330), (-0.058, 0.103, 0.100, 0.0255)),
         ((0.146, 0.112, 0.055, 0.0380), (0.076, 0.130, 0.098, 0.0350), (0.008, 0.147, 0.104, 0.0315), (-0.046, 0.155, 0.086, 0.0245)),
         ((0.146, 0.164, 0.036, 0.0330), (0.088, 0.184, 0.072, 0.0300), (0.034, 0.195, 0.078, 0.0265), (-0.010, 0.198, 0.064, 0.0205)))
    for i, f in enumerate(F):
        J([(0.215 - 0.01 * i, 0.040 + 0.040 * i, 0.030, 0.034)] + list(f), 0.012)
        for q in (1, 2):                                                                             # knuckles: a swelling, fine creases
            a, b, _, w = f[q]
            p = P(a + 0.004, b)
            cl.push(p[0], p[1], 0.026 * s, 0.030 * s, 0.0045 * s)
            for (e, dz) in ((-0.009, -0.0022), (0.0, -0.0030), (0.010, -0.0018)):
                p = P(a + e, b + 0.10 * e)
                cl.push(p[0], p[1], 0.0030 * s, 0.55 * w * s, dz * s, g * 8)
        (a0, b0, _, w0), (a1, b1, _, w1) = f[2:]
        an = math.degrees(math.atan2(b1 - b0, a0 - a1))
        p = P(a1 + 0.006, b1 - 0.004)
        cl.tint(p[0], p[1], 0.0235 * s, 0.0165 * s, dark, 0.55, g * an, 0.4)
        cl.push(p[0], p[1], 0.021 * s, 0.015 * s, -0.0022 * s, g * an, 4.0)
        cl.tint(p[0] + 0.001 * s * g, p[1], 0.0205 * s, 0.0140 * s, nail, 1.0, g * an, 0.25)
    for (a, b) in ((0.176, 0.000), (0.162, 0.056), (0.150, 0.112), (0.152, 0.164)):                  # the knuckles of the fist
        p = P(a + 0.016, b)
        cl.push(p[0], p[1], 0.030 * s, 0.026 * s, 0.010 * s)
    for i, (a, b) in enumerate(((0.235, 0.030), (0.228, 0.066), (0.226, 0.104))):                    # sinews between them
        p = P(a, b)
        cl.push(p[0], p[1], 0.055 * s, 0.0085 * s, -0.0070 * s, g * -(28 - 8 * i))
    p = P(0.186, -0.122)
    cl.push(p[0], p[1], 0.020 * s, 0.014 * s, -0.002 * s, g * 34, 4.0)
    cl.tint(p[0], p[1], 0.0230 * s, 0.0165 * s, nail, 0.9, g * 32, 0.3)


def palm3(cl, x, y, s, g=1, skin='#d8a47c', z0=0.0, sleeve=None):
    """One of our own two open hands, held side by side: (x, y) = the hollow between them, s = size, g = 1 the left hand, -1 the right one.
    The arms come from below, the fingers point away from us and bend up at the tips, the thumbs lie outside."""
    P = lambda a, b, c=0.0, q=0.0: (x - g * a * s, y + b * s, z0 + c * s, q * s)
    J = lambda pts, k=0.0, col=skin, n=6, flat=1.0: cl.limb([P(*p) for p in pts], k * s, col, n, flat)
    E = lambda a, b, c, rx, ry, rz, ang=0.0, k=0.0, col=skin: cl.ell(*P(a, b, c)[:3], rx * s, ry * s, rz * s, g * ang, k * s, col)
    pink = mix(skin, '#e88a78', 0.35)
    # fingers first: they rise behind the palm.  little finger inside, index outside
    F = (((0.052, -0.055, 0.045, 0.0300), (0.050, -0.125, 0.055, 0.0275), (0.046, -0.180, 0.080, 0.0250), (0.040, -0.218, 0.108, 0.0205)),
         ((0.112, -0.070, 0.045, 0.0345), (0.114, -0.160, 0.052, 0.0315), (0.108, -0.226, 0.080, 0.0285), (0.098, -0.272, 0.112, 0.0230)),
         ((0.178, -0.066, 0.045, 0.0355), (0.186, -0.164, 0.052, 0.0325), (0.182, -0.236, 0.080, 0.0295), (0.170, -0.286, 0.112, 0.0238)),
         ((0.243, -0.040, 0.045, 0.0350), (0.259, -0.128, 0.052, 0.0320), (0.260, -0.196, 0.078, 0.0290), (0.250, -0.244, 0.108, 0.0232)))
    for i, f in enumerate(F):
        a, b, c, q = f[0]
        J([(0.60 * a + 0.06, 0.060, 0.030, 0.036)] + list(f), 0.010)
        for q in (1, 2):
            a, b, _, w = f[q]
            for e in (-0.006, 0.006):
                p = P(a, b + 0.012 + e)
                cl.push(p[0], p[1], 0.75 * w * s, 0.0030 * s, -0.0045 * s, g * (4 - 4 * i))
        a, b, _, w = f[3]
        p = P(a + 0.002, b + 0.012)
        cl.tint(p[0], p[1], 0.95 * w * s, 1.35 * w * s, pink, 0.55, 0, 0.9)
    E(0.145, 0.060, 0.0, 0.140, 0.150, 0.075, 6, 0.030)                                              # palm
    J([(0.215, 0.185, 0.020, 0.062), (0.268, 0.095, 0.050, 0.074), (0.288, 0.020, 0.058, 0.054)], 0.060)                                       # ball of the thumb
    J([(0.290, 0.050, 0.060, 0.056), (0.338, -0.040, 0.075, 0.046), (0.352, -0.112, 0.085, 0.041), (0.338, -0.172, 0.098, 0.030)], 0.022)     # thumb
    for e in (-0.006, 0.006):
        p = P(0.342, -0.052 + e)
        cl.push(p[0], p[1], 0.034 * s, 0.0032 * s, -0.0045 * s, g * 12)
    p = P(0.342, -0.150)
    cl.tint(p[0], p[1], 0.028 * s, 0.038 * s, pink, 0.5, 0, 0.9)
    J([(0.108, 0.190, 0.012, 0.056), (0.066, 0.095, 0.028, 0.058), (0.056, 0.010, 0.030, 0.040)], 0.055)                                       # edge of the hand
    J([(0.155, 0.150, 0.004, 0.092), (0.165, 0.250, 0.010, 0.090), (0.192, 0.360, 0.010, 0.092), (0.235, 0.520, 0.006, 0.106), (0.285, 0.720, 0.0, 0.122)], 0.060)               # wrist and arm
    for (a, b, rx, an) in ((0.160, 0.232, 0.078, 6), (0.163, 0.250, 0.080, 6)):                      # creases at the wrist
        p = P(a, b)
        cl.push(p[0], p[1], rx * s, 0.0032 * s, -0.0045 * s, g * an)
    for (a, b, rx, an) in ((0.222, 0.075, 0.085, 74), (0.130, 0.000, 0.080, -8), (0.120, 0.045, 0.080, -22)):   # lines of the palm
        p = P(a, b)
        cl.push(p[0], p[1], rx * s, 0.0050 * s, -0.0060 * s, g * an)
    if sleeve is not None:
        J([(0.225, 0.480, 0.012, 0.122), (0.262, 0.600, 0.012, 0.138), (0.300, 0.760, 0.012, 0.150)], 0.0, sleeve)
        cl.wave(lambda X_, Y_: 0.008 * s * np.cos((Y_ - y) / s * 60 + 10 * (X_ - x) / s) * ((Y_ - y) / s > 0.50))
        cl.limb([P(0.222 + u, 0.452 + 0.10 * u, 0.128 * math.sqrt(max(0.0, 1 - (u / 0.130) ** 2)), 0.022) for u in np.linspace(-0.122, 0.122, 9)], 0.004 * s, lighten(sleeve, 0.12), 3)


def soil3(cl, x, y, rx, ry, col='#4a2f1c', z0=0.0, seed=5):
    """a handful of dark earth: a mound of crumbs"""
    r = np.random.default_rng(seed)
    a_, b_ = KS.tile(1.2, 81), KS.tile(1.9, 82)

    def fn(X_, Y_):
        u, v = (X_ - x) / rx, (Y_ - y) / ry
        n1 = KS.samp(a_, X_ / rx * 0.21, Y_ / rx * 0.21)
        n2 = KS.samp(b_, X_ / rx * 0.11 + 0.3, Y_ / rx * 0.11)
        q = 1 - np.abs(u) ** 2.3 - np.abs(v) ** 2.3 + 0.10 * n2
        return np.where(q > 0, z0 + 0.62 * ry * np.sqrt(np.clip(q, 0, 2)) + 0.030 * ry * n1 * 2 + 0.035 * ry * n2, -9.0)
    cl.field(x - 1.2 * rx, y - 1.2 * ry, x + 1.2 * rx, y + 1.2 * ry, fn, 0.0, col)
    for i in range(110):                                                                             # crumbs
        a, q = 6.283 * r.random(), math.sqrt(r.random()) * 0.98
        px, py = x + rx * q * math.cos(a), y + ry * q * math.sin(a)
        e = rx * (0.018 + 0.040 * r.random() ** 2)
        z = cl.at(px, py)
        if z > -5:
            cl.ell(px, py, z - 0.3 * e, e * (1 + 0.4 * r.random()), e * 0.85, e, 180 * r.random(), 0, mix(col, ('#7a5234', '#2c1a10', '#8c6644')[i % 3], 0.35 + 0.3 * r.random()), p=2.4)


def frond3(cl, x, y, z, l, w, ang, col, bend=0.0, veins=5, cup=0.4, lobe=0.0):
    """a leaf that grows from (x, y) in the direction ang (degrees, 0 = to the right, 90 = up): midrib, side veins, a blade that arches and hangs;
    lobe > 0 = with round lobes like an oak"""
    ca, sa = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    U1, W1 = Clay.way([(0, 0.02), (0.10, 0.42), (0.30, 0.90), (0.48, 1.0), (0.68, 0.80), (0.85, 0.45), (0.96, 0.12), (1.0, 0.01)], 8).T

    def fn(X_, Y_):
        dx, dy = X_ - x, Y_ - y
        u = (dx * ca + dy * sa) / l
        v = (dy * ca - dx * sa) / w - bend * l / w * np.clip(u, 0, 1.2) ** 2
        f = np.maximum(np.interp(u, U1, W1), 1e-3)
        a = np.abs(v)
        if lobe:
            f = f * (1.06 - lobe * (0.5 + 0.5 * np.cos(2 * math.pi * (4.2 * (u - 0.22 * a) + 0.42))) ** 1.6)
        r_ = a / f
        side = np.abs(np.modf(np.clip(u - 0.30 * a, 0, 2) * (veins + 1.0) + 0.02)[0] - 0.5) * 2                 # 1 on a side vein
        zz = z + w * (cup * (1 - r_ ** 2) + 0.55 * np.sin(np.clip(u, 0, 1) * math.pi) - 0.13 * np.exp(-(a / 0.055) ** 2) - 0.050 * np.clip((side - 0.80) / 0.20, 0, 1) * (r_ < 0.94) + 0.06 * np.cos(side * 3.14) * r_)
        return np.where((u > 0) & (u < 1) & (r_ < 1), zz, -9.0)
    q = l * 1.1 + w
    cl.field(x - q, y - q, x + q, y + q, fn, 0.0, col)

    def light(X_, Y_):
        dx, dy = X_ - x, Y_ - y
        u = (dx * ca + dy * sa) / l
        v = (dy * ca - dx * sa) / w - bend * l / w * np.clip(u, 0, 1.2) ** 2
        return np.where((u > 0) & (u < 0.97) & (np.abs(v) < 0.045), 0.42, 0.0)
    cl.stain(lambda X_, Y_: light(X_, Y_) * (np.abs(cl.z[cl._w(x - q, y - q, x + q, y + q)] - 0) < 5), x - q, y - q, x + q, y + q)


def sprig3(cl, x, base, h, leaf='#6fb23a', stem='#7fae4a', z0=0.0, lean=0.03, pairs=((0.40, 0.34, 18), (0.70, 0.40, 34), (0.97, 0.26, 58)), wide=0.42, seed=2, lobe=0.0):
    """a seedling whose leaves sit on the stem: pairs = (place on the stem, length of the leaf, angle over the horizontal)"""
    r = np.random.default_rng(seed)
    at_ = lambda t: (x + lean * h * math.sin(t * 2.6), base - h * t)
    cl.limb([at_(t) + (z0, h * (0.026 - 0.012 * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)], 0, stem, 6)
    for i, (t, l, a) in enumerate(pairs):
        for g in (1, -1):
            px, py = at_(max(0.0, t - (0.0 if g > 0 else 0.035)))
            an = a + 8 * (r.random() - 0.5)
            ex, ey = px + g * 0.075 * h * math.cos(math.radians(an + 10)), py - 0.075 * h * math.sin(math.radians(an + 10))
            cl.limb([(px, py, z0 + 0.004 * h, 0.0150 * h), ((px + ex) / 2, (py + ey) / 2 - 0.004 * h, z0 + 0.010 * h, 0.0115 * h), (ex, ey, z0 + 0.012 * h, 0.0100 * h)], 0.004 * h, stem, 4)
            frond3(cl, ex - g * 0.006 * h, ey + 0.002 * h, z0 + 0.012 * h + 0.01 * h * i, l * h * (1.0 + 0.08 * (r.random() - 0.5)), wide * 0.5 * l * h, an if g > 0 else 180 - an, mix(leaf, ('#a6d850', '#4f9432')[int(g > 0)], 0.28 + 0.10 * i), bend=g * (0.34 + 0.10 * r.random()), lobe=lobe)
    px, py = at_(1.0)
    for (a, l) in ((78, 0.13), (108, 0.11), (92, 0.15)):                                            # the bud at the top
        frond3(cl, px, py + 0.01 * h, z0 + 0.03 * h, l * h, 0.026 * h, a, lighten(leaf, 0.28), veins=2)

ICONS = {}


# ====================================================================== helpers
def _soft(im, soft):
    a = np.asarray(im, np.float32) / 255.0
    return ndi.gaussian_filter(a, soft * U / 384.0) if soft else a


def strokes(segs, w, soft=0.6):
    """One mask holding many straight segments [((x0, y0), (x1, y1)), ...] of width w."""
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for (a, b) in segs:
        d.line([(X0 + a[0] * U, a[1] * U), (X0 + b[0] * U, b[1] * U)], fill=255, width=max(1, int(round(w * U))))
    return _soft(im, soft)


def dots(pts, r, soft=0.6):
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for (x, y) in pts:
        d.ellipse([X0 + (x - r) * U, (y - r) * U, X0 + (x + r) * U, (y + r) * U], fill=255)
    return _soft(im, soft)


def polys(lst, soft=0.6):
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    for pts in lst:
        d.polygon([(X0 + x * U, y * U) for x, y in pts], fill=255)
    return _soft(im, soft)


def boxes(lst, soft=0.6):
    return polys([[(a, b), (c, b), (c, d), (a, d)] for (a, b, c, d) in lst], soft)


def taper(p0, p1, w0, w1, soft=0.6):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1e-6
    nx, ny = -dy / L, dx / L
    return poly([(p0[0] + nx * w0 / 2, p0[1] + ny * w0 / 2), (p1[0] + nx * w1 / 2, p1[1] + ny * w1 / 2),
                 (p1[0] - nx * w1 / 2, p1[1] - ny * w1 / 2), (p0[0] - nx * w0 / 2, p0[1] - ny * w0 / 2)], soft)


def smooth(pts, n=6):
    """Catmull-Rom interpolation of a polyline."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 +
                                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def ribbon(pts, w0, w1, soft=0.6):
    """Smooth band along a polyline whose width tapers from w0 to w1."""
    P = smooth(pts, 8)
    n = len(P)
    A, B = [], []
    for i, p in enumerate(P):
        a, b = P[max(i - 1, 0)], P[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1e-6
        nx, ny = -dy / d, dx / d
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        A.append((p[0] + nx * w, p[1] + ny * w))
        B.append((p[0] - nx * w, p[1] - ny * w))
    return poly(A + B[::-1], soft)


def tex(cv, col, amt=0.2, scale=14, octaves=3):
    n = noise(cv.rng, scale, octaves)
    return np.clip(full3(col) * (1 - amt / 2 + amt * n[..., None]), 0, 1)


def fist(cx, cy, s, ang=0.0):
    """Mask of a raised fist (fingers towards the viewer) centred on (cx, cy), forearm running down off the picture."""
    m = union(rrect(cx - s * 0.45, cy - s * 0.4, cx + s * 0.45, cy + s * 0.4, s * 0.2),
              ell(cx - s * 0.42, cy - s * 0.05, s * 0.14, s * 0.28),
              taper((cx, cy + s * 0.2), (cx - s * 0.1, cy + s * 3.0), s * 0.55, s * 0.72))
    return rot(m, ang, cx, cy)


def acacia(cv, cx, base, s, col='#3a2818'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, cx, base, s, mix(col, '#5a6a2e', 0.45), col, half=0.50, top=0.68, thick=0.11)


def cypress(cv, cx, base, s, leaf='#274f33'):
    m = poly([(cx - s * 0.1, base), (cx - s * 0.12, base - s * 0.45), (cx - s * 0.06, base - s * 0.82), (cx, base - s),
              (cx + s * 0.06, base - s * 0.82), (cx + s * 0.12, base - s * 0.45), (cx + s * 0.1, base)], soft=1.5)
    cv.shape(m, leaf, bevel=s * 0.07, depth=1.2, shadow=0.2)


# ====================================================================== scenes
def hz_legacy_cradle():
    cv = Canvas(7101)
    K.sky(cv, 'dawn', horizon=0.7, sun=(0.63, 0.68, 0.1, '#ffd27a'), clouds=0.25)
    K.rays(cv, 0.63, 0.68, n=10, strength=0.3)
    K.land(cv, '#c09a48', 0.7, haze_col='#f7b68a', haze=0.6)
    cv.mul(band(0.7, 1.01) * np.clip((noise(cv.rng, 40, 2) - 0.5) * 3, 0, 1), 0.25)
    for (x, s) in [(0.1, 0.22), (0.9, 0.26)] + ([(-0.14, 0.24), (1.13, 0.2)] if WIDE else []):
        acacia(cv, x, 0.73, s)
    # left: raised fist gripping a spear with an obsidian point
    cv.shape(rect(0.228, 0.42, 0.252, 0.8), '#7a5232', bevel=0.007, shadow=0.35)
    sp = inter(ell(0.19, 0.37, 0.095, 0.15), ell(0.29, 0.37, 0.095, 0.15))
    cv.shape(sp, '#2c2a36', bevel=0.02, depth=1.4, gloss=0.9, shadow=0.4)
    cv.shape(strokes([((0.226, 0.49), (0.254, 0.5)), ((0.226, 0.5), (0.254, 0.51))], 0.005), '#c9a870', bevel=0, shadow=0, outline=0.3)
    # centre: fist holding up a flint hand axe
    ax = union(ell(0.5, 0.45, 0.09, 0.075), poly([(0.413, 0.44), (0.5, 0.2), (0.587, 0.44)], soft=2.0))
    cv.shape(ax, '#b8a078', bevel=0.03, depth=1.3, gloss=0.45, shadow=0.45)
    cv.mul(dots([(0.47, 0.33), (0.53, 0.39), (0.48, 0.44), (0.52, 0.28), (0.5, 0.48)], 0.02, 1.5) * ax, 0.22)
    # right: string of shell beads hanging from the fist
    pts = [(0.77 + 0.115 * math.cos(math.radians(a)), 0.62 + 0.13 * math.sin(math.radians(a))) for a in range(0, 360, 20)]

    def beads(front):
        for i, p in enumerate(pts):
            if (p[1] > 0.62) == front:
                cv.shape(ell(p[0], p[1], 0.024, 0.021), '#f2ead6' if i % 2 else '#c0502c', bevel=0.012, gloss=0.6, shadow=0.3, ow=0.007)
    beads(False)
    # three fists of three skin tones, rising from below
    for (x, y, a, sk) in ((0.24, 0.6, 6, '#c8946a'), (0.5, 0.55, 0, '#9a6a44'), (0.77, 0.58, -6, '#6a4028')):
        cv.shape(fist(x, y, 0.2, a), sk, bevel=0.03, gloss=0.3, shadow=0.45)
        cv.mul(rot(strokes([((x - 0.05, y - 0.01 + 0.035 * k), (x + 0.07, y - 0.01 + 0.035 * k)) for k in range(3)] + [((x - 0.09, y - 0.03), (x + 0.02, y - 0.045))], 0.006), a, x, y), 0.35)
    beads(True)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_cradle'] = hz_legacy_cradle


def hz_legacy_megaliths():
    cv = Canvas(7102)
    K.sky(cv, 'dawn', horizon=0.5, sun=(0.5, 0.48, 0.06, '#fff0b0'), clouds=0.3)
    K.rays(cv, 0.5, 0.48, n=12, strength=0.3)
    K.land(cv, '#5f8a48', 0.5, haze_col='#f7b68a', haze=0.5)
    K.hills(cv, 0.8, '#d6a868', amp=0.025)
    # winding path towards the solstice sunrise
    cv.shape(ribbon([(0.5, 1.06), (0.64, 0.86), (0.42, 0.71), (0.56, 0.58), (0.5, 0.505)], 0.15, 0.012), '#ece0bc',
             bevel=0.012, shadow=0.15, outline=0.3, gloss=0.1)
    # stone circle (left)
    cx, cy, rx, ry = 0.24, 0.62, 0.15, 0.045
    for front in (False, True):
        for a in range(0, 360, 30):
            s_ = math.sin(math.radians(a))
            if (s_ > 0) != front:
                continue
            x, y = cx + rx * math.cos(math.radians(a)), cy + ry * s_
            h = 0.075 + 0.02 * s_
            cv.shape(rrect(x - 0.016, y - h, x + 0.016, y, 0.006), K.GRANITE if front else '#7a7a84', bevel=0.01, shadow=0.3)
    cv.shape(rrect(cx - 0.05, cy + ry - 0.11, cx + 0.05, cy + ry - 0.085, 0.006), '#9a9aa2', bevel=0.008, shadow=0.3)
    # grassy passage mound (right) with white quartz kerb and dark entrance
    mx, my = 0.77, 0.655
    dome = ell(mx, my, 0.18, 0.12) * band(-1, my)
    cv.shape(dome, '#6fa04c', bevel=0.05, depth=1.2, gloss=0.15)
    cv.shape(dome * band(my - 0.035, my + 0.01), '#f2f0ea', bevel=0.008, shadow=0, outline=0.3)
    cv.shape(rect(mx - 0.026, my - 0.06, mx + 0.026, my), '#14100c', bevel=0.006, depth=-1, shadow=0, gloss=0)
    cv.shape(rect(mx - 0.04, my - 0.075, mx + 0.04, my - 0.055), '#a8a8a0', bevel=0.006, shadow=0.2)
    # ring of small desert stones (front)
    for a in sorted(range(0, 360, 36), key=lambda a: math.sin(math.radians(a))):
        x, y = 0.26 + 0.14 * math.cos(math.radians(a)), 0.885 + 0.04 * math.sin(math.radians(a))
        cv.shape(ell(x, y - 0.018, 0.02, 0.026), '#a86a3c', bevel=0.012, gloss=0.3, shadow=0.35)
    cv.shape(ell(0.26, 0.86, 0.022, 0.045), '#b8784a', bevel=0.014, gloss=0.3, shadow=0.35)
    if WIDE:
        for x in (-0.12, 1.12):
            cv.shape(rrect(x - 0.025, 0.5, x + 0.025, 0.66, 0.01), K.GRANITE, bevel=0.012, shadow=0.3)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_megaliths'] = hz_legacy_megaliths


def hz_legacy_tablets():
    cv = Canvas(7103)
    cv.fill(tex(cv, '#4a2e1c', 0.25, 10))
    cv.mul(strokes([((XMIN, y), (XMAX, y)) for y in np.arange(0.06, 0.9, 0.07)], 0.004), 0.3)
    door = union(rect(0.36, 0.32, 0.64, 0.9), ell(0.5, 0.32, 0.14, 0.12))
    cv.shape(sub(union(rect(0.32, 0.32, 0.68, 0.9), ell(0.5, 0.32, 0.18, 0.16)), door), '#8a5a3a', bevel=0.02, shadow=0.4)
    cv.over(vgrad('#fff2c8', '#e8a850', 0.2, 0.9), door)
    cv.shape(band(0.88, 1.01), vgrad('#5a3a22', '#24160c', 0.88, 1.0), bevel=0, shadow=0, outline=0.3, grad=0)
    cv.add('#ffcf80', poly([(0.36, 0.88), (0.64, 0.88), (0.78, 1.0), (0.22, 1.0)], soft=6) * 0.45)
    # shelves of clay tablets
    sides = [(0.06, 0.31), (0.69, 0.94)] + ([(-0.24, 0.0), (1.0, 1.24)] if WIDE else [])
    for (x0, x1) in sides:
        for y in (0.36, 0.6, 0.84):
            bx, n = [], int((x1 - x0) / 0.042)
            for i in range(n):
                xa = x0 + (x1 - x0) * i / n + 0.004
                bx.append((xa, y - 0.07 - 0.04 * cv.rng.random(), xa + (x1 - x0) / n - 0.008, y))
            cv.shape(boxes(bx), tex(cv, '#c0844e', 0.35, 30, 2), bevel=0.01, gloss=0.2, shadow=0.35, ow=0.008)
            cv.shape(rect(x0 - 0.012, y, x1 + 0.012, y + 0.024), '#6a3e20', bevel=0.008, shadow=0.4)
    # the law stele standing in the doorway
    st = union(rect(0.43, 0.42, 0.57, 0.9), ell(0.5, 0.42, 0.07, 0.07))
    cv.shape(st, '#2c2e34', bevel=0.022, gloss=0.55, shadow=0.5)
    cv.shape(union(X.figure(0.47, 0.52, 0.1), X.figure(0.535, 0.52, 0.12, arm='out')), '#555862', bevel=0.006, shadow=0, outline=0.3)
    rows = [((0.445 + 0.03 * k + 0.004 * (r % 2), 0.56 + 0.032 * r), (0.465 + 0.03 * k + 0.004 * (r % 2), 0.56 + 0.032 * r)) for r in range(10) for k in range(4)]
    cv.over('#9a9ca6', strokes(rows, 0.006) * st * 0.75)
    # oil lamp
    cv.add('#ffb050', np.clip(1 - np.hypot(XN - 0.2, YN - 0.88) / 0.4, 0, 1) ** 2 * 0.6)
    cv.shape(union(ell(0.19, 0.92, 0.07, 0.03), poly([(0.22, 0.9), (0.29, 0.895), (0.29, 0.915), (0.22, 0.935)])), '#b5673c', bevel=0.02, gloss=0.4, shadow=0.4)
    K.flame(cv, 0.285, 0.895, 0.09)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_tablets'] = hz_legacy_tablets


def hz_legacy_rome():
    cv = Canvas(7104)
    K.sky(cv, 'noon', horizon=0.64, clouds=0.3)
    K.hills(cv, 0.6, '#8a9a8a', amp=0.03)
    K.land(cv, '#a89a62', 0.64, haze_col='#f3d9a0', haze=0.4)
    # Pantheon-like rotunda at the end of the road
    cv.shape(rect(0.33, 0.49, 0.67, 0.645), '#d9ccb0', bevel=0.02)
    K.dome(cv, 0.5, 0.495, 0.16, 0.12, '#c4baa8', finial=None, gloss=0.4)
    cv.shape(poly([(0.385, 0.53), (0.5, 0.475), (0.615, 0.53)]), '#e8dcc0', bevel=0.012)
    K.columns(cv, 0.395, 0.605, 0.53, 0.645, n=6, col='#efe6d2')
    # baths: brick block with great arched windows
    for (bx0, bx1) in [(0.69, 0.95)] + ([(1.0, 1.26), (-0.27, 0.05)] if WIDE else []):
        cv.shape(rect(bx0, 0.47, bx1, 0.645), '#c27a52', bevel=0.016)
        cv.shape(rect(bx0 - 0.01, 0.455, bx1 + 0.01, 0.48), '#d89a72', bevel=0.008)
        for i in range(3):
            x = bx0 + (bx1 - bx0) * (i + 0.5) / 3
            cv.shape(union(rect(x - 0.026, 0.53, x + 0.026, 0.62), ell(x, 0.53, 0.026)), '#3a2420', bevel=0.006, shadow=0, gloss=0)
    # the straight paved road
    road = poly([(0.47, 0.645), (0.53, 0.645), (0.88, 1.02), (0.16, 1.02)])
    cv.shape(road, tex(cv, '#8a8580', 0.3, 30), bevel=0.01, shadow=0.2, outline=0.3, gloss=0.1)
    segs = []
    for j in range(9):
        t = (j / 9.0) ** 1.6
        y = 0.645 + 0.375 * t
        hw = 0.03 + 0.33 * t
        segs.append(((0.5 - hw, y), (0.5 + hw, y)))
        for k in range(1, 4):
            x = 0.5 - hw + 2 * hw * (k - 0.5 * (j % 2)) / 3.5
            segs.append(((x, y), (x, y + 0.012 + 0.05 * t)))
    cv.mul(strokes(segs, 0.006) * road, 0.4)
    # surveyor's groma: staff, cross arms and four plumb lines
    if WIDE:
        for x in (-0.12, 1.12):
            cypress(cv, x, 0.66, 0.3)
    cv.shape(rect(0.186, 0.37, 0.214, 0.97), '#9a6a3a', bevel=0.01, gloss=0.4, shadow=0.45)
    ends = [(0.075, 0.37), (0.325, 0.37), (0.15, 0.405), (0.25, 0.335)]
    cv.shape(union(line([ends[0], ends[1]], 0.022), line([ends[2], ends[3]], 0.022)), '#7a4e2a', bevel=0.008, gloss=0.4, shadow=0.4)
    cv.shape(strokes([(e, (e[0], 0.56 + 0.05 * (i % 2))) for i, e in enumerate(ends)], 0.006), '#2a2018', bevel=0, shadow=0.2, outline=0)
    for i, e in enumerate(ends):
        yb = 0.56 + 0.05 * (i % 2)
        cv.shape(poly([(e[0] - 0.024, yb), (e[0] + 0.024, yb), (e[0], yb + 0.06)], soft=1.2), '#e0a040', bevel=0.01, gloss=0.7, shadow=0.35)
    cv.shape(ell(0.2, 0.37, 0.022), '#c98a3a', bevel=0.01, gloss=0.7, shadow=0.2)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_rome'] = hz_legacy_rome


def rpt(p, deg, cx, cy):
    """Rotate a point the same way rot() rotates a mask."""
    a = math.radians(deg)
    dx, dy = p[0] - cx, p[1] - cy
    return (cx + dx * math.cos(a) + dy * math.sin(a), cy - dx * math.sin(a) + dy * math.cos(a))


def seal(cv, cx, cy, r, col='#b3261e'):
    m = ell(cx, cy, r * 0.92)
    for i in range(9):
        a = 2 * math.pi * i / 9 + 0.3
        m = union(m, ell(cx + r * 0.8 * math.cos(a), cy + r * 0.8 * math.sin(a), r * 0.3))
    cv.shape(m, col, bevel=r * 0.45, depth=1.3, gloss=0.6, shadow=0.4)
    cv.shape(ell(cx, cy, r * 0.55), darken(col, 0.1), bevel=r * 0.18, depth=-0.9, gloss=0.25, shadow=0, outline=0.3, ow=0.006)


def hz_legacy_letters():
    cv = Canvas(7105)
    K.interior(cv, '#10201e', '#3e6a60', cy=0.38)
    grain = 0.5 + 0.5 * np.sin(YN * 70 + noise(cv.rng, 4, 2) * 9)
    cv.over(np.clip(vgrad('#8a5530', '#3e200e', 0.62, 1.0) * (0.86 + 0.22 * grain[..., None]), 0, 1), band(0.62, 1.01, 1.0))
    cv.over('#c08a5a', band(0.615, 0.627) * 0.8)
    if WIDE:
        cv.shape(rect(-0.13, 0.36, -0.09, 0.62), '#efe6cc', bevel=0.012, shadow=0.4)
        K.flame(cv, -0.11, 0.36, 0.1)
        cv.add('#ffc070', np.clip(1 - np.hypot(XN + 0.11, YN - 0.36) / 0.45, 0, 1) ** 2 * 0.5)
    # three thick volumes
    for i, (col, x0, w) in enumerate([('#7a2a24', 0.07, 0.31), ('#2f5a3a', 0.09, 0.27), ('#33386a', 0.075, 0.29)]):
        y1 = 0.665 - i * 0.085
        cv.shape(rrect(x0, y1 - 0.08, x0 + w, y1, 0.012), col, bevel=0.02, gloss=0.35, shadow=0.45)
        cv.over(K.GOLD, union(rect(x0 + 0.03, y1 - 0.07, x0 + 0.042, y1 - 0.01), rect(x0 + w - 0.042, y1 - 0.07, x0 + w - 0.03, y1 - 0.01)) * 0.85)
        cv.shape(rect(x0 + w * 0.38, y1 - 0.058, x0 + w * 0.62, y1 - 0.024), '#1a1410', bevel=0.004, shadow=0, outline=0.2)
    # prism splitting a beam into a spectrum
    X.beam(cv, 0.3, 0.3, 0.535, 0.545, '#fff6e0', 0.014)
    ex, ey = 0.585, 0.56
    for k, c in enumerate(['#ff3a2a', '#ff9a2a', '#ffe23a', '#4ad04a', '#3a8aff', '#9a4aff']):
        cv.add(c, poly([(ex, ey), (XMAX + 0.05, 0.6 + 0.035 * k), (XMAX + 0.05, 0.635 + 0.035 * k)], soft=1.5) * 0.75)
    cv.shape(poly([(0.47, 0.625), (0.56, 0.46), (0.65, 0.625)]), '#cfeef6', bevel=0.022, gloss=0.9, shadow=0.35)
    # small brass telescope on its stand
    X.telescope(cv, 0.8, 0.6, 0.32, '#d8a840', ang=30)
    # sealed letters fanned out
    for a in (20, 5, -10):
        env = rot(rect(0.21, 0.69, 0.5, 0.85), a, 0.36, 0.97)
        cv.shape(env, '#f2e8d0', bevel=0.01, gloss=0.1, shadow=0.45)
        cv.mul(rot(strokes([((0.21, 0.69), (0.355, 0.78)), ((0.355, 0.78), (0.5, 0.69))], 0.006), a, 0.36, 0.97) * env, 0.3)
        p = rpt((0.355, 0.78), a, 0.36, 0.97)
        seal(cv, p[0], p[1], 0.032)
    # quill
    nib, tip = (0.6, 0.92), (0.86, 0.7)
    cv.shape(taper(nib, tip, 0.006, 0.012), '#d9cfb4', bevel=0.004, shadow=0.3)
    vane = poly([rpt(q, -math.degrees(math.atan2(tip[1] - nib[1], tip[0] - nib[0])), nib[0], nib[1]) for q in
                 [(nib[0] + 0.1, nib[1]), (nib[0] + 0.16, nib[1] - 0.035), (nib[0] + 0.33, nib[1] - 0.025), (nib[0] + 0.35, nib[1]), (nib[0] + 0.2, nib[1] + 0.03)]], soft=1.2)
    cv.shape(vane, '#eef0f4', bevel=0.012, gloss=0.3, shadow=0.35)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_letters'] = hz_legacy_letters


def hz_legacy_iron():
    cv = Canvas(7106)
    K.sky(cv, 'smog', ground='#4a4038', horizon=0.8, clouds=0.45)
    # steamship behind the quay: black hull and tall funnel
    K.puff(cv, 0.8, 0.3, 0.08, n=5, col='#3a3430', drift=(0.04, -0.04), a=0.7)
    cv.shape(strokes([((0.66, 0.68), (0.66, 0.26)), ((0.97, 0.68), (0.97, 0.26))], 0.01), '#3a3028', bevel=0, shadow=0.2)
    cv.shape(rect(0.56, 0.68, XMAX + 0.05, 0.8), '#22252a', bevel=0.012)
    cv.over('#e8e0d0', rect(0.56, 0.7, XMAX + 0.05, 0.712) * 0.85)
    cv.shape(rect(0.75, 0.36, 0.85, 0.69), '#24262c', bevel=0.022, gloss=0.35)
    cv.over('#b8402a', rect(0.75, 0.42, 0.85, 0.46) * 0.9)
    # bridge tower with pointed arches and its cables
    tx = 0.25
    cv.shape(strokes([((tx, 0.35), (XMIN - 0.05, 0.62)), ((tx, 0.35), (0.62, 0.66))], 0.008), '#3a3430', bevel=0, shadow=0.2, outline=0.3)
    arches = Z()
    for ax in (tx - 0.045, tx + 0.045):
        arches = union(arches, rect(ax - 0.024, 0.46, ax + 0.024, 0.66), poly([(ax - 0.024, 0.461), (ax, 0.4), (ax + 0.024, 0.461)]))
    cv.shape(sub(rect(tx - 0.1, 0.36, tx + 0.1, 0.82), arches), '#bba88a', bevel=0.02)
    cv.shape(rect(tx - 0.112, 0.34, tx + 0.112, 0.375), '#cdbd9c', bevel=0.01)
    # crane jib across the top with the hoist
    jy0, jy1 = 0.08, 0.14
    cv.shape(union(strokes([((0.36, jy0 + 0.02), (XMAX + 0.05, jy0)), ((0.36, jy1), (XMAX + 0.05, jy1))], 0.014),
                   strokes([((0.36 + 0.05 * i, jy1), (0.385 + 0.05 * i, jy0 + 0.018)) for i in range(int((XMAX - 0.3) / 0.05) + 1)], 0.008)),
             '#c89a2a', bevel=0.005, shadow=0.3, outline=0.5)
    cv.shape(union(strokes([((0.52, jy1), (0.52, 0.27)), ((0.52, 0.29), (0.2, 0.4)), ((0.52, 0.29), (0.84, 0.45))], 0.007),
                   rrect(0.505, 0.24, 0.535, 0.3, 0.008)), '#2a2a2e', bevel=0.003, shadow=0.25, outline=0.3)
    # the riveted girder
    gm = union(rect(0.15, 0.405, 0.89, 0.495), rect(0.13, 0.385, 0.91, 0.41), rect(0.13, 0.49, 0.91, 0.515))
    G = lambda m: rot(m, -4, 0.52, 0.45)
    cv.shape(G(gm), '#b24a2c', bevel=0.012, gloss=0.35, shadow=0.5)
    cv.mul(G(strokes([((x, 0.41), (x, 0.49)) for x in (0.27, 0.4, 0.52, 0.64, 0.77)], 0.01)), 0.3)
    cv.over('#2a1410', G(dots([(0.15 + 0.04 * i, y) for i in range(19) for y in (0.397, 0.503)], 0.0055)) * 0.8)
    # anvil with a glowing bar, and a hammer
    anv = poly([(0.18, 0.745), (0.3, 0.73), (0.7, 0.73), (0.72, 0.79), (0.62, 0.8), (0.6, 0.86), (0.67, 0.93), (0.33, 0.93), (0.4, 0.86), (0.38, 0.8), (0.3, 0.79)])
    cv.shape(anv, '#3e444c', bevel=0.02, gloss=0.6, shadow=0.5)
    cv.glow(rect(0.4, 0.705, 0.6, 0.73), '#ff7a20', 0.03, 0.9)
    cv.shape(rrect(0.4, 0.705, 0.6, 0.732, 0.008), '#ffa040', bevel=0.008, gloss=0.6, shadow=0)
    hm = rot(union(rect(0.85, 0.62, 0.872, 0.94), rrect(0.8, 0.585, 0.92, 0.64, 0.008)), 36, 0.86, 0.94)
    top = rot(rect(0, 0, 2, 0.642), 36, 0.86, 0.94)
    cv.shape(hm * (1 - top), '#7a5232', bevel=0.007, shadow=0.4)
    cv.shape(hm * top, '#8a929c', bevel=0.012, gloss=0.7, shadow=0.4)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_iron'] = hz_legacy_iron


def hz_legacy_canals():
    cv = Canvas(7107)
    K.parchment(cv, '#d8c08a')
    cv.mul(strokes([((0.5, 0.5), (0.5 + 1.2 * math.cos(a * math.pi / 8), 0.5 + 1.2 * math.sin(a * math.pi / 8))) for a in range(16)], 0.004), 0.18)
    if WIDE:
        for x in (-0.1, 1.1):
            cv.shape(star(x, 0.5, 0.12, 4, 0.25), '#9a3a2a', bevel=0.012, gloss=0.4, shadow=0.3)
            cv.shape(star(x, 0.5, 0.08, 4, 0.3, rot=-math.pi / 4), '#2a3a5a', bevel=0.01, gloss=0.4, shadow=0.2)
    cx, cy = 0.5, 0.5
    # ship's wheel behind the globe
    sp = Z()
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        sp = union(sp, line([(cx, cy), (cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a))], 0.026),
                   taper((cx + 0.36 * math.cos(a), cy + 0.36 * math.sin(a)), (cx + 0.425 * math.cos(a), cy + 0.425 * math.sin(a)), 0.036, 0.026))
    cv.shape(sp, '#8a5a34', bevel=0.01, gloss=0.4, shadow=0.45)
    cv.shape(ring(cx, cy, 0.335, 0.335, 0.05), '#a8703c', bevel=0.02, gloss=0.5, shadow=0.45)
    cv.over('#e0b050', ring(cx, cy, 0.335, 0.335, 0.008) * 0.8)
    # the globe with two narrow land bridges, each cut by a canal
    R = 0.25
    globe = ell(cx, cy, R)
    cv.shape(globe, rgrad(cx - 0.08, cy - 0.1, 0.33, '#5ab4ec', '#173f7a'), bevel=0.06, gloss=0.5, shadow=0.5)
    cv.mul(union(ring(cx, cy, R * 0.45, R, 0.005), ring(cx, cy, R * 0.85, R, 0.005), rect(cx - R, cy - 0.003, cx + R, cy + 0.003)) * globe, 0.2)
    land = union(ell(0.37, 0.37, 0.1, 0.075), ell(0.31, 0.33, 0.05, 0.05), line([(0.4, 0.43), (0.43, 0.53)], 0.035), ell(0.45, 0.62, 0.065, 0.085),
                 ell(0.65, 0.35, 0.12, 0.07), line([(0.61, 0.41), (0.61, 0.48)], 0.035), ell(0.63, 0.58, 0.075, 0.1))
    cv.shape(land * globe, '#7aa64e', bevel=0.012, gloss=0.2, shadow=0, outline=0.4)
    for (x0, y0, x1, y1) in ((0.385, 0.49, 0.445, 0.47), (0.58, 0.445, 0.64, 0.445)):
        cut = line([(x0, y0), (x1, y1)], 0.02)
        cv.glow(cut, '#9ff0ff', 0.02, 0.9)
        cv.shape(cut, '#bff6ff', bevel=0.006, gloss=0.6, shadow=0, outline=0.6, ow=0.008)
    # pilot flag on a short staff
    cv.shape(rect(0.795, 0.6, 0.808, 0.95), '#c9a14a', bevel=0.005, gloss=0.6, shadow=0.4)
    flag = poly([(0.808, 0.6), (0.86, 0.592), (0.92, 0.605), (0.92, 0.69), (0.86, 0.678), (0.808, 0.686)])
    cv.shape(flag, '#f4f2ec', bevel=0.012, gloss=0.2, shadow=0.45)
    cv.over('#d02a24', flag * np.clip((XN - 0.862) * 400, 0, 1))
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_canals'] = hz_legacy_canals


def hz_legacy_computing():
    cv = Canvas(7108)
    K.interior(cv, '#0c1424', '#2a4262', cy=0.38)
    cv.shape(band(0.74, 1.01), vgrad('#4a4e58', '#1c1e26', 0.74, 1.0), bevel=0, shadow=0, outline=0.4, grad=0)
    # rotor cipher machine
    cv.shape(rrect(0.06, 0.56, 0.34, 0.76, 0.012), '#6a4a2c', bevel=0.016, gloss=0.3)
    cv.shape(rect(0.09, 0.6, 0.31, 0.73), '#22262c', bevel=0.008, depth=-1, shadow=0, gloss=0)
    cv.shape(dots([(0.11 + 0.045 * i + 0.02 * (j % 2), 0.625 + 0.04 * j) for i in range(5) for j in range(3) if 0.11 + 0.045 * i + 0.02 * (j % 2) < 0.3], 0.012),
             '#e6e0d0', bevel=0.006, gloss=0.5, shadow=0.2, outline=0.4)
    for x in (0.14, 0.2, 0.26):
        cv.shape(rrect(x - 0.023, 0.46, x + 0.023, 0.585, 0.016), '#b8bcc4', bevel=0.014, gloss=0.7, shadow=0.35)
        cv.mul(strokes([((x - 0.02, 0.475 + 0.016 * k), (x + 0.02, 0.475 + 0.016 * k)) for k in range(7)], 0.004), 0.35)
    # row of glowing valves on a chassis
    cv.shape(rect(0.37, 0.65, 0.63, 0.76), '#5a6068', bevel=0.012, gloss=0.4)
    for x in (0.415, 0.5, 0.585):
        env = union(rect(x - 0.033, 0.44, x + 0.033, 0.655), ell(x, 0.44, 0.033, 0.036))
        cv.glow(ell(x, 0.55, 0.03, 0.07), '#ff8a30', 0.05, 0.75)
        cv.shape(env, '#2a2a34', bevel=0.02, gloss=0.2, shadow=0.35)
        cv.shape(rect(x - 0.02, 0.5, x + 0.02, 0.6), '#555a64', bevel=0.004, shadow=0, outline=0.3)
        cv.add('#ffa040', ell(x, 0.55, 0.014, 0.05, soft=3) * 0.95)
        cv.add('#ffffff', rect(x - 0.025, 0.43, x - 0.015, 0.63, 2.0) * env * 0.4)
        cv.shape(rect(x - 0.035, 0.63, x + 0.035, 0.665), '#18181c', bevel=0.006, shadow=0)
    # small home computer with a green-text screen
    cv.shape(rrect(0.65, 0.6, 0.93, 0.76, 0.012), '#d8ccaa', bevel=0.014, gloss=0.3)
    cv.shape(boxes([(0.67 + 0.032 * i, 0.64 + 0.032 * j, 0.693 + 0.032 * i, 0.66 + 0.032 * j) for i in range(8) for j in range(3)]), '#5a5448', bevel=0.004, shadow=0, outline=0.3)
    cv.shape(rrect(0.67, 0.33, 0.92, 0.6, 0.02), '#e2d8b8', bevel=0.02, gloss=0.3)
    scr = rrect(0.69, 0.355, 0.9, 0.555, 0.022)
    cv.shape(scr, '#06140a', bevel=0.012, depth=-1, shadow=0, gloss=0.2)
    txt = strokes([((0.71, 0.385 + 0.032 * r), (0.71 + (0.17 if r % 3 else 0.09), 0.385 + 0.032 * r)) for r in range(5)], 0.011) * scr
    cv.glow(txt, '#3aff6a', 0.012, 0.5)
    cv.over('#7aff9a', txt * 0.9)
    # the punched paper tape linking all three
    path = [(0.2, 0.75), (0.26, 0.87), (0.42, 0.83), (0.58, 0.88), (0.72, 0.83), (0.79, 0.75)]
    cv.shape(ribbon(path, 0.05, 0.05), '#f2e8c8', bevel=0.008, gloss=0.2, shadow=0.45)
    P = smooth(path, 8)
    hs = []
    for i in range(1, len(P) - 1, 2):
        a, b = P[i - 1], P[i + 1]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-6
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        for o in (-0.014, 0.0, 0.012):
            if o == 0.0 or cv.rng.random() < 0.6:
                hs.append((P[i][0] + nx * o, P[i][1] + ny * o))
    cv.over('#2a2420', dots(hs, 0.0055) * 0.85)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_computing'] = hz_legacy_computing


def hz_legacy_flight():
    cv = Canvas(7109)
    cv.fill(vgrad('#c8d2da', '#8a96a4', 0.24, 0.82))
    # glass roof: sky panes and converging mullions
    cv.over(vgrad('#3a78c8', '#a8d4f0', 0.0, 0.24), band(-0.1, 0.24))
    vp = (0.5, 0.6)
    segs = [((vp[0] + (x - vp[0]) * (1 - 0.24 / 0.62), 0.24), (vp[0] + (x - vp[0]) * (1 + 0.6 / 0.62), -0.02)) for x in np.arange(XMIN - 0.3, XMAX + 0.3, 0.09)]
    segs += [((XMIN - 0.1, y), (XMAX + 0.1, y)) for y in (0.05, 0.12, 0.185)]
    cv.shape(strokes(segs, 0.007) * band(-0.1, 0.24), '#eef2f6', bevel=0, shadow=0.15, outline=0.3)
    cv.shape(band(0.23, 0.265), '#4a5868', bevel=0.008, shadow=0.4)
    # hall floor
    cv.shape(band(0.82, 1.01), vgrad('#b8a888', '#6a5c48', 0.82, 1.0), bevel=0, shadow=0, outline=0.3, grad=0)
    cv.add('#ffffff', blur(band(0.835, 0.85), 0.01) * 0.2)
    # suspension wires
    cv.over('#3a4048', strokes([((0.24, 0.265), (0.24, 0.5)), ((0.4, 0.265), (0.4, 0.42)), ((0.64, 0.265), (0.64, 0.42)), ((0.78, 0.265), (0.78, 0.3))], 0.004) * 0.8)
    # hot-air balloon (lowest)
    bx, by = 0.24, 0.62
    env = union(ell(bx, by - 0.04, 0.11, 0.11), poly([(bx - 0.104, by - 0.01), (bx + 0.104, by - 0.01), (bx + 0.035, by + 0.11), (bx - 0.035, by + 0.11)]))
    cv.shape(env, '#2f5aa8', bevel=0.04, depth=1.3, gloss=0.5, shadow=0.45)
    cv.over('#f0c050', union(band(by - 0.015, by + 0.005), band(by + 0.06, by + 0.072), ring(bx, by - 0.06, 0.03, 0.03, 0.01)) * env * 0.9)
    cv.shape(rect(bx - 0.03, by + 0.14, bx + 0.03, by + 0.17), '#8a5a34', bevel=0.006, shadow=0.3)
    cv.over('#3a2a1c', strokes([((bx - 0.03, by + 0.11), (bx - 0.03, by + 0.14)), ((bx + 0.03, by + 0.11), (bx + 0.03, by + 0.14))], 0.004))
    # early biplane (middle)
    px, py, tilt = 0.5, 0.48, 9
    P = lambda m: rot(m, tilt, px, py)
    cv.shape(P(union(strokes([((px + 0.0, py - 0.085), (px + 0.0, py + 0.055)), ((px + 0.1, py - 0.085), (px + 0.1, py + 0.055)),
                              ((px + 0.06, py + 0.05), (px + 0.05, py + 0.1)), ((px + 0.1, py + 0.05), (px + 0.07, py + 0.1))], 0.008),
                     ell(px + 0.06, py + 0.105, 0.022))), '#4a3a2c', bevel=0.004, shadow=0.25, outline=0.4)
    cv.shape(P(union(poly([(px - 0.24, py - 0.012), (px + 0.14, py - 0.035), (px + 0.17, py), (px + 0.14, py + 0.035), (px - 0.24, py + 0.006)]),
                     poly([(px - 0.25, py), (px - 0.28, py - 0.09), (px - 0.2, py - 0.085), (px - 0.16, py - 0.01)]),
                     rrect(px - 0.29, py - 0.008, px - 0.15, py + 0.012, 0.006))), '#c99a5a', bevel=0.012, gloss=0.4, shadow=0.4)
    cv.shape(P(rrect(px - 0.06, py + 0.04, px + 0.13, py + 0.064, 0.01)), '#ece2c8', bevel=0.01, gloss=0.3, shadow=0.35)
    cv.shape(P(rrect(px - 0.08, py - 0.105, px + 0.15, py - 0.078, 0.01)), '#f2ead6', bevel=0.01, gloss=0.3, shadow=0.4)
    cv.shape(P(ell(px + 0.18, py, 0.012, 0.075)), '#6a4426', bevel=0.006, gloss=0.4, shadow=0.3)
    # rocket capsule (highest)
    cx, cy = 0.78, 0.36
    cv.shape(rect(cx - 0.055, cy + 0.03, cx + 0.055, cy + 0.13), '#d8dce2', bevel=0.016, gloss=0.5, shadow=0.45)
    cv.shape(poly([(cx - 0.075, cy + 0.035), (cx - 0.02, cy - 0.07), (cx + 0.02, cy - 0.07), (cx + 0.075, cy + 0.035)]), '#eef0f4', bevel=0.02, gloss=0.7, shadow=0.45)
    cv.shape(rrect(cx - 0.08, cy + 0.025, cx + 0.08, cy + 0.05, 0.008), '#8a6a4a', bevel=0.008, shadow=0.2)
    cv.shape(poly([(cx - 0.04, cy + 0.13), (cx + 0.04, cy + 0.13), (cx + 0.055, cy + 0.17), (cx - 0.055, cy + 0.17)]), '#4a5060', bevel=0.008, shadow=0.3)
    cv.shape(ell(cx - 0.02, cy - 0.01, 0.012), '#2a3a5a', bevel=0.004, shadow=0, outline=0.3)
    if WIDE:
        for x in (-0.12, 1.12):
            cv.shape(rect(x - 0.03, 0.265, x + 0.03, 0.82), '#9aa6b2', bevel=0.016, shadow=0.35)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_flight'] = hz_legacy_flight


def hz_legacy_conservation():
    # The heirs of park, glass house and seed vault: we look at our own two open hands with an oak seedling, and past them at what was kept for us.
    cv = Canvas(7110)
    st = dict(light=(-0.60, -0.56, 0.57), key='#fff2d8', sky='#a9c2ea', low='#a8b070', kk=1.02)
    sk = '#efbc94'
    r = np.random.default_rng(77)
    N_ = lambda b, s, u, v: KS.samp(KS.tile(b, s), u, v)

    def geyser(x0, y0, h, w, n=130):
        """jets of water, spray, and a tower of steam that the wind carries to the right"""
        q = np.random.default_rng(90)
        c = Clay(x0 - 1.5 * w, max(-0.05, y0 - 1.25 * h), x0 + 2.4 * w + 0.2 * h, y0 + 0.02, '#f7faff')
        for i in range(n):
            u = 0.14 + 0.86 * q.random() ** 0.75
            hw = w * (0.16 + 0.78 * u ** 1.10)
            e = w * (0.10 + 0.31 * u) * (0.62 + 0.70 * q.random())
            c.ell(x0 + 0.24 * h * u ** 2.3 + (q.random() + q.random() - 1) * hw, y0 - h * u, (q.random() - 0.3) * 0.5 * hw, e, 0.92 * e, 0.9 * e, k=0.30 * e)
        c.wave(lambda X_, Y_: 0.050 * w * KS.samp(KS.tile(1.9, 44), X_ * 0.9, Y_ * 0.9))
        c.soft(0.0075 * h / 0.5)
        u = np.clip((y0 - YN) / h, 0, 1.3)
        f = blur(c.mask(), 0.030 * h) + 0.30 * N_(1.6, 46, XN * 1.5, YN * 1.5)
        f = np.clip((f - 0.26) / 0.46, 0, 1) * (1 - 0.45 * KS.step(0.70, 1.10, u))
        c.fire(cv, light=(-0.66, -0.48, 0.58), key='#fff9ee', sky='#c6d6f0', low='#c2cfe4', kk=0.50, ks=0.66, kl=0.72, gloss=0.0, ao=0.18, cast=0.18, line=0, a=0.97, fade=f)
        S1, S2, D_ = [], [], []
        for i in range(120):                                                                           # water that shoots up
            an, l_ = math.radians(3 + 5.0 * q.normal()), h * (0.24 + 0.40 * q.random())
            p = [(x0 + l_ * t * math.sin(an) * (1 + 0.5 * t), y0 - l_ * (1.25 * t - 0.25 * t * t) * math.cos(an)) for t in np.linspace(0, 1, 6)]
            (S1 if i % 4 else S2).extend(zip(p[:-1], p[1:]))
            for _ in range(2):
                D_.append((p[-1][0] + 0.022 * h * q.normal(), p[-1][1] + 0.05 * h * q.random(), (0.0016 + 0.0018 * q.random()) * h / 0.5, (0.0020 + 0.0022 * q.random()) * h / 0.5, '#ffffff'))
        for i in range(70):                                                                            # and falls back as spray
            t, g = q.random(), 1 if q.random() < 0.6 else -1
            D_.append((x0 + g * (0.03 + 0.12 * q.random()) * h * (0.4 + t), y0 - 0.45 * h * (1 - t * t), 0.0016 * h / 0.5, 0.0040 * h / 0.5, '#f2f8ff'))
        cv.over('#ffffff', blur(poly([(x0 - 0.016 * h, y0), (x0 + 0.016 * h, y0), (x0 + 0.062 * h, y0 - 0.52 * h), (x0 - 0.026 * h, y0 - 0.50 * h)]), 0.012 * h) * 0.80)
        cv.over('#86a4c8', np.clip(strokes3(S2, 0.0040 * h) * 1.2, 0, 1) * 0.55)
        cv.over('#ffffff', np.clip(strokes3(S1, 0.0034 * h) * 1.3, 0, 1) * 0.92)
        dots3(cv, D_)

    def glasshouse(x, y0, w, h, thin=1.0, plain=False):
        """a palm house of iron and glass: two long wings with round ends, a high crossing, lanterns on the ridges.  w = half its length"""
        E = lambda a0, a1, xc, yc, rx, ry: [(xc + rx * math.cos(math.radians(a0 + (a1 - a0) * i / 14)), yc - ry * math.sin(math.radians(a0 + (a1 - a0) * i / 14))) for i in range(15)]
        h1, h2, w2 = 0.44 * h, 0.80 * h, 0.34 * w
        rr = 0.62 * h1
        wing = [(x - w, y0)] + E(180, 90, x - w + rr, y0 - 0.42 * h1, rr, 0.58 * h1) + E(90, 0, x + w - rr, y0 - 0.42 * h1, rr, 0.58 * h1) + [(x + w, y0)]
        mid = [(x - w2, y0)] + E(180, 90, x, y0 - 0.40 * h2, w2, 0.60 * h2) + E(90, 0, x, y0 - 0.40 * h2, w2, 0.60 * h2) + [(x + w2, y0)]
        lanw = lambda xc, yc, ww, hh: [(xc - ww, yc)] + E(180, 90, xc - ww + 0.6 * hh, yc - 0.45 * hh, 0.6 * hh, 0.55 * hh) + E(90, 0, xc + ww - 0.6 * hh, yc - 0.45 * hh, 0.6 * hh, 0.55 * hh) + [(xc + ww, yc)]
        cv.mul(blur(poly([(x - w, y0 - 0.02 * h), (x + w, y0 - 0.02 * h), (x + 1.35 * w, y0 + 0.14 * h), (x - 0.7 * w, y0 + 0.14 * h)]), 0.008), 0.42)
        for (k, (pts, top, half, n)) in enumerate(((lanw(x - 0.62 * w, y0 - h1 * 0.985, 0.17 * w, 0.13 * h), 0, 0, 0), (lanw(x + 0.62 * w, y0 - h1 * 0.985, 0.17 * w, 0.13 * h), 0, 0, 0), (wing, h1, w, 9 if plain else 25), (lanw(x, y0 - h2 * 0.985, 0.55 * w2, 0.17 * h), 0, 0, 0), (mid, h2, w2, 5 if plain else 11))):
            if plain and not top:                                                                       # the button shows the great curves only
                continue
            m = poly(pts)
            t = np.clip((y0 - YN) / max(top, 1e-3), 0, 1) if top else np.full(XN.shape, 0.9, 'f4')
            g_ = KS.lerp3('#4f8f9c' if plain else '#7fae9e', '#b4dcea' if plain else '#e6f4fb', np.clip(0.18 + 0.95 * t, 0, 1))
            cv.over(g_, m)
            if top:                                                                                     # palms behind the panes
                q = np.random.default_rng(60 + k)
                for i in range(9 if k == 2 else 4):
                    px, ht = x + (2 * q.random() - 1) * half * 0.88, (0.42 + 0.34 * q.random()) * top
                    seg = [((px, y0), (px + 0.004, y0 - ht))]
                    for a in np.linspace(10, 170, 7):
                        c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
                        l_ = 0.26 * top
                        seg += [((px + 0.004, y0 - ht), (px + 0.004 + 0.6 * l_ * c_, y0 - ht - 0.6 * l_ * s_)), ((px + 0.004 + 0.6 * l_ * c_, y0 - ht - 0.6 * l_ * s_), (px + 0.004 + 1.05 * l_ * c_, y0 - ht - 0.45 * l_ * s_))]
                    cv.over('#2f6b4a', blur(np.clip(strokes3(seg, 0.0075) * 1.2, 0, 1), 0.0015) * m * 0.55)
                cv.over('#3f7a52', blur(ell(x, y0, half, 0.20 * top), 0.006) * m * 0.45)
            sh = np.clip((XN - x) / (w if k in (2,) else w2), -1, 1)
            cv.mul(m * np.clip(0.20 + 0.75 * sh, 0, 1), 0.32)                                          # the side away from the light
            cv.add('#fff6e0', m * np.exp(-((sh + 0.62) / 0.22) ** 2) * (0.20 + 0.30 * t))
            seg = []
            if top:
                for i in range(n + 1):                                                                  # ribs that follow the curve
                    a = -1 + 2.0 * i / n
                    if k == 2:
                        px = x + a * w
                        e = min(1.0, (w - abs(px - x)) / rr)
                        ty = y0 - 0.42 * h1 - 0.58 * h1 * math.sqrt(max(0.0, 1 - (1 - e) ** 2))
                        seg.append(((px, y0), (px, ty)))
                    else:
                        c0 = math.asin(a)
                        pp = [(x + w2 * math.sin(c0) * math.cos(math.radians(b)), y0 - 0.40 * h2 - 0.60 * h2 * math.sin(math.radians(b))) for b in np.linspace(0, 90, 9)]
                        seg += [((pp[0][0], y0), pp[0])] + list(zip(pp[:-1], pp[1:]))
                for b in ((0.42,) if k == 2 else (0.22, 0.40, 0.72)):                                   # gutters
                    yy = y0 - b * top
                    e = 1.0 if b <= 0.42 else math.sqrt(max(0.0, 1 - ((b - 0.40) / 0.60) ** 2))
                    seg.append(((x - half * e, yy), (x + half * e, yy)))
            else:
                xs = [p[0] for p in pts]
                ys_ = [p[1] for p in pts]
                for i in range(1, 6):
                    px = min(xs) + (max(xs) - min(xs)) * i / 6
                    seg.append(((px, max(ys_)), (px, min(ys_) + 0.1 * (max(ys_) - min(ys_)))))
            cv.over('#5e7c86', np.clip(strokes3([((a[0] + 0.0012, a[1]), (b[0] + 0.0012, b[1])) for (a, b) in seg], 0.0024 * thin), 0, 1) * m * 0.45)
            cv.over('#fbfdfd', np.clip(strokes3(seg, 0.0024 * thin) * 1.15, 0, 1) * m)
            cv.over('#ffffff', np.clip(strokes3(list(zip(pts[:-1], pts[1:])), 0.0044 * thin) * 1.2, 0, 1))
        cv.over(vgrad('#efe6d6', '#b8ae9e', y0 - 0.050 * h, y0), poly([(x - 1.01 * w, y0 - 0.050 * h), (x + 1.01 * w, y0 - 0.050 * h), (x + 1.01 * w, y0 + 0.004), (x - 1.01 * w, y0 + 0.004)]))
        d = poly([(x - 0.30 * w2, y0)] + E(180, 0, x, y0 - 0.24 * h, 0.30 * w2, 0.10 * h) + [(x + 0.30 * w2, y0)])                   # the door
        cv.over('#ffffff', np.clip(blur(d, 0.002) * 2.4, 0, 1))
        cv.over('#3f5f58', d)

    def vault(x, y0, h, s=1.0):
        """the entrance of the seed vault: a narrow wedge of concrete that comes out of the snowy slope"""
        f = [(x - 0.036 * s, y0), (x + 0.022 * s, y0 + 0.010 * s), (x + 0.022 * s, y0 - h), (x - 0.036 * s, y0 - 0.965 * h)]
        b = [(x + 0.022 * s, y0 + 0.010 * s), (x + 0.150 * s, y0 - 0.120 * s), (x + 0.170 * s, y0 - 0.80 * h - 0.030 * s), (x + 0.022 * s, y0 - h)]
        cv.over('#8ea6cc', blur(poly([(x - 0.01 * s, y0), (x + 0.15 * s, y0 - 0.13 * s), (x + 0.215 * s, y0 - 0.095 * s), (x + 0.085 * s, y0 + 0.045 * s)]), 0.013 * s) * 0.55)
        cv.over(hgrad('#59636e', '#79838e', x, x + 0.16 * s), poly(b))
        cv.over(vgrad('#dfe2e2', '#aeb6bc', y0 - h, y0), poly(f))
        n_ = N_(1.3, 55, XN * 1.4, YN * 2.2)
        cv.mul(np.clip(union(poly(f), poly(b)) * np.clip(0.5 * n_, 0, 1), 0, 1), 0.22)
        P = lambda a, c: (x + (-0.036 + 0.058 * a) * s, y0 + 0.010 * s * a - h * c * (0.965 + 0.035 * a))
        cv.over('#39434e', poly([P(0.14, 0.0), P(0.86, 0.0), P(0.86, 0.34), P(0.14, 0.34)]))
        cv.over(hgrad('#8a949e', '#6a747e', x - 0.03 * s, x + 0.02 * s), union(poly([P(0.20, 0.0), P(0.49, 0.0), P(0.49, 0.31), P(0.20, 0.31)]), poly([P(0.53, 0.0), P(0.80, 0.0), P(0.80, 0.31), P(0.53, 0.31)])))
        g = poly([P(0.14, 0.56), P(0.86, 0.56), P(0.86, 0.95), P(0.14, 0.95)])                       # the panel of mirrors and light over the door
        cv.glow(g, '#58f0ea', 0.030 * s, 0.75)
        cv.over('#1f7f94', g)
        q = np.random.default_rng(8)
        for i in range(26):
            a, c = 0.14 + 0.70 * q.random(), 0.57 + 0.36 * q.random()
            t = [P(a, c), P(a + 0.16 * q.random() + 0.05, c + 0.03 * q.random()), P(a + 0.10 * q.random(), c + 0.09 * q.random() + 0.02)]
            cv.over(('#8ffaf2', '#ffffff', '#4fd6e0', '#c8fff6')[i % 4], poly(t) * g * 0.9)
        cv.over('#f6faff', poly([(x - 0.040 * s, y0 - 0.965 * h + 0.002), (x + 0.022 * s, y0 - h + 0.002), (x + 0.172 * s, y0 - 0.80 * h - 0.030 * s), (x + 0.168 * s, y0 - 0.80 * h - 0.046 * s), (x + 0.020 * s, y0 - h - 0.014 * s), (x - 0.038 * s, y0 - 0.965 * h - 0.010 * s)], 1.2))      # snow on the roof

    def hands(cx, cy, s, h, pairs, wide):
        c = Clay(-0.27, cy - 0.45 * s, 1.27, 1.03)
        for g in (-1, 1):
            palm3(c, cx, cy, s, g, sk)
        c.soft(0.0016)
        cv.mul(blur(c.mask(), 0.030), 0.30)
        c.fire(cv, gloss=0.10, line=0.6, ao=0.95, **st)
        c = Clay(cx - 0.4 * s, cy - 0.3 * s, cx + 0.4 * s, cy + 0.4 * s)
        cv.mul(blur(ell(cx + 0.02 * s, cy + 0.03 * s, 0.200 * s, 0.130 * s), 0.014 * s), 0.45)
        soil3(c, cx, cy - 0.005 * s, 0.192 * s, 0.118 * s, '#4c3020', seed=9)
        c.fire(cv, **st)
        cv.mul(blur(ell(cx + 0.05 * s, cy - 0.045 * s, 0.085 * s, 0.022 * s), 0.008), 0.45)
        c = Clay(cx - 0.62, cy - h - 0.25, cx + 0.62, cy + 0.1)
        sprig3(c, cx, cy - 0.040 * s, h, '#7fb53a', '#93a052', lean=-0.05, pairs=pairs, wide=wide, seed=5, lobe=0.34)
        c.fire(cv, gloss=0.18, rim=('#f4ffb0', 0.55, -1.0, -0.3), cast=0.55, **st)
        c = Clay(cx - 0.1 * s, cy - 0.16 * s, cx + 0.1 * s, cy + 0.06 * s)                             # earth round the stem, an acorn's shell
        for i in range(24):
            a = r.random() * 2 - 1
            c.ell(cx + 0.050 * s * a, cy - (0.044 - 0.022 * (1 - a * a) + 0.010 * r.random()) * s, 0.004 * s * (1 - a * a), (0.008 + 0.007 * r.random()) * s, (0.006 + 0.005 * r.random()) * s, ang=90 * r.random(), k=0.002 * s, col=mix('#4c3020', ('#7a5234', '#2e1c10')[i % 2], 0.4))
        c.fire(cv, line=0.3, **st)
    if not WIDE:
        KS.free_sky(cv, '#2f74c0', '#dfeefa', '#ffffff', 0.62, 0.45, shade='#a8bcd4')
        KS.mountains(cv, 0.640, '#5f7388', n=3, height=0.27, snow=True)
        KS.free_ground(cv, 0.630, '#8fb05a', '#4a7a34', 0.4, 10, stones=False)
        for (x, s) in ((0.045, 0.26), (0.300, 0.24)):
            KS.tree(cv, x, 0.650, s, 'pine', leaf='#2c6640', trunk='#6a4a34')
        geyser(0.170, 0.660, 0.400, 0.105, 60)
        glasshouse(0.560, 0.640, 0.225, 0.430, 3.2, True)
        vault(0.880, 0.665, 0.300, 1.30)
        hands(0.5, 0.850, 0.80, 0.260, ((0.90, 0.72, 32),), 0.74)
        return fin(cv, 'silver', 'silver')
    # ---- a clear morning in the mountains
    hy = 0.520
    KS.free_sky(cv, '#2a69b4', '#e6eef4', '#fffaf0', hy, 0.60, shade='#a8bcd6')
    cv.over(vgrad('#2f70bc', '#9cc4e4', 0.0, 0.46), blur(ell(0.03, 0.18, 0.24, 0.26), 0.09) * 0.80)
    cv.add('#ffe6b4', np.exp(-(((XN + 0.20) / 0.55) ** 2 + ((YN - 0.42) / 0.26) ** 2)) * 0.22)

    def massif(pts, col, seed, snow, rough=0.20, haze=0.0, ribs=1.0):
        o = KS.crest(pts, seed, rough, 5)
        m = poly(o + [(pts[-1][0], hy + 0.05), (pts[0][0], hy + 0.05)])
        cv.over(col, m)
        KS.rock_face(cv, m, seed, 1.0, snow, ribs)
        cv.over('#cfe0ee', m * np.clip(haze + 0.75 * KS.step(hy - 0.13, hy + 0.02, YN), 0, 1))
    massif([(-0.30, 0.440), (-0.12, 0.370), (0.02, 0.402), (0.16, 0.330), (0.27, 0.372), (0.40, 0.268), (0.50, 0.332), (0.60, 0.288), (0.74, 0.372), (0.90, 0.330), (1.30, 0.400)], '#7d90a8', 3, 0.400, haze=0.34)
    massif([(0.62, 0.500), (0.72, 0.430), (0.80, 0.340), (0.86, 0.300), (0.93, 0.190), (0.985, 0.130), (1.04, 0.178), (1.11, 0.120), (1.17, 0.168), (1.30, 0.110)], '#66788e', 6, 0.420, rough=0.24, ribs=1.15)
    # ---- the valley: forest at the left, a meadow, snow at the right
    KS.free_ground(cv, hy, '#a9bd72', '#3f6e2e', 0.45, 12, stones=False)
    sn = [(0.800, 0.545), (0.860, 0.505), (0.930, 0.470), (1.010, 0.430), (1.120, 0.380), (1.30, 0.325), (1.30, 0.800), (1.180, 0.770), (1.060, 0.700), (0.950, 0.655), (0.880, 0.605)]
    m = blur(poly(KS.crest(sn, 4, 0.10, 4)), 0.003)
    n1, n2 = N_(1.7, 21, XN * 0.8, YN * 1.9), N_(1.3, 22, XN * 1.6, YN * 3.4)
    cv.over(KS.lerp3('#a9bfdc', '#ffffff', np.clip(0.70 + 0.22 * n1 + 0.10 * n2 - 0.5 * np.clip(YN - 0.62, 0, 1), 0, 1)), np.clip(m * (1.0 - KS.step(0.66, 0.80, YN + 0.05 * n1) * 0.9), 0, 1))
    edge = np.interp(XN, [0.78, 0.90, 1.02, 1.14, 1.27], [0.560, 0.640, 0.690, 0.725, 0.750])         # where the snow ends
    t = (YN - edge) / 0.105
    torn = lambda dy: KS.step(-0.10, 0.12, N_(1.55, 23, XN * 1.7, (YN - dy) * 6.2) + 0.45 * N_(1.2, 24, XN * 4.0, (YN - dy) * 13.0) - (-1.7 + 3.4 * np.clip(t, 0, 1.2))) * KS.step(-0.75, -0.40, t) * KS.step(1.02, 0.80, t) * KS.step(0.79, 0.86, XN)
    cv.over('#4a6a4a', torn(0.0035) * 0.60)
    cv.over(KS.lerp3('#c3d2ea', '#ffffff', np.clip(0.80 + 0.20 * n2, 0, 1)), torn(0.0) * 0.96)
    woods = sorted([(-0.27 + 0.40 * r.random(), 0.520 + 0.030 * r.random(), 0.085 + 0.045 * r.random()) for _ in range(34)] + [(0.10 + 0.16 * r.random(), 0.520 + 0.012 * r.random(), 0.060 + 0.030 * r.random()) for _ in range(9)] +
                   [(0.80 + 0.10 * r.random(), 0.525 + 0.020 * r.random(), 0.060 + 0.035 * r.random()) for _ in range(6)], key=lambda q: q[1])
    firs3(cv, [(x, y, 1.12 * s, ('#4f8262', '#5c8c6a', '#46785a')[i % 3]) for i, (x, y, s) in enumerate(woods)], share=0.18)
    cv.over('#dbe8ee', blur(band(0.500, 0.545), 0.012) * np.clip(1.2 - np.abs(XN + 0.05) * 1.6, 0, 1) * 0.40)
    # ---- the glass house with its lawn, paths and visitors
    glasshouse(0.695, 0.562, 0.205, 0.262)
    path = poly([(0.680, 0.564), (0.710, 0.564), (0.760, 0.600), (0.850, 0.645), (0.990, 0.705), (0.935, 0.745), (0.790, 0.690), (0.690, 0.615)])
    cv.over('#e6d3a8', blur(path, 0.003) * 0.85)
    for (x, y, e) in ((0.560, 0.584, 0.026), (0.620, 0.590, 0.020), (0.800, 0.586, 0.026), (0.852, 0.592, 0.018)):    # flower beds
        cv.over('#3f6b30', ell(x, y, e, 0.30 * e))
        L_ = []
        for i in range(30):
            a, q = 6.28 * r.random(), math.sqrt(r.random())
            L_.append((x + e * q * math.cos(a), y - 0.004 + 0.26 * e * q * math.sin(a), 0.0028, 0.0023, ('#e8503a', '#f6c83a', '#f8f2ea', '#d068b8')[i % 4]))
        dots3(cv, L_)

    def shade(x, b, w, l, a=0.40):
        lean3(cv, x, b, w, l, 0.14, a, 0.004)
    c = Clay(0.30, 0.44, 1.0, 0.76)
    P_ = ((0.735, 0.604, 0.056, -1, '#e8503a', '#3f4a6a', 'long', None), (0.755, 0.607, 0.036, -1, '#f6c83a', '#4a5a8a', 'hair', None), (0.645, 0.602, 0.054, 1, '#4f8ac8', '#5a5a5a', 'cap', None), (0.622, 0.604, 0.052, 1, '#f2ead8', '#c86a8a', 'bun', 0.10),
          (0.822, 0.612, 0.062, 1, '#5a7a4a', '#5a4a3a', 'straw', None), (0.880, 0.668, 0.080, -1, '#c85a8a', '#4a4a5a', 'hair', None))
    for (x, b, h, d, t, l_, hat, rb) in P_:
        shade(x, b, 0.005, 0.8 * h)
        c.folk(x, b, h, d, top=t, low=l_, hat=hat, hatc='#e6cf98', robe=rb, skin=('#e0b088', '#8a5a3c', '#c89068')[int(x * 100) % 3], stride=0.25, arm=((0.12, 0.62), (0.22, 0.56)) if hat == 'straw' else None)
    c.ell(0.848, 0.5985, 0.0, 0.0125, 0.0065, col='#4f9a5a')                                           # the gardener's barrow
    c.ell(0.859, 0.6065, 0.0, 0.0042, col='#4a4a4a')
    c.limb([(0.8360, 0.5800, 0.0, 0.0014), (0.8530, 0.6040, 0.0, 0.0014)], 0, '#8a6a4a')
    c.fire(cv, line=0.4, **st)
    # ---- the vault in the snow, two who bring boxes of seed
    vault(1.035, 0.600, 0.245, 1.0)
    ex, ey = [1.040, 1.058, 1.080, 1.110, 1.145, 1.185, 1.215, 1.280], [0.628, 0.600, 0.572, 0.545, 0.512, 0.470, 0.440, 0.405]
    c = Clay(1.02, 0.38, 1.27, 0.80, '#f3f7ff')

    def drift(X_, Y_):
        d = Y_ - np.interp(X_, ex, ey) - 0.004 * KS.samp(KS.tile(1.5, 31), X_ * 3.0, Y_ * 0.2)
        z = 0.050 * (1 - np.exp(-np.maximum(d, 0) / 0.020)) + 0.012 * KS.samp(KS.tile(1.9, 32), X_ * 1.3 - 0.9 * Y_, Y_ * 2.6) + 0.0035 * KS.samp(KS.tile(1.5, 33), X_ * 3.0 - 2.0 * Y_, Y_ * 7.0)
        return np.where(d > 0, z, -9.0)
    c.field(1.02, 0.38, 1.27, 0.80, drift)
    c.fire(cv, key='#fff8ea', sky='#a4bde8', low='#dbe6f6', light=(-0.60, -0.50, 0.62), kk=0.70, ks=0.52, kl=0.34, gloss=0.0, ao=0.35, cast=0.30, line=0, fade=KS.step(0.700, 0.620, YN) * KS.step(1.036, 1.052, XN))
    cv.over('#7c97c6', blur(poly([(1.052, 0.610), (1.080, 0.576), (1.110, 0.549), (1.145, 0.516), (1.185, 0.474), (1.30, 0.450), (1.30, 0.545), (1.200, 0.585), (1.130, 0.640), (1.080, 0.652)]), 0.0055) * 0.50)
    c = Clay(1.02, 0.42, 1.27, 0.80)
    for (x, y, e) in ((1.222, 0.476, 0.020), (1.196, 0.500, 0.011), (1.168, 0.655, 0.022), (1.140, 0.668, 0.011), (1.232, 0.690, 0.015)):
        heap3(c, x, y, 1.15 * e, 0.62 * e, '#7d8794', int(1000 * x) % 7, 0.34)
        heap3(c, x - 0.16 * e, y - 0.26 * e, 0.92 * e, 0.44 * e, '#ffffff', 3 + int(1000 * x) % 5, 0.30, z0=0.30 * e)
    c.fire(cv, **st)
    L_ = []
    for i in range(15):                                                                              # footprints from the door
        t_ = 0.62 * i / 14
        x, y = 1.026 - 0.058 * t_ - 0.022 * t_ * t_, 0.614 + 0.108 * t_
        w_ = (0.0045 + 0.0035 * t_) * (1 if i % 2 else -1)
        L_ += [(x + w_, y, 0.0036 + 0.0022 * t_, 0.0022 + 0.0012 * t_, '#8099c4')]
    dots3(cv, L_)
    for (x, y, l_) in ((1.000, 0.628, 0.048), (1.058, 0.664, 0.062), (1.082, 0.728, 0.078)):               # poles that mark the way in the dark season
        cv.over('#8ba2cc', np.clip(strokes3([((x, y), (x + 0.8 * l_, y + 0.10 * l_))], 0.0030) * 1.2, 0, 1) * 0.55)
        cv.over('#d8452c', np.clip(strokes3([((x, y), (x, y - l_))], 0.0050) * 1.3, 0, 1))
        cv.over('#ffe9a0', np.clip(strokes3([((x, y - 0.80 * l_), (x, y - 0.94 * l_))], 0.0050) * 1.3, 0, 1))
    c = Clay(0.85, 0.48, 1.27, 0.80)
    for (x, b, h, t, l_, hat) in ((0.985, 0.690, 0.118, '#e2542e', '#33405a', 'cap'), (0.930, 0.722, 0.126, '#2f77b4', '#3a3a44', 'cap')):
        shade(x, b, 0.012, 0.8 * h, 0.35)
        hx, hy_ = c.folk(x, b, h, 1, top=t, low=l_, hat=hat, hatc=darken(t, 0.25), slim=1.22, stride=0.30, lean=0.10, arm=((0.13, 0.60), (0.24, 0.58)), arm2=((0.14, 0.58), (0.24, 0.54)))
        c.ell(hx + 0.012, hy_ - 0.010, 0.012, 0.0200, 0.0135, 0.014, col='#c89a5a', p=8)
        c.limb([(hx - 0.007, hy_ - 0.010, 0.028, 0.0016), (hx + 0.031, hy_ - 0.010, 0.028, 0.0016)], 0, '#f4ead0')
    c.fire(cv, **st)
    # ---- the hot spring and its geyser, with bison that are used to it
    gx, gy = -0.020, 0.640
    for (rx, ry, col) in ((0.215, 0.044, '#cdbb9a'), (0.180, 0.036, '#e0cfae'), (0.150, 0.029, '#d08a42'), (0.128, 0.0245, '#e4c04e'), (0.106, 0.0200, '#5fb0a0'), (0.082, 0.0150, '#3f93b8')):    # rings of colour round the pool
        t = np.arctan2((YN - gy) / ry, (XN - gx) / rx)
        d = np.hypot((XN - gx) / rx, (YN - gy) / ry) * (1 + 0.05 * np.sin(5 * t + rx * 40) + 0.03 * np.sin(11 * t))
        cv.over(col, np.clip((1 - d) * rx * PT.U / 2.5, 0, 1))
    cv.over('#e8f6f6', blur(ell(gx - 0.02, gy - 0.004, 0.050, 0.006), 0.003) * 0.7)
    c = Clay(gx - 0.08, gy - 0.05, gx + 0.08, gy + 0.03)
    heap3(c, gx, gy + 0.004, 0.040, 0.026, '#d8c8aa', 7, 0.08)
    c.fire(cv, line=0.3, **st)
    firs3(cv, [(0.165, 0.572, 0.150, '#3f7452'), (0.205, 0.590, 0.190, '#38704c')], seed=8, share=0.06)
    KS.tree(cv, -0.212, 0.645, 0.320, 'pine', leaf='#2f6a48', trunk='#6a4a34')
    geyser(gx, gy - 0.018, 0.530, 0.150)
    cv.over('#f4f8fa', blur(ell(gx + 0.05, gy, 0.10, 0.016), 0.012) * 0.45)

    def bison(c, x, b, h, d=1, col='#5a3a24'):
        P = lambda a, u, z, q: (x + d * a * h, b - u * h, z * h, q * h)
        J = lambda pts, k=0.0, cc=col: c.limb([P(*p) for p in pts], k * h, cc, 5)
        dk = darken(col, 0.35)
        for (a, z) in ((-0.62, -0.08), (-0.50, 0.10), (0.18, -0.08), (0.30, 0.10)):
            J([(a, 0.42, z, 0.095), (a - 0.02, 0.20, z, 0.050), (a, 0.03, z, 0.042)], 0.02, dk)
        J([(-0.62, 0.58, 0.0, 0.215), (-0.25, 0.60, 0.0, 0.240), (0.10, 0.68, 0.02, 0.290), (0.34, 0.62, 0.03, 0.235)], 0.0, mix(col, '#a8784a', 0.35))
        J([(0.02, 0.62, 0.10, 0.27), (0.30, 0.60, 0.10, 0.23)], 0.05, col)                             # the shaggy front
        J([(0.40, 0.56, 0.14, 0.190), (0.62, 0.38, 0.16, 0.140), (0.70, 0.24, 0.16, 0.085)], 0.04, dk)
        J([(0.56, 0.26, 0.16, 0.080), (0.54, 0.10, 0.16, 0.030)], 0.02, dk)
        c.wave(lambda X_, Y_: (0.030 * KS.samp(KS.tile(1.1, 47), X_ / h * 0.16, Y_ / h * 0.05) + 0.022 * KS.samp(KS.tile(0.9, 48), X_ / h * 0.30, Y_ / h * 0.10)) * h * KS.step(-0.05, 0.12, (X_ - x) * d / h), x - h, b - h, x + h, b)
        J([(0.45, 0.70, 0.30, 0.042), (0.56, 0.78, 0.32, 0.032), (0.55, 0.92, 0.32, 0.014)], 0.0, '#cbb890')
        J([(-0.82, 0.62, 0.0, 0.026), (-0.90, 0.40, 0.0, 0.020), (-0.89, 0.30, 0.0, 0.034)], 0.0, dk)
        c.tint(x + d * 0.60 * h, b - 0.47 * h, 0.030 * h, 0.026 * h, '#100a08', 1.0)
    for (x, b, h, d) in ((-0.165, 0.735, 0.110, 1), (0.158, 0.640, 0.072, -1), (0.092, 0.650, 0.043, -1)):
        lean3(cv, x, b, 0.45 * h, 0.55 * h, 0.12, 0.45, 0.005)
        c = Clay(x - 1.3 * h, b - 1.2 * h, x + 1.3 * h, b + 0.2 * h)
        bison(c, x, b, h, d, '#5e3c26' if h > 0.06 else '#a8683a')
        c.fire(cv, **st)
    # ---- grass and flowers in front of us
    def blades(n, y0, y1, seed, cols, l0):
        q = np.random.default_rng(seed)
        L_ = [[] for _ in cols]
        for i in range(n):
            y = y0 + (y1 - y0) * q.random() ** 0.8
            x, l = -0.26 + 1.52 * q.random(), l0 * (0.4 + 1.4 * (y - hy)) * (0.6 + 0.8 * q.random())
            a = (q.random() - 0.42) * 0.9
            if x > 0.80 and y < 0.80:
                continue
            L_[i % len(cols)].append(((x, y), (x + 0.45 * a * l, y - 0.6 * l)))
            L_[i % len(cols)].append(((x + 0.45 * a * l, y - 0.6 * l), (x + a * l, y - l)))
        for (c_, S_) in zip(cols, L_):
            cv.over(c_, np.clip(strokes3(S_, 0.0030) * 1.4, 0, 1) * 0.78)
    blades(700, 0.745, 0.88, 51, ('#3f6f2c', '#7fa040', '#a8b656'), 0.040)
    c = Clay(-0.10, 0.45, 0.24, 0.92)                                                                 # a ranger explains, a child points
    for i, (x, b, h, d, t, l_, hat, hc, A) in enumerate(((0.045, 0.868, 0.215, -1, '#8f9f6c', '#55603e', 'straw', '#c8a468', ((0.13, 0.78), (0.28, 0.86))), (0.112, 0.880, 0.142, -1, '#ec5a40', '#44528a', 'hair', None, ((0.14, 0.86), (0.26, 1.02))), (0.165, 0.872, 0.200, -1, '#f4e8d0', '#5f70a4', 'long', None, None))):
        shade(x, b, 0.018, 0.7 * h)
        c.folk(x, b, h, d, top=t, low=l_, hat=hat, hatc=hc or '#ffffff', skin=('#d8a47c', '#8a5a3c', '#7a4c32')[i], arm=A)
    c.fire(cv, **st)
    blades(1000, 0.87, 1.03, 52, ('#33601f', '#658c34', '#97a84c'), 0.060)
    for i in range(170):
        y = 0.765 + 0.235 * r.random()
        x = -0.25 + 1.5 * r.random()
        if abs(x - 0.5) < 0.30:
            continue
        s_ = 0.0026 + 0.0165 * (y - 0.70)
        col = ('#f8f4ea', '#6f7ae0', '#f4c83a', '#e86a9a', '#f8f4ea')[i % 5]
        dots3(cv, [(x + 0.25 * s_, y + 0.25 * s_, s_, s_ * 0.80, darken(col, 0.28)), (x, y, s_, s_ * 0.80, col), (x, y, 0.36 * s_, 0.30 * s_, '#f0b030' if i % 5 != 2 else '#a86a20')])
    # ---- our hands
    hands(0.5, 0.800, 0.80, 0.375, ((0.36, 0.40, 16), (0.68, 0.46, 32), (0.96, 0.32, 56)), 0.62)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_conservation'] = hz_legacy_conservation


def hz_legacy_observatories():
    cv = Canvas(7111)
    K.space(cv, '#141a4a', neb='#4a2a7a', nstars=60)
    cv.over(vgrad('#141a4a', '#2a3a6a', 0.5, 0.9), band(0.5, 1.01) * 0.5)
    K.hills(cv, 0.7, '#1e2438', amp=0.03)
    # mountain with the domed observatory on its peak
    cv.shape(poly([(XMIN - 0.05, 0.9), (0.02, 0.7), (0.2, 0.6), (0.36, 0.72), (0.48, 0.9)], soft=1.5), '#2e3448', bevel=0.03, gloss=0.1, shadow=0.3)
    sx, sy = 0.93, 0.08
    dx, dy = 0.2, 0.56
    X.beam(cv, sx, sy, dx, dy, '#ffe9a0', 0.012, 0.8)
    cv.glow(ell(sx, sy, 0.02), '#fff2c0', 0.04, 1.0)
    cv.add('#ffffff', star(sx, sy, 0.05, 4, 0.18) * 0.9)
    cv.shape(rect(dx - 0.09, dy, dx + 0.09, dy + 0.06), '#d8dce2', bevel=0.012, shadow=0.3)
    cv.shape(ell(dx, dy, 0.09, 0.085) * band(-1, dy + 0.002), '#eef0f4', bevel=0.025, depth=1.4, gloss=0.6, shadow=0.3)
    cv.shape(rot(rect(dx - 0.014, dy - 0.09, dx + 0.014, dy), -55, dx, dy), '#1a1e2a', bevel=0.004, shadow=0, outline=0.2)
    # great radio dish on the hills, facing the star
    X.dish(cv, 0.5, 0.66, 0.36, ang=34)
    # gold hexagonal-mirror space telescope above a layered sunshield
    tx, ty = 0.72, 0.27
    cv.shape(poly([(tx - 0.18, ty + 0.08), (tx, ty + 0.0), (tx + 0.18, ty + 0.08), (tx, ty + 0.16)]), '#b898d8', bevel=0.012, gloss=0.6, shadow=0.4)
    cv.shape(poly([(tx - 0.15, ty + 0.07), (tx, ty + 0.0), (tx + 0.15, ty + 0.07), (tx, ty + 0.13)]), '#e4d6f4', bevel=0.01, gloss=0.6, shadow=0.2)
    r, my = 0.024, ty - 0.04
    cols = ((0, (-2, -1, 1, 2)), (1, (-1.5, -0.5, 0.5, 1.5)), (-1, (-1.5, -0.5, 0.5, 1.5)), (2, (-1, 0, 1)), (-2, (-1, 0, 1)))
    hx = [(tx + r * 1.5 * i, my + r * math.sqrt(3) * v) for i, vs in cols for v in vs]
    cv.shape(union(*[regpoly(x, y, r * 0.96, 6, 0.0) for x, y in hx]), '#f2c440', bevel=0.008, gloss=0.9, shadow=0.35, ow=0.007)
    cv.shape(line([(tx, my), (tx, my - 0.07)], 0.008), '#c8ccd4', bevel=0.003, shadow=0.2, outline=0.3)
    cv.shape(ell(tx, my - 0.075, 0.014), '#e6e8ee', bevel=0.006, gloss=0.6, shadow=0.2)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_observatories'] = hz_legacy_observatories


def hz_legacy_physics():
    cv = Canvas(7112)
    cv.fill(tex(cv, '#22342c', 0.3, 6))
    cv.add('#e8f0e8', np.clip((noise(cv.rng, 3, 3) - 0.5) * 1.5, 0, 1) * 0.12)
    for (x0, y0) in [(0.12, 0.14), (0.62, 0.12), (0.1, 0.56)] + ([(-0.22, 0.2), (1.02, 0.5), (-0.2, 0.62)] if WIDE else []):
        segs = []
        for r in range(3):
            x = x0
            while x < x0 + 0.2:
                L = 0.02 + 0.04 * cv.rng.random()
                segs.append(((x, y0 + 0.05 * r), (x + L, y0 + 0.05 * r - 0.01 * cv.rng.random())))
                x += L + 0.015
        cv.over('#dfe8e0', strokes(segs, 0.006) * 0.22)
    # particle-collision burst
    cx, cy = 0.44, 0.42
    for k in range(16):
        a = 2 * math.pi * k / 16 + 0.3 * cv.rng.random()
        c = (cv.rng.random() - 0.5) * 9
        L = 0.16 + 0.16 * cv.rng.random()
        pts = [(cx + r * math.cos(a + c * r), cy + r * math.sin(a + c * r)) for r in np.linspace(0, L, 14)]
        col = ['#ffe25a', '#6ae8ff', '#ff6ad0', '#f4f4f0'][k % 4]
        m = line(pts, 0.009)
        cv.glow(m, col, 0.012, 0.6)
        cv.over(lighten(col, 0.3), m * 0.95)
    cv.glow(ell(cx, cy, 0.04), '#fff2c0', 0.05, 1.0)
    cv.add('#ffffff', star(cx, cy, 0.07, 8, 0.3) * 0.9)
    # chirping gravitational-wave ripple
    xs = np.linspace(XMIN - 0.05, 0.86, 260)
    pts = [(x, 0.77 + (0.012 + 0.07 * ((x - XMIN) / (0.9 - XMIN)) ** 3) * math.sin(14 * x + 22 * x * x)) for x in xs]
    m = line(pts, 0.014)
    cv.glow(m, '#5ad8ff', 0.015, 0.6)
    cv.over('#bff2ff', m)
    # tiny fusion spark where laser beams converge
    fx, fy = 0.8, 0.3
    cv.over('#ff5a8a', strokes([((fx + 0.12 * math.cos(a), fy + 0.12 * math.sin(a)), (fx + 0.02 * math.cos(a), fy + 0.02 * math.sin(a)))
                                for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 0.006) * 0.8)
    cv.glow(ell(fx, fy, 0.02), '#ffd0f0', 0.04, 1.0)
    cv.add('#ffffff', ell(fx, fy, 0.014, soft=2))
    # chalk tray
    cv.shape(band(0.9, 0.96), '#7a5a3a', bevel=0.01, gloss=0.3, shadow=0.4)
    cv.shape(union(rrect(0.2, 0.88, 0.3, 0.905, 0.01), rrect(0.66, 0.885, 0.72, 0.905, 0.01)), '#f4f2ea', bevel=0.008, shadow=0.3)
    return fin(cv, 'silver', 'silver')


ICONS['hz_legacy_physics'] = hz_legacy_physics


if __name__ == '__main__':
    from sheet import run
    run('icons_hl', 'hl', procs=6)
