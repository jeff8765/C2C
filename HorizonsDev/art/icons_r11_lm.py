"""Round 11 "Grandeur" - thread LM "the Mirror" (gymnasia, barbers and tooth-drawers, physical culture, plastic
surgery, fitness in microgravity): 8 buildings, 3 World Wonders, 1 capstone National Wonder (icon + splash).
Painter r11-art-b6, 2026-11-28.  Requests: staging/LM/art_LM.tsv (tech icons are another painter's), facts:
staging/LM/notes_LM.md.  Wat Pho is drawn as architecture and its famous statue; the splash shows the courtyards
and the massage school, no rite and no persons at worship.  No red cross anywhere (medical places show beds, hoists,
scanners).

    python icons_r11_lm.py [ids] [--procs 4]                        -> art/out/r11_lm/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_lm.py; Remove-Item Env:PAINT_MODE
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC             # round-8 hats and hairstyles
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def xl(pad=0.04):
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'both': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.14, 0.88), (0.18, 1.02)], a2=[(-0.10, 0.88), (-0.14, 1.02)]),
    'grapple': dict(h=(0.16, 0.80), n=(0.11, 0.70), p=(-0.02, 0.44), l1=[(0.14, 0.24), (0.16, 0.0)], l2=[(-0.08, 0.22), (-0.18, 0.0)],
                    a1=[(0.22, 0.72), (0.32, 0.76)], a2=[(0.20, 0.66), (0.30, 0.62)]),
    'push': dict(h=(0.06, 0.90), n=(0.04, 0.78), p=(-0.02, 0.46), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.05, 0.23), (-0.12, 0.0)],
                 a1=[(0.16, 0.62), (0.28, 0.58)], a2=[(0.14, 0.62), (0.26, 0.56)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'guide': dict(h=(0.04, 0.92), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.72), (0.26, 0.82)], a2=[(0.12, 0.64), (0.24, 0.66)]),
}


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None):
    """r11kit.person plus round-8 hats / hairstyles, the poses above and robe=colour (a gown to the feet)"""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (hat in HATC and hat not in HEADGEAR) else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = pose == 'sit'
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
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=0.2, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def doric_row(cv, x0, x1, base, h, n, col='#f2eee4', roof='#b0533a', ent=True):
    w = (x1 - x0) / (n * 2.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.08), darken(col, 0.22), x - w / 2, x + w / 2), bv=w * 0.3, gl=0.4, sh=0.3)
        S(cv, rect(x - w * 0.75, base - h - 0.012, x + w * 0.75, base - h + 0.004), col, bv=0.004, sh=0.2)
    if ent:
        S(cv, rect(x0 - 0.01, base - h - 0.05, x1 + 0.01, base - h - 0.01), col, bv=0.006, gl=0.3, sh=0.3)
        D(cv, union(*[rect(x0 + (x1 - x0) * (i + 0.5) / n - 0.008, base - h - 0.045, x0 + (x1 - x0) * (i + 0.5) / n + 0.008, base - h - 0.02) for i in range(n)]), darken(col, 0.25))
        if roof:
            S(cv, poly([(x0 - 0.02, base - h - 0.05), (x1 + 0.02, base - h - 0.05), (x1 - 0.02, base - h - 0.10), (x0 + 0.02, base - h - 0.10)]), roof, bv=0.006, gl=0.3, sh=0.3)


def wheelchair(cv, cx, base, s, d=1, col='#8a6a42'):
    wheel(cv, cx - d * s * 0.05, base - s * 0.30, s * 0.30, col='#5a4a3a', spokes=10)
    wheel(cv, cx + d * s * 0.42, base - s * 0.08, s * 0.08, col='#3a3a3a', spokes=0)
    S(cv, poly([(cx - d * s * 0.20, base - s * 0.95), (cx - d * s * 0.10, base - s * 0.95), (cx + d * s * 0.02, base - s * 0.45), (cx + d * s * 0.40, base - s * 0.45),
                (cx + d * s * 0.40, base - s * 0.36), (cx - d * s * 0.06, base - s * 0.36)]), col, bv=0.008, gl=0.3, sh=0.3)


def seated_patient(cv, cx, base, s, d=1, coat='#4a6ab0', bandage=True):
    """a man seated in a chair or on a bench, hospital blue, a bandaged face"""
    P = figure(cv, cx, base, s, d=d, pose='sit', coat=coat, legs=coat, hat='hair')
    if bandage:
        hx, hy = P['h']
        S(cv, ell(hx + d * s * 0.02, hy + s * 0.01, s * 0.06, s * 0.035), '#f6f4ee', bv=0.004, gl=0.3, sh=0, ol=0.35)
    return P


def chedi(cv, cx, base, w, h, col='#f2f2ee', tile=('#3aa86a', '#e88a2a', '#3a6ad8')):
    """a tall Bangkok phra chedi: stepped redented base, bell, spire, porcelain tiles"""
    for i in range(4):
        ww = w * (1 - 0.14 * i)
        y = base - i * h * 0.08
        S(cv, rect(cx - ww / 2, y - h * 0.08, cx + ww / 2, y), col, bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(cx - ww / 2, y - h * 0.05, cx + ww / 2, y - h * 0.03), tile[i % 3], ol=0.2)
    yb = base - h * 0.32
    S(cv, union(ell(cx, yb, w * 0.30, h * 0.12) * band(-9, yb + h * 0.01), rect(cx - w * 0.30, yb, cx + w * 0.30, yb + h * 0.02)), col, bv=0.01, gl=0.4, sh=0.3)
    S(cv, poly([(cx - w * 0.16, yb - h * 0.08), (cx, base - h), (cx + w * 0.16, yb - h * 0.08)]), col, bv=0.008, gl=0.4, sh=0.3)
    rng = np.random.default_rng(abs(int(cx * 1000)) + 3)
    m = union(ell(cx, yb, w * 0.30, h * 0.12) * band(-9, yb), poly([(cx - w * 0.16, yb - h * 0.08), (cx, base - h), (cx + w * 0.16, yb - h * 0.08)]))
    dots = ells([(cx + (rng.random() - 0.5) * w * 0.6, base - h * (0.3 + 0.6 * rng.random()), w * 0.035, w * 0.035) for _ in range(40)])
    for j, c in enumerate(tile):
        cv.over(c, dots * m * (rng.random(dots.shape) < 0.33) * 0.9)


def basin_motif(cv, cx, cy, s, col='#d8a04a'):
    """the barber's brass basin, a notch for the neck"""
    S(cv, sub(ell(cx, cy, s * 0.42, s * 0.30), ell(cx, cy - s * 0.30, s * 0.10, s * 0.10)), hgrad(lighten(col, 0.3), darken(col, 0.35), cx - s * 0.4, cx + s * 0.4), bv=s * 0.08, gl=0.8, sh=0.2)
    D(cv, ell(cx, cy, s * 0.24, s * 0.16), darken(col, 0.2))


