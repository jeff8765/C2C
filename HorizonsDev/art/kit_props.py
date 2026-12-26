"""Backdrops and building parts of the scene kit with more to see (December 2026): surface, interior, parchment, tent, columns, wall, hut.
Same names, arguments and random numbers from cv.rng as the first versions in kit.py; anything extra comes from a second generator."""
import math
import numpy as np
from paint import *                                  # noqa: F401,F403
from kit_people import _rng, curve_m, tube, folds

FINE = MODE != 'icon'
STONE, ADOBE = ', '                  # as in kit.py


def craters(cv, items, a=1.0):
    """Bowls in the ground: [(x, y, rx, ry)].  The wall towards the light lies in shadow, the far wall is lit, a low rim runs round."""
    for x, y, rx, ry in items:
        u, v = (XN - x) / rx, (YN - y) / ry
        r = np.sqrt(u * u + v * v)
        near = r < 1.7
        if not near.any():
            continue
        t = (0.72 * u + 0.70 * v) / np.maximum(r, 1e-3)                                     # -1 on the side of the light
        soft = 1.6 / max(1.0, rx * U)
        ins = np.clip((1 - r) / max(0.06, soft) + 0.5, 0, 1)
        wall = np.clip((r - 0.42) / 0.58, 0, 1) * ins
        rim = np.exp(-((r - 1.07) / 0.10) ** 2)
        cv.mul(ins * 0.35, 0.45 * a)
        cv.mul(np.clip(0.18 - t, 0, 1) * wall, 0.75 * a)
        cv.add('#ffffff', np.clip(t - 0.05, 0, 1) * wall * 0.24 * a)
        cv.add('#ffffff', np.clip(0.35 - t, 0, 1) * rim * 0.17 * a)
        cv.mul(np.clip(t - 0.1, 0, 1) * rim, 0.32 * a)
        cv.add('#ffffff', np.clip(1.7 - r, 0, 0.7) * (r > 1.0) * 0.05 * a)                   # thrown-out dust


def surface(cv, body='moon', horizon=0.72, sky_body=None, sky_pos=(0.76, 0.24, 0.14)):
    """Standing-on-the-surface (or cloud-top, for giants) backdrop. sky_body puts a planet in the sky."""
    import kit as K
    top, bottom, ground, nst = K.SURFACES[body]
    r2 = _rng(cv, 611)
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if nst:
        K.stars(cv, nst, region=lambda x, y: y < horizon)
    if sky_body:
        K.planet(cv, sky_pos[0], sky_pos[1], sky_pos[2], sky_body)
    if ground is None:                               # cloud deck: billowing layers, each lit along its upper edge
        n = noise(cv.rng, 4, 3)
        for i in range(5):
            yb = horizon + i * (1 - horizon) / 5.0
            prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.07
            prof = prof - 0.012 * np.abs(noise(r2, 14 + 4 * i, 2)[0, :] - 0.5) * (1 + i)
            m = np.clip((YN - prof[None, :]) * U / 2.5 + 0.5, 0, 1).astype(np.float32)
            c = mix(bottom, top, 0.15 + i * 0.16)
            cv.over(c, m * 0.9)
            dp = np.clip((YN - prof[None, :]) / (0.10 + 0.02 * i), 0, 1).astype(np.float32)
            b = noise(r2, 7, 3 if FINE else 2)
            cv.add(lighten(bottom, 0.45), m * (1 - dp) ** 2 * (0.10 + 0.40 * b))
            cv.mul(m * dp * (1 - b), 0.30)
        cv.add(lighten(bottom, 0.5), np.clip((n - 0.6) * 3, 0, 1) * (YN > horizon) * 0.25)
        return
    K.land(cv, ground, horizon, haze_col=None, rough=0.35)
    if body in ('moon', 'mercury', 'callisto', 'ganymede', 'asteroid', 'pluto', 'triton', 'ice', 'europa'):
        far = lambda y: 0.45 + 1.0 * (y - horizon) / max(0.05, 1 - horizon)                 # smaller towards the horizon
        items = []
        for _ in range(int(5 * (XMAX - XMIN))):
            x = randx(cv.rng)
            y = horizon + 0.05 + cv.rng.random() * (0.95 - horizon - 0.05)
            rx = 0.03 + 0.05 * cv.rng.random()
            items.append((x, y, rx * far(y), rx * far(y) * (0.24 + 0.10 * far(y))))
        if FINE:
            for _ in range(int(22 * (XMAX - XMIN))):
                y = horizon + 0.015 + (0.97 - horizon) * r2.random() ** 1.5
                rx = (0.005 + 0.014 * r2.random() ** 2) * far(y)
                items.append((XMIN + r2.random() * (XMAX - XMIN), y, rx, rx * 0.32))
        craters(cv, sorted(items, key=lambda q: q[1]), 0.8 if body in ('ice', 'europa', 'triton', 'pluto') else 1.0)
    if body in ('mars', 'titan', 'venus'):
        cv.over(bottom, np.clip(1 - np.abs(YN - horizon) / 0.07, 0, 1) * 0.5)


