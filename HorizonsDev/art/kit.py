"""Reusable scene pieces for the icon painter: backgrounds, celestial bodies, architecture, hardware.

All functions take a Canvas `cv` first and draw onto it. Coordinates are normalised (0..1, y down).
Sizes `s` are fractions of the icon width. Keep subjects inside the safe area 0.08..0.92.
"""
import math
import numpy as np
from paint import *

# ============================================================== BACKGROUNDS
SKIES = {
    #            top        bottom     cloud tint
    'day':     ('#2f6fc4', '#bfe0f5', '#ffffff'),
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


def sky(cv, preset='day', ground=None, horizon=0.76, sun=None, clouds=0.35, haze=0.4):
    """Gradient sky with soft cloud noise; optional lit ground band and sun (x, y, r, colour)."""
    top, bottom, cl = SKIES[preset]
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if clouds:
        n = noise(cv.rng, 5, 3)
        cv.over(cl, np.clip((n - 0.55) * 2.4, 0, 1) * clouds * np.clip(1.15 - YN / max(horizon, 0.01), 0, 1))
    if sun:
        sx, sy, sr, sc = sun
        d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
        cv.add(sc, np.clip(1 - d / (sr * 4.5), 0, 1) ** 2 * 0.75)
        cv.over(lighten(sc, 0.55), ell(sx, sy, sr, soft=1.5))
    if ground is not None:
        land(cv, ground, horizon, haze_col=bottom if haze else None, haze=haze)


def land(cv, col, horizon=0.76, haze_col=None, haze=0.4, rough=0.3):
    gm = band(horizon, 1.01, 1.0)
    g = vgrad(lighten(col, 0.14), darken(col, 0.38), horizon, 1.0)
    gn = noise(cv.rng, 14, 3)
    g = g * (1 - rough / 2 + rough * gn[..., None])
    cv.over(np.clip(g, 0, 1), gm)
    if haze_col is not None:
        cv.over(haze_col, np.clip(1 - np.abs(YN - horizon) / 0.06, 0, 1) * haze)


def sea(cv, col='#1f6fa8', horizon=0.66, glint='#ffffff', waves=0.5):
    """Water from the horizon down, with horizontal wave glints."""
    wm = band(horizon, 1.01, 1.0)
    g = vgrad(lighten(col, 0.25), darken(col, 0.45), horizon, 1.0)
    cv.over(g, wm)
    n = noise(cv.rng, 30, 2)
    yy = np.clip((YN - horizon) / max(1e-3, 1 - horizon), 0, 1)
    stripes = (np.sin((yy ** 0.6) * 46 + n * 5.0) > 0.72).astype(np.float32)
    stripes = ndi.gaussian_filter(stripes, (0.8 * R / 384.0, 5.0 * R / 384.0))
    cv.add(glint, stripes * wm * waves * 0.5)


def hills(cv, y, col, amp=0.06, seed_scale=3, soft=1.0):
    """A rolling ridge silhouette whose crest sits near y."""
    n = noise(cv.rng, seed_scale, 3)
    prof = y + (n[0, :] - 0.5) * amp * 2
    m = (YN >= prof[None, :]).astype(np.float32)
    m = ndi.gaussian_filter(m, soft)
    g = vgrad(lighten(col, 0.1), darken(col, 0.35), y - amp, 1.0)
    cv.over(g, m)
    return m


def mountains(cv, y, col, n=4, height=0.26, snow=True, jitter=0.5):
    """Jagged peaks rising above baseline y; two-tone faces with optional snow caps."""
    nn = max(n, int(round(n * (XMAX - XMIN))))
    xs = np.linspace(XMIN + 0.05, XMAX - 0.05, nn) + (cv.rng.random(nn) - 0.5) * jitter / n
    order = np.argsort(-np.abs(xs - 0.5))  # edges first, centre last (in front)
    for i in order:
        x = float(xs[i])
        h = height * (0.65 + 0.5 * cv.rng.random())
        w = h * (0.75 + 0.3 * cv.rng.random())
        lit = poly([(x - w, y + 0.01), (x, y - h), (x + w, y + 0.01)])
        dark = poly([(x, y - h), (x + w, y + 0.01), (x + w * 0.25, y + 0.01)])
        cv.shape(lit, col, bevel=0.012, shadow=0.15, outline=0.35, gloss=0.05)
        cv.flat(dark, darken(col, 0.35), 0.8)
        if snow:
            cap = poly([(x - w * 0.28, y - h * 0.72), (x, y - h), (x + w * 0.28, y - h * 0.72),
                        (x + w * 0.12, y - h * 0.62), (x, y - h * 0.74), (x - w * 0.14, y - h * 0.6)])
            cv.flat(cap, '#f4f8fc', 0.95)


def space(cv, tint='#0b1030', neb=None, nstars=70, neb2=None):
    cv.fill(vgrad(darken(tint, 0.5), tint))
    if neb:
        n = noise(cv.rng, 4, 4)
        cv.add(neb, np.clip((n - 0.45) * 2.0, 0, 1) * 0.55)
    if neb2:
        n = noise(cv.rng, 3, 3)
        cv.add(neb2, np.clip((n - 0.5) * 2.2, 0, 1) * 0.4)
    stars(cv, nstars)


def stars(cv, n=70, region=None):
    for _ in range(int(n * (XMAX - XMIN))):
        x, y = randx(cv.rng), cv.rng.random()
        if region is not None and not region(x, y):
            continue
        r = 0.0025 + 0.004 * cv.rng.random() ** 3
        b = 0.45 + 0.55 * cv.rng.random()
        tint = [(1.0, 0.97, 0.9), (0.85, 0.92, 1.0), (1.0, 0.88, 0.75)][int(cv.rng.integers(0, 3))]
        cv.add(tint, ell(x, y, r, soft=1.0) * b)


def interior(cv, col='#27324a', hot='#56688c', cx=0.5, cy=0.46):
    """Studio backdrop for object/emblem icons: radial glow on a dark field."""
    cv.fill(rgrad(cx, cy, 0.75, hot, col, 0.9))
    n = noise(cv.rng, 6, 3)
    cv.img = np.clip(cv.img * (0.9 + 0.2 * n[..., None]), 0, 1)


def parchment(cv, col='#e2cf9e'):
    cv.fill(rgrad(0.5, 0.45, 0.8, lighten(col, 0.18), darken(col, 0.25)))
    n = noise(cv.rng, 9, 4)
    cv.img = np.clip(cv.img * (0.86 + 0.28 * n[..., None]), 0, 1)


def rays(cv, cx, cy, col='#fff2c0', n=12, strength=0.35, length=0.9):
    """God-rays radiating from a point (for wonders / suns)."""
    ang = np.arctan2(YN - cy, XN - cx)
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    m = (np.cos(ang * n) > 0.3).astype(np.float32)
    m = ndi.gaussian_filter(m, 2.0) * np.clip(1 - d / length, 0, 1)
    cv.add(col, m * strength)


# ============================================================== CELESTIAL BODIES
BODIES = {
    # base, bands [(y0, y1, colour, alpha)], kwargs
    'earth':   dict(base='#2f7fd0', bands=[(-1.0, -0.8, '#eef6ff', 0.7), (0.78, 1.0, '#eef6ff', 0.7)], atmo='#6fb6ff', land='#4f9a4a'),
    'moon':    dict(base='#b9b9b4', craters=9),
    'mercury': dict(base='#9a8f86', craters=10),
    'venus':   dict(base='#e8c877', bands=[(-0.5, -0.1, '#f6e2a4', 0.5), (0.2, 0.6, '#d2a94f', 0.4)], atmo='#ffe9a0'),
    'mars':    dict(base='#c8643a', bands=[(-1.0, -0.82, '#f4ece4', 0.8), (-0.1, 0.3, '#9c4526', 0.45)], craters=3, atmo='#ff9a6a'),
    'jupiter': dict(base='#d9b48a', bands=[(-0.75, -0.55, '#a8683c', 0.6), (-0.4, -0.2, '#f1dcc0', 0.6), (-0.1, 0.12, '#b5713f', 0.7),
                                           (0.25, 0.42, '#f1dcc0', 0.55), (0.55, 0.75, '#a8683c', 0.55)],
                    spot=(0.3, 0.33, 0.22, 0.12, '#c04a2a')),
    'saturn':  dict(base='#e3cb8f', bands=[(-0.6, -0.35, '#c9a865', 0.5), (-0.1, 0.1, '#f3e3b4', 0.5), (0.3, 0.55, '#c9a865', 0.5)],
                    ringc='#d9c9a0', tilt=-14),
    'uranus':  dict(base='#9fe6ea', bands=[(-0.5, -0.2, '#c8f6f4', 0.45), (0.1, 0.45, '#84d4de', 0.45)], ringc='#d6f3f5', tilt=-72,
                    atmo='#7fe9f2', ring_thin=True),
    'neptune': dict(base='#3f66e8', bands=[(-0.6, -0.3, '#6f94f6', 0.5), (0.2, 0.5, '#2a48c0', 0.6)],
                    spot=(-0.25, 0.15, 0.28, 0.15, '#1b2c8a'), atmo='#5f8cff'),
    'titan':   dict(base='#e0942c', bands=[(-0.4, 0.0, '#f0b050', 0.4), (0.3, 0.7, '#b8701c', 0.4)], atmo='#ffb84a'),
    'europa':  dict(base='#d9d2c0', cracks='#8a5a3c'),
    'io':      dict(base='#e6d24a', spots='#c0481c'),
    'ganymede': dict(base='#9a9488', craters=6, cracks='#d8d2c4'),
    'callisto': dict(base='#5f574c', craters=14),
    'triton':  dict(base='#e3cfc8', bands=[(0.2, 1.0, '#c9a8b4', 0.5)], craters=3, cracks='#a88f98'),
    'pluto':   dict(base='#c9a88a', bands=[(-0.2, 0.5, '#f0e6d8', 0.5)], craters=3),
    'ice':     dict(base='#cfeaf5', craters=4, cracks='#7fb0c8'),
    'rock':    dict(base='#8a7c70', craters=8),
    'sun':     dict(base='#ffd24a'),
}


def planet(cv, cx, cy, r, body='earth', light=(-0.55, -0.6), tilt=None, ring=True, **over):
    """A lit sphere with banding / craters / spot / rings according to the BODIES preset."""
    p = dict(BODIES[body])
    p.update(over)
    base = C(p['base'])
    disc = ell(cx, cy, r, soft=1.0)
    col = full3(base)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    if p.get('bands'):
        n = noise(cv.rng, 3, 2)
        yy = dy + (n - 0.5) * 0.10
        for (y0, y1, c, a) in p['bands']:
            t = np.clip(1 - np.abs((yy - (y0 + y1) / 2) / ((y1 - y0) / 2)), 0, 1) ** 0.6
            col = col * (1 - a * t[..., None]) + C(c) * (a * t[..., None])
    if p.get('land'):
        n = noise(cv.rng, 5, 3)
        lm = np.clip((n - 0.52) * 6, 0, 1) * np.clip(1.0 - np.abs(dy) * 1.1, 0, 1)
        col = col * (1 - lm[..., None]) + C(p['land']) * lm[..., None]
        n2 = noise(cv.rng, 7, 2)
        cl = np.clip((n2 - 0.6) * 5, 0, 1)
        col = col * (1 - 0.7 * cl[..., None]) + 0.7 * cl[..., None]
    if p.get('craters'):
        for _ in range(p['craters']):
            a = cv.rng.random() * 6.283
            d = cv.rng.random() ** 0.7 * r * 0.8
            x, y = cx + d * math.cos(a), cy + d * math.sin(a)
            rr = r * (0.06 + 0.12 * cv.rng.random())
            cm = ell(x, y, rr, soft=1.2)
            col = col * (1 - 0.35 * cm[..., None])
            col = col + 0.2 * shift(cm, 0.012 * r / 0.3, 0.016 * r / 0.3)[..., None] * (1 - cm[..., None])
    if p.get('cracks'):
        cm = Z()
        for _ in range(7):
            a = cv.rng.random() * 3.14159
            ox, oy = (cv.rng.random() - 0.5) * r, (cv.rng.random() - 0.5) * r
            x0, y0 = cx + ox - r * math.cos(a), cy + oy - r * math.sin(a)
            x1, y1 = cx + ox + r * math.cos(a), cy + oy + r * math.sin(a)
            xm, ym = (x0 + x1) / 2 + (cv.rng.random() - 0.5) * r * 0.4, (y0 + y1) / 2 + (cv.rng.random() - 0.5) * r * 0.4
            cm = union(cm, line([(x0, y0), (xm, ym), (x1, y1)], max(0.006, r * 0.035), soft=1.0))
        col = col * (1 - 0.75 * cm[..., None]) + C(p['cracks']) * 0.75 * cm[..., None]
    if p.get('spots'):
        for _ in range(9):
            a = cv.rng.random() * 6.283
            d = cv.rng.random() ** 0.7 * r * 0.8
            sm = ell(cx + d * math.cos(a), cy + d * math.sin(a), r * (0.05 + 0.1 * cv.rng.random()), soft=2.0)
            col = col * (1 - 0.8 * sm[..., None]) + C(p['spots']) * 0.8 * sm[..., None]
    if p.get('spot'):
        sx, sy, srx, sry, sc = p['spot']
        sm = ell(cx + sx * r, cy + sy * r, srx * r, sry * r, soft=2.0)
        col = col * (1 - sm[..., None]) + C(sc) * sm[..., None]
    lx, ly = light
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    if body == 'sun':
        shade = 0.85 + 0.3 * dz
    else:
        lam = np.clip(dx * lx + dy * ly + dz * 0.62, 0, 1.4)
        shade = 0.20 + 1.05 * lam
    ringc = p.get('ringc') if ring else None
    tl = p.get('tilt', -18) if tilt is None else tilt
    rm = None
    if ringc is not None:
        if p.get('ring_thin'):
            rm = sub(ell(cx, cy, r * 1.95, r * 0.50), ell(cx, cy, r * 1.80, r * 0.44))
        else:
            rm = sub(ell(cx, cy, r * 2.10, r * 0.55), ell(cx, cy, r * 1.32, r * 0.30))
        rm = rot(rm, tl, cx, cy)
        back = rm * rot(rect(-1, -1, 2, cy), tl, cx, cy)
        cv.over(darken(ringc, 0.3), back * 0.85)
    if p.get('atmo') is not None:
        cv.add(p['atmo'], np.clip(blur(disc, 0.03), 0, 1) * 0.5)
    if body == 'sun':
        cv.add('#ffb030', np.clip(blur(disc, 0.07) * 1.2, 0, 1) * 0.8)
    cv.over(np.clip(col * shade[..., None], 0, 1), disc)
    if body != 'sun':
        rim = np.clip(sub(disc, ell(cx + 0.07 * r, cy + 0.07 * r, r * 0.97, soft=3.0)), 0, 1)
        cv.add(lighten(base, 0.5), rim * 0.55)
    if rm is not None:
        front = rm * rot(rect(-1, cy, 2, 2), tl, cx, cy)
        g = hgrad(lighten(ringc, 0.25), darken(ringc, 0.15), cx - r * 2, cx + r * 2)
        cv.over(g, front * 0.94)
        if not p.get('ring_thin'):
            gap = rot(sub(ell(cx, cy, r * 1.74, r * 0.43), ell(cx, cy, r * 1.66, r * 0.40)), tl, cx, cy)
            cv.mul(gap * front, 0.5)
    return disc


def limb(cv, body='earth', y=0.80, r=0.9, cx=0.5, **over):
    """A huge planet horizon filling the bottom of the icon (orbital scenes)."""
    return planet(cv, cx, y + r, r, body, light=(-0.3, -0.9), ring=False, **over)


SURFACES = {
    #            sky top    sky bottom  ground     stars
    'moon':     ('#02030a', '#0a0d1c', '#9b9b96', 60),
    'mercury':  ('#0a0503', '#2a1408', '#8a7d72', 40),
    'mars':     ('#8a5a3c', '#e6b07a', '#b5532c', 0),
    'venus':    ('#c8952c', '#f6dc8a', '#d9a03c', 0),
    'titan':    ('#6a3c10', '#e89a2c', '#5a3a1c', 0),
    'europa':   ('#02040c', '#0c1428', '#d2dbe2', 50),
    'io':       ('#04040a', '#1c1408', '#c9b03a', 40),
    'ganymede': ('#02040c', '#0c1020', '#8f8a80', 50),
    'callisto': ('#02040c', '#0c1020', '#5a5248', 50),
    'triton':   ('#02030c', '#0a1030', '#e0ccd0', 60),
    'pluto':    ('#02030a', '#141024', '#c9b09a', 70),
    'ice':      ('#02040c', '#0c1830', '#cfe6f0', 60),
    'asteroid': ('#02030a', '#0a0c18', '#6f665c', 80),
    'uranus':   ('#3fa8b8', '#c8f6f4', None, 0),   # cloud-top scenes
    'neptune':  ('#16308a', '#6f94f6', None, 0),
    'jupiter':  ('#a8683c', '#f1dcc0', None, 0),
    'saturn':   ('#b08a4a', '#f3e3b4', None, 0),
}


def surface(cv, body='moon', horizon=0.72, sky_body=None, sky_pos=(0.76, 0.24, 0.14)):
    """Standing-on-the-surface (or cloud-top, for giants) backdrop. sky_body puts a planet in the sky."""
    top, bottom, ground, nst = SURFACES[body]
    cv.fill(vgrad(top, bottom, 0.0, horizon))
    if nst:
        stars(cv, nst, region=lambda x, y: y < horizon)
    if sky_body:
        planet(cv, sky_pos[0], sky_pos[1], sky_pos[2], sky_body)
    if ground is None:
        # cloud deck: layered soft bands
        n = noise(cv.rng, 4, 3)
        for i in range(5):
            yb = horizon + i * (1 - horizon) / 5.0
            prof = yb + (noise(cv.rng, 3 + i, 2)[0, :] - 0.5) * 0.07
            m = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 2.5)
            cv.over(mix(bottom, top, 0.15 + i * 0.16), m * 0.9)
        cv.add(lighten(bottom, 0.5), np.clip((n - 0.6) * 3, 0, 1) * (YN > horizon) * 0.25)
    else:
        land(cv, ground, horizon, haze_col=None, rough=0.35)
        if body in ('moon', 'mercury', 'callisto', 'ganymede', 'asteroid', 'pluto', 'triton', 'ice', 'europa'):
            for _ in range(int(5 * (XMAX - XMIN))):
                x = randx(cv.rng); y = horizon + 0.05 + cv.rng.random() * (0.95 - horizon - 0.05)
                rx = 0.03 + 0.05 * cv.rng.random(); ry = rx * 0.32
                cm = ell(x, y, rx, ry, soft=1.2)
                cv.mul(cm, 0.3)
                cv.add('#ffffff', sub(shift(cm, 0.0, 0.006), cm) * 0.25)
        if body in ('mars', 'titan', 'venus'):
            cv.over(bottom, np.clip(1 - np.abs(YN - horizon) / 0.07, 0, 1) * 0.5)


