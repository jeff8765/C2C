"""Round 11 "Grandeur" - thread RA, the Alms: buildings, World Wonders and the capstone of batch RA.

    python icons_r11_ra.py [ids] [--procs 4]                                   -> art/out/r11_ra/
    $env:PAINT_MODE='splash'; python icons_r11_ra.py; Remove-Item Env:PAINT_MODE

Painter r11-art-b3.  Self-contained: figure() / MORE_POSES copied from icons_r11_wm.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC          # noqa: E402  (round-8 hats, as the kit imports them)
from icons_r8_units_a import fig as _fig            # noqa: E402
import kit_people as KP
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

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== people (copied from icons_r11_wm)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'push': dict(h=(0.14, 0.82), n=(0.10, 0.72), p=(-0.04, 0.44), l1=[(0.06, 0.24), (0.12, 0.0)], l2=[(-0.10, 0.22), (-0.22, 0.0)],
                 a1=[(0.22, 0.66), (0.34, 0.62)], a2=[(0.18, 0.64), (0.30, 0.60)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(0.06, 0.88), n=(0.03, 0.78), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.12, 0.76), (0.16, 0.88)], a2=[(0.10, 0.70), (0.14, 0.84)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'raise1': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                   a1=[(0.12, 0.84), (0.20, 0.98)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2, apron=None):
    """A person as r11kit.person, plus round-8 hats (HATM_KINDS), extra poses (MORE_POSES), robe=colour (a long robe or
    skirt instead of legs) and apron=colour."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None:
        for k in ('l1', 'l2'):
            if not seat:
                P.pop(k, None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('hair', 'none'):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif hat == 'hair':
            headgear(cv, 'hair', hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
        if apron:
            n_, p_ = P['n'], P['p']
            D(cv, poly([(n_[0] - s * 0.05, n_[1] + s * 0.08), (n_[0] + s * 0.06, n_[1] + s * 0.08), (p_[0] + s * 0.10, p_[1] + s * 0.16),
                        (p_[0] - s * 0.08, p_[1] + s * 0.16)]), apron)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if robe is not None and not seat:
        for k in (-1, 1):
            S(cv, ell(P['p'][0] + k * s * 0.06 + d * s * 0.03, base - s * 0.01, s * 0.05, s * 0.025), '#2a2018', bv=0.004, sh=0.1, ol=0.4)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
        wx, wy = P['a1'][1]
        cv.shape(ell(wx, wy, s * 0.068 * 0.62), skin, bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)
    return P


def xl(pad=0.0):
    return (0.0 if ICON else XMIN) - pad


def xr(pad=0.0):
    return (1.0 if ICON else XMAX) + pad


def arch_windows(cv, x0, x1, top, bot, n, col, glow=None, w=0.5):
    """n round-headed windows evenly spaced between x0 and x1 (w = fraction of the bay)."""
    bay = (x1 - x0) / n
    m = Z()
    for i in range(n):
        xc = x0 + (i + 0.5) * bay
        hw = bay * w / 2
        m = union(m, rect(xc - hw, top + hw, xc + hw, bot), ell(xc, top + hw, hw))
    D(cv, m, col, depth=-1)
    if glow:
        cv.glow(m, glow, 0.02, 0.7)
    return m


def rainbow(cv, p, q0, q1, a=0.85):
    """a spectrum fan from point p spreading between the end points q0 (red side) and q1 (violet side)"""
    cols = ('#ff3a2a', '#ff9a2a', '#ffe23a', '#4ad04a', '#3a8aff', '#8a4aff')
    n = len(cols)
    for i, c in enumerate(cols):
        t0, t1 = i / n, (i + 1) / n
        a0 = (q0[0] + (q1[0] - q0[0]) * t0, q0[1] + (q1[1] - q0[1]) * t0)
        a1 = (q0[0] + (q1[0] - q0[0]) * t1, q0[1] + (q1[1] - q0[1]) * t1)
        cv.over(c, poly([p, a0, a1]) * a)


def cone_pyro(cv, cx, cy, s, col='#e8d0a0', bent=0.0):
    """a pyrometric (Seger / Orton) cone: a slender three-sided pyramid on a pad, the tip bent over by `bent`"""
    tip = (cx + bent * s * 0.35, cy - s * 0.5 + abs(bent) * s * 0.12)
    S(cv, poly([(cx - s * 0.12, cy + s * 0.42), (cx + s * 0.12, cy + s * 0.42), (cx + s * 0.03, cy - s * 0.25), tip, (cx - s * 0.02, cy - s * 0.25)]),
      vgrad(lighten(col, 0.1), darken(col, 0.2), cy - s * 0.5, cy + s * 0.42), bv=0.006, gl=0.4, sh=0.25)
    D(cv, line([(cx, cy + s * 0.40), (cx + s * 0.015, cy - s * 0.22)], mw(0.006, 0.0025)), darken(col, 0.25))


def bottle_kiln(cv, cx, base, w, h, col=BRICK):
    """a bottle-shaped kiln (hovel) with a short neck"""
    pts = []
    for t in np.linspace(0, 1, 18):
        y = base - h * t
        r = w / 2 * (1.0 - 0.15 * t) if t < 0.55 else w / 2 * (0.92 - 1.25 * (t - 0.55))
        pts.append((cx + max(r, w * 0.11), y))
    m = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.25), base - h, base), bv=0.02, gl=0.25, sh=0.35)
    cv.over(darken(col, 0.3), lines([((cx - w, y), (cx + w, y)) for y in np.arange(base - h + 0.03, base, 0.035)], mw(0.005, 0.002)) * m * 0.3)
    return base - h


# ===================================================================================== RA: the Alms (no red cross or crescent anywhere)
def iron_chest(cv, x0, y0, x1, y1, depth=0.10, oak='#9a6a3a', locks=3, slot=True):
    """a sturdy chest in three-quarter view, iron bands, padlocks on the front, optional coin slot in the lid"""
    dx, dy = depth, -depth * 0.55
    front = rect(x0, y0, x1, y1)
    side = poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)])
    top_ = poly([(x0, y0), (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1, y0)])
    S(cv, side, darken(oak, 0.25), bv=0.01, gl=0.2, sh=0.4)
    S(cv, front, vgrad(lighten(oak, 0.1), darken(oak, 0.2), y0, y1), bv=0.012, gl=0.25, sh=0.45)
    S(cv, top_, lighten(oak, 0.15), bv=0.008, gl=0.3, sh=0)
    cv.over(darken(oak, 0.4), lines([((x0, y), (x1, y)) for y in np.linspace(y0, y1, 5)[1:-1]], mw(0.005, 0.002)) * front * 0.4)
    for x in np.linspace(x0 + 0.03, x1 - 0.03, 3):
        D(cv, rect(x - 0.018, y0, x + 0.018, y1), '#2a2a2e')
        D(cv, poly([(x - 0.018, y0), (x + 0.018, y0), (x + 0.018 + dx, y0 + dy), (x - 0.018 + dx, y0 + dy)]), '#2a2a2e')
    D(cv, union(rect(x0, y0, x1, y0 + 0.02), rect(x0, y1 - 0.02, x1, y1)), '#2a2a2e')
    if slot:
        D(cv, poly([(x0 + (x1 - x0) * 0.5 - 0.04 + dx * 0.5, y0 + dy * 0.5 - 0.004), (x0 + (x1 - x0) * 0.5 + 0.04 + dx * 0.5, y0 + dy * 0.5 - 0.004),
                    (x0 + (x1 - x0) * 0.5 + 0.04 + dx * 0.5, y0 + dy * 0.5 + 0.008), (x0 + (x1 - x0) * 0.5 - 0.04 + dx * 0.5, y0 + dy * 0.5 + 0.008)]), '#0a0806', depth=-1)
    lw = (x1 - x0) / (locks + 1)
    for i in range(locks):
        lx, ly = x0 + lw * (i + 1), y0 + (y1 - y0) * 0.30
        S(cv, arc(lx, ly, 0.022, 0.03, 180, 360, mw(0.012, 0.005)), '#7a7e86', bv=0.003, gl=0.7, sh=0.3)
        S(cv, rrect(lx - 0.032, ly, lx + 0.032, ly + 0.065, 0.01), rgrad(lx - 0.01, ly + 0.02, 0.05, '#6a6e76', '#1a1a1e'), bv=0.01, gl=0.7, sh=0.4)
        D(cv, ell(lx, ly + 0.03, 0.007), '#0a0a0a')


