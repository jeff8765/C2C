"""Round 12 "Worldwright" - batch KB, painter r12-art-a: World Wonders of water, Ancient to Medieval (10 ids, icon +
splash), and the helpers the other KB modules import (icons_r12_kb2 / kb3 / kb4 - keep these names importable).

    python icons_r12_kb1.py [ids] [--procs 4]                                 -> art/out/r12_kb1/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r12_kb1.py; Remove-Item Env:PAINT_MODE  -> the splashes

Shapes follow staging/KB/_work/model_flags_KB.tsv, factcheck_KB.md and art_notes_KB.md (reference sources).
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r11_wm import figure, crowd, table, smoke, palm_tree, tex          # noqa: F401
from icons_r8_world_b import cow                                              # noqa: F401
from icons_r11_pa import pylon, rockfx, dhow                                  # noqa: F401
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


def g3_willow(cv, x, base, h, seed=0, leaf='#86ae44', trunk='#6e543c', air=None, k=0.0, wide=1.0):
    """a weeping willow: leaning stem, a loose crown, long hanging strands"""
    rg = np.random.default_rng(6000 + seed)
    c = (lambda q: mix(q, air, k)) if air is not None else C
    cv.mul(blur(ell(x + 0.10 * h, base + 0.004 * h, 0.40 * h, 0.05 * h), 0.03 * h), 0.40 * (1 - k))
    w = 0.075 * h
    for pts, a in (([(x, base + 0.01 * h), (x + 0.03 * h, base - 0.28 * h), (x - 0.05 * h, base - 0.62 * h)], 1.0), ([(x + 0.02 * h, base - 0.22 * h), (x + 0.12 * h, base - 0.46 * h), (x + 0.20 * h, base - 0.66 * h)], 0.6), ([(x + 0.01 * h, base - 0.30 * h), (x - 0.12 * h, base - 0.50 * h), (x - 0.24 * h, base - 0.62 * h)], 0.5)):
        g3_s(cv, KP.tube(pts, [1.2 * w * a, 0.75 * w * a, 0.25 * w * a]), c(trunk), bv=0.25 * w, sh=0.1, ol=0.4, ow=0.003)
    leaf = C(leaf)
    g3_crown(cv, [(x + a * h * wide, base - b * h, r * h, z) for a, b, r, z in ((-0.24, 0.70, 0.13, 0.2), (0.22, 0.70, 0.13, 0.2), (0.0, 0.80, 0.17, 0.5), (-0.13, 0.80, 0.13, 0.6), (0.14, 0.78, 0.13, 0.6))], c(leaf * 0.86), 300 + seed, dark=0.45 * (1 - 0.7 * k), light=0.25 * (1 - 0.6 * k))
    n = 46 if h * U < 160 else (120 if h * U < 420 else 220)
    m = 11
    a = rg.random(n) * 2 - 1
    dep = rg.random(n)
    order = np.argsort(dep)
    a, dep = a[order], dep[order]
    x0 = x + wide * h * (0.36 * a + 0.02 * rg.random(n))
    y0 = base - h * (0.58 + 0.33 * np.sqrt(np.clip(1 - a * a * 0.95, 0, 1)) * (0.45 + 0.55 * rg.random(n)))
    ln = (base - h * (0.05 + 0.22 * rg.random(n)) - y0) * (0.55 + 0.45 * rg.random(n))
    t = (np.arange(m) + 0.5) / m
    X = x0[:, None] + wide * h * (0.17 * a[:, None] * np.sqrt(t)[None] + 0.030 * np.sin(3.0 * t[None] + 6 * dep[:, None]) + 0.05 * t[None] ** 2)
    Y = y0[:, None] + ln[:, None] * t[None]
    dx, dy = np.gradient(X, axis=1), np.gradient(Y, axis=1)
    lit = np.clip(0.62 - 0.42 * a[:, None] - 0.30 * t[None] + 0.35 * (dep[:, None] - 0.5) + 0.30 * (rg.random((n, m)) - 0.5), 0, 1)[..., None]
    col = leaf * 0.42 * (1 - lit) + np.clip(leaf * 1.28 + 0.06, 0, 1) * lit
    if air is not None:
        col = col * (1 - k) + C(air) * k
    KS.dabs(cv, X.ravel(), Y.ravel(), (ln[:, None] / m * 0.72 * np.ones((1, m))).ravel(), max(0.0070 * h, 0.0010), np.arctan2(dy, dx).ravel(), np.clip(col, 0, 1).reshape(-1, 3), 0.85)


def g3_porter(cv, x, base, s, d=1, coat='#8a6a48', skin='#b87a50', stride=0.0, load='#c89a5a', hat='#d8b870'):
    """a man with two baskets of earth on a shoulder pole"""
    F = lambda a, b: (x + d * a * s, base - b * s)
    q = dict(ol=0.45, ow=0.003)
    for a in (-0.52, 0.55):                                                            # the ropes and baskets
        for g in (-0.10, 0.10):
            cv.over('#5a432c', KP.tube([F(a, 0.70), F(a + g, 0.33)], [0.012 * s, 0.012 * s]))
        g3_s(cv, ell(*F(a, 0.335), 0.125 * s, 0.075 * s), load, bv=0.03 * s, sh=0.1, **q)
        g3_s(cv, KP.curve_m([F(a - 0.14, 0.33), F(a + 0.14, 0.33), F(a + 0.105, 0.15), F(a - 0.105, 0.15)], 4), '#a87c44', bv=0.02 * s, sh=0.25, **q)
        for j in (0.20, 0.26):
            cv.mul(KP.tube([F(a - 0.12, j), F(a, j - 0.012), F(a + 0.12, j)], [0.008 * s] * 3), 0.35)
    k = 0.10 + 0.05 * stride
    J = {'h': (0.05, 0.895), 'n': (0.01, 0.79), 'p': (-0.02, 0.48), 'a1': [(0.12, 0.62), (0.22, 0.72)], 'a2': [(-0.12, 0.66), (-0.22, 0.68)], 'l1': [(k + 0.02, 0.26), (k + 0.05, 0.02)], 'l2': [(-k + 0.01, 0.26), (-k - 0.09, 0.03)]}

    def pole():
        g3_s(cv, KP.tube([F(-0.56, 0.715), F(-0.25, 0.795), F(0.02, 0.815), F(0.28, 0.80), F(0.59, 0.715)], [0.022 * s, 0.030 * s, 0.034 * s, 0.030 * s, 0.022 * s]), '#d8a860', bv=0.008 * s, sh=0.2, **q)
        hx, hy = F(*J['h'])
        if hat:
            g3_s(cv, KP.curve_m([(hx - 0.155 * s, hy - 0.020 * s), (hx - 0.07 * s, hy - 0.085 * s), (hx, hy - 0.125 * s), (hx + 0.07 * s, hy - 0.085 * s), (hx + 0.155 * s, hy - 0.020 * s), (hx, hy + 0.008 * s)], 5), hat, bv=0.02 * s, sh=0.25, **q)
        else:
            KP.hair(cv, hx, hy, s, d, '#1c1410')
            g3_s(cv, ell(hx - 0.02 * d * s, hy - 0.115 * s, 0.036 * s), '#1c1410', bv=0.01 * s, sh=0.1, **q)
    g3_fig(cv, x, base, s, d, J, coat, legc='#d8ccb0', armc=coat, skin=skin, feet='#4a3524', tw=0.22, mid=pole)

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

L0, L1 = XMIN - 0.06, XMAX + 0.06          # full-width ends (icon: -0.06 .. 1.06)


# ===================================================================================== shared helpers
def ripples(cv, m, y0, y1, dens=30, a=0.35, L=0.05, col='#ffffff'):
    """Short bright strokes on a water area m, longer toward the viewer."""
    rng = cv.rng
    segs = []
    for _ in range(int(dens * (XMAX - XMIN))):
        x, y = randx(rng), y0 + (y1 - y0) * rng.random()
        ll = L * (0.4 + 0.9 * (y - y0) / max(1e-3, y1 - y0))
        segs.append(((x - ll / 2, y), (x + ll / 2, y)))
    if segs:
        cv.add(col, lines(segs, mw(0.006, 0.0022)) * m * a)


def water(cv, m, y0, y1, top='#8ac4e0', bot='#2a6a9a', rip=0.3, dens=30):
    cv.over(vgrad(top, bot, y0, y1), m)
    if rip:
        ripples(cv, m, y0, y1, dens, rip)


def earth(cv, m, col, amt=0.22, scale=16, solid=False, **kw):
    if solid:
        S(cv, m, col, **kw)
    else:
        cv.over(col, m)
    tex(cv, m, amt, scale)


def dilate_(m, r=0.006):
    return np.clip(blur(m, r) * 3.0, 0, 1)


def px_at(vx, vy, xb, y, yb=1.0):
    """x on the line from the vanishing point (vx, vy) through (xb, yb), at height y."""
    return vx + (xb - vx) * (y - vy) / (yb - vy)


def persp_ys(vy, n, y_near=1.04, k=0.55):
    """n+1 row lines from the horizon vy to y_near, spaced as equal steps on a ground plane."""
    return [vy + (y_near - vy) / (1.0 + k * (n - i)) for i in range(n + 1)]


def persp_grid(cv, vx, vy, xbs, ys, colf, yb=1.0):
    for i in range(len(xbs) - 1):
        for j in range(len(ys) - 1):
            ya, yc = ys[j], ys[j + 1]
            q = poly([(px_at(vx, vy, xbs[i], ya, yb), ya), (px_at(vx, vy, xbs[i + 1], ya, yb), ya),
                      (px_at(vx, vy, xbs[i + 1], yc, yb), yc), (px_at(vx, vy, xbs[i], yc, yb), yc)])
            c = colf(i, j)
            if c:
                cv.over(c, q)


def persp_band(vx, vy, xa, xb, y0, y1, yb=1.0):
    """Mask of a strip running to the vanishing point: bottom edge from xa to xb at yb, clipped to y0..y1."""
    return poly([(px_at(vx, vy, xa, y0, yb), y0), (px_at(vx, vy, xb, y0, yb), y0), (px_at(vx, vy, xb, y1, yb), y1),
                 (px_at(vx, vy, xa, y1, yb), y1)])


def poplar(cv, x, base, h, col='#4a7a3a'):
    thin(cv, line([(x, base), (x, base - h * 0.3)], mw(0.008, 0.003)), '#4a3a2a', sh=0.1)
    S(cv, ell(x, base - h * 0.62, h * 0.13, h * 0.38), vgrad(lighten(col, 0.15), darken(col, 0.2), base - h, base), bv=0.008, gl=0.15, sh=0.2, ol=0.4)


def round_tree(cv, x, base, h, col='#4a7a3a'):
    thin(cv, line([(x, base), (x, base - h * 0.45)], mw(0.008, 0.003)), '#4a3a2a', sh=0.1)
    S(cv, ell(x, base - h * 0.65, h * 0.32, h * 0.3), vgrad(lighten(col, 0.15), darken(col, 0.2), base - h, base), bv=0.01, gl=0.15, sh=0.2, ol=0.4)


def polder_mill(cv, x, base, h, ang=20, body='#77735f', cap='#3e2c1e', sail='#ece4cc', frame='#4a3220', lattice=True):
    """A Dutch octagonal polder mill: tapering thatched body on a brick foot, dark cap, four lattice sails."""
    bw0, bw1 = h * 0.34, h * 0.17
    top = base - h * 0.70
    m = poly([(x - bw0 / 2, base), (x - bw1 / 2, top), (x + bw1 / 2, top), (x + bw0 / 2, base)])
    S(cv, m, hgrad(lighten(body, 0.18), darken(body, 0.35), x - bw0 / 2, x + bw0 / 2), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(body, 0.35), lines([((x + k * bw0 / 2, base), (x + k * bw1 / 2, top)) for k in (-0.5, 0.0, 0.5)], mw(0.006, 0.0025)) * m * 0.5)
    S(cv, rect(x - bw0 / 2 - 0.004, base - h * 0.09, x + bw0 / 2 + 0.004, base), '#9a4a32', bv=0.004, gl=0.1, sh=0.25)
    D(cv, rect(x - bw0 * 0.1, base - h * 0.08, x + bw0 * 0.1, base), '#2a1e16', depth=-1)
    S(cv, union(ell(x, top, bw1 * 0.78, h * 0.07) * band(-9, top + 0.004), rect(x - bw1 * 0.6, top - 0.002, x + bw1 * 0.6, top + 0.01)), cap, bv=0.006, gl=0.3, sh=0.2)
    hx, hy = x, top - h * 0.015
    L = h * 0.60
    for k in range(4):
        a = math.radians(ang + 90 * k)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        P = lambda t, s_: (hx + ux * L * t + nx * h * s_, hy + uy * L * t + ny * h * s_)
        sm = poly([P(0.20, 0.0), P(1.0, 0.0), P(1.0, 0.12), P(0.20, 0.12)])
        S(cv, sm, sail, bv=0.003, gl=0.2, sh=0.25, ol=0.5)
        if lattice:
            segs = [(P(t, 0.0), P(t, 0.12)) for t in np.linspace(0.2, 1.0, 7)] + [(P(0.2, 0.06), P(1.0, 0.06)), (P(0.2, 0.12), P(1.0, 0.12))]
            cv.over(frame, lines(segs, mw(0.006, 0.0022)) * 0.75)
        thin(cv, line([P(-0.12, 0.0), P(1.02, 0.0)], mw(0.010, 0.004)), frame, sh=0.1)
    S(cv, ell(hx, hy, h * 0.03), '#2a1a10', bv=0.004, sh=0.1)


def church_tower(cv, x, base, h, w=None, wall='#9a4a32', spire='#3a4450'):
    w = w or h * 0.22
    top = base - h * 0.55
    S(cv, rect(x - w / 2, top, x + w / 2, base), hgrad(lighten(wall, 0.12), darken(wall, 0.3), x - w / 2, x + w / 2), bv=0.006, gl=0.15, sh=0.35)
    cv.over(darken(wall, 0.3), lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(top + 0.02, base, 0.02)], mw(0.004, 0.0015)) * rect(x - w / 2, top, x + w / 2, base) * 0.35)
    for yy in (top + h * 0.08, top + h * 0.26):
        D(cv, union(rect(x - w * 0.18, yy, x + w * 0.18, yy + h * 0.10), ell(x, yy, w * 0.18)), '#2a2420', depth=-1)
    S(cv, poly([(x - w * 0.58, top + 0.004), (x, base - h), (x + w * 0.58, top + 0.004)]), hgrad(lighten(spire, 0.2), darken(spire, 0.3), x - w / 2, x + w / 2), bv=0.006, gl=0.4, sh=0.25)
    thin(cv, line([(x, base - h), (x, base - h - h * 0.06)], mw(0.008, 0.003)), GOLD, sh=0)


def egypt_ship(cv, cx, wl, L, d=1, hull='#8a5a32', sail='#efe6cc', crew=True):
    """A Late-Period Egyptian sailing ship: long hull with curved ends, a broad square sail on two yards, steering oar."""
    f = lambda u: cx + d * u * L
    top = bez((f(-0.5), wl - L * 0.17), (f(-0.36), wl - L * 0.05), (f(-0.2), wl - L * 0.05), 8) + [(f(0.3), wl - L * 0.05)] + \
        bez((f(0.34), wl - L * 0.05), (f(0.46), wl - L * 0.05), (f(0.52), wl - L * 0.14), 8)
    bot = bez((f(0.42), wl + L * 0.0), (f(0.2), wl + L * 0.05), (f(-0.3), wl + L * 0.04), 8)
    S(cv, poly(top + bot), vgrad(lighten(hull, 0.15), darken(hull, 0.3), wl - L * 0.12, wl + L * 0.05), bv=0.008, gl=0.3, sh=0.2)
    D(cv, poly(top + [(f(0.30), wl - L * 0.03), (f(-0.3), wl - L * 0.03)]) * band(wl - L * 0.06, wl - L * 0.03), darken(hull, 0.25))
    thin(cv, line([(f(0.02), wl - L * 0.05), (f(0.02), wl - L * 0.62)], mw(0.012, 0.004)), '#5a3a1a', sh=0.15)
    sm = poly([(f(-0.27), wl - L * 0.58), (f(0.31), wl - L * 0.58), (f(0.29), wl - L * 0.20), (f(0.02), wl - L * 0.17), (f(-0.25), wl - L * 0.20)])
    S(cv, sm, vgrad(lighten(sail, 0.05), darken(sail, 0.12), wl - L * 0.58, wl - L * 0.17), bv=0.008, gl=0.25, sh=0.25, ol=0.45)
    cv.over(darken(sail, 0.2), lines([((f(u), wl - L * 0.58), (f(u), wl - L * 0.19)) for u in (-0.12, 0.02, 0.16)], mw(0.005, 0.002)) * sm * 0.6)
    for y in (wl - L * 0.59, wl - L * 0.19):
        thin(cv, line([(f(-0.30), y), (f(0.34), y)], mw(0.010, 0.0035)), '#6a4a2a', sh=0.1)
    thin(cv, line([(f(-0.40), wl - L * 0.16), (f(-0.52), wl + L * 0.07)], mw(0.012, 0.004)), '#6a4a2a', sh=0.1)
    S(cv, rect(min(f(-0.42), f(-0.30)), wl - L * 0.13, max(f(-0.42), f(-0.30)), wl - L * 0.05), '#c8a060', bv=0.004, sh=0.15)
    if crew and not ICON:
        for u in (-0.1, 0.12, 0.22):
            figure(cv, f(u), wl - L * 0.05, L * 0.11, d=d, coat='#efe6d0', hat='hair')


def aztec_temple(cv, cx, base, w, h, col='#d8cfc0'):
    """A stepped temple pyramid with a double stair and two shrines on top (the twin temple of Tenochtitlan)."""
    n = 4
    for i in range(n):
        ww = w * (1 - 0.18 * i)
        y1 = base - h * 0.75 * i / n
        y0 = base - h * 0.75 * (i + 1) / n
        S(cv, poly([(cx - ww / 2, y1), (cx - ww / 2 + w * 0.04, y0), (cx + ww / 2 - w * 0.04, y0), (cx + ww / 2, y1)]),
          vgrad(lighten(col, 0.1), darken(col, 0.15), y0, y1), bv=0.006, gl=0.15, sh=0.3)
    yt = base - h * 0.75
    for k in (-1, 1):
        sx = cx + k * w * 0.13
        st = poly([(sx - w * 0.07, base), (sx - w * 0.05, yt), (sx + w * 0.05, yt), (sx + w * 0.07, base)])
        S(cv, st, darken(col, 0.12), bv=0.004, gl=0.1, sh=0.1, ol=0.4)
        cv.over(darken(col, 0.4), lines([((sx - w * 0.07, y), (sx + w * 0.07, y)) for y in np.arange(yt + 0.012, base, 0.014)], mw(0.004, 0.0015)) * st * 0.5)
    for k, (wc, rc) in ((-1, ('#f0ece4', '#3a7ac8')), (1, ('#f0ece4', '#b8302a'))):
        sx = cx + k * w * 0.13
        S(cv, rect(sx - w * 0.09, yt - h * 0.2, sx + w * 0.09, yt), wc, bv=0.004, gl=0.2, sh=0.25)
        D(cv, rect(sx - w * 0.04, yt - h * 0.12, sx + w * 0.04, yt), '#2a1e16', depth=-1)
        S(cv, poly([(sx - w * 0.11, yt - h * 0.2), (sx - w * 0.07, yt - h * 0.34), (sx + w * 0.07, yt - h * 0.34), (sx + w * 0.11, yt - h * 0.2)]), rc, bv=0.004, gl=0.3, sh=0.2)


def saguaro(cv, x, base, h, col='#4a7a3a', arms=((-1, 0.42, 0.72), (1, 0.55, 0.82))):
    w = h * 0.12
    stem = [(x, base + 0.004), (x + 0.01 * h, base - h * 0.55), (x, base - h + w * 0.42)]
    parts = []
    for d, ya, yt in arms:                                               # the arms: out of the stem, then straight up
        ax = x + d * w * 1.55
        parts.append(([(x + d * w * 0.2, base - h * ya + w * 0.10), (x + d * w * 1.05, base - h * ya - w * 0.04), (ax, base - h * ya - w * 0.50), (ax + d * 0.05 * w, base - h * yt + w * 0.30)], [w * 0.62, w * 0.70, w * 0.76, w * 0.62]))
    parts.append((stem, [w * 0.86, w * 1.06, w * 0.84]))
    for pts, ws in parts:
        m = KP.tube(pts, ws)
        S(cv, m, col, bv=w * 0.34, gl=0.22, sh=0.35)
        if w * U < 5:
            continue
        for k in (-0.36, -0.18, 0.0, 0.18, 0.36):                        # pleats that run up the plant, spines on their edges
            q_ = [(a + k * b, c_) for (a, c_), b in zip(pts, ws)] if pts is stem else [(a + k * b * (1 if j > 1 else 0), c_ + k * b * (0 if j > 1 else 1) * (1 if pts[1][0] > pts[0][0] else -1)) for j, ((a, c_), b) in enumerate(zip(pts, ws))]
            t_ = KP.tube(q_, [w * 0.045] * len(q_))
            cv.over(darken(col, 0.50), t_ * m * 0.60)
            cv.over(lighten(col, 0.42), shift(t_, -0.055 * w, 0) * m * 0.42)
        if not ICON:
            sp_ = []
            for j in range(int(26 * h / 0.4)):
                t = (j * 0.618) % 1.0
                k = ((j * 0.37) % 1.0) - 0.5
                i_ = min(len(pts) - 2, int(t * (len(pts) - 1)))
                f_ = t * (len(pts) - 1) - i_
                px_, py_ = pts[i_][0] + (pts[i_ + 1][0] - pts[i_][0]) * f_ + k * w * 0.8, pts[i_][1] + (pts[i_ + 1][1] - pts[i_][1]) * f_
                sp_ += [((px_ - w * 0.07, py_ - w * 0.05), (px_ + w * 0.07, py_ + w * 0.05)), ((px_ - w * 0.07, py_ + w * 0.05), (px_ + w * 0.07, py_ - w * 0.05))]
            cv.over('#f0e8c0', lines(sp_, 0.0016) * m * 0.55)


def marble_block(cv, x0, y0, x1, y1, col='#f4f2ec'):
    S(cv, rect(x0, y0, x1, y1), hgrad(lighten(col, 0.03), darken(col, 0.18), x0, x1), bv=0.006, gl=0.35, sh=0.3, ol=0.5)
    D(cv, rect(x0, y0, x1, y0 + (y1 - y0) * 0.25), lighten(col, 0.05))


def volcano(cv, cx, base, w, h, col='#7a7a8a', snow='#f2f6fa'):
    us = np.linspace(-1, 1, 33)                                          # def volcano: a cone with hollow flanks, a notched crater, gullies, snow in the hollows
    r_ = np.random.default_rng(int(abs(cx) * 100) + 3)
    pts = [(cx + w / 2 * u, base - h * min(1.0, 1.06 * (1 - abs(u)) ** 1.45 / (0.86 ** 1.45)) + 0.004 * float(r_.normal())) for u in us]
    m = poly([(cx - w / 2, base)] + pts + [(cx + w / 2, base)])
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.05), base - h, base), m)
    KS.rock_face(cv, m, int(abs(cx) * 100) % 40, snow=base - h * 0.62, ribs=1.2)


# ===================================================================================== Ancient
@wonder('ancient', 'desert', tod='day', horizon=0.30, ground='#cfa86a', people='none')
def hz_bahr_yussef(cv):
    nile_g = '#5f8f3a'
    cv.over(nile_g, band(0.325, 0.42))
    water(cv, band(0.345, 0.395), 0.345, 0.395, '#9ad0e8', '#3a7aa8', rip=0.25)
    if not ICON:      # the lake of the Faiyum shining far off and the small mud-brick pyramid of Lahun
        water(cv, ell(1.10, 0.31, 0.22, 0.018), 0.29, 0.33, '#e0f0f8', '#8ac0d8', rip=0)
        _P_ = poly([(-0.20, 0.33), (-0.14, 0.27), (-0.08, 0.33)])
        S(cv, _P_, vgrad('#b89060', '#8a6a44', 0.27, 0.33), bv=0.004, gl=0.1, sh=0.2)
    basin = poly([(L0, 0.60), (0.20, 0.64), (0.50, 0.68), (0.80, 0.64), (L1, 0.60), (L1, 1.03), (L0, 1.03)])
    cv.over(vgrad('#7ab04a', '#4a8a2e', 0.6, 1.0), basin)
    cv.over('#3a6a26', lines([((x, 0.62), (x + 0.12, 1.03)) for x in np.arange(L0, L1, 0.09)], mw(0.006, 0.0025)) * basin * 0.35)
    cv.over('#8ab858', lines([((L0, y), (L1, y)) for y in (0.74, 0.83, 0.94)], mw(0.005, 0.002)) * basin * 0.4)
    path = bez((0.39, 0.48), (0.44, 0.64), (0.80, 0.86), 16)
    S(cv, taper(path, 0.16, 0.30), '#9a7a4a', bv=0.012, gl=0.1, sh=0.25, ol=0.4)
    cm = taper(path, 0.11, 0.24)
    water(cv, cm, 0.40, 0.90, '#9ad0e8', '#2a6a9a', rip=0.35)
    water(cv, ell(0.84, 0.92, 0.30, 0.07), 0.85, 0.99, '#d8f0fa', '#5aa0c8', rip=0.4)
    # the earthen dike and its mud-brick sluice across the canal mouth
    S(cv, rect(L0, 0.47, L1, 0.52), vgrad('#b8925a', '#8a6a3e', 0.47, 0.52), bv=0.008, gl=0.1, sh=0.3, ol=0.4)
    sl = rect(0.22, 0.43, 0.60, 0.545)
    S(cv, sl, vgrad('#c89a5e', '#8e6436', 0.43, 0.545), bv=0.008, gl=0.15, sh=0.4)
    cv.over('#6a4626', lines([((0.22, y), (0.60, y)) for y in np.arange(0.448, 0.545, 0.018)], mw(0.004, 0.0015)) * sl * 0.4)
    holes = union(*[union(rect(x - 0.028, 0.48, x + 0.028, 0.545), ell(x, 0.48, 0.028)) for x in (0.31, 0.41, 0.51)])
    D(cv, holes, '#3a2a1c', depth=-1)
    cv.over('#e8f6fc', holes * band(0.515, 0.545) * 0.9)
    cv.add('#ffffff', blur(rect(0.28, 0.545, 0.54, 0.575), 0.01) * 0.7)
    S(cv, rect(0.20, 0.415, 0.62, 0.435), '#d8aa6a', bv=0.004, gl=0.2, sh=0.2)
    for x, b, h in ((0.12, 0.70, 0.30), (0.70, 0.64, 0.26), (0.90, 0.70, 0.30)):
        palm_tree(cv, x, b, h, lean=0.04 if x > 0.5 else -0.04, col='#3f7f32')
    if not ICON:
        for x, b, h in ((-0.18, 0.72, 0.32), (-0.08, 0.66, 0.24), (1.10, 0.70, 0.30), (1.20, 0.64, 0.22)):
            palm_tree(cv, x, b, h, col='#3f7f32')
        for x, d, pose in ((-0.14, 1, 'work'), (-0.03, -1, 'carry'), (0.06, 1, 'work'), (1.04, -1, 'work'), (1.15, 1, 'carry')):
            P = figure(cv, x, 0.97, 0.15, d=d, pose=pose, coat='#efe6d0', legs='#a8744a', skin=SKINS[3], hat='hair')
            if pose == 'work':
                hx, hy = P['a1'][1]
                thin(cv, line([(hx, hy), (hx + d * 0.04, 0.97)], mw(0.01, 0.004)), '#6a4a2a', sh=0.1)
                S(cv, poly([(hx + d * 0.03, 0.965), (hx + d * 0.065, 0.955), (hx + d * 0.06, 0.975)]), '#8a8a8a', bv=0.002, sh=0.1)
            else:
                S(cv, ell(P['a1'][1][0], P['a1'][1][1] - 0.01, 0.03, 0.02), '#b8945a', bv=0.006, gl=0.2, sh=0.2)


def _corbel_arch(cx, base, w, h):
    """A pointed corbelled opening (stepped, as Jerwan's)."""
    pts = [(cx - w / 2, base), (cx - w / 2, base - h * 0.45)]
    for i in range(1, 5):
        t = i / 5.0
        pts += [(cx - w / 2 * (1 - t * 0.85) , base - h * (0.45 + 0.55 * t - 0.11)), (cx - w / 2 * (1 - t * 0.85), base - h * (0.45 + 0.55 * t))]
    pts.append((cx, base - h))
    return poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])


