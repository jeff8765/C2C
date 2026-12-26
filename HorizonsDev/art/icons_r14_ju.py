"""Round 14 "Cavalcade" - thread JU "The Lamp-bearer" (nursing): 4 technology icons (no seal, decision 33), 10
building icons, 2 World Wonders and the capstone (icon + splash from ONE scene each) of staging/JU/_work/art_JU.tsv.
Painter r14-art-w1, 2026-12-06.

No red cross or red crescent anywhere, no badge that reads as an organisation's logo: the lamp, the ward, the bed and
the district nurse's bag carry the pictures. Nurses are the kit's faceless figures.

    python icons_r14_ju.py [ids] --procs 4                                                         -> out/r14_ju/icon
    $env:PAINT_MODE='splash'; python icons_r14_ju.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_ju/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve                                         # noqa: F401
from icons_r8_threads_a import busts                                             # noqa: F401
from icons_r8_units_a import lightpool                                           # noqa: F401
from icons_r11_wm import figure, blobm, tex                                      # noqa: F401
from icons_r11_pa import rarch                                                   # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
NAVY = '#1e2a4a'
LINEN = '#f6f4ee'
RBRICK = '#9a4a32'


# ===================================================================================== helpers
def fanoos(cv, cx, cy, s, brass='#a8843a'):
    """The Crimean ward lantern (a Turkish fanoos): a pleated paper cylinder between brass cap and base, lit."""
    body = rrect(cx - s * 0.22, cy - s * 0.30, cx + s * 0.22, cy + s * 0.28, s * 0.10)
    cv.glow(body, '#ffc860', s * 0.5, 0.9)
    S(cv, body, rgrad(cx, cy, s * 0.4, '#fff4c8', '#e8b050'), bv=s * 0.06, gl=0.4, sh=0.3)
    cv.over('#c88a30', lines([((cx - s * 0.22, cy - s * 0.30 + s * 0.58 * t), (cx + s * 0.22, cy - s * 0.30 + s * 0.58 * t)) for t in np.linspace(0.08, 0.92, 9)], mw(0.008, 0.002)) * body * 0.6)
    for (y0, y1, w) in ((cy - s * 0.40, cy - s * 0.28, 0.24), (cy + s * 0.26, cy + s * 0.36, 0.25)):
        S(cv, rect(cx - s * w, y0, cx + s * w, y1), vgrad(lighten(brass, 0.25), darken(brass, 0.25), y0, y1), bv=s * 0.03, gl=0.7, sh=0.3)
    S(cv, ell(cx, cy - s * 0.40, s * 0.18, s * 0.08) * band(-9, cy - s * 0.40), brass, bv=s * 0.03, gl=0.7, sh=0.2)
    S(cv, ring(cx, cy - s * 0.52, s * 0.07, s * 0.07, s * 0.025), brass, bv=s * 0.01, gl=0.6, sh=0.2)
    S(cv, rect(cx - s * 0.06, cy + s * 0.36, cx + s * 0.06, cy + s * 0.44), darken(brass, 0.2), bv=s * 0.02, gl=0.5, sh=0.3)


def oil_lamp(cv, cx, cy, s, brass='#d8a840', flame=True):
    """A small classical brass oil lamp: a boat-shaped body, a loop handle at the back, a spout with a flame."""
    body = union(ell(cx, cy, s * 0.30, s * 0.13), poly([(cx + s * 0.10, cy - s * 0.08), (cx + s * 0.48, cy - s * 0.05), (cx + s * 0.50, cy + s * 0.02), (cx + s * 0.10, cy + s * 0.10)]))
    S(cv, ring(cx - s * 0.34, cy - s * 0.04, s * 0.10, s * 0.09, s * 0.04), brass, bv=s * 0.015, gl=0.7, sh=0.3)
    S(cv, body, vgrad(lighten(brass, 0.35), darken(brass, 0.3), cy - s * 0.13, cy + s * 0.13), bv=s * 0.06, gl=0.9, sh=0.4)
    S(cv, ell(cx, cy - s * 0.10, s * 0.10, s * 0.035), darken(brass, 0.3), bv=s * 0.01, gl=0.4, sh=0.0, depth=-1)
    S(cv, rect(cx - s * 0.14, cy + s * 0.10, cx + s * 0.14, cy + s * 0.16), darken(brass, 0.1), bv=s * 0.02, gl=0.6, sh=0.3)
    if flame:
        fx, fy = cx + s * 0.49, cy - s * 0.07
        cv.glow(ell(fx, fy - s * 0.08, s * 0.05, s * 0.1), '#ffc860', s * 0.4, 0.9)
        S(cv, poly([(fx - s * 0.04, fy), (fx + s * 0.005, fy - s * 0.24), (fx + s * 0.04, fy)]), vgrad('#fffbe0', '#ffa030', fy - s * 0.24, fy), bv=s * 0.01, gl=0.6, sh=0.0, ol=0.2)


def navy_register(cv, cx, cy, w, h, cloth=NAVY, gilt=GOLD):
    S(cv, rect(cx - w / 2, cy - h / 2 + h * 0.18, cx + w / 2, cy + h / 2), '#f2ecdc', bv=h * 0.05, gl=0.2, sh=0.45)
    cv.over('#c8bea8', lines([((cx - w / 2 + w * 0.03, cy - h / 2 + h * (0.3 + 0.12 * k)), (cx + w / 2 - w * 0.03, cy - h / 2 + h * (0.3 + 0.12 * k))) for k in range(5)], mw(0.006, 0.002)) * 0.7)
    S(cv, rect(cx - w / 2 - w * 0.02, cy - h / 2, cx + w / 2 + w * 0.02, cy - h / 2 + h * 0.22), vgrad(lighten(cloth, 0.25), cloth, cy - h / 2, cy - h / 2 + h * 0.22), bv=h * 0.06, gl=0.4, sh=0.3)
    S(cv, rect(cx - w / 2 - w * 0.02, cy + h / 2 - h * 0.18, cx + w / 2 + w * 0.02, cy + h / 2), darken(cloth, 0.1), bv=h * 0.05, gl=0.3, sh=0.3)
    D(cv, rect(cx - w / 2 - w * 0.02, cy - h / 2 + h * 0.08, cx - w / 2 + w * 0.10, cy - h / 2 + h * 0.12), gilt)


def laurel_sprig(cv, x0, y0, x1, y1, col='#4a7a3a'):
    thin(cv, curve([(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.03), (x1, y1)], mw(0.012, 0.004)), '#5a4a2a', sh=0.1)
    for k in range(7):
        t = (k + 0.5) / 7
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 0.03 * math.sin(math.pi * t)
        for e in (-1, 1):
            S(cv, rot(ell(x + 0.012 * e, y - 0.02 * e, 0.028, 0.012), 40 * e - 20, x + 0.012 * e, y - 0.02 * e), col, bv=0.006, gl=0.4, sh=0.2, ol=0.45)


def nurse(cv, x, base, s, d=1, pose='stand', dress=NAVY, cap=LINEN, apron=True, cape=None, lamp=False):
    """A nurse of 1860-1920: long dark dress, white apron and white cap (a faceless figure)."""
    P = figure(cv, x, base, s, d=d, pose=pose, coat=dress, robe=dress, skin=SKINS[1], hat='coif', hatc=cap)
    if apron and pose not in ('sit', 'kneel'):
        n_, p_ = P['n'], P['p']
        S(cv, poly([(p_[0] - s * 0.08, n_[1] + s * 0.14), (p_[0] + s * 0.08, n_[1] + s * 0.14), (p_[0] + s * 0.12, base - s * 0.06), (p_[0] - s * 0.12, base - s * 0.06)]),
          LINEN, bv=s * 0.02, gl=0.3, sh=0.0, ol=0.4)
    if cape:
        n_ = P['n']
        S(cv, poly([(n_[0] - s * 0.12, n_[1] + s * 0.02), (n_[0] + s * 0.12, n_[1] + s * 0.02), (n_[0] + s * 0.16, n_[1] + s * 0.24), (n_[0] - s * 0.16, n_[1] + s * 0.24)]), cape, bv=s * 0.03, gl=0.3, sh=0.1, ol=0.45)
    if lamp:
        hx, hy = P['a1'][1]
        fanoos(cv, hx + d * s * 0.03, hy + s * 0.05, s * 0.14)
    return P


def bed(cv, x0, x1, top, h, frame='#8a8e96', sheet=LINEN, person=None, head_left=True):
    """A hospital bed in side view; person = skin colour to show a patient's head on the pillow and body under the cover."""
    for x in (x0 + 0.01, x1 - 0.01):
        S(cv, rect(x - h * 0.06, top - h * 0.3, x + h * 0.06, top + h), frame, bv=h * 0.03, gl=0.5, sh=0.3)
    S(cv, rect(x0, top, x1, top + h * 0.35), sheet, bv=h * 0.08, gl=0.3, sh=0.35)
    S(cv, rect(x0, top + h * 0.35, x1, top + h * 0.45), frame, bv=h * 0.03, gl=0.5, sh=0.2)
    px = x0 + (x1 - x0) * (0.14 if head_left else 0.86)
    S(cv, ell(px, top - h * 0.04, (x1 - x0) * 0.11, h * 0.14), '#ffffff', bv=h * 0.06, gl=0.3, sh=0.2)
    if person:
        S(cv, ell(px + (x1 - x0) * (0.03 if head_left else -0.03), top - h * 0.16, h * 0.16, h * 0.18), person, bv=h * 0.05, gl=0.3, sh=0.2)
        S(cv, ell((x0 + x1) / 2 + (x1 - x0) * (0.08 if head_left else -0.08), top - h * 0.02, (x1 - x0) * 0.36, h * 0.16), lighten(sheet, 0.02), bv=h * 0.08, gl=0.3, sh=0.25)
        cv.over('#c8c4bc', line([(x0 + (x1 - x0) * (0.25 if head_left else 0.05), top - h * 0.06), (x0 + (x1 - x0) * (0.95 if head_left else 0.75), top - h * 0.06)], mw(0.006, 0.002)) * 0.5)


