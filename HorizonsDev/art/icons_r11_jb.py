"""Round 11 "Grandeur" - batch JB: 26 PROJECTS, each an icon AND a splash from one scene (the @wonder decorator),
painter r11-art-e1. A project is a real undertaking: each picture shows the WORK (the catalogue's rolls, the measure,
the pillar, the scale, the tables, the plates, the chart ...); the splash widens it with the place and its people.

    python icons_r11_jb.py [ids] [--procs 4]                                  -> art/out/r11_jb/ icons
    $env:PAINT_MODE='splash'; python icons_r11_jb.py; Remove-Item Env:PAINT_MODE   -> the 26 splashes
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ia import sil, clasp, porthole            # noqa: F401
from icons_r11_ie import bubble, seedling, waves, gavel  # noqa: F401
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


def lions4(cl, cx, top, s, col='#dcb988', bow=0.022, z0=0.0, bold=False, one=False):
    """The lion capital of Ashoka's pillars, s high from the manes to the foot of the bell: four lions back to back (one looks at us, two are seen
    from the side), the drum with the wheel, a galloping horse and a bull, the bell of lotus leaves.  bold = fewer, larger curls and a larger face for small pictures.
    one = 1 or -1: only the lion that looks at us, sitting on his haunches (the feet at 0.555 s), his tail at the right or left."""
    dark, soft = darken(col, 0.80), darken(col, 0.18)

    g = [1.0]                                              # size of the face (about its middle)

    def at_(x, y):
        return cx + x * g[0] * s, top + (0.13 + (y - 0.13) * g[0]) * s

    def E(x, y, z, rx, ry, rz, ang=0.0, k=0.0, c=None):
        f = g[0] * s
        cl.ell(*at_(x, y), z0 + z * s, rx * f, ry * f, rz * f, ang, k * f, c)

    def J(pts, k=0.0, c=None, n=4):
        cl.limb([at_(a, b) + (z0 + e * s, q * g[0] * s) for (a, b, e, q) in pts], k * g[0] * s, c, n)

    def push(x, y, rx, ry, dz, ang=0.0):
        cl.push(*at_(x, y), rx * g[0] * s, ry * g[0] * s, dz * g[0] * s, ang)

    def tint(x, y, rx, ry, c, a):
        cl.tint(*at_(x, y), rx * g[0] * s, ry * g[0] * s, c, a)

    def on(x, y, other=0.0):
        return (cl.at(*at_(x, y), z0 + other * s) - z0) / s

    def lock(x, y, dx, dy, q, lift=0.004, curl=0.35):
        """one curl of a mane: thick in the middle, the tip turns aside"""
        z = on(x, y) + lift
        g = 1 if (x + 1e-6) * 7919 % 0.2 > 0.1 else -1
        J([(x - 0.1 * dx, y - 0.1 * dy, z, q * 0.60), (x + dx * 0.42, y + dy * 0.42, z + 0.35 * q, q * 0.98), (x + dx * 0.88, y + dy * 0.88, z + 0.15 * q, q * 0.62),
           (x + dx * 1.10 - g * curl * dy * 0.45, y + dy * 1.10 + g * curl * dx * 0.45, z, q * 0.22)], 0.0025, col, 4)

    # -- the drum: a wheel in the middle and at each side, animals between them
    R_ = 0.206

    def drum(X_, Y_):
        u, v = (X_ - cx) / s, (Y_ - top) / s
        a = np.sqrt(np.clip(1 - (u / R_) ** 2, 0, 1))
        v = v - bow * (1 - a)
        z = 0.90 * R_ * a - 0.03
        z = z + 0.008 * (np.exp(-((v - 0.563) / 0.008) ** 4) + np.exp(-((v - 0.690) / 0.010) ** 4)) - 0.003 * np.exp(-((v - 0.578) / 0.004) ** 2)
        ph = np.arcsin(np.clip(u / R_, -1, 1))
        for c in (0.0, -1.10, 1.10):
            du, dv = (ph - c) * R_, v - 0.628
            d, an = np.hypot(du, dv), np.arctan2(dv, du)
            z = z + 0.0085 * np.exp(-((d - 0.046) / 0.0060) ** 2) + 0.010 * np.exp(-(d / 0.0105) ** 4) + 0.0055 * np.clip(np.cos(16 * an) * 2.2, 0, 1) * (d < 0.044) * (d > 0.010)
        return np.where((np.abs(u) < R_) & (v > 0.552) & (v < 0.704), z0 + z * s, -9.0)
    # -- the bell
    TT, WW = cl.way([(0, 0.166), (0.05, 0.180), (0.10, 0.166), (0.14, 0.174), (0.18, 0.152), (0.30, 0.170), (0.50, 0.198), (0.70, 0.211), (0.86, 0.204), (0.95, 0.190), (1.0, 0.172)], 14).T

    def bell_(X_, Y_):
        u, v = (X_ - cx) / s, (Y_ - top) / s
        t0 = (v - 0.700) / 0.300
        w = np.interp(t0, TT, WW)
        a = np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1))
        t = (v - bow * 0.9 * (1 - a) - 0.700) / 0.300
        w = np.interp(t, TT, WW)
        a = np.sqrt(np.clip(1 - (u / w) ** 2, 0, 1))
        q = np.arcsin(np.clip(u / w, -1, 1)) / (math.pi / 8)
        f = np.abs(q - np.round(q)) * 2                    # 0 on the rib of a leaf, 1 in the groove
        leaf = np.where(t > 0.18, 0.016 * (1 - f ** 2.6) + 0.004 * np.exp(-(f / 0.13) ** 2) - 0.012, 0.0045 * np.sin(q * 26 + t * 60) * (t < 0.12))
        z = 0.92 * w * a - 0.035 + leaf
        tip = 1.0 - 0.055 * np.clip((f - 0.35) / 0.65, 0, 1) ** 2
        return np.where((np.abs(u) < w) & (t > 0.0) & (t < tip), z0 + z * s, -9.0)
    if one:
        for d in (-1, 1):
            E(d * 0.110, 0.440, 0.010, 0.092, 0.110, 0.100, c=col)
            E(d * 0.150, 0.535, 0.075, 0.060, 0.026, 0.050, k=0.012, c=col)
            for i in range(3):
                E(d * (0.172 + 0.016 * i), 0.541, 0.108 - 0.012 * i, 0.012, 0.014, 0.014, k=0.002, c=col)
        J([(one * 0.150, 0.500, 0.00, 0.018), (one * 0.232, 0.470, 0.02, 0.0165), (one * 0.250, 0.385, 0.03, 0.0150), (one * 0.212, 0.315, 0.03, 0.0140), (one * 0.232, 0.262, 0.03, 0.0130)], 0.004, col)
        for (x, y, a, b) in ((0.232, 0.262, -0.030, -0.062), (0.234, 0.258, 0.010, -0.082), (0.236, 0.262, 0.044, -0.056)):                          # the tuft: three flames
            J([(one * x, y, 0.035, 0.012), (one * (x + 0.45 * a), y + 0.5 * b, 0.040, 0.020), (one * (x + a), y + b, 0.035, 0.004)], 0.004, col)
    else:
        cl.field(cx - 0.25 * s, top + 0.68 * s, cx + 0.25 * s, top + 1.04 * s, bell_, 0.0, col)
        cl.field(cx - 0.25 * s, top + 0.53 * s, cx + 0.25 * s, top + 0.74 * s, drum, 0.0, col)
    z = on(-0.105, 0.628) + 0.002 if not one else -99.0    # the galloping horse
    J([(-0.136, 0.632, z - 0.012, 0.014), (-0.110, 0.627, z, 0.0145), (-0.086, 0.626, z + 0.010, 0.014)], 0, col)
    J([(-0.086, 0.622, z + 0.010, 0.011), (-0.073, 0.602, z + 0.016, 0.0080), (-0.060, 0.607, z + 0.022, 0.0060)], 0.003, col)
    for (a, b, c_, d_) in ((-0.088, 0.634, -0.062, 0.646), (-0.092, 0.636, -0.071, 0.664), (-0.134, 0.638, -0.152, 0.654), (-0.130, 0.640, -0.141, 0.668)):
        J([(a, b, z + 0.4 * (a + 0.105), 0.0075), (c_, d_, z + 0.4 * (c_ + 0.105) - 0.002, 0.0046)], 0.002, col)
    J([(-0.146, 0.626, z - 0.016, 0.0060), (-0.160, 0.614, z - 0.028, 0.0042)], 0.002, col)
    z = on(0.105, 0.628) + 0.002 if not one else -99.0     # the bull
    J([(0.080, 0.625, z + 0.010, 0.0165), (0.108, 0.621, z, 0.0175), (0.130, 0.626, z - 0.012, 0.0140)], 0, col)
    E(0.122, 0.606, z - 0.006, 0.013, 0.010, 0.010, k=0.006, c=col)
    J([(0.130, 0.614, z - 0.010, 0.0120), (0.146, 0.622, z - 0.020, 0.0100), (0.156, 0.634, z - 0.028, 0.0070)], 0.004, col)
    J([(0.144, 0.611, z - 0.018, 0.0040), (0.157, 0.599, z - 0.026, 0.0026)], 0.0, col)
    for a in (0.076, 0.090, 0.124, 0.137):
        J([(a, 0.636, z - 0.45 * (a - 0.105), 0.0075), (a + 0.002, 0.665, z - 0.45 * (a - 0.105), 0.0052)], 0.002, col)
    # -- the lions at the sides
    for d in () if one else (-1, 1):
        E(d * 0.108, 0.345, -0.05, 0.100, 0.212, 0.11, c=col)
        E(d * 0.150, 0.320, -0.03, 0.074, 0.150, 0.085, k=0.04, c=col)
        J([(d * 0.176, 0.37, 0.010, 0.043), (d * 0.182, 0.45, 0.022, 0.031), (d * 0.176, 0.525, 0.022, 0.029)], 0.02, col)
        E(d * 0.198, 0.536, 0.030, 0.044, 0.023, 0.034, k=0.010, c=col)
        for i in range(3):
            E(d * (0.214 + 0.012 * i), 0.541 + 0.001 * i, 0.050 - 0.012 * i, 0.010, 0.013, 0.012, k=0.002, c=col)
        E(d * 0.142, 0.112, -0.005, 0.068, 0.070, 0.066, k=0.02, c=col)                            # skull
        E(d * 0.190, 0.176, -0.010, 0.038, 0.026, 0.018, c=dark)                                    # the open mouth
        J([(d * 0.150, 0.100, 0.012, 0.050), (d * 0.196, 0.114, 0.024, 0.041), (d * 0.232, 0.121, 0.024, 0.031)], 0.018, col)
        E(d * 0.254, 0.100, 0.024, 0.014, 0.013, 0.016, ang=d * 25, k=0.006, c=soft)
        E(d * 0.212, 0.147, 0.040, 0.033, 0.016, 0.022, ang=d * 4, k=0.012, c=col)
        J([(d * 0.142, 0.196, 0.012, 0.038), (d * 0.186, 0.214, 0.018, 0.024), (d * 0.222, 0.207, 0.020, 0.019)], 0.012, col)
        E(d * 0.222, 0.224, 0.018, 0.013, 0.016, 0.014, k=0.010, c=col)
        J([(d * 0.236, 0.148, 0.034, 0.0068), (d * 0.233, 0.172, 0.034, 0.0022)], 0, lighten(col, 0.4))
        J([(d * 0.217, 0.200, 0.030, 0.0058), (d * 0.218, 0.182, 0.030, 0.0020)], 0, lighten(col, 0.4))
        for i in range(3):                                                                           # whiskers cut into the lip
            push(d * (0.206 + 0.010 * i), (0.132 + 0.007 * i), 0.011, 0.0018, -0.0035, d * 12)
        J([(d * 0.158, 0.078, 0.036, 0.012), (d * 0.182, 0.076, 0.050, 0.015), (d * 0.204, 0.092, 0.050, 0.009)], 0.010, col)             # brow
        push(d * 0.187, 0.098, 0.015, 0.009, -0.014)
        E(d * 0.186, 0.099, on(d * 0.186, 0.099) - 0.004, 0.0115, 0.0090, 0.011, c=lighten(col, 0.1))
        tint(d * 0.188, 0.099, 0.0185, 0.0125, dark, 0.35)
        tint(d * 0.189, 0.099, 0.0080, 0.0080, dark, 1.0)
        for (x, y, dx, dy) in (((0.120, 0.056, -0.050, -0.006), (0.116, 0.096, -0.044, 0.030), (0.126, 0.146, -0.030, 0.052), (0.130, 0.192, -0.016, 0.056)) if bold else
                               ((0.136, 0.050, -0.044, -0.014), (0.106, 0.058, -0.040, 0.000), (0.130, 0.074, -0.044, 0.012),
                                (0.106, 0.092, -0.036, 0.026), (0.126, 0.112, -0.032, 0.036), (0.100, 0.130, -0.020, 0.042), (0.130, 0.150, -0.024, 0.042),
                                (0.108, 0.170, -0.012, 0.046), (0.136, 0.192, -0.014, 0.046))):
            lock(d * x, y, d * dx, dy, 0.0225 if bold else 0.0140, 0.010)
        for j, y in enumerate((0.242, 0.304, 0.366) if bold else (0.232, 0.270, 0.308, 0.346, 0.384)):
            for x in np.linspace(0.112, 0.206 - 0.006 * abs(j - 1.0), 3 if bold else 4) + (0.012 if j % 2 else 0.0):
                lock(d * x, y, d * (0.006 + 0.10 * (x - 0.13)), 0.070 if bold else 0.046, 0.0225 if bold else 0.0150, 0.004)
        E(d * 0.128, 0.058, 0.052, 0.019, 0.025, 0.014, ang=-d * 28, c=col)                          # ear
        push(d * 0.130, 0.060, 0.009, 0.013, -0.012, -d * 28)
    # -- the lion that looks at us
    E(0, 0.365, 0.02, 0.112, 0.200, 0.13, c=col)
    E(0, 0.215, 0.03, 0.128, 0.175, 0.12, k=0.03, c=col)
    for d in (-1, 1):
        J([(d * 0.062, 0.385, 0.125, 0.044), (d * 0.068, 0.455, 0.140, 0.031), (d * 0.067, 0.525, 0.142, 0.029)], 0.018, col)
        E(d * 0.069, 0.537, 0.165, 0.043, 0.024, 0.042, k=0.010, c=col)
        for i in range(4):
            E(d * 0.069 + (i - 1.5) * 0.0195, 0.545, 0.196 - 0.004 * abs(i - 1.5), 0.0105, 0.0135, 0.016, k=0.003, c=col)
    for a in np.linspace(-90, 270, 16 if bold else 25)[:-1]:                                        # rays of the mane, two rings
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        lock(0.092 * c, 0.122 + 0.098 * q, 0.050 * c, 0.050 * q, 0.0250 if bold else 0.0160, 0.004)
    for (y, n, w) in (((0.250, 5, 0.100), (0.312, 4, 0.084), (0.374, 3, 0.052)) if bold else
                      ((0.240, 7, 0.108), (0.276, 6, 0.100), (0.312, 7, 0.100), (0.350, 6, 0.084), (0.388, 5, 0.066), (0.424, 4, 0.046))):
        for x in np.linspace(-w, w, n):
            lock(x + 1e-4, y, 0.16 * x, 0.074 if bold else 0.050, 0.0255 if bold else 0.0168, 0.006)
    for a in np.linspace(-90, 270, 14 if bold else 21)[:-1]:
        c, q = math.cos(math.radians(a + 8)), math.sin(math.radians(a + 8))
        lock(0.066 * c, 0.122 + 0.074 * q, 0.046 * c, 0.046 * q, 0.0230 if bold else 0.0165, 0.012)
    g[0] = 1.14 if bold else 1.0
    E(0, 0.112, 0.120, 0.074, 0.078, 0.082, k=0.004, c=col)
    for d in (-1, 1):
        E(d * 0.046, 0.146, 0.158, 0.032, 0.036, 0.036, k=0.016, c=col)
    E(0, 0.196, 0.178, 0.041, 0.030, 0.012, c=dark)                                                 # the open mouth
    J([(0, 0.052, 0.180, 0.016), (0, 0.094, 0.208, 0.0185), (0, 0.130, 0.230, 0.0215)], 0.018, col)
    for d in (-1, 1):
        E(d * 0.023, 0.160, 0.222, 0.029, 0.0205, 0.026, ang=d * 14, k=0.007, c=col)
        J([(d * 0.047, 0.166, 0.186, 0.013), (d * 0.051, 0.194, 0.176, 0.011), (d * 0.036, 0.220, 0.186, 0.013)], 0.008, col)
    E(0, 0.226, 0.186, 0.037, 0.016, 0.030, k=0.009, c=col)
    E(0, 0.244, 0.182, 0.022, 0.018, 0.022, k=0.010, c=col)
    E(0, 0.207, 0.192, 0.020, 0.011, 0.012, c=darken(col, 0.35))                                   # tongue
    for d in (-1, 1):
        J([(d * 0.023, 0.176, 0.234, 0.0068), (d * 0.0215, 0.195, 0.230, 0.0022)], 0, lighten(col, 0.45))
        J([(d * 0.018, 0.216, 0.212, 0.0055), (d * 0.0185, 0.203, 0.212, 0.0020)], 0, lighten(col, 0.45))
    for d in (-1, 1):
        for i in range(3):
            push(d * (0.030 + 0.004 * i), (0.150 + 0.008 * i), 0.012, 0.0018, -0.0035, d * (24 - 8 * i))
    E(0, 0.140, 0.244, 0.0255, 0.0130, 0.015, k=0.003, c=soft)
    for d in (-1, 1):
        tint(d * 0.0100, 0.143, 0.0058, 0.0040, dark, 0.8)
        push(d * 0.036, 0.100, 0.019, 0.013, -0.022)
        z = on(d * 0.036, 0.101)
        E(d * 0.036, 0.101, z - 0.003, 0.0165, 0.0130, 0.014, c=lighten(col, 0.12))
        tint(d * 0.036, 0.101, 0.0240, 0.0165, dark, 0.40)
        tint(d * 0.035, 0.102, 0.0092, 0.0094, dark, 1.0)
        J([(d * 0.057, 0.106, z + 0.004, 0.0052), (d * 0.036, 0.0870, z + 0.012, 0.0062), (d * 0.015, 0.109, z + 0.008, 0.0050)], 0.002, col)
        J([(d * 0.060, 0.080, z + 0.012, 0.0110), (d * 0.034, 0.072, z + 0.024, 0.0130), (d * 0.012, 0.087, z + 0.030, 0.0095)], 0.008, col)
        E(d * 0.071, 0.050, 0.128, 0.0235, 0.0255, 0.018, ang=d * 25, c=col)
        push(d * 0.072, 0.052, 0.011, 0.013, -0.014)


def tusker(cl, x, base, h, d=1, col='#82786f', step=0.0, z0=0.0, cloth=None, band=None, tusk='#f2e8d0', trunk=0):
    """An elephant from the side, h tall at the shoulder, d = 1 looks to the right; trunk 0 hangs, 1 is stretched forward, 2 raised."""
    r = np.random.default_rng(int(abs(x * 977 + base * 331) * 1000) & 0xffff)
    dk, pale = darken(col, 0.28), mix(col, '#c8a894', 0.45)

    def E(a, b, z, rx, ry, rz, ang=0.0, k=0.0, c=None, **q):
        cl.ell(x + d * a * h, base - b * h, z0 + z * h, rx * h, ry * h, rz * h, ang * d, k * h, c, **q)

    def J(pts, k=0.0, c=None, n=5, flat=1.0):
        cl.limb([(x + d * a * h, base - b * h, z0 + e * h, q * h) for (a, b, e, q) in pts], k * h, c, n, flat)

    for (a, z, st) in ((0.21, -0.12, -step), (-0.27, -0.12, step)):                                  # far legs
        J([(a, 0.50, z, 0.100), (a + 0.02 + st * 0.4, 0.27, z, 0.076), (a + st, 0.05, z, 0.080)], 0.02, dk)
    J([(-0.45, 0.80, -0.02, 0.022), (-0.545, 0.62, 0.0, 0.017), (-0.54, 0.40, 0.0, 0.013), (-0.55, 0.32, 0.0, 0.020)], 0.0, dk)
    E(-0.02, 0.665, 0.0, 0.455, 0.275, 0.24, c=col)
    E(0.02, 0.560, 0.02, 0.350, 0.205, 0.22, k=0.05, c=col)
    E(-0.06, 0.850, 0.0, 0.300, 0.125, 0.16, ang=-3, k=0.08, c=col)
    E(-0.335, 0.640, 0.02, 0.170, 0.235, 0.20, k=0.06, c=col)
    E(0.300, 0.660, 0.03, 0.165, 0.235, 0.20, k=0.06, c=col)
    for (a, z, st) in ((0.30, 0.10, step), (-0.345, 0.10, -step)):                                   # near legs
        J([(a, 0.52, z, 0.118), (a + 0.03 + st * 0.4, 0.27, z + 0.01, 0.083), (a + st, 0.055, z + 0.01, 0.088)], 0.05, col)
        for i in range(4):
            E(a + st + (i - 1.2) * 0.040, 0.026, z + 0.075, 0.019, 0.018, 0.014, c=lighten(col, 0.38))
    E(0.500, 0.800, 0.05, 0.180, 0.205, 0.17, ang=18, k=0.05, c=col)                                # head: two domes, cheek, brow
    E(0.505, 0.955, 0.05, 0.110, 0.085, 0.11, ang=20, k=0.05, c=col)
    E(0.590, 0.740, 0.08, 0.105, 0.120, 0.11, k=0.05, c=col)
    ways = {0: [(0.640, 0.760, 0.09, 0.105), (0.735, 0.580, 0.10, 0.080), (0.745, 0.360, 0.10, 0.060), (0.760, 0.180, 0.10, 0.046), (0.840, 0.120, 0.10, 0.036), (0.880, 0.170, 0.10, 0.028)],
            1: [(0.640, 0.760, 0.09, 0.105), (0.750, 0.600, 0.10, 0.082), (0.850, 0.440, 0.10, 0.062), (0.970, 0.360, 0.10, 0.048), (1.080, 0.390, 0.10, 0.036)],
            2: [(0.640, 0.760, 0.09, 0.105), (0.780, 0.680, 0.10, 0.082), (0.900, 0.760, 0.10, 0.062), (0.940, 0.930, 0.10, 0.048), (0.880, 1.060, 0.10, 0.036)]}[trunk]
    J(ways, 0.04, col, 7)
    F = Clay.way(ways, 14)
    for q, w in zip(F[4::4], F[5::4]):                                                                # rings of the trunk
        tx, ty = w[0] - q[0], w[1] - q[1]
        n = math.hypot(tx, ty) or 1.0
        cl.push(x + d * q[0] * h, base - q[1] * h, q[3] * h * 0.95, 0.0055 * h, -0.0075 * h, ang=math.degrees(math.atan2(-tx, -ty * d)) if n else 0.0)
    J([(0.655, 0.655, 0.130, 0.030), (0.760, 0.560, 0.165, 0.026), (0.865, 0.560, 0.180, 0.018), (0.935, 0.610, 0.180, 0.007)], 0.006, tusk)
    E(0.655, 0.665, 0.135, 0.045, 0.040, 0.035, k=0.02, c=col)
    # the ear: a big thin leaf with a rolled upper edge and a hanging tip
    ex, ey = x + d * 0.375 * h, base - 0.735 * h

    def ear(X_, Y_):
        u, v = (X_ - ex) * d / h, (Y_ - ey) / h
        a = np.arctan2(v, u)
        R_ = 0.175 + 0.045 * np.cos(2 * (a - 1.45)) + 0.035 * np.exp(-((a - 1.75) / 0.45) ** 2) + 0.007 * np.sin(9 * a)
        q = np.hypot(u, v) / R_
        zz = 0.215 + 0.030 * (1 - q ** 2) + 0.012 * np.sin(7 * a + 1.0) * q ** 2 - 0.10 * np.clip(u - 0.03, 0, 1) + 0.014 * np.exp(-((q - 0.93) / 0.06) ** 2)
        return np.where(q < 1, z0 + zz * h, -9.0)
    cl.field(ex - 0.27 * h, ey - 0.27 * h, ex + 0.27 * h, ey + 0.32 * h, ear, 0.012 * h, mix(col, dk, 0.35))
    cl.tint(ex - d * 0.03 * h, ey + 0.05 * h, 0.10 * h, 0.13 * h, pale, 0.45, soft=1.0)
    cl.tint(x + d * 0.655 * h, base - 0.72 * h, 0.08 * h, 0.09 * h, pale, 0.35, soft=1.2)
    ax, ay = x + d * 0.600 * h, base - 0.830 * h
    cl.push(ax, ay, 0.030 * h, 0.022 * h, -0.020 * h)
    cl.ell(ax, ay, cl.at(ax, ay) - 0.004 * h, 0.017 * h, 0.014 * h, 0.014 * h, col='#1a1410')
    J([(0.565, 0.850, 0.225, 0.008), (0.600, 0.862, 0.235, 0.010), (0.632, 0.842, 0.225, 0.007)], 0.004, col)
    # wrinkled skin
    t = KS.tile(1.1, 77)
    ph = r.random(2)
    cl.wave(lambda X_, Y_: 0.0022 * h * KS.samp(t, X_ / h * 0.40 + ph[0], Y_ / h * 0.70 + ph[1]) + 0.0014 * h * np.sin(Y_ / h * 95 + 3.0 * KS.samp(t, X_ / h * 0.3, Y_ / h * 0.3)),
            x - 1.2 * h, base - 1.1 * h, x + 1.2 * h, base)
    if cloth is not None:                                                                             # a saddle cloth with a border
        w = cl._w(x - 0.30 * h, base - 1.0 * h, x + 0.30 * h, base - 0.40 * h)
        if w is not None:
            u, v = (cl.X[w] - x) * d / h, (base - cl.Y[w]) / h
            q = np.clip(np.minimum(np.minimum(u + 0.25, 0.16 - u), v - 0.50) / 0.006, 0, 1)
            e = np.clip((0.028 - np.minimum(np.minimum(u + 0.25, 0.16 - u), v - 0.50)) / 0.006, 0, 1) * q
            on_ = cl.z[w] > -5
            cl.c[w] += (PT.C(cloth) - cl.c[w]) * (q * on_)[..., None]
            cl.c[w] += (PT.C('#e8b83a') - cl.c[w]) * (e * on_)[..., None]
            cl.z[w] += (0.012 * h * q * on_).astype(np.float32)
    if band is not None:                                                                              # chest band and girth of rope
        J([(0.40, 0.66, 0.13, 0.016), (0.34, 0.52, 0.20, 0.018), (0.20, 0.56, 0.24, 0.018), (-0.10, 0.62, 0.25, 0.018), (-0.42, 0.66, 0.20, 0.018), (-0.53, 0.68, 0.06, 0.018)], 0.0, band)
        J([(0.17, 0.93, 0.10, 0.015), (0.19, 0.72, 0.25, 0.015), (0.16, 0.46, 0.20, 0.015)], 0.0, band)
    return x - d * 0.53 * h, base - 0.68 * h                                                          # where the ropes start


def zebu(cl, x, base, h, d=1, col='#d8cbb8', z0=0.0, graze=False, horn='#5a4a3c'):
    """A humped ox or cow from the side, h tall at the back."""
    dk = darken(col, 0.30)

    def E(a, b, z, rx, ry, rz, ang=0.0, k=0.0, c=None):
        cl.ell(x + d * a * h, base - b * h, z0 + z * h, rx * h, ry * h, rz * h, ang * d, k * h, c)

    def J(pts, k=0.0, c=None, n=4, flat=1.0):
        cl.limb([(x + d * a * h, base - b * h, z0 + e * h, q * h) for (a, b, e, q) in pts], k * h, c, n, flat)
    for (a, e) in ((0.22, 0.02), (-0.44, -0.02)):
        J([(a, 0.55, -0.10, 0.075), (a + e, 0.28, -0.10, 0.045), (a, 0.05, -0.10, 0.036)], 0.0, dk)
        E(a + 0.01, 0.025, -0.10, 0.042, 0.028, 0.04, c='#3a2e26')
    J([(-0.58, 0.86, 0.0, 0.026), (-0.66, 0.62, 0.0, 0.018), (-0.65, 0.30, 0.0, 0.016), (-0.655, 0.22, 0.0, 0.026)], 0.0, dk)
    J([(-0.46, 0.73, 0.0, 0.215), (-0.10, 0.68, 0.0, 0.240), (0.26, 0.72, 0.0, 0.225)], 0.04, col)
    E(0.170, 0.935, 0.0, 0.165, 0.135, 0.13, ang=-12, k=0.10, c=col)
    E(-0.52, 0.82, 0.04, 0.090, 0.100, 0.10, k=0.05, c=col)
    if graze:
        nk, hd = [(0.30, 0.78, 0.0, 0.180), (0.50, 0.58, 0.03, 0.120), (0.62, 0.36, 0.04, 0.090)], [(0.62, 0.34, 0.06, 0.092), (0.69, 0.18, 0.07, 0.066), (0.73, 0.08, 0.07, 0.052)]
        ho, er = (0.60, 0.42), (0.53, 0.38)
    else:
        nk, hd = [(0.30, 0.80, 0.0, 0.180), (0.50, 0.92, 0.03, 0.125), (0.62, 1.00, 0.04, 0.095)], [(0.63, 1.01, 0.06, 0.095), (0.75, 0.90, 0.07, 0.068), (0.835, 0.80, 0.07, 0.054)]
        ho, er = (0.60, 1.08), (0.52, 1.02)
    J(nk, 0.05, col)
    J([(0.34, 0.56, 0.0, 0.055), (0.50, 0.66, 0.02, 0.050), (nk[2][0] - 0.02, nk[2][1] - 0.13, 0.03, 0.036)], 0.05, col, 4, 0.6)
    J(hd, 0.03, col)
    E(hd[2][0] + 0.01, hd[2][1] - 0.01, 0.08, 0.052, 0.046, 0.045, k=0.02, c='#6a5448')
    for z in (0.02, 0.10):
        J([(ho[0], ho[1], z, 0.026), (ho[0] + 0.02, ho[1] + 0.12, z + 0.02, 0.019), (ho[0] + 0.12, ho[1] + 0.20, z, 0.007)], 0.0, horn)
    E(er[0], er[1], 0.13, 0.085, 0.034, 0.02, ang=-24, k=0.01, c=dk)
    cl.tint(x + d * (hd[0][0] + 0.055) * h, base - (hd[0][1] - 0.035) * h, 0.018 * h, 0.015 * h, '#16100c', 0.95)
    for (a, e) in ((0.30, 0.02), (-0.50, -0.03)):
        J([(a, 0.60, 0.10, 0.105), (a + e, 0.30, 0.10, 0.050), (a, 0.05, 0.10, 0.038)], 0.05, col)
        E(a + 0.01, 0.028, 0.10, 0.045, 0.030, 0.04, c='#3a2e26')


def hut3(cl, x, base, w, h, wall='#c08a58', thatch='#b89254', door=0.0, z0=0.0, seed=1):
    """A round hut of mud with a pointed roof of straw; w = half its width."""
    t = KS.tile(1.0, 78)
    ph = np.random.default_rng(seed).random(4)
    cl.skirt(x, base - 0.52 * h, base, 0.92 * w, w, z0, 0.8, wall, 5, 0.006, 0, 0, 0.16)
    cl.stain(lambda X_, Y_: 0.10 * KS.samp(t, X_ / w * 0.10 + ph[0], Y_ / w * 0.10 + ph[1]) - 0.25 * KS.step(base - 0.10 * h, base + 0.02 * h, Y_), x - 1.1 * w, base - 0.6 * h, x + 1.1 * w, base + 0.2 * w)
    if door is not None:
        dx = x + door * w
        cl.tint(dx, base - 0.13 * h, 0.17 * w, 0.24 * h, '#24160e', 1.0, soft=0.12)
        cl.limb([(dx - 0.19 * w, base + 0.02 * h, z0 + 0.80 * w, 0.028 * w), (dx - 0.19 * w, base - 0.36 * h, z0 + 0.80 * w, 0.028 * w)], 0, '#7a5230')
        cl.limb([(dx + 0.19 * w, base + 0.02 * h, z0 + 0.80 * w, 0.028 * w), (dx + 0.19 * w, base - 0.36 * h, z0 + 0.80 * w, 0.028 * w)], 0, '#7a5230')
        cl.limb([(dx - 0.24 * w, base - 0.37 * h, z0 + 0.82 * w, 0.034 * w), (dx + 0.24 * w, base - 0.37 * h, z0 + 0.82 * w, 0.034 * w)], 0, '#7a5230')
    y0, y1, w1 = base - h, base - 0.42 * h, 1.36 * w

    def roof(X_, Y_):
        tt = np.clip((Y_ - y0) / (y1 - y0), 0, 1.4)
        ww = 0.05 * w + (w1 - 0.05 * w) * np.minimum(tt, 1.0) ** 0.92
        u = (X_ - x) / ww
        c = np.sqrt(np.clip(1 - u * u, 0, 1))
        a = np.arcsin(np.clip(u, -1, 1))
        q = KS.samp(t, a * 0.95 + ph[2], tt * 0.10 + ph[3])
        steps = 0.040 * w * np.clip(np.sin(tt * 19.0 + 0.5 * q), 0, 1) ** 3
        return np.where((np.abs(u) < 1) & (Y_ > y0) & (Y_ < y1 + 0.20 * w1 * (c - 0.35) + 0.035 * w * q), z0 + 0.86 * ww * c + 0.022 * w * q + steps, -9.0)
    cl.field(x - w1, y0, x + w1, y1 + 0.4 * w1, roof, 0.0, thatch)
    cl.stain(lambda X_, Y_: 0.16 * KS.samp(t, np.arcsin(np.clip((X_ - x) / w1, -1, 1)) * 1.9 + ph[2], (Y_ - y0) / h * 0.16 + ph[3]) * (Y_ < y1 + 0.2 * w1), x - w1, y0, x + w1, y1 + 0.3 * w1)
    cl.ell(x, y0 + 0.02 * h, z0 + 0.03 * w, 0.10 * w, 0.06 * h, 0.1 * w, k=0.02 * w, col=darken(thatch, 0.15))


def pot3(cl, x, base, h, col='#a8562e', z0=0.0):
    """A round water jar."""
    cl.ell(x, base - 0.42 * h, z0, 0.44 * h, 0.42 * h, 0.44 * h, col=col)
    cl.ell(x, base - 0.84 * h, z0, 0.20 * h, 0.12 * h, 0.2 * h, k=0.06 * h, col=col)
    cl.ell(x, base - 0.95 * h, z0 + 0.02 * h, 0.27 * h, 0.055 * h, 0.27 * h, col=col)
    cl.tint(x, base - 0.965 * h, 0.17 * h, 0.022 * h, '#1c0e08', 0.9)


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
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

W0, W1 = (XMIN, XMAX) if not ICON else (0.0, 1.0)          # full width in either mode
SIT = dict(h=(0.04, 0.70), n=(0.02, 0.58), p=(-0.04, 0.27), l1=[(0.20, 0.29), (0.22, 0.0)], l2=[(0.17, 0.27), (0.18, 0.0)],
           a1=[(0.12, 0.44), (0.25, 0.42)], a2=[(0.10, 0.44), (0.23, 0.40)])


# ===================================================================================== helpers (motif signature where they are motifs)
def seated(cv, x, base, s, d=1, coat='#f0ece0', head='hair', headc=None, skin=None):
    """A figure seated on a low stool or bench (writing, reading, reciting); s = the figure's standing height."""
    S(cv, rect(x - d * s * 0.12 - s * 0.06, base - s * 0.27, x - d * s * 0.12 + s * 0.10, base), '#6a4a2a', bv=0.004, sh=0.2)
    return person(cv, x, base, s, d=d, pose=dict(SIT), coat=coat, head=head, headc=headc, skin=skin, wang=82)   # wang: a dict pose cannot key the default


