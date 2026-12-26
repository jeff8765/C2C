"""Skies, ground, water, hills, mountains, trees, fire, smoke and planets for the scene painter (December 2026).

kit.py takes its functions of the same names from here.  Every function keeps the name, the arguments, the return value and
the random numbers of the older one: it draws from cv.rng exactly as often as that did, so all the scenes that use it keep
their composition.  Whatever randomness the new detail needs comes from a second generator, _rng(cv).
"""
import math
import numpy as np
import cv2
from paint_loops import _dabs, _samp
from paint import *                                  # noqa: F401,F403  (Canvas, masks, colours, noise, MODE, U, W, H ...)
import paint as _P
import paint_light as L2
from kit_people import tube, _rng

ICON = MODE == 'icon'
FINE = 0.35 if ICON else 1.0                         # how much of the small detail an icon gets


# ============================================================================================================ helpers


_TILE = {}


def tile(beta=1.6, seed=1, n=512, sx=1.0, sy=1.0):
    """a seamless cloud-like texture n x n (mean 0, deviation 1); beta: 1 = rough, 2.4 = soft; sx > 1 = drawn out across, sy > 1 = drawn out downwards"""
    key = (beta, seed, n, sx, sy)
    if key not in _TILE:
        r = np.random.default_rng(seed)
        f = np.fft.fft2(r.standard_normal((n, n)))
        fy = np.fft.fftfreq(n)[:, None] * n * sy
        fx = np.fft.fftfreq(n)[None] * n * sx
        k = np.sqrt(fx * fx + fy * fy)
        k[0, 0] = 1e9
        a = np.real(np.fft.ifft2(f / k ** beta))
        a[~np.isfinite(a)] = 0
        _TILE[key] = ((a - a.mean()) / a.std()).astype(np.float32)
    return _TILE[key]


def samp(t, u, v):
    """texture t at (u, v), one tile = 1.0, repeats"""
    u, v = np.broadcast_arrays(np.asarray(u, np.float64), np.asarray(v, np.float64))
    return _samp(t, np.ascontiguousarray(u), np.ascontiguousarray(v))


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp3(a, b, t):
    """colours a, b (or H x W x 3), t = H x W"""
    a = C(a) if not (isinstance(a, np.ndarray) and a.ndim == 3) else a
    b = C(b) if not (isinstance(b, np.ndarray) and b.ndim == 3) else b
    return a + (b - a) * np.asarray(t, np.float32)[..., None]


def bright(c):
    c = C(c)
    return float(c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11)


def is_green(c):
    c = C(c)
    return c[1] > c[0] * 1.02 and c[1] > c[2] * 1.15


def dabs(cv, x, y, l, b, ang, col, op=0.8):
    """n soft ellipses: centre (x, y), half length l, half width b (units), angle (radians), colours n x 3"""
    n = len(x)
    if not n:
        return
    f = lambda a: np.ascontiguousarray(np.broadcast_to(np.asarray(a, np.float32), (n,)))
    col = np.ascontiguousarray(np.broadcast_to(np.asarray(col, np.float32), (n, 3)))
    ang = f(ang)
    _dabs(cv._own(), X0 + f(x) * U, f(y) * U, np.maximum(f(l) * U, 0.7), np.maximum(f(b) * U, 0.6), np.cos(ang), np.sin(ang),
          np.clip(col, 0, 1), f(op))


# ============================================================================================================ sky
SKIES = {
    #            top        bottom     cloud tint
    'day':     ('#2a6ac4', '#c2e2f6', '#ffffff'),
    'noon':    ('#3b78c2', '#f3d9a0', '#fff6dc'),
    'dawn':    ('#4a4a9a', '#f7b68a', '#ffe1c4'),
    'dusk':    ('#3a2a6e', '#f08a5a', '#ffc79a'),
    'night':   ('#070b22', '#1d2a55', '#3a4a80'),
    'storm':   ('#2a2f3c', '#77808c', '#aab2bc'),
    'arctic':  ('#5f8fc0', '#e6f3fa', '#ffffff'),
    'jungle':  ('#3f8a7a', '#d6efc0', '#f3ffe0'),
    'smog':    ('#5a4a3c', '#d9b98a', '#efd9b4'),
    'sepia':   ('#6a5236', '#e8cf9c', '#f6e7c4'),
    'mars':    ('#8a5a3c', '#e6b07a', '#f3cfa0'),
    'titan':   ('#6a3c10', '#e89a2c', '#ffc060'),
    'venus':   ('#b8892c', '#f6dc8a', '#fff0b8'),
}


def clouds_over(cv, r, horizon, light, shade, amount=0.35, sun=None):
    """heaped clouds that shrink and flatten towards the horizon, lit from the upper left (or from the sun)"""
    y = YN / max(horizon, 0.05)
    far = np.clip(1.0 - y, 0.0, 1) ** 0.8            # 1 overhead, 0 at the horizon
    ox, oy = r.random(), r.random()
    wide = 0.30 if ICON else 0.36
    k = 1.0 / (0.30 + 0.85 * far)                    # small clouds far away
    u, v = (XN - 0.5) * wide * k + ox, y * 0.95 * k * wide * 1.6 + oy
    big, small = tile(1.75, 21), tile(1.25, 22)
    lx, ly = 0.020, 0.026
    if sun:
        a = math.atan2(sun[1] - 0.25, sun[0] - 0.5)
        lx, ly = -0.030 * math.cos(a), -0.030 * math.sin(a)

    def dens(du, dv):
        q = samp(big, u + du, v + dv)
        w = samp(big, u * 2.3 + 0.37 + du * 2.3, v * 2.3 + 0.61 + dv * 2.3)
        s = np.abs(samp(small, u * 3.1 + du * 3.1, v * 3.1 + dv * 3.1))              # billows: round tops, sharp valleys
        return q + 0.42 * w - 0.30 * s * (1 if not ICON else 0.4)

    d = dens(0, 0)
    t0 = 0.95 - 1.35 * min(1.0, amount)              # how much of the sky they fill
    a = step(t0, t0 + 0.75, d)
    lit = np.clip(0.60 + 0.62 * (d - dens(-lx, -ly)) - 0.10 * (d - t0), 0, 1)
    a = a * np.clip(1.05 - y ** 5, 0, 1) * np.clip(0.45 + 1.25 * amount, 0, 0.92) * (0.75 if ICON else 1.0)
    if sun:
        dd = np.sqrt((XN - sun[0]) ** 2 + (YN - sun[1]) ** 2)
        lit = np.clip(lit + 0.55 * np.exp(-dd / 0.16), 0, 1)
    cv.over(lerp3(shade, light, lit), a)
    # thin high streaks
    s = samp(tile(1.6, 23, sx=2.6, sy=0.4), (XN - 0.5) * 0.5 + 0.12 * YN + oy, YN * 0.5 + ox)
    cv.over(light, step(0.7, 2.0, s) * np.clip(1 - y * 1.2, 0, 1) * 0.35 * min(1.0, amount * 2))


