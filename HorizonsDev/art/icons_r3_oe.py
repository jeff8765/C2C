"""Horizons round 3 "Orbitals" - random-event pictures (256 px, `event` mode) for batch OE: life in cities that float
in space, most of them seen from INSIDE a spinning habitat.

The signature view is drawn by `habitat()`: a per-pixel ray cast of the inside of a cylinder seen along its axis, so
the land curves up on both sides, closes overhead and converges on the far end cap; texture (fields, woods, water,
towns, window strips with ribs) is laid out in cylinder coordinates and fades into haze with distance.  `hproj()` /
`wproj()` / `axis_pt()` put sprites (houses, towers, lanterns, clouds, flyers) at the right place and size in that view.

Render:  PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_ev import (rects, lines, ells, polys, hmask, vmask, rmask, thin, rim, bez, ribbon, sag, sparkles,
                         fig, head, person, sitter)
import kit_people as KP

ICONS = {}


# ============================================================== texture-space noise (periodic around the cylinder)
def _h(ix, iy, seed):
    h = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + int(seed) * 1442695041) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = h ^ (h >> 16)
    return (h & 0xffff).astype(np.float32) / 65535.0


def pnoise(a, v, pa, sv, seed):
    """Value noise over (a = fraction round the cylinder, periodic with pa cells; v = distance along it, sv cells/unit)."""
    x = a * pa
    y = v * sv
    x0 = np.floor(x)
    y0 = np.floor(y)
    fx = x - x0
    fy = y - y0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    ix = x0.astype(np.int64) % pa
    ix1 = (ix + 1) % pa
    iy = y0.astype(np.int64)
    n00, n10 = _h(ix, iy, seed), _h(ix1, iy, seed)
    n01, n11 = _h(ix, iy + 1, seed), _h(ix1, iy + 1, seed)
    return (n00 * (1 - fx) + n10 * fx) * (1 - fy) + (n01 * (1 - fx) + n11 * fx) * fy


def fbm(a, v, pa, sv, seed, octaves=3):
    out = 0.0
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        out = out + amp * pnoise(a, v, pa * 2 ** o, sv * 2 ** o, seed + 101 * o)
        tot += amp
        amp *= 0.5
    return out / tot


def cells(a, v, na, sv, seed):
    """Cell grid: (random 0..1 per cell, second random, frac across, frac along)."""
    x = a * na
    y = v * sv
    ix = np.floor(x).astype(np.int64)
    iy = np.floor(y).astype(np.int64)
    return _h(ix % na, iy, seed), _h(ix % na, iy, seed + 7), x - np.floor(x), y - np.floor(y)


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ============================================================== palettes for the inside view
HPAL = {
    'day': dict(haze='#cfe0ee', win='#f2f8ff', win2='#9fc8ec', tint=(1.0, 1.0, 1.0), grass='#6fa84a',
                fields=('#8cc04c', '#c9c464', '#a6cc5a', '#6c9c3c', '#d8bc64', '#9ab84a'), forest='#2f6a34',
                water='#3f8cc4', roofs=('#c8664a', '#ece4d4', '#a8b0b8', '#d89c5c', '#6a9cac', '#e8d0a0'),
                street='#d6d0c4', park='#5f9c48', cap='#b8c8d8'),
    'gold': dict(haze='#f2d4a0', win='#fff4d0', win2='#f8d890', tint=(1.1, 0.98, 0.82), grass='#7aa848',
                 fields=('#9cc04c', '#d8c060', '#b4c858', '#7c9c3c', '#e4b858', '#a8b848'), forest='#36603a',
                 water='#4a90b8', roofs=('#c8664a', '#f0e0c8', '#b0a8a0', '#d89c5c', '#7a9ca0', '#ecd0a0'),
                 street='#e0d0b4', park='#6a9c48', cap='#d8c0a0'),
    'evening': dict(haze='#e89a6a', win='#ffd8a0', win2='#f0906a', tint=(1.12, 0.84, 0.66), grass='#6a9a46',
                    fields=('#8cb048', '#c8a858', '#a0b450', '#6c903c', '#d0a050', '#90a848'), forest='#2c5232',
                    water='#5a7ca8', roofs=('#b85a44', '#e8d4bc', '#988c90', '#c88a50', '#6a8c98', '#dcc09a'),
                    street='#d8c0a0', park='#5a8a44', cap='#c89878'),
    'night': dict(haze='#1c2648', win='#0a1030', win2='#16245a', tint=(0.2, 0.25, 0.4), grass='#6fa84a',
                  fields=('#8cc04c', '#c9c464', '#a6cc5a', '#6c9c3c', '#d8bc64', '#9ab84a'), forest='#2f6a34',
                  water='#2a4a8c', roofs=('#c8664a', '#ece4d4', '#a8b0b8', '#d89c5c', '#6a9cac', '#e8d0a0'),
                  street='#d6d0c4', park='#5f9c48', cap='#2a3458', lights='#ffb85a'),
    'silver': dict(haze='#c4ced2', win='#e4ecf0', win2='#b0c0c8', tint=(0.86, 0.92, 0.94), grass='#5fa84e',
                   fields=('#6cb850', '#a8c060', '#88c058', '#509a44', '#b8b868', '#78b04c'), forest='#24603a',
                   water='#4a88a8', roofs=('#b8604a', '#dce0e0', '#98a4ac', '#c89068', '#5c94a4', '#d4ccb4'),
                   street='#c8ccc8', park='#4f9c4a', cap='#b0bcc4'),
    'wild': dict(haze='#e6cc98', win='#fff0c4', win2='#f0d090', tint=(1.08, 0.95, 0.74), grass='#7a9a44',
                 fields=('#8aa848', '#b8a454', '#9cb050', '#6c8a3c', '#c8a050', '#88a040'), forest='#1f4a2a',
                 water='#3a7a9c', roofs=('#a85a40', '#e0d0b8', '#8c8478', '#b88a58', '#6a8888', '#d0b890'),
                 street='#c8b898', park='#5a8a3c', cap='#c8b090'),
}


class Hab(object):
    pass


def habitat(cv, pal='day', eye=0.12, vx=0.5, vy=0.5, f=0.55, L=7.0,
            windows=((180, 14), (62, 8), (298, 8)), axis=True, axis_col=None,
            city=0.25, forest=0.2, water=0.12, river=True, haze=3.4, hmax=0.75,
            side=(0.0, 0.0), shade=None, seed=1, ribs=0.5, over=None, lights=None, city_scale=1.0, relief=0.22,
            glow=0.18):
    """Paint the inside of a spinning cylinder habitat seen along its axis and return a Hab with its geometry.

    pal      palette name in HPAL (time of day / mood); `over` = dict of colour overrides.
    eye      viewpoint height above the floor, as a fraction of the radius (0.03 ground level .. 0.5 high balcony).
    vx, vy   vanishing point of the axis on screen.  f = focal length (smaller = wider angle).  L = length / radius.
    windows  (angle, width) in degrees round the cylinder (0 = floor below the viewer, 90 = right wall, 180 = overhead).
    axis     bright light line along the axis.  city / forest / water = land fractions (rest is farmland).
    side     (angle, k): extra light on the land facing that angle.  shade(hab) -> multiplier array on the land.
    """
    P = dict(HPAL[pal])
    if over:
        P.update(over)
    night = pal == 'night'
    lights = night if lights is None else lights
    H_ = Hab()
    H_.vx, H_.vy, H_.f, H_.eye, H_.L, H_.P = vx, vy, f, eye, L, P
    sx = XN - vx
    sy = vy - YN
    yc = -(1.0 - eye)
    A_ = sx * sx + sy * sy + 1e-9
    B_ = 2 * yc * sy
    C_ = yc * yc - 1.0
    t = (-B_ + np.sqrt(B_ * B_ - 4 * A_ * C_)) / (2 * A_)
    Zs = t * f
    cap = Zs > L
    t = np.where(cap, L / f, t)
    Xw = t * sx
    Yw = yc + t * sy
    Z = np.minimum(Zs, L)
    phi = np.arctan2(Xw, -Yw)
    a = phi / (2 * math.pi)
    D = t * np.sqrt(sx * sx + sy * sy + f * f)
    rc = np.sqrt(Xw * Xw + Yw * Yw)
    # pixel footprint in texture space (for detail fading)
    ga_y, ga_x = np.gradient(a)
    ga_x = (ga_x + 0.5) % 1.0 - 0.5
    ga_y = (ga_y + 0.5) % 1.0 - 0.5
    fpa = np.sqrt(ga_x ** 2 + ga_y ** 2) + 1e-7
    gv_y, gv_x = np.gradient(Z)
    fpv = np.sqrt(gv_x ** 2 + gv_y ** 2) + 1e-7

    def det(na, sv, k=2.5):
        r = np.minimum((1.0 / na) / fpa, (1.0 / sv) / fpv)
        return np.clip((r - k) / 4.0, 0, 1)

    H_.Z, H_.a, H_.phi, H_.D, H_.cap = Z, a, phi, D, cap
    H_.det = det
    # ---- strips
    phd = np.degrees(phi) % 360.0
    H_.phd = phd
    win = np.zeros_like(Z)
    for (ang, w) in windows:
        dd = np.abs((phd - ang + 180.0) % 360.0 - 180.0)
        win = np.maximum(win, (dd < w / 2.0).astype(np.float32))
    win = win * (~cap)
    land = (1 - win) * (~cap)
    H_.win, H_.land = win, land
    # ---- land zones (thresholds from a uniform sample of texture space so fractions are true areas)
    sa, sv_ = np.meshgrid(np.linspace(-0.5, 0.5, 160, endpoint=False), np.linspace(0.0, 5.0, 160))

    def zfield(sd, pa, sv):
        return fbm(a, Z, pa, sv, sd, 3), fbm(sa, sv_, pa, sv, sd, 3)

    nw, nws = zfield(seed + 11, 10, 0.9)
    nc, ncs = zfield(seed + 23, 14, 1.3)
    nf, nfs = zfield(seed + 37, 18, 1.6)
    none = np.zeros(Z.shape, bool)
    wat = (nw > np.quantile(nws, 1 - water)) if water > 0 else none.copy()
    if river:
        ra = 0.012 * np.sin(Z * 1.7 + seed) + 0.006 * np.sin(Z * 4.1)
        wat = wat | (np.abs(((a - ra + 0.5) % 1.0) - 0.5) < 0.006)
    cty = ((nc > np.quantile(ncs, 1 - city)) & ~wat) if city > 0 else none.copy()
    fr = ((nf > np.quantile(nfs, 1 - forest)) & ~wat & ~cty) if forest > 0 else none.copy()
    frm = ~wat & ~cty & ~fr
    H_.water, H_.city, H_.forest, H_.farm = [m.astype(np.float32) * land for m in (wat, cty, fr, frm)]
    # ---- farmland patchwork
    col = np.zeros(Z.shape + (3,), np.float32)
    r1, r2, fa, fv = cells(a, Z, 56, 2.6, seed + 3)
    fc = np.array([C(c) for c in P['fields']])
    fcol = fc[(r1 * len(fc)).astype(int) % len(fc)]
    fcol = fcol * (0.9 + 0.2 * r2[..., None])
    fmean = fc.mean(axis=0)
    dd = det(56, 2.6)
    fcol = fcol * dd[..., None] + fmean * (1 - dd[..., None])
    hedge = ((fa < 0.07) | (fv < 0.04)).astype(np.float32) * det(56 * 6, 2.6 * 8)
    fcol = fcol * (1 - 0.35 * hedge[..., None])
    col = np.where(frm[..., None], fcol, col)
    # ---- forest
    fn = fbm(a, Z, 220, 22, seed + 5, 2)
    dfo = det(220, 22, 1.5)
    fo = C(P['forest']) * (0.75 + 0.5 * (fn * dfo + 0.5 * (1 - dfo)))[..., None]
    col = np.where(fr[..., None], fo, col)
    # ---- water
    wn = fbm(a, Z, 90, 9, seed + 9, 2)
    wc = C(P['water']) * (0.9 + 0.2 * wn[..., None])
    wc = wc + 0.25 * (C(P['haze']) - wc) * np.clip(D / 6.0, 0, 1)[..., None]
    col = np.where(wat[..., None], wc, col)
    # ---- towns: blocks of roofs with streets (irregular: districts, parks, varied roof tones)
    na, svb = int(150 * city_scale), 9.0 * city_scale
    q1, q2, ca_, cv_ = cells(a, Z, na, svb, seed + 13)
    rc_ = np.array([C(c) for c in P['roofs']])
    dn = fbm(a, Z, 40, 4, seed + 71, 2)
    pick = ((q1 * 0.6 + dn * 0.8) * len(rc_)).astype(int) % len(rc_)
    roof = rc_[pick] * (0.78 + 0.44 * q2[..., None])
    park = (q2 > 0.84) | (dn > 0.68)
    roof = np.where(park[..., None], C(P['park']) * (0.85 + 0.3 * q1[..., None]), roof)
    inb = (ca_ > 0.1) & (ca_ < 0.9) & (cv_ > 0.07) & (cv_ < 0.93)
    shd = (ca_ > 0.76) & inb & ~park
    db = det(na, svb, 2.0)
    stc = C(P['street'])
    blk = np.where(inb[..., None], roof * np.where(shd, 0.78, 1.0)[..., None], stc)
    bmean = rc_.mean(axis=0) * 0.75 + stc * 0.25
    blk = blk * db[..., None] + bmean * (1 - db[..., None])
    col = np.where(cty[..., None], blk, col)
    # ---- light on the land
    lt = np.ones_like(Z)
    if relief:
        lt = lt * (1 - relief / 2 + relief * fbm(a, Z, 24, 2.2, seed + 61, 2))
    if side[1]:
        lt = lt * (1 + side[1] * np.cos(phi - math.radians(side[0])))
    H_.lt = lt
    if shade is not None:
        lt = lt * shade(H_)
    col = col * lt[..., None] * np.array(P['tint'], np.float32)
    # ---- window strips: sky glass with ribs
    wcol = np.broadcast_to(C(P['win']), col.shape).copy()
    near = np.clip(1 - D / 3.0, 0, 1)[..., None]
    wcol = wcol * (1 - 0.3 * near) + C(P['win2']) * 0.3 * near
    if ribs:
        rb = ((Z * 2.2) % 1.0 < 0.07).astype(np.float32) * det(4, 2.2 * 12, 1.0)
        wcol = wcol * (1 - ribs * rb[..., None]) + C(darken(P['win2'], 0.5)) * ribs * rb[..., None] * 0.6
    col = np.where(win[..., None] > 0.5, wcol, col)
    # strip edges: dark longerons
    edge = np.zeros_like(Z)
    for (ang, w) in windows:
        for e in (ang - w / 2.0, ang + w / 2.0):
            dd2 = np.abs((phd - e + 180.0) % 360.0 - 180.0)
            edge = np.maximum(edge, (dd2 < 0.9).astype(np.float32))
    edge = edge * (~cap) * np.clip(1 - D / 9.0, 0, 1)
    col = col * (1 - 0.55 * edge[..., None])
    # ---- end cap
    ccol = C(P['cap']) * (0.85 + 0.15 * (np.cos(rc * 40) > 0.6)[..., None])
    ccol = np.where((rc < 0.1)[..., None], C(P['win']), ccol)
    col = np.where(cap[..., None], ccol, col)
    # ---- haze
    hz = (1 - np.exp(-D / haze)) * hmax
    col = col * (1 - hz[..., None]) + C(P['haze']) * hz[..., None]
    cv.img = np.clip(col, 0, 1).astype(np.float32)
    # night lights: streets glow, scattered windows, lamps in farm country
    if lights:
        lc = C(P.get('lights', '#ffb85a'))
        hl = np.clip(1.2 - D / 8.0, 0.25, 1)
        ave = ((np.floor(a * na).astype(np.int64) % 4 == 0) & (ca_ < 0.1)) | ((np.floor(Z * svb).astype(np.int64) % 5 == 0) & (cv_ < 0.07))
        st = (~inb).astype(np.float32) * (0.25 + 0.75 * ave) * H_.city * det(na, svb, 1.2)
        dots = (q2 > 0.5).astype(np.float32) * inb * H_.city * (1 - db) * 0.7
        q3, q4, fa3, fv3 = cells(a, Z, na * 4, svb * 4, seed + 41)
        wdots = ((q3 > 0.78) & (fa3 > 0.25) & (fa3 < 0.75) & (fv3 > 0.25) & (fv3 < 0.75)).astype(np.float32) * H_.city * db
        g1, g2, ga, gv = cells(a, Z, 60, 3, seed + 47)
        farm_l = ((g1 > 0.86) & (np.abs(ga - 0.5) < 0.12) & (np.abs(gv - 0.5) < 0.05)).astype(np.float32) * H_.farm
        L1 = np.clip(st * 0.8 + dots + wdots + farm_l, 0, 1) * hl * land
        cv.add(lc, L1)
        cv.add(lc, blur(L1, 0.007) * 1.2)
        stm = np.clip((noise(cv.rng, 120, 1) - 0.84) * 9, 0, 1) * win
        cv.add('#dfe8ff', stm * 0.9)
    H_.axis_y0 = vy - (1 - eye) * f / L
    if axis:
        axis_line(cv, H_, axis_col or ('#fff8e0' if not night else '#8090c0'))
    cv.add(P['haze'], rmask(vx, vy, 0.3) ** 2 * glow)
    return H_


def axis_line(cv, H_, col, w=0.012, strength=0.9, z0=0.3):
    """Bright light tube along the habitat axis (a thin wedge from the far end towards the viewer)."""
    vx, vy = H_.vx, H_.vy
    y0 = H_.axis_y0
    k = w / (1 - H_.eye)
    ytop = vy - (1 - H_.eye) * H_.f / z0
    wedge = poly([(vx - k * (vy - y0), y0), (vx + k * (vy - y0), y0), (vx + k * (vy - ytop), ytop), (vx - k * (vy - ytop), ytop)], soft=1.0)
    cv.glow(wedge, col, 0.02, strength)
    cv.add(col, wedge * strength)


def hproj(H_, ang, Z, h=0.0):
    """Screen point of the spot at angle `ang` (deg) and distance Z, lifted h (fraction of radius) toward the axis.
    Returns (x, y, scale) where scale = screen size of one radius-unit at that distance."""
    r = 1.0 - h
    p = math.radians(ang)
    return wproj(H_, r * math.sin(p), -r * math.cos(p), Z)


def wproj(H_, Xw, Yw, Z):
    """World point (X right, Y up, origin on the axis, unit = radius) -> (x, y, scale)."""
    yc = -(1.0 - H_.eye)
    return H_.vx + H_.f * Xw / Z, H_.vy - H_.f * (Yw - yc) / Z, H_.f / Z


def axis_pt(H_, Z):
    return wproj(H_, 0.0, 0.0, Z)


# ============================================================== sprites standing on the curved land
def house_masks(x, y, s, ang, w=0.8, roof_h=0.42, tall=0.6):
    """Wall and roof masks of a little house of height s standing at (x, y), rotated so it points 'up' = toward the axis
    for land at angle ang (deg; 0 floor, 180 = hanging from the ceiling)."""
    hw = s * w / 2
    wall = rect(x - hw, y - s * tall, x + hw, y)
    roof = poly([(x - hw - s * 0.08, y - s * tall + 0.002), (x, y - s * (tall + roof_h)), (x + hw + s * 0.08, y - s * tall + 0.002)])
    if ang:
        wall, roof = rot(wall, ang, x, y), rot(roof, ang, x, y)
    return wall, roof


def tree_masks(x, y, s, ang, kind='round'):
    trunk = rect(x - s * 0.06, y - s * 0.45, x + s * 0.06, y)
    if kind == 'pine':
        crown = poly([(x - s * 0.3, y - s * 0.25), (x, y - s * 1.1), (x + s * 0.3, y - s * 0.25)])
    else:
        crown = ell(x, y - s * 0.62, s * 0.3, s * 0.34)
    if ang:
        trunk, crown = rot(trunk, ang, x, y), rot(crown, ang, x, y)
    return trunk, crown


# ============================================================== crowds and props
SKINS = ('#e8b890', '#c88a60', '#a06a44', '#d8a07a', '#7a4a30', '#f0c8a0')


def crowd(cv, xs, base, s, cols, rng, arms=(120, 175), skin=SKINS, lit=None, sh=0.2, ol=0.5, jit=0.02, d=None, low=0.4):
    """A row of people, drawn in a few union passes (fast). Returns the list of front-hand points."""
    groups = {}
    heads = {}
    hands = []
    for i, x in enumerate(xs):
        x = x + (rng.random() - 0.5) * jit
        b = base + (rng.random() - 0.5) * s * 0.06
        dd = d if d is not None else (1 if rng.random() < 0.5 else -1)
        a1 = arms[0] + (arms[1] - arms[0]) * rng.random()
        a2 = arms[0] + (arms[1] - arms[0]) * rng.random() if rng.random() > low else 10 + 20 * rng.random()
        m, hand = fig(x, b, s, dd, a1, a2, lean=0.05)
        c = cols[i % len(cols)]
        groups[c] = union(groups[c], m) if c in groups else m
        sk = skin[int(rng.integers(0, len(skin)))]
        heads.setdefault(sk, []).append((x + dd * 0.05 * s * 0.2, b - s * 0.9, s * 0.085, dd))
        hands.append(hand)
    for c, m in groups.items():
        cv.shape(m, c, bevel=max(0.004, s * 0.035), gloss=0.2, shadow=sh, outline=ol, ow=0.006)
        if lit is not None:
            rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.006)
    tones = {}
    for sk, es in heads.items():
        cv.shape(union(*[KP.peg_m(x, y, r, q) for x, y, r, q in es]), sk, bevel=s * 0.04, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
        for x, y, r, q in es:
            c = KP.hair_tone(x, sk)
            KP.peg_face(cv, x, y, r, q, sk, c)
            tones.setdefault(c, []).append(KP.peg_hair(x, y, r, q))
    for c, ms in tones.items():
        cv.shape(union(*ms), c, bevel=s * 0.025, gloss=0.3, shadow=0, outline=0.4, ow=0.003)
    return hands


def confetti(cv, n, x0, y0, x1, y1, cols, rng, s=0.012):
    groups = {}
    for i in range(n):
        x, y = x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random()
        ss = s * (0.6 + 0.8 * rng.random())
        m = rot(rect(x - ss, y - ss * 0.55, x + ss, y + ss * 0.55), rng.random() * 180, x, y)
        c = cols[i % len(cols)]
        groups[c] = union(groups[c], m) if c in groups else m
    for c, m in groups.items():
        cv.shape(m, c, bevel=0.003, gloss=0.5, shadow=0.15, outline=0.3, ow=0.003)


def flag(cv, px, py, h, col, d=1, wave=0.0, w=None):
    """Blank banner on a pole held up from (px, py): pole of length h, cloth toward d."""
    w = w or h * 0.55
    top = py - h
    cv.shape(line([(px, py), (px, top)], 0.006), '#5a4630', bevel=0.002, shadow=0.15, outline=0.35, ow=0.004)
    pts = [(px, top + 0.004), (px + d * w * 0.5, top - 0.01 + wave), (px + d * w, top + 0.006),
           (px + d * w, top + h * 0.38), (px + d * w * 0.5, top + h * 0.36 + wave), (px, top + h * 0.4)]
    cv.shape(poly(pts), col, bevel=0.008, gloss=0.3, shadow=0.2, outline=0.45, ow=0.005)


# ============================================================== 1. INSIDE VIEWS
def hz_orbital_census_100():
    cv = Canvas(3101)
    H = habitat(cv, 'gold', eye=0.34, vy=0.4, f=0.62, city=0.72, forest=0.04, water=0.1, seed=5,
                windows=((180, 12), (60, 9), (300, 9)), over=dict(haze='#f6dcb0'), hmax=0.58, haze=4.0, glow=0.12)
    # balcony plaza: warm stone floor and balustrade
    cv.shape(band(0.74, 1.1), vgrad('#e8cfa0', '#a8865a', 0.74, 1.0), bevel=0.0, shadow=0.4, outline=0.5)
    cv.shape(rect(XMIN, 0.715, XMAX, 0.745), '#f0dcb4', bevel=0.008, gloss=0.3, shadow=0.35)
    cv.shape(rects([(x - 0.012, 0.745, x + 0.012, 0.79) for x in np.arange(0.03, 1.0, 0.055)]), '#e4cc9c', bevel=0.006, shadow=0.2)
    cv.shape(rect(XMIN, 0.785, XMAX, 0.8), '#d8bc8c', bevel=0.005, shadow=0.3)
    # the great blank banner between two masts
    for x in (0.14, 0.86):
        cv.shape(rect(x - 0.012, 0.47, x + 0.012, 0.9), '#6a4a2a', bevel=0.006, gloss=0.4, shadow=0.3)
        cv.shape(ell(x, 0.465, 0.02), '#f0c040', bevel=0.008, gloss=0.7, shadow=0.2)
    top = sag(0.15, 0.5, 0.85, 0.5, 0.025, 20)
    bot = sag(0.85, 0.66, 0.15, 0.66, 0.045, 20)
    bm = poly(top + bot)
    cv.shape(bm, vgrad('#d23a3a', '#9a1e28', 0.5, 0.7), bevel=0.02, gloss=0.25, shadow=0.4)
    cv.shape(sub(bm, poly(sag(0.17, 0.52, 0.83, 0.52, 0.025, 20) + sag(0.83, 0.64, 0.17, 0.64, 0.045, 20))), '#f2c64a', bevel=0.004, gloss=0.5, shadow=0, outline=0.3)
    cv.add('#fff0c0', bm * vmask(0.66, 0.5) * 0.12)
    # the crowd, three rows, arms up
    pc = ['#e04848', '#f0b030', '#3a8ad8', '#38a860', '#c858b0', '#f07828', '#7a5ad0', '#f2f0e8']
    crowd(cv, np.arange(0.0, 1.04, 0.045), 0.84, 0.15, pc, cv.rng, lit=('#fff0c0', -0.3, -1, 0.5))
    crowd(cv, np.arange(0.02, 1.04, 0.075), 0.95, 0.24, pc[3:] + pc[:3], cv.rng, lit=('#fff0c0', -0.3, -1, 0.5))
    crowd(cv, (0.06, 0.24, 0.42, 0.6, 0.78, 0.96), 1.12, 0.4, pc[5:] + pc[:5], cv.rng, arms=(140, 178), lit=('#fff0c0', -0.3, -1, 0.5))
    confetti(cv, 45, 0.06, 0.3, 0.94, 0.95,['#ff4a4a', '#ffd040', '#4ab0ff', '#50e080', '#ff70d0', '#ffffff'], cv.rng, 0.011)
    return fin(cv)


ICONS['hz_orbital_census_100'] = hz_orbital_census_100


def hz_spin_up_day():
    cv = Canvas(3104)
    H = habitat(cv, 'night', eye=0.1, vy=0.5, f=0.6, city=0.5, forest=0.12, water=0.1, seed=8,
                windows=((180, 10), (60, 9), (300, 9)), axis=False, glow=0.1)
    # lantern spiral along the axis: three strands, gold and blue
    groups = {'#ffd060': [], '#70b8ff': [], '#fff4d0': []}
    for strand, colk in ((0, '#ffd060'), (120, '#70b8ff'), (240, '#ffd060')):
        Z = 0.55
        while Z < 6.8:
            ang = strand + Z * 360 / 1.5
            x, y, sc = hproj(H, ang, Z, h=0.72)
            r = max(0.0025, 0.022 * sc)
            if -0.05 < x < 1.05 and -0.05 < y < 1.05:
                groups[colk].append((x, y, r, r))
            Z *= 1.035
    for c, es in groups.items():
        if not es:
            continue
        m = ells(es, soft=1.0)
        cv.glow(m, c, 0.02, 0.9)
        cv.glow(m, c, 0.006, 1.0)
        cv.add(lighten(c, 0.6), m)
    # foreground: dark rooftop terrace and families feeling the floor
    cv.shape(poly([(XMIN, 0.8), (0.4, 0.78), (XMAX, 0.8), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#2a2c40', '#12131c', 0.78, 1.0), bevel=0.0, shadow=0.4, outline=0.5)
    cv.shape(rect(XMIN, 0.775, XMAX, 0.8), '#3a3c54', bevel=0.006, gloss=0.3, shadow=0.3)
    cv.add('#ffc870', band(0.775, 0.79) * 0.15)
    lit = ('#ffd890', 0.2, -1, 0.6)
    cl = ['#4a3a5a', '#2c4a5a', '#5a3a3a', '#3a4a3a', '#46405a']
    # adults: hands open, palms up, eyes closed
    for (x, d, c, hat) in ((0.14, 1, cl[0], 'hair'), (0.3, 1, cl[1], 'bun'), (0.72, -1, cl[2], 'hair'), (0.88, -1, cl[3], 'pony')):
        hand, m, hh = person(cv, x, 1.05, 0.4, c, skin=SKINS[int(x * 10) % 6], d=d, arm=(30, 75), arm2=(25, 70), hat=hat, hatc='#1a120c', lit=lit, sh=0.3)
        rim(cv, m, '#ffcf80', 0.1, -1, 0.7, 0.007)
        hx, hy, hr = hh
        cv.mul(lines([((hx + d * hr * 0.15, hy - hr * 0.05), (hx + d * hr * 0.6, hy - hr * 0.02))], 0.004), 0.6)
    # children pointing up at the lights
    for (x, d, c) in ((0.44, 1, '#c04a4a'), (0.57, -1, '#3a8ac8')):
        hand, m, hh = person(cv, x, 1.0, 0.27, c, skin=SKINS[3 if d > 0 else 1], d=d, arm=172, arm2=20, hat='hair', hatc='#2a1a10', lit=lit, sh=0.3)
        rim(cv, m, '#ffcf80', 0.1, -1, 0.7, 0.006)
    return fin(cv, vig=0.4)


ICONS['hz_spin_up_day'] = hz_spin_up_day


def hz_first_rain():
    cv = Canvas(3105)
    H = habitat(cv, 'silver', eye=0.07, vy=0.6, f=0.6, city=0.18, forest=0.22, water=0.12, seed=11,
                windows=((62, 8), (298, 8)), axis=False, hmax=0.7, ribs=0.4, over=dict(tint=(0.8, 0.87, 0.9), haze='#b4bec4'))
    # the cloud: a long thin bank hanging along the axis, from overhead to well down the valley (it does not reach
    # the far end, so it floats rather than rising like smoke); rain curtains fall from it to the land on every side
    Z0, Z1 = 0.7, 2.9
    fr = []
    for k in range(90):
        Z = Z0 * (Z1 / Z0) ** (k / 89.0)
        ax, ay, sc = axis_pt(H, Z)
        for _ in range(3):
            ang = cv.rng.random() * 360
            lx, ly, _ = hproj(H, ang, Z * 1.02, h=0.1)
            fr.append(((ax + (lx - ax) * 0.08, ay + (ly - ay) * 0.08), (lx, ly)))
    cv.add('#eef2f6', blur(lines(fr, 0.0035, soft=1.0), 0.0025) * 0.4)
    cv.over('#8a96a2', rmask(0.5, 0.0, 0.75) * 0.3)
    # a thin, even rope of grey cloud straight along the axis (a line, not a plume)
    es, vg = [], []
    Z = Z0
    while Z < Z1:
        x, y, sc = axis_pt(H, Z)
        r = 0.07 * sc * (0.6 + 0.7 * cv.rng.random())
        for j in range(3):
            es.append((x + (cv.rng.random() - 0.5) * r * 1.6, y + (cv.rng.random() - 0.5) * r * 0.8, r * (0.7 + 0.6 * cv.rng.random()), r * (0.55 + 0.3 * cv.rng.random())))
        for sgn in (-1, 1):
            vx_ = x + sgn * r * 0.8
            vg.append(((vx_, y), (vx_ + sgn * r * 1.6, y + r * 0.9)))
        Z *= 1.09
    cm = ells(es, soft=1.5)
    cv.add('#dfe6ec', blur(lines(vg, 0.004, soft=1.0), 0.003) * 0.5)
    cv.glow(cm, '#b8c2cc', 0.03, 0.4)
    cv.shape(cm, hgrad('#dde2e7', '#737d88', 0.44, 0.56), bevel=0.015, depth=1.3, gloss=0.08, shadow=0, outline=0.35, grad=0)
    # square of a small town: wet paving and low houses
    cv.shape(band(0.76, 1.1), vgrad('#7a8a90', '#3c4a52', 0.76, 1.0), bevel=0, shadow=0.4, outline=0.5)
    for (x0, x1, top, wc, rc) in ((XMIN, 0.2, 0.62, '#e4dccc', '#a85840'), (0.8, XMAX, 0.6, '#d8d0c0', '#5a7a8a')):
        cv.shape(rect(x0, top, x1, 0.77), wc, bevel=0.01, gloss=0.15, shadow=0.35)
        cv.shape(poly([(x0 - 0.03, top + 0.01), ((x0 + x1) / 2, top - 0.09), (x1 + 0.03, top + 0.01)]), rc, bevel=0.015, gloss=0.4, shadow=0.3)
        cv.shape(rects([(xx, top + 0.05, xx + 0.035, top + 0.1) for xx in np.arange(x0 + 0.03, x1 - 0.03, 0.065)]), '#3a4652', bevel=0.003, depth=-1, shadow=0, outline=0.3)
    cv.add('#ffffff', band(0.6, 0.77) * hmask(0.0, 1.0) * 0.0)
    # puddle reflections
    cv.add('#c8d4dc', ells([(0.3, 0.86, 0.12, 0.015), (0.68, 0.92, 0.16, 0.018), (0.52, 0.8, 0.09, 0.01)], soft=3.0) * 0.35)
    # people in the rain: faces and hands up
    cl = ['#c84848', '#3a7ac8', '#e8b040', '#4a9a5a', '#8a5ab0']
    for i, (x, b, s, d) in enumerate(((0.1, 0.98, 0.34, 1), (0.25, 0.93, 0.28, 1), (0.79, 0.95, 0.3, -1), (0.93, 0.99, 0.36, -1))):
        hand, m, hh = person(cv, x, b, s, cl[i], skin=SKINS[i], d=d, arm=155, arm2=145, hat='hair', hatc='#2a1a10', sh=0.25, lean=-0.1)
        cv.add('#ffffff', shift(m, -0.003, -0.004) * (1 - m) * 0.0 + m * vmask(b - s, b) * 0.0)
        rim(cv, m, '#f4f8ff', -0.4, -1, 0.5, 0.006)
        cv.over(darken(cl[i], 0.3), vflip_mask(m, b) * 0.35)
    # mother with a child on her shoulders, centre
    hand, m, hh = person(cv, 0.6, 1.02, 0.46, '#5a8ab0', skin=SKINS[1], d=1, arm=(150, 175), arm2=(150, 170), hat='pony', hatc='#3a2414', sh=0.3)
    hx, hy, hr = hh
    cv.over('#2a4a6a', vflip_mask(m, 1.02) * 0.35)
    ch, cm2, _ = person(cv, 0.605, hy - hr * 0.2, 0.2, '#f0c040', skin=SKINS[5], d=1, arm=165, arm2=150, hat='hair', hatc='#c89040', sh=0.2)
    rim(cv, union(m, cm2), '#f4f8ff', -0.4, -1, 0.5, 0.006)
    # near rain: slanted, slightly curved streaks over everything
    st = []
    for _ in range(170):
        x, y = cv.rng.random() * 1.1 - 0.05, cv.rng.random() * 1.0
        Lr = 0.05 + 0.04 * cv.rng.random()
        st.append(((x, y), (x - Lr * 0.18, y + Lr * 0.5), (x - Lr * 0.42, y + Lr)))
    cv.add('#eef4fa', lines(st, 0.0035, soft=0.9) * 0.4)
    return fin(cv)


def vflip_mask(m, yb):
    """Mirror a mask about the horizontal line y = yb (for reflections in wet ground)."""
    iy = int(round(yb * U))
    out = np.zeros_like(m)
    top = m[max(0, 2 * iy - H):iy][::-1]
    n = min(top.shape[0], H - iy)
    out[iy:iy + n] = top[:n]
    return blur(out, 0.004)


ICONS['hz_first_rain'] = hz_first_rain


def hz_dark_valley():
    cv = Canvas(3107)
    sector = lambda hb: 1 - 0.0 * hb.Z

    H = habitat(cv, 'gold', eye=0.06, vy=0.54, f=0.6, city=0.3, forest=0.2, water=0.1, seed=17,
                windows=((180, 36), (62, 9), (298, 9)), axis=False, glow=0.25)
    # the valley under the floor strip (and its near walls) lies in blue shadow
    dk = H.land * (1 - smooth(32, 46, np.abs(((H.phd + 180) % 360) - 180)))
    cv.mul(dk, 0.72)
    cv.over('#1c3060', dk * 0.45)
    # lamps in the dark valley
    g1, g2, ga, gv = cells(H.a, H.Z, 90, 5, 77)
    lm = ((g1 > 0.7) & (np.abs(ga - 0.5) < 0.12) & (np.abs(gv - 0.5) < 0.08)).astype(np.float32) * dk * H.det(90 * 3, 15, 0.5)
    lm = np.maximum(lm, ((g1 > 0.7)).astype(np.float32) * dk * (1 - H.det(90 * 3, 15, 0.5)) * 0.25)
    cv.add('#ffb860', lm)
    cv.add('#ffb860', blur(lm, 0.006) * 1.5)
    # the overhead window shows space, and a huge mirror hanging askew
    ov = H.win * (np.abs(((H.phd) % 360) - 180) < 19)
    cv.over(vgrad('#04050c', '#121830', 0.0, 0.5), ov)
    cv.add('#dfe8ff', np.clip((noise(cv.rng, 110, 1) - 0.82) * 8, 0, 1) * ov * 0.8)
    mir = poly([(0.0, -0.2), (1.0, -0.2), (1.0, 0.08), (0.0, 0.48)])
    cv.over(hgrad('#fffbea', '#e8c070', 0.4, 0.6), mir * ov)
    cv.over('#3a2a18', line([(0.0, 0.48), (1.0, 0.08)], 0.014) * ov)
    cv.mul(lines([((0.38, -0.1), (0.46, 0.3)), ((0.5, -0.1), (0.56, 0.24))], 0.006) * mir * ov, 0.3)
    cv.glow(mir * ov, '#fff0c0', 0.03, 0.5)
    # foreground: houses of the dark valley with warm windows, lamp posts
    hs = [(XMIN, 0.24, 0.66, '#3a4870', '#24304e'), (0.26, 0.44, 0.72, '#44527a', '#2a3656'), (0.62, 0.8, 0.7, '#3e4c74', '#26304e'), (0.8, XMAX, 0.62, '#36446c', '#202a48')]
    cv.shape(band(0.8, 1.1), vgrad('#2a3658', '#121828', 0.8, 1.0), bevel=0, shadow=0.4, outline=0.5)
    for (x0, x1, top, wc, rc) in hs:
        cv.shape(rect(x0, top, x1, 0.82), wc, bevel=0.01, gloss=0.1, shadow=0.4)
        cv.shape(poly([(x0 - 0.025, top + 0.01), ((x0 + x1) / 2, top - 0.09), (x1 + 0.025, top + 0.01)]), rc, bevel=0.015, gloss=0.2, shadow=0.3)
        wm = rects([(xx, top + 0.045, xx + 0.04, top + 0.095) for xx in np.arange(x0 + 0.03, x1 - 0.04, 0.075)])
        cv.over('#ffc870', wm)
        cv.glow(wm, '#ffa040', 0.02, 0.7)
        dm = rect((x0 + x1) / 2 - 0.022, 0.75, (x0 + x1) / 2 + 0.022, 0.82)
        cv.shape(dm, '#1a1420', bevel=0.003, shadow=0, outline=0.4)
    for x in (0.53, 0.95):
        cv.shape(rect(x - 0.006, 0.6, x + 0.006, 0.86), '#1a1e2a', bevel=0.003, shadow=0.3)
        cv.glow(ell(x, 0.6, 0.02), '#ffb050', 0.05, 0.9)
        cv.shape(ell(x, 0.6, 0.016), '#ffe0a0', bevel=0.006, gloss=0.6, shadow=0)
    # a lantern-bearer in the street
    hand, m, hh = person(cv, 0.53, 1.02, 0.3, '#2a3048', skin=SKINS[0], d=-1, arm=(60, 100), arm2=20, hat='hood', hatc='#3a3448', sh=0.3)
    cv.glow(ell(hand[0], hand[1] + 0.03, 0.02), '#ffb050', 0.05, 0.9)
    cv.shape(rrect(hand[0] - 0.014, hand[1] + 0.01, hand[0] + 0.014, hand[1] + 0.05, 0.006), '#ffd080', bevel=0.005, gloss=0.6, shadow=0)
    return fin(cv, vig=0.35)


ICONS['hz_dark_valley'] = hz_dark_valley


def flyer(cv, x, y, s, wc, ang=0.0, body='#3a3a48', skin='#d8a07a', alpha=0.82):
    """Muscle-powered dragonfly wings: two pairs of long fabric wings on struts, the pilot hanging beneath."""
    wings = []
    for (a, L, w) in ((-8, 0.62, 0.11), (188, 0.62, 0.11), (14, 0.5, 0.09), (166, 0.5, 0.09)):
        r = math.radians(a)
        cx, cy = x + math.cos(r) * s * L * 0.5, y + math.sin(r) * s * L * 0.5 + (0.0 if a in (-8, 188) else s * 0.08)
        wings.append(rot(ell(cx, cy, s * L * 0.5, s * w), -a, cx, cy))
    wm = union(*wings)
    # the pilot hangs in a harness below the wing root, legs trailing on the pedals, arms up on the wing bar
    ps = s * 0.62
    pilot, _ = fig(x, y + ps * 0.95, ps, 1, 175, 175, slim=0.95)
    hd = ell(x, y + ps * 0.05, ps * 0.1)
    if ang:
        wm, pilot, hd = rot(wm, ang, x, y), rot(pilot, ang, x, y), rot(hd, ang, x, y)
    cv.mul(blur(shift(wm, 0.01, 0.02), 0.012), 0.12)
    cv.over(wc, wm * alpha)
    cv.add('#ffffff', wm * vmask(y + s * 0.12, y - s * 0.12) * 0.18)
    edge = np.clip(wm - np.clip(ndi.grey_erosion(wm, size=(3, 3)), 0, 1), 0, 1)
    cv.over(darken(wc, 0.55), edge * 0.9)
    strut = lines([((x - s * 0.6, y - s * 0.07), (x + s * 0.6, y - s * 0.07)), ((x, y - s * 0.07), (x, y + s * 0.12))], max(0.003, s * 0.014))
    if ang:
        strut = rot(strut, ang, x, y)
    cv.over(darken(wc, 0.6), strut * 0.9)
    cv.shape(pilot, body, bevel=0.004, gloss=0.3, shadow=0.15, outline=0.6, ow=0.005)
    cv.shape(hd, '#f4f4f0', bevel=0.004, gloss=0.6, shadow=0, outline=0.6, ow=0.004)


def hz_axis_flyers():
    cv = Canvas(3109)
    H = habitat(cv, 'day', eye=0.5, vy=0.5, f=0.58, city=0.25, forest=0.22, water=0.14, seed=21,
                windows=((180, 9), (60, 9), (300, 9)), axis=False, hmax=0.6, haze=3.8, glow=0.12)
    # the safety net, a flat mesh strung below the flying lane
    Yn = -0.62
    ls = []
    for Xn in np.linspace(-0.45, 0.45, 11):
        ls.append((wproj(H, Xn, Yn, 0.5)[:2], wproj(H, Xn, Yn, 6.5)[:2]))
    Z = 0.5
    while Z < 6.5:
        ls.append((wproj(H, -0.45, Yn, Z)[:2], wproj(H, 0.45, Yn, Z)[:2]))
        Z *= 1.14
    nm = lines(ls, 0.0035, soft=0.8)
    cv.mul(shift(nm, 0.004, 0.008), 0.25)
    cv.over('#fffaf0', nm * 0.8)
    edges = lines([(wproj(H, s_ * 0.45, Yn, 0.5)[:2], wproj(H, s_ * 0.45, Yn, 6.5)[:2]) for s_ in (-1, 1)], 0.008)
    cv.shape(edges, '#e8e0d0', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.4, ow=0.004)
    # tiny flyers far down the axis
    wcs = ['#ff4a5a', '#ffc828', '#3ab0ff', '#5ae070', '#ff7ad8', '#ff8a28', '#a070ff', '#40e0d0']
    for k, Z in enumerate((2.2, 2.8, 3.5, 4.3, 5.2)):
        x, y, sc = wproj(H, (0.25 if k % 2 else -0.22), 0.05 * ((-1) ** k), Z)
        flyer(cv, x, y, 0.55 * sc, wcs[(k + 3) % 8], ang=(k % 2) * 10 - 5)
    # the near flyers, big and bright
    for (x, y, s, c, a) in ((0.28, 0.24, 0.3, wcs[0], 8), (0.74, 0.17, 0.34, wcs[2], -10), (0.62, 0.4, 0.2, wcs[1], 5),
                            (0.34, 0.47, 0.15, wcs[4], -6), (0.84, 0.48, 0.17, wcs[3], 12), (0.16, 0.62, 0.22, wcs[5], -12)):
        flyer(cv, x, y, s, c, ang=a, body=['#2a2a3a', '#3a2a2a', '#2a3a3a'][int(x * 10) % 3])
    # watchers on the land far below, waving
    for (ang, Z) in ((-6, 0.62), (4, 0.7), (12, 0.66), (-14, 0.75)):
        x, y, sc = hproj(H, ang, Z)
        s = 0.1 * sc
        m, _ = fig(x, y, s, 1, 165, 20)
        cv.shape(rot(m, ang, x, y), ['#e04848', '#3a7ad8', '#f0c040', '#ffffff'][int(Z * 40) % 4], bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    return fin(cv)


ICONS['hz_axis_flyers'] = hz_axis_flyers


def lynx(cv, cx, base, s, d=1, col='#c4904e', lit=None):
    f_ = lambda dx: cx + d * dx * s
    body = union(ell(f_(-0.02), base - s * 0.2, s * 0.4, s * 0.15), ell(f_(-0.3), base - s * 0.22, s * 0.18, s * 0.19),
                 ell(f_(0.26), base - s * 0.2, s * 0.15, s * 0.14))
    legs = lines([((f_(0.28), base - s * 0.1), (f_(0.52), base - s * 0.02)), ((f_(0.2), base - s * 0.1), (f_(0.44), base - s * 0.015)),
                  ((f_(-0.32), base - s * 0.1), (f_(-0.18), base - s * 0.01))], s * 0.075)
    hd = ell(f_(0.48), base - s * 0.3, s * 0.13, s * 0.115)
    ruff = poly([(f_(0.37), base - s * 0.36), (f_(0.43), base - s * 0.18), (f_(0.58), base - s * 0.2), (f_(0.6), base - s * 0.3)])
    ears = polys([[(f_(0.4), base - s * 0.38), (f_(0.41), base - s * 0.52), (f_(0.46), base - s * 0.4)],
                  [(f_(0.5), base - s * 0.4), (f_(0.55), base - s * 0.53), (f_(0.57), base - s * 0.38)]])
    tail = line([(f_(-0.44), base - s * 0.3), (f_(-0.56), base - s * 0.28)], s * 0.07)
    m = union(body, legs, hd, ruff, ears, tail)
    cv.shape(m, col, bevel=s * 0.05, gloss=0.25, shadow=0.3, outline=0.55, ow=0.006)
    cv.over('#f0e0c0', union(ell(f_(0.5), base - s * 0.25, s * 0.08, s * 0.05), ell(f_(0.05), base - s * 0.1, s * 0.25, s * 0.04)) * m * 0.7)
    sp = []
    for _ in range(26):
        u = cv.rng.random() * 0.75 - 0.42
        sp.append((f_(u), base - s * (0.16 + 0.12 * cv.rng.random()), s * 0.018, s * 0.014))
    cv.over('#4a2e18', ells(sp) * body * 0.7)
    cv.over('#1a120c', union(line([(f_(0.41), base - s * 0.52), (f_(0.41), base - s * 0.6)], s * 0.018),
                             line([(f_(0.55), base - s * 0.53), (f_(0.56), base - s * 0.61)], s * 0.018),
                             ell(f_(-0.57), base - s * 0.28, s * 0.03)))
    cv.shape(ell(f_(0.53), base - s * 0.32, s * 0.022, s * 0.016), '#d8e040', bevel=0.002, gloss=0.8, shadow=0, outline=0.6, ow=0.003)
    if lit:
        rim(cv, m, lit, -d * 0.6, -0.8, 0.7, 0.007)
    return m


def hz_wilderness_predators():
    cv = Canvas(3113)
    H = habitat(cv, 'wild', eye=0.05, vy=0.44, f=0.6, city=0.0, forest=0.66, water=0.12, seed=29, river=True,
                windows=((180, 11),), side=(90, 0.25), hmax=0.68, glow=0.22, axis=False)
    # a few hamlets on the far slopes
    walls, roofs = [], []
    for (ang, Z) in ((28, 0.9), (33, 1.05), (36, 0.95), (-70, 1.4), (-64, 1.6), (110, 1.8)):
        x, y, sc = hproj(H, ang, Z)
        w_, r_ = house_masks(x, y, 0.06 * sc, ang)
        walls.append(w_); roofs.append(r_)
    cv.shape(union(*walls), '#e8d8b8', bevel=0.002, shadow=0.2, outline=0.4, ow=0.003)
    cv.shape(union(*roofs), '#a84a30', bevel=0.002, shadow=0, outline=0.4, ow=0.003)
    # ground of the foreground meadow
    cv.shape(poly([(XMIN, 0.72), (0.5, 0.7), (XMAX, 0.73), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#a8a050', '#5a6a2c', 0.7, 1.0), bevel=0, shadow=0.3, outline=0.4)
    cv.add('#ffd890', poly([(XMIN, 0.72), (0.5, 0.7), (XMAX, 0.73), (XMAX, 1.1), (XMIN, 1.1)]) * hmask(1.0, 0.2) * 0.12)
    # the row of small houses at the edge of the village (right)
    for (x, top, wc) in ((0.62, 0.62, '#f0e2c4'), (0.74, 0.6, '#e8d4b0'), (0.86, 0.61, '#f4e8d0'), (0.98, 0.6, '#e4d0ac')):
        cv.shape(rect(x - 0.05, top, x + 0.05, 0.72), wc, bevel=0.008, gloss=0.15, shadow=0.35)
        cv.shape(poly([(x - 0.065, top + 0.005), (x, top - 0.06), (x + 0.065, top + 0.005)]), '#b0482c', bevel=0.012, gloss=0.3, shadow=0.3)
        cv.over('#ffcf70', rect(x - 0.02, top + 0.03, x + 0.015, top + 0.06) * 0.85)
    # orchard fence and fruit trees
    for x in (0.52, 0.58, 0.66, 0.78, 0.9):
        K.tree(cv, x, 0.76, 0.12, leaf='#5a8a36')
        cv.add('#e05030', ells([(x - 0.02, 0.69, 0.006, 0.006), (x + 0.015, 0.68, 0.006, 0.006), (x, 0.705, 0.006, 0.006)]) * 0.9)
    posts = [(x - 0.007, 0.74, x + 0.007, 0.83) for x in np.arange(0.36, 1.05, 0.08)]
    cv.shape(union(rects(posts), lines([((0.36, 0.765), (1.05, 0.765)), ((0.36, 0.8), (1.05, 0.8))], 0.009)), '#8a6a44', bevel=0.004, gloss=0.2, shadow=0.3)
    # the dark pine woods at the left
    for (x, b, s) in ((0.02, 0.96, 0.62), (0.13, 0.9, 0.5), (0.24, 0.84, 0.36), (-0.03, 0.78, 0.4), (0.31, 0.79, 0.24)):
        K.tree(cv, x, b, s, kind='pine', leaf='#1e4a2c', trunk='#3a2a1c')
    cv.add('#ffcc70', poly([(0.26, 0.4), (0.4, 0.4), (0.4, 1.0), (0.26, 1.0)], soft=10) * 0.0)
    # the lynx crouching at the edge of the woods, watching the houses
    lynx(cv, 0.36, 0.93, 0.36, d=1, lit='#ffd890')
    # the ranger with binoculars, watching the lynx (bottom right)
    hand, m, hh = person(cv, 0.84, 1.12, 0.52, '#4a5a34', skin=SKINS[1], d=-1, arm=(110, 200), arm2=(100, 195), hat='cap', hatc='#3a4a28', sh=0.3, lit=('#ffd890', -1, -0.3, 0.5))
    hx, hy, hr = hh
    bx = hx - hr * 1.4
    cv.shape(rects([(bx - hr * 0.6, hy - hr * 0.55, bx + hr * 0.5, hy - hr * 0.05), (bx - hr * 0.6, hy + hr * 0.05, bx + hr * 0.5, hy + hr * 0.55)]), '#1e2024', bevel=0.004, gloss=0.5, shadow=0.2)
    rim(cv, m, '#ffd890', -1, -0.4, 0.6, 0.007)
    return fin(cv)


ICONS['hz_wilderness_predators'] = hz_wilderness_predators


SHADOW_TOWERS = ((-27, 0.62), (-21, 1.1), (-17, 1.9), (-14, 3.3))


def _tower_shade(hb):
    """Long shadow stripes thrown across the valley floor (toward +angle) by the row of towers."""
    m = np.ones_like(hb.Z)
    for (ang, Z) in SHADOW_TOWERS:
        wz = 0.07 + 0.012 * Z
        a0 = ang / 360.0
        a1 = a0 + 0.2
        inz = smooth(wz, wz * 0.75, np.abs(hb.Z - Z))
        ina = smooth(a0 - 0.002, a0 + 0.004, hb.a) * smooth(a1 + 0.03, a1 - 0.03, hb.a)
        m = m * (1 - 0.68 * inz * ina)
    return m


def hz_shadow_line():
    cv = Canvas(3116)
    H = habitat(cv, 'gold', eye=0.24, vy=0.36, f=0.6, city=0.06, forest=0.12, water=0.08, seed=33, river=False,
                windows=((268, 18), (150, 8)), axis=False, side=(80, 0.35), shade=_tower_shade, hmax=0.6, glow=0.12,
                over=dict(tint=(1.14, 1.04, 0.84)))
    shadow = (1 - _tower_shade(H)) * H.land
    cv.over('#1a3050', shadow * 0.3)
    # old low houses in the valley (some of them in the shadows)
    walls, roofs = [], []
    for (ang, Z) in ((4, 0.62), (10, 0.7), (16, 0.82), (-4, 1.0), (22, 1.1), (8, 1.35), (14, 1.7), (2, 2.1)):
        x, y, sc = hproj(H, ang, Z)
        w_, r_ = house_masks(x, y, 0.07 * sc, ang)
        walls.append(w_); roofs.append(r_)
    hm_w, hm_r = union(*walls), union(*roofs)
    cv.shape(hm_w, '#f0e0c0', bevel=0.003, shadow=0.2, outline=0.4, ow=0.004)
    cv.shape(hm_r, '#b05030', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.mul(union(hm_w, hm_r) * shadow, 0.55)
    # the new towers along the left of the valley: lit face toward the window, dark face toward the valley
    for (ang, Z) in sorted(SHADOW_TOWERS, key=lambda t: -t[1]):
        x, y, sc = hproj(H, ang, Z)
        hgt, w = 0.7 * sc, 0.085 * sc
        body = rot(rect(x - w, y - hgt, x + w, y), ang, x, y)
        litf = rot(rect(x - w, y - hgt, x - w * 0.15, y), ang, x, y)
        cv.shape(body, '#3e4858', bevel=0.003, gloss=0.3, shadow=0.15, outline=0.55, ow=0.005)
        cv.over(vgrad('#fff0cc', '#e0c890', y - hgt, y), litf * 0.95)
        cols_ = rects([(x - w + w * 0.18 * k + w * 0.05, y - hgt + w * 0.3, x - w + w * 0.18 * k + w * 0.11, y - w * 0.3) for k in range(10)], 0.6)
        cv.mul(rot(cols_, ang, x, y) * body, 0.3)
        cv.shape(rot(union(rect(x - w * 1.12, y - hgt - 0.008, x + w * 1.12, y - hgt + 0.004), rect(x - w * 0.15, y - hgt - 0.05 * sc, x + w * 0.15, y - hgt)), ang, x, y),
                 '#e8e0d0', bevel=0.002, shadow=0, outline=0.45, ow=0.003)
    # foreground field, lying in a tower's shadow; sunlit field beyond its edge
    gm = poly([(XMIN, 0.8), (0.5, 0.79), (XMAX, 0.8), (XMAX, 1.1), (XMIN, 1.1)])
    cv.shape(gm, vgrad('#3e5a34', '#1e3020', 0.79, 1.0), bevel=0, shadow=0.3, outline=0.4)
    cv.mul(lines([((x, 1.0), (0.5 + (x - 0.5) * 0.3, 0.8)) for x in np.arange(-0.4, 1.5, 0.12)], 0.006) * gm, 0.25)
    # the farmers, standing in the shade, looking up at the towers (to the left)
    for (x, b, s, c, hat) in ((0.52, 1.06, 0.48, '#6a5038', 'cap'), (0.7, 1.02, 0.4, '#3a5a6a', 'hair'), (0.86, 1.08, 0.5, '#7a4a3a', 'tall')):
        hand, m, hh = person(cv, x, b, s, c, skin=SKINS[int(x * 7) % 6], d=-1, arm=(80, 160) if hat == 'cap' else 15, arm2=10,
                             hat=hat, hatc='#4a3a24', sh=0.3, lean=-0.15)
        rim(cv, m, '#ffe0a0', -1, -0.3, 0.55, 0.007)
    cv.shape(line([(0.2, 1.1), (0.24, 0.8)], 0.012), '#8a6a44', bevel=0.004, shadow=0.3)
    cv.shape(poly([(0.19, 0.8), (0.29, 0.8), (0.27, 0.83), (0.2, 0.83)]), '#9aa0a8', bevel=0.004, gloss=0.5, shadow=0.2)
    return fin(cv)


ICONS['hz_shadow_line'] = hz_shadow_line


def hz_far_side():
    cv = Canvas(3118)
    H = habitat(cv, 'day', eye=0.05, vy=0.86, f=0.42, city=0.55, forest=0.12, water=0.08, seed=41, river=False,
                windows=((60, 9), (300, 9)), axis=False, hmax=0.55, haze=4.5, city_scale=0.8, glow=0.05)
    # one street runs right round the habitat: its houses stand on the floor, on the walls, and hang from the sky,
    # every one pointing at the axis; the teal partisans stand on the overhead part of it
    Zr = 1.2
    ring_band = []
    for k in range(0, 73):
        ang = 90 + k * 2.5
        x, y, sc = hproj(H, ang, Zr)
        ring_band.append((x, y))
    cv.shape(line(ring_band, 0.03), '#b8b0a0', bevel=0.006, gloss=0.2, shadow=0.2, outline=0.4, ow=0.004)
    walls, roofs, trunks, crowns, wins = [], [], [], [], []
    for i, ang in enumerate((100, 116, 132, 146, 160, 200, 214, 228, 244, 260)):
        x, y, sc = hproj(H, ang, Zr)
        s = 0.3 * sc
        w_, r_ = house_masks(x, y, s, ang, w=0.9)
        walls.append(w_); roofs.append(r_)
        wins.append(rot(rect(x - s * 0.12, y - s * 0.42, x + s * 0.12, y - s * 0.2), ang, x, y))
    for ang in (108, 139, 153, 207, 221, 252):
        x, y, sc = hproj(H, ang, Zr)
        t_, c_ = tree_masks(x, y, 0.28 * sc, ang)
        trunks.append(t_); crowns.append(c_)
    cv.shape(union(*walls), '#f4ead6', bevel=0.006, gloss=0.2, shadow=0.25, outline=0.55, ow=0.005)
    cv.shape(union(*roofs), '#c4583a', bevel=0.006, gloss=0.3, shadow=0.0, outline=0.55, ow=0.005)
    cv.shape(union(*wins), '#4a6a8a', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.shape(union(*trunks), '#6a4a2a', bevel=0.003, shadow=0, outline=0.4, ow=0.004)
    cv.shape(union(*crowns), '#4a9a40', bevel=0.012, gloss=0.2, shadow=0.0, outline=0.55, ow=0.005)
    tm, fm = [], []
    for ang in (168, 173, 178, 183, 188, 193):
        x, y, sc = hproj(H, ang, Zr)
        s = 0.2 * sc
        m, hand = fig(x, y, s, 1 if ang < 180 else -1, 172, 150)
        tm.append(rot(m, ang, x, y))
        fx, fy = hand
        dd = 1 if ang < 180 else -1
        fl = union(line([(fx, fy + s * 0.1), (fx, fy - s * 0.55)], s * 0.05),
                   poly([(fx, fy - s * 0.55), (fx + dd * s * 0.45, fy - s * 0.5), (fx + dd * s * 0.42, fy - s * 0.28), (fx, fy - s * 0.3)]))
        fm.append(rot(fl, ang, x, y))
    cv.shape(union(*tm), '#137a7a', bevel=0.003, shadow=0.1, outline=0.55, ow=0.004)
    cv.shape(union(*fm), '#22d0c4', bevel=0.003, gloss=0.4, shadow=0.1, outline=0.55, ow=0.004)
    # this side: an orange crowd shaking fists and banners upward
    oc = ['#f07a1a', '#e85a10', '#ff9a30', '#d86a20']
    cv.shape(band(0.86, 1.1), vgrad('#c8b898', '#8a7a60', 0.86, 1.0), bevel=0, shadow=0.3, outline=0.5)
    hands = crowd(cv, np.arange(0.0, 1.05, 0.06), 0.93, 0.2, oc, cv.rng, arms=(150, 178), low=0.3)
    for i, hnd in enumerate(hands[1::3]):
        flag(cv, hnd[0], hnd[1] + 0.01, 0.16, '#ff8a1c', d=1 if i % 2 else -1, wave=0.01)
    hands = crowd(cv, (0.08, 0.3, 0.52, 0.74, 0.94), 1.1, 0.42, oc[1:] + oc[:1], cv.rng, arms=(155, 178), low=0.2)
    for i, hnd in enumerate((hands[1], hands[3])):
        flag(cv, hnd[0], hnd[1] + 0.02, 0.3, '#ff7a10', d=1 if i else -1, wave=0.02)
    # fists: knot the raised hands
    cv.shape(ells([(h[0], h[1], 0.016, 0.016) for h in hands]), '#d8a07a', bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    return fin(cv)


ICONS['hz_far_side'] = hz_far_side


# ============================================================== 2. OUTSIDE VIEWS (hard one-sided light, black shadows)
def _l3(L):
    lx, ly, lz = L
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    return lx / n, ly / n, lz / n


def edge_of(m, w=0.004):
    return np.clip(np.clip(blur(m, w) * 2.6, 0, 1) - m, 0, 1)


def sphere(cv, cx, cy, r, col, L=(0.8, -0.45, 0.45), amb=0.03, spec=0.35, ol=0.5):
    lx, ly, lz = _l3(L)
    disc = ell(cx, cy, r, soft=1.0)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * lx + dy * ly + dz * lz, 0, 1)
    c = C(col) * (amb + (1 - amb) * lam[..., None]) + (lam ** 18 * spec)[..., None]
    if ol:
        cv.over((0.02, 0.02, 0.03), edge_of(disc) * ol)
    cv.over(np.clip(c, 0, 1), disc)
    return disc, lam


def hull_cyl(cv, p0, p1, r, col, L=(0.8, -0.45, 0.45), amb=0.03, spec=0.3, strips=(), rng=None, glitter=0,
             cap=True, capcol=None, ol=0.5, gl='#ffe6a0'):
    """Lit cylinder along p0 -> p1 (radius r): one side in sunlight, the other side black.  strips = (s0, s1) ranges
    across the hull (-1..1) that are window strips glittering with lights."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    s = ((XN - x0) * nx + (YN - y0) * ny) / r
    tt = ((XN - x0) * ux + (YN - y0) * uy) / ln
    m = line([p0, p1], 2 * r, soft=1.0, round_caps=False)
    lx, ly, lz = _l3(L)
    sc = np.clip(s, -1, 1)
    nz = np.sqrt(1 - sc * sc)
    lam = np.clip(sc * (nx * lx + ny * ly) + nz * lz, 0, 1)
    c = C(col) * (amb + (1 - amb) * lam[..., None]) + (lam ** 14 * spec)[..., None]
    if ol:
        cv.over((0.02, 0.02, 0.03), edge_of(m) * ol)
    cv.over(np.clip(c, 0, 1), m)
    for (s0, s1) in strips:
        sm = m * smooth(s0 - 0.03, s0 + 0.03, s) * smooth(s1 + 0.03, s1 - 0.03, s) * smooth(0.03, 0.07, tt) * smooth(0.97, 0.93, tt)
        cv.over('#0a1020', sm * 0.8)
        cv.add('#6a8ab0', sm * lam * 0.25)
        if glitter and rng is not None:
            es = []
            for _ in range(glitter):
                t_ = 0.06 + 0.88 * rng.random()
                ss = s0 + (s1 - s0) * rng.random()
                es.append((x0 + dx * t_ + nx * ss * r, y0 + dy * t_ + ny * ss * r, 0.0022, 0.0022))
            gm = ells(es, soft=0.8)
            cv.add(gl, gm)
            cv.glow(gm, gl, 0.006, 0.6)
    if cap:
        a = math.degrees(math.atan2(-dy, dx))
        cm = rot(ell(x1, y1, r * 0.32, r), a, x1, y1)
        cv.shape(cm, capcol or darken(col, 0.45), bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    return m


def wheel(cv, cx, cy, rx, ry, tw, col, L=(0.8, -0.45, 0.45), ang=0.0, amb=0.03, spokes=6, rng=None, lights=24, gl='#ffe6a0'):
    """Torus habitat (wheel) seen at an angle: lit tube, black shadow side, spokes and hub, window lights."""
    lx, ly, lz = _l3(L)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    X_, Y_ = XN - cx, YN - cy
    u = X_ * ca - Y_ * sa
    v = X_ * sa + Y_ * ca
    d = np.sqrt((u / rx) ** 2 + (v / ry) ** 2)
    di = np.sqrt((u / (rx - tw)) ** 2 + (v / max(ry - tw * 0.75, ry * 0.25)) ** 2)
    k = tw / rx
    mid = 1 - k / 2
    t_ = np.clip((1 - d) / np.maximum((1 - d) + (di - 1), 1e-4), 0, 1)
    s = 1 - 2 * t_
    m = smooth(1 + 0.008, 1 - 0.008, d) * smooth(1 - 0.012, 1 + 0.012, di)
    # spokes and hub first (they lie inside the ring)
    pts = []
    for i in range(spokes):
        t = 2 * math.pi * i / spokes + 0.3
        pu, pv = rx * mid * math.cos(t), ry * mid * math.sin(t)
        pts.append(((cx, cy), (cx + pu * ca + pv * sa, cy - pu * sa + pv * ca)))
    spm = lines(pts, max(0.003, rx * 0.04))
    cv.shape(spm, darken(col, 0.35), bevel=0.002, gloss=0.2, shadow=0, outline=0.4, ow=0.004)
    sphere(cv, cx, cy, ry * 0.45 + rx * 0.05, col, L, amb)
    ru, rv = u / (rx * rx), v / (ry * ry)
    rn = np.sqrt(ru * ru + rv * rv) + 1e-6
    ru, rv = ru / rn, rv / rn
    sxv, syv = ru * ca + rv * sa, -ru * sa + rv * ca
    sc = np.clip(s, -1, 1)
    lam = np.clip(sc * (sxv * lx + syv * ly) + np.sqrt(1 - sc * sc) * lz, 0, 1)
    c = C(col) * (amb + (1 - amb) * lam[..., None]) + (lam ** 14 * 0.3)[..., None]
    cv.over((0.02, 0.02, 0.03), edge_of(m) * 0.5)
    cv.over(np.clip(c, 0, 1), m)
    if lights and rng is not None:
        es = []
        for i in range(lights):
            t = 2 * math.pi * rng.random()
            pu, pv = rx * mid * math.cos(t), ry * mid * math.sin(t)
            es.append((cx + pu * ca + pv * sa, cy - pu * sa + pv * ca, 0.0024, 0.0024))
        gm = ells(es, soft=0.8)
        cv.add(gl, gm)
        cv.glow(gm, gl, 0.006, 0.6)
    return m


def plate(cv, pts, c0='#fffbe8', c1='#d8b060', frame='#3a3020'):
    """Flat mirror plate: bright gradient, a diagonal specular streak and a thin dark rim."""
    m = poly(pts)
    cv.over((0.02, 0.02, 0.03), edge_of(m) * 0.6)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    cv.over(hgrad(c0, c1, min(xs), max(xs)), m)
    cx_, cy_ = sum(xs) / len(xs), sum(ys) / len(ys)
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    streak = rot(rect(cx_ - span * 0.06, cy_ - span, cx_ + span * 0.06, cy_ + span, soft=3.0), 35, cx_, cy_)
    cv.add('#ffffff', streak * m * 0.45)
    cv.add('#9fc8ff', m * vmask(max(ys), min(ys)) * 0.12)
    return m


def sun(cv, x, y, r=0.02, glow=0.35, col='#fff2c8'):
    cv.add('#ffcf70', rmask(x, y, glow * 2.2) ** 3 * 0.55)
    cv.add(col, rmask(x, y, glow) ** 2 * 0.9)
    cv.add('#ffffff', ell(x, y, r, soft=2.0))


def hz_orbital_census_200():
    cv = Canvas(3102)
    K.space(cv, '#05060c', nstars=55)
    L = (0.75, -0.55, 0.65)
    sun(cv, 0.95, 0.1, 0.02, 0.3)
    K.planet(cv, 0.13, 0.87, 0.07, 'earth', light=(0.7, -0.6))
    rng = cv.rng
    # far small members of the cluster
    hull_cyl(cv, (0.5, 0.1), (0.72, 0.19), 0.022, '#d8c8a4', L, strips=((-0.3, 0.1),), rng=rng, glitter=10)
    sphere(cv, 0.86, 0.6, 0.035, '#dccca8', L)
    wheel(cv, 0.2, 0.2, 0.09, 0.035, 0.022, '#d0c4a4', L, ang=8, rng=rng, lights=12, spokes=4)
    # transit tubes with lit cars
    tubes = [((0.3, 0.5), (0.36, 0.25)), ((0.6, 0.36), (0.78, 0.55)), ((0.52, 0.74), (0.66, 0.66)), ((0.62, 0.17), (0.6, 0.31)),
             ((0.26, 0.24), (0.2, 0.42)), ((0.84, 0.6), (0.9, 0.45))]
    cv.shape(lines(tubes, 0.006), '#8a8478', bevel=0.002, gloss=0.4, shadow=0, outline=0.5, ow=0.004)
    cars = []
    for (p, q) in tubes:
        for t in (0.3, 0.65):
            cars.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 0.006, 0.006))
    cm = ells(cars, soft=1.0)
    cv.glow(cm, '#ffe090', 0.01, 0.9)
    cv.add('#fff4d0', cm)
    # Bernal spheres
    for (x, y, r) in ((0.38, 0.22, 0.07), (0.52, 0.8, 0.06)):
        sphere(cv, x, y, r, '#d4c4a0', L)
        band_ = ell(x, y, r, soft=1.0) * smooth(0.012, 0.004, np.abs(YN - y - r * 0.05))
        cv.over('#0a1020', band_ * 0.85)
        es = [(x - r * 0.85 + r * 1.7 * rng.random(), y + r * 0.05, 0.0024, 0.0024) for _ in range(9)]
        gm = ells(es, soft=0.8) * ell(x, y, r)
        cv.add('#ffe6a0', gm)
        cv.glow(gm, '#ffe6a0', 0.006, 0.6)
    # the big wheel
    wheel(cv, 0.75, 0.43, 0.17, 0.075, 0.045, '#e0d0ac', L, ang=-14, rng=rng, lights=34)
    # the great cylinder; its long flat mirrors hinge at the sunward end and splay out like petals
    p0, p1 = (0.08, 0.68), (0.6, 0.42)
    ux, uy = (p1[0] - p0[0]), (p1[1] - p0[1])
    for (sg, c0, c1) in ((-1, '#fffaf0', '#d8b868'), (1, '#c8b080', '#6a5a38')):
        nx_, ny_ = -uy * sg, ux * sg
        nn = math.hypot(nx_, ny_)
        nx_, ny_ = nx_ / nn, ny_ / nn
        h0 = (p1[0] + nx_ * 0.075, p1[1] + ny_ * 0.075)
        h1 = (p0[0] + ux * 0.15 + nx_ * 0.075, p0[1] + uy * 0.15 + ny_ * 0.075)
        o1 = (h1[0] + nx_ * 0.13, h1[1] + ny_ * 0.13)
        o0 = (h0[0] + nx_ * 0.05, h0[1] + ny_ * 0.05)
        pm = plate(cv, [h0, h1, o1, o0], c0, c1)
        cv.mul(lines([((h0[0] + (h1[0] - h0[0]) * q, h0[1] + (h1[1] - h0[1]) * q), (o0[0] + (o1[0] - o0[0]) * q, o0[1] + (o1[1] - o0[1]) * q)) for q in (0.33, 0.66)], 0.003) * pm, 0.25)
        if sg < 0:
            cv.glow(pm, '#fff2c0', 0.03, 0.35)
    hull_cyl(cv, p0, p1, 0.075, '#e6d8b6', L, amb=0.05, strips=((-0.62, -0.3), (0.1, 0.42)), rng=rng, glitter=70)
    return fin(cv)