@wonder('ancient', 'country', tod='day', horizon=0.56, ground='#b0a070', people='none')
def hz_sennacheribs_canal(cv):
    lime = '#e6dcc4'
    K.hills(cv, 0.58, '#a89a70', 0.05)
    if not ICON:        # Nineveh's green gardens and walls on the far horizon
        cv.over('#6a9a48', ell(1.12, 0.56, 0.16, 0.03))
        S(cv, rect(0.98, 0.50, 1.26, 0.56), '#c8b48a', bv=0.004, gl=0.1, sh=0.15, ol=0.3)
        D(cv, union(*[rect(x, 0.485, x + 0.014, 0.50) for x in np.arange(0.985, 1.26, 0.03)]), '#c8b48a')
    # the valley: slopes down to the stream
    val = poly([(L0, 0.80), (0.30, 0.86), (0.50, 0.90), (0.70, 0.86), (L1, 0.80), (L1, 1.03), (L0, 1.03)])
    earth(cv, val, '#9a8456', 0.3, 12)
    if ICON:
        n = 3 if ICON else 5
        sp = 0.25 if ICON else 0.21
        xs = [0.5 + (i - (n - 1) / 2) * sp for i in range(n)]
        top, base = 0.44, 0.86
        body = rect(L0, top, L1, base)
        holes = union(*[_corbel_arch(x, base + 0.01, 0.16, 0.30) for x in xs])
        S(cv, sub(body, holes), vgrad(lighten(lime, 0.05), darken(lime, 0.18), top, base), bv=0.01, gl=0.15, sh=0.35)
        rockfx(cv, sub(body, holes), lime, 0.18, 22)
        bl = Z()
        for i, y in enumerate(np.arange(top + 0.035, base, 0.035)):
            bl = union(bl, lines([((L0, y), (L1, y))] + [((x, y - 0.035), (x, y)) for x in np.arange(L0 + (0.03 if i % 2 else 0.0), L1, 0.06)], mw(0.005, 0.002)))
        cv.over(darken(lime, 0.4), bl * sub(body, holes) * 0.35)
        # through the arches: the valley beyond, the stream, and the lit stone of the reveals
        cv.over(vgrad('#c8d4c0', '#8a7a56', base - 0.30, base), holes)
        water(cv, holes * band(0.79, 0.9), 0.79, 0.90, '#8ac0d8', '#2a5a7a', rip=0.2)
        cv.over('#b4a68a', sub(holes, shift(holes, 0.03, 0.0)))
        cv.over('#6a604c', sub(holes, shift(holes, 0.0, 0.03)) * 0.8)
        cv.over('#4a4030', blur(sub(dilate_(holes), holes), 0.004) * 0.7)
        # the paved top with its open channel, seen a little from above
        S(cv, rect(L0, top - 0.06, L1, top), vgrad('#f2ead6', '#d4c8aa', top - 0.06, top), bv=0.006, gl=0.2, sh=0.25)
        water(cv, rect(L0, top - 0.045, L1, top - 0.018), top - 0.045, top - 0.018, '#9ad4ee', '#3a8ab8', rip=0.5, dens=40)
        # the stream comes out toward us
        st = poly([(0.44, 0.88), (0.56, 0.88), (0.74, 1.03), (0.30, 1.03)])
        water(cv, st, 0.88, 1.0, '#8ac0d8', '#2a6a8a', rip=0.35)
    else:
        # art fix r12 (the splash was a flat wall across the whole frame): the aqueduct crosses the valley at a slant,
        # big and near on the left, small and far on the right; its arches shrink into the distance, the open channel
        # runs along its paved top, the stream passes under it and comes out toward us
        xa, xb, ta, tb, ba, bb = L0, 1.16, 0.30, 0.52, 0.96, 0.66
        T = lambda x: ta + (tb - ta) * (x - xa) / (xb - xa)
        B = lambda x: ba + (bb - ba) * (x - xa) / (xb - xa)
        st = poly([(0.52, 0.80), (0.66, 0.79), (0.84, 1.03), (0.30, 1.03)])
        water(cv, st, 0.79, 1.0, '#8ac0d8', '#2a6a8a', rip=0.35)
        body = poly([(xa, ta), (xb, tb), (xb, bb), (xa, ba)])
        holes, x = Z(), xa + 0.12
        while x < xb - 0.04:
            h = B(x) - T(x)
            holes = union(holes, _corbel_arch(x, B(x) + 0.01, h * 0.30, h * 0.52))
            x += h * 0.50
        wall = sub(body, holes)
        S(cv, wall, hgrad(lighten(lime, 0.06), darken(lime, 0.16), xa, xb), bv=0.01, gl=0.15, sh=0.35, ol=0.7)
        rockfx(cv, wall, lime, 0.18, 22)
        cv.over(darken(lime, 0.4), lines([((xa, ta + f * (ba - ta)), (xb, tb + f * (bb - tb))) for f in np.arange(0.06, 1.0, 0.06)], mw(0.005, 0.002)) * wall * 0.35)
        cv.over(vgrad('#c8d4c0', '#8a7a56', 0.45, 0.95), holes)                    # the valley seen through the arches
        water(cv, holes * band(0.74, 0.90) * (XN > 0.30) * (XN < 0.80), 0.74, 0.90, '#8ac0d8', '#2a5a7a', rip=0.2)
        cv.over('#b4a68a', sub(holes, shift(holes, 0.02, 0.0)))
        cv.over('#6a604c', sub(holes, shift(holes, 0.0, 0.02)) * 0.8)
        cv.over('#4a4030', blur(sub(dilate_(holes), holes), 0.004) * 0.7)
        topm = poly([(xa, ta - 0.08), (xb, tb - 0.022), (xb, tb), (xa, ta)])
        S(cv, topm, vgrad('#f2ead6', '#d4c8aa', ta - 0.08, tb), bv=0.006, gl=0.2, sh=0.25)
        ch = poly([(xa, ta - 0.062), (xb, tb - 0.017), (xb, tb - 0.007), (xa, ta - 0.022)])
        water(cv, ch, ta - 0.06, tb, '#9ad4ee', '#3a8ab8', rip=0.5, dens=40)
    if not ICON:
        # workers haul a block on a sledge with ropes
        marble_block(cv, 1.02, 0.89, 1.12, 0.95, lime)
        S(cv, rect(1.0, 0.95, 1.14, 0.965), '#6a4a2a', bv=0.003, sh=0.2)
        for i, x in enumerate((1.17, 1.21, 1.25)):
            P = figure(cv, x, 0.985, 0.14, d=1, pose='walk', coat=('#c8a878', '#a86a3a', '#d8c8a0')[i], legs='#7a5a3a', skin=SKINS[3], hat='hair')
        thin(cv, line([(1.13, 0.92), (1.27, 0.90)], mw(0.008, 0.003)), '#c8b080', sh=0.1)
        figure(cv, -0.20, 0.99, 0.15, d=1, pose='point', coat='#6a3a5a', legs='#4a3030', skin=SKINS[2], hat='turban', hatc='#e8dcc0')


