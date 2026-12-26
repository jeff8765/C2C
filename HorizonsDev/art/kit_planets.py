"""Space, stars and planets for the scene painter (December 2026).

Same names, arguments, return values and random numbers as the older ones in kit.py (space, stars, planet, rays), so every scene
keeps its composition: craters, cracks and spots lie where they lay.  Everything on a globe is mapped on the sphere.
"""
import math
import numpy as np
import cv2
from paint import *                                  # noqa: F401,F403
import paint_light as L2
from kit_scenery import tile, samp, step, lerp3, _rng, ICON, FINE
from kit_people import tube


# ================================================================================================ space
def space(cv, tint='#0b1030', neb=None, nstars=70, neb2=None):
    cv.fill(vgrad(darken(tint, 0.62), tint))
    r = _rng(cv, 11)
    ox, oy = r.random(2)
    wx = samp(tile(1.9, 91), XN * 0.30 + ox, YN * 0.30 + oy)
    wy = samp(tile(1.9, 92), XN * 0.30 + oy, YN * 0.30 + ox)
    band_ = np.exp(-(((XN - 0.5) * 0.55 + (YN - 0.45) + 0.10 * wx) / 0.30) ** 2)                                       # the milky way, very faint
    cv.add(mix(tint, '#8a9ac8', 0.55), band_ * (0.10 + 0.05 * wy) * (0.5 if ICON else 1.0))
    if not ICON:
        d = samp(tile(0.35, 93), XN * 0.9 + ox, YN * 0.9 + oy)                                                          # star dust
        cv.add('#dfe6ff', step(2.7, 4.2, d) * (0.30 + 0.70 * band_) * 0.55)
    for (c, sc, oc, lo, k, amp, seed) in ((neb, 4, 4, 0.45, 2.0, 0.62, 94), (neb2, 3, 3, 0.50, 2.2, 0.46, 95)):
        if not c:
            continue
        n = noise(cv.rng, sc, oc)
        u, v = XN * 0.42 + ox + 0.055 * wx, YN * 0.42 + oy + 0.055 * wy
        f = 1 - np.abs(samp(tile(1.5, seed), u, v)) / 1.7                                                               # filaments of gas
        dark = samp(tile(1.45, seed + 2), u * 1.5 + 0.3, v * 1.5 + 0.7)                                                 # lanes of dust in front
        m = np.clip((n - lo) * k, 0, 1)
        m = m * np.clip(0.42 + 0.75 * f, 0, 1.25) * (1 - 0.55 * step(0.55, 1.6, dark))
        cv.add(c, np.clip(m * amp, 0, 1))
        cv.add(lighten(c, 0.55), np.clip(m, 0, 1) ** 3 * np.clip(f, 0, 1) ** 3 * amp * 0.75)
    stars(cv, nstars)


def stars(cv, n=70, region=None):
    for _ in range(int(n * (XMAX - XMIN))):
        x, y = randx(cv.rng), cv.rng.random()
        if region is not None and not region(x, y):
            continue
        q = cv.rng.random()
        r = 0.0025 + 0.004 * q ** 3
        b = 0.45 + 0.55 * cv.rng.random()
        tint = [(1.0, 0.97, 0.9), (0.85, 0.92, 1.0), (1.0, 0.88, 0.75)][int(cv.rng.integers(0, 3))]
        k = 1.0 if ICON else 0.70
        cv.add(tint, ell(x, y, r * k, soft=1.0) * b)
        if q > 0.82 and not ICON:                    # the few bright ones shine
            g = np.clip(1 - np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / (r * 4.5), 0, 1)
            cv.add(tint, g ** 3 * b * 0.50)
            if q > 0.95:
                L = r * 5.5
                cv.add(tint, np.maximum(ell(x, y, L, r * 0.16, soft=0.8), ell(x, y, r * 0.16, L, soft=0.8)) * np.clip(1 - (np.abs(XN - x) + np.abs(YN - y)) / L, 0, 1) * b * 0.8)