def free_sky(cv, top, bottom, cl='#ffffff', horizon=0.76, clouds=0.35, sun=None, ground=None, haze=0.4, ns=5, glow_=0.20, shade=None):
    """Sky from two colours: bright along the horizon, lit clouds of colour cl, sun = (x, y, r, colour), ground = colour below."""
    t = np.clip(YN[:, :1] / max(horizon, 0.01), 0, 1)
    g = C(top) + (C(bottom) - C(top)) * (t ** 1.15)[..., None]
    g = g + (lighten(bottom, 0.35) - C(bottom)) * (np.exp(-((1 - t) / 0.16) ** 2) * 0.55)[..., None]                  # brighter along the horizon
    cv.fill(np.array(np.broadcast_to(np.clip(g, 0, 1), (H, W, 3)), np.float32))
    gl = np.clip(1 - np.sqrt((XN - 0.15) ** 2 + (YN + 0.05) ** 2) / 1.3, 0, 1) ** 2
    cv.add(lighten(bottom, 0.3), gl * min(glow_, 0.05 + 0.25 * bright(bottom)))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(0.75 * np.exp(-d / (sr * 1.9)) + 0.42 * np.exp(-d / 0.26), 0, 1))
    if clouds:
        noise(cv.rng, ns, 3)                         # keeps the random numbers of the scene in step
        clouds_over(cv, _rng(cv, 1), horizon, cl, mix(mix(top, bottom, 0.42), cl, 0.22) if shade is None else shade, clouds, sun)
    if sun:
        cv.over(lighten(sc, 0.62), ell(sx, sy, sr, soft=1.5) * 0.96)
        cv.add(sc, np.clip(np.exp(-np.maximum(0, d - sr) / (sr * 0.7)), 0, 1) * 0.35 * (d > sr * 0.9))
    if ground is not None:
        land(cv, ground, horizon, haze_col=bottom if haze else None, haze=haze)


def sky(cv, preset='day', ground=None, horizon=0.76, sun=None, clouds=0.35, haze=0.4):
    """Gradient sky with lit clouds; optional lit ground band and sun (x, y, r, colour)."""
    top, bottom, cl = SKIES[preset]
    free_sky(cv, top, bottom, cl, horizon, clouds, sun, ground, haze, glow_=0.10 if preset in ('night', 'storm') else 0.20,
             shade=mix(mix(top, bottom, 0.42), cl, 0.22 if preset != 'night' else 0.05))


# ============================================================================================================ ground
def _plane(horizon, y1=1.02):
    """coordinates on the ground: u across, w away from the viewer, near = 0 at the horizon .. 1 at the lower edge"""
    near = np.clip((YN - horizon) / max(1e-3, y1 - horizon), 0, 1)
    p = 1.0 / (near * 0.92 + 0.075)
    return (XN - 0.5) * p, p, near


def _tufts(cv, r, col, y0, y1, m=None, stones=True):
    """grass on green ground, pebbles on bare ground; larger towards the viewer"""
    green = is_green(col)
    if ICON or not (green or stones):
        return
    n = int(1500 * W / U * min(1.5, max(0.0, y1 - y0) / 0.26))
    if n < 3:
        return
    t = np.sort(r.random(n) ** 0.62)                 # more of them, and larger, near the viewer
    y = y0 + 0.004 + (y1 - y0) * t
    x = XMIN + (XMAX - XMIN) * r.random(n)
    if m is not None:
        ok = m[np.clip((y * U).astype(int), 0, H - 1), np.clip((X0 + x * U).astype(int), 0, W - 1)] > 0.9
        t, y, x = t[ok], y[ok], x[ok]
        n = len(t)
        if n < 3:
            return
    size = 0.0016 + 0.0100 * t
    b = C(col) * (1.10 - 0.42 * t)[:, None]
    if green:                                        # tufts of grass: dark at the foot, light tips
        dabs(cv, x + 0.2 * size, y + 0.25 * size, size * 1.1, size * 0.30, -1.25 + 0.5 * (r.random(n) - 0.5), b * 0.66, 0.50)
        dabs(cv, x, y, size * 1.1, size * 0.20, -1.55 + 0.9 * (r.random(n) - 0.5), np.clip(b * np.float32([1.28, 1.22, 0.95]), 0, 1), 0.62 * (r.random(n) < 0.7))
    else:                                            # pebbles with a lit and a shaded side
        q = n // 3
        i = np.sort(r.choice(n, q, replace=False))
        f = size[i] * (0.35 + 0.65 * r.random(q))
        dabs(cv, x[i] + 0.35 * f, y[i] + 0.30 * f, f * 1.05, f * 0.55, 0.0, b[i] * 0.55, 0.55)
        dabs(cv, x[i], y[i], f, f * 0.55, 0.0, np.clip(b[i] * (1.05 + 0.25 * r.random((q, 1))), 0, 1), 0.85)
        dabs(cv, x[i] - 0.25 * f, y[i] - 0.18 * f, f * 0.5, f * 0.24, 0.0, np.clip(b[i] * 1.5, 0, 1), 0.55)


def free_ground(cv, y, top, bottom, rough=0.25, scale=14, m=None, y1=1.0, soft=1.0, stones=False):
    """Ground from y down, coloured top (far) -> bottom (near), with patches that grow towards the viewer; returns its mask."""
    gm = band(y, 1.06, soft) if m is None else m
    gn = noise(cv.rng, scale, 3)                     # the scene's own random numbers
    r = _rng(cv, 2)
    u, w, near = _plane(y, max(y1, y + 0.05) + 0.02)
    ox, oy = r.random(2)
    n1 = samp(tile(1.7, 31), u * 0.16 + ox, w * 0.30 + oy)
    n2 = samp(tile(1.0, 32), u * 0.42 + oy, w * 0.80 + ox)
    k = rough / 0.3
    tone = np.clip(1 + k * (0.085 * n1 + 0.055 * n2 * (0.4 + 0.6 * near) + 0.10 * (gn - 0.5)), 0.62, 1.34)[..., None]
    g = vgrad(top, bottom, y, y1) * tone
    col = mix(top, bottom, 0.4)
    if is_green(col):                                # drier and fresher patches
        g = g * (1 + (0.075 * k * n1)[..., None] * np.float32([1.25, 0.30, -0.9]))
    cv.over(np.clip(g, 0, 1), gm)
    if y1 - y > 0.06:
        _tufts(cv, r, col, y, min(1.0, y1), m, stones)
    return gm


def land(cv, col, horizon=0.76, haze_col=None, haze=0.4, rough=0.3):
    free_ground(cv, horizon, lighten(col, 0.16), darken(col, 0.36), rough, 14, stones=True)
    if haze_col is not None:
        cv.over(haze_col, np.clip(1 - np.abs(YN - horizon) / 0.06, 0, 1) * haze)


_WAVES = {}


def waves_tile(k0, seed, n=512, spread=5.0):
    """seamless water surface with waves of a typical length (k0 per tile) and short crests that run across the picture"""
    key = (k0, seed, spread)
    if key not in _WAVES:
        r = np.random.default_rng(seed)
        f = np.fft.fft2(r.standard_normal((n, n)))
        fy = np.fft.fftfreq(n)[:, None] * n
        fx = np.fft.fftfreq(n)[None] * n
        k = np.sqrt(fx * fx + fy * fy) + 1e-6
        a = np.exp(-(np.log(k / k0) / 0.42) ** 2) * np.abs(fy / k) ** spread
        h = np.real(np.fft.ifft2(f * a))
        h = h / h.std()
        h = h + 0.22 * (h * h - 1)                                                    # sharper crests, flatter troughs
        _WAVES[key] = ((h - h.mean()) / h.std()).astype(np.float32)
    return _WAVES[key]


