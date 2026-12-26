"""Round 14 "Cavalcade" - batch JF (the Fleece: wool and the wool trade): 5 technology icons, 10 building icons,
2 World Wonders and the capstone National Wonder (icon 64 + splash 720 x 480 from ONE scene each), of
content/r14/staging/JF/_work/art_JF.tsv. Painter r14-art-t2, 2026-12-06.

    python icons_r14_jf.py [ids] --procs 4                                                         -> out/r14_jf/icon
    $env:PAINT_MODE='splash'; python icons_r14_jf.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jf/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, dog                              # noqa: F401
from icons_r8_threads_c import sheep_side                           # noqa: F401
from icons_r7_tf import ram_side                                    # noqa: F401
from icons_r11_wm import figure, smoke, tex                         # noqa: F401
from icons_r8_units_a import bez3                                   # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
WOOL = '#f2ecdc'
HONEY = '#d8b47a'


# ===================================================================================== helpers
def grid_m(dy, dx=None, w=None, stagger=True):
    """Course lines (every dy) and staggered joints (every dx) over the whole canvas, as a mask."""
    w = w or mw(0.005, 0.0022)
    h = (np.abs(((YN / dy) % 1.0) - 0.5) > 0.5 - w / dy / 2).astype(float)
    if not dx:
        return h
    row = np.floor(YN / dy)
    xx = XN + ((row % 2) * dx / 2 if stagger else 0)
    v = (np.abs(((xx / dx) % 1.0) - 0.5) > 0.5 - w / dx / 2).astype(float)
    return np.clip(h + v, 0, 1)


def mini_sheep(cv, x, y, s, d=1, wool=WOOL, face='#2a2420'):
    """A small sheep for flocks: woolly body, dark head and legs (s = body length)."""
    thin(cv, lines([((x + k * s * 0.3, y), (x + k * s * 0.3, y + s * 0.38)) for k in (-1, 1)], max(s * 0.10, mw(0.008, 0.002))), face, sh=0.1, ol=0.3)
    S(cv, ell(x, y, s * 0.5, s * 0.32), wool, bv=s * 0.15, gl=0.25, sh=0.25, ol=0.5)
    S(cv, ell(x + d * s * 0.52, y - s * 0.08, s * 0.16, s * 0.12), face, bv=s * 0.05, gl=0.3, sh=0, ol=0.4)


def flock(cv, path, n, s0, s1, seed=3, jitter=0.03):
    """Sheep strewn along a polyline path from far (s0, first point) to near (s1, last point), drawn far to near."""
    rng = np.random.default_rng(seed)
    pts = []
    for i in range(n):
        t = i / max(1, n - 1)
        seg = min(int(t * (len(path) - 1)), len(path) - 2)
        u = t * (len(path) - 1) - seg
        x = path[seg][0] + (path[seg + 1][0] - path[seg][0]) * u
        y = path[seg][1] + (path[seg + 1][1] - path[seg][1]) * u
        s = s0 + (s1 - s0) * t
        pts.append((x + rng.normal() * jitter * s / s1, y + rng.normal() * jitter * 0.3 * s / s1, s, 1 if rng.random() < 0.7 else -1))
    for x, y, s, d in sorted(pts, key=lambda p: p[1]):
        mini_sheep(cv, x, y, s, d, wool=mix(WOOL, '#d8ccb0', cv.rng.random() * 0.6))


def wool_comb(cv, cx, cy, s, ang, wood='#8a5a32', iron='#4a4e56'):
    """A hand wool comb: a wooden handle, a head with two rows of long iron teeth (s = overall length)."""
    S(cv, poly(tp([(-0.04, 0.0), (0.04, 0.0), (0.035, 0.55), (-0.035, 0.55)], cx, cy, s, ang)), wood, bv=0.01, gl=0.4, sh=0.4)
    S(cv, poly(tp([(-0.16, -0.06), (0.16, -0.06), (0.16, 0.02), (-0.16, 0.02)], cx, cy, s, ang)), darken(wood, 0.15), bv=0.01, gl=0.4, sh=0.4)
    teeth = []
    for row, L in ((0, 0.42), (1, 0.36)):
        for k in np.linspace(-0.13, 0.13, 7):
            teeth.append([tp([(k + row * 0.01, -0.06)], cx, cy, s, ang)[0], tp([(k + row * 0.01, -0.06 - L)], cx, cy, s, ang)[0]])
    S(cv, lines(teeth, max(s * 0.016, mw(0.008, 0.003))), iron, bv=0.003, gl=0.7, sh=0.3, ol=0.6)


def woolsack(cv, cx, base, w, h, col='#e8dcc0', tie='#8a6a3a', mark=True):
    """A packed and corded sack of wool, with a merchant's mark (a staff-and-cross sign, no letters)."""
    m = union(rrect(cx - w / 2, base - h, cx + w / 2, base, w * 0.2), ell(cx - w / 2, base - h * 0.85, w * 0.08, h * 0.1), ell(cx + w / 2, base - h * 0.85, w * 0.08, h * 0.1))
    S(cv, m, vgrad(lighten(col, 0.08), darken(col, 0.2), base - h, base), bv=w * 0.12, gl=0.25, sh=0.45)
    tex(cv, m, 0.15, 50)
    cv.over(tie, lines([((cx - w / 2, base - h * 0.62), (cx + w / 2, base - h * 0.62)), ((cx - w / 2, base - h * 0.28), (cx + w / 2, base - h * 0.28)),
                        ((cx, base - h), (cx, base))], max(w * 0.035, mw(0.008, 0.003))) * m * 0.9)
    if mark:
        mx, my = cx - w * 0.22, base - h * 0.45
        lw = max(w * 0.03, mw(0.008, 0.003))
        r_ = w * 0.10                                                          # a diamond crossed by a bar
        cv.over('#3a2418', union(lines([[(mx, my - r_), (mx + r_, my), (mx, my + r_), (mx - r_, my), (mx, my - r_)]], lw),
                                 line([(mx - r_ * 1.5, my), (mx + r_ * 1.5, my)], lw)) * 0.85)