def bicycle(cv, cx, base, s, col='#1a1a1e', bag='#7a4a24'):
    r = s * 0.22
    for x in (cx - s * 0.33, cx + s * 0.33):
        S(cv, ring(x, base - r, r, r, s * 0.03), col, bv=s * 0.01, gl=0.4, sh=0.3)
        cv.over('#8a8e96', lines([((x, base - r), (x + math.cos(a) * r, base - r + math.sin(a) * r)) for a in np.linspace(0, 6.28, 12, endpoint=False)], mw(0.004, 0.0012)) * 0.8)
    bb = (cx - s * 0.02, base - r)
    seat = (cx - s * 0.12, base - s * 0.52)
    head = (cx + s * 0.24, base - s * 0.55)
    fr = [((cx - s * 0.33, base - r), bb), (bb, seat), (seat, (cx - s * 0.33, base - r)), (bb, head), (seat, (cx + s * 0.22, base - s * 0.48)), (head, (cx + s * 0.33, base - r))]
    S(cv, lines(fr, s * 0.035), col, bv=s * 0.01, gl=0.5, sh=0.3)
    S(cv, ell(seat[0], seat[1] - s * 0.02, s * 0.07, s * 0.025), '#3a2a1e', bv=s * 0.01, gl=0.4, sh=0.2)
    S(cv, curve([(head[0] - s * 0.04, head[1] - s * 0.06), (head[0] + s * 0.02, head[1] - s * 0.05), (head[0] + s * 0.08, head[1] - s * 0.02)], s * 0.03), col, bv=s * 0.01, gl=0.5, sh=0.2)
    S(cv, rect(cx - s * 0.46, base - s * 0.50, cx - s * 0.20, base - s * 0.47), col, bv=s * 0.006, sh=0.2)   # rear rack
    bm = union(rrect(cx - s * 0.44, base - s * 0.68, cx - s * 0.20, base - s * 0.50, s * 0.04), ell(cx - s * 0.32, base - s * 0.68, s * 0.12, s * 0.05))
    S(cv, bm, vgrad(lighten(bag, 0.2), darken(bag, 0.2), base - s * 0.72, base - s * 0.5), bv=s * 0.03, gl=0.5, sh=0.35)
    cv.over(BRASS, ells([(cx - s * 0.32, base - s * 0.62, s * 0.018, s * 0.018)]))
    S(cv, ring(cx - s * 0.32, base - s * 0.74, s * 0.05, s * 0.035, s * 0.015) * band(-9, base - s * 0.72), darken(bag, 0.3), bv=s * 0.005, sh=0.1)


def brick_wall_bg(cv, y0=0.0, y1=0.86, col=RBRICK):
    cv.fill(vgrad(lighten(col, 0.08), darken(col, 0.15), y0, y1))
    m = band(y0, y1)
    courses(cv, m, y0, y1, 0.04, darken(col, 0.4), a=0.5)


def beam_scale(cv, x, base, s, col='#e8e6e0', metal=BRASS):
    S(cv, rect(x - s * 0.22, base - s * 0.06, x + s * 0.22, base), '#4a4e56', bv=s * 0.02, gl=0.3, sh=0.4)
    S(cv, rect(x - s * 0.20, base - s * 0.10, x + s * 0.20, base - s * 0.06), '#8a8e96', bv=s * 0.01, gl=0.4, sh=0.2)
    S(cv, rect(x + s * 0.12, base - s * 0.80, x + s * 0.17, base - s * 0.06), col, bv=s * 0.015, gl=0.5, sh=0.3)
    S(cv, rect(x - s * 0.06, base - s * 0.80, x + s * 0.17, base - s * 0.76), metal, bv=s * 0.01, gl=0.7, sh=0.2)
    S(cv, rect(x - s * 0.01, base - s * 0.82, x + s * 0.03, base - s * 0.74), '#4a4e56', bv=s * 0.006, gl=0.4, sh=0.2)