def free_water(cv, horizon, top, bottom, y1=1.02, glint='#ffffff', waves=0.5, m=None, mirror=0.70):
    """Water from the horizon (or the far bank) down to y1, coloured top -> bottom, inside the mask m; returns the mask."""
    wm = band(horizon, max(y1, 1.0) + 0.01, 1.0) if m is None else m
    r = _rng(cv, 3)
    row = int(np.clip(horizon * U - 6, 0, H - 1))
    far = cv2.blur(cv._own()[max(0, row - int(0.05 * U)):row + 1].mean(0, keepdims=True), (int(0.12 * U) | 1, 1))       # what the sky does there
    y1 = max(y1, horizon + 0.03)
    u, w, near = _plane(horizon, y1)
    ox, oy = r.random(2)
    dw = 0.92 * w * w / max(1e-3, y1 - horizon)                                    # how fast the distance grows from one row to the next
    h, sl = np.zeros_like(u), np.zeros_like(u)
    for (k0, seed, su, sv, amp) in ((7, 41, 0.55, 0.50, 0.75), (13, 42, 0.62, 0.62, 0.62), (24, 44, 0.70, 0.80, 0.45)):
        t = waves_tile(k0, seed)
        rows = U / np.maximum(k0 * sv * dw, 1e-6)                                     # rows of pixels per wave: too few = they melt into a calm surface
        a = amp * step(2.5, 9.0, rows)
        if a.max() <= 0:
            continue
        x, y = u * su + ox + 0.37 * seed, -w * sv + oy + 0.11 * seed
        q = samp(t, x, y)
        h += a * q
        sl += a * (q - samp(t, x, y + 0.20 / k0)) * 1.3                               # the side of the wave: towards us = deep colour, away = sky
    base = vgrad(top, bottom, horizon, min(y1, 1.0))
    sky_ = np.broadcast_to(far, base.shape)
    base = base + (sky_ - base) * (mirror * np.exp(-near / 0.13) + 0.08)[..., None]
    k_ = 0.45 + 0.9 * min(1.0, waves)
    g = base * (1 + (k_ * (0.10 * np.clip(h, -2, 2.2) + 0.10 * np.clip(sl, -2, 2)))[..., None])
    g = g + (sky_ * 0.75 + 0.12 - g) * (k_ * 0.42 * step(0.35, 1.9, sl + 0.35 * h))[..., None]
    cv.over(np.clip(g, 0, 1), wm)
    crest = step(1.15, 2.3, h + 0.35 * sl) * (0.30 + 0.70 * near)
    cv.add(glint, crest * wm * waves * 0.60)
    if not ICON:
        spark = samp(tile(0.55, 43), u * 1.1 + ox, w * 1.6 + oy)
        cv.add(glint, step(2.0, 2.8, spark) * np.exp(-((near - 0.10) / 0.12) ** 2) * wm * waves * 0.7)
        if waves > 0.65:                                                              # white caps
            cv.over('#eef4f6', step(1.9, 2.5, h) * step(-0.6, 0.4, samp(tile(1.0, 45), u * 0.9 + oy, w * 1.4 + ox)) * wm * (0.25 + 0.65 * near) * (waves - 0.5) * 1.6)
    return wm


def sea(cv, col='#1f6fa8', horizon=0.66, glint='#ffffff', waves=0.5):
    """Water from the horizon down: it mirrors the sky far away, rolls and glints near by."""
    noise(cv.rng, 30, 2)
    free_water(cv, horizon, lighten(col, 0.16), darken(col, 0.40), 1.02, glint, waves)


def hills(cv, y, col, amp=0.06, seed_scale=3, soft=1.0):
    """A rolling ridge whose crest sits near y: light from the left, woods and folds on it, haze at its foot."""
    n = noise(cv.rng, seed_scale, 3)
    prof = y + (cv2.GaussianBlur(n[:1], (0, 0), sigmaX=0.012 * U)[0] - 0.5) * amp * 2
    m = (YN >= prof[None, :]).astype(np.float32)
    m = L2.gauss(m, soft)
    r = _rng(cv, 4)
    g = vgrad(lighten(col, 0.1), darken(col, 0.35), y - amp, 1.0)
    down = np.clip(YN - prof[None, :], 0, None)      # distance below the crest
    slope = cv2.GaussianBlur(np.gradient(prof).astype(np.float32)[None], (0, 0), sigmaX=0.012 * U)[0] * U
    lit = np.clip(-slope * 1.1, -0.30, 0.30)[None, :] * np.exp(-down / 0.09)
    ox, oy = r.random(2)
    fold = samp(tile(1.8, 51, sx=0.6, sy=1.0), XN * 0.75 + ox + 0.35 * down, down * 0.9 + oy)
    fine = samp(tile(1.0, 52), XN * 1.4 + oy, down * 3.2 + ox)
    q = 1 + lit + 0.085 * fold * np.clip(down / 0.03, 0, 1) + 0.045 * fine * FINE
    if is_green(col) and not ICON:                   # woods: dark dabs with lit crowns
        wood = step(0.55, 1.15, fold + 0.35 * samp(tile(1.4, 53), XN * 2.2 + ox, down * 5 + oy))
        q = q * (1 - 0.20 * wood)
    q = q + 0.16 * np.exp(-down / 0.007)             # light on the crest
    cv.over(np.clip(g * q[..., None], 0, 1), m)
    return m


def mountains(cv, y, col, n=4, height=0.26, snow=True, jitter=0.5):
    """Peaks above the baseline y: broken ridges, a lit and a shaded flank with ribs, snow that lies in the hollows."""
    nn = max(n, int(round(n * (XMAX - XMIN))))
    xs = np.linspace(XMIN + 0.05, XMAX - 0.05, nn) + (cv.rng.random(nn) - 0.5) * jitter / n
    order = np.argsort(-np.abs(xs - 0.5))            # edges first, centre last (in front)
    peaks = []
    for i in order:
        h = height * (0.65 + 0.5 * cv.rng.random())
        w = h * (0.75 + 0.3 * cv.rng.random())
        peaks.append((float(xs[i]), h, w))
    r = _rng(cv, 5)
    col = C(col)
    for (x, h, w) in peaks:
        w = w * 1.18                                 # broader feet
        top = y - h
        t = np.clip((YN - top) / (h + 0.012), 0, 1)  # 0 at the summit, 1 at the foot
        s = r.random() * 9
        jag = samp(tile(1.35, 61), t * 0.42 + s, np.full_like(t, 0.31 + s))
        jag2 = samp(tile(1.35, 61), t * 0.42 + s + 0.5, np.full_like(t, 0.77 + s))
        left = x - w * (t ** 0.92) * (1 + 0.10 * jag * (0.3 + t))
        right = x + w * (t ** 0.88) * (1 + 0.10 * jag2 * (0.3 + t))
        e = 1.6 / U
        m = np.clip((XN - left) / e, 0, 1) * np.clip((right - XN) / e, 0, 1) * np.clip((YN - top) / e, 0, 1) * np.clip((y + 0.012 - YN) / e, 0, 1)
        if m.max() <= 0:
            continue
        a = np.where(XN < x, (XN - x) / np.maximum(x - left, 1e-4), (XN - x) / np.maximum(right - x, 1e-4))          # -1 left edge .. 1 right edge
        ridge = 0.06 + 0.24 * t + 0.13 * samp(tile(1.5, 62), t * 0.55 + s, np.full_like(t, 0.13 + s))
        side = step(ridge + 0.05, ridge - 0.05, a)   # 1 on the lit flank
        ribs = samp(tile(1.45, 63, sx=0.6, sy=1.5), a * 0.62 * (0.35 + t) + s, t * 0.55 + s)
        small = samp(tile(1.05, 64), (XN - x) / h * 0.9 + s, (YN - top) / h * 0.7)
        lit = 0.52 + 0.50 * side + 0.17 * np.clip(ribs, -1.6, 1.6) + 0.07 * small * FINE
        rock = lerp3(darken(col, 0.42) * np.float32([0.90, 0.95, 1.12]), lighten(col, 0.16) * np.float32([1.06, 1.0, 0.92]), np.clip(lit - 0.25, 0, 1))
        if snow:
            line = 0.40 + 0.16 * ribs * 0.6 + 0.05 * small
            sn = step(line + 0.07, line - 0.05, t) * np.clip(0.75 + 0.6 * (ribs * 0.4 + side * 0.5), 0, 1)
            white = lerp3('#8fa6c8', '#fbfdff', np.clip(lit * 1.15 - 0.22, 0, 1))
            rock = lerp3(rock, white, sn)
        haze = step(0.55, 1.0, t) * 0.38             # the foot stands in the haze
        rock = lerp3(rock, mix(col, '#c4d2e2', 0.55), haze)
        cv.mul(np.clip(L2.gauss(m, 0.012 * U) - m, 0, 1), 0.22)
        cv.over(np.clip(rock, 0, 1), m)


