"""Round 14 "Cavalcade" - thread JO "the Palette": 5 technology icons, 10 building icons, 2 World Wonders and the
capstone (icon + splash from one scene each), of content/r14/staging/JO/_work/art_JO.tsv. Painter r14-art-t5, 2026-12-06.
House rule for this thread: colour is shown as pigments, jars, swatches, a wheel or a colour solid; books as the physical
book with no readable title; no persons' likenesses (the two wonder splashes are rooms, not portraits).

    python icons_r14_jo.py [ids] --procs 4                                                         -> out/r14_jo/icon
    $env:PAINT_MODE='splash'; python icons_r14_jo.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jo/splash
"""
import colorsys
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
INK = '#1e1c1e'
ULTRA, OCHRE, VERMIL, PRUSSIAN, CHROME, VIRID = '#2a3ab8', '#c8902a', '#d8381e', '#123a7a', '#f2c81a', '#1e8a6a'
SPECTRUM = ('#d8201e', '#f07a1a', '#f2d21a', '#3ab83a', '#1e8ad8', '#3a3ab0', '#7a2ab0')


# ===================================================================================== helpers
def R(x0, y0, x1, y1):
    return rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def hsv(h, s, v):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0, min(1, s)), max(0, min(1, v)))
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))


def print_rows(cv, x0, x1, y0, y1, n, col=INK, a=0.75, w=None, off=0):
    segs = []
    for i, y in enumerate(np.linspace(y0, y1, n)):
        x, j = x0, 0
        while x < x1 - 0.01:
            L = min(x1 - x, 0.03 + 0.05 * (((i * 7 + j * 3 + off) % 5) / 4.0))
            segs.append(((x, y), (x + L, y)))
            x += L + 0.012
            j += 1
    cv.over(col, lines(segs, w or mw(0.008, 0.003)) * a)


def jar(cv, cx, base, w, h, powder, glass='#d8e8ee', cork='#a87a4a'):
    """A glass jar of coloured powder with a cork stopper."""
    S(cv, rrect(cx - w / 2, base - h, cx + w / 2, base, w * 0.18), glass, bv=0.01, gl=0.6, sh=0.35, ol=0.45)
    cv.over(vgrad(lighten(powder, 0.1), darken(powder, 0.15), base - h * 0.7, base), rrect(cx - w * 0.42, base - h * 0.70, cx + w * 0.42, base - h * 0.04, w * 0.14))
    S(cv, R(cx - w * 0.3, base - h - h * 0.12, cx + w * 0.3, base - h + 0.005), cork, bv=0.006, gl=0.3, sh=0.2)
    cv.add('#ffffff', R(cx - w * 0.34, base - h * 0.9, cx - w * 0.24, base - h * 0.2) * 0.35)


def wheel(cv, cx, cy, r, n=6, s0=0.75, ring_=True, wet=False, rot0=-90):
    """A painted colour circle of n sectors (red at the top)."""
    for i in range(n):
        a0 = rot0 + i * 360.0 / n - 180.0 / n
        col = hsv(i / n, s0, 0.92)
        m = pie(cx, cy, r, a0, a0 + 360.0 / n)
        cv.over(col, m * (0.85 if wet else 1.0))
    if wet:
        tex(cv, ell(cx, cy, r), 0.12, 40)
    if ring_:
        cv.over(INK, ring(cx, cy, r, r, mw(0.008, 0.003)) * 0.5)


def prism(cv, cx, cy, s, ang=0):
    pts = tp([(-0.5, 0.36), (0.5, 0.36), (0.0, -0.5)], cx, cy, s, ang)
    S(cv, poly(pts), rgrad(cx - s * 0.15, cy - s * 0.1, s * 0.9, '#f4fbff', '#8ab0c8'), bv=0.02, gl=0.9, sh=0.35, ol=0.5)
    cv.add('#ffffff', line([pts[2], pts[0]], mw(0.01, 0.004)) * 0.6)


def tube(cv, cx, cy, L, w, ang, col, cap='#2a2a2e'):
    """A collapsible paint tube lying at angle ang (deg CCW), crimped end at the back, cap forward; returns the nozzle point."""
    body = tp([(-0.5, -0.5), (0.30, -0.5), (0.42, -0.25), (0.42, 0.25), (0.30, 0.5), (-0.5, 0.5)], 0, 0, 1)
    pts = [(cx + (x * L) * math.cos(math.radians(ang)) + (y * w) * math.sin(math.radians(ang)),
            cy - (x * L) * math.sin(math.radians(ang)) + (y * w) * math.cos(math.radians(ang))) for x, y in body]
    S(cv, poly(pts), '#e4e6ea', bv=0.014, gl=0.6, sh=0.4)
    band_ = [(cx + (x * L) * math.cos(math.radians(ang)) + (y * w) * math.sin(math.radians(ang)),
              cy - (x * L) * math.sin(math.radians(ang)) + (y * w) * math.cos(math.radians(ang))) for x, y in ((-0.25, -0.5), (0.1, -0.5), (0.1, 0.5), (-0.25, 0.5))]
    D(cv, poly(band_), col, bv=0.006, gl=0.4)
    nx, ny = cx + 0.5 * L * math.cos(math.radians(ang)), cy - 0.5 * L * math.sin(math.radians(ang))
    S(cv, ell(nx, ny, w * 0.22), cap, bv=0.004, sh=0.2)
    return nx, ny


def ribbon(cv, pts, w, col):
    m = Z()
    for i in range(len(pts) - 1):
        m = union(m, line([pts[i], pts[i + 1]], w))
    S(cv, m, col, bv=w * 0.5, gl=0.7, sh=0.35, ol=0.5)


def horseshoe_m(cx, cy, s):
    """mask points: the spectral locus of the chromaticity chart (simplified), height s, white point returned too."""
    locus = [(-0.30, 0.42), (-0.36, 0.30), (-0.40, 0.10), (-0.38, -0.12), (-0.30, -0.32), (-0.18, -0.46), (-0.06, -0.50),
             (0.04, -0.44), (0.14, -0.30), (0.26, -0.12), (0.38, 0.06), (0.46, 0.18)]
    pts = [(cx + x * s, cy + y * s) for x, y in locus]
    return pts, (cx - 0.08 * s, cy + 0.06 * s)


def chroma_fill(cv, pts, wp, s, a=1.0):
    m = poly(pts)
    ang = (np.arctan2(-(YN - wp[1]), XN - wp[0]) / (2 * np.pi)) % 1.0
    hue = (0.36 - ang * 0.95) % 1.0
    d = np.clip(np.sqrt((XN - wp[0]) ** 2 + (YN - wp[1]) ** 2) / (s * 0.42), 0, 1)
    hh = hue * 6.0
    i = np.floor(hh).astype(int) % 6
    f = hh - np.floor(hh)
    v, sat_ = np.ones_like(d) * 0.95, d * 0.9
    p, q, t = v * (1 - sat_), v * (1 - sat_ * f), v * (1 - sat_ * (1 - f))
    rgb = np.zeros(d.shape + (3,), np.float32)
    for k, (r_, g_, b_) in enumerate(((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))):
        sel = (i == k)
        rgb[..., 0] = np.where(sel, r_, rgb[..., 0])
        rgb[..., 1] = np.where(sel, g_, rgb[..., 1])
        rgb[..., 2] = np.where(sel, b_, rgb[..., 2])
    cv.over(rgb, m * a)
    return m


