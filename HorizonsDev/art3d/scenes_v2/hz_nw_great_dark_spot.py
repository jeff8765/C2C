# -*- coding: utf-8 -*-
"""Great Dark Spot (Voyager 2, 1989): a dark blue oval in azure clouds, white feathery clouds along its southern edge, the bright Scooter below."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_water as kw      # noqa: E402

NAME = 'hz_nw_great_dark_spot'
TERRAINS = ['neptune']
BOX = (-90.0, 90.0, -82.0, 82.0)
CX, CY, RX, RY = -6.0, 14.0, 60.0, 31.0
CLOUDS = (-86.0, 90.0, -72.0, 34.0)                 # the second sheet: white clouds, 4.5 units above the deck
SECOND = (34.0, -58.0, 13.0, 7.0)                   # the small dark spot with its bright heart


def bend(x, y, a, b, rx, ry):
    r2 = np.maximum(((x - a) / rx) ** 2 + ((y - b) / ry) ** 2, 1e-6)
    return b + (y - b) * np.clip(1 - 1 / r2, 0, 1)


def streams(X, Y):
    """Latitude of the stream through a point (bent round the two spots), radius in the great spot, in the small one."""
    a, b, rx, ry = SECOND
    q = np.hypot((X - a) / rx, (Y - b) / ry)
    y = np.where(q > 1, bend(X, Y, a, b, rx, ry), Y)
    rn = np.hypot((X - CX) / RX, (y - CY) / RY)
    return np.where(rn > 1, bend(X, y, CX, CY, RX, RY), CY), rn, q


def fibres(n, box):
    """0..1: the white clouds as a painter would do them: some hundred thin hairs of ice cloud along the streams, bundled
    into the great companion below the spot, a second bank, a streamer in the east, the Scooter and single wisps."""
    rng = np.random.default_rng(5)
    P, W, A = [], [], []
    M = 14
    t = np.linspace(-1, 1, M)

    def arc(rn, x, ln, drift, w, a):
        """A hair that runs round the spot at radius rn (in spot radii), middle at angle x, half length ln (radians)."""
        th = x + ln * t
        q = rn + drift * t
        P.append(np.stack([CX + RX * q * np.cos(th), CY + RY * q * np.sin(th)], 1))
        W.append(w * (1 - 0.75 * np.abs(t) ** 1.5))
        A.append(a * (1 - np.abs(t) ** 2.2))

    def line(x, y, ln, slope, bow, w, a):
        P.append(np.stack([x + ln * t, y + slope * ln * t + bow * (t * t - 0.3)], 1))
        W.append(w * (1 - 0.7 * np.abs(t) ** 1.5))
        A.append(a * (1 - np.abs(t) ** 2.0))
    s0 = -math.pi / 2
    banks = np.array([(-0.86, 1.09, 0.5), (-0.62, 1.12, 1.0), (-0.38, 1.13, 1.7), (-0.15, 1.105, 1.8), (0.07, 1.15, 1.2), (0.27, 1.12, 1.0), (0.50, 1.15, 0.6), (0.72, 1.14, 0.35)])
    for k in range(480):                                                     # the great companion: seven banks of cloud in a row
        b = banks[rng.choice(len(banks), p=banks[:, 2] / banks[:, 2].sum())]
        arc(b[1] + (0.014 + 0.032 * b[2]) * rng.normal(), s0 - 0.10 + b[0] + rng.normal(0, 0.075), 0.06 + 0.15 * rng.random(), 0.05 * (0.4 + rng.random()), 0.6 + 1.5 * rng.random(), 0.12 + 0.42 * rng.random())
    for k in range(120):                                                     # a lighter bank outside it
        arc(1.43 + 0.05 * rng.normal(), s0 + 0.12 + rng.normal(0, 0.22), 0.08 + 0.12 * rng.random(), 0.05, 0.6 + 1.0 * rng.random(), 0.12 + 0.30 * rng.random())
    for k in range(46):                                                      # hairs that lie over the dark edge
        arc(0.93 + 0.035 * rng.normal(), s0 - 0.38 + rng.normal(0, 0.22), 0.10 + 0.10 * rng.random(), 0.03, 0.5 + 0.7 * rng.random(), 0.10 + 0.22 * rng.random())
    for k in range(110):                                                     # the streamer in the east
        q = rng.random()
        line(60 + 19 * q + rng.normal(0, 2.5), 2.5 + 5 * q + rng.normal(0, 1.5), 4 + 5 * rng.random(), 0.22, 0.8, 0.6 + 1.0 * rng.random(), 0.14 + 0.30 * rng.random())
    for k in range(260):                                                     # the Scooter: a triangle, wide in the east
        q = rng.random() ** 0.7
        line(-50 + 22 * q, -41 + (0.5 + 2.9 * q) * rng.normal(), 2.0 + 4.5 * rng.random(), 0.05 * rng.normal(), 0.5 * rng.normal(), 0.9 + 1.8 * rng.random(), 0.08 + 0.24 * rng.random())
    for k in range(40):                                                      # the bright heart of the small spot
        line(SECOND[0] + rng.normal(0, 2.2), SECOND[1] + 0.8 + rng.normal(0, 0.9), 2 + 3 * rng.random(), 0.0, 0.2, 0.6 + 0.8 * rng.random(), 0.2 + 0.3 * rng.random())
    for k in range(46):                                                      # single far wisps
        g = rng.integers(0, 5)
        gx, gy = [(-64, -24), (8, -46), (66, -22), (-14, -62), (60, 36)][g]
        line(gx + rng.normal(0, 7), gy + rng.normal(0, 1.4), 6 + 9 * rng.random(), 0.03 * rng.normal(), 0.5, 0.5 + 0.8 * rng.random(), 0.06 + 0.14 * rng.random())
    return kw.strokes(n, box, np.array(P), np.array(W), np.array(A))


def wisps(X, Y):
    """0..1: feathery white clouds that lie along the streams."""
    lat, rn, q = streams(X, Y)
    th = np.arctan2((Y - CY) / RY, (X - CX) / RX)
    s = np.where(rn < 1.9, X + 0.35 * (Y - CY), X)
    w = fbm(X, Y, 1 / 26.0, 3, 3)
    comb = fbm(s, lat * 5.2 + 0.18 * s + 5 * w, 1 / 17.0, 4, 31)                              # fibres, slightly oblique to the stream
    comb2 = fbm(s, lat * 7.0 - 0.10 * s, 1 / 7.0, 3, 32)
    puff = fbm(s, Y * 2.0, 1 / 15.0, 3, 33)
    south = sstep(-0.15, -0.60, np.sin(th))
    # the great companion: thick in the middle, drawn out to both ends, a second lighter bank outside it
    a = np.exp(-(np.abs(rn - 1.13 - 0.06 * w) / 0.135) ** 3) * south * sstep(66, 20, np.abs(X + 12 + 8 * w)) * 1.55
    b = np.exp(-((rn - 1.44 - 0.09 * w) / 0.075) ** 2) * south * sstep(56, 18, np.abs(X - 6)) * 0.92
    c = np.exp(-((rn - 0.90) / 0.045) ** 2) * south * sstep(40, 12, np.abs(X + 26)) * 0.75
    # the streamer that trails off to the east
    e = np.exp(-((lat - (CY - 9.0) + 0.02 * (X - 40)) / 3.0) ** 2) * sstep(44, 60, X) * sstep(90, 68, X) * 0.85
    m = np.maximum.reduce([a, b, c, e])
    m = m * np.clip(0.80 + 1.30 * comb + 0.55 * comb2 + 0.55 * puff, 0, 1.7)
    # the Scooter: a small bright triangle of streaks, and single wisps far south
    sx, sy = X + 38, Y + 41
    t = sstep(-15, 12, sx) * sstep(16, 8, sx)
    scoot = np.exp(-(sy / (1.6 + 4.6 * t)) ** 2) * sstep(-17, -4, sx) * sstep(17, 9, sx) * np.clip(0.85 + 1.2 * fbm(X, Y * 5, 1 / 9.0, 3, 41), 0, 1.4)
    d = np.exp(-(((X - SECOND[0]) / 4.4) ** 2 + ((Y - SECOND[1] + 0.8) / 2.0) ** 2)) * np.clip(0.9 + 0.8 * comb, 0, 1.3) * 0.9
    far = sstep(0.24, 0.52, fbm(X, lat * 6.5, 1 / 34.0, 4, 51)) * sstep(-36, -46, lat) * sstep(-70, -58, Y) * 0.35
    return np.clip(np.maximum.reduce([sstep(0.06, 0.92, m), sstep(0.1, 0.9, scoot), sstep(0.15, 0.75, d), far]), 0, 1)


def deck(n):
    X, Y = kw.box_grid(n, BOX)
    lat, rn, q = streams(X, Y)
    dx = (BOX[1] - BOX[0]) / n
    th = np.arctan2((Y - CY) / RY, (X - CX) / RX)
    big = fbm(X, lat * 1.8, 1 / 60.0, 3, 1)
    st = fbm(X, lat * 6.0 + 5 * fbm(X, Y, 1 / 30.0, 2, 2), 1 / 42.0, 5, 3)
    fine = fbm(X, lat * 9.0, 1 / 16.0, 4, 4)
    s = np.clip(0.50 + 0.9 * st + 0.35 * fine + 0.35 * big + 0.12 * np.sin(lat / 7.0), 0, 1)
    col = ramp(s, [(0.0, '#2348b8'), (0.35, '#3767d6'), (0.65, '#5a8dec'), (1.0, '#9cc2fb')])
    halo = sstep(2.0, 1.05, rn + 0.18 * big)                                                    # brighter haze round the storm
    col = lerp(col, ramp(s, [(0.0, '#4a7de0'), (0.5, '#74a5f3'), (1.0, '#b4d4fd')]), 0.75 * halo)
    # ---- the spot: navy, wound streaks, a lighter heart line, soft edge with torn threads
    tw = th + 5.5 * rn ** 2
    wind = fbm3(np.stack([np.cos(tw) * 1.6, np.sin(tw) * 1.6, rn * 3.2], -1), 1.0, 4, 7)
    z = np.clip(0.45 + 0.62 * wind + 0.30 * fbm(X, Y * 1.6, 1 / 20.0, 4, 9), 0, 1)
    dark = ramp(z, [(0.0, '#0a1440'), (0.45, '#14235f'), (0.8, '#21387f'), (1.0, '#33529f')])
    dark = lerp(dark, '#080f33', 0.55 * sstep(0.75, 0.2, rn))
    dark = lerp(dark, '#2a4790', 0.60 * np.exp(-((rn - 0.90) / 0.07) ** 2) * np.clip(0.5 + st, 0, 1))
    e = rn + 0.05 * fbm(X, Y * 1.5, 1 / 16.0, 4, 8) + 0.03 * st
    col = lerp(col, dark, sstep(1.06, 0.90, e))
    # the small dark spot
    col = lerp(col, ramp(z, [(0.0, '#0f1b4c'), (1.0, '#24408a')]), 0.95 * sstep(1.10, 0.70, q + 0.1 * st))
    # ---- shadows of the white clouds, thrown away from the sun (north-west)
    k = 4.6 / SUN[2]
    f = fibres(n // 2, (BOX[0] + SUN[0] * k, BOX[1] + SUN[0] * k, BOX[2] + SUN[1] * k, BOX[3] + SUN[1] * k))
    sh = kw.blur(ndi.zoom(f, n / f.shape[0], order=1), n / 200.0)
    col = tint(col, 1 - 0.42 * sh)
    col = tint(col, kw.relief(kw.blur(s, n / 300.0) * 1.5 - 2.5 * sstep(1.1, 0.8, rn), dx, 0.25))
    d = (np.abs(X / 90.0) ** 3 + np.abs(Y / 82.0) ** 3) ** (1 / 3.0)
    a = sstep(1.0, 0.58, d + 0.30 * st * sstep(1.0, 1.4, rn) + 0.10 * big)
    return kw.rgba(col, np.maximum(a * (0.72 + 0.28 * halo), sstep(1.10, 0.92, e)) * sstep(1.0, 0.92, d))


def clouds(n):
    X, Y = kw.box_grid(n, CLOUDS)
    m = fibres(n, CLOUDS)
    dx = (CLOUDS[1] - CLOUDS[0]) / n
    col = tint('#f7fbff', (0.93 + 0.07 * fbm(X, Y * 3, 1 / 9.0, 3, 60)) * kw.relief(kw.blur(m, n / 200.0) * 3.0, dx, 0.30))
    x0, x1, y0, y1 = CLOUDS
    return kw.rgba(col, 0.98 * m * sstep(0, 5, np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y])))


def texture(n=1024):
    """Both sheets in one flat picture, for a quick look."""
    a = deck(n)
    X, Y = kw.box_grid(n, BOX)
    m = wisps(X, Y)[..., None]
    a[..., :3] = a[..., :3] * (1 - m) + 0.97 * m
    a[..., 3] = np.maximum(a[..., 3], m[..., 0])
    return a


def build(n=768):
    a, b = resize(deck(n * 4 // 3), 512), resize(clouds(n * 4 // 3), 512)
    fa, fb = NAME + '.dds', NAME + '_clouds.dds'
    return [kw.decal('deck', fa, a, BOX, 20, 18, 3.0, 'blend', emissive=(0.04, 0.04, 0.05)),
            kw.decal('clouds', fb, b, CLOUDS, 30, 20, 7.5, 'blend', emissive=(0.12, 0.12, 0.12))], {fa: (a, 'dxt5'), fb: (b, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
