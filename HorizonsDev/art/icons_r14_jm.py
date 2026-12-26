"""Round 14 "Cavalcade" - thread JM "the Measure" (weights, measures, standards): 6 technology icons, 10 building icons,
2 World Wonders (Mensa Ponderaria of Pompeii, Kibble Balance) and the capstone National Standards Laboratory (icon +
splash) of content/r14/staging/JM/_work/art_JM.tsv. Painter r14-art-t3, 2026-12-06.

Stamps and verification marks are plain struck rings and dots (no crowns or state emblems); instrument displays show
bars and segments, never digits. The Mensa Ponderaria is drawn as the Pompeii table is: a long limestone slab with
measuring cavities of several sizes, set against the forum wall of the Temple of Apollo, Vesuvius beyond. The Kibble
balance follows the NIST / NPL design (a balance wheel above, the coil in a magnet below), shown under glass as the
request asks.

    python icons_r14_jm.py [ids] --procs 4                                                         -> out/r14_jm/icon
    $env:PAINT_MODE='splash'; python icons_r14_jm.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jm/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex, specks, basket                     # noqa: F401
from icons_r11_pa import arcade, rarch                                          # noqa: F401
from icons_r11_ea import window_lit                                             # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05

BRONZE = '#b8823a'
PATINA = '#4a9a7a'
PEWTER = '#9aa0a4'
GLASSC = '#d8ecf8'


# ===================================================================================== helpers
def chain(cv, a, b, col='#4a4038', w=None):
    cv.over(col, line([a, b], w or mw(0.006, 0.002)) * 0.9)


def weight(cv, x, base, s, col=BRASS, knob=True):
    """A cylindrical test weight with a knob (s = height)."""
    w = s * 0.75
    body = union(rect(x - w / 2, base - s * 0.75, x + w / 2, base - s * 0.08), ell(x, base - s * 0.08, w / 2, s * 0.08), ell(x, base - s * 0.75, w / 2, s * 0.08))
    S(cv, body, hgrad(lighten(col, 0.3), darken(col, 0.3), x - w / 2, x + w / 2), bv=s * 0.08, gl=0.6, sh=0.35)
    D(cv, ell(x, base - s * 0.75, w / 2, s * 0.08), lighten(col, 0.15), gl=0.5)
    if knob:
        S(cv, union(rect(x - w * 0.12, base - s * 0.90, x + w * 0.12, base - s * 0.75), ell(x, base - s * 0.92, w * 0.22, s * 0.08)), col, bv=s * 0.04, gl=0.6, sh=0.2)


def vessel(cv, x, base, w, h, col=BRONZE, seal=True):
    """A cylindrical bronze dry measure with a flared lip and a struck seal on its side."""
    S(cv, union(rect(x - w / 2, base - h, x + w / 2, base - w * 0.08), ell(x, base - w * 0.08, w / 2, w * 0.1)),
      hgrad(lighten(col, 0.3), darken(col, 0.35), x - w / 2, x + w / 2), bv=w * 0.08, gl=0.55, sh=0.4)
    cv.over(PATINA, blur(ell(x - w * 0.25, base - h * 0.2, w * 0.18, h * 0.15), 0.01) * 0.55)
    S(cv, ell(x, base - h, w * 0.56, w * 0.13), lighten(col, 0.2), bv=0.006, gl=0.5, sh=0.1)
    D(cv, ell(x, base - h + w * 0.01, w * 0.46, w * 0.09), '#2a1a0a', depth=-1)
    for k in (0.22, 0.75):
        D(cv, rect(x - w / 2, base - h * k - h * 0.03, x + w / 2, base - h * k), darken(col, 0.2))
    if seal:
        D(cv, ring(x, base - h * 0.48, w * 0.14, w * 0.14, mw(0.010, 0.004)), darken(col, 0.45))
        D(cv, ell(x, base - h * 0.48, w * 0.05), darken(col, 0.45))


def beam_scale(cv, cx, top, L, drop, panw, col='#6a4a2a', load=None, chain_col='#3a3a3a', tilt=0.0):
    """An equal-arm beam scale hanging from a hook: beam of length L, pans hanging `drop` below its ends."""
    thin(cv, line([(cx, top - 0.06), (cx, top)], mw(0.012, 0.004)), '#3a3a40', sh=0.1)
    a, b = (cx - L / 2, top + tilt), (cx + L / 2, top - tilt)
    S(cv, line([a, b], mw(0.026, 0.01)), col, bv=0.006, gl=0.4, sh=0.35)
    S(cv, poly([(cx - 0.02, top - 0.01), (cx + 0.02, top - 0.01), (cx, top - 0.07)]), '#3a3a40', bv=0.003, gl=0.5, sh=0.1)
    for (px, py), ld in ((a, load), (b, None)):
        pan_y = py + drop
        for dx in (-panw * 0.45, panw * 0.45):
            chain(cv, (px, py), (px + dx, pan_y), chain_col)
        S(cv, ell(px, pan_y, panw / 2, panw * 0.12) * band(pan_y - 0.004, 9), '#5a5a60', bv=0.004, gl=0.5, sh=0.3)
        if ld == 'sack':
            S(cv, poly([(px - panw * 0.32, pan_y), (px + panw * 0.32, pan_y), (px + panw * 0.26, pan_y - panw * 0.62), (px, pan_y - panw * 0.75),
                        (px - panw * 0.26, pan_y - panw * 0.62)]), vgrad('#d8c08a', '#9a8050', pan_y - panw * 0.7, pan_y), bv=0.01, gl=0.3, sh=0.3)
            D(cv, rect(px - panw * 0.08, pan_y - panw * 0.70, px + panw * 0.08, pan_y - panw * 0.62), '#6a4a2a')
    weight(cv, b[0], b[1] + drop, panw * 0.45, col='#5a5a60')


def bell_jar(cv, cx, base, w, h, a=0.22, rim=True):
    """A glass bell (cylinder with a domed top): tint, rim, highlights - draw it over what it covers."""
    m = union(rect(cx - w / 2, base - h + w / 2, cx + w / 2, base), ell(cx, base - h + w / 2, w / 2, w / 2) * band(-9, base - h + w / 2 + 0.002))
    cv.over(GLASSC, m * a)
    cv.over('#ffffff', sub(m, shift(m, 0.006, 0.0)) * 0.6)
    cv.over('#5a7a90', sub(m, shift(m, -0.006, 0.0)) * 0.6)
    cv.add('#ffffff', blur(rect(cx - w * 0.36, base - h + w * 0.45, cx - w * 0.28, base - h * 0.1), 0.006) * m * 0.5)
    cv.add('#ffffff', blur(arc(cx, base - h + w / 2, w * 0.40, w * 0.40, 200, 250, 0.01), 0.004) * 0.6)
    if rim:
        S(cv, rrect(cx - w / 2 - 0.01, base - 0.012, cx + w / 2 + 0.01, base + 0.006, 0.004), '#8a9098', bv=0.003, gl=0.6, sh=0.2)
    return m


def kilogram(cv, x, base, s, col='#d8dce0'):
    """The prototype kilogram: a small polished cylinder as high as it is wide."""
    S(cv, union(rect(x - s / 2, base - s, x + s / 2, base - s * 0.1), ell(x, base - s * 0.1, s / 2, s * 0.1), ell(x, base - s, s / 2, s * 0.1)),
      hgrad('#ffffff', darken(col, 0.4), x - s / 2, x + s / 2), bv=s * 0.15, gl=0.8, sh=0.35)
    D(cv, ell(x, base - s, s / 2, s * 0.1), '#f4f6f8', gl=0.8)


def wheel_(cv, cx, cy, r, col='#c8ccd2', spokes=6):
    S(cv, ring(cx, cy, r, r, mw(0.03, 0.012)), col, bv=0.006, gl=0.6, sh=0.3)
    cv.over(darken(col, 0.3), lines([((cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, spokes + 1)[:-1]], mw(0.010, 0.004)))
    S(cv, ell(cx, cy, r * 0.16), darken(col, 0.2), bv=0.004, gl=0.6, sh=0.2)


def kibble(cv, cx, base, s, glass=True):
    """The Kibble (watt) balance: a frame with a balance wheel on top; on one side the mass pan and below it the coil in
    its magnet, on the other a counterweight; under a glass bell."""
    w = s * 0.56
    S(cv, rrect(cx - w * 0.62, base - s * 0.05, cx + w * 0.62, base, 0.006), '#6a7078', bv=0.006, gl=0.5, sh=0.4)
    for k in (-1, 1):
        S(cv, rect(cx + k * w * 0.44 - s * 0.012, base - s * 0.80, cx + k * w * 0.44 + s * 0.012, base - s * 0.05), '#9aa2aa', bv=0.004, gl=0.6, sh=0.2)
    S(cv, rect(cx - w * 0.48, base - s * 0.82, cx + w * 0.48, base - s * 0.78), '#9aa2aa', bv=0.004, gl=0.6, sh=0.2)
    wy, wr = base - s * 0.66, s * 0.17
    wheel_(cv, cx, wy, wr)
    lx, rx = cx - wr, cx + wr
    # magnet + coil under the mass side
    my = base - s * 0.05
    S(cv, union(rect(lx - s * 0.10, my - s * 0.20, lx + s * 0.10, my), ell(lx, my - s * 0.20, s * 0.10, s * 0.025)), hgrad('#5a5e66', '#22252a', lx - s * 0.1, lx + s * 0.1), bv=0.008, gl=0.5, sh=0.3)
    S(cv, ring(lx, my - s * 0.21, s * 0.075, s * 0.02, mw(0.022, 0.008)), '#d8783a', bv=0.004, gl=0.7, sh=0.2)
    cv.over('#c8ccd2', line([(lx, wy), (lx, my - s * 0.22)], mw(0.008, 0.003)))
    py = base - s * 0.38
    S(cv, ell(lx, py, s * 0.08, s * 0.018), '#b8c0c8', bv=0.003, gl=0.6, sh=0.2)
    kilogram(cv, lx, py - s * 0.008, s * 0.07, col='#e8c070')
    cv.over('#c8ccd2', line([(rx, wy), (rx, base - s * 0.34)], mw(0.008, 0.003)))
    S(cv, rect(rx - s * 0.05, base - s * 0.34, rx + s * 0.05, base - s * 0.22), '#7a8088', bv=0.004, gl=0.5, sh=0.3)
    if glass:
        bell_jar(cv, cx, base - s * 0.01, w * 1.12, s * 0.98, a=0.16)


def rack(cv, x0, x1, top, base, col='#3a3e46', leds=('#5aff7a', '#ffb040', '#5ac8ff'), seed=1):
    rng = np.random.default_rng(seed)
    S(cv, rect(x0, top, x1, base), vgrad(lighten(col, 0.15), darken(col, 0.2), top, base), bv=0.006, gl=0.4, sh=0.35)
    h = (base - top) / 6
    for k in range(6):
        y = top + k * h
        D(cv, rect(x0 + 0.01, y + h * 0.12, x1 - 0.01, y + h * 0.88), darken(col, 0.25), gl=0.3)
        for j in range(3):
            if rng.random() < 0.7:
                glowdot(cv, x0 + 0.02 + j * 0.018, y + h * 0.5, 0.004, leds[(j + k) % len(leds)], 0.6)


def seg_display(cv, x0, y0, x1, y1, col='#5aff7a', n=6):
    """A dark display window with bar segments (no digits)."""
    D(cv, rect(x0, y0, x1, y1), '#0a140c', depth=-1)
    w = (x1 - x0) / n
    for i in range(n):
        h = (y1 - y0) * (0.35 + 0.5 * ((i * 7) % 5) / 4)
        cv.over(col, rect(x0 + i * w + w * 0.2, y1 - (y1 - y0) * 0.12 - h * 0.8, x0 + (i + 1) * w - w * 0.2, y1 - (y1 - y0) * 0.12))
    cv.glow(rect(x0, y0, x1, y1), col, 0.02, 0.4)


def mountain_(cv, x0, x1, base, top_x, top_y, col='#4a5a7a'):
    m = poly([(x0, base), (top_x - 0.05, top_y + 0.04), (top_x, top_y), (top_x + 0.06, top_y + 0.05), (x1, base)])
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.2), top_y, base), bv=0.01, gl=0.2, sh=0.2, ol=0.4)
    KS.rock_face(cv, m, 23, snow=top_y + 0.13, ribs=1.1)


def atomic_clock(cv, x, y, s, glow='#9ad8ff'):
    """A tiny glowing clock: a dial with a dot of light at its heart."""
    cv.glow(ell(x, y, s * 0.5), glow, s * 0.8, 0.8)
    S(cv, ell(x, y, s * 0.5), '#e8f4ff', bv=s * 0.08, gl=0.6, sh=0.2)
    D(cv, ring(x, y, s * 0.42, s * 0.42, mw(0.008, 0.003)), '#3a5a9a')
    cv.over('#1a2a5a', union(line([(x, y), (x, y - s * 0.32)], mw(0.010, 0.004)), line([(x, y), (x + s * 0.22, y + s * 0.1)], mw(0.010, 0.004))))
    glowdot(cv, x, y, s * 0.07, '#ffffff', 0.9)


def pulsar(cv, cx, cy, r, ang=-28, col='#8ad8ff', L=0.6):
    """A neutron star throwing two narrow beams (lighthouse)."""
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    for k in (-1, 1):
        tip = (cx + k * dx * L, cy + k * dy * L)
        m = poly([(cx, cy), (tip[0] - dy * L * 0.08, tip[1] + dx * L * 0.08), (tip[0] + dy * L * 0.08, tip[1] - dx * L * 0.08)])
        cv.add(col, blur(m, 0.02) * 0.55)
        cv.add('#ffffff', blur(line([(cx, cy), tip], 0.006), 0.006) * 0.6)
    cv.glow(ell(cx, cy, r), col, r * 3, 0.9)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.4, '#ffffff', col), bv=r * 0.3, gl=0.8, sh=0, ol=0.3)


def anvil_(cv, cx, base, w, col='#4a4e56'):
    h = w * 0.45
    m = union(poly([(cx - w * 0.5, base - h), (cx + w * 0.30, base - h), (cx + w * 0.55, base - h * 0.85), (cx + w * 0.30, base - h * 0.65), (cx + w * 0.15, base - h * 0.65),
                    (cx + w * 0.18, base - h * 0.25), (cx + w * 0.28, base), (cx - w * 0.32, base), (cx - w * 0.22, base - h * 0.25), (cx - w * 0.2, base - h * 0.65),
                    (cx - w * 0.42, base - h * 0.7)]))
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.3), base - h, base), bv=0.012, gl=0.55, sh=0.45)
    return base - h


def goblet(cv, cx, base, h, col='#dfe4ea'):
    w = h * 0.55
    cup = union(ell(cx, base - h * 0.75, w / 2, h * 0.25) * band(base - h * 0.75, 9), rect(cx - w / 2, base - h, cx + w / 2, base - h * 0.75))
    S(cv, union(cup, rect(cx - h * 0.04, base - h * 0.55, cx + h * 0.04, base - h * 0.12), ell(cx, base - h * 0.08, w * 0.42, h * 0.08)),
      hgrad('#ffffff', darken(col, 0.45), cx - w / 2, cx + w / 2), bv=h * 0.06, gl=0.85, sh=0.4)
    D(cv, ell(cx, base - h, w / 2, h * 0.06), darken(col, 0.3), gl=0.6)
    S(cv, ell(cx, base - h * 0.42, h * 0.06), darken(col, 0.1), bv=0.003, gl=0.8, sh=0.1)


def stepped_gable(cv, cx, top, w, h, col, steps=3):
    pts = [(cx - w / 2, top)]
    for i in range(steps):
        x = cx - w / 2 + (i + 1) * w / (2 * steps + 1)
        y = top - (i + 1) * h / (steps + 1)
        pts += [(pts[-1][0], y), (x, y)]
    pts += [(pts[-1][0], top - h), (2 * cx - pts[-1][0], top - h)]
    right = [(2 * cx - x, y) for (x, y) in pts[:-2][::-1]]
    m = poly(pts + right)
    S(cv, m, vgrad(lighten(col, 0.08), darken(col, 0.1), top - h, top), bv=0.006, gl=0.2, sh=0.3)
    return m


def brick(cv, m, y0, y1, col, step=0.022, a=0.35):
    cv.over(darken(col, 0.35), lines([((XL, y), (XR, y)) for y in np.arange(y0, y1, step)], mw(0.005, 0.002)) * m * a)


# ===================================================================================== technologies
@tech('classical')
def hz_tech_standard_measures(cv):
    S(cv, poly([(0.06, 0.80), (0.94, 0.80), (0.94, 0.90), (0.06, 0.90)]), vgrad('#b8b4a8', '#7a766c', 0.80, 0.90), bv=0.01, gl=0.3, sh=0.4)
    S(cv, poly([(0.10, 0.76), (0.90, 0.76), (0.94, 0.80), (0.06, 0.80)]), '#cac6ba', bv=0.004, gl=0.3, sh=0)
    vessel(cv, 0.30, 0.80, 0.30, 0.42)
    vessel(cv, 0.60, 0.80, 0.22, 0.30, col='#c08a40')
    vessel(cv, 0.81, 0.80, 0.15, 0.20, col='#a87a34')


@tech('classical')
def hz_tech_steelyard_balance(cv):
    hx, hy = 0.36, 0.20
    S(cv, arc(hx, 0.14, 0.04, 0.04, 180, 450, mw(0.018, 0.007)), '#5a4a3a', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line([(hx, 0.18), (hx, 0.30)], mw(0.014, 0.005)), '#6a5a3a', sh=0.1)
    a, b = (0.14, 0.34), (0.90, 0.26)
    S(cv, line([a, b], mw(0.03, 0.012)), BRONZE, bv=0.006, gl=0.6, sh=0.4)
    cv.over('#5a3a14', lines([((x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) - 0.015), (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) + 0.004)) for x in np.arange(0.44, 0.88, 0.04)], mw(0.006, 0.0025)))
    S(cv, ell(hx, 0.31, 0.02), '#6a4a1a', bv=0.004, gl=0.5, sh=0.1)
    # pan of grain at the short end
    px, py = 0.20, 0.62
    for dx in (-0.10, 0.0, 0.10):
        chain(cv, (0.17, 0.34), (px + dx, py))
    S(cv, ell(px, py, 0.13, 0.04) * band(py - 0.01, 9), vgrad(BRONZE, '#6a4a1a', py, py + 0.04), bv=0.006, gl=0.5, sh=0.4)
    S(cv, ell(px, py, 0.11, 0.045) * band(-9, py + 0.005), '#e0b850', bv=0.01, gl=0.3, sh=0)
    specks(cv, ell(px, py - 0.01, 0.10, 0.03), 25, 0.006, '#b88a30', 0.8)
    # acorn weight on the long arm
    wx = 0.74
    wy = a[1] + (b[1] - a[1]) * (wx - a[0]) / (b[0] - a[0])
    chain(cv, (wx, wy), (wx, wy + 0.18))
    S(cv, union(ell(wx, wy + 0.30, 0.07, 0.09), rect(wx - 0.07, wy + 0.22, wx + 0.07, wy + 0.29)), hgrad('#e0a858', '#7a4a18', wx - 0.07, wx + 0.07), bv=0.02, gl=0.6, sh=0.4)
    S(cv, ell(wx, wy + 0.21, 0.075, 0.035), '#8a5a1e', bv=0.006, gl=0.4, sh=0.1)
    S(cv, ring(wx, wy + 0.17, 0.018, 0.018, mw(0.008, 0.003)), '#6a4a1a', bv=0.003, gl=0.5, sh=0)


@tech('medieval')
def hz_tech_assize_of_measures(cv):
    cx, base, w, h = 0.48, 0.86, 0.66, 0.46
    shadow_under(cv, cx, base, w)
    body = union(rect(cx - w / 2, base - h, cx + w / 2, base - 0.05), ell(cx, base - 0.05, w / 2, 0.06))
    S(cv, body, hgrad('#c89060', '#6a4020', cx - w / 2, cx + w / 2), bv=0.02, gl=0.4, sh=0.45)
    cv.over('#4a2a10', lines([((x, base - h), (x, base)) for x in np.arange(cx - w / 2 + 0.06, cx + w / 2, 0.075)], mw(0.007, 0.003)) * body * 0.5)
    for y in (base - h + 0.05, base - 0.10):
        S(cv, rect(cx - w / 2 - 0.006, y - 0.025, cx + w / 2 + 0.006, y + 0.01), hgrad('#f0d080', '#8a6a20', cx - w / 2, cx + w / 2), bv=0.006, gl=0.7, sh=0.2)
    S(cv, ell(cx, base - h, w / 2, 0.08), '#a87040', bv=0.008, gl=0.4, sh=0)
    D(cv, ell(cx, base - h + 0.005, w / 2 - 0.03, 0.06), '#d8b860', gl=0.2)
    specks(cv, ell(cx, base - h + 0.005, w / 2 - 0.04, 0.05), 40, 0.006, '#a88030', 0.7)
    # the brand burnt into the staves: a ring of dots round a rosette
    bx, by = cx - 0.02, base - h * 0.55
    D(cv, union(ring(bx, by, 0.07, 0.07, mw(0.014, 0.005)), star(bx, by, 0.045, 6, 0.45)), '#3a1a0a', depth=-1)
    # the strike-stick across the rim
    S(cv, rot(rrect(0.06, base - h - 0.035, 0.94, base - h + 0.005, 0.015), -6, cx, base - h), '#8a5a2a', bv=0.008, gl=0.5, sh=0.4)


@tech('information')
def hz_tech_quantum_standards(cv):
    cx = 0.48
    S(cv, union(rect(cx - 0.28, 0.12, cx + 0.28, 0.80), ell(cx, 0.80, 0.28, 0.06), ell(cx, 0.12, 0.28, 0.06)), hgrad('#e8eef4', '#6a7480', cx - 0.28, cx + 0.28), bv=0.03, gl=0.6, sh=0.45)
    S(cv, ell(cx, 0.12, 0.28, 0.06), '#d8e0e8', bv=0.006, gl=0.5, sh=0)
    for y in (0.24, 0.70):
        D(cv, rect(cx - 0.28, y - 0.012, cx + 0.28, y + 0.012), '#8a949e', gl=0.6)
    cv.over('#ffffff', blur(union(*[ell(cx + dx, y, 0.02) for dx, y in ((-0.22, 0.30), (0.20, 0.36), (-0.18, 0.60), (0.22, 0.64), (0.0, 0.20))]), 0.01) * 0.7)
    win = ell(cx, 0.47, 0.17)
    S(cv, ring(cx, 0.47, 0.18, 0.18, mw(0.03, 0.012)), '#5a6470', bv=0.006, gl=0.6, sh=0.2)
    cv.over('#0a1a3a', win)
    cv.glow(ell(cx, 0.47, 0.08), '#5ac8ff', 0.06, 0.8)
    chip_m = rot(rect(cx - 0.075, 0.395, cx + 0.075, 0.545), 0, cx, 0.47)
    S(cv, chip_m, hgrad('#ffe080', '#b08020', cx - 0.075, cx + 0.075), bv=0.008, gl=0.8, sh=0.2)
    D(cv, rect(cx - 0.035, 0.435, cx + 0.035, 0.505), '#3a6ab0', gl=0.6)
    cv.over('#c89a30', lines([((cx - 0.10, y), (cx - 0.075, y)) for y in np.arange(0.41, 0.54, 0.025)] + [((cx + 0.075, y), (cx + 0.10, y)) for y in np.arange(0.41, 0.54, 0.025)], mw(0.008, 0.003)))
    cv.over('#e0f4ff', blur(sub(win, ell(cx + 0.02, 0.49, 0.15)), 0.01) * 0.7)


@tech('transhuman', field='field')
def hz_tech_relativistic_geodesy(cv):
    cv.over(vgrad('#1a3a7a', '#0a1a4a', 0.72, 0.92), rect(0.08, 0.72, 0.92, 0.92) * blur(rrect(0.08, 0.10, 0.92, 0.92, 0.04), 0.02))
    mountain_(cv, 0.06, 0.70, 0.76, 0.30, 0.22, col='#5a6aa8')
    cv.add('#7a9aff', lines([((x, y), (x + 0.10, y)) for x, y in ((0.52, 0.80), (0.66, 0.84), (0.20, 0.86), (0.40, 0.89))], mw(0.007, 0.0025)) * 0.5)
    a, b = (0.30, 0.17), (0.74, 0.74)
    cv.add('#c8a8ff', blur(line([a, b], 0.02), 0.01) * 0.6)
    cv.add('#ffffff', line([a, b], mw(0.008, 0.003)) * 0.9)
    atomic_clock(cv, a[0], a[1], 0.17, glow='#c0a0ff')
    atomic_clock(cv, b[0], b[1], 0.17)


@tech('stellar')
def hz_tech_pulsar_timescale(cv):
    cx, cy = 0.48, 0.48
    cv.add('#3a2a8a', blur(ell(cx, cy, 0.36), 0.08) * 0.6)
    cv.add('#2a5ab0', blur(ell(cx, cy, 0.20), 0.05) * 0.5)
    D(cv, ring(cx, cy, 0.33, 0.33, mw(0.016, 0.006)), '#5a8ae0', gl=0.4, ol=0.1)
    cv.over('#6a9ae0', lines([((cx + 0.29 * math.cos(t), cy + 0.29 * math.sin(t)), (cx + 0.33 * math.cos(t), cy + 0.33 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 13)[:-1]], mw(0.010, 0.004)) * 0.8)
    cv.over('#4a7ac8', union(line([(cx, cy), (cx, cy - 0.22)], mw(0.008, 0.003)), line([(cx, cy), (cx + 0.15, cy + 0.06)], mw(0.008, 0.003))) * 0.5)
    pulsar(cv, cx, cy, 0.06, ang=-32, L=0.48)
    pulsar(cv, cx, cy, 0.06, ang=-32, L=0.40)
    cv.add('#8ad8ff', ring(cx, cy, 0.09, 0.03, 0.006) * 0.6)


# ===================================================================================== buildings
@building('classical', 'town', tod='day', horizon=0.70)
def hz_standard_measures_shrine(cv):
    S(cv, rect(0.12, 0.80, 0.88, 0.88), '#d8d0bc', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(0.16, 0.76, 0.84, 0.80), '#e4dcc8', bv=0.004, gl=0.3, sh=0.3)
    D(cv, rect(0.24, 0.36, 0.76, 0.76), '#5a4a3a', depth=-1)
    cv.over('#2a2018', blur(rect(0.24, 0.36, 0.76, 0.50), 0.03) * 0.5)
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.035, 0.36, x + 0.035, 0.76), hgrad('#f4ecd8', '#b8ac94', x - 0.035, x + 0.035), bv=0.012, gl=0.3, sh=0.3)
        S(cv, rect(x - 0.05, 0.34, x + 0.05, 0.37), '#ece4d0', bv=0.004, sh=0.2)
    S(cv, rect(0.14, 0.28, 0.86, 0.35), '#e8e0cc', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.12, 0.28), (0.88, 0.28), (0.50, 0.12)]), '#ece4d0', bv=0.01, gl=0.3, sh=0.3)
    D(cv, poly([(0.24, 0.26), (0.76, 0.26), (0.50, 0.16)]), '#d8ceb8', depth=-1)
    # the bronze weights in a row and the measuring jar
    for (x, s) in ((0.32, 0.12), (0.43, 0.10), (0.52, 0.08), (0.59, 0.06)):
        weight(cv, x, 0.76, s, col=BRONZE)
    vessel(cv, 0.69, 0.76, 0.10, 0.18, col='#b07a34', seal=False)


@building('classical', 'workshop')
def hz_steelyard_maker(cv):
    cv.add('#ff8a2a', blur(ell(0.80, 0.30, 0.25, 0.20), 0.06) * 0.5)
    S(cv, rrect(0.66, 0.14, 0.96, 0.46, 0.03), '#5a3a2a', bv=0.01, gl=0.2, sh=0.3)
    D(cv, rarch(0.81, 0.28, 0.18, 0.44), '#2a1008', depth=-1)
    K.flame(cv, 0.81, 0.40, 0.14)
    cv.glow(ell(0.81, 0.40, 0.08), '#ff8a2a', 0.06, 0.7)
    # the bench
    S(cv, poly([(0.04, 0.60), (0.96, 0.60), (0.96, 0.66), (0.04, 0.66)]), '#6a4426', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.06, 0.66, 0.94, 0.92), vgrad('#4a2e18', '#2a1a0c', 0.66, 0.92), bv=0.006, gl=0.2, sh=0.3)
    # the beam being marked: hammer and chisel
    S(cv, rot(rrect(0.08, 0.545, 0.78, 0.575, 0.01), 3, 0.43, 0.56), hgrad('#f0c070', BRONZE, 0.08, 0.78), bv=0.006, gl=0.7, sh=0.4)
    cv.over('#5a3a14', lines([((x, 0.548 - (x - 0.43) * 0.052), (x, 0.565 - (x - 0.43) * 0.052)) for x in np.arange(0.30, 0.74, 0.04)], mw(0.006, 0.002)))
    S(cv, rot(rect(0.235, 0.36, 0.255, 0.55), -12, 0.245, 0.55), '#9aa0a8', bv=0.004, gl=0.6, sh=0.3)
    S(cv, rot(union(rect(0.10, 0.27, 0.36, 0.30), rect(0.30, 0.24, 0.36, 0.35)), 28, 0.30, 0.30), '#6a4a2a', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rot(rect(0.29, 0.235, 0.37, 0.355), 28, 0.30, 0.30), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)
    for (x, s) in ((0.58, 0.09), (0.68, 0.075), (0.77, 0.06), (0.85, 0.05)):
        S(cv, union(ell(x, 0.60 - s * 0.45, s * 0.42, s * 0.5), rect(x - s * 0.42, 0.60 - s * 0.6, x + s * 0.42, 0.60 - s * 0.45)), hgrad('#e0a858', '#7a4a18', x - s * 0.4, x + s * 0.4), bv=0.008, gl=0.6, sh=0.3)
        S(cv, ring(x, 0.60 - s * 1.1, s * 0.15, s * 0.15, mw(0.008, 0.003)), '#7a4a18', bv=0.003, gl=0.5, sh=0)


@building('classical', 'town', tod='day', horizon=0.82)
def hz_public_weighers_post(cv):
    # the city gate on the left
    S(cv, rect(XL, 0.16, 0.36, 0.88), vgrad('#c8bca4', '#8a8070', 0.16, 0.88), bv=0.01, gl=0.2, sh=0.4)
    D(cv, rarch(0.17, 0.50, 0.22, 0.88), '#3a3028', depth=-1)
    for x in np.arange(XL + 0.01, 0.36, 0.08):
        S(cv, rect(x, 0.10, x + 0.05, 0.17), '#c8bca4', bv=0.004, gl=0.2, sh=0.3)
    cv.over('#6a6050', lines([((XL, y), (0.36, y)) for y in np.arange(0.22, 0.88, 0.06)], mw(0.006, 0.002)) * rect(XL, 0.16, 0.36, 0.88) * 0.4)
    # the little roof on two posts with the beam scale under it
    for x in (0.42, 0.92):
        S(cv, rect(x - 0.018, 0.28, x + 0.018, 0.88), '#6a4a2a', bv=0.004, gl=0.3, sh=0.3)
    S(cv, poly([(0.36, 0.30), (0.98, 0.30), (0.90, 0.16), (0.44, 0.16)]), vgrad('#c0603a', '#8a3a20', 0.16, 0.30), bv=0.01, gl=0.3, sh=0.4)
    cv.over('#6a2a14', lines([((x, 0.17), (x - 0.02, 0.30)) for x in np.arange(0.46, 0.92, 0.04)], mw(0.006, 0.002)) * 0.5)
    S(cv, rect(0.40, 0.29, 0.94, 0.33), '#5a3a20', bv=0.004, gl=0.3, sh=0.3)
    beam_scale(cv, 0.67, 0.42, 0.40, 0.28, 0.16, col='#7a5030', load='sack', tilt=0.012)
    S(cv, rect(XL, 0.88, XR, 1.02), '#a89a80', bv=0.004, sh=0.2)


@building('medieval', 'town', tod='day', horizon=0.86)
def hz_weigh_house(cv):
    cx = 0.50
    m = union(rect(cx - 0.34, 0.40, cx + 0.34, 0.88))
    S(cv, m, vgrad('#b8523a', '#7a3020', 0.40, 0.88), bv=0.01, gl=0.15, sh=0.4)
    brick(cv, m, 0.42, 0.88, '#a8483a')
    g = stepped_gable(cv, cx, 0.41, 0.68, 0.30, '#b0503a', steps=3)
    brick(cv, g, 0.11, 0.41, '#a8483a')
    D(cv, union(*[rect(x - 0.03, y, x + 0.03, y + 0.012) for x, y in ((cx, 0.10), (cx - 0.20, 0.25), (cx + 0.20, 0.25))]), '#f0ece0')
    D(cv, rarch(cx, 0.24, 0.10, 0.34), '#2a2a2a', depth=-1)
    D(cv, union(rect(cx - 0.36, 0.40, cx + 0.36, 0.42), rect(cx - 0.36, 0.86, cx + 0.36, 0.88)), '#f0ece0')
    arch = rarch(cx, 0.58, 0.46, 0.88)
    D(cv, arch, '#2a2420', depth=-1)
    D(cv, sub(rarch(cx, 0.58, 0.52, 0.88), arch), '#f0ece0')
    for x in (cx - 0.27, cx + 0.27):
        D(cv, rect(x - 0.03, 0.48, x + 0.03, 0.62), '#2a3a2a', depth=-1)
        D(cv, union(rect(x - 0.045, 0.47, x - 0.03, 0.63), rect(x + 0.03, 0.47, x + 0.045, 0.63)), '#2a5a3a')
    beam_scale(cv, cx, 0.50, 0.34, 0.26, 0.13, col='#4a3a2a', load='sack', tilt=0.01)
    S(cv, rect(XL, 0.88, XR, 1.02), '#8a8478', bv=0.004, sh=0.2)


@building('medieval', 'interior', ground=0.86)
def hz_hallmarking_hall(cv):
    cv.over(vgrad('#6a2020', '#3a1010', 0.0, 0.76), band(0.0, 0.76))
    lightpool(cv, 0.5, 0.50, 0.45, '#ffd8a0', 0.25)
    top = anvil_(cv, 0.50, 0.92, 0.72)
    goblet(cv, 0.40, top + 0.005, 0.40)
    # the punch striking the base
    px, py = 0.58, top - 0.03
    S(cv, rot(rect(px - 0.02, py - 0.30, px + 0.02, py), -18, px, py), hgrad('#e8ecf0', '#5a6068', px - 0.02, px + 0.02), bv=0.006, gl=0.7, sh=0.35)
    S(cv, rot(union(rect(px + 0.06, py - 0.36, px + 0.28, py - 0.30), rect(px + 0.03, py - 0.41, px + 0.11, py - 0.25)), -18, px, py), '#3a3e46', bv=0.008, gl=0.6, sh=0.35)
    S(cv, rot(rect(px + 0.11, py - 0.345, px + 0.30, py - 0.315), -18, px, py), '#7a4a22', bv=0.006, gl=0.4, sh=0.3)
    cv.add('#fff0a0', star(0.47, top - 0.025, 0.05, 6, 0.3) * 0.8)


@building('medieval', 'interior')
def hz_weights_and_measures_office(cv):
    cv.over(vgrad('#2a3a6a', '#141e3a', 0.0, 0.76), band(0.0, 0.76))
    S(cv, rect(XL, 0.74, XR, 1.02), vgrad('#5a3a22', '#2a1a0c', 0.74, 1.0), bv=0.006, gl=0.3, sh=0.3)
    # the pint pot
    cx, base = 0.32, 0.86
    body = union(poly([(cx - 0.15, 0.36), (cx + 0.15, 0.36), (cx + 0.17, base - 0.04), (cx - 0.17, base - 0.04)]), ell(cx, base - 0.04, 0.17, 0.04))
    S(cv, body, hgrad('#dce2e6', '#5a6066', cx - 0.17, cx + 0.17), bv=0.02, gl=0.7, sh=0.45)
    S(cv, arc(cx + 0.17, 0.56, 0.08, 0.13, 270, 450, mw(0.035, 0.014)), PEWTER, bv=0.008, gl=0.6, sh=0.3)
    S(cv, ell(cx, 0.36, 0.15, 0.04), '#c8ced2', bv=0.004, gl=0.5, sh=0)
    D(cv, ell(cx, 0.365, 0.12, 0.025), '#3a3e44', depth=-1)
    D(cv, ring(cx - 0.05, 0.43, 0.025, 0.025, mw(0.008, 0.003)), '#3a3e44')
    D(cv, ell(cx - 0.05, 0.43, 0.009), '#3a3e44')
    for y in (0.50, 0.74):
        D(cv, rect(cx - 0.16, y, cx + 0.165, y + 0.012), '#7a8086')
    # the inspector's box of brass test weights
    S(cv, poly([(0.52, 0.64), (0.92, 0.64), (0.94, 0.86), (0.50, 0.86)]), '#6a3a1e', bv=0.01, gl=0.4, sh=0.45)
    D(cv, poly([(0.54, 0.66), (0.90, 0.66), (0.91, 0.70), (0.53, 0.70)]), '#2a4a8a', depth=-1)
    for (x, s) in ((0.58, 0.13), (0.67, 0.11), (0.75, 0.09), (0.82, 0.075), (0.88, 0.06)):
        weight(cv, x, 0.70, s, col=BRASS)
    S(cv, poly([(0.50, 0.64), (0.94, 0.64), (0.92, 0.38), (0.54, 0.40)]), '#7a4426', bv=0.008, gl=0.3, sh=0.2)
    D(cv, poly([(0.535, 0.62), (0.915, 0.62), (0.90, 0.41), (0.555, 0.425)]), '#2a4a8a', gl=0.3)


@building('medieval', 'interior')
def hz_scale_works(cv):
    S(cv, rect(XL, 0.80, XR, 1.02), '#4a2a16', bv=0.004, gl=0.2, sh=0.2)
    x0, x1, top, base = 0.14, 0.86, 0.16, 0.84
    S(cv, rect(x0, top, x1, base), vgrad('#8a3a20', '#4a1a0c', top, base), bv=0.014, gl=0.5, sh=0.5)
    S(cv, rect(x0 - 0.02, top - 0.03, x1 + 0.02, top + 0.02), '#6a2a14', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(x0 - 0.02, base - 0.10, x1 + 0.02, base), '#6a2a14', bv=0.006, gl=0.5, sh=0.3)
    gl_ = rect(x0 + 0.04, top + 0.05, x1 - 0.04, base - 0.12)
    cv.over('#2a1810', gl_)
    lightpool(cv, 0.5, 0.42, 0.3, '#ffe0a0', 0.25)
    # the precision balance inside: column, beam, two pans level
    cx = 0.50
    S(cv, rect(cx - 0.016, 0.30, cx + 0.016, 0.70), hgrad('#ffe080', '#8a6a20', cx - 0.016, cx + 0.016), bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(cx - 0.10, 0.68, cx + 0.10, 0.72), BRASS, bv=0.004, gl=0.6, sh=0.3)
    S(cv, rect(0.24, 0.29, 0.76, 0.31), BRASS, bv=0.003, gl=0.8, sh=0.2)
    S(cv, poly([(cx - 0.02, 0.29), (cx + 0.02, 0.29), (cx, 0.25)]), BRASS, bv=0.003, gl=0.8, sh=0.1)
    for px in (0.27, 0.73):
        for dx in (-0.06, 0.06):
            cv.over('#c8a040', line([(px, 0.31), (px + dx, 0.56)], mw(0.006, 0.002)))
        S(cv, ell(px, 0.56, 0.08, 0.02) * band(0.555, 9), BRASS, bv=0.004, gl=0.7, sh=0.2)
    cv.over('#e8f0f8', gl_ * 0.10)
    cv.add('#ffffff', blur(poly([(x0 + 0.06, top + 0.05), (x0 + 0.16, top + 0.05), (x0 + 0.06, base - 0.25)]), 0.01) * 0.25)
    D(cv, rect(cx - 0.012, top + 0.05, cx + 0.012, base - 0.12), '#5a2a14')


@building('information', 'lab', horizon=0.70)
def hz_electrical_standards_laboratory(cv):
    rack(cv, 0.06, 0.24, 0.10, 0.70, seed=3)
    rack(cv, 0.26, 0.44, 0.10, 0.70, seed=4)
    S(cv, rect(XL, 0.66, XR, 0.72), '#c8ccd0', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(XL, 0.72, XR, 1.02), '#8a9098', bv=0.004, gl=0.2, sh=0.2)
    # the voltmeter
    S(cv, rrect(0.12, 0.44, 0.52, 0.64, 0.01), '#d8dce0', bv=0.008, gl=0.5, sh=0.4)
    seg_display(cv, 0.16, 0.48, 0.40, 0.58, n=6)
    for (x, c) in ((0.45, '#c82a2a'), (0.49, '#2a2a2a')):
        S(cv, ell(x, 0.58, 0.014), c, bv=0.003, gl=0.6, sh=0.2)
    # the dewar with cables
    cx = 0.76
    S(cv, union(rect(cx - 0.12, 0.30, cx + 0.12, 0.84), ell(cx, 0.84, 0.12, 0.03)), hgrad('#f0f4f8', '#6a7480', cx - 0.12, cx + 0.12), bv=0.02, gl=0.7, sh=0.45)
    S(cv, union(rect(cx - 0.07, 0.22, cx + 0.07, 0.31), ell(cx, 0.22, 0.07, 0.02)), '#9aa2aa', bv=0.006, gl=0.6, sh=0.3)
    cv.over('#ffffff', blur(ell(cx, 0.20, 0.06, 0.03), 0.02) * 0.6)
    for k, col in enumerate(('#d8783a', '#c8a030', '#3a3a40')):
        pts = bez3((cx - 0.02 + 0.02 * k, 0.22), (cx - 0.1, 0.06 + 0.02 * k), (0.40, 0.24 + 0.03 * k), (0.48 - 0.02 * k, 0.44), n=24)
        thin(cv, line(pts, mw(0.014, 0.005)), col, sh=0.2)
    cv.over('#c8ccd0', blur(ell(cx, 0.86, 0.14, 0.02), 0.01) * 0.5)


@building('transhuman', 'lab', horizon=0.74)
def hz_optical_clock_network(cv):
    cv.fill(vgrad('#1a1a3a', '#0a0a1e', 0.0, 1.0))
    S(cv, rect(XL, 0.72, XR, 1.02), '#2a2a40', bv=0.004, gl=0.3, sh=0.2)
    cv.over('#4a4a6a', lines([((x, 0.72), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.1)] + [((XL, y), (XR, y)) for y in (0.80, 0.90)], mw(0.006, 0.002)) * 0.6)
    cx, cy = 0.46, 0.44
    for (a, b, c) in (((0.02, 0.20), (0.90, 0.70), '#a85aff'), ((0.02, 0.70), (0.90, 0.20), '#5a8aff'), ((cx, 0.06), (cx, 0.80), '#c87aff')):
        cv.add(c, blur(line([a, b], 0.03), 0.01) * 0.55)
        cv.add('#ffffff', line([a, b], mw(0.006, 0.002)) * 0.5)
    cell = rrect(cx - 0.16, cy - 0.13, cx + 0.16, cy + 0.13, 0.02)
    cv.over('#b8c8ff', cell * 0.18)
    D(cv, sub(cell, rrect(cx - 0.145, cy - 0.115, cx + 0.145, cy + 0.115, 0.015)), '#c8d0e8', gl=0.8)
    cv.glow(ell(cx, cy, 0.06), '#c08aff', 0.08, 1.0)
    specks(cv, ell(cx, cy, 0.06, 0.05), 40, 0.006, '#ffffff', 0.9)
    S(cv, rect(cx - 0.20, 0.70, cx + 0.20, 0.74), '#5a5a7a', bv=0.004, gl=0.5, sh=0.3)
    for x in (cx - 0.12, cx + 0.12):
        S(cv, rect(x - 0.012, cy + 0.13, x + 0.012, 0.71), '#6a6a8a', bv=0.003, gl=0.5, sh=0.2)
    pts = bez3((cx + 0.16, cy + 0.06), (0.80, 0.50), (0.70, 0.86), (0.96, 0.84), n=24)
    thin(cv, line(pts, mw(0.022, 0.008)), '#f0c030', sh=0.3)
    cv.add('#ffd860', blur(line(pts, 0.004), 0.004) * 0.5)


@building('stellar', 'night', horizon=0.62, ground='#4a6a3a')
def hz_pulsar_timing_array(cv):
    """Radio dishes in a ring on open ground at night, a millisecond pulsar sweeping its beams overhead."""
    pulsar(cv, 0.62, 0.17, 0.025, ang=-62, L=0.40)
    ring_ = [(0.50 + 0.38 * math.cos(t), 0.76 + 0.09 * math.sin(t), t) for t in np.linspace(0, 2 * math.pi, 7)[:-1]]
    for (x, y, t) in sorted(ring_, key=lambda p: p[1]):
        s = 0.20 + 0.10 * (y - 0.67) / 0.18
        K.dish(cv, x, y + s * 0.2, s, col='#e8ecf0', ang=-25 + 12 * math.cos(t))
    for k in range(3):
        cv.add('#7ac8ff', blur(line([(0.62, 0.20), (0.50 + 0.38 * math.cos(1.5 + k * 1.2), 0.62)], 0.004), 0.004) * 0.25)


# ===================================================================================== World Wonders and the capstone
def mensa(cv, x0, x1, top, base, depth=0.12, col='#d8d4c8', seed=1):
    """The Pompeii measuring table: a long slab, cavities of several sizes, on a solid base."""
    W = x1 - x0
    S(cv, rect(x0 + W * 0.06, top + depth + (base - top - depth) * 0.28, x1 - W * 0.06, base), vgrad(darken(col, 0.05), darken(col, 0.3), top, base), bv=0.01, gl=0.2, sh=0.45)
    D(cv, rect(x0 + W * 0.20, top + depth + (base - top - depth) * 0.45, x1 - W * 0.20, base - 0.01), darken(col, 0.4), depth=-1)
    fr = rect(x0, top + depth, x1, top + depth + (base - top - depth) * 0.28)
    S(cv, fr, vgrad(lighten(col, 0.05), darken(col, 0.15), top + depth, base), bv=0.01, gl=0.3, sh=0.4)
    tp_ = poly([(x0 + W * 0.04, top), (x1 - W * 0.04, top), (x1, top + depth), (x0, top + depth)])
    S(cv, tp_, vgrad(lighten(col, 0.1), col, top, top + depth), bv=0.006, gl=0.3, sh=0)
    tex(cv, union(tp_, fr), 0.12, 25)
    cav = [(0.14, 0.5, 0.075, 'r'), (0.32, 0.45, 0.065, 'r'), (0.50, 0.5, 0.075, 'r'), (0.67, 0.45, 0.055, 'r'), (0.82, 0.48, 0.045, 's'), (0.92, 0.5, 0.03, 's')]
    for (u, v, r, k) in cav:
        x, y = x0 + W * u, top + depth * v
        rx, ry = W * r * 0.95, depth * 0.38 * (r / 0.075)
        m = ell(x, y, rx, ry) if k == 'r' else rect(x - rx * 0.85, y - ry * 0.9, x + rx * 0.85, y + ry * 0.9)
        D(cv, m, '#3a3226', depth=-1)
        cv.over('#6a5a44', m * shift(m, 0, -ry * 0.6) * 0.6)


def pompeii_splash(cv):
    cv.fill(vgrad('#3a80d0', '#cfe4f4', 0.0, 0.60))
    vm = KS.volcano(cv, 0.015, 0.60, 0.415, 1.06, '#8486a0', seed=11, crater=0.055, hollow=1.22, haze=0.30, hazec='#cfe0ee')      # the mountain as the town knew it: green almost to the top
    KS.woods(cv, vm * KS.step(0.255, 0.36, YN + 0.05 * noise(cv.rng, 16, 2)), '#5f8a52', 0.0125, 11, grow=1.6, y0=0.35, a=0.72, other='#7f9a5a')
    KS.rock_face(cv, vm, 11, a=0.6, ribs=1.1)
    cv.over(vgrad('#d8c8a0', '#c0a878', 0.58, 1.0), band(0.58, 1.02))
    tex(cv, band(0.58, 1.02), 0.12, 40)
    cv.over('#a89068', lines([((x, 0.58), (0.5 + (x - 0.5) * 3.0, 1.02)) for x in np.arange(XL, XR, 0.08)] + [((XL, y), (XR, y)) for y in (0.64, 0.72, 0.84)], mw(0.006, 0.002)) * 0.3)
    # colonnade of the forum across the back
    S(cv, rect(XL, 0.42, XR, 0.58), '#e8d8b8', bv=0.006, gl=0.1, sh=0.2)
    for x in np.arange(XL + 0.02, XR, 0.07):
        S(cv, rect(x - 0.014, 0.40, x + 0.014, 0.58), hgrad('#f8f0e0', '#c8b898', x - 0.014, x + 0.014), bv=0.006, gl=0.3, sh=0.2)
    S(cv, rect(XL, 0.37, XR, 0.41), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
    # the temple of Apollo enclosure wall on the right: podium, columns, the niche with the table
    S(cv, rect(0.30, 0.20, XR, 0.80), vgrad('#e8c89a', '#b89060', 0.20, 0.80), bv=0.01, gl=0.15, sh=0.35)
    D(cv, rect(0.30, 0.66, XR, 0.80), '#a8302a')
    for x in np.arange(0.36, XR, 0.14):
        S(cv, rect(x - 0.02, 0.22, x + 0.02, 0.66), hgrad('#fff4e0', '#d0b088', x - 0.02, x + 0.02), bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(0.28, 0.16, XR, 0.22), '#f0e0c4', bv=0.006, gl=0.3, sh=0.3)
    mensa(cv, 0.40, 0.92, 0.62, 0.86, depth=0.08)
    # the official pours grain from a merchant's measure into a cavity; buyers with baskets
    P = figure(cv, 0.58, 0.90, 0.34, d=1, pose='offer', coat='#f0ece0', robe='#f0ece0', skin=SKINS[2], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, rot(union(rect(hx - 0.02, hy - 0.05, hx + 0.04, hy + 0.02), ell(hx + 0.01, hy - 0.05, 0.03, 0.01)), -40, hx, hy), BRONZE, bv=0.006, gl=0.6, sh=0.3)
    cv.over('#e0b850', blur(line([(hx + 0.04, hy), (hx + 0.06, 0.66)], 0.01), 0.004) * 0.9)
    figure(cv, 0.80, 0.92, 0.33, d=-1, pose='hold', coat='#8a5a3a', legs='#6a4a2a', skin=SKINS[3], hat='hair')
    for (x, d, c, sk) in ((0.18, 1, '#a8603a', 3), (0.04, 1, '#6a7a5a', 2), (1.02, -1, '#7a6a9a', 1), (1.15, -1, '#b8883a', 2)):
        P2 = figure(cv, x, 0.95, 0.32, d=d, pose='carry', coat=c, robe=c if x < 0.1 else None, legs='#5a4030', skin=SKINS[sk], hat='hair')
        bx, by = P2['a1'][1]
        basket(cv, bx + d * 0.01, by + 0.05, 0.08, 0.06, heap='#e0c060')
    figure(cv, -0.14, 0.94, 0.31, d=1, pose='walk', coat='#c8a878', legs='#5a4030', skin=SKINS[2], hat='hood')


@wonder('classical', 'town', people='none', tod='day', horizon=0.62)
def hz_mensa_ponderaria_of_pompeii(cv):
    if not ICON:
        pompeii_splash(cv)
        return
    cv.over(vgrad('#e8c89a', '#c0986a', 0.0, 0.70), band(-0.1, 0.70))
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.035, 0.0, x + 0.035, 0.70), hgrad('#fff0d8', '#c8a880', x - 0.035, x + 0.035), bv=0.01, gl=0.3, sh=0.3)
    D(cv, rect(-0.1, 0.56, 1.1, 0.70), '#a8302a')
    cv.over(vgrad('#c8b890', '#9a8a68', 0.70, 1.0), band(0.70, 1.02))
    mensa(cv, 0.08, 0.92, 0.40, 0.90, depth=0.18)


def kibble_splash(cv):
    cv.fill(vgrad('#eef2f6', '#c8d2dc', 0.0, 0.70))
    cv.over(vgrad('#b8c4ce', '#8a96a2', 0.70, 1.0), band(0.70, 1.02))
    cv.over('#9aa6b2', lines([((XL, 0.70), (XR, 0.70))] + [((x, 0.70), (0.5 + (x - 0.5) * 3, 1.02)) for x in np.arange(XL, XR, 0.12)], mw(0.006, 0.002)) * 0.5)
    for x in np.arange(XL, XR, 0.25):
        cv.add('#ffffff', blur(rect(x, 0.0, x + 0.16, 0.03), 0.01) * 0.8)
    for (a, b) in ((-0.24, -0.06), (-0.04, 0.14), (0.92, 1.10)):
        S(cv, rect(a, 0.22, b, 0.72), vgrad('#5a626c', '#2a3038', 0.22, 0.72), bv=0.006, gl=0.4, sh=0.35)
        rng = np.random.default_rng(int(a * 100) + 50)
        for j in range(8):
            y = 0.25 + j * 0.058
            D(cv, rect(a + 0.01, y, b - 0.01, y + 0.045), '#1e2228', gl=0.3)
            for i in range(4):
                if rng.random() < 0.7:
                    glowdot(cv, a + 0.02 + i * 0.022, y + 0.022, 0.004, ('#5aff7a', '#5ac8ff', '#ffb040')[(i + j) % 3], 0.6)
    kibble(cv, 0.50, 0.86, 0.72)
    # the scientist at the screen
    S(cv, rect(0.78, 0.60, 0.92, 0.63), '#d8dce0', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.83, 0.63, 0.87, 0.86), '#9aa2aa', bv=0.004, sh=0.3)
    S(cv, rrect(0.74, 0.40, 0.96, 0.56, 0.01), '#2a2e36', bv=0.006, gl=0.5, sh=0.35)
    cv.over('#0a1830', rect(0.755, 0.415, 0.945, 0.545))
    cv.over('#5ac8ff', line([(0.76 + 0.18 * t, 0.50 - 0.05 * math.sin(t * 9) * math.exp(-t * 2)) for t in np.linspace(0, 1, 40)], 0.004))
    cv.over('#5aff9a', lines([((0.77, 0.43 + 0.015 * k), (0.84, 0.43 + 0.015 * k)) for k in range(3)], 0.003) * 0.8)
    figure(cv, 0.72, 0.92, 0.40, d=1, pose='work', coat='#f4f6f8', legs='#3a4050', skin=SKINS[2], hat='hair', hatc='#3a2a1e')


@wonder('information', 'lab', people='none')
def hz_kibble_balance(cv):
    if not ICON:
        kibble_splash(cv)
        return
    cv.fill(vgrad('#3a5a7a', '#14243a', 0.0, 1.0))
    lightpool(cv, 0.5, 0.40, 0.45, '#cfe8ff', 0.3)
    S(cv, rect(-0.1, 0.86, 1.1, 1.02), '#5a6470', bv=0.004, gl=0.3, sh=0.2)
    kibble(cv, 0.52, 0.88, 0.80)


def standards_splash(cv):
    cv.fill(vgrad('#6a3a1e', '#3a1e0e', 0.0, 0.72))
    cv.over('#2a1408', lines([((x, 0.0), (x, 0.72)) for x in np.arange(XL, XR, 0.15)], mw(0.008, 0.003)) * 0.6)
    cv.over('#2a1408', lines([((XL, y), (XR, y)) for y in (0.20, 0.46)], mw(0.008, 0.003)) * 0.6)
    cv.over(vgrad('#5a3a22', '#2a1a0e', 0.72, 1.0), band(0.72, 1.02))
    for x in (-0.05, 0.50, 1.05):
        thin(cv, line([(x, 0.0), (x, 0.10)], 0.004), '#3a2a1a', sh=0)
        glowdot(cv, x, 0.12, 0.018, '#ffe0a0', 0.9)
        lightpool(cv, x, 0.30, 0.28, '#ffd080', 0.3)
    # the kilogram under its double glass bell on a stone pier
    S(cv, rect(0.42, 0.56, 0.58, 0.90), vgrad('#c8c4b8', '#7a766c', 0.56, 0.90), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.40, 0.54, 0.60, 0.58), '#d8d4c8', bv=0.004, gl=0.3, sh=0.3)
    kilogram(cv, 0.50, 0.54, 0.04, col='#d8dce0')
    bell_jar(cv, 0.50, 0.545, 0.08, 0.10, a=0.15)
    bell_jar(cv, 0.50, 0.548, 0.13, 0.16, a=0.12)
    # left: brass balances in glass cases on a long table, scientists bending over them
    S(cv, rect(-0.26, 0.62, 0.32, 0.66), '#6a3a1e', bv=0.004, gl=0.4, sh=0.4)
    for x, jar in ((-0.18, False), (0.10, True)):
        S(cv, rect(x - 0.07, 0.60, x + 0.07, 0.62), '#3a2414', bv=0.003, gl=0.4, sh=0.3)
        S(cv, rect(x - 0.008, 0.44, x + 0.008, 0.60), hgrad('#ffe080', '#8a6a20', x - 0.008, x + 0.008), bv=0.003, gl=0.7, sh=0.2)
        S(cv, rect(x - 0.075, 0.435, x + 0.075, 0.447), BRASS, bv=0.003, gl=0.8, sh=0.25)
        S(cv, poly([(x - 0.012, 0.435), (x + 0.012, 0.435), (x, 0.415)]), BRASS, bv=0.002, gl=0.8, sh=0.1)
        for px in (x - 0.07, x + 0.07):
            for dx in (-0.025, 0.025):
                cv.over('#c8a040', line([(px, 0.447), (px + dx, 0.55)], 0.0022))
            S(cv, ell(px, 0.553, 0.032, 0.008) * band(0.55, 9), BRASS, bv=0.003, gl=0.8, sh=0.25)
        weight(cv, x + 0.07, 0.552, 0.03, col=BRASS)
        if jar:
            bell_jar(cv, x, 0.60, 0.20, 0.24, a=0.14)
    figure(cv, -0.03, 0.92, 0.40, d=-1, pose='work', coat='#1e1e26', legs='#2a2a30', skin=SKINS[1], hat='hair', hatc='#6a6a6a')
    figure(cv, 0.24, 0.92, 0.38, d=-1, pose='stand', coat='#2a2420', legs='#2a2a30', skin=SKINS[0], hat='hair')
    # right: the long comparator - a bar on a carriage under two microscopes
    S(cv, rect(0.66, 0.66, 1.20, 0.70), '#5a5e66', bv=0.004, gl=0.5, sh=0.4)
    for x in (0.70, 1.16):
        S(cv, rect(x - 0.02, 0.70, x + 0.02, 0.90), '#4a4e56', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rect(0.70, 0.635, 1.16, 0.655), GOLD, bv=0.004, gl=0.8, sh=0.3)
    for x in (0.78, 1.08):
        S(cv, rect(x - 0.012, 0.42, x + 0.012, 0.64), '#3a3e46', bv=0.003, gl=0.5, sh=0.2)
        S(cv, rot(rect(x - 0.016, 0.50, x + 0.016, 0.62), -10, x, 0.56), '#2a2a30', bv=0.004, gl=0.6, sh=0.2)
        S(cv, rect(x - 0.04, 0.40, x + 0.04, 0.43), BRASS, bv=0.003, gl=0.7, sh=0.2)
    figure(cv, 0.92, 0.92, 0.40, d=-1, pose='work', coat='#1a1a22', legs='#2a2a30', skin=SKINS[1], hat='hair', hatc='#4a3020')


@wonder('industrial', 'town', national=True, people='none', tod='day', horizon=0.84)
def hz_capstone_measure(cv):
    if not ICON:
        standards_splash(cv)
        return
    house(cv, 0.50, 0.66, 0.84, 0.34, wall='#ece2c8', roof='flat', windows='arched', winc='#3a4a5a', door=False, courses='stone')
    S(cv, union(ell(0.50, 0.32, 0.12, 0.10) * band(-9, 0.325), rect(0.36, 0.31, 0.64, 0.34)), vgrad('#8a96a0', '#4a5460', 0.22, 0.33), bv=0.012, gl=0.5, sh=0.3)
    S(cv, rect(0.495, 0.18, 0.505, 0.23), '#4a5460', bv=0.002, sh=0)
    S(cv, rect(0.08, 0.66, 0.92, 0.70), '#d8d0bc', bv=0.004, gl=0.3, sh=0.3)
    # in front: the kilogram under a glass bell on a pier, the gilded metre bar on two rests
    S(cv, rect(0.18, 0.66, 0.36, 0.90), vgrad('#bab4a8', '#6a665c', 0.66, 0.90), bv=0.01, gl=0.3, sh=0.4)
    kilogram(cv, 0.27, 0.66, 0.09)
    bell_jar(cv, 0.27, 0.665, 0.15, 0.20, a=0.25)
    for x in (0.52, 0.86):
        S(cv, rect(x - 0.025, 0.76, x + 0.025, 0.90), '#5a5e66', bv=0.004, gl=0.4, sh=0.3)
    bar = poly([(0.44, 0.73), (0.94, 0.73), (0.95, 0.765), (0.43, 0.765)])
    S(cv, bar, vgrad('#fff0a0', '#b08020', 0.73, 0.765), bv=0.008, gl=0.9, sh=0.45)
    D(cv, rect(0.46, 0.742, 0.92, 0.752), '#8a6a18')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jm', procs=4)
