"""Round 11 "Grandeur" - batch PB: World and National Wonders of South and Southeast Asia (24 ids, icon + splash).

    python icons_r11_pb.py [ids] [--procs 4]                              -> art/out/r11_pb/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_pb.py; Remove-Item Env:PAINT_MODE   -> the 24 splashes

Painter r11-art-w1, 2026-11-28. Every main subject is hand-drawn as itself (decision 8). Shared motifs (pointed and
round arches, arcades, Ottoman-style domes, figures in rows, seated figures, grain, trees, pylons) come from the same
painter's icons_r11_pa module; PB's own motifs are at the top.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_pa import (parch, rarch, arcade, lead_dome, ott_minaret, folk, seated, rockfx, broadleaf, pylon,  # noqa: F401
                          ndi_scale_y, dhow)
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


def g3_gopuram(cv, x, base, h, air, k):
    """a temple tower of the south: granite foot with a gateway, storeys full of small figures, a barrel roof with a row of finials"""
    c = lambda q: mix(q, air, k)
    w = 0.235 * h
    o = 0.30 * (1 - k)
    g3_s(cv, rect(x - w, base - 0.17 * h, x + w, base), hgrad(c('#e8d4b0'), c('#a08c84'), x - w, x + w), bv=0.01 * h, sh=0.1, ol=o, ow=0.002)
    cv.over(c('#4a3a3a'), rect(x - 0.045 * h, base - 0.135 * h, x + 0.045 * h, base))
    n = 7
    for i in range(n):
        y0, y1 = 0.17 + 0.095 * i, 0.17 + 0.095 * (i + 1)
        a, b = w * (0.95 - 0.080 * i), w * (0.95 - 0.080 * (i + 1) + 0.03)
        g3_s(cv, poly([(x - a, base - y0 * h), (x + a, base - y0 * h), (x + b, base - y1 * h), (x - b, base - y1 * h)]), hgrad(c('#f8dfae'), c('#b8898a'), x - w, x + w), bv=0.006 * h, sh=0, ol=o, ow=0.002)
        for j in range(9 - i // 2):
            t = (j + 0.5) / (9 - i // 2) * 2 - 1
            px = x + t * a * 0.92
            cv.over(c(('#c8604a', '#5a9a8a', '#e8b04a', '#7a78b0')[(i * 2 + j) % 4]), rect(px - 0.012 * h, base - (y0 + 0.070) * h, px + 0.012 * h, base - (y0 + 0.018) * h) * 0.8)
            cv.over(c('#fff0d0'), ell(px, base - (y0 + 0.052) * h, 0.0065 * h, 0.018 * h) * 0.8)
        cv.over(c('#fff4d6'), rect(x - a * 1.03, base - (y0 + 0.010) * h, x + a * 1.03, base - (y0 - 0.004) * h) * 0.8)
        cv.mul(rect(x - a, base - (y0 + 0.018) * h, x + a, base - (y0 + 0.010) * h), 0.3 * (1 - k))
        cv.over(c('#4a3a3a'), rect(x - 0.020 * h, base - (y0 + 0.068) * h, x + 0.020 * h, base - (y0 + 0.012) * h) * 0.85)
    t = base - (0.17 + 0.095 * n) * h
    b = w * 0.42
    g3_s(cv, KP.curve_m([(x - b, t), (x - 1.06 * b, t - 0.045 * h), (x - 0.72 * b, t - 0.088 * h), (x, t - 0.098 * h), (x + 0.72 * b, t - 0.088 * h), (x + 1.06 * b, t - 0.045 * h), (x + b, t)], 5), hgrad(c('#f8dfae'), c('#b8898a'), x - b, x + b), bv=0.01 * h, sh=0, ol=o, ow=0.002)
    for j in range(5):
        px = x + (j - 2) * b * 0.36
        cv.over(c('#f6cc4a'), union(ell(px, t - 0.108 * h, 0.010 * h, 0.012 * h), poly([(px - 0.005 * h, t - 0.112 * h), (px + 0.005 * h, t - 0.112 * h), (px, t - 0.145 * h)])))


def g3_dagoba(cv, x, base, h, air='#e6dcc8', k=0.0):
    """a white dagoba: round terraces, dome, square box, ringed spire with a gold tip; h = its height"""
    c = lambda q: mix(q, air, k)
    w = h * 0.52
    for (a, y0, y1) in ((1.00, 0.00, 0.055), (0.90, 0.055, 0.11), (0.80, 0.11, 0.165)):
        X = np.clip((XN - x) / (w * a), -1, 1)
        q = np.clip(0.86 - 0.50 * X, 0, 1)
        m = union(rect(x - w * a, base - h * y1, x + w * a, base - h * y0), ell(x, base - h * y0, w * a, w * a * 0.075), ell(x, base - h * y1, w * a, w * a * 0.075))
        cv.over(KS.lerp3(c('#8e93ae'), c('#fff6e2'), q), m)
        cv.over(c('#fffaf0'), ell(x, base - h * y1, w * a, w * a * 0.075) * 0.75)
        cv.mul(line([(x - w * a, base - h * y0 + 0.001), (x + w * a, base - h * y0 + 0.001)], 0.0016), 0.25 * (1 - k))
    r, cy = w * 0.70, base - h * 0.215
    X, Y = (XN - x) / r, (YN - cy) / (r * 1.02)
    d = np.clip(1 - X * X - np.minimum(Y, 0) ** 2, 0, 1)
    q = np.clip(0.30 - 0.62 * X - 0.34 * np.minimum(Y, 0) + 0.34 * np.sqrt(d), 0, 1)
    m = union(ell(x, cy, r, r * 1.02) * band(-1, cy, 0.7), rect(x - r, cy - 0.001, x + r, base - h * 0.165))
    cv.over(KS.lerp3(c('#7f88aa'), c('#fff8e6'), KS.step(0.05, 0.92, q)), m)
    top = cy - r * 1.02
    g3_s(cv, rect(x - 0.105 * h, top - 0.075 * h, x + 0.105 * h, top + 0.03 * h), hgrad(c('#fff4dc'), c('#a8a8bc'), x - 0.1 * h, x + 0.1 * h), bv=0.006 * h, sh=0.2, ol=0.3 * (1 - k), ow=0.002)
    g3_s(cv, rect(x - 0.125 * h, top - 0.095 * h, x + 0.125 * h, top - 0.070 * h), hgrad(c('#fff8e8'), c('#b8b4c0'), x - 0.1 * h, x + 0.1 * h), bv=0.004 * h, sh=0.1, ol=0.3 * (1 - k), ow=0.002)
    g3_s(cv, poly([(x - 0.066 * h, top - 0.09 * h), (x + 0.066 * h, top - 0.09 * h), (x + 0.012 * h, base - h * 0.965), (x - 0.012 * h, base - h * 0.965)]), hgrad(c('#fff2d4'), c('#a49cb0'), x - 0.06 * h, x + 0.06 * h), bv=0.01 * h, sh=0, ol=0.3 * (1 - k), ow=0.002)
    for j in range(7):
        y = top - 0.12 * h - j * 0.036 * h
        cv.mul(line([(x - 0.06 * h, y), (x + 0.06 * h, y)], 0.006 * h) * poly([(x - 0.066 * h, top - 0.09 * h), (x + 0.066 * h, top - 0.09 * h), (x, base - h)]), 0.30 * (1 - k))
    g3_s(cv, union(ell(x, base - 0.985 * h, 0.018 * h), poly([(x - 0.012 * h, base - 0.99 * h), (x + 0.012 * h, base - 0.99 * h), (x, base - 1.06 * h)])), c('#f2c040'), bv=0.004 * h, sh=0, ol=0.3 * (1 - k), ow=0.002)


def g3_zebu(cv, x, base, u, d=1, col='#e8dccb', horn='#3a302a', spots=None):
    """a humped cow of the island, grazing, from the side; u = length of its trunk"""
    F = lambda a, b: (x + d * a * u, base - b * u)
    W_ = lambda q: [w * u for w in q]
    q = dict(gl=0.08, ol=0.55, ow=0.003)
    c = lambda t=0.0: vgrad(lighten(col, 0.25 - t), darken(col, 0.30 + t), base - 0.85 * u, base - 0.25 * u)
    for a, b in ((0.22, 0.23), (-0.26, -0.23)):                                       # the far legs
        g3_s(cv, KP.tube([F(a, 0.45), F(b, 0.23), F(b - 0.01, 0.02)], W_([0.13, 0.065, 0.055])), darken(col, 0.42), bv=0.01 * u, sh=0.1, **q)
    g3_s(cv, KP.tube([F(-0.48, 0.66), F(-0.565, 0.48), F(-0.545, 0.26)], W_([0.045, 0.028, 0.022])), darken(col, 0.2), bv=0.006 * u, sh=0.1, **q)
    cv.over(darken(col, 0.72), ell(*F(-0.545, 0.21), 0.030 * u, 0.060 * u))
    g3_s(cv, KP.tube([F(0.70, 0.30), F(0.82, 0.40), F(0.83, 0.55)], W_([0.055, 0.044, 0.014]), bend=0.3), lighten(horn, 0.15), bv=0.01 * u, sh=0.1, **q)
    body = KP.curve_m([F(-0.51, 0.58), F(-0.46, 0.70), F(-0.28, 0.735), F(-0.05, 0.715), F(0.10, 0.745), F(0.16, 0.875), F(0.27, 0.88), F(0.36, 0.72), F(0.47, 0.58), F(0.44, 0.44), F(0.30, 0.35), F(0.02, 0.34), F(-0.24, 0.37), F(-0.44, 0.42)])
    neck = KP.tube([F(0.34, 0.60), F(0.53, 0.44), F(0.66, 0.26)], W_([0.30, 0.20, 0.13]), bend=0.2)
    dew = KP.curve_m([F(0.32, 0.46), F(0.40, 0.31), F(0.52, 0.18), F(0.62, 0.17), F(0.62, 0.30), F(0.46, 0.50)], 4)
    m = union(union(body, neck), dew)
    g3_s(cv, m, c(), bv=0.05 * u, sh=0.3, **q)
    if spots:
        for a, b, r in ((-0.30, 0.62, 0.13), (-0.02, 0.56, 0.15), (0.24, 0.72, 0.11), (0.48, 0.44, 0.08)):
            cv.over(spots, blur(ell(*F(a, b), r * u, 0.75 * r * u), 0.02 * u) * m * 0.9)
    for a, b in ((0.33, 0.35), (-0.36, -0.335)):
        g3_s(cv, KP.tube([F(a, 0.48), F(b, 0.24), F(b - 0.01, 0.03)], W_([0.16, 0.075, 0.062])), c(0.06), bv=0.02 * u, sh=0.15, **q)
        cv.over('#2a2220', KP.curve_m([F(b - 0.045, 0.045), F(b + 0.030, 0.045), F(b + 0.050, 0.0), F(b - 0.050, 0.0)], 3))
    g3_s(cv, KP.curve_m([F(0.575, 0.28), F(0.655, 0.335), F(0.735, 0.30), F(0.815, 0.16), F(0.845, 0.06), F(0.81, 0.005), F(0.735, 0.01), F(0.665, 0.10), F(0.60, 0.18)]), c(-0.05), bv=0.03 * u, sh=0.2, **q)
    g3_s(cv, KP.curve_m([F(0.795, 0.12), F(0.848, 0.055), F(0.81, 0.0), F(0.735, 0.005), F(0.72, 0.065)], 4), darken(col, 0.62), bv=0.01 * u, sh=0, **q)
    cv.over('#120c0a', ell(*F(0.705, 0.225), 0.020 * u, 0.017 * u))
    g3_s(cv, KP.curve_m([F(0.625, 0.305), F(0.55, 0.365), F(0.465, 0.350), F(0.53, 0.29), F(0.60, 0.265)], 4), darken(col, 0.12), bv=0.01 * u, sh=0.15, **q)
    g3_s(cv, KP.tube([F(0.665, 0.32), F(0.735, 0.45), F(0.705, 0.62)], W_([0.066, 0.052, 0.016]), bend=0.3), horn, bv=0.012 * u, sh=0.15, **q)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

L0, L1 = XMIN - 0.06, XMAX + 0.06


# ===================================================================================== own motifs
def mirror_water(cv, y0, tint='#2a4a6a', a=0.45, ripple=True):
    """Everything above y0 reflected in still water below it (tinted)."""
    H = cv.img.shape[0]
    r0 = int(round(y0 * (H - 1)))
    src = np.clip(2 * r0 - np.arange(r0, H), 0, H - 1)
    refl = cv.img[src].copy()
    t = np.array(C(tint), np.float32)[:3] if isinstance(tint, str) else tint
    cv.img[r0:] = refl * (1 - a) + t * a
    if ripple:
        cv.add('#ffffff', lines([((x, y), (x + 0.06, y)) for y in np.arange(y0 + 0.02, 1.0, 0.035) for x in np.arange(L0 + (y * 13) % 0.12, L1, 0.2)], mw(0.005, 0.002)) * 0.25)


def prang(cv, cx, base, h, w, col='#a85a3a', tip=GOLD, tiers=6):
    """A Khmer / Ayutthaya corn-cob tower (prang) on a stepped platform."""
    for i in range(3):                                   # the stepped base
        ww, y1 = w * (1.35 - 0.12 * i), base - h * 0.065 * i
        S(cv, rect(cx - ww / 2, y1 - h * 0.065, cx + ww / 2, y1), vgrad(lighten(col, 0.08), darken(col, 0.15), y1 - h * 0.065, y1), bv=0.005, gl=0.1, sh=0.3)
    by = base - h * 0.195
    S(cv, rect(cx - w / 2, by - h * 0.18, cx + w / 2, by), vgrad(lighten(col, 0.08), darken(col, 0.18), by - h * 0.18, by), bv=0.006, gl=0.15, sh=0.3)
    D(cv, rarch(cx, by - h * 0.10, w * 0.24, by), '#2a1810', depth=-1)
    y0, top = by - h * 0.18, base - h * 0.88
    pts = [(cx + (w / 2) * (1 - 0.82 * t ** 1.6), y0 - (y0 - top) * t) for t in np.linspace(0, 1, 18)]
    body = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, body, hgrad(lighten(col, 0.18), darken(col, 0.25), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.2, sh=0.35)
    for k in range(1, tiers):
        t = k / tiers
        y = y0 - (y0 - top) * t
        hw = (w / 2) * (1 - 0.82 * t ** 1.6)
        D(cv, rect(cx - hw, y - 0.004, cx + hw, y + 0.004) * body, darken(col, 0.3))
        D(cv, ells([(cx + hw * k2, y + (y0 - top) / tiers * 0.5, w * 0.03, (y0 - top) / tiers * 0.25) for k2 in (-0.6, 0.0, 0.6)]) * body, darken(col, 0.4), depth=-1)
    thin(cv, line([(cx, top + 0.01), (cx, base - h)], mw(0.012, 0.005)), tip, sh=0.1)


def bell_stupa(cv, cx, base, h, w, col=GOLD, terraces=3, hti=True, dome=False):
    """A Burmese bell-shaped stupa: square terraces, the bell, rings, the banana bud and the hti umbrella.
    dome=True: the full-shouldered Shwedagon bell (Global Vipassana Pagoda)."""
    y = base
    for i in range(terraces):
        ww = w * (1.0 - 0.1 * i)
        th = h * 0.06
        S(cv, rect(cx - ww / 2, y - th, cx + ww / 2, y), vgrad(lighten(col, 0.15), darken(col, 0.2), y - th, y), bv=0.005, gl=0.5, sh=0.3)
        y -= th
    bh = h * 0.36
    bw = w * 0.36
    if dome:
        pts = [(cx + bw * (0.42 + 0.58 * max(0.0, 1 - t ** 1.8) ** 0.55) + w * 0.05 * (1 - t) ** 4, y - bh * t) for t in np.linspace(0, 1, 18)]
    else:
        pts = [(cx + bw * (1.0 - 0.55 * t ** 0.7) + w * 0.06 * (1 - t) ** 3, y - bh * t) for t in np.linspace(0, 1, 14)]
    S(cv, poly(pts + [(2 * cx - x, yy) for x, yy in pts[::-1]]), rgrad(cx - bw * 0.4, y - bh * 0.6, bw * 2, lighten(col, 0.4), darken(col, 0.3)), bv=bw * 0.15, gl=0.8, sh=0.35)
    y -= bh
    rw = bw * 0.45
    for i in range(3):                                     # the rings
        S(cv, ell(cx, y - h * 0.025 * i, rw * (1 - 0.15 * i), h * 0.018), col, bv=0.004, gl=0.7, sh=0.1)
    y -= h * 0.06
    pts = [(cx + rw * 0.85 * (1 - t) ** 0.8 * (1 + 0.25 * math.sin(math.pi * t * 0.8)), y - h * 0.38 * t) for t in np.linspace(0, 1, 14)]
    S(cv, poly(pts + [(2 * cx - x, yy) for x, yy in pts[::-1]]), hgrad(lighten(col, 0.3), darken(col, 0.25), cx - rw, cx + rw), bv=rw * 0.2, gl=0.8, sh=0.2)
    top = y - h * 0.38
    if hti:
        S(cv, poly([(cx - rw * 0.55, top + h * 0.05), (cx, top - h * 0.02), (cx + rw * 0.55, top + h * 0.05)]), lighten(col, 0.1), bv=0.004, gl=0.8, sh=0.1)
        thin(cv, line([(cx, top), (cx, base - h)], mw(0.008, 0.003)), lighten(col, 0.2), sh=0)
        glowdot(cv, cx, base - h, mw(0.012, 0.006), '#fff8e0', 0.6)


def junk(cv, cx, wl, s, d=1, hull='#6a3a22', sail='#b8582a'):
    """A Chinese junk with battened lug sails; s = length."""
    L = s
    S(cv, poly([(cx - d * L * 0.50, wl - L * 0.24), (cx - d * L * 0.40, wl - L * 0.09), (cx + d * L * 0.40, wl - L * 0.10), (cx + d * L * 0.52, wl - L * 0.17),
                (cx + d * L * 0.36, wl + L * 0.03), (cx - d * L * 0.42, wl + L * 0.03)]), vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - L * 0.24, wl), bv=0.008, gl=0.3, sh=0.25)
    D(cv, rect(min(cx - d * L * 0.40, cx + d * L * 0.40), wl - L * 0.07, max(cx - d * L * 0.40, cx + d * L * 0.40), wl - L * 0.05), '#c8a030')
    for m, hh, ww in ((-0.30, 0.42, 0.13), (0.02, 0.62, 0.19), (0.30, 0.46, 0.14)):
        mx = cx + d * m * L
        thin(cv, line([(mx, wl - L * 0.09), (mx, wl - L * hh - L * 0.04)], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
        y0, y1 = wl - L * hh, wl - L * 0.14
        sm = poly([(mx - d * ww * L * 0.7, y0 + L * 0.02), (mx + d * ww * L * 0.45, y0), (mx + d * ww * L * 0.5, y1), (mx - d * ww * L * 0.8, y1)])
        S(cv, sm, vgrad(lighten(sail, 0.1), darken(sail, 0.15), y0, y1), bv=0.006, gl=0.2, sh=0.2, ol=0.5)
        cv.over(darken(sail, 0.45), lines([((mx - ww * L, y), (mx + ww * L, y)) for y in np.arange(y0 + L * 0.06, y1, L * 0.06)], mw(0.006, 0.0025)) * sm * 0.8)


def stone_lion(cv, x, base, s, d=1, col='#c8b8a0'):
    """A seated stone lion on a pedestal (the Solani aqueduct's lions); s = total height."""
    S(cv, rect(x - s * 0.26, base - s * 0.26, x + s * 0.26, base), vgrad(lighten(col, 0.05), darken(col, 0.25), base - s * 0.26, base), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(x - s * 0.29, base - s * 0.29, x + s * 0.29, base - s * 0.25), lighten(col, 0.08), bv=0.004, sh=0.2)
    py = base - s * 0.29
    thin(cv, line(bez((x - d * s * 0.16, py - s * 0.04), (x - d * s * 0.32, py - s * 0.10), (x - d * s * 0.26, py - s * 0.26), 8), mw(0.014, 0.006)), col, sh=0.1)   # tail
    S(cv, union(ell(x - d * s * 0.06, py - s * 0.12, s * 0.15, s * 0.12),                                                          # haunch
                poly([(x - d * s * 0.16, py), (x - d * s * 0.14, py - s * 0.20), (x + d * s * 0.02, py - s * 0.50), (x + d * s * 0.16, py - s * 0.46), (x + d * s * 0.16, py)])),
      vgrad(lighten(col, 0.1), darken(col, 0.15), py - s * 0.5, py), bv=0.02, gl=0.3, sh=0.35)
    S(cv, union(rect(x + d * s * 0.06 - s * 0.04, py - s * 0.32, x + d * s * 0.06 + s * 0.04, py), rect(x + d * s * 0.04, py - s * 0.03, x + d * s * 0.20, py) if d > 0 else
                rect(x - s * 0.20, py - s * 0.03, x - s * 0.04, py)), lighten(col, 0.05), bv=0.01, gl=0.3, sh=0.2)         # foreleg and paw
    mane = union(*[ell(x + d * s * 0.08 + s * 0.15 * math.cos(a), py - s * 0.55 + s * 0.16 * math.sin(a), s * 0.06) for a in np.linspace(0, 2 * math.pi, 11)[:-1]],
                 ell(x + d * s * 0.08, py - s * 0.55, s * 0.16, s * 0.17))
    S(cv, mane, rgrad(x + d * s * 0.04, py - s * 0.62, s * 0.24, darken(col, 0.05), darken(col, 0.35)), bv=0.02, gl=0.3, sh=0.3)   # the curled mane
    S(cv, ell(x + d * s * 0.14, py - s * 0.53, s * 0.085, s * 0.09), lighten(col, 0.1), bv=0.015, gl=0.3, sh=0.15)              # face
    S(cv, ell(x + d * s * 0.20, py - s * 0.49, s * 0.05, s * 0.04), lighten(col, 0.15), bv=0.01, gl=0.3, sh=0.1)               # muzzle
    D(cv, union(ell(x + d * s * 0.15, py - s * 0.57, s * 0.014), ell(x + d * s * 0.235, py - s * 0.505, s * 0.012)), '#3a3028')
    D(cv, line([(x + d * s * 0.17, py - s * 0.465), (x + d * s * 0.23, py - s * 0.47)], mw(0.006, 0.0025)), '#3a3028')


def kite(cv, x, y, s, col, tail='#f4f0e6', anchor=None):
    S(cv, poly([(x, y - s), (x + s * 0.6, y), (x, y + s * 1.1), (x - s * 0.6, y)]), col, bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    thin(cv, line([(x, y + s * 1.1), (x - s * 0.3, y + s * 2.2), (x + s * 0.2, y + s * 3.0)], mw(0.006, 0.002)), tail, sh=0, ol=0.2)
    if anchor:
        cv.over('#3a3a3a', line([(x, y), anchor], mw(0.003, 0.0012)) * 0.6)


def white_shrine(cv, x, base, s, col='#f6f4ee', tip=GOLD):
    """A Kuthodaw kyauksa gu: a small whitewashed cube shrine under a stepped spire."""
    S(cv, rect(x - s * 0.30, base - s * 0.42, x + s * 0.30, base), vgrad(col, darken(col, 0.12), base - s * 0.42, base), bv=s * 0.05, gl=0.3, sh=0.3, ol=0.45)
    D(cv, rarch(x, base - s * 0.26, s * 0.18, base - s * 0.05), '#6a6a70', depth=-1)
    S(cv, poly([(x - s * 0.26, base - s * 0.42), (x - s * 0.08, base - s * 0.80), (x, base - s * 0.96), (x + s * 0.08, base - s * 0.80), (x + s * 0.26, base - s * 0.42)]),
      hgrad(col, darken(col, 0.15), x - s * 0.26, x + s * 0.26), bv=s * 0.05, gl=0.3, sh=0.2, ol=0.45)
    thin(cv, line([(x, base - s * 0.94), (x, base - s * 1.08)], mw(0.008, 0.003)), tip, sh=0)


def chhatri(cv, x, base, s, col='#f2ece2', dome='#f6f2ea'):
    """A small domed kiosk on four posts."""
    for k in (-0.34, 0.34):
        S(cv, rect(x + k * s - s * 0.06, base - s * 0.55, x + k * s + s * 0.06, base), col, bv=0.003, gl=0.2, sh=0.2, ol=0.4)
    S(cv, rect(x - s * 0.5, base - s * 0.66, x + s * 0.5, base - s * 0.55), col, bv=0.004, sh=0.2)
    S(cv, ell(x, base - s * 0.66, s * 0.36, s * 0.34) * band(-9, base - s * 0.655), dome, bv=s * 0.08, gl=0.5, sh=0.2)
    thin(cv, line([(x, base - s), (x, base - s * 1.12)], mw(0.008, 0.003)), GOLD, sh=0)


# ===================================================================================== Classical
@wonder('classical', 'desert', flank=None, tod='day', people='crowd', ground='#c8a088')
def hz_iron_pillar_of_delhi(cv):
    red, iron = '#b8644a', '#3a3634'
    cv.over(vgrad('#d8b49a', '#a07862', 0.80, 1.0), band(0.80, 1.02))
    cv.over('#8a6050', lines([((x, 0.80), (0.5 + (x - 0.5) * 1.8, 1.02)) for x in np.arange(L0, L1, 0.07)] + [((L0, y), (L1, y)) for y in (0.84, 0.89, 0.95)], mw(0.004, 0.002)) * band(0.80, 1.02) * 0.4)
    # the colonnades of carved pillars either side
    for (a, b) in ((L0, 0.20), (0.80, L1)):
        S(cv, rect(a, 0.50, b, 0.54), lighten(red, 0.05), bv=0.004, sh=0.25)
        for x in np.arange(a + 0.02, b, 0.06):
            S(cv, rect(x - 0.013, 0.54, x + 0.013, 0.82), vgrad(lighten(red, 0.1), darken(red, 0.2), 0.54, 0.82), bv=0.006, gl=0.15, sh=0.3)
            D(cv, union(rect(x - 0.018, 0.60, x + 0.018, 0.62), rect(x - 0.018, 0.70, x + 0.018, 0.72)), darken(red, 0.15))
    # the ruined screen behind, its great pointed arch open to the sky
    scr = sub(poly([(0.22, 0.86), (0.22, 0.26), (0.30, 0.22), (0.36, 0.25), (0.44, 0.20), (0.56, 0.21), (0.66, 0.24), (0.72, 0.21), (0.78, 0.27), (0.78, 0.86)]),
              parch(0.50, 0.46, 0.30, 0.90, rise=0.20))
    S(cv, scr, vgrad(lighten(red, 0.1), darken(red, 0.25), 0.2, 0.86), bv=0.008, gl=0.15, sh=0.35)
    rockfx(cv, scr, red, 0.3, 24)
    cv.over(darken(red, 0.35), lines([((0.22, y), (0.78, y)) for y in (0.30, 0.34, 0.60, 0.64)], mw(0.006, 0.0025)) * scr * 0.5)
    D(cv, sub(parch(0.50, 0.46, 0.34, 0.90, rise=0.23), parch(0.50, 0.46, 0.30, 0.90, rise=0.20)), darken(red, 0.12))
    # the iron pillar: a smooth dark shaft, the fluted bell capital, the square abacus
    S(cv, rect(0.42, 0.84, 0.58, 0.90), '#c8b4a0', bv=0.004, sh=0.35)
    S(cv, poly([(0.473, 0.86), (0.478, 0.27), (0.522, 0.27), (0.527, 0.86)]), hgrad('#6a6664', '#1e1c1c', 0.47, 0.53), bv=0.012, gl=0.7, sh=0.4)
    bell_m = poly([(0.462, 0.275), (0.470, 0.235), (0.488, 0.215), (0.512, 0.215), (0.530, 0.235), (0.538, 0.275)])
    S(cv, bell_m, hgrad('#6a6664', '#1e1c1c', 0.46, 0.54), bv=0.008, gl=0.7, sh=0.2)
    cv.over('#141212', lines([((x, 0.22), (x + (x - 0.5) * 0.4, 0.27)) for x in np.arange(0.474, 0.53, 0.01)], mw(0.004, 0.0015)) * bell_m * 0.6)
    S(cv, union(rect(0.476, 0.195, 0.524, 0.215), rect(0.468, 0.17, 0.532, 0.195)), iron, bv=0.006, gl=0.6, sh=0.2)
    cv.add('#ffffff', blur(line([(0.488, 0.30), (0.490, 0.82)], 0.004), 0.004) * 0.25)


@wonder('classical', 'country', flank=None, tod='day', people='none', ground='#4a8a3a')
def hz_ajanta_caves(cv):
    rock, deep = '#b08050', '#2a1a14'
    if not ICON:                                         # the horseshoe gorge: the cliff curving round, the Waghora far below
        cv.over(vgrad('#5a9a5a', '#2a5a2a', 0.80, 1.0), band(0.82, 1.02))
        cv.over(vgrad('#6aa0a8', '#2a6a6a', 0.88, 1.0), poly([(L0, 0.92), (L1, 0.90), (L1, 0.97), (L0, 0.99)]))
    cliff = poly([(L0, 0.16), (0.2, 0.12), (0.5, 0.10), (0.8, 0.12), (L1, 0.16), (L1, 0.84), (L0, 0.86)]) if not ICON else rect(-0.1, 0.10, 1.1, 0.90)
    S(cv, cliff, vgrad(lighten(rock, 0.06), darken(rock, 0.25), 0.1, 0.9), bv=0.01, gl=0.05, sh=0.3)
    rockfx(cv, cliff, rock, 0.35, 12)
    cv.over(darken(rock, 0.3), lines([((L0, y), (L1, y + 0.01)) for y in (0.20, 0.30, 0.82)], mw(0.008, 0.003)) * cliff * 0.5)
    cv.over(vgrad('#5a8a3a', '#3a6a2a', 0.06, 0.16), poly([(L0, 0.06), (L1, 0.06), (L1, 0.15), (L0, 0.17)]) if not ICON else band(0.0, 0.11))
    if not ICON:                                         # the row of pillared cave fronts along the curve
        cv.mul((np.clip((XN - 1.02) / 0.25, 0, 1) + np.clip((-0.02 - XN) / 0.25, 0, 1)) * cliff, 0.35)   # the cliff curving away round the gorge
        for x in list(np.arange(XMIN + 0.03, -0.01, 0.065)) + list(np.arange(1.04, XMAX, 0.065)):
            f = min(1.0, abs(x - 0.5) / 0.75)
            y, sc = 0.60 - 0.12 * (f - 0.66), 1.0 - 0.35 * (f - 0.66) / 0.34
            hw, hh = 0.028 * sc, 0.09 * sc
            D(cv, rect(x - hw, y - hh, x + hw, y), deep, depth=-1)
            for k in (-0.6, 0.0, 0.6):
                S(cv, rect(x + k * hw - 0.005 * sc, y - hh, x + k * hw + 0.005 * sc, y), lighten(rock, 0.1), bv=0.003, sh=0.2, ol=0.4)
            S(cv, rect(x - hw * 1.25, y - hh - 0.014 * sc, x + hw * 1.25, y - hh), lighten(rock, 0.08), bv=0.003, sh=0.2)
    # the chaitya front: the great horseshoe window over a pillared porch
    S(cv, union(rect(0.20, 0.22, 0.80, 0.88), ell(0.50, 0.40, 0.30, 0.22) * band(-9, 0.40)), vgrad(lighten(rock, 0.14), darken(rock, 0.1), 0.18, 0.88), bv=0.014, gl=0.15, sh=0.4)
    hs = union(ell(0.50, 0.40, 0.17, 0.15) * band(-9, 0.40), rect(0.33, 0.40, 0.67, 0.50))
    S(cv, sub(union(ell(0.50, 0.40, 0.21, 0.19) * band(-9, 0.40), rect(0.29, 0.40, 0.71, 0.52)), hs), lighten(rock, 0.2), bv=0.012, gl=0.2, sh=0.2)
    D(cv, hs, deep, depth=-1)
    cv.over('#7a5a3a', lines([((0.50, 0.50), (0.50 + 0.17 * math.cos(math.radians(a)), 0.40 - 0.15 * math.sin(math.radians(a)))) for a in range(15, 170, 15)], mw(0.008, 0.003)) * hs * 0.8)
    cv.over('#7a5a3a', arc(0.50, 0.40, 0.10, 0.09, 180, 360, mw(0.008, 0.003)) * 0.8)
    # the porch: pillars, the doorway, murals glowing in the shadow
    D(cv, rect(0.26, 0.60, 0.74, 0.88), deep, depth=-1)
    cv.over('#2a5a8a', rect(0.28, 0.63, 0.40, 0.80) * 0.55)
    cv.over('#3a7a4a', rect(0.60, 0.63, 0.72, 0.80) * 0.55)
    cv.over('#b8582a', union(ell(0.34, 0.72, 0.03, 0.025), ell(0.66, 0.70, 0.03, 0.03)) * 0.8)
    cv.over('#e8c070', union(ell(0.32, 0.67, 0.012), ell(0.68, 0.66, 0.012)) * 0.9)
    D(cv, rect(0.44, 0.66, 0.56, 0.88), '#140a06', depth=-1)
    cv.add('#ffd890', blur(poly([(0.44, 0.66), (0.56, 0.66), (0.62, 0.88), (0.38, 0.88)]), 0.02) * 0.25)
    for x in (0.27, 0.42, 0.58, 0.73):
        S(cv, rect(x - 0.02, 0.58, x + 0.02, 0.88), vgrad(lighten(rock, 0.2), rock, 0.58, 0.88), bv=0.008, gl=0.2, sh=0.3)
        S(cv, rect(x - 0.03, 0.58, x + 0.03, 0.61), lighten(rock, 0.15), bv=0.004, sh=0.2)
    S(cv, rect(0.22, 0.55, 0.78, 0.585), lighten(rock, 0.12), bv=0.005, sh=0.3)
    cv.over(darken(rock, 0.3), lines([((x, 0.555), (x, 0.58)) for x in np.arange(0.24, 0.77, 0.025)], mw(0.005, 0.002)) * 0.5)


@wonder('classical', 'country', flank=['palms'], tod='day', ground='#5aa83a', people='none')
def hz_grand_anicut(cv):
    rg = np.random.default_rng(150)
    yh, eye, f, z0, cx = (0.315, 1.55, 1.05, 1.45, 0.5) if not ICON else (0.270, 1.55, 1.00, 1.45, 0.47)
    KS.free_sky(cv, '#3f86cc', '#fdeac6', '#fffaf0', horizon=yh, clouds=0.80, glow_=0.25)
    cv.add('#ffdc9e', np.clip(1 - np.hypot((XN + 0.12) / 0.70, (YN - yh) / 0.20), 0, 1) ** 1.5 * 0.45)
    KS.hills(cv, yh - 0.012, '#9ab6c4', 0.030, 5)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    can, tone = g3_canopy()
    top, up_ = 0.36, 0.30
    weir = [(-4.2, 2.0), (-2.45, 3.15), (-0.75, 4.25), (0.90, 5.15), (2.15, 6.45), (2.85, 7.95), (4.7, 9.9)]
    bank = [(-0.30, 1.1), (0.20, 2.0), (0.88, 2.95), (1.95, 4.05), (2.95, 5.6), (3.6, 7.4), (4.6, 9.3), (6.6, 12.5), (9.0, 20.0)]

    def dw(gx, gz):
        d, a = g3_way(gx, gz, weir, 26, True)
        return d, a * 12.6

    def db(gx, gz):
        return g3_way(gx, gz, bank, 16, True)[0]

    def shore(gx, gz):
        return gz - (12.2 + 0.9 * KS.samp(t0, gx * 0.05, gx * 0 + 0.5) + 0.05 * gx)

    big = np.random.default_rng(12).random(4096).astype(np.float32)

    def boulders(gx, gz, d):
        """the rough stones, only where the dam is: flat tops, each one tilted a little"""
        k = (d > -0.45) & (d < 1.35)
        lump, num = np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.int32)
        q = g3_cells(gx[k], gz[k], 0.235, 12, 44, 60)
        n_ = q[2] % 4096
        t = 6.283 * big[(n_ * 3 + 1) % 4096]
        dome = np.clip(1 - (q[0] / 0.190) ** 2, 0, 1) ** 0.55
        flat = 0.60 + 0.40 * big[(n_ * 5 + 2) % 4096] + 2.6 * ((gx[k] - q[3]) * np.cos(t) + (gz[k] - q[4]) * np.sin(t))
        lump[k], num[k] = np.clip(np.minimum(dome, flat), 0, 1), q[2]
        return lump, num

    def fall(a, d):
        """the river comes down over three rough steps: how deep it has fallen, and the place between two steps (0..1)"""
        e = np.maximum(d - 0.15 + 0.06 * KS.samp(t1, a * 0.33, a * 0 + 0.7), 0)
        q = np.minimum(e, 0.86) / 0.285
        n_ = np.floor(q)
        return (n_ + KS.step(0.0, 0.40, q - n_)) * 0.1225, (q - n_) * (e > 0)

    def river(a, d):
        """where the river goes over the dam in sheets"""
        return KS.step(-0.42, 0.02, np.sin(a * 1.75 + 0.9) + 0.45 * np.sin(a * 4.1 + 2.0) + 0.55 * KS.samp(t1, a * 0.30, d * 0.05))

    def hf(gx, gz):
        d, a = dw(gx, gz)
        b = db(gx, gz)
        lump, num = boulders(gx, gz, d)
        fl = river(a, d)
        lump = lump * KS.step(-0.35, -0.10, d) * KS.step(1.25, 0.95, d) * (1 - 0.97 * fl * (big[num % 4096] < 0.74))
        face = np.where(d < 0, top + d * 0.9, top - np.maximum(d - 0.17, 0) * 0.43 * (1 - fl) - fall(a, d)[0] * fl) + (0.030 + 0.080 * big[num % 4096]) * lump
        h = np.where(d < 0, np.maximum(face, up_), np.maximum(face, 0.0))
        s = shore(gx, gz)
        far = np.maximum(up_ + np.minimum(0.10, s * 0.22) + KS.step(0.5, 1.2, s) * (0.05 + 0.62 * KS.samp(can, gx / 11.0, gz / 11.0)) * np.clip(0.75 + 0.45 * KS.samp(t0, gx * 0.10, gz * 0.10), 0.25, 1.6), 0)
        h = np.where((s > 0) & (d < 0), far, h)
        near = KS.step(5.4, 4.2, gz)                                                    # stone steps where people bathe, further on a green bank
        ghat = np.minimum(0.385, (np.floor(np.maximum(b, 0) / 0.135) + 1) * 0.077) + 0.004 * KS.samp(t2, gx * 0.8, gz * 0.8)
        soil = np.minimum(0.42, b * 0.55 + 0.05 * KS.samp(t1, gx * 0.25, gz * 0.25)) + KS.step(1.5, 2.4, b) * KS.step(6.5, 8.0, gz) * (0.60 * KS.samp(can, gx / 11.0, gz / 11.0))
        return np.where(b > 0, np.maximum(h, soil + (ghat - soil) * near), h).astype(np.float32)
    cam = G3(hf, yh, eye, f, cx, z0, 60.0, sun=(-0.74, 0.52, -0.22), reach=2.2, steps=20, soft=0.12, ao=0.18)
    gx, gz = cam.gx, cam.gz
    d, a = dw(gx, gz)
    b, s_ = db(gx, gz), shore(gx, gz)
    n1, n2 = KS.samp(t2, gx * 0.5, gz * 0.5), KS.samp(t3, gx * 1.7, gz * 1.7)
    lump, num = boulders(gx, gz, d)
    tn = big[num % 4096]
    rock = KS.lerp3('#8a7866', '#dccaa8', np.clip(0.10 + 0.75 * big[(num * 7 + 5) % 4096] + 0.05 * n1, 0, 1)) * (0.62 + 0.38 * KS.step(0.05, 0.60, lump))[..., None]
    rock = KS.lerp3(rock, '#5c6a44', 0.45 * KS.step(0.4, 1.4, n1) * (d > 0.1))
    isl = (d > -0.40) & (b <= 0) & (d < 1.4) & (s_ <= 0)
    flow = river(a, d)
    strand = 0.60 * KS.samp(t3, a * 1.0, d * 0.030) + 0.55 * KS.samp(t2, a * 0.40, d * 0.045)          # drawn out along the fall
    bare = KS.step(0.50, 0.66, tn) * KS.step(0.35, 0.62, lump)
    sheet = np.clip(flow * np.clip(0.95 + 0.16 * strand, 0, 1) * (1 - 0.92 * np.maximum(bare * (1 - flow), KS.step(0.72, 0.76, tn) * KS.step(0.45, 0.75, lump))), 0, 1) * KS.step(0.02, 0.20, d) * KS.step(1.35, 1.0, d) * isl
    wash = KS.step(-0.35, -0.12, d) * KS.step(0.32, 0.12, d) * flow * isl                       # the smooth green tongue on the crest
    alb = KS.lerp3('#5f8f7a', rock, isl.astype(np.float32))
    alb = KS.lerp3(alb, '#8fb8a4', 0.55 * wash * (1 - bare))
    alb = KS.lerp3(alb, KS.lerp3('#7db4c0', '#f6faf8', np.clip(0.70 + 0.36 * strand - 0.25 * KS.step(0.25, 0.0, d), 0, 1)), 0.95 * blur(sheet, 0.0022))
    wood = KS.lerp3('#2f6230', '#7fae48', np.clip(KS.samp(tone, gx / 11.0, gz / 11.0) + 0.1 * n1, 0, 1))
    alb = KS.lerp3(alb, KS.lerp3(KS.lerp3('#8aa84a', '#b8b868', np.clip(0.5 + 0.2 * n1, 0, 1)), wood, KS.step(0.4, 0.9, s_)), ((s_ > 0) & (d < 0) & (b <= 0)).astype(np.float32))
    ts, js = g3_stones((0.75 * gz + 0.66 * gx) / 0.42, b / 0.135, 21, 0.8, 2.6)
    ghat = KS.lerp3('#b09a7c', '#f0dfba', np.clip(0.20 + 0.6 * ts + 0.12 * n2, 0, 1)) * (0.60 + 0.40 * KS.step(0.02, 0.12, js))[..., None]
    pave = KS.lerp3('#c09a68', '#e8cc98', np.clip(0.5 + 0.2 * n1 + 0.10 * n2, 0, 1))
    ghat = KS.lerp3(ghat, pave, KS.step(0.85, 1.25, b + 0.08 * n1))
    grn = KS.lerp3(KS.lerp3('#6c9a3c', '#b4c25c', np.clip(0.5 + 0.2 * n1 + 0.1 * n2, 0, 1)), wood, KS.step(1.6, 2.4, b) * KS.step(6.5, 8.0, gz))
    alb = KS.lerp3(alb, KS.lerp3(grn, ghat, KS.step(5.4, 4.2, gz)), (b > 0).astype(np.float32))
    col = cam.lit(alb, '#fff0c8', '#b2c6dc', 1.04, 0.74)
    ph = fall(a, d)[1]                                                                  # white where the water falls, green glass on the steps, froth at the foot of each
    steep = KS.step(0.0, 0.05, ph) * KS.step(0.56, 0.40, ph)
    froth = KS.step(0.36, 0.44, ph) * KS.step(0.92, 0.55, ph)
    white = 0.16 + 0.66 * steep + 0.50 * froth + (0.20 + 0.10 * steep) * strand
    glass = KS.lerp3('#4f9698', '#ffffff', np.clip(white, 0, 1)) * (0.70 + 0.36 * cam.sh)[..., None]
    col = KS.lerp3(col, np.clip(glass, 0, 1), 0.97 * blur(sheet, 0.0016))
    air = KS.lerp3('#cbdce4', '#fdebc8', np.clip(0.75 - 0.8 * XN, 0, 1))
    fog = np.clip(cam.fog(30.0, 1.3), 0, 0.85)
    cam.put(cv, KS.lerp3(col, air, fog))
    hf0 = lambda x, z: float(cam.hf(np.float32([[x]]), np.float32([[z]]))[0, 0])
    k_ = lambda z: float(np.clip(1 - math.exp(-(z / 30.0) ** 1.3), 0, 0.85))
    upper = ((d < 0) & (cam.h <= up_ + 0.0015) & (s_ <= 0) & (b <= 0)).astype(np.float32) * cam.land
    lower = ((d > 0) & (cam.h <= 0.0015) & (b <= 0)).astype(np.float32) * cam.land
    # ------------------------------------------------------------ the tower of the temple over the palm groves of the far bank
    r2 = np.random.default_rng(31)
    P = lambda x, h, z: cam.p(x, h, z)
    gz_, gx_, gh = (24.0, -5.6, 6.6) if not ICON else (17.0, -3.7, 5.0)
    X, Y = P(gx_, up_ + 0.10, gz_)
    cam.stand(cv, gz_, lambda: g3_gopuram(cv, X, Y, gh * f / gz_, '#eadfd0', 0.16))
    things = []
    for i in range(30 if not ICON else 9):
        z = 13.4 + 5.5 * r2.random()
        x = (-0.80 + 1.55 * (i + 0.8 * r2.random()) / 30.0) * z / f if not ICON else (-0.5 + 1.05 * (i + 0.5 * r2.random()) / 9.0) * z / f
        px = cx + f * x / z
        if abs(px - X) < 0.065:
            continue
        x += 0.35 * (r2.random() - 0.5)
        things.append((z, x, 1.25 + 1.75 * r2.random() ** 1.3, 0.34 * (r2.random() - 0.5)))
    for (z, x, h, l) in sorted(things, reverse=True):
        px, py = P(x, up_ + 0.10, z)
        cam.stand(cv, z, lambda: g3_palm(cv, px, py, h * f / z, l, seed=int(z * 100) % 997, size=0.42, leaf=mix('#5c9a3c', '#d4dcc8', k_(z)), trunk=mix('#a88a64', '#d4dcc8', k_(z)), nf=12, nuts=False))
    side = [(9.6, 5.9, 2.5, 'palm'), (8.2, 4.75, 2.2, 'palm'), (7.6, 5.2, 1.9, 'tree'), (6.9, 4.55, 2.4, 'palm'), (5.7, 3.75, 2.3, 'palm')] if not ICON else [(8.6, 4.75, 2.4, 'palm'), (6.9, 3.75, 2.2, 'palm')]
    for i, (z, x, h, what) in enumerate(side):
        px, py = P(x, 0.36, z)
        if what == 'palm':
            cam.stand(cv, z, lambda: g3_palm(cv, px, py, h * f / z, (-0.12, 0.05, 0.0, -0.09, 0.03)[i], seed=60 + i, size=0.40, leaf=mix('#5a9a38', '#d4dcc8', k_(z)), trunk=mix('#a88a64', '#d4dcc8', k_(z)), nf=15, nuts=z < 7))
        else:
            cam.stand(cv, z, lambda: g3_tree(cv, px, py, h * f / z, '#4c8a36', seed=i, wide=1.1, stem=0.2, air='#d4dcc8', k=k_(z)))
    # ------------------------------------------------------------ the round boat of hides on the calm water above the dam
    def coracle():
        z = 6.9 if not ICON else 7.2
        X, Y = P(-2.25 if not ICON else -2.15, up_, z)
        u = 0.46 * f / z * (1.0 if not ICON else 1.25)
        g3_s(cv, KP.curve_m([(X - u, Y - 0.26 * u), (X - 0.86 * u, Y + 0.02 * u), (X - 0.45 * u, Y + 0.17 * u), (X + 0.45 * u, Y + 0.17 * u), (X + 0.86 * u, Y + 0.02 * u), (X + u, Y - 0.26 * u), (X, Y - 0.16 * u)]), vgrad('#a87a48', '#5a3a22', Y - 0.3 * u, Y + 0.15 * u), bv=0.10 * u, sh=0.2, ow=0.003)
        g3_s(cv, ell(X, Y - 0.26 * u, u, 0.20 * u), '#c89a60', bv=0.02 * u, sh=0.1, ow=0.003)
        cv.over(rgrad(X, Y - 0.20 * u, u, '#6a4628', '#3c2616'), ell(X, Y - 0.25 * u, 0.88 * u, 0.145 * u))
        s = 1.75 * u
        J = {'h': (0.05, 0.90), 'n': (0.02, 0.79), 'p': (-0.02, 0.48), 'a1': [(0.17, 0.62), (0.31, 0.56)], 'a2': [(0.16, 0.68), (0.28, 0.80)], 'l1': [(0.06, 0.25), (0.05, 0.04)], 'l2': [(-0.08, 0.25), (-0.10, 0.04)]}
        cv.over('#d8b070', KP.tube([(X + 0.42 * u + 0.0, Y - 1.95 * u), (X + 0.62 * u, Y + 0.12 * u)], [0.045 * u, 0.055 * u]))
        g3_fig(cv, X + 0.10 * u, Y - 0.14 * u, s, 1, J, '#8a5434', legc='#fbf4e4', armc='#8a5434', skin='#8a5434', feet='#6a3e26', tw=0.19, mid=lambda: g3_s(cv, ell(X + 0.10 * u + 0.05 * s, Y - 0.14 * u - 0.955 * s, 0.095 * s, 0.055 * s), '#e8583a', bv=0.02 * s, sh=0.1, ow=0.002))
        if not ICON:
            J = {'h': (0.02, 0.70), 'n': (0.0, 0.59), 'p': (-0.02, 0.28), 'a1': [(0.12, 0.42), (0.22, 0.34)], 'a2': [(0.10, 0.40), (0.20, 0.32)], 'l1': [(0.16, 0.30), (0.17, 0.10)], 'l2': [(0.12, 0.30), (0.12, 0.10)]}
            g3_robed(cv, X - 0.46 * u, Y - 0.12 * u, s, 1, J, '#3f9a7a', '#3f9a7a', '#8a5434', hem=0.10, bun=True, low=0.10, sash='#f0c040')
        front = KP.curve_m([(X - u, Y - 0.24 * u), (X - 0.86 * u, Y + 0.02 * u), (X - 0.45 * u, Y + 0.17 * u), (X + 0.45 * u, Y + 0.17 * u), (X + 0.86 * u, Y + 0.02 * u), (X + u, Y - 0.24 * u), (X + 0.6 * u, Y - 0.105 * u), (X, Y - 0.055 * u), (X - 0.6 * u, Y - 0.105 * u)])
        g3_s(cv, front, vgrad('#b88650', '#5a3a22', Y - 0.2 * u, Y + 0.15 * u), bv=0.06 * u, sh=0.1, ow=0.003)
        for t in (-0.6, -0.3, 0.0, 0.3, 0.6):
            cv.mul(KP.tube([(X + t * u, Y - 0.09 * u + 0.10 * abs(t) * -u), (X + 0.9 * t * u, Y + 0.12 * u)], [0.02 * u, 0.02 * u]) * front, 0.35)
    cam.stand(cv, 6.9 if not ICON else 7.2, coracle)
    # ------------------------------------------------------------ people on the crest: two men lever a stone into its place, one brings a basket
    if not ICON:
        for i, (x, z, dd, what) in enumerate(((-0.50, 4.41, 1, 0), (0.10, 4.76, -1, 0), (-1.95, 3.49, 1, 1), (0.48, 4.95, 1, 1))):
            X, Y = P(x, top + 0.03, z)
            s = 0.46 * f / z
            sk = '#7a4a30'
            keep = cv.img.copy()
            if what == 0:
                J = {'h': (0.14, 0.84), 'n': (0.08, 0.74), 'p': (-0.05, 0.46), 'a1': [(0.20, 0.56), (0.36, 0.50)], 'a2': [(0.24, 0.58), (0.42, 0.56)], 'l1': [(0.10, 0.27), (0.06, 0.03)], 'l2': [(-0.12, 0.25), (-0.22, 0.03)]}
                cv.over('#5a3a22', KP.tube([(X + dd * 0.24 * s, Y - 0.66 * s), (X + dd * 0.74 * s, Y - 0.10 * s)], [0.045 * s, 0.055 * s]))
            else:
                J = {'h': (0.03, 0.90), 'n': (0.0, 0.79), 'p': (0.0, 0.48), 'a1': [(0.12, 0.88), (0.06, 1.06)], 'a2': [(-0.10, 0.90), (0.0, 1.06)], 'l1': [(0.09, 0.26), (0.12, 0.03)], 'l2': [(-0.06, 0.26), (-0.15, 0.04)]}
                g3_s(cv, KP.curve_m([(X + 0.03 * dd * s - 0.19 * s, Y - 1.18 * s), (X + 0.03 * dd * s + 0.19 * s, Y - 1.18 * s), (X + 0.03 * dd * s + 0.12 * s, Y - 0.99 * s), (X + 0.03 * dd * s - 0.12 * s, Y - 0.99 * s)], 4), '#f0cc7c', bv=0.004, sh=0.2, ow=0.003)
                cv.over('#a89a86', ell(X + 0.03 * dd * s, Y - 1.19 * s, 0.16 * s, 0.06 * s))
            hx, hy = X + dd * J['h'][0] * s, Y - J['h'][1] * s

            def crown_():
                if what == 0 and i == 0:
                    cv.over('#f4ead4', ell(hx, hy - 0.045 * s, 0.082 * s, 0.050 * s))
                else:
                    cv.over('#1c1410', union(ell(hx - dd * 0.012 * s, hy - 0.040 * s, 0.078 * s, 0.050 * s), ell(hx - dd * 0.050 * s, hy - 0.010 * s, 0.040 * s, 0.050 * s)))
                if what == 1:
                    cv.over('#d8503a', ell(hx, hy - 0.092 * s, 0.075 * s, 0.024 * s))
            g3_fig(cv, X, Y, s, dd, J, sk, legc=('#fbf4e4', '#e8c060', '#d8604a')[i % 3], armc=sk, skin=sk, feet=sk, tw=0.20, mid=crown_)
            cam.z = np.where(g3_new(cv.img, keep), np.minimum(cam.z, np.float32(z)), cam.z)
        X, Y = P(-0.20, top + 0.03, 4.58)
        keep = cv.img.copy()
        g3_s(cv, KP.curve_m([(X - 0.028, Y + 0.002), (X - 0.030, Y - 0.026), (X - 0.004, Y - 0.036), (X + 0.028, Y - 0.028), (X + 0.030, Y + 0.002)], 3), '#e0ccA4', bv=0.006, sh=0.35, ow=0.003)
        cam.z = np.where(g3_new(cv.img, keep), np.minimum(cam.z, np.float32(4.58)), cam.z)
    # ------------------------------------------------------------ the bathers below the falls
    def bather(x, y, s, dd, J, sari, sash, sk, draw=None, man=False, pot=None):
        base = y + 0.50 * s                                                              # they stand in the river up to the hips
        F = lambda a, b: (x + dd * a * s, base - b * s)

        def go():
            if man:
                g3_fig(cv, x, base, s, dd, J, sk, legc='#fbf4e4', armc=sk, skin=sk, feet=sk, tw=0.21, mid=lambda: KP.hair(cv, *F(*J['h']), s, dd, '#1c1410'))
            else:
                g3_robed(cv, x, base, s, dd, J, sari, sari, sk, hem=0.16, bun=True, sash=sash, over=(lambda F_: pot(F)) if pot else None)
        z = f * eye / (y - yh)
        cam.stand(cv, z, lambda: g3_wade(cv, y, go))
        return F
    def brass(F, a, b, r, s, tilt=0.0):
        """a water pot of brass with neck and rim, tilted by so many radians"""
        sn, cs = math.sin(tilt), math.cos(tilt)
        P_ = lambda t, w: F(a + r * (t * sn + w * cs), b + r * (t * cs - w * sn))
        X_, Y_ = F(a, b)
        g3_s(cv, KP.tube([P_(0.6, 0), P_(1.25, 0)], [0.85 * r * s, 0.66 * r * s]), '#c88a30', bv=0.006 * s, sh=0.1, gl=0.5, ow=0.003)
        g3_s(cv, ell(X_, Y_, r * s, 0.90 * r * s), rgrad(X_ - 0.4 * r * s, Y_ - 0.4 * r * s, 1.6 * r * s, '#ffe9a0', '#a8641c'), bv=0.02 * s, sh=0.25, gl=0.7, ow=0.003)
        cv.mul(KP.tube([P_(0.34, -0.90), P_(0.20, 0), P_(0.34, 0.90)], [0.10 * r * s] * 3, bend=0.25), 0.40)
        g3_s(cv, KP.tube([P_(1.28, -0.60), P_(1.28, 0.60)], [0.26 * r * s] * 2), '#ffdc84', bv=0.004 * s, sh=0.1, gl=0.6, ow=0.003)
    rings = []
    if not ICON:
        s = 0.205
        x, y = 0.185, 0.925                                                             # she pours the river over her hair
        J = {'h': (0.03, 0.895), 'n': (0.0, 0.79), 'p': (0.0, 0.48), 'a1': [(0.17, 0.90), (0.16, 1.09)], 'a2': [(0.02, 0.97), (0.10, 1.12)], 'l1': [(0.03, 0.25), (0.03, 0.02)], 'l2': [(-0.03, 0.25), (-0.03, 0.02)]}
        bather(x, y, s, 1, J, '#d8383a', '#f4b83a', '#8e5636', pot=lambda F: (cv.over('#ffffff', KP.tube([F(0.050, 1.09), F(0.044, 1.02), F(0.040, 0.98)], [0.030 * s, 0.055 * s, 0.10 * s]) * 0.85), brass(F, 0.17, 1.14, 0.095, s, -1.95), None)[-1])
        rings.append((x, y, 0.056))
        x, y, s = 0.030, 0.945, 0.205                                                   # he greets the sun
        J = {'h': (0.05, 0.915), 'n': (0.0, 0.80), 'p': (0.0, 0.48), 'a1': [(0.17, 0.72), (0.23, 0.90)], 'a2': [(0.15, 0.70), (0.235, 0.895)], 'l1': [(0.03, 0.25), (0.03, 0.02)], 'l2': [(-0.03, 0.25), (-0.03, 0.02)]}
        bather(x, y, s, -1, J, None, None, '#7e4a2e', man=True)
        rings.append((x, y, 0.050))
        for (x, y, dd, c1) in ((0.290, 0.955, 1, '#e8b040'), (0.398, 0.940, -1, '#5a9ad0')):              # two boys splash each other
            s = 0.150
            J = {'h': (0.02, 0.90), 'n': (0.0, 0.79), 'p': (0.0, 0.48), 'a1': [(0.17, 0.66), (0.30, 0.78)], 'a2': [(0.15, 0.72), (0.27, 0.90)], 'l1': [(0.03, 0.25), (0.03, 0.02)], 'l2': [(-0.03, 0.25), (-0.03, 0.02)]}
            bather(x, y, s, dd, J, None, None, '#8a5434', man=True)
            rings.append((x, y, 0.040))
    # ------------------------------------------------------------ the river
    green = KS.lerp3('#2f7d78', '#5a9a84', np.clip(0.5 + 0.2 * KS.samp(t0, gx * 0.12, gz * 0.12), 0, 1))
    cam.water(cv, upper, KS.lerp3(green, air, 0.5 * fog), up_, amp=0.55, near=0.58, far=0.95, big=1.0)
    w = cam.water(cv, lower, KS.lerp3('#2f8078', '#6fb8a0', np.clip(0.5 + 0.25 * KS.samp(t0, gx * 0.3, gz * 0.3), 0, 1)), 0.0, amp=0.85, near=0.30, far=0.72, big=0.8, glint=0.22, gcol='#fff8e0')
    foot = 0.84
    foam = np.clip(np.exp(-((d - foot - 0.03) / 0.13) ** 2) * flow * 1.25, 0, 1) + KS.step(0.30, 1.2, KS.samp(t1, gx * 0.42, gz * 0.30) + 0.30 * n1) * np.exp(-np.maximum(d - foot, 0) / 0.50) * flow * 0.75
    foam = np.clip(foam * (0.72 + 0.30 * KS.samp(t2, gx * 0.9, gz * 0.7)), 0, 1) * KS.step(0.13, 0.03, cam.h) * KS.step(0.55, 0.72, d) * (b <= 0) * cam.land * cam.free()
    cv.over(KS.lerp3('#cfe6e4', '#ffffff', np.clip(foam, 0, 1)), blur(foam, 0.0022) * 0.92)
    cv.add('#ffffff', blur(np.clip(np.exp(-((d - foot) / 0.22) ** 2) * flow, 0, 1) * (b <= 0) * (d > 0), 0.012) * 0.20 * cam.free())                     # spray
    cv.mul(blur((b > 0).astype(np.float32), 0.008) * lower, 0.35)
    cv.mul(np.clip(blur(upper, 0.002) - blur(upper, 0.007), 0, 1) * upper, 0.4)
    for (x, y, r) in rings:
        for k in (1.0, 1.65):
            cv.add('#ffffff', ring(x, y + 0.002, r * k, r * k * 0.30, 0.0022) * (0.55 if k == 1 else 0.28) * lower)
    if not ICON:
        for i in range(34):                                                             # drops between the boys
            t = r2.random()
            x = 0.319 + 0.055 * t + 0.01 * r2.random()
            y = 0.90 - 0.075 * math.sin(math.pi * t) + 0.03 * (r2.random() - 0.5)
            cv.add('#ffffff', ell(x, y, 0.0022 + 0.0022 * r2.random()) * 0.9)
    # ------------------------------------------------------------ the elephant brings the next stone
    ex, eb, u = (1.005, 0.945, 0.345) if not ICON else (0.700, 0.955, 0.40)
    cv.mul(blur(KP.curve_m([(ex - 0.62 * u, eb - 0.01), (ex - 0.2 * u, eb - 0.05), (ex + 0.9 * u, eb - 0.045), (ex + 1.15 * u, eb + 0.012), (ex + 0.4 * u, eb + 0.035), (ex - 0.5 * u, eb + 0.028)]), 0.012), 0.50)

    def block(F):
        A, B, C_, D_ = F(0.74, 0.500), F(1.405, 0.475), F(1.420, 0.690), F(0.755, 0.715)
        face_ = poly([A, B, C_, D_])
        g3_s(cv, face_, vgrad('#f0dcb0', '#b89868', D_[1], A[1]), bv=0.012 * u, sh=0.35, ol=0.55, ow=0.005)
        g3_s(cv, poly([D_, C_, F(1.375, 0.745), F(0.725, 0.768)]), '#fff2d0', bv=0.004 * u, sh=0, ol=0.4, ow=0.003)
        for j in range(30):                                                            # marks of the chisel
            a_, b_ = 0.80 + 0.021 * j, 0.535 + 0.13 * ((j * 7) % 10) / 10.0
            cv.mul(KP.tube([F(a_, b_), F(a_ + 0.026, b_ + 0.034)], [0.007 * u, 0.003 * u]) * face_, 0.36)
    F = g3_elephant(cv, ex, eb, u, -1, '#91887f', carry=block, cloth='#b8323a')
    s = 0.60 * u                                                                       # the mahout behind the ears
    mx, my = F(0.27, 1.03)
    J = {'h': (0.05, 0.42), 'n': (0.015, 0.31), 'p': (0.0, 0.03), 'a1': [(0.17, 0.17), (0.32, 0.25)], 'a2': [(0.13, 0.14), (0.24, 0.05)], 'l1': [(0.20, 0.03), (0.13, -0.20)], 'l2': [(0.18, 0.05), (0.15, -0.16)]}
    sk = '#7e4a2e'
    hx, hy = mx - 0.05 * s, my - 0.42 * s

    def turban():
        g3_s(cv, KP.curve_m([(hx - 0.095 * s, hy - 0.025 * s), (hx - 0.075 * s, hy - 0.095 * s), (hx + 0.01 * s, hy - 0.125 * s), (hx + 0.095 * s, hy - 0.080 * s), (hx + 0.095 * s, hy - 0.010 * s), (hx, hy - 0.045 * s)], 5), '#f4ead4', bv=0.02 * s, sh=0.15, ow=0.003)
        cv.mul(KP.tube([(hx - 0.08 * s, hy - 0.045 * s), (hx, hy - 0.080 * s), (hx + 0.09 * s, hy - 0.05 * s)], [0.006 * s, 0.012 * s, 0.006 * s]), 0.3)
    cv.over('#5a3a22', KP.tube([(mx - 0.27 * s, my - 0.20 * s), (mx - 0.50 * s, my - 0.42 * s)], [0.026 * s, 0.022 * s]))
    cv.over('#c8ccd4', KP.tube([(mx - 0.50 * s, my - 0.42 * s), (mx - 0.60 * s, my - 0.43 * s), (mx - 0.62 * s, my - 0.36 * s)], [0.022 * s, 0.018 * s, 0.010 * s]))
    g3_fig(cv, mx, my, s, -1, J, sk, legc='#fbf4e4', armc=sk, skin=sk, feet=sk, tw=0.21, mid=turban)
    if ICON:
        return
    # ------------------------------------------------------------ a woman comes up the steps with her water pot
    x, y, s = 0.482, 0.975, 0.215
    J = {'h': (0.04, 0.905), 'n': (0.0, 0.795), 'p': (-0.02, 0.50), 'a1': [(0.14, 0.93), (0.05, 1.045)], 'a2': [(-0.12, 0.64), (-0.09, 0.50)], 'l1': [(0.08, 0.27), (0.08, 0.02)], 'l2': [(-0.06, 0.26), (-0.10, 0.02)]}
    g3_wade(cv, y, lambda: g3_robed(cv, x, y + 0.17 * s, s, -1, J, '#2f8f86', '#2f8f86', '#8e5636', hem=0.125, bun=True, sash='#f4c23a', over=lambda F: (g3_s(cv, ell(*F(0.03, 1.015), 0.065 * s, 0.022 * s), '#e8e0d0', bv=0.004, sh=0.15), brass(F, 0.03, 1.115, 0.105, s), None)[-1]))
    for k in (1.0, 1.6):
        cv.add('#ffffff', ring(x, y + 0.002, 0.040 * k, 0.011 * k, 0.0022) * (0.55 if k == 1 else 0.28))


def rings_(cv, crest, wm):
    """Rough stones in the weir crest: their outlines."""
    m = Z()
    for i, x in enumerate(np.arange(L0, L1, 0.03)):
        m = union(m, ring(x + 0.008 * ((i * 7) % 3), crest(x) + 0.004 * ((i * 5) % 3), 0.016, 0.011, mw(0.005, 0.002)))
    cv.over('#4a4a48', m * wm * 0.6)


# ===================================================================================== Medieval
@wonder('medieval', 'desert', flank=None, tod='dusk', people='none', ground='#c8a060')
def hz_kailasa_temple(cv):
    bas, straw = '#6e6a66', '#d8b060'
    cv.fill(vgrad('#5a5450', '#7a726a', 0.0, 1.0))
    # the rim with dry gold grass, the pit walls cut into the hill, their galleries
    cv.over(vgrad(straw, darken(straw, 0.2), 0.0, 0.10), band(-0.1, 0.10))
    grass(cv, 0.05, 0.10, '#a87a30', n=int(30 * (XMAX - XMIN)), h=0.04)
    back = rect(L0, 0.09, L1, 0.50)
    S(cv, back, vgrad(darken(bas, 0.1), darken(bas, 0.3), 0.09, 0.50), bv=0.006, gl=0.05, sh=0, ol=0.4)
    rockfx(cv, back, bas, 0.3, 16)
    for y0, y1 in ((0.20, 0.30), (0.36, 0.47)):
        for x in np.arange(L0 + 0.03, L1, 0.07):
            D(cv, rect(x - 0.022, y0, x + 0.022, y1), '#1e1c1a', depth=-1)
            S(cv, rect(x - 0.006, y0, x + 0.006, y1), darken(bas, 0.05), bv=0.003, sh=0.1, ol=0.3)
    for s in (1, -1):                                        # the side walls closing in
        S(cv, poly([(0.5 - s * 0.6, 0.09), (0.5 - s * 0.44, 0.48), (0.5 - s * 0.44, 1.02), (0.5 - s * 0.8, 1.02)]) if ICON else
          poly([(0.5 - s * 0.95, 0.09), (0.5 - s * 0.78, 0.48), (0.5 - s * 0.78, 1.02), (0.5 - s * 1.2, 1.02)]), vgrad(bas, darken(bas, 0.25), 0.09, 1.0), bv=0.006, gl=0.05, sh=0.2)
    cv.over(vgrad('#8a8278', '#6a645c', 0.48, 1.0), rect(0.06 if ICON else -0.28, 0.48, 0.94 if ICON else 1.28, 1.02))
    # the temple carved from the one rock: plinth with elephants, the stepped vimana, its octagonal crown
    S(cv, rect(0.24, 0.70, 0.76, 0.90), vgrad(lighten(bas, 0.1), darken(bas, 0.15), 0.70, 0.90), bv=0.008, gl=0.15, sh=0.45)
    for x in np.arange(0.28, 0.74, 0.08):                    # the elephant frieze
        S(cv, union(ell(x, 0.83, 0.03, 0.022), rect(x - 0.025, 0.83, x - 0.015, 0.87), rect(x + 0.012, 0.83, x + 0.022, 0.87), line([(x + 0.03, 0.82), (x + 0.036, 0.86)], 0.006)), lighten(bas, 0.08), bv=0.006, gl=0.2, sh=0.2)
    y = 0.70
    for i, (w, h) in enumerate(((0.44, 0.08), (0.38, 0.065), (0.31, 0.06), (0.25, 0.055), (0.19, 0.05))):
        S(cv, rect(0.5 - w / 2, y - h, 0.5 + w / 2, y), vgrad(lighten(bas, 0.14), darken(bas, 0.12), y - h, y), bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[rect(x - 0.008, y - h * 0.8, x + 0.008, y - h * 0.15) for x in np.arange(0.5 - w / 2 + 0.03, 0.5 + w / 2 - 0.02, 0.04)]), darken(bas, 0.3), depth=-1)
        S(cv, union(*[ell(x, y - h, 0.012, 0.01) for x in np.arange(0.5 - w / 2 + 0.02, 0.5 + w / 2, 0.045)]), lighten(bas, 0.12), bv=0.004, sh=0.1)
        y -= h
    S(cv, union(rect(0.44, y - 0.03, 0.56, y), ell(0.50, y - 0.03, 0.08, 0.07) * band(-9, y - 0.028)), rgrad(0.47, y - 0.08, 0.12, lighten(bas, 0.25), darken(bas, 0.2)), bv=0.015, gl=0.3, sh=0.3)
    thin(cv, line([(0.5, y - 0.10), (0.5, y - 0.14)], mw(0.012, 0.005)), lighten(bas, 0.3), sh=0)
    # the victory pillar and a stone elephant in the court
    S(cv, rect(0.13, 0.30, 0.17, 0.92), hgrad(lighten(bas, 0.15), darken(bas, 0.2), 0.13, 0.17), bv=0.008, gl=0.2, sh=0.4)
    S(cv, rect(0.12, 0.28, 0.18, 0.31), lighten(bas, 0.1), bv=0.004, sh=0.2)
    S(cv, union(ell(0.86, 0.84, 0.07, 0.05), ell(0.92, 0.80, 0.035, 0.035), rect(0.80, 0.84, 0.83, 0.92), rect(0.88, 0.84, 0.91, 0.92), line([(0.94, 0.80), (0.95, 0.90)], 0.012)),
      lighten(bas, 0.06), bv=0.015, gl=0.2, sh=0.4)
    cv.add('#ffb060', blur(ell(0.75, 0.45, 0.5, 0.6), 0.1) * 0.25)          # warm evening light
    if not ICON:
        folk(cv, [0.04, 0.09, 0.94, 0.99], 0.97, 0.07, ['#f4f0e6', '#c8382a', '#e8b83a'], head='hair')