# ===================================================================================== Classical / Medieval
@building('classical', 'town', tod='day', ground='#d8c088')
def hz_palaestra(cv):
    cv.over(vgrad('#e8d098', '#c8a868', 0.62, 1.0), band(0.62, 1.02))                     # the sand court
    doric_row(cv, 0.06, 0.94, 0.62, 0.30, 7)
    S(cv, rect(0.02, 0.62, 0.98, 0.65), '#e8e4d8', bv=0.004, sh=0.3)
    for k in (-1, 1):                                                                      # side rows coming forward
        for j, (x, b, h) in enumerate(((0.5 + k * 0.40, 0.76, 0.34), (0.5 + k * 0.44, 0.92, 0.40))):
            S(cv, rect(x - 0.02 - 0.005 * j, b - h, x + 0.02 + 0.005 * j, b), hgrad('#fbf8f0', '#c8c0b0', x - 0.025, x + 0.025), bv=0.008, gl=0.4, sh=0.3)
            S(cv, rect(x - 0.032, b - h - 0.014, x + 0.032, b - h), '#f2eee4', bv=0.004, sh=0.2)
    K.tree(cv, 0.86, 0.32, 0.18, kind='round', leaf='#6a8a4a')
    for x, d, skin in ((0.42, 1, SKINS[3]), (0.58, -1, SKINS[2])):                          # two wrestlers grappling
        figure(cv, x, 0.90, 0.44, d=d, pose='grapple', coat=skin, legs=skin, skin=skin, hat='hair')
        P = None
    for x in (0.40, 0.60):
        D(cv, rect(x - 0.04, 0.69, x + 0.04, 0.72), '#f4f0e4')


@wonder('classical', 'mountain', tod='day', flank='cypress', people='none', horizon=0.62)
def hz_gymnasium_of_pergamon(cv):
    stone = '#e4ddcc'
    if ICON:
        slope = poly([(xl(0.0), 0.30), (0.30, 0.20), (0.62, 0.14), (xr(0.0), 0.10), (xr(0.0), 1.02), (xl(0.0), 1.02)])
    else:                                                                                      # the plain far below on the left
        cv.over(vgrad('#c8c49a', '#9aa070', 0.60, 1.0), band(0.60, 1.02))
        cv.over('#7a9ab8', line([(XMIN, 0.70), (-0.10, 0.68), (0.0, 0.72)], 0.008) * 0.6)
        slope = poly([(XMIN - 0.05, 0.78), (-0.12, 0.62), (0.04, 0.34), (0.30, 0.20), (0.62, 0.14), (xr(0.0), 0.10), (xr(0.0), 1.02), (XMIN - 0.05, 1.02)])
    S(cv, slope, vgrad('#4a6a38', '#24381c', 0.1, 1.0), bv=0.01, gl=0.1, sh=0.2)              # the steep hillside
    if not ICON:
        for (x, b, h) in ((-0.06, 0.62, 0.18), (0.02, 0.48, 0.16), (0.96, 0.66, 0.20), (1.06, 0.50, 0.18), (1.16, 0.70, 0.22), (-0.16, 0.86, 0.22)):
            K.tree(cv, x, b, h, kind='pine', leaf='#1e3a1e')
    S(cv, union(rect(0.70, 0.08, 0.90, 0.14), poly([(0.68, 0.08), (0.80, 0.03), (0.92, 0.08)])), stone, bv=0.006, gl=0.3, sh=0.3)   # the acropolis temple above
    terr = [(0.08, 0.92, 0.36, 0.08), (0.14, 0.80, 0.58, 0.07), (0.20, 0.70, 0.78, 0.06)]       # three terraces stepping down
    for i, (x0, x1, y, h) in enumerate(terr):
        S(cv, rect(x0, y, x1, y + h + 0.06), vgrad(lighten(stone, 0.04), darken(stone, 0.25), y, y + h + 0.06), bv=0.008, gl=0.2, sh=0.4)   # retaining wall
        cv.over(darken(stone, 0.35), lines([((x0, yy), (x1, yy)) for yy in np.arange(y + 0.02, y + h + 0.06, 0.02)], mw(0.004, 0.0015)) * rect(x0, y, x1, y + h + 0.06) * 0.4)
        S(cv, rect(x0 - 0.01, y - 0.015, x1 + 0.01, y + 0.004), '#d8c8a0', bv=0.004, gl=0.2, sh=0.2)
    doric_row(cv, 0.12, 0.88, 0.345, 0.12, 11, roof='#a85a3a')                               # the long colonnaded court on top
    S(cv, rect(0.10, 0.20, 0.90, 0.22), '#b85a3a', bv=0.004, sh=0.2)
    doric_row(cv, 0.16, 0.48, 0.57, 0.06, 6, roof=None, ent=True)
    if not ICON:
        for i, x in enumerate((0.30, 0.38, 0.62, 0.70)):
            figure(cv, x, 0.345, 0.07, d=1 if i % 2 else -1, pose='grapple' if i < 2 else 'walk', coat=SKINS[2], legs=SKINS[2], skin=SKINS[2])
        figure(cv, 0.58, 0.565, 0.06, d=-1, pose='stand', coat='#f2eee4', robe='#f2eee4')
        for x in (0.52, 0.55, 0.62):
            figure(cv, x - 0.04, 0.565, 0.05, d=1, pose='sit', coat='#e8dcc0', legs=SKINS[2])
        for x in (0.40, 0.48, 0.56):
            figure(cv, x, 0.775, 0.05, d=1, pose='walk', coat=SKINS[1], legs=SKINS[1], skin=SKINS[1])