def height_chart(cv, x0, y0, x1, y1, col='#f2e6a8'):
    S(cv, rect(x0, y0, x1, y1), col, bv=0.004, gl=0.2, sh=0.3)
    H = y1 - y0
    cv.over('#7a6a3a', lines([((x0, y0 + H * t), (x0 + (x1 - x0) * (0.6 if k % 5 == 0 else 0.3), y0 + H * t)) for k, t in enumerate(np.linspace(0.04, 0.96, 24))], mw(0.006, 0.002)) * 0.8)


def monitor(cv, x, y, w, h, trace='#5aff8a'):
    S(cv, rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, w * 0.06), '#3a3e46', bv=w * 0.06, gl=0.4, sh=0.35)
    scr = rect(x - w * 0.42, y - h * 0.38, x + w * 0.42, y + h * 0.38)
    D(cv, scr, '#0a1a14', depth=-1)
    pts = []
    for t in np.linspace(0, 1, 40):
        u = (t * 3) % 1
        v = 0.0 if not (0.4 < u < 0.55) else (-0.9 if u < 0.47 else 0.6)
        pts.append((x - w * 0.40 + w * 0.80 * t, y + h * 0.05 + h * 0.25 * v))
    cv.over(trace, line(pts, mw(0.012, 0.004)) * scr)
    cv.glow(line(pts, mw(0.006, 0.002)) * scr, trace, w * 0.06, 0.5)


def ventilator(cv, x, base, s, col='#e4e8ee'):
    S(cv, rect(x - s * 0.04, base - s * 0.55, x + s * 0.04, base), '#8a8e96', bv=s * 0.02, gl=0.5, sh=0.3)
    for k in (-1, 1):
        S(cv, rect(x + k * s * 0.10 - s * 0.03, base - s * 0.04, x + k * s * 0.10 + s * 0.03, base), '#3a3e46', bv=s * 0.01, sh=0.2)
    S(cv, rrect(x - s * 0.20, base - s * 0.95, x + s * 0.20, base - s * 0.55, s * 0.04), col, bv=s * 0.04, gl=0.5, sh=0.35)
    S(cv, rect(x - s * 0.10, base - s * 0.88, x + s * 0.10, base - s * 0.62), '#bfe4f4', bv=s * 0.02, gl=0.8, sh=0.0, depth=-1)
    cv.over('#7aa8c0', lines([((x - s * 0.10, base - s * y), (x + s * 0.10, base - s * y)) for y in np.arange(0.65, 0.86, 0.04)], mw(0.006, 0.002)) * 0.8)


def ceiling_lamp(cv, x, y, s):
    thin(cv, line([(x, -0.05), (x, y - s * 0.3)], mw(0.012, 0.004)), '#8a8e96', sh=0.0)
    S(cv, ell(x, y, s, s * 0.45) * band(-9, y + 0.001), '#d8dce2', bv=s * 0.1, gl=0.6, sh=0.3)
    S(cv, ell(x, y, s * 0.7, s * 0.12), '#fffbe8', bv=s * 0.05, gl=0.9, sh=0.0)
    cv.add('#fffbe8', blur(poly([(x - s * 0.7, y), (x + s * 0.7, y), (x + s * 2.0, y + s * 4.0), (x - s * 2.0, y + s * 4.0)]), 0.04) * 0.18)


def pram(cv, x, base, s, col='#2a3a5a'):
    for xx in (x - s * 0.22, x + s * 0.22):
        S(cv, ring(xx, base - s * 0.12, s * 0.12, s * 0.12, s * 0.03), '#2a2a2e', bv=s * 0.01, gl=0.4, sh=0.3)
    S(cv, union(rrect(x - s * 0.36, base - s * 0.55, x + s * 0.30, base - s * 0.25, s * 0.08), ell(x - s * 0.22, base - s * 0.55, s * 0.18, s * 0.22) * band(-9, base - s * 0.5)),
      col, bv=s * 0.06, gl=0.5, sh=0.35)
    thin(cv, line([(x + s * 0.30, base - s * 0.45), (x + s * 0.46, base - s * 0.70)], s * 0.035), '#8a8e96', sh=0.1)


def robot(cv, x, base, s, col='#f4f6f8', trim='#9ac0e0'):
    """A soft white care robot: a rounded body on a wheeled base, a round head with two dark eye dots."""
    S(cv, rrect(x - s * 0.24, base - s * 0.14, x + s * 0.24, base, s * 0.06), '#c8ccd2', bv=s * 0.04, gl=0.4, sh=0.4)
    S(cv, ell(x, base - s * 0.42, s * 0.24, s * 0.30), vgrad('#ffffff', '#c8d0d8', base - s * 0.72, base - s * 0.12), bv=s * 0.08, gl=0.6, sh=0.4)
    S(cv, ell(x, base - s * 0.86, s * 0.18, s * 0.16), vgrad('#ffffff', '#c8d0d8', base - s * 1.0, base - s * 0.7), bv=s * 0.06, gl=0.6, sh=0.3)
    cv.over('#2a3a4a', ells([(x - s * 0.06, base - s * 0.87, s * 0.025, s * 0.03), (x + s * 0.06, base - s * 0.87, s * 0.025, s * 0.03)]))
    S(cv, ell(x, base - s * 0.42, s * 0.10, s * 0.06), trim, bv=s * 0.02, gl=0.6, sh=0.0)


def lying_person(cv, x0, x1, y, s, coat='#a8c8e0', skin=SKINS[1]):
    S(cv, rrect(x0 + s * 0.2, y - s * 0.12, x1, y + s * 0.10, s * 0.10), coat, bv=s * 0.05, gl=0.3, sh=0.3)
    S(cv, ell(x0 + s * 0.10, y - s * 0.03, s * 0.12, s * 0.13), skin, bv=s * 0.04, gl=0.3, sh=0.3)
    S(cv, ell(x0 + s * 0.06, y - s * 0.12, s * 0.11, s * 0.06), '#d8d4cc', bv=s * 0.02, gl=0.2, sh=0.0)


def hand_shape(cv, x, y, s, ang=0, skin=SKINS[1], old=False, sleeve=None):
    """A hand seen from above, fingers pointing along +x before rotation by ang: palm, four slender fingers, thumb,
    and a sleeve cuff behind the wrist."""
    R_ = lambda m: rot(m, ang, x, y)
    if sleeve:
        S(cv, R_(rrect(x - s * 1.2, y - s * 0.24, x - s * 0.30, y + s * 0.24, s * 0.08)), sleeve, bv=s * 0.06, gl=0.3, sh=0.35)
    palm = union(ell(x, y, s * 0.30, s * 0.22), rrect(x - s * 0.36, y - s * 0.15, x - s * 0.05, y + s * 0.15, s * 0.1))
    fingers = [rrect(x + s * 0.12, y - s * 0.19 + s * 0.11 * k, x + s * (0.62 - 0.07 * abs(k - 1.3)), y - s * 0.11 + s * 0.11 * k, s * 0.04) for k in range(4)]
    thumb = rot(rrect(x - s * 0.05, y - s * 0.36, x + s * 0.26, y - s * 0.27, s * 0.045), 22, x - s * 0.05, y - s * 0.3)
    m = union(palm, thumb, *fingers)
    S(cv, R_(m), skin, bv=s * 0.07, gl=0.35, sh=0.4, ol=0.55)
    cv.over(darken(skin, 0.28), R_(lines([((x + s * 0.12, y - s * 0.08 + s * 0.11 * k), (x + s * 0.20, y - s * 0.08 + s * 0.11 * k)) for k in range(3)], mw(0.005, 0.0015))) * 0.6)
    if old:
        cv.over(darken(skin, 0.22), R_(lines([((x - s * 0.24, y - s * 0.08), (x + s * 0.06, y - s * 0.12)), ((x - s * 0.24, y + s * 0.05), (x + s * 0.06, y + s * 0.02))], mw(0.005, 0.0015))) * 0.6)


