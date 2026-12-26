"""Round 16 "Sunward" - batch ST: 7 marker buttons (First Field, the stage marker, the beam digits, the Beam Receiver,
the feedstock) of content/r16/staging/ST/_work/art_ST.tsv. Painter r16-art, 2026-12-08.

The look agrees with r16-look's models (look/models/SHEET_MODELS_R16.png): collector fields are thin flat films with
silver and gold faces on a fine frame, the Sun a bright gold-white disc; the veil a dark hex lattice.

    python icons_r16_st.py [ids] --procs 4                                                        -> out/r16_st/icon
The helpers here (sun, film, hex lattice, beam) are reused by icons_r16_mf.py, icons_r16_dy.py and icons_r16_sf.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r15_lk import R, star_point, body_disc                               # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
GOLD_F = ('#ffe890', '#e4a424', '#7a4a08')
SILV_F = ('#ffffff', '#c8d0dc', '#5e6878')
SUN_CORE, SUN_MID, SUN_EDGE = '#fffef4', '#ffe27a', '#ff9e2a'
SPACE_KW = dict(stars=45)


# ===================================================================================== helpers (shared with MF DY SF)
def lingrad(c0, c1, p0, p1):
    """Linear colour gradient from point p0 (colour c0) to p1 (c1), as an image."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n2 = dx * dx + dy * dy or 1e-6
    t = np.clip(((XN - p0[0]) * dx + (YN - p0[1]) * dy) / n2, 0, 1)[..., None]
    return C(c0) * (1 - t) + C(c1) * t


def quad_pts(cx, cy, u, v):
    (ux, uy), (vx, vy) = u, v
    return [(cx - ux - vx, cy - uy - vy), (cx + ux - vx, cy + uy - vy), (cx + ux + vx, cy + uy + vy), (cx - ux + vx, cy - uy + vy)]


def quad(cx, cy, u, v):
    """A parallelogram centred at (cx, cy) with half-edge vectors u and v."""
    return poly(quad_pts(cx, cy, u, v))


def film(cv, cx, cy, u, v, face='gold', grid=0, glint=True, sh=0.25, ol=0.5, frame=True):
    """One collector film: a thin flat sheet on a fine frame, lit from its upper-left corner."""
    lt, md, dk = GOLD_F if face == 'gold' else SILV_F
    pts = quad_pts(cx, cy, u, v)
    m = poly(pts)
    S(cv, m, lingrad(lt, dk, pts[0], pts[2]), bv=0.004, gl=0.9, sh=sh, ol=ol)
    if grid:
        g = Z()
        for k in range(1, grid):
            t = 2.0 * k / grid - 1
            g = union(g, line([(cx - u[0] + t * v[0], cy - u[1] + t * v[1]), (cx + u[0] + t * v[0], cy + u[1] + t * v[1])], mw(0.006, 0.0025)),
                      line([(cx + t * u[0] - v[0], cy + t * u[1] - v[1]), (cx + t * u[0] + v[0], cy + t * u[1] + v[1])], mw(0.006, 0.0025)))
        cv.over(darken(md, 0.45), g * m * 0.55)
    if frame:
        cv.over(darken(md, 0.55), sub(m, poly(quad_pts(cx, cy, (u[0] * 0.93, u[1] * 0.93), (v[0] * 0.90, v[1] * 0.90)))) * 0.7)
    if glint:
        gx, gy = pts[0][0] * 0.7 + cx * 0.3, pts[0][1] * 0.7 + cy * 0.3
        cv.add('#ffffff', blur(m * ell(gx, gy, max(abs(u[0]) + abs(v[0]), 0.02) * 0.6), 0.01) * 0.55)
    return m