@building('medieval', 'town', tod='day')
def hz_barbers_bathhouse(cv):
    b = house(cv, 0.42, 0.86, 0.62, 0.40, wall=PLASTER, roof='gable', roofc='#7a4a34', rh=0.16, courses='timber', windows='none', door=True, doorc='#2a1a10')
    for x in (0.12, 0.72):
        cv.over(TIMBER, lines([((x - 0.06, 0.50), (x + 0.06, 0.64)), ((x + 0.06, 0.50), (x - 0.06, 0.64))], mw(0.012, 0.005)))
    D(cv, union(rect(0.20, 0.54, 0.30, 0.62), rect(0.54, 0.54, 0.64, 0.62)), '#3a3a46', depth=-1)
    D(cv, rect(0.36, 0.70, 0.48, 0.86), '#1a0e08', depth=-1)
    cv.add('#fff0d0', blur(rect(0.37, 0.71, 0.47, 0.86), 0.02) * 0.4)
    for i, x in enumerate((0.30, 0.50)):                                                    # steam rising from the roof vents
        S(cv, rect(x - 0.02, b['roof_top'] + 0.06 + i * 0.03, x + 0.02, b['roof_top'] + 0.12 + i * 0.03), '#5a3a2a', bv=0.004, sh=0.2)
        K.puff(cv, x, b['roof_top'] + 0.02 + i * 0.03, 0.07, 5, col='#f4f6f8', drift=(0.03, -0.05), a=0.85)
    sign(cv, 0.84, 0.40, 0.09, basin_motif, d=-1)
    S(cv, union(ell(0.80, 0.92, 0.14, 0.03), rect(0.66, 0.78, 0.94, 0.92), ell(0.80, 0.78, 0.14, 0.03)), vgrad('#a8723a', '#5a3a1e', 0.75, 0.94), bv=0.012, gl=0.3, sh=0.4)   # wooden tub
    D(cv, union(rect(0.66, 0.81, 0.94, 0.83), rect(0.66, 0.88, 0.94, 0.90)), '#3a3a40')
    cv.over('#cfe8f0', ell(0.80, 0.78, 0.12, 0.022))
    S(cv, union(ell(0.14, 0.92, 0.10, 0.025), ell(0.14, 0.88, 0.10, 0.04) * band(0.88, 9)), hgrad('#f0a870', '#8a4a20', 0.04, 0.24), bv=0.012, gl=0.8, sh=0.35)   # copper basin


@building('medieval', 'town', tod='day', ground='#b0986a')
def hz_tooth_drawers_booth(cv):
    wood = '#6a4a2a'
    for x in (0.14, 0.86):
        S(cv, rect(x - 0.02, 0.24, x + 0.02, 0.88), wood, bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.10, 0.10, 0.90, 0.24), '#5a3a20', bv=0.008, sh=0.35)
    awning(cv, 0.08, 0.92, 0.22, col='#b04a3a', stripe='#efe4cc', drop=0.12)                  # faded red striped awning
    S(cv, rect(0.08, 0.64, 0.92, 0.70), lighten(wood, 0.1), bv=0.008, gl=0.4, sh=0.4)          # the counter
    S(cv, rect(0.12, 0.70, 0.88, 0.88), vgrad(wood, darken(wood, 0.3), 0.7, 0.88), bv=0.008, sh=0.35)
    pts = bez((0.20, 0.36), (0.50, 0.50), (0.80, 0.36), 9)
    thin(cv, line(bez((0.16, 0.34), (0.50, 0.50), (0.84, 0.34), 24), mw(0.006, 0.0025)), '#7a6a4a', sh=0)   # a string of drawn teeth
    for (x, y) in pts[1:-1]:
        S(cv, union(rrect(x - 0.022, y, x + 0.022, y + 0.035, 0.012), poly([(x - 0.02, y + 0.03), (x - 0.012, y + 0.07), (x - 0.004, y + 0.03)]),
                    poly([(x + 0.004, y + 0.03), (x + 0.012, y + 0.07), (x + 0.02, y + 0.03)])), '#f4ecd4', bv=0.006, gl=0.5, sh=0.25, ol=0.5)
    shaft = [(0.30, 0.62), (0.62, 0.56)]                                                     # the iron pelican on the counter
    S(cv, line(shaft, mw(0.026, 0.01)), '#4a4e56', bv=0.006, gl=0.6, sh=0.35)
    S(cv, line(bez((0.58, 0.56), (0.70, 0.44), (0.62, 0.42), 12), mw(0.022, 0.009)), '#5a5e66', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(0.30, 0.62, 0.035, 0.03), '#6a4a2a', bv=0.008, gl=0.4, sh=0.3)
    S(cv, union(ell(0.66, 0.60, 0.03, 0.02), rect(0.64, 0.58, 0.70, 0.62)), '#4a4e56', bv=0.004, gl=0.6, sh=0.2)