@wonder('medieval', 'desert', flank=None, tod='day', people='none')
def hz_rani_ki_vav(cv):
    honey, jade = '#d8a860', '#3a8a7a'
    vx, vy = 0.5, 0.18
    cv.fill(vgrad(darken(honey, 0.45), lighten(honey, 0.05), 0.0, 1.0))
    # the side walls carved with registers of figures, converging down into the well
    for s in (1, -1):
        wall = poly([(0.5 - s * (0.5 - L0), -0.05), (vx - s * 0.06, vy - 0.06), (vx - s * 0.06, vy + 0.06), (0.5 - s * (0.5 - L0), 1.05)])
        S(cv, wall, hgrad(darken(honey, 0.1), darken(honey, 0.45), 0.0, 0.5) if s > 0 else hgrad(darken(honey, 0.4), lighten(honey, 0.02), 0.5, 1.0), bv=0.004, gl=0.05, sh=0, ol=0.4)
        regs = []
        for f in np.linspace(-0.9, 0.9, 13):
            regs.append([(0.5 - s * (0.5 - L0), 0.5 + f * 0.6), (vx - s * 0.06, vy + f * 0.06)])
        cv.over(darken(honey, 0.5), lines(regs, mw(0.006, 0.0025)) * wall * 0.45)
        cv.over(lighten(honey, 0.25), lines([[(p[0][0], p[0][1] + 0.012), (p[1][0], p[1][1] + 0.002)] for p in regs], mw(0.004, 0.0018)) * wall * 0.35)
    # the jade pool far below
    S(cv, rect(vx - 0.07, vy - 0.03, vx + 0.07, vy + 0.07), vgrad('#5ab0a0', '#1a5a50', vy - 0.03, vy + 0.07), bv=0.004, gl=0.6, sh=0, ol=0.5)
    # the pavilions and flights of steps, level after level going down
    for i in range(6, -1, -1):
        s = 1.0 / (1 + 0.75 * i)
        hw = 0.46 * s
        yf = vy + 0.07 + (0.98 - vy - 0.07) * s
        h = 0.36 * s
        if i < 6:                                            # the flight of steps down to the next level
            s2 = 1.0 / (1 + 0.75 * (i + 1))
            yf2 = vy + 0.07 + (0.98 - vy - 0.07) * s2
            st = poly([(vx - hw * 0.9, yf), (vx + hw * 0.9, yf), (vx + 0.46 * s2 * 0.9, yf2), (vx - 0.46 * s2 * 0.9, yf2)])
            S(cv, st, vgrad(lighten(honey, 0.1), darken(honey, 0.2), yf2, yf), bv=0.002, gl=0.05, sh=0, ol=0.3)
            cv.over(darken(honey, 0.4), lines([((vx - hw, y), (vx + hw, y)) for y in np.linspace(yf2, yf, 7)[1:-1]], mw(0.005, 0.002)) * st * 0.6)
        pil = []
        for k in (-0.92, -0.62, -0.30, 0.30, 0.62, 0.92):
            pil.append(rect(vx + k * hw - 0.018 * s, yf - h, vx + k * hw + 0.018 * s, yf))
        S(cv, union(*pil), vgrad(lighten(honey, 0.15), darken(honey, 0.1), yf - h, yf), bv=0.006 * s + 0.002, gl=0.2, sh=0.25)
        for f in (1.0, 0.55):                                # two lintels: two storeys of the pavilion
            S(cv, rect(vx - hw, yf - h * f - 0.022 * s, vx + hw, yf - h * f + 0.008 * s), lighten(honey, 0.08), bv=0.004 * s + 0.001, gl=0.15, sh=0.3)
            cv.over(darken(honey, 0.4), lines([((x, yf - h * f - 0.02 * s), (x, yf - h * f + 0.006 * s)) for x in np.arange(vx - hw, vx + hw, 0.02 * s + 0.004)], mw(0.004, 0.0015)) * 0.35)
    cv.add('#fff4d8', blur(ell(0.5, 0.0, 0.5, 0.25), 0.08) * 0.3)          # soft light falls from above