def flecks(cv, pts, size, faces=('gold', 'silver'), a=1.0, sparkle=0.0):
    """Many tiny films at once (one mask per face): pts = [(x, y, ang_deg)], size = half-length."""
    ms = {f: Z() for f in faces}
    for i, (x, y, ang) in enumerate(pts):
        t = math.radians(ang)
        u = (size * math.cos(t), -size * math.sin(t))
        v = (size * 0.35 * math.sin(t), size * 0.35 * math.cos(t))
        ms[faces[i % len(faces)]] = union(ms[faces[i % len(faces)]], quad(x, y, u, v))
    for f, m in ms.items():
        lt, md, dk = GOLD_F if f == 'gold' else SILV_F
        cv.over(md, m * a)
        cv.add(lt, m * 0.35 * a)
        if sparkle:
            cv.glow(m, lt, size * 0.8, sparkle)
    return union(*ms.values())


def sun(cv, cx, cy, r, glow=0.5, dim=0.0, gran=True, core=SUN_CORE, mid=SUN_MID, edge=SUN_EDGE, halo=0.9):
    """The Sun: a bright disc with limb darkening, faint granulation and a warm glow; dim 0..1 darkens it to amber."""
    disc = ell(cx, cy, r, soft=1.0)
    if glow:
        cv.glow(disc, edge, min(r * glow, 0.22), halo * (1 - 0.6 * dim))
    img = rgrad(cx, cy, r, core, mid, 1.6) * 0.65 + rgrad(cx, cy, r, mid, edge, 3.0) * 0.35
    if dim:
        img = img * (1 - dim) + rgrad(cx, cy, r, '#d8761a', '#7a2a08', 1.4) * dim
    cv.over(img, disc)
    if gran:
        n = noise(cv.rng, max(6, int(28 * r / 0.3)), 2)
        cv.mul(disc * (n - 0.35).clip(0, 1), 0.10)
    cv.add(core, blur(ell(cx, cy, r * 0.75), r * 0.3) * 0.35 * (1 - dim))
    return disc


def hexgrid(s, w, ang=0.0, ox=0.0, oy=0.0):
    """-> (edge mask, node mask, cell id) of a pointy-top hex lattice of circumradius s, line width w, rotated ang."""
    a = math.radians(ang)
    x = (XN - ox) * math.cos(a) + (YN - oy) * math.sin(a)
    y = -(XN - ox) * math.sin(a) + (YN - oy) * math.cos(a)
    dx_, dy_ = math.sqrt(3) * s, 3.0 * s
    ax = np.round(x / dx_) * dx_
    ay = np.round(y / dy_) * dy_
    bx = np.round((x - dx_ / 2) / dx_) * dx_ + dx_ / 2
    by = np.round((y - dy_ / 2) / dy_) * dy_ + dy_ / 2
    da = (x - ax) ** 2 + (y - ay) ** 2
    db = (x - bx) ** 2 + (y - by) ** 2
    use_a = da < db
    cx = np.where(use_a, ax, bx)
    cy = np.where(use_a, ay, by)
    px, py = x - cx, y - cy
    norm = np.maximum(np.abs(px), np.maximum(np.abs(px * 0.5 + py * 0.8660254), np.abs(px * 0.5 - py * 0.8660254)))
    ap = 0.8660254 * s
    soft = 1.2 / U
    edge = np.clip((norm - (ap - w)) / soft, 0, 1).astype(np.float32)
    node = np.zeros_like(edge)
    for k in range(6):
        t = math.radians(30 + 60 * k)
        vx, vy = s * math.cos(t), s * math.sin(t)
        d = np.sqrt((px - vx) ** 2 + (py - vy) ** 2)
        node = np.maximum(node, np.clip((w * 1.6 - d) / soft, 0, 1))
    cid = (np.round(cx / dx_ * 2) * 7919 + np.round(cy / dy_ * 2)).astype(np.int64)
    return edge, node.astype(np.float32), cid


