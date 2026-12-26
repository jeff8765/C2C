"""Horizons round 6 "Atlas" - painter landb: the discovery paintings (720 x 480 `splash`, no frame) and the buttons
(64 px `icon`, jade frame) of fourteen natural wonders of the Earth (batch AN), ONE scene function per wonder:

    Richat Structure, Dallol, Sossusvlei (Deadvlei), Avenue of the Baobabs, Zhangjiajie pillars, Zhangye Danxia,
    Mount Kailash, Ha Long Bay, Chocolate Hills, Heaven Lake (Paektu), Bungle Bungle, Twelve Apostles,
    Mount Erebus, Great Blue Hole.

Every painting keeps the wonder inside the central square (x 0..1) - the tools cut that square out for the event
picture - and puts only sky, setting and foreground into the side strips.  Each has its own light and palette:
orbital noon (Richat), hazy dawn (Dallol), cobalt early morning (Deadvlei), orange-pink sunset (baobabs), pearly
morning mist (Zhangjiajie), golden evening (Danxia), high deep-blue noon (Kailash), soft pearl haze (Ha Long),
bright tropical noon (Chocolate Hills), clear cold morning (Heaven Lake), late afternoon blaze (Bungle Bungle),
gold-and-violet sunset (Twelve Apostles), low polar sun (Erebus), turquoise midday (Great Blue Hole).
The icon branch (MODE == 'icon') of a scene re-frames the same place as the bolder emblem the button brief asks for.

Render:   PAINT_MODE=splash python build_art.py render <ids>     (and PAINT_MODE=icon)
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from paint import *
import paint as _P
# ==================================================== land with real light, for the landscapes of painter g (December 2026)
import math
import numpy as np
import cv2
import kit_scenery as KS
import kit_people as KP


def g3_s(cv, m, col, bv=0.008, gl=0.15, sh=0.25, ol=0.5, ow=0.005, grad=0.12):
    """a solid piece"""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=sh, outline=ol, ow=ow, grad=grad)


def g3_diff(a, b):
    """largest difference of the three colours, per pixel"""
    r, g, c = cv2.split(cv2.absdiff(a, b))
    return cv2.max(cv2.max(r, g), c)


def g3_new(a, keep):
    """1 where something was painted over keep; a mere shadow (all colours darker by the same share) does not count"""
    d = g3_diff(a, keep) > 0.025
    r, g, c = cv2.split((a + 0.03) / (keep + 0.03))
    hi, lo = cv2.max(cv2.max(r, g), c), cv2.min(cv2.min(r, g), c)
    d = d & ~((hi < 0.995) & (lo > 0.45) & (hi - lo < 0.05))
    return cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0


def g3_table(hf, f, eye, cx, z0, z1, fine=1.0):
    """hf evaluated once on a grid that is as fine as the picture (gx / gz across, 1 / gz down); returns a fast function of the same kind"""
    um = max(XMAX - cx, cx - XMIN) / f + 0.26
    q0, q1 = 0.8 / z1, 1.25 / z0
    nu, nt = int(2 * um * f * U * fine), int(min(2600, max(700, 1.9 * (q1 - q0) * f * eye * U * fine)))
    q = np.linspace(q0, q1, nt, dtype=np.float32)[:, None]
    gz = np.broadcast_to(1 / q, (nt, nu))
    T = np.ascontiguousarray(hf((np.linspace(-um, um, nu, dtype=np.float32)[None] * gz).astype(np.float32), gz), np.float32)

    def g(gx, gz):
        q = 1 / np.maximum(gz, 1e-3)
        x = ((gx * q + um) * ((nu - 1) / (2 * um))).astype(np.float32)
        y = ((q - q0) * ((nt - 1) / (q1 - q0))).astype(np.float32)
        return cv2.remap(T, np.ascontiguousarray(x), np.ascontiguousarray(np.broadcast_to(y, x.shape)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return g


class G3(object):
    """Land seen by a camera.  hf(gx, gz) = height of the ground at gx (to the right) and gz (away from the viewer), for arrays.
    In the picture x = cx + f gx / gz and y = yh + f (eye - h) / gz.  For every pixel: gx, gz, h, normal, sunlight, cast shadow, openness."""

    def __init__(s, hf, yh, eye, f=1.0, cx=0.5, z0=1.0, z1=60.0, n=1100, sun=(-0.80, 0.42, 0.25), reach=3.0, steps=24, soft=0.10, ao=0.35, fine=1.0):
        hf = g3_table(hf, f, eye, cx, z0, z1, fine)
        s.hf, s.yh, s.eye, s.f, s.cx = hf, yh, eye, f, cx
        L = np.array(sun, np.float64)
        s.L = L = [float(q) for q in L / np.linalg.norm(L)]
        n = n if MODE != 'icon' else n // 2
        a = np.linspace(0, 1, n)
        zs = np.unique(np.concatenate([1 / ((1 - a) / z0 + a / z1), z0 * (z1 / z0) ** a])).astype(np.float32)
        X = (XN[:1] - cx) * zs[:, None] / f
        hh = np.asarray(hf(X, np.broadcast_to(zs[:, None], X.shape)), np.float32)
        ys = (yh + f * (eye - hh) / zs[:, None]).astype(np.float32)
        top = -np.minimum.accumulate(ys, 0).T.copy()
        rows = -YN[:, 0]
        k = np.stack([np.searchsorted(top[c], rows) for c in range(W)], 1)
        s.land = k < len(zs)                                           # the first sample along the line of sight that hides the pixel
        k, c = np.clip(k, 1, len(zs) - 1), np.arange(W)[None]
        y0, y1 = ys[k - 1, c], ys[k, c]
        t = np.clip((y0 - YN) / np.maximum(y0 - y1, 1e-6), 0, 1)
        s.gz = (zs[k - 1] + t * (zs[k] - zs[k - 1])).astype(np.float32)
        s.gx = ((XN - cx) * s.gz / f).astype(np.float32)
        s.h = (hh[k - 1, c] + t * (hh[k, c] - hh[k - 1, c])).astype(np.float32)
        s.z = np.where(s.land, s.gz, 1e6).astype(np.float32)           # distance of what stands there, for things that are put into the land
        s.m = blur(s.land.astype(np.float32), 0.0007)
        s.r0 = r0 = int(np.argmax(s.land.any(1)))

        def full(q, v=0.0):
            o = np.full((H, W), v, np.float32)
            o[r0:] = q if q.shape == (H - r0, W) else cv2.resize(q.astype(np.float32), (W, H - r0), interpolation=cv2.INTER_LINEAR)
            return o
        gx, gz, h = s.gx[r0:], s.gz[r0:], s.h[r0:]
        e = 0.003 + 1.2 * gz / (f * U)
        hx = (hf(gx + e, gz) - hf(gx - e, gz)) / (2 * e)
        hz = (hf(gx, gz + e) - hf(gx, gz - e)) / (2 * e)
        q = 1 / np.sqrt(1 + hx * hx + hz * hz)
        s.nx, s.ny, s.nz = full(-hx * q), full(q, 1.0), full(-hz * q)
        s.dif = np.clip(s.nx * L[0] + s.ny * L[1] + s.nz * L[2], 0, 1)
        gx, gz, h = gx[::2, ::2], gz[::2, ::2], h[::2, ::2]
        occ = np.zeros_like(h)
        for j in range(steps if MODE != 'icon' else steps // 2):       # shadows thrown by hills, banks, walls
            d = reach * ((j + 1.0) / (steps if MODE != 'icon' else steps // 2)) ** 1.7
            occ = np.maximum(occ, (hf(gx + L[0] * d, gz + L[2] * d) - h - L[1] * d) / (soft * d + 0.004 + 0.0012 * gz))
        s.sh = full(1 - KS.step(0, 1, occ), 1.0)
        o = np.zeros_like(h)
        for r, k in ((ao, 1.0), (ao * 0.35, 0.8)):
            for j in range(6):
                o += k * np.clip((hf(gx + r * math.cos(j * 1.0472), gz + r * math.sin(j * 1.0472)) - h) / r, 0, 1.2)
        s.ao = full(1 / (1 + 0.26 * o), 1.0)

    def p(s, gx, h, gz):
        """a point of the land in the picture"""
        return (s.cx + s.f * gx / gz, s.yh + s.f * (s.eye - h) / gz)

    def pp(s, pts, soft=0.6):
        """mask of a polygon through points (gx, h, gz)"""
        return poly([s.p(*q) for q in pts], soft)

    def at(s, a, gx, gz):
        """value of the picture a (H x W) where the ground point lies"""
        x, y = s.p(gx, float(s.hf(np.float32([[gx]]), np.float32([[gz]]))[0, 0]), gz)
        return a[int(np.clip(y * U, 0, H - 1)), int(np.clip(X0 + x * U, 0, W - 1))]

    def lit(s, alb, sun='#ffe6b8', sky='#9db8dc', ks=1.0, ka=0.62):
        """colours of the ground in this light"""
        return np.clip(np.asarray(alb, np.float32) * ((ka * s.ao * (0.5 + 0.5 * s.ny))[..., None] * C(sky) + (ks * s.dif * s.sh)[..., None] * C(sun)), 0, 1)

    def fog(s, dist, p=1.0):
        """how much of the air colour lies over the ground"""
        return 1 - np.exp(-(s.gz / dist) ** p)

    def put(s, cv, col, m=None):
        cv.over(np.clip(np.asarray(col, np.float32), 0, 1), s.m if m is None else s.m * m)

    def stand(s, cv, gz, draw):
        """draw() paints something that stands at the distance gz: what is nearer covers it"""
        keep = cv.img.copy()
        draw()
        np.clip(cv.img, 0, 1, out=cv.img)
        near = s.z < gz - 0.02
        if near.any():
            cv.over(keep, blur(near.astype(np.float32), 0.0006))
        new = g3_new(cv.img, keep)
        s.z = np.where(new & (s.z > gz), np.float32(gz), s.z)

    def mirror(s, cv, water, level=0.0):
        """what calm water shows: everything that is painted, turned over at the water line of its own distance"""
        r = np.rint((2 * (s.yh + s.f * (s.eye - level) / s.z) - YN) * (U - 1)).astype(np.int32)
        rr, cc = np.nonzero((r >= 0) & (r < H) & (np.asarray(water) < 0.5))
        o = np.argsort(-s.z[rr, cc], kind='stable')
        rr, cc = rr[o], cc[o]
        buf, have = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
        buf[r[rr, cc], cc] = cv.img[rr, cc]
        have[r[rr, cc], cc] = 1
        # below the mirrored upper edge of the picture the sky goes on: the last rows are drawn on downwards
        up = s.z[rr, cc] > 1e5
        got = np.zeros((H, W), bool)
        got[r[rr[up], cc[up]], cc[up]] = True
        last = np.where(got.any(0), H - 1 - np.argmax(got[::-1], 0), -1)
        ok = last >= 0
        if ok.any():
            tail = np.zeros((W, 3), np.float32)
            for j in range(6):
                tail += buf[np.clip(last - j, 0, H - 1), np.arange(W)] / 6.0
            tail = np.stack([np.interp(np.arange(W), np.nonzero(ok)[0], tail[ok, j]) for j in range(3)], -1).astype(np.float32)
            tail = cv2.GaussianBlur(tail[None], (0, 0), 0.02 * U, sigmaY=0.01, borderType=cv2.BORDER_REPLICATE)[0]
            low = np.interp(np.arange(W), np.nonzero(ok)[0], last[ok])
            under = (np.arange(H)[:, None] > low[None]) & (have < 0.5)
            buf = np.where(under[..., None], tail[None], buf)
            have = np.where(under, np.float32(1), have)
        out, left = buf.copy(), have < 0.5
        for g in (1.2, 4.0, 14.0, 60.0):
            g = g * U / 960.0
            a, b = blur(have, g / U), np.stack([blur(buf[..., j], g / U) for j in range(3)], -1)
            k = left & (a > 0.04)
            out[k] = b[k] / a[k][:, None]
            left &= ~k
        return out

    def free(s):
        """1 where the land or the water itself is seen, 0 where something stands in front of it"""
        return blur((s.z > s.gz - 0.03).astype(np.float32), 0.0005)

    def water(s, cv, m, deep, level=0.0, amp=1.0, near=0.34, far=0.90, big=1.0, glint=0.0, gcol='#ffffff', dim=0.94):
        """calm or rippled water in the mask m at the height level; deep = its own colour; reflections of everything painted before"""
        m = m * s.free()                                               # what stands in the water stays, and is mirrored
        ref = s.mirror(cv, m, level)
        gz = (s.f * (s.eye - level) / np.maximum(YN - s.yh, 2e-3)).astype(np.float32)
        gx = ((XN - s.cx) * gz / s.f).astype(np.float32)
        w, w2 = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        for k0, seed, per, a in ((7, 41, 6.0, 0.60), (13, 42, 5.0, 0.55), (24, 44, 4.0, 0.45), (24, 45, 1.7, 0.35)):
            per = per * big
            rows = per / k0 * s.f * (s.eye - level) / (gz * gz) * U     # rows of pixels per wave; too few: it melts into a calm surface
            k = a * KS.step(1.6, 6.0, rows)
            q = KS.samp(KS.waves_tile(k0, seed), gx / per + 0.31 * seed, gz / per + 0.17 * seed)
            w += k * q
            w2 += k * KS.samp(KS.waves_tile(k0, seed), gx / per + 0.31 * seed + 0.45, gz / per + 0.17 * seed + 0.27)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ref = cv2.remap(ref, xx + 0.0035 * amp * U * w2, yy + 0.0105 * amp * U * w, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k = far + (near - far) * np.clip((YN - s.yh) / s.f / 0.75, 0, 1) ** 0.6
        k = np.clip(k + 0.10 * amp * np.clip(w, -1.5, 1.5), 0, 1)[..., None]
        d = deep if isinstance(deep, np.ndarray) and deep.ndim == 3 else C(deep)
        c = d * (1 + 0.10 * amp * np.clip(w2, -2, 2))[..., None] * (1 - k) + ref * dim * k
        cv.over(np.clip(c, 0, 1).astype(np.float32), m)
        if glint:
            cv.add(gcol, KS.step(0.9, 2.0, w + 0.4 * w2) * m * glint)
        return w


_G3T = {}


def g3_canopy(seed=5, cells=50, n=1024, r0=0.55, r1=0.95):
    """seamless tile of a forest from above: (height 0..1 of the crowns, a tone 0..1 for each tree)"""
    if seed not in _G3T:
        rg = np.random.default_rng(seed)
        hgt, tone, s = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32), n / float(cells)
        for j in range(cells):
            for i in range(cells):
                q = rg.random(5)
                x, y, r = (i + 0.5 + 0.8 * (q[0] - 0.5)) * s, (j + 0.5 + 0.8 * (q[1] - 0.5)) * s, s * (r0 + (r1 - r0) * q[2])
                xs, ys = np.arange(int(x - r), int(x + r) + 2), np.arange(int(y - r), int(y + r) + 2)
                d2 = ((xs[None] - x) ** 2 + (ys[:, None] - y) ** 2) / (r * r)
                v = np.where(d2 < 1, np.sqrt(np.clip(1 - d2, 0, 1)) * 0.55 + 0.15 + 0.30 * q[3], 0).astype(np.float32)
                ix = np.ix_(ys % n, xs % n)
                up = v > hgt[ix]
                hgt[ix] = np.where(up, v, hgt[ix])
                tone[ix] = np.where(up, np.float32(q[4]), tone[ix])
        _G3T[seed] = (hgt, tone)
    return _G3T[seed]


def g3_mask_box(m, a=0.05):
    ys, xs = np.nonzero(m > a)
    return (ys.min(), ys.max(), xs.min(), xs.max()) if len(ys) else None


def g3_palm(cv, x, base, h, lean=0.10, seed=0, leaf='#5a9a38', trunk='#9a7c58', nf=17, size=0.46, nuts=True, dim=0.0, light=1.0):
    """A coconut palm with feathered fronds: h = height of the stem; the light comes from the upper left."""
    rg = np.random.default_rng(1000 + seed)
    tx, ty = x + lean * h, base - h
    D_ = lambda c: darken(c, dim) if dim else C(c)
    stem = [(x, base), (x + lean * h * 0.20, base - 0.36 * h), (x + lean * h * 0.58, base - 0.72 * h), (tx, ty)]
    m = KP.tube(stem, [h * 0.052, h * 0.034, h * 0.028, h * 0.024], bend=0.25)
    leaf = C(leaf)
    L = h * size
    fr = []
    for j in range(nf):
        az = 2 * math.pi * (j + 0.6 * rg.random()) / nf * 2.618                      # round the stem
        el = math.radians(68 - 92 * ((j * 0.618 + 0.15 * rg.random()) % 1.0))         # young ones stand up, old ones hang
        fr.append((math.sin(az), math.cos(az), el, L * (0.86 + 0.28 * rg.random()), rg.random()))
    fr.sort(key=lambda q: q[0])                                                       # behind the stem first
    px = h * U
    n = int(np.clip(L * U / 5.0, 9, 46))
    fat = 0.0105 if MODE != 'icon' else 0.024

    def frond(sa, ca, el, l, rn):
        t = np.linspace(0.03, 1, n)
        fx = ca * math.cos(el) if abs(ca) > 0.12 else 0.12 * (1 if ca >= 0 else -1)
        dr = 0.62 + 0.25 * rn
        X = tx + l * t * fx
        Y = ty - l * (t * math.sin(el)) + l * dr * t ** 2.0 * (0.45 + 0.55 * math.cos(el)) - 0.10 * l * sa * t
        dx, dy = np.gradient(X), np.gradient(Y)
        a = np.arctan2(dy, dx)
        ll = l * 0.27 * np.sin(math.pi * (0.14 + 0.80 * t)) ** 0.7 * (0.75 + 0.5 * rg.random(n))
        shade = (0.62 if sa < -0.25 else 1.0) * (1 - 0.30 * max(0.0, ca) * 0.6)
        for side in (1, -1):                                                          # the leaflets that hang, then those that catch the light
            b = a + side * (1.05 - 0.45 * t) * (1 if fx > 0 else -1)
            ux, uy = np.cos(b), np.sin(b) + 0.42
            q = np.hypot(ux, uy)
            ux, uy = ux / q, uy / q
            up = np.clip(0.5 - 0.6 * uy + 0.25 * (-ux), 0, 1)
            c = leaf[None] * (0.42 + 0.85 * up * light)[:, None] * shade * (0.9 + 0.2 * rg.random((n, 1)))
            c = c * np.float32([1.0, 1.0, 1.0]) + np.float32([0.16, 0.12, 0.0]) * (up * light * 0.55)[:, None] * shade
            c = c * (1 - dim)
            KS.dabs(cv, X + ux * ll * 0.5, Y + uy * ll * 0.5, ll * 0.52, np.maximum(l * fat, 0.0011), np.arctan2(uy, ux), np.clip(c, 0, 1), 0.92)
        KS.dabs(cv, X, Y, l / n * 0.9, np.maximum(l * 0.007 * (1.2 - t), 0.0008), a, np.clip(lighten(leaf, 0.25) * shade * (1 - dim), 0, 1), 0.9)
    for q in fr:
        if q[0] < 0:
            frond(*q)
    cv.shape(m, D_(trunk), bevel=h * 0.012, gloss=0.08, shadow=0.12, outline=0.35, ow=0.004 if px > 150 else 0.002)
    if px > 110 and MODE != 'icon':
        for t in np.arange(0.03, 0.97, 0.030):
            i = min(2, int(t * 3))
            f_ = t * 3 - i
            qx, qy = stem[i][0] + (stem[i + 1][0] - stem[i][0]) * f_, stem[i][1] + (stem[i + 1][1] - stem[i][1]) * f_
            cv.mul(KP.tube([(qx - h * 0.024, qy - h * 0.004), (qx, qy + h * 0.003), (qx + h * 0.024, qy - h * 0.004)], [h * 0.003, h * 0.0055, h * 0.003]) * m, 0.34)
    if nuts:
        for a in range(5):
            cv.shape(ell(tx + h * 0.020 * math.cos(a * 1.9), ty + h * (0.022 + 0.010 * math.sin(a * 2.3)), h * 0.0155), D_('#8a7a2e' if a % 2 else '#7a5a2a'), bevel=h * 0.008, shadow=0.1, outline=0.3, ow=0.002)
    for q in fr:
        if q[0] >= 0:
            frond(*q)


def g3_fig(cv, x, base, s, d, J, top, **k):
    """KP.fig with the joints J in units of the height s: forward (along d) and up from the ground"""
    f = lambda q: (x + d * q[0] * s, base - q[1] * s)
    P = {'dir': d}
    for key, v in J.items():
        if key in ('l1d', 'l2d'):
            P[key] = v * d
        else:
            P[key] = [f(q) for q in v] if isinstance(v, list) else f(v)
    KP.fig(cv, P, s, top, **k)
    return P


def g3_buffalo(cv, x, base, u, d=1, col='#5a5458', graze=False, wet=None, horn='#c8bca0', seed=0):
    """A water buffalo from the side, u = length of the trunk; wet = height of the water line over its feet (it stands in a paddy)"""
    F = lambda a, b: (x + d * a * u, base - b * u)
    c = lambda t: vgrad(lighten(col, 0.20 - t), darken(col, 0.42 + t * 0.5), base - 0.92 * u, base - 0.10 * u)
    q = dict(gl=0.18, ol=0.5, ow=0.0045)
    for a, b in ((0.27, 0.30), (-0.25, -0.23)):                                       # the far legs
        g3_s(cv, KP.tube([F(a, 0.46), F(b, 0.24), F(b - 0.01, 0.03)], [0.15 * u, 0.090 * u, 0.080 * u]), darken(col, 0.45), bv=0.02 * u, sh=0.1, **q)
    if not graze:
        hx, hy = 0.0, 0.0
    else:
        hx, hy = 0.02, -0.30
    G = lambda a, b: F(a + hx, b + hy)
    g3_s(cv, KP.tube([G(0.66, 0.73), G(0.66, 0.86), G(0.56, 0.96), G(0.41, 0.96)], [0.060 * u, 0.055 * u, 0.040 * u, 0.012 * u], bend=0.3), darken(horn, 0.38), bv=0.012 * u, sh=0.1, **q)
    body = KP.curve_m([F(-0.53, 0.60), F(-0.49, 0.72), F(-0.36, 0.765), F(-0.14, 0.755), F(0.08, 0.80), F(0.26, 0.835), F(0.42, 0.79), F(0.52, 0.70), F(0.53, 0.52), F(0.42, 0.40),
                       F(0.18, 0.325), F(-0.08, 0.305), F(-0.30, 0.355), F(-0.44, 0.40), F(-0.53, 0.48)])
    neck = KP.curve_m([F(0.28, 0.82), F(0.45, 0.80), G(0.60, 0.755), G(0.60, 0.52), F(0.48, 0.44), F(0.34, 0.46)])
    g3_s(cv, union(body, neck), c(0.0), bv=0.055 * u, sh=0.3, **q)
    cv.mul(blur(KP.tube([F(0.30, 0.74), F(0.27, 0.58), F(0.33, 0.44)], [0.02 * u, 0.045 * u, 0.02 * u]), 0.014 * u) * body, 0.30)   # shoulder, ribs, hip bone
    cv.mul(blur(KP.tube([F(-0.28, 0.70), F(-0.33, 0.55), F(-0.27, 0.42)], [0.02 * u, 0.045 * u, 0.02 * u]), 0.014 * u) * body, 0.30)
    for a in (-0.08, 0.0, 0.08):
        cv.mul(blur(KP.tube([F(a, 0.66), F(a - 0.03, 0.46)], [0.02 * u, 0.02 * u]), 0.010 * u) * body, 0.12)
    cv.add('#cfd8e8', blur(KP.tube([F(-0.44, 0.715), F(-0.20, 0.725), F(0.08, 0.765), F(0.28, 0.80)], [0.02 * u, 0.04 * u, 0.04 * u, 0.02 * u]), 0.012 * u) * body * 0.30)     # light on the back
    for a, b in ((0.39, 0.41), (-0.39, -0.36)):
        g3_s(cv, KP.tube([F(a, 0.47), F(b, 0.25), F(b - 0.01, 0.045)], [0.18 * u, 0.098 * u, 0.086 * u]), c(0.05), bv=0.03 * u, sh=0.12, **q)
        g3_s(cv, KP.curve_m([F(b - 0.055, 0.055), F(b + 0.045, 0.055), F(b + 0.070, 0.0), F(b - 0.065, 0.0)], 3), '#2a2422', bv=0.01 * u, sh=0.1, **q)
    head_ = KP.curve_m([G(0.52, 0.76), G(0.63, 0.79), G(0.74, 0.73), G(0.86, 0.59), G(0.905, 0.52), G(0.895, 0.455), G(0.84, 0.425), G(0.75, 0.445), G(0.64, 0.50), G(0.53, 0.55)])
    g3_s(cv, head_, c(0.0), bv=0.045 * u, sh=0.25, **q)
    g3_s(cv, KP.curve_m([G(0.835, 0.585), G(0.905, 0.52), G(0.895, 0.455), G(0.835, 0.45), G(0.800, 0.51)], 4), darken(col, 0.42), bv=0.02 * u, sh=0.0, **q)      # muzzle
    cv.over('#0c0a0a', union(ell(*G(0.885, 0.525), 0.011 * u, 0.009 * u), ell(*G(0.685, 0.665), 0.017 * u, 0.015 * u)))
    cv.add('#ffffff', ell(*G(0.681, 0.671), 0.006 * u) * 0.8)
    g3_s(cv, KP.curve_m([G(0.545, 0.715), G(0.47, 0.735), G(0.385, 0.685), G(0.415, 0.625), G(0.50, 0.645)], 4), c(0.08), bv=0.016 * u, sh=0.2, **q)       # ear
    g3_s(cv, KP.tube([G(0.60, 0.745), G(0.585, 0.88), G(0.46, 0.965), G(0.30, 0.925)], [0.075 * u, 0.066 * u, 0.044 * u, 0.012 * u], bend=0.3), horn, bv=0.018 * u, sh=0.22, **q)
    t = KP.tube([F(-0.515, 0.66), F(-0.575, 0.50), F(-0.560, 0.30)], [0.040 * u, 0.026 * u, 0.020 * u])
    g3_s(cv, union(t, ell(*F(-0.560, 0.26), 0.026 * u, 0.055 * u)), darken(col, 0.30), bv=0.01 * u, sh=0.1, **q)
    return F


def g3_spline(xs, ys, n=900):
    """a smooth curve through points: (its value, its slope) as functions for arrays"""
    from scipy.interpolate import CubicSpline
    q = CubicSpline(xs, ys, bc_type='natural')
    t = np.linspace(xs[0], xs[-1], n)
    v, g = q(t), q(t, 1)
    return (lambda a: np.interp(a, t, v).astype(np.float32)), (lambda a: np.interp(a, t, g).astype(np.float32))


def g3_way(gx, gz, pts, n=16, signed=False):
    """distance to a curved way through the points (signed: positive on its right side), and how far along it (0..1)"""
    if gx.ndim == 2 and min(gx.shape) > 300 and gx.shape != (H, W):                    # a smooth table: every 4th point will do
        d, t = g3_way(gx[::4, ::4], gz[::4, ::4], pts, n, signed)
        yy, xx = np.mgrid[0:gx.shape[0], 0:gx.shape[1]].astype(np.float32) / 4
        return tuple(cv2.remap(q, xx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q in (d, t))
    from scipy.interpolate import CubicSpline
    P = np.array(pts, np.float64)
    a = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    Q = CubicSpline(a / a[-1], P)(np.linspace(0, 1, n + 1)).astype(np.float32)
    best, at, sg = np.full(gx.shape, 9999.0, np.float32), np.zeros(gx.shape, np.float32), np.ones(gx.shape, np.float32)
    for i in range(n):
        d = Q[i + 1] - Q[i]
        t = np.clip(((gx - Q[i, 0]) * d[0] + (gz - Q[i, 1]) * d[1]) / float(d @ d), 0, 1)
        e = (gx - Q[i, 0] - t * d[0]) ** 2 + (gz - Q[i, 1] - t * d[1]) ** 2
        up = e < best
        best, at = np.where(up, e, best), np.where(up, (i + t) / n, at)
        if signed:
            sg = np.where(up, np.where(d[0] * (gz - Q[i, 1]) - d[1] * (gx - Q[i, 0]) < 0, 1, -1), sg)
    return (np.sqrt(best) * sg).astype(np.float32), at.astype(np.float32)


def g3_stones(u, v, seed=1, jit=0.6, asp=1.0):
    """courses of blocks, one block = 1 x 1: (tone 0..1 of each block, distance to its joint); asp = its length / its height"""
    R = np.random.default_rng(seed).random(65536).astype(np.float32)
    i = np.floor(v).astype(np.int64)
    uu = u + 0.5 * (i % 2) + jit * (R[(i * 7919) % 65536] - 0.5)
    j = np.floor(uu).astype(np.int64)
    fu, fv = uu - j, v - i
    return R[(i * 73 + j * 1931 + 17) % 65536], np.minimum(np.minimum(fu, 1 - fu) * asp, np.minimum(fv, 1 - fv)).astype(np.float32)


def g3_crown(cv, clumps, leaf, seed, dark=0.55, light=0.30):
    """KS.crown for pale leaves too: there no colour may pass 1"""
    top = (np.float32([0.985, 0.985, 1.3]) / np.float32([1.08, 1.05, 0.72]) - light) / (1 - light)
    return KS.crown(cv, clumps, np.minimum(C(leaf), top).astype(np.float32), seed, dark=dark, light=light)


def g3_tree(cv, x, base, h, leaf='#4a7f35', trunk='#6a4e36', seed=0, wide=0.80, stem=0.30, air=None, k=0.0, lean=0.0, n=7, dark=0.55, light=0.30, shadow=True):
    """a broadleaf tree: clumps of leaves on a forked stem; air, k = colour and strength of the haze in front of it"""
    rg = np.random.default_rng(4000 + seed)
    c = (lambda q: mix(q, air, k)) if air is not None else C
    cy, ry, rx = base - h * (stem + (1 - stem) * 0.5), h * (1 - stem) * 0.5, h * wide * 0.5
    X = x + lean * h
    if shadow:
        cv.mul(blur(ell(x + 0.35 * rx, base + 0.004 * h, 1.1 * rx, 0.10 * rx + 0.002), 0.05 * h), 0.40 * (1 - k))
    w = 0.060 * h
    g3_s(cv, KP.tube([(x, base + 0.01 * h), (x + 0.3 * lean * h, base - 0.5 * stem * h), (X, cy + 0.2 * ry)], [1.25 * w, 0.8 * w, 0.4 * w]), c(trunk), bv=0.3 * w, sh=0.1, ol=0.4, ow=0.003)
    for a in (-1, 1):
        g3_s(cv, KP.tube([(x + 0.2 * lean * h, base - 0.75 * stem * h), (X + a * 0.25 * rx, cy + 0.6 * ry), (X + a * 0.55 * rx, cy)], [0.7 * w, 0.5 * w, 0.2 * w]), c(trunk), bv=0.2 * w, sh=0.05, ol=0.3, ow=0.003)
    q = []
    for j in range(n):
        a = 2 * math.pi * (j + 0.7 * rg.random()) / n
        d = 0.52 + 0.22 * rg.random()
        q.append((X + rx * d * math.cos(a), cy + ry * d * math.sin(a), min(rx, ry) * (0.48 + 0.22 * rg.random()), 0.15 + 0.35 * rg.random() + 0.25 * (math.sin(a) > 0)))
    q.append((X - 0.12 * rx, cy - 0.10 * ry, min(rx, ry) * 0.66, 0.75))
    q.append((X + 0.30 * rx, cy + 0.22 * ry, min(rx, ry) * 0.50, 0.95))
    g3_crown(cv, q, c(leaf), 77 + seed, dark=dark * (1 - 0.8 * k), light=light * (1 - 0.6 * k))
    np.clip(cv.img, 0, 1, out=cv.img)


def g3_egret(cv, x, base, s, d=1, fly=False, up=True, col='#fbfaf4'):
    """a white egret, standing (base = its feet) or on the wing"""
    F = lambda a, b: (x + d * a * s, base - b * s)
    q = dict(gl=0.05, sh=0.12, ol=0.28, ow=0.002)
    if fly:
        g3_s(cv, KP.tube([F(-0.62, 0.02), F(-0.25, 0.05)], [0.022 * s, 0.022 * s]), '#3a3a34', bv=0.002, **q)
        w = 0.42 if up else -0.30
        g3_s(cv, KP.curve_m([F(0.10, 0.10), F(-0.02, 0.10 + 0.7 * w), F(-0.18, 0.10 + 1.5 * w), F(-0.22, 0.10 + 0.8 * w), F(-0.20, 0.08)]), darken(col, 0.20), bv=0.02 * s, **q)
        g3_s(cv, KP.curve_m([F(-0.30, 0.05), F(-0.05, 0.14), F(0.18, 0.15), F(0.24, 0.08), F(0.0, 0.0)]), col, bv=0.04 * s, **q)
        g3_s(cv, KP.tube([F(0.16, 0.10), F(0.30, 0.06), F(0.30, 0.17), F(0.38, 0.17)], [0.09 * s, 0.07 * s, 0.06 * s, 0.05 * s]), col, bv=0.02 * s, **q)
        g3_s(cv, KP.tube([F(0.38, 0.17), F(0.56, 0.15)], [0.040 * s, 0.012 * s]), '#e8b03a', bv=0.004 * s, **q)
        g3_s(cv, KP.curve_m([F(0.16, 0.12), F(0.20, 0.12 + 0.75 * w), F(0.08, 0.12 + 1.75 * w), F(0.02, 0.12 + 0.95 * w), F(-0.10, 0.10)]), col, bv=0.03 * s, **q)
        return
    for a in (-0.035, 0.035):
        g3_s(cv, KP.tube([F(a, 0.42), F(a + 0.03, 0.22), F(a, 0.0)], [0.028 * s, 0.022 * s, 0.020 * s]), '#3a3a34', bv=0.002, **q)
    g3_s(cv, KP.curve_m([F(-0.36, 0.34), F(-0.22, 0.50), F(0.02, 0.60), F(0.16, 0.57), F(0.17, 0.46), F(0.04, 0.37), F(-0.16, 0.34)]), col, bv=0.05 * s, **q)
    g3_s(cv, KP.tube([F(0.10, 0.52), F(0.24, 0.60), F(0.13, 0.74), F(0.20, 0.92)], [0.13 * s, 0.080 * s, 0.060 * s, 0.055 * s], bend=0.3), col, bv=0.02 * s, **q)
    g3_s(cv, KP.curve_m([F(0.15, 0.98), F(0.25, 0.985), F(0.31, 0.945), F(0.24, 0.905), F(0.15, 0.91)], 4), col, bv=0.02 * s, **q)
    g3_s(cv, KP.tube([F(0.28, 0.945), F(0.50, 0.915)], [0.042 * s, 0.010 * s]), '#e8b03a', bv=0.004 * s, **q)
    cv.over('#1c1814', ell(*F(0.245, 0.952), 0.014 * s))


def g3_cells(gx, gz, c, seed, n=60, m=60):
    """a net of cells: distance to the nearest centre, to the border of the cell, number of the cell, its centre"""
    rg = np.random.default_rng(seed)
    q = rg.random((m, 2 * n, 2)).astype(np.float32)
    i0, j0 = np.floor(gx / c).astype(np.int32), np.floor(gz / c).astype(np.int32)
    d1, d2 = np.full(gx.shape, 9.0, np.float32), np.full(gx.shape, 9.0, np.float32)
    num, qx, qz = np.zeros(gx.shape, np.int32), np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.float32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            jj, ii = np.clip(j0 + dj, 0, m - 1), np.clip(i0 + di + n, 0, 2 * n - 1)
            a = q[jj, ii]
            px, pz = (i0 + di + 0.5 + 0.86 * (a[..., 0] - 0.5)) * c, (j0 + dj + 0.5 + 0.86 * (a[..., 1] - 0.5)) * c
            d = np.sqrt((gx - px) ** 2 + (gz - pz) ** 2).astype(np.float32)
            up = d < d1
            d2 = np.where(up, d1, np.minimum(d2, d))
            num, qx, qz = np.where(up, jj * 1000 + ii, num), np.where(up, px, qx), np.where(up, pz, qz)
            d1 = np.where(up, d, d1)
    return d1, 0.5 * (d2 - d1), num, qx.astype(np.float32), qz.astype(np.float32)


def g3_robed(cv, x, base, s, d, J, top, skirt, skin, hem=0.13, full=False, hair='#1c1410', bun=False, over=None, legc=None, armc=None, sash=None, low=0.025):
    """a figure in a long skirt (full: in a robe from the shoulders down); J as for g3_fig; over(F) paints what comes on top, before the near arm"""
    F = lambda a, b: (x + d * a * s, base - b * s)
    px, nx, ny = J['p'][0], J['n'][0], J['n'][1]

    def mid():
        if full:
            pts = [F(nx - 0.10, ny - 0.02), F(nx + 0.09, ny - 0.02), F(px + 0.105, 0.50), F(px + hem, low), F(px - hem, low), F(px - 0.105, 0.50)]
        else:
            pts = [F(px - 0.088, 0.53), F(px + 0.088, 0.53), F(px + hem, low), F(px - hem, low)]
        m = KP.robe_m(pts)
        g3_s(cv, m, skirt, bv=0.030 * s, sh=0.25, gl=0.12)
        KP.drape(cv, m, pts)
        if sash is not None:
            b = KP.tube([F(nx - 0.075, ny - 0.03), F(0.5 * (nx + px) + 0.01, 0.62), F(px + 0.085, 0.50)], [0.060 * s, 0.075 * s, 0.055 * s])
            g3_s(cv, b, sash, bv=0.010 * s, sh=0.15, gl=0.12)
        hx, hy = F(*J['h'])
        if hair is not None:
            if bun:
                g3_s(cv, ell(hx - d * 0.092 * s, hy + 0.030 * s, 0.046 * s, 0.044 * s), hair, bv=0.02 * s, sh=0.1)
            KP.hair(cv, hx, hy, s, d, hair)
        if over is not None:
            over(F)
    g3_fig(cv, x, base, s, d, J, top, legc=legc if legc is not None else skirt, armc=armc if armc is not None else skin, skin=skin, feet=skin, tw=0.20, mid=mid)


def g3_wade(cv, y, draw):
    """draw() paints somebody who stands in the water: below the line y nothing of it stays"""
    keep = cv.img.copy()
    draw()
    m = np.clip((YN - y) * U / 1.6 + 0.5, 0, 1)[..., None]
    cv.img = (cv.img * (1 - m) + keep * m).astype(np.float32)


def g3_elephant(cv, x, base, u, d=1, col='#8d8580', carry=None, cloth=None, tusk=True, seed=0):
    """An Asian elephant from the side, u = its height at the shoulder; carry(F) paints what lies on its tusks.  Returns the place function."""
    F = lambda a, b: (x + d * a * u, base - b * u)
    W_ = lambda q: [w * u for w in q]
    sk = lambda t: vgrad(lighten(col, 0.24 - t), darken(col, 0.40 + 0.5 * t), base - 1.12 * u, base - 0.02 * u)
    q = dict(gl=0.10, ol=0.5, ow=0.005)
    dk = darken(col, 0.46)
    big = u * U > 120
    g3_s(cv, KP.tube([F(-0.57, 0.88), F(-0.665, 0.70), F(-0.655, 0.46)], W_([0.070, 0.036, 0.026])), darken(col, 0.22), bv=0.01 * u, sh=0.15, **q)
    g3_s(cv, ell(*F(-0.655, 0.40), 0.024 * u, 0.060 * u), '#3a302c', bv=0.01 * u, sh=0.1, **q)
    for a, k, b in ((0.10, 0.09, 0.05), (-0.28, -0.24, -0.19)):                        # the far legs
        g3_s(cv, KP.tube([F(a, 0.55), F(k, 0.28), F(b, 0.05)], W_([0.27, 0.185, 0.18])), dk, bv=0.03 * u, sh=0.15, **q)
    if tusk:
        g3_s(cv, KP.tube([F(0.68, 0.70), F(0.84, 0.545), F(1.02, 0.47), F(1.17, 0.50)], W_([0.056, 0.050, 0.038, 0.012]), bend=0.25), '#d8c8a4', bv=0.012 * u, sh=0.1, **q)
    body = KP.curve_m([F(-0.61, 0.62), F(-0.605, 0.80), F(-0.50, 0.955), F(-0.27, 1.055), F(-0.02, 1.075), F(0.20, 1.01), F(0.38, 0.99), F(0.47, 0.82), F(0.42, 0.58), F(0.28, 0.44), F(0.05, 0.375), F(-0.20, 0.38),
                       F(-0.42, 0.44), F(-0.56, 0.50)])
    g3_s(cv, body, sk(0.0), bv=0.075 * u, sh=0.35, **q)
    for pts, w, a in (([(0.20, 0.92), (0.14, 0.72), (0.20, 0.52)], 0.07, 0.34), ([(-0.30, 0.94), (-0.36, 0.74), (-0.26, 0.54)], 0.07, 0.30), ([(-0.05, 0.52), (0.10, 0.44), (0.24, 0.48)], 0.05, 0.20)):
        cv.mul(blur(KP.tube([F(*p) for p in pts], W_([w * 0.5, w, w * 0.5]), bend=0.3), 0.022 * u) * body, a)
    cv.add('#e8ecf4', blur(KP.tube([F(-0.50, 0.90), F(-0.25, 1.005), F(0.0, 1.02), F(0.18, 0.965)], W_([0.03, 0.06, 0.06, 0.03]), bend=0.3), 0.018 * u) * body * 0.24)
    if big:
        for i in range(9):                                                             # the folds of the thick skin
            a = -0.50 + 0.105 * i
            cv.mul(KP.tube([F(a, 0.88 - 0.05 * abs(i - 4) / 4), F(a - 0.02, 0.70), F(a + 0.015, 0.54)], W_([0.003, 0.009, 0.003]), bend=0.3) * body, 0.20)
    if cloth is not None:
        pts = [F(-0.33, 1.045), F(-0.12, 1.085), F(0.12, 1.045), F(0.15, 0.80), F(0.13, 0.585), F(-0.10, 0.565), F(-0.33, 0.59), F(-0.355, 0.82)]
        m = KP.curve_m(pts, 5)
        g3_s(cv, m, vgrad(lighten(cloth, 0.12), darken(cloth, 0.28), base - 1.08 * u, base - 0.56 * u), bv=0.02 * u, sh=0.35, **q)
        rim = sub(m, KP.curve_m([F(-0.29, 1.02), F(-0.12, 1.05), F(0.09, 1.01), F(0.115, 0.80), F(0.095, 0.63), F(-0.10, 0.61), F(-0.29, 0.635), F(-0.315, 0.82)], 5))
        cv.over(vgrad('#ffe08a', '#c88a2a', base - 1.08 * u, base - 0.56 * u), rim * 0.95)
        for a, b in ((-0.10, 0.80), (-0.22, 0.90), (0.03, 0.90), (-0.22, 0.70), (0.03, 0.70)):
            cv.over('#f6cc58', union(ring(*F(a, b), 0.030 * u, 0.030 * u, 0.009 * u), ell(*F(a, b), 0.010 * u)) * 0.95)
        for i in range(8):                                                             # little bells along the hem
            g3_s(cv, ell(*F(-0.31 + 0.063 * i, 0.555 - 0.010 * math.sin(i * 0.45)), 0.016 * u), '#f4c84a', bv=0.006 * u, sh=0.15, **q)
        g3_s(cv, KP.tube([F(-0.10, 0.60), F(-0.09, 0.42), F(-0.02, 0.385)], W_([0.034, 0.034, 0.030])), darken(cloth, 0.35), bv=0.008 * u, sh=0.1, **q)
    for a, k, b, w0 in ((-0.41, -0.475, -0.40, 0.36), (0.255, 0.265, 0.245, 0.29)):    # the near legs, like pillars
        leg = KP.tube([F(a, 0.64), F(k, 0.33), F(b, 0.055)], W_([w0, 0.205, 0.195]), bend=0.25)
        foot = KP.curve_m([F(b - 0.105, 0.09), F(b + 0.105, 0.09), F(b + 0.125, 0.0), F(b - 0.115, 0.0)], 4)
        g3_s(cv, union(leg, foot), sk(0.06), bv=0.045 * u, sh=0.22, **q)
        for j in (0.045, 0.090, 0.124):
            g3_s(cv, ell(*F(b + j - 0.012, 0.022), 0.019 * u, 0.017 * u), '#d8cbb8', bv=0.006 * u, sh=0, **q)
        if big:
            for j in range(4):
                cv.mul(KP.tube([F(k - 0.09, 0.40 - 0.045 * j), F(k + 0.01, 0.385 - 0.045 * j), F(k + 0.09, 0.40 - 0.045 * j)], W_([0.003, 0.008, 0.003]), bend=0.3) * leg, 0.22)
    if carry is not None:
        carry(F)
    head_ = KP.curve_m([F(0.33, 0.96), F(0.41, 1.09), F(0.51, 1.125), F(0.585, 1.070), F(0.66, 1.080), F(0.735, 0.99), F(0.77, 0.87), F(0.745, 0.745), F(0.665, 0.625), F(0.56, 0.585), F(0.45, 0.63), F(0.36, 0.76)])
    trunk = KP.tube([F(0.685, 0.91), F(0.84, 0.875), F(1.03, 0.815), F(1.205, 0.68), F(1.205, 0.52), F(1.095, 0.475)] if carry is not None else
                    [F(0.69, 0.88), F(0.82, 0.66), F(0.83, 0.42), F(0.80, 0.20), F(0.90, 0.10), F(0.985, 0.16)], W_([0.26, 0.205, 0.155, 0.120, 0.090, 0.062]), bend=0.28)
    g3_s(cv, union(head_, trunk), sk(0.0), bv=0.055 * u, sh=0.35, **q)
    cv.mul(blur(ell(*F(0.60, 0.985), 0.050 * u, 0.040 * u), 0.020 * u) * head_, 0.26)                                                                # hollow of the temple
    cv.over('#c49a88', blur(ell(*F(0.76, 0.875), 0.055 * u, 0.045 * u), 0.030 * u) * union(head_, trunk) * 0.42)                              # pale freckled skin at the root of the trunk
    if big:
        P = [F(0.80, 0.885), F(0.90, 0.86), F(0.99, 0.832), F(1.07, 0.79), F(1.14, 0.735), F(1.19, 0.665), F(1.20, 0.59)] if carry is not None else [F(0.76, 0.76), F(0.82, 0.65), F(0.835, 0.54), F(0.832, 0.44), F(0.825, 0.34), F(0.81, 0.25)]
        for i in range(len(P) - 1):                                                    # rings of the trunk
            vx, vy = P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]
            n_ = math.hypot(vx, vy)
            w = (0.105 - 0.010 * i) * u
            for t in (0.0, 0.5):
                cx, cy = P[i][0] + t * vx, P[i][1] + t * vy
                cv.mul(KP.tube([(cx - vy / n_ * w, cy + vx / n_ * w), (cx + 0.15 * vx, cy + 0.15 * vy), (cx + vy / n_ * w, cy - vx / n_ * w)], W_([0.003, 0.010, 0.003]), bend=0.3) * trunk, 0.26)
    g3_s(cv, KP.curve_m([F(0.56, 0.62), F(0.68, 0.655), F(0.73, 0.63), F(0.68, 0.575), F(0.58, 0.565)], 5), darken(col, 0.18), bv=0.02 * u, sh=0.2, **q)       # the lower lip
    ear = KP.curve_m([F(0.375, 0.985), F(0.47, 1.005), F(0.535, 0.955), F(0.535, 0.84), F(0.49, 0.72), F(0.425, 0.60), F(0.375, 0.615), F(0.325, 0.72), F(0.295, 0.84), F(0.31, 0.94)])
    g3_s(cv, ear, sk(0.05), bv=0.022 * u, sh=0.45, **q)
    cv.over('#c49a88', np.clip(blur(ear, 0.004 * u) - blur(KP.curve_m([F(0.39, 0.96), F(0.46, 0.975), F(0.505, 0.94), F(0.50, 0.84), F(0.46, 0.74), F(0.42, 0.66), F(0.39, 0.67), F(0.35, 0.74), F(0.325, 0.84), F(0.335, 0.92)]), 0.018 * u), 0, 1) * ear * 0.45)
    for pts in ([(0.44, 0.94), (0.40, 0.82), (0.40, 0.70)], [(0.48, 0.92), (0.46, 0.82), (0.44, 0.74)]):
        cv.mul(blur(KP.tube([F(*p) for p in pts], W_([0.008, 0.022, 0.008]), bend=0.3), 0.006 * u) * ear, 0.28)
    ex, ey = F(0.625, 0.885)
    cv.over(darken(col, 0.55), blur(ell(ex, ey, 0.034 * u, 0.026 * u), 0.008 * u) * 0.8)
    cv.over('#1a100a', ell(ex, ey, 0.0165 * u, 0.0145 * u))
    cv.over('#c87a34', ell(ex + d * 0.002 * u, ey, 0.0105 * u))
    cv.over('#0c0806', ell(ex + d * 0.002 * u, ey, 0.0060 * u))
    cv.add('#ffffff', ell(ex - 0.005 * u, ey - 0.005 * u, 0.0042 * u) * 0.95)
    cv.mul(KP.tube([F(0.585, 0.905), F(0.625, 0.918), F(0.665, 0.900)], W_([0.004, 0.010, 0.004]), bend=0.3), 0.4)
    if tusk:
        g3_s(cv, KP.tube([F(0.70, 0.690), F(0.84, 0.520), F(1.00, 0.432), F(1.16, 0.445)], W_([0.066, 0.060, 0.044, 0.014]), bend=0.25), hgrad('#fff8e4', '#e8d8b0', base, base + 1), bv=0.016 * u, sh=0.3, **q)
    return F


def g3_uv(q):
    """place (s, t) of every pixel in the picture of a rectangle with the corners q = (0,0) (1,0) (1,1) (0,1)"""
    M = cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [1, 0], [1, 1], [0, 1]])).astype(np.float32)
    w = M[2, 0] * XN + M[2, 1] * YN + M[2, 2]
    w = np.where(np.abs(w) < 1e-6, 1e-6, w)
    return (M[0, 0] * XN + M[0, 1] * YN + M[0, 2]) / w, (M[1, 0] * XN + M[1, 1] * YN + M[1, 2]) / w


def g3_cones(par, c, n, gx, gz):
    """rounded cones on a grid of cells of the size c: (height, share of the cone's own height, number of the cone)"""
    i0, j0 = np.floor(gx / c - 0.5).astype(np.int32) + n, np.floor(gz / c - 0.5).astype(np.int32)
    best, frac, num = np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.int32)
    a = 0.46
    for dj in (0, 1):
        for di in (0, 1):
            jj, ii = np.clip(j0 + dj, 0, par.shape[0] - 1), np.clip(i0 + di, 0, par.shape[1] - 1)
            q = par[jj, ii]
            d2 = ((gx - q[..., 0]) ** 2 + (gz - q[..., 1]) ** 2) / (q[..., 2] * q[..., 2])
            p = np.clip(1 - (np.sqrt(d2 + a * a) - a) / (math.sqrt(1 + a * a) - a), 0, 1)
            v = p * q[..., 3]
            up = v > best
            best, frac, num = np.where(up, v, best), np.where(up, p, frac), np.where(up, jj * 1000 + ii, num)
    return best, frac, num


