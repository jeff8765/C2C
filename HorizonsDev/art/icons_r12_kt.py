"""Round 12 "Worldwright" - batch KT: the 22 technology icons of the Earthworks thread (staging/KT/art_KT.tsv).
Painter r12-art-b, 2026-12-01.

One object per icon on the pack's plain tech-icon ground (parchment before the Industrial era, the graded field to
Nanotech, space after; three Sol icons choose their ground with field=). No thread seal: the kit has no seal for the
Earthworks thread (r11kit.THREADS), and the kit is not edited by painters.

    python icons_r12_kt.py [ids] [--procs 4]      -> art/out/r12_kt/  (icon, big, sheets, lint)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import bez3
from icons_r8_world_b import blob, curve
from icons_r11_wm import tex, specks, blobm, lens

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)

WATER = ('#7cc4ec', '#1e5e9e')


# ------------------------------------------------------------------------------------------------ own motifs
def ripples(cv, m, segs, col='#ffffff', a=0.45, w=None):
    cv.add(col, lines(segs, w or mw(0.012, 0.004)) * m * a)


def tile(cv, x0=0.10, y0=0.11, x1=0.90, y1=0.89, col='#6aa040', r=0.07, nz=0.25):
    """A rounded square of land seen from above (the object of the plan-view icons); returns its mask."""
    m = rrect(x0, y0, x1, y1, r)
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.18), y0, y1), bv=0.02, gl=0.15, sh=0.45, ol=0.7)
    tex(cv, m, nz, 40)
    return m


def path_band(pts, w, n=40):
    return line(bez3(*pts, n=n) if len(pts) == 4 else pts, w)


def pylon(cv, x, base, h, col='#5a6068'):
    m = union(line([(x - h * 0.16, base), (x - h * 0.04, base - h)], mw(0.014, 0.005)),
              line([(x + h * 0.16, base), (x + h * 0.04, base - h)], mw(0.014, 0.005)),
              line([(x - h * 0.22, base - h * 0.78), (x + h * 0.22, base - h * 0.78)], mw(0.014, 0.005)),
              line([(x - h * 0.16, base - h * 0.55), (x + h * 0.16, base - h * 0.55)], mw(0.012, 0.004)),
              line([(x - h * 0.12, base - h * 0.30), (x + h * 0.08, base - h * 0.55)], mw(0.010, 0.004)))
    S(cv, m, col, bv=0.003, gl=0.4, sh=0.25, ol=0.4)
    return (x - h * 0.22, base - h * 0.78), (x + h * 0.22, base - h * 0.78)


def lander(cv, cx, cy, s, col='#d8dce4'):
    """A small three-legged planetary lander (body, dish, legs, foot pads)."""
    for (dx, fx) in ((-0.30, -0.46), (0.30, 0.46), (0.0, 0.0)):
        S(cv, line([(cx + dx * s * 0.6, cy + s * 0.05), (cx + fx * s, cy + s * 0.34)], mw(0.016, 0.006)), '#8a9098', bv=0.004, gl=0.5, sh=0.2, ol=0.4)
        S(cv, ell(cx + fx * s, cy + s * 0.35, s * 0.07, s * 0.025), '#9aa0a8', bv=0.004, sh=0.1, ol=0.4)
    S(cv, poly([(cx - s * 0.30, cy - s * 0.08), (cx + s * 0.30, cy - s * 0.08), (cx + s * 0.24, cy + s * 0.10), (cx - s * 0.24, cy + s * 0.10)]),
      vgrad(lighten(col, 0.2), darken(col, 0.3), cy - s * 0.08, cy + s * 0.10), bv=0.012, gl=0.6, sh=0.3)
    D(cv, rect(cx - s * 0.30, cy - s * 0.02, cx + s * 0.30, cy + s * 0.02), '#c89a3a', gl=0.7)
    S(cv, union(rect(cx - s * 0.015, cy - s * 0.30, cx + s * 0.015, cy - s * 0.08)), '#8a9098', bv=0.003, sh=0.1)
    S(cv, rot(ell(cx + s * 0.02, cy - s * 0.32, s * 0.16, s * 0.06), 20, cx, cy - s * 0.32), '#f4f4f0', bv=0.01, gl=0.7, sh=0.2)
    S(cv, rect(cx + s * 0.18, cy - s * 0.20, cx + s * 0.22, cy - s * 0.08), '#5a6068', bv=0.003, sh=0.1)


# ------------------------------------------------------------------------------------------------ Earth (14)
@tech('ancient')
def hz_tech_earthen_dams(cv):
    # art fix r12: a SECTION through an earth bank dam (the old plan view read as a loaf): the reservoir high on the
    # left, a broad trapezoid of packed earth with a clay core, stone pitching on the water face, grass on the dry face
    base = 0.70
    S(cv, rect(0.08, base, 0.92, 0.76), vgrad('#8a6a44', '#5a4028', base, 0.76), bv=0.01, sh=0.4)          # the ground it stands on
    uf0, uf1, df0, df1 = (0.12, base), (0.42, 0.28), (0.58, 0.28), (0.90, base)                          # water face, dry face
    wl = 0.36
    xw = uf0[0] + (base - wl) / (base - uf1[1]) * (uf1[0] - uf0[0])
    pool = poly([(0.08, wl), (xw + 0.01, wl), (uf0[0] + 0.01, base + 0.005), (0.08, base + 0.005)])
    S(cv, pool, vgrad(WATER[0], WATER[1], wl, base), bv=0.01, gl=0.5, sh=0.15)
    ripples(cv, pool, [((0.10, 0.42), (0.20, 0.42)), ((0.12, 0.50), (0.22, 0.50)), ((0.10, 0.58), (0.16, 0.58))], a=0.5)
    body = poly([uf0, uf1, df0, df1])
    S(cv, body, vgrad('#d8b47a', '#9a7040', 0.28, base), bv=0.02, gl=0.2, sh=0.4, ol=0.7)
    tex(cv, body, 0.25, 50)
    cv.over('#7a5a3a', lines([((0.20, 0.62 - 0.07 * k), (0.84, 0.62 - 0.07 * k)) for k in range(5)], mw(0.006, 0.002)) * body * 0.35)  # rammed layers
    core = poly([(0.43, base), (0.475, 0.29), (0.525, 0.29), (0.57, base)])
    S(cv, core * body, vgrad('#8a5a44', '#5a3a2a', 0.29, base), bv=0.008, gl=0.15, sh=0.25)               # the clay core
    pitch = poly([uf0, uf1, (uf1[0] + 0.05, uf1[1]), (uf0[0] + 0.07, base)])
    S(cv, pitch * body, vgrad('#c8c4bc', '#7a7670', 0.28, base), bv=0.008, gl=0.35, sh=0.2)              # stone pitching
    for k in range(7):
        t = (k + 0.5) / 7.0
        x, y = uf0[0] + (uf1[0] - uf0[0]) * t + 0.03, base + (uf1[1] - base) * t
        cv.over('#5a5650', ring(x, y, 0.017, 0.013, mw(0.006, 0.003)) * 0.7)
    grass = poly([df0, df1, (df1[0] - 0.035, base), (df0[0] - 0.01, df0[1] + 0.035), (uf1[0] + 0.02, uf1[1] + 0.035), uf1])
    S(cv, grass * body, vgrad('#8ac85a', '#3a7a2a', 0.28, base), bv=0.008, gl=0.3, sh=0.25)              # turf crest + dry face
    S(cv, rect(0.70, 0.62, 0.92, 0.70), vgrad('#7ab84a', '#4a8a32', 0.62, 0.70) , bv=0.006, sh=0.2)        # fields below
    S(cv, ell(0.80, 0.56, 0.05, 0.06), '#3a7a2a', bv=0.01, gl=0.3, sh=0.35)                               # a tree for scale
    S(cv, rect(0.795, 0.60, 0.805, 0.64), '#5a3a1e', bv=0.002, sh=0.1)


@tech('classical')
def hz_tech_diversion_weirs(cv):
    land = tile(cv, col='#6aa040')
    river = poly([(0.34, 0.11), (0.70, 0.11), (0.82, 0.89), (0.42, 0.89)])
    canal = line([(0.36, 0.36), (0.22, 0.52), (0.18, 0.89)], 0.085, round_caps=False)
    for m in (canal, river):
        cv.over('#d8cca8', blur(m, 0.012) * land)
    D(cv, canal * land, vgrad(WATER[0], WATER[1], 0.3, 0.9), ol=0.5)
    D(cv, river * land, vgrad('#5aa8dc', '#1e5e9e', 0.1, 0.9), ol=0.5)
    ripples(cv, river, [((0.48, 0.20), (0.54, 0.20)), ((0.58, 0.30), (0.62, 0.30)), ((0.60, 0.74), (0.70, 0.74)), ((0.56, 0.84), (0.66, 0.84))])
    # the weir: a low stepped stone wall slanting across, white water over its whole crest
    w0, w1 = (0.32, 0.40), (0.80, 0.58)
    step = poly([w0, w1, (w1[0] + 0.01, w1[1] + 0.05), (w0[0] + 0.01, w0[1] + 0.05)])
    crest = poly([(w0[0], w0[1] - 0.035), (w1[0], w1[1] - 0.035), w1, w0])
    foam = poly([(w0[0] + 0.01, w0[1] + 0.05), (w1[0] + 0.01, w1[1] + 0.05), (w1[0], w1[1] + 0.12), (w0[0], w0[1] + 0.11)])
    cv.over('#ffffff', blur(foam * river, 0.012) * 0.85)
    S(cv, step * river, '#8a8a86', bv=0.008, gl=0.3, sh=0.3)
    S(cv, crest * river, '#c8c4bc', bv=0.008, gl=0.4, sh=0.2)
    cv.add('#ffffff', line([(w0[0] + 0.02, w0[1] - 0.01), (w1[0] - 0.02, w1[1] - 0.01)], mw(0.014, 0.005)) * 0.6)
    S(cv, rect(0.31, 0.31, 0.37, 0.39), '#7a5030', bv=0.006, sh=0.3)                  # the canal head gate


@tech('medieval')
def hz_tech_dikes_and_sluices(cv):
    S(cv, rect(0.08, 0.76, 0.92, 0.88), vgrad('#8a6a44', '#5a4028', 0.76, 0.88), bv=0.01, sh=0.4)       # earth in section
    sea = poly([(0.08, 0.46), (0.32, 0.46), (0.22, 0.76), (0.08, 0.76)])
    S(cv, sea, vgrad('#7a9ab8', '#2e4a6e', 0.46, 0.76), bv=0.01, gl=0.4, sh=0.1)
    cv.add('#ffffff', curve([(0.08, 0.47), (0.13, 0.44), (0.18, 0.47), (0.23, 0.44), (0.29, 0.47)], mw(0.014, 0.005)) * 0.7)
    dike = poly([(0.20, 0.78), (0.40, 0.33), (0.58, 0.33), (0.86, 0.78)])
    S(cv, dike, vgrad('#7ab84a', '#3a7a2a', 0.33, 0.78), bv=0.02, gl=0.25, sh=0.4)
    tex(cv, dike, 0.25, 60)
    S(cv, poly([(0.20, 0.78), (0.30, 0.56), (0.335, 0.56), (0.25, 0.78)]), '#9a9690', bv=0.006, gl=0.3, sh=0.1)  # stone toe on the sea side
    S(cv, rect(0.72, 0.66, 0.92, 0.78), vgrad('#8ac85a', '#4a8a32', 0.66, 0.78), bv=0.008, sh=0.2)    # the polder field, lower than the sea
    # the wooden sluice at the foot of the dike: a planked gate in a timber frame
    S(cv, rect(0.58, 0.58, 0.74, 0.78), '#3a2414', bv=0.008, sh=0.4, depth=-1)
    S(cv, rect(0.60, 0.62, 0.72, 0.78), '#9a6a3a', bv=0.008, gl=0.3, sh=0.2)
    cv.over('#5a3a1e', lines([((0.63, 0.62), (0.63, 0.78)), ((0.66, 0.62), (0.66, 0.78)), ((0.69, 0.62), (0.69, 0.78))], mw(0.008, 0.003)) * 0.8)
    S(cv, union(rect(0.565, 0.52, 0.585, 0.78), rect(0.735, 0.52, 0.755, 0.78), rect(0.555, 0.51, 0.765, 0.545)), '#6a4424', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rect(0.655, 0.44, 0.675, 0.62), '#4a3020', bv=0.004, sh=0.2)              # the lifting bar


@tech('medieval')
def hz_tech_flash_locks(cv):
    T = rrect(0.10, 0.12, 0.90, 0.88, 0.07)
    S(cv, T, vgrad('#5aa0d0', '#2a6a9a', 0.12, 0.88), bv=0.02, gl=0.2, sh=0.45, ol=0.7)
    for (x0, x1) in ((0.10, 0.18), (0.82, 0.90)):                                          # green banks
        D(cv, rect(x0, 0.12, x1, 0.88) * T, '#5a9a3a', ol=0.4)
    ripples(cv, T, [((0.22, 0.22), (0.34, 0.22)), ((0.56, 0.18), (0.70, 0.18))])
    # a small barge waiting upstream
    S(cv, poly([(0.54, 0.34), (0.78, 0.34), (0.75, 0.38), (0.57, 0.38)]), '#4a3020', bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(0.58, 0.31, 0.72, 0.34), '#c8b080', bv=0.004, sh=0.1)
    thin(cv, line([(0.62, 0.34), (0.62, 0.17)], mw(0.010, 0.004)), '#3a2412')
    # the weir: a timber wall across the river with one gap
    wall = sub(rect(0.12, 0.42, 0.88, 0.52), rect(0.44, 0.40, 0.62, 0.54))
    S(cv, wall, vgrad('#a8784a', '#5a3a20', 0.42, 0.52), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#4a2a14', lines([((x, 0.42), (x, 0.52)) for x in np.arange(0.16, 0.88, 0.05) if not 0.43 < x < 0.63], mw(0.008, 0.003)) * 0.7)
    # the rush of water through the gap, fanning out downstream
    rush = poly([(0.44, 0.47), (0.62, 0.47), (0.80, 0.88), (0.30, 0.88)])
    cv.over('#ffffff', blur(rush * T, 0.02) * 0.75)
    cv.add('#ffffff', lines([((0.48, 0.50), (0.40, 0.86)), ((0.53, 0.50), (0.54, 0.86)), ((0.58, 0.50), (0.68, 0.86))], mw(0.014, 0.005)) * T * 0.6)
    # the gate leaf, hinged on the left post and swung half open toward us
    S(cv, rect(0.425, 0.36, 0.45, 0.56), '#4a2a14', bv=0.004, gl=0.3, sh=0.3)
    leaf = poly([(0.445, 0.38), (0.445, 0.55), (0.34, 0.64), (0.34, 0.45)])
    S(cv, leaf, hgrad('#8a5a30', '#c8945a', 0.34, 0.45), bv=0.008, gl=0.4, sh=0.4)
    cv.over('#4a2a14', lines([((0.36, 0.46), (0.36, 0.63)), ((0.40, 0.42), (0.40, 0.60))], mw(0.008, 0.003)) * 0.8)


@tech('medieval')
def hz_tech_windmill_drainage(cv):
    S(cv, poly([(0.08, 0.80), (0.92, 0.80), (0.92, 0.89), (0.08, 0.89)]), '#6a9a3a', bv=0.008, sh=0.3)      # low polder
    dike = poly([(0.50, 0.80), (0.62, 0.60), (0.92, 0.60), (0.92, 0.80)])
    S(cv, dike, vgrad('#7ab04a', '#4a7a2a', 0.60, 0.80), bv=0.012, gl=0.2, sh=0.35)
    canal = rect(0.66, 0.55, 0.92, 0.62)
    S(cv, canal, vgrad(WATER[0], WATER[1], 0.55, 0.62), bv=0.006, gl=0.5, sh=0.1)            # the raised canal
    # the scoop wheel at the mill's foot, throwing water up into the canal
    wheel(cv, 0.58, 0.70, 0.09, col='#6a4424', spokes=8)
    cv.over('#cfeeff', blur(poly([(0.60, 0.60), (0.68, 0.56), (0.72, 0.60), (0.64, 0.66)]), 0.01) * 0.95)
    cv.add('#ffffff', ells([(0.64, 0.585, 0.012, 0.008), (0.68, 0.575, 0.01, 0.007)]) * 0.8)
    # the drainage mill: a tapering thatched body, a cap, four lattice sails
    x, base, h = 0.36, 0.82, 0.48
    body = poly([(x - 0.13, base), (x - 0.075, base - h), (x + 0.075, base - h), (x + 0.13, base)])
    S(cv, body, hgrad('#a87a4a', '#5a3a22', x - 0.13, x + 0.13), bv=0.014, gl=0.2, sh=0.4)
    cv.over('#4a2e18', lines([((x - 0.11 + 0.02 * k, base), (x - 0.065 + 0.012 * k, base - h)) for k in range(12)], mw(0.006, 0.002)) * body * 0.4)
    D(cv, rect(x - 0.03, base - 0.10, x + 0.03, base), '#2a1a10', depth=-1)
    S(cv, union(ell(x, base - h, 0.10, 0.06) * band(-9, base - h + 0.01), rect(x - 0.09, base - h - 0.005, x + 0.09, base - h + 0.02)), '#4a3a2a', bv=0.008, gl=0.3, sh=0.3)
    hub = (x + 0.02, base - h - 0.01)
    for k in range(4):
        a = math.radians(28 + 90 * k)
        L = 0.40
        tip = (hub[0] + L * math.cos(a), hub[1] + L * math.sin(a))
        nx, ny = -math.sin(a), math.cos(a)
        p0 = (hub[0] + (tip[0] - hub[0]) * 0.16, hub[1] + (tip[1] - hub[1]) * 0.16)
        sail = poly([p0, tip, (tip[0] + nx * 0.075, tip[1] + ny * 0.075), (p0[0] + nx * 0.06, p0[1] + ny * 0.06)])
        S(cv, sail, '#efe6cc', bv=0.004, gl=0.25, sh=0.3, ol=0.6)
        cv.over('#6a5030', lines([((p0[0] + (tip[0] - p0[0]) * t, p0[1] + (tip[1] - p0[1]) * t),
                                   (p0[0] + (tip[0] - p0[0]) * t + nx * 0.07, p0[1] + (tip[1] - p0[1]) * t + ny * 0.07)) for t in (0.33, 0.66)],
                                 mw(0.006, 0.002)) * sail * 0.7)
        thin(cv, line([hub, tip], mw(0.012, 0.004)), '#4a3018')
    S(cv, ell(hub[0], hub[1], 0.022), '#3a2a1a', bv=0.004, sh=0.1)


@tech('renaissance')
def hz_tech_river_hydraulics(cv):
    stream = rrect(0.08, 0.44, 0.92, 0.86, 0.05)
    S(cv, stream, vgrad('#6ab4e4', '#1e5a96', 0.44, 0.86), bv=0.02, gl=0.3, sh=0.35, depth=-0.5)
    ripples(cv, stream, [((0.12, 0.50 + 0.07 * k), (0.88, 0.50 + 0.07 * k)) for k in range(6)], a=0.0)
    for k in range(5):                                                                     # streamlines bending round the meter
        y = 0.49 + 0.085 * k
        dy = 0.04 * (1 if y > 0.64 else -1) * max(0, 1 - abs(y - 0.64) / 0.2)
        cv.add('#e8f6ff', curve([(0.10, y), (0.30, y), (0.50, y + dy), (0.72, y + dy), (0.90, y)], mw(0.010, 0.004)) * stream * 0.45)
    S(cv, rect(0.545, 0.10, 0.575, 0.62), vgrad('#e0e4ea', '#6a7078', 0.1, 0.62), bv=0.006, gl=0.7, sh=0.3)     # the wading rod
    S(cv, rect(0.53, 0.52, 0.59, 0.57), '#8a9098', bv=0.006, gl=0.6, sh=0.2)
    body = union(ell(0.56, 0.64, 0.17, 0.055), poly([(0.70, 0.62), (0.84, 0.57), (0.84, 0.71), (0.70, 0.66)]))
    S(cv, body, vgrad('#f4d88a', '#9a6a20', 0.58, 0.70), bv=0.025, gl=0.8, sh=0.35)
    D(cv, rect(0.82, 0.55, 0.86, 0.73), '#b8862a', gl=0.6)                                   # tail vane
    S(cv, rect(0.36, 0.635, 0.40, 0.645), '#8a6a2a', bv=0.003, sh=0.1)                       # propeller shaft and blades
    for (dy, ry) in ((-0.06, 0.06), (0.06, 0.06)):
        S(cv, rot(ell(0.35, 0.64 + dy * 0.8, 0.022, ry), 18 if dy < 0 else -18, 0.35, 0.64 + dy * 0.8), '#e8c060', bv=0.01, gl=0.8, sh=0.25)
    S(cv, ell(0.355, 0.64, 0.02), '#c89a3a', bv=0.006, gl=0.8, sh=0.2)
    cv.add('#a8dcff', body * 0.12)


@tech('renaissance')
def hz_tech_river_regulation(cv):
    land = tile(cv, col='#7aa84a')
    old = bez3((0.36, 0.10), (0.06, 0.34), (1.02, 0.30), (0.62, 0.52), n=40) + bez3((0.62, 0.52), (0.28, 0.70), (0.86, 0.80), (0.62, 0.90), n=30)[1:]
    cv.over('#a8b88a', line(old, 0.11) * land * 0.6)
    D(cv, line(old, 0.065) * land, '#86bcd8', ol=0.45)                                        # the old winding bed, slack and pale
    a, b = (0.36, 0.10), (0.62, 0.90)
    cut = line([a, b], 0.15, round_caps=False)
    S(cv, cut * land, '#a8a49c', bv=0.008, gl=0.4, sh=0.3)                                     # stone-faced banks
    ch = line([a, b], 0.095, round_caps=False)
    D(cv, ch * land, vgrad('#5ab0e8', '#1e60a8', 0.1, 0.9), ol=0.5)
    cv.over('#6a665e', sub(cut, ch) * land * lines([((0.2, y), (0.8, y - 0.02)) for y in np.arange(0.14, 0.9, 0.05)], mw(0.006, 0.002)) * 0.5)
    cv.add('#ffffff', lines([((0.40, 0.22), (0.43, 0.31)), ((0.47, 0.44), (0.50, 0.53)), ((0.54, 0.66), (0.57, 0.75))], mw(0.010, 0.004)) * 0.6)


@tech('industrial')
def hz_tech_steam_dredging(cv):
    water = rect(0.08, 0.72, 0.92, 0.90)
    S(cv, water, vgrad('#7a96aa', '#34506a', 0.72, 0.90), bv=0.01, gl=0.3, sh=0.1, ol=0.4)
    ripples(cv, water, [((0.12, 0.84), (0.30, 0.84)), ((0.60, 0.86), (0.84, 0.86))], a=0.3)
    puffs(cv, [(0.82 + 0.02 * i, 0.26 - 0.06 * i, 0.04 + 0.02 * i) for i in range(4)], col='#c8c4bc', a=0.85)
    S(cv, rect(0.785, 0.30, 0.835, 0.66), vgrad('#3a3a40', '#141418', 0.3, 0.66), bv=0.008, gl=0.4, sh=0.3)   # smokestack
    S(cv, rect(0.66, 0.54, 0.90, 0.68), '#5a4a3e', bv=0.008, gl=0.2, sh=0.3)                   # engine house
    D(cv, rects([(0.70, 0.57, 0.74, 0.61), (0.76, 0.57, 0.80, 0.61)]), '#ffd890')
    S(cv, poly([(0.10, 0.66), (0.92, 0.66), (0.89, 0.77), (0.14, 0.77)]), vgrad('#3a3a40', '#121216', 0.66, 0.77), bv=0.01, gl=0.4, sh=0.3)  # iron hull
    S(cv, union(line([(0.50, 0.66), (0.58, 0.24)], mw(0.016, 0.006)), line([(0.66, 0.66), (0.58, 0.24)], mw(0.016, 0.006)),
                line([(0.53, 0.50), (0.63, 0.50)], mw(0.012, 0.004))), '#2a2a30', bv=0.004, gl=0.4, sh=0.3)          # gantry
    # the bucket ladder from the gantry top down into the water; buckets heaped with mud
    p0, p1 = (0.60, 0.24), (0.14, 0.86)
    S(cv, line([p0, p1], 0.035), '#4a4a52', bv=0.008, gl=0.4, sh=0.35)
    for t in np.linspace(0.05, 0.85, 8):
        x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t
        b = tp([(-0.04, -0.03), (0.04, -0.03), (0.03, 0.02), (-0.03, 0.02)], x - 0.02, y - 0.03, 1.0, 54)
        S(cv, poly(b), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2, ol=0.5)
        if t < 0.7:
            S(cv, ell(x - 0.025, y - 0.05, 0.03, 0.016), '#5a4020', bv=0.006, gl=0.2, sh=0, ol=0.4)
    S(cv, poly([(0.62, 0.27), (0.70, 0.34), (0.72, 0.48), (0.66, 0.48)]), '#6a4a26', bv=0.006, sh=0.2, ol=0.4)     # mud down the chute


@tech('industrial')
def hz_tech_ship_canals(cv):
    cv.add('#d8b878', blur(band(0.38, 0.54), 0.03) * 0.30)
    bank_l = poly([(0.08, 0.52), (0.47, 0.52), (0.26, 0.90), (0.08, 0.90)])
    bank_r = poly([(0.53, 0.52), (0.92, 0.52), (0.92, 0.90), (0.74, 0.90)])
    for m in (bank_l, bank_r):
        S(cv, m, vgrad('#ecd28e', '#c09a50', 0.52, 0.90), bv=0.012, gl=0.2, sh=0.35)
        tex(cv, m, 0.2, 60)
    canal = poly([(0.47, 0.52), (0.53, 0.52), (0.74, 0.90), (0.26, 0.90)])
    S(cv, canal, vgrad('#7adcd4', '#1a8a90', 0.52, 0.90), bv=0.006, gl=0.5, sh=0.0, ol=0.5)
    # the steamer, bow on: black hull, white upperworks, buff funnel, a white bow wave
    cv.over('#ffffff', blur(union(ell(0.40, 0.86, 0.06, 0.018), ell(0.60, 0.86, 0.06, 0.018)), 0.006) * 0.85)
    hull = poly([(0.35, 0.58), (0.65, 0.58), (0.62, 0.78), (0.50, 0.87), (0.38, 0.78)])
    S(cv, hull, hgrad('#2a2a30', '#0e0e12', 0.35, 0.65), bv=0.02, gl=0.6, sh=0.35)
    D(cv, poly([(0.36, 0.63), (0.64, 0.63), (0.635, 0.655), (0.365, 0.655)]), '#c8342a')
    D(cv, ells([(0.43, 0.66, 0.012, 0.012), (0.57, 0.66, 0.012, 0.012)]), '#5a5a60')
    S(cv, rect(0.39, 0.46, 0.61, 0.58), vgrad('#ffffff', '#c8c8c4', 0.46, 0.58), bv=0.008, gl=0.4, sh=0.3)
    D(cv, rects([(0.41 + 0.04 * k, 0.49, 0.43 + 0.04 * k, 0.52) for k in range(5)]), '#2a3a4a')
    S(cv, rect(0.465, 0.30, 0.535, 0.46), vgrad('#e8b04a', '#a06a1a', 0.3, 0.46), bv=0.01, gl=0.5, sh=0.3)
    D(cv, rect(0.465, 0.30, 0.535, 0.33), '#1a1a1a')
    puffs(cv, [(0.52 + 0.03 * i, 0.26 - 0.04 * i, 0.03 + 0.012 * i) for i in range(3)], col='#d8d4cc', a=0.8)


@tech('industrial')
def hz_tech_perennial_irrigation(cv):
    river = poly([(0.08, 0.30), (0.92, 0.30), (0.92, 0.64), (0.08, 0.64)])
    S(cv, river, vgrad('#7ab8e0', '#2a6aa0', 0.30, 0.64), bv=0.01, gl=0.4, sh=0.2)
    ripples(cv, river, [((0.14, 0.35), (0.30, 0.35)), ((0.56, 0.33), (0.76, 0.33))], a=0.4)
    # the barrage: a long low bridge of sandstone arches, white water below every arch
    top, bot = 0.40, 0.58
    S(cv, rect(0.06, top, 0.94, bot), vgrad('#ecc48a', '#a8763e', top, bot), bv=0.012, gl=0.3, sh=0.4)
    S(cv, rect(0.05, top - 0.04, 0.95, top + 0.01), '#f0d4a0', bv=0.008, gl=0.4, sh=0.3)          # parapet road
    for k in range(7):
        x = 0.12 + k * 0.127
        a = union(rect(x - 0.042, top + 0.07, x + 0.042, bot), ell(x, top + 0.07, 0.042, 0.04))
        D(cv, a, '#1e2a3a', depth=-1)
        cv.over('#ffffff', blur(rect(x - 0.035, bot - 0.035, x + 0.035, bot + 0.02), 0.006) * 0.85)
        if k < 6:
            S(cv, rect(x + 0.052, top + 0.02, x + 0.075, bot + 0.01), '#d8a868', bv=0.004, gl=0.3, sh=0.1)
    cv.over('#ffffff', blur(band(0.585, 0.625) * rect(0.08, 0, 0.92, 1), 0.01) * 0.6)
    field = poly([(0.08, 0.66), (0.92, 0.66), (0.92, 0.90), (0.08, 0.90)])
    S(cv, field, vgrad('#7ad04a', '#3a8a2a', 0.66, 0.90), bv=0.012, gl=0.2, sh=0.35)
    cv.over('#2e6a1e', lines([((0.08, y), (0.92, y)) for y in (0.71, 0.76, 0.81, 0.86)], mw(0.008, 0.003)) * field * 0.6)
    D(cv, rect(0.54, 0.66, 0.58, 0.90), '#4a9ad0')                                             # the feeder canal


@tech('atomic')
def hz_tech_soil_mechanics(cv):
    S(cv, rrect(0.18, 0.80, 0.82, 0.88, 0.02), vgrad('#c8ccd4', '#5a6068', 0.80, 0.88), bv=0.012, gl=0.6, sh=0.4)   # base plate
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.02, 0.14, x + 0.02, 0.81), hgrad('#e4e8ee', '#6a7078', x - 0.02, x + 0.02), bv=0.008, gl=0.7, sh=0.35)
    S(cv, rrect(0.16, 0.12, 0.84, 0.19, 0.02), vgrad('#d8dce4', '#6a7078', 0.12, 0.19), bv=0.01, gl=0.6, sh=0.35)   # crossbar
    S(cv, rect(0.47, 0.19, 0.53, 0.40), hgrad('#f0f2f6', '#7a8088', 0.47, 0.53), bv=0.006, gl=0.8, sh=0.3)        # loading ram
    for k, w in enumerate((0.15, 0.13, 0.11)):                                              # the weights pressing down
        y = 0.355 - 0.045 * k
        S(cv, rrect(0.5 - w, y - 0.02, 0.5 + w, y + 0.022, 0.01), vgrad('#5a5e66', '#1e2024', y - 0.02, y + 0.022), bv=0.01, gl=0.6, sh=0.3)
    # the glass cylinder of layered soil
    gx0, gx1, gy0, gy1 = 0.34, 0.66, 0.42, 0.80
    S(cv, rect(gx0 - 0.03, gy0 - 0.03, gx1 + 0.03, gy0 + 0.005), '#8a9098', bv=0.006, gl=0.6, sh=0.3)
    for (y0, y1, col) in ((0.43, 0.52, '#c89a5a'), (0.52, 0.60, '#7a5430'), (0.60, 0.69, '#b07a40'), (0.69, 0.80, '#4a3420')):
        cv.over(col, rect(gx0, y0, gx1, y1))
        tex(cv, rect(gx0, y0, gx1, y1), 0.25, 70)
    specks(cv, rect(gx0, 0.60, gx1, 0.69), 18, 0.008, '#e0c890', 0.8)
    S(cv, rect(gx0, gy0, gx1, gy1), '#d8f0ff', bv=0.02, gl=0.9, sh=0.3, depth=0.4, ol=0.6)
    cv.add('#ffffff', blur(rect(gx0 + 0.03, gy0 + 0.01, gx0 + 0.06, gy1 - 0.01), 0.006) * 0.5)
    for (y0, y1, col) in ((0.43, 0.52, '#c89a5a'), (0.52, 0.60, '#7a5430'), (0.60, 0.69, '#b07a40'), (0.69, 0.80, '#4a3420')):
        cv.over(col, rect(gx0 + 0.07, y0, gx1 - 0.015, y1) * 0.85)
    cv.over('#2a1a0e', lines([((gx0 + 0.07, y), (gx1 - 0.015, y)) for y in (0.52, 0.60, 0.69)], mw(0.006, 0.002)) * 0.5)


@tech('atomic')
def hz_tech_river_basin_planning(cv):
    S(cv, rrect(0.10, 0.14, 0.90, 0.44, 0.05), vgrad('#8ac8ec', '#2a6ab0', 0.14, 0.44), bv=0.01, gl=0.4, sh=0.2)   # the lake
    ripples(cv, rect(0.1, 0.14, 0.9, 0.4), [((0.30, 0.22), (0.46, 0.22)), ((0.56, 0.28), (0.72, 0.28))], a=0.4)
    for pts in ([(0.08, 0.22), (0.22, 0.26), (0.30, 0.42), (0.40, 0.86), (0.08, 0.86)],
                [(0.92, 0.20), (0.78, 0.26), (0.70, 0.42), (0.60, 0.86), (0.92, 0.86)]):
        m = blob(pts)
        S(cv, m, vgrad('#7ab84a', '#2e6a2a', 0.2, 0.86), bv=0.02, gl=0.15, sh=0.35)
        tex(cv, m, 0.3, 40)
    crest = bez((0.24, 0.40), (0.50, 0.33), (0.76, 0.40), 24)
    foot = bez((0.39, 0.76), (0.50, 0.73), (0.61, 0.76), 12)
    dam = poly(crest + foot[::-1])
    S(cv, dam, hgrad('#f2f0ea', '#8a8882', 0.30, 0.70), bv=0.02, gl=0.5, sh=0.4)
    for t in (0.25, 0.5, 0.75):                                                             # lift lines, curving with the arch
        cv.over('#7a7872', curve([(0.24 + 0.15 * t, 0.40 + 0.36 * t), (0.50, 0.33 + 0.40 * t), (0.76 - 0.15 * t, 0.40 + 0.36 * t)], mw(0.006, 0.002)) * dam * 0.5)
    S(cv, line(crest, mw(0.03, 0.012)), '#fbfaf6', bv=0.006, gl=0.5, sh=0.3)                 # crest road
    for x in (0.46, 0.54):                                                                    # outlet jets at the foot
        cv.over('#ffffff', blur(poly([(x - 0.012, 0.66), (x + 0.012, 0.66), (x + 0.03, 0.80), (x - 0.03, 0.80)]), 0.008) * 0.85)
    S(cv, rect(0.40, 0.76, 0.60, 0.84), '#c8c4b8', bv=0.008, gl=0.4, sh=0.35)                   # powerhouse
    D(cv, rects([(0.43 + 0.05 * k, 0.785, 0.46 + 0.05 * k, 0.815) for k in range(3)]), '#2a3a4a')
    a1, b1 = pylon(cv, 0.73, 0.88, 0.22)
    a2, b2 = pylon(cv, 0.87, 0.76, 0.14)
    for (p, q) in (((0.58, 0.77), a1), (b1, a2), (a2, (0.95, 0.60))):
        cv.over('#2a2a30', curve([p, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.02), q], mw(0.006, 0.002)) * 0.9)


@tech('atomic')
def hz_tech_desert_reclamation(cv):
    ground = blob([(0.08, 0.60), (0.30, 0.52), (0.70, 0.52), (0.92, 0.60), (0.92, 0.86), (0.50, 0.90), (0.08, 0.86)])
    S(cv, ground, vgrad('#f2d48a', '#b8904a', 0.52, 0.88), bv=0.02, gl=0.2, sh=0.45)
    tex(cv, ground, 0.2, 50)
    cracks = [[(0.16, 0.66), (0.26, 0.70), (0.30, 0.80)], [(0.26, 0.70), (0.40, 0.66)], [(0.62, 0.74), (0.74, 0.70), (0.84, 0.76)],
              [(0.74, 0.70), (0.76, 0.60)], [(0.40, 0.82), (0.52, 0.86)], [(0.20, 0.58), (0.24, 0.64)]]
    cv.over('#7a5a2a', union(*[line(c, mw(0.010, 0.004)) for c in cracks]) * ground * 0.8)
    S(cv, line([(0.06, 0.70), (0.94, 0.66)], mw(0.028, 0.010)), '#1e1e22', bv=0.006, gl=0.7, sh=0.35)   # the drip line
    S(cv, ell(0.40, 0.687, 0.022, 0.018), '#2a2a30', bv=0.004, gl=0.6, sh=0.2)                   # the emitter and its drop
    S(cv, union(ell(0.40, 0.745, 0.022), poly([(0.38, 0.74), (0.40, 0.70), (0.42, 0.74)])), '#9ad8ff', bv=0.01, gl=0.9, sh=0.2)
    cv.glow(ell(0.40, 0.745, 0.02), '#d8f4ff', 0.03, 0.6)
    cv.add('#ffffff', ell(0.393, 0.738, 0.007))
    cv.over('#8a6a34', ell(0.56, 0.68, 0.06, 0.02) * 0.5)
    S(cv, taper([(0.56, 0.68), (0.555, 0.52), (0.56, 0.40)], 0.022, 0.014), '#4a9a2a', bv=0.006, gl=0.4, sh=0.3)   # the seedling
    S(cv, lens(0.47, 0.40, 0.20, 0.085, 25), vgrad('#9ae05a', '#3a8a2a', 0.32, 0.46), bv=0.02, gl=0.5, sh=0.35)
    S(cv, lens(0.65, 0.34, 0.22, 0.09, -30), vgrad('#a8e86a', '#3a8a2a', 0.26, 0.42), bv=0.02, gl=0.5, sh=0.35)
    cv.over('#2e6a1e', union(line([(0.56, 0.42), (0.40, 0.37)], mw(0.006, 0.002)), line([(0.56, 0.40), (0.74, 0.29)], mw(0.006, 0.002))) * 0.6)


@tech('atomic')
def hz_tech_building_with_nature(cv):
    # art fix r12: the sand-engine hook read as a horn (and repeated the Sand Motor wonder): now the principle itself -
    # a dune built of sea sand and held by planted marram grass, a wave laying sand at its foot
    T = rrect(0.10, 0.11, 0.90, 0.89, 0.07)
    S(cv, T, vgrad('#a8d4f0', '#e8f0f0', 0.11, 0.60), bv=0.02, gl=0.2, sh=0.45, ol=0.7)                   # sky
    sea = poly([(0.10, 0.56), (0.36, 0.60), (0.62, 0.89), (0.10, 0.89)])
    S(cv, sea * T, vgrad('#3a90c0', '#14507e', 0.56, 0.89), bv=0.01, gl=0.4, sh=0.2)
    dune = blob([(0.28, 0.70), (0.42, 0.50), (0.58, 0.36), (0.74, 0.34), (0.90, 0.44), (0.90, 0.89), (0.56, 0.89), (0.40, 0.76)])
    S(cv, dune * T, vgrad('#fbe8b8', '#c8a468', 0.34, 0.89), bv=0.02, gl=0.35, sh=0.35, ol=0.7)
    cv.over('#b08a50', lines([((0.48, 0.66), (0.62, 0.58)), ((0.56, 0.74), (0.72, 0.64)), ((0.50, 0.58), (0.60, 0.50))], mw(0.007, 0.003)) * dune * 0.45)
    # the wave breaking on the foot of the dune: a curl of white foam
    lace = curve([(0.28, 0.68), (0.33, 0.66), (0.37, 0.71), (0.42, 0.74), (0.46, 0.80), (0.52, 0.84), (0.56, 0.90)], mw(0.035, 0.014))
    S(cv, lace * T, '#f4fbff', bv=0.008, gl=0.6, sh=0.15)                                               # foam on the dune foot
    for k, (y0, x1) in enumerate(((0.64, 0.26), (0.72, 0.34), (0.80, 0.40))):
        S(cv, curve([(0.11, y0 + 0.02), (0.16, y0 - 0.01), (0.22, y0 + 0.01), (x1, y0 - 0.01)], mw(0.020, 0.008)) * sea * T,
          '#e8f6ff', bv=0.005, gl=0.5, sh=0.1)                                                           # wave crests running in
    # marram tufts along the crest: fans of tapered blades
    for (x, y, s) in ((0.52, 0.48, 0.13), (0.66, 0.37, 0.16), (0.80, 0.40, 0.14), (0.44, 0.60, 0.10)):
        blades = union(*[taper([(x + dx * s * 0.25, y), (x + dx * s * 0.7, y - s * 0.55), (x + dx * s * 1.2, y - s * (0.95 - abs(dx) * 0.25))],
                               s * 0.13, s * 0.02) for dx in (-0.9, -0.45, 0.0, 0.45, 0.9)])
        S(cv, blades * T, vgrad('#a8d860', '#3a7a2a', y - s, y), bv=0.005, gl=0.4, sh=0.3)


@tech('atomic')
def hz_tech_comparative_planetology(cv):
    for (x, y, r, body) in ((0.21, 0.52, 0.12, 'venus'), (0.50, 0.50, 0.15, 'earth'), (0.79, 0.52, 0.10, 'mars')):
        K.planet(cv, x, y, r, body)
    cv.add('#a8c8ff', line([(0.10, 0.76), (0.90, 0.76)], mw(0.010, 0.003)) * 0.35)
    for x in (0.21, 0.50, 0.79):
        cv.add('#a8c8ff', line([(x, 0.72), (x, 0.80)], mw(0.010, 0.003)) * 0.35)


@tech('atomic')
def hz_tech_albedo_modification(cv):
    cx, cy, r = 0.50, 0.55, 0.35
    K.planet(cv, cx, cy, r, 'mars')
    disc = ell(cx, cy, r)
    cap = ell(cx - r * 0.05, cy - r * 0.66, r * 0.66, r * 0.42) * disc
    S(cv, cap, rgrad(cx - r * 0.3, cy - r * 0.9, r * 0.9, '#ffffff', '#c8d8e4'), bv=0.03, gl=0.6, sh=0.15, ol=0.4)
    streak = blob([(cx + r * 0.05, cy - r * 0.46), (cx + r * 0.30, cy - r * 0.62), (cx + r * 0.55, cy - r * 0.62), (cx + r * 0.52, cy - r * 0.48),
                   (cx + r * 0.25, cy - r * 0.34), (cx + r * 0.02, cy - r * 0.32)])
    cv.over('#2a2220', streak * cap * 0.9)
    tex(cv, streak * cap, 0.5, 80)
    cv.mul(blur(sub(disc, shift(ell(cx, cy, r * 1.02), -0.07, -0.08)), 0.03), 0.55)


@tech('information')
def hz_tech_planetary_quarantine(cv):
    K.planet(cv, 0.5, 1.45, 0.75, 'mars')
    shell = ell(0.50, 0.50, 0.30, 0.32)
    cv.over('#cfe8ff', shell * 0.12)
    lander(cv, 0.50, 0.50, 0.40)
    cv.add('#e8f6ff', ring(0.50, 0.50, 0.30, 0.32, mw(0.018, 0.006)) * 0.85)
    cv.add('#ffffff', arc(0.50, 0.50, 0.25, 0.27, 200, 250, mw(0.022, 0.008)) * 0.8)
    cv.add('#ffffff', ell(0.36, 0.33, 0.035, 0.02) * 0.6)
    cv.glow(ring(0.50, 0.50, 0.30, 0.32, 0.006), '#9ad0ff', 0.03, 0.4)
    S(cv, rect(0.20, 0.79, 0.80, 0.83), '#9aa0a8', bv=0.006, gl=0.5, sh=0.35)               # the seal ring the shell sits on


@tech('transhuman', field='mars', horizon=0.66)
def hz_tech_super_greenhouse_gases(cv):
    cv.over('#f4c898', blur(band(0.0, 0.66), 0.02) * 0.35)
    plume = Z()
    for i in range(8):
        plume = union(plume, ell(0.52 + 0.045 * i, 0.30 - 0.03 * i, 0.06 + 0.022 * i, 0.05 + 0.014 * i, soft=2.5))
    cv.over('#9a6ad8', plume * 0.8)
    cv.add('#e8d0ff', plume * ell(0.6, 0.15, 0.3, 0.12, soft=6) * 0.3)
    S(cv, poly([(0.36, 0.84), (0.42, 0.38), (0.62, 0.38), (0.68, 0.84)]), hgrad('#c8ccd2', '#5a5e66', 0.36, 0.68), bv=0.02, gl=0.6, sh=0.45)   # squat stack
    S(cv, rect(0.40, 0.34, 0.64, 0.40), '#7a7e86', bv=0.008, gl=0.5, sh=0.3)
    D(cv, rects([(0.39, 0.52, 0.65, 0.55), (0.375, 0.68, 0.665, 0.71)]), '#c84a2a')
    S(cv, rect(0.14, 0.74, 0.40, 0.86), '#8a8e96', bv=0.01, gl=0.4, sh=0.35)                 # works shed
    S(cv, rect(0.66, 0.76, 0.88, 0.86), '#8a8e96', bv=0.01, gl=0.4, sh=0.35)


@tech('transhuman')
def hz_tech_solid_state_greenhouse(cv):
    # a block of Martian ground, cut away so that the shoots beneath the slab show
    top = poly([(0.10, 0.48), (0.50, 0.32), (0.90, 0.48), (0.50, 0.64)])
    left = poly([(0.10, 0.48), (0.50, 0.64), (0.50, 0.86), (0.10, 0.70)])
    right = poly([(0.50, 0.64), (0.90, 0.48), (0.90, 0.70), (0.50, 0.86)])
    S(cv, union(top, left, right), '#a85a34', bv=0.0, sh=0.5, ol=0.7)
    cv.over('#c46a3a', top)
    cv.over('#8a4426', left)
    cv.over('#6a321c', right)
    tex(cv, union(left, right), 0.3, 50)
    cv.over('#3a1e10', lines([((0.10, 0.56), (0.50, 0.72)), ((0.50, 0.72), (0.90, 0.56))], mw(0.008, 0.003)) * 0.5)
    for (x, y) in ((0.34, 0.47), (0.42, 0.44), (0.50, 0.48), (0.58, 0.45), (0.66, 0.49), (0.46, 0.53), (0.56, 0.54), (0.38, 0.52), (0.62, 0.42)):
        S(cv, union(lens(x - 0.012, y - 0.02, 0.05, 0.018, 70), lens(x + 0.012, y - 0.02, 0.05, 0.018, 110)), '#5ac83a', bv=0.006, gl=0.4, sh=0.2, ol=0.4)
    slab = poly([(0.22, 0.40), (0.50, 0.28), (0.78, 0.40), (0.50, 0.52)])
    cv.over('#cfeeff', slab * 0.45)
    cv.add('#ffffff', sub(slab, shift(slab, 0.0, 0.012)) * 0.6)
    cv.add('#a8e0ff', line([(0.22, 0.40), (0.50, 0.52), (0.78, 0.40)], mw(0.012, 0.004)) * 0.8)
    cv.add('#ffffff', line([(0.30, 0.38), (0.50, 0.30)], mw(0.010, 0.004)) * 0.6)
    D(cv, union(rect(0.215, 0.40, 0.225, 0.47), rect(0.775, 0.40, 0.785, 0.47), rect(0.495, 0.52, 0.505, 0.60)), '#cfd8e0', ol=0.3)



@tech('transhuman', field='field')
def hz_tech_soil_genesis(cv):
    rock = poly([(0.12, 0.76), (0.18, 0.50), (0.36, 0.34), (0.56, 0.36), (0.56, 0.84), (0.20, 0.84)])
    half = poly([(0.62, 0.40), (0.80, 0.46), (0.90, 0.66), (0.86, 0.84), (0.64, 0.84)])
    S(cv, half, vgrad('#c06a3e', '#5a2614', 0.40, 0.84), bv=0.03, gl=0.3, sh=0.5)
    D(cv, poly([(0.62, 0.40), (0.70, 0.44), (0.72, 0.84), (0.64, 0.84)]), '#e8a070', gl=0.4)      # its fresh broken face
    S(cv, rock, vgrad('#d0784a', '#6a2e18', 0.34, 0.84), bv=0.04, gl=0.3, sh=0.5)
    tex(cv, union(rock, half), 0.25, 40)
    moss = union(blobm(0.34, 0.42, 0.14, 0.07, cv.rng, 0.3, 11), blobm(0.20, 0.56, 0.07, 0.07, cv.rng, 0.3, 9))
    S(cv, moss * rock, vgrad('#9ae05a', '#2e7a22', 0.34, 0.62), bv=0.02, gl=0.3, sh=0.15, ol=0.35)
    specks(cv, moss * rock, 30, 0.010, '#c8f08a', 0.7)
    lich = union(blobm(0.80, 0.62, 0.05, 0.04, cv.rng, 0.35, 9), blobm(0.38, 0.68, 0.06, 0.035, cv.rng, 0.35, 9))
    S(cv, lich * union(rock, half), '#a8b498', bv=0.008, gl=0.2, sh=0.1, ol=0.3)
    specks(cv, lich * union(rock, half), 16, 0.008, '#d8e0c8', 0.8)
    for (x, y, r) in ((0.30, 0.88, 0.018), (0.40, 0.90, 0.014), (0.62, 0.89, 0.016), (0.74, 0.88, 0.012), (0.50, 0.91, 0.012), (0.20, 0.87, 0.012)):
        S(cv, ell(x, y, r * 1.2, r), '#3a2416', bv=0.006, gl=0.3, sh=0.3, ol=0.4)


@tech('stellar')
def hz_tech_artificial_lunar_atmosphere(cv):
    cx, cy, r = 0.30, 0.84, 0.66
    glow = sub(ell(cx, cy, r + 0.07), ell(cx, cy, r))
    cv.add('#5ab0ff', blur(glow, 0.03) * 0.8)
    cv.add('#c8ecff', blur(sub(ell(cx, cy, r + 0.025), ell(cx, cy, r)), 0.008) * 0.9)
    K.planet(cv, cx, cy, r, 'moon')
    cv.add('#a8d8ff', blur(sub(ell(cx, cy, r + 0.004), ell(cx + 0.03, cy + 0.03, r)), 0.02) * 0.6)
    cv.glow(sub(ell(cx, cy, r + 0.012), ell(cx, cy, r)), '#7ac8ff', 0.04, 0.6)


@tech('stellar')
def hz_tech_atmospheric_freeze_out(cv):
    px, py, pr = 0.62, 0.56, 0.32
    K.planet(cv, px, py, pr, 'venus')
    disc = ell(px, py, pr)
    night = disc * np.clip((XN - (px + 0.02)) / 0.12, 0, 1)
    cv.over('#4a4a5a', night * 0.6)
    frost = night * np.clip(noise(cv.rng, 18, 3) * 1.6 - 0.2, 0, 1)
    cv.over('#f4f8ff', frost * 0.85)
    sx, sy, sr = 0.28, 0.40, 0.21                                                             # the sunshade, sunlit rim
    S(cv, ell(sx, sy, sr, sr * 0.92), rgrad(sx - 0.05, sy - 0.05, sr * 1.4, '#3a3a46', '#0a0a10'), bv=0.02, gl=0.6, sh=0.4, ol=0.7)
    cv.add('#ffe8a0', arc(sx, sy, sr, sr * 0.92, 150, 290, mw(0.014, 0.005)) * 0.9)
    cv.over('#5a5a6a', union(line([(sx - sr, sy), (sx + sr, sy)], mw(0.006, 0.002)), line([(sx, sy - sr * 0.9), (sx, sy + sr * 0.9)], mw(0.006, 0.002))) * 0.6)


if __name__ == '__main__':
    run('icons_r12_kt', ICONS, 'r12_kt', procs=4)