def beam(cv, p0, p1, w, col, core='#ffffff', a=1.0, spread=1.0):
    """A straight beam of light: a soft wide glow round a thin hot core."""
    m = line([p0, p1], w * spread)
    cv.glow(m, col, w * 3, 0.9 * a)
    cv.add(col, blur(m, w * 0.8) * a)
    cv.add(core, line([p0, p1], w * 0.35) * 0.9 * a)


# ===================================================================================== ST markers
@building('stellar', 'space', frame='steel', **SPACE_KW)
def hz_sw_first_field(cv):
    # one square golden film on its frame grid, tilted towards a large bright Sun rising at the lower-left corner
    sun(cv, 0.02, 1.00, 0.42, glow=0.7, halo=1.0)
    K.rays(cv, 0.02, 1.00, '#fff0b0', n=10, strength=0.12, length=1.0)
    film(cv, 0.60, 0.40, (0.26, -0.10), (0.10, 0.24), face='gold', grid=4, sh=0.35)
    cv.over('#e8a820', quad(0.60, 0.40, (0.26, -0.10), (0.10, 0.24)) * lingrad('#000000', '#ffffff', (0.4, 0.2), (0.8, 0.6))[..., 0] * 0.45)
    # light falling on it from the Sun, the frame's thin rim struts catching it
    cv.add('#fff6d0', blur(quad(0.58, 0.42, (0.27, -0.10), (0.10, 0.25)) * ell(0.40, 0.60, 0.25), 0.04) * 0.45)
    glowdot(cv, 0.35, 0.37, mw(0.016, 0.007), '#ffffff', 0.9)


@building('stellar', 'space', frame='steel', stars=35)
def hz_sw_stage(cv):
    # the Sun as a bright disc, ringed by thin glittering arcs of tiny gold flecks at different tilts
    cx, cy = 0.50, 0.50
    sun(cv, cx, cy, 0.15, glow=0.9)
    rng = cv.rng
    for (rx, ry, tilt, n) in ((0.37, 0.12, -22, 30), (0.33, 0.16, 28, 26), (0.40, 0.08, 4, 32)):
        pts = []
        for k in range(n):
            t = 2 * math.pi * k / n + rng.random() * 0.08
            x0, y0 = rx * math.cos(t), ry * math.sin(t)
            a = math.radians(tilt)
            x, y = cx + x0 * math.cos(a) + y0 * math.sin(a), cy - x0 * math.sin(a) + y0 * math.cos(a)
            front = math.sin(t) > 0
            if not front and (x - cx) ** 2 + (y - cy) ** 2 < 0.16 ** 2:
                continue            # behind the Sun
            pts.append((x, y, tilt + 90 * rng.random()))
        cv.over('#ffe8a0', rot(ring(cx, cy, rx, ry, mw(0.006, 0.002)), tilt, cx, cy) * 0.35)
        flecks(cv, pts, mw(0.020, 0.010), faces=('gold', 'gold', 'silver'), sparkle=0.5)


@building('stellar', 'space', frame='steel', stars=30)
def hz_sw_beam_research(cv):
    # a thin straight beam of pale blue light from the top right corner striking an atom symbol
    cv.add('#1a3a7a', blur(ell(0.42, 0.58, 0.40), 0.12) * 0.5)
    cx, cy = 0.40, 0.60
    beam(cv, (1.05, -0.05), (cx + 0.02, cy - 0.02), mw(0.030, 0.012), '#6ab8ff')
    for t in (0, 60, 120):
        orb = rot(ring(cx, cy, 0.25, 0.09, mw(0.022, 0.008)), t, cx, cy)
        cv.glow(orb, '#5ab0ff', 0.02, 0.6)
        S(cv, orb, '#d8ecff', bv=0.004, gl=0.7, sh=0.2, ol=0.5)
    S(cv, ell(cx, cy, 0.065), rgrad(cx - 0.02, cy - 0.02, 0.08, '#ffffff', '#6ab0ff'), bv=0.02, gl=0.9, sh=0.3, ol=0.5)
    cv.glow(ell(cx, cy, 0.06), '#bfe4ff', 0.06, 0.8)
    for t in (20, 140, 260):
        a = math.radians(t)
        glowdot(cv, cx + 0.25 * math.cos(a) * 0.9, cy - 0.09 * math.sin(a) * 2.2, mw(0.018, 0.008), '#bfe4ff', 0.9)