# ============================================================== ARCHITECTURE
STONE = '#ece4d2'
SAND = '#e3c07a'
BRICK = '#b5583c'
WOOD = '#8a5a34'
MARBLE = '#f2efe8'
GRANITE = '#8f8f96'
ADOBE = '#c98f5a'
GOLD = '#f1cc5a'
JADE = '#3fa38f'
SLATE = '#4a5568'
STEEL = '#b9c4d0'
GLASS = '#7fc8e8'
HULL = '#d6dde6'


def columns(cv, x0, x1, y0, y1, n=6, col=STONE, w=None):
    gap = (x1 - x0) / n
    w = w or gap * 0.52
    for i in range(n):
        x = x0 + gap * (i + 0.5)
        cv.shape(rrect(x - w / 2, y0, x + w / 2, y1, w * 0.2), col, bevel=w * 0.38, depth=1.4, shadow=0.25, sh_off=(0.012, 0.004))


def temple(cv, cx=0.5, base=0.80, w=0.74, h=0.62, n=6, col=STONE, tym='#b9a27a'):
    x0, x1 = cx - w / 2, cx + w / 2
    top = base - h
    cv.shape(rect(x0 - 0.03, base - 0.05, x1 + 0.03, base + 0.01), darken(col, 0.12), bevel=0.012)
    cv.shape(rect(x0, base - 0.10, x1, base - 0.045), col, bevel=0.012, shadow=0.2)
    columns(cv, x0 + 0.03, x1 - 0.03, top + h * 0.36, base - 0.095, n, col)
    cv.shape(rect(x0 - 0.01, top + h * 0.28, x1 + 0.01, top + h * 0.37), lighten(col, 0.1), bevel=0.012)
    cv.shape(poly([(x0 - 0.03, top + h * 0.285), (cx, top), (x1 + 0.03, top + h * 0.285)]), col, bevel=0.03, depth=1.2)
    cv.shape(poly([(x0 + 0.09, top + h * 0.245), (cx, top + h * 0.075), (x1 - 0.09, top + h * 0.245)]), tym, bevel=0.012, shadow=0, outline=0.3, gloss=0.1)


