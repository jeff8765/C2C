"""Horizons round 7 "Tapestry", batch TD - the thread "the Deep": going farther and staying longer.

Ocean worlds, closed ecosystems, beamed propulsion, self-replicating machines, launch loops, statites, planetary
sunshades, generation ships, gravitational lensing.
  9 technology emblems  fin(cv, 'azure')            (one object, large, on a calm backdrop)
 11 buildings           by body: orbital / cislunar 'steel', Mars / Venus / Titan / Jupiter 'copper', deep space 'violet'
  5 World Wonders       fin(cv, 'gold', 'gold')     icon + splash from ONE scene function
  1 National Wonder     fin(cv, 'silver', 'silver') icon + splash (the British Interplanetary Society, London)
Sister batch of TO ("the Orbit"): same black skies and hard one-sided light, different motifs.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import glowdot, blade, ells, rects
from icons_r2_fw_a import lines as flines, polys as fpolys, bez as qbez
from icons_r3_oh import ball, glint, flare, shrink, lumpy
from icons_r3_oh import bez as cbez
from icons_r6_outbound import starfield, orb, rock_field, sunstar, rotf, mw, bowl, human, milkyway
from icons_r7_to import lp, stadium, E_pt, arrow_arc, truss, cylv, earth_field

ICON = (MODE == 'icon')


# ============================================================== helpers
def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def quad_pt(c, u, v):
    """Point (u, v) in 0..1 of the quad c = [top-left, top-right, bottom-right, bottom-left]."""
    return lerp(lerp(c[0], c[1], u), lerp(c[3], c[2], u), v)


def dist(cx, cy):
    return np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2)


def local_uv(cx, cy, ang):
    """Local (u, v) coordinates of every pixel for the frame rotf(cx, cy, ang)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = XN - cx, YN - cy
    return dx * ca - dy * sa, dx * sa + dy * ca


def cyl_field(col, cx, cy, ang, D, amb=0.22, spec=0.4):
    """Colour field of a cylinder lying along screen angle ang, lit from the screen top."""
    _, v = local_uv(cx, cy, ang)
    t = np.clip(v / (D / 2.0), -1, 1)
    nz = np.sqrt(np.clip(1 - t * t, 0, 1))
    lam = np.clip(-0.62 * t + 0.78 * nz, 0, 1)
    hi = np.clip(1 - np.abs(t + 0.45) / 0.18, 0, 1) ** 2
    return np.clip(C(col) * (amb + (1 - amb) * lam)[..., None] + spec * hi[..., None], 0, 1)


def ray(cv, p0, p1, w, col, core='#ffffff', k=0.9, g=2.5):
    """A beam of light from p0 to p1: glow, coloured body, white core."""
    m = line([p0, p1], w, soft=1.0)
    cv.glow(m, col, w * g, k)
    cv.add(col, m * k)
    cv.add(core, line([p0, p1], w * 0.4, soft=1.0) * k * 0.75)
    return m


def wedge_light(cv, p, q0, q1, col, k=0.3, b=0.01):
    """Soft additive light wedge from point p to the segment q0-q1."""
    m = poly([p, q0, q1], soft=2.0)
    cv.add(col, blur(m, b) * k)
    return m


def qsail(cv, c, col='#dde4ec', boom='#7c848e', ow=None, sheen=0.5, lit=1.0, seams=0, bw=None):
    """Square sail with corner points c = [tl, tr, br, bl]: graded film, sheen, seams and two diagonal booms."""
    m = poly(c)
    x0 = min(p[0] for p in c)
    x1 = max(p[0] for p in c)
    size = max(1e-3, x1 - x0)
    g = hgrad(lighten(col, 0.3), darken(col, 0.38), x0, x1) * lit
    cv.shape(m, np.clip(g, 0, 1), bevel=0, gloss=0, shadow=0, outline=0.5, ow=ow or mw(0.008, 0.003), grad=0)
    cx = sum(p[0] for p in c) / 4.0
    cy = sum(p[1] for p in c) / 4.0
    cv.add('#ffffff', m * np.clip(1 - dist(cx - size * 0.16, cy - size * 0.1) / (size * 0.55), 0, 1) * sheen)
    if seams:
        sm = Z()
        for i in range(1, seams):
            t = i / float(seams)
            sm = union(sm, line([quad_pt(c, t, 0), quad_pt(c, t, 1)], mw(0.005, 0.0016), soft=1.0))
        cv.mul(sm * m, 0.22)
    bw = bw or mw(0.009, max(0.0018, size * 0.018))
    cv.shape(flines([[c[0], c[2]], [c[1], c[3]]], bw), boom, bevel=0, gloss=0, shadow=0, outline=0.3, ow=mw(0.006, 0.002))
    return m


def gear_m(cx, cy, r, n=12, depth=0.17, rot0=0.0, hub=0.22, holes=6, hole_r=0.15, hole_at=0.56):
    """Mask of a spur gear with a hub hole and round lightening holes."""
    pts = []
    N = n * 4
    for i in range(N):
        a = rot0 + 2 * math.pi * (i + 0.5) / N
        rr = r if (i % 4) in (1, 2) else r * (1 - depth)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    m = poly(pts)
    if hub:
        m = sub(m, ell(cx, cy, r * hub))
    for j in range(holes):
        a = rot0 + 2 * math.pi * (j + 0.5) / holes
        m = sub(m, ell(cx + r * hole_at * math.cos(a), cy + r * hole_at * math.sin(a), r * hole_r))
    return m


def edge(m, d):
    return np.clip(m - shrink(m, d), 0, 1)


def sun_disc(cv, cx, cy, r, k=1.0, gran=True, corona=0.45):
    """The Sun, close: a granulated gold disc with limb darkening and a corona."""
    d = dist(cx, cy)
    cv.add('#ff9a20', np.clip(1 - (d - r) / (r * corona + 0.05), 0, 1) ** 2.2 * (d > r * 0.98) * 0.85 * k)
    disc = ell(cx, cy, r, soft=1.0)
    mu = np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1))
    col = mix('#ff9a18', '#fff2b0', 1.0) * 0 + C('#ff9e1e') * (1 - mu[..., None]) + C('#fff0a8') * mu[..., None]
    if gran:
        n = noise(cv.rng, 40, 3)
        n2 = noise(cv.rng, 9, 2)
        col = col * (0.84 + 0.22 * n[..., None]) * (0.94 + 0.1 * n2[..., None])
    cv.over(np.clip(col * k, 0, 1), disc)
    return disc


# ============================================================== TECHNOLOGY EMBLEMS (azure, no badge)
def hz_tech_ocean_worlds():
    cv = Canvas(7401)
    top, bot = 0.17, 0.71
    cv.fill(vgrad('#01030a', '#0a1428', 0.0, top))
    starfield(cv, 18, 0.6, big=0, mask=(YN < top - 0.02).astype(np.float32))
    rng = cv.rng
    # the dark ocean
    cv.over(vgrad('#0c3a6a', '#01050d', bot - 0.04, 1.0), band(bot - 0.06, 1.2))
    # the ice shell, its underside gently ragged
    xs = np.linspace(-0.05, 1.05, 40)
    prof = bot + 0.022 * np.sin(xs * 9.0 + 1.0) + 0.01 * np.sin(xs * 23.0)
    icem = poly([(-0.05, top), (1.05, top)] + [(x, y) for x, y in zip(xs, prof)][::-1], soft=1.0)
    n = noise(rng, 9, 3)
    icec = vgrad('#f4fbff', '#5c9ccc', top, bot) * (0.92 + 0.16 * n[..., None])
    cv.over(np.clip(icec, 0, 1), icem)
    st = Z()
    for y in (0.29, 0.41, 0.53, 0.62):
        pts = [(x, y + 0.012 * math.sin(x * 11 + y * 40)) for x in np.linspace(-0.05, 1.05, 30)]
        st = union(st, line(pts, 0.008, soft=1.5))
    cv.over('#3a78b0', st * icem * 0.35)
    cv.add('#ffffff', shift(st, 0, -0.008) * icem * 0.3)
    cv.add('#ffffff', band(top, top + 0.012) * 0.8)
    # the refrozen shaft above the probe and its cable
    cv.over('#b8e0fa', rect(0.47, top, 0.53, 0.27) * 0.6)
    cv.shape(line([(0.5, top - 0.04), (0.5, 0.26)], 0.012), '#2a3038', bevel=0, shadow=0, outline=0.4)
    # a small tripod on the surface
    cv.shape(flines([[(0.43, top + 0.005), (0.5, top - 0.07), (0.57, top + 0.005)]], 0.014), '#b8bec6', bevel=0.004, gloss=0.4,
             shadow=0, outline=0.6)
    glowdot(cv, 0.5, top - 0.075, 0.012, '#ff6a3a', g=2.5)
    # the meltwater pocket round the hot nose
    pk = ell(0.5, 0.635, 0.105, 0.085, soft=2.0)
    cv.over('#2c78b8', pk * 0.85)
    cv.add('#ff8a30', blur(ell(0.5, 0.64, 0.14, 0.11), 0.03) * 0.45)
    for (x, y, r) in ((0.43, 0.60, 0.012), (0.57, 0.62, 0.01), (0.45, 0.68, 0.008), (0.55, 0.585, 0.008)):
        cv.add('#e8f6ff', np.clip(ell(x, y, r) - ell(x, y, r * 0.55), 0, 1) * 0.7)
    # the probe, nose down
    body = rrect(0.435, 0.25, 0.565, 0.565, 0.025)
    cv.shape(body, cylv('#dfe5ec', 0.435, 0.565, spec=0.5), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.75, grad=0)
    cv.over('#5a626c', rects([(0.435, 0.33, 0.565, 0.343), (0.435, 0.46, 0.565, 0.473)]) * body * 0.8)
    cv.shape(rrect(0.425, 0.24, 0.575, 0.275, 0.01), '#7a828c', bevel=0.008, gloss=0.4, shadow=0, outline=0.6)
    nose = union(rect(0.435, 0.55, 0.565, 0.58), ell(0.5, 0.58, 0.065, 0.085) * (YN > 0.575))
    cv.glow(nose, '#ff8a20', 0.06, 1.0)
    cv.shape(nose, rgrad(0.49, 0.6, 0.09, '#fff2c0', '#e85a10'), bevel=0.02, gloss=0.6, shadow=0, outline=0.7)
    return fin(cv, 'azure')


def hz_tech_closed_ecosystems():
    cv = Canvas(7402)
    K.interior(cv, '#0c1a16', '#3a6450', cx=0.5, cy=0.45)
    cx, cy, r = 0.5, 0.455, 0.245
    for (a0, a1) in ((198, 328), (18, 148)):
        am = arrow_arc(cx, cy, 0.352, 0.352, a0, a1, 0.036)
        cv.shape(am, '#74c850', bevel=0.012, gloss=0.5, shadow=0.35, outline=0.75)
    # the stand
    cv.shape(poly([(cx - 0.10, cy + r + 0.02), (cx + 0.10, cy + r + 0.02), (cx + 0.135, cy + r + 0.075), (cx - 0.135, cy + r + 0.075)]),
             vgrad('#a8784a', '#5a3a1e', cy + r, cy + r + 0.08), bevel=0.012, gloss=0.3, shadow=0.45, outline=0.75)
    gm = ell(cx, cy, r)
    cv.mul(blur(shift(gm, 0.015, 0.02), 0.02), 0.5)
    cv.over(rgrad(cx - 0.06, cy - 0.1, r * 1.3, '#3a7488', '#0c2630'), gm)
    # soil, water and the tree
    sy = cy + 0.065
    soil = gm * (YN > sy)
    n = noise(cv.rng, 30, 2)
    cv.over(np.clip(vgrad('#86582e', '#3a2412', sy, cy + r) * (0.85 + 0.3 * n[..., None]), 0, 1), soil)
    cv.over('#2a1a0c', rects([(cx - 0.2, sy + 0.07, cx + 0.2, sy + 0.08)]) * soil * 0.35)
    pool = ell(cx + 0.09, sy + 0.012, 0.105, 0.036) * gm
    cv.over(vgrad('#6ac4ff', '#1a5aa0', sy - 0.02, sy + 0.05), pool)
    cv.add('#ffffff', ell(cx + 0.06, sy + 0.0, 0.05, 0.007, soft=1.5) * 0.6)
    tx = cx - 0.075
    cv.shape(poly([(tx - 0.018, sy + 0.012), (tx + 0.018, sy + 0.012), (tx + 0.009, sy - 0.10), (tx - 0.009, sy - 0.10)]), '#6a4222',
             bevel=0.006, gloss=0.2, shadow=0, outline=0.65)
    crown = union(ell(tx, sy - 0.15, 0.095, 0.075), ell(tx - 0.065, sy - 0.11, 0.055, 0.05), ell(tx + 0.065, sy - 0.11, 0.055, 0.05),
                  ell(tx + 0.005, sy - 0.215, 0.062, 0.05))
    cv.shape(crown * gm, '#52b040', bevel=0.03, gloss=0.3, shadow=0.25, outline=0.65)
    cv.add('#d8ff9a', np.clip(crown - shift(crown, 0.012, 0.014), 0, 1) * gm * 0.4)
    for gx in (0.33, 0.37, 0.56, 0.66, 0.70):
        cv.shape(flines([[(gx, sy + 0.01), (gx - 0.01, sy - 0.03)], [(gx + 0.01, sy + 0.01), (gx + 0.018, sy - 0.025)]], 0.009) * gm,
                 '#6ac84a', bevel=0, shadow=0, outline=0.4, ow=0.006)
    # the glass
    cv.over('#0a1418', edge(np.clip(blur(gm, 0.004) * 1.5, 0, 1), 0.012) * 0.8)
    cv.add('#d8f4ff', edge(gm, 0.014) * 0.45)
    hl = rot(ell(cx - r * 0.45, cy - r * 0.5, r * 0.32, r * 0.12, soft=3.0), 42, cx - r * 0.45, cy - r * 0.5)
    cv.add('#ffffff', hl * 0.65)
    cv.add('#ffffff', ell(cx + r * 0.55, cy + r * 0.45, r * 0.06, r * 0.04, soft=2.0) * 0.4)
    # the seal at the top
    cv.shape(rrect(cx - 0.05, cy - r - 0.03, cx + 0.05, cy - r + 0.012, 0.012), '#c8a050', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.7)
    return fin(cv, 'azure')


def hz_tech_beamed_propulsion():
    cv = Canvas(7403)
    cv.fill(rgrad(0.2, 0.9, 1.1, '#2a0a0a', '#020204'))
    starfield(cv, 26, 0.7, big=0)
    cx, cy, R, k = 0.58, 0.39, 0.28, 0.62
    # a broad straight beam of red light from below left, filling the back of the sail
    sx0, sy0 = -0.10, 1.10
    bl = line([(sx0, sy0), (cx, cy)], 0.05, soft=2.0)
    ramp = np.clip(1 - dist(cx, cy) / 0.95, 0.25, 1)
    cv.add('#ff1a0a', blur(bl, 0.035) * ramp * 0.8)
    cv.add('#ff3a20', blur(line([(sx0, sy0), (cx, cy)], 0.022, soft=1.5), 0.004) * ramp * 0.9)
    cv.add('#fff0e8', line([(sx0, sy0), (cx, cy)], 0.008, soft=1.5) * ramp * 0.9)
    sm = rot(ell(cx, cy, R, R * k), -40, cx, cy)
    # red light spilling past the rim of the thin film
    cv.glow(sm, '#ff3020', 0.05, 0.7)
    cv.shape(sm, rgrad(cx - 0.10, cy - 0.06, 0.42, '#ffffff', '#8a929e'), bevel=0.008, gloss=0.5, shadow=0, outline=0.8)
    # the film: faint concentric ripples, and the beam glowing through its middle
    cv.mul(rot(ring(cx, cy, R * 0.86, R * k * 0.86, 0.006), -40, cx, cy) * sm, 0.15)
    cv.add('#ff4a30', sm * np.clip(1 - dist(cx - 0.03, cy + 0.03) / 0.22, 0, 1) * 0.75)
    cv.add('#ffffff', rot(ell(cx - R * 0.42, cy - R * k * 0.2, R * 0.28, R * k * 0.16, soft=3.0), -40, cx, cy) * sm * 0.6)
    cv.add('#ffe0d8', edge(sm, 0.012) * 0.55)
    # the small payload riding at the centre
    ball(cv, cx + 0.012, cy - 0.012, 0.03, '#e8ecf0', ol=0.75)
    glint(cv, cx + 0.002, cy - 0.022, 0.028, '#ffffff', 0.7)
    return fin(cv, 'azure')