def vase_flowers(cv, x, base, s, cols=('#f0c030', '#f4f0e6', '#e86a8a')):
    for k, c in enumerate(cols * 2):
        a = math.radians(-120 + 60 * (k / 5.0))
        fx, fy = x + math.cos(a) * s * 0.40 + (k - 2.5) * s * 0.04, base - s * 0.62 - abs(math.sin(a)) * s * 0.35
        thin(cv, line([(x, base - s * 0.4), (fx, fy)], mw(0.008, 0.0025)), '#4a8a3a', sh=0.0, ol=0.3)
        S(cv, ell(fx, fy, s * 0.07, s * 0.07), c, bv=s * 0.02, gl=0.4, sh=0.2, ol=0.4)
        cv.over('#e8a020', ell(fx, fy, s * 0.025, s * 0.025))
    S(cv, union(ell(x, base - s * 0.18, s * 0.14, s * 0.18), rect(x - s * 0.06, base - s * 0.42, x + s * 0.06, base - s * 0.2)), '#a8c8e0', bv=s * 0.05, gl=0.7, sh=0.35)


def brick_block(cv, x0, x1, base, h, storeys, col=RBRICK, win='#3a4a5a', trim='#efe6d2', roof='#4a4e56', balconies=False):
    S(cv, rect(x0, base - h, x1, base), vgrad(lighten(col, 0.1), darken(col, 0.15), base - h, base), bv=0.006, gl=0.2, sh=0.4)
    courses(cv, rect(x0, base - h, x1, base), base - h, base, 0.02, darken(col, 0.35), a=0.25)
    sh_ = h / storeys
    n = max(3, int((x1 - x0) / 0.07))
    for j in range(storeys):
        y = base - h + sh_ * j
        D(cv, union(*[rect(x0 + (x1 - x0) * (i + 0.28) / n, y + sh_ * 0.22, x0 + (x1 - x0) * (i + 0.72) / n, y + sh_ * 0.75) for i in range(n)]), win, depth=-1)
        cv.over(trim, union(*[rect(x0 + (x1 - x0) * (i + 0.26) / n, y + sh_ * 0.74, x0 + (x1 - x0) * (i + 0.74) / n, y + sh_ * 0.80) for i in range(n)]) * 0.9)
        if balconies and j > 0:
            S(cv, rect(x0 - 0.01, y + sh_ * 0.82, x1 + 0.01, y + sh_ * 0.92), '#e8e6e0', bv=0.004, gl=0.4, sh=0.35)
    S(cv, rect(x0 - 0.01, base - h - 0.02, x1 + 0.01, base - h + 0.005), roof, bv=0.004, gl=0.3, sh=0.3)


def garden_lawn(cv, y=0.84, col='#6aa04a'):
    cv.over(vgrad(lighten(col, 0.1), darken(col, 0.15), y, 1.0), band(y, 1.02))


def bush(cv, x, base, s, col='#3a7a3a'):
    S(cv, blobm(x, base - s * 0.4, s * 0.55, s * 0.42, cv.rng, 0.3, 9), vgrad(lighten(col, 0.2), darken(col, 0.2), base - s, base), bv=s * 0.1, gl=0.2, sh=0.3, ol=0.4)


