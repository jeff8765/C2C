"""Horizons round 6 "Atlas" - painter landa: 14 natural wonders of the Earth (batch AN).

Each id is ONE scene function drawn as the 720x480 discovery painting (`splash`, fin(cv)) and as the 64 px
button (`icon`, fin(cv, 'jade')).  In splash mode the wonder sits inside the central square x 0..1 (the tools
crop it for the event popup); the side strips carry sky, foreground and setting only.

Times of day / palettes across the set:
  Grand Canyon      late afternoon, red-buff layers into violet haze
  Monument Valley   sunset, rust buttes, pale blue sky, orange sand
  Bear Lodge        dusk, gold-grey tower, deep blue sky, Pleiades
  Giant Sequoias    morning in the grove, green-gold light shafts
  Great Geysir      overcast grey Iceland, sun breaking through
  Torres del Paine  sunrise, fiery towers, turquoise lake
  Salar de Uyuni    dusk, pink-violet mirror
  Iguazu Falls      bright midday, jungle green, rainbow
  Perito Moreno     blustery day, white and electric blue
  Galapagos         clear morning, black lava, turquoise bay
  Matterhorn        alpenglow before sunrise, cold blue valley, golden larches
  Maelstrom         storm with a midnight-sun gleam, dark green sea
  Cappadocia        pastel dawn, pink-gold tuff
  Tsingy            hot hazy noon, grey stone sea
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image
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


def g3_tortoise(cv, x, base, s, d=1, shell='#7a6a50', skin='#8f8474', seed=0, finch=True):
    """A giant tortoise from the side, s = the length of its shell: domed shell of plates with growth rings, a long wrinkled neck, a head held high."""
    F = lambda a, b: (x + d * a * s, base - b * s)
    W_ = lambda q: [w * s for w in q]
    q = dict(gl=0.12, ol=0.5, ow=0.005)
    big = s * U > 220
    vs = vgrad(lighten(skin, 0.24), darken(skin, 0.10), base - 0.62 * s, base)
    leg = lambda fx: hgrad(lighten(skin, 0.30), darken(skin, 0.30), *sorted((x + d * (fx - 0.10) * s, x + d * (fx + 0.12) * s)))
    cv.mul(blur(KP.curve_m([F(-0.62, 0.0), F(-0.40, 0.05), F(0.40, 0.05), F(0.62, 0.0), F(0.40, -0.05), F(-0.40, -0.05)]), 0.018 * s), 0.55)
    for pts, w in (([(0.20, 0.26), (0.25, 0.12), (0.22, 0.03)], [0.20, 0.155, 0.150]), ([(-0.24, 0.24), (-0.22, 0.12), (-0.19, 0.03)], [0.20, 0.155, 0.150])):      # the far legs
        g3_s(cv, KP.tube([F(*p) for p in pts], W_(w)), darken(skin, 0.45), bv=0.02 * s, sh=0.15, **q)
    g3_s(cv, KP.tube([F(-0.44, 0.24), F(-0.54, 0.17), F(-0.555, 0.10)], W_([0.09, 0.05, 0.015])), darken(skin, 0.25), bv=0.01 * s, sh=0.1, **q)
    # neck and head
    neck = KP.tube([F(0.36, 0.33), F(0.53, 0.42), F(0.625, 0.60), F(0.655, 0.80)], W_([0.215, 0.165, 0.130, 0.120]), bend=0.28)
    g3_s(cv, neck, vs, bv=0.034 * s, sh=0.3, **q)
    if big:
        for i in range(13):                                                            # folds of the neck
            t = i / 12.0
            a, b = 0.47 + 0.19 * t ** 0.7, 0.36 + 0.40 * t ** 1.15
            w = 0.080 - 0.022 * t
            cv.mul(KP.tube([F(a - w * 0.9, b + w * 0.75), F(a + 0.012, b - 0.010), F(a + w * 0.9, b - w * 0.55)], W_([0.003, 0.010, 0.003]), bend=0.3) * neck, 0.34)
            cv.add('#ffffff', shift(KP.tube([F(a - w * 0.9, b + w * 0.75), F(a + 0.012, b - 0.010), F(a + w * 0.9, b - w * 0.55)], W_([0.002, 0.006, 0.002]), bend=0.3), -0.002, 0.004) * neck * 0.10)
    hd = KP.curve_m([F(0.595, 0.845), F(0.615, 0.920), F(0.685, 0.958), F(0.765, 0.945), F(0.830, 0.900), F(0.850, 0.850), F(0.825, 0.808), F(0.755, 0.785), F(0.665, 0.772), F(0.605, 0.790)], 5)
    g3_s(cv, hd, vgrad(lighten(skin, 0.26), darken(skin, 0.28), base - 0.96 * s, base - 0.77 * s), bv=0.030 * s, sh=0.25, **q)
    cv.over(darken(skin, 0.62), KP.tube([F(0.846, 0.842), F(0.790, 0.838), F(0.735, 0.850), F(0.700, 0.866)], W_([0.007, 0.010, 0.010, 0.005]), bend=0.3))      # the mouth, a little amused
    cv.over(darken(skin, 0.6), ell(*F(0.822, 0.886), 0.0075 * s, 0.0055 * s))
    ex, ey = F(0.735, 0.898)
    cv.over(darken(skin, 0.5), blur(ell(ex, ey, 0.032 * s, 0.027 * s), 0.004 * s) * 0.75)
    cv.over('#0e0a08', ell(ex, ey, 0.021 * s, 0.020 * s))
    cv.over('#5a3a20', ell(ex, ey + 0.002 * s, 0.015 * s) * 0.6)
    cv.over('#0e0a08', ell(ex, ey, 0.010 * s))
    cv.over('#ffffff', ell(ex - 0.007 * s, ey - 0.007 * s, 0.0052 * s))
    cv.mul(KP.tube([F(0.700, 0.908), F(0.730, 0.930), F(0.768, 0.922)], W_([0.004, 0.007, 0.004]), bend=0.3), 0.32)
    if big:
        for a, b in ((0.66, 0.90), (0.675, 0.86), (0.64, 0.87), (0.655, 0.83), (0.70, 0.81), (0.735, 0.81)):
            cv.mul(ring(*F(a, b), 0.013 * s, 0.011 * s, 0.003 * s), 0.25)
    # the near legs: pillars with scales and claws
    for pts, w, k in (([(0.27, 0.30), (0.375, 0.17), (0.345, 0.045)], [0.25, 0.180, 0.170], 1), ([(-0.30, 0.27), (-0.36, 0.15), (-0.32, 0.045)], [0.25, 0.180, 0.170], 0)):
        m = KP.tube([F(*p) for p in pts], W_(w), bend=0.25)
        fx = pts[2][0]
        m = union(m, KP.curve_m([F(fx - 0.095, 0.05), F(fx + 0.095, 0.06), F(fx + 0.125, 0.012), F(fx + 0.10, -0.012), F(fx - 0.10, -0.012)], 4))
        g3_s(cv, m, leg(fx), bv=0.034 * s, sh=0.35, **q)
        cv.mul(blur(ell(*F(fx - 0.02, 0.27), 0.17 * s, 0.075 * s), 0.03 * s) * m, 0.45)
        for j in range(4):
            g3_s(cv, KP.curve_m([F(fx + 0.020 + 0.034 * j - 0.013, 0.026), F(fx + 0.020 + 0.034 * j + 0.013, 0.026), F(fx + 0.030 + 0.034 * j, -0.014)], 4), '#e0d4bc', bv=0.004 * s, sh=0.1, **q)
        if big:
            rg = np.random.default_rng(3 + k)
            for j in range(44):                                                        # scales, big ones on the front of the leg
                t, o = 1.05 * rg.random(), rg.random() - 0.5
                a = pts[1][0] + (pts[2][0] - pts[1][0]) * t + o * 0.15
                b = pts[1][1] + (pts[2][1] - pts[1][1]) * t
                r = (0.012 + 0.010 * (o + 0.5)) * s
                cv.over(lighten(skin, 0.34), ell(*F(a, b), r, 0.85 * r) * m * 0.45)
                cv.mul(np.clip(ring(*F(a, b), r, 0.85 * r, 0.004 * s), 0, 1) * m, 0.42)
    # the shell: (u, v) = along it from tail to head, from the rim up to the ridge
    def Sp(u, v):
        a0, b0 = -0.505 + 1.010 * u, 0.235 + 0.055 * u ** 2 + 0.02 * (2 * u - 1) ** 2
        an = math.pi * (1 - (0.085 + 0.83 * u))
        a1, b1 = 0.02 + 0.485 * math.cos(an), 0.235 + (0.465 + 0.02 * u) * math.sin(an)
        k = math.sin(max(-0.12, min(v, 1.0)) * math.pi / 2)
        return F(a0 + (a1 - a0) * v, b0 + (b1 - b0) * k)
    line_ = lambda A, B, n=7: [Sp(A[0] + (B[0] - A[0]) * i / n, A[1] + (B[1] - A[1]) * i / n) for i in range(n)]
    path = lambda pts: sum([line_(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))], [])
    dome = poly(path([(0.0, -0.02), (1.0, -0.02), (1.0, 1.0), (0.0, 1.0)]))
    g3_s(cv, dome, darken(shell, 0.50), bv=0.05 * s, sh=0.45, **q)
    plates = []
    cu = [0.03, 0.265, 0.50, 0.735, 0.97]
    for i in range(4):
        a, b = cu[i], cu[i + 1]
        m_ = 0.5 * (a + b)
        plates.append(([(a, 0.115), (b, 0.115), (b, 0.60), (m_, 0.695), (a, 0.60)], 1.0, i))
    vu = [0.0, 0.148, 0.383, 0.617, 0.853, 1.0]
    for i in range(5):
        a, b = vu[i], vu[i + 1]
        lo = [(a, 0.695), (b, 0.695)] if 0 < i < 4 else ([(a, 0.60), (0.03, 0.60), (b, 0.695)] if i == 0 else [(a, 0.695), (0.97, 0.60), (b, 0.60)])
        plates.append((lo + ([(b, 1.0), (a, 1.0)]), 1.1, 10 + i))
        if 0 < i < 4:
            plates[-1] = ([(a, 0.695), (cu[i], 0.60), (b, 0.695), (b, 1.0), (a, 1.0)], 1.1, 10 + i)
    for i in range(11):
        plates.append(([(i / 11.0, -0.055), ((i + 1) / 11.0, -0.055), ((i + 1) / 11.0, 0.115), (i / 11.0, 0.115)], 0.95, 20 + i))
    rg = np.random.default_rng(50 + seed)
    for pts, k, i in plates:
        c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        sh = lambda f: [(c[0] + (p[0] - c[0]) * f, c[1] + (p[1] - c[1]) * f) for p in pts]
        m = poly(path(sh(0.945)))
        cc = mix(shell, ('#a08a5c', '#6a6450', '#8a7450')[i % 3], 0.35 * rg.random() + 0.10)
        g3_s(cv, m, lighten(cc, 0.10), bv=0.020 * s, sh=0.0, gl=0.18, ol=0.35, ow=0.004)
        if i < 20:
            for f_ in (0.80, 0.64, 0.48, 0.33):                                        # growth rings
                r = poly(path(sh(f_)))
                e = np.clip(r - blur(r, 0.0010) * 0 - poly(path(sh(f_ - 0.045))), 0, 1)
                cv.mul(e, 0.34)
                cv.add('#fff0c8', np.clip(shift(e, -0.0016, -0.0020) - e, 0, 1) * m * 0.14)
            cv.over(lighten(cc, 0.28), blur(poly(path(sh(0.24))), 0.006 * s) * 0.55)
    X, Y = (XN - x) / (0.51 * s), (YN - (base - 0.26 * s)) / (0.47 * s)                # light on the whole dome, from the upper left
    nz = np.sqrt(np.clip(1 - X * X - np.minimum(Y, 0) ** 2, 0, 1))
    lit = np.clip(0.42 - 0.62 * X - 0.55 * Y + 0.32 * nz, 0, 1.35)
    shade = np.clip(0.44 + 0.70 * lit, 0.3, 1.22)
    e = blur(dome, 0.0006)
    cv.img = (cv.img * (1 - e[..., None]) + np.clip(cv.img * shade[..., None] * np.where(lit > 0.75, 1.0, 1.0)[..., None], 0, 1) * e[..., None]).astype(np.float32)
    cv.add('#fff2d0', blur(ell(*((x - 0.17 * s, base - 0.60 * s) if d > 0 else (x - 0.20 * s, base - 0.58 * s)), 0.13 * s, 0.045 * s), 0.03 * s) * dome * 0.28)
    if finch:                                                                          # a small finch travels on the ridge
        px, py = Sp(0.40, 1.0)
        r = 0.060 * s
        for g in (-0.25, 0.15):
            cv.over('#4a3a2a', KP.tube([(px + g * r, py - 0.9 * r), (px + g * r, py + 0.05 * r)], [0.10 * r, 0.10 * r]))
        g3_s(cv, KP.curve_m([(px - d * 2.0 * r, py - 0.75 * r), (px - d * 0.8 * r, py - 1.45 * r), (px + d * 0.35 * r, py - 1.95 * r), (px + d * 0.95 * r, py - 1.35 * r), (px + d * 0.5 * r, py - 0.65 * r), (px - d * 0.6 * r, py - 0.60 * r)], 5), '#6a5644', bv=0.3 * r, sh=0.25, **q)
        g3_s(cv, ell(px + d * 0.75 * r, py - 2.05 * r, 0.62 * r), '#54443a', bv=0.25 * r, sh=0.15, **q)
        g3_s(cv, poly([(px + d * 1.22 * r, py - 2.35 * r), (px + d * 1.95 * r, py - 1.98 * r), (px + d * 1.22 * r, py - 1.72 * r)]), '#c8a070', bv=0.1 * r, sh=0.1, **q)
        cv.over('#0c0806', ell(px + d * 0.92 * r, py - 2.15 * r, 0.12 * r))


def g3_iguana(cv, x, base, s, d=1, col='#6a605a', tilt=0.0, red=0.0, seed=0):
    """a marine iguana that basks: chest raised, blunt lizard head, a comb of long pale spines from the neck to the tail; s = head and body"""
    ct, st = math.cos(tilt), math.sin(tilt)
    F = lambda a, b: (x + d * (a * ct - b * st) * s, base - (b * ct + a * st) * s)
    W_ = lambda q: [w * s for w in q]
    q = dict(gl=0.14, ol=0.55, ow=0.004)
    rg = np.random.default_rng(700 + seed)
    top = lambda t=0.0: vgrad(lighten(col, 0.36 - t), darken(col, 0.46 + t), base - 0.40 * s, base - 0.02 * s)
    cv.mul(blur(union(ell(*F(0.02, 0.0), 0.56 * s, 0.085 * s), KP.tube([F(-0.3, 0.03), F(-0.98, 0.01), F(-1.32, 0.08)], W_([0.14, 0.08, 0.02]))), 0.030 * s), 0.62)
    g3_s(cv, KP.tube([F(-0.34, 0.13), F(-0.66, 0.065), F(-0.98, 0.045), F(-1.24, 0.085), F(-1.42, 0.17)], W_([0.205, 0.130, 0.085, 0.045, 0.010]), bend=0.28), top(), bv=0.02 * s, sh=0.25, **q)
    for pts in ([(0.20, 0.16), (0.30, 0.10), (0.42, 0.02)], [(-0.22, 0.13), (-0.08, 0.10), (-0.10, 0.015)]):                       # the far legs
        g3_s(cv, KP.tube([F(*p) for p in pts], W_([0.11, 0.075, 0.055])), darken(col, 0.48), bv=0.012 * s, sh=0.1, **q)
    pts = [(-0.86, 0.085), (-0.62, 0.125), (-0.40, 0.200), (-0.24, 0.245), (-0.06, 0.270), (0.10, 0.295), (0.20, 0.345), (0.255, 0.425), (0.300, 0.495)]
    for j in range(46):                                                                # the comb: short on the tail, long on the neck
        t = j / 45.0 * (len(pts) - 1)
        i = min(int(t), len(pts) - 2)
        a, b = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * (t - i), pts[i][1] + (pts[i + 1][1] - pts[i][1]) * (t - i)
        na, nb = -(pts[i + 1][1] - pts[i][1]), pts[i + 1][0] - pts[i][0]
        nn = math.hypot(na, nb)
        na, nb = na / nn - 0.38, nb / nn
        l = (0.045 + 0.105 * (j / 45.0) ** 1.6) * (0.85 + 0.3 * rg.random())
        cv.over(mix('#e2d6ba', col, 0.12 + 0.3 * rg.random()), poly([F(a - 0.017 * nb, b - 0.035), F(a + 0.017 * nb, b - 0.035), F(a + na * l, b + nb * l)]))
    body = KP.curve_m([F(-0.47, 0.13), F(-0.41, 0.205), F(-0.24, 0.255), F(-0.04, 0.280), F(0.12, 0.310), F(0.21, 0.365), F(0.265, 0.445), F(0.385, 0.40), F(0.415, 0.30), F(0.375, 0.17), F(0.24, 0.06), F(-0.05, 0.015), F(-0.34, 0.02)])
    g3_s(cv, body, top(), bv=0.050 * s, sh=0.35, **q)
    n_ = KS.samp(KS.tile(1.2, 57), XN * 0.9 / s * 0.24 + 0.21 * seed, YN * 0.9 / s * 0.24)
    n2_ = KS.samp(KS.tile(1.0, 58), XN * 0.9 / s * 0.9, YN * 0.9 / s * 0.9)
    if red:                                                                            # the colours of courtship: red flanks, green back and legs
        cv.over('#c4452e', blur(ell(*F(-0.05, 0.13), 0.38 * s, 0.115 * s), 0.035 * s) * body * KS.step(-1.7, -0.5, n_) * red * 0.90)
        cv.over('#5fae86', blur(KP.tube([F(-0.42, 0.20), F(-0.10, 0.262), F(0.16, 0.315)], W_([0.05, 0.075, 0.05]), bend=0.2), 0.016 * s) * body * KS.step(-0.9, 0.0, n_) * red * 0.8)
    else:
        cv.over(lighten(col, 0.34), body * KS.step(0.45, 1.1, n_) * 0.50)
    cv.mul(body * KS.step(0.5, 1.4, n2_), 0.26)                                          # scaly hide
    for j in range(4):
        cv.mul(blur(KP.tube([F(0.235 + 0.035 * j, 0.40 - 0.045 * j), F(0.345 + 0.02 * j, 0.315 - 0.045 * j)], W_([0.012, 0.016]), bend=0.2), 0.003 * s) * body, 0.30)      # folds of the neck
    head_ = KP.curve_m([F(0.232, 0.415), F(0.292, 0.497), F(0.385, 0.522), F(0.450, 0.500), F(0.522, 0.460), F(0.562, 0.415), F(0.560, 0.368), F(0.510, 0.338), F(0.400, 0.312), F(0.300, 0.312), F(0.240, 0.350)], 5)
    g3_s(cv, head_, vgrad(lighten(col, 0.42), darken(col, 0.28), base - 0.53 * s, base - 0.31 * s), bv=0.026 * s, sh=0.3, **q)
    cv.over('#f0ece0', head_ * KS.step(base - 0.425 * s, base - 0.500 * s, YN) * KS.step(-0.5, 0.5, n2_ + 0.6 * n_) * 0.72)                   # dried salt on the crown
    for a, b, r in ((0.315, 0.490, 0.019), (0.355, 0.507, 0.021), (0.400, 0.507, 0.020), (0.442, 0.492, 0.017), (0.480, 0.470, 0.015), (0.330, 0.455, 0.016), (0.300, 0.440, 0.016)):
        g3_s(cv, poly([F(a - r, b - 0.6 * r), F(a, b + 1.1 * r), F(a + r, b - 0.6 * r)]), '#d9d0be', bv=0.006 * s, sh=0.1, gl=0.1, ol=0.35, ow=0.002)
    cv.over('#141010', KP.tube([F(0.562, 0.388), F(0.480, 0.372), F(0.395, 0.366), F(0.325, 0.388)], W_([0.009, 0.012, 0.012, 0.006]), bend=0.25) * 0.92)
    cv.over(lighten(col, 0.45), shift(KP.tube([F(0.555, 0.388), F(0.480, 0.372), F(0.395, 0.366)], W_([0.007, 0.009, 0.007]), bend=0.25), 0, 0.011 * s) * head_ * 0.55)
    cv.over('#141010', ell(*F(0.530, 0.432), 0.010 * s, 0.007 * s))
    g3_s(cv, ell(*F(0.285, 0.372), 0.030 * s, 0.034 * s), darken(col, 0.05), bv=0.012 * s, sh=0.1, gl=0.05, ol=0.3, ow=0.002)                 # the drum of the ear
    ex, ey = F(0.418, 0.447)
    cv.over('#0e0a0a', ell(ex, ey, 0.030 * s, 0.024 * s))
    cv.over('#d88a32', ell(ex, ey, 0.019 * s, 0.018 * s))
    cv.over('#0a0806', ell(ex, ey, 0.010 * s))
    cv.over('#ffffff', ell(ex - 0.006 * s, ey - 0.007 * s, 0.0055 * s) * 0.95)
    cv.over(darken(col, 0.25), KP.tube([F(0.375, 0.462), F(0.420, 0.480), F(0.465, 0.462)], W_([0.010, 0.020, 0.008]), bend=0.3))              # a heavy brow
    for pts, w in (([(0.25, 0.22), (0.150, 0.125), (0.270, 0.030)], [0.150, 0.100, 0.075]), ([(-0.33, 0.13), (-0.150, 0.150), (-0.215, 0.030)], [0.170, 0.115, 0.075])):
        m = KP.tube([F(*p) for p in pts], W_(w), bend=0.16)
        g3_s(cv, m, mix(col, '#58a07c', 0.55 * red) if red else top(0.04), bv=0.022 * s, sh=0.35, **q)
        cv.mul(m * KS.step(0.5, 1.4, n2_), 0.22)
        a, b = pts[2]
        for j in range(5):
            g3_s(cv, KP.tube([F(a - 0.005, b - 0.004), F(a + 0.060 + 0.022 * j, 0.040 - 0.012 * j), F(a + 0.105 + 0.030 * j, 0.004 - 0.012 * j)], W_([0.024, 0.021, 0.007]), bend=0.2), darken(col, 0.18), bv=0.004 * s, sh=0.1, **q)


def g3_crab(cv, x, y, s, d=1, col='#e23a22'):
    """a Sally Lightfoot crab, s = the width of its shell"""
    F = lambda a, b: (x + d * a * s, y - b * s)
    q = dict(gl=0.4, ol=0.5, ow=0.003)
    cv.mul(blur(ell(x + 0.10 * s, y + 0.34 * s, 1.05 * s, 0.22 * s), 0.08 * s), 0.45)
    for g in (-1, 1):
        for i in range(4):
            a, l = (0.42, 0.16, -0.10, -0.34)[i], (0.66, 0.78, 0.78, 0.68)[i]
            k = 0.10 * ((i + (g > 0)) % 2)
            g3_s(cv, KP.tube([F(g * 0.36, a * 0.35), F(g * (0.52 + 0.32 * l), 0.34 + 0.25 * a + k), F(g * (0.66 + 0.62 * l), -0.10 + 0.55 * a - 0.16 * (i > 1)), F(g * (0.72 + 0.70 * l), -0.30 + 0.60 * a - 0.12 * (i > 1))], [0.15 * s, 0.13 * s, 0.075 * s, 0.020 * s], bend=0.12), mix(col, '#f08a3a', 0.25 * (i % 2)), bv=0.03 * s, sh=0.2, **q)
    g3_s(cv, KP.curve_m([F(-0.44, 0.02), F(-0.42, 0.22), F(-0.24, 0.33), F(0.0, 0.36), F(0.24, 0.33), F(0.42, 0.22), F(0.44, 0.02), F(0.28, -0.20), F(0.0, -0.27), F(-0.28, -0.20)], 5), rgrad(x - 0.12 * s, y - 0.20 * s, 0.75 * s, '#ff7a48', darken(col, 0.12)), bv=0.10 * s, sh=0.3, **q)
    for a, b in ((-0.18, 0.18), (0.14, 0.20), (0.0, 0.05), (-0.26, 0.05), (0.27, 0.06)):
        cv.over('#ffc890', ell(*F(a, b), 0.028 * s) * 0.8)
    cv.over('#7ac0d8', KP.tube([F(-0.20, -0.15), F(0.0, -0.20), F(0.20, -0.15)], [0.07 * s, 0.09 * s, 0.07 * s]) * 0.85)
    for g in (-1, 1):
        g3_s(cv, KP.tube([F(g * 0.24, -0.18), F(g * 0.44, -0.30), F(g * 0.26, -0.40)], [0.14 * s, 0.13 * s, 0.10 * s]), col, bv=0.03 * s, sh=0.2, **q)
        g3_s(cv, KP.curve_m([F(g * 0.31, -0.33), F(g * 0.24, -0.50), F(g * 0.06, -0.50), F(g * 0.15, -0.42), F(g * 0.08, -0.36), F(g * 0.22, -0.28)], 4), '#ff9a5a', bv=0.025 * s, sh=0.2, **q)
        g3_s(cv, KP.tube([F(g * 0.12, -0.14), F(g * 0.14, -0.02)], [0.05 * s, 0.05 * s]), '#ff9a5a', bv=0.01 * s, sh=0.1, **q)
        cv.over('#1a1010', ell(*F(g * 0.142, 0.015), 0.050 * s))
        cv.over('#ffffff', ell(*F(g * 0.142 - 0.015, 0.032), 0.016 * s))


def g3_booby(cv, x, base, s, d=1):
    """a blue-footed booby that shows its foot; s = its height"""
    F = lambda a, b: (x + d * a * s, base - b * s)
    W_ = lambda q: [w * s for w in q]
    q = dict(gl=0.12, ol=0.45, ow=0.004)
    BL = '#26a4e4'
    cv.mul(blur(ell(x + 0.06 * s, base, 0.22 * s, 0.035 * s), 0.02 * s), 0.45)

    def foot(a, b, up):
        pts = [F(a - 0.030, b + 0.035), F(a + 0.035, b + 0.045), F(a + 0.190, b + 0.020 + up), F(a + 0.200, b - 0.012 + up), F(a + 0.130, b - 0.030 + 0.6 * up), F(a + 0.02, b - 0.030)]
        g3_s(cv, KP.curve_m(pts, 5), BL, bv=0.010 * s, sh=0.25, **q)
        for e in (0.012, -0.006):
            cv.mul(KP.tube([F(a + 0.01, b + 0.010), F(a + 0.175, b + e + up)], W_([0.007, 0.006])), 0.30)
    g3_s(cv, KP.curve_m([F(-0.16, 0.36), F(-0.34, 0.22), F(-0.47, 0.17), F(-0.43, 0.25), F(-0.30, 0.38)], 4), '#5a4434', bv=0.012 * s, sh=0.15, **q)                 # tail
    g3_s(cv, KP.tube([F(-0.02, 0.32), F(0.0, 0.16), F(-0.01, 0.03)], W_([0.09, 0.050, 0.045])), BL, bv=0.01 * s, sh=0.15, **q)
    foot(-0.01, 0.018, 0.0)
    body = KP.curve_m([F(-0.23, 0.32), F(-0.21, 0.47), F(-0.10, 0.62), F(0.0, 0.72), F(0.14, 0.72), F(0.215, 0.58), F(0.205, 0.42), F(0.10, 0.28), F(-0.06, 0.235), F(-0.18, 0.255)])
    g3_s(cv, body, vgrad('#ffffff', '#c8c8cc', base - 0.7 * s, base - 0.24 * s), bv=0.05 * s, sh=0.3, **q)
    g3_s(cv, KP.tube([F(0.07, 0.34), F(0.17, 0.23), F(0.175, 0.165)], W_([0.10, 0.052, 0.045])), BL, bv=0.01 * s, sh=0.15, **q)
    foot(0.175, 0.150, 0.045)
    nk = KP.tube([F(0.055, 0.66), F(0.095, 0.80), F(0.125, 0.905)], W_([0.205, 0.150, 0.135]), bend=0.28)
    hd = union(nk, ell(*F(0.140, 0.925), 0.080 * s, 0.072 * s))
    g3_s(cv, hd, '#d8c4a4', bv=0.030 * s, sh=0.2, **q)
    rg = np.random.default_rng(9)
    for j in range(60):                                                                # streaks of the head
        t, o = rg.random(), rg.random() - 0.5
        a, b = 0.045 + 0.09 * t + o * 0.13, 0.70 + 0.27 * t
        cv.over('#8a6a4a', KP.tube([F(a, b), F(a - 0.010, b - 0.035)], W_([0.007, 0.004])) * hd * 0.7)
    g3_s(cv, KP.curve_m([F(0.195, 0.965), F(0.205, 0.895), F(0.330, 0.920), F(0.455, 0.975), F(0.330, 0.965)], 4), '#8fa8b4', bv=0.012 * s, sh=0.2, **q)
    cv.mul(KP.tube([F(0.185, 0.925), F(0.44, 0.968)], W_([0.006, 0.004])), 0.45)
    ex, ey = F(0.170, 0.945)
    cv.over('#e8c840', ell(ex, ey, 0.019 * s))
    cv.over('#0c0a08', ell(ex, ey, 0.010 * s))
    wing = KP.curve_m([F(-0.02, 0.66), F(0.075, 0.60), F(0.085, 0.48), F(0.0, 0.36), F(-0.16, 0.265), F(-0.36, 0.205), F(-0.29, 0.33), F(-0.20, 0.50), F(-0.12, 0.62)], 5)
    g3_s(cv, wing, vgrad('#8a6c52', '#46342a', base - 0.66 * s, base - 0.2 * s), bv=0.024 * s, sh=0.35, **q)
    for j in range(5):
        cv.mul(KP.tube([F(0.045 - 0.030 * j, 0.55 - 0.03 * j), F(-0.08 - 0.030 * j, 0.40 - 0.030 * j), F(-0.26 - 0.015 * j, 0.262 - 0.004 * j)], W_([0.004, 0.009, 0.004]), bend=0.3) * wing, 0.34)
    for a, b in ((0.0, 0.58), (-0.05, 0.53), (0.03, 0.52), (-0.02, 0.47), (-0.10, 0.47)):
        cv.over('#c8ac88', KP.tube([F(a - 0.02, b + 0.006), F(a, b - 0.004), F(a + 0.02, b + 0.008)], W_([0.004, 0.008, 0.004])) * wing * 0.7)


def g3_opuntia(cv, x, base, h, seed=0, k=0.0, air='#cfe4ec'):
    """a tree cactus: red flaking stem, round pads one upon the other, yellow flowers"""
    rg = np.random.default_rng(800 + seed)
    c = lambda q: mix(q, air, k)
    q = dict(ol=0.45 * (1 - k), ow=0.004)
    cv.mul(blur(ell(x + 0.12 * h, base + 0.004 * h, 0.26 * h, 0.030 * h), 0.02 * h), 0.42 * (1 - k))
    st = KP.tube([(x, base + 0.01 * h), (x - 0.015 * h, base - 0.28 * h), (x + 0.015 * h, base - 0.58 * h)], [0.115 * h, 0.085 * h, 0.080 * h])
    g3_s(cv, st, hgrad(c('#d88a58'), c('#7a3e28'), x - 0.05 * h, x + 0.05 * h), bv=0.012 * h, sh=0.2, **q)
    for j in range(26):
        b, o, w = 0.02 + 0.021 * j + 0.012 * rg.random(), 0.05 * h * (rg.random() - 0.5), (0.020 + 0.020 * rg.random()) * h
        cv.mul(KP.tube([(x + o - w, base - b * h), (x + o, base - (b - 0.014) * h), (x + o + w, base - (b + 0.010) * h)], [0.003 * h, 0.009 * h, 0.003 * h]) * st, 0.42 * (1 - k))
        cv.over(c('#f0b080'), KP.tube([(x + o - w, base - b * h - 0.006 * h), (x + o, base - (b - 0.014) * h - 0.007 * h), (x + o + 0.6 * w, base - b * h - 0.009 * h)], [0.002 * h, 0.005 * h, 0.002 * h]) * st * 0.5)
    if h > 0.4:
        for a, r in ((-0.115, 0.050), (0.100, 0.056), (-0.045, 0.040), (0.035, 0.036)):
            g3_s(cv, KP.curve_m([(x + (a - r) * h, base + 0.018 * h), (x + (a - 0.8 * r) * h, base - 0.6 * r * h), (x + (a + 0.1 * r) * h, base - 0.95 * r * h), (x + (a + 0.9 * r) * h, base - 0.45 * r * h), (x + (a + r) * h, base + 0.022 * h)], 4), '#5a504c', bv=0.012 * h, sh=0.3, **q)
    pads = []

    def grow(px, py, a, r, n):
        L = 1.75 * r
        cx_, cy_ = px + 0.90 * r * math.sin(a), py - 0.90 * r * math.cos(a)
        pads.append((cx_, cy_, r, a, n))
        tx, ty = px + L * math.sin(a), py - L * math.cos(a)
        if n <= 0:
            return
        for g in ((-0.62, 0.58) if rg.random() < 0.72 else (-0.80, 0.02, 0.76)):
            grow(tx + 0.25 * r * math.sin(a + g * 1.6), ty - 0.0 * r, a + g * (0.8 + 0.4 * rg.random()), r * (0.86 + 0.10 * rg.random()), n - 1)
    for a, y_, r in ((-0.95, 0.50, 0.078), (0.90, 0.47, 0.078), (-0.30, 0.57, 0.086), (0.42, 0.57, 0.084)):
        grow(x + 0.02 * h * a, base - y_ * h, a, r * h, 2 if r > 0.08 else 1)
    for cx_, cy_, r, a, n in sorted(pads, key=lambda p: p[4]):
        side = 0.88 + 0.12 * rg.random() if rg.random() < 0.66 else 0.34 + 0.22 * rg.random()
        m = rot(ell(cx_, cy_, r * 0.80 * side, r), -math.degrees(a), cx_, cy_)
        g3_s(cv, m, rgrad(cx_ - 0.45 * r, cy_ - 0.50 * r, 1.9 * r, c(mix('#b4cc6a', '#98c87a', rg.random())), c('#3f7440')), bv=0.075 * r, sh=0.34 * (1 - k), gl=0.05, **q)
        cv.add('#f0ffc0', np.clip(m - shift(m, 0.05 * r, 0.06 * r), 0, 1) * 0.22 * (1 - k))
        if r * U > 20:
            for i in range(-1, 2):
                for j in range(-2, 3):
                    u_, v_ = (i + 0.5 * (j % 2) - 0.25) * 0.44 * r * side, j * 0.36 * r
                    X, Y = cx_ + u_ * math.cos(a) - v_ * math.sin(a), cy_ + u_ * math.sin(a) + v_ * math.cos(a)
                    if side > 0.7 or i == 0:
                        cv.over('#7a5a30', ell(X, Y, 0.045 * r) * m * 0.8)
                        for g in (-0.7, 0.1, 0.9):
                            cv.over('#fff8dc', KP.tube([(X, Y), (X + 0.17 * r * math.sin(g - 0.5), Y - 0.17 * r * math.cos(g - 0.5))], [0.030 * r, 0.010 * r]) * 0.85)
        if n == 0 and rg.random() < 0.65:
            X, Y = cx_ + 1.02 * r * math.sin(a), cy_ - 1.02 * r * math.cos(a)
            g3_s(cv, ell(X, Y, 0.20 * r, 0.17 * r), c('#ffd23a'), bv=0.05 * r, sh=0.1, gl=0.1, **q)

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== helpers
def A(c):
    return c if (isinstance(c, np.ndarray) and c.ndim == 3) else C(c)


def hz(c, h, t):
    return np.clip(A(c) * (1 - t) + C(h) * t, 0, 1)


def stops(st):
    ys = [a for a, _ in st]
    cs = [C(c) for _, c in st]
    out = np.broadcast_to(cs[0], (H, W, 3)).copy()
    for i in range(len(st) - 1):
        y0, y1 = ys[i], ys[i + 1]
        t = np.clip((YN - y0) / max(1e-6, y1 - y0), 0, 1)[..., None]
        seg = cs[i] * (1 - t) + cs[i + 1] * t
        out = np.where((YN >= y0)[..., None], seg, out)
    return out


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def cr(pts, n=6, closed=False):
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


def sline(pts, w, n=6, soft=0.6):
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def polys(lst, soft=0.6):
    im, d = _P._new()
    for pts in lst:
        if len(pts) >= 3:
            d.polygon(_P._p(pts), fill=255)
    return _P._arr(im, soft)


def ells(lst, soft=0.6):
    im, d = _P._new()
    for (cx, cy, rx, ry) in lst:
        d.ellipse([_P._px(cx - rx), (cy - ry) * U, _P._px(cx + rx), (cy + ry) * U], fill=255)
    return _P._arr(im, soft)


def lines_(lst, w, soft=0.6):
    im, d = _P._new()
    r = w * U / 2.0
    for P in lst:
        pp = _P._p(P)
        d.line(pp, fill=255, width=max(1, int(round(w * U))), joint='curve')
        for (x, y) in (pp[0], pp[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return _P._arr(im, soft)


def below(pts, bottom=1.1):
    """Mask of everything under a polyline profile (pts ordered by x)."""
    pts = list(pts)
    return poly(pts + [(pts[-1][0], bottom), (pts[0][0], bottom)])


def xs_full(n=60):
    return np.linspace(XMIN - 0.1, XMAX + 0.1, n)


def anoise(rng, sx, sy, octaves=3, pers=0.5):
    """Anisotropic value noise: sx cells per unit across, sy cells per unit down."""
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        g = rng.random((int(sy * H / U) + 2, int(sx * W / U) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= pers
        sx *= 2
        sy *= 2
    return out / tot


def tex(cv, m, n, amt):
    """Modulate brightness inside mask m by noise n (0..1)."""
    cv.img = np.clip(cv.img * (1 + (n - 0.5)[..., None] * 2 * amt * m[..., None]), 0, 1)


def strata(y0, y1, bands, rng=None, warp=0.0, scale=8, soft=0.012):
    t = (YN - y0) / max(1e-4, y1 - y0)
    if rng is not None and warp:
        t = t + (anoise(rng, scale, scale * 0.6, 2) - 0.5) * warp
    out = full3(bands[0][1])
    for i in range(1, len(bands)):
        b, c = bands[i]
        w = smooth(b - soft, b + soft, t)[..., None]
        out = out * (1 - w) + C(c) * w
    return out


def sun(cv, x, y, r, core='#fffdf0', halo='#ffd88a', glow=0.85, spread=5.0):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(halo, np.clip(1 - d / (r * spread * 2.4), 0, 1) ** 2.2 * glow * 0.8)
    cv.add(halo, np.clip(1 - d / (r * spread), 0, 1) ** 1.6 * glow)
    cv.over(core, ell(x, y, r, soft=1.6))


def mist(cv, y, h, col, a, rng, x0=None, x1=None, scale=7):
    x0 = XMIN if x0 is None else x0
    x1 = XMAX if x1 is None else x1
    n = noise(rng, scale, 3)
    m = np.clip(1 - np.abs(YN - y) / h, 0, 1) ** 1.5 * np.clip((n - 0.25) * 1.8, 0, 1)
    m = m * smooth(x0 - 0.1, x0 + 0.05, XN) * (1 - smooth(x1 - 0.05, x1 + 0.1, XN))
    cv.over(col, m * a)


def birds(cv, pts, s, col='#1a1a20', a=1.0, w=0.004):
    segs = []
    for (x, y) in pts:
        segs.append([(x - s, y - s * 0.2), (x - s * 0.5, y - s * 0.5), (x, y)])
        segs.append([(x, y), (x + s * 0.5, y - s * 0.5), (x + s, y - s * 0.2)])
    cv.over(col, lines_(segs, w) * a)


def reflect(cv, ym, mask, a=0.85, tint=None, ta=0.0, ripple=0.0, rng=None, dark=0.0):
    """Mirror everything above row ym into mask (below ym)."""
    yp = int(round(ym * (U - 1)))
    rows = np.arange(yp, H)
    src = np.clip(2 * yp - rows, 0, H - 1)
    ref = cv.img[src].copy()
    if ripple and rng is not None:
        n = anoise(rng, 4, 120, 2)[yp:]
        off = ((n - 0.5) * ripple * U).astype(np.int64)
        xs = np.clip(np.arange(W)[None, :] + off, 0, W - 1)
        ref = np.take_along_axis(ref, np.repeat(xs[..., None], 3, axis=2), axis=1)
    if tint is not None:
        ref = ref * (1 - ta) + C(tint) * ta
    if dark:
        ref = ref * (1 - dark)
    m = np.clip(mask[yp:], 0, 1)[..., None] * a
    cv.img[yp:] = cv.img[yp:] * (1 - m) + ref * m


def cylu(m, thr=0.5):
    """Per-row horizontal coordinate u in -1..1 across the mask (one object per row)."""
    mm = m > thr
    rows = mm.any(axis=1)
    left = mm.argmax(axis=1)
    right = W - 1 - mm[:, ::-1].argmax(axis=1)
    c = (left + right) / 2.0
    hw = np.maximum((right - left) / 2.0, 1.0)
    u = (np.arange(W)[None, :] - c[:, None]) / hw[:, None]
    u = np.clip(u, -1, 1).astype(np.float32)
    u[~rows] = 0
    return u


def litf(u, ang=-0.6):
    phi = np.arcsin(np.clip(u, -1, 1))
    return np.clip(np.cos(phi - ang), 0, 1)


def flatpaint(cv, m, col, outline=0.35, shadow=0.2, ow=0.006, sh_off=(0.008, 0.012)):
    cv.shape(m, col, bevel=0, gloss=0, shadow=shadow, outline=outline, grad=0, ow=ow, sh_off=sh_off)


def pine_pts(cx, base, h, w, tiers=5, rng=None, trunk=0.1):
    top = base - h
    R, L = [], []
    for i in range(1, tiers + 1):
        f = i / float(tiers)
        y = top + h * (1 - trunk) * f
        hw = w * 0.5 * (0.22 + 0.78 * f)
        jr = 1 + ((rng.random() - 0.5) * 0.35 if rng is not None else 0)
        jl = 1 + ((rng.random() - 0.5) * 0.35 if rng is not None else 0)
        R += [(cx + hw * jr, y), (cx + hw * 0.42, y - h * 0.035)]
        L += [(cx - hw * jl, y), (cx - hw * 0.42, y - h * 0.035)]
    tw = max(w * 0.06, 0.002)
    return [(cx, top)] + R[:-1] + [(cx + tw, base - h * trunk * 0.6), (cx + tw, base), (cx - tw, base),
                                    (cx - tw, base - h * trunk * 0.6)] + L[:-1][::-1]


def leafy(rng, cx, cy, r, n=9, sq=0.8):
    return [(cx + (rng.random() - 0.5) * r * 1.6, cy + (rng.random() - 0.5) * r * 1.2 * sq,
             r * (0.35 + 0.3 * rng.random()), r * (0.3 + 0.25 * rng.random()) * sq) for _ in range(n)]


def godrays(cv, x0s, slope, w, col, a, y0=0.0, y1=1.0, mask=None):
    m = Z()
    for x0 in x0s:
        m = np.maximum(m, np.exp(-((XN - x0 - (YN - y0) * slope) / w) ** 2))
    m = m * smooth(y0 - 0.05, y0 + 0.15, YN) * (1 - smooth(y1 - 0.25, y1, YN))
    if mask is not None:
        m = m * mask
    cv.add(col, m * a)


# ============================================================== 1  Grand Canyon (late afternoon, South Rim)
GC = [(0.0, '#e4dac0'), (0.06, '#d0a874'), (0.20, '#aa4a2c'), (0.50, '#9a9074'), (0.60, '#a64e32'),
      (0.80, '#5e4c46'), (0.90, '#3c3737')]


def butte(xc, base, h, w, rng, tiers=4, topw=0.3):
    hs = rng.dirichlet(np.ones(tiers) * 1.6) * h
    xs_ = np.linspace(w, w * topw, tiers + 1)
    L = [(xc - w * 1.05, base)]
    R = [(xc + w * 1.05 * (0.8 + 0.4 * rng.random()), base)]
    y = base
    for i in range(tiers):
        th = hs[i]
        x_in = xs_[i + 1]
        jl = 1 + (rng.random() - 0.5) * 0.3
        jr = 1 + (rng.random() - 0.5) * 0.3
        sl = 0.2 + 0.3 * rng.random()
        L += [(xc - x_in * jl, y - th * sl), (xc - x_in * jl * 0.95, y - th)]
        R += [(xc + x_in * jr, y - th * sl), (xc + x_in * jr * 0.95, y - th)]
        y -= th
    if rng.random() < 0.35:        # pointed capstone (Zoroaster / Brahma style)
        L.append((xc + (rng.random() - 0.5) * w * topw * 0.6, y - h * (0.06 + 0.06 * rng.random())))
    return L, R


def _gc_specs(rng, x0, x1, wm, rmin, rmax, tiers, topw=(0.2, 0.5), skip=None):
    out = []
    x = x0
    while x < x1:
        w = wm * (0.6 + 0.8 * rng.random())
        xc = x + w
        if skip is None or not (skip[0] < xc < skip[1]):
            out.append((xc, w, rmin + (rmax - rmin) * rng.random(), tiers, topw[0] + (topw[1] - topw[0]) * rng.random()))
        x += w * (1.4 + 1.2 * rng.random())
    return out


def _gc_layer(cv, rng, top, floor, specs, haze, hc, ol, mass_band=True, bands=GC):
    pl, rh = [], []
    for (xc, w, r, tiers, topw) in specs:
        h = (floor + 0.01) - (top + r * (floor - top))
        L, R = butte(xc, floor + 0.01, h, w, rng, tiers, topw)
        pl.append(L + R[::-1])
        rh.append([(xc + 0.2 * w, floor + 0.02)] + R + [(xc + 0.2 * w, R[-1][1])])
    m = polys(pl)
    if mass_band:
        xs = xs_full(48)
        ym = floor - (floor - top) * 0.2
        ln = [(x, ym + (rng.random() - 0.5) * (floor - top) * 0.1) for x in xs]
        m = union(m, below(ln))
    col = strata(top, floor + (floor - top) * 0.1, bands, rng, warp=0.035, scale=9)
    cv.shape(m, col, bevel=0.004, depth=0.6, gloss=0.0, shadow=0.25, outline=ol, grad=0, ambient=0.8, ow=0.006)
    tex(cv, m, noise(rng, 40, 2), 0.09)
    sh = blur(polys(rh), 0.004)
    cv.over('#4b3456', sh * m * 0.42)
    cv.add('#ffa860', m * (1 - sh) * 0.10)
    cv.over('#3a2a48', m * smooth(top + 0.55 * (floor - top), floor + 0.08, YN) * 0.28)
    if haze:
        cv.over(hc, m * haze)
    return m


def _juniper(cv, rng, x, base, s):
    tr = [[(x, base), (x + 0.02 * s, base - 0.12 * s), (x - 0.03 * s, base - 0.25 * s), (x + 0.04 * s, base - 0.4 * s)],
          [(x - 0.01 * s, base - 0.2 * s), (x - 0.12 * s, base - 0.3 * s), (x - 0.15 * s, base - 0.38 * s)],
          [(x + 0.03 * s, base - 0.33 * s), (x + 0.15 * s, base - 0.38 * s), (x + 0.22 * s, base - 0.36 * s)]]
    cv.shape(lines_(tr, 0.022 * s), '#9a8e80', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=0.005)
    fol = []
    for (cx, cy, r) in ((x + 0.04 * s, base - 0.45 * s, 0.09 * s), (x - 0.14 * s, base - 0.41 * s, 0.07 * s),
                        (x + 0.21 * s, base - 0.41 * s, 0.07 * s), (x - 0.04 * s, base - 0.5 * s, 0.07 * s)):
        fol += leafy(rng, cx, cy, r, 7)
    fm = ells(fol)
    cv.shape(fm, '#3e5434', bevel=0.008, gloss=0.1, shadow=0.3, outline=0.45, ow=0.005)
    tex(cv, fm, noise(rng, 70, 2), 0.18)


def _gc_icon(cv):
    rng = cv.rng
    cv.fill(stops([(0, '#2c68c0'), (0.34, '#b4d2ea')]))
    far = below([(x, 0.315) for x in xs_full(8)])
    cv.flat(far, hz(strata(0.315, 0.5, GC), '#a8a4c8', 0.35))
    L, R = butte(0.5, 0.70, 0.33, 0.15, rng, 4, 0.32)
    tm = poly(L + R[::-1])
    cv.shape(tm, hz(strata(0.37, 0.72, GC, rng, 0.03), '#b0a8c8', 0.12), bevel=0.006, gloss=0, outline=0.3, grad=0)
    cv.over('#4b3456', tm * smooth(0.52, 0.58, XN) * 0.4)
    wb = [(0.0, '#e6dcc2'), (0.05, '#d4aa74'), (0.17, '#ae4a2a'), (0.42, '#a09678'), (0.52, '#a84c30'),
          (0.66, '#4a403e')]
    gorge = poly([(0.36, 0.80), (0.64, 0.80), (0.60, 1.1), (0.40, 1.1)])
    cv.flat(gorge, '#3e3636')
    cv.shape(sline([(0.47, 1.05), (0.49, 0.95), (0.53, 0.88), (0.52, 0.82)], 0.035), '#5e8a5a', bevel=0.01, gloss=0.4,
             shadow=0, outline=0.4)
    lw = poly([(XMIN, 0.37), (0.13, 0.37), (0.14, 0.44), (0.21, 0.47), (0.22, 0.58), (0.30, 0.61), (0.31, 0.72),
               (0.38, 0.76), (0.44, 0.94), (0.44, 1.1), (XMIN, 1.1)])
    rw = poly([(XMAX, 0.39), (0.86, 0.39), (0.85, 0.46), (0.79, 0.49), (0.78, 0.59), (0.71, 0.63), (0.70, 0.73),
               (0.63, 0.77), (0.56, 0.94), (0.56, 1.1), (XMAX, 1.1)])
    col = strata(0.37, 0.97, wb, rng, 0.02)
    cv.shape(lw, col, bevel=0.01, gloss=0.05, outline=0.55, grad=0, ambient=0.75)
    cv.shape(rw, col, bevel=0.01, gloss=0.05, outline=0.55, grad=0, ambient=0.75)
    cv.over('#3a2a50', rw * 0.38)
    cv.add('#ffb070', lw * 0.08)
    return fin(cv, 'jade')


@reg
def hz_nw_grand_canyon():
    cv = Canvas(6101)
    if MODE == 'icon':
        return _gc_icon(cv)
    rng = cv.rng
    cv.fill(stops([(0, '#4a7ac0'), (0.16, '#90b2d8'), (0.26, '#ecdcc0'), (0.30, '#f6dcb2')]))
    n = anoise(rng, 2.5, 12, 3)
    cv.over('#fff4e4', np.clip((n - 0.58) * 3, 0, 1) * 0.45 * (1 - smooth(0.12, 0.26, YN)))
    sun(cv, -0.32, 0.12, 0.03, halo='#ffd8a0', glow=0.5, spread=7)
    # North Rim: a flat blue-violet plateau line
    rim = below([(x, 0.284 + 0.002 * math.sin(x * 17)) for x in xs_full(80)])
    cv.flat(rim, hz(strata(0.284, 0.34, GC), '#a69ac0', 0.62))
    hc = '#a8a0c4'
    _gc_layer(cv, rng, 0.293, 0.36, _gc_specs(rng, XMIN - 0.1, XMAX + 0.05, 0.045, 0.05, 0.6, 2), 0.6, hc, 0.0)
    _gc_layer(cv, rng, 0.300, 0.44, _gc_specs(rng, XMIN - 0.15, XMAX + 0.05, 0.065, 0.02, 0.5, 3), 0.46, hc, 0.08)
    _gc_layer(cv, rng, 0.312, 0.57, _gc_specs(rng, XMIN - 0.2, XMAX + 0.05, 0.085, 0.02, 0.45, 3), 0.32, hc, 0.15)
    sp = _gc_specs(rng, XMIN - 0.25, XMAX + 0.05, 0.11, 0.08, 0.4, 4, skip=(0.36, 0.66))
    sp.append((0.51, 0.15, 0.0, 5, 0.22))       # the great temple-butte in the middle
    _gc_layer(cv, rng, 0.325, 0.745, sp, 0.16, hc, 0.25)
    # inner gorge: dark schist walls with the green Colorado far below
    far_w = below([(x, 0.716 + (rng.random() - 0.5) * 0.012) for x in np.linspace(0.12, 0.9, 30)])
    far_w = far_w * smooth(0.1, 0.2, XN) * (1 - smooth(0.82, 0.92, XN))
    cv.shape(far_w, strata(0.71, 0.82, [(0, '#6a5850'), (0.4, '#4a403e'), (0.8, '#363032')]), bevel=0.004,
             gloss=0, outline=0.2, grad=0, ambient=0.8)
    tex(cv, far_w, anoise(rng, 60, 20, 2), 0.15)
    riv = sline([(0.22, 0.806), (0.34, 0.796), (0.46, 0.80), (0.58, 0.794), (0.72, 0.80), (0.82, 0.796)], 0.011)
    cv.shape(riv, '#5c7656', bevel=0.003, gloss=0.3, shadow=0, outline=0.3)
    cv.add('#c8e0c0', sline([(0.30, 0.794), (0.44, 0.797), (0.56, 0.791)], 0.003) * 0.4)
    near_w = below([(x, 0.812 + (rng.random() - 0.5) * 0.014) for x in np.linspace(XMIN - 0.1, XMAX + 0.1, 40)])
    cv.shape(near_w, strata(0.81, 1.0, [(0, '#8c7a62'), (0.15, '#a24e32'), (0.6, '#5e4c46')], rng, 0.05), bevel=0.005,
             gloss=0, outline=0.3, grad=0, ambient=0.8)
    cv.over('#3a2a48', near_w * 0.25)
    # near promontories framing the view
    _gc_layer(cv, rng, 0.36, 1.03, [(-0.36, 0.60, 0.12, 5, 0.6), (1.36, 0.60, 0.18, 5, 0.6)], 0.0, hc, 0.4,
              mass_band=False)
    # South Rim foreground: limestone ledge and a gnarled juniper (side strip)
    if WIDE:
        ledge = poly([(XMIN - 0.05, 0.78), (-0.16, 0.80), (-0.06, 0.86), (0.02, 0.93), (0.07, 1.02), (XMIN - 0.05, 1.02)])
        cv.shape(ledge, vgrad('#e2d4b4', '#9c8a70', 0.78, 1.0), bevel=0.01, gloss=0.1, outline=0.5, grad=0)
        tex(cv, ledge, noise(rng, 30, 2), 0.12)
        _juniper(cv, rng, -0.14, 0.82, 0.55)
    return fin(cv)


# ============================================================== 2  Monument Valley (sunset)
def _mitten(xc, base, w, h, thumb=True, mesa=False):
    tal = h * (0.30 if mesa else 0.36)
    cb = base - tal
    top = base - h
    if mesa:
        block = spoly([(xc - w / 2, cb + 0.03), (xc - w / 2 + w * 0.03, cb - (cb - top) * 0.5),
                       (xc - w / 2 + w * 0.06, top + h * 0.04), (xc - w / 2 + w * 0.14, top), (xc, top + h * 0.006),
                       (xc + w / 2 - w * 0.16, top + h * 0.012), (xc + w / 2 - w * 0.05, top + h * 0.08),
                       (xc + w / 2 - w * 0.01, cb - (cb - top) * 0.45), (xc + w / 2, cb + 0.03), (xc, cb + 0.04)], 3)
    else:
        block = spoly([(xc - w / 2, cb + 0.03), (xc - w / 2 + w * 0.02, cb - (cb - top) * 0.5),
                       (xc - w / 2 + w * 0.05, top + h * 0.05), (xc - w / 2 + w * 0.16, top), (xc + w * 0.05, top + h * 0.004),
                       (xc + w / 2 - w * 0.12, top + h * 0.01), (xc + w / 2 - w * 0.03, top + h * 0.06),
                       (xc + w / 2 - w * 0.01, cb - (cb - top) * 0.5), (xc + w / 2, cb + 0.03), (xc, cb + 0.04)], 3)
    parts = [block]
    tx = xc + w / 2 + w * 0.26
    if thumb:
        tw = w * 0.15
        tt = top + h * 0.13
        parts.append(spoly([(tx - tw / 2, cb + 0.02), (tx - tw * 0.42, tt + h * 0.2), (tx - tw * 0.3, tt + 0.006),
                            (tx, tt - 0.002), (tx + tw * 0.3, tt + 0.008), (tx + tw * 0.45, tt + h * 0.2),
                            (tx + tw / 2, cb + 0.02)], 4))
    right = (tx + w * 0.30) if thumb else (xc + w * 0.75)
    talus = spoly([(xc - w * 0.98, base + 0.004), (xc - w * 0.7, base - tal * 0.3), (xc - w * 0.52, cb - 0.004),
                   (xc, cb - tal * 0.05), (right - w * 0.2, cb), (right, base - tal * 0.35),
                   (right + w * 0.35, base + 0.004)], 5)
    return union(*parts), talus, top, cb


def _paint_butte(cv, rng, cliff, talus, top, cb, base, lit=1.0, sil=False):
    if sil:
        cv.shape(union(cliff, talus), vgrad('#6a2a1c', '#3e1a14', top, base), bevel=0.006, gloss=0.05, shadow=0,
                 outline=0.55, grad=0)
        cv.add('#ffb070', cliff * smooth(0.02, -0.02, XN - 0.0) * 0.0)
        return
    tcol = vgrad('#d8945a', '#b0683c', cb, base)
    cv.shape(talus, tcol, bevel=0.006, gloss=0.02, shadow=0.15, outline=0.3, grad=0, ambient=0.8)
    gul = anoise(rng, 70, 6, 2)
    cv.mul(talus * np.clip((gul - 0.55) * 4, 0, 1), 0.25)
    ccol = strata(top, cb, [(0, '#6c3a26'), (0.07, '#a8442a'), (0.5, '#a03c22'), (1.0, '#8c3420')])
    cv.shape(cliff, ccol, bevel=0.008, depth=0.8, gloss=0.03, shadow=0.15, outline=0.45, grad=0, ambient=0.7)
    st = anoise(rng, 110, 5, 2)
    cv.mul(cliff * np.clip((st - 0.5) * 3, 0, 1), 0.22)
    u = cylu(cliff)
    cv.over('#4a2030', cliff * smooth(0.25, 0.95, u) * 0.45)
    cv.add('#ff7a3a', cliff * lit * 0.16)
    cv.over('#5a3a50', talus * smooth(cb + (base - cb) * 0.45, base, YN) * 0.35)


@reg
def hz_nw_monument_valley():
    cv = Canvas(6102)
    rng = cv.rng
    if MODE == 'icon':
        cv.fill(stops([(0, '#a83c34'), (0.35, '#e8743c'), (0.62, '#fbb45a'), (0.74, '#ffe0a0')]))
        sun(cv, 0.5, 0.74, 0.06, core='#fff4d0', halo='#ffc070', glow=0.7, spread=4)
        cv.flat(below([(x, 0.735 + 0.004 * math.sin(x * 9)) for x in xs_full(20)]), vgrad('#7a3a22', '#3a1a12', 0.73, 1))
        for (xc, w, h) in ((0.29, 0.22, 0.44), (0.66, 0.20, 0.42)):
            cl, ta, top, cb = _mitten(xc, 0.75, w, h)
            _paint_butte(cv, rng, cl, ta, top, cb, 0.75, sil=True)
            cv.add('#ffb070', cl * smooth(0.6, 1.0, -cylu(cl)) * 0.35)
        return fin(cv, 'jade')
    hor = 0.64
    cv.fill(stops([(0, '#6e9ccc'), (0.30, '#a6c4dc'), (0.52, '#ecd8c4'), (hor, '#f8d4ac')]))
    n = anoise(rng, 3, 9, 3)
    cl = np.clip((n - 0.6) * 3, 0, 1) * smooth(0.08, 0.2, YN) * (1 - smooth(0.4, 0.55, YN))
    cv.over('#f8c4b0', cl * 0.6)
    cv.over('#c49cb4', cl * smooth(0.5, 0.7, n) * 0.3)
    # distant mesas on the horizon
    far = Z()
    for (x0, x1, h) in ((-0.30, -0.02, 0.05), (0.30, 0.42, 0.025), (0.97, 1.32, 0.06), (0.60, 0.72, 0.02)):
        far = union(far, poly([(x0, hor + 0.005), (x0 + 0.02, hor - h), (x1 - 0.02, hor - h), (x1, hor + 0.005)]))
    cv.flat(far, '#a8848c')
    # the plain
    cv.over(vgrad('#d4844c', '#a8542e', hor, 1.0), band(hor, 1.1))
    tex(cv, band(hor, 1.1), anoise(rng, 8, 30, 3), 0.08)
    # the three buttes: West Mitten, East Mitten, Merrick Butte
    for (xc, w, h, th, mesa) in ((0.15, 0.125, 0.39, True, False), (0.50, 0.12, 0.36, True, False),
                                 (0.84, 0.20, 0.28, False, True)):
        cl_, ta, top, cb = _mitten(xc, hor + 0.008, w, h, th, mesa)
        _paint_butte(cv, rng, cl_, ta, top, cb, hor + 0.008)
    # a hogan far off
    hg = union(pie(0.33, 0.672, 0.016, 180, 360), rect(0.314, 0.671, 0.346, 0.676))
    cv.shape(hg, '#9a6440', bevel=0.004, gloss=0.1, shadow=0.2, outline=0.4, ow=0.003)
    cv.flat(rect(0.326, 0.664, 0.332, 0.675), '#2a1810')
    # dirt track
    tr = poly(cr([(0.40, 1.04), (0.44, 0.90), (0.42, 0.80), (0.468, 0.70), (0.476, 0.70), (0.44, 0.80), (0.48, 0.90),
                  (0.56, 1.04)], 5))
    cv.over(vgrad('#e2aa78', '#c88a5a', 0.7, 1.0), tr * 0.75)
    # sagebrush with long evening shadows
    shp, bus = [], []
    for i in range(70):
        y = 0.68 + 0.34 * rng.random() ** 1.4
        x = XMIN + (XMAX - XMIN) * rng.random()
        t = (y - hor) / (1 - hor)
        if 0.30 + (1 - t) * 0.17 < x < 0.68 - (1 - t) * 0.17:
            continue
        s = 0.006 + 0.04 * t
        shp.append([(x - s * 0.6, y), (x + s * 0.6, y), (x + s * 4.0, y - s * 0.55), (x + s * 3.2, y - s * 0.8)])
        bus += leafy(rng, x, y - s * 0.45, s * 0.9, 5, 0.7)
    cv.mul(blur(polys(shp), 0.002), 0.35)
    bm = ells(bus)
    cv.shape(bm, '#8c9270', bevel=0.004, gloss=0.1, shadow=0, outline=0.4, ow=0.004)
    tex(cv, bm, noise(rng, 90, 2), 0.2)
    cv.add('#ffb070', bm * 0.08)
    return fin(cv)


# ============================================================== 3  Bear Lodge / Devils Tower (dusk)
BL_PROF = [(0.25, 0.645), (0.31, 0.605), (0.345, 0.53), (0.358, 0.42), (0.37, 0.30), (0.383, 0.205), (0.405, 0.172),
           (0.50, 0.160), (0.592, 0.168), (0.617, 0.19), (0.630, 0.29), (0.642, 0.41), (0.656, 0.53), (0.69, 0.605),
           (0.75, 0.645)]


def _tower(cv, rng, prof, k=13, warm=0.3):
    m = spoly(prof, 5)
    u = cylu(m)
    phi = np.arcsin(u)
    l = litf(u, -0.7)
    st = anoise(rng, 40, 4, 3)
    base = full3('#a59b87')
    base = np.where((st > 0.62)[..., None], hz(base, '#97704a', 0.6), base)
    base = np.where((st < 0.33)[..., None], hz(base, '#7c8460', 0.45), base)
    groove = smooth(0.55, 0.95, np.cos(2 * k * phi + (anoise(rng, 8, 2, 2) - 0.5) * 1.2))
    shade = (0.38 + 0.75 * l) * (1 - 0.42 * groove)
    col = np.clip(base * shade[..., None], 0, 1)
    cv.shape(m, col, bevel=0, gloss=0, shadow=0.25, outline=0.5, grad=0, ow=0.007)
    cv.add('#ffb460', m * l * warm)
    cv.over('#26304c', m * smooth(0.2, 1.0, u) * 0.3)
    ys = [p[1] for p in prof]
    top = min(ys)
    cap = m * (1 - smooth(top + 0.004, top + 0.016, YN))
    cv.over('#8a8a5a', cap * 0.6)
    return m


@reg
def hz_nw_bear_lodge():
    cv = Canvas(6103)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        prof = [(0.5 + (x - 0.5) * 1.3, 0.27 + (y - 0.16) * 1.12) for (x, y) in BL_PROF]
        hor = 0.80
    else:
        prof = BL_PROF
        hor = 0.66
    cv.fill(stops([(0, '#10173e'), (0.22, '#25336c'), (0.42, '#5e5c8e'), (0.56, '#c88c84'), (hor, '#f2b47c')]))
    # stars and the Pleiades
    sx = [(randx(rng), rng.random() * 0.4) for _ in range(40 if not ic else 0)]
    if sx:
        cv.add('#ffffff', ells([(x, y, 0.0018, 0.0018) for (x, y) in sx]) * 0.6 * (1 - smooth(0.2, 0.42, YN)))
    px, py, ps = (0.79, 0.12, 0.9) if not ic else (0.76, 0.15, 1.5)
    PL = [(0, 0), (0.035, 0.004), (0.037, -0.010), (-0.016, 0.017), (-0.036, 0.007), (-0.022, -0.014), (-0.031, -0.028)]
    pm = ells([(px + a * ps, py + b * ps, 0.0045 * ps, 0.0045 * ps) for (a, b) in PL])
    cv.glow(pm, '#a8c4ff', 0.012, 0.9)
    cv.add('#ffffff', pm)
    # low distant ridges
    cv.flat(below([(x, hor - 0.012 + 0.008 * math.sin(x * 7 + 1)) for x in xs_full(30)]), '#3e3a58')
    # the wooded hill under the tower
    if ic:
        hill = below([(XMIN - 0.1, 0.86), (0.1, 0.80), (0.32, 0.74), (0.5, 0.72), (0.68, 0.74), (0.9, 0.80), (XMAX + 0.1, 0.86)])
    else:
        hill = below([(XMIN - 0.1, 0.71), (0.05, 0.68), (0.28, 0.615), (0.5, 0.60), (0.72, 0.615), (0.95, 0.68),
                      (XMAX + 0.1, 0.71)])
    cv.shape(hill, vgrad('#a46646', '#6a3e2e', 0.6, 0.9), bevel=0.01, gloss=0, outline=0.3, grad=0)
    tm = _tower(cv, rng, prof, 13 if not ic else 10)
    # boulder apron
    tb = max(p[1] for p in prof)
    bl = []
    for _ in range(160 if not ic else 50):
        x = 0.5 + (rng.random() - 0.5) * (0.56 if not ic else 0.7)
        y = tb - 0.03 + rng.random() * 0.045
        s = 0.006 + 0.01 * rng.random() if not ic else 0.012 + 0.012 * rng.random()
        a = rng.random() * 3
        bl.append([(x + s * math.cos(a + k * 1.6), y + s * 0.6 * math.sin(a + k * 1.6)) for k in range(4)])
    bm = polys(bl)
    cv.shape(bm, '#948e84', bevel=0.003, gloss=0.1, shadow=0.2, outline=0.4, ow=0.004)
    cv.add('#ffb460', bm * 0.08)
    # ponderosa pines
    pp = []
    nps = 220 if not ic else 40
    for _ in range(nps):
        x = randx(rng) if not ic else rng.random()
        y = (tb + 0.005 + rng.random() * 0.10) if not ic else (tb + 0.02 + rng.random() * 0.12)
        if abs(x - 0.5) < 0.2 and y < tb + 0.02:
            continue
        s = (0.035 + 0.05 * (y - tb) / 0.1) if not ic else 0.07
        pp.append((y, pine_pts(x, y, s, s * 0.5, 4, rng)))
    pp.sort(key=lambda t: t[0])
    for chunk in (pp[:len(pp) // 2], pp[len(pp) // 2:]):
        pm2 = polys([p for _, p in chunk])
        cv.shape(pm2, '#26432c', bevel=0.004, gloss=0.08, shadow=0.25, outline=0.45, ow=0.004)
        cv.add('#d09a50', pm2 * smooth(0.6, 0.0, XN) * 0.1)
    if ic:
        return fin(cv, 'jade')
    # prairie, river and cottonwoods
    pr = below([(x, 0.745 + 0.01 * math.sin(x * 6) + (rng.random() - 0.5) * 0.004) for x in xs_full(50)])
    cv.shape(pr, vgrad('#d0b470', '#8a7040', 0.74, 1.0), bevel=0.004, gloss=0, outline=0.25, grad=0)
    tex(cv, pr, anoise(rng, 30, 60, 2), 0.1)
    riv = sline([(XMIN - 0.1, 0.87), (-0.05, 0.835), (0.18, 0.82), (0.42, 0.85), (0.62, 0.905), (0.88, 0.875),
                 (1.05, 0.835), (XMAX + 0.1, 0.83)], 0.022)
    cv.shape(riv, vgrad('#9a88a8', '#4e4870', 0.8, 0.95), bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    cv.add('#ffd0a0', riv * np.clip((anoise(rng, 4, 60, 2) - 0.55) * 3, 0, 1) * 0.5)
    for (x, y, s) in ((-0.17, 0.82, 0.10), (0.02, 0.80, 0.07), (0.93, 0.83, 0.08), (1.14, 0.80, 0.11)):
        tr = lines_([[(x, y + 0.02), (x - 0.005, y - s * 0.6)], [(x, y - s * 0.3), (x + s * 0.4, y - s * 0.8)]], 0.008)
        cv.shape(tr, '#4a3a30', bevel=0.003, gloss=0, shadow=0.2, outline=0.4, ow=0.004)
        lm = ells(leafy(rng, x + s * 0.1, y - s * 0.95, s * 0.75, 12))
        cv.shape(lm, '#8a9448', bevel=0.008, gloss=0.1, shadow=0.25, outline=0.45, ow=0.005)
        tex(cv, lm, noise(rng, 70, 2), 0.2)
        cv.add('#ffc070', lm * smooth(x + s * 0.5, x - s * 0.6, XN) * 0.15)
    return fin(cv)


# ============================================================== 4  Giant Sequoias (morning in the grove)
def _trunk_pts(xb, base, wb, xt, top, wt, flare=0.45, n=14):
    L, R = [], []
    for i in range(n + 1):
        t = i / float(n)
        y = base + (top - base) * t
        x = xb + (xt - xb) * t
        w = (wb + (wt - wb) * t) * (1 + flare * max(0.0, 1 - t / 0.13) ** 2)
        L.append((x - w / 2, y))
        R.append((x + w / 2, y))
    return L + R[::-1]


def _sequoia(cv, rng, xb, base, wb, haze=0.0, hc='#c8d8b0', top=-0.05, scar=False, outline=0.45):
    xt = 0.5 + (xb - 0.5) * 0.82
    m = poly(_trunk_pts(xb, base, wb, xt, top, wb * 0.58))
    u = cylu(m)
    l = litf(u, -0.75)
    fur = anoise(rng, 150 / max(wb, 0.05) * 0.12, 1.6, 3)
    ridge_ = smooth(0.42, 0.68, fur)
    bark = hz('#4e2416', '#b25a34', ridge_[..., None] * 0.9)
    bark = bark * (0.45 + 0.75 * l)[..., None]
    cv.shape(m, np.clip(hz(bark, hc, haze), 0, 1), bevel=0, gloss=0, shadow=0.3 * (1 - haze), outline=outline * (1 - haze),
             grad=0, ow=0.007)
    cv.add('#ffd890', m * smooth(-0.2, -0.85, u) * 0.22 * (1 - haze))
    if scar:
        sc = spoly([(xb - wb * 0.05, base + 0.01), (xb - wb * 0.12, base - 0.12), (xb + wb * 0.02, base - 0.24),
                    (xb + wb * 0.14, base - 0.13), (xb + wb * 0.22, base + 0.01)], 4) * m
        cv.over('#141010', sc * 0.92)
        cv.add('#5a4a40', sc * smooth(0.5, 0.8, anoise(rng, 60, 8, 2)) * 0.5)
    return m


def _fern(rng, cx, base, s):
    out = []
    for k in range(7):
        a = math.radians(-160 + k * 23 + (rng.random() - 0.5) * 10)
        L = s * (0.7 + 0.3 * rng.random())
        pts_l, pts_r = [], []
        for i in range(9):
            t = i / 8.0
            px = cx + math.cos(a) * L * t
            py = base + math.sin(a) * L * t + (t * t) * L * 0.35
            wv = s * 0.09 * math.sin(math.pi * min(1, t * 1.15)) * (1.25 if i % 2 else 0.7)
            nx, ny = -math.sin(a), math.cos(a)
            pts_l.append((px + nx * wv, py + ny * wv))
            pts_r.append((px - nx * wv, py - ny * wv))
        out.append(pts_l + pts_r[::-1])
    return out


@reg
def hz_nw_giant_sequoias():
    cv = Canvas(6104)
    rng = cv.rng
    ic = MODE == 'icon'
    cv.fill(stops([(0, '#e8f0d0'), (0.35, '#b8d0a0'), (0.75, '#7a9a6c'), (1.0, '#4e6a48')]))
    # canopy far above: clumps of blue-green with bright sky gaps
    cn = noise(rng, 7, 4)
    can = np.clip((cn - 0.42) * 4, 0, 1) * (1 - smooth(0.08, 0.30, YN))
    cv.over('#4a6a58', can * 0.85)
    cv.over('#2e4a3e', can * smooth(0.6, 0.85, cn) * 0.6)
    hc = '#d4e2bc'
    if ic:
        _sequoia(cv, rng, 0.08, 0.92, 0.1, haze=0.55, hc=hc)
        _sequoia(cv, rng, 0.92, 0.90, 0.1, haze=0.5, hc=hc)
        cv.over('#e8f0c8', band(0.55, 0.95) * smooth(0.5, 0.95, YN) * 0.4)
        cv.over(vgrad('#6a7a40', '#3e4a2a', 0.86, 1.0), band(0.86, 1.1))
        for (x, w) in ((0.20, 0.17), (0.79, 0.15), (0.50, 0.23)):
            _sequoia(cv, rng, x, 0.95, w, top=-0.1)
        fm = poly(pine_pts(0.36, 0.95, 0.15, 0.075, 4, rng))
        cv.shape(fm, '#244a2c', bevel=0.006, gloss=0.1, shadow=0.3, outline=0.6)
        cv.over('#d8f0a0', band(0.0, 1.0) * 0.0)
        godrays(cv, [0.05, 0.32, 0.62], 0.45, 0.035, '#fff4c8', 0.18)
        return fin(cv, 'jade')
    # far ghost trunks in the mist
    for (x, w) in ((-0.20, 0.05), (0.02, 0.045), (0.33, 0.05), (0.68, 0.045), (1.02, 0.05), (1.20, 0.04)):
        _sequoia(cv, rng, x, 0.74, w, haze=0.72, hc=hc, outline=0)
    mist(cv, 0.70, 0.12, '#eef4dc', 0.6, rng)
    for (x, w) in ((-0.08, 0.08), (0.40, 0.075), (0.97, 0.085)):
        _sequoia(cv, rng, x, 0.80, w, haze=0.45, hc=hc, outline=0.1)
    # forest floor
    fl = below([(x, 0.79 + (rng.random() - 0.5) * 0.01) for x in xs_full(40)])
    cv.over(vgrad('#8a7048', '#4a3424', 0.79, 1.0), fl)
    tex(cv, fl, anoise(rng, 40, 80, 2), 0.15)
    # dogwoods in flower
    for (x, y, s) in ((0.30, 0.71, 0.09), (0.74, 0.69, 0.08), (-0.16, 0.70, 0.08), (1.12, 0.71, 0.09)):
        br = [[(x, y + 0.08), (x - 0.01, y), (x - s, y - 0.02)], [(x - 0.01, y + 0.02), (x + s, y - 0.01)],
              [(x - 0.005, y - 0.01), (x + s * 0.4, y - 0.06)]]
        cv.shape(lines_(br, 0.005), '#4a3a30', bevel=0, gloss=0, shadow=0.1, outline=0.3, ow=0.003)
        fl_ = []
        for _ in range(26):
            fx = x + (rng.random() - 0.5) * s * 2.2
            fy = y - 0.02 + (rng.random() - 0.5) * 0.06
            r = 0.006
            fl_ += [(fx - r * 0.6, fy, r * 0.6, r * 0.45), (fx + r * 0.6, fy, r * 0.6, r * 0.45),
                    (fx, fy - r * 0.6, r * 0.45, r * 0.6), (fx, fy + r * 0.6, r * 0.45, r * 0.6)]
        fm = ells(fl_)
        cv.shape(fm, '#fbf6ea', bevel=0.002, gloss=0.2, shadow=0.15, outline=0.25, ow=0.003)
    # the three giants
    _sequoia(cv, rng, 0.20, 0.84, 0.13)
    _sequoia(cv, rng, 0.86, 0.83, 0.11)
    _sequoia(cv, rng, 0.56, 0.88, 0.21, scar=True)
    godrays(cv, [-0.25, -0.02, 0.22, 0.45, 0.72, 1.0], 0.5, 0.03, '#fff0c0', 0.22)
    mist(cv, 0.86, 0.06, '#e8f0d4', 0.35, rng)
    # ferns
    fr = []
    for _ in range(26):
        x = randx(rng)
        y = 0.86 + rng.random() * 0.1
        fr += _fern(rng, x, y, 0.05 + 0.04 * rng.random())
    fm = polys(fr)
    cv.shape(fm, '#4e8a3a', bevel=0.003, gloss=0.15, shadow=0.25, outline=0.4, ow=0.003)
    cv.add('#e8ff90', fm * smooth(0.95, 0.85, YN) * 0.12)
    # the fallen giant: log with its root plate standing on end (left)
    if WIDE:
        rp = poly([(-0.11 + 0.11 * math.cos(a) * (0.85 + 0.3 * rng.random()),
                    0.79 + 0.20 * math.sin(a) * (0.88 + 0.22 * rng.random())) for a in np.linspace(0, 6.2, 28)])
        cv.shape(rp, vgrad('#7a5a3e', '#3a2618', 0.6, 1.0), bevel=0.02, depth=1.2, gloss=0.05, shadow=0.35, outline=0.55)
        cl_ = np.clip((noise(rng, 30, 3) - 0.5) * 3, 0, 1)
        cv.over('#5a4a30', rp * cl_ * 0.6)
        rl = []
        for k in range(12):
            a0 = rng.random() * 6.28
            rl.append(cr([(-0.11 + 0.02 * math.cos(a0), 0.79 + 0.04 * math.sin(a0)),
                           (-0.11 + 0.06 * math.cos(a0 + 0.4), 0.79 + 0.11 * math.sin(a0 + 0.4)),
                           (-0.11 + 0.1 * math.cos(a0 + 0.2), 0.79 + 0.18 * math.sin(a0 + 0.2))], 5))
        rlm = lines_(rl, 0.006) * rp
        cv.shape(rlm, '#8a6a4a', bevel=0.002, gloss=0.2, shadow=0.3, outline=0.4, ow=0.003)
        cv.over('#4a6a30', rp * np.clip((noise(rng, 40, 2) - 0.68) * 5, 0, 1) * 0.7)
        tex(cv, rp, noise(rng, 90, 2), 0.25)
        lg = poly([(-0.08, 0.86), (0.08, 0.90), (0.24, 0.95), (0.30, 1.05), (-0.08, 1.05)])
        cv.shape(lg, vgrad('#b4643a', '#5a2c1a', 0.86, 1.02), bevel=0.02, gloss=0.08, shadow=0.35, outline=0.55)
        tex(cv, lg, anoise(rng, 8, 120, 2), 0.18)
    return fin(cv)


# ============================================================== 5  Great Geysir (grey Iceland, sun breaking)
def _jet(cv, rng, x, y0, y1, w0, w1, drift=0.05, top_spread=1.0):
    es = []
    for i in range(70):
        t = i / 69.0
        y = y0 + (y1 - y0) * t
        w = w0 + (w1 - w0) * t ** 1.4
        xx = x + drift * t ** 2 + (rng.random() - 0.5) * w * 0.25
        es.append((xx, y, w * (0.8 + 0.4 * rng.random()), w * 0.9))
    for i in range(16):
        es.append((x + drift + (rng.random() - 0.3) * w1 * 2.2 * top_spread, y1 + (rng.random() - 0.6) * w1 * 1.2,
                   w1 * (0.5 + 0.5 * rng.random()), w1 * (0.4 + 0.4 * rng.random())))
    m = ells(es, soft=1.2)
    col = hgrad('#ffffff', '#9aa8b8', x - w1 * 0.4, x + w1 * 1.6)
    cv.shape(m, col, bevel=0.03, depth=0.6, gloss=0.25, shadow=0.15, outline=0.18, grad=0.1, ambient=0.7, ow=0.006)
    core = ells([(x + drift * ((i / 30.0) ** 2), y0 + (y1 - y0) * i / 30.0 * 0.7, w0 * 0.35 + 0.01 * i / 30.0, 0.02)
                 for i in range(31)])
    cv.add('#ffffff', core * 0.5)
    tex(cv, m, anoise(rng, 30, 10, 3), 0.1)
    return m


@reg
def hz_nw_great_geysir():
    cv = Canvas(6105)
    rng = cv.rng
    ic = MODE == 'icon'
    hor = 0.64 if not ic else 0.70
    cv.fill(stops([(0, '#3e4652'), (0.30, '#6c7682'), (hor, '#b4bcbe')]))
    cl = noise(rng, 4, 4)
    cv.over('#2e343e', np.clip((cl - 0.45) * 3, 0, 1) * 0.6 * (1 - smooth(0.2, 0.5, YN)))
    cv.over('#c8ccd0', np.clip((0.4 - cl) * 4, 0, 1) * 0.35)
    sx, sy = (0.86, 0.20) if not ic else (0.82, 0.2)
    sun(cv, sx, sy, 0.028, core='#fff8e4', halo='#ffe4b0', glow=0.7, spread=5)
    godrays(cv, [sx - 0.25, sx - 0.12, sx + 0.02, sx + 0.15], -0.2, 0.025, '#fff0d0', 0.12, y0=sy)
    # hills: Laugarfjall on the left, dark snow-streaked mountains far right
    far = below([(x, hor - 0.03 - 0.035 * smooth(0.6, 1.1, x) + (rng.random() - 0.5) * 0.008) for x in xs_full(40)])
    cv.flat(far, '#56606c')
    cv.over('#e4e8ec', far * np.clip((anoise(rng, 40, 4, 2) - 0.62) * 4, 0, 1) * (1 - smooth(hor - 0.05, hor, YN)) * 0.7)
    hill = below([(XMIN - 0.1, hor - 0.20), (-0.1, hor - 0.21), (0.08, hor - 0.17), (0.22, hor - 0.09),
                  (0.38, hor - 0.01), (0.5, hor + 0.01)] if not ic else
                 [(XMIN - 0.1, hor - 0.16), (0.1, hor - 0.12), (0.32, hor - 0.03), (0.5, hor + 0.01)])
    cv.shape(hill, vgrad('#5e5446', '#3a342e', hor - 0.2, hor + 0.05), bevel=0.01, gloss=0, outline=0.3, grad=0)
    tex(cv, hill, noise(rng, 20, 3), 0.15)
    cv.over('#6a7048', hill * np.clip((noise(rng, 12, 2) - 0.5) * 3, 0, 1) * 0.5)
    # ground of moss and dark volcanic soil
    gr = band(hor, 1.1)
    cv.over(vgrad('#5c5c40', '#2e2c24', hor, 1.0), gr)
    mn = noise(rng, 18, 3)
    cv.over('#7a7c48', gr * np.clip((mn - 0.5) * 3, 0, 1) * 0.6)
    cv.add('#ffe4b0', gr * smooth(0.5, 1.0, XN) * smooth(hor + 0.1, hor, YN) * 0.15)
    # sinter mound, crusts and the pool
    cx, my = 0.5, (0.745 if not ic else 0.80)
    rx = 0.42 if not ic else 0.44
    mound = blur(ell(cx, my + 0.03, rx, 0.075 if not ic else 0.09), 0.012) * smooth(my + 0.09, my + 0.03, YN)
    cv.shape(mound, vgrad('#e6e2d6', '#9a9282', my - 0.05, my + 0.08), bevel=0.04, depth=0.35, gloss=0.08, shadow=0,
             outline=0.0, grad=0)
    crust = mound * smooth(0.5, 0.95, np.sqrt(((XN - cx) / rx) ** 2 + ((YN - my - 0.03) / 0.075) ** 2))
    cv.over('#b8703a', crust * np.clip((noise(rng, 25, 2) - 0.35) * 3, 0, 1) * 0.65)
    cv.over('#d8a050', crust * np.clip((noise(rng, 40, 2) - 0.6) * 3, 0, 1) * 0.5)
    cv.mul(blur(ring(cx, my + 0.03, rx * 0.98, 0.072, 0.01), 0.004) * smooth(my + 0.0, my + 0.05, YN), 0.3)
    pool = ell(cx, my - 0.03, 0.12 if not ic else 0.16, 0.024 if not ic else 0.035)
    cv.shape(pool, rgrad(cx, my - 0.03, 0.11, '#1e5a96', '#46b4c8'), bevel=0.006, depth=-1, gloss=0.4, shadow=0,
             outline=0.4)
    # the eruption
    if ic:
        _jet(cv, rng, 0.5, my - 0.03, 0.12, 0.06, 0.16, 0.04)
    else:
        _jet(cv, rng, 0.5, my - 0.03, 0.10, 0.04, 0.13, 0.06)
        st = noise(rng, 6, 4)
        stm = np.clip((st - 0.35) * 2.5, 0, 1) * np.clip(1 - ((XN - 0.72) / 0.42) ** 2 - ((YN - 0.12) / 0.12) ** 2, 0, 1)
        cv.over('#e4e8ec', stm * 0.7)
    # spray at the foot
    sp = ells([(0.5 + (rng.random() - 0.5) * 0.24, my - 0.04 - rng.random() ** 2 * 0.12, 0.004, 0.004)
               for _ in range(90)])
    cv.add('#ffffff', sp * 0.8)
    base = ells([(0.5 + (rng.random() - 0.5) * 0.16, my - 0.04 - rng.random() * 0.03, 0.03, 0.02) for _ in range(12)],
                soft=1.5)
    cv.shape(base, '#eef2f4', bevel=0.012, gloss=0.2, shadow=0, outline=0.15)
    if not ic:
        # other steaming pools and vents
        for (x, y, r) in ((0.13, 0.80, 0.05), (0.86, 0.82, 0.04), (-0.12, 0.78, 0.035), (1.12, 0.76, 0.03)):
            pm = ell(x, y, r, r * 0.22)
            cv.shape(pm, '#3c9cb4', bevel=0.004, depth=-1, gloss=0.4, shadow=0, outline=0.4)
            cv.over('#b8783a', ring(x, y, r * 1.1, r * 0.3, 0.012) * 0.6)
            up = np.maximum(y - YN, 0.0)
            wdt = r * 0.8 + up * 0.35
            sm = np.clip((anoise(rng, 14, 5, 3) - 0.3) * 2, 0, 1) * np.clip(1 - ((XN - x - up * 0.4) / wdt) ** 2, 0, 1) \
                * smooth(y + 0.01, y - 0.02, YN) * smooth(y - 0.32, y - 0.08, YN)
            cv.over('#e8ecee', sm * 0.5)
        # pebbles / grass tufts in front
        tf = [[(x, y), (x + (rng.random() - 0.5) * 0.02, y - 0.02 - rng.random() * 0.02)]
              for x, y in ((randx(rng), 0.9 + rng.random() * 0.1) for _ in range(90))]
        cv.over('#9a9a5a', lines_(tf, 0.003) * 0.7)
    return fin(cv) if not ic else fin(cv, 'jade')


# ============================================================== 6  Torres del Paine (sunrise)
TP_TOWERS = [   # (outline, facet divide line top->bottom): Torre Sur, Torre Central, Torre Norte
    ([(0.235, 0.52), (0.240, 0.38), (0.248, 0.25), (0.256, 0.16), (0.262, 0.125), (0.272, 0.11), (0.282, 0.118),
      (0.292, 0.098), (0.305, 0.105), (0.314, 0.122), (0.318, 0.16), (0.326, 0.26), (0.338, 0.38), (0.352, 0.52)],
     [(0.292, 0.099), (0.296, 0.3), (0.30, 0.52)]),
    ([(0.385, 0.52), (0.392, 0.38), (0.398, 0.25), (0.404, 0.15), (0.41, 0.105), (0.42, 0.092), (0.432, 0.098),
      (0.442, 0.08), (0.456, 0.086), (0.468, 0.08), (0.478, 0.098), (0.486, 0.13), (0.492, 0.22), (0.50, 0.33),
      (0.512, 0.42), (0.525, 0.52)],
     [(0.449, 0.083), (0.452, 0.3), (0.458, 0.52)]),
    ([(0.57, 0.52), (0.578, 0.40), (0.588, 0.30), (0.598, 0.24), (0.606, 0.21), (0.62, 0.198), (0.63, 0.205),
      (0.642, 0.19), (0.656, 0.198), (0.668, 0.215), (0.676, 0.25), (0.688, 0.33), (0.70, 0.42), (0.715, 0.52)],
     [(0.642, 0.191), (0.645, 0.35), (0.648, 0.52)]),
]


def _tp_tower(cv, rng, tw, glow=1.0, base_y=0.52):
    pts, div = tw
    m = poly(pts)
    top = min(p[1] for p in pts)
    hgt = base_y - top
    right = poly(div + [(max(p[0] for p in pts) + 0.05, base_y + 0.05), (max(p[0] for p in pts) + 0.05, top - 0.02)]) * m
    warm = (1 - smooth(top + hgt * 0.2, base_y + 0.02, YN) * 0.6) * glow
    lit = hz('#d4c8be', '#f47a3a', (warm * 0.9)[..., None])
    lit = hz(lit, '#ffc080', (smooth(top + hgt * 0.25, top, YN) * 0.35 * glow)[..., None])
    sh = hz('#7a6670', '#a8443a', (warm * 0.7)[..., None])
    col = lit * (1 - right[..., None]) + sh * right[..., None]
    cr_ = anoise(rng, 70, 3, 2)
    col = col * (1 - np.clip((cr_ - 0.6) * 4, 0, 1) * 0.3)[..., None]
    col = col * (1 + (noise(rng, 50, 2) - 0.5)[..., None] * 0.12)
    cv.shape(m, np.clip(col, 0, 1), bevel=0.003, depth=0.5, gloss=0.05, shadow=0.2, outline=0.55, grad=0, ow=0.007)
    crack = lines_([[(div[0][0] + d, top + hgt * a), (div[0][0] + d * 1.3, top + hgt * b)]
                    for (d, a, b) in ((-0.022, 0.15, 0.7), (-0.012, 0.3, 0.95), (0.012, 0.2, 0.8))], 0.0025) * m
    cv.mul(crack, 0.35)
    sn = m * np.clip((anoise(rng, 60, 40, 2) - 0.72) * 5, 0, 1) * (1 - right)
    cv.over('#fff4ec', sn * 0.8)
    return m


def _condor(cv, x, y, s, tilt=0.0):
    wing = polys([[(x, y), (x - s * 0.5, y - s * 0.06), (x - s * 0.95, y - s * 0.02), (x - s * 1.0, y + s * 0.03),
                   (x - s * 0.5, y + s * 0.08), (x, y + s * 0.07)],
                  [(x, y), (x + s * 0.5, y - s * 0.07), (x + s * 0.95, y - s * 0.04), (x + s * 1.0, y + s * 0.02),
                   (x + s * 0.5, y + s * 0.08), (x, y + s * 0.07)]])
    fing = lines_([[(x - s * 0.92, y + s * 0.0), (x - s * 1.08, y - s * 0.03)],
                   [(x - s * 0.92, y + s * 0.03), (x - s * 1.1, y + s * 0.02)],
                   [(x + s * 0.92, y - s * 0.01), (x + s * 1.08, y - s * 0.05)],
                   [(x + s * 0.92, y + s * 0.02), (x + s * 1.1, y + s * 0.0)]], s * 0.025)
    body = union(ell(x, y + s * 0.05, s * 0.09, s * 0.06), poly([(x - s * 0.06, y + s * 0.08), (x + s * 0.06, y + s * 0.08),
                                                                 (x, y + s * 0.2)]))
    m = union(wing, fing, body)
    if tilt:
        m = rot(m, tilt, x, y)
    cv.flat(m, '#16141a')
    cv.over('#d8d4cc', inter(m, polys([[(x - s * 0.55, y + s * 0.03), (x - s * 0.2, y + s * 0.02), (x - s * 0.2, y + s * 0.07),
                                        (x - s * 0.55, y + s * 0.08)],
                                       [(x + s * 0.55, y + s * 0.03), (x + s * 0.2, y + s * 0.02), (x + s * 0.2, y + s * 0.07),
                                        (x + s * 0.55, y + s * 0.08)]])) * 0.0)
    cv.flat(ell(x, y + s * 0.0, s * 0.05, s * 0.025), '#eeeae4')


@reg
def hz_nw_torres_del_paine():
    cv = Canvas(6106)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        tf = lambda L: [(0.5 + (x - 0.475) * 1.55, 0.12 + (y - 0.079) * 1.25) for (x, y) in L]
        towers = [(tf(p), tf(d)) for (p, d) in TP_TOWERS]
        cv.fill(stops([(0, '#4e5aa0'), (0.25, '#b08ab0'), (0.5, '#f4b49a'), (0.7, '#f8d8b8')]))
        for t in towers:
            _tp_tower(cv, rng, t, glow=0.75, base_y=0.67)
        bs = below([(XMIN, 0.64), (0.2, 0.66), (0.5, 0.65), (0.8, 0.66), (XMAX, 0.64)])
        cv.shape(bs, vgrad('#4a3e40', '#2e282c', 0.64, 0.8), bevel=0.006, gloss=0, outline=0.4, grad=0)
        lk = below([(XMIN, 0.76), (0.2, 0.75), (0.5, 0.745), (0.8, 0.75), (XMAX, 0.76)])
        cv.shape(lk, vgrad('#6ad0cc', '#2a8a90', 0.75, 0.95), bevel=0.008, gloss=0.4, outline=0.4, grad=0)
        cv.add('#ffffff', lines_([[(0.2, 0.80), (0.42, 0.80)], [(0.55, 0.84), (0.8, 0.84)]], 0.008) * 0.25)
        return fin(cv, 'jade')
    cv.fill(stops([(0, '#4870ac'), (0.22, '#86a8d0'), (0.42, '#e0d4d0'), (0.56, '#f4e0c8')]))
    cn = anoise(rng, 3, 10, 4)
    cl = np.clip((cn - 0.58) * 3.5, 0, 1) * (1 - smooth(0.3, 0.45, YN))
    cv.over('#f8b8a0', cl * 0.75)
    cv.over('#a87a98', cl * smooth(0.6, 0.8, cn) * 0.4)
    # far snowy ridge behind the towers
    far = below([(x, 0.40 + 0.04 * math.sin(x * 5 + 0.5) + (rng.random() - 0.5) * 0.02) for x in xs_full(40)])
    cv.flat(far, '#9aa0b8')
    cv.over('#f6ecf0', far * (1 - smooth(0.36, 0.44, YN)) * 0.7)
    for t in TP_TOWERS:
        _tp_tower(cv, rng, t)
    # dark sedimentary base and the hanging glacier
    sb = spoly([(0.12, 0.62), (0.18, 0.52), (0.22, 0.50), (0.5, 0.505), (0.78, 0.50), (0.84, 0.53), (0.9, 0.62)], 4)
    cv.shape(sb, vgrad('#4e4446', '#2e2a2c', 0.5, 0.62), bevel=0.006, gloss=0, outline=0.45, grad=0)
    tex(cv, sb, anoise(rng, 30, 50, 2), 0.2)
    gl = spoly([(0.24, 0.535), (0.30, 0.522), (0.37, 0.528), (0.40, 0.545), (0.37, 0.565), (0.34, 0.585), (0.31, 0.57),
                (0.27, 0.56)], 4)
    cv.shape(gl, vgrad('#e2e8f0', '#8aa4bc', 0.52, 0.6), bevel=0.006, gloss=0.15, shadow=0.2, outline=0.35)
    cv.over('#4a86b8', gl * np.clip((anoise(rng, 120, 5, 2) - 0.58) * 4, 0, 1) * 0.5)
    # flanking cirque walls
    lw = poly([(XMIN - 0.05, 0.20), (-0.15, 0.22), (-0.08, 0.27), (-0.02, 0.33), (0.06, 0.44), (0.12, 0.56), (0.19, 0.70),
               (0.24, 0.80), (XMIN - 0.05, 0.86)])
    rw = poly([(XMAX + 0.05, 0.24), (1.15, 0.26), (1.08, 0.31), (1.0, 0.37), (0.93, 0.47), (0.87, 0.58), (0.81, 0.70),
               (0.76, 0.80), (XMAX + 0.05, 0.86)])
    for wm, lit in ((lw, 1.0), (rw, 0.6)):
        cv.shape(wm, vgrad('#7a6a66', '#3a3236', 0.2, 0.8), bevel=0.008, gloss=0, shadow=0.3, outline=0.5, grad=0)
        cv.mul(wm * np.clip((anoise(rng, 25, 4, 2) - 0.55) * 3, 0, 1), 0.3)
        tex(cv, wm, anoise(rng, 20, 40, 3), 0.2)
        cv.add('#ff8a4a', wm * smooth(0.40, 0.18, YN) * 0.35 * lit)
        cv.over('#fff4ee', wm * np.clip((anoise(rng, 30, 20, 2) - 0.66) * 4, 0, 1) * smooth(0.5, 0.3, YN) * 0.7)
    # moraine scree
    mo = poly([(-0.02, 0.84), (0.04, 0.72), (0.12, 0.62), (0.20, 0.585), (0.28, 0.578), (0.36, 0.568), (0.44, 0.556),
               (0.50, 0.562), (0.56, 0.548), (0.64, 0.545), (0.72, 0.56), (0.80, 0.60), (0.88, 0.68), (0.95, 0.78), (1.02, 0.84)])
    cv.shape(mo, vgrad('#a49c98', '#6a6466', 0.58, 0.84), bevel=0.006, gloss=0, shadow=0.2, outline=0.35, grad=0)
    tex(cv, mo, noise(rng, 140, 2), 0.3)
    gul = np.clip((anoise(rng, 50, 5, 2) - 0.58) * 3, 0, 1)
    cv.mul(mo * gul, 0.3)
    cv.add('#ff9a6a', mo * smooth(0.66, 0.6, YN) * 0.08)
    stones = ells([(0.05 + rng.random() * 0.9, 0.62 + rng.random() ** 0.7 * 0.2, 0.003 + 0.007 * rng.random(), 0.003)
                   for _ in range(140)]) * mo
    cv.shape(stones, '#b4aca6', bevel=0.002, gloss=0.2, shadow=0.3, outline=0.3, ow=0.002)
    # the milky turquoise lake
    lk = spoly([(0.10, 0.80), (0.3, 0.765), (0.5, 0.76), (0.72, 0.765), (0.9, 0.80), (0.72, 0.86), (0.5, 0.87),
                (0.28, 0.86)], 5)
    cv.shape(lk, vgrad('#7ad4cc', '#3a9ea4', 0.76, 0.87), bevel=0.01, depth=-0.6, gloss=0.3, shadow=0, outline=0.25)
    reflect(cv, 0.762, lk, a=0.25, ripple=0.006, rng=rng)
    cv.add('#ffffff', lk * np.clip((anoise(rng, 3, 80, 2) - 0.62) * 4, 0, 1) * 0.25)
    # granite boulders in front
    bl = []
    for (x, y, s) in ((-0.2, 0.95, 0.12), (-0.02, 0.98, 0.09), (0.18, 0.99, 0.07), (0.66, 1.0, 0.06), (0.88, 0.97, 0.1),
                      (1.12, 0.94, 0.13), (0.42, 1.02, 0.05)):
        a0 = rng.random()
        bl.append([(x + s * math.cos(a) * (0.75 + 0.4 * rng.random()), y + s * 0.65 * math.sin(a) * (0.75 + 0.4 * rng.random()))
                   for a in np.linspace(a0, a0 + 6.0, 6)])
    bm = polys(bl)
    cv.shape(bm, vgrad('#c8aaa0', '#6a5a5c', 0.85, 1.05), bevel=0.02, gloss=0.15, shadow=0.35, outline=0.55)
    tex(cv, bm, noise(rng, 60, 2), 0.15)
    cv.add('#ff9a60', bm * 0.08)
    tuft = [[(x, 0.93 + rng.random() * 0.08), (x + 0.01, 0.89 + rng.random() * 0.05)] for x in
            (randx(rng) for _ in range(80))]
    cv.over('#b4985a', lines_(tuft, 0.004) * 0.8)
    _condor(cv, 0.83, 0.27, 0.075, tilt=6)
    return fin(cv)


# ============================================================== 7  Salar de Uyuni (dusk mirror)
def _hexlines(cv, rng, hor, mask, s=0.008, k=0.05, base='#f2e6ea', ridge='#bcaabe', far='#e8c8d4', lw=0.12):
    dy = np.maximum(YN - hor, 0.002)
    z = k / dy
    gx = (XN - 0.5) * z
    gz = z
    wn = noise(rng, 10, 2) - 0.5
    gx = gx + wn * s * 0.5
    gz = gz + (noise(rng, 10, 2) - 0.5) * s * 0.5
    r3 = math.sqrt(3)
    best = None
    for ox, oy in ((0.0, 0.0), (r3 * s / 2, 1.5 * s)):
        cx_ = np.round((gx - ox) / (r3 * s)) * r3 * s + ox
        cy_ = np.round((gz - oy) / (3 * s)) * 3 * s + oy
        dd = (gx - cx_) ** 2 + (gz - cy_) ** 2
        if best is None:
            best = (dd, gx - cx_, gz - cy_)
        else:
            sel = dd < best[0]
            best = (np.where(sel, dd, best[0]), np.where(sel, gx - cx_, best[1]), np.where(sel, gz - cy_, best[2]))
    qx, qy = best[1], best[2]
    d = np.maximum(np.abs(qx), np.maximum(np.abs(qx * 0.5 + qy * r3 / 2), np.abs(-qx * 0.5 + qy * r3 / 2)))
    a = r3 / 2 * s
    scr = r3 * s / z
    edge = smooth(a * (1 - lw), a * (1 - lw * 0.3), d) * smooth(0.004, 0.02, scr)
    g = hz(base, far, (1 - smooth(hor, hor + 0.25, YN))[..., None] * 0.7)
    cv.over(g, mask)
    cv.over(ridge, mask * edge * 0.85)
    hi = smooth(a * (1 - lw * 1.6), a * (1 - lw), d) * (qy < 0) * smooth(0.004, 0.02, scr)
    cv.add('#ffffff', mask * hi * 0.25 * (1 - edge))


def _cactus_island(cv, rng, x0, x1, base, h, n=16, lit='#ffb0a0', s=1.0):
    pts = [(x0, base + 0.004)]
    for i in range(1, 12):
        t = i / 12.0
        pts.append((x0 + (x1 - x0) * t, base - h * math.sin(math.pi * t) ** 0.6 * (0.75 + 0.35 * rng.random())))
    pts.append((x1, base + 0.004))
    isl = poly(pts)
    cv.shape(isl, vgrad('#7a6458', '#3e322e', base - h, base), bevel=0.008, gloss=0.05, shadow=0, outline=0.45, grad=0)
    tex(cv, isl, noise(rng, 60, 2), 0.25)
    cv.add(lit, isl * smooth(x0 + (x1 - x0) * 0.5, x0, XN) * 0.15)
    cm, cs = [], []
    for k in range(n):
        t = 0.08 + 0.84 * rng.random()
        x = x0 + (x1 - x0) * t
        top_g = base - h * math.sin(math.pi * t) ** 0.6 * 0.8
        ch = (0.025 + 0.045 * rng.random()) * s
        cw = 0.006 * s
        cs.append([(x, top_g + 0.004), (x, top_g - ch)])
        if rng.random() < 0.6:
            side = 1 if rng.random() < 0.5 else -1
            yb = top_g - ch * (0.3 + 0.2 * rng.random())
            cs.append([(x, yb), (x + side * cw * 2.2, yb), (x + side * cw * 2.2, yb - ch * 0.45)])
    cmask = lines_(cs, 0.009 * s)
    cv.shape(cmask, '#3e6a44', bevel=0.003, gloss=0.2, shadow=0.15, outline=0.5, ow=0.004)
    cv.add(lit, cmask * 0.12)
    return isl


@reg
def hz_nw_salar_de_uyuni():
    cv = Canvas(6107)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        hor = 0.50
        cv.fill(stops([(0, '#2e6cc0'), (0.3, '#78aee0'), (hor, '#d6eaf6')]))
        cl = ells([(0.24, 0.24, 0.10, 0.045), (0.32, 0.21, 0.08, 0.05), (0.70, 0.30, 0.11, 0.04), (0.78, 0.27, 0.07, 0.045)])
        cv.shape(cl, '#ffffff', bevel=0.02, gloss=0.2, shadow=0, outline=0.15)
        reflect(cv, hor, band(hor, 0.66), a=0.9)
        cv.add('#ffffff', band(hor, 0.66) * np.clip((anoise(rng, 3, 60, 2) - 0.6) * 4, 0, 1) * 0.2)
        _cactus_island(cv, rng, 0.56, 0.86, hor + 0.006, 0.08, 9, s=1.6)
        dry = below([(XMIN, 0.64), (0.3, 0.62), (0.6, 0.64), (XMAX, 0.66)])
        _hexlines(cv, rng, hor, dry, s=0.012, k=0.05, base='#f8f8f4', ridge='#a8b4c4', far='#e4eef6', lw=0.14)
        return fin(cv, 'jade')
    hor = 0.52
    cv.fill(stops([(0, '#272258'), (0.16, '#4c3a88'), (0.32, '#a868a8'), (0.45, '#f0a0a8'), (hor, '#ffd4b4')]))
    cv.add('#fff0c8', np.clip(1 - np.abs(YN - hor) / 0.05, 0, 1) * 0.35)
    sk = [(randx(rng), rng.random() * 0.15) for _ in range(25)]
    cv.add('#ffffff', ells([(x, y, 0.0016, 0.0016) for (x, y) in sk]) * 0.5)
    # clouds: pink-lit cumulus over the horizon
    cm = Z()
    for (x, y, r) in ((-0.14, 0.42, 0.08), (0.06, 0.38, 0.05), (0.30, 0.33, 0.07), (0.55, 0.42, 0.045), (0.64, 0.27, 0.05),
                      (0.98, 0.36, 0.08), (1.17, 0.43, 0.05)):
        cl_ = ells([(x + (rng.random() - 0.5) * r * 3.2, y - rng.random() * r * 0.6, r * (0.4 + 0.5 * rng.random()),
                     r * (0.3 + 0.3 * rng.random())) for _ in range(11)], soft=1.2)
        cm = np.maximum(cm, cl_ * smooth(y + r * 0.12, y, YN))
    cv.shape(cm, vgrad('#fff0f0', '#b07aa8', 0.22, 0.45), bevel=0.025, depth=0.6, gloss=0.2, shadow=0, outline=0.08)
    cv.add('#ffb090', cm * 0.15)
    # the volcano on the horizon
    vol = spoly([(0.62, hor + 0.003), (0.72, hor - 0.06), (0.77, hor - 0.105), (0.80, hor - 0.115), (0.83, hor - 0.11),
                 (0.88, hor - 0.065), (0.98, hor + 0.003)], 4)
    cv.shape(vol, vgrad('#8a6a98', '#6a5288', hor - 0.12, hor), bevel=0.006, gloss=0, shadow=0, outline=0.2, grad=0)
    cv.over('#e8a0a0', vol * smooth(0.80, 0.70, XN) * 0.35)
    cv.over('#f8e8f0', vol * (1 - smooth(hor - 0.105, hor - 0.085, YN)) * 0.6)
    far_hills = below([(x, hor - 0.008 + 0.005 * math.sin(x * 11)) for x in xs_full(30)]) * band(0, hor + 0.003)
    cv.flat(far_hills, '#8a6a98', 0.7)
    # mirror
    water = band(hor, 1.1)
    reflect(cv, hor, water, a=0.95, dark=0.05, ripple=0.004, rng=rng)
    cv.add('#ffffff', water * np.clip((anoise(rng, 2, 80, 2) - 0.6) * 4, 0, 1) * 0.12)
    # dry crust with salt polygons (left and foreground) and the cactus island on it
    dry = spoly([(XMIN - 0.1, hor + 0.004), (0.46, hor + 0.004), (0.50, hor + 0.03), (0.56, 0.66), (0.52, 0.80),
                 (0.40, 0.92), (0.35, 1.1), (XMIN - 0.1, 1.1)], 5)
    dry = np.where(YN < hor + 0.004, 0, dry)
    _hexlines(cv, rng, hor, dry, s=0.008, k=0.05)
    cv.over('#6a5a8a', dry * smooth(0.25, 0.55, XN) * 0.0)
    cv.over('#fff6f0', ell(0.52, 0.66, 0.07, 0.25) * dry * 0.0)
    _cactus_island(cv, rng, 0.04, 0.42, hor + 0.012, 0.10, 18)
    return fin(cv)


# ============================================================== 8  Iguazu Falls (midday, Devil's Throat)
def _rainbow(cv, cx, cy, r, w, mask, a=0.45):
    cols = ['#ff3a2a', '#ff9a2a', '#ffe84a', '#4ad24a', '#3a8aff', '#8a4aff']
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    for i, c in enumerate(cols):
        r0 = r - i * w / len(cols)
        m = np.clip(1 - np.abs(d - r0) / (w / len(cols) * 0.8), 0, 1)
        cv.add(c, m * mask * a)


def _toucan(cv, x, y, s):
    body = spoly([(x - s * 0.18, y - s * 0.2), (x + s * 0.1, y - s * 0.3), (x + s * 0.2, y - s * 0.05),
                  (x + s * 0.12, y + s * 0.35), (x + s * 0.02, y + s * 0.6), (x - s * 0.08, y + s * 0.62),
                  (x - s * 0.15, y + s * 0.3)], 4)
    head = ell(x - s * 0.04, y - s * 0.3, s * 0.16, s * 0.15)
    tail = poly([(x - s * 0.02, y + s * 0.5), (x + s * 0.08, y + s * 0.5), (x + s * 0.06, y + s * 0.95), (x - s * 0.03, y + s * 0.95)])
    bm = union(body, head, tail)
    cv.shape(bm, '#1a1a1e', bevel=0.006, gloss=0.35, shadow=0.3, outline=0.6, ow=0.004)
    thr = ell(x - s * 0.1, y - s * 0.12, s * 0.12, s * 0.14) * body
    cv.over('#f4e6a0', union(thr, ell(x - s * 0.12, y - s * 0.2, s * 0.09, s * 0.1)) * 0.95)
    cv.over('#d83a2a', ell(x + s * 0.02, y + s * 0.5, s * 0.08, s * 0.05) * 0.9)
    bill = spoly([(x - s * 0.14, y - s * 0.38), (x - s * 0.5, y - s * 0.40), (x - s * 0.82, y - s * 0.30),
                  (x - s * 0.88, y - s * 0.24), (x - s * 0.5, y - s * 0.22), (x - s * 0.14, y - s * 0.2)], 4)
    cv.shape(bill, hgrad('#202020', '#ff8a1a', x - s * 0.88, x - s * 0.7), bevel=0.006, gloss=0.5, shadow=0.2, outline=0.6,
             ow=0.004)
    cv.over('#ffd23a', bill * smooth(x - s * 0.3, x - s * 0.2, XN) * (YN < y - s * 0.31) * 0.6)
    cv.flat(ell(x - s * 0.06, y - s * 0.32, s * 0.04), '#3aa0e0')
    cv.flat(ell(x - s * 0.06, y - s * 0.32, s * 0.018), '#0a0a0a')


def _swift(cx, cy, s, d=1):
    return union(arc(cx - s * 0.5, cy + s * 0.25 * 0, s * 0.5, s * 0.25, 200, 340, s * 0.12),
                 arc(cx + s * 0.5, cy, s * 0.5, s * 0.25, 200, 340, s * 0.12), ell(cx, cy - s * 0.02, s * 0.12, s * 0.07))


@reg
def hz_nw_iguazu_falls():
    cv = Canvas(6108)
    rng = cv.rng
    ic = MODE == 'icon'
    cv.fill(stops([(0, '#2c78d0'), (0.2, '#8ec4ee')]))
    cl = ells([(x + (rng.random() - 0.5) * 0.1, 0.07 + rng.random() * 0.05, 0.05 + 0.04 * rng.random(), 0.03)
               for x in np.linspace(XMIN, XMAX, 16)], soft=1.2)
    cv.shape(cl, '#ffffff', bevel=0.02, gloss=0.2, shadow=0, outline=0.1)
    if ic:
        lip = lambda x: 0.30 + 0.30 * ((x - 0.5) / 0.55) ** 2
        fy = 0.21
    else:
        lip = lambda x: 0.30 + 0.24 * ((x - 0.5) / 0.72) ** 2
        fy = 0.13
    xs = xs_full(80)
    lipx = np.array([lip(x) for x in XN[0]])[None, :]
    # jungle on the far rim; brown water only in a strip just above the lip
    fb = below([(x, fy + (rng.random() - 0.5) * 0.02) for x in xs])
    cv.shape(fb, vgrad('#4a8a3e', '#1e4a24', fy, 0.4), bevel=0.006, gloss=0.05, outline=0.35, grad=0)
    cv.shape(ells([(x, fy + 0.005 + rng.random() * 0.01, 0.02 + 0.02 * rng.random(), 0.015) for x in np.linspace(XMIN, XMAX, 60)]),
             '#3e7e36', bevel=0.008, gloss=0.15, shadow=0.15, outline=0.3)
    tex(cv, fb, noise(rng, 60, 3), 0.3)
    cv.over('#a8c8a0', fb * smooth(fy + 0.04, fy, YN) * 0.25)
    rv = below([(x, lip(x) - 0.032 - 0.012 * rng.random()) for x in xs])
    cv.shape(rv, vgrad('#8a6a46', '#b08a5e', 0.25, 0.5), bevel=0.004, gloss=0.2, shadow=0.15, outline=0.35, grad=0)
    flow = [[(x0, lip(x0) - 0.045), (x0 + (x0 - 0.5) * 0.04, lip(x0))] for x0 in np.linspace(XMIN, XMAX, 70)]
    cv.add('#f4e8d4', lines_(flow, 0.002) * rv * 0.35)
    # the falls below the horseshoe lip
    lipm = below([(x, lip(x)) for x in xs])
    fall = anoise(rng, 140, 2.2, 3)
    t = np.clip((YN - lipx) / 0.09, 0, 1)
    col = hz('#a88a62', '#f6f4ee', t[..., None])
    col = col * (0.72 + 0.4 * fall)[..., None]
    cv.shape(lipm, np.clip(col, 0, 1), bevel=0.004, gloss=0.1, shadow=0.2, outline=0.4, grad=0, ambient=0.8)
    cv.over('#6a7a8a', lipm * smooth(0.2, 0.75, np.abs(XN - 0.5)) * 0.35)
    cv.add('#ffffff', lipm * (1 - smooth(0.0, 0.012, YN - lipx)) * 0.45)
    # dark basalt showing between curtains at the lip
    gaps = []
    for x in ([0.16, 0.28, 0.74, 0.84] if not ic else [0.22, 0.78]):
        w = 0.012 + 0.012 * rng.random()
        gaps.append([(x - w, lip(x - w) - 0.004), (x + w, lip(x + w) - 0.004), (x + w * 0.4, lip(x) + 0.06 + 0.05 * rng.random()),
                     (x - w * 0.3, lip(x) + 0.05)])
    gm = polys(gaps)
    cv.shape(gm, '#3e3430', bevel=0.003, gloss=0.05, shadow=0.2, outline=0.4, grad=0)
    cv.over('#3e6a30', gm * 0.4)
    # forested buttresses splitting the curtains on the flanks
    bx = (0.05, 0.92) if ic else (-0.20, -0.02, 0.86, 1.06)
    bp = []
    for x in bx:
        w = 0.035 if not ic else 0.05
        bp.append([(x - w, lip(x - w) - 0.01), (x + w, lip(x + w) - 0.01), (x + w * 0.8, 1.1), (x - w * 0.6, 1.1)])
    bm = polys(bp)
    cv.shape(bm, vgrad('#2e6030', '#1a3a20', 0.3, 0.9), bevel=0.008, gloss=0.05, shadow=0.3, outline=0.5, grad=0)
    tex(cv, bm, noise(rng, 60, 2), 0.3)
    # boiling mist filling the throat and rising above it
    mn = noise(rng, 8, 4)
    mtop = 0.56 if not ic else 0.60
    mm = np.clip((mn - 0.3) * 2.2 + (YN - mtop) * 4, 0, 1) * smooth(mtop - 0.06, mtop + 0.12, YN)
    col_ = np.clip(1 - ((XN - 0.5 - (0.62 - YN) * 0.15) / (0.10 + (0.62 - YN).clip(0) * 0.45)) ** 2, 0, 1)
    rise = col_ * np.clip((noise(rng, 6, 4) - 0.32) * 2.2, 0, 1) * smooth(0.10, 0.45, YN) * smooth(0.75, 0.55, YN)
    cv.over('#eef4f6', rise * 0.55)
    cv.over('#f4f8fa', mm * 0.95)
    cv.mul(mm * smooth(0.7, 0.4, mn) * 0.12, 1)
    _rainbow(cv, 0.5, 1.12 if not ic else 1.05, 0.52 if not ic else 0.46, 0.07, np.clip((mm + rise) * 1.5, 0, 1), 0.5)
    if ic:
        lf = []
        for (x, y, r) in ((0.02, 0.95, 0.14), (0.98, 0.95, 0.14), (0.0, 0.70, 0.08), (1.0, 0.72, 0.08)):
            lf += leafy(rng, x, y, r, 8)
        lm = ells(lf)
        cv.shape(lm, '#2e7a2e', bevel=0.012, gloss=0.3, shadow=0.3, outline=0.55)
        return fin(cv, 'jade')
    sw = Z()
    for (x, y, s) in ((0.40, 0.42, 0.03), (0.58, 0.36, 0.025), (0.30, 0.50, 0.022), (0.66, 0.47, 0.028), (0.48, 0.30, 0.02)):
        sw = union(sw, _swift(x, y, s))
    cv.flat(sw, '#1e1e26')
    # jungle frame and the toucan on its branch
    lf = []
    for (x, y, r) in ((-0.22, 0.98, 0.16), (-0.12, 1.04, 0.12), (-0.25, 0.70, 0.10), (1.22, 0.98, 0.15), (1.12, 1.05, 0.10),
                      (1.25, 0.66, 0.10), (-0.24, 0.30, 0.08), (1.24, 0.30, 0.07)):
        for _ in range(9):
            a_ = rng.random() * 6.28
            d_ = r * rng.random()
            cx_, cy_ = x + math.cos(a_) * d_, y + math.sin(a_) * d_ * 0.8
            ln = r * (0.35 + 0.3 * rng.random())
            an = rng.random() * 6.28
            pts = []
            for k in range(7):
                tt = k / 6.0
                pts.append((cx_ + math.cos(an) * ln * tt + math.sin(an) * ln * 0.25 * math.sin(math.pi * tt),
                            cy_ + math.sin(an) * ln * tt - math.cos(an) * ln * 0.25 * math.sin(math.pi * tt)))
            for k in range(6, -1, -1):
                tt = k / 6.0
                pts.append((cx_ + math.cos(an) * ln * tt - math.sin(an) * ln * 0.25 * math.sin(math.pi * tt),
                            cy_ + math.sin(an) * ln * tt + math.cos(an) * ln * 0.25 * math.sin(math.pi * tt)))
            lf.append(pts)
    lm = polys(lf)
    cv.shape(lm, vgrad('#3a8a34', '#1a4a20', 0.3, 1.0), bevel=0.012, gloss=0.35, shadow=0.35, outline=0.55)
    tex(cv, lm, noise(rng, 50, 2), 0.2)
    br = sline([(XMAX + 0.05, 0.86), (1.05, 0.85), (0.92, 0.87), (0.84, 0.90)], 0.022)
    cv.shape(br, '#5a3e28', bevel=0.008, gloss=0.15, shadow=0.35, outline=0.6)
    _toucan(cv, 0.93, 0.74, 0.13)
    return fin(cv)


# ============================================================== 9  Perito Moreno (blustery day)
@reg
def hz_nw_perito_moreno():
    cv = Canvas(6109)
    rng = cv.rng
    ic = MODE == 'icon'
    cv.fill(stops([(0, '#3e5a7c'), (0.28, '#7a94ae'), (0.45, '#c6ced6')]))
    cn = anoise(rng, 2.5, 7, 4)
    cl = np.clip((cn - 0.48) * 3, 0, 1) * (1 - smooth(0.3, 0.42, YN))
    cv.over('#e6eaee', cl * 0.8)
    cv.over('#5a6676', cl * smooth(0.55, 0.75, cn) * 0.55)
    if ic:
        wt, wb = 0.40, 0.70
    else:
        wt, wb = 0.47, 0.66
    if not ic:
        far = below([(x, 0.25 + 0.06 * abs(math.sin(x * 6 + 1)) + (rng.random() - 0.5) * 0.025) for x in xs_full(50)])
        cv.flat(far, '#7a8aa0')
        cv.over('#f2f6fa', far * np.clip((anoise(rng, 40, 10, 2) - 0.45) * 3, 0, 1) * (1 - smooth(0.26, 0.36, YN)) * 0.9)
        # the glacier surface receding up its valley
        gs = poly([(0.30, 0.33), (0.66, 0.33), (XMAX + 0.1, wt + 0.01), (XMIN - 0.1, wt + 0.01)])
        ang = np.arctan2(YN - 0.30, XN - 0.48)
        stripes = smooth(0.85, 0.97, np.cos(ang * 26))
        ser = np.abs(noise(rng, 50, 2) - 0.5) * 2
        g = hz('#f6f8fa', '#8aa6c0', (ser * 0.6)[..., None])
        cv.shape(gs, g, bevel=0.004, gloss=0, shadow=0, outline=0.2, grad=0)
        cv.over('#7a746e', gs * stripes * smooth(0.33, 0.45, YN) * 0.5)
        # dark beech forest on both flanks
        lf = poly([(XMIN - 0.1, 0.20), (-0.15, 0.21), (0.02, 0.27), (0.18, 0.35), (0.30, 0.42), (0.32, 0.50), (XMIN - 0.1, 0.62)])
        rf = poly([(XMAX + 0.1, 0.22), (1.12, 0.24), (0.96, 0.30), (0.80, 0.38), (0.68, 0.45), (0.66, 0.50), (XMAX + 0.1, 0.62)])
        for fm in (lf, rf):
            cv.shape(fm, vgrad('#3e5a3a', '#1e2e20', 0.2, 0.6), bevel=0.008, gloss=0, shadow=0.3, outline=0.45, grad=0)
            tex(cv, fm, noise(rng, 70, 3), 0.3)
            cv.over('#8a8a8a', fm * (1 - smooth(0.2, 0.3, YN)) * 0.4)
    # the ice front: jagged seracs, white above, electric blue below
    tops, shade = [], []
    x = XMIN - 0.1
    amp = 0.055 if not ic else 0.08
    while x < XMAX + 0.1:
        bw = (0.010 + 0.03 * rng.random()) * (1.0 if not ic else 1.5)
        ty = wt - amp * (0.2 + 0.8 * rng.random() ** 1.5) * (1 - 0.5 * smooth(0.3, 1.2, abs(x - 0.5)))
        kind = rng.random()
        if kind < 0.45:      # pointed serac
            tops += [(x, ty + amp * 0.35), (x + bw * (0.3 + 0.4 * rng.random()), ty), (x + bw, ty + amp * 0.3)]
        elif kind < 0.8:     # slanted block
            tops += [(x, ty + amp * 0.12), (x + bw * 0.15, ty), (x + bw * 0.9, ty + amp * 0.12), (x + bw, ty + amp * 0.3)]
        else:                # deep notch
            tops += [(x, ty + amp * 0.5), (x + bw * 0.5, ty + amp * 0.7), (x + bw, ty + amp * 0.45)]
        shade.append([(x + bw * 0.62, ty - 0.02), (x + bw, ty), (x + bw, wb + 0.01), (x + bw * 0.62 + 0.004, wb + 0.01)])
        x += bw
    face = poly(tops + [(tops[-1][0], wb), (tops[0][0], wb)])
    cr_ = anoise(rng, 100, 3, 3)
    t = smooth(wt - 0.03, wb, YN)
    col = hz('#f8fbff', '#2a84d4', (t ** 0.8)[..., None])
    col = hz(col, '#1a5aa8', (np.clip((cr_ - 0.6) * 4, 0, 1) * (0.4 + 0.6 * t))[..., None])
    col = hz(col, '#ffffff', (np.clip((0.4 - cr_) * 4, 0, 1) * 0.4 * (1 - t))[..., None])
    cv.shape(face, col, bevel=0.004, gloss=0.2, shadow=0.25, outline=0.45, grad=0, ambient=0.8)
    cv.over('#1c4a90', blur(polys(shade), 0.003) * face * 0.38)
    cv.over('#0e3a7a', face * smooth(wb - 0.05, wb, YN) * 0.3)
    # the collapse: a scar, a falling tower and a burst of spray
    cx = 0.56
    scar = poly([(cx - 0.03, wt - 0.06), (cx + 0.04, wt - 0.06), (cx + 0.035, wb), (cx - 0.035, wb)])
    cv.over('#1a56a8', scar * face * 0.8)
    cv.over('#7ab8f0', scar * face * smooth(cx + 0.01, cx - 0.03, XN) * 0.4)
    tw = poly([(cx - 0.005, wt - 0.075), (cx + 0.012, wt - 0.09), (cx + 0.03, wt - 0.08), (cx + 0.045, wt - 0.085),
               (cx + 0.05, wb - 0.03), (cx, wb - 0.03)])
    tw = rot(tw, -16, cx + 0.05, wb - 0.03)
    cv.shape(tw, vgrad('#ffffff', '#3a8ae0', wt - 0.09, wb), bevel=0.008, gloss=0.4, shadow=0.35, outline=0.55)
    cv.over('#1c5aa8', tw * smooth(cx + 0.03, cx + 0.07, XN) * 0.35)
    spr = ells([(cx + 0.05 + (rng.random() - 0.5) * 0.18, wb - rng.random() ** 1.5 * 0.12, 0.012 + 0.03 * rng.random(),
                 0.01 + 0.02 * rng.random()) for _ in range(40)], soft=1.5)
    cv.shape(spr, '#f4f8fc', bevel=0.012, gloss=0.2, shadow=0, outline=0.12)
    cv.add('#ffffff', ells([(cx + 0.05 + (rng.random() - 0.5) * 0.3, wb - rng.random() * 0.17, 0.003, 0.003)
                            for _ in range(80)]) * 0.8)
    # milky lake with floating ice
    lake = band(wb, 1.1)
    cv.over(vgrad('#8ab4b4', '#4a7a80', wb, 1.0), lake)
    reflect(cv, wb, lake * smooth(wb, wb + 0.01, YN), a=0.3, ripple=0.01, rng=rng)
    cv.add('#ffffff', lake * np.clip((anoise(rng, 3, 50, 2) - 0.62) * 4, 0, 1) * 0.25)
    rings = ring(cx + 0.05, wb + 0.03, 0.2, 0.03, 0.006) * lake
    cv.add('#ffffff', rings * 0.25)
    bergs = ((0.15, 0.75, 0.05), (0.35, 0.84, 0.035), (0.72, 0.78, 0.045), (0.86, 0.92, 0.06), (-0.12, 0.88, 0.07),
             (1.10, 0.80, 0.05)) if not ic else ((0.25, 0.82, 0.06), (0.78, 0.88, 0.05))
    for (x, y, s) in bergs:
        pts = [(x - s, y), (x - s * 0.7, y - s * 0.35), (x - s * 0.2, y - s * 0.5), (x + s * 0.3, y - s * 0.3),
               (x + s * 0.8, y - s * 0.4), (x + s, y)]
        bm = poly(pts)
        cv.shape(bm, vgrad('#ffffff', '#5aa8e0', y - s * 0.5, y), bevel=0.008, gloss=0.4, shadow=0, outline=0.45)
        cv.over('#4a7a90', ell(x, y + s * 0.08, s * 1.05, s * 0.08) * 0.4)
    return fin(cv) if not ic else fin(cv, 'jade')


# ============================================================== 10  Galapagos (clear morning)
def _tortoise(cv, x, base, s, d=-1):
    f = lambda u: x + d * u * s
    shell = spoly([(f(-0.5), base - s * 0.12), (f(-0.42), base - s * 0.45), (f(-0.1), base - s * 0.62),
                   (f(0.25), base - s * 0.58), (f(0.48), base - s * 0.38), (f(0.52), base - s * 0.12)], 5)
    legs = union(ell(f(-0.32), base - s * 0.06, s * 0.1, s * 0.08), ell(f(0.32), base - s * 0.06, s * 0.1, s * 0.08))
    neck = sline([(f(0.42), base - s * 0.2), (f(0.62), base - s * 0.32), (f(0.74), base - s * 0.36)], s * 0.12)
    head = ell(f(0.78), base - s * 0.36, s * 0.1, s * 0.07)
    sk = union(legs, neck, head)
    cv.shape(sk, '#6e6658', bevel=0.006, gloss=0.15, shadow=0.3, outline=0.55, ow=0.004)
    cv.shape(shell, vgrad('#5a5244', '#2a2620', base - s * 0.6, base), bevel=0.02, gloss=0.25, shadow=0.35, outline=0.6,
             ow=0.005)
    sc = Z()
    for (u, v, r) in ((-0.2, 0.42, 0.12), (0.1, 0.45, 0.12), (-0.32, 0.25, 0.1), (0.0, 0.24, 0.11), (0.3, 0.26, 0.1)):
        sc = union(sc, ring(f(u), base - s * v, r * s, r * s * 0.75, s * 0.018))
    cv.mul(sc * shell, 0.4)
    cv.flat(ell(f(0.8), base - s * 0.375, s * 0.015), '#101010')


def _iguana(cv, rng, x, base, s, d=1, lit='#ffffff'):
    f = lambda u: x + d * u * s
    body = spoly([(f(-0.4), base - s * 0.02), (f(-0.1), base - s * 0.14), (f(0.25), base - s * 0.15), (f(0.42), base - s * 0.11),
                  (f(0.42), base - s * 0.0), (f(0.0), base + s * 0.01)], 4)
    head = spoly([(f(0.38), base - s * 0.1), (f(0.5), base - s * 0.2), (f(0.62), base - s * 0.18), (f(0.66), base - s * 0.08),
                  (f(0.5), base - s * 0.02)], 4)
    tail = sline([(f(-0.35), base - s * 0.03), (f(-0.7), base + s * 0.0), (f(-1.0), base + s * 0.04)], s * 0.06)
    legs = lines_([[(f(0.25), base - s * 0.06), (f(0.32), base + s * 0.03)], [(f(-0.2), base - s * 0.05), (f(-0.28), base + s * 0.03)]],
                  s * 0.05)
    crest = polys([[(f(u - 0.035), base - s * 0.11), (f(u), base - s * (0.16 + 0.02 * (0.4 - abs(u - 0.1)))),
                    (f(u + 0.035), base - s * 0.11)] for u in np.linspace(-0.3, 0.42, 10)])
    m = union(body, head, tail, legs, crest)
    cv.shape(m, vgrad('#6e665e', '#2e2826', base - s * 0.22, base + s * 0.05), bevel=0.006, gloss=0.3, shadow=0.35,
             outline=0.6, ow=0.004)
    cv.over('#d8d0c8', head * smooth(base - s * 0.12, base - s * 0.2, YN) * 0.55)
    cv.over('#8a4a3a', body * np.clip((noise(rng, 90, 2) - 0.5) * 3, 0, 1) * 0.35)
    cv.flat(ell(f(0.56), base - s * 0.14, s * 0.012), '#0a0a0a')


def _crab(cv, x, y, s):
    legs = []
    for side in (-1, 1):
        for k in range(4):
            a = 0.3 + k * 0.32
            legs.append([(x + side * s * 0.3, y), (x + side * s * (0.55 + 0.1 * k), y - s * (0.25 - 0.12 * k)),
                         (x + side * s * (0.8 + 0.08 * k), y + s * 0.2)])
    lm = lines_(legs, s * 0.07)
    cl = union(ell(x - s * 0.32, y - s * 0.32, s * 0.12, s * 0.09), ell(x + s * 0.32, y - s * 0.32, s * 0.12, s * 0.09))
    body = ell(x, y - s * 0.05, s * 0.36, s * 0.22)
    m = union(lm, cl, body)
    cv.shape(m, '#e8402a', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6, ow=0.003)
    cv.over('#ffb040', body * smooth(y, y - s * 0.2, YN) * 0.4)
    cv.over('#4a7ad0', body * smooth(y - s * 0.02, y + s * 0.12, YN) * 0.5)


def _frigate(cv, x, y, s):
    w = polys([[(x, y), (x - s * 0.35, y - s * 0.1), (x - s * 0.55, y + s * 0.04), (x - s * 1.0, y - s * 0.05),
                (x - s * 0.55, y + s * 0.1), (x - s * 0.3, y + s * 0.02), (x, y + s * 0.08)],
               [(x, y), (x + s * 0.35, y - s * 0.1), (x + s * 0.55, y + s * 0.04), (x + s * 1.0, y - s * 0.05),
                (x + s * 0.55, y + s * 0.1), (x + s * 0.3, y + s * 0.02), (x, y + s * 0.08)],
               [(x - s * 0.04, y + s * 0.05), (x - s * 0.1, y + s * 0.42), (x, y + s * 0.2), (x + s * 0.1, y + s * 0.42),
                (x + s * 0.04, y + s * 0.05)]])
    cv.flat(union(w, ell(x, y + s * 0.03, s * 0.05, s * 0.09)), '#121216')
    cv.flat(ell(x, y + s * 0.1, s * 0.035, s * 0.04), '#d8202a')


@reg
def hz_nw_galapagos():
    cv = Canvas(6110)
    ic = MODE == 'icon'
    rg = np.random.default_rng(61101)
    yh, eye, f, z0 = (0.355, 1.50, 1.05, 1.50) if not ic else (0.400, 1.50, 1.05, 1.50)
    KS.free_sky(cv, '#2f7fd0', '#dff0f4', '#ffffff', horizon=yh, clouds=0.72, glow_=0.25)
    vx, vb, vh, vw = (0.300, yh + 0.004, 0.150, 0.44) if not ic else (0.26, yh + 0.004, 0.20, 0.42)
    vol = KP.curve_m([(vx - 1.05 * vw, vb + 0.01), (vx - 0.55 * vw, vb - 0.30 * vh), (vx - 0.26 * vw, vb - 0.72 * vh), (vx - 0.13 * vw, vb - vh), (vx - 0.03 * vw, vb - 0.93 * vh), (vx + 0.08 * vw, vb - 0.99 * vh), (vx + 0.24 * vw, vb - 0.70 * vh), (vx + 0.55 * vw, vb - 0.27 * vh), (vx + 1.05 * vw, vb + 0.01)], 7)
    vol = vol * band(-1, vb, 0.8)
    t0, t1, t2, t3 = KS.tile(2.6, 30), KS.tile(1.7, 31), KS.tile(1.2, 32), KS.tile(1.0, 33)
    rib = KS.samp(t1, (XN - vx) / np.maximum(YN - vb + 1.35 * vh, 0.02) * 0.32, YN * 0.6)
    q = np.clip(0.52 - 0.95 * (XN - vx) / vw + 0.17 * rib, 0, 1)
    cv.over(KS.lerp3('#54617a', '#b09a90', q), vol)
    cv.over('#c4d8e4', vol * KS.step(vb - 0.55 * vh, vb, YN) * 0.55)
    cv.over('#8a4436', blur(KP.tube([(vx + 0.02 * vw, vb - 0.95 * vh), (vx + 0.09 * vw, vb - 0.62 * vh), (vx + 0.20 * vw, vb - 0.38 * vh)], [0.010, 0.012, 0.004]), 0.004) * 0.6)
    KS.puff(cv, vx + 0.02 * vw, vb - 1.10 * vh, 0.050, 8, '#f6f4f2', (0.042, -0.026), 0.75)
    # ------------------------------------------------------------ black lava in slabs, its edge torn by the sea; far off a hilly island with a pale beach
    kind = np.random.default_rng(77).random((200000, 3)).astype(np.float32)
    iw = (2.6, 18.5, 6.4, 3.6) if not ic else (3.6, 15.0, 5.0, 3.0)

    def coast(gx, gz):
        c = 6.9 - 1.10 * np.clip(gx + 1.0, -3, 1.6) - 0.35 * np.clip(gx - 0.6, 0, 9) + 0.42 * KS.samp(t1, gx * 0.16, gz * 0.10)
        return c - gz

    def cells(gx, gz, k):
        x, z = gx + 0.07 * KS.samp(t0, gx * 0.4, gz * 0.4), gz + 0.07 * KS.samp(t0, gx * 0.4 + 0.5, gz * 0.4)
        d1, b, num = np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.float32), np.zeros(gx.shape, np.int32)
        q = g3_cells(x[k], z[k], 0.62, 9, 40, 40)
        d1[k], b[k], num[k] = q[0], q[1], q[2]
        return d1, b, num

    def hf(gx, gz):
        s = coast(gx, gz)
        d1, b, num = cells(gx, gz, (gz < 9.5) & (s > -0.5))
        r = kind[num % 200000]
        slab = (0.02 + 0.13 * r[..., 0]) * KS.step(0.0, 0.055, b) + 0.05 * KS.step(0.0, 0.25, b) + (0.13 * (r[..., 1] - 0.5)) * d1
        rope = 0.007 * np.sin(d1 * 62 + 9 * r[..., 2] + 1.4 * KS.samp(t0, gx * 0.8, gz * 0.8)) * (r[..., 2] > 0.35)
        h = -0.10 + 0.32 * KS.step(-0.05, 1.5, s) + slab + rope + 0.022 * KS.samp(t1, gx * 0.6, gz * 0.6)
        if not ic:
            h = np.maximum(h, 0.40 * np.sqrt(np.clip(1 - ((gx - 1.42) / 0.98) ** 2 - ((gz - 3.05) / 0.62) ** 2, 0, 1)) + 0.10 * (slab - 0.05))     # the rock of the iguanas
            h = np.maximum(h, 0.34 * np.sqrt(np.clip(1 - ((gx - 0.52) / 0.34) ** 2 - ((gz - 4.20) / 0.36) ** 2, 0, 1)) + 0.10 * (slab - 0.05))
        h = np.where(s > -0.4, h, -1)
        e = 1 - ((gx - iw[0]) / iw[2]) ** 2 - ((gz - iw[1]) / iw[3]) ** 2
        far = 1.55 * np.clip(e, 0, 1) ** 0.8 * (1 + 0.32 * KS.samp(t1, gx * 0.05, gz * 0.05)) - 0.10
        return np.maximum(np.maximum(h, far), 0.0).astype(np.float32)
    cam = G3(hf, yh, eye, f, 0.5, z0, 60.0, sun=(-0.66, 0.62, -0.20), reach=1.6, steps=20, soft=0.12, ao=0.12)
    gx, gz = cam.gx, cam.gz
    s = coast(gx, gz)
    d1, b, num = cells(gx, gz, gz < 9.5)
    r = kind[num % 200000]
    n1, n2 = KS.samp(t2, gx * 0.7, gz * 0.7), KS.samp(t3, gx * 2.2, gz * 2.2)
    lava = KS.lerp3('#2e2a2c', '#6e625c', np.clip(0.22 + 0.55 * r[..., 1] + 0.12 * n1 + 0.06 * n2, 0, 1)) * (0.40 + 0.60 * KS.step(0.0, 0.05, b))[..., None]
    lava = KS.lerp3(lava, '#8a5240', 0.45 * KS.step(0.6, 1.5, n1 + 0.8 * (r[..., 2] - 0.4)))
    herb = KS.step(0.50, 0.95, KS.samp(t1, gx * 0.36 + 0.4, gz * 0.36 + 0.2) + 0.25 * n2) * KS.step(0.7, 1.5, s) * KS.step(0.02, 0.08, b)
    lava = KS.lerp3(lava, KS.lerp3('#c8442e', '#a8b84a', KS.step(-0.4, 0.9, n1)), 0.85 * herb)                                     # carpets of sesuvium, red and green
    lava = KS.lerp3(lava, '#d8d2c4', 0.35 * KS.step(1.2, 1.9, n2 + 0.4 * n1) * KS.step(0.1, 0.3, cam.h))
    e = 1 - ((gx - iw[0]) / iw[2]) ** 2 - ((gz - iw[1]) / iw[3]) ** 2
    isl = KS.lerp3('#8a6a48', '#a8a45a', np.clip(0.5 + 0.35 * KS.samp(t1, gx * 0.12, gz * 0.12), 0, 1))
    isl = KS.lerp3('#f6e8c4', isl, KS.step(0.10, 0.26, cam.h + 0.04 * n1))
    alb = KS.lerp3(lava, isl, (gz > 11).astype(np.float32))
    col = cam.lit(alb, '#fff2d0', '#a8c4e4', 1.12, 0.74)
    col = KS.lerp3(col, '#cfe4ec', np.clip(cam.fog(38.0, 1.3), 0, 0.85))
    sea = (cam.h <= 0.0015).astype(np.float32) * cam.land
    cam.put(cv, KS.lerp3(col, '#3fb4bc', sea))
    P = cam.p
    # ------------------------------------------------------------ the pinnacle rock at the end of the beach
    px, pz = (0.930, 15.2) if not ic else (0.86, 12.5)
    py = P(0, 0, pz)[1]

    def pinnacle():
        k = 1.0 if not ic else 1.15
        m = poly([(px + a * k, py - b * k) for a, b in ((-0.105, -0.004), (-0.092, 0.030), (-0.070, 0.052), (-0.052, 0.110), (-0.020, 0.172), (0.012, 0.222), (0.026, 0.226), (0.034, 0.190), (0.030, 0.140), (0.044, 0.094), (0.058, 0.050), (0.086, 0.022), (0.110, -0.004))])
        cv.over(hgrad('#e8c48c', '#7a5a48', px - 0.06 * k, px + 0.07 * k), m)
        KS.rock_face(cv, m, 5, 0.9)
        for j in range(6):
            y_ = py - (0.02 + 0.034 * j) * k
            cv.mul(blur(line([(px - 0.12, y_ + 0.012), (px + 0.12, y_ - 0.014)], 0.0045), 0.0015) * m, 0.26)
        cv.over('#cfe4ec', m * 0.14)
    cam.stand(cv, pz, pinnacle)
    if not ic:                                                                         # a small ship lies in the roads
        X, Y = 0.668, P(0, 0, 30.0)[1]

        def ship():
            u = 0.030
            for a, h in ((-0.75, 1.35), (0.05, 1.65), (0.75, 1.30)):
                cv.over('#5a4a42', KP.tube([(X + a * u, Y), (X + a * u, Y - h * u)], [0.0018, 0.0012]))
                for j in range(3):
                    y0, y1, w = Y - (0.36 + 0.36 * j) * h * u * 0.86, Y - (0.66 + 0.36 * j) * h * u * 0.86, (0.34 - 0.06 * j) * u
                    cv.over('#fbf6ea', poly([(X + a * u - w, y0), (X + a * u + w, y0), (X + a * u + 0.85 * w, y1), (X + a * u - 0.85 * w, y1)]))
            cv.over('#3a2c28', KP.curve_m([(X - 1.25 * u, Y - 0.24 * u), (X - 1.05 * u, Y + 0.02 * u), (X + 1.0 * u, Y + 0.02 * u), (X + 1.20 * u, Y - 0.20 * u), (X + 0.6 * u, Y - 0.13 * u), (X - 0.8 * u, Y - 0.13 * u)], 4))
            cv.over('#f0e2c4', line([(X - 1.1 * u, Y - 0.10 * u), (X + 1.05 * u, Y - 0.10 * u)], 0.0014))
        cam.stand(cv, 30.0, ship)
    # ------------------------------------------------------------ the bay: pale turquoise over the sand, blue where it is deep
    dist = np.minimum(np.maximum(-s, 0) / 3.4, 1)
    beach = np.clip((-e) / 0.75, 0, 1) if not ic else np.clip((-e) / 1.2, 0, 1)
    dp = np.clip(np.minimum(dist, beach + 0.25), 0, 1)
    deep = np.stack([np.interp(dp, [0, 0.18, 0.45, 0.8, 1.0], [C(c)[j] for c in ('#c4f4e4', '#6fe4d8', '#2cc0c8', '#1b8fbe', '#1a74ae')]) for j in range(3)], -1).astype(np.float32)
    w = cam.water(cv, sea, deep, 0.0, amp=0.60, near=0.22, far=0.62, big=1.2, glint=0.20)
    surf = np.exp(-((s + 0.10 + 0.05 * n1) / 0.075) ** 2) + 0.65 * np.exp(-((s + 0.52 + 0.10 * n1) / 0.055) ** 2) * KS.step(-0.3, 0.8, KS.samp(t1, gx * 0.4, gz * 0.4))
    edge = np.clip(blur(1 - sea, 0.0045) * 2.2, 0, 1) * sea
    cv.over('#ffffff', np.clip(np.maximum(surf, edge) * (0.78 + 0.25 * n2), 0, 1) * sea * KS.step(12, 9, gz) * cam.free())
    cv.over('#ffffff', np.exp(-((e + 0.035) / 0.022) ** 2) * sea * (gz > 11) * 0.8)
    if ic:
        g3_opuntia(cv, 0.110, 0.80, 0.50, seed=2)
        g3_tortoise(cv, 0.405, 0.885, 0.62, 1, shell='#86724e', skin='#9a8e7c', finch=False)
        g3_crab(cv, 0.86, 0.865, 0.125)
        return fin(cv, 'jade')
    # ------------------------------------------------------------ tree cacti, the tortoise, the crabs, the bird, the heap of iguanas
    hf0 = lambda x, z: float(cam.hf(np.float32([[x]]), np.float32([[z]]))[0, 0])
    for (x, z, h, sd_) in ((-3.7, 7.6, 1.9, 6), (-2.65, 6.3, 1.75, 3), (-1.15, 6.9, 1.5, 7)):
        X, Y = P(x, max(hf0(x, z) - 0.03, 0.05), z)
        cam.stand(cv, z, lambda: g3_opuntia(cv, X, Y, h * f / z, seed=sd_, k=0.10))
    g3_opuntia(cv, -0.165, 0.79, 0.62, seed=2)
    g3_booby(cv, 0.622, 0.695, 0.230, 1)
    for (x, y, s_, dd) in ((0.655, 0.835, 0.052, 1), (0.545, 0.815, 0.056, -1)):
        g3_crab(cv, x, y, s_, dd)
    for (x, y, s_, dd, c, tl, rd, sd_) in ((1.215, 0.782, 0.240, -1, '#736a62', 0.04, 0.0, 2), (1.030, 0.742, 0.240, -1, '#6a6260', 0.06, 0.95, 1), (0.805, 0.800, 0.225, 1, '#7a7066', 0.04, 0.0, 4), (1.110, 0.905, 0.315, -1, '#6a605a', 0.02, 1.0, 5)):
        g3_iguana(cv, x, y, s_, dd, c, tl, rd, sd_)
    g3_tortoise(cv, 0.135, 0.940, 0.560, 1, shell='#86724e', skin='#9a8e7c')
    for (x, y, s_, dd) in ((0.590, 0.940, 0.086, 1), (0.760, 0.955, 0.070, -1), (1.215, 0.960, 0.066, -1)):
        g3_crab(cv, x, y, s_, dd)
    for (x, y, s_, dd) in ((0.52, 0.115, 0.085, 1), (0.60, 0.165, 0.055, 1), (0.05, 0.10, 0.060, -1)):                                 # frigate birds
        G = lambda a, b: (x + dd * a * s_, y - b * s_)
        cv.over('#1e2026', union(KP.tube([G(-0.95, 0.10), G(-0.45, 0.34), G(-0.05, 0.05)], [0.02 * s_, 0.13 * s_, 0.16 * s_]), KP.tube([G(1.0, 0.26), G(0.50, 0.42), G(0.05, 0.05)], [0.02 * s_, 0.13 * s_, 0.16 * s_]),
                                 KP.tube([G(0.30, 0.02), G(0.0, 0.04), G(-0.35, -0.06), G(-0.68, -0.02)], [0.03 * s_, 0.13 * s_, 0.06 * s_, 0.015 * s_]), KP.tube([G(-0.3, -0.05), G(-0.66, -0.16)], [0.06 * s_, 0.012 * s_])))
    return fin(cv)


# ============================================================== 11  Matterhorn (alpenglow, cold blue valley)
MH = [(0.0, 0.54), (0.14, 0.48), (0.26, 0.43), (0.33, 0.39), (0.37, 0.33), (0.40, 0.25), (0.425, 0.18), (0.445, 0.125),
      (0.46, 0.092), (0.472, 0.074), (0.486, 0.066), (0.50, 0.072), (0.515, 0.095), (0.535, 0.135), (0.56, 0.18),
      (0.585, 0.205), (0.605, 0.212), (0.625, 0.25), (0.655, 0.31), (0.69, 0.37), (0.76, 0.42), (0.88, 0.47), (1.0, 0.54)]
MH_RIDGE = [(0.49, 0.068), (0.525, 0.18), (0.555, 0.30), (0.60, 0.42), (0.64, 0.54)]


def _matterhorn(cv, rng, pts, ridge, glow=1.0, base_y=0.54):
    m = poly(pts)
    si = int(np.argmin([p[1] for p in pts]))
    east = poly(pts[:si + 1] + ridge[1:] + [(pts[0][0], base_y)]) * m
    north = sub(m, east)
    top = min(p[1] for p in pts)
    hgt = base_y - top
    rock = strata(top, base_y, [(0, '#4a3e3a'), (0.22, '#6a605a'), (0.30, '#3e3430'), (0.5, '#5a524c'), (0.6, '#3a322e')],
                  rng, 0.1, 6)
    cv.shape(m, rock, bevel=0.005, gloss=0.05, shadow=0.2, outline=0.55, grad=0)
    tex(cv, m, anoise(rng, 30, 12, 3), 0.15)
    sn = anoise(rng, 6, 55, 3)
    snow = (np.clip((sn - 0.70) * 6, 0, 1) * east + np.clip((sn - 0.63) * 6, 0, 1) * north) * m
    cv.over('#eef2f8', snow * 0.85)
    low = smooth(top + hgt * 0.66, base_y, YN) * m
    cv.over('#e8eef6', low * np.clip((noise(rng, 20, 2) - 0.35) * 3, 0, 1) * 0.9)
    cv.over('#1e2a48', north * 0.5)
    cv.over('#2a3a62', east * smooth(top + hgt * 0.3, base_y, YN) * 0.35 * glow)
    gl = smooth(top + hgt * 0.42, top + hgt * 0.05, YN)
    cv.add('#ff7a4a', east * gl * 0.75 * glow)
    cv.add('#ff6a70', north * gl * 0.3 * glow)
    cv.add('#ffffff', east * (1 - glow) * smooth(0.6, -0.2, cylu(m)) * 0.1)
    return m


def _barn(cv, x, base, s):
    body = rect(x - s * 0.45, base - s * 0.75, x + s * 0.45, base - s * 0.2)
    roof = poly([(x - s * 0.58, base - s * 0.72), (x, base - s * 1.1), (x + s * 0.58, base - s * 0.72)])
    stilts = Z()
    for u in (-0.35, 0.0, 0.35):
        stilts = union(stilts, rect(x + u * s - s * 0.04, base - s * 0.2, x + u * s + s * 0.04, base),
                       ell(x + u * s, base - s * 0.2, s * 0.09, s * 0.03))
    cv.shape(stilts, '#8a8a8a', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5, ow=0.003)
    cv.shape(body, '#5a3a26', bevel=0.004, gloss=0.05, shadow=0.35, outline=0.6, ow=0.004)
    cv.mul(lines_([[(x + u * s, base - s * 0.75), (x + u * s, base - s * 0.2)] for u in np.linspace(-0.36, 0.36, 7)], 0.002) * body, 0.4)
    cv.flat(rect(x - s * 0.08, base - s * 0.6, x + s * 0.08, base - s * 0.25), '#2a1a12')
    cv.shape(roof, '#7a7c84', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6, ow=0.004)


def _larch(rng, x, base, h):
    return pine_pts(x, base, h, h * 0.38, 6, rng)


@reg
def hz_nw_matterhorn():
    cv = Canvas(6111)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        pts = [(0.5 + (x - 0.5) * 1.35, 0.13 + (y - 0.066) * 1.45) for (x, y) in MH]
        rdg = [(0.5 + (x - 0.5) * 1.35, 0.13 + (y - 0.066) * 1.45) for (x, y) in MH_RIDGE]
        cv.fill(stops([(0, '#0e2a6a'), (0.5, '#2e5aa8'), (0.85, '#7aa4d8')]))
        _matterhorn(cv, rng, pts, rdg, glow=0.25, base_y=0.82)
        gl = below([(XMIN, 0.80), (0.3, 0.77), (0.6, 0.78), (XMAX, 0.76)])
        cv.shape(gl, vgrad('#f4f8fc', '#a8bcd8', 0.76, 1.0), bevel=0.01, gloss=0.2, outline=0.4, grad=0)
        return fin(cv, 'jade')
    cv.fill(stops([(0, '#1c3a72'), (0.22, '#4a74b2'), (0.42, '#a8bcd8'), (0.52, '#f0d0c8')]))
    sk = [(randx(rng), rng.random() * 0.12) for _ in range(14)]
    cv.add('#ffffff', ells([(x, y, 0.0015, 0.0015) for (x, y) in sk]) * 0.35)
    # side ranges in cold shadow
    for (pts, c) in (([(XMIN - 0.1, 0.36), (-0.14, 0.33), (-0.04, 0.37), (0.06, 0.42), (0.2, 0.50), (0.3, 0.56)], '#6a7ca0'),
                     ([(0.74, 0.56), (0.86, 0.46), (0.98, 0.40), (1.08, 0.36), (1.18, 0.38), (XMAX + 0.1, 0.40)], '#647698')):
        rm = below(pts)
        cv.shape(rm, vgrad(c, '#3e4c70', 0.33, 0.6), bevel=0.008, gloss=0, shadow=0, outline=0.3, grad=0)
        cv.over('#e6ecf6', rm * np.clip((anoise(rng, 20, 30, 2) - 0.45) * 3, 0, 1) * 0.7)
        cv.add('#ff9a90', rm * smooth(0.40, 0.34, YN) * 0.25)
    _matterhorn(cv, rng, MH, MH_RIDGE)
    # dark slopes of the middle ground
    mg = below([(XMIN - 0.1, 0.535), (0.0, 0.53), (0.2, 0.55), (0.4, 0.545), (0.6, 0.555), (0.85, 0.535), (XMAX + 0.1, 0.545)])
    cv.shape(mg, vgrad('#3a5068', '#24343e', 0.55, 0.7), bevel=0.006, gloss=0, shadow=0.15, outline=0.35, grad=0)
    tex(cv, mg, noise(rng, 60, 2), 0.2)
    # the lake
    lk = spoly([(XMIN - 0.1, 0.645), (0.1, 0.635), (0.4, 0.63), (0.7, 0.635), (1.0, 0.64), (XMAX + 0.1, 0.65), (XMAX + 0.1, 0.94),
                (0.75, 0.95), (0.4, 0.955), (0.1, 0.94), (XMIN - 0.1, 0.92)], 3)
    cv.over('#2e4058', lk)
    reflect(cv, 0.505, lk, a=0.92, dark=0.12, tint='#3a5a8a', ta=0.12, ripple=0.003, rng=rng)
    cv.add('#ffffff', lk * np.clip((anoise(rng, 2, 90, 2) - 0.66) * 5, 0, 1) * 0.12)
    # meadow shore
    sh = below([(XMIN - 0.1, 0.93), (0.1, 0.94), (0.4, 0.955), (0.7, 0.95), (XMAX + 0.1, 0.93)])
    cv.shape(sh, vgrad('#3e5a3a', '#22321e', 0.93, 1.0), bevel=0.006, gloss=0, outline=0.4, grad=0)
    mm = below([(XMIN - 0.1, 0.60), (0.0, 0.615), (0.22, 0.64), (0.3, 0.66), (XMIN - 0.1, 0.70)]) * band(0.5, 0.72)
    mm2 = below([(0.70, 0.66), (0.82, 0.635), (1.0, 0.62), (XMAX + 0.1, 0.61)]) * band(0.5, 0.70)
    for z in (mm, mm2):
        cv.shape(z, vgrad('#4a6a44', '#2a3a28', 0.6, 0.7), bevel=0.006, gloss=0, outline=0.35, grad=0)
    _barn(cv, 0.86, 0.645, 0.07)
    # golden larches in the blue shadow
    lp = []
    for (x, b, h) in ((-0.22, 0.70, 0.26), (-0.12, 0.69, 0.2), (-0.03, 0.66, 0.14), (0.08, 0.655, 0.10), (0.18, 0.66, 0.07),
                      (0.96, 0.64, 0.12), (1.06, 0.64, 0.18), (1.17, 0.66, 0.24), (0.76, 0.665, 0.06)):
        lp.append(_larch(rng, x, b, h))
    lm = polys(lp)
    cv.shape(lm, vgrad('#c8943a', '#8a5a2a', 0.4, 0.7), bevel=0.006, gloss=0.1, shadow=0.3, outline=0.5)
    tex(cv, lm, noise(rng, 80, 2), 0.25)
    cv.over('#3a4a70', lm * 0.25)
    return fin(cv)


# ============================================================== 12  Maelstrom (storm, midnight-sun gleam)
def _whirl(cv, rng, cx, cy, rx, ry, arms=3, tight=6.0):
    u = (XN - cx) / rx
    v = (YN - cy) / ry
    r = np.sqrt(u * u + v * v) + 1e-4
    th = np.arctan2(v, u)
    nz = noise(rng, 14, 3)
    env = smooth(1.15, 0.85, r) * smooth(0.10, 0.22, r)
    a1 = np.sin(arms * th + tight * np.log(r) + nz * 2.2)
    foam = smooth(0.35, 0.85, a1) * env
    fine = smooth(0.6, 0.95, np.sin(arms * 6 * th + tight * 5 * np.log(r) + nz * 6)) * env
    disc = smooth(1.2, 0.9, r)
    cv.over(hz('#1a4a52', '#0c2a32', smooth(1.0, 0.3, r)[..., None]), disc)
    cv.over('#2a6a6e', disc * smooth(0.3, 0.9, a1) * 0.4)
    cv.over('#e8f0f0', foam * 0.85)
    cv.over('#c8d8d8', fine * 0.35)
    fun = smooth(0.30, 0.18, r)
    cv.over('#06161a', fun * 0.95)
    wall = fun * (v < 0) * smooth(0.06, 0.2, r)
    cv.over(hz('#2e6e6a', '#0e2e30', smooth(-0.3, 0.0, v)[..., None]), wall * 0.85)
    cv.add('#aee0d8', wall * smooth(0.5, 0.9, np.sin(arms * 2 * th + tight * 2 * np.log(r))) * 0.25)
    cv.over('#000000', ell(cx, cy + ry * 0.04, rx * 0.06, ry * 0.06, soft=2) * 0.9)


def _nordboat(cv, x, base, s, tilt=0.0, sailc='#d8ccb0'):
    hull = spoly([(x - s * 0.55, base - s * 0.28), (x - s * 0.4, base - s * 0.05), (x, base), (x + s * 0.4, base - s * 0.05),
                  (x + s * 0.55, base - s * 0.3), (x + s * 0.3, base - s * 0.14), (x - s * 0.3, base - s * 0.14)], 4)
    mast = rect(x - s * 0.015, base - s * 0.95, x + s * 0.015, base - s * 0.12)
    sail = poly([(x - s * 0.32, base - s * 0.85), (x + s * 0.34, base - s * 0.88), (x + s * 0.38, base - s * 0.3),
                 (x - s * 0.28, base - s * 0.28)])
    m = union(hull, mast, sail)
    if tilt:
        hull, mast, sail = (rot(k, tilt, x, base) for k in (hull, mast, sail))
    cv.shape(mast, '#4a3424', bevel=0.002, gloss=0, shadow=0.2, outline=0.5, ow=0.003)
    cv.shape(sail, vgrad(sailc, '#8a8070', base - s * 0.9, base - s * 0.3), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55,
             ow=0.004)
    cv.shape(hull, '#3a2a1e', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.6, ow=0.004)


@reg
def hz_nw_maelstrom():
    cv = Canvas(6112)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        cv.fill(vgrad('#1e4c58', '#0e2a32', 0, 1))
        cv.add('#5aa0a0', np.clip((anoise(rng, 6, 18, 2) - 0.6) * 3, 0, 1) * 0.25)
        _whirl(cv, rng, 0.5, 0.54, 0.38, 0.33, 3, 5.0)
        rk = spoly([(0.06, 0.24), (0.12, 0.12), (0.22, 0.08), (0.30, 0.14), (0.26, 0.22), (0.14, 0.27)], 3)
        cv.shape(rk, '#3a3a40', bevel=0.012, gloss=0.2, shadow=0.4, outline=0.6)
        cv.over('#4a6a3a', rk * smooth(0.16, 0.1, YN) * 0.7)
        _nordboat(cv, 0.80, 0.30, 0.14, tilt=-14)
        return fin(cv, 'jade')
    hor = 0.44
    cv.fill(stops([(0, '#1e242e'), (0.25, '#3a4452'), (0.38, '#6a6c6e'), (hor, '#c8a870')]))
    cn = noise(rng, 4, 4)
    cv.over('#141a22', np.clip((cn - 0.45) * 3, 0, 1) * 0.7 * (1 - smooth(0.3, 0.42, YN)))
    cv.over('#8a8a88', np.clip((0.35 - cn) * 4, 0, 1) * 0.4 * (1 - smooth(0.3, 0.4, YN)))
    sun(cv, 0.60, hor - 0.006, 0.014, core='#fff6d8', halo='#ffc060', glow=0.9, spread=6)
    cv.add('#ffc870', np.clip(1 - np.abs(YN - hor + 0.02) / 0.03, 0, 1) * smooth(0.0, 0.4, XN) * smooth(1.1, 0.75, XN) * 0.35)
    # Lofoten walls: black islands with snow on their peaks
    far = below([(x, hor - 0.02 - 0.04 * abs(math.sin(x * 8)) * (abs(x - 0.6) > 0.15)) for x in xs_full(60)])
    cv.flat(far, '#3e4654')
    li = poly([(XMIN - 0.1, 0.12), (-0.18, 0.10), (-0.10, 0.17), (-0.04, 0.13), (0.03, 0.22), (0.10, 0.30), (0.18, 0.40),
               (0.24, 0.47), (XMIN - 0.1, 0.50)])
    ri = poly([(XMAX + 0.1, 0.16), (1.16, 0.13), (1.08, 0.20), (1.02, 0.17), (0.94, 0.27), (0.86, 0.38), (0.80, 0.46),
               (XMAX + 0.1, 0.50)])
    for m in (li, ri):
        cv.shape(m, vgrad('#2e3038', '#14161a', 0.1, 0.5), bevel=0.008, gloss=0.05, shadow=0.2, outline=0.5, grad=0)
        tex(cv, m, anoise(rng, 30, 30, 3), 0.25)
        cv.over('#e8ecf0', m * np.clip((anoise(rng, 40, 25, 2) - 0.58) * 4, 0, 1) * smooth(0.36, 0.18, YN) * 0.8)
        cv.over('#4a6040', m * smooth(0.40, 0.48, YN) * 0.3)
    # dark green sea, streaked, with the midnight-sun path
    sea = band(hor, 1.1) * sub(band(0, 1.1), union(li, ri))
    cv.over(vgrad('#2e5a5e', '#0e2a30', hor, 1.0), sea)
    st = anoise(rng, 4, 60, 3)
    cv.add('#8ab8b0', sea * np.clip((st - 0.6) * 4, 0, 1) * 0.25)
    cv.add('#ffd080', sea * np.clip(1 - np.abs(XN - 0.6) / (0.03 + (YN - hor) * 0.4), 0, 1) * np.clip((st - 0.45) * 3, 0, 1)
           * smooth(0.65, hor, YN) * 0.6)
    _whirl(cv, rng, 0.48, 0.71, 0.44, 0.17, 3, 6.0)
    # whitecaps elsewhere
    wc = ells([(randx(rng), hor + 0.02 + rng.random() ** 1.5 * 0.55, 0.01 + rng.random() * 0.03, 0.003) for _ in range(70)])
    cv.add('#e0ecec', wc * sea * 0.5)
    _nordboat(cv, 0.83, 0.62, 0.10, tilt=-12)
    birds(cv, [(0.30, 0.20), (0.36, 0.17), (0.70, 0.26), (0.26, 0.28)], 0.014, '#e8ecef', 0.9, 0.004)
    return fin(cv)


# ============================================================== 13  Cappadocia (pastel dawn)
def _chimney(cv, rng, xc, base, h, w, cap=True, haze=0.0, hc='#f0d8d0', doors=0, dove=False, lean=0.0):
    top = base - h
    j = lambda: 1 + (rng.random() - 0.5) * 0.12
    if cap:
        pts = [(xc - w * 1.0, base), (xc - w * 0.72 * j(), base - h * 0.10), (xc - w * 0.5 * j(), base - h * 0.32),
               (xc - w * 0.36 + lean * 0.4, base - h * 0.58), (xc - w * 0.27 + lean * 0.8, base - h * 0.8),
               (xc - w * 0.2 + lean, top + h * 0.09), (xc + w * 0.2 + lean, top + h * 0.09),
               (xc + w * 0.27 + lean * 0.8, base - h * 0.8), (xc + w * 0.36 + lean * 0.4, base - h * 0.58),
               (xc + w * 0.5 * j(), base - h * 0.32), (xc + w * 0.72 * j(), base - h * 0.10), (xc + w * 1.0, base)]
    else:
        pts = [(xc - w * 1.0, base), (xc - w * 0.7 * j(), base - h * 0.12), (xc - w * 0.45 * j(), base - h * 0.38),
               (xc - w * 0.26 + lean * 0.5, base - h * 0.66), (xc - w * 0.1 + lean, top + h * 0.05), (xc + lean, top),
               (xc + w * 0.1 + lean, top + h * 0.05), (xc + w * 0.26 + lean * 0.5, base - h * 0.66),
               (xc + w * 0.45 * j(), base - h * 0.38), (xc + w * 0.7 * j(), base - h * 0.12), (xc + w * 1.0, base)]
    m = spoly(pts, 4)
    u = cylu(m)
    l = litf(u, -0.7)
    bnd = strata(top, base, [(0, '#ead2b6'), (0.35, '#e2c0a2'), (0.55, '#e8ceb2'), (0.75, '#d8b090')], rng, 0.1, 10, 0.06)
    col = bnd * (0.62 + 0.45 * l)[..., None]
    col = col * (1 - np.clip((anoise(rng, 80, 6, 2) - 0.55) * 2, 0, 1) * 0.12)[..., None]
    col = hz(col, '#a888a8', (smooth(0.2, 1.0, u) * 0.35)[..., None])
    col = hz(col, hc, haze)
    cv.shape(m, np.clip(col, 0, 1), bevel=0, gloss=0, shadow=0.25 * (1 - haze), outline=0.5 * (1 - haze), grad=0, ow=0.006)
    cv.add('#ffc890', m * l * 0.12 * (1 - haze))
    if cap:
        cw = w * 0.52
        ch = max(h * 0.15, w * 0.34)
        cm = spoly([(xc - cw * 0.9 + lean, top + ch * 0.75), (xc - cw * 1.05 + lean, top + ch * 0.35),
                    (xc - cw * 0.6 + lean, top - ch * 0.05), (xc + cw * 0.1 + lean, top - ch * 0.15),
                    (xc + cw * 0.8 + lean, top + ch * 0.1), (xc + cw * 1.05 + lean, top + ch * 0.55),
                    (xc + cw * 0.85 + lean, top + ch * 0.8), (xc + lean, top + ch * 0.85)], 3)
        cv.shape(cm, hz('#5a4c48', hc, haze), bevel=0.006, gloss=0.15, shadow=0.3 * (1 - haze), outline=0.55 * (1 - haze), ow=0.005)
        cv.add('#ffb890', cm * smooth(xc + lean, xc + lean - w * 0.4, XN) * 0.15 * (1 - haze))
    ops = []
    for k in range(doors):
        yy = base - h * (0.18 + 0.2 * k)
        xx = xc + (rng.random() - 0.5) * w * 0.4
        ww = w * 0.09
        if k == 0:
            ops.append(union(rect(xx - ww, yy - ww * 2.4, xx + ww, yy), ell(xx, yy - ww * 2.4, ww, ww)))
        else:
            ops.append(rect(xx - ww * 0.8, yy - ww * 1.6, xx + ww * 0.8, yy))
    if dove:
        for i in range(4):
            for j in range(2):
                xx = xc - w * 0.22 + i * w * 0.15
                yy = base - h * 0.62 - j * h * 0.06
                ops.append(rect(xx - w * 0.03, yy - w * 0.05, xx + w * 0.03, yy))
    if ops:
        om = union(*ops) * m
        cv.shape(om, '#3a2a2a', bevel=0, gloss=0, shadow=0, outline=0.2, grad=0, ow=0.003)
    return m


@reg
def hz_nw_cappadocia():
    cv = Canvas(6113)
    rng = cv.rng
    ic = MODE == 'icon'
    if ic:
        cv.fill(stops([(0, '#6a5aa0'), (0.35, '#d494b4'), (0.7, '#ffd0b0')]))
        sun(cv, 0.22, 0.70, 0.05, core='#fff4d8', halo='#ffc8a0', glow=0.6, spread=4)
        cv.flat(below([(x, 0.80 + 0.01 * math.sin(x * 7)) for x in xs_full(20)]), vgrad('#c8a088', '#7a5a50', 0.8, 1))
        _chimney(cv, rng, 0.22, 0.84, 0.36, 0.13, cap=False, haze=0.35)
        _chimney(cv, rng, 0.56, 0.92, 0.70, 0.27, cap=True, doors=2)
        return fin(cv, 'jade')
    hor = 0.55
    cv.fill(stops([(0, '#5e5c9e'), (0.2, '#a090c0'), (0.38, '#eab4bc'), (hor, '#ffe0b8')]))
    cl = np.clip((anoise(rng, 3, 10, 3) - 0.58) * 3, 0, 1) * (1 - smooth(0.3, 0.45, YN))
    cv.over('#ffc8c0', cl * 0.6)
    sun(cv, -0.12, hor - 0.02, 0.03, core='#fff6e0', halo='#ffc890', glow=0.7, spread=6)
    # Mount Erciyes, faint and snowy
    er = spoly([(0.55, hor + 0.005), (0.70, hor - 0.09), (0.77, hor - 0.15), (0.80, hor - 0.16), (0.84, hor - 0.14),
                (0.92, hor - 0.08), (1.06, hor + 0.005)], 4)
    cv.flat(er, '#b8a0c0')
    cv.over('#fff4f8', er * (1 - smooth(hor - 0.12, hor - 0.09, YN)) * 0.85)
    cv.add('#ffc0a0', er * smooth(0.80, 0.70, XN) * 0.2)
    # rounded, banded tuff ridges (Rose Valley)
    for (y, amp, hzv, sc) in ((hor - 0.01, 0.06, 0.45, 5), (hor + 0.05, 0.08, 0.22, 4)):
        n = noise(rng, sc, 3)[int(H * 0.5), :]
        prof = y - amp * np.clip((n - 0.25) / 0.5, 0, 1)
        rm = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.5)
        bandc = strata(y - amp, y + 0.12, [(0, '#f2e2d4'), (0.2, '#eac2b2'), (0.35, '#f4e6d8'), (0.5, '#e4b8a8'),
                                          (0.7, '#ecd4c4'), (0.85, '#dcb0a2')], rng, 0.25, 12, 0.05)
        cv.shape(rm, hz(bandc, '#e8c8c8', hzv), bevel=0.012, depth=0.6, gloss=0.05, shadow=0, outline=0.15 + 0.2 * (1 - hzv),
                 grad=0, ambient=0.75)
        cv.mul(rm * np.clip((anoise(rng, 60, 8, 2) - 0.55) * 3, 0, 1), 0.15)
    # far little chimneys
    for (x, b, h, w, cap) in ((-0.20, 0.68, 0.12, 0.05, True), (-0.06, 0.69, 0.09, 0.04, False), (0.05, 0.70, 0.14, 0.05, True),
                              (0.40, 0.70, 0.10, 0.04, False), (0.95, 0.69, 0.13, 0.05, True), (1.08, 0.68, 0.10, 0.045, False),
                              (1.20, 0.69, 0.14, 0.05, True)):
        _chimney(cv, rng, x, b, h, w, cap, haze=0.45)
    # valley floor, vineyards and poplars
    vf = below([(x, 0.72 + 0.008 * math.sin(x * 5)) for x in xs_full(30)])
    cv.over(vgrad('#d8b49a', '#a4826a', 0.72, 1.0), vf)
    vr = []
    for i in range(9):
        y = 0.80 + i * 0.022
        vr.append([(XMIN - 0.1, y), (-0.0, y + 0.01)])
        vr.append([(0.98, y + 0.005), (XMAX + 0.1, y)])
    cv.over('#6a8a44', lines_(vr, 0.006) * 0.8)
    pop = []
    for (x, b, h) in ((0.24, 0.80, 0.22), (0.27, 0.79, 0.18), (0.74, 0.79, 0.2), (-0.12, 0.76, 0.2), (1.14, 0.77, 0.22)):
        pop.append(spoly([(x, b - h), (x + h * 0.08, b - h * 0.6), (x + h * 0.07, b - h * 0.15), (x, b),
                          (x - h * 0.07, b - h * 0.15), (x - h * 0.08, b - h * 0.6)], 4))
    pm = union(*pop)
    cv.shape(pm, vgrad('#c8b450', '#5a7a34', 0.55, 0.8), bevel=0.006, gloss=0.15, shadow=0.3, outline=0.5)
    tex(cv, pm, anoise(rng, 60, 30, 2), 0.25)
    # rock-cut chapel facade in a cliff on the left
    cliff = spoly([(XMIN - 0.1, 0.52), (-0.18, 0.50), (-0.06, 0.53), (0.02, 0.62), (0.06, 0.78), (XMIN - 0.1, 0.80)], 4)
    cv.shape(cliff, strata(0.5, 0.8, [(0, '#f0dcc8'), (0.3, '#e2b8a4'), (0.5, '#f2e2d2'), (0.8, '#d8a898')]), bevel=0.014,
             gloss=0.05, shadow=0.3, outline=0.5, grad=0)
    cx = -0.11
    fac = rect(cx - 0.06, 0.60, cx + 0.06, 0.74)
    cv.over('#c89a8a', fac * 0.5)
    arches = union(union(rect(cx - 0.018, 0.67, cx + 0.018, 0.74), ell(cx, 0.67, 0.018)),
                   *[union(rect(cx + d - 0.01, 0.645, cx + d + 0.01, 0.69), ell(cx + d, 0.645, 0.01)) for d in (-0.042, 0.042)])
    cv.shape(arches, '#3a2a2a', bevel=0, gloss=0, shadow=0, outline=0.3, grad=0)
    cv.shape(lines_([[(cx + d, 0.70), (cx + d, 0.74)] for d in (-0.028, 0.028)], 0.006), '#f4e4d4', bevel=0.002, shadow=0,
             outline=0.4)
    cv.shape(arc(cx, 0.62, 0.05, 0.03, 180, 360, 0.006), '#f4e4d4', bevel=0.002, shadow=0, outline=0.4)
    # the fairy chimneys
    for (x, b, h, w, cap) in ((0.42, 0.77, 0.24, 0.06, True), (0.60, 0.775, 0.20, 0.055, True), (0.93, 0.78, 0.20, 0.07, False),
                              (0.27, 0.775, 0.18, 0.06, True)):
        _chimney(cv, rng, x, b, h, w, cap, haze=0.15)
    _chimney(cv, rng, 0.17, 0.80, 0.30, 0.10, cap=False, dove=True, doors=1)
    _chimney(cv, rng, 0.34, 0.83, 0.40, 0.09, cap=True, lean=-0.008)
    _chimney(cv, rng, 0.83, 0.81, 0.33, 0.10, cap=True, lean=0.01)
    _chimney(cv, rng, 0.66, 0.85, 0.36, 0.12, cap=False, doors=3)
    _chimney(cv, rng, 0.50, 0.88, 0.52, 0.11, cap=True, doors=1)
    tufts = [[(x, 0.9 + rng.random() * 0.1), (x + 0.008, 0.88 + rng.random() * 0.08)] for x in (randx(rng) for _ in range(60))]
    cv.over('#8a9a5a', lines_(tufts, 0.004) * 0.7)
    return fin(cv)


# ============================================================== 14  Tsingy de Bemaraha (hot hazy noon)
def _spikes(rng, x0, x1, base, hmin, hmax, wmin, wmax, depth=0.35):
    pts = [(x0, base + depth)]
    rights = []
    x = x0
    while x < x1:
        w = wmin + (wmax - wmin) * rng.random()
        hh = hmin + (hmax - hmin) * rng.random() ** 1.6
        v = base - hh * 0.25 * rng.random()
        tx = x + w * (0.35 + 0.3 * rng.random())
        r1, r2 = rng.random(), rng.random()
        pts += [(x, v), (x + (tx - x) * 0.55, base - hh * (0.42 + 0.25 * r1)), (x + (tx - x) * 0.62, base - hh * (0.48 + 0.25 * r1)),
                (tx, base - hh), (tx + (x + w - tx) * 0.35, base - hh * (0.62 + 0.2 * r2)),
                (tx + (x + w - tx) * 0.45, base - hh * (0.55 + 0.2 * r2))]
        rights.append([(tx, base - hh), (x + w, base - hh * 0.2), (x + w, base + depth), (tx, base + depth)])
        x += w
    pts += [(x, base), (x, base + depth)]
    return pts, rights


def _tsingy_layer(cv, rng, base, hmin, hmax, wmin, wmax, haze, hc='#c8d8e4', x0=None, x1=None, ol=0.3, trees=True):
    x0 = XMIN - 0.1 if x0 is None else x0
    x1 = XMAX + 0.1 if x1 is None else x1
    pts, rights = _spikes(rng, x0, x1, base, hmin, hmax, wmin, wmax)
    m = poly(pts)
    fl = anoise(rng, 160 * max(0.3, 1 - haze), 3, 2)
    col = hz('#8a8a88', '#c4c4bc', fl[..., None])
    col = hz(col, '#4e4e4e', (np.clip((fl - 0.7) * 3, 0, 1) * 0.6)[..., None])
    cv.shape(m, hz(col, hc, haze), bevel=0.003, gloss=0.1, shadow=0.2 * (1 - haze), outline=ol * (1 - haze), grad=0, ow=0.005)
    rm = polys(rights) * m
    cv.over(hz('#3e4048', hc, haze), rm * 0.45)
    cv.add('#fff8e0', sub(m, rm) * 0.08 * (1 - haze))
    if trees:
        tr = []
        for _ in range(int((x1 - x0) * 9)):
            xc = x0 + (x1 - x0) * rng.random()
            for _ in range(1 + int(rng.random() * 5)):
                x = xc + (rng.random() - 0.5) * 0.08
                tr += leafy(rng, x, base + 0.005 + rng.random() * hmax * 0.3, 0.01 + 0.03 * (hmax / 0.3), 4)
        tm = ells(tr)
        cv.shape(tm, hz('#3e8a30', hc, haze * 0.9), bevel=0.004, gloss=0.15, shadow=0.15 * (1 - haze), outline=0.3 * (1 - haze),
                 ow=0.004)
        tex(cv, tm, noise(rng, 90, 2), 0.25)
    return m


def _sifaka(cv, x, y, s):
    body = ell(x, y, s * 0.14, s * 0.26)
    head = ell(x - s * 0.02, y - s * 0.3, s * 0.1, s * 0.1)
    arms = lines_([[(x - s * 0.05, y - s * 0.15), (x - s * 0.18, y - s * 0.32), (x - s * 0.2, y - s * 0.42)],
                   [(x + s * 0.06, y - s * 0.15), (x + s * 0.12, y - s * 0.34)]], s * 0.07)
    legs = lines_([[(x - s * 0.05, y + s * 0.18), (x - s * 0.22, y + s * 0.12), (x - s * 0.2, y + s * 0.3)],
                   [(x + s * 0.06, y + s * 0.2), (x + s * 0.1, y + s * 0.36)]], s * 0.09)
    tail = sline([(x + s * 0.02, y + s * 0.22), (x + s * 0.1, y + s * 0.5), (x + s * 0.05, y + s * 0.8)], s * 0.07)
    m = union(body, head, arms, legs, tail)
    cv.shape(m, '#f6f2ea', bevel=0.008, gloss=0.25, shadow=0.35, outline=0.6, ow=0.004)
    cv.over('#5a3a2a', ell(x - s * 0.01, y - s * 0.36, s * 0.07, s * 0.04) * head)
    cv.over('#1a1414', ell(x - s * 0.05, y - s * 0.27, s * 0.055, s * 0.055) * head)
    cv.flat(ell(x - s * 0.07, y - s * 0.3, s * 0.015), '#e8b030')
    cv.over('#c8b090', arms * 0.25)


@reg
def hz_nw_tsingy():
    cv = Canvas(6114)
    rng = cv.rng
    ic = MODE == 'icon'
    hor = 0.26 if not ic else 0.22
    cv.fill(stops([(0, '#4e8ac8'), (0.14, '#9cbfdc'), (hor, '#e2eae8')]))
    sun(cv, 0.16, 0.07, 0.03, core='#fffef0', halo='#fff4c8', glow=0.6, spread=5)
    hc = '#d4e0e4'
    if ic:
        _tsingy_layer(cv, rng, hor + 0.06, 0.03, 0.06, 0.02, 0.04, 0.6, hc)
        _tsingy_layer(cv, rng, hor + 0.20, 0.06, 0.12, 0.04, 0.07, 0.3, hc)
        cv.over(vgrad('#3a4448', '#0e1412', 0.5, 0.9), blur(poly([(0.25, 0.5), (0.75, 0.5), (0.6, 1.1), (0.4, 1.1)]), 0.03)
                * smooth(0.45, 0.65, YN) * 0.9)
        cv.shape(ells(leafy(rng, 0.5, 0.95, 0.12, 10)), '#3e8a30', bevel=0.01, gloss=0.2, outline=0.4)
        lp, _ = _spikes(rng, XMIN - 0.1, 0.36, 1.05, 0.55, 0.82, 0.07, 0.11)
        rp, _ = _spikes(rng, 0.64, XMAX + 0.1, 1.05, 0.55, 0.80, 0.07, 0.11)
        for pts in (lp, rp):
            m = poly(pts)
            fl = anoise(rng, 60, 3, 2)
            cv.shape(m, hz('#8a8a88', '#d0d0c8', fl[..., None]), bevel=0.008, gloss=0.2, shadow=0.3, outline=0.6, grad=0)
            cv.over('#3e4048', m * smooth(0.5, 0.0, (np.sin(XN * 60) + 1) / 2) * 0.3)
        y0, y1 = 0.56, 0.55
        rop = [[(0.32, y0 - 0.06), (0.5, y0 + 0.0), (0.68, y1 - 0.06)], [(0.32, y0), (0.5, y0 + 0.06), (0.68, y1)]]
        cv.shape(lines_([cr(r, 6) for r in rop], 0.012), '#c8a060', bevel=0.003, gloss=0.2, shadow=0.3, outline=0.5)
        return fin(cv, 'jade')
    far = below([(x, hor + 0.005 + 0.004 * math.sin(x * 23)) for x in xs_full(80)])
    cv.flat(far, '#b4c4cc')
    for i, (b, h0, h1, w0, w1, hzv) in enumerate(((hor + 0.03, 0.015, 0.035, 0.008, 0.016, 0.72),
                                                   (hor + 0.07, 0.02, 0.05, 0.012, 0.024, 0.6),
                                                   (hor + 0.13, 0.03, 0.08, 0.016, 0.032, 0.46),
                                                   (hor + 0.21, 0.04, 0.11, 0.022, 0.044, 0.32),
                                                   (hor + 0.31, 0.06, 0.16, 0.03, 0.06, 0.18))):
        _tsingy_layer(cv, rng, b, h0, h1, w0, w1, hzv, hc)
    cv.over('#d8e4ea', band(hor, hor + 0.15) * smooth(hor + 0.15, hor, YN) * 0.25)
    # the chasm in the middle, trees at its floor
    ch = blur(poly([(0.26, 0.55), (0.74, 0.55), (0.62, 1.1), (0.38, 1.1)]), 0.03)
    cv.over(vgrad('#3a4448', '#0e1412', 0.55, 0.9), ch * smooth(0.5, 0.7, YN) * 0.92)
    tm = ells(leafy(rng, 0.5, 0.95, 0.12, 14))
    cv.shape(tm, '#2e6a28', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.45)
    cv.add('#c8ff80', tm * smooth(0.45, 0.6, XN) * 0.0)
    # foreground massifs, sharp and fluted
    lp, lr = _spikes(rng, XMIN - 0.1, 0.34, 1.05, 0.40, 0.88, 0.05, 0.09, 0.2)
    rp, rr = _spikes(rng, 0.66, XMAX + 0.1, 1.05, 0.40, 0.85, 0.05, 0.09, 0.2)
    for pts, rights in ((lp, lr), (rp, rr)):
        m = poly(pts)
        fl = anoise(rng, 90, 2.5, 3)
        col = hz('#7e7e7a', '#d2d2ca', fl[..., None])
        col = hz(col, '#3a3a3a', (np.clip((fl - 0.65) * 3, 0, 1) * 0.6)[..., None])
        cv.shape(m, col, bevel=0.008, gloss=0.2, shadow=0.35, outline=0.6, grad=0)
        cv.over('#30343c', polys(rights) * m * 0.5)
        cv.add('#fff6e0', m * smooth(0.6, 0.2, YN) * 0.06)
        tr = []
        for _ in range(16):
            tr += leafy(rng, pts[0][0] + (pts[-1][0] - pts[0][0]) * rng.random(), 0.88 + rng.random() * 0.12, 0.04, 5)
        tm = ells(tr) * m
        cv.shape(tm, '#4a9a38', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.4)
    # the rope bridge over the chasm
    yl, yr = 0.585, 0.57
    rails = [cr([(0.31, yl - 0.035), (0.5, yl - 0.0), (0.69, yr - 0.035)], 8), cr([(0.31, yl), (0.5, yl + 0.035), (0.69, yr)], 8)]
    deck = cr([(0.31, yl), (0.5, yl + 0.035), (0.69, yr)], 16)
    planks = [[(x, y - 0.002), (x, y + 0.008)] for (x, y) in deck[1:-1:2]]
    cv.shape(lines_(planks, 0.009), '#9a7448', bevel=0.002, gloss=0.1, shadow=0.3, outline=0.5, ow=0.003)
    hang = [[(x, y), (x, y - 0.035 + 0.0)] for (x, y) in deck[2:-2:4]]
    cv.shape(union(lines_(rails, 0.004), lines_(hang, 0.0025)), '#d0b080', bevel=0.001, gloss=0.2, shadow=0.25, outline=0.45,
             ow=0.003)
    _sifaka(cv, 0.82, 0.47, 0.17)
    return fin(cv)