def g3_tarsier(cv, x, y, s, stem):
    """The little watcher with the great eyes behind the stem at x that it holds; s = its height, y = the middle; stem(y0) paints the stem from y0 down"""
    P = lambda a, b: (x + a * s, y + b * s)
    fur, pale = '#a8845e', '#d8bd98'
    q = dict(gl=0.08, ol=0.45, ow=0.003)
    g3_s(cv, KP.tube([P(0.06, 0.34), P(0.20, 0.62), P(0.14, 0.98), P(0.24, 1.20)], [0.050 * s, 0.040 * s, 0.032 * s, 0.050 * s], bend=0.3), darken(fur, 0.25), bv=0.01 * s, sh=0.2, **q)      # tail
    for k in (-1, 1):                                                                  # hind legs, folded
        g3_s(cv, KP.tube([P(0.16 * k, 0.22), P(0.34 * k, 0.06), P(0.05 * k, 0.40)], [0.20 * s, 0.13 * s, 0.07 * s], bend=0.25), darken(fur, 0.10 if k < 0 else 0.25), bv=0.04 * s, sh=0.25, **q)
    g3_s(cv, KP.curve_m([P(-0.17, -0.16), P(0.0, -0.24), P(0.17, -0.16), P(0.24, 0.14), P(0.17, 0.36), P(0.0, 0.42), P(-0.17, 0.36), P(-0.24, 0.14)]), vgrad(lighten(fur, 0.15), darken(fur, 0.25), y - 0.2 * s, y + 0.4 * s), bv=0.09 * s, sh=0.3, **q)
    cv.over(pale, blur(ell(*P(-0.01, 0.10), 0.11 * s, 0.20 * s), 0.02 * s) * 0.5)
    stem(y - 0.20 * s)
    for k in (-1, 1):                                                                  # ears, thin and wide
        e = KP.curve_m([P(0.20 * k, -0.52), P(0.27 * k, -0.74), P(0.42 * k, -0.76), P(0.44 * k, -0.58), P(0.32 * k, -0.44)], 5)
        g3_s(cv, e, darken(fur, 0.2), bv=0.02 * s, sh=0.2, **q)
        cv.over('#d8a488', blur(KP.curve_m([P(0.25 * k, -0.53), P(0.30 * k, -0.68), P(0.39 * k, -0.70), P(0.40 * k, -0.59), P(0.32 * k, -0.49)], 4), 0.006 * s) * 0.8)
    g3_s(cv, KP.curve_m([P(-0.33, -0.44), P(-0.20, -0.64), P(0.0, -0.68), P(0.20, -0.64), P(0.33, -0.44), P(0.23, -0.25), P(0.0, -0.17), P(-0.23, -0.25)]), vgrad(lighten(fur, 0.22), darken(fur, 0.12), y - 0.68 * s, y - 0.16 * s), bv=0.10 * s, sh=0.3, **q)
    for k in (-1, 1):
        ex, ey = P(0.150 * k, -0.435)
        cv.shape(ell(ex, ey, 0.142 * s), '#3a2618', bevel=0.01 * s, gloss=0.2, shadow=0, outline=0.4, ow=0.002)
        cv.shape(ell(ex, ey, 0.124 * s), rgrad(ex + 0.03 * s, ey + 0.04 * s, 0.15 * s, '#f6b83a', '#8a4a12'), bevel=0.02 * s, gloss=0.9, shadow=0, outline=0.2, ow=0.002)
        cv.over('#100806', ell(ex, ey, 0.050 * s))
        cv.over('#ffffff', ell(ex - 0.040 * s, ey - 0.048 * s, 0.024 * s))
    g3_s(cv, KP.curve_m([P(-0.045, -0.335), P(0.045, -0.335), P(0.030, -0.285), P(0.0, -0.268), P(-0.030, -0.285)], 4), '#c08a72', bv=0.01 * s, sh=0, **q)
    cv.over('#4a2c1c', KP.tube([P(-0.10, -0.245), P(-0.05, -0.225), P(0.0, -0.236), P(0.05, -0.225), P(0.10, -0.245)], [0.008 * s, 0.014 * s, 0.014 * s, 0.014 * s, 0.008 * s]) * 0.85)
    for k in (-1, 1):                                                                  # long fingers with round tips round the stem
        g3_s(cv, KP.tube([P(0.16 * k, -0.08), P(0.27 * k, 0.05), P(0.07 * k, 0.02)], [0.10 * s, 0.075 * s, 0.06 * s]), fur, bv=0.02 * s, sh=0.25, **q)
        for j in range(3):
            g3_s(cv, union(KP.tube([P(0.095 * k, 0.00 + 0.05 * j), P(0.010 * k, -0.03 + 0.055 * j + 0.02 * k)], [0.044 * s, 0.032 * s]), ell(*P(0.000 * k, -0.03 + 0.055 * j + 0.02 * k), 0.026 * s)), lighten(fur, 0.12), bv=0.010 * s, sh=0.2, **q)
        for j in range(3):
            g3_s(cv, union(KP.tube([P(0.095 * k, 0.40 + 0.05 * j), P(0.010 * k, 0.38 + 0.055 * j + 0.02 * k)], [0.044 * s, 0.032 * s]), ell(*P(0.000 * k, 0.38 + 0.055 * j + 0.02 * k), 0.026 * s)), lighten(fur, 0.12), bv=0.010 * s, sh=0.2, **q)


