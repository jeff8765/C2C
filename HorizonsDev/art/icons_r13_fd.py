"""Round 13 "Deep Time" - batch FD (Act I "The Thaw"): 24 story pictures (256 x 256, @event) and 10 wonders (icon 64 +
splash 720 x 480, @wonder) of staging/FD/art_FD.tsv. Painter r13-art, 2026-12-05.

Ice Age subjects. Figures are the kit's faceless silhouettes in furs and hides; no text, no flags, no portraits. In the
floods and sea-level pictures the people are walking, wading or watching - never shown in distress.

    $env:PAINT_MODE='event';  python icons_r13_fd.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r13_fd/event
    python icons_r13_fd.py [ids] --procs 4                                                         -> out/r13_fd/icon
    $env:PAINT_MODE='splash'; python icons_r13_fd.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r13_fd/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import tufts, blob, curve, ridge, dog                    # noqa: F401
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r8_threads_c import deer, gull, giraffe_full                         # noqa: F401
from icons_r11_wm import figure, basket, palm_tree, blobm, tex, specks, smoke    # noqa: F401
from icons_r11_pc import birch                                                  # noqa: F401
from icons_r12_ke import water, rapids, foam, rocks, scatter, reeds             # noqa: F401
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


def g3_cottage(cam, cv, x0, x1, z0, z1, side, along='z', hw=0.95, hr=1.70, wall='#9aa08c', roof='#8a7a52', seed=1, air='#2c8a90', k=0.0, door=True, light=None, shade=(0.62, 0.86, 1.0)):
    """a small stone house in perspective, its roof along z (gable towards us) or along x (long wall towards us); side = 1: its right wall is seen; light = colour of its windows"""
    P = cam.p
    t_ = lambda c: mix(c, air, k)
    f_ = lambda v: v + (1 - v) * 0.7 * k
    xs = x1 if side > 0 else x0
    sg = 1 if side > 0 else -1
    xm, zm = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    t2 = KS.tile(1.2, 32)

    def stones(q, m, u, v, sh, sd_):
        s, t = g3_uv(q)
        tn, jt = g3_stones(s * u, t * v, sd_, 0.9, 1.4)
        c = C(t_(wall)) * (0.74 + 0.46 * tn)[..., None] * (0.52 + 0.48 * KS.step(0.03, 0.22, jt))[..., None] * (0.80 + 0.24 * np.clip(t, 0, 1))[..., None]
        c = KS.lerp3(c, t_('#4a7a4a'), 0.55 * KS.step(0.42, 0.0, t + 0.10 * KS.samp(t2, s * 0.8, t * 0.8)))
        cv.over(np.clip(c * sh, 0, 1).astype(np.float32), m)

    def thatch(q, sh, sd_):
        m = poly(q)
        s, t = g3_uv(q)
        n = KS.samp(KS.tile(1.1, 35), s * 1.9 + 0.1 * sd_, t * 0.22)
        c = C(t_(roof)) * np.clip(0.90 + 0.17 * n + 0.18 * t, 0.4, 1.4)[..., None] * (1 - 0.22 * KS.step(0.16, 0.02, np.abs((t * 3.0) % 1.0 - 0.5) * 2 - 0.0))[..., None]
        c = KS.lerp3(c, t_('#4f8a4a'), 0.60 * KS.step(0.3, 1.2, KS.samp(KS.tile(1.7, 31), s * 0.4 + 0.3 * sd_, t * 0.4)))
        cv.over(np.clip(c * sh, 0, 1).astype(np.float32), m)
        return m
    o = 0.16
    u_ = lambda z: cam.f / z
    if along == 'z':
        q = [P(xs, 0, z0), P(xs, 0, z1), P(xs, hw, z1), P(xs, hw, z0)]
        m = poly(q)
        cv.mul(blur(shift(m, 0.0, 0.008), 0.010), 0.30 * (1 - k))
        stones(q, m, 9, 7, f_(shade[0]), seed)
        g = poly([P(x0, 0, z0), P(x1, 0, z0), P(x1, hw, z0), P(xm, hr, z0), P(x0, hw, z0)])
        stones([P(x0, 0, z0), P(x1, 0, z0), P(x1, hr, z0), P(x0, hr, z0)], g, 11, 12, f_(shade[1]), seed + 3)
        dr = o * (hr - hw) / (0.5 * (x1 - x0))
        thatch([P(xs + sg * o, hw - dr, z0 - 0.12), P(xs + sg * o, hw - dr, z1 + 0.12), P(xm, hr + 0.06, z1 + 0.12), P(xm, hr + 0.06, z0 - 0.12)], f_(shade[2] * 0.82), seed)
        for a in (xs + sg * o, (x0 if side > 0 else x1) - sg * o):
            A, B = P(xm, hr + 0.04, z0 - 0.12), P(a, hw - dr, z0 - 0.12)
            g3_s(cv, KP.tube([A, B], [0.17 * u_(z0), 0.15 * u_(z0)]), t_(lighten(roof, 0.10)), bv=0.004, sh=0.35 * (1 - k), ol=0.4 * (1 - k), ow=0.003)
        dx_, wy = xm + 0.02, 0.0
        if door:
            g3_s(cv, poly([P(dx_ - 0.22, 0, z0), P(dx_ + 0.22, 0, z0), P(dx_ + 0.22, 0.78, z0), P(dx_ - 0.22, 0.78, z0)]), t_('#c0bca4'), bv=0.002, sh=0.1, ol=0.3 * (1 - k), ow=0.002)
            cv.over(t_('#122a30'), poly([P(dx_ - 0.16, 0, z0), P(dx_ + 0.16, 0, z0), P(dx_ + 0.16, 0.70, z0), P(dx_ - 0.16, 0.70, z0)]))
        w = (P(dx_ - 0.10, 1.02, z0), P(dx_ + 0.10, 1.26, z0))
        cv.over(t_('#122a30') if light is None else light, rect(w[0][0], w[1][1], w[1][0], w[0][1]))
        for a in (0.32, 0.68):
            zz = z0 + a * (z1 - z0)
            cv.over(t_('#122a30') if light is None else light, poly([P(xs, 0.34, zz - 0.12), P(xs, 0.34, zz + 0.12), P(xs, 0.66, zz + 0.12), P(xs, 0.66, zz - 0.12)]))
    else:
        q = [P(xs, 0, z0), P(xs, 0, z1), P(xs, hw, z1), P(xs, hr, zm), P(xs, hw, z0)]
        m = poly(q)
        cv.mul(blur(shift(m, 0.0, 0.008), 0.010), 0.30 * (1 - k))
        stones([P(xs, 0, z0), P(xs, 0, z1), P(xs, hr, z1), P(xs, hr, z0)], m, 8, 12, f_(shade[0]), seed)
        q = [P(x0, 0, z0), P(x1, 0, z0), P(x1, hw, z0), P(x0, hw, z0)]
        stones(q, poly(q), 14, 7, f_(shade[1]), seed + 3)
        thatch([P(x0 - o, hw - 0.10, z0 - 0.14), P(x1 + o, hw - 0.10, z0 - 0.14), P(x1 + o, hr + 0.05, zm), P(x0 - o, hr + 0.05, zm)], f_(shade[2]), seed)
        cv.mul(blur(line([P(x0 - o, hw - 0.12, z0 - 0.14), P(x1 + o, hw - 0.12, z0 - 0.14)], 0.05 * u_(z0)), 0.003), 0.45 * (1 - k))
        g3_s(cv, KP.tube([P(x0 - o, hr + 0.06, zm), P(xm, hr + 0.02, zm), P(x1 + o, hr + 0.06, zm)], [0.12 * u_(zm)] * 3), t_(lighten(roof, 0.12)), bv=0.004, sh=0.2 * (1 - k), ol=0.35 * (1 - k), ow=0.003)
        g3_s(cv, poly([P(xm - 0.22, 0, z0), P(xm + 0.22, 0, z0), P(xm + 0.22, 0.76, z0), P(xm - 0.22, 0.76, z0)]), t_('#c0bca4'), bv=0.002, sh=0.1, ol=0.3 * (1 - k), ow=0.002)
        cv.over(t_('#122a30'), poly([P(xm - 0.16, 0, z0), P(xm + 0.16, 0, z0), P(xm + 0.16, 0.69, z0), P(xm - 0.16, 0.69, z0)]))
        for a in (0.22, 0.78):
            x = x0 + a * (x1 - x0)
            cv.over(t_('#122a30') if light is None else light, poly([P(x - 0.12, 0.34, z0), P(x + 0.12, 0.34, z0), P(x + 0.12, 0.66, z0), P(x - 0.12, 0.66, z0)]))


def g3_fish(cv, x, y, s, d=1, col='#7fa8a8', belly='#e4f0e4', fin='#5f8a8a', ang=0.0, band_=None):
    """a fish from the side, s = its length"""
    ca, sa = math.cos(ang), math.sin(ang)
    F = lambda a, b: (x + d * (a * ca - b * sa) * s, y - (b * ca + a * sa) * s)
    q = dict(gl=0.35, ol=0.4, ow=0.003)
    g3_s(cv, KP.curve_m([F(-0.34, 0.0), F(-0.52, 0.16), F(-0.47, 0.0), F(-0.52, -0.15)], 4), fin, bv=0.01 * s, sh=0.1, **q)
    for pts in ([F(-0.10, 0.11), F(0.02, 0.21), F(0.16, 0.12)], [F(-0.28, 0.06), F(-0.20, 0.14), F(-0.12, 0.09)], [F(-0.22, -0.07), F(-0.14, -0.16), F(-0.04, -0.10)]):
        cv.over(fin, poly(pts) * 0.9)
    m = KP.curve_m([F(0.50, 0.00), F(0.38, 0.085), F(0.16, 0.135), F(-0.10, 0.115), F(-0.34, 0.035), F(-0.34, -0.030), F(-0.10, -0.110), F(0.16, -0.125), F(0.38, -0.075)])
    g3_s(cv, m, vgrad(lighten(col, 0.12), belly, y - 0.10 * s, y + 0.09 * s), bv=0.035 * s, sh=0.15, **q)
    if band_:
        for a in (-0.18, -0.06, 0.06, 0.18):
            cv.over(band_, KP.tube([F(a, 0.13), F(a - 0.03, 0.04)], [0.030 * s, 0.018 * s]) * m * 0.8)
    cv.over(fin, KP.tube([F(0.18, -0.02), F(0.05, -0.08)], [0.05 * s, 0.02 * s]) * 0.9)
    cv.mul(KP.tube([F(0.27, 0.085), F(0.235, 0.0), F(0.27, -0.075)], [0.006 * s, 0.012 * s, 0.006 * s], bend=0.3) * m, 0.4)
    cv.over('#f8f4d8', ell(*F(0.375, 0.022), 0.030 * s))
    cv.over('#0c1416', ell(*F(0.380, 0.022), 0.019 * s))


def g3_stump(cv, x, base, s, col='#5a4a38', seed=0, dark=0.0):
    """the stump of a tree that the sea drowned: gnarled roots, a splintered top"""
    rg = np.random.default_rng(300 + seed)
    q = dict(gl=0.1, ol=0.5, ow=0.005)
    c = darken(col, dark)
    for j, a in enumerate((-1.0, -0.62, 0.55, 1.0, -0.25, 0.22)):
        l = (0.95 + 0.4 * rg.random()) * s
        g3_s(cv, KP.tube([(x + 0.10 * a * s, base - 0.30 * s), (x + 0.30 * a * l, base - 0.16 * s), (x + 0.60 * a * l, base - 0.055 * s + 0.05 * s * (j % 2)), (x + 0.95 * a * l, base + 0.03 * s + 0.05 * s * (j % 2))], [0.30 * s, 0.22 * s, 0.12 * s, 0.03 * s], bend=0.25), darken(c, 0.12 * (j % 2)), bv=0.045 * s, sh=0.35, **q)
    top = [(-0.27, 0.62), (-0.22, 0.86), (-0.14, 0.72), (-0.08, 0.98), (0.0, 0.76), (0.07, 0.90), (0.13, 0.70), (0.20, 0.80), (0.27, 0.58)]
    m = poly([(x - 0.30 * s, base - 0.02 * s), (x - 0.24 * s, base - 0.30 * s)] + [(x + a * s, base - b * s) for a, b in top] + [(x + 0.24 * s, base - 0.30 * s), (x + 0.32 * s, base - 0.02 * s)])
    g3_s(cv, m, vgrad(lighten(c, 0.22), darken(c, 0.30), base - s, base), bv=0.055 * s, sh=0.35, **q)
    for j in range(8):
        a = -0.23 + 0.065 * j
        cv.mul(KP.tube([(x + a * s * 0.9, base - 0.70 * s), (x + (a + 0.02 * (-1) ** j) * s, base - 0.36 * s), (x + a * 1.15 * s, base - 0.05 * s)], [0.006 * s, 0.020 * s, 0.010 * s], bend=0.3) * m, 0.40)
    cv.over('#5f9a4a', blur(KP.tube([(x - 0.22 * s, base - 0.66 * s), (x - 0.20 * s, base - 0.36 * s), (x - 0.30 * s, base - 0.10 * s)], [0.05 * s, 0.10 * s, 0.05 * s]), 0.02 * s) * m * 0.55)


def g3_seal(cv, x, y, s, d=1, col='#8f9aa0'):
    """a grey seal that glides through the water and looks at us with its big dark eyes; s = its length"""
    F = lambda a, b: (x + d * a * s, y - b * s)
    q = dict(gl=0.3, ol=0.45, ow=0.004)
    for g, o in ((1, 0.02), (-1, -0.03)):
        g3_s(cv, KP.curve_m([F(-0.42, 0.02 + o), F(-0.58, 0.09 * g + o), F(-0.66, 0.06 * g + o), F(-0.56, 0.0 + o)], 4), darken(col, 0.25), bv=0.012 * s, sh=0.15, **q)
    m = KP.curve_m([F(-0.47, 0.01), F(-0.30, 0.085), F(-0.05, 0.135), F(0.18, 0.130), F(0.30, 0.125), F(0.39, 0.160), F(0.47, 0.140), F(0.525, 0.070), F(0.505, 0.010), F(0.42, -0.030), F(0.28, -0.045), F(0.05, -0.090), F(-0.20, -0.075), F(-0.42, -0.030)])
    g3_s(cv, m, vgrad(lighten(col, 0.10), '#dfe8e2', y - 0.14 * s, y + 0.09 * s), bv=0.045 * s, sh=0.3, **q)
    rg = np.random.default_rng(4)
    for j in range(46):
        a, b = -0.40 + 0.72 * rg.random(), 0.03 + 0.09 * rg.random()
        cv.over(darken(col, 0.35), ell(*F(a, b), (0.007 + 0.010 * rg.random()) * s, (0.005 + 0.006 * rg.random()) * s) * m * 0.55)
    g3_s(cv, KP.curve_m([F(0.14, -0.045), F(0.20, -0.055), F(0.12, -0.20), F(0.03, -0.235), F(0.055, -0.13)], 4), darken(col, 0.20), bv=0.012 * s, sh=0.2, **q)
    for a, b in ((0.415, 0.090), (0.487, 0.088)):
        cv.over('#101a1c', ell(*F(a, b), 0.020 * s, 0.022 * s))
        cv.over('#ffffff', ell(*F(a - 0.007 * d, b + 0.008), 0.0065 * s))
    g3_s(cv, ell(*F(0.475, 0.030), 0.036 * s, 0.026 * s), '#e8eee8', bv=0.012 * s, sh=0.1, **q)
    cv.over('#2a3438', ell(*F(0.482, 0.046), 0.016 * s, 0.010 * s))
    for g in (-1, 0, 1):
        cv.over('#f4fff8', KP.tube([F(0.455, 0.028 + 0.008 * g), F(0.385, 0.022 + 0.022 * g)], [0.004 * s, 0.002 * s]) * 0.8)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05

# fur clothing: (coat, legs, hood)
FURS = (('#7a5a3a', '#4a3624', '#8a6a48'), ('#8e6e4c', '#54402c', '#a0805c'), ('#5e4630', '#3a2c20', '#705842'),
        ('#a08058', '#5a4430', '#b09068'), ('#6a5040', '#40302a', '#7c624e'))
HIDE = '#b08a5e'
IVORY = '#efe6cc'
OCHRE = '#b0402a'


# ===================================================================================== people and things
def fur(cv, x, base, s, d=1, pose='stand', i=0, hat='hood', skin=None, **kw):
    """A person in fur or hide clothing (hood or bare hair)."""
    c = FURS[i % len(FURS)]
    return figure(cv, x, base, s, d=d, pose=pose, coat=c[0], legs=c[1], skin=skin or SKINS[2 + (i % 2)], hat=hat,
                  hatc=c[2] if hat == 'hood' else None, **kw)


def wade(cv, x, base, s, y_w, col, a=0.9):
    """Water over the legs of a figure standing in it: from the water line y_w down to below the feet."""
    m = blur(rect(x - s * 0.30, y_w, x + s * 0.30, base + 0.02), 0.004)
    cv.over(col, m * a)
    cv.add('#ffffff', line([(x - s * 0.22, y_w), (x + s * 0.22, y_w)], 0.004) * 0.6)


def spear_(cv, P, s, d=1, L=1.25, col='#7a5a34', tip='#8a8478', up=0.8):
    """A wooden spear with a stone point through the leading hand (up = steepness)."""
    hx, hy = P['a1'][1]
    ang = math.atan2(up, 0.35)
    dx, dy = math.cos(ang) * d, -math.sin(ang)
    a = (hx - dx * s * L * 0.45, hy - dy * s * L * 0.45)
    b = (hx + dx * s * L * 0.55, hy + dy * s * L * 0.55)
    thin(cv, line([a, b], s * 0.025), col)
    px, py = -dy, dx
    S(cv, poly([(b[0] + dx * s * 0.10, b[1] + dy * s * 0.10), (b[0] + px * s * 0.03, b[1] + py * s * 0.03),
                (b[0] - px * s * 0.03, b[1] - py * s * 0.03)]), tip, bv=0.003, gl=0.4, sh=0.1)


def bow_(cv, P, s, d=1, col='#6a4a2a'):
    """A self bow held upright in the leading hand, string drawn back a little."""
    hx, hy = P['a1'][1]
    pts = bez3((hx - d * s * 0.02, hy - s * 0.36), (hx + d * s * 0.14, hy - s * 0.16), (hx + d * s * 0.14, hy + s * 0.16),
               (hx - d * s * 0.02, hy + s * 0.36), n=16)
    thin(cv, line(pts, s * 0.03), col)
    cv.over('#e8e0cc', lines([((hx - d * s * 0.02, hy - s * 0.36), (hx - d * s * 0.10, hy)), ((hx - d * s * 0.10, hy), (hx - d * s * 0.02, hy + s * 0.36))], 0.0025) * 0.9)


def campfire(cv, x, base, s, smoke_=True, glow=0.4):
    thin(cv, union(line([(x - s * 0.5, base), (x + s * 0.4, base - s * 0.12)], s * 0.12), line([(x + s * 0.5, base), (x - s * 0.4, base - s * 0.12)], s * 0.12)), '#3a2618')
    K.flame(cv, x, base - s * 0.05, s * 1.3)
    lightpool(cv, x, base - s * 0.4, s * 6, '#ffa040', glow)
    if smoke_:
        smoke(cv, x + s * 0.2, base - s * 2.2, s * 0.6, n=5, col='#d0ccc4', a=0.45, drift=(0.03, -0.07))


def hide_tent(cv, cx, base, w, h, col=HIDE, snow=0.0):
    """A conical tent of sewn hides with its poles crossing above the smoke hole."""
    top = base - h
    poles = [((cx - w * 0.05, top + h * 0.06), (cx + w * 0.10, top - h * 0.16)), ((cx + w * 0.05, top + h * 0.06), (cx - w * 0.12, top - h * 0.14)),
             ((cx, top + h * 0.06), (cx + w * 0.01, top - h * 0.18))]
    thin(cv, lines(poles, max(0.003, w * 0.025)), '#4a3020')
    m = poly([(cx - w / 2, base), (cx - w * 0.06, top), (cx + w * 0.06, top), (cx + w / 2, base)])
    S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(col, 0.4), lines([((cx - w * 0.04, top + h * 0.05), (cx - w * 0.30, base)), ((cx + w * 0.04, top + h * 0.05), (cx + w * 0.22, base)),
                                     ((cx - w * 0.36, base - h * 0.3), (cx + w * 0.36, base - h * 0.3))], 0.0025) * m * 0.6)
    D(cv, poly([(cx - w * 0.13, base), (cx - w * 0.02, base - h * 0.45), (cx + w * 0.08, base)]), '#2a1e14', depth=-1)
    if snow:
        cv.over('#f4f8fc', blur(poly([(cx - w * 0.56, base + 0.005), (cx - w * 0.40, base - h * snow), (cx + w * 0.40, base - h * snow * 0.8),
                                      (cx + w * 0.56, base + 0.005)]), 0.006))


def brush_hut(cv, cx, base, w, h, col='#8a7048', lit=0.0):
    """An oval hut of branches and brushwood."""
    m = ell(cx, base, w / 2, h) * band(-9, base)
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), base - h, base), bv=0.012, gl=0.15, sh=0.35)
    rng = cv.rng
    segs = []
    for _ in range(int(40 * w / 0.2)):
        a = math.pi * (0.1 + 0.8 * rng.random())
        r0 = 0.3 + 0.7 * rng.random()
        x0, y0 = cx - math.cos(a) * w / 2 * r0, base - math.sin(a) * h * r0
        segs.append(((x0, y0), (x0 + (rng.random() - 0.5) * w * 0.25, y0 + h * 0.18)))
    cv.over(darken(col, 0.45), lines(segs, mw(0.003, 0.0015)) * m * 0.7)
    cv.over(lighten(col, 0.3), lines([((a[0] + 0.003, a[1]), (b[0] + 0.003, b[1])) for a, b in segs[::3]], mw(0.002, 0.001)) * m * 0.5)
    D(cv, ell(cx + w * 0.12, base, w * 0.11, h * 0.42) * band(-9, base), '#22180e', depth=-1)
    if lit:
        cv.add('#ffb060', ell(cx + w * 0.12, base - h * 0.12, w * 0.06, h * 0.2) * lit)


def stone_hut(cv, cx, base, w, h, stone='#9a9284', roof='#9a8048'):
    """A round hut half sunk into the slope: a low drystone wall and a conical brush roof."""
    wall = rect(cx - w / 2, base - h * 0.38, cx + w / 2, base)
    S(cv, union(wall, ell(cx, base, w / 2, h * 0.08)), vgrad(lighten(stone, 0.1), darken(stone, 0.3), base - h * 0.4, base), bv=0.008, gl=0.2, sh=0.35)
    rng = cv.rng
    st = []
    for row in range(3):
        y = base - h * (0.08 + 0.12 * row)
        x = cx - w / 2 + (row % 2) * w * 0.05
        while x < cx + w / 2:
            ww = w * (0.08 + 0.06 * rng.random())
            st.append((x + ww / 2, y, ww / 2, h * 0.05))
            x += ww * 1.05
    cv.over(darken(stone, 0.45), (wall - ells(st)).clip(0, 1) * 0.45)
    S(cv, poly([(cx - w * 0.58, base - h * 0.36), (cx, base - h), (cx + w * 0.58, base - h * 0.36)]),
      vgrad(lighten(roof, 0.15), darken(roof, 0.3), base - h, base - h * 0.36), bv=0.008, gl=0.2, sh=0.3)
    cv.over(darken(roof, 0.4), lines([((cx, base - h), (cx + k * w * 0.11, base - h * 0.37)) for k in range(-5, 6)], mw(0.0025, 0.0012)) * 0.5)
    D(cv, rect(cx + w * 0.06, base - h * 0.30, cx + w * 0.22, base), '#2a2018', depth=-1)


def standing_stone(cv, x, base, h, w=None, col='#8a8478', lean=0.0):
    w = w or h * 0.32
    m = poly([(x - w / 2, base), (x - w * 0.42 + lean, base - h * 0.85), (x - w * 0.1 + lean, base - h), (x + w * 0.38 + lean, base - h * 0.92), (x + w / 2, base)])
    S(cv, m, hgrad(lighten(col, 0.15), darken(col, 0.3), x - w / 2, x + w / 2), bv=w * 0.2, gl=0.2, sh=0.35)
    tex(cv, m, 0.25, 40)
    return m


def dugout(cv, cx, wl, L, d=1, col='#5a3a22', people=0, coats=(0, 1), tool=None):
    """A log boat (or reed bundle boat when col is pale) on the water line wl; optional paddlers."""
    h = L * 0.10
    m = poly([(cx - L / 2, wl - h), (cx + L / 2, wl - h * 1.2), (cx + L * 0.44, wl + h * 0.4), (cx - L * 0.44, wl + h * 0.4)])
    for k in range(people):
        x = cx + (k - (people - 1) / 2) * L * 0.36
        P = fur(cv, x, wl + h * 0.2, L * 0.55, d=d, pose='kneel' if tool is None else 'hold', i=coats[k % len(coats)], hat='hair')
        if tool == 'spear' and k == 0:
            spear_(cv, P, L * 0.55, d=d, up=1.4)
        elif tool is None:
            hx, hy = P['a1'][1]
            thin(cv, line([(hx - d * L * 0.06, hy - L * 0.10), (hx + d * L * 0.10, wl + h * 0.6)], L * 0.02), '#6a4a2a')
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), wl - h, wl + h * 0.4), bv=h * 0.5, gl=0.3, sh=0.3)
    if col in ('#d8b860', '#c8a850'):
        cv.over(darken(col, 0.4), lines([((cx + k * L * 0.09, wl - h * 1.1), (cx + k * L * 0.09, wl + h * 0.4)) for k in range(-4, 5)], 0.003) * m * 0.7)
    cv.add('#ffffff', line([(cx - L * 0.5, wl + h * 0.5), (cx + L * 0.5, wl + h * 0.5)], 0.003) * 0.4)


def mammoth(cv, cx, base, s, d=1, col='#6a4026', tusk_c=IVORY, walk=0.0, old=False):
    """Woolly mammoth in side view, (cx, base) = under the belly at foot level, s = height of the head dome."""
    P = lambda u, v: (cx + d * u * s, base - v * s)
    far = darken(col, 0.32)
    for u, k in ((-0.30, 1), (0.14, -1)):
        o = walk * k * 0.06
        S(cv, poly([P(u - 0.07, 0.56), P(u + 0.07, 0.56), P(u + o + 0.06, 0.02), P(u + o - 0.06, 0.02)]), far, bv=s * 0.03, gl=0.1, sh=0.2)
    body = union(ell(*P(-0.06, 0.60), s * 0.40, s * 0.25), ell(*P(0.14, 0.72), s * 0.26, s * 0.25), ell(*P(-0.34, 0.56), s * 0.17, s * 0.20),
                 ell(*P(0.32, 0.86), s * 0.15, s * 0.15),
                 poly([P(0.20, 0.96), P(0.40, 0.92), P(0.50, 0.70), P(0.46, 0.54), P(0.26, 0.56)]))
    legs = union(*[poly([P(u - 0.07, 0.56), P(u + 0.07, 0.56), P(u + o + 0.065, 0.0), P(u + o - 0.065, 0.0)]) for u, o in ((-0.20, -walk * 0.06), (0.26, walk * 0.06))])
    fr = []
    for i, u in enumerate(np.arange(-0.48, 0.38, 0.06)):
        fr += [P(u, 0.46), P(u + 0.03, 0.30 - 0.03 * (i % 2))]
    fringe = poly([P(-0.50, 0.52)] + fr + [P(0.38, 0.52)])
    trunk = taper(bez3(P(0.45, 0.72), P(0.58, 0.48), P(0.52, 0.20), P(0.44, 0.08 if not walk else 0.14), n=18), s * 0.11, s * 0.045)
    tail = taper([P(-0.48, 0.66), P(-0.54, 0.50)], s * 0.04, s * 0.02)
    m = union(body, legs, fringe, trunk, tail)
    S(cv, m, vgrad(lighten(col, 0.14), darken(col, 0.28), base - s, base), bv=s * 0.06, gl=0.12, sh=0.3, ol=0.55)
    rng = cv.rng
    hair = [(P(u, 0.85 - 0.25 * abs(u)), P(u - 0.04, 0.34)) for u in np.arange(-0.46, 0.40, 0.045)]
    cv.mul(lines(hair, mw(0.004, 0.002)) * m, 0.28)
    cv.over(lighten(col, 0.35 if not old else 0.55), lines([(P(u, 0.84 - 0.2 * abs(u)), P(u - 0.02, 0.62)) for u in np.arange(-0.40, 0.30, 0.09)], mw(0.003, 0.0015)) * m * 0.5)
    if old:
        cv.over('#d8ccb8', blur(ell(*P(0.30, 0.90), s * 0.12, s * 0.08), 0.01) * m * 0.45)
    S(cv, ell(*P(0.24, 0.78), s * 0.06, s * 0.09), darken(col, 0.25), bv=0.004, gl=0.1, sh=0.1, ol=0.3)
    cv.over('#140c08', ell(*P(0.38, 0.80), s * 0.022, s * 0.02))
    tusk = taper(bez3(P(0.44, 0.60), P(0.62, 0.38), P(0.86, 0.40), P(0.84, 0.62 if not old else 0.56), n=20), s * 0.055, s * 0.02)
    S(cv, tusk, vgrad('#fffaf0', darken(tusk_c, 0.2), base - s * 0.62, base - s * 0.38), bv=s * 0.02, gl=0.5, sh=0.2, ol=0.5)
    return m


def birds(cv, pts, s, col='#2a2a30', a=0.9):
    segs = []
    for (x, y) in pts:
        segs += [((x - s, y - s * 0.4), (x, y)), ((x, y), (x + s, y - s * 0.4))]
    cv.over(col, lines(segs, max(0.0025, s * 0.22)) * a)


def ice_wall(cv, x0, x1, top, bot, jag=0.03, n=14, col='#eaf4fa', shade='#7aa8c8'):
    """The front of a glacier: a jagged white top, blue shadowed crevasses running down."""
    rng = cv.rng
    pts = [(x0, bot)]
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, top + jag * (rng.random() - 0.3)))
    pts.append((x1, bot))
    m = poly(pts)
    S(cv, m, vgrad(col, shade, top, bot), bv=0.01, gl=0.35, sh=0.3, ol=0.35)
    segs = []
    for _ in range(int(n * 2.5)):
        x = x0 + (x1 - x0) * rng.random()
        y = top + (bot - top) * 0.1 * rng.random()
        segs.append(((x, y + jag), (x + (rng.random() - 0.5) * 0.02, bot)))
    cv.over(darken(shade, 0.15), lines(segs, mw(0.004, 0.0015)) * m * 0.55)
    cv.add('#ffffff', lines([((a[0] + 0.004, a[1]), (b[0] + 0.004, b[1])) for a, b in segs[::2]], mw(0.002, 0.001)) * m * 0.35)
    return m


def flake(cv, x, y, s, col='#9a9a9a'):
    """A knapped flint flake or blade (an angular grey shape with ripple lines)."""
    rng = cv.rng
    a = rng.random() * math.pi
    pts = []
    for k in range(5):
        t = a + k * 2 * math.pi / 5 + (rng.random() - 0.5) * 0.6
        r = s * (0.6 + 0.5 * rng.random()) * (1.6 if k in (0, 3) else 1.0)
        pts.append((x + math.cos(t) * r, y + math.sin(t) * r * 0.6))
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.25), y - s, y + s), bv=s * 0.3, gl=0.6, sh=0.3, ol=0.5)


def hand_mask(cx, cy, s, ang=0.0):
    """A left hand, fingers up, as a mask (for cave-wall stencils); s = hand length."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    T = lambda u, v: (cx + (u * ca - v * sa) * s, cy + (u * sa + v * ca) * s)
    parts = [ell(*T(0, 0.12), s * 0.20, s * 0.22)]
    for (u, L, w) in ((-0.16, 0.30, 0.050), (-0.06, 0.40, 0.055), (0.05, 0.42, 0.055), (0.15, 0.36, 0.05)):
        parts.append(line([T(u, -0.02), T(u * 1.25, -L)], s * w * 2))
    parts.append(line([T(0.16, 0.18), T(0.36, -0.02)], s * 0.11))
    return union(*parts)