@building('stellar', 'space', frame='steel', stars=30)
def hz_sw_beam_industry(cv):
    # a thin straight beam of orange light from the top left corner striking a cog wheel
    cv.add('#7a3a1a', blur(ell(0.60, 0.60, 0.40), 0.12) * 0.4)
    cx, cy = 0.60, 0.60
    beam(cv, (-0.05, -0.05), (cx - 0.04, cy - 0.04), mw(0.030, 0.012), '#ff9a3a', core='#fff0d0')
    g = sub(union(ell(cx, cy, 0.22), *[rot(R(cx - 0.045, cy - 0.30, cx + 0.045, cy - 0.18), k * 36, cx, cy) for k in range(10)]),
            ell(cx, cy, 0.075))
    S(cv, g, lingrad('#e8eef4', '#4a525e', (cx - 0.25, cy - 0.25), (cx + 0.25, cy + 0.25)), bv=0.03, gl=0.6, sh=0.35, ol=0.55)
    D(cv, sub(ell(cx, cy, 0.15), ell(cx, cy, 0.12)), '#6a727e', bv=0.004)
    cv.glow(ell(cx - 0.10, cy - 0.10, 0.05), '#ffb060', 0.07, 0.9)
    cv.add('#ffcf8a', blur(g * ell(cx - 0.10, cy - 0.10, 0.14), 0.03) * 0.8)