def lion_seated(cv, cx, base, s, d=1, col='#e8d8b0'):
    """a seated lion in profile, as on an Ashokan capital (s = height)"""
    m = union(poly([(cx - d * s * 0.30, base), (cx - d * s * 0.34, base - s * 0.30), (cx - d * s * 0.10, base - s * 0.62), (cx + d * s * 0.16, base - s * 0.62),
                    (cx + d * s * 0.22, base - s * 0.30), (cx + d * s * 0.20, base)]),
              ell(cx + d * s * 0.06, base - s * 0.70, s * 0.24, s * 0.24))                 # body and maned head
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.25), base - s, base), bv=s * 0.06, gl=0.5, sh=0.3)
    D(cv, ell(cx + d * s * 0.22, base - s * 0.66, s * 0.10, s * 0.08), darken(col, 0.15))   # muzzle
    D(cv, ell(cx + d * s * 0.16, base - s * 0.76, s * 0.03), '#3a2a1a')
    cv.over(darken(col, 0.3), lines([((cx + d * s * (0.06 + 0.2 * math.cos(math.radians(a))), base - s * (0.70 + 0.2 * math.sin(math.radians(a)))),
                                      (cx + d * s * (0.06 + 0.12 * math.cos(math.radians(a))), base - s * (0.70 + 0.12 * math.sin(math.radians(a)))))
                                     for a in range(100, 300, 30)], mw(0.005, 0.002)) * 0.5)


def ashoka_pillar(cv, cx, base, h, w, stone='#f0e2bc'):
    """a polished monolithic shaft, a bell (lotus) capital, a round abacus, four lions seated back to back"""
    S(cv, poly([(cx - w * 0.55, base), (cx - w * 0.40, base - h * 0.70), (cx + w * 0.40, base - h * 0.70), (cx + w * 0.55, base)]),
      hgrad(lighten(stone, 0.18), darken(stone, 0.25), cx - w * 0.55, cx + w * 0.55), bv=w * 0.2, gl=0.9, sh=0.4)
    cy = base - h * 0.70
    S(cv, union(ell(cx, cy - h * 0.04, w * 0.85, h * 0.05), poly([(cx - w * 0.45, cy), (cx - w * 0.85, cy - h * 0.05), (cx + w * 0.85, cy - h * 0.05), (cx + w * 0.45, cy)])),
      darken(stone, 0.05), bv=w * 0.15, gl=0.6, sh=0.3)
    cv.over(darken(stone, 0.35), lines([((cx + k * w * 0.18, cy - h * 0.01), (cx + k * w * 0.24, cy - h * 0.08)) for k in range(-3, 4)], mw(0.005, 0.002)) * 0.5)
    S(cv, rect(cx - w * 0.95, cy - h * 0.12, cx + w * 0.95, cy - h * 0.08), lighten(stone, 0.05), bv=w * 0.1, gl=0.6, sh=0.3)
    D(cv, union(ell(cx - w * 0.5, cy - h * 0.10, w * 0.12, h * 0.012), ell(cx + w * 0.5, cy - h * 0.10, w * 0.12, h * 0.012)), darken(stone, 0.3))   # the wheels on the abacus
    ls = h * 0.20
    lion_seated(cv, cx - w * 0.45, cy - h * 0.12, ls, d=-1, col=stone)
    lion_seated(cv, cx + w * 0.45, cy - h * 0.12, ls, d=1, col=stone)
    # the lion facing us: front legs, chest, a maned head with a face
    fb, fs, fc = cy - h * 0.12, ls * 1.05, lighten(stone, 0.05)
    S(cv, union(rect(cx - fs * 0.20, fb - fs * 0.45, cx + fs * 0.20, fb), ell(cx, fb - fs * 0.45, fs * 0.24, fs * 0.14)), vgrad(fc, darken(fc, 0.25), fb - fs * 0.5, fb), bv=fs * 0.05, gl=0.5, sh=0.3)
    D(cv, rect(cx - fs * 0.015, fb - fs * 0.30, cx + fs * 0.015, fb), darken(fc, 0.3))
    mane = union(*[ell(cx + fs * 0.26 * math.cos(math.radians(a)), fb - fs * 0.70 + fs * 0.26 * math.sin(math.radians(a)), fs * 0.09) for a in range(0, 360, 30)])
    S(cv, union(mane, ell(cx, fb - fs * 0.70, fs * 0.26)), darken(fc, 0.08), bv=fs * 0.05, gl=0.5, sh=0.25)
    S(cv, ell(cx, fb - fs * 0.68, fs * 0.16, fs * 0.17), fc, bv=fs * 0.04, gl=0.5, sh=0.1)
    D(cv, union(ell(cx - fs * 0.06, fb - fs * 0.73, fs * 0.025), ell(cx + fs * 0.06, fb - fs * 0.73, fs * 0.025)), '#3a2a1a')
    D(cv, ell(cx, fb - fs * 0.62, fs * 0.05, fs * 0.035), darken(fc, 0.35))


@building('classical', 'town', tod='day')
def hz_community_chest(cv):
    S(cv, poly([(0.04, 0.82), (0.96, 0.82), (0.98, 0.94), (0.02, 0.94)]), vgrad('#d8d2c4', '#a8a294', 0.82, 0.94), bv=0.01, gl=0.2, sh=0.4)   # the stone step
    S(cv, rect(0.02, 0.86, 0.98, 0.87), '#8a8478', bv=0.002, sh=0)
    iron_chest(cv, 0.12, 0.46, 0.74, 0.82, depth=0.14, oak='#b07a44', locks=3, slot=True)
    coins(cv, 0.52, 0.30, 0.10)


def _ashoka_road(cv):
    """splash: a stone well under a banyan, an open rest house with travellers, a woman drawing water, an ox at a trough,
    a monk with an alms bowl on the road"""
    tr = '#4a3a2a'
    for x in (-0.18, 1.14):                                                             # banyans: broad crowns, aerial roots
        thin(cv, line([(x, 0.90), (x, 0.50)], 0.03), tr, sh=0.3)
        cv.over(tr, lines([((x + k * 0.03, 0.52), (x + k * 0.035, 0.88)) for k in range(-3, 4)], 0.004) * 0.7)
        S(cv, union(ell(x, 0.40, 0.16, 0.10), ell(x - 0.10, 0.46, 0.10, 0.06), ell(x + 0.10, 0.46, 0.10, 0.06)), '#2f6a2c', bv=0.03, gl=0.2, sh=0.25)
    S(cv, rect(-0.10, 0.80, 0.0, 0.90), '#b8a888', bv=0.008, sh=0.35)                     # the well
    S(cv, ell(-0.05, 0.80, 0.05, 0.015), '#2a3a4a', bv=0.004, sh=0)
    figure(cv, -0.02, 0.94, 0.18, d=-1, pose='work', coat='#c8402a', robe='#c8402a', hat='veil', hatc='#e8b03a', skin=SKINS[3])
    S(cv, rect(1.00, 0.62, 1.26, 0.66), '#a8784a', bv=0.006, sh=0.3)                       # the open rest house
    for x in (1.02, 1.12, 1.22):
        thin(cv, line([(x, 0.66), (x, 0.90)], 0.008), '#7a5a3a')
    for i, x in enumerate((1.06, 1.17)):
        figure(cv, x, 0.90, 0.14, d=-1, pose='sit', coat=('#e8dcc0', '#8a6a3a')[i], legs='#6a5a4a', hat='turban', skin=SKINS[3 + i % 2])
    # art fix pass (the ox read as a white blob): a grey zebu ox with its hump, legs, horns and its head down at the trough
    for x in (0.855, 0.875, 0.925, 0.945):
        S(cv, rect(x - 0.006, 0.89, x + 0.006, 0.945), '#8a8276', bv=0.003, sh=0.2)
    S(cv, ell(0.90, 0.88, 0.06, 0.03), vgrad('#d8d0c0', '#9a9284', 0.85, 0.91), bv=0.01, gl=0.3, sh=0.3)
    S(cv, ell(0.88, 0.855, 0.02, 0.016), '#c8c0b0', bv=0.006, gl=0.3, sh=0.2)                     # the hump
    S(cv, union(taper([(0.95, 0.875), (0.975, 0.915)], 0.03, 0.018), ell(0.978, 0.918, 0.014, 0.011)), '#b8b0a0', bv=0.006, gl=0.3, sh=0.2)
    thin(cv, lines([((0.968, 0.89), (0.962, 0.875)), ((0.976, 0.89), (0.984, 0.876))], 0.004), '#5a5048', sh=0)   # horns
    thin(cv, line([(0.842, 0.875), (0.832, 0.92)], 0.003), '#6a6258', sh=0)                     # tail
    S(cv, rect(0.82, 0.92, 0.96, 0.95), '#8a8478', bv=0.004, sh=0.3)
    P = figure(cv, 0.12, 0.96, 0.18, d=1, pose='hold', coat='#c8701a', robe='#c8701a', hat='none', skin=SKINS[3])
    S(cv, ell(P['a1'][1][0], P['a1'][1][1], 0.016, 0.01), '#3a2a1a', bv=0.004, sh=0.1)


