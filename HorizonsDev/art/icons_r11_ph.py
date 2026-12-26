"""Round 11 "Grandeur" - batch PH, wonders of the Solar System: 24 wonders (20 World, 4 National), icon + splash
from one scene each.  Painter r11-art-w3, 2026-11-28.  Requests: staging/PH/art_PH.tsv, facts: staging/PH/notes_PH.md.

    python icons_r11_ph.py [ids] [--procs 4]                        -> art/out/r11_ph/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_ph.py; Remove-Item Env:PAINT_MODE

Physics kept honest: one Sun per picture and light from it, black vacuum shadows, tethers / beams straight, rotating
habitats as rings or cylinders, every world told by its sky and ground (Moon grey + black, Mars ochre + butterscotch,
Venus yellow murk, Titan orange haze)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs (space)
def xl(pad=0.04):
    """left end of something that must span the picture"""
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


def hull(pts):
    """convex hull (monotone chain) of a point list -> polygon points"""
    p = sorted(set(pts))
    if len(p) < 3:
        return p

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0:
            up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


def ellpts(cx, cy, rx, ry, a0=0.0, a1=360.0, n=48, ang=0.0):
    """points on an ellipse (angles deg, clockwise on screen from +x), the ellipse rotated ang deg CCW"""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for t in np.linspace(math.radians(a0), math.radians(a1), n):
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * ca + y * sa, cy - x * sa + y * ca))
    return out


def glowline(cv, pts, w, col, core='#ffffff', strength=0.9, size=None, core_a=0.85):
    """a luminous line: soft halo in col, white-hot core"""
    m = line(pts, w)
    cv.glow(m, col, size or w * 3.0, strength)
    cv.add(col, m * 0.8)
    cv.add(core, line(pts, w * 0.45) * core_a)
    return m


def sun(cv, x, y, r, halo=2.6):
    """the Sun: white-gold disc with a wide glare"""
    cv.add('#ffcf70', np.clip(1 - np.hypot(XN - x, YN - y) / (r * halo * 2.2), 0, 1) ** 2 * 0.9)
    cv.add('#fff4d8', ell(x, y, r * 1.25, soft=3.0) * 0.8)
    cv.over('#fffbee', ell(x, y, r, soft=1.5))


def rock_blob(cv, cx, cy, rx, ry, col='#8a8478', ang=0.0, craters=6, lumpy=1.0):
    """an irregular asteroid / rock body, cratered, lit from the top left; returns its mask"""
    rng = cv.rng
    ph = rng.random(3) * 6.283
    pts = []
    for t in np.linspace(0, 2 * math.pi, 40, endpoint=False):
        k = 1 + lumpy * (0.09 * math.sin(3 * t + ph[0]) + 0.06 * math.sin(5 * t + ph[1]) + 0.04 * math.sin(8 * t + ph[2]))
        pts.append((rx * k * math.cos(t), ry * k * math.sin(t)))
    m = poly(tp(pts, cx, cy, 1.0, ang))
    S(cv, m, rgrad(cx - rx * 0.45, cy - ry * 0.5, max(rx, ry) * 1.7, lighten(col, 0.28), darken(col, 0.62)), bv=min(rx, ry) * 0.5,
      gl=0.12, sh=0.3, ol=0.6)
    for _ in range(craters):
        a, d = rng.random() * 6.283, rng.random() ** 0.6 * 0.7
        x, y = tp([(rx * d * math.cos(a), ry * d * math.sin(a))], cx, cy, 1.0, ang)[0]
        r = min(rx, ry) * (0.10 + 0.18 * rng.random())
        D(cv, ell(x, y, r, r * 0.8) * m, darken(col, 0.35), bv=r * 0.5, depth=-1, ol=0.2)
    return m


def truss(cv, p0, p1, w, col='#9aa2ac', lw=None, n=None):
    """an open lattice girder from p0 to p1, width w (two rails and a zig-zag web)"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    n = n or max(2, int(L / max(w, 0.01)))
    segs = [((x0 + nx, y0 + ny), (x1 + nx, y1 + ny)), ((x0 - nx, y0 - ny), (x1 - nx, y1 - ny))]
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a = (x0 + (x1 - x0) * t0 + (nx if i % 2 else -nx), y0 + (y1 - y0) * t0 + (ny if i % 2 else -ny))
        b = (x0 + (x1 - x0) * t1 + (-nx if i % 2 else nx), y0 + (y1 - y0) * t1 + (-ny if i % 2 else ny))
        segs.append((a, b))
    thin(cv, lines(segs, lw or mw(0.012, 0.004)), col, sh=0.25, ol=0.5)


def suited(cv, cx, base, s, d=1, pose='stand', coat='#eef0f2', **kw):
    """a person in a pressure suit"""
    return person(cv, cx, base, s, d=d, pose=pose, coat=coat, legs=kw.pop('legs', darken(coat, 0.08)), head='spacehelm', **kw)


def crescent_moon(cv, x, y, r, dark='#05060e', phase=0.55):
    K.planet(cv, x, y, r, 'moon')
    cv.over(dark, ell(x + r * phase, y - r * 0.1, r * 0.98, soft=2.0) * ell(x, y, r * 1.02))


def haze(cv, col, y0, y1, a=0.5):
    cv.over(col, np.clip(1 - np.abs(YN - (y0 + y1) / 2) / ((y1 - y0) / 2), 0, 1) * a)


def lander(cv, cx, base, s, body='#e8e4d8', foil='#d8a84a'):
    """a small planetary lander on four legs with a dish (for the protection office)"""
    for k in (-1, 1):
        thin(cv, line([(cx + k * s * 0.18, base - s * 0.35), (cx + k * s * 0.42, base)], mw(0.014, 0.006)), '#8a9098')
        S(cv, ell(cx + k * s * 0.42, base, s * 0.07, s * 0.025), '#6a7078', bv=0.004, sh=0.1)
    S(cv, poly([(cx - s * 0.28, base - s * 0.3), (cx + s * 0.28, base - s * 0.3), (cx + s * 0.22, base - s * 0.55), (cx - s * 0.22, base - s * 0.55)]),
      hgrad(lighten(foil, 0.25), darken(foil, 0.3), cx - s * 0.28, cx + s * 0.28), bv=0.012, gl=0.8, sh=0.3)
    S(cv, union(rect(cx - s * 0.16, base - s * 0.8, cx + s * 0.16, base - s * 0.55), ell(cx, base - s * 0.8, s * 0.16, s * 0.05)), body, bv=0.012, gl=0.5, sh=0.25)
    thin(cv, line([(cx + s * 0.1, base - s * 0.8), (cx + s * 0.22, base - s * 1.0)], mw(0.01, 0.004)), '#8a9098')
    S(cv, rot(ell(cx + s * 0.25, base - s * 1.02, s * 0.12, s * 0.05), -30, cx + s * 0.25, base - s * 1.02), '#f2f2f0', bv=0.008, gl=0.6, sh=0.2)


# ===================================================================================== Nanotech (8)
@wonder('nanotech', 'moon', sky_body=None, horizon=0.40, people='none')
def hz_lunar_liquid_mirror(cv):
    """Angel et al. 2008: a cryogenic liquid mirror 20-100 m wide on the floor of a polar crater, zenith-pointing,
    the camera held above its focus."""
    rng = cv.rng
    gal = []                                                       # faint red galaxies of the early universe
    for _ in range(9 if ICON else 22):
        x = 0.30 + 0.62 * rng.random() if ICON else randx(rng)
        y = 0.05 + 0.27 * rng.random()
        gal.append((x, y, rng.random() * 180, 0.012 + 0.014 * rng.random()))
    for x, y, a, r in gal:
        cv.add('#d0503a', blur(rot(ell(x, y, r, r * 0.4), a, x, y), 0.005) * 0.9)
        cv.add('#ffd8c0', ell(x, y, r * 0.25) * 0.8)
    # the crater seen from low on its floor: lit far wall, black floor in permanent shadow, a sunlit rim
    cx, cy = 0.5, 0.70
    cv.over(vgrad('#a8a49a', '#3a3a3e', 0.38, 0.58), ell(cx, cy - 0.10, 0.80, 0.24))
    cv.over('#141418', ell(cx, cy + 0.04, 0.76, 0.22))
    cv.add('#ffe2a8', arc(cx, cy - 0.10, 0.80, 0.24, 196, 300, mw(0.016, 0.006)) * 0.9)
    cv.glow(arc(cx, cy - 0.10, 0.80, 0.24, 200, 290, 0.01), '#ffd890', 0.03, 0.5)
    # the mirror: a wide shallow pool of liquid silver, glowing with the reflected red galaxies
    mr = ell(cx, cy + 0.06, 0.46, 0.10)
    S(cv, mr, vgrad('#e8ecf2', '#5a6270', cy - 0.04, cy + 0.16), bv=0.008, gl=0.9, sh=0.2, ol=0.5)
    cv.add('#ffffff', ell(cx - 0.10, cy + 0.03, 0.30, 0.02, soft=3.0) * mr * 0.55)
    for x, y, a_, r in gal[:8]:
        rx_, ry_ = cx + (x - 0.6) * 0.8, cy + 0.06 + (0.18 - y) * 0.28
        cv.glow(ell(rx_, ry_, r * 1.1, r * 0.3) * mr, '#ff5a3a', 0.01, 0.9)
        cv.add('#ff7a5a', ell(rx_, ry_, r * 1.1, r * 0.3) * mr * 0.9)
    S(cv, ring(cx, cy + 0.06, 0.46, 0.10, mw(0.014, 0.006)), '#c8ccd2', bv=0.004, gl=0.8, sh=0)
    # the mast from the mirror's centre, guyed to the rim, the camera at its top
    top = 0.16
    thin(cv, lines([((cx, top + 0.06), (cx + k * 0.44, cy + 0.06)) for k in (-1, 1)], mw(0.006, 0.0025)), '#9aa0a8', sh=0)
    S(cv, rect(cx - 0.012, top + 0.06, cx + 0.012, cy + 0.06), hgrad('#f2f4f6', '#8a9098', cx - 0.012, cx + 0.012), bv=0.006, gl=0.6, sh=0.2)
    S(cv, union(rect(cx - 0.04, top, cx + 0.04, top + 0.08), ell(cx, top, 0.04, 0.014)), '#e8e8ea', bv=0.01, gl=0.6, sh=0.2)
    D(cv, ell(cx, top + 0.08, 0.034, 0.012), '#2a3a6a')
    cv.add('#ff7a5a', ell(cx, cy + 0.06, 0.03, 0.008) * 0.6)
    if not ICON:
        K.dome_hab(cv, 1.12, 0.62, 0.16)
        suited(cv, -0.12, 0.98, 0.16, d=1)