@building('industrial', 'interior')
def hz_gymnastics_hall(cv):
    cv.fill(vgrad('#a84a34', '#6a2e22', 0.0, 0.78))                                         # a tall brick hall
    cv.over('#4a2018', lines([((x, y), (x + 0.01, y)) for y in np.arange(0.02, 0.78, 0.03) for x in []], 0.002))
    cv.over('#5a2418', lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.02, 0.78, 0.03)], mw(0.004, 0.0015)) * 0.35)
    cv.over(vgrad('#d8b888', '#a8885a', 0.78, 1.0), band(0.78, 1.02))                         # pale wood floor
    cv.over('#8a6a40', lines([((x, 0.78), (x * 1.4 - 0.2, 1.02)) for x in np.arange(0.0, 1.0, 0.08)], mw(0.004, 0.0015)) * 0.5)
    for x in (0.30, 0.70):                                                                   # high arched windows, white light
        m = union(rect(x - 0.09, 0.08, x + 0.09, 0.40), ell(x, 0.08, 0.09))
        cv.over(vgrad('#ffffff', '#cfe4f4', 0.0, 0.40), m)
        cv.over('#6a3a2a', lines([((x, 0.0), (x, 0.40)), ((x - 0.09, 0.24), (x + 0.09, 0.24))], mw(0.008, 0.003)) * m)
        cv.add('#fff8e8', blur(poly([(x - 0.09, 0.40), (x + 0.09, 0.40), (x + 0.2, 0.86), (x - 0.02, 0.86)]), 0.03) * 0.18)
    S(cv, rect(0.04, 0.30, 0.20, 0.80), '#d8b888', bv=0.006, sh=0.35)                          # wall bars
    cv.over('#8a6a40', union(*[rect(0.04, y, 0.20, y + 0.012) for y in np.arange(0.33, 0.80, 0.045)]) * 0.9)
    D(cv, union(rect(0.05, 0.30, 0.20, 0.80) * 0, rect(0.04, 0.30, 0.20, 0.80) * 0), '#000000')
    for x in (0.46, 0.60):                                                                    # the hanging rings
        thin(cv, line([(x, -0.02), (x, 0.58)], mw(0.008, 0.003)), '#c8b088', sh=0.2)
        S(cv, ring(x, 0.62, 0.035, 0.035, mw(0.014, 0.006)), '#e8d4a8', bv=0.006, gl=0.6, sh=0.35)
    S(cv, union(rrect(0.66, 0.72, 0.92, 0.78, 0.02), ell(0.79, 0.72, 0.13, 0.02)), '#7a4a2a', bv=0.012, gl=0.5, sh=0.4)   # a vaulting buck
    for x in (0.70, 0.88):
        S(cv, rect(x - 0.01, 0.78, x + 0.01, 0.88), '#5a5a5a', bv=0.003, sh=0.3)


