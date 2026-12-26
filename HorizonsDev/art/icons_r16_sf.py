"""Round 16 "Sunward" - batch SF: 6 story pictures shared by the 18 stories, of
content/r16/staging/SF/_work/art_SF.tsv. Painter r16-art, 2026-12-08.

Event convention of round 11 (the @event kind): 256 x 256 story picture with the wooden frame, rendered with
PAINT_MODE=event into out/r16_sf/event/ (as icons_r15_ls.py). The look follows r16-look's models: silver and gold
films, a dark lattice veil over the Sun, dark terraced cuts on Mercury's pale ground.

    $env:PAINT_MODE='event'; python icons_r16_sf.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r16_sf/event
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3                                                # noqa: F401
from icons_r11_wm import figure                                                  # noqa: F401
from icons_r15_lk import R, star_point                                           # noqa: F401
from icons_r16_st import lingrad, quad, quad_pts, film, flecks, sun, hexgrid, beam, GOLD_F, SILV_F  # noqa: F401
from icons_r16_mf import mercury_ground, terraced_pit                            # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
WARM = '#ffd890'


def ellipse_pts(cx, cy, rx, ry, tilt, n, jitter=0.0, rng=None, a0=0.0, a1=360.0):
    out = []
    ta = math.radians(tilt)
    for k in range(n):
        t = math.radians(a0 + (a1 - a0) * (k + (rng.random() * jitter if rng is not None else 0)) / n)
        x0, y0 = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x0 * math.cos(ta) + y0 * math.sin(ta), cy - x0 * math.sin(ta) + y0 * math.cos(ta), t))
    return out


def silhouette_people(cv, specs, rim=WARM):
    """Dark figures against a bright window, a warm rim light on their window side."""
    for (x, base, s, d, pose) in specs:
        figure(cv, x, base, s, d=d, pose=pose, coat='#0e1018', legs='#0a0c12', skin='#14161e', hat='hair', hatc='#0a0a10', sh=0.0)


def station(cv, cx, cy, s, col='#0c0e14', rim=None):
    """A small ring station in silhouette: a wheel, a hub, a long truss with panels."""
    w = sub(ell(cx, cy, s, s * 0.35), ell(cx, cy, s * 0.82, s * 0.26))
    hub = ell(cx, cy, s * 0.12, s * 0.10)
    truss = rot(R(cx - s * 0.05, cy - s * 0.65, cx + s * 0.05, cy + s * 0.45), -6, cx, cy)
    pan = union(rot(R(cx - s * 0.55, cy - s * 0.66, cx - s * 0.07, cy - s * 0.54), -6, cx, cy),
                rot(R(cx + s * 0.07, cy - s * 0.66, cx + s * 0.55, cy - s * 0.54), -6, cx, cy))
    spokes = lines([((cx, cy), (cx + s * 0.9 * math.cos(t), cy + s * 0.3 * math.sin(t))) for t in np.linspace(0, 6.283, 7)[:-1]], s * 0.03)
    m = union(w, hub, truss, pan, spokes)
    cv.over(col, m)
    if rim:
        cv.add(rim, sub(m, shift(m, -0.006, 0.004)) * 0.6)
    return m


# ===================================================================================== stories
@event('space', 'stellar', stars=40)
def hz_sw_ev_fields(cv):
    # close to a huge white-gold Sun filling the left side: a small boxy work craft unrolling a vast sheet of mirror-bright
    # film; finished silver and gold fields hanging in a loose line beyond it; a faint dotted grid of empty berths
    sun(cv, -0.30, 0.46, 0.62, glow=0.35, halo=1.0)
    K.rays(cv, -0.30, 0.46, '#fff0c0', n=16, strength=0.08, length=1.6)
    # the empty berths: faint dotted rings in a receding grid
    for j, y in enumerate((0.20, 0.30, 0.42)):
        for i in range(4):
            x = 0.58 + i * (0.10 + 0.03 * j) + j * 0.02
            r_ = 0.012 + 0.006 * j
            cv.add('#8ac8ff', ells([(x + r_ * math.cos(t), y + r_ * 0.45 * math.sin(t), 0.0025, 0.0025) for t in np.linspace(0, 6.283, 9)[:-1]]) * 0.6)
    # finished fields beyond, in a loose line, smaller with distance
    for k, (x, y, s_) in enumerate(((0.48, 0.20, 0.035), (0.62, 0.14, 0.028), (0.75, 0.10, 0.022), (0.86, 0.07, 0.017))):
        for m_ in (-1, 1):
            film(cv, x + m_ * s_ * 0.9, y + m_ * s_ * 0.2, (s_ * 0.8, -s_ * 0.15), (s_ * 0.25, s_ * 0.7),
                 face='gold' if m_ < 0 else 'silver', sh=0.2, ol=0.4, glint=False)
    # the vast sheet being unrolled from the craft's drum, down and to the left, mirror-bright and catching the Sun
    roll = (0.66, 0.56)
    sheet = [(0.60, 0.52), (0.72, 0.60), (0.40, 0.98), (0.10, 0.80)]
    sm = poly(sheet)
    cv.mul(blur(shift(sm, 0.02, 0.03), 0.02), 0.5)
    cv.over(lingrad('#ffffff', '#8a96a8', (0.20, 0.70), (0.66, 0.70)), sm)
    cv.add('#fff4d0', blur(sm * ell(0.26, 0.80, 0.22, 0.14), 0.05) * 0.85)
    cv.over('#5a6474', lines([((0.60 + (0.72 - 0.60) * t, 0.52 + 0.08 * t), (0.10 + 0.30 * t, 0.80 + 0.18 * t)) for t in (0.33, 0.66)], 0.002) * sm * 0.5)
    cv.over('#5a6474', sub(sm, poly([(0.61, 0.53), (0.71, 0.60), (0.40, 0.965), (0.12, 0.80)])) * 0.8)
    # the drum and the boxy craft holding it
    drum = rot(rrect(roll[0] - 0.08, roll[1] - 0.022, roll[0] + 0.08, roll[1] + 0.022, 0.02), -34, *roll)
    S(cv, drum, lingrad('#ffffff', '#7a8494', (0.60, 0.50), (0.72, 0.62)), bv=0.008, gl=0.8, sh=0.4, ol=0.6)
    box = rot(R(0.72, 0.48, 0.86, 0.60), -12, 0.79, 0.54)
    S(cv, box, lingrad('#e8ecf0', '#3a4048', (0.72, 0.48), (0.86, 0.60)), bv=0.012, gl=0.5, sh=0.4, ol=0.6)
    D(cv, rot(R(0.75, 0.51, 0.80, 0.55), -12, 0.79, 0.54), GOLD_F[1])
    S(cv, rot(R(0.86, 0.50, 0.97, 0.53), -12, 0.79, 0.54), '#2a4fb3', bv=0.004, gl=0.6, sh=0.2)
    for (x, y) in ((0.70, 0.50), (0.72, 0.60)):
        S(cv, line([(x, y), (0.75, 0.54)], 0.008), '#a8b0bc', bv=0.002, sh=0.1)
    glowdot(cv, 0.88, 0.60, 0.006, '#7ad0ff', 0.9)
    # hard light, deep shadow: darken the sides turned from the Sun
    cv.mul(lingrad('#000000', '#ffffff', (0.4, 0.5), (1.0, 0.5))[..., 0] * 0.25)


@event('moon', 'stellar')
def hz_sw_ev_quarry(cv):
    # Mercury's grey cratered ground under a black sky, a huge glaring Sun on the horizon: a wide terraced pit of dark
    # rock, a long straight mass-driver track of ring coils running off to the horizon with a small bright load flying
    # from its end, suited workers and machines tiny at the pit edge
    hz = 0.50
    cv.fill('#010103')
    K.stars(cv, 20, region=lambda x, y: y < hz - 0.05 and x > 0.45)
    sun(cv, 0.16, hz + 0.02, 0.24, glow=0.5, halo=1.0)
    K.rays(cv, 0.16, hz, '#fff6d8', n=12, strength=0.16, length=1.0)
    mercury_ground(cv, hz, top='#d8d4ce', bot='#7a7470', craters=10)
    cv.add('#fff4e0', blur(band(hz - 0.01, hz + 0.03) * ell(0.16, hz, 0.4, 0.2), 0.02) * 0.7)
    # the mass driver: from the right foreground to the horizon, coils shrinking with distance
    near, far = (1.02, 0.86), (0.62, hz + 0.005)
    coils = Z()
    rail = Z()
    for k in range(16):
        t = (k / 15.0) ** 1.6
        x, y = near[0] + (far[0] - near[0]) * t, near[1] + (far[1] - near[1]) * t
        s_ = 0.040 * (1 - t) + 0.005
        coils = union(coils, ring(x, y, s_ * 0.30, s_, s_ * 0.18))
    rail = poly([(near[0], near[1] + 0.05), (far[0], far[1] + 0.003), (far[0], far[1] - 0.002), (near[0], near[1] - 0.02)])
    S(cv, rail, '#5a5e66', bv=0.004, gl=0.4, sh=0.3, ol=0.5)
    S(cv, coils, '#b07a50', bv=0.004, gl=0.6, sh=0.2, ol=0.5)
    # the load leaving the muzzle, climbing into the black sky
    cv.add('#fff0c0', line([(far[0], far[1] - 0.005), (0.70, hz - 0.18)], 0.003) * 0.5)
    glowdot(cv, 0.70, hz - 0.18, 0.008, '#ffffff', 1.0)
    # the terraced pit, front left
    terraced_pit(cv, 0.40, 0.80, 0.36, 0.13, steps=5, rock='#3e3a38')
    for k in range(3):
        cv.over('#0a0806', sub(ell(0.40, 0.80 + k * 0.02, 0.36 * (1 - k * 0.2), 0.13 * (1 - k * 0.2)),
                              shift(ell(0.40, 0.80 + k * 0.02, 0.36 * (1 - k * 0.2), 0.13 * (1 - k * 0.2)), 0.02, 0)) * 0.5)
    # tiny workers and a machine at the pit's far rim, long shadows away from the Sun
    for (x, s_) in ((0.50, 0.050), (0.54, 0.046), (0.62, 0.044)):
        base = 0.672 + (x - 0.5) * 0.02
        cv.mul(line([(x, base), (x + 0.06, base + 0.004)], 0.004), 0.5)
        figure(cv, x, base, s_, d=-1, pose='stand', coat='#f2f2f0', legs='#d8d8d4', skin='#c8a888', hat='helmet', hatc='#f4f4f2', sh=0.0)
    S(cv, R(0.24, 0.645, 0.32, 0.675), '#d8a030', bv=0.004, gl=0.5, sh=0.3)
    S(cv, line([(0.28, 0.65), (0.34, 0.62), (0.36, 0.66)], 0.006), '#8a8a90', bv=0.002, sh=0.1)
    for x in (0.25, 0.31):
        S(cv, ell(x, 0.678, 0.01), '#2a2a30', bv=0.002, sh=0.1)


@event('space', 'stellar', stars=0)
def hz_sw_ev_glitter(cv):
    # the window of an orbital city: the Sun a bright disc with a scatter of tiny sparkling points round its rim and two
    # thin bright arcs of glinting points bowed round it; people at the window in silhouette, one pointing
    cv.fill(vgrad('#1a1c26', '#0a0a10', 0.0, 1.0))
    win = rrect(0.08, 0.08, 0.92, 0.70, 0.08)
    cv.over('#010104', win)
    K.stars(cv, 40, region=lambda x, y: 0.10 < x < 0.90 and 0.10 < y < 0.68)
    cx, cy = 0.52, 0.36
    sun(cv, cx, cy, 0.075, glow=1.2, halo=1.0)
    rng = cv.rng
    pts = []
    for _ in range(40):
        t = rng.random() * 6.283
        d = 0.085 + 0.06 * rng.random() ** 1.5
        pts.append((cx + d * math.cos(t), cy + d * math.sin(t), rng.uniform(0, 180)))
    flecks(cv, pts, 0.004, sparkle=0.8)
    for (rx, ry, tilt) in ((0.26, 0.11, 12), (0.20, 0.15, -30)):
        arcp = [p for p in ellipse_pts(cx, cy, rx, ry, tilt, 34, 0.5, rng, a0=190, a1=350)]
        flecks(cv, [(x, y, rng.uniform(0, 180)) for (x, y, t) in arcp], 0.0045, sparkle=0.9)
    cv.add(WARM, blur(win, 0.1) * 0.06)
    # the window frame, mullions
    frame = sub(rrect(0.06, 0.06, 0.94, 0.72, 0.09), win)
    S(cv, frame, '#3a3e4a', bv=0.012, gl=0.4, sh=0.0, ol=0.5)
    S(cv, R(0.495, 0.08, 0.505, 0.70), '#2a2e38', bv=0.003, sh=0.0)
    # the sill and the people at it
    S(cv, R(0.0, 0.72, 1.0, 0.76), '#4a4e5a', bv=0.006, gl=0.4, sh=0.2)
    figure(cv, 0.30, 1.04, 0.52, d=1, pose='point', coat='#10121a', legs='#0a0c12', skin='#181a22', hat='hair', sh=0.0)
    figure(cv, 0.52, 1.06, 0.48, d=1, pose='stand', coat='#0e1018', legs='#0a0c12', skin='#181a22', hat='bun', sh=0.0)
    figure(cv, 0.74, 1.05, 0.40, d=-1, pose='stand', coat='#12141c', legs='#0a0c12', skin='#181a22', hat='hair', sh=0.0)
    cv.add(WARM, blur(ell(0.52, 0.80, 0.4, 0.16), 0.05) * 0.08)


@event('space', 'stellar', stars=60)
def hz_sw_ev_rings(cv):
    # the Sun seen from far off through concentric bands of countless tiny glinting films, the inner bands closed into a
    # fine dark lattice that dims the disc to a deep amber glow; a small silhouetted station in front for scale
    cx, cy = 0.54, 0.42
    disc = sun(cv, cx, cy, 0.15, glow=1.0, dim=0.65, halo=0.8)
    edge, node, cid = hexgrid(0.022, 0.003, ang=0, ox=cx, oy=cy)
    inner = ell(cx, cy, 0.19, 0.19 * 0.95)
    cv.mul(inner * 0.35)
    cv.over('#1a0a04', edge * inner * 0.8)
    cv.add('#ffc060', node * inner * 0.6)
    rng = cv.rng
    for i, (rx, ry, n) in enumerate(((0.24, 0.10, 140), (0.30, 0.13, 170), (0.37, 0.16, 200), (0.45, 0.19, 220))):
        pts = []
        for (x, y, t) in ellipse_pts(cx, cy, rx, ry, -8, n, 1.0, rng):
            if math.sin(t) < 0 and (x - cx) ** 2 + (y - cy) ** 2 < 0.19 ** 2:
                continue
            pts.append((x + rng.normal(0, 0.006), y + rng.normal(0, 0.006), rng.uniform(0, 180)))
        flecks(cv, pts, 0.004 + 0.0008 * i, sparkle=0.6, a=0.9)
        cv.add('#ffcf70', rot(ring(cx, cy, rx, ry, 0.012), -8, cx, cy) * 0.10)
    station(cv, 0.20, 0.82, 0.13, rim='#ffb050')


@event('lab', 'stellar')
def hz_sw_ev_beam(cv):
    # a calm control room in a space city: a big round dial on a wall display (eight segments in four colours),
    # operators at desks; through a wide window a thin bright beam leaving a ring of solar films towards a tiny far
    # starship with a broad sail
    cv.fill(vgrad('#1a2a40', '#0a1018', 0.0, 1.0))
    # the wide window, upper right
    win = rrect(0.44, 0.08, 0.96, 0.52, 0.03)
    cv.over('#020206', win)
    K.stars(cv, 30, region=lambda x, y: 0.46 < x < 0.94 and 0.10 < y < 0.50)
    sun(cv, 0.58, 0.34, 0.040, glow=1.5, halo=0.9)
    rng = cv.rng
    pts = [(x, y, rng.uniform(0, 180)) for (x, y, t) in ellipse_pts(0.58, 0.34, 0.10, 0.04, -10, 70, 1.0, rng)]
    flecks(cv, pts, 0.0045, sparkle=0.6)
    beam(cv, (0.62, 0.32), (0.88, 0.16), 0.004, '#ffe0a0', a=0.9)
    sail = quad(0.895, 0.155, (0.018, -0.006), (0.006, 0.018))
    cv.over('#fff4d8', sail)
    cv.glow(sail, '#ffe8b0', 0.01, 0.8)
    S(cv, sub(rrect(0.42, 0.06, 0.98, 0.54, 0.04), win), '#2a3446', bv=0.01, gl=0.4, sh=0.0, ol=0.5)
    cv.add(WARM, blur(win, 0.06) * 0.05)
    # the wall display with the dial, left
    S(cv, R(0.04, 0.10, 0.38, 0.52), '#0c1220', bv=0.01, gl=0.4, sh=0.3, ol=0.6)
    dx_, dy_, r = 0.21, 0.31, 0.15
    cols = ('#4aa8ff', '#4aa8ff', '#4aa8ff', '#ff9a3a', '#ff9a3a', '#f0e070', '#e8604a', '#e8604a')
    for k, c in enumerate(cols):
        m = sub(pie(dx_, dy_, r, k * 45 + 1.5, k * 45 + 43.5), ell(dx_, dy_, r * 0.45))
        cv.over(c, m * 0.85)
        cv.glow(m, c, 0.01, 0.25)
    S(cv, ell(dx_, dy_, r * 0.36), '#1a2232', bv=0.006, gl=0.5, sh=0.1)
    cv.over('#ffffff', line([(dx_, dy_), (dx_ + r * 0.95 * math.cos(math.radians(150)), dy_ - r * 0.95 * math.sin(math.radians(150)))], 0.004))
    # desks with glowing screens, operators sitting
    S(cv, poly([(0.0, 0.76), (1.0, 0.76), (1.0, 0.84), (0.0, 0.84)]), vgrad('#3a4a60', '#1a2232', 0.76, 0.84), bv=0.006, gl=0.4, sh=0.3)
    for (x, d) in ((0.22, 1), (0.60, 1), (0.84, -1)):
        S(cv, R(x - 0.07, 0.62, x + 0.07, 0.72), '#0c1220', bv=0.004, gl=0.4, sh=0.3)
        cv.over(vgrad('#3a8ac8', '#1a4a7a', 0.63, 0.71), R(x - 0.06, 0.63, x + 0.06, 0.71))
        cv.glow(R(x - 0.06, 0.63, x + 0.06, 0.71), '#5ab0ff', 0.03, 0.3)
        S(cv, R(x - 0.01, 0.72, x + 0.01, 0.76), '#2a3446', bv=0.002, sh=0.1)
    figure(cv, 0.12, 0.98, 0.36, d=1, pose='sit', coat='#3a4a5e', legs='#1e2632', skin=SKINS[1], hat='hair', sh=0.1)
    figure(cv, 0.48, 0.98, 0.36, d=1, pose='sit', coat='#5a4a3e', legs='#1e2632', skin=SKINS[3], hat='bun', sh=0.1)
    figure(cv, 0.94, 0.98, 0.36, d=-1, pose='sit', coat='#3e4a3a', legs='#1e2632', skin=SKINS[2], hat='hair', sh=0.1)
    S(cv, R(-0.02, 0.84, 1.02, 1.02), vgrad('#1a2232', '#0a0e16', 0.84, 1.0), bv=0.004, sh=0.0)


@event('space', 'stellar', stars=50)
def hz_sw_ev_mirrors(cv):
    # split view: left, a ring of thin round mirrors in orbit throwing a soft beam onto red, frost-streaked Mars; right,
    # a vast dark slatted shade hanging between the Sun and yellow cloud-covered Venus, casting it into shadow
    # --- left: Mars and its mirrors
    K.planet(cv, 0.22, 0.86, 0.30, 'mars', light=(0.3, -0.9))
    cv.add('#fff0c8', blur(ell(0.26, 0.64, 0.10, 0.04), 0.03) * 0.55)
    cone = poly([(0.10, 0.30), (0.38, 0.28), (0.32, 0.64), (0.18, 0.65)])
    cv.add('#ffe8b0', blur(cone, 0.03) * 0.40)
    for (x, y, t) in ellipse_pts(0.24, 0.26, 0.16, 0.05, 0, 9):
        S(cv, rot(ell(x, y, 0.028, 0.011), -10, x, y), lingrad('#ffffff', '#8a96a8', (x - 0.03, y - 0.01), (x + 0.03, y + 0.01)), bv=0.004, gl=0.9, sh=0.2, ol=0.5)
        glowdot(cv, x - 0.01, y - 0.003, 0.003, '#ffffff', 0.7)
    # --- right: the Sun's glare, the slatted shade, Venus darkened behind it
    sun(cv, 1.06, 0.06, 0.12, glow=1.0, halo=1.0)
    K.planet(cv, 0.76, 0.80, 0.18, 'venus', light=(0.6, -0.8))
    vd = ell(0.76, 0.80, 0.18, soft=1.0)
    cv.over('#2c1a0a', vd * lingrad('#ffffff', '#000000', (0.66, 0.70), (0.86, 0.88))[..., 0] * 0.78)
    cv.add('#ffe8a0', sub(vd, shift(ell(0.76, 0.80, 0.18, soft=2.0), -0.025, 0.03)) * 0.6)
    cv.img = cv.img * (1 - vd[..., None] * 0.35) + vd[..., None] * 0.35 * cv.img[..., :1] * C('#ffcc66') * 1.2
    shade_pts = [(0.62, 0.30), (0.96, 0.36), (0.90, 0.54), (0.56, 0.48)]
    sm = poly(shade_pts)
    cv.over('#0c0d12', sm * 0.92)
    sl = Z()
    for k in range(1, 9):
        t = k / 9.0
        a0 = (shade_pts[0][0] + (shade_pts[3][0] - shade_pts[0][0]) * t, shade_pts[0][1] + (shade_pts[3][1] - shade_pts[0][1]) * t)
        a1 = (shade_pts[1][0] + (shade_pts[2][0] - shade_pts[1][0]) * t, shade_pts[1][1] + (shade_pts[2][1] - shade_pts[1][1]) * t)
        sl = union(sl, line([a0, a1], 0.004))
    cv.over('#5a5e6a', sl * sm * 0.8)
    cv.add('#ffe0a0', sub(sm, shift(sm, -0.006, 0.006)) * 0.5)
    # --- the split: a thin dark divider
    cv.over('#0a0806', R(0.495, 0.0, 0.505, 1.0))


if __name__ == '__main__':
    run(__name__, ICONS, 'r16_sf', procs=3)
