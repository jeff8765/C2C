"""Round 17 "Mosaic" - batch FR (Renaissance): 20 ordinary-building buttons, 5 World Wonders + 2 National Wonders (icon 64
+ splash 720 x 480 from ONE scene each), of content/r17/staging/FR/_work/art_FR.tsv. Painter r17-art2, 2026-12-19.

    python icons_r17_fr.py [ids] --procs 3                                                         -> out/r17_fr/icon
    $env:PAINT_MODE='splash'; python icons_r17_fr.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fr/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke                               # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401
import kit_people as KP
import cv2
import kit_people as KP
import kit_scenery as KS
import paint as PT
import paint_light as LT
import math
import cv2 as b3_cv2
import kit_scenery as KS
import kit_people as KP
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


def g3_boards(cv, q, m, col, n, shade=1.0, seed=1, across=False, foot=None):
    """a wall of boards on the rectangle q (corners from the lower left, counter-clockwise), inside the mask m"""
    s, t = g3_uv(q)
    a, b = (t, s) if across else (s, t)
    R = np.random.default_rng(seed).random(512).astype(np.float32)
    i = np.floor(a * n).astype(np.int64)
    fr = a * n - i
    c = C(col) * (0.80 + 0.30 * R[i % 512])[..., None] * (1 - 0.42 * np.maximum(KS.step(0.10, 0.02, fr), 0.5 * KS.step(0.88, 0.99, fr)))[..., None]
    c = c * (1 + 0.05 * KS.samp(KS.tile(1.2, 32), a * n * 0.31, b * 0.4))[..., None]
    if foot is not None:                                                               # green and damp near the ground
        c = KS.lerp3(c, foot, 0.55 * KS.step(0.24, 0.0, t + 0.05 * KS.samp(KS.tile(1.7, 31), s * 0.7, t * 0.3)))
    cv.over(np.clip(c * shade, 0, 1).astype(np.float32), m)


def g3_mill(cam, cv, x0, x1, z0, z1, side, wall='#d9cfb6', roof='#96604a', hw=1.22, hr=1.92, h0=0.16, seed=1, air='#e8e6dc', k=0.0):
    """a mill house of light boards in perspective: gable towards us, one long wall towards the canal (side = 1: its right wall is seen)"""
    P = cam.p
    tint = lambda c: mix(c, air, k)
    xs, xo = (x1, x0) if side > 0 else (x0, x1)
    xm = 0.5 * (x0 + x1)
    lit_side, lit_front, lit_roof = (0.62, 0.86, 0.70) if side > 0 else (1.12, 0.84, 1.10)
    f_ = lambda v: v + (1 - v) * k
    # the long wall
    q = [P(xs, h0, z0), P(xs, h0, z1), P(xs, hw, z1), P(xs, hw, z0)]
    m = poly(q)
    cv.mul(blur(shift(m, 0.004, 0.006), 0.006), 0.25 * (1 - k))
    g3_boards(cv, q, m, tint(wall), 13, f_(lit_side), seed, foot=tint('#8a9468'))
    zm = 0.5 * (z0 + z1)
    w = [P(xs, h0 + 0.42, zm - 0.20), P(xs, h0 + 0.42, zm + 0.20), P(xs, hw - 0.18, zm + 0.20), P(xs, hw - 0.18, zm - 0.20)]
    g3_s(cv, poly(w), tint('#f2ead6') * f_(lit_side), bv=0.002, sh=0.2 * (1 - k), ol=0.3, ow=0.002)
    w = [P(xs, h0 + 0.47, zm - 0.155), P(xs, h0 + 0.47, zm + 0.155), P(xs, hw - 0.23, zm + 0.155), P(xs, hw - 0.23, zm - 0.155)]
    cv.over(tint('#5a7484') * f_(lit_side), poly(w))
    # the gable
    g = [P(x0, h0, z0), P(x1, h0, z0), P(x1, hw, z0), P(xm, hr, z0), P(x0, hw, z0)]
    m = poly(g)
    g3_boards(cv, [P(x0, h0, z0), P(x1, h0, z0), P(x1, hr, z0), P(x0, hr, z0)], m, tint(wall), 15, f_(lit_front), seed + 3, foot=tint('#8a9468'))
    dw = 0.30
    d_ = [P(xm - dw, h0, z0), P(xm + dw, h0, z0), P(xm + dw, h0 + 0.92, z0), P(xm - dw, h0 + 0.92, z0)]
    g3_s(cv, poly([P(xm - dw - 0.05, h0, z0), P(xm + dw + 0.05, h0, z0), P(xm + dw + 0.05, h0 + 0.98, z0), P(xm - dw - 0.05, h0 + 0.98, z0)]), tint('#f2ead6') * f_(0.92), bv=0.002, sh=0.2 * (1 - k), ol=0.3, ow=0.002)
    g3_boards(cv, d_, poly(d_), tint('#5f7a6a'), 5, f_(0.86), seed + 5)
    # the roof
    o, dr = 0.13, 0.13 * (hr - hw) / (0.5 * (x1 - x0))
    sg = 1 if side > 0 else -1
    q = [P(xs + sg * o, hw - dr, z0 - 0.10), P(xs + sg * o, hw - dr, z1 + 0.10), P(xm, hr, z1 + 0.10), P(xm, hr, z0 - 0.10)]
    m = poly(q)
    cv.mul(blur(shift(m, 0.0, 0.010), 0.005) * poly([P(xs, h0, z0), P(xs, h0, z1), P(xs, hw, z1), P(xs, hw, z0)]), 0.42 * (1 - k))
    s, t = g3_uv(q)
    tn, jt = g3_stones(s * 15, (1 - t) * 13, seed + 7, 0.3, 1.0)
    c = C(tint(roof)) * (0.78 + 0.40 * tn)[..., None] * (0.66 + 0.34 * KS.step(0.02, 0.22, jt))[..., None] * f_(lit_roof)
    cv.over(np.clip(c, 0, 1).astype(np.float32), m)
    for a, b in (((xm, hr, z0 - 0.10), (xs + sg * o, hw - dr, z0 - 0.10)), ((xm, hr, z0 - 0.10), (xo - sg * o, hw - dr, z0 - 0.10))):      # the edge boards of the gable
        A, B = P(*a), P(*b)
        g3_s(cv, KP.tube([A, B], [0.075 * cam.f / z0, 0.075 * cam.f / z0]), tint('#efe6d0') * f_(0.95), bv=0.002, sh=0.35 * (1 - k), ol=0.35, ow=0.002)
    A, B = P(xm, hr + 0.02, z0 - 0.10), P(xm, hr + 0.02, z1 + 0.10)
    cv.over(tint('#b07a60'), KP.tube([A, B], [0.050 * cam.f / z0, 0.050 * cam.f / z1]))


def g3_wheel(cam, cv, x, h, z, r, air='#e8e6dc', k=0.0, turn=0.1, col='#8a5e3c'):
    """an undershot water wheel, its disc towards us, wet and dark below"""
    tint = lambda c: mix(c, air, k)
    q = dict(ol=0.45 * (1 - k), ow=0.003)
    for zz, dk in ((z + 0.42, 0.40), (z, 0.0)):
        X, Y = cam.p(x, h, zz)
        R = r * cam.f / zz
        c = darken(tint(col), dk * (1 - k))
        if dk == 0:                                                                    # the paddles between the two rims
            X1, Y1 = cam.p(x, h, z + 0.42)
            R1 = r * cam.f / (z + 0.42)
            for j in range(18):
                a = turn + 2 * math.pi * j / 18
                ca, sa = math.cos(a), math.sin(a)
                b = a + 0.10
                pts = [(X + 0.80 * R * ca, Y + 0.80 * R * sa), (X + 1.03 * R * math.cos(b), Y + 1.03 * R * math.sin(b)), (X1 + 1.03 * R1 * math.cos(b), Y1 + 1.03 * R1 * math.sin(b)), (X1 + 0.80 * R1 * ca, Y1 + 0.80 * R1 * sa)]
                g3_s(cv, poly(pts), darken(tint('#b08256'), (0.10 + 0.25 * (sa > 0)) * (1 - k)), bv=0.002, sh=0.1, **q)
        g3_s(cv, sub(ell(X, Y, R), ell(X, Y, 0.80 * R)), vgrad(lighten(c, 0.16 * (1 - k)), darken(c, 0.30 * (1 - k)), Y - R, Y + R), bv=0.004, sh=0.25, **q)
        for j in range(8):
            a = turn + math.pi * j / 4
            g3_s(cv, KP.tube([(X, Y), (X + 0.86 * R * math.cos(a), Y + 0.86 * R * math.sin(a))], [0.085 * R, 0.070 * R]), c, bv=0.003, sh=0.2, **q)
        g3_s(cv, ell(X, Y, 0.17 * R), lighten(c, 0.10), bv=0.006, sh=0.3, **q)
    X, Y = cam.p(x, h, z)
    R = r * cam.f / z
    g3_s(cv, ell(X, Y, 0.075 * R), tint('#5a5a60'), bv=0.004, sh=0.2, gl=0.5, **q)
    rg = np.random.default_rng(8)
    for j in range(34):                                                                # water that falls from the paddles
        a = -0.75 + 1.7 * rg.random()
        x_, y_ = X + 1.00 * R * math.cos(a), Y + 1.00 * R * math.sin(a)
        ln = R * (0.10 + 0.25 * rg.random())
        cv.over('#ffffff', KP.tube([(x_, y_), (x_ + 0.02 * R, y_ + ln)], [0.018 * R, 0.030 * R]) * (0.50 + 0.3 * rg.random()) * (1 - 0.4 * k))


def g3_duck(cv, x, y, s, d=1, drake=True, col=None):
    """a duck on the water, s = its length"""
    F = lambda a, b: (x + d * a * s, y - b * s)
    q = dict(ol=0.35, ow=0.002)
    body = '#b8b4ac' if drake else '#a07a50'
    if col:
        body = col
    g3_s(cv, KP.curve_m([F(-0.52, 0.22), F(-0.42, 0.10), F(-0.20, 0.0), F(0.18, 0.0), F(0.34, 0.12), F(0.28, 0.27), F(0.0, 0.29), F(-0.30, 0.24), F(-0.50, 0.32)]), vgrad(lighten(body, 0.2), darken(body, 0.25), y - 0.3 * s, y), bv=0.06 * s, sh=0.15, **q)
    if not col:
        cv.over('#6a4a34' if drake else '#7a5a3a', KP.curve_m([F(-0.32, 0.22), F(0.10, 0.24), F(0.16, 0.14), F(-0.06, 0.07), F(-0.28, 0.13)]) * 0.7)
        cv.over('#5a3a2a' if drake else '#a07a50', blur(KP.curve_m([F(0.20, 0.24), F(0.34, 0.20), F(0.32, 0.05), F(0.16, 0.02)]), 0.02 * s) * 0.8)
    h = ('#1f6a4a' if drake else '#8a6440') if not col else col
    g3_s(cv, union(KP.tube([F(0.24, 0.20), F(0.31, 0.36), F(0.34, 0.46)], [0.15 * s, 0.11 * s, 0.12 * s]), ell(*F(0.36, 0.49), 0.095 * s, 0.080 * s)), h, bv=0.03 * s, sh=0.15, gl=0.4, **q)
    if drake and not col:
        cv.over('#f8f8f4', KP.tube([F(0.235, 0.315), F(0.36, 0.300)], [0.030 * s, 0.030 * s]))
    g3_s(cv, KP.tube([F(0.43, 0.485), F(0.56, 0.455)], [0.060 * s, 0.050 * s]), '#e8b03a', bv=0.01 * s, sh=0.1, **q)
    cv.over('#0c0a08', ell(*F(0.385, 0.515), 0.014 * s))


# ------------------------------------------------------------- a small camera for scenes in true perspective (b3_..., December 2026)
def b3_sm(a, b, x):
    """smooth step from 0 at a to 1 at b"""
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def b3_ramp(t, *st):
    """colours along t: (t, colour), (t, colour) ..."""
    ts, cs = [float(a) for a, _ in st], np.array([C(c) for _, c in st])
    return np.stack([np.interp(t, ts, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def b3_lerp(a, b, t):
    a, b = (q if isinstance(q, np.ndarray) and q.ndim == 3 else C(q) for q in (a, b))
    return (a + (b - a) * np.asarray(t, np.float32)[..., None]).astype(np.float32)


def b3_hash(a, b=0, k=0):
    q = np.sin(np.asarray(a, np.float64) * 12.9898 + np.asarray(b, np.float64) * 78.233 + k * 37.719) * 43758.5453
    return (q - np.floor(q)).astype(np.float32)


def b3_tx(u, v, beta=1.5, seed=1, sx=1.0, sy=1.0):
    """a cloudy texture, mean 0, deviation 1, one tile = 1.0"""
    u, v = np.broadcast_arrays(np.asarray(u, np.float32), np.asarray(v, np.float32))
    q = u.shape
    if u.ndim != 2:
        u, v = u.reshape(1, -1), v.reshape(1, -1)
    return KS.samp(KS.tile(beta, seed, sx=sx, sy=sy), u, v).astype(np.float32).reshape(q)


def b3_blocks(u, v, l, h, k=0, jw=0.02, jit=0.3):
    """cut stones, l long and h high, on the coordinates u, v -> (a tone 0..1 for each stone, its joints 0..1)"""
    r = np.floor(v / h)
    q = u / l + 0.5 * (r % 2) + jit * b3_hash(r, 3, k)
    c = np.floor(q)
    d = np.minimum(np.minimum(q - c, 1 - q + c) * l, np.minimum(v / h - r, 1 - v / h + r) * h)
    return b3_hash(c, r, k), 1 - b3_sm(0.0, jw, d)


def b3_pm(pts):
    """(window, weights) of a polygon, worked out only where it lies in the picture; None if it does not"""
    a = np.clip(np.array(pts, np.float64), -12, 12) * U
    a[:, 0] += X0
    x0, y0 = max(0, int(a[:, 0].min()) - 1), max(0, int(a[:, 1].min()) - 1)
    x1, y1 = min(W, int(a[:, 0].max()) + 3), min(H, int(a[:, 1].max()) + 3)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None
    s = 2 if (x1 - x0) * (y1 - y0) > 200000 else 4
    im = np.zeros(((y1 - y0) * s, (x1 - x0) * s), np.uint8)
    b3_cv2.fillPoly(im, [np.round((a - (x0, y0)) * s * 16).astype(np.int32)], 255, shift=4)
    return (slice(y0, y1), slice(x0, x1)), b3_cv2.resize(im, (x1 - x0, y1 - y0), interpolation=b3_cv2.INTER_AREA).astype(np.float32) / 255


def b3_c(c):
    """a colour name or a colour that may be brighter than 1"""
    return np.clip(c, 0, 1).astype(np.float32) if isinstance(c, np.ndarray) else C(c)


def b3_put(cv, w, col, a):
    """colours over the window w of the picture with the weights a"""
    v = cv._own()[w]
    v += (np.clip(col, 0, 1) - v) * np.clip(a, 0, 1)[..., None]


def b3_fill(cv, pts, col, a=1.0):
    """a flat polygon; col = colour or a function (x, y) -> colours"""
    q = b3_pm(pts)
    if q is not None:
        w, m = q
        b3_put(cv, w, col(XN[w], YN[w]) if callable(col) else b3_c(col), m * a)


def b3_ln(cv, pts, w, col, a=1.0):
    """a line of the width w (one number, or one for each point)"""
    p = np.array(pts, np.float64)
    if len(p) < 2:
        return
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1) * (np.broadcast_to(np.asarray(w, np.float64), (len(p),)) / 2)[:, None]
    b3_fill(cv, np.concatenate([p + n, (p - n)[::-1]]), col, a)


def b3_look(tex, u, v, edge=None):
    """the picture tex (h x w x 3) at the pixel coordinates u, v"""
    return b3_cv2.remap(tex, np.asarray(u, np.float32), np.asarray(v, np.float32), b3_cv2.INTER_LINEAR,
                        borderMode=b3_cv2.BORDER_REPLICATE if edge is None else b3_cv2.BORDER_CONSTANT, borderValue=0 if edge is None else edge)


class B3Cam:
    """a pinhole camera: eye (x to the right, y up, z into the picture), yaw to the right and pitch upwards in degrees, f = focal length in
    picture heights, (cx, cy) = where the axis meets the picture"""

    def __init__(self, eye, yaw=0.0, pitch=0.0, f=1.0, cx=0.5, cy=0.5):
        a, b = math.radians(yaw), math.radians(pitch)
        self.e, self.f, self.cx, self.cy = np.array(eye, float), f, cx, cy
        self.r = np.array([math.cos(a), 0.0, -math.sin(a)])
        self.w = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
        self.u = np.array([-math.sin(a) * math.sin(b), math.cos(b), -math.cos(a) * math.sin(b)])

    def d(self, q):
        return float((np.array(q, float) - self.e) @ self.w)

    def s(self, q):
        """picture units per metre at the point q"""
        return self.f / max(1e-3, self.d(q))

    def p(self, q):
        a = np.array(q, float) - self.e
        k = self.f / max(1e-3, float(a @ self.w))
        return (self.cx + k * float(a @ self.r), self.cy - k * float(a @ self.u))

    def pp(self, pts):
        return [self.p(q) for q in pts]

    def clip(self, pts, near=0.3):
        P = [np.array(q, float) for q in pts]
        D_ = [float((q - self.e) @ self.w) for q in P]
        out = []
        for i in range(len(P)):
            a, b, da, db = P[i], P[(i + 1) % len(P)], D_[i], D_[(i + 1) % len(P)]
            if da >= near:
                out.append(a)
            if (da >= near) != (db >= near):
                out.append(a + (b - a) * ((near - da) / (db - da)))
        return out

    def plane(self, o, n, w):
        """for every pixel of the window w the point X, Y, Z where its ray meets the plane through o with the normal n, and the depth"""
        a, b = (XN[w] - self.cx) / self.f, (self.cy - YN[w]) / self.f
        d = [self.w[k] + a * self.r[k] + b * self.u[k] for k in range(3)]
        k = sum(float(n[i]) * d[i] for i in range(3))
        t = sum(float(n[i]) * (float(o[i]) - self.e[i]) for i in range(3)) / np.where(np.abs(k) < 1e-6, 1e-6, k)
        return [self.e[i] + t * d[i] for i in range(3)] + [t]

    def paint(self, cv, pts, fn, a=1.0, m=None):
        """a flat face in space: fn = colour or a function (X, Y, Z, depth) -> colours or (colours, weights)"""
        c = self.clip(pts)
        if len(c) < 3:
            return
        q = b3_pm([self.p(v) for v in c])
        if q is None:
            return
        w, k = q
        if m is not None:
            k = k * m[w]
        if not callable(fn):
            return b3_put(cv, w, b3_c(fn), k * a)
        P = np.array(pts, float)
        n = np.cross(P[1] - P[0], P[2] - P[0])
        g = fn(*self.plane(P[0], n / np.linalg.norm(n), w))
        b3_put(cv, w, g[0] if isinstance(g, tuple) else g, k * a * (g[1] if isinstance(g, tuple) else 1.0))

    def box(self, cv, x, y, z, col, sun=(-0.5, 0.6, -0.5), lit='#fff0d0', shade='#6a7096', k=1.0, tex=None):
        """a box between x = (x0, x1), y, z: its visible faces, lit from the direction sun; tex(X, Y, Z, depth) -> factor"""
        (x0, x1), (y0, y1), (z0, z1), e = x, y, z, self.e
        F = []
        if e[1] < y0:
            F.append(((0, -1, 0), [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]))
        if e[0] < x0:
            F.append(((-1, 0, 0), [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)]))
        if e[0] > x1:
            F.append(((1, 0, 0), [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)]))
        if e[2] < z0:
            F.append(((0, 0, -1), [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]))
        if e[2] > z1:
            F.append(((0, 0, 1), [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]))
        if e[1] > y1:
            F.append(((0, 1, 0), [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]))
        for n, q in F:
            c = b3_lit(col, max(0.0, sum(a * b for a, b in zip(n, sun))) * k, lit, shade)
            self.paint(cv, q, c if tex is None else (lambda X, Y, Z_, D_, c=c: c * tex(X, Y, Z_, D_)[..., None]))


def b3_lit(col, l, lit='#fff0d0', shade='#6a7096'):
    """the colour col in the light l (0 = shade .. 1 = full sun); l may be a field"""
    a = C(shade) * 0.92
    b = C(lit) * 1.12
    l = np.asarray(l, np.float32)
    return C(col) * (a + (b - a) * (np.clip(l, 0, 1) ** 0.75)[..., None])


def b3_face(cv, hx, hy, hr, skin, hairc='#3a281a', mood=1, look=0.0, eye='#20140c'):
    """a clear little face from the front: white eyes, brows, nose, mouth (mood 0 calm, 1 smile, 2 open)"""
    q = lambda x, y: (hx + (x + look * 0.24 * (1 - 0.45 * abs(x))) * hr, hy + y * hr)
    e = lambda x, y, a, b: ell(*q(x, y), a * hr, b * hr)
    dark, warm = C(skin) * np.float32([0.42, 0.28, 0.25]), np.clip(C(skin) * np.float32([1.06, 0.66, 0.60]), 0, 1)
    cv.over(warm, blur(union(e(-0.50, 0.34, 0.20, 0.15), e(0.50, 0.34, 0.20, 0.15)), 0.10 * hr) * 0.55)
    cv.over('#fbf6ec', union(e(-0.34, 0.02, 0.165, 0.150), e(0.34, 0.02, 0.165, 0.150)))
    cv.over(eye, union(e(-0.32 + 0.05 * look, 0.03, 0.095, 0.125), e(0.36 + 0.05 * look, 0.03, 0.095, 0.125)))
    cv.over(dark, blur(KP.tube([q(0.05, 0.10), q(0.10, 0.27), q(-0.03, 0.31)], [0.05 * hr, 0.08 * hr, 0.07 * hr]), 0.02 * hr) * 0.55)
    cv.over(mix(hairc, '#1c120c', 0.35), union(*[KP.tube([q(g * 0.54, -0.20), q(g * 0.35, -0.32), q(g * 0.15, -0.265)], [0.05 * hr, 0.10 * hr, 0.07 * hr]) for g in (-1, 1)]) * 0.9)
    if mood == 2:
        m = KP.curve_m([q(-0.26, 0.48), q(0, 0.50), q(0.26, 0.48), q(0.17, 0.72), q(0, 0.78), q(-0.17, 0.72)], 4)
        cv.over('#6a1c18', m)
        cv.over('#ffffff', m * band(-1, hy + 0.56 * hr))
    else:
        k = 0.10 if mood else 0.02
        cv.over(mix(dark, '#8a2a20', 0.35), KP.tube([q(-0.27, 0.54 - k), q(-0.12, 0.58 + 0.3 * k), q(0.10, 0.58 + 0.3 * k), q(0.27, 0.54 - k)], [0.05 * hr, 0.085 * hr, 0.085 * hr, 0.05 * hr]))


def b3_head(cv, hx, hy, hr, skin, hairc=None, mood=1, look=0.0, part=1, kind='hair'):
    """a head from the front with a clear face; kind: hair, long, bald"""
    q = lambda u, v: (hx + u * hr, hy + v * hr)
    hm, ears, _ = KP.back_head_m(hx, hy, hr)
    if kind == 'long':
        S(cv, KP.curve_m([q(*p) for p in ((0, -1.24), (-0.72, -1.08), (-1.18, -0.42), (-1.26, 0.55), (-1.12, 1.35), (-0.55, 1.45), (0, 1.35), (0.55, 1.45), (1.12, 1.35), (1.26, 0.55), (1.18, -0.42), (0.72, -1.08))], 5),
          hairc, bv=hr * 0.35, gl=0.35, sh=0.15, ol=0.5)
    S(cv, ears, darken(skin, 0.06), bv=hr * 0.08, gl=0.1, sh=0, ol=0.45)
    S(cv, hm, skin, bv=hr * 0.55, gl=0.25, sh=0.18, ol=0.55)
    b3_face(cv, hx, hy, hr, skin, hairc if hairc is not None else '#6a5a4a', mood, look)
    if hairc is not None and kind != 'bald':
        S(cv, KP.curve_m([q(-1.03, 0.10), q(-1.02, -0.55), q(-0.55, -1.06), q(0, -1.20), q(0.55, -1.06), q(1.02, -0.55), q(1.03, 0.10), q(0.88, -0.24), q(0.62, -0.50), q(-part * 0.28, -0.58), q(-0.62, -0.44), q(-0.88, -0.20)], 5),
          hairc, bv=hr * 0.25, gl=0.4, sh=0, ol=0.35)
    return hm


def b3_warp(cv, img, m, src, dst, tone=None):
    """set the flat painting img (with its mask m) into the picture: the four points src go to the four points dst; tone(x, y) -> factor"""
    f = lambda p: np.float32([[X0 + x * U, y * U] for x, y in p])
    M = b3_cv2.getPerspectiveTransform(f(src), f(dst))
    a = b3_cv2.warpPerspective(np.asarray(m, np.float32), M, (W, H), flags=b3_cv2.INTER_AREA)
    g = b3_cv2.warpPerspective(np.asarray(img, np.float32), M, (W, H), flags=b3_cv2.INTER_LINEAR, borderMode=b3_cv2.BORDER_REPLICATE)
    if tone is not None:
        g = np.clip(g * tone, 0, 1)
    cv.img = (cv.img + (g - cv.img) * np.clip(a, 0, 1)[..., None]).astype(np.float32)
    return a


def b3_cr(pts, n=5):
    """the points of a smooth closed outline through pts"""
    p = np.array(pts, np.float64)
    t = (np.arange(n) / n)[:, None, None]
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return q.transpose(1, 0, 2).reshape(-1, 2)


def b3_mini(cv, x, b, s, col, skin='#dcaa84', hat='bare', hc='#3a2618', robe=True, back=False, arm=0, side=1, sun=-1, lit=1.0, tint=(1.0, 0.98, 0.92), legs='#3a3238', look=0.0):
    """a small person (up to a tenth of the picture high), quickly done: x, b = feet, s = height; sun = side of the light, arm = 1 raised, 2 both raised, 3 to the front"""
    q = lambda u, v: (x + side * u * s, b - v * s)
    tn = np.float32(tint) * lit

    def g(pts, c, k=0.16, n=4, a=1.0):
        c = C(c) * tn
        b3_fill(cv, b3_cr([q(*p) for p in pts], n), lambda X, Y: c * np.clip(0.88 + 0.42 * sun * (X - x) / (k * s) * lit, 0.42, 1.30)[..., None], a)

    def limb(p0, p1, p2, w, c, h=None):
        P = np.array([q(*p0), q(*p1), q(*p2)])
        t = np.linspace(0, 1, 7)[:, None]
        L = P[0] * (1 - t) ** 2 + 2 * P[1] * t * (1 - t) * 1.0 + P[2] * t ** 2
        b3_ln(cv, L, np.linspace(w, w * 0.72, 7) * s, C(c) * tn * 0.92)
        if h is not None:
            b3_fill(cv, [(P[2][0] + 0.034 * s * math.cos(i), P[2][1] + 0.034 * s * math.sin(i)) for i in np.arange(0, 6.28, 0.7)], C(h) * tn)
    if robe:
        g(((0, 0.83), (-0.08, 0.815), (-0.150, 0.755), (-0.150, 0.60), (-0.125, 0.48), (-0.160, 0.25), (-0.185, 0.02), (0, 0.0), (0.185, 0.02), (0.160, 0.25), (0.125, 0.48), (0.150, 0.60), (0.150, 0.755), (0.08, 0.815)), col)
        for u in (-0.07, 0.01, 0.085):
            b3_ln(cv, [q(u * 0.6, 0.46), q(u, 0.22), q(u * 1.3, 0.03)], 0.016 * s, C(col) * tn * 0.55, 0.6)
    else:
        for e in (-1, 1):
            b3_ln(cv, [q(e * 0.05, 0.42), q(e * 0.060, 0.22), q(e * 0.070, 0.02)], [0.095 * s, 0.080 * s, 0.070 * s], C(legs) * tn * (1.0 if e * side == sun else 0.72))
            b3_fill(cv, [q(e * 0.070 - 0.045, 0.028), q(e * 0.070 + 0.045, 0.028), q(e * 0.070 + 0.050, -0.006), q(e * 0.070 - 0.050, -0.006)], '#1c1512')
        g(((0, 0.83), (-0.08, 0.815), (-0.150, 0.755), (-0.145, 0.60), (-0.120, 0.48), (-0.150, 0.30), (0, 0.285), (0.150, 0.30), (0.120, 0.48), (0.145, 0.60), (0.150, 0.755), (0.08, 0.815)), col)
        b3_ln(cv, [q(-0.118, 0.475), q(0, 0.460), q(0.118, 0.475)], 0.026 * s, C('#3a2418') * tn, 0.85)
    if arm in (0, 1, 3):
        limb((-0.135, 0.745), (-0.205, 0.60), (-0.165, 0.455), 0.070, col, skin)
    if arm in (1, 2):
        limb((0.130, 0.750), (0.225, 0.800), (0.225, 1.010), 0.070, col, skin)
    if arm == 2:
        limb((-0.130, 0.750), (-0.235, 0.800), (-0.215, 0.990), 0.070, col, skin)
    if arm == 0:
        limb((0.135, 0.745), (0.205, 0.60), (0.165, 0.455), 0.070, col, skin)
    if arm == 3:
        limb((0.135, 0.745), (0.180, 0.60), (0.060, 0.620), 0.070, col, skin)
    hx, hy, r = x + side * 0.004 * s, b - 0.905 * s, 0.078 * s
    o = lambda cx, cy, rx, ry, c, a=1.0: b3_fill(cv, [(cx + rx * math.cos(i), cy + ry * math.sin(i)) for i in np.arange(0, 6.28, 0.45)], c, a)
    b3_ln(cv, [(hx, hy + 0.5 * r), (hx, hy + 1.5 * r)], 0.9 * r, C(skin) * tn * 0.72)
    if hat in ('hood', 'coif', 'veil'):
        w = {'hood': 1.32, 'coif': 1.16, 'veil': 1.34}[hat]
        cc = C(hc) * tn
        b3_fill(cv, b3_cr([(hx, hy - 1.42 * r), (hx - 0.85 * w * r, hy - 0.95 * r), (hx - w * r, hy + 0.1 * r), (hx - (1.0 if hat != 'veil' else 1.25) * w * r, hy + (1.35 if hat != 'coif' else 0.85) * r), (hx, hy + (1.6 if hat != 'coif' else 1.0) * r),
                           (hx + (1.0 if hat != 'veil' else 1.25) * w * r, hy + (1.35 if hat != 'coif' else 0.85) * r), (hx + w * r, hy + 0.1 * r), (hx + 0.85 * w * r, hy - 0.95 * r)], 4),
                lambda X, Y: cc * np.clip(0.88 + 0.36 * sun * (X - x) / (1.2 * r) * lit, 0.45, 1.3)[..., None])
    if not back:
        fx = hx + look * 0.30 * r
        o(fx if hat in ('hood', 'coif', 'veil') else hx, hy, (0.78 if hat in ('hood', 'coif', 'veil') else 0.98) * r, (0.92 if hat in ('hood', 'coif', 'veil') else 1.08) * r, C(skin) * tn)
        o(hx - sun * 0.55 * r, hy + 0.1 * r, 0.42 * r, 0.85 * r, C(skin) * tn * 0.70, 0.55)
        if r * U > 3.5:
            for e in (-0.34, 0.34):
                o(fx + e * r, hy + 0.02 * r, 0.13 * r, 0.17 * r, '#24160f')
            b3_ln(cv, [(fx - 0.26 * r, hy + 0.52 * r), (fx, hy + 0.60 * r), (fx + 0.26 * r, hy + 0.52 * r)], 0.13 * r, '#8a3a2c', 0.8)
        if hat not in ('hood', 'coif', 'veil'):
            b3_fill(cv, b3_cr([(hx, hy - 1.22 * r), (hx - 0.80 * r, hy - 0.92 * r), (hx - 1.08 * r, hy - 0.1 * r), (hx - 0.78 * r, hy - 0.42 * r), (hx, hy - 0.60 * r), (hx + 0.78 * r, hy - 0.42 * r), (hx + 1.08 * r, hy - 0.1 * r), (hx + 0.80 * r, hy - 0.92 * r)], 4),
                    C(hc if hat == 'bare' else '#4a3020') * tn)
    elif hat not in ('hood', 'coif', 'veil'):
        o(hx, hy, 1.0 * r, 1.12 * r, C(hc if hat == 'bare' else '#4a3020') * tn)
        o(hx + sun * 0.40 * r, hy - 0.30 * r, 0.40 * r, 0.50 * r, lighten(hc if hat == 'bare' else '#4a3020', 0.25) * tn, 0.6)
    if hat == 'cap':
        g_ = C(hc) * tn
        b3_fill(cv, b3_cr([(hx, hy - 1.60 * r), (hx - 0.95 * r, hy - 1.25 * r), (hx - 1.28 * r, hy - 0.55 * r), (hx, hy - 0.42 * r), (hx + 1.28 * r, hy - 0.55 * r), (hx + 0.95 * r, hy - 1.25 * r)], 4), lambda X, Y: g_ * np.clip(0.9 + 0.4 * sun * (X - hx) / r, 0.5, 1.3)[..., None])
    elif hat == 'helm':
        b3_fill(cv, b3_cr([(hx, hy - 1.55 * r), (hx - 0.95 * r, hy - 1.05 * r), (hx - 1.10 * r, hy - 0.40 * r), (hx - 1.55 * r, hy - 0.22 * r), (hx + 1.55 * r, hy - 0.22 * r), (hx + 1.10 * r, hy - 0.40 * r), (hx + 0.95 * r, hy - 1.05 * r)], 4),
                lambda X, Y: C('#c4ccd8') * tn * np.clip(0.9 + 0.55 * sun * (X - hx) / r, 0.4, 1.4)[..., None])
    elif hat == 'mitre':
        b3_fill(cv, [(hx - 0.95 * r, hy - 0.45 * r), (hx - 1.05 * r, hy - 1.35 * r), (hx, hy - 2.75 * r), (hx + 1.05 * r, hy - 1.35 * r), (hx + 0.95 * r, hy - 0.45 * r)], lambda X, Y: C(hc) * tn * np.clip(0.95 + 0.4 * sun * (X - hx) / r, 0.5, 1.3)[..., None])
        b3_ln(cv, [(hx, hy - 0.45 * r), (hx, hy - 2.5 * r)], 0.26 * r, C('#e8b040') * tn)
        b3_ln(cv, [(hx - 0.95 * r, hy - 0.62 * r), (hx + 0.95 * r, hy - 0.62 * r)], 0.32 * r, C('#e8b040') * tn)
    elif hat == 'crown':
        b3_fill(cv, [(hx - 0.95 * r, hy - 0.50 * r), (hx - 1.10 * r, hy - 1.45 * r), (hx - 0.55 * r, hy - 1.00 * r), (hx, hy - 1.70 * r), (hx + 0.55 * r, hy - 1.00 * r), (hx + 1.10 * r, hy - 1.45 * r), (hx + 0.95 * r, hy - 0.50 * r)], C('#ffd050') * tn)


def b3_set(cv, img, a, src, dst, thin_=1):
    """the picture img (its own pixels) with the weights a, its four points src laid on the four points dst of the scene"""
    if thin_ > 1:
        img, a = b3_cv2.blur(img, (thin_, 1)), b3_cv2.blur(a, (thin_, 1))
    M = b3_cv2.getPerspectiveTransform(np.float32(src), np.float32([[X0 + x * U, y * U] for x, y in dst]))
    m = b3_cv2.warpPerspective(a, M, (W, H), flags=b3_cv2.INTER_LINEAR)
    on = Z()
    q = b3_pm(dst)
    if q is None:
        return on
    on[q[0]] = q[1]
    m = m * on
    g = b3_cv2.warpPerspective(img * a[..., None], M, (W, H), flags=b3_cv2.INTER_LINEAR) * on[..., None]
    cv.img = (cv.img * (1 - m[..., None]) + g).astype(np.float32)
    return m


def b3_ground(cam, x, y):
    """the point X, Z of the ground that lies at (x, y) in the picture"""
    d = cam.w + (x - cam.cx) / cam.f * cam.r + (cam.cy - y) / cam.f * cam.u
    t = -cam.e[1] / d[1]
    return float(cam.e[0] + t * d[0]), float(cam.e[2] + t * d[2])


def b3_rimmed(cv, x, b, s, draw, col='#ffb45a', wd=0.035, dir_=(0.0, -1.0), a=0.9):
    """draw() paints a small figure with the feet at (x, b) and the height s; afterwards its edge towards dir_ gets a line of light"""
    w = (slice(max(0, int((b - 1.8 * s) * U)), min(H, int((b + 0.25 * s) * U) + 1)), slice(max(0, int(X0 + (x - 0.9 * s) * U)), min(W, int(X0 + (x + 0.9 * s) * U) + 1)))
    old = cv._own()[w].copy()
    draw()
    new = cv._own()[w]
    if not new.size:
        return
    m = (np.abs(new - old).max(-1) > 0.025).astype(np.uint8)
    d = b3_cv2.distanceTransform(np.pad(m, 1), b3_cv2.DIST_L2, 5)[1:-1, 1:-1]
    g = KS.L2.gauss(d.astype(np.float32), max(0.8, 0.4 * wd * s * U))
    gx, gy = np.gradient(g, axis=1), np.gradient(g, axis=0)
    n = np.maximum(np.hypot(gx, gy), 1e-4)
    L = math.hypot(*dir_)
    e = np.exp(-(d / max(1.0, wd * s * U)) ** 2) * m * np.clip((-gx / n * dir_[0] - gy / n * dir_[1]) / L + 0.35, 0, 1)
    new += (C(col) - new) * np.clip(e * a, 0, 1)[..., None]


def b3_sheet(cv, cam, grid, us, vs, fn, a=1.0, front=None):
    """a curved surface: grid[i][j] = its point (X, Y, Z) for us[i], vs[j]; fn(u, v, depth) -> colours or (colours, weights);
    front = 1 or -1 paints only the quads that turn this side to us"""
    G = np.array(grid, float)
    D_ = (G - cam.e) @ cam.w
    k = cam.f / np.maximum(D_, 1e-3)
    px, py = X0 + (cam.cx + k * ((G - cam.e) @ cam.r)) * U, (cam.cy - k * ((G - cam.e) @ cam.u)) * U
    Q = []
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            c = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            d = [D_[q] for q in c]
            if min(d) < 0.4:
                continue
            P = np.float32([(px[q], py[q]) for q in c])
            if P[:, 0].max() < 0 or P[:, 0].min() > W or P[:, 1].max() < 0 or P[:, 1].min() > H or np.abs(P).max() > 60000:
                continue
            ar = 0.5 * float(np.dot(P[:, 0], np.roll(P[:, 1], -1)) - np.dot(P[:, 1], np.roll(P[:, 0], -1)))
            if abs(ar) < 0.02 or (front is not None and ar * front < 0):
                continue
            Q.append((sum(d) / 4, i, j, P, d))
    if not Q:
        return
    buf = np.zeros((H, W, 4), np.float32)
    for dm, i, j, P, d in sorted(Q, key=lambda q: -q[0]):
        x0, y0 = max(0, int(P[:, 0].min()) - 1), max(0, int(P[:, 1].min()) - 1)
        x1, y1 = min(W, int(P[:, 0].max()) + 2), min(H, int(P[:, 1].max()) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        M = b3_cv2.getPerspectiveTransform(P, np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]))
        xx, yy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        den = M[2, 0] * xx + M[2, 1] * yy + M[2, 2]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)
        s, t = (M[0, 0] * xx + M[0, 1] * yy + M[0, 2]) / den, (M[1, 0] * xx + M[1, 1] * yy + M[1, 2]) / den
        es = 0.9 / max(2.0, 0.5 * (np.hypot(*(P[1] - P[0])) + np.hypot(*(P[2] - P[3]))))
        et = 0.9 / max(2.0, 0.5 * (np.hypot(*(P[3] - P[0])) + np.hypot(*(P[2] - P[1]))))
        on = (s > -es) & (s < 1 + es) & (t > -et) & (t < 1 + et)
        v = buf[y0:y1, x0:x1]
        v[on] = np.stack([us[i] + s * (us[i + 1] - us[i]), vs[j] + t * (vs[j + 1] - vs[j]), np.full(s.shape, dm), np.ones(s.shape)], -1)[on]
    r, c = np.flatnonzero(buf[..., 3].max(1) > 0), np.flatnonzero(buf[..., 3].max(0) > 0)
    if not len(r):
        return
    w = (slice(r[0], r[-1] + 1), slice(c[0], c[-1] + 1))
    b = buf[w]
    g = fn(b[..., 0], b[..., 1], np.maximum(b[..., 2], 0.4))
    col, wt = g if isinstance(g, tuple) else (g, 1.0)
    m = np.minimum(np.clip(KS.L2.gauss(np.pad(b[..., 3], 2), 0.8)[2:-2, 2:-2] * 1.9 - 0.45, 0, 1), b[..., 3])
    b3_put(cv, w, col, m * wt * a)


def b3_crowns(u, v, seed=0):
    """treetops on the coordinates u, v (one tree = 1): (light from the upper left 0..1, a tone for each tree 0..1)"""
    iu, iv = np.floor(u), np.floor(v)
    best, dx, dy, tn = np.full(np.shape(u), 9.0, np.float32), 0.0, 0.0, 0.0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            p, q = iu + a, iv + b
            r = 0.62 + 0.30 * b3_hash(p, q, seed + 2)
            x, y = (u - p - 0.5 - 0.7 * (b3_hash(p, q, seed) - 0.5)) / r, (v - q - 0.5 - 0.7 * (b3_hash(p, q, seed + 1) - 0.5)) / r
            d = x * x + y * y
            k = d < best
            best, dx, dy, tn = np.where(k, d, best), np.where(k, x, dx), np.where(k, y, dy), np.where(k, b3_hash(p, q, seed + 3), tn)
    return np.clip(0.60 + 0.34 * (dy - dx) - 0.42 * b3_sm(0.35, 1.0, best), 0, 1).astype(np.float32), tn


def b3_cloud(cv, blobs, seed=1, lit='#ffffff', shade='#9fb4cc', L=(-0.5, -0.85), rough=0.5, a=1.0, fine=1.0, dep=0.05):
    """a cloud of spray: blobs = (x, y, radius, density); lit from the direction L"""
    x0, x1 = min(b[0] - 2.1 * b[2] for b in blobs), max(b[0] + 2.1 * b[2] for b in blobs)
    y0, y1 = min(b[1] - 2.1 * b[2] for b in blobs), max(b[1] + 2.1 * b[2] for b in blobs)
    w = (slice(max(0, int(y0 * U)), min(H, int(y1 * U) + 1)), slice(max(0, int(X0 + x0 * U)), min(W, int(X0 + x1 * U) + 1)))
    X, Y = XN[w], YN[w]
    if not X.size:
        return
    d = np.zeros_like(X)
    for x, y, r, q in blobs:
        d = d + q * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (r * r))
    d = np.minimum(d, 1.6)
    n = 0.62 * b3_tx(X * 1.1 * fine + 0.21 * seed, Y * 1.1 * fine, 1.6, 81) + 0.38 * b3_tx(X * 3.1 * fine, Y * 3.1 * fine + 0.13 * seed, 1.3, 82)
    v = d + rough * 0.42 * n * np.clip(d * 1.6, 0, 1)
    g = KS.L2.gauss(v.astype(np.float32), 0.004 * U)
    gx, gy = np.gradient(g, axis=1) * U * dep, np.gradient(g, axis=0) * U * dep
    l = np.clip(0.62 - (gx * L[0] + gy * L[1]) * 1.1 + 0.10 * n, 0, 1)
    b3_put(cv, w, b3_ramp(l, (0, shade), (0.55, mix(shade, lit, 0.62)), (1, lit)), b3_sm(0.10, 0.75, v) * a)


def b3_obox(cv, cam, c, t, l, w, y0, y1, col, sun, lit='#fff0d0', shade='#6a7096', top=1.0):
    """a box that stands at c = (x, z) with its long side along t = (x, z): l long, w wide, from y0 to y1"""
    c, t = np.array(c, float), np.array(t, float)
    t = t / np.hypot(*t)
    n = np.array((-t[1], t[0]))
    P = [c + t * a * l / 2 + n * b * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    e = np.array((cam.e[0], cam.e[2]))
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        m = np.array(((q - p)[1], -(q - p)[0])) / np.hypot(*(q - p))
        m = m if m @ (p - c) > 0 else -m
        if m @ (e - p) > 0:
            cam.paint(cv, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], b3_lit(col, max(0.0, m[0] * sun[0] + m[1] * sun[2]), lit, shade).reshape(3))
    if cam.e[1] > y1:
        cam.paint(cv, [(p[0], y1, p[1]) for p in P], b3_lit(col, max(0.0, sun[1]) * top, lit, shade).reshape(3))


def b3_tube3(cv, cam, A, B, R, fn):
    """a straight round pipe from A to B with the radius R; fn(s, n, depth) -> colours (s = metres along it, n = the normal of its skin)"""
    A, B, e = np.array(A, float), np.array(B, float), cam.e
    L = float(np.linalg.norm(B - A))
    d = (B - A) / L
    pts = [cam.p(P + a * R * 1.1 * cam.r + b * R * 1.1 * cam.u) for P in (A, B) for a in (-1, 1) for b in (-1, 1)]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    w = (slice(max(0, int(y0 * U)), min(H, int(y1 * U) + 2)), slice(max(0, int(X0 + x0 * U)), min(W, int(X0 + x1 * U) + 2)))
    if w[0].stop <= w[0].start or w[1].stop <= w[1].start:
        return
    a, b = (XN[w] - cam.cx) / cam.f, (cam.cy - YN[w]) / cam.f
    D_ = [cam.w[k] + a * cam.r[k] + b * cam.u[k] for k in range(3)]
    dd = sum(D_[k] * d[k] for k in range(3))
    Dp = [D_[k] - dd * d[k] for k in range(3)]
    ea = float((e - A) @ d)
    ep = (e - A) - ea * d
    qa, qb = sum(q * q for q in Dp), sum(Dp[k] * ep[k] for k in range(3))
    h = np.sqrt(np.maximum(ep @ ep - qb * qb / qa, 0))
    t = (-qb - np.sqrt(np.maximum(qb * qb - qa * (ep @ ep - R * R), 0))) / qa
    s = ea + t * dd
    n = [(ep[k] + t * Dp[k]) / R for k in range(3)]
    k = cam.f * U / np.maximum(t, 1e-3)
    m = np.clip((R - h) * k + 0.5, 0, 1) * np.clip(s * k + 0.5, 0, 1) * np.clip((L - s) * k + 0.5, 0, 1) * (t > 0)
    b3_put(cv, w, fn(s, n, t), m)


def b3_win_of(m, pad=0.0):
    """the window of the picture round the mask m, or None"""
    r, c = np.flatnonzero(m.max(1) > 0.02), np.flatnonzero(m.max(0) > 0.02)
    if not len(r):
        return None
    p = int(pad * U) + 3
    return slice(max(0, r[0] - p), min(H, r[-1] + p)), slice(max(0, c[0] - p), min(W, c[-1] + p))


def b3_fur(cv, m, col, amp=0.007, fire=(0.7, -0.5), wcol='#ffb055', rim=0.9, cool='#7fb4e4', cr=0.35, seed=3):
    """fur with the mask m: a ragged edge of hairs, the light of the fire on the side `fire`, moonlight on the other"""
    w = b3_win_of(m, 2 * amp)
    if w is None:
        return
    k, X, Y = (m[w] > 0.5).astype(np.uint8), XN[w], YN[w]
    dt = lambda q: b3_cv2.distanceTransform(q, b3_cv2.DIST_L2, 5)
    sd = (dt(k) - dt(1 - k)).astype(np.float32)
    g = KS.L2.gauss(sd, max(1.0, 0.8 * amp * U))
    gx, gy = np.gradient(g, axis=1), np.gradient(g, axis=0)
    n = np.maximum(np.hypot(gx, gy), 1e-4)
    nx, ny = -gx / n, -gy / n
    A = amp * U
    h1 = b3_tx(X * 1.9 + 0.17 * seed, Y * 1.9, 0.8, 52)
    h2 = b3_tx(X * 0.9 + 0.31 * seed, Y * 1.3, 1.1, 53)
    a = np.clip((sd + 0.55 * A * h1 + 0.35 * A * h2 + 0.15 * A) / 1.6 + 0.5, 0, 1)
    t = np.clip(sd / (3.4 * A), 0, 1)
    c = C(col) * (0.60 + 0.42 * np.sqrt(t) + 0.20 * h1 + 0.12 * h2)[..., None]
    e = np.exp(-np.clip(sd, 0, None) / (2.1 * A)) * (0.75 + 0.45 * h1)
    L = math.hypot(*fire)
    c = c + C(wcol) * (rim * np.clip(e, 0, 1.4) * np.clip(nx * fire[0] / L + ny * fire[1] / L + 0.10, 0, 1))[..., None]
    c = c + C(cool) * (cr * np.clip(e, 0, 1.4) * np.clip(-0.75 * nx - 0.66 * ny, 0, 1))[..., None]
    b3_put(cv, w, c, a)


def b3_muzzle(cv, x, y, l, w, ang, seed, a=1.0, side=True):
    """the flash before a muzzle at (x, y): l long, w wide, towards the angle ang (degrees, 180 = to the left)"""
    ca, sa = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    m = 1.35 * max(l, w)
    win = (slice(max(0, int((y - m) * U)), min(H, int((y + m) * U) + 1)), slice(max(0, int(X0 + (x - m) * U)), min(W, int(X0 + (x + m) * U) + 1)))
    X, Y = XN[win] - x, YN[win] - y
    if not X.size:
        return
    p, q = (X * ca + Y * sa) / l, (-X * sa + Y * ca) / w
    n = b3_tx(p * 0.10 + 0.31 * seed, q * 0.10, 1.4, 181) * 0.55 + b3_tx(p * 0.26, q * 0.26 + 0.17 * seed, 1.2, 182) * 0.28
    wd = np.interp(p, [-0.10, 0.0, 0.10, 0.40, 0.75, 1.0, 1.2], [0.05, 0.14, 0.26, 0.52, 0.42, 0.16, 0.02])
    e = np.abs(q) / np.maximum(wd * (1 + 0.34 * n), 1e-3)
    v = (1.08 - e * 0.95) * b3_sm(-0.10, 0.02, p) * (1 - 0.72 * b3_sm(0.55, 1.15, p + 0.22 * n)) * b3_sm(1.08, 0.86, p + 0.10 * n)
    for b in ((-58, 58) if side else ()):                                                   # short tongues at the sides
        c_, s_ = math.cos(math.radians(b)), math.sin(math.radians(b))
        r, t = p * l * c_ + q * w * s_, -p * l * s_ + q * w * c_
        v = np.maximum(v, (1 - np.abs(t) / (0.13 * w * np.clip(1 - r / (0.62 * w), 0.02, 1) + 1e-5)) * b3_sm(-0.02 * w, 0.02 * w, r) * b3_sm(0.62 * w, 0.2 * w, r) * 0.9)
    v = np.clip(v, 0, 1)
    b3_put(cv, win, b3_ramp(v, (0, '#a82208'), (0.22, '#f0560e'), (0.45, '#ff9c22'), (0.70, '#ffdc5c'), (1, '#fffdee')), b3_sm(0.03, 0.30, v) * a)
    g = Z()
    g[win] = b3_sm(0.05, 0.6, v)
    cv.add('#ff9a3a', KS.L2.gauss(g, 0.030 * U) * 0.45 * a)


def b3_smith(cv, hx, hy, r, bx, by):
    """the man who strikes the mark: from the side, facing left, the hammer raised; (bx, by) = where the punch stands on the barrel"""
    tilt = -16
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    q = lambda u, v: (hx + (u * ca - v * sa) * r, hy + (u * sa + v * ca) * r)
    p = lambda u, v: (hx + u * r, hy + v * r)
    M_ = lambda P, n=6: KP.curve_m([q(*e) for e in P], n)
    N_ = lambda P, n=6: KP.curve_m([p(*e) for e in P], n)
    T_ = lambda P, w: KP.tube([q(*e) for e in P], [k * r for k in w])
    P_ = lambda P, w: KP.tube([p(*e) for e in P], [k * r for k in w])
    skin, linen, hide, hair = '#c98a5e', '#d8cdb8', '#6e4426', '#2c1c14'
    fire = lambda m, w=0.08, a=0.8, c='#ffb45a': cv.over(c, blur(np.clip(m - shift(m, w * r, 0.25 * w * r), 0, 1), 0.025 * r) * m * a)
    cool = lambda m, w=0.06, a=0.45: cv.over('#86a8d8', blur(np.clip(m - shift(m, -w * r, 0.4 * w * r), 0, 1), 0.02 * r) * m * a)
    # the arm on the far side holds the punch
    ux, uy = (bx - hx) / r, (by - hy) / r
    far = P_([(-0.10, 2.05), (-0.95, 3.10), (ux + 0.75, uy - 0.62)], [1.00, 0.84, 0.66])
    S(cv, far, darken(linen, 0.26), bv=0.24 * r, gl=0.12, sh=0.4, ol=0.6)
    KP.folds(cv, far, [[p(-0.35, 2.2), p(-0.65, 2.75), p(-1.0, 2.9)], [p(-0.75, 3.45), p(-1.05, 3.05), p(-1.25, 3.35)]], 0.12 * r, 0.45)
    fire(far, 0.10, 0.85)
    fa = P_([(ux + 0.95, uy - 0.78), (ux + 0.36, uy - 0.62)], [0.52, 0.44])
    S(cv, fa, skin, bv=0.14 * r, gl=0.25, sh=0.3, ol=0.6)
    fire(fa, 0.07, 0.8)
    # body: shirt, leather apron
    body = N_([(0.30, 1.05), (0.85, 1.00), (1.55, 1.38), (2.05, 2.30), (2.20, 3.80), (2.10, 8.6), (-0.90, 8.6), (-0.85, 5.6), (-0.98, 4.1), (-0.72, 2.80), (-0.30, 1.75)])
    S(cv, body, linen, bv=0.50 * r, gl=0.12, sh=0.45, ol=0.6)
    KP.folds(cv, body, [[p(0.9, 1.6), p(1.3, 2.6), p(1.2, 3.8)], [p(1.5, 1.9), p(1.75, 3.0), p(1.6, 4.4)], [p(0.4, 1.7), p(0.7, 2.6), p(0.5, 3.6)]], 0.20 * r, 0.45)
    ap = N_([(-0.34, 1.95), (0.42, 2.05), (0.72, 3.40), (1.15, 4.20), (1.30, 8.7), (-1.05, 8.7), (-0.95, 5.6), (-1.06, 4.1), (-0.78, 2.80)])
    S(cv, ap, hide, bv=0.30 * r, gl=0.35, sh=0.35, ol=0.65)
    KP.folds(cv, ap, [[p(-0.35, 4.4), p(-0.25, 5.6), p(-0.45, 8)], [p(0.35, 4.3), p(0.55, 5.6), p(0.45, 8)], [p(-0.6, 3.0), p(-0.2, 3.5), p(0.5, 3.6)]], 0.20 * r, 0.5)
    for (a, b) in (((-0.2, 2.6), (0.1, 3.0)), ((0.2, 4.9), (0.55, 5.4)), ((-0.7, 4.7), (-0.5, 5.3))):                                                # scratches in the leather
        cv.over('#b07a4a', P_([a, b], [0.02, 0.05]) * 0.5)
    S(cv, P_([(-0.30, 2.00), (0.18, 1.42), (0.80, 1.12)], [0.22, 0.22, 0.20]), darken(hide, 0.2), bv=0.06 * r, gl=0.3, sh=0.25)
    S(cv, P_([(-1.00, 4.30), (0.1, 4.55), (1.18, 4.30), (2.15, 4.05)], [0.20, 0.24, 0.24, 0.20]), darken(hide, 0.35), bv=0.06 * r, gl=0.3, sh=0.25)
    fire(ap, 0.09, 0.75)
    cool(body, 0.09, 0.5)
    # neck and head
    S(cv, T_([(0.30, 0.65), (0.45, 1.30), (0.62, 1.75)], [1.06, 1.10, 1.30]), darken(skin, 0.14), bv=0.25 * r, gl=0.15, sh=0.2)
    S(cv, P_([(-0.32, 1.72), (0.25, 1.62), (0.95, 1.10)], [0.30, 0.42, 0.40]), '#b03a2e', bv=0.10 * r, gl=0.2, sh=0.3, ol=0.6)                          # neckerchief
    S(cv, P_([(-0.30, 1.72), (-0.52, 2.10)], [0.28, 0.14]), '#9a2e26', bv=0.08 * r, gl=0.2, sh=0.2, ol=0.6)
    S(cv, M_([(0.10, -1.10), (0.66, -1.00), (1.04, -0.50), (1.06, 0.10), (0.92, 0.55), (0.62, 0.86), (0.36, 0.55), (0.10, -0.2)]), hair, bv=0.25 * r, gl=0.3, sh=0.2)
    face = M_([(-0.70, -0.72), (-0.84, -0.40), (-0.915, -0.20), (-0.815, -0.05), (-0.93, 0.10), (-1.12, 0.31), (-1.05, 0.40), (-0.88, 0.42), (-0.95, 0.52), (-0.87, 0.575), (-0.93, 0.66), (-0.84, 0.76), (-0.90, 0.95),
               (-0.76, 1.12), (-0.42, 1.12), (-0.05, 0.95), (0.24, 0.66), (0.55, 0.45), (0.80, 0.0), (0.70, -0.62), (0.25, -1.02), (-0.35, -1.02)], 6)
    S(cv, face, skin, bv=0.30 * r, gl=0.30, sh=0.35, ol=0.65)
    cv.over(np.clip(C(skin) * np.float32([1.10, 0.70, 0.62]), 0, 1), blur(ell(*q(-0.46, 0.34), 0.24 * r, 0.19 * r), 0.09 * r) * face * 0.6)
    cv.over(darken(skin, 0.40), blur(M_([(-0.35, 1.08), (-0.02, 0.86), (0.20, 0.55), (0.45, 0.45), (0.5, 0.9), (0.0, 1.2)]), 0.05 * r) * face * 0.55)
    cv.over('#ffc77e', blur(np.clip(face - shift(face, 0.15 * r, 0.02 * r), 0, 1), 0.03 * r) * face * 0.80)                                            # the flash on the profile
    cv.over(darken(skin, 0.42), blur(ell(*q(-0.60, 0.02), 0.18 * r, 0.13 * r), 0.04 * r) * face * 0.60)
    cv.over('#fff6e6', M_([(-0.755, 0.05), (-0.66, -0.015), (-0.54, 0.02), (-0.50, 0.07), (-0.60, 0.105), (-0.70, 0.105)], 5))
    cv.over('#2a180e', ell(*q(-0.675, 0.055), 0.045 * r, 0.050 * r))
    cv.over('#1c100a', T_([(-0.79, 0.03), (-0.67, -0.045), (-0.52, 0.00), (-0.45, 0.07)], [0.025, 0.055, 0.045, 0.02]))
    cv.over(hair, T_([(-0.88, -0.17), (-0.72, -0.25), (-0.52, -0.24), (-0.38, -0.13)], [0.06, 0.13, 0.11, 0.03]))
    cv.over(darken(skin, 0.45), T_([(-0.985, 0.38), (-0.92, 0.335), (-0.855, 0.35)], [0.02, 0.045, 0.02]) * 0.75)
    beard = M_([(-0.70, 0.98), (-0.62, 0.78), (-0.40, 0.62), (-0.16, 0.42), (0.02, 0.02), (0.02, -0.40), (0.22, -0.36), (0.26, 0.10), (0.24, 0.50), (0.02, 0.92), (-0.34, 1.20), (-0.66, 1.20), (-0.86, 1.08)])
    b3_fur(cv, beard, mix(hair, '#6a4a34', 0.35), 0.075 * r, (-1, -0.1), '#ffb45a', 0.5, cr=0.1, seed=5)
    b3_fur(cv, M_([(-1.00, 0.46), (-0.88, 0.42), (-0.70, 0.46), (-0.52, 0.62), (-0.58, 0.68), (-0.76, 0.57), (-0.90, 0.56), (-1.02, 0.56)]), mix(hair, '#6a4a34', 0.35), 0.045 * r, (-1, -0.1), '#ffb45a', 0.5, cr=0.1, seed=6)
    cv.over('#5a201a', T_([(-0.88, 0.615), (-0.78, 0.625), (-0.68, 0.60)], [0.015, 0.03, 0.012]) * 0.8)
    S(cv, M_([(0.08, 0.02), (0.15, -0.13), (0.29, -0.12), (0.34, 0.03), (0.29, 0.20), (0.20, 0.34), (0.11, 0.37), (0.09, 0.24)]), skin, bv=0.05 * r, gl=0.25, sh=0.2, ol=0.6)
    cv.over(darken(skin, 0.45), T_([(0.15, 0.00), (0.23, -0.05), (0.26, 0.04), (0.21, 0.15)], [0.02, 0.035, 0.035, 0.02]) * 0.75)
    cap = M_([(-0.80, -0.40), (-0.86, -0.72), (-0.62, -1.16), (-0.10, -1.42), (0.45, -1.36), (0.90, -1.02), (1.10, -0.45), (0.98, -0.20), (0.50, -0.36), (0.0, -0.46), (-0.45, -0.44)])
    S(cv, cap, '#5a3a24', bv=0.22 * r, gl=0.25, sh=0.25, ol=0.6)                                 # a leather cap
    S(cv, T_([(-0.90, -0.36), (-0.40, -0.44), (0.30, -0.42), (1.06, -0.22)], [0.15, 0.20, 0.20, 0.17]), '#4a2e1c', bv=0.06 * r, gl=0.3, sh=0.2)
    fire(cap, 0.10, 0.7)
    cool(cap, 0.08, 0.6)
    # hand and punch
    pn = KP.tube([(bx + 0.01 * r, by - 1.62 * r), (bx, by - 0.02 * r)], [0.24 * r, 0.17 * r])
    S(cv, pn, '#aab2bc', bv=0.07 * r, gl=1.0, sh=0.3, ol=0.7)
    S(cv, KP.tube([(bx + 0.01 * r, by - 1.70 * r), (bx + 0.01 * r, by - 1.55 * r)], [0.32 * r, 0.30 * r]), '#8a929c', bv=0.05 * r, gl=0.9, sh=0.2)
    cv.over('#ffd79a', KP.tube([(bx - 0.07 * r, by - 1.55 * r), (bx - 0.05 * r, by - 0.05 * r)], [0.04 * r, 0.03 * r]) * 0.8)
    hd = N_([(ux + 0.52, uy - 0.92), (ux + 0.20, uy - 1.00), (ux + 0.02, uy - 0.90), (ux + 0.04, uy - 0.38), (ux + 0.22, uy - 0.30), (ux + 0.56, uy - 0.42)], 5)
    S(cv, hd, skin, bv=0.10 * r, gl=0.25, sh=0.3, ol=0.6)
    for i in range(4):
        v = uy - 0.90 + 0.155 * i
        f_ = P_([(ux + 0.24, v), (ux - 0.10, v - 0.01), (ux - 0.19, v + 0.045)], [0.165, 0.160, 0.12])
        S(cv, f_, lighten(skin, 0.05), bv=0.05 * r, gl=0.3, sh=0.25, ol=0.6)
        cv.over('#ffc890', blur(np.clip(f_ - shift(f_, 0.05 * r, 0.03 * r), 0, 1), 0.015 * r) * f_ * 0.7)
    # the raised arm, the hammer
    ham = lambda u, v: p(1.30 + u * 0.90 - v * 0.44, -1.42 + u * 0.44 + v * 0.90)                 # u along the handle (towards its butt), v across
    up = P_([(0.95, 1.95), (1.60, 1.60), (2.05, 0.92)], [1.22, 1.08, 0.86])
    S(cv, up, linen, bv=0.30 * r, gl=0.12, sh=0.45, ol=0.6)
    KP.folds(cv, up, [[p(0.95, 1.6), p(1.35, 1.65), p(1.75, 1.35)], [p(1.2, 2.2), p(1.65, 1.95), p(2.0, 1.45)], [p(1.6, 1.05), p(1.95, 1.25), p(2.3, 1.2)]], 0.14 * r, 0.45)
    fore = P_([(2.02, 0.98), (1.95, 0.05), (1.56, -0.92), (1.38, -1.26)], [0.70, 0.72, 0.48, 0.44])
    S(cv, fore, skin, bv=0.20 * r, gl=0.3, sh=0.4, ol=0.65)
    cv.over(darken(skin, 0.35), blur(P_([(2.02, 0.70), (1.92, 0.05), (1.66, -0.55)], [0.05, 0.12, 0.03]), 0.04 * r) * fore * 0.5)
    fire(fore, 0.11, 0.85)
    cool(fore, 0.07, 0.6)
    S(cv, P_([(1.72, 0.88), (2.05, 1.08), (2.38, 0.98)], [0.28, 0.34, 0.28]), lighten(linen, 0.05), bv=0.09 * r, gl=0.15, sh=0.3, ol=0.6)                      # the rolled sleeve
    fire(up, 0.10, 0.65)
    cool(up, 0.09, 0.55)
    hn = KP.tube([ham(0.62, 0.0), ham(-1.62, 0.0)], [0.22 * r, 0.17 * r])
    S(cv, hn, '#a8743e', bv=0.07 * r, gl=0.4, sh=0.35, ol=0.65)
    hh = KP.curve_m([ham(-1.42, -0.50), ham(-1.86, -0.52), ham(-1.90, -0.18), ham(-1.84, 0.46), ham(-1.80, 0.66), ham(-1.46, 0.66), ham(-1.40, 0.44), ham(-1.36, 0.0)], 3)
    S(cv, hh, '#7f8894', bv=0.12 * r, gl=1.0, sh=0.45, ol=0.75)
    cv.over('#ffd090', blur(np.clip(hh - shift(hh, 0.07 * r, 0.05 * r), 0, 1), 0.02 * r) * hh * 0.85)
    fs = N_([(1.12, -1.60), (1.32, -1.76), (1.58, -1.62), (1.68, -1.34), (1.56, -1.10), (1.32, -1.08), (1.13, -1.28)], 5)
    S(cv, fs, skin, bv=0.12 * r, gl=0.25, sh=0.3, ol=0.65)
    for i in range(4):
        a, b = ham(0.30 - 0.185 * i, -0.21), ham(0.27 - 0.185 * i, 0.17)
        f_ = KP.tube([a, ((a[0] + b[0]) / 2 - 0.03 * r, (a[1] + b[1]) / 2 - 0.02 * r), b], [0.17 * r, 0.185 * r, 0.14 * r])
        S(cv, f_, lighten(skin, 0.04), bv=0.05 * r, gl=0.3, sh=0.25, ol=0.6)
        cv.over('#ffc890', blur(np.clip(f_ - shift(f_, 0.05 * r, 0.03 * r), 0, 1), 0.015 * r) * f_ * 0.7)


def b3_master(cv, x, b, s):
    """the proof master behind the timber wall, with hat, long coat and linstock, facing left"""
    q = lambda u, v: (x + u * s, b - v * s)
    T_ = lambda P, w: KP.tube([q(*e) for e in P], [k * s for k in w])
    M_ = lambda P, n=6: KP.curve_m([q(*e) for e in P], n)
    coat, skin = '#34507e', '#d8a27a'
    fire = lambda m, a=0.75, w=0.012: cv.over('#ffb45a', blur(np.clip(m - shift(m, w * s, 0.002 * s), 0, 1), 0.004 * s) * m * a)
    cv.over('#0c0a10', blur(ell(x + 0.06 * s, b, 0.20 * s, 0.022 * s), 0.012 * s) * 0.7)
    for e, k in ((0.075, 0.72), (-0.045, 1.0)):
        S(cv, T_([(e, 0.34), (e + 0.006, 0.20), (e - 0.005, 0.045)], [0.10, 0.078, 0.052]), C('#e8e0d0') * k, bv=0.02 * s, gl=0.2, sh=0.25, ol=0.55)
        S(cv, M_([(e - 0.035, 0.055), (e + 0.035, 0.055), (e + 0.040, 0.0), (e - 0.105, 0.0), (e - 0.095, 0.022)], 4), '#1c1614', bv=0.01 * s, gl=0.6, sh=0.2)
        cv.over('#e0b850', rect(*q(e - 0.055, 0.045), *q(e - 0.030, 0.022)))
    S(cv, T_([(-0.06, 0.74), (-0.20, 0.66), (-0.315, 0.665)], [0.095, 0.080, 0.062]), darken(coat, 0.35), bv=0.02 * s, gl=0.2, sh=0.3)                          # the hand on the edge of the wall
    S(cv, ell(*q(-0.345, 0.665), 0.026 * s, 0.032 * s), skin, bv=0.01 * s, gl=0.2, sh=0.2, ol=0.6)
    body = M_([(0.00, 0.835), (0.075, 0.815), (0.140, 0.745), (0.135, 0.60), (0.110, 0.52), (0.185, 0.36), (0.235, 0.235), (0.02, 0.205), (-0.145, 0.235), (-0.110, 0.40), (-0.095, 0.52), (-0.135, 0.62), (-0.130, 0.73), (-0.070, 0.81)])
    S(cv, body, coat, bv=0.05 * s, gl=0.2, sh=0.4, ol=0.6)
    vest = M_([(-0.075, 0.795), (-0.028, 0.805), (-0.045, 0.62), (-0.040, 0.44), (-0.110, 0.45), (-0.100, 0.54), (-0.130, 0.62), (-0.125, 0.73)]) * body
    S(cv, vest, '#c89a4a', bv=0.02 * s, gl=0.3, sh=0.1, ol=0.4)
    KP.folds(cv, body, [[q(0.03, 0.50), q(0.06, 0.36), q(0.08, 0.22)], [q(-0.02, 0.48), q(-0.03, 0.34), q(-0.05, 0.22)], [q(0.09, 0.50), q(0.13, 0.36), q(0.17, 0.25)]], 0.02 * s, 0.45)
    cv.over('#f0c860', union(*[ell(*q(-0.040 - 0.004 * i, 0.74 - 0.052 * i), 0.0075 * s) for i in range(7)]))
    fire(body)
    S(cv, T_([(-0.055, 0.845), (-0.035, 0.80), (-0.070, 0.745)], [0.075, 0.070, 0.030]), '#f6f0e2', bv=0.01 * s, gl=0.2, sh=0.15)
    hx, hy, r = q(-0.045, 0.905) + (0.079 * s,)
    KP.head(cv, hx, hy, s * 0.96, -1, skin)
    cv.over('#ffc77e', np.clip(ell(hx - 0.42 * r, hy + 0.1 * r, 0.52 * r, 0.75 * r) - ell(hx - 0.12 * r, hy + 0.12 * r, 0.60 * r, 0.85 * r), 0, 1) * 0.7)
    S(cv, KP.curve_m([(hx + 0.95 * r, hy + 0.95 * r), (hx + 1.15 * r, hy + 0.15 * r), (hx + 0.95 * r, hy - 0.60 * r), (hx - 0.10 * r, hy - 0.62 * r), (hx + 0.12 * r, hy - 0.05 * r), (hx + 0.30 * r, hy + 0.55 * r), (hx + 0.55 * r, hy + 1.05 * r)], 5), '#dcd6ca', bv=0.02 * s, gl=0.3, sh=0.1)
    for v in (0.15, 0.55, 0.92):
        S(cv, KP.tube([(hx + 0.20 * r, hy + v * r), (hx + 1.10 * r, hy + v * r)], [0.36 * r, 0.40 * r]), '#ece6da', bv=0.008 * s, gl=0.3, sh=0.15, ol=0.4)
    S(cv, KP.tube([(hx + 1.0 * r, hy + 1.0 * r), (hx + 1.35 * r, hy + 1.7 * r)], [0.40 * r, 0.22 * r]), '#2a2430', bv=0.006 * s, gl=0.3, sh=0.15)
    ht = KP.curve_m([(hx - 1.80 * r, hy - 0.60 * r), (hx - 0.95 * r, hy - 1.12 * r), (hx - 0.20 * r, hy - 1.62 * r), (hx + 0.75 * r, hy - 1.45 * r), (hx + 1.70 * r, hy - 1.18 * r), (hx + 1.15 * r, hy - 0.42 * r), (hx, hy - 0.50 * r), (hx - 0.95 * r, hy - 0.46 * r)], 5)
    S(cv, ht, '#2a2228', bv=0.02 * s, gl=0.35, sh=0.3, ol=0.6)
    cv.over('#f0c860', KP.tube([(hx - 1.72 * r, hy - 0.62 * r), (hx - 0.80 * r, hy - 0.62 * r), (hx + 0.30 * r, hy - 0.70 * r), (hx + 1.62 * r, hy - 1.10 * r)], [0.11 * r] * 4) * 0.95)
    fire(ht, 0.6)
    # the linstock: a staff with a fork, the slow match glows
    S(cv, T_([(-0.205, 0.0), (-0.185, 0.60), (-0.165, 1.12)], [0.022, 0.022, 0.020]), '#8a5a32', bv=0.006 * s, gl=0.3, sh=0.3, ol=0.6)
    cv.over('#e8d8b0', union(*[T_([(-0.197 + 0.0, v), (-0.150, v + 0.02)], [0.018, 0.018]) for v in np.arange(0.88, 1.08, 0.036)]) * 0.95)
    mx, my = q(-0.215, 1.150)
    S(cv, T_([(-0.165, 1.10), (-0.150, 1.16), (-0.205, 1.155)], [0.020, 0.018, 0.016]), '#d8c8a0', bv=0.004 * s, gl=0.2, sh=0.2)
    glowdot(cv, mx, my, 0.016 * s, '#ff7a20', 1.0)
    cv.over('#fff0b0', ell(mx, my, 0.009 * s))
    st = [(mx - 0.03 * s * math.sin(5 * t) * (0.3 + t), my - 0.42 * s * t) for t in np.linspace(0, 1, 14)]
    cv.over('#c8ccd8', blur(KP.tube(st, list(0.045 * s * (0.15 + np.linspace(0, 1, 14)))), 0.012 * s) * 0.42)
    S(cv, T_([(0.045, 0.755), (0.045, 0.61), (-0.090, 0.575), (-0.170, 0.590)], [0.120, 0.105, 0.088, 0.072]), lighten(coat, 0.06), bv=0.026 * s, gl=0.2, sh=0.4, ol=0.6)
    S(cv, T_([(-0.125, 0.582), (-0.172, 0.592)], [0.096, 0.094]), '#c89a4a', bv=0.012 * s, gl=0.2, sh=0.25)
    S(cv, ell(*q(-0.200, 0.600), 0.036 * s, 0.040 * s), skin, bv=0.014 * s, gl=0.25, sh=0.25, ol=0.6)
    for v in (0.622, 0.600, 0.578):
        S(cv, T_([(-0.180, v), (-0.226, v - 0.002)], [0.021, 0.018]), lighten(skin, 0.05), bv=0.005 * s, gl=0.25, sh=0.15, ol=0.45)


def b3_boy(cv, x, b, s):
    """the apprentice crouches with both hands on his ears and his eyes shut tight"""
    q = lambda u, v: (x + u * s, b - v * s)
    T_ = lambda P, w: KP.tube([q(*e) for e in P], [k * s for k in w])
    M_ = lambda P, n=6: KP.curve_m([q(*e) for e in P], n)
    skin = '#e2ac84'
    cv.over('#0c0a10', blur(ell(x + 0.04 * s, b, 0.42 * s, 0.05 * s), 0.02 * s) * 0.7)
    S(cv, M_([(-0.26, 0.10), (-0.30, 0.42), (-0.20, 0.66), (0.0, 0.72), (0.20, 0.66), (0.32, 0.42), (0.30, 0.08), (0.0, 0.03)]), '#7a5a3a', bv=0.10 * s, gl=0.15, sh=0.4, ol=0.6)        # his back and waistcoat
    for g in (-1, 1):
        S(cv, T_([(g * 0.20, 0.12), (g * 0.24, 0.42), (g * 0.17, 0.06)], [0.17, 0.20, 0.13]), '#4a5a6e', bv=0.05 * s, gl=0.15, sh=0.35, ol=0.6)
        S(cv, T_([(g * 0.17, 0.10), (g * 0.18, 0.04)], [0.12, 0.11]), '#e4dcc8', bv=0.03 * s, gl=0.2, sh=0.2, ol=0.5)
        S(cv, M_([(g * 0.10, 0.06), (g * 0.24, 0.06), (g * 0.27, 0.0), (g * 0.07, 0.0)], 4), '#2a1c14', bv=0.02 * s, gl=0.4, sh=0.2, ol=0.5)
    hx, hy, r = x - 0.010 * s, b - 0.90 * s, 0.165 * s
    S(cv, T_([(0.0, 0.78), (0.0, 0.66)], [0.17, 0.20]), darken(skin, 0.2), bv=0.03 * s, sh=0.1)
    S(cv, M_([(-0.12, 0.72), (0.0, 0.62), (0.12, 0.72), (0.10, 0.66), (0.0, 0.56), (-0.10, 0.66)], 4), '#c03a2e', bv=0.02 * s, sh=0.2)
    S(cv, ell(hx, hy, 0.96 * r, 1.04 * r), skin, bv=0.6 * r, gl=0.2, sh=0.25, ol=0.6)
    f = lambda u, v: (hx + u * r, hy + v * r)
    F_ = lambda P, w: KP.tube([f(*e) for e in P], [k * r for k in w])
    cv.over(np.clip(C(skin) * np.float32([1.08, 0.66, 0.58]), 0, 1), blur(union(ell(*f(-0.50, 0.32), 0.26 * r, 0.20 * r), ell(*f(0.50, 0.32), 0.26 * r, 0.20 * r)), 0.10 * r) * 0.75)
    for g in (-1, 1):                                                                         # eyes squeezed shut, brows drawn together
        cv.over('#3a1c12', union(F_([(g * 0.58, -0.10), (g * 0.36, 0.05), (g * 0.16, 0.00)], [0.05, 0.11, 0.05]), F_([(g * 0.55, 0.16), (g * 0.36, 0.05)], [0.04, 0.08])))
        cv.over('#4a2a18', F_([(g * 0.62, -0.32), (g * 0.36, -0.30), (g * 0.12, -0.16)], [0.06, 0.13, 0.09]))
    cv.over(darken(skin, 0.4), F_([(-0.04, 0.12), (0.06, 0.26), (-0.05, 0.28)], [0.05, 0.08, 0.05]) * 0.7)
    cv.over('#fffaf0', F_([(-0.26, 0.56), (0.0, 0.52), (0.26, 0.56)], [0.10, 0.17, 0.10]))
    cv.over('#5a201a', union(F_([(-0.32, 0.55), (0.0, 0.44), (0.32, 0.55)], [0.04, 0.05, 0.04]), F_([(-0.30, 0.60), (0.0, 0.62), (0.30, 0.60)], [0.04, 0.05, 0.04]), F_([(-0.10, 0.46), (-0.10, 0.62)], [0.025] * 2), F_([(0.10, 0.46), (0.10, 0.62)], [0.025] * 2)))
    S(cv, KP.curve_m([f(-0.98, -0.12), f(-1.02, -0.62), f(-0.55, -1.12), f(0, -1.22), f(0.55, -1.12), f(1.02, -0.62), f(0.98, -0.12), f(0.66, -0.52), f(0.2, -0.66), f(-0.3, -0.60), f(-0.7, -0.46)], 5), '#b87a34', bv=0.2 * r, gl=0.3, sh=0.05, ol=0.5)
    S(cv, KP.curve_m([f(-1.10, -0.62), f(-0.95, -1.30), f(-0.2, -1.62), f(0.65, -1.45), f(1.12, -0.95), f(1.10, -0.62), f(0.0, -0.86)], 5), '#5a6a4a', bv=0.2 * r, gl=0.2, sh=0.2, ol=0.6)
    for g in (-1, 1):
        S(cv, T_([(g * 0.23, 0.60), (g * 0.43, 0.68), (g * 0.24, 0.86)], [0.15, 0.13, 0.095]), '#e8dfca', bv=0.04 * s, gl=0.15, sh=0.35, ol=0.6)
        S(cv, ell(hx + g * 1.08 * r, hy + 0.10 * r, 0.32 * r, 0.42 * r), lighten(skin, 0.04), bv=0.14 * r, gl=0.25, sh=0.25, ol=0.6)
        for v in (-0.22, -0.04, 0.14):
            cv.over(darken(skin, 0.4), F_([(g * 0.86, v - 0.06), (g * 1.26, v)], [0.04, 0.05]) * 0.6)


def b3_spurts(cv, cam, rn):
    """the balls strike the bank: sand flies up in fans"""
    for z, h, a in ((7.0, 0.8, 0.6), (6.1, 1.0, 0.75), (5.35, 1.25, 0.9), (4.75, 1.45, 1.0), (4.2, 1.6, 1.0), (3.72, 1.5, 1.0)):
        bx, by = cam.p((-2.72, 1.18, z))
        k = cam.s((-2.72, 1.18, z))
        b3_cloud(cv, [(bx + 0.05 * j * k * h, by - 0.17 * j * k * h, (0.09 + 0.040 * j) * k * h, 0.62 - 0.085 * j) for j in range(6)], int(z * 10), '#ffe2a4', '#a4743e', (0.75, 0.55), 0.95, 0.85 * a, 1.8, 0.03)
        for i in range(150):
            b = rn.normal(0.10, 0.36)
            v, t_ = rn.uniform(0.45, 1.0) * 1.25 * h * k, rn.uniform(0.35, 1.0)
            f = lambda t_: (bx + v * math.sin(b) * t_, by - v * math.cos(b) * t_ + 0.42 * v * t_ * t_)
            if i % 6 == 0:
                b3_ln(cv, [f(t_ - 0.035), f(t_)], [0.0008, 0.0024], '#ffe6b0', 0.8 * a)
            else:
                cv.over(('#ffe2a8', '#dca862', '#a8703a')[i % 3], ell(*f(t_), rn.uniform(0.0010, 0.0026)) * 0.85 * a)


def b3_cat(cv, x, b, s):
    """the cat of the house leaves at a leap, its tail like a bottle brush"""
    q = lambda u, v: (x + u * s, b - v * s)
    T_ = lambda P, w: KP.tube([q(*e) for e in P], [k * s for k in w])
    M_ = lambda P, n=6: KP.curve_m([q(*e) for e in P], n)
    cv.over('#0c0808', blur(ell(x + 0.10 * s, b + 0.36 * s, 0.95 * s, 0.12 * s), 0.10 * s) * 0.80)
    fur, dark, white, fire = '#d8883a', '#8a4416', '#f6ead6', (-0.85, -0.45)
    K = dict(cr=0.0, wcol='#ffdc96')
    far = union(T_([(0.36, 0.34), (0.66, 0.12), (0.92, 0.02), (1.04, 0.03)], [0.22, 0.16, 0.115, 0.125]), T_([(-0.36, 0.36), (-0.54, 0.10), (-0.78, 0.00), (-0.95, -0.11)], [0.32, 0.19, 0.120, 0.120]))
    b3_fur(cv, far, dark, 0.016 * s, fire, rim=0.5, seed=3, **K)
    tail = T_([(-0.48, 0.50), (-0.66, 0.70), (-0.76, 0.98), (-0.70, 1.26), (-0.54, 1.44)], [0.16, 0.30, 0.42, 0.40, 0.12])
    b3_fur(cv, tail, fur, 0.040 * s, fire, rim=1.0, seed=4, **K)
    for P in ([(-0.92, 0.90), (-0.74, 0.88), (-0.56, 0.98)], [(-0.90, 1.18), (-0.70, 1.14), (-0.52, 1.20)]):
        cv.over(dark, blur(T_(P, [0.07, 0.09, 0.05]), 0.016 * s) * tail * 0.55)
    body = union(M_([(-0.56, 0.30), (-0.54, 0.54), (-0.28, 0.72), (0.06, 0.74), (0.38, 0.70), (0.60, 0.60), (0.58, 0.36), (0.40, 0.20), (0.05, 0.23), (-0.24, 0.20), (-0.44, 0.14)]),
                 T_([(0.42, 0.38), (0.72, 0.27), (0.98, 0.25), (1.13, 0.33)], [0.24, 0.17, 0.120, 0.135]), T_([(-0.36, 0.38), (-0.62, 0.24), (-0.88, 0.23), (-1.08, 0.12)], [0.38, 0.21, 0.125, 0.125]))
    b3_fur(cv, body, fur, 0.018 * s, fire, rim=0.95, seed=5, **K)
    cv.over(white, blur(M_([(0.62, 0.52), (0.60, 0.34), (0.40, 0.18), (0.02, 0.21), (0.10, 0.28), (0.36, 0.34), (0.50, 0.50)]), 0.020 * s) * body * 0.85)
    for u in (-0.30, -0.08, 0.14):                                                              # three broad stripes over the back
        cv.over(dark, blur(T_([(u, 0.75), (u + 0.05, 0.60), (u + 0.02, 0.44)], [0.100, 0.075, 0.015]), 0.014 * s) * body * 0.62)
    for u, v in ((1.09, 0.315), (-1.04, 0.135)):
        cv.over(white, blur(ell(*q(u, v), 0.075 * s, 0.070 * s), 0.010 * s) * body)
    for P in ([(0.54, 0.76), (0.40, 1.06), (0.74, 0.90)], [(0.76, 0.90), (0.84, 1.13), (0.98, 0.80)]):
        e = poly([q(*k) for k in P])
        b3_fur(cv, e, fur, 0.010 * s, fire, rim=0.9, seed=8, **K)
        c = (sum(k[0] for k in P) / 3, sum(k[1] for k in P) / 3)
        cv.over('#b8584a', poly([q(c[0] + 0.5 * (k[0] - c[0]), c[1] - 0.02 + 0.5 * (k[1] - c[1])) for k in P]) * 0.8)
    head = M_([(0.50, 0.66), (0.54, 0.82), (0.70, 0.90), (0.88, 0.88), (1.01, 0.76), (1.03, 0.62), (0.94, 0.49), (0.76, 0.44), (0.58, 0.50)])
    b3_fur(cv, head, lighten(fur, 0.05), 0.014 * s, fire, rim=0.9, seed=6, **K)
    for u in (0.70, 0.79, 0.88):
        cv.over(dark, blur(T_([(u, 0.885), (u + 0.006, 0.805)], [0.045, 0.012]), 0.006 * s) * head * 0.7)
    cv.over(white, blur(ell(*q(0.865, 0.545), 0.115 * s, 0.080 * s), 0.012 * s) * head)
    cv.over('#4a1814', M_([(0.80, 0.525), (0.87, 0.545), (0.94, 0.525), (0.92, 0.455), (0.87, 0.435), (0.82, 0.455)], 5))
    cv.over('#e07a72', ell(*q(0.87, 0.460), 0.035 * s, 0.016 * s))
    cv.over('#c0504a', ell(*q(0.872, 0.590), 0.030 * s, 0.021 * s))
    for u in (0.725, 0.945):                                                                    # eyes as big as saucers
        k = 1.0 if u < 0.9 else 0.80
        cv.over('#2a140a', ell(*q(u, 0.685), 0.094 * k * s, 0.094 * s))
        cv.over('#f4ff9a', ell(*q(u, 0.685), 0.075 * k * s, 0.076 * s))
        cv.over('#100a08', ell(*q(u + 0.014, 0.682), 0.030 * k * s, 0.036 * s))


def b3_proof_hall(cv):
    """the proof of the barrels: a train of powder runs along the bench and fires one after the other into a bank of sand"""
    rn = np.random.default_rng(1637)
    cam = B3Cam((0.0, 1.80, 0.0), 0.0, 0.0, 0.86, 0.470, 0.395)
    XW, XR_, ZF, TOP_ = -3.7, 4.3, 14.0, 4.7
    FL = [(-2.05, 1.18, 3.65, 1.15), (-2.10, 1.20, 4.25, 1.0), (-2.15, 1.22, 4.95, 0.75), (-2.3, 1.3, 6.2, 0.35)]
    WX0, WX1, WZ0, WZ1, WH = 1.02, 1.34, 4.55, 9.2, 2.35                                     # the timber wall

    def glow_(X, Y, Z, n, shade=True):
        e = 0.0
        for fx, fy, fz, i in FL:
            lx, ly, lz = fx - X, fy - Y, fz - Z
            d2 = lx * lx + ly * ly + lz * lz
            c = np.clip((lx * n[0] + ly * n[1] + lz * n[2]) / np.sqrt(d2 + 1e-6) * 0.85 + 0.12, 0, 1)
            k = 1.0
            if shade:
                t = np.clip((WX0 - X) / np.where(np.abs(lx) < 1e-4, 1e-4, lx), 0, 1)
                yy, zz = Y + ly * t, Z + lz * t
                k = 1 - 0.92 * (X > WX1 - 0.02) * b3_sm(WZ0 - 0.18, WZ0 + 0.10, zz) * b3_sm(WZ1 + 0.1, WZ1 - 0.1, zz) * b3_sm(WH + 0.15, WH - 0.12, yy)
            e = e + i * c * k / (0.35 + 0.17 * d2)
        return e
    COOL, WARM = C('#5a7098'), C('#ffa850')

    def lit(alb, X, Y, Z, n, amb=0.42, shade=True, k=1.0):
        a = alb if isinstance(alb, np.ndarray) and alb.ndim == 3 else np.broadcast_to(C(alb), X.shape + (3,))
        e = glow_(X, Y, Z, n, shade) * k
        c = a * (COOL * amb + WARM * (1.05 * e)[..., None] + C('#ff7a30') * 0.03)
        return 1 - np.exp(-1.55 * c)

    def bricks(U_, V_, seed):
        tn, jt = b3_blocks(U_, V_, 0.27, 0.090, seed, 0.012, 0.0)
        c = b3_ramp(tn + 0.10 * b3_tx(U_ * 0.3, V_ * 0.3, 1.5, 191), (0, '#6a2e20'), (0.5, '#a8543a'), (1, '#cc7a54'))
        return b3_lerp(c, C('#b8a890'), 0.75 * jt) * (0.90 + 0.10 * b3_tx(U_ * 0.12, V_ * 0.10, 1.6, 192))[..., None]
    # ------------------------------------------------------------------------------- the hall: brick walls, floor, beams, high windows full of blue daylight
    cam.paint(cv, [(XW, 0, ZF), (XR_, 0, ZF), (XR_, TOP_, ZF), (XW, TOP_, ZF)], lambda X, Y, Z, D_: lit(bricks(X, Y, 1), X, Y, Z, (0, 0, -1), 0.55, k=1.6))
    cam.paint(cv, [(XW, 0, 1), (XW, 0, ZF), (XW, TOP_, ZF), (XW, TOP_, 1)], lambda X, Y, Z, D_: lit(bricks(Z, Y, 2), X, Y, Z, (1, 0, 0), 0.42, False))
    cam.paint(cv, [(XR_, 0, 1), (XR_, 0, ZF), (XR_, TOP_, ZF), (XR_, TOP_, 1)], lambda X, Y, Z, D_: lit(bricks(Z, Y, 3), X, Y, Z, (-1, 0, 0), 0.66))
    cam.paint(cv, [(XW, TOP_, 1), (XR_, TOP_, 1), (XR_, TOP_, ZF), (XW, TOP_, ZF)], lambda X, Y, Z, D_: lit(C('#5a4030') * (0.8 + 0.2 * b3_hash(np.floor(X / 0.32), 1, 1) - 0.4 * ((X / 0.32) % 1 < 0.06))[..., None], X, Y, Z, (0, -1, 0), 0.30, False))

    def floor(X, Y, Z, D_):
        tn, jt = b3_blocks(X, Z, 0.95, 0.70, 5, 0.03 + 0.003 * D_)
        a = C('#a08c74') * (0.82 + 0.20 * tn + 0.08 * b3_tx(X * 0.3, Z * 0.3, 1.5, 193))[..., None] * (1 - 0.45 * jt)[..., None]
        return lit(a, X, Y, Z, (0, 1, 0), 0.40, k=0.35 + 1.5 * b3_sm(0.0, 2.6, X))
    cam.paint(cv, [(XW, 0, 1.3), (XR_, 0, 1.3), (XR_, 0, ZF), (XW, 0, ZF)], floor)
    wins = [(XW + 0.02, z) for z in (5.2, 7.5, 9.8, 12.1)]
    for x, z in wins:
        ar = lambda g: [(x, 2.35, z - g), (x, 2.35, z + g)] + [(x, 3.35 + g * math.sin(a), z + g * math.cos(a)) for a in np.linspace(0, math.pi, 13)]
        cam.paint(cv, ar(0.86), '#c8b49a' if z > 7 else '#e0b488')
        cam.paint(cv, ar(0.70), lambda X, Y, Z, D_, z=z: b3_ramp((Y - 2.35) / 1.7, (0, '#86b0e0'), (0.6, '#b8d8f8'), (1, '#e8f6ff')))
        for y in (2.75, 3.15, 3.55):
            b3_ln(cv, [cam.p((x, y, z - 0.68)), cam.p((x, y, z + 0.68))], 0.05 * cam.s((x, y, z)), '#4a3a34')
        for u in (-0.28, 0.28):
            b3_ln(cv, [cam.p((x, 2.35, z + u)), cam.p((x, 3.95, z + u))], 0.05 * cam.s((x, 3, z)), '#4a3a34')
    for z in (12.6, 10.8, 9.0, 7.2, 5.6):                                                       # tie beams
        for (y0, y1, zz, n) in ((4.05, 4.42, z, (0, 0, -1)),):
            cam.paint(cv, [(XW, y0, zz), (XR_, y0, zz), (XR_, y1, zz), (XW, y1, zz)], lambda X, Y, Z, D_: lit(C('#7a5436') * (0.92 + 0.10 * b3_tx(X * 0.10, Y * 1.2, 1.3, 194))[..., None], X, Y, Z, (0, -0.35, -0.94), 0.42, False, 1.3))
        cam.paint(cv, [(XW, 4.05, z), (XR_, 4.05, z), (XR_, 4.05, z + 0.32), (XW, 4.05, z + 0.32)], lambda X, Y, Z, D_: lit('#6a482e', X, Y, Z, (0, -1, 0), 0.25, False, 1.3))
    # the far door, barrels that wait along the right wall
    b3_fill(cv, [cam.p((1.9 + 0.75 * math.cos(a), 2.1 + 0.75 * math.sin(a), ZF - 0.02)) for a in np.linspace(0, math.pi, 14)] + [cam.p((1.15, 0, ZF - 0.02)), cam.p((2.65, 0, ZF - 0.02))], '#241a1c')
    for z in np.arange(13.4, 5.0, -0.30):
        a, b = (XR_ - 0.55, 0.02, z), (XR_ - 0.10, 1.75 + 0.12 * math.sin(z * 9), z)
        k = cam.s(a)
        b3_ln(cv, cam.pp([a, b]), [0.085 * k, 0.060 * k], '#23262e')
        b3_ln(cv, [(p_[0] - 0.014 * k, p_[1]) for p_ in cam.pp([a, b])], [0.020 * k, 0.014 * k], '#8fa8cc', 0.85)
    for y in (0.55, 1.25):
        b3_ln(cv, cam.pp([(XR_ - 0.42 + 0.26 * (y - 0.55), y, 13.6), (XR_ - 0.42 + 0.26 * (y - 0.55), y, 4.9)]), [0.09 * cam.s((XR_, y, 13.6)), 0.09 * cam.s((XR_, y, 4.9))], '#5a3e2a')

    # ------------------------------------------------------------------------------- the bank of sand against the left wall
    zs, xs = np.concatenate([np.linspace(2.2, 6, 26), np.linspace(6.3, 13.9, 18)]), np.linspace(-1.92, XW, 17)

    def ht(x, z):
        t = np.clip((-1.92 - x) / 1.55, 0, 1)
        return 1.95 * t ** 0.8 * (1 + 0.10 * math.sin(z * 1.7) + 0.06 * math.sin(z * 4.1 + x)) + 0.05 * math.sin(z * 7 + x * 5) * t

    def sand(z, x, D_):
        h = lambda a, b: 0.085 * b3_tx(b * 0.16, a * 0.16, 1.7, 195) + 0.012 * b3_tx(b * 0.6, a * 0.6, 1.3, 196)
        e = 0.03
        gx, gz = (h(x + e, z) - h(x - e, z)) / (2 * e), (h(x, z + e) - h(x, z - e)) / (2 * e)
        n = np.stack([0.70 - 0.55 * gx, np.full_like(x, 0.70), -0.55 * gz], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        t = np.clip((-1.92 - x) / 1.55, 0, 1)
        a = C('#d2b07c') * (0.92 + 0.045 * b3_tx(x * 1.2, z * 1.2, 1.0, 197))[..., None]
        cr = (b3_hash(np.floor(z / 0.42), 1, 9) - 0.5) * 0.25 + 0.42                             # where the balls went in
        d = np.hypot((z % 0.42) - 0.21, (t - cr) * 1.3)
        a = a * (1 - 0.62 * b3_sm(0.10, 0.04, d) * (z > 3.4))[..., None]
        return lit(a.astype(np.float32), x, 1.6 * t, z, (n[..., 0], n[..., 1], n[..., 2]), 0.42, False, 0.62)
    b3_sheet(cv, cam, [[(x, ht(x, z), z) for x in xs] for z in zs], zs, xs, sand)
    for z in np.arange(2.35, 13, 0.9):                                                          # planks that hold its foot
        cam.box(cv, (-1.96, -1.86), (0, 0.42), (z, z + 0.86), '#8a6040', (0.2, 0.5, -0.6), '#e0a070', '#4a4658')

    # ------------------------------------------------------------------------------- the smoke of those that have fired
    B = []
    for i in range(34):
        z = 5.2 + 7.5 * rn.random()
        x, y = cam.p((-1.9 + 1.8 * rn.random() - 0.5, 1.0 + 1.9 * rn.random() ** 1.3, z))
        B.append((x, y, rn.uniform(0.35, 0.75) * cam.s((0, 1, z)), 0.34))
    for i in range(20):                                                                         # it drifts on through the hall
        x, y = cam.p((-0.5 + 1.9 * rn.random(), 0.9 + 2.5 * rn.random(), 9.0 + 4.5 * rn.random()))
        B.append((x, y, rn.uniform(0.075, 0.120), 0.13))
    b3_cloud(cv, B, 2, '#e6cdb0', '#777285', (-0.6, 0.45), 0.55, 0.82, 0.6, 0.045)
    b3_spurts(cv, cam, rn)
    # light from the windows in it
    for x, z in wins[:3]:
        ps = [cam.p((x, y, z + g)) for y, g in ((3.95, -0.4), (3.95, 0.4), (2.4, 0.68), (2.4, -0.68))]
        pe = [cam.p((x + 4.6, y - 3.3, z + g + 0.5)) for y, g in ((3.95, -0.4), (3.95, 0.4), (2.4, 0.68), (2.4, -0.68))]
        hull = b3_cv2.convexHull(np.float32(ps + pe))[:, 0, :]
        m = blur(poly([tuple(map(float, h_)) for h_ in hull]), 0.012)
        x0 = cam.p((x, 3, z))[0]
        cv.add('#9cc4f4', m * np.clip(1 - (XN - x0) / 0.62, 0, 1) * 0.15)

    # ------------------------------------------------------------------------------- the bench with the barrels
    BX0, BX1, BY = -1.52, -0.30, 0.72
    wood = lambda c, n, amb=0.5, k=1.0, s1=0.35, s2=2.2: (lambda X, Y, Z, D_: lit(C(c) * (0.90 + 0.13 * b3_tx(Z * s1 * 0.4, (X + Y) * s2, 1.3, 198))[..., None], X, Y, Z, n, amb, False, k))
    cam.paint(cv, [(BX1, 0.0, 1.2), (BX1, 0.0, 11.5), (BX1, BY - 0.22, 11.5), (BX1, BY - 0.22, 1.2)], '#120d10', 0.72)
    for z in np.arange(11.0, 1.2, -1.15):
        cam.box(cv, (BX1 - 0.20, BX1 - 0.01), (0, BY), (z, z + 0.20), '#7a5030', (0.55, 0.5, -0.6), '#a08890', '#3a3844')
    cam.paint(cv, [(BX1, BY - 0.24, 1.0), (BX1, BY - 0.24, 11.6), (BX1, BY, 11.6), (BX1, BY, 1.0)], wood('#8a5c38', (1, 0, 0), 0.72))
    cam.paint(cv, [(BX0, BY, 1.0), (BX0, BY, 11.6), (BX1, BY, 11.6), (BX1, BY, 1.0)], wood('#a87446', (0, 1, 0), 0.50, 1.3))
    for x in (-1.36, -0.62):                                                                    # two rails with notches
        cam.paint(cv, [(x + 0.10, BY, 1.0), (x + 0.10, BY, 11.6), (x + 0.10, BY + 0.085, 11.6), (x + 0.10, BY + 0.085, 1.0)], wood('#8a5c38', (1, 0, 0), 0.60))
        cam.paint(cv, [(x - 0.02, BY + 0.085, 1.0), (x - 0.02, BY + 0.085, 11.6), (x + 0.10, BY + 0.085, 11.6), (x + 0.10, BY + 0.085, 1.0)], wood('#b88250', (0, 1, 0), 0.55, 1.2))
    Zb = np.arange(1.62, 11.3, 0.43)
    fire_z = 3.62                                                                               # so far has the fire run
    px_ = -0.445
    tr = [cam.p((px_ + 0.010 * math.sin(z * 9), BY + 0.012, z)) for z in np.arange(1.2, fire_z, 0.08)]
    b3_ln(cv, tr, [0.050 * cam.s((0, BY, z)) for z in np.arange(1.2, fire_z, 0.08)], '#17141a')
    for i in range(150):
        z = rn.uniform(1.4, fire_z)
        x, y = cam.p((px_ + rn.normal(0, 0.022), BY + 0.012, z))
        cv.over('#3a3640' if i % 3 else '#6a6470', ell(x, y, 0.006 * cam.s((0, BY, z))))
    order = sorted(range(len(Zb)), key=lambda i: -Zb[i])

    def steel(ax):
        def fn(s, n, D_):
            X, Y = ax[0] + s * -1.0, np.full(np.shape(s), ax[1])
            e = glow_(X, Y, np.full(np.shape(s), ax[2]), n, False)
            sky_ = np.clip(0.5 + 0.8 * n[1] - 0.2 * n[2], 0, 1)
            c = C('#8c8c94') * (C('#9fb0cc') * (0.10 + 0.74 * sky_ ** 3)[..., None] + C('#ffa24a') * (1.25 * e)[..., None] + 0.03)
            sp = np.clip(0.62 * n[1] - 0.46 * n[2] - 0.62 * n[0] * 0, 0, 1) ** 18
            c = c + C('#cfe2ff') * (0.75 * sp)[..., None] + C('#ffb050') * (0.45 * np.clip(0.75 * n[2] + 0.45 * n[1], 0, 1) ** 6 * np.clip(e, 0, 1.5))[..., None]
            return (1 - np.exp(-1.5 * c)).astype(np.float32)
        return fn
    flash = []
    for i in order:
        z = float(Zb[i])
        y = BY + 0.085 + 0.052
        k = cam.s((-1, y, z))
        p0, p1, p2, p3 = (-0.40, y, z), (-0.92, y, z), (-1.30, y, z), (-1.66, y, z)
        a, b = cam.p((-0.4, BY + 0.01, z - 0.06)), cam.p((-1.5, BY + 0.01, z - 0.06))
        b3_ln(cv, [a, b], [0.10 * k, 0.07 * k], '#160f10', 0.55)
        b3_tube3(cv, cam, p0, p1, 0.056, steel(p0))
        b3_tube3(cv, cam, p1, p3, 0.043, steel(p1))
        for q0, r in ((-0.93, 0.061), (-1.62, 0.049)):
            b3_tube3(cv, cam, (q0 + 0.022, y, z), (q0 - 0.022, y, z), r, steel((q0, y, z)))
        b3_tube3(cv, cam, (-0.36, y, z), (-0.40, y, z), 0.040, steel(p0))
        (tx, ty), kk = cam.p((-0.455, y + 0.045, z - 0.02)), cam.s(p0)
        cv.over('#0a0a0c', ell(tx, ty, 0.011 * kk, 0.008 * kk))
        for x in (-0.60, -1.34):                                                                # iron clamps over them
            if z < 6:
                b3_tube3(cv, cam, (x + 0.018, y, z), (x - 0.018, y, z), 0.060 if x > -0.9 else 0.047, lambda s, n, D_, x=x: np.clip(C('#4a4248') * (0.5 + 0.8 * np.clip(n[1], 0, 1))[..., None] + C('#ff9a40') * (0.20 * np.clip(n[2], 0, 1))[..., None], 0, 1))
        if fire_z - 0.1 < z < fire_z + 1.45:
            flash.append((z, cam.p((-1.67, y, z)), cam.s((-1.67, y, z)), (tx, ty), kk))
        elif z >= fire_z + 1.45 and z < 8:                                                      # these have just fired
            x, y_ = cam.p((-1.75, y + 0.04, z))
            b3_cloud(cv, [(x - 0.10 * j * k, y_ - 0.05 * j * k, (0.10 + 0.05 * j) * k, 0.5) for j in range(4)], i, '#f0d4b0', '#857e8c', (0.4, 0.5), 0.6, 0.70, 1.2, 0.025)
    for j, (z, (x, y), k, (tx, ty), kk) in enumerate(flash):
        g = 1.0 - 0.04 * (len(flash) - 1 - j)
        b3_cloud(cv, [(x - (0.55 + 0.42 * math.cos(a)) * k, y - (0.12 + 0.34 * math.sin(a)) * k, 0.20 * k, 0.55) for a in np.arange(0.3, 6.2, 0.9)], j + 7, '#ffd094', '#9a4a2a', (0.5, 0.4), 0.8, 0.70, 1.4, 0.03)
        b3_muzzle(cv, x, y, 1.02 * k * g, 0.80 * k * g, 180 - 9 * (j % 2), j + 1, side=j == len(flash) - 1)
        KS.flame(cv, tx, ty + 0.02 * kk, 0.26 * kk * g)
        cv.add('#ffb050', np.exp(-((XN - tx) ** 2 + (YN - ty) ** 2) / (0.22 * kk) ** 2) * 0.45)
    # the fire on the train: it hisses towards us
    fx, fy = cam.p((px_, BY + 0.03, fire_z - 0.04))
    k = cam.s((px_, BY, fire_z))
    b3_cloud(cv, [(fx + rn.uniform(-0.1, 0.1) * k, fy - (0.10 + 0.16 * j) * k, (0.09 + 0.045 * j) * k, 0.5) for j in range(5)], 21, '#ffe2b0', '#a87a5a', (0.0, 0.8), 0.7, 0.75, 1.8, 0.02)
    cv.add('#ffb050', np.exp(-((XN - fx) ** 2 + (YN - fy) ** 2) / (0.42 * k) ** 2) * 0.60)
    for i in range(95):
        a, L = rn.uniform(-3.05, -0.10), rn.uniform(0.10, 0.62) * k * rn.random() ** 0.5
        q0 = (fx + 0.45 * L * math.cos(a), fy + 0.45 * L * math.sin(a))
        q1 = (fx + L * math.cos(a), fy + L * math.sin(a) + 0.18 * L)
        b3_ln(cv, [q0, q1], [0.0010, 0.0024], ('#fff2b0', '#ffc850', '#ff9430')[i % 3], 0.95)
    glowdot(cv, fx, fy, 0.045 * k, '#fff0b0', 1.0)
    cv.over('#fffdf0', ell(fx, fy, 0.045 * k, 0.032 * k))

    # ------------------------------------------------------------------------------- the timber wall, the master and the boy in its shelter
    def baulk(n, amb, k):
        def fn(X, Y, Z, D_):
            u = Z if n[0] else X
            r_ = np.floor(Y / 0.30)
            v = Y / 0.30 - r_
            a = C('#94663e') * (0.78 + 0.30 * b3_hash(r_, 3, 5) + 0.13 * b3_tx(u * 0.10 + 0.37 * r_, v * 0.35, 1.3, 199))[..., None]
            a = a * (1 - 0.70 * b3_sm(0.10, 0.02, np.minimum(v, 1 - v)))[..., None]
            if n[0]:                                                                            # iron straps with bolts, splinters
                s_ = np.abs(((Z - WZ0 - 0.35) % 1.45) - 0.08)
                a = np.where((s_ < 0.07)[..., None], C('#3c3a42') * (0.8 + 0.5 * (np.hypot(s_, (v - 0.5) * 0.30) < 0.03))[..., None], a)
            else:
                a = a * (1 - 0.25 * (np.sin(np.hypot((v - 0.45) * 7, (X - 1.18) * 24)) > 0.4))[..., None]
            return lit(a.astype(np.float32), X, Y, Z, n, amb, False, k)
        return fn
    cam.paint(cv, [(WX0, 0, WZ0), (WX0, 0, WZ1), (WX0, WH, WZ1), (WX0, WH, WZ0)], baulk((-1, 0, 0), 0.45, 1.35))
    cam.paint(cv, [(WX0, 0, WZ0), (WX1, 0, WZ0), (WX1, WH, WZ0), (WX0, WH, WZ0)], baulk((0, 0, -1), 0.95, 0.75))
    x, y = cam.p((1.98, 0, 4.72))
    b3_master(cv, x, y, 1.80 * cam.s((1.98, 0, 4.72)))
    x, y = cam.p((1.58, 0, 4.22))
    b3_boy(cv, x, y, 0.98 * cam.s((1.58, 0, 4.22)))

    b3_cat(cv, 0.505, 0.785, 0.104)

    # ------------------------------------------------------------------------------- before us: the block with the barrel that gets its mark, the smith
    b3_smith(cv, 1.040, 0.345, 0.093, 0.872, 0.802)
    top_ = [(0.560, 0.905), (1.32, 0.850), (1.32, 1.02), (0.600, 1.02)]
    cv.over('#0a0708', blur(poly([(0.52, 0.94), (0.60, 0.90), (0.62, 1.02), (0.50, 1.02)]), 0.015) * 0.7)
    tab = poly(top_)
    S(cv, tab, vgrad('#a06c40', '#5a3820', 0.86, 1.0), bv=0.010, gl=0.2, sh=0.4, ol=0.6)
    g = b3_tx((XN + 0.0) * 0.35, (YN + 0.072 * XN) * 3.4, 1.3, 200)
    cv.over(b3_ramp(0.45 + 0.16 * g + 0.35 * b3_sm(0.95, 0.60, XN), (0, '#3a2214'), (0.5, '#8a5a34'), (1, '#e8a868')), tab * 0.72)
    cv.over('#ffc888', poly([(0.560, 0.905), (1.32, 0.850), (1.32, 0.856), (0.562, 0.912)]) * 0.65)
    by = lambda x: 0.858 - 0.072 * (x - 0.50)
    for x in (0.680, 1.150):                                                                    # two blocks with a notch
        S(cv, poly([(x - 0.045, by(x) - 0.004), (x + 0.045, by(x) - 0.010), (x + 0.056, by(x) + 0.075), (x - 0.056, by(x) + 0.082)]), '#7a4e2e', bv=0.010, gl=0.2, sh=0.45, ol=0.6)
    t0, t1 = 0.480, 1.330
    L_ = math.hypot(t1 - t0, by(t1) - by(t0))
    cv.over('#0c0808', blur(KP.tube([(t0 + 0.02, by(t0) + 0.045), (t1, by(t1) + 0.045)], [0.050, 0.060], 0.0), 0.012) * 0.55)
    d = (YN - by(XN)) / (0.0300 + 0.0055 * b3_sm(0.95, 0.99, XN))
    on = np.clip((1 - np.abs(d)) * 0.031 * U + 0.5, 0, 1) * b3_sm(t0, t0 + 0.002, XN)
    n1 = b3_tx(XN * 0.22, d * 0.035, 1.3, 201)
    wx = np.exp(-((XN - 0.44) / 0.42) ** 2)
    v = 0.26 + 0.05 * n1 + 0.62 * np.exp(-((d + 0.50) / 0.15) ** 2) + 0.10 * np.exp(-((d + 0.12) / 0.25) ** 2) + 0.24 * np.exp(-((d - 0.72) / 0.16) ** 2) - 0.12 * np.exp(-((d - 0.25) / 0.2) ** 2) - 0.2 * np.abs(d) ** 6
    st_ = b3_ramp(v, (0, '#0c0e14'), (0.25, '#3a404c'), (0.5, '#7c8696'), (0.75, '#c8d4e4'), (1, '#ffffff'))
    fr_ = b3_ramp(v, (0, '#140a08'), (0.25, '#5a3422'), (0.5, '#c07a3c'), (0.75, '#ffc878'), (1, '#fffbe4'))
    cv.over(b3_lerp(st_, fr_, np.clip(0.25 + 0.75 * wx, 0, 1)), on)
    for x in (0.505, 0.958, 0.972):
        cv.over('#ffe2b0', on * np.exp(-((XN - x) / 0.0018) ** 2) * 0.6)
        cv.over('#0c0a10', on * np.exp(-((XN - x - 0.005) / 0.002) ** 2) * 0.6)
    cv.over('#e8a860', ell(t0 + 0.001, by(t0), 0.0135, 0.0312))                                 # its muzzle
    cv.over('#ffe8bc', np.clip(ell(t0 + 0.001, by(t0), 0.0135, 0.0312) - ell(t0 + 0.0025, by(t0) + 0.002, 0.0120, 0.0285), 0, 1) * 0.9)
    cv.over('#0c0808', ell(t0 + 0.001, by(t0) + 0.001, 0.0075, 0.0180))
    cv.over('#a8602c', np.clip(ell(t0 + 0.001, by(t0) + 0.001, 0.0075, 0.0180) - ell(t0 - 0.0010, by(t0) - 0.001, 0.0070, 0.0172), 0, 1) * 0.9)
    # crowns that are struck already, the last one still bright; the punch stands where the next one goes
    for x, s, a in ((0.768, 0.054, 1.0), (0.620, 0.048, 0.85)):
        y = by(x) + 0.002
        q = lambda u, w: (x + u * s, y - w * s - 0.072 * u * s)
        cr = poly([q(-0.50, -0.40), q(-0.58, 0.34), q(-0.26, 0.02), q(0.0, 0.52), q(0.26, 0.02), q(0.58, 0.34), q(0.50, -0.40)])
        cv.over('#120c10', shift(cr, 0.0016, 0.0020) * 0.75)
        cv.over(b3_ramp((YN - y) / s + 0.5, (0, '#fff6c8'), (0.6, '#ffc84a'), (1, '#c8801e')), cr * a)
        cv.over('#6a3410', poly([q(-0.47, -0.12), q(0.47, -0.12), q(0.46, -0.24), q(-0.46, -0.24)]) * a)
        cv.over('#fff8d0', union(ell(*q(-0.58, 0.40), 0.10 * s), ell(*q(0.0, 0.60), 0.11 * s), ell(*q(0.58, 0.40), 0.10 * s)) * a)
    cv.add('#ffc860', np.exp(-((XN - 0.768) ** 2 + (YN - by(0.768)) ** 2) / 0.040 ** 2) * 0.22)
    for i, x in enumerate((1.055, 1.085, 1.115)):                                               # more punches on the block, curls of steel
        y = 0.945 - 0.05 * (x - 1.0)
        S(cv, KP.tube([(x, y), (x + 0.030, y + 0.045)], [0.015, 0.011]), '#8a929e', bv=0.004, gl=0.9, sh=0.35, ol=0.6)
    for i in range(16):
        x, y = rn.uniform(0.70, 1.0), rn.uniform(0.925, 0.985)
        a = rn.uniform(0, 6.28)
        b3_ln(cv, [(x, y), (x + 0.006 * math.cos(a), y + 0.004 * math.sin(a)), (x + 0.010 * math.cos(a + 0.9), y + 0.007 * math.sin(a + 0.9))], [0.0010, 0.0026, 0.0010], '#e8c898' if i % 2 else '#a8b4c4')
    # sparks and soot in the air
    for i in range(70):
        x, y = rn.normal(0.12, 0.20), rn.normal(0.36, 0.17)
        glowdot(cv, x, y, rn.uniform(0.0012, 0.0030), ('#ffd060', '#ff9a30')[i % 2], 0.8)


def b3_proof_button(cv):
    """the button: a barrel with the golden crown fires before the brick wall"""
    ax, ay, bx, by = -0.12, 0.965, 0.755, 0.330
    L_ = math.hypot(bx - ax, by - ay)
    ux, uy = (bx - ax) / L_, (by - ay) / L_
    at = lambda t, d=0.0: (ax + ux * t * L_ - uy * d, ay + uy * t * L_ + ux * d)
    tn, jt = b3_blocks(XN + 0.02, YN + 0.03, 0.235, 0.098, 4, 0.020, 0.0)
    c = b3_ramp(tn + 0.10 * b3_tx(XN * 0.5, YN * 0.5, 1.4, 191), (0, '#7a3222'), (0.5, '#a24a32'), (1, '#c46a48'))
    c = b3_lerp(c, C('#d0b498'), 0.42 * jt)
    e = np.exp(-((XN - bx - 0.12) ** 2 + (YN - by + 0.10) ** 2) / 0.36 ** 2)
    cv.over(np.clip(c * (0.34 + 1.05 * e)[..., None] * b3_lerp(C('#a8b4d8'), C('#ffe0b0'), np.clip(1.5 * e, 0, 1)), 0, 1), np.ones_like(XN))
    R_ = lambda t: np.interp(t, [0, 0.66, 0.665, 0.710, 0.715, 0.930, 0.935, 1.0], [0.132, 0.116, 0.130, 0.128, 0.098, 0.082, 0.098, 0.096])
    t = ((XN - ax) * ux + (YN - ay) * uy) / L_
    d = ((YN - ay) * ux - (XN - ax) * uy) / R_(np.clip(t, 0, 1))
    on = np.clip((1 - np.abs(d)) * 0.13 * U + 0.5, 0, 1) * np.clip((1 - t) * L_ * U + 0.5, 0, 1)
    cv.over('#0c0608', blur(shift(on, 0.022, 0.060), 0.030) * 0.72)
    b3_cloud(cv, [(bx + 0.02, by - 0.21, 0.085, 0.6), (bx - 0.10, by - 0.17, 0.06, 0.45), (bx + 0.21, by + 0.08, 0.075, 0.5), (bx + 0.13, by + 0.17, 0.060, 0.4)], 3, '#ffd8a0', '#8a5a58', (0.2, 0.5), 0.8, 0.80, 0.8, 0.03)
    n1 = b3_tx(t * 0.30, d * 0.05, 1.3, 201)
    w = b3_sm(0.35, 1.0, t)
    v = 0.30 + 0.05 * n1 + 0.60 * np.exp(-((d + 0.50) / 0.17) ** 2) + 0.12 * np.exp(-((d + 0.10) / 0.28) ** 2) + 0.24 * np.exp(-((d - 0.72) / 0.17) ** 2) - 0.12 * np.exp(-((d - 0.28) / 0.2) ** 2) - 0.22 * np.abs(d) ** 6
    st_ = b3_ramp(v, (0, '#10131c'), (0.25, '#46505f'), (0.5, '#8a96a8'), (0.75, '#d4e0ee'), (1, '#ffffff'))
    fr_ = b3_ramp(v, (0, '#1c0c08'), (0.25, '#6a3c26'), (0.5, '#d08844'), (0.75, '#ffd284'), (1, '#fffbe4'))
    cv.over(b3_lerp(st_, fr_, 0.85 * w), on)
    for q in (0.662, 0.715, 0.932):                                                              # the edges of its rings
        cv.over('#0c0a10', on * np.exp(-((t - q) / 0.0065) ** 2) * 0.70)
        cv.over('#fff0d0', on * np.exp(-((t - q - 0.014) / 0.006) ** 2) * 0.45)
    b3_muzzle(cv, bx, by, 0.36, 0.36, math.degrees(math.atan2(-uy, ux)), 1)
    s, (cx, cy) = 0.186, at(0.490, -0.006)                                                       # the crown on it
    q = lambda a, b: (cx + (a * ux + b * uy) * s, cy + (a * uy - b * ux) * s)
    cr = poly([q(-0.50, -0.44), q(-0.62, 0.34), q(-0.27, 0.04), q(0.0, 0.56), q(0.27, 0.04), q(0.62, 0.34), q(0.50, -0.44)])
    dots = union(ell(*q(-0.62, 0.42), 0.095 * s), ell(*q(0.0, 0.66), 0.105 * s), ell(*q(0.62, 0.42), 0.095 * s))
    m = union(cr, dots)
    cv.over('#140a08', blur(np.clip(shift(m, 0.007, 0.010) + shift(m, -0.004, 0.004) + shift(m, 0.004, -0.004), 0, 1), 0.004) * 0.85)
    S(cv, m, vgrad('#ffe878', '#e89a1c', cy - 0.10, cy + 0.10), bv=0.012, gl=0.8, sh=0.0, ol=0.6)
    cv.over('#7a3410', poly([q(-0.47, -0.10), q(0.47, -0.10), q(0.46, -0.24), q(-0.46, -0.24)]) * 0.85)
    for a in (-0.28, 0.0, 0.28):
        cv.over('#ff5a3c' if a else '#58c8ff', ell(*q(a, -0.17), 0.050 * s))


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


def visage3(cl, x, y, r, skin='#d8a888', z0=0.0, eyes='open', iris='#5a4630', brow=None, lips=None, long_=1.0, ears=True, lobes=1.0, mt=None, smile=0.03, tone=0.55):
    """A human face that looks at us, modelled: (x, y) = between the eyes, r = half its width.  eyes 'open' or 'closed' (lowered lids)."""
    dark = darken(skin, tone)

    def E(a, b, c, rx, ry, rz, ang=0.0, k=0.0, col=None, m=None):
        cl.ell(x + a * r, y + b * long_ * r, z0 + c * r, rx * r, ry * long_ * r, rz * r, ang, k * r, col, mt if m is None else m)

    def J(pts, k=0.0, col=None, n=5, m=None):
        cl.limb([(x + a * r, y + b * long_ * r, z0 + c * r, q * r) for (a, b, c, q) in pts], k * r, col, n, mt=mt if m is None else m)

    def on(a, b):
        return (cl.at(x + a * r, y + b * long_ * r, z0) - z0) / r

    def push(a, b, rx, ry, dz, ang=0.0):
        cl.push(x + a * r, y + b * long_ * r, rx * r, ry * r, dz * r, ang)

    def tint(a, b, rx, ry, col, al, ang=0.0, soft=0.35):
        cl.tint(x + a * r, y + b * long_ * r, rx * r, ry * r, col, al, ang, soft)
    if ears:
        for d in (-1, 1):
            E(d * 0.985, 0.16, -0.12, 0.13, 0.30, 0.16, d * -8, 0, skin)
            if lobes > 1:
                J([(d * 0.99, 0.34, -0.10, 0.10), (d * 0.985, 0.34 + 0.30 * lobes, -0.10, 0.085)], 0.05, skin)
            push(d * 1.00, 0.12, 0.055, 0.17, -0.10)
    E(0, -0.42, -0.12, 0.99, 1.14, 0.98, col=skin)
    E(0, 0.26, 0.00, 0.90, 1.02, 0.88, k=0.25, col=skin)
    push(0, -0.62, 0.52, 0.30, 0.05)
    push(0, 1.05, 0.26, 0.20, 0.13)
    push(0, 0.80, 0.42, 0.26, 0.06)
    for d in (-1, 1):
        push(d * 0.54, 0.34, 0.27, 0.23, 0.085)
        push(d * 0.41, 0.03, 0.27, 0.15, -0.17)
        push(d * 0.66, 0.80, 0.20, 0.28, -0.07)
        push(d * 0.36, 0.62, 0.05, 0.17, -0.030, d * -28)                                             # fold from the nose to the corner of the mouth
        push(d * 0.80, -0.32, 0.14, 0.30, -0.06)
    z = on(0, -0.10)
    J([(0, -0.42, z - 0.19, 0.10), (0, -0.14, z - 0.075, 0.095), (0, 0.14, z + 0.010, 0.108), (0, 0.40, z + 0.090, 0.140)], 0.15, skin)              # nose
    E(0, 0.450, z + 0.095, 0.150, 0.115, 0.145, k=0.09, col=skin)
    for d in (-1, 1):
        E(d * 0.155, 0.485, z - 0.010, 0.105, 0.085, 0.120, k=0.085, col=skin)
        tint(d * 0.090, 0.562, 0.058, 0.030, dark, 0.80)
    for d in (-1, 1):
        z = on(d * 0.41, 0.04)
        if eyes == 'open':
            E(d * 0.41, 0.045, z - 0.045, 0.215, 0.135, 0.150, col='#f0e8dc', m=0.0)
            tint(d * 0.405, 0.040, 0.098, 0.100, iris, 1.0, soft=0.2)
            tint(d * 0.405, 0.040, 0.050, 0.052, '#120c0a', 1.0, soft=0.3)
            tint(d * 0.405 - 0.035, 0.000, 0.022, 0.022, '#ffffff', 1.0)
            tint(d * 0.410, -0.075, 0.220, 0.060, dark, 0.55, soft=0.8)
            J([(d * 0.64, 0.085, z + 0.02, 0.028), (d * 0.42, -0.085, z + 0.105, 0.040), (d * 0.185, 0.075, z + 0.045, 0.028)], 0.012, skin)
            J([(d * 0.63, 0.100, z + 0.02, 0.020), (d * 0.41, 0.185, z + 0.065, 0.028), (d * 0.200, 0.095, z + 0.045, 0.020)], 0.020, skin)
        else:                                                                                        # lowered lids, a fine line below
            E(d * 0.41, 0.030, z - 0.110, 0.300, 0.165, 0.215, d * 4, k=0.045, col=skin)
            for i in range(9):
                a = -1 + i / 4.0
                tint(d * 0.41 + 0.26 * a, 0.095 + 0.055 * (1 - a * a), 0.050, 0.026, dark, 0.90, soft=0.6)
                push(d * 0.41 + 0.26 * a, 0.095 + 0.055 * (1 - a * a), 0.045, 0.018, -0.026)
        zb = on(d * 0.42, -0.26)
        if eyes == 'open':
            for i in range(9):
                t = i / 8.0
                push(d * (0.12 + 0.66 * t), -0.165 - 0.115 * math.sin(math.pi * min(1.0, 0.18 + 0.72 * t)), 0.13, 0.060, 0.024, d * (-22 + 44 * t))
        else:                                                                                        # the high arched brows of a statue
            J([(d * 0.86, -0.07, on(d * 0.82, -0.08) - 0.030, 0.026), (d * 0.52, -0.330, zb - 0.014, 0.036), (d * 0.22, -0.225, zb + 0.004, 0.036), (d * 0.10, -0.020, on(d * 0.10, -0.02) - 0.020, 0.030)], 0.040, skin)
        if brow is not None:
            for i in range(9):
                t = i / 8.0
                tint(d * (0.14 + 0.60 * t), -0.185 - 0.115 * math.sin(math.pi * min(1.0, 0.25 + 0.72 * t)), 0.070, 0.038 * (1 - 0.45 * t), brow, 0.75, soft=0.7)
    lp = lips or mix(skin, '#a04a40', 0.45)
    z = on(0, 0.80)
    J([(-0.33, 0.795 - smile, z - 0.075, 0.026), (-0.12, 0.750, z + 0.020, 0.046), (0, 0.772, z + 0.030, 0.042), (0.12, 0.750, z + 0.020, 0.046), (0.33, 0.795 - smile, z - 0.075, 0.026)], 0.030, lp)
    J([(-0.26, 0.850 - 0.5 * smile, z - 0.050, 0.034), (0, 0.900, z + 0.030, 0.064), (0.26, 0.850 - 0.5 * smile, z - 0.050, 0.034)], 0.030, lp)
    for i in range(11):
        a = -1 + i / 5.0
        tint(0.33 * a, 0.820 - smile * a * a, 0.045, 0.017, dark, 0.85, soft=0.7)
        push(0.33 * a, 0.820 - smile * a * a, 0.045, 0.014, -0.020)
    push(0, 0.655, 0.045, 0.075, -0.030)
    push(0, 0.985, 0.20, 0.045, -0.035)
    return r


def curls3(cl, x, y, r, col, z0=0.0, mt=None, n=7, size=0.150):
    """the tight snail curls and the top-knot of a Buddha, for a face made with visage3"""
    P = lambda a, b: (x + a * r, y + b * r)
    cl.ell(x, y - 0.62 * r, z0 - 0.10 * r, 1.06 * r, 1.10 * r, 1.02 * r, k=0.0, col=darken(col, 0.35), mt=mt)
    cl.ell(x, y - 1.66 * r, z0 - 0.05 * r, 0.50 * r, 0.42 * r, 0.50 * r, k=0.10 * r, col=darken(col, 0.35), mt=mt)
    put = []                                                                                          # all places first, then the curls: they sit side by side, not on each other
    for j in range(n):
        b = -0.76 - size * j
        w = 1.03 * math.sqrt(max(0.0, 1 - ((b + 0.62) / 1.10) ** 2))
        k = max(3, int(round(math.pi * w / (size * 1.80))))
        for i in range(k + 1):
            a = math.sin(math.radians(-90 + 180 * (i + 0.5 * (j % 2)) / k)) * w
            if abs(a) < w * 1.001:
                f = math.sqrt(max(0.05, 1 - (a / max(w, 1e-3)) ** 2))
                px, py = P(a, b + 0.10 * (1 - f))
                put.append((px, py, cl.at(px, py, z0) - 0.035 * r, size * r * (0.45 + 0.55 * f), size * r * 0.95, size * 0.95 * r))
    for d in (-1, 1):                                                                                 # in front of the ears
        for j in range(4):
            px, py = P(d * (0.955 - 0.012 * j), -0.62 + 0.15 * j)
            put.append((px, py, cl.at(px, py, z0) - 0.03 * r, size * 0.55 * r, size * 0.90 * r, size * 0.9 * r))
    for (b, w, k) in ((-1.52, 0.46, 5), (-1.68, 0.48, 5), (-1.84, 0.40, 4), (-1.98, 0.22, 2)) if size < 0.17 else ((-1.55, 0.44, 4), (-1.75, 0.40, 3), (-1.93, 0.22, 2)):
        for i in range(k):
            a = -w + 2 * w * (i + 0.5) / k
            px, py = P(a, b)
            put.append((px, py, cl.at(px, py, z0) - 0.03 * r, size * 0.90 * r, size * 0.90 * r, size * 0.86 * r))
    for (px, py, z, rx, ry, rz) in put:
        cl.ell(px, py, z, rx, ry, rz, k=0.004 * r, col=col, mt=mt)


def strand3(cl, pts, w, col, k=0.0, wave=0.0, turns=2.0, ph=0.0, n=4, flat=1.0, mt=None):
    """a lock of hair along points (x, y, z): thick in the middle, waving"""
    F = Clay.way(pts, 8)
    m = len(F)
    out = []
    for i, q in enumerate(F):
        t = i / (m - 1.0)
        a, b = F[max(0, i - 1)], F[min(m - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        e = math.hypot(dx, dy) or 1.0
        s_ = wave * math.sin(turns * 2 * math.pi * t + ph) * t ** 0.6
        out.append((q[0] - dy / e * s_, q[1] + dx / e * s_, q[2], w * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * t)) ** 0.7)))
    cl.limb(out[::max(1, 8 // n)] + ([out[-1]] if (m - 1) % max(1, 8 // n) else []), k, col, 2, flat, mt)


def fingers3(cl, x, y, z, s, ang, side=1, skin='#d8a888', mt=None, curl=0.0, spread=0.10, k=0.12):
    """An open hand, palm towards us: (x, y) = middle of the palm, s = length of the hand, ang = direction of the fingers (0 = up, clockwise),
    side = where the thumb is (1 = right)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda a, b, c, q: (x + (a * ca + b * sa) * s, y + (a * sa - b * ca) * s, z + c * s, q * s)
    J = lambda pts, kk, n=4: cl.limb([P(*p) for p in pts], kk * s, skin, n, mt=mt)
    cl.ell(*P(0, -0.02, 0, 0)[:3], 0.215 * s, 0.245 * s, 0.120 * s, ang, 0, skin, mt)
    q = P(0, 0.10, 0, 0)
    cl.push(q[0], q[1], 0.20 * s, 0.07 * s, 0.022 * s, ang)
    for i, (a, l_) in enumerate(((-0.150, 0.37), (-0.050, 0.42), (0.052, 0.40), (0.150, 0.31))):
        a, e = a * side * -1, (a * side * -1) * (1 + 2.2 * spread)
        J([(a, 0.13, 0.03, 0.060), (a + 0.3 * (e - a), 0.13 + l_ * 0.55, 0.05 + 0.05 * curl, 0.053), (e, 0.13 + l_ * (1 - 0.25 * curl), 0.03 + 0.22 * curl, 0.040)], 0.035)
        for t in (0.46, 0.76):
            q = P(a + t * (e - a), 0.13 + l_ * t, 0, 0)
            cl.push(q[0], q[1], 0.050 * s, 0.010 * s, -0.012 * s, ang)
    J([(side * 0.12, -0.12, 0.06, 0.085), (side * 0.235, 0.02, 0.10, 0.066), (side * 0.275, 0.18, 0.10, 0.046)], 0.06)
    q = P(side * -0.05, -0.05, 0, 0)
    cl.push(q[0], q[1], 0.09 * s, 0.11 * s, -0.035 * s, ang)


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
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'renaissance'
COATS = ('#2a3a6a', '#6a2a2a', '#3a5a3a', '#5a4a3a', '#8a6a3a', '#2a2a2e', '#7a7a80')


# ===================================================================================== helpers
def rarch(cx, spring, w, bottom):
    return union(rect(cx - w / 2, spring, cx + w / 2, bottom), ell(cx, spring, w / 2, w / 2) * band(-9, spring + 0.002))


def crowd_backs(cv, x0, x1, y, s, rng, coats=COATS, hats=('tricorn', 'bonnet', 'hair', 'tricorn', 'wig'), skip=None, step=None):
    """A row of listeners seen from behind, cheaply (one shape call per colour): tricorns, bonnets, wigs, hair."""
    step = step or s * 0.95
    xs = [x + (rng.random() - 0.5) * s * 0.2 for x in np.arange(x0, x1, step)]
    if skip:
        xs = [x for x in xs if not skip(x)]
    if not xs:
        return
    groups = {}
    for x in xs:
        groups.setdefault(int(rng.integers(len(coats))), []).append(x)
    for ci, gx in groups.items():
        m = union(*[union(ell(x, y + s * 0.62, s * 0.50, s * 0.34), rect(x - s * 0.5, y + s * 0.62, x + s * 0.5, y + s * 1.2)) for x in gx])
        S(cv, m, vgrad(lighten(coats[ci], 0.1), darken(coats[ci], 0.22), y + s * 0.3, y + s * 1.2), bv=s * 0.1, gl=0.2, sh=0.15, ol=0.5)
    S(cv, union(*[ell(x, y, s * 0.22, s * 0.26) for x in xs]), SKINS[1], bv=s * 0.08, gl=0.2, sh=0.1, ol=0.5)
    kinds_ = {}
    for x in xs:
        kinds_.setdefault(hats[int(rng.integers(len(hats)))], []).append(x)
    for k, gx in kinds_.items():
        if k == 'tricorn':
            m = union(*[poly([(x - s * 0.36, y - s * 0.08), (x - s * 0.20, y - s * 0.30), (x, y - s * 0.24), (x + s * 0.20, y - s * 0.30), (x + s * 0.36, y - s * 0.08), (x, y - s * 0.14)]) for x in gx])
            S(cv, m, '#1e1c1c', bv=s * 0.05, gl=0.3, sh=0, ol=0.45)
        elif k == 'bonnet':
            S(cv, union(*[ell(x, y - s * 0.06, s * 0.27, s * 0.27) * band(-9, y + s * 0.10) for x in gx]), '#f2eee4', bv=s * 0.08, gl=0.3, sh=0, ol=0.45)
        elif k == 'wig':
            S(cv, union(*[union(ell(x, y - s * 0.04, s * 0.25, s * 0.25), ell(x, y + s * 0.18, s * 0.12, s * 0.10)) for x in gx]), '#e8e4dc', bv=s * 0.08, gl=0.3, sh=0, ol=0.45)
        else:
            S(cv, union(*[ell(x, y - s * 0.04, s * 0.22, s * 0.24) * band(-9, y + s * 0.12) for x in gx]), '#3a2a1e', bv=s * 0.08, gl=0.3, sh=0, ol=0.45)


def crowd_backs(cv, x0, x1, y, s, rng, coats=COATS, hats=('tricorn', 'bonnet', 'hair', 'tricorn', 'wig'), skip=None, step=None):  # noqa: F811  (December 2026: the older one above stays as reference)
    step = step or s * 0.95
    xs = [x + (rng.random() - 0.5) * s * 0.2 for x in np.arange(x0, x1, step)]
    if skip:
        xs = [x for x in xs if not skip(x)]
    if not xs:
        return
    cs = [coats[int(rng.integers(len(coats)))] for x in xs]
    ks = [hats[int(rng.integers(len(hats)))] for x in xs]
    r2 = KP._rng(cv, 985)
    for x, c, k in zip(xs, cs, ks):
        y_, hr = y + (r2.random() - 0.5) * 0.10 * s, s * 0.225
        top = None
        if k == 'tricorn':
            top = KP.curve_m([(x + a * hr, y_ + b * hr) for a, b in ((-1.66, -0.42), (-1.0, -0.98), (-0.55, -1.34), (0.0, -1.42), (0.55, -1.34), (1.0, -0.98), (1.66, -0.42), (0.8, -0.44), (0.0, -0.62), (-0.8, -0.44))], 4)
        KP.bust(cv, x, y_ + s * 0.40, s * 1.15, s * 0.48, x, y_, hr, c, (SKINS[1], SKINS[1], SKINS[0], SKINS[1])[int(r2.integers(4))],
                ('#3a2a1e', '#5a3a20', '#2a1e16', '#8a7a68')[int(r2.integers(4))], k, {'tricorn': '#1e1c1c', 'bonnet': '#f2eee4', 'wig': '#e8e4dc'}.get(k), None, top, sh=0.15, ol=0.5)


def gun_barrel(cv, x0, y0, x1, y1, w0, w1, col='#2a2c30', ring='#4a4e56', cascabel=True):
    """A cast cannon barrel lying on its side from breech (x0, y0) to muzzle (x1, y1), w = diameters."""
    S(cv, taper([(x0, y0), (x1, y1)], w0, w1), col, bv=w1 * 0.3, gl=0.6, sh=0.4)
    for t in (0.18, 0.55, 0.97):
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        w = w0 + (w1 - w0) * t
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        S(cv, taper([(x - ux * w * 0.12, y - uy * w * 0.12), (x + ux * w * 0.12, y + uy * w * 0.12)], w * 1.18, w * 1.18), ring, bv=w * 0.15, gl=0.6, sh=0.1)
    if cascabel:
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        S(cv, ell(x0 - ux * w0 * 0.55, y0 - uy * w0 * 0.55, w0 * 0.22, w0 * 0.22), ring, bv=w0 * 0.08, gl=0.5, sh=0.2)
    D(cv, ell(x1, y1, w1 * 0.22, w1 * 0.40), '#0a0a0c', depth=-1)


def shelves(cv, x0, x1, y0, y1, rows, rng, wood='#5a3418', cols=('#8a5a30', '#7a4a24', '#9a6a3a', '#6a3a1e', '#a8783e')):
    S(cv, rect(x0, y0, x1, y1), wood, bv=0.006, gl=0.2, sh=0.35)
    h = (y1 - y0) / rows
    for j in range(rows):
        top, bot = y0 + h * j + h * 0.08, y0 + h * (j + 1) - h * 0.06
        D(cv, rect(x0 + 0.01, top, x1 - 0.01, bot), '#1e1008', depth=-1)
        x = x0 + 0.014
        while x < x1 - 0.02:
            bw = h * (0.16 + 0.10 * rng.random())
            bt = top + h * 0.08 * rng.random()
            c = cols[int(rng.integers(len(cols)))]
            S(cv, rect(x, bt, min(x + bw, x1 - 0.012), bot), hgrad(lighten(c, 0.15), darken(c, 0.2), x, x + bw), bv=0.003, gl=0.3, sh=0.1, ol=0.45)
            cv.over('#e8c050', union(rect(x + bw * 0.15, bt + (bot - bt) * 0.18, x + bw * 0.85, bt + (bot - bt) * 0.22), rect(x + bw * 0.15, bt + (bot - bt) * 0.70, x + bw * 0.85, bt + (bot - bt) * 0.74)) * 0.85)
            cv.over('#3a1a0e', rect(x + bw * 0.2, bt + (bot - bt) * 0.32, x + bw * 0.8, bt + (bot - bt) * 0.42) * 0.7)
            x += bw + 0.002


def willow(cv, x, base, h, col='#7aa04a'):
    thin(cv, line([(x, base), (x - h * 0.03, base - h * 0.55)], max(0.008, h * 0.07)), '#5a4a32', sh=0.3)
    crown = union(ell(x, base - h * 0.70, h * 0.36, h * 0.26), ell(x - h * 0.22, base - h * 0.46, h * 0.18, h * 0.30), ell(x + h * 0.22, base - h * 0.46, h * 0.18, h * 0.30))
    S(cv, crown, vgrad(lighten(col, 0.2), darken(col, 0.2), base - h * 0.95, base - h * 0.15), bv=0.012, gl=0.2, sh=0.3)
    cv.over(darken(col, 0.3), lines([((x + h * k * 0.08, base - h * 0.75), (x + h * k * 0.1, base - h * 0.22)) for k in range(-4, 5)], mw(0.006, 0.002)) * crown * 0.5)


def bank(cv, x0, x1, base, h, col='#7aa050'):
    """A grassy blast bank (traverse): a long rounded mound."""
    m = union(ell((x0 + x1) / 2, base, (x1 - x0) / 2, h) * band(-9, base), rect(x0, base, x1, base + 0.004))
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.2), base - h, base), bv=h * 0.4, gl=0.2, sh=0.35)
    return m


def grasshopper(cv, cx, cy, s, col='#e8b840', d=1):
    """The gilded grasshopper weathervane: a long body, a big folded hind leg, antennae swept back."""
    Q = lambda a, b: (cx + d * a * s, cy + b * s)
    body = union(ell(*Q(0.0, 0.0), s * 0.42, s * 0.11), ell(*Q(0.40, -0.04), s * 0.12, s * 0.10))
    S(cv, body, hgrad(lighten(col, 0.3), darken(col, 0.3), cx - s * 0.5, cx + s * 0.5), bv=s * 0.05, gl=0.8, sh=0.3, ol=0.55)
    leg = union(taper([Q(0.05, -0.02), Q(-0.20, -0.30), Q(-0.42, 0.02)], s * 0.10, s * 0.05), taper([Q(-0.42, 0.02), Q(-0.30, 0.16)], s * 0.04, s * 0.03))
    S(cv, leg, col, bv=s * 0.03, gl=0.8, sh=0.2, ol=0.55)
    thin(cv, union(line([Q(0.20, 0.08), Q(0.26, 0.22)], s * 0.035), line([Q(0.32, 0.08), Q(0.38, 0.22)], s * 0.035)), col, sh=0.1, ol=0.5, ow=mw(0.006, 0.003))
    thin(cv, union(line([Q(0.46, -0.10), Q(0.20, -0.42), Q(-0.10, -0.50)], s * 0.022), line([Q(0.48, -0.08), Q(0.30, -0.36)], s * 0.022)), col, sh=0.1, ol=0.5, ow=mw(0.005, 0.0025))
    D(cv, ell(*Q(0.44, -0.06), s * 0.03), '#3a2a10')


def crown_mark(cv, cx, cy, s, col='#e8c050'):
    """A small crown (the mark above a proof stamp): band, five points with pearls."""
    S(cv, union(rect(cx - s * 0.5, cy, cx + s * 0.5, cy + s * 0.25), poly([(cx - s * 0.5, cy + 0.001), (cx - s * 0.42, cy - s * 0.38), (cx - s * 0.22, cy - s * 0.08), (cx, cy - s * 0.48),
                                                                           (cx + s * 0.22, cy - s * 0.08), (cx + s * 0.42, cy - s * 0.38), (cx + s * 0.5, cy + 0.001)])),
      hgrad(lighten(col, 0.25), darken(col, 0.3), cx - s * 0.5, cx + s * 0.5), bv=s * 0.08, gl=0.8, sh=0.3)
    cv.over(lighten(col, 0.5), ells([(cx + k * s * 0.42, cy - s * 0.40, s * 0.06, s * 0.06) for k in (-1, 1)] + [(cx, cy - s * 0.52, s * 0.07, s * 0.07)]))
    D(cv, rect(cx - s * 0.42, cy + s * 0.08, cx + s * 0.42, cy + s * 0.15), '#a8281e')


# ===================================================================================== buildings
@building(ERA, 'workshop', horizon=0.70)
def hz_bottega(cv):
    S(cv, rect(0.02, 0.04, 0.40, 0.56), vgrad('#b8302a', '#7a1a16', 0.04, 0.56), bv=0.01, gl=0.2, sh=0.3)       # Florentine red cloth
    cv.over('#5a1210', lines([((x, 0.05), (x + 0.01, 0.55)) for x in np.arange(0.06, 0.40, 0.06)], mw(0.008, 0.003)) * 0.5)
    ex = 0.74                                                                                                     # the easel and a panel painting
    thin(cv, union(line([(ex - 0.14, 0.96), (ex - 0.02, 0.06)], mw(0.022, 0.009)), line([(ex + 0.16, 0.96), (ex + 0.03, 0.06)], mw(0.022, 0.009)),
                   line([(ex + 0.01, 0.10), (ex + 0.06, 0.96)], mw(0.018, 0.007))), '#7a5230', sh=0.35)
    S(cv, rect(ex - 0.18, 0.62, ex + 0.20, 0.66), '#7a5230', bv=0.004, gl=0.3, sh=0.4)
    pan = rect(ex - 0.16, 0.16, ex + 0.18, 0.62)
    S(cv, pan, '#d8a840', bv=0.012, gl=0.7, sh=0.45)
    inner = rect(ex - 0.13, 0.19, ex + 0.15, 0.59)
    cv.over(vgrad('#6a9ad8', '#d8e4e8', 0.19, 0.40), inner)
    cv.over('#6a8a4a', poly([(ex - 0.13, 0.42), (ex - 0.04, 0.34), (ex + 0.06, 0.40), (ex + 0.15, 0.33), (ex + 0.15, 0.59), (ex - 0.13, 0.59)]) * inner)
    cv.over('#4a6a3a', poly([(ex - 0.13, 0.50), (ex + 0.02, 0.45), (ex + 0.15, 0.52), (ex + 0.15, 0.59), (ex - 0.13, 0.59)]) * inner)
    S(cv, ell(ex + 0.02, 0.44, 0.03, 0.06), '#b8302a', bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(XL, 0.70, XR, 0.78), vgrad('#8a5a30', '#5a3418', 0.70, 0.78), bv=0.008, gl=0.4, sh=0.4)          # the bench
    S(cv, rect(0.06, 0.64, 0.42, 0.70), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)
    A = horse(cv, 0.24, 0.64, 0.30, d=1, col='#d8a040', shade='#6a4010', mane='#7a4a14', legs='walk', head='high', tail='hang', bridle=None)
    cv.over('#a8583a', blur(rect(0.0, 0.30, 0.16, 0.66), 0.01) * 0.6)                                              # the hind part still in clay
    for (x, c) in ((0.50, '#b8302a'), (0.55, '#2a4a8a'), (0.59, '#e8c050')):                                       # brushes in a jar
        thin(cv, line([(0.54, 0.66), (x, 0.50)], mw(0.012, 0.005)), '#8a6a3a', sh=0.2)
        S(cv, ell(x, 0.50, 0.012, 0.02), c, bv=0.004, gl=0.3, sh=0.1)
    S(cv, union(rect(0.50, 0.60, 0.58, 0.70), ell(0.54, 0.60, 0.04, 0.012)), '#c87a48', bv=0.008, gl=0.4, sh=0.3)


@building(ERA, 'town', tod='day', horizon=0.74)
def hz_cabildo(cv):
    cv.over(vgrad('#1e5ab8', '#9ac8ec', 0.0, 0.74), band(-1, 0.70))
    x0, x1, top, mid, base = 0.04, 0.96, 0.34, 0.56, 0.80
    S(cv, poly([(x0 - 0.03, top + 0.01), (x0 + 0.10, top - 0.08), (x1 - 0.10, top - 0.08), (x1 + 0.03, top + 0.01)]), vgrad('#d0683a', '#8a3a22', top - 0.08, top), bv=0.01, gl=0.3, sh=0.3)
    cv.over('#7a2a18', lines([((x, top - 0.08), (x - 0.01, top)) for x in np.arange(x0 + 0.1, x1 - 0.08, 0.03)], mw(0.006, 0.002)) * 0.5)
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#fbf8f0', '#d8d0c0', top, base), bv=0.008, gl=0.2, sh=0.35)
    n = 5
    for i in range(n):                                                         # the ground-floor arcade and the gallery above
        cx = x0 + (x1 - x0) * (i + 0.5) / n
        D(cv, rarch(cx, mid + 0.06, 0.13, base), '#3a3a40', depth=-1)
        D(cv, rarch(cx, top + 0.07, 0.10, mid - 0.02), '#4a6a9a', depth=-1)
        cv.over('#f4f0e8', rect(cx - 0.05, mid - 0.08, cx + 0.05, mid - 0.06))
    S(cv, rect(x0, mid - 0.025, x1, mid), '#e8dcc8', bv=0.004, gl=0.3, sh=0.3)
    cv.over('#2a4a8a', lines([((x0 + (x1 - x0) * (i + 0.5) / n + k * 0.04, mid - 0.06), (x0 + (x1 - x0) * (i + 0.5) / n + k * 0.04, mid - 0.025)) for i in range(n) for k in (-1, 0, 1)], mw(0.008, 0.003)) * 0.8)
    bx = 0.50                                                                 # the bell gable on the roof
    S(cv, union(rect(bx - 0.08, top - 0.22, bx + 0.08, top - 0.04), ell(bx, top - 0.22, 0.08, 0.05) * band(-9, top - 0.22)), vgrad('#fbf8f0', '#d8d0c0', top - 0.27, top), bv=0.008, gl=0.2, sh=0.35)
    D(cv, rarch(bx, top - 0.17, 0.07, top - 0.07), '#3a4a6a', depth=-1)
    by = top - 0.12
    S(cv, union(poly([(bx - 0.022, by + 0.03), (bx - 0.014, by - 0.015), (bx + 0.014, by - 0.015), (bx + 0.022, by + 0.03)]), ell(bx, by - 0.015, 0.014, 0.012)), hgrad('#e8c060', '#8a5a1a', bx - 0.022, bx + 0.022), bv=0.006, gl=0.7, sh=0.2)
    S(cv, rect(bx - 0.004, top - 0.32, bx + 0.004, top - 0.27), '#3a3a40', bv=0.002, sh=0.1)
    pav = band(base, 1.02)
    cv.over(vgrad('#d8c8a0', '#a8946c', base, 1.0), pav)
    cv.over('#8a7a5a', lines([((XL, y), (XR, y)) for y in (0.86, 0.94)] + [((x, base), (x + (x - 0.5) * 0.4, 1.02)) for x in np.arange(XL, XR, 0.1)], mw(0.006, 0.002)) * pav * 0.5)


@building(ERA, 'workshop', horizon=0.80)
def hz_flint_glass_works(cv):
    cv.fill(vgrad('#2a1e1a', '#140e0c', 0.0, 1.0))
    S(cv, union(ell(0.5, 0.52, 0.48, 0.44) * band(-9, 0.80), rect(0.02, 0.52, 0.98, 0.80)), vgrad('#6a3a2a', '#3a2018', 0.1, 0.8), bv=0.02, gl=0.2, sh=0.3)   # the glass furnace
    courses(cv, union(ell(0.5, 0.52, 0.48, 0.44) * band(-9, 0.80), rect(0.02, 0.52, 0.98, 0.80)), 0.08, 0.80, 0.04, '#2a1410', a=0.45, x0=0.0, x1=1.0)
    mouth = ell(0.5, 0.46, 0.20, 0.16)
    D(cv, mouth, rgrad(0.5, 0.48, 0.2, '#fff8c0', '#ff7a1a'), depth=-1)
    cv.glow(mouth, '#ff8a2a', 0.12, 0.9)
    cv.over(vgrad('#3a2a24', '#1e1612', 0.8, 1.0), band(0.80, 1.02))
    cx = 0.50                                                                 # the cut-glass goblet in front
    bowl = union(poly([(cx - 0.20, 0.34), (cx + 0.20, 0.34), (cx + 0.15, 0.58), (cx + 0.04, 0.66), (cx - 0.04, 0.66), (cx - 0.15, 0.58)]))
    stem = union(rect(cx - 0.022, 0.66, cx + 0.022, 0.84), ell(cx, 0.74, 0.045, 0.03))
    foot = ell(cx, 0.86, 0.16, 0.035)
    glass = union(bowl, stem, foot)
    cv.mul(blur(ell(cx + 0.03, 0.90, 0.2, 0.03), 0.02), 0.5)
    cv.over('#c8d8e8', glass * 0.45)
    cv.over('#ffffff', union(ring(cx, 0.34, 0.20, 0.03, mw(0.012, 0.004)), ring(cx, 0.86, 0.16, 0.035, mw(0.01, 0.004))) * 0.85)
    cv.over('#5a6a80', lines([((cx - 0.20, 0.34), (cx - 0.15, 0.58)), ((cx + 0.20, 0.34), (cx + 0.15, 0.58)), ((cx - 0.15, 0.58), (cx - 0.04, 0.66)), ((cx + 0.15, 0.58), (cx + 0.04, 0.66)),
                             ((cx - 0.022, 0.66), (cx - 0.022, 0.84)), ((cx + 0.022, 0.66), (cx + 0.022, 0.84))], mw(0.01, 0.004)) * 0.8)
    facets = [((cx + k * 0.06, 0.36), (cx + k * 0.045, 0.60)) for k in (-2, -1, 0, 1, 2)] + [((cx - 0.18, 0.46), (cx + 0.18, 0.46)), ((cx - 0.16, 0.54), (cx + 0.16, 0.54))]
    cv.over('#ffffff', lines(facets, mw(0.008, 0.003)) * bowl * 0.55)
    cv.add('#ffe0a0', bowl * 0.25)
    for (x, y, r) in ((cx - 0.10, 0.40, 0.04), (cx + 0.13, 0.52, 0.03), (cx - 0.02, 0.73, 0.025), (cx + 0.08, 0.85, 0.02)):
        cv.over('#ffffff', star(x, y, r, 4, 0.18))
        cv.glow(ell(x, y, r * 0.3), '#ffffff', r, 0.7)


@building(ERA, 'harbour', tod='day', horizon=0.44)
def hz_gun_wharf(cv):
    thin(cv, line([(0.70, 0.46), (0.70, 0.02)], mw(0.022, 0.009)), '#3a2a1e', sh=0.3)                              # a warship's mast behind
    for (y, w) in ((0.10, 0.20), (0.22, 0.26), (0.34, 0.30)):
        thin(cv, line([(0.70 - w / 2, y), (0.70 + w / 2, y)], mw(0.014, 0.005)), '#3a2a1e', sh=0.2)
    thin(cv, lines([((0.70, 0.02), (0.95, 0.46)), ((0.70, 0.10), (0.40, 0.46))], mw(0.006, 0.002)), '#4a3a2a', sh=0)
    x0, x1, top, base = 0.02, 0.98, 0.32, 0.62                                                                     # the long brick storehouse
    S(cv, poly([(x0 - 0.02, top + 0.005), (x0 + 0.05, top - 0.07), (x1 - 0.05, top - 0.07), (x1 + 0.02, top + 0.005)]), vgrad('#5a5e66', '#3a3e44', top - 0.07, top), bv=0.008, gl=0.3, sh=0.3)
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#b0543a', '#7a3424', top, base), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, wall, top, base, 0.018, '#5a2418', a=0.4, x0=x0, x1=x1)
    for r_ in (0.40, 0.52):
        D(cv, union(*[rect(x - 0.022, r_ - 0.03, x + 0.022, r_ + 0.03) for x in np.arange(x0 + 0.06, x1 - 0.03, 0.09)]), '#2a2a34', depth=-1)
    q = band(0.62, 1.02)
    S(cv, q, vgrad('#b8b0a0', '#8a8274', 0.62, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    cv.over('#6a645a', lines([((XL, 0.70), (XR, 0.70))] + [((x, 0.62), (x - 0.06, 1.02)) for x in np.arange(XL, XR, 0.14)], mw(0.006, 0.002)) * q * 0.5)
    for i in range(4):                                                                                             # the row of barrels on skids
        y = 0.72 + 0.075 * i
        gun_barrel(cv, 0.14 + 0.02 * i, y, 0.70 + 0.05 * i, y - 0.02, 0.07 + 0.008 * i, 0.05 + 0.006 * i)
    balls(cv, 0.88, 0.96, 0.16, col='#2a2a30', rows=3)


@building(ERA, 'hall', horizon=0.72)
def hz_academy_of_experiment(cv):
    cx, cy = 0.50, 0.22                                                                                            # the Medici arms: gold, six balls
    sh_ = union(rect(cx - 0.13, cy - 0.15, cx + 0.13, cy + 0.04), ell(cx, cy + 0.04, 0.13, 0.12) * band(cy + 0.04, 9))
    S(cv, sh_, rgrad(cx - 0.04, cy - 0.06, 0.25, '#ffe8a0', '#c8902a'), bv=0.012, gl=0.7, sh=0.4)
    for (x, y, c) in ((cx, cy - 0.10, '#2a4ab0'), (cx - 0.07, cy - 0.03, '#c8281e'), (cx + 0.07, cy - 0.03, '#c8281e'), (cx - 0.07, cy + 0.05, '#c8281e'), (cx + 0.07, cy + 0.05, '#c8281e'), (cx, cy + 0.11, '#c8281e')):
        S(cv, ell(x, y, 0.032, 0.032), c, bv=0.012, gl=0.7, sh=0.25)
    S(cv, rect(XL, 0.62, XR, 0.68), vgrad('#7a4a26', '#4a2a14', 0.62, 0.68), bv=0.008, gl=0.4, sh=0.45)            # the table, green cloth
    S(cv, rect(XL, 0.68, XR, 0.86), vgrad('#2a6a3a', '#1a4a26', 0.68, 0.86), bv=0.0, gl=0.0, sh=0.3, ol=0.4)
    tx = 0.28                                                                                                      # the Florentine thermometer: a spiral-free tall tube, enamel degree beads
    S(cv, rect(tx - 0.05, 0.58, tx + 0.05, 0.63), '#7a5a34', bv=0.006, gl=0.3, sh=0.4)
    tube = union(rect(tx - 0.014, 0.12, tx + 0.014, 0.52), ell(tx, 0.56, 0.042, 0.042))
    cv.over('#d8e8f4', tube * 0.55)
    cv.over('#ffffff', line([(tx - 0.006, 0.13), (tx - 0.006, 0.51)], mw(0.008, 0.003)) * 0.8)
    cv.over('#c83a2a', union(rect(tx - 0.006, 0.34, tx + 0.006, 0.54), ell(tx, 0.56, 0.03, 0.03)) * 0.9)
    cv.over('#5a6a80', ring(tx, 0.56, 0.042, 0.042, mw(0.008, 0.003)) + lines([((tx - 0.014, 0.12), (tx - 0.014, 0.52)), ((tx + 0.014, 0.12), (tx + 0.014, 0.52))], mw(0.007, 0.003)) * 0.8)
    for y in np.arange(0.15, 0.50, 0.045):
        S(cv, ell(tx + 0.024, y, 0.011, 0.011), '#f4f0e8' if int(y * 100) % 2 else '#2a2a30', bv=0.003, gl=0.6, sh=0.1)
    bx = 0.72                                                                                                      # Torricelli's tube in its dish of mercury
    S(cv, union(ell(bx, 0.60, 0.11, 0.03), rect(bx - 0.11, 0.56, bx + 0.11, 0.60)), hgrad('#d8dce4', '#6a7080', bx - 0.11, bx + 0.11), bv=0.008, gl=0.8, sh=0.4)
    D(cv, ell(bx, 0.56, 0.10, 0.025), hgrad('#f4f6fa', '#8a909c', bx - 0.1, bx + 0.1))
    tb = rect(bx - 0.018, 0.06, bx + 0.018, 0.58)
    cv.over('#d8e8f4', tb * 0.5)
    cv.over(hgrad('#ffffff', '#8a909c', bx - 0.012, bx + 0.012), rect(bx - 0.012, 0.22, bx + 0.012, 0.58))
    cv.over('#5a6a80', lines([((bx - 0.018, 0.06), (bx - 0.018, 0.58)), ((bx + 0.018, 0.06), (bx + 0.018, 0.58)), ((bx - 0.018, 0.06), (bx + 0.018, 0.06))], mw(0.007, 0.003)) * 0.8)
    thin(cv, line([(bx + 0.06, 0.58), (bx + 0.06, 0.08)], mw(0.016, 0.006)), '#8a6a3a', sh=0.3)
    cv.over('#3a2a1a', lines([((bx + 0.05, y), (bx + 0.07, y)) for y in np.arange(0.10, 0.55, 0.04)], mw(0.006, 0.002)) * 0.8)


@building(ERA, 'workshop', horizon=0.72)
def hz_lens_grinders_workshop(cv):
    cv.add('#ffe8c0', blur(rect(0.0, 0.0, 0.4, 0.6), 0.1) * 0.25)
    S(cv, rect(XL, 0.62, XR, 0.70), vgrad('#7a4a26', '#4a2a14', 0.62, 0.70), bv=0.008, gl=0.4, sh=0.45)              # bench
    S(cv, rect(0.10, 0.70, 0.16, 0.98), '#4a2a14', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.84, 0.70, 0.90, 0.98), '#4a2a14', bv=0.006, gl=0.3, sh=0.3)
    wx, wy, r = 0.27, 0.36, 0.22                                                                                    # the flywheel of the lathe
    S(cv, ring(wx, wy, r, r, mw(0.035, 0.015)), '#6a4020', bv=0.008, gl=0.4, sh=0.4)
    for a in range(0, 180, 45):
        t = math.radians(a)
        thin(cv, line([(wx - math.cos(t) * r, wy - math.sin(t) * r), (wx + math.cos(t) * r, wy + math.sin(t) * r)], mw(0.016, 0.006)), '#7a4a24', sh=0.1)
    S(cv, ell(wx, wy, 0.03, 0.03), '#4a4e56', bv=0.006, gl=0.6, sh=0.2)
    thin(cv, line([(wx, wy), (wx + 0.10, wy + 0.10)], mw(0.016, 0.006)), '#4a4e56', sh=0.2)
    S(cv, ell(wx + 0.10, wy + 0.10, 0.022, 0.022), '#8a6a3a', bv=0.004, gl=0.4, sh=0.2)
    thin(cv, union(line([(wx, wy - r), (0.74, 0.40)], mw(0.008, 0.003)), line([(wx, wy + r), (0.74, 0.46)], mw(0.008, 0.003))), '#c8b088', sh=0.1)   # the drive cord
    S(cv, rect(0.62, 0.36, 0.80, 0.62), '#6a4020', bv=0.008, gl=0.3, sh=0.4)                                         # headstock, spindle, cup tool
    S(cv, ell(0.74, 0.43, 0.035, 0.035), '#8a6a3a', bv=0.008, gl=0.5, sh=0.2)
    thin(cv, line([(0.74, 0.43), (0.86, 0.43)], mw(0.016, 0.006)), '#8a8e96', sh=0.2)
    S(cv, union(rect(0.86, 0.34, 0.88, 0.52)), '#b88a3a', bv=0.004, gl=0.6, sh=0.2)
    S(cv, ell(0.90, 0.43, 0.035, 0.11), rgrad(0.89, 0.40, 0.14, '#e8f8ff', '#4a90c8'), bv=0.02, gl=0.9, sh=0.3)       # the lens disc
    cv.add('#ffffff', ell(0.895, 0.39, 0.01, 0.03) * 0.8)
    tube = rot(rrect(0.16, 0.74, 0.86, 0.82, 0.02), 6, 0.5, 0.78)                                                       # brass telescope tube on the bench
    S(cv, tube, vgrad('#ffe090', '#9a6a20', 0.74, 0.82), bv=0.02, gl=0.8, sh=0.4)
    D(cv, rot(union(rect(0.40, 0.74, 0.42, 0.82), rect(0.62, 0.74, 0.64, 0.82)), 6, 0.5, 0.78), '#8a5a1a')
    S(cv, rot(ell(0.86, 0.78, 0.015, 0.04), 6, 0.5, 0.78), '#6ab0e0', bv=0.006, gl=0.9, sh=0.1)


@building(ERA, 'country', tod='day', horizon=0.40)
def hz_pinery(cv):
    S(cv, rect(XL, 0.20, XR, 0.44), vgrad('#b8603e', '#8a4028', 0.20, 0.44), bv=0.004, gl=0.1, sh=0.3)              # the kitchen-garden wall
    courses(cv, rect(XL, 0.20, XR, 0.44), 0.20, 0.44, 0.02, '#5a2a18', a=0.4)
    S(cv, rect(XL, 0.19, XR, 0.215), '#d8c8a8', bv=0.003, gl=0.3, sh=0.3)
    cv.over(vgrad('#5a4030', '#3a2a1e', 0.44, 1.0), band(0.44, 1.02))
    pit = poly([(0.04, 0.58), (0.96, 0.58), (0.98, 0.92), (0.02, 0.92)])                                             # the brick pit
    S(cv, pit, vgrad('#2e2014', '#1e140c', 0.58, 0.92), bv=0.004, gl=0.1, sh=0.3, depth=-1)
    S(cv, union(rect(0.01, 0.86, 0.99, 0.96), rect(0.01, 0.52, 0.06, 0.96), rect(0.94, 0.52, 0.99, 0.96)), vgrad('#b0583a', '#7a3a24', 0.52, 0.96), bv=0.006, gl=0.2, sh=0.35)
    for (x, s) in ((0.24, 0.17), (0.50, 0.22), (0.76, 0.17)):                                                        # pineapples
        y = 0.80
        S(cv, ell(x, y - s * 0.40, s * 0.28, s * 0.40), vgrad('#ffd040', '#b8781a', y - s * 0.8, y), bv=s * 0.1, gl=0.5, sh=0.3)
        cv.over('#8a5a10', union(*[line([(x - s * 0.3, y - s * (0.75 - 0.18 * k)), (x + s * 0.3, y - s * (0.45 - 0.18 * k))], mw(0.006, 0.002)) for k in range(4)],
                                 *[line([(x + s * 0.3, y - s * (0.75 - 0.18 * k)), (x - s * 0.3, y - s * (0.45 - 0.18 * k))], mw(0.006, 0.002)) for k in range(4)]) * ell(x, y - s * 0.40, s * 0.28, s * 0.40) * 0.6)
        for a in (-50, -25, 0, 25, 50):
            t = math.radians(a)
            S(cv, taper([(x, y - s * 0.78), (x + math.sin(t) * s * 0.30, y - s * 0.78 - math.cos(t) * s * 0.40)], s * 0.09, s * 0.02), '#3a8a3a', bv=0.004, gl=0.4, sh=0.2)
    lid = poly([(0.02, 0.58), (0.98, 0.58), (0.92, 0.44), (0.08, 0.44)])                                            # the sloping glass light, half open
    cv.over('#c8f0d8', lid * 0.30)
    cv.add('#ffffff', blur(poly([(0.20, 0.46), (0.30, 0.46), (0.22, 0.57), (0.12, 0.57)]), 0.01) * 0.5)
    S(cv, union(*[line([(x, 0.58), (x + (0.5 - x) * 0.12, 0.44)], mw(0.014, 0.005)) for x in np.linspace(0.02, 0.98, 7)], line([(0.02, 0.58), (0.98, 0.58)], mw(0.016, 0.006)),
                line([(0.08, 0.44), (0.92, 0.44)], mw(0.014, 0.005))), '#e8e4d8', bv=0.004, gl=0.4, sh=0.3)


def pegged_gear(cv, cx, cy, r, col='#a8743a', teeth=16):
    """A millwright's wooden cog wheel: a rim of segments, wooden peg teeth, a cross of arms."""
    S(cv, ring(cx, cy, r * 0.86, r * 0.86, r * 0.20), vgrad(lighten(col, 0.1), darken(col, 0.2), cy - r, cy + r), bv=r * 0.06, gl=0.3, sh=0.4)
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        S(cv, taper([(cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92), (cx + math.cos(a) * r * 1.10, cy + math.sin(a) * r * 1.10)], r * 0.12, r * 0.10), lighten(col, 0.1), bv=r * 0.03, gl=0.3, sh=0.2)
    for a in (0, 90):
        S(cv, rot(rect(cx - r * 0.8, cy - r * 0.07, cx + r * 0.8, cy + r * 0.07), a, cx, cy), darken(col, 0.1), bv=r * 0.04, gl=0.3, sh=0.3)
    S(cv, rect(cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12), '#4a4e56', bv=r * 0.04, gl=0.6, sh=0.3)
    cv.over(darken(col, 0.4), lines([((cx + math.cos(a) * r * 0.66, cy + math.sin(a) * r * 0.66), (cx + math.cos(a) * r * 1.05, cy + math.sin(a) * r * 1.05)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + 0.3], mw(0.006, 0.002)) * ring(cx, cy, r * 0.86, r * 0.86, r * 0.2) * 0.6)


@building(ERA, 'river', tod='day', horizon=0.50)
def hz_millwrights_workshop(cv):
    house(cv, 0.16, 0.58, 0.26, 0.20, wall='#d8ccb0', roof='gable', roofc='#7a5a3a', windows='slits', courses='stone', door=False)
    S(cv, ring(0.33, 0.54, 0.09, 0.09, mw(0.02, 0.008)), '#5a3a22', bv=0.006, gl=0.3, sh=0.3)                        # the waterwheel beyond
    for a in range(0, 180, 30):
        t = math.radians(a)
        thin(cv, line([(0.33 - math.cos(t) * 0.09, 0.54 - math.sin(t) * 0.09), (0.33 + math.cos(t) * 0.09, 0.54 + math.sin(t) * 0.09)], mw(0.01, 0.004)), '#6a4a2a', sh=0.1)
    cv.over(vgrad('#8ac0e0', '#3a7aa8', 0.56, 0.70), band(0.56, 0.68))
    cv.over(vgrad('#a8a070', '#7a7050', 0.68, 1.0), band(0.68, 1.02))
    cv.over('#c8b888', ells([(0.3 + 0.5 * cv.rng.random(), 0.80 + 0.18 * cv.rng.random(), 0.02, 0.004) for _ in range(20)]) * 0.6)
    pegged_gear(cv, 0.56, 0.58, 0.28)
    S(cv, rect(0.30, 0.88, 0.86, 0.94), '#7a5232', bv=0.006, gl=0.3, sh=0.4)
    P = figure(cv, 0.86, 0.98, 0.50, d=-1, pose='raise', coat='#8a3a2a', legs='#4a3a2a', skin=SKINS[1], hat='cap', hatc='#3a3a3a')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy + 0.02), (hx + 0.01, hy - 0.08)], mw(0.016, 0.006)), '#6a4a2a', sh=0.2)
    S(cv, rrect(hx - 0.05, hy - 0.13, hx + 0.06, hy - 0.07, 0.01), '#9a6a3a', bv=0.006, gl=0.3, sh=0.3)


@building(ERA, 'interior', horizon=0.40)
def hz_brokers_office(cv):
    cv.over(vgrad('#5a3a22', '#3a2414', 0.0, 0.40), band(-1, 0.40))
    for x in np.arange(XL, XR, 0.18):
        D(cv, rect(x + 0.02, 0.04, x + 0.16, 0.34), '#6a4428')
    lightpool(cv, 0.50, 0.55, 0.6, '#ffc070', 0.35)
    tbl = band(0.40, 1.02)
    cv.over(vgrad('#8a5a32', '#5a361a', 0.40, 1.0), tbl)
    cv.over('#4a2a14', lines([((XL, y), (XR, y)) for y in (0.55, 0.75, 0.92)], mw(0.006, 0.002)) * tbl * 0.4)
    for (x0, y0, a) in ((0.06, 0.52, -6), (0.30, 0.60, 4)):                                                           # printed price lists
        sh_ = rot(rect(x0, y0, x0 + 0.34, y0 + 0.36), a, x0 + 0.17, y0 + 0.18)
        S(cv, sh_, vgrad('#f6f0e0', '#e0d4b8', y0, y0 + 0.36), bv=0.004, gl=0.2, sh=0.45)
        segs = []
        for c in range(3):
            for i, y in enumerate(np.arange(y0 + 0.06, y0 + 0.33, 0.026)):
                segs.append(((x0 + 0.03 + 0.105 * c, y), (x0 + 0.03 + 0.105 * c + (0.08 if (i + c) % 3 else 0.05), y)))
        cv.over('#2a2420', rot(lines(segs, mw(0.006, 0.002)), a, x0 + 0.17, y0 + 0.18) * sh_ * 0.75)
        cv.over('#2a2420', rot(rect(x0 + 0.03, y0 + 0.025, x0 + 0.31, y0 + 0.045), a, x0 + 0.17, y0 + 0.18) * 0.8)
    S(cv, union(ell(0.20, 0.92, 0.06, 0.03), rect(0.14, 0.86, 0.26, 0.92)), '#2a2a30', bv=0.008, gl=0.5, sh=0.4)      # ink and quill
    S(cv, taper([(0.20, 0.86), (0.12, 0.60)], mw(0.012, 0.005), mw(0.04, 0.016)), '#f4f0e4', bv=0.006, gl=0.3, sh=0.3)
    cx, base = 0.80, 0.86                                                                                           # the tall coffee pot
    pot = poly([(cx - 0.11, base), (cx - 0.08, base - 0.40), (cx - 0.05, base - 0.46), (cx + 0.05, base - 0.46), (cx + 0.08, base - 0.40), (cx + 0.11, base)])
    S(cv, pot, hgrad('#f4e0a0', '#8a6420', cx - 0.11, cx + 0.11), bv=0.02, gl=0.8, sh=0.45)
    S(cv, ell(cx, base - 0.48, 0.05, 0.03), '#c8a050', bv=0.008, gl=0.8, sh=0.2)
    S(cv, ell(cx, base - 0.52, 0.015, 0.015), '#c8a050', bv=0.004, gl=0.8, sh=0.1)
    S(cv, taper([(cx - 0.08, base - 0.12), (cx - 0.15, base - 0.26), (cx - 0.20, base - 0.38)], mw(0.035, 0.014), mw(0.016, 0.007)), '#c8a050', bv=0.006, gl=0.8, sh=0.3)
    S(cv, arc(cx + 0.12, base - 0.24, 0.06, 0.10, 270, 450, mw(0.03, 0.012)), '#2a1a10', bv=0.006, gl=0.4, sh=0.3)
    S(cv, union(rect(0.56, 0.78, 0.66, 0.86), ell(0.61, 0.78, 0.05, 0.012)), '#f4f0e8', bv=0.006, gl=0.4, sh=0.3)
    D(cv, ell(0.61, 0.78, 0.042, 0.009), '#3a1e0c')


@building(ERA, 'interior', horizon=0.46)
def hz_naval_architects_office(cv):
    cv.over(vgrad('#e8e0cc', '#c8bca0', 0.0, 0.46), band(-1, 0.46))
    S(cv, rect(0.08, 0.06, 0.92, 0.30), '#8a6a44', bv=0.008, gl=0.3, sh=0.4)                                           # the half-model on its board
    hull = poly([(0.14, 0.12), (0.86, 0.12), (0.82, 0.18), (0.70, 0.24), (0.30, 0.25), (0.18, 0.20)])
    S(cv, hull, vgrad('#e8c48a', '#a8783a', 0.12, 0.25), bv=0.01, gl=0.5, sh=0.4)
    cv.over('#7a4a1a', lines([((0.15, 0.145), (0.85, 0.145)), ((0.17, 0.175), (0.83, 0.17)), ((0.22, 0.205), (0.77, 0.205))], mw(0.007, 0.0025)) * hull * 0.7)
    tbl = poly([(XL, 0.46), (XR, 0.46), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#b88a50', '#7a5428', 0.46, 1.0), tbl)
    paper = rot(rect(0.06, 0.48, 0.86, 0.96), -3, 0.46, 0.72)
    S(cv, paper, vgrad('#fbf8f0', '#e4ded0', 0.48, 0.96), bv=0.004, gl=0.2, sh=0.45)
    sheer = bez3((0.12, 0.56), (0.35, 0.62), (0.60, 0.62), (0.80, 0.54), n=20)                                     # the sheer plan: profile of a hull
    keel = bez3((0.80, 0.54), (0.78, 0.74), (0.62, 0.80), (0.40, 0.80), n=20) + bez3((0.40, 0.80), (0.24, 0.80), (0.16, 0.74), (0.14, 0.60), n=16)
    prof = poly(sheer + keel[1:])
    cv.over('#d8e4f4', prof * 0.5)
    cv.over('#2a4a9a', union(line(sheer, mw(0.012, 0.004)), line(keel, mw(0.012, 0.004))) * 0.9)
    cv.over('#2a4a9a', lines([((0.10, y), (0.84, y)) for y in (0.66, 0.71, 0.76)] + [((x, 0.56), (x, 0.82)) for x in np.arange(0.20, 0.80, 0.08)], mw(0.006, 0.0025)) * prof * 0.6)
    S(cv, rect(0.42, 0.44, 0.44, 0.60), '#8a6a3a', bv=0.003, gl=0.3, sh=0.2)
    thin(cv, line([(0.43, 0.60), (0.43, 0.34)], mw(0.008, 0.003)), '#2a4a9a', sh=0)
    thin(cv, union(line([(0.70, 0.94), (0.78, 0.58)], mw(0.014, 0.005)), line([(0.86, 0.94), (0.78, 0.58)], mw(0.014, 0.005))), '#c8ccd2', sh=0.35)   # dividers
    S(cv, ell(0.78, 0.58, 0.018, 0.018), '#d8b04a', bv=0.004, gl=0.7, sh=0.2)
    S(cv, sub(ell(0.20, 0.86, 0.14, 0.06), ell(0.24, 0.84, 0.08, 0.035)), '#c8a87a', bv=0.006, gl=0.4, sh=0.35)      # a ship curve


@building(ERA, 'meadow', tod='day', horizon=0.40)
def hz_powder_mill(cv):
    x0, x1, top, base = 0.18, 0.82, 0.34, 0.66                                                                       # the low stone mill house, front open
    S(cv, poly([(x0 - 0.03, top + 0.005), (x0 + 0.06, top - 0.10), (x1 - 0.06, top - 0.10), (x1 + 0.03, top + 0.005)]), vgrad('#6a6e78', '#40444c', top - 0.1, top), bv=0.008, gl=0.3, sh=0.35)
    S(cv, rect(x0, top, x1, base), vgrad('#b8b0a0', '#7a7266', top, base), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, rect(x0, top, x1, base), top, base, 0.035, '#5a544a', a=0.45, x0=x0, x1=x1)
    inside = rect(x0 + 0.05, top + 0.04, x1 - 0.05, base)
    D(cv, inside, vgrad('#2a2420', '#14100c', top, base), depth=-1)
    cv.over('#1a1612', band(base - 0.02, base) * inside)
    S(cv, ell(0.50, base - 0.03, 0.22, 0.035), '#4a4440', bv=0.006, gl=0.3, sh=0.2)                                  # the bed stone, black charcoal meal
    S(cv, ell(0.50, base - 0.035, 0.18, 0.025), '#1e1c1a', bv=0.004, gl=0.2, sh=0.0)
    for (cx, s) in ((0.40, 0.15), (0.60, 0.15)):                                                                    # the two edge runners on their axle
        S(cv, ell(cx, base - 0.03 - s, s * 0.32, s), hgrad('#a8a49c', '#5a5650', cx - s * 0.32, cx + s * 0.32), bv=s * 0.12, gl=0.4, sh=0.35)
    thin(cv, line([(0.30, base - 0.18), (0.70, base - 0.18)], mw(0.018, 0.007)), '#5a3a22', sh=0.2)
    thin(cv, line([(0.50, top + 0.04), (0.50, base - 0.18)], mw(0.024, 0.01)), '#5a3a22', sh=0.2)
    cv.over('#e8d040', ell(0.66, base - 0.03, 0.04, 0.012) * 0.8)
    bank(cv, XL, 0.48, 0.96, 0.28, col='#6a9a48')                                                                   # the earth banks in front
    bank(cv, 0.52, XR, 0.98, 0.26, col='#7aa850')
    for (x, y) in ((0.12, 0.80), (0.30, 0.76), (0.70, 0.80), (0.88, 0.82)):
        cv.over('#4a7a30', lines([((x + k * 0.01, y), (x + k * 0.014, y - 0.03)) for k in range(-2, 3)], mw(0.006, 0.002)) * 0.7)


@building(ERA, 'desert', tod='noon', horizon=0.62)
def hz_yakhchal(cv):
    wall = poly([(0.44, 0.70), (XR, 0.70), (XR, 0.36), (0.44, 0.40)])                                                 # the long shade wall
    S(cv, wall, vgrad('#d8a868', '#a8783a', 0.36, 0.70), bv=0.008, gl=0.2, sh=0.4)
    for x in np.arange(0.50, 1.02, 0.10):
        S(cv, rect(x - 0.015, 0.40 - (x - 0.44) * 0.07, x + 0.015, 0.70), '#c8945a', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#7a9ac8', poly([(0.44, 0.70), (XR, 0.70), (XR, 0.80), (0.44, 0.76)]) * 0.55)                              # the shaded ice pool
    cv.over('#e8f4fc', union(*[rect(x, 0.72, x + 0.05, 0.745) for x in (0.56, 0.68, 0.82)]) * 0.8)
    cx, base = 0.28, 0.82                                                                                          # the stepped cone dome
    h, w = 0.66, 0.48
    prof = lambda t: w / 2 * (1 - t ** 1.6) ** 0.9
    side = [(cx - prof(t), base - h * t) for t in np.linspace(0, 1, 24)]
    S(cv, poly(side + [(2 * cx - x, y) for (x, y) in side[::-1]]), hgrad('#f0c47e', '#a8703a', cx - w / 2, cx + w / 2), bv=0.012, gl=0.25, sh=0.45)
    rings = [((cx - prof(t), base - h * t), (cx + prof(t), base - h * t)) for t in np.linspace(0.08, 0.92, 9)]
    cv.over('#7a4a20', lines(rings, mw(0.01, 0.004)) * 0.6)
    cv.over('#fff0c8', lines([((a[0], a[1] + 0.006), (b[0], b[1] + 0.006)) for a, b in rings], mw(0.006, 0.002)) * 0.4)
    D(cv, rarch(cx + 0.04, base - 0.08, 0.06, base), '#3a2410', depth=-1)
    cv.mul(poly([(cx + 0.02, base - h), (cx + w / 2, base), (cx + 0.05, base)]), 0.25)
    S(cv, rect(XL, base, XR, 1.02), vgrad('#e0b878', '#b8884a', base, 1.0), bv=0.0, gl=0.0, sh=0.0, ol=0.0)


@building(ERA, 'interior', horizon=0.62)
def hz_debating_society(cv):
    cv.over(vgrad('#4a3a2a', '#2a1e14', 0.0, 0.62), band(-1, 0.62))
    lightpool(cv, 0.62, 0.30, 0.55, '#ffc060', 0.45)
    for x in (0.20, 0.50, 0.80):
        glowdot(cv, x, 0.08, 0.012, '#ffd890', 0.9)
    S(cv, rect(0.40, 0.48, 0.96, 0.60), vgrad('#8a5a32', '#5a361a', 0.48, 0.60), bv=0.008, gl=0.3, sh=0.4)            # the platform
    figure(cv, 0.70, 0.49, 0.40, d=-1, pose='point', coat='#2a3a6a', legs='#2a2a30', skin=SKINS[1], hat='wig', hatc='#efece4')
    S(cv, union(rect(0.53, 0.30, 0.63, 0.50), poly([(0.51, 0.30), (0.65, 0.30), (0.63, 0.26), (0.53, 0.26)])), vgrad('#7a4a26', '#4a2a14', 0.26, 0.5), bv=0.008, gl=0.4, sh=0.4)   # lectern
    S(cv, poly([(0.52, 0.26), (0.64, 0.26), (0.66, 0.23), (0.54, 0.22)]), '#f4ecd8', bv=0.004, gl=0.3, sh=0.2)
    S(cv, union(rect(0.90, 0.36, 0.92, 0.48), ell(0.91, 0.35, 0.014, 0.02)), '#f4ecd8', bv=0.004, gl=0.3, sh=0.2)
    glowdot(cv, 0.91, 0.33, 0.01, '#ffd070', 0.9)
    rng = cv.rng
    crowd_backs(cv, -0.02, 0.50, 0.56, 0.13, rng, step=0.11)
    crowd_backs(cv, -0.04, 1.06, 0.72, 0.17, rng, step=0.15)
    crowd_backs(cv, 0.02, 1.04, 0.88, 0.21, rng, step=0.20)


@building(ERA, 'country', tod='day', horizon=0.46, clouds=0.1)
def hz_sappers_school(cv):
    bx = 0.80                                                                                                       # the bastion
    S(cv, poly([(0.56, 0.48), (0.70, 0.30), (0.98, 0.26), (1.05, 0.26), (1.05, 0.48)]), vgrad('#7aa050', '#5a8a3a', 0.26, 0.48), bv=0.006, gl=0.2, sh=0.2)
    S(cv, poly([(0.56, 0.48), (0.70, 0.34), (0.80, 0.52), (0.62, 0.56)]), vgrad('#d8c8a0', '#a89878', 0.34, 0.56), bv=0.008, gl=0.2, sh=0.35)
    S(cv, poly([(0.70, 0.34), (1.05, 0.30), (1.05, 0.52), (0.80, 0.52)]), vgrad('#c8b890', '#8a7a5a', 0.3, 0.52), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, poly([(0.70, 0.34), (1.05, 0.30), (1.05, 0.52), (0.80, 0.52)]), 0.3, 0.52, 0.03, '#6a5a44', a=0.4, x0=0.7, x1=1.05)
    smoke(cv, 0.92, 0.20, 0.06, n=4, col='#d8d4cc', a=0.5)
    gl_ = band(0.48, 1.02)
    cv.over(vgrad('#9a8a5a', '#7a6a40', 0.48, 1.0), gl_)
    pts = [(0.02, 1.02), (0.30, 0.86), (0.12, 0.74), (0.42, 0.64), (0.30, 0.56), (0.56, 0.52)]                      # the zig-zag sap
    S(cv, union(*[line([pts[i], pts[i + 1]], 0.07 - 0.008 * i) for i in range(5)]), '#4a3420', bv=0.004, gl=0.1, sh=0.0, ol=0.4, depth=-1)
    for i in range(5):                                                                                              # gabions along the parapet
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        n = 3
        for k in range(n):
            t = (k + 0.5) / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t - 0.045 + 0.006 * i
            r = 0.026 - 0.003 * i
            S(cv, union(rect(x - r, y - r * 1.5, x + r, y + r * 0.2), ell(x, y - r * 1.5, r, r * 0.4)), '#c8a060', bv=r * 0.3, gl=0.2, sh=0.35)
            cv.over('#7a5a2a', lines([((x - r, y - r * 1.5 + r * 0.4 * j), (x + r, y - r * 1.5 + r * 0.4 * j)) for j in range(5)], mw(0.006, 0.002)) * rect(x - r, y - r * 1.5, x + r, y + r * 0.2) * 0.6)
    tx, ty = 0.78, 0.82                                                                                             # a spade crossed with a pick
    thin(cv, rot(rect(tx - 0.012, ty - 0.20, tx + 0.012, ty + 0.14), 35, tx, ty), '#8a6a3a', sh=0.4, ol=0.5)
    S(cv, rot(rrect(tx - 0.045, ty + 0.12, tx + 0.045, ty + 0.24, 0.02), 35, tx, ty), hgrad('#c8ccd2', '#5a5e66', tx - 0.05, tx + 0.05), bv=0.01, gl=0.7, sh=0.4)
    thin(cv, rot(rect(tx - 0.012, ty - 0.20, tx + 0.012, ty + 0.16), -35, tx, ty), '#7a5a30', sh=0.4, ol=0.5)
    S(cv, rot(poly([(tx - 0.16, ty - 0.17), (tx, ty - 0.23), (tx + 0.16, ty - 0.17), (tx, ty - 0.20)]), -35, tx, ty), hgrad('#c8ccd2', '#5a5e66', tx - 0.16, tx + 0.16), bv=0.008, gl=0.7, sh=0.4)


@building(ERA, 'interior', horizon=0.66)
def hz_law_library(cv):
    rng = cv.rng
    shelves(cv, XL, XR, 0.02, 0.62, 4, rng)
    S(cv, rect(XL, 0.62, XR, 0.66), '#4a2a14', bv=0.006, gl=0.3, sh=0.4)
    lightpool(cv, 0.50, 0.70, 0.45, '#ffd080', 0.45)
    S(cv, poly([(0.10, 0.70), (0.90, 0.70), (0.98, 0.96), (0.02, 0.96)]), vgrad('#7a4a26', '#4a2a14', 0.7, 0.96), bv=0.008, gl=0.3, sh=0.45)   # the reading desk
    D(cv, poly([(0.14, 0.72), (0.86, 0.72), (0.92, 0.93), (0.08, 0.93)]), vgrad('#3a7a4a', '#24502e', 0.72, 0.93))
    for k in (-1, 1):                                                                                                # the open volume
        pg = poly([(0.50, 0.74), (0.50 + k * 0.30, 0.72), (0.50 + k * 0.32, 0.90), (0.50, 0.91)])
        S(cv, pg, vgrad('#fbf6e8', '#e0d6bc', 0.72, 0.91), bv=0.006, gl=0.3, sh=0.35)
        cv.over('#4a3a2a', lines([((0.50 + k * 0.04, y), (0.50 + k * 0.27, y - 0.005)) for y in np.arange(0.76, 0.89, 0.018)], mw(0.006, 0.002)) * pg * 0.55)
    S(cv, union(rect(0.82, 0.54, 0.86, 0.72), ell(0.84, 0.72, 0.05, 0.012)), '#c8a050', bv=0.006, gl=0.7, sh=0.4)   # the lamp
    S(cv, ell(0.84, 0.50, 0.05, 0.06), '#fff0c0', bv=0.01, gl=0.8, sh=0.1)
    cv.glow(ell(0.84, 0.50, 0.05), '#ffd070', 0.08, 0.8)


@building(ERA, 'hall', horizon=0.80)
def hz_pump_room(cv):
    cv.over(vgrad('#e8d0a0', '#c8a870', 0.0, 0.80), band(-1, 0.80))
    for x in (0.16, 0.84):                                                                                           # tall windows and Corinthian columns
        D(cv, rarch(x, 0.18, 0.16, 0.62), vgrad('#d8ecf4', '#a8c8d8', 0.1, 0.62))
        cv.over('#c8a870', lines([((x, 0.10), (x, 0.62)), ((x - 0.08, 0.36), (x + 0.08, 0.36))], mw(0.008, 0.003)))
    for x in (0.03, 0.30, 0.70, 0.97):
        S(cv, rect(x - 0.03, 0.08, x + 0.03, 0.80), hgrad('#f4e4b8', '#b89a64', x - 0.03, x + 0.03), bv=0.01, gl=0.4, sh=0.3)
        S(cv, union(rect(x - 0.05, 0.04, x + 0.05, 0.08), ell(x - 0.035, 0.075, 0.015, 0.015), ell(x + 0.035, 0.075, 0.015, 0.015)), '#e8d4a8', bv=0.006, gl=0.3, sh=0.3)
    cv.over(vgrad('#d8c8a8', '#a8987a', 0.8, 1.0), band(0.80, 1.02))
    cx = 0.50                                                                                                         # the pump fountain: an urn on a pedestal over a basin
    S(cv, union(ell(cx, 0.86, 0.26, 0.06), rect(cx - 0.26, 0.80, cx + 0.26, 0.86)), vgrad('#f0dcb0', '#a88a5a', 0.76, 0.92), bv=0.012, gl=0.3, sh=0.4)
    D(cv, ell(cx, 0.80, 0.24, 0.045), vgrad('#7ac0b0', '#3a8a80', 0.76, 0.84))
    S(cv, rect(cx - 0.06, 0.48, cx + 0.06, 0.80), hgrad('#f4e4b8', '#b89a64', cx - 0.06, cx + 0.06), bv=0.01, gl=0.4, sh=0.35)
    S(cv, union(ell(cx, 0.40, 0.11, 0.09), rect(cx - 0.04, 0.46, cx + 0.04, 0.50), rect(cx - 0.07, 0.30, cx + 0.07, 0.33)), hgrad('#f4e4b8', '#a88a5a', cx - 0.11, cx + 0.11), bv=0.012, gl=0.5, sh=0.35)
    S(cv, ell(cx, 0.26, 0.03, 0.04), '#e8d4a8', bv=0.006, gl=0.5, sh=0.2)
    S(cv, rect(cx + 0.06, 0.52, cx + 0.12, 0.55), '#c8a050', bv=0.004, gl=0.7, sh=0.3)
    S(cv, taper([(cx + 0.12, 0.535), (cx + 0.15, 0.60), (cx + 0.155, 0.70)], mw(0.024, 0.01), mw(0.016, 0.006)), '#c8f0e8', bv=0.004, gl=0.8, sh=0.0)   # warm water pouring
    glass = union(poly([(cx + 0.12, 0.66), (cx + 0.19, 0.66), (cx + 0.18, 0.76), (cx + 0.13, 0.76)]))
    cv.over('#e8f4f4', glass * 0.6)
    cv.over('#8ac8b8', poly([(cx + 0.122, 0.70), (cx + 0.188, 0.70), (cx + 0.18, 0.76), (cx + 0.13, 0.76)]) * 0.8)
    cv.over('#ffffff', ring(cx + 0.155, 0.66, 0.035, 0.008, mw(0.008, 0.003)) * 0.9)
    S(cv, ell(cx + 0.21, 0.76, 0.03, 0.03), SKINS[1], bv=0.008, gl=0.2, sh=0.2)
    S(cv, union(rect(cx - 0.21, 0.70, cx - 0.13, 0.78)), '#f0f6f6', bv=0.004, gl=0.6, sh=0.3)
    D(cv, rect(cx - 0.205, 0.73, cx - 0.135, 0.775), '#8ac8b8')


@building(ERA, 'workshop', horizon=0.72)
def hz_rifle_makers_shop(cv):
    cv.add('#ffe0b0', blur(rect(0.0, 0.0, 1.0, 0.5), 0.1) * 0.15)
    rx0, rx1, ry = 0.08, 0.92, 0.20                                                                                   # the finished rifle on the wall
    S(cv, poly([(rx0, ry + 0.02), (rx0 + 0.22, ry - 0.005), (rx0 + 0.30, ry - 0.005), (rx0 + 0.30, ry + 0.03), (rx0 + 0.22, ry + 0.03), (rx0 + 0.02, ry + 0.09)]), '#7a4a24', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(rx0 + 0.28, ry - 0.008, rx1, ry + 0.012), hgrad('#9aa0a8', '#3a3e44', rx0, rx1), bv=0.005, gl=0.8, sh=0.4)
    S(cv, rect(rx0 + 0.30, ry + 0.012, rx1 - 0.08, ry + 0.03), '#7a4a24', bv=0.004, gl=0.4, sh=0.3)
    D(cv, union(rect(rx0 + 0.25, ry - 0.005, rx0 + 0.29, ry + 0.03), rect(rx0 + 0.005, ry + 0.02, rx0 + 0.02, ry + 0.09)), '#d8b04a')
    S(cv, rect(XL, 0.52, XR, 0.60), vgrad('#8a5a30', '#5a3418', 0.52, 0.60), bv=0.008, gl=0.4, sh=0.45)                  # the long rifling bench
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.025, 0.60, x + 0.025, 0.98), '#4a2c16', bv=0.006, gl=0.3, sh=0.3)
    gy = 0.44
    S(cv, ring(0.10, gy, 0.07, 0.07, mw(0.022, 0.009)), '#4a4e56', bv=0.006, gl=0.7, sh=0.4)                          # the handle wheel
    for a in (0, 60, 120):
        t = math.radians(a)
        thin(cv, line([(0.10 - math.cos(t) * 0.07, gy - math.sin(t) * 0.07), (0.10 + math.cos(t) * 0.07, gy + math.sin(t) * 0.07)], mw(0.01, 0.004)), '#4a4e56', sh=0.1)
    rod = rect(0.12, gy - 0.025, 0.52, gy + 0.025)                                                                     # the spiral guide rod
    S(cv, rod, vgrad('#d8b870', '#8a6a2a', gy - 0.025, gy + 0.025), bv=0.008, gl=0.7, sh=0.4)
    cv.over('#5a3a10', lines([((x, gy - 0.025), (x + 0.025, gy + 0.025)) for x in np.arange(0.12, 0.52, 0.025)], mw(0.008, 0.003)) * rod * 0.8)
    S(cv, rect(0.48, gy - 0.06, 0.54, 0.52), '#6a4020', bv=0.006, gl=0.3, sh=0.35)
    thin(cv, line([(0.54, gy), (0.62, gy)], mw(0.012, 0.005)), '#8a9098', sh=0.2)
    S(cv, rect(0.62, gy - 0.025, 0.96, gy + 0.025), hgrad('#c8ccd2', '#5a5e66', 0.62, 0.96), bv=0.008, gl=0.8, sh=0.4)    # the barrel
    for x in (0.66, 0.88):                                                                                             # clamps
        S(cv, rect(x - 0.02, gy - 0.05, x + 0.02, 0.52), '#3a3e44', bv=0.006, gl=0.6, sh=0.35)
        S(cv, rect(x - 0.035, gy - 0.065, x + 0.035, gy - 0.045), '#5a5e66', bv=0.004, gl=0.6, sh=0.2)
    D(cv, ell(0.96, gy, 0.008, 0.02), '#0a0a0c', depth=-1)
    cv.over('#c8c4b8', ells([(0.3 + 0.4 * cv.rng.random(), 0.62 + 0.3 * cv.rng.random(), 0.008, 0.003) for _ in range(30)]) * 0.5)


@building(ERA, 'country', tod='day', horizon=0.56)
def hz_burgesses_hall(cv):
    x0, x1, top, base = 0.04, 0.84, 0.48, 0.76                                                                      # the long low timber house
    S(cv, poly([(x0 - 0.03, top + 0.01), (x0 + 0.10, top - 0.26), (x1 - 0.04, top - 0.26), (x1 + 0.03, top + 0.01)]), vgrad('#9aa0a4', '#5a6064', top - 0.26, top), bv=0.01, gl=0.3, sh=0.35)
    cv.over('#4a4e52', lines([((x0, y), (x1, y)) for y in np.arange(top - 0.24, top, 0.03)], mw(0.006, 0.002)) * poly([(x0 - 0.03, top + 0.01), (x0 + 0.10, top - 0.26), (x1 - 0.04, top - 0.26), (x1 + 0.03, top + 0.01)]) * 0.5)
    cv.over('#4a4e52', lines([((x, y), (x, y + 0.03)) for j, y in enumerate(np.arange(top - 0.24, top, 0.03)) for x in np.arange(x0 + 0.02 * (j % 2), x1, 0.04)], mw(0.005, 0.002)) * poly([(x0 + 0.06, top - 0.0), (x0 + 0.10, top - 0.26), (x1 - 0.04, top - 0.26), (x1, top)]) * 0.4)
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#a8865a', '#6a4e30', top, base), bv=0.008, gl=0.2, sh=0.4)
    cv.over('#4a3420', lines([((x0, y), (x1, y)) for y in np.arange(top + 0.03, base, 0.035)], mw(0.007, 0.0025)) * wall * 0.6)
    S(cv, poly([(x1, top + 0.01), (x1 + 0.10, top - 0.04), (x1 + 0.10, base - 0.03), (x1, base)]), vgrad('#8a6a44', '#5a4026', top, base), bv=0.006, gl=0.2, sh=0.35)
    S(cv, poly([(x1 - 0.04, top - 0.26), (x1 + 0.03, top + 0.01), (x1 + 0.13, top - 0.04), (x1 + 0.06, top - 0.30)]), '#7a8084', bv=0.008, gl=0.3, sh=0.3)
    D(cv, rect(0.36, top + 0.06, 0.46, base), '#1e140c', depth=-1)                                                       # the open door
    cv.add('#ffd890', blur(rect(0.37, top + 0.08, 0.45, base), 0.01) * 0.25)
    for x in (0.14, 0.62):
        D(cv, rect(x, top + 0.07, x + 0.07, top + 0.15), '#2a2a30', depth=-1)
    cv.over(vgrad('#7aa850', '#4a7a30', 0.76, 1.0), band(0.76, 1.02))
    S(cv, rect(0.24, 0.80, 0.66, 0.84), '#7a5232', bv=0.006, gl=0.3, sh=0.4)                                               # the table and the ballot box
    for x in (0.28, 0.62):
        S(cv, rect(x - 0.012, 0.84, x + 0.012, 0.98), '#5a3a22', bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(0.36, 0.66, 0.54, 0.80), vgrad('#8a5a30', '#5a3418', 0.66, 0.8), bv=0.01, gl=0.4, sh=0.4)
    D(cv, rect(0.40, 0.675, 0.50, 0.69), '#1a0e06', depth=-1)
    D(cv, union(rect(0.36, 0.72, 0.54, 0.735), rect(0.44, 0.71, 0.46, 0.75)), '#4a4e56')


@building(ERA, 'town', tod='day', horizon=0.70)
def hz_hustings(cv):
    x0, x1, top, base = 0.10, 0.90, 0.36, 0.86                                                                        # the open timber scaffold
    for x in (x0, 0.37, 0.63, x1):
        S(cv, rect(x - 0.018, top - 0.12, x + 0.018, base), '#8a6238', bv=0.006, gl=0.3, sh=0.35)
    thin(cv, union(line([(x0, base - 0.02), (0.37, top + 0.04)], mw(0.016, 0.006)), line([(0.37, base - 0.02), (x0, top + 0.04)], mw(0.016, 0.006)),
                   line([(0.63, base - 0.02), (x1, top + 0.04)], mw(0.016, 0.006)), line([(x1, base - 0.02), (0.63, top + 0.04)], mw(0.016, 0.006))), '#7a5430', sh=0.3)
    S(cv, rect(x0 - 0.04, top, x1 + 0.04, top + 0.045), vgrad('#a87a48', '#6a4a2a', top, top + 0.045), bv=0.006, gl=0.4, sh=0.4)   # the platform
    thin(cv, line([(x0 - 0.04, top - 0.10), (x1 + 0.04, top - 0.10)], mw(0.016, 0.006)), '#8a6238', sh=0.3)
    for (a, b, c) in ((x0 - 0.04, 0.37, '#2a5ab8'), (0.37, 0.63, '#e8862a'), (0.63, x1 + 0.04, '#2a5ab8')):           # swags of ribbon
        S(cv, arc((a + b) / 2, top + 0.045, (b - a) / 2, 0.08, 0, 180, mw(0.03, 0.012)), c, bv=0.008, gl=0.4, sh=0.3)
    for (x, c1, c2) in ((0.22, '#2a5ab8', '#f4f0e6'), (0.50, '#e8862a', '#f4f0e6'), (0.78, '#2a5ab8', '#e8862a')):     # banners hanging from the rail
        m = poly([(x - 0.06, top - 0.10), (x + 0.06, top - 0.10), (x + 0.06, top - 0.30 + 0.32), (x, top + 0.00 - 0.02), (x - 0.06, top + 0.02)])
        m = poly([(x - 0.055, top - 0.10), (x + 0.055, top - 0.10), (x + 0.055, top - 0.01), (x, top - 0.04), (x - 0.055, top - 0.01)])
        S(cv, m, c1, bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(x - 0.015, top - 0.10, x + 0.015, top - 0.03), c2)
    st = poly([(0.66, base), (0.76, base), (0.98, top + 0.05), (0.92, top + 0.05)])                                     # steps up to the platform
    S(cv, st, '#9a7044', bv=0.004, gl=0.3, sh=0.35)
    cv.over('#5a3a1e', lines([((0.66 + 0.26 * t, base - (base - top - 0.05) * t), (0.76 + 0.22 * t, base - (base - top - 0.05) * t)) for t in np.linspace(0.05, 0.95, 9)], mw(0.008, 0.003)) * 0.7)
    S(cv, rect(0.16, 0.80, 0.50, 0.84), '#6a4428', bv=0.006, gl=0.3, sh=0.4)                                            # the poll table and the poll book
    for x in (0.19, 0.47):
        S(cv, rect(x - 0.01, 0.84, x + 0.01, 0.96), '#4a2c16', bv=0.004, gl=0.3, sh=0.3)
    S(cv, poly([(0.22, 0.80), (0.44, 0.80), (0.46, 0.76), (0.33, 0.77), (0.20, 0.76)]), '#f4ecd8', bv=0.004, gl=0.3, sh=0.3)
    S(cv, rect(0.22, 0.795, 0.44, 0.81), '#6a2a1a', bv=0.003, gl=0.3, sh=0.2)
    cv.over('#4a3a2a', lines([((0.23 + 0.11 * k, 0.775 - 0.003 * k), (0.31 + 0.11 * k, 0.775 - 0.003 * k)) for k in (0, 1)], mw(0.006, 0.002)) * 0.6)


@building(ERA, 'town', tod='day', horizon=0.82, clouds=0.4)
def hz_building_society(cv):
    cv.over(vgrad('#9aa0a8', '#c8ccd0', 0.0, 0.82), band(-1, 0.80))
    for i, x in enumerate((0.13, 0.35, 0.57)):                                                                       # the new terrace
        b = house(cv, x, 0.86, 0.22, 0.48, wall='#b05a3c', roof='gable', roofc='#5a5e66', rh=0.08, windows='rows', winc='#2a2a34', door=True, courses='brick', trim='#e8e0cc', eaves=0.0)
        D(cv, ell(x, 0.86 - 0.12, 0.035, 0.02) * band(-9, 0.86 - 0.12), '#d8d0c0')
        chimney(cv, x + 0.09, 0.86 - 0.48 - 0.04, h=0.08, w=0.04, col='#8a4a32', smoke=(i == 1))
    x = 0.82                                                                                                         # the corner tavern
    house(cv, x, 0.86, 0.26, 0.42, wall='#c8b48a', roof='hip', roofc='#5a5e66', windows='rows', winc='#2a2a34', door=True, courses='brick', trim='#e8e0cc')
    thin(cv, line([(x - 0.13, 0.52), (x - 0.24, 0.52)], mw(0.014, 0.005)), '#2a2a2e', sh=0.2)
    S(cv, rect(x - 0.27, 0.54, x - 0.11, 0.72), '#6a1a1a', bv=0.008, gl=0.3, sh=0.45)                                   # the sign of the golden cross (a cross pattee)
    D(cv, rect(x - 0.26, 0.55, x - 0.12, 0.71), '#2a1a14')
    gx, gy, r = x - 0.19, 0.63, 0.062
    S(cv, union(*[rot(poly([(gx, gy), (gx - r * 0.55, gy - r), (gx + r * 0.55, gy - r)]), a, gx, gy) for a in (0, 90, 180, 270)]), '#f0c040', bv=0.006, gl=0.8, sh=0.1)
    cv.over(vgrad('#8a8274', '#5a544a', 0.86, 1.0), band(0.86, 1.02))
    cv.over('#4a443a', lines([((XL, 0.92), (XR, 0.92))], mw(0.006, 0.002)) * 0.6)


# ===================================================================================== World and National Wonders
def round_tower(cv, cx, base, rx, h, cut=None, rng=None):
    """The Round Tower: a thick brick drum, windows climbing with the ramp inside, a railed platform and the
    observatory's dome on top. cut = (x0, x1, y0, y1): a cutaway showing the spiral ramp."""
    top = base - h
    ry = rx * 0.16
    body = union(rect(cx - rx, top, cx + rx, base), ell(cx, base, rx, ry) * band(base, 9))
    S(cv, body, hgrad('#d8784e', '#6a2818', cx - rx, cx + rx), bv=rx * 0.15, gl=0.3, sh=0.4)
    courses(cv, body, top, base + ry, mw(0.014, 0.008), '#4a1a10', a=0.35, x0=cx - rx, x1=cx + rx)
    cv.over('#3a1408', blur(rect(cx + rx * 0.4, top, cx + rx * 1.2, base + ry), rx * 0.3) * body * 0.4)
    for k in range(9):                                                         # windows following the ramp round the drum
        th = math.radians(-60 + (k * 47) % 140)
        x = cx + rx * math.sin(th) * 0.85
        y = base - h * (0.08 + 0.10 * k)
        if y < top + 0.04:
            continue
        w = rx * 0.14 * math.cos(th)
        if w > 0.004:
            D(cv, rarch(x, y - w * 1.4, w * 2, y + w * 0.8), '#2a2a34', depth=-1)
            D(cv, rect(x - w * 1.3, y + w * 0.8, x + w * 1.3, y + w * 1.1), '#e8dcc8')
    S(cv, ell(cx, top, rx, ry), '#a85030', bv=0.006, gl=0.2, sh=0.2)
    rail = rect(cx - rx * 1.02, top - rx * 0.16, cx + rx * 1.02, top - rx * 0.13)
    S(cv, rail, '#2a2a2e', bv=0.003, gl=0.5, sh=0.2)
    cv.over('#2a2a2e', lines([((x, top - rx * 0.15), (x, top + 0.004)) for x in np.linspace(cx - rx, cx + rx, 14)], mw(0.006, 0.0025)))
    ox, ow = cx - rx * 0.10, rx * 0.40                                         # the observatory with its copper-green dome
    S(cv, rect(ox - ow / 2, top - rx * 0.42, ox + ow / 2, top), vgrad('#e8dcc8', '#a89a84', top - rx * 0.42, top), bv=0.006, gl=0.3, sh=0.35)
    D(cv, union(*[rect(ox + k * ow * 0.28 - ow * 0.06, top - rx * 0.33, ox + k * ow * 0.28 + ow * 0.06, top - rx * 0.12) for k in (-1, 0, 1)]), '#3a4a5a', depth=-1)
    S(cv, ell(ox, top - rx * 0.42, ow * 0.62, ow * 0.55) * band(-9, top - rx * 0.42), rgrad(ox - ow * 0.2, top - rx * 0.6, ow, '#a8e0c0', '#2a7a60'), bv=ow * 0.15, gl=0.6, sh=0.3)
    thin(cv, line([(ox, top - rx * 0.42 - ow * 0.55), (ox, top - rx * 0.42 - ow * 0.80)], mw(0.008, 0.003)), '#2a7a60', sh=0.1)
    if cut:
        x0, x1, y0, y1 = cut
        cm = rect(x0, y0, x1, y1) * body
        cv.over(vgrad('#4a2a20', '#2a1810', y0, y1), cm)
        pitch = (y1 - y0) / 3.0
        ramps = []
        for k in range(5):
            yy = y0 + pitch * k
            ramps.append(poly([(x0, yy + pitch * 0.35), (x1, yy), (x1, yy + pitch * 0.18), (x0, yy + pitch * 0.53)]))
        S(cv, union(*ramps) * cm, vgrad('#e8d8c0', '#b8a488', y0, y1), bv=0.004, gl=0.3, sh=0.4)
        S(cv, rect(cx - rx * 0.12, y0, cx + rx * 0.12, y1) * cm, vgrad('#c8b498', '#8a7a64', y0, y1), bv=0.006, gl=0.3, sh=0.4)   # the hollow core
        S(cv, rect(x0 - 0.008, y0, x0 + 0.004, y1) * body, '#b8603e', bv=0.003, gl=0.3, sh=0.3)
        return cut


def _rund_splash(cv):
    pass


@wonder(ERA, 'town', tod='day', horizon=0.80, ground='#8a8478', people='none', clouds=0.35, splash=_rund_splash)
def hz_rundetaarn(cv):
    cv.over(vgrad('#8ab0d8', '#e8eef4', 0.0, 0.80), band(-1, 0.80))
    cv.over(vgrad('#a8a090', '#7a7468', 0.84, 1.0), band(0.84, 1.02))
    rng = cv.rng
    if ICON:
        for (x0, x1, h, c) in ((-0.05, 0.22, 0.20, '#c8a888'), (0.78, 1.05, 0.24, '#b8a08a')):
            S(cv, rect(x0, 0.86 - h, x1, 0.86), c, bv=0.006, gl=0.2, sh=0.3)
            S(cv, poly([(x0 - 0.01, 0.86 - h), ((x0 + x1) / 2, 0.86 - h - 0.10), (x1 + 0.01, 0.86 - h)]), '#8a3a2a', bv=0.006, gl=0.2, sh=0.3)
        round_tower(cv, 0.50, 0.90, 0.25, 0.62)
    else:
        x = XL
        while x < XR:                                                      # Copenhagen's roofs
            w = 0.06 + 0.06 * rng.random()
            h = 0.10 + 0.08 * rng.random()
            if not (0.05 < x < 0.95):
                S(cv, rect(x, 0.84 - h, x + w, 0.84), mix('#e8d8c0', '#c8a888', rng.random()), bv=0.004, gl=0.2, sh=0.3)
                S(cv, poly([(x - 0.005, 0.84 - h), (x + w / 2, 0.84 - h - 0.06), (x + w + 0.005, 0.84 - h)]), mix('#8a3a2a', '#5a6a6a', rng.random()), bv=0.004, gl=0.2, sh=0.3)
                D(cv, union(*[rect(xx, 0.84 - h + 0.03, xx + 0.012, 0.84 - h + 0.05) for xx in np.arange(x + 0.012, x + w - 0.01, 0.025)]), '#2a2a34', depth=-1)
            x += w
        S(cv, rect(0.60, 0.30, 1.04, 0.86), hgrad('#d8784e', '#8a3a24', 0.6, 1.04), bv=0.01, gl=0.2, sh=0.35)     # Trinitatis Church joined to its side
        S(cv, poly([(0.58, 0.31), (0.66, 0.14), (1.06, 0.14), (1.06, 0.31)]), vgrad('#7aa890', '#3a6a58', 0.14, 0.31), bv=0.01, gl=0.3, sh=0.3)
        D(cv, union(*[rarch(x, 0.46, 0.06, 0.70) for x in (0.74, 0.86, 0.98)]), '#4a5a7a', depth=-1)
        round_tower(cv, 0.40, 0.88, 0.26, 0.66, cut=(0.16, 0.36, 0.34, 0.84))
        A = horse(cv, 0.25, 0.70, 0.10, d=1, col='#f0ece4', legs='walk', head='high', bridle=None)       # a rider climbing the ramp
        sx, sy = A['back']
        figure(cv, sx, sy + 0.066 * 0.40, 0.066, d=1, pose='ride', coat='#2a4a8a', legs='#2a2a2e', skin=SKINS[1], hat='tricorn')
        for (x, d, c) in ((-0.16, 1, '#2a3a6a'), (-0.08, 1, '#8a3a2a'), (1.14, -1, '#3a5a3a')):
            figure(cv, x, 0.96, 0.17, d=d, pose='walk', coat=c, legs='#2a2a2e', skin=SKINS[1], hat='tricorn')


def hall_room(cv, wall='#6a4428', floor='#5a3a22', fy=0.74):
    cv.over(vgrad(lighten(wall, 0.1), darken(wall, 0.15), 0.0, fy), band(-1, fy))
    cv.over(darken(wall, 0.3), lines([((x, 0.0), (x, fy)) for x in np.arange(XL, XR, 0.12)], mw(0.008, 0.003)) * 0.5)
    cv.over(vgrad(lighten(floor, 0.05), darken(floor, 0.3), fy, 1.0), band(fy, 1.02))


def plan_table(cv, x0, x1, y0, y1, legs=True):
    """A long table under a fortification plan: a bastioned star drawn in ink on a large sheet."""
    S(cv, rect(x0, y0, x1, y1), vgrad('#8a5a30', '#5a3418', y0, y1), bv=0.008, gl=0.4, sh=0.45)
    if legs:
        for x in (x0 + 0.03, x1 - 0.03):
            S(cv, rect(x - 0.015, y1, x + 0.015, y1 + 0.16), '#4a2a14', bv=0.006, gl=0.3, sh=0.3)
    px0, px1 = x0 + (x1 - x0) * 0.12, x1 - (x1 - x0) * 0.12
    sheet = poly([(px0, y0 + 0.004), (px1, y0 + 0.004), (px1 + 0.02, y1 - 0.006), (px0 - 0.02, y1 - 0.006)])
    S(cv, sheet, '#f2e8cc', bv=0.004, gl=0.2, sh=0.3)
    cx, cy = (px0 + px1) / 2, (y0 + y1) / 2
    r = (y1 - y0) * 0.38
    pts = []
    for k in range(10):
        a = math.radians(-90 + 36 * k)
        rr = r * (1.0 if k % 2 == 0 else 0.62)
        pts.append((cx + math.cos(a) * rr * 2.2, cy + math.sin(a) * rr))
    cv.over('#2a2a4a', union(*[line([pts[i], pts[(i + 1) % 10]], mw(0.008, 0.003)) for i in range(10)]) * 0.85)


def _war_splash(cv):
    rng = cv.rng
    for x in np.arange(-0.22, -0.02, 0.035):                                   # pikes and muskets racked on the wall
        thin(cv, line([(x, 0.70), (x + 0.01, 0.06)], 0.006), '#6a4a2a', sh=0.2)
        S(cv, poly([(x + 0.006, 0.08), (x + 0.012, 0.03), (x + 0.018, 0.08)]), '#c8ccd2', bv=0.002, gl=0.7, sh=0.1)
    for x in np.arange(1.04, 1.22, 0.03):
        S(cv, taper([(x, 0.70), (x + 0.004, 0.36)], 0.012, 0.006), '#7a4a24', bv=0.003, gl=0.4, sh=0.2)
    S(cv, rect(-0.24, 0.70, -0.02, 0.72), '#4a2a14', bv=0.003, sh=0.3)
    for (x, d, c) in ((-0.14, 1, '#c8ccd2'), (1.10, -1, '#c8ccd2'), (1.20, -1, '#a8acb4')):
        person(cv, x, 0.98, 0.32, d=d, pose='stand', coat='#6a4a2a', legs='#3a2a1e', skin=SKINS[1], head='morion', headc=c, armour=c)


@wonder(ERA, 'interior', people='none', horizon=0.74, national=True, splash=_war_splash)
def hz_war_school(cv):
    hall_room(cv)
    wins = (0.50,) if ICON else (0.15, 0.50, 0.85)
    for x in wins:                                                                # tall windows onto the drill square
        win = rarch(x, 0.16, 0.20 if ICON else 0.18, 0.52)
        D(cv, win, vgrad('#b8d0e4', '#d8e4c8', 0.06, 0.52), depth=-1)
        cv.over('#9ab070', win * band(0.40, 0.53))
        if not ICON:
            for k in range(5):
                person(cv, x - 0.06 + 0.03 * k, 0.48, 0.05, d=1, pose='shoulder', coat='#8a3a2a', legs='#2a2a30', head='morion', weapon_='pike')
        cv.over('#5a3a22', lines([((x, 0.06), (x, 0.52)), ((x - 0.10, 0.30), (x + 0.10, 0.30))], mw(0.012, 0.004)) * win)
    if ICON:
        S(cv, poly([(0.08, 0.02), (0.26, 0.02), (0.26, 0.40), (0.17, 0.34), (0.08, 0.40)]), vgrad('#f09a2a', '#c86a10', 0.0, 0.4), bv=0.008, gl=0.3, sh=0.4)   # an orange banner
    else:
        for x in (0.32, 0.68):
            S(cv, poly([(x - 0.07, 0.02), (x + 0.07, 0.02), (x + 0.07, 0.36), (x, 0.31), (x - 0.07, 0.36)]), vgrad('#f09a2a', '#c86a10', 0.0, 0.36), bv=0.008, gl=0.3, sh=0.4)
    plan_table(cv, 0.06 if ICON else -0.04, 0.94 if ICON else 1.04, 0.70, 0.82)
    s = 0.44 if ICON else 0.36
    figure(cv, 0.24, 0.72, s, d=1, pose='point', coat='#1e1e22', robe='#1e1e22', skin=SKINS[1], hat='hair', hatc='#8a8a86')   # the tutor in his gown
    P = person(cv, 0.76, 0.72, s, d=-1, pose='stand', coat='#6a4a2a', legs='#3a2a1e', skin=SKINS[1], head='morion', headc='#c8ccd2', armour='#c8ccd2')
    if not ICON:
        for (x, d) in ((0.42, 1), (0.58, -1)):
            person(cv, x, 0.70, s * 0.9, d=d, pose='stand', coat='#4a3a2a', legs='#3a2a1e', skin=SKINS[2], head='hair', armour='#b8bcc4')
    plan_table(cv, 0.06 if ICON else -0.04, 0.94 if ICON else 1.04, 0.70, 0.82, legs=False)


def tiny_people(cv, m, x0, x1, y0, y1, q, rng):
    """Fill mask m with rows of tiny figures seen from behind (the body of the Leviathan): heads and shoulders."""
    heads, bodies = [], []
    j = 0
    for y in np.arange(y0, y1, q * 1.15):
        for x in np.arange(x0 + (q * 0.5 if j % 2 else 0), x1, q * 0.9):
            heads.append((x, y, q * 0.22, q * 0.24))
            bodies.append((x, y + q * 0.45, q * 0.38, q * 0.30))
        j += 1
    cv.over('#2a2420', ells(bodies) * m * 0.75)
    cv.over('#e8dcc0', ells(heads) * m * 0.85)


def leviathan(cv, cx, base, s, rng):
    """The crowned giant of the frontispiece, from the waist up, rising behind the hills: sword in the right hand,
    crosier in the left, his torso and arms made of tiny people."""
    hx, hy = cx, base - s * 0.80
    torso = union(poly([(cx - s * 0.30, base), (cx - s * 0.26, base - s * 0.55), (cx - s * 0.16, base - s * 0.66), (cx + s * 0.16, base - s * 0.66), (cx + s * 0.26, base - s * 0.55), (cx + s * 0.30, base)]),
                  ell(cx, base - s * 0.62, s * 0.22, s * 0.07))
    armR = taper([(cx - s * 0.22, base - s * 0.58), (cx - s * 0.40, base - s * 0.40), (cx - s * 0.46, base - s * 0.62), (cx - s * 0.50, base - s * 0.80)], s * 0.13, s * 0.09)
    armL = taper([(cx + s * 0.22, base - s * 0.58), (cx + s * 0.40, base - s * 0.40), (cx + s * 0.48, base - s * 0.50)], s * 0.13, s * 0.09)
    body = union(torso, armR, armL)
    sx = cx - s * 0.50                                                         # the sword, upright
    S(cv, poly([(sx - s * 0.018, base - s * 0.84), (sx, base - s * 1.18), (sx + s * 0.018, base - s * 0.84)]), hgrad('#f4f6f8', '#8a9098', sx - 0.02, sx + 0.02), bv=s * 0.006, gl=0.8, sh=0.3)
    S(cv, rect(sx - s * 0.06, base - s * 0.85, sx + s * 0.06, base - s * 0.83), '#d8b04a', bv=s * 0.004, gl=0.7, sh=0.2)
    S(cv, rect(sx - s * 0.012, base - s * 0.83, sx + s * 0.012, base - s * 0.76), '#5a3a22', bv=s * 0.004, gl=0.3, sh=0.2)
    kx = cx + s * 0.50                                                         # the crosier
    thin(cv, line([(kx, base - s * 0.10), (kx, base - s * 0.98)], mw(0.014, s * 0.016)), '#b88a3a', sh=0.3)
    S(cv, arc(kx - s * 0.05, base - s * 0.98, s * 0.05, s * 0.06, 180, 360 + 90, mw(0.014, s * 0.016)), '#d8a840', bv=0.004, gl=0.7, sh=0.2)
    S(cv, body, vgrad('#6a6258', '#3a342e', base - s * 0.7, base), bv=s * 0.04, gl=0.2, sh=0.4)
    tiny_people(cv, body, cx - s * 0.6, cx + s * 0.6, base - s * 0.68, base, mw(max(0.022, s * 0.045), s * 0.03), rng)
    for (x, y) in ((cx - s * 0.50, base - s * 0.80), (cx + s * 0.49, base - s * 0.51)):
        S(cv, ell(x, y, s * 0.045, s * 0.045), '#d8b088', bv=s * 0.012, gl=0.2, sh=0.2)
    S(cv, rrect(hx - s * 0.135, hy - s * 0.14, hx + s * 0.135, hy + s * 0.16, s * 0.11), '#4a3424', bv=s * 0.03, gl=0.3, sh=0.3)   # long hair to the shoulders
    S(cv, ell(hx, hy, s * 0.095, s * 0.125), '#e8c098', bv=s * 0.03, gl=0.3, sh=0.1)                                            # the face
    S(cv, ell(hx, hy + s * 0.085, s * 0.065, s * 0.05) * band(hy + s * 0.055, 9), '#4a3424', bv=s * 0.015, gl=0.3, sh=0)           # a short beard
    S(cv, union(ell(hx - s * 0.03, hy + s * 0.05, s * 0.035, s * 0.012), ell(hx + s * 0.03, hy + s * 0.05, s * 0.035, s * 0.012)), '#4a3424', bv=s * 0.006, gl=0.2, sh=0)
    cv.over('#2a1a10', union(ell(hx - s * 0.035, hy - s * 0.02, s * 0.012, s * 0.008), ell(hx + s * 0.035, hy - s * 0.02, s * 0.012, s * 0.008)))
    crown(cv, hx, hy - s * 0.15, s * 0.16, col=GOLD, gem='#a8182a')


def _leviathan_splash(cv):
    """The title page in its architectural frame below: side panels of emblems, a blank draped tablet."""
    S(cv, rect(-0.25, 0.70, 1.25, 1.02), vgrad('#efe4c8', '#d8c8a0', 0.7, 1.0), bv=0.004, gl=0.2, sh=0.4)
    for x0 in (-0.22, 0.98):
        S(cv, rect(x0, 0.72, x0 + 0.24, 1.0), '#e8dcc0', bv=0.004, gl=0.2, sh=0.3)
        for j, (y, kind) in enumerate(((0.76, 0), (0.84, 1), (0.92, 2))):
            D(cv, rect(x0 + 0.02, y - 0.03, x0 + 0.22, y + 0.03), '#d8c8a0')
            ix = x0 + 0.12
            if kind == 0:
                S(cv, union(rect(ix - 0.04, y - 0.01, ix + 0.04, y + 0.025), rect(ix - 0.045, y - 0.025, ix - 0.03, y), rect(ix + 0.03, y - 0.025, ix + 0.045, y)), '#5a5048', bv=0.003, gl=0.2, sh=0.2)
            elif kind == 1:
                crown(cv, ix, y, 0.04, col='#b8902a', gem='#a8182a')
            else:
                S(cv, taper([(ix - 0.05, y + 0.015), (ix + 0.05, y - 0.01)], 0.022, 0.016), '#3a3632', bv=0.003, gl=0.5, sh=0.2)
    S(cv, rect(0.26, 0.74, 0.74, 0.98), vgrad('#f4ecd8', '#e0d4b8', 0.74, 0.98), bv=0.004, gl=0.2, sh=0.35)
    S(cv, poly([(0.24, 0.72), (0.76, 0.72), (0.70, 0.80), (0.60, 0.76), (0.50, 0.81), (0.40, 0.76), (0.30, 0.80)]), '#a8283a', bv=0.006, gl=0.3, sh=0.3)
    for x in (0.24, 0.76):
        S(cv, rect(x - 0.02, 0.72, x + 0.02, 1.0), '#d8c8a0', bv=0.006, gl=0.3, sh=0.3)


@wonder(ERA, 'parchment', people='none')
def hz_leviathan(cv):
    # After the title page of 1651: the giant whose body is made of his subjects rises behind the hills, sword and crosier in his hands, a town at his feet.
    st = dict(light=(-0.58, -0.58, 0.57), key='#ffefcc', sky='#b9c6cc', low='#b98a54', kk=1.0)
    skin, gd = '#ecc09a', '#d9a63c'

    def giant(cx, y0, s, e, seed=4, head=1.0):
        """(cx, y0) = between his eyes, s = size, e = size of the little people, head = size of the head"""
        r = np.random.default_rng(seed)
        P = lambda a, b, c=0.0, q=0.0: (cx + a * s, y0 + b * s, c * s, q * s)
        J = lambda cl, pts, k=0.0, col=None, n=5, flat=1.0, mt=None: cl.limb([P(*p) for p in pts], k * s, col, n, flat, mt)
        box = (cx - 0.60 * s, y0 - 0.02 * s, cx + 0.60 * s, y0 + 0.62 * s)
        cl = Clay(*box, col='#4a3a30')
        cl.ell(*P(0, 0.355, 0)[:3], 0.200 * s, 0.300 * s, 0.150 * s)
        cl.ell(*P(0, 0.540, 0)[:3], 0.172 * s, 0.230 * s, 0.165 * s, k=0.06 * s)
        J(cl, [(-0.215, 0.225, 0.00, 0.074), (-0.10, 0.152, 0.02, 0.078), (0.10, 0.152, 0.02, 0.078), (0.215, 0.225, 0.00, 0.074)], 0.05)
        for g in (-1, 1):
            J(cl, [(g * 0.215, 0.232, 0.00, 0.076), (g * 0.320, 0.330, 0.02, 0.070), (g * 0.415, 0.385, 0.06, 0.062)], 0.04)
            J(cl, [(g * 0.415, 0.385, 0.06, 0.062), (g * 0.468, 0.322, 0.10, 0.054), (g * 0.500, 0.262, 0.12, 0.043)], 0.03)
            cl.push(*P(g * 0.085, 0.275)[:2], 0.075 * s, 0.060 * s, 0.020 * s)
        # the round form of chest and arms, kept as a light that lies over all the little people
        zb = cl.z.copy()
        on = zb > -5
        zs = LT.gauss(np.where(on, zb, -0.06 * s).astype(np.float32), 0.012 * s * PT.U)
        gy, gx = np.gradient(zs * PT.U)
        lam = np.clip((0.58 * gx + 0.52 * gy + 0.62) / np.sqrt(1 + gx * gx + gy * gy), 0, 1)
        coats = ('#6e4a34', '#3f4f6c', '#8a6a3a', '#7a3030', '#5a6240', '#6a6258', '#a4824c', '#46403c', '#365a5c', '#94563a')
        dx, dy = 0.0235 * e, 0.0225 * e
        rows = int((box[3] - box[1]) / dy) + 1
        for j in range(rows):                                                                         # seen from behind, all looking up to the head
            y = box[1] + j * dy
            for i in range(int((box[2] - box[0]) / dx) + 1):
                x = box[0] + (i + 0.5 * (j % 2)) * dx + (r.random() - 0.5) * 0.22 * dx
                yy = y + (r.random() - 0.5) * 0.24 * dy
                ii, jj = int((yy + 0.0125 * e) * PT.U) - cl.i, int(PT.X0 + x * PT.U) - cl.j
                if not (0 <= ii < zb.shape[0] and 0 <= jj < zb.shape[1]) or zb[ii, jj] < -5:
                    continue
                z = float(zb[ii, jj]) + 0.0002 * j + 0.002 * e
                c = mix(coats[int(r.integers(len(coats)))], '#c8a878', 0.16 + 0.22 * r.random())
                cl.ell(x, yy + 0.0135 * e, z - 0.0020 * e, 0.0098 * e, 0.0150 * e, 0.0085 * e, col=c)
                for g in (-1, 1):
                    cl.ell(x + g * 0.0092 * e, yy + 0.0135 * e, z - 0.0020 * e, 0.0036 * e, 0.0100 * e, 0.0060 * e, ang=-6 * g, k=0.001 * e, col=darken(c, 0.12))
                k_ = r.random()
                if k_ < 0.72:
                    cl.ell(x, yy + 0.0046 * e, z + 0.0032 * e, 0.0072 * e, 0.0030 * e, 0.0040 * e, col='#dccfb2')                  # collar
                h_ = ('#3a2a1e', '#6a4a2c', '#8a7a64', '#a07a44', '#241a14')[int(r.integers(5))]
                cl.ell(x, yy - 0.0022 * e, z + 0.0050 * e, 0.0062 * e, 0.0074 * e, 0.0064 * e, col=h_)
                if k_ < 0.42:                                                                          # a broad hat
                    hc = ('#2c2622', '#4a3a2c', '#5e5648')[int(r.integers(3))]
                    cl.ell(x, yy - 0.0058 * e, z + 0.0068 * e, 0.0106 * e, 0.0034 * e, 0.0060 * e, col=hc)
                    cl.ell(x, yy - 0.0094 * e, z + 0.0062 * e, 0.0060 * e, 0.0052 * e, 0.0056 * e, col=hc)
                elif k_ > 0.88:                                                                        # a white bonnet
                    cl.ell(x, yy - 0.0030 * e, z + 0.0058 * e, 0.0066 * e, 0.0074 * e, 0.0060 * e, col='#d4c8ae')
                    cl.ell(x, yy + 0.0020 * e, z + 0.0070 * e, 0.0070 * e, 0.0022 * e, 0.0050 * e, col='#b8a888')
        f = np.where(on, 0.52 + 1.25 * lam, 1.0).astype(np.float32)
        cl.c *= f[..., None]
        cl.fire(cv, line=0.45, reach=0.05, ao=0.70, **st)
        # sword and crosier, held by real hands
        cl = Clay(cx - 0.72 * s, y0 - 0.20 * s, cx + 0.72 * s, y0 + 0.42 * s)
        hx, hy = -0.510, 0.205
        top = -0.122

        def blade(X_, Y_):
            a, b = (X_ - cx) / s, (Y_ - y0) / s
            w = 0.0125 * np.clip((b - top) / 0.045, 0, 1) ** 0.8
            u = np.abs(a - hx - 0.02 * (hy - b)) / np.maximum(w, 1e-5)
            return np.where((u < 1) & (b > top) & (b < hy), s * (0.05 + 0.011 * (1 - u) - 0.0035 * np.exp(-(u / 0.22) ** 2) * (b > top + 0.06)), -9.0)
        cl.field(*P(hx - 0.03, top)[:2], *P(hx + 0.03, hy)[:2], blade, 0, '#b4bfcc', 1.0)
        J(cl, [(hx - 0.058, hy - 0.046, 0.060, 0.0085), (hx, hy - 0.040, 0.070, 0.0095), (hx + 0.058, hy - 0.046, 0.060, 0.0085)], 0, gd, 4, mt=1.0)
        for g in (-1, 1):
            cl.ell(*P(hx + g * 0.062, hy - 0.047, 0.060)[:3], 0.0125 * s, col=gd, mt=1.0)
        J(cl, [(hx, hy - 0.03, 0.055, 0.0100), (hx - 0.002, hy + 0.045, 0.055, 0.0100)], 0, '#5a2a20')
        cl.ell(*P(hx - 0.002, hy + 0.054, 0.055)[:3], 0.0155 * s, col=gd, mt=1.0)
        kx, ky = 0.510, 0.205
        J(cl, [(kx + 0.012, 0.400, 0.045, 0.0088), (kx, 0.205, 0.055, 0.0088), (kx - 0.006, 0.05, 0.055, 0.0088), (kx - 0.008, -0.010, 0.055, 0.0088)], 0, gd, 4, mt=0.9)
        for (b, q) in ((-0.005, 0.0185), (0.017, 0.0125), (-0.027, 0.0125)):
            cl.ell(*P(kx - 0.008, b, 0.055)[:3], q * s, 0.75 * q * s, q * s, col=gd, mt=0.9)
        sp = []
        for i in range(34):                                                                            # the crook winds inwards
            t = i / 33.0
            a = math.radians(180 + 560 * t)
            q = 0.052 * (1 - 0.80 * t)
            sp.append((kx - 0.008 - 0.052 - 0.0 + 0.0 * t - q * math.cos(a) * 1.0, -0.070 + q * math.sin(a) * 1.0, 0.055 + 0.004 * t, 0.0100 - 0.0048 * t))
        J(cl, [(kx - 0.008, -0.025, 0.055, 0.0098)] + sp, 0.002, gd, 1, mt=0.9)
        for i in range(3, 20, 3):                                                                      # leaves on the crook
            a, b = sp[i][:2]
            n_ = math.hypot(a - (kx - 0.060), b + 0.070) or 1
            cl.ell(*P(a + 0.013 * (a - kx + 0.060) / n_, b + 0.013 * (b + 0.070) / n_, 0.055)[:3], 0.0058 * s, col=gd, mt=0.9)
        for (g, x_, y_) in ((-1, hx, hy), (1, kx, ky)):
            J(cl, [(x_ + g * 0.006 - g * 0.012, y_ + 0.075, 0.020, 0.030), (x_ + g * 0.008, y_ + 0.030, 0.030, 0.028)], 0, skin, mt=0.0)            # wrist
            J(cl, [(x_ - g * 0.044, y_ + 0.075, 0.035, 0.012), (x_ - g * 0.006, y_ + 0.084, 0.062, 0.015), (x_ + g * 0.036, y_ + 0.070, 0.035, 0.012)], 0, '#f2ead8', mt=0.0)   # cuff
            cl.ell(*P(x_ + g * 0.017, y_ + 0.004, 0.036)[:3], 0.024 * s, 0.038 * s, 0.022 * s, k=0.012 * s, col=skin, mt=0.0)
            for i in range(4):                                                                         # four fingers round the hilt, the thumb over them
                yy = y_ - 0.0255 + 0.0170 * i
                w = (0.0092, 0.0098, 0.0095, 0.0084)[i]
                J(cl, [(x_ + g * 0.032, yy + 0.002, 0.044, w), (x_ + g * 0.012, yy - 0.001, 0.066, w * 1.02), (x_ - g * 0.012, yy + 0.001, 0.064, w * 0.95), (x_ - g * 0.023, yy + 0.004, 0.050, w * 0.85)], 0.0015, skin, mt=0.0)
                cl.push(*P(x_ + g * 0.021, yy)[:2], 0.0035 * s, 0.010 * s, -0.0025 * s)
            J(cl, [(x_ - g * 0.024, y_ + 0.034, 0.044, 0.0125), (x_ - g * 0.027, y_ + 0.004, 0.066, 0.0112), (x_ - g * 0.010, y_ - 0.022, 0.078, 0.0100), (x_ + g * 0.004, y_ - 0.034, 0.076, 0.0080)], 0.003, skin, mt=0.0)
            cl.tint(*P(x_ - g * 0.000, y_ - 0.030)[:2], 0.0052 * s, 0.0045 * s, '#f4d8bc', 0.8)
        cl.fire(cv, gloss=0.14, line=0.55, **st)
        # the head: long hair, crown, a calm face that looks at us
        R_ = 0.069 * s * head
        hc = '#6a4328'
        cl = Clay(cx - 2.9 * R_, y0 - 2.9 * R_, cx + 2.9 * R_, y0 + 3.6 * R_, hc)
        H = lambda a, b, c=0.0: (cx + a * R_, y0 + b * R_, c * R_)
        cl.limb([H(0, 0.70, -0.5) + (0.55 * R_,), H(0, 0.95, -0.7) + (0.52 * R_,)], 0, darken(skin, 0.45))
        for g in (-1, 1):                                                                              # hair behind and beside the face
            cl.limb([H(g * 0.55, -0.85, -0.45) + (0.62 * R_,), H(g * 0.98, 0.10, -0.55) + (0.50 * R_,), H(g * 1.10, 1.10, -0.50) + (0.46 * R_,), H(g * 1.22, 1.95, -0.45) + (0.30 * R_,)], 0.05 * R_, darken(hc, 0.35))
        visage3(cl, cx, y0, R_, skin, 0.0, 'open', iris='#6a5030', brow='#5a3a22', long_=1.03, ears=False, smile=0.02, tone=0.62)
        cl.c[:] = np.where(((cl.Y < y0 - 0.86 * R_) & (cl.z > -5))[..., None], C(hc) * 0.8, cl.c)
        for g in (-1, 1):
            for i in range(17):
                t = i / 16.0
                w = 0.105 + 0.03 * r.random()
                x1, x2, x3 = 0.80 + 0.42 * t, 0.92 + 0.50 * t, 0.86 + 0.78 * t
                tip = 1.75 + 0.60 * math.sin(math.pi * (0.25 + 0.6 * t)) + 0.22 * r.random()
                strand3(cl, [H(g * 0.06 * (1 + t), -1.10 - 0.20 * t, 0.70 - 0.45 * t), H(g * (0.50 + 0.36 * t), -0.82 - 0.16 * t, 0.62 - 0.52 * t), H(g * x1, -0.10, 0.30 - 0.55 * t), H(g * x2, 0.75, 0.18 - 0.45 * t), H(g * x3, tip, 0.05 - 0.40 * t)],
                        w * R_, mix(hc, ('#9a6a3a', '#3e2616')[int(r.integers(2))], 0.55 * r.random()), 0.0, 0.150 * R_, 1.9, 1.1 * t + g)
        for g in (-1, 1):                                                                              # moustache
            for i in range(6):
                t = i / 5.0
                strand3(cl, [H(g * 0.03, 0.600 + 0.055 * t, 1.02), H(g * 0.24, 0.625 + 0.085 * t, 0.98), H(g * (0.44 + 0.03 * t), 0.735 + 0.055 * t, 0.84), H(g * (0.56 - 0.02 * t), 0.660 + 0.10 * t, 0.74)], 0.040 * R_, mix(hc, '#9a6a3a', 0.4 * r.random()))
        for i in range(17):                                                                            # the short pointed beard
            t = i / 8.0 - 1.0
            strand3(cl, [H(0.25 * t, 1.00 + 0.02 * t * t, 0.78), H(0.24 * t, 1.18, 0.80 - 0.10 * t * t), H(0.08 * t, 1.62 - 0.24 * abs(t), 0.62)], 0.055 * R_, mix(hc, '#9a6a3a', 0.5 * r.random()), 0.0, 0.02 * R_, 1.0, 3 * t)
        cl.limb([H(0, 0.985, 0.86) + (0.05 * R_,), H(0, 1.06, 0.84) + (0.06 * R_,)], 0.02 * R_, hc)
        # the crown
        n = 15
        band_ = [H(1.07 * math.sin(a), -1.00 + 0.15 * math.cos(a), 0.98 * math.cos(a) - 0.05) + (0.115 * R_,) for a in np.linspace(-1.5, 1.5, n)]
        cl.limb([(a, b, c + 0.02 * R_, 0.115 * R_) for (a, b, c, _) in band_], 0, gd, 2, mt=0.9)
        cl.limb([(a, b - 0.13 * R_, c + 0.03 * R_, 0.045 * R_) for (a, b, c, _) in band_], 0, lighten(gd, 0.15), 2, mt=0.9)
        cl.limb([(a, b + 0.12 * R_, c + 0.03 * R_, 0.045 * R_) for (a, b, c, _) in band_], 0, lighten(gd, 0.15), 2, mt=0.9)
        for (i, a) in enumerate(np.radians((-78, -58, -39, -19, 0, 19, 39, 58, 78))):
            sx, cz = math.sin(a), math.cos(a)
            x_, b_, z_ = 1.07 * sx, -1.13 + 0.15 * cz, 0.98 * cz - 0.07
            w = 0.35 + 0.65 * cz
            if i % 2 == 0:                                                                             # a fleuron of three leaves
                cl.limb([H(x_, b_ + 0.05, z_) + (0.060 * R_,), H(x_ * 1.05, b_ - 0.26, z_ + 0.02) + (0.055 * R_,)], 0.01 * R_, gd, mt=0.9)
                cl.ell(*H(x_ * 1.07, b_ - 0.44, z_ + 0.03), 0.105 * w * R_, 0.165 * R_, 0.10 * R_, k=0.01 * R_, col=gd, mt=0.9)
                for g in (-1, 1):
                    cl.ell(*H(x_ * 1.05 + g * 0.135 * w, b_ - 0.29, z_ + 0.02), 0.115 * w * R_, 0.075 * R_, 0.08 * R_, ang=g * -28, k=0.01 * R_, col=gd, mt=0.9)
                cl.ell(*H(x_ * 1.0, b_ + 0.13, z_ + 0.16), 0.080 * w * R_, 0.080 * R_, 0.06 * R_, col=('#b0202c', '#2a52a8', '#b0202c', '#2a52a8', '#b0202c')[i // 2])
            else:                                                                                      # a point with a pearl
                cl.limb([H(x_, b_ + 0.05, z_) + (0.050 * R_,), H(x_ * 1.03, b_ - 0.16, z_ + 0.02) + (0.034 * R_,)], 0.01 * R_, gd, mt=0.9)
                cl.ell(*H(x_ * 1.03, b_ - 0.22, z_ + 0.03), 0.065 * R_, col='#f4eee0')
        cl.fire(cv, line=0.55, gloss=0.10, **st)

    def birds(L):
        segs = []
        for (x, y, w, t) in L:
            for g in (-1, 1):
                segs += [((x, y), (x + g * 0.55 * w, y - (0.42 + 0.12 * t) * w)), ((x + g * 0.55 * w, y - (0.42 + 0.12 * t) * w), (x + g * w, y - (0.10 + 0.25 * t * g) * w))]
        cv.over('#3a3430', np.clip(strokes3(segs, 0.0026) * 1.5, 0, 1) * 0.85)
    # ---- small things of the land, flat facets with a light and a shadow side
    def pol(pts, col, a=1.0):
        im = cv._own()
        q = np.round(np.array([[(PT.X0 + x * PT.U) * 8, y * PT.U * 8] for (x, y) in pts])).astype(np.int32)
        if a >= 1.0:
            cv2.fillPoly(im, [q], tuple(float(t) for t in C(col)), cv2.LINE_8, 3)
        else:
            m = np.zeros(im.shape[:2], np.uint8)
            cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 3)
            im[:] += (C(col) - im) * (m[..., None] / 255.0 * a)

    def house(x, y, w, h, roof='#a8482e', wall='#ecdcb8', g=1, l=1.0):
        """gable towards us, the long side runs back to the right (g = 1) or to the left; the light comes from the left"""
        lx, ly, ap = g * l * w, -0.17 * l * w, 0.62 * w
        a, b = (x - g * 0.5 * w, x + g * 0.5 * w)
        pol([(b, y), (b + lx, y + ly), (b + lx, y + ly - h), (b, y - h)], darken(wall, 0.34) if g > 0 else darken(wall, 0.04))
        pol([(a, y), (b, y), (b, y - h), (x, y - h - ap), (a, y - h)], wall if g > 0 else darken(wall, 0.20))
        pol([(x, y - h - 1.10 * ap), (x + lx, y + ly - h - 1.10 * ap), (b + lx * 1.03 + 0.06 * g * w, y + ly - h + 0.05 * w), (b + 0.06 * g * w, y - h + 0.05 * w)], darken(roof, 0.22) if g > 0 else lighten(roof, 0.12))
        pol([(x, y - h - 1.10 * ap), (a - 0.08 * g * w, y - h + 0.06 * w), (a - 0.08 * g * w, y - h - 0.04 * w), (x, y - h - 1.26 * ap)], lighten(roof, 0.16))
        pol([(x - 0.10 * w, y), (x + 0.12 * w, y), (x + 0.12 * w, y - 0.42 * h), (x - 0.10 * w, y - 0.42 * h)], '#4a3222')
        for t in (0.30, 0.68):
            pol([(b + lx * t, y + ly * t - 0.36 * h), (b + lx * (t + 0.14), y + ly * (t + 0.14) - 0.36 * h), (b + lx * (t + 0.14), y + ly * (t + 0.14) - 0.70 * h), (b + lx * t, y + ly * t - 0.70 * h)], '#4a3a30')

    def spire(x, y, w, h, top, wall='#e2d2ae', roof='#7a6a58'):
        pol([(x - w, y), (x + 0.15 * w, y + 0.10 * w), (x + 0.15 * w, y - h), (x - w, y - h)], wall)
        pol([(x + 0.15 * w, y + 0.10 * w), (x + w, y), (x + w, y - h), (x + 0.15 * w, y - h)], darken(wall, 0.36))
        pol([(x - 1.12 * w, y - h), (x + 0.15 * w, y - h + 0.12 * w), (x, y - h - top)], lighten(roof, 0.14))
        pol([(x + 0.15 * w, y - h + 0.12 * w), (x + 1.12 * w, y - h), (x, y - h - top)], darken(roof, 0.30))
        for t in (0.22, 0.55):
            pol([(x - 0.62 * w, y - h * (1 - t)), (x - 0.25 * w, y - h * (1 - t) + 0.02 * w), (x - 0.25 * w, y - h * (1 - t - 0.16)), (x - 0.62 * w, y - h * (1 - t - 0.16))], '#4a3a30')

    def church(x, y, s):
        """a town church: two towers at the front, the long nave behind them, choir and little tower"""
        pol([(x + 0.10 * s, y), (x + 0.62 * s, y - 0.085 * s), (x + 0.62 * s, y - 0.30 * s), (x + 0.10 * s, y - 0.26 * s)], '#a58f6c')                     # aisle and nave
        pol([(x + 0.06 * s, y - 0.26 * s), (x + 0.62 * s, y - 0.32 * s), (x + 0.58 * s, y - 0.38 * s), (x + 0.02 * s, y - 0.34 * s)], '#8a5a3c')
        pol([(x + 0.02 * s, y - 0.34 * s), (x + 0.58 * s, y - 0.38 * s), (x + 0.58 * s, y - 0.47 * s), (x + 0.02 * s, y - 0.45 * s)], '#b8a27c')
        pol([(x + 0.02 * s, y - 0.44 * s), (x + 0.59 * s, y - 0.465 * s), (x + 0.52 * s, y - 0.60 * s), (x - 0.06 * s, y - 0.60 * s)], '#9a4a32')
        for t in np.linspace(0.12, 0.92, 6):
            u = x + (0.10 + 0.52 * t) * s
            pol([(u, y - (0.03 + 0.085 * t) * s), (u + 0.030 * s, y - (0.035 + 0.085 * t) * s), (u + 0.030 * s, y - (0.19 + 0.05 * t) * s), (u + 0.015 * s, y - (0.215 + 0.05 * t) * s), (u, y - (0.19 + 0.05 * t) * s)], '#4a3a34')
            pol([(u + 0.045 * s, y - 0.10 * t * s), (u + 0.062 * s, y - 0.10 * t * s), (u + 0.062 * s, y - (0.24 + 0.055 * t) * s), (u + 0.045 * s, y - (0.24 + 0.055 * t) * s)], '#d6c294')
        spire(x + 0.36 * s, y - 0.52 * s, 0.030 * s, 0.10 * s, 0.20 * s)
        pol([(x - 0.12 * s, y + 0.01 * s), (x + 0.08 * s, y + 0.01 * s), (x + 0.08 * s, y - 0.44 * s), (x - 0.02 * s, y - 0.60 * s), (x - 0.12 * s, y - 0.44 * s)], '#ecdcb6')
        pol([(x - 0.055 * s, y + 0.01 * s), (x + 0.015 * s, y + 0.01 * s), (x + 0.015 * s, y - 0.12 * s), (x - 0.02 * s, y - 0.17 * s), (x - 0.055 * s, y - 0.12 * s)], '#4a3020')
        q = [(x - 0.02 * s + 0.050 * s * math.cos(t), y - 0.33 * s + 0.055 * s * math.sin(t)) for t in np.linspace(0, 6.28, 16)]
        pol(q, '#5a4a48')
        for g in (-1, 1):
            spire(x - 0.02 * s + g * 0.155 * s, y + 0.02 * s, 0.062 * s, 0.56 * s, 0.36 * s)

    def hatch(m, ang, per, w, col, a):
        """lines of the engraver over a mask"""
        u = XN * math.sin(ang) + YN * math.cos(ang) + 0.0016 * np.sin(XN * 40 + YN * 23)
        l_ = np.clip(1.0 - np.abs(u / per - np.round(u / per)) * per / w, 0, 1)
        cv.over(col, np.clip(l_ * m, 0, 1) * a)

    def ridge(y, col, amp, ph, col2=None, y1=1.0):
        """a range of hills with a lit and a shaded side -> its height as function of x"""
        h_ = lambda x: y - amp * (0.55 * np.sin(3.1 * x + ph) + 0.30 * np.sin(7.3 * x + 2.1 * ph) + 0.15 * np.sin(15.7 * x + 3.7 * ph))
        e = h_(XN)
        m = np.clip((YN - e) * PT.U, 0, 1)
        sl = (h_(XN + 0.004) - e) / 0.004                                                              # < 0 = rises to the right = looks at the light
        g_ = np.clip(0.5 - 1.6 * sl, 0, 1)
        n_ = KS.samp(KS.tile(1.7, 71), XN * 0.8 + ph, YN * 1.6)
        t = np.clip((YN - e) / 0.16, 0, 1)
        cc = C(darken(col, 0.22)) + (C(lighten(col, 0.20)) - C(darken(col, 0.22))) * np.clip(g_ + 0.16 * n_ - 0.25 * t, 0, 1)[..., None]
        im = cv._own()
        im += (cc - im) * m[..., None]
        return h_, m
    wash = '#7a5a34'
    if ICON:
        KS.free_sky(cv, '#8fb0c0', '#f6e6bc', '#fdf6e0', 0.72, 0.5, shade='#b8a888')
        cv.add('#fff0c8', np.exp(-(((XN - 0.58) / 0.30) ** 2 + ((YN - 0.28) / 0.26) ** 2)) * 0.18)
        ridge(0.66, '#a0ac84', 0.05, 1.0)
        giant(0.555, 0.335, 0.72, 1.85, head=1.58)
        ridge(0.770, '#86a04e', 0.030, 2.2)
        cv.mul(blur(ell(0.58, 0.80, 0.22, 0.03), 0.02), 0.35)
        for (x, y, w, g) in ((0.10, 0.905, 0.085, 1), (0.30, 0.880, 0.080, 1), (0.93, 0.900, 0.085, -1), (0.76, 0.885, 0.080, -1), (0.20, 0.975, 0.095, 1), (0.84, 0.985, 0.095, -1), (0.42, 0.970, 0.090, 1)):
            house(x, y, w, 0.055, '#b23a28', g=g)
        church(0.56, 0.965, 0.27)
        return
    # ---- sky of an old engraving, washed with colour
    KS.free_sky(cv, '#86a8b4', '#f3e0b0', '#fcf3d8', 0.60, 0.85, shade='#b4a48c')
    cv.add('#fff0c4', np.exp(-(((XN - 0.50) / 0.34) ** 2 + ((YN - 0.17) / 0.24) ** 2)) * 0.22)
    n1 = noise(np.random.default_rng(3), 6, 4)
    hatch(np.clip(1.5 - 2.2 * n1, 0.15, 1) * KS.step(0.62, 0.30, YN), 0.0, 0.0125, 0.0034, wash, 0.30)
    # ---- far country, the giant, the hills in front of him
    ridge(0.500, '#a8b4a4', 0.050, 0.6)
    ridge(0.545, '#9dac84', 0.045, 2.9)
    cv.over('#f2e2b8', blur(band(0.50, 0.575), 0.020) * 0.45)
    cv.mul(blur(ell(0.54, 0.40, 0.42, 0.18), 0.05), 0.12)
    giant(0.50, 0.162, 0.975, 1.0, head=1.13)
    cv.over('#f0dfb4', blur(band(0.560, 0.640), 0.020) * 0.35)
    birds([(0.262, 0.120, 0.013, 0.2), (0.292, 0.098, 0.012, -0.5), (0.318, 0.128, 0.011, 0.6), (0.236, 0.150, 0.010, -0.2), (0.345, 0.105, 0.010, 0.1), (0.735, 0.205, 0.012, 0.4), (0.765, 0.186, 0.011, -0.4), (0.792, 0.212, 0.010, 0.0)])
    h1, m1 = ridge(0.592, '#90a35c', 0.030, 4.4)
    cv.mul(blur(ell(0.50, 0.600, 0.24, 0.022), 0.014) * m1, 0.40)
    hatch(m1 * np.clip(1.6 - 2.4 * n1, 0, 1) * band(0, 0.70), 0.9, 0.0105, 0.0030, '#4a4a24', 0.28)
    r = np.random.default_rng(21)
    for i in range(26):                                                                                # hedges and fields on the far slopes
        x = -0.25 + 1.5 * r.random()
        y = 0.615 + 0.05 * r.random()
        w, h = 0.035 + 0.05 * r.random(), 0.007 + 0.006 * r.random()
        if abs(x - 0.36) > 0.05:
            pol([(x, y), (x + w, y - 0.003), (x + w * 1.15, y + h), (x + 0.1 * w, y + h + 0.002)], ('#b8b060', '#c8b46a', '#7f9a4c', '#a0a850', '#6f8c46')[i % 5], 0.75)
    h2, m2 = ridge(0.680, '#86a04c', 0.022, 5.6)
    hatch(m2 * np.clip(1.7 - 2.6 * n1, 0, 1) * band(0, 0.86), -0.7, 0.0115, 0.0032, '#40441e', 0.24)
    for i in range(20):
        x, y = -0.25 + 1.5 * r.random(), 0.705 + 0.12 * r.random()
        w, h = 0.07 + 0.08 * r.random(), 0.014 + 0.014 * r.random()
        if not (0.0 < x < 0.68):
            pol([(x, y), (x + w, y - 0.004), (x + w * 1.2, y + h), (x + 0.12 * w, y + h + 0.004)], ('#c4b45e', '#d6bc6c', '#7c9a48', '#a8a84e', '#6a8840')[i % 5], 0.70)
    # ---- the river comes down from the hills, a stone bridge crosses it
    W = Clay.way([(0.835, 0.608, 0.004), (0.900, 0.630, 0.007), (0.800, 0.660, 0.011), (0.735, 0.695, 0.016), (0.860, 0.735, 0.024), (0.985, 0.775, 0.033), (0.935, 0.830, 0.050), (0.880, 0.900, 0.070)], 14)
    L_, R2 = [(q[0] - q[2], q[1]) for q in W], [(q[0] + q[2], q[1]) for q in W]
    pol([(x - 0.004, y) for (x, y) in L_] + [(x + 0.004, y) for (x, y) in R2[::-1]], '#5c6a38')
    pol(L_ + R2[::-1], '#a8c4c8')
    rv = blur(poly(L_ + R2[::-1]), 0.0015)
    cv.over(vgrad('#e8e6cc', '#6f9aa8', 0.60, 0.86), rv * 0.85)
    cv.over('#fdf6e0', rv * np.clip(np.sin(YN * 520 + 3 * np.sin(XN * 30)) - 0.55, 0, 1) * 0.8)
    for (x, y, w, f) in ((0.980, 0.7755, 0.054, 1.0),):
        pol([(x - w, y + 0.004), (x - 0.3 * w, y - 0.018), (x + 0.3 * w, y - 0.018), (x + w, y + 0.004), (x + w, y + 0.018), (x - w, y + 0.018)], '#cdb88e')
        for g in (-0.52, 0.0, 0.52):
            pol([(x + g * w + 0.012 * math.cos(t), y + 0.018 - 0.022 * math.sin(t)) for t in np.linspace(0, math.pi, 12)], '#3f5560')
        pol([(x - w, y + 0.004), (x - 0.3 * w, y - 0.018), (x + 0.3 * w, y - 0.018), (x + w, y + 0.004), (x + w, y - 0.002), (x + 0.3 * w, y - 0.025), (x - 0.3 * w, y - 0.025), (x - w, y - 0.002)], '#efe0ba')
    # ---- villages, a windmill, woods
    def tree(x, y, s_, c='#5c7a38'):
        cv.mul(blur(ell(x + 0.6 * s_, y, 0.9 * s_, 0.18 * s_), 0.002), 0.35)
        pol([(x - 0.08 * s_, y), (x + 0.08 * s_, y), (x + 0.05 * s_, y - 0.6 * s_), (x - 0.05 * s_, y - 0.6 * s_)], '#5a4228')
        for (a, b, q, cc) in ((0.0, 0.95, 0.52, darken(c, 0.30)), (-0.28, 0.78, 0.36, darken(c, 0.12)), (0.30, 0.76, 0.36, darken(c, 0.40)), (-0.12, 1.08, 0.36, lighten(c, 0.14)), (-0.24, 0.94, 0.22, lighten(c, 0.28))):
            pol([(x + (a + q * math.cos(t) * (1 + 0.10 * math.sin(5 * t + a * 9))) * s_, y - (b - q * math.sin(t) * (0.9 + 0.10 * math.cos(4 * t))) * s_) for t in np.linspace(0, 6.28, 18)], cc)
    for (x, y, w, g) in ((-0.200, 0.652, 0.017, 1), (-0.165, 0.660, 0.018, -1), (-0.135, 0.655, 0.016, 1), (-0.105, 0.664, 0.019, 1), (1.020, 0.650, 0.016, 1), (1.055, 0.658, 0.018, -1), (1.085, 0.652, 0.016, 1), (1.120, 0.662, 0.019, 1), (0.640, 0.640, 0.014, 1), (0.665, 0.646, 0.015, -1)):
        house(x, y, w, 0.75 * w, g=g)
    spire(-0.150, 0.650, 0.0065, 0.030, 0.030)
    spire(1.070, 0.648, 0.0060, 0.028, 0.030)
    for i in range(46):
        x = -0.26 + 1.52 * r.random()
        y = 0.625 + 0.075 * r.random()
        if abs(x - 0.33) > 0.27 and np.min(np.hypot(W[:, 0] - x, (W[:, 1] - y) * 2)) > 0.045:
            tree(x, y, 0.016 + 0.16 * (y - 0.62), ('#5c7a38', '#6a8440', '#4e6e36')[i % 3])
    wx, wy = 1.165, 0.742                                                                             # the windmill
    pol([(wx - 0.022, wy), (wx + 0.004, wy + 0.004), (wx + 0.002, wy - 0.062), (wx - 0.014, wy - 0.062)], '#e8d6ac')
    pol([(wx + 0.004, wy + 0.004), (wx + 0.022, wy), (wx + 0.014, wy - 0.062), (wx + 0.002, wy - 0.062)], '#a08a62')
    pol([(wx - 0.017, wy - 0.060), (wx + 0.017, wy - 0.060), (wx, wy - 0.086)], '#8a4a30')
    for a in (22, 112, 202, 292):
        t = math.radians(a)
        c_, s_ = math.cos(t), math.sin(t)
        pol([(wx - 0.002 * s_, wy - 0.066 + 0.002 * c_), (wx + 0.060 * c_ - 0.002 * s_, wy - 0.066 + 0.060 * s_ + 0.002 * c_), (wx + 0.060 * c_ + 0.012 * s_, wy - 0.066 + 0.060 * s_ - 0.012 * c_), (wx + 0.014 * c_ + 0.012 * s_, wy - 0.066 + 0.014 * s_ - 0.012 * c_)], '#f2e6c8')
    # ---- the walled town with its church
    tx, ty, rx, ry = 0.335, 0.742, 0.315, 0.066
    cv.mul(blur(ell(tx + 0.03, ty + 0.03, rx * 1.06, ry * 1.25), 0.010), 0.40)
    pol([(tx + rx * math.cos(t), ty + ry * math.sin(t)) for t in np.linspace(0, 6.28, 40)], '#c4ae7c')

    def wall(a0, a1, n, h, back):
        """a piece of the town wall with round towers"""
        T = [(tx + rx * math.cos(math.radians(a)), ty + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
        for (p, q) in zip(T[:-1], T[1:]):
            m = 7
            for i in range(m):
                u0, u1 = i / m, (i + 1) / m
                a, b = (p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0), (p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1)
                e = h * (1.30 if i % 2 else 1.0)
                cc = '#a08a60' if back else mix('#dcc28c', '#8a744c', min(1.0, max(0.0, (0.5 * (p[0] + q[0]) - tx) / rx * 0.55 + 0.45)))
                pol([a, b, (b[0], b[1] - e), (a[0], a[1] - e)], cc)
                pol([(a[0], a[1] - e), (b[0], b[1] - e), (b[0], b[1] - e + 0.0022), (a[0], a[1] - e + 0.0022)], lighten(cc, 0.45))
                if not back:
                    pol([(a[0], a[1] + 0.001), (b[0], b[1] + 0.001), (b[0] + 0.010, b[1] + 0.010), (a[0] + 0.010, a[1] + 0.010)], '#4a4a28', 0.55)
        c = Clay(tx - rx - 0.05, ty - ry - 0.12, tx + rx + 0.05, ty + ry + 0.05)
        for (x, y) in T:
            q = 0.0105 if back else 0.0150
            c.skirt(x, y - 1.75 * h, y + 0.003, q, 1.08 * q, 0, 0.9, '#d8c394', 1, 0.0, hem=0.2, top=0.1)
            c.ell(x, y - 1.75 * h, 0.002, 1.18 * q, 0.35 * q, 1.1 * q, col='#e8d6aa')
            c.field(x - 1.4 * q, y - 1.75 * h - 2.6 * q, x + 1.4 * q, y - 1.75 * h + 0.3 * q, lambda X_, Y_, x=x, y=y: np.where((np.abs(X_ - x) < 1.25 * q * (Y_ - y + 1.75 * h + 2.4 * q) / (2.4 * q)) & (Y_ < y - 1.75 * h + 0.1 * q),
                    0.004 + 0.9 * np.sqrt(np.clip((1.25 * q * (Y_ - y + 1.75 * h + 2.4 * q) / (2.4 * q)) ** 2 - (X_ - x) ** 2, 0, 1)), -9.0), 0, '#a8482e')
        c.fire(cv, line=0.4, **st)
        return T
    wall(188, 352, 7, 0.013, True)
    hs = []
    for i in range(400):
        a, b = 2 * r.random() - 1, 2 * r.random() - 1
        if a * a + b * b < 0.80 and not (abs(tx + a * rx - 0.40) < 0.085 and -0.5 < b < 0.62):
            x, y = tx + a * rx, ty + b * ry
            if all(abs(x - u) > 0.030 or abs(y - v) > 0.0135 for (u, v) in hs):
                hs.append((x, y))
    hs.sort(key=lambda q: q[1])
    done = False
    for i, (x, y) in enumerate(hs):
        if y > 0.772 and not done:
            church(0.375, 0.772, 0.185)
            done = True
        w = 0.0190 + 0.10 * (y - 0.69)
        house(x, y, w, (0.75 + 0.35 * r.random()) * w, ('#a8482e', '#b4553a', '#96402c', '#8a5a48')[i % 4], ('#ecdcb8', '#e2cda2', '#f2e6c8')[i % 3], 1 if r.random() < 0.6 else -1)
    if not done:
        church(0.375, 0.772, 0.185)
    wall(172, 8, 8, 0.023, False)
    gx, gy = tx + 0.012, ty + ry                                                                     # the gate, a road that leads to it
    pol([(gx - 0.024, gy + 0.004), (gx + 0.024, gy + 0.004), (gx + 0.024, gy - 0.044), (gx - 0.024, gy - 0.044)], '#e6d2a2')
    pol([(gx + 0.008, gy + 0.004), (gx + 0.024, gy + 0.004), (gx + 0.024, gy - 0.044), (gx + 0.008, gy - 0.044)], '#a58e62')
    pol([(gx - 0.028, gy - 0.044), (gx + 0.028, gy - 0.044), (gx, gy - 0.070)], '#a8482e')
    pol([(gx - 0.012, gy + 0.004), (gx + 0.010, gy + 0.004), (gx + 0.010, gy - 0.016), (gx - 0.001, gy - 0.028), (gx - 0.012, gy - 0.016)], '#3a2618')
    pol([(gx - 0.012, gy + 0.003), (gx + 0.012, gy + 0.003), (0.440, 0.838), (0.560, 0.880), (0.450, 0.880), (0.380, 0.842)], '#dcc690')
    # ---- front: trees, travellers, sheep, and the engraver at work
    for (x, y, s_) in ((-0.225, 0.835, 0.070), (-0.150, 0.852, 0.055), (0.665, 0.850, 0.050), (0.725, 0.835, 0.040), (1.225, 0.830, 0.075), (-0.060, 0.846, 0.040), (0.070, 0.856, 0.036), (1.060, 0.852, 0.036)):
        tree(x, y, s_)
    c = Clay(-0.27, 0.70, 1.27, 0.90)
    c.folk(0.468, 0.862, 0.052, -1, top='#8a3a2a', low='#4a3a30', hat='cap', hatc='#3a2c24', stride=0.25)
    c.folk(0.505, 0.866, 0.054, -1, top='#3a527a', low='#4a3a30', hat='straw', hatc='#4a3a2c', stride=0.25)
    c.folk(0.535, 0.868, 0.050, -1, top='#c8a868', low='#7a4a3a', robe=0.05, hat='veil', hatc='#f0e6cc')
    for (x, y) in ((0.170, 0.846), (0.198, 0.853), (0.225, 0.846), (0.150, 0.856), (0.247, 0.855)):
        c.ell(x, y - 0.0105, 0, 0.0115, 0.0072, col='#f0e6d0')
        c.ell(x - 0.0115, y - 0.0125, 0.002, 0.0044, 0.0038, col='#4a3a30')
        for a in (-0.006, 0.006):
            c.limb([(x + a, y - 0.006, 0, 0.0014), (x + a, y, 0, 0.0012)], 0, '#4a3a30')
    c.folk(0.120, 0.860, 0.056, 1, top='#6a5a40', low='#4a3a30', hat='straw', hatc='#8a6a40', arm=((0.10, 0.60), (0.17, 0.66)))
    c.limb([(0.1305, 0.812, 0.008, 0.0013), (0.1300, 0.860, 0.008, 0.0013)], 0, '#5a3a22')
    x, y, h = 1.128, 0.868, 0.130                                                                    # Abraham Bosse draws what he sees
    c.ell(x + 0.008, y - 0.004, -0.01, 0.034, 0.017, 0.02, col='#9a8a70')
    c.folk(x, y - 0.012, h, -1, top='#3a4a6a', low='#5a3a2e', sit=True, hat='long', hair='#4a3020', arm=((0.10, 0.22), (0.22, 0.24)), arm2=((0.12, 0.20), (0.24, 0.18)))
    c.ell(x - 0.0015, y - 0.012 - 0.522 * h, 0.014, 0.0165, 0.0046, 0.014, ang=6, col='#2c2420')
    c.ell(x + 0.0005, y - 0.012 - 0.552 * h, 0.012, 0.0092, 0.0078, 0.009, col='#2c2420')
    bar3(c, x - 0.022, y - 0.022, x - 0.044, y - 0.064, 0.0032, 0.0032, '#8a6038', 0.012)
    c.field(x - 0.055, y - 0.075, x - 0.015, y - 0.015, lambda X_, Y_: np.where((np.abs((X_ - x + 0.034) * 0.90 + (Y_ - y + 0.045) * 0.44) < 0.0055) & (np.abs((Y_ - y + 0.045) * 0.90 - (X_ - x + 0.034) * 0.44) < 0.024), 0.018, -9.0), 0, '#f8f0da')
    c.fire(cv, line=0.45, **st)
    # ---- the plinth: emblems of state at the left, of the church at the right, a blank tablet with a cloth between them
    stone = '#d2bb8a'
    cv.mul(blur(band(0.845, 0.868), 0.006), 0.35)
    c = Clay(-0.27, 0.84, 1.27, 1.03, stone)
    XP = (-0.175, -0.055, 0.065, 0.185, 0.815, 0.935, 1.055, 1.175)

    def slab(X_, Y_):
        z = np.zeros(X_.shape)
        for x in XP:                                                                                   # sunk panels
            z = z - 0.010 * np.clip((0.0520 - np.abs(X_ - x)) / 0.004, 0, 1) * np.clip((0.0490 - np.abs(Y_ - 0.9360)) / 0.004, 0, 1)
        return np.where(Y_ > 0.866, z, -9.0)
    c.field(-0.27, 0.84, 1.27, 1.03, slab, 0, stone)
    c.stain(lambda X_, Y_: 0.10 * KS.samp(KS.tile(1.4, 61), X_ * 0.9, Y_ * 0.9))
    for (y, q, z) in ((0.868, 0.0085, 0.008), (0.879, 0.0035, 0.002), (0.9915, 0.0045, 0.002), (1.004, 0.012, 0.008)):
        c.limb([(-0.27, y, z, q), (1.27, y, z, q)], 0, lighten(stone, 0.06))
    y0 = 0.9360
    T = lambda x, pts, k=0.002, q=1.0: c.limb([(x + a * 0.040 * q, y0 + b * 0.040 * q, -0.008 + e * 0.04, w * 0.040 * q) for (a, b, e, w) in pts], k, lighten(stone, 0.05), 5)
    B = lambda x, a, b, rx_, ry_, rz_=0.3, p=2.0, ang=0.0, col=None: c.ell(x + a * 0.040, y0 + b * 0.040, -0.008, rx_ * 0.040, ry_ * 0.040, rz_ * 0.040, ang, 0.001, lighten(stone, 0.05) if col is None else col, p=p)
    x = XP[0]                                                                                          # castle
    B(x, 0, 0.45, 0.95, 0.50, 0.30, 8)
    for (a, h_, w) in ((-0.72, 0.95, 0.24), (0.72, 0.95, 0.24), (0.0, 1.20, 0.32)):
        B(x, a, 0.90 - h_, w, h_, 0.42, 8)
        for g in (-0.66, 0.0, 0.66):
            B(x, a + g * w, 0.86 - 2 * h_, 0.19 * w / 0.24 * 0.24, 0.12, 0.44, 8)
    B(x, 0, 0.62, 0.17, 0.30, 0.46, 3, col=darken(stone, 0.55))
    x = XP[1]                                                                                          # crown
    T(x, [(-0.72, 0.52, 0.1, 0.14), (0, 0.66, 0.35, 0.15), (0.72, 0.52, 0.1, 0.14)])
    for (a, b, u, v) in ((-0.70, 0.45, -0.92, -0.55), (-0.38, 0.55, -0.48, -0.70), (0.0, 0.58, 0.0, -0.85), (0.38, 0.55, 0.48, -0.70), (0.70, 0.45, 0.92, -0.55)):
        T(x, [(a, b, 0.2, 0.17), (u, v, 0.2, 0.07)])
        B(x, u, v - 0.06, 0.15, 0.15, 0.5)
    x = XP[2]                                                                                          # cannon
    T(x, [(-0.95, -0.05, 0.25, 0.27), (-0.2, -0.22, 0.25, 0.24), (0.85, -0.48, 0.25, 0.17), (0.97, -0.51, 0.25, 0.20)])
    T(x, [(-0.3, 0.1, 0.1, 0.16), (-0.98, 0.78, 0.1, 0.13)])
    T(x, [(0.08 + 0.52 * math.cos(t), 0.36 + 0.52 * math.sin(t), 0.35, 0.095) for t in np.linspace(0, 6.4, 14)])
    for i in range(4):
        t = math.radians(45 * i + 10)
        T(x, [(0.08 - 0.48 * math.cos(t), 0.36 - 0.48 * math.sin(t), 0.35, 0.05), (0.08 + 0.48 * math.cos(t), 0.36 + 0.48 * math.sin(t), 0.35, 0.05)])
    x = XP[3]                                                                                          # pikes, flags and a drum
    for g in (-1, 1):
        T(x, [(-0.85 * g, 0.92, 0.1, 0.055), (0.80 * g, -0.95, 0.1, 0.055)])
        T(x, [(0.80 * g, -0.95, 0.1, 0.09), (0.93 * g, -1.10, 0.1, 0.02)])
        T(x, [(0.62 * g, -0.72, 0.12, 0.16), (0.90 * g, -0.42, 0.18, 0.21), (0.86 * g, -0.02, 0.12, 0.13)], 0.004)
    B(x, 0, 0.42, 0.42, 0.40, 0.55, 4)
    for b in (0.08, 0.76):
        T(x, [(-0.43, b, 0.05, 0.065), (0, b + 0.06, 0.5, 0.065), (0.43, b, 0.05, 0.065)])
    x = XP[4]                                                                                          # church
    B(x, 0.28, 0.42, 0.62, 0.50, 0.35, 8)
    c.field(x - 0.04, y0 - 0.03, x + 0.045, y0 + 0.02, lambda X_, Y_: np.where((np.abs(X_ - x - 0.0112) < 0.7 * (Y_ - y0 + 0.0245)) & (np.abs(X_ - x - 0.0112) < 0.030) & (Y_ < y0 - 0.002), 0.008, -9.0), 0, lighten(stone, 0.05))
    B(x, -0.52, 0.10, 0.24, 0.82, 0.45, 8)
    T(x, [(-0.52, -0.66, 0.2, 0.26), (-0.52, -1.02, 0.2, 0.03)])
    B(x, 0.28, 0.66, 0.13, 0.27, 0.42, 3, col=darken(stone, 0.55))
    x = XP[5]                                                                                          # mitre
    for g in (-1, 1):
        T(x, [(g * 0.30, 0.40, -0.05, 0.10), (g * 0.46, 0.80, 0.0, 0.10), (g * 0.40, 1.08, 0.0, 0.12)])
    for (e, z, cc) in ((0.0065, 0.0, darken(stone, 0.18)), (-0.0035, 0.006, lighten(stone, 0.06))):
        c.field(x - 0.045, y0 - 0.048, x + 0.045, y0 + 0.03, lambda X_, Y_, e=e, z=z: np.where((np.abs(X_ - x - e * np.clip((y0 + 0.02 - Y_) / 0.05, 0, 1)) < np.interp(Y_ - y0, (-0.0430, -0.030, -0.012, 0.004, 0.022), (0.0004, 0.0110, 0.0235, 0.0275, 0.0215))) & (Y_ < y0 + 0.022), z + 0.5 * np.sqrt(np.clip(0.030 ** 2 - (X_ - x) ** 2, 0, 1)), -9.0), 0, cc)
    T(x, [(-0.58, 0.44, 0.35, 0.09), (0, 0.54, 0.80, 0.09), (0.58, 0.44, 0.35, 0.09)])
    T(x, [(-0.06, -0.72, 0.62, 0.06), (0, 0.45, 0.80, 0.06)])
    T(x, [(-0.38, -0.12, 0.62, 0.06), (0.36, -0.12, 0.62, 0.06)])
    x = XP[6]                                                                                          # the thunderbolt out of a cloud
    for (a, b, q) in ((-0.55, -0.62, 0.34), (-0.10, -0.80, 0.40), (0.40, -0.66, 0.36), (0.05, -0.52, 0.36), (0.74, -0.52, 0.24), (-0.84, -0.50, 0.22)):
        B(x, a, b, q, q * 0.85, q)
    for (a, e) in ((-0.50, 1.0), (0.05, 1.2), (0.55, 1.0)):
        T(x, [(a, -0.30, 0.2, 0.09), (a - 0.20, 0.22 * e, 0.2, 0.075)])
        T(x, [(a - 0.20, 0.22 * e, 0.2, 0.075), (a + 0.12, 0.16 * e, 0.2, 0.075)])
        T(x, [(a + 0.12, 0.16 * e, 0.2, 0.075), (a - 0.12, 0.88 * e * 0.92, 0.2, 0.02)])
    x = XP[7]                                                                                          # the fork of argument
    for g in (-1, 1):
        T(x, [(-0.70 * g, 0.95, 0.15, 0.07), (0.38 * g, -0.20, 0.15, 0.07)])
        T(x, [(0.02 * g, -0.30, 0.15, 0.055), (0.38 * g, -0.20, 0.17, 0.075), (0.56 * g, 0.12, 0.15, 0.055)])
        for (a, b, u, v) in ((0.02, -0.30, 0.36, -0.86), (0.38, -0.20, 0.80, -0.68), (0.56, 0.12, 1.02, -0.32)):
            T(x, [(a * g, b, 0.15, 0.055), (u * g, v, 0.15, 0.035)])
    c.fire(cv, line=0.35, ao=0.95, **st)
    c = Clay(0.24, 0.84, 0.76, 1.03, '#f1e6cc')

    def cloth(X_, Y_):
        u, v = (X_ - 0.5) / 0.232, (Y_ - 0.862) / 0.128
        e = 0.985 + 0.030 * np.cos(u * 21) * np.abs(u) ** 1.5
        d_ = np.clip((np.abs(u) - 0.66) / 0.34, 0, 1)
        z = 0.010 + 0.008 * np.cos(u * 34 + 2.5 * v) * d_ ** 0.7 + 0.0045 * np.exp(-((v - 0.20 - 0.18 * (1 - u * u)) / 0.045) ** 2) + 0.0035 * np.exp(-((v - 0.10 - 0.11 * (1 - u * u)) / 0.035) ** 2)
        return np.where((np.abs(u) < 1.0 - 0.02 * np.sin(v * 9)) & (v > -0.02 + 0.10 * (1 - u * u) * 0.5) & (v < e), z, -9.0)
    c.field(0.24, 0.84, 0.76, 1.03, cloth, 0, '#f1e6cc')
    c.stain(lambda X_, Y_: np.where(np.abs(np.abs((X_ - 0.5) / 0.232) - 0.965) < 0.012, -0.35, 0.0))
    c.limb([(0.268, 0.866, 0.016, 0.010)] + [(0.5 + 0.232 * u, 0.862 + 0.128 * (0.045 + 0.05 * (1 - u * u)), 0.018 + 0.002 * math.sin(u * 30), 0.0085) for u in np.linspace(-0.94, 0.94, 15)] + [(0.732, 0.866, 0.016, 0.010)], 0, '#a8342c', 3)
    for g in (-1, 1):
        x = 0.5 + g * 0.234
        c.ell(x, 0.866, 0.018, 0.0150, 0.0135, 0.014, col='#b83c32')
        for (a, l_) in ((-0.012, 0.075), (0.004, 0.095), (0.017, 0.070)):
            c.limb([(x + a * 0.3, 0.872, 0.018, 0.0085), (x + a, 0.872 + 0.6 * l_, 0.018, 0.0105), (x + a * 1.3, 0.872 + l_, 0.016, 0.0065)], 0.002, '#b03830')
    c.fire(cv, line=0.5, **st)
    # ---- one warm tone over everything
    im = cv._own()
    lum = (im @ np.array([0.30, 0.59, 0.11], np.float32))[..., None]
    im += (np.clip(lum * np.array([1.10, 0.98, 0.76], np.float32), 0, 1) - im) * 0.24


def mill_house(cv, cx, base, w, h, col='#a8583a', roof='#6a5a4a'):
    S(cv, poly([(cx - w / 2 - 0.01, base - h), (cx, base - h - h * 0.55), (cx + w / 2 + 0.01, base - h)]), vgrad(lighten(roof, 0.1), darken(roof, 0.2), base - h * 1.55, base - h), bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.08), darken(col, 0.2), base - h, base), bv=0.006, gl=0.2, sh=0.35)
    D(cv, rect(cx - w * 0.12, base - h * 0.62, cx + w * 0.12, base), '#2a1a14', depth=-1)


def barge(cv, cx, wl, L, d=1, cover='#3a3a3e'):
    S(cv, poly([(cx - L / 2, wl - L * 0.06), (cx + L / 2, wl - L * 0.06), (cx + L * 0.46, wl + L * 0.03), (cx - L * 0.46, wl + L * 0.03)]), '#5a3a22', bv=0.006, gl=0.3, sh=0.25)
    S(cv, union(rect(cx - L * 0.34, wl - L * 0.15, cx + L * 0.34, wl - L * 0.06), ell(cx, wl - L * 0.15, L * 0.34, L * 0.04) * band(-9, wl - L * 0.15)), vgrad(lighten(cover, 0.15), darken(cover, 0.2), wl - L * 0.2, wl - L * 0.06), bv=0.006, gl=0.3, sh=0.25)


def _waltham_splash(cv):
    pass


@wonder(ERA, 'meadow', tod='day', horizon=0.36, ground='#6a9a48', people='none', clouds=0.4, splash=_waltham_splash)
def hz_royal_gunpowder_mills(cv):
    rg = np.random.default_rng(1787)
    yh, eye, f, z0, cx = (0.405, 1.15, 1.05, 1.60, 0.42) if not ICON else (0.385, 1.15, 1.12, 1.60, 0.62)
    KS.free_sky(cv, '#7fa9cc', '#fdf0d4', '#ffffff', horizon=yh, clouds=0.35, glow_=0.30)
    cv.add('#ffdf9e', np.clip(1 - np.hypot((XN - cx + 0.05) / 0.62, (YN - yh + 0.03) / 0.34), 0, 1) ** 1.6 * 0.62)      # the sun comes up behind the mist
    KS.hills(cv, yh - 0.050, '#c2cfc8', 0.024, 9)
    KS.hills(cv, yh - 0.022, '#b0c2b0', 0.026, 14)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    w0 = 1.10
    AIR = '#f0ead6'
    pit = ((-1, 5.32, 6.38), (1, 9.25, 10.15))

    def hf(gx, gz):
        gl = -gx
        L = 1.45 * KS.step(3.35, 4.5, gl + 0.10 * KS.samp(t0, gz * 0.10, gz * 0 + 0.3))
        for zc, th in ((2.55, 0.50), (9.5, 0.85), (15.0, 0.9), (23.0, 1.2)):
            L = np.maximum(L, 1.30 * np.exp(-((gz - zc) / (1.15 * th)) ** 2) * KS.step(1.62, 2.5, gl))
        R = 1.50 * KS.step(3.7, 4.9, gx + 0.10 * KS.samp(t0, gz * 0.10, gz * 0 + 0.7))
        for zc, th in ((6.3, 0.62), (13.4, 0.85), (20.0, 1.0)):
            R = np.maximum(R, 1.30 * np.exp(-((gz - zc) / (1.25 * th)) ** 2) * KS.step(1.55 if zc > 7 else 2.3, 2.9 if zc > 7 else 3.7, gx))
        h = 0.16 + np.where(gx < 0, L, R) * (1 + 0.06 * KS.samp(t0, gx * 0.25, gz * 0.25)) + 0.010 * KS.samp(t1, gx * 0.6, gz * 0.6)
        wet = np.abs(gx) < w0 + 0.02 * KS.samp(t1, gz * 0.4, gz * 0 + 0.5)
        for sg, a, b in pit:                                                            # the wheel pits are cut into the bank
            wet = wet | ((gx * sg > 0) & (gx * sg < 2.35) & (gz > a) & (gz < b))
        return np.where(wet, 0.0, h).astype(np.float32)
    cam = G3(hf, yh, eye, f, cx, z0, 60.0, sun=(-0.66, 0.62, -0.10), reach=2.0, steps=20, soft=0.22, ao=0.20)
    gx, gz = cam.gx, cam.gz
    n1, n2 = KS.samp(t2, gx * 0.5, gz * 0.5), KS.samp(t3, gx * 1.7, gz * 1.7)
    alb = KS.lerp3('#5f8f38', '#a8bc54', np.clip(0.5 + 0.20 * n1 + 0.08 * n2 + 0.22 * KS.samp(t1, gx * 0.3, gz * 0.3), 0, 1))
    path = KS.step(1.42, 1.56, gx + 0.03 * n1) * KS.step(2.30, 2.12, gx + 0.03 * n1) * KS.step(6.2, 5.2, gz)
    alb = KS.lerp3(alb, KS.lerp3('#b89a70', '#e4cfa0', np.clip(0.55 + 0.18 * n1 + 0.12 * n2, 0, 1)), path)
    pile = (np.abs(np.abs(gx) - w0) < 0.06) | ((cam.h < 0.13) & (cam.h > 0.004))
    alb = KS.lerp3(alb, KS.lerp3('#5a4632', '#96785a', np.clip(0.5 + 0.5 * np.sin(gz * 26), 0, 1)), pile.astype(np.float32) * (cam.h > 0.004))
    col = cam.lit(alb, '#fff0c4', '#b8c8d4', 1.05, 0.72)
    haze = np.clip(cam.fog(11.5, 1.5) + 0.55 * np.exp(-np.maximum(cam.h, 0) / 0.45) * cam.fog(6.5, 2.2), 0, 0.96)
    lake = (cam.h <= 0.0015).astype(np.float32) * cam.land
    cam.put(cv, KS.lerp3(KS.lerp3(col, AIR, haze), '#8fa89c', lake))
    k_ = lambda z: float(np.clip(1 - math.exp(-(z / 11.5) ** 1.5), 0, 0.95))
    P = cam.p
    things = []
    r2 = np.random.default_rng(6)
    BARGE = '#f6ead0'
    # alders and willows on the banks, further away only shapes in the mist
    for (z, x, h, b) in ((26.0, -4.4, 5.6, 0.2), (24.0, 3.2, 5.0, 0.2), (21.0, -5.0, 5.0, 1.2), (19.5, 5.4, 5.2, 1.2), (18.0, 2.9, 3.8, 1.0), (15.2, -2.6, 3.6, 1.2), (14.6, -4.6, 4.2, 1.4), (13.4, 3.4, 3.8, 1.3), (12.4, 5.6, 4.4, 1.5), (9.6, -2.7, 3.2, 1.3), (9.2, -4.5, 3.8, 1.5),
                         (8.0, 5.1, 3.6, 1.5), (6.2, 3.35, 2.9, 1.4), (6.6, 4.9, 3.4, 1.5)):
        if ICON and x > 0 and z < 9:
            continue
        things.append((z, 'tree', x, h, b))
    if not ICON:
        things += [(7.65, 'mill', 1.48, 2.95, 9.20, -1), (10.20, 'mill', 1.48, 2.95, 11.8, -1), (9.72, 'wheel', 1.18, 0.52, 0.88), (17.0, 'mill', -3.1, -1.6, 18.6, 1), (19.6, 'mill', -3.1, -1.6, 21.2, 1), (22.5, 'mill', 1.5, 2.95, 24.0, -1)]
        things += [(6.38, 'mill', -3.25, -1.72, 8.00, 1), (5.62, 'wheel', -1.46, 0.52, 0.94), (3.72, 'mill', -3.25, -1.72, 5.32, 1)]
    else:
        things += [(6.38, 'mill', -3.05, -1.62, 8.00, 1), (5.62, 'wheel', -1.30, 0.52, 0.98), (3.95, 'mill', -3.05, -1.62, 5.32, 1), (9.6, 'mill', 1.3, 2.75, 11.2, -1)]
    for i, q in enumerate(sorted(things, key=lambda a: -a[0])):
        z, what = q[0], q[1]
        if what == 'tree':
            X, Y = P(q[2], q[4], z)
            s = q[3] * f / z
            cam.stand(cv, z, lambda: g3_tree(cv, X, Y, s, ('#5a8440', '#6f9444', '#4d7840')[i % 3], '#5a4a3a', seed=30 + i, wide=0.72, stem=0.16, air=AIR, k=k_(z), n=8, shadow=False))
        elif what == 'mill':
            cam.stand(cv, z, lambda: g3_mill(cam, cv, q[2], q[3], z, q[4], q[5], seed=11 + i, air=AIR, k=0.92 * k_(z + 0.5)))
        else:
            cam.stand(cv, z, lambda: g3_wheel(cam, cv, q[2], q[3], z, q[4], AIR, 0.80 * k_(z)))
    # ------------------------------------------------------------ the powder barge: a flat hull, the canvas tilt over the little barrels, a man with his pole, a red pennant
    bx0, bx1, bz0, bz1, hb = (-0.20, 0.72, 4.15, 7.1, 0.27) if not ICON else (0.02, 0.90, 4.6, 7.4, 0.27)

    def barge():
        q = dict(ow=0.004)
        side = [P(bx0, 0, bz0), P(bx0, 0, bz1), P(bx0, hb, bz1), P(bx0, hb, bz0)]
        deck = [P(bx0, hb, bz0), P(bx1, hb, bz0), P(bx1 - 0.05, hb, bz1), P(bx0 + 0.05, hb, bz1)]
        g3_boards(cv, deck, poly(deck), '#c8a474', 8, 0.95, 5)
        g3_boards(cv, side, poly(side), '#7a5236', 3, 1.05, 6, across=True)
        r, hc = 0.42, 0.60                                                              # the tilt
        xm = 0.5 * (bx0 + bx1)
        arc = lambda z, g=1.0: [P(xm + g * r * math.cos(a), hb + g * hc * math.sin(a), z) for a in np.linspace(math.pi, 0, 19)]
        z1_, z2_ = bz0 + 0.95, bz1 - 0.25
        pts = np.float32(arc(z1_) + arc(z2_))
        hull = [tuple(p) for p in cv2.convexHull(pts)[:, 0]]
        m = poly(hull)
        X0_, X1_ = P(xm - r, 0, z1_)[0], P(xm + r, 0, z1_)[0]
        cv.mul(blur(shift(m, 0.006, 0.008), 0.008), 0.35)
        cv.over(hgrad('#fffaf0', '#b09c78', X0_, X1_), m)
        cv.over(BARGE, m * KS.step(P(0, hb + 0.9 * hc, z2_)[1], P(0, hb + hc, z1_)[1] + 0.02, YN) * 0.3)
        for i in range(1, 7):
            z = z1_ + (z2_ - z1_) * i / 7.0
            a = arc(z)
            cv.mul(KP.tube(a, [0.0045 * z1_ / z] * 19) * m, 0.30)
            cv.add('#ffffff', shift(KP.tube(a, [0.004 * z1_ / z] * 19), -0.003, 0.001) * m * 0.18)
        front = poly(arc(z1_))
        g3_s(cv, front, vgrad('#e8dcc0', '#b0a080', P(xm, hb + hc, z1_)[1], P(xm, hb, z1_)[1]), bv=0.004, sh=0.15, **q)
        inn = poly(arc(z1_, 0.80))
        cv.over('#3a2e26', inn)
        u = f / z1_
        for (a, b) in ((-0.17, 0.09), (0.03, 0.09), (0.21, 0.09), (-0.07, 0.25), (0.13, 0.25), (0.03, 0.40)):                                        # barrel heads in the dark of the hold
            X, Y = P(xm + a, hb + b, z1_)
            g3_s(cv, ell(X, Y, 0.090 * u) * inn, '#c08a54', bv=0.004, sh=0.2, **q)
            cv.over('#d8a26a', ell(X, Y, 0.064 * u) * inn)
            cv.over('#c87a48', ring(X, Y, 0.080 * u, 0.080 * u, 0.012 * u) * inn * 0.9)
        stern = [P(bx0, 0, bz0), P(bx1, 0, bz0), P(bx1, hb, bz0), P(bx0, hb, bz0)]
        g3_boards(cv, stern, poly(stern), '#8a5c3a', 4, 0.86, 7, across=True)
        g3_s(cv, KP.tube([P(bx0 - 0.02, hb, bz0), P(bx1 + 0.02, hb, bz0)], [0.045 * f / bz0, 0.045 * f / bz0]), '#e8dcc0', bv=0.003, sh=0.2, **q)
        cv.over('#e8dcc0', KP.tube([P(bx0, hb, bz0), P(bx0, hb, bz1)], [0.045 * f / bz0, 0.035 * f / bz1]) * 0.9)
        X, Y = P(bx1 - 0.10, hb, bz0 + 0.62)                                            # the pennant that keeps every pipe away
        g3_s(cv, KP.tube([(X, Y), (X, Y - 0.235)], [0.0060, 0.0045]), '#e8d8b8', bv=0.002, sh=0.1, **q)
        g3_s(cv, KP.curve_m([(X, Y - 0.232), (X + 0.040, Y - 0.222), (X + 0.082, Y - 0.206), (X + 0.044, Y - 0.190), (X, Y - 0.186)], 5), '#d8342a', bv=0.004, sh=0.2, **q)
        X, Y = P(bx0 + 0.02, hb, bz0 + 0.24)
        s = 0.86 * f / bz0
        J = {'h': (0.10, 0.885), 'n': (0.055, 0.785), 'p': (-0.05, 0.49), 'a1': [(0.02, 0.60), (0.17, 0.66)], 'a2': [(0.17, 0.72), (0.245, 0.86)], 'l1': [(0.06, 0.27), (0.02, 0.02)], 'l2': [(-0.10, 0.26), (-0.20, 0.03)]}
        A, B = (X - (0.275) * s, Y - 0.98 * s), (X + 0.10 * s, P(0, -0.05, bz0 - 0.55)[1])
        cv.over('#e0bc80', KP.tube([(X - 0.32 * s, Y - 1.12 * s), (X - 0.06 * s, Y - 0.36 * s), (X + 0.10 * s, B[1])], [0.0062, 0.0066, 0.0070], bend=0.02))

        def cap():
            hx, hy = X - 0.10 * s, Y - 0.885 * s
            KP.nape(cv, hx, hy, s, -1, '#6a4a30')
            g3_s(cv, KP.curve_m([(hx - 0.080 * s, hy - 0.020 * s), (hx - 0.070 * s, hy - 0.085 * s), (hx, hy - 0.120 * s), (hx + 0.080 * s, hy - 0.080 * s), (hx + 0.088 * s, hy - 0.005 * s), (hx, hy - 0.035 * s)], 5), '#a83a34', bv=0.006, sh=0.2, **q)
            v = KP.curve_m([(X - 0.115 * s, Y - 0.765 * s), (X + 0.040 * s, Y - 0.765 * s), (X + 0.120 * s, Y - 0.58 * s), (X + 0.145 * s, Y - 0.47 * s), (X - 0.030 * s, Y - 0.46 * s), (X - 0.095 * s, Y - 0.60 * s)], 5)
            g3_s(cv, v, '#4f6a7a', bv=0.008, sh=0.2, **q)
        g3_fig(cv, X, Y, s, -1, J, '#f4eedf', legc='#7a6a52', armc='#f4eedf', skin='#e0aa88', feet='#4a3a2c', tw=0.23, mid=cap)
        if not ICON:                                                                   # he runs the pole down on our side, both hands on it
            cv.over('#e0bc80', KP.tube([(X - 0.215 * s, Y - 0.80 * s), (X - 0.120 * s, Y - 0.535 * s)], [0.0066, 0.0066]))
            g3_s(cv, union(ell(X - 0.168 * s, Y - 0.665 * s, 0.032 * s), ell(X - 0.236 * s, Y - 0.862 * s, 0.030 * s)), '#e0aa88', bv=0.004, sh=0.15, **q)
    cam.stand(cv, bz0, barge)
    # ------------------------------------------------------------ the water, then the mist on it
    fogw = np.clip(cam.fog(12.0, 1.4), 0, 0.92)
    deep = KS.lerp3('#4f6a52', '#8fa48c', np.clip(0.5 + 0.2 * KS.samp(t0, gx * 0.2, gz * 0.2), 0, 1))
    cam.water(cv, lake, KS.lerp3(deep, AIR, fogw), 0.0, amp=0.26, near=0.72, far=0.97, big=1.0, glint=0.05, gcol='#fff4d8', dim=0.95)
    cv.mul(np.clip(blur(lake, 0.002) - blur(lake, 0.008), 0, 1) * lake, 0.7)
    veil = KS.step(-0.2, 1.3, KS.samp(KS.tile(2.0, 88, sx=2.4, sy=0.6), XN * 0.42 + 0.2, YN * 1.3)) * np.exp(-((YN - yh - 0.085) / 0.060) ** 2)
    cv.over('#fff8e8', veil * 0.80 * KS.step(4.4, 8.5, np.minimum(cam.z, 30)))
    cv.over('#fff4dc', np.exp(-((YN - yh - 0.030) / 0.075) ** 2) * KS.step(7.0, 16.0, np.minimum(cam.z, 60)) * 0.72)
    if ICON:
        g3_tree(cv, 0.965, 0.80, 0.80, '#4f7a3a', '#4a3a2c', seed=3, wide=0.66, stem=0.30, lean=0.02)
        return
    X, Y = P(-1.46, 0, 5.4)                                                            # foam below the wheel
    for j in range(46):
        a, b = X + 0.12 * (r2.random() - 0.35), Y + 0.022 * r2.random()
        cv.over('#ffffff', ell(a, b, 0.006 + 0.010 * r2.random(), 0.0025 + 0.002 * r2.random()) * 0.55 * lake)
    # ------------------------------------------------------------ ducks who do not mind the danger
    for (x, z, s, dd, dr, c) in ((-0.20, 2.62, 0.092, 1, True, None), (-0.52, 2.86, 0.084, 1, False, None), (-0.70, 2.74, 0.040, 1, False, '#e8c860'), (-0.84, 2.82, 0.038, 1, False, '#e8c860'), (-0.94, 2.72, 0.038, 1, False, '#e8c860')):
        X, Y = P(x, 0, z)
        cv.mul(blur(ell(X, Y + 0.10 * s, 0.50 * s, 0.13 * s), 0.05 * s), 0.35)
        g3_duck(cv, X, Y, s, dd, dr, c)
        cv.add('#ffffff', ring(X - 0.05 * s, Y + 0.02 * s, 0.75 * s, 0.17 * s, 0.0018) * 0.35)
    # ------------------------------------------------------------ the man with the leather apron and the little barrel, on boards, in soft shoes: no iron, no spark
    fx, fb, s = 0.985, 0.800, 0.335
    q = dict(ow=0.004)
    cv.mul(blur(ell(fx + 0.10, fb + 0.004, 0.17, 0.018), 0.010), 0.42)
    J = {'h': (0.265, 0.765), 'n': (0.185, 0.690), 'p': (-0.075, 0.500), 'a1': [(0.225, 0.485), (0.385, 0.385)], 'a2': [(0.300, 0.520), (0.440, 0.400)], 'l1': [(0.070, 0.275), (-0.020, 0.030)], 'l2': [(-0.080, 0.250), (-0.215, 0.045)]}
    F = lambda a, b: (fx + a * s, fb - b * s)
    bx, by, br = fx + 0.430 * s, fb - 0.175 * s, 0.180 * s                              # the barrel, rolling away from him, its head towards us
    tx, ty = -0.115 * s, -0.085 * s
    body = [tuple(p) for p in cv2.convexHull(np.float32([(bx + br * math.cos(a), by + br * math.sin(a)) for a in np.linspace(0, 6.283, 40)] + [(bx + 0.5 * tx + 1.10 * br * math.cos(a), by + 0.5 * ty + 1.10 * br * math.sin(a)) for a in np.linspace(0, 6.283, 40)] +
                                                           [(bx + tx + 0.96 * br * math.cos(a), by + ty + 0.96 * br * math.sin(a)) for a in np.linspace(0, 6.283, 40)]))[:, 0]]

    def apron():
        hx, hy = F(*J['h'])
        KP.hair(cv, hx, hy, s, 1, '#8a5a34')
        g3_s(cv, KP.tube([(hx - 0.075 * s, hy - 0.030 * s), (hx - 0.02 * s, hy - 0.088 * s), (hx + 0.060 * s, hy - 0.058 * s)], [0.050 * s, 0.062 * s, 0.040 * s], bend=0.3), '#d8d2c4', bv=0.006, sh=0.2, **q)
        a = KP.curve_m([F(0.175, 0.655), F(0.230, 0.630), F(0.130, 0.470), F(0.140, 0.300), F(0.090, 0.215), F(0.010, 0.235), F(-0.030, 0.400), F(0.020, 0.520)], 5)
        g3_s(cv, a, vgrad('#c07a44', '#7a4524', F(0, 0.66)[1], F(0, 0.2)[1]), bv=0.010, sh=0.25, gl=0.35, **q)
        KP.folds(cv, a, [[F(0.15, 0.58), F(0.08, 0.44), F(0.07, 0.26)], [F(0.10, 0.52), F(0.03, 0.40), F(0.04, 0.27)]], 0.022 * s, 0.30)
        cv.over('#7a4524', KP.tube([F(0.055, 0.500), F(-0.070, 0.545), F(-0.150, 0.505)], [0.020 * s] * 3))
        g3_s(cv, poly(body), vgrad('#d09a5c', '#6e4526', by - 1.2 * br, by + br), bv=0.012, sh=0.35, **q)
        for k in range(1, 9):
            a_ = -2.75 + 0.36 * k
            cv.mul(KP.tube([(bx + br * math.cos(a_), by + br * math.sin(a_)), (bx + 0.5 * tx + 1.10 * br * math.cos(a_), by + 0.5 * ty + 1.10 * br * math.sin(a_)), (bx + tx + 0.96 * br * math.cos(a_), by + ty + 0.96 * br * math.sin(a_))], [0.0028] * 3) * poly(body), 0.35)
        for t in (0.10, 0.32, 0.68, 0.90):                                             # copper hoops
            g_ = 1.0 + 0.10 * math.sin(math.pi * t) + 0.012
            pts = [(bx + t * tx + g_ * br * math.cos(a_), by + t * ty + g_ * br * math.sin(a_)) for a_ in np.linspace(-3.15, 0.45, 26)]
            cv.over('#e08a54', KP.tube(pts, [0.026 * s] * 26))
            cv.over('#ffd0a0', KP.tube(pts[5:13], [0.007 * s] * 8) * 0.8)
        g3_s(cv, ell(bx, by, br), '#b8824c', bv=0.006, sh=0.15, **q)
        g3_s(cv, ell(bx, by, 0.84 * br), rgrad(bx - 0.3 * br, by - 0.4 * br, 1.6 * br, '#e8b878', '#a06e3e'), bv=0.003, sh=0.0, ol=0.6, ow=0.004)
        for j in (-0.42, -0.14, 0.14, 0.42):
            h_ = 0.82 * math.sqrt(1 - j * j)
            cv.mul(KP.tube([(bx + j * br - 0.10 * br * h_, by - h_ * br), (bx + j * br + 0.10 * br * h_, by + h_ * br)], [0.0025, 0.0025]), 0.40)
        cv.over('#5a3820', ell(bx + 0.05 * br, by - 0.45 * br, 0.10 * br))
    g3_fig(cv, fx, fb, s, 1, J, '#e8e2d2', legc='#6a6a72', armc='#e8e2d2', skin='#dca684', feet='#d8ccb4', tw=0.24, mid=apron)
    # ------------------------------------------------------------ reeds and an old alder in front
    n = 240
    x = np.concatenate([-0.26 + 0.20 * rg.random(n) ** 1.4, 1.26 - 0.36 * rg.random(n) ** 1.6])
    ln = np.concatenate([0.10 + 0.16 * rg.random(n), 0.05 + 0.13 * rg.random(n)])
    base = 1.03 - 0.02 * rg.random(2 * n)
    o = np.argsort(-ln)
    x, ln, base = x[o], ln[o], base[o]
    lean = 0.30 * (rg.random(2 * n) - 0.45)
    c = KS.lerp3('#2f4a22', '#a4b452', rg.random((1, 2 * n)).astype(np.float32))[0]
    for t in range(4):
        KS.dabs(cv, x + lean * ln * ((t + 0.5) / 4) ** 2, base - ln * (t + 0.5) / 4, ln / 7, 0.0030 - 0.0005 * t, -math.pi / 2 + lean * 1.2 * (t + 0.5) / 4, np.clip(c * (0.75 + 0.14 * t), 0, 1), 0.92)
    g3_s(cv, KP.tube([(-0.262, 1.05), (-0.235, 0.62), (-0.262, 0.30), (-0.20, 0.02)], [0.125, 0.085, 0.070, 0.050], bend=0.3), hgrad('#8a7a64', '#3a2e24', -0.30, -0.18), bv=0.020, sh=0.3, **q)
    g3_s(cv, KP.tube([(-0.250, 0.34), (-0.13, 0.15), (0.02, 0.055), (0.17, 0.035)], [0.050, 0.034, 0.020, 0.008], bend=0.3), '#5a4a38', bv=0.008, sh=0.2, **q)
    cl = []
    r3 = np.random.default_rng(44)
    for j in range(30):
        t = r3.random()
        cl.append((-0.25 + 0.52 * t + 0.03 * r3.random(), 0.015 + 0.16 * r3.random() ** 1.4 * (1.25 - 0.75 * t), 0.040 + 0.028 * r3.random(), 0.2 + 0.7 * r3.random()))
    KS.crown(cv, cl, '#55803a', 71, dark=0.62, light=0.24)
    cl = [(1.30 - 0.24 * r3.random() ** 1.3, 0.01 + 0.13 * r3.random() ** 1.5, 0.036 + 0.024 * r3.random(), r3.random()) for j in range(14)]
    KS.crown(cv, cl, '#5a863c', 72, dark=0.60, light=0.24)


def cliff_face(cv, pts, rows, rng, col='#c8a060', ports=True):
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.3), min(p[1] for p in pts), max(p[1] for p in pts)), bv=0.01, gl=0.2, sh=0.4)
    tex(cv, m, 0.3, 24)
    cv.over(darken(col, 0.4), lines([((x, y0), (x + 0.01, y1)) for (x, y0, y1) in [(min(p[0] for p in pts) + (max(p[0] for p in pts) - min(p[0] for p in pts)) * rng.random(), 0.2 + 0.3 * rng.random(), 0.6 + 0.3 * rng.random()) for _ in range(12)]], mw(0.008, 0.003)) * m * 0.4)
    cv.over('#4a6a2a', blur(ells([(min(p[0] for p in pts) + (max(p[0] for p in pts) - min(p[0] for p in pts)) * rng.random(), 0.2 + 0.7 * rng.random(), 0.03, 0.012) for _ in range(16)]), 0.004) * m * 0.6)
    return m


@wonder(ERA, 'river', tod='day', horizon=0.62, ground='#5a8a3a', people='none', clouds=0.3)
def hz_bock_casemates(cv):
    rng = cv.rng
    if not ICON:                                                                  # the old town's roofs beyond, the viaduct across the valley
        for x in np.arange(-0.25, 0.30, 0.05):
            h = 0.06 + 0.05 * rng.random()
            S(cv, rect(x, 0.56 - h, x + 0.048, 0.56), '#e8dcc8', bv=0.003, gl=0.2, sh=0.3)
            S(cv, poly([(x - 0.003, 0.56 - h), (x + 0.024, 0.56 - h - 0.04), (x + 0.051, 0.56 - h)]), '#5a6a78', bv=0.003, gl=0.2, sh=0.3)
        via = rect(-0.25, 0.42, 1.25, 0.64)
        S(cv, via, vgrad('#d8c8a0', '#a89870', 0.42, 0.64), bv=0.006, gl=0.2, sh=0.35)
        D(cv, union(*[rarch(x, 0.50, 0.056, 0.66) for x in np.arange(-0.21, 1.25, 0.08)]), vgrad('#8ab0c8', '#6a9a58', 0.46, 0.64), depth=-1)
        S(cv, rect(-0.25, 0.41, 1.25, 0.43), '#e8dcc0', bv=0.003, gl=0.3, sh=0.3)
    valley = band(0.62, 1.02)
    cv.over(vgrad('#6a9a48', '#3a6a2a', 0.62, 1.0), valley)
    riv = poly([(XL, 0.86), (0.4, 0.84), (XR, 0.88), (XR, 0.94), (0.4, 0.92), (XL, 0.95)])
    water(cv, riv, '#7ab0c8', '#3a7aa0', 0.84, 0.95, n=5, a=0.3)
    if ICON:
        pts = [(0.30, 1.02), (0.34, 0.60), (0.40, 0.30), (0.52, 0.14), (1.05, 0.12), (1.05, 1.02)]
    else:
        pts = [(0.30, 1.02), (0.36, 0.60), (0.42, 0.34), (0.54, 0.20), (1.30, 0.18), (1.30, 1.02)]
    m = cliff_face(cv, pts, 4, rng)
    ports = []
    for j, y in enumerate((0.30, 0.42, 0.54, 0.66) if ICON else (0.30, 0.40, 0.50, 0.60, 0.70)):
        for x in np.arange(0.48 + 0.04 * (j % 2), 1.04, 0.08 if ICON else 0.07):
            ports.append(rarch(x, y, mw(0.035, 0.022), y + mw(0.04, 0.03)))
    D(cv, union(*ports) * m, '#14100c', depth=-1)
    S(cv, rect(0.50, 0.12 if ICON else 0.18, 1.05 if ICON else 1.30, 0.17 if ICON else 0.21), '#b89a68', bv=0.006, gl=0.2, sh=0.35)   # rampart on top
    cv.over('#a08250', union(*[rect(x, (0.09 if ICON else 0.155), x + 0.03, (0.12 if ICON else 0.18)) for x in np.arange(0.52, 1.30, 0.06)]))
    if not ICON:
        S(cv, union(rect(0.90, 0.04, 0.98, 0.18), rect(1.02, 0.08, 1.06, 0.18)), '#a89068', bv=0.006, gl=0.2, sh=0.35)   # the castle ruin
    bx = 0.18 if ICON else 0.14                                                    # the arched stone bridge at the cliff's foot
    br = rect(XL if not ICON else -0.05, 0.70, 0.40, 0.78)
    S(cv, br, vgrad('#b8a888', '#8a7a5a', 0.70, 0.78), bv=0.006, gl=0.2, sh=0.4)
    D(cv, union(*[rarch(x, 0.80, 0.08, 0.90) for x in np.arange(-0.20 if not ICON else 0.02, 0.38, 0.11)]), '#2a3a2a', depth=-1)
    S(cv, union(*[rect(x - 0.03, 0.78, x + 0.03, 0.92) for x in np.arange(-0.25 if not ICON else -0.035, 0.40, 0.11)]), '#a89878', bv=0.004, gl=0.2, sh=0.35)
    S(cv, rect(XL if not ICON else -0.05, 0.68, 0.40, 0.70), '#d8c8a8', bv=0.003, gl=0.3, sh=0.3)
    if not ICON:
        for (x, d) in ((0.10, 1), (0.16, 1)):
            figure(cv, x, 0.68, 0.08, d=d, pose='walk', coat='#3a5a7a', legs='#2a2a2e', skin=SKINS[1])


def _proof_splash(cv):
    pass


def proof_scene(cv):
    """Splash: a walled brick yard, the timber firing frame with barrels clamped side by side behind a blast bank,
    smoke from a proving charge, clerks marking barrels at a bench."""
    rng = cv.rng
    cv.over(vgrad('#8a94a0', '#c8ccd0', 0.0, 0.46), band(-1, 0.46))
    far_town(cv, 0.34, '#9aa0a8', 4)
    S(cv, rect(XL, 0.30, XR, 0.52), vgrad('#a8583a', '#7a3a24', 0.30, 0.52), bv=0.006, gl=0.2, sh=0.35)        # the yard wall
    courses(cv, rect(XL, 0.30, XR, 0.52), 0.30, 0.52, 0.016, '#5a2418', a=0.4)
    S(cv, rect(XL, 0.29, XR, 0.31), '#c8b8a0', bv=0.003, gl=0.3, sh=0.3)
    house(cv, 1.06, 0.62, 0.30, 0.20, wall='#a8583a', roof='hip', roofc='#5a5e66', windows='rows', courses='brick', door=True)   # the low proof house
    cv.over(vgrad('#9a8e78', '#6a6050', 0.52, 1.0), band(0.52, 1.02))
    S(cv, rect(0.04, 0.50, 0.60, 0.64), '#6a4a2a', bv=0.006, gl=0.3, sh=0.4)                                     # the firing frame
    for k in range(9):
        y = 0.53 + 0.0
        x = 0.07 + 0.06 * k
        gun_barrel(cv, x, 0.60, x + 0.012, 0.52, 0.03, 0.022, cascabel=False)
    S(cv, rect(0.02, 0.58, 0.62, 0.61), '#4a3a2a', bv=0.004, gl=0.3, sh=0.3)
    smoke(cv, 0.32, 0.42, 0.09, n=6, col='#d8d4cc', a=0.75, drift=(0.04, -0.05))
    smoke(cv, 0.16, 0.44, 0.07, n=5, col='#c8c4bc', a=0.65, drift=(0.03, -0.05))
    bank(cv, -0.04, 0.70, 0.70, 0.08, col='#8a7a5a')
    S(cv, rect(0.62, 0.78, 1.10, 0.82), '#7a5232', bv=0.006, gl=0.3, sh=0.4)                                     # the marking bench
    for i in range(4):
        gun_barrel(cv, 0.68 + 0.02 * i, 0.775 - 0.012 * i, 1.04, 0.765 - 0.012 * i, 0.028, 0.02)
    for (x, d, c) in ((0.66, 1, '#2a2a2e'), (0.88, -1, '#4a3a2a'), (1.12, -1, '#2a3a4a')):
        P = figure(cv, x, 0.98, 0.26, d=d, pose='work' if c != '#2a3a4a' else 'stand', coat=c, legs='#2a2a2e', skin=SKINS[1], hat='tricorn')
    crown_mark(cv, 0.86, 0.72, 0.04)
    for (x, d) in ((-0.16, 1), (-0.06, 1)):
        figure(cv, x, 0.96, 0.24, d=d, pose='stand', coat='#5a4a3a', legs='#2a2a2e', skin=SKINS[2], hat='cap', hatc='#3a3a3a')


@wonder(ERA, 'interior', people='none', horizon=0.98, national=True)
def hz_proof_house(cv):
    if ICON:
        b3_proof_button(cv)
    else:
        b3_proof_hall(cv)


def faneuil(cv, cx, base, w, h):
    """Faneuil Hall as built in 1742: a two-storey red-brick hall with arched windows, a hipped roof and a white
    cupola crowned by the gilded grasshopper."""
    x0, x1, top = cx - w / 2, cx + w / 2, base - h
    S(cv, poly([(x0 - 0.02, top + 0.004), (x0 + w * 0.12, top - h * 0.22), (x1 - w * 0.12, top - h * 0.22), (x1 + 0.02, top + 0.004)]), vgrad('#6a6e76', '#3a3e44', top - h * 0.22, top), bv=0.008, gl=0.3, sh=0.3)
    wall = rect(x0, top, x1, base)
    S(cv, wall, vgrad('#c0583a', '#8a3424', top, base), bv=0.008, gl=0.2, sh=0.35)
    courses(cv, wall, top, base, mw(0.02, 0.012), '#5a1e14', a=0.35, x0=x0, x1=x1)
    D(cv, rect(x0, top, x1, top + h * 0.06), '#f2ece0')
    n = max(3, int(w / 0.10))
    for r_, (y0, y1) in enumerate(((top + h * 0.14, top + h * 0.44), (top + h * 0.56, base - h * 0.04))):
        for i in range(n):
            x = x0 + w * (i + 0.5) / n
            ww = w / n * 0.42
            D(cv, rarch(x, y0 + ww * 0.5, ww, y1), '#2a2a34', depth=-1)
            cv.over('#c8c4bc', lines([((x - ww / 2, y), (x + ww / 2, y)) for y in np.linspace(y0 + (y1 - y0) * 0.3, y1, 4)[:-1]], mw(0.006, 0.0025)) * rarch(x, y0 + ww * 0.5, ww, y1) * 0.8)
            D(cv, rect(x - ww / 2 - 0.004, y1 - 0.004, x + ww / 2 + 0.004, y1 + 0.006), '#f2ece0')
    D(cv, rect(x0, top + h * 0.48, x1, top + h * 0.52), '#f2ece0')
    ct = top - h * 0.22                                                       # the cupola
    cw = w * 0.16
    S(cv, rect(cx - cw * 0.7, ct - h * 0.08, cx + cw * 0.7, ct + 0.004), '#f4f0e8', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(cx - cw * 0.5, ct - h * 0.30, cx + cw * 0.5, ct - h * 0.08), hgrad('#ffffff', '#c8c4bc', cx - cw * 0.5, cx + cw * 0.5), bv=0.006, gl=0.3, sh=0.35)
    D(cv, union(*[rarch(cx + k * cw * 0.25, ct - h * 0.24, cw * 0.18, ct - h * 0.10) for k in (-1, 0, 1)]), '#3a3a44', depth=-1)
    S(cv, rect(cx - cw * 0.6, ct - h * 0.33, cx + cw * 0.6, ct - h * 0.30), '#f4f0e8', bv=0.004, gl=0.3, sh=0.3)
    S(cv, ell(cx, ct - h * 0.33, cw * 0.48, h * 0.10) * band(-9, ct - h * 0.33), hgrad('#ffffff', '#c8c4bc', cx - cw * 0.5, cx + cw * 0.5), bv=0.008, gl=0.4, sh=0.3)
    thin(cv, line([(cx, ct - h * 0.43), (cx, ct - h * 0.60)], mw(0.01, 0.004)), '#3a3a3e', sh=0.1)
    return ct - h * 0.62


def _faneuil_splash(cv):
    rng = cv.rng
    for (x, d) in ((-0.10, 1), (1.12, -1)):                                     # market carts
        S(cv, rect(x - 0.08, 0.80, x + 0.08, 0.86), '#7a5232', bv=0.004, gl=0.3, sh=0.4)
        S(cv, ring(x - d * 0.04, 0.88, 0.035, 0.035, 0.008), '#4a3220', bv=0.003, gl=0.3, sh=0.3)
        cv.over('#c8a040', ells([(x + 0.06 * (rng.random() - 0.5) * 2, 0.79 - 0.01 * rng.random(), 0.018, 0.014) for _ in range(8)]))
    crowd_backs(cv, -0.24, 1.26, 0.86, 0.10, rng, step=0.07, skip=lambda x: 0.44 < x < 0.56)
    crowd_backs(cv, -0.22, 1.24, 0.94, 0.12, rng, step=0.09)


@wonder(ERA, 'town', tod='day', horizon=0.78, ground='#9a9080', people='none', clouds=0.3, splash=_faneuil_splash)
def hz_faneuil_hall(cv):
    cv.over(vgrad('#3a7ac8', '#c8dcec', 0.0, 0.78), band(-1, 0.76))
    if ICON:
        top = faneuil(cv, 0.50, 1.0, 0.96, 0.40)
        grasshopper(cv, 0.56, top - 0.05, 0.26, d=-1)
    else:
        for (x0, x1, h) in ((-0.25, 0.08, 0.22), (0.92, 1.25, 0.26)):
            S(cv, rect(x0, 0.80 - h, x1, 0.80), '#b8a890', bv=0.004, gl=0.2, sh=0.3)
            D(cv, union(*[rect(x, 0.80 - h + 0.04, x + 0.02, 0.80 - h + 0.08) for x in np.arange(x0 + 0.02, x1 - 0.02, 0.05)]), '#2a2a34', depth=-1)
        top = faneuil(cv, 0.50, 0.80, 0.80, 0.40)
        grasshopper(cv, 0.52, top - 0.035, 0.11, d=-1)
        cv.over(vgrad('#a8a090', '#7a7468', 0.80, 1.0), band(0.80, 1.02))
        cv.over('#6a6458', ells([(x, y, 0.012, 0.006) for x in np.arange(XL, XR, 0.03) for y in np.arange(0.82, 1.0, 0.02)]) * 0.4)
        S(cv, rect(0.42, 0.80, 0.58, 0.84), '#c8c0b0', bv=0.004, gl=0.3, sh=0.4)               # the orator on the steps
        figure(cv, 0.50, 0.80, 0.16, d=1, pose='raise', coat='#2a2a3a', legs='#2a2a2e', skin=SKINS[1], hat='tricorn')


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fr', procs=3)