@wonder('classical', 'country', tod='noon', people='none', ground='#c8a060')
def hz_pillars_of_ashoka(cv):
    sd = '#deb680'
    st = dict(light=(-0.55, -0.62, 0.56), key='#fff0d0', sky='#9fb8e4', low='#c8955c', kk=1.0)
    if ICON:                                                                                    # the capital fills the button
        cl = Clay(0, 0, 1, 1.02)
        shaft3(cl, 0.52, 0.66, 1.05, 0.105, 0.115, sd)
        lions4(cl, 0.52, 0.060, 0.70, sd, bold=True)
        cl.fire(cv, gloss=0.40, shine=26, **st)
        return
    # ---- a hot afternoon on the plain
    KS.free_sky(cv, '#3f7cc0', '#f6e2b4', '#fffaf0', 0.62, 0.75, shade='#a9a4b0')
    KS.hills(cv, 0.560, '#a9a6b4', 0.045, 4)
    KS.hills(cv, 0.592, '#a8a184', 0.030, 6)
    KS.free_ground(cv, 0.620, '#dfb67c', '#8a5a30', 0.60, 14, stones=False)
    for (x0, x1, y0, y1, c) in ((-0.30, 0.50, 0.624, 0.640, '#9aa85a'), (0.55, 1.30, 0.624, 0.644, '#a8a858')):
        cv.over(c, blur(poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), 0.004) * 0.7)
    for (x, s) in ((0.265, 0.10), (0.295, 0.13), (0.340, 0.11), (0.580, 0.10), (0.610, 0.12), (0.645, 0.09)):
        KS.tree(cv, x, 0.632, s, 'palm', leaf='#8a9a6a', trunk='#a08a70')
    cv.over('#f6dfb0', blur(band(0.600, 0.640), 0.015) * 0.45)
    lean3(cv, 1.12, 0.735, 0.34, 0.16, 0.10, 0.42, 0.02)
    lean3(cv, -0.10, 0.715, 0.30, 0.16, 0.10, 0.42, 0.02)
    figtree3(cv, -0.115, 0.715, 0.62, '#4f7a34', '#8a705a', 7, ('#f0dcb0', 0.12), st)
    figtree3(cv, 1.105, 0.735, 0.66, '#547c36', '#8a705a', 9, ('#f0dcb0', 0.12), st)
    far = Clay(0.30, 0.55, 1.0, 0.80)                                                           # the great road behind
    for (x, b, h_, d, c, hc) in ((0.470, 0.690, 0.078, 1, '#e8dcc4', '#c8402a'), (0.500, 0.694, 0.076, 1, '#c8702a', '#e8dcc4'), (0.625, 0.690, 0.074, -1, '#8a3a3a', '#d8a030'), (0.655, 0.694, 0.080, -1, '#efe6d2', '#efe6d2')):
        far.folk(x, b, h_, d, top=c, robe=0.10, hat='turban', hatc=hc, stride=0.2)
    zebu(far, 0.560, 0.700, 0.055, 1)
    far.fire(cv, haze=('#ecd4a8', 0.32), line=0.25, **st)
    # ---- the pit, the trestle and the great shaft on its way up
    fx, fy, tx, ty = 0.440, 0.830, 0.810, 0.125
    dusk3(cv, [(0.40, 0.835), (0.55, 0.805), (1.02, 0.835), (1.00, 0.885), (0.53, 0.870)], 0.45, 0.012)
    w = Clay(0.10, 0.0, 1.15, 1.0, '#8a6038')
    for (a, b, c_, d_) in ((0.250, 0.800, 0.330, 0.275), (0.385, 0.835, 0.306, 0.275)):          # shear legs that carry the ropes
        bar3(w, a, b, c_, d_, 0.0125, 0.0095, '#8a6038', -0.03)
    wrap3(w, 0.318, 0.315, 0.0, 1.0, 0.0185, 0.0058, turns=4)
    bar3(w, 0.270, 0.655, 0.362, 0.665, 0.0085, 0.0085, '#7a5230', -0.02)
    for (a, b, c_, d_, z) in ((0.610, 0.835, 0.680, 0.440, -0.05), (0.755, 0.850, 0.680, 0.440, -0.04), (0.715, 0.805, 0.765, 0.280, -0.06), (0.850, 0.820, 0.765, 0.280, -0.05)):
        bar3(w, a, b, c_, d_, 0.0135, 0.0105, '#94683c', z)
    for (a, b, c_, d_) in ((0.635, 0.690, 0.722, 0.700), (0.738, 0.560, 0.806, 0.565), (0.728, 0.690, 0.830, 0.700), (0.625, 0.745, 0.830, 0.560)):
        bar3(w, a, b, c_, d_, 0.0095, 0.0095, '#80562e', -0.03)
    w.fire(cv, **st)
    p = Clay(0.2, 0.0, 1.0, 1.0, sd)
    bar3(p, fx, fy + 0.02, tx, ty, 0.0520, 0.0415, sd)
    n = math.hypot(tx - fx, ty - fy)
    ux, uy = (tx - fx) / n, (ty - fy) / n
    bar3(p, tx, ty, tx + 0.030 * ux, ty + 0.030 * uy, 0.0170, 0.0165, darken(sd, 0.08), 0.0)      # the tenon for the capital
    p.stain(lambda X_, Y_: 0.05 * KS.samp(KS.tile(1.5, 92), X_ * 1.2, Y_ * 0.8))
    for t in (0.735, 0.915):                                                                     # turns of rope
        wrap3(p, fx + ux * n * t, fy + uy * n * t, ux, uy, 0.0520 + (0.0415 - 0.0520) * t, 0.0062, turns=4)
    p.fire(cv, gloss=0.38, shine=40, **st)
    # ---- ropes to the elephants
    ax, ay = fx + ux * n * 0.92, fy + uy * n * 0.92
    e = Clay(-0.27, 0.2, 1.27, 1.0)
    r1 = tusker(e, 0.200, 0.790, 0.225, -1, '#8d847c', step=0.09, cloth='#c8902a', band='#cdab74', trunk=1)
    e.folk(0.138, 0.637, 0.145, -1, sit=True, bare=True, low='#efe6d2', hat='turban', hatc='#c8402a', skin=SKINS[4], arm=((0.08, 0.36), (0.20, 0.30)), z=0.05)
    e.fire(cv, haze=('#f0dcb0', 0.10), **st)
    lean3(cv, 0.0, 0.925, 0.13, 0.20, 0.10, 0.45, 0.012)
    e = Clay(-0.27, 0.2, 1.27, 1.0)
    r2 = tusker(e, 0.025, 0.930, 0.315, -1, '#7d746c', step=0.10, cloth='#a8282c', band='#cdab74')
    e.folk(-0.060, 0.700, 0.190, -1, sit=True, bare=True, low='#efe6d2', hat='turban', hatc='#e8b83a', skin=SKINS[4], arm=((0.10, 0.38), (0.22, 0.44)), z=0.08)
    e.fire(cv, **st)
    q = Clay(-0.27, 0.0, 1.27, 1.0)
    for (r_, z) in ((r1, 0.0), (r2, 0.05)):
        rope3(q, [(ax - 0.03, ay - 0.005), (0.318, 0.300)], 0.0036, sag=0.012, z0=z)
        rope3(q, [(0.318, 0.300), (r_[0], r_[1])], 0.0036, sag=0.020, z0=z)
    q.fire(cv, line=0.35, **st)
    # ---- heaps of earth round the pit, men with levers, the drummer, the master of the works
    for (x, b, a_, l_) in ((0.320, 0.905, 0.02, 0.10), (0.600, 0.905, 0.02, 0.10), (0.520, 0.965, 0.025, 0.12), (0.690, 0.970, 0.025, 0.12)):
        lean3(cv, x, b, a_, l_, 0.10, 0.40, 0.006)
    cv.over('#2e1c10', blur(ell(0.445, 0.842, 0.105, 0.020), 0.006) * 0.85)
    h = Clay(0.20, 0.72, 0.72, 1.0)
    heap3(h, 0.360, 0.872, 0.085, 0.034, '#c08a54', 3, 0.05)
    heap3(h, 0.520, 0.868, 0.095, 0.036, '#b88250', 4, 0.05)
    heap3(h, 0.440, 0.880, 0.115, 0.032, '#c48e58', 5, 0.05)
    h.fire(cv, line=0.15, **st)
    m = Clay(0.10, 0.45, 1.27, 1.0)
    sk = ('#8a5a3c', '#7a4c30', '#6e4530')
    bar3(m, 0.300, 0.905, 0.405, 0.795, 0.0058, 0.0050, '#8a6038', 0.02)
    bar3(m, 0.598, 0.900, 0.492, 0.800, 0.0058, 0.0050, '#8a6038', 0.02)
    m.folk(0.282, 0.905, 0.200, 1, bare=True, low='#efe6d2', robe=0.34, hat='turban', hatc='#f0e6cc', skin=sk[1], lean=0.55, stride=0.50, arm=((0.22, 0.58), (0.36, 0.52)), arm2=((0.24, 0.52), (0.38, 0.62)))
    m.folk(0.610, 0.902, 0.200, -1, bare=True, low='#d8c8a0', robe=0.34, hat='knot', skin=sk[2], lean=0.55, stride=0.50, arm=((0.22, 0.58), (0.36, 0.52)), arm2=((0.24, 0.52), (0.38, 0.62)))
    m.folk(0.518, 0.968, 0.215, -1, bare=True, low='#c8602a', robe=0.22, hat='turban', hatc='#c8402a', skin=sk[0], arm=((0.08, 0.54), (0.24, 0.50)), arm2=((0.12, 0.58), (0.20, 0.66)))
    m.limb([(0.452, 0.872, 0.035, 0.017), (0.478, 0.866, 0.040, 0.023), (0.504, 0.860, 0.035, 0.017)], 0, '#a8402a')    # the drum that gives the beat
    m.tint(0.446, 0.873, 0.009, 0.017, '#f0e0c0', 1.0, ang=-12)
    m.limb([(0.462, 0.852, 0.045, 0.0024), (0.500, 0.815, 0.03, 0.0024), (0.520, 0.800, 0.02, 0.0024)], 0, '#e8dcc0')
    m.folk(0.690, 0.972, 0.250, -1, top='#f4ecd8', low='#f4ecd8', robe=0.06, hat='turban', hatc='#b0302a', skin=sk[0], beard='#241a14', sash='#e0a030', wide=0.62, arm=((0.13, 0.88), (0.20, 1.06)))
    m.fire(cv, **st)
    # ---- the finished capital waits on its sledge; two people polish it
    dusk3(cv, [(0.86, 0.925), (1.18, 0.905), (1.27, 0.930), (1.27, 0.990), (0.92, 0.995)], 0.55, 0.012)
    g = Clay(0.72, 0.30, 1.27, 1.02, '#8f6238')
    for (x, y) in ((0.885, 0.975), (1.008, 0.982), (1.130, 0.975)):                               # rollers, seen from their ends
        g.ell(x, y, 0.0, 0.021, 0.021, 0.012, col='#a87a4a')
        g.tint(x, y, 0.012, 0.012, '#8a5a30', 0.6, soft=0.8)
    bar3(g, 0.825, 0.942, 1.220, 0.942, 0.0190, 0.0190, '#94683c', 0.02, True)
    for x in (0.893, 1.137):
        bar3(g, x, 0.905, x + 0.001, 0.968, 0.0165, 0.0165, '#80562e', 0.03, True)
    lions4(g, 1.015, 0.375, 0.555, sd)
    g.fire(cv, gloss=0.40, shine=34, **st)
    m = Clay(0.70, 0.45, 1.27, 1.02)
    m.folk(0.822, 0.985, 0.270, 1, bare=True, low='#efe6d2', robe=0.30, hat='turban', hatc='#efe6d2', skin=sk[1], arm=((0.17, 0.80), (0.33, 0.82)), arm2=((0.16, 0.70), (0.30, 0.64)))
    m.ell(0.915, 0.760, 0.06, 0.017, 0.013, 0.010, col='#d8502c')
    m.folk(1.208, 0.990, 0.255, -1, top='#3f7a86', low='#d8c090', robe=0.05, hat='bun', skin=sk[0], arm=((0.14, 0.66), (0.31, 0.64)), arm2=((0.12, 0.74), (0.32, 0.80)), sleeve=0.4)
    m.fire(cv, **st)
    # ---- dust in the light
    n_ = noise(np.random.default_rng(6), 6, 4)
    for (x, y, a, b, k) in ((0.0, 0.93, 0.20, 0.035, 0.55), (0.19, 0.80, 0.16, 0.025, 0.45), (0.44, 0.87, 0.16, 0.030, 0.25)):
        cv.over('#ecc896', blur(ell(x, y, a, b), 0.022) * np.clip(1.9 * n_ - 0.45, 0, 1) * k)


