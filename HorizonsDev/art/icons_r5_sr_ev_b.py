"""Horizons round 5 "Epics" - event pictures (256 px, `event` mode) for the last seven WORLD RACES of batch SR:
the Orteig Prize, the pole beneath the ice, the summit of the world, the chess machine, footprints on an asteroid,
the seas of Titan and the Oort cloud.  For each race one picture for the start and one (`_done`) for the arrival.

Every race has its own light and palette: misty dawn / searchlit night (Orteig), low polar sun / green gloom under
the pack ice (North Pole), crisp cobalt noon / indigo stratosphere (Everest), warm valve glow / one hard spotlight
(chess machine), hard white sunlight / sunrise on a tiny world (asteroid), orange haze over black methane (Titan),
cold blue drive flame / starlight on a comet (Oort cloud).

Render:  PAINT_MODE=event python build_art.py render <ids>
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
from icons_r2_ev import rects, lines, ells, polys, hmask, vmask, rmask, rim, bez, ribbon, sag, sparkles, fig, head, person, sitter

ICONS = {}


def reg(f):
    ICONS[f.__name__] = f
    return f


# ============================================================== geometry helpers
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def cr(pts, n=6, closed=False):
    """Catmull-Rom spline through the points."""
    P = list(pts)
    if len(P) < 3:
        return P
    P = ([P[-1]] + P + [P[0], P[1]]) if closed else ([P[0]] + P + [P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed:
        out.append(P[-2])
    return out


def spoly(pts, n=6, soft=0.6):
    return poly(cr(pts, n, True), soft)


def sline(pts, w, n=6, soft=0.6):
    return line(cr(pts, n) if len(pts) > 2 else list(pts), w, soft)


def dist(x, y):
    return np.sqrt((XN - x) ** 2 + (YN - y) ** 2)


def edge_of(m, w=0.004):
    return np.clip(np.clip(blur(m, w) * 2.6, 0, 1) - m, 0, 1)


def outl(cv, m, a=0.5, w=0.004):
    cv.over((0.02, 0.02, 0.03), edge_of(m, w) * a)


def shp(cv, m, col, bv=0.006, gloss=0.2, sh=0.2, ol=0.5, ow=0.005, depth=1.0):
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gloss, shadow=sh, outline=ol, ow=ow)


def rotp(p, c, deg):
    """Rotate point p about c by deg degrees CLOCKWISE on screen."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * ca - dy * sa, c[1] + dx * sa + dy * ca)