@wonder('ancient', 'desert', tod='day', horizon=0.50, ground='#d6b27a', people='none')
def hz_marib_dam(cv):
    rockc = '#5a4a40'
    for sgn in (-1, 1):       # the dark rocky mountains closing the wadi
        x0 = 0.0 if sgn < 0 else 1.0
        pts = [(x0 + sgn * 0.0, 0.74), (x0 + sgn * 0.04, 0.42), (x0 + sgn * 0.12, 0.30), (x0 + sgn * 0.24, 0.38), (x0 + sgn * 0.34, 0.26),
               (x0 + sgn * 0.42, 0.40), (x0 + sgn * 0.6, 0.36), (x0 + sgn * 0.6, 0.80)]
        if sgn < 0:
            pts = [(0.10, 0.74), (0.08, 0.46), (0.02, 0.36), (-0.10, 0.30), (-0.22, 0.38), (-0.34, 0.26), (L0, 0.32), (L0, 0.80)]
        else:
            pts = [(0.90, 0.74), (0.92, 0.46), (0.98, 0.34), (1.10, 0.28), (1.22, 0.38), (1.30, 0.30), (L1, 0.30), (L1, 0.80)]
        m = poly(KS.crest(pts, 21 + sgn, rough=0.15, b=len(pts) - 2))
        S(cv, m, vgrad('#a08468', '#6a5040', 0.28, 0.75), bv=0.008, gl=0.05, sh=0.2, ol=0.35)
        KS.rock_wall(cv, m, '#947a62', 21 + sgn, size=mw(0.12, 0.080), tall=0.85, a=0.65, strata=1.0)
        KS.rock_face(cv, m, 21 + sgn, ribs=1.2)
    # the reservoir behind, the long earth wall
    water(cv, poly([(0.06, 0.48), (0.94, 0.48), (0.94, 0.53), (0.06, 0.53)]), 0.48, 0.53, '#9ac8d8', '#4a8aa8', rip=0.3)
    dam = poly([(0.04, 0.53), (0.96, 0.53), (0.98, 0.64), (0.02, 0.64)])
    earth(cv, dam, '#9a8466', 0.3, 18, solid=True, bv=0.01, gl=0.1, sh=0.3)
    cv.over('#6a5a46', lines([((x, 0.535), (x - 0.01, 0.635)) for x in np.arange(0.06, 0.96, 0.03)], mw(0.004, 0.0015)) * dam * 0.4)
    # the two dressed-stone sluice towers at its ends
    for x in (0.22, 0.78):
        tw = 0.16
        m = poly([(x - tw / 2, 0.70), (x - tw * 0.42, 0.34), (x + tw * 0.42, 0.34), (x + tw / 2, 0.70)])
        S(cv, m, hgrad('#e8c488', '#9a7444', x - tw / 2, x + tw / 2), bv=0.008, gl=0.2, sh=0.4)
        cv.over('#7a5a30', lines([((x - tw / 2, y), (x + tw / 2, y)) for y in np.arange(0.37, 0.70, 0.03)] +
                                 [((xx, y), (xx, y + 0.03)) for i, y in enumerate(np.arange(0.34, 0.70, 0.03)) for xx in np.arange(x - tw / 2 + (0.02 if i % 2 else 0.0), x + tw / 2, 0.04)],
                                 mw(0.005, 0.002)) * m * 0.4)
        D(cv, rect(x - 0.025, 0.60, x + 0.025, 0.70), '#2a2018', depth=-1)
        cv.add('#e8f6fc', rect(x - 0.022, 0.66, x + 0.022, 0.70) * 0.7)
    # channels carry the water out to fields and palms on both sides
    fld = poly([(L0, 0.74), (L1, 0.74), (L1, 1.03), (L0, 1.03)])
    cv.over(vgrad('#7aa84a', '#4a7a2e', 0.74, 1.0), fld)
    cv.over('#3a6a26', lines([((x, 0.74), (x + (x - 0.5) * 0.5, 1.03)) for x in np.arange(L0, L1, 0.08)], mw(0.005, 0.002)) * fld * 0.35)
    if not ICON:                                                                # gardens on both sides: rows of sorghum, vines and herbs, each plot a green of its own
        r_ = np.random.default_rng(77)
        for i in range(9):
            for j, (ya, yb) in enumerate(((0.752, 0.812), (0.824, 0.950))):
                f = lambda x, y: 0.5 + (x - 0.5) * (1 + (y - 0.74) * 1.7)
                a_, b_ = -0.34 + i * 0.187, -0.34 + i * 0.187 + 0.170
                pl = poly([(f(a_, ya), ya), (f(b_, ya), ya), (f(b_, yb), yb), (f(a_, yb), yb)])
                c = ('#86b04a', '#5f9440', '#b8b052', '#4f8a48')[int(r_.integers(4))]
                cv.over(c, pl * 0.80)
                rw = [((f(a_ + (b_ - a_) * t, ya), ya), (f(a_ + (b_ - a_) * t, yb), yb)) for t in np.linspace(0.06, 0.94, 9)]
                cv.over(darken(c, 0.45), lines(rw, 0.0050) * pl * 0.75)
                cv.over(lighten(c, 0.30), shift(lines(rw, 0.0040), -0.004, -0.002) * pl * np.clip(0.3 + 1.1 * noise(cv.rng, 70, 1), 0, 1) * 0.8)
    for x in (0.22, 0.78):
        ch = taper([(x, 0.70), (x + (0.06 if x < 0.5 else -0.06), 0.82), (x + (-0.10 if x < 0.5 else 0.10), 1.03)], 0.03, 0.07)
        S(cv, ch, '#a08a5a', bv=0.004, sh=0.15, ol=0.35)
        water(cv, taper([(x, 0.70), (x + (0.06 if x < 0.5 else -0.06), 0.82), (x + (-0.10 if x < 0.5 else 0.10), 1.03)], 0.018, 0.05), 0.7, 1.0, '#9ad0e8', '#3a7aa8', rip=0.3)
    for x, b, h in ((0.06, 0.92, 0.24), (0.46, 0.84, 0.18), (0.60, 0.88, 0.20), (0.95, 0.94, 0.24)):
        palm_tree(cv, x, b, h, col='#3f7f32')
    if not ICON:   # an incense caravan on the road
        S(cv, rect(L0, 0.96, L1, 0.99), '#c8a878', bv=0.004, gl=0.1, sh=0.15, ol=0.3)
        for i, x in enumerate((-0.22, -0.10, 1.02, 1.14)):
            camel(cv, x, 0.985, 0.12, d=1, col=('#c89658', '#b88648', '#d8a868', '#c89658')[i], legs='walk')
            S(cv, rect(x - 0.025, 0.89, x + 0.02, 0.915), '#a8603a', bv=0.004, gl=0.2, sh=0.2)
        for x in (-0.26, 0.98):
            figure(cv, x, 0.99, 0.12, d=1, pose='walk', coat='#e8dcc0', legs='#a87a4a', skin=SKINS[3], hat='turban', hatc='#f0e8d8')