def chips_tree(cv, cx, base, s, spread=1.0, stand=True):
    """The colour solid as a tree: a grey trunk graded dark to light, hue branches of chips reaching out at each value
    level, irregular because each hue reaches a different chroma."""
    top = base - s * 0.92
    if stand:
        S(cv, poly([(cx - s * 0.22, base), (cx + s * 0.22, base), (cx + s * 0.12, base - s * 0.05), (cx - s * 0.12, base - s * 0.05)]), '#6a4426', bv=0.01, gl=0.3, sh=0.4)
    S(cv, R(cx - s * 0.025, top, cx + s * 0.025, base - s * 0.05), vgrad('#f2f2f0', '#2a2a2c', top, base - s * 0.05), bv=0.006, gl=0.4, sh=0.3)
    levels = 8
    reach = (2, 3, 4, 5, 5, 4, 3, 2)
    for li in range(levels):
        y = base - s * 0.12 - li * s * 0.10
        v = 0.30 + 0.085 * li
        for (hue, d, dy, k) in ((0.0, -1, 0.0, 0), (0.55, 1, 0.0, 1), (0.14, -1, -0.025, 2), (0.70, 1, -0.025, 3), (0.33, 1, 0.022, 4), (0.85, -1, 0.022, 5)):
            n = max(1, reach[li] - (k % 3) + ((li * 7 + k * 3) % 3) - 1)
            n = int(n * spread)
            for j in range(n):
                x = cx + d * s * (0.06 + j * 0.055) * (0.85 if k >= 2 else 1.0)
                yy = y + dy * s
                cs = s * (0.025 if k < 2 else 0.020)
                col = hsv(hue + 0.02 * li, 0.28 + 0.2 * j, min(1.0, v + 0.08))
                S(cv, R(x - cs, yy - cs, x + cs, yy + cs), col, bv=0.003, gl=0.3, sh=0.25 if k < 2 else 0.15, ol=0.45)


# ===================================================================================== technologies
@tech('renaissance', field='field')
def hz_tech_colour_theory(cv):
    # a white beam into the prism, the spectrum fanning out
    beam = poly([(0.02, 0.56), (0.02, 0.60), (0.40, 0.55), (0.40, 0.53)])
    cv.glow(beam, '#ffffff', 0.02, 0.7)
    cv.over('#ffffff', beam)
    n = len(SPECTRUM)
    for i, c in enumerate(SPECTRUM):
        y0 = 0.30 + i * 0.075
        m = poly([(0.56, 0.48 + i * 0.012), (0.56, 0.49 + i * 0.012), (0.98, y0 + 0.075), (0.98, y0)])
        cv.over(c, m * 0.95)
    cv.glow(poly([(0.56, 0.48), (0.98, 0.30), (0.98, 0.83), (0.56, 0.57)]), '#ffffff', 0.03, 0.18)
    prism(cv, 0.47, 0.50, 0.42)


@tech('renaissance')
def hz_tech_synthetic_pigments(cv):
    specs = ((0.30, 0.32, -28, PRUSSIAN, [(0.48, 0.42), (0.62, 0.40), (0.70, 0.52), (0.62, 0.62), (0.70, 0.70)]),
             (0.24, 0.56, -8, VIRID, [(0.44, 0.60), (0.56, 0.64), (0.58, 0.76), (0.48, 0.80)]),
             (0.30, 0.80, 14, CHROME, [(0.50, 0.75), (0.66, 0.70), (0.80, 0.78), (0.86, 0.66), (0.80, 0.58)]))
    for (x, y, ang, col, rib) in specs:
        nx, ny = tube(cv, x, y, 0.36, 0.13, ang, col)
        ribbon(cv, bez3((nx, ny), rib[0], rib[1], rib[2], 18) + rib[3:], mw(0.05, 0.022), col)


@tech('industrial')
def hz_tech_colorimetry(cv):
    pts, wp = horseshoe_m(0.50, 0.50, 0.80)
    cv.glow(poly(pts), '#ffffff', 0.04, 0.25)
    m = chroma_fill(cv, pts, wp, 0.80)
    cv.over('#ffffff', line(pts + [pts[0]], mw(0.010, 0.004)) * 0.75)
    tri = [(0.36, 0.33), (0.30, 0.66), (0.70, 0.62)]
    cv.over(INK, line(tri + [tri[0]], mw(0.016, 0.006)) * 0.55)
    cv.over('#ffffff', line(tri + [tri[0]], mw(0.009, 0.0035)))
    glowdot(cv, wp[0], wp[1], 0.012, '#ffffff', 0.8)