def blob(cx, cy, rx, ry, rng, n=14, jit=0.18, ang=0.0, soft=0.6):
    """Irregular rounded blob (rock, floe, nucleus): perturbed ellipse, rotated ang degrees clockwise."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1 + (rng.random() - 0.5) * 2 * jit
        pts.append(rotp((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)), (cx, cy), ang))
    return spoly(pts, 5, soft)


# ============================================================== light helpers
def glare(cv, x, y, r, col='#fff4d8', halo=0.3, a=0.9, spikes=0, slen=0.2, sw=0.004, core='#ffffff'):
    """A bright light source: soft halo, white core, optional diffraction spikes."""
    d = dist(x, y)
    cv.add(col, np.clip(1 - d / halo, 0, 1) ** 2.5 * a * 0.8)
    if spikes:
        sm = Z()
        for k in range(spikes):
            ang = math.pi * k / spikes + 0.2
            dx, dy = math.cos(ang) * slen, math.sin(ang) * slen
            sm = union(sm, line([(x - dx, y - dy), (x + dx, y + dy)], sw, soft=1.5))
        cv.add(col, sm * np.clip(1 - d / slen, 0, 1) ** 1.6 * a)
    cv.add(core, ell(x, y, r, soft=1.5))


def cone(apex, ang, half, length, soft=1.0):
    a0, a1 = math.radians(ang - half), math.radians(ang + half)
    return poly([apex, (apex[0] + length * math.cos(a0), apex[1] + length * math.sin(a0)),
                 (apex[0] + length * math.cos(a1), apex[1] + length * math.sin(a1))], soft)


def light_beam(cv, apex, ang, half, length, col, a=0.5, fade=1.2, bl=0.01, core=0.0):
    """Additive cone of light from apex toward ang (degrees clockwise from +x), fading with distance."""
    m = blur(cone(apex, ang, half, length), bl)
    f = np.clip(1 - dist(apex[0], apex[1]) / length, 0, 1) ** fade
    cv.add(col, m * f * a)
    if core:
        m2 = blur(cone(apex, ang, half * 0.35, length), bl * 0.6)
        cv.add('#ffffff', m2 * f * core)
    return m


def rock_body(cv, m, col, L, rng, amb=0.04, dome=1.0, bump=0.08, bscale=9, craters=(), boulders=(), albedo=0.25,
              ascale=6, spec=0.0, ol=0.5, tint=None):
    """Shade mask m as a lumpy lit body (asteroid, comet, ground): a height field from the distance to the edge plus
    noise bumps, craters (x, y, r, depth) and boulders (x, y, r); lambert light from direction L = (x, y, z),
    screen axes, z toward the viewer.  tint: optional HxWx3 albedo colour field instead of the flat col."""
    inside = m > 0.5
    d = ndi.distance_transform_edt(inside).astype(np.float32)
    dm = max(float(d.max()), 1.0)
    t = d / dm
    h = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * dm * dome
    if bump:
        h = h + (noise(rng, bscale, 4) - 0.5) * bump * dm * 2 * np.clip(t * 4, 0, 1)
    for (x, y, r, dep) in craters:
        q = dist(x, y) / r
        bowl = np.clip(1 - q * q, 0, 1)
        rimm = np.exp(-((q - 1.0) / 0.22) ** 2)
        h = h - dep * r * U * bowl + 0.35 * dep * r * U * rimm
    for (x, y, r) in boulders:
        q = dist(x, y) / r
        h = h + r * U * 0.9 * np.sqrt(np.clip(1 - q * q, 0, 1))
    h = ndi.gaussian_filter(h, 1.0)
    gy, gx = np.gradient(h)
    nx, ny = -gx, -gy
    nn = np.sqrt(nx * nx + ny * ny + 1.0)
    lx, ly, lz = L
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lam = np.clip((nx * lx + ny * ly + lz) / ln / nn, 0, 1)
    alb = 1 - albedo / 2 + albedo * noise(rng, ascale, 3)
    base = tint if tint is not None else full3(col)
    c = base * (alb * (amb + (1 - amb) * lam))[..., None]
    if spec:
        c = c + (lam ** 12 * spec)[..., None]
    if ol:
        outl(cv, m, ol)
    cv.over(np.clip(c, 0, 1), m)
    return lam


def reflect(cv, axis, y0, y1, k=0.5, x0=None, x1=None, ripple=0.0, rng=None, tint=None):
    """Mirror the picture above `axis` into the rows y0..y1 below it (calm liquid), darkened by k (0..1 kept)."""
    a = int(round(axis * (U - 1)))
    r0, r1 = max(a, int(y0 * (U - 1))), min(H - 1, int(y1 * (U - 1)))
    img = cv.img.copy()
    for r_ in range(r0, r1 + 1):
        src = 2 * a - r_
        if src < 0:
            break
        row = img[src]
        if ripple and rng is not None:
            sh_ = int(round(ripple * U * math.sin(r_ * 0.9 + rng.random() * 0.5)))
            row = np.roll(row, sh_, axis=0)
        val = row * k
        if tint is not None:
            val = val + C(tint) * (1 - k) * 0.15
        if x0 is not None:
            c0, c1 = int(max(0, _P.X0 + x0 * U)), int(min(W, _P.X0 + x1 * U))
            cv.img[r_, c0:c1] = val[c0:c1]
        else:
            cv.img[r_] = val


# ============================================================== machines and people
def plane34(cv, cx, cy, s, f=1, col='#c9ced6', prop_ang=25.0, lit=None, ground=None, glass='#2a3440'):
    """The race plane, a silver single-engine low-wing monoplane, seen from the front-left (f=1; f=-1 mirrors): round
    cowling and propeller toward the viewer, the long wing spanning the picture (near tip big and low, far tip small
    and high), the fuselage tapering back to a tall fin.  (cx, cy) = centre of the cowling, s = scale (span ~0.9 s).
    ground = y of the ground under the wheels (soft shadow).  Returns the union mask."""
    def P(u, v):
        return (cx + f * u * s, cy + v * s)

    dk = darken(col, 0.28)
    allm = []
    if ground is not None:
        cv.mul(blur(ell(cx - f * 0.05 * s, ground, 0.46 * s, 0.03 * s), 0.02), 0.45)
    # tail: stabiliser plank and fin
    stab = sline([P(-0.37, -0.03), P(-0.13, -0.048)], 0.02 * s)
    shp(cv, stab, col, bv=0.004, gloss=0.4, sh=0.1, ol=0.55)
    fin_ = spoly([P(-0.19, -0.05), P(-0.215, -0.185), P(-0.245, -0.205), P(-0.27, -0.19), P(-0.268, -0.04)], 3)
    shp(cv, fin_, col, bv=0.008, gloss=0.4, sh=0.15, ol=0.55)
    allm += [stab, fin_]
    # landing gear, below the wing
    for (u, v, r) in ((-0.15, 0.275, 0.048), (0.11, 0.235, 0.04)):
        legs = lines([(P(u - 0.035, 0.12), P(u, v)), (P(u + 0.05, 0.10), P(u, v))], 0.011 * s)
        shp(cv, legs, dk, bv=0.003, gloss=0.3, sh=0.1, ol=0.5, ow=0.004)
        wx, wy = P(u, v)
        shp(cv, ell(wx, wy, r * s * 0.55, r * s), '#22201e', bv=r * s * 0.3, gloss=0.25, sh=0.15, ol=0.55, ow=0.005)
        shp(cv, ell(wx + f * r * s * 0.12, wy, r * s * 0.2, r * s * 0.38), '#9aa0a8', bv=0.004, gloss=0.5, sh=0, ol=0.3)
        allm.append(legs)
    # the wing: top surface seen from a little above, leading edge (toward us) below
    TEn, TEf = P(-0.465, 0.128), P(0.37, 0.046)
    LEn, LEf = P(-0.485, 0.195), P(0.385, 0.074)
    wing = poly([TEn, TEf, P(0.40, 0.058), LEf, LEn, P(-0.505, 0.16)], soft=1.0)
    wing = blur(wing, 0.002)
    wg = hgrad(lighten(col, 0.10), darken(col, 0.04), cx - 0.5 * s, cx + 0.4 * s) if f > 0 else hgrad(darken(col, 0.04), lighten(col, 0.10), cx - 0.4 * s, cx + 0.5 * s)
    cv.shape(wing, wg, bevel=0.012, depth=1.0, gloss=0.45, shadow=0.35, outline=0.55, ow=0.006)
    cv.mul(line([LEn, LEf], 0.010 * s / 0.9, soft=1.2) * wing, 0.28)
    for k in (-0.30, 0.22):
        a_ = P(k, 0.128 + (0.046 - 0.128) * (k + 0.465) / 0.835)
        b_ = P(k + 0.005, 0.195 + (0.074 - 0.195) * (k + 0.485) / 0.87)
        cv.mul(line([a_, b_], 0.0025) * wing, 0.3)
    allm.append(wing)
    # fuselage tapering back to the tail
    fus = spoly([P(-0.02, -0.088), P(-0.12, -0.094), P(-0.21, -0.075), P(-0.27, -0.052), P(-0.255, -0.022), P(-0.14, 0.03),
                 P(-0.04, 0.08)], 4)
    cv.shape(fus, col, bevel=0.022 * s / 0.9, depth=1.3, gloss=0.55, shadow=0.3, outline=0.55, ow=0.006)
    win = spoly([P(-0.07, -0.072), P(-0.135, -0.075), P(-0.14, -0.045), P(-0.075, -0.04)], 3)
    shp(cv, win, glass, bv=0.003, gloss=0.6, sh=0, ol=0.5, ow=0.003)
    cv.mul(line([P(-0.17, -0.08), P(-0.16, 0.01)], 0.0025) * fus, 0.35)
    allm.append(fus)
    # round engine cowling, propeller and spinner
    ox, oy = P(0.0, 0.0)
    cowl = ell(ox, oy, 0.082 * s, 0.088 * s)
    cv.shape(cowl, lighten(col, 0.05), bevel=0.03 * s, depth=1.4, gloss=0.6, shadow=0.25, outline=0.6, ow=0.006)
    shp(cv, ell(ox + f * 0.012 * s, oy, 0.052 * s, 0.058 * s), '#2c2a2a', bv=0.01 * s, gloss=0.2, sh=0, ol=0.4, depth=-1.0)
    blade = union(rot(ell(ox, oy - 0.10 * s, 0.016 * s, 0.10 * s), -f * prop_ang, ox, oy),
                  rot(ell(ox, oy + 0.10 * s, 0.016 * s, 0.10 * s), -f * prop_ang, ox, oy))
    shp(cv, blade, '#3a302a', bv=0.004, gloss=0.4, sh=0.2, ol=0.55, ow=0.004)
    sp = ell(ox + f * 0.008 * s, oy, 0.026 * s)
    shp(cv, sp, lighten(col, 0.15), bv=0.012 * s, gloss=0.8, sh=0, ol=0.5, ow=0.004)
    allm += [cowl, blade]
    allm = union(*allm)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.007)
    return allm


def fuel_truck(cv, x, base, s, d=1, body='#4f5a50', tank='#7c4636'):
    """A 1920s fuel lorry, cab toward d.  x = middle, s = length."""
    def X(u):
        return x + d * u * s
    shp(cv, rect(min(X(-0.5), X(0.5)), base - 0.16 * s, max(X(-0.5), X(0.5)), base - 0.09 * s), '#1e1e20', bv=0.004, sh=0.2)
    tk = rrect(min(X(-0.48), X(0.12)), base - 0.40 * s, max(X(-0.48), X(0.12)), base - 0.15 * s, 0.11 * s)
    cv.shape(tk, tank, bevel=0.03 * s / 0.2, depth=1.3, gloss=0.4, shadow=0.25, outline=0.5, ow=0.005)
    shp(cv, rect(min(X(-0.2), X(-0.12)), base - 0.45 * s, max(X(-0.2), X(-0.12)), base - 0.39 * s), darken(tank, 0.3), bv=0.003, sh=0)
    cab = poly([(X(0.14), base - 0.12 * s), (X(0.14), base - 0.50 * s), (X(0.31), base - 0.50 * s), (X(0.34), base - 0.30 * s),
                (X(0.50), base - 0.27 * s), (X(0.50), base - 0.12 * s)])
    cv.shape(cab, body, bevel=0.012, gloss=0.3, shadow=0.25, outline=0.5, ow=0.005)
    shp(cv, rect(min(X(0.17), X(0.29)), base - 0.46 * s, max(X(0.17), X(0.29)), base - 0.33 * s), '#9aa6ae', bv=0.003, gloss=0.6, sh=0)
    for u in (-0.30, 0.36):
        shp(cv, ell(X(u), base - 0.075 * s, 0.075 * s), '#1a1818', bv=0.01, gloss=0.2, sh=0.2, ol=0.55)
        shp(cv, ell(X(u), base - 0.075 * s, 0.03 * s), '#8a8a86', bv=0.004, gloss=0.4, sh=0, ol=0.3)
    return union(tk, cab)


def leather_helmet(cv, hx, hy, hr, d=1, col='#5a3a24', goggle='#c8b070'):
    """Flying helmet: snug leather cap with ear flaps, goggles pushed up on the forehead."""
    cap = union(ell(hx - d * hr * 0.08, hy - hr * 0.22, hr * 1.12, hr * 0.98) * band(-1, hy + hr * 0.05),
                ell(hx - d * hr * 0.35, hy + hr * 0.35, hr * 0.42, hr * 0.62))
    shp(cv, cap, col, bv=hr * 0.35, gloss=0.4, sh=0, ol=0.5, ow=0.004)
    for k in (-0.2, 0.55):
        gx = hx + d * hr * k
        shp(cv, ell(gx, hy - hr * 0.62, hr * 0.36, hr * 0.3), goggle, bv=hr * 0.15, gloss=0.8, sh=0, ol=0.55, ow=0.003)
    shp(cv, line([(hx - d * hr * 0.9, hy - hr * 0.55), (hx + d * hr * 0.9, hy - hr * 0.68)], hr * 0.16), '#2a1c12', bv=0.002, sh=0, ol=0.3)


def pfig(cv, x, base, s, col, d=1, arm=0, arm2=0, stride=0.0, lean=0.0, slim=1.0, skin='#c8906a', hat=None, hatc='#2a2622',
         ol=0.5, sh=0.25, lit=None, face=True):
    """A clothed person (one colour) with a head; returns (mask, front hand, head (x, y, r))."""
    m, hand = fig(x, base, s, d, arm, arm2, stride=stride, lean=lean, slim=slim)
    cv.shape(m, col, bevel=max(0.003, s * 0.035), gloss=0.2, shadow=sh, outline=ol, ow=0.005)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.08
    if face:
        head(cv, hx, hy, hr, skin, d, hat, hatc)
    else:
        shp(cv, ell(hx, hy, hr * 1.02, hr * 1.06), hatc, bv=hr * 0.4, gloss=0.2, sh=0, ol=ol, ow=0.004)
    if lit is not None:
        rim(cv, union(m, ell(hx, hy, hr)), lit[0], lit[1], lit[2], lit[3], 0.005)
    return m, hand, (hx, hy, hr)


# ============================================================== 1. THE ORTEIG PRIZE - misty dawn at the hangar
@reg
def hz_sr_orteig_prize():
    cv = Canvas(5101)
    rng = cv.rng
    HZN = 0.565
    cv.fill(vgrad('#7a8494', '#ead8c6', 0.0, HZN))
    n = noise(rng, 4, 3)
    cv.over('#f2e6da', np.clip((n - 0.48) * 2.0, 0, 1) * 0.35 * vmask(0.0, HZN))
    # the sun, low and veiled by the mist, toward the ocean
    sx, sy = 0.87, 0.32
    cv.add('#ffcf98', np.clip(1 - dist(sx, sy) / 0.62, 0, 1) ** 2 * 0.8)
    cv.add('#fff4e0', ell(sx, sy, 0.05, soft=6.0) * 0.9)
    cv.over('#e8d8c8', band(0.30, 0.345) * 0.25 * smooth(0.5, 0.9, XN))
    # far tree line, greyed by the mist
    prof = HZN - 0.008 - noise(rng, 22, 2)[0, :] * 0.028
    tm = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.5)
    cv.over('#a49c9a', tm * 0.85)
    # muddy field with puddles that hold the pale sky
    g = vgrad('#8a7c6c', '#3a3028', HZN, 1.0)
    g = g * (0.86 + 0.28 * noise(rng, 16, 3)[..., None])
    cv.over(np.clip(g, 0, 1), band(HZN, 1.05))
    pud = Z()
    for (x_, y_, rx_) in ((0.70, 0.80, 0.11), (0.88, 0.66, 0.06), (0.30, 0.86, 0.12), (0.62, 0.93, 0.09), (0.12, 0.74, 0.05)):
        pud = union(pud, blob(x_, y_, rx_, rx_ * 0.13, rng, n=9, jit=0.3))
    cv.over(vgrad('#c4b8ac', '#8e8278', 0.62, 0.95), pud * 0.55)
    cv.add('#ffe8c8', pud * np.clip(1 - np.abs(XN - sx) / 0.3, 0, 1) * 0.18)
    ruts = union(sline([(0.27, 0.612), (0.36, 0.67), (0.43, 0.75)], 0.008), sline([(0.36, 0.608), (0.52, 0.65), (0.65, 0.705)], 0.006))
    cv.mul(ruts, 0.28)
    # the hangar: barrel roof, corrugated walls, doors rolled open on a lamp-lit interior
    hb = 0.605
    fac = union(rect(-0.02, 0.30, 0.45, hb), ell(0.215, 0.33, 0.235, 0.15) * band(-1, 0.33))
    cv.shape(fac, vgrad('#6e747c', '#50565e', 0.18, hb), bevel=0.01, gloss=0.1, shadow=0.3, outline=0.5)
    corr = ndi.gaussian_filter((np.sin(XN * 2 * math.pi / 0.017) > 0.55).astype(np.float32), 1.0)
    cv.mul(corr * fac, 0.22)
    door = rect(0.055, 0.36, 0.385, hb)
    cv.over(vgrad('#3e3026', '#1a1410', 0.36, hb), door)
    cv.add('#ffc27a', np.clip(1 - dist(0.22, 0.42) / 0.24, 0, 1) ** 2 * door * 0.7)
    shp(cv, ell(0.22, 0.395, 0.022, 0.012) * band(-1, 0.398), '#2a2a2a', bv=0.004, sh=0, ol=0.4)
    cv.add('#fff0c0', ell(0.22, 0.402, 0.012, 0.006, soft=2.0))
    shp(cv, line([(0.22, 0.36), (0.22, 0.385)], 0.003), '#1a1a1a', bv=0, sh=0, ol=0)
    # a spare propeller on the back wall
    shp(cv, rot(ell(0.11, 0.47, 0.008, 0.06), -20, 0.11, 0.47), '#5a3c26', bv=0.003, gloss=0.4, sh=0.2, ol=0.5)
    shp(cv, rect(0.03, 0.335, 0.41, 0.362), '#4a4f56', bv=0.006, gloss=0.2, sh=0.25)
    shp(cv, arc(0.215, 0.33, 0.235, 0.15, 182, 358, 0.012), '#8a9098', bv=0.004, gloss=0.3, sh=0.1, ol=0.4)
    cv.over('#d8d0c8', fac * 0.28)
    # the fuel lorry, half lost in the mist
    tr = fuel_truck(cv, 0.925, 0.592, 0.155, d=1)
    cv.over('#d6ccc4', tr * 0.38)
    # the fuel hose arching from the lorry over to the filler on top of the fuselage
    hose = sline([(0.875, 0.512), (0.80, 0.40), (0.68, 0.335), (0.56, 0.345), (0.495, 0.385)], 0.008)
    shp(cv, hose, '#2a2624', bv=0.003, gloss=0.35, sh=0.15, ol=0.45, ow=0.003)
    # the mechanic pushing at the tail, in the hangar door
    pfig(cv, 0.262, 0.602, 0.13, '#7a8a9c', d=1, arm=(115, 125), arm2=(110, 120), lean=0.6, stride=0.25, hat='cap', hatc='#3a3530',
         lit=('#ffe8cc', 1.0, -0.3, 0.45))
    # a second mechanic pushing the far wing
    pfig(cv, 0.775, 0.605, 0.145, '#4a5868', d=-1, arm=(58, 70), arm2=(52, 72), lean=0.6, stride=0.2, hat='cap', hatc='#2c2c30',
         lit=('#ffe8cc', 1.0, -0.3, 0.45))
    # the pilot: leather jacket and flying helmet, standing behind the near wing tip, leaning over his map
    px, pb, ps = 0.20, 0.69, 0.24
    jm, hand, (hx, hy, hr) = pfig(cv, px, pb, ps, '#6a4428', d=1, arm=15, arm2=21, lean=0.9, skin='#e0b08a')
    cv.shape(rect(px - 0.04, pb - ps * 0.44, px + 0.04, pb - 0.004) * jm, '#33302e', bevel=0.004, gloss=0.1, shadow=0, outline=0)
    leather_helmet(cv, hx, hy, hr, d=1)
    shp(cv, poly([(hx - 0.026, hy + hr * 1.1), (hx + 0.014, hy + hr * 1.0), (hx + 0.024, hy + hr * 1.9), (hx - 0.012, hy + hr * 1.7)]),
        '#efe8dc', bv=0.003, gloss=0.3, sh=0, ol=0.4)
    rim(cv, jm, '#ffe8cc', 1.0, -0.3, 0.5, 0.005)
    # the plane, rolled out of the hangar toward us
    plane34(cv, 0.56, 0.47, 0.85, f=1, col='#c6ccd4', prop_ang=22, lit=('#fff0d8', 1.0, -0.4, 0.45), ground=0.735)
    shp(cv, ell(0.493, 0.392, 0.012, 0.006), '#3a3a3a', bv=0.002, sh=0, ol=0.4)
    # the map spread on the wing, under his hands
    mp = poly([(0.212, 0.584), (0.300, 0.574), (0.312, 0.612), (0.220, 0.623)])
    shp(cv, mp, '#efe4c4', bv=0.004, gloss=0.2, sh=0.3, ol=0.45)
    cv.mul(lines([((0.256, 0.578), (0.266, 0.618)), ((0.216, 0.603), (0.306, 0.593))], 0.0018) * mp, 0.35)
    cv.over('#5a86b0', ell(0.278, 0.60, 0.024, 0.01) * mp * 0.45)
    cv.mul(sline([(0.225, 0.61), (0.255, 0.598), (0.30, 0.588)], 0.003) * mp, 0.5)
    for (hx_, hy_) in ((0.272, 0.592), (0.236, 0.60)):
        shp(cv, ell(hx_, hy_, 0.0095), '#e0b08a', bv=0.004, gloss=0.2, sh=0.2, ol=0.5, ow=0.003)
    # mist lying low over the field
    cv.over('#e4dad0', band(0.50, 0.70) * smooth(0.50, 0.58, YN) * smooth(0.70, 0.60, YN) * 0.12)
    return fin(cv)


def hat_m(x, y, r, kind='bowler'):
    """Mask of a hat (crown + brim) centred on (x, y) = middle of the brim."""
    if kind == 'cap':
        return union(ell(x, y - r * 0.35, r * 0.9, r * 0.5) * band(-1, y), ell(x + r * 0.4, y, r * 0.75, r * 0.18))
    return union(ell(x, y - r * 0.45, r * 0.72, r * 0.62) * band(-1, y - r * 0.05), ell(x, y, r * 1.15, r * 0.2))


def crowd_row(cv, xs, base, s, cols, rng, arms=(130, 175), stride=0.0, lit=None, hats=0.6, jit=0.02, d=None, sh=0.15,
              skin=('#3a2c26', '#4a3a30', '#2e2420'), hatc=('#14141a', '#2a221c', '#3a3a40')):
    """A row of people seen in the dark (backs to us when d is None): bodies in a few union passes, heads, hats on
    heads or waved in raised hands."""
    groups, heads, hatms = {}, [], {}
    for i, x in enumerate(xs):
        x = x + (rng.random() - 0.5) * jit
        b = base + (rng.random() - 0.5) * s * 0.08
        dd = d if d is not None else (1 if rng.random() < 0.5 else -1)
        a1 = arms[0] + (arms[1] - arms[0]) * rng.random()
        a2 = arms[0] + (arms[1] - arms[0]) * rng.random() if rng.random() < 0.5 else 15 + 25 * rng.random()
        ss = s * (0.9 + 0.2 * rng.random())
        m, hand = fig(x, b, ss, dd, a1, a2, stride=stride * (0.5 + rng.random()), lean=0.1)
        c = cols[i % len(cols)]
        groups[c] = union(groups[c], m) if c in groups else m
        hr = ss * 0.08
        hx, hy = x + dd * 0.1 * ss * 0.2, b - ss * 0.9
        heads.append((hx, hy, hr * 1.02, hr * 1.06))
        hc = hatc[int(rng.integers(0, len(hatc)))]
        if rng.random() < hats:
            if a1 > 120 and rng.random() < 0.7:
                hm = hat_m(hand[0], hand[1] - hr * 0.2, hr * 1.1, 'bowler' if rng.random() < 0.6 else 'cap')
            else:
                hm = hat_m(hx, hy - hr * 0.35, hr * 1.05, 'bowler' if rng.random() < 0.5 else 'cap')
            hatms[hc] = union(hatms[hc], hm) if hc in hatms else hm
    allm = Z()
    for c, m in groups.items():
        cv.shape(m, c, bevel=max(0.003, s * 0.03), gloss=0.15, shadow=sh, outline=0.5, ow=0.005)
        allm = union(allm, m)
    hm_ = ells(heads)
    cv.shape(hm_, skin[0], bevel=s * 0.03, gloss=0.2, shadow=0, outline=0.45, ow=0.004)
    allm = union(allm, hm_)
    for c, m in hatms.items():
        cv.shape(m, c, bevel=s * 0.02, gloss=0.3, shadow=0, outline=0.45, ow=0.004)
        allm = union(allm, m)
    if lit is not None:
        for (col, lx, ly, a) in lit:
            rim(cv, allm, col, lx, ly, a, max(0.003, s * 0.03))
    return allm


# ============================================================== 2. THE ORTEIG PRIZE - the landing at night
@reg
def hz_sr_orteig_prize_done():
    cv = Canvas(5102)
    rng = cv.rng
    HZN = 0.60
    cv.fill(vgrad('#03050c', '#18213a', 0.0, HZN))
    K.stars(cv, 22, region=lambda x, y: y < 0.42)
    # the glow of the great city on the horizon
    cv.add('#ff9a48', np.exp(-((YN - HZN) / 0.07) ** 2) * 0.42)
    rs, x = [], 0.0
    while x < 1.0:
        w = 0.012 + 0.03 * rng.random()
        h = 0.008 + 0.045 * rng.random() ** 2
        rs.append((x, HZN - h, x + w, HZN + 0.01))
        x += w + 0.003
    sk = rects(rs)
    cv.over('#0a0c15', sk)
    es = [(rng.random(), HZN - 0.004 - rng.random() * 0.04, 0.0017, 0.0017) for _ in range(220)]
    cv.add('#ffc870', ells(es, soft=0.8) * sk)
    # crossing searchlight beams
    for (ax, ay, ang, a) in ((0.06, 0.63, -50, 0.30), (0.30, 0.62, -70, 0.24), (0.72, 0.62, -112, 0.26), (0.96, 0.63, -135, 0.30),
                             (0.50, 0.615, -94, 0.14)):
        light_beam(cv, (ax, ay), ang, 2.0, 1.15, '#cfe0ff', a=a, fade=0.7, bl=0.006)
        glare(cv, ax, ay, 0.006, '#e8f0ff', halo=0.05, a=0.8)
    # the dark field and the pool of light where the plane stops
    cv.over(vgrad('#121a16', '#040605', HZN, 1.0), band(HZN, 1.05))
    cv.add('#a8bcd8', blur(ell(0.50, 0.68, 0.32, 0.05), 0.03) * 0.4)
    # far crowd streaming in from both sides
    hair = ('#1c1612',)
    for side in (-1, 1):
        xs = [0.5 + side * (0.26 + 0.22 * rng.random()) for _ in range(9)]
        crowd_row(cv, xs, 0.655, 0.055, ('#10141c', '#181a22', '#141018'), rng, arms=(100, 170), stride=0.3,
                  lit=[('#b8ccf0', -side, -0.4, 0.6)], d=-side, hats=0.5, sh=0, skin=hair)
    # the plane rolling to a stop, silver in the crossing beams
    plane34(cv, 0.50, 0.53, 0.52, f=-1, col='#cdd2da', prop_ang=35, lit=('#eef4ff', 0.0, -1.0, 0.75), ground=0.70)
    # running people in the middle distance
    xs = [0.10, 0.20, 0.30, 0.70, 0.81, 0.91]
    crowd_row(cv, xs, 0.77, 0.12, ('#1a1e28', '#241c22', '#1c2420', '#2a2622'), rng, arms=(120, 175), stride=0.35,
              lit=[('#b8ccf0', 0.0, -1.0, 0.55)], hats=0.8, jit=0.03, skin=hair)
    # the front of the crowd, backs to us, hats waving in the air
    xs = [0.04, 0.17, 0.31, 0.45, 0.58, 0.72, 0.86, 0.98]
    crowd_row(cv, xs, 1.15, 0.36, ('#161a22', '#1e1a1e', '#181e1c', '#22201e'), rng, arms=(135, 178), lit=[('#c8d8f8', 0.0, -1.0, 0.6)],
              hats=0.95, jit=0.03, sh=0.3, skin=('#241a14',))
    return fin(cv)


def submarine(cv, x0, x1, y, h, d=-1, col='#2c3238', sail_at=0.30, sail_h=1.55, waterline=None, lit=None, bevel=0.02):
    """Long 1950s submarine in profile: blunt rounded bow, long tapering stern, a tall streamlined sail with fairwater
    planes, rudder and stern planes.  Hull from x0 to x1 on axis y, height h, bow toward d (-1: bow at x0).
    waterline: hide everything below it (a boat lying on the surface).  Returns (hull mask, sail mask)."""
    bx, ex = (x0, x1) if d < 0 else (x1, x0)

    def X(t):
        return bx + (ex - bx) * t

    top = [(0.0, 0.0), (0.012, -0.36), (0.05, -0.49), (0.12, -0.5), (0.66, -0.5), (0.82, -0.40), (0.94, -0.2), (1.0, -0.07)]
    bot = [(1.0, 0.07), (0.94, 0.2), (0.82, 0.40), (0.66, 0.5), (0.12, 0.5), (0.05, 0.49), (0.012, 0.36)]
    hull = spoly([(X(t), y + v * h) for (t, v) in top + bot], 4)
    cut = smooth(waterline + 0.004, waterline - 0.004, YN) if waterline is not None else 1.0
    # rudder and stern planes
    rud = poly([(X(0.93), y - 0.1 * h), (X(0.985), y - 0.62 * h), (X(1.01), y - 0.62 * h), (X(1.0), y + 0.62 * h), (X(0.975), y + 0.62 * h), (X(0.93), y + 0.1 * h)])
    shp(cv, rud * cut, darken(col, 0.15), bv=0.004, gloss=0.2, sh=0.15, ol=0.55)
    # sail with fairwater planes
    s0, s1 = sail_at, sail_at + 0.11
    st = y - 0.5 * h
    sail = spoly([(X(s0), st + 0.01), (X(s0 + 0.004), st - sail_h * h * 0.85), (X(s0 + 0.02), st - sail_h * h), (X(s1 - 0.015), st - sail_h * h),
                  (X(s1), st - sail_h * h * 0.8), (X(s1 + 0.03), st + 0.01)], 3)
    cv.shape(sail * cut, col, bevel=bevel * 0.7, depth=1.2, gloss=0.35, shadow=0.25, outline=0.55, ow=0.005)
    cv.shape(hull * cut, col, bevel=bevel, depth=1.3, gloss=0.35, shadow=0.3, outline=0.55, ow=0.006)
    fwp = poly([(X(s0 - 0.03), st - sail_h * h * 0.58), (X(s0 + 0.035), st - sail_h * h * 0.66), (X(s0 + 0.07), st - sail_h * h * 0.66),
                (X(s0 + 0.07), st - sail_h * h * 0.56)])
    shp(cv, fwp * cut, darken(col, 0.1), bv=0.003, gloss=0.3, sh=0.1, ol=0.5)
    sp = poly([(X(0.95), y - 0.06 * h), (X(0.90), y - 0.02 * h), (X(1.02), y + 0.02 * h), (X(1.02), y - 0.04 * h)])
    shp(cv, sp * cut, darken(col, 0.1), bv=0.003, gloss=0.3, sh=0.1, ol=0.5)
    if lit is not None:
        rim(cv, union(hull, sail) * cut, lit[0], lit[1], lit[2], lit[3], 0.006)
    return hull * cut, sail * cut


def floe(cv, cx, cy, rx, ry, rng, top='#eef4f8', side='#7fa4c0', th=0.012, ang=0.0, shade=None):
    """A flat ice floe on the water: white top, a blue-shadowed edge below."""
    m = blob(cx, cy, rx, ry, rng, n=11, jit=0.25, ang=ang)
    cv.mul(blur(shift(m, 0.004, th * 1.4), 0.006), 0.35)
    shp(cv, shift(m, 0, th), side, bv=0.004, gloss=0.2, sh=0, ol=0.35, ow=0.003)
    cv.shape(m, vgrad(lighten(top, 0.3), top, cy - ry, cy + ry), bevel=min(rx, ry) * 0.25, gloss=0.3, shadow=0, outline=0.3, ow=0.003)
    if shade is not None:
        cv.over(shade[0], m * shade[1])
    return m


def crate(cv, x, y, w, h, col='#9a7448', snow=False):
    m = rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    shp(cv, m, col, bv=0.004, gloss=0.2, sh=0.25, ol=0.55)
    cv.mul(lines([((x - w / 2, y - h / 2), (x + w / 2, y + h / 2)), ((x - w / 2, y + h / 2), (x + w / 2, y - h / 2))], max(0.002, w * 0.08)) * m, 0.3)
    cv.mul(m * sub(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), rect(x - w * 0.4, y - h * 0.38, x + w * 0.4, y + h * 0.38)), 0.25)
    if snow:
        shp(cv, ell(x, y - h / 2, w * 0.52, h * 0.16) * band(-1, y - h / 2 + h * 0.06), '#f4f8fc', bv=0.003, gloss=0.3, sh=0, ol=0.3)
    return m


def carry(cv, x, base, s, col, d, hood, skin='#d8a888', lit=None, stride=0.0, ruff=True, crate_w=0.40):
    """A crew member in a hooded parka carrying a crate in front of the chest, facing d."""
    m, hand, (hx, hy, hr) = pfig(cv, x, base, s, col, d=d, arm=(38, 100), arm2=(30, 105), stride=stride, hat='hood', hatc=hood,
                                 skin=skin, lit=lit)
    if ruff:
        cv.over('#ece4d6', ring(hx + d * hr * 0.25, hy + hr * 0.12, hr * 0.72, hr * 0.82, hr * 0.3) * 0.9)
    crate(cv, hand[0] + d * s * 0.06, hand[1] - s * 0.02, s * crate_w, s * crate_w * 0.68, snow=True)
    return m


# ============================================================== 3. THE POLE BENEATH THE ICE - fitting out at the pier
@reg
def hz_sr_north_pole():
    cv = Canvas(5103)
    rng = cv.rng
    HZN = 0.43
    cv.fill(vgrad('#7ea6c8', '#ece2d4', 0.0, HZN))
    n = noise(rng, 3, 3)
    cv.over('#f6efe6', np.clip((n - 0.5) * 2.2, 0, 1) * 0.3 * vmask(0.05, HZN))
    # the low polar sun
    sx, sy = 0.17, 0.37
    glare(cv, sx, sy, 0.03, '#fff0c0', halo=0.45, a=0.8)
    cv.add('#fffbe8', ell(sx, sy, 0.033, soft=3.0))
    # far snowy mountains across the fjord
    for (ax, ay, w) in ((0.42, 0.335, 0.13), (0.64, 0.35, 0.19), (0.90, 0.325, 0.15), (0.03, 0.375, 0.09)):
        peak(cv, ax, ay, ax - w, ax + w, HZN + 0.01, rng, rock='#8a98ac', snowline=0.9, ridge=0.3, jag=0.006, haze=('#e8e8ec', 0.35), streak=0.8)
    # dark arctic water with the sun's glitter path
    cv.over(vgrad('#3c556a', '#101a24', HZN, 1.0), band(HZN, 1.05))
    gl = Z()
    for _ in range(60):
        yy = HZN + 0.004 + 0.32 * rng.random() ** 1.6
        xx = sx + (rng.random() - 0.5) * (0.04 + 0.35 * (yy - HZN))
        ww = 0.008 + 0.03 * (yy - HZN)
        gl = union(gl, rect(xx - ww, yy, xx + ww, yy + 0.002 + 0.004 * (yy - HZN)))
    cv.add('#fff4d0', blur(gl, 0.0015) * 0.8)
    for (x, y, rx) in ((0.06, 0.445, 0.05), (0.33, 0.45, 0.06), (0.70, 0.455, 0.04), (0.92, 0.46, 0.06), (0.50, 0.47, 0.035)):
        floe(cv, x, y, rx, rx * 0.12, rng, th=0.004, shade=('#c8d4e0', 0.25))
    # the submarine lying at the pier: long dark hull, tall sail dusted with frost
    hull, sail = submarine(cv, 0.08, 1.18, 0.635, 0.15, d=-1, col='#2a3138', sail_at=0.40, sail_h=1.45, waterline=0.606,
                           lit=('#ffe8c0', -1.0, -0.3, 0.65), bevel=0.03)
    frost = np.clip((noise(rng, 60, 2) - 0.42) * 3, 0, 1)
    cv.over('#f2f6fa', sail * smooth(0.42, 0.36, YN) * frost * 0.8)
    cv.over('#f2f6fa', sail * hmask(0.535, 0.52) * frost * 0.6)
    cv.over('#f4f8fc', sail * smooth(0.36, 0.348, YN) * 0.9)
    cv.over('#eef4f8', hull * smooth(0.572, 0.562, YN) * (0.5 + 0.5 * frost))
    cv.over('#dfe8f0', band(0.601, 0.609) * smooth(0.08, 0.11, XN) * 0.7)
    cv.mul(blur(band(0.609, 0.64), 0.006) * smooth(0.08, 0.11, XN), 0.35)
    # floes drifting between the boat and the pier
    for (x, y, rx) in ((0.24, 0.672, 0.07), (0.66, 0.70, 0.06), (0.93, 0.665, 0.05), (0.47, 0.735, 0.05)):
        floe(cv, x, y, rx, rx * 0.15, rng, th=0.007)
    # the snowy pier in the foreground
    deck = poly([(-0.05, 0.785), (1.05, 0.778), (1.05, 1.05), (-0.05, 1.05)])
    cv.shape(deck, vgrad('#e4ecf4', '#b8c8da', 0.78, 1.0), bevel=0.0, gloss=0.0, shadow=0.35, outline=0.55)
    pl = lines([((-0.05, y_), (1.05, y_ - 0.004)) for y_ in (0.80, 0.818, 0.84, 0.866, 0.898, 0.937, 0.985)], 0.003)
    cv.mul(pl * deck * np.clip((noise(rng, 12, 2) - 0.48) * 3, 0, 1), 0.4)
    cv.shape(poly([(-0.05, 0.778), (1.05, 0.771), (1.05, 0.786), (-0.05, 0.793)]), '#5c4c3e', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.5)
    cv.over('#f2f6fa', poly([(-0.05, 0.775), (1.05, 0.768), (1.05, 0.776), (-0.05, 0.783)]) * 0.95)
    for bx_ in (0.09, 0.91):
        shp(cv, union(rect(bx_ - 0.016, 0.745, bx_ + 0.016, 0.785), ell(bx_, 0.745, 0.022, 0.009)), '#24282c', bv=0.007, gloss=0.4, sh=0.3, ol=0.55)
        cv.over('#f4f8fc', ell(bx_, 0.742, 0.02, 0.007) * 0.9)
    shp(cv, sline(sag(0.09, 0.745, 0.19, 0.572, 0.035), 0.0035), '#c8b890', bv=0.002, gloss=0.3, sh=0.1, ol=0.4, ow=0.003)
    # gangway up to the deck
    gw = poly([(0.33, 0.785), (0.43, 0.785), (0.415, 0.568), (0.372, 0.568)])
    shp(cv, gw, '#6a5644', bv=0.004, gloss=0.2, sh=0.35, ol=0.5)
    cv.mul(lines([((0.33 + 0.0425 * t * 0.5, 0.785 - 0.217 * t), (0.43 - 0.015 * t, 0.785 - 0.217 * t)) for t in np.linspace(0.08, 0.95, 9)], 0.002) * gw, 0.35)
    shp(cv, lines([((0.327, 0.75), (0.369, 0.545)), ((0.433, 0.75), (0.418, 0.545))], 0.003), '#3a3a3a', bv=0.001, sh=0, ol=0.3)
    # the crew carrying the stores aboard, long shadows away from the low sun
    lit = ('#ffe8c0', -1.0, -0.3, 0.55)
    for (x, b, s) in ((0.62, 0.92, 0.20), (0.20, 0.965, 0.22)):
        cv.mul(blur(poly([(x - s * 0.12, b), (x + s * 0.12, b), (x + s * 1.7, b + s * 0.10), (x + s * 1.4, b + s * 0.14)]), 0.008), 0.3)
    pfig(cv, 0.44, 0.568, 0.085, '#3a4656', d=-1, arm=(70, 95), arm2=(65, 100), hat='hood', hatc='#2e3a48', skin='#d8a888', lit=lit)
    carry(cv, 0.392, 0.69, 0.11, '#5a6a7c', 1, '#4a5a6c', lit=lit, ruff=False)
    carry(cv, 0.62, 0.92, 0.20, '#7a5a3c', -1, '#6a4c32', skin='#c8906a', lit=lit, stride=0.22)
    _, h3, (hx3, hy3, hr3) = pfig(cv, 0.20, 0.965, 0.22, '#a8412e', d=1, arm=(35, 45), arm2=(28, 48), lean=0.7, hat='hood', hatc='#8a3424',
                                  skin='#e0b090', lit=lit)
    cv.over('#efe6d6', ring(hx3 + hr3 * 0.25, hy3 + hr3 * 0.12, hr3 * 0.72, hr3 * 0.82, hr3 * 0.3) * 0.9)
    crate(cv, h3[0] + 0.035, h3[1] + 0.012, 0.085, 0.058, snow=True)
    # stacks of crates waiting on the pier
    for (cx_, cy_, w_) in ((0.06, 0.90, 0.09), (0.06, 0.835, 0.08), (0.86, 0.86, 0.085), (0.95, 0.875, 0.08), (0.90, 0.80, 0.075)):
        crate(cv, cx_, cy_, w_, w_ * 0.7, snow=True)
    sparkles(cv, 40, 0.08, 0.08, 0.92, 0.62, '#ffffff', 0.0012, 0.0035, 0.7, glow=0.3)
    return fin(cv)


# ============================================================== 4. THE POLE BENEATH THE ICE - under the pack ice
@reg
def hz_sr_north_pole_done():
    cv = Canvas(5104)
    rng = cv.rng
    cv.fill(vgrad('#2a8890', '#03121a', 0.15, 1.0))
    cv.add('#3aa0a0', np.clip(1 - dist(0.5, 0.15) / 0.8, 0, 1) ** 2 * 0.25)
    # the underside of the pack ice: a rough ceiling, pressure-ridge keels hanging down, two open leads
    xs = XN[0, :]
    prof = 0.15 + (noise(rng, 14, 3)[0, :] - 0.5) * 0.05
    for (c, A, w) in ((0.12, 0.13, 0.16), (0.55, 0.19, 0.20), (0.90, 0.12, 0.13), (0.40, 0.05, 0.07)):
        prof = prof + A * np.clip(1 - ((xs - c) / w) ** 2, 0, 1) ** 0.9
    prof = prof + (noise(rng, 40, 2)[0, :] - 0.5) * 0.03 * np.clip((prof - 0.14) * 8, 0, 1)
    leads = ((0.30, 0.014), (0.735, 0.011))
    for (c, w) in leads:
        prof = np.where(np.abs(xs - c) < w, 0.0, prof)
    ice = ndi.gaussian_filter((YN <= prof[None, :]).astype(np.float32), 1.2)
    # shafts of light through the leads and, fainter, through thin ice
    for (c, w) in leads:
        light_beam(cv, (c, 0.0), 90 + (c - 0.5) * 14, 7.5, 1.15, '#c8f8f0', a=0.34, fade=0.9, bl=0.02, core=0.14)
    for (c, a) in ((0.20, 0.08), (0.46, 0.07), (0.84, 0.08)):
        light_beam(cv, (c, 0.10), 92, 4.0, 0.8, '#a8e8e0', a=a, fade=1.3, bl=0.02)
    rock_body(cv, ice, '#8fd0d4', (0.1, -0.5, 0.8), rng, amb=0.62, dome=0.25, bump=0.3, bscale=16, albedo=0.25, ol=0.3,
              tint=vgrad('#e8fcfa', '#3c8c98', 0.0, 0.40))
    cv.add('#c8fff8', ice * np.clip((0.2 - YN) / 0.2, 0, 1) * 0.3)
    for (c, w) in leads:
        cv.add('#f4ffff', blur(rect(c - w * 0.7, -0.02, c + w * 0.7, 0.12), 0.008) * (1 - ice) * 0.9)
        cv.glow(rect(c - w * 0.5, 0.0, c + w * 0.5, 0.10), '#c8fff8', 0.03, 0.6)
    # the submarine gliding beneath, lit from above by the shafts, a thin trail of bubbles behind
    hull, sail = submarine(cv, 0.12, 0.88, 0.66, 0.075, d=1, col='#16252c', sail_at=0.28, sail_h=1.4,
                           lit=('#8fe0dc', 0.0, -1.0, 0.8), bevel=0.016)
    shafts = union(blur(cone((0.30, 0.0), 90 + (0.30 - 0.5) * 14, 7.5, 1.15), 0.02), blur(cone((0.735, 0.0), 90 + (0.735 - 0.5) * 14, 7.5, 1.15), 0.02))
    cv.add('#9fe8e0', union(hull, sail) * shafts * smooth(0.70, 0.60, YN) * 0.35)
    bub = Z()
    for i in range(14):
        t = i / 13.0
        bx_ = 0.115 - 0.09 * t + (rng.random() - 0.5) * 0.02
        by_ = 0.655 - 0.05 * t * t + (rng.random() - 0.5) * 0.015
        r_ = 0.003 + 0.004 * rng.random()
        bub = union(bub, ring(bx_, by_, r_, r_, 0.0016))
    cv.add('#bff4f0', bub * 0.6)
    # drifting particles, and the deep fading to black
    sparkles(cv, 140, 0.06, 0.12, 0.94, 0.96, '#bfe8e0', 0.001, 0.0028, 0.45, glow=0)
    cv.over('#020c12', vmask(0.74, 1.05) * 0.55)
    return fin(cv)


def peak(cv, ax, ay, xl, xr, base, rng, rock='#565a68', snow='#f2f6fc', shade='#93aad0', snowline=0.45, ridge=0.25, jag=0.012,
         haze=None, streak=0.5):
    """Jagged mountain: apex (ax, ay), foot from xl to xr at y = base.  Sun from the left: the face left of a crooked
    ridge is lit, the right face lies in blue shadow; snow down to `snowline` (fraction of the height from the apex)
    with ragged gullies of snow below it.  haze = (colour, alpha) for distance.  Returns the mask."""
    n = 9
    pts = []
    for i in range(n + 1):
        t = i / n
        j = 0 if i in (0, n) else 1
        pts.append((xl + (ax - xl) * t + j * (rng.random() - 0.5) * jag * 2, base + (ay - base) * t + j * (rng.random() - 0.5) * jag))
    for i in range(1, n + 1):
        t = i / n
        j = 0 if i == n else 1
        pts.append((ax + (xr - ax) * t + j * (rng.random() - 0.5) * jag * 2, ay + (base - ay) * t + j * (rng.random() - 0.5) * jag))
    m = poly(pts + [(xr, base + 0.02), (xl, base + 0.02)])
    rb = ax + (xr - ax) * ridge
    rp = [(ax, ay)]
    for i in range(1, n + 1):
        t = i / n
        rp.append((ax + (rb - ax) * t + (rng.random() - 0.5) * jag * 2.5, ay + (base - ay) * t))
    sh_ = poly(rp + [(xr + 0.1, base + 0.03), (xr + 0.1, ay - 0.05)]) * m
    yl = ay + (base - ay) * snowline
    st_ = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), (7.0 * U / 640, 1.6 * U / 640))
    st_ = (st_ - st_.mean()) / (st_.std() + 1e-6)
    sn = smooth(yl + 0.02, yl - 0.02, YN + (noise(rng, 18, 2) - 0.5) * 0.05) + np.clip(st_ * 0.8 - (1 - streak), 0, 1) * (YN > yl)
    sn = np.clip(sn, 0, 1) * m
    cv.shape(m, rock, bevel=0.008, gloss=0.05, shadow=0.12, outline=0.35, ow=0.004)
    cv.over(snow, sn)
    cv.over(shade, sh_ * sn * 0.9)
    cv.mul(sh_ * (1 - sn), 0.45)
    if haze is not None:
        cv.over(haze[0], m * haze[1])
    return m


def rtent(cv, x, base, s, col, d=1):
    """Ridge tent seen three-quarter: lit front triangle with a dark door, roof slope receding toward d."""
    fr = poly([(x - s * 0.5, base), (x, base - s * 0.62), (x + s * 0.5, base)])
    roof = poly([(x, base - s * 0.62), (x + d * s * 0.95, base - s * 0.70), (x + d * s * 1.32, base - s * 0.06), (x + d * s * 0.5, base)])
    shp(cv, roof, darken(col, 0.25), bv=0.006, gloss=0.25, sh=0.25, ol=0.5)
    shp(cv, fr, col, bv=0.008, gloss=0.3, sh=0.1, ol=0.5)
    shp(cv, poly([(x - s * 0.1, base), (x, base - s * 0.36), (x + s * 0.1, base)]), darken(col, 0.6), bv=0, sh=0, ol=0)
    cv.add('#ffffff', line([(x, base - s * 0.62), (x + d * s * 0.95, base - s * 0.70)], 0.003) * 0.4)
    return union(fr, roof)


def flag_line(cv, pts, cols, size=0.016, gap=0.022, wind=(1.0, 0.25), rng=None):
    """Cord through pts (a sagging polyline) hung with plain coloured cloth flags."""
    cv.shape(line(pts, 0.0025), '#3a3028', bevel=0, shadow=0.1, outline=0.2, ow=0.002)
    acc, k = 0.0, 0
    groups = {}
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0)
        t = (gap - acc) / L if L else 1
        while t <= 1.0:
            fx, fy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            sw = (rng.random() - 0.5) * 0.4 if rng is not None else 0.0
            q = [(fx - size * 0.5, fy), (fx + size * 0.5, fy), (fx + size * (0.5 + wind[0] * 0.3 + sw), fy + size * 1.2),
                 (fx - size * (0.5 - wind[0] * 0.3 - sw), fy + size * 1.15)]
            c = cols[k % len(cols)]
            groups[c] = union(groups[c], poly(q)) if c in groups else poly(q)
            k += 1
            t += gap / L
        acc = (1 - (t - gap / L)) * L
    for c, m in groups.items():
        shp(cv, m, c, bv=0.003, gloss=0.3, sh=0.15, ol=0.4, ow=0.003)


PRAYER = ('#2a6ad0', '#f4f2ea', '#d03a2a', '#2a9a50', '#f0c230')


def climber(cv, x, base, s, suit, d=1, arm=20, arm2=20, stride=0.0, lean=0.0, pack='#3a4a6a', bottle='#e08a2a', lit=None,
            mask=True):
    """High-altitude climber in a puffy down suit with hood, goggles, oxygen mask and bottles on the back.
    Returns (body mask, front hand)."""
    m, hand = fig(x, base, s, d, arm, arm2, stride=stride, lean=lean, slim=1.35)
    hx, hy, hr = x + d * lean * s * 0.2, base - s * 0.9, s * 0.095
    bx = x - d * s * 0.16 + d * lean * s * 0.1
    pk = rrect(bx - s * 0.09, base - s * 0.80, bx + s * 0.09, base - s * 0.47, s * 0.04)
    shp(cv, union(rect(bx - d * s * 0.05 - s * 0.025, base - s * 0.95, bx - d * s * 0.05 + s * 0.025, base - s * 0.70),
                  rect(bx + d * s * 0.01 - s * 0.025, base - s * 0.93, bx + d * s * 0.01 + s * 0.025, base - s * 0.70)),
        bottle, bv=s * 0.012, gloss=0.6, sh=0.1, ol=0.5)
    shp(cv, pk, pack, bv=s * 0.03, gloss=0.3, sh=0.2, ol=0.5)
    cv.shape(m, suit, bevel=max(0.004, s * 0.045), depth=1.3, gloss=0.35, shadow=0.25, outline=0.55, ow=0.006)
    cv.mul(m * band(base - s * 0.08, base + 0.01), 0.55)
    hood = ell(hx, hy, hr * 1.15, hr * 1.12)
    shp(cv, hood, suit, bv=hr * 0.5, gloss=0.35, sh=0, ol=0.55, ow=0.005)
    shp(cv, ell(hx + d * hr * 0.35, hy + hr * 0.05, hr * 0.62, hr * 0.7), '#c08a64', bv=hr * 0.3, gloss=0.2, sh=0, ol=0.4, ow=0.004)
    shp(cv, rrect(hx + d * hr * 0.05 - hr * 0.55, hy - hr * 0.42, hx + d * hr * 0.05 + hr * 0.75, hy - hr * 0.05, hr * 0.15) * 1.0,
        '#1c2230', bv=hr * 0.12, gloss=0.8, sh=0, ol=0.45, ow=0.003)
    cv.add('#9fd0ff', ell(hx + d * hr * 0.45, hy - hr * 0.3, hr * 0.18, hr * 0.08) * 0.8)
    if mask:
        shp(cv, ell(hx + d * hr * 0.55, hy + hr * 0.35, hr * 0.42, hr * 0.38), '#3a3c42', bv=hr * 0.15, gloss=0.4, sh=0, ol=0.45, ow=0.003)
        cv.shape(sline([(hx + d * hr * 0.45, hy + hr * 0.7), (hx - d * hr * 0.3, hy + hr * 1.6), (bx, base - s * 0.72)], s * 0.018),
                 '#2a2a2e', bevel=0.002, shadow=0, outline=0.3, ow=0.002)
    allm = union(m, hood, pk)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return allm, hand


def kneeler(cv, x, base, s, suit, d=1, lit=None, pack='#3a4a6a', bottle='#e08a2a'):
    """Climber kneeling on one knee in a down suit, facing d.  Returns (mask, (hand on knee), waist point)."""
    hip = (x, base - s * 0.30)
    sh_ = (x + d * s * 0.03, base - s * 0.64)
    hx, hy, hr = x + d * s * 0.05, base - s * 0.76, s * 0.095
    knee_f, foot_f = (x + d * s * 0.22, base - s * 0.34), (x + d * s * 0.26, base)
    knee_b, foot_b = (x - d * s * 0.05, base - s * 0.02), (x - d * s * 0.30, base - s * 0.02)
    hand = (x + d * s * 0.22, base - s * 0.40)
    bx = x - d * s * 0.16
    shp(cv, union(rect(bx - s * 0.05, base - s * 0.86, bx, base - s * 0.62), rect(bx + s * 0.005, base - s * 0.84, bx + s * 0.055, base - s * 0.62)),
        bottle, bv=s * 0.012, gloss=0.6, sh=0.1, ol=0.5)
    shp(cv, rrect(bx - s * 0.09, base - s * 0.72, bx + s * 0.09, base - s * 0.40, s * 0.04), pack, bv=s * 0.03, gloss=0.3, sh=0.2, ol=0.5)
    m = union(sline([hip, knee_b, foot_b], s * 0.15), sline([hip, knee_f, foot_f], s * 0.15),
              line([hip, sh_], s * 0.30), sline([(sh_[0] + d * s * 0.06, sh_[1] + s * 0.03), (x + d * s * 0.18, base - s * 0.50), hand], s * 0.11))
    cv.shape(m, suit, bevel=max(0.004, s * 0.045), depth=1.3, gloss=0.35, shadow=0.25, outline=0.55, ow=0.006)
    cv.mul(union(ell(foot_f[0], foot_f[1] - s * 0.03, s * 0.08, s * 0.05), ell(foot_b[0], foot_b[1] - s * 0.03, s * 0.07, s * 0.05)), 0.6)
    hood = ell(hx, hy, hr * 1.15, hr * 1.12)
    shp(cv, hood, suit, bv=hr * 0.5, gloss=0.35, sh=0, ol=0.55, ow=0.005)
    shp(cv, ell(hx + d * hr * 0.35, hy + hr * 0.05, hr * 0.62, hr * 0.7), '#a87050', bv=hr * 0.3, gloss=0.2, sh=0, ol=0.4, ow=0.004)
    shp(cv, rrect(hx + d * hr * 0.05 - hr * 0.55, hy - hr * 0.42, hx + d * hr * 0.05 + hr * 0.75, hy - hr * 0.05, hr * 0.15),
        '#1c2230', bv=hr * 0.12, gloss=0.8, sh=0, ol=0.45, ow=0.003)
    shp(cv, ell(hx + d * hr * 0.55, hy + hr * 0.35, hr * 0.42, hr * 0.38), '#3a3c42', bv=hr * 0.15, gloss=0.4, sh=0, ol=0.45, ow=0.003)
    allm = union(m, hood)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return allm, hand, (x, base - s * 0.36)


# ============================================================== 5. THE SUMMIT OF THE WORLD - base camp below the icefall
@reg
def hz_sr_everest():
    cv = Canvas(5105)
    rng = cv.rng
    cv.fill(vgrad('#1a4aa6', '#a8d0f0', 0.0, 0.56))
    n = noise(rng, 3, 3)
    cv.over('#ffffff', np.clip((n - 0.62) * 3.0, 0, 1) * 0.35 * smooth(0.0, 0.1, YN) * smooth(0.4, 0.2, YN))
    # the summit pyramid far above, trailing its long plume of snow
    peak(cv, 0.58, 0.10, 0.34, 0.84, 0.46, rng, rock='#4a4c5e', snowline=0.2, ridge=0.3, jag=0.01, haze=('#b8d6f2', 0.14), streak=0.12)
    pl = Z()
    for i in range(10):
        t = i / 9.0
        pl = union(pl, ell(0.60 + t * 0.40, 0.105 - t * 0.025 + math.sin(t * 5) * 0.008, 0.02 + 0.06 * t, 0.008 + 0.024 * t, soft=4.0))
    pl = blur(pl, 0.008) * (0.7 + 0.45 * noise(rng, 14, 2))
    cv.over('#ffffff', np.clip(pl, 0, 1) * 0.92)
    # the great walls on either side of the valley
    peak(cv, 0.10, 0.31, -0.25, 0.52, 0.63, rng, rock='#6a6672', snowline=0.5, ridge=0.62, jag=0.02, haze=('#c4dcf4', 0.06), streak=0.35)
    peak(cv, 0.90, 0.33, 0.64, 1.25, 0.61, rng, rock='#666270', snowline=0.5, ridge=0.18, jag=0.02, haze=('#c4dcf4', 0.06), streak=0.35)
    # the icefall tumbling down from the notch between them: a cascade of seracs
    wedge = poly([(0.46, 0.43), (0.74, 0.43), (0.92, 0.70), (0.26, 0.70)])
    cv.shape(wedge, vgrad('#dceaf6', '#b4cce4', 0.43, 0.70), bevel=0.0, gloss=0.0, shadow=0.2, outline=0.3)
    blocks = []
    for _ in range(95):
        y_ = 0.44 + 0.25 * rng.random() ** 0.8
        f_ = (y_ - 0.43) / 0.27
        xl_, xr_ = 0.46 + (0.26 - 0.46) * f_, 0.74 + (0.92 - 0.74) * f_
        blocks.append((xl_ + (xr_ - xl_) * rng.random(), y_))
    for (bx_, by_) in sorted(blocks, key=lambda p: p[1]):
        sz = 0.010 + 0.03 * ((by_ - 0.43) / 0.27)
        bm = rot(poly([(bx_ - sz, by_), (bx_ - sz * 0.8, by_ - sz * (1.0 + rng.random())), (bx_ + sz * 0.7, by_ - sz * (1.1 + rng.random() * 0.6)),
                       (bx_ + sz, by_)]), (rng.random() - 0.5) * 40, bx_, by_)
        cv.shape(bm, '#eef6fc', bevel=sz * 0.5, depth=1.4, gloss=0.4, shadow=0.25, outline=0.35, ow=0.003)
        cv.over('#8fb0d6', bm * hmask(bx_ - sz * 0.1, bx_ + sz) * 0.6)
    # the rubble of the glacier where the camp stands
    gm = poly([(-0.05, 0.69), (0.30, 0.665), (0.60, 0.68), (0.95, 0.665), (1.05, 0.67), (1.05, 1.05), (-0.05, 1.05)], soft=1.5)
    g = vgrad('#9a9894', '#5a5652', 0.66, 1.0) * (0.82 + 0.36 * noise(rng, 20, 3)[..., None])
    cv.shape(gm, np.clip(g, 0, 1), bevel=0, gloss=0, shadow=0.25, outline=0.3)
    cv.over('#eef4f8', gm * np.clip((noise(rng, 9, 3) - 0.55) * 4, 0, 1) * 0.8)
    rocks = Z()
    for _ in range(40):
        rx_ = rng.random()
        ry_ = 0.70 + 0.30 * rng.random()
        rocks = union(rocks, blob(rx_, ry_, 0.006 + 0.016 * (ry_ - 0.66), 0.004 + 0.01 * (ry_ - 0.66), rng, n=7, jit=0.3))
    cv.shape(rocks, '#6a6460', bevel=0.006, gloss=0.2, shadow=0.35, outline=0.4, ow=0.003)
    # cords of plain coloured flags from a central pole
    shp(cv, rect(0.528, 0.50, 0.536, 0.74), '#6a4a2c', bv=0.002, sh=0.2, ol=0.5)
    flag_line(cv, sag(0.532, 0.505, 0.10, 0.70, 0.03), PRAYER, size=0.016, gap=0.026, rng=rng)
    flag_line(cv, sag(0.532, 0.505, 0.93, 0.68, 0.03), PRAYER, size=0.016, gap=0.026, rng=rng)
    # the tents
    for (tx, tb, ts, tc) in ((0.15, 0.745, 0.075, '#e8b830'), (0.29, 0.75, 0.08, '#e06a24'), (0.42, 0.765, 0.07, '#2a9a50'),
                             (0.64, 0.75, 0.08, '#e06a24'), (0.78, 0.745, 0.075, '#c03a2a'), (0.90, 0.76, 0.07, '#e8b830'),
                             (0.22, 0.81, 0.10, '#c03a2a'), (0.55, 0.82, 0.10, '#e8b830'), (0.83, 0.835, 0.10, '#2a5aa8')):
        rtent(cv, tx, tb, ts, tc, d=1)
    # porters resting by their loads
    for (sx_, sb, ss, sc, sk) in ((0.13, 0.94, 0.16, '#7a3a2a', '#9a6a48'), (0.30, 0.955, 0.16, '#3a4a5a', '#8a5a3a')):
        shp(cv, poly([(sx_ + 0.055, sb), (sx_ + 0.04, sb - ss * 0.62), (sx_ + 0.10, sb - ss * 0.62), (sx_ + 0.09, sb)]), '#a87a40', bv=0.006,
            gloss=0.2, sh=0.3, ol=0.5)
        cv.mul(lines([((sx_ + 0.043, sb - ss * k), (sx_ + 0.097, sb - ss * k)) for k in (0.15, 0.3, 0.45)], 0.002), 0.4)
        sitter(cv, sx_, sb, ss, sc, sk, d=1, arm='knee', hat='cloth', hatc='#c8b890')
    # a climber checking an oxygen bottle
    allm, hand = climber(cv, 0.74, 0.97, 0.27, '#c8402a', d=-1, arm=(60, 120), arm2=(50, 110), mask=False)
    bxp, byp = hand[0] - 0.01, hand[1] + 0.005
    shp(cv, rrect(bxp - 0.016, byp - 0.05, bxp + 0.016, byp + 0.035, 0.012), '#e08a2a', bv=0.008, gloss=0.6, sh=0.25, ol=0.5)
    shp(cv, ell(bxp, byp - 0.058, 0.009), '#c8ccd0', bv=0.004, gloss=0.7, sh=0, ol=0.5)
    shp(cv, rot(rrect(0.86, 0.945, 0.95, 0.975, 0.012), 8, 0.9, 0.96), '#e08a2a', bv=0.008, gloss=0.6, sh=0.3, ol=0.5)
    return fin(cv)


# ============================================================== 6. THE SUMMIT OF THE WORLD - on top
@reg
def hz_sr_everest_done():
    cv = Canvas(5106)
    rng = cv.rng
    cv.fill(vgrad('#020826', '#1d3f9e', 0.0, 0.62))
    cv.over(vgrad('#1d3f9e', '#a8ccf2', 0.62, 0.78), band(0.60, 0.85))
    # the curve of the earth: a pale band of haze along the arched horizon
    arcm = ell(0.5, 2.62, 1.88, 1.88, soft=6.0)
    cv.over('#cfe2f6', np.clip(blur(arcm, 0.02) - arcm * 0.4, 0, 1) * 0.6)
    # the brilliant sun
    glare(cv, 0.24, 0.20, 0.032, '#fff2d0', halo=0.55, a=0.9, spikes=4, slen=0.35, sw=0.005)
    # an endless sea of white peaks and cloud far below
    cv.over('#dfeaf6', band(0.72, 1.05) * 0.85)
    for (yb, hmin, hmax, wsc, hz_a, cnt) in ((0.755, 0.02, 0.045, 0.7, 0.5, 14), (0.80, 0.03, 0.07, 0.8, 0.35, 11), (0.86, 0.04, 0.09, 0.9, 0.2, 9)):
        for i in range(cnt):
            x_ = (i + rng.random() * 0.8) / cnt * 1.1 - 0.05
            h_ = hmin + (hmax - hmin) * rng.random()
            w_ = h_ * wsc * (1.0 + rng.random())
            peak(cv, x_, yb - h_, x_ - w_, x_ + w_, yb + 0.02, rng, rock='#6a7088', snowline=0.9, ridge=0.2 + 0.3 * rng.random(),
                 jag=0.004, haze=('#c8daf0', hz_a), streak=0.8)
        cv.over('#f4f8fc', blur(band(yb + 0.005, yb + 0.03), 0.01) * 0.55 * (0.6 + 0.6 * noise(rng, 6, 2)))
    # the summit ridge: lit snow on the left, blue shadow beyond the crest, footprints up the ridge
    rid = poly([(0.02, 1.05), (0.14, 0.93), (0.30, 0.82), (0.44, 0.71), (0.50, 0.68), (0.60, 0.674), (0.70, 0.73), (0.82, 0.83),
                (0.93, 0.95), (1.0, 1.05)], soft=1.5)
    cv.shape(rid, vgrad('#ffffff', '#c8d8ec', 0.66, 1.0), bevel=0.02, gloss=0.2, shadow=0.3, outline=0.45)
    shd = poly([(0.57, 0.674), (0.70, 0.73), (0.82, 0.83), (0.93, 0.95), (1.0, 1.05), (0.62, 1.05), (0.60, 0.80)], soft=3.0) * rid
    cv.over('#8ea8d4', shd * 0.75)
    cv.over('#ffffff', rid * np.clip((noise(rng, 24, 2) - 0.55) * 3, 0, 1) * 0.3)
    prints = [(0.20 + 0.03 * i, 0.89 - 0.022 * i + (0.007 if i % 2 else 0)) for i in range(8)]
    cv.mul(ells([(px_, py_, 0.009, 0.004) for (px_, py_) in prints], soft=1.0), 0.25)
    # the rope from one climber to the other and back down the ridge
    lit = ('#fff6e0', -1.0, -0.6, 0.55)
    km, khand, kw = kneeler(cv, 0.455, 0.698, 0.24, '#e6a428', d=1, lit=lit)
    sm, hand = climber(cv, 0.575, 0.674, 0.26, '#d24a26', d=1, arm=168, arm2=(40, 20), lit=lit)
    rope = union(sline(sag(kw[0], kw[1], 0.575, 0.674 - 0.26 * 0.44, 0.03), 0.004), sline([(kw[0], kw[1]), (0.40, 0.72), (0.32, 0.80), (0.24, 0.86)], 0.004))
    shp(cv, rope, '#c83a7a', bv=0.001, gloss=0.4, sh=0.2, ol=0.35, ow=0.002)
    # the ice axe held high, four small plain flags fluttering from it
    ax_, ay_ = hand
    top = (ax_ + 0.012, ay_ - 0.15)
    shp(cv, line([(ax_ - 0.004, ay_ + 0.03), top], 0.007), '#8a6a44', bv=0.002, gloss=0.4, sh=0.15, ol=0.5)
    shp(cv, sline([(top[0] - 0.035, top[1] + 0.012), (top[0], top[1] - 0.004), (top[0] + 0.03, top[1] + 0.006)], 0.008), '#c8ccd2', bv=0.003,
        gloss=0.7, sh=0.1, ol=0.5)
    cord = [(top[0] + 0.002, top[1] + 0.006), (top[0] + 0.05, top[1] + 0.03), (top[0] + 0.10, top[1] + 0.055)]
    cv.shape(sline(cord, 0.0025), '#2a2a2a', bevel=0, shadow=0, outline=0.2, ow=0.002)
    for i, c in enumerate(('#3a8ad8', '#e8e4dc', '#d83a2a', '#2a9a50')):
        t = 0.2 + 0.24 * i
        fx, fy = top[0] + 0.002 + 0.098 * t, top[1] + 0.006 + 0.049 * t
        fm = poly([(fx - 0.008, fy), (fx + 0.012, fy - 0.004), (fx + 0.018, fy + 0.024), (fx - 0.004, fy + 0.03)])
        shp(cv, fm, c, bv=0.003, gloss=0.4, sh=0.2, ol=0.5, ow=0.003)
    return fin(cv)


def board_cells(q, n=8):
    """Corners of the n x n cells of a board given as a quad q = [far-left, far-right, near-right, near-left]."""
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q

    def B(u, v):
        x0, y0 = ax + (bx - ax) * u, ay + (by - ay) * u
        x1, y1 = dx + (cx_ - dx) * u, dy + (cy_ - dy) * u
        return (x0 + (x1 - x0) * v, y0 + (y1 - y0) * v)
    return B


def chessboard(cv, q, light='#e8d0a4', dark='#6a3c20', frame='#3a2414', n=8, glow=None):
    """A chessboard as a perspective quad (far-left, far-right, near-right, near-left)."""
    B = board_cells(q, n)
    (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = q
    pad = 0.06
    fr = poly([B(-pad, -pad), B(1 + pad, -pad), B(1 + pad, 1 + pad), B(-pad, 1 + pad)])
    shp(cv, fr, frame, bv=0.004, gloss=0.3, sh=0.35, ol=0.55)
    bm = poly(q)
    cv.over(light, bm)
    darkc = []
    for i in range(n):
        for j in range(n):
            if (i + j) % 2:
                darkc.append([B(i / n, j / n), B((i + 1) / n, j / n), B((i + 1) / n, (j + 1) / n), B(i / n, (j + 1) / n)])
    cv.over(dark, polys(darkc, soft=0.4) * bm)
    if glow is not None:
        cv.add(glow[0], bm * glow[1])
    return B


def piece(cv, x, base, h, col, kind='pawn', lit=None):
    """A chess piece standing at (x, base), h tall: pawn, king, queen, rook, knight, bishop (simplified)."""
    w = h * 0.42
    m = union(ell(x, base - h * 0.06, w * 0.62, h * 0.07), poly([(x - w * 0.42, base - h * 0.08), (x + w * 0.42, base - h * 0.08),
                                                                 (x + w * 0.16, base - h * 0.62), (x - w * 0.16, base - h * 0.62)]))
    if kind == 'pawn':
        m = union(m, ell(x, base - h * 0.74, w * 0.34, h * 0.16))
    elif kind == 'rook':
        m = union(m, rect(x - w * 0.32, base - h * 0.95, x + w * 0.32, base - h * 0.6))
    elif kind == 'knight':
        m = union(m, poly([(x - w * 0.25, base - h * 0.6), (x - w * 0.3, base - h * 0.95), (x + w * 0.45, base - h * 0.8), (x + w * 0.25, base - h * 0.6)]))
    else:
        m = union(m, ell(x, base - h * 0.72, w * 0.36, h * 0.2), ell(x, base - h * 0.9, w * 0.2, h * 0.08))
        if kind == 'king':
            m = union(m, rect(x - w * 0.05, base - h * 1.1, x + w * 0.05, base - h * 0.9), rect(x - w * 0.15, base - h * 1.04, x + w * 0.15, base - h * 0.99))
    shp(cv, m, col, bv=max(0.002, h * 0.12), gloss=0.6, sh=0.25, ol=0.5, ow=0.003)
    if lit is not None:
        rim(cv, m, lit[0], lit[1], lit[2], lit[3], 0.003)
    return m


def face_front(cv, hx, hy, hr, skin, hair, look_down=True, glasses=False, lit=None):
    """A head seen from the front: ears, combed hair, eyes (lowered), brows, nose, optional round glasses."""
    for sx_ in (-1, 1):
        shp(cv, ell(hx + sx_ * hr * 0.98, hy + hr * 0.1, hr * 0.2, hr * 0.3), darken(skin, 0.08), bv=hr * 0.1, gloss=0.2, sh=0, ol=0.45, ow=0.003)
    hm = ell(hx, hy, hr, hr * 1.12)
    shp(cv, hm, skin, bv=hr * 0.5, gloss=0.25, sh=0, ol=0.5, ow=0.004)
    hair_m = union(ell(hx, hy - hr * 0.55, hr * 1.04, hr * 0.68) * band(-1, hy - hr * 0.28), ell(hx - hr * 0.5, hy - hr * 0.5, hr * 0.6, hr * 0.45))
    shp(cv, hair_m * ell(hx, hy - hr * 0.1, hr * 1.06, hr * 1.2), hair, bv=hr * 0.25, gloss=0.4, sh=0, ol=0.4, ow=0.003)
    ink = '#2a1810'
    for sx_ in (-1, 1):
        ex = hx + sx_ * hr * 0.38
        if look_down:
            cv.over(ink, arc(ex, hy + hr * 0.02, hr * 0.17, hr * 0.08, 0, 180, hr * 0.09) * 0.85)
        else:
            cv.over(ink, ell(ex, hy, hr * 0.1, hr * 0.12))
        cv.over(darken(hair, 0.1), line([(ex - hr * 0.2, hy - hr * 0.26 + sx_ * 0.0), (ex + hr * 0.2, hy - hr * 0.3)], hr * 0.09) * 0.9)
        if glasses:
            cv.over('#1a1410', ring(ex, hy + hr * 0.02, hr * 0.27, hr * 0.24, hr * 0.06) * 0.9)
    if glasses:
        cv.over('#1a1410', line([(hx - hr * 0.12, hy - hr * 0.02), (hx + hr * 0.12, hy - hr * 0.02)], hr * 0.05) * 0.9)
    cv.mul(line([(hx + hr * 0.04, hy + hr * 0.12), (hx + hr * 0.1, hy + hr * 0.38), (hx - hr * 0.04, hy + hr * 0.42)], hr * 0.06), 0.35)
    cv.over('#8a4a3a', line([(hx - hr * 0.2, hy + hr * 0.66), (hx + hr * 0.2, hy + hr * 0.64)], hr * 0.08) * 0.7)
    if lit is not None:
        for (c, lx, ly, a) in lit:
            rim(cv, union(hm, hair_m), c, lx, ly, a, hr * 0.12)
    return hm


# ============================================================== 7. THE CHESS MACHINE - the valve machine and the man playing it by hand
@reg
def hz_sr_chess_machine():
    cv = Canvas(5107)
    rng = cv.rng
    vx, vy = 0.50, 0.40

    def Pj(X, Y, z):
        return (vx + (X - vx) / z, vy + (Y - vy) / z)

    ZB = 3.4
    cv.fill('#14110e')
    # floor, ceiling and back wall of the machine room
    floor = poly([Pj(-0.1, 0.94, 1.0), Pj(1.1, 0.94, 1.0), Pj(1.1, 0.94, ZB), Pj(-0.1, 0.94, ZB)])
    cv.over(vgrad('#2a2420', '#5a4c40', 0.55, 1.0), floor)
    tl = Z()
    for k in range(-6, 7):
        tl = union(tl, line([Pj(0.5 + k * 0.16, 0.94, 1.0), Pj(0.5 + k * 0.16, 0.94, ZB)], 0.0025))
    for zz in (1.15, 1.35, 1.6, 1.95, 2.45, 3.1):
        tl = union(tl, line([Pj(-0.1, 0.94, zz), Pj(1.1, 0.94, zz)], 0.0025))
    cv.mul(tl * floor, 0.3)
    ceil = poly([Pj(-0.1, -0.06, 1.0), Pj(1.1, -0.06, 1.0), Pj(1.1, -0.06, ZB), Pj(-0.1, -0.06, ZB)])
    cv.over(vgrad('#0e0c0a', '#221c16', 0.0, 0.3), ceil)
    for X in (0.32, 0.68):
        lm = poly([Pj(X - 0.03, -0.06, 1.05), Pj(X + 0.03, -0.06, 1.05), Pj(X + 0.03, -0.06, ZB), Pj(X - 0.03, -0.06, ZB)])
        cv.over('#d8d4c0', lm * 0.5)
        cv.glow(lm, '#e8e0c0', 0.02, 0.25)
    back = poly([Pj(-0.02, -0.06, ZB), Pj(1.02, -0.06, ZB), Pj(1.02, 0.94, ZB), Pj(-0.02, 0.94, ZB)])
    cv.over('#2a2620', back)
    # the cabinets of valves down both walls
    tubes, lamps_w, lamps_r, lamps_g = [], [], [], []
    for side in (-1, 1):
        Xw = -0.02 if side < 0 else 1.02
        Xf = Xw - side * 0.10
        w0 = 0.0
        while w0 < ZB - 1.1:
            w1 = w0 + 0.42
            z0, z1 = 1.0 + w0, 1.0 + w1
            face = poly([Pj(Xf, 0.06, z0), Pj(Xf, 0.06, z1), Pj(Xf, 0.88, z1), Pj(Xf, 0.88, z0)])
            side_ = poly([Pj(Xw, 0.06, z0), Pj(Xf, 0.06, z0), Pj(Xf, 0.88, z0), Pj(Xw, 0.88, z0)])
            cv.over(vgrad('#5c625c', '#3c403c', 0.1, 0.9), face)
            cv.over('#2c302c', side_)
            outl(cv, face, 0.5)
            win = poly([Pj(Xf, 0.14, z0 + 0.03), Pj(Xf, 0.14, z1 - 0.03), Pj(Xf, 0.60, z1 - 0.03), Pj(Xf, 0.60, z0 + 0.03)])
            cv.over('#1a120c', win)
            for r_ in range(6):
                Y = 0.19 + r_ * 0.075
                for c_ in range(4):
                    z = z0 + 0.06 + (z1 - z0 - 0.12) * (c_ + 0.5) / 4
                    px, py = Pj(Xf, Y, z)
                    tubes.append((px, py, 0.0065 / z, 0.02 / z))
            for r_ in range(3):
                Y = 0.66 + r_ * 0.05
                for c_ in range(5):
                    z = z0 + 0.05 + (z1 - z0 - 0.1) * (c_ + 0.5) / 5
                    px, py = Pj(Xf, Y, z)
                    rr = rng.random()
                    e = (px, py, 0.0045 / z, 0.0045 / z)
                    (lamps_w if rr < 0.35 else lamps_r if rr < 0.5 else lamps_g if rr < 0.62 else lamps_w[:0]).append(e)
            w0 = w1 + 0.03
    tm = ells(tubes, soft=0.8)
    cv.over('#7a4a22', tm * 0.8)
    cv.add('#ffb050', ells([(x, y + ry * 0.2, rx * 0.45, ry * 0.45) for (x, y, rx, ry) in tubes], soft=0.8))
    cv.glow(tm, '#ff9a30', 0.02, 0.55)
    cv.glow(tm, '#ff8a20', 0.08, 0.25)
    for (es, c) in ((lamps_w, '#fff2c8'), (lamps_r, '#ff5a3a'), (lamps_g, '#7aff9a')):
        if es:
            lm_ = ells(es, soft=0.8)
            cv.add(c, lm_)
            cv.glow(lm_, c, 0.01, 0.6)
    # the console and tape reader on the back wall
    bx0, by0 = Pj(0.18, 0.30, ZB)
    bx1, by1 = Pj(0.82, 0.88, ZB)
    shp(cv, rect(bx0, by0, bx1, by1), '#4a504a', bv=0.006, gloss=0.2, sh=0.2, ol=0.5)
    shp(cv, rrect(0.375, 0.305, 0.43, 0.35, 0.008), '#1a2a1e', bv=0.004, gloss=0.5, sh=0, ol=0.5)
    cv.add('#7aff9a', sline([(0.382, 0.33), (0.395, 0.318), (0.405, 0.338), (0.415, 0.322), (0.424, 0.33)], 0.0025) * 0.9)
    cv.glow(rrect(0.375, 0.305, 0.43, 0.35, 0.008), '#5aff80', 0.015, 0.3)
    lam_ = [(0.46 + 0.02 * (i % 8), 0.312 + 0.016 * (i // 8), 0.0032, 0.0032) for i in range(24) if rng.random() < 0.7]
    cv.add('#ffcf80', ells(lam_, soft=0.8))
    cv.glow(ells(lam_, soft=0.8), '#ffb050', 0.008, 0.6)
    # loops of punched paper tape hanging from a reader on the right
    shp(cv, rect(0.80, 0.24, 0.90, 0.30), '#5a605a', bv=0.006, gloss=0.3, sh=0.3, ol=0.5)
    tape = Z()
    for (x0_, x1_, sg) in ((0.80, 0.86, 0.30), (0.83, 0.90, 0.22), (0.86, 0.93, 0.36)):
        tape = union(tape, sline(sag(x0_, 0.30, x1_, 0.30, sg), 0.014))
    cv.shape(tape, '#efe6c8', bevel=0.004, gloss=0.3, shadow=0.3, outline=0.45, ow=0.004)
    holes = []
    for (x0_, x1_, sg) in ((0.80, 0.86, 0.30), (0.83, 0.90, 0.22), (0.86, 0.93, 0.36)):
        for (hx_, hy_) in sag(x0_, 0.30, x1_, 0.30, sg, 22)[1:-1]:
            holes.append((hx_, hy_, 0.0018, 0.0018))
    cv.mul(ells(holes, soft=0.6) * tape, 0.6)
    cv.add('#ffb060', tape * 0.12)
    # the mathematician at his small table, playing the machine's part by hand
    cv.add('#ff9a40', blur(ell(0.5, 0.60, 0.2, 0.2), 0.05) * 0.18)
    tor = poly([(0.415, 0.565), (0.585, 0.565), (0.625, 0.72), (0.375, 0.72)])
    shp(cv, tor, '#5e5446', bv=0.02, gloss=0.25, sh=0.35, ol=0.55)
    shp(cv, poly([(0.475, 0.565), (0.525, 0.565), (0.50, 0.64)]), '#f0ece2', bv=0.004, gloss=0.3, sh=0, ol=0.4)
    shp(cv, poly([(0.493, 0.575), (0.507, 0.575), (0.512, 0.63), (0.50, 0.645), (0.488, 0.63)]), '#7a2a24', bv=0.003, gloss=0.4, sh=0, ol=0.4)
    rim(cv, tor, '#ffb060', -1, -0.2, 0.6, 0.006)
    rim(cv, tor, '#ffb060', 1, -0.2, 0.6, 0.006)
    shp(cv, rect(0.485, 0.535, 0.515, 0.57), '#d8a882', bv=0.006, sh=0, ol=0.45)
    face_front(cv, 0.50, 0.49, 0.048, '#e0b08c', '#3a2a1e', look_down=True, glasses=True,
               lit=[('#ffb060', -1, -0.2, 0.6), ('#ffb060', 1, -0.2, 0.6)])
    # table, board, notepad and pencil
    top = poly([(0.25, 0.70), (0.75, 0.70), (0.81, 0.80), (0.19, 0.80)])
    shp(cv, rect(0.22, 0.80, 0.25, 0.97), '#3a2818', bv=0.006, sh=0.3, ol=0.5)
    shp(cv, rect(0.75, 0.80, 0.78, 0.97), '#3a2818', bv=0.006, sh=0.3, ol=0.5)
    cv.shape(top, vgrad('#7a5638', '#5a3c26', 0.70, 0.80), bevel=0.006, gloss=0.35, shadow=0.35, outline=0.55)
    shp(cv, poly([(0.19, 0.80), (0.81, 0.80), (0.81, 0.825), (0.19, 0.825)]), '#4a3020', bv=0.004, gloss=0.2, sh=0.2, ol=0.5)
    cv.add('#ffa040', top * 0.12)
    B = chessboard(cv, [(0.405, 0.712), (0.595, 0.712), (0.625, 0.785), (0.375, 0.785)], light='#e8cc9c', dark='#6a3c22', frame='#3a2414')
    lit = ('#ffc070', 0.0, -1.0, 0.5)
    for (u, v, k, c) in ((0.15, 0.2, 'rook', '#24201c'), (0.55, 0.15, 'king', '#24201c'), (0.35, 0.4, 'pawn', '#24201c'), (0.7, 0.35, 'knight', '#24201c'),
                         (0.45, 0.65, 'pawn', '#efe6d4'), (0.8, 0.75, 'king', '#efe6d4'), (0.2, 0.8, 'queen', '#efe6d4'), (0.6, 0.5, 'bishop', '#efe6d4')):
        x_, y_ = B((u + 0.06), (v + 0.06))
        piece(cv, x_, y_, 0.026 + 0.012 * v, c, k, lit=lit)
    pad = poly([(0.25, 0.725), (0.345, 0.722), (0.345, 0.79), (0.24, 0.795)])
    shp(cv, pad, '#f2eee0', bv=0.004, gloss=0.2, sh=0.3, ol=0.5)
    cv.mul(lines([((0.255, 0.735 + 0.01 * i), (0.338, 0.733 + 0.01 * i)) for i in range(6)], 0.0015) * pad, 0.3)
    cv.mul(sline([(0.26, 0.748), (0.28, 0.744), (0.30, 0.752), (0.32, 0.745)], 0.002) * pad, 0.6)
    # his arms: pencil hand on the notepad, the other at his temple
    shp(cv, sline([(0.43, 0.585), (0.37, 0.70), (0.32, 0.755)], 0.04), '#5e5446', bv=0.012, gloss=0.25, sh=0.3, ol=0.55)
    shp(cv, ell(0.312, 0.758, 0.016, 0.013), '#e0b08c', bv=0.006, gloss=0.2, sh=0.2, ol=0.5)
    shp(cv, line([(0.30, 0.775), (0.33, 0.735)], 0.005), '#e8b830', bv=0.002, gloss=0.5, sh=0.2, ol=0.5)
    shp(cv, sline([(0.57, 0.585), (0.62, 0.69), (0.555, 0.53)], 0.04), '#5e5446', bv=0.012, gloss=0.25, sh=0.3, ol=0.55)
    shp(cv, ell(0.548, 0.515, 0.015, 0.018), '#e0b08c', bv=0.006, gloss=0.2, sh=0.15, ol=0.5)
    return fin(cv)


# ============================================================== 8. THE CHESS MACHINE - the champion resigns
def seated_profile(cv, x, seat, s, col, d=1, pose='hands_head', skin='#d8a882', hair='#2a1e16', lit=None, shirt='#eeeae2'):
    """A man in a suit on a chair, seen from the side, facing d.  pose: 'hands_head' (bowed, head in his hands) or
    'reach' (one arm reaching forward to the board).  Returns the front hand."""
    hip = (x, seat)
    knee = (x + d * s * 0.26, seat + s * 0.01)
    foot = (x + d * s * 0.28, seat + s * 0.30)
    shp(cv, union(rect(x - d * s * 0.16 - s * 0.012, seat - s * 0.42, x - d * s * 0.16 + s * 0.012, seat + s * 0.30),
                  rect(min(x - d * s * 0.17, x + d * s * 0.12), seat + s * 0.015, max(x - d * s * 0.17, x + d * s * 0.12), seat + s * 0.045),
                  rect(x + d * s * 0.10 - s * 0.01, seat + s * 0.03, x + d * s * 0.10 + s * 0.01, seat + s * 0.30)), '#1a1414', bv=0.003, sh=0.2, ol=0.4)
    shp(cv, sline([hip, knee, foot], s * 0.10), darken(col, 0.15), bv=0.006, gloss=0.2, sh=0.25, ol=0.55)
    shp(cv, ell(foot[0] + d * s * 0.04, foot[1], s * 0.06, s * 0.025), '#0e0c0c', bv=0.004, gloss=0.4, sh=0, ol=0.5)
    if pose == 'hands_head':
        sh_ = (x + d * s * 0.14, seat - s * 0.38)
        head_ = (x + d * s * 0.30, seat - s * 0.40)
        elbow = (x + d * s * 0.36, seat - s * 0.14)
        hand = (x + d * s * 0.36, seat - s * 0.40)
    else:
        sh_ = (x + d * s * 0.02, seat - s * 0.45)
        head_ = (x + d * s * 0.08, seat - s * 0.58)
        elbow = (x + d * s * 0.24, seat - s * 0.30)
        hand = (x + d * s * 0.50, seat - s * 0.30)
    tor = line([hip, sh_], s * 0.20)
    shp(cv, tor, col, bv=0.01, gloss=0.25, sh=0.3, ol=0.55)
    hr = s * 0.075
    shp(cv, ell(head_[0], head_[1], hr * 1.02, hr * 1.1), skin, bv=hr * 0.5, gloss=0.25, sh=0, ol=0.5, ow=0.004)
    shp(cv, ell(head_[0] - d * hr * 0.25, head_[1] - hr * 0.35, hr * 0.95, hr * 0.75) * band(-1, head_[1] + hr * 0.05), hair, bv=hr * 0.3,
        gloss=0.4, sh=0, ol=0.45, ow=0.003)
    arm = sline([(sh_[0] + d * s * 0.02, sh_[1] + s * 0.02), elbow, hand], s * 0.075)
    shp(cv, arm, col, bv=0.008, gloss=0.25, sh=0.25, ol=0.55)
    shp(cv, ell(hand[0], hand[1], s * 0.035, s * 0.04), skin, bv=0.005, gloss=0.2, sh=0.15, ol=0.5)
    shp(cv, line([(elbow[0] + (hand[0] - elbow[0]) * 0.72, elbow[1] + (hand[1] - elbow[1]) * 0.72),
                  (elbow[0] + (hand[0] - elbow[0]) * 0.8, elbow[1] + (hand[1] - elbow[1]) * 0.8)], s * 0.08), shirt, bv=0.003, sh=0, ol=0.4)
    allm = union(tor, arm, ell(head_[0], head_[1], hr))
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return hand


@reg
def hz_sr_chess_machine_done():
    cv = Canvas(5108)
    rng = cv.rng
    cv.fill(vgrad('#0a0810', '#040306', 0.0, 1.0))
    # the dark velvet curtain behind the stage, faintly lit by spill
    cur = rect(0.06, 0.06, 0.94, 0.56)
    folds = 0.55 + 0.45 * np.sin(XN * 2 * math.pi / 0.06 + noise(rng, 6, 2) * 2.0)
    cv.over(np.clip(vgrad('#1a0610', '#4a1426', 0.06, 0.56) * folds[..., None], 0, 1), cur)
    cv.mul(cur * np.clip(np.abs(XN - 0.5) / 0.45, 0, 1), 0.7)
    # the stage
    stg = poly([(0.04, 0.565), (0.96, 0.565), (1.0, 0.62), (0.0, 0.62)])
    cv.over(vgrad('#3a2c24', '#1a1410', 0.565, 0.62), stg)
    cv.over('#0c0a08', rect(0.0, 0.62, 1.0, 0.68))
    # one hard spotlight from above
    light_beam(cv, (0.50, -0.05), 90, 13.5, 0.75, '#fff0d6', a=0.30, fade=0.25, bl=0.015)
    dust = np.clip((noise(rng, 30, 2) - 0.5) * 3, 0, 1) * blur(cone((0.50, -0.05), 90, 13.5, 0.7), 0.02)
    cv.add('#fff4e0', dust * 0.12)
    cv.add('#fff2d8', blur(ell(0.50, 0.585, 0.25, 0.028), 0.012) * 0.55)
    # the table, the board and the monitor showing the machine's move
    lit = ('#fff2d8', 0.0, -1.0, 0.7)
    seated_profile(cv, 0.255, 0.515, 0.30, '#22242c', d=1, pose='hands_head', skin='#d8a882', hair='#3a2618', lit=lit)
    hand = seated_profile(cv, 0.745, 0.515, 0.28, '#3a3c44', d=-1, pose='reach', skin='#c89070', hair='#16120e', lit=lit)
    shp(cv, rect(0.375, 0.47, 0.39, 0.585), '#1c1410', bv=0.003, sh=0.3, ol=0.5)
    shp(cv, rect(0.61, 0.47, 0.625, 0.585), '#1c1410', bv=0.003, sh=0.3, ol=0.5)
    shp(cv, poly([(0.36, 0.452), (0.64, 0.452), (0.65, 0.478), (0.35, 0.478)]), '#3a2618', bv=0.004, gloss=0.4, sh=0.3, ol=0.55)
    cv.add('#fff2d8', poly([(0.36, 0.452), (0.64, 0.452), (0.65, 0.462), (0.35, 0.462)]) * 0.25)
    B = chessboard(cv, [(0.44, 0.452), (0.56, 0.452), (0.565, 0.466), (0.435, 0.466)], light='#efe0c0', dark='#5a3420', frame='#2a1810')
    for (u, v, c, h_) in ((0.2, 0.3, '#f2ead8', 0.016), (0.4, 0.6, '#f2ead8', 0.02), (0.7, 0.2, '#1a1614', 0.018), (0.55, 0.7, '#1a1614', 0.022),
                          (0.85, 0.5, '#f2ead8', 0.016), (0.1, 0.8, '#1a1614', 0.018)):
        x_, y_ = B(u, v)
        piece(cv, x_, y_, h_, c, 'pawn' if h_ < 0.02 else 'king', lit=('#fff2d8', 0, -1, 0.6))
    piece(cv, hand[0] - 0.004, hand[1] + 0.012, 0.022, '#1a1614', 'queen', lit=('#fff2d8', 0, -1, 0.6))
    # the monitor on its stand, turned toward the champion
    shp(cv, rect(0.585, 0.405, 0.595, 0.452), '#2a2a2e', bv=0.002, sh=0.2, ol=0.5)
    mon = poly([(0.56, 0.335), (0.64, 0.325), (0.645, 0.41), (0.565, 0.415)])
    shp(cv, mon, '#2e3036', bv=0.008, gloss=0.4, sh=0.3, ol=0.55)
    scr = [(0.567, 0.345), (0.625, 0.338), (0.628, 0.398), (0.571, 0.403)]
    cv.glow(poly(scr), '#5aa8ff', 0.04, 0.6)
    Bs = chessboard(cv, scr, light='#bfe0ff', dark='#2a5aa8', frame='#10203a')
    hq = [Bs(5 / 8, 2 / 8), Bs(6 / 8, 2 / 8), Bs(6 / 8, 3 / 8), Bs(5 / 8, 3 / 8)]
    cv.over('#ffe84a', poly(hq) * 0.9)
    cv.add('#7ab8ff', blur(ell(0.60, 0.37, 0.1, 0.08), 0.03) * 0.15)
    # the silent audience in the dark
    for (yb, ss, n_, sb) in ((0.775, 0.10, 11, 0.745), (0.875, 0.17, 8, 0.825)):
        xs = [(i + 0.5) / n_ for i in range(n_)]
        crowd_row(cv, xs, yb, ss, ('#141218', '#18141a', '#121416'), rng, arms=(5, 20), hats=0.0, jit=0.02, sh=0.1, skin=('#1e1814',),
                  lit=[('#e8d8c0', 0.0, -1.0, 0.45)])
        seats = union(rect(-0.05, sb, 1.05, yb + 0.05), ells([(x_, sb, 0.5 / n_ * 0.85, ss * 0.06) for x_ in xs]))
        cv.shape(seats, '#0c0a0c', bevel=0.004, gloss=0.2, shadow=0.2, outline=0.4)
        cv.add('#5a4a40', np.clip(seats - shift(seats, 0, 0.004), 0, 1) * 0.5)
    xs = [0.03, 0.18, 0.33, 0.48, 0.63, 0.78, 0.93]
    crowd_row(cv, xs, 1.22, 0.34, ('#0e0c10', '#121014', '#100e10'), rng, arms=(5, 20), hats=0.0, jit=0.02, sh=0.2, skin=('#16120e',),
              lit=[('#e8d8c0', 0.0, -1.0, 0.4)])
    return fin(cv, vig=0.45)


def _l3(L):
    lx, ly, lz = L
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    return lx / n, ly / n, lz / n


def lit_cyl(cv, p0, p1, r, col, L, amb=0.05, spec=0.3, ol=0.5, caps=True):
    """Cylinder (capsule with caps) from p0 to p1, radius r, lit from direction L: one side bright, the other dark."""
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1e-6
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    s_ = ((XN - x0) * nx + (YN - y0) * ny) / r
    m = line([p0, p1], 2 * r, soft=1.0, round_caps=caps)
    lx, ly, lz = _l3(L)
    sc = np.clip(s_, -1, 1)
    nz = np.sqrt(1 - sc * sc)
    lam = np.clip(sc * (nx * lx + ny * ly) + nz * lz, 0, 1)
    c = C(col) * (amb + (1 - amb) * lam)[..., None] + (lam ** 14 * spec)[..., None]
    if ol:
        outl(cv, m, ol)
    cv.over(np.clip(c, 0, 1), m)
    return m


def solar_wing(cv, c, ang, length, width, L, col='#22408a', frame='#9aa4b0'):
    """Flat solar panel centred on c, long axis at ang degrees (clockwise on screen); brightness from how it faces L."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pts = [(c[0] + ux * length / 2 + nx * width / 2, c[1] + uy * length / 2 + ny * width / 2),
           (c[0] - ux * length / 2 + nx * width / 2, c[1] - uy * length / 2 + ny * width / 2),
           (c[0] - ux * length / 2 - nx * width / 2, c[1] - uy * length / 2 - ny * width / 2),
           (c[0] + ux * length / 2 - nx * width / 2, c[1] + uy * length / 2 - ny * width / 2)]
    m = poly(pts)
    outl(cv, m, 0.55)
    cv.over(col, m)
    gl = Z()
    for k in range(1, 6):
        t = -0.5 + k / 6.0
        gl = union(gl, line([(c[0] + ux * length * t + nx * width / 2, c[1] + uy * length * t + ny * width / 2),
                             (c[0] + ux * length * t - nx * width / 2, c[1] + uy * length * t - ny * width / 2)], 0.0018))
    gl = union(gl, line([(c[0] + ux * length / 2, c[1] + uy * length / 2), (c[0] - ux * length / 2, c[1] - uy * length / 2)], 0.0018))
    cv.over(frame, gl * m * 0.7)
    lx, ly, lz = _l3(L)
    cv.add('#a8c8ff', m * hmask(c[0] - length * 0.5, c[0] + length * 0.5) * max(0.0, -lx) * 0.25)
    cv.add('#ffffff', m * np.clip(1 - np.abs((XN - c[0]) * 0.8 + (YN - c[1]) * 0.6) / (length * 0.12), 0, 1) * 0.35)
    return m


