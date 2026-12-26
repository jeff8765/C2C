"""Horizons round 6 "Atlas", batch AO (Outbound): painter "outbound".

Six World Wonders (icon + splash from ONE scene function, fin(cv, 'gold', 'gold')) and 15 event pictures
("the report comes back", 256 px, fin(cv)). The mod has no faster-than-light travel: the cosmos beyond the Solar
System is reached by looking and by probes that take decades. Scale and loneliness: tiny machines against enormous
dark, the Sun a bright star, a pale dot that is another world. Hard science - nothing glows without a reason.
"""
import os, sys, math, colorsys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, glowdot, fig, bez, blade, lattice
from icons_r3_ow_a import drum
import kit_people as KP

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(icon, other):
    """Mode-dependent size: thin things must stay visible after the 6x reduction of an icon."""
    return icon if ICON else other


def rotf(cx, cy, ang):
    """Local (u, v) -> screen point, the local frame rotated by ang degrees counter-clockwise about (cx, cy)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda u, v: (cx + u * ca + v * sa, cy - u * sa + v * ca)


def starfield(cv, n=200, bright=1.0, mask=None, big=3, size=None):
    """Fast star field: n stars per unit of picture width (vectorised), mostly faint, a few brighter."""
    rng = cv.rng
    N = int(n * (XMAX - XMIN))
    s = size or {'icon': 1.7, 'event': 1.1, 'splash': 1.0}.get(MODE, 1.0)
    acc = np.zeros((H, W, 3), np.float32)
    for tint, frac in (('#fff4e6', 0.55), ('#d6e2ff', 0.30), ('#ffd2a8', 0.15)):
        k = max(1, int(N * frac))
        xs = XMIN + (XMAX - XMIN) * rng.random(k)
        ys = rng.random(k)
        b = (0.10 + 0.90 * rng.random(k) ** 3) * bright
        img = np.zeros((H, W), np.float32)
        pxs = np.clip((X0 + xs * (U - 1)).astype(int), 0, W - 1)
        pys = np.clip((ys * (U - 1)).astype(int), 0, H - 1)
        np.add.at(img, (pys, pxs), b.astype(np.float32))
        img = ndi.gaussian_filter(img, s) * (2 * math.pi * s * s)
        acc += img[..., None] * C(tint)
    if mask is not None:
        acc *= mask[..., None]
    cv.img = 1 - (1 - cv.img) * (1 - np.clip(acc, 0, 1))
    r = {'icon': 0.007, 'event': 0.0035, 'splash': 0.0026}.get(MODE, 0.003)
    for _ in range(big):
        x, y = randx(rng), rng.random()
        if mask is not None:
            if mask[min(H - 1, int(y * (U - 1))), min(W - 1, max(0, int(X0 + x * (U - 1))))] < 0.5:
                continue
        cv.glow(ell(x, y, r), '#cfdcff', r * 2.5, 0.5)
        cv.add('#ffffff', ell(x, y, r, soft=1.0) * 0.85)


def milkyway(cv, cx=0.5, cy=0.4, ang=-30, width=0.22, col='#c8d0ff', strength=0.22, lane=True):
    """A soft Milky Way band through (cx, cy) at angle ang (degrees, CCW)."""
    a = math.radians(ang)
    d = (-(XN - cx) * math.sin(a) - (YN - cy) * math.cos(a))
    bandm = np.clip(1 - np.abs(d) / width, 0, 1) ** 1.6
    n = noise(cv.rng, 5, 5)
    cv.add(col, bandm * np.clip(0.35 + (n - 0.45) * 2.2, 0, 1) * strength)
    if lane:
        n2 = noise(cv.rng, 7, 4)
        cv.mul(np.clip(1 - np.abs(d + 0.02) / (width * 0.25), 0, 1) * np.clip((n2 - 0.4) * 2.5, 0, 1), 0.5)
    starfield(cv, 160, 0.55, mask=bandm, big=0)


def sunstar(cv, x, y, r, col='#fff6e0', glow='#ffd890', spikes=4, slen=None, sw=None, halo=6.0, strength=1.0, rot0=0.0):
    """A bright point star (the far Sun, Alpha Centauri ...) with halo and diffraction spikes."""
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    cv.add(glow, np.clip(1 - d / (r * halo * 2.5), 0, 1) ** 3 * 0.6 * strength)
    cv.add(col, np.clip(1 - d / (r * halo), 0, 1) ** 2.2 * strength)
    if spikes:
        L = slen or r * 14
        w = sw or max(r * 0.35, 1.3 / U)
        sp = Z()
        for i in range(spikes):
            a = math.radians(rot0 + 180.0 * i / spikes)
            ca, sa = math.cos(a), math.sin(a)
            sp = union(sp, line([(x - ca * L, y - sa * L), (x + ca * L, y + sa * L)], w, soft=1.0))
        cv.add(col, sp * np.clip(1 - d / L, 0, 1) ** 2 * 0.85 * strength)
    cv.add('#ffffff', ell(x, y, r, soft=1.0))


def orb(cv, cx, cy, r, col, light=(-0.7, -0.45, 0.55), amb=0.02, gamma=0.9, atmo=None, atmo_s=1.0, soft=1.2, tint=None):
    """Lit sphere from a colour (or an H x W x 3 colour field). Returns (disc, lambert)."""
    disc = ell(cx, cy, r, soft=soft)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    rr = np.sqrt(dx * dx + dy * dy)
    dz = np.sqrt(np.clip(1 - rr * rr, 0, 1))
    lx, ly, lz = light
    n_ = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / n_, ly / n_, lz / n_
    lam = dx * lx + dy * ly + dz * lz
    shade = amb + (1 - amb) * np.clip(lam, 0, 1) ** gamma
    base = col if isinstance(col, np.ndarray) and col.ndim == 3 else full3(col)
    lit = base * shade[..., None]
    if tint is not None:
        lit = lit * C(tint)
    if atmo is not None:
        # glow on the sunlit limb, inside and just outside the disc
        ext = np.clip((dx * lx + dy * ly) / np.maximum(rr, 1e-3) * 0.8 + lz * 0.6 + 0.25, 0, 1)
        halo = np.clip(1 - np.abs(rr - 1.0) / (0.05 * atmo_s), 0, 1) ** 1.5
        cv.add(atmo, halo * ext * (1 - disc) * 0.9)
    cv.over(np.clip(lit, 0, 1), disc)
    if atmo is not None:
        limbm = np.clip(1 - dz, 0, 1) ** 3 * disc
        cv.add(atmo, limbm * ext * 0.8)
    return disc, lam


def rock_field(cv, cx, cy, r, base, mare=0.0, ncr=8, crater=1.0, dark=None):
    """Colour field of a rocky / icy body: mottling, darker maria and craters with lit rims."""
    rng = cv.rng
    col = full3(base)
    n = noise(rng, 3.0 / max(r, 0.04), 4)
    col *= (0.82 + 0.34 * n)[..., None]
    if mare:
        m = np.clip((noise(rng, 1.4 / max(r, 0.04), 3) - 0.52) * 5, 0, 1)
        col = col * (1 - mare * m[..., None]) + C(dark or darken(base, 0.55)) * (mare * m[..., None])
    for _ in range(ncr):
        a = rng.random() * 6.283
        d = rng.random() ** 0.6 * r * 0.85
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        rr = r * (0.04 + 0.11 * rng.random()) * crater
        sq = max(0.35, math.sqrt(max(0.0, 1 - (d / r) ** 2)))
        cm = ell(x, y, rr * (sq if abs(math.cos(a)) > 0.7 else 1), rr * (sq if abs(math.sin(a)) > 0.7 else 1), soft=1.2)
        col = col * (1 - 0.28 * cm[..., None])
        rim = np.clip(shift(cm, rr * 0.25, rr * 0.3) - cm, 0, 1)
        col = col + 0.22 * rim[..., None]
    return col


def lump(cv, x, y, r, col='#4a4c52', light=(-0.8, -0.3), seed=0, rim=0.5, shape_only=False, ang=0.0):
    """An irregular rocky / icy nucleus: a few merged ellipses, lit on one side."""
    rng = np.random.default_rng(seed)
    es = [(x, y, r, r * 0.78)]
    for _ in range(4):
        a = rng.random() * 6.283
        d = r * (0.35 + 0.3 * rng.random())
        es.append((x + d * math.cos(a), y + d * math.sin(a) * 0.8, r * (0.45 + 0.25 * rng.random()), r * (0.4 + 0.2 * rng.random())))
    m = ells(es, soft=1.0)
    if ang:
        m = rot(m, ang, x, y)
    if shape_only:
        return m
    old = cv.LIGHT
    cv.LIGHT = light
    cv.shape(m, col, bevel=r * 0.45, depth=1.4, gloss=0.15, shadow=0, outline=0.5, ow=mw(0.008, 0.004))
    cv.LIGHT = old
    if rim:
        cv.add(lighten(col, 0.5), np.clip(m - shift(m, -light[0] * r * 0.12, -light[1] * r * 0.12), 0, 1) * rim)
    return m


def bowl(cv, cx, cy, r, k=0.6, ang=0.0, col='#e8ecf0', back='#7d848e', axis=(0.35, 0.6), feed=True, light=(-0.5, -0.6),
         ol=0.55, struts='#8a9098', lw=None, bright=1.0):
    """Concave dish antenna seen three-quarter: face = ellipse (r, r*k) rotated by ang; the convex back shows as a
    crescent offset along `axis` (the screen direction the dish points AWAY from the viewer)."""
    ax, ay = axis
    off = r * 0.16
    face = rot(ell(cx, cy, r, r * k), ang, cx, cy)
    backm = shift(face, ax * off, ay * off)
    cv.shape(union(backm, face), back, bevel=r * 0.15, gloss=0.2, shadow=0, outline=ol, ow=mw(0.01, 0.005))
    # concave face: the inside is brightest on the side away from the light
    g = rgrad(cx - light[0] * r * 0.55, cy - light[1] * r * 0.55, r * 1.6, lighten(col, 0.08), darken(col, 0.45))
    cv.over(np.clip(g * bright, 0, 1), face)
    rimm = np.clip(face - rot(ell(cx, cy, r * 0.93, r * k * 0.9), ang, cx, cy), 0, 1)
    cv.over(lighten(col, 0.25) if bright >= 0.8 else col, rimm * 0.8 * min(1.0, bright + 0.2))
    if feed:
        fx, fy = cx - ax * r * 0.55, cy - ay * r * 0.55
        P = rotf(cx, cy, ang)
        pts = [P(-r * 0.86, r * k * 0.3), P(r * 0.86, r * k * 0.3), P(0, -r * k * 0.88)]
        w = lw or mw(0.012, max(0.003, r * 0.035))
        cv.shape(lines([(p, (fx, fy)) for p in pts], w), struts, bevel=0, shadow=0, outline=0.35, ow=mw(0.006, 0.003))
        cv.shape(ell(fx, fy, r * 0.11), lighten(col, 0.1), bevel=r * 0.05, gloss=0.4, shadow=0, outline=0.5, ow=mw(0.008, 0.004))
    return face


def human(cv, cx, base, s, d=1, body='#3a4a6a', skin='#c89a74', hair='#2a1e16', arm=0, arm2=0, stride=0.0, lean=0.0,
          back=False, legs=None, sh=0.25, rim=None, rimdir=(0.005, 0.0), rimk=0.6):
    """A person (paint-kit figure) with clothes, skin and hair. back=True: seen from behind."""
    if back:
        m, hand, (hx, hy), hr = KP.from_behind(cv, cx, base, s, d, arm, arm2, body, legs, skin, hair, sh=sh)
        if rim:
            cv.add(rim, np.clip(m - shift(m, rimdir[0], rimdir[1]), 0, 1) * rimk * 0.8)
        return m, hand, (hx, hy), hr
    m, hand, (hx, hy), hr = fig(cx, base, s, d, arm, arm2, stride, lean)
    bv = max(0.003, s * 0.03)
    cv.shape(m, legs or darken(body, 0.3), bevel=bv, gloss=0.15, shadow=sh, outline=0.55, ow=0.006)
    top = KP.upper(m, base - s * 0.43)
    cv.shape(top, body, bevel=bv, gloss=0.2, shadow=0, outline=0)
    KP.arm_over(cv, m, body, bv)
    head = KP.peg_m(hx, hy, hr, d)
    cv.shape(head, skin, bevel=0.004, shadow=0, outline=0.45, ow=0.005)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=0.004, shadow=0, outline=0.3)
    if hand is not None:
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.035), skin, bevel=0.003, shadow=0, outline=0.3)
        KP.far_hand(cv, m, skin)
    if rim:
        allm = union(m, head)
        cv.add(rim, np.clip(allm - shift(allm, rimdir[0], rimdir[1]), 0, 1) * rimk)
    return m, hand, (hx, hy), hr


def voyager(cv, cx, cy, s, ang=0.0, old=False, light=(-0.5, -0.6), dim=1.0):
    """Voyager-type probe; s = dish diameter. Big white dish seen three-quarter, bus with the golden record under
    it, RTG boom, science boom with the scan platform, long magnetometer boom, two whip antennas."""
    P = rotf(cx, cy, ang)
    boomc = '#8c8478' if old else '#a9a59c'
    wb = mw(0.014, max(0.004, s * 0.02))
    # whip antennas and the magnetometer boom (thin, behind)
    whips = lines([(P(0, 0.42 * s), P(-0.6 * s, 1.30 * s)), (P(0.02 * s, 0.42 * s), P(0.42 * s, 1.36 * s))], mw(0.008, max(0.0022, s * 0.006)))
    cv.add('#c8c2b4', whips * 0.6 * dim)
    mag = lines([(P(-0.05 * s, 0.30 * s), P(1.65 * s, -0.42 * s))], mw(0.01, max(0.003, s * 0.011)))
    cv.shape(mag, boomc, bevel=0, shadow=0, outline=0.3, ow=0.004)
    # RTG boom with three finned generators
    rtg0, rtg1 = (-0.18 * s, 0.38 * s), (-1.0 * s, 0.66 * s)
    cv.shape(lines([(P(*rtg0), P(*rtg1))], wb), boomc, bevel=0, shadow=0, outline=0.4, ow=0.004)
    bang = math.degrees(math.atan2(-(rtg1[1] - rtg0[1]), rtg1[0] - rtg0[0]))
    for t in (0.6, 0.77, 0.94):
        x, y = P(rtg0[0] + (rtg1[0] - rtg0[0]) * t, rtg0[1] + (rtg1[1] - rtg0[1]) * t)
        cyl = rot(rrect(x - 0.065 * s, y - 0.05 * s, x + 0.065 * s, y + 0.05 * s, 0.012 * s), ang + bang, x, y)
        fins = rot(rect(x - 0.012 * s, y - 0.085 * s, x + 0.012 * s, y + 0.085 * s), ang + bang, x, y)
        cv.shape(union(cyl, fins), '#4c463e' if not old else '#5a5046', bevel=0.004, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    # science boom with the scan platform
    sc0, sc1 = (0.18 * s, 0.37 * s), (0.86 * s, 0.58 * s)
    cv.shape(lines([(P(*sc0), P(*sc1))], wb), boomc, bevel=0, shadow=0, outline=0.4, ow=0.004)
    x, y = P(*sc1)
    plat = rot(rrect(x - 0.09 * s, y - 0.07 * s, x + 0.09 * s, y + 0.07 * s, 0.015 * s), ang - 10, x, y)
    cv.shape(plat, '#6a6258', bevel=0.006, gloss=0.3, shadow=0, outline=0.5, ow=0.004)
    cam = rot(union(rect(x + 0.03 * s, y - 0.03 * s, x + 0.17 * s, y + 0.0 * s), rect(x + 0.03 * s, y + 0.02 * s, x + 0.13 * s, y + 0.05 * s)), ang - 10, x, y)
    cv.shape(cam, '#2a2a2c', bevel=0.004, gloss=0.4, shadow=0, outline=0.4, ow=0.004)
    # decagonal bus under the dish, with the gold record
    bus = polys([[P(-0.25 * s, 0.20 * s), P(0.25 * s, 0.20 * s), P(0.28 * s, 0.36 * s), P(0.21 * s, 0.50 * s),
                  P(-0.21 * s, 0.50 * s), P(-0.28 * s, 0.36 * s)]])
    cv.shape(bus, '#3c3630' if not old else '#4a4036', bevel=mw(0.02, 0.008), gloss=0.3, shadow=0, outline=0.6, ow=0.005)
    foil = polys([[P(-0.27 * s, 0.31 * s), P(0.27 * s, 0.31 * s), P(0.28 * s, 0.36 * s), P(-0.28 * s, 0.36 * s)]])
    cv.over('#b08a3a', foil * bus * 0.7)
    rx, ry = P(0.11 * s, 0.415 * s)
    rec = ell(rx, ry, 0.075 * s)
    cv.shape(rec, '#e8c050', bevel=0.03 * s, gloss=0.7, shadow=0, outline=0.5, ow=0.004)
    cv.over('#a8802a', ell(rx, ry, 0.02 * s) * 0.9)
    # the dish
    face = rot(ell(cx, cy, 0.5 * s, 0.36 * s), ang, cx, cy)
    backm = rot(ell(cx, cy + 0.07 * s, 0.5 * s, 0.36 * s), ang, cx, cy)
    dc = '#f2efe6' if not old else '#ddd4c2'
    cv.shape(union(face, backm), darken(dc, 0.35), bevel=0.01, gloss=0.2, shadow=0, outline=0.6, ow=mw(0.01, 0.005))
    g = rgrad(cx - light[0] * 0.3 * s, cy - light[1] * 0.3 * s, 0.85 * s, lighten(dc, 0.05), darken(dc, 0.40))
    cv.over(np.clip(g * dim, 0, 1), face)
    rimm = np.clip(face - rot(ell(cx, cy - 0.006 * s, 0.47 * s, 0.33 * s), ang, cx, cy), 0, 1)
    cv.over(lighten(dc, 0.3) * dim, rimm * 0.85)
    # sub-reflector on its struts
    fx, fy = P(0.02 * s, -0.08 * s)
    pts = [P(-0.40 * s, 0.14 * s), P(0.40 * s, 0.14 * s), P(0.0 * s, 0.30 * s), P(0.0, -0.32 * s)]
    cv.shape(lines([(p, (fx, fy)) for p in pts], mw(0.008, max(0.0025, s * 0.012))), '#9a968c', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.shape(ell(fx, fy, 0.06 * s), lighten(dc, 0.05) * dim, bevel=0.02 * s, gloss=0.5, shadow=0, outline=0.5, ow=0.004)
    return face


def light_sail(cv, cx, cy, r, ang=20, k=0.45, col='#e8eef6', glint=True, chip=True, tint=None):
    """A square light sail seen at a slant with the tiny chip at its centre."""
    P = rotf(cx, cy, ang)
    sm = polys([[P(-r, 0), P(0, -r * k), P(r, 0), P(0, r * k)]])
    g = agrad(lighten(col, 0.2), darken(col, 0.25), 35)
    if tint is not None:
        g = g * 0.6 + C(tint) * 0.4
    cv.shape(sm, g, bevel=0, gloss=0, shadow=0, outline=0.35, ow=mw(0.006, 0.003))
    cv.add('#ffffff', sm * rgrad(cx - r * 0.25, cy - r * 0.15 * k, r * 0.8, '#ffffff', '#000000')[..., 0] * 0.6)
    if chip:
        cv.over('#2a2420', regpoly(cx, cy, max(r * 0.12, mw(0.012, 0.004)), 4, math.radians(ang)) * 0.95)
    if glint:
        cv.glow(ell(cx - r * 0.2, cy - r * 0.1 * k, r * 0.08), '#ffffff', r * 0.4, 0.8)
    return sm


# ------------------------------------------------------------ starshade
def shade_geom(cx, cy, r, n=20, r0f=0.40, k=0.9, ang=0.0, spin=0.0, taper=1.3):
    """Outline points of a flower-shaped starshade: central disc + n long pointed petals.
    k = foreshortening of the local y axis, ang = screen rotation (deg CCW), spin = rotation within its own plane."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def T(rho, phi):
        x, y = rho * math.cos(phi), rho * math.sin(phi) * k
        return (cx + x * ca + y * sa, cy - x * sa + y * ca)
    r0 = r * r0f
    disc = [T(r0, 2 * math.pi * i / 90) for i in range(90)]
    petals = []
    half = math.pi / n
    for i in range(n):
        ph = 2 * math.pi * i / n + math.radians(spin)
        left, right = [], []
        for j in range(15):
            t = j / 14.0
            rho = r0 * 0.92 + (r - r0 * 0.92) * t
            w = half * 0.98 * (1 - t) ** taper * (1 + 0.25 * t * (1 - t))
            left.append(T(rho, ph - w))
            right.append(T(rho, ph + w))
        petals.append((ph, left, right))
    return disc, petals, T


