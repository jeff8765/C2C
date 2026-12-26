"""Round 11 "Grandeur" - thread RB, the Bazaar: market wardens, Trajan's Market, fairs, department stores, mail
order, consumer testing, Minitel and personal fabrication (15 icons, 5 World / National Wonders with splashes, 2 units).

    python icons_r11_rb.py [ids] [--procs 4]                                -> art/out/r11_rb/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rb.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b2, 2026-11-28. Wonders hand-drawn as themselves; no lettering on any sign; own motifs at the top
(figure copied from icons_r11_wm, never imported).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP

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
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'push': dict(h=(0.12, 0.86), n=(0.09, 0.75), p=(-0.02, 0.44), l1=[(0.12, 0.24), (0.20, 0.0)], l2=[(-0.06, 0.22), (-0.16, 0.0)],
                 a1=[(0.20, 0.62), (0.32, 0.56)], a2=[(0.18, 0.62), (0.30, 0.54)]),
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


def rarch(cx, spring, w, bottom):
    return union(rect(cx - w / 2, spring, cx + w / 2, bottom), ell(cx, spring, w / 2, w / 2) * band(-9, spring + 0.002))


def horseshoe(cx, spring, w, bottom):
    """a Moorish horseshoe arch opening"""
    return union(rect(cx - w * 0.42, spring + w * 0.2, cx + w * 0.42, bottom), ell(cx, spring, w / 2, w * 0.52) * band(-9, spring + w * 0.32))


def loaf(cv, cx, cy, s, col='#c8843a'):
    S(cv, ell(cx, cy, s, s * 0.55), rgrad(cx - s * 0.3, cy - s * 0.3, s * 1.4, lighten(col, 0.3), darken(col, 0.3)), bv=s * 0.3, gl=0.4, sh=0.35)
    cv.over(darken(col, 0.35), lines([((cx + k * s * 0.35 - s * 0.1, cy - s * 0.3), (cx + k * s * 0.35 + s * 0.1, cy + s * 0.2)) for k in (-1, 0, 1)], mw(0.006, 0.0025)) * 0.6)


def bale(cv, cx, cy, w, h, col='#a83a2a', rope='#d8c08a'):
    S(cv, rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h * 0.25), vgrad(lighten(col, 0.12), darken(col, 0.2), cy - h / 2, cy + h / 2), bv=0.01, gl=0.25, sh=0.35)
    D(cv, union(rect(cx - w * 0.2 - 0.006, cy - h / 2, cx - w * 0.2 + 0.006, cy + h / 2), rect(cx + w * 0.2 - 0.006, cy - h / 2, cx + w * 0.2 + 0.006, cy + h / 2)), rope)


def amphora(cv, cx, base, h, col='#c8703a'):
    S(cv, union(ell(cx, base - h * 0.5, h * 0.2, h * 0.32), poly([(cx - h * 0.06, base - h * 0.15), (cx + h * 0.06, base - h * 0.15), (cx, base)]),
                rect(cx - h * 0.05, base - h * 0.95, cx + h * 0.05, base - h * 0.75)), vgrad(lighten(col, 0.15), darken(col, 0.25), base - h, base), bv=h * 0.06, gl=0.3, sh=0.3)
    thin(cv, union(arc(cx - h * 0.09, base - h * 0.8, h * 0.06, h * 0.08, 90, 270, mw(0.008, 0.003)), arc(cx + h * 0.09, base - h * 0.8, h * 0.06, h * 0.08, 270, 450, mw(0.008, 0.003))), col)


def van(cv, cx, base, w, col='#7a1e1e', d=1):
    """a four-wheeled railway parcels van in side view"""
    h = w * 0.5
    S(cv, union(rect(cx - w / 2, base - h, cx + w / 2, base - h * 0.18), ell(cx, base - h, w * 0.5, h * 0.12) * band(-9, base - h + 0.002)),
      vgrad(lighten(col, 0.15), darken(col, 0.25), base - h * 1.1, base - h * 0.18), bv=0.01, gl=0.3, sh=0.35)
    D(cv, rect(cx - w * 0.12, base - h * 0.85, cx + w * 0.12, base - h * 0.25), darken(col, 0.3), depth=-1)
    for x in (cx - w * 0.3, cx + w * 0.3):
        wheel(cv, x, base - h * 0.12, h * 0.16, col='#2a2a2a', spokes=6)


def rails(cv, y, x0, x1):
    S(cv, rect(x0, y - 0.006, x1, y + 0.006), '#8a8e96', bv=0.003, gl=0.6, sh=0.2)
    cv.over('#4a3a2a', lines([((x, y + 0.006), (x - 0.01, y + 0.03)) for x in np.arange(x0, x1, 0.035)], mw(0.008, 0.003)) * 0.8)


def curved_corridor(cv, wall='#f4efe6', floor='#c8bca8'):
    """a habitat corridor: the floor curving up out of sight, a lit ceiling strip, the wall curving away"""
    cv.fill(vgrad('#e8e2d8', '#c8c0b2', 0.0, 1.0))
    cv.over(vgrad(lighten(floor, 0.1), darken(floor, 0.3), 0.66, 1.0), poly([(-0.4, 1.02), (1.4, 1.02), (1.4, 0.70), (0.9, 0.68), (0.5, 0.67), (0.1, 0.68), (-0.4, 0.70)]))
    cv.over('#a89c8a', ell(0.5, 1.6, 1.2, 0.96) * band(0.64, 0.70) * 0.5)
    for k in range(5):
        y = 0.08 + k * 0.012
        cv.add('#fff8e8', ell(0.5, y + 0.6, 0.9 - k * 0.1, 0.6) * band(y - 0.01, y + 0.01) * 0.3)
    cv.over('#d8d0c2', lines([((x, 0.10), (x * 1.02 - 0.01, 0.68)) for x in np.arange(-0.2, 1.3, 0.18)], mw(0.006, 0.0025)) * 0.6)


# ===================================================================================== buildings
@building('classical', 'town', tod='noon')
def hz_agoranomion(cv):
    # the market wardens' small marble office: two columns in antis, a bronze balance at the door, an olive tree
    K.tree(cv, 0.12, 0.84, 0.36, kind='round', leaf='#7a9a5a')
    S(cv, rect(0.24, 0.40, 0.80, 0.84), vgrad('#f4f0e6', '#c8c0ae', 0.40, 0.84), bv=0.008, gl=0.2, sh=0.4)
    S(cv, poly([(0.20, 0.41), (0.52, 0.28), (0.84, 0.41)]), vgrad('#f4f0e6', '#c8c0ae', 0.28, 0.41), bv=0.01, sh=0.35)
    D(cv, poly([(0.28, 0.40), (0.52, 0.31), (0.76, 0.40)]), '#d8d0c0')
    S(cv, rect(0.22, 0.40, 0.82, 0.44), '#e8e2d4', bv=0.004, sh=0.3)
    D(cv, rect(0.34, 0.48, 0.70, 0.84), '#3a3028', depth=-1)
    for x in (0.40, 0.64):
        column(cv, x, 0.47, 0.84, 0.05)
    S(cv, rect(0.20, 0.84, 0.86, 0.88), '#d8d0c0', bv=0.004, sh=0.35)
    thin(cv, line([(0.80, 0.50), (0.90, 0.50)], mw(0.014, 0.005)), IRON)          # the bronze balance hangs from a bracket
    thin(cv, line([(0.88, 0.50), (0.88, 0.56)], mw(0.008, 0.003)), IRON)
    S(cv, rect(0.78, 0.565, 0.98, 0.58), '#c8963a', bv=0.004, gl=0.8, sh=0.2)
    for x in (0.80, 0.96):
        thin(cv, lines([((x, 0.58), (x - 0.025, 0.66)), ((x, 0.58), (x + 0.025, 0.66))], mw(0.005, 0.002)), '#8a6a2a', sh=0.05)
        S(cv, ell(x, 0.665, 0.035, 0.012) * band(0.66, 9) + ell(x, 0.66, 0.035, 0.022) * band(0.66, 9), '#c8963a', bv=0.006, gl=0.8, sh=0.2)


@building('medieval', 'country', tod='day', ground='#b8a070')
def hz_court_of_piepowder(cv):
    # a fair court: a trestle table under a red awning, the judge with his staff, two merchants and the bale in dispute
    for x in (0.18, 0.82):
        thin(cv, line([(x, 0.86), (x, 0.24)], mw(0.016, 0.006)), '#6a4a2a')
    awning(cv, 0.16, 0.84, 0.18, col='#b8302a', stripe='#f2e6c8', drop=0.10)
    person(cv, 0.50, 0.72, 0.42, d=1, pose='hold', coat='#2a2a3a', legs='#2a2a3a', head='hood', headc='#5a1a1a', weapon_='staff', wang=86)
    S(cv, rect(0.26, 0.56, 0.74, 0.60), '#8a6034', bv=0.006, gl=0.3, sh=0.35)    # the trestle table
    for x in (0.32, 0.68):
        thin(cv, lines([((x - 0.04, 0.72), (x + 0.03, 0.60)), ((x + 0.04, 0.72), (x - 0.03, 0.60))], mw(0.012, 0.005)), '#6a4424')
    S(cv, rect(0.36, 0.53, 0.46, 0.56), '#efe2c0', bv=0.003, sh=0.1)
    bale(cv, 0.50, 0.86, 0.22, 0.10, col='#3a5aa8')
    figure(cv, 0.17, 0.94, 0.42, d=1, pose='point', coat='#8a5a2a', legs='#4a3a2a', hat='hood', hatc='#3a6a3a')
    person(cv, 0.84, 0.94, 0.42, d=-1, pose='raise', coat='#6a2a4a', legs='#3a2a2a', head='cap', headc='#2a2a2a')


@building('industrial', 'interior')
def hz_bargain_basement(cv):
    # a crowded basement sales floor: brick walls, pipes and bare bulbs, racks of coats, a markdown burst without letters
    cv.fill(vgrad('#9a4a36', '#6a3024', 0.0, 0.74))
    cv.over('#4a2018', lines([((-0.3, y), (1.3, y)) for y in np.arange(0.03, 0.74, 0.035)], mw(0.004, 0.0018)) * 0.4)
    cv.over(vgrad('#5a5048', '#2a2420', 0.74, 1.0), band(0.74, 1.02))
    thin(cv, line([(0.0, 0.06), (1.0, 0.06)], mw(0.02, 0.008)), '#5a5e66')
    for x in (0.30, 0.70):
        thin(cv, line([(x, 0.06), (x, 0.12)], mw(0.006, 0.0025)), '#2a2a2a')
        cv.glow(ell(x, 0.14, 0.02), '#ffe8a0', 0.06, 0.9)
        cv.over('#fff8d0', ell(x, 0.14, 0.018))
    S(cv, star(0.50, 0.30, 0.17, 14, 0.72), '#f8d020', bv=0.012, gl=0.4, sh=0.4)    # the markdown burst
    S(cv, line([(0.40, 0.38), (0.60, 0.22)], mw(0.04, 0.016)), '#d8202a', bv=0.006, gl=0.3, sh=0.1)
    pal = ('#2a3a6a', '#7a5a3a', '#3a5a3a', '#6a2a3a', '#4a4a52', '#8a7a5a', '#2a4a7a')
    for row, (y, s) in enumerate(((0.50, 0.15), (0.64, 0.20))):
        thin(cv, line([(0.02, y), (0.98, y)], mw(0.012, 0.005)), '#c8ccd2', sh=0.2)
        for k, x in enumerate(np.arange(0.07 + 0.04 * row, 0.96, s * 0.42)):
            c = pal[(k + row * 3) % len(pal)]
            S(cv, union(poly([(x - s * 0.16, y + s * 0.10), (x + s * 0.16, y + s * 0.10), (x + s * 0.2, y + s * 0.92), (x - s * 0.2, y + s * 0.92)]),
                        poly([(x - s * 0.04, y + 0.004), (x + s * 0.04, y + 0.004), (x + s * 0.16, y + s * 0.12), (x - s * 0.16, y + s * 0.12)])),
                  vgrad(lighten(c, 0.12), darken(c, 0.2), y, y + s), bv=0.006, gl=0.2, sh=0.3)
            if k % 3 == 0:
                D(cv, rect(x - s * 0.05, y + s * 0.2, x + s * 0.05, y + s * 0.32), '#f8d020')


@building('industrial', 'industrial', tod='day')
def hz_catalogue_warehouse(cv):
    brick = '#a8483a'
    b = house(cv, 0.40, 0.70, 0.74, 0.40, wall=brick, roof='sawtooth', roofc='#4a4e56', courses='brick', windows='arched', storeys=3, door=False)
    D(cv, rect(0.62, 0.36, 0.72, 0.46), '#2a1a14', depth=-1)                        # the loading door, a chute down to the van
    S(cv, poly([(0.66, 0.44), (0.72, 0.44), (0.90, 0.66), (0.84, 0.68)]), '#8a8e96', bv=0.006, gl=0.6, sh=0.35)
    for t, k in ((0.25, 0), (0.6, 1)):
        parcel(cv, 0.69 + 0.17 * t, 0.42 + 0.23 * t, 0.07 + 0.01 * k, label=False)
    rails(cv, 0.86, -0.02, 1.02)
    van(cv, 0.84, 0.86, 0.26, col='#7a1e1e')
    for i, x in enumerate((0.10, 0.22, 0.34)):
        parcel(cv, x, 0.80 - (0.05 if i == 1 else 0.0), 0.10, label=True)


@building('atomic', 'lab')
def hz_product_testing_laboratory(cv):
    S(cv, rect(0.04, 0.12, 0.40, 0.44), '#e8ecf0', bv=0.008, sh=0.35)              # the gauge panel
    for x, y in ((0.13, 0.22), (0.31, 0.22), (0.13, 0.36), (0.31, 0.36)):
        S(cv, ell(x, y, 0.06), '#f8f8f4', bv=0.01, gl=0.6, sh=0.2)
        D(cv, ring(x, y, 0.06, 0.06, mw(0.012, 0.005)), '#3a3e46')
        cv.over('#d8302a', line([(x, y), (x + 0.04 * math.cos(-0.6 - x * 3), y + 0.04 * math.sin(-0.6 - x * 3))], mw(0.01, 0.004)))
    thin(cv, line([(0.40, 0.30), (0.50, 0.30), (0.50, 0.40)], mw(0.014, 0.006)), '#2a2a2a', sh=0.2)
    S(cv, rect(0.04, 0.82, 0.96, 0.88), '#9aa4ae', bv=0.006, gl=0.4, sh=0.35)      # the test bench
    S(cv, rrect(0.44, 0.34, 0.84, 0.82, 0.02), vgrad('#ffffff', '#c8ccd0', 0.34, 0.82), bv=0.02, gl=0.6, sh=0.45)   # the washing machine
    D(cv, rect(0.46, 0.36, 0.82, 0.44), '#d8dce0')
    for x in (0.52, 0.60):
        D(cv, ell(x, 0.40, 0.018), '#3a3e46')
    S(cv, ell(0.64, 0.62, 0.13), '#a8b0b8', bv=0.012, gl=0.8, sh=0.3)
    D(cv, ell(0.64, 0.62, 0.10), rgrad(0.61, 0.58, 0.14, '#cfe8f8', '#3a6a9a'), gl=0.9)
    cv.over('#ffffff', arc(0.64, 0.62, 0.07, 0.07, 200, 260, mw(0.012, 0.005)) * 0.7)
    S(cv, rot(rrect(0.08, 0.56, 0.36, 0.82, 0.015), 6, 0.22, 0.69), '#8a6034', bv=0.008, sh=0.4)     # clipboard with a big tick
    S(cv, rot(rect(0.10, 0.59, 0.34, 0.80), 6, 0.22, 0.69), '#f6f4ec', bv=0.004, sh=0, ol=0.3)
    cv.over('#1a9a3a', line([(0.14, 0.70), (0.20, 0.76), (0.31, 0.62)], mw(0.03, 0.012)))


@building('information', 'interior')
def hz_fulfilment_centre(cv):
    cv.fill(vgrad('#c8ccd0', '#8a9096', 0.0, 0.66))
    cv.over(vgrad('#a8a8a4', '#6a6a68', 0.66, 1.0), band(0.66, 1.02))
    for x in np.arange(0.0, 1.05, 0.25):                                            # ceiling lights
        cv.add('#ffffff', ell(x + 0.12, 0.04, 0.08, 0.012) * 0.6)
    for x0 in (0.02, 0.36, 0.70):                                                    # tall racks of shelving, boxes on every shelf
        cv.over('#6a7280', rect(x0, 0.10, x0 + 0.28, 0.62) * 0.35)
        for r in range(4):
            by = 0.13 + r * 0.12
            for c in range(3):
                bx = x0 + 0.015 + c * 0.088
                S(cv, rect(bx + 0.006, by + 0.035 + 0.01 * ((r + c) % 2), bx + 0.072, by + 0.105), vgrad('#d8a868', '#9a6a3a', by, by + 0.1), bv=0.006, gl=0.2, sh=0.25)
            S(cv, rect(x0, by + 0.105, x0 + 0.28, by + 0.118), '#e8a020', bv=0.004, gl=0.4, sh=0.3)
        for x in (x0, x0 + 0.28):
            S(cv, rect(x - 0.008, 0.10, x + 0.008, 0.66), '#3a5a9a', bv=0.004, gl=0.4, sh=0.3)
    for x in (0.16, 0.84):                                                           # orange robots carrying pods
        S(cv, rrect(x - 0.10, 0.66, x + 0.10, 0.74, 0.02), '#f07a1a', bv=0.012, gl=0.6, sh=0.4)
        D(cv, rect(x - 0.08, 0.735, x + 0.08, 0.75), '#2a2a2a')
    S(cv, rect(0.0, 0.84, 1.0, 0.88), '#3a3e46', bv=0.006, gl=0.4, sh=0.35)          # the conveyor
    cv.over('#6a6e76', lines([((x, 0.84), (x, 0.88)) for x in np.arange(0.02, 1.0, 0.04)], mw(0.004, 0.0018)) * 0.6)
    for i, x in enumerate((0.34, 0.50, 0.66)):
        parcel(cv, x, 0.80, 0.11 + 0.02 * (i % 2), label=True)


@building('nanotech', 'habitat')
def hz_habitat_print_shop(cv):
    curved_corridor(cv)
    S(cv, rrect(0.08, 0.20, 0.92, 0.62, 0.03), '#f8f4ec', bv=0.012, gl=0.3, sh=0.35)   # the shop front
    glass = rect(0.12, 0.24, 0.88, 0.56)
    cv.over(vgrad('#2a3a6a', '#16204a', 0.24, 0.56), glass)
    for x in (0.25, 0.50, 0.75):                                                    # three printers with their work
        S(cv, rect(x - 0.09, 0.30, x + 0.09, 0.54), '#e8e4dc', bv=0.008, gl=0.4, sh=0.3)
        D(cv, rect(x - 0.07, 0.34, x + 0.07, 0.50), '#0e1228', depth=-1)
        cv.glow(rect(x - 0.05, 0.47, x + 0.05, 0.50), '#ff9a4a', 0.02, 0.5)
    S(cv, union(rect(0.20, 0.42, 0.30, 0.49), arc(0.31, 0.455, 0.02, 0.025, -90, 90, mw(0.008, 0.003))), '#f08a3a', bv=0.004, gl=0.5, sh=0.1)  # a cup
    S(cv, union(ell(0.50, 0.465, 0.03, 0.025), ell(0.50, 0.425, 0.02), ell(0.485, 0.405, 0.008), ell(0.515, 0.405, 0.008)), '#f0c040', bv=0.004, gl=0.5, sh=0.1)  # a toy bear
    S(cv, union(rect(0.72, 0.44, 0.78, 0.49), poly([(0.70, 0.44), (0.75, 0.40), (0.80, 0.44)])), '#4ac0a0', bv=0.004, gl=0.5, sh=0.1)  # a toy house
    cv.add('#ffffff', glass * blur(poly([(0.12, 0.24), (0.40, 0.24), (0.12, 0.50)]), 0.02) * 0.15)
    S(cv, rect(0.04, 0.62, 0.96, 0.74), vgrad('#f4a060', '#c86a2a', 0.62, 0.74), bv=0.012, gl=0.5, sh=0.4)   # the counter
    S(cv, rect(0.02, 0.60, 0.98, 0.63), '#f8f4ec', bv=0.006, gl=0.5, sh=0.3)


@building('nanotech', 'habitat')
def hz_feedstock_reclamation_plant(cv):
    curved_corridor(cv, wall='#e0e8e0')
    cv.over('#9ab8a0', lines([((0.0, y), (1.0, y - 0.02)) for y in (0.20, 0.36, 0.52)], mw(0.006, 0.0025)) * 0.6)
    S(cv, poly([(0.08, 0.20), (0.44, 0.20), (0.36, 0.42), (0.16, 0.42)]), '#9aa4ae', bv=0.012, gl=0.5, sh=0.4)   # the hopper of scraps
    for i in range(14):
        x, y = 0.12 + 0.30 * cv.rng.random(), 0.16 + 0.06 * cv.rng.random()
        c = ('#e83a3a', '#3a8ae8', '#f0c030', '#40c070', '#f4f4f0')[i % 5]
        S(cv, rot(rect(x - 0.025, y - 0.012, x + 0.025, y + 0.012), 60 * cv.rng.random() - 30, x, y), c, bv=0.004, gl=0.4, sh=0.15)
    S(cv, rrect(0.10, 0.42, 0.62, 0.80, 0.03), vgrad('#c8d0d8', '#6a7480', 0.42, 0.80), bv=0.02, gl=0.6, sh=0.45)   # the grinder / extruder
    S(cv, ell(0.26, 0.60, 0.09), '#4a5058', bv=0.012, gl=0.6, sh=0.2)
    gear(cv, 0.26, 0.60, 0.14, col='#8a929c', teeth=10)
    D(cv, rect(0.42, 0.50, 0.58, 0.58), '#2a3a2a')
    cv.add('#6aff9a', rect(0.44, 0.52, 0.50, 0.56) * 0.7)
    S(cv, rect(0.62, 0.58, 0.70, 0.62), '#6a7480', bv=0.004, sh=0.2)
    thin(cv, line(bez((0.70, 0.60), (0.76, 0.58), (0.78, 0.50), 10), mw(0.014, 0.006)), '#3ab07a', sh=0.1)
    S(cv, ell(0.80, 0.60, 0.12), '#3a4048', bv=0.012, gl=0.5, sh=0.4)                # the spool of filament
    S(cv, ell(0.80, 0.60, 0.10), '#3ab07a', bv=0.02, gl=0.5, sh=0)
    cv.over('#2a8a5a', ring(0.80, 0.60, 0.07, 0.07, mw(0.006, 0.003)))
    S(cv, ell(0.80, 0.60, 0.03), '#c8ccd2', bv=0.006, gl=0.6, sh=0.1)
    S(cv, rect(0.06, 0.80, 0.94, 0.86), '#6a7480', bv=0.006, sh=0.35)


# ===================================================================================== wonders
def _trajan_forum(cv):
    for x, h in ((-0.20, 0.10), (-0.15, 0.12), (-0.11, 0.09)):
        amphora(cv, x, 0.93, h)
    for i, x in enumerate((1.04, 1.10)):
        S(cv, rrect(x - 0.03, 0.88 - 0.04 * i, x + 0.05, 0.92 - 0.04 * i, 0.01), ('#c8282a', '#2a6ac8')[i], bv=0.006, sh=0.3)
    S(cv, union(ell(1.20, 0.90, 0.05, 0.03), rect(1.15, 0.90, 1.25, 0.94)), '#a87a3a', bv=0.006, sh=0.3)
    S(cv, union(*[ell(1.18 + 0.02 * k, 0.88, 0.015) for k in range(4)]), '#e8a020', bv=0.004, gl=0.5, sh=0.1)
    for x, c in ((-0.04, '#f2ede0'), (1.0, '#e8e0cc')):
        figure(cv, x, 0.97, 0.24, d=1 if x < 0.5 else -1, pose='walk', coat=c, robe=c, hat='hair')


@wonder('classical', 'town', flank=['columns'], people='none', splash=_trajan_forum, tod='day')
def hz_trajans_market(cv):
    brick, trav = '#b8583a', '#efe4c8'
    hill = poly([(lx(-0.02), 0.20), (0.30, 0.16), (0.70, 0.14), (rx_(-0.02), 0.18), (rx_(-0.02), 0.60), (lx(-0.02), 0.60)])
    S(cv, hill, vgrad('#7a8a4a', '#4a5a2a', 0.14, 0.6), bv=0.02, sh=0.2)            # the Quirinal slope
    for x in ((0.14, 0.88) if ICON else (-0.15, 0.14, 0.88, 1.15)):
        K.tree(cv, x, 0.22, 0.12, kind='pine', leaf='#2f5a2c')
    # the Torre delle Milizie behind (a medieval brick tower) and the block of the Great Hall on the slope
    S(cv, union(rect(0.72, 0.03, 0.88, 0.40), *[rect(0.72 + k * 0.04, 0.005, 0.72 + k * 0.04 + 0.022, 0.04) for k in range(4)]), vgrad('#c06a48', '#8a4a32', 0.02, 0.40), bv=0.01, sh=0.35)
    D(cv, union(rect(0.72, 0.16, 0.88, 0.18), rect(0.78, 0.07, 0.82, 0.12)), '#7a3a24')
    S(cv, rect(0.24, 0.17, 0.66, 0.36), vgrad('#c8684a', '#8a4430', 0.17, 0.36), bv=0.008, gl=0.15, sh=0.35)
    S(cv, union(ell(0.45, 0.18, 0.21, 0.05) * band(-9, 0.18), rect(0.24, 0.17, 0.66, 0.19)), '#a85a3a', bv=0.008, sh=0.3)
    D(cv, union(*[rarch(x, 0.24, 0.026, 0.31) for x in np.arange(0.28, 0.65, 0.054)]), '#3a2018', depth=-1)
    # the hemicycle: a terrace storey set back, the arched storey with pilasters and pediments, the shops below
    th = np.linspace(-1.2, 1.2, 120)

    def edge(y, a, r=0.46):
        # art fix pass: the hemicycle is CONCAVE - seen from the forum its ends come toward the viewer and sit lower,
        # its middle recedes (it read as the convex outside of an amphitheatre)
        return [(0.5 + r * math.sin(t), y + a * (1 - math.cos(t))) for t in th]
    S(cv, poly(edge(0.36, 0.05, 0.40) + edge(0.46, 0.05, 0.40)[::-1]), vgrad('#c06a4a', '#8a4632', 0.32, 0.46), bv=0.008, sh=0.3)
    tiers = ((0.44, 0.65, 0.06), (0.65, 0.88, 0.07))
    for i, (y0, y1, a) in enumerate(tiers):
        m = poly(edge(y0, a) + edge(y1, a)[::-1])
        S(cv, m, vgrad(lighten(brick, 0.1), darken(brick, 0.22), y0 - a, y1), bv=0.008, gl=0.15, sh=0.35)
        S(cv, poly(edge(y0 - 0.008, a) + edge(y0 + 0.014, a)[::-1]), trav, bv=0.004, gl=0.2, sh=0.25)
        n = (9, 11)[i]
        for k in range(n):
            t = -1.1 + 2.2 * (k + 0.5) / n
            x = 0.5 + 0.46 * math.sin(t)
            fy = lambda y: y + a * (1 - math.cos(t))
            w = (0.060, 0.050)[i] * math.cos(t) ** 0.8
            if i == 0:
                D(cv, union(rect(x + w * 0.62, fy(y0 + 0.03), x + w * 0.80, fy(y1 - 0.01)), rect(x - w * 0.80, fy(y0 + 0.03), x - w * 0.62, fy(y1 - 0.01))), lighten(brick, 0.12))
                D(cv, rarch(x, fy(y0 + 0.09), w, fy(y1 - 0.02)), '#3a2018', depth=-1)
                if k % 2:
                    D(cv, poly([(x - w * 0.8, fy(y0 + 0.065)), (x, fy(y0 + 0.035)), (x + w * 0.8, fy(y0 + 0.065))]), trav)
                else:
                    D(cv, ell(x, fy(y0 + 0.065), w * 0.8, 0.02) * band(-9, fy(y0 + 0.065)), trav)
            else:
                D(cv, rect(x - w * 0.62, fy(y0 + 0.05), x + w * 0.62, fy(y1)), trav)
                D(cv, rect(x - w * 0.5, fy(y0 + 0.07), x + w * 0.5, fy(y1)), '#2a1812', depth=-1)
    for k in (-1, 1):                                                                   # the end halls
        x = 0.5 + k * 0.47
        S(cv, rect(x - 0.05, 0.40, x + 0.05, 0.88), vgrad('#c8684a', '#8a4430', 0.40, 0.88), bv=0.008, sh=0.35)
        S(cv, ell(x, 0.40, 0.05, 0.035) * band(-9, 0.40), '#a85a3a', bv=0.006, sh=0.3)
        D(cv, rarch(x, 0.56, 0.04, 0.84), '#3a2018', depth=-1)
    cv.over('#d8ccb0', poly(edge(0.88, 0.07)[::-1] + [(rx_(-0.02), 0.90), (rx_(-0.02), 1.02), (lx(-0.02), 1.02), (lx(-0.02), 0.90)]))   # the forum pavement


def _depot_street(cv):
    for x, c, h in ((-0.18, '#5a2a4a', 'bonnet'), (-0.09, '#1a1a1e', 'top'), (1.06, '#2a3a5a', 'bonnet'), (1.16, '#1a1a1e', 'top')):
        if h == 'bonnet':
            figure(cv, x, 0.96, 0.24, d=1 if x < 0.5 else -1, pose='walk', coat=c, robe=c, hat=h, hatc='#c8a070')
        else:
            figure(cv, x, 0.96, 0.25, d=1 if x < 0.5 else -1, pose='walk', coat=c, legs='#2a2a2e', hat=h)


@wonder('industrial', 'city', people='none', splash=_depot_street, tod='day')
def hz_wanamakers_grand_depot(cv):
    brick, cream = '#a8483a', '#f2e6cc'
    S(cv, rect(lx(0.04), 0.40, rx_(0.04), 0.86), vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.40, 0.86), bv=0.008, gl=0.15, sh=0.4)   # the long hall
    S(cv, rect(lx(0.02), 0.37, rx_(0.02), 0.41), cream, bv=0.004, sh=0.3)
    xs = np.arange(0.11, 0.92, 0.112) if ICON else np.arange(XMIN - 0.02, XMAX + 0.05, 0.112)
    for x in xs:                                                                       # striped horseshoe arches
        hole = horseshoe(x, 0.56, 0.08, 0.86)
        S(cv, horseshoe(x, 0.56, 0.11, 0.86), cream, bv=0.006, gl=0.2, sh=0.25)
        for a in np.arange(180, 361, 30):
            cv.over('#b83a2a', pie(x, 0.56, 0.058, a, a + 15) * sub(horseshoe(x, 0.56, 0.11, 0.86), hole))
        D(cv, hole, vgrad('#ffe0a0', '#c88a3a', 0.5, 0.86), depth=-1)
    for x in ((0.12, 0.88) if ICON else (-0.10, 0.12, 0.88, 1.10)):                   # corner towers with small domes
        S(cv, rect(x - 0.07, 0.24, x + 0.07, 0.86), vgrad(lighten(brick, 0.1), darken(brick, 0.22), 0.24, 0.86), bv=0.008, sh=0.4)
        cv.over(cream, union(*[rect(x - 0.07, y, x + 0.07, y + 0.015) for y in np.arange(0.27, 0.80, 0.06)]) * 0.9)
        S(cv, union(ell(x, 0.24, 0.07, 0.09) * band(-9, 0.245), poly([(x - 0.02, 0.17), (x, 0.11), (x + 0.02, 0.17)])), vgrad('#f4d070', '#a8741a', 0.11, 0.24), bv=0.012, gl=0.8, sh=0.3)
    S(cv, union(ell(0.5, 0.36, 0.14, 0.13) * band(-9, 0.37), rect(0.37, 0.34, 0.63, 0.40)), vgrad('#f4d070', '#a8741a', 0.22, 0.4), bv=0.016, gl=0.8, sh=0.35)   # the centre dome
    thin(cv, line([(0.5, 0.23), (0.5, 0.16)], mw(0.012, 0.005)), GOLD)


def _ladies_mile_street(cv):
    for x0, x1 in ((L0, 0.02), (0.98, L1)):                                            # the elevated railway crossing beyond, between the side blocks
        S(cv, rect(x0, 0.44, x1, 0.50), '#4a4e56', bv=0.006, sh=0.3)
        for x in np.arange(x0 + 0.03, x1 - 0.02, 0.10):
            S(cv, rect(x, 0.50, x + 0.018, 0.86), '#4a4e56', bv=0.004, sh=0.2)
        S(cv, rect(x0 + 0.02, 0.38, x0 + 0.20, 0.44), '#6a3a2a', bv=0.006, sh=0.3)
        for k in range(3):
            D(cv, rect(x0 + 0.04 + 0.05 * k, 0.395, x0 + 0.07 + 0.05 * k, 0.42), '#ffe0a0')
    for k, x in enumerate((-0.16, 1.14)):                                              # a carriage and a horse car
        horse(cv, x + 0.06 * (1 if k == 0 else -1), 0.95, 0.12, d=1 if k == 0 else -1, col='#5a3a22', legs='trot')
        S(cv, rrect(x - 0.08 * (1 if k == 0 else -1) - 0.06, 0.80, x - 0.08 * (1 if k == 0 else -1) + 0.06, 0.90, 0.02), '#2a3a2a' if k == 0 else '#8a2a24', bv=0.008, gl=0.4, sh=0.35)
        wheel(cv, x - 0.08 * (1 if k == 0 else -1), 0.92, 0.035, col='#2a2a2a', spokes=8)
    for x, c in ((-0.04, '#5a2a4a'), (1.03, '#2a4a5a')):
        figure(cv, x, 0.98, 0.22, d=1 if x < 0.5 else -1, pose='walk', coat=c, robe=c, hat='bonnet')


@wonder('industrial', 'city', national=True, people='none', splash=_ladies_mile_street, tod='day')
def hz_capstone_bazaar(cv):
    iron, stone = '#f2f0ea', '#a8a49c'
    # the corner: two cast-iron store palaces meeting at an angle, tall arched windows, striped green awnings
    def front(x0, x1, y_top, skew, col):
        m = poly([(x0, y_top), (x1, y_top + skew), (x1, 0.88 + skew * 0.3), (x0, 0.88)])
        S(cv, m, vgrad(lighten(col, 0.04), darken(col, 0.2), y_top, 0.88), bv=0.008, gl=0.2, sh=0.4)
        n = max(2, int(abs(x1 - x0) / 0.075))
        for r in range(4):
            for c in range(n):
                t = (c + 0.5) / n
                x = x0 + (x1 - x0) * t
                y = y_top + skew * t + 0.06 + r * 0.14
                w = abs(x1 - x0) / n * 0.55
                D(cv, union(rect(x - w / 2, y + w / 2, x + w / 2, y + 0.10), ell(x, y + w / 2, w / 2)), '#2a3440', depth=-1)
                cv.add('#9ac8e8', rect(x - w / 2, y + w / 2, x - w * 0.1, y + 0.10) * 0.15)
        cv.over(darken(col, 0.25), lines([((x0 + (x1 - x0) * (c / n), y_top + skew * c / n), (x0 + (x1 - x0) * (c / n), 0.88 + skew * 0.3 * c / n)) for c in range(1, n)], mw(0.008, 0.003)) * m * 0.6)
        S(cv, poly([(x0 - 0.01, y_top - 0.02), (x1 + 0.01, y_top + skew - 0.02), (x1 + 0.01, y_top + skew + 0.01), (x0 - 0.01, y_top + 0.01)]), lighten(col, 0.1), bv=0.004, sh=0.3)
    if not ICON:
        front(XMIN - 0.06, 0.10, 0.16, 0.0, stone)
        front(0.90, XMAX + 0.06, 0.14, 0.04, iron)
    front(0.10, 0.52, 0.10, 0.06, iron)
    front(0.52, 0.90, 0.16, -0.04, stone)
    S(cv, union(rect(0.47, 0.06, 0.57, 0.18), ell(0.52, 0.06, 0.05, 0.05)), '#5a6a7a', bv=0.01, gl=0.6, sh=0.3)       # the corner cupola
    for (x0, x1, y) in ((0.12, 0.50, 0.70), (0.54, 0.88, 0.70)):
        awning(cv, x0, x1, y, col='#2a7a4a', stripe='#f2ede0', drop=0.07)
    cv.over('#7a7a78', band(0.88, 1.02))


def _flannel_station(cv):
    rails(cv, 0.90, L0, 0.05)
    K.puff(cv, -0.16, 0.56, 0.08, 5)
    S(cv, union(rect(-0.24, 0.72, -0.06, 0.86), rect(-0.10, 0.62, -0.04, 0.72)), '#1e2a1e', bv=0.008, gl=0.4, sh=0.35)   # the locomotive
    S(cv, rect(-0.20, 0.60, -0.17, 0.72), '#1e1e1e', bv=0.004, sh=0.2)
    for x in (-0.21, -0.14, -0.08):
        wheel(cv, x, 0.875, 0.025, col='#a8281e', spokes=6)
    for x in (1.04, 1.16):
        P = figure(cv, x, 0.96, 0.22, d=-1, pose='push', coat='#4a3a2a', legs='#3a3430', hat='cap')
        for k in range(2):
            parcel(cv, x - 0.08, 0.90 - 0.04 * k, 0.05, label=False)
        S(cv, rect(x - 0.12, 0.92, x - 0.03, 0.93), '#6a4a2a', bv=0.003, sh=0.2)
    for i in range(3):
        S(cv, rrect(0.96 + 0.0, 0.80 - 0.04 * i, 1.02, 0.84 - 0.04 * i, 0.01), '#e8e0cc', bv=0.006, sh=0.3)


@wonder('industrial', 'country', people='none', splash=_flannel_station, tod='day', ground='#5a8a3a')
def hz_royal_welsh_warehouse(cv):
    brick, slate = '#b04a36', '#4a5058'
    for x in ((0.06, 0.94) if ICON else (-0.18, 0.06, 0.94, 1.18)):                    # slate roofs of the town around it
        house(cv, x, 0.86, 0.16, 0.16, wall='#c8b8a0', roof='gable', roofc=slate, windows='rows', door=False)
    b = house(cv, 0.50, 0.88, 0.64, 0.52, wall=brick, roof='gable', roofc=slate, rh=0.18, courses='brick', windows='arched', storeys=4, door=True, eaves=0.01)
    S(cv, ell(0.50, 0.29, 0.055), '#f4f0e6', bv=0.01, gl=0.4, sh=0.3)                 # the clock in the gable
    D(cv, ring(0.50, 0.29, 0.055, 0.055, mw(0.01, 0.004)), '#3a3a3a')
    cv.over('#1a1a1a', lines([((0.50, 0.29), (0.50, 0.255)), ((0.50, 0.29), (0.525, 0.30))], mw(0.008, 0.003)))
    D(cv, union(*[rect(x - 0.01, b['top'], x + 0.01, 0.88) for x in (0.19, 0.81)]), lighten(brick, 0.12))


def minitel(cv, cx, cy, s):
    """the terminal: beige case, screen of block graphics, the keyboard folded down in front"""
    S(cv, poly([(cx - s * 0.40, cy + s * 0.30), (cx + s * 0.40, cy + s * 0.30), (cx + s * 0.36, cy - s * 0.42), (cx - s * 0.36, cy - s * 0.42)]),
      vgrad('#f2e8cc', '#b8a880', cy - s * 0.42, cy + s * 0.3), bv=s * 0.04, gl=0.4, sh=0.45)
    scr = rrect(cx - s * 0.28, cy - s * 0.34, cx + s * 0.28, cy + s * 0.12, s * 0.04)
    S(cv, scr, '#0a1430', bv=s * 0.02, gl=0.6, sh=0, ol=0.6)
    cols = ('#3a8aff', '#ff4a4a', '#f0e040', '#4ae07a', '#ff8ad8', '#4ae0e0', '#ffffff')
    for r in range(5):
        for c in range(7):
            if (r * 5 + c * 3) % 4 == 0:
                continue
            x0, y0 = cx - s * 0.24 + c * s * 0.068, cy - s * 0.30 + r * s * 0.08
            cv.over(cols[(r + 2 * c) % 7], rect(x0, y0, x0 + s * 0.058, y0 + s * 0.05) * (0.95 if r != 2 else 0.6))
    cv.glow(scr, '#4a8aff', s * 0.05, 0.4)
    kb = poly([(cx - s * 0.40, cy + s * 0.30), (cx + s * 0.40, cy + s * 0.30), (cx + s * 0.50, cy + s * 0.46), (cx - s * 0.50, cy + s * 0.46)])
    S(cv, kb, vgrad('#e8dcc0', '#a8987a', cy + s * 0.3, cy + s * 0.46), bv=s * 0.02, gl=0.3, sh=0.4)
    for r in range(3):
        y = cy + s * (0.33 + 0.045 * r)
        w = s * (0.40 + 0.03 * r)
        D(cv, union(*[rect(cx - w + k * w * 2 / 12 + s * 0.006, y, cx - w + (k + 1) * w * 2 / 12 - s * 0.006, y + s * 0.03) for k in range(12)]), '#5a5448', bv=0.002)


@wonder('information', 'interior', people='none', tod='night')
def hz_minitel(cv):
    if ICON:
        cv.fill(vgrad('#4a3a5a', '#1e1830', 0.0, 1.0))
        cv.add('#ffcc80', blur(ell(0.2, 0.2, 0.4, 0.3), 0.08) * 0.3)
        S(cv, rect(-0.1, 0.80, 1.1, 1.1), vgrad('#a87a4a', '#5a3a22', 0.80, 1.0), bv=0.008, sh=0.3)
        minitel(cv, 0.50, 0.50, 0.80)
        return
    # the splash: a family kitchen at evening; the window shows the exchange's lights and a train on a viaduct
    cv.fill(vgrad('#e8c890', '#a8804a', 0.0, 0.74))
    cv.over(vgrad('#8a6a4a', '#4a3424', 0.74, 1.0), band(0.74, 1.02))
    win = rect(0.80, 0.10, 1.20, 0.52)
    cv.over(vgrad('#1a1440', '#4a3070', 0.10, 0.52), win)
    K.stars(cv, 10, region=lambda x, y: 0.80 < x < 1.2 and y < 0.3)
    cv.over('#141024', union(rect(0.82, 0.36, 0.94, 0.52), rect(0.96, 0.30, 1.06, 0.52)) * win)
    cv.add('#ffd070', union(*[rect(x, y, x + 0.012, y + 0.012) for x in np.arange(0.84, 1.05, 0.03) for y in (0.34, 0.40, 0.46)]) * win * 0.9)
    via = union(rect(0.80, 0.30, 1.20, 0.32), *[sub(rect(x, 0.32, x + 0.06, 0.52), ell(x + 0.03, 0.40, 0.022, 0.05)) for x in np.arange(0.80, 1.2, 0.06)])
    cv.over('#2a2244', via * win)
    cv.add('#ffe8a0', union(*[rect(x, 0.285, x + 0.025, 0.298) for x in np.arange(1.02, 1.18, 0.035)]) * win)
    D(cv, union(sub(rect(0.79, 0.09, 1.21, 0.53), win), rect(0.995, 0.10, 1.005, 0.52)), '#f2ede0')
    cv.add('#ffcc80', blur(ell(0.30, 0.0, 0.3, 0.2), 0.06) * 0.6)                      # the lamp over the table
    S(cv, union(ell(0.30, 0.10, 0.10, 0.05) * band(-9, 0.10), rect(0.29, -0.1, 0.31, 0.06)), '#c84a2a', bv=0.008, gl=0.5, sh=0.3)
    S(cv, rect(-0.10, 0.70, 0.90, 0.76), '#c89a5a', bv=0.008, gl=0.3, sh=0.4)          # the table
    for x in (-0.06, 0.86):
        S(cv, rect(x - 0.015, 0.76, x + 0.015, 0.98), '#8a6034', bv=0.004, sh=0.3)
    minitel(cv, 0.38, 0.57, 0.26)
    figure(cv, 0.12, 0.96, 0.26, d=1, pose='sit', coat='#d84a6a', legs='#2a3a6a', hat='long', hatc='#4a2a1a')       # the girl types
    figure(cv, 0.62, 0.96, 0.36, d=-1, pose='stand', coat='#3a5a8a', legs='#3a3a40', hat='hair')
    figure(cv, -0.10, 0.96, 0.34, d=1, pose='stand', coat='#8a4a3a', robe='#6a3a4a', hat='bun')
    vase(cv, 0.72, 0.66, 0.08, col='#f2ede0', deco='#2a4aa8', kind='bowl')


@unit('town', 'classical', tod='noon')
def hz_market_inspectors(cv):
    # a muhtasib-like inspector with staff and small balance at a baker's stall; his assistant with a ledger behind
    S(cv, rect(0.58, 0.62, 0.96, 0.70), '#8a6034', bv=0.006, gl=0.3, sh=0.35)
    S(cv, rect(0.60, 0.70, 0.94, 0.90), '#6a4424', bv=0.006, sh=0.3)
    for i, x in enumerate((0.64, 0.74, 0.84, 0.92, 0.69, 0.79, 0.89)):
        loaf(cv, x, 0.60 - (0.035 if i > 3 else 0.0), 0.045)
    awning(cv, 0.56, 0.98, 0.30, col='#2a3a8a', stripe='#e8dcc0', drop=0.08)
    person(cv, 0.22, 0.92, 0.42, d=1, pose='stand', coat='#3a4a7a', legs='#3a3430', head='hair')                       # the assistant
    S(cv, rect(0.24, 0.66, 0.32, 0.74), '#7a2a1a', bv=0.004, sh=0.2)
    P = person(cv, 0.44, 0.94, 0.66, d=1, pose='hold', coat='#2a2a6a', legs='#2a2a40', head='turban', headc='#e8dcc0', weapon_='staff', wang=88)
    hx, hy = P['a2'][1]
    scales(cv, hx + 0.08, hy + 0.02, 0.14, col='#c8963a')


@unit('mountain', 'medieval', tod='day')
def hz_fair_convoy(cv):
    # a covered wagon behind, a loaded pack mule in front, an armed rider on the far side
    S(cv, poly([(0.0, 0.88), (1.0, 0.80), (1.0, 0.96), (0.0, 0.98)]), '#a89a7a', bv=0.006, sh=0.2)                    # the road
    S(cv, union(ell(0.66, 0.50, 0.24, 0.14) * band(-9, 0.52), rect(0.42, 0.50, 0.90, 0.66)), vgrad('#f4ecd8', '#c8b898', 0.36, 0.66), bv=0.02, gl=0.3, sh=0.35)
    cv.over('#a8987a', lines([((x, 0.40), (x, 0.66)) for x in (0.54, 0.66, 0.78)], mw(0.008, 0.003)) * 0.6)
    S(cv, rect(0.42, 0.64, 0.92, 0.72), '#6a4424', bv=0.006, sh=0.3)
    for x in (0.50, 0.84):
        wheel(cv, x, 0.76, 0.065, col='#5a3a20', spokes=8)
    person(cv, 0.86, 0.93, 0.42, d=-1, pose='hold', coat='#5a5a62', legs='#3a3430', head='kettle', weapon_='spear', wang=80)
    A = horse(cv, 0.34, 0.92, 0.34, d=-1, kind='mule', col='#6a5040', legs='walk')
    bx, by = A['back']
    for k in (-1, 1):
        bale(cv, bx + k * 0.06, by - 0.03, 0.12, 0.10, col='#b83a2a')
    bale(cv, bx, by - 0.10, 0.14, 0.08, col='#c8a050')


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rb')