def g3_big_leaf(cv, x, y, L, ang, col, wide=0.30, sag=0.25):
    """a broad glossy leaf from its stalk at (x, y), ang in degrees counter-clockwise from the right"""
    a = math.radians(ang)
    t = np.linspace(0, 1, 13)
    cx, cy = x + L * t * math.cos(a), y - L * t * math.sin(a) + sag * L * t * t
    dx, dy = np.gradient(cx), np.gradient(cy)
    q = np.hypot(dx, dy)
    w = wide * L * 0.5 * np.sin(math.pi * np.clip(t * 0.96 + 0.02, 0, 1) ** 0.8) ** 0.9
    up = [(float(cx[i] - dy[i] / q[i] * w[i]), float(cy[i] + dx[i] / q[i] * w[i])) for i in range(13)]
    dn = [(float(cx[i] + dy[i] / q[i] * w[i]), float(cy[i] - dx[i] / q[i] * w[i])) for i in range(13)]
    mid = [(float(cx[i]), float(cy[i])) for i in range(13)]
    A, B = poly(up + mid[::-1]), poly(dn + mid[::-1])
    lo, hi = (A, B) if (up[6][1] > dn[6][1]) else (B, A)
    cv.shape(union(A, B), col, bevel=0.004, gloss=0.25, shadow=0.3, outline=0.45, ow=0.003)
    cv.over(darken(col, 0.42), lo * 0.6)
    cv.add('#f0ffb0', hi * 0.16)
    cv.over(lighten(col, 0.35), KP.tube([mid[0], mid[6], mid[12]], [L * 0.022, L * 0.016, L * 0.006]) * 0.8)


def g3_camel(cv, x, base, u, d=1, col='#8a6a50', step_=0, load=True, cloth='#b8483a'):
    """a camel of the salt caravan, u = height at the hump"""
    F = lambda a, b: (x + d * a * u, base - b * u)
    q = dict(gl=0.05, ol=0.35, ow=0.0022)
    k = 0.05 if step_ % 2 else -0.05
    for a, b in ((0.20 + k, 0.16 + 2.2 * k), (-0.20 - k, -0.24 - 2.2 * k)):
        g3_s(cv, KP.tube([F(a, 0.52), F(b, 0.27), F(b - 0.02, 0.0)], [0.10 * u, 0.050 * u, 0.045 * u]), darken(col, 0.38), bv=0.01 * u, sh=0, **q)
    g3_s(cv, KP.tube([F(-0.31, 0.66), F(-0.37, 0.50), F(-0.36, 0.40)], [0.03 * u, 0.02 * u, 0.035 * u]), darken(col, 0.3), bv=0.004 * u, sh=0, **q)
    g3_s(cv, union(KP.curve_m([F(-0.33, 0.62), F(-0.28, 0.74), F(-0.15, 0.80), F(-0.04, 0.97), F(0.06, 0.96), F(0.14, 0.80), F(0.28, 0.74), F(0.34, 0.62), F(0.26, 0.50), F(0.0, 0.46), F(-0.26, 0.50)]),
                   KP.tube([F(0.27, 0.64), F(0.43, 0.57), F(0.53, 0.76), F(0.545, 0.97)], [0.17 * u, 0.12 * u, 0.090 * u, 0.080 * u]),
                   KP.tube([F(0.52, 0.985), F(0.60, 0.985), F(0.70, 0.945)], [0.085 * u, 0.095 * u, 0.065 * u])), vgrad(lighten(col, 0.18), darken(col, 0.25), base - u, base - 0.4 * u), bv=0.03 * u, sh=0, **q)
    for a, b in ((0.24 - k, 0.25 - 2.2 * k), (-0.24 + k, -0.22 + 2.2 * k)):
        g3_s(cv, KP.tube([F(a, 0.54), F(b, 0.28), F(b - 0.02, 0.0)], [0.11 * u, 0.055 * u, 0.048 * u]), col, bv=0.012 * u, sh=0, **q)
    if load:                                                                           # slabs of salt, wrapped in mats, on both sides
        g3_s(cv, poly([F(-0.20, 0.86), F(0.18, 0.86), F(0.20, 0.80), F(-0.22, 0.80)]), cloth, bv=0.006 * u, sh=0.1, **q)
        for a in (-0.115, 0.075):
            g3_s(cv, poly([F(a - 0.085, 0.80), F(a + 0.085, 0.80), F(a + 0.085, 0.50), F(a - 0.085, 0.50)]), vgrad('#c9b8a4', '#6f6058', base - 0.8 * u, base - 0.5 * u), bv=0.012 * u, sh=0.15, **q)
        cv.over('#6a5444', union(line([F(-0.21, 0.70), F(0.17, 0.70)], 0.012 * u), line([F(-0.21, 0.59), F(0.17, 0.59)], 0.012 * u)) * 0.7)

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


IC = (MODE == 'icon')
XS = XN[0].copy()
YS = YN[:, 0].copy()