def pyramid(cv, cx=0.55, base=0.80, w=0.70, h=0.56, col=SAND, steps=0, cap=None, apex_shift=0.0):
    """Smooth (steps=0) or stepped pyramid with a lit and a shaded face."""
    ax = cx + apex_shift * w
    if steps:
        for i in range(steps):
            f0, f1 = i / steps, (i + 1) / steps
            ww = w * (1 - f0 * 0.86)
            y0, y1 = base - h * f0, base - h * f1
            m = rect(cx - ww / 2, y1, cx + ww / 2, y0 + 0.004)
            cv.shape(m, col, bevel=0.012, shadow=0.2, sh_off=(0.008, 0.012))
            cv.flat(rect(cx + ww * 0.12, y1, cx + ww / 2, y0 + 0.004) * m, darken(col, 0.3), 0.55)
        return
    cv.shape(poly([(cx - w / 2, base), (ax, base - h), (cx + w / 2, base)]), col, bevel=0.02, shadow=0.35)
    cv.shape(poly([(ax, base - h), (cx + w / 2, base), (cx + w * 0.14, base)]), darken(col, 0.32), bevel=0, shadow=0, outline=0)
    if cap:
        t = 0.10
        cv.shape(poly([(ax, base - h), (ax + w * t / 2, base - h * (1 - t)), (ax - w * t / 2, base - h * (1 - t))]), cap,
                 bevel=0.006, shadow=0, outline=0.3, gloss=0.6)