@building('medieval', 'town', tod='day')
def hz_imaret(cv):
    lime, lead = '#ece2cc', '#7c848e'
    # the mosque courtyard arcade behind on the right, the kitchen range with its row of small lead domes in front
    S(cv, rect(0.66, 0.40, 0.98, 0.84), vgrad(lime, darken(lime, 0.15), 0.40, 0.84), bv=0.008, sh=0.3)
    for x in (0.74, 0.90):
        D(cv, union(rect(x - 0.04, 0.56, x + 0.04, 0.84), ell(x, 0.56, 0.04, 0.05)), '#4a3a2e', depth=-1)
        S(cv, ell(x, 0.40, 0.08, 0.06) * band(-9, 0.405), rgrad(x - 0.02, 0.36, 0.1, lighten(lead, 0.3), darken(lead, 0.2)), bv=0.012, gl=0.6, sh=0.3)
    S(cv, rect(0.88, 0.10, 0.92, 0.40), lime, bv=0.006, sh=0.3)                           # a slender minaret
    S(cv, poly([(0.875, 0.10), (0.90, 0.02), (0.925, 0.10)]), lead, bv=0.004, sh=0.2)
    S(cv, rect(0.02, 0.50, 0.70, 0.86), vgrad(lime, darken(lime, 0.18), 0.50, 0.86), bv=0.01, gl=0.15, sh=0.45)
    cv.over(darken(lime, 0.3), lines([((0.02, y), (0.70, y)) for y in np.arange(0.54, 0.86, 0.045)], mw(0.005, 0.002)) * 0.4)
    for x in np.linspace(0.10, 0.62, 4):
        S(cv, ell(x, 0.50, 0.075, 0.07) * band(-9, 0.505), rgrad(x - 0.025, 0.46, 0.1, lighten(lead, 0.3), darken(lead, 0.25)), bv=0.014, gl=0.6, sh=0.3)
        S(cv, line([(x, 0.43), (x, 0.40)], mw(0.008, 0.003)), GOLD, bv=0.002, gl=0.6, sh=0)
        D(cv, union(rect(x - 0.025, 0.66, x + 0.025, 0.80), ell(x, 0.66, 0.025)), '#3a2a20', depth=-1)
    chimney(cv, 0.36, 0.50, h=0.32, w=0.05, col=lime, smoke=False)
    K.puff(cv, 0.38, 0.14, 0.05, 4, col='#f4f4f2', drift=(0.03, -0.03), a=0.8)
    S(cv, union(ell(0.36, 0.90, 0.10, 0.03), rect(0.27, 0.84, 0.45, 0.90), ell(0.36, 0.84, 0.09, 0.02)), '#c87a48', bv=0.012, gl=0.6, sh=0.4)   # a copper cauldron


