"""Round 11 "Grandeur" - thread RJ, the Jewel: goldsmiths, enamel, gem cutting, the Pala d'Oro, the Peacock Throne,
the Gobelins, the Green Vault (13 icons, 5 of them World / National Wonders with splashes).

    python icons_r11_rj.py [ids] [--procs 4]                                -> art/out/r11_rj/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rj.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b2, 2026-11-28. Wonders hand-drawn as themselves; own motifs at the top (gem, necklace, candle,
peacock, figure - the figure is copied from icons_r11_wm, never imported).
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
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'bow': dict(h=(0.30, 0.50), n=(0.22, 0.52), p=(-0.02, 0.40), l1=[(0.06, 0.22), (0.04, 0.0)], l2=[(-0.04, 0.22), (-0.06, 0.0)],
                a1=[(0.26, 0.36), (0.30, 0.20)], a2=[(0.22, 0.36), (0.26, 0.20)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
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


def gem(cv, cx, cy, r, col, n=8, glint=True):
    """A faceted gem seen from above: outline, lighter table, facet lines, a glint."""
    rt = math.pi / n
    S(cv, regpoly(cx, cy, r, n, rt), rgrad(cx - r * 0.4, cy - r * 0.4, r * 2.0, lighten(col, 0.45), darken(col, 0.45)), bv=r * 0.3, gl=0.8, sh=0.3, ol=0.6)
    D(cv, regpoly(cx, cy - r * 0.05, r * 0.52, n, rt), lighten(col, 0.25), bv=r * 0.1, gl=0.9, ol=0.25)
    segs = [((cx + r * 0.52 * math.cos(rt + 2 * math.pi * i / n), cy - r * 0.05 + r * 0.52 * math.sin(rt + 2 * math.pi * i / n)),
             (cx + r * math.cos(rt + 2 * math.pi * i / n), cy + r * math.sin(rt + 2 * math.pi * i / n))) for i in range(n)]
    cv.over(darken(col, 0.5), lines(segs, mw(0.005, 0.002)) * 0.4)
    if glint:
        cv.add('#ffffff', star(cx - r * 0.3, cy - r * 0.35, r * 0.45, 4, 0.18) * 0.9)


def drop_gem(cv, cx, cy, s, col):
    """A pear-shaped gem (point up), height s."""
    m = union(ell(cx, cy + s * 0.15, s * 0.32, s * 0.34), poly([(cx - s * 0.3, cy + s * 0.08), (cx, cy - s * 0.5), (cx + s * 0.3, cy + s * 0.08)]))
    S(cv, m, rgrad(cx - s * 0.12, cy - s * 0.05, s * 0.7, lighten(col, 0.5), darken(col, 0.45)), bv=s * 0.1, gl=0.9, sh=0.35, ol=0.6)
    cv.over(darken(col, 0.4), lines([((cx, cy - s * 0.45), (cx - s * 0.18, cy + s * 0.3)), ((cx, cy - s * 0.45), (cx + s * 0.18, cy + s * 0.3)),
                                     ((cx - s * 0.3, cy + s * 0.12), (cx + s * 0.3, cy + s * 0.12))], mw(0.005, 0.002)) * m * 0.45)
    cv.add('#ffffff', star(cx - s * 0.1, cy + s * 0.02, s * 0.16, 4, 0.2) * 0.9)


def beads(cv, pts, r, col=GOLD):
    S(cv, ells([(x, y, r, r) for x, y in pts]), rgrad(0.4, 0.3, 1.0, lighten(col, 0.3), darken(col, 0.15)), bv=r * 0.5, gl=0.9, sh=0.3, ol=0.5)


def candle(cv, x, base, h, w=0.016, stick='#c8a24a', lit=True):
    S(cv, union(rect(x - w * 1.6, base - h * 0.08, x + w * 1.6, base), rect(x - w * 0.5, base - h * 0.5, x + w * 0.5, base)), stick, bv=0.005, gl=0.7, sh=0.3)
    S(cv, rect(x - w * 0.55, base - h, x + w * 0.55, base - h * 0.5), '#f4ecd8', bv=0.004, gl=0.3, sh=0.2)
    if lit:
        fy = base - h - w * 1.6
        cv.glow(ell(x, fy, w * 1.2, w * 1.8), '#ffcc66', w * 6, 0.9)
        cv.over('#fff4c0', union(ell(x, fy + w * 0.4, w * 0.7, w * 1.0), poly([(x - w * 0.6, fy + w * 0.2), (x, fy - w * 2.0), (x + w * 0.6, fy + w * 0.2)])))


def peacock(cv, cx, base, s, d=1, body='#1a5ab8', tail='#2a8a4a', gold=GOLD):
    """A jewelled peacock in profile, its tail fanned up behind it (s = overall height)."""
    tx, ty = cx - d * s * 0.12, base - s * 0.28
    a0, a1 = (190, 300) if d > 0 else (240, 350)
    fan = pie(tx, ty, s * 0.62, a0, a1)
    S(cv, fan, rgrad(tx, ty, s * 0.62, lighten(tail, 0.15), darken(tail, 0.3)), bv=0.01, gl=0.5, sh=0.3, ol=0.55)
    spots = []
    for rr, k in ((0.52, 7), (0.36, 5)):
        for i in range(k):
            a = math.radians(a0 + (a1 - a0) * (i + 0.5) / k)
            spots.append((tx + math.cos(a) * s * rr, ty + math.sin(a) * s * rr))
    D(cv, ells([(x, y, s * 0.042, s * 0.042) for x, y in spots]), gold, gl=0.8)
    D(cv, ells([(x, y, s * 0.022, s * 0.022) for x, y in spots]), '#1a3a9a', gl=0.8)
    S(cv, union(ell(cx, base - s * 0.17, s * 0.19, s * 0.12), taper([(cx + d * s * 0.10, base - s * 0.22), (cx + d * s * 0.16, base - s * 0.56)], s * 0.10, s * 0.055)),
      rgrad(cx, base - s * 0.3, s * 0.36, lighten(body, 0.35), darken(body, 0.25)), bv=s * 0.04, gl=0.8, sh=0.35)
    S(cv, ell(cx + d * s * 0.17, base - s * 0.60, s * 0.06), body, bv=0.006, gl=0.8, sh=0.1)
    D(cv, ell(cx + d * s * 0.19, base - s * 0.61, s * 0.015), '#ffffff')
    S(cv, poly([(cx + d * s * 0.22, base - s * 0.63), (cx + d * s * 0.31, base - s * 0.59), (cx + d * s * 0.22, base - s * 0.57)]), gold, bv=0.003, sh=0)
    for i in range(3):
        thin(cv, line([(cx + d * s * 0.16, base - s * 0.65), (cx + d * s * (0.10 + 0.05 * i), base - s * 0.76)], mw(0.006, 0.0025)), gold, sh=0)
    D(cv, ells([(cx + d * s * (0.10 + 0.05 * i), base - s * 0.77, s * 0.022, s * 0.022) for i in range(3)]), gold)
    D(cv, ell(cx - d * s * 0.02, base - s * 0.17, s * 0.07, s * 0.045), '#c8283a', gl=0.9)


def gold_mosaic(cv, m, rng=None, col='#d8a83a'):
    """gold-ground mosaic: a warm gold fill with faint tesserae and sparkles inside mask m"""
    cv.over(vgrad(lighten(col, 0.15), darken(col, 0.35), 0.0, 1.0), m)
    cv.over(darken(col, 0.45), lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.0, 1.0, 0.024)] +
                                     [((x, 0), (x, 1)) for x in np.arange(XMIN, XMAX, 0.024)], mw(0.003, 0.0012)) * m * 0.25)
    r = cv.rng
    for _ in range(int(60 * (XMAX - XMIN))):
        x, y = XMIN + (XMAX - XMIN) * r.random(), r.random()
        cv.add('#fff4c0', ell(x, y, 0.004 + 0.004 * r.random()) * m * 0.6)


def gold_bar(cv, cx, cy, w, col=GOLD):
    h = w * 0.32
    S(cv, poly([(cx - w * 0.5, cy + h * 0.5), (cx + w * 0.5, cy + h * 0.5), (cx + w * 0.38, cy - h * 0.5), (cx - w * 0.38, cy - h * 0.5)]),
      vgrad(lighten(col, 0.35), darken(col, 0.2), cy - h * 0.5, cy + h * 0.5), bv=w * 0.06, gl=0.9, sh=0.4)
    D(cv, poly([(cx - w * 0.38, cy - h * 0.5), (cx + w * 0.38, cy - h * 0.5), (cx + w * 0.3, cy - h * 0.15), (cx - w * 0.3, cy - h * 0.15)]), lighten(col, 0.4), gl=0.9)


# ===================================================================================== buildings
@building('ancient', 'interior')
def hz_goldsmiths_workshop(cv):
    # the necklace hangs from two pegs on the wall, half strung; the bench below with anvil, lamp and blowpipe
    cv.add('#ffb060', blur(ell(0.5, 0.4, 0.4, 0.3), 0.08) * 0.25)
    for x in (0.16, 0.84):
        S(cv, ell(x, 0.14, 0.026), '#6a4424', bv=0.006, sh=0.3)
    pts = [(0.16 + 0.68 * t, 0.14 + 0.36 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 15)]
    thin(cv, line(pts, mw(0.012, 0.004)), '#a87a2a')
    beads(cv, pts[1:11], 0.040)
    S(cv, ell(0.50, 0.55, 0.075), rgrad(0.47, 0.52, 0.11, '#fff0a0', '#a8741a'), bv=0.02, gl=0.9, sh=0.35)     # the pendant
    gem(cv, 0.50, 0.55, 0.042, '#c8283a', glint=False)
    S(cv, rect(0.04, 0.66, 0.96, 0.72), vgrad('#7a5030', '#4a2e1a', 0.66, 0.72), bv=0.008, gl=0.3, sh=0.4)    # the bench
    S(cv, rect(0.06, 0.72, 0.94, 0.90), '#3a2414', bv=0.008, gl=0.15, sh=0.3)
    D(cv, union(rect(0.10, 0.75, 0.46, 0.87), rect(0.54, 0.75, 0.90, 0.87)), '#4a2e1a', depth=-1)
    anvil(cv, 0.22, 0.585, 0.24, col='#5a5e66', hammer=False)
    S(cv, union(ell(0.72, 0.64, 0.09, 0.03), poly([(0.64, 0.64), (0.80, 0.64), (0.76, 0.60), (0.66, 0.60)])), '#a8603a', bv=0.01, gl=0.3, sh=0.3)  # clay lamp
    thin(cv, line([(0.94, 0.44), (0.80, 0.58)], mw(0.016, 0.006)), BRASS, sh=0.3)                                      # blowpipe
    cv.glow(ell(0.76, 0.58, 0.03, 0.02), '#ffb040', 0.05, 1.0)
    cv.over('#fff2b0', poly([(0.70, 0.60), (0.79, 0.565), (0.74, 0.61)]))
    beads(cv, [(0.40, 0.645), (0.45, 0.65), (0.50, 0.645), (0.56, 0.65)], 0.018)                                       # loose beads


@building('medieval', 'workshop')
def hz_enamellers_workshop(cv):
    blue, gold, turq = '#1a3a9a', '#e0b040', '#3ab8b0'
    S(cv, rect(0.04, 0.84, 0.96, 0.90), '#5a3a22', bv=0.006, sh=0.3)
    for x in (0.24, 0.76):
        S(cv, ell(x, 0.83, 0.03, 0.02), gold, bv=0.006, gl=0.8, sh=0.3)
    box = rect(0.18, 0.52, 0.82, 0.82)
    S(cv, box, vgrad('#f0c860', '#a8741a', 0.52, 0.82), bv=0.014, gl=0.8, sh=0.45)
    roof = poly([(0.14, 0.53), (0.28, 0.30), (0.72, 0.30), (0.86, 0.53)])
    S(cv, roof, vgrad('#f0c860', '#a8741a', 0.3, 0.53), bv=0.014, gl=0.8, sh=0.35)
    D(cv, poly([(0.19, 0.51), (0.30, 0.33), (0.70, 0.33), (0.81, 0.51)]), blue, gl=0.6)
    arches = Z()
    for x in (0.29, 0.50, 0.71):
        arches = union(arches, rect(x - 0.08, 0.60, x + 0.08, 0.79), ell(x, 0.60, 0.08, 0.05))
    D(cv, arches, vgrad('#2a52c0', '#122a78', 0.55, 0.79), gl=0.6, depth=-1)
    for x in (0.29, 0.50, 0.71):                                     # gilt figures on the enamel ground
        D(cv, union(ell(x, 0.625, 0.022), poly([(x - 0.035, 0.78), (x - 0.018, 0.65), (x + 0.018, 0.65), (x + 0.035, 0.78)])), gold, gl=0.9)
        D(cv, ring(x, 0.625, 0.03, 0.03, mw(0.008, 0.003)), '#fff0a0', gl=0.9)
    for x in (0.36, 0.50, 0.64):
        D(cv, union(ell(x - 0.02, 0.42, 0.02), poly([(x - 0.05, 0.50), (x - 0.03, 0.43), (x - 0.01, 0.43), (x + 0.01, 0.50)])), gold, gl=0.9)
    cv.over(turq, ells([(x, 0.465, 0.009, 0.009) for x in np.arange(0.25, 0.78, 0.05)]))
    S(cv, union(*[ell(x, 0.29, 0.03, 0.025) for x in np.arange(0.30, 0.71, 0.08)]), gold, bv=0.008, gl=0.8, sh=0.2)     # openwork crest
    for x in (0.28, 0.50, 0.72):
        S(cv, ell(x, 0.24, 0.032), rgrad(x - 0.01, 0.23, 0.05, '#ffffff', '#8ac8e0'), bv=0.012, gl=0.9, sh=0.25)         # crystal knobs


@building('medieval', 'river')
def hz_lapidary_mill(cv):
    S(cv, poly([(0.0, 0.40), (0.52, 0.40), (0.58, 0.30), (0.88, 0.30), (0.94, 0.40), (1.0, 0.40), (1.0, 0.86), (0.0, 0.86)]), '#7a5a3a', bv=0.01, sh=0.3)   # the mill shed
    D(cv, rect(0.04, 0.42, 0.96, 0.84), '#3a2a1e', depth=-1)
    cv.over(TIMBER, lines([((0.04, 0.42), (0.96, 0.42)), ((0.30, 0.42), (0.30, 0.84)), ((0.64, 0.42), (0.64, 0.84))], mw(0.016, 0.007)))
    # the great sandstone wheel, face on, half sunk in its wet trough
    S(cv, ell(0.34, 0.56, 0.24), rgrad(0.28, 0.48, 0.34, '#d8c0b0', '#7a6458'), bv=0.03, gl=0.3, sh=0.45)
    cv.over('#6a5448', ring(0.34, 0.56, 0.16, 0.16, mw(0.008, 0.003)) * 0.4)
    S(cv, ell(0.34, 0.56, 0.035), '#4a4e56', bv=0.01, gl=0.6, sh=0.2)
    S(cv, rect(0.06, 0.70, 0.62, 0.86), '#5a4028', bv=0.01, sh=0.35)
    D(cv, rect(0.08, 0.71, 0.60, 0.75), '#5a8ab0', gl=0.7)
    # the small water wheel outside, water falling on it
    cx, cy, r = 0.80, 0.62, 0.15
    wheel(cv, cx, cy, r, col='#6a4424', spokes=8)
    for a in np.arange(0, 360, 30):
        S(cv, rot(rect(cx + r * 0.85, cy - 0.016, cx + r * 1.18, cy + 0.016), -a, cx, cy), '#5a3a20', bv=0.004, sh=0.15)
    cv.over(vgrad('#e8f6ff', '#6ab0e0', 0.30, 0.6), poly([(0.86, 0.30), (0.92, 0.30), (0.93, 0.56), (0.87, 0.56)]) * 0.85)
    # a polished agate slice in front
    def agate(k, dx=0.0):
        pts = [(0.66 + dx + 0.15 * k * math.cos(a) * (1 + 0.18 * math.sin(3 * a + 1)), 0.86 + 0.075 * k * math.sin(a) * (1 + 0.12 * math.cos(2 * a)))
               for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)]
        return poly(pts)
    S(cv, agate(1.0), '#b8481e', bv=0.02, gl=0.9, sh=0.45)
    for k, c in ((0.78, '#d87a3a'), (0.6, '#9a2a14'), (0.44, '#e8a060'), (0.28, '#7a1a0e')):
        D(cv, agate(k, 0.01 * (1 - k)), c, gl=0.9, ol=0.0)
    D(cv, agate(0.14, 0.012), '#c8d8e0', gl=0.9, ol=0.2)


@building('renaissance', 'interior')
def hz_pietre_dure_workshop(cv):
    # a round table top of black marble inlaid with a wreath of hardstone flowers, on a gilt pedestal
    S(cv, poly([(0.42, 0.78), (0.58, 0.78), (0.64, 0.94), (0.36, 0.94)]), vgrad('#f0c860', '#8a5a1a', 0.78, 0.94), bv=0.012, gl=0.7, sh=0.4)
    S(cv, ell(0.5, 0.60, 0.44, 0.06), '#2a2a2a', bv=0.01, sh=0.5)
    top = ell(0.5, 0.55, 0.44, 0.30)
    S(cv, top, rgrad(0.36, 0.40, 0.6, '#3a3a40', '#08080a'), bv=0.03, gl=0.9, sh=0.3)
    D(cv, ring(0.5, 0.55, 0.40, 0.27, mw(0.012, 0.005)), '#c8a24a', gl=0.8)
    pal = ('#d83a2a', '#2a5ad8', '#e8c040', '#f0ece0', '#c84a8a')
    for i in range(14):
        a = 2 * math.pi * i / 14
        x, y = 0.5 + 0.30 * math.cos(a), 0.55 + 0.20 * math.sin(a)
        for k in (-1, 1):
            D(cv, rot(ell(x + k * 0.03, y, 0.03, 0.013), -math.degrees(a) + 90 + k * 40, x + k * 0.03, y), '#2a9a4a', gl=0.8)
        if i % 2 == 0:
            c = pal[(i // 2) % len(pal)]
            D(cv, star(x, y, 0.035, 5, 0.5), c, gl=0.9)
            D(cv, ell(x, y, 0.010), '#f0d040', gl=0.9)
    for x, d in ((0.40, 1), (0.60, -1)):                                     # two little birds in the middle
        D(cv, union(ell(x, 0.55, 0.045, 0.025), ell(x + d * 0.04, 0.535, 0.018), poly([(x - d * 0.04, 0.55), (x - d * 0.08, 0.52), (x - d * 0.075, 0.56)])), '#3a7ad8', gl=0.8)
        D(cv, ell(x - d * 0.005, 0.56, 0.02, 0.01), '#e8803a', gl=0.8)
    cv.add('#ffffff', blur(ell(0.36, 0.42, 0.12, 0.04), 0.02) * 0.25)


@building('industrial', 'interior')
def hz_synthetic_ruby_works(cv):
    thin(cv, line([(0.04, 0.12), (0.96, 0.12)], mw(0.022, 0.009)), COPPER, sh=0.3)       # gas and oxygen mains
    for x in (0.20, 0.50, 0.80):
        thin(cv, line([(x, 0.12), (x, 0.20)], mw(0.014, 0.006)), COPPER, sh=0.2)
        S(cv, union(rect(x - 0.05, 0.16, x + 0.05, 0.26), ell(x, 0.16, 0.05, 0.015)), '#f2f0ea', bv=0.012, gl=0.6, sh=0.35)   # powder hopper
        S(cv, rect(x - 0.022, 0.26, x + 0.022, 0.42), '#e8e6e0', bv=0.008, gl=0.6, sh=0.3)
        S(cv, rrect(x - 0.10, 0.40, x + 0.10, 0.76, 0.02), vgrad('#ffffff', '#c8c8c4', 0.40, 0.76), bv=0.016, gl=0.6, sh=0.4)  # the muffle
        win = rrect(x - 0.065, 0.45, x + 0.065, 0.70, 0.03)
        D(cv, win, '#1a0a14', depth=-1)
        cv.over('#7ab8ff', poly([(x - 0.015, 0.46), (x + 0.015, 0.46), (x, 0.54)]))
        cv.glow(ell(x, 0.50, 0.03, 0.04), '#5a8aff', 0.04, 0.9)
        S(cv, drop_shape(x, 0.60, 0.075), rgrad(x - 0.012, 0.58, 0.07, '#ff8a8a', '#a8101a'), bv=0.012, gl=0.9, sh=0.1, ol=0.4)   # the boule
        cv.glow(ell(x, 0.60, 0.03, 0.04), '#ff3040', 0.04, 0.7)
        D(cv, rect(x - 0.012, 0.64, x + 0.012, 0.70), '#c8ccd2')
        S(cv, rect(x - 0.11, 0.76, x + 0.11, 0.88), '#3a3a40', bv=0.008, sh=0.4)


def drop_shape(cx, cy, s):
    """a pear boule: round below, narrow at the top"""
    return union(ell(cx, cy + s * 0.12, s * 0.3, s * 0.32), poly([(cx - s * 0.26, cy + s * 0.04), (cx, cy - s * 0.45), (cx + s * 0.26, cy + s * 0.04)]))


@building('atomic', 'interior')
def hz_diamond_press_works(cv):
    yel, steel = '#e8b020', '#8a929c'
    for x in (0.16, 0.84):                                                            # columns of the press frame
        S(cv, rect(x - 0.05, 0.12, x + 0.05, 0.84), hgrad(lighten(steel, 0.2), darken(steel, 0.3), x - 0.05, x + 0.05), bv=0.016, gl=0.7, sh=0.4)
    S(cv, rrect(0.06, 0.08, 0.94, 0.24, 0.02), vgrad('#f4c840', '#a87810', 0.08, 0.24), bv=0.02, gl=0.6, sh=0.4)     # crosshead
    S(cv, rrect(0.06, 0.76, 0.94, 0.90, 0.02), vgrad('#f4c840', '#a87810', 0.76, 0.90), bv=0.02, gl=0.6, sh=0.4)     # bed
    cv.over('#1a1a1a', union(*[poly([(x, 0.90), (x + 0.04, 0.90), (x + 0.08, 0.76), (x + 0.04, 0.76)]) for x in np.arange(0.04, 0.94, 0.08)]) * rrect(0.06, 0.84, 0.94, 0.90, 0.02))
    S(cv, poly([(0.38, 0.24), (0.62, 0.24), (0.55, 0.43), (0.45, 0.43)]), vgrad('#c8ccd4', '#5a606a', 0.24, 0.43), bv=0.012, gl=0.8, sh=0.3)  # upper anvil
    S(cv, poly([(0.45, 0.57), (0.55, 0.57), (0.62, 0.76), (0.38, 0.76)]), vgrad('#c8ccd4', '#5a606a', 0.57, 0.76), bv=0.012, gl=0.8, sh=0.3)  # lower anvil
    belt = union(rect(0.24, 0.43, 0.76, 0.57), ell(0.24, 0.50, 0.04, 0.07), ell(0.76, 0.50, 0.04, 0.07))           # the ring-shaped belt
    S(cv, belt, vgrad('#e0e4ea', '#4a505a', 0.43, 0.57), bv=0.02, gl=0.9, sh=0.4)
    D(cv, ells([(x, 0.50, 0.012, 0.012) for x in np.arange(0.28, 0.74, 0.06)]), '#3a3e46')
    cv.glow(ell(0.5, 0.50, 0.03), '#ffd080', 0.04, 0.5)
    S(cv, union(ell(0.80, 0.94, 0.12, 0.03), rect(0.68, 0.91, 0.92, 0.94)), '#3a3e46', bv=0.006, sh=0.3)            # tray of grit
    for i in range(16):
        x, y = 0.70 + 0.20 * cv.rng.random(), 0.905 + 0.02 * cv.rng.random()
        cv.add('#ffffff', star(x, y, 0.012, 4, 0.2) * 0.9)


@building('nanotech', 'orbit', limb_y=0.96)
def hz_orbital_crystal_furnace(cv):
    for y in (0.20, 0.27):
        thin(cv, line([(0.0, y), (1.0, y)], mw(0.014, 0.005)), '#b8c0c8', sh=0.2)
    thin(cv, lines([((x, 0.20), (x + 0.04, 0.27)) for x in np.arange(0.0, 1.0, 0.08)] + [((x + 0.04, 0.27), (x + 0.08, 0.20)) for x in np.arange(0.0, 1.0, 0.08)], mw(0.008, 0.003)), '#9aa2ac', sh=0.1)
    solar_wing(cv, 0.12, 0.12, 0.20, 0.10)
    for x in (0.36, 0.64):
        thin(cv, line([(x, 0.27), (x + (0.5 - x) * 0.2, 0.36)], mw(0.014, 0.006)), '#c8ccd2', sh=0.2)
    S(cv, ring(0.5, 0.58, 0.28, 0.24, 0.10), vgrad('#f4f6f8', '#6a7280', 0.32, 0.84), bv=0.03, gl=0.8, sh=0.45)   # the ring furnace
    D(cv, ring(0.5, 0.58, 0.28, 0.24, 0.025), '#d8a84a', gl=0.9)
    cv.glow(ell(0.5, 0.58, 0.20, 0.17), '#a050ff', 0.06, 0.5)
    cv.add('#7a3ad8', ell(0.5, 0.58, 0.20, 0.17, soft=8) * 0.35)
    m = poly([(0.5, 0.44), (0.56, 0.50), (0.56, 0.64), (0.5, 0.71), (0.44, 0.64), (0.44, 0.50)])                  # the floating crystal
    S(cv, m, hgrad('#f0e0ff', '#7a3ab8', 0.44, 0.56), bv=0.01, gl=0.9, sh=0, ol=0.5)
    D(cv, poly([(0.5, 0.44), (0.56, 0.50), (0.5, 0.55), (0.44, 0.50)]), '#f8f0ff', gl=0.9)
    cv.glow(m, '#c890ff', 0.04, 0.7)


@building('nanotech', 'lab')
def hz_microgravity_gem_works(cv):
    cv.over('#c8d0da', lines([((x, 0.0), (x, 0.76)) for x in (0.2, 0.4, 0.6, 0.8)] + [((0.0, 0.38), (1.0, 0.38))], mw(0.008, 0.003)) * 0.6)
    pm = ell(0.82, 0.18, 0.12)                                                         # porthole onto space
    S(cv, ring(0.82, 0.18, 0.12, 0.12, 0.03), '#9aa4b0', bv=0.01, gl=0.6, sh=0.3)
    cv.over('#05060e', pm)
    K.stars(cv, 12, region=lambda x, y: (x - 0.82) ** 2 + (y - 0.18) ** 2 < 0.01)
    cv.over('#4a8ad8', ell(0.92, 0.30, 0.12) * pm)
    for k in (-1, 1):                                                                  # the clamps that hold the sphere
        S(cv, rect(0.47 + k * 0.38 - 0.03, 0.50, 0.47 + k * 0.38 + 0.03, 0.62), '#8a929c', bv=0.008, gl=0.6, sh=0.35)
    sph = ell(0.47, 0.56, 0.32)
    cv.over('#dff0ff', sph * 0.35)
    cv.mul(sph * 0.0, 1.0)
    gem(cv, 0.40, 0.52, 0.11, '#d01828')
    gem(cv, 0.60, 0.44, 0.07, '#e8f4ff')
    gem(cv, 0.57, 0.68, 0.06, '#f4f8ff', n=6)
    gem(cv, 0.30, 0.71, 0.045, '#e82838', n=6)
    S(cv, ring(0.47, 0.56, 0.32, 0.32, mw(0.016, 0.006)), '#e8f4ff', bv=0.006, gl=0.9, sh=0.3, ol=0.4)
    cv.add('#ffffff', arc(0.47, 0.56, 0.27, 0.27, 200, 250, mw(0.022, 0.009)) * 0.7)
    S(cv, rect(0.10, 0.86, 0.84, 0.92), '#8a929c', bv=0.008, gl=0.5, sh=0.35)


# ===================================================================================== World Wonders
def _sardis_extra(cv):
    # workers at the hearths and an official weighing gold bars
    for x, d in ((0.04, 1), (0.30, -1)):
        figure(cv, x, 0.92, 0.20, d=d, pose='work', coat='#e8dcc0', legs=SKINS[2], skin=SKINS[2], hat='hair')
    P = figure(cv, -0.12, 0.94, 0.24, d=1, pose='offer', coat='#7a2a4a', robe='#7a2a4a', hat='hair')
    scales(cv, -0.03, 0.76, 0.10, col=GOLD)
    gold_bar(cv, 1.08, 0.90, 0.10)
    gold_bar(cv, 1.16, 0.92, 0.10)
    figure(cv, 1.20, 0.92, 0.20, d=-1, pose='work', coat='#d8c8a0', legs=SKINS[3], skin=SKINS[3])


@wonder('ancient', 'country', flank=['trees'], people='none', splash=_sardis_extra, tod='day', ground='#8aa058')
def hz_gold_refinery_of_sardis(cv):
    # the acropolis crag of Sardis with its walls behind; the Pactolus stream; the refinery and its little hearths
    # the eroded crag: gullied fins of pale conglomerate on a green foot, walls along its jagged top
    hill = poly([(lx(-0.02), 0.66), (0.20, 0.58), (0.34, 0.50), (rx_(-0.02), 0.48), (rx_(-0.02), 0.74), (lx(-0.02), 0.74)])
    S(cv, hill, vgrad('#7a9a4a', '#4a6a2a', 0.48, 0.74), bv=0.02, gl=0.1, sh=0.2)
    top = ([] if ICON else [(-0.30, 0.56), (-0.18, 0.44), (-0.08, 0.46), (0.04, 0.38), (0.14, 0.44), (0.24, 0.48)]) + [(0.30, 0.52), (0.36, 0.34), (0.40, 0.36), (0.44, 0.24), (0.50, 0.27), (0.56, 0.20), (0.62, 0.24), (0.68, 0.22), (0.74, 0.30), (0.80, 0.29), (0.88, 0.42), (0.96, 0.50)] + ([] if ICON else [(1.06, 0.44), (1.16, 0.50), (1.30, 0.56)])
    o = 0 if ICON else 6
    crag = poly(top + [(top[-1][0], 0.62), (top[0][0], 0.62)])
    S(cv, crag, vgrad('#e0c89a', '#9a7a52', 0.2, 0.62), bv=0.02, gl=0.15, sh=0.3)
    cv.over('#7a5a3a', lines([((x, y + 0.03), (x - 0.02 + 0.01 * (i % 3), 0.60)) for i, (x, y) in enumerate(top[1:-1])], mw(0.012, 0.005)) * crag * 0.55)
    wall = union(*[poly([(x0, y0 + 0.01), (x0, y0 - 0.04), (x1, y1 - 0.04), (x1, y1 + 0.01)]) for (x0, y0), (x1, y1) in zip(top[3 + o:9 + o], top[4 + o:10 + o])])
    S(cv, wall, '#efe2c0', bv=0.006, gl=0.2, sh=0.3)
    S(cv, union(*[rect(x - 0.012, y - 0.07, x + 0.012, y - 0.03) for x, y in top[3 + o:10 + o:2]]), '#efe2c0', bv=0.004, sh=0.2)
    cv.over(vgrad('#9ad0f0', '#3a7ab8', 0.70, 1.0), poly([(0.80, 0.70), (0.86, 0.70), (rx_(-0.02), 0.84), (rx_(-0.02), 1.02), (0.70, 1.02)]) * 0.95)
    cv.add('#ffe080', lines([((0.80, 0.86), (0.86, 0.85)), ((0.84, 0.94), (0.92, 0.93))], mw(0.008, 0.003)) * 0.6)    # gold dust glints
    S(cv, rect(0.06, 0.58, 0.66, 0.74), vgrad('#d8a868', '#9a6a3a', 0.58, 0.74), bv=0.008, gl=0.15, sh=0.35)       # mud-brick refinery
    S(cv, rect(0.04, 0.55, 0.68, 0.59), '#7a5a3a', bv=0.006, sh=0.3)
    cv.over('#8a5a2a', lines([((0.06, y), (0.66, y)) for y in np.arange(0.62, 0.74, 0.03)], mw(0.005, 0.002)) * 0.4)
    D(cv, union(rect(0.14, 0.62, 0.22, 0.74), rect(0.42, 0.62, 0.50, 0.74)), '#3a2414', depth=-1)
    S(cv, rect(0.04, 0.80, 0.70, 0.86), '#a87a4a', bv=0.006, sh=0.3)                                               # the hearth row
    for x in (0.12, 0.27, 0.42, 0.57):
        S(cv, rect(x - 0.06, 0.76, x + 0.06, 0.81), '#7a5034', bv=0.006, sh=0.3)            # the hearth with its fire mouth
        D(cv, rect(x - 0.03, 0.775, x + 0.03, 0.81), '#ff9a2a', gl=0.8)
        cv.glow(rect(x - 0.03, 0.775, x + 0.03, 0.81), '#ff7a10', 0.04, 1.0)
        S(cv, union(ell(x, 0.73, 0.045, 0.035), rect(x - 0.03, 0.70, x + 0.03, 0.73)), '#c8703a', bv=0.012, gl=0.4, sh=0.2)   # clay pot
        cv.over('#ffe070', ell(x, 0.70, 0.03, 0.01))
        cv.glow(ell(x, 0.70, 0.03, 0.01), '#ffd040', 0.03, 0.9)
    gold_bar(cv, 0.80, 0.92, 0.16)


@wonder('medieval', 'hall', people='none', light=None)
def hz_pala_d_oro(cv):
    cv.fill(vgrad('#2a1a10', '#0e0806', 0.0, 1.0))
    apse = union(ell(0.5, 0.46, 0.62, 0.52) * band(-9, 0.46), rect(-0.12, 0.46, 1.12, 0.74))
    gold_mosaic(cv, apse)
    cv.mul(sub(band(-1, 2), apse), 0.6)
    if not ICON:                                   # side bays and the painted weekday cover swung open on its hinge
        for x in (-0.22, 1.22):
            gold_mosaic(cv, union(ell(x, 0.40, 0.1, 0.12) * band(-9, 0.40), rect(x - 0.1, 0.40, x + 0.1, 0.74)))
        S(cv, poly([(-0.02, 0.28), (-0.18, 0.24), (-0.18, 0.76), (-0.02, 0.74)]), '#5a3a26', bv=0.01, sh=0.4)
        for i in range(4):
            D(cv, poly([(-0.035 - 0.035 * i, 0.32 - 0.008 * i), (-0.06 - 0.035 * i, 0.31 - 0.008 * i), (-0.06 - 0.035 * i, 0.68), (-0.035 - 0.035 * i, 0.68)]), ('#8a2a24', '#2a4a8a', '#c8a24a', '#3a6a4a')[i])
        for x in (-0.06, 1.06, 1.16, -0.14):
            candle(cv, x, 0.94, 0.22, 0.014)
    # the altarpiece: upper register of seven, lower field of small enamelled saints, a large central panel
    S(cv, rect(0.06, 0.20, 0.94, 0.72), vgrad('#ffe48a', '#a8741a', 0.20, 0.72), bv=0.016, gl=0.9, sh=0.5)
    upper = [0.12 + 0.76 * (i + 0.5) / 7 for i in range(7)]
    for i, x in enumerate(upper):
        D(cv, union(rect(x - 0.04, 0.26, x + 0.04, 0.38), ell(x, 0.26, 0.04, 0.025)), '#1a3a9a' if i % 2 else '#a82a2a', gl=0.6, depth=-1)
        D(cv, ell(x, 0.29, 0.016), '#f0c860', gl=0.8)
        D(cv, rect(x - 0.016, 0.31, x + 0.016, 0.37), '#f0c860', gl=0.8)
    for r_ in range(3):
        for c in range(8):
            x = 0.12 + (c + 0.5) * 0.76 / 8
            if 0.38 < x < 0.62:
                continue
            y = 0.45 + r_ * 0.085
            D(cv, rect(x - 0.03, y - 0.035, x + 0.03, y + 0.035), ('#1a3a9a', '#2a7a6a', '#a82a2a')[(r_ + c) % 3], gl=0.6, depth=-1)
            D(cv, union(ell(x, y - 0.012, 0.010), rect(x - 0.01, y, x + 0.01, y + 0.03)), '#f0c860', gl=0.8)
    D(cv, union(rect(0.40, 0.42, 0.60, 0.68), ell(0.5, 0.42, 0.10, 0.05)), '#1a3a9a', gl=0.6, depth=-1)
    D(cv, ell(0.5, 0.55, 0.075, 0.11), '#e0b040', gl=0.9)                                    # the throned central figure as a mandorla
    D(cv, union(ell(0.5, 0.49, 0.025), poly([(0.47, 0.52), (0.53, 0.52), (0.55, 0.63), (0.45, 0.63)])), '#fff0b0', gl=0.9)
    pearls = [(x, y) for y in (0.21, 0.40, 0.715) for x in np.arange(0.08, 0.93, 0.03)]
    cv.over('#fffaf0', ells([(x, y, 0.006, 0.006) for x, y in pearls]))
    for i, x in enumerate(np.arange(0.10, 0.92, 0.1)):
        gem(cv, x, 0.40, 0.016, ('#d01828', '#18a050', '#2050d0')[i % 3], glint=False)
    S(cv, rect(0.14, 0.74, 0.86, 0.94), vgrad('#f0e8dc', '#a89a8a', 0.74, 0.94), bv=0.01, sh=0.4)            # the high altar
    D(cv, rect(0.14, 0.74, 0.86, 0.78), '#e8dcc8')
    for x in (0.10, 0.90):
        candle(cv, x, 0.94, 0.26, 0.016)


def _throne_hall(cv):
    # Diwan-i-Khas: white marble piers, scalloped arches, inlaid flowers; courtiers in white bow at both sides
    for x in (-0.2, -0.05, 1.05, 1.2):
        figure(cv, x, 0.95, 0.25, d=1 if x < 0.5 else -1, pose='offer', coat='#f4f2ea', robe='#f4f2ea', hat='turban', hatc='#e8c040')


@wonder('medieval', 'hall', people='none', splash=_throne_hall)
def hz_peacock_throne(cv):
    marble = '#f4f0e8'
    cv.fill(vgrad('#efe8dc', '#c8bca8', 0.0, 0.8))
    cv.over(vgrad('#d8ccb8', '#9a8e7a', 0.80, 1.0), band(0.80, 1.02))
    xs = [0.5] if ICON else [-0.30, 0.0, 0.5, 1.0, 1.30]
    for x in xs:                                             # multifoil arches of the hall
        w = 0.62 if x == 0.5 else 0.40
        hole = union(rect(x - w / 2, 0.30, x + w / 2, 0.82), ell(x, 0.30, w / 2, w * 0.36))
        for k in (-2, -1, 0, 1, 2):
            hole = union(hole, ell(x + k * w * 0.2, 0.30 - w * 0.36 * math.cos(k * 0.6) + 0.03, w * 0.12, w * 0.1))
        S(cv, sub(rect(x - w / 2 - 0.06, 0.02, x + w / 2 + 0.06, 0.82), hole), vgrad('#ffffff', '#d8d0c0', 0.0, 0.82), bv=0.01, gl=0.2, sh=0.3)
        D(cv, hole, vgrad('#e8dccb', '#b8a88e', 0.1, 0.82), depth=-1)
        for y in (0.44, 0.60):
            for k in (-1, 1):
                fx = x + k * (w / 2 + 0.03)
                D(cv, star(fx, y, 0.018, 5, 0.5), '#c83a3a', gl=0.6)
                D(cv, ell(fx, y + 0.03, 0.01, 0.018), '#2a8a4a', gl=0.6)
    # the throne: gold bed on short legs, cushions, canopy on emerald-studded pillars, two peacocks above
    S(cv, rect(0.24, 0.66, 0.76, 0.76), vgrad('#ffe080', '#a8741a', 0.66, 0.76), bv=0.012, gl=0.9, sh=0.45)
    for x in (0.27, 0.73):
        S(cv, rect(x - 0.025, 0.76, x + 0.025, 0.84), '#c89a2a', bv=0.006, gl=0.8, sh=0.3)
    S(cv, rrect(0.30, 0.58, 0.70, 0.67, 0.03), '#b8202a', bv=0.02, gl=0.4, sh=0.3)
    S(cv, rrect(0.34, 0.50, 0.66, 0.60, 0.04), '#8a1a3a', bv=0.02, gl=0.4, sh=0.3)
    for x in (0.27, 0.73):
        S(cv, rect(x - 0.018, 0.44, x + 0.018, 0.66), vgrad('#ffe080', '#a8741a', 0.44, 0.66), bv=0.006, gl=0.9, sh=0.3)
        for y in (0.49, 0.57):
            gem(cv, x, y, 0.02, '#18a050', glint=False)
    S(cv, poly([(0.20, 0.46), (0.80, 0.46), (0.74, 0.38), (0.26, 0.38)]), vgrad('#ffe48a', '#b8801a', 0.38, 0.46), bv=0.012, gl=0.9, sh=0.35)
    cv.over('#fffaf0', ells([(x, 0.475, 0.008, 0.008) for x in np.arange(0.22, 0.79, 0.03)]))
    for x in np.arange(0.30, 0.71, 0.1):
        gem(cv, x, 0.42, 0.018, '#d01828', glint=False)
    # art fix pass (it read as a canopied bed): ONE great jewelled peacock on the canopy, its tail spread in a full fan,
    # a round bolster against which the emperor sat, and the gold steps of the dais
    fx, fy, R = 0.5, 0.36, 0.30
    fan = pie(fx, fy, R, 180, 360)
    S(cv, fan, rgrad(fx, fy, R, '#3ac08a', '#0e4a3a'), bv=0.012, gl=0.5, sh=0.35, ol=0.55)
    cv.over('#0a3a2a', lines([((fx, fy), (fx + R * math.cos(math.radians(a)), fy + R * math.sin(math.radians(a)))) for a in range(185, 360, 10)], mw(0.004, 0.0015)) * fan * 0.6)
    for rr, n in ((0.26, 11), (0.18, 8)):
        for i in range(n):
            a = math.radians(180 + 180 * (i + 0.5) / n)
            x, y = fx + rr * math.cos(a), fy + rr * math.sin(a)
            D(cv, ell(x, y, 0.022, 0.024), GOLD, gl=0.8)
            D(cv, ell(x, y, 0.012, 0.013), '#1a3aa8', gl=0.8)
    S(cv, union(ell(fx, fy + 0.005, 0.055, 0.05), taper([(fx, fy - 0.02), (fx + 0.01, fy - 0.11)], 0.045, 0.025)), rgrad(fx - 0.01, fy - 0.05, 0.08, '#4a8ae8', '#0e2a7a'), bv=0.012, gl=0.85, sh=0.3)
    S(cv, ell(fx + 0.012, fy - 0.12, 0.022), '#1a4ab8', bv=0.006, gl=0.85, sh=0.1)
    S(cv, poly([(fx + 0.03, fy - 0.125), (fx + 0.06, fy - 0.115), (fx + 0.03, fy - 0.108)]), GOLD, bv=0.003, sh=0)
    for i in range(3):
        thin(cv, line([(fx + 0.01, fy - 0.14), (fx - 0.01 + 0.012 * i, fy - 0.18)], mw(0.005, 0.002)), GOLD, sh=0)
    D(cv, ell(fx, fy + 0.01, 0.022, 0.016), '#d01828', gl=0.9)
    S(cv, rrect(0.31, 0.53, 0.69, 0.60, 0.035), vgrad('#d84a5a', '#8a1a3a', 0.53, 0.60), bv=0.02, gl=0.5, sh=0.3)   # the round bolster
    for k in range(3):                                                                    # the gold steps of the dais
        S(cv, rect(0.18 - 0.04 * k, 0.84 + 0.035 * k, 0.82 + 0.04 * k, 0.875 + 0.035 * k), vgrad('#ffe080', '#a8741a', 0.84 + 0.035 * k, 0.875 + 0.035 * k), bv=0.006, gl=0.8, sh=0.35)


def _gobelins_court(cv):
    # the king in a plumed hat with two courtiers, craftsmen in aprons at the right; silver furniture and carpets
    for x, c in ((-0.13, '#2a4a8a'), (1.13, '#7a2a2a')):            # finished tapestries on the walls
        S(cv, rect(x - 0.09, 0.12, x + 0.09, 0.50), c, bv=0.006, gl=0.1, sh=0.35)
        D(cv, rect(x - 0.07, 0.15, x + 0.07, 0.47), '#d8c08a', gl=0.1)
        D(cv, union(ell(x, 0.30, 0.04, 0.06), rect(x - 0.05, 0.38, x + 0.05, 0.46)), '#5a7a3a', gl=0.1)
        D(cv, ell(x, 0.24, 0.025), '#e8b040', gl=0.5)
    P = figure(cv, -0.01, 0.93, 0.27, d=1, pose='point', coat='#2a3a9a', legs='#d8c8a0', hat='wig', hatc='#5a3a22')
    hx, hy = P['h']
    S(cv, union(ell(hx, hy - 0.022, 0.035, 0.008), ell(hx, hy - 0.032, 0.018, 0.014)), '#1a1a1a', bv=0.004, sh=0)      # plumed hat
    S(cv, union(*[ell(hx - 0.012 - 0.012 * i, hy - 0.045 - 0.006 * i, 0.016, 0.009) for i in range(3)]), '#f4f2ec', bv=0.004, sh=0)
    figure(cv, -0.11, 0.92, 0.25, d=1, coat='#8a2a3a', legs='#3a2a2a', hat='wig')
    figure(cv, -0.20, 0.92, 0.24, d=1, coat='#4a6a3a', legs='#3a2a2a', hat='wig')
    for x in (1.08, 1.20):
        figure(cv, x, 0.93, 0.25, d=-1, pose='offer', coat='#e8dcc0', legs='#5a4a3a', hat='hair')
    S(cv, poly([(1.02, 0.95), (1.26, 0.95), (1.30, 0.99), (0.98, 0.99)]), '#a83a2a', bv=0.006, sh=0.2)
    vase(cv, 1.14, 0.74, 0.12, col='#d8dce2', deco=None, kind='jar')


@wonder('renaissance', 'interior', people='none', splash=_gobelins_court)
def hz_gobelins_manufactory(cv):
    # a high-warp loom: two uprights, rollers, the tapestry half woven, golden vessels heaped below
    for x in (0.11, 0.89):
        S(cv, rect(x - 0.03, 0.06, x + 0.03, 0.80), vgrad('#8a5a32', '#4a2e1a', 0.06, 0.80), bv=0.01, gl=0.3, sh=0.4)
    for y in (0.10, 0.68):
        S(cv, union(rect(0.10, y - 0.022, 0.90, y + 0.022), ell(0.10, y, 0.02, 0.022), ell(0.90, y, 0.02, 0.022)), '#6a4424', bv=0.012, gl=0.4, sh=0.35)
    tap = rect(0.15, 0.13, 0.85, 0.52)
    S(cv, tap, '#1e3a8a', bv=0.006, gl=0.1, sh=0.2)
    D(cv, rect(0.19, 0.17, 0.81, 0.48), '#d8c08a', gl=0.1)
    cv.over('#e8b040', ells([(x, 0.15, 0.008, 0.008) for x in np.arange(0.18, 0.83, 0.04)] + [(x, 0.50, 0.008, 0.008) for x in np.arange(0.18, 0.83, 0.04)]))
    D(cv, rect(0.19, 0.38, 0.81, 0.48), '#8a6a3a', gl=0.1)                                       # the woven scene: the king visits
    D(cv, union(rect(0.19, 0.17, 0.33, 0.38), poly([(0.19, 0.17), (0.33, 0.17), (0.33, 0.25)])), '#7a8aa8', gl=0.1)
    for x, c, hgt in ((0.30, '#2a3aa0', 0.18), (0.40, '#a82a2a', 0.16), (0.58, '#5a7a3a', 0.15), (0.70, '#e8d8b0', 0.15)):
        D(cv, union(rect(x - 0.03, 0.46 - hgt * 0.75, x + 0.03, 0.46), ell(x, 0.46 - hgt * 0.85, 0.022)), c, gl=0.2)
    D(cv, union(*[ell(0.30 - 0.012 * i, 0.27 - 0.012 * i, 0.016, 0.01) for i in range(3)]), '#f4f2ec')
    for x in (0.52, 0.64, 0.76):
        D(cv, union(ell(x, 0.44, 0.022, 0.02), rect(x - 0.008, 0.40, x + 0.008, 0.44)), '#e8b040', gl=0.6)
    cv.over('#f4ecd8', lines([((x, 0.52), (x, 0.66)) for x in np.arange(0.17, 0.84, 0.022)], mw(0.006, 0.0025)))  # bare warp below
    for x in (0.36, 0.56):
        S(cv, rot(rrect(x - 0.05, 0.56, x + 0.05, 0.58, 0.01), 8, x, 0.57), '#c8a060', bv=0.004, sh=0.2)        # bobbins
    for x, s_, k in ((0.24, 0.20, 'baluster'), (0.48, 0.24, 'flask'), (0.72, 0.20, 'baluster')):                  # heaped gold vessels
        vase(cv, x, 0.86 - s_ * 0.38, s_, col=GOLD, deco=None, kind=k)
    vase(cv, 0.36, 0.89, 0.12, col='#d8dce2', deco=None, kind='bowl')
    vase(cv, 0.62, 0.89, 0.12, col=GOLD, deco=None, kind='bowl')


def _vault_visitors(cv):
    for x, c, h in ((-0.16, '#7a2a3a', 'wig'), (-0.06, '#2a4a7a', 'wig'), (1.08, '#4a5a3a', 'wig'), (1.18, '#8a6a9a', 'bun')):
        if h == 'bun':
            figure(cv, x, 0.95, 0.26, d=-1, coat=c, robe=c, hat=h)
        else:
            figure(cv, x, 0.95, 0.27, d=1 if x < 0.5 else -1, pose='point' if x in (-0.06, 1.08) else 'stand', coat=c, legs='#e8e0d0', hat=h)


@wonder('renaissance', 'hall', national=True, people='none', splash=_vault_visitors)
def hz_capstone_jewel(cv):
    # a mirrored baroque cabinet: green walls, mirror panels in gilt frames, a gilded etagere with the Court of the
    # Grand Mogul on its stage, the Dresden Green diamond above
    cv.fill(vgrad('#2a6a4a', '#123a28', 0.0, 0.80))
    cv.over(vgrad('#8a2a24', '#3a1210', 0.80, 1.0), band(0.80, 1.02))
    for x in ([0.5] if ICON else [-0.18, 0.5, 1.18]):
        mm = union(rect(x - 0.30, 0.14, x + 0.30, 0.78), ell(x, 0.14, 0.30, 0.10))
        S(cv, union(rect(x - 0.33, 0.12, x + 0.33, 0.80), ell(x, 0.12, 0.33, 0.12)), vgrad('#ffe48a', '#9a6a1a', 0.0, 0.8), bv=0.016, gl=0.9, sh=0.4)
        cv.over(vgrad('#e8eef4', '#7a8a9a', 0.04, 0.78), mm)
        cv.add('#ffffff', mm * blur(poly([(x - 0.30, 0.20), (x - 0.12, 0.10), (x + 0.02, 0.10), (x - 0.30, 0.50)]), 0.02) * 0.35)
        for k in (-1, 1):                                                                     # candle flames in the glass
            cv.glow(ell(x + k * 0.2, 0.30, 0.012, 0.018), '#ffcc66', 0.03, 0.6)
    for y, w in ((0.74, 0.62), (0.56, 0.46), (0.40, 0.30)):                                   # the gilt etagere
        S(cv, rect(0.5 - w / 2, y, 0.5 + w / 2, y + 0.035), vgrad('#ffe48a', '#a8741a', y, y + 0.035), bv=0.01, gl=0.9, sh=0.4)
        for k in (-1, 1):
            S(cv, union(ell(0.5 + k * (w / 2 - 0.02), y + 0.06, 0.018, 0.03), rect(0.5 + k * (w / 2 - 0.02) - 0.01, y + 0.03, 0.5 + k * (w / 2 - 0.02) + 0.01, y + 0.16)), GOLD, bv=0.006, gl=0.8, sh=0.2)
    for x in (0.25, 0.75):                                                                    # golden vessels on the bottom shelf
        vase(cv, x, 0.66, 0.14, col=GOLD, deco=None, kind='flask')
    S(cv, rect(0.36, 0.67, 0.64, 0.74), vgrad('#ffe48a', '#a8741a', 0.67, 0.74), bv=0.008, gl=0.9, sh=0.3)  # the stage of the Mogul's court
    for i, x in enumerate(np.arange(0.39, 0.62, 0.035)):
        D(cv, union(ell(x, 0.635 - 0.01 * (i % 2), 0.008), rect(x - 0.007, 0.64 - 0.01 * (i % 2), x + 0.007, 0.67)), '#fff0a0' if i % 2 else '#e8b040', gl=0.9)
    S(cv, union(ell(0.5, 0.60, 0.04, 0.03), rect(0.47, 0.60, 0.53, 0.65)), '#f0f0f0', bv=0.006, gl=0.6, sh=0.2)      # the white elephant
    for x in (0.38, 0.62):
        vase(cv, x, 0.50, 0.10, col='#f4ecd8', deco=None, kind='jar')
    cy = 0.30
    S(cv, union(ell(0.5, cy, 0.105), rect(0.47, cy + 0.08, 0.53, 0.40)), rgrad(0.47, cy - 0.03, 0.13, '#fff4c0', '#a8741a'), bv=0.016, gl=0.9, sh=0.4)   # the hat clasp
    cv.over('#ffffff', ells([(0.5 + 0.095 * math.cos(a), cy + 0.095 * math.sin(a), 0.014, 0.014) for a in np.linspace(0, 6.28, 13)[:-1]]))
    gem(cv, 0.5, cy, 0.075, '#2ab86a')
    cv.glow(ell(0.5, cy, 0.07), '#6aff9a', 0.06, 0.5)


if __name__ == '__main__':
    run(__name__, ICONS, 'r11_rj')