def pigeonholes(cv, x0, x1, y0, y1, rows=4, col='#7a5432', ends='#e8d8b0', dim=0.0):
    """A wall of wooden pigeonhole shelves holding rolled scrolls (round ends) - Alexandria, Nanjing."""
    S(cv, rect(x0, y0, x1, y1), col, bv=0.008, gl=0.2, sh=0.3)
    cw, rh = 0.075, (y1 - y0) / rows
    for r in range(rows):
        for c in range(int((x1 - x0) / cw)):
            cx_, cy_ = x0 + (c + 0.5) * cw, y0 + (r + 0.5) * rh
            D(cv, rect(cx_ - cw * 0.44, cy_ - rh * 0.42, cx_ + cw * 0.44, cy_ + rh * 0.42), '#2a1a10', depth=-1)
            cv.over(ends, ells([(cx_ + dx * cw * 0.2, cy_ + dy * rh * 0.18, cw * 0.12, cw * 0.12) for dx, dy in ((-1, 0.8), (1, 0.8), (0, -0.4))]))
            cv.over('#7a6a4a', ells([(cx_ + dx * cw * 0.2, cy_ + dy * rh * 0.18, cw * 0.05, cw * 0.05) for dx, dy in ((-1, 0.8), (1, 0.8), (0, -0.4))]))
    if dim:
        cv.mul(rect(x0, y0, x1, y1), dim)