# ===================================================================================== Industrial wonders
@wonder('industrial', 'interior', people='none')
def hz_wat_pho(cv):
    gold = '#e8b830'
    if ICON:                                                                                # the reclining Buddha in its hall
        cv.fill(vgrad('#1e3a2a', '#0e2016', 0.0, 0.80))
        cv.over('#c8a040', lines([((x, 0.0), (x, 0.80)) for x in np.arange(0.0, 1.0, 0.035)], mw(0.004, 0.0015)) * 0.15)
        cv.over(vgrad('#5a2a1a', '#2a140c', 0.80, 1.0), band(0.80, 1.02))
        for x in (0.36, 0.64):
            S(cv, rect(x - 0.03, 0.0, x + 0.03, 0.80), vgrad('#8a2a20', '#4a140e', 0.0, 0.8), bv=0.01, gl=0.3, sh=0.3)
            cv.over('#c8a040', union(*[rect(x - 0.03, y, x + 0.03, y + 0.01) for y in np.arange(0.06, 0.8, 0.12)]) * 0.5)
        S(cv, rect(0.02, 0.74, 0.98, 0.86), vgrad('#a83a28', '#5a1a10', 0.74, 0.86), bv=0.008, gl=0.3, sh=0.4)   # the pedestal
        D(cv, union(rect(0.02, 0.76, 0.98, 0.78), rect(0.02, 0.82, 0.98, 0.835)), '#e8b830')
        body = poly([(0.30, 0.48), (0.40, 0.45), (0.52, 0.48), (0.70, 0.54), (1.02, 0.58), (1.02, 0.74), (0.26, 0.74), (0.24, 0.62)])
        S(cv, body, vgrad(lighten(gold, 0.3), darken(gold, 0.4), 0.46, 0.74), bv=0.04, gl=0.8, sh=0.35)
        cv.over(darken(gold, 0.35), lines([((0.40 + 0.12 * i, 0.50 + 0.01 * i), (0.36 + 0.12 * i, 0.74)) for i in range(6)], mw(0.008, 0.003)) * body * 0.5)
        S(cv, rrect(0.06, 0.60, 0.30, 0.74, 0.02), '#3a6a9a', bv=0.012, gl=0.4, sh=0.35)                 # the mosaic box pillows
        cv.over('#e8c040', union(*[ell(0.09 + 0.05 * i, 0.67, 0.012, 0.03) for i in range(5)]) * 0.8)
        S(cv, poly([(0.16, 0.62), (0.24, 0.62), (0.28, 0.46), (0.21, 0.44)]), vgrad(lighten(gold, 0.2), darken(gold, 0.35), 0.44, 0.62), bv=0.02, gl=0.8, sh=0.3)   # the forearm
        S(cv, ell(0.25, 0.44, 0.06, 0.03), lighten(gold, 0.15), bv=0.02, gl=0.8, sh=0.2)                 # the hand under the cheek
        S(cv, ell(0.30, 0.35, 0.09, 0.095), rgrad(0.27, 0.31, 0.14, lighten(gold, 0.35), darken(gold, 0.3)), bv=0.04, gl=0.9, sh=0.3)   # the head
        cv.over(darken(gold, 0.25), ells([(0.30 + 0.07 * math.cos(math.radians(a)), 0.33 + 0.07 * math.sin(math.radians(a)), 0.008, 0.008) for a in range(200, 345, 18)]) * 0.7)
        S(cv, union(ell(0.31, 0.25, 0.05, 0.03), poly([(0.29, 0.24), (0.32, 0.12), (0.34, 0.24)])), lighten(gold, 0.1), bv=0.012, gl=0.9, sh=0.2)   # the flame finial
        D(cv, union(ell(0.27, 0.36, 0.016, 0.005), ell(0.34, 0.36, 0.016, 0.005)), darken(gold, 0.45))
        D(cv, union(rect(0.205, 0.33, 0.22, 0.43), rect(0.385, 0.33, 0.40, 0.43)), darken(gold, 0.25))
        cv.add('#fff4c0', blur(ell(0.40, 0.30, 0.3, 0.2), 0.06) * 0.15)
        return
    # the courtyards: the great chedis in porcelain, the gallery with the massage school
    cv.fill(vgrad('#7ac0ec', '#d8ecf4', 0.0, 0.64))
    cv.over(vgrad('#e0d4bc', '#b8a888', 0.64, 1.0), band(0.64, 1.02))
    for (x, h, w, t) in ((0.12, 0.56, 0.20, ('#3aa86a', '#e88a2a', '#3a6ad8')), (0.50, 0.64, 0.24, ('#e88a2a', '#3aa86a', '#d8c03a')),
                         (0.88, 0.56, 0.20, ('#3a6ad8', '#3aa86a', '#e88a2a')), (-0.20, 0.44, 0.16, ('#3aa86a', '#d8c03a', '#3a6ad8')), (1.20, 0.44, 0.16, ('#e88a2a', '#3a6ad8', '#3aa86a'))):
        chedi(cv, x, 0.66, w, h, tile=t)
    S(cv, rect(XMIN - 0.05, 0.62, XMAX + 0.05, 0.66), '#f2eee4', bv=0.004, sh=0.3)
    S(cv, rect(-0.26, 0.56, 0.32, 0.60), '#c83a2a', bv=0.006, gl=0.3, sh=0.3)                  # the gallery: roof, red pillars, inscribed slabs
    S(cv, poly([(-0.28, 0.57), (0.34, 0.57), (0.30, 0.50), (-0.24, 0.50)]), '#b8402a', bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(-0.26, 0.53, 0.32, 0.545), '#3a7a5a')
    for x in np.arange(-0.24, 0.34, 0.11):
        S(cv, rect(x - 0.012, 0.60, x + 0.012, 0.92), '#9a2a20', bv=0.004, sh=0.3)
    for x in (-0.18, -0.07):                                                                  # granite slabs with a figure and lines
        S(cv, rect(x - 0.04, 0.64, x + 0.04, 0.80), '#5a5a5e', bv=0.006, gl=0.2, sh=0.3)
        figure(cv, x, 0.785, 0.12, d=1, pose='stand', coat='#c8c4b8', legs='#c8c4b8', skin='#c8c4b8', hat='none')
        cv.over('#e8e0c8', lines([((x - 0.01, 0.68), (x + 0.02, 0.74)), ((x + 0.01, 0.70), (x - 0.02, 0.76))], 0.002) * 0.8)
    cv.over('#e8dcc0', rect(-0.04, 0.86, 0.30, 0.92))                                         # the teacher, the pupil, the resting man
    figure(cv, 0.08, 0.92, 0.16, d=1, pose='sit', coat='#e8dcc0', legs='#3a3a3a', skin=SKINS[2])
    S(cv, union(rrect(0.14, 0.86, 0.30, 0.90, 0.015), ell(0.29, 0.86, 0.02, 0.018)), '#3a5a8a', bv=0.006, gl=0.3, sh=0.25)
    S(cv, ell(0.30, 0.855, 0.018), SKINS[2], bv=0.004, sh=0.1)
    figure(cv, 0.20, 0.90, 0.16, d=1, pose='work', coat='#c87a3a', legs='#3a3a3a', skin=SKINS[2])
    figure(cv, 1.08, 0.86, 0.18, d=-1, pose='both', coat='#9a948a', legs='#9a948a', skin='#9a948a', hat='hair', hatc='#8a847a')   # the hermit statue stretching
    S(cv, rect(1.03, 0.86, 1.13, 0.90), '#8a847a', bv=0.004, sh=0.3)


