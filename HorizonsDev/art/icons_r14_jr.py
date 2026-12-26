"""Round 14 "Cavalcade" - thread JR "the Ambulance" (emergency medicine and blood): 4 technology icons (no seal,
decision 33), 10 building icons, 2 World Wonders and the capstone (icon + splash from one scene each), of
content/r14/staging/JR/art_JR.tsv. Painter r14-art-f1, 2026-12-06.

House rules kept: no red cross or red crescent anywhere, no Star of Life; ambulances carry a plain stripe and a roof
lamp; blood appears only as bottles and bags; no wounds. Larrey's flying ambulance (light two-wheeled sprung carriage,
1790s) and the Freedom House Ambulance Service (Pittsburgh, Hill District, 1967-75) from en.wikipedia.org summaries
fetched 2026-12-06. People are the kit's faceless figures.

    python icons_r14_jr.py [ids] --procs 4                                                         -> out/r14_jr/icon
    $env:PAINT_MODE='splash'; python icons_r14_jr.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jr/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3, horse                             # noqa: F401
from icons_r11_wm import figure, blobm, tex, smoke                              # noqa: F401
from icons_r11_ud import helicopter                                             # noqa: F401
from icons_r8_world_b import tufts                                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
BLOOD, PLASMA = '#8a0e14', '#f0d878'


# ===================================================================================== helpers
def room(cv, wall_top, wall_bot, fy=0.76, f_top='#5a5a5a', f_bot='#2a2a2a'):
    cv.fill(vgrad(wall_top, wall_bot, 0.0, fy))
    cv.over(vgrad(f_top, f_bot, fy, 1.0), band(fy, 1.02))
    cv.over(darken(f_top, 0.4), band(fy - 0.008, fy + 0.004) * 0.7)


def bottle(cv, x, base, w, fill=BLOOD, level=0.66, label=True):
    """A glass blood or plasma bottle standing at (x, base): body, shoulders, neck, cap, a blank paper label."""
    h = w * 2.2
    top = base - h
    body = union(rrect(x - w / 2, top + w * 0.5, x + w / 2, base, w * 0.15), poly([(x - w / 2, top + w * 0.55), (x - w * 0.18, top + w * 0.15), (x + w * 0.18, top + w * 0.15), (x + w / 2, top + w * 0.55)]))
    cv.over('#e8f2f6', body * 0.35)
    cv.over(vgrad(lighten(fill, 0.12), darken(fill, 0.2), top, base), body * band(base - h * level, 9))
    cv.over('#4a5a64', np.clip(blur(body, w * 0.04) * 0 + body - np.clip(shift(body, w * 0.06, 0) * shift(body, -w * 0.06, 0), 0, 1), 0, 1) * 0.7)
    S(cv, rect(x - w * 0.14, top - w * 0.12, x + w * 0.14, top + w * 0.2), '#8a8e96', bv=w * 0.05, gl=0.5, sh=0.1, ol=0.45)
    cv.add('#ffffff', ell(x + w * 0.18, top + w * 0.6, w * 0.12, w * 0.2) * 0.4)
    if label:
        ly = top + h * 0.56
        D(cv, rect(x - w * 0.40, ly, x + w * 0.40, ly + h * 0.16), '#f4ecd6', bv=0.002, ol=0.35)
    cv.add('#ffffff', rect(x - w * 0.36, top + h * 0.3, x - w * 0.24, base - h * 0.1) * 0.45)


def blood_bag(cv, x, y, w, fill=BLOOD):
    h = w * 1.5
    m = rrect(x - w / 2, y, x + w / 2, y + h, w * 0.2)
    S(cv, m, vgrad(lighten(fill, 0.12), darken(fill, 0.2), y, y + h), bv=w * 0.2, gl=0.7, sh=0.25)
    D(cv, rect(x - w * 0.3, y + h * 0.25, x + w * 0.3, y + h * 0.55), '#f4ecd6', bv=0.002, ol=0.3)
    thin(cv, line([(x, y + h), (x, y + h + w * 0.4)], mw(0.006, 0.0025)), darken(fill, 0.1), sh=0)
    S(cv, ell(x, y - w * 0.05, w * 0.12), '#d8dce2', bv=0.003, sh=0.1)


def van(cv, cx, base, L, body='#f6f6f2', stripe='#c82a2a', lamp='#ff3a2a', d=1, tilt=0.0, boxy=True):
    """A boxy ambulance van in side view facing d: a plain stripe and a roof lamp, no emblem."""
    H = L * 0.48
    x0, x1 = cx - L / 2, cx + L / 2
    front = x1 if d > 0 else x0
    pts = [(x0, base - L * 0.08), (x0, base - H), (front - d * L * 0.30, base - H) if d > 0 else (x1, base - H)]
    if d > 0:
        shape = poly([(x0, base - L * 0.08), (x0, base - H), (x1 - L * 0.30, base - H), (x1 - L * 0.22, base - H * 0.62), (x1, base - H * 0.52), (x1, base - L * 0.08)])
    else:
        shape = poly([(x1, base - L * 0.08), (x1, base - H), (x0 + L * 0.30, base - H), (x0 + L * 0.22, base - H * 0.62), (x0, base - H * 0.52), (x0, base - L * 0.08)])
    R = (lambda m: rot(m, tilt, cx, base)) if tilt else (lambda m: m)
    S(cv, R(shape), vgrad('#ffffff', darken(body, 0.15), base - H, base), bv=0.012, gl=0.5, sh=0.4)
    D(cv, R(rect(x0, base - H * 0.42, x1, base - H * 0.32) * shape), stripe)
    wx = x1 - L * 0.21 if d > 0 else x0 + L * 0.21
    D(cv, R(poly([(wx - d * L * 0.06, base - H * 0.86), (wx + d * L * 0.0, base - H * 0.86), (wx + d * L * 0.08, base - H * 0.6), (wx - d * L * 0.06, base - H * 0.6)])), '#3a4a5a')
    D(cv, R(rect(cx - L * 0.30, base - H * 0.86, cx - L * 0.08, base - H * 0.62)), '#3a4a5a')
    lx = x0 + L * 0.12 if d > 0 else x1 - L * 0.12
    S(cv, R(rrect(lx - L * 0.05, base - H - L * 0.06, lx + L * 0.05, base - H + 0.004, L * 0.02)), lamp, bv=0.006, gl=0.8, sh=0.2)
    cv.glow(R(ell(lx, base - H - L * 0.03, L * 0.04)), lamp, L * 0.08, 0.6)
    for k in (-0.30, 0.28):
        S(cv, R(ell(cx + k * L, base - L * 0.06, L * 0.085)), '#1a1a1e', bv=0.008, sh=0.25)
        D(cv, R(ell(cx + k * L, base - L * 0.06, L * 0.035)), '#9aa0a8')


def capsule(cv, cx, cy, L, H, tilt=0.0, frost=True):
    """An emergency-preservation capsule bed: a pale blue tub with a clear, frosted canopy."""
    R = (lambda m: rot(m, tilt, cx, cy)) if tilt else (lambda m: m)
    tub = R(rrect(cx - L / 2, cy, cx + L / 2, cy + H * 0.45, H * 0.2))
    S(cv, tub, vgrad('#e8f4fc', '#7aa8c8', cy, cy + H * 0.45), bv=0.02, gl=0.6, sh=0.4)
    D(cv, R(rect(cx - L / 2, cy + H * 0.16, cx + L / 2, cy + H * 0.2)), '#4a8ab8')
    canopy = R(ell(cx, cy, L / 2, H * 0.55) * band(-9, cy + 0.002))
    cv.over('#d8f0ff', canopy * 0.45)
    if frost:
        cv.over('#ffffff', canopy * noise(cv.rng, 40, 2) * 0.55)
    cv.add('#ffffff', R(arc(cx, cy, L * 0.42, H * 0.45, 200, 250, mw(0.014, 0.005))) * 0.7)
    S(cv, R(ring(cx, cy, L / 2, H * 0.55, mw(0.012, 0.005)) * band(-9, cy + 0.004)), '#c8d8e4', bv=0.004, gl=0.8, sh=0.15)
    return tub


def vapour(cv, pts, a=0.5):
    m = ells([(x, y, r, r * 0.7) for (x, y, r) in pts], soft=3)
    cv.over('#f4fbff', m * a)


# ===================================================================================== technologies
@tech('atomic', mark=False)
def hz_tech_blood_banking(cv):
    thin(cv, union(line([(0.66, 0.92), (0.66, 0.08)], mw(0.02, 0.008)), line([(0.40, 0.10), (0.70, 0.10)], mw(0.016, 0.006))), '#c8ccd2', sh=0.35)
    S(cv, ell(0.66, 0.93, 0.14, 0.03), '#9aa0a8', bv=0.006, gl=0.6, sh=0.35)
    thin(cv, line([(0.42, 0.10), (0.42, 0.18)], mw(0.01, 0.004)), '#9aa0a8')
    x, w = 0.42, 0.20
    body = union(rrect(x - w / 2, 0.18, x + w / 2, 0.58, 0.03), poly([(x - w / 2, 0.55), (x - w * 0.16, 0.65), (x + w * 0.16, 0.65), (x + w / 2, 0.55)]))
    cv.over('#e8f2f6', body * 0.35)
    cv.over(vgrad('#b01a20', '#5a060a', 0.24, 0.64), body * band(0.24, 9))
    S(cv, sub(body, union(rrect(x - w / 2 + 0.012, 0.19, x + w / 2 - 0.012, 0.57, 0.025), poly([(x - w / 2 + 0.012, 0.55), (x - w * 0.14, 0.63), (x + w * 0.14, 0.63), (x + w / 2 - 0.012, 0.55)]))), '#d8e8f0', bv=0.004, gl=0.9, sh=0.3, ol=0.5)
    D(cv, rect(x - w * 0.4, 0.30, x + w * 0.4, 0.42), '#f4ecd6', bv=0.002, ol=0.35)
    cv.add('#ffffff', rect(x - w * 0.36, 0.22, x - w * 0.26, 0.54) * 0.45)
    S(cv, rect(x - 0.025, 0.65, x + 0.025, 0.70), '#5a5a60', bv=0.004, gl=0.5, sh=0.2)
    thin(cv, line(bez3((x, 0.70), (x, 0.86), (0.20, 0.82), (0.18, 0.94)), mw(0.016, 0.006)), '#c8a070', sh=0.25)


@tech('atomic', mark=False)
def hz_tech_paramedicine(cv):
    S(cv, rect(XL, 0.86, XR, 1.02), vgrad('#6a6a6e', '#3a3a3e', 0.86, 1.0), bv=0.004, sh=0.2)
    body = rrect(0.16, 0.22, 0.84, 0.86, 0.03)
    S(cv, body, vgrad('#ffffff', '#c8ccd2', 0.22, 0.86), bv=0.02, gl=0.5, sh=0.45)
    D(cv, rect(0.16, 0.56, 0.84, 0.62), '#c82a2a')
    D(cv, rect(0.26, 0.30, 0.74, 0.80), '#2a323c', depth=-1)
    cv.over(vgrad('#d8e8f0', '#8a9aa8', 0.30, 0.80), rect(0.28, 0.32, 0.72, 0.80) * 0.85)
    S(cv, rect(0.30, 0.62, 0.70, 0.68), '#e8eaee', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.33, 0.58, 0.67, 0.63), '#e88a2a', bv=0.006, gl=0.4, sh=0.2)
    for (x0, x1) in ((0.04, 0.26), (0.74, 0.96)):
        S(cv, poly([(x0, 0.28), (x1, 0.30), (x1, 0.80), (x0, 0.84)]), vgrad('#ffffff', '#c8ccd2', 0.28, 0.84), bv=0.012, gl=0.5, sh=0.4)
        D(cv, poly([(x0, 0.57), (x1, 0.57), (x1, 0.62), (x0, 0.63)]), '#c82a2a')
        D(cv, poly([(x0 + 0.03, 0.34), (x1 - 0.03, 0.35), (x1 - 0.03, 0.48), (x0 + 0.03, 0.48)]), '#3a4a5a')
    S(cv, rrect(0.42, 0.12, 0.58, 0.22, 0.03), '#3a7aff', bv=0.012, gl=0.9, sh=0.3)
    cv.glow(ell(0.5, 0.17, 0.06), '#5a9aff', 0.10, 0.9)
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.05, 0.86, x + 0.05, 0.93), '#1a1a1e', bv=0.006, sh=0.2)


@tech('atomic', mark=False)
def hz_tech_trauma_systems(cv):
    roof = poly([(XL, 0.74), (XR, 0.70), (XR, 1.02), (XL, 1.02)])
    S(cv, roof, vgrad('#b8b4ac', '#7a7670', 0.70, 1.0), bv=0.006, sh=0.2)
    cv.over('#f8f8f4', ring(0.5, 0.86, 0.36, 0.09, mw(0.03, 0.012)))
    cv.mul(blur(ell(0.5, 0.86, 0.22, 0.04), 0.02), 0.4)
    top = helicopter(cv, 0.58, 0.54, 0.76, d=1, col='#c8241e')
    D(cv, rect(0.40, 0.54, 0.78, 0.57) * ell(0.58, 0.54, 0.20, 0.10), '#f8f8f4')
    cv.over('#2a2a2e', ell(0.58, top - 0.02, 0.44, 0.05) * 0.25)


@tech('transhuman', field='field', mark=False)
def hz_tech_emergency_preservation(cv):
    S(cv, poly([(0.34, 0.66), (0.66, 0.66), (0.60, 0.88), (0.40, 0.88)]), vgrad('#c8d0d8', '#6a7480', 0.66, 0.88), bv=0.012, gl=0.6, sh=0.4)
    S(cv, rrect(0.24, 0.86, 0.76, 0.92, 0.02), '#8a929c', bv=0.008, gl=0.5, sh=0.4)
    capsule(cv, 0.50, 0.48, 0.80, 0.40, tilt=0)
    vapour(cv, [(0.12, 0.62, 0.05), (0.08, 0.54, 0.04), (0.88, 0.48, 0.05), (0.92, 0.40, 0.04), (0.20, 0.72, 0.04), (0.80, 0.58, 0.04)], 0.55)


# ===================================================================================== Larrey's flying ambulances
def flying_ambulance(cv, cx, base, s, d=1, gait='gallop'):
    """A light two-wheeled covered carriage behind one horse, facing d; s = overall length."""
    u = s * 0.42
    hx = cx + d * s * 0.22
    A = horse(cv, hx, base, u, d=d, col='#6a3e22', legs=gait, head='fwd', tail='flow')
    cx0 = cx - d * s * 0.22
    thin(cv, line([(cx0 + d * s * 0.12, base - s * 0.20), (hx + d * u * 0.12, base - u * 0.62)], mw(0.012, 0.005)), '#4a2a14', sh=0.2)
    S(cv, rect(cx0 - s * 0.16, base - s * 0.28, cx0 + s * 0.16, base - s * 0.14), '#2a5a3a', bv=0.008, gl=0.4, sh=0.35)
    hood = union(ell(cx0, base - s * 0.28, s * 0.17, s * 0.16) * band(-9, base - s * 0.28), rect(cx0 - s * 0.17, base - s * 0.30, cx0 + s * 0.17, base - s * 0.27))
    S(cv, hood, vgrad('#e8d4a8', '#b89a68', base - s * 0.44, base - s * 0.28), bv=0.012, gl=0.3, sh=0.3)
    cv.over('#8a7048', lines([((cx0 + k * s * 0.06, base - s * 0.42 + abs(k) * s * 0.02), (cx0 + k * s * 0.06, base - s * 0.29)) for k in (-2, -1, 0, 1, 2)], mw(0.006, 0.0025)) * 0.5)
    wr = s * 0.12
    S(cv, ring(cx0, base - wr, wr, wr, mw(0.016, 0.006)), '#3a2414', bv=0.004, gl=0.3, sh=0.3)
    thin(cv, lines([((cx0 - wr * math.cos(a), base - wr - wr * math.sin(a)), (cx0 + wr * math.cos(a), base - wr + wr * math.sin(a))) for a in np.linspace(0, math.pi, 5)[:-1]], mw(0.008, 0.003)), '#5a3a1e', sh=0.1)
    return A


@wonder('renaissance', 'country', tod='day', horizon=0.62, people='none', flank='trees')
def hz_larreys_flying_ambulances(cv):
    if ICON:
        flying_ambulance(cv, 0.48, 0.86, 0.82, d=1)
        tufts(cv, cv.rng, 0.0, 1.0, 0.86, 0.98, 30, 0.05, '#4a8a2a', w=mw(0.008, 0.003))
        return
    rng = cv.rng
    # a hazy battle sky, and powder smoke drifting low across the field from the guns off to the left
    cv.over('#b8b4a8', blur(band(0.40, 0.80), 0.10) * 0.35)
    for layer, (col, a_, yc, rs) in enumerate((('#8a8680', 0.55, 0.58, 0.10), ('#a8a49c', 0.7, 0.63, 0.08), ('#d0ccc4', 0.75, 0.66, 0.06))):
        puffs = []
        for k in range(22):
            t = k / 21.0
            x = XMIN - 0.15 + (XMAX - XMIN + 0.3) * t
            y = yc - 0.12 * (1 - t) + 0.04 * math.sin(k * 1.7 + layer) + 0.02 * rng.random()
            r = rs * (1.4 - 0.7 * t) * (0.8 + 0.4 * rng.random())
            puffs.append((x, y, r * 1.7, r))
        cv.over(col, blur(ells(puffs, soft=3), 0.015) * a_ * (1.0 - 0.3 * layer / 2))
    # two flying ambulances racing to the right, the near one large in the foreground
    flying_ambulance(cv, 0.92, 0.79, 0.46, d=1)
    cv.over('#c8c4bc', blur(ells([(0.62 - 0.08 * k, 0.78 - 0.01 * k, 0.06 + 0.02 * k, 0.025 + 0.008 * k) for k in range(4)], soft=3), 0.01) * 0.45)
    tufts(cv, rng, XMIN, XMAX, 0.88, 1.0, 50, 0.05, '#4a8a2a', w=mw(0.008, 0.003))
    flying_ambulance(cv, 0.22, 0.96, 0.78, d=1)
    cv.over('#b8b0a0', blur(ells([(-0.10 - 0.10 * k, 0.95 - 0.01 * k, 0.07 + 0.03 * k, 0.03 + 0.01 * k) for k in range(4)], soft=3), 0.015) * 0.5)


# ===================================================================================== buildings (Blood Banking)
@building('atomic', 'lab')
def hz_blood_bank(cv):
    S(cv, rrect(0.18, 0.06, 0.82, 0.92, 0.03), vgrad('#ffffff', '#c8ccd2', 0.06, 0.92), bv=0.02, gl=0.4, sh=0.45)
    glass = rect(0.24, 0.12, 0.76, 0.84)
    cv.over('#e8f0f4', glass)
    for k, y in enumerate((0.16, 0.40, 0.62)):
        thin(cv, line([(0.25, y), (0.75, y)], mw(0.01, 0.004)), '#9aa0a8', sh=0.1)
        for x in np.arange(0.30, 0.74, 0.085):
            blood_bag(cv, x, y + 0.02, 0.07)
    cv.add('#ffffff', poly([(0.26, 0.82), (0.40, 0.14), (0.46, 0.14), (0.32, 0.82)]) * 0.25)
    S(cv, sub(rect(0.22, 0.10, 0.78, 0.86), glass), '#d8dce2', bv=0.006, gl=0.6, sh=0.2)
    S(cv, rect(0.70, 0.40, 0.73, 0.56), '#a8b0ba', bv=0.004, gl=0.9, sh=0.3)


@building('atomic', 'interior')
def hz_blood_donor_hall(cv):
    room(cv, '#efe6d0', '#d8ccae', 0.62, '#b89a70', '#8a6a44')
    for x in (0.14, 0.50, 0.86):
        D(cv, union(rect(x - 0.08, 0.10, x + 0.08, 0.42), ell(x, 0.10, 0.08, 0.05)), '#c8d8e4', depth=-1)
    # the camp bed with the donor lying at rest
    S(cv, rect(0.04, 0.60, 0.72, 0.66), '#6a8a4a', bv=0.008, gl=0.3, sh=0.4)
    thin(cv, lines([((0.08, 0.66), (0.16, 0.86)), ((0.16, 0.66), (0.08, 0.86)), ((0.60, 0.66), (0.68, 0.86)), ((0.68, 0.66), (0.60, 0.86))], mw(0.012, 0.005)), '#7a5a34', sh=0.3)
    S(cv, union(rrect(0.14, 0.53, 0.56, 0.61, 0.03)), '#3a5a8a', bv=0.012, gl=0.3, sh=0.2)
    S(cv, rrect(0.04, 0.53, 0.16, 0.60, 0.025), '#f4f0e4', bv=0.01, gl=0.3, sh=0.2)
    S(cv, ell(0.12, 0.51, 0.045), SKINS[1], bv=0.012, gl=0.2, sh=0.2)
    S(cv, ell(0.12, 0.49, 0.045, 0.03) * band(-9, 0.50), '#5a3a22', bv=0.006, sh=0)
    S(cv, rrect(0.40, 0.575, 0.66, 0.625, 0.022), '#f4f0e4', bv=0.012, gl=0.3, sh=0.3)
    limb(cv, [(0.22, 0.575), (0.38, 0.58)], 0.05, '#3a5a8a')
    limb(cv, [(0.38, 0.58), (0.58, 0.575)], 0.042, SKINS[1])
    S(cv, ell(0.61, 0.575, 0.03, 0.022), SKINS[1], bv=0.006, sh=0.1)
    D(cv, rect(0.47, 0.565, 0.51, 0.585), '#f4f8fc')
    thin(cv, line(bez3((0.49, 0.585), (0.52, 0.70), (0.70, 0.62), (0.80, 0.50)), mw(0.008, 0.003)), '#a8343a', sh=0.1)
    thin(cv, union(line([(0.80, 0.34), (0.80, 0.94)], mw(0.012, 0.005)), line([(0.74, 0.34), (0.86, 0.34)], mw(0.01, 0.004))), '#9aa0a8', sh=0.3)
    blood_bag(cv, 0.80, 0.37, 0.09)
    # the stool with a cup of tea
    S(cv, rect(0.84, 0.80, 0.98, 0.83), '#8a5a30', bv=0.006, gl=0.4, sh=0.35)
    thin(cv, lines([((0.84, 0.83), (0.84, 0.96)), ((0.96, 0.83), (0.96, 0.96))], mw(0.012, 0.005)), '#6a4422')
    S(cv, union(rect(0.86, 0.75, 0.92, 0.80), ell(0.89, 0.80, 0.03, 0.01)), '#f4f8fc', bv=0.006, gl=0.5, sh=0.25)
    S(cv, ring(0.93, 0.775, 0.015, 0.015, mw(0.008, 0.003)), '#f4f8fc', bv=0.003, sh=0.1)
    D(cv, ell(0.89, 0.752, 0.028, 0.008), '#a8703a')


@building('atomic', 'industrial', tod='day', horizon=0.90)
def hz_plasma_fractionation_plant(cv):
    room(cv, '#e4e8ec', '#b8c0c8', 0.80, '#9aa0a8', '#6a7078')
    thin(cv, union(line([(XL, 0.14), (XR, 0.14)], mw(0.02, 0.008)), line([(XL, 0.20), (XR, 0.20)], mw(0.014, 0.006))), '#a8b0ba', sh=0.3)
    for i, x in enumerate((0.14, 0.38, 0.62, 0.86)):
        top, base, r = 0.30, 0.80, 0.10
        S(cv, union(rect(x - r, top, x + r, base), ell(x, top, r, 0.05)), hgrad('#f4f6f8', '#7a828e', x - r, x + r), bv=0.02, gl=0.8, sh=0.4)
        S(cv, ell(x, top, r, 0.05), '#dfe4ea', bv=0.01, gl=0.6, sh=0, ol=0.45)
        thin(cv, line([(x, top - 0.04), (x, 0.14)], mw(0.014, 0.006)), '#a8b0ba', sh=0.2)
        S(cv, rect(x - r * 0.9, 0.80, x + r * 0.9, 0.86), '#8a929c', bv=0.004, sh=0.3)
    # the sight glass with pale yellow plasma
    tube = rrect(0.47, 0.34, 0.53, 0.76, 0.02)
    S(cv, rrect(0.455, 0.32, 0.545, 0.78, 0.025), '#c8ccd2', bv=0.008, gl=0.7, sh=0.35)
    cv.over('#e8f4f8', tube)
    cv.over(vgrad('#f8e898', '#d8b850', 0.46, 0.76), tube * band(0.46, 9))
    cv.add('#ffffff', rect(0.475, 0.36, 0.485, 0.74) * 0.6)
    thin(cv, lines([((0.24, 0.55), (0.455, 0.55)), ((0.545, 0.55), (0.76, 0.55))], mw(0.016, 0.006)), '#a8b0ba', sh=0.3)


@building('atomic', 'night', tod='night', ground='#2a2e3a', horizon=0.86)
def hz_casualty_department(cv):
    S(cv, rect(XL, 0.06, XR, 0.86), vgrad('#3a4258', '#22283a', 0.06, 0.86), bv=0.0, gl=0.0, sh=0.0, ol=0.0)
    D(cv, union(*[rect(x, y, x + 0.08, y + 0.06) for x in np.arange(-0.02, 1.0, 0.16) for y in (0.10, 0.22)]), '#ffe0a0')
    # canopy, the lit sign box, the double doors
    S(cv, rect(0.10, 0.34, 0.90, 0.40), '#d8dce2', bv=0.008, gl=0.4, sh=0.4)
    sign_ = rect(0.30, 0.28, 0.70, 0.34)
    S(cv, sign_, '#fbfbf6', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(0.30, 0.31, 0.70, 0.325), '#c82a2a')
    cv.glow(sign_, '#ffffff', 0.04, 0.7)
    for x in (0.14, 0.86):
        S(cv, rect(x - 0.015, 0.40, x + 0.015, 0.86), '#c8ccd2', bv=0.004, gl=0.5, sh=0.3)
    doors = rect(0.30, 0.46, 0.70, 0.86)
    cv.over('#fff4d8', doors)
    cv.glow(doors, '#fff0c8', 0.05, 0.6)
    thin(cv, union(line([(0.50, 0.46), (0.50, 0.86)], mw(0.012, 0.005)), line([(0.30, 0.46), (0.70, 0.46)], mw(0.012, 0.005)), line([(0.30, 0.86), (0.30, 0.46)], mw(0.012, 0.005)), line([(0.70, 0.86), (0.70, 0.46)], mw(0.012, 0.005))), '#8a929c', sh=0.1)
    lightpool(cv, 0.5, 0.92, 0.45, '#fff0c8', 0.35)
    # the stretcher trolley outside
    S(cv, rrect(0.56, 0.78, 0.96, 0.82, 0.01), '#e8eaee', bv=0.006, gl=0.4, sh=0.35)
    S(cv, rrect(0.58, 0.755, 0.70, 0.785, 0.01), '#f4f6f8', bv=0.006, gl=0.3, sh=0.2)
    thin(cv, lines([((0.60, 0.82), (0.60, 0.92)), ((0.92, 0.82), (0.92, 0.92))], mw(0.01, 0.004)), '#9aa0a8')
    S(cv, ells([(0.60, 0.93, 0.015, 0.015), (0.92, 0.93, 0.015, 0.015)]), '#1a1a1e', bv=0.003, sh=0.2)


# ===================================================================================== buildings (Paramedicine)
@building('atomic', 'interior')
def hz_ambulance_dispatch_centre(cv):
    room(cv, '#4a5060', '#2a2e38', 0.74, '#3a3a40', '#1a1a1e')
    S(cv, rect(0.06, 0.06, 0.94, 0.66), '#6a5a44', bv=0.01, gl=0.3, sh=0.45)
    mp = rect(0.09, 0.09, 0.91, 0.63)
    cv.over('#efe6cc', mp)
    cv.over('#a8c8e0', blobm(0.24, 0.40, 0.16, 0.24, cv.rng, 0.3, 10) * mp)
    cv.over('#4a8ac8', line(bez3((0.40, 0.09), (0.46, 0.30), (0.60, 0.40), (0.91, 0.46)), mw(0.012, 0.005)) * mp)
    cv.over('#c8a878', lines([((0.09, 0.20), (0.91, 0.28)), ((0.50, 0.09), (0.56, 0.63)), ((0.09, 0.52), (0.91, 0.58)), ((0.70, 0.09), (0.80, 0.63))], mw(0.008, 0.003)) * mp)
    rng = np.random.default_rng(6)
    for _ in range(12):
        x, y = 0.14 + 0.74 * rng.random(), 0.13 + 0.46 * rng.random()
        c = ('#d82a2a', '#d82a2a', '#2a6ad8', '#f0c020', '#2aa84a')[int(rng.random() * 5)]
        S(cv, ell(x, y, 0.017), c, bv=0.005, gl=0.8, sh=0.35)
    S(cv, rect(XL, 0.74, XR, 0.82), '#5a5a60', bv=0.008, gl=0.4, sh=0.4)
    thin(cv, arc(0.50, 0.76, 0.10, 0.08, 180, 360, mw(0.016, 0.006)), '#2a2a2e', sh=0.3)
    for x in (0.40, 0.60):
        S(cv, ell(x, 0.75, 0.035, 0.03), '#1a1a1e', bv=0.008, gl=0.4, sh=0.3)
    thin(cv, line(bez3((0.40, 0.76), (0.36, 0.80), (0.30, 0.78), (0.26, 0.77)), mw(0.008, 0.003)), '#2a2a2e', sh=0.1)
    S(cv, ell(0.25, 0.77, 0.012), '#3a3a3e', bv=0.003, sh=0.1)


@building('atomic', 'hall')
def hz_paramedic_school(cv):
    cv.fill(vgrad('#c8ccc0', '#9aa094', 0.0, 0.40))
    S(cv, rect(XL, 0.20, XR, 0.23), '#8a6a44', bv=0.004, gl=0.4, sh=0.3)
    cv.over(vgrad('#8a8478', '#5a5448', 0.40, 1.0), band(0.40, 1.02))
    mat = poly([(0.00, 0.44), (0.74, 0.44), (0.84, 0.98), (-0.10, 0.98)])
    S(cv, mat, vgrad('#3a7ad0', '#1e4a90', 0.44, 0.98), bv=0.012, gl=0.3, sh=0.3)
    skin = '#e0b894'
    S(cv, union(rrect(0.24, 0.56, 0.64, 0.84, 0.08), rrect(0.20, 0.62, 0.30, 0.78, 0.04)), vgrad('#ecc4a0', '#c8946c', 0.56, 0.84), bv=0.04, gl=0.35, sh=0.4)
    D(cv, ell(0.44, 0.66, 0.08, 0.03), '#f4d4b4')
    D(cv, ell(0.40, 0.75, 0.03, 0.02), '#b88060')
    S(cv, rect(0.14, 0.66, 0.22, 0.74), skin, bv=0.01, gl=0.3, sh=0.3)
    S(cv, ell(0.10, 0.70, 0.10, 0.09), vgrad('#f0caa8', '#c8946c', 0.61, 0.79), bv=0.03, gl=0.35, sh=0.35)
    D(cv, ell(0.06, 0.73, 0.025, 0.01), '#a87a5a')
    for k in (-1, 1):
        S(cv, rrect(0.30, 0.70 + k * 0.13 - 0.025, 0.58, 0.70 + k * 0.13 + 0.025, 0.02), '#d8a884', bv=0.012, gl=0.3, sh=0.3)
    # the defibrillator case, open, lid up
    S(cv, poly([(0.66, 0.40), (0.98, 0.40), (0.98, 0.62), (0.66, 0.62)]), vgrad('#f08a2a', '#b85a10', 0.40, 0.62), bv=0.014, gl=0.4, sh=0.35)
    D(cv, rect(0.69, 0.43, 0.95, 0.59), '#d8701a')
    S(cv, rect(0.64, 0.62, 1.00, 0.88), vgrad('#f09a3a', '#b85a10', 0.62, 0.88), bv=0.014, gl=0.4, sh=0.45)
    D(cv, rect(0.67, 0.65, 0.97, 0.85), '#2a2a2e', depth=-1)
    D(cv, rect(0.70, 0.68, 0.84, 0.78), '#0a2a14')
    cv.over('#3aff7a', line([(0.71, 0.73), (0.74, 0.73), (0.76, 0.69), (0.78, 0.77), (0.80, 0.73), (0.83, 0.73)], mw(0.008, 0.003)))
    for y in (0.70, 0.78):
        S(cv, ell(0.90, y, 0.045, 0.03), '#e8e8ea', bv=0.008, gl=0.5, sh=0.25)
    thin(cv, line(bez3((0.86, 0.70), (0.70, 0.60), (0.50, 0.58), (0.46, 0.64)), mw(0.01, 0.004)), '#2a2a2e', sh=0.2)


@building('atomic', 'country', tod='day', horizon=0.60)
def hz_air_rescue_base(cv):
    S(cv, union(rect(0.62, 0.40, 1.08, 0.70), ell(0.85, 0.40, 0.23, 0.10) * band(-9, 0.40)), vgrad('#e8eaee', '#a8acb2', 0.30, 0.70), bv=0.012, gl=0.3, sh=0.4)
    D(cv, rect(0.68, 0.48, 1.02, 0.70), '#3a3e46', depth=-1)
    S(cv, ell(0.40, 0.84, 0.36, 0.10), '#8a8a88', bv=0.008, gl=0.2, sh=0.25)
    cv.over('#f8f8f4', ring(0.40, 0.84, 0.30, 0.08, mw(0.02, 0.008)))
    top = helicopter(cv, 0.40, 0.66, 0.62, d=-1, col='#d0261e')
    D(cv, rect(0.24, 0.66, 0.56, 0.69) * ell(0.40, 0.66, 0.17, 0.09), '#f8f8f4')
    thin(cv, union(line([(0.48, 0.58), (0.58, 0.56)], mw(0.012, 0.005)), line([(0.58, 0.56), (0.58, 0.62)], mw(0.005, 0.002))), '#3a3a3e', sh=0.2)
    S(cv, ell(0.58, 0.63, 0.012), '#f0c020', bv=0.003, sh=0.1)


@building('atomic', 'town', tod='day', horizon=0.62)
def hz_regional_transfusion_centre(cv):
    S(cv, rect(-0.04, 0.30, 1.04, 0.66), vgrad('#f4f4f2', '#c8ccd0', 0.30, 0.66), bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(-0.04, 0.36, 1.04, 0.46), '#5a8ab8')
    D(cv, rect(-0.04, 0.30, 1.04, 0.33), '#c82a2a')
    # the van, open at the back, loaded with blue cool boxes
    van(cv, 0.60, 0.92, 0.66, d=1, lamp='#f0c020', stripe='#2a5ab8')
    D(cv, rect(0.40, 0.66, 0.62, 0.86), '#2a2e36', depth=-1)
    for (x, y) in ((0.455, 0.855), (0.565, 0.855), (0.455, 0.755), (0.565, 0.755)):
        S(cv, rect(x - 0.048, y - 0.09, x + 0.048, y), vgrad('#4a8ae8', '#1e4aa8', y - 0.09, y), bv=0.008, gl=0.5, sh=0.3)
        D(cv, rect(x - 0.044, y - 0.09, x + 0.044, y - 0.076), '#f4f4f2')
    S(cv, rect(0.24, 0.64, 0.40, 0.86), vgrad('#ffffff', '#c8ccd2', 0.64, 0.86), bv=0.008, gl=0.4, sh=0.4)
    D(cv, rect(0.24, 0.787, 0.40, 0.818), '#2a5ab8')


@wonder('atomic', 'city', tod='day', horizon=0.40, clouds=0.6, people='none')
def hz_freedom_house_ambulance_service(cv):
    slope = -0.30 if ICON else -0.22

    def gy(x):
        return 0.80 + slope * (x - 0.5)
    cv.over('#9aa0a8', blur(band(-1, 0.4), 0.05) * 0.3)
    # brick row houses stepping up the hill
    xs = np.arange(XMIN - 0.1, XMAX + 0.1, 0.20 if not ICON else 0.26)
    for i, x in enumerate(xs):
        b = gy(x + 0.1) - 0.04
        h = 0.40 if ICON else 0.36
        col = ('#a8452c', '#8a3a24', '#b8583a')[i % 3]
        S(cv, rect(x, b - h, x + (0.20 if not ICON else 0.26) + 0.004, b + 0.1), vgrad(lighten(col, 0.06), darken(col, 0.12), b - h, b), bv=0.006, gl=0.15, sh=0.3)
        cv.over(darken(col, 0.35), lines([((x, y), (x + 0.26, y)) for y in np.arange(b - h, b, 0.02)], mw(0.004, 0.0015)) * rect(x, b - h, x + 0.26, b + 0.1) * 0.3)
        w = 0.20 if not ICON else 0.26
        D(cv, rects([(x + w * 0.15, b - h * 0.8, x + w * 0.35, b - h * 0.55), (x + w * 0.6, b - h * 0.8, x + w * 0.8, b - h * 0.55), (x + w * 0.6, b - h * 0.42, x + w * 0.8, b - h * 0.18)]), '#2a2a34', depth=-1)
        D(cv, rect(x + w * 0.15, b - h * 0.42, x + w * 0.35, b), '#3a2418', depth=-1)
        S(cv, rect(x + w * 0.10, b - 0.004, x + w * 0.45, b + 0.02), '#a8a49c', bv=0.003, sh=0.25)
        S(cv, rect(x - 0.01, b - h - 0.02, x + w + 0.01, b - h + 0.005), '#5a4a40', bv=0.004, sh=0.2)
    road = poly([(XL, gy(XL)), (XR, gy(XR)), (XR, 1.05), (XL, 1.05)])
    cv.over(vgrad('#6a6a6e', '#3a3a3e', 0.6, 1.0), road)
    S(cv, poly([(XL, gy(XL) - 0.02), (XR, gy(XR) - 0.02), (XR, gy(XR) + 0.02), (XL, gy(XL) + 0.02)]), '#b8b4ac', bv=0.004, sh=0.2)
    ang = math.degrees(math.atan(-slope))
    if ICON:
        van(cv, 0.52, gy(0.52) + 0.07, 0.70, d=1, tilt=ang, lamp='#ff2a1a', stripe='#c82a2a')
        return
    van(cv, 0.30, gy(0.30) + 0.12, 0.40, d=1, tilt=ang, lamp='#ff2a1a', stripe='#c82a2a')
    # two paramedics kneel by a patient on the sidewalk; oxygen bottle and defibrillator case
    px = 0.78
    pb = gy(px) + 0.005
    S(cv, rot(rrect(px - 0.10, pb - 0.035, px + 0.12, pb, 0.015), ang, px, pb), '#5a6a8a', bv=0.006, gl=0.3, sh=0.25)
    S(cv, ell(px + 0.14, pb - 0.028, 0.022), SKINS[3], bv=0.006, sh=0.1)
    figure(cv, px - 0.05, pb + 0.005, 0.24, d=1, pose='kneel', coat='#f4f4f2', legs='#e8e8e4', skin=SKINS[4], hat='hair')
    figure(cv, px + 0.20, pb - 0.02, 0.24, d=-1, pose='kneel', coat='#f4f4f2', legs='#e8e8e4', skin=SKINS[3], hat='hair')
    S(cv, rot(rrect(px + 0.24, pb - 0.13, px + 0.27, pb - 0.02, 0.01), ang, px, pb), '#2a8a4a', bv=0.006, gl=0.6, sh=0.25)
    S(cv, rot(rect(px - 0.20, pb - 0.08, px - 0.11, pb - 0.02), ang, px, pb), '#5a5a60', bv=0.006, gl=0.5, sh=0.3)
    # neighbours watching from the steps
    for x in (-0.12, 0.62, 1.10, 1.18):
        figure(cv, x, gy(x) - 0.03, 0.20, d=1 if x < 0.7 else -1, pose='stand', coat=('#3a5a7a', '#7a4a3a', '#5a6a3a', '#8a6a3a')[int(abs(x) * 10) % 4], legs='#2a2a34', skin=SKINS[3 + int(abs(x) * 10) % 2], hat='hair')


@wonder('atomic', 'interior', national=True, people='none')
def hz_capstone_ambulance(cv):
    room(cv, '#c8d4dc', '#98a8b4', 0.80, '#8a929a', '#5a626a')
    if ICON:
        thin(cv, lines([((0.05, 0.02), (0.05, 0.94)), ((0.95, 0.02), (0.95, 0.94))], mw(0.018, 0.007)), '#9aa0a8', sh=0.3)
        for y in (0.44, 0.88):
            thin(cv, lines([((x, y - 0.30), (x, y)) for x in np.arange(0.075, 0.95, 0.17)] + [((0.05, y - 0.30), (0.95, y - 0.30))], mw(0.006, 0.0025)), '#b8bec6', sh=0.1)
            for x in np.arange(0.16, 0.90, 0.17):
                bottle(cv, x, y, 0.12)
            thin(cv, union(line([(0.05, y), (0.95, y)], mw(0.016, 0.006)), lines([((x, y), (x, y + 0.035)) for x in np.arange(0.07, 0.95, 0.06)], mw(0.006, 0.0025))), '#9aa0a8', sh=0.2)
        return
    # splash: a wartime blood depot - racks of blood and plasma, nurses labelling, donors queueing at the door
    for x0 in (XMIN + 0.02, 0.36):
        for y in (0.30, 0.52, 0.74):
            thin(cv, line([(x0, y), (x0 + 0.52, y)], 0.004), '#9aa0a8', sh=0.2)
            for i, x in enumerate(np.arange(x0 + 0.03, x0 + 0.50, 0.045)):
                bottle(cv, x, y, 0.034, fill=BLOOD if (i + int(y * 10)) % 3 else PLASMA, label=True)
        thin(cv, lines([((x0, 0.10), (x0, 0.80)), ((x0 + 0.52, 0.10), (x0 + 0.52, 0.80))], 0.005), '#9aa0a8', sh=0.2)
    for (x, d) in ((0.30, 1), (0.92, -1)):
        P = figure(cv, x, 0.96, 0.40, d=d, pose='work', coat='#f8f8f4', robe='#e8eef0', skin=SKINS[1], hat='bun', hatc='#5a3a22')
        hx, hy = P['h']
        S(cv, poly([(hx - 0.032, hy - 0.022), (hx + 0.032, hy - 0.022), (hx + 0.024, hy - 0.046), (hx - 0.024, hy - 0.046)]), '#ffffff', bv=0.004, gl=0.4, sh=0.25)
        S(cv, rect(P['a1'][1][0] - 0.012, P['a1'][1][1] - 0.02, P['a1'][1][0] + 0.012, P['a1'][1][1] + 0.01), '#f4ecd6', bv=0.002, sh=0.2)
    # the door with the queue under a poster of a red drop
    S(cv, rect(1.00, 0.24, 1.22, 0.80), '#2a4a3a', bv=0.008, gl=0.3, sh=0.3)
    cv.over('#f4f0e4', rect(1.03, 0.28, 1.19, 0.80) * 0.9)
    S(cv, rect(1.02, 0.06, 1.20, 0.22), '#f4ecd6', bv=0.004, gl=0.2, sh=0.35)
    drop(cv, 1.11, 0.14, 0.12, '#c8141a')
    for (x, c) in ((1.06, '#5a4a3a'), (1.16, '#3a4a5a'), (1.24, '#6a5a3a')):
        figure(cv, x, 0.96, 0.36, d=-1, pose='stand', coat=c, legs='#2a2a34', skin=SKINS[1], hat=('bowler', 'hair', 'bowler')[int(x * 100) % 3])


@building('atomic', 'lab')
def hz_trauma_centre(cv):
    cv.fill(vgrad('#d8ece4', '#a8c8bc', 0.0, 0.78))
    cv.over(vgrad('#c8d4d0', '#8a9a94', 0.78, 1.0), band(0.78, 1.02))
    thin(cv, union(line([(0.50, 0.0), (0.50, 0.10)], mw(0.016, 0.006)), line([(0.50, 0.10), (0.36, 0.16)], mw(0.016, 0.006))), '#c8ccd2', sh=0.3)
    S(cv, ell(0.40, 0.22, 0.26, 0.09), vgrad('#f4f6f8', '#9aa0a8', 0.13, 0.31), bv=0.02, gl=0.6, sh=0.4)
    for (dx, dy) in ((-0.14, 0.0), (-0.05, 0.03), (0.05, 0.03), (0.14, 0.0), (0.0, -0.03)):
        m = ell(0.40 + dx, 0.24 + dy, 0.035, 0.025)
        cv.over('#fffbe8', m)
        cv.glow(m, '#ffffff', 0.03, 0.6)
    cv.add('#ffffff', blur(poly([(0.20, 0.28), (0.60, 0.28), (0.76, 0.70), (0.06, 0.70)]), 0.05) * 0.25)
    S(cv, poly([(0.12, 0.62), (0.70, 0.62), (0.78, 0.70), (0.06, 0.70)]), '#2a8a6a', bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.06, 0.70, 0.78, 0.74), '#1e6a52', bv=0.006, sh=0.3)
    S(cv, rect(0.38, 0.74, 0.46, 0.90), '#a8b0ba', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(0.42, 0.91, 0.12, 0.025), '#8a929c', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, line([(0.86, 0.94), (0.86, 0.44)], mw(0.014, 0.006)), '#a8b0ba', sh=0.3)
    S(cv, rrect(0.76, 0.30, 0.96, 0.46, 0.015), '#3a3e46', bv=0.008, gl=0.5, sh=0.35)
    D(cv, rect(0.78, 0.32, 0.94, 0.44), '#0a1a10')
    cv.over('#3aff7a', line([(0.79, 0.38), (0.82, 0.38), (0.835, 0.34), (0.85, 0.42), (0.865, 0.38), (0.93, 0.38)], mw(0.008, 0.003)))


@building('transhuman', 'lab')
def hz_emergency_preservation_unit(cv):
    cv.fill(vgrad('#e8f2f8', '#b8ccd8', 0.0, 0.80))
    cv.over(vgrad('#c8d4dc', '#8a9aa8', 0.80, 1.0), band(0.80, 1.02))
    S(cv, rect(0.68, 0.18, 0.96, 0.80), vgrad('#f4f6f8', '#a8b4c0', 0.18, 0.80), bv=0.012, gl=0.4, sh=0.4)
    D(cv, rect(0.72, 0.24, 0.92, 0.40), '#1a2a3a')
    cv.over('#5ad8ff', lines([((0.74, 0.28 + k * 0.03), (0.86 - 0.03 * k, 0.28 + k * 0.03)) for k in range(4)], mw(0.008, 0.003)))
    tub = capsule(cv, 0.40, 0.56, 0.72, 0.32)
    S(cv, rect(0.12, 0.70, 0.20, 0.84), '#9aa0aa', bv=0.006, gl=0.5, sh=0.3)
    S(cv, rect(0.60, 0.70, 0.68, 0.84), '#9aa0aa', bv=0.006, gl=0.5, sh=0.3)
    for (y, c) in ((0.66, '#e8eef4'), (0.71, '#c8d8e4')):
        thin(cv, line(bez3((0.74, y), (0.86, y + 0.02), (0.82, 0.90), (0.98, 0.92)), mw(0.04, 0.016)), c, sh=0.35)
    vapour(cv, [(0.10, 0.52, 0.04), (0.70, 0.50, 0.035), (0.16, 0.46, 0.03)], 0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jr', procs=4)
