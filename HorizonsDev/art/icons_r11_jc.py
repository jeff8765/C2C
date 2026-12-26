"""Round 11 "Grandeur" - the pictures of batch JC (nine great companies): per corporation its button (the emblem of
its glyph on a white badge), its headquarters and office buildings and its executive unit = 36 icons.  The 9 x 2
font glyphs are drawn by glyphs_r11_jc.py.

    python icons_r11_jc.py [ids] [--procs 4]      -> art/out/r11_jc/icon, big, sheets, lint

Painter r11-art-u2.  Each emblem carries the ONE thing the historical body was known by; no historical trademarks or
seals copied, no flags, no text.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ur import hull, at, box, rig, funnel, foam, trail, plan, farshore, lattice   # noqa: F401
from icons_r11_ud import guy, screen, tyre, POSES_X                                        # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== the corporation badge
def corp(col, field=None, badge='#f4f2ea', rim='#c89a5a'):
    """Corporation button: the firm's emblem in its colour on a round badge, copper finish (round-8 style)."""
    def deco(body):
        name = body.__name__

        def scene():
            cv = Canvas(seed_of(name))
            dark = field or darken(col, 0.45)
            K.interior(cv, darken(dark, 0.45), dark, 0.5, 0.42)
            S(cv, ell(0.5, 0.5, 0.41), rgrad(0.42, 0.40, 0.5, lighten(badge, 0.3), darken(badge, 0.12)), bv=0.03, gl=0.5, sh=0.5)
            S(cv, ring(0.5, 0.5, 0.41, 0.41, 0.025), rim, bv=0.01, gl=0.7, sh=0, ol=0.5)
            cv.over(darken(badge, 0.15), ring(0.5, 0.5, 0.34, 0.34, mw(0.008, 0.003)) * 0.7)
            body(cv)
            return fin(cv, 'copper')
        scene.__name__ = name
        ICONS[name] = scene
        return scene
    return deco


def M(cv, m, col, gl=0.35, sh=0.2):
    """a piece of a one-colour emblem"""
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.12), 0.1, 0.9), bv=0.012, gl=gl, sh=sh, ol=0.5)


# ===================================================================================== small motifs of this batch
def bale(cv, cx, cy, s, col='#c8a878', cord='#6a4a2a'):
    """a corded bale (wool, silk, cotton) in three-quarter view"""
    m = rrect(cx - s * 0.5, cy - s * 0.32, cx + s * 0.5, cy + s * 0.32, s * 0.14)
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.18), cy - s * 0.32, cy + s * 0.32), bv=s * 0.12, gl=0.25, sh=0.35)
    cv.over(cord, lines([((cx - s * 0.18, cy - s * 0.32), (cx - s * 0.22, cy + s * 0.32)), ((cx + s * 0.2, cy - s * 0.32), (cx + s * 0.16, cy + s * 0.32)),
                         ((cx - s * 0.5, cy), (cx + s * 0.5, cy - s * 0.02))], mw(0.01, 0.004)) * m * 0.9)


def chest(cv, cx, base, s, col='#8a5a30', mark='#c8302a'):
    """a tea chest"""
    S(cv, rect(cx - s * 0.5, base - s, cx + s * 0.5, base), vgrad(lighten(col, 0.12), darken(col, 0.15), base - s, base), bv=0.008, gl=0.2, sh=0.3)
    D(cv, rect(cx - s * 0.2, base - s * 0.7, cx + s * 0.2, base - s * 0.3), mark)


def keg(cv, cx, cy, s, col='#2a2420', hoop='#c8a060'):
    """a small wooden powder keg on its side-less stand, upright"""
    m = union(ell(cx, cy, s * 0.36, s * 0.42), rect(cx - s * 0.3, cy - s * 0.42, cx + s * 0.3, cy + s * 0.42)) * band(cy - s * 0.42, cy + s * 0.42)
    S(cv, m, hgrad(lighten(col, 0.35), darken(col, 0.2), cx - s * 0.36, cx + s * 0.36), bv=s * 0.1, gl=0.4, sh=0.35)
    D(cv, union(band(cy - s * 0.30, cy - s * 0.24), band(cy + s * 0.24, cy + s * 0.30)) * m, hoop)
    cv.over(darken(col, 0.3), lines([((cx + k * s * 0.12, cy - s * 0.42), (cx + k * s * 0.13, cy + s * 0.42)) for k in (-2, -1, 0, 1, 2)], mw(0.006, 0.0025)) * m * 0.6)


def wig_head(cv, P, s, d, col='#f0ece4'):
    """an 18th-century powdered wig with side curls and a queue"""
    hx, hy = P['h']
    S(cv, union(ell(hx - d * s * 0.01, hy - s * 0.03, s * 0.08, s * 0.07) * band(-1, hy - s * 0.01), ell(hx - d * s * 0.05, hy + s * 0.01, s * 0.04, s * 0.03),
                ell(hx - d * s * 0.10, hy + s * 0.02, s * 0.025, s * 0.04)), col, bv=s * 0.03, gl=0.3, sh=0)


def hat(cv, P, s, kind, col, d=1, band_=None):
    """hats for this batch's executives: tall (c.1600 capotain) | top | wide (western) | qing (round hat with a finial)
    | chaperon (14th-c. hood with a tail) | pillbox"""
    hx, hy = P['h']
    r = s * 0.075
    if kind == 'tall':
        S(cv, union(poly([(hx - r * 0.95, hy - r * 0.55), (hx - r * 0.75, hy - r * 2.6), (hx + r * 0.75, hy - r * 2.6), (hx + r * 0.95, hy - r * 0.55)]), ell(hx, hy - r * 0.55, r * 1.8, r * 0.3)), col, bv=r * 0.3, gl=0.3, sh=0)
    elif kind == 'top':
        S(cv, union(rect(hx - r * 0.85, hy - r * 2.5, hx + r * 0.85, hy - r * 0.6), ell(hx, hy - r * 0.6, r * 1.5, r * 0.25)), col, bv=r * 0.25, gl=0.5, sh=0)
        if band_:
            D(cv, rect(hx - r * 0.85, hy - r * 1.0, hx + r * 0.85, hy - r * 0.75), band_)
    elif kind == 'wide':
        S(cv, union(ell(hx, hy - r * 0.55, r * 2.1, r * 0.35), ell(hx, hy - r * 1.0, r * 0.95, r * 0.75) * band(-1, hy - r * 0.55)), col, bv=r * 0.3, gl=0.3, sh=0)
    elif kind == 'qing':
        S(cv, union(ell(hx, hy - r * 0.6, r * 1.5, r * 0.45) * band(-1, hy - r * 0.4), rect(hx - r * 1.3, hy - r * 0.7, hx + r * 1.3, hy - r * 0.45)), col, bv=r * 0.3, gl=0.4, sh=0)
        S(cv, ell(hx, hy - r * 1.15, r * 0.3), '#c8302a', bv=r * 0.15, gl=0.6, sh=0)
        cv.over('#c8302a', ell(hx, hy - r * 0.85, r * 1.1, r * 0.25) * band(-1, hy - r * 0.85) * 0.7)
    elif kind == 'chaperon':
        S(cv, union(ell(hx - d * r * 0.2, hy - r * 0.45, r * 1.3, r * 0.85), poly([(hx - d * r * 0.8, hy - r * 0.6), (hx - d * r * 2.4, hy + r * 1.6), (hx - d * r * 1.8, hy + r * 1.8), (hx - d * r * 0.2, hy - r * 0.2)]),
                    ell(hx, hy + r * 1.1, r * 1.4, r * 0.5)), col, bv=r * 0.3, gl=0.3, sh=0)
        cv.shape(ell(hx + d * r * 0.25, hy + r * 0.1, r * 0.75, r * 0.82), SKINS[1], bevel=r * 0.3, shadow=0, outline=0.4, ow=0.004)
    elif kind == 'pillbox':
        S(cv, rrect(hx - r * 0.75, hy - r * 1.4, hx + r * 0.75, hy - r * 0.7, r * 0.2), col, bv=r * 0.2, gl=0.4, sh=0)