def bale(cv, x0, y0, x1, y1, col='#e8dcc0', band='#7a6a5a', mark=True):
    """A pressed wool bale (a block) with iron bands and a stencilled mark (a diamond and bars, no letters)."""
    m = rect(x0, y0, x1, y1)
    S(cv, m, vgrad(lighten(col, 0.06), darken(col, 0.18), y0, y1), bv=0.008, gl=0.2, sh=0.35, ol=0.55)
    cv.over(band, lines([((x0 + (x1 - x0) * t, y0), (x0 + (x1 - x0) * t, y1)) for t in (0.2, 0.8)], mw(0.006, 0.0025)) * 0.8)
    if mark:
        cx_, cy_, r = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) * 0.22
        cv.over('#3a4a7a', sub(regpoly(cx_, cy_, r, 4, 0), regpoly(cx_, cy_, r * 0.6, 4, 0)) * 0.8)


def gothic_window(x, top, w, h):
    return union(rect(x - w / 2, top + w * 0.6, x + w / 2, top + h), poly([(x - w / 2, top + w * 0.6), (x, top), (x + w / 2, top + w * 0.6)]))


def disc_clip(cx, cy, r):
    return ell(cx, cy, r)


# ===================================================================================== technologies (5)
@tech('classical')
def hz_tech_transhumance(cv):
    """A flock moving along a broad grassy drove road between low stone walls toward the summer mountains."""
    dm = disc_clip(0.5, 0.50, 0.41)
    cv.mul(blur(shift(dm, 0.012, 0.016), 0.012), 0.5)
    cv.over(vgrad('#a8d0ec', '#e8f2f8', 0.09, 0.46), dm)
    cv.over('#7a90b8', dm * poly([(0.0, 0.46), (0.22, 0.28), (0.36, 0.38), (0.52, 0.22), (0.74, 0.36), (1.0, 0.30), (1.0, 0.48), (0.0, 0.48)]))
    cv.over('#eef4fa', dm * poly([(0.47, 0.26), (0.52, 0.22), (0.57, 0.26), (0.52, 0.27)]))
    cv.over(vgrad('#8ab860', '#4a7a32', 0.44, 0.92), dm * band(0.44, 1.0))
    road = poly([(0.47, 0.45), (0.53, 0.45), (0.86, 0.95), (0.14, 0.95)])
    cv.over(vgrad('#b8c878', '#8aa858', 0.45, 0.95), dm * road)
    for k in (-1, 1):
        cv.over('#9a948a', dm * line([(0.5 + k * 0.035, 0.45), (0.5 + k * 0.40, 0.95)], mw(0.022, 0.008)))
    flock(cv, [(0.50, 0.50), (0.48, 0.62), (0.52, 0.78)], 13, 0.035, 0.11, seed=5, jitter=0.06)
    S(cv, ring(0.5, 0.50, 0.41, 0.41, mw(0.03, 0.012)), '#8a6a3a', bv=0.008, gl=0.4, sh=0)


@tech('medieval')
def hz_tech_worsted_weaving(cv):
    """A pair of long-toothed iron wool combs crossed over a hank of smooth, glossy combed wool."""
    pts = bez3((0.12, 0.80), (0.40, 0.56), (0.62, 0.92), (0.90, 0.66), n=30)
    S(cv, line(pts, 0.10), vgrad('#fffaf0', '#d8ccb0', 0.56, 0.92), bv=0.04, gl=0.8, sh=0.4)
    cv.over('#c8b894', lines([[(x, y + o) for (x, y) in pts] for o in (-0.025, 0.0, 0.025)], mw(0.006, 0.0025)) * 0.6)
    wool_comb(cv, 0.36, 0.48, 0.62, 28)
    wool_comb(cv, 0.64, 0.48, 0.62, -28)


@tech('medieval')
def hz_tech_wool_staple(cv):
    """A corded woolsack with a merchant's mark beside a set of scales on the quay; grey sea behind."""
    cv.over(vgrad('#8a9aa8', '#5a6a78', 0.0, 0.56), band(0.0, 0.56) * 0.55)
    S(cv, rect(-0.1, 0.80, 1.1, 1.1), '#a89c88', bv=0.008, sh=0.3)
    cv.mul(rect(-0.1, 0.80, 1.1, 1.1) * grid_m(0.06, 0.14), 0.3)
    woolsack(cv, 0.36, 0.86, 0.46, 0.50)
    S(cv, rect(0.76, 0.24, 0.79, 0.84), '#6a4a2a', bv=0.006, sh=0.35)         # the scales
    S(cv, rect(0.62, 0.22, 0.94, 0.26), '#8a6a3a', bv=0.006, gl=0.4, sh=0.3)
    for x in (0.65, 0.91):
        cv.over('#3a3a40', lines([((x, 0.26), (x - 0.04, 0.42)), ((x, 0.26), (x + 0.04, 0.42))], mw(0.006, 0.0025)))
        S(cv, ell(x, 0.43, 0.06, 0.02) * band(0.42, 9), '#c8a050', bv=0.008, gl=0.7, sh=0.3)
    S(cv, union(rect(0.70, 0.84, 0.86, 0.88)), '#5a3a22', bv=0.006, sh=0.3)