def hz_tech_self_replicating_machines():
    cv = Canvas(7404)
    K.interior(cv, '#101318', '#3e4652', cx=0.42, cy=0.58)
    bx, by, br = 0.40, 0.585, 0.30
    big = gear_m(bx, by, br, n=12, rot0=0.12)
    cv.shape(big, agrad('#dde2e8', '#56606a', 45), bevel=0.03, gloss=0.5, shadow=0.45, outline=0.8)
    cv.shape(np.clip(ell(bx, by, br * 0.33) - ell(bx, by, br * 0.22), 0, 1), '#8a929c', bevel=0.012, gloss=0.5, shadow=0, outline=0.6)
    # the bud: the same gear, smaller, growing out of the rim at the upper right
    ua = math.radians(45)
    jd = br * 0.93
    jx, jy = bx + jd * math.cos(ua), by - jd * math.sin(ua)
    sr = 0.15
    sx, sy = bx + (br + sr * 0.8) * math.cos(ua), by - (br + sr * 0.8) * math.sin(ua)
    bud = gear_m(sx, sy, sr, n=12, rot0=0.12)
    proj = (XN - jx) * math.cos(ua) - (YN - jy) * math.sin(ua)
    front = 0.20
    solid = bud * np.clip((front - proj) * U / 2.0, 0, 1)
    cv.glow(ell(jx, jy, 0.05), '#ffb030', 0.04, 0.8)
    cv.shape(union(solid, ell(jx + 0.01, jy - 0.01, 0.04) * 0.0), agrad('#e6eaee', '#66707a', 45), bevel=0.018, gloss=0.5, shadow=0.35,
             outline=0.8)
    ghost = edge(bud, 0.012) * np.clip((proj - front) * U / 2.0, 0, 1)
    cv.glow(ghost, '#ffb030', 0.01, 0.6)
    cv.add('#ffc040', ghost * 0.95)
    bf = bud * np.clip(1 - np.abs(proj - front) / 0.012, 0, 1)
    cv.glow(bf, '#ffa020', 0.025, 1.0)
    cv.add('#fff0b0', bf)
    # the joint where the copy grows from the parent
    cv.shape(rot(rrect(jx - 0.03, jy - 0.018, jx + 0.03, jy + 0.018, 0.01), 45, jx, jy), '#c88a30', bevel=0.008, gloss=0.6, shadow=0,
             outline=0.7)
    glowdot(cv, jx, jy, 0.012, '#ffc040', g=3)
    return fin(cv, 'azure')