# ============================================================== general helpers
def stops_y(st, y):
    ys = np.array([a for a, _ in st], np.float32)
    cs = np.array([C(c) for _, c in st], np.float32)
    return np.stack([np.interp(y, ys, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def stops(st):
    """Multi-stop vertical gradient over the canvas."""
    return stops_y(st, YN)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def col3(c):
    return c if isinstance(c, np.ndarray) and c.ndim == 3 else C(c)


def mixc(a, b, t):
    """Blend two colours / colour arrays by a mask (array) or scalar."""
    a, b = col3(a), col3(b)
    if isinstance(t, np.ndarray):
        t = t[..., None]
    return a * (1 - t) + b * t


def tex(c, n, amt):
    return np.clip(col3(c) * (1 + (n[..., None] - 0.5) * amt), 0, 1)


def n1(rng, step=0.2, octv=3, pers=0.5, x=None):
    """Smooth 1-D noise 0..1 over the columns; control points are fixed in normalised x (-0.6 .. 1.6), so a scene
    gets the same terrain in icon and splash mode."""
    x = XS if x is None else x
    out, amp, tot = 0.0, 1.0, 0.0
    for _ in range(octv):
        n = int(2.4 / step) + 3
        v = rng.random(n)
        idx = (x + 0.6) / step
        i = np.clip(np.floor(idx).astype(int), 0, n - 2)
        t = idx - i
        t = (1 - np.cos(np.pi * t)) / 2
        out = out + amp * (v[i] * (1 - t) + v[i + 1] * t)
        tot += amp
        amp *= pers
        step /= 2.0
    return (out / tot).astype(np.float32)


def under(top, soft=1.2):
    """Mask of everything below a 1-D profile (normalised y per column)."""
    return np.clip((YN - top[None, :]) * U / soft + 0.5, 0, 1).astype(np.float32)


def humps(rng, cm, amp, wmin, wmax, sharp=0.5):
    """Ridge-line profile: overlapping rounded humps with V-shaped gullies between (max of humps)."""
    prof = np.zeros_like(XS)
    x = XMIN - 0.3
    while x < XMAX + 0.3:
        wd = wmin + (wmax - wmin) * rng.random()
        hgt = amp * (0.5 + 0.5 * rng.random())
        d = np.clip(np.abs(XS - x) / wd, 0, 1)
        prof = np.maximum(prof, hgt * (sharp * (1 - d) ** 1.3 + (1 - sharp) * np.cos(d * np.pi / 2) ** 2))
        x += wd * (0.8 + 0.5 * rng.random())
    return cm - prof


def _draw(fn, soft=0.6):
    im, d = _P._new()
    fn(d)
    return _P._arr(im, soft)


def polys(pl, soft=0.6):
    def f(d):
        for pts in pl:
            if len(pts) >= 3:
                d.polygon(_P._p(pts), fill=255)
    return _draw(f, soft)


def ells(el, soft=0.6):
    def f(d):
        for (cx, cy, rx, ry) in el:
            d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _draw(f, soft)


def lines(ll, soft=0.6):
    def f(d):
        for pts, w in ll:
            P = _P._p(pts)
            wp = max(1, int(round(w * U)))
            d.line(P, fill=255, width=wp, joint='curve')
            r = w * U / 2.0
            if r >= 1.0:
                for (x, y) in (P[0], P[-1]):
                    d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _draw(f, soft)


def cr(pts, n=6, closed=False):
    """Catmull-Rom smoothing of a point list."""
    Pp = list(pts)
    if len(Pp) < 3:
        return Pp
    Pp = ([Pp[-1]] + Pp + [Pp[0], Pp[1]]) if closed else ([Pp[0]] + Pp + [Pp[-1]])
    out = []
    for i in range(1, len(Pp) - 2):
        p0, p1, p2, p3 = Pp[i - 1], Pp[i], Pp[i + 1], Pp[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(Pp[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    return poly(cr(pts, n, True), soft)


def sun(cv, x, y, r, core='#fffdf0', halo='#ffd88a', glow=0.85, spread=5.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(halo, np.clip(1 - d / (r * spread * 2.4), 0, 1) ** 2.2 * glow * 0.8)
    cv.add(halo, np.clip(1 - d / (r * spread), 0, 1) ** 1.6 * glow)
    cv.over(core, ell(x, y, r, soft=1.6))


def glitter(cv, x, y0, y1, w0, w1, col, rng, n=160, a=0.9, h0=0.0012, h1=0.004):
    es = []
    for _ in range(n):
        t = rng.random() ** 1.35
        y = y0 + (y1 - y0) * t
        w = w0 + (w1 - w0) * t
        xx = x + rng.standard_normal() * 0.42 * w
        ln = (0.004 + 0.02 * t) * (0.5 + rng.random())
        es.append((xx, y, ln, h0 + (h1 - h0) * t))
    m = ells(es, soft=0.8)
    cv.glow(m, col, 0.006, 0.5 * a)
    cv.add(col, m * a)


def mist(cv, y, h, col, a, rng, scale=7, x0=None, x1=None):
    """Soft horizontal fog bank centred on y."""
    n = noise(rng, scale, 3)
    m = np.clip(1 - np.abs(YN - y) / h, 0, 1) ** 1.5 * np.clip((n - 0.2) * 1.7, 0, 1)
    if x0 is not None:
        m = m * smooth(x0 - 0.08, x0 + 0.05, XN) * (1 - smooth(x1 - 0.05, x1 + 0.08, XN))
    cv.over(col, m * a)


def cumulus(cv, cx, cy, s, rng, top='#ffffff', base='#b4c2d6', n=8, a=1.0, flat=0.12, shade=1.0):
    """Puffy cumulus with a flat grey base, lit from above."""
    el = []
    for i in range(n):
        f = (i + 0.5) / n
        dx = (f - 0.5) * 1.7 * s + (rng.random() - 0.5) * 0.15 * s
        r = s * (0.28 + 0.32 * rng.random()) * (1.0 - abs(f - 0.5) * 0.9)
        el.append((cx + dx, cy - r * (0.35 + 0.5 * rng.random()), r, r * 0.85))
    for i in range(3):
        el.append((cx + (rng.random() - 0.5) * 0.6 * s, cy - s * (0.45 + 0.2 * rng.random()), s * 0.3, s * 0.27))
    m = ells(el, soft=1.0) * (1 - smooth(cy, cy + flat * s, YN))
    if m.max() <= 0:
        return
    col = mixc(top, base, smooth(cy - s * 0.7, cy + flat * s * 0.5, YN) * shade)
    cv.over(col, blur(m, 0.0015) * a)


def birds(cv, pts, s, col='#1a1a20', a=1.0, w=0.004):
    ll = []
    for (x, y) in pts:
        ll.append(([(x - s, y - s * 0.15), (x - s * 0.5, y - s * 0.45), (x, y)], w))
        ll.append(([(x, y), (x + s * 0.5, y - s * 0.45), (x + s, y - s * 0.15)], w))
    cv.over(col, lines(ll) * a)


def mirror(cv, m, yb, a=0.6, dark=0.2, tint=None, ta=0.0, wob=0.0, rng=None, fade=None):
    """Reflect what is in mask m (already painted) about the water line yb into the water below it."""
    rb = yb * (U - 1)
    rows = np.arange(H, dtype=np.float32)
    src = np.clip(np.round(2 * rb - rows).astype(int), 0, H - 1)
    below = (rows > rb).astype(np.float32)[:, None]
    if wob:
        ph = rng.random() * 6.28
        dx = np.round(np.sin(rows * 0.9 + ph) * wob * U * np.clip((rows - rb) / (0.3 * U), 0.2, 1)).astype(int)
        cols = np.clip(np.arange(W)[None, :] + dx[:, None], 0, W - 1)
        img = cv.img[src[:, None], cols]
        mm = m[src[:, None], cols] * below
    else:
        img = cv.img[src, :, :]
        mm = m[src, :] * below
    img = img * (1 - dark)
    if tint is not None:
        img = img * (1 - ta) + C(tint) * ta
    if fade is not None:
        mm = mm * np.clip(1 - (YN - yb) / fade, 0, 1)
    cv.over(img, mm * a)


def _bbox(x0n, y0n, x1n, y1n, pad=3):
    px0 = max(0, int(X0 + x0n * (U - 1)) - pad)
    px1 = min(W, int(X0 + x1n * (U - 1)) + pad + 1)
    py0 = max(0, int(y0n * (U - 1)) - pad)
    py1 = min(H, int(y1n * (U - 1)) + pad + 1)
    return py0, py1, px0, px1


def dome(cv, cx, base, rx, ry, colfn, L=(-0.6, -0.55, 0.58), p=2.0, edge_dark=0.0, skirt=0.004):
    """A solid of revolution standing on `base` (silhouette |u|^p + t^p = 1), painted only in its bounding box.
    colfn(u, t, lam, w) -> colour array; lam = lambert light 0..1, w = depth (0 at the silhouette)."""
    py0, py1, px0, px1 = _bbox(cx - rx, base - ry, cx + rx, base + skirt)
    if px1 <= px0 + 1 or py1 <= py0 + 1:
        return None
    xs = XN[py0:py1, px0:px1]
    ys = YN[py0:py1, px0:px1]
    u = (xs - cx) / rx
    t = (base - ys) / ry
    au = np.abs(u)
    tc = np.clip(t, 0, 1)
    g = au ** p + tc ** p - 1
    gu = p * np.maximum(au, 1e-4) ** (p - 1) / (rx * U)
    gt = p * np.maximum(tc, 1e-4) ** (p - 1) / (ry * U) * (t > 0)
    a = np.clip(-g / np.sqrt(gu ** 2 + gt ** 2 + 1e-9) + 0.5, 0, 1)
    a = a * np.clip((t * ry + skirt) * U + 0.5, 0, 1)
    if a.max() <= 0.01:
        return None
    r = np.maximum((1 - tc ** p), 1e-4) ** (1.0 / p)
    w = np.sqrt(np.clip(r * r - u * u, 0, None))
    rp = -(np.maximum(tc, 1e-4) ** (p - 1)) * np.maximum(1 - tc ** p, 1e-3) ** (1.0 / p - 1)
    ny = r * rp * rx / ry
    nn = np.sqrt(u * u + ny * ny + w * w) + 1e-6
    lx, ly, lz = L
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((u * lx + ny * ly + w * lz) / (nn * ln), 0, 1)
    col = colfn(u, t, lam, w)
    if edge_dark:
        col = col * (1 - edge_dark * np.clip(1 + g * 6, 0, 1))[..., None]
    sub_ = cv.img[py0:py1, px0:px1]
    cv.img[py0:py1, px0:px1] = sub_ * (1 - a[..., None]) + np.clip(col, 0, 1) * a[..., None]
    return py0, py1, px0, px1, a


def ground_cells(rng, yh, hcam, ytop, cell):
    """Voronoi cells on a ground plane seen in perspective (horizon yh, camera height hcam), for rows below ytop.
    Returns r0, gx, z, seeds, nearest index, d1, d2 (ground units)."""
    r0 = max(0, int(ytop * (U - 1)))
    ys = YN[r0:, :]
    xs = XN[r0:, :]
    z = hcam / np.maximum(ys - yh, 1e-3)
    gx = (xs - 0.5) * z
    zmin = hcam / (1.0 - yh) * 0.9
    zmax = hcam / max(ytop - yh, 1e-3) * 1.05
    halfw = max(0.5 - XMIN, XMAX - 0.5) + 0.05
    n = int((2 * halfw * zmax) * (zmax - zmin) / cell ** 2) + 20
    gz_s = zmin + (zmax - zmin) * rng.random(n)
    gx_s = (rng.random(n) * 2 - 1) * halfw * zmax
    keep = np.abs(gx_s) < halfw * gz_s + cell * 2
    seeds = np.c_[gx_s[keep], gz_s[keep]]
    tree = cKDTree(seeds)
    d, i = tree.query(np.c_[gx.ravel(), z.ravel()], k=2)
    sh = gx.shape
    return r0, gx, z, seeds, i[:, 0].reshape(sh), d[:, 0].reshape(sh), d[:, 1].reshape(sh)


def place(cv, r0, arr, a):
    """Composite a colour array covering rows r0.. into the canvas with alpha a (same rows)."""
    sub_ = cv.img[r0:]
    cv.img[r0:] = sub_ * (1 - a[..., None]) + np.clip(arr, 0, 1) * a[..., None]


def pm_full(pm, r0):
    out = Z()
    out[r0:] = pm
    return out


def gsample(rng, size=64, blur_=1.6):
    """A tileable random grid to sample ground-plane noise from (map_coordinates)."""
    g = ndi.gaussian_filter(rng.random((size, size)).astype(np.float32), blur_, mode='wrap')
    g = (g - g.min()) / (g.max() - g.min() + 1e-6)
    return g


def gnoise(grid, gx, gz, scale):
    n = grid.shape[0]
    return ndi.map_coordinates(grid, [np.mod(gz * scale + 17.3, n), np.mod(gx * scale + 23.7, n)], order=1,
                               mode='grid-wrap')


# --------------------------------------------------------------- trees
def grow(segs, p, ang, ln, w, depth, rng, spread=30, shrink=0.64, up=0.0):
    a = math.radians(ang)
    am = math.radians(ang + (rng.random() - 0.5) * 34)
    pm = (p[0] + 0.5 * ln * math.cos(am), p[1] - 0.5 * ln * math.sin(am))
    p2 = (pm[0] + 0.5 * ln * math.cos(a), pm[1] - 0.5 * ln * math.sin(a))
    segs.append(([p, pm, p2], w))
    if depth > 0:
        n = 2 if rng.random() < 0.7 else 3
        for k in range(n):
            da = (k - (n - 1) / 2.0) * spread + (rng.random() - 0.5) * 22
            na = ang + da
            na = na + (90 - na) * up
            grow(segs, p2, na, ln * shrink * (0.8 + 0.4 * rng.random()), w * 0.6, depth - 1, rng, spread, shrink, up)


def thorn_tree(rng, x, base, h, lean=0.0, depth=3):
    """Dead camel-thorn tree: gnarled trunk, a few limbs spreading wide."""
    segs = []
    th = h * 0.36
    p1 = (x + lean * h * 0.18 + h * 0.05 * (rng.random() - 0.5), base - th)
    pm = (x + h * 0.07 * (rng.random() - 0.5), base - th * 0.5)
    segs.append(([(x, base + h * 0.01), pm, p1], h * 0.10))
    nl = 3 + int(rng.random() * 2)
    for i in range(nl):
        ang = 90 + (-66 + 132 * (i + 0.5) / nl) + (rng.random() - 0.5) * 16
        grow(segs, p1, ang, h * 0.40 * (0.75 + 0.45 * rng.random()), h * 0.055, depth, rng, spread=38, shrink=0.6)
    return segs


def tf_segs(segs, f, wk=1.0):
    return [([f(p) for p in pts], w * wk) for pts, w in segs]


def palm(rng, x, base, h, lean=0.15, nf=9, frond=None):
    """Coconut palm: curved trunk, arching and drooping feathery fronds. Returns (trunk lines, frond lines, crown)."""
    frond = frond or h * 0.45
    top = (x + lean * h, base - h)
    mid = (x + lean * h * 0.25, base - h * 0.5)
    trunk = [([(x, base), mid, top], h * 0.04)]
    fr = []
    for i in range(nf):
        a = math.radians(i * 360.0 / nf + rng.random() * 25)
        sx, sz = math.cos(a), math.sin(a)
        L = frond * (0.8 + 0.3 * rng.random()) * (0.5 + 0.5 * abs(sx))
        pts = []
        for k in range(7):
            s = k / 6.0
            pts.append((top[0] + sx * L * s, top[1] - L * 0.32 * s + L * 0.8 * s * s + sz * L * 0.06 * s))
        fr.append((pts, h * 0.02))
        for k in range(1, 7):
            px, py = pts[k]
            ln = L * 0.17 * (1 - abs(k - 3) / 6.0)
            fr.append(([(px, py), (px + sx * ln * 0.35, py + ln)], h * 0.011))
    return trunk, fr, top


# ============================================================== 1. Richat Structure
@reg
def hz_nw_richat():
    cv = Canvas(6101)
    rng = cv.rng
    nA = noise(rng, 3, 4)
    nB = noise(rng, 9, 3)
    nC = noise(rng, 48, 2)
    nD = noise(rng, 18, 3)
    if IC:
        cx, cy, ax, ay, yl, Rl = 0.5, 0.585, 0.385, 0.33, 0.14, 1.4
    else:
        cx, cy, ax, ay, yl, Rl = 0.5, 0.59, 0.40, 0.305, 0.085, 3.4
    cv.fill(stops([(0, '#010207'), (yl + 0.02, '#070c22')]))
    # ---- the desert around
    t = np.clip((nA - 0.5) * 2.0 + (XN - 0.5) * 0.7 + (YN - 0.6) * 0.6 + 0.5, 0, 1)
    g = mixc('#e8d4a8', '#da8c48', smooth(0.3, 0.85, t))
    pm = smooth(0.56, 0.6, nB * 0.5 + nA * 0.5 + (0.5 - YN) * 0.4 + (0.4 - XN) * 0.35)
    g = mixc(g, tex('#5a4636', nC, 0.7), pm * 0.55)
    stp = 0.5 + 0.5 * np.sin((XN + YN) * (60 if IC else 150) + nD * 4)
    g = g * (1 - 0.12 * (smooth(0.7, 1.0, stp) * (1 - pm))[..., None])
    g = g * (1 + (nC[..., None] - 0.5) * 0.2)
    # ---- the eye: concentric cuesta rings (thin dark ridges, broad pale bands)
    dx, dy = (XN - cx) / ax, (YN - cy) / ay
    th = np.arctan2(dy, dx)
    rr = (np.sqrt(dx * dx + dy * dy) + (nA - 0.5) * 0.10 + 0.024 * np.sin(3 * th + 0.7) + 0.014 * np.sin(5 * th + 2.1)
          + (nD - 0.5) * 0.035)
    dist = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) + 1e-6
    lit = 0.6 * (XN - cx) / dist + 0.8 * (YN - cy) / dist
    e = 0.009 if not IC else 0.016
    broken = smooth(0.35, 0.55, nB)
    if IC:
        rings = [(1.32, 1.25, '#6e6058', 0.55, True), (1.11, 0.99, '#4f4458', 1.0, True),
                 (0.99, 0.80, '#ead6a6', 1.0, False), (0.80, 0.685, '#55405a', 1.0, True),
                 (0.685, 0.52, '#d89c5c', 1.0, False), (0.52, 0.415, '#463e58', 1.0, True),
                 (0.415, -1.0, '#b29676', 1.0, False)]
    else:
        rings = [(1.34, 1.29, '#6e6058', 0.6, True), (1.20, 1.13, '#7a6a62', 0.5, True),
                 (1.10, 1.03, '#534756', 1.0, True), (1.03, 0.86, '#ead7a8', 1.0, False),
                 (0.86, 0.80, '#5a4658', 1.0, True), (0.80, 0.70, '#e2c08c', 1.0, False),
                 (0.70, 0.645, '#58425a', 1.0, True), (0.645, 0.50, '#d89c5c', 1.0, False),
                 (0.50, 0.445, '#4a405a', 1.0, True), (0.445, 0.40, '#c8a47c', 1.0, False),
                 (0.40, 0.36, '#5e4c50', 0.8, True), (0.36, -1.0, '#b29676', 1.0, False)]
    for ro, ri, c, al, ridge in rings:
        a = smooth(ro + e, ro - e, rr) * smooth(ri - e, ri + e, rr) * al
        if al < 1:
            a = a * broken
        if ridge:
            cc = tex(c, nC, 0.55)
            inner = smooth(ri + (ro - ri) * 0.6, ri + 0.003, rr)
            cc = cc * (1 + (0.6 * lit * inner - 0.15 * lit * smooth(ro - (ro - ri) * 0.4, ro, rr)))[..., None]
        else:
            cc = tex(c, nC, 0.25) * (1 + 0.05 * np.sin(rr * 140))[..., None]
        g = mixc(g, cc, a)
    # knobs in the core
    el = []
    for _ in range(30):
        rad, an = 0.30 * math.sqrt(rng.random()), rng.random() * 6.283
        el.append((cx + rad * ax * math.cos(an), cy + rad * ay * math.sin(an), 0.005 + 0.007 * rng.random(),
                   0.004 + 0.005 * rng.random()))
    kn = ells(el, soft=1.2)
    g = mixc(g, '#6b5446', kn * 0.75)
    # tongue of dunes from the north-east
    if IC:
        tp = [(1.08, -0.05), (1.08, 0.3), (0.82, 0.46), (0.66, 0.62), (0.63, 0.55), (0.74, 0.33), (0.9, 0.05)]
    else:
        tp = [(1.35, -0.05), (1.35, 0.32), (0.95, 0.47), (0.68, 0.66), (0.63, 0.6), (0.78, 0.36), (1.0, 0.1)]
    tm = smooth(0.32, 0.62, blur(poly(tp), 0.05) + (nB - 0.5) * 0.5) * (0.9 if not IC else 0.45)
    tcol = tex('#dc8a44', nD, 0.25) * (1 - 0.25 * smooth(0.7, 1.0, stp))[..., None]
    g = mixc(g, tcol, tm)
    # ---- ground on the curved Earth, haze toward the limb
    dl = np.sqrt((XN - 0.5) ** 2 + (YN - (yl + Rl)) ** 2) - Rl
    ga = np.clip(-dl * U + 0.5, 0, 1)
    cv.over(g, ga)
    if not IC:
        cl = smooth(0.6, 0.78, nD) * np.clip(1 - (YN - yl) / 0.22, 0, 1) * smooth(0.45, 0.6, nB)
        cv.over('#f4f6fa', cl * ga * 0.6)
    hz = np.clip(1 - (YN - yl) / (0.40 if not IC else 0.36), 0, 1) ** 1.8
    cv.over('#a6c2ec', hz * ga * 0.6)
    cv.over('#7a96c4', ga * 0.04)
    og = np.exp(-np.maximum(dl, 0) / 0.011) * (dl > -0.003)
    cv.add('#5a98ff', og * 0.85)
    cv.add('#e4f2ff', np.exp(-np.abs(dl) / 0.0028) * 0.85)
    return fin(cv, 'jade')


# ============================================================== 2. Dallol
def camel(x, base, s, d=-1):
    """Pack camel with salt slabs facing d (-1 = left): (ellipses, lines, polygons)."""
    f = lambda u: x + d * u * s
    el = [(f(0.0), base - 0.62 * s, 0.34 * s, 0.16 * s), (f(-0.02), base - 0.80 * s, 0.17 * s, 0.12 * s),
          (f(0.50), base - 1.0 * s, 0.10 * s, 0.05 * s)]
    ln = [([(f(0.26), base - 0.62 * s), (f(0.40), base - 0.80 * s), (f(0.46), base - 0.98 * s)], 0.10 * s)]
    for u in (-0.24, -0.14, 0.14, 0.24):
        ln.append(([(f(u), base - 0.55 * s), (f(u + 0.02), base)], 0.055 * s))
    ln.append(([(f(-0.33), base - 0.66 * s), (f(-0.38), base - 0.42 * s)], 0.03 * s))
    slab = [(f(-0.22), base - 0.86 * s), (f(0.18), base - 0.86 * s), (f(0.2), base - 0.56 * s), (f(-0.24), base - 0.56 * s)]
    return el, ln, [slab]


def walker(x, base, s):
    return ([(x, base - 0.9 * s, 0.07 * s, 0.08 * s)],
            [([(x, base - 0.82 * s), (x, base - 0.42 * s)], 0.12 * s),
             ([(x, base - 0.45 * s), (x - 0.08 * s, base)], 0.06 * s), ([(x, base - 0.45 * s), (x + 0.1 * s, base)], 0.06 * s),
             ([(x, base - 0.6 * s), (x + 0.4 * s, base - 0.65 * s)], 0.03 * s)])


def steam(cv, x, y0, h, w0, drift, rng, a=0.6, col='#fbf8f2', scale=14):
    yy = (y0 - YN) / h
    yc = np.clip(yy, 0, None)
    xc = x + drift * yc ** 1.5 * h
    wid = w0 + yc * h * 0.32
    m = np.exp(-((XN - xc) / wid) ** 2) * smooth(-0.02, 0.06, yy) * (1 - smooth(0.45, 1.0, yy))
    n = noise(rng, scale, 3)
    m = m * np.clip((n - 0.15) * 1.6, 0, 1)
    cv.over(col, m * a)


@reg
def hz_nw_dallol():
    cv = Canvas(6102)
    yh, eye, f, z0, c = (0.300, 1.18, 1.05, 1.45, 0.92) if not IC else (0.250, 0.90, 1.00, 1.05, 0.86)
    sx, sy = (-0.21, yh - 0.050) if not IC else (0.10, yh - 0.055)
    KS.free_sky(cv, '#4f86c4', '#fbe2b4', '#fff2dc', horizon=yh, clouds=0.50, sun=(sx, sy, 0.026 if not IC else 0.04, '#ffd892'), glow_=0.10, shade='#c9b4a8')
    KS.hills(cv, yh - 0.016, '#b9a4b0', 0.026, 4)                                      # the escarpment of the Danakil in the haze
    KS.hills(cv, yh - 0.004, '#c9ae9e', 0.014, 7)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    kind = np.random.default_rng(62).random((200000, 3)).astype(np.float32)
    domes = ((1.50, 3.6, 0.95, 0.60), (-1.9, 5.2, 1.0, 0.70), (3.4, 7.0, 1.6, 0.9))
    if not IC:
        domes = ((3.5, 6.9, 1.35, 0.80), (5.0, 9.6, 1.9, 1.20), (1.25, 9.6, 0.95, 0.46), (-4.4, 9.4, 1.5, 0.80), (-6.4, 12.5, 2.4, 1.30), (7.6, 13.0, 2.5, 1.45), (-1.6, 12.6, 1.1, 0.45))
    chim = ((-0.98, 2.95, 0.085, 0.42), (0.93, 3.25, 0.095, 0.50), (0.28, 4.6, 0.080, 0.36), (-2.35, 4.7, 0.100, 0.56), (2.35, 4.9, 0.085, 0.44), (-0.85, 6.3, 0.090, 0.50), (1.30, 6.6, 0.085, 0.42),
            (-3.2, 7.3, 0.11, 0.62), (0.35, 8.4, 0.10, 0.52), (3.0, 10.4, 0.12, 0.66), (-1.6, 9.6, 0.11, 0.58)) if not IC else ((-0.18, 2.05, 0.110, 0.52), (0.55, 3.3, 0.095, 0.46), (-1.0, 3.6, 0.10, 0.50))

    def net(gx, gz):
        wx = gx + 0.10 * KS.samp(t0, gx * 0.30, gz * 0.30) + 0.018 * KS.samp(t2, gx * 0.8, gz * 0.8)
        wz = gz + 0.10 * KS.samp(t0, gx * 0.30 + 0.4, gz * 0.30 + 0.2) + 0.018 * KS.samp(t2, gx * 0.8 + 0.5, gz * 0.8)
        d1, b, num, qx, qz = g3_cells(wx, wz, c, 7)
        far = KS.step(10.5, 15.0, gz + 1.6 * KS.samp(t1, gx * 0.07, gz * 0.07)) if not IC else KS.step(7.0, 9.5, gz + 1.0 * KS.samp(t1, gx * 0.07, gz * 0.07))
        lev = 0.030 * np.round(1.5 * KS.samp(t0, qx * 0.13 + 0.3, qz * 0.13)) * (1 - far)
        return d1, b, num, qx, qz, far, lev

    def pool(b, num, far, gx, gz):
        """1 where water stands"""
        k = kind[num % 200000]
        rim = 0.034 + 0.040 * k[..., 1] + 0.012 * KS.samp(t1, gx * 0.9, gz * 0.9)
        return KS.step(rim, rim + 0.012, b) * (k[..., 0] > 0.22) * (1 - KS.step(0.35, 0.65, far))

    def mounds(gx, gz):
        """domes of iron-stained salt, chimneys of the hot springs"""
        h, red, ch = np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.float32)
        wob = 0.09 * KS.samp(t1, gx * 0.35, gz * 0.35)
        for (x, z, r, a) in domes:
            d = np.sqrt((gx - x) ** 2 + (gz - z) ** 2) / r + wob
            v = a * np.clip(1 - d * d, 0, 1) ** 1.15
            v = v * (1 + 0.13 * KS.samp(t0, gx * 0.45, gz * 0.45)) + 0.012 * a * np.clip(1 - d, 0, 1) * KS.samp(t1, gx * 0.9, gz * 0.9)
            red = np.maximum(red, KS.step(1.06, 0.92, d))
            h = np.maximum(h, v)
        for (x, z, r, a) in chim:
            d = np.sqrt((gx - x) ** 2 + (gz - z) ** 2) / r
            v = a * (0.72 * np.exp(-(d / 0.95) ** 2.6) + 0.28 * np.exp(-d / 1.35)) * (1 + 0.10 * KS.samp(t1, gx * 2.6, gz * 2.6))
            ch = np.maximum(ch, KS.step(3.2, 1.4, d))
            h = np.maximum(h, np.where(d < 7, v, 0))
        return h, red, ch

    def hf(gx, gz):
        d1, b, num, qx, qz, far, lev = net(gx, gz)
        w = pool(b, num, far, gx, gz)
        hm, red, ch = mounds(gx, gz)
        k = kind[num % 200000]
        ridge = (0.016 + 0.016 * k[..., 2]) * np.exp(-(b / 0.050) ** 2) * (1 - 0.75 * far) + 0.010 * (1 - far)
        crust = 0.013 * np.abs(KS.samp(t0, gx * 0.95, gz * 0.95)) + 0.0020 * KS.samp(t1, gx * 1.3, gz * 1.3)
        ground = lev + ridge + crust * (1 - 0.8 * far)
        return np.where((w > 0.5) & (hm < 0.03), lev, np.maximum(ground, lev + hm))
    cam = G3(hf, yh, eye, f, 0.5, z0, 62.0, sun=(-0.80, 0.42, 0.10), reach=1.8, steps=20, soft=0.14, ao=0.16)
    gx, gz = cam.gx, cam.gz
    d1, b, num, qx, qz, far, lev = net(gx, gz)
    hm, red, ch = mounds(gx, gz)
    wat = pool(b, num, far, gx, gz) * KS.step(0.035, 0.028, hm) * cam.land
    k = kind[num % 200000]
    n1, n2 = KS.samp(t2, gx * 0.7, gz * 0.7), KS.samp(t3, gx * 2.2, gz * 2.2)

    def ramp(t, st):
        xs, cs = [q[0] for q in st], np.array([C(q[1]) for q in st])
        return np.stack([np.interp(t, xs, cs[:, j]) for j in range(3)], -1).astype(np.float32)
    # ------------------------------------------------------------ the crust: white salt, sulphur yellow, iron
    v = np.clip(0.60 + 0.10 * KS.samp(t0, qx * 0.12, qz * 0.12) + 0.46 * (k[..., 1] - 0.5) + 0.62 * (qx + 0.25) / np.maximum(qz, 1.0), 0, 1)
    salt = ramp(np.clip(0.5 + 0.22 * n1 + 0.12 * n2, 0, 1), ((0.0, '#e2c98a'), (0.35, '#f4e6b4'), (0.7, '#fdf8e6'), (1.0, '#ffffff')))
    side = ramp(np.clip(b / 0.10, 0, 1), ((0.0, '#fffdf2'), (0.45, '#fbf2c4'), (1.0, '#f0d868')))
    alb = KS.lerp3(salt, side, 0.65 * (1 - far))
    alb = KS.lerp3(alb, ramp(v, ((0.0, '#e9ec9a'), (0.5, '#f7e98c'), (0.8, '#eaa648'), (1.0, '#c8642c'))), 0.45 * (1 - far) * KS.step(0.030, 0.10, b))
    rust = ramp(np.clip(0.50 + 0.18 * n1 + 0.10 * n2 + 0.45 * (hm / 1.2) + 0.10 * np.sin(hm * 46 + 1.5 * n1), 0, 1), ((0.0, '#8a3420'), (0.35, '#b84a2c'), (0.65, '#dc7436'), (0.88, '#f0a84c'), (1.0, '#fadc86')))
    alb = KS.lerp3(alb, rust, red * KS.step(0.012, 0.10, hm))
    tip = ramp(np.clip(hm / 0.5 + 0.10 * n2, 0, 1), ((0.0, '#f8d45a'), (0.30, '#fdeea0'), (0.6, '#fffae4'), (1.0, '#ffffff')))
    alb = KS.lerp3(alb, tip, ch * (1 - red))
    polyg = np.exp(-(np.abs(b) / 0.030) ** 2) * far
    alb = KS.lerp3(alb, '#fffaf0', far)
    alb = alb * (1 - 0.16 * polyg)[..., None]
    col = cam.lit(alb, '#ffeac4', '#c2c6e6', 0.98, 0.90 + 0.55 * ch * (1 - red) + 0.22 * red)
    col = KS.lerp3(col, '#f9e4c0', np.clip(cam.fog(26.0, 1.3), 0, 0.93))
    cam.put(cv, col)
    # ------------------------------------------------------------ the acid ponds: lemon, lime, emerald, turquoise; paler where they are shallow
    deep = ramp(1 - v, ((0.0, '#e8862a'), (0.12, '#f4b428'), (0.30, '#fbe233'), (0.46, '#e4ea3e'), (0.60, '#9fdc4a'), (0.74, '#3cc878'), (0.88, '#22b896'), (1.0, '#34bcc0')))
    dep = KS.step(0.04, 0.34, b + 0.02 * n1)
    deep = KS.lerp3(np.clip(deep * 1.06 + 0.10, 0, 1), deep * C('#8fd2c4'), 0.62 * dep)
    deep = deep * (1 + 0.11 * KS.samp(t1, gx * 0.55, gz * 0.55) * KS.step(12, 5, gz))[..., None]
    terr = KS.step(0.0, 0.6, np.sin(np.minimum(b, 0.20) * 150 + 2.0 * n1)) * KS.step(0.20, 0.08, b)
    deep = deep * (1 + 0.16 * terr * KS.step(9, 4, gz))[..., None]
    shore = KS.step(0.135, 0.07, b + 0.010 * n2)
    deep = KS.lerp3(deep, '#fbf3b0', 0.62 * shore)
    deep = deep * (0.74 + 0.30 * cam.sh)[..., None]
    deep = KS.lerp3(deep, '#f5dfb4', np.clip(cam.fog(30.0, 1.3), 0, 0.7))
    if not IC:                                                                         # the caravan far out on the salt, before the ponds mirror the sky
        for i, xx in enumerate((0.585, 0.655, 0.722, 0.790, 0.860, 0.930, 1.000)):
            zz = 21.0 + 0.4 * i
            y = cam.p(0, 0.0, zz)[1]
            u = 0.058 if i < 6 else 0.040
            cv.mul(blur(poly([(xx - 0.4 * u, y - 0.002), (xx + 0.3 * u, y - 0.002), (xx + 1.5 * u, y + 0.006), (xx + 0.5 * u, y + 0.007)]), 0.0016), 0.42)
            g3_camel(cv, xx - (0.012 if i == 6 else 0), y + 0.001, u, -1, ('#6e4c36', '#7c5a40', '#5e4230', '#84624a')[i % 4], i, load=i < 6, cloth=('#b0483a', '#c8883a', '#4a6a8a')[i % 3])
            if i < 5:
                cv.over('#5a4636', line([(xx + 0.024, y - u * 0.62), (xx + 0.0335, y - u * 0.90)], 0.0014) * 0.7)
        for xx, y_ in ((0.532, 0.0), (0.897, 0.0008)):                                     # Afar men with their sticks
            y, s = cam.p(0, 0, 21.0)[1] + 0.002 + y_, 0.044
            J = {'h': (0.02, 0.90), 'n': (0.0, 0.79), 'p': (0.0, 0.48), 'a1': [(0.10, 0.64), (0.20, 0.60)], 'a2': [(-0.05, 0.62), (0.02, 0.50)], 'l1': [(0.08, 0.25), (0.12, 0.02)], 'l2': [(-0.05, 0.25), (-0.14, 0.02)]}
            g3_fig(cv, xx, y, s, -1, J, '#f4ead8', legc='#e8d8bc', armc='#7a5038', skin='#6a4430', feet='#5a3a28', tw=0.22, mid=lambda: cv.over('#1c1410', ell(xx - 0.01 * s, y - 0.935 * s, 0.085 * s, 0.07 * s)))
            cv.over('#4a3626', line([(xx - 0.22 * s, y), (xx - 0.18 * s, y - 0.86 * s)], 0.0014) * 0.9)
    w = cam.water(cv, wat, deep, 0.0, amp=0.40, near=0.20, far=0.60, big=0.8, glint=0.10, gcol='#fff6d0')
    pd, pb, pn, _, _ = g3_cells(gx, gz, 0.105, 13)                                       # plates of salt that grow out of the shallow water
    pk = kind[(pn * 7 + 13) % 200000]
    near_ = 0.60 * KS.step(0.24, 0.07, b) + 0.34 * KS.step(0.3, 0.9, KS.samp(t0, gx * 0.55, gz * 0.55))
    pl = KS.step(0.050, 0.044, pd * (1.0 + 0.9 * pk[..., 1])) * (pk[..., 0] < near_ * (k[..., 2] > 0.25)) * KS.step(11, 7, gz) * (wat > 0.5)
    pl = blur(pl.astype(np.float32), 0.0008)
    cv.mul(np.clip(shift(pl, 0.0028, 0.0034) - pl, 0, 1) * wat, 0.42)
    cv.over(KS.lerp3('#fff0a0', '#fffdf0', np.clip(0.4 + 0.5 * n2, 0, 1)), pl * 0.92)
    cv.mul(np.clip(pl - shift(pl, -0.0018, -0.0022), 0, 1), 0.30)
    line_ = np.clip(blur(wat, 0.0016) - blur(wat, 0.0050), 0, 1)
    cv.add('#fffbe0', np.clip(np.abs(blur(wat, 0.0010) - 0.5) < 0.30, 0, 1).astype(np.float32) * KS.step(9, 4, gz) * 0.32)                      # the bright edge of the water
    cv.mul(line_ * KS.step(9, 3, gz), 0.35)
    glit = np.exp(-((XN - sx - 0.02) / (0.05 + 0.20 * np.clip(YN - yh, 0, 1))) ** 2) * np.exp(-np.clip(YN - yh, 0, 1) / 0.34)
    cv.add('#ffe2a0', wat * glit * np.clip(0.55 + 0.5 * w, 0, 1.3) * 0.75)
    if not IC:                                                                         # in the quiet ponds a hot spring boils up from below
        r2 = np.random.default_rng(23)
        lab = np.where((wat > 0.5) & (gz < 6.0), num, -1)
        ids, cnt = np.unique(lab, return_counts=True)
        for n_, c_ in zip(ids, cnt):
            if n_ < 0 or c_ < 5000 or kind[n_ % 200000, 2] > 0.25:
                continue
            ys, xs = np.nonzero(lab == n_)
            px, py = float(XN[ys, xs].mean()), float(YN[ys, xs].mean())
            if not (XMIN + 0.05 < px < XMAX - 0.05 and py < 0.96):
                continue
            z = f * eye / (py - yh)
            R = 0.155 * f / z
            t = 0.62 * eye / z + 0.12                                                    # how round a circle on the water looks from here
            here = blur((lab == n_).astype(np.float32), 0.0015)
            cv.over('#f4ffd8', blur(ell(px, py, 0.62 * R, 0.62 * R * t), 0.25 * R) * here * 0.55)
            for q, a in ((0.42, 0.62), (0.70, 0.48), (1.02, 0.36), (1.42, 0.24)):
                cv.add('#ffffff', ring(px, py, R * q, R * q * t, 0.0022) * here * a)
                cv.mul(ring(px, py + 0.0030, R * q, R * q * t, 0.0022) * here, 0.34 * a / 0.62)
            for m in range(16):
                a, q = 6.28 * r2.random(), 0.36 * R * r2.random() ** 0.6
                bx, by, rr = px + q * math.cos(a), py + q * t * math.sin(a), (0.05 + 0.07 * r2.random()) * R
                cv.mul(ell(bx, by + 0.35 * rr, rr, 0.55 * rr) * here, 0.30)
                cv.over('#fbffe6', ell(bx, by, rr, 0.62 * rr) * here * 0.80)
                cv.over('#ffffff', ell(bx - 0.25 * rr, by - 0.18 * rr, 0.36 * rr, 0.20 * rr) * here)
            KS.puff(cv, px, py - 0.10 * R, 0.55 * R, 6, '#ffffff', (0.30 * R, -0.62 * R), 0.34)
    # ------------------------------------------------------------ steam from the chimneys, bent by the morning wind
    for i, (x, z, r, a) in enumerate(sorted(chim, key=lambda q: -q[1])):
        px, py = cam.p(x, a * 0.98 + 0.0, z)
        k_ = f / z
        cam.stand(cv, z - 0.05, lambda: (KS.puff(cv, px, py - 0.02 * k_, 0.17 * k_, 7, '#ffffff', (0.085 * k_, -0.170 * k_), 0.55), None))
    return fin(cv, 'jade')


# ============================================================== 3. Sossusvlei (Deadvlei)
@reg
def hz_nw_sossusvlei():
    cv = Canvas(6103)
    rng = cv.rng
    nA = noise(rng, 30, 2)
    nB = noise(rng, 6, 3)
    cv.fill(stops([(0, '#0a2068'), (0.3, '#173c9a'), (0.62, '#2a5cbc')]))
    pan = 0.67 if IC else 0.64
    # distant dunes in the side strips
    if not IC:
        for (px, py, wl, wr) in ((-0.14, 0.36, 0.3, 0.32), (1.16, 0.30, 0.3, 0.3)):
            m = spoly([(px - wl, pan + 0.01), (px - wl * 0.4, py + 0.12), (px, py), (px + wr * 0.4, py + 0.1),
                       (px + wr, pan + 0.01)], 8)
            col = mixc(vgrad('#f0a066', '#c86a3a', py, pan), '#9aa8d0', 0.22)
            cv.over(col, m)
            sh = m * (XN > px + (YN - py) * 0.6)
            cv.over('#8a4a3a', sh * 0.55)
    # the big dune
    if IC:
        crest = [(-0.3, 0.6), (0.0, 0.5), (0.2, 0.38), (0.42, 0.25), (0.56, 0.19), (0.64, 0.17), (0.74, 0.2),
                 (0.92, 0.3), (1.1, 0.38), (1.4, 0.45)]
        are = [(0.64, 0.17), (0.7, 0.3), (0.8, 0.45), (0.9, 0.58), (0.98, pan + 0.02)]
    else:
        crest = [(-0.42, 0.6), (-0.15, 0.52), (0.1, 0.40), (0.34, 0.25), (0.5, 0.155), (0.6, 0.12), (0.7, 0.155),
                 (0.88, 0.27), (1.05, 0.36), (1.42, 0.45)]
        are = [(0.6, 0.12), (0.66, 0.25), (0.75, 0.40), (0.86, 0.53), (0.97, pan + 0.02)]
    cpts = cr(crest, 8)
    dm = poly(cpts + [(1.5, pan + 0.05), (-0.5, pan + 0.05)])
    apts = cr(are, 8)
    shadow = poly(apts + [(1.5, pan + 0.05), (1.5, -0.1)]) * dm
    lit = vgrad('#f39a52', '#d26a34', 0.12, pan)
    ripple = 0.5 + 0.5 * np.sin(YN * 260 + XN * 40 + nB * 18)
    lit = lit * (1 - 0.06 * smooth(0.6, 1.0, ripple))[..., None] * (1 + (nA[..., None] - 0.5) * 0.06)
    cv.over(lit, dm)
    shc = vgrad('#7a2c1c', '#a4482c', 0.12, pan)
    cv.over(shc, shadow)
    crestline = lines([(cpts, 0.004 if not IC else 0.008)], soft=0.8)
    cv.over('#ffc58a', crestline * (1 - shadow) * 0.6)
    cv.over('#5a2014', lines([(apts, 0.003 if not IC else 0.006)], soft=1.0) * 0.4)
    toe = np.clip(1 - np.abs(YN - pan + 0.01) / 0.03, 0, 1) * dm
    cv.over('#e8b484', toe * 0.4)
    # ---- the white clay pan with polygon cracks
    yhp, hcp = (0.50, 0.5) if not IC else (0.52, 0.48)
    r0, gx, z, seeds, idx, d1, d2 = ground_cells(rng, yhp, hcp, pan - 0.01, 0.08 if not IC else 0.13)
    base_ = stops([(pan, '#f0d8c2'), (pan + 0.05, '#ebe5d8'), (1.0, '#f4f1ea')])[r0:]
    nn = noise(rng, 50, 2)[r0:]
    base_ = base_ * (0.96 + 0.06 * nn[..., None]) * (1 - 0.06 * (d1 / 0.1))[..., None]
    crk = np.clip((0.004 - (d2 - d1) * 0.5) / (z / U) + 0.5, 0, 1) * 0.55
    base_ = base_ * (1 - crk[..., None]) + C('#9a8a7a') * crk[..., None]
    edge = pan + 0.006 * (n1(rng, 0.1, 2) - 0.5)
    pm = np.clip((YN[r0:] - edge[None, :]) * U / 1.4 + 0.5, 0, 1)
    place(cv, r0, base_, pm)
    # ---- the dead camel-thorn trees and their long morning shadows
    if IC:
        trees = [(0.47, 0.88, 0.50, 0.15, 6111)]
    else:
        trees = [(-0.13, 0.715, 0.15, 0.1, 6121), (0.15, 0.76, 0.22, -0.2, 6122), (0.47, 0.875, 0.47, 0.12, 6123),
                 (0.80, 0.79, 0.30, -0.1, 6124), (1.13, 0.705, 0.13, 0.2, 6125)]
    for (x, b, h, lean, sd) in trees:
        r = np.random.default_rng(sd)
        segs = thorn_tree(r, x, b, h, lean, depth=3 if not IC else 2)
        if IC:
            segs = [(p, w * 1.4) for p, w in segs]
        k1, k2 = 1.7, 0.14
        sh = tf_segs(segs, lambda p: (p[0] + (b - p[1]) * k1, b + (b - p[1]) * k2), 0.8)
        sm = blur(lines(sh, soft=0.8), 0.002) * pm_full(pm, r0)
        cv.over('#8f93a8', sm * 0.55)
        tm = lines(segs, soft=0.7)
        cv.over('#1e1512', tm)
        rim = np.clip(tm - shift(tm, 0.004 if not IC else 0.01, 0.0), 0, 1)
        cv.over('#b86a44', rim * 0.45)
    return fin(cv, 'jade')


# ============================================================== 4. Avenue of the Baobabs
def baobab(rng, x, base, h, hw, flip=False):
    """Baobab: straight smooth trunk, small flat crown of stubby branches. Returns (polys, lines, ells)."""
    f = (lambda p: (p[0], 2 * base - p[1])) if flip else (lambda p: p)
    top = base - h * 0.86
    left, right = [], []
    for i in range(7):
        t = i / 6.0
        y = base - (base - top) * t
        wv = hw * (1.2 - 0.42 * t + 0.08 * math.sin(t * 3.0)) * (1 + 0.03 * (rng.random() - 0.5))
        left.append((x - wv, y))
        right.append((x + wv, y))
    trunk = left + [(x - hw * 0.45, top - hw * 0.3), (x + hw * 0.45, top - hw * 0.3)] + right[::-1]
    ll, el = [], []
    nb = 7 + int(rng.random() * 3)
    for i in range(nb):
        fr = (i + 0.5) / nb
        ang = math.radians(158 - 136 * fr + (rng.random() - 0.5) * 14)
        sx = x + (fr - 0.5) * hw * 1.0
        L = h * (0.06 + 0.05 * rng.random()) * (1.0 - 0.3 * abs(fr - 0.5))
        p0 = (sx, top + hw * 0.15)
        p1 = (sx + L * math.cos(ang), p0[1] - L * math.sin(ang) * 0.75)
        ll.append(([p0, p1], hw * 0.30))
        for k in range(2):
            a2 = ang + (k - 0.5) * 1.0
            L2 = L * 0.5
            p2 = (p1[0] + L2 * math.cos(a2), p1[1] - L2 * abs(math.sin(a2)) * 0.8)
            ll.append(([p1, p2], hw * 0.12))
            if rng.random() < 0.6:
                el.append((p2[0], p2[1], hw * (0.18 + 0.15 * rng.random()), hw * 0.12))
    trunk = [f(p) for p in trunk]
    ll = [([f(p) for p in pts], w) for pts, w in ll]
    el = [(f((a, b))[0], f((a, b))[1], c, d) for (a, b, c, d) in el]
    return [trunk], ll, el


def zebu_cart(x, base, s):
    el = [(x - 0.55 * s, base - 0.55 * s, 0.32 * s, 0.17 * s), (x - 0.62 * s, base - 0.74 * s, 0.09 * s, 0.08 * s),
          (x - 0.95 * s, base - 0.66 * s, 0.11 * s, 0.07 * s), (x + 0.35 * s, base - 0.32 * s, 0.32 * s, 0.32 * s),
          (x + 0.42 * s, base - 1.0 * s, 0.07 * s, 0.07 * s)]
    ln = [([(x - 0.78 * s, base - 0.5 * s), (x - 0.78 * s, base)], 0.07 * s),
          ([(x - 0.35 * s, base - 0.5 * s), (x - 0.35 * s, base)], 0.07 * s),
          ([(x - 0.25 * s, base - 0.55 * s), (x + 0.1 * s, base - 0.6 * s)], 0.05 * s),
          ([(x + 0.42 * s, base - 0.92 * s), (x + 0.42 * s, base - 0.72 * s)], 0.1 * s)]
    pl = [[(x + 0.05 * s, base - 0.45 * s), (x + 0.85 * s, base - 0.45 * s), (x + 0.8 * s, base - 0.8 * s),
           (x + 0.1 * s, base - 0.8 * s)]]
    return el, ln, pl


@reg
def hz_nw_baobabs():
    cv = Canvas(6104)
    rng = cv.rng
    yh = 0.70 if IC else 0.585
    sky = [(0, '#4c3474'), (yh * 0.38, '#a24a78'), (yh * 0.72, '#ec7448'), (yh - 0.02, '#ffbe6a'), (yh + 0.02, '#ffd690')]
    cv.fill(stops(sky))
    cn = noise(rng, 4, 3)
    cl = smooth(0.55, 0.75, cn) * np.clip(1 - np.abs(YN - yh * 0.35) / (yh * 0.16), 0, 1)
    cv.over('#ff9c78', cl * 0.55)
    cv.over('#6a3a6a', smooth(0.6, 0.8, cn) * np.clip(1 - np.abs(YN - yh * 0.18) / (yh * 0.1), 0, 1) * 0.4)
    sx, sy = (0.62, yh - 0.07) if IC else (0.44, yh - 0.045)
    sun(cv, sx, sy, 0.05 if IC else 0.032, core='#fff4d0', halo='#ffb060', glow=0.9, spread=6)
    top = yh - 0.004 - 0.016 * n1(rng, 0.06, 3)
    cv.over('#7a3e52', under(top))
    g = stops([(yh, '#5a3438'), (yh + 0.1, '#3e2629'), (1.0, '#2a1a1c')])
    cv.over(g, band(yh, 1.1))
    if IC:
        trees = [(0.20, 0.95, 0.80, 0.072), (0.43, 0.87, 0.62, 0.058), (0.615, 0.82, 0.48, 0.045),
                 (0.755, 0.785, 0.36, 0.034), (0.865, 0.76, 0.27, 0.026), (0.95, 0.745, 0.2, 0.02)]
        trees = [(x, b, h, w, 1.0 + i * 0.6) for i, (x, b, h, w) in enumerate(trees)]
        water = None
    else:
        hc = (1.0 - yh) * 1.18
        # flooded paddies either side of the road, with the sunset sky reflected
        wm = sub(band(yh + 0.02, 1.1), poly([(0.15, 1.05), (0.85, 1.05), (0.512, yh), (0.488, yh)]))
        wn = noise(rng, 9, 2)
        wm = wm * smooth(0.32, 0.44, wn + (YN - yh) * 0.4) * smooth(yh + 0.06, yh + 0.11, YN)
        water = wm
        refl = stops_y(sky, 2 * yh - YN) * 0.92
        cv.over(refl, wm)
        d = np.sqrt((XN - sx) ** 2 + ((YN - (2 * yh - sy)) * 0.5) ** 2)
        cv.add('#ffb060', np.clip(1 - d / 0.3, 0, 1) ** 2 * wm * 0.7)
        # grass bunds between the paddies
        dk = []
        for yy in (0.63, 0.69, 0.77, 0.89):
            ww = 0.003 + (yy - yh) * 0.02
            dk.append(([(XMIN - 0.1, yy + 0.004), (0.5 - (yy - yh) * 0.9, yy)], ww))
            dk.append(([(0.5 + (yy - yh) * 0.9, yy), (XMAX + 0.1, yy - 0.004)], ww))
        road = poly([(0.20, 1.05), (0.80, 1.05), (0.508, yh), (0.492, yh)])
        rc = stops([(yh, '#e8a070'), (yh + 0.1, '#a85a3c'), (1.0, '#7a3c2a')])
        rc = rc * (1 + (noise(rng, 40, 2)[..., None] - 0.5) * 0.15)
        cv.over(rc, road)
        cv.add('#ffb070', road * np.clip(1 - np.abs(XN - 0.5) / 0.12, 0, 1) * np.clip(1 - (YN - yh) / 0.25, 0, 1) * 0.35)
        trees = []
        for k, zz in enumerate((1.22, 1.75, 2.4, 3.2, 4.4, 6.0, 8.2, 11.5, 16.0)):
            for side in (-1, 1):
                if k > 2 and rng.random() < 0.2:
                    continue
                zj = zz * (1 + (rng.random() - 0.5) * 0.12)
                gx = side * (0.46 + 0.07 * rng.random()) + (0.03 if side > 0 else 0)
                x = 0.5 + gx / zj
                b = yh + hc / zj
                h = 0.80 * (0.78 + 0.34 * rng.random()) / zj
                trees.append((x, b, h, 0.060 * (0.85 + 0.3 * rng.random()) / zj, zj))
        trees.sort(key=lambda t: -t[4])
        zc = 4.9
        el, ln, pl = zebu_cart(0.515, yh + hc / zc, 0.05)
        cm = union(ells(el), lines(ln), polys(pl))
        cv.add('#ffb070', blur(cm, 0.03) * 0.5)
        cv.over('#3a2228', cm)
    cv.add('#ff9a58', np.clip(1 - np.abs(YN - yh) / 0.12, 0, 1) ** 2 * 0.25)
    for (x, b, h, hw, zz) in trees:
        r = np.random.default_rng(int(x * 1000) + 7)
        pl, ll, el = baobab(r, x, b, h, hw)
        m = union(polys(pl), lines(ll), ells(el))
        fog = np.clip((zz - 1.2) / 14.0, 0, 1) ** 0.6 * 0.75
        col = mixc('#2e1c22', '#c66a6a', fog)
        if water is not None and zz < 4.0:
            r2 = np.random.default_rng(int(x * 1000) + 7)
            pl2, ll2, el2 = baobab(r2, x, b, h, hw, flip=True)
            mr = union(polys(pl2), lines(ll2), ells(el2)) * water
            cv.over(mixc('#2a1820', '#a85a5a', fog), mr * 0.8)
        cv.over(col, m)
        sdir = 1 if x < sx else -1
        rim = np.clip(m - shift(m, -sdir * max(0.003, hw * 0.12), 0.002), 0, 1)
        cv.over('#ff9a58', rim * (0.7 - fog * 0.5))
        trunk_lit = polys(pl) * np.clip(1 - np.abs(XN - (x + sdir * hw * 0.55)) / (hw * 0.6), 0, 1)
        cv.over('#7a4040', trunk_lit * 0.35 * (1 - fog))
    return fin(cv, 'jade')


# ============================================================== 5. Zhangjiajie
def pillar_pts(rng, cx, base, top, w):
    """Quartz-sandstone pillar: near-vertical sides that step in and out, a rounded cap. -> (points, cap info)."""
    n = 16
    ph = rng.random() * 6.28
    L, R = [], []
    wl, wr = w / 2, w / 2
    for i in range(n + 1):
        t = i / float(n)
        y = base + (top - base) * t
        if rng.random() < 0.3:
            wl *= 0.82 + 0.36 * rng.random()
        if rng.random() < 0.3:
            wr *= 0.82 + 0.36 * rng.random()
        wl = min(max(wl, w * 0.32), w * 0.62)
        wr = min(max(wr, w * 0.32), w * 0.62)
        taper = 1 - 0.22 * t ** 2
        sway = w * 0.10 * math.sin(t * 2.6 + ph)
        L.append((cx + sway - wl * taper, y))
        R.append((cx + sway + wr * taper, y))
    a, b = L[-1], R[-1]
    mx, wt = (a[0] + b[0]) / 2, b[0] - a[0]
    cap = [(a[0] + wt * 0.12, top - wt * 0.12), (mx, top - wt * 0.17), (b[0] - wt * 0.12, top - wt * 0.11)]
    return L + cap + R[::-1], (mx, top - wt * 0.1, wt), (L, R)


def pines(rng, x, y, wt, s, n=3):
    """Flat-topped pines crowded on a pillar top: ellipses (canopy tiers) and lines (trunks)."""
    el, ll = [], []
    for i in range(n):
        px = x + (i - (n - 1) / 2.0) * wt * 0.85 / max(1, n - 1) + (rng.random() - 0.5) * wt * 0.1
        sz = s * (0.65 + 0.6 * rng.random())
        py = y + sz * 0.1
        tx = px + (rng.random() - 0.5) * sz * 0.4
        ll.append(([(px, py + sz * 0.1), (tx, py - sz * 0.95)], sz * 0.07))
        for (dy, rx, ry) in ((0.42, 0.58, 0.13), (0.68, 0.46, 0.12), (0.92, 0.3, 0.10)):
            el.append((px + (tx - px) * dy + (rng.random() - 0.5) * sz * 0.1, py - sz * dy, sz * rx, sz * ry))
    for i in range(5):
        el.append((x + (rng.random() - 0.5) * wt * 0.9, y + s * 0.08, s * 0.3, s * 0.16))
    return el, ll


@reg
def hz_nw_zhangjiajie():
    cv = Canvas(6105)
    rng = cv.rng
    cv.fill(stops([(0, '#94a89e'), (0.3, '#c2ccbc'), (0.6, '#e2e6d6'), (1.0, '#eef0e4')]))
    d = np.sqrt((XN - 0.15) ** 2 + (YN - 0.1) ** 2)
    cv.add('#fff4dc', np.clip(1 - d / 0.8, 0, 1) ** 2 * 0.45)
    nS = noise(rng, 60, 2)
    nG = noise(rng, 14, 2)
    crack = n1(rng, 0.01, 2)[None, :]
    if IC:
        layers = [
            dict(n=7, top=(0.32, 0.5), base=0.75, w=(0.06, 0.10), col='#b0bcb0', haze=0.7, mist=0.70),
            dict(n=0, explicit=[(0.20, 0.30, 0.20), (0.80, 0.36, 0.17), (0.52, 0.13, 0.24)], base=1.1, haze=0.0,
                 mist=0.98),
        ]
    else:
        layers = [
            dict(n=17, top=(0.24, 0.44), base=0.62, w=(0.035, 0.07), col='#c3ccc2', haze=0.8, mist=0.58),
            dict(n=12, top=(0.18, 0.42), base=0.72, w=(0.05, 0.09), col='#a6b2a4', haze=0.58, mist=0.68),
            dict(n=8, top=(0.14, 0.36), base=0.86, w=(0.07, 0.12), col='#86928a', haze=0.34, mist=0.82),
            dict(n=0, explicit=[(-0.15, 0.03, 0.24), (0.10, 0.17, 0.13), (0.31, 0.06, 0.21), (0.48, 0.25, 0.10),
                                (0.68, 0.12, 0.18), (0.87, 0.33, 0.10), (1.13, 0.05, 0.22)], base=1.15, haze=0.0,
                 mist=0.99),
        ]
    for li, L_ in enumerate(layers):
        if L_['n']:
            xs = np.linspace(XMIN - 0.02, XMAX + 0.02, L_['n']) + (rng.random(L_['n']) - 0.5) * (XMAX - XMIN) / L_['n'] * 0.8
            specs = [(x, L_['top'][0] + (L_['top'][1] - L_['top'][0]) * rng.random(),
                      L_['w'][0] + (L_['w'][1] - L_['w'][0]) * rng.random()) for x in xs]
        else:
            specs = L_['explicit']
        for (x, top, w) in specs:
            pts, (tx, ty, wt), (Ls, Rs) = pillar_pts(rng, x, L_['base'], top, w)
            m = poly(pts)
            el, ll = pines(rng, tx, ty, wt, w * (0.5 if L_['haze'] else (0.55 if not IC else 0.62)), n=3 + int(rng.random() * 3))
            pm = union(ells(el), lines(ll))
            hz = L_['haze']
            tl = np.clip((XN - (x - w / 2)) / w, 0, 1)
            if hz > 0:
                rock = col3(L_['col']) * (1.08 - 0.22 * smooth(0.3, 1.0, tl))[..., None]
                cv.over(rock, m)
                cv.over(mixc('#30503a', L_['col'], hz * 0.9), pm)
            else:
                rock = tex(mixc('#b8b09e', '#8a887c', smooth(0.4, 0.7, nG)), nS, 0.3)
                rock = rock * (1 - 0.25 * smooth(0.7, 0.9, crack) * smooth(0.45, 0.7, nG))[..., None]
                bed = 0.5 + 0.5 * np.sin(YN * 55 + nS * 0.8 + XN * 0.6)
                rock = rock * (1 - 0.22 * smooth(0.93, 1.0, bed) * smooth(0.4, 0.6, nG))[..., None]
                xe = x - w * 0.08 + w * 0.12 * rng.random()
                rock = rock * (0.78 + 0.32 * smooth(xe + 0.004, xe - 0.004, XN + (YN - 0.5) * 0.02))[..., None]
                rock = mixc(rock, '#9a7a5c', smooth(0.66, 0.8, nS) * 0.3)
                rock = rock * (1.3 - 0.75 * smooth(0.15, 1.0, tl))[..., None]
                rock = mixc(rock, '#dfe4d8', np.clip((YN - 0.45) / 0.55, 0, 1) * 0.6)
                cv.shape(m, rock, bevel=0.014, gloss=0.05, shadow=0.0, outline=0.3, ow=0.004, grad=0.0)
                # moss streaks and shrubs clinging to the ledges
                moss = m * smooth(0.6, 0.72, nG * 0.6 + crack * 0.4) * (YN < 0.75)
                cv.over('#4e6e44', moss * 0.45)
                lel, lll = [], []
                for k in range(8):
                    i = 2 + int(rng.random() * 12)
                    side = Ls if rng.random() < 0.5 else Rs
                    px, py = side[i]
                    if py > 0.8:
                        continue
                    sgn = -1 if side is Ls else 1
                    s_ = w * (0.12 + 0.1 * rng.random())
                    lll.append(([(px, py), (px + sgn * s_ * 0.6, py - s_ * 0.8)], s_ * 0.12))
                    lel.append((px + sgn * s_ * 0.6, py - s_ * 0.85, s_ * 0.55, s_ * 0.18))
                    lel.append((px + sgn * s_ * 0.5, py - s_ * 1.1, s_ * 0.35, s_ * 0.13))
                cv.shape(union(ells(lel), lines(lll)), '#355a36', bevel=0.004, gloss=0.1, shadow=0.15, outline=0.3,
                         ow=0.003)
                pc = vgrad('#4a7646', '#1c3a22', ty - w * 0.6, ty + w * 0.1)
                cv.shape(pm, pc, bevel=0.006, gloss=0.15, shadow=0.2, outline=0.35, ow=0.003)
        mb = L_['mist']
        mm = smooth(mb - (0.22 if li < len(layers) - 1 else 0.32), mb, YN)
        mm = mm * np.clip(0.55 + (noise(rng, 6, 3) - 0.5) * 1.4, 0, 1)
        cv.over('#eef1ea', mm * 0.92)
    if not IC:
        birds(cv, [(0.395, 0.36)], 0.016, col='#2e3430', w=0.0035)
    return fin(cv, 'jade')


# ============================================================== 6. Zhangye Danxia
DANXIA = ['#b4462f', '#c8523a', '#d7823c', '#e09a4c', '#d7b45a', '#e6d7b9', '#d79688', '#966e82', '#96a082',
          '#a83c34', '#e8c070']
DANXIA_P = [0.16, 0.12, 0.14, 0.08, 0.12, 0.1, 0.08, 0.07, 0.04, 0.05, 0.04]


def voxel(cv, hf, cf, yh, cam, z0, z1, k=0.004):
    """Front-to-back column ray cast of a height field (a voxel-space landscape).
    hf(gx, gz) -> heights; cf(gx, gz, h) -> (n, 3) colours.  Screen x = 0.5 + gx / z, y = yh + (cam - h) / z."""
    ybuf = np.full(W, H, dtype=np.int64)
    img = cv.img
    z = z0
    while z < z1:
        gx = (XS - 0.5) * z
        gz = np.full_like(gx, z)
        h = hf(gx, gz)
        yr = np.clip(np.ceil((yh + (cam - h) / z) * (U - 1)), 0, H).astype(np.int64)
        upd = yr < ybuf
        if upd.any():
            cols = np.nonzero(upd)[0]
            c = np.asarray(cf(gx[cols], gz[cols], h[cols]), np.float32)
            r0, r1 = int(yr[cols].min()), int(ybuf[cols].max())
            rr = np.arange(r0, r1)[:, None]
            fill = (rr >= yr[cols][None, :]) & (rr < ybuf[cols][None, :])
            sub_ = img[r0:r1, cols]
            img[r0:r1, cols] = np.where(fill[..., None], c[None, :, :], sub_)
            ybuf[cols] = yr[cols]
        z *= 1 + k
    return ybuf


@reg
def hz_nw_zhangye_danxia():
    cv = Canvas(6106)
    rng = cv.rng
    yh = 0.27 if IC else 0.35
    cv.fill(stops([(0, '#5878b4'), (yh * 0.5, '#9cb0c8'), (yh * 0.85, '#efd4a6'), (yh, '#f6c486')]))
    if not IC:
        sun(cv, -0.17, yh - 0.05, 0.03, core='#fff2d0', halo='#ffc070', glow=0.7, spread=6)
    # the snowy Qilian range, faint on the horizon
    q = yh + 0.004 - 0.05 * n1(rng, 0.1, 4) ** 1.6
    if IC:
        q = q + 0.12
    qm = under(q)
    cv.over('#c6bcd2', qm * 0.55)
    cv.over('#f6ece6', qm * smooth(0.0, 0.02, -(YN - q[None, :] - 0.016)) * 0.45)
    if IC:
        # the button: three rolling ridges in bold tilted bands
        pal = [C(c) for c in ('#b4402c', '#e0883c', '#e8c060', '#f0e2c4', '#9a6a8a', '#c8503a', '#e0a050', '#d88a80')]
        tilt = math.radians(20)
        for (cm, amp, bw, sd) in ((0.52, 0.16, 0.045, 1), (0.72, 0.22, 0.055, 2), (0.95, 0.27, 0.07, 3)):
            r = np.random.default_rng(6160 + sd)
            crest = humps(r, cm, amp, 0.3, 0.46, sharp=0.3)
            m = under(crest)
            slope = np.gradient(crest, XS)[None, :]
            dy = YN - crest[None, :]
            st = ((YN - cm) * math.cos(tilt) + XN * math.sin(tilt) + 0.55 * (crest[None, :] - cm)) / bw + sd * 1.7
            i0 = np.floor(st).astype(int)
            fr = st - i0
            ca = np.array(pal)[i0 % len(pal)]
            cb = np.array(pal)[(i0 + 1) % len(pal)]
            col = ca + (cb - ca) * smooth(0.88, 1.0, fr)[..., None]
            lam = np.clip(1.0 - 0.8 * np.clip(slope, -1, 1) * np.exp(-dy / 0.12), 0.45, 1.35)
            col = col * lam[..., None]
            col = mixc(col, '#3a4a8a', np.clip((1 - lam) * 1.2, 0, 1) * 0.4)
            cv.over(np.clip(col, 0, 1), m)
            cv.mul(np.clip(1 - dy / 0.012, 0, 1) * m * 0.25)
        return fin(cv, 'jade')
    gA = gsample(rng, 64, 2.2)
    gB = gsample(rng, 64, 1.4)
    gC = gsample(rng, 64, 0.9)
    gW = gsample(rng, 64, 1.6)
    sA = 1.7 if not IC else 0.9

    def ridge(g, gx, gz, sc):
        n = np.clip((gnoise(g, gx, gz, sc) - 0.5) * 2.6 + 0.5, 0, 1)
        return (1 - np.abs(2 * n - 1)) ** 1.15

    def hf(gx, gz):
        return 0.44 * (0.55 * ridge(gA, gx, gz, sA) + 0.25 * ridge(gB, gx + 3.1, gz, sA * 2.3)
                       + 0.07 * ridge(gC, gx, gz + 5.3, sA * 6.5) + 0.13 * gnoise(gW, gx * 0.5, gz * 0.5, 1.0))
    pal = np.array([C(c) for c in DANXIA])
    seq = rng.choice(len(DANXIA), 128, p=np.array(DANXIA_P) / sum(DANXIA_P))
    Lv = np.array([-0.82, 0.30, 0.40])
    Lv = Lv / np.linalg.norm(Lv)
    tan_e = Lv[2] / math.hypot(Lv[0], Lv[1])
    sdir = (Lv[0] / math.hypot(Lv[0], Lv[1]), Lv[1] / math.hypot(Lv[0], Lv[1]))
    sky_h = C('#f0caa0')
    blue = C('#3a4a8a')
    z1 = 14.0 if not IC else 6.0
    bands = 46.0 if not IC else 13.0

    def cf(gx, gz, h):
        e = 0.008
        hx = (hf(gx + e, gz) - hf(gx - e, gz)) / (2 * e)
        hz = (hf(gx, gz + e) - hf(gx, gz - e)) / (2 * e)
        nrm = np.sqrt(hx * hx + hz * hz + 1)
        lam = np.clip((-hx * Lv[0] - hz * Lv[1] + Lv[2]) / nrm, 0, 1)
        # cast shadows from the low evening sun
        sh = np.zeros_like(h)
        for d in (0.02, 0.05, 0.09, 0.15, 0.24, 0.36):
            hh = hf(gx + sdir[0] * d, gz + sdir[1] * d)
            sh = np.maximum(sh, np.clip((hh - h - d * tan_e) * 40, 0, 1))
        lam = lam * (1 - 0.8 * sh)
        st = h * bands + gx * 1.3 + gz * 0.4 + (gnoise(gW, gx, gz, 2.0) - 0.5) * 1.6
        i0 = np.floor(st).astype(int)
        fr = st - i0
        ca = pal[seq[i0 % 128]]
        cb = pal[seq[(i0 + 1) % 128]]
        col = ca + (cb - ca) * smooth(0.85, 1.0, fr)[:, None]
        col = col * ((0.30 if not IC else 0.5) + 1.0 * lam)[:, None] * C('#fff0d6')
        shade = np.clip((0.55 - lam) * 1.6, 0, 1)
        col = col * (1 - shade[:, None] * 0.32) + blue * shade[:, None] * 0.32
        fog = np.clip((gz - 1.0) / (z1 * 0.8), 0, 1) ** 0.9
        col = col * (1 - fog[:, None] * 0.7) + sky_h * fog[:, None] * 0.7
        return np.clip(col, 0, 1)
    voxel(cv, hf, cf, yh, cam=0.98 if not IC else 0.62, z0=0.7 if not IC else 0.28, z1=z1, k=0.003 if not IC else 0.005)
    cv.over('#f6d8a8', np.clip(1 - np.abs(YN - yh) / 0.06, 0, 1) * 0.25)
    return fin(cv, 'jade')


# ============================================================== 7. Mount Kailash
FLAGS = ['#2a5ab8', '#f2f2ea', '#c83a30', '#3a9a4a', '#f0c830']


def flag_string(p0, p1, sag_, size, spacing):
    """Prayer flags hanging from a sagging string p0 -> p1: string points, {colour index: [polys]}."""
    n = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / spacing))
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + sag_ * 4 * t * (1 - t)))
    fl = {}
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        h = size
        slant = size * 0.45
        q = [(a[0] + (b[0] - a[0]) * 0.08, a[1] + (b[1] - a[1]) * 0.08),
             (a[0] + (b[0] - a[0]) * 0.92, a[1] + (b[1] - a[1]) * 0.92)]
        pq = [q[0], q[1], (q[1][0] + slant, q[1][1] + h), (q[0][0] + slant * 1.1, q[0][1] + h * 0.95)]
        fl.setdefault(i % 5, []).append(pq)
    return pts, fl


def yak(x, base, s, d=-1):
    f = lambda u: x + d * u * s
    el = [(f(0.0), base - 0.5 * s, 0.42 * s, 0.24 * s), (f(0.22), base - 0.7 * s, 0.2 * s, 0.14 * s),
          (f(0.52), base - 0.45 * s, 0.13 * s, 0.12 * s)]
    pl = [[(f(-0.42), base - 0.45 * s), (f(0.42), base - 0.42 * s), (f(0.38), base - 0.12 * s), (f(0.25), base - 0.2 * s),
           (f(0.12), base - 0.1 * s), (f(-0.05), base - 0.2 * s), (f(-0.2), base - 0.1 * s), (f(-0.42), base - 0.22 * s)]]
    ln = [([(f(u), base - 0.3 * s), (f(u), base)], 0.07 * s) for u in (-0.3, -0.18, 0.2, 0.3)]
    ln.append(([(f(-0.4), base - 0.6 * s), (f(-0.55), base - 0.3 * s)], 0.06 * s))
    horns = [([(f(0.48), base - 0.54 * s), (f(0.56), base - 0.66 * s), (f(0.64), base - 0.62 * s)], 0.035 * s),
             ([(f(0.54), base - 0.53 * s), (f(0.66), base - 0.6 * s), (f(0.72), base - 0.68 * s)], 0.035 * s)]
    return el, pl, ln, horns


@reg
def hz_nw_kailash():
    cv = Canvas(6107)
    rng = cv.rng
    nA = noise(rng, 40, 2)
    nB = noise(rng, 12, 3)
    nC = noise(rng, 24, 2)
    cv.fill(stops([(0, '#06185a'), (0.3, '#163c9e'), (0.62, '#3e72c8'), (0.7, '#7aa0d4')]))
    if IC:
        sc, oy = 1.12, 0.04
    else:
        sc, oy = 1.0, 0.0
    P_ = lambda x, y: (0.5 + (x - 0.5) * sc, oy + y * sc)
    base_y = 0.61
    cv.over('#ffffff', smooth(0.62, 0.78, noise(rng, 5, 3)) * np.clip(1 - np.abs(YN - 0.42) / 0.06, 0, 1) * 0.35)
    # far plateau hills and the lake (side strips)
    hh = 0.63 - 0.05 * n1(rng, 0.15, 3)
    cv.over(mixc('#9a8aa0', '#b8a8b8', 0.3), under(hh))
    if not IC:
        lake = ells([(1.12, 0.652, 0.2, 0.012), (-0.2, 0.66, 0.12, 0.008)], soft=1.0)
        cv.over(vgrad('#5a9ae0', '#2a5ab0', 0.64, 0.67), lake)
        cv.add('#ffffff', lake * smooth(0.6, 0.8, noise(rng, 30, 1)) * 0.6)
    # the massif: silhouette with a rounded snow dome; the south face between two ridge lines
    sil = cr([P_(0.04, base_y + 0.02), P_(0.16, 0.50), P_(0.27, 0.36), P_(0.345, 0.25), P_(0.395, 0.18),
              P_(0.435, 0.135), P_(0.47, 0.113), P_(0.5, 0.108), P_(0.53, 0.112), P_(0.565, 0.13), P_(0.605, 0.175),
              P_(0.655, 0.245), P_(0.735, 0.36), P_(0.84, 0.50), P_(0.96, base_y + 0.02)], 5)
    mtn = poly(sil + [P_(0.96, 0.7), P_(0.04, 0.7)])
    lfe = cr([P_(0.425, 0.15), P_(0.37, 0.24), P_(0.30, 0.36), P_(0.23, 0.48), P_(0.18, base_y)], 5)
    rfe = cr([P_(0.575, 0.15), P_(0.63, 0.24), P_(0.70, 0.36), P_(0.77, 0.48), P_(0.82, base_y)], 5)
    face = poly(lfe + rfe[::-1]) * mtn
    lside = sub(mtn * (XN < 0.5), face)
    rside = sub(mtn * (XN >= 0.5), face)
    rockc = tex(mixc('#5a4a42', '#4a3c38', smooth(0.4, 0.7, nC)), nA, 0.45)
    cv.over(rockc * 1.35, lside)
    cv.over(mixc(rockc * 0.62, '#1e2c66', 0.3), rside)
    sn = smooth(0.6, 0.7, nA * 0.35 + nB * 0.65 + (0.42 - YN) * 0.6)
    streak = 0.5 + 0.5 * np.sin((YN - XN * 0.9) * 140 + nB * 6)
    cv.over('#eef0f6', lside * np.maximum(sn, smooth(0.8, 0.95, streak) * 0.6) * 0.9)
    cv.over('#8c9ac8', rside * np.maximum(sn, smooth(0.8, 0.95, streak) * 0.5) * 0.8)
    # the south face: dark rock with ribs
    fc = rockc * 0.95
    ribs = n1(rng, 0.012, 2)[None, :]
    fc = fc * (1 - 0.22 * smooth(0.6, 0.85, ribs))[..., None]
    fc = fc * (1.12 - 0.3 * smooth(0.3, 0.8, (XN - 0.2) / 0.6))[..., None]
    cv.over(fc, face)
    # horizontal snow ledges (the stairway) and the vertical gully: the cross
    ledges = [0.205, 0.232, 0.262, 0.295, 0.33, 0.368, 0.41, 0.455, 0.505, 0.55] if not IC else \
        [0.215, 0.255, 0.30, 0.35, 0.405, 0.465, 0.53]
    sm = Z()
    for k, ly in enumerate(ledges):
        th = (0.0085 - 0.0003 * k) * (1.7 if IC else 1.0)
        yy = oy + ly * sc + 0.02 * ((XN - 0.5) / 0.3) ** 2 * sc - 0.006 * sc
        wav = (nB - 0.5) * 0.01 + (nC - 0.5) * 0.006
        m = np.clip(1 - np.abs(YN - yy - wav) / (th * (0.6 + 0.8 * nC)), 0, 1) ** 0.7
        m = m * smooth(0.3, 0.42, nA * 0.4 + nB * 0.6 + 0.08)
        sm = np.maximum(sm, m)
    sm = sm * face
    gxx = 0.5 + 0.006 * np.sin(YN * 40) + (nC - 0.5) * 0.006
    gw = (0.007 + 0.016 * np.clip((YN - 0.17) / 0.4, 0, 1)) * sc * (1.3 if IC else 1.0)
    gm = np.clip(1 - np.abs(XN - gxx) / gw, 0, 1) ** 0.6 * smooth(oy + 0.14 * sc, oy + 0.19 * sc, YN) * \
        (1 - smooth(oy + 0.52 * sc, oy + 0.58 * sc, YN)) * face
    snow = np.maximum(sm, gm)
    scol = mixc('#f4f6fb', '#9eb0d8', smooth(0.45, 0.8, XN) * 0.65)
    cv.over(scol, snow)
    cv.mul(np.clip(shift(sm, 0, 0.004) - sm, 0, 1) * face, 0.5)
    # the snow dome on the summit, flowing down into the face
    capl = oy + (0.175 + 0.012 * np.sin(XS * 30) + 0.01 * (n1(rng, 0.03, 2) - 0.5)) * sc
    capl = capl + 0.05 * sc * np.clip(1 - np.abs(XS - 0.5) / 0.02, 0, 1)
    cap = mtn * np.clip((capl[None, :] - YN) * U + 0.5, 0, 1)
    cd = np.sqrt(((XN - 0.5) / 0.12) ** 2 + ((YN - oy - 0.2 * sc) / 0.1) ** 2)
    capc = mixc('#ffffff', '#a8b8de', smooth(0.42, 0.62, XN + (YN - 0.15) * 0.3))
    capc = capc * (1.04 - 0.1 * cd)[..., None]
    cv.over(capc, cap)
    # foothills, scree and the brown plateau (a height field, ray cast column by column)
    gK = gsample(rng, 64, 1.7)
    gK2 = gsample(rng, 64, 0.9)
    gK3 = gsample(rng, 64, 1.2)
    yt = oy + 0.605 * sc
    cam = 0.30

    def hfk(gx, gz):
        u = np.abs(gx) / gz
        win = smooth(0.17, 0.42, u)
        dz = smooth(2.0, 3.0, gz) * (1 - smooth(6.5, 8.5, gz))
        rid = (1 - np.abs(2 * np.clip((gnoise(gK, gx, gz, 2.0) - 0.5) * 2.4 + 0.5, 0, 1) - 1)) ** 1.2
        h = dz * (0.10 + 0.34 * win) * (0.3 + 0.7 * rid)
        h = h + 0.05 * gnoise(gK2, gx, gz, 4.0) + 0.022 * gnoise(gK3, gx, gz, 14.0) + 0.012 * gnoise(gK2, gx, gz, 40.0)
        return h
    Lk = np.array([-0.55, -0.4, 0.73])
    Lk = Lk / np.linalg.norm(Lk)
    z1k = 18.0

    def cfk(gx, gz, h):
        e = 0.01
        hx = (hfk(gx + e, gz) - hfk(gx - e, gz)) / (2 * e)
        hz = (hfk(gx, gz + e) - hfk(gx, gz - e)) / (2 * e)
        nrm = np.sqrt(hx * hx + hz * hz + 1)
        lam = np.clip((-hx * Lk[0] - hz * Lk[1] + Lk[2]) / nrm, 0, 1)
        g1 = gnoise(gK3, gx, gz, 22.0)
        steep = np.clip(np.sqrt(hx * hx + hz * hz) * 1.2, 0, 1)
        base = np.where((h > 0.12)[:, None], C('#7e5c44'), C('#9c8a6c'))
        base = base * (1 - steep[:, None] * 0.2) + C('#a46a46') * steep[:, None] * 0.25
        col = base * (0.45 + 0.75 * lam)[:, None] * (0.9 + 0.2 * g1)[:, None]
        snow = np.clip((h - 0.30 - (1 - lam) * 0.15 + (g1 - 0.5) * 0.12) * 9, 0, 1) * (steep < 0.9)
        snowc = C('#f4f6fb') * lam[:, None] + C('#9eb0d8') * (1 - lam[:, None])
        col = col * (1 - snow[:, None]) + snowc * snow[:, None]
        lake = smooth(7.5, 8.5, gz) * (1 - smooth(13.0, 14.0, gz)) * smooth(0.5, 0.7, gx / gz)
        if not IC:
            col = col * (1 - lake[:, None]) + C('#3a78d0') * lake[:, None]
        fog = np.clip((gz - 2.5) / z1k, 0, 1) ** 0.8
        col = col * (1 - fog[:, None] * 0.6) + C('#b4a8bc') * fog[:, None] * 0.6
        return np.clip(col, 0, 1)
    voxel(cv, hfk, cfk, yt, cam, 0.25, z1k, k=0.004 if not IC else 0.007)
    if IC:
        pts, fl = flag_string((0.06, 0.70), (0.98, 0.80), 0.05, 0.06, 0.072)
        cv.over('#e8e0d0', lines([(pts, 0.008)]))
        for k, pl in fl.items():
            cv.shape(polys(pl), FLAGS[k], bevel=0.008, gloss=0.2, shadow=0.25, outline=0.4, ow=0.004)
        return fin(cv, 'jade')
    # cairn, pole and prayer flags
    st = [(0.10, 0.93, 0.055, 0.022), (0.098, 0.905, 0.046, 0.019), (0.103, 0.882, 0.038, 0.017),
          (0.099, 0.862, 0.03, 0.014), (0.101, 0.845, 0.022, 0.012)]
    for (x, y, rx, ry) in st:
        cv.shape(ell(x, y, rx, ry), '#9a948c', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.4, ow=0.004)
    cv.shape(line([(0.10, 0.84), (0.10, 0.47)], 0.006), '#6a5040', bevel=0.003, shadow=0.2, outline=0.4, ow=0.003)
    for (p1, sg, sz) in (((0.62, 0.99), 0.06, 0.03), ((0.44, 0.86), 0.05, 0.026), ((-0.27, 0.74), 0.05, 0.03)):
        pts, fl = flag_string((0.10, 0.475), p1, sg, sz, sz * 1.15)
        cv.over('#e8e0d0', lines([(pts, 0.0025)]))
        for k, pl in fl.items():
            cv.shape(polys(pl), FLAGS[k], bevel=0.005, gloss=0.2, shadow=0.25, outline=0.35, ow=0.003)
    el, pl, ln, horns = yak(0.80, 0.86, 0.10)
    ym = union(ells(el), polys(pl), lines(ln))
    cv.mul(blur(ell(0.82, 0.862, 0.07, 0.008), 0.004), 0.4)
    cv.shape(ym, '#2c2420', bevel=0.008, gloss=0.15, shadow=0.0, outline=0.4, ow=0.004)
    cv.over('#5a4a3c', ym * smooth(0.6, 0.8, noise(rng, 80, 1)) * 0.4)
    cv.shape(lines(horns), '#e8e0d0', bevel=0.002, shadow=0, outline=0.3, ow=0.002)
    return fin(cv, 'jade')


# ============================================================== 8. Ha Long Bay
def karst_pts(rng, cx, base, w, h, p=3.0, n=26):
    """Steep limestone tower: superellipse dome (|u|^p + v^p = 1), bumpy jungle outline, notch at the waterline."""
    pts = []
    for i in range(n + 1):
        th = math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        u = math.copysign(abs(c) ** (2.0 / p), c)
        v = abs(s) ** (2.0 / p)
        j = 1 + 0.035 * (rng.random() - 0.5) + (0.015 * math.sin(i * 1.7) if v > 0.4 else 0)
        un = u * j * (0.86 if v < 0.06 else 1.0)
        pts.append((cx + un * w / 2, base - v * h * j))
    return pts


def junk(cv, x, base, s):
    hull = [(x - 0.55 * s, base - 0.14 * s), (x - 0.4 * s, base), (x + 0.42 * s, base), (x + 0.58 * s, base - 0.22 * s),
            (x + 0.5 * s, base - 0.2 * s), (x + 0.2 * s, base - 0.12 * s), (x - 0.4 * s, base - 0.1 * s)]
    hm = poly(hull)
    cv.shape(hm, '#4a3022', bevel=0.004, gloss=0.2, shadow=0.0, outline=0.4, ow=0.003)
    cv.shape(rect(x - 0.15 * s, base - 0.2 * s, x + 0.35 * s, base - 0.1 * s), '#6a4a32', bevel=0.003, shadow=0,
             outline=0.35, ow=0.003)
    sails = []
    for (mx, hgt, wd) in ((x - 0.05 * s, 0.95 * s, 0.42 * s), (x + 0.33 * s, 0.7 * s, 0.32 * s),
                          (x - 0.42 * s, 0.5 * s, 0.22 * s)):
        cv.over('#2a1a12', line([(mx, base - 0.1 * s), (mx, base - 0.1 * s - hgt)], 0.012 * s + 0.0015))
        top = base - 0.12 * s - hgt
        pts = [(mx - wd * 0.15, top), (mx + wd * 0.7, top + hgt * 0.06), (mx + wd * 0.85, top + hgt * 0.5),
               (mx + wd * 0.75, top + hgt * 0.88), (mx - wd * 0.1, top + hgt * 0.92)]
        m = spoly(pts, 4)
        cv.shape(m, vgrad('#c8603a', '#94402a', top, top + hgt), bevel=0.006, gloss=0.15, shadow=0.15, outline=0.4,
                 ow=0.003)
        bl = [([(mx - wd * 0.12, top + hgt * f_), (mx + wd * (0.72 + 0.12 * math.sin(f_ * 3.0)), top + hgt * f_ + hgt * 0.02)],
               0.006 * s + 0.001) for f_ in (0.18, 0.34, 0.5, 0.66, 0.8)]
        cv.over('#5a2414', lines(bl) * m * 0.7)
        sails.append(m)
    return union(hm, *sails)


def float_hut(cv, x, base, s):
    raft = rect(x - 0.6 * s, base - 0.06 * s, x + 0.6 * s, base + 0.01 * s)
    cv.shape(raft, '#5a4430', bevel=0.004, gloss=0.1, shadow=0, outline=0.4, ow=0.003)
    for k in range(5):
        xx = x - 0.5 * s + k * 0.25 * s
        cv.shape(ell(xx, base, 0.07 * s, 0.035 * s), '#2a4a6a', bevel=0.003, shadow=0, outline=0.3, ow=0.002)
    house = rect(x - 0.35 * s, base - 0.42 * s, x + 0.3 * s, base - 0.06 * s)
    cv.shape(house, '#9a7a56', bevel=0.005, gloss=0.1, shadow=0.15, outline=0.4, ow=0.003)
    cv.over('#6a5038', lines([([(x - 0.35 * s + k * 0.065 * s, base - 0.42 * s), (x - 0.35 * s + k * 0.065 * s, base - 0.06 * s)],
                               0.006 * s) for k in range(1, 10)]) * house * 0.6)
    cv.shape(rect(x - 0.05 * s, base - 0.3 * s, x + 0.08 * s, base - 0.06 * s), '#2a2018', bevel=0, shadow=0, outline=0)
    roof = poly([(x - 0.45 * s, base - 0.4 * s), (x - 0.02 * s, base - 0.62 * s), (x + 0.4 * s, base - 0.4 * s)])
    cv.shape(roof, '#5a7488', bevel=0.006, gloss=0.25, shadow=0.2, outline=0.4, ow=0.003)
    cv.over('#3a3028', line([(x + 0.5 * s, base - 0.02 * s), (x + 0.55 * s, base - 0.55 * s)], 0.012 * s))
    cv.over('#7a6a50', poly([(x + 0.55 * s, base - 0.5 * s), (x + 0.8 * s, base - 0.05 * s), (x + 0.45 * s, base - 0.05 * s)]) * 0.35)
    return union(raft, house, roof)


@reg
def hz_nw_ha_long_bay():
    cv = Canvas(6108)
    rng = cv.rng
    yh = 0.58 if IC else 0.56
    sky = [(0, '#b9c3c8'), (yh * 0.6, '#e2ddd0'), (yh, '#f1e9d8')]
    cv.fill(stops(sky))
    sun(cv, 0.40, 0.24, 0.035, core='#fffaee', halo='#fff0d0', glow=0.45, spread=6)
    wat = stops([(yh, '#b4ccc0'), (yh + 0.06, '#7eac98'), (1.0, '#3c7a66')])
    cv.over(wat, band(yh, 1.1))
    nV = noise(rng, 34, 2)
    nR = noise(rng, 8, 3)
    nV2 = noise(rng, 110, 2)
    streak = n1(rng, 0.006, 2)[None, :]
    if IC:
        layers = [dict(n=6, base=yh + 0.005, h=(0.06, 0.13), w=(0.08, 0.12), col='#aebcbc', haze=0.75),
                  dict(n=0, explicit=[(0.84, 0.68, 0.22, 0.30), (0.24, 0.80, 0.36, 0.52),
                                      (0.62, 0.74, 0.30, 0.58)], haze=0.0)]
    else:
        layers = [dict(n=14, base=yh + 0.004, h=(0.04, 0.10), w=(0.05, 0.10), col='#bcc6c6', haze=0.82),
                  dict(n=10, base=yh + 0.03, h=(0.07, 0.15), w=(0.07, 0.12), col='#9fb0ac', haze=0.62),
                  dict(n=7, base=yh + 0.075, h=(0.12, 0.24), w=(0.10, 0.16), col='#7f968c', haze=0.42),
                  dict(n=0, explicit=[(-0.14, 0.80, 0.30, 0.56), (0.27, 0.71, 0.22, 0.36), (1.14, 0.74, 0.24, 0.44),
                                      (0.68, 0.755, 0.27, 0.50)], haze=0.0)]
    for L_ in layers:
        if L_['n']:
            xs = np.linspace(XMIN, XMAX, L_['n']) + (rng.random(L_['n']) - 0.5) * (XMAX - XMIN) / L_['n']
            specs = [(x, L_['base'] + 0.006 * rng.random(), L_['w'][0] + (L_['w'][1] - L_['w'][0]) * rng.random(),
                      L_['h'][0] + (L_['h'][1] - L_['h'][0]) * rng.random()) for x in xs]
        else:
            specs = sorted(L_['explicit'], key=lambda s_: s_[1])
        for (x, b, w, h) in specs:
            m = poly(karst_pts(rng, x, b, w, h, p=2.6 + rng.random()))
            hz = L_['haze']
            tl = np.clip((XN - (x - w / 2)) / w, 0, 1)
            if hz > 0:
                cc = mixc(mixc('#3e6a46', '#9aa49c', 0.3), L_['col'], hz) * (1.06 - 0.16 * tl)[..., None]
                cv.over(cc, m)
                mirror(cv, m, b, a=0.5, dark=0.05, tint='#9cbab0', ta=0.4)
            else:
                veg = tex(mixc('#2a522e', '#466e3e', smooth(0.3, 0.7, nV)), nV2, 0.7)
                veg = veg * (1.15 - 0.4 * smooth(0.2, 1.0, tl))[..., None]
                cv.shape(m, veg, bevel=0.035, depth=1.4, gloss=0.08, shadow=0.0, outline=0.3, ow=0.004, grad=0.15)
                side = np.abs(XN - x) / (w / 2)
                vv = (b - YN) / h
                rk = m * smooth(0.56, 0.66, nR * 0.5 + side * 0.32 + (1 - vv) * 0.3) * (vv < 0.8)
                rc = tex('#b8b0a0', nV, 0.3) * (1 - 0.4 * smooth(0.55, 0.85, streak))[..., None]
                rc = rc * (1.15 - 0.45 * tl)[..., None]
                cv.over(rc, rk)
                cv.over('#3e3e38', rk * smooth(0.72, 0.95, streak) * 0.55)
                cv.over('#4a7a44', rk * smooth(0.62, 0.7, nV) * 0.6)
                notch = m * np.clip(1 - (b - YN) / 0.02, 0, 1) * (YN < b)
                cv.mul(notch, 0.5)
                mirror(cv, m, b, a=0.62, dark=0.25, tint='#2e6a58', ta=0.35, wob=0.0015, rng=rng)
        if L_['n']:
            mist(cv, L_['base'] - 0.01, 0.05, '#eae6da', 0.75, rng, scale=6)
    rp = []
    for _ in range(320 if not IC else 70):
        t = rng.random() ** 1.6
        y = yh + 0.01 + (1 - yh) * t
        rp.append((XMIN + (XMAX - XMIN) * rng.random(), y, 0.01 + 0.06 * t, 0.0012 + 0.003 * t))
    cv.add('#e8f0e8', ells(rp, soft=0.8) * 0.18)
    if IC:
        junk(cv, 0.43, 0.87, 0.22)
        return fin(cv, 'jade')
    jm = junk(cv, 0.47, 0.815, 0.13)
    mirror(cv, jm, 0.815, a=0.45, dark=0.2, tint='#2e6a58', ta=0.3, wob=0.002, rng=rng)
    hm = float_hut(cv, 0.10, 0.92, 0.15)
    mirror(cv, hm, 0.925, a=0.45, dark=0.2, tint='#2e6a58', ta=0.3, wob=0.002, rng=rng)
    birds(cv, [(0.84, 0.2), (0.875, 0.225)], 0.01, col='#4a5450', w=0.0025)
    return fin(cv, 'jade')


# ============================================================== 9. Chocolate Hills
@reg
def hz_nw_chocolate_hills():
    cv = Canvas(6109)
    rg = np.random.default_rng(61091)
    yh, eye, f, z0 = (0.345, 1.32, 1.12, 1.45) if not IC else (0.29, 0.92, 1.12, 1.15)
    KS.free_sky(cv, '#2f74c6', '#dfe9ea', '#ffffff', horizon=yh, clouds=0.80, glow_=0.25)
    cv.add('#ffe2ae', np.clip(1 - np.hypot((XN + 0.20) / 1.0, (YN - yh) / 0.26), 0, 1) ** 1.4 * 0.55)       # the morning sun is behind the left edge
    KS.hills(cv, yh - 0.020, '#8fb2cc', 0.030, 5)
    KS.hills(cv, yh - 0.004, '#a4c0c8', 0.016, 7)

    # ------------------------------------------------------------ the land: rounded cones of limestone, rain forest between them
    c, N, M = 1.12, 70, 66
    q = rg.random((M, 2 * N, 5)).astype(np.float32)
    jj, ii = np.mgrid[0:M, 0:2 * N].astype(np.float32)
    par = np.zeros((M, 2 * N, 4), np.float32)
    par[..., 0] = (ii - N + 0.5 + 0.60 * (q[..., 0] - 0.5)) * c
    par[..., 1] = (jj + 0.5 + 0.60 * (q[..., 1] - 0.5)) * c
    par[..., 2] = c * (0.35 + 0.22 * q[..., 2])
    par[..., 3] = par[..., 2] * (0.70 + 0.26 * q[..., 3]) * (q[..., 4] < 0.95) * (par[..., 1] > (2.6 if not IC else 2.24))
    if IC:
        for a, b, x, z, r, h in ((2, 69, -0.38, 2.42, 0.62, 0.55), (2, 70, 0.80, 2.90, 0.60, 0.53), (3, 68, -1.32, 3.50, 0.58, 0.50), (3, 69, 0.12, 3.95, 0.56, 0.49)):
            par[a, b] = (x, z, r, h)
    can, tone = g3_canopy()
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)

    def cone(gx, gz):
        wx = gx + 0.050 * KS.samp(t0, gx * 0.23, gz * 0.23)
        wz = gz + 0.050 * KS.samp(t0, gx * 0.23 + 0.5, gz * 0.23 + 0.3)
        return g3_cones(par, c, N, wx, wz)

    def wood(gx, gz, p):
        clear = KS.step(1.05, 1.45, KS.samp(t1, gx * 0.050 + 0.21, gz * 0.050 + 0.72)) * KS.step(3.0, 4.2, gz)
        return KS.step(0.30, 0.14, p + 0.055 * KS.samp(t2, gx * 0.35, gz * 0.35)) * (1 - clear), clear

    def hf(gx, gz):
        hh, p, _ = cone(gx, gz)
        w, _ = wood(gx, gz, p)
        return hh + w * (0.026 + 0.082 * KS.samp(can, gx / 5.0, gz / 5.0) + 0.030 * KS.samp(can, gx / 1.55 + 0.3, gz / 1.55 + 0.1) * KS.step(5.5, 3.5, gz)) + 0.0016 * (1 - w) * KS.samp(t2, gx * 1.1, gz * 1.1)
    cam = G3(hf, yh, eye, f, 0.5, z0, 62.0, sun=(-0.86, 0.40, 0.10) if not IC else (-0.66, 0.60, -0.45), reach=1.9, steps=22, soft=0.12, ao=0.22)
    gx, gz = cam.gx, cam.gz
    hh, p, num = cone(gx, gz)
    w, clear = wood(gx, gz, p)
    n1, n2 = KS.samp(t2, gx * 0.55, gz * 0.55), KS.samp(t3, gx * 1.9, gz * 1.9)
    own = np.random.default_rng(3).random(200000).astype(np.float32)[num % 200000]                          # every hill has its own brown
    own = np.maximum(own, 0.62) if IC else own
    grass = KS.lerp3('#7a5236', '#bd9464', np.clip(0.50 + 0.13 * n1 + 0.08 * n2 + 0.50 * (own - 0.5), 0, 1))
    grass = KS.lerp3('#8b9048', grass, KS.step(0.08, 0.40, p + 0.05 * n1))                                  # greener at the foot
    grass = grass * (1 + 0.045 * np.sin(cam.h * 150 + 2 * n1) * KS.step(14, 5, gz) * (not IC))[..., None]              # paths of the cattle along the slopes
    leaf = KS.lerp3('#2a5424', '#6f9f40', np.clip(KS.samp(tone, gx / 5.0, gz / 5.0) * 0.9 + 0.12 * n1, 0, 1)) * (0.80 + 0.36 * KS.samp(can, gx / 1.55 + 0.3, gz / 1.55 + 0.1) + 0.10 * KS.samp(t3, gx * 5.0, gz * 5.0) * KS.step(9, 3, gz))[..., None]
    alb = KS.lerp3(grass, leaf, w)
    alb = KS.lerp3(alb, KS.lerp3('#9ec25a', '#c9cf6c', np.clip(0.5 + 0.5 * n1, 0, 1)), clear * KS.step(0.20, 0.08, p))      # fields in the clearings
    cloudsh = 1 - 0.55 * KS.step(0.45, 1.10, KS.samp(t1, gx * 0.030 + 0.55, gz * 0.022 + 0.13)) * KS.step(5, 9, gz)
    cam.sh = cam.sh * cloudsh
    col = cam.lit(alb, '#fff0cc', '#8fa8d2', 1.18, 0.66)
    air = KS.lerp3('#dfe6e2', '#fbe9c4', np.clip(0.75 - 0.9 * XN, 0, 1))
    mist = np.clip(np.exp(-np.maximum(cam.h, 0) / 0.19) * cam.fog(4.7, 1.6) * (1.04 + 0.34 * KS.samp(t1, gx * 0.10, gz * 0.16 + 0.4)), 0, 0.94)
    col = KS.lerp3(col, air, mist)
    col = KS.lerp3(col, KS.lerp3('#c2d4de', air, 0.35), np.clip(cam.fog(30.0, 1.25), 0, 0.90))
    cam.put(cv, col)
    if IC:
        g3_palm(cv, 0.875, 0.985, 0.40, -0.07, seed=8, size=0.46, dim=0.0)
        return fin(cv, 'jade')

    # ------------------------------------------------------------ palms that stand above the forest, two farms with smoke
    r2 = np.random.default_rng(17)
    spots = []
    for i in range(400):
        zz = 3.0 + 7.0 * r2.random() ** 1.3
        xx = (r2.random() * 1.6 - 0.8) * zz / f
        if i < 40:                                                                      # some close to us
            zz = 1.95 + 0.95 * r2.random()
            xx = (0.02 + 0.52 * r2.random()) * zz / f
        a = float(cone(np.float32([[xx]]), np.float32([[zz]]))[1][0, 0])
        if a < 0.06 and all(abs(xx - s_[1]) + abs(zz - s_[0]) > 0.45 for s_ in spots):
            spots.append((zz, xx))
        if len(spots) > 31:
            break
    for zz, xx in sorted(spots, reverse=True):
        x, y = cam.p(xx, 0.06, zz)
        k = float(np.clip(1 - math.exp(-zz / 26.0), 0, 1))
        cam.stand(cv, zz, lambda: g3_palm(cv, x, y, (0.17 + 0.07 * r2.random() + 0.05 * (zz < 3)) * f / zz, 0.12 * (r2.random() - 0.5), seed=int(zz * 100), size=0.56, nuts=False, nf=11,
                                          leaf=mix('#5f9a3a', '#b8ccc0', 0.75 * k), trunk=mix('#a08a68', '#c0ccc8', k)))

    cv.over(air, blur(mist * KS.step(4.0, 9.0, np.minimum(cam.z, 40)), 0.012) * 0.30)                         # the mist has a body, it hides the feet of the hills
    # ------------------------------------------------------------ the viewpoint in front: a grassy ledge, a boy on his carabao, a farmer
    ledge = KP.curve_m([(-0.40, 0.700), (-0.20, 0.715), (-0.04, 0.742), (0.12, 0.790), (0.26, 0.865), (0.38, 0.960), (0.46, 1.10), (-0.40, 1.20)])
    cv.mul(blur(shift(ledge, 0.02, -0.01), 0.03), 0.30)
    g = KS.lerp3('#8fae48', '#2f4f22', KS.step(0.70, 1.0, YN + 0.10 * XN)) * (0.94 + 0.12 * noise(rg, 26, 3))[..., None]
    cv.over(np.clip(g, 0, 1).astype(np.float32), ledge)
    n = 4200
    x, y = -0.26 + 0.74 * rg.random(n), 0.70 + 0.32 * rg.random(n)
    o = np.argsort(y)
    x, y = x[o], y[o]
    ok = ledge[np.clip((y * U).astype(int), 0, H - 1), np.clip((X0 + x * U).astype(int), 0, W - 1)] > 0.5
    x, y = x[ok], y[ok]
    ln = 0.008 + 0.030 * np.clip((y - 0.70) / 0.32, 0, 1) * (0.5 + 0.7 * rg.random(len(x)))
    an = -math.pi / 2 + 0.55 * (rg.random(len(x)) - 0.35)
    tn = np.clip(0.35 + 0.75 * rg.random(len(x)) - 0.6 * (y - 0.72), 0, 1)[:, None]
    KS.dabs(cv, x, y - ln * 0.4, ln * 0.5, 0.0013 + 0.0012 * (y - 0.70) / 0.3, an, C('#26421c') * (1 - tn) + C('#c4cc62') * tn, 0.85)
    F = g3_buffalo(cv, -0.055, 0.862, 0.235, d=1, col='#6a6064', horn='#d8ccb0')
    bx, by = F(-0.06, 0.77)
    s = 0.205                                                                          # the boy sits sideways on the broad back and plays his bamboo flute
    J = {'h': (0.035, 0.47), 'n': (0.0, 0.37), 'p': (-0.02, 0.09), 'a1': [(0.11, 0.24), (0.145, 0.425)], 'a2': [(0.13, 0.28), (0.20, 0.435)],
         'l1': [(0.17, 0.045), (0.155, -0.20)], 'l2': [(0.20, 0.06), (0.21, -0.17)]}
    P = g3_fig(cv, bx, by, s, 1, J, '#d8483a', legc='#3f5f9a', armc='#a8704a', skin='#a8704a', feet='#a8704a', tw=0.17,
               mid=lambda: KP.hair(cv, bx + 0.035 * s, by - 0.47 * s, s, 1, '#1c1410'))
    g3_s(cv, KP.tube([(bx + 0.085 * s, by - 0.425 * s), (bx + 0.34 * s, by - 0.405 * s)], [0.018 * s, 0.022 * s]), '#e0c078', bv=0.001, sh=0.15)
    fx, fb, s = 0.205, 0.945, 0.235                                                    # the farmer with the wide salakot points at his favourite hill
    J = {'h': (0.03, 0.905), 'n': (0.0, 0.80), 'p': (-0.01, 0.50), 'a1': [(0.17, 0.72), (0.355, 0.795)], 'a2': [(-0.07, 0.62), (-0.03, 0.49)],
         'l1': [(0.03, 0.27), (0.01, 0.03)], 'l2': [(-0.05, 0.28), (-0.09, 0.03)]}
    def hat():
        KP.nape(cv, fx + 0.03 * s, fb - 0.905 * s, s, 1, '#1c1410')
        hx, hy = fx + 0.035 * s, fb - 0.955 * s
        g3_s(cv, KP.curve_m([(hx - 0.185 * s, hy + 0.018 * s), (hx - 0.09 * s, hy - 0.055 * s), (hx, hy - 0.105 * s), (hx + 0.09 * s, hy - 0.055 * s), (hx + 0.185 * s, hy + 0.018 * s), (hx, hy + 0.045 * s)]), vgrad('#f2dc9c', '#b08a48', hy - 0.1 * s, hy + 0.05 * s), bv=0.006, sh=0.3)
        for k in (-0.10, 0.0, 0.10):
            cv.over('#8a6a34', line([(hx, hy - 0.10 * s), (hx + k * s * 1.3, hy + 0.034 * s)], 0.0014) * 0.5)
    g3_fig(cv, fx, fb, s, 1, J, '#f0e6d0', legc='#8a5a3a', armc='#f0e6d0', skin='#9a6442', feet='#8a5638', tw=0.19, mid=hat)
    # ------------------------------------------------------------ the frame of palms, and somebody who lives here
    g3_palm(cv, -0.215, 1.05, 0.93, 0.050, seed=5, size=0.42, dim=0.06)
    g3_palm(cv, 1.215, 1.06, 1.00, -0.075, seed=8, size=0.37, dim=0.04)
    g3_palm(cv, 1.265, 1.08, 0.70, -0.060, seed=11, size=0.36, dim=0.16)
    for (x, y, L, a) in ((1.27, 0.98, 0.26, 160), (1.24, 1.03, 0.24, 132), (1.10, 1.04, 0.18, 120), (1.02, 1.04, 0.16, 150), (1.16, 1.04, 0.22, 98), (1.26, 1.02, 0.20, 75)):
        g3_big_leaf(cv, x, y, L, a, '#3f7a34', 0.34)
    st = KP.tube([(1.060, 1.06), (1.048, 0.86), (1.056, 0.68), (1.035, 0.53)], [0.022, 0.019, 0.015, 0.007], bend=0.3)
    g3_s(cv, st, '#8a6a44', bv=0.005, sh=0.25)
    for (x, y, L, a) in ((1.037, 0.545, 0.12, 150), (1.038, 0.540, 0.13, 40), (1.036, 0.535, 0.10, 95)):
        g3_big_leaf(cv, x, y, L, a, '#6aa040', 0.36)
    g3_tarsier(cv, 1.052, 0.800, 0.140, lambda y0: g3_s(cv, st * band(y0, 2.0, 1.0), '#8a6a44', bv=0.005, sh=0.25))
    return fin(cv, 'jade')