@wonder('nanotech', 'venus', people='none')
def hz_clockwork_venus_rover(cv):
    """JPL's AREE (Sauder, NIAC 2016): a rover run by springs, gears and a wind turbine, no electronics in the heat."""
    rng = cv.rng
    haze(cv, '#f8e0a0', 0.55, 0.80, 0.5)
    for _ in range(8 if ICON else 18):                             # Venera's flat basalt plates
        x, y = (0.05 + 0.9 * rng.random()) if ICON else randx(rng), 0.76 + 0.22 * rng.random()
        w = 0.05 + 0.07 * rng.random()
        S(cv, poly([(x - w, y), (x - w * 0.6, y - w * 0.25), (x + w * 0.7, y - w * 0.22), (x + w, y + 0.01)]), '#7a4a1e', bv=0.008, gl=0.1, sh=0.3, ol=0.4)
    if not ICON:                                                    # the domed workshop in the murk
        house(cv, 1.08, 0.74, 0.22, 0.06, wall='#a07a3a', roof='dome', roofc='#c8a060', rh=0.10, windows='portholes', door=False)
        haze(cv, '#f0c870', 0.55, 0.78, 0.55)
    # jointed legs (far pair darker)
    hips = [(0.30, 0.62, -1, 0.35), (0.66, 0.62, 1, 0.35), (0.38, 0.63, 1, 0.0), (0.72, 0.63, -1, 0.0)]
    for hx, hy, kn, dk in hips:
        knee = (hx + kn * 0.07, hy + 0.11)
        foot = (hx - kn * 0.02, 0.88)
        c = darken('#b8862e', dk)
        limb(cv, [(hx, hy), knee], 0.035, c)
        limb(cv, [knee, foot], 0.028, darken('#6a4a22', dk))
        S(cv, ell(*knee, 0.022), darken('#e0b860', dk), bv=0.006, gl=0.7, sh=0.1)
        S(cv, ell(foot[0], 0.885, 0.04, 0.014), '#3a2a18', bv=0.004, sh=0.1)
    # the body: a brass box with open flanks showing the gear train
    body = rrect(0.20, 0.42, 0.80, 0.64, 0.03)
    S(cv, body, hgrad('#f0cc70', '#8a5e1e', 0.2, 0.8), bv=0.02, gl=0.6, sh=0.4)
    D(cv, rrect(0.25, 0.46, 0.75, 0.60, 0.02), '#3a2410', depth=-1)
    gear(cv, 0.36, 0.53, 0.17, col='#f2c860', teeth=11)
    gear(cv, 0.52, 0.52, 0.11, col='#d89a3a', teeth=8)
    gear(cv, 0.65, 0.54, 0.14, col='#e8b450', teeth=10)
    D(cv, union(*[ell(x, 0.44, 0.012) for x in np.arange(0.24, 0.78, 0.06)]), '#7a5218')
    # the vertical-axis wind turbine on a mast
    S(cv, rect(0.48, 0.30, 0.52, 0.43), '#8a6a3a', bv=0.006, sh=0.2)
    tb = union(rect(0.38, 0.12, 0.62, 0.30), ell(0.5, 0.12, 0.12, 0.03), ell(0.5, 0.30, 0.12, 0.03))
    S(cv, tb, '#5a3a18', bv=0.006, sh=0.3, ol=0.6)
    for i, x in enumerate((0.41, 0.5, 0.59)):
        S(cv, poly([(x - 0.035, 0.125), (x + 0.005, 0.125), (x + 0.035, 0.30), (x - 0.005, 0.30)]) * tb, '#e8c068' if i != 1 else '#c8963a', bv=0.006, gl=0.7, sh=0, ol=0.35)
    for y in (0.12, 0.30):
        S(cv, ell(0.5, y, 0.125, 0.025), '#d8a848', bv=0.006, gl=0.7, sh=0.1)
    cv.over('#fff0c0', arc(0.5, 0.21, 0.19, 0.06, 20, 160, mw(0.008, 0.003)) * 0.6)


@wonder('nanotech', 'hall', national=True, people='crowd')
def hz_darian_calendar(cv):
    """Gangale's Darian calendar (1985): 24 months of 27-28 sols, a 7-sol week."""
    # high windows onto a pink Martian dawn (the Sun's glow is blue near the disc)
    xs = (0.10, 0.90) if ICON else (-0.17, 0.10, 0.90, 1.17)
    for x in xs:
        wm = union(rect(x - 0.06, 0.12, x + 0.06, 0.62), ell(x, 0.12, 0.06, 0.06))

        def sky_(c, x=x):
            c.over(vgrad('#c8806a', '#f0c8a8', 0.06, 0.62), band(-1, 2))
            c.add('#a8c8f0', blur(ell(x + 0.02, 0.54, 0.05), 0.04) * 0.8)
            c.over('#fff8f0', ell(x + 0.02, 0.54, 0.012))
            c.over('#8a4a2a', poly([(x - 0.07, 0.62), (x - 0.02, 0.56), (x + 0.03, 0.59), (x + 0.07, 0.55), (x + 0.07, 0.63)]))
        window_view(cv, wm, sky_, frame='#8a8070', bars=[((x, 0.06), (x, 0.62))])
    # the great wheel
    cx, cy, R = 0.5, 0.43, 0.35
    S(cv, ell(cx, cy, R), rgrad(cx - 0.1, cy - 0.1, R * 1.4, '#f6ecd0', '#c8b48a'), bv=0.03, gl=0.5, sh=0.45)
    S(cv, ring(cx, cy, R, R, mw(0.022, 0.009)), GOLD, bv=0.008, gl=0.8, sh=0)
    for i in range(24):
        a0, a1 = i * 15 - 90, (i + 1) * 15 - 90
        seg = sub(pie(cx, cy, R * 0.90, a0 + 0.8, a1 - 0.8), ell(cx, cy, R * 0.62))
        cv.over('#a8452a' if i % 2 == 0 else '#e8d6b0', seg)
    cv.over('#4a2a1a', lines([((cx + R * 0.62 * math.cos(math.radians(i * 15 - 90)), cy + R * 0.62 * math.sin(math.radians(i * 15 - 90))),
                               (cx + R * 0.9 * math.cos(math.radians(i * 15 - 90)), cy + R * 0.9 * math.sin(math.radians(i * 15 - 90)))) for i in range(24)],
                             mw(0.006, 0.0025)) * 0.7)
    S(cv, ell(cx, cy, R * 0.60), rgrad(cx - 0.05, cy - 0.05, R * 0.8, '#3a4a8a', '#141c44'), bv=0.012, gl=0.4, sh=0.2)
    for i in range(7):                                             # the seven sols of the week
        a = math.radians(i * 360 / 7 - 90)
        S(cv, ell(cx + R * 0.48 * math.cos(a), cy + R * 0.48 * math.sin(a), 0.022), '#f2e8d0', bv=0.008, gl=0.6, sh=0.1)
    K.planet(cv, cx, cy, R * 0.30, 'mars')
    if not ICON:                                                    # the clerks hang the first page of the almanac
        S(cv, rect(0.40, 0.80, 0.60, 0.98), '#f4ecd8', bv=0.006, gl=0.3, sh=0.4)
        cv.over('#a8452a', rect(0.42, 0.82, 0.58, 0.85))
        cv.over('#6a5a4a', lines([((0.43, y), (0.57, y)) for y in np.arange(0.88, 0.96, 0.02)], 0.003) * 0.5)
        person(cv, 0.33, 0.99, 0.24, d=1, pose='raise', coat='#2a3a5a', legs='#2a2a30', head='hair')
        person(cv, 0.67, 0.99, 0.24, d=-1, pose='raise', coat='#5a2a2a', legs='#2a2a30', head='bun')


@wonder('nanotech', 'moon', sky_body=None, horizon=0.50, people='none')
def hz_lunar_crater_radio_telescope(cv):
    """JPL's LCRT (Bandyopadhyay, NIAC 2020): a 1 km wire mesh slung in a far-side crater by climbing robots."""
    if ICON:                                                        # seen from above
        cv.over(vgrad('#9a9a94', '#6e6e6a', 0, 1), band(-1, 2))
        cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 10, 3)[..., None]), 0, 1)
        for x, y, r in ((0.12, 0.88, 0.05), (0.88, 0.14, 0.04), (0.90, 0.86, 0.035), (0.08, 0.40, 0.03)):
            cv.mul(ell(x, y, r), 0.3)
            cv.add('#ffffff', sub(ell(x + 0.006, y + 0.008, r), ell(x, y, r)) * 0.3)
        cx, cy, R = 0.52, 0.53, 0.38
        S(cv, ring(cx, cy, R + 0.02, R + 0.02, 0.05), '#b0aea6', bv=0.02, gl=0.2, sh=0.4)
        cv.over(rgrad(cx + 0.12, cy + 0.12, R * 1.2, '#7a7a76', '#24242a'), ell(cx, cy, R))
        cv.add('#ffffff', sub(ell(cx + 0.03, cy + 0.03, R), ell(cx - 0.02, cy - 0.02, R)) * ell(cx, cy, R) * 0.35)
        mesh = Z()
        for k in (0.25, 0.45, 0.65, 0.85):
            mesh = union(mesh, ring(cx, cy, R * k, R * k, mw(0.009, 0.004)))
        mesh = union(mesh, lines([((cx, cy), (cx + R * 0.88 * math.cos(math.radians(a)), cy + R * 0.88 * math.sin(math.radians(a)))) for a in range(0, 360, 20)], mw(0.008, 0.003)))
        cv.over('#d8eaff', mesh * ell(cx, cy, R * 0.9) * 0.8)
        cv.add('#9ac8ff', blur(mesh, 0.01) * ell(cx, cy, R * 0.9) * 0.3)
        tops = [(cx + (R + 0.03) * math.cos(math.radians(a)), cy + (R + 0.03) * math.sin(math.radians(a))) for a in (-60, 60, 180)]
        cv.mul(blur(shift(ell(cx, cy, 0.05), 0.04, 0.05), 0.01), 0.5)
        thin(cv, lines([(p, (cx, cy)) for p in tops], mw(0.012, 0.005)), '#e8e8ea', sh=0.3)
        for p in tops:
            S(cv, ell(p[0], p[1], 0.022), '#e0b040', bv=0.006, gl=0.6, sh=0.3)
        S(cv, regpoly(cx, cy, 0.06, 6, 0.3), '#f0f0f2', bv=0.016, gl=0.7, sh=0.35)
        D(cv, ell(cx, cy, 0.025), '#d8a83a')
        return
    # splash: the crater from its rim, black far-side sky with no Earth
    cx, cy = 0.5, 0.76
    cv.over(vgrad('#8a8a84', '#3a3a3e', 0.52, 0.66), ell(cx, cy - 0.06, 0.95, 0.22))
    cv.over('#1c1c22', ell(cx, cy, 0.90, 0.20))
    cv.add('#ffffff', arc(cx, cy - 0.06, 0.95, 0.22, 190, 350, 0.004) * 0.4)
    mesh = Z()
    for k in (0.3, 0.5, 0.7, 0.88):
        mesh = union(mesh, ring(cx, cy + 0.02, 0.86 * k, 0.17 * k, 0.003))
    mesh = union(mesh, lines([((cx, cy + 0.02), (cx + 0.80 * math.cos(math.radians(a)), cy + 0.02 + 0.16 * math.sin(math.radians(a)))) for a in range(0, 360, 12)], 0.0025))
    cv.over('#d8eaff', mesh * ell(cx, cy, 0.86, 0.19) * 0.8)
    cv.add('#9ac8ff', blur(mesh, 0.006) * ell(cx, cy, 0.86, 0.19) * 0.35)
    anchors = [(-0.32, 0.70), (1.32, 0.70), (0.5, 0.57)]
    for x, y in anchors:
        S(cv, poly([(x - 0.03, y + 0.02), (x, y - 0.12), (x + 0.03, y + 0.02)]), '#c8ccd2', bv=0.004, sh=0.3)
    thin(cv, lines([((x, y - 0.11), (cx, 0.42)) for x, y in anchors], 0.004), '#e8e8ea', sh=0.2)
    thin(cv, line([(cx, 0.42), (cx, 0.74)], 0.002), '#c8ccd2', sh=0)
    S(cv, regpoly(cx, 0.44, 0.05, 6, 0.3), '#f0f0f2', bv=0.014, gl=0.7, sh=0.3)
    D(cv, ell(cx, 0.47, 0.02), '#d8a83a')
    for x, y in ((-0.06, 0.66), (1.04, 0.665), (1.12, 0.69)):          # the climbing robots on the rim
        S(cv, rrect(x - 0.025, y - 0.02, x + 0.025, y + 0.005, 0.006), '#e8e4d8', bv=0.006, gl=0.5, sh=0.3)
        for k in (-1, 1):
            S(cv, ell(x + k * 0.028, y + 0.004, 0.012), '#3a3a40', bv=0.004, sh=0.1)


