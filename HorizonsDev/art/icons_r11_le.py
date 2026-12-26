"""Round 11 "Grandeur" - thread LE "the Ledger" (price theory, political arithmetic, national accounts, game theory,
mechanism design, natural-capital accounts): 9 buildings, 4 World Wonders, 1 capstone National Wonder (icon +
splash).  Painter r11-art-b6, 2026-11-28.  Requests: staging/LE/art_LE.tsv (tech icons are another painter's),
facts: staging/LE/notes_LE.md.

    python icons_r11_le.py [ids] [--procs 4]                        -> art/out/r11_le/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_le.py; Remove-Item Env:PAINT_MODE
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
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'write': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.14, 0.82), (0.26, 0.92)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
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
    seat = pose in ('sit', 'kneel')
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


def print_lines(cv, x0, x1, y0, y1, rows, col='#2a2420', w=None, ragged=0.35, rng=None, cols=1, gap=0.03):
    """rows of print as broken dashes (never letters) in one or more columns"""
    rng = rng or np.random.default_rng(int(x0 * 997 + y0 * 131))
    segs = []
    cw = (x1 - x0 - gap * (cols - 1)) / cols
    for c in range(cols):
        cx0 = x0 + c * (cw + gap)
        for i in range(rows):
            y = y0 + (y1 - y0) * (i + 0.5) / rows
            x = cx0
            end = cx0 + cw * (1 - ragged * rng.random())
            while x < end:
                L = cw * (0.12 + 0.22 * rng.random())
                segs.append(((x, y), (min(x + L, end), y)))
                x += L + cw * 0.05
    cv.over(col, lines(segs, w or mw(0.008, 0.003)) * 0.85)


def tome(cv, x0, x1, y, h, cover='#2a5a3a', pages='#f2e8cf', band_=GOLD):
    """a bound volume lying flat, spine to the viewer"""
    S(cv, rect(x0, y - h, x1, y), vgrad(lighten(cover, 0.15), darken(cover, 0.3), y - h, y), bv=h * 0.3, gl=0.4, sh=0.35)
    D(cv, rect(x0 + (x1 - x0) * 0.04, y - h * 0.82, x1 - (x1 - x0) * 0.04, y - h * 0.18), pages, ol=0.2)
    D(cv, union(rect(x0 + (x1 - x0) * 0.18, y - h, x0 + (x1 - x0) * 0.22, y), rect(x1 - (x1 - x0) * 0.22, y - h, x1 - (x1 - x0) * 0.18, y)), band_)


def leaded(cv, m, col='#2a2e36', lead='#8a8e94', lit=False):
    """a window with diamond leading"""
    D(cv, m, col if not lit else '#ffd88a', depth=-1)
    if lit:
        cv.glow(m, '#ffcc66', 0.02, 0.4)
    segs = [((x, -0.2), (x + 1.2, 1.0)) for x in np.arange(-1.2, 1.2, 0.03)] + [((x, -0.2), (x - 1.2, 1.0)) for x in np.arange(0.0, 2.4, 0.03)]
    cv.over(lead, lines(segs, mw(0.004, 0.0015)) * m * 0.6)


# ===================================================================================== Medieval / Renaissance
@building('medieval', 'interior')
def hz_price_current_office(cv):
    oak = '#8a5a30'
    S(cv, rect(0.08, 0.08, 0.92, 0.80), vgrad(lighten(oak, 0.1), darken(oak, 0.25), 0.08, 0.80), bv=0.012, gl=0.3, sh=0.45)   # the oak board
    cv.over(darken(oak, 0.3), lines([((0.08, y), (0.92, y)) for y in (0.26, 0.46, 0.64)], mw(0.006, 0.0025)) * 0.4)
    sheet = rect(0.18, 0.12, 0.70, 0.74)
    S(cv, sheet, vgrad('#f6eed8', '#dccfa8', 0.12, 0.74), bv=0.006, gl=0.2, sh=0.4, ol=0.4)                  # the printed price current
    D(cv, rect(0.24, 0.16, 0.64, 0.22), '#2a2420', ol=0)
    cv.over('#f6eed8', lines([((0.28 + 0.06 * i, 0.19), (0.31 + 0.06 * i, 0.19)) for i in range(6)], mw(0.008, 0.003)))
    cv.over('#2a2420', line([(0.22, 0.25), (0.66, 0.25)], mw(0.006, 0.0025)))
    print_lines(cv, 0.22, 0.42, 0.28, 0.70, 11, ragged=0.4)
    print_lines(cv, 0.50, 0.66, 0.28, 0.70, 11, ragged=0.15)
    cv.over('#2a2420', line([(0.46, 0.27), (0.46, 0.71)], mw(0.005, 0.002)) * 0.7)
    for (x, y) in ((0.20, 0.14), (0.68, 0.14), (0.20, 0.72), (0.68, 0.72)):
        S(cv, ell(x, y, 0.014), '#b8b0a0', bv=0.004, gl=0.7, sh=0.2)
    S(cv, rect(0.04, 0.80, 0.96, 0.85), '#6a4424', bv=0.006, gl=0.3, sh=0.4)                 # ledge with inkwell and quill
    S(cv, union(ell(0.82, 0.78, 0.06, 0.025), rect(0.76, 0.70, 0.88, 0.78), ell(0.82, 0.70, 0.06, 0.02)), '#2a2a30', bv=0.012, gl=0.7, sh=0.35)
    quill(cv, 0.82, 0.52, 0.42, ang=-62, ink=False)


@wonder('medieval', 'town', tod='day', people='none', ground='#c8a870', flank='columns')
def hz_school_of_salamanca(cv):
    sand = '#e0b06a'
    S(cv, rect(xl(0.0), 0.20, xr(0.0), 0.88), vgrad(lighten(sand, 0.05), darken(sand, 0.2), 0.2, 0.88), bv=0.008, gl=0.1, sh=0.3)   # the plain wall
    fr = rect(0.18, 0.08, 0.82, 0.88)                                                       # the carved frontispiece
    S(cv, fr, vgrad(lighten(sand, 0.15), darken(sand, 0.15), 0.08, 0.88), bv=0.01, gl=0.25, sh=0.45)
    tex = noise(cv.rng, 60, 2)
    cv.over(darken(sand, 0.4), np.clip((tex - 0.55) * 4, 0, 1) * fr * rect(0.2, 0.10, 0.8, 0.60) * 0.55)
    for y in (0.24, 0.42, 0.60):                                                            # cornices between the tiers
        S(cv, rect(0.16, y - 0.012, 0.84, y + 0.012), lighten(sand, 0.15), bv=0.006, gl=0.4, sh=0.3)
    for x in (0.30, 0.43, 0.57, 0.70):                                                      # pilasters
        S(cv, rect(x - 0.012, 0.10, x + 0.012, 0.60), lighten(sand, 0.08), bv=0.005, gl=0.3, sh=0.25)
    for (x0, x1, y0, y1) in ((0.20, 0.29, 0.26, 0.40), (0.71, 0.80, 0.26, 0.40), (0.20, 0.29, 0.44, 0.58), (0.71, 0.80, 0.44, 0.58), (0.31, 0.42, 0.44, 0.58), (0.58, 0.69, 0.44, 0.58)):
        D(cv, rrect(x0 + 0.01, y0 + 0.01, x1 - 0.01, y1 - 0.01, 0.01), darken(sand, 0.25), depth=-1)
        cv.over(darken(sand, 0.5), ell((x0 + x1) / 2, (y0 + y1) / 2, 0.022, 0.03) * 0.5)
    S(cv, ell(0.5, 0.33, 0.075), rgrad(0.48, 0.31, 0.10, lighten(sand, 0.25), darken(sand, 0.3)), bv=0.02, gl=0.4, sh=0.3)   # the round medallion
    D(cv, ring(0.5, 0.33, 0.075, 0.075, mw(0.012, 0.005)), darken(sand, 0.3))
    D(cv, union(ell(0.48, 0.32, 0.02, 0.025), ell(0.52, 0.32, 0.02, 0.025)), darken(sand, 0.25))
    S(cv, union(rect(0.44, 0.03, 0.56, 0.10), ell(0.5, 0.03, 0.06, 0.03)), lighten(sand, 0.1), bv=0.01, gl=0.3, sh=0.3)    # the crest
    for x in (0.36, 0.64):                                                                  # the twin portals
        D(cv, union(rect(x - 0.08, 0.70, x + 0.08, 0.88), ell(x, 0.70, 0.08, 0.06)), '#3a2614', depth=-1)
    S(cv, rect(0.48, 0.64, 0.52, 0.88), lighten(sand, 0.08), bv=0.006, sh=0.3)
    if not ICON:                                                                            # the courtyard arcades either side
        for x in list(np.arange(XMIN + 0.04, 0.12, 0.12)) + list(np.arange(0.92, XMAX, 0.12)):
            D(cv, union(rect(x - 0.045, 0.66, x + 0.045, 0.88), ell(x, 0.66, 0.045)), '#5a3c1e', depth=-1)
        S(cv, rect(XMIN - 0.05, 0.56, 0.16, 0.59), lighten(sand, 0.1), bv=0.004, sh=0.3)
        S(cv, rect(0.84, 0.56, XMAX + 0.05, 0.59), lighten(sand, 0.1), bv=0.004, sh=0.3)
    if not ICON:                                                                            # friars and students arguing in pairs
        for (x, d, robe, hat) in ((-0.16, 1, '#1a1a1e', 'hood'), (-0.06, -1, '#f2efe6', 'hood'), (1.06, 1, '#1a1a1e', 'skull'), (1.17, -1, '#2a2a3a', 'hood')):
            P = figure(cv, x, 0.96, 0.30, d=d, pose='point' if d > 0 else 'stand', coat=robe if robe != '#f2efe6' else '#1a1a1e', robe=robe, hat=hat,
                       hatc='#1a1a1e' if robe != '#f2efe6' else '#f2efe6')
        S(cv, ell(-0.08, 0.78, 0.012), '#d8dce4', bv=0.004, gl=0.9, sh=0.2)
        book(cv, 1.12, 0.78, 0.07, cover='#6a2a1a', open_=True)


@building('renaissance', 'interior')
def hz_statistical_table_office(cv):
    oak = '#7a4e2a'
    S(cv, rect(0.12, 0.06, 0.88, 0.80), vgrad(lighten(oak, 0.1), darken(oak, 0.25), 0.06, 0.8), bv=0.012, gl=0.3, sh=0.45)   # the tall cabinet
    S(cv, poly([(0.08, 0.07), (0.5, 0.02), (0.92, 0.07)]), darken(oak, 0.1), bv=0.006, sh=0.3)
    for r in range(5):
        for c in range(5):
            x0, y0 = 0.16 + c * 0.142, 0.10 + r * 0.115
            D(cv, rect(x0, y0, x0 + 0.13, y0 + 0.10), '#24160c', depth=-1)
            if (r * 2 + c * 3) % 5 == 1:
                continue
            n = 2 if (r + c) % 2 else 3
            for k in range(n):
                rx = x0 + 0.065 + (k - (n - 1) / 2) * 0.04
                ry = y0 + 0.068 - (0.02 if k == 1 and n == 3 else 0)
                S(cv, ell(rx, ry, 0.022), '#f2e8cf', bv=0.006, gl=0.3, sh=0.15, ol=0.4)
                cv.over('#a8946a', arc(rx, ry, 0.012, 0.012, 0, 270, mw(0.005, 0.002)))
    S(cv, rect(0.08, 0.70, 0.92, 0.75), lighten(oak, 0.1), bv=0.006, gl=0.4, sh=0.4)          # the ledge, inkwell, a table unrolled
    S(cv, rect(0.12, 0.75, 0.88, 0.92), darken(oak, 0.1), bv=0.008, sh=0.35)
    S(cv, union(ell(0.76, 0.69, 0.05, 0.02), rect(0.71, 0.62, 0.81, 0.69), ell(0.76, 0.62, 0.05, 0.018)), '#2a2a30', bv=0.01, gl=0.7, sh=0.35)
    S(cv, rect(0.20, 0.62, 0.56, 0.705), '#f2e8cf', bv=0.004, gl=0.2, sh=0.3, ol=0.4)
    cv.over('#5a4a3a', lines([((0.22, y), (0.54, y)) for y in (0.645, 0.665, 0.685)] + [((x, 0.63), (x, 0.70)) for x in (0.30, 0.42)], mw(0.005, 0.002)) * 0.7)


@wonder('renaissance', 'country', tod='day', clouds=0.9, people='none', ground='#5a8a3a')
def hz_down_survey(cv):
    if ICON:                                                                                 # the barony map on parchment
        K.parchment(cv, '#e4d0a0')
        rng = cv.rng
        fields = [[(0.12, 0.14), (0.40, 0.12), (0.44, 0.36), (0.16, 0.40)], [(0.40, 0.12), (0.70, 0.16), (0.66, 0.40), (0.44, 0.36)],
                  [(0.70, 0.16), (0.90, 0.20), (0.88, 0.46), (0.66, 0.40)], [(0.16, 0.40), (0.44, 0.36), (0.48, 0.64), (0.12, 0.66)],
                  [(0.44, 0.36), (0.66, 0.40), (0.70, 0.62), (0.48, 0.64)], [(0.66, 0.40), (0.88, 0.46), (0.90, 0.70), (0.70, 0.62)],
                  [(0.12, 0.66), (0.48, 0.64), (0.46, 0.88), (0.12, 0.88)], [(0.48, 0.64), (0.70, 0.62), (0.74, 0.88), (0.46, 0.88)]]
        tints = ('#b8c890', '#e0c890', '#c8b888', '#a8c088', '#e8d0a0', '#b8c890', '#d8c088', '#c0c890')
        for f, c in zip(fields, tints):
            cv.over(c, poly(f) * 0.7)
            cv.over('#6a4a2a', line(f + [f[0]], mw(0.008, 0.003)) * 0.8)
        cv.over('#8a2a1a', line([(0.10, 0.52), (0.30, 0.50), (0.46, 0.50), (0.58, 0.52), (0.78, 0.54), (0.92, 0.58)], mw(0.014, 0.005)) * 0.0)
        bnd = [(0.12 + 0.02 * i, 0.66 - 0.32 * (i / 20) + 0.02 * math.sin(i)) for i in range(0)]
        cv.over('#7a2a1a', lines([((0.44 + 0.02 * math.sin(t * 7), 0.12 + 0.76 * t), (0.44 + 0.02 * math.sin((t + 0.03) * 7), 0.12 + 0.76 * (t + 0.03))) for t in np.arange(0, 0.97, 0.06)], mw(0.014, 0.006)))   # parish boundary
        cv.over('#4a6a8a', line(bez((0.86, 0.14), (0.62, 0.50), (0.84, 0.88), 20), mw(0.014, 0.005)) * 0.7)   # a river
        for (x, y) in ((0.26, 0.26), (0.58, 0.52), (0.30, 0.76)):
            cv.over('#6a4a2a', union(rect(x - 0.012, y - 0.01, x + 0.012, y + 0.01), poly([(x - 0.016, y - 0.01), (x, y - 0.03), (x + 0.016, y - 0.01)])))
        pts = [(0.5 + 0.20 * math.cos(math.radians(a)) + 0.02 * math.sin(a), 0.60 + 0.12 * math.sin(math.radians(a))) for a in range(0, 380, 18)]
        tail = [(0.70, 0.60), (0.80, 0.70), (0.86, 0.86)]
        for i in range(len(pts) - 1):
            x, y = pts[i]
            S(cv, rot(ring(x, y, 0.022, 0.011, mw(0.008, 0.0035)), -math.degrees(math.atan2(pts[i + 1][1] - y, pts[i + 1][0] - x)), x, y), IRON, bv=0.003, gl=0.7, sh=0.35, ol=0.5)
        S(cv, line(tail, mw(0.012, 0.005)), IRON, bv=0.003, gl=0.7, sh=0.35)
        S(cv, union(ring(0.88, 0.89, 0.03, 0.03, mw(0.014, 0.006)), rect(0.875, 0.82, 0.885, 0.86)), BRASS, bv=0.004, gl=0.8, sh=0.3)
        return
    cv.over('#8a9aa0', band(-1, 0.72) * 0.25)                                                 # green Irish hills, a grey sky
    K.hills(cv, 0.64, '#4a7a3a', 0.04)
    for (y, x0, x1) in ((0.78, XMIN, 0.30), (0.74, 0.62, XMAX)):                               # low stone walls
        S(cv, rect(x0, y - 0.025, x1, y), '#9a968a', bv=0.006, gl=0.2, sh=0.3)
        cv.over('#5a5650', lines([((x, y - 0.025), (x, y)) for x in np.arange(x0, x1, 0.03)], 0.002) * 0.5)
    S(cv, sub(union(rect(1.04, 0.36, 1.16, 0.70), poly([(1.04, 0.36), (1.06, 0.30), (1.10, 0.34), (1.13, 0.28), (1.16, 0.36)])), rect(1.08, 0.46, 1.11, 0.56)), '#8a867a', bv=0.01, gl=0.2, sh=0.4)   # ruined tower
    for x in (0.16, 0.84):                                                                    # ranging poles
        S(cv, rect(x - 0.008, 0.46, x + 0.008, 0.90), '#c84a2a', bv=0.003, sh=0.3)
        cv.over('#f4f0e4', union(*[rect(x - 0.008, y, x + 0.008, y + 0.04) for y in (0.50, 0.58, 0.66, 0.74)]))
    S(cv, line(bez((0.18, 0.72), (0.5, 0.78), (0.82, 0.72), 30), 0.007), '#3a3a40', bv=0.002, gl=0.6, sh=0.3)    # the chain stretched taut
    cv.over('#8a8a90', lines([((0.18 + 0.64 * t, 0.72 + 0.06 * 4 * t * (1 - t) * 0.5), (0.18 + 0.64 * t + 0.008, 0.72 + 0.06 * 4 * t * (1 - t) * 0.5)) for t in np.linspace(0.02, 0.98, 30)], 0.004))
    figure(cv, 0.22, 0.92, 0.26, d=1, pose='hold', coat='#c8a870', legs='#4a3a2a', hat='hair')
    figure(cv, 0.78, 0.92, 0.26, d=-1, pose='hold', coat='#b89a60', legs='#4a3a2a', hat='hair')
    for k in (-1, 0, 1):                                                                      # the circumferentor on its tripod
        thin(cv, line([(0.50, 0.76), (0.50 + k * 0.05, 0.92)], 0.005), '#6a4a2a', sh=0.2)
    S(cv, ell(0.50, 0.75, 0.035, 0.012), BRASS, bv=0.004, gl=0.8, sh=0.2)
    figure(cv, 0.42, 0.94, 0.26, d=1, pose='kneel', coat='#c8a870', legs='#4a3a2a', hat='hair')
    P = figure(cv, 1.02, 0.94, 0.26, d=-1, pose='hold', coat='#2a2a30', legs='#2a2a30', hat='hair')
    hx, hy = P['a1'][1]
    book(cv, hx - 0.01, hy, 0.06, cover='#5a3a1e', open_=True)


# ===================================================================================== Industrial / Atomic
@building('industrial', 'town', tod='day')
def hz_faculty_of_economics(cv):
    b = house(cv, 0.50, 0.88, 0.80, 0.56, wall=BRICK, roof='gable', roofc='#4a4448', rh=0.14, windows='none', courses='brick', door=False)
    win = union(rect(0.32, 0.40, 0.68, 0.80), ell(0.5, 0.40, 0.18, 0.10) * band(-9, 0.41))     # the tall lecture-room window
    D(cv, win, '#d8e0e4', depth=-1)
    S(cv, rect(0.36, 0.46, 0.64, 0.70), '#1e2a26', bv=0.004, gl=0.1, sh=0.2, ol=0.4)              # the blackboard inside
    cv.over('#f4f4ee', lines([((0.40, 0.50), (0.40, 0.67)), ((0.40, 0.67), (0.61, 0.67))], mw(0.008, 0.003)))
    cv.over('#f4f4ee', line([(0.42 + 0.17 * t, 0.50 + 0.15 * t ** 0.8) for t in np.linspace(0, 1, 12)], mw(0.01, 0.004)))   # demand
    cv.over('#f4f4ee', line([(0.42 + 0.17 * t, 0.65 - 0.15 * t ** 0.8) for t in np.linspace(0, 1, 12)], mw(0.01, 0.004)))   # supply
    cv.over('#5a3a2a', union(lines([((0.5, 0.31), (0.5, 0.80)), ((0.32, 0.56), (0.68, 0.56))], mw(0.012, 0.005))) * win * 0.0)
    cv.over('#e8dcc4', union(rect(0.30, 0.80, 0.70, 0.83), rect(0.31, 0.38, 0.69, 0.40)))
    for x in (0.18, 0.82):
        D(cv, union(rect(x - 0.05, 0.46, x + 0.05, 0.70), ell(x, 0.46, 0.05)), '#2e3440', depth=-1)
    D(cv, ell(0.5, 0.20, 0.04), '#e8dcc4')


@building('atomic', 'city', tod='day')
def hz_national_accounts_bureau(cv):
    house(cv, 0.50, 0.66, 0.84, 0.54, wall='#a8aaa6', roof='flat', windows='rows', winc='#2a3a5a', door=False, storeys=5)   # grey office block
    cv.over('#2a3a5a', rect(0.08, 0.10, 0.92, 0.12) * 0.0)
    S(cv, rect(0.02, 0.70, 0.98, 0.76), '#4a3a2e', bv=0.008, gl=0.3, sh=0.45)                  # a desk in front, the ledger on it
    S(cv, rect(0.06, 0.76, 0.12, 0.98), '#3a2a20', bv=0.004, sh=0.3)
    S(cv, rect(0.88, 0.76, 0.94, 0.98), '#3a2a20', bv=0.004, sh=0.3)
    S(cv, poly([(0.14, 0.72), (0.50, 0.70), (0.86, 0.72), (0.82, 0.48), (0.50, 0.50), (0.18, 0.48)]), '#1e2e5a', bv=0.01, gl=0.4, sh=0.45)   # navy binding
    pg = [poly([(0.18, 0.70), (0.495, 0.685), (0.495, 0.50), (0.21, 0.485)]), poly([(0.505, 0.685), (0.82, 0.70), (0.79, 0.485), (0.505, 0.50)])]
    for p in pg:
        S(cv, p, '#f6f4ec', bv=0.006, gl=0.2, sh=0, ol=0.35)
    print_lines(cv, 0.23, 0.48, 0.52, 0.67, 6, col='#2a3a6a', cols=2, gap=0.02, ragged=0.1)
    print_lines(cv, 0.53, 0.77, 0.52, 0.67, 6, col='#2a3a6a', cols=2, gap=0.02, ragged=0.1)
    cv.over('#a82a2a', line([(0.62, 0.665), (0.77, 0.665)], mw(0.006, 0.0025)))


@wonder('atomic', 'interior', people='none')
def hz_phillips_machine(cv):
    cv.fill(vgrad('#c8b898', '#8a7a60', 0.0, 0.80))                                          # the lecture-room wall
    cv.over(vgrad('#6a5a48', '#3a3028', 0.80, 1.0), band(0.80, 1.02))
    if not ICON:
        for x in (-0.16, 1.16):
            m = rect(x - 0.08, 0.08, x + 0.08, 0.56)
            cv.over(vgrad('#e8f0f4', '#a8c0d0', 0.08, 0.56), m)
            cv.over('#5a4a3a', lines([((x, 0.08), (x, 0.56)), ((x - 0.08, 0.32), (x + 0.08, 0.32))], 0.006) * m)
    wood = '#7a4a26'
    S(cv, rect(0.20, 0.04, 0.80, 0.90), vgrad(lighten(wood, 0.1), darken(wood, 0.3), 0.04, 0.9), bv=0.012, gl=0.3, sh=0.45)   # the board
    red, glass = '#d8282a', '#d8eef4'

    def tank(x0, y0, x1, y1, lev):
        S(cv, rect(x0, y0, x1, y1), glass, bv=0.006, gl=0.9, sh=0.25, ol=0.45)
        cv.over(vgrad('#f04040', '#a01818', y1 - (y1 - y0) * lev, y1), rect(x0 + 0.006, y1 - (y1 - y0) * lev, x1 - 0.006, y1 - 0.004))
        cv.add('#ffffff', rect(x0 + 0.008, y0 + 0.008, x0 + 0.016, y1 - 0.01) * 0.5)
    tubes = [((0.50, 0.17), (0.50, 0.30)), ((0.36, 0.38), (0.36, 0.52)), ((0.64, 0.38), (0.64, 0.52)), ((0.30, 0.60), (0.30, 0.74)),
             ((0.70, 0.60), (0.70, 0.74)), ((0.42, 0.34), (0.58, 0.34)), ((0.50, 0.56), (0.50, 0.74))]
    for p0, p1 in tubes:
        S(cv, line([p0, p1], mw(0.022, 0.009)), glass, bv=0.004, gl=0.9, sh=0.15, ol=0.4)
        cv.over(red, line([p0, p1], mw(0.011, 0.0045)))
    tank(0.34, 0.08, 0.66, 0.18, 0.55)
    tank(0.26, 0.30, 0.44, 0.40, 0.7)
    tank(0.56, 0.30, 0.74, 0.40, 0.35)
    tank(0.24, 0.52, 0.40, 0.62, 0.5)
    tank(0.60, 0.52, 0.76, 0.62, 0.8)
    tank(0.26, 0.74, 0.74, 0.86, 0.6)
    for (x, y) in ((0.46, 0.46), (0.54, 0.46), (0.50, 0.66)):                                 # valves
        S(cv, ell(x, y, 0.02), '#e8c040', bv=0.006, gl=0.7, sh=0.2)
    for (x, y) in ((0.33, 0.33), (0.68, 0.36)):                                               # floats on strings to the pens
        S(cv, rect(x - 0.015, y, x + 0.015, y + 0.03), '#f4f4ee', bv=0.004, sh=0.15)
        thin(cv, line([(x, y), (x, 0.24), (0.78 if x > 0.5 else 0.22, 0.24)], mw(0.004, 0.0015)), '#f4f0e4', sh=0)
    if not ICON:                                                                                # the young engineer at a valve, professors watching
        figure(cv, 0.12, 0.98, 0.50, d=1, pose='work', coat='#f2f0e8', legs='#3a3a44', hat='hair')
        for i, (x, c) in enumerate(((0.92, '#6a6658'), (1.04, '#7a6a52'), (-0.12, '#5a5a4e'), (1.18, '#6a5a4a'))):
            figure(cv, x, 0.98 + 0.01 * (i % 2), 0.46, d=-1 if x > 0.5 else 1, pose='stand', coat=c, legs='#3a3a3a', hat='hair', hatc='#8a8a8a' if i % 2 else None)


@wonder('atomic', 'interior', national=True, people='none')
def hz_capstone_ledger(cv):
    cv.fill(vgrad('#6a4426', '#3a2414', 0.0, 0.80))                                          # dark wood panelling
    cv.over('#2a180c', lines([((x, 0.0), (x, 0.80)) for x in np.arange(XMIN, XMAX, 0.16)], mw(0.008, 0.003)) * 0.6)
    cv.over(vgrad('#5a3a22', '#2a1a0e', 0.80, 1.0), band(0.80, 1.02))
    if ICON:                                                                                  # a brass balance on volumes of statistics
        for i, (x0, x1, c) in enumerate(((0.14, 0.86, '#2a5a3a'), (0.18, 0.82, '#1e4a30'), (0.12, 0.84, '#2a5a3a'), (0.20, 0.80, '#3a6a44'))):
            tome(cv, x0, x1, 0.92 - i * 0.075, 0.07, cover=c)
        base = 0.62
        S(cv, union(ell(0.5, base, 0.16, 0.03), rect(0.40, base - 0.04, 0.60, base)), hgrad('#fff0b0', '#8a6020', 0.34, 0.66), bv=0.01, gl=0.8, sh=0.4)
        S(cv, rect(0.485, 0.18, 0.515, base - 0.03), hgrad('#fff0b0', '#8a6020', 0.48, 0.52), bv=0.006, gl=0.8, sh=0.3)
        S(cv, line([(0.18, 0.24), (0.82, 0.20)], mw(0.022, 0.009)), BRASS, bv=0.006, gl=0.8, sh=0.3)
        S(cv, ell(0.5, 0.16, 0.03), BRASS, bv=0.008, gl=0.8, sh=0.2)
        for (x, y) in ((0.20, 0.24), (0.80, 0.20)):
            thin(cv, lines([((x, y), (x - 0.10, y + 0.22)), ((x, y), (x + 0.10, y + 0.22))], mw(0.006, 0.0025)), '#b08a3a', sh=0)
            S(cv, union(ell(x, y + 0.24, 0.12, 0.03), ell(x, y + 0.22, 0.12, 0.02) * band(y + 0.22, 9)), hgrad('#fff0b0', '#8a6020', x - 0.12, x + 0.12), bv=0.01, gl=0.8, sh=0.35)
        return
    S(cv, rect(0.18, 0.10, 0.82, 0.46), '#3a2a1a', bv=0.01, sh=0.45)                        # the blackboard of simultaneous equations
    S(cv, rect(0.20, 0.12, 0.80, 0.44), '#1e2a26', bv=0.004, gl=0.1, sh=0, ol=0.4)
    for i in range(4):
        y = 0.17 + i * 0.07
        print_lines(cv, 0.24, 0.62, y - 0.02, y + 0.02, 1, col='#eef2e8', ragged=0.1)
        cv.over('#eef2e8', line([(0.66, y), (0.74, y)], mw(0.008, 0.003)) * 0.9)
    cv.over('#eef2e8', line([(0.23, 0.15), (0.22, 0.32), (0.23, 0.40)], mw(0.008, 0.003)) * 0.8)
    figure(cv, 0.84, 0.86, 0.40, d=-1, pose='write', coat='#3a3e48', legs='#2a2a30', hat='hair')
    S(cv, rect(-0.10, 0.62, 1.10, 0.68), '#5a3a20', bv=0.008, gl=0.4, sh=0.4)                 # the long table, papers, a calculator
    for x in np.arange(-0.06, 1.06, 0.1):
        S(cv, rot(rect(x - 0.03, 0.615, x + 0.03, 0.63), 8 if int(x * 10) % 2 else -6, x, 0.62), '#f2eedc', bv=0.003, sh=0.15, ol=0.3)
    S(cv, rrect(1.00, 0.54, 1.14, 0.62, 0.01), '#4a4e56', bv=0.008, gl=0.5, sh=0.3)
    D(cv, ells([(1.03 + 0.025 * i, 0.57, 0.007, 0.007) for i in range(4)]), '#e8e4d8')
    for i, (x, d, c, hat) in enumerate(((-0.18, 1, '#3a3e48', 'hair'), (0.06, 1, '#4a4a52', 'hair'), (0.30, 1, '#7a6a52', 'bun'), (0.62, -1, '#3a3a40', 'hair'), (1.20, -1, '#4a4448', 'hair'))):
        figure(cv, x, 0.88, 0.40, d=d, pose='sit', coat=c, legs='#2a2a30', hat=hat)
        S(cv, rect(x - d * 0.05 - 0.02, 0.62, x - d * 0.05 + 0.02, 0.90), '#3a2414', bv=0.004, sh=0.25)


@building('atomic', 'lab')
def hz_experimental_games_laboratory(cv):
    wood = '#d8b888'
    S(cv, rect(0.44, 0.40, 0.56, 0.84), '#dfe6ee', bv=0.008, gl=0.3, sh=0.4)                  # the low partition
    for k in (-1, 1):
        x = 0.5 + k * 0.26
        S(cv, rect(x - 0.18, 0.60, x + 0.18, 0.64), wood, bv=0.006, gl=0.4, sh=0.4)          # desk
        for xx in (x - 0.15, x + 0.15):
            S(cv, rect(xx - 0.012, 0.64, xx + 0.012, 0.86), darken(wood, 0.3), bv=0.004, sh=0.3)
        S(cv, rot(rect(x - 0.11, 0.48, x + 0.11, 0.60), k * 8, x, 0.54), '#ffffff', bv=0.006, gl=0.3, sh=0.35, ol=0.45)   # a card with two choices
        for j, c in enumerate(('#3a6ab0', '#e8822a')):
            D(cv, rot(rect(x - 0.09 + j * 0.10, 0.50, x - 0.01 + j * 0.10, 0.58), k * 8, x, 0.54), c, ol=0.3)
        S(cv, union(rect(x + k * 0.20 - 0.06, 0.66, x + k * 0.20 + 0.06, 0.70), rect(x + k * 0.20 + k * 0.05 - 0.01, 0.46, x + k * 0.20 + k * 0.05 + 0.01, 0.70)), '#4a6a9a', bv=0.006, gl=0.4, sh=0.35)   # chairs
        S(cv, rect(x + k * 0.20 - 0.05, 0.70, x + k * 0.20 - 0.04, 0.86), '#3a4a6a', bv=0, sh=0.2)
        S(cv, rect(x + k * 0.20 + 0.04, 0.70, x + k * 0.20 + 0.05, 0.86), '#3a4a6a', bv=0, sh=0.2)
    S(cv, rrect(0.40, 0.10, 0.60, 0.24, 0.015), '#2a3a4a', bv=0.008, gl=0.5, sh=0.35)           # a one-way window / camera above
    D(cv, ell(0.5, 0.17, 0.035), '#0e1a24', gl=0.9)


@wonder('atomic', 'town', tod='day', flank='trees', people='none', ground='#6a8a4a')
def hz_fine_hall(cv):
    stone, slate = '#a89a86', '#4a4e58'
    if ICON:                                                                                 # collegiate Gothic, leaded windows, slate roof
        b = (0.08, 0.92, 0.40, 0.88)
        S(cv, rect(0.06, 0.38, 0.74, 0.88), vgrad(lighten(stone, 0.1), darken(stone, 0.2), 0.38, 0.88), bv=0.01, gl=0.15, sh=0.45)
        S(cv, poly([(0.04, 0.39), (0.16, 0.20), (0.64, 0.20), (0.76, 0.39)]), vgrad('#6a7080', slate, 0.2, 0.39), bv=0.01, gl=0.3, sh=0.3)
        for x in (0.20, 0.40, 0.60):
            S(cv, poly([(x - 0.07, 0.40), (x, 0.26), (x + 0.07, 0.40)]), stone, bv=0.008, sh=0.3)
            leaded(cv, union(rect(x - 0.05, 0.46, x + 0.05, 0.80), poly([(x - 0.05, 0.465), (x, 0.42), (x + 0.05, 0.465)])), lit=True)
            cv.over(stone, lines([((x, 0.43), (x, 0.80)), ((x - 0.05, 0.62), (x + 0.05, 0.62))], mw(0.01, 0.004)))
        S(cv, rect(0.70, 0.14, 0.94, 0.88), vgrad(lighten(stone, 0.12), darken(stone, 0.18), 0.14, 0.88), bv=0.01, gl=0.15, sh=0.45)   # the tower
        for x in np.arange(0.70, 0.95, 0.06):
            S(cv, rect(x, 0.10, x + 0.035, 0.15), lighten(stone, 0.08), bv=0.004, sh=0.25)
        leaded(cv, union(rect(0.77, 0.26, 0.87, 0.52), poly([(0.77, 0.265), (0.82, 0.21), (0.87, 0.265)])), lit=True)
        D(cv, union(rect(0.77, 0.66, 0.87, 0.88), poly([(0.77, 0.665), (0.82, 0.61), (0.87, 0.665)])), '#3a2a1e', depth=-1)
        return
    # the common room at tea-time
    cv.fill(vgrad('#6a4428', '#3a2414', 0.0, 0.80))
    cv.over('#2a180c', lines([((x, 0.30), (x, 0.80)) for x in np.arange(XMIN, XMAX, 0.12)] + [((XMIN, 0.30), (XMAX, 0.30))], 0.004) * 0.6)
    cv.over(vgrad('#5a3a22', '#2a1a0e', 0.80, 1.0), band(0.80, 1.02))
    for x in (-0.12, 0.10, 0.90, 1.12):
        leaded(cv, union(rect(x - 0.06, 0.06, x + 0.06, 0.50), poly([(x - 0.06, 0.065), (x, 0.0), (x + 0.06, 0.065)])), col='#c8d8e0', lit=False)
        cv.add('#fff4d8', blur(rect(x - 0.06, 0.06, x + 0.06, 0.5), 0.03) * 0.25)
    S(cv, rect(0.30, 0.20, 0.70, 0.74), '#a89a86', bv=0.01, gl=0.15, sh=0.45)                 # the stone fireplace
    S(cv, rect(0.26, 0.18, 0.74, 0.24), '#b8aa96', bv=0.008, gl=0.3, sh=0.35)
    D(cv, union(rect(0.40, 0.46, 0.60, 0.74), poly([(0.40, 0.465), (0.5, 0.40), (0.60, 0.465)])), '#1a100a', depth=-1)
    K.flame(cv, 0.50, 0.73, 0.12)
    S(cv, rect(0.34, 0.04, 0.66, 0.16), '#1e2a26', bv=0.006, sh=0.35)                          # a blackboard of formulas
    print_lines(cv, 0.37, 0.63, 0.06, 0.14, 3, col='#eef2e8', ragged=0.2)
    for (x0, board) in ((-0.06, 'go'), (0.84, 'chess')):                                       # Go board and chessboard on low tables
        S(cv, rect(x0, 0.76, x0 + 0.22, 0.79), '#5a3a20', bv=0.006, sh=0.35)
        S(cv, poly([(x0 + 0.02, 0.76), (x0 + 0.20, 0.76), (x0 + 0.18, 0.72), (x0 + 0.04, 0.72)]), '#e0b860' if board == 'go' else '#e8dcc4', bv=0.004, gl=0.3, sh=0.2)
        if board == 'go':
            cv.over('#2a1a0a', lines([((x0 + 0.04 + 0.02 * i, 0.72), (x0 + 0.03 + 0.02 * i, 0.76)) for i in range(8)], 0.0015) * 0.6)
            for i, (dx, c) in enumerate(((0.07, '#141414'), (0.10, '#f8f8f4'), (0.12, '#141414'), (0.15, '#f8f8f4'))):
                cv.over(c, ell(x0 + dx, 0.74 - 0.01 * (i % 2), 0.006, 0.004))
        else:
            cv.over('#3a2a1a', union(*[rect(x0 + 0.04 + 0.03 * i, 0.72 + 0.02 * (j % 2), x0 + 0.055 + 0.03 * i, 0.74 + 0.02 * (j % 2)) for i in range(5) for j in range(2)]) * 0.6)
        for k, (dx, c) in enumerate(((-0.04, '#7a2a2a'), (0.26, '#2a4a6a'))):
            figure(cv, x0 + dx, 0.92, 0.36, d=1 if dx < 0 else -1, pose='sit', coat=c, legs='#3a3a3a', hat='hair')
    figure(cv, 0.72, 0.94, 0.46, d=-1, pose='hold', coat='#3a3a42', legs='#2a2a30', hat='hair', hatc='#a8a8a8')
    S(cv, union(ell(0.66, 0.66, 0.025, 0.008), rect(0.645, 0.64, 0.675, 0.66)), '#f4f2ec', bv=0.004, gl=0.6, sh=0.2)   # the teacup


@building('atomic', 'city', tod='day')
def hz_spectrum_auction_office(cv):
    for k in (-1, 1):                                                                        # the lattice radio mast
        S(cv, line([(0.40 + k * 0.10, 0.84), (0.40, 0.12)], mw(0.016, 0.006)), '#8a929c', bv=0.004, gl=0.5, sh=0.3)
    cv.over('#5a626c', lines([((0.40 - 0.10 * (1 - t), 0.84 - 0.72 * t), (0.40 + 0.10 * (1 - t - 0.12), 0.84 - 0.72 * (t + 0.12))) for t in np.arange(0, 0.85, 0.12)] +
                             [((0.40 + 0.10 * (1 - t), 0.84 - 0.72 * t), (0.40 - 0.10 * (1 - t - 0.12), 0.84 - 0.72 * (t + 0.12))) for t in np.arange(0, 0.85, 0.12)], mw(0.008, 0.003)))
    glowdot(cv, 0.40, 0.11, 0.014, '#ff5a3a', 0.9)
    for i, r in enumerate((0.09, 0.16, 0.23)):                                               # signal waves
        for (a0, a1) in ((-40, 40), (140, 220)):
            cv.over('#f07a1a', arc(0.40, 0.14, r, r, a0, a1, mw(0.018, 0.007)) * (0.95 - 0.2 * i))
    S(cv, rect(0.56, 0.80, 0.90, 0.88), '#5a3a22', bv=0.008, gl=0.3, sh=0.4)                   # the sounding block and gavel
    S(cv, rot(union(rrect(0.62, 0.62, 0.80, 0.70, 0.02), rect(0.70, 0.70, 0.725, 0.84)), -28, 0.71, 0.73), '#7a4a26', bv=0.012, gl=0.5, sh=0.4)
    D(cv, rot(union(rect(0.635, 0.62, 0.65, 0.70), rect(0.77, 0.62, 0.785, 0.70)), -28, 0.71, 0.73), '#d8b04a')


@building('atomic', 'interior')
def hz_kidney_exchange_clearinghouse(cv):
    S(cv, rrect(0.08, 0.08, 0.92, 0.66, 0.02), '#2a3038', bv=0.01, gl=0.4, sh=0.45)            # the matching screen
    S(cv, rect(0.11, 0.11, 0.89, 0.63), vgrad('#e8f6f4', '#c8e4e0', 0.11, 0.63), bv=0.004, gl=0.2, sh=0, ol=0.4)
    teal = '#1a8a8a'
    for (cx, cy) in ((0.30, 0.40), (0.70, 0.40)):                                            # two donor-recipient pairs
        for k in (-1, 1):
            S(cv, ell(cx, cy + k * 0.08, 0.055), teal if k < 0 else lighten(teal, 0.35), bv=0.012, gl=0.5, sh=0.2)
        S(cv, rect(cx - 0.008, cy - 0.03, cx + 0.008, cy + 0.03), teal, bv=0.003, sh=0)
    for (p0, c1, p2) in (((0.34, 0.32), (0.50, 0.18), (0.66, 0.48)), ((0.66, 0.32), (0.50, 0.18), (0.34, 0.48))):
        m = line(bez(p0, c1, p2, 24), mw(0.014, 0.006))
        S(cv, m, '#d86a5a', bv=0.003, gl=0.4, sh=0)
        a = math.atan2(p2[1] - c1[1], p2[0] - c1[0])
        S(cv, poly([(p2[0] + math.cos(a) * 0.02, p2[1] + math.sin(a) * 0.02), (p2[0] + math.cos(a + 2.4) * 0.035, p2[1] + math.sin(a + 2.4) * 0.035),
                    (p2[0] + math.cos(a - 2.4) * 0.035, p2[1] + math.sin(a - 2.4) * 0.035)]), '#d86a5a', bv=0.003, sh=0)
    for k in (-1, 1):                                                                          # a pair of kidneys above
        x = 0.5 + k * 0.035
        S(cv, sub(ell(x, 0.14, 0.03, 0.04), ell(x - k * 0.028, 0.14, 0.012, 0.016)), '#c85a50', bv=0.008, gl=0.5, sh=0.1)
    S(cv, rect(0.04, 0.74, 0.96, 0.79), '#6a5a4a', bv=0.008, gl=0.3, sh=0.4)                    # desk with phone and files
    S(cv, union(rrect(0.16, 0.68, 0.32, 0.74, 0.02), ell(0.24, 0.67, 0.09, 0.02)), '#1e1e22', bv=0.01, gl=0.6, sh=0.3)
    for i in range(3):
        S(cv, rect(0.60 + i * 0.01, 0.70 - i * 0.02, 0.86 + i * 0.01, 0.72 - i * 0.02), ('#f2eedc', '#cfe8e4', '#f2eedc')[i], bv=0.003, sh=0.2)


# ===================================================================================== Transhuman (space)
@building('transhuman', 'space')
def hz_habitat_ledger_office(cv):
    for k in (-1, 1):                                                                        # the ring habitat, nearly edge-on
        S(cv, line([(0.5, 0.24), (0.5 + k * 0.36, 0.24)], mw(0.014, 0.006)), '#9aa2ac', bv=0.004, gl=0.5, sh=0.3)
    S(cv, ring(0.5, 0.24, 0.38, 0.085, mw(0.05, 0.02)) * band(-9, 0.24), vgrad('#e8ecf0', '#8a929c', 0.15, 0.24), bv=0.012, gl=0.6, sh=0.3)
    S(cv, union(rect(0.47, 0.13, 0.53, 0.35), ell(0.5, 0.13, 0.03, 0.01)), hgrad('#ffffff', '#8a929c', 0.47, 0.53), bv=0.01, gl=0.7, sh=0.3)
    S(cv, ring(0.5, 0.24, 0.38, 0.085, mw(0.05, 0.02)) * band(0.24, 9), vgrad('#c8ccd2', '#6a727c', 0.24, 0.33), bv=0.012, gl=0.6, sh=0.3)
    cv.over('#ffe8a0', ring(0.5, 0.24, 0.38, 0.085, mw(0.012, 0.005)) * band(0.24, 9) * 0.8)
    page = poly([(0.16, 0.46), (0.84, 0.46), (0.88, 0.92), (0.12, 0.92)])                     # the balanced page, glowing
    cv.glow(page, '#5ad89a', 0.03, 0.5)
    S(cv, page, vgrad('#e8fff0', '#b8e8c8', 0.46, 0.92), bv=0.006, gl=0.2, sh=0.3, ol=0.45)
    cv.over('#2a7a4a', lines([((0.5, 0.48), (0.5, 0.90)), ((0.15, 0.52), (0.85, 0.52)), ((0.13, 0.84), (0.87, 0.84))], mw(0.008, 0.003)) * 0.8)
    for k in (-1, 1):
        for i in range(4):
            y = 0.57 + i * 0.065
            x0 = 0.5 + k * 0.06
            L = (0.14, 0.22, 0.10, 0.18)[i] if k < 0 else (0.18, 0.12, 0.22, 0.10)[i]
            cv.over('#1a5a3a', rect(min(x0, x0 + k * L), y, max(x0, x0 + k * L), y + 0.022))
            tx = 0.5 + k * 0.32
            S(cv, union(rect(tx - 0.014, y - 0.006, tx + 0.014, y + 0.03), ell(tx, y - 0.006, 0.014, 0.006)), '#c8ccd4', bv=0.003, gl=0.6, sh=0, ol=0.4)
    cv.over('#1a5a3a', union(rect(0.20, 0.86, 0.44, 0.88), rect(0.56, 0.86, 0.80, 0.88)))


@building('transhuman', 'space')
def hz_natural_capital_registry(cv):
    K.planet(cv, 0.84, 0.18, 0.11, 'earth')
    cx, cy, r = 0.46, 0.50, 0.30
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.4, '#3a5a7a', '#0a1a2e'), bv=0.02, gl=0.3, sh=0.4, ol=0.5)   # glass sphere
    lf = union(poly([(cx - 0.16, cy + 0.14)] + [(cx - 0.16 + 0.32 * t, cy + 0.14 - 0.28 * t - 0.10 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)] +
                    [(cx - 0.16 + 0.32 * t, cy + 0.14 - 0.28 * t + 0.10 * math.sin(math.pi * t)) for t in np.linspace(1, 0, 16)]))
    S(cv, lf, vgrad('#8ad86a', '#2a7a2a', cy - 0.14, cy + 0.14), bv=0.02, gl=0.4, sh=0.2)        # the leaf inside
    cv.over('#d8f0b0', line([(cx - 0.15, cy + 0.13), (cx + 0.15, cy - 0.13)], mw(0.008, 0.003)) * 0.8)
    cv.over('#d8f0b0', lines([((cx - 0.06 + 0.07 * i, cy + 0.05 - 0.06 * i), (cx - 0.06 + 0.07 * i + 0.04 * k, cy + 0.05 - 0.06 * i - 0.06 + 0.06 * (k < 0))) for i in range(3) for k in (-1, 1)], mw(0.005, 0.002)) * 0.6)
    cv.add('#ffffff', arc(cx, cy, r * 0.82, r * 0.82, 200, 250, mw(0.022, 0.009)) * 0.6)
    cv.add('#cfe8ff', ring(cx, cy, r, r, mw(0.012, 0.005)) * 0.6)
    S(cv, union(rect(cx - 0.05, cy - r - 0.05, cx + 0.05, cy - r + 0.01)), '#c8ccd2', bv=0.006, gl=0.7, sh=0.3)   # the seal cap
    thin(cv, line(bez((cx + 0.04, cy - r - 0.02), (0.78, 0.36), (0.74, 0.62), 16), mw(0.008, 0.003)), '#e8d8b0', sh=0.2)
    S(cv, rot(rrect(0.68, 0.60, 0.90, 0.74, 0.01), -12, 0.79, 0.67), '#f6f2e4', bv=0.006, gl=0.2, sh=0.4, ol=0.45)   # the index-card tag
    cv.over('#c84a3a', rot(rect(0.70, 0.625, 0.88, 0.64), -12, 0.79, 0.67))
    cv.over('#5a6a8a', rot(lines([((0.71, y), (0.87, y)) for y in (0.66, 0.68, 0.70)], mw(0.005, 0.002)), -12, 0.79, 0.67) * 0.7)
    D(cv, ell(0.70, 0.645, 0.008), '#3a3a3a')


if __name__ == '__main__':
    run('icons_r11_le', ICONS, 'r11_le', procs=4)