def interior(cv, col='#27324a', hot='#56688c', cx=0.5, cy=0.46):
    """Studio backdrop for objects: glow behind the object; in the large pictures a soft shaft of light from the upper left as well."""
    cv.fill(rgrad(cx, cy, 0.75, hot, col, 0.9))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)
    if FINE:
        x0, y0, c, k = XMIN + 0.10 * (XMAX - XMIN), -0.12, 0.62, 0.785
        a, b = (XN - x0) * k - (YN - y0) * c, (XN - x0) * c + (YN - y0) * k
        m = np.exp(-(a / (0.09 + 0.26 * np.clip(b, 0, 2))) ** 2) * np.clip(1.15 - b / 1.35, 0, 1) * np.clip(b * 6, 0, 1)
        r2 = _rng(cv, 615)
        m = m * (0.75 + 0.5 * noise(r2, 4, 3))
        cv.add(lighten(hot, 0.30), m.astype(np.float32) * 0.26)
        cv.mul(np.clip((YN - 0.62) / 0.5, 0, 1) * np.clip(1 - m * 1.6, 0, 1), 0.22)


def parchment(cv, col='#e2cf9e'):
    """Old parchment: uneven tone, stains, fibres, browned edges."""
    cv.fill(rgrad(0.5, 0.45, 0.8, lighten(col, 0.18), darken(col, 0.25)))
    n = noise(cv.rng, 9, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.28 * n[..., None]), 0, 1)
    if not FINE:
        return
    r2 = _rng(cv, 612)
    st = np.clip((noise(r2, 3, 3) - 0.56) * 4, 0, 1)
    cv.over(darken(sat(col, 1.4), 0.35), st * 0.22)
    d = np.minimum(np.minimum(XN - XMIN, XMAX - XN), np.minimum(YN, 1 - YN)) + (noise(r2, 8, 3) - 0.5) * 0.10
    cv.over(darken(sat(col, 1.5), 0.55), np.clip(1 - d / 0.13, 0, 1) ** 2 * 0.55)
    im = Z()
    for _ in range(int(90 * (XMAX - XMIN))):
        x, y, a, l = XMIN + r2.random() * (XMAX - XMIN), r2.random(), r2.normal(0, 0.5), 0.015 + 0.04 * r2.random()
        im = np.maximum(im, line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], 0.0012) * (0.3 + 0.7 * r2.random()))
    cv.mul(im, 0.16)