# ===================================================================================== Classical
@wonder('classical', 'country', tod='day', horizon=0.30, ground='#8aa858', people='none')
def hz_zhengguo_canal(cv):
    rg = np.random.default_rng(246)
    yh, eye, f, z0, cx = (0.310, 1.75, 1.05, 1.75, 0.5) if not ICON else (0.265, 1.70, 1.00, 1.60, 0.46)
    KS.free_sky(cv, '#4a8ccc', '#f4e8cc', '#fffaf2', horizon=yh, clouds=0.62, glow_=0.22)
    KS.hills(cv, yh - 0.034, '#9db4c8', 0.040, 6)
    KS.hills(cv, yh - 0.012, '#a9bcc4', 0.018, 9)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    can, tone = g3_canopy()
    xc, dx = g3_spline([0.6, 1.8, 3.0, 4.4, 6.2, 8.6, 12.0, 17.0, 25.0, 40.0, 70.0], [0.18, -0.10, -0.42, -0.66, -0.42, 0.42, 1.35, 1.30, -0.9, -6.5, -20.0])
    zg = 5.1 if not ICON else 4.3
    xg = float(xc(np.float32([zg]))[0]) + 0.55
    x11, x17 = float(xc(np.float32([10.5]))[0]), float(xc(np.float32([16.0]))[0])
    chan = [[(xg - 0.15, zg + 0.36), (xg + 0.45, zg - 0.16), (xg + 1.05, zg - 0.50), (xg + 2.1, zg - 0.80), (4.6, 3.7)], [(xg + 1.00, zg - 0.48), (xg + 1.55, zg + 0.30), (xg + 2.35, zg + 1.6), (3.9, 9.0), (6.1, 14.0), (9.2, 22.0)], [(x11 + 0.45, 10.5), (x11 + 2.0, 11.6), (6.4, 16.0), (12.0, 26.0)],
            [(x17 + 0.45, 16.0), (x17 + 3.0, 18.5), (8.0, 27.0)]]

    def sd(gx, gz):
        g = dx(gz)
        return (gx - xc(gz)) / np.sqrt(1 + g * g)

    def ditch(gx, gz):
        return np.minimum.reduce([g3_way(gx, gz, c, 10)[0] * w for c, w in zip(chan, (1.0, 1.25, 0.8, 0.6))])

    def loess(gx, gz, d):
        """the yellow hills: a plateau eaten by gullies, its slopes cut into terraces"""
        l = np.maximum(-d - 1.02, 0)
        g1 = np.abs(KS.samp(t1, gx * 0.060 + 0.31, gz * 0.085 + 0.12))
        g2 = np.abs(KS.samp(t1, gx * 0.150 + 0.10, gz * 0.190 + 0.40))
        raw = 2.75 * (1 - np.exp(-l / 1.9)) * (0.86 + 0.20 * KS.samp(t0, gx * 0.07 + 0.2, gz * 0.07))
        raw = raw * (0.20 + 0.80 * KS.step(0.02, 0.62, g1)) * (0.74 + 0.26 * KS.step(0.0, 0.50, g2))
        q = raw / 0.235 + 0.55 * KS.samp(t0, gx * 0.22, gz * 0.22)
        i = np.floor(q)
        fr = q - i
        return 0.235 * (i + 0.16 * np.clip(fr / 0.5, 0, 1) + 0.84 * KS.step(0.48, 0.97, fr)) * KS.step(0.0, 0.30, l), fr, g1, l

    def hf(gx, gz):
        d = sd(gx, gz)
        q = ditch(gx, gz)
        hill = loess(gx, gz, d)[0]
        r = np.interp(d, [-1.05, -0.74, -0.62, -0.46, 0.46, 0.60, 0.72, 0.92, 1.18], [0.10, 0.12, 0.09, -0.12, -0.12, 0.09, 0.13, 0.12, -0.16]).astype(np.float32)
        plain = r + KS.step(1.1, 1.3, d) * (0.028 * KS.samp(t1, gx * 0.12, gz * 0.12) - 0.012 * np.clip(d, 0, 12))
        h = np.where(d < -1.0, hill + 0.10, plain) + 0.005 * KS.samp(t1, gx * 0.7, gz * 0.7) * (np.abs(d) > 0.5)
        return (h + (-0.215 - h) * KS.step(0.185, 0.125, q) * (d > 0.44) + 0.045 * np.exp(-((q - 0.215) / 0.045) ** 2) * (d > 1.0)).astype(np.float32)
    cam = G3(hf, yh, eye, f, cx, z0, 70.0, sun=(-0.36, 0.56, -0.75), reach=2.0, steps=20, soft=0.10, ao=0.22)
    gx, gz = cam.gx, cam.gz
    d, q = sd(gx, gz), ditch(gx, gz)
    hill, fr, g1, l = loess(gx, gz, d)
    n1, n2 = KS.samp(t2, gx * 0.5, gz * 0.5), KS.samp(t3, gx * 1.7, gz * 1.7)
    # ------------------------------------------------------------ yellow earth on the left, a patchwork of green on the right
    riser = KS.step(0.46, 0.58, fr) * KS.step(1.0, 0.94, fr)
    earth = KS.lerp3('#dcae5c', '#fbe2a0', np.clip(0.5 + 0.18 * n1 + 0.06 * n2 + 0.10 * KS.samp(t0, gx * 0.2, gz * 0.2), 0, 1))
    earth = KS.lerp3(earth, KS.lerp3('#d09a4c', '#f4cc80', np.clip(0.5 + 0.35 * KS.samp(t1, gx * 0.8, cam.h * 0.35), 0, 1)), 0.75 * riser)
    dry = KS.step(0.35, 1.0, KS.samp(t1, gx * 0.20 + 0.6, gz * 0.20)) * (1 - riser)
    earth = KS.lerp3(earth, '#b4b45c', 0.70 * dry)                                              # thin grass on the steps
    u_, v_ = gx * 0.93 + gz * 0.36, -gx * 0.36 + gz * 0.93
    tn, jt = g3_stones(u_ / 1.30, v_ / 0.86, 4, 0.9, 1.5)
    crop = np.array([C(c) for c in ('#5fa038', '#8fc848', '#3f8a3a', '#b8d45a', '#76b440', '#e0c04c', '#4f9a40', '#a4cc50', '#8a6a42', '#6aae3c')])[np.clip((tn * 10).astype(int), 0, 9)].astype(np.float32)
    along = np.where((tn * 37) % 1 > 0.5, u_, v_)
    crop = crop * (1 + 0.13 * np.sin(along * 62) * KS.step(9, 5, gz) + 0.07 * np.sin(along * 27) * KS.step(5, 9, gz) * KS.step(24, 14, gz) + 0.06 * n1)[..., None]
    crop = KS.lerp3(crop, '#48682c', 0.62 * KS.step(0.085, 0.035, jt) * KS.step(40, 14, gz))
    alb = np.where((d < -1.0)[..., None], earth, crop)
    bankc = KS.lerp3('#c89454', '#f0d094', np.clip(0.55 + 0.16 * n1 + 0.10 * n2, 0, 1))
    alb = KS.lerp3(alb, bankc, KS.step(-1.25, -1.0, d) * KS.step(1.16, 1.02, d))
    turf = KS.step(0.86, 1.0, d) * KS.step(1.30, 1.16, d)
    alb = KS.lerp3(alb, '#8fb04a', 0.8 * turf)
    alb = KS.lerp3(alb, bankc, KS.step(0.27, 0.20, q) * (d > 0.6) * 0.8)
    col = cam.lit(alb, '#fff0cc', '#c4cedc', 0.98, np.where(d < -0.45, 0.96, 0.72))
    air = KS.lerp3('#cfdde2', '#f6e8cc', np.clip(0.8 - 0.8 * XN, 0, 1))
    fog = np.clip(cam.fog(32.0, 1.3), 0, 0.88)
    main = ((np.abs(d) < 0.50) & (cam.h <= -0.1185 + 0.004)).astype(np.float32) * cam.land
    small = ((q < 0.135) & (d > 0.44) & (cam.h < -0.19)).astype(np.float32) * cam.land * (1 - main)
    cam.put(cv, KS.lerp3(KS.lerp3(col, air, fog), '#5f98a8', np.maximum(main, small)))
    hf0 = lambda x, z: float(cam.hf(np.float32([[x]]), np.float32([[z]]))[0, 0])
    X_ = lambda z, o: float(xc(np.float32([z]))[0]) + o
    k_ = lambda z: float(np.clip(1 - math.exp(-(z / 32.0) ** 1.3), 0, 0.88))
    HZ = '#dfe4d4'
    # ------------------------------------------------------------ villages and trees of the plain, willows along the bank
    r2 = np.random.default_rng(15)
    things = []
    if not ICON:
        for i in range(64):
            z = 8.5 + 26 * r2.random() ** 1.5
            x = X_(z, 1.6) + (0.80 * z / f + 0.5 - X_(z, 1.6)) * r2.random()
            things.append((z, x, 0.55 + 0.45 * r2.random(), 'tree'))
        for (cx_, cz_) in ((5.6, 12.2), (3.9, 17.5), (10.5, 19.0), (6.0, 25.0)):
            for i in range(5):
                things.append((cz_ + 1.6 * (r2.random() - 0.5), cx_ + 1.9 * (r2.random() - 0.5), 0.62 + 0.15 * r2.random(), 'house'))
        things += [(14.0, X_(14.0, 0.88), 1.35, 'willow'), (11.6, X_(11.6, 0.86), 1.45, 'willow'), (9.8, X_(9.8, 0.88), 1.50, 'willow'), (8.2, X_(8.2, 0.90), 1.45, 'willow'), (17.0, X_(17.0, 0.90), 1.35, 'willow'), (20.5, X_(20.5, 0.9), 1.3, 'willow')]
    else:
        things = [(9.0, X_(9, 0.9), 1.5, 'willow'), (6.4, X_(6.4, 0.85), 1.7, 'willow')]

    def house(X, Y, s, k):
        c = lambda q_: mix(q_, HZ, k)
        g3_s(cv, rect(X - 0.62 * s, Y - 0.42 * s, X + 0.62 * s, Y), hgrad(c('#f0dcb0'), c('#c09a68'), X - 0.6 * s, X + 0.6 * s), bv=0.002, sh=0.15, ol=0.25 * (1 - k), ow=0.002)
        cv.over(c('#4a3a2c'), rect(X - 0.10 * s, Y - 0.30 * s, X + 0.10 * s, Y))
        g3_s(cv, KP.curve_m([(X - 0.86 * s, Y - 0.36 * s), (X - 0.50 * s, Y - 0.78 * s), (X + 0.50 * s, Y - 0.78 * s), (X + 0.86 * s, Y - 0.36 * s), (X, Y - 0.44 * s)], 4), vgrad(c('#8a8478'), c('#5a564e'), Y - 0.8 * s, Y - 0.35 * s), bv=0.004, sh=0.15, ol=0.3 * (1 - k), ow=0.002)
    for i, (z, x, h, what) in enumerate(sorted(things, reverse=True)):
        X, Y = cam.p(x, hf0(x, z), z)
        s = h * f / z
        if what == 'tree':
            cam.stand(cv, z, lambda: g3_crown(cv, [(X + a * s, Y - b * s, r * s, w_) for a, b, r, w_ in ((0, 0.34, 0.33, 0.4), (-0.24, 0.22, 0.24, 0.2), (0.25, 0.24, 0.24, 0.6))], mix(('#4f8a3a', '#6a9a3c', '#3f7a3a')[i % 3], HZ, k_(z)), 500 + i, dark=0.5 * (1 - k_(z)), light=0.25))
        elif what == 'house':
            cam.stand(cv, z, lambda: house(X, Y, 0.62 * s, k_(z)))
        else:
            cam.stand(cv, z, lambda: g3_willow(cv, X, Y, s, seed=i, air=HZ, k=0.8 * k_(z)))
    # ------------------------------------------------------------ homes cut into the yellow earth
    if not ICON:
        for (px, py, s) in ((-0.165, 0.600, 0.034), (0.022, 0.462, 0.022)):
            cv.over('#f0cc8a', KP.curve_m([(px - 0.74 * s, py), (px - 0.74 * s, py - 0.7 * s), (px, py - 1.30 * s), (px + 0.74 * s, py - 0.7 * s), (px + 0.74 * s, py)], 4) * 0.8)
            cv.over('#4a2e1c', KP.curve_m([(px - 0.52 * s, py), (px - 0.52 * s, py - 0.6 * s), (px, py - 1.06 * s), (px + 0.52 * s, py - 0.6 * s), (px + 0.52 * s, py)], 4))
            cv.over('#a8643a', rect(px - 0.18 * s, py - 0.66 * s, px + 0.20 * s, py))
            cv.over('#e8d8a8', rect(px - 0.44 * s, py - 0.56 * s, px - 0.24 * s, py - 0.34 * s))
    # ------------------------------------------------------------ the gate across the side channel: stone piers, posts, a windlass, the board half raised
    P = lambda x, h, z: cam.p(x, h, z)
    GX, GZ, wx, wz = xg + 0.28, zg + 0.02, 0.62, 0.78

    def gate():
        G = lambda t, h, o=0.0: P(GX + t * wx + 0.78 * o, h, GZ + t * wz - 0.62 * o)
        for t in (0.34, -0.34):
            u = f / (GZ + t * wz)
            A, B, C1, D1 = G(t - 0.13, -0.20, 0.12), G(t + 0.13, -0.20, 0.12), G(t + 0.13, 0.24, 0.12), G(t - 0.13, 0.24, 0.12)
            E1, F1 = G(t + 0.13, 0.24, -0.16), G(t - 0.13, 0.24, -0.16)
            g3_s(cv, poly([A, B, C1, D1]), vgrad('#ead9b4', '#a08a68', D1[1], A[1]), bv=0.003, sh=0.3, ow=0.003)
            for h in (-0.06, 0.09):
                cv.mul(KP.tube([G(t - 0.13, h, 0.12), G(t + 0.13, h, 0.12)], [0.0028, 0.0028]), 0.4)
            cv.over('#f8ebca', poly([D1, C1, E1, F1]))
            X, Y = G(t, 0.24)
            g3_s(cv, poly([(X - 0.050 * u, Y), (X + 0.050 * u, Y), (X + 0.045 * u, Y - 0.72 * u), (X - 0.045 * u, Y - 0.72 * u)]), hgrad('#c88a50', '#74441f', X - 0.05 * u, X + 0.05 * u), bv=0.004, sh=0.3, ow=0.003)
        b0, b1 = 0.02, 0.44
        g3_s(cv, poly([G(-0.24, b0), G(0.24, b0), G(0.24, b1), G(-0.24, b1)]), vgrad('#b87c44', '#7a4a26', G(0, b1)[1], G(0, b0)[1]), bv=0.003, sh=0.35, ow=0.003)
        for t in (0.25, 0.5, 0.75):
            cv.mul(KP.tube([G(-0.24, b0 + t * (b1 - b0)), G(0.24, b0 + t * (b1 - b0))], [0.003, 0.003]), 0.45)
        cv.over('#e8cc98', KP.tube([G(-0.10, b1), G(-0.10, 0.88)], [0.0045, 0.0045]))
        cv.over('#e8cc98', KP.tube([G(0.10, b1), G(0.10, 0.88)], [0.0045, 0.0045]))
        g3_s(cv, KP.tube([G(-0.50, 0.90), G(0.50, 0.90)], [0.078 * f / GZ, 0.070 * f / GZ]), '#b4763e', bv=0.005, sh=0.3, ow=0.003)
        X, Y = G(-0.52, 0.90)
        r = 0.21 * f / GZ
        for t in range(3):
            a = t * math.pi / 3 + 0.35
            g3_s(cv, KP.tube([(X - r * math.cos(a) * 0.8, Y - r * math.sin(a)), (X + r * math.cos(a) * 0.8, Y + r * math.sin(a))], [0.008, 0.008]), '#e0a45c', bv=0.003, sh=0.25, ow=0.003)
        g3_s(cv, ell(X, Y, 0.28 * r), '#8a5630', bv=0.003, sh=0.2, ow=0.003)
    cam.stand(cv, zg - 0.35, gate)
    # ------------------------------------------------------------ people at work on the bank
    if not ICON:
        for (z, o, dd, cc, st) in ((9.4, -0.78, 1, '#7a6a58', 0), (8.2, -0.80, -1, '#a87848', 1), (7.1, -0.82, 1, '#5f7a7a', 1), (6.15, -0.80, 1, '#9a5a3a', 0), (5.25, -0.80, -1, '#7a6a58', 1), (4.35, -0.84, 1, '#5f6f8a', 0)):
            X, Y = P(X_(z, o), 0.11, z)
            cam.stand(cv, z, lambda: g3_porter(cv, X, Y, 0.41 * f / z, dd, cc, stride=st, hat='#e0c078' if st else None))
        for (z, o, dd, t) in ((6.75, -1.12, 1, 0.0), (5.75, -1.16, 1, 1.0)):                     # men who dig the slope
            x = X_(z, o)
            X, Y = P(x, 0.12, z)
            s = 0.41 * f / z
            J = {'h': (-0.12, 0.84), 'n': (-0.07, 0.74), 'p': (0.05, 0.46), 'a1': [(-0.22, 0.66 + 0.2 * t), (-0.34, 0.72 + 0.35 * t)], 'a2': [(-0.20, 0.60 + 0.2 * t), (-0.30, 0.62 + 0.35 * t)], 'l1': [(-0.06, 0.26), (-0.08, 0.02)], 'l2': [(0.14, 0.25), (0.20, 0.03)]}
            cam.stand(cv, z, lambda: (cv.over('#8a5a30', KP.tube([(X - 0.10 * s, Y - (0.50 + 0.3 * t) * s), (X - 0.60 * s, Y - (0.86 + 0.42 * t) * s)], [0.03 * s, 0.03 * s])),
                                      cv.over('#4a4a50', KP.tube([(X - 0.56 * s, Y - (0.98 + 0.42 * t) * s), (X - 0.70 * s, Y - (0.70 + 0.42 * t) * s)], [0.05 * s, 0.02 * s])),
                                      g3_fig(cv, X, Y, s, 1, J, '#c8a878', legc='#e0d4b8', skin='#b87a50', feet='#4a3524', tw=0.22, mid=lambda: KP.hair(cv, X - 0.12 * s, Y - 0.84 * s, s, -1, '#1c1410')), None)[-1])
    # ------------------------------------------------------------ the water
    deep = KS.lerp3('#2f7f94', '#68b0b0', np.clip(0.5 + 0.2 * KS.samp(t0, gx * 0.15, gz * 0.15), 0, 1))
    cam.water(cv, main, KS.lerp3(deep, air, 0.6 * fog), -0.12, amp=0.45, near=0.50, far=0.96, big=0.9, glint=0.12, gcol='#fff6dc')
    cam.water(cv, small, '#6fbccc', -0.215, amp=0.35, near=0.35, far=0.75, big=0.5, glint=0.25)
    wh = np.hypot(gx - (xg + 0.52), gz - (zg - 0.22))
    cv.over('#ffffff', small * KS.step(0.62, 0.05, wh) * np.clip(0.75 + 0.4 * KS.samp(t2, gx * 1.2, gz * 1.2), 0, 1))
    cv.mul(np.clip(blur(main, 0.002) - blur(main, 0.008), 0, 1) * main, 0.6)
    if ICON:
        g3_porter(cv, 0.72, 0.945, 0.40, -1, '#b8503a', hat='#f0d080')
        return
    # ------------------------------------------------------------ in front: the engineer from Han unrolls his plan before an officer of Qin
    mound = KP.curve_m([(0.46, 1.10), (0.56, 0.985), (0.70, 0.925), (0.90, 0.895), (1.12, 0.900), (1.40, 0.915), (1.42, 1.20), (0.46, 1.20)])
    cv.mul(blur(shift(mound, -0.012, -0.012), 0.02), 0.35)
    cv.over(KS.lerp3('#e8c07c', '#8f5f30', KS.step(0.89, 1.04, YN + 0.06 * (noise(rg, 9, 3) - 0.5))), mound)
    n = 260
    x, y = 0.52 + 0.80 * rg.random(n), 0.905 + 0.11 * rg.random(n)
    ok = mound[np.clip((y * U).astype(int), 0, H - 1), np.clip((X0 + x * U).astype(int), 0, W - 1)] > 0.5
    x, y = x[ok], np.sort(y[ok])
    KS.dabs(cv, x, y - 0.010, 0.012 + 0.008 * rg.random(len(x)), 0.0016, -math.pi / 2 + 0.9 * (rg.random(len(x)) - 0.5), KS.lerp3('#6f7a30', '#c8c060', rg.random((1, len(x))).astype(np.float32))[0], 0.8)
    s, by = 0.405, 0.960
    ex, ox = 0.795, 1.118
    for x in (ex, ox):
        cv.mul(blur(ell(x + 0.05, by, 0.12, 0.018), 0.010), 0.5)
    # the officer: lamellar armour over a red coat, topknot, sword; he strokes his beard and wonders
    O = lambda a, b: (ox - a * s, by - b * s)
    J = {'h': (0.035, 0.905), 'n': (0.0, 0.79), 'p': (-0.01, 0.50), 'a1': [(-0.05, 0.60), (0.13, 0.50)], 'a2': [(0.17, 0.62), (0.105, 0.825)], 'l1': [(0.05, 0.27), (0.045, 0.02)], 'l2': [(-0.07, 0.27), (-0.10, 0.03)]}
    q = dict(ow=0.004)
    g3_s(cv, KP.tube([O(0.16, 0.54), O(-0.10, 0.40), O(-0.36, 0.26)], [0.030 * s, 0.034 * s, 0.026 * s]), '#3a2a22', bv=0.004, sh=0.25, **q)

    def armour():
        sk = KP.robe_m([O(0.125, 0.55), O(-0.125, 0.55), O(-0.185, 0.245), O(0.180, 0.245)])
        g3_s(cv, sk, '#b8402e', bv=0.010, sh=0.25, **q)
        KP.drape(cv, sk, [O(0.125, 0.55), O(-0.125, 0.55), O(-0.185, 0.245), O(0.180, 0.245)])
        plate = KP.curve_m([O(0.10, 0.775), O(0.128, 0.66), O(0.115, 0.52), O(0.150, 0.385), O(0.0, 0.340), O(-0.155, 0.385), O(-0.120, 0.52), O(-0.128, 0.66), O(-0.10, 0.775), O(0.0, 0.745)], 5)
        g3_s(cv, plate, vgrad('#6a5a52', '#2e2624', O(0, 0.78)[1], O(0, 0.34)[1]), bv=0.012, sh=0.3, **q)
        for i in range(9):
            y_ = 0.735 - 0.044 * i
            for j in range(-4, 5):
                m = rrect(O(j * 0.036 + 0.016, 0)[0], O(0, y_)[1], O(j * 0.036 - 0.016, 0)[0], O(0, y_ - 0.040)[1], 0.0028) * plate
                cv.over(lighten('#5a4c46', 0.18 - 0.022 * i + 0.03 * j), m * 0.85)
                cv.add('#ffe8c8', np.clip(m - shift(m, 0.0014, 0.0016), 0, 1) * 0.22)
                cv.over('#e05a3a', ell(*O(j * 0.036, y_ - 0.013), 0.0021))
        g3_s(cv, KP.tube([O(0.122, 0.545), O(0.0, 0.530), O(-0.122, 0.545)], [0.036 * s] * 3), '#c89a4a', bv=0.004, sh=0.2, **q)
        g3_s(cv, KP.tube([O(0.085, 0.79), O(0.0, 0.745), O(-0.085, 0.79)], [0.050 * s] * 3), '#e8dcc4', bv=0.005, sh=0.2, **q)
        hx, hy = O(*J['h'])
        KP.hair(cv, hx, hy, s, -1, '#1a1412')
        g3_s(cv, ell(hx + 0.030 * s, hy - 0.118 * s, 0.040 * s, 0.046 * s), '#1a1412', bv=0.008, sh=0.2, **q)
        cv.over('#d8483a', KP.tube([(hx + 0.000 * s, hy - 0.078 * s), (hx + 0.060 * s, hy - 0.078 * s)], [0.016 * s, 0.016 * s]))
        cv.over('#d8483a', KP.tube([(hx + 0.055 * s, hy - 0.078 * s), (hx + 0.110 * s, hy - 0.050 * s), (hx + 0.120 * s, hy + 0.010 * s)], [0.016 * s, 0.020 * s, 0.010 * s]))
        g3_s(cv, KP.curve_m([(hx - 0.062 * s, hy + 0.052 * s), (hx - 0.020 * s, hy + 0.072 * s), (hx - 0.030 * s, hy + 0.125 * s), (hx - 0.060 * s, hy + 0.115 * s)], 4), '#1a1412', bv=0.003, sh=0.1, **q)
        cv.over('#1a1412', KP.tube([(hx - 0.072 * s, hy + 0.040 * s), (hx - 0.035 * s, hy + 0.036 * s)], [0.010 * s, 0.006 * s]))
    g3_fig(cv, ox, by, s, -1, J, '#b8402e', legc='#5a6a5a', armc='#b8402e', skin='#d8a078', feet='#221a16', tw=0.24, mid=armour)
    pad_ = KP.curve_m([O(0.075, 0.800), O(-0.060, 0.800), O(-0.115, 0.70), O(-0.100, 0.615), O(0.010, 0.600), O(0.060, 0.68)], 5)
    g3_s(cv, pad_, '#5e4e48', bv=0.012, sh=0.3, **q)
    for i in range(4):
        cv.mul(KP.tube([O(0.060 - 0.012 * i, 0.765 - 0.044 * i), O(-0.030, 0.755 - 0.046 * i), O(-0.110, 0.755 - 0.044 * i)], [0.004, 0.005, 0.004]) * pad_, 0.45)
        for j in range(4):
            cv.over('#e05a3a', ell(*O(0.030 - 0.036 * j, 0.742 - 0.045 * i), 0.0021) * pad_)
    g3_s(cv, KP.tube([O(0.115, 0.535), O(0.175, 0.565)], [0.045 * s, 0.040 * s]), '#c89a4a', bv=0.004, sh=0.2, **q)
    # the engineer: long pale robe with blue borders, wide sleeves, a scholar's cap, the silk plan of the canal between his hands
    E = lambda a, b: (ex + a * s, by - b * s)
    J = {'h': (0.045, 0.895), 'n': (0.01, 0.785), 'p': (-0.01, 0.50), 'a1': [(0.10, 0.60), (0.27, 0.615)], 'a2': [(0.22, 0.70), (0.485, 0.735)], 'l1': [(0.05, 0.26), (0.05, 0.02)], 'l2': [(-0.05, 0.26), (-0.08, 0.02)]}

    def plan():
        A, B, C1, D1 = E(0.235, 0.665), E(0.500, 0.780), E(0.510, 0.520), E(0.245, 0.400)
        m = poly([A, B, C1, D1])
        g3_s(cv, m, '#f6ecd0', bv=0.003, sh=0.35, **q)
        L = lambda a, b: (A[0] + a * (B[0] - A[0]) + b * (D1[0] - A[0]), A[1] + a * (B[1] - A[1]) + b * (D1[1] - A[1]))
        for a, b, c in ((0.20, 0.26, '#c89a50'), (0.38, 0.20, '#d8a858'), (0.56, 0.24, '#c89a50'), (0.76, 0.18, '#d8a858')):
            cv.over(c, poly([L(a - 0.12, b + 0.14), L(a, b - 0.10), L(a + 0.12, b + 0.14)]) * m)
        cv.over('#2f78b8', KP.tube([L(0.05, 0.46), L(0.26, 0.42), L(0.50, 0.50), L(0.74, 0.42), L(0.95, 0.46)], [0.0085] * 5, bend=0.3) * m)
        for a in (0.30, 0.52, 0.74):
            cv.over('#2f78b8', KP.tube([L(a, 0.46), L(a - 0.04, 0.86)], [0.004, 0.003]) * m)
            cv.over('#7ab04a', poly([L(a + 0.03, 0.60), L(a + 0.15, 0.60), L(a + 0.13, 0.80), L(a + 0.02, 0.80)]) * m * 0.9)
        for a_, b_ in ((A, D1), (B, C1)):
            v = (b_[0] - a_[0], b_[1] - a_[1])
            g3_s(cv, KP.tube([(a_[0] - 0.05 * v[0], a_[1] - 0.05 * v[1]), (b_[0] + 0.05 * v[0], b_[1] + 0.05 * v[1])], [0.030 * s, 0.030 * s]), '#8a5230', bv=0.004, sh=0.2, **q)

    def scholar(F):
        cv.over('#2f4a7c', KP.tube([F(0.055, 0.795), F(0.055, 0.70), F(-0.055, 0.565)], [0.032 * s] * 3))
        cv.over('#2f4a7c', KP.tube([F(-0.055, 0.795), F(0.02, 0.70)], [0.030 * s] * 2) * 0.9)
        g3_s(cv, KP.tube([F(-0.105, 0.545), F(0.0, 0.535), F(0.100, 0.550)], [0.042 * s] * 3), '#2f4a7c', bv=0.004, sh=0.2, **q)
        cv.over('#2f4a7c', KP.tube([F(-0.140, 0.040), F(0.0, 0.032), F(0.130, 0.040)], [0.030 * s] * 3))
        hx, hy = F(*J['h'])
        g3_s(cv, KP.curve_m([(hx - 0.070 * s, hy - 0.052 * s), (hx - 0.050 * s, hy - 0.135 * s), (hx + 0.030 * s, hy - 0.140 * s), (hx + 0.048 * s, hy - 0.070 * s)], 4), '#26262e', bv=0.006, sh=0.2, **q)
        cv.over('#26262e', KP.tube([(hx - 0.02 * s, hy - 0.05 * s), (hx + 0.006 * s, hy + 0.055 * s)], [0.007 * s, 0.006 * s]))
        cv.over('#2a1e16', KP.tube([(hx + 0.060 * s, hy + 0.074 * s), (hx + 0.066 * s, hy + 0.130 * s)], [0.022 * s, 0.006 * s]))
        plan()
    g3_robed(cv, ex, by, s, 1, J, '#e4ecf0', '#e4ecf0', '#dca880', hem=0.150, full=True, over=scholar, armc='#e4ecf0')
    slv = KP.curve_m([E(0.02, 0.735), E(0.10, 0.665), E(0.255, 0.645), E(0.262, 0.575), E(0.215, 0.430), E(0.120, 0.420), E(0.045, 0.520), E(-0.030, 0.620)], 5)       # the wide near sleeve
    g3_s(cv, slv, vgrad('#f4f8fa', '#a8b8c8', E(0, 0.74)[1], E(0, 0.42)[1]), bv=0.012, sh=0.3, **q)
    cv.over('#2f4a7c', KP.tube([E(0.258, 0.640), E(0.258, 0.575), E(0.212, 0.436)], [0.020 * s, 0.024 * s, 0.022 * s]))
    for pts in ([(0.10, 0.64), (0.14, 0.55), (0.13, 0.44)], [(0.18, 0.63), (0.205, 0.54), (0.19, 0.45)]):
        cv.mul(blur(KP.tube([E(*p) for p in pts], [0.004, 0.009, 0.004], bend=0.3), 0.002) * slv, 0.30)
    g3_s(cv, ell(*E(0.272, 0.612), 0.030 * s, 0.026 * s), '#dca880', bv=0.005, sh=0.15, **q)