@wonder('medieval', 'country', flank=None, tod='day', clouds=0.9, people='none', ground='#5aa83a')
def hz_parakrama_samudra(cv):
    rg = np.random.default_rng(1186)
    yh, eye, f, z0 = (0.345, 1.62, 1.05, 1.55) if not ICON else (0.300, 1.45, 0.95, 1.35)
    KS.free_sky(cv, '#3a7ccb', '#fdeac4', '#fffaf0', horizon=yh, clouds=0.92, glow_=0.25)
    cv.add('#ffd99a', np.clip(1 - np.hypot((XN + 0.16) / 0.75, (YN - yh) / 0.20), 0, 1) ** 1.5 * 0.45)
    KS.hills(cv, yh - 0.050, '#8fabc9', 0.070, 4)
    KS.hills(cv, yh - 0.022, '#7f9db4', 0.036, 6)
    KS.hills(cv, yh - 0.004, '#6f9a80', 0.010, 11)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    can, tone = g3_canopy()
    # ------------------------------------------------------------ the great dam in a long double curve, the lake on its left, the rice land on its right
    if not ICON:
        xc, dx = g3_spline([0.8, 1.9, 3.3, 5.0, 7.5, 11.0, 16.0, 24.0, 40.0, 70.0], [-0.30, -0.24, -0.12, 0.18, 0.98, 2.30, 3.10, 1.80, -4.5, -20.0])
        arms = (((1.22, 6.25), (1.40, 5.70), (1.90, 5.25), (2.70, 5.02), (4.60, 4.95)), ((1.62, 5.45), (2.60, 6.00), (3.70, 7.30), (5.60, 10.0), (8.0, 14.0)))
        gate = (0.30, 1.22, 6.05, 7.0)
    else:
        xc, dx = g3_spline([0.8, 1.9, 3.3, 5.0, 7.5, 11.0, 16.0, 24.0, 40.0, 70.0], [-0.66, -0.55, -0.42, -0.10, 0.62, 1.55, 1.90, 0.40, -5.5, -20.0])
        arms = (((0.55, 4.05), (0.80, 3.55), (1.10, 3.15), (1.60, 2.80), (3.0, 2.5)), ((0.86, 3.45), (1.65, 4.2), (2.60, 5.6), (4.0, 8.0), (6.0, 12.0)))
        gate = (0.20, 1.10, 3.95, 4.9)
    crest, low, st = 0.34, -0.335, 0.060

    def sd(gx, gz):
        g = dx(gz)
        return (gx - xc(gz)) / np.sqrt(1 + g * g)

    def fields(gx, gz, d):
        b = (low - 0.030 - 0.085 * np.maximum(d - 0.85, 0) ** 0.8 + 0.055 * KS.samp(t0, gx * 0.16, gz * 0.16)) / st
        L = np.floor(b)
        fr = b - L
        e = (gz + 0.35 * gx + 0.22 * KS.samp(t0, gx * 0.2, gz * 0.2)) / 1.25 + 0.37 * L
        fe = e - np.floor(e)
        bund = np.maximum(KS.step(0.22, 0.08, fr), KS.step(0.050, 0.022, np.minimum(fe, 1 - fe)))
        return L, bund, (L * 37 + np.floor(e) * 101).astype(np.int64) % 4096

    def canal(gx, gz):
        return np.minimum(g3_way(gx, gz, arms[0])[0], 1.45 * g3_way(gx, gz, arms[1])[0])

    def forest(gx, gz, d):
        v = KS.samp(t1, gx * 0.045 + 0.3, gz * 0.045 + 0.1)
        return np.maximum(KS.step(10.5, 14.0, gz + 1.5 * v), KS.step(0.7, 1.1, v) * KS.step(6.5, 8.0, gz)) * KS.step(1.2, 1.8, d)

    def hf(gx, gz):
        d = sd(gx, gz)
        L, bund, _ = fields(gx, gz, d)
        q = canal(gx, gz)
        w = forest(gx, gz, d) * KS.step(0.20, 0.34, q)
        h = L * st + 0.030 * bund
        c = KS.step(0.27, 0.19, q)
        h = h + (np.where(q < 0.135, low - 0.035, low + 0.010) - h) * c
        h = h + w * (0.08 + 0.42 * KS.samp(can, gx / 9.0, gz / 9.0))
        side = np.where(d > 0, crest - np.maximum(d - 0.17, 0) * 0.80, crest - np.maximum(-d - 0.17, 0) * 0.62) + 0.004 * KS.samp(t1, gx * 0.6, gz * 0.6) * (d > 0.1)
        return np.where(d < 0, np.maximum(side, 0.0), np.maximum(side, h)).astype(np.float32)
    cam = G3(hf, yh, eye, f, 0.5, z0, 70.0, sun=(-0.72, 0.56, -0.16), reach=2.2, steps=22, soft=0.12, ao=0.18)
    gx, gz = cam.gx, cam.gz
    d = sd(gx, gz)
    L, bund, num = fields(gx, gz, d)
    q = canal(gx, gz)
    w = forest(gx, gz, d) * KS.step(0.20, 0.34, q)
    n1, n2 = KS.samp(t2, gx * 0.5, gz * 0.5), KS.samp(t3, gx * 1.7, gz * 1.7)
    kind = np.random.default_rng(5).random((4096, 2)).astype(np.float32)[num]
    wet = kind[..., 0] < 0.60
    rice = np.where((kind[..., 0] < 0.86)[..., None], KS.lerp3('#6fae34', '#b4d84a', np.clip(0.5 + 0.7 * (kind[..., 1] - 0.5) + 0.12 * n1, 0, 1)), KS.lerp3('#c8b440', '#ecd66a', np.clip(0.5 + 0.15 * n1, 0, 1)))
    rows = np.sin((gz + 0.35 * gx) * 74) * np.sin((gx - 0.35 * gz) * 74)
    rice = rice * (1 + 0.16 * rows * KS.step(8, 5, gz) + 0.05 * n2)[..., None]
    alb = KS.lerp3(rice, KS.lerp3('#6f8a34', '#a8b04c', np.clip(0.5 + 0.2 * n2, 0, 1)), bund)
    alb = KS.lerp3(alb, KS.lerp3('#b48a58', '#d8b884', np.clip(0.5 + 0.2 * n2, 0, 1)), KS.step(0.26, 0.20, q))
    alb = KS.lerp3(alb, KS.lerp3('#2c5c2a', '#74a044', np.clip(KS.samp(tone, gx / 9.0, gz / 9.0) + 0.1 * n1, 0, 1)), w)
    side = np.where(d > 0, crest - (d - 0.17) * 0.80, 9)
    slope = (d > 0) & (cam.h <= side + 0.03) & (cam.h > low + 0.02)
    alb = KS.lerp3(alb, KS.lerp3('#7cb044', '#c4d468', np.clip(0.5 + 0.30 * KS.samp(t1, gx * 0.5, gz * 0.5) + 0.05 * n2, 0, 1)), slope.astype(np.float32))
    path = KS.step(0.165, 0.125, np.abs(d) + 0.012 * n2)
    alb = KS.lerp3(alb, KS.lerp3('#a8845c', '#dcc09a', np.clip(0.62 + 0.14 * n2 - 0.55 * np.exp(-((np.abs(d) - 0.065) / 0.016) ** 2), 0, 1)), path)
    arc = np.interp(gz, np.linspace(0, 70, 1400), np.cumsum(np.sqrt(1 + dx(np.linspace(0, 70, 1400)) ** 2)) * 0.05).astype(np.float32)
    tn, jt = g3_stones(arc / 0.20, (-d - 0.15) / 0.098, 3, 0.8, 1.7)                     # the stone facing on the side of the lake
    stone = KS.lerp3('#8c7f70', '#e2d4b8', np.clip(0.15 + 0.75 * tn + 0.10 * n2, 0, 1)) * (0.42 + 0.58 * KS.step(0.03, 0.17, jt + 0.02 * n2) * np.clip(1.15 - gz / 40, 0.8, 1))[..., None]
    stone = KS.lerp3(stone, '#565c44', 0.72 * KS.step(0.075, 0.015, cam.h + 0.010 * n1))
    alb = KS.lerp3(alb, stone, KS.step(-0.15, -0.165, d) * (cam.h > 0.001))
    col = cam.lit(alb, '#fff0c6', '#b4c6d8', 1.02, 0.80 + 0.45 * slope)
    air = KS.lerp3('#c4d6e0', '#fbe6c0', np.clip(0.6 - 0.9 * XN, 0, 1))
    fog = np.clip(cam.fog(34.0, 1.25), 0, 0.88)
    col = KS.lerp3(col, air, fog)
    lake = ((d < 0) & (cam.h <= 0.0015)).astype(np.float32) * cam.land
    cam.put(cv, KS.lerp3(col, '#5f98b4', lake))
    pad = (wet & (bund < 0.5) & (w < 0.3) & (q > 0.27) & (d > 0.85) & (cam.h < low) & cam.land).astype(np.float32) * KS.step(13, 11, gz)
    can_ = ((q < 0.135) & (cam.h < low) & cam.land).astype(np.float32)
    k_ = lambda z: float(np.clip(1 - math.exp(-(z / 34.0) ** 1.25), 0, 0.88))
    H_ = lambda x, z: float(hf0(x, z))

    def hf0(x, z):
        return cam.hf(np.float32([[x]]), np.float32([[z]]))[0, 0]
    # ------------------------------------------------------------ the white dagoba among its trees, palms, the village
    if not ICON:
        things = [(17.0, 'dagoba', 5.75, 4.6), (15.2, 'tree', 4.0, 1.5), (16.2, 'tree', 8.4, 2.0), (14.6, 'tree', 7.4, 1.5), (13.2, 'tree', 4.9, 1.1), (12.2, 'palm', 3.55, 2.0), (11.6, 'palm', 8.0, 2.5), (10.8, 'palm', 5.2, 2.0),
                  (9.6, 'palm', 6.1, 2.4), (9.2, 'palm', 6.75, 2.0), (8.7, 'palm', 4.35, 1.8), (7.9, 'tree', 5.35, 1.25), (6.0, 'palm', 4.28, 2.55), (5.6, 'palm', 4.45, 1.9)]
    else:
        things = [(13.0, 'dagoba', 4.70, 4.4), (11.0, 'tree', 3.0, 1.7), (11.0, 'tree', 5.6, 1.8), (7.0, 'palm', 3.05, 2.4), (6.4, 'palm', 1.95, 2.0)]
    for i, (z, what, x, h) in enumerate(things):
        px, py = cam.p(x, min(hf0(x, z), -0.30) if what != 'dagoba' else -0.42, z)
        s = h * f / z
        if what == 'dagoba':
            cam.stand(cv, z, lambda: g3_dagoba(cv, px, py, s, '#dfe4ea', 0.30 * k_(z)))
        elif what == 'tree':
            cam.stand(cv, z, lambda: g3_tree(cv, px, py, s, '#4c8436', seed=i, wide=1.05, stem=0.22, air='#d8dccc', k=k_(z)))
        else:
            cam.stand(cv, z, lambda: g3_palm(cv, px, py, s, (0.07, -0.05, 0.10, -0.08)[i % 4], seed=20 + i, size=0.40, leaf=mix('#5f9c3a', '#d8dccc', k_(z)), trunk=mix('#a88a64', '#d8dccc', k_(z)), nf=15, nuts=z < 7))
    # ------------------------------------------------------------ the sluice: a gatehouse of ashlar in the slope, the water shoots out of two mouths
    a0, a1, zg, zb = gate
    xg = float(xc(np.float32([zg]))[0])
    P = lambda x, h, z=zg: cam.p(xg + x, h, z)
    top = crest - 0.02

    def sluice():
        face = poly([P(a0, low - 0.09), P(a1, low - 0.09), P(a1, top), P(a0, top)])
        fx, fy = (XN - P(a0, 0)[0]) / (P(a1, 0)[0] - P(a0, 0)[0]), (YN - P(0, top)[1]) / (P(0, low - 0.09)[1] - P(0, top)[1])
        tn, jt = g3_stones(fx * 7.0, fy * 7.0, 8, 0.5, 1.4)
        c = KS.lerp3('#a08e76', '#eadbbc', np.clip(0.15 + 0.7 * tn + 0.12 * n2, 0, 1)) * (0.50 + 0.50 * KS.step(0.03, 0.15, jt))[..., None] * np.clip(1.02 - 0.32 * fy, 0, 1)[..., None]
        cv.mul(blur(shift(face, 0.012, 0.004), 0.008), 0.4)
        cv.over(np.clip(c, 0, 1).astype(np.float32), face)
        roof = poly([P(a0 - 0.02, top), P(a1 + 0.02, top), P(a1 + 0.02, top, zb), P(a0 - 0.02, top, zb)])
        cv.over('#efe0c0', roof)
        w0, w1 = a0 + 0.24, a1 - 0.24                                                  # the square well of the valves
        cv.over('#4a4238', poly([P(w0, top, zg + 0.24), P(w1, top, zg + 0.24), P(w1, top, zb - 0.22), P(w0, top, zb - 0.22)]))
        cv.over('#8a7a64', poly([P(w0, top, zb - 0.22), P(w1, top, zb - 0.22), P(w1, top - 0.10, zb - 0.22), P(w0, top - 0.10, zb - 0.22)]))
        g3_s(cv, poly([P(a0 - 0.03, top + 0.035), P(a1 + 0.03, top + 0.035), P(a1 + 0.03, top - 0.030), P(a0 - 0.03, top - 0.030)]), '#f2e6c8', bv=0.003, sh=0.35, ol=0.35, ow=0.003)
        m = (a0 + a1) * 0.5
        for (b0, b1) in ((a0 + 0.13, m - 0.055), (m + 0.055, a1 - 0.13)):
            hole = poly([P(b0, low - 0.09), P(b1, low - 0.09), P(b1, low + 0.27), P(b0, low + 0.27)])
            g3_s(cv, poly([P(b0 - 0.045, low - 0.09), P(b1 + 0.045, low - 0.09), P(b1 + 0.045, low + 0.325), P(b0 - 0.045, low + 0.325)]), '#dccaa6', bv=0.003, sh=0.25, ol=0.35, ow=0.003)
            cv.over(vgrad('#2a221c', '#54605c', P(0, low + 0.27)[1], P(0, low)[1]), hole)
            y0, y1 = P(0, low + 0.10)[1], P(0, low - 0.09, zg - 0.35)[1]
            jet = poly([P(b0, low + 0.12), P(b1, low + 0.12), P(b1 + 0.03, low - 0.05, zg - 0.30), P(b0 - 0.03, low - 0.05, zg - 0.30)])
            cv.over(vgrad('#9fd4dc', '#ffffff', y0, y1), jet * 0.96)
            cv.mul(np.clip(KS.samp(t2, XN * 5.5, YN * 0.6), 0, 1.6) * jet, 0.16)
    cam.stand(cv, zg, sluice)
    # ------------------------------------------------------------ what lives on the lake before the water mirrors it
    def boat():
        z, x = (5.4, -2.95)
        X, Y = cam.p(x, 0.0, z)
        u = 0.115
        g3_s(cv, KP.curve_m([(X - u, Y - 0.026), (X - 0.80 * u, Y - 0.004), (X - 0.4 * u, Y + 0.004), (X + 0.5 * u, Y + 0.004), (X + 0.85 * u, Y - 0.006), (X + 1.04 * u, Y - 0.032), (X + 0.70 * u, Y - 0.016), (X - 0.7 * u, Y - 0.014)]), '#7a4e2c', bv=0.004, sh=0.2)
        s = 0.105
        J = {'h': (0.03, 0.90), 'n': (0.0, 0.79), 'p': (-0.02, 0.48), 'a1': [(0.17, 0.66), (0.30, 0.82)], 'a2': [(0.12, 0.62), (0.26, 0.60)], 'l1': [(0.07, 0.25), (0.06, 0.02)], 'l2': [(-0.10, 0.25), (-0.13, 0.02)]}
        cv.over('#d8b070', line([(X - 0.03 + 0.34 * s, Y - 1.45 * s - 0.01), (X - 0.03 + 0.20 * s, Y + 0.03)], 0.0032))
        g3_fig(cv, X - 0.03, Y - 0.008, s, 1, J, '#a86a44', legc='#f2ead8', armc='#a86a44', skin='#a86a44', feet='#8a5636', tw=0.19, mid=lambda: cv.over('#1c1410', ell(X - 0.03 + 0.02 * s, Y - 0.008 - 0.945 * s, 0.085 * s, 0.06 * s)))
    if not ICON:
        cam.stand(cv, 5.4, boat)
        for (x, z, s, dd) in ((-1.42, 2.95, 0.082, 1), (-1.05, 3.05, 0.075, -1)):
            X, Y = cam.p(x, 0.0, z)
            cam.stand(cv, z, lambda: g3_egret(cv, X, Y + 0.012, s, dd))
        for (x, z, s, dd) in ((3.10, 5.55, 0.055, -1), (3.45, 5.75, 0.052, 1), (2.55, 3.95, 0.078, -1), (4.4, 6.9, 0.04, 1), (3.9, 7.4, 0.036, -1)):
            X, Y = cam.p(x, -0.42, z)
            cam.stand(cv, z, lambda: g3_egret(cv, X, Y, s, dd))
    # ------------------------------------------------------------ the water
    deep = KS.lerp3('#1f6d92', '#3f93a8', np.clip(0.5 + 0.18 * KS.samp(t0, gx * 0.10, gz * 0.10), 0, 1))
    cam.water(cv, lake, KS.lerp3(deep, air, 0.5 * fog), 0.0, amp=0.42, near=0.55, far=0.97, big=1.0, glint=0.06, gcol='#fff4d0')
    cam.water(cv, pad, KS.lerp3('#d4ecf4', '#fbeccb', np.clip(0.9 - 0.9 * (YN - 0.45), 0, 1)), -0.42, amp=0.10, near=0.30, far=0.45, big=0.6)
    cam.water(cv, can_, '#58b4c4', -0.37, amp=0.55, near=0.34, far=0.70, big=0.5, glint=0.55)
    foam = KS.step(1.0, 0.2, g3_way(gx, gz, arms[0])[1] * 5.0) * can_
    cv.over('#ffffff', foam * np.clip(0.62 + 0.4 * KS.samp(t2, gx * 1.3, gz * 1.3), 0, 1))
    seed_ = pad * KS.step(9, 5, gz) * np.clip(rows * 1.8 - 0.55, 0, 1) * (kind[..., 1] > 0.35)            # young rice stands in rows in the flooded fields
    cv.over('#7fb83c', seed_ * 0.85)
    cv.mul(np.clip(blur(lake, 0.002) - blur(lake, 0.007), 0, 1) * lake, 0.55)
    cv.mul(blur((1 - lake) * (d < 0), 0.006) * lake, 0.30)
    if ICON:
        return
    # ------------------------------------------------------------ King Parakramabahu looks at his sea; not one drop shall reach the ocean unused
    zk = 4.35
    kx = float(xc(np.float32([zk]))[0])
    X, Y = cam.p(kx - 0.06, crest, zk)
    s = 0.112
    J = {'h': (0.02, 0.905), 'n': (0.0, 0.79), 'p': (0.0, 0.48), 'l1': [(0.05, 0.25), (0.05, 0.02)], 'l2': [(-0.06, 0.25), (-0.08, 0.02)]}
    sk = '#9a6240'
    def crownk(hx, hy):
        g3_s(cv, KP.curve_m([(hx - 0.075 * s, hy + 0.0 * s), (hx + 0.075 * s, hy + 0.0 * s), (hx + 0.060 * s, hy - 0.10 * s), (hx, hy - 0.21 * s), (hx - 0.060 * s, hy - 0.10 * s)], 4), '#f4c63c', bv=0.004, sh=0.1, ow=0.003)
    bx, by = X + 0.052, Y + 0.004                                                      # he who holds the parasol
    cv.over('#a8691e', line([(bx - 0.036, by - 1.42 * s), (bx - 0.020, by - 0.30 * s)], 0.0052))
    cv.over('#ffdf90', line([(bx - 0.0372, by - 1.42 * s), (bx - 0.0212, by - 0.30 * s)], 0.0016))
    g3_fig(cv, bx, by, s * 0.95, -1, dict(J, a1=[(0.13, 0.62), (0.22, 0.70)], a2=[(0.14, 0.56), (0.20, 0.48)]), sk, legc='#c8483a', armc=sk, skin=sk, feet=sk, tw=0.20, mid=lambda: cv.over('#1c1410', ell(bx - 0.01 * s, by - 0.905 * s, 0.08 * s, 0.055 * s)))
    ux, uy = X + 0.012, Y - 1.40 * s
    dome_ = KP.curve_m([(ux - 0.060, uy + 0.012), (ux - 0.046, uy - 0.016), (ux, uy - 0.034), (ux + 0.046, uy - 0.016), (ux + 0.060, uy + 0.012), (ux, uy + 0.018)])
    g3_s(cv, dome_, hgrad('#ffffff', '#c8c4d4', ux - 0.06, ux + 0.06), bv=0.012, sh=0.25, ol=0.45, ow=0.003)
    for j in (-0.034, -0.012, 0.012, 0.034):
        cv.mul(line([(ux, uy - 0.034), (ux + j * 1.3, uy + 0.014)], 0.0016) * dome_, 0.25)
    cv.over('#f0c040', ell(ux, uy - 0.038, 0.004, 0.006))
    g3_fig(cv, X, Y, s, -1, dict(J, a1=[(0.17, 0.72), (0.38, 0.77)], a2=[(-0.10, 0.62), (-0.02, 0.50)]), sk, legc='#fbf6e8', armc=sk, skin=sk, feet=sk, tw=0.22, mid=lambda: crownk(X - 0.02 * s, Y - 0.945 * s))
    cv.over('#f4c63c', KP.tube([(X - 0.085 * s, Y - 0.76 * s), (X, Y - 0.68 * s), (X + 0.085 * s, Y - 0.76 * s)], [0.02 * s, 0.035 * s, 0.02 * s]))
    cv.over('#e0582e', KP.tube([(X - 0.10 * s, Y - 0.47 * s), (X + 0.10 * s, Y - 0.47 * s)], [0.045 * s, 0.045 * s]))
    mx, my = X - 0.075, Y - 0.010                                                       # the master of the works bows with his palms together
    g3_fig(cv, mx, my, s * 0.92, 1, dict(J, h=(0.10, 0.86), n=(0.05, 0.76), a1=[(0.13, 0.58), (0.24, 0.72)], a2=[(0.15, 0.58), (0.245, 0.715)]), '#f0e2c0', legc='#f0e2c0', armc=sk, skin=sk, feet=sk, tw=0.20, mid=lambda: cv.over('#e8e0d0', ell(mx + 0.085 * s, my - 0.845 * s, 0.085 * s, 0.05 * s)))
    # ------------------------------------------------------------ a white cow grazes on the slope of the dam
    for (x, z, dd, cc) in ((0.52, 3.55, -1, '#eee4d4'), (0.44, 4.75, 1, '#ecdcc4')):
        X, Y = cam.p(float(xc(np.float32([z]))[0]) + x, hf0(float(xc(np.float32([z]))[0]) + x, z), z)
        cv.mul(blur(ell(X + 0.02, Y, 0.26 / z, 0.045 / z), 0.012 / z), 0.4)
        g3_zebu(cv, X, Y + 0.004, 0.33 / z, dd, cc, spots='#8a4e2e' if dd > 0 else None)
    # ------------------------------------------------------------ the ploughman in the flooded field in front
    bx, by, u = 0.950, 0.955, 0.142
    ref = ((XN > 0.70) & (YN > by - 0.012) & (YN < by + 0.10)).astype(np.float32) * pad
    cv.mul(blur(ell(bx + 0.02, by + 0.014, 0.16, 0.030), 0.012) * pad, 0.45)
    g3_buffalo(cv, bx + 0.022, by - 0.026, u, -1, '#6a6468', horn='#d8ccb0')
    F = g3_buffalo(cv, bx, by, u, -1, '#575258', horn='#d8ccb0')
    fx, fb, s = bx + 0.205, by - 0.004, 0.185
    yo = F(-0.10, 0.60)
    g3_s(cv, KP.tube([F(0.36, 0.86), F(0.05, 0.62), F(-0.7, 0.24), (fx - 0.045, fb - 0.012)], [0.010, 0.010, 0.012, 0.012]), '#a8784a', bv=0.003, sh=0.2)
    g3_s(cv, KP.tube([(fx - 0.050, fb - 0.004), (fx - 0.036, fb - 0.055), (fx - 0.050, fb - 0.100)], [0.016, 0.012, 0.010]), '#a8784a', bv=0.003, sh=0.2)
    J = {'h': (0.09, 0.88), 'n': (0.05, 0.775), 'p': (-0.02, 0.48), 'a1': [(0.13, 0.60), (0.275, 0.56)], 'a2': [(0.20, 0.64), (0.34, 0.80)], 'l1': [(0.08, 0.27), (0.03, 0.05)], 'l2': [(-0.09, 0.27), (-0.20, 0.06)]}
    cv.over('#d8b070', line([(fx - 0.34 * s, fb - 0.80 * s), (fx - 0.68 * s, fb - 1.10 * s)], 0.0028))
    g3_fig(cv, fx, fb, s, -1, J, sk, legc='#f4ecd8', armc=sk, skin=sk, feet=sk, tw=0.20, mid=lambda: (cv.over('#e0503a', ell(fx - 0.075 * s, fb - 0.945 * s, 0.092 * s, 0.050 * s)), None))
    for (x0_, w_) in ((bx - 0.075, 0.030), (bx - 0.045, 0.026), (bx + 0.052, 0.030), (bx + 0.080, 0.026), (fx - 0.01, 0.022), (fx + 0.03, 0.02)):
        cv.add('#ffffff', ring(x0_, by + 0.002, w_, w_ * 0.26, 0.002) * 0.45)
    # ------------------------------------------------------------ lotus in the corner of the lake, egrets on the wing
    r2 = np.random.default_rng(9)
    pads = []
    for j in range(70):
        z = 2.40 + 1.05 * r2.random() ** 1.5
        x = -(0.95 + (0.80 * z / f - 0.95 + 0.1) * r2.random())
        if x < -0.98 - 0.9 * (z - 2.4) and all((x - a) ** 2 + (z - b) ** 2 > (0.085 + c) ** 2 for a, b, c in pads):
            pads.append((x, z, 0.055 + 0.055 * r2.random()))
    for x, z, rr in sorted(pads, key=lambda a: -a[1]):
        X, Y = cam.p(x, 0.0, z)
        a, b = rr * f / z, rr * f * eye / z / z * 1.02
        m = sub(ell(X, Y, a, b), poly([(X, Y), (X + a * 1.2 * math.cos(z * 40), Y + b * 1.2 * math.sin(z * 40)), (X + a * 1.2 * math.cos(z * 40 + 0.35), Y + b * 1.2 * math.sin(z * 40 + 0.35))]))
        cv.mul(blur(shift(m, 0.003, 0.004), 0.003), 0.45)
        cv.over(rgrad(X - 0.3 * a, Y - 0.3 * b, 1.6 * a, '#a4d058', '#3f8a3a'), m)
        cv.add('#e8ffc0', np.clip(m - shift(m, 0.0016, 0.0014), 0, 1) * 0.35)
    for (x, z, s) in ((-1.62, 2.62, 0.040), (-1.98, 2.95, 0.036), (-1.30, 2.46, 0.036), (-2.05, 2.72, 0.032)):
        X, Y = cam.p(x, 0.0, z)
        Y -= s * 1.1
        g3_s(cv, KP.tube([(X, Y), (X + 0.004, Y + s * 1.2)], [0.005, 0.006]), '#5f9a3a', bv=0.002, sh=0.1)
        for a, ln in ((-68, 0.9), (68, 0.9), (-42, 1.05), (42, 1.05), (-18, 1.12), (18, 1.12), (0, 1.12)):
            t = math.radians(a)
            tx, ty = X + s * ln * math.sin(t), Y - s * ln * math.cos(t)
            nx, ny = math.cos(t) * s * 0.26, math.sin(t) * s * 0.26
            g3_s(cv, KP.curve_m([(X, Y), (0.5 * (X + tx) - nx, 0.5 * (Y + ty) - ny), (tx, ty), (0.5 * (X + tx) + nx, 0.5 * (Y + ty) + ny)], 5), mix('#ffd9e6', '#ee6a9c', 0.25 + 0.006 * abs(a)), bv=0.003, sh=0.12, ol=0.3, ow=0.002)
    for (x, y, s, dd, uu) in ((0.06, 0.455, 0.075, 1, True), (0.165, 0.420, 0.060, 1, False), (-0.02, 0.405, 0.052, 1, True)):
        g3_egret(cv, x, y, s, dd, fly=True, up=uu)
    # a big palm closes the picture on the right
    g3_palm(cv, 1.285, 1.10, 1.10, -0.050, seed=41, size=0.27, dim=0.06)