def roll(cv, x0, x1, y, r, col='#ecdcae', tag='#f4ead0', ink='#a8281e'):
    """A papyrus roll lying horizontally, with a parchment tag (sillybos) hanging from it."""
    S(cv, union(rect(x0, y - r, x1, y + r), ell(x1, y, r * 0.4, r)), vgrad(lighten(col, 0.15), darken(col, 0.2), y - r, y + r), bv=0.02, gl=0.4, sh=0.4)
    D(cv, ell(x0, y, r * 0.4, r), darken(col, 0.15))
    D(cv, ring(x0, y, r * 0.25, r * 0.6, mw(0.008, 0.003)), darken(col, 0.35))
    thin(cv, line([(x0 + 0.02, y + r * 0.6), (x0 + 0.03, y + r * 1.9)], mw(0.008, 0.003)), '#7a5a3a', sh=0.1)
    S(cv, rot(rect(x0 + 0.005, y + r * 1.8, x0 + 0.065, y + r * 2.7), -10, x0 + 0.035, y + r * 2.2), tag, bv=0.004, gl=0.2, sh=0.3)
    D(cv, rot(line([(x0 + 0.015, y + r * 2.2), (x0 + 0.055, y + r * 2.2)], mw(0.008, 0.003)), -10, x0 + 0.035, y + r * 2.2), ink)


def table(cv, x0, x1, top, h=0.05, col='#6a4428', legs=True, base=None):
    S(cv, rect(x0, top, x1, top + h), vgrad(lighten(col, 0.15), darken(col, 0.2), top, top + h), bv=0.008, gl=0.4, sh=0.45)
    if legs and base:
        S(cv, union(rect(x0 + 0.03, top + h, x0 + 0.06, base), rect(x1 - 0.06, top + h, x1 - 0.03, base)), darken(col, 0.2), bv=0.006, sh=0.3)


def volume(cv, x0, x1, top, h, cover, tie='#c8302a', spine=None):
    """A thick string-bound East Asian volume lying flat, seen from the front edge."""
    S(cv, rect(x0, top, x1, top + h), vgrad(lighten(cover, 0.18), darken(cover, 0.2), top, top + h), bv=0.006, gl=0.4, sh=0.35)
    D(cv, rect(x0 + (x1 - x0) * 0.04, top + h * 0.3, x1 - (x1 - x0) * 0.04, top + h * 0.7), '#f4ecd8', ol=0.2)
    D(cv, rect(x0 + (x1 - x0) * 0.25, top, x0 + (x1 - x0) * 0.29, top + h), tie, ol=0.2)


def lion_capital(cv, cx, top, s, col='#e8c890'):
    """The Ashokan capital: four lions back to back (three seen), a drum with a wheel, a bell of lotus petals."""
    S(cv, union(ell(cx, top + s * 0.86, s * 0.30, s * 0.10), poly([(cx - s * 0.30, top + s * 0.86), (cx + s * 0.30, top + s * 0.86), (cx + s * 0.16, top + s * 1.12), (cx - s * 0.16, top + s * 1.12)])),
      vgrad(lighten(col, 0.1), darken(col, 0.25), top + s * 0.8, top + s * 1.12), bv=0.012, gl=0.6, sh=0.35)               # lotus bell
    cv.over(darken(col, 0.35), lines([((cx + t * s * 0.3, top + s * 0.88), (cx + t * s * 0.16, top + s * 1.1)) for t in np.linspace(-0.9, 0.9, 7)], mw(0.006, 0.0025)) * 0.6)
    S(cv, rect(cx - s * 0.32, top + s * 0.66, cx + s * 0.32, top + s * 0.82), col, bv=0.01, gl=0.6, sh=0.3)                 # the drum
    D(cv, ring(cx, top + s * 0.74, s * 0.06, s * 0.06, mw(0.01, 0.004)), darken(col, 0.4))
    D(cv, lines([((cx + s * 0.06 * math.cos(a), top + s * 0.74 + s * 0.06 * math.sin(a)), (cx, top + s * 0.74)) for a in np.linspace(0, 6.28, 9)[:-1]], mw(0.006, 0.0025)), darken(col, 0.4))
    for k in (-1, 1):                                                                                 # side lions in profile
        x = cx + k * s * 0.17
        S(cv, union(ell(x, top + s * 0.50, s * 0.14, s * 0.18), poly([(x - s * 0.1, top + s * 0.66), (x + s * 0.1, top + s * 0.66), (x + k * s * 0.08, top + s * 0.44)])),
          vgrad(lighten(col, 0.1), darken(col, 0.3), top + s * 0.3, top + s * 0.66), bv=0.02, gl=0.6, sh=0.3)
        S(cv, ell(x + k * s * 0.10, top + s * 0.40, s * 0.08, s * 0.07), col, bv=0.012, gl=0.6, sh=0.2)
    S(cv, union(ell(cx, top + s * 0.36, s * 0.17, s * 0.20), rect(cx - s * 0.12, top + s * 0.4, cx + s * 0.12, top + s * 0.66)), vgrad(lighten(col, 0.18), darken(col, 0.2), top + s * 0.16, top + s * 0.66), bv=0.025, gl=0.7, sh=0.35)
    D(cv, ell(cx, top + s * 0.40, s * 0.08, s * 0.09), lighten(col, 0.12))                           # the facing lion's face
    D(cv, ells([(cx - s * 0.035, top + s * 0.37, s * 0.014, s * 0.014), (cx + s * 0.035, top + s * 0.37, s * 0.014, s * 0.014)]), '#4a3418')


def tankard(cv, cx, cy, s, wood='#9a6a3a', hoop='#5a5e66'):
    S(cv, ring(cx + s * 0.32, cy, s * 0.14, s * 0.2, s * 0.07), darken(wood, 0.1), bv=0.01, gl=0.4, sh=0.3)
    m = poly([(cx - s * 0.28, cy - s * 0.38), (cx + s * 0.28, cy - s * 0.38), (cx + s * 0.32, cy + s * 0.4), (cx - s * 0.32, cy + s * 0.4)])
    S(cv, m, hgrad(lighten(wood, 0.2), darken(wood, 0.25), cx - s * 0.3, cx + s * 0.3), bv=0.02, gl=0.4, sh=0.4)
    cv.over(darken(wood, 0.35), lines([((cx + t * s * 0.28, cy - s * 0.36), (cx + t * s * 0.32, cy + s * 0.38)) for t in np.linspace(-0.6, 0.6, 4)], mw(0.006, 0.0025)) * 0.6)
    for y in (cy - s * 0.24, cy + s * 0.26):
        D(cv, rect(cx - s * 0.31, y - s * 0.035, cx + s * 0.31, y + s * 0.035), hoop, gl=0.6)
    S(cv, ell(cx, cy - s * 0.40, s * 0.30, s * 0.08), '#f4ead0', bv=0.01, gl=0.3, sh=0)                  # the froth


def loaf(cv, cx, cy, s, col='#c8863a'):
    S(cv, ell(cx, cy, s * 0.5, s * 0.32) * band(-9, cy + s * 0.18), rgrad(cx - s * 0.1, cy - s * 0.15, s * 0.6, lighten(col, 0.25), darken(col, 0.3)), bv=0.03, gl=0.5, sh=0.4)
    cv.over(darken(col, 0.35), lines([((cx + t * s * 0.3, cy - s * 0.22), (cx + t * s * 0.3 + s * 0.08, cy - s * 0.02)) for t in (-0.6, 0.0, 0.6)], mw(0.01, 0.004)) * 0.7)


def astrolabe(cv, cx, cy, s, col=BRASS):
    S(cv, union(ell(cx, cy, s * 0.42), ell(cx, cy - s * 0.46, s * 0.08), ), vgrad(lighten(col, 0.25), darken(col, 0.3), cy - s * 0.5, cy + s * 0.42), bv=0.02, gl=0.8, sh=0.45)
    D(cv, ell(cx, cy, s * 0.34), darken(col, 0.25), depth=-1)
    D(cv, union(ring(cx, cy - s * 0.06, s * 0.22, s * 0.22, mw(0.01, 0.004)), ring(cx, cy + s * 0.1, s * 0.12, s * 0.12, mw(0.01, 0.004)),
                line([(cx - s * 0.32, cy + s * 0.2), (cx + s * 0.32, cy - s * 0.2)], mw(0.012, 0.005))), lighten(col, 0.15), gl=0.8)
    D(cv, ell(cx, cy, s * 0.04), darken(col, 0.4))


def aurora(cv, y0=0.05, y1=0.45, col='#40f090', col2='#a060f0', a=0.55):
    for i, x in enumerate(np.linspace(W0, W1, 9)):
        m = blur(poly([(x - 0.06, y1 - 0.08 * math.sin(i)), (x + 0.10, y1 - 0.05 * math.cos(i)), (x + 0.16, y0), (x, y0 + 0.04)]), 0.04)
        cv.add(col if i % 3 else col2, m * a * (0.6 + 0.4 * ((i * 7) % 5) / 5))


def mosaic(cv, m, cols, n=140, r=(0.012, 0.03)):
    """Fill mask m with a mosaic of round cells in the given colours."""
    rng = cv.rng
    cv.over(cols[0], m)
    for _ in range(n):
        x, y = 0.1 + 0.8 * rng.random(), 0.05 + 0.9 * rng.random()
        rr = r[0] + (r[1] - r[0]) * rng.random()
        c = cols[int(rng.integers(len(cols)))]
        cv.over(c, ell(x, y, rr, rr * (0.8 + 0.4 * rng.random())) * m)
        cv.over(darken(c, 0.35), ring(x, y, rr, rr, mw(0.006, 0.0025)) * m * 0.6)


def mainframe(cv, x, base, s):
    """A 1950s computer cabinet with two tape reels."""
    S(cv, rect(x - s * 0.22, base - s, x + s * 0.22, base), vgrad('#c8ccd0', '#7a8088', base - s, base), bv=0.01, gl=0.4, sh=0.4)
    for y in (base - s * 0.72, base - s * 0.42):
        S(cv, ring(x, y, s * 0.11, s * 0.11, s * 0.05), '#3a3a40', bv=0.008, gl=0.5, sh=0.2)
        D(cv, ell(x, y, s * 0.03), '#c8ccd0')
    D(cv, rect(x - s * 0.18, base - s * 0.22, x + s * 0.18, base - s * 0.08), '#5a5e66')