ICONS['hz_orbital_census_200'] = hz_orbital_census_200


def hz_orbital_census_300():
    cv = Canvas(3103)
    cv.fill(vgrad('#040306', '#0a0608'))
    K.stars(cv, 40)
    sx, sy = 0.56, 0.4
    rx, ry, tilt = 0.5, 0.11, -7
    ta = math.radians(tilt)
    rng = cv.rng

    def ringpts(front, n):
        es = []
        for _ in range(n):
            t = rng.random() * 2 * math.pi
            fr = math.sin(t)
            if (fr > 0) != front:
                continue
            j = 1 + (rng.random() - 0.5) * 0.08
            u, v = rx * j * math.cos(t), ry * j * math.sin(t) + (rng.random() - 0.5) * 0.012
            r = 0.0016 + (0.0016 + 0.004 * max(fr, 0)) * rng.random() ** 2
            es.append((sx + u * math.cos(ta) + v * math.sin(ta), sy - u * math.sin(ta) + v * math.cos(ta), r, r))
        return es

    band_m = rot(sub(ell(sx, sy, rx * 1.03, ry * 1.25), ell(sx, sy, rx * 0.96, ry * 0.75)), tilt, sx, sy)
    cv.add('#c08a30', blur(band_m, 0.01) * 0.35)
    bk = ells(ringpts(False, 1400), soft=0.8)
    cv.add('#e8c890', bk * 0.75)
    sun(cv, sx, sy, 0.03, 0.34)
    K.rays(cv, sx, sy, '#fff0c0', n=10, strength=0.12, length=0.6)
    fm = ells(ringpts(True, 1400), soft=0.8)
    cv.add('#fff0c8', fm)
    cv.glow(fm, '#ffd890', 0.008, 0.6)
    # the nearest habitats of the band, big enough to show windows and mirrors
    L = (-0.8, -0.3, 0.5)
    for (x, y, s) in ((0.78, 0.6, 0.075), (0.62, 0.66, 0.055)):
        plate(cv, [(x - s * 0.9, y - s * 0.55), (x + s * 1.1, y - s * 1.25), (x + s * 1.15, y - s * 1.0), (x - s * 0.85, y - s * 0.3)], '#fff8e0', '#c89848')
        hull_cyl(cv, (x - s * 1.2, y + s * 0.3), (x + s * 1.1, y - s * 0.45), s * 0.38, '#c8b896', L, strips=((-0.4, 0.0),), rng=rng, glitter=12)
    wheel(cv, 0.46, 0.7, 0.07, 0.025, 0.014, '#c8b896', L, ang=6, rng=rng, lights=10, spokes=4)
    # tiny blue Earth far off
    cv.glow(ell(0.88, 0.22, 0.008), '#5aa0ff', 0.02, 0.8)
    K.planet(cv, 0.88, 0.22, 0.009, 'earth', light=(-0.6, 0.0))
    # the window and the watcher in silhouette
    win = rrect(0.04, 0.04, 0.96, 0.82, 0.08)
    cv.over('#0a0806', sub(band(-0.1, 1.1), win))
    cv.add('#c89040', np.clip(sub(rrect(0.035, 0.035, 0.965, 0.825, 0.085), win), 0, 1) * 0.0)
    rimm = sub(rrect(0.035, 0.035, 0.965, 0.83, 0.085), rrect(0.05, 0.05, 0.95, 0.81, 0.075))
    cv.shape(rimm, '#2a2018', bevel=0.006, gloss=0.4, shadow=0, outline=0.4)
    cv.add('#ffcf80', rimm * vmask(0.8, 0.0) * hmask(0.0, 0.9) * 0.25)
    cv.shape(rect(XMIN, 0.81, XMAX, 0.86), '#1a1410', bevel=0.008, gloss=0.4, shadow=0.3)
    m = union(ell(0.21, 0.44, 0.056, 0.068), rect(0.19, 0.48, 0.235, 0.56),
              poly([(0.06, 0.66), (0.1, 0.57), (0.3, 0.57), (0.36, 0.64), (0.38, 1.1), (0.02, 1.1)]),
              ell(0.11, 0.6, 0.05, 0.04), ell(0.31, 0.6, 0.05, 0.04),
              line([(0.32, 0.6), (0.43, 0.52), (0.46, 0.38)], 0.045), ell(0.465, 0.37, 0.022, 0.03))
    cv.over('#050404', m)
    rim(cv, m, '#ffd890', 1, -0.5, 0.75, 0.006)
    return fin(cv, vig=0.35)