# ============================================================================================================ trees
def crown(cv, clumps, leaf, seed, ragged=0.30, dark=0.55, light=0.30):
    """A crown of leaves from clumps (x, y, r, depth 0..1): one height field, lit from the upper left, then leaf dabs."""
    r = np.random.default_rng(seed)
    q = np.array(clumps, np.float32)
    pad = 0.35 * float(q[:, 2].max()) + 0.01
    x0, x1 = int(max(0, X0 + (q[:, 0] - q[:, 2]).min() * U - pad * U)), int(min(W, X0 + (q[:, 0] + q[:, 2]).max() * U + pad * U))
    y0, y1 = int(max(0, ((q[:, 1] - q[:, 2]).min() - pad) * U)), int(min(H, ((q[:, 1] + q[:, 2]).max() + pad) * U))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    X, Y = XN[y0:y1, x0:x1], YN[y0:y1, x0:x1]
    size = float(q[:, 2].mean())
    n1 = samp(tile(1.0, 71), X / size * 0.13 + r.random(), Y / size * 0.13 + r.random())
    hf = np.full(X.shape, -1.0, np.float32)
    dep = np.zeros(X.shape, np.float32)
    lg = np.zeros(X.shape, np.float32)
    for (x, y, rr, z) in q:
        d2 = ((X - x) ** 2 + ((Y - y) * 1.12) ** 2) / (rr * rr) + ragged * 0.55 * n1
        k = np.sqrt(np.clip(1 - d2, 0, 1)) * rr + z * size * 0.9
        k = np.where(d2 < 1, k, -1.0)
        up = k > hf
        hf = np.where(up, k, hf)
        g = 0.5 - 0.42 * ((X - x) * 0.62 + (Y - y) * 0.86) / rr                       # light on this clump
        lg = np.where(up, g, lg)
        dep = np.where(up, z, dep)
    m = L2.gauss((hf > -0.5).astype(np.float32), 0.0011 * U)
    ty = (Y - float((q[:, 1] - q[:, 2]).min())) / max(1e-4, float((q[:, 1] + q[:, 2]).max() - (q[:, 1] - q[:, 2]).min()))
    occ = np.clip((L2.gauss(np.where(hf > -0.5, hf, 0), 0.22 * size * U) - np.where(hf > -0.5, hf, 0)) / size * 1.6, 0, 1)   # hollows between the clumps
    lit = np.clip(lg + 0.10 * n1 + 0.16 * (0.5 - ty) - 0.55 * occ, 0, 1)
    leaf = C(leaf)
    c = lerp3(leaf * (1 - dark) * np.float32([0.80, 0.98, 1.05]), lighten(leaf, light) * np.float32([1.08, 1.05, 0.72]), step(0.08, 0.98, lit))
    v = cv._own()[y0:y1, x0:x1]
    sh = L2.gauss(m, 0.10 * size * U)
    v *= 1 - 0.20 * sh[..., None]
    L2.over(v, np.ascontiguousarray(np.clip(c, 0, 1), np.float32), np.ascontiguousarray(m, np.float32))
    if not ICON and size * U > 5:                    # leaves: light dabs where the light falls, dark ones in the shade
        n = int(min(1400, 34 * len(q) * (1 + size / 0.03)))
        px, py = r.integers(0, X.shape[1], n), r.integers(0, X.shape[0], n)
        ok = m[py, px] > 0.6
        px, py = px[ok], py[ok]
        l = lit[py, px]
        cc = c[py, px] * (1 + np.where(l > 0.52, 0.32, -0.26) * r.random(len(l)))[:, None]
        f = size * (0.07 + 0.08 * r.random(len(l)))
        dabs(cv, X[0, 0] + px / U, Y[0, 0] + py / U, f, f * 0.55, r.random(len(l)) * 3.14, cc, 0.7)
    full = Z()
    full[y0:y1, x0:x1] = m
    return full