def starshade(cv, cx, cy, r, n=20, k=0.9, ang=0.0, spin=0.0, petal='#e6eaf0', core='#262c38', light=(-0.6, -0.6),
              dark=False, edge_lw=None):
    disc, petals, T = shade_geom(cx, cy, r, n=n, k=k, ang=ang, spin=spin)
    pm = polys([l + rr[::-1] for _, l, rr in petals])
    dm = polys([disc])
    allm = union(pm, dm)
    cv.over('#020306', np.clip(blur(allm, mw(0.006, 0.002)) * 2.5, 0, 1) * 0.7)
    if dark:
        cv.over(petal, allm)
        return allm
    g = agrad(lighten(petal, 0.15), darken(petal, 0.35), math.degrees(math.atan2(-light[1], -light[0])) + 180)
    cv.over(np.clip(g, 0, 1), pm)
    # each petal: a lit edge and a shadowed edge (petals are slightly curved sheets)
    lw_ = edge_lw or mw(0.006, max(0.0018, r * 0.008))
    cv.over(darken(petal, 0.5), lines([l for _, l, rr in petals], lw_) * pm * 0.55)
    cv.add('#ffffff', lines([rr for _, l, rr in petals], lw_) * pm * 0.25)
    # central hub: dark disc, ribbed, with a lighter rim
    cv.shape(dm, core, bevel=r * 0.05, gloss=0.3, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    rr0 = r * 0.40
    ringm = Z()
    for f in (0.55, 0.85):
        ringm = union(ringm, polys([[T(rr0 * f, 2 * math.pi * i / 60) for i in range(60)]]) - polys([[T(rr0 * f - mw(0.012, 0.004), 2 * math.pi * i / 60) for i in range(60)]]))
    cv.add('#8a96aa', np.clip(ringm, 0, 1) * 0.35)
    return allm


# ------------------------------------------------------------ Jupiter cloud deck
def jove_deck(cv, horizon=0.64, curve=0.10, light_x=-0.6):
    rng = cv.rng
    limb = horizon + curve * ((XN - 0.5) / 0.9) ** 2
    dd = np.clip(YN - limb, 0, None)
    deck = np.clip((YN - limb) * U / 1.5, 0, 1)
    q = (dd ** 0.55) * 8.5 + (noise(rng, 5, 4) - 0.5) * 1.3 + (noise(rng, 1.5, 2) - 0.5) * 0.8 + 0.3
    pal = np.stack([C('#f3e2c8'), C('#c98a52'), C('#ead0a8'), C('#9c5e36'), C('#f6e8d2'), C('#bb7c4a'), C('#e2c094')])
    nP = len(pal)
    fq = np.floor(q)
    f = q - fq
    f = f * f * (3 - 2 * f)
    i0 = fq.astype(int) % nP
    i1 = (i0 + 1) % nP
    col = pal[i0] * (1 - f)[..., None] + pal[i1] * f[..., None]
    tex = noise(rng, 22, 4)
    col = col * (0.86 + 0.28 * tex)[..., None]
    # festoons and small white ovals
    ov = np.clip((noise(rng, 14, 2) - 0.72) * 6, 0, 1) * np.clip(dd * 6, 0, 1)
    col = col * (1 - 0.6 * ov[..., None]) + C('#fffaf0') * (0.6 * ov[..., None])
    sh = np.clip(0.80 + 0.30 * (-(XN - 0.5) * light_x * 0.6 + 0.5), 0.55, 1.15)
    col = col * sh[..., None]
    haze = np.clip(1 - dd / 0.06, 0, 1) ** 2
    col = col * (1 - 0.55 * haze[..., None]) + C('#e8e4e0') * (0.55 * haze[..., None])
    cv.over(np.clip(col, 0, 1), deck)
    cv.add('#bcd2ff', np.clip(1 - np.abs(YN - limb) / 0.02, 0, 1) * 0.55)
    cv.add('#8fb0ff', np.clip(1 - (limb - YN) / 0.05, 0, 1) * (YN < limb) * 0.25)
    return limb, deck


# ============================================================== 1. The Lunar Ark
def hz_lunar_ark():
    cv = Canvas(60101)
    if ICON:
        _ark_icon(cv)
    else:
        _ark_tube(cv)
    return fin(cv, 'gold', 'gold')


def _ark_icon(cv):
    cv.fill(vgrad('#020308', '#090c18'))
    starfield(cv, 30, 0.9, big=0)
    mf = rock_field(cv, 0.53, 0.50, 0.41, '#a8a8a2', mare=0.35, ncr=7)
    orb(cv, 0.53, 0.50, 0.41, mf, light=(0.85, -0.45, -0.1), amb=0.08, gamma=0.8)
    cx, y0, y1, hw = 0.47, 0.22, 0.84, 0.135
    pill = rrect(cx - hw, y0, cx + hw, y1, hw * 0.95)
    cv.glow(pill, '#4aa8ff', 0.06, 0.75)
    cv.shape(pill, vgrad('#2a5478', '#11283f', y0, y1), bevel=0.045, gloss=0.25, shadow=0.3, outline=0.7)
    # the sprout on its plug of soil
    ys = y1 - 0.11
    cv.shape(ell(cx, ys, 0.085, 0.035), '#6a4a30', bevel=0.012, shadow=0, outline=0.5)
    tip = (cx + 0.005, ys - 0.30)
    cv.shape(line(bez((cx, ys - 0.01), (cx - 0.05, ys - 0.15), tip), 0.022), '#58c050', bevel=0.006, shadow=0, outline=0.6, ow=0.008)
    lf = union(X.leaf(tip[0] - 0.055, tip[1] - 0.02, 0.17, -40), X.leaf(tip[0] + 0.06, tip[1] - 0.04, 0.17, -140))
    cv.shape(lf, '#6ad85a', bevel=0.014, gloss=0.4, shadow=0, outline=0.6, ow=0.008)
    # frost on the glass, heavier towards the edges
    fr = np.clip((noise(cv.rng, 24, 3) - 0.40) * 2.4, 0, 1)
    edge = np.clip(np.abs(XN - cx) / hw, 0, 1) ** 1.5
    cv.over('#e6f4fc', pill * fr * (0.22 + 0.7 * edge) * 0.85)
    cv.add('#ffffff', pill * rect(cx - hw * 0.72, y0 + 0.07, cx - hw * 0.46, y1 - 0.07, soft=3) * 0.4)
    cv.over('#e8f6ff', np.clip(pill - rrect(cx - hw + 0.014, y0 + 0.014, cx + hw - 0.014, y1 - 0.014, hw * 0.85), 0, 1) * 0.7)
    # steel end caps
    for (a, b_) in ((y0 - 0.045, y0 + 0.06), (y1 - 0.06, y1 + 0.045)):
        cap = rrect(cx - hw - 0.022, a, cx + hw + 0.022, b_, 0.025)
        cv.shape(cap, '#b4bec8', bevel=0.025, gloss=0.6, shadow=0.3, outline=0.65)
        cv.over('#5e6874', rect(cx - hw - 0.022, (a + b_) / 2 - 0.005, cx + hw + 0.022, (a + b_) / 2 + 0.005) * cap * 0.7)
    glowdot(cv, cx + hw * 0.55, y1 + 0.0, 0.011, '#6fc8ff', g=2.5)


def _ark_tube(cv):
    rng = cv.rng
    vx, vy = 0.52, 0.40
    a, b, Yf = 0.98, 0.82, 0.44
    dx, dy = XN - vx, YN - vy
    sw = np.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    sf = np.where(dy > 0, dy / Yf, 0.0)
    s = np.maximum(np.maximum(sw, sf), 1e-3)
    isfloor = np.clip((sf - sw) * 30 + 0.5, 0, 1)
    Y_ = dy / s
    z = 1.0 / s
    n1 = noise(rng, 14, 4)
    n2 = noise(rng, 70, 2)
    X_ = dx / s
    phi = np.arctan2(Y_ / b, X_ / a)
    flank = np.abs(np.cos(phi))
    zr = rng.random(80)
    ringc = np.interp((np.log(z + 0.3) * 11) % 79, np.arange(80), zr)
    led = np.clip((np.sin(Y_ * 19 + n1 * 5) - 0.55) * 3, 0, 1)
    ledtop = np.clip((np.sin(Y_ * 19 + n1 * 5 + 0.5) - 0.75) * 4, 0, 1)
    wb = (0.45 + 0.55 * flank) * (0.70 + 0.45 * ringc) * (0.80 + 0.45 * (n2 - 0.5)) * (1 - 0.5 * led) + 0.25 * ledtop
    wallc = C('#62626a') * wb[..., None]
    fl = noise(rng, 30, 3)
    floorc = C('#4c4844') * (0.70 + 0.55 * (fl - 0.5))[..., None]
    col = wallc * (1 - isfloor[..., None]) + floorc * isfloor[..., None]
    fall = np.clip(s * 1.1, 0, 1) ** 1.3
    # light bounced off the sunlit floor reaches the ceiling and walls near the skylight
    bounce = np.exp(-((XN - 0.40) ** 2 + (YN - 0.30) ** 2) / 0.12)
    cv.fill(np.clip(col * (0.70 * fall + 0.55 * bounce * fall)[..., None], 0, 1))
    # rubble along the foot of the walls
    rub = np.clip((noise(rng, 40, 2) - 0.55) * 4, 0, 1) * np.clip(1 - np.abs(sf - sw) * 12, 0, 1) * (dy > 0)
    cv.mul(rub * 0.6, 0.5)
    # the collapsed skylight in the near ceiling: black sky, a sliver of Earth
    hx, hy = 0.34, 0.11
    hm = ells([(hx, hy, 0.20, 0.068), (hx - 0.09, hy + 0.014, 0.10, 0.055), (hx + 0.10, hy - 0.006, 0.11, 0.05)], soft=1.0)
    hn = noise(rng, 30, 2)
    hole = np.clip((blur(hm, 0.006) + (hn - 0.5) * 0.5 - 0.45) * 10, 0, 1)
    cv.over('#020308', hole)
    starfield(cv, 120, 0.8, mask=hole, big=0)
    sub_m = cv.img.copy()
    orb(cv, hx + 0.07, hy - 0.01, 0.042, '#3f7fd0', light=(0.9, -0.35, -0.15), amb=0.0, gamma=0.7, atmo='#8fc8ff', atmo_s=0.6)
    cv.img = sub_m * (1 - hole[..., None]) + cv.img * hole[..., None]
    rimm = np.clip(np.clip(blur(hole, 0.008) * 2.5, 0, 1) - hole, 0, 1) * (YN < hy + 0.02)
    cv.add('#f0ece4', rimm * 0.85)
    # the pool of hard sunlight on the floor, and a whisper of the shaft
    pm = ells([(0.40, 0.705, 0.25, 0.052), (0.30, 0.715, 0.13, 0.04), (0.50, 0.70, 0.13, 0.04)], soft=1.0)
    pool = np.clip((blur(pm, 0.006) + (noise(rng, 12, 3) - 0.5) * 0.9 - 0.45) * 12, 0, 1)
    cv.add('#fff6e4', poly([(0.15, 0.12), (0.52, 0.11), (0.66, 0.70), (0.15, 0.72)], soft=10) * 0.07)
    lit = np.clip(floorc * (1.7 + 0.5 * n2[..., None]) + 0.45, 0, 1)
    cv.over(lit, pool)
    cv.add('#d8d0c0', np.clip(blur(pool, 0.08) * 1.4 - pool, 0, 1) * 0.35)
    # rows of frosted cryogenic cabinets along both walls
    for Xf, Xw in ((0.56, 0.80), (-0.56, -0.80)):
        _cabinets(cv, vx, vy, Xf, Xw, Yf, 0.50, np.arange(1.0, 9.6, 0.50), 0.42)
    # the keeper in a pressure suit carrying a sealed case through the light
    fx, fb, fs = 0.47, 0.735, 0.24
    cv.mul(blur(poly([(fx - 0.035, fb - 0.004), (fx + 0.03, fb - 0.004), (fx + 0.10, fb + 0.07), (fx + 0.02, fb + 0.075)]), 0.004), 0.55)
    m, hand, (hhx, hhy), hr = fig(fx, fb, fs, 1, arm=(25, 35), arm2=-20, stride=0.22)
    pack = rrect(fx - fs * 0.20, fb - fs * 0.78, fx - fs * 0.06, fb - fs * 0.48, 0.006)
    cv.shape(pack, '#c8ccd2', bevel=0.008, gloss=0.4, shadow=0.2, outline=0.55)
    cv.shape(m, '#eceef0', bevel=0.012, gloss=0.35, shadow=0.2, outline=0.55)
    cv.add('#ffffff', np.clip(m - shift(m, 0.0, 0.006), 0, 1) * 0.4)
    helm = ell(hhx, hhy, hr * 1.35)
    cv.shape(helm, '#f2f4f6', bevel=0.01, gloss=0.6, shadow=0, outline=0.55)
    cv.shape(ell(hhx + hr * 0.45, hhy + hr * 0.1, hr * 0.8, hr * 0.85) * helm, '#d0a038', bevel=0.006, gloss=0.8, shadow=0, outline=0.4)
    if hand is not None:
        case = rrect(hand[0] - 0.012, hand[1] - 0.006, hand[0] + 0.034, hand[1] + 0.024, 0.004)
        cv.shape(case, '#c8ced6', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.6)
        glowdot(cv, hand[0] + 0.024, hand[1] + 0.004, 0.003, '#5fe070', g=3)


def _cabinets(cv, vx, vy, Xf, Xw, Yf, Hc, zs, zlen):
    rng = cv.rng
    frost = noise(rng, 40, 3)
    for z0 in sorted(zs, reverse=True):
        s0, s1 = 1.0 / z0, 1.0 / (z0 + zlen)
        f = min(1.0, s0 * 1.25) ** 1.25
        yb0, yt0 = vy + Yf * s0, vy + (Yf - Hc) * s0
        yb1, yt1 = vy + Yf * s1, vy + (Yf - Hc) * s1
        xa0, xa1, xw0 = vx + Xf * s0, vx + Xf * s1, vx + Xw * s0
        endm = poly([(xa0, yb0), (xw0, yb0), (xw0, yt0), (xa0, yt0)])
        face = poly([(xa0, yb0), (xa0, yt0), (xa1, yt1), (xa1, yb1)])
        # blue light leaking from the seams onto the floor in front
        cv.add('#3f8fff', blur(ell((xa0 + xa1) / 2, yb0 + 0.004 * s0, abs(xa0 - xa1) * 0.8 + 0.01, 0.015 * s0), 0.02 * s0) * 0.5 * f)
        cv.over(mix('#070b12', '#9fb0c0', f), endm)
        cv.over(mix('#0b121a', '#e2eaf0', f), face)
        cv.over('#ffffff', face * np.clip((frost - 0.5) * 3, 0, 1) * 0.45 * f)
        cv.over('#ffffff', endm * np.clip((frost - 0.55) * 3, 0, 1) * 0.3 * f)
        # seams: the cabinet's near edge and its door split glow cold blue
        sm = (s0 + s1) / 2
        seam = union(line([(xa0, yb0), (xa0, yt0)], max(0.002, 0.006 * s0)),
                     line([(vx + Xf * sm, vy + Yf * sm - 0.01 * sm), (vx + Xf * sm, vy + (Yf - Hc) * sm + 0.01 * sm)], max(0.0015, 0.004 * s0)))
        cv.glow(seam, '#4fa8ff', 0.016 * s0 + 0.003, 1.0 * max(f, 0.25))
        cv.add('#bfe4ff', seam * max(f, 0.3))
        # a small status window on the face
        wy = vy + (Yf - Hc * 0.72) * sm
        cv.add('#7fc8ff', ell(vx + Xf * (s0 * 0.7 + s1 * 0.3), wy, 0.006 * s0, 0.012 * s0) * 0.8 * f)


# ============================================================== 2. Starshade Flotilla
def _telescope(cv, x, y, s, ang, foil='#d0a848'):
    """Small space telescope in profile; ang = the direction it looks (deg CCW): white tube with a slanted sunshade
    at the open front, gold-foil spacecraft bus at the back, a solar array below."""
    P = rotf(x, y, ang)
    ol = mw(0.01, 0.004)
    arr = polys([[P(-0.36 * s, 0.13 * s), P(0.02 * s, 0.13 * s), P(0.02 * s, 0.26 * s), P(-0.36 * s, 0.26 * s)]])
    cv.shape(arr, '#22305a', bevel=0.004, gloss=0.5, shadow=0, outline=0.6, ow=ol)
    cv.over('#7a8cc0', lines([(P(-0.36 * s + i * 0.076 * s, 0.13 * s), P(-0.36 * s + i * 0.076 * s, 0.26 * s)) for i in range(1, 5)], mw(0.006, 0.0018)) * arr * 0.6)
    tube = polys([[P(-0.28 * s, -0.10 * s), P(0.40 * s, -0.10 * s), P(0.28 * s, 0.10 * s), P(-0.28 * s, 0.10 * s)]])
    cv.shape(tube, '#e6e4de', bevel=mw(0.03, 0.05 * s), depth=1.4, gloss=0.5, shadow=0, outline=0.6, ow=ol)
    inner = polys([[P(0.30 * s, -0.075 * s), P(0.37 * s, -0.075 * s), P(0.27 * s, 0.075 * s), P(0.24 * s, 0.075 * s)]])
    cv.over('#0c0e14', inner * 0.95)
    cv.over('#9a9890', lines([(P(0.0, -0.10 * s), P(0.0, 0.10 * s))], mw(0.008, 0.002)) * tube * 0.6)
    bus = polys([[P(-0.44 * s, -0.12 * s), P(-0.27 * s, -0.12 * s), P(-0.27 * s, 0.12 * s), P(-0.44 * s, 0.12 * s)]])
    cv.shape(bus, foil, bevel=mw(0.02, 0.03 * s), gloss=0.6, shadow=0, outline=0.6, ow=ol)
    cv.over(darken(foil, 0.35), lines([(P(-0.40 * s, -0.12 * s), P(-0.33 * s, 0.12 * s))], mw(0.006, 0.002)) * bus * 0.6)
    return tube


def hz_starshade_flotilla():
    cv = Canvas(60102)
    cv.fill(vgrad('#020308', '#05070e'))
    starfield(cv, mw(30, 150), 0.9, big=mw(0, 4))
    if ICON:
        cx, cy, r = 0.53, 0.52, 0.355
        sunstar(cv, cx, cy, 0.022, col='#eef4ff', glow='#bcd0ff', spikes=4, slen=0.52, sw=0.012, halo=4, rot0=45)
        sunstar(cv, cx, cy, 0.02, col='#eef4ff', glow='#bcd0ff', spikes=4, slen=0.40, sw=0.008, halo=3, rot0=0)
        starshade(cv, cx, cy, r, n=20, k=0.94, ang=8, spin=4, edge_lw=0.006)
        glowdot(cv, 0.845, 0.23, 0.016, '#7fb8ff', g=2.2, strength=1.0)
        _telescope(cv, 0.80, 0.84, 0.22, 140)
        return fin(cv, 'gold', 'gold')
    # Earth and Moon small in the lower-right corner
    ef = full3('#2f6fc0')
    lm_ = np.clip((noise(cv.rng, 30, 3) - 0.55) * 6, 0, 1)
    ef = ef * (1 - lm_[..., None]) + C('#7a8a4a') * lm_[..., None]
    cm_ = np.clip((noise(cv.rng, 45, 3) - 0.55) * 4, 0, 1)
    ef = ef * (1 - cm_[..., None]) + C('#ffffff') * cm_[..., None]
    orb(cv, 1.12, 0.86, 0.06, ef, light=(-0.8, -0.5, 0.25), amb=0.0, atmo='#8fc8ff', atmo_s=0.8)
    orb(cv, 1.02, 0.79, 0.016, '#a8a8a2', light=(-0.8, -0.5, 0.2), amb=0.0)
    # the other shades of the flotilla waiting along the line, at their own distances
    for (x, y, r, k, an, sp) in ((-0.13, 0.26, 0.085, 0.30, 25, 0), (0.17, 0.15, 0.06, 0.55, -20, 5),
                                 (0.94, 0.60, 0.13, 0.38, -32, 3), (1.16, 0.32, 0.05, 0.62, 12, 8)):
        starshade(cv, x, y, r, n=20, k=k, ang=an, spin=sp, petal='#d4d9e0')
    # the star being hidden, its light spilling round the petal tips; the planet beside it
    cx, cy, r = 0.55, 0.40, 0.25
    sunstar(cv, cx, cy, 0.03, col='#eef4ff', glow='#bcd0ff', spikes=4, slen=0.45, sw=0.006, halo=6, rot0=45, strength=1.2)
    sunstar(cv, cx, cy, 0.02, col='#eef4ff', glow='#bcd0ff', spikes=4, slen=0.34, sw=0.004, halo=3, rot0=0)
    starshade(cv, cx, cy, r, n=20, k=0.93, ang=6, spin=2)
    glowdot(cv, cx + 0.29, cy - 0.075, 0.007, '#5fa0ff', g=4, strength=1.0)
    # the little telescope in the foreground, looking up the line of sight
    _telescope(cv, 0.04, 0.80, 0.30, 35)
    # a hairline of the line of sight
    cv.add('#9fb8e0', line([(0.15, 0.71), (cx - 0.05, cy + 0.06)], 0.0016, soft=1.0) * 0.15)
    return fin(cv, 'gold', 'gold')


# ============================================================== 3. Sailbeam Array
def _sun_disc(cv, sx, sy, sr, corona=0.9, reach=1.8):
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#ff9a30', np.clip(1 - (d - sr) / (sr * reach), 0, 1) ** 2.4 * 0.85 * corona)
    cv.add('#ffe080', np.clip(1 - (d - sr) / (sr * 0.6), 0, 1) ** 2 * 0.8 * corona)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    gran = noise(cv.rng, 70 if not ICON else 30, 2)
    col = C('#ff9410') * (1 - mu[..., None] ** 0.35) + C('#fff2a8') * mu[..., None] ** 0.35
    col = col * (0.97 + 0.06 * gran[..., None])
    cv.over(np.clip(col, 0, 1), ell(sx, sy, sr, soft=1.5))
    cv.add('#fffbe8', ell(sx, sy, sr, soft=1.5) * mu ** 0.6 * (0.45 if WIDE else 0.2))


def _emitter(cv, x, y, r, lens='#b48cff'):
    hexm = regpoly(x, y, r, 6, 0.0)
    cv.shape(hexm, '#d8b060', bevel=r * 0.25, gloss=0.6, shadow=0, outline=0.6, ow=mw(0.008, 0.004))
    cv.shape(regpoly(x, y, r * 0.66, 6, 0.0), '#5a4a30', bevel=r * 0.12, depth=-1, gloss=0.2, shadow=0, outline=0.3, ow=0.004)
    lm = ell(x, y, r * 0.42)
    cv.shape(lm, '#3a2a6a', bevel=r * 0.15, gloss=0.8, shadow=0, outline=0.4, ow=0.004)
    cv.glow(lm, lens, r * 0.8, 0.8)
    cv.add('#f0e8ff', ell(x, y, r * 0.18) * 0.9)


def hz_sailbeam_array():
    cv = Canvas(60103)
    cv.fill(vgrad('#020206', '#07060c'))
    starfield(cv, mw(25, 90), 0.7, big=mw(0, 2))
    if ICON:
        _sun_disc(cv, 0.0, 1.02, 0.42, corona=0.8, reach=0.7)
        sx, sy = 0.76, 0.24
        ems = [(0.24, 0.70), (0.40, 0.77), (0.56, 0.84)]
        cv.shape(line([(0.14, 0.66), (0.66, 0.89)], 0.026), '#8a7a5a', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
        bm = Z()
        for (x, y) in ems:
            bm = union(bm, line([(x, y), (sx, sy)], 0.014, soft=1.0))
        cv.glow(bm, '#9a5aff', 0.03, 0.9)
        cv.add('#e8d8ff', bm * 0.95)
        for (x, y) in ems:
            _emitter(cv, x, y, 0.085)
        cv.glow(ell(sx, sy, 0.06), '#d8c8ff', 0.06, 0.8)
        light_sail(cv, sx, sy, 0.085, ang=35, k=0.55, col='#eef2f8')
        return fin(cv, 'gold', 'gold')
    # the blazing Sun at the left, grey cratered Mercury in the lower-left corner
    _sun_disc(cv, -0.46, 0.22, 0.60)
    mf = rock_field(cv, 0.12, 1.20, 0.40, '#958c84', mare=0.25, ncr=14, crater=0.7)
    orb(cv, 0.12, 1.20, 0.40, mf, light=(-0.75, -0.55, 0.35), amb=0.03, gamma=0.8)
    # the array: a long truss of hexagonal laser emitters with dull radiators, lit gold by the Sun
    A, B = (-0.10, 0.63), (0.70, 0.50)
    L = (0.88, 0.40)
    tr = [(A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t) for t in np.linspace(0, 1, 2)]
    ang = math.degrees(math.atan2(-(B[1] - A[1]), B[0] - A[0]))
    P = rotf(A[0], A[1], ang)
    Ln = math.hypot(B[0] - A[0], B[1] - A[1])
    # radiator wings above and below the truss, seen almost edge-on: thin ribbed silver sheets, sunlit edges
    for (v0, v1, du) in ((0.018, 0.07, 0.03), (-0.075, -0.115, -0.02)):
        rad = polys([[P(0.03, v0), P(Ln * 0.97, v0), P(Ln * 0.97 + du, v1), P(0.03 + du, v1)]])
        cv.shape(rad, hgrad('#9a9890', '#4a4844', -0.1, 0.8), bevel=0, gloss=0, shadow=0, outline=0.55, ow=0.004)
        cv.over('#2a2826', lines([(P(Ln * t, v0), P(Ln * t + du, v1)) for t in np.linspace(0.04, 0.96, 30)], 0.0018) * rad * 0.6)
        cv.add('#ffd070', np.clip(rad - shift(rad, 0.003, 0.003), 0, 1) * 0.8)
    truss = union(lines([(P(0, -0.012), P(Ln, -0.012)), (P(0, 0.012), P(Ln, 0.012))], 0.004),
                  lines([[P(Ln * i / 40, -0.012 if i % 2 else 0.012) for i in range(41)]], 0.0025))
    cv.shape(truss, '#b89a60', bevel=0, shadow=0, outline=0.5, ow=0.004)
    ems = [P(Ln * t, -0.04) for t in np.linspace(0.06, 0.94, 7)]
    # the emitters' beams converge on the great thin lens; one beam goes on to the stars
    bm = Z()
    for (x, y) in ems:
        bm = union(bm, line([(x, y), L], 0.003, soft=1.0))
    cv.glow(bm, '#8a5aff', 0.008, 0.8)
    cv.add('#e0d4ff', bm * 0.75)
    for (x, y) in ems:
        _emitter(cv, x, y, 0.04)
    E = (XMAX + 0.1, L[1] - (XMAX + 0.1 - L[0]) * 0.62)
    main = line([L, E], 0.006, soft=1.0)
    cv.glow(main, '#9a6aff', 0.02, 1.0)
    cv.glow(main, '#6a3aff', 0.05, 0.35)
    cv.add('#f6f0ff', main)
    lens = rot(ring(L[0], L[1], 0.032, 0.085, 0.005), 20, L[0], L[1])
    cv.shape(lens, '#e0b860', bevel=0, shadow=0, outline=0.5, ow=0.004)
    cv.add('#c8b8ff', rot(ell(L[0], L[1], 0.03, 0.082), 20, L[0], L[1]) * 0.15)
    # the stream of sails racing out along the beam, the nearest a small bright mirror disc
    for i, t in enumerate(np.linspace(0.16, 1.0, 26) ** 1.15):
        x, y = L[0] + (E[0] - L[0]) * t, L[1] + (E[1] - L[1]) * t
        rr = 0.0065 * (1 - 0.6 * t)
        b = 0.6 + 0.4 * ((i * 7) % 3) / 2
        cv.glow(ell(x, y, rr), '#e8e0ff', rr * 3, 0.9 * b)
        cv.add('#ffffff', ell(x, y, rr, soft=1.0) * b)
    sx, sy = L[0] + (E[0] - L[0]) * 0.07, L[1] + (E[1] - L[1]) * 0.07
    dm_ = rot(ell(sx, sy, 0.030, 0.011), 30, sx, sy)
    cv.shape(dm_, rgrad(sx - 0.012, sy - 0.004, 0.045, '#ffffff', '#8a94a8'), bevel=0, shadow=0, outline=0.5, ow=0.004)
    cv.over('#5a6070', rot(ring(sx, sy, 0.030, 0.011, 0.0025), 30, sx, sy) * 0.6)
    sunstar(cv, sx - 0.008, sy - 0.004, 0.004, col='#ffffff', glow='#e0d8ff', spikes=4, slen=0.04, halo=3, rot0=45)
    return fin(cv, 'gold', 'gold')


# ============================================================== 4. Project Daedalus
def balloon_factory(cv, x, y, sz):
    """A floating helium-3 factory: a broad envelope, a deck slung beneath it, an intake line trailing into the clouds."""
    cv.mul(blur(ell(x + sz * 0.4, y + sz * 1.6, sz * 0.8, sz * 0.12), sz * 0.2), 0.35)
    cv.shape(line([(x, y + sz * 0.9), (x + sz * 0.15, y + sz * 1.6)], max(0.002, sz * 0.05)), '#5a5e66', bevel=0, shadow=0, outline=0.3, ow=0.003)
    cv.shape(lines([((x - sz * 0.5, y + sz * 0.15), (x - sz * 0.35, y + sz * 0.62)), ((x + sz * 0.5, y + sz * 0.15), (x + sz * 0.35, y + sz * 0.62))], max(0.0015, sz * 0.03)),
             '#6a6e76', bevel=0, shadow=0, outline=0.3, ow=0.003)
    deck = rrect(x - sz * 0.45, y + sz * 0.58, x + sz * 0.45, y + sz * 0.86, sz * 0.06)
    cv.shape(deck, '#7a8088', bevel=sz * 0.08, gloss=0.4, shadow=0, outline=0.55, ow=0.004)
    cv.add('#ffd890', rects([(x - sz * 0.36 + i * sz * 0.16, y + sz * 0.66, x - sz * 0.30 + i * sz * 0.16, y + sz * 0.74) for i in range(5)]) * 0.9)
    env = ell(x, y, sz * 0.62, sz * 0.40)
    cv.shape(env, '#f0e8da', bevel=sz * 0.3, depth=1.5, gloss=0.5, shadow=0, outline=0.55, ow=0.004)
    cv.over('#c8bca8', union(arc(x, y, sz * 0.62, sz * 0.18, 0, 180, max(0.0015, sz * 0.03)), arc(x, y, sz * 0.3, sz * 0.40, 270, 450, max(0.0015, sz * 0.03))) * env * 0.6)


def daedalus(cv, cx, base, s, wash=0.0):
    """The two-stage fusion starprobe, side view, engine bowl at the bottom; s = height."""
    steel, tankc = '#a2a8b0', '#dcd6c8'
    # back tanks of stage 1
    for sx_ in (-0.10, 0.10):
        cv.shape(ell(cx + sx_ * s, base - 0.375 * s, 0.085 * s), darken(tankc, 0.3), bevel=0.08 * s, depth=1.5, gloss=0.4, shadow=0, outline=0.6)
    # central column (truss) through both stages
    col1 = rect(cx - 0.035 * s, base - 0.80 * s, cx + 0.035 * s, base - 0.20 * s)
    cv.shape(col1, '#6a7078', bevel=0.01 * s, gloss=0.3, shadow=0, outline=0.6)
    xb = []
    for i in range(10):
        y0_, y1_ = base - 0.20 * s - i * 0.06 * s, base - 0.26 * s - i * 0.06 * s
        xb.append(((cx - 0.035 * s, y0_), (cx + 0.035 * s, y1_)))
    cv.over('#3a3e44', lines(xb, mw(0.006, max(0.002, s * 0.004))) * col1 * 0.7)
    # stage 1 reaction chamber: the great bowl, open end down
    bw, bh = 0.30 * s, 0.25 * s
    by = base - 0.02 * s
    dome = ell(cx, by, bw, bh) * (YN < by)
    cv.shape(dome, steel, bevel=0.14 * s, depth=1.4, gloss=0.55, shadow=0, outline=0.65)
    ribs = Z()
    for f in (0.35, 0.65, 0.88):
        ribs = union(ribs, arc(cx, by, bw * f, bh, 180, 360, mw(0.008, max(0.0018, s * 0.004))))
    for f in (0.45, 0.8):
        ribs = union(ribs, arc(cx, by, bw, bh * f, 180, 360, mw(0.008, max(0.0018, s * 0.004))))
    cv.over('#4a5058', ribs * dome * 0.55)
    lip = ell(cx, by, bw * 1.02, 0.03 * s)
    cv.shape(lip, '#7a8088', bevel=0.01 * s, gloss=0.4, shadow=0, outline=0.6)
    cv.over('#14161a', ell(cx, by + 0.004 * s, bw * 0.94, 0.022 * s) * (YN > by - 0.002 * s) * 0.9)
    # front tanks of stage 1 and their struts
    tanks = [(-0.21, 0.335, 0.098), (0.21, 0.335, 0.098), (0.0, 0.31, 0.105)]
    cv.shape(lines([((cx + tx * s, base - ty * s), (cx, base - (ty + 0.05) * s)) for tx, ty, tr in tanks], mw(0.01, max(0.0025, s * 0.006))),
             '#7a8088', bevel=0, shadow=0, outline=0.4, ow=0.004)
    for tx, ty, tr in tanks:
        cv.shape(ell(cx + tx * s, base - ty * s, tr * s), tankc, bevel=tr * s * 0.9, depth=1.6, gloss=0.55, shadow=0, outline=0.6)
    # stage 2: smaller bowl and four tanks
    b2w, b2h, b2y = 0.13 * s, 0.10 * s, base - 0.52 * s
    d2 = ell(cx, b2y, b2w, b2h) * (YN < b2y)
    cv.shape(d2, steel, bevel=0.06 * s, depth=1.4, gloss=0.55, shadow=0, outline=0.6)
    cv.shape(ell(cx, b2y, b2w * 1.03, 0.014 * s), '#7a8088', bevel=0.004, gloss=0.3, shadow=0, outline=0.55)
    for tx, ty, tr in ((-0.035, 0.635, 0.04), (0.035, 0.635, 0.04)):
        cv.shape(ell(cx + tx * s, base - ty * s, tr * s), darken(tankc, 0.25), bevel=tr * s * 0.9, depth=1.5, gloss=0.4, shadow=0, outline=0.6)
    for tx, ty, tr in ((-0.085, 0.60, 0.048), (0.085, 0.60, 0.048)):
        cv.shape(ell(cx + tx * s, base - ty * s, tr * s), tankc, bevel=tr * s * 0.9, depth=1.6, gloss=0.55, shadow=0, outline=0.6)
    # payload bay and the broad disc of the erosion shield on top
    cv.shape(rect(cx - 0.05 * s, base - 0.88 * s, cx + 0.05 * s, base - 0.76 * s), '#8a9098', bevel=0.02 * s, gloss=0.5, shadow=0, outline=0.6)
    cv.shape(ell(cx, base - 0.895 * s, 0.17 * s, 0.025 * s), '#cfd4da', bevel=0.012 * s, gloss=0.7, shadow=0, outline=0.65)
    cv.shape(ell(cx, base - 0.925 * s, 0.035 * s, 0.018 * s), '#9aa0a8', bevel=0.006 * s, gloss=0.5, shadow=0, outline=0.5)
    if wash:
        hull = union(dome, d2, ells([(cx + tx * s, base - ty * s, tr * s, tr * s) for tx, ty, tr in tanks]))
        cv.add('#ffc070', np.clip(hull - shift(hull, -0.01 * s, 0.0), 0, 1) * wash)


def hz_project_daedalus():
    cv = Canvas(60104)
    if ICON:
        cv.fill(vgrad('#020308', '#06070e'))
        starfield(cv, 25, 0.8, big=0)
        K.planet(cv, 0.60, 0.58, 0.40, 'jupiter', light=(-0.6, -0.5), ring=False)
        daedalus(cv, 0.47, 0.93, 0.84, wash=0.3)
        return fin(cv, 'gold', 'gold')
    cv.fill(vgrad('#010206', '#050710'))
    starfield(cv, 110, 0.8, big=3)
    # Europa as a small crescent high to the right
    orb(cv, 1.12, 0.14, 0.035, rock_field(cv, 1.12, 0.14, 0.035, '#d8cfbc', ncr=0), light=(-0.9, 0.1, 0.1), amb=0.0)
    jove_deck(cv, horizon=0.60, curve=0.10)
    # balloon factories far below, harvesting helium-3, each over its small shadow
    for (x, y, sz, hz) in ((-0.13, 0.69, 0.030, 0.45), (0.15, 0.75, 0.042, 0.3), (0.86, 0.71, 0.034, 0.4), (1.13, 0.83, 0.060, 0.1), (0.66, 0.93, 0.052, 0.12)):
        before = cv.img.copy()
        balloon_factory(cv, x, y, sz)
        ch = np.clip(np.abs(cv.img - before).sum(-1) * 20, 0, 1)[..., None]
        cv.img = cv.img * (1 - hz * ch) + C('#e2d4bf') * (hz * ch)
    cx, base, s = 0.50, 0.86, 0.80
    # the construction frame behind the ship
    hfr = 1.02 * s
    fw = 0.40 * s
    frame_back = union(lattice(cx - fw, base + 0.04, hfr, wb=0.05, wt=0.05, n=12, lw=0.004),
                       lattice(cx + fw, base + 0.04, hfr, wb=0.05, wt=0.05, n=12, lw=0.004))
    gird = Z()
    for f in (0.16, 0.48, 0.80, 0.98):
        y = base + 0.04 - hfr * f
        gird = union(gird, lines([((cx - fw, y), (cx + fw, y)), ((cx - fw, y + 0.012), (cx + fw, y + 0.012))], 0.0035))
    cv.shape(union(frame_back, gird), '#5a6068', bevel=0, shadow=0, outline=0.5, ow=0.004)
    cv.add('#ffc890', np.clip(union(frame_back, gird) - shift(union(frame_back, gird), 0.002, 0.002), 0, 1) * 0.35)
    daedalus(cv, cx, base, s, wash=0.45)
    # a front girder and the work lights
    front = lines([((cx - fw - 0.02, base - 0.30 * s), (cx + fw + 0.02, base - 0.30 * s))], 0.006)
    cv.shape(front, '#6a7078', bevel=0, shadow=0, outline=0.55, ow=0.004)
    for (x, y) in ((cx - fw, base - 0.25 * s), (cx + fw, base - 0.62 * s), (cx - fw, base - 0.78 * s), (cx + fw, base - 0.05 * s),
                   (cx + fw, base - 0.30 * s), (cx - fw, base - 0.47 * s)):
        glowdot(cv, x, y, 0.006, '#ffd28a', g=4, strength=1.0)
    # tiny tugs at work, for scale
    for (x, y, an) in ((cx + 0.22, base - 0.50 * s, 10), (cx - 0.25, base - 0.66 * s, -15), (cx + 0.12, base - 0.93 * s, 0), (cx - 0.36, base - 0.12 * s, 30)):
        tm = rot(rrect(x - 0.012, y - 0.007, x + 0.012, y + 0.007, 0.003), an, x, y)
        cv.shape(tm, '#d8d4c8', bevel=0.003, gloss=0.5, shadow=0, outline=0.6)
        glowdot(cv, x - 0.016, y + 0.002, 0.003, '#bfe0ff', g=3)
        glowdot(cv, x + 0.008, y - 0.006, 0.002, '#ffb070', g=2)
    return fin(cv, 'gold', 'gold')


# ============================================================== 5. Oort Relay Chain
def relay(cv, x, y, s, ang=-14, lit=1.0, red=True, light=(-0.8, -0.3), dishr=None):
    """A relay station: dish on a slender truss, an RTG at the foot, a small radiator and a red status light."""
    P = rotf(x, y, ang)
    w = max(mw(0.010, 0.0016), s * 0.022)
    top, foot = P(0, -0.20 * s), P(0, 0.55 * s)
    tr = lines([(P(-0.025 * s, -0.20 * s), P(-0.025 * s, 0.55 * s)), (P(0.025 * s, -0.20 * s), P(0.025 * s, 0.55 * s))], w)
    zz = lines([[P((-0.025 if i % 2 else 0.025) * s, -0.20 * s + 0.75 * s * i / 12) for i in range(13)]], w * 0.7)
    tcol = mix('#1a1e26', '#8a909a', lit)
    cv.shape(union(tr, zz), tcol, bevel=0, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    # radiator fin
    rad = polys([[P(0.03 * s, 0.18 * s), P(0.26 * s, 0.22 * s), P(0.26 * s, 0.30 * s), P(0.03 * s, 0.30 * s)]])
    cv.shape(rad, mix('#141820', '#5a606a', lit), bevel=0, shadow=0, outline=0.45, ow=mw(0.006, 0.003))
    # RTG at the foot
    fx, fy = foot
    rtg = rot(rrect(fx - 0.05 * s, fy - 0.07 * s, fx + 0.05 * s, fy + 0.07 * s, 0.02 * s), ang, fx, fy)
    cv.shape(rtg, mix('#141418', '#4a4640', lit), bevel=0.02 * s, gloss=0.3, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    # the dish
    dr = dishr or 0.24 * s
    bowl(cv, top[0], top[1], dr, k=0.62, ang=ang + 28, col=mix('#20242c', '#e6eaee', lit), back=mix('#101218', '#6a707a', lit),
         axis=(0.5, 0.45), light=light, lw=max(mw(0.008, 0.0015), s * 0.012), struts=mix('#20242c', '#8a909a', lit))
    if red:
        lx, ly = P(0.0, 0.10 * s)
        rr = max(mw(0.012, 0.003), s * 0.022)
        cv.glow(ell(lx, ly, rr), '#ff3a2a', rr * 3.5, 1.0)
        cv.add('#ffb0a0', ell(lx, ly, rr * 0.6, soft=1.0))
    return top


def hz_oort_relay_chain():
    cv = Canvas(60105)
    cv.fill(vgrad('#010208', '#060a1c'))
    starfield(cv, mw(22, 110), 0.7, big=mw(0, 2))
    if ICON:
        VP, P0, s0 = (0.90, 0.20), (0.32, 0.64), 0.48
        sun = (0.78, 0.80)
        zs = [1.0, 1.75, 2.9, 4.8, 8.0]
    else:
        VP, P0, s0 = (1.22, 0.30), (0.20, 0.70), 0.34
        sun = (-0.13, 0.22)
        zs = [1.0, 1.6, 2.5, 3.9, 6.0, 9.2, 14.0, 21.0]
    sunstar(cv, sun[0], sun[1], mw(0.012, 0.0045), col='#fff2d8', glow='#ffc870', spikes=4, slen=mw(0.10, 0.06),
            sw=mw(0.008, 0.0016), halo=5, rot0=45)
    # icy comet nuclei drifting between the stations, one trailing a wisp of frost
    if ICON:
        lump(cv, 0.64, 0.56, 0.05, '#4a4e58', light=(-0.3, 0.9), seed=3, rim=0.5)
    else:
        for (x, y, r, sd) in ((0.52, 0.86, 0.035, 1), (-0.08, 0.52, 0.022, 2), (0.98, 0.70, 0.026, 3), (0.32, 0.20, 0.016, 4), (1.10, 0.52, 0.012, 5)):
            m = lump(cv, x, y, r, '#4c505a', light=(-0.9, -0.3), seed=sd, rim=0.45)
        wisp = blade(bez((0.525, 0.86), (0.66, 0.82), (0.84, 0.83)), 0.03, 0.002)
        cv.add('#bcd8ff', blur(wisp, 0.006) * 0.25)
    pts = []
    for z in zs:
        pts.append(((VP[0] + (P0[0] - VP[0]) / z, VP[1] + (P0[1] - VP[1]) / z), s0 / z))
    # the dotted beams from dish to dish
    tops = [(p[0], p[1] - 0.2 * sz) for p, sz in pts]
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = tops[i], tops[i + 1]
        sz = pts[i + 1][1]
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(3, int(L / max(sz * 0.18, mw(0.04, 0.008))))
        dots = ells([(x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, max(mw(0.009, 0.0016), sz * 0.012), max(mw(0.009, 0.0016), sz * 0.012)) for j in range(1, n)], soft=1.0)
        cv.add('#9fc4ff', dots * mw(0.75, 0.55))
    for (p, sz), z in reversed(list(zip(pts, zs))):
        lit = max(0.10, mw(0.8, 0.6) / z ** 0.5)
        relay(cv, p[0], p[1], sz, ang=-12, lit=lit, light=(-0.9, -0.3))
    return fin(cv, 'gold', 'gold')


# ============================================================== 6. Solar Gravitational Lens Telescope
def _sgl_scope(cv, x, y, s, ang):
    """Telescope with a coronagraph shield; ang = the direction it looks (deg CCW). We see it from behind."""
    a = math.radians(ang)
    ux, uy = math.cos(a), -math.sin(a)
    fx, fy = x + ux * 0.34 * s, y + uy * 0.34 * s
    # coronagraph shield (behind the tube from our side): a broad disc square to the line of sight
    sh = rot(ell(fx, fy, 0.05 * s, 0.33 * s), ang, fx, fy)
    cv.shape(sh, '#8a92a2', bevel=0.02 * s, gloss=0.4, shadow=0, outline=0.6, ow=mw(0.01, 0.004))
    cv.over('#5a6272', rot(ring(fx, fy, 0.03 * s, 0.22 * s, mw(0.01, 0.003)), ang, fx, fy) * sh * 0.6)
    cv.add('#ffe8b0', np.clip(sh - shift(sh, 0.006 * s, 0.006 * s), 0, 1) * 0.5)
    # RTG boom
    P = rotf(x, y, ang)
    b0, b1 = P(-0.05 * s, 0.10 * s), P(-0.30 * s, 0.42 * s)
    cv.shape(line([b0, b1], mw(0.012, max(0.003, s * 0.012))), '#8a8478', bevel=0, shadow=0, outline=0.4, ow=0.004)
    rx, ry = b1
    cv.shape(rot(rrect(rx - 0.05 * s, ry - 0.035 * s, rx + 0.05 * s, ry + 0.035 * s, 0.01 * s), ang - 50, rx, ry), '#4a4640', bevel=0.01 * s, gloss=0.3, shadow=0, outline=0.5)
    # the tube, dark foil with a gold band; its back end faces us
    d = drum(cv, x, y, 0.11 * s, 0.62 * s, 0.045 * s, ang + 180, '#3a3e4c', capcol='#2a2c36', light=(-0.5, -0.7, 0.4), outline=0.65)
    cv.over('#c8a040', d['strip'](0.55, 0.78) * 0.85)
    cv.over('#14161c', d['hoop'](0.55, mw(0.01, 0.003)) * 0.7)
    # small high-gain dish on the back, pointing home along the same line
    hx, hy = P(-0.30 * s, -0.12 * s)
    bowl(cv, hx, hy, 0.09 * s, k=0.45, ang=ang + 90, col='#e6e2d8', back='#8a8478', axis=(-ux, -uy), feed=False)
    return d


def _planet_inset(cv, x, y, r, rim='#e0b860', block=None):
    """A round, soft 'reconstructed' image of a blue-white cloudy planet in a thin gold rim."""
    dm = ell(x, y, r)
    cv.glow(dm, '#e0b860', r * 0.25, 0.35)
    cv.over('#03060c', dm)
    pr = r * 0.72
    cl = noise(cv.rng, 2.4 / pr, 4)
    swirl = 0.5 + 0.5 * np.sin((YN - y) / pr * 7 + cl * 7)
    fld = full3('#3f78c0')
    land = np.clip((noise(cv.rng, 1.6 / pr, 3) - 0.56) * 6, 0, 1)
    fld = fld * (1 - 0.6 * land[..., None]) + C('#6a7a5a') * (0.6 * land[..., None])
    cm = np.clip((swirl * 0.6 + cl * 0.6 - 0.62) * 3.5, 0, 1)
    fld = fld * (1 - cm[..., None]) + C('#f4f8ff') * cm[..., None]
    before = cv.img.copy()
    orb(cv, x, y, pr, fld, light=(-0.6, -0.4, 0.7), amb=0.05, gamma=0.8, atmo='#9fd0ff', atmo_s=0.8)
    if block:
        k = max(2, int(block * U))
        small = cv.img[::k, ::k]
        big = np.repeat(np.repeat(small, k, axis=0), k, axis=1)[:H, :W]
        soft_ = ndi.gaussian_filter(big, (k * 0.35, k * 0.35, 0))
        cv.img = before * (1 - dm[..., None]) + soft_ * dm[..., None]
    rm = ring(x, y, r, r, mw(0.014, max(0.003, r * 0.04)))
    cv.shape(rm, rim, bevel=0.003, gloss=0.6, shadow=0, outline=0.5, ow=mw(0.006, 0.003))
    return dm


def hz_solar_gravitational_lens():
    cv = Canvas(60106)
    cv.fill(vgrad('#010206', '#04060c'))
    starfield(cv, mw(25, 120), 0.75, big=mw(0, 3))
    if ICON:
        sx, sy, R = 0.47, 0.45, 0.235
        ringm = ring(sx, sy, R, R, 0.022)
        cv.glow(ringm, '#ffcf60', 0.03, 0.8)
        cv.add('#ffe6a0', ringm * 0.95)
        sunstar(cv, sx, sy, 0.026, col='#fff8e8', glow='#ffd890', spikes=4, slen=0.17, sw=0.012, halo=3.5)
        _planet_inset(cv, 0.80, 0.22, 0.10, block=0.02)
        _sgl_scope(cv, 0.76, 0.80, 0.28, 155)
        return fin(cv, 'gold', 'gold')
    milkyway(cv, 0.2, 0.55, ang=24, width=0.25, col='#b8c4e8', strength=0.12, lane=False)
    sx, sy, R = 0.30, 0.42, 0.16
    # the Einstein ring: a perfectly thin, faint golden circle around the point-like Sun
    ringm = ring(sx, sy, R, R, 0.0035)
    cv.glow(ringm, '#ffc860', 0.012, 0.55)
    ang_ = np.arctan2(YN - sy, XN - sx)
    cv.add('#ffe2a0', ringm * (0.55 + 0.3 * np.cos(ang_ * 2 + 0.7)))
    sunstar(cv, sx, sy, 0.007, col='#fffaf0', glow='#ffd890', spikes=4, slen=0.11, sw=0.0026, halo=4.5)
    # the reconstructed planet, as the telescope will deliver it
    ix, iy, ir = 1.04, 0.25, 0.135
    _planet_inset(cv, ix, iy, ir, block=0.012)
    # the telescope, far out, looking back at the Sun
    tx, ty = 0.86, 0.66
    a = math.degrees(math.atan2(-(sy - ty), sx - tx))
    cv.add('#e0b860', lines([((tx + 0.03, ty - 0.06), (ix - ir * 0.72, iy + ir * 0.70))], 0.0022, soft=1.0) * 0.45)
    _sgl_scope(cv, tx, ty, 0.42, a)
    return fin(cv, 'gold', 'gold')


# ============================================================== events
def ev_heliopause():
    cv = Canvas(60201)
    cv.fill(vgrad('#03050d', '#0a1230'))
    # the bubble we have just left: a faint amber skin curving behind the probe, the Sun a star inside
    bx, by, BR = -0.62, 0.86, 1.02
    d = np.sqrt((XN - bx) ** 2 + (YN - by) ** 2)
    inside = np.clip((BR - d) * 40, 0, 1)
    cv.add('#3a2410', inside * np.clip(1 - (BR - d) / 0.5, 0, 1) * 0.35)
    skin = np.clip(1 - np.abs(d - BR) / 0.035, 0, 1) ** 1.5
    cv.add('#ffa850', skin * 0.55 * (0.7 + 0.3 * noise(cv.rng, 6, 2)))
    cv.add('#ff8a30', np.clip(1 - np.abs(d - BR) / 0.12, 0, 1) ** 2 * 0.22)
    starfield(cv, 140, 0.85, mask=np.clip(1 - inside, 0, 1), big=3)
    starfield(cv, 60, 0.45, mask=inside, big=0)
    sunstar(cv, 0.16, 0.78, 0.007, col='#fff0d0', glow='#ffc070', spikes=4, slen=0.06, sw=0.003, halo=5, rot0=45)
    voyager(cv, 0.62, 0.40, 0.30, ang=-16, light=(-0.6, 0.5), dim=0.95)
    return fin(cv)


def ev_pluto_downlink():
    cv = Canvas(60202)
    cv.fill(vgrad('#1c1510', '#0c0907'))
    # warm ceiling lamps
    for x in (0.20, 0.55, 0.88):
        cv.add('#ffcf8a', blur(ell(x, 0.02, 0.10, 0.03), 0.04) * 0.35)
    # main screen: Pluto with its great heart
    sm = rrect(0.10, 0.10, 0.66, 0.56, 0.01)
    cv.shape(sm, '#24262c', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    disp = rect(0.12, 0.12, 0.64, 0.54)
    cv.over('#04060c', disp)
    px, py, pr = 0.38, 0.33, 0.18
    fld = rock_field(cv, px, py, pr, '#c8a27c', ncr=4, crater=0.6)
    dark = np.clip((ell(px - 0.10, py + 0.06, 0.13, 0.06, soft=6.0) + (noise(cv.rng, 18, 2) - 0.5) * 0.6 - 0.35) * 3, 0, 1)
    fld = fld * (1 - dark[..., None]) + C('#5a3020') * dark[..., None]
    heart = union(ell(px + 0.025, py - 0.005, 0.06, 0.065), ell(px + 0.10, py - 0.01, 0.055, 0.06),
                  poly([(px - 0.03, py + 0.02), (px + 0.15, py + 0.015), (px + 0.075, py + 0.13)], soft=3.0))
    heart = blur(heart, 0.004) * ell(px, py, pr)
    fld = fld * (1 - heart[..., None]) + C('#f6efe2') * heart[..., None]
    fld = fld * (1 - 0.3 * (heart * (XN < px + 0.06))[..., None]) + C('#e2eaf0') * (0.3 * (heart * (XN < px + 0.06))[..., None])
    orb(cv, px, py, pr, fld, light=(-0.3, -0.4, 0.85), amb=0.15, gamma=0.7)
    cv.glow(disp, '#a8b4c0', 0.08, 0.18)
    # second screen: the thin crescent with its layers of blue haze
    s2 = rrect(0.70, 0.14, 0.93, 0.44, 0.01)
    cv.shape(s2, '#24262c', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    d2 = rect(0.72, 0.16, 0.91, 0.42)
    cv.over('#020308', d2)
    cx2, cy2, r2 = 0.815, 0.45, 0.15
    pm = ell(cx2, cy2, r2)
    cv.over('#0a0806', pm * d2)
    for i, (w, al) in enumerate(((0.004, 0.95), (0.010, 0.55), (0.017, 0.35), (0.025, 0.2))):
        cv.add('#6fb4ff', arc(cx2, cy2, r2 + w, r2 + w, 205, 335, 0.003) * d2 * al)
    cv.add('#d8ecff', arc(cx2, cy2, r2 - 0.002, r2 - 0.002, 215, 325, 0.003) * d2 * 0.8)
    # the team, backs to us, faces turned to each other
    cv.add('#6a5a48', blur(rect(0.0, 0.6, 1.0, 1.0), 0.05) * 0.1)
    human(cv, 0.20, 0.96, 0.46, 1, body='#3a5a7a', hair='#2a1e16', arm=(160, 170), arm2=(160, 175), back=True, rim='#ffd8a0')
    human(cv, 0.40, 0.98, 0.48, 1, body='#7a3a2a', skin='#a87a58', hair='#1a1410', arm=(70, 100), back=False, rim='#ffd8a0')
    human(cv, 0.52, 0.98, 0.45, -1, body='#4a6a4a', skin='#e0b896', hair='#8a5a2a', arm=(70, 95), back=False, rim='#ffd8a0')
    m, hand, _, _ = human(cv, 0.78, 0.97, 0.46, -1, body='#5a4a6a', skin='#c08a64', hair='#3a2a1c', arm=(40, 120), back=False, rim='#ffd8a0')
    if hand is not None:
        cv.shape(rrect(hand[0] - 0.02, hand[1] - 0.035, hand[0] + 0.012, hand[1] + 0.005, 0.005), '#f2eee6', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    # the console in front, coffee cups standing on it
    desk = rect(-0.1, 0.84, 1.1, 1.1)
    cv.shape(desk, vgrad('#3a2c20', '#18120c', 0.84, 1.0), bevel=0.01, gloss=0.3, shadow=0.5, outline=0.6)
    cv.add('#ffc890', rect(-0.1, 0.84, 1.1, 0.848) * 0.5)
    for (x, y0) in ((0.30, 0.20), (0.62, 0.30)):
        cv.add('#7fb0d0', rrect(x - 0.06, 0.87, x + 0.06, 0.93, 0.005) * y0)
    for x in (0.12, 0.60, 0.86):
        cup = union(rect(x - 0.022, 0.785, x + 0.022, 0.845), ell(x, 0.845, 0.022, 0.006))
        cv.shape(cup, '#f2eee6', bevel=0.008, gloss=0.5, shadow=0.35, outline=0.6)
        cv.shape(ring(x + 0.028, 0.81, 0.011, 0.014, 0.006), '#e8e2d8', bevel=0.002, shadow=0, outline=0.4)
        cv.over('#3a2414', ell(x, 0.787, 0.018, 0.005) * 0.9)
    return fin(cv)


def ev_census_of_worlds():
    cv = Canvas(60203)
    cv.fill(rgrad(0.5, 0.30, 0.75, '#0c1428', '#020308'))
    # the dome's lower edge (cove) and the hall below
    cove = 0.70 + 0.10 * ((XN - 0.5) / 0.5) ** 2
    hall = np.clip((YN - cove) * U / 2, 0, 1)
    # the great spiral of known worlds: small and hot at the centre, larger and cooler outward
    # dome ribs
    rib = Z()
    for f in (0.55, 0.80, 1.05):
        rib = union(rib, arc(0.5, 0.80, 0.62 * f, 0.62 * f, 180, 360, 0.003))
    for a_ in range(200, 350, 25):
        rib = union(rib, line([(0.5, 0.80), (0.5 + 0.75 * math.cos(math.radians(a_)), 0.80 + 0.75 * math.sin(math.radians(a_)))], 0.0025))
    cv.add('#2a3a66', rib * 0.35)
    N = 760
    cx, cy = 0.5, 0.33
    rng = cv.rng
    buckets = {}
    for i in range(N):
        t = rng.random() ** 0.8
        arm = i % 2
        rr = 0.03 + 0.40 * t
        th = arm * math.pi + 2.6 * math.log(rr / 0.03 + 1) + rng.normal(0, 0.22 + 0.1 * (1 - t))
        x, y = cx + rr * math.cos(th), cy + rr * math.sin(th) * 0.72
        b = int(t * 0.78 * 14)
        sz = 0.0025 + 0.0065 * t * (0.5 + rng.random())
        buckets.setdefault(b, []).append((x, y, sz, sz))
    for b, es in buckets.items():
        r_, g_, b_ = colorsys.hsv_to_rgb((b + 0.5) / 14, 0.55, 1.0)
        m = ells(es, soft=0.8) * (1 - hall)
        cv.glow(m, (r_, g_, b_), 0.006, 0.7)
        cv.add((r_, g_, b_), m * 0.95)
    # one small blue-green world, ringed
    hx, hy = 0.665, 0.25
    cv.add('#40ffc0', ell(hx, hy, 0.008) * 0.9)
    cv.glow(ell(hx, hy, 0.008), '#40ffc0', 0.012, 0.9)
    cv.shape(ring(hx, hy, 0.03, 0.03, 0.005), '#90ffd8', bevel=0, shadow=0, outline=0.3, ow=0.004)
    cv.glow(ring(hx, hy, 0.03, 0.03, 0.005), '#40ffc0', 0.01, 0.6)
    # hall, cove rim light and the people looking up
    cv.over(vgrad('#141a2c', '#06080e', 0.7, 1.0), hall)
    cv.add('#6a7ab0', np.clip(1 - np.abs(YN - cove) / 0.008, 0, 1) * 0.5)
    sil = '#0c1020'
    people = [(0.12, 0.36, -1, (165, 175)), (0.25, 0.23, 1, 10), (0.35, 0.24, 1, (150, 170)), (0.48, 0.38, 1, 5),
              (0.60, 0.22, -1, 5), (0.70, 0.25, 1, (160, 175)), (0.82, 0.37, -1, 10), (0.92, 0.22, -1, 0)]
    for (x, s, d, arm) in people:
        m, hand, (hhx, hhy), hr = fig(x, 0.985, s, d, arm=arm, arm2=0)
        cv.shape(m, sil, bevel=0.004, shadow=0, outline=0.5, ow=0.005)
        cv.add('#8ab0ff', np.clip(m - shift(m, 0, 0.008), 0, 1) * 0.8)
        cv.add('#1a2440', m * 0.35)
    return fin(cv)


def ev_argued_signature():
    cv = Canvas(60204)
    cv.fill(vgrad('#161c2a', '#0b0f17'))
    # wall screen: a dim red star with a hazy planet crossing its face
    sm = rrect(0.40, 0.08, 0.93, 0.48, 0.01)
    cv.shape(sm, '#1c1e24', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    disp = rect(0.42, 0.10, 0.91, 0.46)
    cv.over('#030305', disp)
    sx, sy, sr = 0.665, 0.28, 0.135
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#a02010', np.clip(1 - (d - sr) / 0.06, 0, 1) ** 2 * 0.5 * disp)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    col = C('#5a1006') * (1 - mu[..., None] ** 0.5) + C('#d84020') * mu[..., None] ** 0.5
    cv.over(np.clip(col * (0.9 + 0.2 * noise(cv.rng, 30, 2))[..., None], 0, 1), ell(sx, sy, sr) * disp)
    ppx, ppy, ppr = 0.62, 0.25, 0.03
    cv.add('#6fb0ff', ring(ppx, ppy, ppr + 0.004, ppr + 0.004, 0.008) * 0.75)
    cv.glow(ring(ppx, ppy, ppr + 0.004, ppr + 0.004, 0.006), '#4f90ff', 0.008, 0.6)
    cv.over('#06080c', ell(ppx, ppy, ppr))
    cv.glow(disp, '#ff6040', 0.06, 0.12)
    # the two astronomers behind the desk
    human(cv, 0.20, 1.02, 0.62, 1, body='#4a5a3a', skin='#c89a74', hair='#5a3a22', arm=(35, 70), arm2=5, lean=0.25, rim='#ffcf80', rimdir=(-0.005, 0.0))
    m, hand, (hhx, hhy), hr = human(cv, 0.80, 1.02, 0.60, -1, body='#6a3a5a', skin='#8a5a3c', hair='#141010', arm=(60, 165), arm2=(40, 150), rim='#ffcf80', rimdir=(0.005, 0.0))
    # she shakes her head
    cv.add('#e8e0d0', union(arc(hhx, hhy, hr * 1.9, hr * 1.5, 155, 205, 0.004), arc(hhx, hhy, hr * 1.9, hr * 1.5, -25, 25, 0.004)) * 0.6)
    # the desk, lamp-lit
    desk = rect(-0.1, 0.66, 1.1, 1.1)
    cv.shape(desk, vgrad('#4a3424', '#1e140c', 0.66, 1.0), bevel=0.008, gloss=0.2, shadow=0.5, outline=0.6)
    cv.add('#ffc070', ell(0.48, 0.80, 0.38, 0.16, soft=30) * 0.35)
    # desk lamp at the right
    cv.shape(union(ell(0.60, 0.70, 0.05, 0.013), line([(0.60, 0.69), (0.63, 0.58), (0.56, 0.53)], 0.010)), '#2a2a2e', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6)
    shade_ = poly([(0.50, 0.55), (0.57, 0.51), (0.59, 0.555), (0.52, 0.595)])
    cv.shape(shade_, '#2f6a4a', bevel=0.008, gloss=0.5, shadow=0, outline=0.6)
    cv.glow(rot(ell(0.54, 0.585, 0.03, 0.008), 28, 0.54, 0.585), '#ffd080', 0.03, 0.9)
    # the printed spectrum with one small bump circled in red
    paper = poly([(0.20, 0.71), (0.68, 0.70), (0.74, 0.90), (0.15, 0.92)])
    cv.shape(paper, '#f2ecdc', bevel=0.004, gloss=0.2, shadow=0.45, outline=0.5)
    pts = []
    rng = np.random.default_rng(7)
    for i in range(46):
        t = i / 45
        x = 0.21 + 0.48 * t + 0.02 * t
        base_y = 0.79 + 0.01 * t
        y = base_y + (rng.random() - 0.5) * 0.035 - 0.03 * math.exp(-((t - 0.25) / 0.05) ** 2) * 0
        if 30 <= i <= 32:
            y = base_y - 0.03 if i == 31 else base_y - 0.012
        pts.append((x, y))
    cv.shape(line(pts, 0.0045), '#24242e', bevel=0, shadow=0, outline=0)
    bx, by = pts[31]
    cv.shape(ring(bx, by - 0.003, 0.033, 0.028, 0.007), '#d42a24', bevel=0, shadow=0, outline=0.2, ow=0.004)
    return fin(cv)


def kneel(cv, cx, base, s, d=1, body='#7a5a3a', legs='#3a3a44', skin='#c89a74', hair='#c8c8c8', arm=(60, 60), rim=None):
    """A person kneeling on one knee, facing d."""
    hip = (cx, base - 0.30 * s)
    m = union(line([(cx - d * 0.02 * s, base - 0.03 * s), (cx - d * 0.26 * s, base - 0.03 * s)], 0.07 * s),       # shin on the floor
              line([hip, (cx - d * 0.02 * s, base - 0.04 * s)], 0.085 * s),                                       # thigh down to the knee
              line([hip, (cx + d * 0.22 * s, base - 0.30 * s), (cx + d * 0.22 * s, base - 0.03 * s)], 0.08 * s))   # other leg planted
    cv.shape(m, legs, bevel=0.006, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    torso = poly([(cx - 0.065 * s, base - 0.28 * s), (cx + 0.065 * s, base - 0.28 * s), (cx + d * 0.03 * s + 0.07 * s, base - 0.66 * s),
                  (cx + d * 0.03 * s - 0.07 * s, base - 0.66 * s)])
    sh = (cx + d * 0.05 * s, base - 0.63 * s)
    r1 = math.radians(arm[0])
    el = (sh[0] + d * math.sin(r1) * 0.18 * s, sh[1] + math.cos(r1) * 0.18 * s)
    r2 = math.radians(arm[1])
    hand = (el[0] + d * math.sin(r2) * 0.16 * s, el[1] + math.cos(r2) * 0.16 * s)
    armm = line([sh, el, hand], 0.06 * s)
    cv.shape(union(torso, armm), body, bevel=0.008, gloss=0.2, shadow=0.2, outline=0.55, ow=0.005)
    hx, hy = cx + d * 0.06 * s, base - 0.75 * s
    hr = 0.085 * s
    cv.shape(KP.peg_m(hx, hy, hr, d), skin, bevel=0.005, gloss=0.2, shadow=0, outline=0.45, ow=0.005)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    cv.shape(ell(hx - d * hr * 0.3, hy - hr * 0.3, hr, hr * 0.8) * (YN < hy + hr * 0.1) * (XN * d < (hx + d * hr * 0.2) * d), hair, bevel=0.004, shadow=0, outline=0.35)
    cv.shape(KP.hand_at(hand[0], hand[1], 0.035 * s), skin, bevel=0.003, shadow=0, outline=0.35)
    KP.far_hand(cv, m, skin)
    if rim:
        allm = union(m, torso, armm, ell(hx, hy, hr))
        cv.add(rim, np.clip(allm - shift(allm, 0.005, 0.0), 0, 1) * 0.6)
    return hand


def ev_childs_question():
    cv = Canvas(60205)
    cv.fill(vgrad('#0c1220', '#070a12'))
    # wall screen of blue static
    sm = rrect(0.08, 0.08, 0.60, 0.58, 0.012)
    cv.shape(sm, '#1a1c22', bevel=0.01, gloss=0.3, shadow=0.4, outline=0.6)
    disp = rect(0.10, 0.10, 0.58, 0.56)
    st = cv.rng.random((H, W)).astype(np.float32)
    st = ndi.gaussian_filter(st, 0.8)
    st = np.clip((st - 0.5) * 6 + 0.5, 0, 1)
    cv.over(vgrad('#1a4a8a', '#0e2a5a', 0.1, 0.56), disp)
    cv.add('#a8d4ff', disp * st * 0.6)
    cv.add('#ffffff', disp * np.clip((st - 0.8) * 3, 0, 1) * 0.3)
    cv.glow(disp, '#3a7ad0', 0.08, 0.35)
    # window on the night: the great white dish under the stars
    wm = rect(0.66, 0.08, 0.92, 0.62)
    cv.shape(rrect(0.645, 0.065, 0.935, 0.635, 0.008), '#22252c', bevel=0.008, gloss=0.3, shadow=0.3, outline=0.6)
    before = cv.img.copy()
    cv.over(vgrad('#050a1c', '#12204a', 0.08, 0.62), wm)
    starfield(cv, 260, 0.9, mask=wm, big=0)
    cv.over('#0a0e14', rect(0.66, 0.56, 0.92, 0.62) * wm)
    cv.shape(poly([(0.775, 0.58), (0.795, 0.46), (0.815, 0.46), (0.835, 0.58)]) * wm, '#8a929e', bevel=0.004, shadow=0, outline=0.5)
    bowl(cv, 0.80, 0.38, 0.095, k=0.55, ang=-35, col='#eef2f6', back='#8a929e', axis=(0.45, 0.55), light=(0.4, -0.8), lw=0.004)
    cv.img = before * (1 - wm[..., None]) + cv.img * wm[..., None]
    cv.over('#22252c', rect(0.785, 0.08, 0.795, 0.62))
    # floor with the screen's reflection
    cv.over(vgrad('#0c1220', '#05070c', 0.80, 1.0), rect(-0.1, 0.80, 1.1, 1.1))
    cv.add('#2a5aa0', ell(0.34, 0.86, 0.30, 0.04, soft=20) * 0.35)
    # the child on tiptoe and the director kneeling beside her
    kneel(cv, 0.53, 0.93, 0.48, d=-1, body='#7a5a3a', legs='#34343c', skin='#d8ae8a', hair='#d0d0d0', arm=(85, 50), rim='#6aa8ff')
    cx, base, s = 0.33, 0.905, 0.30
    m, hand, (hhx, hhy), hr = fig(cx, base, s, -1, arm=(25, 10), arm2=(20, 5), stride=0.02)
    cv.shape(m, '#1f2a4a', bevel=0.005, gloss=0.2, shadow=0.3, outline=0.55, ow=0.005)
    skirt = poly([(cx - s * 0.11, base - s * 0.46), (cx + s * 0.11, base - s * 0.46), (cx + s * 0.16, base - s * 0.28), (cx - s * 0.16, base - s * 0.28)])
    cv.shape(skirt, '#5a5a64', bevel=0.004, shadow=0, outline=0.5, ow=0.004)
    cv.over('#e8e8ec', m * (YN > base - s * 0.20) * (YN < base - s * 0.08) * 0.9)
    cv.shape(union(ell(cx + 0.006, base + 0.002, 0.016, 0.006), ell(cx - 0.012, base + 0.002, 0.016, 0.006)), '#141418', bevel=0.002, shadow=0, outline=0.4)
    cv.shape(ell(hhx, hhy - 0.004, hr * 1.12), '#4a2c18', bevel=0.004, gloss=0.2, shadow=0, outline=0.45, ow=0.005)
    cv.shape(blade([(hhx + hr * 0.6, hhy - hr * 0.4), (hhx + hr * 1.4, hhy + hr * 0.2), (hhx + hr * 1.5, hhy + hr * 1.3)], hr * 0.7, hr * 0.2), '#4a2c18', bevel=0.003, shadow=0, outline=0.45)
    cv.add('#7ab8ff', np.clip(union(m, ell(hhx, hhy, hr)) - shift(union(m, ell(hhx, hhy, hr)), 0.004, 0.003), 0, 1) * 0.7)
    return fin(cv)


def ev_proxima_flyby():
    cv = Canvas(60206)
    cv.fill(vgrad('#050203', '#0a0306'))
    starfield(cv, 90, 0.6, big=1)
    # Proxima Centauri fills the left of the sky: big, dim, red, spotted
    sx, sy, sr = -0.20, 0.52, 0.56
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    cv.add('#b02810', np.clip(1 - (d - sr) / 0.25, 0, 1) ** 2.5 * 0.55)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    col = C('#4a0c04') * (1 - mu[..., None] ** 0.55) + C('#d84a1c') * mu[..., None] ** 0.55
    gran = noise(cv.rng, 26, 3)
    spots = np.clip((noise(cv.rng, 7, 3) - 0.66) * 6, 0, 1)
    col = col * (0.86 + 0.24 * gran[..., None]) * (1 - 0.5 * spots[..., None])
    cv.over(np.clip(col, 0, 1), ell(sx, sy, sr, soft=1.5))
    # Alpha Centauri A and B, far off
    sunstar(cv, 0.84, 0.15, 0.006, col='#fff6e0', glow='#ffe0a0', spikes=4, slen=0.07, sw=0.0025, halo=4, rot0=45)
    sunstar(cv, 0.89, 0.19, 0.0045, col='#ffe8c8', glow='#ffc890', spikes=4, slen=0.05, sw=0.002, halo=4, rot0=45)
    # Proxima b: dark, half-lit by its star
    px, py, pr = 0.64, 0.68, 0.22
    fld = rock_field(cv, px, py, pr, '#8a6a58', mare=0.45, ncr=5, crater=0.8)
    orb(cv, px, py, pr, fld, light=(-0.95, -0.25, 0.15), amb=0.01, gamma=0.8, tint='#ffb8a0', atmo='#ff9a7a', atmo_s=0.6)
    # the chip and its wide sail flashing past
    tx, ty = 0.52, 0.27
    streak = Z()
    for k_ in (-0.02, 0.0, 0.02):
        streak = union(streak, line([(tx - 0.30, ty + 0.11 + k_ * 0.6), (tx - 0.06, ty + 0.02 + k_ * 0.6)], 0.003, soft=2.0))
    cv.add('#ffe0d8', streak * hgrad('#000000', '#ffffff', tx - 0.30, tx - 0.06)[..., 0] * 0.35)
    light_sail(cv, tx, ty, 0.085, ang=20, k=0.42, col='#f4f6fa', tint='#ffd8cc')
    cv.glow(ell(tx - 0.02, ty - 0.005, 0.01), '#ffffff', 0.03, 0.7)
    return fin(cv)


def big_dish(cv, cx, cy, r, ang=-30, col='#e8ecf2', ped='#3a3e46', base=0.80, lit=1.0):
    """Deep-space tracking antenna: big concave dish on an alidade, quadripod and sub-reflector."""
    cv.shape(poly([(cx - r * 0.42, base), (cx - r * 0.22, cy + r * 0.25), (cx + r * 0.22, cy + r * 0.25), (cx + r * 0.42, base)]), ped,
             bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    cv.shape(rect(cx - r * 0.5, base - 0.03, cx + r * 0.5, base), darken(ped, 0.3), bevel=0.004, shadow=0, outline=0.5)
    face = bowl(cv, cx, cy, r, k=0.55, ang=ang, col=col, back=mix('#20242c', '#9aa2ae', lit), axis=(0.45, 0.6), light=(0.3, -0.85),
                lw=0.006, struts=mix('#20242c', '#b8c0ca', lit), bright=lit)
    P = rotf(cx, cy, ang)
    pan = Z()
    for f in (0.35, 0.62, 0.86):
        pan = union(pan, rot(ring(cx, cy, r * f, r * 0.55 * f, 0.003), ang, cx, cy))
    for k_ in range(12):
        t = math.radians(k_ * 30)
        pan = union(pan, line([P(r * 0.2 * math.cos(t), r * 0.11 * math.sin(t)), P(r * 0.95 * math.cos(t), r * 0.52 * math.sin(t))], 0.0025))
    cv.mul(pan * face, 0.25)
    return face


def ev_carrier_wave():
    cv = Canvas(60207)
    cv.fill(vgrad('#040816', '#13234e'))
    milkyway(cv, 0.45, 0.30, ang=-38, width=0.20, strength=0.22)
    starfield(cv, 120, 0.8, big=4)
    # ground and hills
    hill = np.clip((YN - (0.76 + 0.03 * np.sin(XN * 7) + 0.02 * noise(cv.rng, 4, 2))) * U / 2, 0, 1)
    cv.over(vgrad('#0a0e18', '#04060a', 0.74, 1.0), hill)
    # the great dish
    cv.add('#ffcf8a', ell(0.64, 0.78, 0.12, 0.02, soft=20) * 0.3)
    big_dish(cv, 0.63, 0.34, 0.27, ang=-28, col='#dfe4ec', ped='#2a2e36', base=0.80, lit=0.85)
    for (x, y) in ((0.52, 0.78), (0.74, 0.78)):
        glowdot(cv, x, y, 0.004, '#ffd08a', g=3)
    # the control building with its one lit window
    bld = rect(0.06, 0.60, 0.50, 0.95)
    cv.shape(bld, vgrad('#22262e', '#14161c', 0.6, 0.95), bevel=0.006, gloss=0.2, shadow=0.4, outline=0.6)
    cv.shape(rect(0.04, 0.58, 0.52, 0.615), '#2e323a', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.6)
    win = rect(0.11, 0.645, 0.45, 0.90)
    cv.over(vgrad('#3a2e1c', '#1e1810', 0.645, 0.9), win)
    cv.add('#ffc880', ell(0.18, 0.66, 0.12, 0.06, soft=20) * win * 0.3)
    # the screen: flat noise and one thin green spike
    scr = rrect(0.31, 0.70, 0.43, 0.82, 0.006)
    cv.shape(scr * win, '#0a100c', bevel=0.004, gloss=0.4, shadow=0, outline=0.6)
    rng = np.random.default_rng(11)
    pts = []
    for i in range(30):
        x = 0.32 + 0.10 * i / 29
        y = 0.795 - 0.004 * rng.random()
        if i == 17:
            y = 0.715
        pts.append((x, y))
    gl = line(pts, 0.003, soft=0.8)
    cv.glow(gl, '#40ff60', 0.008, 0.8)
    cv.add('#b8ffb0', gl)
    cv.glow(scr, '#30c050', 0.03, 0.35)
    # the engineer in headphones leaning in
    m, hand, (hhx, hhy), hr = fig(0.22, 0.95, 0.34, 1, arm=(70, 95), arm2=(60, 90), lean=0.55)
    cv.shape(m * win, '#3a4a5a', bevel=0.004, gloss=0.2, shadow=0, outline=0.55, ow=0.005)
    cv.shape(ell(hhx, hhy, hr) * win, '#c8946a', bevel=0.004, shadow=0, outline=0.45, ow=0.005)
    cv.shape(ell(hhx - hr * 0.3, hhy - hr * 0.35, hr * 0.95, hr * 0.7) * (YN < hhy - hr * 0.05) * win, '#2a1e16', bevel=0.003, shadow=0, outline=0.3)
    cv.shape(arc(hhx, hhy, hr * 1.2, hr * 1.25, 190, 350, 0.006) * win, '#1a1a1e', bevel=0, shadow=0, outline=0.3)
    cv.shape(ell(hhx - hr * 0.1, hhy + hr * 0.05, hr * 0.38, hr * 0.5) * win, '#2a2a30', bevel=0.003, gloss=0.4, shadow=0, outline=0.4)
    cv.add('#60ff80', np.clip(ell(hhx, hhy, hr) - shift(ell(hhx, hhy, hr), -0.005, 0), 0, 1) * win * 0.6)
    cv.shape(rect(0.11, 0.86, 0.45, 0.90) * win, '#3a3026', bevel=0.003, gloss=0.2, shadow=0, outline=0.4)
    cv.shape(np.clip(rrect(0.10, 0.635, 0.46, 0.91, 0.004) - rrect(0.11, 0.645, 0.45, 0.90, 0.004), 0, 1), '#30343c', bevel=0.004, gloss=0.3, shadow=0, outline=0.5)
    return fin(cv)


def ev_heliosphere_shape():
    cv = Canvas(60208)
    cv.fill(rgrad(0.5, 0.42, 0.75, '#0a1418', '#020406'))
    # the projector and its faint column of light
    cv.add('#3fa0a0', poly([(0.44, 0.74), (0.56, 0.74), (0.86, 0.10), (0.14, 0.10)], soft=20) * 0.06)
    # interstellar gas streaming in from the left and parting around the bubble
    bx, by = 0.50, 0.42
    flow = Z()
    for y0 in np.linspace(0.12, 0.72, 11):
        pts = []
        for x in np.linspace(0.04, 0.96, 50):
            g = math.exp(-((x - 0.52) / 0.24) ** 2) if x < 0.52 else math.exp(-((x - 0.52) / 0.36) ** 2) * 0.85 + 0.15 * (1 - math.exp(-((x - 0.52) / 0.36) ** 2))
            sgn = 1 if y0 >= by else -1
            push = 0.24 * g * math.exp(-abs(y0 - by) / 0.25)
            pts.append((x, y0 + sgn * push))
        flow = union(flow, line(pts, 0.0035, soft=1.0))
    cv.add('#5fd0c8', flow * 0.30)
    # the bubble: blunt nose to the left, a short tail split in two lobes
    bub = union(ell(0.47, 0.42, 0.22, 0.20), ell(0.66, 0.335, 0.17, 0.10), ell(0.66, 0.505, 0.17, 0.10))
    bub = sub(bub, ell(0.82, 0.42, 0.06, 0.035, soft=3.0))
    bub = blur(bub, 0.008)
    cv.over('#000000', bub * 0.5)
    cv.add('#2fa8a8', bub * 0.30)
    edge = np.clip(bub - blur(bub, 0.03) * 0.9, 0, 1) * 2
    cv.add('#7ff0e0', np.clip(edge, 0, 1) * 0.7)
    ts = ring(0.46, 0.42, 0.11, 0.105, 0.012, soft=3.0)
    cv.add('#ffa840', ts * 0.6)
    cv.glow(ts, '#ff9a30', 0.02, 0.5)
    cv.add('#ff9a30', ell(0.46, 0.42, 0.11, 0.105, soft=10.0) * 0.18)
    sunstar(cv, 0.45, 0.42, 0.006, col='#fff8e0', glow='#ffd890', spikes=4, slen=0.05, sw=0.002, halo=4)
    # projector disc
    cv.shape(ell(0.50, 0.76, 0.10, 0.022), '#2a3238', bevel=0.006, gloss=0.4, shadow=0.3, outline=0.6)
    cv.add('#6fe0d8', ell(0.50, 0.755, 0.06, 0.010) * 0.5)
    # the balcony and its scientists
    for (x, s, d, arm, hair) in ((0.20, 0.36, 1, (150, 165), '#3a2a1c'), (0.70, 0.34, -1, 0, '#c8c8c8'), (0.84, 0.30, -1, 5, '#1a1410')):
        m, hand, (hhx, hhy), hr = fig(x, 1.0, s, d, arm=arm, arm2=0)
        cv.shape(m, '#10161c', bevel=0.004, shadow=0, outline=0.5, ow=0.005)
        cv.shape(ell(hhx, hhy, hr), mix('#10161c', hair, 0.35), bevel=0.004, shadow=0, outline=0.4, ow=0.005)
        cv.add('#7fe0d8', np.clip(m - shift(m, 0, 0.006), 0, 1) * 0.5)
        cv.add('#ffb060', np.clip(m - shift(m, -d * 0.005, 0), 0, 1) * 0.3)
    rail = union(rect(-0.1, 0.815, 1.1, 0.83), rects([(x, 0.83, x + 0.012, 0.95) for x in np.linspace(0.06, 0.92, 9)]))
    cv.shape(rail, '#2a343c', bevel=0.004, gloss=0.5, shadow=0.3, outline=0.6)
    cv.add('#7fe0d8', rect(-0.1, 0.815, 1.1, 0.819) * 0.5)
    cv.over('#0a0e12', rect(-0.1, 0.95, 1.1, 1.1))
    return fin(cv)


def ev_bracewell_null():
    cv = Canvas(60209)
    cv.fill(vgrad('#020305', '#06070b'))
    starfield(cv, 110, 0.7, big=2)
    # a thin crescent of the Earth far behind
    orb(cv, 0.26, 0.22, 0.13, '#3a6aa8', light=(-0.65, -0.6, -0.35), amb=0.0, gamma=0.9, atmo='#8fc0ff', atmo_s=0.5)
    # the tumbling asteroid in its quiet orbit
    ax_, ay_, ar = 0.42, 0.64, 0.25
    am = lump(cv, ax_, ay_, ar, '#6a665e', light=(0.7, -0.5), seed=21, rim=0.25)
    rng = cv.rng
    craters = ells([(ax_ + (rng.random() - 0.5) * ar * 1.4, ay_ + (rng.random() - 0.5) * ar * 1.1, ar * (0.05 + 0.08 * rng.random()), ar * (0.04 + 0.06 * rng.random())) for _ in range(12)])
    cv.mul(craters * am, 0.3)
    cv.add('#d8d0c0', np.clip(shift(craters, 0.004, 0.004) - craters, 0, 1) * am * 0.2)
    # the probe's warm searchlight pool and the old satellite in it
    sx, sy = 0.40, 0.56
    pool = ell(sx, sy, 0.17, 0.12, soft=14.0) * am
    cv.add('#ffc070', pool * 0.55)
    sat = rot(rrect(sx - 0.07, sy - 0.05, sx + 0.07, sy + 0.045, 0.01), 12, sx, sy)
    cv.shape(sat, '#b8a888', bevel=0.012, gloss=0.4, shadow=0.45, outline=0.6)
    cv.mul(sat * np.clip((noise(rng, 30, 2) - 0.45) * 3, 0, 1), 0.3)
    panel = rot(poly([(sx + 0.07, sy - 0.02), (sx + 0.19, sy - 0.08), (sx + 0.21, sy - 0.035), (sx + 0.07, sy + 0.012)]), 12, sx, sy)
    cv.shape(panel, '#3a4a6a', bevel=0.004, gloss=0.4, shadow=0.35, outline=0.6)
    cv.over('#7a8aa8', rot(lines([((sx + 0.08 + i * 0.03, sy - 0.03 - i * 0.008), (sx + 0.08 + i * 0.03, sy + 0.003 - i * 0.008)) for i in range(3)], 0.003), 12, sx, sy) * panel * 0.5)
    cv.shape(rot(line([(sx - 0.03, sy - 0.04), (sx - 0.06, sy - 0.10), (sx - 0.04, sy - 0.12)], 0.005), 12, sx, sy), '#a8a090', bevel=0, shadow=0, outline=0.4)
    patch = rot(rect(sx - 0.03, sy - 0.02, sx + 0.01, sy + 0.005), 12, sx, sy)
    cv.over('#a89a8a', patch * 0.6)
    cv.over('#8a9aa8', rot(ell(sx - 0.01, sy - 0.0075, 0.008, 0.007), 12, sx, sy) * 0.5)
    dust = np.clip((YN - (sy + 0.005 - 0.02 * np.sin((XN - sx) * 20))) * 60, 0, 1) * ell(sx, sy + 0.02, 0.13, 0.05, soft=4.0)
    cv.over(np.clip(C('#7a7468') * (0.9 + 0.2 * noise(rng, 40, 2))[..., None] + C('#ffc070') * 0.25, 0, 1), dust * 0.95)
    # the probe hovering with its lamp
    probe = (0.76, 0.28)
    lx, ly = probe[0] - 0.06, probe[1] + 0.04
    cv.add('#ffd090', poly([(lx - 0.01, ly - 0.01), (lx + 0.012, ly + 0.012), (sx + 0.13, sy + 0.06), (sx - 0.14, sy - 0.05)], soft=12) * 0.07)
    # the searcher: a squat gold-foil octagon on four thruster arms, lamp on a boom (no solar wings)
    cv.shape(lines([((probe[0] - 0.07, probe[1] - 0.05), (probe[0] + 0.07, probe[1] + 0.05)), ((probe[0] - 0.07, probe[1] + 0.05), (probe[0] + 0.07, probe[1] - 0.05))], 0.006), '#8a8478', bevel=0, shadow=0, outline=0.5)
    cv.shape(regpoly(probe[0], probe[1], 0.048, 8, 0.39), '#d8b050', bevel=0.016, gloss=0.6, shadow=0, outline=0.6)
    cv.over('#8a6a28', regpoly(probe[0], probe[1], 0.026, 8, 0.39) * 0.5)
    cv.shape(line([probe, (lx, ly)], 0.006), '#8a8478', bevel=0, shadow=0, outline=0.5)
    cv.shape(rot(rrect(lx - 0.018, ly - 0.012, lx + 0.012, ly + 0.012, 0.004), 35, lx, ly), '#3a3a3e', bevel=0.004, shadow=0, outline=0.5)
    glowdot(cv, lx - 0.008, ly + 0.006, 0.010, '#ffd890', g=3.5, strength=1.0)
    return fin(cv)


def ev_seeds_returned():
    cv = Canvas(60210)
    hor = 0.60
    cv.fill(vgrad('#7a9ccc', '#f6c47a', 0.0, hor))
    cv.add('#ffe6b0', ell(0.20, hor, 0.45, 0.25, soft=40) * 0.6)
    cv.add('#fff4d8', ell(0.20, hor, 0.08, 0.06, soft=10) * 0.8)
    cv.over('#fff8e8', ell(0.20, hor, 0.035) * (YN < hor))
    K.rays(cv, 0.20, hor, col='#fff2c0', n=14, strength=0.15, length=0.7)
    # the pale Moon still up in the morning sky
    orb(cv, 0.80, 0.16, 0.05, rock_field(cv, 0.80, 0.16, 0.05, '#e8eaf0', mare=0.25, ncr=0), light=(-0.8, 0.3, 0.6), amb=0.55, gamma=0.6)
    cv.over('#a8c0e0', ell(0.80, 0.16, 0.05) * 0.35)
    # distant hills, the field in rows
    K.hills(cv, hor - 0.01, '#6a7a4a', amp=0.02)
    vx, vy = 0.55, hor - 0.02
    fieldm = np.clip((YN - hor) * U / 2, 0, 1)
    th = np.arctan2(XN - vx, np.maximum(YN - vy, 1e-3))
    rows = 0.5 + 0.5 * np.sin(th * 42)
    near = np.clip((YN - hor) / 0.4, 0, 1)
    fc = C('#c8a43a') * (1 - rows[..., None]) + C('#6aa63a') * rows[..., None]
    fc = fc * (0.6 + 0.5 * near[..., None]) + C('#ffd890') * (0.15 * (1 - near[..., None]))
    cv.over(np.clip(fc, 0, 1), fieldm)
    # the patch of withered grey stalks in the foreground
    wm = ell(0.20, 0.90, 0.30, 0.10, soft=10)
    cv.over('#7a7268', wm * fieldm * 0.9)
    rng = cv.rng
    stalks = []
    for i in range(40):
        x = 0.0 + 0.42 * rng.random()
        y = 0.84 + 0.12 * rng.random()
        stalks.append(((x, y), (x + (rng.random() - 0.5) * 0.05, y - 0.05 - 0.04 * rng.random()), (x + (rng.random() - 0.3) * 0.08, y - 0.07)))
    cv.shape(lines(stalks, 0.004) * wm, '#a8a49a', bevel=0, shadow=0.2, outline=0.4, ow=0.004)
    green = []
    for i in range(30):
        x = 0.50 + 0.45 * rng.random()
        y = 0.86 + 0.10 * rng.random()
        green.append(((x, y), (x + (rng.random() - 0.5) * 0.02, y - 0.07 - 0.03 * rng.random())))
    cv.shape(lines(green, 0.005), '#5fb03a', bevel=0, shadow=0.2, outline=0.4, ow=0.004)
    # the farmers waiting at the edge of the blight
    human(cv, 0.40, 0.86, 0.24, -1, body='#3a5a8a', skin='#a87050', hair='#1a1410', arm=(160, 120), arm2=0, sh=0.3)
    human(cv, 0.50, 0.87, 0.26, -1, body='#b0702a', skin='#c89a74', hair='#3a2a1c', arm=5, arm2=0, sh=0.3)
    human(cv, 0.58, 0.865, 0.18, -1, body='#5a8a4a', skin='#d8ae8a', hair='#5a3a22', arm=(150, 160), arm2=0, sh=0.3)
    # the lander coming down with the sealed case under its belly
    lx, ly, s = 0.58, 0.28, 0.32
    for sg in (-1, 1):
        cv.glow(ell(lx + sg * s * 0.28, ly + s * 0.36, 0.012, 0.02), '#cfe6ff', 0.025, 0.7)
    legs = lines([((lx - s * 0.2, ly + s * 0.1), (lx - s * 0.42, ly + s * 0.42)), ((lx + s * 0.2, ly + s * 0.1), (lx + s * 0.42, ly + s * 0.42))], 0.008)
    cv.shape(legs, '#8a8e96', bevel=0, shadow=0, outline=0.5)
    cv.shape(union(ell(lx - s * 0.44, ly + s * 0.43, 0.02, 0.006), ell(lx + s * 0.44, ly + s * 0.43, 0.02, 0.006)), '#6a6e76', bevel=0.003, shadow=0, outline=0.5)
    body = poly([(lx - s * 0.30, ly + s * 0.15), (lx - s * 0.22, ly - s * 0.18), (lx + s * 0.22, ly - s * 0.18), (lx + s * 0.30, ly + s * 0.15)])
    cv.shape(body, '#e6e2d8', bevel=0.02, gloss=0.5, shadow=0, outline=0.6)
    cv.shape(ell(lx, ly - s * 0.18, s * 0.22, s * 0.05), '#d0ccc0', bevel=0.006, gloss=0.4, shadow=0, outline=0.5)
    cv.add('#ffe0a0', np.clip(body - shift(body, 0.006, 0), 0, 1) * 0.6)
    case = rrect(lx - s * 0.14, ly + s * 0.17, lx + s * 0.14, ly + s * 0.32, 0.006)
    cv.shape(case, '#c8ccd4', bevel=0.012, gloss=0.8, shadow=0, outline=0.6)
    cv.over('#6a6e76', rects([(lx - s * 0.10, ly + s * 0.15, lx - s * 0.07, ly + s * 0.33), (lx + s * 0.07, ly + s * 0.15, lx + s * 0.10, ly + s * 0.33)]) * 0.9)
    glowdot(cv, lx, ly + s * 0.245, 0.004, '#60e070', g=3)
    return fin(cv)


def ev_alpha_cen_a():
    cv = Canvas(60211)
    cv.fill(vgrad('#020204', '#050508'))
    starfield(cv, 90, 0.6, big=1)
    # Alpha Centauri B, further off and orange
    sunstar(cv, 0.18, 0.18, 0.006, col='#ffd0a0', glow='#ff9a40', spikes=4, slen=0.06, sw=0.0025, halo=4, rot0=45)
    cx, cy, r = 0.46, 0.52, 0.31
    # the blazing star behind the shade: its glow and rays escape only between the petal tips
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)
    cv.add('#ffcf60', np.clip(1 - d / 0.62, 0, 1) ** 2.2 * 0.75)
    K.rays(cv, cx, cy, col='#fff0b0', n=8, strength=0.16, length=0.6)
    allm = starshade(cv, cx, cy, r, n=16, k=0.97, ang=0, spin=11, petal='#07080b', dark=True)
    edge = np.clip(blur(allm, 0.006) * 1.6 - allm, 0, 1) * np.clip(1 - d / (r * 1.1), 0, 1)
    cv.add('#ffe08a', edge * 0.9)
    # the giant: a small cream-banded world glowing just outside the petals
    px, py, pr = 0.84, 0.36, 0.04
    fld = full3('#e8d8b0')
    bands = 0.5 + 0.5 * np.sin((YN - py) / pr * 9)
    fld = fld * (1 - 0.3 * bands[..., None]) + C('#c8a868') * (0.3 * bands[..., None])
    orb(cv, px, py, pr, fld, light=(-0.9, 0.35, 0.3), amb=0.04, gamma=0.8, atmo='#ffe8b0', atmo_s=0.7)
    return fin(cv)


def ev_voyager_overtaken():
    cv = Canvas(60212)
    cv.fill(vgrad('#020306', '#07080e'))
    starfield(cv, 120, 0.8, big=3)
    sunstar(cv, 0.14, 0.84, 0.006, col='#fff0d0', glow='#ffc070', spikes=4, slen=0.05, sw=0.0025, halo=5, rot0=45)
    # the new sail streaking past, high above
    hx, hy = 0.80, 0.17
    tr = blade([(0.06, 0.30), (0.40, 0.235), (hx - 0.01, hy + 0.002)], 0.0, 0.010)
    cv.add('#c8d8ff', blur(tr, 0.006) * 0.5)
    cv.add('#ffffff', tr * hgrad('#000000', '#ffffff', 0.06, hx)[..., 0] * 0.8)
    cv.glow(ell(hx, hy, 0.012), '#e0ecff', 0.03, 0.9)
    light_sail(cv, hx + 0.012, hy - 0.002, 0.035, ang=10, k=0.45, col='#f4f6fa', chip=False)
    # the old probe, drifting
    voyager(cv, 0.44, 0.60, 0.40, ang=10, old=True, light=(-0.6, 0.6), dim=0.9)
    return fin(cv)


def ev_comet_census():
    cv = Canvas(60213)
    cv.fill(vgrad('#010206', '#03050c'))
    starfield(cv, 45, 0.5, big=0)
    # the view through the station's telescope: a field of stars, one winking out behind a dark lump
    ix, iy, ir = 0.64, 0.33, 0.26
    vm = ell(ix, iy, ir)
    before = cv.img.copy()
    cv.over(rgrad(ix, iy, ir, '#0a1220', '#040810'), vm)
    starfield(cv, 500, 0.9, mask=vm, big=0)
    lx, ly = ix + 0.05, iy + 0.03
    lm = lump(cv, lx, ly, 0.055, '#000000', seed=8, shape_only=True)
    sx, sy = lx + 0.045, ly - 0.035
    cv.glow(ell(sx, sy, 0.006), '#e8f0ff', 0.012, 0.8)
    cv.add('#ffffff', ell(sx, sy, 0.0065))
    cv.over('#030508', lm)
    cv.add('#3a4458', np.clip(lm - shift(lm, 0.004, 0.003), 0, 1) * 0.6)
    cv.img = before * (1 - vm[..., None]) + cv.img * vm[..., None]
    cv.shape(ring(ix, iy, ir, ir, 0.016), '#4a5060', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    # the relay station in near-total darkness
    st = relay(cv, 0.26, 0.62, 0.62, ang=-20, lit=0.22, red=False, light=(0.6, -0.6), dishr=0.15)
    # its little telescope, pointed at the view
    tm = rot(rrect(0.30, 0.56, 0.42, 0.59, 0.008), 25, 0.36, 0.575)
    cv.shape(tm, '#3a3e48', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    cv.add('#5a6070', line([(0.42, 0.53), (ix - ir * 0.75, iy + ir * 0.66)], 0.002) * 0.4)
    # the tally panel: the only warm light out here
    pmk = rrect(0.10, 0.78, 0.36, 0.88, 0.008)
    cv.shape(pmk, '#2a2620', bevel=0.006, gloss=0.3, shadow=0, outline=0.6)
    disp = rrect(0.115, 0.79, 0.345, 0.87, 0.005)
    cv.over('#ffb050', disp)
    cv.glow(disp, '#ff9a30', 0.03, 0.5)
    tal = []
    x = 0.13
    for g in range(3):
        n = 4 if g < 2 else 3
        for j in range(n):
            tal.append(((x + j * 0.016, 0.805), (x + j * 0.016, 0.855)))
        if g < 2:
            tal.append(((x - 0.006, 0.85), (x + 0.056, 0.81)))
        x += 0.078
    cv.over('#3a1a08', lines(tal, 0.005) * 0.9)
    return fin(cv)


def ev_another_earth():
    cv = Canvas(60214)
    cv.fill('#04050a')
    # the dim red star's glow at the edge
    cv.add('#c03018', rgrad(-0.10, 0.62, 0.55, '#ffffff', '#000000')[..., 0] * 0.55)
    cx, cy, r = 0.52, 0.50, 0.385
    rng = cv.rng
    cl = noise(rng, 5, 4)
    sw_ = 0.5 + 0.5 * np.sin((YN - cy) / r * 9 + cl * 7 + np.sin((XN - cx) / r * 3) * 1.2)
    fld = full3('#5a7690')
    land = np.clip((noise(rng, 3.2, 4) - 0.55) * 5, 0, 1)
    fld = fld * (1 - 0.65 * land[..., None]) + C('#2e3a3e') * (0.65 * land[..., None])
    cm = np.clip((sw_ * 0.55 + cl * 0.7 - 0.66) * 3.2, 0, 1)
    fld = fld * (1 - 0.9 * cm[..., None]) + C('#e8eef2') * (0.9 * cm[..., None])
    orb(cv, cx, cy, r, fld, light=(-0.95, -0.15, 0.30), amb=0.015, gamma=0.85, tint='#fff0ea', atmo='#bfe0ff', atmo_s=0.55)
    # rebuilt from data: soft, faintly blocky
    k = 7
    small = cv.img[::k, ::k]
    big = np.repeat(np.repeat(small, k, axis=0), k, axis=1)[:H, :W]
    big = ndi.gaussian_filter(big, (1.6, 1.6, 0))
    dm = ell(cx, cy, r * 1.06, soft=6.0)
    cv.img = cv.img * (1 - dm[..., None] * 0.75) + big * (dm[..., None] * 0.75)
    scan = (np.sin(YN * U / 2.2) * 0.5 + 0.5)
    cv.mul(scan * ell(cx, cy, r * 1.04, soft=4.0), 0.06)
    return fin(cv)


def ev_barnard_flyby():
    cv = Canvas(60215)
    cv.fill(vgrad('#040203', '#080305'))
    starfield(cv, 110, 0.65, big=2)
    # the fusion probe's exhaust far behind, fading away
    tr = blade([(0.98, 0.06), (0.80, 0.11), (0.62, 0.15)], 0.010, 0.0)
    cv.add('#a8c8ff', blur(tr, 0.006) * 0.35)
    cv.add('#e8f0ff', tr * hgrad('#000000', '#ffffff', 0.62, 0.98)[..., 0] * 0.7)
    glowdot(cv, 0.985, 0.058, 0.004, '#ffffff', g=3)
    # Barnard's Star: small, dim, red
    sx, sy, sr = 0.24, 0.30, 0.075
    cv.add('#a02010', rgrad(sx, sy, 0.35, '#ffffff', '#000000')[..., 0] * 0.45)
    d = np.sqrt((XN - sx) ** 2 + (YN - sy) ** 2)
    mu = np.sqrt(np.clip(1 - (d / sr) ** 2, 0, 1))
    cv.over(np.clip(C('#701808') * (1 - mu[..., None] ** 0.5) + C('#e85a28') * mu[..., None] ** 0.5, 0, 1), ell(sx, sy, sr))
    # four small dark worlds packed close in
    for (x, y, r) in ((0.40, 0.25, 0.018), (0.12, 0.47, 0.022), (0.46, 0.45, 0.028)):
        f = rock_field(cv, x, y, r, '#6a5a50', ncr=0)
        lx_, ly_ = sx - x, sy - y
        orb(cv, x, y, r, f, light=(lx_, ly_, 0.05), amb=0.0, gamma=0.8, tint='#ffb090')
    # the nearest, baked and cracked on its day side
    px, py, pr = 0.70, 0.66, 0.20
    fld = rock_field(cv, px, py, pr, '#9a6a4a', mare=0.3, ncr=6, crater=0.6)
    crk = Z()
    rng = cv.rng
    for _ in range(26):
        x0, y0 = px + (rng.random() - 0.5) * pr * 1.6, py + (rng.random() - 0.5) * pr * 1.6
        a = rng.random() * 6.283
        L = pr * (0.15 + 0.25 * rng.random())
        crk = union(crk, line([(x0, y0), (x0 + L * math.cos(a) * 0.5 + (rng.random() - 0.5) * 0.02, y0 + L * math.sin(a) * 0.5), (x0 + L * math.cos(a), y0 + L * math.sin(a))], 0.0035, soft=0.8))
    fld = fld * (1 - 0.7 * crk[..., None])
    orb(cv, px, py, pr, fld, light=(sx - px, sy - py, 0.12), amb=0.0, gamma=0.75, tint='#ffc8a8')
    # the sub-probe flashing past
    bx, by = 0.42, 0.62
    streak = lines([((bx - 0.22, by + 0.09 + k_), (bx - 0.03, by + 0.01 + k_)) for k_ in (-0.012, 0.0, 0.012)], 0.0025, soft=1.5)
    cv.add('#ffd8c8', streak * hgrad('#000000', '#ffffff', bx - 0.22, bx - 0.03)[..., 0] * 0.4)
    pm = rot(rrect(bx - 0.04, by - 0.02, bx + 0.03, by + 0.02, 0.006), 22, bx, by)
    cv.shape(pm, '#c8a050', bevel=0.01, gloss=0.6, shadow=0, outline=0.6)
    bowl(cv, bx + 0.035, by - 0.03, 0.04, k=0.55, ang=-40, col='#ece6da', back='#7a7468', axis=(0.6, 0.4), lw=0.003)
    cv.add('#ff9a70', np.clip(pm - shift(pm, 0.004, 0.0), 0, 1) * 0.6)
    return fin(cv)


ICONS = {
    'hz_lunar_ark': hz_lunar_ark,
    'hz_starshade_flotilla': hz_starshade_flotilla,
    'hz_sailbeam_array': hz_sailbeam_array,
    'hz_project_daedalus': hz_project_daedalus,
    'hz_oort_relay_chain': hz_oort_relay_chain,
    'hz_solar_gravitational_lens': hz_solar_gravitational_lens,
    'hz_ao_heliopause': ev_heliopause,
    'hz_ao_pluto_downlink': ev_pluto_downlink,
    'hz_ao_census_of_worlds': ev_census_of_worlds,
    'hz_ao_argued_signature': ev_argued_signature,
    'hz_ao_childs_question': ev_childs_question,
    'hz_ao_proxima_flyby': ev_proxima_flyby,
    'hz_ao_carrier_wave': ev_carrier_wave,
    'hz_ao_heliosphere_shape': ev_heliosphere_shape,
    'hz_ao_bracewell_null': ev_bracewell_null,
    'hz_ao_seeds_returned': ev_seeds_returned,
    'hz_ao_alpha_cen_a': ev_alpha_cen_a,
    'hz_ao_voyager_overtaken': ev_voyager_overtaken,
    'hz_ao_comet_census': ev_comet_census,
    'hz_ao_another_earth': ev_another_earth,
    'hz_ao_barnard_flyby': ev_barnard_flyby,
}

if __name__ == '__main__':
    from sheet import run
    run('icons_r6_outbound', 'r6_outbound', procs=6)