@wonder('classical', 'desert', tod='noon', horizon=0.54, ground='#e0c088', people='none')
def hz_canal_of_the_pharaohs(cv):
    # the green Nile valley far to the left, the blue Red Sea far to the right
    cv.over('#5a9a3a', poly([(L0, 0.54), (0.18, 0.54), (0.06, 0.60), (L0, 0.62)]))
    water(cv, poly([(0.72, 0.535), (L1, 0.535), (L1, 0.60), (0.92, 0.58)]), 0.535, 0.60, '#4ab0d8', '#1a6aa8', rip=0.3)
    # banks and the straight canal across
    S(cv, rect(L0, 0.64, L1, 0.70), vgrad('#d8b878', '#b8945a', 0.64, 0.7), bv=0.006, gl=0.1, sh=0.2, ol=0.3)
    cm = rect(L0, 0.69, L1, 0.85)
    water(cv, cm, 0.69, 0.85, '#7ac0c8', '#2a7a98', rip=0.35)
    S(cv, rect(L0, 0.85, L1, 1.03), vgrad('#e8c890', '#c8a066', 0.85, 1.0), bv=0.008, gl=0.1, sh=0.2, ol=0.3)
    tex(cv, band(0.85, 1.03), 0.15, 14)
    egypt_ship(cv, 0.48, 0.78, 0.66, d=1)
    cv.over('#1a4a6a', blur(rect(0.18, 0.79, 0.80, 0.81), 0.01) * 0.25)
    # the stele of the canal on the near bank
    sx = 0.88
    S(cv, union(rect(sx - 0.05, 0.56, sx + 0.05, 0.92), ell(sx, 0.56, 0.05, 0.035) * band(-9, 0.565)), hgrad('#9a8a7a', '#5a4e44', sx - 0.05, sx + 0.05), bv=0.01, gl=0.25, sh=0.4)
    D(cv, ell(sx, 0.575, 0.03, 0.015), '#c8a84a')
    cv.over('#3a322a', lines([((sx - 0.035, y), (sx + 0.035, y)) for y in np.arange(0.62, 0.9, 0.025)], mw(0.004, 0.0015)) * 0.35)
    S(cv, rect(sx - 0.07, 0.90, sx + 0.07, 0.935), '#8a7a6a', bv=0.004, sh=0.3)
    palm_tree(cv, 0.10, 0.70, 0.28, lean=-0.03, col='#3f7f32')
    if not ICON:
        for x, b, h in ((-0.20, 0.68, 0.30), (-0.08, 0.66, 0.22), (1.10, 0.70, 0.26), (1.22, 0.67, 0.2)):
            palm_tree(cv, x, b, h, col='#3f7f32')
        egypt_ship(cv, -0.10, 0.76, 0.24, d=-1, crew=False)
        for x in (1.02, 1.08):
            figure(cv, x, 0.98, 0.14, d=-1, pose='walk', coat='#efe6d0', legs='#a8744a', skin=SKINS[3], hat='hair')