def flower_dots(cv, x0, x1, y0, y1, n, cols=('#e84a6a', '#f0c030', '#f4f0e6', '#a86ad8')):
    rng = cv.rng
    cv.over(cols[0], ells([(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), 0.008, 0.007) for _ in range(n)]))
    cv.over(cols[1], ells([(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), 0.008, 0.007) for _ in range(n)]))
    cv.over(cols[2], ells([(x0 + (x1 - x0) * rng.random(), y0 + (y1 - y0) * rng.random(), 0.008, 0.007) for _ in range(n // 2)]))


def corner_tower(cv, x, base, h, w, col='#d8bc84', roof='#7a8088'):
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.12), darken(col, 0.2), x - w / 2, x + w / 2), bv=w * 0.08, gl=0.3, sh=0.35)
    D(cv, union(*[rect(x - w * 0.12, base - h * t, x + w * 0.12, base - h * t + h * 0.06) for t in (0.85, 0.65, 0.45)]), '#3a3434', depth=-1)
    S(cv, poly([(x - w * 0.62, base - h), (x, base - h - w * 1.5), (x + w * 0.62, base - h)]), vgrad(lighten(roof, 0.25), darken(roof, 0.2), base - h - w * 1.5, base - h), bv=w * 0.06, gl=0.6, sh=0.3)
    thin(cv, line([(x, base - h - w * 1.5), (x, base - h - w * 1.8)], mw(0.008, 0.003)), GOLD, sh=0.0)


# ===================================================================================== technologies (no seal: decision 33)
@tech('industrial', mark=False)
def hz_tech_trained_nursing(cv):
    cv.over('#1a1a2a', blur(ell(0.5, 0.52, 0.42, 0.42), 0.06) * 0.5)
    cv.add('#ffb040', blur(ell(0.5, 0.54, 0.34, 0.40), 0.10) * 0.45)
    fanoos(cv, 0.50, 0.54, 0.76)


@tech('atomic', mark=False)
def hz_tech_intensive_care(cv):
    S(cv, curve([(0.62, 0.62), (0.80, 0.78), (0.70, 0.92), (0.40, 0.90), (0.20, 0.80)], 0.06), vgrad('#e8f4fa', '#9ac0d8', 0.6, 0.95), bv=0.02, gl=0.8, sh=0.3)
    cv.over('#7aa8c0', lines([((x, 0.85), (x, 0.92)) for x in np.arange(0.36, 0.66, 0.035)], 0.004) * curve([(0.62, 0.62), (0.80, 0.78), (0.70, 0.92), (0.40, 0.90), (0.20, 0.80)], 0.06) * 0.6)
    S(cv, poly([(0.10, 0.70), (0.26, 0.74), (0.22, 0.88), (0.08, 0.84)]), '#bfe0f0', bv=0.02, gl=0.8, sh=0.3)      # the face mask
    bag = union(ell(0.52, 0.42, 0.22, 0.26), rect(0.48, 0.60, 0.58, 0.68))
    S(cv, bag, vgrad('#4a4a50', '#141416', 0.16, 0.68), bv=0.05, gl=0.7, sh=0.45)
    hand_shape(cv, 0.50, 0.34, 0.36, ang=-90, skin='#f4f6f8', sleeve='#9ac0e0')


@tech('atomic', mark=False)
def hz_tech_palliative_care(cv):
    cv.over(vgrad('#fbfaf6', '#d8d6ce', 0.10, 0.94), rect(0.06, 0.10, 0.94, 0.94))
    cv.over('#c8c4bc', curve([(0.06, 0.34), (0.50, 0.30), (0.94, 0.36)], 0.006) * 0.6)
    cv.over('#c8c4bc', curve([(0.06, 0.88), (0.50, 0.84), (0.94, 0.90)], 0.006) * 0.6)
    hand_shape(cv, 0.40, 0.60, 0.40, ang=0, skin='#ecd0bc', old=True, sleeve='#c8b8dc')        # the older hand, resting
    hand_shape(cv, 0.66, 0.74, 0.34, ang=200, skin=SKINS[3], sleeve='#4a7aa8')                 # a hand beneath
    hand_shape(cv, 0.62, 0.48, 0.36, ang=150, skin=SKINS[3], sleeve='#4a7aa8')                 # a hand laid over it
    vase_flowers(cv, 0.20, 0.42, 0.34, cols=('#f0c030', '#f4f0e6', '#e86a8a'))


@tech('nanotech', mark=False)
def hz_tech_care_robotics(cv):
    S(cv, rect(0.04, 0.70, 0.60, 0.80), '#f4f2ec', bv=0.01, gl=0.3, sh=0.35)
    S(cv, rect(0.06, 0.80, 0.09, 0.92), '#8a8e96', bv=0.004, sh=0.3)
    S(cv, rect(0.55, 0.80, 0.58, 0.92), '#8a8e96', bv=0.004, sh=0.3)
    robot(cv, 0.70, 0.94, 0.78)
    S(cv, curve([(0.66, 0.60), (0.56, 0.66), (0.40, 0.66), (0.26, 0.62)], 0.055), '#f4f6f8', bv=0.02, gl=0.6, sh=0.35)
    lying_person(cv, 0.14, 0.64, 0.56, 0.44, coat='#5a82c0', skin=SKINS[1])
    S(cv, curve([(0.68, 0.50), (0.58, 0.46), (0.46, 0.50)], 0.05), '#f4f6f8', bv=0.02, gl=0.6, sh=0.35)


# ===================================================================================== buildings
@building('industrial', 'town', tod='day', horizon=0.62)
def hz_nursing_school(cv):
    brick_block(cv, -0.05, 1.05, 0.62, 0.40, 3, col='#8a4a34')
    cv.over(vgrad('#a8a090', '#8a8478', 0.62, 1.0), band(0.62, 1.02))
    P = nurse(cv, 0.50, 0.96, 0.78, d=1, pose='stand', dress=NAVY)
    hx, hy = P['a2'][1]
    S(cv, rect(hx - 0.09, hy - 0.10, hx + 0.01, hy + 0.04), '#6a2a22', bv=0.008, gl=0.4, sh=0.3)
    D(cv, rect(hx - 0.09, hy - 0.09, hx - 0.075, hy + 0.03), '#f2ecdc')


@building('industrial', 'town', tod='day', horizon=0.80)
def hz_deaconess_house(cv):
    x0, x1, base, h = 0.12, 0.88, 0.86, 0.42
    S(cv, rect(x0, base - h, x1, base), vgrad('#b0583c', '#7a3a28', base - h, base), bv=0.008, gl=0.2, sh=0.4)
    courses(cv, rect(x0, base - h, x1, base), base - h, base, 0.025, '#5a2a1e', a=0.3)
    S(cv, poly([(x0 - 0.03, base - h), (0.50, base - h - 0.18), (x1 + 0.03, base - h)]), vgrad('#7a8088', '#4a4e56', base - h - 0.18, base - h), bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(0.46, base - h - 0.30, 0.54, base - h - 0.12), '#f0ece2', bv=0.004, gl=0.3, sh=0.3)          # the bell turret
    D(cv, rarch(0.50, base - h - 0.25, 0.04, base - h - 0.16), '#3a3434', depth=-1)
    S(cv, ell(0.50, base - h - 0.22, 0.012, 0.016), BRASS, bv=0.003, gl=0.7, sh=0.0)
    S(cv, poly([(0.45, base - h - 0.30), (0.50, base - h - 0.38), (0.55, base - h - 0.30)]), '#4a4e56', bv=0.004, gl=0.4, sh=0.2)
    for x in (0.22, 0.36, 0.64, 0.78):
        for y in (base - h + 0.06, base - h + 0.22):
            S(cv, rect(x - 0.035, y, x + 0.035, y + 0.10), '#f0ece2', bv=0.003, gl=0.3, sh=0.2)
            D(cv, rect(x - 0.025, y + 0.008, x + 0.025, y + 0.092), '#3a4450', depth=-1)
    D(cv, rarch(0.50, base - 0.12, 0.10, base), '#3a2a22', depth=-1)
    S(cv, union(rect(0.492, base - h + 0.04, 0.508, base - h + 0.17), rect(0.465, base - h + 0.075, 0.535, base - h + 0.09)), '#5a5e66', bv=0.004, gl=0.4, sh=0.3)   # a plain iron cross


@building('industrial', 'country', tod='day', horizon=0.56)
def hz_nurses_home(cv):
    brick_block(cv, 0.06, 0.94, 0.66, 0.40, 3, col=RBRICK, trim='#f2ead6')
    S(cv, poly([(0.02, 0.27), (0.98, 0.27), (0.94, 0.25), (0.06, 0.25)]), '#4a4e56', bv=0.004, sh=0.2)
    D(cv, rect(0.46, 0.56, 0.54, 0.66), '#3a2a22', depth=-1)
    garden_lawn(cv, 0.66)
    path = poly([(0.46, 0.66), (0.54, 0.66), (0.70, 1.02), (0.30, 1.02)])
    cv.over(vgrad('#e8dcc0', '#c8b890', 0.66, 1.0), path)
    for (x, s) in ((0.14, 0.14), (0.86, 0.14), (0.22, 0.10), (0.78, 0.10)):
        bush(cv, x, 0.80 if s > 0.12 else 0.72, s)
    flower_dots(cv, 0.04, 0.30, 0.86, 0.96, 10)
    flower_dots(cv, 0.70, 0.96, 0.86, 0.96, 10)


@building('industrial', 'town', tod='day', horizon=0.86)
def hz_district_nurses_station(cv):
    brick_wall_bg(cv, 0.0, 0.86)
    cv.over(vgrad('#8a8478', '#6a645a', 0.86, 1.0), band(0.86, 1.02))
    bicycle(cv, 0.52, 0.94, 0.86)


@building('industrial', 'interior', horizon=0.84)
def hz_school_nurses_room(cv):
    cv.fill(vgrad('#f4f0dc', '#d8d0b0', 0.0, 0.84))
    cv.over(vgrad('#a8946a', '#7a6a4a', 0.84, 1.0), band(0.84, 1.02))
    S(cv, rect(0.36, 0.14, 0.70, 0.56), vgrad('#ffffff', '#d8d8d4', 0.14, 0.56), bv=0.012, gl=0.5, sh=0.45)   # a plain white wall cabinet
    cv.over('#c8c8c4', line([(0.53, 0.16), (0.53, 0.54)], 0.004))
    S(cv, rrect(0.555, 0.32, 0.575, 0.40, 0.006), BRASS, bv=0.004, gl=0.8, sh=0.2)
    height_chart(cv, 0.10, 0.10, 0.22, 0.84)
    beam_scale(cv, 0.66, 0.94, 0.52)


@building('atomic', 'lab', horizon=0.80)
def hz_intensive_care_ward(cv):
    ceiling_lamp(cv, 0.44, 0.14, 0.12)
    monitor(cv, 0.82, 0.34, 0.20, 0.16)
    thin(cv, line([(0.82, 0.42), (0.82, 0.86)], 0.012), '#8a8e96', sh=0.2)
    ventilator(cv, 0.14, 0.88, 0.42)
    thin(cv, curve([(0.18, 0.52), (0.26, 0.62), (0.34, 0.60)], 0.012), '#bfe0f0', sh=0.1)
    bed(cv, 0.24, 0.76, 0.62, 0.22, person=SKINS[1])


@building('atomic', 'town', tod='day', horizon=0.62)
def hz_community_health_centre(cv):
    S(cv, rect(0.04, 0.40, 0.96, 0.74), vgrad('#f8f8f4', '#d0d0cc', 0.40, 0.74), bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.00, 0.36, 1.00, 0.41), '#e8e8e4', bv=0.006, gl=0.4, sh=0.35)
    glass = rect(0.30, 0.46, 0.70, 0.74)
    S(cv, glass, vgrad('#a8d0e8', '#5a8ab0', 0.46, 0.74), bv=0.006, gl=0.8, sh=0.0, ol=0.4)
    cv.over('#e8e8e4', lines([((x, 0.46), (x, 0.74)) for x in (0.40, 0.50, 0.60)], 0.006))
    cv.add('#ffffff', poly([(0.32, 0.46), (0.40, 0.46), (0.32, 0.60)]) * 0.35)
    D(cv, union(rect(0.08, 0.48, 0.24, 0.60), rect(0.76, 0.48, 0.92, 0.60)), '#7aa8c8', gl=0.6)
    garden_lawn(cv, 0.74, '#6aa84a')
    cv.over('#c8c4b8', poly([(0.40, 0.74), (0.60, 0.74), (0.68, 1.02), (0.32, 1.02)]))
    pram(cv, 0.20, 0.90, 0.22)
    bicycle(cv, 0.80, 0.92, 0.30, col='#2a5a8a', bag='#2a5a8a')