ICONS['hz_orbital_census_300'] = hz_orbital_census_300


THERMAL = ((0.0, '#020208'), (0.08, '#061040'), (0.16, '#1036b0'), (0.28, '#3a0c80'), (0.42, '#9a1478'),
           (0.58, '#e8401c'), (0.74, '#ff9418'), (0.88, '#ffe060'), (1.0, '#fffde8'))


def thermal(T):
    T = np.asarray(T, np.float32)
    xs = [s for s, _ in THERMAL]
    cs = [C(c) for _, c in THERMAL]
    out = np.zeros(T.shape + (3,), np.float32)
    for ch in range(3):
        out[..., ch] = np.interp(np.clip(T, 0, 1), xs, [c[ch] for c in cs])
    return out


def hz_long_hot_week():
    cv = Canvas(3106)
    T = 0.03 + 0.03 * noise(cv.rng, 4, 3)
    cv.fill(thermal(T))
    P0, VP = (-0.04, 0.97), (1.3, 0.5)
    kk = 0.36

    def tp(u):
        q = 1.0 / (1 + kk * u)
        return (VP[0] + (P0[0] - VP[0]) * q, VP[1] + (P0[1] - VP[1]) * q), q

    def tpaint(m, Tf, ol=0.55):
        cv.shape(m, thermal(Tf), bevel=0, gloss=0, shadow=0, outline=ol, grad=0, ow=0.006)

    # the hull: a great cylinder receding to the right, warm on top
    a0, _ = tp(-0.3)
    a1, _ = tp(12)
    hm = poly([a0, a1, (1.4, 0.62), (1.4, 1.3), (-0.3, 1.3)])
    tpaint(hm, 0.6 + 0.12 * np.clip(1 - (YN - 0.6) / 0.5, 0, 1) + 0.04 * noise(cv.rng, 12, 2))
    seams = []
    for u in np.arange(0.5, 10, 1.0):
        (x, y), q = tp(u)
        seams.append(((x, y), (x - 0.02 * q, y + 0.5 * q)))
    cv.over(thermal(0.5), lines(seams, 0.004) * hm * 0.7)
    # radiator fins, far to near; two in the middle are dead and cold
    dead = (3, 4)
    for k in range(9, -1, -1):
        (x0, y0), q = tp(k + 0.15)
        (x1, y1), q1 = tp(k + 0.62)
        h0, h1 = 0.72 * q, 0.72 * q1
        lean = 0.16
        pts = [(x0, y0), (x1, y1), (x1 + lean * h1, y1 - h1), (x0 + lean * h0, y0 - h0)]
        m = poly(pts)
        frac = np.clip((y0 - YN) / h0, 0, 1)
        if k in dead:
            Tf = 0.12 + 0.06 * (1 - frac) + 0.02 * noise(cv.rng, 30, 1)
        else:
            Tf = 0.88 - 0.34 * frac + 0.04 * noise(cv.rng, 20, 2)
        tpaint(m, Tf)
        # coolant channels running up the fin, and its dark thickness edge
        ch = lines([((x0 + (x1 - x0) * f_, y0 + (y1 - y0) * f_), (x0 + (x1 - x0) * f_ + lean * (h0 + (h1 - h0) * f_), y0 + (y1 - y0) * f_ - (h0 + (h1 - h0) * f_)))
                    for f_ in (0.2, 0.4, 0.6, 0.8)], 0.0035)
        cv.over(thermal(Tf + (0.07 if k not in dead else 0.03)), ch * m)
        ed = poly([(x1, y1), (x1 + 0.012 * q1, y1 - 0.004), (x1 + 0.012 * q1 + lean * h1, y1 - h1 - 0.004), (x1 + lean * h1, y1 - h1)])
        tpaint(ed, (0.08 if k in dead else 0.45) + 0.0 * YN, 0.4)
    # the manifold pipe along the roots, cracked between the dead fins
    pts = [tp(u)[0] for u in np.linspace(-0.3, 11, 40)]
    pipe = line([(x, y - 0.014 * tp(0)[1]) for (x, y) in pts], 0.022)
    tpaint(pipe, 0.92)
    (cx_, cy_), qc = tp(3.85)
    cy_ -= 0.014
    cv.shape(poly([(cx_ - 0.014, cy_ - 0.014), (cx_ + 0.004, cy_ + 0.003), (cx_ + 0.016, cy_ - 0.016), (cx_ + 0.002, cy_ - 0.004)]), '#1a0a20', bevel=0, shadow=0, outline=0.3)
    # glittering spray of escaping coolant, drifting up and toward the viewer
    es = []
    for _ in range(300):
        q = cv.rng.random()
        dist = q ** 0.7 * 0.5
        ang = math.radians(-112 + (cv.rng.random() - 0.5) * 46 * (0.4 + q))
        r = 0.0018 + 0.0045 * cv.rng.random() ** 3
        es.append((cx_ + math.cos(ang) * dist, cy_ + math.sin(ang) * dist, r, r))
    sm = ells(es, soft=0.8)
    cv.glow(sm, '#9fe8ff', 0.012, 0.8)
    cv.add('#e8fbff', sm)
    cv.add('#7fd0ff', poly([(cx_, cy_), (cx_ - 0.3, cy_ - 0.45), (cx_ - 0.05, cy_ - 0.5)], soft=14) * 0.14)
    # the tether gantry, with suited workers crawling along it toward the leak
    g0, g1 = (-0.08, 0.36), (cx_ - 0.1, cy_ - 0.3)
    gm = union(line([g0, g1], 0.012), line([(g0[0], g0[1] + 0.04), (g1[0], g1[1] + 0.03)], 0.008))
    n = 10
    gm = union(gm, lines([((g0[0] + (g1[0] - g0[0]) * i / n, g0[1] + (g1[1] - g0[1]) * i / n),
                           (g0[0] + (g1[0] - g0[0]) * (i + 1) / n, g0[1] + (g1[1] - g0[1]) * (i + 1) / n + 0.035)) for i in range(n)], 0.005))
    tpaint(gm, 0.34, 0.6)
    tilt_ = math.degrees(math.atan2(-(g1[1] - g0[1]), g1[0] - g0[0]))
    teth = []
    for (t, s) in ((0.2, 0.22), (0.5, 0.19), (0.78, 0.16)):
        x, y = g0[0] + (g1[0] - g0[0]) * t, g0[1] + (g1[1] - g0[1]) * t
        m, hand = fig(x, y + s * 0.2, s, 1, (120, 70), (60, 110), stride=0.3)
        hdm = ell(x + s * 0.02, y + s * 0.2 - s * 0.9, s * 0.13)
        pk = rrect(x - s * 0.22, y + s * 0.2 - s * 0.8, x - s * 0.08, y + s * 0.2 - s * 0.45, 0.01)
        body = rot(union(m, hdm, pk), tilt_ - 75, x, y)
        tpaint(body, 0.9 + 0.08 * noise(cv.rng, 30, 1), 0.7)
        cv.over(thermal(0.45), rot(ell(x + s * 0.07, y + s * 0.2 - s * 0.9, s * 0.07, s * 0.05), tilt_ - 75, x, y))
        teth.append(((x, y + 0.01), (x - 0.03, y + 0.06), (x - 0.07, y + 0.035)))
    cv.over(thermal(0.3), lines(teth, 0.003))
    # sensor look: faint scan lines and corner brackets
    cv.mul(((YN * U / 3.0) % 2 < 1).astype(np.float32) * 0.06, 1.0)
    br = []
    for (x, y, dx, dy) in ((0.11, 0.11, 1, 1), (0.89, 0.11, -1, 1), (0.11, 0.89, 1, -1), (0.89, 0.89, -1, -1)):
        br += [((x, y), (x + dx * 0.07, y)), ((x, y), (x, y + dy * 0.07))]
    cv.add('#c8d8e8', lines(br, 0.005) * 0.55)
    cv.add('#c8d8e8', ring(0.5, 0.5, 0.03, 0.03, 0.004) * 0.35)
    return fin(cv, vig=0.4)