# ============================================================== 10. Heaven Lake (Paektu)
@reg
def hz_nw_heaven_lake():
    cv = Canvas(6110)
    rng = cv.rng
    nA = noise(rng, 40, 2)
    nB = noise(rng, 10, 3)
    gr = gsample(rng, 64, 1.2)
    sky = [(0, '#3c78c0'), (0.2, '#86b6e2'), (0.32, '#e6eef2'), (0.4, '#f6ecdc')]
    cv.fill(stops(sky))
    # the sea of cloud outside the crater, seen past and below the rim
    cl = 0.37 + 0.01 * n1(rng, 0.06, 3)
    cv.over(vgrad('#ffffff', '#c8d4e2', 0.34, 0.46), under(cl))
    for _ in range(14):
        cumulus(cv, XMIN + (XMAX - XMIN) * rng.random(), 0.375 + 0.01 * rng.random(), 0.04 + 0.04 * rng.random(), rng,
                top='#ffffff', base='#d4dce8', n=6, a=0.9)
    # the far rim: jagged peaks of pale pumice and dark lava, snow lingering in the shaded gullies
    lake_y = 0.47
    crest = 0.315 - 0.055 * n1(rng, 0.09, 4) - 0.06 * n1(rng, 0.035, 2) ** 3
    crest = crest + 0.05 * smooth(0.6, 0.88, np.abs(XS - 0.5))
    crest = crest + 0.045 * np.clip(1 - np.abs(XS - 0.80) / 0.045, 0, 1)
    if IC:
        crest = crest + 0.015
    m = under(crest) * (YN < lake_y + 0.01)
    slope = np.gradient(crest, XS)[None, :]
    dy = YN - crest[None, :]
    strat = 0.5 + 0.5 * np.sin((YN + XN * 0.3) * 75 + nB * 7)
    rock = mixc('#d2cabc', '#6c625c', smooth(0.4, 0.68, strat * 0.4 + nB * 0.6))
    rock = mixc(rock, '#9a8070', smooth(0.62, 0.75, nA) * 0.4)
    rock = tex(rock, nA, 0.35)
    gul = gnoise(gr, XN * 7.0, YN * 1.0, 9.0)
    lam = np.clip(1.0 - 1.0 * np.clip(slope, -1, 1) * np.exp(-dy / 0.07), 0.5, 1.45)
    lam = lam * (1 - 0.3 * smooth(0.5, 0.8, gul) * smooth(0.0, 0.03, dy))
    rock = rock * lam[..., None] * C('#fff6ea')
    snow = smooth(0.6, 0.7, gul * 0.55 + nB * 0.45 + 0.1 - dy * 0.9) * smooth(0.004, 0.02, dy)
    snow = snow * smooth(1.15, 0.85, lam)
    rock = mixc(rock, mixc('#f6f8fc', '#b0c0dc', np.clip((slope + 0.2) * 2, 0, 1)), snow * 0.95)
    rock = mixc(rock, '#7e746c', smooth(lake_y - 0.07, lake_y, YN) * 0.5)
    rock = mixc(rock, '#c8d4e4', 0.08)
    cv.over(rock, m)
    # the lake: sapphire, mirroring the rim
    if IC:
        lp = [(-0.1, lake_y), (1.1, lake_y), (1.1, 0.62), (0.9, 0.74), (0.6, 0.79), (0.3, 0.78), (0.1, 0.72), (-0.1, 0.62)]
    else:
        lp = [(-0.3, lake_y), (1.3, lake_y), (1.3, 0.55), (1.05, 0.66), (0.8, 0.75), (0.5, 0.78), (0.2, 0.76),
              (-0.05, 0.68), (-0.3, 0.56)]
    lm = spoly(lp, 6) * (YN > lake_y - 0.002)
    dshore = blur(lm, 0.05)
    lc = mixc('#4682aa', '#1c4690', smooth(0.5, 0.95, dshore))
    cv.over(lc, lm)
    mirror(cv, m, lake_y, a=0.55, dark=0.25, tint='#1c4690', ta=0.35, wob=0.0008, rng=rng)
    cv.over('#ffffff', lm * np.clip(1 - (YN - lake_y) / 0.004, 0, 1) * 0.35)
    cv.add('#c8e0f0', lm * smooth(0.82, 0.95, noise(rng, 20, 2)) * 0.12)
    # inner walls on the left and right, sloping down to the water
    for sgn in (1, -1):
        ex = (XMIN - 0.05) if sgn > 0 else (XMAX + 0.05)
        if IC:
            ex = -0.1 if sgn > 0 else 1.1
            tp = [(ex, 0.40), (0.5 - sgn * 0.47, 0.46), (0.5 - sgn * 0.43, 0.58), (0.5 - sgn * 0.36, 0.75)]
        else:
            tp = [(ex, 0.30), (0.5 - sgn * 0.68, 0.33), (0.5 - sgn * 0.6, 0.42), (0.5 - sgn * 0.53, 0.55),
                  (0.5 - sgn * 0.46, 0.70), (0.5 - sgn * 0.42, 0.80)]
        jag = []
        for i in range(len(tp) - 1):
            a, b = tp[i], tp[i + 1]
            for k in range(4):
                t = k / 4.0
                jag.append((a[0] + (b[0] - a[0]) * t + (rng.random() - 0.5) * 0.012, a[1] + (b[1] - a[1]) * t +
                            (rng.random() - 0.5) * 0.02))
        jag.append(tp[-1])
        wm = poly(jag + [(0.5 - sgn * 0.6, 1.1), (ex, 1.1)])
        wr = tex(mixc('#b0a698', '#6a625a', smooth(0.35, 0.7, nB)), nA, 0.4)
        gul2 = gnoise(gr, XN * 7.0 + 5, YN * 1.2, 9.0)
        wr = wr * (1 - 0.3 * smooth(0.5, 0.8, gul2))[..., None]
        wr = wr * (0.72 if sgn > 0 else 1.12)
        cv.shape(wm, wr, bevel=0.025, gloss=0.03, shadow=0.35, outline=0.3, ow=0.004, grad=0.1)
        cv.over('#f4f6fa', wm * smooth(0.68, 0.76, nB * 0.6 + gul2 * 0.4) * smooth(0.5, 0.4, YN) * 0.85)
    # foreground pumice with wildflowers
    fg = 0.80 + 0.03 * n1(rng, 0.1, 2) - 0.08 * ((XS - 0.5) / 0.75) ** 2
    if IC:
        fg = 0.82 + 0.02 * n1(rng, 0.1, 2)
    fm = under(fg)
    fcol = stops([(0.76, '#c4b49a'), (1.0, '#9a8a72')])
    fcol = tex(fcol, noise(rng, 90, 2), 0.35)
    cv.shape(fm, fcol, bevel=0.02, gloss=0.05, shadow=0.35, outline=0.3, ow=0.004, grad=0)
    if not IC:
        for col_, n_ in (('#8a5ac8', 70), ('#f0d040', 60), ('#ffffff', 40), ('#d05a8a', 25)):
            el = []
            for _ in range(n_):
                x = XMIN + (XMAX - XMIN) * rng.random()
                y = fg[int(np.clip((x - XMIN) / (XMAX - XMIN) * (W - 1), 0, W - 1))] + 0.02 + rng.random() * 0.2
                r = 0.003 + 0.004 * (y - 0.8) / 0.2
                el.append((x, y, r, r * 0.8))
            cv.shape(ells(el, soft=0.8), col_, bevel=0.002, gloss=0.3, shadow=0.2, outline=0.25, ow=0.002)
        gl = []
        for _ in range(80):
            x = XMIN + (XMAX - XMIN) * rng.random()
            y = 0.84 + rng.random() * 0.16
            gl.append(([(x, y), (x + (rng.random() - 0.5) * 0.01, y - 0.015 - 0.01 * rng.random())], 0.0022))
        cv.over('#6a7a3a', lines(gl) * 0.8)
    return fin(cv, 'jade')