@building('atomic', 'town', tod='day', horizon=0.80)
def hz_faculty_of_nursing(cv):
    STN = '#e4dcc8'
    S(cv, sub(rect(0.12, 0.20, 0.88, 0.90), union(rarch(0.50, 0.46, 0.40, 0.92))), vgrad(lighten(STN, 0.05), darken(STN, 0.18), 0.20, 0.90), bv=0.01, gl=0.3, sh=0.45)
    courses(cv, sub(rect(0.12, 0.20, 0.88, 0.90), rarch(0.50, 0.46, 0.40, 0.92)), 0.20, 0.90, 0.05, darken(STN, 0.3), a=0.3)
    cv.over(vgrad('#8ab8e0', '#cfe4f0', 0.26, 0.90), rarch(0.50, 0.46, 0.40, 0.92))
    cv.over(vgrad('#7aa85a', '#5a8a3a', 0.78, 0.92), rarch(0.50, 0.46, 0.40, 0.92) * band(0.78, 0.92))
    S(cv, rect(0.08, 0.14, 0.92, 0.21), lighten(STN, 0.06), bv=0.006, gl=0.4, sh=0.35)
    ks = poly([(0.42, 0.22), (0.58, 0.22), (0.55, 0.36), (0.45, 0.36)])                      # the keystone
    S(cv, ks, lighten(STN, 0.08), bv=0.008, gl=0.5, sh=0.4)
    S(cv, union(ell(0.50, 0.30, 0.045, 0.028), rect(0.455, 0.28, 0.545, 0.31), poly([(0.47, 0.27), (0.50, 0.25), (0.53, 0.27)])), '#f8f6f0', bv=0.006, gl=0.6, sh=0.25)   # a nurse's cap carved
    S(cv, rect(0.09, 0.90, 0.91, 0.94), darken(STN, 0.1), bv=0.004, sh=0.3)
    for x in (0.20, 0.80):
        S(cv, rect(x - 0.012, 0.32, x + 0.012, 0.86), '#c8a040', bv=0.004, gl=0.5, sh=0.2)


@building('atomic', 'country', tod='dusk', horizon=0.64)
def hz_hospice(cv):
    cv.over(vgrad('#2a3a6a', '#d88a6a', 0.0, 0.64), band(-1, 0.64))
    cv.over(vgrad('#3a5a34', '#2a4228', 0.64, 1.0), band(0.64, 1.02))
    house(cv, 0.50, 0.80, 0.60, 0.26, wall='#c8b89a', roof='hip', roofc='#5a4a44', windows=None, door=True)
    w = rect(0.62, 0.62, 0.72, 0.72)
    S(cv, w, '#ffd880', bv=0.004, gl=0.5, sh=0.0, ol=0.5)
    cv.over('#5a4a3a', union(line([(0.67, 0.62), (0.67, 0.72)], 0.006), line([(0.62, 0.67), (0.72, 0.67)], 0.006)))
    cv.glow(w, '#ffc860', 0.06, 0.9)
    lightpool(cv, 0.67, 0.86, 0.20, '#ffc860', 0.25)
    for (x, s) in ((0.12, 0.16), (0.88, 0.14), (0.24, 0.10)):
        bush(cv, x, 0.84, s, col='#2a5a30')
    flower_dots(cv, 0.06, 0.94, 0.88, 0.98, 14, cols=('#d86a8a', '#e8c060', '#d8d0f0'))