def tree(cv, cx, base, s=0.2, kind='round', leaf='#3f8a3c', trunk='#8a5a34'):
    seed = int(abs(cx * 7919 + base * 104729 + s * 1299709) * 1000) & 0x7fffffff
    r = np.random.default_rng(seed)
    cv.mul(blur(ell(cx + s * 0.05, base + s * 0.005, s * (0.24 if kind == 'pine' else 0.30), s * 0.045), 0.018 * s / 0.2 + 0.002), 0.38)       # its shadow on the ground
    if kind == 'pine':
        cv.shape(rect(cx - s * 0.035, base - s * 0.25, cx + s * 0.035, base), trunk, bevel=0.006, shadow=0.15)
        leaf = C(leaf)
        tiers = 4 if ICON else 7
        for i in range(tiers):
            f = i / (tiers - 1.0)
            y = base - s * (0.16 + 0.56 * f)         # lower edge of this whorl
            ww = s * (0.36 - 0.245 * f)
            hh = s * (0.34 - 0.06 * f)
            k = 9 if not ICON else 4
            low = []
            for j in range(k + 1):                   # hanging boughs: a jagged, sagging lower edge
                a = -1 + 2 * j / k
                low.append((cx + ww * a, y - s * 0.055 * abs(a) ** 1.6 + s * 0.012 * (r.random() - 0.5)))
                if j < k:
                    low.append((cx + ww * (a + 1.0 / k), y - s * 0.055 * abs(a + 1.0 / k) ** 1.6 - s * 0.030 * (0.6 + 0.8 * r.random())))
            m = poly([(cx - ww * 0.10, y - hh)] + [(cx, y - hh - s * 0.03)] + [(cx + ww * 0.10, y - hh)] + low[::-1])
            t = np.clip((XN - cx) / ww * 0.75 + 0.5 + 0.30 * (YN - (y - hh * 0.5)) / hh, 0, 1)
            c = lerp3(lighten(leaf, 0.20) * np.float32([1.05, 1.04, 0.82]), leaf * 0.50 * np.float32([0.85, 0.98, 1.12]), t)
            cv.shape(m, np.asarray(c, np.float32), bevel=0.006, gloss=0.05, shadow=0.28, sh_off=(0.0, 0.05 * s), sh_blur=0.05 * s, outline=0.25, grad=0.10)
            if not ICON and s * U > 40:
                n = int(26 * (1.2 - 0.6 * f))
                a = 2 * r.random(n) - 1
                b = r.random(n)
                x = cx + ww * a * (0.25 + 0.75 * b)
                yy = y - hh * (1 - b) * 0.9 - s * 0.05 * np.abs(a) ** 1.6 * b
                l = np.where(a < 0.15, 1.42, 0.72)[:, None]
                dabs(cv, x, yy, s * 0.030, s * 0.008, np.where(a > 0, 0.55, 2.6), np.clip(leaf * l, 0, 1), 0.55)
    elif kind == 'palm':
        st = [(cx, base), (cx + s * 0.045, base - s * 0.30), (cx + s * 0.045, base - s * 0.58), (cx - s * 0.02, base - s * 0.87)]
        stem = tube(st, [s * 0.082, s * 0.054, s * 0.047, s * 0.042], bend=0.25)
        cv.shape(stem, trunk, bevel=0.012 * s / 0.2, shadow=0.15, outline=0.4)
        for i in range(5 if ICON else 13):           # rings of old leaves
            t = (i + 0.7) / (5.4 if ICON else 13.4)
            y = base - s * 0.86 * t
            x = np.interp(t, [0, 0.35, 0.67, 1.0], [q[0] for q in st])
            cv.mul(tube([(x - s * 0.034, y - s * 0.006), (x, y + s * 0.005), (x + s * 0.034, y - s * 0.006)], [s * 0.004, s * 0.008, s * 0.004]) * stem, 0.34)
        tx, ty = cx - s * 0.02, base - s * 0.85
        leaf = C(leaf)
        fr = [(-172, 0.9), (-150, 1.0), (-122, 0.95), (-95, 0.85), (-62, 0.95), (-35, 1.0), (-8, 0.9), (12, 0.75), (192, 0.75)]
        for j, (a, k) in enumerate(fr):
            a = math.radians(a + 8 * (r.random() - 0.5))
            L = s * 0.50 * k
            ex, ey = tx + L * math.cos(a), ty + L * math.sin(a) * 0.62 + s * 0.17
            mx, my = tx + 0.55 * L * math.cos(a), ty + 0.72 * L * math.sin(a) - s * 0.075
            P = [((1 - t) ** 2 * tx + 2 * t * (1 - t) * mx + t * t * ex, (1 - t) ** 2 * ty + 2 * t * (1 - t) * my + t * t * ey) for t in np.linspace(0, 1, 10)]
            up, dn = [], []
            for i in range(10):
                (xa, ya), (xb, yb) = P[max(0, i - 1)], P[min(9, i + 1)]
                q = math.hypot(xb - xa, yb - ya) or 1
                nx, ny = -(yb - ya) / q, (xb - xa) / q
                wd = s * 0.050 * math.sin(math.pi * min(1, (i + 1.2) / 10.6)) * (1 if i % 2 else 0.55)
                up.append((P[i][0] + nx * wd * 0.6, P[i][1] + ny * wd * 0.6))
                dn.append((P[i][0] - nx * wd, P[i][1] - ny * wd + 0.3 * wd))
            c = lighten(leaf, 0.16) if j % 2 == 0 else leaf * 0.72
            cv.shape(poly(up + dn[::-1]), c, bevel=0.010 * s / 0.2, gloss=0.15, shadow=0.15, outline=0.35, ow=0.004)
        for a in (-0.4, 0.3, 1.1):
            cv.shape(ell(tx + s * 0.03 * math.sin(a * 3), ty + s * (0.03 + 0.012 * a), s * 0.024), '#6a4422', bevel=s * 0.015, shadow=0.1, outline=0.3, ow=0.003)
    elif kind == 'poplar':                           # a slender column
        cv.shape(tube([(cx, base), (cx, base - s * 0.32)], [s * 0.055, s * 0.036]), trunk, bevel=0.008 * s / 0.2, shadow=0.12, outline=0.4)
        n = 8 if ICON else 17
        cl = []
        for i in range(n):
            t = i / (n - 1.0)
            hw = 0.105 * s * math.sin(math.pi * (0.13 + 0.83 * t)) ** 0.75
            cl.append((cx + hw * (0.55 if i % 2 else -0.55) * (0.5 + 0.7 * r.random()), base - s * (0.13 + 0.83 * t), hw * 0.72 + 0.012 * s, (0.25, 0.75, 0.5)[i % 3]))
        crown(cv, cl, leaf, seed + 1, ragged=0.42)
    else:
        w0, w1 = s * 0.055, s * 0.030
        cv.shape(poly([(cx - w0 * 1.35, base), (cx - w0 * 0.8, base - s * 0.10), (cx - w1, base - s * 0.50), (cx + w1, base - s * 0.50), (cx + w0 * 0.8, base - s * 0.10),
                       (cx + w0 * 1.45, base)]), trunk, bevel=0.010 * s / 0.2, shadow=0.15, outline=0.4)
        for sx in (-1, 1):
            cv.shape(poly([(cx - 0.4 * w1, base - s * 0.34), (cx + sx * s * 0.19, base - s * 0.58), (cx + sx * s * 0.215, base - s * 0.56), (cx + 0.4 * w1, base - s * 0.27)]),
                     darken(trunk, 0.12 if sx > 0 else 0.0), bevel=0.006 * s / 0.2, shadow=0, outline=0.3)
        cl = [(cx, base - s * 0.86, s * 0.155, 0.35)]
        for (x, y, rr, z) in ((-0.17, 0.76, 0.150, 0.3), (0.16, 0.77, 0.145, 0.2), (-0.30, 0.60, 0.135, 0.2), (0.30, 0.60, 0.135, 0.1), (-0.12, 0.62, 0.160, 0.75), (0.13, 0.63, 0.155, 0.55),
                              (0.0, 0.73, 0.150, 0.9), (-0.22, 0.47, 0.115, 0.45), (0.21, 0.48, 0.115, 0.35), (0.01, 0.51, 0.120, 0.6)):
            cl.append((cx + s * (x + 0.05 * (r.random() - 0.5)), base - s * (y + 0.05 * (r.random() - 0.5)), s * rr * (0.88 + 0.28 * r.random()), z))
        crown(cv, cl, leaf, seed + 1)


# ============================================================================================================ fire and smoke
def _tongue(cx, base, w, h, lean, r, wob=0.30):
    """outline of one flame: round foot, belly low down, a thin tip that bends"""
    L, R_ = [], []
    ph = r.random() * 6.28
    for t in np.concatenate([[0, 0.02, 0.06, 0.12], np.linspace(0.2, 1, 14)]):
        b = math.sqrt(max(0.0, 1 - (1 - min(1.0, t / 0.26)) ** 2)) * 0.72 + 0.28 * min(1.0, t / 0.05) if t < 0.26 else (1 - (t - 0.26) / 0.74) ** 1.25 * (1 + 0.28 * math.sin(3.1 * (t - 0.26) / 0.74))
        x = cx + lean * h * t * t + wob * w * math.sin(ph + 6.5 * t) * t ** 1.3
        y = base + 0.02 * h - h * 1.02 * t
        L.append((x - w * b, y))
        R_.append((x + w * b, y))
    return L + R_[::-1]