@wonder('industrial', 'town', national=True, tod='day', flank='trees', people='none', ground='#8a9a6a')
def hz_capstone_mirror(cv):
    pale, blue = '#ecdca0', '#2a5aa8'
    if ICON:                                                                               # the Institute's plain neoclassical front, a gymnast
        cv.over(vgrad('#5a90d0', '#c8dcf0', 0.0, 0.60), band(-1, 0.60) * 0.6)
        b = house(cv, 0.50, 0.70, 0.90, 0.40, wall=pale, roof='hip', roofc='#6a6a70', rh=0.07, windows='arched', storeys=2, door=False, trim='#f4f0e4')
        S(cv, rect(0.36, 0.30, 0.64, 0.70), lighten(pale, 0.06), bv=0.008, sh=0.3)
        S(cv, poly([(0.34, 0.31), (0.5, 0.20), (0.66, 0.31)]), '#f4f0e4', bv=0.006, sh=0.3)
        D(cv, union(rect(0.45, 0.52, 0.55, 0.70), ell(0.5, 0.52, 0.05)), '#3a3a40', depth=-1)
        cv.over('#c8b888', band(0.70, 1.02) * 0.6)
        figure(cv, 0.50, 0.96, 0.40, d=1, pose='both', coat='#fbfaf6', legs='#fbfaf6', hat='hair')
        return
    cv.fill(vgrad('#e8e4d8', '#bab4a4', 0.0, 0.78))                                         # a tall bare hall, high windows
    cv.over(vgrad('#d8c098', '#a08860', 0.78, 1.0), band(0.78, 1.02))
    for x in np.arange(XMIN + 0.1, XMAX, 0.28):
        m = rect(x - 0.06, 0.06, x + 0.06, 0.46)
        cv.over(vgrad('#ffffff', '#cfe0ee', 0.06, 0.46), m)
        cv.over('#8a8478', lines([((x, 0.06), (x, 0.46)), ((x - 0.06, 0.26), (x + 0.06, 0.26))], 0.004) * m)
        cv.add('#ffffff', blur(poly([(x - 0.06, 0.46), (x + 0.06, 0.46), (x + 0.16, 0.86), (x + 0.0, 0.86)]), 0.03) * 0.15)
    for i, x in enumerate(np.arange(0.04, 0.98, 0.115)):                                    # the row of young men in white, arms raised
        figure(cv, x, 0.90 + 0.01 * (i % 2), 0.30, d=1, pose='both', coat='#fbfaf6', legs='#fbfaf6', hat='hair')
    figure(cv, -0.08, 0.92, 0.34, d=1, pose='point', coat='#2a3a5a', legs='#2a2a30', hat='hair', hatc='#c8c8c8') if 'point' in MORE_POSES else \
        figure(cv, -0.08, 0.92, 0.34, d=1, pose='raise', coat=blue, legs='#2a2a30', hat='hair', hatc='#c8c8c8')
    figure(cv, 1.06, 0.92, 0.34, d=1, pose='guide', coat='#2a2a30', legs='#2a2a30', hat='hair', hatc='#a8a8a8')     # the older man guides a patient's arm
    figure(cv, 1.17, 0.92, 0.32, d=-1, pose='raise', coat='#f2efe6', legs='#5a5a60', hat='hair')


# ===================================================================================== Atomic
@building('atomic', 'lab')
def hz_burns_unit(cv):
    cv.over('#c8e4d4', band(0.0, 0.76) * 0.4)
    for x in (0.10, 0.54):
        S(cv, rect(x - 0.01, 0.62, x + 0.01, 0.80), '#8a929c', bv=0.004, sh=0.3)
        wheel(cv, x, 0.82, 0.02, col='#3a3a40', spokes=0)
    S(cv, rect(0.04, 0.56, 0.60, 0.63), '#e8ecf0', bv=0.008, gl=0.4, sh=0.4)               # bed under a tented cradle
    S(cv, ell(0.10, 0.52, 0.05, 0.03), '#f4f6f8', bv=0.01, gl=0.4, sh=0.2)
    S(cv, ell(0.12, 0.49, 0.03, 0.03), SKINS[1], bv=0.008, gl=0.3, sh=0.2)
    tent = union(ell(0.38, 0.57, 0.22, 0.16) * band(-9, 0.57), rect(0.16, 0.54, 0.60, 0.57))
    S(cv, tent, vgrad('#f8faf8', '#b8d0c4', 0.41, 0.57), bv=0.03, gl=0.4, sh=0.3)
    cv.over('#9ab8a8', lines([((0.38 + 0.22 * math.cos(math.radians(a)), 0.57 + 0.16 * math.sin(math.radians(a))), (0.38 + 0.22 * math.cos(math.radians(a)), 0.57)) for a in (210, 240, 270, 300, 330)], mw(0.005, 0.002)) * tent * 0.6)
    S(cv, union(rect(0.64, 0.70, 0.96, 0.84), ell(0.80, 0.70, 0.16, 0.03)), vgrad('#ffffff', '#b8c4cc', 0.66, 0.84), bv=0.02, gl=0.6, sh=0.4)   # bath
    cv.over('#a8d8e8', ell(0.80, 0.70, 0.14, 0.022))
    S(cv, rect(0.90, 0.14, 0.93, 0.84), '#9aa2ac', bv=0.006, gl=0.5, sh=0.35)                 # the sling hoist
    S(cv, line([(0.92, 0.16), (0.72, 0.20)], mw(0.022, 0.009)), '#9aa2ac', bv=0.006, gl=0.5, sh=0.3)
    thin(cv, lines([((0.73, 0.20), (0.70, 0.48)), ((0.73, 0.20), (0.82, 0.48))], mw(0.006, 0.0025)), '#4a4e56', sh=0)
    S(cv, poly([(0.68, 0.48), (0.84, 0.48), (0.80, 0.58), (0.72, 0.58)]), '#5aa890', bv=0.008, gl=0.3, sh=0.3)