@wonder('medieval', 'steppe', flank=None, tod='dawn', ground='#c8a878')
def hz_ananda_temple(cv):
    white, gold, brick = '#f4f0e8', GOLD, '#b8705a'
    for i, x in enumerate(np.arange(L0 + 0.02, L1, 0.075)):            # the plain of Bagan dotted with brick stupas
        s = 0.06 + 0.04 * ((i * 7) % 3) / 2
        K.stupa(cv, x, 0.73 + 0.01 * (i % 2), s, col=brick, gold=darken(brick, 0.1))
    cv.add('#ffd8b0', band(0.55, 0.78) * 0.15)
    # the white temple: the base with its gabled porch, receding terraces with corner pinnacles, the gilded spire
    S(cv, rect(0.12, 0.66, 0.88, 0.90), vgrad(lighten(white, 0.02), darken(white, 0.14), 0.66, 0.90), bv=0.008, gl=0.2, sh=0.4)
    D(cv, union(*[rarch(x, 0.75, 0.035, 0.84) for x in (0.20, 0.30, 0.70, 0.80)]), '#6a5a4a', depth=-1)
    terr = ((0.68, 0.06), (0.56, 0.055), (0.44, 0.05), (0.33, 0.045))
    y = 0.66
    for i, (w, h) in enumerate(terr):
        S(cv, rect(0.5 - w / 2, y - h, 0.5 + w / 2, y), vgrad(white, darken(white, 0.12), y - h, y), bv=0.006, gl=0.2, sh=0.3)
        D(cv, rect(0.5 - w / 2, y - h, 0.5 + w / 2, y - h + 0.01), '#d8c8b0')
        for k in (-1, 1):
            x = 0.5 + k * (w / 2 - 0.02)
            S(cv, poly([(x - 0.018, y - h), (x, y - h - 0.05), (x + 0.018, y - h)]), white, bv=0.004, gl=0.2, sh=0.2)
            thin(cv, line([(x, y - h - 0.05), (x, y - h - 0.065)], mw(0.008, 0.003)), gold, sh=0)
        y -= h
    pts = [(0.5 + 0.075 * (1 - t ** 1.4) * (1 + 0.15 * math.sin(math.pi * t)), y - 0.30 * t) for t in np.linspace(0, 1, 16)]
    sp = poly(pts + [(1 - x, yy) for x, yy in pts[::-1]])
    S(cv, sp, hgrad(lighten(gold, 0.35), darken(gold, 0.3), 0.42, 0.58), bv=0.02, gl=0.8, sh=0.3)
    cv.over(darken(gold, 0.35), lines([((0.40, yy), (0.60, yy)) for yy in np.arange(y - 0.27, y, 0.035)], mw(0.005, 0.002)) * sp * 0.5)
    thin(cv, line([(0.5, y - 0.29), (0.5, y - 0.36)], mw(0.012, 0.005)), gold, sh=0.1)
    glowdot(cv, 0.5, y - 0.365, mw(0.012, 0.006), '#fff8e0', 0.7)
    # the porch, its flame-shaped pediment
    S(cv, rect(0.40, 0.60, 0.60, 0.90), white, bv=0.008, gl=0.2, sh=0.35)
    S(cv, poly([(0.38, 0.62), (0.42, 0.56), (0.46, 0.55), (0.50, 0.48), (0.54, 0.55), (0.58, 0.56), (0.62, 0.62)]), white, bv=0.006, gl=0.2, sh=0.3)
    D(cv, poly([(0.40, 0.615), (0.43, 0.57), (0.47, 0.565), (0.50, 0.51), (0.53, 0.565), (0.57, 0.57), (0.60, 0.615)]) * sub(band(0, 1), poly([(0.41, 0.61), (0.44, 0.58), (0.47, 0.575), (0.50, 0.53), (0.53, 0.575), (0.56, 0.58), (0.59, 0.61)])), gold)
    D(cv, rarch(0.50, 0.70, 0.08, 0.90), '#3a2a1a', depth=-1)
    cv.glow(rect(0.47, 0.74, 0.53, 0.90), '#ffcc60', 0.02, 0.5)