# ============================================================== 11. Bungle Bungle
def spinifex(rng, x, base, s, n=22):
    ll = []
    for i in range(n):
        a = math.radians(20 + 140 * rng.random())
        L = s * (0.5 + 0.6 * rng.random())
        ll.append(([(x + (rng.random() - 0.5) * s * 0.3, base), (x + L * math.cos(a), base - L * math.sin(a) * 0.8)],
                   s * 0.035))
    return ll


@reg
def hz_nw_bungle_bungle():
    cv = Canvas(6111)
    rng = cv.rng
    yh = 0.50 if IC else 0.52
    cv.fill(stops([(0, '#0f3a9a'), (0.3, '#2862c4'), (yh, '#86b2e0')]))
    cv.over('#ffffff', smooth(0.66, 0.8, noise(rng, 5, 3)) * np.clip(1 - np.abs(YN - 0.2) / 0.1, 0, 1) * 0.35)
    dr = yh - 0.01 - 0.03 * n1(rng, 0.12, 3)
    cv.over('#a87a6a', under(dr))
    cv.over(stops([(yh, '#c07a50'), (1.0, '#b8643a')]), band(yh, 1.1))
    nS = noise(rng, 60, 2)
    nE = noise(rng, 120, 2)
    if not IC:
        ck = [(0.38, 1.05), (0.62, 1.05), (0.58, 0.92), (0.50, 0.82), (0.52, 0.72), (0.57, 0.64), (0.545, 0.6),
              (0.505, 0.65), (0.47, 0.73), (0.44, 0.84), (0.41, 0.95)]
        cm = spoly(ck, 6)
        cv.over(tex(vgrad('#e8e0d0', '#f4eee2', 0.6, 1.0), nS, 0.2), cm)
        cv.mul(np.clip(cm - shift(cm, -0.01, 0), 0, 1), 0.3)
    L = (-0.8, -0.35, 0.5)
    dark = C('#36322f')
    sky_fill = C('#4a6ab0')

    def make_col(nb, haze, seed, py0x):
        r = np.random.default_rng(seed)
        offs = r.random()
        tone = [C('#e08a48'), C('#d76e2d'), C('#cc6830')][seed % 3]
        ph = r.random() * 6.0

        def colfn(u, t, lam, w):
            sc = t - 0.06 * w
            f = sc * nb + offs + 0.25 * np.sin(sc * 9 + ph) + 0.06 * np.sin(u * 5 + ph)
            fr = f - np.floor(f)
            dk = smooth(0.56, 0.62, fr) * smooth(0.98, 0.92, fr)
            c = tone * (1 - dk[..., None]) + dark * dk[..., None]
            c = c * (0.36 + 0.88 * lam[..., None]) + sky_fill * 0.12 * (1 - lam[..., None])
            c = c * (1 + 0.1 * smooth(0.85, 1.0, t))[..., None]
            return c * (1 - haze) + C('#b8a4a8') * haze
        return colfn
    if IC:
        rows = [[(0.19, 0.82, 0.17, 0.36), (0.83, 0.84, 0.17, 0.40)], [(0.52, 0.90, 0.25, 0.56)]]
        hazes = [0.0, 0.0]
        nbs = [5, 6]
    else:
        rows = []
        r1 = []
        for i in range(17):
            x = XMIN + (XMAX - XMIN) * (i + 0.5) / 17 + (rng.random() - 0.5) * 0.05
            r1.append((x, yh + 0.025 + 0.01 * rng.random(), 0.04 + 0.03 * rng.random(), 0.06 + 0.05 * rng.random()))
        rows.append(r1)
        r2 = []
        for i in range(11):
            x = XMIN + (XMAX - XMIN) * (i + 0.5) / 11 + (rng.random() - 0.5) * 0.06
            if 0.47 < x < 0.6:
                continue
            r2.append((x, yh + 0.085 + 0.015 * rng.random(), 0.06 + 0.035 * rng.random(), 0.11 + 0.06 * rng.random()))
        rows.append(r2)
        rows.append([(0.33, 0.73, 0.12, 0.22), (0.72, 0.70, 0.11, 0.2), (0.18, 0.69, 0.08, 0.15),
                     (0.88, 0.68, 0.09, 0.15), (1.05, 0.72, 0.1, 0.18), (-0.06, 0.72, 0.1, 0.19)])
        rows.append([(0.10, 0.88, 0.165, 0.36), (0.86, 0.85, 0.155, 0.32), (-0.2, 0.86, 0.12, 0.25),
                     (1.18, 0.84, 0.12, 0.24)])
        hazes = [0.42, 0.22, 0.06, 0.0]
        nbs = [7, 8, 9, 10]
    seed = 0
    for row, hz, nb in zip(rows, hazes, nbs):
        for (x, b, rx, ry) in sorted(row, key=lambda r_: r_[1]):
            seed += 1
            cv.mul(blur(ell(x + rx * 0.3, b, rx * 1.1, ry * 0.08), 0.01), 0.45)
            res = dome(cv, x, b, rx, ry, make_col(nb, hz, seed, 0), L=L, p=2.6, edge_dark=0.35)
            if res is not None and hz < 0.1:
                py0, py1, px0, px1, a = res
                er = nE[py0:py1, px0:px1]
                streaks = smooth(0.6, 0.8, er) * a * 0.18
                cv.img[py0:py1, px0:px1] *= (1 - streaks[..., None])
    if not IC:
        for (x, b, h) in ((0.47, 0.70, 0.07), (0.61, 0.66, 0.05)):
            cv.over('#5a4a3a', line([(x, b), (x + 0.004, b - h)], 0.004))
            fl = [([(x + 0.004, b - h), (x + 0.004 + h * 0.4 * math.cos(math.radians(a)), b - h - h * 0.35 * math.sin(math.radians(a)))],
                   0.004) for a in range(-10, 200, 18)]
            cv.shape(lines(fl), '#5a9a3c', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.3, ow=0.002)
        for i in range(16):
            x = XMIN + (XMAX - XMIN) * rng.random()
            if 0.36 < x < 0.64:
                continue
            b = 0.93 + 0.07 * rng.random()
            s = 0.05 + 0.04 * rng.random()
            cv.mul(blur(ell(x, b, s * 0.7, s * 0.12), 0.006), 0.4)
            cv.shape(lines(spinifex(rng, x, b, s)), vgrad('#e0d090', '#8a8a4a', b - s, b), bevel=0.002, gloss=0.2,
                     shadow=0.0, outline=0.3, ow=0.002)
        segs = []
        r = np.random.default_rng(6119)
        segs.append(([(-0.13, 1.02), (-0.14, 0.85), (-0.11, 0.7)], 0.03))
        for ang in (60, 100, 135):
            grow(segs, (-0.11, 0.7), ang, 0.16, 0.016, 2, r, spread=30, shrink=0.65)
        cv.shape(lines(segs), vgrad('#f4f2ea', '#c8c0b0', 0.4, 1.0), bevel=0.006, gloss=0.3, shadow=0.25, outline=0.4,
                 ow=0.003)
        el = []
        for pts, w in segs:
            if w < 0.008:
                el.append((pts[-1][0], pts[-1][1], 0.03 + 0.02 * r.random(), 0.02 + 0.01 * r.random()))
        cv.shape(ells(el), mixc('#7a9a5a', '#4a6a3a', 0.4), bevel=0.008, gloss=0.1, shadow=0.25, outline=0.35, ow=0.003)
    return fin(cv, 'jade')