def crewship(cv, x, y, s, ang, L, hull='#e4e6ea', panel='#22408a', window='#ffcf70', thrust=None):
    """Small crewed spacecraft: capsule nose with a lit cockpit window, service module, engine bell, and two wide solar
    wings across it.  (x, y) = middle, s = length, ang = heading in degrees clockwise from +x."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    P = lambda t, k=0.0: (x + ux * s * t + nx * s * k, y + uy * s * t + ny * s * k)
    if thrust is not None:
        tm = poly([P(-0.50, -0.05), P(-0.50, 0.05), P(-0.50 - thrust[1], 0.0)])
        cv.glow(blur(tm, 0.006), thrust[0], 0.015, 0.8)
        cv.add('#ffffff', blur(tm, 0.004) * 0.6)
    solar_wing(cv, P(0.0, 0.0), ang + 90, s * 1.9, s * 0.26, L, col=panel)
    shp(cv, line([P(0.0, -0.95), P(0.0, 0.95)], s * 0.025), '#9aa0a8', bv=0.002, sh=0, ol=0.4)
    bell = poly([P(-0.40, -0.07), P(-0.40, 0.07), P(-0.53, 0.11), P(-0.53, -0.11)])
    shp(cv, bell, '#5a5e66', bv=0.004, gloss=0.5, sh=0.1, ol=0.5)
    lit_cyl(cv, P(-0.40), P(0.12), s * 0.10, '#c8ccd4', L, amb=0.08)
    lit_cyl(cv, P(0.10), P(0.40), s * 0.12, hull, L, amb=0.08)
    nose = ell(*P(0.42), s * 0.10)
    cv.over(np.clip(C(hull) * 0.8, 0, 1), nose)
    win = rot(ell(P(0.44, 0)[0], P(0.44, 0)[1], s * 0.05, s * 0.032), -ang, *P(0.44, 0))
    cv.glow(win, window, 0.02, 0.8)
    shp(cv, win, window, bv=0.003, gloss=0.8, sh=0, ol=0.5, ow=0.003)
    shp(cv, line([P(0.25, -0.12), P(0.25, -0.24)], s * 0.012), '#9aa0a8', bv=0.001, sh=0, ol=0.3)
    shp(cv, ell(*P(0.25, -0.26), s * 0.04), '#e8eaee', bv=0.004, gloss=0.6, sh=0, ol=0.45)
    cv.add('#ff5040', ell(*P(0.0, -0.96), 0.004, soft=1.0))
    cv.add('#50ff70', ell(*P(0.0, 0.96), 0.004, soft=1.0))


def astronaut(cv, x, base, s, d=1, arm=20, arm2=20, stride=0.0, suit='#eceef2', visor='#d8a030', L=(1.0, -0.3, 0.3), lit=None):
    """Astronaut in a white suit: bulky limbs, backpack, round helmet with a gold visor toward d.
    The side away from the light L is shaded.  Returns (mask, front hand, helmet centre)."""
    m, hand = fig(x, base, s, d, arm, arm2, stride=stride, slim=1.55)
    hx, hy, hr = x, base - s * 0.88, s * 0.12
    pk = rrect(x - d * s * 0.20 - s * 0.10, base - s * 0.80, x - d * s * 0.20 + s * 0.10, base - s * 0.42, s * 0.03)
    shp(cv, pk, darken(suit, 0.12), bv=s * 0.03, gloss=0.3, sh=0.25, ol=0.55)
    cv.shape(m, suit, bevel=max(0.004, s * 0.05), depth=1.3, gloss=0.4, shadow=0.25, outline=0.55, ow=0.006)
    cv.mul(m * band(base - s * 0.09, base + 0.01), 0.45)
    cv.mul(m * band(base - s * 0.60, base - s * 0.56), 0.2)
    helm = ell(hx, hy, hr)
    shp(cv, helm, suit, bv=hr * 0.5, gloss=0.5, sh=0, ol=0.55, ow=0.005)
    vz = ell(hx + d * hr * 0.28, hy + hr * 0.05, hr * 0.62, hr * 0.56)
    shp(cv, vz, visor, bv=hr * 0.3, gloss=0.9, sh=0, ol=0.5, ow=0.004)
    cv.add('#ffffff', ell(hx + d * hr * 0.5, hy - hr * 0.2, hr * 0.14, hr * 0.1, soft=1.5) * 0.9)
    allm = union(m, pk, helm)
    lx, ly, lz = _l3(L)
    cv.mul(allm * np.clip(-((XN - x) * lx) / (s * 0.25) + 0.2, 0, 1), 0.45)
    if lit is not None:
        rim(cv, allm, lit[0], lit[1], lit[2], lit[3], 0.006)
    return allm, hand, (hx, hy, hr)


# ============================================================== 9. FOOTPRINTS ON AN ASTEROID - approaching the belt
@reg
def hz_sr_asteroid():
    cv = Canvas(5109)
    rng = cv.rng
    K.space(cv, '#04050c', nstars=80)
    L = (-0.80, -0.55, 0.22)
    glare(cv, 0.13, 0.14, 0.024, '#fff6e0', halo=0.38, a=0.95, spikes=4, slen=0.24, sw=0.004)
    # the asteroid: dark, potato-shaped, cratered and strewn with boulders, hard sunlight on one side
    cx, cy = 0.63, 0.60
    m = blob(cx, cy, 0.34, 0.21, rng, n=16, jit=0.10, ang=-26)
    craters = []
    for _ in range(12):
        a_, d_ = rng.random() * 6.283, rng.random() ** 0.6 * 0.8
        x_ = cx + math.cos(a_) * d_ * 0.30 * 0.9
        y_ = cy + math.sin(a_) * d_ * 0.18 * 0.9
        craters.append((x_, y_, 0.015 + 0.04 * rng.random() ** 2, 0.35))
    craters.append((cx - 0.06, cy - 0.04, 0.07, 0.3))
    boulders = [(cx + (rng.random() - 0.5) * 0.55, cy + (rng.random() - 0.5) * 0.32, 0.004 + 0.009 * rng.random()) for _ in range(60)]
    rock_body(cv, m, '#7a6e62', L, rng, amb=0.03, dome=0.9, bump=0.12, bscale=10, craters=craters, boulders=boulders, albedo=0.35,
              ascale=8, spec=0.18)
    rim(cv, m, '#fff2d8', -0.8, -0.6, 0.55, 0.004)
    # the small crewed ship closing in, cockpit lit
    crewship(cv, 0.24, 0.40, 0.17, 24, L, thrust=('#9fd8ff', 0.05))
    return fin(cv)


# ============================================================== 10. FOOTPRINTS ON AN ASTEROID - the first step
@reg
def hz_sr_asteroid_done():
    cv = Canvas(5110)
    rng = cv.rng
    cv.fill(vgrad('#010206', '#05060e'))
    K.stars(cv, 150)
    # the sun rising over the jagged rim of a tiny world
    sx, sy = 0.80, 0.676
    glare(cv, sx, sy, 0.03, '#fff2d0', halo=0.45, a=0.95, spikes=3, slen=0.4, sw=0.005)
    gcx, gcy, gr = 0.46, 1.36, 0.75
    pts = []
    for i in range(121):
        t = math.radians(190 + 160 * i / 120.0)
        rr = gr + (rng.random() - 0.5) * 0.008 + (0.014 * rng.random() if rng.random() < 0.2 else 0)
        pts.append((gcx + rr * math.cos(t), gcy + rr * math.sin(t)))
    pts += [(1.2, 1.2), (-0.2, 1.2)]
    gm = poly(pts, soft=1.0)
    L = (0.92, -0.28, 0.25)
    craters = [(0.18, 0.88, 0.08, 0.25), (0.72, 0.92, 0.10, 0.2), (0.80, 0.76, 0.05, 0.3), (0.58, 0.70, 0.04, 0.3)]
    boulders = []
    for _ in range(60):
        bx_, by_ = rng.random(), 0.62 + 0.36 * rng.random() ** 1.3
        if math.hypot(bx_ - gcx, by_ - gcy) > gr - 0.01:
            continue
        if abs(bx_ - 0.42) < 0.09 and by_ > 0.74:
            continue
        boulders.append((bx_, by_, 0.004 + 0.016 * rng.random() ** 1.5))
    rock_body(cv, gm, '#8c8884', L, rng, amb=0.16, dome=0.25, bump=0.16, bscale=7, craters=craters, boulders=boulders, albedo=0.38, spec=0.1)
    cv.add('#ffcf90', gm * np.clip(1 - dist(sx, sy) / 0.6, 0, 1) ** 2 * 0.18)
    # long shadows thrown away from the low sun
    shm = Z()
    for (bx_, by_, br_) in boulders:
        if by_ > 0.6:
            shm = union(shm, poly([(bx_, by_ - br_ * 0.8), (bx_, by_ + br_ * 0.7), (bx_ - br_ * 5, by_ + br_ * 1.0), (bx_ - br_ * 5.5, by_ - br_ * 0.1)]))
    cv.mul(blur(shm, 0.003) * gm, 0.6)
    # the bright rim of the horizon near the sun
    edge = np.clip(gm - shift(gm, 0, 0.006), 0, 1)
    cv.add('#fff2d0', edge * np.clip(1 - dist(sx, sy) / 0.45, 0, 1) * 1.0)
    cv.add('#fff0c8', np.clip(1 - dist(sx, sy) / 0.25, 0, 1) ** 2 * gm * 0.35)
    # the ship hovering nearby, its thrusters puffing
    crewship(cv, 0.21, 0.27, 0.15, -8, (0.9, -0.3, 0.3), thrust=None)
    for (px_, py_) in ((0.20, 0.31), (0.23, 0.31)):
        cv.add('#cfe8ff', blur(poly([(px_ - 0.004, py_), (px_ + 0.004, py_), (px_ + 0.01, py_ + 0.06), (px_ - 0.01, py_ + 0.06)]), 0.006) * 0.5)
    # footprints leading to the first explorer, and her long shadow
    prints = [(0.74 - 0.045 * i + (0.011 if i % 2 else -0.011), 0.915 - 0.0115 * i) for i in range(6)]
    pm_ = ells([(px_, py_, 0.017, 0.0085) for (px_, py_) in prints], soft=1.0) * gm
    cv.over('#a8a49c', blur(line([(0.75, 0.92), (0.48, 0.852)], 0.05), 0.01) * gm * 0.35)
    cv.mul(pm_, 0.85)
    cv.add('#fff0d0', np.clip(shift(pm_, -0.004, 0) - pm_, 0, 1) * 0.7)
    cv.mul(blur(poly([(0.36, 0.83), (0.44, 0.835), (0.10, 0.885), (0.07, 0.86)]), 0.005) * gm, 0.7)
    am, hand, (hx, hy, hr) = astronaut(cv, 0.40, 0.84, 0.30, d=1, arm=10, arm2=88, L=(1.0, -0.3, 0.3),
                                       lit=('#fff2d0', 1.0, -0.3, 0.8))
    # the slender beacon she is planting
    shp(cv, line([(0.468, 0.865), (0.452, 0.50)], 0.007), '#c8ccd4', bv=0.002, gloss=0.6, sh=0.2, ol=0.5)
    rim(cv, line([(0.468, 0.865), (0.452, 0.50)], 0.007), '#fff2d0', 1.0, -0.3, 0.8, 0.003)
    shp(cv, rrect(0.444, 0.485, 0.460, 0.515, 0.004), '#e0e4ea', bv=0.003, gloss=0.6, sh=0, ol=0.5)
    glare(cv, 0.452, 0.48, 0.006, '#ff6a4a', halo=0.06, a=0.9)
    for (gx_, gy_) in ((hand[0], hand[1]), (0.459, 0.624)):
        shp(cv, ell(gx_, gy_, 0.013), '#d8dce2', bv=0.005, gloss=0.4, sh=0.15, ol=0.5)
    return fin(cv)


def methane_boat(cv, x, y, s, d=-1, tilt=0.0, hull='#e8e2d8', stripe='#c8502a', cabin='#3a3e46', beams=True, haze='#c88a3e'):
    """Sleek vessel for the methane seas, in profile, bow toward d: low hull with a raked bow, an enclosed cabin with a
    row of warm windows, a short mast with navigation lights, bow lamps.  (x, y) = waterline middle, s = length,
    tilt = bow-down degrees.  Returns (hull mask, list of light points)."""
    t_ = math.radians(tilt)
    ct, st_ = math.cos(t_), math.sin(t_)

    def P(u, v):
        return (x + d * (u * ct - v * st_) * s, y + (u * st_ + v * ct) * s)

    def Ps(pts):
        return [P(u, v) for (u, v) in pts]

    hm = spoly(Ps([(0.52, -0.075), (0.30, -0.085), (-0.48, -0.085), (-0.52, -0.03), (-0.47, 0.025), (0.28, 0.025), (0.44, 0.0)]), 3)
    cv.shape(hm, hull, bevel=0.01, depth=1.2, gloss=0.5, shadow=0.25, outline=0.55, ow=0.005)
    stp = poly(Ps([(0.50, -0.05), (-0.50, -0.05), (-0.50, -0.032), (0.47, -0.032)])) * hm
    cv.over(stripe, stp * 0.9)
    cab = spoly(Ps([(0.20, -0.085), (0.08, -0.16), (-0.26, -0.165), (-0.34, -0.085)]), 3)
    shp(cv, cab, cabin, bv=0.008, gloss=0.6, sh=0.15, ol=0.55)
    wins = polys([Ps([(u0, -0.135), (u0 + 0.055, -0.135), (u0 + 0.055, -0.105), (u0, -0.105)]) for u0 in (-0.26, -0.18, -0.10, -0.02, 0.06)], soft=0.6)
    cv.glow(wins, '#ffc060', 0.012, 0.8)
    cv.add('#ffe0a0', wins)
    shp(cv, line([P(-0.12, -0.16), P(-0.14, -0.28)], 0.004), '#9aa0a8', bv=0.001, sh=0, ol=0.4, ow=0.002)
    lights = [(P(-0.14, -0.285), '#ffffff'), (P(0.46, -0.06), '#fff4d0'), (P(-0.40, -0.10), '#ff5a3a' if d < 0 else '#5aff7a')]
    for (pt, c) in lights:
        glare(cv, pt[0], pt[1], 0.004, c, halo=0.035, a=0.9)
    if beams:
        bx_, by_ = P(0.48, -0.055)
        ang = 180 + tilt if d < 0 else -tilt
        light_beam(cv, (bx_, by_), ang + 4, 9.0, 0.35, '#fff0c8', a=0.30, fade=1.3, bl=0.01)
    return hm, lights


# ============================================================== 11. THE SEAS OF TITAN - the shore of a methane sea
@reg
def hz_sr_titan_seas():
    cv = Canvas(5111)
    rng = cv.rng
    HZN = 0.47
    cv.fill(vgrad('#3e220c', '#c8843c', 0.0, HZN))
    bands_ = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), (6.0 * U / 640, 60.0 * U / 640))
    bands_ = (bands_ - bands_.mean()) / (bands_.std() + 1e-6)
    cv.over('#e8a858', np.clip(bands_ * 0.5, 0, 1) * 0.35 * smooth(0.0, 0.2, YN))
    cv.add('#ffcf80', np.clip(1 - dist(0.30, 0.26) / 0.35, 0, 1) ** 2 * 0.25)
    # far shore across the sea
    prof = HZN - 0.004 - noise(rng, 6, 3)[0, :] * 0.03 * smooth(0.55, 0.2, XN[0, :])
    fh = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.5) * (YN < HZN + 0.01)
    cv.over('#5a3414', fh * 0.9)
    cv.over('#c8843c', band(HZN - 0.04, HZN + 0.01) * smooth(HZN - 0.04, HZN, YN) * 0.35)
    # the black, mirror-smooth sea holding a dim copy of the sky
    cv.over('#0a0604', band(HZN, 1.05))
    reflect(cv, HZN, HZN, 0.95, k=0.32)
    cv.add('#c8843c', band(HZN, HZN + 0.012) * smooth(HZN + 0.012, HZN, YN) * 0.25)
    rip = lines([((rng.random() * 0.9, y_), (rng.random() * 0.9 + 0.1, y_)) for y_ in np.linspace(HZN + 0.03, 0.78, 12)], 0.0015)
    cv.add('#c8843c', rip * 0.06)
    # icy ground of the near shore, rising to the colony on the right
    shore = poly([(-0.05, 0.875), (0.22, 0.86), (0.42, 0.815), (0.58, 0.71), (0.74, 0.625), (1.05, 0.60), (1.05, 1.05), (-0.05, 1.05)], soft=1.5)
    gtex = vgrad('#a87c4a', '#4a3018', 0.60, 1.0) * (0.85 + 0.3 * noise(rng, 14, 3)[..., None])
    cv.shape(shore, np.clip(gtex, 0, 1), bevel=0.0, gloss=0.0, shadow=0.2, outline=0.4)
    cv.add('#f0c080', np.clip(shore - shift(shore, 0, 0.006), 0, 1) * 0.8)
    # the domed colony
    for (dx_, db, rx_, ry_) in ((0.97, 0.605, 0.06, 0.05), (0.70, 0.64, 0.06, 0.045), (0.85, 0.62, 0.12, 0.10)):
        dm = ell(dx_, db, rx_, ry_) * band(-1, db + 0.002)
        cv.shape(dm, vgrad('#4a3a2c', '#2a2018', db - ry_, db), bevel=0.02, gloss=0.6, shadow=0.3, outline=0.55)
        wl = ells([(dx_ - rx_ * 0.6 + rx_ * 1.2 * rng.random(), db - ry_ * (0.15 + 0.5 * rng.random()), 0.004, 0.003) for _ in range(int(40 * rx_))], soft=0.8)
        cv.add('#ffc870', wl * dm)
        cv.glow(wl * dm, '#ffb050', 0.01, 0.6)
        cv.add('#ffe0b0', ell(dx_ - rx_ * 0.35, db - ry_ * 0.6, rx_ * 0.3, ry_ * 0.15, soft=3.0) * dm * 0.35)
        shp(cv, rect(dx_ - rx_ - 0.01, db - 0.006, dx_ + rx_ + 0.01, db + 0.012), '#5a5048', bv=0.004, gloss=0.3, sh=0.2, ol=0.5)
    shp(cv, line([(0.88, 0.52), (0.88, 0.40)], 0.004), '#6a6058', bv=0.001, sh=0.1, ol=0.4)
    glare(cv, 0.88, 0.395, 0.004, '#ff5a3a', halo=0.04, a=0.9)
    # the slipway running down into the liquid
    ramp = poly([(0.76, 0.692), (0.77, 0.712), (0.29, 0.808), (0.28, 0.788)])
    shp(cv, ramp, '#7a7068', bv=0.004, gloss=0.3, sh=0.3, ol=0.5)
    cv.mul(lines([((0.76, 0.697), (0.285, 0.794)), ((0.765, 0.706), (0.288, 0.802))], 0.002), 0.4)
    cv.over('#0a0604', ramp * smooth(0.36, 0.30, XN) * 0.75)
    # the vessel waiting at the water's edge, lights on
    hm, lights = methane_boat(cv, 0.50, 0.733, 0.30, d=-1, tilt=11, beams=True)
    rs = []
    for ((lx_, ly_), c) in lights:
        cv.add(c, blur(rect(lx_ - 0.003, ly_ + 0.05, lx_ + 0.003, ly_ + 0.20), 0.004) * (1 - shore) * 0.35)
    wr = poly([(0.18, 0.78), (0.42, 0.76), (0.42, 0.90), (0.18, 0.90)])
    cv.add('#ffc060', blur(wr, 0.02) * (1 - shore) * 0.10)
    # rounded ice pebbles on the shore in the foreground
    pb = Z()
    for _ in range(26):
        px_ = 0.40 + 0.65 * rng.random()
        py_ = 0.86 + 0.12 * rng.random()
        r_ = 0.006 + 0.014 * (py_ - 0.84) / 0.14
        pb = union(pb, blob(px_, py_, r_, r_ * 0.62, rng, n=8, jit=0.12))
    cv.shape(pb * shore, '#a07848', bevel=0.008, gloss=0.4, shadow=0.35, outline=0.45, ow=0.003)
    cv.over('#c8843c', band(0.40, 0.66) * smooth(0.40, 0.50, YN) * smooth(0.66, 0.55, YN) * 0.12)
    return fin(cv)


# ============================================================== 12. THE SEAS OF TITAN - sailing the black sea
@reg
def hz_sr_titan_seas_done():
    cv = Canvas(5112)
    rng = cv.rng
    HZN = 0.40
    cv.fill(vgrad('#1e1006', '#9a5822', 0.0, HZN))
    bands_ = ndi.gaussian_filter(rng.random((H, W)).astype(np.float32), (5.0 * U / 640, 70.0 * U / 640))
    bands_ = (bands_ - bands_.mean()) / (bands_.std() + 1e-6)
    cv.over('#c8803c', np.clip(bands_ * 0.5, 0, 1) * 0.3 * smooth(0.0, 0.25, YN))
    cv.add('#ffb860', np.clip(1 - dist(0.74, 0.20) / 0.30, 0, 1) ** 2 * 0.22)
    # the far shore, low on the horizon, with the colony's lights small behind
    prof = HZN - 0.002 - noise(rng, 8, 2)[0, :] * 0.014 * smooth(0.48, 0.30, XN[0, :])
    fh = ndi.gaussian_filter((YN >= prof[None, :]).astype(np.float32), 1.0) * (YN < HZN + 0.006) * smooth(0.50, 0.40, XN)
    cv.over('#3a200c', fh * 0.95)
    domes = ells([(0.16, HZN - 0.003, 0.012, 0.008), (0.19, HZN - 0.002, 0.008, 0.006), (0.135, HZN - 0.002, 0.007, 0.005)])
    cv.over('#2a180a', domes * band(-1, HZN))
    colony = [(0.10 + 0.12 * rng.random(), HZN - 0.002 - 0.006 * rng.random(), 0.0018, 0.0018) for _ in range(16)]
    cm = ells(colony, soft=0.8)
    cv.add('#ffc870', cm)
    cv.glow(cm, '#ffb050', 0.008, 0.7)
    # the vast black sea, a dark mirror of the sky
    cv.over('#050302', band(HZN, 1.05))
    reflect(cv, HZN + 0.002, HZN, 1.0, k=0.28)
    for (cx_, cy_, _, _) in colony[::2]:
        cv.add('#ffb050', blur(rect(cx_ - 0.0015, HZN + 0.006, cx_ + 0.0015, HZN + 0.03), 0.002) * 0.4)
    rip = lines([((rng.random() * 0.8, y_), (rng.random() * 0.8 + 0.2, y_)) for y_ in np.linspace(HZN + 0.02, 0.95, 18)], 0.0012)
    cv.add('#9a5822', rip * 0.05)
    # the wake: a faint V opening behind the vessel
    sx_, sy_ = 0.66, 0.635
    wake = union(sline([(sx_, sy_), (0.80, 0.605), (0.98, 0.575)], 0.003), sline([(sx_, sy_ + 0.004), (0.80, 0.665), (0.98, 0.705)], 0.004))
    wake = union(wake, sline([(sx_, sy_ + 0.002), (0.84, 0.638), (0.98, 0.64)], 0.006))
    cv.add('#c8884a', blur(wake, 0.003) * hmask(1.02, sx_) * 0.55)
    # the vessel gliding out, its lights on the black liquid
    hm, lights = methane_boat(cv, 0.555, 0.632, 0.22, d=-1, tilt=0, beams=True)
    for ((lx_, ly_), c) in lights:
        st = blur(rect(lx_ - 0.0035, ly_ + 0.02, lx_ + 0.0035, ly_ + 0.22), 0.004)
        brk = 0.55 + 0.45 * np.sin(YN * 260 + noise(rng, 20, 2) * 6)
        cv.add(c, st * brk * vmask(ly_ + 0.24, ly_ + 0.02) * (YN > 0.645) * 0.45)
    wr = blur(rect(0.47, 0.648, 0.60, 0.70), 0.01)
    cv.add('#ffc060', wr * 0.10)
    cv.over('#a8642a', band(HZN - 0.01, HZN + 0.06) * smooth(HZN - 0.01, HZN + 0.01, YN) * smooth(HZN + 0.06, HZN + 0.02, YN) * 0.25)
    return fin(cv, vig=0.4)


def lit_sphere(cv, cx, cy, r, col, L, amb=0.05, spec=0.35, ol=0.5):
    lx, ly, lz = _l3(L)
    disc = ell(cx, cy, r, soft=1.0)
    dx, dy = (XN - cx) / r, (YN - cy) / r
    dz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lam = np.clip(dx * lx + dy * ly + dz * lz, 0, 1)
    c = C(col) * (amb + (1 - amb) * lam)[..., None] + (lam ** 18 * spec)[..., None]
    if ol:
        outl(cv, disc, ol)
    cv.over(np.clip(c, 0, 1), disc)
    return disc


def fusion_ship(cv, p0, p1, L, hull='#c8ccd4', amb=0.06, firing=False, rimc=None, rng=None):
    """Long fusion-drive ship from the drive end p0 to the bow p1: magnetic nozzle, shadow shield, a truss spine with
    propellant spheres, two radiator wings, the crew section with a spin ring and lit windows at the bow.
    Returns (P(t, k) mapping, heading in degrees)."""
    x0, y0 = p0
    x1, y1 = p1
    Ls = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / Ls, (y1 - y0) / Ls
    nx, ny = -uy, ux
    ang = math.degrees(math.atan2(uy, ux))

    def P(t, k=0.0):
        return (x0 + ux * Ls * t + nx * Ls * k, y0 + uy * Ls * t + ny * Ls * k)

    allm = []
    for sg in (-1, 1):
        rad = poly([P(0.50, sg * 0.018), P(0.77, sg * 0.018), P(0.73, sg * 0.125), P(0.54, sg * 0.125)])
        outl(cv, rad, 0.5)
        cv.over('#283040', rad)
        rl = lines([(P(0.50 + 0.035 * i, sg * 0.018), P(0.535 + 0.03 * i, sg * 0.125)) for i in range(1, 8)], 0.0018)
        cv.over('#4a5a74', rl * rad)
        allm.append(rad)
    lit_cyl(cv, P(0.05), P(0.86), Ls * 0.011, '#8a909a', L, amb=0.12, spec=0.2, ol=0.4)
    lat = lines([(P(0.08 + 0.04 * i, -0.011), P(0.10 + 0.04 * i, 0.011)) for i in range(18)], 0.0015)
    cv.mul(lat * line([P(0.05), P(0.86)], Ls * 0.024), 0.35)
    for t in (0.20, 0.31, 0.42):
        allm.append(lit_sphere(cv, *P(t), Ls * 0.052, hull, L, amb=amb, spec=0.4))
    noz = poly([P(0.0, -0.065), P(0.0, 0.065), P(0.045, 0.028), P(0.045, -0.028)])
    shp(cv, noz, '#4a4e58', bv=0.004, gloss=0.5, sh=0, ol=0.55)
    if firing:
        cv.add('#cfeeff', noz * 0.5)
    shield = rot(ell(*P(0.07), Ls * 0.012, Ls * 0.085), -ang, *P(0.07))
    allm.append(shield)
    shp(cv, shield, '#a8acb4', bv=0.004, gloss=0.5, sh=0, ol=0.55)
    lit_cyl(cv, P(0.82), P(1.0), Ls * 0.036, hull, L, amb=amb, spec=0.35)
    ringm = rot(ring(*P(0.87), Ls * 0.02, Ls * 0.10, Ls * 0.014), -ang, *P(0.87))
    cv.shape(ringm, hull, bevel=0.004, gloss=0.5, shadow=0.1, outline=0.5, ow=0.003)
    wins = ells([(P(0.83 + 0.025 * i, 0.012)[0], P(0.83 + 0.025 * i, 0.012)[1], 0.0028, 0.0028) for i in range(7)], soft=0.8)
    cv.add('#ffd27a', wins)
    cv.glow(wins, '#ffb050', 0.008, 0.7)
    dish = rot(ell(*P(0.94, 0.065), Ls * 0.012, Ls * 0.04), -ang - 25, *P(0.94, 0.065))
    shp(cv, line([P(0.94, 0.03), P(0.94, 0.06)], 0.003), '#8a909a', bv=0.001, sh=0, ol=0.3)
    shp(cv, dish, '#e0e4ea', bv=0.004, gloss=0.6, sh=0, ol=0.5)
    allm.append(line([P(0.0), P(1.0)], Ls * 0.07))
    if rimc is not None:
        lx, ly, _ = _l3(L)
        rim(cv, union(*allm), rimc, lx, ly, 0.6, 0.005)
    return P, ang


# ============================================================== 13. TO THE OORT CLOUD - leaving the sun behind
@reg
def hz_sr_oort_cloud():
    cv = Canvas(5113)
    rng = cv.rng
    cv.fill(vgrad('#010208', '#05081a', 0.0, 1.0))
    K.stars(cv, 70)
    # the sun, now only a bright star far behind
    glare(cv, 0.12, 0.655, 0.007, '#fff2d8', halo=0.09, a=0.95, spikes=2, slen=0.06, sw=0.003)
    p0, p1 = (0.43, 0.535), (0.90, 0.215)
    ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    # the brilliant blue-white drive flame, pointing home
    back = ang + 180
    light_beam(cv, p0, back, 6.0, 0.95, '#3a88ff', a=0.45, fade=0.8, bl=0.02)
    light_beam(cv, p0, back, 3.0, 0.90, '#7ac0ff', a=0.75, fade=0.7, bl=0.01)
    light_beam(cv, p0, back, 1.3, 0.85, '#dff4ff', a=1.0, fade=0.75, bl=0.005, core=1.0)
    br = math.radians(back)
    for k, dd in enumerate((0.05, 0.11, 0.18, 0.26, 0.35)):
        ex, ey = p0[0] + math.cos(br) * dd, p0[1] + math.sin(br) * dd
        cv.add('#ffffff', rot(ell(ex, ey, 0.014 - 0.002 * k, 0.005), -back, ex, ey) * (0.8 - 0.13 * k))
    glare(cv, p0[0] - 0.005, p0[1] + 0.004, 0.014, '#cfeeff', halo=0.24, a=1.0, spikes=2, slen=0.12, sw=0.004)
    # the ring station left behind
    K.ring_station(cv, 0.76, 0.80, s=0.24, tilt=-12, col='#5a6270', lights='#ffd890', glowc='#10203a')
    cv.add('#5aa0ff', blur(ell(0.68, 0.79, 0.05, 0.04), 0.02) * 0.3)
    # the long fusion ship pulling away
    L = (-0.65, 0.6, 0.45)
    fusion_ship(cv, p0, p1, L, hull='#c4ccd8', amb=0.05, firing=True, rimc='#9fd8ff')
    return fin(cv, vig=0.35)


# ============================================================== 14. TO THE OORT CLOUD - beside a comet at the edge
@reg
def hz_sr_oort_cloud_done():
    cv = Canvas(5114)
    rng = cv.rng
    cv.fill(vgrad('#010206', '#03040c', 0.0, 1.0))
    # the Milky Way across a sky of countless stars
    a = math.radians(-38)
    dl = np.abs((XN - 0.5) * math.sin(a) - (YN - 0.42) * math.cos(a))
    mw = np.exp(-(dl / 0.13) ** 2) * (0.45 + 0.8 * noise(rng, 7, 4))
    cv.add('#36445e', np.clip(mw, 0, 1) * 0.5)
    cv.mul(np.exp(-(dl / 0.03) ** 2) * np.clip((noise(rng, 10, 3) - 0.45) * 3, 0, 1), 0.4)
    K.stars(cv, 150)
    dust = [(rng.random(), rng.random(), 0.0011 + 0.0012 * rng.random(), 0) for _ in range(900)]
    dust = [(x_, y_, r_, r_) for (x_, y_, r_, _) in dust if math.exp(-((abs((x_ - 0.5) * math.sin(a) - (y_ - 0.42) * math.cos(a))) / 0.14) ** 2) > rng.random() * 0.9]
    cv.add('#dfe6f4', ells(dust, soft=0.6) * 0.75)
    # the sun: one bright star among the others
    glare(cv, 0.16, 0.18, 0.008, '#fff4dc', halo=0.10, a=0.9, spikes=2, slen=0.07, sw=0.003)
    # the comet nucleus: a mountain of dark ice and dust, silver where the faint sunlight grazes it
    cx, cy = 0.36, 0.82
    m = blob(cx, cy, 0.52, 0.36, rng, n=20, jit=0.10, ang=-12)
    icy = np.clip((noise(rng, 9, 3) - 0.55) * 4, 0, 1)
    tint = full3('#2c2c32') * (1 - icy[..., None]) + full3('#9aa8b8') * icy[..., None]
    craters = [(cx - 0.08, cy - 0.20, 0.06, 0.3), (cx + 0.18, cy - 0.18, 0.045, 0.35), (cx - 0.25, cy - 0.06, 0.05, 0.3), (cx + 0.05, cy - 0.02, 0.08, 0.2)]
    boulders = [(cx + (rng.random() - 0.5) * 0.8, cy - 0.30 + rng.random() * 0.4, 0.004 + 0.008 * rng.random()) for _ in range(34)]
    Ln = (-0.62, -0.58, 0.22)
    rock_body(cv, m, '#2c2c32', Ln, rng, amb=0.02, dome=0.8, bump=0.22, bscale=8, craters=craters, boulders=boulders, albedo=0.3,
              spec=0.3, tint=tint)
    cv.add('#e4ecf8', blur(np.clip(m - shift(m, 0.006, 0.008), 0, 1), 0.002) * 0.75)
    # faint jets of gas glinting off the sunlit limb
    for (jx, jy, ln_, a_) in ((0.12, 0.575, 0.28, 0.18), (0.28, 0.49, 0.32, 0.22), (0.47, 0.485, 0.24, 0.14)):
        ja = math.degrees(math.atan2(0.18 - jy, 0.16 - jx)) + 10
        light_beam(cv, (jx, jy), ja, 6.0, ln_, '#cfe0f2', a=a_, fade=1.1, bl=0.012)
        sparkles(cv, 6, jx - 0.03, jy - 0.04, jx + 0.01, jy, '#ffffff', 0.001, 0.0025, 0.8, glow=0.3)
    # the crew's ship floating beside it, its floodlight on the ice
    L = (-0.6, -0.6, 0.4)
    P, ang = fusion_ship(cv, (0.90, 0.21), (0.60, 0.32), L, hull='#c8ced8', amb=0.08, rimc='#dfe8f4')
    bx_, by_ = P(1.0)
    light_beam(cv, (bx_, by_), 122, 7.0, 0.32, '#ffe8c0', a=0.24, fade=1.0, bl=0.012)
    hx_, hy_ = bx_ + math.cos(math.radians(122)) * 0.25, by_ + math.sin(math.radians(122)) * 0.25
    cv.add('#ffe0b0', blur(ell(hx_, hy_, 0.05, 0.035), 0.015) * m * 0.45)
    return fin(cv, vig=0.35)