@wonder('atomic', 'country', tod='day', flank='trees', people='none', ground='#6aa048', horizon=0.56)
def hz_queens_hospital_sidcup(cv):
    khaki = '#a8a070'
    house(cv, 0.50, 0.58, 0.40, 0.24, wall='#a85a3a', roof='hip', roofc='#5a4a48', rh=0.08, windows='rows', courses='brick', storeys=2, door=True)   # the old country house
    chimney(cv, 0.38, 0.29, 0.10, 0.03, col='#8a4a32', smoke=False)
    chimney(cv, 0.62, 0.29, 0.10, 0.03, col='#8a4a32', smoke=False)
    huts = ((0.12, 0.68, 0.30, 0.10), (0.88, 0.68, 0.30, 0.10), (0.12, 0.84, 0.34, 0.12)) + (() if ICON else ((-0.18, 0.74, 0.30, 0.11), (1.18, 0.74, 0.30, 0.11), (1.10, 0.90, 0.34, 0.13)))
    for (x, base, w, h) in huts:                                                              # long wooden ward huts on the lawn
        S(cv, rect(x - w / 2, base - h, x + w / 2, base), vgrad(lighten(khaki, 0.1), darken(khaki, 0.25), base - h, base), bv=0.006, sh=0.35)
        S(cv, poly([(x - w / 2 - 0.01, base - h + 0.004), (x - w / 2 + 0.03, base - h - h * 0.4), (x + w / 2 - 0.03, base - h - h * 0.4), (x + w / 2 + 0.01, base - h + 0.004)]),
          '#5a5a52', bv=0.006, gl=0.2, sh=0.3)
        D(cv, union(*[rect(xx - 0.012, base - h * 0.75, xx + 0.012, base - h * 0.35) for xx in np.arange(x - w / 2 + 0.03, x + w / 2 - 0.02, 0.05)]), '#3a3a3a', depth=-1)
    if not ICON:                                                                              # men in hospital blue on benches, an open hut door
        for i, x in enumerate((-0.22, -0.12, 0.98, 1.08)):
            seated_patient(cv, x, 0.96, 0.20, d=1 if x < 0.5 else -1)
        S(cv, rect(-0.26, 0.92, -0.06, 0.94), '#6a4a2a', bv=0.004, sh=0.3)
        S(cv, rect(0.94, 0.92, 1.14, 0.94), '#6a4a2a', bv=0.004, sh=0.3)
        D(cv, rect(1.16, 0.80, 1.22, 0.90), '#fff0c8', depth=-1)
        figure(cv, 1.18, 0.90, 0.09, d=-1, pose='work', coat='#f4f4ee', legs='#3a3a3a')
    figure(cv, 0.66, 0.96, 0.32, d=-1, pose='push', coat='#5a6a7a', robe='#5a6a7a', hat='veil', hatc='#f6f4ee')   # the nurse and the wheelchair
    D(cv, rect(0.62, 0.80, 0.70, 0.94) * 0, '#ffffff')
    wheelchair(cv, 0.46, 0.96, 0.24, d=-1)
    seated_patient(cv, 0.44, 0.90, 0.24, d=-1)


# ===================================================================================== Nanotech (orbital)
def module_room(cv, porthole=(0.84, 0.22, 0.08), earth=True):
    """the inside of a space-station module: white padded panels, handrails, a porthole on black space"""
    cv.fill(vgrad('#e8ecf0', '#b8c0c8', 0.0, 1.0))
    cv.over('#c8ced6', lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.0, 1.0, 0.16)] + [((0.0, y), (1.0, y)) for y in (0.14, 0.86)], mw(0.008, 0.003)) * 0.8)
    cv.mul(blur(union(band(-0.2, 0.06), band(0.94, 1.2)), 0.04), 0.5)
    thin(cv, lines([((0.04, 0.12), (0.30, 0.12)), ((0.70, 0.90), (0.96, 0.90))], mw(0.014, 0.006)), '#e8a030', sh=0.3)
    if porthole:
        x, y, r = porthole
        S(cv, ell(x, y, r * 1.25), '#9aa2ac', bv=0.012, gl=0.6, sh=0.3)
        D(cv, ell(x, y, r), '#04060e', gl=0.9)
        if earth:
            cv.over('#3a7ac8', ell(x + r * 0.5, y + r * 0.8, r * 0.9) * ell(x, y, r))
            cv.add('#9ad0ff', ring(x + r * 0.5, y + r * 0.8, r * 0.9, r * 0.9, mw(0.006, 0.0025)) * ell(x, y, r) * 0.6)


@building('nanotech', 'orbit', frame='steel')
def hz_resistive_exercise_bay(cv):
    module_room(cv, porthole=(0.50, 0.20, 0.07))
    S(cv, rrect(0.06, 0.74, 0.36, 0.82, 0.02), '#3a3e46', bv=0.008, gl=0.4, sh=0.4)           # the treadmill
    cv.over('#5a5e66', lines([((x, 0.74), (x, 0.82)) for x in np.arange(0.08, 0.36, 0.03)], mw(0.004, 0.0015)) * 0.6)
    thin(cv, lines([((0.10, 0.74), (0.16, 0.46)), ((0.32, 0.74), (0.24, 0.46))], mw(0.01, 0.004)), '#e8822a', sh=0.2)   # bungee harness straps
    S(cv, union(ell(0.38, 0.62, 0.06), rect(0.34, 0.62, 0.42, 0.72)), '#8a929c', bv=0.012, gl=0.5, sh=0.35)    # the cycle
    S(cv, rect(0.36, 0.48, 0.40, 0.56), '#3a3e46', bv=0.004, sh=0.3)
    S(cv, line([(0.38, 0.56), (0.38, 0.62)], mw(0.012, 0.005)), '#5a5e66', bv=0.004, sh=0.2)
    S(cv, rect(0.56, 0.80, 0.96, 0.86), '#5a5e66', bv=0.006, sh=0.35)                         # the squat rack: bar held by two white cylinders
    for x in (0.62, 0.90):
        S(cv, union(rect(x - 0.04, 0.48, x + 0.04, 0.80), ell(x, 0.48, 0.04, 0.012)), hgrad('#ffffff', '#a8b0b8', x - 0.04, x + 0.04), bv=0.02, gl=0.8, sh=0.35)
        thin(cv, line([(x, 0.48), (x, 0.40)], mw(0.012, 0.005)), '#8a929c', sh=0.2)
    S(cv, line([(0.54, 0.40), (0.98, 0.40)], mw(0.022, 0.009)), '#c8ccd2', bv=0.006, gl=0.7, sh=0.35)
    figure(cv, 0.76, 0.80, 0.42, d=-1, pose='both', coat='#3a4a6a', legs='#2a2a30', hat='hair')
    thin(cv, lines([((0.72, 0.62), (0.70, 0.80)), ((0.80, 0.62), (0.82, 0.80))], mw(0.008, 0.003)), '#e8822a', sh=0.1)