def _fuggerei_splash(cv):
    """splash: an old couple on a bench by the fountain, a woman carrying a basket home, the gatekeeper at the arched gate"""
    S(cv, rect(-0.14, 0.86, -0.02, 0.88), '#6a4a2a', bv=0.004, sh=0.3)
    for i, x in enumerate((-0.12, -0.05)):
        figure(cv, x, 0.94, 0.15, d=1, pose='sit', coat=('#3a3a4a', '#6a3a3a')[i], robe='#6a3a3a' if i else None, legs='#2a2a30', hat='coif' if i else 'skull', skin=SKINS[0])
    S(cv, union(ell(-0.22, 0.88, 0.05, 0.02), rect(-0.235, 0.80, -0.205, 0.88)), '#a8a49c', bv=0.008, gl=0.3, sh=0.35)   # the fountain
    P = figure(cv, 1.04, 0.95, 0.17, d=-1, pose='carry', coat='#4a5a3a', robe='#4a5a3a', hat='coif', skin=SKINS[1])
    S(cv, ell(P['a1'][1][0], P['a1'][1][1], 0.022, 0.014), '#a8803a', bv=0.004, sh=0.1)
    S(cv, union(rect(1.10, 0.40, 1.26, 0.86), poly([(1.10, 0.40), (1.18, 0.30), (1.26, 0.40)])), '#d8a848', bv=0.01, sh=0.4)
    D(cv, union(rect(1.14, 0.62, 1.22, 0.86), ell(1.18, 0.62, 0.04)), '#3a2a1e', depth=-1)
    P = figure(cv, 1.14, 0.95, 0.18, d=-1, pose='hold', coat='#2a2a3a', legs='#2a2a30', hat='hair', skin=SKINS[0])
    S(cv, ring(P['a1'][1][0], P['a1'][1][1] + 0.01, 0.008, 0.008, 0.003), BRASS, bv=0.002, sh=0)


@wonder('medieval', 'town', tod='dusk', people='none', splash=_fuggerei_splash, ground='#b8a888')
def hz_fuggerei(cv):
    ochre, roof, green = '#e0b048', '#a8442a', '#2a5a3a'
    # a lane of identical two-storey houses seen at a slant, steep tiled roofs, green doors, the wall gate at the far end
    S(cv, union(rect(0.44, 0.40, 0.58, 0.66), poly([(0.44, 0.40), (0.51, 0.32), (0.58, 0.40)])), darken(ochre, 0.1), bv=0.008, sh=0.3)
    D(cv, union(rect(0.48, 0.52, 0.54, 0.66), ell(0.51, 0.52, 0.03)), '#3a2a1e', depth=-1)
    S(cv, poly([(0.40, 0.66), (0.62, 0.66), (0.86, 1.02), (0.16, 1.02)]), vgrad('#b8a888', '#8a7a5a', 0.66, 1.0), bv=0.0, sh=0, ol=0.3)
    for side in (-1, 1):
        n = 4
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            def X(t):
                return 0.5 + side * (0.08 + 0.42 * (t ** 1.4) * 1.0)
            def Yb(t):
                return 0.66 + 0.30 * (t ** 1.4)
            def Ht(t):
                return 0.20 + 0.32 * (t ** 1.4)
            xa, xb = X(1 - t1), X(1 - t0)
            ya, yb = Yb(1 - t1), Yb(1 - t0)
            ha, hb = Ht(1 - t1), Ht(1 - t0)
            wall = poly([(xa, ya), (xb, yb), (xb, yb - hb), (xa, ya - ha)])
            S(cv, wall, mix(ochre, '#f0c860', 0.3 * (i % 2)), bv=0.008, gl=0.15, sh=0.25)
            S(cv, poly([(xa, ya - ha), (xb, yb - hb), (xb - side * 0.02, yb - hb * 1.55), (xa - side * 0.01, ya - ha * 1.55)]), roof, bv=0.008, gl=0.2, sh=0.25)
            xm, ym, hm = (xa + xb) / 2, (ya + yb) / 2, (ha + hb) / 2
            D(cv, poly([(xm - side * 0.0, ym), (xm + side * abs(xb - xa) * 0.16, ym + (yb - ya) * 0.16), (xm + side * abs(xb - xa) * 0.16, ym + (yb - ya) * 0.16 - hm * 0.45), (xm, ym - hm * 0.45)]), green, depth=-1)
            for k in (0.25, 0.75):
                wx = xa + (xb - xa) * k
                wy = ya + (yb - ya) * k - (ha + (hb - ha) * k) * 0.80
                D(cv, rect(wx - 0.012, wy, wx + 0.012, wy + 0.04 * (0.5 + t0)), '#ffd078' if (i + k * 4) % 3 < 1 else '#2a2a30')


@building('renaissance', 'interior')
def hz_monte_di_pieta(cv):
    oak = '#4a2a18'
    # the carved green mound (the "monte") with a small cross above it, on the wall over the counter
    S(cv, union(ell(0.50, 0.40, 0.22, 0.16) * band(-9, 0.40), ell(0.36, 0.40, 0.10, 0.08) * band(-9, 0.40), ell(0.64, 0.40, 0.10, 0.08) * band(-9, 0.40)),
      vgrad('#4a9a5a', '#1e5a2e', 0.22, 0.40), bv=0.02, gl=0.4, sh=0.4)
    S(cv, rect(0.26, 0.40, 0.74, 0.43), '#c8a050', bv=0.006, gl=0.5, sh=0.3)
    S(cv, union(rect(0.488, 0.08, 0.512, 0.25), rect(0.45, 0.13, 0.55, 0.15)), '#c8a050', bv=0.004, gl=0.6, sh=0.3)
    # the wooden pawn counter with a bundled cloak, a ring and a brass tag
    S(cv, rect(0.02, 0.62, 0.98, 0.94), vgrad(lighten(oak, 0.1), darken(oak, 0.25), 0.62, 0.94), bv=0.012, gl=0.25, sh=0.45)
    S(cv, rect(0.0, 0.58, 1.0, 0.63), lighten(oak, 0.15), bv=0.006, gl=0.3, sh=0.3)
    for x in (0.08, 0.40, 0.72):
        D(cv, rect(x, 0.68, x + 0.20, 0.88), darken(oak, 0.12), depth=-0.5)
    S(cv, union(ell(0.30, 0.54, 0.16, 0.06), ell(0.24, 0.50, 0.08, 0.05), ell(0.38, 0.51, 0.08, 0.05)), '#8a2a3a', bv=0.02, gl=0.25, sh=0.4)   # the bundled cloak
    thin(cv, line([(0.30, 0.48), (0.30, 0.60)], mw(0.01, 0.004)), '#c8a870', sh=0.1)
    S(cv, ring(0.62, 0.56, 0.03, 0.022, mw(0.014, 0.006)), GOLD, bv=0.006, gl=0.8, sh=0.3)
    S(cv, ell(0.62, 0.535, 0.012), '#3a6ac8', bv=0.004, gl=0.8, sh=0.1)
    S(cv, rrect(0.72, 0.53, 0.82, 0.58, 0.01), BRASS, bv=0.006, gl=0.7, sh=0.3)
    thin(cv, line([(0.72, 0.555), (0.66, 0.56)], mw(0.006, 0.0025)), '#c8a870', sh=0.05)