@tech('information')
def hz_tech_colour_management(cv):
    sw = ('#18c8e8', '#e0289a', '#f2dc1a', '#d8501e')
    # the screen
    S(cv, rrect(0.06, 0.36, 0.52, 0.72, 0.02), '#2a2e34', bv=0.015, gl=0.4, sh=0.4)
    cv.over('#14181e', R(0.085, 0.385, 0.495, 0.695))
    S(cv, poly([(0.24, 0.80), (0.34, 0.80), (0.32, 0.72), (0.26, 0.72)]), '#3a3e46', bv=0.006, sh=0.3)
    for i, c in enumerate(sw):
        x, y = 0.12 + (i % 2) * 0.18, 0.41 + (i // 2) * 0.14
        cv.over(c, R(x, y, x + 0.15, y + 0.11))
    cv.glow(R(0.085, 0.385, 0.495, 0.695), '#88ccff', 0.03, 0.2)
    # the printed sheet
    S(cv, rot(R(0.58, 0.32, 0.92, 0.80), -4, 0.75, 0.56), '#fbfaf6', bv=0.008, gl=0.2, sh=0.4)
    for i, c in enumerate(sw):
        x, y = 0.62 + (i % 2) * 0.15, 0.38 + (i // 2) * 0.14
        cv.over(c, rot(R(x, y, x + 0.12, y + 0.11), -4, 0.75, 0.56))
    print_rows(cv, 0.63, 0.88, 0.68, 0.74, 2, a=0.5)
    # the curved arrow linking them
    arr = bez3((0.30, 0.32), (0.36, 0.10), (0.66, 0.10), (0.74, 0.27), 24)
    S(cv, line(arr, mw(0.03, 0.012)), '#e8ecf2', bv=0.008, gl=0.5, sh=0.3)
    S(cv, poly([(0.68, 0.25), (0.80, 0.22), (0.75, 0.33)]), '#e8ecf2', bv=0.008, gl=0.5, sh=0.3)


@tech('nanotech', field='field')
def hz_tech_structural_colour(cv):
    cv.over('#04040a', R(XL, 0, XR, 1) * 0.6)
    # one wing scale, close up: a long tongue with a toothed tip, covered in fine parallel ridges, iridescent
    outline_ = [(0.36, 0.90), (0.28, 0.66), (0.30, 0.40), (0.38, 0.22), (0.43, 0.26), (0.48, 0.18), (0.53, 0.25), (0.58, 0.18),
                (0.63, 0.26), (0.68, 0.22), (0.78, 0.42), (0.80, 0.66), (0.72, 0.90), (0.54, 0.95)]
    m = rot(poly(outline_), -14, 0.54, 0.56)
    col = agrad('#2a4aff', '#40e0c8', 35)
    S(cv, m, col, bv=0.03, gl=0.8, sh=0.4, ol=0.6)
    rid = rot(lines([((x, 0.10), (x + 0.02, 0.98)) for x in np.arange(0.26, 0.84, 0.03)], mw(0.008, 0.003)), -14, 0.54, 0.56)
    cv.over('#0a1450', rid * m * 0.55)
    cv.add('#c8a0ff', blur(ell(0.48, 0.40, 0.10, 0.18), 0.05) * m * 0.6)
    cv.add('#a0fff0', blur(ell(0.64, 0.70, 0.08, 0.14), 0.05) * m * 0.45)
    cv.glow(m, '#4a6aff', 0.05, 0.25)
    # the butterfly the scale comes from, small in the corner
    bx, by = 0.22, 0.24
    for k in (-1, 1):
        S(cv, rot(ell(bx + k * 0.07, by - 0.02, 0.07, 0.05), 25 * k, bx + k * 0.07, by - 0.02), agrad('#3a6aff', '#1a2a8a', 60), bv=0.012, gl=0.8, sh=0.3, ol=0.5)
        S(cv, rot(ell(bx + k * 0.05, by + 0.06, 0.045, 0.04), -30 * k, bx + k * 0.05, by + 0.06), agrad('#3a6aff', '#1a2a8a', 60), bv=0.01, gl=0.7, sh=0.3, ol=0.5)
    S(cv, ell(bx, by + 0.02, 0.012, 0.07), '#1a1a22', bv=0.004, sh=0.2)


# ===================================================================================== buildings
@building('renaissance', 'interior', horizon=0.66)
def hz_colourmans_shop(cv):
    # shelves of powder jars behind the counter
    for y in (0.30, 0.54):
        S(cv, R(0.02, y, 0.98, y + 0.03), '#6a4426', bv=0.006, gl=0.2, sh=0.35)
    for i, c in enumerate((ULTRA, OCHRE, VERMIL, '#4a7a3a', '#f2ecdc', '#7a3a1a')):
        jar(cv, 0.10 + i * 0.16, 0.30, 0.11, 0.19, c)
    for i, c in enumerate(('#2a6a4a', '#e8b830', '#a8281e', '#3a3a8a', '#c87a4a')):
        jar(cv, 0.14 + i * 0.18, 0.54, 0.10, 0.17, c)
    # the counter, the grinding slab, the muller and its smear of blue
    S(cv, R(-0.1, 0.66, 1.1, 0.74), '#8a5a32', bv=0.008, gl=0.3, sh=0.4)
    S(cv, R(-0.1, 0.74, 1.1, 1.0), '#5a3a20', bv=0.006, sh=0.2)
    slab = poly([(0.20, 0.86), (0.80, 0.86), (0.74, 0.68), (0.26, 0.68)])
    S(cv, slab, vgrad('#e8eef0', '#b8c4c8', 0.68, 0.86), bv=0.01, gl=0.7, sh=0.4)
    sm = union(ell(0.44, 0.78, 0.14, 0.045), ell(0.36, 0.76, 0.06, 0.03))
    S(cv, sm, ULTRA, bv=0.01, gl=0.8, sh=0.0, ol=0.3)
    S(cv, poly([(0.54, 0.80), (0.66, 0.80), (0.63, 0.66), (0.57, 0.66)]), '#9a948a', bv=0.012, gl=0.4, sh=0.4)
    S(cv, ell(0.60, 0.65, 0.035, 0.02), '#a8a298', bv=0.008, gl=0.5, sh=0.2)
    S(cv, ell(0.60, 0.80, 0.07, 0.018), '#2a3ab8', bv=0.006, gl=0.6, sh=0.2)
    S(cv, ell(0.24, 0.80, 0.05, 0.03), OCHRE, bv=0.012, gl=0.3, sh=0.3)


@building('renaissance', 'workshop', horizon=0.78)
def hz_dyers_colour_academy(cv):
    # the tapestry loom behind
    S(cv, R(0.10, 0.20, 0.90, 0.74), '#6a4426', bv=0.01, gl=0.2, sh=0.35)
    cv.over(vgrad('#d8c8a0', '#b8a880', 0.24, 0.70), R(0.14, 0.24, 0.86, 0.70))
    cv.over('#8a7a5a', lines([((x, 0.24), (x, 0.70)) for x in np.arange(0.15, 0.86, 0.018)], mw(0.004, 0.0015)) * 0.6)
    cv.over('#8a2a3a', R(0.14, 0.56, 0.86, 0.70) * 0.85)
    cv.over('#2a3a7a', poly([(0.14, 0.62), (0.30, 0.56), (0.50, 0.64), (0.70, 0.56), (0.86, 0.62), (0.86, 0.66), (0.14, 0.66)]) * 0.85)
    # the pole of dyed hanks, blues to the left, madder reds to the right
    S(cv, R(0.02, 0.10, 0.98, 0.14), '#8a5a32', bv=0.006, gl=0.3, sh=0.35)
    cols = ['#1a2a6a', '#2a4a9a', '#4a6ac0', '#8aa8e0', '#f0d8c8', '#e8909a', '#c8404a', '#9a1e2a', '#6a1018']
    for i, c in enumerate(cols):
        x = 0.07 + i * 0.107
        m = union(poly([(x - 0.035, 0.12), (x + 0.035, 0.12), (x + 0.03, 0.42), (x, 0.46), (x - 0.03, 0.42)]), ell(x, 0.12, 0.035, 0.02))
        S(cv, m, vgrad(lighten(c, 0.1), darken(c, 0.15), 0.12, 0.46), bv=0.012, gl=0.3, sh=0.35)
        cv.over(darken(c, 0.35), lines([((x - 0.015, 0.16), (x - 0.012, 0.42)), ((x + 0.015, 0.16), (x + 0.012, 0.42))], mw(0.005, 0.002)) * 0.6)
    # the vat of indigo
    S(cv, poly([(0.26, 0.94), (0.74, 0.94), (0.78, 0.72), (0.22, 0.72)]), '#7a5232', bv=0.012, gl=0.25, sh=0.45)
    cv.over('#4a2e18', lines([((x, 0.72), (x + (x - 0.5) * 0.08, 0.94)) for x in np.arange(0.28, 0.76, 0.06)], mw(0.005, 0.002)) * 0.6)
    for y in (0.77, 0.89):
        D(cv, R(0.22 + (y - 0.72) * 0.18, y, 0.78 - (y - 0.72) * 0.18, y + 0.015), '#3a3a40', bv=0.003)
    S(cv, ell(0.50, 0.72, 0.28, 0.04), '#1a2a5a', bv=0.01, gl=0.7, sh=0.0)
    cv.add('#6a8ad8', ell(0.44, 0.715, 0.10, 0.012) * 0.5)


@building('renaissance', 'interior', horizon=0.72)
def hz_prism_cabinet(cv):
    cv.over(vgrad('#2a1e1a', '#14100e', 0.0, 0.72), R(XL, 0.0, XR, 0.72))
    # sunbeam through a hole in the shutter
    cv.over('#3a2a20', R(0.0, 0.10, 0.10, 0.40))
    beam = poly([(0.06, 0.24), (0.06, 0.27), (0.42, 0.33), (0.42, 0.31)])
    cv.glow(beam, '#fff8e0', 0.02, 0.6)
    cv.over('#fffaf0', beam)
    # the mahogany cabinet with its brass-mounted prism on top
    S(cv, R(0.18, 0.42, 0.66, 0.92), vgrad('#8a3a22', '#4a1a10', 0.42, 0.92), bv=0.014, gl=0.35, sh=0.45)
    for x0 in (0.22, 0.43):
        D(cv, R(x0, 0.47, x0 + 0.19, 0.86), '#6a2a18', bv=0.008, depth=-1)
        cv.over('#c8e0e8', R(x0 + 0.02, 0.50, x0 + 0.17, 0.83) * 0.18)
        for y in (0.60, 0.72):
            D(cv, R(x0 + 0.02, y, x0 + 0.17, y + 0.01), '#d8b04a', bv=0.002)
    S(cv, ell(0.25, 0.58, 0.02), '#ffffff', bv=0.004, gl=0.8, sh=0.1)
    S(cv, R(0.16, 0.40, 0.68, 0.44), '#9a4a2a', bv=0.006, gl=0.4, sh=0.3)
    S(cv, R(0.40, 0.33, 0.48, 0.40), BRASS, bv=0.006, gl=0.6, sh=0.3)
    prism(cv, 0.44, 0.27, 0.15)
    # the spectrum thrown onto a white card on its stand
    S(cv, R(0.78, 0.20, 0.94, 0.56), '#f6f4ec', bv=0.006, gl=0.2, sh=0.4)
    S(cv, R(0.85, 0.56, 0.87, 0.90), BRASS, bv=0.004, gl=0.5, sh=0.3)
    S(cv, ell(0.86, 0.90, 0.06, 0.015), BRASS, bv=0.004, gl=0.5, sh=0.3)
    for i, c in enumerate(SPECTRUM):
        y0 = 0.24 + i * 0.042
        cv.over(c, poly([(0.48, 0.265 + i * 0.004), (0.48, 0.27 + i * 0.004), (0.80, y0 + 0.042), (0.80, y0)]) * 0.35)
        cv.over(c, R(0.80, y0, 0.92, y0 + 0.042) * 0.95)


@building('renaissance', 'workshop', horizon=0.74)
def hz_prussian_blue_works(cv):
    # the drying rack of blue cakes on the right
    S(cv, R(0.60, 0.16, 0.94, 0.84), '#6a4a2a', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#2a1c10', R(0.63, 0.19, 0.91, 0.81))
    for i, y in enumerate((0.30, 0.48, 0.66, 0.84)):
        S(cv, R(0.60, y - 0.02, 0.94, y), '#8a6a3a', bv=0.004, gl=0.3, sh=0.3)
        for j in range(4):
            x = 0.65 + j * 0.068
            S(cv, R(x, y - 0.07, x + 0.05, y - 0.02), vgrad('#2a4a9a', '#0e1e4a', y - 0.07, y - 0.02), bv=0.008, gl=0.4, sh=0.3)
    # the stone vat of deep blue, the paddle standing in it
    S(cv, poly([(0.04, 0.92), (0.58, 0.92), (0.60, 0.56), (0.02, 0.56)]), vgrad('#a8a49a', '#6a665e', 0.56, 0.92), bv=0.016, gl=0.25, sh=0.45)
    cv.over('#4a4840', lines([((0.03, y), (0.59, y)) for y in (0.68, 0.80)], mw(0.006, 0.0025)) * 0.5)
    S(cv, ell(0.31, 0.56, 0.29, 0.06), '#7a766c', bv=0.01, gl=0.3, sh=0.2)
    S(cv, ell(0.31, 0.565, 0.25, 0.045), rgrad(0.26, 0.55, 0.3, '#2a5ac8', '#0a1a4a'), bv=0.01, gl=0.8, sh=0.0)
    cv.add('#8ab0ff', ell(0.24, 0.555, 0.07, 0.01) * 0.6)
    limb(cv, [(0.36, 0.56), (0.50, 0.12)], mw(0.026, 0.011), '#9a6a3a')
    S(cv, rot(R(0.33, 0.52, 0.39, 0.60), -18, 0.36, 0.56), '#1a3a8a', bv=0.006, gl=0.4, sh=0.1)
    cv.over('#2a4aa8', ells([(0.08, 0.95, 0.04, 0.012), (0.20, 0.97, 0.03, 0.01)]) * 0.8)


@building('renaissance', 'workshop', horizon=0.76)
def hz_artists_colour_works(cv):
    cv.over(vgrad('#8a7a62', '#5a4a38', 0.0, 0.76), R(XL, 0.0, XR, 0.76))
    # the iron frame of the triple-roll mill
    for x in (0.10, 0.84):
        S(cv, R(x, 0.24, x + 0.06, 0.70), '#2e3036', bv=0.008, gl=0.4, sh=0.35)
    S(cv, R(0.08, 0.66, 0.92, 0.72), '#2e3036', bv=0.006, gl=0.3, sh=0.3)
    # three granite rollers, side by side and stepping down towards us
    for i, (y, c) in enumerate(((0.32, '#a8a6a0'), (0.42, '#9a9890'), (0.52, '#b0aea8'))):
        m = rrect(0.14, y - 0.045, 0.86, y + 0.045, 0.045)
        S(cv, m, vgrad(lighten(c, 0.25), darken(c, 0.35), y - 0.045, y + 0.045), bv=0.02, gl=0.5, sh=0.35)
        tex(cv, m, 0.15, 60)
        S(cv, ell(0.86, y, 0.02, 0.045), darken(c, 0.2), bv=0.006, sh=0.0)
    # the thick red colour between the first two rollers, a ribbon running off the last into the tray
    S(cv, union(ell(0.50, 0.37, 0.26, 0.03), ell(0.36, 0.365, 0.08, 0.035), ell(0.62, 0.372, 0.07, 0.03)), '#c82a1e', bv=0.015, gl=0.8, sh=0.2)
    S(cv, union(R(0.18, 0.565, 0.82, 0.585), poly([(0.40, 0.58), (0.60, 0.58), (0.62, 0.64), (0.38, 0.64)])), '#d0301e', bv=0.008, gl=0.8, sh=0.2)
    S(cv, R(0.32, 0.62, 0.68, 0.66), '#5a5e66', bv=0.006, gl=0.5, sh=0.3)
    # the crate of filled tubes
    S(cv, R(0.18, 0.78, 0.82, 0.94), '#a87a48', bv=0.01, gl=0.25, sh=0.4)
    cv.over('#6a4a24', lines([((0.18, 0.86), (0.82, 0.86))], mw(0.006, 0.0025)) * 0.6)
    for i in range(7):
        x = 0.22 + i * 0.08
        S(cv, rot(rrect(x - 0.02, 0.70, x + 0.02, 0.80, 0.008), 6, x, 0.76), '#e4e6ea', bv=0.006, gl=0.6, sh=0.3)
        D(cv, rot(R(x - 0.02, 0.73, x + 0.02, 0.76), 6, x, 0.76), ('#c82a1e', '#e88a1a', '#2a3ab8', '#1e8a6a')[i % 4], bv=0.003)


@building('renaissance', 'industrial', tod='day', horizon=0.62, ground='#8a7a62')
def hz_pigment_works(cv):
    # the brick works and its two tall chimneys
    for x, h in ((0.24, 0.50), (0.40, 0.42)):
        S(cv, poly([(x - 0.03, 0.40), (x + 0.03, 0.40), (x + 0.02, 0.40 - h * 0.75), (x - 0.02, 0.40 - h * 0.75)]), vgrad('#b0543a', '#7a3424', 0.0, 0.4), bv=0.008, gl=0.15, sh=0.3)
        smoke(cv, x + 0.01, 0.40 - h * 0.78, 0.04, n=4, col='#d8d2c8', a=0.55)
    b = house(cv, 0.42, 0.70, 0.70, 0.30, wall='#a84e34', roof='shed', roofc='#5a4a42', windows='arched', courses='brick')
    S(cv, R(0.66, 0.50, 0.74, 0.70), '#3a2a22', bv=0.004, sh=0.1)
    # the yard: open barrels of bright powder
    for (x, y, c) in ((0.22, 0.88, CHROME), (0.42, 0.90, VIRID), (0.62, 0.88, ULTRA), (0.80, 0.84, '#e8601a'), (0.32, 0.80, '#2a4a9a')):
        S(cv, R(x - 0.07, y - 0.12, x + 0.07, y), vgrad('#a87a48', '#6a4426', y - 0.12, y), bv=0.012, gl=0.3, sh=0.4)
        for yy in (y - 0.09, y - 0.03):
            D(cv, R(x - 0.07, yy, x + 0.07, yy + 0.012), '#3a3a40', bv=0.002)
        S(cv, ell(x, y - 0.12, 0.07, 0.022), c, bv=0.01, gl=0.5, sh=0.0)
        S(cv, ell(x, y - 0.13, 0.045, 0.018), lighten(c, 0.15), bv=0.01, gl=0.5, sh=0.0)


@building('industrial', 'interior', horizon=0.64)
def hz_colour_standards_office(cv):
    S(cv, R(-0.1, 0.64, 1.1, 1.0), vgrad('#7a5232', '#4a2e1a', 0.64, 1.0), bv=0.006, gl=0.2, sh=0.3)
    # a fan deck spread on the desk: strips of graded swatches, one hue each
    px, py = 0.40, 0.86
    n = 9
    for i in range(n):
        ang = 70 - i * 15
        a = math.radians(ang)
        hue = i / n
        for j in range(5):
            r0, r1 = 0.14 + j * 0.10, 0.14 + (j + 1) * 0.10
            pts = []
            for rr, aa in ((r0, a - 0.11), (r1, a - 0.11), (r1, a + 0.11), (r0, a + 0.11)):
                pts.append((px + rr * math.cos(aa), py - rr * math.sin(aa)))
            S(cv, poly(pts), hsv(hue, 0.25 + 0.17 * j, 0.95 - 0.08 * j), bv=0.003, gl=0.2, sh=0.25 if j == 4 else 0.1, ol=0.45)
    S(cv, ell(px, py, 0.03), BRASS, bv=0.006, gl=0.7, sh=0.3)
    magnifier(cv, 0.80, 0.78, 0.30)


@building('industrial', 'lab', horizon=0.70)
def hz_colorimetry_laboratory(cv):
    S(cv, R(-0.1, 0.70, 1.1, 0.76), '#4a3a2a', bv=0.006, gl=0.2, sh=0.35)
    # the split field the observer sees, framed on the wall
    S(cv, ell(0.76, 0.24, 0.12), '#2a2a2e', bv=0.01, gl=0.4, sh=0.35)
    cv.over('#d8a830', pie(0.76, 0.24, 0.10, 90, 270))
    cv.over('#c8a838', pie(0.76, 0.24, 0.10, 270, 450))
    cv.over('#ffffff', R(0.755, 0.14, 0.765, 0.34) * 0.5)
    # the instrument: a black tube on a brass pillar, eyepiece left, two coloured lamps at the far end
    S(cv, R(0.30, 0.46, 0.36, 0.70), BRASS, bv=0.008, gl=0.6, sh=0.35)
    S(cv, ell(0.33, 0.70, 0.10, 0.02), BRASS, bv=0.006, gl=0.6, sh=0.3)
    S(cv, rot(rrect(0.10, 0.38, 0.66, 0.48, 0.04), 6, 0.38, 0.43), '#1e1e22', bv=0.02, gl=0.5, sh=0.4)
    S(cv, rot(R(0.04, 0.395, 0.12, 0.465), 6, 0.38, 0.43), '#3a3a40', bv=0.008, gl=0.5, sh=0.2)
    S(cv, rot(R(0.30, 0.37, 0.36, 0.49), 6, 0.38, 0.43), BRASS, bv=0.004, gl=0.6, sh=0.1)
    for (x, y, c) in ((0.70, 0.34, '#ff3a2a'), (0.72, 0.50, '#30e050')):
        S(cv, R(x - 0.04, y - 0.05, x + 0.04, y + 0.05), '#2a2a30', bv=0.008, gl=0.4, sh=0.3)
        cv.glow(ell(x - 0.045, y, 0.03), c, 0.04, 0.9)
        S(cv, ell(x - 0.045, y, 0.022), c, bv=0.006, gl=0.8, sh=0.0)
    S(cv, R(0.84, 0.56, 0.92, 0.70), '#2a2a30', bv=0.006, gl=0.4, sh=0.3)
    cv.glow(ell(0.84, 0.62, 0.025), '#3a7aff', 0.03, 0.9)
    S(cv, ell(0.84, 0.62, 0.018), '#3a7aff', bv=0.004, gl=0.8, sh=0.0)


@building('information', 'lab', horizon=0.82)
def hz_colour_proofing_house(cv):
    cv.over(vgrad('#8a8e94', '#62666c', 0.0, 0.82), R(XL, 0.0, XR, 0.82))
    # the viewing booth: grey walls, daylight tubes under its hood
    S(cv, poly([(0.06, 0.88), (0.94, 0.88), (0.90, 0.20), (0.10, 0.20)]), '#7a7e84', bv=0.012, gl=0.25, sh=0.45)
    S(cv, R(0.04, 0.10, 0.96, 0.22), '#5a5e64', bv=0.01, gl=0.3, sh=0.4)
    for x0 in (0.12, 0.54):
        tb = rrect(x0, 0.19, x0 + 0.34, 0.215, 0.012)
        cv.glow(tb, '#f4f8ff', 0.04, 0.9)
        S(cv, tb, '#ffffff', bv=0.006, gl=0.8, sh=0.0)
    cv.add('#e8f0ff', blur(poly([(0.12, 0.22), (0.88, 0.22), (0.92, 0.88), (0.08, 0.88)]), 0.05) * 0.2)
    cv.over('#9a9ea4', poly([(0.14, 0.80), (0.86, 0.80), (0.84, 0.26), (0.16, 0.26)]))
    # the proof sheet clipped up: a picture block, colour bars, crop marks
    S(cv, R(0.24, 0.30, 0.76, 0.76), '#fcfcfa', bv=0.006, gl=0.15, sh=0.4)
    for x in (0.34, 0.66):
        S(cv, R(x - 0.025, 0.27, x + 0.025, 0.32), '#2a2a2e', bv=0.004, gl=0.5, sh=0.2)
    cv.over(vgrad('#3a8ad8', '#e8c040', 0.36, 0.58), R(0.30, 0.36, 0.70, 0.58))
    cv.over('#2a6a3a', poly([(0.30, 0.58), (0.30, 0.50), (0.42, 0.44), (0.54, 0.52), (0.62, 0.46), (0.70, 0.50), (0.70, 0.58)]))
    cv.over('#f8e080', ell(0.60, 0.42, 0.03))
    for i, c in enumerate(('#18c0e8', '#e0289a', '#f2dc1a', '#1a1a1e', '#2a3ab8', '#d8281e', '#2a9a3a')):
        cv.over(c, R(0.30 + i * 0.057, 0.63, 0.30 + (i + 1) * 0.057 - 0.006, 0.69))
    cv.over(INK, lines([((0.26, 0.33), (0.29, 0.33)), ((0.29, 0.30), (0.29, 0.33)), ((0.71, 0.33), (0.74, 0.33)), ((0.71, 0.30), (0.71, 0.33)),
                        ((0.26, 0.73), (0.29, 0.73)), ((0.71, 0.73), (0.74, 0.73))], mw(0.005, 0.002)) * 0.7)


@building('nanotech', 'lab', horizon=0.80)
def hz_photonic_pigment_plant(cv):
    cv.over(vgrad('#3a4048', '#1e2228', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    S(cv, R(-0.1, 0.80, 1.1, 1.0), '#4a5058', bv=0.004, sh=0.2)
    # the steel hopper on its legs
    for x in (0.26, 0.74):
        S(cv, R(x - 0.015, 0.08, x + 0.015, 0.46), '#7a828c', bv=0.006, gl=0.4, sh=0.3)
    S(cv, poly([(0.20, 0.08), (0.80, 0.08), (0.56, 0.36), (0.44, 0.36)]), vgrad('#c8d0da', '#6a727c', 0.08, 0.36), bv=0.016, gl=0.6, sh=0.4)
    S(cv, R(0.45, 0.36, 0.55, 0.42), '#5a626c', bv=0.006, gl=0.4, sh=0.3)
    # the stream of flakes, glinting
    rng = cv.rng
    for i in range(36):
        y = 0.43 + 0.24 * rng.random()
        x = 0.50 + (rng.random() - 0.5) * (0.04 + (y - 0.43) * 0.25)
        c = mix('#3a6aff', '#40e8b0', rng.random())
        S(cv, rot(R(x - 0.008, y - 0.004, x + 0.008, y + 0.004), rng.uniform(0, 180), x, y), c, bv=0.002, gl=0.9, sh=0.0, ol=0.2)
        if i % 5 == 0:
            glowdot(cv, x, y, 0.004, '#e0fff8', 0.7)
    # the clear drum filling with shimmering colour
    drum = rrect(0.24, 0.62, 0.76, 0.94, 0.04)
    S(cv, drum, '#c8dce8', bv=0.012, gl=0.6, sh=0.4, ol=0.5)
    fill = rrect(0.26, 0.74, 0.74, 0.92, 0.03)
    cv.over(agrad('#2a4aff', '#30d8a8', 20), fill)
    tex(cv, fill, 0.35, 70)
    cv.add('#c0a0ff', blur(ell(0.42, 0.78, 0.10, 0.03), 0.02) * 0.6)
    cv.add('#ffffff', R(0.28, 0.64, 0.31, 0.92) * 0.35)
    for y in (0.66, 0.90):
        D(cv, R(0.24, y, 0.76, y + 0.012), '#7a828c', bv=0.003)


# ===================================================================================== wonders
def _goethe_splash(cv):
    # the study: a window on the left, the white wall beside it fringed with yellow and blue where the edge of the
    # frame is seen through the prism; watercolour boxes on the table
    S(cv, R(-0.22, 0.06, 0.02, 0.56), '#5a4a3a', bv=0.006, sh=0.3)
    cv.over(vgrad('#d8e4ec', '#eef2f2', 0.08, 0.54), R(-0.20, 0.08, 0.00, 0.54))
    cv.over('#5a4a3a', union(R(-0.106, 0.08, -0.094, 0.54), R(-0.20, 0.30, 0.0, 0.312)))
    cv.over('#e8d830', R(0.02, 0.06, 0.05, 0.56) * 0.75)
    cv.over('#f0a020', R(0.05, 0.06, 0.065, 0.56) * 0.5)
    cv.over('#3a5ad8', R(-0.25, 0.06, -0.22, 0.56) * 0.6)
    cv.add('#fff8e8', blur(poly([(-0.20, 0.56), (0.0, 0.56), (0.30, 0.92), (-0.12, 0.92)]), 0.05) * 0.18)
    for (x, y) in ((0.98, 0.74), (1.10, 0.76)):
        S(cv, R(x, y - 0.03, x + 0.10, y + 0.03), '#2a2a2e', bv=0.006, gl=0.4, sh=0.35)
        for j, c in enumerate(('#d8201e', '#f2c81a', '#2a4ab8', '#2a8a3a')):
            cv.over(c, R(x + 0.008 + j * 0.023, y - 0.018, x + 0.026 + j * 0.023, y + 0.012))
    S(cv, R(1.06, 0.62, 1.08, 0.72), '#d8c8a0', bv=0.003, sh=0.2)
    # framed colour plates on the wall to the right
    for x in (1.02, 1.14):
        S(cv, R(x, 0.14, x + 0.09, 0.30), '#6a4426', bv=0.006, sh=0.3)
        cv.over('#f2ead6', R(x + 0.01, 0.15, x + 0.08, 0.29))
        wheel(cv, x + 0.045, 0.22, 0.03, n=6, s0=0.65)


@wonder('renaissance', 'interior', people='none', splash=_goethe_splash, horizon=0.64)
def hz_theory_of_colours(cv):
    cv.over(vgrad('#d8ccb0', '#b0a488', 0.0, 0.64), R(XL, 0.0, XR, 0.64))
    S(cv, R(XL if not ICON else -0.1, 0.64, XR if not ICON else 1.1, 1.0), vgrad('#8a6a42', '#5a4228', 0.64, 1.0), bv=0.006, gl=0.2, sh=0.3)
    sc, oy = (1.0, 0.0) if ICON else (0.70, 0.29)

    def P(x, y):
        return (0.5 + (x - 0.5) * sc, oy + y * sc)
    # the watercolour wheel on its sheet
    S(cv, poly([P(0.12, 0.66), P(0.86, 0.62), P(0.82, 0.08), P(0.16, 0.10)]), '#f6f0e0', bv=0.006, gl=0.1, sh=0.35)
    wx, wy = P(0.49, 0.36)
    wheel(cv, wx, wy, 0.25 * sc, n=6, s0=0.78, wet=True)
    cv.over('#f6f0e0', ell(wx, wy, 0.07 * sc))
    cv.over(INK, ring(wx, wy, 0.07 * sc, 0.07 * sc, mw(0.006, 0.0025)) * 0.5)
    # the thick old book lying open across the bottom of the wheel
    S(cv, poly([P(0.10, 0.94), P(0.84, 0.94), P(0.82, 0.56), P(0.12, 0.56)]), '#7a4a26', bv=0.012 * sc, gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(4):
            off = 0.01 * (4 - j)
            S(cv, poly([P(0.47, 0.60 + off), P(0.47 + k * 0.33, 0.57 + off), P(0.47 + k * 0.33, 0.88 + off), P(0.47, 0.91 + off)]),
              '#d8ccac' if j < 3 else '#f6efdc', bv=0.003, gl=0.1, sh=0.15, ol=0.35)
    print_rows(cv, P(0.18, 0)[0], P(0.42, 0)[0], P(0, 0.65)[1], P(0, 0.86)[1], 7, a=0.55, w=None if ICON else 0.0022)
    print_rows(cv, P(0.52, 0)[0], P(0.76, 0)[0], P(0, 0.72)[1], P(0, 0.86)[1], 5, a=0.55, w=None if ICON else 0.0022)
    cv.over('#d8b830', R(P(0.53, 0)[0], P(0, 0.63)[1], P(0.75, 0)[0], P(0, 0.68)[1]))
    cv.over('#2a4ab8', R(P(0.53, 0)[0], P(0, 0.68)[1], P(0.75, 0)[0], P(0, 0.70)[1]))
    cv.mul(blur(R(P(0.45, 0)[0], P(0, 0.58)[1], P(0.49, 0)[0], P(0, 0.94)[1]), 0.012 * sc), 0.35)
    # the small prism beside it
    prism(cv, *P(0.86, 0.80), 0.20 * sc, ang=-8)


def _munsell_splash(cv):
    # the studio: students at easels copying samples, framed chip charts on the walls
    for (x, d, coat) in ((-0.14, 1, '#4a5a7a'), (0.06, 1, '#7a4a3a'), (1.12, -1, '#5a6a4a')):
        S(cv, poly([(x + d * 0.08, 0.92), (x + d * 0.10, 0.92), (x + d * 0.13, 0.48), (x + d * 0.11, 0.48)]), '#8a6a42', bv=0.004, sh=0.25)
        S(cv, poly([(x + d * 0.04, 0.92), (x + d * 0.06, 0.92), (x + d * 0.13, 0.48), (x + d * 0.11, 0.48)]), '#7a5a32', bv=0.004, sh=0.25)
        bx = x + d * 0.115
        S(cv, R(bx - 0.06, 0.50, bx + 0.06, 0.66), '#f4eedc', bv=0.004, gl=0.1, sh=0.3)
        for j in range(3):
            for i in range(3):
                cv.over(hsv(0.08 * j + (0.0 if d > 0 else 0.5), 0.3 + 0.2 * i, 0.9 - 0.15 * j), R(bx - 0.045 + i * 0.032, 0.52 + j * 0.045, bx - 0.02 + i * 0.032, 0.555 + j * 0.045))
        figure(cv, x - d * 0.04, 0.97, 0.30, d=d, pose='hold', coat=coat, legs='#2a2a30', skin=SKINS[(int(abs(x) * 10)) % 4], hat='hair')
    # students gathered round the table to look at the tree
    figure(cv, 0.20, 0.98, 0.36, d=1, pose='point', coat='#6a4a5a', legs='#2a2a30', skin=SKINS[2], hat='hair')
    figure(cv, 0.86, 0.98, 0.36, d=-1, pose='stand', coat='#3a5a6a', robe='#3a4a5a', skin=SKINS[0], hat='bun')
    for x in (-0.20, 1.04):
        S(cv, R(x, 0.10, x + 0.14, 0.32), '#6a4426', bv=0.006, sh=0.3)
        cv.over('#f2ecdc', R(x + 0.01, 0.11, x + 0.13, 0.31))
        for j in range(4):
            for i in range(5):
                cv.over(hsv(0.6 if x > 0 else 0.05, 0.15 + 0.17 * i, 0.95 - 0.17 * j), R(x + 0.015 + i * 0.023, 0.12 + j * 0.046, x + 0.033 + i * 0.023, 0.16 + j * 0.046))


@wonder('industrial', 'interior', people='none', splash=_munsell_splash, horizon=0.80)
def hz_munsell_color_system(cv):
    # display name "Munsell's Atlas of Color": the icon is the open atlas (1915) with two of its charts; the splash
    # is the studio where the table-sized colour tree stands beside the atlas
    cv.over(vgrad('#6a7480', '#454c56', 0.0, 0.80), R(XL, 0.0, XR, 0.80))
    S(cv, R(XL if not ICON else -0.1, 0.80, XR if not ICON else 1.1, 1.0), vgrad('#8a6a42', '#5a4228', 0.80, 1.0), bv=0.006, gl=0.2, sh=0.3)
    cv.add('#fff4e0', blur(ell(0.50, 0.40, 0.36, 0.40), 0.06) * 0.25)
    if ICON:
        munsell_atlas(cv, 1.0, 0.0, 0.0)
        return
    # the table with the tree of chips on its little stand and the atlas lying open beside it
    S(cv, R(0.16, 0.70, 0.84, 0.74), vgrad('#9a6a3a', '#6a4422', 0.70, 0.74), bv=0.006, gl=0.3, sh=0.4)
    for x in (0.19, 0.79):
        S(cv, R(x, 0.74, x + 0.025, 0.92), '#5a3a20', bv=0.004, sh=0.3)
    chips_tree(cv, 0.38, 0.705, 0.27)
    munsell_atlas(cv, 0.24, 0.50, 0.50)


def munsell_atlas(cv, sc, ox, oy):
    """The Munsell atlas lying open (coords of the icon, scaled by sc and moved by ox, oy): a dark cloth binding, two
    charts of painted chips on grey card - one hue a page, value in rows from light to dark, chroma outwards in columns,
    rows of unequal length, the neutral grey scale down the inner edge. No text."""
    def P(x, y):
        return (ox + x * sc, oy + y * sc)

    def Q(x0, y0, x1, y1):
        a, b = P(x0, y0), P(x1, y1)
        return R(a[0], a[1], b[0], b[1])
    S(cv, poly([P(0.04, 0.88), P(0.96, 0.88), P(0.94, 0.16), P(0.06, 0.16)]), '#24262e', bv=0.012 * max(sc, 0.3), gl=0.3, sh=0.5)
    for k in (-1, 1):
        for j in range(3):
            off = 0.01 * (3 - j)
            S(cv, poly([P(0.5, 0.22 + off), P(0.5 + k * 0.42, 0.19 + off), P(0.5 + k * 0.42, 0.82 + off), P(0.5, 0.85 + off)]),
              '#c8c4bc' if j < 2 else '#e8e6e0', bv=0.003, gl=0.1, sh=0.15, ol=0.35)
    reach = {-1: (2, 3, 5, 6, 6, 5, 4, 2), 1: (3, 4, 5, 6, 6, 6, 5, 3)}
    hue = {-1: 0.07, 1: 0.62}
    for k in (-1, 1):
        cv.over('#bcbab4', Q(0.5 + k * 0.03, 0.26, 0.5 + k * 0.40, 0.80) * 0.6)
        for r_ in range(8):
            y = 0.28 + r_ * 0.064
            v = 0.94 - r_ * 0.085
            g = int(255 * v)
            cv.over('#%02x%02x%02x' % (g, g, g), Q(0.5 + k * 0.045, y, 0.5 + k * 0.085, y + 0.05))
            for c in range(reach[k][r_]):
                x = 0.5 + k * (0.10 + c * 0.048)
                S(cv, Q(x, y, x + k * 0.04, y + 0.05), hsv(hue[k], 0.14 + 0.15 * c, v), bv=0.003 * sc, gl=0.2, sh=0.12, ol=0.3)
    cv.mul(blur(Q(0.47, 0.20, 0.53, 0.86), 0.015 * sc), 0.35)


def _lab_splash(cv):
    # the laboratory: observers in white coats at instruments with eyepieces, the horseshoe chart on the wall, ledgers
    pts, wp = horseshoe_m(-0.10, 0.26, 0.30)
    S(cv, R(-0.24, 0.06, 0.04, 0.44), '#f6f4ee', bv=0.006, gl=0.1, sh=0.3)
    chroma_fill(cv, pts, wp, 0.30, 0.9)
    cv.over(INK, line(pts + [pts[0]], 0.002) * 0.6)
    for (x, d) in ((-0.12, 1), (1.10, -1)):
        S(cv, R(x - 0.12, 0.70, x + 0.14, 0.74), '#4a3a2a', bv=0.006, sh=0.3)
        S(cv, rot(rrect(x - 0.02, 0.58, x + 0.12, 0.62, 0.015), -8 * d, x + 0.05, 0.60), '#1e1e22', bv=0.008, gl=0.5, sh=0.3)
        S(cv, R(x + 0.04, 0.62, x + 0.06, 0.70), BRASS, bv=0.004, gl=0.6, sh=0.2)
        figure(cv, x - d * 0.07, 0.97, 0.32, d=d, pose='sit', coat='#f2f2ee', legs='#3a3a40', skin=SKINS[1 + (x > 0)], hat='hair')
        for i in range(3):
            S(cv, R(x + 0.08 - d * 0.0, 0.68 - i * 0.012, x + 0.13, 0.70 - i * 0.012), ('#2a3a5a', '#5a2a2a', '#2a4a3a')[i], bv=0.003, sh=0.15)


@wonder('industrial', 'lab', national=True, people='none', splash=_lab_splash, horizon=0.78)
def hz_capstone_palette(cv):
    S(cv, R(XL if not ICON else -0.1, 0.78, XR if not ICON else 1.1, 1.0), '#8a929c', bv=0.004, sh=0.2)
    # the lamp hanging above
    limb(cv, [(0.50, 0.0), (0.50, 0.10)], mw(0.008, 0.003), '#3a3a40')
    S(cv, poly([(0.36, 0.20), (0.64, 0.20), (0.56, 0.10), (0.44, 0.10)]), '#3a4a42', bv=0.01, gl=0.5, sh=0.3)
    cv.glow(ell(0.50, 0.21, 0.10, 0.02), '#fff4d0', 0.04, 0.9)
    cv.add('#fff4d8', blur(poly([(0.38, 0.21), (0.62, 0.21), (0.92, 0.74), (0.08, 0.74)]), 0.04) * 0.25)
    # the steel table and the glass case
    S(cv, R(0.06, 0.70, 0.94, 0.75), '#5a626c', bv=0.006, gl=0.4, sh=0.35)
    for x in (0.10, 0.86):
        S(cv, R(x, 0.75, x + 0.04, 0.96), '#5a626c', bv=0.004, sh=0.3)
    case_ = R(0.10, 0.36, 0.90, 0.70)
    S(cv, case_, '#dce8ee', bv=0.006, gl=0.5, sh=0.4, ol=0.6)
    cv.over('#eef4f6', case_ * 0.0)
    S(cv, R(0.10, 0.66, 0.90, 0.70), '#c8ccd2', bv=0.004, gl=0.4, sh=0.2)
    # the calibration tiles standing in their rack, graded round the hues
    for i in range(8):
        x = 0.15 + i * 0.088
        col = hsv(i / 8.0, 0.65, 0.88) if i < 7 else '#f4f4f0'
        S(cv, rrect(x, 0.44, x + 0.072, 0.64, 0.01), col, bv=0.01, gl=0.7, sh=0.3, ol=0.5)
        D(cv, R(x + 0.012, 0.615, x + 0.032, 0.625), darken(col, 0.3), bv=0.002)
    S(cv, R(0.12, 0.63, 0.88, 0.66), '#3a3e46', bv=0.004, gl=0.3, sh=0.2)
    cv.add('#ffffff', poly([(0.14, 0.37), (0.22, 0.37), (0.16, 0.69), (0.12, 0.69)]) * 0.35)
    cv.over('#7a8a96', ring(0.5, 0.53, 0.40, 0.17, 0.0) * 0.0 + (case_ - R(0.11, 0.37, 0.89, 0.69)).clip(0, 1) * 0.6)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jo', procs=4)
