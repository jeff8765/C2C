"""Round 11 "Grandeur" - unit buttons of batch UE (Nanotech to Stellar units, 18; five of them in space).

    python icons_r11_ue.py [ids] [--procs 4]      -> art/out/r11_ue/icon, big, sheets, lint

Painter r11-art-u2.  Craft motifs from icons_r11_ur, land vehicles / poses from icons_r11_ud; this module adds the
pressure-suited figure (suit()), a quadrotor, a six-legged robot and hazard stripes.  Sober future: a coilgun is a
long barrel with coils and capacitor banks, a garrison is people in suits beside pressurised hardware.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ur import trail, missile, plan, cloudbank, farshore            # noqa: F401
from icons_r11_ud import guy, tracked, tyre, screen, POSES_X, rubble        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


def suit(cv, cx, base, s, d=1, pose='stand', col='#eeeef0', trim='#8a929c', lamp=False, pack=True, weapon_=None, visor=None):
    """a person in a pressure suit: suit colour col, helmet with gold visor, life-support pack, optional helmet lamp"""
    p = POSES_X.get(pose, pose) if isinstance(pose, str) else pose
    if pack:
        J = dict(POSES[p]) if isinstance(p, str) else dict(p)
        P0, _ = pz(cx, base, s, d, **J)
        n_, p_ = P0['n'], P0['p']
        bx = (n_[0] + p_[0]) / 2 - d * s * 0.11
        by = (n_[1] + p_[1]) / 2 - s * 0.04
        S(cv, rrect(bx - s * 0.08, by - s * 0.16, bx + s * 0.08, by + s * 0.12, s * 0.03), darken(col, 0.12), bv=s * 0.03, gl=0.4, sh=0.3)
    P = person(cv, cx, base, s, d=d, pose=p, coat=col, legs=darken(col, 0.06), head='spacehelm', armour=trim, weapon_=weapon_,
               wang=None if isinstance(p, str) else 0)
    hx, hy = P['h']
    if visor:
        S(cv, ell(hx + d * s * 0.025, hy - s * 0.008, s * 0.07, s * 0.06), visor, bv=s * 0.03, gl=0.9, sh=0, ol=0.5)
    if lamp:
        lx, ly = hx + d * s * 0.04, hy - s * 0.10
        glowdot(cv, lx, ly, s * 0.022, '#fff8d8', 1.0)
        cv.add('#fff4c8', blur(poly([(lx, ly), (lx + d * s * 0.9, ly - s * 0.1), (lx + d * s * 0.9, ly + s * 0.35)]), 0.02) * 0.25)
    return P


def quadrotor(cv, x, y, r, col='#141418'):
    """a small four-rotor drone seen from slightly above"""
    m = union(line([(x - r, y - r * 0.4), (x + r, y + r * 0.4)], r * 0.28), line([(x - r, y + r * 0.4), (x + r, y - r * 0.4)], r * 0.28), ell(x, y, r * 0.35, r * 0.25))
    for dx, dy in ((-1, -0.4), (1, 0.4), (-1, 0.4), (1, -0.4)):
        m = union(m, ell(x + dx * r, y + dy * r, r * 0.42, r * 0.16))
    cv.over(col, m)


def hexapod(cv, x, base, s, d=1, col='#e8802a', load=None):
    """a small six-legged robot (s = body length) standing on base, optional block on its back"""
    by = base - s * 0.38
    for k in range(3):
        hx = x - s * 0.3 + k * s * 0.3
        thin(cv, lines([((hx, by), (hx - s * 0.12, by - s * 0.18)), ((hx - s * 0.12, by - s * 0.18), (hx - s * 0.2, base))], mw(0.009, 0.0035)), '#2a2a2e', sh=0.1)
    S(cv, rrect(x - s * 0.45, by - s * 0.14, x + s * 0.45, by + s * 0.08, s * 0.07), col, bv=s * 0.05, gl=0.5, sh=0.3)
    S(cv, ell(x + d * s * 0.48, by - s * 0.04, s * 0.11, s * 0.09), darken(col, 0.15), bv=s * 0.04, gl=0.5, sh=0.1)
    glowdot(cv, x + d * s * 0.52, by - s * 0.05, s * 0.03, '#7ae8ff', 0.8)
    if load:
        S(cv, rect(x - s * 0.3, by - s * 0.40, x + s * 0.3, by - s * 0.14), load, bv=0.006, gl=0.2, sh=0.25)


def hazard(cv, m, a='#e8c020', b='#1e1e1e', step=0.05, ang=45):
    """yellow and black hazard stripes inside mask m"""
    cv.over(a, m)
    segs = [((x, -0.5), (x + 1.5, 1.0)) for x in np.arange(-1.5, 1.5, step * 2)]
    cv.over(b, lines(segs, step * 0.7) * m)


def capacitor_bank(cv, x0, y0, x1, y1, col='#4a5058'):
    S(cv, rrect(x0, y0, x1, y1, 0.008), col, bv=0.008, gl=0.4, sh=0.25)
    n = max(2, int((x1 - x0) / 0.04))
    for k in range(n):
        xa = x0 + 0.008 + k * (x1 - x0 - 0.016) / n
        D(cv, rrect(xa, y0 + 0.008, xa + (x1 - x0 - 0.016) / n - 0.006, y1 - 0.008, 0.006), '#2a3038')
    D(cv, rect(x0 + 0.01, y0 + 0.004, x1 - 0.01, y0 + 0.01), '#e8c020')


# ===================================================================================== UE scenes
@unit('country', 'nanotech', tod='day', ground='#7a9a5a', clouds=0.3)
def hz_nanomedic_team(cv):
    S(cv, rrect(0.18, 0.74, 0.82, 0.80, 0.02), '#d8dce2', bv=0.008, gl=0.4, sh=0.35)          # the stretcher
    thin(cv, lines([((0.24, 0.80), (0.24, 0.86)), ((0.76, 0.80), (0.76, 0.86))], mw(0.012, 0.005)), '#8a9098', sh=0.2)
    S(cv, union(ell(0.40, 0.725, 0.18, 0.04), ell(0.66, 0.715, 0.05, 0.04)), '#8ab0d0', bv=0.012, gl=0.3, sh=0.1)   # the patient under a blanket
    S(cv, ell(0.68, 0.70, 0.04, 0.034), SKINS[2], bv=0.01, gl=0.2, sh=0)
    P = guy(cv, 0.22, 0.90, 0.48, d=1, pose='kneel', coat='#f2f4f6', legs='#c8dcec', head='cap', headc='#a8c8e0')
    P2 = guy(cv, 0.84, 0.92, 0.50, d=-1, pose='kneel', coat='#f2f4f6', legs='#c8dcec', head='cap', headc='#a8c8e0')
    hx, hy = P2['a1'][1]
    S(cv, rot(rrect(hx - 0.07, hy - 0.012, hx + 0.0, hy + 0.012, 0.008), -25, hx, hy), '#e8eef4', bv=0.004, gl=0.6, sh=0.2)   # the injector
    cv.glow(ell(hx - 0.07, hy - 0.03, 0.02), '#7ae0ff', 0.04, 1.0)
    rng = cv.rng
    for k in range(40):                                                                          # the silver cloud of specks
        x = 0.30 + 0.42 * rng.random()
        y = 0.50 + 0.18 * rng.random() - 0.12 * ((x - 0.5) ** 2) * 4
        cv.over('#ffffff', ell(x, y, 0.006 + 0.005 * rng.random()) * 0.9)
    cv.add('#cfe8ff', blur(ell(0.50, 0.60, 0.24, 0.08), 0.04) * 0.4)


@unit('steppe', 'transhuman', tod='day', ground='#9a9a6a', clouds=0.2)
def hz_coilgun_battery(cv):
    col = '#6a6e60'
    tracked(cv, 0.08, 0.66, 0.90, 0.10, col, wheels=5)
    S(cv, poly([(0.04, 0.80), (0.10, 0.70), (0.68, 0.70), (0.72, 0.80)]), col, bv=0.012, gl=0.3, sh=0.3)
    capacitor_bank(cv, 0.08, 0.58, 0.40, 0.70)                                                  # capacitor banks behind the gun
    S(cv, poly([(0.40, 0.70), (0.44, 0.58), (0.62, 0.58), (0.66, 0.70)]), lighten(col, 0.05), bv=0.012, gl=0.3, sh=0.3)
    a = math.radians(14)
    x0, y0, L = 0.52, 0.60, 0.46
    ux, uy = math.cos(a), -math.sin(a)
    S(cv, line([(x0, y0), (x0 + ux * L, y0 + uy * L)], mw(0.04, 0.016)), '#4a4e46', bv=0.004, gl=0.5, sh=0.25)   # the square barrel
    for k in range(7):                                                                           # the copper coils along it
        t = 0.12 + k * 0.12
        cx_, cy_ = x0 + ux * L * t, y0 + uy * L * t
        S(cv, rot(rrect(cx_ - 0.014, cy_ - 0.04, cx_ + 0.014, cy_ + 0.04, 0.008), 14, cx_, cy_), '#d07a3a', bv=0.006, gl=0.8, sh=0.15)
    mx, my = x0 + ux * L, y0 + uy * L
    cv.add('#ffffff', line([(mx + 0.02, my - 0.005), (1.1, my - 0.13)], mw(0.012, 0.005)) * 0.9)
    cv.glow(line([(mx + 0.02, my - 0.005), (1.1, my - 0.13)], 0.006), '#cfe8ff', 0.02, 0.8)
    glowdot(cv, mx + 0.01, my, 0.012, '#e8f4ff', 1.0)


@unit('steppe', 'stellar', tod='night', ground='#3a3e30')
def hz_free_electron_laser_battery(cv):
    col = '#4a4e56'
    for x in (0.14, 0.28, 0.58, 0.72):
        tyre(cv, x, 0.86, 0.05)
    S(cv, rrect(0.04, 0.68, 0.84, 0.82, 0.01), col, bv=0.012, gl=0.35, sh=0.35)                 # the long boxy carrier
    S(cv, poly([(0.84, 0.82), (0.84, 0.64), (0.92, 0.66), (0.96, 0.82)]), darken(col, 0.05), bv=0.01, gl=0.35, sh=0.3)
    S(cv, union(rrect(0.08, 0.58, 0.66, 0.68, 0.04)), '#8a929c', bv=0.02, gl=0.7, sh=0.3)      # the accelerator tube
    for x in np.arange(0.12, 0.64, 0.07):
        D(cv, rect(x, 0.58, x + 0.025, 0.68), '#c8a040')
    S(cv, union(ell(0.72, 0.56, 0.07, 0.06), rect(0.65, 0.56, 0.79, 0.68)), '#6a727c', bv=0.016, gl=0.6, sh=0.3)   # the beam turret
    bx, by = 0.75, 0.52
    beam = line([(bx, by), (0.98, 0.02)], mw(0.012, 0.005))
    cv.glow(beam, '#b84aff', 0.04, 1.0)
    cv.over('#f0d8ff', beam)
    glowdot(cv, bx, by, 0.02, '#e8c8ff', 1.0)


@unit('desert', 'transhuman', tod='day', clouds=0.15, ground='#c8b48a')
def hz_laser_point_defence(cv):
    col = '#a8a290'
    for x in (0.22, 0.44, 0.66):
        tyre(cv, x, 0.86, 0.065)
    S(cv, poly([(0.08, 0.84), (0.10, 0.62), (0.22, 0.56), (0.78, 0.56), (0.86, 0.64), (0.86, 0.84)]), vgrad(lighten(col, 0.15), darken(col, 0.2), 0.56, 0.84), bv=0.014, gl=0.35, sh=0.35)
    S(cv, rrect(0.34, 0.48, 0.62, 0.56, 0.02), darken(col, 0.05), bv=0.01, gl=0.4, sh=0.25)
    tx, ty = 0.48, 0.42                                                                          # the round mirror turret
    S(cv, ell(tx, ty, 0.10, 0.08), '#c8ccd2', bv=0.03, gl=0.8, sh=0.3)
    S(cv, ell(tx + 0.03, ty - 0.01, 0.045, 0.04), rgrad(tx + 0.02, ty - 0.02, 0.06, '#ffffff', '#5a7a9a'), bv=0.01, gl=0.9, sh=0, ol=0.5)
    rx, ry = 0.86, 0.14
    beam = line([(tx + 0.04, ty - 0.02), (rx, ry)], mw(0.008, 0.003))
    cv.glow(beam, '#ff2a1a', 0.02, 1.0)
    cv.over('#ffd8d0', beam)
    missile(cv, rx + 0.03, ry - 0.03, 0.07, -135, '#5a5a5e', flame=False)
    cv.glow(ell(rx, ry, 0.035), '#ffa040', 0.06, 1.0)
    cv.over('#fff4c0', star(rx, ry, 0.05, 8, 0.4))


@unit('country', 'transhuman', tod='day', ground='#6a9a48', clouds=0.2)
def hz_assault_drone_swarm(cv):
    cv.fill(vgrad('#5a7a9a', '#c8d4dc', 0.0, 0.72))
    K.hills(cv, 0.70, '#7a9a6a', 0.05)
    K.hills(cv, 0.82, '#5a8a48', 0.05)
    path = bez((0.02, 0.62), (0.30, 0.10), (0.98, 0.40), 40)
    rng = cv.rng
    for k in range(46):                                                                          # the ribbon of drones, nearer to the right
        t = k / 45.0
        x, y = path[int(t * 39)]
        w = 0.06 + 0.12 * math.sin(math.pi * t)
        ox, oy = (rng.random() - 0.5) * w * 1.4, (rng.random() - 0.5) * w
        quadrotor(cv, x + ox, y + oy, 0.014 + 0.040 * t ** 1.5)


@unit('field', 'transhuman')
def hz_smart_dust_cloud(cv):
    cv.fill(vgrad('#0a1410', '#1a3020', 0.0, 1.0))
    cv.over('#243a24', band(0.70, 1.1))
    S(cv, union(rrect(0.30, 0.62, 0.74, 0.74, 0.02), rrect(0.38, 0.54, 0.62, 0.63, 0.02)), '#3a4a3a', bv=0.01, gl=0.4, sh=0.3)   # the vehicle, lit up
    for x in (0.36, 0.50, 0.66):
        S(cv, ell(x, 0.76, 0.035), '#1e261e', bv=0.008, sh=0.1)
    cv.add('#e8c860', blur(union(rrect(0.30, 0.62, 0.74, 0.74, 0.02), rrect(0.38, 0.54, 0.62, 0.63, 0.02)), 0.006) * 0.35)
    rng = cv.rng
    pts = [(0.08 + 0.84 * rng.random(), 0.12 + 0.62 * rng.random()) for _ in range(28)]
    segs = []
    for i, (x, y) in enumerate(pts):
        near = sorted(pts, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)[1:3]
        segs += [((x, y), q) for q in near]
    cv.add('#c8e8c8', lines(segs, mw(0.005, 0.002)) * 0.4)
    for x, y in pts:
        glowdot(cv, x, y, 0.009, '#ffd860', 1.0)
    for _ in range(80):
        cv.add('#ffe8a0', ell(0.05 + 0.9 * rng.random(), 0.08 + 0.7 * rng.random(), 0.003) * 0.6)


@unit('country', 'nanotech', tod='day', ground='#8a9a6a', clouds=0.2)
def hz_swarm_builders(cv):
    blocks = '#a8a8a2'
    for r, (x0, x1) in enumerate(((0.06, 0.94), (0.14, 0.86), (0.24, 0.74), (0.34, 0.60))):      # the stepped wall
        y1 = 0.86 - r * 0.12
        for k, x in enumerate(np.arange(x0, x1 - 0.01, 0.10)):
            S(cv, rect(x, y1 - 0.11, min(x + 0.095, x1), y1), blocks if (k + r) % 2 else darken(blocks, 0.08), bv=0.008, gl=0.25, sh=0.25, ol=0.5)
    for x, base, d in ((0.20, 0.75, 1), (0.82, 0.75, -1), (0.36, 0.63, 1), (0.70, 0.51, -1), (0.52, 0.39, 1), (0.88, 0.87, -1)):   # robots climbing, each with a block
        hexapod(cv, x, base, 0.13, d=d, load=blocks)
    hexapod(cv, 0.58, 0.97, 0.18, d=-1, load=blocks)


@unit('steppe', 'transhuman', tod='dusk', ground='#6a5a4a', clouds=0.15, horizon=0.80)
def hz_utility_fog_crew(cv):
    S(cv, poly([(XMIN, 0.60), (0.24, 0.60), (0.28, 1.1), (XMIN, 1.1)]), vgrad('#8a6a50', '#3a2a20', 0.60, 1.0), bv=0.012, gl=0.15, sh=0.35)   # the two sides of the gap
    S(cv, poly([(0.80, 0.62), (XMAX, 0.62), (XMAX, 1.1), (0.76, 1.1)]), vgrad('#8a6a50', '#3a2a20', 0.62, 1.0), bv=0.012, gl=0.15, sh=0.35)
    cv.over('#2a1e1a', poly([(0.26, 0.80), (0.78, 0.80), (0.78, 1.1), (0.26, 1.1)]) * 0.6)
    deck_l = poly([(0.22, 0.585), (0.52, 0.585), (0.50, 0.62), (0.22, 0.62)])
    S(cv, deck_l, '#b8bcc4', bv=0.008, gl=0.6, sh=0.35)                                       # the solid half of the span
    S(cv, poly([(0.30, 0.62), (0.34, 0.62), (0.40, 0.70), (0.36, 0.70)]), '#a8acb4', bv=0.004, gl=0.4, sh=0.2)
    fog = poly([(0.50, 0.585), (0.80, 0.60), (0.80, 0.635), (0.50, 0.62)])
    cv.glow(fog, '#f4f6ff', 0.04, 0.8)                                                         # the forming half: shimmering mist
    cv.over('#eef0f8', blur(fog, 0.012) * 0.8)
    for x, y in ((0.54, 0.60), (0.60, 0.598), (0.66, 0.61), (0.72, 0.605), (0.77, 0.615), (0.63, 0.57), (0.70, 0.58)):
        glowdot(cv, x, y, 0.006, '#ffffff', 0.8)
    P = guy(cv, 0.12, 0.605, 0.42, d=1, pose='hold', coat='#2e323c', legs='#22242c', head='helmet', headc='#e8e8ea')
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.01, hy - 0.05, hx + 0.05, hy + 0.02, 0.012), '#c8ccd4', bv=0.006, gl=0.7, sh=0.2)   # the canister
    trail(cv, [(hx + 0.05, hy - 0.02), (0.36, 0.50), (0.54, 0.57)], 0.025, 0.08, '#e8ecf4', 0.85, 0.012)


@unit('country', 'stellar', tod='day', ground='#8aa06a', clouds=0.2)
def hz_nanofactory_crew(cv):
    S(cv, poly([(0.04, 0.80), (0.46, 0.78), (0.48, 0.88), (0.02, 0.92)]), vgrad('#a8acb2', '#6a6e74', 0.78, 0.92), bv=0.01, gl=0.6, sh=0.3)   # the new road section
    cv.add('#ffffff', line([(0.06, 0.85), (0.44, 0.83)], mw(0.006, 0.0025)) * 0.5)
    for x in (0.52, 0.86):                                                                       # the machine's legs
        thin(cv, lines([((x, 0.66), (x - 0.03, 0.80)), ((x - 0.03, 0.80), (x - 0.01, 0.90))], mw(0.02, 0.008)), '#c8ccd2', sh=0.25)
    S(cv, rrect(0.46, 0.50, 0.92, 0.70, 0.04), '#f2f4f6', bv=0.02, gl=0.6, sh=0.35)            # the compact white machine
    dome = ell(0.69, 0.50, 0.12, 0.09) * band(-1, 0.505)
    S(cv, dome, rgrad(0.66, 0.46, 0.14, '#cff4ff', '#2a7ac8'), bv=0.02, gl=0.9, sh=0.1)
    cv.glow(dome, '#5ac8ff', 0.05, 0.8)
    D(cv, rect(0.44, 0.74, 0.50, 0.80), '#5a6068')
    S(cv, poly([(0.46, 0.70), (0.46, 0.78), (0.52, 0.80), (0.52, 0.70)]), '#d8dce2', bv=0.006, gl=0.5, sh=0.2)
    for x, d in ((0.18, 1), (0.32, 1)):
        guy(cv, x, 0.76, 0.40, d=d, pose='stand' if x < 0.25 else 'hold', coat='#f2f4f6', legs='#d8dce2', head='hardhat', headc='#f2f4f6')


@unit('city', 'stellar', tod='night')
def hz_planetary_constabulary(cv):
    cv.add('#3a5a9a', blur(band(0.5, 0.8), 0.05) * 0.3)
    cv.mul(blur(ell(0.66, 0.90, 0.30, 0.03), 0.02), 0.5)
    body = union(rrect(0.34, 0.60, 0.98, 0.72, 0.04), poly([(0.50, 0.61), (0.58, 0.50), (0.84, 0.50), (0.92, 0.61)]))
    S(cv, body, vgrad('#e8ecf2', '#7a8290', 0.50, 0.72), bv=0.02, gl=0.9, sh=0.35)              # the hovering patrol car
    D(cv, poly([(0.56, 0.60), (0.61, 0.53), (0.70, 0.53), (0.70, 0.60)]), '#1a2438', gl=0.9)
    D(cv, poly([(0.73, 0.60), (0.73, 0.53), (0.82, 0.53), (0.88, 0.60)]), '#1a2438', gl=0.9)
    D(cv, rect(0.34, 0.66, 0.98, 0.68), '#2a4a9a')
    bar = rrect(0.64, 0.475, 0.78, 0.50, 0.008)
    cv.glow(bar, '#3a7aff', 0.05, 1.0)
    cv.over('#cfe0ff', bar)
    for x in (0.46, 0.86):                                                                       # glowing lift pads, a gap below
        S(cv, rrect(x - 0.06, 0.72, x + 0.06, 0.745, 0.01), '#3a4050', bv=0.004, gl=0.5, sh=0)
        cv.glow(ell(x, 0.76, 0.06, 0.012), '#5a9aff', 0.04, 1.0)
        cv.add('#8ab8ff', blur(poly([(x - 0.05, 0.75), (x + 0.05, 0.75), (x + 0.08, 0.88), (x - 0.08, 0.88)]), 0.02) * 0.3)
    P = guy(cv, 0.20, 0.96, 0.66, d=1, pose='stand', coat='#1e2a4a', legs='#1a2240', head='helmet', headc='#2a3456', vest='#2e3a5e')
    hx, hy = P['h']
    D(cv, ell(hx + 0.02, hy + 0.004, 0.04, 0.03), '#e8f0f8', gl=0.9)


@unit('hall', 'stellar')
def hz_verification_inspectors(cv):
    cv.add('#f0f6ff', blur(band(-1, 0.3), 0.05) * 0.3)
    for i, x in enumerate(np.arange(0.06, 1.0, 0.15)):                                          # the row of sealed canisters
        S(cv, union(rect(x - 0.05, 0.40, x + 0.05, 0.74), ell(x, 0.40, 0.05, 0.02), ell(x, 0.74, 0.05, 0.02)), hgrad('#e8ecf0', '#7a828c', x - 0.05, x + 0.05), bv=0.02, gl=0.8, sh=0.35)
        D(cv, rect(x - 0.05, 0.50, x + 0.05, 0.52), '#3a4048')
        D(cv, ell(x, 0.58, 0.016), '#c8302a')
    for x, s, tool in ((0.30, 0.56, 'clip'), (0.62, 0.60, 'wand')):
        P = guy(cv, x, 0.96, s, d=1, pose='hold', coat='#9ac4e8', legs='#3a4250', head='hair', headc='#3a2a1e')
        hx, hy = P['a1'][1]
        if tool == 'clip':
            S(cv, rect(hx - 0.02, hy - 0.06, hx + 0.04, hy + 0.01), '#f2f0e8', bv=0.004, gl=0.3, sh=0.2)
            D(cv, rect(hx - 0.005, hy - 0.065, hx + 0.025, hy - 0.055), '#5a5a5a')
        else:
            thin(cv, line([(hx, hy), (hx + 0.10, hy - 0.08)], mw(0.014, 0.006)), '#3a3e44', sh=0.2)
            glowdot(cv, hx + 0.10, hy - 0.08, 0.012, '#7af0c0', 1.0)


@unit('desert', 'transhuman', tod='day', ground='#a89a72', clouds=0.15)
def hz_autonomous_infantry_carrier(cv):
    puffs(cv, [(0.94, 0.80, 0.06), (1.02, 0.76, 0.07)], '#d8c8a0', a=0.6)
    col = '#4e5438'
    for x in (0.26, 0.44, 0.62):
        tyre(cv, x, 0.84, 0.065)
    S(cv, poly([(0.12, 0.80), (0.10, 0.62), (0.20, 0.52), (0.74, 0.52), (0.84, 0.62), (0.80, 0.80)]), vgrad(lighten(col, 0.2), darken(col, 0.2), 0.52, 0.80), bv=0.014, gl=0.35, sh=0.35)   # angular hull, no windows
    D(cv, poly([(0.10, 0.62), (0.20, 0.52), (0.30, 0.52), (0.22, 0.62)]), lighten(col, 0.2))
    S(cv, poly([(0.80, 0.80), (0.82, 0.62), (0.98, 0.84), (0.94, 0.86)]), darken(col, 0.05), bv=0.008, gl=0.3, sh=0.3)   # the lowered rear ramp
    thin(cv, line([(0.40, 0.52), (0.40, 0.34)], mw(0.014, 0.006)), '#2a2a2a', sh=0.2)        # the sensor mast
    S(cv, rrect(0.34, 0.28, 0.46, 0.35, 0.015), '#1e2024', bv=0.008, gl=0.6, sh=0.2)
    for x in (0.37, 0.43):
        D(cv, ell(x, 0.315, 0.014), '#5ac8ff')
    for x in (0.26, 0.44, 0.62):
        tyre(cv, x, 0.84, 0.065)


@unit('steppe', 'transhuman', tod='day', ground='#b8a86a', clouds=0.2, horizon=0.66)
def hz_coilgun_marksmen(cv):
    S(cv, poly([(XMIN, 0.74), (0.3, 0.68), (0.7, 0.70), (XMAX, 0.74), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#c8b070', '#8a7a48', 0.68, 1.0), bv=0.01, gl=0.15, sh=0.3)   # a low rise of dry grass
    S(cv, poly([(0.02, 0.67), (0.30, 0.64), (0.50, 0.68), (0.52, 0.71), (0.02, 0.71)]), '#6a7650', bv=0.02, gl=0.1, sh=0.15, ol=0.4)   # the ghillie mat
    # art fix pass (the prone figure was a lump): the marksman KNEELS, the long coilgun at his shoulder
    P = guy(cv, 0.24, 0.93, 0.80, d=1, pose='kneel_aim', coat='#56664a', head='helmet', headc='#3a4632', vest='#424e3a')
    hx, hy = P['a1'][1]
    x0, y = hx - 0.10, hy - 0.01
    S(cv, line([(x0, y + 0.01), (0.96, y - 0.03)], mw(0.03, 0.012)), '#3a3e3a', bv=0.004, gl=0.5, sh=0.3)
    cv.over('#e8eef0', line([(x0, y - 0.004), (0.96, y - 0.044)], mw(0.004, 0.0015)) * 0.35)
    for k in range(6):                                                                            # the copper bands on the barrel
        x = hx + 0.15 + k * 0.036
        S(cv, rrect(x - 0.012, y - 0.033 - k * 0.0023, x + 0.012, y + 0.023 - k * 0.0023, 0.006), '#e08a3a', bv=0.004, gl=0.9, sh=0.15)
    S(cv, rrect(x0 - 0.05, y - 0.02, x0 + 0.10, y + 0.045, 0.012), '#4a4e48', bv=0.006, gl=0.4, sh=0.2)   # receiver + battery
    S(cv, rrect(x0 + 0.02, y - 0.07, x0 + 0.09, y - 0.035, 0.012), '#1e1e20', bv=0.004, gl=0.6, sh=0.1)   # small scope
    grass(cv, 0.86, 1.0, '#d8c070', n=30, h=0.09, w=mw(0.01, 0.004))


@unit('orbit', 'nanotech', limb_y=0.86)
def hz_space_guard_cutter(cv):
    a = 14
    hullp = [(0.5, 0.0), (0.40, 0.08), (0.10, 0.11), (-0.42, 0.11), (-0.5, 0.08), (-0.5, -0.08), (-0.42, -0.11), (0.10, -0.11), (0.40, -0.08)]
    cx, cy, s = 0.50, 0.40, 0.82
    for k in (-1, 1):                                                                            # radiator fins
        S(cv, poly(tp([(-0.20, 0.11 * k), (-0.36, 0.11 * k), (-0.40, 0.30 * k), (-0.26, 0.30 * k)], cx, cy, s, a)), '#c8ccd2', bv=0.006, gl=0.5, sh=0.25)
    m = plan(cv, hullp, cx, cy, s, a, '#f2f2ee', gl=0.7)
    D(cv, m * poly(tp([(0.30, -0.2), (0.40, -0.2), (0.18, 0.2), (0.08, 0.2)], cx, cy, s, a)), '#e8702a', ol=0.2)   # broad diagonal stripe
    D(cv, m * poly(tp([(0.20, -0.2), (0.24, -0.2), (0.02, 0.2), (-0.02, 0.2)], cx, cy, s, a)), '#2a4a8a', ol=0.2)
    D(cv, poly(tp([(0.44, -0.05), (0.36, -0.07), (0.36, -0.02)], cx, cy, s, a)), '#1e2a3a', gl=0.8)
    ax, ay = tp([(-0.05, 0.11)], cx, cy, s, a)[0]                                                 # the folded robotic arm
    thin(cv, lines([((ax, ay), (ax + 0.10, ay + 0.05)), ((ax + 0.10, ay + 0.05), (ax - 0.04, ay + 0.09))], mw(0.016, 0.006)), '#9aa0a8', sh=0.2)
    S(cv, ell(ax + 0.10, ay + 0.05, 0.014), '#5a6068', bv=0.004, sh=0)
    tx, ty = tp([(-0.5, 0)], cx, cy, s, a)[0]
    cv.glow(ell(tx - 0.01, ty + 0.0, 0.02), '#7ab8ff', 0.04, 0.9)


@unit('interior', 'transhuman')
def hz_station_defence_troops(cv):
    cv.fill(rgrad(0.62, 0.46, 0.8, '#c8ccd2', '#4a4e56'))
    for k, r in enumerate((0.62, 0.52, 0.43)):                                                   # the curved corridor's ribs
        cv.over('#8a9098', ring(0.62, 0.46, r * 1.05, r, mw(0.02, 0.008)) * 0.7)
    cv.over('#5a606a', band(0.82, 1.1) * 0.8)
    hx, hy, r = 0.64, 0.44, 0.22                                                                  # the round airlock hatch
    hazard(cv, ring(hx, hy, r + 0.04, r + 0.04, 0.05), step=0.04)
    S(cv, ell(hx, hy, r), rgrad(hx - 0.06, hy - 0.06, 0.3, '#d8dce2', '#7a828c'), bv=0.03, gl=0.6, sh=0.3)
    S(cv, ring(hx, hy, r * 0.6, r * 0.6, 0.02), '#9aa2aa', bv=0.006, gl=0.6, sh=0)
    S(cv, ell(hx, hy, 0.05), '#c8302a', bv=0.012, gl=0.6, sh=0.1)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        S(cv, line([(hx + 0.06 * math.cos(a), hy + 0.06 * math.sin(a)), (hx + r * 0.55 * math.cos(a), hy + r * 0.55 * math.sin(a))], mw(0.016, 0.006)), '#6a727c', bv=0.004, gl=0.5, sh=0)
    suit(cv, 0.24, 0.96, 0.70, d=1, pose='hold', col='#f2f2f4', trim='#c8ccd2', lamp=True, weapon_='carbine')


@unit('mars', 'stellar')
def hz_habitat_defence_corps(cv):
    dome = ell(0.66, 0.70, 0.30, 0.26) * band(-1, 0.70)
    cv.over('#ffe0a8', blur(dome, 0.01) * 0.35)
    for x, y in ((0.58, 0.62), (0.70, 0.58), (0.78, 0.64), (0.64, 0.66)):
        glowdot(cv, x, y, 0.012, '#ffd890', 0.9)
    cv.over('#4a6a3a', ell(0.66, 0.70, 0.20, 0.05) * band(-1, 0.70) * 0.6)
    cv.add('#ffffff', arc(0.66, 0.70, 0.28, 0.24, 200, 260, mw(0.012, 0.005)) * 0.6)
    S(cv, ring(0.66, 0.70, 0.30, 0.26, mw(0.012, 0.005)) * band(-1, 0.70), '#c8ccd2', bv=0.004, gl=0.5, sh=0)
    S(cv, rect(0.34, 0.69, 0.98, 0.72), '#8a7a6a', bv=0.004, sh=0.2)
    for x, y, r in ((0.12, 0.88, 0.05), (0.86, 0.90, 0.06)):
        S(cv, regpoly(x, y, r, 6, 0.4), '#8a4a2e', bv=0.01, gl=0.2, sh=0.3)
    suit(cv, 0.30, 0.96, 0.70, d=1, pose='hold', col='#a8482e', trim='#6a2a1a', weapon_='carbine')


@unit('moon', 'nanotech')
def hz_vacuum_assault_infantry(cv):
    col = '#e4e4e0'                                                                               # the boxy pressurised rover
    for x in (0.10, 0.22, 0.34):
        tyre(cv, x, 0.70, 0.04)
    S(cv, rrect(0.02, 0.52, 0.42, 0.68, 0.02), col, bv=0.012, gl=0.5, sh=0.35)
    D(cv, rect(0.30, 0.55, 0.40, 0.60), '#2a3a4a', gl=0.8)
    D(cv, rect(0.04, 0.62, 0.40, 0.64), '#e8a030')
    S(cv, ell(0.04, 0.58, 0.02, 0.04), '#9aa0a8', bv=0.004, sh=0)
    for x, base, s, jump in ((0.52, 0.80, 0.40, 0.06), (0.70, 0.86, 0.46, 0.0), (0.86, 0.74, 0.40, 0.10)):
        suit(cv, x, base - jump, s, d=1, pose=POSES_X['run'], col='#9aa0a8', trim='#5a6068', weapon_=None, lamp=True)
        cv.mul(blur(ell(x, base + 0.01, s * 0.15, 0.012), 0.01), 0.6)


@unit('space', 'transhuman')
def hz_outer_planet_expedition_ship(cv):
    K.planet(cv, 0.86, 0.30, 0.40, 'jupiter')
    K.planet(cv, 0.14, 0.86, 0.26, 'callisto')
    a = 18
    sx = lambda u: (0.50 + u * math.cos(math.radians(a)), 0.48 - u * math.sin(math.radians(a)))
    p0, p1 = sx(-0.42), sx(0.40)
    thin(cv, line([p0, p1], mw(0.014, 0.006)), '#c8ccd2', sh=0.3)                                 # the long truss
    rx, ry = sx(-0.24)
    for k in (-1, 1):                                                                              # wide gold radiators
        q = [sx(-0.36), sx(-0.10)]
        pts = [(q[0][0], q[0][1]), (q[1][0], q[1][1]), (q[1][0] + 0.06 * k * math.sin(math.radians(a)) * 3, q[1][1] + 0.06 * k * math.cos(math.radians(a)) * 3), (q[0][0] + 0.06 * k * math.sin(math.radians(a)) * 3, q[0][1] + 0.06 * k * math.cos(math.radians(a)) * 3)]
        S(cv, poly(pts), vgrad('#ffe08a', '#a8741a', min(p[1] for p in pts), max(p[1] for p in pts)), bv=0.006, gl=0.8, sh=0.3)
        cv.over('#8a5a1a', lines([((pts[0][0] + (pts[1][0] - pts[0][0]) * t, pts[0][1] + (pts[1][1] - pts[0][1]) * t), (pts[3][0] + (pts[2][0] - pts[3][0]) * t, pts[3][1] + (pts[2][1] - pts[3][1]) * t)) for t in (0.25, 0.5, 0.75)], mw(0.006, 0.0025)) * 0.6)
    ex, ey = sx(-0.44)
    S(cv, ell(ex, ey, 0.04), '#5a5e66', bv=0.012, gl=0.6, sh=0.3)                                   # reactor
    S(cv, poly([(ex - 0.02, ey - 0.03), (ex - 0.08, ey - 0.06), (ex - 0.08, ey + 0.06), (ex - 0.02, ey + 0.03)]), '#3a3e44', bv=0.006, sh=0.2)
    cx_, cy_ = sx(0.36)
    S(cv, rot(rrect(cx_ - 0.08, cy_ - 0.045, cx_ + 0.08, cy_ + 0.045, 0.03), a, cx_, cy_), '#f2f2ee', bv=0.02, gl=0.7, sh=0.35)   # the crew module
    D(cv, ell(cx_ + 0.06, cy_ - 0.02, 0.012), '#2a3a4a')
    S(cv, ell(*sx(0.10), 0.03), '#e8e8e4', bv=0.008, gl=0.6, sh=0.2)


if __name__ == '__main__':
    run('icons_r11_ue', ICONS, 'r11_ue')