@tech('renaissance')
def hz_tech_merino_breeding(cv):
    """A Merino ram in profile: curled horns, the deeply wrinkled thick white fleece."""
    ram_side(cv, 0.42, 0.86, 0.70, d=1, wool='#f6f2e6', face='#c8b49a', horn='#d8b884', hk=1.3)
    for i in range(4):                                                         # the wrinkles of neck and flank
        cv.over('#a89c84', arc(0.62, 0.50 + i * 0.045, 0.07, 0.03, 200, 340, mw(0.010, 0.004)) * 0.8)
        cv.over('#b8ac94', arc(0.30 + i * 0.08, 0.60, 0.04, 0.10, 100, 260, mw(0.008, 0.003)) * 0.6)


@tech('industrial')
def hz_tech_machine_combing(cv):
    """A rotating circular steel comb with rows of fine pins, drawing off a white rope of wool top."""
    cx, cy, r = 0.40, 0.46, 0.30
    S(cv, ell(cx, cy, r), rgrad(cx - 0.08, cy - 0.08, r * 1.4, '#d8dde4', '#4a5058'), bv=0.03, gl=0.8, sh=0.45)
    for rr, n in ((r * 0.92, 48), (r * 0.80, 40)):
        pins = [((cx + math.cos(a) * rr, cy + math.sin(a) * rr), (cx + math.cos(a) * (rr - 0.04), cy + math.sin(a) * (rr - 0.04))) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        cv.over('#22262c', lines(pins, mw(0.007, 0.0025)) * 0.85)
    S(cv, ell(cx, cy, r * 0.55), rgrad(cx - 0.04, cy - 0.04, r * 0.8, '#eef2f6', '#7a828c'), bv=0.02, gl=0.8, sh=0.2)
    S(cv, ell(cx, cy, 0.05), '#3a3e46', bv=0.01, gl=0.6, sh=0.2)
    cv.over('#fffaf0', arc(cx, cy, r * 0.86, r * 0.86, 300, 400, 0.05) * 0.9)
    pts = bez3((cx + r * 0.75, cy + r * 0.35), (0.86, 0.60), (0.70, 0.86), (0.88, 0.90), n=24)
    S(cv, line(pts, 0.06), '#fffaf0', bv=0.025, gl=0.6, sh=0.4)
    cv.over('#d8ccb0', lines([[(x + o, y) for (x, y) in pts] for o in (-0.012, 0.012)], mw(0.005, 0.002)) * 0.6)


# ===================================================================================== buildings (10)
@building('classical', 'country', tod='day')
def hz_drove_road_station(cv):
    """A stone trough and a timber pen beside the broad drove road; a shepherd resting on his crook."""
    cv.over(vgrad('#c8c88a', '#9aa868', 0.72, 1.0), poly([(0.40, 0.72), (0.56, 0.72), (1.1, 1.0), (0.10, 1.0)]))
    for i, x in enumerate(np.linspace(0.04, 0.46, 5)):                         # the pen
        thin(cv, line([(x, 0.60), (x, 0.84)], mw(0.018, 0.007)), '#7a5030', sh=0.3)
    cv.over('#9a6a3a', lines([((0.03, y), (0.47, y)) for y in (0.64, 0.72, 0.80)], mw(0.014, 0.005)))
    for x in (0.14, 0.32):
        mini_sheep(cv, x, 0.76, 0.12, d=1)
    S(cv, rect(0.50, 0.74, 0.86, 0.86), vgrad('#b8b0a0', '#7a7468', 0.74, 0.86), bv=0.01, gl=0.3, sh=0.45)   # trough
    D(cv, rect(0.53, 0.755, 0.83, 0.79), '#4a7a9a', bv=0.004, gl=0.8)
    P = figure(cv, 0.80, 0.70, 0.36, d=-1, pose='stand', coat='#8a6a3a', legs='#5a4a3a', hat='hood', hatc='#6a5030')
    thin(cv, line([(0.71, 0.70), (0.72, 0.32)], mw(0.014, 0.005)), '#6a4a2a', sh=0.3)
    thin(cv, arc(0.74, 0.32, 0.025, 0.03, 180, 360, mw(0.012, 0.005)), '#6a4a2a', sh=0.2)
    mini_sheep(cv, 0.60, 0.94, 0.15, d=1)


@building('classical', 'country', tod='day')
def hz_sheepcote(cv):
    """A low stone sheepcote under thatch; ewes and lambs in the straw-littered yard."""
    b = house(cv, 0.50, 0.66, 0.80, 0.20, wall='#b0a89a', roof='hip', roofc='#c8a050', rh=0.16, windows='none', door=False, courses='stone')
    cv.over('#9a7a30', lines([((x, 0.30), (x - 0.02, 0.47)) for x in np.arange(0.14, 0.88, 0.025)], mw(0.005, 0.002)) * poly([(0.08, 0.47), (0.27, 0.30), (0.73, 0.30), (0.92, 0.47)]) * 0.5)
    D(cv, rect(0.42, 0.52, 0.56, 0.66), '#2a2018', depth=-1)
    cv.over('#e0c070', band(0.70, 0.92) * 0.85)
    tex(cv, band(0.70, 0.92), 0.3, 60)
    S(cv, rect(-0.1, 0.84, 1.1, 0.92), '#9a9284', bv=0.008, sh=0.35)         # the yard wall
    cv.mul(rect(-0.1, 0.84, 1.1, 0.92) * grid_m(0.04, 0.08), 0.3)
    for x, y, s, d in ((0.22, 0.78, 0.15, 1), (0.40, 0.80, 0.09, 1), (0.64, 0.77, 0.15, -1), (0.80, 0.80, 0.09, -1)):
        mini_sheep(cv, x, y, s, d=d)


@building('classical', 'interior')
def hz_shearing_shed(cv):
    """A long timber woolshed: shearers bent over their sheep, fleeces heaped on the slatted table."""
    cv.over(vgrad('#8a6438', '#4a3420', 0.0, 0.76), band(-1, 0.76))
    for x in (0.06, 0.36, 0.66, 0.96):
        S(cv, rect(x - 0.022, 0.0, x + 0.022, 0.78), '#6a4a2a', bv=0.006, sh=0.35)
    cv.over('#5a3c22', lines([((-0.1, y), (1.1, y)) for y in (0.10, 0.12)], mw(0.014, 0.005)))
    cv.add('#fff0c8', blur(poly([(0.5, 0.0), (0.62, 0.0), (0.80, 0.76), (0.56, 0.76)]), 0.05) * 0.25)
    for x, d in ((0.22, 1), (0.52, -1)):
        sheep_side(cv, x + d * 0.04, 0.84, 0.13, d=-d, wool='#efe6d0', face='#e4d4bc', graze=True)
        P = figure(cv, x - d * 0.09, 0.88, 0.40, d=d, pose='work', coat='#e8e0d0', legs='#3a3a4a', hat='hair')
    S(cv, rect(0.66, 0.66, 0.98, 0.70), '#9a7a4a', bv=0.006, gl=0.3, sh=0.4)   # the slatted table
    for x in (0.69, 0.95):
        thin(cv, line([(x, 0.70), (x, 0.88)], mw(0.014, 0.005)), '#6a4a2a', sh=0.3)
    for i, (x, w) in enumerate(((0.74, 0.14), (0.88, 0.13), (0.81, 0.13))):
        S(cv, blob([(x - w / 2, 0.66), (x - w * 0.3, 0.60 - 0.03 * (i == 2)), (x, 0.58 - 0.04 * (i == 2)), (x + w * 0.3, 0.60 - 0.03 * (i == 2)), (x + w / 2, 0.66)]), '#f2ead6', bv=0.02, gl=0.3, sh=0.35)


@building('medieval', 'workshop')
def hz_combing_shop(cv):
    """A wool comber drawing a hank through a pair of long-toothed combs, his comb-pot stove glowing beside him."""
    S(cv, union(rect(0.06, 0.58, 0.28, 0.88), ell(0.17, 0.58, 0.11, 0.03)), '#3a3634', bv=0.012, gl=0.3, sh=0.45)   # the comb-pot
    D(cv, ell(0.17, 0.75, 0.05, 0.04), '#1a0a04', depth=-1)
    cv.glow(ell(0.17, 0.75, 0.04, 0.03), '#ff8a2a', 0.06, 1.0)
    cv.glow(ell(0.17, 0.57, 0.08, 0.02), '#ff9a4a', 0.04, 0.6)
    for k in (-1, 1):                                                          # combs warming on the pot
        thin(cv, line([(0.17 + k * 0.04, 0.56), (0.17 + k * 0.07, 0.40)], mw(0.014, 0.005)), '#4a4e56', sh=0.2)
    thin(cv, line([(0.52, 0.30), (0.52, 0.90)], mw(0.03, 0.012)), '#6a4a2a', sh=0.35)   # the comb post
    wool_comb(cv, 0.52, 0.42, 0.34, 90)
    pts = bez((0.50, 0.44), (0.62, 0.40), (0.70, 0.50), 12)
    S(cv, line(pts, 0.05), '#fffaf0', bv=0.02, gl=0.6, sh=0.3)
    P = figure(cv, 0.82, 0.92, 0.56, d=-1, pose='offer', coat='#6a3a2a', legs='#3a3028', hat='coif', hatc='#e8e0d0')
    hx, hy = P['a1'][1]
    wool_comb(cv, hx - 0.02, hy, 0.26, -70)


@building('medieval', 'town', tod='day')
def hz_cloth_hall(cv):
    """A long Gothic cloth hall with a central belfry and rows of pointed windows above the market square."""
    stone, slate = '#e0d4b8', '#56647a'
    roof = poly([(0.02, 0.50), (0.98, 0.50), (0.94, 0.36), (0.06, 0.36)])
    S(cv, roof, vgrad('#6a7a90', '#3e4a5c', 0.36, 0.50), bv=0.01, sh=0.35)
    hall = rect(0.03, 0.50, 0.97, 0.86)
    S(cv, hall, vgrad(lighten(stone, 0.05), darken(stone, 0.2), 0.50, 0.86), bv=0.01, gl=0.2, sh=0.45)
    for x in np.arange(0.07, 0.95, 0.065):
        if abs(x - 0.5) > 0.08:
            D(cv, gothic_window(x, 0.54, 0.035, 0.12), '#2a2e3e', depth=-1)
            D(cv, gothic_window(x, 0.72, 0.035, 0.10), '#2a2e3e', depth=-1)
    tw = rect(0.42, 0.16, 0.58, 0.86)
    S(cv, tw, vgrad(lighten(stone, 0.08), darken(stone, 0.15), 0.16, 0.86), bv=0.01, gl=0.25, sh=0.45)
    D(cv, gothic_window(0.5, 0.24, 0.05, 0.16), '#2a2e3e', depth=-1)
    D(cv, union(rect(0.46, 0.74, 0.54, 0.86), ell(0.5, 0.74, 0.04)), '#4a3020', depth=-1)
    S(cv, poly([(0.41, 0.17), (0.5, 0.04), (0.59, 0.17)]), vgrad('#6a7a90', '#3e4a5c', 0.04, 0.17), bv=0.01, sh=0.35)
    for x in (0.42, 0.58):
        S(cv, union(rect(x - 0.016, 0.10, x + 0.016, 0.18), poly([(x - 0.016, 0.10), (x, 0.05), (x + 0.016, 0.10)])), slate, bv=0.004, sh=0.3)
    S(cv, union(ell(0.5, 0.035, 0.012), rect(0.497, 0.035, 0.503, 0.05)), GOLD, bv=0.004, gl=0.8, sh=0.1)
    for x in (0.16, 0.84):                                                    # bales of cloth at the market doors
        bale(cv, x - 0.06, 0.80, x + 0.06, 0.87, col=('#a83a2a', '#3a5a8a')[x > 0.5], band='#e8dcc0', mark=False)


@building('medieval', 'town', tod='day')
def hz_staple_hall(cv):
    """A timber-framed hall over an open arcade; inside, woolsacks are weighed on the great beam."""
    up = rect(0.04, 0.24, 0.96, 0.52)
    S(cv, up, '#efe4c8', bv=0.006, sh=0.4)
    cv.over('#4a2e1a', lines([((0.04, 0.25), (0.96, 0.25)), ((0.04, 0.51), (0.96, 0.51))] + [((x, 0.24), (x, 0.52)) for x in np.linspace(0.05, 0.95, 9)] +
                             [((x, 0.52), (x + 0.11, 0.30)) for x in np.linspace(0.05, 0.84, 5)], mw(0.012, 0.005)) * up)
    S(cv, poly([(0.0, 0.25), (0.5, 0.06), (1.0, 0.25)]), vgrad('#c0603a', '#8a3a22', 0.06, 0.25), bv=0.01, sh=0.35)
    D(cv, rect(0.04, 0.52, 0.96, 0.88), '#3a2a1e', depth=-1)
    for x in np.linspace(0.06, 0.94, 5):
        S(cv, rect(x - 0.022, 0.52, x + 0.022, 0.88), '#6a4426', bv=0.006, sh=0.3)
    S(cv, rect(0.24, 0.56, 0.76, 0.59), '#8a6a3a', bv=0.006, gl=0.4, sh=0.3)   # the great beam
    thin(cv, line([(0.5, 0.52), (0.5, 0.57)], mw(0.014, 0.005)), '#2a2a30', sh=0.2)
    for x in (0.28, 0.72):
        cv.over('#2a2a30', lines([((x, 0.59), (x - 0.04, 0.68)), ((x, 0.59), (x + 0.04, 0.68))], mw(0.006, 0.0025)))
        S(cv, rect(x - 0.06, 0.68, x + 0.06, 0.70), '#7a5a3a', bv=0.004, sh=0.3)
    woolsack(cv, 0.28, 0.80, 0.13, 0.12)
    woolsack(cv, 0.72, 0.80, 0.12, 0.10, mark=False)
    for x in (0.90, 0.12):
        woolsack(cv, x, 0.90, 0.12, 0.10, mark=False)


@building('medieval', 'town', tod='day')
def hz_woolmens_hall(cv):
    """The woolmen's arms carved above a stone doorway: a white lamb with a banner on a red shield."""
    wall = rect(-0.1, 0.0, 1.1, 1.1)
    cv.over(vgrad('#c8bca4', '#8a806c', 0.0, 1.0), wall)
    cv.mul(wall * grid_m(0.07, 0.14), 0.3)
    door = union(rect(0.30, 0.64, 0.70, 1.0), ell(0.5, 0.64, 0.20, 0.14) * band(-9, 0.64))
    S(cv, sub(union(rect(0.24, 0.58, 0.76, 1.0), ell(0.5, 0.60, 0.26, 0.18) * band(-9, 0.60)), door), '#b0a48c', bv=0.012, gl=0.3, sh=0.4)
    D(cv, door, '#4a3020', depth=-1)
    cv.over('#2a1a10', lines([((x, 0.58), (x, 1.0)) for x in (0.40, 0.50, 0.60)], mw(0.006, 0.0025)) * door * 0.7)
    sh_ = union(rect(0.30, 0.10, 0.70, 0.30), ell(0.5, 0.30, 0.20, 0.17) * band(0.30, 9))
    S(cv, sh_, vgrad('#c8343a', '#8a1e22', 0.10, 0.47), bv=0.02, gl=0.4, sh=0.45)
    S(cv, sub(sh_, union(rect(0.32, 0.12, 0.68, 0.30), ell(0.5, 0.30, 0.18, 0.15) * band(0.30, 9))), GOLD, bv=0.008, gl=0.7, sh=0)
    sheep_side(cv, 0.47, 0.40, 0.14, d=1, wool='#f8f4ea', face='#f0e8d8', sh=0.2)
    thin(cv, line([(0.60, 0.42), (0.60, 0.15)], mw(0.012, 0.005)), GOLD, sh=0.2)
    S(cv, poly([(0.60, 0.15), (0.68, 0.18), (0.60, 0.22)]), GOLD, bv=0.006, gl=0.7, sh=0.2)


def _mesta_splash(cv):
    for x in (-0.20, 0.30, 0.80, 1.18):                                        # boundary stones of the royal sheep-walk
        S(cv, union(rect(x - 0.012, 0.74, x + 0.012, 0.80), ell(x, 0.74, 0.012)), '#d8ccb0', bv=0.006, sh=0.35)
    S(cv, ell(1.06, 0.74, 0.20, 0.05) * band(-9, 0.75), '#c8a060', bv=0.02, gl=0.15, sh=0.2)
    mounted(cv, 1.06, 0.72, 0.22, mount='horse', d=-1, mcol='#5a3a24', coat='#2a2a3a', head='hair', weapon_='staff', saddlecloth='#8a2a24')
    for x in (-0.10, 0.62):
        figure(cv, x, 0.96, 0.18, d=1, pose='hold', coat='#7a5a3a', legs='#4a3a2a', hat='hood', hatc='#5a4030', weapon_='staff')
    for x in (0.10, 0.90):
        dog(cv, x, 0.96, 0.08, d=1, col='#c8b8a0', light='#e8dcc8')


@wonder('medieval', 'steppe', tod='day', people='none', ground='#c8a86a', horizon=0.62, splash=_mesta_splash)
def hz_honrado_concejo_de_la_mesta(cv):
    """The Mesta's merino flocks winding across the dry Castilian meseta; the royal seal of Castile above (icon)."""
    xa, xb = (0.0, 1.0) if ICON else (XL, XR)
    road = poly([(0.30, 0.62), (0.44, 0.62), (0.70, 0.78), (0.95 if ICON else XR, 1.02), (0.30, 1.02), (0.48, 0.80)])
    cv.over('#d8c08a', road * 0.9)
    flock(cv, [(0.36, 0.64), (0.56, 0.72), (0.52, 0.82), (0.70, 0.94)], 22 if ICON else 34, 0.03, 0.12, seed=11, jitter=0.05)
    if not ICON:
        flock(cv, [(XL + 0.1, 0.70), (0.0, 0.80), (0.20, 0.92)], 14, 0.04, 0.10, seed=12, jitter=0.05)
    if ICON:
        cx, cy, r = 0.66, 0.28, 0.17
        S(cv, ell(cx, cy, r), rgrad(cx - 0.05, cy - 0.05, r * 1.5, '#d84a3a', '#8a1e1a'), bv=0.03, gl=0.5, sh=0.45)
        S(cv, ring(cx, cy, r * 0.85, r * 0.85, mw(0.012, 0.005)), '#f0c860', bv=0.004, gl=0.7, sh=0)
        castle = union(rect(cx - 0.08, cy - 0.02, cx + 0.08, cy + 0.08), rect(cx - 0.03, cy - 0.09, cx + 0.03, cy - 0.02),
                       *[rect(x - 0.012, cy - 0.04, x + 0.012, cy - 0.02) for x in (cx - 0.068, cx - 0.02, cx + 0.02, cx + 0.068)],
                       *[rect(x - 0.01, cy - 0.11, x + 0.01, cy - 0.09) for x in (cx - 0.02, cx + 0.02)])
        S(cv, castle, vgrad('#ffe48a', '#c8901a', cy - 0.11, cy + 0.08), bv=0.008, gl=0.8, sh=0.3)
        D(cv, union(rect(cx - 0.015, cy + 0.03, cx + 0.015, cy + 0.08), ell(cx, cy + 0.03, 0.015)), '#5a1a14', depth=-1)


@building('renaissance', 'meadow', tod='day')
def hz_stud_flock_farm(cv):
    """A long low stone breeding barn behind a paddock gate hung with a prize rosette; sheep grazing in front."""
    house(cv, 0.50, 0.56, 0.92, 0.16, wall='#b8b0a2', roof='gable', roofc='#6a6e78', rh=0.07, windows='rows', door=False, courses='stone')
    for x in (0.06, 0.94):
        S(cv, rect(x - 0.02, 0.56, x + 0.02, 0.90), '#8a6a44', bv=0.006, sh=0.35)
    gate = lines([((0.08, y), (0.62, y)) for y in (0.62, 0.70, 0.78, 0.86)] + [((0.08, 0.86), (0.62, 0.62)), ((0.35, 0.62), (0.35, 0.86))], mw(0.016, 0.006))
    S(cv, gate, '#e8e0cc', bv=0.006, gl=0.4, sh=0.35)
    rx, ry = 0.30, 0.56
    for k in (-1, 1):
        S(cv, poly([(rx + k * 0.01, ry + 0.02), (rx + k * 0.05, ry + 0.14), (rx + k * 0.02, ry + 0.12)]), '#2a5ab0', bv=0.004, gl=0.4, sh=0.2)
    S(cv, star(rx, ry, 0.06, 12, 0.7), '#2a5ab0', bv=0.01, gl=0.5, sh=0.35)
    S(cv, ell(rx, ry, 0.03), GOLD, bv=0.008, gl=0.8, sh=0)
    for x, y, s, d in ((0.74, 0.80, 0.14, -1), (0.88, 0.90, 0.16, -1), (0.66, 0.92, 0.12, 1)):
        mini_sheep(cv, x, y, s, d=d)


@building('renaissance', 'interior')
def hz_wool_warehouse(cv):
    """Tall stacks of stencilled wool bales in a brick warehouse, the hoist door open to the light."""
    wall = rect(-0.1, 0.0, 1.1, 0.80)
    cv.over(vgrad('#9a4a32', '#5a2a1e', 0.0, 0.80), wall)
    cv.mul(wall * grid_m(0.03, 0.07), 0.35)
    door = rect(0.62, 0.08, 0.86, 0.46)
    S(cv, door, vgrad('#fff4d8', '#e8c890', 0.08, 0.46), bv=0.004, gl=0.3, sh=0, ol=0.6)
    cv.add('#fff0c8', blur(poly([(0.62, 0.08), (0.86, 0.08), (0.70, 0.98), (0.30, 0.98)]), 0.05) * 0.25)
    S(cv, rect(0.60, 0.04, 0.88, 0.08), '#5a3a22', bv=0.006, sh=0.3)
    thin(cv, line([(0.74, 0.04), (0.74, 0.30)], mw(0.01, 0.004)), '#3a3028', sh=0.15)
    bale(cv, 0.68, 0.30, 0.80, 0.40, mark=False)
    for col_i, (x0, n) in enumerate(((0.04, 5), (0.30, 4))):
        for r in range(n):
            y1 = 0.92 - r * 0.16
            bale(cv, x0, y1 - 0.15, x0 + 0.24, y1, col=('#e8dcc0', '#ddd0b0')[(r + col_i) % 2])
    bale(cv, 0.62, 0.77, 0.86, 0.92)


def _piece_splash(cv):
    for i, (x, c) in enumerate(((0.16, '#5a3a2a'), (0.30, '#3a4a6a'), (0.70, '#6a2a2a'), (0.84, '#4a5a3a'))):
        P = figure(cv, x, 0.97, 0.18, d=1 if x < 0.5 else -1, pose='carry' if i % 2 == 0 else 'stand', coat=c, legs='#3a3028', hat='tricorn' if i % 2 else 'hair')
        if i % 2 == 0:
            hx, hy = P['a1'][1]
            S(cv, rrect(hx - 0.03, hy - 0.05, hx + 0.05, hy, 0.01), ('#a83a2a', '#3a5a8a')[i // 2], bv=0.008, gl=0.3, sh=0.3)


@wonder('renaissance', 'town', tod='day', people='crowd', ground='#a89a80', splash=_piece_splash)
def hz_piece_hall_of_halifax(cv):
    """The Piece Hall: a vast stone quadrangle, its rusticated basement and two colonnaded galleries round the courtyard."""
    stone = HONEY
    xa, xb = (0.0, 1.0) if ICON else (XL, XR)
    if not ICON:                                                              # the hills of the Calder valley beyond
        K.hills(cv, 0.17, '#6a8a5a', 0.05)

    x0, x1, top, base = (0.14, 0.86, 0.22, 0.62) if ICON else (-0.10, 1.10, 0.22, 0.62)
    h = (base - top) / 3
    S(cv, rect(x0, top - 0.03, x1, base), vgrad(lighten(stone, 0.08), darken(stone, 0.1), top, base), bv=0.006, gl=0.2, sh=0.35)   # the far range
    for t in range(3):
        y0, y1 = top + t * h, top + (t + 1) * h
        if t < 2:                                                              # two colonnaded galleries
            D(cv, rect(x0 + 0.01, y0 + h * 0.12, x1 - 0.01, y1 - h * 0.10), '#3a3024', depth=-1)
            for x in np.arange(x0 + 0.02, x1 - 0.01, 0.048):
                S(cv, rect(x - 0.008, y0 + h * 0.12, x + 0.008, y1 - h * 0.10), lighten(stone, 0.12), bv=0.003, gl=0.4, sh=0.15, ol=0.45)
        else:                                                                  # the rusticated arcade at the bottom
            cv.mul(rect(x0, y0, x1, y1) * grid_m(0.026, 0.05), 0.25)
            D(cv, union(*[union(rect(x - 0.016, y0 + h * 0.40, x + 0.016, y1), ell(x, y0 + h * 0.40, 0.016)) for x in np.arange(x0 + 0.035, x1 - 0.02, 0.07) if abs(x - 0.5) > 0.05]), '#3a3024', depth=-1)
        D(cv, rect(x0, y1 - h * 0.08, x1, y1 - h * 0.02), lighten(stone, 0.1))
    S(cv, union(rect(0.44, base - h * 1.05, 0.56, base), poly([(0.43, base - h * 1.05), (0.50, base - h * 1.5), (0.57, base - h * 1.05)])), lighten(stone, 0.1), bv=0.006, gl=0.3, sh=0.35)   # gateway
    D(cv, union(rect(0.47, base - h * 0.7, 0.53, base), ell(0.50, base - h * 0.7, 0.03)), '#2a2018', depth=-1)
    for side in (-1, 1):                                                       # the side ranges, running toward us
        xi, xo = (x0, x0 - 0.16) if side < 0 else (x1, x1 + 0.16)
        m = poly([(xi, top - 0.03), (xi, base), (xo, base + 0.30), (xo, top - 0.14)])
        S(cv, m, vgrad(lighten(stone, 0.02), darken(stone, 0.2), top - 0.14, base + 0.3), bv=0.004, sh=0.3)
        for t in (1, 2):
            cv.over('#3a3024', poly([(xi, top + h * (t - 1) + h * 0.12), (xi, top + h * t - h * 0.10), (xo, top - 0.14 + (h + 0.147) * t - (h + 0.147) * 0.10), (xo, top - 0.14 + (h + 0.147) * (t - 1) + (h + 0.147) * 0.12)]) * m * 0.85)
        cv.over(lighten(stone, 0.15), lines([((xi + (xo - xi) * u, top - 0.11 * u), (xi + (xo - xi) * u, top + 2 * h + 0.10 * u)) for u in np.linspace(0.1, 0.95, 5)], mw(0.010, 0.004)) * m * 0.8)
    court = poly([(x0, base), (x1, base), (x1 + 0.16, 1.0), (x0 - 0.16, 1.0)])
    cv.over(vgrad('#c8bca4', '#9a8e78', base, 1.0), court)
    cv.mul(court * grid_m(0.04, 0.06), 0.15)


@building('industrial', 'river', tod='day')
def hz_worsted_mill(cv):
    """A many-windowed stone mill with its tall chimney beside the river, smoke drifting down the valley."""
    house(cv, 0.40, 0.70, 0.64, 0.40, wall='#c8b896', roof='hip', roofc='#5a5e66', rh=0.06, windows='rows', storeys=5, door=False, courses='stone')
    S(cv, rect(0.78, 0.10, 0.86, 0.70), vgrad('#c8b896', '#8a7a5c', 0.10, 0.70), bv=0.008, sh=0.4)
    S(cv, rect(0.77, 0.08, 0.87, 0.11), '#a89878', bv=0.004, sh=0.3)
    smoke(cv, 0.86, 0.02, 0.05, n=5, col='#7a7670', a=0.65, drift=(0.04, -0.005))
    cv.over(vgrad('#7ab0d0', '#3a6a90', 0.72, 1.0), poly([(-0.1, 0.74), (1.1, 0.72), (1.1, 1.1), (-0.1, 1.1)]) * 0.95)
    cv.add('#ffffff', lines([((x, 0.80 + 0.03 * (i % 3)), (x + 0.08, 0.80 + 0.03 * (i % 3))) for i, x in enumerate(np.arange(0.06, 0.9, 0.13))], mw(0.006, 0.0025)) * 0.4)
    S(cv, rect(0.04, 0.70, 0.76, 0.74), '#8a7a62', bv=0.004, sh=0.3)


def _exchange_splash(cv):
    for i, x in enumerate((0.10, 0.22, 0.78, 0.90)):
        figure(cv, x, 0.97, 0.19, d=1 if x < 0.5 else -1, pose='stand' if i % 2 else 'walk', coat='#1e1e24', legs='#2a2a30', hat='top')


@wonder('industrial', 'city', tod='day', national=True, flank='town', people='none', splash=_exchange_splash)
def hz_capstone_fleece(cv):
    """The Wool Exchange: Venetian Gothic in honey stone, striped pointed arches, and the tall corner tower."""
    stone, dark = HONEY, '#8a4a32'
    body = rect(0.04, 0.42, 0.72, 0.90)
    S(cv, body, vgrad(lighten(stone, 0.06), darken(stone, 0.15), 0.42, 0.90), bv=0.01, gl=0.2, sh=0.45)
    S(cv, poly([(0.02, 0.43), (0.38, 0.32), (0.74, 0.43)]), vgrad('#6a707a', '#3e444c', 0.32, 0.43), bv=0.01, sh=0.35)
    for row, (y, h) in enumerate(((0.48, 0.14), (0.68, 0.20))):
        for x in np.arange(0.12, 0.68, 0.11):
            arch = gothic_window(x, y, 0.07, h)
            outer = gothic_window(x, y - 0.03, 0.10, h + 0.03)
            S(cv, sub(outer, arch), stone, bv=0.004, gl=0.3, sh=0.2)
            cv.over(dark, sub(outer, arch) * ((np.floor((XN - x + 0.5) / 0.016) % 2) == 0) * 0.85)   # the striped voussoirs
            D(cv, arch, '#2a2e3a', depth=-1)
    tw = rect(0.70, 0.26, 0.90, 0.90)
    S(cv, tw, vgrad(lighten(stone, 0.1), darken(stone, 0.15), 0.26, 0.90), bv=0.01, gl=0.25, sh=0.45)
    for y in (0.40, 0.56):
        D(cv, gothic_window(0.80, y, 0.06, 0.12), '#2a2e3a', depth=-1)
    D(cv, gothic_window(0.80, 0.72, 0.09, 0.18), '#3a2a1e', depth=-1)
    S(cv, ell(0.80, 0.32, 0.04), '#f0ece0', bv=0.008, gl=0.5, sh=0.2)
    S(cv, poly([(0.68, 0.27), (0.80, 0.04), (0.92, 0.27)]), vgrad('#6a707a', '#3e444c', 0.04, 0.27), bv=0.012, sh=0.35)
    for x in (0.70, 0.90):
        S(cv, union(rect(x - 0.015, 0.20, x + 0.015, 0.27), poly([(x - 0.015, 0.20), (x, 0.15), (x + 0.015, 0.20)])), stone, bv=0.004, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jf', procs=4)