def acacia(cv, x, base, s, leaf='#6a7a3a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, s, leaf, '#5a3a22', half=0.42, top=0.68, thick=0.11)


# ===================================================================================== Classical
def _pinakes_splash(cv):
    seated(cv, 1.08, 0.94, 0.30, d=-1, coat='#f2eee4', head='hair', headc='#5a4a3a')
    S(cv, rect(0.97, 0.80, 1.02, 0.84), '#f4ead0', bv=0.004, sh=0.2)
    for x in (-0.16, -0.06):
        person(cv, x, 0.96, 0.30, d=1, pose='carry', coat='#c8b48a', legs='#6a5a4a', head='hair', skin=SKINS[3])
        S(cv, ell(x + 0.06, 0.74, 0.05, 0.03), '#a8844a', bv=0.01, gl=0.2, sh=0.3)


@wonder('classical', 'interior', people='none', splash=_pinakes_splash)
def hz_proj_pinakes(cv):
    pigeonholes(cv, W0 + 0.02, W1 - 0.02, 0.06, 0.58, rows=4, dim=0.75)
    cv.add('#2a5aa0', band(-1, 0.6) * 0.18)                                                   # Alexandrian blue cast
    table(cv, 0.06, 0.94, 0.70, h=0.06, base=0.90)
    for i, (x0, x1, y) in enumerate(((0.12, 0.52, 0.64), (0.16, 0.56, 0.555), (0.20, 0.56, 0.47))):
        roll(cv, x0, x1, y, 0.045)
    tb = rect(0.62, 0.36, 0.86, 0.70)                                                          # the writing tablet with columns
    S(cv, tb, '#8a5a32', bv=0.012, gl=0.3, sh=0.45)
    D(cv, rect(0.64, 0.38, 0.84, 0.68), '#efe2bc', ol=0.3)
    cv.over('#3a2a1a', lines([((x, y), (x + 0.06, y)) for x in (0.66, 0.75) for y in np.arange(0.41, 0.66, 0.035)], mw(0.008, 0.003)) * 0.7)
    D(cv, line([(0.745, 0.39), (0.745, 0.67)], mw(0.006, 0.0025)), '#a8281e')


@wonder('classical', 'town', flank='town', tod='day')
def hz_proj_qin_measures(cv):
    bz = '#8a7a3a'
    S(cv, rect(0.08, 0.72, 0.92, 0.86), vgrad('#5a3a2a', '#3a2418', 0.72, 0.86), bv=0.01, gl=0.3, sh=0.4)    # low lacquer table
    S(cv, rect(0.20, 0.48, 0.60, 0.72), vgrad('#b8a050', '#5a6a3a', 0.48, 0.72), bv=0.02, gl=0.6, sh=0.45)  # the bronze measure
    S(cv, poly([(0.20, 0.48), (0.60, 0.48), (0.64, 0.44), (0.24, 0.44)]), '#3a3020', bv=0.006, sh=0)
    cv.over('#3a3a1a', lines([((x, y), (x, y + 0.025)) for x in np.arange(0.24, 0.58, 0.035) for y in (0.52, 0.57, 0.62, 0.67)], mw(0.008, 0.003)) * 0.6)
    S(cv, rect(0.60, 0.555, 0.80, 0.60), '#8a7a3a', bv=0.008, gl=0.6, sh=0.4)                       # the hollow handle
    S(cv, ell(0.80, 0.578, 0.012, 0.024), '#2a2a1a', bv=0.003, sh=0)
    for i in range(4):                                                                               # a stack of coins
        y = 0.70 - i * 0.025
        S(cv, ell(0.78, y, 0.08, 0.025), '#c8a048', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(0.40, 0.70, 0.12), rgrad(0.36, 0.66, 0.14, '#f0d080', '#9a7a28'), bv=0.03, gl=0.7, sh=0.5)   # the round coin, square hole
    D(cv, rect(0.37, 0.67, 0.43, 0.73), '#3a2a18', depth=-1)
    D(cv, ring(0.40, 0.70, 0.10, 0.10, mw(0.008, 0.003)), '#8a6a20')
    if not ICON:
        for x in (-0.14, 1.14):
            wheel(cv, x, 0.84, 0.07, col='#6a4a2a', spokes=10)
            S(cv, rect(x - 0.10, 0.74, x + 0.10, 0.80), '#7a5432', bv=0.008, sh=0.3)
            S(cv, ell(x, 0.72, 0.08, 0.05), '#d8c070', bv=0.02, gl=0.3, sh=0.3)


@wonder('classical', 'country', tod='dawn', people='none')
def hz_proj_edicts_of_ashoka(cv):
    sd, saf = '#e0bc8a', '#d0701c'
    st = dict(light=(-0.80, -0.38, 0.52), key='#ffdcac', sky='#93a2d4', low='#b88458', kk=1.02)
    if ICON:                                                                                    # the pillar and the monk who reads it out
        x = 0.64
        cl = Clay(0, 0, 1, 1)
        shaft3(cl, x, 0.55, 0.90, 0.070, 0.080, sd)
        cl.ink(strokes3(marks3(x, 0.55, 0.90, 0.070, 0.080, 0.665, 0.83, 0.066), 0.012), '#6a4426', 0.65, -0.003)
        lions4(cl, x, 0.075, 0.54, sd, bold=True)
        cl.fire(cv, gloss=0.35, shine=26, **st)
        S(cv, union(rect(x - 0.13, 0.875, x + 0.13, 0.925), ell(x, 0.875, 0.13, 0.026)), sd, bv=0.012, sh=0.3)
        cl = Clay(0, 0, 1, 1)
        cl.folk(0.27, 0.93, 0.50, 1, top=saf, low=saf, robe=0.05, hat='bald', bare=True, sash=saf, arm=((0.17, 0.80), (0.38, 0.72)), skin=SKINS[3], slim=1.2)
        cl.fire(cv, **st)
        return
    r = np.random.default_rng(17)
    # ---- dawn over the village
    KS.free_sky(cv, '#2c4088', '#ffb878', '#ffdcb4', 0.62, 0.55, sun=(0.185, 0.510, 0.036, '#ffc870'), shade='#8a6690')
    cv.add('#ff9a50', np.exp(-(((XN - 0.185) / 0.42) ** 2 + ((YN - 0.54) / 0.15) ** 2)) * 0.40)
    KS.hills(cv, 0.555, '#a98a9c', 0.05, 4)
    KS.hills(cv, 0.590, '#a07f7c', 0.03, 6)
    KS.free_ground(cv, 0.625, '#e0ac72', '#6a4a2a', 0.55, 14, stones=False)
    for (x0, x1, y0, y1, c) in ((-0.30, 0.34, 0.632, 0.650, '#8f9a4e'), (0.40, 1.30, 0.630, 0.646, '#a39a50'), (-0.30, 0.10, 0.655, 0.680, '#7d8c42'), (0.60, 1.30, 0.652, 0.676, '#86903f')):
        cv.over(c, blur(poly([(x0, y0), (x1, y0), (x1 + 0.04, y1), (x0 - 0.04, y1)]), 0.004) * 0.62)          # fields
    cv.add('#ffc890', blur(ell(0.185, 0.60, 0.42, 0.05), 0.05) * 0.40)
    for (x, s) in ((0.335, 0.150), (0.375, 0.115), (0.735, 0.140), (0.775, 0.105), (0.700, 0.110)):
        KS.tree(cv, x, 0.645, s, 'palm', leaf='#7a7a50', trunk='#8a6858')
    far = Clay(-0.25, 0.4, 1.25, 0.8)
    for i, (x, b, w, h) in enumerate(((0.265, 0.655, 0.034, 0.088), (0.335, 0.662, 0.040, 0.100), (0.410, 0.655, 0.030, 0.078), (0.655, 0.655, 0.032, 0.082), (0.735, 0.664, 0.042, 0.106), (0.815, 0.655, 0.034, 0.090))):
        hut3(far, x, b, w, h, door=0.2 * (-1) ** i, seed=20 + i)
    far.fire(cv, haze=('#f2ba90', 0.42), line=0.2, **st)
    for (x, y, n) in ((0.338, 0.555, 6), (0.738, 0.550, 6)):                                       # the first fires of the day
        KS.puff(cv, x, y, 0.020, n, '#e6c6b4', (0.010, -0.032), 0.50)
    cv.over('#ffd2a4', blur(band(0.632, 0.676), 0.012) * (0.25 + 0.55 * noise(np.random.default_rng(5), 5, 3)) * 0.62)          # mist
    # ---- the old fig tree and the huts
    lean3(cv, -0.12, 0.800, 0.10, 0.62, 0.10, 0.30, 0.02)
    t = Clay(-0.27, 0.05, 0.40, 0.90, '#6e5644')
    for (a, b, c_, q) in ((-0.155, -0.115, 0.05, 0.042), (-0.110, -0.095, 0.06, 0.044), (-0.070, -0.075, 0.05, 0.034)):
        t.limb([(a - 0.02, 0.815, 0.0, q * 1.35), (a, 0.70, c_, q), (b, 0.52, c_, q * 0.86), (b - 0.02, 0.36, 0, q * 0.60)], 0.022)
    for (a, b, u, v, q) in ((-0.10, 0.50, 0.12, 0.30, 0.026), (-0.12, 0.44, -0.24, 0.28, 0.026), (-0.09, 0.42, 0.04, 0.18, 0.024), (0.02, 0.38, 0.20, 0.33, 0.014)):
        t.limb([(a, b, 0.04, q), ((a + u) / 2, (b + v) / 2 - 0.02, 0.04, q * 0.8), (u, v, 0.0, q * 0.45)], 0.014)
    t.wave(lambda X_, Y_: 0.0030 * np.sin(X_ * 260 + 5 * KS.samp(KS.tile(1.6, 91), X_ * 0.8, Y_ * 0.35)))
    t.fire(cv, line=0.4, **st)
    cl = [(-0.25 + 0.46 * r.random(), 0.05 + 0.26 * r.random(), 0.050 + 0.040 * r.random(), r.random()) for _ in range(34)]
    cl += [(0.02 + 0.22 * r.random(), 0.17 + 0.17 * r.random(), 0.040 + 0.028 * r.random(), r.random()) for _ in range(14)]
    KS.crown(cv, cl, '#5f7a34', 5, 0.34, 0.62, 0.34)
    cv.add('#ffc070', blur(ell(0.19, 0.36, 0.10, 0.13), 0.05) * 0.20)
    for (x, b, w) in ((1.02, 0.785, 0.10), (1.22, 0.850, 0.13), (0.055, 0.780, 0.075)):
        lean3(cv, x, b, w, 0.30, 0.16, 0.36, 0.014)
    mid = Clay(-0.25, 0.3, 1.25, 1.0)
    hut3(mid, 0.055, 0.775, 0.070, 0.225, door=0.15, seed=3)
    hut3(mid, 1.020, 0.780, 0.092, 0.300, door=-0.30, seed=4)
    hut3(mid, 1.215, 0.845, 0.125, 0.405, door=-0.35, seed=6)
    for (x, b, h) in ((0.925, 0.800, 0.040), (0.955, 0.812, 0.046), (1.105, 0.868, 0.055), (0.155, 0.800, 0.040)):
        pot3(mid, x, b, h)
    mid.fire(cv, haze=('#f2ba90', 0.08), **st)
    # ---- the pillar
    x, foot = 0.520, 0.880
    lean3(cv, x + 0.02, foot + 0.012, 0.055, 0.80, 0.15, 0.40, 0.008)
    for (w, y, h, c) in ((0.150, foot + 0.030, 0.026, '#c8a47c'), (0.104, foot + 0.004, 0.022, '#d2ae84')):
        S(cv, ell(x, y + h, w * 1.01, w * 0.24), c, bv=0.004, sh=0.35, ol=0.4)
        q = Clay(x - 0.2, 0.8, x + 0.2, 1.0, c)
        q.skirt(x, y, y + h + 0.12 * w, w, w, 0, 0.8, None, 1, 0.0, 0, 0, 0.24, top=-0.24)
        q.fire(cv, line=0.3, **st)
        cv.over(hgrad(lighten(c, 0.18), darken(c, 0.12), x - w, x + w), ell(x, y, w, w * 0.24))
        cv.mul(blur(ell(x + 0.55 * w, y + 0.03 * w, w * 0.5, w * 0.11), 0.008) * ell(x, y, w, w * 0.24), 0.40)
    p = Clay(x - 0.12, 0.0, x + 0.12, 0.95)
    shaft3(p, x, 0.405, foot, 0.0470, 0.0560, sd)
    p.ink(strokes3(marks3(x, 0.405, foot, 0.0470, 0.0560, 0.555, 0.752, 0.0190), 0.0019), '#5a381e', 0.72, -0.0012)
    p.stain(lambda X_, Y_: 0.05 * KS.samp(KS.tile(1.5, 92), X_ * 1.2, Y_ * 0.8))
    lions4(p, x, 0.018, 0.400, sd, bold=True)
    p.fire(cv, gloss=0.42, shine=30, rim=('#ffd49a', 0.5, -1.0, -0.1), **st)
    # ---- the monk reads, a pupil copies, the village listens
    q = Clay(-0.25, 0.4, 1.25, 1.0)
    for (a, b, w, l) in ((0.375, 0.945, 0.030, 0.20), (0.262, 0.965, 0.036, 0.12), (0.820, 0.912, 0.026, 0.20), (0.905, 0.925, 0.026, 0.22), (1.00, 0.915, 0.028, 0.20), (1.130, 0.945, 0.060, 0.20), (0.655, 0.962, 0.018, 0.08)):
        lean3(cv, a, b, w, l, 0.18, 0.40, 0.006)
    skins = ('#8a5a3c', '#7a4c30', '#96653f', '#6e4530')
    q.folk(0.905, 0.925, 0.345, -1, top='#efe6d2', low='#efe6d2', robe=0.10, hat='turban', hatc='#c8402a', skin=skins[1], beard='#e8e4dc', arm=((-0.02, 0.60), (0.10, 0.56)), lean=0.10)
    q.limb([(0.872, 0.745, 0.05, 0.0045), (0.862, 0.925, 0.03, 0.0040)], 0, '#6a4628')
    q.folk(0.820, 0.910, 0.320, -1, top='#a8303a', low='#d89a2a', robe=0.05, hat='veil', hatc='#e0a030', skin=skins[0], arm=((0.02, 0.88), (0.04, 1.04)), sleeve=0.4)
    pot3(q, 0.813, 0.592, 0.060, z0=0.03)
    q.folk(0.858, 0.932, 0.190, -1, bare=True, low='#e8dcc0', hat='knot', skin=skins[2], robe=0.30, arm=((0.08, 0.72), (0.02, 0.90)))
    q.folk(0.985, 0.905, 0.335, -1, bare=True, low='#efe6d2', hat='turban', hatc='#e8d8b0', skin=skins[3], robe=0.25, sash='#4a7a8a', arm=((0.05, 0.58), (-0.04, 0.70)))
    zebu(q, 1.180, 0.945, 0.215, -1, col='#d8c8b2')
    hound3(q, 0.655, 0.965, 0.095, -1)
    q.folk(0.262, 0.968, 0.330, 1, top=saf, low=saf, sit=True, bare=True, sash=saf, hat='bald', skin=skins[2], arm=((0.06, 0.20), (0.15, 0.185)), arm2=((0.08, 0.20), (0.17, 0.16)))
    q.limb([(0.292, 0.918, 0.05, 0.0062), (0.350, 0.908, 0.05, 0.0062)], 0, '#e6d09a', flat=0.4)
    q.folk(0.375, 0.945, 0.375, 1, top=saf, low='#c8621a', robe=0.06, hat='bald', bare=True, sash=saf, skin=skins[1], arm=((0.13, 0.86), (0.270, 0.950)), lean=0.05)
    q.fire(cv, rim=('#ffc888', 0.55, -1.0, -0.2), **st)
    # ---- the front row sits with its back to us
    f = Clay(-0.25, 0.6, 1.25, 1.0)
    for (a, b, h, d, top, low, hat, hc, sk) in ((-0.165, 1.030, 0.47, 1, '#e8dcc4', '#e8dcc4', 'turban', '#d8a030', 1), (-0.030, 1.055, 0.45, 1, '#8a2a36', '#c88a2a', 'veil', '#b03a3a', 0), (0.085, 1.050, 0.30, 1, '#e0c890', '#e0c890', 'knot', '#000000', 2),
                                               (0.790, 1.050, 0.31, -1, '#d8b060', '#d8b060', 'hair', '#000000', 2), (0.915, 1.050, 0.46, -1, '#3a6a78', '#d8c8a0', 'veil', '#3f7f86', 0), (1.060, 1.035, 0.48, -1, '#efe6d2', '#efe6d2', 'turban', '#f0e4c8', 3),
                                               (1.205, 1.055, 0.47, -1, '#a8482a', '#e8d4a8', 'bun', '#000000', 1)):
        f.folk(a, b, h, d, top=top, low=low, sit=True, back=True, hat=hat, hatc=hc, skin=skins[sk], bare=hat == 'turban' and d < 0)
    f.fire(cv, rim=('#ffc888', 0.6, -1.0, -0.3), line=0.6, light=(-0.86, -0.36, 0.30), key='#ffd4a0', sky='#7f8ec4', low='#a87850', kk=0.95, ks=0.34)


@wonder('medieval', 'town', flank='town', tod='day')
def hz_proj_assize_of_bread_and_ale(cv):
    S(cv, union(rect(0.485, 0.22, 0.515, 0.86), rect(0.36, 0.84, 0.64, 0.88)), '#4a4e56', bv=0.008, gl=0.5, sh=0.4)
    S(cv, union(rect(0.12, 0.26, 0.88, 0.29), ell(0.5, 0.275, 0.035)), '#5a5e66', bv=0.008, gl=0.6, sh=0.4)   # the iron beam, level
    for x in (0.20, 0.80):
        cv.over('#3a3a40', lines([((x, 0.29), (x - 0.11, 0.58)), ((x, 0.29), (x + 0.11, 0.58))], mw(0.008, 0.003)))
        S(cv, ell(x, 0.59, 0.15, 0.04), vgrad('#8a8e96', '#4a4e56', 0.55, 0.63), bv=0.012, gl=0.6, sh=0.4)
    loaf(cv, 0.20, 0.52, 0.26)
    tankard(cv, 0.80, 0.48, 0.20)


@wonder('medieval', 'interior', people='crowd')
def hz_proj_alfonsine_tables(cv):
    hs = sub(union(ell(0.5, 0.30, 0.17, 0.17), rect(0.36, 0.30, 0.64, 0.56)), union(ell(0.5, 0.30, 0.13, 0.13), rect(0.38, 0.30, 0.62, 0.58)))
    cv.over(vgrad('#141a44', '#3a2a5a', 0.13, 0.56), union(ell(0.5, 0.30, 0.13, 0.13), rect(0.38, 0.30, 0.62, 0.58)) * band(-9, 0.56))   # night window
    for x, y, c in ((0.44, 0.24, '#ffe8b0'), (0.56, 0.32, '#ffb080'), (0.50, 0.44, '#f0f0ff')):
        glowdot(cv, x, y, 0.012, c, 1.0)
    S(cv, hs, '#e8d4b0', bv=0.012, gl=0.3, sh=0.4)
    D(cv, union(*[rot(rect(0.495, 0.11, 0.505, 0.15), a, 0.5, 0.30) for a in range(-80, 81, 20)]), '#b8402a')
    if not ICON:
        for x in (-0.12, 1.12):
            S(cv, sub(union(ell(x, 0.30, 0.12, 0.12), rect(x - 0.10, 0.30, x + 0.10, 0.62)), union(ell(x, 0.30, 0.09, 0.09), rect(x - 0.08, 0.30, x + 0.08, 0.64))), '#e8d4b0', bv=0.012, gl=0.3, sh=0.4)
    table(cv, 0.04, 0.96, 0.66, h=0.05, base=0.92)
    for k in (-1, 1):                                                                         # the open book of tables
        pg = poly([(0.5, 0.54), (0.5 + k * 0.36, 0.52), (0.5 + k * 0.36, 0.68), (0.5, 0.70)])
        S(cv, pg, '#f4ead0', bv=0.008, gl=0.2, sh=0.35)
        cv.over('#7a2a1a', lines([((0.5 + k * t, 0.535 - 0.006 * t / 0.36 * 0), (0.5 + k * t, 0.69)) for t in np.arange(0.06, 0.36, 0.06)], mw(0.006, 0.0025)) * pg * 0.7)
        cv.over('#4a3a2a', lines([((0.5 + k * 0.03, y), (0.5 + k * 0.34, y)) for y in np.arange(0.57, 0.68, 0.022)], mw(0.005, 0.002)) * pg * 0.5)
    astrolabe(cv, 0.66, 0.60, 0.20)


@wonder('medieval', 'interior', people='none')
def hz_proj_yongle_encyclopedia(cv):
    cv.add('#7ab89a', band(-1, 0.76) * 0.15)                                                 # pale jade
    if not ICON:
        for x in (-0.16, -0.02, 1.02, 1.16):
            S(cv, rect(x - 0.025, 0.0, x + 0.025, 0.76), vgrad('#c83a2a', '#7a1a12', 0, 0.76), bv=0.012, gl=0.5, sh=0.3)
        for x in (-0.09, 1.09):
            seated(cv, x, 0.92, 0.26, d=1 if x < 0.5 else -1, coat='#3a5a7a', head='beret', headc='#1a1a1a')
            S(cv, rect(x - 0.08, 0.78, x + 0.08, 0.81), '#6a2a1a', bv=0.006, sh=0.3)
    table(cv, 0.08, 0.92, 0.80, h=0.05, col='#7a2a1a', base=0.92)
    for i in range(7):
        w = 0.40 - 0.01 * (i % 2)
        volume(cv, 0.14 + 0.01 * (i % 3), 0.14 + w, 0.74 - i * 0.075, 0.068, '#e8c030', tie='#c8302a')
    S(cv, rect(0.64, 0.70, 0.86, 0.80), '#2a2a2e', bv=0.012, gl=0.6, sh=0.4)                    # the inkstone
    D(cv, ell(0.72, 0.745, 0.05, 0.025), '#0a0a0c', depth=-1)
    S(cv, line([(0.62, 0.66), (0.88, 0.50)], mw(0.022, 0.009)), '#8a5a2a', bv=0.004, gl=0.5, sh=0.35)   # the brush
    S(cv, poly([(0.60, 0.67), (0.64, 0.65), (0.66, 0.68), (0.58, 0.71)]), '#1a1a1a', bv=0.004, sh=0.2)


# ===================================================================================== Renaissance
@wonder('renaissance', 'hall', people='crowd')
def hz_proj_gregorian_calendar(cv):
    pg = rot(rect(0.14, 0.20, 0.62, 0.86), -4, 0.38, 0.53)
    S(cv, pg, vgrad('#fbf2dc', '#e0cca0', 0.2, 0.86), bv=0.012, gl=0.2, sh=0.5)
    S(cv, rot(rect(0.14, 0.20, 0.62, 0.28), -4, 0.38, 0.53), '#a81e22', bv=0.006, gl=0.3, sh=0)
    cells = []
    for r in range(5):
        for c in range(5):
            x, y = 0.19 + c * 0.082, 0.33 + r * 0.10
            cells.append((x, y))
    for i, (x, y) in enumerate(cells):
        m = rot(rect(x - 0.03, y - 0.035, x + 0.03, y + 0.035), -4, 0.38, 0.53)
        D(cv, m, '#f8f0dc', ol=0.4)
        if 7 <= i < 17:                                                                       # the ten days that were left out
            cv.over('#c8241e', rot(lines([((x - 0.025, y - 0.03), (x + 0.025, y + 0.03)), ((x + 0.025, y - 0.03), (x - 0.025, y + 0.03))], mw(0.012, 0.005)), -4, 0.38, 0.53))
    armillary(cv, 0.76, 0.58, 0.40)
    cv.glow(ell(0.80, 0.22, 0.06), '#ffd060', 0.08, 0.9)
    S(cv, star(0.80, 0.22, 0.08, 12, 0.6, rot=0), GOLD, bv=0.012, gl=0.8, sh=0.3)
    S(cv, ell(0.80, 0.22, 0.05), '#ffe08a', bv=0.015, gl=0.8, sh=0)


@wonder('renaissance', 'interior', people='crowd')
def hz_proj_bills_of_mortality(cv):
    sh_ = rect(0.20, 0.10, 0.80, 0.90)
    S(cv, sh_, vgrad('#fbf8ee', '#e4dccb', 0.1, 0.9), bv=0.008, gl=0.2, sh=0.5)
    D(cv, sub(rect(0.22, 0.12, 0.78, 0.88), rect(0.25, 0.15, 0.75, 0.85)), '#141414')       # the mourning border
    # skull and hourglass at its head
    S(cv, union(ell(0.40, 0.25, 0.05, 0.045), rect(0.37, 0.26, 0.43, 0.30)), '#ece6d4', bv=0.01, gl=0.3, sh=0.3)
    D(cv, ells([(0.385, 0.25, 0.012, 0.012), (0.415, 0.25, 0.012, 0.012)]), '#2a2a2a')
    hourglass(cv, 0.60, 0.25, 0.14, frame='#3a2a1a')
    cv.over('#2a2a2a', lines([((0.30, 0.355), (0.70, 0.355))], mw(0.01, 0.004)))
    for c, x0 in enumerate((0.30, 0.52)):                                                      # columns of tally marks
        for r in range(9):
            y = 0.40 + r * 0.048
            n = 2 + (r * 3 + c * 5) % 5
            cv.over('#1a1a1a', lines([((x0 + 0.018 * k, y), (x0 + 0.018 * k, y + 0.03)) for k in range(min(n, 4))] + ([((x0 - 0.004, y + 0.028), (x0 + 0.06, y + 0.002))] if n >= 5 else []), mw(0.007, 0.003)) * 0.85)
    D(cv, rect(0.47, 0.40, 0.485, 0.82), '#a8281e')


@wonder('renaissance', 'interior', people='crowd')
def hz_proj_siku_quanshu(cv):
    if not ICON:
        for x in (-0.14, 1.14):                                                              # tall cabinets of cases
            S(cv, rect(x - 0.10, 0.06, x + 0.10, 0.80), '#4a2a18', bv=0.01, gl=0.3, sh=0.4)
            for r in range(6):
                for c in range(2):
                    D(cv, rect(x - 0.09 + c * 0.09, 0.08 + r * 0.12, x - 0.01 + c * 0.09, 0.18 + r * 0.12), ('#3a8a5a', '#b83a2a', '#3a5aa8', '#8a8a8a')[(r + c) % 4])
    S(cv, rect(0.12, 0.30, 0.88, 0.84), vgrad('#a8704a', '#5a3820', 0.3, 0.84), bv=0.02, gl=0.4, sh=0.5)   # the sandalwood case
    D(cv, rect(0.15, 0.34, 0.85, 0.80), '#2a1810', depth=-1)
    for i, c in enumerate(('#3a8a5a', '#b83a2a', '#3a5aa8', '#8a8e92')):                     # four volumes, four colours
        x0 = 0.17 + i * 0.17
        S(cv, rect(x0, 0.37, x0 + 0.15, 0.79), vgrad(lighten(c, 0.2), darken(c, 0.2), 0.37, 0.79), bv=0.012, gl=0.5, sh=0.35)
        D(cv, rect(x0 + 0.04, 0.42, x0 + 0.11, 0.56), '#f4ecd8')
        cv.over(darken(c, 0.4), lines([((x0 + 0.01, y), (x0 + 0.03, y)) for y in np.arange(0.40, 0.78, 0.06)], mw(0.008, 0.003)))
    S(cv, rect(0.12, 0.24, 0.88, 0.30), '#b8805a', bv=0.012, gl=0.4, sh=0.35)                    # the lid, slid back


# ===================================================================================== Industrial
def _balmis_splash(cv):
    ship(cv, -0.10, 0.70, 0.22, kind='schooner', d=1, hull='#3a2a20')
    for x in (1.08, 1.18):
        S(cv, poly([(x - 0.06, 0.70), (x, 0.66), (x + 0.06, 0.70)]), '#6a8a5a', bv=0.006, gl=0.2, sh=0.2, ol=0.3)   # a far coast


@wonder('industrial', 'sea', tod='day', splash=_balmis_splash)
def hz_proj_balmis_expedition(cv):
    ship(cv, 0.48, 0.74, 0.80, kind='sail', d=1, hull='#2a2a34', trim='#d8d0b0', sail='#f6f2e6')
    for i, x in enumerate((0.30, 0.38, 0.46, 0.54)):                                          # the children who carried the vaccine
        sil(cv, x, 0.665, 0.09 if i % 2 else 0.10, ('#e8e0cc', '#c8d8e8', '#e8e0cc', '#d8c8a8')[i])
    sil(cv, 0.64, 0.665, 0.15, '#2a2a3a')


def _cdc_splash(cv):
    for x, d_ in ((-0.12, 1), (1.12, -1)):
        S(cv, union(rect(x - 0.12, 0.62, x + 0.12, 0.88), ell(x, 0.62, 0.12, 0.12) * band(-9, 0.62)), vgrad('#e8e4dc', '#8a8680', 0.5, 0.88), bv=0.02, gl=0.4, sh=0.4)
        D(cv, rect(x - 0.025, 0.50, x + 0.025, 0.70), '#0a0e1a', depth=-1)
        S(cv, rot(rect(x - 0.012, 0.36, x + 0.012, 0.60), -d_ * 25, x, 0.60), '#3a3a40', bv=0.006, gl=0.5, sh=0.3)


@wonder('industrial', 'night', people='none', splash=_cdc_splash)
def hz_proj_carte_du_ciel(cv):
    cv.add('#c8d0ff', blur(poly([(W0, 0.30), (W1, 0.10), (W1, 0.22), (W0, 0.44)]), 0.08) * 0.18)     # the Milky Way
    pl = rot(rect(0.20, 0.18, 0.80, 0.78), 6, 0.5, 0.48)
    S(cv, rot(rect(0.17, 0.15, 0.83, 0.81), 6, 0.5, 0.48), vgrad('#e8c060', '#8a6a1a', 0.15, 0.81), bv=0.02, gl=0.8, sh=0.5)   # brass frame
    cv.over(vgrad('#1a1e2a', '#05070c', 0.18, 0.78), pl)
    cv.add('#ffffff', pl * 0.06)
    cv.over('#8a96a8', rot(lines([((x, 0.18), (x, 0.78)) for x in np.arange(0.26, 0.80, 0.06)] + [((0.20, y), (0.80, y)) for y in np.arange(0.24, 0.78, 0.06)], mw(0.005, 0.002)), 6, 0.5, 0.48) * pl * 0.5)
    rng = cv.rng
    for _ in range(50):
        x, y = 0.22 + 0.56 * rng.random(), 0.20 + 0.56 * rng.random()
        r = 0.004 + 0.012 * rng.random() ** 3
        cv.over('#ffffff', rot(ell(x, y, max(r, mw(0.006, 0.003))), 6, 0.5, 0.48) * pl)
    cv.add('#ffffff', rot(poly([(0.22, 0.20), (0.40, 0.20), (0.22, 0.44)]), 6, 0.5, 0.48) * pl * 0.10)


@wonder('industrial', 'snow', tod='night', people='none')
def hz_proj_polar_year(cv):
    aurora(cv)
    if not ICON:
        ship(cv, -0.10, 0.80, 0.32, kind='schooner', d=1, hull='#3a2a20')
        S(cv, rect(-0.30, 0.79, 0.10, 0.84), '#e8f0f8', bv=0.006, sh=0.2)
        house(cv, 1.12, 0.86, 0.16, 0.10, wall='#6a4a2a', roof='gable', roofc='#e8f0f8', windows='none', courses='timber', lit=True)
    house(cv, 0.36, 0.86, 0.42, 0.18, wall='#7a5232', roof='gable', roofc='#eef4f8', rh=0.10, windows='rows', courses='timber', lit=True)
    S(cv, ell(0.36, 0.87, 0.30, 0.04), '#f4f8fc', bv=0.01, sh=0.2)                             # drifted snow
    thin(cv, line([(0.74, 0.88), (0.74, 0.20)], mw(0.022, 0.009)), '#6a4a2a', sh=0.4)          # the weather mast
    thin(cv, lines([((0.74, 0.30), (0.62, 0.88)), ((0.74, 0.30), (0.86, 0.88))], mw(0.008, 0.003)), '#5a5a5a', sh=0.1)
    cx, cy = 0.74, 0.20
    for a in (0, 120, 240):                                                                     # anemometer cups
        x, y = cx + 0.07 * math.cos(math.radians(a)), cy + 0.03 * math.sin(math.radians(a))
        thin(cv, line([(cx, cy), (x, y)], mw(0.01, 0.004)), '#8a8e96', sh=0.1)
        S(cv, ell(x, y, 0.025, 0.02), '#c8ccd2', bv=0.008, gl=0.7, sh=0.3)
    S(cv, poly([(0.74, 0.12), (0.84, 0.14), (0.74, 0.16)]), '#c8ccd2', bv=0.004, gl=0.6, sh=0.2)   # wind vane
    glowdot(cv, 0.50, 0.80, 0.012, '#ffd890', 0.9)


@wonder('industrial', 'interior', people='crowd')
def hz_proj_bathymetric_chart(cv):
    table(cv, 0.02, 0.98, 0.74, h=0.05, base=0.92)
    ch = rot(rect(0.10, 0.16, 0.90, 0.78), -3, 0.5, 0.47)
    S(cv, ch, '#f4ecd8', bv=0.008, gl=0.2, sh=0.5)
    cv.over('#d8c49a', rot(poly([(0.10, 0.16), (0.30, 0.16), (0.24, 0.40), (0.10, 0.50)]), -3, 0.5, 0.47) * 0.9)   # a coast
    for i, (r, c) in enumerate(((0.36, '#cfe6f4'), (0.29, '#9ac8e8'), (0.22, '#5a9ad0'), (0.15, '#2a6ab0'), (0.08, '#1a3a80'))):
        m = rot(blur(union(ell(0.58, 0.50, r * 1.05, r * 0.72), ell(0.70, 0.42, r * 0.7, r * 0.6)), 0.01), -3, 0.5, 0.47) * ch
        cv.over(c, m)
    S(cv, line(bez((0.18, 0.86), (0.30, 0.60), (0.40, 0.42), 14), mw(0.012, 0.005)), '#d8c8a0', bv=0.003, gl=0.3, sh=0.3)   # the line
    S(cv, union(poly([(0.37, 0.40), (0.43, 0.40), (0.46, 0.58), (0.34, 0.58)]), ell(0.40, 0.58, 0.06, 0.02)), vgrad('#a8acb4', '#4a4e56', 0.4, 0.6), bv=0.015, gl=0.7, sh=0.45)   # the sounding lead
    D(cv, ell(0.40, 0.585, 0.04, 0.012), '#2a2a2e', depth=-1)


@wonder('industrial', 'hall', people='crowd')
def hz_proj_labour_conference(cv):
    # art fix pass (the stacked hands read as tubes): the conference table seen from above - three delegations in three
    # colours (workers blue, employers black, governments grey) seated round it, papers before them, the scales between
    cx, cy, R = 0.5, 0.62, 0.30
    for g, col in enumerate(('#2a4a8a', '#1e1e24', '#7a7e86')):
        for j in range(3):
            a = math.radians(90 + 120 * g + (j - 1) * 30)
            x, y = cx + (R + 0.07) * math.cos(a), cy + (R * 0.62 + 0.06) * math.sin(a)
            S(cv, ell(x, y, 0.045, 0.036), col, bv=0.01, gl=0.4, sh=0.4)                    # the delegate seen from above
            S(cv, ell(x, y - 0.004, 0.02), SKINS[(g * 2 + j) % 5], bv=0.006, gl=0.3, sh=0.1)
    S(cv, ell(cx, cy, R, R * 0.62), vgrad('#a86a3a', '#5a3418', cy - R, cy + R), bv=0.02, gl=0.5, sh=0.45)   # the round table
    S(cv, ell(cx, cy, R * 0.55, R * 0.34), vgrad('#3a6a3a', '#1e4a24', cy - R, cy + R), bv=0.006, gl=0.2, sh=0)  # its baize
    for g in range(3):
        for j in range(3):
            a = math.radians(90 + 120 * g + (j - 1) * 30)
            x, y = cx + (R - 0.05) * math.cos(a), cy + (R * 0.62 - 0.035) * math.sin(a)
            S(cv, rot(rect(x - 0.022, y - 0.015, x + 0.022, y + 0.015), math.degrees(a) + 90, x, y), '#f8f4e8', bv=0.003, gl=0.3, sh=0.2)
    scales(cv, cx, cy - 0.01, 0.16, col=GOLD)
    for i, (k, sl, cf, sk) in enumerate(()):
        y = 0.56 - i * 0.10
        x0, x1 = 0.5 + k * 0.50, 0.5 + k * 0.10
        S(cv, taper([(x0, y + 0.05), (x1, y)], 0.12, 0.10), sl, bv=0.02, gl=0.3, sh=0.45)
        if cf:
            S(cv, taper([(x1 + k * 0.06, y + 0.006), (x1, y)], 0.11, 0.105), cf, bv=0.008, gl=0.3, sh=0.1)
        hm = union(rrect(min(x1, 0.5 - k * 0.14) - 0.0, y - 0.045, max(x1, 0.5 - k * 0.14), y + 0.045, 0.04), ell(0.5 - k * 0.04, y - 0.045, 0.05, 0.02))
        S(cv, hm, sk, bv=0.02, gl=0.3, sh=0.5)
        cv.over(darken(sk, 0.3), lines([((0.5 - k * 0.14 + k * 0.05, y - 0.025 + j * 0.025), (0.5 - k * 0.14 + k * 0.01, y - 0.025 + j * 0.025)) for j in range(3)], mw(0.006, 0.0025)) * 0.6)


# ===================================================================================== Atomic
@wonder('atomic', 'harbour', flank='cranes', tod='day')
def hz_proj_marshall_plan(cv):
    if not ICON:
        ship(cv, 1.10, 0.78, 0.40, kind='steamer', d=-1, hull='#3a3e46', trim='#a83a2a', funnel='#d8a030')
        for x in (-0.18, -0.06):
            parcel(cv, x, 0.82, 0.12, col='#c8a070', label=False)
    bx = rect(0.20, 0.50, 0.80, 0.88)                                                          # the crate
    S(cv, bx, vgrad('#e0c894', '#a88a58', 0.5, 0.88), bv=0.015, gl=0.3, sh=0.5)
    cv.over('#8a6a40', lines([((0.20, y), (0.80, y)) for y in (0.60, 0.70, 0.80)], mw(0.008, 0.003)) * 0.7)
    D(cv, union(rect(0.20, 0.50, 0.25, 0.88), rect(0.75, 0.50, 0.80, 0.88)), '#b89a68')
    cv.over('#f8f8f4', sub(star(0.5, 0.70, 0.13, 5, 0.42), star(0.5, 0.70, 0.08, 5, 0.42)) * 0.95)   # a plain stencilled star
    sheaf(cv, 0.36, 0.34, 0.40)
    gear(cv, 0.62, 0.38, 0.26, col='#9aa4b0')
    for (x, y, r) in ((0.50, 0.48, 0.05), (0.58, 0.49, 0.04), (0.44, 0.49, 0.035)):          # coal
        S(cv, regpoly(x, y, r, 6, 0.3), '#1e1e22', bv=0.012, gl=0.8, sh=0.3)


def _gtown_splash(cv):
    for x in (-0.18, -0.06, 1.06, 1.18):
        mainframe(cv, x, 0.86, 0.5)


@wonder('atomic', 'lab', people='crowd', splash=_gtown_splash)
def hz_proj_georgetown_demonstration(cv):
    cd = rot(poly([(0.14, 0.50), (0.84, 0.50), (0.88, 0.54), (0.88, 0.84), (0.14, 0.84)]), 4, 0.5, 0.67)
    S(cv, cd, '#e8d8a8', bv=0.01, gl=0.2, sh=0.5)
    holes = [(0.18 + c * 0.034, 0.56 + r * 0.05) for c in range(20) for r in range(6) if (c * 7 + r * 3) % 5 == 0]
    D(cv, rot(union(*[rect(x - 0.007, y - 0.015, x + 0.007, y + 0.015) for x, y in holes]), 4, 0.5, 0.67), '#2a2a2a', depth=-1)
    m1 = bubble(cv, 0.28, 0.26, 0.18, 0.13, tail=(1, 1), col='#f4f4f0')
    m2 = bubble(cv, 0.72, 0.26, 0.18, 0.13, tail=(-1, 1), col='#cfe2f8')
    for i in range(2):
        y = 0.22 + i * 0.07
        cv.over('#1a1a1a', lines([((x, y - 0.02), (x + 0.01 * ((j % 2) * 2 - 1), y + 0.02)) for j, x in enumerate(np.arange(0.16, 0.40, 0.03))] + [((0.16, y - 0.02), (0.38, y - 0.02))], mw(0.01, 0.004)) * 0.85)
        cv.over('#2a4a8a', line([(x, y + 0.015 * math.sin(x * 70)) for x in np.linspace(0.60, 0.84, 16)], mw(0.012, 0.005)) * 0.85)
    S(cv, line([(0.46, 0.26), (0.54, 0.26)], mw(0.02, 0.008)), '#3a8ae0', bv=0.004, gl=0.5, sh=0.3)
    S(cv, poly([(0.54, 0.235), (0.58, 0.26), (0.54, 0.285)]), '#3a8ae0', bv=0.004, gl=0.5, sh=0.3)


@wonder('atomic', 'interior', people='none')
def hz_proj_sixth_buddhist_council(cv):
    cv.add('#ffb040', blur(ell(0.5, 0.40, 0.4, 0.3), 0.08) * 0.25)
    S(cv, union(ell(0.5, 0.42, 0.16, 0.13) * band(-9, 0.45), rect(0.34, 0.44, 0.66, 0.50), poly([(0.46, 0.30), (0.5, 0.06), (0.54, 0.30)])),
      vgrad('#ffe08a', '#b8801a', 0.06, 0.5), bv=0.02, gl=0.8, sh=0.4)                          # the golden stupa spire
    D(cv, union(*[rect(0.47 - (0.3 - y) * 0.06, y, 0.53 + (0.3 - y) * 0.06, y + 0.012) for y in (0.16, 0.20, 0.24)]), '#c8901e')
    S(cv, union(rect(0.30, 0.50, 0.70, 0.535), rect(0.25, 0.535, 0.75, 0.68)), vgrad('#e8c060', '#8a5a18', 0.50, 0.68), bv=0.008, gl=0.6, sh=0.35)       # its stepped base
    S(cv, rect(0.10, 0.66, 0.90, 0.74), vgrad('#c8302a', '#7a1410', 0.66, 0.74), bv=0.012, gl=0.6, sh=0.45)   # red lacquer stand
    S(cv, union(rect(0.14, 0.74, 0.20, 0.88), rect(0.80, 0.74, 0.86, 0.88)), '#6a1410', bv=0.008, gl=0.5, sh=0.3)
    for i in range(5):                                                                          # the palm-leaf bundle
        S(cv, rrect(0.14, 0.62 - i * 0.022, 0.56, 0.645 - i * 0.022, 0.01), '#e8d098' if i % 4 else '#7a4a22', bv=0.004, gl=0.3, sh=0.25)
    D(cv, union(rect(0.24, 0.53, 0.25, 0.66), rect(0.45, 0.53, 0.46, 0.66)), '#a8281e')
    S(cv, rect(0.60, 0.52, 0.86, 0.66), vgrad('#8a2a3a', '#5a1420', 0.52, 0.66), bv=0.012, gl=0.4, sh=0.4)      # the printed book
    D(cv, rect(0.61, 0.53, 0.85, 0.55), '#f4ecd8')
    D(cv, rect(0.66, 0.57, 0.80, 0.62), '#d8a830')
    if not ICON:
        cols = ('#d8821c', '#8a2a24', '#c86a1a', '#e09a2c', '#7a241e')
        for row, (y, s, dx) in enumerate(((0.835, 0.115, 0.105), (0.945, 0.150, 0.135))):          # two rows of monks, seen from behind
            for j in range(-6, 7):
                x = 0.5 + dx * (j + 0.5 * row)
                if XMIN - 0.05 < x < XMAX + 0.05 and (row or not 0.08 < x < 0.92):
                    KP.bust(cv, x, y, s, s * 0.47, x, y - s * 0.44, s * 0.20, cols[(j * 2 + row) % 5], ('#a8703f', '#c08a58', '#8a5a34')[(j + row) % 3], '#1c1512', kind='bald', d=1 if j % 2 else -1)
                    sash = KP.tube([(x - s * 0.40, y + s * 0.02), (x - s * 0.05, y + s * 0.42), (x + s * 0.30, y + s * 1.2)], [s * 0.07, s * 0.09, s * 0.12])
                    cv.over(darken(cols[(j * 2 + row) % 5], 0.35), sash * 0.45)                                # the fold of the robe over the shoulder


# ===================================================================================== Information
@wonder('information', 'country', flank='trees', tod='day', ground='#c8a858')
def hz_proj_rinderpest_eradication(cv):
    laurel(cv, 0.5, 0.48, 0.80, col='#4a9a3a')
    hc = '#8a5a34'
    for k in (-1, 1):                                                                        # long lyre horns
        S(cv, line(bez((0.5 + k * 0.07, 0.30), (0.5 + k * 0.30, 0.26), (0.5 + k * 0.26, 0.10), 14), mw(0.03, 0.012)), '#f0e6cc', bv=0.008, gl=0.6, sh=0.35)
        S(cv, rot(ell(0.5 + k * 0.13, 0.36, 0.06, 0.025), k * 25, 0.5 + k * 0.13, 0.36), hc, bv=0.01, gl=0.3, sh=0.3)   # ears
    S(cv, union(ell(0.5, 0.36, 0.09, 0.08), poly([(0.41, 0.36), (0.59, 0.36), (0.56, 0.54), (0.44, 0.54)])), vgrad(lighten(hc, 0.15), darken(hc, 0.2), 0.28, 0.56), bv=0.025, gl=0.4, sh=0.4)
    S(cv, ell(0.5, 0.55, 0.065, 0.045), '#d8b8a0', bv=0.015, gl=0.4, sh=0.2)
    D(cv, ells([(0.47, 0.37, 0.012, 0.012), (0.53, 0.37, 0.012, 0.012)]), '#1a1410')
    D(cv, union(rect(0.48, 0.30, 0.52, 0.34)), '#f4f0e6')
    S(cv, union(rect(0.46, 0.64, 0.54, 0.80), ell(0.5, 0.80, 0.04, 0.012)), vgrad('#f4fafc', '#b8c8d0', 0.64, 0.8), bv=0.012, gl=0.9, sh=0.4)   # the vial
    D(cv, rect(0.47, 0.70, 0.53, 0.78), '#e8a8b0')
    S(cv, rect(0.455, 0.61, 0.545, 0.65), '#3a7ab0', bv=0.006, gl=0.6, sh=0.2)


@wonder('information', 'country', tod='dawn', people='none')
def hz_proj_ottawa_treaty(cv):
    # A field that is free of mines again: the marking poles are pulled out, children run where nobody could walk, and two hands bring the first seedling.
    st = dict(light=(-0.72, -0.42, 0.55), key='#ffe9c4', sky='#a9b2e0', low='#b0a060', kk=1.05)
    r = np.random.default_rng(31)
    blue, sk = '#3a62b0', '#b98058'

    def pole(cl, x0, y0, x1, y1, w, n=5, z=0.0):
        """a red and white marking pole"""
        for i in range(n):
            a, b = i / n, (i + 1.0) / n + 0.004
            bar3(cl, x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b, w, w, '#f4f0e6' if i % 2 else '#d6302a', z)

    def hands(cx, cy, s, h, pairs, wide=0.44):
        cv.mul(blur(ell(cx + 0.05, cy + 0.14 * s, 0.34 * s, 0.10 * s), 0.03), 0.30)
        c = Clay(cx - 0.4 * s, cy - 0.3 * s, cx + 0.4 * s, cy + 0.4 * s)
        soil3(c, cx, cy - 0.02 * s, 0.185 * s, 0.128 * s, '#54361f')
        c.fire(cv, **st)
        cv.mul(blur(ell(cx + 0.03 * s, cy - 0.105 * s, 0.075 * s, 0.022 * s), 0.008), 0.45)
        c = Clay(cx - 0.62, cy - h - 0.25, cx + 0.62, cy + 0.1)
        sprig3(c, cx, cy - 0.085 * s, h, '#74b83c', pairs=pairs, wide=wide)
        cv.glow(c.mask(), '#ffe890', 0.030, 0.35)
        c.fire(cv, gloss=0.16, rim=('#fff2a0', 0.75, -1.0, -0.3), cast=0.55, **st)
        c = Clay(cx - 0.1 * s, cy - 0.16 * s, cx + 0.1 * s, cy + 0.02 * s)                             # earth pressed round the foot of the stem
        for i in range(26):
            a = r.random() * 2 - 1
            c.ell(cx + 0.050 * s * a, cy - (0.088 - 0.022 * (1 - a * a) + 0.010 * r.random()) * s, 0.004 * s * (1 - a * a), (0.008 + 0.007 * r.random()) * s, (0.006 + 0.005 * r.random()) * s, ang=90 * r.random(), k=0.002 * s, col=mix('#54361f', ('#7a5234', '#38220f')[i % 2], 0.4))
        c.fire(cv, line=0.3, **st)
        for g in (-1, 1):
            c = Clay(-0.27, cy - 0.3 * s, 1.27, 1.03)
            clasp3(c, cx, cy, s, g, sk, 0.0, blue)
            c.fire(cv, gloss=0.10, rim=('#ffd9a0', 0.30, -1.0, -0.2), **st)
    if ICON:
        KS.free_sky(cv, '#5f69b2', '#ffd2a4', '#ffdccc', 0.66, 0.65, sun=(0.10, 0.60, 0.04, '#fff2c8'), shade='#a583a8')
        KS.hills(cv, 0.665, '#8d86a8', 0.030, 4)
        KS.free_ground(cv, 0.690, '#a5b45c', '#3f6a2c', 0.45, 10, stones=False)
        c = Clay(0, 0, 1, 1)
        pole(c, 0.905, 0.830, 0.850, 0.430, 0.0190, 5)
        c.fire(cv, line=0.6, **st)
        hands(0.5, 0.700, 0.98, 0.42, ((0.50, 0.46, 20), (0.96, 0.44, 46)), 0.58)
        return
    # ---- dawn over the meadow
    hy = 0.470
    KS.free_sky(cv, '#4f5fae', '#ffd8a2', '#ffd9c6', hy, 0.85, sun=(-0.055, 0.400, 0.034, '#fff4d0'), shade='#9c7ea8')
    d = np.hypot((XN + 0.055), (YN - 0.400) * 1.1)
    cv.over('#ffcf96', np.exp(-((YN - 0.43) / 0.13) ** 2) * (YN < hy + 0.02) * 0.45)
    cv.add('#ffb866', np.exp(-(d / 0.30) ** 2) * 0.50)
    cv.add('#fff0c0', np.exp(-(d / 0.075) ** 2) * 0.75)
    KS.hills(cv, 0.442, '#a79bc0', 0.050, 7)
    KS.hills(cv, 0.462, '#8f93a0', 0.032, 3)
    cv.over('#ffe2b4', blur(band(0.435, 0.480), 0.014) * 0.55)
    KS.free_ground(cv, hy, '#b9bd6c', '#3b6428', 0.50, 13, stones=False)
    n1 = noise(np.random.default_rng(9), 5, 4)
    gnd = np.clip((YN - hy) * PT.U, 0, 1)
    cv.over('#ffdf9a', gnd * np.exp(-((XN + 0.10) / 0.42) ** 2) * np.clip(1.7 * n1 - 0.45, 0, 1) * 0.42)          # low light on the grass
    cv.mul(gnd * np.clip(1.6 * n1 - 0.70, 0, 1) * KS.step(0.55, 0.80, YN), 0.28)
    cv.over('#d8b27a', blur(poly([(0.660, 0.480), (0.668, 0.480), (0.800, 0.560), (1.020, 0.660), (1.300, 0.740), (1.300, 0.800), (0.940, 0.670), (0.740, 0.560)]), 0.004) * 0.75)      # the path that is used again
    # ---- a village, trees, a farmer who ploughs the first furrows
    for (x, s) in ((0.300, 0.050), (0.335, 0.062), (0.700, 0.052), (0.735, 0.066), (1.060, 0.060), (1.150, 0.078), (1.195, 0.064), (0.130, 0.050), (0.560, 0.044)):
        KS.tree(cv, x, 0.482 + 0.10 * s, s, 'round', leaf='#6f8a58', trunk='#6a5a4c')
    c = Clay(0.70, 0.36, 1.27, 0.56)
    for (x, b, w, h, col, rf) in ((0.800, 0.492, 0.050, 0.030, '#efe0c4', '#b4603e'), (0.862, 0.489, 0.042, 0.026, '#e6cfa8', '#a8583a'), (0.935, 0.496, 0.066, 0.034, '#f4ead6', '#c06a44'), (1.010, 0.490, 0.044, 0.026, '#e8d8b8', '#a8583a')):
        c.ell(x, b - 0.5 * h, 0.0, 0.5 * w, 0.5 * h, 0.4 * w, col=col, p=9)
        c.field(x - 0.6 * w, b - 1.75 * h, x + 0.6 * w, b - 0.90 * h, lambda X_, Y_, x=x, b=b, w=w, h=h: np.where(np.abs(X_ - x) < 0.58 * w - 0.55 * np.clip(b - 0.92 * h - Y_, 0, 9), 0.3 * w + 0.5 * (Y_ - b + 1.75 * h), -9.0), 0, rf)
        for g in (-0.28, 0.24):
            c.tint(x + g * w, b - 0.50 * h, 0.0036, 0.0050, '#5a4438', 0.9)
        c.tint(x, b - 0.22 * h, 0.0034, 0.0075, '#6a4a34', 0.9)
    c.fire(cv, haze=('#ffdcb0', 0.28), line=0.25, **st)
    for i in range(9):
        cv.over('#6a4a30', blur(poly([(0.795 + 0.030 * i, 0.524), (0.803 + 0.030 * i, 0.524), (0.830 + 0.036 * i, 0.566), (0.812 + 0.036 * i, 0.566)]), 0.0015) * 0.60)
    c = Clay(0.70, 0.44, 1.27, 0.62)
    for x in (0.905, 0.925):
        zebu(c, x, 0.548, 0.036, 1)
    bar3(c, 0.900, 0.533, 0.858, 0.542, 0.0022, 0.0022, '#6a4a30')
    c.folk(0.848, 0.549, 0.050, 1, top='#e8e0d0', low='#5a5a70', hat='straw', hatc='#e6cf98', lean=0.2, stride=0.3, arm=((0.14, 0.66), (0.24, 0.52)))
    c.fire(cv, haze=('#ffdcb0', 0.20), line=0.35, **st)
    def blades(n, y0, y1, seed, cols, l0):
        q = np.random.default_rng(seed)
        L_ = [[] for _ in cols]
        for i in range(n):
            y = y0 + (y1 - y0) * q.random() ** 0.8
            x, l = -0.26 + 1.52 * q.random(), l0 * (0.4 + 1.4 * (y - hy)) * (0.6 + 0.8 * q.random())
            a = (q.random() - 0.42) * 0.9
            L_[i % len(cols)].append(((x, y), (x + 0.45 * a * l, y - 0.6 * l)))
            L_[i % len(cols)].append(((x + 0.45 * a * l, y - 0.6 * l), (x + a * l, y - l)))
        for (c_, S_) in zip(cols, L_):
            cv.over(c_, np.clip(strokes3(S_, 0.0030) * 1.4, 0, 1) * 0.80)
    blades(1500, 0.545, 0.84, 41, ('#4f7a30', '#86a044', '#b4b45e'), 0.036)
    # ---- the last markers: a string of poles far away, a team that pulls them out
    def shade(x, b, w, l, a=0.42):
        lean3(cv, x, b, w, l, 0.10, a, 0.004)
    far = Clay(-0.27, 0.40, 1.27, 0.72)
    P_ = ((0.215, 0.508, 0.040), (0.165, 0.516, 0.046), (0.105, 0.526, 0.052), (0.035, 0.538, 0.060))
    for (x, b, h) in P_:
        shade(x, b, 0.002, 1.8 * h, 0.35)
        pole(far, x, b, x + 0.002, b - h, 0.0019 + 0.012 * (b - 0.5), 5)
    rope3(far, [(x + 0.001, b - 0.90 * h) for (x, b, h) in P_], 0.0011, '#e84a3a', 0.03, 0.002, 8)
    far.fire(cv, haze=('#ffdcb0', 0.16), line=0.35, **st)
    vis = lambda c, x, b, h, d: (c.ell(x + d * 0.050 * h, b - 0.985 * h, 0.09 * h, 0.030 * h, 0.052 * h, 0.03 * h, d * 62, col='#cfe6f2'), c.ell(x - 0.004 * h * d, b - 0.945 * h, 0.03 * h, 0.066 * h, 0.040 * h, 0.066 * h, col='#e8ecf0'))
    # two who carry a bundle of poles away
    for x in (-0.150, -0.020):
        shade(x, 0.640, 0.012, 0.16)
    c = Clay(-0.27, 0.42, 0.40, 0.75)
    for (x, dd) in ((-0.155, 0.0), (-0.025, 0.12)):
        c.folk(x, 0.640, 0.155, -1, top='#3a6ab4', low='#5c6674', hat='cap', hatc='#e8ecf0', skin=('#8a5a3c', '#d8a47c')[int(dd > 0)], stride=0.34, arm=((0.00, 0.70), (0.07, 0.84)))
    for (a, b, z) in ((0.000, 0.0, 0.020), (0.006, -0.008, 0.024), (-0.004, -0.015, 0.018), (0.010, -0.019, 0.022)):
        pole(c, -0.245 + a, 0.524 + b, 0.075 + a, 0.520 + b, 0.0046, 8, z)
    c.fire(cv, haze=('#ffdcb0', 0.06), **st)
    # one who draws a pole out of the ground
    x, b, h = 0.075, 0.765, 0.235
    shade(x, b, 0.020, 0.20)
    cv.over('#5a3c22', blur(ell(0.170, 0.772, 0.022, 0.007), 0.002))
    c = Clay(-0.10, 0.45, 0.40, 0.85)
    for (a, q) in ((-0.016, 0.009), (0.004, 0.011), (0.020, 0.008)):
        c.ell(0.170 + a, 0.773, 0.0, q, 0.62 * q, col='#6a4628')
    c.folk(x, b, h, 1, top='#3a6ab4', low='#5c6674', hat='cap', hatc='#e8ecf0', skin='#a87048', lean=0.30, stride=0.40, arm=((0.20, 0.60), (0.355, 0.72)), arm2=((0.22, 0.52), (0.375, 0.52)))
    pole(c, 0.1735, 0.758, 0.1545, 0.500, 0.0062, 7, 0.022)
    for i in range(3):
        c.ell(0.1735 + 0.004 * (i - 1), 0.759 + 0.003 * (i % 2), 0.026, 0.0062, 0.0052, col='#6a4628')
    vis(c, x + 0.30 * 0.38 * h + 0.012 * h, b + 0.012 * h, h, 1)
    c.limb([(x + 0.012, b - 0.76 * h, 0.095 * h, 0.022 * h), (x + 0.016, b - 0.60 * h, 0.105 * h, 0.030 * h), (x + 0.004, b - 0.47 * h, 0.095 * h, 0.026 * h)], 0.01 * h, '#dfe04a')
    c.fire(cv, **st)
    # ---- children: they run over the field, one with a kite, one behind the ball, the dog is faster
    kids = ((0.815, 0.640, 0.118, -1, '#f0483a', '#4a62a0', 'long', '#4a2c1c', 0), (0.900, 0.700, 0.140, -1, '#ffc83a', '#9a5a3c', 'hair', '#1c1410', 1), (1.005, 0.655, 0.126, -1, '#4fc07a', '#f0e6d0', 'bun', '#6a4626', 2),
            (1.105, 0.770, 0.165, -1, '#ff8aac', '#5a72b0', 'long', '#2a1a12', 3), (1.205, 0.700, 0.138, -1, '#62b0ec', '#8a6850', 'cap', '#2a1a12', 4))
    for (x, b, h, dd, t, l_, hat, hc, i) in kids:
        shade(x, b, 0.10 * h, 1.05 * h)
    shade(0.905, 0.815, 0.014, 0.07)
    shade(0.838, 0.800, 0.012, 0.04)
    c = Clay(0.62, 0.10, 1.27, 0.85)
    for (x, b, h, dd, t, l_, hat, hc, i) in kids:
        A = (((0.12, 0.86), (0.22, 1.02)), ((0.14, 0.62), (0.26, 0.76)), ((0.10, 0.88), (0.14, 1.06)), ((0.15, 0.84), (0.27, 0.98)), ((0.14, 0.60), (0.25, 0.72)))[i]
        B = (((-0.12, 0.84), (-0.22, 1.00)), ((-0.14, 0.60), (-0.22, 0.48)), ((-0.12, 0.62), (-0.20, 0.52)), ((-0.14, 0.62), (-0.24, 0.52)), ((-0.12, 0.86), (-0.20, 1.02)))[i]
        hx, hy_ = c.folk(x, b, h, dd, top=t, low=l_, hat=hat, hatc='#d8483a', hair=hc, skin=('#d8a47c', '#7a4c30', '#e2b48c', '#a87048', '#c08a60')[i], lean=0.24, stride=0.78, arm=A, arm2=B)
        if i == 2:
            kx, ky = hx, hy_
    hound3(c, 0.912, 0.815, 0.082, -1, '#d8934a')
    c.ell(0.838, 0.792, 0.01, 0.0145, col='#f6f2e8')
    for (a, b) in ((0.0, 0.0), (0.008, 0.005), (-0.008, 0.004), (0.002, -0.009)):
        c.tint(0.838 + 1.15 * a, 0.792 + 1.15 * b, 0.0042, 0.0042, '#2a2a2e', 0.9)
    c.fire(cv, **st)
    # the kite
    qx, qy = 1.075, 0.135
    seg = [(kx + (qx - kx) * t, ky + (qy + 0.02 - ky) * t + 0.075 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]
    cv.over('#fff4dc', np.clip(strokes3(list(zip(seg[:-1], seg[1:])), 0.0022) * 1.2, 0, 1) * 0.8)
    c = Clay(0.92, 0.02, 1.27, 0.42)
    for (dx, dy, col) in (((-0.058, 0.004), (0.0, -0.078), '#e8463a'), ((0.052, -0.012), (0.0, -0.078), '#f4c03a'), ((-0.058, 0.004), (0.016, 0.090), '#3f8ad0'), ((0.052, -0.012), (0.016, 0.090), '#52b06a')):
        t_ = np.array([(0, 0), dx, dy])

        def pan(X_, Y_, t_=t_):
            (x1, y1), (x2, y2) = t_[1], t_[2]
            e = x1 * y2 - x2 * y1
            a, b_ = ((X_ - qx) * y2 - (Y_ - qy) * x2) / e, ((Y_ - qy) * x1 - (X_ - qx) * y1) / e
            return np.where((a >= -0.01) & (b_ >= -0.01) & (a + b_ <= 1), 0.02 - 0.05 * a - 0.02 * b_ + 0.018 * a * b_ * 4, -9.0)
        c.field(qx - 0.08, qy - 0.09, qx + 0.08, qy + 0.10, pan, 0, col)
    T_ = [(qx + 0.016 + 0.030 * math.sin(i * 0.62) * (i / 12.0) + 0.0045 * i, qy + 0.090 + 0.0135 * i) for i in range(13)]
    c.limb([(x, y, 0.0, 0.0013) for (x, y) in T_], 0, '#fff4dc', 2)
    for i in (3, 6, 9, 12):
        for g in (-1, 1):
            c.ell(T_[i][0] + g * 0.0070, T_[i][1], 0.0, 0.0080, 0.0044, ang=g * 25, col=('#e8463a', '#f4c03a', '#3f8ad0', '#e87a9a')[i // 3 - 1])
    c.fire(cv, line=0.4, **st)
    # ---- grass and flowers in front, a heap of poles that nobody needs any more
    x0, y0 = 0.985, 0.905
    dusk3(cv, [(x0 - 0.17, y0 - 0.01), (x0 + 0.24, y0 - 0.02), (x0 + 0.27, y0 + 0.03), (x0 - 0.10, y0 + 0.04)], 0.5, 0.010)
    blades(420, 0.80, 0.87, 42, ('#47732c', '#86a244', '#b2b45c'), 0.045)
    blades(1100, 0.87, 1.03, 43, ('#3a6426', '#6f9038', '#a8ac54'), 0.060)
    for i in range(150):
        q = r.random()
        y = 0.64 + 0.36 * q ** 0.9
        x = -0.25 + 1.5 * r.random()
        if 0.15 < x < 0.85 and y > 0.72 and r.random() < 0.8:
            continue
        s_ = 0.0022 + 0.0150 * (y - 0.60)
        col = ('#f8f4ea', '#e84a3a', '#f4c83a', '#c88ad8', '#f8f4ea')[i % 5]
        dots3(cv, [(x + 0.25 * s_, y + 0.25 * s_, s_, s_ * 0.80, darken(col, 0.25)), (x, y, s_, s_ * 0.80, col), (x, y, 0.36 * s_, 0.30 * s_, '#f0b030' if i % 5 != 2 else '#a86a20')])
    # ---- the hands
    hands(0.5, 0.735, 0.88, 0.415, ((0.36, 0.36, 14), (0.67, 0.42, 30), (0.96, 0.28, 54)))


@wonder('information', 'sea', tod='dawn', people='none')
def hz_proj_seabed_2030(cv):
    cut = band(0.42, 1.02)
    cv.over(vgrad('#1a4a7a', '#04101e', 0.42, 1.0), cut)
    relief = [(x, 0.86 - 0.10 * math.sin(x * 7.0) - 0.08 * math.exp(-((x - 0.62) / 0.08) ** 2) + 0.07 * math.exp(-((x - 0.30) / 0.06) ** 2)) for x in np.linspace(W0 - 0.05, W1 + 0.05, 60)]
    rm = poly(relief + [(W1 + 0.05, 1.05), (W0 - 0.05, 1.05)])
    S(cv, rm, vgrad('#f0d040', '#2a3a9a', 0.66, 0.98), bv=0.02, gl=0.4, sh=0.3)
    for y, c in ((0.80, '#e8603a'), (0.86, '#3ab060'), (0.92, '#3a7ad0')):
        cv.over(c, rm * band(y - 0.01, y + 0.01) * 0.5)
    fan = poly([(0.48, 0.44), (0.26, 0.80), (0.72, 0.80)])
    cv.add('#7af0ff', blur(fan, 0.02) * 0.22)
    cv.over('#bff8ff', lines([((0.48, 0.44), (0.26 + 0.46 * t, 0.80)) for t in np.linspace(0, 1, 7)], mw(0.006, 0.0025)) * 0.5)
    cv.mul(band(0.40, 1.02) * (np.clip((np.abs(XN - 0.5) - 0.55) * 3, 0, 1) if not ICON else 0), 0.5)
    S(cv, union(rrect(0.36, 0.38, 0.60, 0.43, 0.015), rect(0.44, 0.33, 0.52, 0.38)), '#f0782a', bv=0.012, gl=0.6, sh=0.4)   # the uncrewed survey boat
    D(cv, rect(0.46, 0.34, 0.50, 0.36), '#2a3a4a')
    S(cv, line([(0.48, 0.33), (0.48, 0.26)], mw(0.01, 0.004)), '#c8ccd2', bv=0.003, sh=0.2)
    if not ICON:
        ship(cv, 1.05, 0.42, 0.34, kind='supply', d=-1, hull='#f2f2f0', trim='#2a5aa8')


def _msr_splash(cv):
    for x in (-0.14, -0.04, 0.06):
        S(cv, rot(rrect(x - 0.012, 0.86, x + 0.012, 0.92, 0.008), 80, x, 0.89), '#d8dce2', bv=0.004, gl=0.8, sh=0.3)
    S(cv, union(rect(1.04, 0.74, 1.20, 0.82), rect(1.06, 0.70, 1.10, 0.74)), '#e8e8e4', bv=0.01, gl=0.5, sh=0.4)   # a rover
    for x in (1.06, 1.12, 1.18):
        wheel(cv, x, 0.84, 0.025, col='#3a3a40', spokes=0)
    S(cv, poly([(-0.20, 0.70), (-0.17, 0.60), (-0.15, 0.70)]), '#e8e8ec', bv=0.004, gl=0.6, sh=0.2)
    glowdot(cv, 1.18, 0.24, 0.008, '#8ac8ff', 0.9)


@wonder('information', 'mars', people='none', splash=_msr_splash)
def hz_proj_mars_sample_return(cv):
    S(cv, ell(0.5, 0.86, 0.24, 0.04), '#7a3a22', bv=0.01, sh=0.3)
    S(cv, rrect(0.40, 0.18, 0.60, 0.86, 0.08), hgrad('#f4f6f8', '#8a909a', 0.40, 0.60), bv=0.04, gl=0.9, sh=0.5)   # the sealed tube
    S(cv, rect(0.38, 0.14, 0.62, 0.26), hgrad('#d8dce2', '#6a707a', 0.38, 0.62), bv=0.02, gl=0.8, sh=0.4)          # the cap
    D(cv, rect(0.445, 0.36, 0.555, 0.78), '#2a1a14', depth=-1)
    D(cv, rect(0.455, 0.44, 0.545, 0.76), vgrad('#d86a3a', '#7a2a12', 0.44, 0.76))              # the red core
    cv.add('#ffffff', rect(0.415, 0.24, 0.435, 0.82) * 0.4)


# ===================================================================================== Nanotech
@wonder('nanotech', 'lab', people='crowd')
def hz_proj_human_cell_atlas(cv):
    body = KP.statue_robe(0.5, 0.945, 0.87, robe=False)
    cv.glow(body, '#8ad8ff', 0.04, 0.6)
    S(cv, body, '#f4f2f8', bv=0.02, gl=0.4, sh=0.45)
    mosaic(cv, blur(ndi.grey_erosion(body, size=(4, 4)), 0.002), ('#f4c8d8', '#a8d0f0', '#b8e8b0', '#f0e0a0', '#d0b8f0', '#f8b8a8'), n=260, r=(0.012, 0.03))
    if not ICON:
        for x in (-0.14, 1.14):
            S(cv, rect(x - 0.10, 0.26, x + 0.10, 0.56), '#1a2a3a', bv=0.01, gl=0.5, sh=0.4)
            cv.add('#40c8ff', ells([(x - 0.06 + 0.03 * (i % 5), 0.32 + 0.05 * (i // 5), 0.008, 0.008) for i in range(25)]) * 0.8)


@wonder('nanotech', 'lab', people='crowd')
def hz_proj_earth_microbiome(cv):
    S(cv, ell(0.5, 0.64, 0.42, 0.20), vgrad('#f0f8fc', '#a8c0cc', 0.44, 0.84), bv=0.03, gl=0.9, sh=0.5, ol=0.4)   # the petri dish
    S(cv, ell(0.5, 0.62, 0.38, 0.16), vgrad('#f0c870', '#c8902a', 0.46, 0.78), bv=0.02, gl=0.6, sh=0, ol=0.3)        # agar
    gm = ell(0.5, 0.44, 0.22)
    S(cv, gm, rgrad(0.44, 0.38, 0.26, '#5ab0e8', '#1a4a8a'), bv=0.04, gl=0.7, sh=0.45)
    rng = cv.rng
    for cont, c in ((((0.42, 0.36), (0.38, 0.44), (0.44, 0.48)), '#4ac860'), (((0.58, 0.34), (0.62, 0.40)), '#f070a8'),
                    (((0.56, 0.52), (0.62, 0.50)), '#f0d040'), (((0.40, 0.56),), '#b070f0')):
        for (x, y) in cont:
            for _ in range(6):
                cv.over(c, ell(x + 0.04 * (rng.random() - 0.5), y + 0.04 * (rng.random() - 0.5), 0.02 + 0.015 * rng.random()) * gm)
    cv.add('#ffffff', arc(0.46, 0.40, 0.15, 0.15, 200, 250, mw(0.02, 0.008)) * 0.5)
    if not ICON:
        for x in (-0.14, 1.14):
            S(cv, rect(x - 0.10, 0.72, x + 0.10, 0.76), '#c8ccd2', bv=0.006, gl=0.5, sh=0.3)
            for i in range(5):
                S(cv, rrect(x - 0.08 + i * 0.04 - 0.012, 0.58, x - 0.08 + i * 0.04 + 0.012, 0.74, 0.01), ('#4ac860', '#f070a8', '#f0d040', '#5ab0e8', '#b070f0')[i], bv=0.004, gl=0.7, sh=0.2)


# ===================================================================================== Transhuman
@wonder('transhuman', 'orbit', limb_y=0.80)
def hz_proj_laser_broom(cv):
    if not ICON:
        rng = cv.rng
        for _ in range(40):
            x, y = XMIN + (XMAX - XMIN) * rng.random(), 0.1 + 0.5 * rng.random()
            S(cv, rot(rect(x - 0.008, y - 0.004, x + 0.008, y + 0.004), 360 * rng.random(), x, y), '#b8bcc4', bv=0.002, gl=0.8, sh=0, ol=0.3)
    bm = line([(0.14, 0.92), (0.66, 0.34)], mw(0.016, 0.007))
    cv.glow(bm, '#40ff60', 0.04, 1.0)
    cv.over('#c8ffd0', bm)
    puffs(cv, [(0.74, 0.28, 0.05), (0.80, 0.24, 0.04), (0.84, 0.20, 0.03)], col='#c8d8e8', a=0.5)
    S(cv, rot(poly([(0.62, 0.30), (0.70, 0.26), (0.74, 0.34), (0.66, 0.40), (0.62, 0.36)]), 20, 0.68, 0.33), vgrad('#e8ecf0', '#6a707a', 0.26, 0.4), bv=0.012, gl=0.9, sh=0.4)
    glowdot(cv, 0.66, 0.35, 0.02, '#fff8c0', 1.0)


@wonder('transhuman', 'space', people='none')
def hz_proj_lisa(cv):
    cv.add('#3a3a9a', blur(ell(0.5, 0.52, 0.42, 0.34), 0.08) * 0.35)
    for r in (0.12, 0.20, 0.28, 0.36, 0.44):
        cv.add('#5a9aff', ring(0.5, 0.52, r, r, mw(0.014, 0.006)) * (0.75 - r * 1.0))
    if not ICON:
        K.planet(cv, -0.10, 0.70, 0.06, 'earth')
        cv.glow(ell(1.14, 0.30, 0.04), '#fff0c0', 0.15, 1.0)
        cv.over('#fffbe8', ell(1.14, 0.30, 0.035))
    pts = [(0.5, 0.18), (0.18, 0.76), (0.82, 0.76)]
    tri = lines([(pts[i], pts[(i + 1) % 3]) for i in range(3)], mw(0.01, 0.004))
    cv.glow(tri, '#ff3a3a', 0.02, 0.8)
    cv.over('#ffa0a0', tri)
    for (x, y) in pts:
        S(cv, regpoly(x, y, 0.06, 8, 0.2), rgrad(x - 0.02, y - 0.02, 0.08, '#ffe08a', '#a8741a'), bv=0.015, gl=0.9, sh=0.4)
        D(cv, ell(x, y, 0.025), '#f4f4f0')


@wonder('transhuman', 'space', people='none')
def hz_proj_enceladus_orbilander(cv):
    K.planet(cv, 0.80 if ICON else 1.0, 0.22, 0.14, 'saturn')
    mx, my, mr = 0.38, 0.62, 0.26
    S(cv, ell(mx, my, mr), rgrad(mx - 0.08, my - 0.08, mr * 1.3, '#ffffff', '#9aa8b8'), bv=0.06, gl=0.6, sh=0.3)
    st = lines([((mx + 0.12 + 0.03 * i, my + 0.02 + 0.05 * i), (mx + 0.20 + 0.01 * i, my - 0.04 + 0.05 * i)) for i in range(4)], mw(0.012, 0.005)) * ell(mx, my, mr)
    cv.over('#3a8ad8', st)                                                                       # the tiger stripes, turned to us
    pl = blur(poly([(mx + 0.22, my + 0.06), (mx + 0.60, my - 0.10), (mx + 0.60, my + 0.30)]), 0.05)   # the ice plume, lit by the Sun, fading out
    cv.add('#d8f0ff', pl * np.clip(1.15 - (XN - mx - 0.22) / 0.38, 0, 1) * 0.75)
    rng = cv.rng
    for _ in range(40):
        t, u = rng.random(), rng.random()
        x, y = mx + 0.24 + 0.34 * t, my + 0.06 + (0.20 * u - 0.12) * t
        cv.add('#ffffff', ell(x, y, mw(0.006, 0.0025)) * 0.9)
    lx, ly = 0.66, 0.36                                                                         # the lander, descending
    S(cv, union(ell(lx, ly, 0.05, 0.035), rect(lx - 0.05, ly, lx + 0.05, ly + 0.03)), '#e8e8ec', bv=0.012, gl=0.8, sh=0.4)
    S(cv, union(line([(lx - 0.04, ly + 0.03), (lx - 0.07, ly + 0.08)], mw(0.01, 0.004)), line([(lx + 0.04, ly + 0.03), (lx + 0.07, ly + 0.08)], mw(0.01, 0.004))), '#c8ccd2', bv=0.003, sh=0.2)
    S(cv, union(ell(lx, ly - 0.05, 0.04, 0.012) * band(-9, ly - 0.048), rect(lx - 0.004, ly - 0.05, lx + 0.004, ly - 0.03)), '#d8b04a', bv=0.004, gl=0.7, sh=0.2)
    cv.glow(ell(lx, ly + 0.05, 0.02), '#8ad8ff', 0.04, 0.6)


if __name__ == '__main__':
    run('icons_r11_jb', ICONS, 'r11_jb', procs=4)