def _imambara_works(cv):
    """splash: still in bamboo scaffolding, labourers carrying baskets of brick and lime up ramps, the Gomti river,
    and by torchlight at one corner a few richly dressed men working with faces half hidden"""
    cv.over(vgrad('#8a7050', '#5a4430', 0.90, 1.0), band(0.92, 1.02))
    bam = '#c8a060'
    cv.over(bam, lines([((x, 0.10), (x, 0.86)) for x in np.arange(0.02, 0.98, 0.08)] + [((0.0, y), (1.0, y)) for y in np.arange(0.20, 0.86, 0.11)], 0.004) * 0.85)
    S(cv, poly([(-0.24, 0.88), (-0.04, 0.88), (0.10, 0.60), (0.04, 0.60)]), '#8a6a42', bv=0.006, sh=0.35)   # a ramp
    for i, t in enumerate((0.2, 0.45, 0.7)):
        x, y = -0.24 + 0.30 * t + 0.02, 0.88 - 0.28 * t
        P = figure(cv, x, y, 0.13, d=1, pose='carry', coat='#e8dcc0', legs='#8a6a4a', hat='turban', skin=SKINS[3 + i % 2])
        S(cv, ell(P['h'][0], P['h'][1] - 0.03, 0.025, 0.012), '#a8583a', bv=0.004, sh=0.1)
    for x in (1.04, 1.12):
        K.flame(cv, x, 0.70, 0.05)
        thin(cv, line([(x, 0.70), (x, 0.88)], 0.006), '#5a3a20')
    cv.add('#ffa040', blur(ell(1.10, 0.80, 0.16, 0.14), 0.05) * 0.5)
    for i, x in enumerate((1.08, 1.16, 1.22)):
        figure(cv, x, 0.94, 0.16, d=-1, pose='work', coat=('#6a2a5a', '#2a4a8a', '#8a6a1a')[i], robe=('#6a2a5a', '#2a4a8a', '#8a6a1a')[i], hat='turban',
               hatc='#e8d8a0', skin=SKINS[3])
        cv.over('#1a1410', ell(x - 0.012, 0.94 - 0.16 * 0.78, 0.016, 0.012) * 0.6)


@wonder('renaissance', 'river', tod='dusk', people='none', splash=_imambara_works, ground='#c8b088')
def hz_bara_imambara(cv):
    lime, gold = '#efe4c8', '#d8b860'
    # the long arched hall front, small domed kiosks along the roofline, the fish-crowned gateway before it
    x0, x1 = (0.04, 0.96) if ICON else (-0.20, 1.20)
    S(cv, rect(x0, 0.30, x1, 0.70), vgrad(lime, darken(lime, 0.16), 0.30, 0.70), bv=0.01, gl=0.2, sh=0.4)
    arch_windows(cv, x0 + 0.02, x1 - 0.02, 0.40, 0.66, 7 if ICON else 11, '#5a4a3a', w=0.62)
    for x in np.linspace(x0 + 0.04, x1 - 0.04, 6 if ICON else 9):                       # chhatris
        S(cv, rect(x - 0.025, 0.24, x + 0.025, 0.31), lime, bv=0.004, sh=0.25)
        S(cv, ell(x, 0.24, 0.03, 0.035) * band(-9, 0.245), rgrad(x - 0.01, 0.22, 0.04, '#fff6dc', gold), bv=0.008, gl=0.5, sh=0.25)
    S(cv, rect(x0, 0.29, x1, 0.31), gold, bv=0.003, sh=0.2)
    # the Rumi-style gateway in front: a tall pointed arch under a crown with two carved fish
    g = sub(union(rect(0.30, 0.50, 0.70, 0.92), poly([(0.30, 0.50), (0.36, 0.40), (0.64, 0.40), (0.70, 0.50)])),
            union(rect(0.42, 0.66, 0.58, 0.93), poly([(0.42, 0.66), (0.50, 0.54), (0.58, 0.66)])))
    S(cv, g, vgrad(lighten(lime, 0.06), darken(lime, 0.2), 0.40, 0.92), bv=0.012, gl=0.3, sh=0.45)
    D(cv, union(rect(0.42, 0.66, 0.58, 0.93), poly([(0.42, 0.66), (0.50, 0.54), (0.58, 0.66)])), '#3a2a20', depth=-1)
    for k in (-1, 1):                                                                 # the pair of fish (the Nawabs' emblem)
        fish(cv, 0.50 + k * 0.08, 0.46, 0.12, col=gold, belly='#fff0c0', d=-k)
    S(cv, ell(0.50, 0.40, 0.04, 0.035) * band(-9, 0.405), gold, bv=0.006, gl=0.6, sh=0.2)


@building('renaissance', 'town', tod='day')
def hz_friendly_society_hall(cv):
    brick, stone, crim = '#a84a34', '#e8dcc0', '#9a1e2a'
    S(cv, rect(0.14, 0.34, 0.86, 0.88), vgrad(lighten(brick, 0.06), darken(brick, 0.2), 0.34, 0.88), bv=0.01, gl=0.15, sh=0.45)
    cv.over(darken(brick, 0.35), lines([((0.14, y), (0.86, y)) for y in np.arange(0.36, 0.88, 0.022)], mw(0.005, 0.002)) * rect(0.14, 0.34, 0.86, 0.88) * 0.35)
    S(cv, poly([(0.10, 0.35), (0.50, 0.16), (0.90, 0.35)]), stone, bv=0.01, gl=0.3, sh=0.35)
    D(cv, poly([(0.20, 0.33), (0.50, 0.20), (0.80, 0.33)]), darken(stone, 0.08))
    for x in (0.16, 0.84):
        D(cv, rect(x - 0.02, 0.35, x + 0.02, 0.88), stone)
    for x in (0.26, 0.74):
        D(cv, union(rect(x - 0.05, 0.50, x + 0.05, 0.72), ell(x, 0.50, 0.05)), '#2a3040', depth=-1)
    D(cv, union(rect(0.43, 0.66, 0.57, 0.88), ell(0.50, 0.66, 0.07)), '#3a2418', depth=-1)
    # the painted sign over the door: two clasped hands on crimson
    S(cv, rrect(0.36, 0.44, 0.64, 0.58, 0.02), crim, bv=0.008, gl=0.3, sh=0.35)
    S(cv, ring(0.50, 0.51, 0.13, 0.06, mw(0.008, 0.003)) * rrect(0.36, 0.44, 0.64, 0.58, 0.02), GOLD, bv=0.002, sh=0)
    for k in (-1, 1):
        S(cv, taper([(0.50 + k * 0.12, 0.53), (0.50 + k * 0.03, 0.51)], 0.035, 0.03), '#f4e8d0', bv=0.006, gl=0.3, sh=0.15)
    S(cv, union(ell(0.50, 0.51, 0.035, 0.025), ell(0.515, 0.497, 0.012, 0.009)), SKINS[1], bv=0.006, gl=0.3, sh=0.15)