def hz_tech_launch_loops():
    cv = Canvas(7405)
    cv.fill(vgrad('#01020a', '#0d2250', 0.0, 0.76))
    starfield(cv, 25, 0.7, big=0)
    pcx, pcy, pr = 0.5, 1.90, 1.20
    disc = ell(pcx, pcy, pr, soft=1.0)
    d = dist(pcx, pcy)
    cv.over(vgrad('#1c3c80', '#030918', 0.70, 1.0), disc)
    n = noise(cv.rng, 30, 2)
    cv.add('#ffc860', disc * np.clip((n - 0.68) * 8, 0, 1) * np.clip((YN - 0.74) * 8, 0, 1) * 0.5)
    cv.add('#6ab8ff', np.clip(1 - np.abs(d - pr) / 0.02, 0, 1) * 0.9)
    cv.add('#2a6ad0', np.clip(1 - (d - pr) / 0.07, 0, 1) * (d > pr) * 0.45)

    def surf(x):
        return pcy - math.sqrt(pr * pr - (x - pcx) ** 2)
    H = 0.31
    xs = np.linspace(0.10, 0.90, 80)
    top = [(x, surf(x) - H * (1 - ((x - 0.5) / 0.40) ** 10) ** 0.6) for x in xs]
    for (off, w, col, kk) in ((0.0, 0.03, '#2a8cff', 0.9), (0.022, 0.022, '#1a64d0', 0.75)):
        pts = [(x, y + off * (1 - ((x - 0.5) / 0.40) ** 10)) for (x, y) in top]
        m = line(pts, w, soft=1.0)
        cv.glow(m, col, 0.03, kk)
        cv.shape(m, col, bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
        cv.add('#e8f6ff', line(pts, w * 0.35, soft=1.0) * kk)
    # the turn-around stations at the feet
    for x in (0.10, 0.90):
        y = surf(x)
        cv.shape(poly([(x - 0.045, y + 0.03), (x + 0.045, y + 0.03), (x + 0.03, y - 0.04), (x - 0.03, y - 0.04)]), '#9aa6b4', bevel=0.01,
                 gloss=0.4, shadow=0, outline=0.7)
        glowdot(cv, x, y - 0.045, 0.012, '#9fe0ff', g=3)
    # the capsule riding the top, with its speed streaks
    cxp = 0.58
    cyp = surf(cxp) - H * (1 - ((cxp - 0.5) / 0.40) ** 10) ** 0.6 - 0.05
    for (dy, L) in ((-0.014, 0.20), (0.014, 0.15)):
        cv.add('#bfe6ff', blur(line([(cxp - 0.08, cyp + dy), (cxp - 0.08 - L, cyp + dy)], 0.01, soft=1.0), 0.004) * 0.7)
    pod = poly(stadium(rotf(cxp, cyp, 0), -0.10, 0.10, 0.038))
    cv.shape(pod, vgrad('#ffffff', '#9aa6b4', cyp - 0.038, cyp + 0.038), bevel=0.016, gloss=0.6, shadow=0, outline=0.85)
    cv.over('#203a68', rect(cxp + 0.03, cyp - 0.022, cxp + 0.075, cyp - 0.004) * pod * 0.9)
    return fin(cv, 'azure')


def hz_tech_statites():
    cv = Canvas(7406)
    cv.fill(rgrad(0.22, 0.18, 1.0, '#141a34', '#010206'))
    starfield(cv, 22, 0.6, big=0)
    # the Sun: a yellow dot behind
    cv.glow(ell(0.18, 0.15, 0.03), '#ffcc30', 0.06, 0.9)
    cv.over(rgrad(0.175, 0.145, 0.034, '#fffbe0', '#ffc020'), ell(0.18, 0.15, 0.032))
    # the small blue planet with its polar cap facing up
    px, py, pr = 0.5, 0.835, 0.15
    pf = full3('#2f6ed8')
    nn = noise(cv.rng, 12, 3)
    pf = pf * (0.85 + 0.3 * nn[..., None])
    cap = np.clip((py - pr * 0.55 - YN) / 0.02, 0, 1)
    pf = pf * (1 - cap[..., None]) + C('#f4f8ff') * cap[..., None]
    orb(cv, px, py, pr, pf, light=(-0.55, -0.7, 0.5), amb=0.08, gamma=0.8, atmo='#8fc8ff', atmo_s=0.8)
    # the thread and the payload
    cv.shape(line([(0.505, 0.30), (0.5, 0.55)], 0.008), '#d8dce2', bevel=0, shadow=0, outline=0.4, ow=0.005)
    cv.shape(rrect(0.468, 0.54, 0.532, 0.585, 0.01), '#e0b040', bevel=0.012, gloss=0.6, shadow=0, outline=0.75)
    glowdot(cv, 0.5, 0.596, 0.008, '#ff5a3a', g=3)
    # the sail: a mirror film catching the Sun
    c = [(0.25, 0.25), (0.70, 0.17), (0.78, 0.33), (0.30, 0.42)]
    cv.glow(poly(c), '#fff0b0', 0.035, 0.35)
    qsail(cv, c, col='#f2f6fa', boom='#8a929c', seams=4, sheen=0.8)
    cv.add('#ffe8a0', poly(c) * np.clip(1 - dist(0.36, 0.26) / 0.3, 0, 1) * 0.5)
    cv.add('#fff4c8', edge(poly(c), 0.012) * 0.6)
    glint(cv, 0.40, 0.27, 0.05, '#ffffff', 0.8)
    return fin(cv, 'azure')


def hz_tech_planetary_sunshades():
    cv = Canvas(7407)
    cv.fill('#020205')
    starfield(cv, 18, 0.5, big=0)
    sx, sy, sr = -0.07, 0.50, 0.31
    # sunlight streaming to the right, with the shadow cone of the shade cut out of it
    dcx, dcy = 0.50, 0.49
    px, py, pr = 0.82, 0.50, 0.11
    cone = poly([(dcx, dcy - 0.15), (px + 0.2, py - 0.05), (px + 0.2, py + 0.05), (dcx, dcy + 0.15)], soft=2.0)
    beamband = np.clip(1 - np.abs(YN - 0.5) / 0.38, 0, 1) * np.clip((0.95 - XN) / 0.7, 0, 1)
    cv.add('#ffc850', beamband * (1 - blur(cone, 0.02)) * 0.30)
    d = dist(sx, sy)
    cv.add('#ffa020', np.clip(1 - (d - sr) / 0.3, 0, 1) ** 2 * (d > sr * 0.98) * 0.8)
    cv.over(rgrad(sx + 0.1, sy - 0.06, sr * 1.1, '#fffbe6', '#ffb418'), ell(sx, sy, sr, soft=1.0))
    # the planet, half in shadow
    pf = full3('#2c6ad0') * (0.85 + 0.3 * noise(cv.rng, 14, 3)[..., None])
    pdisc, _ = orb(cv, px, py, pr, pf, light=(-0.9, -0.2, 0.35), amb=0.08, atmo='#8fc8ff', atmo_s=0.8)
    cv.mul(blur(ell(px - 0.01, py, pr * 0.75, pr * 0.95), 0.025) * pdisc, 0.72)
    # the shade: a dark disc seen a little from the side, its rim lit gold
    dm = ell(dcx, dcy, 0.07, 0.175)
    cv.shape(dm, hgrad('#2a2420', '#0a0a0e', dcx - 0.07, dcx + 0.07), bevel=0.018, gloss=0.3, shadow=0, outline=0.8)
    cv.add('#ffc040', np.clip(dm - shift(dm, 0.016, 0.0), 0, 1) * 0.95)
    cv.glow(np.clip(dm - shift(dm, 0.016, 0.0), 0, 1), '#ffb020', 0.02, 0.6)
    cv.shape(ell(dcx + 0.004, dcy, 0.018, 0.03), '#4a4a52', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    return fin(cv, 'azure')


def hz_tech_generation_ships():
    cv = Canvas(7408)
    cv.fill(rgrad(0.6, 0.35, 0.95, '#12285a', '#020514'))
    milkyway(cv, 0.5, 0.5, ang=-38, width=0.24, strength=0.16)
    starfield(cv, 45, 0.8, big=2)
    cx, cy, ang, L, D = 0.53, 0.53, 24, 0.70, 0.13
    P = rotf(cx, cy, ang)
    u, v = local_uv(cx, cy, ang)
    # the faint trail behind
    tr = poly([P(-L / 2, -D * 0.25), P(-L / 2 - 0.55, -D * 0.04), P(-L / 2 - 0.55, D * 0.04), P(-L / 2, D * 0.25)], soft=2.0)
    cv.add('#a8d0ff', blur(tr, 0.015) * np.clip(1 + (u + L / 2) / 0.5, 0, 1) * 0.6)
    # the habitat ring round the middle: a torus seen nearly edge-on, its back half first
    rc = P(-0.02, 0)
    Rr, kr, tube = 0.20, 0.30, 0.03
    ringm = rot(sub(ell(rc[0], rc[1], Rr * kr + tube, Rr + tube), ell(rc[0], rc[1], max(0.004, Rr * kr - tube * 0.6), Rr - tube)), ang, rc[0], rc[1])
    side = (u - (-0.02)) < 0
    cv.shape(ringm * side, '#8a929c', bevel=0.02, depth=1.3, gloss=0.3, shadow=0, outline=0.75)
    # the engine bell at the stern
    cv.shape(lp(P, [(-L / 2 - 0.01, -D * 0.28), (-L / 2 - 0.07, -D * 0.45), (-L / 2 - 0.07, D * 0.45), (-L / 2 - 0.01, D * 0.28)]),
             '#5a6068', bevel=0.008, gloss=0.4, shadow=0, outline=0.75)
    hull = poly(stadium(P, -L / 2, L / 2, D / 2))
    cv.shape(hull, cyl_field('#c4cad2', cx, cy, ang, D), bevel=0.01, gloss=0.2, shadow=0.3, outline=0.8, grad=0)
    seams = Z()
    for uu in (-0.26, -0.18, 0.14, 0.22):
        seams = union(seams, line([P(uu, -D / 2), P(uu, D / 2)], 0.006, soft=1.0))
    cv.mul(seams * hull, 0.35)
    # spokes from the hull to the ring
    sp = flines([[P(-0.02, -D * 0.4), P(-0.02, -Rr + 0.01)], [P(-0.02, D * 0.4), P(-0.02, Rr - 0.01)]], 0.016)
    cv.shape(sp, '#9aa2ac', bevel=0.004, gloss=0.4, shadow=0, outline=0.7)
    front = ringm * (1 - side)
    cv.shape(front, '#e4e8ec', bevel=0.02, depth=1.4, gloss=0.6, shadow=0.2, outline=0.8)
    wl = []
    for a in np.linspace(-80, 80, 7):
        x, y = rc[0], rc[1]
        px_ = x + math.cos(math.radians(a)) * Rr * kr * math.cos(math.radians(ang)) + math.sin(math.radians(a)) * Rr * math.sin(math.radians(ang))
        py_ = y - math.cos(math.radians(a)) * Rr * kr * math.sin(math.radians(ang)) + math.sin(math.radians(a)) * Rr * math.cos(math.radians(ang))
        wl.append((px_, py_, 0.013, 0.013))
    wm = ells(wl) * front
    cv.glow(wm, '#ffd060', 0.02, 0.8)
    cv.add('#ffe080', wm)
    # the bow shield
    bs = rot(ell(*P(L / 2 + 0.005, 0), 0.022, D * 0.62), ang, *P(L / 2 + 0.005, 0))
    cv.shape(bs, '#9aa2ac', bevel=0.008, gloss=0.5, shadow=0, outline=0.75)
    return fin(cv, 'azure')


def hz_tech_gravitational_lensing():
    cv = Canvas(7409)
    cv.fill(rgrad(0.5, 0.48, 0.8, '#18120a', '#010101'))
    starfield(cv, 18, 0.5, big=0)
    cx, cy, Rr = 0.47, 0.50, 0.19
    d = dist(cx, cy)
    ang = np.arctan2(YN - cy, XN - cx)
    mod = 0.55 + 0.45 * np.cos(2 * (ang + 0.7)) ** 2
    rm = np.clip(1 - np.abs(d - Rr) / 0.024, 0, 1) ** 1.4
    cv.add('#ffb840', blur(rm, 0.025) * 0.9)
    cv.add('#fff4dc', rm * mod)
    cv.over('#000000', ell(cx, cy, 0.088, soft=1.0))
    cv.add('#40342a', np.clip(ell(cx, cy, 0.09) - ell(cx, cy, 0.075), 0, 1) * 0.6)
    # one ray of light: in straight from the left, bent round the mass, down to the focus
    fx, fy = 0.89, 0.66
    y0 = cy - Rr
    pts = [(0.05, y0), (0.36, y0)] + cbez((0.36, y0), (0.47, y0), (0.53, y0 + 0.005), (0.60, y0 + 0.04), 12) + [(fx, fy)]
    m = line(pts, 0.024, soft=1.0)
    cv.glow(m, '#ffc040', 0.03, 0.9)
    cv.shape(m, '#ffd060', bevel=0.006, gloss=0.6, shadow=0, outline=0.5)
    cv.add('#fffbe8', line(pts, 0.009, soft=1.0) * 0.8)
    sunstar(cv, fx, fy, 0.014, col='#ffffff', glow='#ffd070', spikes=4, slen=0.07, sw=0.007, halo=4, strength=1.0, rot0=0)
    # a faint second ray from below, to the same point
    pts2 = [(0.05, cy + Rr), (0.40, cy + Rr), (fx, fy)]
    cv.add('#ffc860', blur(line(pts2, 0.012, soft=1.0), 0.004) * 0.35)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
def hz_cryobot_hangar():
    cv = Canvas(7410)
    # a cold hangar: steel walls, a frosted floor, a hatch in the floor
    cv.fill(vgrad('#2a323c', '#151a22', 0.0, 0.70))
    fl = 0.70
    wall_ribs = rects([(x, 0.0, x + 0.035, fl) for x in (0.08, 0.30, 0.66, 0.88)])
    cv.shape(wall_ribs, '#3e4854', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.6)
    cv.add('#5a7ca0', rect(0.0, 0.0, 1.0, 0.06) * 0.25)
    cv.over(vgrad('#c8d8e6', '#8aa4bc', fl, 1.0), band(fl, 1.2))
    n = noise(cv.rng, 20, 3)
    cv.over('#ffffff', band(fl, 1.2) * np.clip((n - 0.45) * 2.5, 0, 1) * 0.55)
    cv.add('#ffffff', band(fl, fl + 0.008) * 0.5)
    # the hatch in the floor glowing ice-blue below the probe
    hm = ell(0.5, 0.86, 0.17, 0.05)
    cv.shape(ell(0.5, 0.86, 0.19, 0.06), '#6a7684', bevel=0.012, gloss=0.4, shadow=0, outline=0.7)
    cv.over(vgrad('#bfeaff', '#2a7ac0', 0.81, 0.91), hm)
    cv.glow(hm, '#8fe0ff', 0.04, 0.6)
    # the rack: two posts with clamps
    for x in (0.37, 0.63):
        cv.shape(rect(x - 0.022, 0.08, x + 0.022, 0.80), cylv('#8a96a4', x - 0.022, x + 0.022), bevel=0.008, gloss=0.4, shadow=0.35,
                 outline=0.75, grad=0)
    cv.shape(rect(0.33, 0.07, 0.67, 0.12), '#7a8694', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.75)
    # the probe, nose down, its tip glowing
    body = rrect(0.44, 0.13, 0.56, 0.68, 0.025)
    cv.shape(body, cylv('#e2e8ee', 0.44, 0.56, spec=0.55), bevel=0.012, gloss=0.4, shadow=0.35, outline=0.8, grad=0)
    cv.over('#5a626c', rects([(0.44, 0.27, 0.56, 0.285), (0.44, 0.46, 0.56, 0.475)]) * body * 0.8)
    for y in (0.30, 0.52):
        cv.shape(rect(0.355, y - 0.018, 0.645, y + 0.018), '#c8a040', bevel=0.008, gloss=0.5, shadow=0.2, outline=0.7)
    nose = union(rect(0.44, 0.66, 0.56, 0.69), ell(0.5, 0.69, 0.06, 0.08) * (YN > 0.685))
    cv.glow(nose, '#ff8a20', 0.06, 1.0)
    cv.shape(nose, rgrad(0.49, 0.71, 0.085, '#fff2c0', '#e85a10'), bevel=0.018, gloss=0.6, shadow=0, outline=0.75)
    cv.add('#ff9a40', blur(ell(0.5, 0.82, 0.16, 0.04), 0.02) * 0.4)
    # frost puffs on the floor
    for (x, y, r) in ((0.16, 0.80, 0.05), (0.82, 0.78, 0.045), (0.24, 0.93, 0.06), (0.80, 0.94, 0.05)):
        cv.over('#f4fbff', ell(x, y, r, r * 0.35, soft=3.0) * 0.6)
    return fin(cv, 'copper')


def hz_soil_bed_scrubbers():
    cv = Canvas(7411)
    K.interior(cv, '#152028', '#46606c', cx=0.5, cy=0.36)
    # the tray: top face, front face, plenum underneath
    x0, x1, yt, yf, yb = 0.12, 0.88, 0.50, 0.56, 0.80
    tf = poly([(x0 + 0.05, yt - 0.04), (x1 - 0.05, yt - 0.04), (x1, yf), (x0, yf)])
    ff = rect(x0, yf, x1, yb)
    cv.mul(blur(shift(union(tf, ff), 0.02, 0.03), 0.02), 0.5)
    n = noise(cv.rng, 34, 3)
    cv.shape(ff, np.clip(vgrad('#5a3a20', '#2a180c', yf, yb) * (0.8 + 0.4 * n[..., None]), 0, 1), bevel=0.006, gloss=0.1, shadow=0,
             outline=0.75, grad=0)
    cv.over('#8a8478', rect(x0, yb - 0.05, x1, yb) * (0.7 + 0.3 * n) * 0.85)
    peb = ells([(x0 + 0.04 + i * 0.065, yb - 0.025, 0.018, 0.012) for i in range(12)])
    cv.shape(peb * ff, '#a8a090', bevel=0.006, gloss=0.4, shadow=0, outline=0.4, ow=0.006)
    cv.shape(tf, np.clip(vgrad('#7a5432', '#5a3a20', yt - 0.04, yf) * (0.85 + 0.3 * n[..., None]), 0, 1), bevel=0.004, gloss=0.1, shadow=0,
             outline=0.65, grad=0)
    cv.shape(rect(x0 - 0.02, yb, x1 + 0.02, yb + 0.07), vgrad('#a8b0b8', '#5a626c', yb, yb + 0.07), bevel=0.012, gloss=0.4, shadow=0.3,
             outline=0.75)
    cv.over('#2a3038', rects([(x, yb + 0.02, x + 0.02, yb + 0.05) for x in np.arange(x0 + 0.02, x1, 0.045)]) * 0.85)
    # green shoots along the top
    sh = Z()
    rng = cv.rng
    for i in range(16):
        x = x0 + 0.06 + i * (x1 - x0 - 0.12) / 15.0 + (rng.random() - 0.5) * 0.02
        y = yt - 0.01 + (rng.random() - 0.5) * 0.06
        h = 0.05 + 0.04 * rng.random()
        sh = union(sh, blade([(x, y), (x - 0.012, y - h * 0.6), (x - 0.03, y - h)], 0.018, 0.004),
                   blade([(x, y), (x + 0.01, y - h * 0.5), (x + 0.028, y - h * 0.85)], 0.016, 0.004))
    cv.shape(sh, '#62c040', bevel=0.006, gloss=0.4, shadow=0.2, outline=0.6, ow=0.008)
    # pale arrows of air rising through the soil and out above the shoots
    for (x, ph) in ((0.30, 0.0), (0.50, 1.6), (0.70, 3.1)):
        pts = [(x + 0.025 * math.sin(t * 9 + ph), 0.92 - t * 0.66) for t in np.linspace(0, 1, 24)]
        shaft = line(pts[:-3], 0.024, soft=1.0)
        tip = pts[-1]
        hd = poly([(tip[0], tip[1] - 0.03), (tip[0] - 0.045, tip[1] + 0.05), (tip[0] + 0.045, tip[1] + 0.05)])
        am = union(shaft, hd)
        inside = union(tf, ff)
        cv.add('#bfe8ff', am * inside * 0.45)
        cv.shape(am * (1 - inside), '#bfe8ff', bevel=0.008, gloss=0.4, shadow=0, outline=0.55)
    return fin(cv, 'steel')


def hz_beamrider_terminal():
    cv = Canvas(7412)
    cv.fill(rgrad(0.3, 0.8, 1.0, '#141a26', '#020306'))
    starfield(cv, 26, 0.7, big=0)
    # the far sail
    sx, sy = 0.83, 0.17
    # the beam
    fx, fy = 0.43, 0.52
    ray(cv, (fx, fy), (sx, sy), 0.014, '#ff2a18', core='#ffd0c0', k=0.95, g=3.0)
    qsail(cv, [(sx - 0.04, sy - 0.03), (sx + 0.035, sy - 0.04), (sx + 0.045, sy + 0.03), (sx - 0.03, sy + 0.04)], col='#eef2f6',
          boom='#9aa2ac', sheen=0.8, bw=0.006)
    glint(cv, sx - 0.005, sy - 0.005, 0.04, '#ffffff', 0.8)
    # the station arm (a truss from the lower left)
    tm = truss((-0.05, 0.98), (0.30, 0.74), 0.07)
    cv.shape(tm, '#8a929c', bevel=0, gloss=0, shadow=0, outline=0.6)
    cv.shape(rrect(0.20, 0.64, 0.46, 0.84, 0.02), vgrad('#c8ced6', '#5a626c', 0.64, 0.84), bevel=0.02, gloss=0.4, shadow=0.35, outline=0.8)
    cv.over('#3a4048', rects([(0.24 + i * 0.05, 0.70, 0.27 + i * 0.05, 0.78) for i in range(4)]) * 0.7)
    glowdot(cv, 0.44, 0.67, 0.008, '#ffb040', g=3)
    # radiator panels
    cv.shape(poly([(0.46, 0.78), (0.82, 0.86), (0.82, 0.92), (0.46, 0.84)]), '#d8dde4', bevel=0.006, gloss=0.4, shadow=0, outline=0.6)
    cv.mul(rects([(x, 0.78, x + 0.006, 0.93) for x in np.arange(0.52, 0.82, 0.06)]) * poly([(0.46, 0.78), (0.82, 0.86), (0.82, 0.92), (0.46, 0.84)]), 0.4)
    # the emitter dish, aimed along the beam
    bowl(cv, 0.36, 0.56, 0.17, k=0.62, ang=-42, col='#e6eaf0', back='#6a727c', axis=(-0.55, 0.55), feed=True, light=(-0.5, -0.6))
    glowdot(cv, fx, fy, 0.016, '#ff4030', g=3)
    return fin(cv, 'steel')


def seed_machine(cv, x0, base, s, built=1.0, dim=1.0):
    """The seed factory module: a boxy machine on tracks with a hopper, a solar wing and an output port; s = width.
    built < 1: only the part below the build line is solid; the rest is drawn as a glowing outline."""
    def X_(u):
        return x0 + u * s

    def Y_(v):
        return base - v * s
    parts = [
        ('rr', (0.0, 0.0, 1.0, 0.12, 0.05), '#3a3a3e'),                         # tracks
        ('rr', (0.02, 0.10, 0.98, 0.74, 0.03), '#a8acb2'),                      # body
        ('poly', [(0.08, 0.74), (0.44, 0.74), (0.38, 0.98), (0.14, 0.98)], '#8a8e94'),   # hopper
        ('poly', [(0.58, 1.02), (1.04, 1.12), (1.04, 1.20), (0.58, 1.10)], '#2a3a5a'),   # solar wing
        ('rr', (0.76, 0.74, 0.82, 1.06, 0.0), '#7a7e84'),                       # mast
    ]
    cut = Y_(built * 1.25) if built < 1.0 else -1.0
    masks = []
    for kind, a, col in parts:
        if kind == 'rr':
            u0, v0, u1, v1, r = a
            m = rrect(X_(u0), Y_(v1), X_(u1), Y_(v0), r * s) if r else rect(X_(u0), Y_(v1), X_(u1), Y_(v0))
        else:
            m = poly([(X_(u), Y_(v)) for (u, v) in a])
        masks.append((m, col))
    ow = mw(0.009, max(0.003, s * 0.012))
    solid_all = Z()
    for m, col in masks:
        sm = m * np.clip((YN - cut) * U / 2.0, 0, 1)
        solid_all = union(solid_all, sm)
        cv.shape(sm, darken(col, 1 - dim), bevel=s * 0.03, gloss=0.4, shadow=0.3, outline=0.75, ow=ow)
    if built >= 1.0:
        # details: rust streaks, port, lights, solar cells
        body = masks[1][0]
        cv.over('#9a5a30', rects([(X_(u), Y_(0.72), X_(u + 0.02), Y_(0.40)) for u in (0.12, 0.30, 0.86)]) * body * 0.35)
        port = rect(X_(0.56), Y_(0.58), X_(0.86), Y_(0.24))
        cv.shape(port, '#2a2420', bevel=0.006, depth=-1, gloss=0.3, shadow=0, outline=0.6, ow=ow)
        cv.glow(port, '#ffa020', s * 0.08, 0.6)
        cv.add('#ffb040', rect(X_(0.58), Y_(0.34), X_(0.84), Y_(0.26)) * 0.8)
        cv.over('#4a6a9a', fpolys([[(X_(0.62 + 0.11 * i), Y_(1.03 + 0.022 * i * 1.0)), (X_(0.70 + 0.11 * i), Y_(1.05 + 0.022 * i)),
                                    (X_(0.70 + 0.11 * i), Y_(1.11 + 0.022 * i)), (X_(0.62 + 0.11 * i), Y_(1.09 + 0.022 * i))] for i in range(4)]) * 0.7)
        for u in (0.12, 0.30):
            glowdot(cv, X_(u), Y_(0.64), max(0.004, s * 0.02), '#ffb030', g=3)
        cv.over('#2a2a2e', ells([(X_(0.1 + 0.16 * i), Y_(0.06), s * 0.035, s * 0.035) for i in range(6)]) * 0.8)
    else:
        allm = Z()
        for m, col in masks:
            allm = union(allm, edge(m, mw(0.012, 0.004)))
        ghost = allm * np.clip((cut - YN) * U / 2.0, 0, 1)
        cv.glow(ghost, '#ffb030', 0.01, 0.5)
        cv.add('#ffc040', ghost * 0.9)
        bodyall = Z()
        for m, col in masks:
            bodyall = union(bodyall, m)
        bl = bodyall * np.clip(1 - np.abs(YN - cut) / mw(0.008, 0.003), 0, 1)
        cv.glow(bl, '#ffa020', 0.02, 0.9)
        cv.add('#fff0b0', bl)


def hz_seed_factory():
    cv = Canvas(7413)
    hz = 0.60
    K.sky(cv, 'mars', horizon=hz, clouds=0.2)
    cv.shape(poly([(XMIN, hz + 0.01), (0.10, hz - 0.03), (0.24, hz - 0.05), (0.36, hz - 0.01), (0.70, hz - 0.02), (0.84, hz - 0.06),
                   (XMAX, hz - 0.02), (XMAX, hz + 0.02)]), '#a8684a', bevel=0, gloss=0, shadow=0, outline=0, grad=0)
    K.land(cv, '#a8502a', hz, haze_col='#e6b07a', haze=0.45, rough=0.35)
    for (x, y, r) in ((0.08, 0.92, 0.03), (0.90, 0.90, 0.025), (0.55, 0.95, 0.02), (0.70, 0.68, 0.012)):
        cv.shape(ell(x, y, r, r * 0.6), '#6a2e18', bevel=0.01, gloss=0.2, shadow=0.4, outline=0.5)
    cv.mul(blur(ell(0.34, 0.86, 0.28, 0.035), 0.01), 0.5)
    seed_machine(cv, 0.08, 0.86, 0.42, built=1.0)
    cv.mul(blur(ell(0.73, 0.86, 0.17, 0.025), 0.01), 0.45)
    seed_machine(cv, 0.60, 0.86, 0.26, built=0.5)
    # the arm reaching from the parent to the copy, welding
    arm = flines([[(0.40, 0.55), (0.60, 0.42), (0.70, 0.62)]], 0.026)
    cv.shape(arm, '#e0a030', bevel=0.008, gloss=0.5, shadow=0.3, outline=0.75)
    cv.shape(ell(0.60, 0.42, 0.022), '#6a6e74', bevel=0.008, gloss=0.5, shadow=0, outline=0.7)
    glowdot(cv, 0.70, 0.64, 0.014, '#ffd060', g=4, strength=1.0)
    for (dx, dy) in ((0.03, -0.02), (-0.025, -0.03), (0.035, 0.015), (-0.03, 0.01)):
        cv.add('#ffe080', line([(0.70, 0.64), (0.70 + dx, 0.64 + dy)], 0.006, soft=1.0) * 0.9)
    return fin(cv, 'copper')


def hz_space_fountain():
    cv = Canvas(7414)
    cv.fill(vgrad('#020206', '#1a0c0a', 0.0, 0.78))
    starfield(cv, 22, 0.6, big=0)
    pcx, pcy, pr = 0.5, 1.80, 1.04
    K.planet(cv, pcx, pcy, pr, 'mars', light=(-0.3, -0.9))
    d = dist(pcx, pcy)
    cv.add('#ffb08a', np.clip(1 - np.abs(d - pr) / 0.03, 0, 1) * 0.7)
    # a cloud layer near the limb
    n = noise(cv.rng, 12, 3)
    cl = np.clip(1 - np.abs(d - pr + 0.035) / 0.03, 0, 1) * np.clip((n - 0.35) * 2.5, 0, 1)
    cv.over('#f6e6dc', cl * 0.8)
    base_y = pcy - pr
    top_y = 0.17
    # the tower: a tube of light with pellets streaming up and down
    tw = rect(0.485, top_y, 0.515, base_y + 0.02)
    cv.glow(tw, '#ffd890', 0.04, 0.8)
    cv.shape(tw, hgrad('#fff8e0', '#d0a050', 0.485, 0.515), bevel=0.006, gloss=0.6, shadow=0, outline=0.6)
    dots = []
    for i in range(10):
        dots.append((0.493, top_y + 0.04 + i * 0.058, 0.007, 0.012))
        dots.append((0.507, top_y + 0.07 + i * 0.058, 0.007, 0.012))
    dm = ells(dots)
    cv.glow(dm, '#ffffff', 0.01, 0.9)
    cv.add('#ffffff', dm)
    # the base station on the ground
    cv.shape(poly([(0.42, base_y + 0.04), (0.58, base_y + 0.04), (0.55, base_y - 0.02), (0.45, base_y - 0.02)]), '#8a5a44', bevel=0.01,
             gloss=0.3, shadow=0, outline=0.7)
    # the platform at the top
    cv.shape(ell(0.5, top_y + 0.035, 0.20, 0.035), '#6a6e76', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.75)
    cv.shape(union(rect(0.32, top_y - 0.03, 0.68, top_y + 0.03), ell(0.5, top_y - 0.03, 0.18, 0.03)), vgrad('#eef0f2', '#8a909a', top_y - 0.06, top_y + 0.03),
             bevel=0.014, gloss=0.5, shadow=0.3, outline=0.8)
    cv.add('#ffd27a', rects([(x, top_y - 0.005, x + 0.02, top_y + 0.012) for x in np.arange(0.35, 0.66, 0.045)]) * 0.9)
    glowdot(cv, 0.5, top_y - 0.07, 0.012, '#ff5a3a', g=3)
    cv.shape(rect(0.494, top_y - 0.07, 0.506, top_y - 0.05), '#c8ccd2', bevel=0, shadow=0, outline=0.5)
    return fin(cv, 'copper')


def hz_statite_daylight_array():
    cv = Canvas(7415)
    cv.fill(rgrad(0.35, 0.3, 1.0, '#170c2a', '#020106'))
    starfield(cv, 24, 0.6, big=0)
    sunstar(cv, 0.88, 0.10, 0.008, col='#fff6d8', glow='#ffe0a0', spikes=4, slen=0.06, sw=0.005, halo=4, strength=0.8, rot0=15)
    hx, hy, ha, HL, HD = 0.66, 0.73, -18, 0.40, 0.14
    mirrors = [(0.17, 0.20, 0.075), (0.36, 0.13, 0.07), (0.55, 0.16, 0.065), (0.22, 0.42, 0.07), (0.41, 0.33, 0.065), (0.13, 0.64, 0.06)]
    P = rotf(hx, hy, ha)
    aims = [P(t, 0) for t in (-0.15, -0.09, -0.03, 0.03, 0.09, 0.15)]
    for (mx, my, s), (ax, ay) in zip(mirrors, aims[::-1]):
        dx, dy = ax - mx, ay - my
        Ln = math.hypot(dx, dy)
        nx, ny = -dy / Ln, dx / Ln
        wedge_light(cv, (ax, ay), (mx + nx * s * 0.7, my + ny * s * 0.7), (mx - nx * s * 0.7, my - ny * s * 0.7), '#ffe8a8', k=0.22, b=0.006)
    for (mx, my, s) in mirrors:
        c = [(mx - s, my - s * 0.62), (mx + s * 0.85, my - s * 0.8), (mx + s, my + s * 0.62), (mx - s * 0.85, my + s * 0.8)]
        qsail(cv, c, col='#e6ebf2', boom='#8a929c', sheen=0.6, bw=0.008)
        cv.add('#fff0c0', edge(poly(c), 0.01) * 0.5)
    # the habitat in the light
    hull = poly(stadium(P, -HL / 2, HL / 2, HD / 2))
    cv.glow(hull, '#ffd890', 0.04, 0.5)
    cv.shape(hull, cyl_field('#d8dce2', hx, hy, ha, HD, amb=0.3), bevel=0.012, gloss=0.4, shadow=0.3, outline=0.8, grad=0)
    cv.add('#ffe6a0', hull * np.clip((-local_uv(hx, hy, ha)[1]) / (HD / 2), 0, 1) * 0.45)
    wm = Z()
    for vv in (-0.2, 0.15):
        wm = union(wm, lp(P, [(-HL * 0.38, vv * HD - 0.012), (HL * 0.38, vv * HD - 0.012), (HL * 0.38, vv * HD + 0.012), (-HL * 0.38, vv * HD + 0.012)]))
    cv.add('#ffd070', wm * hull * 0.9)
    return fin(cv, 'violet')


def hz_polesitter_relay():
    cv = Canvas(7416)
    cv.fill(vgrad('#010206', '#0a0e1c'))
    starfield(cv, 24, 0.6, big=0)
    pcx, pcy, pr = 0.5, 1.10, 0.60
    K.planet(cv, pcx, pcy, pr, 'mars', light=(-0.45, -0.75),
             bands=[(-1.0, -0.62, '#f8f4f0', 0.97), (-0.62, -0.5, '#e8d0c0', 0.5), (-0.1, 0.3, '#9c4526', 0.45)])

    def surf(x):
        return pcy - math.sqrt(max(0.0, pr * pr - (x - pcx) ** 2))
    sx, sy = 0.5, 0.19
    # the signal fan
    fan = Z()
    for x in (0.16, 0.33, 0.5, 0.67, 0.84):
        pts = [(sx, sy + 0.08), (x, surf(x) + 0.01)]
        fan = union(fan, line(pts, 0.011, soft=1.0))
    dash = np.clip(np.sin(YN * 90) * 2 + 0.6, 0, 1)
    cv.glow(fan, '#5ab4ff', 0.015, 0.6)
    cv.add('#9fd8ff', fan * dash * 0.95)
    for rr in (0.07, 0.12):
        cv.add('#8fd0ff', arc(sx, sy + 0.07, rr, rr * 0.45, 25, 155, 0.01) * 0.85)
    for x in (0.16, 0.33, 0.5, 0.67, 0.84):
        glowdot(cv, x, surf(x) + 0.008, 0.01, '#bfe8ff', g=2.5)
    # the sail and the relay under it
    c = [(0.36, 0.13), (0.64, 0.115), (0.66, 0.22), (0.34, 0.235)]
    qsail(cv, c, col='#e8edf3', boom='#8a929c', sheen=0.6, seams=3)
    cv.shape(rrect(0.47, 0.215, 0.53, 0.26, 0.008), '#c8ccd2', bevel=0.01, gloss=0.5, shadow=0, outline=0.75)
    cv.shape(ell(sx, 0.27, 0.035, 0.014), '#eef0f2', bevel=0.006, gloss=0.5, shadow=0, outline=0.7)
    return fin(cv, 'copper')


def hz_sunlight_bureau():
    cv = Canvas(7417)
    K.interior(cv, '#22140a', '#6a4626', cx=0.5, cy=0.38)
    cv.over('#3a2412', rects([(x, 0.0, x + 0.012, 0.78) for x in (0.24, 0.76)]) * 0.5)
    cv.shape(band(0.80, 1.2), vgrad('#8a5a32', '#4a2c16', 0.80, 1.0), bevel=0.01, gloss=0.3, shadow=0, outline=0.6)
    cv.add('#ffd8a0', band(0.80, 0.81) * 0.4)
    gx, gy, gr = 0.52, 0.43, 0.205
    # mirror on the left throwing light on the globe
    mx, my = 0.15, 0.40
    wedge_light(cv, (gx - 0.03, gy), (mx + 0.01, my - 0.08), (mx + 0.01, my + 0.08), '#ffe6a0', k=0.4, b=0.01)
    cv.shape(flines([[(mx, my + 0.08), (mx + 0.02, 0.80)], [(mx - 0.05, 0.80), (mx + 0.08, 0.80)]], 0.018), '#c8962e', bevel=0.006, gloss=0.6,
             shadow=0.3, outline=0.7)
    mm = rot(ell(mx, my, 0.045, 0.085), -12, mx, my)
    cv.shape(mm, '#c8962e', bevel=0.012, gloss=0.6, shadow=0.3, outline=0.75)
    cv.shape(rot(ell(mx + 0.004, my, 0.032, 0.068), -12, mx, my), rgrad(mx - 0.01, my - 0.03, 0.08, '#ffffff', '#b8d0e0'), bevel=0.006,
             gloss=0.9, shadow=0, outline=0.4)
    # the shade on the right
    hx, hy = 0.88, 0.40
    cv.shape(flines([[(hx, hy + 0.06), (hx - 0.01, 0.80)], [(hx - 0.07, 0.80), (hx + 0.05, 0.80)]], 0.018), '#c8962e', bevel=0.006,
             gloss=0.6, shadow=0.3, outline=0.7)
    cv.shape(rot(ell(hx, hy, 0.03, 0.075), 10, hx, hy), '#26201c', bevel=0.01, gloss=0.3, shadow=0.3, outline=0.75)
    # the desk globe
    cv.shape(ell(gx, 0.815, 0.13, 0.03), '#b8862a', bevel=0.012, gloss=0.6, shadow=0.4, outline=0.75)
    cv.shape(rect(gx - 0.018, 0.64, gx + 0.018, 0.81), cylv('#d8a840', gx - 0.018, gx + 0.018), bevel=0.006, gloss=0.6, shadow=0, outline=0.7,
             grad=0)
    ef = earth_field(cv, gr, ocean='#2a64c0', land='#5a9a48', desert='#b8a070', cloud=0.2)
    disc, lam = orb(cv, gx, gy, gr, ef, light=(-0.95, -0.25, 0.3), amb=0.06, gamma=0.9)
    cv.mul(blur(ell(gx + gr * 0.9, gy, gr * 0.45, gr * 0.75), 0.02) * disc, 0.6)
    cv.add('#fff0c0', blur(ell(gx - gr * 0.55, gy - gr * 0.05, gr * 0.3, gr * 0.4), 0.03) * disc * 0.3)
    mer = arc(gx, gy, gr + 0.025, gr + 0.025, -100, 100, 0.02)
    cv.shape(mer, '#d8a840', bevel=0.006, gloss=0.6, shadow=0.25, outline=0.75)
    return fin(cv, 'steel')


def hz_worldship_provisioning_yard():
    cv = Canvas(7418)
    cv.fill(vgrad('#03060c', '#0e1828'))
    starfield(cv, 24, 0.6, big=0)
    # the hull of the great ship, its bay open
    hull = ell(1.32, 0.52, 0.74, 1.0)
    cv.shape(hull, hgrad('#5a626c', '#c8ced6', 0.58, 1.0), bevel=0.02, gloss=0.3, shadow=0.4, outline=0.8, grad=0)
    cv.mul(rects([(0.58, y, 1.0, y + 0.006) for y in np.arange(0.06, 1.0, 0.11)]) * hull, 0.3)
    bay = rect(0.66, 0.30, 0.94, 0.70)
    cv.shape(bay, vgrad('#ffd060', '#8a5a14', 0.30, 0.70), bevel=0.006, depth=-1, gloss=0.2, shadow=0, outline=0.7)
    cv.over('#5a3c10', poly([(0.66, 0.30), (0.94, 0.30), (0.86, 0.38), (0.74, 0.38)]) * 0.6)
    cv.over('#5a3c10', poly([(0.66, 0.70), (0.94, 0.70), (0.86, 0.62), (0.74, 0.62)]) * 0.5)
    cv.over('#fff0b0', rect(0.74, 0.38, 0.86, 0.62) * 0.55)
    cv.glow(bay, '#ffc040', 0.05, 0.5)
    # the crane boom from the hull top
    boom = truss((0.70, 0.12), (0.14, 0.12), 0.05)
    cv.shape(boom, '#e8b020', bevel=0, gloss=0, shadow=0.2, outline=0.7)
    cv.shape(rect(0.66, 0.06, 0.74, 0.20), '#c8901a', bevel=0.012, gloss=0.4, shadow=0.3, outline=0.75)
    # the gear on its cable
    gx, gy, gr = 0.24, 0.45, 0.12
    cv.shape(line([(gx, 0.14), (gx, gy - gr * 0.25)], 0.01), '#c8ccd2', bevel=0, shadow=0, outline=0.4)
    g = gear_m(gx, gy, gr, n=10, rot0=0.2, hub=0.25, holes=0)
    cv.shape(g, agrad('#e0e4e8', '#5a626c', 45), bevel=0.02, gloss=0.5, shadow=0.35, outline=0.8)
    cv.shape(ell(gx, gy, gr * 0.25 + 0.012) - ell(gx, gy, gr * 0.25 - 0.004), '#3a3e44', bevel=0.004, shadow=0, outline=0.5)
    # the crates in a sling
    cx0, cx1 = 0.36, 0.60
    cv.shape(flines([[(0.48, 0.14), (0.48, 0.48)], [(0.48, 0.48), (cx0, 0.58)], [(0.48, 0.48), (cx1, 0.58)]], 0.009), '#c8ccd2', bevel=0,
             shadow=0, outline=0.4)
    crates = [(cx0, 0.58, 0.48, 0.70), (0.48, 0.58, cx1, 0.70), (cx0, 0.70, cx1 - 0.08, 0.84), (cx1 - 0.08, 0.70, cx1, 0.84)]
    for (a, b, c_, d_) in crates:
        m = rect(a, b, c_, d_)
        cv.shape(m, vgrad('#c08a50', '#7a522a', b, d_), bevel=0.01, gloss=0.3, shadow=0.3, outline=0.8)
        cv.over('#5a3a1c', union(line([(a + 0.01, b + 0.01), (c_ - 0.01, d_ - 0.01)], 0.008), rect(a, (b + d_) / 2 - 0.004, c_, (b + d_) / 2 + 0.004)) * m * 0.6)
    glowdot(cv, 0.48, 0.48, 0.01, '#ffd040', g=2.5)
    return fin(cv, 'steel')


def hz_generation_school():
    cv = Canvas(7419)
    K.interior(cv, '#060c22', '#24386a', cx=0.5, cy=0.35)
    # the star above the book
    st = star(0.5, 0.21, 0.11, 5, 0.45)
    cv.glow(st, '#ffd860', 0.06, 0.9)
    cv.shape(st, '#ffd860', bevel=0.02, gloss=0.6, shadow=0, outline=0.7)
    # cover and pages
    cv.shape(poly([(0.08, 0.43), (0.5, 0.49), (0.92, 0.43), (0.92, 0.81), (0.5, 0.86), (0.08, 0.81)]), '#1f5a3a', bevel=0.012, gloss=0.4,
             shadow=0.4, outline=0.8)
    for side in (-1, 1):
        ox = 0.5 + side * 0.40
        top = cbez((0.5, 0.48), (0.5 + side * 0.12, 0.40), (0.5 + side * 0.28, 0.39), (ox, 0.42), 16)
        bot = cbez((ox, 0.79), (0.5 + side * 0.28, 0.77), (0.5 + side * 0.12, 0.78), (0.5, 0.84), 16)
        pg = poly(top + bot)
        cv.shape(pg, hgrad('#f6ecd0', '#d8c8a0', 0.5 - side * 0.0, ox) if side > 0 else hgrad('#d8c8a0', '#f6ecd0', ox, 0.5), bevel=0.01,
                 gloss=0.2, shadow=0, outline=0.7)
        cv.mul(pg * np.clip(1 - np.abs(XN - 0.5) / 0.05, 0, 1), 0.3)
    # a gear on the left page, a leaf on the right
    g = gear_m(0.30, 0.60, 0.095, n=9, rot0=0.1, hub=0.3, holes=0)
    cv.over('#5a3a1c', g * 0.9)
    lm = X.leaf(0.70, 0.60, 0.26, ang=-40)
    cv.shape(lm, '#3e9a3a', bevel=0.012, gloss=0.4, shadow=0, outline=0.6)
    cv.over('#2a6a26', line([(0.63, 0.67), (0.77, 0.53)], 0.006) * lm * 0.8)
    # two hands: an old one on the left, a child's on the right
    cv.shape(poly([(-0.02, 0.98), (0.10, 0.80), (0.20, 0.86), (0.12, 1.02)]), '#5a4030', bevel=0.02, gloss=0.2, shadow=0.3, outline=0.8)
    oh = union(ell(0.165, 0.79, 0.075, 0.055), rot(ell(0.17, 0.70, 0.026, 0.06), -25, 0.17, 0.70))
    cv.shape(oh, '#b88a68', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.8)
    cv.over('#7a5a40', flines([[(0.13, 0.80), (0.19, 0.775)], [(0.13, 0.82), (0.19, 0.80)]], 0.005) * 0.7)
    cv.shape(poly([(1.02, 0.98), (0.92, 0.84), (0.84, 0.88), (0.90, 1.02)]), '#3a78c8', bevel=0.02, gloss=0.3, shadow=0.3, outline=0.8)
    ch = union(ell(0.85, 0.80, 0.05, 0.04), rot(ell(0.835, 0.735, 0.018, 0.04), 20, 0.835, 0.735))
    cv.shape(ch, '#f0c8a0', bevel=0.016, gloss=0.3, shadow=0.3, outline=0.8)
    return fin(cv, 'steel')


def hz_microlensing_observatory():
    cv = Canvas(7420)
    K.interior(cv, '#07090e', '#232a38', cx=0.5, cy=0.5)
    cx, cy, R = 0.5, 0.5, 0.35
    ap = ell(cx, cy, R)
    cv.over(rgrad(cx, cy, R, '#10204e', '#030616'), ap)
    rng = cv.rng
    for _ in range(18):
        a = rng.random() * 6.283
        r = rng.random() ** 0.5 * R * 0.9
        cv.add('#d8e2ff', ell(cx + r * math.cos(a), cy + r * math.sin(a), 0.006, soft=1.0) * (0.3 + 0.6 * rng.random()))
    # the reticle
    ret = union(line([(cx - R, cy), (cx - 0.12, cy)], 0.006), line([(cx + 0.12, cy), (cx + R, cy)], 0.006),
                line([(cx, cy - R), (cx, cy - 0.12)], 0.006), line([(cx, cy + 0.12), (cx, cy + R)], 0.006))
    cv.add('#c8a050', ret * ap * 0.5)
    # the lensed star, its ring and the planet's spark
    sx, sy = 0.47, 0.52
    rr = np.clip(1 - np.abs(dist(sx, sy) - 0.12) / 0.016, 0, 1)
    cv.add('#ffb840', blur(rr, 0.015) * 0.9)
    cv.add('#ffe8b0', rr)
    sunstar(cv, sx, sy, 0.028, col='#ffffff', glow='#ffd890', spikes=4, slen=0.09, sw=0.007, halo=2.2, strength=1.0, rot0=45)
    glowdot(cv, 0.62, 0.40, 0.013, '#fff0c0', g=3.0, strength=1.0)
    # the tube rim
    rim = ring(cx, cy, R + 0.03, R + 0.03, 0.06)
    cv.shape(rim, agrad('#c8d0da', '#3a424c', 45), bevel=0.02, gloss=0.5, shadow=0.4, outline=0.8)
    for a in range(0, 360, 45):
        bx, by = cx + (R + 0.03) * math.cos(math.radians(a)), cy + (R + 0.03) * math.sin(math.radians(a))
        cv.shape(ell(bx, by, 0.012), '#e8ecf0', bevel=0.005, gloss=0.6, shadow=0, outline=0.5)
    return fin(cv, 'steel')


# ============================================================== WONDERS
# ------------------------------------------------------------ Enceladus Abyssal Observatory
def hz_enceladus_abyssal_observatory():
    cv = Canvas(7421)
    if ICON:
        _enc_icon(cv)
    else:
        _enc_wide(cv)
    return fin(cv, 'gold', 'gold')


def _enc_icon(cv):
    cv.fill(vgrad('#010208', '#060b18'))
    starfield(cv, 22, 0.6, big=0)
    cx, cy, R = 0.50, 0.56, 0.36
    pa = math.radians(52)
    ax, ay = math.cos(pa), -math.sin(pa)
    # the jets fanning from the pole
    for (da, L, w) in ((-16, 0.40, 0.06), (-5, 0.48, 0.07), (6, 0.44, 0.065), (17, 0.36, 0.05)):
        a = pa + math.radians(da)
        bx, by = cx + R * 0.92 * math.cos(a), cy - R * 0.92 * math.sin(a)
        ex, ey = bx + L * math.cos(a), by - L * math.sin(a)
        nx, ny = math.sin(a), math.cos(a)
        jm = poly([(bx + nx * 0.008, by + ny * 0.008), (ex + nx * w, ey + ny * w), (ex - nx * w, ey - ny * w), (bx - nx * 0.008, by - ny * 0.008)], soft=2)
        fade = np.clip(1 - dist(bx, by) / L, 0, 1) ** 0.7
        cv.glow(jm * fade, '#9fd8ff', 0.02, 0.5)
        cv.add('#f0faff', blur(jm, 0.008) * fade * 0.9)
    # the moon
    field = rock_field(cv, cx, cy, R, '#f0f4f6', mare=0, ncr=3, crater=0.5)
    disc, lam = orb(cv, cx, cy, R, field, light=(-0.65, -0.55, 0.5), amb=0.07, gamma=0.75)
    # tiger stripes near the pole
    for k in range(3):
        dd = R * (0.10 + 0.13 * k)
        mx, my = cx + ax * (R - dd), cy + ay * (R - dd)
        hl = R * (0.55 - 0.06 * k)
        p0 = (mx + ay * hl * 0.5, my - ax * hl * 0.5)
        p1 = (mx - ay * hl * 0.5, my + ax * hl * 0.5)
        pm = (mx - ax * R * 0.04, my - ay * R * 0.04)
        sm = line(cbez(p0, pm, pm, p1, 12), 0.018, soft=1.0) * disc
        cv.glow(sm, '#4aa8ff', 0.012, 0.4)
        cv.over('#1e64c0', sm * 0.95)
    # the cutaway: crust, ocean, rocky core, and the lit station on the sea floor
    wd = pie(cx, cy, R + 0.02, 98, 192) * disc
    d = dist(cx, cy)
    lay = full3('#dcecf8')
    oc = np.clip((R * 0.86 - d) * U / 1.5, 0, 1)
    lay = lay * (1 - oc[..., None]) + vgrad('#1a5aa8', '#082850', cy, cy + R)[..., :] * oc[..., None]
    co = np.clip((R * 0.50 - d) * U / 1.5, 0, 1)
    rc = rock_field(cv, cx, cy, R * 0.5, '#7a6048', mare=0.3, ncr=4)
    lay = lay * (1 - co[..., None]) + rc * co[..., None]
    cv.over(np.clip(lay, 0, 1), wd)
    cut = union(line([(cx, cy), (cx + (R + 0.005) * math.cos(math.radians(98)), cy + (R + 0.005) * math.sin(math.radians(98)))], 0.01),
                line([(cx, cy), (cx + (R + 0.005) * math.cos(math.radians(192)), cy + (R + 0.005) * math.sin(math.radians(192)))], 0.01))
    cv.over('#0a1020', cut * 0.8)
    sa = math.radians(140)
    sx, sy = cx + R * 0.53 * math.cos(sa), cy + R * 0.53 * math.sin(sa)
    cv.glow(ell(sx, sy, 0.03), '#ffd060', 0.05, 0.9)
    cv.shape(ell(sx, sy, 0.032, 0.026), '#e8e4d8', bevel=0.01, gloss=0.5, shadow=0, outline=0.7)
    glowdot(cv, sx - 0.006, sy - 0.006, 0.01, '#ffe080', g=3)
    cv.add('#ffd060', blur(ell(sx - 0.03, sy - 0.04, 0.05, 0.04), 0.02) * wd * 0.4)


def _enc_wide(cv):
    rng = cv.rng
    sb = 0.30
    cv.fill(vgrad('#000106', '#03060e', 0, sb))
    starfield(cv, 45, 0.5, big=2)
    # Saturn on the horizon
    K.planet(cv, 1.0, 0.24, 0.16, 'saturn', light=(-0.75, -0.45), tilt=-8)
    sunstar(cv, -0.18, 0.08, 0.008, col='#fff8ec', glow='#ffe0b0', spikes=4, slen=0.12, sw=0.0025, halo=5, strength=1.0, rot0=20)
    # the plumes
    for (x0, h, w) in ((-0.12, 0.30, 0.09), (0.16, 0.34, 0.11), (0.78, 0.30, 0.10), (1.10, 0.26, 0.08)):
        jm = poly([(x0 - 0.008, sb + 0.01), (x0 - w, -0.05), (x0 + w, -0.05), (x0 + 0.008, sb + 0.01)], soft=3)
        fade = np.clip(1 - (sb - YN) / h, 0, 1)
        cv.add('#dceeff', blur(jm, 0.015) * fade * 0.45)
        cv.add('#ffffff', blur(line([(x0, sb), (x0 + 0.01, sb - h * 0.6)], 0.01, soft=2), 0.006) * fade * 0.5)
    # the surface crust and the ice shell
    xs = np.linspace(XMIN - 0.05, XMAX + 0.05, 80)
    st = sb + 0.008 * np.sin(xs * 13) + 0.005 * np.sin(xs * 37 + 1)
    ib = 0.60 + 0.018 * np.sin(xs * 7 + 2) + 0.01 * np.sin(xs * 21)
    icem = poly([(x, y) for x, y in zip(xs, st)] + [(x, y) for x, y in zip(xs, ib)][::-1], soft=1.0)
    n = noise(rng, 14, 4)
    icec = vgrad('#e4f2fc', '#164c88', sb, 0.62) * (0.9 + 0.2 * n[..., None])
    cv.over('#020814', band(sb, 1.2))
    cv.over(np.clip(icec, 0, 1), icem)
    sm = Z()
    for y in (0.40, 0.47, 0.54):
        pts = [(x, y + 0.01 * math.sin(x * 9 + y * 30)) for x in np.linspace(XMIN - 0.05, XMAX + 0.05, 40)]
        sm = union(sm, line(pts, 0.004, soft=1.5))
    cv.add('#ffffff', sm * icem * 0.18)
    crust = icem * np.clip((sb + 0.045 - YN) * U / 3, 0, 1)
    cv.over('#f6fbff', crust * 0.85)
    for (x0, h, w) in ((-0.12, 0, 0), (0.16, 0, 0), (0.78, 0, 0), (1.10, 0, 0)):
        cr = line([(x0, sb - 0.005), (x0 + 0.01, sb + 0.04), (x0 - 0.008, sb + 0.09), (x0 + 0.006, sb + 0.14)], 0.006, soft=1.0)
        cv.over('#2a6ab8', cr * icem * 0.8)
        cv.add('#4aa0f0', blur(cr, 0.006) * 0.4)
    # the shaft: a lit tube through the ice, a headframe on the surface
    sx = 0.50
    sh = rect(sx - 0.016, sb, sx + 0.016, 0.62)
    cv.glow(sh, '#ffc860', 0.025, 0.6)
    cv.shape(sh, hgrad('#ffe6a0', '#b8862a', sx - 0.016, sx + 0.016), bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=0.004)
    cv.over('#7a5a20', rects([(sx - 0.016, y, sx + 0.016, y + 0.004) for y in np.arange(sb + 0.03, 0.6, 0.03)]) * 0.6)
    cv.shape(poly([(sx - 0.06, sb + 0.005), (sx - 0.02, sb - 0.10), (sx + 0.02, sb - 0.10), (sx + 0.06, sb + 0.005)]), '#9aa2ac', bevel=0.004,
             gloss=0.4, shadow=0, outline=0.6, ow=0.004)
    cv.shape(ell(sx, sb - 0.005, 0.07, 0.02) * (YN < sb + 0.01), '#d8dce2', bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=0.004)
    glowdot(cv, sx, sb - 0.105, 0.005, '#ff5a3a', g=3)
    # the ocean
    om = band(0.58, 1.2) * (1 - icem)
    cv.over(vgrad('#0a2c54', '#01050c', 0.6, 0.95), om)
    snow = Z()
    for _ in range(120):
        x, y = randx(rng), 0.62 + rng.random() * 0.28
        snow = union(snow, ell(x, y, 0.0015 + 0.0015 * rng.random(), soft=1.0))
    cv.add('#8ab8d8', snow * om * 0.5)
    cv.add('#ffd890', blur(poly([(sx - 0.01, 0.61), (sx + 0.01, 0.61), (sx + 0.10, 0.86), (sx - 0.10, 0.86)]), 0.02) * om * 0.22)
    cv.shape(line([(sx, 0.61), (sx, 0.80)], 0.003), '#8a8070', bevel=0, shadow=0, outline=0.3, ow=0.002)
    cv.shape(rrect(sx - 0.012, 0.70, sx + 0.012, 0.73, 0.004), '#d8d0c0', bevel=0.003, gloss=0.4, shadow=0, outline=0.5, ow=0.003)
    glowdot(cv, sx, 0.715, 0.004, '#ffd060', g=4)
    # the sea floor
    fl = 0.87 + 0.02 * np.sin(xs * 5 + 1) + 0.01 * np.sin(xs * 17)
    floor = poly([(x, y) for x, y in zip(xs, fl)] + [(XMAX + 0.1, 1.1), (XMIN - 0.1, 1.1)], soft=1.0)
    fn = noise(rng, 18, 3)
    cv.over(np.clip(vgrad('#2a2c30', '#0a0a0c', 0.85, 1.0) * (0.8 + 0.4 * fn[..., None]), 0, 1), floor)
    # pale mineral chimneys
    for (x, h, w) in ((-0.16, 0.24, 0.03), (-0.07, 0.15, 0.022), (0.05, 0.29, 0.034), (0.16, 0.14, 0.02), (0.84, 0.21, 0.03),
                      (0.95, 0.31, 0.036), (1.07, 0.18, 0.026), (1.18, 0.25, 0.03)):
        b = 0.88 + 0.02 * math.sin(x * 5 + 1)
        pts = []
        for i in range(9):
            t = i / 8.0
            ww = w * (1 - t * 0.65) * (1 + 0.25 * math.sin(i * 2.3 + x * 10))
            pts.append((x - ww + 0.006 * math.sin(i * 1.7), b - h * t))
        pts2 = []
        for i in range(8, -1, -1):
            t = i / 8.0
            ww = w * (1 - t * 0.65) * (1 + 0.25 * math.cos(i * 1.9 + x * 7))
            pts2.append((x + ww + 0.006 * math.sin(i * 2.1), b - h * t))
        chm = poly(pts + pts2)
        cv.shape(chm, hgrad('#e8e6dc', '#7a7a74', x - w, x + w), bevel=0.012, gloss=0.2, shadow=0.3, outline=0.6, ow=0.004)
        sh_ = poly([(x - 0.008, b - h), (x - 0.03, b - h - 0.14), (x + 0.03, b - h - 0.14), (x + 0.008, b - h)], soft=3)
        cv.add('#8aa8c0', blur(sh_, 0.01) * 0.25)
    # the station: towers, domes and lamps
    lamps = []
    for (x, h) in ((0.34, 0.20), (0.44, 0.27), (0.60, 0.23), (0.68, 0.16)):
        b = 0.875
        cv.shape(rect(x - 0.006, b - h, x + 0.006, b), '#b8b2a4', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.6, ow=0.003)
        cv.shape(flines([[(x - 0.025, b), (x, b - h * 0.4), (x + 0.025, b)]], 0.004), '#8a8478', bevel=0, shadow=0, outline=0.4, ow=0.002)
        cv.shape(rrect(x - 0.018, b - h - 0.02, x + 0.018, b - h, 0.004), '#d8d2c2', bevel=0.004, gloss=0.4, shadow=0, outline=0.6, ow=0.003)
        lamps.append((x, b - h - 0.01))
    for (x, rx, ry) in ((0.40, 0.06, 0.05), (0.53, 0.08, 0.065), (0.64, 0.05, 0.04)):
        dm = ell(x, 0.88, rx, ry) * (YN < 0.88)
        cv.shape(dm, vgrad('#f0ece0', '#9a948a', 0.88 - ry, 0.88), bevel=0.01, gloss=0.5, shadow=0.3, outline=0.65, ow=0.004)
        cv.add('#ffd27a', rects([(x - rx * 0.7 + i * rx * 0.35, 0.88 - ry * 0.45, x - rx * 0.7 + i * rx * 0.35 + 0.01, 0.88 - ry * 0.3) for i in range(5)]) * dm)
    for (x, y) in lamps:
        cv.add('#ffd890', blur(poly([(x - 0.004, y), (x + 0.004, y), (x + 0.07, 0.90), (x - 0.07, 0.90)]), 0.012) * 0.25)
        glowdot(cv, x, y, 0.006, '#ffe08a', g=5, strength=1.0)
    cv.add('#ffc860', blur(ell(0.51, 0.88, 0.25, 0.05), 0.03) * 0.3)


# ------------------------------------------------------------ Vernadsky Biosphere
def hz_vernadsky_biosphere():
    cv = Canvas(7422)
    if ICON:
        _vern_icon(cv)
    else:
        _vern_wide(cv)
    return fin(cv, 'gold', 'gold')


def _forest(cv, m, col='#2f7a32', scale=40, k=0.5):
    n = noise(cv.rng, scale, 3)
    n2 = noise(cv.rng, scale * 0.5, 2)
    g = C(col) * (0.7 + 0.6 * n[..., None]) * (0.85 + 0.3 * n2[..., None])
    cv.over(np.clip(g, 0, 1), m)
    cv.add('#c8f0a0', m * np.clip((n - 0.62) * 4, 0, 1) * k * 0.6)


def _vern_icon(cv):
    cv.fill(vgrad('#010207', '#05080f'))
    starfield(cv, 22, 0.6, big=0)
    cx, cy, R = 0.55, 0.54, 0.335
    # the Sun beyond the left edge, its light entering the sphere
    sunstar(cv, 0.02, 0.66, 0.02, col='#fffbe8', glow='#ffd890', spikes=4, slen=0.10, sw=0.006, halo=5, strength=1.0, rot0=10)
    sp = ell(cx, cy, R)
    cv.mul(blur(shift(sp, 0.02, 0.02), 0.02), 0.5)
    cv.over(rgrad(cx - 0.08, cy - 0.12, R * 1.3, '#1a3448', '#060e16'), sp)
    # forest and lake inside
    xs = np.linspace(cx - R, cx + R, 30)
    canopy = [(x, cy - 0.01 + 0.025 * math.sin((x - cx) * 40) + 0.08 * ((x - cx) / R) ** 2 * -1) for x in xs]
    fm = poly(canopy + [(cx + R, cy + R), (cx - R, cy + R)], soft=1.0) * sp
    _forest(cv, fm, '#2e8034', scale=50)
    lk = ell(cx + 0.03, cy + 0.14, 0.15, 0.05) * sp
    cv.over(vgrad('#6ac0f0', '#1a5a9a', cy + 0.09, cy + 0.19), lk)
    cv.add('#ffffff', ell(cx - 0.02, cy + 0.13, 0.06, 0.008, soft=1.5) * 0.5)
    # sunlight from the left
    lw = poly([(cx - R, cy - 0.10), (cx + R * 0.7, cy - 0.30), (cx + R * 0.8, cy + 0.25), (cx - R, cy + 0.20)], soft=3)
    cv.add('#ffe6a0', blur(lw, 0.03) * sp * 0.30)
    # the glass lattice
    lat = Z()
    for f in (-0.66, -0.33, 0.0, 0.33, 0.66):
        lat = union(lat, np.clip(ell(cx, cy, R * math.sqrt(1 - f * f) + 0.004, R + 0.004) - ell(cx, cy, max(0.002, R * math.sqrt(1 - f * f) - 0.004), R - 0.004), 0, 1) if f == 0 else
                    line([(cx - R * math.sqrt(1 - f * f), cy + f * R), (cx + R * math.sqrt(1 - f * f), cy + f * R)], 0.007))
    for f in (0.5,):
        lat = union(lat, np.clip(ell(cx, cy, R * f + 0.004, R + 0.004) - ell(cx, cy, R * f - 0.004, R - 0.004), 0, 1))
    cv.over('#c8d6e2', lat * sp * 0.35)
    cv.add('#ffffff', rot(ell(cx - R * 0.45, cy - R * 0.55, R * 0.30, R * 0.10, soft=3.0), 38, cx - R * 0.45, cy - R * 0.55) * 0.5)
    rim = ring(cx, cy, R, R, 0.018)
    cv.shape(rim, agrad('#e8ecf0', '#5a626c', 45), bevel=0.008, gloss=0.6, shadow=0, outline=0.8)


def _vern_wide(cv):
    rng = cv.rng
    cv.fill(vgrad('#010206', '#070b16', 0, 0.75))
    starfield(cv, 40, 0.45, big=2)
    sunstar(cv, 1.05, 0.10, 0.012, col='#fffbe8', glow='#ffd890', spikes=4, slen=0.2, sw=0.003, halo=6, strength=1.0, rot0=10)
    # the glass lattice of the sphere wall overhead
    lat = Z()
    for y0 in (0.06, 0.20, 0.36, 0.52):
        pts = [(x, y0 + 0.55 * (x - 0.5) ** 2 * (1 + y0)) for x in np.linspace(XMIN - 0.05, XMAX + 0.05, 50)]
        lat = union(lat, line(pts, 0.004))
    for x0 in np.linspace(-0.6, 1.6, 13):
        pts = [(0.5 + (x0 - 0.5) * (0.35 + 0.65 * t), -0.02 + t * 0.9) for t in np.linspace(0, 1, 20)]
        lat = union(lat, line(pts, 0.004))
    cv.over('#6a7686', lat * 0.35)
    cv.add('#ffe6b0', lat * np.clip(1 - dist(1.05, 0.10) / 0.6, 0, 1) * 0.3)

    # the land curving up both walls, in terraces of field and forest
    def floor(x):
        return 0.64 - 0.46 * (x - 0.5) ** 2
    depth = YN - floor(XN)
    land = np.clip(depth * U / 1.5, 0, 1)
    cv.over('#2a5a26', land)
    bw = 0.052
    for k in range(6):
        a, b = k * bw, (k + 1) * bw
        m = land * np.clip((depth - a) * U / 1.5, 0, 1) * np.clip((b - depth) * U / 1.5, 0, 1)
        if k % 2 == 1:
            fn = noise(rng, 20, 2)
            fc = C('#c8c060' if k % 4 == 1 else '#9cc050') * (0.88 + 0.24 * fn[..., None])
            cv.over(np.clip(fc, 0, 1), m)
            cv.mul(m * np.clip(np.sin(depth * 700) * 1.5, 0, 1), 0.10)
        else:
            cv.over('#24502a', m)
            cl = []
            for x in np.arange(XMIN - 0.02, XMAX + 0.03, 0.022):
                for j in range(2):
                    xx = x + (rng.random() - 0.5) * 0.015 + j * 0.011
                    yy = floor(xx) + a + bw * (0.35 + 0.45 * j) + (rng.random() - 0.5) * 0.01
                    r = 0.014 + 0.008 * rng.random()
                    cl.append((xx, yy - r * 0.4, r, r * 0.85))
            crowns = ells(cl) * m
            tn = noise(rng, 50, 2)
            cv.shape(crowns, np.clip(C('#3f8a3a') * (0.8 + 0.4 * tn[..., None]), 0, 1), bevel=0.008, gloss=0.3, shadow=0.25, outline=0.4,
                     ow=0.002, grad=0)
    for k in range(1, 7):
        rl = land * np.clip(1 - np.abs(depth - k * bw) / 0.0035, 0, 1)
        cv.over('#5a4630', rl * 0.7)
        cv.add('#ffe6b0', shift(rl, 0, -0.004) * 0.3)
    deep = land * np.clip((depth - 6 * bw) * U / 1.5, 0, 1)
    cv.over(np.clip(C('#5a9a40') * (0.9 + 0.2 * noise(rng, 25, 2)[..., None]), 0, 1), deep)
    # sunlight warming the right-hand slopes
    cv.add('#ffd890', land * np.clip((XN - 0.4) / 0.9, 0, 1) * 0.18)
    # the lake at the bottom and the footbridge
    lk = ell(0.5, 0.90, 0.44, 0.085)
    cv.over(vgrad('#8ad0f4', '#1f62a0', 0.82, 0.99), lk)
    cv.add('#ffffff', ell(0.66, 0.875, 0.14, 0.01, soft=2.0) * lk * 0.5)
    cv.add('#ffffff', edge(lk, 0.004) * 0.3)
    bridge = cbez((0.18, 0.90), (0.34, 0.80), (0.66, 0.80), (0.82, 0.90), 30)
    cv.shape(line(bridge, 0.010), '#f2ece0', bevel=0.003, gloss=0.4, shadow=0.2, outline=0.6, ow=0.003)
    rail = [(x, y - 0.03) for (x, y) in bridge]
    cv.shape(union(line(rail, 0.003), flines([[(x, y), (x, y - 0.03)] for (x, y) in bridge[::3]], 0.003)), '#e8e0d0', bevel=0, shadow=0,
             outline=0.4, ow=0.002)

    def by(x):
        t = (x - 0.18) / 0.64
        return 0.90 - 0.75 * 0.10 * 4 * t * (1 - t) * 1.0 - 0.006
    for (x, s, d, col) in ((0.42, 0.075, 1, '#c84a3a'), (0.455, 0.068, 1, '#3a6ac8'), (0.60, 0.06, -1, '#e8c040')):
        human(cv, x, by(x), s, d=d, body=col, arm=10, arm2=-10, stride=0.15, sh=0, back=False)
    # mist near the axis
    mist = np.clip(1 - np.abs(YN - 0.36) / 0.13, 0, 1) * np.clip((noise(rng, 5, 3) - 0.3) * 1.6, 0, 1)
    cv.over('#e8eef0', mist * 0.28)
    cv.add('#ffe6b0', np.clip(1 - dist(1.05, 0.1) / 1.4, 0, 1) * 0.12)


# ------------------------------------------------------------ The Universal Constructor
def fab(cv, x, base, s, stage=1.0, dim=1.0, col='#b8bcc2', glowk=1.0):
    """A lunar factory hall; s = width. stage 0 (bare foundation) .. 1 (finished, furnaces lit)."""
    ow = mw(0.009, max(0.0018, s * 0.012))
    h = s * 0.42
    x0, x1 = x - s / 2, x + s / 2

    def D(c, extra=0.0):
        return darken(c, max(0.0, min(0.9, 1 - dim + extra)))
    cv.mul(blur(poly([(x0, base), (x1 + s * 0.9, base + s * 0.02), (x1 + s * 0.9, base + s * 0.06), (x0, base + s * 0.03)]), s * 0.01), 0.45 * dim)
    cv.shape(rect(x0 - s * 0.05, base - s * 0.04, x1 + s * 0.05, base + s * 0.005), D('#8c8a84'), bevel=s * 0.01, gloss=0.2, shadow=0,
             outline=0.55, ow=ow)
    if stage <= 0.04:
        cv.over(D('#5a5852'), rects([(x0 + i * s / 3 - s * 0.02, base - s * 0.05, x0 + i * s / 3 + s * 0.02, base - s * 0.035) for i in range(4)]))
        return
    top = base - s * 0.04
    colh = h * min(1.0, stage / 0.3)
    cols = rects([(x0 + i * s / 3 - s * 0.018, top - colh, x0 + i * s / 3 + s * 0.018, top) for i in range(4)])
    wall_h = h * max(0.0, min(1.0, (stage - 0.3) / 0.4))
    if wall_h > 0:
        wm = rect(x0, top - wall_h, x1, top)
        cv.shape(wm, D(col), bevel=s * 0.015, gloss=0.25, shadow=0, outline=0.6, ow=ow)
        cv.over(D('#7a7e84'), rects([(x0, top - wall_h + i * h * 0.25, x1, top - wall_h + i * h * 0.25 + s * 0.006) for i in range(4)]) * wm * 0.6)
    cv.shape(cols, D('#6a6e76'), bevel=s * 0.008, gloss=0.3, shadow=0, outline=0.6, ow=ow)
    if stage >= 0.3:
        cv.shape(rect(x0 - s * 0.02, top - h - s * 0.03, x1 + s * 0.02, top - h), D('#7a7e86'), bevel=s * 0.006, gloss=0.3, shadow=0, outline=0.6,
                 ow=ow)
    if stage >= 0.7:
        rf = max(0.0, min(1.0, (stage - 0.7) / 0.25))
        teeth = []
        for i in range(3):
            a = x0 + i * s / 3
            teeth.append([(a, top - h), (a + s / 3, top - h), (a + s / 3, top - h - s * 0.12 * rf), (a + s * 0.08, top - h - s * 0.12 * rf)])
        tm = fpolys(teeth)
        cv.shape(tm, D('#d8dce2'), bevel=s * 0.01, gloss=0.4, shadow=0, outline=0.6, ow=ow)
        stk = rect(x0 + s * 0.06, top - h - s * 0.55 * rf, x0 + s * 0.16, top - h)
        cv.shape(stk, cylv(D('#9a9ea6'), x0 + s * 0.06, x0 + s * 0.16), bevel=s * 0.008, gloss=0.3, shadow=0, outline=0.6, ow=ow, grad=0)
    if stage >= 0.95:
        door = rect(x - s * 0.10, top - h * 0.62, x + s * 0.10, top)
        cv.shape(door, '#2a1c14', bevel=s * 0.006, depth=-1, gloss=0.2, shadow=0, outline=0.6, ow=ow)
        cv.add('#ff8a20', rect(x - s * 0.08, top - h * 0.30, x + s * 0.08, top) * 0.85 * glowk)
        cv.glow(door, '#ff8a20', s * 0.08, 0.5 * glowk)
        wl = rects([(x0 + s * (0.06 + 0.09 * i), top - h * 0.82, x0 + s * (0.11 + 0.09 * i), top - h * 0.70) for i in (0, 1, 2, 7, 8, 9)])
        cv.add('#ffd27a', wl * 0.85 * glowk)
        # the gantry crane beside the hall
        g = flines([[(x1 + s * 0.04, top), (x1 + s * 0.04, top - h * 1.35)], [(x1 + s * 0.22, top), (x1 + s * 0.22, top - h * 1.35)],
                    [(x1 - s * 0.10, top - h * 1.35), (x1 + s * 0.26, top - h * 1.35)]], max(mw(0.012, 0.002), s * 0.02))
        cv.shape(g, D('#e0a030'), bevel=0, gloss=0, shadow=0, outline=0.55, ow=ow)
        glowdot(cv, x0 + s * 0.11, top - h - s * 0.57, max(mw(0.008, 0.0015), s * 0.012), '#ff5a3a', g=3)


def hz_universal_constructor():
    cv = Canvas(7423)
    if ICON:
        hz = 0.62
        cv.fill(vgrad('#010208', '#070b18', 0, hz))
        starfield(cv, 22, 0.6, big=0)
        earth_disc(cv, 0.73, 0.22, 0.10)
        lunar_ground(cv, hz, near='#8e8c86', far='#5e5d58', ncr=3)
        for (x, b, s) in ((0.89, 0.655, 0.11), (0.79, 0.675, 0.15), (0.67, 0.71, 0.20)):
            fab(cv, x, b, s, 1.0, dim=0.9)
        fab(cv, 0.30, 0.86, 0.44, 1.0)
    else:
        _uc_wide(cv)
    return fin(cv, 'gold', 'gold')


def earth_disc(cv, cx, cy, r, light=(-0.6, -0.4, 0.5)):
    ef = earth_field(cv, r)
    return orb(cv, cx, cy, r, ef, light=light, amb=0.03, gamma=0.8, atmo='#8fc8ff', atmo_s=0.8)


def lunar_ground(cv, hz, near='#9e9c96', far='#66655f', ncr=5):
    rng = cv.rng
    g = vgrad(far, near, hz, 1.0)
    n = noise(rng, 16, 4)
    g = g * (0.86 + 0.28 * n[..., None])
    cv.over(np.clip(g, 0, 1), band(hz, 1.2, 1.0))
    for _ in range(int(ncr * (XMAX - XMIN))):
        x = randx(rng)
        t = rng.random()
        y = hz + 0.03 + t ** 1.3 * (0.97 - hz)
        d = (y - hz) / (1 - hz)
        rx = (0.02 + 0.05 * rng.random()) * (0.35 + 1.2 * d)
        ry = rx * (0.16 + 0.22 * d)
        cm = ell(x, y, rx, ry, soft=1.2)
        cv.mul(cm, 0.35)
        cv.add('#ffffff', np.clip(shift(cm, rx * 0.12, ry * 0.35) - cm, 0, 1) * 0.28)
    cv.add('#d8d4cc', np.clip(1 - np.abs(YN - hz) / 0.01, 0, 1) * 0.25)


def _uc_wide(cv):
    hz = 0.50
    cv.fill(vgrad('#010207', '#070a16', 0, hz))
    milkyway(cv, 0.6, 0.15, ang=-12, width=0.16, strength=0.12)
    starfield(cv, 40, 0.45, big=1)
    earth_disc(cv, -0.10, hz - 0.03, 0.09, light=(0.7, -0.5, 0.5))
    lunar_ground(cv, hz, near='#8c8a84', far='#55544f', ncr=4)
    # the road the copies are built along
    cv.over('#6e6c66', poly([(0.64, 1.05), (0.96, 1.05), (0.615, hz + 0.008), (0.595, hz + 0.008)], soft=1.0) * 0.45)
    # the line of copies, finished near, bare foundations far
    zs = [1.0, 1.5, 2.2, 3.2, 4.6, 6.5, 9.0]
    for i in reversed(range(len(zs))):
        z = zs[i]
        t = i / float(len(zs) - 1)
        x = 0.60 + 0.46 / z
        b = hz + 0.42 / z
        s = 0.28 / z
        stage = 1.0 - t
        fab(cv, x, b, s, stage, dim=1.0 - 0.35 * t, glowk=1.0 - 0.4 * t)
        if 0.15 < stage < 0.95:
            # a construction gantry over the unfinished hall, with a welding spark
            gh = s * 0.75
            g = flines([[(x - s * 0.55, b - s * 0.04), (x - s * 0.55, b - gh)], [(x + s * 0.55, b - s * 0.04), (x + s * 0.55, b - gh)],
                        [(x - s * 0.6, b - gh), (x + s * 0.6, b - gh)]], max(0.002, s * 0.02))
            cv.shape(g, '#e0a030', bevel=0, gloss=0, shadow=0, outline=0.5, ow=0.002)
            cv.shape(line([(x + s * 0.1, b - gh), (x + s * 0.1, b - s * 0.30)], max(0.0015, s * 0.008)), '#c8ccd2', bevel=0, shadow=0,
                     outline=0.3, ow=0.002)
            glowdot(cv, x + s * 0.1, b - s * 0.30, max(0.003, s * 0.02), '#ffe080', g=4, strength=1.0)
    # small carriers on the road
    for (x, y, s) in ((0.77, 0.96, 0.045), (0.66, 0.66, 0.015)):
        cv.shape(rrect(x - s, y - s * 0.5, x + s, y, s * 0.15), '#d8a030', bevel=0.004, gloss=0.4, shadow=0.3, outline=0.6, ow=0.003)
        cv.shape(rect(x - s * 0.8, y - s * 0.9, x + s * 0.3, y - s * 0.5), '#9aa0a8', bevel=0.003, gloss=0.3, shadow=0, outline=0.5, ow=0.003)
    # the great factory in front
    fab(cv, 0.22, 0.93, 0.58, 1.0)
    # sparks and furnace light on the ground
    cv.add('#ff9a40', blur(ell(0.22, 0.95, 0.20, 0.03), 0.02) * 0.4)


# ------------------------------------------------------------ Statite Power Constellation
def hz_statite_power_constellation():
    cv = Canvas(7424)
    if ICON:
        _spc_icon(cv)
    else:
        _spc_wide(cv)
    return fin(cv, 'gold', 'gold')


def tiny_sail(cv, x, y, s, col='#e8eef6', dark=False, ang=0.0):
    P = rotf(x, y, ang)
    c = [P(-s, -s * 0.55), P(s * 0.9, -s * 0.7), P(s, s * 0.55), P(-s * 0.9, s * 0.7)]
    m = poly(c)
    if dark:
        cv.over('#1a1410', m * 0.95)
        cv.add('#ffd27a', edge(m, mw(0.008, 0.002)) * 0.6)
    else:
        cv.shape(m, hgrad(lighten(col, 0.3), darken(col, 0.3), x - s, x + s), bevel=0, gloss=0, shadow=0, outline=0.45, ow=mw(0.006, 0.002))
        cv.add('#ffffff', ell(x - s * 0.3, y - s * 0.2, s * 0.4, s * 0.25, soft=2.0) * m * 0.6)
    return m


def _spc_icon(cv):
    cv.fill(vgrad('#020103', '#120804'))
    starfield(cv, 20, 0.5, big=0)
    sun_disc(cv, 0.5, 1.30, 0.70, corona=0.35)
    cx, cy, rx, ry = 0.5, 0.40, 0.33, 0.10
    n = 10
    pts = [E_pt(cx, cy, rx, ry, a) for a in np.linspace(0, 360, n, endpoint=False) + 18]
    for (x, y) in pts:
        dx, dy = x - cx, y - cy
        Ln = math.hypot(dx, dy) or 1
        ex, ey = x + dx / Ln * 0.5, y + (dy / Ln) * 0.25 - 0.45
        cv.add('#ffe6a0', line([(x, y), (ex, ey)], 0.009, soft=1.0) * 0.55)
    cv.add('#ffd27a', ring(cx, cy, rx, ry, 0.006) * 0.2)
    back = [(x, y) for (x, y) in pts if y < cy]
    front = [(x, y) for (x, y) in pts if y >= cy]
    for (x, y) in back + front:
        cv.glow(ell(x, y, 0.03), '#fff0b0', 0.03, 0.5)
        tiny_sail(cv, x, y, 0.042, ang=-8)


def _spc_wide(cv):
    rng = cv.rng
    cv.fill(vgrad('#010103', '#0a0604', 0, 0.5))
    starfield(cv, 40, 0.45, big=1)
    scx, scy, sr = 0.5, 2.05, 1.62
    disc = sun_disc(cv, scx, scy, sr, corona=0.12)
    # prominences on the limb
    for (x, h) in ((-0.12, 0.05), (1.08, 0.04), (0.30, 0.03)):
        yl = scy - math.sqrt(max(0.0, sr * sr - (x - scx) ** 2))
        cv.add('#ff6a30', blur(arc(x, yl, 0.04, h, 180, 360, 0.008), 0.004) * 0.8)
    # habitats far away at the sides
    cx, cy = 0.5, 0.62
    # the rings of sails, and their hair-thin beams outward to habitats far off
    rings = [(0.14, 16), (0.27, 30), (0.41, 46), (0.56, 62), (0.73, 80), (0.92, 100)]
    guide = Z()
    for (rx, n) in rings:
        guide = union(guide, ring(cx, cy, rx, rx * 0.30, 0.003))
    cv.add('#ffe6a0', guide * (1 - disc * 0.6) * 0.25)
    cv.mul(guide * disc, 0.25)
    beams = Z()
    habs = []
    sails = []
    for ri, (rx, n) in enumerate(rings):
        ry = rx * 0.30
        for j, a in enumerate(np.linspace(0, 360, n, endpoint=False) + ri * 7):
            x, y = E_pt(cx, cy, rx, ry, a)
            sails.append((x, y, 0.0045 + 0.010 * max(0.0, y - 0.38)))
            if ri >= 4 and j % 3 == 0:
                dx, dy = x - cx, (y - cy) / 0.30
                Ln = math.hypot(dx, dy) or 1
                ex, ey = x + dx / Ln * 0.7, y + dy / Ln * 0.7 * 0.30 - 0.22
                beams = union(beams, line([(x, y), (ex, ey)], 0.0014, soft=1.0))
    cv.add('#fff0c0', beams * 0.5)
    for (x, y) in ((-0.20, 0.16), (0.08, 0.10), (0.92, 0.09), (1.20, 0.18), (0.50, 0.04)):
        glowdot(cv, x, y, 0.005, '#ffe8b0', g=4)
        cv.shape(rrect(x - 0.016, y - 0.005, x + 0.016, y + 0.005, 0.004), '#d8dce2', bevel=0.002, gloss=0.4, shadow=0, outline=0.4, ow=0.002)
    dark_q, lit_q = [], []
    for (x, y, s) in sails:
        on_sun = disc[min(H - 1, max(0, int(y * (U - 1)))), min(W - 1, max(0, int(X0 + x * (U - 1))))] > 0.5
        P = rotf(x, y, -6)
        q = [P(-s, -s * 0.55), P(s * 0.9, -s * 0.7), P(s, s * 0.55), P(-s * 0.9, s * 0.7)]
        (dark_q if on_sun else lit_q).append(q)
    dm = fpolys(dark_q)
    cv.over('#1a1208', dm * 0.95)
    cv.add('#ffd27a', edge(dm, 0.003) * 0.5)
    lm = fpolys(lit_q)
    cv.glow(lm, '#fff0c0', 0.006, 0.5)
    cv.shape(lm, '#e8eef6', bevel=0, gloss=0, shadow=0, outline=0.4, ow=0.002)
    cv.add('#fff6e0', lm * 0.3)
    cv.add('#fff0c0', np.clip(1 - np.abs(YN - (scy - sr)) / 0.05, 0, 1) * 0.2)


# ------------------------------------------------------------ Venus Sunshade
def hz_venus_sunshade():
    cv = Canvas(7425)
    if ICON:
        _vs_icon(cv)
    else:
        _vs_wide(cv)
    return fin(cv, 'gold', 'gold')


def venus_field(cv, r, cream='#f2e4b8'):
    n = noise(cv.rng, 2.2 / r, 4)
    n2 = noise(cv.rng, 6.0 / r, 2)
    col = C(cream) * (0.88 + 0.18 * n[..., None]) + C('#c8a050') * (np.clip((n2 - 0.55) * 1.5, 0, 1) * 0.25)[..., None]
    return np.clip(col, 0, 1)


def slats(cv, c, n, col='#2a2420', lit='#ffd060', gap=0.35, ow=None):
    """A slatted screen inside the quad c = [tl, tr, br, bl]: n slats, each lit on its sunward (upper) edge."""
    allm = Z()
    for i in range(n):
        v0 = (i + gap * 0.5) / n
        v1 = (i + 1 - gap * 0.5) / n
        m = poly([quad_pt(c, 0, v0), quad_pt(c, 1, v0), quad_pt(c, 1, v1), quad_pt(c, 0, v1)])
        cv.shape(m, col, bevel=0, gloss=0, shadow=0, outline=0.5, ow=ow or mw(0.006, 0.002))
        cv.add(lit, np.clip(m - shift(m, 0, mw(0.012, 0.003)), 0, 1) * 0.85)
        allm = union(allm, m)
    return allm


def _vs_icon(cv):
    cv.fill('#020203')
    starfield(cv, 18, 0.5, big=0)
    sx, sy, sr = 0.02, 0.76, 0.17
    vx, vy, vr = 0.70, 0.42, 0.25
    cv.add('#ffcf60', blur(poly([(sx, sy - 0.12), (vx, vy - vr - 0.02), (vx + 0.1, vy), (sx + 0.1, sy + 0.05)], soft=3), 0.04) * 0.25)
    d = dist(sx, sy)
    cv.add('#ffa020', np.clip(1 - (d - sr) / 0.22, 0, 1) ** 2 * (d > sr * 0.98) * 0.9)
    cv.over(rgrad(sx + 0.06, sy - 0.05, sr * 1.1, '#fffbe6', '#ffbc20'), ell(sx, sy, sr, soft=1.0))
    vd, _ = orb(cv, vx, vy, vr, venus_field(cv, vr), light=(-0.7, 0.35, 0.6), amb=0.06, gamma=0.8, atmo='#ffe8a0', atmo_s=0.9)
    shm = np.clip((YN - (vy - 0.01)) / 0.06, 0, 1)
    cv.mul(vd * shm, 0.72)
    # the slatted screen between them
    c = [(0.27, 0.30), (0.47, 0.35), (0.47, 0.86), (0.27, 0.91)]
    cv.shape(poly([(0.25, 0.28), (0.49, 0.33), (0.49, 0.88), (0.25, 0.93)]), '#4a4238', bevel=0.008, gloss=0.3, shadow=0, outline=0.85)
    cv.over('#ffd060', poly(c) * 0.5)
    slats(cv, c, 6, col='#16130f', lit='#ffd870', gap=0.22)


def _vs_wide(cv):
    rng = cv.rng
    cv.fill('#010102')
    starfield(cv, 40, 0.45, big=1)
    sx, sy = -0.18, 0.40
    d = dist(sx, sy)
    cv.add('#ffb030', np.clip(1 - d / 0.55, 0, 1) ** 2.5 * 0.7)
    sunstar(cv, sx, sy, 0.04, col='#fffbea', glow='#ffd060', spikes=6, slen=0.35, sw=0.004, halo=3, strength=1.0, rot0=10)
    # Venus: a huge crescent, lit from the far left
    vx, vy, vr = 1.10, 0.54, 0.56
    vd, lam = orb(cv, vx, vy, vr, venus_field(cv, vr, cream='#fbecb8'), light=(-0.95, -0.05, -0.30), amb=0.0, gamma=0.55,
                  atmo='#ffe8a0', atmo_s=1.4)
    cv.add('#fff4c8', vd * np.clip(lam, 0, 1) ** 2 * 0.35)
    # the shadow of the screen spreading over the cloud tops
    shd = blur(poly([(0.40, 0.52), (1.10, 0.44), (1.10, 0.74), (0.40, 0.80)]), 0.025)
    cv.mul(shd * vd, 0.82)
    cv.add('#7a5a30', shd * vd * np.clip(lam, 0, 1) * 0.12)
    # light streaming past the screen
    cv.add('#ffd890', blur(poly([(sx, sy - 0.02), (0.6, 0.02), (0.62, 0.08), (sx, sy + 0.02)]), 0.03) * 0.25)
    # the screen: a vast window blind of tilted mirror slats, seen from its sunward side
    c = [(0.10, 0.10), (0.58, 0.20), (0.58, 0.86), (0.10, 0.98)]
    cv.mul(blur(poly(c), 0.01), 0.6)
    fr = union(line([c[0], c[1]], 0.008), line([c[1], c[2]], 0.008), line([c[2], c[3]], 0.008), line([c[3], c[0]], 0.008))
    m = slats(cv, c, 22, col='#2c2620', lit='#ffd27a', gap=0.32, ow=0.002)
    gl = np.clip(1 - dist(0.22, 0.30) / 0.4, 0, 1)
    cv.add('#fff0c0', m * gl * 0.25)
    cv.shape(fr, '#8a8070', bevel=0.003, gloss=0.4, shadow=0, outline=0.6, ow=0.003)
    # small tenders working along its edges
    for (u, v) in ((0.25, 0.0), (0.7, 0.0), (1.0, 0.35), (1.0, 0.7), (0.45, 1.0)):
        x, y = quad_pt(c, u, v)
        x += 0.02 if u == 1.0 else 0.0
        y += -0.02 if v == 0.0 else (0.02 if v == 1.0 else 0.0)
        cv.shape(rrect(x - 0.012, y - 0.006, x + 0.012, y + 0.006, 0.003), '#d8dce2', bevel=0.003, gloss=0.5, shadow=0, outline=0.5, ow=0.002)
        glowdot(cv, x + 0.012, y, 0.003, '#8fd8ff', g=4)
        glowdot(cv, x - 0.01, y - 0.004, 0.0025, '#ff6a40', g=3)


# ------------------------------------------------------------ British Interplanetary Society
def hz_british_interplanetary_society():
    cv = Canvas(7426)
    if ICON:
        _bis_icon(cv)
    else:
        _bis_room(cv)
    return fin(cv, 'silver', 'silver')


def sash(cv, x0, y0, x1, y1, pane='#24344e', frame='#f4f2ec', arch='#b04a30', ow=None):
    ow = ow or mw(0.01, 0.003)
    cv.shape(rect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012), frame, bevel=0.006, gloss=0.3, shadow=0.3, outline=0.7, ow=ow)
    gl = rect(x0, y0, x1, y1)
    cv.shape(gl, vgrad(lighten(pane, 0.25), pane, y0, y1), bevel=0.004, depth=-1, gloss=0.5, shadow=0, outline=0.4, ow=ow)
    bars = union(rect(x0, (y0 + y1) / 2 - 0.007, x1, (y0 + y1) / 2 + 0.007), rect((x0 + x1) / 2 - 0.005, y0, (x0 + x1) / 2 + 0.005, y1))
    cv.over(frame, bars * 0.95)
    cv.add('#a8c0e0', poly([(x0, y1), (x0 + (x1 - x0) * 0.35, y0), (x0 + (x1 - x0) * 0.55, y0), (x0 + (x1 - x0) * 0.2, y1)]) * gl * 0.25)
    if arch:
        cv.shape(rect(x0 - 0.02, y0 - 0.045, x1 + 0.02, y0 - 0.014), arch, bevel=0.004, gloss=0.2, shadow=0, outline=0.6, ow=ow)


def _bis_icon(cv):
    n = noise(cv.rng, 60, 2)
    cv.fill(np.clip(full3('#e6d6aa') * (0.9 + 0.2 * n[..., None]), 0, 1))
    courses = rects([(XMIN, y, XMAX, y + 0.004) for y in np.arange(0.0, 1.0, 0.03)])
    cv.over('#b8a478', courses * 0.5)
    # stucco ground floor and a string course
    cv.shape(rect(XMIN, 0.50, XMAX, 1.05), vgrad('#f4f0e6', '#d8d2c4', 0.5, 1.0), bevel=0.006, gloss=0.2, shadow=0.3, outline=0.6)
    cv.over('#c8c0b0', rects([(XMIN, y, XMAX, y + 0.004) for y in np.arange(0.56, 1.0, 0.06)]) * 0.6)
    cv.shape(rect(XMIN, 0.47, XMAX, 0.505), '#f6f4ee', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)
    # upper windows with gauged red-brick arches
    sash(cv, 0.36, 0.13, 0.50, 0.40)
    sash(cv, 0.66, 0.13, 0.80, 0.40)
    # the door with its fanlight and the emblem above
    cv.shape(rect(0.39, 0.55, 0.61, 0.92), '#f4f2ec', bevel=0.008, gloss=0.3, shadow=0.35, outline=0.7)
    door = rect(0.415, 0.665, 0.585, 0.92)
    cv.shape(door, vgrad('#1e2a48', '#0e1424', 0.665, 0.92), bevel=0.01, gloss=0.4, shadow=0, outline=0.7)
    cv.over('#2c3a5c', rects([(0.435, 0.70, 0.49, 0.79), (0.51, 0.70, 0.565, 0.79), (0.435, 0.81, 0.49, 0.90), (0.51, 0.81, 0.565, 0.90)]) * 0.9)
    cv.shape(ell(0.555, 0.80, 0.009), '#e0b040', bevel=0.004, gloss=0.7, shadow=0, outline=0.5)
    fan = ell(0.50, 0.665, 0.085, 0.075) * (YN < 0.665)
    cv.shape(fan, '#2a3a58', bevel=0.004, depth=-1, gloss=0.4, shadow=0, outline=0.6)
    for a in (200, 240, 270, 300, 340):
        cv.over('#f4f2ec', line([(0.5, 0.665), (0.5 + 0.085 * math.cos(math.radians(a)), 0.665 + 0.075 * math.sin(math.radians(a)))], 0.006) * fan)
    # the emblem: a ringed planet with a rocket climbing past it
    ex, ey = 0.50, 0.535
    cv.shape(ell(ex, ey, 0.05), '#1e2a48', bevel=0.01, gloss=0.5, shadow=0.3, outline=0.75)
    cv.shape(ring(ex, ey, 0.05, 0.05, 0.01), '#e0b040', bevel=0.004, gloss=0.6, shadow=0, outline=0.4)
    cv.shape(ell(ex - 0.008, ey + 0.008, 0.018), '#e0b040', bevel=0.006, gloss=0.5, shadow=0, outline=0.5)
    cv.over('#f6e6a8', rot(np.clip(ell(ex - 0.008, ey + 0.008, 0.032, 0.008) - ell(ex - 0.008, ey + 0.008, 0.024, 0.005), 0, 1), 20, ex - 0.008, ey + 0.008))
    rk = rot(union(ell(ex + 0.018, ey - 0.012, 0.007, 0.02), poly([(ex + 0.011, ey + 0.0), (ex + 0.025, ey + 0.0), (ex + 0.018, ey + 0.012)])), -35,
             ex + 0.018, ey - 0.006)
    cv.shape(rk, '#f4f2ec', bevel=0.004, gloss=0.5, shadow=0, outline=0.5, ow=0.006)
    # ground-floor window and the railings
    sash(cv, 0.10, 0.58, 0.28, 0.82, arch=None, frame='#f8f6f0')
    sash(cv, 0.72, 0.58, 0.90, 0.82, arch=None, frame='#f8f6f0')
    rl = union(rect(XMIN, 0.86, 0.36, 0.875), rect(0.64, 0.86, XMAX, 0.875),
               rects([(x, 0.86, x + 0.008, 0.96) for x in list(np.arange(0.02, 0.36, 0.035)) + list(np.arange(0.65, 1.0, 0.035))]))
    cv.shape(rl, '#16181c', bevel=0.003, gloss=0.5, shadow=0.3, outline=0.4)
    cv.shape(rect(0.38, 0.92, 0.62, 0.96), '#c8c2b4', bevel=0.006, gloss=0.3, shadow=0.3, outline=0.6)


def _bis_room(cv):
    rng = cv.rng
    VX, VY, SX, SY = 0.50, 0.36, 0.46, 0.27

    def W(Xr, Yr, s):
        return (VX + Xr * SX * s, VY + Yr * SY * s)
    S = 3.6

    def quad(Xr0, Yr0, s0, Xr1, Yr1, s1, axis):
        if axis == 'x':
            return poly([W(Xr0, Yr0, s0), W(Xr0, Yr0, s1), W(Xr0, Yr1, s1), W(Xr0, Yr1, s0)])
        if axis == 'y':
            return poly([W(Xr0, Yr0, s0), W(Xr1, Yr0, s0), W(Xr1, Yr0, s1), W(Xr0, Yr0, s1)])
        return poly([W(Xr0, Yr0, s0), W(Xr1, Yr0, s0), W(Xr1, Yr1, s0), W(Xr0, Yr1, s0)])
    cv.fill(vgrad('#5a4434', '#7a5c44', 0.0, 0.12))
    lw = quad(-1, -1, 1, 0, 1, S, 'x')
    rw = quad(1, -1, 1, 0, 1, S, 'x')
    flm = quad(-1, 1, 1, 1, 1, S, 'y')
    bw = quad(-1, -1, 1, 1, 1, 1, 'z')
    cv.over(hgrad('#4a3424', '#6a4c34', XMIN, 0.04), lw)
    cv.over(hgrad('#7a5a40', '#5a3e2a', 0.96, XMAX), rw)
    fc = vgrad('#6a2a24', '#3a1612', 0.62, 1.0) * (0.9 + 0.2 * noise(rng, 30, 2)[..., None])
    cv.over(np.clip(fc, 0, 1), flm)
    cv.over('#d8c8a8', bw)

    def shelves(m, x0, x1, y0, y1, rows):
        cv.over('#4a2e1a', m)
        for i in range(rows):
            ya = y0 + (y1 - y0) * i / rows
            yb = y0 + (y1 - y0) * (i + 1) / rows
            x = x0
            while x < x1:
                w = 0.008 + 0.01 * rng.random()
                hh = (yb - ya) * (0.65 + 0.3 * rng.random())
                col = ['#7a2a24', '#2a4a6a', '#3a5a32', '#8a6a30', '#5a3a5a', '#a89a80'][int(rng.integers(0, 6))]
                cv.over(col, rect(x, yb - hh, x + w, yb - 0.004) * m)
                x += w + 0.0015
            cv.over('#6a4426', rect(x0, yb - 0.006, x1, yb) * m)
    # back wall: shelves left, the tall window, a cabinet of models right
    sh_m = rect(0.04, 0.10, 0.40, 0.62)
    shelves(sh_m, 0.04, 0.40, 0.10, 0.62, 5)
    wx0, wx1, wy0, wy1 = 0.50, 0.80, 0.08, 0.56
    win = rect(wx0, wy0, wx1, wy1)
    cv.over(vgrad('#5a6a7c', '#8a96a4', wy0, wy1), win)
    # the street outside: terraces opposite, a lamp, rain
    opp = rect(wx0, 0.20, wx1, 0.46)
    cv.over('#3e4652', opp * win)
    cv.add('#ffd890', rects([(x, y, x + 0.022, y + 0.035) for x in np.arange(wx0 + 0.02, wx1, 0.06) for y in (0.25, 0.34)]) * win * 0.55)
    cv.over('#2a2e34', rect(wx0, 0.46, wx1, wy1) * win)
    cv.add('#ffd890', blur(rect(0.70, 0.47, 0.715, 0.56), 0.006) * win * 0.5)
    cv.shape(rect(0.705, 0.30, 0.711, 0.50), '#1a1c20', bevel=0, shadow=0, outline=0, ow=0.002)
    glowdot(cv, 0.708, 0.30, 0.008, '#ffd27a', g=4)
    rain = Z()
    for _ in range(90):
        x, y = wx0 + rng.random() * (wx1 - wx0), wy0 + rng.random() * (wy1 - wy0)
        rain = union(rain, line([(x, y), (x - 0.008, y + 0.035)], 0.0015, soft=1.0))
    cv.add('#c8d4e0', rain * win * 0.5)
    cv.add('#ffffff', win * 0.06)
    frm = union(rect(wx0 - 0.015, wy0 - 0.015, wx1 + 0.015, wy0), rect(wx0 - 0.015, wy1, wx1 + 0.015, wy1 + 0.02),
                rect(wx0 - 0.015, wy0, wx0, wy1), rect(wx1, wy0, wx1 + 0.015, wy1), rect(wx0, 0.315, wx1, 0.327),
                rects([(wx0 + (wx1 - wx0) * f - 0.004, wy0, wx0 + (wx1 - wx0) * f + 0.004, wy1) for f in (1 / 3., 2 / 3.)]))
    cv.shape(frm, '#efe8da', bevel=0.003, gloss=0.3, shadow=0.2, outline=0.5, ow=0.003)
    cv.over('#8a4a3a', rect(wx0 - 0.03, wy0 - 0.04, wx0 - 0.015, wy1 + 0.02) * 0.9)
    cv.over('#8a4a3a', rect(wx1 + 0.015, wy0 - 0.04, wx1 + 0.03, wy1 + 0.02) * 0.9)
    # display shelves with spacecraft models on the right of the back wall
    cv.over('#4a2e1a', rect(0.86, 0.12, 0.97, 0.60))
    for y in (0.27, 0.43, 0.60):
        cv.over('#6a4426', rect(0.86, y - 0.008, 0.97, y))
    cv.shape(union(poly([(0.915, 0.13), (0.925, 0.17), (0.925, 0.25), (0.905, 0.25), (0.905, 0.17)]),
                   poly([(0.895, 0.262), (0.905, 0.23), (0.905, 0.262)]), poly([(0.935, 0.262), (0.925, 0.23), (0.925, 0.262)])), '#e8e4dc',
             bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.002)
    cv.shape(ring(0.915, 0.37, 0.035, 0.012, 0.006), '#c8ccd2', bevel=0.002, gloss=0.5, shadow=0, outline=0.4, ow=0.002)
    cv.shape(ell(0.915, 0.37, 0.008), '#9aa0a8', bevel=0.002, gloss=0.5, shadow=0, outline=0.4, ow=0.002)
    cv.shape(union(poly([(0.88, 0.585), (0.95, 0.585), (0.935, 0.555), (0.895, 0.555)]), rect(0.906, 0.50, 0.924, 0.556), ell(0.915, 0.495, 0.012)),
             '#c8b890', bevel=0.003, gloss=0.5, shadow=0.2, outline=0.5, ow=0.002)
    # the left wall: more shelves, receding
    lsh = quad(-1, -0.85, 1.05, 0, 0.95, 3.3, 'x')
    cv.over('#3a2414', lsh)
    for Yr in np.linspace(-0.85, 0.95, 7):
        cv.over('#6a4426', line([W(-1, Yr, 1.05), W(-1, Yr, 3.3)], 0.006) * lsh)
    for Yr in np.linspace(-0.85, 0.95, 7)[:-1]:
        for s in np.linspace(1.08, 3.25, 40):
            a, b = W(-1, Yr + 0.04, s), W(-1, Yr + 0.27, s)
            col = ['#7a2a24', '#2a4a6a', '#3a5a32', '#8a6a30', '#a89a80'][int(rng.integers(0, 5))]
            cv.over(col, line([a, b], 0.006 * s * 0.6, soft=1.0) * lsh * 0.85)
    # the right wall: framed drawings
    for (s0, s1) in ((1.2, 1.7), (2.0, 2.6)):
        fm = quad(1, -0.75, s0, 0, -0.1, s1, 'x')
        cv.shape(fm, '#2a1c14', bevel=0, gloss=0, shadow=0.2, outline=0.5, ow=0.003)
        inner = quad(1, -0.70, s0 + 0.04, 0, -0.15, s1 - 0.04, 'x')
        cv.over('#ece4d0', inner)
        cv.over('#2a4a7a', line([W(1, -0.42, s0 + 0.1), W(1, -0.38, s1 - 0.1)], 0.004) * inner)
    # pendant lamps
    for (x, y) in ((0.34, 0.20), (0.66, 0.20)):
        cv.shape(line([(x, 0.0), (x, y)], 0.003), '#2a1c14', bevel=0, shadow=0, outline=0, ow=0.002)
        cv.shape(poly([(x - 0.04, y + 0.03), (x + 0.04, y + 0.03), (x + 0.015, y), (x - 0.015, y)]), '#2a4a3a', bevel=0.004, gloss=0.5, shadow=0,
                 outline=0.5, ow=0.003)
        glowdot(cv, x, y + 0.035, 0.012, '#ffe0a0', g=4)
        cv.add('#ffd890', blur(poly([(x - 0.04, y + 0.03), (x + 0.04, y + 0.03), (x + 0.2, 0.80), (x - 0.2, 0.80)]), 0.03) * 0.12)
    # members of many decades round the table: the far ones first
    human(cv, 0.50, 0.66, 0.24, d=1, body='#4a3a2c', skin='#d8a888', hair='#8a8a8a', arm=(70, 40), arm2=(60, 40), lean=0.35, sh=0.2,
          legs='#3a2e24')                                                                         # 1930s, at the head
    human(cv, 0.27, 0.80, 0.33, d=1, body='#1e3a6a', skin='#b88660', hair='#1a1410', arm=(95, 40), arm2=(70, 50), lean=0.7, sh=0.2,
          legs='#1e3a6a')                                                                         # 1950s
    human(cv, 0.73, 0.80, 0.33, d=-1, body='#a8602a', skin='#d8a888', hair='#6a4a2a', arm=(95, 40), arm2=(70, 50), lean=0.7, sh=0.2,
          legs='#5a3a1e')                                                                         # 1970s
    # the long table and the drawings
    cv.mul(blur(poly([(0.22, 0.98), (0.80, 0.98), (0.66, 0.68), (0.36, 0.68)]), 0.015), 0.45)
    tt = poly([(0.22, 0.90), (0.78, 0.90), (0.63, 0.64), (0.37, 0.64)])
    cv.shape(tt, vgrad('#7a4a28', '#a8703e', 0.64, 0.90), bevel=0.006, gloss=0.5, shadow=0.3, outline=0.7, ow=0.004)
    cv.shape(poly([(0.22, 0.90), (0.78, 0.90), (0.78, 0.93), (0.22, 0.93)]), '#5a3418', bevel=0.004, gloss=0.3, shadow=0, outline=0.6, ow=0.004)
    sheet2 = poly([(0.55, 0.80), (0.72, 0.83), (0.66, 0.69), (0.53, 0.68)])
    cv.shape(sheet2, '#e8e2d2', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.4, ow=0.003)
    sheet = poly([(0.31, 0.875), (0.64, 0.885), (0.60, 0.69), (0.40, 0.685)])
    cv.shape(sheet, '#f4f0e6', bevel=0.003, gloss=0.2, shadow=0.25, outline=0.4, ow=0.003)
    # the drawing of a great starship: engine bell, a row of propellant spheres, a long spine with a payload bay
    ink = '#203c80'
    bell = poly([(0.36, 0.74), (0.405, 0.775), (0.405, 0.795), (0.36, 0.83)])
    tanks = ells([(0.44 + i * 0.038, 0.783 - i * 0.004, 0.019, 0.017) for i in range(4)])
    art = union(np.clip(bell - shrink(bell, 0.005), 0, 1), np.clip(tanks - shrink(tanks, 0.005), 0, 1),
                line([(0.405, 0.785), (0.60, 0.768)], 0.005), rect(0.585, 0.755, 0.605, 0.778))
    cv.over(ink, art * sheet * 0.9)
    cv.over(ink, union(line([(0.56, 0.75), (0.68, 0.78)], 0.003), ring(0.62, 0.74, 0.028, 0.012, 0.004)) * sheet2 * 0.7)
    cv.over(ink, rects([(0.36, 0.845, 0.46, 0.85), (0.36, 0.858, 0.43, 0.863), (0.52, 0.85, 0.60, 0.855)]) * sheet * 0.6)
    # the near ones
    human(cv, 0.12, 1.01, 0.48, d=1, body='#5a4430', skin='#e0b896', hair='#3a2a1c', arm=(100, 45), arm2=(80, 50), lean=0.8, sh=0.3,
          legs='#4a3a2a', back=True)                                                              # three-piece suit
    human(cv, 0.88, 1.01, 0.48, d=-1, body='#6a6e76', skin='#8a5a3c', hair='#1a1410', arm=(100, 45), arm2=(80, 50), lean=0.8, sh=0.3,
          legs='#2a2c34', back=True)                                                              # 2000s jumper
    human(cv, 1.06, 1.03, 0.52, d=-1, body='#8ab0d0', skin='#f0c8a0', hair='#c8a040', arm=(60, 20), arm2=10, lean=0.3, sh=0.3,
          legs='#5a7a9a')                                                                         # a member of tomorrow


ICONS = {
    'hz_tech_ocean_worlds': hz_tech_ocean_worlds,
    'hz_tech_closed_ecosystems': hz_tech_closed_ecosystems,
    'hz_tech_beamed_propulsion': hz_tech_beamed_propulsion,
    'hz_tech_self_replicating_machines': hz_tech_self_replicating_machines,
    'hz_tech_launch_loops': hz_tech_launch_loops,
    'hz_tech_statites': hz_tech_statites,
    'hz_tech_planetary_sunshades': hz_tech_planetary_sunshades,
    'hz_tech_generation_ships': hz_tech_generation_ships,
    'hz_tech_gravitational_lensing': hz_tech_gravitational_lensing,
    'hz_cryobot_hangar': hz_cryobot_hangar,
    'hz_enceladus_abyssal_observatory': hz_enceladus_abyssal_observatory,
    'hz_soil_bed_scrubbers': hz_soil_bed_scrubbers,
    'hz_vernadsky_biosphere': hz_vernadsky_biosphere,
    'hz_beamrider_terminal': hz_beamrider_terminal,
    'hz_seed_factory': hz_seed_factory,
    'hz_universal_constructor': hz_universal_constructor,
    'hz_space_fountain': hz_space_fountain,
    'hz_statite_daylight_array': hz_statite_daylight_array,
    'hz_polesitter_relay': hz_polesitter_relay,
    'hz_statite_power_constellation': hz_statite_power_constellation,
    'hz_sunlight_bureau': hz_sunlight_bureau,
    'hz_venus_sunshade': hz_venus_sunshade,
    'hz_worldship_provisioning_yard': hz_worldship_provisioning_yard,
    'hz_generation_school': hz_generation_school,
    'hz_british_interplanetary_society': hz_british_interplanetary_society,
    'hz_microlensing_observatory': hz_microlensing_observatory,
}

SPLASH = ['hz_enceladus_abyssal_observatory', 'hz_vernadsky_biosphere', 'hz_universal_constructor', 'hz_statite_power_constellation',
          'hz_venus_sunshade', 'hz_british_interplanetary_society']

if __name__ == '__main__':
    from sheet import run
    keys = None
    if MODE == 'splash' and len(sys.argv) <= 1:
        keys = SPLASH
    run('icons_r7_td', 'r7_td', keys=keys, procs=int(os.environ.get('TD_PROCS', '3')))