@wonder('medieval', 'country', flank=['trees'], tod='day', people='none', ground='#5a7a3a')
def hz_temple_of_literature(cv):
    lacq, stone = '#a8281e', '#8e8c86'
    # the red-lacquered gate behind: pillars, a tiled roof with upturned eaves
    for x in ((0.12, 0.88) if ICON else (-0.18, 0.12, 0.88, 1.18)):
        S(cv, rect(x - 0.025, 0.20, x + 0.025, 0.72), vgrad('#c83a2a', '#7a1a14', 0.2, 0.72), bv=0.01, gl=0.5, sh=0.3)
    roof = poly([(L0 if not ICON else -0.02, 0.24), (0.08, 0.15), (0.92, 0.15), (L1 if not ICON else 1.02, 0.24), (0.96, 0.21), (0.04, 0.21)]) if ICON else \
        poly([(L0, 0.22), (L0 + 0.05, 0.14), (L1 - 0.05, 0.14), (L1, 0.22)])
    S(cv, roof, vgrad('#5a5a5e', '#2a2a2e', 0.14, 0.24), bv=0.008, gl=0.3, sh=0.3)
    cv.over('#1a1a1e', lines([((x, 0.15), (x - 0.01, 0.23)) for x in np.arange(L0, L1, 0.035)], mw(0.005, 0.002)) * roof * 0.4)
    D(cv, rect(L0, 0.23, L1, 0.25), lacq)
    if not ICON:                                         # the square pond, a row of further steles, scholars in blue
        cv.over(vgrad('#5a8a8a', '#2a5a5a', 0.86, 1.0), rect(-0.28, 0.88, -0.02, 0.98))
        for x in (1.06, 1.18):
            S(cv, rect(x - 0.04, 0.50, x + 0.04, 0.78), stone, bv=0.008, sh=0.3)
            S(cv, ell(x, 0.82, 0.07, 0.04), stone, bv=0.01, sh=0.3)
        folk(cv, [-0.20, -0.12, -0.04], 0.86, 0.17, ['#2a4a8a', '#3a5a9a'], head='hair', legs='#2a2a3a')
    # the stone tortoise, the stele on its back
    S(cv, rect(0.06, 0.88, 0.94, 0.94), '#7a7a72', bv=0.006, sh=0.4)
    shell = ell(0.46, 0.86, 0.36, 0.17) * band(-9, 0.875)
    for x in (0.18, 0.68):                                           # stubby legs
        S(cv, ell(x, 0.875, 0.055, 0.03), darken(stone, 0.1), bv=0.01, sh=0.3)
    S(cv, union(ell(0.88, 0.75, 0.065, 0.05), taper([(0.76, 0.82), (0.86, 0.76)], 0.07, 0.05)), darken(stone, 0.02), bv=0.018, gl=0.3, sh=0.35)   # head and neck
    D(cv, ell(0.905, 0.74, 0.009), '#1a1a1a')
    S(cv, shell, rgrad(0.36, 0.74, 0.40, lighten(stone, 0.2), darken(stone, 0.22)), bv=0.035, gl=0.3, sh=0.45)
    plates = lines([((0.16, 0.84), (0.30, 0.80)), ((0.62, 0.80), (0.76, 0.84)), ((0.28, 0.76), (0.36, 0.72)), ((0.56, 0.72), (0.64, 0.76)),
                    ((0.22, 0.87), (0.70, 0.87))], mw(0.008, 0.003))
    cv.over(darken(stone, 0.38), plates * shell * 0.7)
    stele = union(rect(0.38, 0.30, 0.56, 0.74), ell(0.47, 0.30, 0.10, 0.06) * band(-9, 0.31))
    S(cv, stele, hgrad(lighten(stone, 0.22), darken(stone, 0.18), 0.38, 0.56), bv=0.012, gl=0.25, sh=0.45)
    D(cv, sub(rect(0.40, 0.35, 0.54, 0.72), rect(0.41, 0.36, 0.53, 0.71)), darken(stone, 0.25))
    D(cv, union(ell(0.435, 0.28, 0.025, 0.018), ell(0.505, 0.28, 0.025, 0.018)), lighten(stone, 0.12))
    cv.mul(lines([((x, y), (x, y + 0.02)) for x in np.arange(0.425, 0.53, 0.022) for y in np.arange(0.38, 0.70, 0.032)], mw(0.008, 0.003)), 0.45)
    cv.over('#5a8a3a', blur(ell(0.40, 0.92, 0.2, 0.02), 0.01) * 0.5)          # moss