def dome(cv, cx, cy, rx, ry=None, col=JADE, finial=GOLD, gloss=0.5, ribs=0):
    """Half-dome whose flat base sits at y = cy."""
    ry = ry or rx
    m = ell(cx, cy, rx, ry) * band(-1, cy + 0.003)
    cv.shape(m, col, bevel=min(rx, ry) * 0.33, depth=1.5, gloss=gloss)
    if ribs:
        rm = Z()
        for i in range(1, ribs):
            t = -1 + 2 * i / ribs
            rm = union(rm, arc(cx, cy, abs(t) * rx, ry, 180, 360, 0.006))
        cv.mul(rm * m, 0.3)
    if finial is not None:
        cv.shape(rect(cx - 0.012, cy - ry - 0.07, cx + 0.012, cy - ry + 0.012), finial, bevel=0.008, shadow=0)
        cv.shape(ell(cx, cy - ry - 0.075, 0.026), finial, bevel=0.018, gloss=0.8, shadow=0)


def tower(cv, cx, base, h, w, col=STONE, roof='cone', roofcol=BRICK, windows=1, crenel=False):
    top = base - h
    cv.shape(rect(cx - w / 2, top, cx + w / 2, base), col, bevel=w * 0.3, depth=1.2)
    if crenel or roof == 'crenel':
        n = 3
        tw = w * 1.25
        cv.shape(rect(cx - tw / 2, top - 0.012, cx + tw / 2, top + 0.03), col, bevel=0.01)
        for i in range(n):
            x = cx - tw / 2 + tw * (i + 0.5) / n
            cv.shape(rect(x - tw / n * 0.3, top - 0.05, x + tw / n * 0.3, top - 0.008), col, bevel=0.008, shadow=0)
    if roof == 'cone':
        cv.shape(poly([(cx - w * 0.72, top + 0.006), (cx, top - w * 1.5), (cx + w * 0.72, top + 0.006)]), roofcol, bevel=w * 0.25)
    elif roof == 'onion':
        cv.shape(union(ell(cx, top - w * 0.42, w * 0.62, w * 0.55), poly([(cx - w * 0.2, top - w * 0.8), (cx, top - w * 1.5), (cx + w * 0.2, top - w * 0.8)])),
                 roofcol, bevel=w * 0.28, gloss=0.6)
    elif roof == 'flat':
        cv.shape(rect(cx - w * 0.62, top - 0.02, cx + w * 0.62, top + 0.012), darken(col, 0.1), bevel=0.01)
    elif roof == 'spire':
        cv.shape(poly([(cx - w * 0.5, top + 0.006), (cx, top - w * 3.0), (cx + w * 0.5, top + 0.006)]), roofcol, bevel=w * 0.2)
    for i in range(windows):
        y = top + h * (0.22 + 0.5 * i / max(1, windows))
        cv.shape(union(rect(cx - w * 0.14, y, cx + w * 0.14, y + w * 0.5), ell(cx, y, w * 0.14)), '#2a2233', bevel=0.004, shadow=0, gloss=0, outline=0)


def wall(cv, x0, x1, base, h, col=STONE, n=7, gate=False, gatecol='#3b2a25'):
    top = base - h
    cv.shape(rect(x0, top, x1, base), col, bevel=0.016)
    g = (x1 - x0) / n
    for i in range(n):
        x = x0 + g * (i + 0.5)
        cv.shape(rect(x - g * 0.3, top - h * 0.22, x + g * 0.3, top + 0.006), col, bevel=0.008, shadow=0)
    if gate:
        cx = (x0 + x1) / 2
        gw = min(0.09, (x1 - x0) * 0.14)
        cv.shape(union(rect(cx - gw, base - h * 0.55, cx + gw, base), ell(cx, base - h * 0.55, gw)), gatecol, bevel=0.01, shadow=0, gloss=0)


def arch(cv, cx, base, w, h, col=STONE, thick=0.26, inner='#00000000'):
    """Free-standing triumphal arch / gate."""
    body = rect(cx - w / 2, base - h, cx + w / 2, base)
    ow = w * (1 - 2 * thick)
    hole = union(rect(cx - ow / 2, base - h * 0.52, cx + ow / 2, base + 0.01), ell(cx, base - h * 0.52, ow / 2))
    cv.shape(sub(body, hole), col, bevel=0.022)
    cv.shape(rect(cx - w * 0.56, base - h - 0.035, cx + w * 0.56, base - h + 0.012), lighten(col, 0.08), bevel=0.012)


def obelisk(cv, cx, base, h, w=0.07, col=GRANITE, cap=GOLD):
    cv.shape(poly([(cx - w / 2, base), (cx - w * 0.3, base - h * 0.86), (cx + w * 0.3, base - h * 0.86), (cx + w / 2, base)]), col, bevel=w * 0.3)
    cv.shape(poly([(cx - w * 0.3, base - h * 0.86), (cx, base - h), (cx + w * 0.3, base - h * 0.86)]), cap, bevel=0.008, gloss=0.7, shadow=0)


def pagoda(cv, cx, base, w=0.42, tiers=4, wallc='#b33a2c', roofc='#2f3a4a', th=0.12):
    for i in range(tiers):
        f = 1 - i * 0.15
        y1 = base - i * th
        y0 = y1 - th * 0.58
        ww = w * f
        cv.shape(rect(cx - ww * 0.36, y0, cx + ww * 0.36, y1), wallc, bevel=0.012, shadow=0.2)
        cv.shape(poly([(cx - ww * 0.62, y0 + 0.012), (cx - ww * 0.5, y0 - th * 0.22), (cx - ww * 0.3, y0 - th * 0.36), (cx + ww * 0.3, y0 - th * 0.36),
                       (cx + ww * 0.5, y0 - th * 0.22), (cx + ww * 0.62, y0 + 0.012)]), roofc, bevel=0.014)
    top = base - tiers * th
    cv.shape(poly([(cx - 0.012, top + th * 0.2), (cx, top - th * 0.75), (cx + 0.012, top + th * 0.2)]), GOLD, bevel=0.005, shadow=0, gloss=0.7)