def stencil(cv, cx, cy, s, col, wall, ang=0.0):
    cv.over(col, blur(ell(cx, cy - s * 0.05, s * 0.42, s * 0.50), s * 0.12) * 0.85)
    cv.over(wall, hand_mask(cx, cy, s, ang) * 0.92)


def sketch(cv, pts_list, w, col='#1a1410', a=0.9, clip=None):
    """Charcoal or ochre outline strokes (smooth polylines)."""
    m = Z()
    for pts in pts_list:
        m = union(m, curve(pts, w))
    if clip is not None:
        m = m * clip
    cv.over(col, m * a)
    return m


def wall_horse(cv, x, y, s, d=1, col='#1a1410', fill=None):
    """A horse painted on a cave wall: outline in charcoal, optional ochre wash. (x, y) = middle of the back."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    body = [P(-0.50, 0.12), P(-0.30, 0.00), P(0.10, 0.02), P(0.30, -0.06), P(0.46, -0.24), P(0.62, -0.20), P(0.66, -0.06), P(0.50, -0.04), P(0.40, 0.12),
            P(0.30, 0.30), P(-0.20, 0.32), P(-0.46, 0.28), P(-0.50, 0.12)]
    if fill:
        cv.over(fill, blur(blob(body), s * 0.03) * 0.6)
    sketch(cv, [body, [P(0.30, 0.30), P(0.32, 0.56)], [P(0.18, 0.30), P(0.14, 0.56)], [P(-0.40, 0.28), P(-0.44, 0.56)], [P(-0.28, 0.30), P(-0.26, 0.56)],
                [P(-0.50, 0.12), P(-0.62, 0.36)], [P(0.40, -0.12), P(0.30, -0.24), P(0.46, -0.30)]], s * 0.035, col)


def wall_lion(cv, x, y, s, d=1, col='#1a1410', w=0.06):
    """The head and neck of a cave lion in charcoal line and smudge, in profile, stretched forward as on the Chauvet
    lion panel (the cave lion had no mane). (x, y) = the eye."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    head = [P(-0.95, 0.02), P(-0.50, -0.18), P(-0.18, -0.26), P(0.12, -0.24), P(0.26, -0.18), P(0.52, -0.08), P(0.56, 0.04), P(0.50, 0.12),
            P(0.24, 0.13), P(0.28, 0.20), P(0.06, 0.28), P(-0.36, 0.36), P(-0.95, 0.46)]
    cv.over(col, blur(poly([P(0.26, -0.16), P(0.54, -0.04), P(0.50, 0.12), P(0.24, 0.12)]), s * 0.04) * 0.40)      # shaded muzzle
    cv.over(col, blur(poly([P(-0.95, 0.26), P(-0.30, 0.24), P(0.02, 0.26), P(-0.36, 0.36), P(-0.95, 0.46)]), s * 0.05) * 0.40)   # shaded throat
    cv.over(col, ells([(*P(0.30 + 0.06 * (k % 3), 0.02 + 0.04 * (k // 3)), s * 0.013, s * 0.013) for k in range(6)]) * 0.9)
    sketch(cv, [head, [P(-0.40, -0.21), P(-0.38, -0.31), P(-0.28, -0.30), P(-0.26, -0.24)]], s * w, col)
    cv.over(col, poly([P(-0.02, -0.15), P(0.10, -0.19), P(0.18, -0.15), P(0.06, -0.11)]) * 0.95)
    cv.over(col, poly([P(0.48, -0.08), P(0.56, -0.04), P(0.50, 0.02)]) * 0.95)


def wall_rhino(cv, x, y, s, d=1, col='#1a1410'):
    """A woolly rhinoceros in charcoal line: high shoulder hump, head held low, a long front horn sweeping forward.
    (x, y) = top of the hump."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    body = [P(-0.72, 0.16), P(-0.44, 0.02), P(-0.10, -0.02), P(0.06, 0.0), P(0.22, 0.12), P(0.40, 0.22), P(0.58, 0.36), P(0.66, 0.46), P(0.58, 0.52),
            P(0.40, 0.48), P(0.18, 0.54), P(-0.30, 0.58), P(-0.66, 0.52), P(-0.72, 0.16)]
    cv.over(col, blur(blob([P(-0.6, 0.12), P(-0.1, 0.02), P(0.3, 0.2), P(0.5, 0.4), P(0.2, 0.42), P(-0.5, 0.36)]), s * 0.07) * 0.40)
    sketch(cv, [body, [P(0.14, 0.54), P(0.12, 0.78)], [P(0.0, 0.56), P(-0.02, 0.78)], [P(-0.44, 0.56), P(-0.46, 0.78)], [P(-0.58, 0.54), P(-0.62, 0.76)],
                [P(0.26, 0.14), P(0.22, 0.02), P(0.32, 0.08)]], s * 0.05, col)
    horn = union(taper(bez3(P(0.60, 0.40), P(0.74, 0.30), P(0.86, 0.14), P(0.92, -0.06), n=14), s * 0.09, s * 0.015),
                 taper([P(0.48, 0.28), P(0.56, 0.16), P(0.58, 0.08)], s * 0.06, s * 0.012))
    cv.over(col, horn * 0.95)
    cv.over(col, ell(*P(0.42, 0.30), s * 0.025, s * 0.02))


def paw(cv, x, y, s, col='#3a2a1e'):
    D(cv, ell(x, y, s * 0.5, s * 0.36), col, depth=-1)
    for k in range(5):
        D(cv, ell(x + s * (-0.48 + 0.24 * k), y - s * 0.5 - s * 0.08 * (1 - abs(k - 2) / 2), s * 0.11, s * 0.09), col, depth=-1)


def wave_lines(cv, m, y0, y1, col='#ffffff', a=0.5, n=8, w=0.003):
    rng = cv.rng
    segs = []
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        x = XL + (XR - XL) * rng.random()
        segs.append(((x, y), (x + 0.10 + 0.25 * rng.random(), y + 0.004)))
    cv.add(col, lines(segs, w) * m * a)


def bundle(cv, P, s, col='#a8865a'):
    """A bundle carried on the shoulder / back."""
    nx, ny = P['n']
    S(cv, ell(nx - s * 0.06, ny + s * 0.02, s * 0.13, s * 0.09), col, bv=s * 0.03, gl=0.2, sh=0.2)
    cv.over(darken(col, 0.4), line([(nx - s * 0.06, ny - s * 0.06), (nx - s * 0.06, ny + s * 0.10)], 0.0025) * 0.7)


def acacia(cv, x, base, h, col='#4a7a2a'):
    """An umbrella thorn tree (kit_scenery.acacia)."""
    KS.acacia(cv, x, base, h, col, '#4a3424', half=0.54, top=0.88, thick=0.12)


def spruce_(cv, x, base, h, col='#2a4a32', w=0.22):
    """A thin northern spruce (taiga)."""
    rng = cv.rng
    m = line([(x, base), (x, base - h)], h * 0.025)
    for i in range(7):
        t = 0.18 + i * 0.11
        y = base - h * t
        ww = h * w * (1 - t) * (0.8 + 0.4 * rng.random())
        m = union(m, poly([(x - ww, y + h * 0.04), (x, y - h * 0.12), (x + ww, y + h * 0.04)]))
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.25), base - h, base), bv=0.004, gl=0.15, sh=0.3, ol=0.45)
    return m


def snowfall(cv, n=160, col='#ffffff', a=0.8, y1=1.0):
    rng = cv.rng
    es = [(XL + (XR - XL) * rng.random(), y1 * rng.random(), 0.003 + 0.004 * rng.random(), 0.003 + 0.004 * rng.random()) for _ in range(n)]
    cv.over(col, ells(es) * a)


def cloud_tower(cv, x, base, w, h, col='#ffffff', shade='#a8b4c8'):
    rng = cv.rng
    es = []
    for i in range(14):
        t = i / 13.0
        es.append((x + (rng.random() - 0.5) * w * (1 - t * 0.6), base - h * t, w * (0.32 - 0.12 * t), w * (0.22 - 0.08 * t)))
    m = blur(ells(es), 0.01)
    cv.over(vgrad(col, shade, base - h, base), m)
    cv.over('#ffffff', blur(ells([(e[0] - e[2] * 0.3, e[1] - e[3] * 0.3, e[2] * 0.6, e[3] * 0.5) for e in es]), 0.01) * m * 0.5)


# ===================================================================================== the 24 stories
@event('desert', 'prehistoric', tod='day', horizon=0.42, ground='#b8603a', clouds=0.55)
def hz_fd_lakes_of_willandra(cv):
    S(cv, band(0.43, 0.48), vgrad('#c46a40', '#a04a2c', 0.43, 0.48), bv=0.004, gl=0.1, sh=0.1, ol=0.2)
    lun = blob([(0.28, 0.47), (0.44, 0.41), (0.66, 0.385), (0.90, 0.39), (1.10, 0.42), (1.10, 0.475), (0.28, 0.475)])     # the pale lunette
    S(cv, lun, vgrad('#f6ecd6', '#d8c49e', 0.38, 0.475), bv=0.012, gl=0.3, sh=0.25, ol=0.3)
    cv.over('#c8a878', lines([((0.40 + 0.08 * k, 0.43), (0.44 + 0.08 * k, 0.47)) for k in range(9)], 0.003) * lun * 0.6)
    lake = blob([(XL, 0.475), (XR, 0.475), (XR, 0.70), (0.80, 0.72), (0.50, 0.70), (0.20, 0.73), (XL, 0.72)])
    water(cv, lake, '#4a8ac8', '#2a5a9a', 0.475, 0.73, n=18, a=0.45)
    cv.over('#d8e8f4', blur(lake - shift(lake, 0, 0.012), 0.004).clip(0, 1) * 0.7)
    for x in (0.10, 0.27):                                                       # bark shelters and cooking smoke
        S(cv, ell(x, 0.80, 0.075, 0.07) * band(-9, 0.80), vgrad('#8a7a6a', '#4a3a2e', 0.73, 0.80), bv=0.01, gl=0.2, sh=0.4)
        cv.over('#3a2e24', lines([((x - 0.06 + 0.024 * k, 0.80), (x - 0.03 + 0.012 * k, 0.735)) for k in range(6)], 0.003) * 0.6)
        D(cv, ell(x + 0.02, 0.80, 0.022, 0.04) * band(-9, 0.80), '#1e140c', depth=-1)
    campfire(cv, 0.19, 0.86, 0.025)
    campfire(cv, 0.37, 0.80, 0.018)
    for (x, b, d_, s) in ((0.50, 0.69, 1, 0.20), (0.84, 0.64, -1, 0.15)):        # fishers bending over their basket traps in the shallows
        P = figure(cv, x, b, s, d=d_, pose='work', coat=SKINS[3], legs=SKINS[3], skin=SKINS[4], hat='hair')
        tx, ty = x + d_ * s * 0.42, b - s * 0.10
        trap = poly([(tx - d_ * s * 0.10, ty - s * 0.12), (tx + d_ * s * 0.26, ty - s * 0.03), (tx + d_ * s * 0.26, ty + s * 0.01), (tx - d_ * s * 0.10, ty + s * 0.10)])
        S(cv, trap, '#d0a860', bv=0.004, gl=0.25, sh=0.2)
        cv.over('#6a4a24', lines([((tx + d_ * s * (-0.06 + 0.06 * k), ty - s * (0.11 - 0.022 * k)), (tx + d_ * s * (-0.06 + 0.06 * k), ty + s * (0.09 - 0.022 * k))) for k in range(6)], 0.002) * trap)
        S(cv, ell(tx - d_ * s * 0.10, ty - s * 0.01, s * 0.03, s * 0.11), '#a87a3a', bv=0.003, sh=0.1)
        wade(cv, x, b, s, b - s * 0.24, '#3a72b0')
    tufts(cv, cv.rng, XL, XR, 0.76, 0.98, 30, 0.03, '#8a5a2a')


@event('desert', 'prehistoric', tod='dawn', horizon=0.38, ground='#e6e2d8', clouds=0.35)
def hz_fd_footprints_by_lake_otero(cv):
    cv.over('#e8c8c4', band(0.38, 0.44) * 0.5)
    water(cv, band(0.405, 0.44), '#e8c4c8', '#b8a8b4', 0.405, 0.44, n=6, a=0.5)
    mud = band(0.44, 1.02)
    cv.over(vgrad('#d8d4cc', '#aaa69c', 0.44, 1.0), mud)
    tex(cv, mud, 0.15, 50)
    cv.add('#f0c8c0', lines([((XL + 1.3 * cv.rng.random(), y), (XL + 1.3 * cv.rng.random() + 0.2, y)) for y in np.linspace(0.47, 0.95, 14)], 0.004) * 0.2)

    def sc(y):
        return 0.30 + 0.70 * (y - 0.44) / 0.56

    for i in range(6):                                                            # the giant ground sloth's track
        t = i / 5.0
        y = 0.92 - 0.44 * t ** 0.85
        x = 0.18 + 0.40 * t + (0.05 if i % 2 else -0.05) * sc(y)
        r = 0.085 * sc(y)
        cv.over('#f0ece4', blur(ell(x, y, r * 0.95, r * 0.62), r * 0.15) * 0.8)        # the pushed-up rim
        m = ell(x, y, r * 0.78, r * 0.48)
        cv.over(vgrad('#5a564e', '#8a867c', y - r * 0.5, y + r * 0.5), m)
        cv.over('#3a3630', (m - shift(m, 0.0, r * 0.12)).clip(0, 1) * 0.7)
        for k in (-1, 0, 1):                                                      # claw marks at the front
            cv.over('#3a3630', ell(x + k * r * 0.34, y - r * 0.62 - (0.06 * r if k == 0 else 0), r * 0.09, r * 0.16))
    for i in range(9):                                                            # the human prints crossing it
        t = i / 8.0
        y = 0.94 - 0.44 * t ** 0.9
        x = 0.90 - 0.62 * t + (0.018 if i % 2 else -0.018) * sc(y)
        f = 0.032 * sc(y)
        m = union(ell(x, y, f * 0.40, f * 0.70), ell(x - f * 0.05, y - f * 0.45, f * 0.36, f * 0.30),
                  *[ell(x - f * 0.28 + f * 0.13 * k, y - f * (0.90 - 0.04 * abs(k - 1)), f * 0.07, f * 0.06) for k in range(5)])
        D(cv, m, '#6a665e', depth=-1, gl=0.1)
    P = figure(cv, 0.74, 0.435, 0.075, d=1, pose='walk', coat='#4a3a2e', legs='#3a2e24', skin=SKINS[3], hat='hair')
    spear_(cv, P, 0.075, d=1, up=1.6)
    cv.add('#ffd0b0', blur(band(0.38, 0.50), 0.04) * 0.12)


@event('tundra', 'prehistoric', tod='arctic', horizon=0.46, ground='#c8b070', clouds=0.15, sun=(0.84, 0.36, 0.035, '#fff0c0'))
def hz_fd_those_who_waited(cv):
    cv.over(vgrad('#9aa4b0', '#d8dde2', 0.0, 0.46), band(-1, 0.30) * 0.7)
    ice_wall(cv, XL, XR, 0.28, 0.47, jag=0.035, n=18)
    cv.over('#e8f0f4', blur(band(0.44, 0.49), 0.01) * 0.5)
    for (x, u) in ((0.66, 0.040), (0.72, 0.036), (0.79, 0.042), (0.86, 0.034)):  # a herd of horses far off
        horse(cv, x, 0.535, u, d=-1, col='#6a4a2e', mane='#2a1c12', bridle=None, shaggy=True)
    cv.over(vgrad('#d8c080', '#a08a48', 0.50, 1.0), band(0.55, 1.02) * 0.5)
    tufts(cv, cv.rng, XL, XR, 0.52, 1.0, 90, 0.04, '#d8bc6a')
    tufts(cv, cv.rng, XL, XR, 0.80, 1.0, 30, 0.06, '#e8d08a')
    for (x, b, w, h) in ((0.08, 0.66, 0.12, 0.14), (0.22, 0.64, 0.10, 0.12), (0.34, 0.67, 0.13, 0.15)):
        hide_tent(cv, x, b, w, h, col=['#a8825a', '#8a6a48', '#b89468'][int(x * 10) % 3])
    campfire(cv, 0.27, 0.70, 0.02)
    for (x, i, pose, d_) in ((0.50, 0, 'stand', 1), (0.62, 1, 'point', 1), (0.74, 2, 'stand', 1), (0.86, 3, 'hold', -1)):
        P = fur(cv, x, 0.95, 0.28 if i != 2 else 0.22, d=d_, pose=pose, i=i)
        if pose == 'hold':
            spear_(cv, P, 0.28, d=d_, up=2.0)


@event('interior', 'prehistoric')
def hz_fd_cave_above_the_far_shore(cv):
    cv.fill(vgrad('#3a2c20', '#140e0a', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.45, 22)
    mouth = blob([(0.56, 0.14), (0.72, 0.06), (0.92, 0.07), (1.02, 0.28), (1.00, 0.58), (0.82, 0.66), (0.62, 0.60), (0.54, 0.36)])
    cv.add('#b8c8d8', blur(mouth, 0.10) * 0.35)                                  # daylight on the rock round the mouth
    cv.over(vgrad('#9cc4e4', '#f4e4c8', 0.0, 0.30), mouth * band(-1, 0.305))
    cv.over(vgrad('#3a7ac0', '#5a9ad0', 0.30, 0.34), mouth * band(0.30, 0.34))   # the distant sea
    cv.add('#ffffff', mouth * lines([((0.62, 0.315), (0.74, 0.315)), ((0.82, 0.325), (0.96, 0.325))], 0.003) * 0.5)
    cv.over(vgrad('#d8c08e', '#a88a58', 0.34, 0.66), mouth * band(0.34, 0.70))   # the wide dry plain far below
    rng = cv.rng
    cv.over('#8a7a48', mouth * ells([(0.55 + 0.45 * rng.random(), 0.36 + 0.26 * rng.random() ** 1.5, 0.02 + 0.03 * rng.random(), 0.006) for _ in range(30)]) * 0.6)
    cv.over('#6a8a9a', mouth * curve([(0.60, 0.60), (0.70, 0.50), (0.66, 0.42), (0.78, 0.36)], 0.005) * 0.8)
    lip = blob([(0.50, 0.70), (0.62, 0.58), (0.80, 0.62), (1.02, 0.54), (1.10, 0.75), (0.60, 0.80)])          # the near rock ledge of the mouth
    S(cv, lip, vgrad('#5a4a3a', '#2a2018', 0.54, 0.80), bv=0.01, gl=0.25, sh=0.3)
    cv.over('#2a2018', (blur(mouth, 0.012) - mouth).clip(0, 1) * 0.9)
    wall = blob([(0.0, 0.08), (0.46, 0.06), (0.54, 0.28), (0.52, 0.62), (0.42, 0.84), (0.08, 0.86), (-0.02, 0.50)])
    cv.over(rgrad(0.28, 0.66, 0.58, '#d8b088', '#3a2a1e', 1.2), wall)
    tex(cv, wall, 0.3, 35)
    wc = '#c49a70'
    stencil(cv, 0.12, 0.25, 0.11, '#9a3020', wc, -12)                             # hand stencils, red and black
    stencil(cv, 0.25, 0.19, 0.10, '#1e1410', wc, 6)
    stencil(cv, 0.41, 0.24, 0.09, '#9a3020', '#b88e64', 15)
    wall_horse(cv, 0.24, 0.46, 0.20, d=1, fill='#a04a2a')
    seal = blob([(0.05, 0.665), (0.14, 0.62), (0.26, 0.625), (0.35, 0.67), (0.25, 0.71), (0.12, 0.70)])           # a seal, flippers out
    cv.over('#1a1410', seal * 0.8)
    sketch(cv, [[(0.30, 0.69), (0.37, 0.74)], [(0.33, 0.68), (0.40, 0.70)], [(0.15, 0.70), (0.10, 0.75)], [(0.05, 0.665), (0.00, 0.64)], [(0.05, 0.665), (0.00, 0.69)]], 0.008)
    cv.over(wc, ell(0.31, 0.652, 0.006, 0.005))
    auk = union(ell(0.44, 0.56, 0.035, 0.07), ell(0.455, 0.475, 0.022, 0.02), poly([(0.47, 0.465), (0.505, 0.48), (0.47, 0.49)]))   # a great auk
    cv.over('#1a1410', auk * 0.9)
    cv.over(wc, ell(0.452, 0.58, 0.02, 0.045) * 0.9)
    cv.over('#e8dcc8', ell(0.462, 0.468, 0.008, 0.006))
    S(cv, union(ell(0.20, 0.93, 0.06, 0.025), rect(0.14, 0.90, 0.26, 0.93)), '#7a6a5a', bv=0.006, gl=0.2, sh=0.3)   # a stone lamp
    K.flame(cv, 0.20, 0.905, 0.05)
    lightpool(cv, 0.20, 0.85, 0.35, '#ffa050', 0.35)


@event('tundra', 'prehistoric', tod='storm', horizon=0.42, ground='#3a342e', clouds=0.8)
def hz_fd_the_ice_dam_breaks(cv):
    for (pts, c) in (([(XL, 0.20), (0.30, 0.24), (0.36, 0.50), (0.24, 0.84), (XL, 0.90)], '#2a2a2e'), ([(XR, 0.20), (0.70, 0.24), (0.64, 0.50), (0.76, 0.84), (XR, 0.90)], '#24242a')):
        S(cv, poly(pts), vgrad(lighten(c, 0.12), darken(c, 0.2), 0.2, 0.9), bv=0.015, gl=0.2, sh=0.35)   # dark basalt walls of the canyon
        cv.over(lighten(c, 0.15), lines([((XL + 0.06 * k, 0.20), (XL + 0.06 * k + 0.02, 0.90)) for k in range(30)], 0.003) * poly(pts) * 0.4)   # columns
    ice_wall(cv, 0.22, 0.40, 0.14, 0.30, jag=0.04, n=4)                            # what is left of the ice dam, broken in the middle
    ice_wall(cv, 0.60, 0.78, 0.15, 0.30, jag=0.04, n=4)
    burst = blob([(0.40, 0.24), (0.50, 0.23), (0.60, 0.24), (0.63, 0.36), (0.67, 0.50), (0.72, 0.62), (0.80, 0.74), (0.84, 0.86), (0.50, 0.88), (0.16, 0.86), (0.20, 0.74), (0.28, 0.62), (0.33, 0.50), (0.37, 0.36)])
    rapids(cv, burst, '#8aa8b0', '#5a4a34', 0.24, 0.88, foam_a=0.95, scale=12, thr=0.42)   # a torrent bursting toward us
    rng = cv.rng
    cv.over('#ffffff', blur(ells([(0.40 + 0.20 * rng.random(), 0.24 + 0.04 * rng.random(), 0.06, 0.03) for _ in range(8)]), 0.015) * 0.9)   # white water at the breach
    cv.over('#e8eef0', blur(ells([(0.20 + 0.60 * rng.random(), 0.80 + 0.06 * rng.random(), 0.08, 0.04) for _ in range(12)]), 0.02) * 0.8)   # spray where it lands
    for (x, y, r, a) in ((0.46, 0.40, 0.025, 20), (0.58, 0.52, 0.03, -15), (0.42, 0.64, 0.035, 35), (0.62, 0.70, 0.03, 0)):   # tumbling ice blocks
        S(cv, rot(rect(x - r, y - r * 0.7, x + r, y + r * 0.7), a, x, y), '#e8f4fa', bv=0.005, gl=0.6, sh=0.3, ol=0.4)
    ridge_ = blob([(XL, 0.90), (0.30, 0.88), (0.70, 0.90), (XR, 0.88), (XR, 1.02), (XL, 1.02)])
    S(cv, ridge_, vgrad('#3a342e', '#1a1612', 0.88, 1.0), bv=0.01, gl=0.15, sh=0.3)
    for (x, s, i) in ((0.30, 0.10, 0), (0.36, 0.09, 1), (0.70, 0.10, 2)):
        fur(cv, x, 0.90, s, d=1, pose='stand', i=i, hat='hood')


@event('coast', 'prehistoric', tod='dusk', horizon=0.44, ground='#6a9a3a', water='#2ab0b0', clouds=0.3)
def hz_fd_the_sea_comes_up_the_plain(cv):
    land = poly([(0.30, 0.44), (XR, 0.44), (XR, 1.02), (0.0, 1.02), (0.18, 0.70), (0.26, 0.56)])
    cv.over(vgrad('#8aae48', '#5a8a30', 0.44, 1.0), land)
    tex(cv, land, 0.2, 40)
    sea = poly([(XL, 0.44), (0.32, 0.44), (0.28, 0.56), (0.22, 0.70), (0.08, 1.02), (XL, 1.02)])
    shal = blob([(0.20, 0.50), (0.34, 0.48), (0.42, 0.60), (0.40, 0.76), (0.30, 0.96), (0.10, 1.02), (0.12, 0.80)])
    water(cv, shal * land, '#5ad0c8', '#3aa8a8', 0.48, 1.0, n=10, a=0.4)
    cv.over('#ffffff', (blur(shal, 0.012) - blur(shal, 0.003)).clip(0, 1) * land * 0.8)
    cv.over('#2ab0b0', sea * 0.0)
    for (x, b, h, lean) in ((0.30, 0.60, 0.24, 0.03), (0.37, 0.66, 0.30, -0.03), (0.60, 0.52, 0.20, 0.02), (0.70, 0.50, 0.18, -0.02), (0.90, 0.55, 0.22, 0.03)):
        palm_tree(cv, x, b, h, lean=lean, col='#3a7a2a')
    for i, t in enumerate(np.linspace(0, 1, 6)):                                # a row of standing stones, the near ones in the water
        x, b = 0.40 - 0.30 * t, 0.56 + 0.40 * t ** 1.1
        h = 0.06 + 0.16 * t
        standing_stone(cv, x, b, h, col='#9a9080')
        if x < 0.36:
            cv.over('#4ac0c0', blur(rect(x - h * 0.3, b - h * 0.22, x + h * 0.3, b + 0.02), 0.004) * 0.75)
    for (x, b, s, i, k) in ((0.58, 0.80, 0.18, 0, 'basket'), (0.70, 0.84, 0.20, 1, 'net'), (0.82, 0.78, 0.17, 2, 'basket'), (0.93, 0.82, 0.15, 3, 'net')):
        P = figure(cv, x, b, s, d=1, pose='carry' if k == 'basket' else 'shoulder', coat=['#c8a070', '#a87850', '#d8b888', '#8a6a48'][i],
                   legs=SKINS[3], skin=SKINS[3], hat='hair')
        if k == 'basket':
            nx, ny = P['h']
            basket(cv, nx, ny - s * 0.06, s * 0.30, s * 0.16, heap='#c8a050')
        else:
            nx, ny = P['n']
            m = ell(nx - s * 0.12, ny + s * 0.05, s * 0.18, s * 0.14)
            cv.over('#6a5030', (lines([((nx - s * 0.3, ny - s * 0.1 + k2 * s * 0.04), (nx + s * 0.06, ny - s * 0.06 + k2 * s * 0.04)) for k2 in range(8)], 0.0025) +
                                lines([((nx - s * 0.30 + k2 * s * 0.045, ny - s * 0.1), (nx - s * 0.28 + k2 * s * 0.045, ny + s * 0.2)) for k2 in range(9)], 0.0025)).clip(0, 1) * m)
    cv.add('#ffb060', blur(band(0.30, 0.70), 0.08) * 0.10)


@event('country', 'prehistoric', tod='day', horizon=0.34, ground='#7aa04a', clouds=0.35)
def hz_fd_village_by_lake_hula(cv):
    lake = blob([(XL, 0.36), (0.50, 0.36), (0.56, 0.42), (0.40, 0.50), (0.10, 0.52), (XL, 0.52)])
    water(cv, lake, '#6aa8d0', '#3a7aa8', 0.36, 0.52, n=10, a=0.4)
    reeds(cv, 0.0, 0.50, 0.49, 0.05, 50, col='#6a8a3a')
    slope = poly([(XL, 0.62), (0.30, 0.52), (0.60, 0.44), (XR, 0.40), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#8ab050', '#5a8a34', 0.40, 1.0), slope)
    tex(cv, slope, 0.2, 40)
    stone_hut(cv, 0.62, 0.56, 0.14, 0.10)
    stone_hut(cv, 0.86, 0.52, 0.12, 0.09)
    stone_hut(cv, 0.40, 0.64, 0.16, 0.11)
    stone_hut(cv, 0.42, 0.95, 0.42, 0.30)
    P = figure(cv, 0.72, 0.94, 0.32, d=-1, pose='kneel', coat='#a87a50', robe='#8a6040', skin=SKINS[3], hat='long', hatc='#2a1c12')   # grinding grain
    S(cv, union(ell(0.62, 0.92, 0.06, 0.025), rect(0.565, 0.87, 0.675, 0.92)), '#8a8478', bv=0.008, gl=0.3, sh=0.35)
    D(cv, ell(0.62, 0.872, 0.045, 0.012), '#d8c890')
    hx, hy = P['a1'][1]
    S(cv, line([(hx, hy - 0.02), (0.62, 0.87)], 0.014), '#9a9284', bv=0.004, gl=0.3, sh=0.2)
    dog(cv, 0.86, 0.95, 0.07, d=-1, col='#b88a54', light='#ecdcc0', sit=True)
    for x in (0.78, 0.96):                                                      # nets drying on poles
        thin(cv, line([(x, 0.80), (x, 0.60)], 0.008), '#5a4028')
    net = poly([(0.78, 0.62), (0.96, 0.62), (0.94, 0.74), (0.80, 0.74)])
    cv.over('#4a3a24', (lines([((0.78, y), (0.96, y)) for y in np.arange(0.62, 0.75, 0.016)], 0.0025) +
                        lines([((x, 0.62), (x, 0.75)) for x in np.arange(0.78, 0.97, 0.016)], 0.0025)).clip(0, 1) * net * 0.8)
    thin(cv, line([(0.77, 0.62), (0.97, 0.62)], 0.005), '#5a4028')


@event('coast', 'prehistoric', tod='arctic', horizon=0.30, water='#3a8a80', clouds=0.3)
def hz_fd_two_roads_south(cv):
    K.mountains(cv, 0.32, '#c8d8e8', n=5, height=0.16)
    vx, vy = 0.75, 0.34                                                          # the ice-free corridor between two walls of ice
    floor = poly([(0.50, 0.66), (vx - 0.02, vy), (vx + 0.02, vy), (XR, 0.66)])
    cv.over(vgrad('#8a7a5a', '#a89a70', vy, 0.66), floor)
    cv.over('#5a8ab0', curve([(vx, vy + 0.01), (vx - 0.01, 0.44), (vx + 0.03, 0.54), (0.80, 0.66)], 0.006) * floor * 0.8)
    for (pts, top, bot) in (([(0.50, 0.66), (0.50, 0.02), (vx - 0.02, vy - 0.10), (vx - 0.02, vy)], '#f2f8fc', '#7aa4c4'),
                            ([(XR, 0.66), (XR, 0.0), (vx + 0.02, vy - 0.10), (vx + 0.02, vy)], '#dceaf4', '#5a84aa')):
        m = poly(pts)
        S(cv, m, vgrad(top, bot, 0.0, 0.66), bv=0.01, gl=0.35, sh=0.3, ol=0.4)
        x0, x1 = pts[0][0], pts[2][0]
        cv.over(darken(bot, 0.2), lines([((x0 + (x1 - x0) * t, 0.02 + (vy - 0.12) * t), (x0 + (x1 - x0) * t, 0.66 - (0.66 - vy) * t)) for t in np.linspace(0.05, 0.95, 9)], 0.003) * m * 0.45)
    shore = poly([(XL, 0.56), (0.12, 0.50), (0.30, 0.46), (0.46, 0.50), (0.52, 0.62), (XL, 0.70)])
    S(cv, shore, vgrad('#6a6a5a', '#3a3a32', 0.46, 0.70), bv=0.01, gl=0.15, sh=0.3)
    rocks(cv, [(0.10, 0.56, 0.03), (0.22, 0.52, 0.025), (0.36, 0.53, 0.03), (0.04, 0.62, 0.035)], '#6a6a62')
    cv.over('#5a3a1a', lines([((x, 0.40 + 0.02 * math.sin(x * 30)), (x + 0.03, 0.44)) for x in np.arange(0.02, 0.44, 0.03)], 0.005) * 0.6)   # kelp in the surf
    cv.over('#ffffff', curve([(0.0, 0.50), (0.14, 0.48), (0.30, 0.445), (0.44, 0.47)], 0.006) * 0.8)
    dugout(cv, 0.22, 0.38, 0.13, d=-1, col='#c8a878', people=2)
    hill = poly([(XL, 1.02), (XL, 0.72), (0.20, 0.66), (0.50, 0.64), (0.80, 0.66), (XR, 0.70), (XR, 1.02)])
    S(cv, hill, vgrad('#8a7a54', '#5a4a30', 0.64, 1.0), bv=0.01, gl=0.1, sh=0.25)
    tufts(cv, cv.rng, XL, XR, 0.68, 1.0, 40, 0.03, '#a89a6a')
    cv.over('#b8a678', (curve([(0.50, 0.96), (0.48, 0.80), (0.30, 0.70), (0.18, 0.66)], 0.020) + curve([(0.50, 0.80), (0.62, 0.70), (0.72, 0.64)], 0.016)).clip(0, 1) * 0.6)
    for (x, i, p, d_) in ((0.40, 0, 'point', -1), (0.50, 1, 'stand', 1), (0.58, 2, 'hold', 1), (0.66, 3, 'stand', -1)):
        P = fur(cv, x, 0.94, 0.26 if i != 3 else 0.18, d=d_, pose=p, i=i)
        if p == 'hold':
            spear_(cv, P, 0.26, d=d_, up=2.2)


@event('tundra', 'prehistoric', tod='storm', horizon=0.56, ground='#5a6a4a', clouds=0.5)
def hz_fd_flower_of_the_cold(cv):
    cv.over(vgrad('#8a929a', '#b8bcc0', 0.0, 0.56), band(-1, 0.56) * 0.6)
    for (x, h, lean) in ((0.06, 0.36, 0.02), (0.18, 0.28, -0.03), (0.34, 0.40, 0.04), (0.58, 0.30, -0.02), (0.74, 0.42, 0.03), (0.90, 0.32, -0.04)):
        birch(cv, x, 0.58, h, w=0.014, lean=lean)
    ground_ = band(0.60, 1.02)
    cv.over(vgrad('#3a4a34', '#1e2a1c', 0.60, 1.0), ground_)
    rocks(cv, scatter(cv, cv.rng, 0.0, 1.0, 0.60, 0.70, 10, 0.012, 0.025), '#8a8a84')
    rng = cv.rng
    for _ in range(110):                                                          # the dark leaf carpet
        x, y = XL + (XR - XL) * rng.random(), 0.66 + 0.36 * rng.random()
        s = 0.010 + 0.022 * (y - 0.6)
        a = rng.random() * math.pi
        S(cv, ell(x, y, s, s * 0.45), ['#2a4a2a', '#345a30', '#22381e'][int(rng.random() * 3)], bv=0.003, gl=0.25, sh=0.2, ol=0.35)
    for (x, y, s) in ((0.22, 0.76, 0.060), (0.50, 0.84, 0.085), (0.78, 0.74, 0.058), (0.36, 0.92, 0.070), (0.66, 0.66, 0.035), (0.10, 0.88, 0.050),
                      (0.88, 0.90, 0.065)):
        thin(cv, line([(x, y), (x + 0.01, y + s * 1.2)], s * 0.08), '#4a3a2a')
        petals = union(*[ell(x + math.cos(k * math.pi / 4) * s * 0.55, y + math.sin(k * math.pi / 4) * s * 0.42, s * 0.30, s * 0.22) for k in range(8)])
        S(cv, petals, '#f8f8f2', bv=s * 0.12, gl=0.4, sh=0.3, ol=0.45)
        cv.over('#d8dcd4', lines([((x, y), (x + math.cos(k * math.pi / 4) * s * 0.7, y + math.sin(k * math.pi / 4) * s * 0.5)) for k in range(8)], 0.0025) * petals * 0.6)
        S(cv, ell(x, y, s * 0.22, s * 0.17), '#e8c030', bv=s * 0.08, gl=0.5, sh=0.2)
    snowfall(cv, 220, a=0.85)


@event('steppe', 'prehistoric', tod='storm', horizon=0.40, ground='#c8b888', clouds=0.4)
def hz_fd_rye_in_the_cold(cv):
    cv.over(vgrad('#9aa0a8', '#c8ccd0', 0.0, 0.40), band(-1, 0.40) * 0.6)
    vall = poly([(0.46, 0.40), (XR, 0.40), (XR, 0.66), (0.72, 0.62), (0.56, 0.52)])
    cv.over(vgrad('#9aa880', '#7a8a60', 0.40, 0.66), vall)
    cv.over(vgrad('#7aa8c8', '#4a80a8', 0.42, 0.62), curve([(0.56, 0.42), (0.80, 0.46), (0.70, 0.52), (0.96, 0.56), (1.2, 0.60)], 0.026) * vall)
    edge = poly([(XL, 0.42), (0.40, 0.42), (0.56, 0.52), (0.72, 0.62), (XR, 0.66), (XR, 1.02), (XL, 1.02)])
    S(cv, edge, vgrad('#d8c898', '#a89a68', 0.42, 1.0), bv=0.01, gl=0.1, sh=0.25, ol=0.3)
    tex(cv, edge, 0.2, 40)
    rng = cv.rng
    for (cx, cy, n) in ((0.10, 0.70, 7), (0.30, 0.60, 5), (0.86, 0.86, 8), (0.62, 0.70, 5), (0.16, 0.94, 6)):   # tufts of wild rye
        sc = 0.6 + 0.6 * (cy - 0.5)
        for _ in range(n):
            x = cx + (rng.random() - 0.5) * 0.08
            h = (0.16 + 0.10 * rng.random()) * sc
            lean = (rng.random() - 0.5) * 0.05
            thin(cv, line([(x, cy), (x + lean, cy - h)], 0.004), '#c8a850', sh=0.1, ol=0.3, ow=0.002)
            S(cv, line([(x + lean, cy - h), (x + lean * 1.2, cy - h - 0.05 * sc)], 0.009 * sc + 0.003), '#e0c060', bv=0.003, gl=0.3, sh=0.1, ol=0.35)
            cv.over('#c09838', lines([((x + lean * 1.1 - 0.004, cy - h - 0.05 * sc * t), (x + lean * 1.1 + 0.012, cy - h - 0.05 * sc * t - 0.012)) for t in np.linspace(0.1, 0.9, 4)], 0.002))
    for (x, y) in ((0.40, 0.88), (0.50, 0.84), (0.56, 0.90)):
        D(cv, ell(x, y, 0.03, 0.008), '#7a6a48', depth=-1)
    P = figure(cv, 0.46, 0.93, 0.36, d=1, pose='work', coat='#8a6a48', robe='#6a503a', skin=SKINS[2], hat='long', hatc='#2a1c12')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.02, hy - 0.10), (hx + 0.05, 0.93)], 0.008), '#6a4a2a')
    basket(cv, 0.72, 0.96, 0.10, 0.08, heap='#c8a050')


@event('tundra', 'prehistoric', tod='storm', horizon=0.30, ground='#8a6a48', clouds=0.4)
def hz_fd_reindeer_autumn(cv):
    cv.over(vgrad('#8a929c', '#b4b8bc', 0.0, 0.30), band(-1, 0.30) * 0.6)
    Lm = poly([(XL, 0.18), (0.20, 0.24), (0.52, 0.48), (0.66, 0.62), (0.40, 0.72), (XL, 0.74)])
    Rm = poly([(XR, 0.20), (0.86, 0.26), (0.66, 0.46), (0.60, 0.58), (0.80, 0.70), (XR, 0.74)])
    for m, c in ((Lm, '#a86a3a'), (Rm, '#8a7a64')):
        S(cv, m, vgrad(lighten(c, 0.1), darken(c, 0.25), 0.18, 0.74), bv=0.02, gl=0.1, sh=0.3, ol=0.3)
        tex(cv, m, 0.35, 30)
    lake = blob([(0.40, 0.62), (0.62, 0.58), (0.80, 0.62), (0.74, 0.70), (0.46, 0.72)])
    water(cv, lake, '#3a4a56', '#1e2a34', 0.58, 0.72, n=6, a=0.25)
    for i in range(9):                                                            # the herd streaming down the slope
        t = i / 8.0
        x = 0.12 + 0.40 * t + 0.03 * math.sin(i * 2.1)
        b = 0.30 + 0.26 * t + 0.02 * math.cos(i * 1.7)
        deer(cv, x, b, 0.030 + 0.035 * t, d=1, col=['#6a5038', '#7a5c40', '#5a4430'][i % 3], belly='#d8ccb8')
    near = band(0.76, 1.02)
    cv.over(vgrad('#9a6a3a', '#6a4a2a', 0.74, 1.0), near)
    rng = cv.rng
    scrub = Z()
    for _ in range(26):
        x, y = XL + (XR - XL) * rng.random(), 0.78 + 0.06 * rng.random()
        scrub = union(scrub, ell(x, y, 0.04 + 0.03 * rng.random(), 0.03))
    for (x, i) in ((0.36, 0), (0.62, 1), (0.84, 2)):
        P = fur(cv, x, 0.97, 0.30, d=-1, pose='kneel', i=i, hat='hair')
        bow_(cv, P, 0.30, d=-1)
    S(cv, scrub, vgrad('#d8a040', '#8a5a24', 0.74, 0.86), bv=0.01, gl=0.2, sh=0.3, ol=0.4)
    cv.over('#5a3a1a', lines([((XL + 1.4 * rng.random(), 0.86), (XL + 1.4 * rng.random(), 0.76)) for _ in range(30)], 0.003) * scrub * 0.5)


@event('coast', 'prehistoric', tod='dusk', horizon=0.48, water='#4a5a66', clouds=0.3, sun=(0.86, 0.44, 0.03, '#ffb080'))
def hz_fd_what_brought_the_cold(cv):
    cv.over(vgrad('#2a3050', '#c87a5a', 0.0, 0.48), band(-1, 0.48) * 0.55)
    streak = line([(0.10, 0.08), (0.42, 0.24)], 0.008)                           # the streak of light
    cv.glow(streak, '#fff0c0', 0.03, 0.9)
    cv.over('#ffffff', line([(0.30, 0.18), (0.42, 0.24)], 0.006))
    for pts in ([(0.56, 0.48), (0.60, 0.42), (0.66, 0.43), (0.70, 0.48)], [(0.80, 0.53), (0.84, 0.49), (0.89, 0.50), (0.91, 0.53)],
                [(0.28, 0.51), (0.31, 0.485), (0.35, 0.49), (0.37, 0.51)]):
        S(cv, poly(pts), vgrad('#f4f8fc', '#9ab0c4', pts[1][1], pts[0][1]), bv=0.006, gl=0.4, sh=0.3)
    head = poly([(XL, 0.62), (0.30, 0.60), (0.56, 0.66), (0.86, 0.74), (XR, 0.80), (XR, 1.02), (XL, 1.02)])
    S(cv, head, vgrad('#4a4a3a', '#22221a', 0.60, 1.0), bv=0.012, gl=0.15, sh=0.3)
    tufts(cv, cv.rng, XL, 0.9, 0.64, 0.95, 30, 0.03, '#6a6a4a')
    campfire(cv, 0.50, 0.90, 0.03, glow=0.5)
    P = fur(cv, 0.30, 0.94, 0.36, d=1, pose='point', i=0)                       # one points out to sea
    P = fur(cv, 0.66, 0.95, 0.30, d=-1, pose='raise', i=1, hat='hair')         # one points up at the light
    P = fur(cv, 0.82, 0.96, 0.38, d=-1, pose='hold', i=2)                       # the elder with a staff
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy - 0.08), (hx - 0.01, 0.96)], 0.010), '#6a4a2a')
    lightpool(cv, 0.50, 0.86, 0.25, '#ff9a40', 0.3)


@event('snow', 'prehistoric')
def hz_fd_fifty_years_of_spring(cv):
    cv.fill(vgrad('#cfe6f6', '#2a4a6a', 0.0, 1.0))
    for (x0, x1, c) in ((XL, 0.16, '#7aa8cc'), (0.84, XR, '#6a98bc')):
        m = rect(x0, -0.02, x1, 1.02)
        cv.over(vgrad(lighten(c, 0.25), darken(c, 0.4), 0.0, 1.0), m)
        cv.over('#ffffff', lines([((x0, y), (x1, y + 0.005)) for y in np.arange(0.05, 1.0, 0.045)], 0.002) * m * 0.25)
    cv.add('#ffffff', blur(rect(0.16, -0.05, 0.84, 0.10), 0.05) * 0.5)
    back = rect(0.16, 0.0, 0.84, 0.60)
    cv.over(vgrad('#a8cce4', '#4a76a0', 0.0, 0.60), back)
    cv.over('#ffffff', lines([((0.16, y), (0.84, y + 0.004)) for y in np.arange(0.04, 0.6, 0.05)], 0.002) * back * 0.3)
    for k in range(5):
        cv.add('#e8f6ff', blur(poly([(0.30 + 0.1 * k, 0.0), (0.34 + 0.1 * k, 0.0), (0.26 + 0.12 * k, 0.70), (0.20 + 0.12 * k, 0.70)]), 0.03) * 0.10)
    S(cv, rect(0.04, 0.60, 0.96, 0.68), '#2a2a30', bv=0.01, gl=0.3, sh=0.4)    # the dark table
    S(cv, rect(0.10, 0.68, 0.15, 0.98), '#1e1e24', bv=0.006, sh=0.3)
    S(cv, rect(0.85, 0.68, 0.90, 0.98), '#1e1e24', bv=0.006, sh=0.3)
    cv.add('#cfe8ff', blur(rect(0.08, 0.56, 0.92, 0.64), 0.03) * 0.25)
    core = rrect(0.08, 0.44, 0.92, 0.60, 0.07)
    S(cv, core, vgrad('#f4fbff', '#8ab8d8', 0.44, 0.60), bv=0.035, gl=0.8, sh=0.35, ol=0.5)
    rng = cv.rng
    x = 0.10
    k = 0
    while x < 0.90:                                                              # annual layers: light summers, darker winters
        w = 0.008 + 0.020 * rng.random()
        cv.over('#6a9ac0' if k % 2 else '#e8f6ff', rect(x, 0.44, x + w * 0.45, 0.60) * core * (0.40 if k % 2 else 0.25))
        x += w
        k += 1
    cv.over('#4a4a50', rect(0.585, 0.44, 0.592, 0.60) * core * 0.6)               # one dark ash layer
    cv.add('#ffffff', line([(0.12, 0.465), (0.88, 0.465)], 0.008) * 0.7)
    S(cv, ell(0.92, 0.52, 0.016, 0.08), '#d8eef8', bv=0.006, gl=0.6, sh=0.2, ol=0.45)
    cv.over('#e8f4fc', blur(band(0.86, 1.02), 0.01) * 0.6)


@event('sea', 'prehistoric', tod='arctic', horizon=0.40, water='#4a7a72', clouds=0.3)
def hz_fd_last_walk_to_asia(cv):
    hills = blob([(0.60, 0.42), (0.74, 0.34), (0.90, 0.33), (1.10, 0.36), (1.10, 0.43)])
    S(cv, hills, vgrad('#8a8a6a', '#6a6a50', 0.33, 0.43), bv=0.01, gl=0.1, sh=0.2, ol=0.3)
    strip = poly([(XL, 1.02), (0.10, 0.80), (0.40, 0.60), (0.66, 0.46), (0.76, 0.42), (0.82, 0.42), (0.74, 0.48), (0.54, 0.62), (0.40, 0.80), (0.36, 1.02)])
    S(cv, strip, vgrad('#8a7a54', '#6a5a3a', 0.42, 1.0), bv=0.01, gl=0.1, sh=0.25, ol=0.35)
    tufts(cv, cv.rng, 0.0, 0.6, 0.62, 1.0, 40, 0.025, '#a89a6a', k=1.0)
    for (y, x0, x1) in ((0.86, 0.02, 0.36), (0.70, 0.24, 0.48), (0.55, 0.48, 0.62)):  # waves washing over the strip
        cv.over('#e8f2f0', curve([(x0, y + 0.03), ((x0 + x1) / 2, y), (x1, y + 0.02)], 0.010) * 0.9)
        cv.over('#6aa098', poly([(x0, y + 0.03), (x1, y + 0.02), (x1, y + 0.05), (x0, y + 0.06)]) * strip * 0.6)
    for (x, b, s, i) in ((0.30, 0.75, 0.18, 0), (0.38, 0.69, 0.16, 1), (0.45, 0.64, 0.14, 2)):
        P = fur(cv, x, b, s, d=1, pose='walk', i=i)
        bundle(cv, P, s)
    dog(cv, 0.24, 0.80, 0.07, d=1, col='#5a5048', light='#d8d0c4')
    dog(cv, 0.52, 0.605, 0.05, d=1, col='#8a7a64', light='#e8dcc8')
    fur(cv, 0.14, 0.97, 0.26, d=1, pose='raise', i=3)                            # one waving from the near end
    fur(cv, 0.80, 0.415, 0.04, d=-1, pose='raise', i=4, hat='hair')              # and one from the far end
    gull(cv, 0.20, 0.18, 0.05)
    gull(cv, 0.30, 0.24, 0.035)


@event('country', 'prehistoric', tod='dusk', horizon=0.50, ground='#b89a52', clouds=0.3)
def hz_fd_where_the_giants_went(cv):
    K.mountains(cv, 0.50, '#c8b8b8', n=5, height=0.20)
    cv.over('#ffc080', band(-1, 0.5) * 0.12)
    for (x, h) in ((XL + 0.05, 0.36), (0.02, 0.30), (0.10, 0.42), (0.17, 0.32), (0.86, 0.34), (0.93, 0.44), (1.00, 0.30)):
        spruce_(cv, x, 0.64 + 0.04 * ((x * 13) % 1), h)
    ridge(cv, [(0.62, 0.52), (0.74, 0.47), (0.88, 0.46), (XR, 0.50)], '#7a6a4a', '#6a5a3a', y_bottom=0.56)
    for x in (0.74, 0.77, 0.80):
        figure(cv, x, 0.472, 0.04, d=-1, pose='hold', coat='#3a2c22', legs='#241a14', skin=SKINS[3], hat='hood', hatc='#4a3a2c')
    tufts(cv, cv.rng, XL, XR, 0.62, 1.0, 80, 0.035, '#d8b060')
    mammoth(cv, 0.44, 0.84, 0.40, d=1, col='#8a4a28', old=True)
    for (x, h) in ((0.70, 0.46), (0.80, 0.52)):
        spruce_(cv, x, 0.86, h)
    cv.add('#ffb050', blur(band(0.40, 1.0), 0.1) * 0.08)


@event('desert', 'prehistoric', tod='day', horizon=0.40, ground='#e0b860', clouds=0.2)
def hz_fd_lake_in_the_tenere(cv):
    far = blob([(XL, 0.40), (0.30, 0.38), (0.60, 0.40), (XR, 0.39), (XR, 0.50), (XL, 0.50)])
    S(cv, far, vgrad('#e8c070', '#c89a48', 0.38, 0.50), bv=0.01, gl=0.15, sh=0.2, ol=0.25)
    tufts(cv, cv.rng, XL, XR, 0.41, 0.50, 60, 0.02, '#6aa040')
    for x in (0.70, 0.80, 0.88):                                                 # round huts on the far dune
        S(cv, ell(x, 0.46, 0.03, 0.03) * band(-9, 0.46), '#b8945a', bv=0.006, gl=0.2, sh=0.3)
    lake = band(0.50, 1.02)
    water(cv, lake, '#5aa878', '#2a6a5a', 0.50, 1.0, n=16, a=0.4)
    dugout(cv, 0.22, 0.58, 0.18, d=1, col='#d8b860', people=2, tool='spear')
    croc = union(poly([(0.66, 0.555), (0.74, 0.545), (0.84, 0.55), (0.90, 0.565), (0.84, 0.57), (0.74, 0.575), (0.66, 0.57)]), poly([(0.58, 0.565), (0.66, 0.558), (0.66, 0.572)]))
    S(cv, croc, vgrad('#7a8a4a', '#3a4a24', 0.545, 0.575), bv=0.004, gl=0.3, sh=0.3)
    S(cv, blob([(0.56, 0.58), (0.70, 0.56), (0.96, 0.56), (1.0, 0.60), (0.60, 0.60)]), '#d8b060', bv=0.004, sh=0.2)   # the bank it lies on
    reeds(cv, XL, 0.10, 0.98, 0.20, 26, col='#6a8a3a')
    reeds(cv, 0.92, XR, 0.96, 0.22, 22, col='#6a8a3a')
    hx, wl = 0.50, 0.84                                                           # a big hippopotamus head surfacing
    hp = '#7a6668'
    head = union(ell(hx, wl - 0.06, 0.15, 0.09), ell(hx - 0.10, wl - 0.16, 0.045, 0.04), ell(hx + 0.10, wl - 0.16, 0.045, 0.04))
    S(cv, head * band(-9, wl), vgrad('#9a8486', '#5a4a4c', wl - 0.2, wl), bv=0.02, gl=0.45, sh=0.4, ol=0.6)
    for s_ in (-1, 1):
        S(cv, ell(hx + s_ * 0.15, wl - 0.20, 0.022, 0.03), hp, bv=0.006, gl=0.3, sh=0.3, ol=0.55)   # ears
        D(cv, ell(hx + s_ * 0.10, wl - 0.165, 0.016, 0.014), '#1a1212', depth=-1)                   # eyes
        cv.add('#ffffff', ell(hx + s_ * 0.10 - 0.005, wl - 0.17, 0.005, 0.004) * 0.8)
    muzzle = ell(hx, wl - 0.02, 0.21, 0.07) * band(-9, wl)
    S(cv, muzzle, vgrad('#b8989a', '#7a6466', wl - 0.09, wl), bv=0.02, gl=0.45, sh=0.4, ol=0.6)
    for s_ in (-1, 1):
        S(cv, ell(hx + s_ * 0.07, wl - 0.07, 0.04, 0.025), '#a88a8c', bv=0.008, gl=0.4, sh=0.3)
        D(cv, ell(hx + s_ * 0.07, wl - 0.075, 0.016, 0.008), '#2a1a1a', depth=-1)                   # nostrils
    cv.over('#ffffff', ring(hx, wl + 0.005, 0.24, 0.025, 0.004) * 0.6)
    cv.over('#ffffff', ring(hx, wl + 0.02, 0.32, 0.04, 0.003) * 0.35)
    cv.over('#2a6a5a', band(wl + 0.003, 1.02) * blur(ell(hx, wl + 0.03, 0.25, 0.04), 0.01) * 0.5)


@event('coast', 'prehistoric', tod='storm', horizon=0.44, water='#3a4a54', clouds=0.6)
def hz_fd_wave_from_the_north(cv):
    cv.over(vgrad('#c8ccd0', '#8a9298', 0.0, 0.44), band(-1, 0.44) * 0.7)       # a pale sky so the wave stands dark against it
    face = poly([(XL, 0.45), (XL, 0.36), (0.10, 0.30), (0.24, 0.20), (0.40, 0.12), (0.52, 0.10), (0.60, 0.14), (0.62, 0.22), (0.72, 0.26), (0.90, 0.32), (XR, 0.36), (XR, 0.45)])
    S(cv, face, vgrad('#4a6a6e', '#121e24', 0.10, 0.45), bv=0.012, gl=0.3, sh=0.3, ol=0.4)   # the wave rising on the horizon
    cv.over('#6a8a8c', lines([((XL, y), (XR, y + 0.01)) for y in np.arange(0.30, 0.44, 0.03)], 0.003) * face * 0.35)
    lip = poly([(0.40, 0.12), (0.52, 0.08), (0.62, 0.10), (0.66, 0.16), (0.64, 0.24), (0.60, 0.20), (0.58, 0.15), (0.50, 0.13)])   # the breaking crest curling over
    S(cv, lip, vgrad('#ffffff', '#b8c8cc', 0.08, 0.24), bv=0.008, gl=0.4, sh=0.2, ol=0.3)
    crest = [(XL, 0.36), (0.10, 0.30), (0.24, 0.20), (0.40, 0.125), (0.52, 0.10)]
    cv.over('#ffffff', blur(curve(crest, 0.020), 0.006) * 0.9)
    cv.over('#f0f4f4', blur(curve([(0.64, 0.23), (0.72, 0.265), (0.90, 0.32), (XR, 0.36)], 0.012), 0.006) * 0.8)
    rng = cv.rng
    cv.over('#eef2f2', blur(ells([(x + 0.02 * rng.random(), y - 0.03 - 0.03 * rng.random(), 0.03 + 0.03 * rng.random(), 0.02) for (x, y) in crest + [(0.60, 0.10)]]), 0.02) * 0.55)
    cv.over('#f0f4f4', curve([(XL, 0.46), (0.40, 0.452), (XR, 0.46)], 0.008) * 0.7)
    mud = band(0.46, 1.02)
    cv.over(vgrad('#8a7a62', '#5a4a36', 0.46, 1.0), mud)
    tex(cv, mud, 0.25, 40)
    for (x, y, rx) in ((0.20, 0.54, 0.10), (0.56, 0.50, 0.12), (0.34, 0.66, 0.08), (0.10, 0.80, 0.09)):
        water(cv, blobm(x, y, rx, rx * 0.22, rng, 0.2, 8), '#8a9aa0', '#5a6a70', y - 0.02, y + 0.02, n=2, a=0.3)
    for (x, y, s, d_) in ((0.30, 0.60, 0.05, -1), (0.46, 0.64, 0.055, 1), (0.16, 0.72, 0.06, -1), (0.50, 0.80, 0.07, 1), (0.24, 0.90, 0.075, -1)):   # stranded fish
        fish(cv, x, y, s, col='#a8b4bc', belly='#e8eef0', d=d_)
    for (x, y, L, a) in ((0.62, 0.64, 0.22, 8), (0.38, 0.86, 0.26, -6)):        # boats left on the mud
        S(cv, rot(poly([(x - L / 2, y - 0.018), (x + L / 2, y - 0.024), (x + L * 0.44, y + 0.016), (x - L * 0.44, y + 0.016)]), a, x, y), '#5a3a22', bv=0.008, gl=0.3, sh=0.3)
    hill = poly([(0.64, 1.02), (0.68, 0.84), (0.78, 0.62), (0.92, 0.48), (XR, 0.44), (XR, 1.02)])
    S(cv, hill, vgrad('#7aa04a', '#4a7a30', 0.44, 1.0), bv=0.012, gl=0.15, sh=0.3)
    tufts(cv, rng, 0.7, XR, 0.5, 1.0, 30, 0.03, '#5a8a3a')
    for (x, b, s, i) in ((0.78, 0.80, 0.18, 0), (0.86, 0.66, 0.15, 1), (0.93, 0.56, 0.12, 2)):
        figure(cv, x, b, s, d=1, pose='walk', coat=FURS[i][0], legs=FURS[i][1], skin=SKINS[3], hat='hair')


@event('sea', 'prehistoric', tod='day', horizon=0.36, water='#4a7a9a', clouds=0.5)
def hz_fd_the_plain_becomes_a_strait(cv):
    for (pts) in ([(0.04, 0.40), (0.14, 0.37), (0.24, 0.40)], [(0.34, 0.41), (0.42, 0.385), (0.50, 0.41)]):
        S(cv, blob(pts + [(pts[-1][0], pts[-1][1] + 0.01), (pts[0][0], pts[0][1] + 0.01)]), '#6a8a5a', bv=0.006, sh=0.2, ol=0.3)
    big = blob([(0.66, 0.60), (0.72, 0.46), (0.84, 0.40), (1.0, 0.39), (1.12, 0.42), (1.12, 0.64), (0.90, 0.66)])   # the larger island the family heads for
    S(cv, big, vgrad('#7ab050', '#4a8030', 0.38, 0.66), bv=0.015, gl=0.15, sh=0.3)
    tex(cv, big, 0.2, 40)
    near = blob([(XL, 0.84), (-0.04, 0.80), (0.10, 0.84), (0.16, 0.94), (0.12, 1.02), (XL, 1.02)])           # the shore they left
    S(cv, near, vgrad('#80b056', '#4a8030', 0.80, 1.0), bv=0.015, gl=0.15, sh=0.3)
    for m in (big, near):
        cv.over('#ffffff', (blur(m, 0.012) - blur(m, 0.002)).clip(0, 1) * 0.6)
    path = [(0.12, 0.92), (0.30, 0.82), (0.46, 0.74), (0.58, 0.68), (0.68, 0.63)]
    cv.over('#8acaca', blur(curve(path, 0.10), 0.05) * 0.55)                        # the shallow ford over the old plain
    walkers = ((0.22, 0.90, 0.30, 0), (0.34, 0.82, 0.26, 1), (0.45, 0.76, 0.22, 2), (0.54, 0.71, 0.18, 0), (0.62, 0.67, 0.15, 1))
    for (x, b, s, i) in walkers:
        P = fur(cv, x, b, s, d=1, pose='walk' if i != 2 else 'carry', i=i, hat='hair')
        bundle(cv, P, s)
    for (x, b, s, i) in walkers:                                                    # thigh-deep: water over the legs, a ring where they stand
        yw = b - s * 0.34
        wm = blur(ell(x, b - s * 0.10, s * 0.34, s * 0.25) * band(yw, 9), 0.004)
        cv.over(vgrad('#6aaab4', '#4a8a9a', yw, b), wm * 0.85)
        cv.add('#ffffff', ring(x, yw + 0.002, s * 0.26, s * 0.05, 0.003) * 0.7)
    cv.add('#ffffff', lines([((0.1 + 0.8 * cv.rng.random(), y), (0.16 + 0.8 * cv.rng.random(), y)) for y in np.linspace(0.50, 0.98, 12)], 0.003) * 0.3)
    for (x, y, s) in ((0.30, 0.16, 0.06), (0.42, 0.10, 0.045), (0.68, 0.20, 0.05)):
        gull(cv, x, y, s)


@event('mountain', 'prehistoric', tod='day', horizon=0.20, clouds=0.3)
def hz_fd_black_sea_question(cv):
    water(cv, band(0.14, 0.30), '#3a7ab0', '#2a5a90', 0.14, 0.30, n=8, a=0.4)
    L = poly([(XL, 0.24), (0.38, 0.26), (0.44, 0.38), (0.40, 0.58), (XL, 0.62)])
    R = poly([(XR, 0.22), (0.60, 0.26), (0.54, 0.38), (0.60, 0.58), (XR, 0.60)])
    for m, c in ((L, '#8a6a48'), (R, '#7a5c3e')):
        S(cv, m, vgrad(lighten(c, 0.15), darken(c, 0.3), 0.22, 0.62), bv=0.02, gl=0.15, sh=0.35)
        tex(cv, m, 0.35, 30)
        cv.over(darken(c, 0.4), lines([((XL, y), (XR, y + 0.02)) for y in np.arange(0.30, 0.62, 0.05)], 0.003) * m * 0.5)
    fall = poly([(0.43, 0.26), (0.56, 0.26), (0.62, 0.62), (0.38, 0.62)])
    rapids(cv, fall, '#7ab8c8', '#3a7a90', 0.26, 0.62, foam_a=0.95, scale=10, thr=0.45)
    cv.over('#ffffff', lines([((x, 0.27), (x + (x - 0.5) * 0.4, 0.62)) for x in np.linspace(0.44, 0.55, 8)], 0.004) * fall * 0.6)
    lake = band(0.58, 1.02)
    water(cv, lake, '#1e4a4a', '#0e2a2e', 0.58, 1.0, n=12, a=0.3)
    cv.over('#ffffff', blur(ell(0.50, 0.62, 0.16, 0.05), 0.03) * 0.8)
    for k in range(4):
        cv.over('#d8eeee', ring(0.50, 0.64, 0.18 + 0.06 * k, 0.04 + 0.018 * k, 0.003) * band(0.62, 1.02) * (0.5 - 0.1 * k))
    shore = blob([(0.62, 1.02), (0.70, 0.82), (0.84, 0.76), (XR, 0.74), (XR, 1.02)])
    S(cv, shore, vgrad('#b89a6a', '#8a6a44', 0.74, 1.0), bv=0.01, gl=0.15, sh=0.3)
    for (x, b, w) in ((0.80, 0.86, 0.09), (0.92, 0.82, 0.08)):
        S(cv, ell(x, b, w / 2, w * 0.6) * band(-9, b), vgrad('#e0c070', '#a8883a', b - w * 0.6, b), bv=0.008, gl=0.2, sh=0.3)
        cv.over('#8a6a2a', lines([((x + w * 0.5 * math.cos(t), b - w * 0.6 * math.sin(t)), (x + w * 0.2 * math.cos(t), b)) for t in np.linspace(0.3, 2.8, 7)], 0.0025) * 0.5)
    for (x, b) in ((0.72, 0.95), (0.86, 0.96)):
        figure(cv, x, b, 0.12, d=-1, pose='point' if x < 0.8 else 'stand', coat='#7a5a3a', legs='#4a3624', skin=SKINS[3], hat='hair')


@event('steppe', 'prehistoric', tod='storm', horizon=0.34, ground='#8a8a82', clouds=0.4)
def hz_fd_lake_as_large_as_a_sea(cv):
    cv.over(vgrad('#a8b0b8', '#d8dce0', 0.0, 0.34), band(-1, 0.34) * 0.6)
    ice_wall(cv, 0.30, XR, 0.30, 0.345, jag=0.01, n=12)                       # the far rim of the ice
    water(cv, band(0.34, 0.46), '#b8c4cc', '#8a9aa6', 0.34, 0.46, n=10, a=0.5)
    slope = poly([(XL, 0.12), (0.10, 0.20), (0.26, 0.40), (0.32, 0.50), (XL, 0.62)])
    S(cv, slope, vgrad('#8a8a6a', '#5a5a44', 0.12, 0.62), bv=0.012, gl=0.1, sh=0.3, ol=0.35)
    for k in range(5):                                                         # the old beach ridges high above
        y0 = 0.22 + 0.07 * k
        cv.over('#c8c0a0', curve([(XL, y0 - 0.04), (0.04 + 0.05 * k, y0), (0.10 + 0.055 * k, y0 + 0.06)], 0.006) * slope * 0.8)
    flats = band(0.46, 1.02)
    cv.over(vgrad('#9a9890', '#6a6860', 0.46, 1.0), flats)
    tex(cv, flats, 0.2, 50)
    for (x, y, rx) in ((0.50, 0.52, 0.30), (0.72, 0.62, 0.20), (0.30, 0.74, 0.18), (0.80, 0.84, 0.22)):
        water(cv, blobm(x, y, rx, rx * 0.12, cv.rng, 0.2, 9), '#d8e0e8', '#a8b8c4', y - 0.02, y + 0.02, n=2, a=0.4)
    rng = cv.rng
    birds(cv, [(0.50 + 0.3 * rng.random(), 0.14 + 0.10 * rng.random()) for _ in range(14)], 0.010)
    cv.over('#f2f2ee', ells([(0.40 + 0.5 * rng.random(), 0.54 + 0.06 * rng.random(), 0.004, 0.003) for _ in range(40)]))
    for (x, b, s, i, k) in ((0.22, 0.92, 0.26, 0, 's'), (0.34, 0.86, 0.22, 1, 'b'), (0.44, 0.82, 0.19, 2, 's'), (0.53, 0.79, 0.16, 3, 'b')):
        P = fur(cv, x, b, s, d=1, pose='walk' if k == 'b' else 'hold', i=i)
        if k == 's':
            spear_(cv, P, s, d=1, up=2.0)
        else:
            hx, hy = P['a2'][1]
            basket(cv, hx, hy + s * 0.08, s * 0.16, s * 0.12)


@event('country', 'prehistoric', tod='day', horizon=0.50, ground='#6aa040', clouds=0.0)
def hz_fd_largest_lake_on_earth(cv):
    for (x, w, h) in ((0.10, 0.26, 0.36), (0.42, 0.34, 0.44), (0.80, 0.30, 0.40), (1.10, 0.24, 0.30), (-0.16, 0.2, 0.26)):
        cloud_tower(cv, x, 0.46, w, h)
    lake = band(0.46, 0.74)
    water(cv, lake, '#2a6ab0', '#1a4a90', 0.46, 0.74, n=18, a=0.35)
    dugout(cv, 0.30, 0.58, 0.16, d=1, col='#d8b860', people=2)
    dugout(cv, 0.62, 0.52, 0.09, d=-1, col='#c8a850', people=1)
    shore = blob([(XL, 0.74), (0.30, 0.71), (0.70, 0.73), (XR, 0.70), (XR, 1.02), (XL, 1.02)])
    S(cv, shore, vgrad('#7ab848', '#4a8a2a', 0.70, 1.0), bv=0.01, gl=0.15, sh=0.2, ol=0.25)
    tufts(cv, cv.rng, XL, XR, 0.74, 1.0, 50, 0.035, '#5a9a2a')
    acacia(cv, 0.08, 0.86, 0.30)
    acacia(cv, 0.94, 0.84, 0.26)
    giraffe_full(cv, 0.52, 0.80, 0.30, d=-1)
    giraffe_full(cv, 0.70, 0.78, 0.26, d=-1)


@event('coast', 'prehistoric', tod='day', horizon=0.36, water='#2aa8b0', clouds=0.3)
def hz_fd_well_that_turned_salt(cv):
    for (x, b, h) in ((0.08, 0.44, 0.10), (0.15, 0.44, 0.13), (0.22, 0.44, 0.09), (0.30, 0.44, 0.12), (0.37, 0.44, 0.08)):   # the ring of standing stones
        standing_stone(cv, x, b, h, col='#c8b89a')
    cv.over('#ffffff', blur(curve([(XL, 0.46), (0.30, 0.45), (0.60, 0.47), (XR, 0.46)], 0.01), 0.008) * 0.9)
    land = band(0.47, 1.02)
    cv.over(vgrad('#d8c8a4', '#a89876', 0.47, 1.0), land)
    tex(cv, land, 0.2, 40)
    cv.over('#5ac8c8', blobm(0.20, 0.49, 0.30, 0.025, cv.rng, 0.2, 8) * 0.8)
    for (x, b, w, h) in ((0.62, 0.56, 0.16, 0.10), (0.84, 0.58, 0.18, 0.12), (0.98, 0.54, 0.12, 0.08)):    # stone houses
        S(cv, rrect(x - w / 2, b - h, x + w / 2, b, h * 0.4), vgrad('#e0d0b0', '#a8987a', b - h, b), bv=0.01, gl=0.2, sh=0.35)
        D(cv, rect(x - w * 0.08, b - h * 0.55, x + w * 0.08, b), '#3a3024', depth=-1)
    well = ell(0.44, 0.84, 0.17, 0.06)
    S(cv, union(well, rect(0.27, 0.78, 0.61, 0.84)), vgrad('#c8b898', '#8a7a5e', 0.76, 0.90), bv=0.012, gl=0.25, sh=0.4)
    rng = cv.rng
    cv.over('#6a5a44', ells([(0.27 + 0.34 * t, 0.80 + 0.04 * math.sin(t * 7), 0.022, 0.012) for t in np.linspace(0, 1, 12)]) * 0.0)
    cv.over('#5a4a38', lines([((0.27 + 0.034 * k, 0.78), (0.27 + 0.034 * k, 0.86)) for k in range(11)], 0.003) * rect(0.27, 0.78, 0.61, 0.86) * 0.6)
    S(cv, ell(0.44, 0.78, 0.17, 0.05), '#b8a888', bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(0.44, 0.78, 0.13, 0.035), '#1a1612', depth=-1)
    P = figure(cv, 0.68, 0.90, 0.36, d=-1, pose='raise', coat='#c8a878', legs=SKINS[2], skin=SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, poly([(hx - 0.07, hy + 0.02), (hx + 0.02, hy - 0.04), (hx + 0.04, hy + 0.04), (hx - 0.04, hy + 0.08)]), '#b8904a', bv=0.006, gl=0.2, sh=0.3)
    specks(cv, poly([(hx - 0.10, hy + 0.06), (hx - 0.04, hy + 0.06), (0.48, 0.78), (0.42, 0.78)]), 20, 0.006, '#7a6a4a')
    figure(cv, 0.14, 0.88, 0.30, d=-1, pose='stand', coat='#a8885a', legs=SKINS[3], skin=SKINS[3], hat='long', hatc='#2a1c12')


@event('underwater', 'prehistoric')
def hz_fd_the_lobsters_flints(cv):
    cv.fill(vgrad('#6ab08a', '#0e3a2e', 0.0, 1.0))
    for i in range(4):
        x = 0.15 + 0.25 * i
        cv.add('#d8ffe0', blur(poly([(x - 0.02, 0.0), (x + 0.03, 0.0), (x + 0.14, 1.0), (x + 0.05, 1.0)]), 0.03) * 0.10)
    slope = poly([(XL, 0.34), (0.20, 0.40), (0.60, 0.54), (XR, 0.62), (XR, 1.02), (XL, 1.02)])
    S(cv, slope, vgrad('#6a5a3a', '#3a3020', 0.34, 1.0), bv=0.015, gl=0.1, sh=0.3, ol=0.35)
    tex(cv, slope, 0.3, 40)
    for (x0, y0, x1, y1, w) in ((0.08, 0.40, 0.00, 0.14, 0.04), (0.24, 0.44, 0.30, 0.18, 0.032), (0.42, 0.49, 0.36, 0.30, 0.03)):   # old timbers in the mud
        S(cv, line([(x0, y0), (x1, y1)], w), vgrad('#4a3420', '#1a120a', y1, y0), bv=0.008, gl=0.2, sh=0.3)
        cv.over('#0e0a06', line([(x0 + 0.004, y0), (x1 + 0.004, y1)], 0.003) * 0.6)
    D(cv, ell(0.76, 0.62, 0.14, 0.07), '#0e0a06', depth=-1)                   # the burrow
    lobster(cv, 0.70, 0.66, 0.36, d=-1)
    for (x, y, s) in ((0.16, 0.86, 0.040), (0.32, 0.92, 0.045), (0.46, 0.84, 0.035), (0.60, 0.92, 0.04), (0.10, 0.70, 0.032), (0.28, 0.76, 0.03)):
        flake(cv, x, y, s * 1.2, col='#6a6e74')
    for _ in range(16):
        x, y = XL + (XR - XL) * cv.rng.random(), 0.05 + 0.3 * cv.rng.random()
        cv.add('#e0fff0', ring(x, y, 0.006, 0.006, 0.002) * 0.4)


@event('snow', 'prehistoric', tod='arctic', horizon=0.42, clouds=0.15, sun=(0.80, 0.30, 0.035, '#fff4d0'))
def hz_fd_the_last_mammoths(cv):
    cv.over(vgrad('#c8d0dc', '#f0ece0', 0.0, 0.42), band(-1, 0.42) * 0.5)
    hills = blob([(XL, 0.46), (0.20, 0.38), (0.40, 0.40), (0.62, 0.36), (0.86, 0.40), (XR, 0.38), (XR, 0.56), (XL, 0.56)])
    S(cv, hills, vgrad('#f4f6f8', '#b8c4d0', 0.36, 0.56), bv=0.015, gl=0.2, sh=0.25, ol=0.3)
    cv.over('#8a8a84', lines([((x, 0.42), (x + 0.03, 0.54)) for x in np.arange(0.05, 1.0, 0.07)], 0.004) * hills * 0.4)
    beach = band(0.55, 0.74)
    cv.over(vgrad('#8a8680', '#6a6660', 0.55, 0.74), beach)
    tex(cv, beach, 0.2, 50)
    sea = band(0.74, 1.02)
    water(cv, sea, '#2a3440', '#141c24', 0.74, 1.0, n=10, a=0.3)
    cv.over('#e8ecf0', curve([(XL, 0.745), (0.40, 0.735), (XR, 0.75)], 0.006) * 0.8)
    for (x, y, w) in ((0.12, 0.84, 0.10), (0.42, 0.90, 0.14), (0.78, 0.82, 0.08), (0.94, 0.94, 0.12), (0.26, 0.97, 0.08)):   # drift ice
        S(cv, blobm(x, y, w, w * 0.25, cv.rng, 0.3, 7), vgrad('#ffffff', '#b8ccd8', y - w * 0.25, y + w * 0.25), bv=0.008, gl=0.5, sh=0.3)
    for (x, s, c) in ((0.80, 0.18, '#7a4a2a'), (0.56, 0.24, '#6a4026'), (0.26, 0.30, '#7a4628')):
        mammoth(cv, x, 0.66 + 0.06 * (s - 0.18) / 0.12, s, d=-1, col=c, walk=1.0)


def lobster(cv, x, y, s, d=-1, col='#2a3a5e'):
    """A European lobster in side view, claws forward toward d; (x, y) = the carapace centre, s = body length."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    hi = lighten(col, 0.25)
    legs = lines([(P(0.05 - 0.07 * k, 0.06), P(0.10 - 0.08 * k, 0.17)) for k in range(4)], s * 0.018)
    S(cv, legs, darken(col, 0.2), bv=0.003, gl=0.3, sh=0.2)
    tail = union(*[ell(*P(-0.26 - 0.085 * k, 0.01 * k), s * 0.06, s * (0.065 - 0.004 * k)) for k in range(5)],
                 poly([P(-0.66, 0.05), P(-0.82, -0.04), P(-0.84, 0.06), P(-0.82, 0.14), P(-0.66, 0.08)]))
    S(cv, tail, vgrad(hi, darken(col, 0.3), y - s * 0.08, y + s * 0.1), bv=s * 0.03, gl=0.5, sh=0.3)
    cv.over(darken(col, 0.4), lines([(P(-0.30 - 0.085 * k, -0.05), P(-0.30 - 0.085 * k, 0.06)) for k in range(4)], 0.0025) * tail)
    body = union(ell(*P(-0.04, 0.0), s * 0.22, s * 0.085), poly([P(0.14, -0.04), P(0.30, -0.01), P(0.16, 0.04)]))
    S(cv, body, vgrad(hi, darken(col, 0.3), y - s * 0.09, y + s * 0.09), bv=s * 0.04, gl=0.6, sh=0.3)
    for (v, big) in ((0.02, 1.0), (-0.06, 0.85)):                                # the two claws
        arm = line([P(0.12, v), P(0.28, v + 0.10 * big), P(0.40, v + 0.02)], s * 0.065)
        claw = union(ell(*P(0.58, v), s * 0.22 * big, s * 0.11 * big), poly([P(0.70, v - 0.06 * big), P(0.84 + 0.12 * big, v - 0.02), P(0.74, v + 0.01)]),
                     poly([P(0.70, v + 0.02), P(0.80 + 0.12 * big, v + 0.05), P(0.72, v + 0.07 * big)]))
        S(cv, arm, darken(col, 0.1), bv=s * 0.02, gl=0.4, sh=0.2)
        S(cv, claw, vgrad(hi, darken(col, 0.35), y + (v - 0.07) * s, y + (v + 0.07) * s), bv=s * 0.03, gl=0.6, sh=0.3)
    cv.over('#c8583a', lines([(P(0.24, -0.04), P(0.60, -0.30), P(0.95, -0.36)), (P(0.24, -0.05), P(0.50, -0.38), P(0.70, -0.50))], max(0.003, s * 0.012)) * 0.9)
    cv.over('#0a0a0a', ell(*P(0.20, -0.04), s * 0.016))


def mandible(cv, x, y, s, col=IVORY):
    """A mammoth lower jaw set chin-down in a hut wall: a broad V of bone."""
    m = union(poly([(x - s * 0.5, y - s * 0.5), (x - s * 0.22, y - s * 0.5), (x, y + s * 0.1), (x + s * 0.22, y - s * 0.5), (x + s * 0.5, y - s * 0.5), (x + s * 0.08, y + s * 0.42),
                    (x - s * 0.08, y + s * 0.42)]))
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.3), y - s * 0.5, y + s * 0.45), bv=s * 0.12, gl=0.4, sh=0.3, ol=0.55)
    return m


def bone_hut(cv, cx, base, w, h, smoke_=True):
    """The Mezhyrich dwelling: a dome of hides and turf held by mammoth bones - a ring of jaws stacked chin-down at the
    foot, long bones laid round the dome, skulls, and two tusks arching over the doorway."""
    dome = ell(cx, base, w / 2, h) * band(-9, base)
    S(cv, dome, vgrad('#9a8466', '#5a4a36', base - h, base), bv=0.02, gl=0.15, sh=0.35)
    tex(cv, dome, 0.25, 30)
    for row in range(2):                                                         # the ring of jaws, herringbone
        y = base - h * (0.10 + 0.20 * row)
        k = 0
        half = math.sqrt(max(0.0, 1 - ((base - y) / h) ** 2)) * w / 2
        n = max(3, int(2 * half / (w * 0.105)))
        for i in range(n):
            x = cx - half + (i + 0.5) * 2 * half / n
            if abs(x - cx) < w * 0.12:
                continue
            mandible(cv, x, y, w * 0.10 * (1 - 0.15 * row), col=IVORY if (i + row) % 2 else '#e2d4b4')
            k += 1
    segs = []                                                                    # long bones laid round the dome
    for j in range(3):
        f = 0.56 + 0.16 * j
        yb = base - h * f
        half = math.sqrt(max(0.0, 1 - f * f)) * w / 2
        for i in range(4 + j % 2):
            t0 = -half + (i + 0.1) * 2 * half / (4 + j % 2)
            segs.append(((cx + t0, yb + 0.006 * (i % 2)), (cx + t0 + 1.6 * half / (4 + j % 2), yb - 0.004)))
    S(cv, lines(segs, w * 0.028), '#e8dcc0', bv=0.004, gl=0.4, sh=0.2, ol=0.5)
    cv.over('#f2ead8', ells([(a[0], a[1], w * 0.022, w * 0.022) for a, b in segs] + [(b[0], b[1], w * 0.022, w * 0.022) for a, b in segs]))
    S(cv, ell(cx - w * 0.30, base - h * 0.52, w * 0.07, w * 0.055), '#ded0b0', bv=0.006, gl=0.3, sh=0.3)
    D(cv, union(ell(cx - w * 0.32, base - h * 0.52, w * 0.016), ell(cx - w * 0.28, base - h * 0.52, w * 0.016)), '#3a2e22')
    D(cv, ell(cx, base, w * 0.12, h * 0.34) * band(-9, base), '#1e160e', depth=-1)     # the doorway under the tusk arch
    for d_ in (-1, 1):
        t = taper(bez3((cx + d_ * w * 0.15, base), (cx + d_ * w * 0.17, base - h * 0.42), (cx + d_ * w * 0.06, base - h * 0.62), (cx - d_ * w * 0.03, base - h * 0.56), n=20),
                  w * 0.045, w * 0.016)
        S(cv, t, vgrad('#fffaf0', '#c8b48a', base - h * 0.62, base), bv=w * 0.012, gl=0.6, sh=0.3, ol=0.6)
    if smoke_:
        smoke(cv, cx + w * 0.04, base - h * 1.12, w * 0.10, n=5, col='#d8d4cc', a=0.5, drift=(0.03, -0.07))


def pot(cv, cx, cy, s, col='#8a6a4e'):
    """A round-bottomed early clay pot (s = height), cord-marked, scorched at the base."""
    body = union(ell(cx, cy + s * 0.10, s * 0.42, s * 0.40), rect(cx - s * 0.36, cy - s * 0.40, cx + s * 0.36, cy + s * 0.05))
    S(cv, body, hgrad(lighten(col, 0.25), darken(col, 0.35), cx - s * 0.42, cx + s * 0.42), bv=s * 0.10, gl=0.35, sh=0.35, ol=0.55)
    cv.over(darken(col, 0.35), lines([((cx - s * 0.4, cy - s * 0.30 + s * 0.08 * k), (cx + s * 0.4, cy - s * 0.24 + s * 0.08 * k)) for k in range(9)], max(0.002, s * 0.012)) * body * 0.45)
    cv.over('#1a1410', blur(ell(cx, cy + s * 0.42, s * 0.38, s * 0.22), s * 0.08) * body * 0.85)       # soot from the fire
    cv.over('#2a201a', blur(ell(cx + s * 0.18, cy + s * 0.05, s * 0.10, s * 0.16), s * 0.06) * body * 0.5)
    S(cv, ell(cx, cy - s * 0.40, s * 0.37, s * 0.07), lighten(col, 0.1), bv=s * 0.03, gl=0.3, sh=0.1, ol=0.55)
    D(cv, ell(cx, cy - s * 0.40, s * 0.30, s * 0.045), '#2a1e16', depth=-1)


def karst(cv, x, base, w, h, col='#4a7a4a'):
    m = blob([(x - w / 2, base), (x - w * 0.42, base - h * 0.5), (x - w * 0.28, base - h * 0.92), (x, base - h), (x + w * 0.30, base - h * 0.88),
              (x + w * 0.44, base - h * 0.45), (x + w / 2, base)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), base - h, base), bv=w * 0.08, gl=0.15, sh=0.3, ol=0.35)
    cv.over('#c8ccc0', lines([((x - w * 0.2, base - h * 0.7), (x - w * 0.24, base - h * 0.4)), ((x + w * 0.18, base - h * 0.6), (x + w * 0.22, base - h * 0.3))], w * 0.04) * m * 0.35)
    tex(cv, m, 0.25, 40)


def swimmer(cv, x, y, s, col='#a83a22', d=1, kick=0.0):
    """A small painted human figure with bent limbs, as if swimming (s = body length)."""
    P = lambda u, v: (x + d * u * s, y + v * s)
    m = union(ell(*P(0.44, -0.08), s * 0.12), taper([P(0.30, -0.04), P(0.02, 0.0), P(-0.26, 0.02)], s * 0.16, s * 0.10),
              taper([P(0.24, 0.0), P(0.40, 0.20), P(0.60, 0.14)], s * 0.075, s * 0.05), taper([P(0.20, -0.04), P(0.32, -0.24), P(0.54, -0.28)], s * 0.075, s * 0.05),
              taper([P(-0.24, 0.02), P(-0.40, 0.22 + kick), P(-0.62, 0.18 + kick)], s * 0.085, s * 0.05), taper([P(-0.24, 0.0), P(-0.44, -0.16), P(-0.66, -0.10)], s * 0.085, s * 0.05))
    cv.over(col, m * 0.92)
    return m


def larch(cv, x, base, h, col='#7a9a4a'):
    thin(cv, line([(x, base), (x, base - h)], h * 0.025), '#4a3424')
    rng = cv.rng
    for i in range(8):
        t = 0.22 + i * 0.095
        y = base - h * t
        ww = h * 0.20 * (1 - t) + 0.01
        for d_ in (-1, 1):
            m = line([(x, y), (x + d_ * ww, y + h * 0.03)], h * 0.02)
            cv.over(col, blur(ell(x + d_ * ww * 0.6, y + h * 0.01, ww * 0.6, h * 0.035), 0.004) * (0.75 + 0.2 * rng.random()))
            cv.over('#4a3424', m * 0.7)


def idol(cv, cx, base, h, col='#8a6438'):
    """The Shigir idol: a tall narrow plank of larch carved with zigzags, a head with a face at the top and small faces
    down the body."""
    w = h * 0.11
    top = base - h
    body = rect(cx - w / 2, top + w * 0.9, cx + w / 2, base)
    head = union(ell(cx, top + w * 0.62, w * 0.62, w * 0.72), rect(cx - w * 0.5, top + w * 0.6, cx + w * 0.5, top + w * 1.2))
    m = union(body, head)
    S(cv, m, hgrad(lighten(col, 0.25), darken(col, 0.35), cx - w * 0.6, cx + w * 0.6), bv=w * 0.12, gl=0.3, sh=0.35, ol=0.55)
    tex(cv, m, 0.3, 30)
    dk = darken(col, 0.55)
    zz = []
    for row in range(int((base - top - w * 2.4) / (w * 0.7))):
        y = top + w * 2.4 + row * w * 0.7
        if row % 5 == 2:
            continue
        for k in range(3):
            zz.append(((cx - w * 0.45 + k * w * 0.30, y), (cx - w * 0.30 + k * w * 0.30, y + w * 0.3)))
            zz.append(((cx - w * 0.30 + k * w * 0.30, y + w * 0.3), (cx - w * 0.15 + k * w * 0.30, y)))
    cv.over(dk, lines(zz, max(0.002, w * 0.06)) * body * 0.8)
    for row in range(int((base - top - w * 2.4) / (w * 0.7))):                    # small faces down the body
        if row % 5 == 2:
            y = top + w * 2.4 + row * w * 0.7 + w * 0.15
            D(cv, union(ell(cx - w * 0.16, y, w * 0.08, w * 0.05), ell(cx + w * 0.16, y, w * 0.08, w * 0.05), rect(cx - w * 0.04, y, cx + w * 0.04, y + w * 0.25),
                        ell(cx, y + w * 0.36, w * 0.14, w * 0.05)), dk, depth=-1)
    hy = top + w * 0.62                                                          # the big face at the top
    D(cv, union(ell(cx - w * 0.24, hy, w * 0.13, w * 0.08), ell(cx + w * 0.24, hy, w * 0.13, w * 0.08)), dk, depth=-1)
    S(cv, poly([(cx - w * 0.06, hy - w * 0.12), (cx + w * 0.06, hy - w * 0.12), (cx + w * 0.10, hy + w * 0.34), (cx - w * 0.10, hy + w * 0.34)]), lighten(col, 0.1), bv=w * 0.05, gl=0.4, sh=0.2)
    D(cv, ell(cx, hy + w * 0.56, w * 0.20, w * 0.08), dk, depth=-1)
    cv.over(dk, line([(cx - w * 0.45, hy - w * 0.25), (cx + w * 0.45, hy - w * 0.25)], max(0.002, w * 0.05)) * 0.8)


def frontlet(cv, cx, cy, s, bone='#e8dcbc', antler='#b89a72'):
    """The Star Carr headdress seen from the front: the top of a red deer skull, trimmed and pierced, with both antlers."""
    for d_ in (-1, 1):
        beam = taper(bez3((cx + d_ * s * 0.16, cy - s * 0.10), (cx + d_ * s * 0.42, cy - s * 0.40), (cx + d_ * s * 0.38, cy - s * 0.80), (cx + d_ * s * 0.52, cy - s * 1.08), n=20),
                     s * 0.075, s * 0.03)
        tines = union(taper([(cx + d_ * s * 0.33, cy - s * 0.32), (cx + d_ * s * 0.10, cy - s * 0.52), (cx + d_ * s * 0.04, cy - s * 0.68)], s * 0.05, s * 0.02),
                      taper([(cx + d_ * s * 0.39, cy - s * 0.66), (cx + d_ * s * 0.20, cy - s * 0.84), (cx + d_ * s * 0.20, cy - s * 0.98)], s * 0.045, s * 0.018),
                      taper([(cx + d_ * s * 0.46, cy - s * 0.92), (cx + d_ * s * 0.66, cy - s * 1.02)], s * 0.04, s * 0.016))
        S(cv, union(beam, tines), vgrad(lighten(antler, 0.2), darken(antler, 0.25), cy - s * 1.1, cy), bv=s * 0.025, gl=0.4, sh=0.3, ol=0.6)
    cap = union(ell(cx, cy, s * 0.24, s * 0.18), poly([(cx - s * 0.20, cy + s * 0.06), (cx + s * 0.20, cy + s * 0.06), (cx + s * 0.10, cy + s * 0.26), (cx - s * 0.10, cy + s * 0.26)]))
    S(cv, cap, vgrad(lighten(bone, 0.1), darken(bone, 0.3), cy - s * 0.18, cy + s * 0.26), bv=s * 0.06, gl=0.45, sh=0.35, ol=0.6)
    D(cv, union(ell(cx - s * 0.10, cy + s * 0.02, s * 0.035), ell(cx + s * 0.10, cy + s * 0.02, s * 0.035)), '#3a2a1e', depth=-1)
    for d_ in (-1, 1):
        S(cv, ell(cx + d_ * s * 0.17, cy - s * 0.12, s * 0.06, s * 0.05), darken(antler, 0.1), bv=s * 0.02, gl=0.3, sh=0.2, ol=0.5)


def bead_rows(cv, m, x0, x1, y0, y1, r, col=IVORY, gap=1.0):
    """Rows of small ivory beads over a mask."""
    es = []
    y = y0
    k = 0
    while y < y1:
        x = x0 + (k % 2) * r
        while x < x1:
            es.append((x, y, r, r * 0.85))
            x += r * 2.2 * gap
        y += r * 2.0
        k += 1
    b = ells(es) * m
    S(cv, b, col, bv=r * 0.6, gl=0.6, sh=0.2, ol=0.35)


def needle(cv, x0, y0, x1, y1, w, col='#efe2c4'):
    m = taper([(x0, y0), (x1, y1)], w, w * 0.15)
    S(cv, m, col, bv=w * 0.3, gl=0.6, sh=0.3, ol=0.6)
    D(cv, ell(x0 + (x1 - x0) * 0.06, y0 + (y1 - y0) * 0.06, w * 0.22, w * 0.22), '#2a1e14', depth=-1)


def foreshaft(cv, pts, w, col='#5a4030'):
    m = taper(pts, w, w * 0.25)
    S(cv, m, vgrad(lighten(col, 0.3), darken(col, 0.3), min(p[1] for p in pts), max(p[1] for p in pts)), bv=w * 0.25, gl=0.5, sh=0.3, ol=0.6)
    return m


def stump(cv, x, base, w, h, col='#2a2018'):
    m = union(poly([(x - w / 2, base), (x - w * 0.4, base - h), (x + w * 0.35, base - h * 0.9), (x + w / 2, base)]),
              poly([(x - w * 0.9, base + 0.004), (x - w * 0.4, base - h * 0.3), (x - w * 0.3, base)]),
              poly([(x + w * 0.9, base + 0.006), (x + w * 0.4, base - h * 0.35), (x + w * 0.3, base)]))
    S(cv, m, vgrad(lighten(col, 0.2), darken(col, 0.2), base - h, base), bv=w * 0.15, gl=0.4, sh=0.35, ol=0.5)
    cv.add('#a8b0b8', line([(x - w * 0.3, base - h * 0.85), (x + w * 0.1, base - h * 0.8)], w * 0.15) * 0.3)


# ===================================================================================== the ten wonders


@wonder('prehistoric', 'country', tod='dawn', horizon=0.44, ground='#b8a070', people='none', clouds=0.3)
def hz_ohalo_ii(cv):
    if ICON:
        ridge(cv, [(XL, 0.42), (0.30, 0.34), (0.60, 0.38), (XR, 0.33)], '#b89a78', '#a08060', y_bottom=0.46)
        water(cv, band(0.44, 0.60), '#7aa0c8', '#4a78a8', 0.44, 0.60, n=8, a=0.5)
        cv.add('#ffc890', blur(rect(0.08, 0.44, 0.26, 0.60), 0.02) * 0.3)
        cv.over(vgrad('#c8a874', '#9a7a50', 0.60, 1.0), band(0.60, 1.02))
        brush_hut(cv, 0.56, 0.90, 0.70, 0.52, col='#8a6a40')
        smoke(cv, 0.86, 0.46, 0.05, n=5, col='#e0dcd4', a=0.6, drift=(0.02, -0.07))
        campfire(cv, 0.88, 0.92, 0.03, smoke_=False)
        return
    ridge(cv, [(XL, 0.40), (-0.05, 0.30), (0.25, 0.34), (0.55, 0.28), (0.85, 0.33), (1.10, 0.29), (XR, 0.35)], '#c4a684', '#a88866', y_bottom=0.45)
    water(cv, band(0.44, 0.62), '#7aa0c8', '#4a78a8', 0.44, 0.62, n=20, a=0.5)
    cv.add('#ffc890', blur(rect(-0.15, 0.44, 0.15, 0.62), 0.03) * 0.3)
    shore = blob([(XL, 0.62), (0.40, 0.60), (0.90, 0.63), (XR, 0.61), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#c8a874', '#9a7a50', 0.60, 1.0), shore)
    tex(cv, shore, 0.2, 50)
    for (x, b, w, h) in ((-0.16, 0.70, 0.16, 0.12), (0.06, 0.68, 0.18, 0.13), (0.34, 0.70, 0.22, 0.16), (0.66, 0.72, 0.20, 0.15), (0.94, 0.69, 0.18, 0.13), (1.16, 0.71, 0.16, 0.12)):
        brush_hut(cv, x, b, w, h, col='#8a6a40')
        campfire(cv, x + w * 0.55, b + 0.03, 0.012)
    for (x, y) in ((0.82, 0.64), (0.88, 0.64)):                                   # fish drying on racks
        thin(cv, line([(x, y + 0.14), (x, y)], 0.005), '#5a4028')
    thin(cv, line([(0.80, 0.645), (0.90, 0.645)], 0.004), '#5a4028')
    for k in range(5):
        fish(cv, 0.815 + 0.018 * k, 0.675, 0.03, col='#a8b0b8', belly='#e8eef0', d=1)
    for (x, y) in ((0.10, 0.88), (0.17, 0.90)):
        sheaf(cv, x, y, 0.10, col='#d8b860')
    S(cv, ell(0.40, 0.90, 0.08, 0.025), '#9a9284', bv=0.006, gl=0.3, sh=0.3)       # grinding stone
    for (x, d_, i) in ((0.32, 1, 0), (0.49, -1, 1)):
        P = figure(cv, x, 0.94, 0.22, d=d_, pose='kneel', coat=['#a07a50', '#8a6a48'][i], robe=None, legs='#5a4030', skin=SKINS[2 + i], hat='long' if i else 'hair', hatc='#2a1c12')
        hx, hy = P['a1'][1]
        S(cv, ell(hx + d_ * 0.01, 0.895, 0.025, 0.012), '#b8b0a0', bv=0.004, gl=0.3, sh=0.2)
    figure(cv, 1.04, 0.92, 0.22, d=-1, pose='carry', coat='#9a7a50', legs='#5a4030', skin=SKINS[3], hat='hair')
    basket(cv, 1.00, 0.86, 0.06, 0.04, heap='#d8b860')


@wonder('prehistoric', 'interior', people='none')
def hz_xianren_cave(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.70, 0.75, '#6a4a30', '#140e0a', 1.2))
        tex(cv, band(-1, 2), 0.35, 25)
        thin(cv, union(line([(0.24, 0.90), (0.76, 0.82)], 0.05), line([(0.76, 0.90), (0.24, 0.82)], 0.05)), '#3a2618')
        for (x, s) in ((0.32, 0.20), (0.50, 0.26), (0.68, 0.20)):
            K.flame(cv, x, 0.88, s)
        lightpool(cv, 0.5, 0.78, 0.55, '#ffa040', 0.4)
        pot(cv, 0.52, 0.56, 0.44)
        cv.over('#e8e4dc', blur(union(ell(0.48, 0.22, 0.05, 0.04), ell(0.56, 0.16, 0.06, 0.04), ell(0.62, 0.10, 0.05, 0.03)), 0.02) * 0.6)
        return
    cv.fill(vgrad('#a8acb0', '#d8d8d4', 0.0, 0.62))                               # cold grey sky through the cave mouth
    for (x, w, h, c) in ((-0.10, 0.22, 0.30, '#6a8a6a'), (0.10, 0.18, 0.36, '#5a7a5a'), (0.32, 0.20, 0.26, '#6a8a6a'), (0.56, 0.24, 0.38, '#4a6a4a'),
                         (0.80, 0.18, 0.30, '#5a7a5a'), (1.02, 0.22, 0.34, '#6a8a6a'), (1.20, 0.18, 0.28, '#5a7a5a')):
        karst(cv, x, 0.62, w, h, col=c)
    cv.over('#c8ccc8', blur(band(0.50, 0.62), 0.03) * 0.5)
    cv.over(vgrad('#7a7a6a', '#5a5a4c', 0.60, 0.72), band(0.60, 0.74))
    rock = sub(band(-1, 2), blob([(-0.10, 0.70), (-0.02, 0.30), (0.20, 0.12), (0.50, 0.08), (0.80, 0.12), (1.02, 0.30), (1.10, 0.70)]))
    S(cv, rock, vgrad('#8a8070', '#3a342c', 0.0, 1.0), bv=0.03, gl=0.15, sh=0.4, ol=0.4)
    tex(cv, rock, 0.35, 30)
    floor = band(0.72, 1.02)
    cv.over(vgrad('#7a6a52', '#3a3024', 0.72, 1.0), floor)
    tex(cv, floor, 0.3, 40)
    lightpool(cv, 0.50, 0.84, 0.50, '#ffa040', 0.35)
    thin(cv, union(line([(0.42, 0.90), (0.58, 0.87)], 0.02), line([(0.58, 0.90), (0.42, 0.87)], 0.02)), '#3a2618')
    for x in (0.45, 0.50, 0.55):
        K.flame(cv, x, 0.89, 0.06)
    pot(cv, 0.50, 0.81, 0.12)
    cv.over('#e8e4dc', blur(union(ell(0.50, 0.70, 0.02, 0.015), ell(0.52, 0.66, 0.025, 0.015), ell(0.55, 0.62, 0.02, 0.012)), 0.01) * 0.6)
    for (x, y) in ((0.26, 0.94), (0.72, 0.95), (0.80, 0.90), (0.30, 0.88), (0.64, 0.97)):   # broken sherds on the floor
        S(cv, poly([(x - 0.02, y), (x + 0.015, y - 0.012), (x + 0.025, y + 0.006), (x - 0.005, y + 0.012)]), '#8a6a4e', bv=0.004, gl=0.3, sh=0.3)
    for (x, d_, i, p) in ((0.30, 1, 0, 'kneel'), (0.68, -1, 1, 'kneel'), (0.18, 1, 2, 'stand'), (0.84, -1, 3, 'hold'), (0.02, 1, 4, 'stand')):
        P = fur(cv, x, 0.95, 0.28 if p == 'kneel' else 0.32, d=d_, pose=p, i=i, hat='hair')
        if p == 'hold':
            spear_(cv, P, 0.32, d=d_, up=2.0)


@wonder('prehistoric', 'interior', people='none')
def hz_chauvet_cave(cv):
    if ICON:
        cv.fill(rgrad(0.58, 0.42, 0.80, '#ead8b4', '#7a6448', 1.0))
        tex(cv, band(-1, 2), 0.3, 25)
        red_prints(cv, [(0.62, 0.22, -10), (0.82, 0.26, 8)], 0.22)
        rng = cv.rng
        cv.over('#a8382a', ells([(0.40 + 0.08 * k + 0.02 * rng.random(), 0.40 + 0.03 * rng.random(), 0.022, 0.026) for k in range(7)]) * 0.85)
        stone_block(cv, 0.52, 0.98, 0.80, 0.30)
        bear_skull(cv, 0.52, 0.56, 0.58, d=1)
        return
    cv.fill(rgrad(0.72, 0.40, 0.95, '#e8d6b4', '#2a1e14', 1.1))                  # one torch lights the wall
    tex(cv, band(-1, 2), 0.3, 25)
    cv.over('#a08060', lines([((XL, 0.15 + 0.18 * k), (XR, 0.20 + 0.18 * k)) for k in range(5)], 0.004) * 0.25)
    rng = cv.rng
    red_prints(cv, [(-0.16, 0.22, -8), (-0.04, 0.18, 6), (0.08, 0.26, -4), (-0.10, 0.40, 10)], 0.12)   # the panel of red palm prints
    cv.over('#a8382a', ells([(-0.20 + 0.06 * (k % 6) + 0.02 * rng.random(), 0.52 + 0.06 * (k // 6) + 0.02 * rng.random(), 0.014, 0.018) for k in range(12)]) * 0.85)
    wall_rhino(cv, 0.32, 0.40, 0.24, d=1)                                         # two woolly rhinoceroses butting horns
    wall_rhino(cv, 0.76, 0.40, 0.24, d=-1)
    for (x, y, s) in ((0.96, 0.18, 0.15), (1.04, 0.28, 0.16), (1.12, 0.40, 0.17)):   # the panel of horses
        wall_horse(cv, x, y, s, d=-1)
    floor = blob([(XL, 0.78), (0.30, 0.76), (0.80, 0.78), (XR, 0.76), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#8a6a4a', '#3a2a1e', 0.76, 1.0), floor)
    tex(cv, floor, 0.3, 40)
    for (x, y) in ((0.56, 0.90), (0.64, 0.86), (0.72, 0.92), (0.80, 0.88)):          # a cave bear walked here
        paw(cv, x, y, 0.025)
    stone_block(cv, 0.24, 0.96, 0.40, 0.18)                                       # the skull set on a fallen block
    bear_skull(cv, 0.24, 0.70, 0.30, d=1)
    thin(cv, line([(1.08, 0.98), (1.02, 0.62)], 0.012), '#4a3020')               # the torch wedged in the floor
    K.flame(cv, 1.02, 0.63, 0.08)
    lightpool(cv, 1.02, 0.56, 0.45, '#ffa040', 0.35)
    lightpool(cv, 0.30, 0.70, 0.30, '#ffa040', 0.15)


@wonder('prehistoric', 'steppe', tod='arctic', horizon=0.52, ground='#c8bc98', people='none', clouds=0.3)
def hz_mezhyrich(cv):
    if ICON:
        cv.over('#e8eef2', band(0.84, 1.02) * 0.8)
        bone_hut(cv, 0.56, 0.90, 0.80, 0.66)
        return
    cv.over(vgrad('#d8d0b0', '#a8a080', 0.52, 1.0), band(0.52, 1.02))
    water(cv, blob([(XL, 0.56), (0.30, 0.55), (0.70, 0.57), (XR, 0.55), (XR, 0.60), (XL, 0.61)]), '#b8c8d4', '#8aa0b0', 0.55, 0.61, n=6, a=0.4)
    tufts(cv, cv.rng, XL, XR, 0.62, 1.0, 120, 0.03, '#c8b880')
    cv.over('#f2f4f6', blobm(0.5, 0.95, 0.9, 0.06, cv.rng, 0.2, 9) * 0.6)
    bone_hut(cv, -0.10, 0.70, 0.30, 0.20)
    bone_hut(cv, 0.52, 0.86, 0.64, 0.48)
    S(cv, ell(0.20, 0.84, 0.065, 0.05), '#ded0b0', bv=0.008, gl=0.3, sh=0.3)    # a mammoth skull painted with red ochre
    cv.over(OCHRE, (lines([((0.15 + 0.02 * k, 0.83), (0.16 + 0.02 * k, 0.85)) for k in range(5)], 0.004) + line([(0.15, 0.81), (0.25, 0.81)], 0.004)).clip(0, 1) * 0.9)
    D(cv, union(ell(0.18, 0.84, 0.012), ell(0.22, 0.84, 0.012)), '#3a2e22')
    for (x, b, s, i) in ((0.90, 0.92, 0.26, 0), (1.06, 0.90, 0.24, 1), (-0.18, 0.94, 0.26, 2)):   # people carrying bones
        P = fur(cv, x, b, s, d=-1 if x > 0.5 else 1, pose='shoulder', i=i)
        hx, hy = P['a1'][1]
        S(cv, line([(hx - s * 0.30, hy + s * 0.04), (hx + s * 0.28, hy - s * 0.06)], s * 0.05), '#e8dcc0', bv=0.004, gl=0.4, sh=0.2)


@wonder('prehistoric', 'night', tod='night', horizon=0.40, ground='#3a3028', people='none', clouds=0.1)
def hz_sungir(cv):
    if ICON:
        cv.fill(rgrad(0.55, 0.55, 0.70, '#8a3a24', '#2a120c', 1.0))
        tex(cv, band(-1, 2), 0.3, 30)
        for (r, n, rr) in ((0.32, 46, 0.018), (0.25, 36, 0.018), (0.18, 26, 0.017), (0.11, 16, 0.016)):
            es = [(0.56 + r * math.cos(t), 0.56 + r * math.sin(t) * 0.92, rr, rr * 0.9) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
            S(cv, ells(es), IVORY, bv=rr * 0.6, gl=0.7, sh=0.35, ol=0.5)
        return
    water(cv, band(0.40, 0.50), '#2a3448', '#141a26', 0.40, 0.50, n=10, a=0.2)
    cv.over(vgrad('#4a3a2e', '#1e1610', 0.50, 1.0), band(0.50, 1.02))
    lightpool(cv, 0.12, 0.70, 0.9, '#ff9a40', 0.4)
    campfire(cv, 0.12, 0.74, 0.05, glow=0.6)
    grave = ell(0.56, 0.82, 0.40, 0.12)
    cv.over('#8a3020', blur(grave, 0.02))                                         # the grave strewn with red ochre
    D(cv, ell(0.56, 0.82, 0.36, 0.10), '#6a2418', depth=-1)
    for (x0, x1, d_) in ((0.24, 0.54, 1), (0.58, 0.88, -1)):                     # two children head to head, clothes sewn with beads
        hx = x1 if d_ > 0 else x0
        bod = union(ell((x0 + x1) / 2, 0.82, (x1 - x0) / 2, 0.035), ell(hx, 0.82, 0.03, 0.03))
        S(cv, bod, '#5a3a28', bv=0.008, gl=0.2, sh=0.2)
        bead_rows(cv, bod, x0, x1, 0.79, 0.85, 0.0045)
    for (y, x0, x1) in ((0.765, 0.22, 0.90), (0.875, 0.24, 0.88)):               # long ivory spears beside them
        S(cv, line([(x0, y), (x1, y - 0.005)], 0.008), '#f2e8d0', bv=0.003, gl=0.5, sh=0.2)
    for (x, b, s, i, d_) in ((0.06, 0.70, 0.30, 0, 1), (0.30, 0.66, 0.26, 1, 1), (0.74, 0.66, 0.26, 2, -1), (0.96, 0.70, 0.30, 3, -1), (1.16, 0.74, 0.32, 4, -1),
                             (-0.12, 0.74, 0.30, 2, 1)):
        fur(cv, x, b, s, d=d_, pose='stand', i=i)
    cv.add('#ff9a40', blur(band(0.55, 1.0), 0.1) * 0.08)


@wonder('prehistoric', 'forest', tod='dawn', horizon=0.56, ground='#4a3a26', people='none', clouds=0.2)
def hz_shigir_idol(cv):
    if ICON:
        cv.over('#e8e4d8', blur(band(0.40, 0.72), 0.06) * 0.6)
        idol(cv, 0.56, 0.96, 0.86)
        return
    for i in range(16):
        x = XL + (XR - XL) * (i + 0.5) / 16
        larch(cv, x, 0.62 + 0.02 * math.sin(i * 2.3), 0.26 + 0.08 * ((i * 7) % 3) / 2, col='#8aa84a')
    cv.over('#f0ece4', blur(band(0.50, 0.68), 0.05) * 0.55)                     # the morning mist
    bog = band(0.66, 1.02)
    cv.over(vgrad('#5a4a2e', '#2a2014', 0.66, 1.0), bog)
    tufts(cv, cv.rng, XL, XR, 0.66, 1.0, 120, 0.03, '#8a8a4a')
    for (x, y, rx) in ((-0.10, 0.80, 0.14), (0.20, 0.90, 0.10), (0.86, 0.84, 0.16), (1.12, 0.94, 0.10)):
        water(cv, blobm(x, y, rx, rx * 0.25, cv.rng, 0.2, 8), '#a8b0b0', '#6a7a7a', y - 0.03, y + 0.03, n=2, a=0.3)
    idol(cv, 0.50, 0.88, 0.80)
    S(cv, ell(0.50, 0.89, 0.08, 0.02), '#4a3a24', bv=0.004, sh=0.2)
    for (x, d_, i) in ((0.34, 1, 0), (0.66, -1, 1)):                             # hunters laying offerings at its foot
        P = fur(cv, x, 0.94, 0.26, d=d_, pose='kneel', i=i, hat='hair')
    fish(cv, 0.44, 0.90, 0.05, col='#a8a898', d=1)
    basket(cv, 0.57, 0.91, 0.05, 0.035, heap='#a84a3a')
    figure(cv, 0.82, 0.95, 0.28, d=-1, pose='stand', coat=FURS[2][0], legs=FURS[2][1], skin=SKINS[3], hat='hood', hatc=FURS[2][2])


@wonder('prehistoric', 'desert', tod='day', horizon=0.62, ground='#d8a868', people='none', clouds=0.2)
def hz_cave_of_swimmers(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.75, '#e0a86a', '#9a5a30', 1.0))
        tex(cv, band(-1, 2), 0.3, 25)
        cv.over('#b87a48', lines([((XL, 0.30 + 0.22 * k), (XR, 0.33 + 0.22 * k)) for k in range(3)], 0.004) * 0.4)
        for (x, y, s, d_, k) in ((0.62, 0.36, 0.36, 1, 0.0), (0.40, 0.58, 0.38, -1, 0.1), (0.64, 0.80, 0.34, 1, -0.1)):
            swimmer(cv, x, y, s, col='#9a2a1a', d=d_, kick=k)
        return
    lake = blob([(XL, 0.62), (0.20, 0.60), (0.70, 0.62), (XR, 0.60), (XR, 0.72), (0.40, 0.74), (XL, 0.72)])
    cv.over(vgrad('#8ab858', '#5a9a3a', 0.56, 0.86), band(0.58, 0.90))            # the green Sahara beyond the shelter
    water(cv, blob([(0.10, 0.64), (0.40, 0.62), (0.80, 0.64), (0.90, 0.70), (0.40, 0.72), (0.12, 0.70)]), '#4a90c0', '#2a6a9a', 0.62, 0.72, n=8, a=0.4)
    tufts(cv, cv.rng, XL, XR, 0.66, 0.88, 80, 0.025, '#4a8a2a')
    for (x, h) in ((-0.12, 0.12), (0.94, 0.10), (1.14, 0.13)):
        acacia(cv, x, 0.66, h)
    del lake
    roof = poly([(XL, -0.02), (XR, -0.02), (XR, 0.30), (0.90, 0.46), (0.50, 0.52), (0.10, 0.48), (XL, 0.40)])     # the underside of the rock shelter
    S(cv, roof, vgrad('#d89a5a', '#8a4a24', 0.0, 0.52), bv=0.02, gl=0.15, sh=0.35, ol=0.4)
    tex(cv, roof, 0.35, 25)
    for (x, y, s, d_, k) in ((0.10, 0.14, 0.12, 1, 0.0), (0.26, 0.20, 0.11, 1, 0.1), (0.40, 0.13, 0.12, -1, 0.0), (0.54, 0.26, 0.10, 1, -0.1), (0.68, 0.16, 0.12, 1, 0.1),
                             (0.80, 0.30, 0.10, -1, 0.0), (0.22, 0.34, 0.10, 1, 0.0), (0.42, 0.38, 0.11, -1, 0.1)):
        swimmer(cv, x, y, s, col='#9a2a1a', d=d_, kick=k)
    g = lambda u, v: (-0.08 + u * 0.14, 0.12 + v * 0.14)                          # a giraffe in red ochre
    cv.over('#9a2a1a', union(blob([g(0, 0.8), g(0.5, 0.7), g(0.9, 0.85), g(0.8, 1.0), g(0.1, 1.0)]), line([g(0.85, 0.82), g(1.25, 0.1)], 0.012), ell(*g(1.32, 0.06), 0.018, 0.01),
                             lines([(g(u, 0.98), g(u, 1.6)) for u in (0.1, 0.25, 0.65, 0.8)], 0.008)) * 0.85)
    h_ = lambda u, v: (1.02 + u * 0.16, 0.12 + v * 0.10)                          # and a hippopotamus
    cv.over('#9a2a1a', union(ell(*h_(0.5, 0.5), 0.09, 0.045), ell(*h_(1.0, 0.45), 0.035, 0.03), lines([(h_(u, 0.8), h_(u, 1.2)) for u in (0.2, 0.4, 0.65, 0.8)], 0.01)) * 0.85)
    floor = blob([(XL, 0.86), (0.40, 0.84), (XR, 0.86), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#d8a868', '#9a6a3a', 0.84, 1.0), floor)
    rocks(cv, [(-0.10, 0.90, 0.05), (0.80, 0.92, 0.04), (1.10, 0.88, 0.06)], '#b07a48')


@wonder('prehistoric', 'river', tod='day', horizon=0.44, ground='#7a9a4a', people='none', clouds=0.4)
def hz_star_carr(cv):
    if ICON:
        water(cv, band(0.44, 1.02), '#8ab0c8', '#5a88a8', 0.44, 1.0, n=10, a=0.4)
        reeds(cv, XL, XR, 0.98, 0.10, 40, col='#7a8a4a')
        frontlet(cv, 0.56, 0.74, 0.48)
        return
    for x in np.linspace(XL, XR, 14):
        birch(cv, x, 0.46, 0.22 + 0.06 * math.sin(x * 9), w=0.012, leaf='#8ab84a')
    lake = band(0.46, 1.02)
    water(cv, lake, '#8ab0c8', '#4a7a9a', 0.46, 1.0, n=20, a=0.4)
    reeds(cv, XL, 0.20, 0.62, 0.10, 40, col='#7a8a4a')
    reeds(cv, 0.86, XR, 0.66, 0.12, 30, col='#7a8a4a')
    S(cv, poly([(XL, 0.56), (0.10, 0.54), (0.22, 0.62), (XL, 0.66)]), '#6a8a3a', bv=0.01, sh=0.2)
    S(cv, poly([(-0.10, 0.60), (0.20, 0.585), (0.62, 0.66), (0.62, 0.70), (0.18, 0.63), (-0.10, 0.64)]), vgrad('#a8865a', '#6a4a2a', 0.58, 0.70), bv=0.008, gl=0.3, sh=0.3)   # the timber platform
    cv.over('#4a3020', lines([((x, 0.58 + (x + 0.1) * 0.11), (x + 0.01, 0.64 + (x + 0.1) * 0.11)) for x in np.arange(-0.08, 0.62, 0.04)], 0.003) * 0.6)
    thin(cv, lines([((x, 0.63 + (x + 0.1) * 0.11), (x, 0.70 + (x + 0.1) * 0.11)) for x in (0.0, 0.2, 0.4, 0.58)], 0.008), '#3a2618')
    P = fur(cv, 0.56, 0.665, 0.24, d=1, pose='raise', i=1, hat='hair')          # wearing the antler headdress
    hx, hy = P['h']
    frontlet(cv, hx, hy - 0.012, 0.075)
    for (x, wl, L, d_) in ((0.80, 0.80, 0.26, -1), (0.30, 0.90, 0.30, 1), (1.06, 0.72, 0.20, -1)):   # hunters in dugouts with barbed spears
        dugout(cv, x, wl, L, d=d_, col='#5a3a22', people=2, tool='spear')


@wonder('prehistoric', 'snow', tod='dusk', horizon=0.48, people='none', clouds=0.1, national=True, sun=(0.80, 0.47, 0.03, '#ffb0a0'))
def hz_yana_site(cv):
    if ICON:
        cv.fill(rgrad(0.5, 0.5, 0.80, '#5a6a8a', '#1e2440', 1.0))
        foreshaft(cv, bez3((0.40, 0.90), (0.36, 0.62), (0.44, 0.38), (0.62, 0.20), n=20), 0.11, col='#4a3828')
        needle(cv, 0.84, 0.20, 0.62, 0.92, 0.05)
        return
    cv.over(vgrad('#2a2a58', '#e8a088', 0.0, 0.48), band(-1, 0.48) * 0.7)
    K.stars(cv, 25, region=lambda x, y: y < 0.25)
    riv = band(0.48, 0.60)
    cv.over(vgrad('#c8d8e8', '#9ab0c8', 0.48, 0.60), riv)
    cv.over('#7a90a8', lines([((XL + 1.5 * cv.rng.random(), 0.50 + 0.09 * cv.rng.random()), (XL + 1.5 * cv.rng.random(), 0.50 + 0.09 * cv.rng.random())) for _ in range(12)], 0.003) * riv * 0.5)
    terr = blob([(XL, 0.62), (0.40, 0.58), (XR, 0.62), (XR, 1.02), (XL, 1.02)])
    cv.over(vgrad('#e8ecf4', '#a8b0c8', 0.58, 1.0), terr)
    tex(cv, terr, 0.15, 40)
    for (x, b, w, h) in ((-0.12, 0.70, 0.16, 0.12), (0.12, 0.72, 0.20, 0.16), (0.90, 0.70, 0.18, 0.14), (1.12, 0.72, 0.14, 0.10)):
        hide_tent(cv, x, b, w, h, col='#8a6a4a', snow=0.45)
    lightpool(cv, 0.44, 0.84, 0.6, '#ff9a40', 0.4)
    campfire(cv, 0.44, 0.88, 0.04, glow=0.5)
    S(cv, rrect(0.20, 0.885, 0.38, 0.95, 0.02), vgrad('#7a5a3a', '#4a3424', 0.885, 0.95), bv=0.008, gl=0.3, sh=0.3)   # a log to sit on
    P = fur(cv, 0.30, 0.95, 0.30, d=1, pose='sit', i=0, hat='hood')               # sewing furs with a bone needle
    hx, hy = P['a1'][1]
    S(cv, ell(hx + 0.02, hy + 0.03, 0.07, 0.025), '#9a7a54', bv=0.006, gl=0.2, sh=0.2)
    thin(cv, line([(hx, hy - 0.03), (hx + 0.01, hy + 0.01)], 0.003), '#efe2c4')
    tusk = taper(bez3((0.56, 0.95), (0.70, 0.90), (0.88, 0.92), (0.96, 0.80), n=20), 0.035, 0.012)
    S(cv, tusk, vgrad('#fffaf0', '#c8b48a', 0.80, 0.95), bv=0.01, gl=0.6, sh=0.3)
    for (x0, x1) in ((0.64, 0.76), (0.70, 0.84), (0.78, 0.90)):                   # spears with horn foreshafts leaning on the tusk
        thin(cv, line([(x0, 0.97), (x1, 0.64)], 0.007), '#7a5a34')
        foreshaft(cv, [(x1, 0.64), (x1 + 0.02, 0.58)], 0.010, col='#3a2a1e')


@wonder('prehistoric', 'coast', tod='dusk', horizon=0.40, water='#5a6a70', people='none', clouds=0.5, national=True, sun=(0.82, 0.30, 0.03, '#ffd0a0'))
def hz_cantrer_gwaelod(cv):
    if ICON:
        cv.fill(vgrad('#5aa08a', '#0e3a34', 0.0, 1.0))
        for i in range(4):
            x = 0.25 + 0.18 * i
            cv.add('#d8fff0', blur(poly([(x - 0.02, 0.0), (x + 0.03, 0.0), (x + 0.12, 1.0), (x + 0.04, 1.0)]), 0.03) * 0.12)
        bell(cv, 0.56, 0.58, 0.58, col='#6a7a5a')
        cv.over('#4aa08a', blur(ell(0.56, 0.60, 0.26, 0.26), 0.05) * 0.15)
        for (x, y, r) in ((0.62, 0.22, 0.02), (0.66, 0.14, 0.015), (0.60, 0.08, 0.012)):
            cv.add('#e0fff0', ring(x, y, r, r, 0.004) * 0.6)
        cv.over('#4a3a28', band(0.88, 1.02) * 0.7)
        return
    rg = np.random.default_rng(1250)
    q = dict(ow=0.004)
    AIR = '#2f9296'
    line_y = 0.340 + 0.0065 * np.sin(XN * 13.0 + 0.6) + 0.0035 * np.sin(XN * 31.0 + 2.0)          # where the sea touches our eye
    # ============================================================ below: the drowned village
    yh, eye, f, z0 = 0.560, 1.75, 1.05, 3.3
    cv.fill(np.stack([np.interp(YN, [0.30, 0.42, 0.58, 1.0], [C(c)[j] for c in ('#7fd4c4', '#48b0ac', '#2f9296', '#0f4a58')]) for j in range(3)], -1).astype(np.float32))
    cv.add('#ffd9a0', np.clip(1 - np.hypot((XN - 0.80) / 0.60, (YN - 0.32) / 0.30), 0, 1) ** 1.6 * 0.30)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    road = lambda gz: 0.10 + 0.35 * np.sin(gz * 0.33 + 0.4)

    def hf(gx, gz):
        r = np.abs(gx - road(gz))
        return (0.10 * KS.step(0.62, 1.0, r) + 0.05 * KS.samp(t1, gx * 0.30, gz * 0.30) * KS.step(0.5, 1.4, r) + 0.010 * KS.samp(t2, gx * 0.8, gz * 0.8) + 0.55 * KS.step(3.5, 9.0, np.abs(gx)) * (1 + 0.35 * KS.samp(t0, gx * 0.12, gz * 0.12))).astype(np.float32)
    cam = G3(hf, yh, eye, f, 0.5, z0, 34.0, sun=(0.42, 0.88, 0.22), reach=1.6, steps=14, soft=0.3, ao=0.2)
    gx, gz = cam.gx, cam.gz
    r = np.abs(gx - road(gz))
    n1, n2 = KS.samp(t2, gx * 0.5, gz * 0.5), KS.samp(t3, gx * 1.7, gz * 1.7)
    d1, b, num, _, _ = g3_cells(gx, gz, 0.24, 5, 60, 60)
    R = np.random.default_rng(6).random(4096).astype(np.float32)
    cob = KS.lerp3('#7f8f88', '#c4ccb4', R[num % 4096]) * (0.45 + 0.55 * KS.step(0.0, 0.035, b))[..., None]
    sand = KS.lerp3('#8a9a78', '#d4cc9c', np.clip(0.5 + 0.22 * n1 + 0.10 * np.sin(gx * 9 + gz * 22 + 2.4 * KS.samp(t0, gx * 0.6, gz * 0.6)), 0, 1))
    weed = KS.step(0.4, 1.2, KS.samp(t1, gx * 0.45 + 0.2, gz * 0.45)) * KS.step(0.7, 1.1, r)
    alb = KS.lerp3(cob, sand, np.clip(KS.step(0.52, 0.66, r + 0.04 * n1) + 0.75 * KS.step(0.2, 1.1, KS.samp(t1, gx * 0.6, gz * 0.6)), 0, 1))
    alb = KS.lerp3(alb, '#4f8a4a', 0.65 * weed)
    caus = np.exp(-(KS.samp(KS.waves_tile(7, 41), gx / 3.2, gz / 3.2) / 0.16) ** 2) + 0.6 * np.exp(-(KS.samp(KS.waves_tile(13, 42), gx / 3.0 + 0.3, gz / 3.0) / 0.16) ** 2)
    col = cam.lit(alb, '#d8fff0', '#6fb8bc', 0.95, 0.72) + (caus * 0.20 * np.exp(-gz / 8.0))[..., None] * C('#e0ffe8')
    deepc = KS.lerp3(AIR, '#0f4a58', KS.step(0.62, 1.05, YN))
    cam.put(cv, KS.lerp3(col, deepc, np.clip(1 - np.exp(-((gz - 2.0) / 9.0) ** 1.15), 0, 0.97)))
    k_ = lambda z: float(np.clip(1 - math.exp(-(max(z - 2.0, 0.1) / 9.5) ** 1.15), 0, 0.95))
    P = cam.p
    GLOW = '#ffdf8a'
    things = [(19.0, 'c', (-3.6, -1.9, 19.0, 20.6, 1, 'z')), (17.5, 'c', (2.2, 4.0, 17.5, 19.0, -1, 'x')), (15.5, 'c', (-5.0, -3.0, 15.5, 17.0, 1, 'x')), (13.2, 'c', (2.6, 4.2, 13.2, 15.0, -1, 'z')), (12.4, 'c', (-3.7, -2.1, 12.4, 14.2, 1, 'z')), (11.6, 'c', (4.9, 6.8, 11.6, 13.0, -1, 'x')),
              (9.7, 'c', (-5.4, -3.5, 9.7, 11.2, 1, 'x')), (8.4, 'c', (2.05, 3.60, 8.4, 10.2, -1, 'z')), (7.1, 'c', (-3.30, -1.75, 7.1, 8.9, 1, 'z')), (6.0, 'c', (3.00, 4.95, 6.0, 7.4, -1, 'x')), (5.0, 'c', (-3.55, -1.95, 5.0, 6.5, 1, 'z'))]
    zt = 9.6                                                                           # the church stands at the end of the street

    def church():
        k = 0.34 * k_(zt)
        t_ = lambda c: mix(c, AIR, k)
        x0, x1, h = -0.72, 0.82, 3.42
        g3_cottage(cam, cv, 0.10, 2.05, zt + 0.55, zt + 4.2, -1, 'z', hw=1.05, hr=1.95, wall='#8f9a8c', roof='#5f726e', seed=40, air=AIR, k=k_(zt + 2.5) * 0.95, door=False, shade=(0.72, 0.70, 0.95))
        g3_cottage(cam, cv, -1.95, 0.0, zt + 0.55, zt + 4.2, 1, 'z', hw=1.05, hr=1.95, wall='#8f9a8c', roof='#5f726e', seed=41, air=AIR, k=k_(zt + 2.5) * 0.95, door=False, shade=(0.66, 0.70, 0.90))
        qf = [P(x0, 0, zt), P(x1, 0, zt), P(x1, h, zt), P(x0, h, zt)]
        m = poly(qf)
        cv.mul(blur(m, 0.014), 0.55)
        s, t = g3_uv(qf)
        tn, jt = g3_stones(s * 8, t * 19, 77, 0.8, 1.5)
        X0_, X1_ = qf[0][0], qf[1][0]
        c = C(t_('#d4d2b0')) * (0.76 + 0.40 * tn)[..., None] * (0.55 + 0.45 * KS.step(0.03, 0.20, jt))[..., None] * (0.66 + 0.42 * np.clip(s, 0, 1))[..., None]
        c = KS.lerp3(c, t_('#3f7a50'), 0.60 * KS.step(0.30, 0.0, t + 0.08 * KS.samp(t2, s, t)))
        cv.over(np.clip(c, 0, 1).astype(np.float32), m)
        for a in (0.30, 0.590, 0.965):                                                  # string courses, battlements
            A, B = P(x0 - 0.05, a * h, zt), P(x1 + 0.05, a * h, zt)
            g3_s(cv, KP.tube([A, B], [0.0085, 0.0085]), t_('#ccd0b8'), bv=0.002, sh=0.25, ol=0.3, ow=0.002)
        for i in range(5):
            a = x0 - 0.04 + (x1 - x0 + 0.08) * i / 4.6
            g3_s(cv, poly([P(a, h - 0.02, zt), P(a + 0.17, h - 0.02, zt), P(a + 0.17, h + 0.20, zt), P(a, h + 0.20, zt)]), t_('#b8bea6'), bv=0.002, sh=0.1, ol=0.35, ow=0.002)
        xm = 0.5 * (x0 + x1)
        arch = lambda w, b0, b1: [P(xm - w, b0, zt), P(xm + w, b0, zt)] + [P(xm + w * math.cos(a), b1 + 1.15 * w * math.sin(a), zt) for a in np.linspace(0, math.pi, 13)]
        g3_s(cv, poly(arch(0.27, 0.0, 0.62)), t_('#ccd0b8'), bv=0.002, sh=0.2, ol=0.35, ow=0.003)
        cv.over(t_('#0c2228'), poly(arch(0.20, 0.0, 0.62)))
        g3_s(cv, poly(arch(0.53, 2.06, 2.56)), t_('#d4d6bc'), bv=0.003, sh=0.25, ol=0.35, ow=0.003)
        op = poly(arch(0.45, 2.08, 2.54))                                               # the belfry
        cv.over(rgrad(P(xm, 2.45, zt)[0], P(xm, 2.45, zt)[1], 0.080, '#ffe08a', '#7a4410'), op)
        for zz in (1.12, 1.48):
            cv.over(t_('#0c2228'), rect(P(xm - 0.05, zz, zt)[0], P(xm, zz + 0.16, zt)[1], P(xm + 0.05, zz, zt)[0], P(xm, zz, zt)[1]))
        return op
    ops = []
    for z, what, a in sorted(things + [(zt, 'church', None)], key=lambda v: -v[0]):
        if what == 'c':
            cam.stand(cv, z, lambda: g3_cottage(cam, cv, *a[:5], a[5], seed=int(z * 10), air=AIR, k=0.86 * k_(z + 0.5), roof=('#a08c58', '#8a8a5a', '#98805a')[int(z * 10) % 3], shade=(0.80, 0.84, 1.12) if a[4] < 0 else (0.60, 0.80, 0.98)))
        else:
            cam.stand(cv, z, lambda: ops.append(church()))
    # ------------------------------------------------------------ the bell of the drowned church swings and glows; its sound runs through the water in rings
    bx, by = P(0.05, 2.90, zt)
    s, an = 0.112, math.radians(20)
    B = lambda a, b: (bx + (a * math.cos(an) + b * math.sin(an)) * s, by + (b * math.cos(an) - a * math.sin(an)) * s)
    dist = np.hypot(XN - bx, (YN - by - 0.05) * 1.05)
    cv.over('#ffc452', np.exp(-(dist / 0.090) ** 2) * 0.42)
    cv.add('#ffc860', np.exp(-(dist / 0.20) ** 1.4) * 0.26)
    for i, rr in enumerate((0.115, 0.172, 0.236, 0.306, 0.382)):
        cv.add('#fff0b8', np.exp(-((dist - rr) / (0.0042 + 0.0008 * i)) ** 2) * (0.44 - 0.075 * i) * KS.step(0.345, 0.40, YN))
    g3_s(cv, KP.tube([B(-0.42, 0.0), B(0.42, 0.0)], [0.10 * s, 0.10 * s]), '#5a3a22', bv=0.004, sh=0.2, **q)
    g3_s(cv, ell(*B(0.06, 0.98), 0.075 * s), '#8a5a20', bv=0.004, sh=0.1, **q)
    bl = KP.curve_m([B(-0.13, 0.06), B(0.13, 0.06), B(0.24, 0.22), B(0.27, 0.48), B(0.34, 0.74), B(0.46, 0.88), B(0.0, 0.93), B(-0.46, 0.88), B(-0.34, 0.74), B(-0.27, 0.48), B(-0.24, 0.22)], 6)
    g3_s(cv, bl, hgrad('#fff4b8', '#d08a24', bx - 0.3 * s, bx + 0.6 * s), bv=0.012, sh=0.25, gl=0.8, **q)
    for t in (0.24, 0.70, 0.82):
        w = 0.24 + 0.22 * t ** 2.2
        cv.mul(KP.tube([B(-w, t), B(0, t + 0.035), B(w, t)], [0.018 * s, 0.026 * s, 0.018 * s], bend=0.3) * bl, 0.35)
    # ------------------------------------------------------------ light falls from above in shafts
    for i, (x, w, a) in enumerate(((0.98, 0.10, 0.30), (0.78, 0.06, 0.24), (0.60, 0.07, 0.17), (0.36, 0.05, 0.13), (0.14, 0.07, 0.10), (1.16, 0.05, 0.22))):
        m = poly([(x - 0.3 * w, 0.30), (x + 0.5 * w, 0.30), (x - 0.30 + 1.7 * w, 1.02), (x - 0.42 - 0.6 * w, 1.02)])
        cv.add('#d4fff0', blur(m, 0.020) * a * np.clip(1.15 - 1.15 * (YN - 0.30) / 0.62, 0, 1))
    # ------------------------------------------------------------ kelp in the gardens and on the walls
    def kelp(x, base, h, n, col, sd_):
        r3 = np.random.default_rng(sd_)
        for j in range(n):
            a = r3.random() - 0.5
            X = [x + a * 0.30 * h + 0.10 * h * math.sin(3.2 * t + 6 * r3.random() * 0 + j) * t + 0.10 * h * t for t in np.linspace(0, 1, 7)]
            Y = [base - h * (0.62 + 0.38 * r3.random()) * t for t in np.linspace(0, 1, 7)]
            g3_s(cv, KP.tube(list(zip(X, Y)), [w * h for w in (0.020, 0.050, 0.062, 0.058, 0.050, 0.036, 0.008)], bend=0.25), mix(col, '#c4c45a', 0.35 * r3.random()), bv=0.004, sh=0.15, ol=0.35, ow=0.003)
    for (x, z, h, n) in ((1.55, 8.2, 0.9, 5), (-1.55, 6.9, 0.8, 5), (-1.62, 9.3, 0.8, 4), (2.7, 5.8, 0.9, 6), (1.75, 11.0, 0.8, 4)):
        X, Y = P(x, 0.05, z)
        cam.stand(cv, z, lambda: kelp(X, Y, h * f / z, n, mix('#6f8a34', AIR, 0.7 * k_(z)), int(z * 10)))
    # ------------------------------------------------------------ fish between the roofs, a seal that has come to look
    r3 = np.random.default_rng(21)
    n = 150
    t = r3.random(n)
    x = 0.63 + 0.52 * t + 0.02 * r3.normal(size=n)
    y = 0.535 - 0.115 * np.sin(2.6 * t + 0.35) + 0.034 * r3.normal(size=n)
    a = -(-0.115 * 2.6 * np.cos(2.6 * t + 0.35)) / 0.52
    ln = 0.0125 + 0.0045 * r3.random(n)
    o = np.argsort(ln)
    x, y, a, ln = x[o], y[o], -a[o] * 0.8, ln[o]
    ca, sa = np.cos(a), np.sin(a)
    tone = r3.random((n, 1))
    KS.dabs(cv, x + 0.95 * ln * ca, y + 0.95 * ln * sa, ln * 0.34, ln * 0.30, a, C('#2f7078') * np.ones((n, 1)), 0.8)
    KS.dabs(cv, x, y, ln, ln * 0.30, a, C('#3f7f88') * (1 - tone) + C('#6fb0b0') * tone, 0.95)
    KS.dabs(cv, x + 0.10 * ln * -sa, y + 0.10 * ln * ca, ln * 0.75, ln * 0.13, a, C('#d8fff0') * np.ones((n, 1)), 0.85)
    for (x_, y_, s_, dd, c1, an_, bd) in ((0.300, 0.560, 0.100, 1, '#5f9aa0', 0.10, '#2f5a68'), (0.255, 0.610, 0.090, 1, '#5f9aa0', 0.05, '#2f5a68'), (0.180, 0.575, 0.085, 1, '#5f9aa0', 0.12, '#2f5a68'),
                                       (0.735, 0.725, 0.120, -1, '#c88a5a', -0.04, None), (0.865, 0.700, 0.095, -1, '#c88a5a', 0.03, None), (0.385, 0.780, 0.150, 1, '#8a9a6a', 0.03, '#5a6a44')):
        g3_fish(cv, x_, y_, s_, dd, c1, ang=an_, band_=bd)
    g3_seal(cv, 1.020, 0.560, 0.330, -1)
    # ------------------------------------------------------------ the drowned forest in front
    g3_stump(cv, -0.105, 0.985, 0.310, '#5f4e3a', 1)
    g3_stump(cv, 1.090, 0.990, 0.270, '#5a4a38', 2)
    g3_stump(cv, 0.225, 1.000, 0.150, '#54473a', 3, 0.05)
    g3_stump(cv, 0.800, 1.005, 0.140, '#54473a', 5, 0.05)
    kelp(0.985, 1.02, 0.36, 5, '#7a8f38', 91)
    kelp(-0.215, 1.02, 0.44, 5, '#7a8f38', 92)
    for (x_, y_, s_, c1) in ((0.335, 0.955, 0.030, '#e8783a'), (0.655, 0.965, 0.026, '#d8583a')):      # starfish on the sand
        g3_s(cv, union(*[KP.tube([(x_, y_), (x_ + s_ * math.cos(j * 1.2566 + 0.3), y_ + 0.55 * s_ * math.sin(j * 1.2566 + 0.3))], [0.62 * s_, 0.20 * s_]) for j in range(5)]), c1, bv=0.006, sh=0.35, **q)
    for j in range(60):
        x_, y_ = XMIN + 1.5 * r3.random(), 0.36 + 0.60 * r3.random()
        cv.add('#e8fff4', blur(ell(x_, y_, 0.0014 + 0.0016 * r3.random()), 0.0008) * 0.5)
    for (x0_, y0_, n_) in ((0.862, 0.505, 6), (0.415, 0.745, 4)):                       # bubbles
        for j in range(n_):
            rr = 0.0045 + 0.0035 * r3.random()
            X, Y = x0_ + 0.012 * (r3.random() - 0.5), y0_ - 0.026 * j
            cv.add('#e8fff8', ring(X, Y, rr, rr, 0.0018) * 0.75)
            cv.add('#ffffff', ell(X - 0.3 * rr, Y - 0.3 * rr, 0.28 * rr) * 0.9)
    under = np.clip(cv.img, 0, 1).copy()
    # ============================================================ above: sunset over the bay, the old wall, the tower of the keeper of the gates
    hz_ = 0.268
    sx = 0.800
    KS.free_sky(cv, '#33427c', '#ffb468', '#ffd2a4', horizon=hz_, clouds=0.80, sun=(sx, hz_ - 0.030, 0.026, '#fff0b8'), glow_=0.42, shade='#a8607a')
    KS.hills(cv, hz_ - 0.016, '#7a5a80', 0.030, 5)
    KS.hills(cv, hz_ - 0.004, '#5f4a70', 0.014, 9)
    t_ = np.clip((YN - hz_) / 0.075, 0, 1)
    sea = KS.lerp3('#f0a46c', '#3a5a86', t_ ** 0.7)
    w_ = KS.samp(KS.waves_tile(13, 42), XN * 1.6 / (0.10 + t_), 1.2 / (0.10 + t_))
    sea = sea * (1 + 0.16 * w_ * np.clip(t_ * 3, 0, 1))[..., None]
    sea = sea + (np.exp(-((XN - sx) / (0.018 + 0.10 * t_)) ** 2) * np.clip(0.75 + 0.6 * w_, 0, 1.6) * 0.75)[..., None] * C('#ffd890')
    cv.over(np.clip(sea, 0, 1).astype(np.float32), band(hz_, 1.0))
    # the wall: great blocks, broken where the sea came in
    wl = 0.3405
    crest = [(-0.30, 0.232), (0.10, 0.240), (0.255, 0.246), (0.300, 0.262), (0.322, 0.300), (0.345, 0.345)]
    wall = poly([(-0.30, 0.40)] + crest + [(0.345, 0.40)])
    far = poly([(0.452, 0.345), (0.468, 0.300), (0.490, 0.292), (0.505, 0.276), (0.640, 0.272), (0.700, 0.2705), (0.700, 0.2850), (0.60, 0.300), (0.50, 0.345)])
    for m, u, v, c0, c1, sd_ in ((far, 0.034, 0.013, '#5a4458', '#a4808a', 3), (wall, 0.060, 0.026, '#5f4a56', '#c49a8a', 4)):
        tn, jt = g3_stones(XN / u, (YN + 0.018 * XN) / v, sd_, 0.8, 1.6)
        c = KS.lerp3(c0, c1, np.clip(0.10 + 0.55 * tn + 0.65 * (XN + 0.25) * (m is wall), 0, 1)) * (0.52 + 0.48 * KS.step(0.03, 0.18, jt))[..., None]
        cv.over(np.clip(c, 0, 1).astype(np.float32), m)
    cv.add('#ffc890', KP.tube([(p[0], p[1] + 0.002) for p in crest[:-1]], [0.0045] * 5) * 0.8)
    for (x_, y_, s_) in ((0.372, 0.338, 0.022), (0.405, 0.342, 0.016), (0.430, 0.337, 0.020)):
        g3_s(cv, KP.curve_m([(x_ - s_, y_ + 0.01), (x_ - 0.8 * s_, y_ - 0.55 * s_), (x_ + 0.1 * s_, y_ - 0.9 * s_), (x_ + 0.9 * s_, y_ - 0.4 * s_), (x_ + s_, y_ + 0.01)], 4), '#8a6470', bv=0.004, sh=0.1, **q)
    for i in range(3):                                                                 # the sluice gates stand open, nobody closed them
        x_ = -0.165 + 0.055 * i
        cv.over('#2a2234', rect(x_ - 0.017, 0.285, x_ + 0.017, 0.40))
        cv.over(vgrad('#7aa4b8', '#e4f4f4', 0.306, 0.345), rect(x_ - 0.014, 0.308, x_ + 0.014, 0.40))              # the sea comes in
        for g in (-0.008, 0.002, 0.009):
            cv.over('#ffffff', KP.tube([(x_ + g, 0.310), (x_ + g, 0.345)], [0.0016, 0.0034]) * 0.7)
        g3_s(cv, rect(x_ - 0.018, 0.196, x_ + 0.018, 0.246), hgrad('#6a4a3a', '#c08a5a', x_ - 0.018, x_ + 0.018), bv=0.003, sh=0.2, **q)
        for g in (-0.024, 0.024):
            cv.over('#5a3c30', rect(x_ + g - 0.004, 0.180, x_ + g + 0.004, 0.300))
        cv.over('#7a5240', rect(x_ - 0.030, 0.178, x_ + 0.030, 0.188))
    tx, tb, tw, th = 0.105, 0.250, 0.060, 0.170                                          # the tower
    tm = poly([(tx - tw * 1.06, tb), (tx + tw * 1.06, tb), (tx + tw * 0.92, tb - th), (tx - tw * 0.92, tb - th)])
    u_ = np.arcsin(np.clip((XN - tx) / tw, -0.999, 0.999))
    tn, jt = g3_stones(u_ * 3.2, (YN - tb) / 0.0155, 9, 0.8, 1.5)
    c = KS.lerp3('#4a3a52', '#f0b088', np.clip(0.16 + 0.30 * tn + 0.60 * KS.step(-0.4, 1.3, u_), 0, 1)) * (0.60 + 0.40 * KS.step(0.03, 0.18, jt))[..., None]
    cv.over(np.clip(c, 0, 1).astype(np.float32), tm)
    g3_s(cv, rect(tx - tw * 1.06, tb - th - 0.010, tx + tw * 1.06, tb - th + 0.006), hgrad('#5a4658', '#f4bc94', tx - tw, tx + tw), bv=0.003, sh=0.3, **q)
    g3_s(cv, poly([(tx - tw * 1.22, tb - th - 0.006), (tx - 0.35 * tw, tb - th - 0.085), (tx - 0.10 * tw, tb - th - 0.070), (tx + 0.05 * tw, tb - th - 0.098), (tx + tw * 1.22, tb - th - 0.006)]), hgrad('#4a3a4e', '#d89070', tx - tw, tx + tw), bv=0.006, sh=0.2, **q)
    for (x_, y_, a, b_) in ((tx - 0.018, tb - 0.118, 0.010, 0.017), (tx + 0.024, tb - 0.060, 0.008, 0.014)):
        cv.over('#ffd878', union(rect(x_ - a, y_ - b_ * 0.5, x_ + a, y_ + b_), ell(x_, y_ - b_ * 0.5, a)))
        cv.add('#ffc860', blur(ell(x_, y_, 0.022), 0.014) * 0.6)
    # Seithenyn, the keeper, raises his cup at the window and has forgotten the tide
    cv.over('#5a2f2a', union(ell(tx - 0.019, tb - 0.121, 0.0052, 0.0060), KP.tube([(tx - 0.019, tb - 0.112), (tx - 0.019, tb - 0.101)], [0.011, 0.013]), KP.tube([(tx - 0.014, tb - 0.109), (tx - 0.006, tb - 0.118)], [0.004, 0.003])))
    cv.over('#c08a30', rect(tx - 0.0080, tb - 0.126, tx - 0.0035, tb - 0.118))
    for (x_, y_, s_, dd) in ((0.455, 0.100, 0.046, 1), (0.515, 0.128, 0.034, 1), (0.375, 0.150, 0.030, -1), (0.955, 0.090, 0.036, -1)):
        G = lambda a, b_: (x_ + dd * a * s_, y_ - b_ * s_)
        cv.over('#3a3450', union(KP.tube([G(-0.9, 0.05), G(-0.45, 0.32), G(0, 0)], [0.02 * s_, 0.10 * s_, 0.12 * s_]), KP.tube([G(0.9, 0.22), G(0.42, 0.36), G(0, 0)], [0.02 * s_, 0.10 * s_, 0.12 * s_]), KP.tube([G(-0.25, -0.03), G(0.28, 0.03)], [0.05 * s_, 0.13 * s_])))
    over_ = np.clip(cv.img, 0, 1).copy()
    # ============================================================ the two worlds meet: the skin of the water
    m = np.clip((YN - line_y) * U / 1.5 + 0.5, 0, 1)
    cv.img = (over_ * (1 - m[..., None]) + under * m[..., None]).astype(np.float32)
    dl = YN - line_y
    cv.mul(np.exp(-((dl - 0.013) / 0.0065) ** 2), 0.34)
    cv.add('#fff0d0', np.exp(-(dl / 0.0030) ** 2) * (0.55 + 0.35 * KS.samp(t1, XN * 0.8, XN * 0 + 0.3)))
    cv.add('#c8fff0', np.exp(-((dl - 0.0265) / 0.0040) ** 2) * np.clip(0.30 + 0.35 * KS.samp(t2, XN * 1.4, XN * 0 + 0.6), 0, 1))
    # ------------------------------------------------------------ a fisherman in his round boat has heard the bell
    X, Y = 0.560, 0.337
    u = 0.082
    hull = KP.curve_m([(X - u, Y - 0.30 * u), (X - 0.90 * u, Y + 0.10 * u), (X - 0.52 * u, Y + 0.40 * u), (X + 0.52 * u, Y + 0.40 * u), (X + 0.90 * u, Y + 0.10 * u), (X + u, Y - 0.30 * u), (X, Y - 0.20 * u)])
    cv.mul(blur(poly([(X - 0.8 * u, Y + 0.3 * u), (X + 0.8 * u, Y + 0.3 * u), (X + 0.4 * u - 0.05, Y + 0.18), (X - 0.9 * u - 0.05, Y + 0.18)]), 0.018) * m, 0.22)
    g3_s(cv, hull, hgrad('#4a342a', '#a06a44', X - u, X + u), bv=0.012, sh=0.15, **q)
    g3_s(cv, ell(X, Y - 0.30 * u, u, 0.17 * u), hgrad('#6a4a38', '#f0b080', X - u, X + u), bv=0.003, sh=0.1, **q)
    cv.over('#2a1c1a', ell(X, Y - 0.28 * u, 0.88 * u, 0.115 * u))
    s = 0.150
    fx, fb = X - 0.020, Y - 0.10 * u + 0.030
    J = {'h': (0.200, 0.640), 'n': (0.120, 0.570), 'p': (-0.02, 0.290), 'a1': [(0.055, 0.470), (0.190, 0.600)], 'a2': [(0.260, 0.420), (0.440, 0.320)], 'l1': [(0.15, 0.32), (0.15, 0.10)], 'l2': [(0.10, 0.31), (0.09, 0.10)]}
    keep = cv.img.copy()

    def cap():
        hx, hy = fx + 0.200 * s, fb - 0.640 * s
        KP.nape(cv, hx, hy, s, 1, '#4a3428')
        g3_s(cv, KP.curve_m([(hx - 0.085 * s, hy + 0.000 * s), (hx - 0.070 * s, hy - 0.085 * s), (hx + 0.010 * s, hy - 0.115 * s), (hx + 0.075 * s, hy - 0.062 * s), (hx + 0.070 * s, hy - 0.030 * s), (hx, hy - 0.040 * s)], 5), '#a8483a', bv=0.005, sh=0.15, **q)
    g3_fig(cv, fx, fb, s, 1, J, '#8a5a3a', legc='#4a4a52', armc='#8a5a3a', skin='#e8b490', feet='#2a2220', tw=0.24, mid=cap)
    front = KP.curve_m([(X - u, Y - 0.27 * u), (X - 0.90 * u, Y + 0.10 * u), (X - 0.52 * u, Y + 0.40 * u), (X + 0.52 * u, Y + 0.40 * u), (X + 0.90 * u, Y + 0.10 * u), (X + u, Y - 0.27 * u), (X + 0.6 * u, Y - 0.165 * u), (X, Y - 0.130 * u), (X - 0.6 * u, Y - 0.165 * u)])
    cv.over(keep, front)
    cv.over(hgrad('#6a4a38', '#f0b080', X - u, X + u), KP.tube([(X - u, Y - 0.27 * u), (X - 0.6 * u, Y - 0.160 * u), (X, Y - 0.125 * u), (X + 0.6 * u, Y - 0.160 * u), (X + u, Y - 0.27 * u)], [0.05 * u, 0.06 * u, 0.06 * u, 0.06 * u, 0.05 * u], bend=0.3))
    cv.over('#e8c890', KP.tube([(fx + 0.40 * s, fb - 0.36 * s), (X + 0.96 * u, Y - 0.50 * u), (X + 1.45 * u, Y - 0.10 * u)], [0.0034, 0.0032, 0.0046], bend=0.05))
    cv.add('#fff0d0', np.exp(-(dl / 0.0030) ** 2) * hull * 0.4)


def bear_skull(cv, cx, cy, s, d=1, col='#e8dcc0'):
    """A cave-bear skull in profile (s = skull length), facing d."""
    P = lambda u, v: (cx + d * u * s, cy + v * s)
    jaw = poly([P(-0.20, 0.16), P(0.40, 0.13), P(0.46, 0.19), P(0.0, 0.27), P(-0.26, 0.24)])
    S(cv, jaw, darken(col, 0.08), bv=s * 0.03, gl=0.3, sh=0.35, ol=0.55)
    m = union(ell(*P(-0.22, -0.04), s * 0.32, s * 0.21),
              poly([P(-0.05, -0.20), P(0.30, -0.14), P(0.50, -0.08), P(0.56, 0.0), P(0.50, 0.10), P(0.05, 0.13), P(-0.20, 0.14)]),
              taper([P(-0.52, 0.02), P(-0.38, -0.24), P(-0.05, -0.21)], s * 0.05, s * 0.03))
    S(cv, m, hgrad(lighten(col, 0.05), darken(col, 0.2), cx - s * 0.5, cx + s * 0.5), bv=s * 0.04, gl=0.5, sh=0.4, ol=0.6)
    D(cv, ell(*P(0.10, -0.05), s * 0.075, s * 0.065), '#2a2018', depth=-1)          # eye socket
    D(cv, ell(*P(0.50, -0.02), s * 0.035, s * 0.03), '#2a2018', depth=-1)           # nose opening
    cv.over(darken(col, 0.35), curve([P(-0.08, 0.04), P(0.12, 0.06), P(0.28, 0.02)], s * 0.015) * 0.6)   # cheek arch
    S(cv, union(poly([P(0.36, 0.08), P(0.42, 0.26), P(0.46, 0.08)]), poly([P(0.32, 0.14), P(0.36, 0.0), P(0.40, 0.14)])), '#f4ecd8', bv=s * 0.01, gl=0.5, sh=0.2, ol=0.4)
    cv.over(darken(col, 0.4), lines([(P(u, 0.11), P(u, 0.15)) for u in (0.04, 0.12, 0.20, 0.28)], s * 0.012) * 0.6)


def stone_block(cv, cx, base, w, h, col='#9a8a74'):
    m = blob([(cx - w / 2, base), (cx - w / 2 - w * 0.02, base - h * 0.7), (cx - w * 0.3, base - h), (cx + w * 0.35, base - h * 1.02), (cx + w / 2, base - h * 0.6), (cx + w / 2 + w * 0.02, base)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), base - h, base), bv=w * 0.06, gl=0.3, sh=0.4, ol=0.55)
    tex(cv, m, 0.3, 30)
    return m


def red_prints(cv, pts, s, col='#a8382a'):
    for (x, y, a) in pts:
        cv.over(col, hand_mask(x, y, s, a) * 0.85)


if __name__ == '__main__':
    run(__name__, ICONS, 'r13_fd', procs=4)