@building('stellar', 'space', frame='steel', stars=35)
def hz_sw_receiver(cv):
    # a grid of many small antenna dipoles on a flat rectangular frame seen at an angle, a faint beam from above
    beam(cv, (0.62, -0.05), (0.52, 0.56), mw(0.05, 0.02), '#ffb070', core='#ffe8c8', a=0.45, spread=1.6)
    p = [(0.10, 0.60), (0.62, 0.42), (0.92, 0.66), (0.40, 0.88)]       # the frame's four corners in perspective
    fm = poly(p)
    S(cv, fm, lingrad('#5a626e', '#262a32', p[1], p[3]), bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    S(cv, sub(fm, poly([(0.15, 0.605), (0.62, 0.445), (0.87, 0.655), (0.40, 0.855)])), '#a8b0bc', bv=0.004, gl=0.5, sh=0.0, ol=0.4)
    d = Z()
    n, m = 7, 5
    for i in range(n):
        for j in range(m):
            s_, t_ = (i + 0.5) / n, (j + 0.5) / m
            x = p[0][0] + (p[1][0] - p[0][0]) * s_ + (p[3][0] - p[0][0]) * t_
            y = p[0][1] + (p[1][1] - p[0][1]) * s_ + (p[3][1] - p[0][1]) * t_
            d = union(d, line([(x - 0.022, y + 0.008), (x + 0.022, y - 0.008)], mw(0.010, 0.004)), line([(x, y), (x, y - 0.03)], mw(0.006, 0.0025)))
    S(cv, d, '#e8ecf0', bv=0.002, gl=0.6, sh=0.2, ol=0.45)
    cv.add('#ffc890', blur(fm * ell(0.52, 0.62, 0.22, 0.12), 0.04) * 0.45)
    for (x, y) in ((0.10, 0.60), (0.62, 0.42), (0.92, 0.66), (0.40, 0.88)):
        S(cv, R(x - 0.02, y - 0.02, x + 0.02, y + 0.02), '#8a929e', bv=0.004, sh=0.2)


@building('stellar', 'space', frame='steel', stars=40)
def hz_sw_beam_mirror(cv):
    # a round thin mirror in space reflecting a cone of sunlight down onto a small red planet
    sun(cv, 1.0, 0.0, 0.22, glow=0.8, halo=1.0)
    mx, my = 0.36, 0.30
    cone = poly([(mx - 0.13, my + 0.05), (mx + 0.10, my + 0.10), (0.78, 0.80), (0.56, 0.86)])
    cv.add('#ffe8a0', blur(cone, 0.04) * 0.35)
    cv.add('#ffe8a0', line([(0.96, 0.12), (mx + 0.06, my - 0.02)], mw(0.05, 0.02)) * 0.15)
    K.planet(cv, 0.70, 0.84, 0.17, 'mars', light=(-0.4, -0.8))
    cv.add('#ffe8b0', ell(0.66, 0.80, 0.08) * 0.25)
    rim = rot(ell(mx, my, 0.22, 0.09), -28, mx, my)
    S(cv, rim, '#8a929e', bv=0.008, gl=0.5, sh=0.35, ol=0.6)
    face = rot(ell(mx, my, 0.20, 0.075), -28, mx, my)
    cv.over(lingrad('#ffffff', '#9aa6b8', (mx - 0.15, my - 0.08), (mx + 0.15, my + 0.08)), face)
    cv.add('#fff8e0', blur(face * ell(mx + 0.05, my - 0.02, 0.08), 0.02) * 0.8)


@building('stellar', 'space', frame='steel', stars=30)
def hz_sw_feedstock(cv):
    # a small open crate holding rolled golden film and folded frame struts, a pale glow behind
    cv.add('#3a5a9a', blur(ell(0.5, 0.40, 0.36, 0.28), 0.10) * 0.55)
    # a bundle of folded frame struts leaning out of the crate's back corner (zigzag = folded at the joints)
    for k, x0 in enumerate((0.60, 0.66, 0.72)):
        pts = [(x0, 0.60), (x0 + 0.05, 0.46), (x0 - 0.01, 0.34), (x0 + 0.04, 0.20)]
        limb(cv, pts, mw(0.026, 0.011), '#c8d0dc')
        for (x, y) in pts[1:3]:
            S(cv, ell(x, y, mw(0.018, 0.008)), '#6a727e', bv=0.003, gl=0.5, sh=0.1)
    # rolls of film: cylinders seen end-on and from the side
    for (x, y, L) in ((0.52, 0.48, 0.28), (0.48, 0.56, 0.32)):
        body = rrect(x - L / 2, y - 0.045, x + L / 2, y + 0.045, 0.02)
        S(cv, body, vgrad('#fff0b0', '#9a6a14', y - 0.045, y + 0.045), bv=0.012, gl=0.9, sh=0.3, ol=0.5)
        S(cv, ell(x + L / 2, y, 0.022, 0.045), '#f8e0a0', bv=0.004, gl=0.7, sh=0.1, ol=0.5)
        D(cv, ell(x + L / 2, y, 0.008, 0.016), '#6a4a14')
    # the crate: front panel and side, open on top
    S(cv, poly([(0.16, 0.56), (0.74, 0.56), (0.74, 0.86), (0.16, 0.86)]), vgrad('#4a6aa0', '#1e2e4e', 0.56, 0.86), bv=0.012, gl=0.4, sh=0.4, ol=0.6)
    S(cv, poly([(0.74, 0.56), (0.86, 0.48), (0.86, 0.78), (0.74, 0.86)]), vgrad('#2e4670', '#141e34', 0.48, 0.86), bv=0.01, gl=0.3, sh=0.2, ol=0.6)
    cv.over('#c8a040', lines([((0.16, 0.66), (0.74, 0.66)), ((0.16, 0.76), (0.74, 0.76))], mw(0.010, 0.004)) * 0.7)
    for x in (0.20, 0.70):
        D(cv, R(x - 0.012, 0.58, x + 0.012, 0.84), '#8a929e')


if __name__ == '__main__':
    run(__name__, ICONS, 'r16_st', procs=4)