@wonder('nanotech', 'space', people='none')
def hz_umbrella_ships(cv):
    """Stuhlinger's nuclear-electric Mars ships (1955-57): a long boom, an umbrella-shaped radiator, ion engines."""
    def ship_(cx, cy, s, ang, plume=True, full=True):
        if plume:
            e = tp([(-0.46, 0)], cx, cy, s, ang)[0]
            f = tp([(-0.95, 0)], cx, cy, s, ang)[0]
            cv.glow(taper([e, f], s * 0.10, s * 0.30), '#3a9aff', s * 0.10, 1.0)
            cv.add('#c8ecff', taper([e, f], s * 0.05, s * 0.006) * 0.9)
            for y in (-0.30, 0.30):
                e2 = tp([(-0.10, y)], cx, cy, s, ang)[0]
                f2 = tp([(-0.55, y * 0.6)], cx, cy, s, ang)[0]
                cv.glow(taper([e2, f2], s * 0.05, s * 0.12), '#4ab0ff', s * 0.06, 0.8)
        thin(cv, line(tp([(-0.46, 0), (0.50, 0)], cx, cy, s, ang), max(0.004, s * mw(0.018, 0.012))), '#b8c0c8', sh=0.2)
        # the radiator: an open umbrella seen from behind - its outer shell, then the concave inside with ribs
        rim = [(-0.02 + 0.15 * math.cos(t), 0.44 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)]
        can = poly(tp(hull(rim + [(0.24, 0.0)]), cx, cy, s, ang))
        S(cv, can, vgrad('#ffffff', '#a8b0bc', cy - s * 0.4, cy + s * 0.4), bv=s * 0.05, gl=0.7, sh=0.35)
        inner = poly(tp([(-0.035 + 0.13 * math.cos(t), 0.41 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)], cx, cy, s, ang))
        cv.over(rgrad(*tp([(0.0, -0.2)], cx, cy, s, ang)[0], s * 0.5, '#e8eef4', '#7a8494'), inner)
        if full:
            ribs = [((0.05, 0.0), (-0.035 + 0.13 * math.cos(t), 0.41 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]
            cv.over('#4a5462', lines([tuple(tp(list(r_), cx, cy, s, ang)) for r_ in ribs], mw(0.009, 0.003)) * inner * 0.75)
        for y in (-0.30, 0.30):                                        # ion engine clusters on the rim
            S(cv, ell(*tp([(-0.10, y)], cx, cy, s, ang)[0], s * 0.035), '#3a4a6a', bv=0.004, sh=0.1)
            if plume:
                glowdot(cv, *tp([(-0.12, y)], cx, cy, s, ang)[0], s * 0.022, '#6ac8ff', 0.9)
        S(cv, ell(*tp([(0.50, 0)], cx, cy, s, ang)[0], s * 0.045), '#c8a050', bv=s * 0.02, gl=0.6, sh=0.2)   # the reactor, far forward
        m = poly(tp([(0.18, -0.05), (0.30, -0.05), (0.30, 0.05), (0.18, 0.05)], cx, cy, s, ang))
        S(cv, m, '#e8ecf0', bv=s * 0.02, gl=0.6, sh=0.2)                 # the crew cabin behind the shield
    if not ICON:
        K.planet(cv, 1.12, 0.72, 0.20, 'mars')
        for i in range(10):                                          # the fleet of ten in a long line
            t = i / 9.0
            ship_(-0.18 + 1.0 * t, 0.12 + 0.20 * t, 0.10, 22, full=False)
        S(cv, rect(-0.25, 0.86, 0.40, 0.90), '#6a7078', bv=0.006, sh=0.3)          # the yard's cradle
        truss(cv, (-0.20, 0.88), (0.05, 0.60), 0.04)
        truss(cv, (0.35, 0.88), (0.20, 0.64), 0.04)
    else:
        K.planet(cv, 0.82, 0.82, 0.11, 'mars')
    ship_(0.54, 0.47, 0.86 if ICON else 0.62, 26)


@wonder('nanotech', 'moon', horizon=0.46, sky_pos=(0.80, 0.17, 0.08), people='none')
def hz_lunar_float_railway(cv):
    """JPL's FLOAT (Schaler, NIAC 2021/2024): diamagnetic robots gliding over an unrolled flexible film track."""
    if not ICON:                                                     # sunrise: a low Sun, long shadows, the mass driver
        sun(cv, -0.16, 0.44, 0.03)
        cv.add('#ffd890', blur(band(0.44, 0.50), 0.02) * 0.4)
        S(cv, poly([(0.98, 0.47), (1.30, 0.38), (1.30, 0.40), (0.98, 0.475)]), '#c8ccd2', bv=0.004, sh=0.2)
        thin(cv, lines([((x, 0.47 - (x - 0.98) * 0.28), (x, 0.47)) for x in np.arange(1.0, 1.3, 0.04)], 0.002), '#8a8e96', sh=0)
    vx, vy = (0.64, 0.46)
    tracks = [(0.16, 0.56)] if ICON else [(-0.22, 0.10), (0.16, 0.56), (0.86, 1.24)]
    for a, b in tracks:
        m = poly([(a, 1.02), (b, 1.02), (vx + (b - vx) * 0.02 + 0.004, vy), (vx + (a - vx) * 0.02 - 0.004, vy)])
        S(cv, m, vgrad('#7a8090', '#e8eef6', vy, 1.0), bv=0.004, gl=0.9, sh=0.2, ol=0.4)
        cv.add('#ffe8b0', poly([((a + b) / 2 - 0.02, 1.02), ((a + b) / 2 + 0.03, 1.02), (vx + 0.002, vy), (vx - 0.002, vy)]) * 0.45)
    # the robots: flat plates carrying crates, a hand's width above the film
    for t, col in ((0.38, '#e0a030'), (0.86, '#e8a83a')) if ICON else ((0.30, '#e0a030'), (0.55, '#c8ccd2'), (0.82, '#e0a030')):
        cx_ = vx + (0.36 - vx) * t
        y = vy + (1.0 - vy) * t
        w = (0.52 if ICON else 0.34) * t
        cv.mul(blur(ell(cx_, y + 0.01, w * 0.5, w * 0.06), 0.006), 0.55)
        yb = y - 0.06 * t
        S(cv, poly([(cx_ - w * 0.5, yb), (cx_ + w * 0.5, yb), (cx_ + w * 0.42, yb - w * 0.12), (cx_ - w * 0.42, yb - w * 0.12)]), '#3a4a6a', bv=0.004, gl=0.6, sh=0)
        S(cv, rect(cx_ - w * 0.34, yb - w * 0.42, cx_ + w * 0.30, yb - w * 0.1), col, bv=0.006 + 0.01 * t, gl=0.4, sh=0.2)
        D(cv, rect(cx_ - w * 0.34, yb - w * 0.30, cx_ + w * 0.30, yb - w * 0.26), darken(col, 0.3))
        cv.add('#9ad8ff', rect(cx_ - w * 0.5, yb - 0.003, cx_ + w * 0.5, yb + 0.004) * 0.5)


@wonder('nanotech', 'space', neb='#4a2a7a', people='none')
def hz_electric_sail_fleet(cv):
    """Janhunen's electric sail (2004): a spinning wheel of ~20 km charged tethers riding the solar wind."""
    # the solar wind: faint streaks from the left
    cv.add('#c8a8ff', lines([((xl(0) + (i * 0.37) % 0.4, 0.08 + i * 0.087), (xl(0) + (i * 0.37) % 0.4 + 0.25, 0.08 + i * 0.087)) for i in range(11)],
                            mw(0.006, 0.002)) * 0.25)

    def sail(cx, cy, rx, ry, ang, n, a=1.0):
        tips = ellpts(cx, cy, rx, ry, 0, 360 - 360.0 / n, n, ang)
        m = lines([((cx, cy), p) for p in tips], mw(0.006, 0.002) if rx > 0.2 else mw(0.004, 0.0015))
        cv.glow(m, '#9a5aff', mw(0.02, 0.006), 0.9 * a)
        cv.add('#e8d8ff', m * 0.8 * a)
        for p in tips:
            cv.add('#ffffff', ell(p[0], p[1], max(0.004, rx * 0.02)) * a)
        cv.glow(ell(cx, cy, rx * 0.12), '#c8a0ff', rx * 0.2, 0.6 * a)
        S(cv, ell(cx, cy, max(0.012, rx * 0.12), max(0.009, rx * 0.12)), '#eef0f4', bv=max(0.004, rx * 0.04), gl=0.7, sh=0.2)
        S(cv, ring(cx, cy, rx * 0.16, ry * 0.16, max(0.004, rx * 0.02)), '#b8a0e8', bv=0.004, gl=0.6, sh=0)
        D(cv, ell(cx - rx * 0.03, cy, rx * 0.04), '#3a2a6a')
    if not ICON:
        K.planet(cv, -0.08, 0.80, 0.22, 'earth')
        K.planet(cv, 0.24, 0.66, 0.05, 'moon')
        for x, y, r in ((0.92, 0.20, 0.10), (1.12, 0.40, 0.07), (0.78, 0.08, 0.06), (1.20, 0.12, 0.05)):
            sail(x, y, r, r * 0.6, -18, 14, 0.8)
        K.ring_station(cv, 1.06, 0.80, 0.36, tilt=-12)
        S(cv, ell(0.92, 0.80, 0.02), '#eef0f4', bv=0.006, gl=0.7, sh=0.2)
        sail(0.5, 0.42, 0.40, 0.25, -14, 22)
    else:
        sail(0.52, 0.52, 0.46, 0.30, -16, 22)


@wonder('nanotech', 'hall', people='none')
def hz_common_heritage_fund(cv):
    """Arvid Pardo's 'common heritage of mankind' (1967) and the Moon Agreement of 1979, art. 11: shared returns."""
    if ICON:
        K.interior(cv, '#0c1634', '#2e4a8a', 0.5, 0.36)
        K.stars(cv, 25, region=lambda x, y: y < 0.5)
        cv.add('#ffe8a0', blur(poly([(0.42, 0.30), (0.58, 0.30), (0.66, 0.62), (0.34, 0.62)]), 0.03) * 0.35)
        K.planet(cv, 0.52, 0.25, 0.15, 'moon')
        hand(cv, 0.52, 0.64, 0.40, skin=SKINS[2])
        for side in (-1, 1):                                       # coins flowing outward to the people
            for i, t in enumerate(np.linspace(0.15, 0.85, 4)):
                x = 0.52 + side * (0.10 + 0.26 * t)
                y = 0.62 + 0.20 * t * t
                S(cv, ell(x, y, 0.035, 0.028), GOLD, bv=0.012, gl=0.8, sh=0.3)
                D(cv, ell(x, y, 0.02, 0.014), darken(GOLD, 0.15))
            for k, x in enumerate((0.10, 0.20) if side < 0 else (0.84, 0.94)):
                person(cv, x, 0.94, 0.16, d=-side, coat=('#c84a3a', '#3a8a5a', '#d8a030', '#6a4aa8')[k + (side > 0) * 2], legs='#2a2a30')
        return
    # splash: the assembly hall of a habitat - the Moon's image, streams of light to the emblems of many peoples
    cv.over(vgrad('#1a2448', '#3a4a7a', 0.0, 0.76), band(-1, 0.76))
    for x in np.arange(XMIN + 0.05, XMAX, 0.16):                     # the ledger of shares on the walls (bars, no text)
        S(cv, rect(x, 0.18, x + 0.11, 0.42), '#0e1a34', bv=0.006, sh=0.3)
        for j in range(5):
            cv.add('#7ac8ff', rect(x + 0.01, 0.21 + j * 0.04, x + 0.01 + 0.09 * ((j * 7 + int(x * 50)) % 9 + 1) / 10.0, 0.225 + j * 0.04) * 0.7)
    K.rays(cv, 0.5, 0.26, '#ffe8a0', n=18, strength=0.15)
    K.planet(cv, 0.5, 0.26, 0.17, 'moon')
    cv.glow(ell(0.5, 0.26, 0.17), '#d8e8ff', 0.05, 0.35)
    emb = ellpts(0.5, 0.74, 0.72, 0.12, 200, 340, 9) + ellpts(0.5, 0.74, 0.62, 0.10, 20, 160, 7)
    cols = ['#c84a3a', '#3a8a5a', '#d8a030', '#6a4aa8', '#2a7ab0', '#e8e4d8', '#a83a6a', '#4aa8a0']
    for i, (x, y) in enumerate(sorted(emb, key=lambda p: p[1])):
        cv.add('#ffd870', line([(0.5, 0.40), (x, y - 0.10)], 0.004) * 0.45)
        thin(cv, line([(x, y - 0.08), (x, y + 0.05)], 0.004), '#8a7a5a', sh=0.2)
        S(cv, ell(x, y - 0.10, 0.03), cols[i % len(cols)], bv=0.01, gl=0.5, sh=0.3)
        S(cv, ring(x, y - 0.10, 0.03, 0.03, 0.005), GOLD, bv=0.003, gl=0.8, sh=0)
    busts(cv, list(np.arange(XMIN + 0.08, XMAX - 0.05, 0.11)), 0.96, 0.10, ['#3a4a6a', '#6a3a3a', '#3a6a5a', '#8a7a5a', '#4a3a6a'])


# ===================================================================================== Transhuman (8)
@wonder('transhuman', 'titan', horizon=0.64, people='none')
def hz_titan_montgolfiere(cv):
    """Elliott, Spilker, Reh (2007): a hot-air balloon warmed by a radioisotope source, drifting in Titan's thick air."""
    rng = cv.rng
    for _ in range(6 if ICON else 12):                               # long dark dunes
        y = 0.68 + 0.3 * rng.random()
        x = (0.0 + rng.random()) if ICON else randx(rng)
        cv.mul(blur(line([(x - 0.3, y), (x + 0.3, y - 0.02)], 0.012), 0.006), 0.35)
    lakes = [(0.30, 0.80, 0.26, 0.05), (0.78, 0.92, 0.22, 0.04)] + ([] if ICON else [(-0.10, 0.74, 0.20, 0.03), (1.10, 0.84, 0.18, 0.05)])
    for x, y, rx, ry in lakes:
        cv.over(vgrad('#1a1208', '#050302', y - ry, y + ry), ell(x, y, rx, ry, soft=2.0))
        cv.add('#f0a040', ell(x - rx * 0.1, y - ry * 0.25, rx * 0.7, ry * 0.12, soft=3) * 0.45)
    haze(cv, '#f0a840', 0.45, 0.75, 0.55)

    def balloon(cx, cy, r, a=1.0):
        thin(cv, lines([((cx - r * 0.5, cy + r * 0.8), (cx - r * 0.12, cy + r * 1.55)), ((cx + r * 0.5, cy + r * 0.8), (cx + r * 0.12, cy + r * 1.55)),
                        ((cx, cy + r * 0.95), (cx, cy + r * 1.55))], mw(0.008, 0.003)), '#5a3a1a', sh=0)
        env = union(ell(cx, cy, r, r * 0.95), poly([(cx - r * 0.7, cy + r * 0.6), (cx + r * 0.7, cy + r * 0.6), (cx + r * 0.25, cy + r * 1.0), (cx - r * 0.25, cy + r * 1.0)]))
        S(cv, env, rgrad(cx - r * 0.35, cy - r * 0.4, r * 1.6, '#fff0d0', '#c8843a'), bv=r * 0.35, gl=0.5, sh=0.3)
        cv.over('#8a5a2a', lines([((cx + r * k * 0.98, cy - r * 0.3), (cx + r * k * 0.25, cy + r * 1.0)) for k in (-0.75, -0.35, 0.0, 0.35, 0.75)] +
                                 [((cx + r * k * 0.98, cy - r * 0.3), (cx + r * k * 0.6, cy - r * 0.85)) for k in (-0.75, -0.35, 0.35, 0.75)] +
                                 [((cx, cy - r * 0.95), (cx, cy - r * 0.3))], mw(0.007, 0.0025)) * env * 0.45)
        g = rect(cx - r * 0.22, cy + r * 1.55, cx + r * 0.22, cy + r * 1.85)
        S(cv, g, '#d8dce2', bv=0.008, gl=0.5, sh=0.3)
        glowdot(cv, cx + r * 0.1, cy + r * 1.7, r * 0.05, '#ffb050', 0.7)
        if a < 1:
            haze(cv, '#f0a840', cy - r, cy + r * 2, 1 - a)
    if not ICON:
        balloon(-0.08, 0.20, 0.10, 0.5)
        balloon(1.12, 0.30, 0.08, 0.4)
        for x in (1.02, 1.10, 1.18):                                   # the settlement on the shore
            S(cv, ell(x, 0.79, 0.035, 0.03) * band(-1, 0.79), '#c8b498', bv=0.008, gl=0.5, sh=0.3)
            glowdot(cv, x, 0.775, 0.008, '#ffe8a0', 0.9)
    balloon(0.50, 0.30, 0.24 if ICON else 0.20)


@wonder('transhuman', 'space', people='none')
def hz_martian_magnetic_shield(cv):
    """Green et al. (2017): a 1-2 tesla dipole at the Mars L1 point puts Mars in the shelter of its magnetotail."""
    cy = 0.54
    sx = 0.02 if ICON else -0.18
    sun(cv, sx, cy, 0.07 if ICON else 0.09)
    nose = 0.30 if ICON else 0.22
    segs = []
    for i, y0 in enumerate(np.linspace(0.14, 0.94, 15)):
        if abs(y0 - cy) < 0.02:
            continue
        pts = []
        for x in np.linspace(sx + 0.08, xr(0) if not ICON else 0.98, 40):
            b = 0.0 if x < nose else 0.42 * math.sqrt(x - nose) + 0.03
            off = y0 - cy
            yy = cy + math.copysign(max(abs(off), b + abs(off) * 0.35 * (x > nose)), off)
            pts.append((x, yy))
        segs += [pts[j:j + 3] for j in range(0, len(pts) - 2, 3)]
    streaks = lines(segs, mw(0.009, 0.003))
    cv.glow(streaks, '#ffb030', mw(0.012, 0.005), 0.7)
    cv.add('#ffe8a0', streaks * 0.8)
    # the field lines of the dipole: faint blue loops
    mx = nose + 0.08
    cv.add('#5a8aff', union(*[ring(mx + (0.06 + 0.07 * k) * 0.0, cy, 0.06 + 0.07 * k, 0.10 + 0.11 * k, mw(0.006, 0.002)) for k in range(4)]) * 0.35)
    K.planet(cv, 0.72 if ICON else 0.82, cy, 0.18 if ICON else 0.22, 'mars')
    px, pr = (0.72, 0.18) if ICON else (0.82, 0.22)
    cv.add('#6aa8ff', sub(ell(px, cy, pr + 0.02, soft=3), ell(px, cy, pr)) * 0.7)
    # the magnet: a glowing ring facing the Sun
    rm = ring(mx, cy, 0.04, 0.13, mw(0.022, 0.01))
    cv.glow(rm, '#6ab8ff', 0.04, 0.9)
    S(cv, rm, '#d8ecff', bv=0.006, gl=0.9, sh=0, ol=0.4)
    D(cv, union(*[ell(*p, mw(0.012, 0.005)) for p in ellpts(mx, cy, 0.04, 0.13, 0, 330, 12)]), '#3a5a9a')


@wonder('transhuman', 'space', people='none')
def hz_mycelium_hull(cv):
    """Rothschild's myco-architecture (NIAC 2018): a hull grown from fungal threads on arrival, then baked."""
    if ICON:
        K.limb(cv, 'earth', y=0.95, r=0.9)
        cx, cy = 0.52, 0.48
        m = union(rrect(cx - 0.40, cy - 0.20, cx + 0.40, cy + 0.20, 0.19))
        S(cv, m, rgrad(cx - 0.15, cy - 0.12, 0.6, '#f6ecd4', '#a88a5a'), bv=0.1, gl=0.3, sh=0.4)
        weave = lines([((x, cy - 0.22), (x + 0.14, cy + 0.22)) for x in np.arange(cx - 0.56, cx + 0.42, 0.045)] +
                      [((x, cy - 0.22), (x - 0.14, cy + 0.22)) for x in np.arange(cx - 0.42, cx + 0.56, 0.045)], mw(0.007, 0.003))
        cv.over('#7a6038', weave * m * 0.45)
        cv.add('#fff8e8', weave * shift(m, 0.01, 0.01) * m * 0.15)
        for x in (cx - 0.16, cx + 0.16):                                 # seams and their mushrooms
            D(cv, rect(x - 0.012, cy - 0.20, x + 0.012, cy + 0.20) * m, '#c8a878')
            for y, s in ((cy - 0.16, 0.05), (cy + 0.05, 0.04), (cy + 0.16, 0.045)):
                S(cv, rect(x + 0.01, y - s * 0.1, x + 0.018, y + s * 0.3), '#f2ead8', bv=0.003, sh=0.1)
                S(cv, ell(x + 0.016, y - s * 0.12, s * 0.5, s * 0.3) * band(-1, y - s * 0.05), '#b8603a', bv=0.006, gl=0.4, sh=0.2)
        for x in (cx - 0.30, cx, cx + 0.30):
            S(cv, ell(x, cy, 0.035), '#3a6a3a', bv=0.008, gl=0.6, sh=0)
            cv.glow(ell(x, cy, 0.03), '#9af0a0', 0.03, 0.6)
        return
    # splash: inside the newly grown hull
    cv.fill(vgrad('#2a1c10', '#5a3a1e', 0.0, 1.0))
    yy = YN
    weave = (np.sin((XN * 40 + yy * 25)) * np.sin((XN * 40 - yy * 25))) * 0.5 + 0.5
    cv.over('#d8c098', np.clip(weave, 0, 1)[...] * 0.35 * np.clip(1.2 - np.abs(XN - 0.5) * 0.4, 0, 1))
    for k, a in ((1.0, 0.9), (0.72, 0.7), (0.48, 0.5)):                   # the ribs of the vault
        S(cv, arc(0.5, 1.05, 0.95 * k + 0.4, 1.0 * k, 180, 360, 0.03 * k), '#e8d8b8', bv=0.01, gl=0.3, sh=0.4)
    for x in np.linspace(XMIN + 0.1, XMAX - 0.1, 9):
        glowdot(cv, x, 0.18 + 0.08 * math.sin(x * 4), 0.012, '#ffd890', 0.9)
        cv.add('#ffb860', blur(ell(x, 0.24, 0.12, 0.1), 0.05) * 0.25)
    for x in (-0.05, 0.30, 0.70, 1.05):                                  # growing frames, green with young mycelium
        S(cv, rect(x - 0.10, 0.48, x + 0.10, 0.86), '#3a2a18', bv=0.008, sh=0.4)
        cv.over('#e8e0c8', lines([((x - 0.1, y), (x + 0.1, y)) for y in np.arange(0.5, 0.86, 0.05)] + [((xx, 0.48), (xx, 0.86)) for xx in np.arange(x - 0.1, x + 0.11, 0.05)], 0.003) * 0.8)
        cv.over('#b8d8a0', blur(ell(x, 0.66, 0.08, 0.14), 0.02) * 0.5)
    cv.over(vgrad('#6a4a2a', '#2a1a0e', 0.86, 1.0), band(0.86, 1.02))
    for x, d, p in ((0.12, 1, 'hold'), (0.52, -1, 'raise'), (0.88, 1, 'stand')):
        suited(cv, x, 0.98, 0.24, d=d, pose=p, coat='#e8eef0')


@wonder('transhuman', 'orbit', limb_y=0.84, people='none')
def hz_fission_fragment_yard(cv):
    """Chapline (1988): fission fragments themselves as the exhaust, steered out of a magnetic nozzle at a few
    percent of light speed - here the drive being built in an orbital yard."""
    if not ICON:
        for x in (-0.18, 1.12):                                         # the yard's gantries and shielded fuel canisters
            truss(cv, (x, 0.95), (x, 0.08), 0.06, '#7a828c')
        truss(cv, (-0.18, 0.20), (1.12, 0.20), 0.05, '#7a828c')
        for i, y in enumerate((0.36, 0.50, 0.64)):
            S(cv, union(rect(1.04, y - 0.04, 1.20, y + 0.04), ell(1.04, y, 0.02, 0.04), ell(1.20, y, 0.02, 0.04)), '#d8d0b0', bv=0.012, gl=0.5, sh=0.3)
            D(cv, rect(1.10, y - 0.04, 1.13, y + 0.04), '#3a3a40')
    a0, a1 = (0.86, 0.20), (0.34, 0.60)
    # the beam: a thin, intense violet line out of the magnet ring
    b1 = (a1[0] - 0.9, a1[1] + 0.69)
    glowline(cv, [a1, b1], mw(0.034, 0.010), '#b050ff', size=mw(0.07, 0.04), strength=1.0)
    cv.add('#d8a0ff', blur(line([a1, b1], mw(0.06, 0.03)), 0.03) * 0.5)
    truss(cv, a0, a1, 0.12, '#c8d0da', lw=mw(0.020, 0.006))
    for t in (0.0, 0.08, 0.16):                                          # the ring of magnets
        x, y = a1[0] + (a0[0] - a1[0]) * t, a1[1] + (a0[1] - a1[1]) * t
        rm = rot(ring(x, y, 0.035, 0.11, mw(0.024, 0.01)), -38, x, y)
        S(cv, rm, '#c8ccd8', bv=0.008, gl=0.8, sh=0.3)
        cv.glow(rm, '#9a5aff', 0.02, 0.4)
    for t in (0.45, 0.65):                                               # fuel-fibre reactor drums
        x, y = a1[0] + (a0[0] - a1[0]) * t, a1[1] + (a0[1] - a1[1]) * t
        S(cv, rot(rrect(x - 0.09, y - 0.045, x + 0.09, y + 0.045, 0.02), 38, x, y), '#6a6e78', bv=0.02, gl=0.6, sh=0.3)
    S(cv, rot(ell(a0[0], a0[1], 0.03, 0.12), -38, *a0), '#e8ecf0', bv=0.02, gl=0.7, sh=0.3)   # the forward shield


@wonder('transhuman', 'deep', neb='#4a2a5a', people='none')
def hz_interstellar_interceptor(cv):
    """Project Lyra (Hein et al. 2019) and ESA's Comet Interceptor: a fast probe chasing an interstellar visitor like
    1I/'Oumuamua (2017) - elongated, reddish, tumbling, on a straight hyperbolic path."""
    if not ICON:                                                     # the Solar System's curved orbits; a straight path across
        sun(cv, 1.12, 0.80, 0.04)
        for k, (r, col) in enumerate(((0.16, '#c8a070'), (0.30, '#4a8ad0'), (0.46, '#c8643a'), (0.80, '#d9b48a'))):
            cv.add('#8a9ac8', ring(1.12, 0.80, r * 1.6, r, 0.0025) * 0.35)
            p = ellpts(1.12, 0.80, r * 1.6, r, 200 + 25 * k, 200 + 25 * k, 1)[0]
            cv.over(col, ell(p[0], p[1], 0.012))
        K.ring_station(cv, -0.12, 0.78, 0.22, tilt=10)
    path = [(xl(0) - 0.1, 0.92), (xr(0) + 0.1, 0.02)] if not ICON else [(0.0, 0.86), (1.0, 0.18)]
    (x0, y0), (x1, y1) = path
    dots = ells([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, mw(0.008, 0.003), mw(0.008, 0.003)) for t in np.linspace(0, 1, 40 if ICON else 90) if abs(t - 0.5) > 0.06])
    cv.add('#d8c8b8', dots * 0.7)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for k, a in ((0.25, 50), (0.45, 30)):                                # the tumble: faint after-images
        cv.add('#5a2a1a', blur(rot(ell(cx, cy, 0.24, 0.055), a, cx, cy), 0.01) * k)
    cv.add('#8a7a9a', blur(rot(ell(0.5, 0.5, 0.9, 0.12), 30, 0.5, 0.5), 0.06) * 0.35)
    rock_blob(cv, cx, cy, 0.30, 0.075, col='#a04a2a', ang=18, craters=3, lumpy=0.5)
    # the probe curving in from the side, engine burning
    arc_pts = bez((0.92, 0.94), (0.86, 0.62), (cx + 0.12, cy + 0.08), 18) if ICON else bez((0.95, 0.98), (0.90, 0.70), (cx + 0.12, cy + 0.08), 18)
    cv.add('#ffffff', lines([(arc_pts[i], arc_pts[i + 1]) for i in range(0, 12, 2)], mw(0.006, 0.0025)) * 0.6)
    px, py = arc_pts[12]
    ang = math.degrees(math.atan2(-(arc_pts[13][1] - py), arc_pts[13][0] - px))
    cv.glow(taper([tp([(-0.05, 0)], px, py, 1, ang)[0], tp([(-0.16, 0)], px, py, 1, ang)[0]], 0.03, 0.005), '#ffb060', 0.03, 0.9)
    S(cv, poly(tp([(-0.05, -0.025), (0.05, -0.015), (0.07, 0), (0.05, 0.015), (-0.05, 0.025)], px, py, 1, ang)), '#f2f4f6', bv=0.012, gl=0.8, sh=0.3)
    solar_wing(cv, *tp([(-0.01, -0.06)], px, py, 1, ang)[0], 0.03, 0.06, ang)
    solar_wing(cv, *tp([(-0.01, 0.06)], px, py, 1, ang)[0], 0.03, 0.06, ang)


@wonder('transhuman', 'lab', national=True, people='none')
def hz_planetary_protection_office(cv):
    """COSPAR's planetary protection (policy since 1964; Outer Space Treaty art. IX): keep life from where it does not
    belong - both ways (Viking's dry-heat sterilisation, Apollo's quarantine)."""
    wy = 0.36
    wm = rect(xl(0.06), 0.06, xr(0.06), wy)

    def view(c):
        K.space(c, '#060a1e', nstars=40)
        K.planet(c, 0.80 if ICON else 1.00, 0.22, 0.13 if ICON else 0.16, 'mars')
    window_view(cv, wm, view, frame='#c8ccd2', bars=[((x, 0.06), (x, wy)) for x in np.arange(xl(0.06) + 0.25, xr(0.06), 0.25)])
    cv.add('#c890ff', blur(poly([(0.30, 0.0), (0.70, 0.0), (0.92, 0.9), (0.08, 0.9)]), 0.05) * 0.25)     # the violet sterilising light
    if ICON:
        S(cv, poly([(0.26, 0.92), (0.58, 0.92), (0.52, 0.76), (0.32, 0.76)]), '#c8ccd2', bv=0.01, gl=0.5, sh=0.4)
        g = ell(0.42, 0.54, 0.23)
        cv.over('#d8f0ff', g * 0.35)
        K.planet(cv, 0.42, 0.56, 0.11, 'earth')
        S(cv, ring(0.42, 0.54, 0.23, 0.23, 0.018), '#e8f4ff', bv=0.006, gl=0.9, sh=0.2, ol=0.35)
        cv.add('#ffffff', arc(0.42, 0.54, 0.18, 0.18, 200, 250, 0.02) * 0.7)
        shield(cv, 0.78, 0.68, 0.30, col='#f4f6f8', rim='#3aa86a')
        D(cv, union(rect(0.765, 0.58, 0.795, 0.74), rect(0.72, 0.645, 0.84, 0.675)), '#3aa86a')
        return
    lander(cv, 0.5, 0.86, 0.46)
    cv.add('#d8b0ff', blur(ell(0.5, 0.66, 0.30, 0.24), 0.05) * 0.3)
    for x, d, p in ((0.16, 1, 'hold'), (0.84, -1, 'hold'), (-0.12, 1, 'walk'), (1.10, -1, 'stand')):
        person(cv, x, 0.96, 0.30, d=d, pose=p, coat='#f4f6f8', legs='#e8ecf0', head='hood', headc='#f4f6f8', weapon_='tablet' if p == 'hold' else None)


@wonder('transhuman', 'space', people='none')
def hz_gravity_tractor(cv):
    """Lu and Love (Nature, 2005): a ~20 t craft hovering beside a ~200 m asteroid tows it by gravity alone, its
    thrusters canted so their exhaust misses the rock."""
    if not ICON:
        K.planet(cv, 1.12, 0.74, 0.09, 'earth')
        K.planet(cv, 1.20, 0.66, 0.02, 'moon')
    ax, ay = (0.36, 0.58) if ICON else (0.30, 0.56)
    path = bez((ax - 0.30, ay + 0.40), (ax + 0.15, ay + 0.35), (xr(0.06), ay + 0.05), 24)
    cv.add('#7ab8ff', lines([(path[i], path[i + 1]) for i in range(0, 23, 2)], mw(0.012, 0.004)) * 0.8)
    S(cv, poly(tp([(0, -0.03), (0.06, 0), (0, 0.03)], path[-1][0], path[-1][1], 1, 12)), '#7ab8ff', bv=0.004, sh=0)
    rock_blob(cv, ax, ay, 0.30, 0.24, col='#8a8478', ang=-15, craters=9)
    tx, ty = 0.80 if ICON else 0.76, 0.34 if ICON else 0.36
    for k in (-1, 1):                                                    # plumes canted away from the rock
        e = (tx + 0.04, ty + k * 0.06)
        f = (tx + 0.24, ty + k * 0.30)
        fade = np.clip(1 - np.hypot(XN - e[0], YN - e[1]) / 0.42, 0, 1) ** 0.8
        cv.glow(taper([e, f], 0.04, 0.12) * fade, '#ff8a2a', 0.04, 1.0)
        cv.add('#ffb050', taper([e, f], 0.035, 0.09) * fade * 0.6)
        cv.add('#fff0c0', taper([e, f], 0.02, 0.004) * fade)
    solar_wing(cv, tx, ty - 0.13, 0.04, 0.14)
    solar_wing(cv, tx, ty + 0.13, 0.04, 0.14)
    S(cv, rrect(tx - 0.07, ty - 0.06, tx + 0.07, ty + 0.06, 0.015), rgrad(tx - 0.03, ty - 0.03, 0.12, '#ffe8a0', '#a87a2a'), bv=0.02, gl=0.8, sh=0.3)
    S(cv, ell(tx - 0.07, ty, 0.02, 0.04), '#c8ccd2', bv=0.006, gl=0.6, sh=0.1)


@wonder('transhuman', 'deep', people='none')
def hz_project_orion(cv):
    """Project Orion (1958-65; Everett and Ulam 1955; Dyson): a ship riding a pusher plate on shock absorbers. The
    picture shows the ship and its flash, nothing of how the charges work."""
    if not ICON:
        K.planet(cv, 1.06, 0.18, 0.07, 'saturn')
        spacecraft(cv, 0.06, 0.38, 0.16, kind='capsule')
        cv.add('#ffffff', line([(0.12, 0.38), (0.30, 0.38)], 0.002) * 0.3)
    cx = 0.5
    cv.add('#ff9a40', np.clip(1 - np.hypot(XN - cx, (YN - 1.0) * 1.2) / 0.75, 0, 1) ** 1.3)       # the flash beyond the plate
    cv.add('#fff4e0', np.clip(1 - np.hypot(XN - cx, (YN - 0.97) * 1.6) / 0.42, 0, 1) ** 1.0)
    K.rays(cv, cx, 0.98, '#ffe0b0', n=16, strength=0.35, length=0.7)
    S(cv, union(rect(cx - 0.11, 0.18, cx + 0.11, 0.56), ell(cx, 0.18, 0.11, 0.08)), hgrad('#f4f4f2', '#8a8e96', cx - 0.11, cx + 0.11), bv=0.04, gl=0.6, sh=0.35)
    D(cv, union(rect(cx - 0.11, 0.30, cx + 0.11, 0.315), rect(cx - 0.11, 0.44, cx + 0.11, 0.455)), '#6a6e76')
    D(cv, ells([(cx - 0.05 + 0.05 * i, 0.24, 0.012, 0.012) for i in range(3)]), '#2a3a5a')
    S(cv, rect(cx - 0.16, 0.56, cx + 0.16, 0.62), '#9aa0a8', bv=0.01, gl=0.5, sh=0.3)
    for x in (cx - 0.12, cx - 0.04, cx + 0.04, cx + 0.12):                # the shock absorbers
        S(cv, rect(x - 0.022, 0.62, x + 0.022, 0.70), '#c8ccd2', bv=0.008, gl=0.7, sh=0.2)
        S(cv, rect(x - 0.012, 0.70, x + 0.012, 0.78), '#e8ecf0', bv=0.006, gl=0.8, sh=0.1)
    S(cv, ell(cx, 0.80, 0.36, 0.07), vgrad('#e8ecf0', '#5a5e66', 0.73, 0.87), bv=0.03, gl=0.7, sh=0.3)
    S(cv, ell(cx, 0.79, 0.30, 0.045), '#b8bcc4', bv=0.01, gl=0.6, sh=0, ol=0.3)
    cv.add('#ffd090', ell(cx, 0.835, 0.36, 0.03, soft=3) * 0.8)


# ===================================================================================== Stellar (8)
@wonder('stellar', 'mars', horizon=0.66, people='none')
def hz_super_greenhouse_works(cv):
    """Gerstell et al. (PNAS 2001), Marinova et al. (2005): factories breathing out engineered fluorine gases to warm
    Mars - the sky slowly turning blue."""
    cv.over(vgrad('#4a78b8', '#d8a880', 0.0, 0.62), band(-1, 0.62) * 0.75)
    rng = cv.rng
    for _ in range(7 if ICON else 16):                                      # rocks with melting frost
        x, y = (0.05 + 0.9 * rng.random()) if ICON else randx(rng), 0.74 + 0.22 * rng.random()
        w = 0.03 + 0.05 * rng.random()
        r_ = poly([(x - w, y), (x - w * 0.4, y - w * 0.7), (x + w * 0.5, y - w * 0.6), (x + w, y)])
        S(cv, r_, '#7a3a20', bv=0.01, gl=0.1, sh=0.3, ol=0.4)
        cv.over('#f4f8fc', r_ * band(-1, y - w * 0.45) * 0.8)
        cv.add('#8ac8f0', ell(x + w * 0.9, y + 0.006, w * 0.5, 0.006) * 0.6)
    if not ICON:
        for x in (1.06, 1.18):
            K.dome_hab(cv, x, 0.86, 0.16)

    def stack(x, base, h, w):
        top = base - h
        S(cv, poly([(x - w, base), (x - w * 0.55, top), (x + w * 0.55, top), (x + w, base)]), hgrad('#f2eee8', '#9a8e86', x - w, x + w), bv=0.02, gl=0.4, sh=0.4)
        for f in (0.18, 0.55):
            yy = top + h * f
            ww = w * (0.55 + 0.45 * f)
            D(cv, rect(x - ww, yy, x + ww, yy + h * 0.06), '#a8452a')
        plume = Z()
        for i in range(6):
            plume = union(plume, ell(x - 0.02 - i * 0.05, top - 0.04 - i * 0.035, 0.03 + i * 0.022, 0.02 + i * 0.012))
        cv.add('#e8f4ff', blur(plume, 0.02) * 0.45)
        cv.add('#a8d8ff', blur(plume, 0.05) * 0.25)
    if ICON:
        S(cv, rect(0.12, 0.70, 0.60, 0.86), '#8a8e96', bv=0.01, sh=0.4)
        D(cv, union(*[rect(x, 0.74, x + 0.05, 0.80) for x in np.arange(0.16, 0.56, 0.09)]), '#ffd890')
        stack(0.66, 0.88, 0.76, 0.10)
        stack(0.30, 0.72, 0.30, 0.05)
    else:
        for x, h in ((-0.12, 0.50), (0.12, 0.62), (0.40, 0.74), (0.66, 0.70), (0.90, 0.58)):
            stack(x, 0.88, h, 0.07)


@wonder('stellar', 'habitat', national=True, people='none')
def hz_moon_tree_grove(cv):
    """The Moon Trees: seeds flown around the Moon by Stuart Roosa on Apollo 14 (1971), planted on Earth in 1976 -
    loblolly pine, sycamore, sweetgum, redwood, Douglas fir."""
    if ICON:                                                          # a curved habitat window, the Moon beyond
        wm = ell(0.5, 0.80, 0.48, 0.74) * band(-1, 0.64)

        def view(c):
            K.space(c, '#05081a', nstars=50)
            crescent_moon(c, 0.70, 0.24, 0.13, phase=0.55)
        window_view(cv, wm, view, frame='#d8dce2', bars=[((0.5 + k * 0.17, 0.06), (0.5 + k * 0.22, 0.64)) for k in (-1, 1)] + [((0.04, 0.40), (0.96, 0.40))])
        S(cv, ell(0.5, 1.04, 0.70, 0.36), vgrad('#8ac85a', '#3a7a2a', 0.68, 1.0), bv=0.03, gl=0.3, sh=0.4)
        K.tree(cv, 0.44, 0.86, 0.46, kind='round', leaf='#4a9a3a')
        S(cv, rect(0.70, 0.82, 0.80, 0.88), '#a8a8a0', bv=0.006, gl=0.4, sh=0.3)
        return
    # splash: parkland of a cylinder habitat, land curving up, a long window with the Moon
    wm = band(0.04, 0.16)

    def view(c):
        K.space(c, '#05081a', nstars=40)
        crescent_moon(c, 1.04, 0.10, 0.05, phase=0.55)
    window_view(cv, wm, view, frame='#d8dce2', bars=[((x, 0.04), (x, 0.16)) for x in np.arange(XMIN, XMAX, 0.2)])
    for x, k, s in ((-0.18, 'pine', 0.56), (-0.02, 'round', 0.40), (0.10, 'pine', 0.70), (0.86, 'pine', 0.64), (0.98, 'round', 0.44), (1.16, 'pine', 0.58)):
        K.tree(cv, x, 0.88, s, kind=k, leaf='#2f6a2c' if k == 'pine' else '#4a9a3a', trunk='#8a4a2a' if s > 0.6 else WOOD)
    for x in (0.24, 0.74):                                                # the redwoods: tall red columns, crowns high
        S(cv, rect(x - 0.025, 0.24, x + 0.025, 0.88), '#a84a2a', bv=0.01, gl=0.2, sh=0.3)
        S(cv, union(*[ell(x + dx, y, 0.07, 0.05) for dx, y in ((0, 0.24), (-0.04, 0.32), (0.04, 0.38), (0, 0.44))]), '#2a5a2a', bv=0.02, gl=0.2, sh=0.3)
    K.tree(cv, 0.5, 0.86, 0.66, kind='round', leaf='#5aa040')               # the oldest: a sycamore
    S(cv, poly([(0.56, 0.90), (0.66, 0.90), (0.64, 0.84), (0.58, 0.84)]), '#8a8a82', bv=0.006, gl=0.4, sh=0.3)
    for x, s, c in ((0.70, 0.26, '#3a5a8a'), (0.76, 0.24, '#a83a3a'), (0.81, 0.15, '#d8a030')):
        person(cv, x, 0.98, s, d=-1, coat=c, legs='#2a2a30')


@wonder('stellar', 'space', people='none')
def hz_earth_ring(cv):
    """Pearson et al. (2006): a ring of controlled mirror craft in the Earth's equatorial plane, its shadow cooling the
    tropics."""
    cx, cy, r = (0.5, 0.52, 0.27) if ICON else (0.44, 0.50, 0.30)
    tilt = -16
    ringm = rot(sub(ell(cx, cy, r * 1.75, r * 0.38), ell(cx, cy, r * 1.62, r * 0.33)), tilt, cx, cy)
    back = ringm * rot(rect(-2, -2, 3, cy), tilt, cx, cy)
    cv.add('#f8e0a0', back * 0.6)
    K.planet(cv, cx, cy, r, 'earth')
    disc = ell(cx, cy, r)
    sh_band = rot(sub(ell(cx, cy + r * 0.32, r * 1.2, r * 0.22), ell(cx, cy + r * 0.32, r * 1.2, r * 0.15)), tilt, cx, cy)
    cv.mul(blur(sh_band, 0.006) * disc, 0.45)
    front = ringm * rot(rect(-2, cy, 3, 3), tilt, cx, cy)
    cv.glow(front, '#ffe8a0', 0.015, 0.5)
    cv.over('#fff4d0', front * 0.95)
    sparks = ells([(p[0], p[1], mw(0.006, 0.0025), mw(0.006, 0.0025)) for p in ellpts(cx, cy, r * 1.685, r * 0.355, 0, 360, 70, tilt)])
    cv.add('#ffffff', sparks * 0.9)
    if not ICON:
        K.planet(cv, 1.14, 0.16, 0.05, 'moon')
        K.cylinder_hab(cv, 1.04, 0.80, 0.50, tilt=-12)
        for i in range(5):
            cv.add('#ffe8a0', rot(ell(0.92 + i * 0.05, 0.80 - i * 0.012, 0.008), -12, 1.04, 0.80))


@wonder('stellar', 'space', people='none')
def hz_moon_museum(cv):
    """The Moon Museum (1969): a ceramic wafer about 19 x 13 mm with six artists' drawings, said to be fixed to a
    leg of Apollo 12's lander - never confirmed."""
    def chip_(x, y, s, ang):
        m = rot(rrect(x - s / 2, y - s * 0.34, x + s / 2, y + s * 0.34, s * 0.03), ang, x, y)
        S(cv, m, '#f6f4ee', bv=s * 0.06, gl=0.6, sh=0.4)
        segs = []
        for i in range(6):
            gx, gy = x - s * 0.32 + (i % 3) * s * 0.32, y - s * 0.15 + (i // 3) * s * 0.30
            q = s * 0.11
            segs += {0: [((gx - q, gy), (gx + q, gy))],
                     1: [((gx - q, gy + q * 0.5), (gx - q * 0.3, gy - q * 0.5)), ((gx - q * 0.3, gy - q * 0.5), (gx + q * 0.3, gy + q * 0.5)), ((gx + q * 0.3, gy + q * 0.5), (gx + q, gy - q * 0.5))],
                     2: [((gx - q, gy - q), (gx + q, gy - q)), ((gx + q, gy - q), (gx + q, gy + q)), ((gx + q, gy + q), (gx - q, gy + q)), ((gx - q, gy + q), (gx - q, gy - q))],
                     3: [((gx, gy - q), (gx + q, gy + q)), ((gx + q, gy + q), (gx - q, gy + q)), ((gx - q, gy + q), (gx, gy - q))],
                     4: [((gx - q, gy), (gx + q, gy)), ((gx, gy - q), (gx, gy + q)), ((gx - q * 0.7, gy - q * 0.7), (gx + q * 0.7, gy + q * 0.7))],
                     5: [((gx - q, gy + q), (gx - q, gy - q)), ((gx - q, gy - q), (gx + q * 0.6, gy - q)), ((gx + q * 0.6, gy - q), (gx + q * 0.6, gy + q * 0.3))]}[i]
        cv.over('#1a1a1e', rot(lines(segs, mw(0.008, 0.003)), ang, x, y) * 0.9)
    if ICON:
        K.planet(cv, 0.66, 0.40, 0.34, 'moon')
        # two gloved fingers of a pressure suit
        S(cv, union(ell(1.0, 0.62, 0.22, 0.30)), vgrad('#f4f4f2', '#9aa0a8', 0.32, 0.92), bv=0.06, gl=0.3, sh=0.4)     # the back of the glove
        S(cv, union(taper([(0.95, 0.34), (0.78, 0.36), (0.62, 0.38)], 0.13, 0.11), ell(0.62, 0.38, 0.055)), vgrad('#ffffff', '#b8bcc4', 0.28, 0.46), bv=0.04, gl=0.4, sh=0.4)
        S(cv, union(taper([(0.98, 0.84), (0.80, 0.74), (0.62, 0.64)], 0.15, 0.11), ell(0.62, 0.64, 0.055)), vgrad('#ffffff', '#a8acb4', 0.6, 0.9), bv=0.04, gl=0.4, sh=0.4)
        for p, a in (((0.80, 0.36), 0), ((0.80, 0.745), 30)):
            D(cv, rot(ell(p[0], p[1], 0.012, 0.062), a, *p), '#8a9098')
        D(cv, ell(0.62, 0.36, 0.03, 0.02), '#d8dce2')
        D(cv, ell(0.62, 0.66, 0.03, 0.02), '#d8dce2')
        chip_(0.45, 0.51, 0.30, 10)
        return
    # splash: the museum hall of a habitat - galleries in rings round a void, art in free fall, the chip in its case
    cv.fill(vgrad('#1a1814', '#3a3428', 0.0, 1.0))
    for k, y in enumerate((0.18, 0.40, 0.64, 0.90)):
        rx = 0.36 + 0.28 * k
        S(cv, sub(ell(0.5, y, rx + 0.06, 0.05 + 0.03 * k), ell(0.5, y - 0.01, rx, 0.035 + 0.025 * k)), '#efe6d2', bv=0.01, gl=0.3, sh=0.4)
        for j in range(7 + 3 * k):                                       # paintings of many worlds along the balconies
            a = 200 + j * (140.0 / (6 + 3 * k))
            px_, py_ = ellpts(0.5, y - 0.06, rx + 0.03, 0.05 + 0.03 * k, a, a, 1)[0]
            w = 0.02 + 0.012 * k
            S(cv, rect(px_ - w, py_ - w * 1.2, px_ + w, py_), ('#c8643a', '#3a7ab0', '#e0b050', '#5a9a6a', '#8a5ab0')[j % 5], bv=0.004, gl=0.3, sh=0.2)
    K.stars(cv, 15, region=lambda x, y: abs(x - 0.5) < 0.25 and y < 0.14)
    for x, y, c, ang in ((0.18, 0.30, '#d8a030', 20), (0.82, 0.52, '#c8ccd2', -30), (0.30, 0.56, '#a83a3a', 60), (1.05, 0.26, '#3a8a7a', 10)):
        S(cv, rot(union(ell(x, y, 0.04), rect(x - 0.01, y, x + 0.01, y + 0.07)), ang, x, y), c, bv=0.012, gl=0.7, sh=0.4)
    S(cv, rect(0.44, 0.66, 0.56, 0.86), '#2a2a2a', bv=0.006, gl=0.3, sh=0.4)          # the lit case at the centre
    cv.glow(rect(0.44, 0.58, 0.56, 0.66), '#fff0c0', 0.04, 0.6)
    S(cv, rect(0.44, 0.56, 0.56, 0.66), '#e8f4ff', bv=0.004, gl=0.9, sh=0, ol=0.3)
    chip_(0.50, 0.62, 0.06, 0)


@wonder('stellar', 'deep', neb='#1a3a4a', people='none')
def hz_panspermia_sails(cv):
    """Mautner and Matloff (1979), Mautner (1997): microbial capsules on solar sails sent to young star-forming
    clouds - directed panspermia."""
    rng = cv.rng
    nx_, ny_ = (0.80, 0.22) if ICON else (1.02, 0.20)
    neb = blur(union(*[ell(nx_ + 0.12 * (rng.random() - 0.5) * 2, ny_ + 0.08 * (rng.random() - 0.5) * 2, 0.08 + 0.08 * rng.random(), 0.06 + 0.05 * rng.random()) for _ in range(7)]), 0.06)
    cv.add('#3ac8b8', neb * 0.7)
    cv.add('#a05ad8', shift(neb, 0.05, 0.04) * 0.5)
    for _ in range(6):
        glowdot(cv, nx_ + 0.15 * (rng.random() - 0.5), ny_ + 0.1 * (rng.random() - 0.5), 0.006, '#ffffff', 0.9)
    sx, sy = (0.06, 0.92) if ICON else (-0.16, 0.92)
    sun(cv, sx, sy, 0.10 if ICON else 0.08, halo=3.5)
    cv.add('#ffe8a0', blur(poly([(sx, sy - 0.05), (sx, sy + 0.05), (nx_, ny_ + 0.12), (nx_ - 0.06, ny_)]), 0.05) * 0.2)
    n = 9 if ICON else 34
    for i in range(n):
        t = (i + 0.5) / n
        x = sx + (nx_ - sx) * t + (rng.random() - 0.5) * (0.18 if ICON else 0.4)
        y = sy + (ny_ - sy) * t + (rng.random() - 0.5) * (0.14 if ICON else 0.3)
        s = (0.24 - 0.13 * t) * (1 if ICON else 0.6)
        a = rng.random() * 40 - 20
        sm = rot(regpoly(x, y, s * 0.5, 4, 0.0), a, x, y)
        cv.over('#f8d070', sm * 0.6)
        cv.add('#fff0b0', blur(sm, 0.01) * 0.3)
        cv.add('#fff0b0', sub(sm, blur(sm, 0.004) * 0 + rot(regpoly(x, y, s * 0.45, 4, 0.0), a, x, y)) * 0.9)
        cv.over('#e8eef0', ell(x, y, max(0.006, s * 0.08)))
        cv.add('#ffffff', ell(x, y, max(0.004, s * 0.05)) * 0.9)
    if not ICON:
        K.ring_station(cv, 0.06, 0.70, 0.46, tilt=8)


@wonder('stellar', 'deep', people='none')
def hz_photon_rocket(cv):
    """Saenger's photon rocket (1953): a ship driven by light thrown back from a vast concave mirror."""
    if not ICON:
        sun(cv, -0.20, 0.30, 0.05)
        truss(cv, (0.86, 0.90), (1.30, 0.70), 0.05, '#7a828c')
        K.ring_station(cv, 1.12, 0.84, 0.30, tilt=-10)
    cy = 0.50
    mx = 0.30 if ICON else 0.26
    beam = poly([(mx - 0.02, cy - 0.24), (mx - 0.02, cy + 0.24), (xl(0) - 0.2, cy + 0.16), (xl(0) - 0.2, cy - 0.16)])
    fade = np.clip((XN - (xl(0) - 0.2)) / (mx - xl(0) + 0.2), 0, 1)
    cv.glow(beam, '#a080ff', 0.08, 0.9)
    cv.add('#e8e0ff', beam * (0.35 + 0.55 * fade))
    core = poly([(mx - 0.02, cy - 0.10), (mx - 0.02, cy + 0.10), (xl(0) - 0.2, cy + 0.04), (xl(0) - 0.2, cy - 0.04)])
    cv.add('#ffffff', blur(core, 0.02) * 0.95)
    # the needle: a slender hull far forward of the mirror
    S(cv, poly([(mx + 0.04, cy - 0.012), (0.80, cy - 0.016), (0.96, cy), (0.80, cy + 0.016), (mx + 0.04, cy + 0.012)]), hgrad('#9aa2ac', '#f4f6f8', mx, 0.96), bv=0.008, gl=0.8, sh=0.3)
    S(cv, rrect(0.66, cy - 0.04, 0.80, cy + 0.04, 0.02), '#e8ecf0', bv=0.02, gl=0.7, sh=0.3)
    for x in (0.50, 0.58):
        S(cv, poly([(x, cy - 0.012), (x + 0.03, cy - 0.12), (x + 0.06, cy - 0.12), (x + 0.04, cy - 0.012)]), '#c8ccd2', bv=0.004, gl=0.6, sh=0.2)
        S(cv, poly([(x, cy + 0.012), (x + 0.03, cy + 0.12), (x + 0.06, cy + 0.12), (x + 0.04, cy + 0.012)]), '#aab0b8', bv=0.004, gl=0.6, sh=0.2)
    # the mirror: a deep bowl opening backward
    bowl = sub(ell(mx + 0.02, cy, 0.10, 0.30), ell(mx - 0.035, cy, 0.10, 0.28))
    S(cv, bowl, vgrad('#d8dce4', '#5a6070', cy - 0.3, cy + 0.3), bv=0.02, gl=0.9, sh=0.3, ol=0.8)
    S(cv, ring(mx - 0.035, cy, 0.10, 0.28, mw(0.016, 0.006)), '#4a5060', bv=0.004, gl=0.6, sh=0)
    thin(cv, lines([((mx + 0.09, cy - 0.22), (mx + 0.20, cy)), ((mx + 0.09, cy + 0.22), (mx + 0.20, cy))], mw(0.008, 0.003)), '#c8ccd2', sh=0)


@wonder('stellar', 'hall', national=True, people='none')
def hz_planetary_gazetteer(cv):
    """The IAU Working Group for Planetary System Nomenclature (1973) and the USGS Gazetteer: every crater, mountain
    and plain of the other worlds given a name by theme."""
    if ICON:
        cv.fill(vgrad('#5a3a22', '#2a1a0e', 0.0, 1.0))
        cv.img = np.clip(cv.img * (0.9 + 0.2 * noise(cv.rng, 30, 2)[..., None]), 0, 1)
        lp = poly([(0.06, 0.22), (0.49, 0.26), (0.49, 0.86), (0.08, 0.82)])
        rp = poly([(0.51, 0.26), (0.94, 0.22), (0.92, 0.82), (0.51, 0.86)])
        S(cv, union(poly([(0.04, 0.24), (0.96, 0.24), (0.95, 0.88), (0.05, 0.88)])), '#1e3a6a', bv=0.01, gl=0.3, sh=0.5)
        for m in (lp, rp):
            S(cv, m, vgrad('#f6ecd0', '#d8c49a', 0.22, 0.86), bv=0.012, gl=0.2, sh=0.15)
        cv.mul(blur(rect(0.47, 0.24, 0.53, 0.88), 0.012), 0.4)
        cv.over('#2a4a8a', ring(0.28, 0.53, 0.16, 0.16, 0.012))
        cv.over('#7a98c8', ell(0.28, 0.53, 0.155) * 0.35)
        for x, y, r in ((0.23, 0.47, 0.035), (0.33, 0.58, 0.028), (0.26, 0.61, 0.018), (0.34, 0.46, 0.02)):
            cv.over('#2a4a8a', ring(x, y, r, r, 0.008))
        for x, y in ((0.23, 0.47), (0.33, 0.58), (0.34, 0.46)):             # leader lines to the names (no letters)
            cv.over('#5a3a2a', line([(x, y), (x + 0.12, y - 0.06)], 0.006) * 0.7)
        cv.over('#5a3a2a', lines([((x, y), (x + 0.12, y)) for x, y in ((0.58, 0.38), (0.58, 0.46), (0.58, 0.54), (0.58, 0.62), (0.58, 0.70))], 0.012) * 0.55)
        quill(cv, 0.74, 0.58, 0.46, ang=-55)
        return
    # splash: a domed reading room - globes of the worlds, scholars at long tables, the planet being named overhead
    for k in range(9):                                                   # the dome's ribs
        a = 180 + k * 22.5
        cv.over('#6a4a2a', line([(0.5, 0.0), (0.5 + 1.2 * math.cos(math.radians(a)), 0.60 + 0.5 * math.sin(math.radians(a)))], 0.012) * 0.6)
    K.planet(cv, 0.5, 0.22, 0.14, 'mars')
    cv.add('#7ac8ff', ring(0.5, 0.22, 0.145, 0.145, 0.006) * 0.9)
    for x, y in ((0.45, 0.18), (0.55, 0.26), (0.52, 0.14), (0.43, 0.28)):
        glowdot(cv, x, y, 0.006, '#9ad8ff', 0.9)
    for x, body in ((-0.12, 'moon'), (0.14, 'venus'), (0.86, 'europa'), (1.12, 'callisto')):
        S(cv, rect(x - 0.008, 0.52, x + 0.008, 0.70), '#6a4a2a', bv=0.004, sh=0.2)
        S(cv, ell(x, 0.71, 0.04, 0.012), '#5a3a20', bv=0.004, sh=0.2)
        K.planet(cv, x, 0.44, 0.08, body)
        S(cv, arc(x, 0.44, 0.095, 0.095, 120, 300, 0.008), BRASS, bv=0.003, gl=0.8, sh=0)
    for y, s in ((0.80, 0.11), (0.93, 0.13)):
        busts(cv, list(np.arange(XMIN + 0.1, XMAX - 0.05, 0.13)), y - 0.02, s, ['#2a3a5a', '#5a3a2a', '#3a5a4a', '#6a5a3a'])
        S(cv, rect(XMIN - 0.05, y, XMAX + 0.05, y + 0.04), '#6a4424', bv=0.008, gl=0.3, sh=0.4)
        for x in np.arange(XMIN + 0.04, XMAX, 0.16):
            S(cv, rect(x, y - 0.012, x + 0.10, y + 0.004), '#efe2c0', bv=0.003, sh=0.2)


@wonder('stellar', 'space', people='none')
def hz_circumlunar_collider(cv):
    """Beacham and Zimmermann (2021): an ~11,000 km ring of superconducting magnets round the Moon, cooled by the
    lunar night - a step toward a Planck-scale collider."""
    if ICON:
        cx, cy, r = 0.5, 0.52, 0.38
        K.planet(cv, cx, cy, r, 'moon')
        pts = ellpts(cx, cy, r * 0.995, r * 0.24, 0, 180, 60, -12)
        glowline(cv, pts, mw(0.014, 0.006), '#4aa8ff', size=mw(0.03, 0.02))
        fx, fy = pts[22]
        cv.glow(ell(fx, fy, 0.03), '#ffffff', 0.05, 1.0)
        S(cv, star(fx, fy, 0.08, 4, 0.18), '#ffffff', bv=0.004, gl=0.5, sh=0, ol=0.2)
        for k in (-1, 1):
            p = pts[22 + 6 * k]
            glowdot(cv, p[0], p[1], 0.012, '#c8e8ff', 0.9)
        return
    # splash: the Moon seen from orbit at lunar night (earthshine), the ring running over plains and rims
    K.planet(cv, 0.5, 1.50, 1.12, 'moon', light=(0.2, -0.9))
    cv.mul(ell(0.5, 1.50, 1.12), 0.55)
    cv.add('#6a7aa8', ell(0.5, 1.50, 1.12) * 0.08)
    pts = ellpts(0.5, 1.50, 1.1, 0.80, 200, 340, 120, 0)
    glowline(cv, pts, 0.006, '#4aa8ff', size=0.02)
    fx, fy = pts[70]
    cv.glow(ell(fx, fy, 0.03), '#ffffff', 0.06, 1.0)
    S(cv, star(fx, fy, 0.10, 4, 0.15), '#ffffff', bv=0.004, gl=0.5, sh=0, ol=0.2)
    K.dome_hab(cv, fx + 0.10, fy + 0.04, 0.12)
    K.planet(cv, 1.10, 0.18, 0.06, 'earth')


if __name__ == '__main__':
    run('icons_r11_ph', ICONS, 'r11_ph')