def flame(cv, cx, base, s=0.2, glow=True):
    seed = int(abs(cx * 7907 + base * 104711 + s * 1299689) * 1000) & 0x7fffffff
    r = np.random.default_rng(seed)
    if glow:
        cv.glow(ell(cx, base - s * 0.4, s * 0.55), '#ff8a2c', s * 0.55, 0.75)
        cv.glow(ell(cx, base - s * 0.2, s * 0.3), '#ffc060', s * 0.22, 0.5)
    T = [(-0.27, 0.13, 0.52, -0.12), (0.26, 0.14, 0.62, 0.16), (-0.13, 0.19, 0.80, -0.08), (0.12, 0.18, 0.74, 0.12), (0.0, 0.27, 1.0, 0.03)]
    m = Z()
    for (x, w, h, l) in T:
        m = union(m, poly(_tongue(cx + x * s, base, w * s, h * s, l, r), soft=1.2))
    up = np.clip((base - YN) / s, 0, 1)
    cv.over(lerp3('#ff7a1a', '#c8280e', step(0.25, 1.0, up)), np.clip(m, 0, 1) * 0.96)
    m2 = Z()
    for (x, w, h, l) in T:
        m2 = union(m2, poly(_tongue(cx + x * s * 0.8, base, w * s * 0.72, h * s * 0.70, l, r), soft=2.0))
    cv.over(lerp3('#ffd23a', '#ff8c1c', step(0.10, 0.70, up)), L2.gauss(m2, 0.012 * s * U) * 0.95)
    m3 = Z()
    for (x, w, h, l) in T[2:]:
        m3 = union(m3, poly(_tongue(cx + x * s * 0.6, base, w * s * 0.48, h * s * 0.40, l, r), soft=2.5))
    cv.over('#fff4c0', L2.gauss(m3, 0.018 * s * U) * 0.95)
    if not ICON:
        n = 9
        x, y = cx + s * 0.75 * (r.random(n) - 0.5), base - s * (0.75 + 0.75 * r.random(n))
        for i in range(n):
            cv.add('#ffc860', ell(x[i], y[i], s * (0.006 + 0.010 * r.random()), soft=1.0))


def puff(cv, x, y, s=0.08, n=5, col='#e6e2dc', drift=(0.04, -0.045), a=0.8):
    """smoke or steam: rolling heaps that grow and thin out along the drift"""
    B = []
    for i in range(n):
        B.append((x + drift[0] * i + (cv.rng.random() - 0.5) * s * 0.4, y + drift[1] * i, s * (0.45 + 0.14 * i)))
    r = _rng(cv, 6)
    cl = []
    steps = max(1, (n - 1) * (2 if ICON else 4)) + 1
    for i in range(steps):                           # along the drift, so that the heaps close up to a column
        f = i / max(1.0, steps - 1.0) * (n - 1)
        a0, a1, q0 = B[int(f)], B[min(n - 1, int(f) + 1)], f - int(f)
        bx, by, br = [p + (q - p) * q0 for p, q in zip(a0, a1)]
        bx += 0.35 * br * math.sin(1.9 * f + 6.28 * a0[0])
        for j in range(3 if ICON else 4):
            an = 6.283 * r.random()
            d = br * 0.60 * math.sqrt(r.random())
            cl.append((bx + d * math.cos(an), by + d * math.sin(an) * 0.8, br * (0.36 + 0.26 * r.random()), f / max(1.0, n - 1.0)))
    q = np.array(cl, np.float32)
    pad = 0.6 * float(q[:, 2].max())
    x0, x1 = int(max(0, X0 + ((q[:, 0] - q[:, 2]).min() - pad) * U)), int(min(W, X0 + ((q[:, 0] + q[:, 2]).max() + pad) * U))
    y0, y1 = int(max(0, ((q[:, 1] - q[:, 2]).min() - pad) * U)), int(min(H, ((q[:, 1] + q[:, 2]).max() + pad) * U))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    X, Y = XN[y0:y1, x0:x1], YN[y0:y1, x0:x1]
    n1 = samp(tile(1.5, 81), X / s * 0.10 + r.random(), Y / s * 0.10 + r.random())
    hf, lg, al = np.full(X.shape, -1.0, np.float32), np.zeros(X.shape, np.float32), np.zeros(X.shape, np.float32)
    for (bx, by, br, age) in q:
        d2 = ((X - bx) ** 2 + (Y - by) ** 2) / (br * br) + 0.16 * n1
        k = np.where(d2 < 1.25, np.sqrt(np.clip(1.25 - d2, 0, 2)) * br, -1.0)
        g = 0.5 - 0.46 * ((X - bx) * 0.55 + (Y - by) * 0.84) / br
        up = k > hf
        hf, lg = np.where(up, k, hf), np.where(up, g, lg)
        al = np.maximum(al, step(1.25, 0.35, d2) * (1 - 0.45 * age))
    al = L2.gauss(al.astype(np.float32), 0.05 * s * U)
    lg = L2.gauss(lg.astype(np.float32), 0.05 * s * U)
    c = lerp3(C(col) * np.float32([0.58, 0.61, 0.70]), lighten(col, 0.30), step(0.05, 0.95, lg + 0.07 * n1))
    v = cv._own()[y0:y1, x0:x1]
    L2.over(v, np.ascontiguousarray(np.clip(c, 0, 1), np.float32), np.ascontiguousarray(np.clip(al * a * 1.05, 0, 1), np.float32))