# ============================================================== 12. Twelve Apostles
def stack_pts(rng, cx, base, w, h, stump=False):
    """Limestone sea stack: wide wave-cut foot, stepped tapering sides, uneven top."""
    n = 12
    L, R = [], []
    wl, wr = w / 2, w / 2
    for i in range(n + 1):
        t = i / float(n)
        y = base - h * t
        if rng.random() < 0.35:
            wl *= 0.8 + 0.38 * rng.random()
        if rng.random() < 0.35:
            wr *= 0.8 + 0.38 * rng.random()
        wl = min(max(wl, w * 0.28), w * 0.62)
        wr = min(max(wr, w * 0.28), w * 0.62)
        taper = (1 - (0.45 if not stump else 0.15) * t ** 0.8) * (1.08 if t < 0.1 else 1.0)
        L.append((cx - wl * taper, y))
        R.append((cx + wr * taper, y))
    a, b = L[-1], R[-1]
    cap = [(a[0] + (b[0] - a[0]) * 0.2, base - h * (1.0 + 0.015 * rng.random())),
           (a[0] + (b[0] - a[0]) * 0.65, base - h * (1.0 + 0.015 * rng.random()))]
    return L + cap + R[::-1]


@reg
def hz_nw_twelve_apostles():
    cv = Canvas(6112)
    rng = cv.rng
    yh = 0.52 if IC else 0.50
    sky = [(0, '#3a3674'), (yh * 0.35, '#7a5892'), (yh * 0.68, '#d8887a'), (yh * 0.88, '#f6b468'), (yh, '#ffd88e')]
    cv.fill(stops(sky))
    sx, sy = (0.78, yh - 0.05) if IC else (0.80, yh - 0.03)
    cn = noise(rng, 4, 3)
    for (y0, hh, a) in ((yh * 0.55, 0.03, 0.6), (yh * 0.75, 0.02, 0.5), (yh * 0.3, 0.04, 0.45)):
        sm = smooth(0.5, 0.7, cn + (rng.random() - 0.5) * 0.2) * np.clip(1 - np.abs(YN - y0) / hh, 0, 1)
        cv.over(mixc('#5a3a6a', '#ffb070', smooth(y0 - hh, y0 + hh, YN)), sm * a)
    sun(cv, sx, sy, 0.03 if not IC else 0.045, core='#fff6d8', halo='#ffc070', glow=0.95, spread=6)
    # the sea: violet with a gold path under the sun
    sea = stops([(yh, '#9a7a92'), (yh + 0.06, '#5e4e7e'), (1.0, '#2c2c54')])
    cv.over(sea, band(yh, 1.1))
    sw = 0.5 + 0.5 * np.sin(1.0 / np.maximum(YN - yh, 0.004) * 0.9 + noise(rng, 6, 2) * 4)
    cv.add('#a080b0', band(yh, 1.1) * smooth(0.75, 1.0, sw) * 0.18)
    path = np.clip(1 - np.abs(XN - sx) / (0.03 + (YN - yh) * 0.45), 0, 1) ** 1.5 * (YN > yh)
    cv.add('#ffc070', path * 0.55)
    glitter(cv, sx, yh + 0.004, 1.0, 0.02, 0.24, '#fff0b0', rng, n=170 if not IC else 40, a=0.75, h1=0.0026)
    # the mainland cliffs receding along the coast (left), golden in the low sun, hazed by spray
    if IC:
        heads = [(-0.08, 0.30, 0.86, 0.22, 0.42, 0.70, 0.0)]
    else:
        heads = [(0.42, 0.468, 0.515, 0.64, 0.49, 0.505, 0.62), (0.10, 0.415, 0.60, 0.42, 0.468, 0.53, 0.36),
                 (-0.32, 0.28, 0.88, 0.10, 0.415, 0.64, 0.0)]
    nC = noise(rng, 40, 2)
    for (x0, t0, b0, x1, t1, b1, hz) in heads:
        topf = lambda x: t0 + (t1 - t0) * (x - x0) / (x1 - x0)
        basef = lambda x: b0 + (b1 - b0) * (x - x0) / (x1 - x0)
        tpts = [(x0 + (x1 - x0) * k / 10.0, topf(x0 + (x1 - x0) * k / 10.0) + (rng.random() - 0.5) * 0.006 * (1 - hz))
                for k in range(11)]
        m = poly(tpts + [(x1, basef(x1)), (x0, basef(x0))])
        tt = (XN - x0) / (x1 - x0)
        ytop = t0 + (t1 - t0) * tt
        ybot = b0 + (b1 - b0) * tt
        hn = (YN - ytop) / np.maximum(ybot - ytop, 1e-3)
        strata = 0.5 + 0.5 * np.sin(hn * 22 + nC * 1.5)
        fc = mixc('#d4a45c', '#f0cc8c', smooth(0.65, 1.0, strata) * 0.7)
        fc = mixc(fc, '#9a6c40', smooth(0.25, 0.0, strata) * 0.45)
        gul = n1(rng, 0.03, 2)[None, :]
        fc = fc * (1 - 0.12 * smooth(0.6, 0.85, gul))[..., None]
        fc = fc * (0.62 + 0.55 * np.clip(tt, 0, 1))[..., None] * (1.05 - 0.3 * np.clip(hn, 0, 1))[..., None]
        fc = mixc(fc, '#3e3030', smooth(0.85, 1.0, hn) * 0.7)
        fc = mixc(fc, '#e8a890', hz)
        cv.over(fc, m)
        cap = poly(tpts + [(x1, topf(x1) + 0.012 * (1 - hz) + 0.002), (x0, topf(x0) + 0.025 * (1 - hz) + 0.003)])
        cv.over(mixc('#5e7a36', '#d0a090', hz), cap)
        foot = poly([(x0, basef(x0)), (x1, basef(x1)), (x1 + 0.04, basef(x1) + 0.006), (x0 + 0.06, basef(x0) + 0.025)])
        cv.over('#ffffff', blur(foot, 0.006) * 0.7 * (1 - hz * 0.6))
        mist(cv, (t1 + b1) / 2, 0.07, '#f0c0a8', 0.3 + 0.25 * hz, rng, scale=8)
    # the stacks, far to near
    if IC:
        stacks = [(0.88, 0.68, 0.07, 0.17, False), (0.66, 0.75, 0.11, 0.33, False), (0.44, 0.86, 0.16, 0.5, False)]
    else:
        stacks = [(0.57, 0.515, 0.03, 0.05, False), (0.50, 0.53, 0.04, 0.075, False), (0.43, 0.555, 0.05, 0.10, False),
                  (0.645, 0.575, 0.065, 0.13, False), (0.34, 0.61, 0.075, 0.17, False), (0.745, 0.64, 0.08, 0.065, True),
                  (0.53, 0.69, 0.11, 0.25, False), (0.22, 0.745, 0.13, 0.31, False), (0.88, 0.76, 0.115, 0.23, False)]
    for (x, b, w, h, stump) in stacks:
        m = poly(stack_pts(rng, x, b, w, h, stump))
        hz = float(np.clip((0.75 - b) / 0.25, 0, 1)) * 0.6
        bnd = 0.5 + 0.5 * np.sin((YN - b) / h * 13 + nC * 2.0)
        c = mixc('#d6aa62', '#f0d496', smooth(0.6, 1.0, bnd))
        c = mixc(c, '#9a7044', smooth(0.3, 0.0, bnd) * 0.7)
        xe = x - w * 0.12 + w * 0.2 * rng.random()
        face = smooth(xe - 0.002, xe + 0.002, XN + (YN - b) * 0.03)
        c = c * (0.5 + 0.62 * face)[..., None]
        c = mixc(c, '#5e4880', (1 - face) * 0.42)
        wet = np.clip(1 - (b - YN) / (h * 0.14 + 0.004), 0, 1)
        c = mixc(c, '#3e3030', wet * 0.8)
        c = mixc(c, '#e0a898', hz)
        cv.shape(m, c, bevel=0.003 if not IC else 0.008, gloss=0.05, shadow=0, outline=0.35, ow=0.003, grad=0)
        rim = np.clip(m - shift(m, -0.003 if not IC else -0.01, 0), 0, 1)
        cv.over('#ffe2a4', rim * 0.6 * (1 - hz))
        foam = ring(x, b - 0.002, w * 0.62, 0.006 + w * 0.08, 0.006 + w * 0.06)
        foam = foam * smooth(0.3, 0.5, noise(rng, 50, 2) + 0.1)
        cv.over('#ffffff', blur(foam, 0.002) * (0.7 - hz))
        cv.over('#ffffff', blur(ell(x, b, w * 0.75, 0.004 + w * 0.05), 0.006) * 0.25 * (1 - hz))
    sl = []
    for y0 in ((0.82, 0.88, 0.95) if not IC else (0.93,)):
        pts = [(XMIN - 0.05 + i * 0.05, y0 + 0.008 * math.sin(i * 0.7 + y0 * 30)) for i in range(int((XMAX - XMIN) / 0.05) + 3)]
        sl.append((pts, 0.003 + (y0 - 0.75) * 0.016))
    sm = lines(sl, soft=1.5) * smooth(0.35, 0.55, noise(rng, 12, 2))
    cv.over('#f4ece8', sm * 0.6)
    if not IC:
        hp = 1.02 - 0.14 * np.clip(1 - (XS - XMIN) / 0.3, 0, 1) ** 1.3 - 0.02 * n1(rng, 0.03, 2)
        cv.over(tex('#2e2a30', noise(rng, 60, 2), 0.4), under(hp))
    return fin(cv, 'jade')