def gown(cv, cx, base, s, d, col, top=0.48, flare=0.17):
    """a long robe from the waist to the ankles, drawn BEFORE the figure (whose legs then carry the same colour)"""
    S(cv, poly([(cx - s * 0.10, base - s * top), (cx + s * 0.10, base - s * top), (cx + s * flare, base - s * 0.03), (cx - s * flare, base - s * 0.03)]),
      vgrad(lighten(col, 0.12), darken(col, 0.15), base - s * top, base), bv=0.012, gl=0.25, sh=0.3)


def ruff(cv, P, s, col='#f4f2ec'):
    nx, ny = P['n']
    S(cv, ell(nx, ny + s * 0.005, s * 0.085, s * 0.035), col, bv=s * 0.02, gl=0.4, sh=0)
    cv.over('#c8c4b8', lines([((nx + k * s * 0.02, ny - s * 0.02), (nx + k * s * 0.02, ny + s * 0.03)) for k in (-3, -2, -1, 0, 1, 2, 3)], mw(0.004, 0.0015)) * ell(nx, ny + s * 0.005, s * 0.085, s * 0.035) * 0.8)


def asteroid(cv, cx, cy, r, col='#8a8478', seed=3):
    rng = np.random.default_rng(seed)
    pts = [(cx + r * (0.78 + 0.3 * rng.random()) * math.cos(a), cy + r * (0.7 + 0.28 * rng.random()) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    m = blur(poly(pts), r * 0.08)
    S(cv, m, rgrad(cx - r * 0.35, cy - r * 0.35, r * 1.6, lighten(col, 0.3), darken(col, 0.45)), bv=r * 0.3, gl=0.3, sh=0.4)
    for k in range(4):
        x, y, rr = cx + r * (rng.random() - 0.5) * 1.0, cy + r * (rng.random() - 0.5) * 0.8, r * (0.08 + 0.1 * rng.random())
        D(cv, ell(x, y, rr), darken(col, 0.25), depth=-1)
    return m


def shuttle(cv, cx, cy, s, ang=10, col='#f2f2ee', tail_m=None):
    """a small winged shuttle (lifting body), nose at +x; tail_m(cv, x, y, r) paints the emblem on its fin"""
    pts = [(0.5, 0.0), (0.38, 0.07), (0.05, 0.11), (-0.30, 0.30), (-0.44, 0.30), (-0.40, 0.10), (-0.5, 0.08), (-0.5, -0.08), (-0.40, -0.10), (-0.44, -0.30), (-0.30, -0.30), (0.05, -0.11), (0.38, -0.07)]
    m = plan(cv, pts, cx, cy, s, ang, col, gl=0.7)
    D(cv, poly(tp([(0.44, 0.0), (0.32, 0.045), (0.26, 0.0), (0.32, -0.045)], cx, cy, s, ang)), '#1e2a3a', gl=0.9)
    fin_m = poly(tp([(-0.20, -0.02), (-0.46, -0.34), (-0.50, -0.34), (-0.44, -0.02)], cx, cy, s, ang))
    S(cv, fin_m, darken(col, 0.06), bv=0.006, gl=0.6, sh=0.3)
    tx, ty = tp([(-0.42, -0.22)], cx, cy, s, ang)[0]
    if tail_m:
        tail_m(cv, tx, ty, s * 0.07)
    ex, ey = tp([(-0.5, 0.0)], cx, cy, s, ang)[0]
    cv.glow(ell(ex, ey, s * 0.03), '#9ac8ff', s * 0.06, 0.9)
    return m


def cycler_ship(cv, cx, cy, s, tilt=0.35, col='#c8ccd4'):
    """a large rotating cycler: a ring of habitat modules on spokes round a hub, a long spine with a dock"""
    S(cv, line([(cx - s * 0.75, cy + s * 0.08), (cx + s * 0.75, cy - s * 0.08)], mw(0.022, 0.009)), '#8a9098', bv=0.004, gl=0.5, sh=0.3)
    for k in range(10):
        a = math.radians(k * 36 + 10)
        x, y = cx + s * 0.5 * math.cos(a), cy + s * 0.5 * tilt * math.sin(a)
        thin(cv, line([(cx, cy), (x, y)], mw(0.008, 0.003)), '#9aa0a8', sh=0.1)
    S(cv, ring(cx, cy, s * 0.5, s * 0.5 * tilt, s * 0.07), vgrad(lighten(col, 0.2), darken(col, 0.2), cy - s * 0.2, cy + s * 0.2), bv=0.01, gl=0.7, sh=0.35)
    for k in range(12):
        a = math.radians(k * 30)
        x, y = cx + s * 0.5 * math.cos(a), cy + s * 0.5 * tilt * math.sin(a)
        if math.sin(a) > -0.2:
            glowdot(cv, x, y, s * 0.012, '#ffe8a0', 0.8)
    S(cv, ell(cx, cy, s * 0.09, s * 0.07), '#e8eaee', bv=0.012, gl=0.7, sh=0.2)
    S(cv, rrect(cx + s * 0.62, cy - s * 0.12, cx + s * 0.80, cy - s * 0.04, s * 0.03), '#e8eaee', bv=0.008, gl=0.6, sh=0.2)


def loop_mark(cv, x, y, r, line_col='#f4f2ec'):
    """the cycler emblem: a looping orbit joining a blue and a red world"""
    m = union(arc(x, y, r * 1.0, r * 0.55, 0, 360, mw(0.012, 0.005) if r > 0.08 else mw(0.008, 0.003)))
    cv.over(line_col, m)
    S(cv, ell(x - r * 0.95, y, r * 0.30), '#3a7ad8', bv=r * 0.1, gl=0.6, sh=0.1)
    S(cv, ell(x + r * 0.95, y, r * 0.24), '#d0503a', bv=r * 0.1, gl=0.6, sh=0.1)


def pick(cv, x0, y0, x1, y1, col, w=0.03):
    """a miner's pick: haft from (x0, y0) to the head at (x1, y1)"""
    M(cv, line([(x0, y0), (x1, y1)], w), col)
    ux, uy = x1 - x0, y1 - y0
    L = math.hypot(ux, uy)
    px, py = -uy / L, ux / L
    M(cv, poly([(x1 + px * 0.13, y1 + py * 0.13 + 0.02), (x1 + ux / L * 0.025, y1 + uy / L * 0.025), (x1 - px * 0.13, y1 - py * 0.13 + 0.02), (x1 - ux / L * 0.02, y1 - uy / L * 0.02)]), col)


# ===================================================================================== Peruzzi Company
@corp('#1e3a8a')
def hz_corp_peruzzi(cv):
    b = '#1e3a8a'
    M(cv, rrect(0.28, 0.60, 0.72, 0.80, 0.05), b)                                           # the wool bale
    cv.over('#f4f2ea', lines([((0.40, 0.60), (0.38, 0.80)), ((0.60, 0.60), (0.58, 0.80)), ((0.28, 0.70), (0.72, 0.70))], mw(0.012, 0.005)) * 0.9)
    M(cv, rect(0.485, 0.24, 0.515, 0.58), b)                                                 # the merchant scales
    M(cv, rect(0.26, 0.27, 0.74, 0.30), b)
    M(cv, ell(0.5, 0.23, 0.035), b)
    for x in (0.31, 0.69):
        cv.over(b, lines([((x, 0.29), (x - 0.08, 0.44)), ((x, 0.29), (x + 0.08, 0.44))], mw(0.01, 0.004)))
        M(cv, ell(x, 0.45, 0.10, 0.04) * band(0.44, 1), b)


@building('medieval', 'town', tod='day')
def hz_peruzzi_counting_house(cv):
    stone = '#d8c49a'
    S(cv, rect(0.18, 0.10, 0.82, 0.90), vgrad(lighten(stone, 0.08), darken(stone, 0.12), 0.1, 0.9), bv=0.01, gl=0.2, sh=0.4)   # narrow stone front
    cv.over(darken(stone, 0.2), lines([((0.18, y), (0.82, y)) for y in np.arange(0.16, 0.9, 0.06)], mw(0.005, 0.002)) * rect(0.18, 0.10, 0.82, 0.90) * 0.5)
    S(cv, rect(0.15, 0.08, 0.85, 0.12), darken(stone, 0.1), bv=0.006, sh=0.3)                # the overhanging eave
    for x in (0.32, 0.50, 0.68):                                                              # arched upper windows
        D(cv, union(rect(x - 0.045, 0.20, x + 0.045, 0.32), ell(x, 0.20, 0.045)), '#2a2a36', depth=-1)
    arch = union(rect(0.24, 0.52, 0.76, 0.90), ell(0.5, 0.52, 0.26, 0.16))                   # the broad arched opening
    S(cv, arch, '#4a3a2a', bv=0.006, depth=-1, sh=0)
    S(cv, sub(ring(0.5, 0.52, 0.28, 0.18, 0.04), band(0.53, 2)), darken(stone, 0.05), bv=0.006, gl=0.2, sh=0.1)
    S(cv, rect(0.26, 0.70, 0.74, 0.78), '#2a3e8a', bv=0.006, gl=0.3, sh=0.25)                 # the table with its blue cloth
    D(cv, rect(0.26, 0.78, 0.74, 0.82), '#1e2e6a')
    for x in (0.34, 0.50):                                                                    # open ledgers
        S(cv, poly([(x - 0.06, 0.70), (x, 0.68), (x + 0.06, 0.70), (x + 0.06, 0.66), (x, 0.645), (x - 0.06, 0.66)]), '#f2e8d0', bv=0.004, gl=0.3, sh=0.15)
    for k, x in enumerate((0.62, 0.66, 0.70)):
        for j in range(2 + k % 2):
            S(cv, ell(x, 0.69 - j * 0.014, 0.02, 0.008), GOLD, bv=0.004, gl=0.8, sh=0.1)


@building('medieval', 'harbour', tod='day')
def hz_peruzzi_branch_house(cv):
    b = house(cv, 0.46, 0.86, 0.62, 0.60, wall='#9a9a96', roof='gable', roofc='#5a4a42', rh=0.16, windows='slits', courses='stone', door=False)
    D(cv, rect(0.40, 0.30, 0.52, 0.44), '#2a2420', depth=-1)                                  # the loading door aloft
    D(cv, rect(0.40, 0.66, 0.52, 0.86), '#3a2a1c', depth=-1)
    S(cv, rect(0.44, 0.20, 0.80, 0.235), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)                 # the hoist beam
    thin(cv, line([(0.78, 0.235), (0.78, 0.50)], mw(0.008, 0.003)), '#3a2a1a', sh=0)
    bale(cv, 0.78, 0.56, 0.16, '#a8783e')                                                     # the wool bale going up
    for x in (0.12, 0.88):
        bale(cv, x, 0.84, 0.13, '#b08448')


@unit('town', 'medieval', tod='day', ground='#b0a078')
def hz_peruzzi_factor(cv):
    gown(cv, 0.50, 0.94, 0.82, 1, '#1e2e6a')
    P = person(cv, 0.50, 0.94, 0.82, d=1, pose='hold', coat='#22346e', legs='#1e2e6a', head='none')
    hat(cv, P, 0.82, 'chaperon', '#a8281e', d=1)
    hx, hy = P['a1'][1]
    S(cv, rot(rrect(hx - 0.05, hy - 0.08, hx + 0.03, hy + 0.04, 0.008), -10, hx, hy), '#6a3a1e', bv=0.006, gl=0.3, sh=0.25)   # the account book
    D(cv, rot(rect(hx - 0.04, hy - 0.075, hx + 0.02, hy - 0.065), -10, hx, hy), '#e8dcc0')


# ===================================================================================== Levant Company
@corp('#1e5a3a')
def hz_corp_levant_company(cv):
    g = '#1e5a3a'
    M(cv, poly([(0.18, 0.64), (0.82, 0.64), (0.74, 0.74), (0.26, 0.74)]), g)                 # the hull
    M(cv, poly([(0.18, 0.64), (0.17, 0.57), (0.30, 0.59), (0.30, 0.64)]), g)                 # the high stern
    cv.over('#f4f2ea', line([(0.24, 0.68), (0.78, 0.68)], mw(0.008, 0.003)) * 0.9)
    for x, h, w in ((0.34, 0.40, 0.08), (0.50, 0.48, 0.10), (0.66, 0.42, 0.085)):
        cv.over(g, line([(x, 0.64), (x, 0.64 - h)], mw(0.014, 0.006)))
        for a, bb, f in ((0.97, 0.70, 0.72), (0.66, 0.30, 1.0)):                               # topsail and course, a gap between
            y0, y1 = 0.64 - h * a, 0.64 - h * bb
            pts = [(x - w * f, y0), (x + w * f, y0)] + [(x + w * f * (1 - 2 * k / 6.0), y1 + 0.02 * math.sin(math.pi * k / 6.0)) for k in range(7)]
            M(cv, poly(pts), g, gl=0.4, sh=0.1)
            cv.over(g, line([(x - w * f * 1.15, y0), (x + w * f * 1.15, y0)], mw(0.01, 0.004)))
    cv.over(g, line([(0.80, 0.64), (0.90, 0.56)], mw(0.012, 0.005)))
    M(cv, poly([(0.67, 0.30), (0.88, 0.56), (0.70, 0.56)]), g, gl=0.4, sh=0.1)                # the jib
    cv.over(g, lines([((0.18, 0.80), (0.32, 0.78)), ((0.38, 0.80), (0.52, 0.78)), ((0.58, 0.80), (0.72, 0.78))], mw(0.012, 0.005)) * 0.8)


@building('renaissance', 'town', tod='day')
def hz_levant_company_house(cv):
    b = house(cv, 0.50, 0.88, 0.82, 0.54, wall='#a8483a', roof='hip', roofc='#4a4a52', rh=0.12, windows='none', courses='brick', door=False)
    for r in range(2):
        for x in (0.20, 0.36, 0.64, 0.80):
            y0 = 0.40 + r * 0.22
            D(cv, rect(x - 0.045, y0, x + 0.045, y0 + 0.15), '#e8ecf0', ol=0.5)                # tall sash windows
            D(cv, union(rect(x - 0.035, y0 + 0.01, x + 0.035, y0 + 0.07), rect(x - 0.035, y0 + 0.08, x + 0.035, y0 + 0.14)), '#2a3440')
    S(cv, union(rect(0.42, 0.62, 0.58, 0.88), ell(0.50, 0.62, 0.08, 0.05)), '#e8e2d4', bv=0.01, gl=0.3, sh=0.3)   # carved stone doorway
    D(cv, union(rect(0.45, 0.65, 0.55, 0.88), ell(0.50, 0.65, 0.05, 0.03)), '#2a1e16', depth=-1)
    thin(cv, line([(0.50, b['roof_top']), (0.50, 0.12)], mw(0.008, 0.003)), '#2a2a2a', sh=0.1)   # the ship weather vane
    S(cv, poly([(0.43, 0.15), (0.57, 0.15), (0.55, 0.17), (0.45, 0.17)]), '#2a6a4a', bv=0.003, gl=0.5, sh=0)
    S(cv, poly([(0.50, 0.08), (0.50, 0.145), (0.45, 0.145)]), '#2a6a4a', bv=0.003, gl=0.5, sh=0)
    S(cv, poly([(0.505, 0.09), (0.505, 0.145), (0.55, 0.145)]), '#3a8a5a', bv=0.003, gl=0.5, sh=0)


@building('renaissance', 'desert', tod='noon')
def hz_levant_factory(cv):
    stone = '#e4d6b4'
    S(cv, rect(0.04, 0.20, 0.96, 0.86), vgrad(lighten(stone, 0.06), darken(stone, 0.12), 0.2, 0.86), bv=0.01, gl=0.2, sh=0.4)
    S(cv, rect(0.02, 0.17, 0.98, 0.21), darken(stone, 0.08), bv=0.006, sh=0.3)
    for r, (y0, y1) in enumerate(((0.26, 0.50), (0.56, 0.86))):                               # two storeys of arcades
        for x in np.arange(0.10, 0.95, 0.16):
            D(cv, union(rect(x, y0 + 0.06, x + 0.12, y1), ell(x + 0.06, y0 + 0.06, 0.06, 0.05)), '#5a6a9a', depth=-1)
        S(cv, rect(0.04, y1 - 0.004, 0.96, y1 + 0.02), darken(stone, 0.06), bv=0.004, sh=0.2)
    for x, y, c in ((0.16, 0.80, '#f2ead6'), (0.32, 0.81, '#e8d8b0'), (0.48, 0.80, '#f2ead6'), (0.64, 0.82, '#d8c8a0'), (0.80, 0.80, '#f2ead6'), (0.24, 0.73, '#e8dcc0'), (0.72, 0.74, '#e4d4a8')):
        bale(cv, x, y, 0.13, c, '#8a6a4a')
    for x in (0.16, 0.48, 0.80):
        bale(cv, x, 0.46, 0.11, '#f0e4c8', '#8a6a4a')


@unit('harbour', 'renaissance', tod='day', water='#3a6a8a')
def hz_levant_factor(cv):
    H = hull(cv, 0.02, 0.46, 0.70, 0.05, '#4a3020', bow='raked', stern='high', sheer=0.02)       # a Levant merchantman at the quay
    for x, h in ((0.12, 0.40), (0.26, 0.48), (0.38, 0.40)):
        thin(cv, line([(x, 0.66), (x, 0.66 - h)], mw(0.01, 0.004)), '#3a2a1a', sh=0.1)
        thin(cv, lines([((x - 0.06, 0.66 - h * 0.8), (x + 0.06, 0.66 - h * 0.8)), ((x - 0.07, 0.66 - h * 0.45), (x + 0.07, 0.66 - h * 0.45))], mw(0.008, 0.003)), '#3a2a1a', sh=0.1)
    bale(cv, 0.24, 0.84, 0.16, '#e8dcb8', '#8a6a4a')
    s = 0.82
    P = person(cv, 0.62, 0.96, s, d=-1, pose='hold', coat='#1a1a1e', legs='#2a2a30', head='hair', headc='#5a3a1e', belt='#3a3a40')
    ruff(cv, P, s)
    hat(cv, P, s, 'tall', '#141416', d=-1)
    hx, hy = P['a1'][1]
    sk = union(ell(hx - 0.04, hy + 0.01, 0.05, 0.03), ell(hx - 0.07, hy + 0.05, 0.03, 0.06))  # a skein of raw silk
    S(cv, sk, '#f0c850', bv=0.012, gl=0.6, sh=0.25)
    cv.over('#b08a20', lines([((hx, hy), (hx - 0.09, hy + 0.02)), ((hx - 0.05, hy), (hx - 0.08, hy + 0.10))], mw(0.005, 0.002)) * sk * 0.7)


# ===================================================================================== Canton Cohong
@corp('#2a4aa8')
def hz_corp_canton_cohong(cv):
    vase(cv, 0.5, 0.54, 0.56, col='#2a4aa8', deco='#f4f2ea', kind='baluster')
    M(cv, union(ell(0.5, 0.25, 0.08, 0.025), rect(0.47, 0.20, 0.53, 0.25), ell(0.5, 0.195, 0.025)), '#2a4aa8')   # the lid


@building('renaissance', 'town', tod='day', ground='#9a9482')
def hz_consoo_hall(cv):
    S(cv, rect(0.04, 0.80, 0.96, 0.90), '#9a9a96', bv=0.008, gl=0.2, sh=0.3)                 # the steps / platform
    S(cv, rect(0.10, 0.46, 0.90, 0.80), '#c8b490', bv=0.008, gl=0.2, sh=0.3)
    for x in np.arange(0.14, 0.90, 0.12):
        S(cv, rect(x, 0.48, x + 0.03, 0.80), '#a82a24', bv=0.004, gl=0.4, sh=0.2)
    roof = poly([(-0.02, 0.48), (0.08, 0.36), (0.20, 0.22), (0.80, 0.22), (0.92, 0.36), (1.02, 0.48), (0.86, 0.44), (0.14, 0.44)])
    S(cv, roof, vgrad('#3a6a4a', '#1e3a2a', 0.22, 0.48), bv=0.012, gl=0.4, sh=0.35)           # the sweeping tiled roof
    cv.over('#16281e', lines([((x, 0.23), (x - 0.02 * (x - 0.5) / 0.5 * 2, 0.45)) for x in np.arange(0.12, 0.9, 0.05)], mw(0.006, 0.0025)) * roof * 0.6)
    S(cv, rect(0.18, 0.20, 0.82, 0.23), '#2a4a36', bv=0.004, sh=0.1)
    for x in (0.18, 0.82):
        S(cv, poly([(x - 0.02, 0.22), (x, 0.16), (x + 0.02, 0.22)]), '#2a4a36', bv=0.003, sh=0)
    S(cv, rect(0.38, 0.52, 0.62, 0.80), '#c8282a', bv=0.01, gl=0.6, sh=0.3)                  # the red lacquered gate
    D(cv, rect(0.495, 0.52, 0.505, 0.80), '#6a1a14')
    D(cv, ells([(0.45 + (k % 2) * 0.1, 0.58 + (k // 2) * 0.06, 0.008, 0.008) for k in range(6)]), GOLD)
    for x, d in ((0.24, 1), (0.76, -1)):                                                       # the stone lions
        S(cv, union(ell(x, 0.80, 0.06, 0.05), ell(x + d * 0.02, 0.73, 0.045, 0.045), rect(x - 0.05, 0.80, x + 0.05, 0.86)), '#b8b4aa', bv=0.012, gl=0.3, sh=0.35)
        D(cv, ell(x + d * 0.035, 0.73, 0.012), '#7a766e')


@building('renaissance', 'river', tod='day', ground='#8a9a6a')
def hz_hong_warehouse(cv):
    cv.over(vgrad('#5a8a7a', '#2a5a4a', 0.80, 1.0), band(0.82, 1.05))                        # the river front
    S(cv, rect(-0.02, 0.78, 1.02, 0.83), '#8a7a62', bv=0.006, sh=0.3)
    S(cv, rect(0.06, 0.38, 0.94, 0.80), '#8a5a34', bv=0.01, gl=0.2, sh=0.35)
    cv.over('#5a3a20', lines([((x, 0.40), (x, 0.80)) for x in np.arange(0.08, 0.94, 0.04)], mw(0.005, 0.002)) * 0.5)
    S(cv, poly([(0.0, 0.40), (0.12, 0.26), (0.88, 0.26), (1.0, 0.40)]), '#3a3a3e', bv=0.012, gl=0.3, sh=0.35)
    D(cv, rect(0.22, 0.48, 0.78, 0.80), '#2a1c12', depth=-1)                                  # the wide doors, open
    for x0, x1 in ((0.10, 0.22), (0.78, 0.90)):
        S(cv, rect(x0, 0.48, x1, 0.80), '#9a6a3e', bv=0.006, gl=0.3, sh=0.25)
    for x in (0.28, 0.40, 0.52):                                                               # tea chests
        chest(cv, x, 0.80, 0.11)
    for x in (0.34, 0.46):
        chest(cv, x, 0.69, 0.10)
    for x in (0.64, 0.74):                                                                     # porcelain crates
        S(cv, rect(x - 0.05, 0.70, x + 0.05, 0.80), '#c8b080', bv=0.006, gl=0.2, sh=0.25)
        vase(cv, x, 0.66, 0.09, kind='jar')


@unit('river', 'renaissance', tod='day', ground='#9a9478')
def hz_hong_merchant(cv):
    S(cv, rect(-0.02, 0.24, 0.34, 0.80), '#c8b490', bv=0.008, gl=0.2, sh=0.3)                  # the hong's front behind him
    for x in (0.02, 0.14, 0.26):
        S(cv, rect(x, 0.30, x + 0.04, 0.80), '#a82a24', bv=0.004, gl=0.4, sh=0.2)
    S(cv, poly([(-0.06, 0.32), (0.04, 0.18), (0.40, 0.18), (0.44, 0.30)]), '#2a4a36', bv=0.01, gl=0.4, sh=0.3)
    S(cv, poly([(0.74, 0.62), (0.98, 0.62), (0.96, 0.66), (0.76, 0.66)]), '#5a3a22', bv=0.004, sh=0.1)   # a junk far off on the river
    S(cv, poly([(0.80, 0.62), (0.82, 0.44), (0.90, 0.46), (0.90, 0.62)]), '#a87a4a', bv=0.004, sh=0.1)
    s = 0.82
    gown(cv, 0.56, 0.94, s, -1, '#1e2a4a', top=0.62, flare=0.18)
    P = person(cv, 0.56, 0.94, s, d=-1, pose='hold', coat='#22305a', legs='#1e2a4a', head='hair', headc='#1a1410')
    hat(cv, P, s, 'qing', '#1a1a1e', d=-1)
    nx, ny = P['n']
    cv.over('#7a3a2a', arc(nx, ny + 0.06, 0.07, 0.10, 20, 160, mw(0.012, 0.005)))           # the court necklace
    glowdot(cv, nx, ny + 0.16, 0.01, '#d84a3a', 0.6)
    hx, hy = P['a1'][1]
    vase(cv, hx - 0.03, hy - 0.03, 0.09, kind='bowl')                                          # the porcelain cup


# ===================================================================================== Regie des Poudres
@corp('#2a2420', field='#5a2a10')
def hz_corp_regie_des_poudres(cv):
    keg(cv, 0.5, 0.64, 0.38, '#2a2420', '#e07a20')
    fl = union(*[ell(0.5 + dx, 0.36 + dy, r, r * 1.5) for dx, dy, r in ((0.0, 0.0, 0.07), (-0.04, 0.03, 0.05), (0.04, 0.03, 0.05))], poly([(0.44, 0.36), (0.5, 0.18), (0.56, 0.36)]))
    S(cv, fl, vgrad('#ffd060', '#e8601a', 0.18, 0.46), bv=0.02, gl=0.4, sh=0.2)
    S(cv, union(ell(0.5, 0.38, 0.03, 0.05), poly([(0.48, 0.38), (0.5, 0.28), (0.52, 0.38)])), '#fff4c0', bv=0.01, gl=0.3, sh=0)


@building('renaissance', 'interior')
def hz_arsenal_laboratory(cv):
    for x in (0.22, 0.56):                                                                     # tall windows
        S(cv, rect(x, 0.06, x + 0.22, 0.54), '#5a4a3a', bv=0.006, sh=0.2)
        cv.over(vgrad('#e8f0f4', '#a8c0d0', 0.08, 0.52), rect(x + 0.015, 0.08, x + 0.205, 0.52))
        cv.over('#5a4a3a', lines([((x + 0.11, 0.08), (x + 0.11, 0.52)), ((x, 0.30), (x + 0.22, 0.30))], mw(0.008, 0.003)))
    S(cv, rect(0.02, 0.64, 0.98, 0.70), '#6a4a2a', bv=0.008, gl=0.3, sh=0.35)                 # the bench
    for x, c in ((0.16, '#b8e0d0'), (0.34, '#e8d0a0')):                                         # glass retorts
        S(cv, union(ell(x, 0.58, 0.06), line([(x + 0.03, 0.55), (x + 0.12, 0.48)], mw(0.016, 0.006))), c, bv=0.02, gl=0.9, sh=0.2, ol=0.45)
    X.scales(cv, 0.56, 0.54, 0.18, BRASS)                                                       # the balance
    S(cv, union(rect(0.74, 0.44, 0.88, 0.64), ell(0.81, 0.44, 0.07, 0.03)), '#c89a4a', bv=0.012, gl=0.7, sh=0.3)   # small brass furnace
    D(cv, rect(0.78, 0.54, 0.84, 0.60), '#ff9a3a')
    cv.glow(rect(0.78, 0.54, 0.84, 0.60), '#ffb060', 0.03, 0.7)
    for x in (0.12, 0.30, 0.86):                                                                # powder barrels in the corner
        keg(cv, x, 0.84, 0.20, '#7a5230', '#3a3a3a')


@building('renaissance', 'workshop')
def hz_saltpetre_refinery(cv):
    S(cv, rect(-0.02, 0.0, 1.02, 0.66), '#9a4a34', bv=0.004, sh=0)
    cv.over('#6a2a1a', lines([((-0.1, y), (1.1, y)) for y in np.arange(0.04, 0.66, 0.05)], mw(0.005, 0.002)) * 0.5)
    for x, w in ((0.26, 0.20), (0.70, 0.22)):                                                   # the big copper vats, steaming
        S(cv, union(rect(x - w, 0.36, x + w, 0.64), ell(x, 0.64, w, 0.04), ell(x, 0.36, w, 0.04)), hgrad('#e8a060', '#8a4a24', x - w, x + w), bv=0.02, gl=0.8, sh=0.35)
        D(cv, ell(x, 0.36, w * 0.9, 0.032), '#f2f0e8')
        D(cv, union(band(0.44, 0.46), band(0.56, 0.58)) * rect(x - w, 0, x + w, 1), '#6a3a1a')
        for k in range(3):
            K.puff(cv, x - w * 0.4 + k * w * 0.4, 0.30, 0.07, 3, col='#f4f2ee', drift=(0.01, -0.05), a=0.6)
    for k, x in enumerate((0.18, 0.50, 0.82)):                                                  # crystals drying on trays
        S(cv, poly([(x - 0.15, 0.80), (x + 0.15, 0.80), (x + 0.17, 0.86), (x - 0.17, 0.86)]), '#8a6a42', bv=0.006, gl=0.2, sh=0.3)
        S(cv, union(*[ell(x - 0.11 + j * 0.044, 0.79 - 0.008 * (j % 2), 0.028, 0.018) for j in range(6)]), '#f8f8f6', bv=0.008, gl=0.9, sh=0.1)


@unit('town', 'renaissance', tod='day', ground='#a89a7a')
def hz_commissioner_of_powders(cv):
    s = 0.82
    P = person(cv, 0.46, 0.94, s, d=1, pose='hold', coat='#1e2a5a', legs='#f0ece0', head='none', belt=None)
    wig_head(cv, P, s, 1)
    nx, ny = P['n']
    D(cv, ells([(nx + 0.012, ny + s * (0.06 + 0.05 * k), 0.006, 0.006) for k in range(4)]), GOLD)
    D(cv, ell(nx + 0.01, ny + 0.02, 0.025, 0.02), '#f4f2ec')
    hx, hy = P['a1'][1]
    S(cv, rrect(hx - 0.01, hy - 0.10, hx + 0.03, hy + 0.0, 0.01), '#f2ead6', bv=0.006, gl=0.3, sh=0.25)   # the sealed commission
    S(cv, ell(hx + 0.01, hy + 0.01, 0.018), '#b02a24', bv=0.004, gl=0.5, sh=0.1)
    hx2, hy2 = P['a2'][1]
    S(cv, union(rect(hx2 - 0.03, hy2 - 0.04, hx2 + 0.03, hy2 + 0.02), rect(hx2 - 0.02, hy2 - 0.055, hx2 + 0.02, hy2 - 0.04)), '#c8dce0', bv=0.008, gl=0.9, sh=0.2, ol=0.45)   # the sample jar
    D(cv, rect(hx2 - 0.025, hy2 - 0.01, hx2 + 0.025, hy2 + 0.015), '#3a3a3a')


# ===================================================================================== Russell, Majors and Waddell (the Pony Express)
@corp('#7a4a22')
def hz_corp_pony_express(cv):
    br = '#7a4a22'
    A = horse(cv, 0.47, 0.76, 0.40, d=1, col=br, mane=darken(br, 0.35), legs='gallop', head='fwd', tail='flow', outline=0.5)
    sx, sy = A['back']
    lean = dict(h=(0.30, 0.66), n=(0.22, 0.60), p=(0.0, 0.44), l1=[(0.12, 0.30), (0.06, 0.10)], a1=[(0.30, 0.48), (0.42, 0.44)], a2=[(0.26, 0.50), (0.38, 0.46)])
    person(cv, sx + 0.01, sy + 0.30 * 0.44 + 0.02, 0.30, d=1, pose=lean, coat='#4a2a12', legs='#3a200e', skin='#b8865a', head='hair', headc='#2a1a0a', wang=0)


@building('industrial', 'town', tod='day')
def hz_patee_house(cv):
    b = house(cv, 0.42, 0.88, 0.70, 0.66, wall='#a8483a', roof='flat', windows='none', courses='brick', door=False)
    S(cv, poly([(0.77, 0.22), (0.98, 0.26), (0.98, 0.88), (0.77, 0.88)]), '#8a3a2e', bv=0.008, gl=0.2, sh=0.3)   # the corner's other face
    for r in range(4):
        for x in (0.16, 0.30, 0.44, 0.58, 0.70):
            D(cv, rect(x - 0.03, 0.30 + r * 0.14, x + 0.03, 0.40 + r * 0.14), '#2a2a36', ol=0.4)
            D(cv, rect(x - 0.04, 0.29 + r * 0.14, x + 0.04, 0.305 + r * 0.14), '#f0ece0')
        for x in (0.84, 0.92):
            D(cv, poly([(x - 0.02, 0.30 + r * 0.14), (x + 0.02, 0.305 + r * 0.14), (x + 0.02, 0.405 + r * 0.14), (x - 0.02, 0.40 + r * 0.14)]), '#2a2a36', ol=0.3)
    S(cv, rect(0.04, 0.20, 0.80, 0.23), '#f0ece0', bv=0.006, gl=0.3, sh=0.3)                  # white cornice
    thin(cv, lines([((0.02, 0.84), (0.40, 0.84)), ((0.06, 0.84), (0.06, 0.92)), ((0.36, 0.84), (0.36, 0.92))], mw(0.012, 0.005)), '#5a3a1e', sh=0.2)   # the hitching rail
    A = horse(cv, 0.22, 0.97, 0.26, d=-1, col='#7a4a26', legs='stand', head='high')
    sx, sy = A['back']
    S(cv, rrect(sx - 0.05, sy - 0.02, sx + 0.05, sy + 0.03, 0.01), '#4a2a14', bv=0.006, gl=0.4, sh=0.1)


@building('industrial', 'steppe', tod='day', ground='#c8b070', clouds=0.3)
def hz_express_relay_station(cv):
    cab = rect(0.06, 0.52, 0.56, 0.80)
    S(cv, cab, '#7a5030', bv=0.01, gl=0.2, sh=0.35)                                           # the low log cabin
    cv.over('#4a2e18', lines([((0.06, y), (0.56, y)) for y in np.arange(0.55, 0.80, 0.035)], mw(0.008, 0.003)) * cab * 0.8)
    S(cv, poly([(0.02, 0.53), (0.31, 0.38), (0.60, 0.53)]), '#6a5a42', bv=0.01, gl=0.2, sh=0.35)
    D(cv, rect(0.26, 0.62, 0.36, 0.80), '#2a1c12', depth=-1)
    chimney(cv, 0.46, 0.44, 0.08, 0.04, col='#8a7a6a', smoke=True)
    thin(cv, lines([((0.60, y), (1.02, y)) for y in (0.66, 0.72)] + [((x, 0.62), (x, 0.82)) for x in (0.62, 0.76, 0.90)], mw(0.012, 0.005)), '#8a6a42', sh=0.25)   # the rail corral
    A = horse(cv, 0.76, 0.92, 0.26, d=-1, col='#8a5a30', legs='stand', head='high')
    sx, sy = A['back']
    S(cv, rrect(sx - 0.05, sy - 0.02, sx + 0.05, sy + 0.03, 0.01), '#4a2a14', bv=0.006, gl=0.4, sh=0.1)
    D(cv, rect(sx - 0.06, sy + 0.0, sx + 0.06, sy + 0.05), '#a8281e')


@unit('steppe', 'industrial', tod='day', ground='#c8a868', clouds=0.2)
def hz_pony_express_rider(cv):
    puffs(cv, [(0.12, 0.88, 0.06), (0.04, 0.84, 0.07)], '#e0cc9c', a=0.7)
    A = horse(cv, 0.50, 0.93, 0.50, d=1, col='#7a4a26', legs='gallop', head='fwd', tail='flow')
    sx, sy = A['back']
    S(cv, rrect(sx - 0.09, sy - 0.03, sx + 0.07, sy + 0.08, 0.015), '#5a3216', bv=0.008, gl=0.4, sh=0.2)   # the mail pouch over the saddle
    D(cv, rect(sx - 0.07, sy + 0.0, sx - 0.03, sy + 0.06), '#3a2210')
    lean = dict(h=(0.14, 0.86), n=(0.10, 0.76), p=(0.0, 0.44), l1=[(0.12, 0.30), (0.06, 0.06)], a1=[(0.22, 0.58), (0.32, 0.54)], a2=[(0.18, 0.60), (0.28, 0.56)])
    P = person(cv, sx + 0.01, sy + 0.40 * 0.44 + 0.02, 0.40, d=1, pose=lean, coat='#b02e24', legs='#5a4a3a', head='hair', headc='#4a3220', wang=0)
    hat(cv, P, 0.40, 'wide', '#8a6a42', d=1)


# ===================================================================================== Atlantic Telegraph Company
@corp('#8a1a1a')
def hz_corp_atlantic_telegraph(cv):
    r_ = '#8a1a1a'
    wave = [(x, 0.64 + 0.035 * math.sin((x - 0.2) * 28)) for x in np.linspace(0.14, 0.86, 40)]
    cv.over(r_, line(wave, mw(0.022, 0.009)))
    cv.over(r_, line([(x, y + 0.08) for x, y in wave[6:-6]], mw(0.014, 0.006)) * 0.7)
    for k in range(3):                                                                         # the coil of cable
        M(cv, ring(0.40 + k * 0.03, 0.44 - k * 0.0, 0.14, 0.08, 0.03), r_)
    M(cv, line(bez((0.52, 0.48), (0.62, 0.60), (0.80, 0.66), 10), 0.03), r_)
    M(cv, poly([(0.70, 0.18), (0.62, 0.32), (0.68, 0.32), (0.62, 0.44), (0.76, 0.28), (0.70, 0.28), (0.76, 0.18)]), '#c8302a')   # small lightning stroke


@building('industrial', 'coast', tod='day', water='#6a7a86', ground='#5a9a4a', clouds=0.5)
def hz_valentia_cable_station(cv):
    hull(cv, 0.62, 0.92, 0.60, 0.025, '#2a2a30', bow='raked', grad=False)                 # a steamship on the grey sea
    thin(cv, lines([((0.70, 0.575), (0.70, 0.50)), ((0.84, 0.575), (0.84, 0.50))], mw(0.007, 0.003)), '#3a3a3a', sh=0)
    S(cv, rect(0.75, 0.53, 0.78, 0.575), '#2a2a2a', bv=0.002, sh=0)
    S(cv, poly([(XMIN, 0.70), (0.3, 0.64), (0.7, 0.66), (XMAX, 0.72), (XMAX, 1.1), (XMIN, 1.1)]), vgrad('#6aaa4a', '#3a7a2a', 0.64, 1.0), bv=0.01, gl=0.15, sh=0.3)
    house(cv, 0.42, 0.80, 0.70, 0.16, wall='#f4f2ec', roof='gable', roofc='#4a4e56', rh=0.08, windows='rows', door=True)   # the long whitewashed station
    trench = [(0.98, 0.98), (0.78, 0.90), (0.56, 0.82)]
    S(cv, line(trench, mw(0.03, 0.012)), '#5a4a3a', bv=0.004, depth=-1, sh=0)                  # the cable trench to its door
    cv.over('#2a2a2a', line(trench, mw(0.01, 0.004)) * 0.8)


@building('industrial', 'interior')
def hz_cable_telegram_office(cv):
    S(cv, rect(0.20, 0.08, 0.80, 0.42), '#e8dcbc', bv=0.006, gl=0.2, sh=0.3)                  # the Atlantic map on the wall
    cv.over('#8ab0c8', rect(0.22, 0.10, 0.78, 0.40) * 0.85)
    S(cv, poly([(0.22, 0.12), (0.34, 0.14), (0.36, 0.26), (0.30, 0.38), (0.22, 0.38)]), '#c8b080', bv=0.004, gl=0.1, sh=0, ol=0.3)
    S(cv, poly([(0.66, 0.12), (0.78, 0.12), (0.78, 0.36), (0.70, 0.30), (0.68, 0.20)]), '#c8b080', bv=0.004, gl=0.1, sh=0, ol=0.3)
    cv.over('#8a1a1a', line(bez((0.36, 0.20), (0.52, 0.14), (0.68, 0.18), 12), mw(0.01, 0.004)) * 0.9)
    S(cv, rect(-0.02, 0.62, 1.02, 0.70), '#5a3a1e', bv=0.008, gl=0.3, sh=0.35)                # the counter
    S(cv, rect(-0.02, 0.70, 1.02, 1.02), '#4a2e16', bv=0.006, sh=0.2)
    for x in (0.12, 0.26):                                                                     # brass sounders
        S(cv, rect(x - 0.05, 0.58, x + 0.05, 0.62), '#6a4a2a', bv=0.004, sh=0.2)
        S(cv, union(rect(x - 0.03, 0.52, x - 0.01, 0.58), rect(x + 0.01, 0.52, x + 0.03, 0.58), rect(x - 0.04, 0.505, x + 0.045, 0.52)), BRASS, bv=0.006, gl=0.8, sh=0.2)
    P = person(cv, 0.66, 0.98, 0.62, d=-1, pose='hold', coat='#2a2a30', legs='#2a2a30', head='hair', headc='#4a3220')
    D(cv, rect(P['n'][0] - 0.012, P['n'][1] + 0.02, P['n'][0] + 0.012, P['n'][1] + 0.12), '#f2f0e8')
    S(cv, poly([(0.38, 0.60), (0.56, 0.60), (0.58, 0.63), (0.36, 0.63)]), '#f4f0e4', bv=0.004, gl=0.3, sh=0.2)   # the telegram form
    thin(cv, line([(0.50, 0.60), (0.53, 0.55)], mw(0.008, 0.003)), '#2a2a2a', sh=0)


@unit('town', 'industrial', tod='day', ground='#9a9488')
def hz_telegraph_company_agent(cv):
    for x in (0.10, 0.86):                                                                      # telegraph poles and wires
        thin(cv, union(line([(x, 0.74), (x, 0.16)], mw(0.016, 0.006)), line([(x - 0.06, 0.20), (x + 0.06, 0.20)], mw(0.012, 0.005))), '#6a4a2a', sh=0.2)
    cv.over('#2a2a2a', lines([((0.04, 0.20), (0.50, 0.24)), ((0.50, 0.24), (0.92, 0.20)), ((0.04, 0.21), (0.92, 0.215))], mw(0.006, 0.0025)) * 0.8)
    s = 0.82
    gown(cv, 0.48, 0.94, s, 1, '#1a1a1e', top=0.50, flare=0.14)                                # frock-coat skirts
    P = person(cv, 0.48, 0.94, s, d=1, pose='hold', coat='#1e1e22', legs='#3a3a40', head='hair', headc='#4a3a2a')
    hat(cv, P, s, 'top', '#121214', d=1)
    D(cv, rect(P['n'][0] - 0.012, P['n'][1] + 0.02, P['n'][0] + 0.012, P['n'][1] + 0.12), '#f2f0e8')
    hx, hy = P['a1'][1]
    for k in range(3):                                                                         # a short coil of cable
        S(cv, ring(hx + 0.07 + k * 0.014, hy + 0.02, 0.08, 0.06, 0.02), '#c8783a', bv=0.006, gl=0.7, sh=0.2)
    D(cv, ell(hx + 0.12, hy + 0.02, 0.018), '#2a2a2a')


# ===================================================================================== Geostationary Relay Company
@corp('#1a7a7a')
def hz_corp_geostationary_relay(cv):
    t = '#1a7a7a'
    M(cv, sub(ell(0.5, 1.10, 0.48, 0.38), ell(0.5, 1.13, 0.44, 0.34)) * band(-1, 0.86) * ell(0.5, 0.5, 0.39), t)   # the arc of the Earth
    for k in (-1, 1):                                                                           # two solar wings
        M(cv, rect(min(0.5 + k * 0.08, 0.5 + k * 0.30), 0.37, max(0.5 + k * 0.08, 0.5 + k * 0.30), 0.45), t)
        cv.over('#f4f2ea', lines([((0.5 + k * (0.08 + 0.055 * j), 0.37), (0.5 + k * (0.08 + 0.055 * j), 0.45)) for j in range(1, 4)], mw(0.008, 0.003)) * 0.9)
    M(cv, rrect(0.43, 0.33, 0.57, 0.49, 0.02), t)
    M(cv, ell(0.5, 0.29, 0.06, 0.03) * band(-1, 0.30), t)
    cv.over(t, lines([((0.5, 0.49), (0.5, 0.60))], mw(0.01, 0.004)))


@building('information', 'country', tod='dusk', ground='#5a7a5a')
def hz_hq_geostationary_relay(cv):
    glowdot(cv, 0.80, 0.14, 0.02, '#ffffff', 1.0)
    S(cv, rect(0.04, 0.60, 0.62, 0.84), '#e8eaec', bv=0.01, gl=0.3, sh=0.35)                 # the modern low office
    S(cv, rect(0.02, 0.57, 0.64, 0.61), '#1a6a6a', bv=0.006, gl=0.4, sh=0.3)
    D(cv, rect(0.06, 0.65, 0.60, 0.74), '#ffd890', gl=0.6)
    cv.over('#1a6a6a', lines([((x, 0.65), (x, 0.74)) for x in np.arange(0.10, 0.6, 0.06)], mw(0.008, 0.003)))
    K.dish(cv, 0.80, 0.84, 0.44, ang=-30)


@building('information', 'meadow', tod='day', clouds=0.3)
def hz_satellite_earth_station(cv):
    S(cv, poly([(0.38, 0.88), (0.44, 0.62), (0.56, 0.62), (0.62, 0.88)]), '#b8b4aa', bv=0.012, gl=0.2, sh=0.35)   # the concrete mount
    cx, cy = 0.50, 0.40
    dish_m = rot(ell(cx, cy, 0.40, 0.16), 28, cx, cy)
    S(cv, dish_m, rgrad(cx - 0.12, cy - 0.04, 0.5, '#ffffff', '#b8c0c8'), bv=0.03, gl=0.6, sh=0.4)   # the big white dish, aimed at the sky
    D(cv, rot(ell(cx + 0.01, cy - 0.01, 0.33, 0.11), 28, cx, cy), '#dfe4ea')
    thin(cv, lines([((cx - 0.12, cy + 0.02), (cx + 0.10, cy - 0.20)), ((cx + 0.12, cy + 0.10), (cx + 0.10, cy - 0.20))], mw(0.01, 0.004)), '#9aa0a8', sh=0.2)
    S(cv, ell(cx + 0.10, cy - 0.21, 0.025), '#e8eaee', bv=0.006, gl=0.5, sh=0.1)
    S(cv, rect(0.46, 0.50, 0.54, 0.64), '#c8ccd2', bv=0.006, gl=0.4, sh=0.25)


@unit('meadow', 'atomic', tod='day', clouds=0.2)
def hz_relay_company_agent(cv):
    K.dish(cv, 0.80, 0.78, 0.40, ang=-35)
    cv.over('#3a8a8a', band(-1, 0.4) * 0.2)
    s = 0.80
    P = person(cv, 0.42, 0.94, s, d=1, pose='hold', coat='#727278', legs='#d8b090', head='hair', headc='#5a3a22')
    px, py = P['p']
    S(cv, poly([(px - s * 0.10, py - s * 0.04), (px + s * 0.10, py - s * 0.04), (px + s * 0.13, py + s * 0.22), (px - s * 0.13, py + s * 0.22)]), '#68686e', bv=0.01, gl=0.3, sh=0.25)   # knee-length skirt
    hx, hy = P['h']
    S(cv, ell(hx - 0.01, hy - 0.035, 0.07, 0.05) * band(-1, hy + 0.0), '#5a3a22', bv=0.02, gl=0.3, sh=0)   # a 1960s bob
    ax, ay = P['a1'][1]
    S(cv, rot(rrect(ax - 0.02, ay - 0.10, ax + 0.03, ay + 0.06, 0.02), -25, ax, ay), '#e8ecf0', bv=0.01, gl=0.4, sh=0.25)   # rolled drawing
    D(cv, rot(ell(ax + 0.005, ay - 0.10, 0.025, 0.015), -25, ax, ay), '#5a8ac8')
    cv.shape(ell(ax, ay, s * 0.04), SKINS[1], bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)


# ===================================================================================== Asteroid Prospecting Company
@corp('#c8ccd4', field='#0e1a3a', badge='#1e2e5a', rim='#c8ccd4')
def hz_corp_asteroid_prospecting(cv):
    asteroid(cv, 0.48, 0.54, 0.24, '#a8acb4', seed=7)
    pick(cv, 0.28, 0.80, 0.68, 0.26, '#e8ecf2', w=0.032)


@building('nanotech', 'interior')
def hz_hq_asteroid_prospecting(cv):
    cv.fill(vgrad('#2a3a64', '#121a30', 0.0, 1.0))
    S(cv, rect(0.04, 0.06, 0.96, 0.62), '#14285a', bv=0.006, sh=0.3)                          # the map wall
    cv.add('#3a6ad0', blur(rect(0.04, 0.06, 0.96, 0.62), 0.04) * 0.3)
    cv.glow(ell(0.50, 0.34, 0.03), '#ffd060', 0.06, 1.0)
    glowdot(cv, 0.50, 0.34, 0.024, '#fff0a0', 1.0)
    for r, ry in ((0.12, 0.07), (0.22, 0.12), (0.40, 0.22)):
        cv.add('#ffb040', ring(0.50, 0.34, r, ry, mw(0.009, 0.0035)) * 0.9)
    rng = cv.rng
    for _ in range(30):                                                                        # the belt
        a = rng.random() * 2 * math.pi
        rr = 0.29 + 0.05 * rng.random()
        cv.add('#ffd080', ell(0.50 + rr * math.cos(a), 0.34 + rr * 0.55 * math.sin(a), 0.007))
    cv.add('#a8c8ff', blur(ell(0.50, 0.80, 0.30, 0.10), 0.04) * 0.3)
    S(cv, rect(0.36, 0.78, 0.64, 0.98), '#4a5470', bv=0.01, gl=0.3, sh=0.35)                  # the pedestal and the sample capsule
    S(cv, union(ell(0.50, 0.70, 0.10, 0.08), rect(0.42, 0.70, 0.58, 0.78)), hgrad('#f8f8fa', '#8a929c', 0.40, 0.60), bv=0.03, gl=0.9, sh=0.3)
    D(cv, rect(0.42, 0.72, 0.58, 0.74), '#e8a030')


@building('nanotech', 'lab')
def hz_asteroid_assay_office(cv):
    screen(cv, 0.40, 0.08, 0.94, 0.50, '#0a1e14')                                              # the spectrometer screen
    pts = [(0.44 + 0.48 * t, 0.42 - 0.26 * abs(math.sin(t * 9)) * math.exp(-((t - 0.5) ** 2) * 4) - 0.02 * math.sin(t * 40)) for t in np.linspace(0, 1, 60)]
    cv.glow(line(pts, 0.004), '#3aff8a', 0.02, 0.7)
    cv.over('#aaffcc', line(pts, mw(0.008, 0.003)))
    glove = '#6a9ad0'
    S(cv, union(rrect(0.04, 0.72, 0.46, 1.02, 0.06), ell(0.22, 0.70, 0.17, 0.08)), glove, bv=0.03, gl=0.5, sh=0.35)   # the gloved hand
    S(cv, rrect(0.02, 0.86, 0.48, 1.02, 0.02), '#e8e8e4', bv=0.01, gl=0.3, sh=0.2)            # the sleeve cuff
    for k in range(3):
        S(cv, rrect(0.30 + k * 0.065, 0.60 + k * 0.012, 0.35 + k * 0.065, 0.76, 0.025), lighten(glove, 0.06), bv=0.02, gl=0.5, sh=0.2)
    asteroid(cv, 0.28, 0.54, 0.18, '#4a4a50', seed=11)                                          # the cut sample
    face = ell(0.31, 0.54, 0.13, 0.11)
    S(cv, face, '#34343a', bv=0.004, gl=0.5, sh=0, ol=0.5)
    rng = cv.rng
    for _ in range(14):
        x, y = 0.31 + 0.2 * (rng.random() - 0.5), 0.54 + 0.16 * (rng.random() - 0.5)
        S(cv, regpoly(x, y, 0.011 + 0.008 * rng.random(), 5, rng.random()) * face, '#f8f0d0', bv=0.003, gl=0.9, sh=0, ol=0.3)
    S(cv, ell(0.12, 0.62, 0.06, 0.09), lighten(glove, 0.04), bv=0.02, gl=0.5, sh=0.2)          # the thumb


@unit('space', 'nanotech')
def hz_asteroid_prospector(cv):
    asteroid(cv, 0.30, 0.34, 0.30, '#8a847a', seed=5)

    def emb(cv, x, y, r):
        S(cv, ell(x, y, r), '#c8ccd4', bv=r * 0.3, gl=0.8, sh=0)
        D(cv, ell(x - r * 0.2, y - r * 0.1, r * 0.4), '#7a828c')
    shuttle(cv, 0.58, 0.66, 0.66, ang=12, col='#f2f2ee', tail_m=emb)


# ===================================================================================== Cycler Lines
@corp('#f4f2ea', field='#2a1a4a', badge='#3a2466', rim='#c8b8e8')
def hz_corp_cycler_lines(cv):
    loop_mark(cv, 0.5, 0.5, 0.24)


@building('stellar', 'space')
def hz_hq_cycler_lines(cv):
    K.planet(cv, 0.84, 0.84, 0.34, 'mars')
    cycler_ship(cv, 0.42, 0.40, 0.66, tilt=0.38)
    shuttle(cv, 0.74, 0.62, 0.16, ang=40, col='#e8e8e4')
    trail(cv, [(0.70, 0.66), (0.66, 0.74)], 0.01, 0.004, '#9ac8ff', 0.6, 0.006)


@building('stellar', 'interior')
def hz_cycler_booking_office(cv):
    cv.fill(vgrad('#4a3a6e', '#1e1430', 0.0, 1.0))
    S(cv, rect(0.04, 0.06, 0.96, 0.44), '#14101e', bv=0.008, gl=0.3, sh=0.3)                  # the departure board
    for r in range(3):
        y = 0.12 + r * 0.11
        cv.over('#ffb030', arc(0.18, y + 0.03, 0.08, 0.035, 0, 360, mw(0.008, 0.003)) * 0.9)
        glowdot(cv, 0.11, y + 0.03, 0.008, '#5a9aff', 0.9)
        glowdot(cv, 0.25, y + 0.03, 0.008, '#ff6a4a', 0.9)
        for k in range(4 - r % 2):                                                              # countdown bars (no digits)
            cv.over('#ffb030', rect(0.34 + k * 0.08, y, 0.40 + k * 0.08, y + 0.06) * 0.85)
        cv.over('#ffb030', rect(0.74, y + 0.02, 0.74 + 0.18 * (1 - r * 0.3), y + 0.04) * 0.9)
    S(cv, union(rect(0.30, 0.52, 0.70, 0.80), ell(0.50, 0.52, 0.20, 0.06)), '#0a0a1a', bv=0.01, gl=0.3, sh=0.3)   # the window on a planet
    K.planet(cv, 0.50, 0.78, 0.22, 'earth')
    cv.over('#0a0a1a', sub(rect(0.2, 0.44, 0.8, 0.86), union(rect(0.32, 0.54, 0.68, 0.80), ell(0.50, 0.54, 0.18, 0.05))))
    S(cv, sub(union(rect(0.29, 0.51, 0.71, 0.81), ell(0.50, 0.51, 0.21, 0.065)), union(rect(0.32, 0.54, 0.68, 0.80), ell(0.50, 0.54, 0.18, 0.05))), '#8a7ab0', bv=0.006, gl=0.5, sh=0.1)
    S(cv, rect(-0.02, 0.86, 1.02, 1.02), '#2a2040', bv=0.006, sh=0.2)
    for x in (0.12, 0.88):                                                                       # waiting benches
        S(cv, rrect(x - 0.10, 0.80, x + 0.10, 0.86, 0.02), '#7a5aa8', bv=0.008, gl=0.5, sh=0.3)


@unit('space', 'stellar')
def hz_cycler_lines_agent(cv):
    cycler_ship(cv, 0.40, 0.28, 0.60, tilt=0.30)

    def emb(cv, x, y, r):
        S(cv, ell(x, y, r * 1.1), '#3a2466', bv=r * 0.2, gl=0.5, sh=0)
        cv.over('#f4f2ea', ring(x, y, r * 0.8, r * 0.45, mw(0.008, 0.003)))
    shuttle(cv, 0.56, 0.68, 0.64, ang=-8, col='#f2f2ee', tail_m=emb)


if __name__ == '__main__':
    run('icons_r11_jc', ICONS, 'r11_jc')