def rock_face(cv, m, seed=0, a=1.0, snow=None, ribs=1.0, soft=0.03):
    """Relief on a mountain, a crag or a cliff that is there already as the mask m: the flank under a rising outline catches the light, the one
    under a falling outline lies in shade, ribs and gullies run down from the crest.  snow = height (y) of the snow line, or None."""
    on = m > 0.5
    has = on.any(0)
    if not has.any():
        return
    r = np.random.default_rng(7000 + seed)
    s = float(r.random()) * 7
    j = np.arange(W)
    top = np.interp(j, j[has], on.argmax(0)[has]) / U
    k = max(1, int(soft * U))
    top = np.convolve(np.pad(top, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    slope = np.gradient(top) * U
    t = np.clip(YN - top[None, :].astype(np.float32), 0, 2)                      # depth below the crest
    wob = (0.035 + 0.30 * t) * samp(tile(1.6, 62), t * 0.9 + s, np.full_like(t, 0.13 + s)) * 0.5
    i = np.clip((np.arange(W)[None, :] + (wob - 0.10 * t) * U).astype(np.int32), 0, W - 1)
    sl = slope.astype(np.float32)[i]
    side = np.clip(-sl * 1.3, -1, 1)                                              # 1 = turned to the light, -1 = away from it
    rb = samp(tile(1.45, 63, sx=0.6, sy=1.5), (XN - side * t * 0.35) * 1.15 + s, t * 0.62 + s)
    sm = samp(tile(1.05, 64), XN * 1.9 + s, YN * 1.6)
    lit = 0.40 * side + ribs * (0.20 * np.clip(rb, -1.7, 1.7) + 0.09 * sm * FINE)
    m = m * a
    cv.over('#141826', m * np.clip(-lit * 0.95, 0, 0.62))
    cv.over('#fff2dc', m * np.clip(lit * 0.62, 0, 0.42))
    if snow is not None:
        line = snow + np.clip(0.055 * rb + 0.03 * sm - 0.03 * side, -0.075, 0.055)
        sn = step(0.035, -0.035, YN - line) * np.clip(0.80 + 0.30 * rb + 0.22 * side, 0, 1)
        white = lerp3('#8aa2c6', '#fbfdff', np.clip(0.62 + 0.85 * lit, 0, 1))
        cv.over(np.clip(white, 0, 1), m * sn)


def crest(pts, seed=0, rough=0.16, depth=4, a=0, b=None):
    """A straight-edged outline made natural: the edges a .. b of pts are broken up (rough = how far they stray, as a part of their length).  The closing edge stays straight."""
    r = np.random.default_rng(8200 + seed)
    b = len(pts) - 1 if b is None else b
    out = [tuple(pts[0])]
    for i in range(len(pts) - 1):
        seg = [pts[i], pts[i + 1]]
        for _ in range(depth if a <= i < b else 0):
            new = [seg[0]]
            for (x0, y0), (x1, y1) in zip(seg, seg[1:]):
                k = 0.5 * rough * float(np.clip(r.normal(), -1.8, 1.8))
                new += [((x0 + x1) / 2 - (y1 - y0) * k, (y0 + y1) / 2 + (x1 - x0) * k), (x1, y1)]
            seg = new
        out += [tuple(q) for q in seg[1:]]
    return out


def volcano(cv, cx, base, h, w, col, snow=None, seed=0, crater=0.07, hollow=1.35, haze=0.35, hazec='#c4d2e2', a=1.0, ribs=1.15):
    """A volcano far off: hollow flanks, a notched rim, gullies.  w = width at the foot, snow = height (y) of the snow line, crater = half width of the rim as a part of w / 2;
    returns its mask"""
    r = np.random.default_rng(8400 + seed)
    u = np.linspace(-1, 1, 81)
    v = np.abs(u)
    f = np.clip((1 - v) / (1 - crater), 0, 1) ** hollow
    f = np.where(v < crater, 1 - 0.028 * (1 - (u / crater) ** 2) + 0.016 * u / crater, f)
    f = f + (np.interp(u, np.linspace(-1, 1, 15), r.normal(0, 0.014, 15)) + np.interp(u, np.linspace(-1, 1, 41), r.normal(0, 0.007, 41))) * np.clip((1 - v) * 6, 0, 1)
    m = poly([(cx - w / 2, base + 0.01)] + [(float(cx + w / 2 * x), float(base - h * y)) for x, y in zip(u, f)] + [(cx + w / 2, base + 0.01)])
    t = np.clip((YN - (base - h)) / h, 0, 1)
    cv.over(np.clip(lerp3(lighten(col, 0.10), darken(col, 0.12), t), 0, 1), m * a)
    rock_face(cv, m, seed, a=a, snow=snow, ribs=ribs, soft=0.012)
    cv.over(hazec, m * a * haze * step(0.35, 1.0, t))
    return m


def _hash(i, j, k):
    q = np.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453
    return (q - np.floor(q)).astype(np.float32)


def _box(m, pad=2):
    """the part of the picture that the mask m covers, as two slices, or None"""
    r, c = np.flatnonzero(m.max(1) > 0.003), np.flatnonzero(m.max(0) > 0.003)
    if not len(r) or not len(c):
        return None
    return slice(max(0, r[0] - pad), r[-1] + 1 + pad), slice(max(0, c[0] - pad), c[-1] + 1 + pad)


def woods(cv, m, leaf='#3f7a3a', size=0.022, seed=0, grow=0.0, y0=0.0, a=1.0, other=None, share=0.3, light=0.0):
    """A wooded slope from afar on the mask m: crown behind crown, each lit from the upper left, dark in the gaps.  size = width of a crown at the height y0, grow = how much
    larger they are one unit further down, other = colour of some of the trees (share), light = brighter (+) or darker (-) as a whole, a number or a picture H x W"""
    bx = _box(m)
    if bx is None:
        return
    X, Y, mm = XN[bx].astype(np.float64), YN[bx].astype(np.float64), m[bx]
    g, sy = max(grow, 1e-3), 0.50
    row = np.floor(np.log(np.maximum(1 + g * (Y - y0), 0.05)) / (g * size * sy))
    top = np.full(X.shape, -9.0, np.float32)
    lg, kind, tone = np.zeros_like(top), np.zeros_like(top), np.zeros_like(top)
    for dj in (-1, 0, 1, 2):
        cj = row + dj
        yc = y0 + (np.exp(g * size * sy * (cj + 0.5)) - 1) / g
        s = size * (1 + g * (yc - y0))
        u = X / s + 7 * _hash(cj, 0.0, seed)
        for di in (-1, 0, 1):
            ci = np.floor(u) + di
            r1, r2, r3 = _hash(ci, cj, seed + 1), _hash(ci, cj, seed + 2), _hash(ci, cj, seed + 3)
            dx = (u - (ci + 0.5 + 0.55 * (r1 - 0.5))).astype(np.float32)
            dy = ((Y - yc) / s - 0.30 * (r2 - 0.5)).astype(np.float32)
            rr = 0.52 + 0.26 * r3
            d2 = (dx * dx + 1.15 * dy * dy) / (rr * rr)
            z = np.where(d2 < 1, dj + 0.30 * np.sqrt(np.clip(1 - d2, 0, 1)), -9.0)
            up = z > top
            top = np.where(up, z, top)
            lg = np.where(up, 0.56 - 0.44 * (0.60 * dx + 0.86 * dy) / rr - 0.22 * np.clip(d2, 0, 1) ** 3, lg)
            kind = np.where(up, _hash(ci, cj, seed + 4), kind)
            tone = np.where(up, r1 - 0.5, tone)
    n = samp(tile(1.0, 71), X / size * 0.16, Y / size * 0.16)
    lit = np.where(top < -8, 0.02, lg + 0.09 * n * FINE + 0.10 * tone) + (light[bx] if isinstance(light, np.ndarray) else light)
    base = np.broadcast_to(C(leaf), X.shape + (3,))
    if other is not None:
        base = np.where((kind < share)[..., None], C(other), base)
    c = lerp3(base * np.float32([0.34, 0.42, 0.48]), np.clip(base * np.float32([1.42, 1.34, 1.02]) + 0.03, 0, 1), step(0.02, 0.98, lit))
    v = cv._own()[bx]
    k = (mm * a)[..., None]
    v[...] = v * (1 - k) + np.clip(c, 0, 1).astype(np.float32) * k


def rock_wall(cv, m, col, seed=0, size=0.09, tall=1.5, a=1.0, strata=0.0, turf=None, contrast=1.0):
    """Bare rock close by, painted on the mask m: blocks that each turn a face of their own to the light, cracks between them, grain.  size = width of a block, tall = its
    height / width, strata = how strongly it is layered, turf = colour of the grass on the ledges"""
    bx = _box(m)
    if bx is None:
        return
    X, Y, mm = XN[bx], YN[bx], m[bx]
    lit = np.zeros(X.shape, np.float32)
    crack = np.zeros(X.shape, np.float32)
    ledge = np.zeros(X.shape, np.float32)
    for (sz, w, k0) in ((size, 1.0, 0), (size * 0.36, 0.42 * (0.6 if ICON else 1.0), 20)):
        wx = samp(tile(1.7, 65), X / sz * 0.10 + 0.3 * seed, Y / sz * 0.10)
        wy = samp(tile(1.7, 65), X / sz * 0.10 + 0.5, Y / sz * 0.10 + 0.3 * seed + 0.4)
        U_, V_ = (X / sz + 0.16 * wx).astype(np.float64), (Y / (sz * tall) + 0.13 * wy).astype(np.float64)
        i0, j0 = np.floor(U_), np.floor(V_)
        f1, f2 = np.full(X.shape, 9.0, np.float32), np.full(X.shape, 9.0, np.float32)
        tn, px, py = np.zeros_like(f1), np.zeros_like(f1), np.zeros_like(f1)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                ci, cj = i0 + di, j0 + dj
                dx = (U_ - ci - 0.5 - 0.8 * (_hash(ci, cj, seed + k0) - 0.5)).astype(np.float32)
                dy = (V_ - cj - 0.5 - 0.8 * (_hash(ci, cj, seed + k0 + 1) - 0.5)).astype(np.float32)
                d = np.maximum(np.abs(dx), np.abs(dy)) * 0.55 + 0.45 * np.sqrt(dx * dx + dy * dy)
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d))
                f1 = np.where(near, d, f1)
                tn = np.where(near, _hash(ci, cj, seed + k0 + 2), tn)
                px, py = np.where(near, dx, px), np.where(near, dy, py)
        lit += w * (0.62 * (tn - 0.5) - 0.34 * px - 0.44 * py)
        gap = step(0.10, 0.0, f2 - f1)
        crack = np.maximum(crack, w * gap * np.clip(0.62 + 0.45 * wy, 0, 1))
        if w == 1.0:
            ledge = step(-0.18, -0.46, py) * np.clip(0.4 + 1.4 * (tn - 0.3), 0, 1)
    gr = samp(tile(1.0, 64), X * 2.6 + 0.1 * seed, Y * 2.6)
    if strata:
        lit += strata * 0.34 * samp(tile(1.3, 67, sx=0.12, sy=3.0), X * 0.5, Y * 1.5 + 0.05 * samp(tile(1.8, 65), X * 0.6, Y * 0.6))
    lit = contrast * (lit + 0.11 * gr * FINE)
    c = C(col) if not (isinstance(col, np.ndarray) and col.ndim == 3) else col[bx]
    g = lerp3(np.broadcast_to(c * np.float32([0.40, 0.42, 0.48]), X.shape + (3,)), np.broadcast_to(np.clip(c * np.float32([1.42, 1.36, 1.24]) + 0.04, 0, 1), X.shape + (3,)),
              np.clip(0.50 + lit * 0.85, 0, 1))
    if turf is not None:
        g = lerp3(g, np.clip(np.broadcast_to(C(turf), g.shape) * (0.85 + 0.5 * np.clip(lit, -0.6, 0.8))[..., None], 0, 1), ledge * np.clip(0.75 + 0.5 * gr, 0, 1) * 0.9)
    g = g * (1 - 0.62 * crack)[..., None]
    v = cv._own()[bx]
    k = (mm * a)[..., None]
    v[...] = v * (1 - k) + np.clip(g, 0, 1).astype(np.float32) * k