def tent(cv, cx, base, s=0.3, col='#c9a877', dark='#3a2a1c'):
    """Cloth tent: hanging sides, panels with seams and folds, a turned-back flap, poles crossed at the top, ropes."""
    L, R, A = (cx - s * 0.6, base), (cx + s * 0.6, base), (cx, base - s)
    if FINE:
        cv.shape(union(line([(cx - s * 0.34, base - s * 0.46), (cx - s * 0.80, base)], s * 0.012), line([(cx + s * 0.34, base - s * 0.46), (cx + s * 0.80, base)], s * 0.012)),
                 darken(col, 0.3), bevel=0, shadow=0.15, outline=0.3, ow=0.003)
    m = curve_m([L, (cx - s * 0.44, base - s * 0.25), (cx - s * 0.24, base - s * 0.57), (cx - s * 0.03, base - s * 0.985), A, (cx + s * 0.03, base - s * 0.985), (cx + s * 0.24, base - s * 0.57),
                 (cx + s * 0.44, base - s * 0.25), R, (cx + s * 0.3, base + s * 0.012), (cx, base), (cx - s * 0.3, base + s * 0.012)], 5)
    cv.shape(m, col, bevel=0.02 if not FINE else s * 0.10)
    seams = [[(A[0] + 0.02 * s * k, A[1] + 0.05 * s), (cx + s * k * 0.24, base - s * (0.40 - 0.04 * abs(k))), (cx + s * k * 0.55, base)] for k in (-0.86, -0.52, 0.52, 0.86)]
    folds(cv, m, seams, s * 0.05, 0.30)
    if FINE:
        cv.mul(m * np.clip((XN - cx) / (0.6 * s), 0, 1), 0.30)
        cv.mul(union(*[tube(q, [s * 0.004, s * 0.007, s * 0.009]) for q in seams]) * m, 0.30)
        cv.over(darken(col, 0.35), m * band(base - s * 0.045, 9) * 0.35)
    door = curve_m([(cx - s * 0.13, base), (cx - s * 0.075, base - s * 0.24), (cx, base - s * 0.52), (cx + s * 0.075, base - s * 0.24), (cx + s * 0.13, base), (cx, base)], 5)
    cv.shape(door, dark, bevel=0, shadow=0, outline=0)
    if FINE:
        flap = curve_m([(cx + s * 0.01, base - s * 0.50), (cx + s * 0.09, base - s * 0.24), (cx + s * 0.15, base - s * 0.02), (cx + s * 0.23, base - s * 0.03), (cx + s * 0.16, base - s * 0.26)], 5)
        cv.shape(flap, lighten(col, 0.14), bevel=s * 0.03, shadow=0.25, outline=0.45, ow=0.004)
    for a, b in (((cx - s * 0.08, base - s * 1.12), (cx + s * 0.06, base - s * 0.9)), ((cx + s * 0.08, base - s * 1.12), (cx - s * 0.06, base - s * 0.9))):
        cv.shape(line([a, b], max(0.008, s * 0.022)), dark, bevel=0 if not FINE else s * 0.008, shadow=0, outline=0 if not FINE else 0.4, ow=0.003)


def columns(cv, x0, x1, y0, y1, n=6, col=STONE, w=None):
    """A row of columns with base, fluted shaft and capital."""
    gap = (x1 - x0) / n
    w = w or gap * 0.52
    h = y1 - y0
    big = w * U * (0.5 if MODE in ('splash', 'portrait') else 0.4 if MODE == 'event' else 1 / 6.0)          # width in finished pixels
    for i in range(n):
        x = x0 + gap * (i + 0.5)
        if big < 4 or h < 3 * w:
            cv.shape(rrect(x - w / 2, y0, x + w / 2, y1, w * 0.2), col, bevel=w * 0.38, depth=1.4, shadow=0.25, sh_off=(0.012, 0.004))
            continue
        k = w * 0.34
        sh = poly([(x - w * 0.42, y0 + k), (x + w * 0.42, y0 + k), (x + w * 0.47, y0 + 0.45 * h), (x + w * 0.5, y1 - k), (x - w * 0.5, y1 - k), (x - w * 0.47, y0 + 0.45 * h)])
        cv.shape(sh, col, bevel=w * 0.36, depth=1.4, shadow=0.25, sh_off=(0.012, 0.004))
        if big > 7:
            for q in (-0.27, -0.09, 0.09, 0.27):
                cv.mul(line([(x + q * w * 0.95, y0 + k), (x + q * w * 1.08, y1 - k)], w * 0.055, round_caps=False), 0.22)
                cv.add('#ffffff', line([(x + (q + 0.06) * w * 0.95, y0 + k), (x + (q + 0.06) * w * 1.08, y1 - k)], w * 0.035, round_caps=False) * 0.10)
        cv.shape(poly([(x - w * 0.44, y0 + k * 1.05), (x + w * 0.44, y0 + k * 1.05), (x + w * 0.62, y0 + k * 0.45), (x - w * 0.62, y0 + k * 0.45)]), col, bevel=w * 0.10, depth=1.2, shadow=0.2)
        cv.shape(rect(x - w * 0.66, y0, x + w * 0.66, y0 + k * 0.5), lighten(col, 0.08), bevel=w * 0.06, shadow=0.15)
        cv.shape(rrect(x - w * 0.60, y1 - k * 0.95, x + w * 0.60, y1 - k * 0.42, k * 0.2), col, bevel=w * 0.10, depth=1.2, shadow=0)
        cv.shape(rect(x - w * 0.68, y1 - k * 0.45, x + w * 0.68, y1), darken(col, 0.05), bevel=w * 0.06, shadow=0.2)