def stupa(cv, cx, base, s=0.5, col=MARBLE, gold=GOLD):
    cv.shape(rect(cx - s * 0.56, base - s * 0.14, cx + s * 0.56, base), darken(col, 0.1), bevel=0.012)
    cv.shape(rect(cx - s * 0.46, base - s * 0.26, cx + s * 0.46, base - s * 0.13), col, bevel=0.012)
    dome(cv, cx, base - s * 0.25, s * 0.38, s * 0.36, col, finial=None, gloss=0.3)
    cv.shape(rect(cx - s * 0.09, base - s * 0.72, cx + s * 0.09, base - s * 0.59), gold, bevel=0.01)
    cv.shape(poly([(cx - s * 0.07, base - s * 0.71), (cx, base - s * 1.12), (cx + s * 0.07, base - s * 0.71)]), gold, bevel=0.012, gloss=0.7)


def hut(cv, cx, base, s=0.3, wallc=ADOBE, roofc='#b8914a', door=True):
    cv.shape(rect(cx - s * 0.42, base - s * 0.42, cx + s * 0.42, base), wallc, bevel=0.016)
    cv.shape(poly([(cx - s * 0.62, base - s * 0.38), (cx, base - s), (cx + s * 0.62, base - s * 0.38)]), roofc, bevel=0.025, depth=1.3)
    if door:
        cv.shape(rect(cx - s * 0.1, base - s * 0.28, cx + s * 0.1, base), '#2f1f18', bevel=0.004, shadow=0, gloss=0, outline=0)


def tent(cv, cx, base, s=0.3, col='#c9a877', dark='#3a2a1c'):
    cv.shape(poly([(cx - s * 0.6, base), (cx, base - s), (cx + s * 0.6, base)]), col, bevel=0.02)
    cv.shape(poly([(cx - s * 0.12, base), (cx, base - s * 0.5), (cx + s * 0.12, base)]), dark, bevel=0, shadow=0, outline=0)
    cv.shape(line([(cx - s * 0.08, base - s * 1.12), (cx + s * 0.06, base - s * 0.9)], 0.008), dark, bevel=0, shadow=0, outline=0)
    cv.shape(line([(cx + s * 0.08, base - s * 1.12), (cx - s * 0.06, base - s * 0.9)], 0.008), dark, bevel=0, shadow=0, outline=0)


def trilithon(cv, cx, base, s=0.22, col=GRANITE):
    cv.shape(rect(cx - s * 0.5, base - s, cx - s * 0.2, base), col, bevel=0.016)
    cv.shape(rect(cx + s * 0.2, base - s, cx + s * 0.5, base), col, bevel=0.016)
    cv.shape(rrect(cx - s * 0.62, base - s * 1.22, cx + s * 0.62, base - s * 0.96, 0.01), lighten(col, 0.06), bevel=0.016)


def bridge(cv, x0, x1, deck=0.6, base=0.86, n=4, col=STONE, thick=0.05):
    """Arched masonry bridge / aqueduct."""
    body = rect(x0, deck, x1, base)
    g = (x1 - x0) / n
    holes = Z()
    for i in range(n):
        cx = x0 + g * (i + 0.5)
        rw = g * 0.36
        holes = union(holes, rect(cx - rw, deck + thick + rw, cx + rw, base + 0.02), ell(cx, deck + thick + rw, rw))
    cv.shape(sub(body, holes), col, bevel=0.014)
    cv.shape(rect(x0 - 0.01, deck - 0.02, x1 + 0.01, deck + 0.012), lighten(col, 0.08), bevel=0.008)


def suspension_bridge(cv, x0=0.06, x1=0.94, deck=0.66, tower_h=0.36, col='#c8452c'):
    t1, t2 = x0 + (x1 - x0) * 0.27, x0 + (x1 - x0) * 0.73
    top = deck - tower_h
    cab = Z()
    for (a, b) in ((x0, t1), (t1, t2), (t2, x1)):
        pts = []
        for i in range(13):
            t = i / 12.0
            x = a + (b - a) * t
            sag = (deck - 0.03 - top) * (1 - (2 * t - 1) ** 2) if (a == t1) else (deck - 0.03 - top) * (t if b == t1 else 1 - t) ** 1.0
            y = top + sag if a == t1 else (top + (deck - 0.03 - top) * (1 - t) if b == t1 else top + (deck - 0.03 - top) * t)
            pts.append((x, y))
        cab = union(cab, line(pts, 0.012))
    for i in range(1, 16):
        x = x0 + (x1 - x0) * i / 16.0
        cab = union(cab, rect(x - 0.003, top + 0.02, x + 0.003, deck) * (YN > 0))
    cv.shape(rect(x0, deck, x1, deck + 0.035), col, bevel=0.01)
    cv.shape(cab * (1 - band(deck, 2)), darken(col, 0.1), bevel=0.004, shadow=0.15, outline=0.35, ow=0.006)
    for t in (t1, t2):
        cv.shape(rect(t - 0.022, top - 0.02, t + 0.022, deck + 0.14), col, bevel=0.012)
        cv.shape(rect(t - 0.035, top - 0.03, t + 0.035, top), lighten(col, 0.1), bevel=0.008, shadow=0)


def lighthouse(cv, cx, base, h=0.6, w=0.13, col='#f2efe8', stripe='#c0392b', beam=True):
    top = base - h
    body = poly([(cx - w / 2, base), (cx - w * 0.3, top + h * 0.16), (cx + w * 0.3, top + h * 0.16), (cx + w / 2, base)])
    if beam:
        bm = poly([(cx, top + h * 0.09), (cx - 0.9, top - 0.16), (cx - 0.9, top + 0.22)])
        cv.add('#fff3b0', blur(bm, 0.012) * 0.5)
    cv.shape(body, col, bevel=w * 0.3, depth=1.3)
    for k in (0.35, 0.62):
        cv.flat(band(top + h * k, top + h * (k + 0.11)) * body, stripe, 0.85)
    cv.shape(rect(cx - w * 0.42, top + h * 0.13, cx + w * 0.42, top + h * 0.17), SLATE, bevel=0.006)
    cv.shape(rect(cx - w * 0.24, top + h * 0.04, cx + w * 0.24, top + h * 0.135), '#ffe98a', bevel=0.006, gloss=0.8)
    cv.glow(ell(cx, top + h * 0.09, w * 0.3), '#fff3b0', 0.04, 0.9)
    cv.shape(poly([(cx - w * 0.32, top + h * 0.045), (cx, top - h * 0.04), (cx + w * 0.32, top + h * 0.045)]), stripe, bevel=0.01)


def castle(cv, cx=0.5, base=0.82, w=0.72, h=0.36, col=GRANITE, roofc=BRICK, flag='#c0392b'):
    wall(cv, cx - w * 0.36, cx + w * 0.36, base, h * 0.6, col, n=5, gate=True)
    for sx in (-1, 1):
        tower(cv, cx + sx * w * 0.42, base, h, w * 0.2, col, roof='cone', roofcol=roofc)
    tower(cv, cx, base - h * 0.55, h * 0.75, w * 0.2, lighten(col, 0.06), roof='cone', roofcol=roofc)
    top = base - h * 0.55 - h * 0.75 - w * 0.2 * 1.5
    cv.shape(rect(cx - 0.004, top - 0.08, cx + 0.004, top + 0.01), '#3a3a3a', bevel=0, shadow=0, outline=0)
    cv.shape(poly([(cx, top - 0.08), (cx + 0.08, top - 0.055), (cx, top - 0.03)]), flag, bevel=0.006, shadow=0)