# ===================================================================================== Medieval
@wonder('medieval', 'desert', tod='day', horizon=0.46, ground='#c88a58', people='none')
def hz_hohokam_canals(cv):
    K.mountains(cv, 0.47, '#8a6a7a', n=5, height=0.14, snow=False)
    pl = band(0.46, 1.03)
    cv.over(vgrad('#d09868', '#b0703e', 0.46, 1.0), pl)
    tex(cv, pl, 0.18, 14)
    # green fields of maize on the right
    fld = poly([(0.48, 0.58), (L1, 0.56), (L1, 0.80), (0.62, 0.74)])
    cv.over('#5a8a34', fld)
    cv.over('#8ab84a', lines([((x, 0.56), (x + 0.06, 0.80)) for x in np.arange(0.48, L1, 0.03)], mw(0.008, 0.003)) * fld * 0.6)
    # the earthen canal sweeping from the river far left toward us
    path = bez((L0, 0.54), (0.30, 0.58), (0.62, 1.04), 18)
    S(cv, taper(path, 0.05, 0.24), '#8a5a34', bv=0.01, gl=0.1, sh=0.25, ol=0.4)
    water(cv, taper(path, 0.025, 0.15), 0.54, 1.0, '#8ad0ea', '#2a7aaa', rip=0.35)
    path2 = bez((0.40, 0.66), (0.60, 0.64), (L1, 0.66), 12)
    S(cv, taper(path2, 0.03, 0.05), '#8a5a34', bv=0.006, sh=0.2, ol=0.35)
    water(cv, taper(path2, 0.014, 0.025), 0.6, 0.7, '#8ad0ea', '#3a8aba', rip=0)
    saguaro(cv, 0.24, 0.90, 0.58)
    saguaro(cv, 0.84, 0.66, 0.20, arms=((1, 0.5, 0.8),))
    if not ICON:
        saguaro(cv, -0.16, 0.80, 0.34, arms=((-1, 0.5, 0.8), (1, 0.4, 0.66)))
        saguaro(cv, 1.18, 0.78, 0.30)
        # a village of low earth houses
        for x in (1.0, 1.08, 1.16):
            S(cv, union(rect(x - 0.035, 0.53, x + 0.035, 0.56), ell(x, 0.53, 0.035, 0.015) * band(-9, 0.532)), '#a8704a', bv=0.006, gl=0.1, sh=0.25)
        # people clearing a ditch with digging sticks and baskets
        for i, (x, pose, d) in enumerate(((0.42, 'work', -1), (0.56, 'carry', 1), (0.70, 'work', 1), (-0.04, 'work', 1))):
            y = 0.98 if x > 0.3 else 0.72
            P = figure(cv, x, y, 0.15 if x > 0.3 else 0.11, d=d, pose=pose, coat='#c8b48a', legs=SKINS[3], skin=SKINS[3], hat='hair', hatc='#1a1410')
            if pose == 'work':
                hx, hy = P['a1'][1]
                thin(cv, line([(hx, hy - 0.02), (hx + d * 0.03, y)], mw(0.008, 0.003)), '#6a4a2a', sh=0.1)
            else:
                S(cv, ell(P['a1'][1][0], P['a1'][1][1] - 0.012, 0.03, 0.02), '#c8a058', bv=0.006, gl=0.2, sh=0.2)