def courses(cv, m, x0, x1, y0, y1, h, a=0.22, seed=0):
    """Joints of cut stones on the mask m: rows of height h, stones about twice as wide, each a little different in tone."""
    r2 = _rng(cv, 613 + seed)
    rows = max(1, int(round((y1 - y0) / h)))
    h = (y1 - y0) / rows
    j, tone = Z(), Z()
    lw = max(0.0022, h * 0.07)
    for i in range(rows):
        y = y0 + i * h
        if i:
            j = np.maximum(j, rect(x0, y - lw / 2, x1, y + lw / 2))
        x = x0 - h * (1.0 if i % 2 else 0.2) * (0.6 + 0.8 * r2.random())
        while x < x1:
            w = h * (1.6 + 0.9 * r2.random())
            j = np.maximum(j, rect(x - lw / 2, y, x + lw / 2, y + h))
            tone = np.maximum(tone, rect(x, y, x + w, y + h) * r2.random())
            x += w
    cv.mul(tone * m, 0.16)
    cv.mul(j * m, a)
    cv.add('#ffffff', shift(j, lw * 0.9, lw * 0.9) * m * (1 - j) * 0.08)


def wall(cv, x0, x1, base, h, col=STONE, n=7, gate=False, gatecol='#3b2a25'):
    """City wall with merlons, stone courses, an arched gate with voussoirs."""
    top = base - h
    m = rect(x0, top, x1, base)
    cv.shape(m, col, bevel=0.016)
    g = (x1 - x0) / n
    if FINE:
        courses(cv, m, x0, x1, top, base, max(0.018, h * 0.17))
    for i in range(n):
        x = x0 + g * (i + 0.5)
        cv.shape(rect(x - g * 0.3, top - h * 0.22, x + g * 0.3, top + 0.006), col, bevel=0.008, shadow=0)
    if gate:
        cx = (x0 + x1) / 2
        gw = min(0.09, (x1 - x0) * 0.14)
        if FINE:
            arch = union(rect(cx - gw * 1.22, base - h * 0.55, cx + gw * 1.22, base), ell(cx, base - h * 0.55, gw * 1.22))
            cv.shape(arch, lighten(col, 0.08), bevel=0.006, shadow=0.15, outline=0.5, ow=0.004)
            for a in range(0, 181, 20):
                q = math.radians(a)
                cv.mul(line([(cx + gw * math.cos(q), base - h * 0.55 - gw * math.sin(q)), (cx + gw * 1.2 * math.cos(q), base - h * 0.55 - gw * 1.2 * math.sin(q))], 0.003), 0.35)
        cv.shape(union(rect(cx - gw, base - h * 0.55, cx + gw, base), ell(cx, base - h * 0.55, gw)), gatecol, bevel=0.01, shadow=0, gloss=0)


def hut(cv, cx, base, s=0.3, wallc=ADOBE, roofc='#b8914a', door=True):
    """Round hut under a thatched roof."""
    cv.shape(rect(cx - s * 0.42, base - s * 0.42, cx + s * 0.42, base), wallc, bevel=0.016 if not FINE else s * 0.16, depth=1.2)
    roof = curve_m([(cx - s * 0.64, base - s * 0.36), (cx - s * 0.30, base - s * 0.70), (cx, base - s), (cx + s * 0.30, base - s * 0.70), (cx + s * 0.64, base - s * 0.36), (cx + s * 0.3, base - s * 0.33),
                    (cx, base - s * 0.32), (cx - s * 0.3, base - s * 0.33)], 5)
    cv.shape(roof, roofc, bevel=0.025, depth=1.3)
    if FINE:
        r2 = _rng(cv, 614)
        st = Z()
        for _ in range(46):
            a = r2.uniform(-1, 1)
            t0, t1 = sorted(r2.random(2))
            t1 = max(t1, t0 + 0.2)
            st = np.maximum(st, line([(cx + a * s * 0.62 * t, base - s + s * 0.65 * t) for t in (t0, min(1, t1))], s * 0.012) * (0.4 + 0.6 * r2.random()))
        cv.mul(st * roof, 0.32)
        cv.add('#fff0c0', shift(st, s * 0.012, -s * 0.004) * roof * 0.12)
        cv.mul(rect(cx - s * 0.42, base - s * 0.36, cx + s * 0.42, base - s * 0.27), 0.30)
    if door:
        cv.shape(rrect(cx - s * 0.1, base - s * 0.28, cx + s * 0.1, base + 0.001, s * 0.05), '#2f1f18', bevel=0.004, shadow=0, gloss=0, outline=0)