def rays(cv, cx, cy, col='#fff2c0', n=12, strength=0.35, length=0.9):
    """Soft shafts of light from a point, uneven in width and length."""
    ang = np.arctan2(YN - cy, XN - cx)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    a = 0.5 + 0.5 * np.cos(ang * n)
    b = 0.5 + 0.5 * np.cos(ang * (n // 2 + 1) + 1.3)
    m = a ** 2.2 * (0.45 + 0.55 * b)
    reach = np.clip(1 - d / (length * (0.70 + 0.30 * b)), 0, 1)
    cv.add(col, m * reach ** 1.4 * strength * 0.95 * step(0.0, 0.10, d))
    cv.add(col, np.clip(1 - d / (0.50 * length), 0, 1) ** 2.4 * strength * 0.75)


# ================================================================================================ globes
def _warp(u, v, k, seed):
    return 0.5 * k * samp(tile(1.7, seed), u * 1.1, v * 1.1), 0.5 * k * samp(tile(1.7, seed + 1), u * 1.1, v * 1.1)


def planet(cv, cx, cy, r, body='earth', light=(-0.55, -0.6), tilt=None, ring=True, **over):
    """A lit globe with its weather, seas, craters, cracks or rings according to the BODIES preset; returns its disc."""
    import kit as _K
    p = dict(_K.BODIES[body])
    p.update(over)
    base = C(p['base'])
    disc = ell(cx, cy, r, soft=1.0)
    R2 = _rng(cv, 12)
    small = r * U < 26                               # a dot in the sky: no detail
    dx, dy = (XN - cx) / r, (YN - cy) / r
    rho2 = dx * dx + dy * dy
    dz = np.sqrt(np.clip(1 - rho2, 0, 1))
    big = max(1.0, r / 0.34) ** 0.75                 # the horizon of a huge globe shows finer detail than a whole one
    inc = 0.13                                       # we look a little from above
    lat = dy * math.cos(inc) - dz * math.sin(inc) * 0.6
    lon = np.arctan2(dx, dz * math.cos(inc) + dy * math.sin(inc) + 1e-6)
    s1, s2 = R2.random(2)
    u, v = lon * 0.16 * big + s1, np.arcsin(np.clip(lat, -1, 1)) * 0.16 * big + s2
    col = full3(base)
    giant = body in ('jupiter', 'saturn', 'uranus', 'neptune', 'venus', 'titan')
    h = None                                         # relief, for the light
    fine = 0.0 if small else (0.5 if ICON else 1.0)

    # -- ground tone
    if not giant and body != 'sun':
        n1 = samp(tile(1.6, 101), u * 1.3, v * 1.3)
        n2 = samp(tile(1.05, 102), u * 2.6 + 0.4, v * 2.6)
        amp = {'earth': 0.03, 'europa': 0.05, 'ice': 0.06, 'mars': 0.10}.get(body, 0.11)
        col = col * (1 + fine * amp * (0.75 * n1 + 0.55 * n2))[..., None]
        if body in ('moon', 'mercury', 'rock', 'callisto', 'ganymede'):                                                 # dark plains
            q = step(0.25, 1.0, samp(tile(2.0, 103), u * 0.95 + 0.2, v * 0.95 + 0.6))
            col = lerp3(col, base * np.float32([0.68, 0.70, 0.76]), q * (0.75 if body == 'moon' else 0.45))
        h = 0.55 * n2 + 0.45 * n1

    # -- belts, polar caps
    if p.get('bands'):
        n = noise(cv.rng, 3, 2)
        wa, wb = _warp(u, v * 2.2, 0.050 if giant else 0.10, 104)
        eddy = samp(tile(1.45, 106, sx=2.0, sy=0.7), u * 2.2 + wa, v * 3.4 + wb)
        yy = lat + (n - 0.5) * 0.07 + fine * (0.030 if giant else 0.075) * eddy
        for (y0, y1, c, a) in p['bands']:
            t = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1)
            t = step(0.0, 0.42, t) if giant else t ** 0.6
            if not giant and body == 'mars' and c != '#f4ece4':                                                         # dark plains, not a belt
                t = t * step(-0.4, 0.8, samp(tile(1.6, 107), u * 1.5, v * 1.5))
            col = lerp3(col, c, a * t)
        if giant:
            st = samp(tile(1.25, 108, sx=3.4, sy=0.55), u * 1.6 + 1.5 * wa, v * 4.2 + 2.0 * wb)
            st2 = samp(tile(0.95, 109, sx=3.0, sy=0.60), u * 3.2 + 3.0 * wa, v * 8.0 + 4.0 * wb)
            k = {'jupiter': 0.085, 'saturn': 0.05, 'neptune': 0.06, 'uranus': 0.02, 'venus': 0.05, 'titan': 0.035}[body]
            col = col * (1 + fine * k * (st + 0.6 * st2))[..., None]
            if body == 'neptune':
                col = lerp3(col, '#eaf2ff', step(1.35, 2.3, st + 0.4 * st2) * 0.65 * fine)

    # -- land, ice and clouds of a living world
    water = None
    if p.get('land'):
        n = noise(cv.rng, 5, 3)
        c1 = samp(tile(1.75, 111), u * 1.05, v * 1.05) + 0.42 * samp(tile(1.15, 112), u * 2.5, v * 2.5) + 0.9 * (n - 0.5) * 2
        lm = step(0.18, 0.18 + (0.30 if ICON else 0.10), c1) * (np.clip(1.25 - np.abs(lat) * 1.05, 0, 1) if r < 0.6 else 1.0)
        shelf = step(-0.35, 0.18, c1) * (1 - lm)
        col = lerp3(col, lighten(base, 0.28) * np.float32([0.85, 1.06, 1.0]), shelf * 0.50)
        green = C(p['land'])
        dry = np.exp(-((np.abs(lat) - 0.32) / 0.13) ** 2) * step(-0.6, 0.9, samp(tile(1.6, 113), u * 1.4, v * 1.4))
        ground_ = lerp3(green * np.float32([0.82, 0.92, 0.80]), '#c8a868' if body == 'earth' else lighten(green, 0.3), dry * 0.85)
        ground_ = lerp3(ground_, '#8a8a6a', step(0.55, 0.85, np.abs(lat)) * 0.6)
        ground_ = ground_ * (1 + 0.14 * fine * samp(tile(1.0, 114), u * 3.4, v * 3.4))[..., None]
        col = lerp3(col, ground_, lm)
        cap = step(0.80, 0.90, np.abs(lat) + 0.05 * samp(tile(1.3, 115), u * 2.4, v * 2.4)) * (r < 0.6)                   # not on the horizon of a globe that fills the picture
        col = lerp3(col, '#f2f7fc', cap)
        water = (1 - lm) * (1 - cap)
        n2 = noise(cv.rng, 7, 2)
        wa, wb = _warp(u, v, 0.16, 116)
        cl = samp(tile(1.55, 118, sx=1.7, sy=0.8), u * 1.7 + wa, v * 2.3 + wb) + 0.5 * samp(tile(1.05, 119, sx=1.5, sy=0.8), u * 4.2 + 2 * wa, v * 5.2 + 2 * wb) + 1.1 * (n2 - 0.5) * 2
        cm = step(0.62, 1.75, cl) * (0.92 if not small else 0.5)
        o = max(1, int(round(0.012 * r * U)))
        col = col * (1 - 0.40 * np.clip(np.roll(cm, (o, o), (0, 1)) - cm, 0, 1))[..., None]                             # shadows of the clouds
        col = lerp3(col, '#ffffff', cm)
        water = water * (1 - cm)

    # -- craters
    lx, ly = light
    ll = math.hypot(lx, ly) or 1.0
    l2 = (lx / ll, ly / ll)
    sh = np.zeros_like(XN) if (p.get('craters') or p.get('spots')) else None

    def crater(x, y, rr, deep=1.0):
        q = math.hypot(x - cx, y - cy) / r
        if q >= 0.97 or rr * U < 0.8:
            return
        f = max(0.28, math.sqrt(1 - q * q))          # seen at a slant near the edge
        ux, uy = ((x - cx) / (q * r), (y - cy) / (q * r)) if q > 1e-4 else (1.0, 0.0)
        m = 1.75 * rr
        x0, x1 = int(max(0, X0 + (x - m) * U)), int(min(W, X0 + (x + m) * U + 2))
        y0, y1 = int(max(0, (y - m) * U)), int(min(H, (y + m) * U + 2))
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        ax, ay = XN[y0:y1, x0:x1] - x, YN[y0:y1, x0:x1] - y
        a = (ax * ux + ay * uy) / f
        b = -ax * uy + ay * ux
        e = np.sqrt(a * a + b * b) / rr
        e = e * (1 + 0.05 * samp(tile(1.4, 121), ax / rr * 0.10 + x, ay / rr * 0.10 + y))
        c = (ax * l2[0] + ay * l2[1]) / (np.sqrt(ax * ax + ay * ay) + 1e-6)                                             # 1 = the side towards the light
        wall = step(0.35, 0.80, e) * step(1.04, 0.94, e)
        rim = np.exp(-((e - 1.04) / 0.10) ** 2)
        out = step(1.02, 1.08, e) * step(1.7, 1.08, e)
        t = -0.50 * c * wall + 0.34 * (0.35 + c) * rim + 0.12 * c * out - 0.10 * step(0.95, 0.6, e)
        if rr > 0.085 * r:                           # large ones have a central peak
            t = t + 0.30 * step(0.16, 0.06, e) * (0.4 + c)
        sh[y0:y1, x0:x1] += (deep * t).astype(np.float32)

    if p.get('craters'):
        big_ = []
        for _ in range(p['craters']):
            a = cv.rng.random() * 6.283
            d = cv.rng.random() ** 0.7 * r * 0.8
            rr = r * (0.06 + 0.12 * cv.rng.random())
            big_.append((cx + d * math.cos(a), cy + d * math.sin(a), rr))
        if not small:
            for _ in range(int((14 if ICON else 85) * min(2.2, big) * (p['craters'] / 9.0) ** 0.5)):
                a, d = R2.random() * 6.283, math.sqrt(R2.random()) * r * 0.97
                crater(cx + d * math.cos(a), cy + d * math.sin(a), r * (0.010 + 0.052 * R2.random() ** 3.2) / big ** 0.6, 0.75)
        for q in big_:
            crater(*q)
        if body in ('moon', 'mercury', 'callisto', 'ganymede') and not small:                                           # bright rays from one young crater
            x, y, rr = big_[0]
            an = np.arctan2(YN - y, XN - x)
            dd = np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / rr
            q = np.clip(0.5 + 0.5 * np.cos(an * 7 + 1.7 * np.cos(an * 3 + 1.0)), 0, 1) ** 3
            col = col * (1 + 0.42 * fine * q * np.exp(-dd / 2.6) * step(0.9, 1.3, dd))[..., None]

    # -- cracks in ice
    if p.get('cracks'):
        cc = C(p['cracks'])
        cm, lm_ = np.zeros_like(XN), np.zeros_like(XN)
        L = []
        for _ in range(7):
            a = cv.rng.random() * 3.14159
            ox, oy = (cv.rng.random() - 0.5) * r, (cv.rng.random() - 0.5) * r
            xa, ya = cx + ox - r * math.cos(a), cy + oy - r * math.sin(a)
            xb, yb = cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)
            xm, ym = (xa + xb) / 2 + (cv.rng.random() - 0.5) * r * 0.4, (ya + yb) / 2 + (cv.rng.random() - 0.5) * r * 0.4
            L.append(([(xa, ya), (xm, ym), (xb, yb)], max(0.005, r * 0.028)))
        if not small and not ICON:
            for _ in range(26):
                a, b = R2.random() * 3.14159, (R2.random(2) - 0.5) * 1.7 * r
                q = r * (0.25 + 0.55 * R2.random())
                e = (R2.random(2) - 0.5) * 0.35 * r
                L.append(([(cx + b[0] - q * math.cos(a), cy + b[1] - q * math.sin(a)), (cx + b[0] + e[0], cy + b[1] + e[1]), (cx + b[0] + q * math.cos(a), cy + b[1] + q * math.sin(a))], r * 0.007))
        for pts, w in L:
            t = tube(pts, [0.5 * w, w, 0.5 * w], bend=0.3)
            cm = np.maximum(cm, t * (1.0 if w > 0.012 * r else 0.6))
            if w > 0.012 * r and not ICON:           # double ridges: a light line along the middle
                lm_ = np.maximum(lm_, tube(pts, [0.15 * w, 0.30 * w, 0.15 * w], bend=0.3))
        jag = 1 - 0.30 * step(0.4, 1.4, samp(tile(1.2, 122), u * 4, v * 4))
        col = lerp3(col, cc, 0.72 * cm * jag)
        col = lerp3(col, lighten(base, 0.4), 0.55 * lm_)

    # -- volcanoes
    if p.get('spots'):
        cc = C(p['spots'])
        S_ = []
        for _ in range(9):
            a = cv.rng.random() * 6.283
            d = cv.rng.random() ** 0.7 * r * 0.8
            S_.append((cx + d * math.cos(a), cy + d * math.sin(a), r * (0.05 + 0.1 * cv.rng.random())))
        n = samp(tile(1.7, 123), u * 1.4, v * 1.4)
        col = lerp3(col, lighten(base, 0.45), step(0.4, 1.5, n) * 0.55 * fine)
        col = lerp3(col, mix(base, '#b86a1c', 0.6), step(0.5, 1.6, -n) * 0.60 * fine)
        for (x, y, rr) in S_:
            e = np.sqrt((XN - x) ** 2 + (YN - y) ** 2) / rr * (1 + 0.10 * samp(tile(1.4, 124), u * 5, v * 5))
            col = lerp3(col, cc, 0.80 * step(1.05, 0.55, e))
            col = lerp3(col, '#2a120a', 0.85 * step(0.42, 0.26, e))
            if not small:
                col = lerp3(col, '#ffcf5a', 0.45 * np.exp(-((e - 1.15) / 0.12) ** 2))

    # -- great spot
    if p.get('spot'):
        sx, sy, srx, sry, sc = p['spot']
        ex, ey = (dx - sx) / srx, (dy - sy) / sry
        e = np.sqrt(ex * ex + ey * ey)
        an = np.arctan2(ey, ex)
        swirl = 0.5 + 0.5 * np.sin(3 * an + 7.0 * e)
        cs = lerp3(darken(sc, 0.12), lighten(sc, 0.22), swirl * fine)
        col = lerp3(col, lighten(base, 0.35), np.exp(-((e - 1.16) / 0.16) ** 2) * 0.70 * (1 if fine else 0))
        col = lerp3(col, cs, step(1.06, 0.86, e))

    # -- light
    if h is not None and fine and water is None:                                                                        # rough ground catches the light
        o = max(1, int(round(0.006 * r * U)))
        g = (np.roll(h, (0, o), (0, 1)) - h) * -l2[0] + (np.roll(h, (o, 0), (0, 1)) - h) * -l2[1]
        col = col * (1 + 0.20 * fine * np.clip(g, -1, 1) * np.clip(1.3 - dz, 0.35, 1))[..., None]
    if body == 'sun':
        g1 = samp(tile(1.2, 131), u * 2.4, v * 2.4)
        g2 = samp(tile(1.7, 132), u * 1.1, v * 1.1)
        col = lerp3('#ff9a20', mix(base, '#fff6d0', 0.55), np.clip(dz * 1.15 + 0.10 * g1 * fine + 0.12 * g2 * fine, 0, 1))
        shade = np.ones_like(XN)
    else:
        lam = np.clip(dx * lx + dy * ly + dz * 0.62, 0, 1.4)
        shade = 0.13 + 1.10 * lam ** 1.05
        if giant:
            shade = shade * (0.78 + 0.22 * dz)                                                                          # gas darkens towards the edge
    out = col * shade[..., None]
    if sh is not None:
        out = out * np.clip(1 + sh * (0.55 + 0.45 * np.clip(lam, 0, 1)), 0.30, 1.75)[..., None]
    if water is not None and not small:                                                                                 # the sun on the sea
        hx, hy, hz = lx * 0.5, ly * 0.5, 0.31 + 0.5
        q = math.sqrt(hx * hx + hy * hy + hz * hz)
        sp = np.clip((dx * hx + dy * hy + dz * hz) / q, 0, 1)
        out = out + (C('#fff6e0') * 0.55) * (sp ** 60 * water)[..., None] + (C('#bfe0ff') * 0.12) * (sp ** 9 * water)[..., None]
    atmo = p.get('atmo')
    if atmo is not None:                                                                                                # air: a veil that thickens towards the edge
        lit = np.clip(0.15 + 1.1 * (dx * lx + dy * ly + 0.45 * dz), 0, 1)
        out = out + (C(atmo) - out) * (np.clip(1 - dz, 0, 1) ** (2.4 if r < 0.5 else 3.2) * 0.78 * lit)[..., None]
    else:
        lit = np.clip(dx * lx + dy * ly + 0.35 * dz, 0, 1)
        out = out + (lighten(base, 0.55) * 0.20) * (np.clip(1 - dz, 0, 1) ** 3 * lit)[..., None]

    # -- rings
    ringc = p.get('ringc') if ring else None
    tl = p.get('tilt', -18) if tilt is None else tilt
    rm = None
    if ringc is not None:
        ta = math.radians(tl)
        rx = dx * math.cos(ta) + dy * math.sin(ta)
        ry = -dx * math.sin(ta) + dy * math.cos(ta)
        if p.get('ring_thin'):
            e = np.sqrt(rx * rx + (ry / 0.254) ** 2)
            rm = step(1.78, 1.82, e) * step(1.97, 1.93, e)
            ringlet = np.ones_like(e)
        else:
            e = np.sqrt(rx * rx + (ry / 0.252) ** 2)
            rm = step(1.28, 1.34, e) * step(2.12, 2.08, e)
            rr = samp(tile(0.9, 141), e * 0.62, np.full_like(e, 0.37))
            rr2 = samp(tile(0.9, 141), e * 1.9, np.full_like(e, 0.71))
            ringlet = np.clip(0.80 + fine * (0.13 * rr + 0.10 * rr2), 0.35, 1.15)
            rm = rm * (0.45 + 0.55 * step(1.42, 1.50, e)) * (1 - 0.88 * step(1.80, 1.825, e) * step(1.895, 1.87, e))     # thin inner ring, dark gap
        rm = rm.astype(np.float32)
        rc = (C(ringc) * np.float32([1.03, 1.0, 0.95])) * (ringlet * (1.02 - 0.10 * np.abs(rx) / 2))[..., None]
        back = rm * step(0.02, -0.02, ry)
        side = dx * l2[0] + dy * l2[1]                                                                                  # the globe's shadow on the ring behind it
        across = np.abs(-dx * l2[1] + dy * l2[0])
        shadow = step(0.05, -0.12, side) * step(1.02, 0.90, across) * step(2.3, 1.2, -side)
        cv.over(np.clip(rc * (0.80 * (1 - 0.72 * shadow))[..., None], 0, 1).astype(np.float32), back * 0.92)
        q = np.sqrt(rx * rx + ((ry + 0.13) / 0.252) ** 2)                                                               # and the ring's shadow on the globe
        if not p.get('ring_thin'):
            out = out * (1 - 0.30 * step(1.40, 1.52, q) * step(1.86, 1.74, q) * step(0.10, -0.05, ry))[..., None]

    # -- glow round the globe
    d = np.sqrt(rho2)
    if atmo is not None:
        lit = np.clip(0.30 + 0.9 * (dx * l2[0] + dy * l2[1]) / np.maximum(d, 0.5), 0.05, 1)
        w = 0.055 if r < 0.5 else 0.028
        cv.add(atmo, np.clip(np.exp(-np.clip(d - 1, 0, 9) / w) * 0.62 + np.exp(-np.clip(d - 1, 0, 9) / (w * 4)) * 0.18, 0, 1) * lit * (d > 0.98))
    if body == 'sun':
        cv.add('#ffb030', np.clip(np.exp(-np.clip(d - 1, 0, 9) / 0.16) * 0.85 + np.exp(-np.clip(d - 1, 0, 9) / 0.6) * 0.30, 0, 1) * (d > 0.97))
        if not small:                                # corona: soft streamers
            an = np.arctan2(dy, dx)
            q = np.exp(-np.clip(d - 1, 0, 9) / (0.22 + 0.20 * np.clip(np.cos(5 * an + 0.7) + 0.6 * np.cos(9 * an + 2.0), 0, 1.6)))
            cv.add('#ffd890', np.clip(q, 0, 1) * 0.30 * (d > 0.99))
    cv.over(np.clip(out, 0, 1).astype(np.float32), disc)
    if body == 'sun':
        cv.add('#ffe9a0', np.clip(1 - np.abs(d - 0.985) / 0.03, 0, 1) * 0.35)
    if rm is not None:
        front = rm * step(-0.02, 0.02, ry)
        cv.mul(np.clip(shift(front, 0.004, 0.02 * r / 0.3) * disc * (1 - front), 0, 1), 0.22)
        cv.over(np.clip(rc, 0, 1).astype(np.float32), front * 0.94)
    return disc