@building('industrial', 'city', tod='dusk')
def hz_settlement_house(cv):
    brick = '#5a3428'
    S(cv, rect(0.18, 0.08, 0.82, 0.86), vgrad(lighten(brick, 0.06), darken(brick, 0.2), 0.08, 0.86), bv=0.01, gl=0.15, sh=0.45)
    S(cv, rect(0.16, 0.06, 0.84, 0.10), darken(brick, 0.2), bv=0.004, sh=0.3)
    for r, y in enumerate((0.14, 0.30, 0.46)):
        for x in (0.26, 0.44, 0.62):
            m = rect(x, y, x + 0.12, y + 0.11)
            D(cv, m, '#ffd078', depth=-1)
            cv.glow(m, '#ffb848', 0.02, 0.5)
            D(cv, rect(x + 0.058, y, x + 0.062, y + 0.11), darken(brick, 0.2))
    # the stoop with a small sign and children going in at the lit door
    S(cv, union(*[rect(0.38 - 0.03 * i, 0.80 + 0.03 * i, 0.62 + 0.03 * i, 0.83 + 0.03 * i) for i in range(3)]), '#8a8a8a', bv=0.004, sh=0.3)
    D(cv, union(rect(0.42, 0.62, 0.58, 0.80), ell(0.50, 0.62, 0.08, 0.04)), '#ffd890', depth=-1)
    cv.glow(rect(0.42, 0.60, 0.58, 0.80), '#ffb848', 0.03, 0.6)
    S(cv, rect(0.40, 0.56, 0.60, 0.60), '#3a5a8a', bv=0.004, gl=0.3, sh=0.2)
    for i, (x, c) in enumerate(((0.47, '#c84a3a'), (0.55, '#3a7ac8'), (0.66, '#e8b83a'))):
        figure(cv, x, 0.84 + 0.03 * (i == 2), 0.18, d=-1 if i < 2 else -1, pose='walk', coat=c, legs='#2a2a30', hat='cap' if i == 1 else 'hair', skin=SKINS[i % 3])


def _hull_house_splash(cv):
    """splash: crowded tenements around; mothers bring children to the kindergarten door, men in caps go to an evening
    class, a woman in a high-collared dress talks with neighbours on the steps"""
    for x in (-0.22, -0.12, 1.06, 1.18):
        house(cv, x, 0.86, 0.10, 0.36 + 0.06 * ((x * 10) % 2), wall='#6a5a52', roof='flat', windows='rows', door=False, lit=True)
    for i, (x, robe) in enumerate(((-0.04, '#6a3a3a'), (0.02, None))):
        figure(cv, x, 0.96, 0.17 if robe else 0.11, d=1, pose='walk', coat=robe or '#3a6aa8', robe=robe, legs='#2a2a30', hat='coif' if robe else 'hair', skin=SKINS[i])
    for i, x in enumerate((0.96, 1.02)):
        figure(cv, x, 0.96, 0.17, d=-1, pose='walk', coat='#3a3a3a', legs='#2a2a30', hat='cap', skin=SKINS[i + 1])


@wonder('industrial', 'city', tod='dusk', people='none', splash=_hull_house_splash)
def hz_hull_house(cv):
    brick, trim = '#a84a34', '#f4f0e6'
    if ICON:
        for x in (0.10, 0.90):
            K.tree(cv, x, 0.86, 0.34, kind='round', leaf='#3a7a3a')
    S(cv, rect(0.20, 0.24, 0.80, 0.86), vgrad(lighten(brick, 0.06), darken(brick, 0.2), 0.24, 0.86), bv=0.01, gl=0.15, sh=0.45)
    S(cv, poly([(0.16, 0.25), (0.50, 0.16), (0.84, 0.25)]), '#4a4a52', bv=0.008, sh=0.3)
    S(cv, rect(0.16, 0.235, 0.84, 0.26), trim, bv=0.004, sh=0.3)
    for x in (0.27, 0.43, 0.57, 0.73):                                                # tall Italianate windows with white hoods
        for y in (0.30, 0.50):
            D(cv, union(rect(x - 0.035, y + 0.02, x + 0.035, y + 0.14), ell(x, y + 0.02, 0.035, 0.02)), '#ffd078' if (x + y) % 0.3 < 0.15 else '#2a3040', depth=-1)
            D(cv, arc(x, y + 0.02, 0.045, 0.03, 180, 360, mw(0.012, 0.005)), trim)
    # the white-columned porch
    S(cv, rect(0.22, 0.66, 0.78, 0.69), trim, bv=0.006, gl=0.3, sh=0.35)
    for x in np.linspace(0.25, 0.75, 6):
        S(cv, rect(x - 0.012, 0.69, x + 0.012, 0.86), trim, bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.20, 0.86, 0.80, 0.90), '#c8c4bc', bv=0.004, sh=0.3)
    D(cv, rect(0.46, 0.72, 0.54, 0.86), '#3a2418', depth=-1)


@building('atomic', 'city', tod='day')
def hz_social_security_office(cv):
    green = '#3a7a5a'
    S(cv, rect(xl(0.1), 0.06, xr(0.1), 0.88), vgrad('#e2e4e0', '#b8bab4', 0.06, 0.88), bv=0.006, sh=0, ol=0.3)
    S(cv, rect(0.04, 0.10, 0.96, 0.22), green, bv=0.008, gl=0.3, sh=0.3)
    # the long counter behind glass, three clerks' windows
    S(cv, rect(0.04, 0.26, 0.96, 0.62), '#9ab8c0', bv=0.008, gl=0.8, sh=0.2, ol=0.5)
    for x in (0.16, 0.50, 0.84):
        busts(cv, [x], 0.58, 0.16, ['#4a5a7a'], hats=('hair',))
    cv.over('#ffffff', lines([((x, 0.26), (x, 0.62)) for x in (0.33, 0.67)], mw(0.012, 0.005)) * 0.8)
    S(cv, rect(0.02, 0.60, 0.98, 0.66), green, bv=0.006, gl=0.4, sh=0.35)
    # a ticket machine at the left, a short queue
    S(cv, rrect(0.04, 0.58, 0.14, 0.90, 0.015), '#d84a3a', bv=0.01, gl=0.5, sh=0.4)
    D(cv, rect(0.06, 0.62, 0.12, 0.66), '#2a2a30')
    S(cv, rect(0.07, 0.68, 0.11, 0.72), '#f4f2ea', bv=0.002, sh=0.1)
    for i, (x, c) in enumerate(((0.36, '#5a4a6a'), (0.52, '#8a6a3a'), (0.68, '#3a5a7a'))):
        figure(cv, x, 0.94, 0.36 - 0.02 * i, d=1, pose='stand', coat=c, legs='#2a2a30', hat='bowler' if i == 1 else 'hair', skin=SKINS[i * 2 % 5])


def _beveridge_room(cv):
    """splash (painted over the whole picture): the plain wartime committee room - taped windows, officials taking
    notes, the white-haired economist standing at the long table; a sandbagged street and a bus with shaded lamps outside"""
    cv.fill(vgrad('#8a8478', '#5a564e', 0.0, 0.70))
    cv.over(vgrad('#6a5a48', '#3a3024', 0.70, 1.0), band(0.70, 1.02))
    for x in (-0.12, 1.10):                                                             # windows with taped crosses
        win = rect(x - 0.10, 0.14, x + 0.10, 0.56)
        cv.over(vgrad('#c8ccd0', '#9aa0a6', 0.14, 0.56), win)
        S(cv, rect(x - 0.10, 0.46, x + 0.10, 0.56), '#a89a7a', bv=0.004, sh=0.1)          # sandbags in the street
        cv.over('#e8dcb0', lines([((x - 0.10, 0.14), (x + 0.10, 0.56)), ((x + 0.10, 0.14), (x - 0.10, 0.56))], 0.006) * win * 0.9)
        cv.over('#4a3a2a', lines([((x - 0.10, 0.35), (x + 0.10, 0.35)), ((x, 0.14), (x, 0.56))], 0.008) * win)
    S(cv, rrect(1.02, 0.38, 1.20, 0.46, 0.01), '#8a2a24', bv=0.006, sh=0.2)              # the bus passing outside
    glowdot(cv, 1.19, 0.44, 0.005, '#ffd070', 0.4)
    S(cv, rect(0.04, 0.70, 0.96, 0.76), '#5a3a22', bv=0.008, gl=0.3, sh=0.4)            # the long table
    for i, (x, h) in enumerate(((0.12, 0.04), (0.30, 0.03), (0.70, 0.05), (0.86, 0.02))):
        S(cv, rect(x - 0.05, 0.70 - h, x + 0.05, 0.70), '#f2eee2', bv=0.003, sh=0.2)
    S(cv, rect(0.42, 0.66, 0.58, 0.70), '#8a8e94', bv=0.004, gl=0.3, sh=0.3)            # the grey report
    S(cv, rect(0.80, 0.50, 0.82, 0.70), '#2a2a2a', bv=0.003, sh=0.2)                     # the desk lamp
    S(cv, poly([(0.76, 0.50), (0.86, 0.50), (0.84, 0.46), (0.78, 0.46)]), '#2a4a3a', bv=0.004, sh=0.2)
    cv.add('#ffd890', blur(ell(0.81, 0.62, 0.2, 0.12), 0.05) * 0.4)
    figure(cv, 0.50, 0.92, 0.50, d=1, pose='point', coat='#1e1e24', legs='#1e1e24', hat='hair', hatc='#f2f0ea', skin=SKINS[0])
    busts(cv, [0.18, 0.32, 0.68, 0.84], 0.98, 0.20, ['#3a3a40', '#4a4a50', '#2a2a30', '#5a5048'], hats=('hair',))


