"""Round 14 "Cavalcade" - thread JY "the Type": 4 technology icons, 10 building icons, 2 World Wonders and the capstone
(icon + splash from one scene each), of content/r14/staging/JY/_work/art_JY.tsv. Painter r14-art-t5, 2026-12-06.
House rule for this thread: type is shown as metal (punches, sorts, matrices, slugs, presses); letterforms appear only
as small mirrored relief shapes on metal; printed matter is bars and dashes, never readable.

    python icons_r14_jy.py [ids] --procs 4                                                         -> out/r14_jy/icon
    $env:PAINT_MODE='splash'; python icons_r14_jy.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jy/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                     # noqa: F401
from icons_r11_wm import figure, tex, smoke                                      # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
OAK, OAK_D, IRONB, SILVER, CREAM, INK = '#7a5232', '#4a2e1a', '#2a2c32', '#c8ced8', '#efe6cc', '#1e1c1e'


# ===================================================================================== helpers
def R(x0, y0, x1, y1):
    """rect that accepts its corners in any order (rect() fails when x0 > x1)."""
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def glyph_m(cx, cy, s, kind=0, mirror=True):
    """mask: an INVENTED relief stroke, height s, mirrored as on a punch or a sort. These four shapes belong to no
    alphabet and are not digits: 1 the swash with ball terminals (the punchcutting flourish), 0 a solid bowl with a
    curling tail, 3 a crescent hook with a ball, else a slanted calligraphic wedge with a dot beside its head."""
    k = -1 if mirror else 1
    t = s * 0.15
    if kind == 1:       # a swash with ball terminals
        pts = bez3((cx - k * s * 0.24, cy + s * 0.36), (cx + k * s * 0.40, cy + s * 0.30), (cx - k * s * 0.40, cy - s * 0.30), (cx + k * s * 0.24, cy - s * 0.36), 16)
        return union(line(pts, t), ell(pts[0][0], pts[0][1], t * 0.8), ell(pts[-1][0], pts[-1][1], t * 0.8))
    if kind == 0:       # a solid bowl lying low with a long tapering tail that waves out sideways (a tadpole stroke)
        bowl = ell(cx - k * s * 0.26, cy + s * 0.10, s * 0.17, s * 0.15)
        pts = bez3((cx - k * s * 0.14, cy + s * 0.04), (cx + k * s * 0.06, cy - s * 0.22), (cx + k * s * 0.24, cy + s * 0.30), (cx + k * s * 0.48, cy - s * 0.10), 14)
        taper = [line(pts[i:i + 2], t * (1.1 - 0.7 * i / len(pts))) for i in range(len(pts) - 1)]
        return union(bowl, *taper)
    if kind == 3:       # a crescent arching like a brow, thick in the middle, a ball under one tip
        moon = sub(ell(cx, cy + s * 0.08, s * 0.44, s * 0.30), ell(cx, cy + s * 0.22, s * 0.40, s * 0.28))
        return union(moon, ell(cx + k * s * 0.40, cy + s * 0.26, t * 0.8, t * 0.8))
    # a calligraphic wedge lying at a slant (thick head, hairline tail) and a dot under its head
    wedge = poly([(cx - k * s * 0.42, cy - s * 0.10), (cx - k * s * 0.30, cy - s * 0.28), (cx + k * s * 0.44, cy + s * 0.18)])
    return union(wedge, ell(cx - k * s * 0.30, cy + s * 0.20, t * 0.8))


GLYPH_ROW = (0, 1, 3, 1, 2, 3, 1, 0, 2)


def relief(cx, cy, s, kind, mirror=True):
    """glyph_m for a ROW of reliefs: the swash is laid on its side there, so that next to the other strokes it is a
    flourish and not an S or a 2."""
    g = glyph_m(cx, cy, s, kind, mirror)
    return rot(g, 62 if mirror else -62, cx, cy) if kind == 1 else g


def print_rows(cv, x0, x1, y0, y1, n, col=INK, a=0.75, w=None, rng_off=0):
    """Rows of dashes standing for print (never letters)."""
    segs = []
    for i, y in enumerate(np.linspace(y0, y1, n)):
        x = x0
        j = 0
        while x < x1 - 0.01:
            L = min(x1 - x, 0.03 + 0.05 * (((i * 7 + j * 3 + rng_off) % 5) / 4.0))
            segs.append(((x, y), (x + L, y)))
            x += L + 0.012
            j += 1
    cv.over(col, lines(segs, w or mw(0.008, 0.003)) * a)


def sort_(cv, cx, base, w, h, col=SILVER, kind=0, face=True):
    """One type sort standing upright, seen from the front and a little above: body with its nick, top face with a
    mirrored relief."""
    d = w * 0.45
    S(cv, R(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(col, 0.1), darken(col, 0.25), base - h, base), bv=0.006, gl=0.35, sh=0.3)
    D(cv, R(cx - w / 2, base - h * 0.32, cx + w / 2, base - h * 0.27), darken(col, 0.35), bv=0.002)
    S(cv, poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w / 2 + d * 0.5, base - h - d), (cx - w / 2 + d * 0.5, base - h - d)]),
      lighten(col, 0.2), bv=0.004, gl=0.5, sh=0.1)
    if face:
        g = relief(cx + d * 0.25, base - h - d * 0.5, d * 0.8, kind)
        D(cv, g, darken(col, 0.45), bv=0.002, ol=0.2)


def sorts_heap(cv, x0, x1, base, n, s=0.035, col=SILVER):
    """A heap of loose sorts: small bright bars at random angles."""
    rng = cv.rng
    for i in range(n):
        u = rng.random()
        x = x0 + (x1 - x0) * u
        hh = (1 - abs(u - 0.5) * 2) * 0.10
        y = base - hh * rng.random()
        ang = rng.uniform(-80, 80)
        m = rot(R(x - s * 0.35, y - s, x + s * 0.35, y), ang, x, y - s / 2)
        S(cv, m, mix(col, '#ffffff', 0.25 * rng.random()), bv=0.004, gl=0.6, sh=0.25, ol=0.45)


def wood_press(cv, cx, base, s, wood=OAK, bar_side=1, sheet=None):
    """A wooden common hand press: two cheeks, head, screw, platen, the bar, carriage and tympan."""
    w = s * 0.62
    x0, x1 = cx - w / 2, cx + w / 2
    cw = s * 0.08
    for x in (x0, x1 - cw):
        S(cv, R(x, base - s, x + cw, base), vgrad(lighten(wood, 0.1), darken(wood, 0.25), base - s, base), bv=0.008, gl=0.2, sh=0.3)
    S(cv, R(x0 - s * 0.03, base - s * 0.92, x1 + s * 0.03, base - s * 0.80), lighten(wood, 0.05), bv=0.008, gl=0.25, sh=0.3)
    S(cv, R(x0 - s * 0.02, base - s * 1.04, x1 + s * 0.02, base - s * 0.97), darken(wood, 0.1), bv=0.006, gl=0.2, sh=0.25)
    S(cv, R(cx - s * 0.025, base - s * 0.80, cx + s * 0.025, base - s * 0.58), '#5a5e66', bv=0.006, gl=0.5, sh=0.2)
    S(cv, R(cx - w * 0.32, base - s * 0.58, cx + w * 0.32, base - s * 0.52), '#6a6e76', bv=0.006, gl=0.5, sh=0.25)
    limb(cv, [(cx + s * 0.01 * bar_side, base - s * 0.66), (cx + bar_side * s * 0.30, base - s * 0.70), (cx + bar_side * s * 0.46, base - s * 0.62)],
         mw(0.016, 0.007), '#3a3c42')
    S(cv, R(x0 - s * 0.20, base - s * 0.46, x1 + s * 0.20, base - s * 0.40), darken(wood, 0.05), bv=0.006, gl=0.2, sh=0.3)
    S(cv, R(x0 - s * 0.16, base - s * 0.50, cx + w * 0.30, base - s * 0.46), '#d8d0b8', bv=0.004, gl=0.2, sh=0.15)
    S(cv, R(x0 + cw, base - s * 0.22, x1 - cw, base - s * 0.17), darken(wood, 0.15), bv=0.004, sh=0.2)
    if sheet:
        S(cv, poly([(x0 - s * 0.20, base - s * 0.46), (x0 - s * 0.38, base - s * 0.78), (x0 - s * 0.24, base - s * 0.80), (x0 - s * 0.10, base - s * 0.46)]),
          sheet, bv=0.004, gl=0.2, sh=0.2)


def fleur_m(cx, cy, s):
    """mask: a heraldic lily (three petals and a band), height s."""
    mid = poly([(cx, cy - s * 0.5), (cx + s * 0.10, cy - s * 0.25), (cx + s * 0.06, cy + s * 0.05), (cx - s * 0.06, cy + s * 0.05), (cx - s * 0.10, cy - s * 0.25)])
    lp = []
    for k in (-1, 1):
        lp.append(line(bez3((cx + k * s * 0.05, cy + s * 0.02), (cx + k * s * 0.42, cy - s * 0.05), (cx + k * s * 0.40, cy - s * 0.38),
                            (cx + k * s * 0.22, cy - s * 0.26), 10), s * 0.10))
        lp.append(poly([(cx + k * s * 0.03, cy + s * 0.12), (cx + k * s * 0.10, cy + s * 0.48), (cx + k * s * 0.22, cy + s * 0.42)]))
    band_ = R(cx - s * 0.22, cy + s * 0.06, cx + s * 0.22, cy + s * 0.15)
    return union(mid, band_, *lp)


def lit_window(cv, x0, y0, x1, y1, lead=False, frame='#3a2a1a', sky='#cfe2ee'):
    S(cv, R(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012), frame, bv=0.006, sh=0.3)
    cv.over(vgrad(lighten(sky, 0.3), sky, y0, y1), R(x0, y0, x1, y1))
    if lead:
        segs = []
        for t in np.arange(-1.0, 1.0, 0.045):
            segs.append(((x0 + t * (y1 - y0), y0), (x0 + (t + 1) * (y1 - y0), y1)))
            segs.append(((x0 + (t + 1) * (y1 - y0), y0), (x0 + t * (y1 - y0), y1)))
        cv.over('#4a4a50', lines(segs, mw(0.004, 0.0018)) * R(x0, y0, x1, y1) * 0.8)
    D(cv, union(R((x0 + x1) / 2 - 0.006, y0, (x0 + x1) / 2 + 0.006, y1), R(x0, (y0 + y1) / 2 - 0.006, x1, (y0 + y1) / 2 + 0.006)), frame, bv=0.003)


# ===================================================================================== technologies
@tech('renaissance')
def hz_tech_punchcutting(cv):
    # the copper matrix bar, the struck letter sunk in its polished well
    S(cv, poly(tp([(-0.5, -0.13), (0.5, -0.13), (0.5, 0.13), (-0.5, 0.13)], 0.44, 0.75, 0.66, 8)),
      vgrad('#f0aa78', '#9a5228', 0.64, 0.86), bv=0.025, gl=0.55, sh=0.4)
    well = rot(rrect(0.25, 0.68, 0.41, 0.82, 0.015), 8, 0.33, 0.75)
    D(cv, well, '#f6c49a', bv=0.01, depth=-1)
    D(cv, rot(glyph_m(0.33, 0.75, 0.10, 1, mirror=False), 8, 0.33, 0.75), '#5a2a10', bv=0.004, depth=-1, ol=0.2)
    # the struck swash is the punch's own relief, right-reading in the copper
    # the steel punch: long square bar leaning in from the upper right, its tip face carrying the mirrored relief
    a = math.radians(28)
    ux, uy, nx, ny = math.sin(a), -math.cos(a), math.cos(a), math.sin(a)
    tx, ty, L, w = 0.56, 0.58, 0.62, 0.11

    def P(t, k):
        return (tx + ux * t + nx * k, ty + uy * t + ny * k)
    S(cv, poly([P(L * 0.25, -w / 2), P(L, -w / 2), P(L, w / 2), P(L * 0.25, w / 2)]), '#9aa4b2', bv=0.03, gl=0.6, sh=0.45)
    S(cv, poly([P(0.0, -w * 0.30), P(L * 0.25, -w / 2), P(L * 0.25, w / 2), P(0.0, w * 0.30)]), '#b8c2ce', bv=0.02, gl=0.6, sh=0.3)
    D(cv, line([P(L * 0.28, -w * 0.28), P(L * 0.97, -w * 0.28)], mw(0.012, 0.005)), '#e8eef4', bv=0.003, ol=0.0)
    S(cv, ell(*P(L + 0.005, 0), w * 0.62, w * 0.30), '#7a8494', bv=0.02, gl=0.5, sh=0.2)
    # the tip face, turned towards us
    fx, fy = P(-0.005, 0)
    S(cv, rot(rrect(fx - 0.075, fy - 0.06, fx + 0.075, fy + 0.06, 0.012), -28, fx, fy), '#e4eaf0', bv=0.012, gl=0.7, sh=0.2)
    D(cv, rot(glyph_m(fx, fy, 0.095, 1), -28, fx, fy), '#3a4250', bv=0.006, gl=0.5, ol=0.3)
    glowdot(cv, fx - 0.06, fy - 0.05, 0.008, '#ffffff', 0.8)


@tech('industrial')
def hz_tech_hot_metal_typesetting(cv):
    # the iron mould block, its casting slot glowing
    S(cv, R(0.06, 0.66, 0.94, 0.90), vgrad('#4a4e58', '#22242a', 0.66, 0.90), bv=0.016, gl=0.4, sh=0.45)
    S(cv, poly([(0.06, 0.66), (0.94, 0.66), (0.98, 0.58), (0.10, 0.58)]), '#5e626c', bv=0.01, gl=0.5, sh=0.2)
    slot = poly([(0.15, 0.645), (0.85, 0.645), (0.88, 0.605), (0.18, 0.605)])
    cv.over('#ff9a30', slot)
    cv.glow(slot, '#ff7a20', 0.04, 0.9)
    # ONE cast slug rising out of the slot: front face hot at its foot, the top face carrying the mirrored reliefs
    x0, x1, y0, y1, dx, dy = 0.10, 0.88, 0.47, 0.63, 0.03, -0.045
    S(cv, R(x0, y0, x1, y1), vgrad('#eef2f8', '#8a92a0', y0, y1), bv=0.012, gl=0.65, sh=0.35)
    cv.add('#ff8a30', R(x0, y0, x1, y1) * np.clip((YN - 0.53) / 0.10, 0, 1) * 0.75)
    cv.glow(R(x0, 0.62, x1, 0.65), '#ff8a20', 0.03, 0.9)
    S(cv, poly([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)]), '#9aa2ae', bv=0.006, gl=0.3, sh=0.2)
    S(cv, poly([(x0, y0), (x1, y0), (x1 + dx, y0 + dy), (x0 + dx, y0 + dy)]), '#f4f7fb', bv=0.006, gl=0.6, sh=0.2)
    for i, x in enumerate(np.linspace(x0 + 0.09, x1 - 0.08, 5)):
        S(cv, relief(x + dx * 0.5, y0 + dy * 0.5 - 0.055, 0.14, (1, 0, 3, 2, 1)[i]), '#d8dee6', bv=0.007, gl=0.7, sh=0.35, ol=0.55)
    D(cv, lines([((x0 + 0.02, y0 + 0.05), (x1 - 0.02, y0 + 0.05))], mw(0.01, 0.004)), '#a8b0bc', bv=0.002)
    # a drop of molten metal running over the lip of the mould
    drop_ = union(ell(0.90, 0.79, 0.032, 0.036), poly([(0.885, 0.64), (0.915, 0.64), (0.925, 0.78), (0.875, 0.78)]))
    cv.glow(drop_, '#ff8a20', 0.03, 0.9)
    S(cv, drop_, rgrad(0.89, 0.76, 0.06, '#fff0a0', '#ff8a20'), bv=0.012, gl=0.8, sh=0.2, ol=0.35)


@tech('atomic')
def hz_tech_phototypesetting(cv):
    ang = 24
    cv.glow(ell(0.52, 0.48, 0.26), '#ffb040', 0.12, 0.9)
    cv.add('#fff0c0', blur(ell(0.52, 0.48, 0.12), 0.05) * 0.7)
    strip = rot(R(-0.1, 0.36, 1.1, 0.62), ang, 0.5, 0.5)
    S(cv, strip, '#141416', bv=0.01, gl=0.4, sh=0.5)
    holes = Z()
    for x in np.arange(-0.08, 1.1, 0.075):
        holes = union(holes, rrect(x, 0.38, x + 0.035, 0.405, 0.006), rrect(x, 0.575, x + 0.035, 0.60, 0.006))
    holes = rot(holes, ang, 0.5, 0.5)
    lamp = rgrad(0.52, 0.48, 0.55, '#fff4d0', '#ffa030')
    cv.over(lamp, holes)
    gl = Z()
    for i, x in enumerate((0.16, 0.36, 0.56, 0.76, 0.96)):
        gl = union(gl, relief(x, 0.49, 0.15, (3, 1, 0, 2, 1)[i], mirror=False))
    gl = rot(gl, ang, 0.5, 0.5)
    cv.over(lamp, gl)
    cv.glow(gl, '#ffcc60', 0.02, 0.6)
    D(cv, rot(lines([((x, 0.42), (x, 0.56)) for x in (0.26, 0.46, 0.66, 0.86)], mw(0.006, 0.002)), ang, 0.5, 0.5), '#3a3a40', bv=0.0, ol=0.0)


@tech('atomic')
def hz_tech_digital_typography(cv):
    cv.over('#5ac8ff', lines([((0.08, y), (0.92, y)) for y in (0.22, 0.78)], mw(0.006, 0.002)) * 0.35)
    # an invented flourish (the thread's swash, laid on its side) as an outline of curves with its on-curve points and
    # handles, as in a glyph editor - no letter, no digit
    segs_ = [((0.14, 0.62), (0.26, 0.30), (0.42, 0.30), (0.50, 0.50)), ((0.50, 0.50), (0.58, 0.70), (0.74, 0.70), (0.86, 0.38))]
    path = []
    for sg in segs_:
        path += list(bez3(*sg, 24))
    T = mw(0.11, 0.05)
    body = union(line(path, T), ell(path[0][0], path[0][1], T * 0.75), ell(path[-1][0], path[-1][1], T * 0.75))
    core = union(line(path, T - mw(0.03, 0.012)), ell(path[0][0], path[0][1], T * 0.75 - mw(0.015, 0.006)),
                 ell(path[-1][0], path[-1][1], T * 0.75 - mw(0.015, 0.006)))
    cv.over('#2a5a9a', body * 0.35)
    cv.over('#5ab8ff', sub(body, core))
    for sg in segs_:
        for p, h in ((sg[0], sg[1]), (sg[3], sg[2])):
            cv.over('#d8ecff', line([p, h], mw(0.007, 0.0025)))
            S(cv, ell(h[0], h[1], 0.016), '#9ad8ff', bv=0.004, gl=0.5, sh=0.15, ol=0.4)
    for p in (segs_[0][0], segs_[0][3], segs_[1][3]):
        S(cv, R(p[0] - 0.022, p[1] - 0.022, p[0] + 0.022, p[1] + 0.022), '#ffffff', bv=0.004, gl=0.4, sh=0.25, ol=0.6)


# ===================================================================================== buildings
@building('renaissance', 'workshop')
def hz_punchcutters_bench(cv):
    lit_window(cv, 0.10, 0.12, 0.38, 0.44, lead=True)
    cv.add('#fff4d8', blur(poly([(0.10, 0.44), (0.38, 0.44), (0.66, 0.74), (0.30, 0.74)]), 0.03) * 0.25)
    # files hanging on the wall
    for i, x in enumerate((0.70, 0.78, 0.86)):
        S(cv, R(x - 0.012, 0.14, x + 0.012, 0.22), OAK, bv=0.004, sh=0.2)
        S(cv, poly([(x - 0.012, 0.22), (x + 0.012, 0.22), (x + 0.006, 0.40 + 0.03 * i), (x - 0.006, 0.40 + 0.03 * i)]), '#8a929c', bv=0.004, gl=0.5, sh=0.25)
    # the bench
    S(cv, R(0.04, 0.60, 0.96, 0.68), vgrad('#a87448', '#6a4426', 0.60, 0.68), bv=0.01, gl=0.25, sh=0.4)
    for x in (0.10, 0.86):
        S(cv, R(x, 0.68, x + 0.05, 0.92), darken(OAK, 0.2), bv=0.006, sh=0.3)
    # the vice with the punch blank
    S(cv, R(0.56, 0.48, 0.74, 0.60), IRONB, bv=0.01, gl=0.4, sh=0.35)
    S(cv, R(0.63, 0.48, 0.67, 0.60), '#14161a', bv=0.0, sh=0.0, ol=0.3)
    limb(cv, [(0.74, 0.54), (0.86, 0.54)], mw(0.016, 0.006), '#5a5e66')
    S(cv, ell(0.87, 0.54, 0.018), '#5a5e66', bv=0.004, sh=0.1)
    S(cv, R(0.636, 0.30, 0.664, 0.49), '#c8d0da', bv=0.006, gl=0.7, sh=0.3)
    glowdot(cv, 0.65, 0.30, 0.008, '#ffffff', 0.7)
    # candle, a little lens and steel filings
    S(cv, R(0.26, 0.48, 0.30, 0.60), '#f2ecd8', bv=0.006, gl=0.3, sh=0.3)
    S(cv, ell(0.28, 0.60, 0.05, 0.012), '#b8903a', bv=0.004, sh=0.2)
    cv.glow(ell(0.28, 0.43, 0.04, 0.06), '#ffd060', 0.05, 0.9)
    S(cv, poly([(0.28, 0.39), (0.295, 0.45), (0.28, 0.475), (0.265, 0.45)]), '#ffe890', bv=0.004, gl=0.8, sh=0.0, ol=0.2)
    lightpool(cv, 0.28, 0.58, 0.28, '#ffcf70', 0.35)
    S(cv, ring(0.44, 0.52, 0.04, 0.04, mw(0.012, 0.005)), BRASS, bv=0.004, gl=0.6, sh=0.2)
    limb(cv, [(0.44, 0.56), (0.44, 0.60)], mw(0.01, 0.004), BRASS)
    cv.over('#c8d0da', ells([(0.48 + 0.08 * cv.rng.random(), 0.595 + 0.005 * cv.rng.random(), 0.004, 0.003) for _ in range(12)]) * 0.8)


@building('renaissance', 'workshop')
def hz_type_foundry(cv):
    # the furnace behind
    S(cv, R(0.04, 0.22, 0.36, 0.78), BRICK, bv=0.012, gl=0.15, sh=0.3)
    cv.over(darken(BRICK, 0.35), lines([((0.04, y), (0.36, y)) for y in np.arange(0.26, 0.78, 0.04)], mw(0.006, 0.0025)) * R(0.04, 0.22, 0.36, 0.78) * 0.5)
    S(cv, union(R(0.10, 0.50, 0.30, 0.70), ell(0.20, 0.50, 0.10, 0.06)), '#2a1208', bv=0.0, sh=0.0)
    cv.over(rgrad(0.20, 0.64, 0.14, '#ffe080', '#e8501a'), union(R(0.12, 0.54, 0.28, 0.70), ell(0.20, 0.54, 0.08, 0.05)))
    cv.glow(R(0.10, 0.50, 0.30, 0.70), '#ff7a20', 0.06, 0.8)
    # the ladle swinging in from the upper right, pouring
    limb(cv, [(0.98, 0.10), (0.70, 0.26), (0.56, 0.32)], mw(0.022, 0.009), '#3a3c42')
    S(cv, rot(union(ell(0.50, 0.33, 0.075, 0.05) * band(0.33, 9), R(0.425, 0.31, 0.575, 0.335)), -18, 0.50, 0.33), '#2e3036', bv=0.012, gl=0.4, sh=0.35)
    S(cv, rot(ell(0.50, 0.325, 0.065, 0.016), -18, 0.50, 0.33), '#ffc050', bv=0.004, gl=0.8, sh=0.0, ol=0.2)
    stream = line([(0.44, 0.35), (0.445, 0.42), (0.45, 0.50)], mw(0.022, 0.009))
    cv.glow(stream, '#ff9a30', 0.03, 1.0)
    cv.over('#ffe8a0', stream)
    # the hand mould: iron body in a wooden case, funnel mouth on top
    S(cv, R(0.36, 0.50, 0.56, 0.68), '#6a4426', bv=0.012, gl=0.25, sh=0.4)
    S(cv, R(0.40, 0.48, 0.52, 0.66), IRONB, bv=0.01, gl=0.5, sh=0.2)
    S(cv, poly([(0.42, 0.48), (0.50, 0.48), (0.47, 0.52), (0.45, 0.52)]), '#ff9a30', bv=0.004, gl=0.8, sh=0.0)
    limb(cv, [(0.56, 0.60), (0.64, 0.66)], mw(0.014, 0.006), '#8a8e96')
    # the heap of cast sorts
    sorts_heap(cv, 0.44, 0.94, 0.88, 60, 0.032)
    for i, x in enumerate((0.70, 0.76, 0.82)):
        sort_(cv, x, 0.80 - 0.02 * (i % 2), 0.045, 0.10, kind=i)


@building('renaissance', 'interior', horizon=0.82)
def hz_specimen_room(cv):
    # oak panelling
    for x in np.arange(0.02, 1.0, 0.24):
        D(cv, R(x + 0.02, 0.06, x + 0.20, 0.78), '#b89868', bv=0.008, depth=-1)
    # the specimen sheet
    S(cv, R(0.16, 0.10, 0.80, 0.76), vgrad('#f8f2e0', '#e0d4b4', 0.10, 0.76), bv=0.008, gl=0.2, sh=0.45)
    for x, y in ((0.19, 0.13), (0.77, 0.13), (0.19, 0.73), (0.77, 0.73)):
        S(cv, ell(x, y, 0.012), BRASS, bv=0.004, gl=0.7, sh=0.2)
    cv.over(INK, R(0.20, 0.16, 0.76, 0.17))
    # sizes running down from the great primer to the smallest
    rows = [(0.20, 0.29, 0.095), (0.33, 0.39, 0.06), (0.43, 0.47, 0.04), (0.50, 0.53, 0.028)]
    for r_, (y0, y1, wd) in enumerate(rows):
        # word-shaped blocks: a cap height with ascender bumps, never single letters
        x, j = 0.22, 0
        while x < 0.72:
            ww = min(0.74 - x, wd * (1.4 + 1.2 * (((j + r_) * 5) % 4) / 3))
            hgt = y1 - y0
            m = union(R(x, y0 + hgt * 0.30, x + ww, y1), R(x, y0, x + hgt * 0.35, y1), R(x + ww * 0.62, y0, x + ww * 0.62 + hgt * 0.3, y1))
            cv.over(INK, m * 0.92)
            x += ww + wd * 0.45
            j += 1
    print_rows(cv, 0.22, 0.74, 0.57, 0.71, 6, a=0.55)
    cv.over('#a82a1a', R(0.20, 0.555, 0.40, 0.56))
    # the magnifier on the table edge
    S(cv, R(-0.1, 0.80, 1.1, 0.84), '#6a4426', bv=0.006, sh=0.3)
    magnifier(cv, 0.72, 0.70, 0.36)


@building('renaissance', 'interior', horizon=0.80)
def hz_jobbing_printer(cv):
    cv.over(vgrad('#8a2e24', '#4a1612', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    cv.over('#2a0c0a', lines([((x, 0.0), (x, 0.80)) for x in np.arange(0.0, 1.0, 0.12)], mw(0.006, 0.0025)) * 0.35)
    # the line with a freshly pulled bill, and the poster held up
    cv.over('#2a1a10', line([(0.50, 0.08), (0.96, 0.10)], mw(0.006, 0.0025)))
    px0, py0, px1, py1 = 0.52, 0.12, 0.92, 0.70
    S(cv, R(px0, py0, px1, py1), vgrad('#ffe25a', '#e8b828', py0, py1), bv=0.008, gl=0.2, sh=0.45)
    for x in (px0 + 0.04, px1 - 0.04):
        S(cv, R(x - 0.012, py0 - 0.03, x + 0.012, py0 + 0.02), '#8a6a3a', bv=0.003, sh=0.2)
    cv.over(INK, union(R(0.57, 0.18, 0.87, 0.24), R(0.60, 0.26, 0.84, 0.31)))
    cv.over('#b0201a', R(0.58, 0.36, 0.86, 0.43))
    cv.over(INK, union(R(0.60, 0.48, 0.84, 0.50), R(0.64, 0.53, 0.80, 0.55)))
    cv.over(INK, star(0.72, 0.62, 0.035, 6, 0.5))
    print_rows(cv, 0.58, 0.86, 0.66, 0.66, 1, a=0.7)
    # the small hand press
    wood_press(cv, 0.26, 0.88, 0.62, wood='#6a4426', bar_side=1)
    S(cv, R(-0.1, 0.86, 1.1, 0.90), '#3a2418', bv=0.004, sh=0.2)


@building('industrial', 'workshop')
def hz_stereotype_foundry(cv):
    cv.over(vgrad('#8aa0b8', '#4a5a70', 0.0, 0.76), R(XL, 0.0, XR, 0.76))
    # the casting box behind, lid raised
    S(cv, R(0.62, 0.40, 0.94, 0.70), '#3a3e46', bv=0.012, gl=0.3, sh=0.35)
    S(cv, poly([(0.62, 0.40), (0.94, 0.40), (0.90, 0.16), (0.66, 0.16)]), '#4a4e58', bv=0.01, gl=0.35, sh=0.3)
    cv.add('#ff9a40', blur(R(0.64, 0.38, 0.92, 0.42), 0.02) * 0.6)
    # the curved plate: a half cylinder seen from the front, its columns of raised type bending round
    cx, y0, y1, hw = 0.42, 0.22, 0.80, 0.30
    bow = 0.05
    top = [(cx + hw * u, y0 - bow * (1 - u * u)) for u in np.linspace(-1, 1, 25)]
    bot = [(cx + hw * u, y1 - bow * (1 - u * u)) for u in np.linspace(1, -1, 25)]
    plate = poly(top + bot)
    shade = np.clip(1 - ((XN - (cx - hw * 0.25)) / hw) ** 2, 0, 1)
    col = C('#5a6474') * (1 - shade[..., None]) + C('#eef2f8') * shade[..., None]
    S(cv, plate, col, bv=0.01, gl=0.5, sh=0.5)
    segs = []
    for c in range(5):
        ua, ub = -0.86 + c * 0.36, -0.86 + c * 0.36 + 0.28
        xa, xb = cx + hw * math.sin(ua * math.pi / 2), cx + hw * math.sin(ub * math.pi / 2)
        for i, y in enumerate(np.arange(y0 + 0.05, y1 - 0.04, 0.032)):
            yy = y - bow * (1 - ((xa + xb) / 2 - cx) ** 2 / hw ** 2)
            segs.append(((xa, yy), (xa + (xb - xa) * (0.6 + 0.4 * ((i * 3 + c) % 4) / 3), yy)))
    cv.over('#2a323e', lines(segs, mw(0.008, 0.003)) * plate * 0.75)
    D(cv, line([(cx + hw * u, y0 + 0.02 - bow * (1 - u * u)) for u in np.linspace(-0.98, 0.98, 20)], mw(0.008, 0.003)), '#ffffff', bv=0.0, ol=0.0)


@building('industrial', 'interior')
def hz_composing_room(cv):
    cv.over(vgrad('#efe4cc', '#cdbd9c', 0.0, 0.76), R(XL, 0.0, XR, 0.76))
    lit_window(cv, 0.66, 0.06, 0.92, 0.34, frame='#6a5a48', sky='#d8e8f2')
    cv.add('#fffaf0', blur(poly([(0.66, 0.34), (0.92, 0.34), (0.70, 0.90), (0.20, 0.90)]), 0.05) * 0.25)

    def case_(bl, br, tr, tl, nx, ny, wood='#9a6a3a', dim=0.0):
        S(cv, poly([bl, br, tr, tl]), lighten(wood, 0.05) if not dim else darken(wood, dim), bv=0.008, gl=0.3, sh=0.35)

        def P(u, v):
            a = (bl[0] + (br[0] - bl[0]) * u, bl[1] + (br[1] - bl[1]) * u)
            b = (tl[0] + (tr[0] - tl[0]) * u, tl[1] + (tr[1] - tl[1]) * u)
            return (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)
        inner = poly([P(0.03, 0.06), P(0.97, 0.06), P(0.97, 0.94), P(0.03, 0.94)])
        cv.over(darken(wood, 0.55 + dim), inner)
        rng = cv.rng
        pts = []
        for i in range(nx):
            for j in range(ny):
                for _ in range(3):
                    x, y = P(0.03 + 0.94 * (i + 0.2 + 0.6 * rng.random()) / nx, 0.06 + 0.88 * (j + 0.25 + 0.5 * rng.random()) / ny)
                    pts.append((x, y, mw(0.006, 0.0025), mw(0.004, 0.0017)))
        cv.over('#d8dee6' if not dim else '#a8aeb6', ells(pts) * inner)
        segs = [(P(0.03 + 0.94 * i / nx, 0.06), P(0.03 + 0.94 * i / nx, 0.94)) for i in range(1, nx)] + \
               [(P(0.03, 0.06 + 0.88 * j / ny), P(0.97, 0.06 + 0.88 * j / ny)) for j in range(1, ny)]
        cv.over(lighten(wood, 0.15) if not dim else wood, lines(segs, mw(0.008, 0.003)))

    # the second frame behind, under the window
    for x in (0.64, 0.90):
        S(cv, R(x, 0.56, x + 0.02, 0.84), '#6a4a2a', bv=0.004, sh=0.25)
    case_((0.60, 0.62), (0.96, 0.62), (0.93, 0.50), (0.63, 0.50), 7, 3, dim=0.15)
    case_((0.63, 0.50), (0.93, 0.50), (0.91, 0.38), (0.65, 0.38), 8, 3, dim=0.15)
    # the main composing frame: lower case and upper case on their slanted stand
    for x in (0.08, 0.52):
        S(cv, R(x, 0.58, x + 0.03, 0.90), '#6a4426', bv=0.006, sh=0.3)
    S(cv, R(0.06, 0.80, 0.58, 0.83), '#6a4426', bv=0.004, sh=0.25)
    case_((0.02, 0.66), (0.60, 0.66), (0.56, 0.47), (0.06, 0.47), 8, 4)
    case_((0.06, 0.47), (0.56, 0.47), (0.53, 0.25), (0.09, 0.25), 9, 3)
    # the compositor's stick in the foreground: steel tray, knee clamp, a line of sorts set in it
    ang = 14
    cx, cy = 0.62, 0.84

    def T(m):
        return shift(rot(m, ang, cx, cy), -0.02, -0.07)
    S(cv, T(R(0.30, 0.86, 0.96, 0.92)), '#b8c0ca', bv=0.01, gl=0.7, sh=0.5)
    S(cv, T(R(0.30, 0.78, 0.96, 0.86)), '#d8dee6', bv=0.008, gl=0.6, sh=0.3)
    S(cv, T(R(0.34, 0.74, 0.40, 0.92)), '#8a929c', bv=0.008, gl=0.6, sh=0.35)
    S(cv, T(ell(0.37, 0.75, 0.025)), '#6a7280', bv=0.006, gl=0.6, sh=0.2)
    for i, x in enumerate(np.arange(0.41, 0.80, 0.026)):
        S(cv, T(R(x, 0.775, x + 0.022, 0.86)), '#c8ced8' if i % 2 else '#b0b8c4', bv=0.003, gl=0.5, sh=0.1, ol=0.45)
        D(cv, T(R(x + 0.004, 0.778, x + 0.018, 0.79)), '#4a525e', bv=0.001, ol=0.1)


@building('industrial', 'workshop')
def hz_matrix_works(cv):
    cv.over(vgrad('#6a747e', '#3a4048', 0.0, 0.76), R(XL, 0.0, XR, 0.76))
    # the tray: dark wood, compartments of brass matrices
    S(cv, poly([(0.06, 0.88), (0.94, 0.88), (0.84, 0.56), (0.16, 0.56)]), '#4a2e1a', bv=0.012, gl=0.25, sh=0.45)
    for r_ in range(4):
        ya, yb = 0.59 + r_ * 0.072, 0.59 + (r_ + 1) * 0.072 - 0.012
        xa = 0.17 - r_ * 0.025
        xb = 0.83 + r_ * 0.025
        n = 8
        for i in range(n):
            u0, u1 = i / n, (i + 0.82) / n
            m = poly([(xa + (xb - xa) * u0, yb), (xa + (xb - xa) * u1, yb), (xa + (xb - xa) * u1 + 0.004, ya), (xa + (xb - xa) * u0 + 0.004, ya)])
            S(cv, m, vgrad('#f0cc6a', '#a8782a', ya, yb), bv=0.004, gl=0.5, sh=0.15, ol=0.4)
    # one matrix lifted in the tweezers, its sunken letter facing us
    mx, my = 0.44, 0.30
    S(cv, union(R(mx - 0.09, my - 0.12, mx + 0.09, my + 0.14), poly([(mx - 0.09, my - 0.12), (mx - 0.05, my - 0.17), (mx - 0.01, my - 0.12), (mx + 0.03, my - 0.17), (mx + 0.09, my - 0.12)])),
      vgrad('#f8da80', '#b08030', my - 0.17, my + 0.14), bv=0.016, gl=0.6, sh=0.5)
    D(cv, rrect(mx - 0.05, my - 0.01, mx + 0.05, my + 0.11, 0.01), '#d8a848', bv=0.008, depth=-1)
    D(cv, glyph_m(mx, my + 0.05, 0.08, 1, mirror=False), '#5a3a10', bv=0.005, depth=-1, ol=0.2)
    for k, x0 in ((-1, 0.70), (1, 0.74)):
        S(cv, poly([(mx + 0.09, my - 0.02 * k), (x0 + 0.20, 0.06 + 0.04 * k), (x0 + 0.22, 0.08 + 0.04 * k), (mx + 0.10, my + 0.01 - 0.02 * k)]), '#c8d0da', bv=0.006, gl=0.6, sh=0.35)


@building('atomic', 'interior')
def hz_filmsetting_bureau(cv):
    S(cv, R(-0.1, 0.74, 1.1, 0.78), '#8a8070', bv=0.006, sh=0.3)
    # the machine
    S(cv, R(0.08, 0.30, 0.68, 0.74), vgrad('#ece2c8', '#b8aa88', 0.30, 0.74), bv=0.016, gl=0.35, sh=0.45)
    S(cv, R(0.06, 0.26, 0.70, 0.31), '#c8baa0', bv=0.008, gl=0.3, sh=0.2)
    # the round window onto the glass type drum
    S(cv, ell(0.30, 0.50, 0.15), '#3a3a3e', bv=0.012, gl=0.4, sh=0.2)
    cv.over('#121214', ell(0.30, 0.50, 0.13))
    spokes = Z()
    for k in range(12):
        a = math.radians(k * 30 + 8)
        spokes = union(spokes, rot(R(0.30 + 0.07, 0.495, 0.30 + 0.12, 0.505), -k * 30 - 8, 0.30, 0.50))
        spokes = union(spokes, relief(0.30 + 0.095 * math.cos(a), 0.50 + 0.095 * math.sin(a), 0.03, GLYPH_ROW[k % 9]))
    cv.over('#f8f0d0', spokes * 0.9)
    cv.add('#ffffff', blur(ell(0.25, 0.44, 0.04, 0.03), 0.02) * 0.5)
    S(cv, ell(0.30, 0.50, 0.02), '#8a8e96', bv=0.004, gl=0.6, sh=0.1)
    # controls
    for i, c in enumerate(('#d83a2a', '#3aa84a', '#e8c030', '#3a6ad8')):
        S(cv, ell(0.52 + (i % 2) * 0.07, 0.42 + (i // 2) * 0.07, 0.022), c, bv=0.006, gl=0.6, sh=0.2)
    D(cv, R(0.48, 0.58, 0.64, 0.66), '#2a2a2e', bv=0.004)
    # the film coming out: a long black strip curling to the floor
    film = line([(0.68, 0.40), (0.80, 0.40), (0.90, 0.46), (0.90, 0.60), (0.82, 0.66), (0.76, 0.74), (0.84, 0.82), (0.94, 0.84)], mw(0.05, 0.02))
    S(cv, film, '#141416', bv=0.006, gl=0.6, sh=0.4, ol=0.6)
    cv.over('#d8d0b0', lines([((0.71 + 0.03 * i, 0.392), (0.72 + 0.03 * i, 0.392)) for i in range(4)], mw(0.008, 0.003)) * 0.8)


@building('atomic', 'interior')
def hz_type_design_studio(cv):
    # the drafting table, its tilted board and the white card with one inked stroke
    for x in (0.18, 0.80):
        S(cv, R(x - 0.02, 0.66, x + 0.02, 0.92), '#8a8a90', bv=0.006, gl=0.4, sh=0.3)
    S(cv, poly([(0.04, 0.70), (0.96, 0.70), (0.88, 0.16), (0.12, 0.16)]), '#d8c49a', bv=0.012, gl=0.25, sh=0.45)
    card = poly([(0.12, 0.64), (0.82, 0.64), (0.76, 0.20), (0.18, 0.20)])
    S(cv, card, '#fbfaf4', bv=0.006, gl=0.15, sh=0.3)
    cv.over('#8ab0d8', lines([((0.14, y), (0.80, y)) for y in (0.30, 0.54)], mw(0.005, 0.002)) * card * 0.6)
    stroke = bez3((0.30, 0.56), (0.20, 0.36), (0.62, 0.48), (0.54, 0.26), 30)
    W_ = [0.012, 0.03, 0.06, 0.075, 0.06, 0.03, 0.014]
    m = Z()
    for i in range(len(stroke) - 1):
        w = np.interp(i / (len(stroke) - 1), np.linspace(0, 1, len(W_)), W_)
        m = union(m, line([stroke[i], stroke[i + 1]], w))
    m = union(m, ell(0.30, 0.57, 0.035), ell(0.55, 0.255, 0.028))
    cv.over(INK, m)
    # the pen and a French curve
    limb(cv, [(0.62, 0.62), (0.90, 0.40)], mw(0.022, 0.009), '#2a2a30')
    S(cv, poly([(0.60, 0.635), (0.625, 0.60), (0.64, 0.615)]), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
    fc = sub(poly(bez3((0.10, 0.62), (0.14, 0.44), (0.32, 0.58), (0.44, 0.66), 20) + [(0.30, 0.70), (0.14, 0.70)]), ell(0.22, 0.64, 0.03, 0.02))
    cv.over('#e8a040', fc * 0.55)
    cv.over('#a86a20', np.clip(blur(fc, 0.004) * 2 - fc * 2 + 0.0, 0, 1) * 0.0 + (fc - blur(fc, 0.006)).clip(0, 1) * 1.5)


@building('atomic', 'interior', horizon=0.80)
def hz_font_foundry(cv):
    cv.over(vgrad('#f4f6f8', '#d4dae0', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    # the wall of pinned proofs: whole alphabets as rows of small dark marks
    for r_ in range(2):
        for c in range(5):
            x0, y0 = 0.08 + c * 0.175, 0.07 + r_ * 0.17
            S(cv, R(x0, y0, x0 + 0.14, y0 + 0.14), '#ffffff', bv=0.004, gl=0.1, sh=0.3, ol=0.35)
            cv.over('#2a2a30', lines([((x0 + 0.015 + 0.02 * j, y0 + 0.03 + 0.03 * i), (x0 + 0.025 + 0.02 * j, y0 + 0.03 + 0.03 * i)) for i in range(4) for j in range(5)], mw(0.012, 0.005)) * 0.7)
            S(cv, ell(x0 + 0.07, y0 + 0.008, 0.008), ('#d83a2a', '#3a6ad8', '#e8c030')[(r_ + c) % 3], bv=0.003, sh=0.1, ol=0.3)
    # two desks with wide screens
    S(cv, R(-0.1, 0.68, 1.1, 0.72), '#3a3c42', bv=0.006, gl=0.3, sh=0.35)
    for x0 in (0.06, 0.52):
        S(cv, R(x0 + 0.17, 0.62, x0 + 0.25, 0.68), '#2a2c30', bv=0.004, sh=0.2)
        S(cv, R(x0, 0.40, x0 + 0.42, 0.63), '#22252a', bv=0.008, gl=0.4, sh=0.4)
        cv.over(vgrad('#2a6ab8', '#123a7a', 0.42, 0.61), R(x0 + 0.015, 0.415, x0 + 0.405, 0.615))
        cv.over('#9ad8ff', line(bez3((x0 + 0.05, 0.55), (x0 + 0.10, 0.42), (x0 + 0.16, 0.62), (x0 + 0.21, 0.48), 16), mw(0.012, 0.004)))
        for (px, py) in ((x0 + 0.05, 0.55), (x0 + 0.13, 0.52), (x0 + 0.21, 0.48)):
            cv.over('#ffffff', R(px - 0.008, py - 0.008, px + 0.008, py + 0.008))
        print_rows(cv, x0 + 0.24, x0 + 0.38, 0.45, 0.58, 5, col='#cfe8ff', a=0.7)
        cv.glow(R(x0 + 0.015, 0.415, x0 + 0.405, 0.615), '#4a9aff', 0.03, 0.25)
    S(cv, R(-0.1, 0.72, 1.1, 0.80), '#2a2c30', bv=0.004, sh=0.2)


# ===================================================================================== wonders
def _imprimerie_splash(cv):
    # the long gallery: sheets drying on lines overhead, a compositor at the tall case, pressmen, the doorway
    for y in (0.08, 0.14):
        cv.over('#4a3a2a', line([(XL, y), (XR, y + 0.01)], 0.0025))
        for x in np.arange(XMIN + 0.02, XMAX, 0.09):
            if 0.02 < x < 0.98:
                continue
            S(cv, R(x, y + 0.004, x + 0.06, y + 0.09), '#f4ecd6', bv=0.003, gl=0.1, sh=0.2, ol=0.3)
            print_rows(cv, x + 0.008, x + 0.052, y + 0.025, y + 0.075, 4, a=0.35)
    # compositor's tall sloping case on the right
    S(cv, poly([(1.04, 0.86), (1.20, 0.86), (1.20, 0.50), (1.04, 0.56)]), '#6a4426', bv=0.006, sh=0.3)
    S(cv, poly([(1.03, 0.56), (1.21, 0.50), (1.21, 0.40), (1.03, 0.48)]), '#8a5a32', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#3a2414', lines([((1.03 + 0.03 * i, 0.48 - 0.01 * i), (1.03 + 0.03 * i, 0.56 - 0.01 * i)) for i in range(7)] +
                             [((1.03, 0.52), (1.21, 0.45))], 0.002) * 0.8)
    figure(cv, 1.12, 0.92, 0.36, d=-1, pose='work', coat='#e8e0cc', legs='#3a3a3a', skin=SKINS[1], hat='hair')
    # pressmen at the bar and the ink balls
    figure(cv, 0.86, 0.94, 0.34, d=-1, pose='brace', coat='#f0e8d4', legs='#4a3a2a', skin=SKINS[2], hat='hair', wang=12)
    figure(cv, 0.10, 0.94, 0.34, d=1, pose='hold', coat='#efe6d2', legs='#4a3a2a', skin=SKINS[0], hat='coif')
    # the doorway on the left, a churchman in scarlet looking on
    S(cv, union(R(-0.21, 0.40, -0.07, 0.86), ell(-0.14, 0.40, 0.07)), '#2a1a12', bv=0.006, sh=0.2)
    S(cv, sub(union(R(-0.23, 0.38, -0.05, 0.86), ell(-0.14, 0.38, 0.09)), union(R(-0.21, 0.40, -0.07, 0.87), ell(-0.14, 0.40, 0.07))), '#c8b898', bv=0.008, sh=0.2)
    figure(cv, -0.14, 0.88, 0.32, d=1, pose='stand', coat='#b01a1a', robe='#a01818', skin=SKINS[0], hat='skull', hatc='#c81a1a')


@wonder('renaissance', 'hall', people='none', splash=_imprimerie_splash)
def hz_imprimerie_royale(cv):
    # the royal canopy: blue cloth sewn with gold lilies, gold fringe, falling drapes
    back = R(0.12, 0.18, 0.88, 0.86)
    cv.over(vgrad('#2a46a8', '#14256a', 0.18, 0.86), back)
    lil = Z()
    for r_, y in enumerate(np.arange(0.27, 0.80, 0.13)):
        for x in np.arange(0.20 + 0.06 * (r_ % 2), 0.86, 0.12):
            lil = union(lil, fleur_m(x, y, 0.07))
    D(cv, lil * back, '#e8c048', bv=0.004, gl=0.6, ol=0.3)
    for (x0, x1, b0, b1) in ((0.06, 0.20, 0.06, 0.15), (0.80, 0.94, 0.85, 0.94)):
        S(cv, poly([(x0, 0.16), (x1, 0.16), (b1, 0.88), (b0, 0.88)]), vgrad('#3456c0', '#1a2a78', 0.16, 0.88), bv=0.02, gl=0.35, sh=0.4)
        cv.over('#0e1a50', lines([((x0 + (x1 - x0) * t, 0.2), (x0 + (x1 - x0) * t, 0.86)) for t in (0.33, 0.66)], mw(0.008, 0.003)) * 0.6)
    S(cv, R(0.04, 0.08, 0.96, 0.20), vgrad('#3a5ac8', '#1e3088', 0.08, 0.20), bv=0.014, gl=0.4, sh=0.4)
    D(cv, union(*[ell(x, 0.205, 0.024, 0.026) * band(0.2, 9) for x in np.arange(0.06, 0.96, 0.048)]), '#e8c048', bv=0.004, gl=0.6)
    D(cv, union(*[fleur_m(x, 0.14, 0.07) for x in (0.40, 0.60, 0.80)]), '#f0cc58', bv=0.004, gl=0.7)
    # the great press in dark oak, a printed sheet on its tympan
    wood_press(cv, 0.50, 0.90, 0.66, wood='#5a3a20', bar_side=1, sheet='#f6efd8')


def _folio_splash(cv):
    # a leaded window high on the left; compositors at sloping cases; the old master seated in his cloak, his son
    # holding a pulled sheet; hanging sheets overhead
    lit_window(cv, 0.34, 0.10, 0.66, 0.42, lead=True, sky='#dfe8ec')
    cv.add('#fff8e8', blur(poly([(0.34, 0.42), (0.66, 0.42), (0.86, 0.90), (0.14, 0.90)]), 0.05) * 0.18)
    for x in np.arange(XMIN + 0.02, XMAX - 0.05, 0.10):
        if 0.30 < x < 0.68:
            continue
        S(cv, R(x + 0.01, 0.045, x + 0.07, 0.12), '#f2ead2', bv=0.003, gl=0.1, sh=0.2, ol=0.3)
        print_rows(cv, x + 0.018, x + 0.062, 0.06, 0.105, 4, a=0.3, w=0.002)
    cv.over('#3a2a1a', line([(XL, 0.045), (XR, 0.05)], 0.0025))
    # compositors at their sloping cases (left)
    for x, coat, hat in ((-0.22, '#6a5a42', 'hair'), (-0.04, '#7a4a2a', 'coif'), (0.14, '#4a4a3a', 'hair')):
        S(cv, poly([(x, 0.92), (x + 0.12, 0.92), (x + 0.12, 0.60), (x, 0.64)]), '#5a3a20', bv=0.006, sh=0.3)
        S(cv, poly([(x - 0.01, 0.64), (x + 0.13, 0.60), (x + 0.13, 0.52), (x - 0.01, 0.57)]), '#8a5a32', bv=0.006, gl=0.2, sh=0.3)
        cv.over('#3a2414', lines([((x + 0.02 * i, 0.565 - 0.006 * i), (x + 0.02 * i, 0.635 - 0.006 * i)) for i in range(1, 7)], 0.0015) * 0.7)
        figure(cv, x + 0.06, 0.97, 0.34, d=-1, pose='work', coat=coat, legs='#3a3028', skin=SKINS[(int(x * 10) % 3)], hat=hat)
    # the old master seated in his cloak, his son holding up a pulled sheet (right)
    figure(cv, 0.86, 0.97, 0.33, d=-1, pose='sit', coat='#2a2a30', robe='#2a2a34', skin=SKINS[0], hat='skull', hatc='#1a1a1a')
    figure(cv, 1.04, 0.96, 0.36, d=-1, pose='offer', coat='#5a3a2a', legs='#3a3028', skin=SKINS[1], hat='hair')
    S(cv, R(0.88, 0.52, 0.97, 0.64), '#f2ead2', bv=0.003, gl=0.1, sh=0.2)
    print_rows(cv, 0.89, 0.92, 0.54, 0.62, 6, a=0.45, w=0.0018)
    print_rows(cv, 0.93, 0.96, 0.54, 0.62, 6, a=0.45, w=0.0018)


@wonder('renaissance', 'interior', people='none', splash=_folio_splash, horizon=0.70)
def hz_shakespeare_first_folio(cv):
    cv.over(vgrad('#5a4028', '#2e2014', 0.0, 0.70), R(XL, 0.0, XR, 0.70))
    # the long table and stacks of sheets (splash: the whole length)
    S(cv, R(XL if not ICON else -0.1, 0.70, XR if not ICON else 1.1, 0.78), '#6a4426', bv=0.008, gl=0.2, sh=0.4)
    if not ICON:
        for x in (0.20, 0.71, 1.12):
            for i in range(6):
                S(cv, R(x, 0.69 - i * 0.018, x + 0.09, 0.705 - i * 0.018), '#efe6cc', bv=0.002, gl=0.1, sh=0.15, ol=0.3)
    # the folio: calf cover, thick page block, two pages (in the splash it lies on the shop's long table at its real size)
    sc, oy = (1.0, 0.0) if ICON else (0.42, 0.37)

    def P(x, y):
        return (0.5 + (x - 0.5) * sc, oy + y * sc)

    def Q(x0, y0, x1, y1):
        a, b = P(x0, y0), P(x1, y1)
        return R(a[0], a[1], b[0], b[1])

    def rows_(x0, x1, y0, y1, n, a=0.6):
        print_rows(cv, P(x0, 0)[0], P(x1, 0)[0], P(0, y0)[1], P(0, y1)[1], n, a=a, w=None if ICON else 0.0022)
    S(cv, poly([P(0.04, 0.80), P(0.96, 0.80), P(0.94, 0.30), P(0.06, 0.30)]), '#6a3a1e', bv=0.012 * sc, gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(4):
            off = 0.012 * (4 - j)
            pg = poly([P(0.5, 0.36 + off), P(0.5 + k * 0.42, 0.30 + off), P(0.5 + k * 0.42, 0.74 + off), P(0.5, 0.78 + off)])
            S(cv, pg, '#d8ccac' if j < 3 else '#f4ecd4', bv=0.003, gl=0.1, sh=0.15, ol=0.35)
    L = poly([P(0.5, 0.36), P(0.08, 0.30), P(0.08, 0.74), P(0.5, 0.78)])
    Rp = poly([P(0.5, 0.36), P(0.92, 0.30), P(0.92, 0.74), P(0.5, 0.78)])
    cv.over(hgrad('#f6efda', '#d8cca8', P(0.08, 0)[0], 0.5), L)
    cv.over(hgrad('#d8cca8', '#f6efda', 0.5, P(0.92, 0)[0]), Rp)
    # left: the title page - a ruled border, bands of bold capitals (blocks, never letters), an ornament
    cv.over(INK, (Q(0.13, 0.35, 0.45, 0.73) - Q(0.14, 0.36, 0.44, 0.72)).clip(0, 1) * 0.8)
    for y0, y1, x0, x1 in ((0.39, 0.44, 0.15, 0.43), (0.46, 0.50, 0.18, 0.40), (0.52, 0.555, 0.20, 0.38)):
        x = x0
        while x < x1 - 0.01:
            ww = 0.022 + 0.01 * (int(x * 97) % 3)
            cv.over(INK, Q(x, y0, min(x + ww, x1), y1))
            x += ww + 0.008
    cx_, cy_ = P(0.29, 0.63)
    cv.over('#4a3a2a', union(ring(cx_, cy_, 0.045 * sc, 0.035 * sc, mw(0.01, 0.004)), Q(0.20, 0.625, 0.24, 0.635), Q(0.34, 0.625, 0.38, 0.635)))
    rows_(0.18, 0.40, 0.69, 0.69, 1, a=0.8)
    # right: two columns of verse under a rule, a large initial
    cv.over(INK, Q(0.55, 0.36, 0.88, 0.365))
    cv.over('#2a2018', Q(0.555, 0.38, 0.60, 0.43))
    rows_(0.61, 0.71, 0.39, 0.72, 11)
    rows_(0.555, 0.60, 0.45, 0.72, 9)
    rows_(0.74, 0.88, 0.38, 0.72, 12)
    cv.over('#2a2018', Q(0.722, 0.38, 0.725, 0.72))
    cv.mul(blur(Q(0.47, 0.32, 0.53, 0.80), 0.015 * sc), 0.35)


def _capstone_type_splash(cv):
    # the wings to both sides, presses seen through the tall windows, clerks carrying bound volumes
    for (x0, x1) in ((XL, 0.04), (0.96, XR)):
        S(cv, R(x0, 0.40, x1, 0.86), vgrad('#a84a32', '#7a3222', 0.40, 0.86), bv=0.01, gl=0.15, sh=0.3)
        cv.over('#6a2a1a', lines([((x0, y), (x1, y)) for y in np.arange(0.42, 0.86, 0.02)], 0.0015) * 0.35)
        S(cv, R(x0, 0.37, x1, 0.41), '#e8e4d8', bv=0.006, sh=0.2)
        for x in np.arange(x0 + 0.03, x1 - 0.05, 0.08):
            S(cv, union(R(x, 0.56, x + 0.05, 0.80), ell(x + 0.025, 0.56, 0.025)), '#ffd890', bv=0.004, gl=0.4, sh=0.2)
            cv.over('#1a1a1e', union(R(x + 0.008, 0.70, x + 0.042, 0.80), R(x + 0.018, 0.64, x + 0.032, 0.70)))
            S(cv, R(x, 0.46, x + 0.05, 0.51), '#2a3a4a', bv=0.003, sh=0.1)
    for x, d in ((-0.12, 1), (0.02, 1), (1.10, -1)):
        figure(cv, x, 0.97, 0.20, d=d, pose='carry', coat='#2a2a34', legs='#1e1e24', skin=SKINS[1], hat='bowler')
        S(cv, R(x + d * 0.025 - 0.02, 0.84, x + d * 0.025 + 0.02, 0.87), '#6a2a1a', bv=0.003, sh=0.2)


@wonder('industrial', 'city', national=True, people='none', splash=_capstone_type_splash, tod='day', horizon=0.62)
def hz_capstone_type(cv):
    # the massive brick printing house: two wings, a pedimented centre, tall arched pressroom windows, bronze plaque
    S(cv, R(0.04, 0.34, 0.96, 0.88), vgrad('#b04e34', '#7a3222', 0.34, 0.88), bv=0.012, gl=0.15, sh=0.4)
    cv.over('#5a2214', lines([((0.04, y), (0.96, y)) for y in np.arange(0.36, 0.88, 0.022)], mw(0.004, 0.0015)) * R(0.04, 0.34, 0.96, 0.88) * 0.35)
    S(cv, R(0.02, 0.31, 0.98, 0.35), '#ece6d8', bv=0.008, gl=0.3, sh=0.3)
    S(cv, R(0.30, 0.26, 0.70, 0.88), vgrad('#ba5638', '#82382a', 0.26, 0.88), bv=0.012, gl=0.15, sh=0.4)
    S(cv, poly([(0.27, 0.27), (0.50, 0.13), (0.73, 0.27)]), '#ece6d8', bv=0.012, gl=0.3, sh=0.35)
    D(cv, poly([(0.34, 0.255), (0.50, 0.17), (0.66, 0.255)]), '#d8d0c0', bv=0.006, depth=-1)
    for x in (0.32, 0.43, 0.57, 0.68):
        S(cv, R(x - 0.014, 0.30, x + 0.014, 0.72), '#e4ddd0', bv=0.006, gl=0.3, sh=0.25)
    # upper windows of the wings
    for x in (0.08, 0.16, 0.22, 0.78, 0.84, 0.92):
        for y in (0.40, 0.52):
            S(cv, R(x - 0.025, y, x + 0.025, y + 0.07), '#2a3442', bv=0.004, gl=0.3, sh=0.2)
            D(cv, R(x - 0.03, y - 0.008, x + 0.03, y), '#e8e2d4', bv=0.002)
    # tall arched pressroom windows, lit
    for x in (0.10, 0.19, 0.81, 0.90):
        S(cv, union(R(x - 0.03, 0.66, x + 0.03, 0.84), ell(x, 0.66, 0.03)), '#ffd98a', bv=0.004, gl=0.4, sh=0.2)
        cv.over('#7a5a2a', lines([((x, 0.63), (x, 0.84)), ((x - 0.03, 0.74), (x + 0.03, 0.74))], mw(0.006, 0.0025)))
    # the door, the bronze plaque beside it, the steps
    S(cv, union(R(0.44, 0.64, 0.56, 0.88), ell(0.50, 0.64, 0.06)), '#e8e2d4', bv=0.008, gl=0.3, sh=0.3)
    S(cv, union(R(0.455, 0.65, 0.545, 0.88), ell(0.50, 0.65, 0.045)), '#3a2a1e', bv=0.006, sh=0.2)
    S(cv, R(0.585, 0.66, 0.655, 0.78), vgrad('#d8a050', '#8a5a24', 0.66, 0.78), bv=0.008, gl=0.7, sh=0.35)
    D(cv, R(0.595, 0.672, 0.645, 0.768), '#a8743a', bv=0.003, depth=-1)
    print_rows(cv, 0.60, 0.64, 0.69, 0.75, 4, col='#5a3a14', a=0.6)
    for i in range(3):
        S(cv, R(0.38 - i * 0.03, 0.88 + i * 0.025, 0.62 + i * 0.03, 0.905 + i * 0.025), '#d8d2c4', bv=0.004, sh=0.2)
    if not ICON:
        S(cv, R(0.12, 0.10, 0.17, 0.31), BRICK, bv=0.006, sh=0.2)
        smoke(cv, 0.145, 0.08, 0.05, n=4, col='#c8c4bc', a=0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jy', procs=4)