ICONS['hz_long_hot_week'] = hz_long_hot_week


# ============================================================== 3. HALLS, TANKS AND LABS
def paddles(cv, hands, s, cols, rng, main=0.8):
    groups = {}
    for (hx, hy) in hands:
        c = cols[0] if rng.random() < main else cols[1 + int(rng.integers(0, len(cols) - 1))]
        m = union(line([(hx, hy + s * 0.02), (hx, hy - s * 0.14)], max(0.003, s * 0.025)), ell(hx, hy - s * 0.2, s * 0.11))
        groups[c] = union(groups[c], m) if c in groups else m
    for c, m in groups.items():
        cv.shape(m, c, bevel=max(0.003, s * 0.03), gloss=0.4, shadow=0.2, outline=0.5, ow=0.004)


def hz_day_length_vote():
    cv = Canvas(3108)
    habitat(cv, 'day', eye=0.12, vy=0.42, f=0.5, city=0.35, forest=0.15, water=0.12, seed=13,
            windows=((180, 12), (60, 8), (300, 8)), hmax=0.6)
    # the curved back wall of the round hall with its tall window
    top = [(0.12 + 0.76 * i / 20, 0.12 - 0.06 * math.sin(math.pi * i / 20)) for i in range(21)]
    bot = [(0.88 - 0.76 * i / 20, 0.56 + 0.035 * math.sin(math.pi * i / 20)) for i in range(21)]
    wm = poly(top + bot)
    wall = sub(band(-0.1, 0.66), wm)
    cv.shape(wall, vgrad('#f4efe6', '#c8bca8', 0.0, 0.66), bevel=0.02, gloss=0.2, shadow=0, outline=0.5)
    cv.mul(blur(shift(wm, 0, 0), 0.01) * wm * 0.0, 0)
    cv.mul(wm * (1 - blur(wm, 0.015)) * 2, 0.4)
    mull = []
    for x in (0.31, 0.5, 0.69):
        yb = 0.56 + 0.035 * math.sin(math.pi * (x - 0.12) / 0.76)
        mull.append((x - 0.012, 0.0, x + 0.012, yb))
    cv.shape(union(rects(mull), line([(0.12, 0.3), (0.88, 0.3)], 0.01)) * wm, '#ece4d6', bevel=0.006, gloss=0.3, shadow=0.35, outline=0.45)
    for x in (0.06, 0.94):
        cv.shape(rect(x - 0.035, -0.05, x + 0.035, 0.66), '#e8e0d0', bevel=0.02, gloss=0.3, shadow=0.35)
    # tiers of warm wooden benches
    cv.shape(band(0.6, 1.1), vgrad('#a8703c', '#5a3418', 0.6, 1.0), bevel=0, shadow=0.4, outline=0.5)
    for (y, ry) in ((0.66, 0.03), (0.74, 0.04), (0.84, 0.05), (0.96, 0.06)):
        cv.shape(arc(0.5, y - ry, 0.9, ry, 0, 180, 0.012), '#d8a060', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.4)
    # the dais with the model sun and mirror, and the speaker
    cv.shape(union(ell(0.5, 0.64, 0.2, 0.035), rect(0.3, 0.64, 0.7, 0.69)), '#f2ece2', bevel=0.012, gloss=0.3, shadow=0.4)
    cv.shape(rect(0.394, 0.52, 0.406, 0.645), '#8a7a6a', bevel=0.003, shadow=0.2)
    cv.glow(ell(0.4, 0.5, 0.045), '#ffd040', 0.05, 0.9)
    cv.shape(ell(0.4, 0.5, 0.045), rgrad(0.385, 0.485, 0.06, '#fffbd0', '#ffa020'), bevel=0.02, gloss=0.5, shadow=0.2)
    cv.shape(line([(0.47, 0.645), (0.47, 0.54)], 0.008), '#8a7a6a', bevel=0.003, shadow=0.2)
    cv.shape(poly([(0.445, 0.5), (0.5, 0.52), (0.495, 0.575), (0.44, 0.555)]), '#e8f0f8', bevel=0.006, gloss=0.8, shadow=0.3)
    cv.add('#fff0a0', poly([(0.44, 0.5), (0.5, 0.52), (0.6, 0.62), (0.58, 0.66)], soft=6) * 0.2)
    person(cv, 0.6, 0.665, 0.2, '#2a4a7a', skin=SKINS[2], d=-1, arm=(95, 90), arm2=15, hat='hair', hatc='#1a1410', sh=0.3)
    # the citizens, seen from behind, almost all raising the same paddle colour
    pc = ['#4a4a5a', '#7a4a3a', '#3a5a6a', '#6a5a3a', '#5a3a5a', '#3a4a3a', '#8a6a4a']
    pcol = ['#3cbc5a', '#e8443a', '#3a7ae0']
    rng = cv.rng
    for (b, s, step) in ((0.79, 0.13, 0.05), (0.9, 0.2, 0.075), (1.08, 0.34, 0.15)):
        xs = np.arange(0.02 + rng.random() * 0.02, 1.0, step)
        hands = crowd(cv, xs, b, s, pc, rng, arms=(150, 176), low=0.85, skin=('#2a1a10', '#4a3020', '#6a4a2a', '#c8a070', '#1a1210'))
        paddles(cv, [h for i, h in enumerate(hands) if i % 7 != 3], s, pcol, rng, main=0.84)
    return fin(cv)