@building('nanotech', 'orbit', frame='steel')
def hz_bone_density_clinic(cv):
    module_room(cv, porthole=(0.20, 0.22, 0.08))
    S(cv, rrect(0.56, 0.12, 0.94, 0.42, 0.02), '#2a3038', bv=0.01, gl=0.5, sh=0.4)            # the screen with the hip bone
    D(cv, rect(0.58, 0.14, 0.92, 0.40), '#0a1420')
    bone = union(ell(0.70, 0.22, 0.05), line([(0.70, 0.22), (0.76, 0.26), (0.80, 0.38)], 0.04), poly([(0.66, 0.16), (0.88, 0.14), (0.90, 0.20), (0.74, 0.20)]) * 0)
    cv.glow(bone, '#a8d8ff', 0.03, 0.8)
    cv.over(vgrad('#f4f0e0', '#c8d8e8', 0.16, 0.40), bone)
    cv.over('#e8dcc0', arc(0.78, 0.18, 0.10, 0.06, 180, 330, mw(0.022, 0.009)) * 0.9)
    S(cv, rect(0.10, 0.70, 0.86, 0.76), '#e8ecf0', bv=0.008, gl=0.4, sh=0.4)                 # the scanning table
    S(cv, rect(0.40, 0.76, 0.56, 0.90), '#a8b0b8', bv=0.008, sh=0.35)
    cv.over('#cfe4f4', rrect(0.14, 0.66, 0.80, 0.70, 0.02) * 0.9)
    S(cv, sub(arc(0.48, 0.66, 0.20, 0.26, 180, 360, mw(0.05, 0.02)), Z()), '#f4f6f8', bv=0.012, gl=0.6, sh=0.4)   # the C-arm
    S(cv, rect(0.43, 0.38, 0.53, 0.43), '#6a8aaa', bv=0.006, gl=0.5, sh=0.2)
    cv.add('#a8d8ff', blur(rect(0.45, 0.43, 0.51, 0.66), 0.02) * 0.25)


@building('nanotech', 'orbit', frame='steel')
def hz_short_arm_centrifuge(cv):
    cv.fill(vgrad('#c8d8e8', '#8aa0b8', 0.0, 1.0))                                           # the round room seen from above
    S(cv, ell(0.5, 0.52, 0.44), rgrad(0.5, 0.52, 0.5, '#f2f6fa', '#9ab0c8'), bv=0.02, gl=0.3, sh=0.4)
    cv.add('#a8d0ff', ring(0.5, 0.52, 0.40, 0.40, mw(0.01, 0.004)) * 0.5)
    for a0 in (200, 20):
        cv.over('#7a9ab8', arc(0.5, 0.52, 0.36, 0.36, a0, a0 + 70, mw(0.01, 0.004)) * 0.7)
    ang = -24
    arm = rot(rrect(0.10, 0.48, 0.90, 0.56, 0.02), ang, 0.5, 0.52)
    S(cv, arm, '#f8f8f6', bv=0.012, gl=0.6, sh=0.4)
    S(cv, ell(0.5, 0.52, 0.07), '#8a929c', bv=0.02, gl=0.6, sh=0.3)                          # the hub
    S(cv, ell(0.5, 0.52, 0.03), '#4a6aa8', bv=0.008, gl=0.8, sh=0.1)
    bed = rot(rrect(0.60, 0.46, 0.90, 0.58, 0.02), ang, 0.5, 0.52)
    S(cv, bed, '#d8e4f0', bv=0.01, gl=0.4, sh=0.3)
    # the person lying on the bed, head at the hub, feet outward (seen from above)
    S(cv, rot(union(rrect(0.66, 0.485, 0.84, 0.555, 0.03), ell(0.635, 0.52, 0.03)), ang, 0.5, 0.52), '#3a5a8a', bv=0.012, gl=0.4, sh=0.2)
    S(cv, rot(ell(0.635, 0.52, 0.028), ang, 0.5, 0.52), SKINS[1], bv=0.01, gl=0.3, sh=0.1)
    S(cv, rot(union(ell(0.87, 0.50, 0.012, 0.016), ell(0.87, 0.54, 0.012, 0.016)), ang, 0.5, 0.52), '#2a2a30', bv=0.004, sh=0.1)
    D(cv, rot(union(rect(0.70, 0.48, 0.715, 0.56), rect(0.78, 0.48, 0.795, 0.56)), ang, 0.5, 0.52), '#e8822a')
    S(cv, rot(rrect(0.12, 0.47, 0.30, 0.57, 0.02), ang, 0.5, 0.52), '#9aa2ac', bv=0.008, gl=0.5, sh=0.3)   # counterweight
    cv.add('#ffffff', rot(arc(0.5, 0.52, 0.42, 0.42, 300, 350, mw(0.012, 0.005)), 0, 0.5, 0.52) * 0.7)


if __name__ == '__main__':
    run('icons_r11_lm', ICONS, 'r11_lm', procs=4)