# ===================================================================================== Renaissance
@wonder('renaissance', 'country', flank=None, tod='noon', people='crowd', ground='#6a8a3a')
def hz_shalimar_gardens(cv):
    red, marble, cyp = '#b05a3a', '#f4f0ea', '#1e4a2a'
    # the red sandstone enclosure wall, its corner pavilions, cypress and fruit trees
    S(cv, rect(L0, 0.36, L1, 0.58), vgrad(lighten(red, 0.08), darken(red, 0.2), 0.36, 0.58), bv=0.006, gl=0.1, sh=0.3)
    D(cv, union(*[parch(x, 0.44, 0.035, 0.54, rise=0.025) for x in np.arange(L0 + 0.04, L1, 0.07)]), darken(red, 0.35), depth=-1)
    D(cv, rect(L0, 0.36, L1, 0.375), marble)
    for x in ((0.08, 0.92) if ICON else (-0.18, 0.08, 0.92, 1.18)):
        chhatri(cv, x, 0.36, 0.12, col='#e8dcd0', dome=marble)
    for x in ((0.20, 0.30, 0.70, 0.80) if ICON else list(np.arange(L0 + 0.06, 0.32, 0.10)) + list(np.arange(0.70, L1, 0.10))):
        S(cv, union(ell(x, 0.44, 0.03, 0.12), poly([(x - 0.008, 0.30), (x, 0.26), (x + 0.008, 0.30)])), vgrad('#3a6a3a', cyp, 0.28, 0.58), bv=0.015, gl=0.15, sh=0.3)
    # the great tank, the marble pavilion standing in it
    cv.over('#d8c8b0', band(0.58, 0.62))
    cv.over(vgrad('#6ad0d8', '#2a8a9a', 0.62, 0.90), band(0.62, 0.90))
    S(cv, rect(0.32, 0.62, 0.68, 0.66), marble, bv=0.004, sh=0.3)
    pv = rect(0.35, 0.42, 0.65, 0.62)
    S(cv, pv, vgrad(lighten(marble, 0.02), darken(marble, 0.12), 0.42, 0.62), bv=0.008, gl=0.3, sh=0.35)
    D(cv, union(*[parch(x, 0.52, 0.06, 0.62, rise=0.04) for x in (0.41, 0.50, 0.59)]), '#5a6a6a', depth=-1)
    S(cv, rect(0.33, 0.40, 0.67, 0.425), marble, bv=0.004, sh=0.2)
    for x in (0.37, 0.63):
        chhatri(cv, x, 0.40, 0.07, col=marble)
    # the row of fountains, the marble cascade, the sandstone edge
    for x in np.arange(L0 + 0.03, L1, 0.065):
        if 0.32 < x < 0.68:
            continue
        cv.over('#ffffff', blur(poly([(x - 0.004, 0.84), (x + 0.004, 0.84), (x + 0.012, 0.72), (x, 0.70), (x - 0.012, 0.72)]), 0.006) * 0.85)
        cv.add('#ffffff', blur(ell(x, 0.84, 0.02, 0.008), 0.006) * 0.5)
    S(cv, rect(L0, 0.90, L1, 0.94), marble, bv=0.004, sh=0.3)
    cv.over('#e8eef0', poly([(0.40, 0.94), (0.60, 0.94), (0.62, 1.02), (0.38, 1.02)]))
    cv.over('#a8b8c0', lines([((0.39, y), (0.61, y)) for y in np.arange(0.95, 1.02, 0.012)], mw(0.005, 0.002)) * 0.6)
    cv.over(vgrad('#c87a5a', '#8a4a3a', 0.94, 1.0), sub(band(0.94, 1.02), rect(0.38, 0.94, 0.62, 1.02)))
    cv.add('#ffd890', band(0.0, 1.0) * 0.06)


@wonder('renaissance', 'mountain', flank=None, tod='day', people='none', ground='#3a6a3a')
def hz_punakha_dzong(cv):
    white, maroon, gold, water = '#f4f2ec', '#7a1e24', GOLD, '#3a9aa0'
    K.hills(cv, 0.56, '#3a6a3a', 0.05)
    # the two rivers meeting in front of the dzong
    cv.over(vgrad('#6ac0c0', water, 0.78, 1.0), poly([(L0, 0.80), (0.30, 0.86), (0.5, 1.02), (L0, 1.02)]))
    cv.over(vgrad('#6ac0c0', water, 0.78, 1.0), poly([(L1, 0.79), (0.72, 0.86), (0.5, 1.02), (L1, 1.02)]))
    cv.add('#ffffff', lines([((x, y), (x + 0.05, y + 0.01)) for (x, y) in ((0.06, 0.86), (0.16, 0.90), (0.84, 0.86), (0.74, 0.92))], mw(0.006, 0.0025)) * 0.5)
    # the long whitewashed body with battered walls, a maroon band under the roofs
    body = poly([(0.06, 0.84), (0.10, 0.52), (0.90, 0.52), (0.94, 0.84)])
    S(cv, body, vgrad(white, darken(white, 0.14), 0.52, 0.84), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rect(x - 0.012, 0.62, x + 0.012, 0.66) for x in np.arange(0.16, 0.86, 0.06)] + [rect(x - 0.01, 0.72, x + 0.01, 0.75) for x in np.arange(0.19, 0.84, 0.09)]), '#3a2a2a', depth=-1)
    D(cv, rect(0.10, 0.52, 0.90, 0.56), maroon)
    for (a, b) in ((0.07, 0.40), (0.60, 0.93)):
        S(cv, poly([(a - 0.02, 0.53), (a + 0.03, 0.47), (b - 0.03, 0.47), (b + 0.02, 0.53)]), vgrad('#7a8a7a', '#4a5a4a', 0.47, 0.53), bv=0.006, gl=0.3, sh=0.3)
    # the central tower (utse): white, maroon band, two tiers of roof and the golden crown
    S(cv, rect(0.38, 0.28, 0.62, 0.53), vgrad(white, darken(white, 0.12), 0.28, 0.53), bv=0.008, gl=0.2, sh=0.35)
    D(cv, rect(0.38, 0.28, 0.62, 0.33), maroon)
    D(cv, union(*[rect(x - 0.012, 0.38, x + 0.012, 0.43) for x in (0.44, 0.50, 0.56)]), '#3a2a2a', depth=-1)
    for (w, y, h) in ((0.32, 0.29, 0.05), (0.22, 0.235, 0.045)):
        S(cv, poly([(0.5 - w / 2, y), (0.5 - w / 2 + 0.03, y - h), (0.5 + w / 2 - 0.03, y - h), (0.5 + w / 2, y)]), vgrad('#c8a040', '#8a6a20', y - h, y), bv=0.006, gl=0.5, sh=0.3)
    S(cv, poly([(0.48, 0.19), (0.50, 0.11), (0.52, 0.19)]), gold, bv=0.006, gl=0.8, sh=0.2)
    glowdot(cv, 0.5, 0.11, mw(0.012, 0.006), '#fff6c0', 0.6)
    # jacaranda in flower
    for x, y, s in ((0.06, 0.90, 0.16), (0.92, 0.92, 0.14)) + (((-0.16, 0.86, 0.2), (1.16, 0.84, 0.18)) if not ICON else ()):
        thin(cv, line([(x, y), (x, y - s * 0.5)], s * 0.08), '#5a3a2a', sh=0.1)
        S(cv, union(ell(x, y - s * 0.7, s * 0.4, s * 0.28), ell(x - s * 0.25, y - s * 0.55, s * 0.22, s * 0.18)), '#9a6ac8', bv=0.02, gl=0.2, sh=0.2)
    if not ICON:                                         # the covered cantilever bridge
        S(cv, rect(-0.28, 0.80, -0.08, 0.83), '#7a5a3a', bv=0.004, sh=0.3)
        S(cv, poly([(-0.29, 0.80), (-0.27, 0.77), (-0.09, 0.77), (-0.07, 0.80)]), '#a87a4a', bv=0.004, sh=0.2)
        for x in (-0.30, -0.06):
            S(cv, rect(x - 0.03, 0.72, x + 0.03, 0.86), white, bv=0.006, sh=0.3)
            S(cv, poly([(x - 0.04, 0.73), (x, 0.69), (x + 0.04, 0.73)]), '#7a8a7a', bv=0.004, sh=0.2)
            D(cv, rect(x - 0.03, 0.73, x + 0.03, 0.745), maroon)


@wonder('renaissance', 'country', flank=['palms'], tod='day', people='crowd', ground='#6a9a48')
def hz_ayutthaya(cv):
    brick, river = '#a85a3a', '#8a6a44'
    cv.over(vgrad('#a88a5a', river, 0.76, 1.0), band(0.76, 1.02))
    cv.add('#f0e0c0', lines([((x, y), (x + 0.07, y)) for y in (0.82, 0.88, 0.95) for x in np.arange(L0 + (y * 11) % 0.1, L1, 0.17)], mw(0.006, 0.0025)) * 0.35)
    if not ICON:                                          # gilded temple roofs, foreign houses, ships of many nations
        for x in (-0.18, 1.10):
            house(cv, x, 0.76, 0.14, 0.08, wall='#f2ead8', roof='gable', roofc='#b8282a', rh=0.10, windows='none')
            S(cv, poly([(x - 0.02, 0.68 - 0.08), (x, 0.68 - 0.13), (x + 0.02, 0.68 - 0.08)]), GOLD, bv=0.004, sh=0.1)
        house(cv, 1.22, 0.76, 0.08, 0.10, wall='#f2f0ea', roof='hip', roofc='#a8503a', windows='rows')
        ship(cv, -0.10, 0.92, 0.26, kind='sail', d=1, hull='#4a3a2a')
        dhow(cv, 1.20, 0.95, 0.12, d=-1, hull='#8a2a1a', sail='#e8c060')
    # three prangs on their island
    cv.over(vgrad('#7a9a4a', '#5a7a3a', 0.72, 0.78), band(0.72, 0.78) * rect(0.0 if ICON else -0.25, 0, 1.0 if ICON else 1.25, 1))
    prang(cv, 0.16, 0.76, 0.34, 0.09, col=darken(brick, 0.05))
    prang(cv, 0.66, 0.76, 0.40, 0.10, col=darken(brick, 0.08))
    prang(cv, 0.40, 0.77, 0.70, 0.17, col=brick)
    K.tree(cv, 0.90, 0.76, 0.24, kind='palm', leaf='#3a7a2a')
    junk(cv, 0.72, 0.90, 0.32, d=-1)