@wonder('medieval', 'sea', tod='day', horizon=0.52, water='#3a86c0', people='none')
def hz_dike_of_nezahualcoyotl(cv):
    volcano(cv, 0.20, 0.53, 0.40, 0.16)
    volcano(cv, 0.86, 0.53, 0.44, 0.20, col='#76788a')
    if not ICON:
        volcano(cv, -0.10, 0.53, 0.3, 0.09)
        volcano(cv, 1.16, 0.53, 0.28, 0.08)
    # the island city with its twin temple
    isl = ell(0.60, 0.60, 0.30, 0.04)
    cv.over('#8a9a6a', isl)
    for x in (0.38, 0.46, 0.74, 0.82):
        S(cv, rect(x - 0.03, 0.555, x + 0.03, 0.595), '#e8dcc8', bv=0.004, gl=0.1, sh=0.2, ol=0.35)
    aztec_temple(cv, 0.60, 0.60, 0.26, 0.24)
    # brackish water on the near side
    near = poly([(L0, 0.92), (L1, 0.66), (L1, 1.03), (L0, 1.03)])
    water(cv, near, 0.66, 1.0, '#5a8a7a', '#2a5a52', rip=0.35)
    # the dike: piles and stone fill running across the lake
    a0, a1 = (L0, 0.90), (L1, 0.64)
    dk = poly([(L0, 0.86), (L1, 0.615), (L1, 0.655), (L0, 0.925)])
    S(cv, dk, '#8a8478', bv=0.01, gl=0.1, sh=0.3)
    rockfx(cv, dk, '#8a8478', 0.4, 26)
    S(cv, poly([(L0, 0.85), (L1, 0.608), (L1, 0.62), (L0, 0.87)]), '#b8a888', bv=0.004, gl=0.2, sh=0.1)
    piles = Z()
    for t in np.linspace(0, 1, 34 if ICON else 70):
        x = L0 + (L1 - L0) * t
        y = 0.86 + (0.615 - 0.86) * t
        hh = 0.08 - 0.04 * t
        piles = union(piles, rect(x - 0.006 * (1.2 - t * 0.6), y - hh * 0.4, x + 0.006 * (1.2 - t * 0.6), y + hh * 0.85))
    S(cv, piles, '#6a4a2a', bv=0.003, gl=0.2, sh=0.2, ol=0.5)
    # a canoe
    S(cv, poly([(0.62, 0.86), (0.86, 0.84), (0.84, 0.875), (0.64, 0.885)]), '#6a4426', bv=0.006, gl=0.2, sh=0.2)
    figure(cv, 0.76, 0.865, 0.10, d=-1, pose='hold', coat='#f0ece0', legs='#c8926a', skin=SKINS[3], hat='hair')
    if not ICON:
        for x in (-0.18, 1.06):
            S(cv, poly([(x, 0.95), (x + 0.16, 0.94), (x + 0.15, 0.965), (x + 0.01, 0.97)]), '#6a4426', bv=0.006, gl=0.2, sh=0.2)
            figure(cv, x + 0.07, 0.95, 0.09, d=1, pose='hold', coat='#f0ece0', legs='#c8926a', skin=SKINS[3], hat='hair')