@wonder('atomic', 'interior', national=True, people='none', splash=None)
def hz_capstone_alms(cv):
    if not ICON:
        _beveridge_room(cv)
        return
    oak = '#6a4428'
    cv.fill(vgrad('#8a8478', '#4a463e', 0.0, 1.0))
    S(cv, poly([(-0.02, 0.50), (1.02, 0.44), (1.02, 1.02), (-0.02, 1.02)]), vgrad(lighten(oak, 0.1), darken(oak, 0.2), 0.44, 1.0), bv=0.01, gl=0.3, sh=0.3)
    # the thick grey government report: plain cover, the page block at its edge
    S(cv, poly([(0.14, 0.62), (0.66, 0.54), (0.84, 0.66), (0.30, 0.76)]), '#5a5e66', bv=0.006, sh=0.5)          # back cover
    S(cv, poly([(0.14, 0.53), (0.30, 0.65), (0.30, 0.74), (0.14, 0.62)]), '#f2eee2', bv=0.004, sh=0)
    S(cv, poly([(0.30, 0.65), (0.84, 0.56), (0.84, 0.65), (0.30, 0.74)]), '#e8e4d8', bv=0.004, sh=0)
    cv.over('#a8a294', lines([((0.30, y), (0.84, y - 0.09)) for y in (0.675, 0.695, 0.715)], mw(0.004, 0.0015)) * 0.6)
    S(cv, poly([(0.13, 0.52), (0.66, 0.44), (0.85, 0.56), (0.30, 0.65)]), vgrad('#8a8e96', '#5a5e66', 0.44, 0.65), bv=0.012, gl=0.4, sh=0.2)
    cv.over('#3a3e46', lines([((0.32, 0.53), (0.62, 0.48)), ((0.36, 0.555), (0.54, 0.525))], mw(0.01, 0.004)) * 0.8)
    # the round spectacles beside it
    for x in (0.60, 0.74):
        S(cv, ring(x, 0.80, 0.06, 0.045, mw(0.014, 0.006)), '#2a2a2e', bv=0.004, gl=0.6, sh=0.35)
        cv.add('#ffffff', ell(x - 0.015, 0.79, 0.03, 0.02) * 0.2)
    S(cv, arc(0.67, 0.80, 0.02, 0.02, 180, 360, mw(0.01, 0.004)), '#2a2a2e', bv=0.003, sh=0.2)
    S(cv, line([(0.54, 0.79), (0.40, 0.84)], mw(0.01, 0.004)), '#2a2a2e', bv=0.003, sh=0.2)
    S(cv, line([(0.20, 0.84), (0.22, 0.94)], mw(0.016, 0.006)), '#1e2a5a', bv=0.004, gl=0.6, sh=0.3)    # an ink pen


@building('transhuman', 'habitat')
def hz_common_provision_office(cv):
    # a curved white counter; behind it a row of small labelled tanks of water and air, a green tick light
    S(cv, rect(xl(0.1), -0.1, xr(0.1), 0.62), vgrad('#e8eef0', '#b8c4c8', 0.0, 0.62), bv=0.006, sh=0, ol=0.3)
    for i, x in enumerate(np.linspace(0.14, 0.86, 6)):
        c = '#4aa8e8' if i % 2 == 0 else '#c8d8e0'
        S(cv, union(rect(x - 0.045, 0.22, x + 0.045, 0.52), ell(x, 0.22, 0.045, 0.02)), hgrad(lighten(c, 0.2), darken(c, 0.25), x - 0.045, x + 0.045), bv=0.016, gl=0.8, sh=0.35)
        D(cv, rect(x - 0.03, 0.34, x + 0.03, 0.40), '#ffffff')
        D(cv, rect(x - 0.02, 0.36, x + 0.02, 0.38), '#4a9a5a' if i % 2 else '#3a6aa8')
    S(cv, ell(0.86, 0.12, 0.05), '#4ad870', bv=0.01, gl=0.7, sh=0.2)
    cv.glow(ell(0.86, 0.12, 0.05), '#6aff8a', 0.05, 0.8)
    cv.over('#ffffff', line([(0.835, 0.12), (0.855, 0.145), (0.89, 0.095)], mw(0.014, 0.006)))
    S(cv, union(ell(0.50, 0.66, 0.56, 0.08), rect(-0.06, 0.66, 1.06, 0.84)), vgrad('#ffffff', '#c8d0d4', 0.58, 0.84), bv=0.02, gl=0.6, sh=0.45)
    D(cv, rect(-0.06, 0.70, 1.06, 0.72), '#4aa86a')
    figure(cv, 0.30, 0.98, 0.26, d=1, pose='offer', coat='#4a8a5a', legs='#3a3a4a', hat='hair', skin=SKINS[2])


@building('transhuman', 'space')
def hz_life_support_audit_office(cv):
    # a curved habitat corridor: a wall of slim glowing gauges along it, one inspector with a tablet
    cv.fill(vgrad('#1a2430', '#2a3644', 0.0, 1.0))
    S(cv, poly([(xl(0.1), 0.84), (0.40, 0.80), (0.80, 0.72), (xr(0.1), 0.66), (xr(0.1), 1.02), (xl(0.1), 1.02)]), vgrad('#5a6a7a', '#2a3440', 0.66, 1.0), bv=0.0, sh=0, ol=0.3)
    for i, x in enumerate(np.linspace(0.06, 0.92, 9)):
        top = 0.10 + 0.03 * (i / 8)
        bot = 0.78 - 0.10 * (i / 8)
        w = 0.035 - 0.012 * (i / 8)
        S(cv, rrect(x - w, top, x + w, bot, 0.01), '#2a3a48', bv=0.006, gl=0.5, sh=0.2)
        lvl = top + (bot - top) * (0.25 + 0.5 * ((i * 37) % 10) / 10)
        cv.over(vgrad('#7af0ff', '#2a8ab0', lvl, bot), rect(x - w * 0.6, lvl, x + w * 0.6, bot - 0.01))
        cv.glow(rect(x - w * 0.6, lvl, x + w * 0.6, bot - 0.01), '#4ad8ff', 0.02, 0.4)
        D(cv, rect(x - w * 0.8, lvl - 0.004, x + w * 0.8, lvl + 0.004), '#ffffff')
    figure(cv, 0.62, 0.95, 0.46, d=-1, pose='hold', coat='#e8ecf0', legs='#5a6470', hat='hair', hatc='#2a1e16', skin=SKINS[1], weapon_='tablet')


if __name__ == '__main__':
    run('icons_r11_ra', ICONS, 'r11_ra', procs=4)