# ===================================================================================== Industrial
@wonder('industrial', 'country', flank=None, tod='day', people='none', ground='#c8a85a')
def hz_ganges_canal(cv):
    brick, water = '#b0583a', '#3a9a90'
    K.mountains(cv, 0.42, '#8a9ac0', n=4, height=0.12, snow=False)
    cv.over(vgrad('#d8bc70', '#b08a40', 0.42, 1.0), band(0.43, 1.02))
    cv.over('#e8d090', lines([((L0, y), (L1, y)) for y in (0.46, 0.49)], mw(0.006, 0.0025)) * 0.5)
    # the dry bed of the Solani under the aqueduct
    cv.over(vgrad('#e8d8b0', '#c8b088', 0.66, 1.0), poly([(L0, 1.02), (L0, 0.92), (L1, 0.62), (L1, 1.02)]))
    cv.over('#7ab0c0', poly([(L0, 1.0), (L1, 0.70), (L1, 0.72), (L0, 1.03)]) * 0.6)
    # the aqueduct receding across the valley: many brick arches under the broad canal
    u = lambda x: (x - L0) / (L1 - L0)
    top = lambda x: 0.40 + 0.12 * u(x)
    bot = lambda x: 0.98 - 0.32 * u(x)
    wtop = lambda x: 0.27 + 0.21 * u(x)
    xs = list(np.linspace(L0, L1, 24))
    S(cv, poly([(x, wtop(x)) for x in xs] + [(x, top(x)) for x in xs[::-1]]), vgrad('#8ad8d0', water, 0.27, 0.52), bv=0.004, gl=0.7, sh=0, ol=0.4)
    cv.add('#ffffff', lines([((x, (wtop(x) + top(x)) / 2), (x + 0.05, (wtop(x + 0.05) + top(x + 0.05)) / 2)) for x in np.arange(L0, L1, 0.14)], mw(0.006, 0.0025)) * 0.45)
    S(cv, poly([(x, wtop(x) - 0.012 * (1.2 - u(x))) for x in xs] + [(x, wtop(x)) for x in xs[::-1]]), lighten(brick, 0.15), bv=0.003, sh=0.2)   # far parapet
    face = poly([(x, top(x)) for x in xs] + [(x, bot(x)) for x in xs[::-1]])
    S(cv, face, vgrad(lighten(brick, 0.08), darken(brick, 0.18), 0.4, 0.98), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(brick, 0.3), lines([[(L0, top(L0) + (bot(L0) - top(L0)) * f), (L1, top(L1) + (bot(L1) - top(L1)) * f)] for f in np.arange(0.06, 1.0, 0.05)], mw(0.004, 0.0018)) * face * 0.3)
    S(cv, poly([(x, top(x) - 0.03 * (1.2 - u(x))) for x in xs] + [(x, top(x) + 0.012) for x in xs[::-1]]), lighten(brick, 0.12), bv=0.004, gl=0.2, sh=0.25)  # near parapet
    holes = Z()
    k = np.arange(0, 40)
    pos = L0 + (L1 - L0) * (1 - 0.88 ** k) / (1 - 0.88 ** 40) * 1.6
    for a, b in zip(pos[:-1], pos[1:]):
        if a > L1:
            break
        c = (a + b) / 2
        w = (b - a) * 0.62
        holes = union(holes, rarch(c, top(c) + (bot(c) - top(c)) * 0.40, w, bot(c) + 0.02))
    D(cv, holes * face, '#4a3424', depth=-1)
    # the stone lion guarding its end
    stone_lion(cv, 0.84, 0.98, 0.40, d=-1)
    if not ICON:                                           # a bullock cart on the bank
        S(cv, rect(1.00, 0.90, 1.12, 0.94), '#7a5a3a', bv=0.006, sh=0.3)
        wheel(cv, 1.06, 0.95, 0.035, col='#5a3a22', spokes=8)
        for x in (1.16, 1.22):
            S(cv, union(ell(x, 0.91, 0.045, 0.03), ell(x + 0.04, 0.89, 0.018, 0.018), rect(x - 0.03, 0.91, x - 0.02, 0.97), rect(x + 0.02, 0.91, x + 0.03, 0.97)), '#e8e0d0', bv=0.01, gl=0.2, sh=0.3)


@wonder('industrial', 'city', flank=None, tod='day', people='crowd', ground='#9a9080')
def hz_chhatrapati_shivaji_terminus(cv):
    honey, grey, trim = '#d8b878', '#8a8a8e', '#5a6a6a'
    def gothic_wing(x0, x1, top, base, gable=True):
        S(cv, rect(x0, top, x1, base), vgrad(lighten(honey, 0.06), darken(honey, 0.16), top, base), bv=0.008, gl=0.15, sh=0.35)
        for y in np.arange(top + 0.04, base - 0.02, 0.09):
            D(cv, rect(x0, y, x1, y + 0.012), grey)
        n = max(2, int((x1 - x0) / 0.05))
        D(cv, union(*[parch(x0 + (x1 - x0) * (i + 0.5) / n, y + 0.03, 0.022, y + 0.07, rise=0.022) for i in range(n) for y in np.arange(top + 0.02, base - 0.08, 0.09)]), '#3a3a48', depth=-1)
        if gable:
            cx = (x0 + x1) / 2
            S(cv, poly([(x0, top + 0.004), (cx, top - (x1 - x0) * 0.6), (x1, top + 0.004)]), vgrad('#a85a3a', '#6a3a2a', top - 0.1, top), bv=0.008, gl=0.2, sh=0.3)
    # wings with steep gables and turrets
    for (a, b) in ((0.04, 0.30), (0.70, 0.96)) + (((L0, 0.04), (0.96, L1)) if not ICON else ()):
        gothic_wing(a, b, 0.54, 0.88, gable=True)
    for x in ((0.04, 0.30, 0.70, 0.96) if ICON else (L0 + 0.02, 0.04, 0.30, 0.70, 0.96, L1 - 0.02)):
        S(cv, rect(x - 0.018, 0.44, x + 0.018, 0.88), hgrad(lighten(honey, 0.1), darken(honey, 0.2), x - 0.018, x + 0.018), bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(x - 0.022, 0.445), (x, 0.36), (x + 0.022, 0.445)]), trim, bv=0.004, gl=0.4, sh=0.2)
    # the central block and the high ribbed dome crowned by a statue
    gothic_wing(0.30, 0.70, 0.40, 0.88, gable=False)
    S(cv, poly([(0.30, 0.405), (0.36, 0.36), (0.64, 0.36), (0.70, 0.405)]), '#8a5a3a', bv=0.006, sh=0.3)
    S(cv, rect(0.39, 0.29, 0.61, 0.37), honey, bv=0.006, gl=0.2, sh=0.3)
    D(cv, union(*[parch(x, 0.32, 0.018, 0.36, rise=0.015) for x in np.arange(0.41, 0.60, 0.035)]), '#3a3a48', depth=-1)
    dm = ell(0.50, 0.30, 0.12, 0.15) * band(-9, 0.302)
    S(cv, dm, rgrad(0.46, 0.22, 0.16, '#b8c0b8', '#5a6a62'), bv=0.02, gl=0.6, sh=0.3)
    cv.over('#3a4a44', lines([((0.50, 0.15), (0.50 + 0.12 * math.cos(math.radians(a)), 0.30)) for a in (20, 50, 75, 105, 130, 160)], mw(0.006, 0.0025)) * dm * 0.6)
    S(cv, union(rect(0.492, 0.10, 0.508, 0.155), ell(0.5, 0.095, 0.012)), '#8a8a7a', bv=0.004, gl=0.3, sh=0.1)
    thin(cv, line([(0.506, 0.10), (0.52, 0.065)], mw(0.008, 0.003)), '#8a8a7a', sh=0)
    glowdot(cv, 0.522, 0.062, mw(0.012, 0.006), '#ffe8a0', 0.7)
    D(cv, parch(0.50, 0.74, 0.10, 0.88, rise=0.07), '#2a2a34', depth=-1)
    cv.glow(rect(0.46, 0.76, 0.54, 0.88), '#ffcc60', 0.02, 0.5)
    if not ICON:                                           # the train shed beside, a steam train under it
        S(cv, rect(L0, 0.58, -0.04, 0.62), '#6a6a72', bv=0.004, sh=0.3)
        for x in np.arange(L0, -0.04, 0.05):
            thin(cv, line([(x, 0.62), (x, 0.88)], 0.006), '#5a5a62', sh=0.2)
        S(cv, rect(-0.26, 0.76, -0.08, 0.86), '#1e1e22', bv=0.008, gl=0.4, sh=0.3)
        K.puff(cv, -0.12, 0.70, 0.06, 4)


@wonder('industrial', 'country', flank=['palms'], tod='day', people='pilgrims', ground='#c8b890')
def hz_kuthodaw_pagoda(cv):
    gold, white = GOLD, '#f6f4ee'
    S(cv, poly(bez((0.60, 0.70), (0.86, 0.36), (1.12 if ICON else 1.32, 0.66), 20) + [(1.12 if ICON else 1.32, 0.71), (0.60, 0.71)]), vgrad('#6a9a5a', '#3a6a3a', 0.42, 0.7), bv=0.02, gl=0.1, sh=0.2)   # Mandalay Hill
    cv.over('#f4f0e6', lines([[(0.70, 0.68), (0.76, 0.60), (0.82, 0.52), (0.88, 0.45)]], mw(0.008, 0.003)) * 0.8)
    K.tree(cv, 0.10, 0.70, 0.26, kind='palm', leaf='#3a7a2a')
    # the golden stupa in the centre
    S(cv, rect(0.26, 0.66, 0.74, 0.70), '#e8e0d0', bv=0.004, sh=0.3)
    bell_stupa(cv, 0.50, 0.68, 0.58, 0.40, col=gold)
    # rows upon rows of small white shrines, each sheltering a marble slab
    for row, (y, s, step) in enumerate(((0.74, 0.08, 0.075), (0.82, 0.10, 0.095), (0.93, 0.13, 0.125))):
        for x in np.arange(L0 + 0.02 + step * 0.5 * (row % 2), L1, step):
            white_shrine(cv, x, y, s, col=white)


@wonder('atomic', 'coast', flank=['palms'], tod='day', water='#2a8ab0', ground='#d8c89a', people='crowd')
def hz_thumba_rocket_station(cv):
    # smoke trail and flame
    cv.over('#f2f0ea', blur(union(poly([(0.50, 0.58), (0.535, 0.58), (0.60, 0.86), (0.42, 0.86)]), ell(0.51, 0.86, 0.14, 0.06)), 0.015) * 0.9)
    K.puff(cv, 0.44, 0.84, 0.08, 4, drift=(-0.04, 0.0))
    K.puff(cv, 0.60, 0.84, 0.08, 4, drift=(0.04, 0.0))
    fl = poly([(0.50, 0.50), (0.535, 0.50), (0.528, 0.60), (0.517, 0.66), (0.507, 0.60)])
    cv.glow(fl, '#ffb040', 0.05, 1.0)
    S(cv, fl, vgrad('#fff8c0', '#ff8a2a', 0.5, 0.66), bv=0.006, gl=0.5, sh=0, ol=0.2)
    # the slim two-stage sounding rocket
    rk = '#f6f6f4'
    S(cv, union(rect(0.505, 0.30, 0.53, 0.50), rect(0.508, 0.14, 0.527, 0.30), poly([(0.508, 0.14), (0.5175, 0.06), (0.527, 0.14)])), hgrad('#ffffff', '#a8acb0', 0.505, 0.53), bv=0.006, gl=0.6, sh=0.3)
    for (y0, y1, w) in ((0.42, 0.50, 0.035), (0.24, 0.30, 0.024)):
        S(cv, union(poly([(0.505, y0), (0.505 - w, y1), (0.505, y1)]), poly([(0.53, y0), (0.53 + w, y1), (0.53, y1)])), '#c8282a', bv=0.004, gl=0.4, sh=0.2)
    D(cv, rect(0.505, 0.30, 0.53, 0.31), '#3a3a3a')
    # the coconut grove by the sea; the small white church and its belfry
    for i, x in enumerate((0.08, 0.20, 0.30, 0.72, 0.84, 0.94)):
        K.tree(cv, x, 0.94 + 0.01 * (i % 2), 0.36 + 0.06 * ((i * 5) % 3) / 2, kind='palm', leaf=('#3a8a3a', '#2a7a2a')[i % 2])
    S(cv, rect(0.12, 0.80, 0.28, 0.94), '#f6f4ee', bv=0.006, gl=0.2, sh=0.35)
    S(cv, poly([(0.11, 0.80), (0.20, 0.74), (0.29, 0.80)]), '#f6f4ee', bv=0.006, gl=0.2, sh=0.3)
    D(cv, rarch(0.20, 0.86, 0.04, 0.94), '#5a3a2a', depth=-1)
    S(cv, rect(0.185, 0.70, 0.215, 0.75), '#f6f4ee', bv=0.004, sh=0.2)
    if not ICON:                                           # fishing boats pulled up, onlookers
        for x in (1.00, 1.10, 1.20):
            S(cv, poly([(x - 0.05, 0.86), (x + 0.05, 0.85), (x + 0.04, 0.88), (x - 0.04, 0.88)]), '#6a4a2a', bv=0.006, sh=0.3)


@wonder('atomic', 'city', flank=['trees'], tod='day', people='pilgrims', ground='#8a9a7a')
def hz_istiqlal_mosque(cv):
    white, steel = '#f4f4f0', '#a8b0b8'
    if not ICON:                                          # the cathedral's twin spires across the street
        for x in (1.06, 1.18):
            S(cv, rect(x - 0.03, 0.42, x + 0.03, 0.86), '#d8d4cc', bv=0.006, sh=0.3)
            S(cv, poly([(x - 0.035, 0.42), (x, 0.20), (x + 0.035, 0.42)]), '#8a8a90', bv=0.006, gl=0.3, sh=0.2)
        S(cv, rect(1.03, 0.56, 1.21, 0.86), '#d8d4cc', bv=0.006, sh=0.3)
        D(cv, rarch(1.12, 0.66, 0.05, 0.80), '#6a5a5a', depth=-1)
        K.skyline(cv, base=0.86, x0=-0.26, x1=-0.02, n=4, hmin=0.18, hmax=0.36, col='#8a9aa8')
    # the square hall of white marble, a grid of tall openings
    hall = rect(0.08, 0.50, 0.70, 0.86)
    S(cv, hall, vgrad(white, darken(white, 0.12), 0.50, 0.86), bv=0.008, gl=0.2, sh=0.4)
    D(cv, union(*[rect(x - 0.012, 0.56, x + 0.012, 0.66) for x in np.arange(0.12, 0.68, 0.04)] + [rect(x - 0.012, 0.70, x + 0.012, 0.82) for x in np.arange(0.12, 0.68, 0.04)]), '#4a5a6a', depth=-1)
    D(cv, rect(0.08, 0.50, 0.70, 0.52), steel)
    # the great white dome with its steel ribs and spire
    dm = ell(0.39, 0.50, 0.22, 0.21) * band(-9, 0.502)
    S(cv, dm, rgrad(0.33, 0.36, 0.28, '#ffffff', '#b8bcc0'), bv=0.03, gl=0.7, sh=0.35)
    cv.over(steel, lines([((0.39 + 0.22 * math.cos(math.radians(a)), 0.50 - 0.21 * math.sin(math.radians(a))), (0.39, 0.29)) for a in (15, 45, 70, 110, 135, 165)], mw(0.004, 0.0018)) * dm * 0.6)
    thin(cv, line([(0.39, 0.29), (0.39, 0.20)], mw(0.012, 0.005)), steel, sh=0.1)
    # the single slender minaret with its steel lattice crown
    S(cv, rect(0.80, 0.20, 0.835, 0.86), hgrad('#ffffff', '#b8bcc0', 0.80, 0.835), bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(0.795, 0.12, 0.84, 0.20), '#c8ccd2', bv=0.004, gl=0.5, sh=0.2)
    cv.over('#5a6068', lines([((0.795, y), (0.84, y + 0.02)) for y in np.arange(0.12, 0.19, 0.02)] + [((0.84, y), (0.795, y + 0.02)) for y in np.arange(0.12, 0.19, 0.02)], mw(0.004, 0.0015)) * rect(0.795, 0.12, 0.84, 0.20) * 0.8)
    thin(cv, line([(0.8175, 0.12), (0.8175, 0.06)], mw(0.008, 0.003)), steel, sh=0)


# ===================================================================================== Information
@wonder('information', 'country', flank=None, tod='dusk', people='none', ground='#6a8a5a')
def hz_jatiya_sangsad_bhaban(cv):
    con, marble = '#c8a878', '#f2ece2'
    blocks = [(0.06, 0.40, 0.28, 0.66), (0.72, 0.36, 0.94, 0.66), (0.24, 0.30, 0.40, 0.66), (0.60, 0.28, 0.76, 0.66), (0.36, 0.20, 0.64, 0.66)]
    if not ICON:
        blocks = [(-0.22, 0.42, -0.02, 0.66), (1.02, 0.44, 1.24, 0.66)] + blocks
    for (x0, y0, x1, y1) in blocks:
        m = rect(x0, y0, x1, y1)
        S(cv, m, hgrad(lighten(con, 0.15), darken(con, 0.2), x0, x1), bv=0.008, gl=0.15, sh=0.35)
        cv.over(marble, lines([((x0, y), (x1, y)) for y in np.arange(y0 + 0.05, y1, 0.07)], mw(0.008, 0.003)) * m * 0.85)
    # the great openings: a circle in the centre, triangles and half-circles in the flanks
    D(cv, ell(0.50, 0.40, 0.10, 0.10), '#2a1e1a', depth=-1)
    cv.over('#f08a4a', ell(0.52, 0.42, 0.06, 0.06) * 0.35)
    D(cv, union(poly([(0.12, 0.62), (0.17, 0.48), (0.22, 0.62)]), poly([(0.78, 0.62), (0.83, 0.46), (0.88, 0.62)])), '#2a1e1a', depth=-1)
    D(cv, union(ell(0.32, 0.50, 0.04, 0.04) * band(-9, 0.50), rect(0.28, 0.50, 0.36, 0.62), ell(0.68, 0.48, 0.04, 0.04) * band(-9, 0.48), rect(0.64, 0.48, 0.72, 0.62)), '#2a1e1a', depth=-1)
    cv.add('#ffb060', band(0.1, 0.66) * rect(0.0 if ICON else XMIN, 0, 1.0 if ICON else XMAX, 1) * 0.12)
    cv.over('#5a6a4a', band(0.66, 0.68))
    mirror_water(cv, 0.68, tint='#4a4a6a', a=0.35)


@wonder('information', 'coast', flank=None, tod='dawn', water='#3a6a9a', ground='#e0d8c8', people='crowd')
def hz_global_vipassana_pagoda(cv):
    white, gold = '#f6f4ee', GOLD
    cv.add('#ffc0c8', band(0.0, 0.6) * 0.12)
    # the white terraces by the sea
    S(cv, rect(L0 if not ICON else 0.04, 0.80, L1 if not ICON else 0.96, 0.92), vgrad(white, darken(white, 0.15), 0.80, 0.92), bv=0.008, gl=0.2, sh=0.35)
    D(cv, union(*[rarch(x, 0.85, 0.03, 0.91) for x in np.arange(L0 + 0.04, L1, 0.07)]), '#8a7a6a', depth=-1)
    S(cv, rect(0.14, 0.72, 0.86, 0.80), vgrad(white, darken(white, 0.12), 0.72, 0.80), bv=0.008, gl=0.2, sh=0.3)
    for x in (0.14, 0.86):
        S(cv, poly([(x - 0.03, 0.72), (x, 0.62), (x + 0.03, 0.72)]), gold, bv=0.004, gl=0.7, sh=0.2)
    # the huge golden bell, broad and low
    bell_stupa(cv, 0.50, 0.73, 0.68, 0.92, col='#e8b040', terraces=2, dome=True)
    if not ICON:                                           # a glimpse of the pillarless hall within: rows of people sitting in silence
        win = rrect(1.00, 0.22, 1.24, 0.46, 0.02)
        S(cv, win, '#c8a060', bv=0.006, gl=0.3, sh=0.4)
        cv.over(rgrad(1.12, 0.26, 0.16, '#f8e8c0', '#a87a40'), rrect(1.01, 0.23, 1.23, 0.45, 0.018))
        for r_, y in enumerate((0.36, 0.40, 0.44)):
            for x in np.arange(1.03 + 0.01 * (r_ % 2), 1.22, 0.025):
                S(cv, union(ell(x, y, 0.009, 0.012), ell(x, y - 0.016, 0.005)), '#f4f0e6', bv=0.003, gl=0.2, sh=0.1, ol=0.3)