ICONS['hz_day_length_vote'] = hz_day_length_vote


def suitcase(cv, x, base, w, h, col):
    m = rrect(x - w / 2, base - h, x + w / 2, base, min(w, h) * 0.15)
    cv.shape(m, col, bevel=0.008, gloss=0.35, shadow=0.35)
    cv.shape(arc(x, base - h, w * 0.18, h * 0.12, 180, 360, 0.006), darken(col, 0.4), bevel=0.002, shadow=0, outline=0.3)
    cv.mul(rect(x - w / 2, base - h * 0.55, x + w / 2, base - h * 0.5) * m, 0.3)


def bundle(cv, x, base, r, col):
    m = ell(x, base - r * 0.8, r, r * 0.8)
    cv.shape(m, col, bevel=r * 0.5, gloss=0.2, shadow=0.35)
    cv.shape(ell(x, base - r * 1.55, r * 0.22, r * 0.18), darken(col, 0.25), bevel=0.004, shadow=0, outline=0.4)


def hz_newcomer_liner():
    cv = Canvas(3110)
    cv.fill(vgrad('#3c4854', '#1a2028'))
    vx, vy = 0.5, 0.36
    fw = (0.18, 0.12, 0.82, 0.58)
    # ceiling, walls, floor in perspective
    cv.shape(poly([(XMIN, -0.1), (XMAX, -0.1), (fw[2], fw[1]), (fw[0], fw[1])]), vgrad('#1c242e', '#36424e', -0.1, fw[1]), bevel=0, shadow=0, outline=0.4)
    cv.shape(poly([(XMIN, -0.1), (fw[0], fw[1]), (fw[0], fw[3]), (XMIN, 1.1)]), hgrad('#2a343e', '#46525e', 0.0, fw[0]), bevel=0, shadow=0, outline=0.4)
    cv.shape(poly([(XMAX, -0.1), (fw[2], fw[1]), (fw[2], fw[3]), (XMAX, 1.1)]), hgrad('#46525e', '#2a343e', fw[2], 1.0), bevel=0, shadow=0, outline=0.4)
    cv.shape(poly([(fw[0], fw[3]), (fw[2], fw[3]), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#5c6670', '#2c343c', fw[3], 1.0), bevel=0, shadow=0, outline=0.4)
    ribs = []
    for t in (0.25, 0.5, 0.75):
        xl = fw[0] - (fw[0] + 0.1) * t
        ribs += [((xl, fw[1] - (fw[1] + 0.1) * t), (xl, fw[3] + (1.1 - fw[3]) * t)),
                 ((1 - xl, fw[1] - (fw[1] + 0.1) * t), (1 - xl, fw[3] + (1.1 - fw[3]) * t))]
    cv.shape(lines(ribs, 0.012), '#56626e', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.4)
    cv.mul(lines([((vx + (x - vx) * 0.05, fw[3]), (x, 1.1)) for x in np.arange(-0.6, 1.7, 0.2)], 0.003), 0.25)
    lt = lines([((x, fw[1]), (vx + (x - vx) * 3.0, -0.1)) for x in (0.3, 0.5, 0.7)], 0.008)
    cv.glow(lt, '#cfe8ff', 0.02, 0.7)
    cv.add('#eef8ff', lt)
    # far wall with the open docking port
    cv.shape(rect(*fw), '#4e5a66', bevel=0.01, gloss=0.2, shadow=0, outline=0.5)
    pcx, pcy, pr = 0.5, 0.34, 0.19
    port = ell(pcx, pcy, pr)
    cv.mul(rects([(fw[0], y, fw[2], y + 0.004) for y in np.arange(fw[1] + 0.06, fw[3], 0.07)]) * sub(rect(*fw), port), 0.3)
    # the view through the port, painted on its own canvas and composited inside the opening:
    # black space and the nose of the long passenger ship coming in
    vw = Canvas(31101)
    vw.fill('#020308')
    K.stars(vw, 70)
    L = (-0.6, -0.6, 0.5)
    hull_cyl(vw, (0.95, 0.06), (0.5, 0.37), 0.1, '#eef0f2', L, amb=0.14, cap=False, ol=0.4)
    sphere(vw, 0.5, 0.37, 0.1, '#eef0f2', L, amb=0.14, ol=0.0)
    vw.over('#1a2a40', rot(ell(0.47, 0.335, 0.045, 0.017), 34, 0.47, 0.335))
    wl = ells([(0.575 + 0.055 * i, 0.315 - 0.038 * i, 0.007, 0.007) for i in range(7)])
    vw.add('#ffe0a0', wl * 0.9)
    vw.glow(wl, '#ffc060', 0.01, 0.5)
    cv.img = cv.img * (1 - port[..., None]) + vw.img * port[..., None]
    rimm = ring(pcx, pcy, pr + 0.012, pr + 0.012, 0.03)
    cv.shape(rimm, '#c8a028', bevel=0.01, gloss=0.5, shadow=0.3)
    seg = rimm * (np.sin(np.arctan2(YN - pcy, XN - pcx) * 12) > 0)
    cv.over('#1a1a1a', seg * 0.85)
    cv.add('#cfe0ff', port * 0.06)
    # the crowd of newcomers waiting on their luggage
    rng = cv.rng
    cols = ['#8a4a3a', '#3a5a7a', '#6a6a3a', '#7a3a5a', '#3a6a5a', '#9a7a4a', '#5a4a7a']
    for i, x in enumerate(np.arange(0.22, 0.8, 0.07)):
        suitcase(cv, x, 0.66, 0.045, 0.035, ['#7a5a3a', '#3a4a6a', '#8a3a2a', '#5a6a4a'][i % 4])
        sitter(cv, x + 0.005, 0.635, 0.1, cols[i % 7], skin=SKINS[i % 6], d=1 if i % 2 else -1, hat='hair', hatc='#2a1a10', sh=0.2)
    for (x, b, w, h, c) in ((0.1, 0.83, 0.12, 0.08, '#6a4a2a'), (0.32, 0.86, 0.1, 0.07, '#2a4a6a'), (0.88, 0.84, 0.13, 0.08, '#7a2a2a')):
        suitcase(cv, x, b, w, h, c)
    bundle(cv, 0.2, 0.86, 0.05, '#b89a6a')
    bundle(cv, 0.74, 0.9, 0.06, '#8a9a7a')
    sitter(cv, 0.1, 0.77, 0.24, cols[1], skin=SKINS[0], d=1, hat='cloth', hatc='#a83a3a', sh=0.3)
    sitter(cv, 0.17, 0.8, 0.14, '#e0b030', skin=SKINS[0], d=1, arm='knee', hat='hair', hatc='#5a3a1a', sh=0.3)
    sitter(cv, 0.88, 0.78, 0.25, cols[4], skin=SKINS[4], d=-1, arm='fwd', hat='hair', hatc='#d8d8d0', sh=0.3)
    cv.shape(line([(0.83, 0.86), (0.79, 0.62)], 0.008), '#5a4a3a', bevel=0.003, shadow=0.2)
    # an old man asleep on the bundles
    sl = union(rot(rrect(0.6, 0.83, 0.76, 0.87, 0.02), 6, 0.68, 0.85), ell(0.6, 0.83, 0.022))
    cv.shape(rot(rrect(0.6, 0.835, 0.76, 0.875, 0.02), 6, 0.68, 0.85), '#6a5a8a', bevel=0.01, gloss=0.2, shadow=0.3)
    cv.shape(ell(0.605, 0.83, 0.022), SKINS[3], bevel=0.008, gloss=0.2, shadow=0.2)
    sitter(cv, 0.45, 0.98, 0.3, cols[3], skin=SKINS[2], d=1, arm='knee', hat='hood', hatc='#4a5a6a', sh=0.3)
    sitter(cv, 0.55, 0.98, 0.17, '#40a0d0', skin=SKINS[2], d=-1, arm='up', hat='hair', hatc='#1a1008', sh=0.3)
    # officials with glowing tablets
    for (x, b, s, d) in ((0.67, 0.84, 0.3, -1), (0.31, 0.76, 0.22, 1)):
        hand, m, hh = person(cv, x, b, s, '#24365a', skin=SKINS[1 if d > 0 else 5], d=d, arm=(40, 95), arm2=(30, 100), hat='cap', hatc='#1a2440', sh=0.3)
        tb = rot(rrect(hand[0] - s * 0.06, hand[1] - s * 0.1, hand[0] + s * 0.06, hand[1] + s * 0.01, 0.004), -d * 20, hand[0], hand[1])
        cv.shape(tb, '#7fe0ff', bevel=0.003, gloss=0.6, shadow=0.1, outline=0.5, ow=0.004)
        cv.glow(tb, '#7fe0ff', 0.02, 0.6)
        cv.over('#e8f0f8', rect(x - s * 0.11, b - s * 0.74, x + s * 0.11, b - s * 0.68) * m * 0.8)
    cv.add('#a8c8f0', band(-0.1, 1.1) * 0.05)
    return fin(cv)


ICONS['hz_newcomer_liner'] = hz_newcomer_liner


def hz_born_in_spin():
    cv = Canvas(3111)
    habitat(cv, 'day', eye=0.09, vx=0.3, vy=0.44, f=0.48, city=0.14, forest=0.3, water=0.12, seed=19,
            windows=((180, 11), (60, 8), (300, 8)), over=dict(tint=(1.02, 1.06, 0.9), haze='#d8e8c8'), hmax=0.62)
    # the pavilion wall on the right, and its round window on old Earth
    wl = poly([(0.55, -0.1), (XMAX, -0.1), (XMAX, 0.88), (0.55, 0.84)])
    cv.shape(wl, hgrad('#c4ccd4', '#8a96a2', 0.55, 1.0), bevel=0.02, gloss=0.2, shadow=0.45, outline=0.5)
    wx, wy, wr = 0.77, 0.38, 0.18
    wd = ell(wx, wy, wr)
    hz_ = wy + wr * 0.5
    cv.over(vgrad('#3a7ed0', '#e2f0fa', wy - wr, hz_), wd)
    cv.over('#ffffff', ell(wx - 0.05, wy - 0.05, 0.06, 0.012, soft=4.0) * wd * 0.5)
    cv.over(vgrad('#c8c49a', '#9aa070', hz_, wy + wr), wd * vmask(hz_ - 0.002, hz_ + 0.002))
    cv.mul(lines([((wx - wr, hz_ + 0.03), (wx + wr, hz_ + 0.03)), ((wx - wr, hz_ + 0.07), (wx + wr, hz_ + 0.07))], 0.002) * wd, 0.15)
    cv.shape(union(rect(wx + 0.06, hz_ - 0.016, wx + 0.064, hz_), ell(wx + 0.062, hz_ - 0.02, 0.008)) * wd, '#5a6a3a', bevel=0, shadow=0, outline=0.3)
    cv.add('#ffffff', wd * 0.06)
    cv.shape(ring(wx, wy, wr, wr, 0.03), '#d8dce2', bevel=0.014, gloss=0.6, shadow=0.4)
    # grassy slope
    gm = poly([(XMIN, 0.72), (0.3, 0.76), (0.6, 0.84), (XMAX, 0.86), (XMAX, 1.1), (XMIN, 1.1)])
    cv.shape(gm, vgrad('#7ab84c', '#3e7a30', 0.72, 1.0), bevel=0, shadow=0.4, outline=0.5)
    cv.over('#9ad060', gm * noise(cv.rng, 40, 2) * 0.25)
    cv.add('#fff4c0', gm * hmask(0.7, 0.0) * 0.1)
    # tall slender youngsters lounging; one lying back, one glancing at the window
    lit = ('#fff0c0', -0.6, -0.8, 0.4)
    sitter(cv, 0.13, 0.82, 0.28, '#3a7ad0', skin=SKINS[3], d=1, arm='knee', hat='hair', hatc='#5a3a1a', sh=0.3, lit=lit)
    sitter(cv, 0.32, 0.85, 0.32, '#f0c040', skin=SKINS[4], d=-1, arm='fwd', hat='bun', hatc='#1a1008', sh=0.3, lit=lit)
    s_ = 0.44
    m, _ = fig(0.02, 0.92, s_, 1, 175, 170, slim=0.8)
    lm = rot(m, -84, 0.02, 0.92)
    cv.shape(lm, '#e05a4a', bevel=0.008, gloss=0.2, shadow=0.3, outline=0.5)
    head(cv, 0.02 + 0.895 * s_, 0.92 - 0.094 * s_, 0.08 * s_, SKINS[1], 1, 'hair', '#2a1a10')
    hand, mm, hh = sitter(cv, 0.6, 0.98, 0.42, '#7a4ac0', skin=SKINS[0], d=1, arm='chin', hat='hair', hatc='#8a5a2a', sh=0.3, lit=lit)
    hx, hy, hr = hh
    cv.mul(line([(hx + hr * 0.25, hy - hr * 0.45), (hx + hr * 0.75, hy - hr * 0.3)], 0.006), 0.6)
    return fin(cv)


ICONS['hz_born_in_spin'] = hz_born_in_spin


def hz_cistern_scandal():
    cv = Canvas(3112)
    cv.fill(vgrad('#0a1420', '#040810'))
    # the vaulted tank: ribs and pipe runs
    for k, y in enumerate((0.06, 0.16, 0.27)):
        cv.shape(arc(0.5, y + 0.55, 0.75 - k * 0.06, 0.55, 190, 350, 0.02), '#1c2c3c', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.4)
    for (y, x0, x1, c) in ((0.3, XMIN, 0.24, '#3a4a58'), (0.36, XMIN, 0.2, '#4a3a2a'), (0.3, 0.76, XMAX, '#3a4a58'), (0.4, 0.8, XMAX, '#4a3a2a')):
        cv.shape(line([(x0, y), (x1, y)], 0.026), c, bevel=0.012, gloss=0.4, shadow=0.35)
        for xx in np.arange(x0 + 0.04, x1, 0.08):
            cv.shape(rect(xx - 0.006, y - 0.018, xx + 0.006, y + 0.018), lighten(c, 0.1), bevel=0.004, shadow=0, outline=0.4)
    for (x, y) in ((0.1, 0.48), (0.9, 0.5)):
        cv.shape(line([(x, 0.3), (x, 0.62)], 0.022), '#3a4a58', bevel=0.01, gloss=0.4, shadow=0.35)
        cv.shape(ring(x, y, 0.04, 0.04, 0.01), '#a83a2a', bevel=0.004, gloss=0.5, shadow=0.3)
        cv.shape(lines([((x - 0.04, y), (x + 0.04, y)), ((x, y - 0.04), (x, y + 0.04))], 0.006), '#a83a2a', bevel=0.002, shadow=0)
    # the dark pool
    pool = ell(0.5, 0.56, 0.5, 0.1)
    cv.over(vgrad('#0e2a3c', '#04121c', 0.46, 0.66), pool)
    # the great block of dirty comet ice, melting
    ice = poly([(0.26, 0.52), (0.24, 0.3), (0.33, 0.13), (0.5, 0.08), (0.67, 0.12), (0.76, 0.28), (0.74, 0.52)])
    n = noise(cv.rng, 9, 4)
    icec = vgrad('#d8e8ee', '#7a96a6', 0.08, 0.52) * (0.8 + 0.3 * n[..., None])
    cv.shape(ice, np.clip(icec, 0, 1), bevel=0.04, depth=1.4, gloss=0.5, shadow=0.4)
    dirt = np.clip((noise(cv.rng, 14, 3) - 0.5) * 3, 0, 1) * np.clip(np.sin(YN * 70 + XN * 12) * 0.5 + 0.5, 0, 1)
    cv.over('#4a3a30', dirt * ice * 0.55)
    cv.over('#2a2420', polys([[(0.3, 0.22), (0.5, 0.18), (0.7, 0.22), (0.7, 0.24), (0.5, 0.21), (0.3, 0.25)],
                              [(0.27, 0.37), (0.5, 0.33), (0.74, 0.38), (0.74, 0.4), (0.5, 0.36), (0.27, 0.4)]], soft=1.5) * ice * 0.5)
    facets = lines([((0.33, 0.13), (0.4, 0.34)), ((0.5, 0.08), (0.52, 0.32)), ((0.67, 0.12), (0.62, 0.35)), ((0.4, 0.34), (0.52, 0.32)), ((0.52, 0.32), (0.62, 0.35))], 0.005)
    cv.add('#ffffff', facets * ice * 0.35)
    drips = []
    for x in np.arange(0.28, 0.74, 0.03):
        L_ = 0.02 + 0.05 * cv.rng.random()
        drips.append(((x, 0.5), (x, 0.5 + L_)))
    cv.add('#bfe8ff', lines(drips, 0.004) * 0.7)
    cv.add('#6ad0ff', ice * vmask(0.3, 0.52) * 0.2)
    # reflection and ripples
    refl = vflip_mask(ice, 0.52) * pool
    cv.over('#4a7a90', refl * 0.4)
    for r_ in (0.1, 0.18, 0.28, 0.4):
        cv.add('#7fd0ff', ring(0.5, 0.56, r_, r_ * 0.18, 0.004) * pool * 0.35)
    cv.add('#3aa0d0', rmask(0.5, 0.56, 0.6) ** 2 * 0.25)
    # the gantry
    cv.shape(rect(XMIN, 0.84, XMAX, 1.1), vgrad('#3a4652', '#1a2028', 0.84, 1.0), bevel=0.01, gloss=0.3, shadow=0.4)
    cv.mul(lines([((x, 0.84), (x - 0.05, 1.1)) for x in np.arange(-0.1, 1.2, 0.06)], 0.004) * band(0.85, 1.1), 0.35)
    cv.shape(union(line([(XMIN, 0.68), (XMAX, 0.68)], 0.012), rects([(x - 0.007, 0.68, x + 0.007, 0.85) for x in np.arange(0.0, 1.05, 0.125)])),
             '#5a6a78', bevel=0.004, gloss=0.5, shadow=0.3)
    # angry citizens waving ration books (left)
    rng = cv.rng
    cols = ['#7a4a3a', '#5a6a4a', '#8a6a3a', '#6a4a6a', '#4a5a7a']
    hands = []
    for (x, s, a1, d) in ((0.06, 0.38, 160, 1), (0.17, 0.35, 150, 1), (0.28, 0.4, 170, 1), (0.39, 0.33, 145, 1)):
        hand, m, hh = person(cv, x, 1.03, s, cols[int(x * 20) % 5], skin=SKINS[int(x * 30) % 6], d=d, arm=a1, arm2=(30, 100) if x < 0.2 else 20,
                             hat='hair' if x > 0.2 else 'cap', hatc='#2a1a10', sh=0.3, lean=0.15, lit=('#7fd0ff', 0.2, -1, 0.3))
        rim(cv, m, '#7fd0ff', 0.2, -1, 0.5, 0.006)
        hands.append(hand)
    bk = []
    for (hx, hy) in hands:
        bk.append(rot(rect(hx - 0.022, hy - 0.035, hx + 0.022, hy + 0.01), (rng.random() - 0.5) * 50, hx, hy))
    cv.shape(union(*bk), '#e8b040', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.5, ow=0.004)
    cv.over('#a87020', union(*bk) * lines([((h[0] - 0.03, h[1] - 0.012), (h[0] + 0.03, h[1] - 0.012)) for h in hands], 0.004) * 0.6)
    # clerks in neat uniforms clutching folders (right)
    for (x, s) in ((0.64, 0.35), (0.78, 0.38), (0.92, 0.36)):
        hand, m, hh = person(cv, x, 1.03, s, '#1e2a48', skin=SKINS[int(x * 10) % 6], d=-1, arm=(25, 110), arm2=(20, 105), hat='cap', hatc='#141c30', sh=0.3, lit=('#7fd0ff', -0.2, -1, 0.3))
        rim(cv, m, '#7fd0ff', -0.2, -1, 0.5, 0.006)
        cv.over('#e8ecf0', rect(x - s * 0.04, 1.03 - s * 0.76, x + s * 0.04, 1.03 - s * 0.64) * m)
        cv.shape(rect(hand[0] - s * 0.05, hand[1] - s * 0.18, hand[0] + s * 0.11, hand[1] + s * 0.02), '#d8c8a0', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.5, ow=0.004)
    return fin(cv, vig=0.4)


ICONS['hz_cistern_scandal'] = hz_cistern_scandal


def hz_light_terraces():
    cv = Canvas(3114)
    H = habitat(cv, 'day', eye=0.06, vy=0.68, f=0.55, L=1.25, city=0.2, forest=0.2, water=0.1, seed=31,
                windows=((60, 9), (300, 9), (180, 12)), axis=False, hmax=0.5, glow=0.0)
    cx, cy = 0.5, H.axis_y0
    R0 = H.f / H.L
    # the end wall: stepped terraces climbing toward the axis hub
    nr = 4
    radii = [R0 * (1 - 0.2 * i) for i in range(nr + 1)]
    roofc = ['#c8583a', '#3a7aa8', '#d89a3a', '#5a9a6a']
    for i in range(nr):
        r1, r2 = radii[i], radii[i + 1]
        dr = r1 - r2
        step = sub(ell(cx, cy, r1), ell(cx, cy, r2))
        lo, hi = mix('#d4c4a8', '#fffcf4', i / float(nr - 1)), mix('#ece2d0', '#ffffff', i / float(nr - 1))
        cv.shape(step, rgrad(cx, cy, r1, hi, lo), bevel=0.01, gloss=0.25, shadow=0.0, outline=0.5, grad=0)
        # the garden lip of the step above throws a soft shadow onto this face
        cv.mul(step * smooth(r2 + dr * 0.35, r2, np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)), 0.35)
        # a row of elegant houses on each step, all standing 'up' toward the axis
        n = int(16 + 7 * (nr - i))
        walls, roofs, wins = [], [], []
        rr = r1 - dr * 0.12
        for k in range(n):
            t = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            px, py = cx + rr * math.cos(t), cy + rr * math.sin(t)
            if py < -0.05:
                continue
            ang = math.degrees(math.atan2(py - cy, cx - px)) - 90
            hs = dr * 0.62
            w_, r_ = house_masks(px, py, hs, ang, w=0.7, roof_h=0.3, tall=0.62)
            walls.append(w_); roofs.append(r_)
            wins.append(rot(rect(px - hs * 0.1, py - hs * 0.45, px + hs * 0.1, py - hs * 0.2), ang, px, py))
        cv.shape(union(*walls), '#fffcf4', bevel=0.004, gloss=0.3, shadow=0.25, outline=0.45, ow=0.004)
        cv.shape(union(*roofs), roofc[i], bevel=0.004, gloss=0.4, shadow=0.0, outline=0.45, ow=0.004)
        cv.over('#4a6a8a', union(*wins) * 0.85)
        # hanging gardens along the lip
        lip = sub(ell(cx, cy, r2 + dr * 0.1), ell(cx, cy, r2 - dr * 0.02))
        cv.shape(lip, '#4a9a40', bevel=0.004, gloss=0.2, shadow=0.3, outline=0.4, grad=0)
        hg = []
        for k in range(n * 2):
            t = 2 * math.pi * (k + 0.3) / (n * 2)
            L_ = dr * (0.15 + 0.2 * cv.rng.random())
            hg.append(((cx + (r2 + dr * 0.05) * math.cos(t), cy + (r2 + dr * 0.05) * math.sin(t)),
                       (cx + (r2 + L_) * math.cos(t), cy + (r2 + L_) * math.sin(t))))
        cv.shape(lines(hg, dr * 0.07), '#3a8a34', bevel=0.003, gloss=0.2, shadow=0.2, outline=0.35, ow=0.003)
    hub = ell(cx, cy, radii[nr])
    cv.shape(hub, rgrad(cx, cy, radii[nr], '#ffffff', '#cfe4f4'), bevel=0.02, gloss=0.6, shadow=0, outline=0.4)
    cv.glow(hub, '#fff8e0', 0.06, 0.8)
    cv.add('#fff8e0', rmask(cx, cy, 0.5) ** 2 * 0.25)
    # leapers in long slow bounds between the upper steps
    jm, tr = [], []
    for (t0, t1, rr) in ((200, 235, 0.55), (300, 330, 0.5), (250, 275, 0.62), (40, 70, 0.6), (130, 155, 0.56)):
        a0, a1 = math.radians(t0), math.radians(t1)
        pts = []
        for q in np.linspace(0, 1, 14):
            a = a0 + (a1 - a0) * q
            r = R0 * (rr - 0.12 * math.sin(math.pi * q))
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        tr += [(pts[j], pts[j + 1]) for j in range(0, 13, 2)]
        px, py = pts[9]
        s = 0.085
        m, _ = fig(px, py + s * 0.5, s, 1, 160, 120, stride=0.35)
        ang = math.degrees(math.atan2(py - cy, cx - px)) - 90
        jm.append(rot(m, ang, px, py))
    cv.add('#ffffff', lines(tr, 0.003) * 0.5)
    cv.shape(union(*jm), '#e0503a', bevel=0.003, shadow=0.2, outline=0.5, ow=0.004)
    # foreground: the doctor holds up the X-ray of a thinning bone to a small crowd
    cv.shape(band(0.84, 1.1), vgrad('#b8b0a0', '#7a7266', 0.84, 1.0), bevel=0, shadow=0.4, outline=0.5)
    hand, m, hh = person(cv, 0.24, 1.08, 0.5, '#f4f6f8', skin=SKINS[1], d=1, arm=(150, 165), arm2=(40, 70), hat='hair', hatc='#3a3a3a', sh=0.35)
    cv.over('#3a6aa0', rect(0.24 - 0.02, 1.08 - 0.5 * 0.76, 0.24 + 0.02, 1.08 - 0.5 * 0.5) * m * 0.7)
    fx, fy = hand
    film = rect(fx - 0.09, fy - 0.2, fx + 0.07, fy + 0.02)
    cv.shape(film, '#101a26', bevel=0.004, gloss=0.5, shadow=0.35, outline=0.6)
    bone = union(line([(fx - 0.02, fy - 0.16), (fx - 0.01, fy - 0.03)], 0.02), ells([(fx - 0.026, fy - 0.165, 0.016, 0.012), (fx - 0.014, fy - 0.17, 0.014, 0.012),
                                                                                    (fx - 0.016, fy - 0.025, 0.016, 0.012), (fx - 0.003, fy - 0.03, 0.014, 0.012)]))
    cv.add('#d8ecff', bone * 0.8)
    cv.mul(ells([(fx - 0.015, fy - 0.1, 0.006, 0.02)]) * bone, 0.5)
    cv.add('#a8d0ff', film * 0.12)
    for (x, s, c, d) in ((0.56, 0.36, '#5a6a7a', -1), (0.7, 0.42, '#7a5a4a', -1), (0.86, 0.46, '#4a5a4a', -1), (0.98, 0.4, '#6a4a5a', -1)):
        hand, m, hh = person(cv, x, 1.08, s, c, skin=SKINS[int(x * 17) % 6], d=d, arm=(30, 120) if x == 0.7 else 15, arm2=10, hat='hair', hatc='#2a1a10', sh=0.3)
    return fin(cv)


ICONS['hz_light_terraces'] = hz_light_terraces


def gauge(cv, x, y, r, frac, warn=False):
    """Round pressure gauge with tick marks (no numerals); frac 0..1 = needle position."""
    cv.shape(ell(x, y, r), '#c8d0d8', bevel=r * 0.3, gloss=0.6, shadow=0.35)
    cv.shape(ell(x, y, r * 0.8), '#f4f6f2', bevel=r * 0.1, depth=-1, gloss=0.2, shadow=0, outline=0.4)
    tk = []
    for i in range(9):
        a = math.radians(135 + 270 * i / 8.0)
        tk.append(((x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a)), (x + r * 0.74 * math.cos(a), y + r * 0.74 * math.sin(a))))
    cv.over('#2a2a2a', lines(tk, max(0.003, r * 0.06)) * 0.8)
    cv.over('#c83a2a', arc(x, y, r * 0.68, r * 0.68, 135, 165, max(0.003, r * 0.08)) * 0.8)
    a = math.radians(135 + 270 * frac)
    cv.shape(line([(x, y), (x + r * 0.62 * math.cos(a), y + r * 0.62 * math.sin(a))], max(0.003, r * 0.07)), '#1a1a1a', bevel=0, shadow=0.2, outline=0)
    cv.shape(ell(x, y, r * 0.1), '#3a3a3a', bevel=0.003, shadow=0, outline=0.3)


def hz_nitrogen_debt():
    cv = Canvas(3115)
    cv.fill(vgrad('#2a3a4c', '#0e161e'))
    # big window on space with the frosty tanker far off
    wm = rect(0.06, 0.04, 0.94, 0.4)
    cv.over(vgrad('#02040a', '#0a1428', 0.04, 0.4), wm)
    K.stars(cv, 70, region=lambda x, y: 0.06 < x < 0.94 and 0.04 < y < 0.4)
    L = (-0.7, -0.5, 0.5)
    tx, ty = 0.64, 0.2
    cv.shape(rect(tx - 0.11, ty - 0.008, tx + 0.11, ty + 0.008), '#7a8694', bevel=0.003, shadow=0, outline=0.4)
    for i, ox in enumerate((-0.075, -0.025, 0.025, 0.075)):
        d_, lam = sphere(cv, tx + ox, ty - 0.022 * (1 if i % 2 else -1) * 0, 0.028, '#e8f2f8', L, amb=0.08)
        cv.over('#ffffff', d_ * np.clip((noise(cv.rng, 60, 2) - 0.45) * 3, 0, 1) * 0.5)
    cv.shape(rect(tx + 0.1, ty - 0.022, tx + 0.15, ty + 0.022), '#5a6470', bevel=0.006, gloss=0.4, shadow=0)
    cv.glow(ell(tx + 0.16, ty, 0.012), '#7fc8ff', 0.02, 0.8)
    cv.add('#ff4a3a', ell(tx - 0.12, ty - 0.004, 0.005, soft=1.0))
    cv.add('#4aff6a', ell(tx + 0.12, ty - 0.03, 0.004, soft=1.0))
    cv.shape(sub(rect(0.04, 0.025, 0.96, 0.42), wm), '#3c4c5c', bevel=0.012, gloss=0.4, shadow=0, outline=0.5)
    cv.shape(rects([(0.345, 0.04, 0.36, 0.4), (0.64, 0.04, 0.655, 0.4)]), '#3c4c5c', bevel=0.005, gloss=0.4, shadow=0.35)
    cv.add('#9fc8ff', wm * vmask(0.4, 0.04) * 0.05)
    # frosty pipe run along the back wall
    cv.shape(line([(XMIN, 0.47), (XMAX, 0.47)], 0.03), '#a8bccc', bevel=0.012, gloss=0.5, shadow=0.35)
    cv.over('#ffffff', line([(XMIN, 0.47), (XMAX, 0.47)], 0.03) * np.clip((noise(cv.rng, 50, 2) - 0.45) * 3, 0, 1) * 0.6)
    cv.shape(band(0.62, 1.1), vgrad('#3a4652', '#141a20', 0.62, 1.0), bevel=0, shadow=0.3, outline=0.5)
    cv.mul(lines([((x, 0.62), (0.5 + (x - 0.5) * 2.4, 1.1)) for x in np.arange(0.0, 1.05, 0.1)], 0.003), 0.3)
    # the tank farm: back row small, front row big, all gauges near empty but one
    Lt = (-0.5, -0.8, 0.5)
    back = ((0.14, 0.57, 0.075, 0.08), (0.36, 0.56, 0.075, 0.86), (0.58, 0.56, 0.075, 0.1), (0.8, 0.57, 0.075, 0.07))
    for (x, y, r, fr) in back:
        cv.shape(rects([(x - r * 0.6, y + r * 0.5, x - r * 0.45, y + r * 1.3), (x + r * 0.45, y + r * 0.5, x + r * 0.6, y + r * 1.3)]), '#4a5664', bevel=0.004, shadow=0.3)
        d_, lam = sphere(cv, x, y, r, '#b4c8d8', Lt, amb=0.42, spec=0.45)
        cv.over('#ffffff', d_ * vmask(y + r * 0.2, y + r) * np.clip((noise(cv.rng, 40, 2) - 0.4) * 3, 0, 1) * 0.5)
        gauge(cv, x + r * 0.15, y + r * 0.1, r * 0.32, fr)
    for (x, y, r, fr) in ((0.24, 0.76, 0.16, 0.05), (0.62, 0.8, 0.14, 0.09)):
        cv.shape(rects([(x - r * 0.65, y + r * 0.5, x - r * 0.48, y + r * 1.4), (x + r * 0.48, y + r * 0.5, x + r * 0.65, y + r * 1.4)]), '#4a5664', bevel=0.006, shadow=0.35)
        d_, lam = sphere(cv, x, y, r, '#b4c8d8', Lt, amb=0.42, spec=0.45)
        cv.over('#ffffff', d_ * vmask(y + r * 0.2, y + r) * np.clip((noise(cv.rng, 30, 2) - 0.4) * 3, 0, 1) * 0.55)
        cv.shape(d_ * smooth(0.012, 0.006, np.abs(YN - y)), '#c89a3a', bevel=0.003, shadow=0, outline=0.3)
        if x < 0.5:
            gauge(cv, x + r * 0.2, y - r * 0.15, r * 0.3, fr)
    # the warm warning lamp
    lx_, ly_ = 0.115, 0.5
    cv.glow(ell(lx_, ly_, 0.04), '#ff7a20', 0.14, 1.0)
    cv.shape(rect(lx_ - 0.04, ly_ + 0.03, lx_ + 0.04, ly_ + 0.06), '#3a3a3a', bevel=0.005, shadow=0.3)
    cv.shape(ell(lx_, ly_, 0.034, 0.04), rgrad(lx_ - 0.01, ly_ - 0.012, 0.045, '#fff0c0', '#ff6a10'), bevel=0.012, gloss=0.7, shadow=0)
    cv.add('#ff8a30', rmask(lx_, ly_, 0.5) ** 2 * 0.18)
    # the worried engineer tapping the big gauge on the front tank
    ex, eb, es_ = 0.86, 1.1, 0.5
    m, hand = fig(ex, eb, es_, -1, (70, 100), 15, lean=0.1)
    gr = 0.055
    gx, gy = hand[0] - gr * 0.75, hand[1]
    cv.shape(line([(0.66, 0.74), (gx, gy + gr * 0.6), (gx, gy)], 0.02), '#7a8a9a', bevel=0.006, gloss=0.4, shadow=0.3)
    gauge(cv, gx, gy, gr, 0.04)
    hand, mm, hh = person(cv, ex, eb, es_, '#d86a1a', skin=SKINS[2], d=-1, arm=(70, 100), arm2=15, lean=0.1, hat='helmet', hatc='#f0c030', sh=0.35)
    rim(cv, mm, '#ff9a50', 1, -0.2, 0.4, 0.007)
    hx, hy, hr = hh
    cv.mul(line([(hx - hr * 0.7, hy - hr * 0.4), (hx - hr * 0.2, hy - hr * 0.55)], 0.005), 0.6)
    return fin(cv, vig=0.35)


ICONS['hz_nitrogen_debt'] = hz_nitrogen_debt


def rperson(cv, x, base, s, body, skin, d, arm, arm2, ang, cx, cy, hat=None, hatc='#2a2a2a', stride=0.0, lit=None):
    """A person rotated by ang degrees (CCW) about (cx, cy) - for weightless scenes. Returns rotated front hand."""
    m, hand = fig(x, base, s, d, arm, arm2, stride=stride)
    hm = KP.peg_m(x, base - s * 0.9, s * 0.085, d)
    a = math.radians(ang)

    def rp(p):
        px, py = p
        return (cx + (px - cx) * math.cos(a) + (py - cy) * math.sin(a), cy - (px - cx) * math.sin(a) + (py - cy) * math.cos(a))
    mr, hr_ = rot(m, ang, cx, cy), rot(hm, ang, cx, cy)
    cv.shape(mr, body, bevel=max(0.004, s * 0.035), gloss=0.3, shadow=0.15, outline=0.55, ow=0.006)
    cv.shape(hr_, skin, bevel=s * 0.04, gloss=0.3, shadow=0, outline=0.5, ow=0.005)
    if hat:
        hp = rp((x - d * s * 0.02, base - s * 0.93))
        cv.shape(rot(ell(x - d * s * 0.02, base - s * 0.93, s * 0.085, s * 0.06) * band(-1, base - s * 0.9), ang, cx, cy), hatc, bevel=0.004, gloss=0.3, shadow=0, outline=0.4, ow=0.004)
    if lit:
        rim(cv, union(mr, hr_), lit[0], lit[1], lit[2], lit[3], 0.007)
    return rp(hand), union(mr, hr_)


def hz_flawless_fiber():
    cv = Canvas(3117)
    cv.fill(rgrad(0.5, 0.55, 0.9, '#0e1c28', '#03060a'))
    # dim racks and panels on the lab walls
    for (x0, x1) in ((XMIN, 0.14), (0.86, XMAX)):
        cv.shape(rect(x0, 0.08, x1, 0.92), '#121e2a', bevel=0.01, gloss=0.2, shadow=0.3, outline=0.5)
        es = [(x0 + 0.03 + (x1 - x0 - 0.06) * cv.rng.random(), 0.12 + 0.76 * cv.rng.random(), 0.004, 0.004) for _ in range(14)]
        cv.add('#4ad8ff', ells(es, soft=1.0) * 0.8)
        cv.mul(rects([(x0, y, x1, y + 0.006) for y in np.arange(0.14, 0.9, 0.1)]), 0.4)
    # the slim drawing tower
    tx = 0.34
    cv.shape(rects([(tx - 0.05, 0.04, tx - 0.04, 0.62), (tx + 0.04, 0.04, tx + 0.05, 0.62)]), '#5a6a7a', bevel=0.004, gloss=0.5, shadow=0.3)
    cv.shape(rect(tx - 0.06, 0.06, tx + 0.06, 0.18), '#3a4a5a', bevel=0.012, gloss=0.5, shadow=0.35)
    cv.glow(rect(tx - 0.03, 0.14, tx + 0.03, 0.17), '#ffa040', 0.02, 0.6)
    cv.shape(rect(tx - 0.03, 0.135, tx + 0.03, 0.165), '#ffb050', bevel=0.004, gloss=0.6, shadow=0)
    cv.shape(poly([(tx - 0.018, 0.18), (tx + 0.018, 0.18), (tx + 0.004, 0.26), (tx - 0.004, 0.26)]), '#bfe8f4', bevel=0.006, gloss=0.8, shadow=0.2)
    for y in (0.34, 0.46):
        cv.shape(ring(tx, y, 0.03, 0.012, 0.008), '#7a8a9a', bevel=0.003, gloss=0.5, shadow=0.2)
    # researchers drifting (behind the fiber, which stays the brightest thing): one reaching to guide it from
    # below, one floating upside-down above, watching
    hand, m1 = rperson(cv, 0.5, 1.0, 0.44, '#7e98b0', SKINS[2], -1, (150, 175), (120, 150), -28, 0.5, 0.8, hat=True, hatc='#2a3a4a', stride=0.2,
                       lit=('#7fe8ff', 0, -1, 0.7))
    hand2, m2 = rperson(cv, 0.71, 0.44, 0.34, '#6e88a2', SKINS[4], -1, (60, 110), (150, 170), 165, 0.71, 0.3, hat=True, hatc='#1a2a3a',
                        stride=0.3, lit=('#7fe8ff', -1, 0.8, 0.5))
    # the fiber: hair-thin, carrying light along its whole length, winding onto the spool
    sx_, sy_, sr = 0.66, 0.7, 0.095
    pts = [(tx, 0.26)] + bez((tx, 0.4), (tx + 0.01, 0.74), (0.48, 0.66), 10)[1:] + bez((0.48, 0.66), (0.56, 0.6), (sx_, sy_ - sr), 10)[1:]
    fl = line(pts, 0.006)
    cv.glow(fl, '#40d8ff', 0.05, 1.0)
    cv.glow(fl, '#40d8ff', 0.02, 1.0)
    cv.glow(fl, '#c0f8ff', 0.007, 1.0)
    cv.add('#ffffff', fl)
    # the spool, its windings glowing
    cv.shape(ell(sx_, sy_, sr * 1.25, sr * 1.25), '#2a3644', bevel=0.02, gloss=0.6, shadow=0.35)
    cv.shape(ell(sx_, sy_, sr), '#0e1820', bevel=0.01, depth=-1, gloss=0.2, shadow=0, outline=0.5)
    wd = Z()
    for k in range(9):
        wd = union(wd, ring(sx_, sy_, sr * (0.45 + 0.06 * k), sr * (0.45 + 0.06 * k), 0.003, soft=0.8))
    cv.glow(wd, '#40d8ff', 0.01, 0.7)
    cv.add('#c8f8ff', wd * 0.9)
    cv.shape(ell(sx_, sy_, sr * 0.38), '#5a6a7a', bevel=0.01, gloss=0.7, shadow=0.2)
    cv.add('#40c8ff', rmask(0.45, 0.6, 0.45) ** 2 * 0.15)
    # loose tools and a drifting water droplet
    wr = rot(union(line([(0.16, 0.8), (0.27, 0.8)], 0.014), ring(0.15, 0.8, 0.018, 0.018, 0.012)), 30, 0.21, 0.8)
    cv.shape(wr, '#9aa6b2', bevel=0.004, gloss=0.6, shadow=0.3)
    sd = rot(union(rrect(0.66, 0.15, 0.71, 0.17, 0.008), line([(0.71, 0.16), (0.77, 0.16)], 0.006)), -40, 0.71, 0.16)
    cv.shape(sd, '#e0a030', bevel=0.004, gloss=0.6, shadow=0.3)
    dx_, dy_, dr = 0.2, 0.36, 0.032
    cv.shape(ell(dx_, dy_, dr, dr * 0.92), rgrad(dx_ + 0.01, dy_ + 0.01, dr * 1.2, '#a8e8ff', '#1a5a7a'), bevel=dr * 0.6, gloss=0.9, shadow=0.15, outline=0.35)
    cv.add('#ffffff', ell(dx_ - dr * 0.35, dy_ - dr * 0.35, dr * 0.22, soft=1.5) * 0.9)
    cv.add('#40d8ff', arc(dx_, dy_, dr * 0.85, dr * 0.8, 20, 110, 0.004) * 0.6)
    return fin(cv, vig=0.4)


ICONS['hz_flawless_fiber'] = hz_flawless_fiber