@building('nanotech', 'interior', horizon=0.72)
def hz_assisted_living_wing(cv):
    cv.fill(vgrad('#fafaf8', '#dcdedc', 0.0, 0.72))
    cv.over(vgrad('#d8c098', '#b89a70', 0.72, 1.0), poly([(-0.1, 1.02), (0.36, 0.72), (0.64, 0.72), (1.1, 1.02)]))
    cv.over('#e4e6e4', poly([(-0.1, 0.0), (0.36, 0.20), (0.36, 0.72), (-0.1, 1.02)]))
    cv.over('#d4d6d4', poly([(1.1, 0.0), (0.64, 0.20), (0.64, 0.72), (1.1, 1.02)]))
    cv.over('#eaf2fa', rect(0.36, 0.20, 0.64, 0.72))
    cv.over('#c8a878', union(line([(-0.1, 0.62), (0.36, 0.48)], 0.012), line([(1.1, 0.62), (0.64, 0.48)], 0.012)))   # handrails
    for x0 in (0.06, 0.22):
        D(cv, poly([(x0, 0.14 + x0 * 0.4), (x0 + 0.06, 0.17 + x0 * 0.4), (x0 + 0.06, 0.80 - x0 * 0.5), (x0, 0.84 - x0 * 0.5)]), '#a8c8e0')
    P = figure(cv, 0.36, 0.96, 0.60, d=1, pose='hold', coat='#8a7aa8', legs='#4a4a5a', skin=SKINS[1], hat='bun', hatc='#d8d8d8')
    fx = 0.48
    S(cv, union(lines([((fx, 0.96), (fx + 0.02, 0.60)), ((fx + 0.16, 0.96), (fx + 0.14, 0.60)), ((fx + 0.02, 0.62), (fx + 0.14, 0.62))], 0.014)), '#a8acb4', bv=0.004, gl=0.6, sh=0.3)
    robot(cv, 0.80, 0.96, 0.34)
    S(cv, rect(0.70, 0.60, 0.90, 0.63), '#e8d8b8', bv=0.004, gl=0.4, sh=0.3)
    S(cv, ell(0.76, 0.59, 0.03, 0.02), '#f8f8f4', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rect(0.82, 0.555, 0.85, 0.60), '#a8c8e0', bv=0.003, gl=0.7, sh=0.2)


# ===================================================================================== wonders and the capstone
def _scutari_splash(cv):
    pass


@wonder('industrial', 'coast', tod='day', horizon=0.62, water='#2a6aa0', ground='#c8b07a', people='none', clouds=0.2, splash=_scutari_splash)
def hz_scutari_barrack_hospital(cv):
    SST = '#dcc088'
    if ICON:
        cv.fill(vgrad('#6a9ad0', '#d8e8f4', 0.0, 0.70))
        hill = blob([(-0.1, 0.80), (0.20, 0.62), (0.80, 0.60), (1.1, 0.74), (1.1, 1.04), (-0.1, 1.04)])
        cv.over(vgrad('#8aa05a', '#5a7a3a', 0.60, 0.90), hill)
        water(cv, band(0.86, 1.02), '#3a7ab0', '#2a5a8a', 0.86, 1.0, n=3, a=0.3)
        S(cv, poly([(0.18, 0.40), (0.30, 0.32), (0.84, 0.32), (0.84, 0.40)]), '#7a8088', bv=0.006, gl=0.3, sh=0.3)
        S(cv, rect(0.18, 0.40, 0.70, 0.70), vgrad(lighten(SST, 0.08), darken(SST, 0.15), 0.40, 0.70), bv=0.008, gl=0.2, sh=0.4)   # front
        S(cv, poly([(0.70, 0.40), (0.84, 0.34), (0.84, 0.62), (0.70, 0.70)]), darken(SST, 0.25), bv=0.006, gl=0.1, sh=0.3)            # side
        D(cv, union(*[rect(x - 0.014, y, x + 0.014, y + 0.04) for x in np.arange(0.24, 0.68, 0.05) for y in (0.45, 0.53, 0.61)]), '#4a4038', depth=-1)
        for (x, b, h, w) in ((0.84, 0.62, 0.34, 0.07), (0.18, 0.70, 0.44, 0.09), (0.70, 0.70, 0.44, 0.09)):
            corner_tower(cv, x, b, h, w, col=SST)
        return
    cv.fill(vgrad('#0a1030', '#1a2450', 0.0, 1.0))                              # night in the long corridor
    vx, vy = 0.50, 0.42
    cv.over('#202a54', poly([(XL, -0.05), (vx - 0.10, vy - 0.12), (vx + 0.10, vy - 0.12), (XR, -0.05)]))
    for t in np.linspace(0.0, 1.0, 9) ** 1.6:                                  # vault ribs
        y = (vy - 0.12) - (vy - 0.12 + 0.05) * (1 - t)
        hw = 0.10 + (0.85) * (1 - t)
        cv.over('#2e3a6a', arc(vx, y + hw * 0.6, hw, hw * 0.6, 180, 360, mw(0.012, 0.004)) * 0.8)
    cv.over('#1a2244', poly([(XL, 1.02), (vx - 0.10, vy + 0.10), (vx + 0.10, vy + 0.10), (XR, 1.02)]))
    for i, t in enumerate(np.linspace(0.08, 0.86, 5)):                          # tall arched windows on the left onto the Bosphorus
        x = vx - 0.10 - (0.72) * (1 - t) ** 1.2 - 0.05
        w = 0.025 + 0.11 * (1 - t)
        wm = rarch(x, vy - 0.04 - 0.20 * (1 - t), w, vy + 0.04 + 0.12 * (1 - t))
        cv.over(vgrad('#3a4a8a', '#6a7ab0', 0.0, 0.6), wm)
        cv.over('#d8e0f0', wm * band(vy - 0.01 + 0.08 * (1 - t), 9) * 0.25)
        if i == 1:
            cv.over('#f4f4e8', ell(x, vy - 0.06 - 0.12 * (1 - t), w * 0.18, w * 0.18) * wm)
        cv.over('#1a2244', union(line([(x, vy - 0.20 * (1 - t) - 0.06), (x, vy + 0.12 * (1 - t))], mw(0.008, 0.003))) * wm)
    for side in (-1, 1):                                                         # rows of low beds
        for t in np.linspace(0.0, 0.85, 7):
            k = 1 - t
            y = vy + 0.12 + 0.46 * k ** 1.5
            x = vx + side * (0.12 + 0.62 * k ** 1.2)
            L = 0.04 + 0.22 * k
            bed(cv, x - L / 2, x + L / 2, y, 0.03 + 0.08 * k, frame='#3a3a4a', sheet='#c8ccd8', person='#b8a088', head_left=side > 0)
    cv.mul(band(-1, 2), 0.15)
    P = nurse(cv, 0.54, 0.98, 0.42, d=-1, pose='hold', dress='#1a1a24', cap='#f0f0ea', apron=False, lamp=True)
    hx, hy = P['a1'][1]
    lightpool(cv, hx, hy + 0.10, 0.36, '#ffc860', 0.35)
    cv.add('#ffc860', blur(ell(hx, hy, 0.16, 0.20), 0.08) * 0.25)


def _stc_splash(cv):
    pass