@wonder('information', 'city', flank=None, tod='day', people='crowd', ground='#a89a80')
def hz_delhi_metro(cv):
    con, silver, red, blue = '#c8c4bc', '#d8dce2', '#c8282a', '#2a4a9a'
    if not ICON:                                          # a Mughal tomb far off: red sandstone and a white dome
        S(cv, rect(1.02, 0.56, 1.24, 0.66), '#b0583a', bv=0.006, sh=0.3)
        D(cv, union(*[parch(x, 0.60, 0.03, 0.65, rise=0.02) for x in (1.06, 1.13, 1.20)]), '#5a2a1a', depth=-1)
        lead_dome(cv, 1.13, 0.56, 0.06, 0.06, col='#f2eee6', drum=0.03, drumc='#c8784a', windows=False, finial=GOLD)
    # the street below: traffic
    cv.over('#6a6a6a', band(0.88, 1.02))
    for i, x in enumerate(np.arange(L0, L1, 0.09)):
        c = ('#e8c020', '#3aa04a', '#c8282a', '#f2f2f2', '#2a6ac8')[i % 5]
        S(cv, rrect(x, 0.90 + 0.03 * (i % 2), x + 0.06, 0.94 + 0.03 * (i % 2), 0.01), c, bv=0.004, gl=0.4, sh=0.3)
    # the curving concrete viaduct on its T-piers
    P = bez((L0 if not ICON else -0.06, 0.70), (0.42, 0.68), (L1 if not ICON else 1.06, 0.38), 40)
    def scale(t):
        return 1.0 - 0.55 * t
    ts = np.linspace(0, 1, len(P))
    for t in (0.12, 0.34, 0.55, 0.74, 0.90):
        i = int(t * (len(P) - 1))
        x, y = P[i]
        s = scale(t)
        S(cv, rect(x - 0.022 * s, y + 0.05 * s, x + 0.022 * s, 0.90), vgrad(lighten(con, 0.1), darken(con, 0.15), y, 0.9), bv=0.006, gl=0.2, sh=0.3)
        S(cv, rect(x - 0.06 * s, y + 0.04 * s, x + 0.06 * s, y + 0.065 * s), con, bv=0.004, sh=0.2)
    top = [(x, y) for (x, y) in P]
    bot = [(x, y + 0.05 * scale(t)) for (x, y), t in zip(P, ts)]
    S(cv, poly(top + bot[::-1]), vgrad(lighten(con, 0.12), darken(con, 0.12), 0.38, 0.76), bv=0.006, gl=0.2, sh=0.35)
    # the train: silver cars, a red stripe, a blue window band, a rounded nose
    tr_top = [(x, y - 0.15 * scale(t)) for (x, y), t in zip(P, ts) if 0.04 < t < 0.96]
    tr_bot = [(x, y - 0.006) for (x, y), t in zip(P, ts) if 0.04 < t < 0.96]
    body = poly(tr_top + tr_bot[::-1])
    S(cv, body, vgrad('#f4f6f8', '#9aa0a8', 0.24, 0.70), bv=0.008, gl=0.6, sh=0.3)
    w_top = [(x, y - 0.12 * scale(t)) for (x, y), t in zip(P, ts) if 0.05 < t < 0.95]
    w_bot = [(x, y - 0.075 * scale(t)) for (x, y), t in zip(P, ts) if 0.05 < t < 0.95]
    D(cv, poly(w_top + w_bot[::-1]) * body, '#1e2a3a')
    s_top = [(x, y - 0.06 * scale(t)) for (x, y), t in zip(P, ts) if 0.04 < t < 0.96]
    s_bot = [(x, y - 0.045 * scale(t)) for (x, y), t in zip(P, ts) if 0.04 < t < 0.96]
    D(cv, poly(s_top + s_bot[::-1]) * body, red)
    gaps = []
    for t in (0.26, 0.46, 0.64, 0.80):
        i = int(t * (len(P) - 1))
        x, y = P[i]
        gaps.append([(x, y - 0.15 * scale(t)), (x, y)])
    cv.over('#4a4e56', lines(gaps, mw(0.008, 0.003)) * body)
    x0, y0 = tr_top[0]
    D(cv, ell(x0 + 0.02, y0 + 0.06, 0.03, 0.05) * body, blue)
    glowdot(cv, x0 + 0.015, y0 + 0.11, mw(0.012, 0.006), '#fff6d0', 0.8)


@wonder('information', 'sea', flank=None, tod='day', water='#2a7ab0', people='none')
def hz_marina_barrage(cv):
    steel, green = '#8a929c', '#5ab04a'
    # the city behind the calm bay, mirrored in it
    K.skyline(cv, base=0.50, x0=L0 if not ICON else 0.04, x1=L1 if not ICON else 0.96, n=int(9 * (L1 - L0)) if not ICON else 9, hmin=0.10, hmax=0.30, col='#7a8aa0')
    mirror_water(cv, 0.50, tint='#3a9aa8', a=0.55, ripple=False)
    # the barrage: concrete piers and steel crest gates holding the bay above the sea
    S(cv, rect(L0, 0.58, L1, 0.70), vgrad('#d8d8d4', '#9a9a96', 0.58, 0.70), bv=0.006, gl=0.2, sh=0.35)
    for x in np.arange(L0 + 0.04, L1, 0.09):
        S(cv, rect(x - 0.032, 0.565, x + 0.032, 0.66), vgrad(lighten(steel, 0.2), darken(steel, 0.2), 0.565, 0.66), bv=0.006, gl=0.6, sh=0.2)
        S(cv, rect(x + 0.034, 0.55, x + 0.054, 0.70), '#e8e8e4', bv=0.004, gl=0.3, sh=0.25)
    # the green roof where families fly kites
    roof = poly([(0.56, 0.58), (0.70, 0.46), (0.98 if ICON else 1.20, 0.44), (0.98 if ICON else 1.20, 0.58)])
    S(cv, union(roof, rect(0.56, 0.58, 0.98 if ICON else 1.20, 0.70)), vgrad('#e8ecec', '#a8acac', 0.44, 0.70), bv=0.006, gl=0.3, sh=0.35)
    S(cv, poly([(0.57, 0.575), (0.705, 0.455), (0.98 if ICON else 1.20, 0.435), (0.98 if ICON else 1.20, 0.47), (0.72, 0.49), (0.60, 0.585)]), vgrad('#8ad86a', green, 0.43, 0.59), bv=0.006, gl=0.3, sh=0.2)
    D(cv, rect(0.62, 0.60, 0.96 if ICON else 1.18, 0.66), '#3a5a6a')
    for x, y, c in ((0.70, 0.18, '#e8302a'), (0.86, 0.12, '#f0c020'), (0.58, 0.26, '#2a6ac8')) + (((1.08, 0.16, '#30a050'), (-0.12, 0.20, '#c83a8a')) if not ICON else ()):
        kite(cv, x, y, mw(0.035, 0.02), c, anchor=(x + 0.05, 0.46))
    for x in (0.78, 0.86):
        person(cv, x, 0.455, 0.08, d=-1, pose='raise', coat=('#e8302a', '#2a4a8a')[int(x * 10) % 2], legs='#3a3a40')
    # the sea in front, choppier
    cv.over(vgrad('#3a8ac0', '#1a4a7a', 0.70, 1.0), band(0.70, 1.02))
    cv.add('#ffffff', lines([((x, y), (x + 0.04, y - 0.006), (x + 0.08, y)) for y in np.arange(0.74, 1.0, 0.04) for x in np.arange(L0 + (y * 23) % 0.1, L1, 0.13)], mw(0.006, 0.0025)) * 0.45)


# ===================================================================================== National Wonders
@wonder('medieval', 'country', flank=None, tod='day', national=True, people='none', ground='#4a7a3a')
def hz_hospitals_of_jayavarman(cv):
    lat, sand = '#a8583a', '#a8a494'
    for i, x in enumerate(np.arange(L0, L1, 0.08)):               # the forest round the clearing
        broadleaf(cv, x, 0.58 + 0.02 * (i % 2), 0.24 + 0.05 * (i % 3), leaf=('#2f5a2a', '#3a6a2e', '#2a4a24')[i % 3])
    # the chapel's single sandstone tower behind the wall
    prang(cv, 0.50, 0.66, 0.56, 0.20, col=sand, tip=lighten(sand, 0.2), tiers=5)
    D(cv, rect(0.47, 0.50, 0.53, 0.58), darken(sand, 0.35), depth=-1)
    # the laterite enclosure wall, pitted, with its small gate
    wall = rect(L0, 0.66, L1, 0.86)
    S(cv, wall, vgrad(lighten(lat, 0.08), darken(lat, 0.2), 0.66, 0.86), bv=0.008, gl=0.1, sh=0.35)
    n = noise(cv.rng, 50, 2)
    cv.over(darken(lat, 0.45), wall * np.clip((n - 0.55) * 4, 0, 1) * 0.7)
    cv.over(darken(lat, 0.3), lines([((L0, y), (L1, y)) for y in (0.71, 0.76, 0.81)], mw(0.005, 0.002)) * wall * 0.5)
    S(cv, rect(L0, 0.645, L1, 0.67), lighten(lat, 0.1), bv=0.004, sh=0.2)
    S(cv, rect(0.40, 0.58, 0.60, 0.86), vgrad(sand, darken(sand, 0.2), 0.58, 0.86), bv=0.008, gl=0.15, sh=0.35)
    S(cv, poly([(0.38, 0.59), (0.42, 0.53), (0.58, 0.53), (0.62, 0.59)]), sand, bv=0.006, sh=0.3)
    D(cv, rect(0.46, 0.68, 0.54, 0.86), '#2a1e16', depth=-1)
    cv.over(vgrad('#7a6a4a', '#5a4a34', 0.86, 1.0), band(0.86, 1.02))
    if not ICON:                                           # thatched wards, attendants with jars and baskets of herbs
        for x in (-0.16, 1.14):
            S(cv, rect(x - 0.08, 0.80, x + 0.08, 0.92), '#8a6a44', bv=0.006, sh=0.3)
            S(cv, poly([(x - 0.11, 0.81), (x, 0.70), (x + 0.11, 0.81)]), '#c8a860', bv=0.01, gl=0.1, sh=0.3)
        for i, x in enumerate((0.02, 0.10, 0.90, 0.98)):
            person(cv, x, 0.98, 0.15, d=1 if x < 0.5 else -1, pose='carry', coat=('#e8dcc0', '#c8a060')[i % 2], legs='#6a4a3a', head='hair', skin=SKINS[3 + i % 2])
            S(cv, ell(x + (0.03 if x < 0.5 else -0.03), 0.89, 0.022, 0.026), ('#b0603a', '#6a8a3a')[i % 2], bv=0.006, gl=0.3, sh=0.2)


@wonder('renaissance', 'interior', flank=None, national=True, people='none')
def hz_ain_i_akbari(cv):
    saff, green, gold, ink = '#e8a030', '#1e5a3a', GOLD, '#2a1e16'
    # a carpet
    S(cv, poly([(-0.1, 0.70), (1.1, 0.70), (1.2, 1.05), (-0.2, 1.05)]), vgrad('#a8281e', '#6a1a14', 0.7, 1.0), bv=0.004, gl=0.1, sh=0, ol=0.3)
    cv.over('#e8b84a', lines([((x, 0.72), (x + (x - 0.5) * 0.3, 1.02)) for x in np.arange(-0.1, 1.1, 0.12)], mw(0.006, 0.0025)) * 0.35)
    if not ICON:                                           # scribes at work; through the arches, surveyors with rope and rods
        for x in (-0.20, -0.06):
            seated(cv, x, 0.86, 0.22, d=1, coat='#f2ece0', head='turban', headc=saff)
        for (ax, c) in ((1.06, '#7ab04a'), (1.20, '#8ac05a')):
            D(cv, parch(ax, 0.30, 0.10, 0.66, rise=0.06), c)
            cv.over('#c8e8f8', parch(ax, 0.30, 0.10, 0.48, rise=0.06) * 0.7)
            person(cv, ax - 0.02, 0.62, 0.12, d=1, pose='hold', coat='#f2ece0', head='turban', weapon_='staff')
        thin(cv, line([(1.02, 0.60), (1.24, 0.58)], mw(0.006, 0.0025)), '#c8a46a', sh=0)
    # the book, open: green leather boards, cream pages edged in gold, illuminated headpieces
    S(cv, poly([(0.06, 0.40), (0.50, 0.46), (0.94, 0.40), (0.96, 0.84), (0.50, 0.90), (0.04, 0.84)]), green, bv=0.01, gl=0.3, sh=0.5)
    for k in (-1, 1):
        pg = poly([(0.5, 0.45), (0.5 + k * 0.42, 0.39), (0.5 + k * 0.43, 0.81), (0.5, 0.87)])
        S(cv, pg, hgrad('#fbf4e0', '#e8dcc0', 0.5, 0.5 + k * 0.42) if k > 0 else hgrad('#e8dcc0', '#fbf4e0', 0.08, 0.5), bv=0.01, gl=0.2, sh=0, ol=0.4)
        hd = poly([(0.5 + k * 0.05, 0.47), (0.5 + k * 0.38, 0.425), (0.5 + k * 0.38, 0.50), (0.5 + k * 0.05, 0.545)])
        D(cv, hd, gold, bv=0.004, gl=0.6)
        D(cv, poly([(0.5 + k * 0.08, 0.48), (0.5 + k * 0.35, 0.44), (0.5 + k * 0.35, 0.49), (0.5 + k * 0.08, 0.53)]), '#2a4aa8')
        cv.over(saff, ells([(0.5 + k * (0.12 + 0.06 * j), 0.495 - 0.008 * j * 0.9, 0.012, 0.01) for j in range(4)]))
        cv.over(ink, lines([[(0.5 + k * 0.06, y + 0.06 * 0.0), (0.5 + k * 0.37, y - 0.04)] for y in np.arange(0.60, 0.82, 0.035)], mw(0.006, 0.0025)) * pg * 0.55)
        D(cv, sub(pg, poly([(0.5 + k * 0.03, 0.465), (0.5 + k * 0.40, 0.405), (0.5 + k * 0.41, 0.79), (0.5 + k * 0.03, 0.845)])), gold)
    S(cv, line([(0.5, 0.45), (0.5, 0.87)], mw(0.012, 0.005)), '#c8b490', bv=0.004, sh=0)
    # the surveyor's measuring rope, coiled, and a bamboo rod
    for i in range(4):
        S(cv, ring(0.80, 0.90, 0.13 - 0.02 * i, 0.05 - 0.008 * i, mw(0.02, 0.009)), '#c8a46a', bv=0.006, gl=0.3, sh=0.3)
    thin(cv, line([(0.10, 0.96), (0.62, 0.92)], mw(0.022, 0.009)), '#d8c070', sh=0.3)
    cv.over('#8a6a2a', lines([((x, 0.96 - (x - 0.10) * 0.077 - 0.012), (x, 0.96 - (x - 0.10) * 0.077 + 0.012)) for x in np.arange(0.16, 0.6, 0.08)], mw(0.006, 0.0025)) * 0.8)


@wonder('atomic', 'interior', flank=None, national=True, people='none')
def hz_planning_commission(cv):
    bp, wood = '#2a5aa8', '#a88a5a'
    # the tall window: a new dam and chimneys far away
    win = rect(0.58, 0.06, 0.92, 0.46)
    S(cv, win, '#6a6a62', bv=0.006, sh=0.35)
    cv.over(vgrad('#a8c8e0', '#e0e8e0', 0.08, 0.44), rect(0.60, 0.08, 0.90, 0.44))
    cv.over('#8a9a8a', poly([(0.60, 0.36), (0.66, 0.32), (0.70, 0.36), (0.76, 0.36), (0.80, 0.30), (0.90, 0.34), (0.90, 0.44), (0.60, 0.44)]))
    cv.over('#c8c4b8', poly([(0.66, 0.36), (0.80, 0.36), (0.79, 0.42), (0.67, 0.42)]))
    for x in (0.84, 0.87):
        cv.over('#7a6a5a', rect(x - 0.008, 0.24, x + 0.008, 0.40))
        cv.over('#d8d4cc', blur(ell(x + 0.02, 0.20, 0.025, 0.02), 0.01))
    cv.over('#5a5a52', lines([((0.75, 0.08), (0.75, 0.44)), ((0.60, 0.26), (0.90, 0.26))], mw(0.01, 0.004)))
    # the desk and the blueprint: a dam and a steel works drawn in white
    S(cv, poly([(-0.3, 0.56), (1.3, 0.56), (1.3, 1.05), (-0.3, 1.05)]), vgrad(lighten(wood, 0.1), darken(wood, 0.3), 0.56, 1.0), bv=0.006, gl=0.2, sh=0.2)
    sheet = poly([(0.08, 0.54), (0.80, 0.50), (0.88, 0.92), (0.10, 0.96)])
    S(cv, sheet, vgrad('#3a6ab8', '#1e4a8a', 0.5, 0.96), bv=0.006, gl=0.2, sh=0.4)
    cv.over('#8ab0e0', lines([((x, 0.52), (x + 0.04, 0.95)) for x in np.arange(0.12, 0.86, 0.06)] + [((0.08, y), (0.86, y - 0.04)) for y in np.arange(0.58, 0.96, 0.06)], mw(0.003, 0.0012)) * sheet * 0.4)
    wl = mw(0.010, 0.004)
    cv.over('#f4f8ff', lines([bez((0.16, 0.66), (0.30, 0.60), (0.44, 0.65), 12), bez((0.16, 0.74), (0.30, 0.68), (0.44, 0.73), 12),
                              [(0.16, 0.66), (0.16, 0.74)], [(0.44, 0.65), (0.44, 0.73)],
                              [(0.20, 0.84), (0.26, 0.78), (0.30, 0.78), (0.38, 0.90), (0.20, 0.90), (0.20, 0.84)]], wl) * sheet)
    cv.over('#f4f8ff', lines([[(0.52, 0.86), (0.52, 0.76), (0.58, 0.72), (0.58, 0.76), (0.64, 0.72), (0.64, 0.76), (0.70, 0.72), (0.70, 0.86), (0.52, 0.86)],
                              [(0.74, 0.86), (0.74, 0.60)], [(0.78, 0.86), (0.78, 0.63)], [(0.72, 0.60), (0.76, 0.60)]], wl) * sheet)
    # a pencil and a slide rule
    S(cv, line([(0.60, 0.97), (0.90, 0.88)], mw(0.022, 0.009)), '#e8c020', bv=0.004, gl=0.4, sh=0.4)
    S(cv, rot(rect(0.02, 0.60, 0.40, 0.64), 4, 0.21, 0.62), '#f2ece0', bv=0.004, gl=0.3, sh=0.4)
    cv.over('#3a3a3a', rot(lines([((x, 0.60), (x, 0.612)) for x in np.arange(0.04, 0.39, 0.02)], mw(0.004, 0.0015)), 4, 0.21, 0.62) * 0.8)
    if not ICON:                                          # officials and engineers at the table's ends
        for i, x in enumerate((-0.18, -0.07, 1.04, 1.16)):
            person(cv, x, 1.0, 0.46, d=1 if x < 0.5 else -1, pose='hold', coat=('#e8dcc0', '#c8b890', '#f2eee6', '#8a8a7a')[i], legs='#4a4a44',
                   head=('hair', 'cap', 'hair', 'hair')[i], headc='#f2f0ea' if i == 1 else None, weapon_='tablet' if i == 2 else None)


@wonder('information', 'mountain', flank=None, tod='day', national=True, people='crowd', ground='#5a9a4a')
def hz_gross_national_happiness(cv):
    # snow peaks beyond; the valley curving up like a smile; terraced fields, white farmhouses
    cv.fill(vgrad('#2f6fc4', '#bfe0f5', 0.0, 0.5))
    K.mountains(cv, 0.46, '#8a9ab0', n=5, height=0.24, snow=True)
    cv.over(vgrad('#7a9a7a', '#5a8a4a', 0.44, 0.60), band(0.455, 1.02))
    curves = [bez((L0, 0.34 + 0.085 * i), (0.5, 0.74 + 0.07 * i), (L1, 0.34 + 0.085 * i), 30) for i in range(9)]
    for i in range(8):
        m = poly(curves[i] + curves[i + 1][::-1])
        cv.over(vgrad(('#86cc52', '#62ac3c', '#9ad662')[i % 3], darken(('#86cc52', '#62ac3c', '#9ad662')[i % 3], 0.15), 0.3, 1.0), m)
    cv.over('#2f6a22', lines(curves[1:], mw(0.006, 0.0025)) * 0.55)
    for x, y in ((0.22, 0.70), (0.36, 0.78), (0.60, 0.78)) + (((-0.12, 0.60), (1.10, 0.60)) if not ICON else ()):
        house(cv, x, y, 0.10, 0.06, wall='#f4f2ec', roof='gable', roofc='#7a7a72', rh=0.03, windows='rows', winc='#8a3a2a', door=False)
    # a string of prayer flags from the mast, and the tall white flag on its pole
    flags = ('#2a5ac8', '#f4f4f0', '#c8282a', '#3aa04a', '#f0c020')
    pts = bez((0.74, 0.20), (0.40, 0.52), (0.08, 0.50), 16)
    for i, (x, y) in enumerate(pts[1:-1]):
        S(cv, rect(x - 0.02, y, x + 0.02, y + 0.045), flags[i % 5], bv=0.004, gl=0.3, sh=0.2, ol=0.4)
    thin(cv, line(pts, mw(0.004, 0.0015)), '#5a4a3a', sh=0, ol=0.2)
    thin(cv, line([(0.74, 0.94), (0.74, 0.10)], mw(0.016, 0.006)), '#e8e4dc', sh=0.3)
    S(cv, poly([(0.75, 0.14), (0.81, 0.15), (0.82, 0.40), (0.80, 0.62), (0.75, 0.62)]), vgrad('#ffffff', '#d8dce0', 0.14, 0.62), bv=0.008, gl=0.3, sh=0.3)
    S(cv, poly([(0.725, 0.11), (0.74, 0.07), (0.755, 0.11)]), GOLD, bv=0.004, gl=0.7, sh=0.1)
    if not ICON:                                           # a surveyor with a notebook talking with villagers in a courtyard
        person(cv, 1.02, 0.96, 0.18, d=-1, pose='hold', coat='#3a4a6a', legs='#2a2a30', weapon_='tablet')
        for i, x in enumerate((1.12, 1.20)):
            person(cv, x, 0.96, 0.17, d=-1, coat=('#8a2a3a', '#c8a030')[i], legs=('#2a3a6a', '#6a2a2a')[i], head='hair')


if __name__ == '__main__':
    run('icons_r11_pb', ICONS, 'r11_pb', procs=4)