@wonder('medieval', 'town', tod='day', horizon=0.62, people='none', ground='#9a8a70')
def hz_naviglio_grande(cv):
    # the white spires of the great cathedral beyond the roofs
    dx = 0.80 if ICON else 0.86
    fac = poly([(dx - 0.15, 0.62), (dx - 0.15, 0.44), (dx - 0.08, 0.40), (dx, 0.33), (dx + 0.08, 0.40), (dx + 0.15, 0.44), (dx + 0.15, 0.62)])
    S(cv, fac, vgrad('#f6f2ea', '#cfc8bc', 0.33, 0.62), bv=0.006, gl=0.2, sh=0.2, ol=0.35)
    for k in np.linspace(-0.15, 0.15, 7):
        yb_ = 0.44 if abs(k) > 0.1 else (0.40 if abs(k) > 0.03 else 0.34)
        h = 0.08 if abs(k) > 0.03 else 0.05
        S(cv, poly([(dx + k - 0.010, yb_ + 0.01), (dx + k, yb_ - h), (dx + k + 0.010, yb_ + 0.01)]), '#f2eee6', bv=0.003, gl=0.3, sh=0.1, ol=0.35)
        S(cv, rect(dx + k - 0.008, yb_, dx + k + 0.008, 0.62), '#e8e2d6', bv=0.002, gl=0.2, sh=0.05, ol=0.3)
    win = union(*[union(rect(x - 0.016, 0.47, x + 0.016, 0.56), ell(x, 0.47, 0.016, 0.022)) for x in (dx - 0.075, dx + 0.075)],
                union(rect(dx - 0.02, 0.44, dx + 0.02, 0.56), ell(dx, 0.44, 0.02, 0.03)))
    D(cv, win, '#4a4a5a', depth=-1)
    S(cv, poly([(dx - 0.02, 0.40), (dx, 0.12), (dx + 0.02, 0.40)]), '#f4f0e8', bv=0.004, gl=0.3, sh=0.15, ol=0.4)
    glowdot(cv, dx, 0.115, 0.008, '#ffd860', 0.7)
    if not ICON:
        for x in np.arange(L0, L1, 0.15):
            if 0.65 < x < 1.05:
                continue
            house(cv, x, 0.64, 0.14, 0.12 + 0.05 * ((x * 7) % 1), wall=mix('#c8603e', '#e0a070', (x * 3) % 1), roof='hip', roofc='#9a4a2e', windows='rows', door=False)
    # brick houses with balconies along the far bank
    for x, h, w in ((0.10, 0.22, 0.20), (0.30, 0.18, 0.18), (0.48, 0.24, 0.18), (0.66, 0.16, 0.16)) + (((-0.12, 0.2, 0.2), (1.12, 0.22, 0.2)) if not ICON else ()):
        b = house(cv, x, 0.70, w, h, wall='#b85a3a', roof='hip', roofc='#8a3a24', windows='rows', courses='brick', door=False)
        S(cv, rect(x - w * 0.42, 0.70 - h * 0.48, x + w * 0.42, 0.70 - h * 0.45), '#3a2a22', bv=0.002, sh=0.2, ol=0.4)
        cv.over('#3a2a22', lines([((xx, 0.70 - h * 0.48), (xx, 0.70 - h * 0.56)) for xx in np.arange(x - w * 0.4, x + w * 0.42, 0.015)], mw(0.004, 0.0015)) * 0.7)
    S(cv, rect(L0, 0.70, L1, 0.73), '#a89a84', bv=0.004, gl=0.15, sh=0.2)
    cm = band(0.73, 1.03)
    water(cv, cm, 0.73, 1.0, '#7aa890', '#2a5a4a', rip=0.35)
    # the long flat barge loaded with white marble blocks
    bx, wl, L = 0.50, 0.86, 0.80
    S(cv, poly([(bx - L / 2, wl - 0.04), (bx + L / 2, wl - 0.05), (bx + L / 2 - 0.04, wl + 0.025), (bx - L / 2 + 0.02, wl + 0.025)]), vgrad('#7a5030', '#4a2e1a', wl - 0.05, wl + 0.03), bv=0.008, gl=0.2, sh=0.25)
    for x0, y0, x1 in ((0.14, 0.75, 0.32), (0.33, 0.74, 0.50), (0.51, 0.76, 0.66), (0.22, 0.68, 0.42), (0.42, 0.685, 0.58)):
        marble_block(cv, x0, y0, x1, y0 + 0.07 if y0 > 0.7 else y0 + 0.065)
    P = figure(cv, 0.80, wl - 0.045, 0.22, d=1, pose='brace', coat='#5a3a2a', legs='#3a3430', skin=SKINS[2], hat='cap', hatc='#7a2a22')
    thin(cv, line([(0.70, 0.62), (0.96, 1.0)], mw(0.012, 0.0045)), '#7a5a34', sh=0.2)
    if not ICON:
        figure(cv, 0.18, 0.745, 0.18, d=-1, pose='brace', coat='#3a4a5a', legs='#3a3430', skin=SKINS[1], hat='hair')
        thin(cv, line([(0.26, 0.62), (0.06, 0.96)], 0.004), '#7a5a34', sh=0.2)


@wonder('medieval', 'country', tod='storm', horizon=0.48, ground='#6aa048', people='none', clouds=0.7)
def hz_westfriese_omringdijk(cv):
    # the grey sea beyond the dike (upper left)
    sea = poly([(L0, 0.48), (L1, 0.48), (L1, 0.52), (0.6, 0.56), (0.2, 0.68), (L0, 0.82)])
    water(cv, sea, 0.48, 0.8, '#9aa8b0', '#4a5a66', rip=0.45)
    cv.add('#ffffff', lines([((x, 0.58 + 0.25 * (0.6 - x) * 0.4), (x + 0.06, 0.575 + 0.25 * (0.6 - x) * 0.4)) for x in np.arange(L0, 0.6, 0.09)], mw(0.008, 0.003)) * sea * 0.5)
    # the land behind the dike: meadows with ditches, a village, the church tower
    land = poly([(L0, 1.03), (L0, 0.92), (0.2, 0.78), (0.6, 0.62), (L1, 0.56), (L1, 1.03)])
    cv.over(vgrad('#7ab04e', '#4a8a32', 0.56, 1.0), land)
    cv.add('#a8d8f0', lines([((x, 0.64 + (x - 0.4) * 0.0), (x + 0.5, 1.03)) for x in np.arange(0.4, L1, 0.12)], mw(0.006, 0.0025)) * land * 0.35)
    # the high green dike sweeping round
    path = bez((L0, 0.98), (0.20, 0.64), (L1, 0.50), 24)
    S(cv, taper(path, 0.20, 0.05), vgrad('#8ac85a', '#4a8a2e', 0.5, 1.0), bv=0.02, gl=0.15, sh=0.35)
    thin(cv, taper([(x, y - 0.0) for x, y in bez((L0, 0.915), (0.20, 0.597), (L1, 0.485), 24)], 0.020, 0.006), '#c8d8a0', sh=0)
    # sheltering behind it: the village, red roofs, the church tower
    for x, b in ((0.50, 0.80), (0.60, 0.78), (0.86, 0.79), (0.95, 0.81)) + (((1.06, 0.72), (1.16, 0.70)) if not ICON else ()):
        house(cv, x, b, 0.09, 0.06, wall='#efe6d4', roof='gable', roofc='#c03a26', windows='rows', door=False)
    for x in (0.42, 1.02):
        round_tree(cv, x, 0.82, 0.13, '#3f6a2e')
    church_tower(cv, 0.74, 0.82, 0.48, w=0.10)
    if not ICON:
        for x, d in ((0.34, 1), (0.48, -1), (1.08, 1), (1.18, -1)):
            cow(cv, x, 0.94 if x < 1 else 0.86, 0.09, d=d, body='#2a2624', patch='#f0ece4', graze=True)
        S(cv, poly([(-0.18, 0.66), (-0.02, 0.62), (-0.03, 0.64), (-0.17, 0.67)]), '#5a4a3a', bv=0.004, sh=0.1)
        ship(cv, -0.12, 0.62, 0.14, kind='cog', d=1, hull='#5a3a22')


@wonder('medieval', 'country', tod='day', horizon=0.40, ground='#6aa848', people='none')
def hz_beemster_polder(cv):
    # the ring canal above, the ring dike with its rank of mills
    water(cv, band(0.40, 0.455), 0.40, 0.455, '#a8d0e8', '#5a90b8', rip=0.4)
    S(cv, band(0.45, 0.52), vgrad('#8ac058', '#5a9a3a', 0.45, 0.52), bv=0.01, gl=0.1, sh=0.35)
    # the square grid of the polder below, its ditches and tree-lined roads
    vx, vy = 0.5, 0.40
    xbs = list(np.arange(-2.0, 3.01, 0.5))
    ys = persp_ys(vy, 7, 1.10, 0.5)
    ys = [y for y in ys if y >= 0.52] or ys
    ys = [0.52] + ys
    persp_grid(cv, vx, vy, xbs, ys, lambda i, j: ('#7ab848', '#5a9a34', '#8ac858', '#6aaa3e')[(i + j) % 4 if (i + j) % 3 else 1])
    grid = Z()
    gl = [((px_at(vx, vy, xb, 0.52), 0.52), (px_at(vx, vy, xb, 1.05), 1.05)) for xb in xbs] + [((L0, y), (L1, y)) for y in ys]
    cv.over('#5aa0d0', lines(gl, mw(0.008, 0.003)) * band(0.52, 1.05) * 0.8)
    for xb in xbs[3:-3]:
        for y in ys[1:]:
            x = px_at(vx, vy, xb + 0.06, y)
            if L0 < x < L1:
                round_tree(cv, x, y, 0.05 + 0.12 * (y - 0.52), '#3a6a2a')
    for x, h, a in ((0.36, 0.30, 12), (0.60, 0.30, 32), (0.84, 0.30, 52)) + (((-0.12, 0.30, 70), (0.12, 0.30, 5), (1.08, 0.30, 25)) if not ICON else ()):
        polder_mill(cv, x, 0.48, h, ang=a)
    if not ICON:      # a farmhouse with a pyramid roof in its square
        house(cv, 1.10, 0.80, 0.14, 0.06, wall='#c85a3a', roof='pyramid', roofc='#5a5a4a', rh=0.12, windows='rows', door=True)
        house(cv, -0.14, 0.88, 0.16, 0.07, wall='#c85a3a', roof='pyramid', roofc='#5a5a4a', rh=0.13, windows='rows', door=True)


if __name__ == '__main__':
    run(__name__, ICONS, 'r12_kb1', procs=4)
