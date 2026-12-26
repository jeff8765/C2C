"""Round 11 "Grandeur" - thread RG, the Guild: collegia, guildhalls, the putting-out system, Cromford Mill, scientific
management, the ILO and telerobotics (15 icons, 5 of them World / National Wonders with splashes, 2 units).

    python icons_r11_rg.py [ids] [--procs 4]                                -> art/out/r11_rg/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rg.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b2, 2026-11-28. Wonders hand-drawn as themselves; own motifs at the top (figure copied from
icons_r11_wm, never imported).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP
import kit_scenery as KS

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
L0, L1 = XMIN - 0.06, XMAX + 0.06


def lx(pad=0.0):
    return pad if ICON else L0


def rx_(pad=0.0):
    return 1 - pad if ICON else L1


# ===================================================================================== own motifs
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'strike': dict(h=(0.08, 0.84), n=(0.05, 0.73), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                   a1=[(0.12, 0.80), (0.22, 0.86)], a2=[(0.14, 0.56), (0.26, 0.50)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'climb': dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(0.0, 0.48), l1=[(0.12, 0.34), (0.12, 0.12)], l2=[(-0.04, 0.24), (-0.10, 0.0)],
                  a1=[(0.04, 0.62), (0.08, 0.48)], a2=[(-0.04, 0.62), (-0.08, 0.48)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe down to the feet."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None and not seat:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def column(cv, x, top, base, w, col=MARBLE):
    S(cv, rect(x - w / 2, top, x + w / 2, base), hgrad(lighten(col, 0.15), darken(col, 0.25), x - w / 2, x + w / 2), bv=w * 0.3, gl=0.3, sh=0.3)
    S(cv, rect(x - w * 0.8, top - w * 0.4, x + w * 0.8, top), lighten(col, 0.05), bv=0.004, sh=0.2)
    S(cv, rect(x - w * 0.75, base - w * 0.3, x + w * 0.75, base), darken(col, 0.05), bv=0.004, sh=0.2)


def lit_windows(cv, xs, ys, w, h, col='#ffd070', glow=True):
    m = union(*[rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for x in xs for y in ys])
    cv.over(vgrad(lighten(col, 0.25), col, min(ys) - h, max(ys) + h), m)
    if glow:
        cv.glow(m, col, 0.02, 0.5)
    return m


def screen_view(cv, x0, y0, x1, y1, fn, frame='#2a2e36'):
    S(cv, rrect(x0 - 0.012, y0 - 0.012, x1 + 0.012, y1 + 0.012, 0.01), frame, bv=0.006, gl=0.4, sh=0.35)
    m = rect(x0, y0, x1, y1)
    inside(cv, m, fn)
    cv.add('#ffffff', m * blur(poly([(x0, y0), (x0 + (x1 - x0) * 0.5, y0), (x0, y1)]), 0.01) * 0.08)
    return m


def stopwatch(cv, cx, cy, r):
    S(cv, union(rect(cx - r * 0.12, cy - r * 1.32, cx + r * 0.12, cy - r * 0.9), ring(cx, cy - r * 1.42, r * 0.16, r * 0.12, r * 0.08)), '#c8ccd4', bv=0.006, gl=0.8, sh=0.3)
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.4, cy - r * 0.4, r * 2, '#f4f6f8', '#7a828c'), bv=r * 0.2, gl=0.9, sh=0.45)
    D(cv, ell(cx, cy, r * 0.82), '#f8f6ee', gl=0.3)
    cv.over('#2a2a2a', lines([((cx + r * 0.68 * math.cos(a), cy + r * 0.68 * math.sin(a)), (cx + r * 0.78 * math.cos(a), cy + r * 0.78 * math.sin(a)))
                              for a in np.linspace(0, 2 * math.pi, 13)[:-1]], mw(0.008, 0.003)))
    cv.over('#c82a2a', line([(cx, cy), (cx + r * 0.6 * math.cos(-1.1), cy + r * 0.6 * math.sin(-1.1))], mw(0.012, 0.004)))
    D(cv, ell(cx, cy, r * 0.08), '#2a2a2a')


def hammer_chisel(cv, cx, cy, s, col='#c8282a'):
    """crossed hammer and chisel, the emblem of the institute"""
    S(cv, rot(union(rect(cx - s * 0.05, cy - s * 0.45, cx + s * 0.05, cy + s * 0.4), poly([(cx - s * 0.05, cy + s * 0.4), (cx + s * 0.05, cy + s * 0.4), (cx, cy + s * 0.5)])), -40, cx, cy), col, bv=0.008, gl=0.4, sh=0.3)
    S(cv, rot(union(rect(cx - s * 0.035, cy - s * 0.3, cx + s * 0.035, cy + s * 0.48), rect(cx - s * 0.2, cy - s * 0.42, cx + s * 0.2, cy - s * 0.26)), 40, cx, cy), col, bv=0.008, gl=0.4, sh=0.3)


# ===================================================================================== buildings
@building('classical', 'town')
def hz_collegium_schola(cv):
    # a guild's meeting hall: red-plastered walls, a pillared porch under a pediment, a bronze plaque, couches inside
    S(cv, rect(0.14, 0.34, 0.86, 0.86), vgrad('#c05040', '#8a3428', 0.34, 0.86), bv=0.008, gl=0.15, sh=0.4)
    S(cv, poly([(0.10, 0.36), (0.50, 0.18), (0.90, 0.36)]), vgrad('#c8603a', '#8a3a24', 0.18, 0.36), bv=0.01, sh=0.3)
    S(cv, poly([(0.18, 0.44), (0.50, 0.29), (0.82, 0.44)]), vgrad('#ffffff', '#cfc6b4', 0.29, 0.44), bv=0.01, gl=0.3, sh=0.35)   # pediment
    D(cv, poly([(0.26, 0.425), (0.50, 0.32), (0.74, 0.425)]), '#e4dccb')
    S(cv, rect(0.17, 0.44, 0.83, 0.48), '#f2ede2', bv=0.006, sh=0.3)
    door = union(rect(0.41, 0.56, 0.59, 0.84), ell(0.5, 0.56, 0.09, 0.04))
    D(cv, door, '#2a1a12', depth=-1)
    S(cv, rrect(0.42, 0.72, 0.58, 0.79, 0.015), '#a8281e', bv=0.008, gl=0.3, sh=0.2)      # a dining couch inside
    S(cv, rrect(0.42, 0.68, 0.47, 0.75, 0.01), '#a8281e', bv=0.006, sh=0.2)
    S(cv, rect(0.42, 0.50, 0.58, 0.545), vgrad('#e8c060', '#8a6020', 0.50, 0.545), bv=0.006, gl=0.9, sh=0.3)   # bronze plaque
    cv.over('#6a4a1a', lines([((0.44, 0.515), (0.56, 0.515)), ((0.44, 0.53), (0.54, 0.53))], mw(0.005, 0.002)) * 0.6)
    for x in (0.22, 0.34, 0.66, 0.78):
        column(cv, x, 0.50, 0.86, 0.045)
    S(cv, rect(0.12, 0.86, 0.88, 0.90), '#e8e0d0', bv=0.006, sh=0.35)


@building('medieval', 'harbour')
def hz_state_arsenal(cv):
    brick = '#b8583a'
    for i in range(4):                                                    # a ship's ribs on the slip behind the wall
        x = 0.30 + i * 0.07
        S(cv, arc(x, 0.42, 0.05, 0.14, 0, 180, mw(0.016, 0.006)), '#8a6034', bv=0.004, sh=0.2)
    S(cv, poly([(0.22, 0.36), (0.58, 0.36), (0.52, 0.44), (0.26, 0.44)]), '#7a5030', bv=0.008, sh=0.3)
    thin(cv, line([(0.24, 0.30), (0.56, 0.30)], mw(0.012, 0.005)), '#6a4424')
    crane(cv, 0.12, 0.50, 0.40, col='#6a4a2a')
    wall = union(rect(0.0, 0.46, 1.0, 0.80), *[rect(x, 0.42, x + 0.035, 0.47) for x in np.arange(0.0, 1.0, 0.07)])
    S(cv, wall, vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.42, 0.80), bv=0.008, gl=0.15, sh=0.35)
    cv.over(darken(brick, 0.35), lines([((0.0, y), (1.0, y)) for y in np.arange(0.50, 0.80, 0.03)], mw(0.004, 0.0018)) * wall * 0.35)
    for x in (0.64, 0.90):                                                 # the twin towers of the water gate
        S(cv, union(rect(x - 0.07, 0.18, x + 0.07, 0.84), *[rect(x - 0.075 + k * 0.05, 0.14, x - 0.075 + k * 0.05 + 0.03, 0.19) for k in range(3)]),
          vgrad(lighten(brick, 0.1), darken(brick, 0.22), 0.14, 0.84), bv=0.01, gl=0.15, sh=0.4)
        D(cv, union(rect(x - 0.012, 0.30, x + 0.012, 0.40), ell(x, 0.30, 0.012)), '#2a1a12', depth=-1)
    gate = union(rect(0.71, 0.52, 0.83, 0.84), ell(0.77, 0.52, 0.06, 0.05))
    D(cv, gate, '#22323e', depth=-1)
    S(cv, rect(0.70, 0.44, 0.84, 0.48), '#e8dcc8', bv=0.006, sh=0.2)
    S(cv, union(rect(0.20, 0.56, 0.34, 0.80), ell(0.27, 0.56, 0.07, 0.06)), '#e8dcc8', bv=0.008, sh=0.3)     # the land gate, white stone
    D(cv, union(rect(0.23, 0.60, 0.31, 0.80), ell(0.27, 0.60, 0.04, 0.035)), '#3a2618', depth=-1)


@building('medieval', 'country', tod='dusk')
def hz_weavers_cottages(cv):
    grit, slate = '#9a948a', '#4a505a'
    for i, x in enumerate((0.20, 0.50, 0.80)):
        b = house(cv, x, 0.86, 0.30, 0.40, wall=mix(grit, '#b8ac98', 0.2 * i), roof='gable', roofc=slate, rh=0.12, courses='stone', windows='none',
                  door=False, eaves=0.0)
        m = lit_windows(cv, [x - 0.105 + 0.042 * k for k in range(6)], [0.575], 0.032, 0.07, col='#ffcc66')    # the long weaver's window
        D(cv, rect(x - 0.13, 0.62, x + 0.13, 0.63), '#d8d0c0')
        D(cv, rect(x - 0.13, 0.52, x + 0.13, 0.535), '#d8d0c0')
        chimney(cv, x + 0.10, b['roof_top'] + 0.08, 0.08, 0.03, col=grit, smoke=(i == 1))
        D(cv, rect(x - 0.10, 0.70, x - 0.04, 0.86), '#3a2a1e', depth=-1)
        D(cv, rect(x + 0.02, 0.70, x + 0.10, 0.78), '#2a2a36', depth=-1)
    cv.over('#3a2414', lines([((0.47 + 0.012 * k, 0.55), (0.47 + 0.012 * k, 0.60)) for k in range(6)], mw(0.006, 0.0025)) * 0.8)   # a loom in the light


@building('renaissance', 'country', tod='day')
def hz_mill_village(cv):
    grit, slate = '#a8a294', '#5a6878'
    b = house(cv, 0.72, 0.56, 0.36, 0.22, wall='#9a9284', roof='hip', roofc=slate, rh=0.06, windows='rows', storeys=2, door=False)   # the mill
    chimney(cv, 0.86, 0.34, 0.22, 0.05, col='#8a8478', smoke=True)
    for i in range(4):                                                  # the terrace: one long row of three-storey houses
        x = 0.16 + i * 0.21
        house(cv, x, 0.88, 0.22, 0.42, wall=grit if i % 2 else lighten(grit, 0.05), roof='gable', roofc=slate, rh=0.08, courses='stone',
              windows='rows', storeys=3, eaves=0.0)
        chimney(cv, x + 0.08, 0.44, 0.05, 0.025, col='#8a8478', smoke=False)
    cv.over('#5a8a3a', band(0.88, 1.02))


@building('industrial', 'interior')
def hz_time_study_office(cv):
    S(cv, rect(0.0, 0.66, 1.0, 0.74), vgrad('#7a5030', '#4a2e1a', 0.66, 0.74), bv=0.008, gl=0.3, sh=0.4)    # the desk
    S(cv, rect(0.02, 0.74, 0.98, 0.96), '#3a2414', bv=0.008, sh=0.3)
    S(cv, rrect(0.06, 0.50, 0.34, 0.68, 0.02), vgrad('#3a3a40', '#1a1a1e', 0.50, 0.68), bv=0.012, gl=0.5, sh=0.4)   # adding machine
    for r in range(3):
        D(cv, ells([(0.10 + 0.045 * c, 0.53 + 0.04 * r, 0.014, 0.014) for c in range(5)]), '#e8e4d8', gl=0.6)
    thin(cv, line([(0.34, 0.54), (0.42, 0.46)], mw(0.014, 0.006)), '#c8ccd4', sh=0.2)
    S(cv, ell(0.43, 0.45, 0.02), '#2a2a2a', bv=0.004, sh=0.1)
    S(cv, poly([(0.38, 0.70), (0.66, 0.70), (0.70, 0.62), (0.42, 0.62)]), '#8a6034', bv=0.006, sh=0.3)         # clipboard
    S(cv, poly([(0.40, 0.695), (0.64, 0.695), (0.675, 0.625), (0.435, 0.625)]), '#f4f2ea', bv=0.004, sh=0)
    cv.over('#5a7aa8', lines([((0.41 + 0.01 * k, 0.685 - 0.012 * k), (0.63 + 0.01 * k, 0.685 - 0.012 * k)) for k in range(5)], mw(0.004, 0.0018)) * 0.8)
    S(cv, rect(0.50, 0.605, 0.56, 0.625), '#c8ccd4', bv=0.003, gl=0.7, sh=0.1)
    # the green-shaded lamp
    S(cv, rect(0.80, 0.40, 0.82, 0.66), BRASS, bv=0.004, gl=0.8, sh=0.3)
    S(cv, ell(0.81, 0.66, 0.08, 0.02), BRASS, bv=0.006, gl=0.8, sh=0.3)
    shade = union(ell(0.74, 0.40, 0.16, 0.07) * band(-9, 0.40), rect(0.58, 0.395, 0.90, 0.41))
    S(cv, shade, vgrad('#4ab86a', '#1a5a2a', 0.33, 0.41), bv=0.016, gl=0.8, sh=0.35)
    cv.add('#fff0b0', blur(poly([(0.60, 0.41), (0.88, 0.41), (0.98, 0.68), (0.42, 0.68)]), 0.02) * 0.25)
    stopwatch(cv, 0.22, 0.30, 0.14)


@building('atomic', 'interior')
def hz_safety_inspectorate(cv):
    # a clipboard checklist with ticks, a yellow hard hat and goggles resting on it
    S(cv, rot(rrect(0.16, 0.18, 0.76, 0.92, 0.02), -8, 0.46, 0.55), '#8a6034', bv=0.012, gl=0.3, sh=0.45)
    S(cv, rot(rect(0.19, 0.25, 0.73, 0.89), -8, 0.46, 0.55), '#f6f4ec', bv=0.004, gl=0.2, sh=0.1, ol=0.3)
    S(cv, rot(rrect(0.36, 0.16, 0.56, 0.24, 0.015), -8, 0.46, 0.55), '#c8ccd4', bv=0.006, gl=0.8, sh=0.3)
    for k in range(5):
        y = 0.52 + 0.075 * k
        box = rot(rect(0.24, y - 0.025, 0.29, y + 0.025), -8, 0.46, 0.55)
        D(cv, box, '#ffffff', ol=0.6)
        cv.over('#7a7a80', rot(line([(0.33, y), (0.66, y)], mw(0.008, 0.003)), -8, 0.46, 0.55) * 0.7)
        if k != 3:
            cv.over('#1a9a3a', rot(line([(0.235, y - 0.005), (0.26, y + 0.02), (0.31, y - 0.04)], mw(0.016, 0.006)), -8, 0.46, 0.55))
    hat = union(ell(0.56, 0.40, 0.22, 0.17) * band(-9, 0.40), ell(0.56, 0.40, 0.30, 0.05))
    S(cv, hat, vgrad('#ffe060', '#c89a10', 0.22, 0.45), bv=0.03, gl=0.8, sh=0.5)
    D(cv, union(rect(0.545, 0.23, 0.575, 0.39), arc(0.56, 0.40, 0.16, 0.12, 200, 340, mw(0.012, 0.005))), '#f4d040', gl=0.6)
    for x in (0.66, 0.82):                                                       # goggles on the corner
        S(cv, ell(x, 0.80, 0.075, 0.06), '#3a4048', bv=0.012, gl=0.6, sh=0.4)
        D(cv, ell(x, 0.80, 0.055, 0.042), rgrad(x - 0.02, 0.78, 0.08, '#e0f4ff', '#6a9ab8'), gl=0.9)
    S(cv, rect(0.72, 0.79, 0.76, 0.81), '#3a4048', bv=0.004, sh=0.1)


@building('nanotech', 'lab')
def hz_teleoperation_deck(cv):
    w = rect(0.0, 0.0, 1.0, 0.24)                                                   # the dark window onto space, the Moon below
    cv.over('#05060e', w)
    K.stars(cv, 18, region=lambda x, y: y < 0.22)
    cv.over(vgrad('#b8b8b4', '#6a6a68', 0.14, 0.3), ell(0.5, 0.62, 0.9, 0.46) * w)
    S(cv, rect(0.0, 0.22, 1.0, 0.27), '#c8ccd4', bv=0.006, gl=0.5, sh=0.3)

    def arm(cv):
        cv.fill(vgrad('#1a2a4a', '#0a1428', 0.3, 0.62))
        for x0 in (0.08, 0.40, 0.72):
            cv.over('#7a7268', poly([(x0 - 0.04, 0.62), (x0 + 0.02, 0.48), (x0 + 0.12, 0.50), (x0 + 0.26, 0.62)]))
            cv.over('#f0b020', line([(x0 + 0.24, 0.36), (x0 + 0.18, 0.44), (x0 + 0.10, 0.50)], mw(0.016, 0.006)))
            cv.add('#ffe8a0', star(x0 + 0.10, 0.50, 0.03, 6, 0.3))
    for i, (x0, x1) in enumerate(((0.04, 0.32), (0.36, 0.64), (0.68, 0.96))):
        screen_view(cv, x0, 0.32, x1, 0.60, arm, frame='#2a3240')
    S(cv, rect(0.0, 0.62, 1.0, 0.70), '#d8dce4', bv=0.008, gl=0.5, sh=0.4)       # the console edge
    cv.add('#7ac8ff', lines([((x, 0.655), (x + 0.04, 0.655)) for x in np.arange(0.06, 0.94, 0.08)], mw(0.008, 0.003)) * 0.7)
    busts(cv, [0.18, 0.50, 0.82], 0.70, 0.13, ['#2a4a7a', '#e8e4d8', '#2a4a7a'], hats=('hair', 'bun', 'hair'))   # operators
    for x in (0.18, 0.50, 0.82):                                                 # three operator seats, backs to us
        S(cv, union(rrect(x - 0.11, 0.70, x + 0.11, 0.88, 0.03), rect(x - 0.025, 0.88, x + 0.025, 0.95)), vgrad('#3a4458', '#1a2030', 0.70, 0.95), bv=0.02, gl=0.5, sh=0.4)
        D(cv, rrect(x - 0.08, 0.73, x + 0.08, 0.85, 0.02), '#4a5a78', gl=0.4)


@building('nanotech', 'interior', ground=0.9)
def hz_supervisory_control_room(cv):
    cv.fill(vgrad('#16203a', '#0a1020', 0.0, 1.0))
    S(cv, rrect(0.06, 0.06, 0.94, 0.62, 0.02), '#0e1830', bv=0.01, gl=0.2, sh=0.3)
    K.planet(cv, 0.5, 0.34, 0.25, 'moon')                                          # the wall map: the Moon with its robots
    pts = [(0.38, 0.24), (0.44, 0.30), (0.58, 0.22), (0.62, 0.36), (0.48, 0.44), (0.36, 0.40), (0.54, 0.50), (0.66, 0.28)]
    cv.over('#ffb040', lines([pts[0:3], pts[3:6], [pts[2], pts[7]], [pts[4], pts[6]]], mw(0.006, 0.0025)) * 0.6)
    for x, y in pts:
        glowdot(cv, x, y, 0.014, '#ffb040', 0.9)
    S(cv, rect(0.0, 0.70, 1.0, 0.78), '#2a3450', bv=0.008, gl=0.4, sh=0.4)          # the desk
    for x in (0.30, 0.70):
        S(cv, rrect(x - 0.08, 0.62, x + 0.08, 0.70, 0.01), '#1a2236', bv=0.006, sh=0.3)
        D(cv, rect(x - 0.065, 0.635, x + 0.065, 0.69), '#e09a30', gl=0.5)
        cv.glow(rect(x - 0.065, 0.635, x + 0.065, 0.69), '#ffb040', 0.03, 0.4)
    busts(cv, [0.24, 0.76], 0.86, 0.18, ['#3a4a6a', '#e8e4d8'], hats=('hair', 'bun'))


# ===================================================================================== wonders
def _ostia_merchants(cv):
    for x, c, d in ((-0.16, '#c8b48a', 1), (-0.08, '#8a3a2a', -1), (1.08, '#5a6a3a', 1), (1.17, '#e8dcc0', -1)):
        figure(cv, x, 0.96, 0.24, d=d, pose='offer' if d < 0 else 'stand', coat=c, legs=SKINS[2], skin=SKINS[1 + (int(x * 10) % 3)])


@wonder('classical', 'town', people='none', splash=_ostia_merchants, tod='noon')
def hz_piazzale_corporazioni(cv):
    brick = '#b8583a'
    if ICON:
        top, base, xs = 0.12, 0.40, np.arange(0.06, 0.98, 0.15)
    else:
        top, base, xs = 0.30, 0.58, np.arange(L0, L1, 0.15)
        S(cv, union(ell(0.5, 0.30, 0.9, 0.14) * band(-9, 0.30), rect(-0.4, 0.29, 1.4, 0.32)), '#a8583a', bv=0.01, sh=0.3)   # theatre's back
        cv.over(darken(brick, 0.3), lines([((x, 0.18), (x, 0.31)) for x in np.arange(-0.3, 1.3, 0.08)], mw(0.006, 0.003)) * 0.4)
    S(cv, rect(lx(0.0), top + 0.04, rx_(0.0), base), vgrad(lighten(brick, 0.1), darken(brick, 0.25), top, base), bv=0.008, gl=0.1, sh=0.3)
    S(cv, rect(lx(0.0), top, rx_(0.0), top + 0.04), '#d8c8a8', bv=0.006, sh=0.3)
    for x in xs:                                            # the double portico: brick columns, little offices behind
        D(cv, rect(x + 0.03, top + 0.10, x + 0.12, base), '#3a2418', depth=-1)
        S(cv, rect(x - 0.016, top + 0.04, x + 0.016, base), vgrad('#e0d0b0', '#a8987a', top, base), bv=0.006, gl=0.2, sh=0.3)
    if not ICON:                                            # the temple in the middle of the square
        S(cv, rect(0.30, 0.34, 0.70, 0.62), '#f2ede0', bv=0.008, sh=0.4)
        S(cv, poly([(0.28, 0.35), (0.5, 0.24), (0.72, 0.35)]), '#f2ede0', bv=0.008, sh=0.35)
        for x in np.arange(0.33, 0.70, 0.062):
            column(cv, x, 0.38, 0.62, 0.024)
        S(cv, rect(0.26, 0.62, 0.74, 0.66), '#e4dccb', bv=0.006, sh=0.35)
    # the black-and-white mosaic: a merchant ship between two dolphins
    y0 = 0.44 if ICON else 0.70
    mz = rect(lx(0.0), y0, rx_(0.0), 1.02) if not ICON else rect(0.06, y0, 0.94, 0.94)
    cv.over(vgrad('#f2ece0', '#d8d0c0', y0, 1.0), mz)
    if ICON:
        cv.over('#1a1a1a', sub(rect(0.07, y0 + 0.01, 0.93, 0.93), rect(0.09, y0 + 0.03, 0.91, 0.91)))
    cx, wl, s = 0.5, (0.80 if ICON else 0.86), (0.36 if ICON else 0.20)
    blk = union(poly([(cx - s, wl - s * 0.12), (cx + s * 0.85, wl - s * 0.12), (cx + s * 1.05, wl - s * 0.35), (cx + s * 0.6, wl + s * 0.12), (cx - s * 0.8, wl + s * 0.12), (cx - s * 1.1, wl - s * 0.3)]),
                rect(cx - s * 0.03, wl - s * 1.05, cx + s * 0.03, wl - s * 0.1),
                line([(cx - s * 0.9, wl - s * 0.1), (cx - s * 0.75, wl + s * 0.35)], mw(0.016, 0.006)))
    cv.over('#141414', blk)
    sail = poly([(cx - s * 0.55, wl - s * 1.0), (cx + s * 0.55, wl - s * 1.0), (cx + s * 0.62, wl - s * 0.55), (cx + s * 0.5, wl - s * 0.32), (cx - s * 0.5, wl - s * 0.32), (cx - s * 0.62, wl - s * 0.55)])
    cv.over('#141414', sail)
    cv.over('#f2ece0', lines([((cx + k * s * 0.16, wl - s * 0.97), (cx + k * s * 0.18, wl - s * 0.36)) for k in (-2, -1, 1, 2)], mw(0.008, 0.003)) * sail)
    cv.over('#141414', lines([((cx - s * 0.62, wl - s * 1.02), (cx + s * 0.62, wl - s * 1.02)), ((cx + s * 0.85, wl - s * 0.15), (cx + s * 1.2, wl - s * 0.5))], mw(0.012, 0.005)))
    for k in (-1, 1):                                       # the dolphins
        dx = cx + k * s * 1.2
        dm = union(ell(dx, wl - s * 0.45, s * 0.26, s * 0.10), poly([(dx - k * s * 0.24, wl - s * 0.45), (dx - k * s * 0.40, wl - s * 0.62), (dx - k * s * 0.38, wl - s * 0.30)]),
                   poly([(dx, wl - s * 0.53), (dx - k * s * 0.08, wl - s * 0.68), (dx + k * s * 0.06, wl - s * 0.54)]),
                   poly([(dx + k * s * 0.24, wl - s * 0.47), (dx + k * s * 0.36, wl - s * 0.42), (dx + k * s * 0.24, wl - s * 0.41)]))
        cv.over('#141414', rot(dm, k * 18, dx, wl - s * 0.45))


def _lavenham_market(cv):
    # the church tower behind; a clothier inspects bolts of woad-blue cloth carried in by weavers
    S(cv, union(rect(1.12, 0.06, 1.24, 0.62), *[rect(1.12 + k * 0.035, 0.03, 1.12 + k * 0.035 + 0.02, 0.07) for k in range(4)]), vgrad('#c8c0b0', '#8a8278', 0.03, 0.62), bv=0.01, sh=0.3)
    for x in (-0.20, 1.03):
        house(cv, x, 0.82, 0.16, 0.20, wall='#e8d8a8', roof='gable', roofc='#a8583a', courses='timber', windows='rows', door=False)
    figure(cv, -0.05, 0.96, 0.26, d=1, pose='point', coat='#6a3a2a', robe='#5a2e20', hat='skull', hatc='#2a1a12')
    for x in (1.10, 1.20):
        P = figure(cv, x, 0.95, 0.24, d=-1, pose='carry', coat='#8a7a5a', legs='#4a3a2a', hat='hair')
        hx, hy = P['a1'][1]
        S(cv, union(rect(hx - 0.07, hy - 0.035, hx + 0.03, hy + 0.0), ell(hx - 0.07, hy - 0.017, 0.012, 0.018)), '#2a4a9a', bv=0.006, gl=0.3, sh=0.2)
    for i, x in enumerate((-0.16, -0.12)):
        S(cv, union(rect(x - 0.03, 0.88 - 0.035 * i, x + 0.05, 0.92 - 0.035 * i), ell(x + 0.05, 0.90 - 0.035 * i, 0.012, 0.02)), '#2a4a9a', bv=0.006, gl=0.3, sh=0.3)


@wonder('medieval', 'town', people='none', splash=_lavenham_market, tod='day')
def hz_lavenham_guildhall(cv):
    oak, lime, tile = '#4a3a30', '#f4f0e6', '#a8583a'
    # the gabled cross-wing on the left, the long range with a jettied upper floor, the porch with its corner post
    S(cv, poly([(0.06, 0.40), (0.22, 0.16), (0.38, 0.40)]), vgrad(lighten(tile, 0.1), darken(tile, 0.25), 0.16, 0.40), bv=0.01, sh=0.3)
    S(cv, poly([(0.34, 0.36), (0.40, 0.24), (0.94, 0.24), (0.98, 0.36)]), vgrad(lighten(tile, 0.1), darken(tile, 0.25), 0.24, 0.36), bv=0.01, sh=0.3)
    S(cv, rect(0.66, 0.15, 0.70, 0.25), '#9a5a3a', bv=0.004, sh=0.2)
    for (x0, x1, y0, y1) in ((0.08, 0.36, 0.38, 0.60), (0.35, 0.96, 0.35, 0.58), (0.10, 0.34, 0.60, 0.86), (0.37, 0.94, 0.58, 0.86)):
        m = rect(x0, y0, x1, y1)
        S(cv, m, lime, bv=0.006, gl=0.1, sh=0.3)
        cv.over(oak, lines([((x, y0), (x, y1)) for x in np.arange(x0 + 0.01, x1, 0.032)] + [((x0, y0 + 0.008), (x1, y0 + 0.008)), ((x0, y1 - 0.008), (x1, y1 - 0.008))], mw(0.012, 0.005)) * m)
    D(cv, poly([(0.08, 0.38), (0.22, 0.17), (0.36, 0.38)]), lime)
    cv.over(oak, lines([((0.22, 0.18), (0.22, 0.38)), ((0.15, 0.28), (0.29, 0.28))], mw(0.012, 0.005)))
    S(cv, rect(0.07, 0.59, 0.97, 0.615), oak, bv=0.004, sh=0.35)                  # the jetty bressumer
    for x0, x1, y in ((0.12, 0.32, 0.47), (0.44, 0.60, 0.44), (0.72, 0.90, 0.44)):  # oriel windows
        D(cv, rect(x0, y - 0.04, x1, y + 0.04), '#3a3a46', depth=-1)
        cv.over('#a8b0b8', lines([((x, y - 0.04), (x, y + 0.04)) for x in np.arange(x0 + 0.02, x1, 0.025)], mw(0.004, 0.002)) * 0.6)
    S(cv, rect(0.48, 0.58, 0.66, 0.86), lime, bv=0.006, sh=0.35)                  # the porch
    S(cv, poly([(0.46, 0.60), (0.57, 0.52), (0.68, 0.60)]), tile, bv=0.006, sh=0.3)
    D(cv, union(rect(0.52, 0.66, 0.62, 0.86), ell(0.57, 0.66, 0.05, 0.03)), '#2a1e16', depth=-1)
    S(cv, rect(0.455, 0.58, 0.485, 0.86), '#5a463a', bv=0.006, gl=0.3, sh=0.3)    # the carved corner post
    cv.over('#2a1e16', lines([((0.46, y), (0.48, y + 0.02)) for y in np.arange(0.62, 0.84, 0.04)], mw(0.006, 0.0025)) * 0.7)
    cv.over('#8a7a5a', band(0.86, 1.02) * 0.6)


def _cromford_walk(cv):
    st = '#9a9284'                                                                        # North Street: a terrace of three-storey cottages, the frame shops lit under the roof
    tr = rect(L0, 0.600, -0.012, 0.850)
    S(cv, tr, vgrad(lighten(st, 0.06), darken(st, 0.25), 0.60, 0.85), bv=0.006, gl=0.1, sh=0.4)
    cv.over(darken(st, 0.35), lines([((L0, y), (0, y)) for y in np.arange(0.615, 0.85, 0.016)], 0.0016) * tr * 0.45)
    S(cv, poly([(L0, 0.604), (L0, 0.548), (-0.026, 0.548), (0.004, 0.604)]), '#48505a', bv=0.006, gl=0.15, sh=0.35)
    for x in np.arange(-0.215, 0.0, 0.092):
        S(cv, rect(x + 0.030, 0.500, x + 0.058, 0.556), darken(st, 0.1), bv=0.004, gl=0.1, sh=0.25)      # chimney stacks
        K.puff(cv, x + 0.046, 0.486, 0.020, n=4, col='#b8a8b4', drift=(0.012, -0.016), a=0.5)
        lt = union(rect(x - 0.004, 0.626, x + 0.050, 0.654), rect(x + 0.030, 0.690, x + 0.056, 0.728))
        cv.glow(lt, '#ffb858', 0.010, 0.55)
        D(cv, lt, '#ffd888')
        cv.over('#4a3a2a', lines([((x + o, 0.626), (x + o, 0.654)) for o in (0.010, 0.023, 0.036)] + [((x + 0.043, 0.690), (x + 0.043, 0.728))], 0.0022) * 0.85)
        D(cv, rect(x + 0.030, 0.760, x + 0.056, 0.800), '#3c4048', depth=-1)
        D(cv, rect(x - 0.012, 0.762, x + 0.014, 0.846), '#4a3024', depth=-1)
        S(cv, rect(x - 0.017, 0.752, x + 0.019, 0.762), lighten(st, 0.12), bv=0.003, sh=0.2)
    for i, x in enumerate((-0.205, -0.125, -0.055, 1.06, 1.14)):
        child = i in (1, 3)
        figure(cv, x, 0.97 - (0.0 if x < 0.5 else 0.01), 0.15 if child else 0.22, d=1 if x < 0.5 else -1, pose='walk',
               coat='#6a4a5a' if not child else '#7a6a4a', robe='#4a3a4a' if not child else None, legs='#3a3430', hat='bonnet' if not child else 'hair')


@wonder('renaissance', 'country', people='none', splash=_cromford_walk, tod='dusk', ground='#4a6a3a')
def hz_cromford_mill(cv):
    grit = '#a49c8c'
    for (pts, q) in (([(lx(-0.02), 0.355), (0.02, 0.405), (0.20, 0.48), (0.42, 0.62)], 2), ([(rx_(-0.02), 0.265), (1.02, 0.315), (0.90, 0.395), (0.70, 0.60)], 6)):          # the wooded sides of the dale
        m = poly(KS.crest(pts, q, rough=0.13) + [(pts[-1][0], 0.86), (pts[0][0], 0.86)])
        KS.woods(cv, m, '#4a6a3e', mw(0.042, 0.026), q, grow=1.3, y0=0.4, other='#6a6a3a', share=0.25, light=-0.10)
        KS.rock_face(cv, m, q, a=0.7, ribs=0.9)
        cv.over('#6a3a5a', m * np.clip(1 - (YN - 0.30) / 0.35, 0, 1) * 0.28)                          # evening haze
    crag = poly(KS.crest([(0.955, 0.600), (0.965, 0.440), (1.005, 0.372), (1.085, 0.352), (1.150, 0.400), (1.200, 0.470), (1.225, 0.600)], 4, rough=0.16))
    if not ICON:
        KS.rock_wall(cv, crag * KS.step(0.60, 0.52, YN + 0.05 * noise(cv.rng, 22, 2)), '#b0a498', 4, size=0.055, tall=1.7, strata=0.5, turf='#5a6a3a')      # a limestone crag above the river
        KS.rock_face(cv, crag, 4, a=0.6)
    m = rect(0.18, 0.16, 0.74, 0.84)                                                  # five plain storeys
    S(cv, m, vgrad(lighten(grit, 0.06), darken(grit, 0.25), 0.16, 0.84), bv=0.008, gl=0.1, sh=0.45)
    S(cv, poly([(0.16, 0.17), (0.24, 0.10), (0.68, 0.10), (0.76, 0.17)]), '#4a5058', bv=0.008, sh=0.3)
    S(cv, rect(0.42, 0.04, 0.46, 0.12), '#8a8478', bv=0.004, sh=0.2)
    xs = [0.23 + 0.0505 * k for k in range(10)]
    lit_windows(cv, xs, [0.22 + 0.13 * r for r in range(5)], 0.028, 0.06, col='#ffc860')
    cv.over(darken(grit, 0.3), lines([((0.18, y), (0.74, y)) for y in np.arange(0.285, 0.84, 0.13)], mw(0.004, 0.0018)) * 0.5)
    cx, cy, r = 0.86, 0.70, 0.13                                                       # the great wheel
    S(cv, rect(0.74, 0.56, 0.82, 0.86), '#7a7468', bv=0.006, sh=0.3)
    wheel(cv, cx, cy, r, col='#4a3a2a', spokes=10)
    for a in np.arange(0, 360, 24):
        S(cv, rot(rect(cx + r * 0.85, cy - 0.012, cx + r * 1.15, cy + 0.012), -a, cx, cy), '#3a2a1e', bv=0.004, sh=0.1)
    for x in (0.765, 0.842):                                                           # the launder brings the water to the top of the wheel
        S(cv, rect(x - 0.007, 0.545, x + 0.007, 0.60), '#4a3422', bv=0.003, sh=0.2)
    S(cv, rect(0.735, 0.520, 0.880, 0.550), '#6e4e30', bv=0.005, gl=0.2, sh=0.35)
    cv.over('#a8d0e8', rect(0.742, 0.520, 0.880, 0.527) * 0.9)
    w_ = KP.tube([(0.872, 0.526), (0.918, 0.540), (0.958, 0.588), (0.984, 0.660), (0.990, 0.760), (0.985, 0.850)], [0.014, 0.024, 0.030, 0.034, 0.038, 0.046])
    n_ = noise(cv.rng, 60, 1)
    cv.over(vgrad('#eef7ff', '#9cc4de', 0.52, 0.86), w_ * np.clip(0.55 + 0.7 * n_, 0, 1) * 0.90)
    cv.over('#f4faff', blur(ell(0.965, 0.856, 0.060, 0.014), 0.006) * 0.85)
    cv.over(vgrad('#6a8ab0', '#2a4a6a', 0.84, 0.94), poly([(lx(-0.02), 0.86), (rx_(-0.02), 0.84), (rx_(-0.02), 0.92), (lx(-0.02), 0.94)]) * 0.9)   # the stream
    cv.over('#3a5a2a', poly([(lx(-0.02), 0.94), (rx_(-0.02), 0.92), (rx_(-0.02), 1.02), (lx(-0.02), 1.02)]))      # the near bank and its path
    cv.over('#8a7a5a', poly([(lx(-0.02), 0.97), (rx_(-0.02), 0.955), (rx_(-0.02), 0.975), (lx(-0.02), 0.99)]) * 0.8)
    cv.add('#ffc860', lines([((x, 0.87), (x + 0.012, 0.91)) for x in xs[::2]], mw(0.01, 0.004)) * 0.35)


def _rappard_steps(cv):
    for x in (-0.12, 1.12):
        K.tree(cv, x, 0.84, 0.30, kind='round', leaf='#3a6a2a')
    for i, (x, y) in enumerate(((0.36, 0.835), (0.41, 0.815), (0.60, 0.815), (0.65, 0.835))):   # delegates climbing the front steps
        figure(cv, x, y, 0.12, d=1 if x < 0.5 else -1, pose='walk' if i % 2 else 'stand', coat='#24242a', legs='#24242a', hat='bowler')


@wonder('atomic', 'mountain', people='none', splash=_rappard_steps, tod='day', horizon=0.56, ground='#5a8a3a')
def hz_international_labour_office(cv):
    stone, slate = '#e8e0cc', '#5a6068'
    cv.over(vgrad('#6aa8d8', '#2a6aa0', 0.56, 0.64), band(0.56, 0.64))                # the far lake beyond, then the shore
    for x in (0.08, 0.92):
        K.tree(cv, x, 0.80, 0.30, kind='round', leaf='#3a6a2a')
    S(cv, poly([(0.08, 0.44), (0.20, 0.30), (0.80, 0.30), (0.92, 0.44)]), vgrad('#7a828c', '#3a4048', 0.30, 0.44), bv=0.01, gl=0.3, sh=0.35)   # the steep hipped roof
    cv.over('#e8ecf0', ells([(x, 0.37, 0.012, 0.018) for x in np.arange(0.24, 0.78, 0.075)]))                                               # dormers
    S(cv, rect(0.10, 0.44, 0.90, 0.78), vgrad(lighten(stone, 0.06), darken(stone, 0.18), 0.44, 0.78), bv=0.008, gl=0.15, sh=0.45)
    S(cv, rect(0.40, 0.42, 0.60, 0.78), lighten(stone, 0.08), bv=0.008, sh=0.3)
    win = union(*[rect(x - 0.012, y - 0.03, x + 0.012, y + 0.03) for x in np.arange(0.14, 0.88, 0.045) for y in (0.51, 0.62) if not 0.40 < x < 0.60])
    D(cv, win, '#3a4a5a', depth=-1)
    D(cv, union(*[union(rect(x - 0.022, 0.55, x + 0.022, 0.76), ell(x, 0.55, 0.022)) for x in (0.45, 0.50, 0.55)]), '#3a4a5a', depth=-1)
    S(cv, poly([(0.36, 0.78), (0.64, 0.78), (0.68, 0.84), (0.32, 0.84)]), '#d8d0bc', bv=0.006, sh=0.3)         # front steps
    cv.over(vgrad('#5a9ad0', '#1e5a8a', 0.86, 1.0), band(0.86, 1.02))                 # Lake Geneva in front, the house reflected
    cv.over(stone, rect(0.12, 0.87, 0.88, 0.94) * 0.18)


@wonder('industrial', 'city', national=True, people='none', tod='day')
def hz_capstone_guild(cv):
    if not ICON:
        # the splash: inside the institute's workshop, rows of trainees striking chisels in one rhythm
        cv.fill(vgrad('#c8c4bc', '#9a968e', 0.0, 0.70))
        for x in np.arange(L0 + 0.04, L1, 0.22):
            m = rect(x, 0.06, x + 0.16, 0.48)
            cv.over(vgrad('#f4f8fc', '#c8d8e8', 0.06, 0.48), m)
            cv.over('#4a4e56', lines([((x + 0.04 * k, 0.06), (x + 0.04 * k, 0.48)) for k in range(5)] + [((x, y), (x + 0.16, y)) for y in np.arange(0.06, 0.49, 0.07)], mw(0.006, 0.003)) * m)
        cv.add('#ffffff', blur(band(0.06, 0.48), 0.04) * 0.08)
        S(cv, rect(0.56, 0.10, 0.84, 0.18), '#b8282a', bv=0.004, gl=0.1, sh=0.25)            # a plain red banner
        cv.over(vgrad('#8a8478', '#5a554e', 0.70, 1.0), band(0.70, 1.02))
        for row, (y, s) in enumerate(((0.74, 0.16), (0.84, 0.20), (0.97, 0.25))):
            S(cv, rect(L0, y - s * 0.38, L1, y - s * 0.30), '#6a4a2a', bv=0.006, sh=0.35)
            for k, x in enumerate(np.arange(L0 + 0.06 + 0.04 * row, L1 - 0.02, s * 0.85)):
                if row == 2 and 0.36 < x < 0.64:
                    continue
                P = figure(cv, x, y, s, d=1, pose='strike', coat='#2a4a8a', legs='#2a4a8a', hat='cap', hatc='#3a3a40')
                hx, hy = P['a1'][1]
                S(cv, union(line([(hx, hy), (hx + s * 0.02, hy + s * 0.16)], mw(0.01, 0.004)), rect(hx - s * 0.04, hy - s * 0.02, hx + s * 0.05, hy + s * 0.02)), '#5a5e66', bv=0.003, sh=0.1)
        figure(cv, 0.44, 0.97, 0.27, d=1, pose='point', coat='#3a3a3a', legs='#2a2a2a', hat='cap', hatc='#2a2a2a')        # the instructor
        S(cv, union(rect(0.52, 0.80, 0.62, 0.88), ell(0.57, 0.80, 0.05, 0.015)), '#c8ccd4', bv=0.006, gl=0.7, sh=0.3)     # the recording drum
        S(cv, rect(0.53, 0.88, 0.61, 0.97), '#3a3a40', bv=0.004, sh=0.3)
        cv.over('#2a2a2a', lines([((0.53, y), (0.61, y)) for y in (0.82, 0.84, 0.86)], mw(0.004, 0.002)) * 0.7)
        return
    # the icon: a plain constructivist block, big window grids, a stair tower, the hammer-and-chisel emblem on its face
    S(cv, rect(0.08, 0.36, 0.62, 0.88), vgrad('#d0ccc4', '#8a8680', 0.36, 0.88), bv=0.008, gl=0.15, sh=0.45)
    S(cv, rect(0.62, 0.20, 0.82, 0.88), vgrad('#c4c0b8', '#7a7670', 0.20, 0.88), bv=0.008, gl=0.15, sh=0.45)
    S(cv, rect(0.82, 0.52, 0.94, 0.88), '#a8a49c', bv=0.006, sh=0.4)
    for (x0, y0, x1, y1) in ((0.12, 0.42, 0.58, 0.56), (0.12, 0.62, 0.58, 0.76), (0.66, 0.50, 0.78, 0.84)):
        m = rect(x0, y0, x1, y1)
        cv.over(vgrad('#9ab8d0', '#3a4a5a', y0, y1), m)
        cv.over('#1a1a1a', lines([((x, y0), (x, y1)) for x in np.arange(x0, x1 + 0.001, 0.038)] + [((x0, y), (x1, y)) for y in np.arange(y0, y1 + 0.001, 0.035)], mw(0.006, 0.0025)) * m)
    S(cv, rect(0.08, 0.80, 0.62, 0.88), '#1a1a1a', bv=0.004, sh=0.3)
    S(cv, rect(0.04, 0.33, 0.66, 0.37), '#b8282a', bv=0.004, sh=0.3)
    S(cv, ell(0.72, 0.31, 0.09), '#b8282a', bv=0.012, gl=0.4, sh=0.35)
    hammer_chisel(cv, 0.72, 0.31, 0.15, col='#1a1a1a')
    D(cv, rect(0.30, 0.82, 0.40, 0.88), '#5a5a5a')


@unit('town', 'classical')
def hz_fabri(cv):
    # two Roman builders: a beam on one man's shoulder; adze and set square in the other's hands
    S(cv, rect(0.64, 0.50, 0.96, 0.92), '#c8c0ac', bv=0.008, sh=0.3)                  # a half-built wall
    cv.over('#8a8270', lines([((0.64, y), (0.96, y)) for y in np.arange(0.56, 0.92, 0.06)] +
                             [((x + (0.04 if int((y - 0.5) / 0.06) % 2 else 0), y), (x + (0.04 if int((y - 0.5) / 0.06) % 2 else 0), y + 0.06)) for y in np.arange(0.50, 0.92, 0.06) for x in np.arange(0.64, 0.96, 0.08)],
                            mw(0.006, 0.0025)) * 0.6)
    P = person(cv, 0.30, 0.92, 0.66, d=1, pose='shoulder', coat='#8a5a34', legs=SKINS[2], skin=SKINS[2], head='hair', belt='#4a2a14')
    hx, hy = P['a1'][1]
    S(cv, rot(rect(0.02, hy - 0.035, 0.62, hy + 0.02), -6, 0.32, hy), vgrad('#c8965a', '#7a5030', hy - 0.04, hy + 0.02), bv=0.008, gl=0.3, sh=0.4)   # the beam
    cv.shape(ell(hx, hy, 0.66 * 0.068 * 0.62), SKINS[2], bevel=0.66 * 0.02, shadow=0.1, outline=0.5, ow=0.005)
    P2 = person(cv, 0.66, 0.94, 0.54, d=-1, pose='hold', coat='#a87a4a', legs=SKINS[1], head='hair', belt='#4a2a14')
    hx, hy = P2['a1'][1]
    thin(cv, line([(hx + 0.03, hy + 0.12), (hx - 0.01, hy - 0.08)], mw(0.016, 0.006)), '#7a5a34', sh=0.3)          # adze
    S(cv, poly([(hx - 0.02, hy - 0.10), (hx - 0.09, hy - 0.06), (hx - 0.10, hy - 0.03), (hx - 0.01, hy - 0.06)]), '#a8aeb6', bv=0.004, gl=0.7, sh=0.2)
    hx2, hy2 = P2['a2'][1]
    S(cv, union(rect(hx2 - 0.005, hy2 - 0.10, hx2 + 0.012, hy2 + 0.02), rect(hx2 - 0.005, hy2 + 0.005, hx2 + 0.11, hy2 + 0.022)), '#c8a060', bv=0.004, gl=0.4, sh=0.3)   # set square


@unit('moon', 'nanotech')
def hz_telerobotic_rover(cv):
    # a Lunokhod-like rover: tub-shaped body on eight wire wheels, the round lid of solar cells raised, camera eyes in front
    cx, base = 0.50, 0.86
    for x in (0.24, 0.40, 0.60, 0.76):
        wheel(cv, x, base - 0.07, 0.07, col='#9aa2ac', spokes=8, tyre='#6a7078')
    tub = poly([(0.16, 0.56), (0.84, 0.56), (0.78, 0.76), (0.22, 0.76)])
    S(cv, tub, vgrad('#e8ecf0', '#8a929c', 0.56, 0.76), bv=0.02, gl=0.8, sh=0.4)
    D(cv, rect(0.20, 0.70, 0.80, 0.72), '#d8a84a', gl=0.8)
    lid = rot(ell(0.42, 0.40, 0.30, 0.06), 28, 0.20, 0.56)
    S(cv, lid, '#1a3a8a', bv=0.01, gl=0.8, sh=0.35)
    cv.over('#7ab0ff', rot(lines([((0.16 + 0.06 * k, 0.37), (0.16 + 0.06 * k, 0.43)) for k in range(10)], mw(0.004, 0.0018)), 28, 0.20, 0.56) * lid * 0.6)
    thin(cv, line([(0.18, 0.56), (0.20, 0.52)], mw(0.014, 0.005)), '#c8ccd2')
    S(cv, ell(0.5, 0.56, 0.34, 0.035), '#c8ccd2', bv=0.008, gl=0.7, sh=0.2)
    for y in (0.62, 0.68):                                                          # the two camera eyes
        S(cv, ell(0.80, y, 0.03, 0.022), '#2a2e36', bv=0.006, gl=0.8, sh=0.2)
        cv.add('#7ac8ff', ell(0.792, y - 0.006, 0.008) * 0.8)
    thin(cv, line([(0.70, 0.56), (0.74, 0.34)], mw(0.01, 0.004)), '#c8ccd2')
    S(cv, ell(0.74, 0.33, 0.016), '#c8ccd2', bv=0.004, gl=0.7, sh=0.1)
    thin(cv, line([(0.56, 0.56), (0.60, 0.44)], mw(0.008, 0.003)), '#c8ccd2')
    cv.mul(blur(ell(cx + 0.04, base + 0.01, 0.36, 0.03), 0.01), 0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rg')