@wonder('atomic', 'country', tod='day', horizon=0.60, ground='#6aa04a', people='none', clouds=0.3, splash=_stc_splash)
def hz_st_christophers_hospice(cv):
    if ICON:
        cv.fill(vgrad('#6a9ad0', '#d8e8f4', 0.0, 0.70))
        brick_block(cv, 0.04, 0.96, 0.78, 0.50, 4, col='#8a5a3e', trim='#e8e2d4', roof='#5a5e64', balconies=True)
        S(cv, rect(0.40, 0.42, 0.56, 0.78), vgrad('#c8e4f4', '#6a9ac0', 0.42, 0.78), bv=0.006, gl=0.8, sh=0.0, ol=0.45)   # the tall entrance window
        cv.over('#e8e2d4', lines([((0.48, 0.42), (0.48, 0.78))] + [((0.40, y), (0.56, y)) for y in (0.54, 0.66)], 0.005))
        garden_lawn(cv, 0.78)
        bush(cv, 0.14, 0.86, 0.12)
        bush(cv, 0.86, 0.86, 0.12)
        return
    cv.fill(vgrad('#f4e8d0', '#d8c8a8', 0.0, 0.76))                            # a sunlit room, late 1960s
    win = rect(0.36, 0.08, 1.24, 0.60)
    cv.over(vgrad('#9ac8e8', '#d8ecf4', 0.08, 0.40), win)
    cv.over(vgrad('#7ab85a', '#4a8a3a', 0.40, 0.60), rect(0.36, 0.40, 1.24, 0.60))
    for (x, s) in ((0.52, 0.16), (0.80, 0.20), (1.10, 0.14)):
        K.tree(cv, x, 0.48, s, kind='round', leaf='#4a8a3a')
    flower_dots(cv, 0.40, 1.20, 0.50, 0.58, 18)
    S(cv, sub(rect(0.34, 0.06, 1.26, 0.62), win), '#f2efe6', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#f2efe6', union(*[rect(x - 0.006, 0.08, x + 0.006, 0.60) for x in (0.58, 0.80, 1.02)]))
    S(cv, rect(0.34, 0.60, 1.26, 0.64), '#e8e2d4', bv=0.004, gl=0.4, sh=0.35)
    vase_flowers(cv, 1.12, 0.60, 0.14, cols=('#f0c030', '#e86a8a', '#f4f0e6'))
    cv.add('#fff0c0', blur(poly([(0.40, 0.10), (1.20, 0.10), (0.90, 1.0), (0.10, 1.0)]), 0.06) * 0.25)
    cv.over(vgrad('#c8a878', '#a8865a', 0.76, 1.0), band(0.76, 1.02))
    S(cv, rect(-0.22, 0.10, -0.04, 0.78), '#a8845a', bv=0.006, gl=0.3, sh=0.4)    # the door, a doctor with a notebook
    D(cv, rect(-0.20, 0.12, -0.06, 0.78), '#e8dcc0')
    P = figure(cv, -0.13, 0.80, 0.42, d=1, pose='hold', coat='#f4f4f0', legs='#3a3a44', skin=SKINS[1], hat='hair')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.01, hy - 0.04, hx + 0.04, hy + 0.02), '#3a5a8a', bv=0.004, gl=0.3, sh=0.2)
    bed(cv, 0.24, 0.84, 0.70, 0.20, frame='#c8ccd2', sheet='#fbfaf6', person=SKINS[0], head_left=False)
    nurse(cv, 0.94, 0.98, 0.46, d=-1, pose='offer', dress='#4a6a9a', cap='#ffffff', apron=True)
    for (x, c, h) in ((0.10, '#8a4a3a', 'bun'), (0.24, '#3a5a4a', 'hair')):
        figure(cv, x, 0.98, 0.34, d=1, pose='sit', coat=c, legs='#3a3a44', skin=SKINS[1], hat=h)
    S(cv, rect(0.04, 0.86, 0.32, 0.88), '#7a5a3a', bv=0.004, sh=0.3)


def _college_splash(cv):
    pass


@wonder('atomic', 'interior', people='none', national=True, splash=_college_splash)
def hz_capstone_lamp_bearer(cv):
    if ICON:
        cv.fill(vgrad('#2a3a6a', '#141c34', 0.0, 1.0))
        cv.add('#ffd890', blur(ell(0.62, 0.44, 0.30, 0.26), 0.08) * 0.25)
        navy_register(cv, 0.50, 0.74, 0.70, 0.26)
        oil_lamp(cv, 0.42, 0.52, 0.62)
        laurel_sprig(cv, 0.14, 0.92, 0.46, 0.86)
        return
    cv.fill(vgrad('#5a4030', '#3a2a20', 0.0, 0.80))
    for x in np.arange(XL + 0.06, XR, 0.30):                                    # tall windows
        S(cv, rect(x - 0.07, 0.04, x + 0.07, 0.40), '#4a3424', bv=0.006, gl=0.2, sh=0.3)
        D(cv, rarch(x, 0.12, 0.11, 0.38), vgrad('#e8eef4', '#b8c8d8', 0.06, 0.38))
    S(cv, rect(XL, 0.40, XR, 0.46), '#4a2e1c', bv=0.006, gl=0.3, sh=0.4)           # the gallery
    busts(cv, list(np.arange(XL + 0.04, XR, 0.07)), 0.40, 0.06, ['#1e2a4a', '#2a2a3a'], hats=('coif',), hatcs={'coif': '#f8f6f0'}, dim=0.25)
    cv.over(vgrad('#6a4024', '#3a2416', 0.46, 1.0), band(0.46, 1.02))
    for j, (y, s) in enumerate(((0.56, 0.08), (0.66, 0.095), (0.77, 0.11), (0.89, 0.13))):
        S(cv, rect(XL, y + 0.005, XR, y + s * 0.5), '#5a3420', bv=0.006, gl=0.4, sh=0.4)
        xs = [x for x in np.arange(XL + 0.03 + 0.03 * (j % 2), XR, s * 0.75) if not (0.30 < x < 0.70) or j < 1]
        busts(cv, xs, y, s, ['#1e2a4a', '#24304e', '#1a2442'], hats=('coif',), hatcs={'coif': '#f8f6f0'})
    S(cv, rect(0.30, 0.66, 0.70, 0.70), '#7a4a2a', bv=0.006, gl=0.4, sh=0.4)        # the table with the register
    S(cv, rect(0.33, 0.70, 0.36, 0.92), '#5a3420', bv=0.004, sh=0.3)
    S(cv, rect(0.64, 0.70, 0.67, 0.92), '#5a3420', bv=0.004, sh=0.3)
    S(cv, rect(0.36, 0.585, 0.56, 0.665), GOLD, bv=0.006, gl=0.6, sh=0.3)
    D(cv, rect(0.37, 0.595, 0.55, 0.655), '#f4ecd4')
    cv.over('#7a6a50', lines([((0.38, 0.61 + 0.012 * k), (0.45, 0.61 + 0.012 * k)) for k in range(4)] + [((0.47, 0.61 + 0.012 * k), (0.54, 0.61 + 0.012 * k)) for k in range(4)], 0.002) * 0.7)
    S(cv, poly([(0.60, 0.66), (0.68, 0.66), (0.70, 0.52), (0.58, 0.52)]), '#6a4024', bv=0.006, gl=0.4, sh=0.35)   # lectern
    nurse(cv, 0.72, 0.84, 0.38, d=-1, pose='hold', dress='#1a1a2a', cap='#ffffff', apron=False, cape='#2a3a6a')


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_ju', procs=4)