def acacia(cv, cx, base, s, leaf='#55703a', trunk='#4a3626', half=0.56, top=0.80, thick=0.14, seed=None, sil=False):
    """An umbrella thorn tree of the savanna: a forked stem, limbs that spread like a fan and a flat crown of many small tufts.
    half = half width of the crown, top = height of its middle, thick = half its thickness, all in parts of s.  sil=True: only the outline, in the colour of the trunk."""
    import kit_people as KP
    r = np.random.default_rng(int(abs(cx) * 9973 + abs(base) * 7919 + s * 4001) if seed is None else seed)
    q = lambda u, v: (cx + u * s, base - v * s)
    lean = float(r.uniform(-0.05, 0.05))
    fork = (lean * 0.6, top * float(r.uniform(0.40, 0.48)))
    w = 0.062 * s
    limbs = [KP.tube([q(-0.012, -0.005), q(lean * 0.3, fork[1] * 0.5), q(*fork)], [1.35 * w, 0.95 * w, 0.80 * w]), KP.tube([q(-0.045, -0.004), q(0.0, 0.05), q(0.045, -0.004)], [0.4 * w, 0.8 * w, 0.4 * w])]
    ends = [-0.80, -0.44, -0.08, 0.36, 0.78]
    for k, e in enumerate(ends):
        u = half * (e + float(r.uniform(-0.06, 0.06)))
        v = top - thick * (0.06 + 0.16 * abs(e))
        a = (fork[0] * (0.7 + 0.1 * k), fork[1] * (0.90 if k % 2 else 1.0))
        m = (0.45 * u + 0.55 * a[0] + 0.03 * (1 if e > 0 else -1), a[1] + 0.62 * (v - a[1]))
        limbs.append(KP.tube([q(*a), q(*m), q(u, v)], [0.58 * w, 0.40 * w, 0.20 * w]))
        limbs.append(KP.tube([q(*m), q(0.70 * m[0] + 0.30 * u + 0.05 * (1 if k % 2 else -1), v - 0.01)], [0.30 * w, 0.14 * w]))
    n = 66
    cl = []
    for i in range(n):
        e = -1 + 2 * (i + float(r.uniform(0.15, 0.85))) / n
        dome = (1 - e * e)
        layer = (0, 2, 1, 0, 1, 2)[i % 6]
        rad = thick * (0.25 + 0.17 * float(r.random())) * (0.66 + 0.34 * dome)
        v = top + thick * ((0.02, 0.36, 0.58)[layer] * (0.22 + 0.78 * dome ** 0.7) - 0.04 + float(r.uniform(-0.09, 0.09)))
        cl.append((*q(half * e * (1.0 if layer == 0 else 0.86) + lean * 0.5, v), rad * s, (0.10, 0.50, 0.90)[layer]))
    if sil:
        m = union(*limbs, *[ell(x, y, 1.5 * rr_, 0.95 * rr_) for x, y, rr_, _ in cl])
        cv.over(trunk, m)
        return m
    tm = union(*limbs)
    cv.shape(tm, trunk, bevel=0.35 * w, gloss=0.08, shadow=0.20, outline=0.45, ow=max(0.0018, 0.012 * s))
    cv.mul(np.clip((base - (top - 1.6 * thick) * s - YN) / (0.5 * thick * s + 1e-6), 0, 1) * tm, 0.45)                     # the limbs lie in the shade of the crown
    crown(cv, cl, leaf, int(r.integers(1 << 30)), ragged=0.62, dark=0.62, light=0.36)
    return tm

def fields(cv, m, hy, pal, vx=0.5, ku=1.1, kz=0.45, seed=0, dike='#7a6a44', dw=0.0045, rows=9.0, haze='#d8e6ea', hazek=9.0, a=1.0):
    """Fields in perspective on the ground mask m: hy = height (y) of the horizon, vx = where the lines run together; pal = colours of the crops; ku, kz = fields per
    unit of width / of distance (height of the eye = 1); dike = colour of the ridges between them, dw = their width near by; rows = crop rows per field"""
    bx = _box(m)
    if bx is None:
        return
    X, Y, mm = XN[bx].astype(np.float64), YN[bx].astype(np.float64), m[bx]
    dy = np.maximum(Y - hy, 2e-3)
    z = 1.0 / dy
    v = z * kz + 0.37
    iz = np.floor(v)
    fz = v - iz
    u = (X - vx) * z * ku + 5.3 * _hash(iz, 0.0, seed)
    iu = np.floor(u)
    fu = u - iu
    r1, r2, r3 = _hash(iu, iz, seed + 1), _hash(iu, iz, seed + 2), _hash(iu, iz, seed + 3)
    P = np.stack([C(c) for c in pal])
    col = P[np.minimum((r1 * len(pal)).astype(int), len(pal) - 1)] * (0.90 + 0.20 * r2)[..., None]
    along = r3 < 0.65                                                             # rows that run away from the viewer, or across
    ph = np.where(along, fu * rows, fz * rows * 0.8)
    px = np.where(along, rows * ku * z, 0.8 * rows * kz * z * z) / U              # rows per pixel: too many = no rows
    wob = samp(tile(1.0, 71), u * 0.31, v * 0.31)
    col = col * (1 + 0.20 * step(0.30, 0.10, px) * np.sin(2 * np.pi * ph + 0.5 * wob) + 0.055 * wob * FINE)[..., None]
    du, dz = np.minimum(fu, 1 - fu) / (ku * z), np.minimum(fz, 1 - fz) / (kz * z * z)
    w = dw * (0.18 + dy / max(1e-3, 1 - hy))
    dk = np.maximum(step(w, 0.45 * w, du), step(0.7 * w, 0.25 * w, dz))
    col = lerp3(col, C(dike) * (1 + 0.10 * wob)[..., None], dk * 0.85)
    col = lerp3(col, C(haze), 0.75 * np.exp(-dy * hazek))
    t = cv._own()[bx]
    k = (mm * a)[..., None]
    t[...] = t * (1 - k) + np.clip(col, 0, 1).astype(np.float32) * k