def factory(cv, cx=0.5, base=0.84, w=0.74, h=0.30, col=BRICK, stacks=2, smoke=True):
    x0, x1 = cx - w / 2, cx + w / 2
    for i in range(stacks):
        sx = x0 + w * (0.14 + 0.2 * i)
        sh = h * (1.9 - 0.25 * i)
        if smoke:
            puff(cv, sx + 0.02, base - sh - 0.03, 0.09, n=5, drift=(0.05, -0.05))
        cv.shape(poly([(sx - 0.036, base), (sx - 0.026, base - sh), (sx + 0.026, base - sh), (sx + 0.036, base)]), darken(col, 0.1), bevel=0.012)
        cv.shape(rect(sx - 0.032, base - sh - 0.012, sx + 0.032, base - sh + 0.012), SLATE, bevel=0.006, shadow=0)
    cv.shape(rect(x0, base - h * 0.62, x1, base), col, bevel=0.014)
    n = 4
    for i in range(n):
        a = x0 + w * 0.42 + (w * 0.58) * i / n
        b = a + w * 0.58 / n
        cv.shape(poly([(a, base - h * 0.6), (a, base - h), (b, base - h * 0.6)]), SLATE, bevel=0.01, shadow=0.15)
    for i in range(5):
        x = x0 + w * (0.1 + 0.18 * i)
        cv.shape(rect(x, base - h * 0.42, x + w * 0.09, base - h * 0.2), '#ffd98a', bevel=0.004, shadow=0, gloss=0.5, outline=0.4, ow=0.006)


def puff(cv, x, y, s=0.08, n=5, col='#e6e2dc', drift=(0.04, -0.045), a=0.8):
    m = Z()
    for i in range(n):
        m = union(m, ell(x + drift[0] * i + (cv.rng.random() - 0.5) * s * 0.4, y + drift[1] * i, s * (0.45 + 0.14 * i), soft=3.0))
    cv.over(col, m * a * 0.85)
    cv.mul(shift(m, 0.01, 0.014) * (1 - m), 0.12)