# ============================================================== 13. Mount Erebus
def penguin(x, base, s, d=-1):
    """Emperor penguin, three-quarter view facing d: (black parts, white belly, gold patches, beak)."""
    blk = [(x, base - 0.45 * s, 0.17 * s, 0.44 * s), (x + d * 0.03 * s, base - 0.9 * s, 0.1 * s, 0.1 * s)]
    wht = [(x + d * 0.05 * s, base - 0.42 * s, 0.11 * s, 0.37 * s)]
    gld = [(x + d * 0.08 * s, base - 0.82 * s, 0.04 * s, 0.06 * s)]
    beak = [[(x + d * 0.1 * s, base - 0.93 * s), (x + d * 0.24 * s, base - 0.88 * s), (x + d * 0.1 * s, base - 0.88 * s)]]
    feet = [(x, base - 0.01 * s, 0.12 * s, 0.03 * s)]
    return blk + feet, wht, gld, beak


@reg
def hz_nw_erebus():
    cv = Canvas(6113)
    rng = cv.rng
    yh = 0.64 if IC else 0.58
    sky = [(0, '#6a88bc'), (yh * 0.45, '#a6bcdc'), (yh * 0.78, '#e6d2dc'), (yh * 0.95, '#f6dcc4'), (yh, '#fae6c8')]
    cv.fill(stops(sky))
    if not IC:
        sun(cv, -0.12, yh - 0.035, 0.028, core='#fff8e8', halo='#ffd8a8', glow=0.8, spread=6)
    if IC:
        top, cx, k1, k2, xs1, cw = 0.26, 0.48, 1.05, 0.5, 0.19, 0.07
    else:
        top, cx, k1, k2, xs1, cw = 0.17, 0.5, 1.05, 0.40, 0.21, 0.065
    dx = np.abs(XS - cx)
    prof = np.where(dx < cw, top + 0.003 * np.sin(dx * 60), top + (dx - cw) * k1)
    prof = np.where(dx > xs1, top + (xs1 - cw) * k1 + (dx - xs1) * k2, prof)
    prof = prof + 0.014 * (n1(rng, 0.10, 3) - 0.5) * np.clip(dx * 6, 0, 1)
    if not IC:
        prof = np.minimum(prof, 0.41 + ((XS - 1.12) / 0.15) ** 2 * 0.12)
        prof = np.minimum(prof, 0.45 + ((XS + 0.14) / 0.12) ** 2 * 0.1)
    prof = np.minimum(prof, yh + 0.002)
    mm = under(prof)
    lit = 0.5 - 0.5 * np.tanh((XN - cx + 0.02) / 0.09)
    phi = np.arctan2(XN - cx, YN - (top - 0.05))
    spur = 0.5 + 0.5 * np.sin(phi * 16 + noise(rng, 6, 2) * 3)
    lam = 0.6 + 0.45 * lit
    lam = lam * (1 - 0.07 * smooth(0.55, 1.0, spur) * smooth(top + 0.03, top + 0.2, YN))
    col = mixc('#93acd4', '#fff2ea', lit) * (lam / 0.9)[..., None]
    nR = noise(rng, 26, 3)
    rock = smooth(0.66, 0.74, nR * 0.7 + spur * 0.3) * smooth(top + 0.12, top + 0.015, YN)
    col = mixc(col, mixc('#4e4448', '#2e2c40', 1 - lit), rock * 0.85)
    col = mixc(col, '#f8dccc', np.clip(1 - (YN - prof[None, :]) / 0.02, 0, 1) * lit * 0.5)
    col = mixc(col, '#e8dce4', smooth(top + 0.15, yh, YN) * 0.3)
    cv.over(np.clip(col, 0, 1), mm)
    # the crater glow and the plume
    cv.over('#3e3238', ell(cx, top + 0.006, cw * 0.75, 0.009) * 0.85)
    cv.add('#ff5a18', blur(ell(cx, top + 0.005, cw * 0.45, 0.006), 0.005) * 1.0)
    cv.add('#ff8a40', blur(ell(cx, top - 0.012, cw, 0.025), 0.02) * 0.6)
    nP = noise(rng, 9, 3)
    s = np.clip((XN - cx) / (1.0 if not IC else 0.55), -0.05, 1.5)
    sp = np.maximum(s, 0)
    pc = top - 0.035 - 0.11 * (1 - np.exp(-sp / 0.16)) + 0.025 * sp
    pw = (0.024 + sp * 0.11) * (1.0 if not IC else 1.5)
    pm = np.exp(-((YN - pc) / pw) ** 2) * smooth(cx - 0.04, cx + 0.02, XN) * np.clip(1.2 - s * 0.85, 0, 1)
    pm = pm * np.clip((nP - 0.15) * 1.8, 0, 1)
    pm = np.maximum(pm, np.exp(-((XN - cx - 0.005) / 0.025) ** 2) * smooth(top + 0.008, top - 0.02, YN) *
                    smooth(top - 0.09, top - 0.035, YN))
    pcol = mixc('#ffffff', '#b0aec4', smooth(pc - pw * 0.3, pc + pw, YN))
    pcol = mixc(pcol, '#ffa070', np.exp(-((XN - cx) ** 2 + (YN - top) ** 2) / 0.0025) * 0.75)
    cv.over(pcol, pm * 0.9)
    # the sea ice
    ice = stops([(yh, '#d6e0ee'), (yh + 0.08, '#e6eef6'), (1.0, '#f2f6fa')])
    cv.over(ice, band(yh, 1.1))
    cv.over('#f8e4d4', np.clip(1 - (YN - yh) / 0.05, 0, 1) * (YN > yh) * 0.5)
    sast = 0.5 + 0.5 * np.sin(XN * 30 + YN * 300 + noise(rng, 20, 2) * 6)
    cv.mul(band(yh, 1.1) * smooth(0.8, 1.0, sast) * 0.05)
    # pressure ridges: jagged chains of ice, lit on the sun side, long blue shadows away from the sun
    rows = ((0.665, 0.014), (0.76, 0.03), (0.97, 0.06)) if not IC else ((0.78, 0.035), (0.93, 0.05))
    for ry, amp in rows:
        xs_ = np.arange(XMIN - 0.1, XMAX + 0.12, amp * 1.4)
        hs = amp * (0.15 + 0.85 * rng.random(len(xs_)) ** 2.0) * (0.4 + 1.2 * n1(rng, 0.15, 2, x=xs_))
        hs[1::2] *= 0.3 + 0.3 * rng.random(len(hs[1::2]))
        xj = xs_ + (rng.random(len(xs_)) - 0.5) * amp * 0.6
        tp = ry - np.interp(XS, xj, hs) * smooth(0.25, 0.5, n1(rng, 0.25, 2))
        m = under(tp) * (1 - smooth(ry - 0.002, ry + amp * 0.15, YN))
        sm = blur(shift(m, amp * 3.0, amp * 0.22), 0.002) * (1 - m)
        cv.over('#8ca6cc', sm * 0.5)
        slope = np.gradient(tp, XS)[None, :]
        rc = np.where((slope < 0)[..., None], C('#fff4f0'), C('#a6bee0'))
        rc = rc * (1 - 0.15 * np.clip((YN - tp[None, :]) / amp, 0, 1))[..., None]
        cv.over(rc, m)
    if IC:
        return fin(cv, 'jade')
    for (x, b, s) in ((0.62, 0.90, 0.10), (0.675, 0.885, 0.11), (0.735, 0.905, 0.095), (0.70, 0.93, 0.105)):
        blk, wht, gld, beak = penguin(x, b, s, d=-1)
        cv.over('#7c98c4', blur(poly([(x - 0.01, b), (x + 0.01, b - 0.006), (x + s * 2.6, b + 0.008), (x + s * 2.4, b + 0.018)]),
                                0.003) * 0.6)
        cv.shape(ells(blk), '#20222c', bevel=0.008, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
        cv.shape(ells(wht), vgrad('#ffffff', '#d8dde8', b - s * 0.8, b), bevel=0.006, gloss=0.3, shadow=0, outline=0.0)
        cv.over('#f0b030', ells(gld))
        cv.over('#e8803a', polys(beak))
    return fin(cv, 'jade')


# ============================================================== 14. Great Blue Hole
@reg
def hz_nw_great_blue_hole():
    cv = Canvas(6114)
    rng = cv.rng
    grid = gsample(rng, 64, 1.5)
    grid2 = gsample(rng, 64, 0.8)
    if IC:
        cv.fill('#1a5aa8')
        r0 = 0
        k = 2.9
        gx = (XN - 0.5) * k
        gz = (YN - 0.5) * k
        pxg = k / U
        z = None
    else:
        yh = 0.2
        cv.fill(stops([(0, '#3a7ccc'), (0.12, '#8ec2ec'), (yh, '#d6ecf8')]))
        for (x, y, s) in ((-0.1, 0.19, 0.05), (0.15, 0.185, 0.035), (0.42, 0.19, 0.03), (0.7, 0.188, 0.04),
                          (1.02, 0.19, 0.05), (1.2, 0.186, 0.03)):
            cumulus(cv, x, y, s, rng, n=7)
        for (x, y, s) in ((-0.08, 0.07, 0.07), (1.12, 0.06, 0.08)):
            cumulus(cv, x, y, s, rng, n=9)
        hc = 0.8
        r0 = int((yh + 0.002) * (U - 1))
        ys, xs = YN[r0:], XN[r0:]
        z = hc / np.maximum(ys - yh, 1e-3)
        gx = (xs - 0.5) * z
        gz = z - 2.0
        pxg = z / U
    dH = np.sqrt(gx ** 2 + gz ** 2)
    rH = 0.45
    nL = gnoise(grid, gx, gz, 2.0)
    nF = gnoise(grid2, gx, gz, 14.0)
    if IC:
        dL = np.sqrt(gx ** 2 + gz ** 2) + (nL - 0.5) * 0.2
        reef_in, reef_out = 1.12, 1.34
    else:
        dL = np.sqrt((gx / 1.25) ** 2 + ((gz - 0.2) / 1.0) ** 2) + (nL - 0.5) * 0.5
        reef_in, reef_out = 1.45, 1.75
    col = np.broadcast_to(C('#16509c'), gx.shape + (3,)).copy()
    col = col * (0.92 + 0.12 * nF)[..., None]
    rf = smooth(reef_out + 0.04, reef_out - 0.04, dL) * smooth(reef_in - 0.1, reef_in + 0.05, dL)
    patches = smooth(0.38, 0.52, gnoise(grid2, gx, gz, 6.0))
    col = mixc(col, '#3ea8b8', rf)
    col = mixc(col, tex('#96785a', nF, 0.4), rf * patches * 0.9)
    surf = np.clip(1 - np.abs(dL - reef_out + 0.02) / (0.035 + pxg * 1.5), 0, 1) * smooth(0.25, 0.45, nF + 0.1)
    col = mixc(col, '#ffffff', surf * 0.95)
    sh = smooth(reef_in + 0.02, reef_in - 0.08, dL)
    shc = mixc('#5ad2d2', '#aaebe1', smooth(0.3, 0.75, nL * 0.6 + nF * 0.4))
    caust = 0.5 + 0.5 * np.sin(gx * 40 + nF * 6) * np.sin(gz * 37 + nL * 5)
    shc = shc * (1 + 0.05 * caust)[..., None]
    heads = smooth(0.6, 0.68, gnoise(grid2, gx + 7, gz, 10.0))
    shc = mixc(shc, '#5a9a88', heads * 0.32)
    col = mixc(col, shc, sh)
    lip = np.clip(1 - np.abs(dH - rH - 0.03) / 0.035, 0, 1)
    col = mixc(col, '#d4f2e6', lip * 0.75)
    col = mixc(col, tex('#a0866a', nF, 0.5), lip * smooth(0.55, 0.7, nF) * 0.6)
    a_in = np.clip((rH - dH) / pxg + 0.5, 0, 1)
    hcol = mixc('#2a64b4', '#081a52', smooth(rH * 0.97, rH * 0.5, dH))
    hcol = mixc(hcol, '#2468b8', smooth(rH * 0.84, rH * 0.98, dH) * 0.85)
    col = mixc(col, hcol, a_in)
    if IC:
        place(cv, 0, col, np.ones(gx.shape, np.float32))
        cv.shape(ell(0.80, 0.19, 0.07, 0.035), '#f4ecd4', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.35, ow=0.004)
        cv.shape(ells([(0.78, 0.18, 0.03, 0.022), (0.82, 0.185, 0.028, 0.02)]), '#3a8a3a', bevel=0.008, gloss=0.2,
                 shadow=0.2, outline=0.35, ow=0.003)
        return fin(cv, 'jade')
    fog = np.clip((z - 2.0) / 9.0, 0, 1) ** 0.8
    col = mixc(col, '#9ec8ea', fog * 0.75)
    csh = smooth(0.6, 0.7, gnoise(grid, gx * 0.35 + 5, gz * 0.35, 2.0))
    col = col * (1 - 0.12 * csh * (1 - fog))[..., None]
    sea_out = smooth(reef_out - 0.02, reef_out + 0.1, dL)
    spark = smooth(0.86, 0.97, noise(rng, 90, 1))[r0:] * sea_out * 0.18
    col = col + spark[..., None] * (1 - col)
    place(cv, r0, col, np.ones(gx.shape, np.float32))
    cx_, cy_ = 0.84, 0.455
    cv.shape(ell(cx_, cy_, 0.06, 0.012), '#f6eed8', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.3, ow=0.002)
    cv.over('#4a9a3a', ell(cx_ + 0.005, cy_ - 0.004, 0.035, 0.007))
    for (x, h, ln_) in ((0.825, 0.04, -0.15), (0.845, 0.05, 0.1), (0.865, 0.035, 0.25)):
        tr, fr, top = palm(np.random.default_rng(int(x * 1000)), x, cy_, h, lean=ln_, nf=8)
        cv.over('#6a5a40', lines(tr))
        cv.over('#2e6a2a', lines(fr))
    return fin(cv, 'jade')