def skyline(cv, base=0.84, x0=0.10, x1=0.90, n=7, hmin=0.18, hmax=0.56, col='#4a6a8a', lit='#ffe9a0', night=False):
    xs = np.linspace(x0, x1, n + 1)
    hs = hmin + (hmax - hmin) * cv.rng.random(n)
    hs[n // 2] = hmax
    for i in np.argsort(hs):
        a, b = xs[i] + 0.004, xs[i + 1] - 0.004
        top = base - hs[i]
        c = mix(col, lighten(col, 0.25), cv.rng.random())
        m = rect(a, top, b, base)
        cv.shape(m, c, bevel=0.012, shadow=0.25, gloss=0.3)
        rows = int(hs[i] / 0.045)
        wm = Z()
        for r_ in range(rows):
            for c_ in range(3):
                if cv.rng.random() < (0.75 if night else 0.45):
                    wx = a + (b - a) * (0.18 + 0.27 * c_)
                    wy = top + 0.02 + r_ * 0.045
                    wm = union(wm, rect(wx, wy, wx + (b - a) * 0.16, wy + 0.02, soft=0.4))
        cv.over(lit if night else lighten(c, 0.55), wm * m * (0.95 if night else 0.6))
    return hs


def tree(cv, cx, base, s=0.2, kind='round', leaf='#3f8a3c', trunk=WOOD):
    if kind == 'pine':
        cv.shape(rect(cx - s * 0.05, base - s * 0.25, cx + s * 0.05, base), trunk, bevel=0.006, shadow=0.15)
        for i in range(3):
            y = base - s * (0.2 + 0.25 * i)
            ww = s * (0.38 - 0.08 * i)
            cv.shape(poly([(cx - ww, y), (cx, y - s * 0.42), (cx + ww, y)]), leaf, bevel=0.014, shadow=0.15)
    elif kind == 'palm':
        cv.shape(line([(cx, base), (cx + s * 0.06, base - s * 0.5), (cx - s * 0.02, base - s * 0.85)], s * 0.07), trunk, bevel=0.006, shadow=0.15)
        tx, ty = cx - s * 0.02, base - s * 0.85
        for a in (-160, -125, -90, -55, -20, 10, 190):
            ex, ey = tx + s * 0.42 * math.cos(math.radians(a)), ty + s * 0.42 * math.sin(math.radians(a)) + s * 0.1
            mx, my = tx + s * 0.26 * math.cos(math.radians(a)), ty + s * 0.26 * math.sin(math.radians(a)) - s * 0.05
            cv.shape(line([(tx, ty), (mx, my), (ex, ey)], s * 0.075), leaf, bevel=0.006, shadow=0.1, outline=0.35, ow=0.006)
    else:
        cv.shape(rect(cx - s * 0.06, base - s * 0.45, cx + s * 0.06, base), trunk, bevel=0.006, shadow=0.15)
        m = union(ell(cx, base - s * 0.68, s * 0.34), ell(cx - s * 0.2, base - s * 0.52, s * 0.24), ell(cx + s * 0.2, base - s * 0.52, s * 0.24))
        cv.shape(m, leaf, bevel=0.03, depth=1.2, shadow=0.2)


def flame(cv, cx, base, s=0.2, glow=True):
    if glow:
        cv.glow(ell(cx, base - s * 0.4, s * 0.5), '#ff9a2c', s * 0.5, 0.8)
    outer = poly([(cx - s * 0.34, base), (cx - s * 0.4, base - s * 0.4), (cx - s * 0.16, base - s * 0.62), (cx - s * 0.08, base - s),
                  (cx + s * 0.18, base - s * 0.66), (cx + s * 0.22, base - s * 0.86), (cx + s * 0.42, base - s * 0.36), (cx + s * 0.32, base)], soft=2.0)
    cv.shape(outer, '#f0621c', bevel=s * 0.12, gloss=0.2, shadow=0, outline=0.35)
    cv.shape(poly([(cx - s * 0.2, base), (cx - s * 0.2, base - s * 0.3), (cx, base - s * 0.62), (cx + s * 0.2, base - s * 0.3), (cx + s * 0.18, base)], soft=2.0),
             '#ffd23a', bevel=s * 0.08, gloss=0.3, shadow=0, outline=0)
    cv.flat(ell(cx, base - s * 0.14, s * 0.1, s * 0.16, soft=2.0), '#fff8d0', 0.9)


def figure(cx, base, s=0.3):
    """Mask of a simple standing human figure (statue / colossus)."""
    head = ell(cx, base - s * 0.9, s * 0.09)
    torso = poly([(cx - s * 0.15, base - s * 0.78), (cx + s * 0.15, base - s * 0.78), (cx + s * 0.11, base - s * 0.4), (cx - s * 0.11, base - s * 0.4)])
    legs = poly([(cx - s * 0.11, base - s * 0.42), (cx + s * 0.11, base - s * 0.42), (cx + s * 0.13, base), (cx + s * 0.02, base),
                 (cx, base - s * 0.3), (cx - s * 0.02, base), (cx - s * 0.13, base)])
    return union(head, torso, legs)


def gear(cx, cy, r, teeth=10, hole=0.32):
    m = ell(cx, cy, r * 0.8)
    for i in range(teeth):
        a = 2 * math.pi * i / teeth
        m = union(m, rot(rect(cx - r * 0.13, cy - r, cx + r * 0.13, cy - r * 0.6), math.degrees(a), cx, cy))
    return sub(m, ell(cx, cy, r * hole))


# ============================================================== SPACE HARDWARE
def ring_station(cv, cx, cy, s=0.34, tilt=0, col=HULL, lights='#ffe9a0', glowc='#9fe8ff'):
    """Wheel habitat seen at an angle."""
    rx, ry = s / 2, s / 4.2
    cv.glow(ell(cx, cy, rx * 0.9, ry * 1.2), glowc, 0.05, 0.3)
    tor = rot(sub(ell(cx, cy, rx, ry), ell(cx, cy, rx * 0.68, ry * 0.55)), tilt, cx, cy)
    spoke = rot(union(rect(cx - rx * 0.86, cy - 0.007, cx + rx * 0.86, cy + 0.007)), tilt, cx, cy)
    cv.shape(spoke, darken(col, 0.3), bevel=0.004, shadow=0, outline=0.3, ow=0.006)
    cv.shape(tor, col, bevel=s * 0.06, depth=1.5, gloss=0.6)
    cv.shape(rot(ell(cx, cy, rx * 0.24, ry * 0.34), tilt, cx, cy), lighten(col, 0.3), bevel=0.014, gloss=0.7)
    for a in range(0, 360, 45):
        x = cx + rx * 0.84 * math.cos(math.radians(a))
        y = cy + ry * 0.78 * math.sin(math.radians(a))
        ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        px, py = cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca
        cv.add(lights, ell(px, py, 0.008, soft=1.2))


def cylinder_hab(cv, cx, cy, s=0.5, tilt=-25, col=HULL, strip=GLASS):
    """O'Neill-style cylinder with window strips."""
    L, W = s, s * 0.34
    body = rrect(cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2, W * 0.45)
    bm = rot(body, tilt, cx, cy)
    cv.shape(bm, col, bevel=W * 0.42, depth=1.6, gloss=0.6)
    strips = Z()
    for k in (-0.22, 0.12):
        strips = union(strips, rect(cx - L * 0.36, cy + W * k, cx + L * 0.36, cy + W * (k + 0.12)))
    cv.over(strip, rot(strips, tilt, cx, cy) * bm * 0.85)
    cap = rot(ell(cx + L / 2 - W * 0.12, cy, W * 0.16, W * 0.42), tilt, cx, cy)
    cv.shape(cap, darken(col, 0.25), bevel=0.01, shadow=0)


def satellite(cv, cx, cy, s=0.8, ang=-20, body=GOLD, panel='#2a4fb3'):
    w = s
    arm = rot(rect(cx - w * 0.33, cy - 0.01, cx + w * 0.33, cy + 0.01), ang, cx, cy)
    p1 = rot(rect(cx - w * 0.5, cy - w * 0.07, cx - w * 0.165, cy + w * 0.07), ang, cx, cy)
    p2 = rot(rect(cx + w * 0.165, cy - w * 0.07, cx + w * 0.5, cy + w * 0.07), ang, cx, cy)
    cv.shape(arm, '#9aa4b0', bevel=0.006, shadow=0.2)
    for pm in (p1, p2):
        cv.shape(pm, panel, bevel=0.01, gloss=0.6, shadow=0.3)
    grid = Z()
    for k in range(1, 5):
        for sgn in (-1, 1):
            x = cx + sgn * (w * 0.165 + k * w * 0.067)
            grid = union(grid, rot(rect(x - 0.002, cy - w * 0.07, x + 0.002, cy + w * 0.07), ang, cx, cy))
    cv.over(lighten(panel, 0.5), grid * union(p1, p2) * 0.7)
    cv.shape(rot(rrect(cx - w * 0.125, cy - w * 0.1, cx + w * 0.125, cy + w * 0.1, 0.02), ang, cx, cy), body, bevel=0.02, gloss=0.6)
    cv.shape(rot(rect(cx - 0.005, cy - w * 0.19, cx + 0.005, cy - w * 0.09), ang, cx, cy), '#aeb6c0', bevel=0.004, shadow=0)
    cv.shape(rot(ell(cx, cy - w * 0.2, w * 0.095, w * 0.04), ang, cx, cy), '#eef2f6', bevel=0.012, gloss=0.5)


def dish(cv, cx, base, s=0.4, col='#eef2f6', ang=-35):
    """Radio telescope on a pedestal."""
    cv.shape(poly([(cx - s * 0.16, base), (cx - s * 0.05, base - s * 0.42), (cx + s * 0.05, base - s * 0.42), (cx + s * 0.16, base)]), STEEL, bevel=0.012)
    px, py = cx, base - s * 0.5
    bowl = sub(ell(px, py, s * 0.5, s * 0.5), shift(ell(px, py, s * 0.56, s * 0.56), 0, -s * 0.30))
    cv.shape(rot(bowl, ang, px, py), col, bevel=0.03, depth=1.4, gloss=0.5)
    fx, fy = px + s * 0.26 * math.sin(math.radians(-ang)), py - s * 0.26 * math.cos(math.radians(-ang)) * 1.0
    cv.shape(line([(px - s * 0.2 * math.cos(math.radians(ang)), py - s * 0.2 * math.sin(math.radians(ang))), (fx, fy),
                   (px + s * 0.2 * math.cos(math.radians(ang)), py + s * 0.2 * math.sin(math.radians(ang)))], 0.008), STEEL, bevel=0.003, shadow=0, outline=0.3, ow=0.005)
    cv.shape(ell(fx, fy, 0.018), '#ffcf5a', bevel=0.008, gloss=0.8, shadow=0)


def rocket(cv, cx, base, s=0.6, col='#f2f2f2', trim='#c0392b', exhaust=False):
    w = s * 0.2
    top = base - s
    if exhaust:
        flame(cv, cx, base + s * 0.28, s * 0.3)
    body = union(rect(cx - w / 2, top + s * 0.25, cx + w / 2, base - s * 0.06), ell(cx, top + s * 0.27, w / 2, s * 0.27) * band(-1, top + s * 0.28))
    for sx in (-1, 1):
        cv.shape(poly([(cx + sx * w * 0.45, base - s * 0.3), (cx + sx * w * 1.25, base), (cx + sx * w * 0.45, base - s * 0.06)]), trim, bevel=0.012)
    cv.shape(body, col, bevel=w * 0.36, depth=1.5, gloss=0.6)
    cv.flat(band(top, top + s * 0.16) * body, trim, 0.9)
    cv.flat(band(base - s * 0.38, base - s * 0.33) * body, trim, 0.9)
    cv.shape(ell(cx, top + s * 0.36, w * 0.24), GLASS, bevel=0.008, gloss=0.8, shadow=0, outline=0.5, ow=0.006)
    cv.shape(poly([(cx - w * 0.36, base - s * 0.06), (cx + w * 0.36, base - s * 0.06), (cx + w * 0.5, base), (cx - w * 0.5, base)]), SLATE, bevel=0.008, shadow=0)


def aerostat(cv, cx, cy, s=0.4, col='#f0e6d2', gond=STEEL, glowc='#ffe9a0'):
    """Floating cloud-city: lens envelope with a gondola of lit decks beneath."""
    cv.shape(ell(cx, cy, s * 0.5, s * 0.2), col, bevel=s * 0.14, depth=1.5, gloss=0.5)
    cv.mul(arc(cx, cy, s * 0.5, s * 0.2, 0, 180, 0.006) * 0, 0)
    g = poly([(cx - s * 0.24, cy + s * 0.16), (cx + s * 0.24, cy + s * 0.16), (cx + s * 0.13, cy + s * 0.36), (cx - s * 0.13, cy + s * 0.36)])
    cv.shape(g, gond, bevel=0.012, gloss=0.4)
    for i in range(5):
        cv.add(glowc, ell(cx - s * 0.14 + i * s * 0.07, cy + s * 0.235, 0.008, soft=1.0))
    cv.shape(line([(cx, cy + s * 0.36), (cx, cy + s * 0.5)], 0.008), gond, bevel=0.003, shadow=0, outline=0.3, ow=0.005)


def dome_hab(cv, cx, base, s=0.44, glass=GLASS, inner='#3f8a4a', rim=STEEL, lights=True):
    """Pressurised glass dome on a surface, with greenery / buildings inside."""
    rx, ry = s / 2, s * 0.42
    m = ell(cx, base, rx, ry) * band(-1, base + 0.003)
    cv.flat(m, darken(inner, 0.35), 0.9)
    cv.flat(ell(cx, base + ry * 0.2, rx * 0.9, ry * 0.5) * m, inner, 0.95)
    for i in range(4):
        x = cx - rx * 0.55 + i * rx * 0.36
        hh = ry * (0.3 + 0.35 * cv.rng.random())
        cv.flat(rect(x, base - hh, x + rx * 0.2, base) * m, lighten(SLATE, 0.3), 0.95)
        if lights:
            cv.add('#ffe9a0', rect(x + rx * 0.05, base - hh * 0.8, x + rx * 0.1, base - hh * 0.6, soft=0.8) * m)
    gm = Z()
    for k in (0.33, 0.66, 1.0):
        gm = union(gm, arc(cx, base, rx * k, ry, 180, 360, 0.005))
    gm = union(gm, arc(cx, base, rx, ry * 0.5, 180, 360, 0.005))
    cv.add('#ffffff', gm * m * 0.35)
    hl = ell(cx - rx * 0.3, base - ry * 0.55, rx * 0.3, ry * 0.18, soft=4.0)
    cv.add('#ffffff', hl * m * 0.45)
    edge = sub(ell(cx, base, rx + 0.008, ry + 0.008), ell(cx, base, rx - 0.004, ry - 0.004)) * band(-1, base + 0.003)
    cv.shape(edge, lighten(glass, 0.4), bevel=0.004, shadow=0.2, outline=0.4, ow=0.006, gloss=0.6)
    cv.shape(rect(cx - rx - 0.02, base - 0.008, cx + rx + 0.02, base + 0.026), rim, bevel=0.01)


def mast(cv, cx, base, h=0.5, col=STEEL, beacon='#ff5a4a'):
    """Lattice antenna / drilling derrick."""
    m = union(line([(cx - h * 0.16, base), (cx, base - h)], 0.012), line([(cx + h * 0.16, base), (cx, base - h)], 0.012))
    for k in (0.25, 0.5, 0.72):
        ww = h * 0.16 * (1 - k)
        m = union(m, line([(cx - ww, base - h * k), (cx + ww, base - h * k)], 0.008))
        m = union(m, line([(cx - ww, base - h * k), (cx + h * 0.16 * (1 - k + 0.25), base - h * (k - 0.25))], 0.006))
    cv.shape(m, col, bevel=0.004, shadow=0.2, outline=0.45, ow=0.007)
    if beacon:
        cv.glow(ell(cx, base - h, 0.02), beacon, 0.03, 0.9)
        cv.shape(ell(cx, base - h, 0.016), beacon, bevel=0.006, gloss=0.8, shadow=0)


def tank(cv, cx, base, s=0.2, col=STEEL, stripe='#e0a030'):
    """Spherical storage tank on legs."""
    cv.shape(union(rect(cx - s * 0.36, base - s * 0.3, cx - s * 0.28, base), rect(cx + s * 0.28, base - s * 0.3, cx + s * 0.36, base)), SLATE, bevel=0.004, shadow=0.15)
    m = ell(cx, base - s * 0.55, s * 0.46)
    cv.shape(m, col, bevel=s * 0.3, depth=1.5, gloss=0.6)
    cv.flat(band(base - s * 0.62, base - s * 0.5) * m, stripe, 0.85)


def crystal(cv, cx, base, s=0.3, col='#7fe0ff', n=3):
    offs = [(-0.2, 0.75, -14), (0.0, 1.0, 0), (0.22, 0.68, 16)][:n] if n <= 3 else [(-0.3, 0.6, -22), (-0.12, 0.85, -8), (0.06, 1.0, 4), (0.26, 0.7, 18)]
    for (ox, hh, an) in offs:
        x = cx + ox * s
        w = s * 0.17
        m = poly([(x - w, base), (x - w, base - s * hh * 0.72), (x, base - s * hh), (x + w, base - s * hh * 0.72), (x + w, base)])
        m = rot(m, an, x, base)
        cv.shape(m, col, bevel=w * 0.5, depth=1.6, gloss=0.8)
        cv.add('#ffffff', rot(rect(x - w * 0.5, base - s * hh * 0.7, x - w * 0.2, base - s * 0.1), an, x, base) * 0.25)


def token(cv, col='#3a4a6a', rim='gold', r=0.40):
    """Round medallion backdrop used for resource icons. Draw the emblem at centre afterwards."""
    cols = {'gold': ('#f6d77a', '#b07a1c'), 'silver': ('#e6ecf2', '#7c8794'), 'steel': ('#9db0c4', '#3f4f61'), 'cyan': ('#7fe6ff', '#0d7fa3'),
            'violet': ('#c9a6ff', '#6a3fc0'), 'copper': ('#f0a878', '#8a4520'), 'jade': ('#9be8b5', '#1f7a4a')}[rim]
    cv.mul(blur(shift(ell(0.5, 0.5, r + 0.05), 0.012, 0.02), 0.03), 0.5)
    cv.shape(ell(0.5, 0.5, r + 0.055), agrad(cols[0], cols[1], 55), bevel=0.03, depth=1.4, gloss=0.6, shadow=0, grad=0)
    disc = ell(0.5, 0.5, r)
    cv.shape(disc, rgrad(0.42, 0.38, 0.6, lighten(col, 0.25), darken(col, 0.35)), bevel=0.02, depth=-0.9, gloss=0.0, shadow=0, outline=0.5, grad=0)
    return disc


# December 2026: skies, ground, water, trees, fire and smoke are drawn by kit_scenery.py (same names, arguments and random
# numbers); the older versions above stay as the reference for what every scene expects of them.
from kit_scenery import (SKIES, sky, land, sea, hills, mountains, tree, flame, puff)          # noqa: E402,F401
from kit_planets import (space, stars, planet, rays)                                              # noqa: E402,F401
from kit_people import statue as figure                                                          # noqa: E402,F401
from kit_props import (surface, interior, parchment, tent, columns, wall, hut)                              # noqa: E402,F401
