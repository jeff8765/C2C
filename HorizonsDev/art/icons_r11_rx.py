"""Round 11 "Grandeur" - thread RX "the Helix": 13 ids (8 buildings, 4 World Wonders, 1 capstone National Wonder),
icon + splash from one scene each.  Painter r11-art-b5, 2026-11-28.  Requests: staging/RX/art_RX.tsv.

    python icons_r11_rx.py [ids] [--procs 4]                        -> art/out/r11_rx/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rx.py; Remove-Item Env:PAINT_MODE

From the stained slide and the specimen jar to the pea bed and the sequencer.  Medical pictures use neutral signs
(a drip bag with a helix, a bed) - never a red cross."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC
from icons_r8_units_a import fig as _fig
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.06, XMAX + 0.06


# ===================================================================================== own helpers
MORE_POSES = {
    'bend': dict(h=(0.20, 0.70), n=(0.14, 0.64), p=(-0.02, 0.44), l1=[(0.08, 0.24), (0.10, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.22, 0.48), (0.30, 0.36)], a2=[(0.16, 0.50), (0.24, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'note': dict(h=(0.02, 0.90), n=(0.0, 0.79), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.10, 0.62), (0.16, 0.68)], a2=[(0.08, 0.60), (0.14, 0.62)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2):
    """person() plus round-8 hats (top, bowler, wig ...), extra poses and a long robe (copied from icons_r11_wm)."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    if robe is not None:
        P.pop('l1', None)
        P.pop('l2', None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, base), (p_[0] - s * 0.15, base)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], base), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
    return P


def jar(cv, x, base, w, h, liquid='#c8a050', specimen='#f0e0d0', lid='#3a2a1c'):
    """a glass specimen jar: liquid, a pale specimen, a dark lid"""
    m = rrect(x - w / 2, base - h, x + w / 2, base, w * 0.15)
    cv.over(liquid, m * 0.75)
    S(cv, ell(x, base - h * 0.45, w * 0.26, h * 0.24), specimen, bv=w * 0.1, gl=0.3, sh=0, ol=0.35)
    cv.add('#ffffff', m * blur(rect(x - w * 0.38, base - h * 0.95, x - w * 0.22, base - h * 0.08), 0.004) * 0.5)
    D(cv, sub(m, rrect(x - w / 2 + 0.006, base - h + 0.006, x + w / 2 - 0.006, base - 0.004, w * 0.12)), '#d8ecec', ol=0.4)
    S(cv, rect(x - w * 0.54, base - h - h * 0.12, x + w * 0.54, base - h + h * 0.02), lid, bv=0.004, gl=0.4, sh=0.2)


def skeleton(cv, x, base, s, col='#efe6d0', d=1):
    """a mounted horse skeleton in profile, s = body length (from the r8 horse proportions, as bones)"""
    Q = lambda a, b: (x + d * a * s, base - b * s)
    lw = max(s * 0.05, mw(0.008, 0.003))
    thin(cv, line([Q(-0.45, 0.70), Q(-0.10, 0.74), Q(0.30, 0.72), Q(0.45, 0.86)], lw * 1.3), col, sh=0.2)           # spine and neck
    thin(cv, line([Q(-0.45, 0.70), Q(-0.60, 0.40)], lw * 0.8), col, sh=0.1)                                         # tail
    for t in np.linspace(-0.25, 0.25, 7):                                                                           # ribs
        thin(cv, line([Q(t, 0.73), Q(t + 0.04, 0.55), Q(t, 0.42)], lw * 0.6), col, sh=0.1)
    for a in (-0.38, 0.28):
        thin(cv, line([Q(a, 0.70), Q(a + 0.04, 0.38), Q(a - 0.02, 0.0)], lw), col, sh=0.15)
        thin(cv, line([Q(a + 0.06, 0.70), Q(a + 0.10, 0.36), Q(a + 0.06, 0.0)], lw * 0.9), darken(col, 0.15), sh=0.1)
    S(cv, poly([Q(0.40, 0.90), Q(0.52, 0.94), Q(0.70, 0.78), Q(0.66, 0.72), Q(0.46, 0.80)]), col, bv=s * 0.04, gl=0.4, sh=0.2)   # skull
    D(cv, ell(*Q(0.50, 0.86), s * 0.03), '#3a3428')
    S(cv, ell(*Q(-0.40, 0.66), s * 0.09, s * 0.06), col, bv=s * 0.03, gl=0.3, sh=0.1)                                   # pelvis


def pea_plant(cv, x, base, h, rng, flower='#f4f2f6', alt='#a86ac8'):
    """a climbing pea on its hazel stick: twining stem, paired leaves, flowers and pods"""
    thin(cv, line([(x, base), (x + 0.004, base - h)], mw(0.012, 0.004)), '#8a6a42', sh=0.2)
    pts = [(x + 0.018 * math.sin(t * 9), base - h * t) for t in np.linspace(0.0, 0.96, 18)]
    thin(cv, line(pts, mw(0.01, 0.004)), '#4a8a2a', sh=0.1)
    for i, (px, py) in enumerate(pts[2::2]):
        k = 1 if i % 2 else -1
        S(cv, rot(ell(px + k * 0.025, py, 0.024, 0.013), -k * 25, px + k * 0.025, py), '#5aa83a', bv=0.006, gl=0.3, sh=0.15, ol=0.4)
        r = rng.random()
        if r < 0.35:
            S(cv, ell(px - k * 0.02, py - 0.01, 0.016, 0.014), flower if rng.random() < 0.6 else alt, bv=0.005, gl=0.4, sh=0.1, ol=0.4)
        elif r < 0.55:
            S(cv, rot(ell(px - k * 0.02, py + 0.01, 0.022, 0.008), k * 60, px - k * 0.02, py + 0.01), '#7ac84a', bv=0.004, gl=0.5, sh=0.1, ol=0.4)


def glasshouse(cv, x0, x1, base, h, frame='#f2f2ee'):
    """a Victorian ridge glasshouse: low brick wall, glazed sides and a pitched glazed roof"""
    cx = (x0 + x1) / 2
    S(cv, rect(x0, base - h * 0.18, x1, base), BRICK, bv=0.006, sh=0.3)
    body = union(rect(x0, base - h * 0.62, x1, base - h * 0.18), poly([(x0 - 0.01, base - h * 0.60), (cx, base - h), (x1 + 0.01, base - h * 0.60)]))
    cv.over(vgrad('#d8f0f8', '#7ab0c8', base - h, base), body * 0.85)
    cv.add('#ffffff', body * blur(poly([(x0, base - h * 0.6), (x0 + (x1 - x0) * 0.3, base - h * 0.6), (x0 + (x1 - x0) * 0.1, base - h * 0.2)]), 0.01) * 0.35)
    segs = [((x, base - h * 0.62), (x, base - h * 0.18)) for x in np.linspace(x0, x1, 8)] + [((x0, base - h * 0.62), (x1, base - h * 0.62)), ((x0 - 0.01, base - h * 0.60), (cx, base - h)), ((cx, base - h), (x1 + 0.01, base - h * 0.60))]
    segs += [((x0 + (cx - x0) * t, base - h * 0.60 - h * 0.4 * t), (x0 + (cx - x0) * t, base - h * 0.62)) for t in np.linspace(0.2, 0.8, 4)]
    segs += [((x1 - (x1 - cx) * t, base - h * 0.60 - h * 0.4 * t), (x1 - (x1 - cx) * t, base - h * 0.62)) for t in np.linspace(0.2, 0.8, 4)]
    thin(cv, lines(segs, mw(0.008, 0.003)), frame, sh=0.15, ol=0.35)


def sequencer(cv, x, base, w, h, screen='#5ae8ff'):
    """a capillary DNA sequencer: a grey box with a glass door, a small glowing screen and a status light"""
    S(cv, rrect(x - w / 2, base - h, x + w / 2, base, w * 0.06), vgrad('#e2e6ea', '#8a9098', base - h, base), bv=0.012, gl=0.5, sh=0.4)
    D(cv, rect(x - w * 0.40, base - h * 0.80, x + w * 0.10, base - h * 0.20), '#4a5868', depth=-1)
    cv.add('#ffffff', blur(rect(x - w * 0.38, base - h * 0.78, x - w * 0.28, base - h * 0.22), 0.004) * 0.3)
    S(cv, rect(x + w * 0.18, base - h * 0.80, x + w * 0.42, base - h * 0.60), '#0a1420', bv=0.004, gl=0.6, sh=0, ol=0.5)
    cv.over(screen, rect(x + w * 0.20, base - h * 0.76, x + w * 0.40, base - h * 0.70))
    cv.over(screen, rect(x + w * 0.20, base - h * 0.68, x + w * 0.33, base - h * 0.64) * 0.7)
    cv.glow(rect(x + w * 0.18, base - h * 0.80, x + w * 0.42, base - h * 0.60), screen, 0.02, 0.4)
    glowdot(cv, x + w * 0.30, base - h * 0.30, max(w * 0.03, 0.005), '#7aff7a', 0.8)


def georgian(cv, cx, base, w, h, wall='#efe6d0', roof='#5a5e66', bow=True, storeys=3):
    """a plain Georgian country house: rendered block, hip roof, sash windows, a full-height bow"""
    b = house(cv, cx, base, w, h, wall=wall, roof='hip', roofc=roof, rh=h * 0.28, windows='rows', winc='#3a4a5a', door=False, storeys=storeys)
    if bow:
        bw = w * 0.26
        m = union(rect(cx - bw / 2, base - h, cx + bw / 2, base), ell(cx, base, bw / 2, bw * 0.12))
        S(cv, m, hgrad(lighten(wall, 0.1), darken(wall, 0.18), cx - bw / 2, cx + bw / 2), bv=bw * 0.3, gl=0.3, sh=0.4)
        for r in range(storeys):
            yc = base - h + (r + 0.5) * h / storeys
            for k in (-0.28, 0.0, 0.28):
                D(cv, rect(cx + k * bw - bw * 0.09, yc - h / storeys * 0.25, cx + k * bw + bw * 0.09, yc + h / storeys * 0.22), '#3a4a5a', depth=-1)
        S(cv, ell(cx, base - h - 0.005, bw / 2 + 0.01, bw * 0.10) * band(-9, base - h + 0.01), roof, bv=0.006, sh=0.2)
    return b


def sweet_peas(cv, x0, x1, base, h, rng, n=None):
    """a row of tall sweet peas on canes, flowering in pink, purple, white and crimson"""
    cols = ['#f48ab8', '#b86ad8', '#f8f4f8', '#d83a6a', '#f8b8d0', '#8a5ac8']
    n = n or int((x1 - x0) / 0.05)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        thin(cv, line([(x, base), (x + 0.004, base - h)], mw(0.008, 0.003)), '#9a7a4a', sh=0.1)
        S(cv, ell(x, base - h * 0.45, 0.028, h * 0.46), '#4a8a32', bv=0.01, gl=0.2, sh=0.2, ol=0.35)
        for _ in range(5):
            fx, fy = x + rng.uniform(-0.024, 0.024), base - h * rng.uniform(0.25, 0.95)
            S(cv, ell(fx, fy, 0.014, 0.012), cols[int(rng.integers(len(cols)))], bv=0.004, gl=0.4, sh=0.1, ol=0.35)


# ===================================================================================== Industrial (7)
@building('industrial', 'interior')
def hz_histology_laboratory(cv):
    S(cv, rect(XL, 0.62, XR, 1.05), vgrad('#7a5432', '#4a3220', 0.62, 1.0), bv=0.006, sh=0.2)                 # the bench top
    thin(cv, line([(0.80, 0.60), (0.80, 0.30)], mw(0.03, 0.012)), '#3a3e46', sh=0.3)                          # a brass microscope behind
    S(cv, rot(rect(0.70, 0.12, 0.76, 0.38), -20, 0.73, 0.25), BRASS, bv=0.01, gl=0.7, sh=0.3)
    S(cv, poly([(0.70, 0.62), (0.92, 0.62), (0.90, 0.58), (0.72, 0.58)]), '#2a2a30', bv=0.006, sh=0.3)
    slide = rot(rect(0.08, 0.58, 0.72, 0.76), 10, 0.40, 0.67)
    S(cv, slide, vgrad('#f4fcff', '#b8d8e4', 0.58, 0.76), bv=0.008, gl=0.9, sh=0.4, ol=0.45)                  # the glass slide
    D(cv, rot(rect(0.08, 0.58, 0.22, 0.76), 10, 0.40, 0.67), '#f2f2ee')                                     # frosted end
    sec = rot(ell(0.46, 0.67, 0.15, 0.065), 10, 0.40, 0.67)
    S(cv, sec, rgrad(0.44, 0.65, 0.16, '#f4a8c8', '#c84a8a'), bv=0.01, gl=0.3, sh=0, ol=0.4)                # stained section
    rng = cv.rng
    for _ in range(26):
        x, y = 0.33 + 0.26 * rng.random(), 0.62 + 0.10 * rng.random()
        cv.over('#5a2a8a', ell(x, y, 0.008, 0.006) * sec * 0.9)
    S(cv, union(rect(0.12, 0.30, 0.30, 0.56), rect(0.17, 0.22, 0.25, 0.30), ell(0.21, 0.56, 0.09, 0.015)), vgrad('#8a4ac8', '#3a1a6a', 0.22, 0.56), bv=0.02, gl=0.8, sh=0.4)   # violet dye
    S(cv, rect(0.16, 0.18, 0.26, 0.23), '#2a2a2e', bv=0.006, gl=0.5, sh=0.3)
    D(cv, rect(0.14, 0.38, 0.28, 0.48), '#f2e8d0')


@wonder('industrial', 'hall', people='none', horizon=0.82)
def hz_virchow_pathological_museum(cv):
    """Rudolf Virchow's Pathological Museum at the Charite, Berlin (opened 1899): jars on tiers of shelves."""
    wood = '#4a2e1c'
    if ICON:
        for y in (0.14, 0.38, 0.62):
            S(cv, rect(0.02, y + 0.20, 0.98, y + 0.235), wood, bv=0.006, gl=0.3, sh=0.4)
            for i, x in enumerate(np.arange(0.12, 0.92, 0.155)):
                h = 0.15 + 0.03 * ((i + int(y * 10)) % 3)
                jar(cv, x, y + 0.20, 0.11, h, liquid=('#c8a050', '#9ab878', '#d8b860')[(i + int(y * 10)) % 3])
        for x in (0.02, 0.98):
            S(cv, rect(x - 0.03, 0.0, x + 0.03, 1.0), wood, bv=0.008, sh=0.3)
        return
    room(cv, (0.24, 0.12, 0.76, 0.62), (0.5, 0.40), '#d8d4c8', '#7a6a58', ceil='#c8c4b8')
    for x in (0.30, 0.42, 0.58, 0.70):                                                                    # far windows
        cv.over('#e8f0f4', rect(x - 0.03, 0.18, x + 0.03, 0.42))
    for k in (-1, 1):
        for i, t in enumerate((0.0, 0.35, 0.6, 0.78)):                                                    # iron columns down the hall
            x = 0.5 + k * (0.26 + 0.9 * (1 - t) ** 1.6)
            top_, bot = 0.12 - 0.5 * (1 - t) ** 1.6, 0.62 + 0.45 * (1 - t) ** 1.6
            S(cv, rect(x - 0.012 - 0.02 * (1 - t), top_, x + 0.012 + 0.02 * (1 - t), bot), '#3a4048', bv=0.006, gl=0.4, sh=0.3)
        for j, (t0, t1) in enumerate(((0.0, 0.35), (0.35, 0.6), (0.6, 0.78))):                            # tiered shelves of jars between them
            for lv in range(3):
                xa = 0.5 + k * (0.26 + 0.9 * (1 - t0) ** 1.6)
                xb = 0.5 + k * (0.26 + 0.9 * (1 - t1) ** 1.6)
                ya = 0.66 + 0.40 * (1 - t0) ** 1.6 - lv * (0.14 + 0.18 * (1 - t0) ** 1.6)
                yb = 0.62 + 0.40 * (1 - t1) ** 1.6 - lv * (0.14 + 0.18 * (1 - t1) ** 1.6)
                S(cv, line([(xa, ya), (xb, yb)], 0.010 * (1.5 - j * 0.4)), wood, bv=0.003, sh=0.2)
                for u in np.linspace(0.12, 0.88, 4):
                    jx, jy = xa + (xb - xa) * u, ya + (yb - ya) * u
                    sz = 0.05 * (1 - (t0 + (t1 - t0) * u)) ** 1.2 + 0.012
                    jar(cv, jx, jy, sz * 0.7, sz, liquid=('#c8a050', '#9ab878')[(lv + j) % 2])
    for x, d_, hat, c in ((0.08, -1, 'hair', '#1e2230'), (0.20, -1, 'hair', '#2a2a30'), (0.80, 1, 'top', '#1a1a20'), (0.92, 1, 'hair', '#2a2420')):
        figure(cv, x, 0.94, 0.30, d=d_, pose='stand', coat=c, legs='#1a1a1e', hat=hat, hatc='#4a4038')
    P = figure(cv, 0.50, 0.95, 0.34, d=1, pose='point', coat='#141418', legs='#141418', hat='hair', hatc='#e8e4dc')   # the old professor
    hx, hy = P['h']
    S(cv, ell(hx - 0.004, hy + 0.025, 0.018, 0.02), '#e8e4dc', bv=0.004, sh=0)


@building('industrial', 'hall', horizon=0.50)
def hz_hall_of_evolution(cv):
    cv.over(vgrad('#3a6a52', '#1e4a36', 0.0, 0.50), band(-1, 0.50))                                       # museum green
    for i, (x, base, s) in enumerate(((0.27, 0.50, 0.10), (0.41, 0.60, 0.15), (0.54, 0.72, 0.22), (0.65, 0.92, 0.33))):   # a rising line, small to large
        S(cv, rect(x - s * 0.75, base, x + s * 0.85, base + 0.035 + s * 0.08), vgrad('#e8e0d0', '#9a9080', base, base + 0.06), bv=0.006, gl=0.3, sh=0.45)   # plinths
        skeleton(cv, x, base, s, d=1)
        thin(cv, line([(x, base), (x, base - s * 0.55)], mw(0.006, 0.002)), '#3a3e46', sh=0)                 # mounting rods


def _down_house(cv, base=0.70):
    georgian(cv, 0.44, base, 0.56, 0.36, wall='#efe4c8', roof='#5a5e66')
    S(cv, rect(0.13, base - 0.10, 0.25, base), '#e8e0cc', bv=0.004, sh=0.3)                              # veranda
    thin(cv, lines([((x, base - 0.10), (x, base)) for x in (0.14, 0.19, 0.24)], mw(0.008, 0.003)), '#f8f4ea', sh=0.1)
    S(cv, poly([(0.11, base - 0.10), (0.27, base - 0.10), (0.26, base - 0.13), (0.12, base - 0.13)]), '#7a8a7a', bv=0.004, sh=0.2)
    for (x, s) in ((0.82, 0.32), (0.94, 0.26), (0.74, 0.22)):
        K.tree(cv, x, base + 0.04, s, kind='round', leaf='#3f7a34')


@wonder('industrial', 'country', tod='day', flank='trees', people='none', horizon=0.66)
def hz_down_house(cv):
    """Charles Darwin's home at Downe, Kent, from 1842 to 1882, where he wrote On the Origin of Species."""
    _down_house(cv)
    cv.over('#8ab860', band(0.70, 1.05))
    path = poly([(0.30, 1.05), (0.46, 1.05), (0.58, 0.86), (0.76, 0.74), (0.70, 0.73), (0.50, 0.84)])
    S(cv, path, vgrad('#d8ccb0', '#b8a888', 0.73, 1.0), bv=0.004, gl=0.1, sh=0.1, ol=0.25)                  # the gravel path into the trees
    if not ICON:
        P = figure(cv, 0.62, 0.86, 0.26, d=1, pose='walk', coat='#1e1e22', legs='#2a2a2a', hat='bowler', hatc='#1a1a1e', weapon_='staff')
        hx, hy = P['h']
        S(cv, poly([(hx - 0.01, hy + 0.01), (hx + 0.025, hy + 0.01), (hx + 0.012, hy + 0.06), (hx - 0.004, hy + 0.05)]), '#e8e4dc', bv=0.004, sh=0)   # white beard
        S(cv, union(ell(0.70, 0.85, 0.03, 0.016), ell(0.725, 0.835, 0.012, 0.012)), '#f8f6f0', bv=0.006, gl=0.3, sh=0.3)   # terrier
        for x in (0.687, 0.712):
            thin(cv, line([(x, 0.86), (x, 0.875)], 0.004), '#f8f6f0', sh=0.1)


@building('industrial', 'country', tod='day', horizon=0.56)
def hz_plant_breeding_station(cv):
    glasshouse(cv, 0.12, 0.88, 0.56, 0.30)
    rng = cv.rng
    for r, (y0, y1) in enumerate(((0.60, 0.66), (0.69, 0.77), (0.80, 0.90))):                              # plots in rows
        n = 4 + r
        for c in range(n):
            w = 0.84 / n
            x0 = 0.08 + c * w + 0.01
            m = rect(x0, y0, x0 + w - 0.02, y1)
            S(cv, m, vgrad('#f2d070', '#c89a30', y0, y1), bv=0.006, gl=0.3, sh=0.3, ol=0.35)
            cv.over('#a8781a', lines([((x, y0 + 0.004), (x, y1 - 0.004)) for x in np.linspace(x0 + 0.01, x0 + w - 0.03, 4)], mw(0.006, 0.002)) * m * 0.5)
            lx = x0 + w * 0.15
            thin(cv, line([(lx, y1), (lx, y0 - 0.03)], mw(0.008, 0.003)), '#8a6a42', sh=0.1)
            S(cv, rect(lx - 0.022, y0 - 0.05, lx + 0.022, y0 - 0.022), '#ffffff', bv=0.003, gl=0.3, sh=0.2, ol=0.4)


@wonder('industrial', 'country', tod='day', flank='trees', people='none', horizon=0.60)
def hz_mendels_garden(cv):
    """The experimental garden of St Thomas's Abbey, Brno, where Gregor Mendel grew his peas (1856-1863)."""
    wall = rect(XL, 0.12, XR, 0.66)
    S(cv, wall, vgrad('#c8704a', '#8a4a30', 0.12, 0.66), bv=0.004, sh=0.2, ol=0.3)                         # the abbey wall
    cv.over('#6a3422', lines([((XL, y), (XR, y)) for y in np.arange(0.15, 0.66, 0.03)], mw(0.006, 0.002)) * wall * 0.4)
    for x in (0.20, 0.78) + ((-0.14, 1.12) if not ICON else ()):
        D(cv, union(rect(x - 0.05, 0.22, x + 0.05, 0.40), ell(x, 0.22, 0.05)), '#3a4a5a', depth=-1)
    if not ICON:
        glasshouse(cv, 0.86, 1.24, 0.66, 0.34)
    cv.over('#5a4030', band(0.66, 1.05))                                                                  # the bed
    S(cv, rect(XL, 0.66, XR, 0.70), '#8a6a4a', bv=0.004, sh=0.2)
    rng = cv.rng
    xs = np.arange(0.10 if ICON else -0.20, 0.95 if ICON else 0.80, 0.105)
    for i, x in enumerate(xs):
        pea_plant(cv, x, 0.94, 0.66, rng)
    if not ICON:
        P = figure(cv, 0.86, 0.98, 0.42, d=-1, pose='bend', coat='#141418', robe='#141418', hat='hair', hatc='#5a4a3a', skin=SKINS[0])   # the friar
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.03, hy - 0.01, hx + 0.0, hy + 0.035), '#e8dcc0', bv=0.004, sh=0.2)                 # a paper bag
        hx, hy = P['h']
        thin(cv, ring(hx - 0.01, hy, 0.01, 0.008, 0.003), '#c8a050', sh=0)


@wonder('industrial', 'country', national=True, tod='day', flank='trees', people='none', horizon=0.62)
def hz_capstone_helix(cv):
    """The John Innes Horticultural Institution, Merton (1910): its red-brick house and the walled garden of sweet peas."""
    b = house(cv, 0.50, 0.62, 0.60, 0.34, wall='#b84a32', roof='gable', roofc='#5a3a32', rh=0.12, courses='brick', windows='rows', winc='#f4f2ea', door=True, storeys=2)
    for x in (0.28, 0.72):                                                                                 # Edwardian gables and chimneys
        chimney(cv, x, b['top'] - 0.02, 0.10, col='#9a3a28', smoke=False)
    D(cv, rect(0.20, 0.44, 0.80, 0.455), '#f2ece0')
    S(cv, rect(XL, 0.62, XR, 0.70), vgrad('#c0583a', '#8a3a28', 0.62, 0.70), bv=0.006, sh=0.3)              # the garden wall
    cv.over('#6a2a1a', lines([((XL, y), (XR, y)) for y in (0.645, 0.67)], mw(0.006, 0.002)) * 0.5)
    cv.over('#6a9a48', band(0.70, 1.05))
    rng = cv.rng
    for i, y in enumerate((0.82, 0.96)):
        sweet_peas(cv, XL + 0.04, XR - 0.04, y, 0.20 + 0.04 * i, rng, n=int((XR - XL - 0.08) / (0.06 - 0.008 * i)))
    if not ICON:
        figure(cv, 0.40, 0.98, 0.36, d=1, pose='point', coat='#8a6a42', legs='#5a4a32', hat='hair', hatc='#4a3a2a')   # the director in tweed
        for x, d_ in ((0.62, -1), (0.74, -1)):
            P = figure(cv, x, 0.98, 0.33, d=d_, pose='note', coat='#f2ece0', robe='#2a3a5a', hat='bun', hatc='#5a3a22')
            hx, hy = P['a1'][1]
            S(cv, rect(hx - 0.02, hy - 0.02, hx + 0.015, hy + 0.025), '#f8f4ea', bv=0.003, sh=0.2)
        glasshouse(cv, -0.24, 0.10, 0.62, 0.30)


# ===================================================================================== Atomic (2)
@building('atomic', 'lab')
def hz_sequencing_centre(cv):
    S(cv, rect(XL, 0.74, XR, 0.80), '#f4f6f8', bv=0.006, gl=0.4, sh=0.4)                                  # the white bench
    S(cv, rect(XL, 0.80, XR, 1.05), vgrad('#c8ccd2', '#8a9098', 0.8, 1.0), bv=0.004, sh=0.2)
    for i, (x, w, h) in enumerate(((0.16, 0.20, 0.30), (0.42, 0.24, 0.36), (0.74, 0.30, 0.44))):
        sequencer(cv, x, 0.745, w, h)
    for x in (0.28, 0.58):
        S(cv, rect(x - 0.03, 0.70, x + 0.03, 0.745), '#f2f2f0', bv=0.004, sh=0.2)                          # sample plates
        cv.over('#4aa8ff', union(*[ell(x - 0.02 + 0.013 * k, 0.715, 0.004) for k in range(4)]) * 0.9)


def _hinxton_and_lab(cv, base):
    georgian(cv, 0.24, base, 0.34, 0.24, wall='#e8dcc0', roof='#5a5e66', bow=False, storeys=2)             # Hinxton Hall
    S(cv, rect(0.40, base - 0.20, 0.96 if ICON else 1.30, base), '#e2d6b8', bv=0.008, sh=0.35)              # the long new laboratory
    cv.over('#5a8ab0', rect(0.42, base - 0.17, 0.94 if ICON else 1.28, base - 0.06) * 0.9)
    cv.add('#ffffff', rect(0.42, base - 0.17, 0.94 if ICON else 1.28, base - 0.06) * blur(poly([(0.42, base - 0.17), (0.60, base - 0.17), (0.50, base - 0.06), (0.42, base - 0.06)]), 0.01) * 0.4)
    cv.over('#c8bc9e', lines([((x, base - 0.17), (x, base - 0.06)) for x in np.arange(0.46, 0.94 if ICON else 1.28, 0.06)], mw(0.008, 0.003)) * 0.9)
    S(cv, rect(0.39, base - 0.225, 0.97 if ICON else 1.31, base - 0.20), '#f2f2ee', bv=0.004, sh=0.3)


@wonder('atomic', 'country', tod='day', flank='trees', people='none', horizon=0.62)
def hz_sanger_centre(cv):
    """The Sanger Centre at Hinxton Hall, Cambridgeshire (1993): a third of the human genome was read here."""
    if ICON:
        for (x, s) in ((0.06, 0.30), (0.92, 0.24), (0.36, 0.20)):
            K.tree(cv, x, 0.62, s, kind='round', leaf='#3f7a34')
        _hinxton_and_lab(cv, 0.74)
        cv.over('#6a9a48', band(0.74, 1.05))
        S(cv, poly([(0.50, 1.05), (0.62, 1.05), (0.70, 0.74), (0.66, 0.74)]), '#d8d4c8', bv=0.004, sh=0.1, ol=0.25)
        return
    # splash: the long bright sequencing hall, scientists loading trays, the old hall among trees through the windows
    room(cv, (0.20, 0.10, 0.80, 0.58), (0.5, 0.36), '#f2f4f6', '#c8ccd2', ceil='#e8eaee')
    for x0 in (0.24, 0.52):
        m = rect(x0, 0.16, x0 + 0.24, 0.40)
        def view(c):
            c.fill(vgrad('#a8d0f0', '#e8f4fa', 0.1, 0.4))
            K.tree(c, 0.30, 0.42, 0.18, leaf='#3f7a34')
            K.tree(c, 0.72, 0.42, 0.16, leaf='#3f7a34')
            georgian(c, 0.50, 0.40, 0.16, 0.10, wall='#e8dcc0', bow=False, storeys=2)
        inside(cv, m, view)
        D(cv, sub(rect(x0 - 0.008, 0.152, x0 + 0.248, 0.408), m), '#c8ccd2')
    for k in (-1, 1):
        for i, t in enumerate((0.0, 0.3, 0.55, 0.72)):
            x = 0.5 + k * (0.30 + 0.55 * (1 - t) ** 1.5)
            base = 0.58 + 0.40 * (1 - t) ** 1.5
            s = 0.10 + 0.22 * (1 - t) ** 1.5
            sequencer(cv, x, base, s * 0.9, s)
    for x, d_ in ((0.14, -1), (0.50, 1), (0.86, 1)):
        P = figure(cv, x, 0.96, 0.34, d=d_, pose='work', coat='#f8f8f6', legs='#3a4a6a', hat='hair')
        hx, hy = P['a1'][1]
        S(cv, rect(hx - 0.02, hy - 0.006, hx + 0.03, hy + 0.012), '#4aa8ff', bv=0.003, sh=0.1)


# ===================================================================================== Information, Transhuman (4)
@building('information', 'lab')
def hz_gene_therapy_clinic(cv):
    S(cv, rect(0.12, 0.66, 0.92, 0.74), '#f4f6f8', bv=0.01, gl=0.4, sh=0.4)                               # the bed
    S(cv, rect(0.12, 0.60, 0.80, 0.68), vgrad('#7aa8d8', '#3a6aa8', 0.6, 0.68), bv=0.012, gl=0.3, sh=0.3)
    S(cv, rrect(0.74, 0.54, 0.92, 0.66, 0.03), '#ffffff', bv=0.02, gl=0.3, sh=0.3)                        # pillow
    S(cv, rect(0.12, 0.56, 0.15, 0.86), '#c8ccd4', bv=0.006, gl=0.6, sh=0.3)
    S(cv, rect(0.89, 0.50, 0.92, 0.86), '#c8ccd4', bv=0.006, gl=0.6, sh=0.3)
    for x in (0.16, 0.86):
        wheel(cv, x, 0.86, 0.025, col='#3a3a40', spokes=0)
    thin(cv, line([(0.30, 0.90), (0.30, 0.06)], mw(0.016, 0.006)), '#c8ccd4', sh=0.3)                       # the drip stand
    thin(cv, line([(0.22, 0.08), (0.38, 0.08)], mw(0.014, 0.005)), '#c8ccd4', sh=0.2)
    bag = rrect(0.32, 0.10, 0.54, 0.40, 0.04)
    S(cv, bag, '#eaf6fc', bv=0.02, gl=0.8, sh=0.35)
    fl = bag * band(0.16, 1)
    cv.over('#3ab8ff', fl * 0.8)
    cv.glow(fl, '#5ad8ff', 0.05, 0.7)
    helix(cv, 0.43, 0.28, 0.20, c1='#ffffff', c2='#c8f4ff', ang=-20)
    thin(cv, line([(0.43, 0.40), (0.43, 0.46)], mw(0.014, 0.005)), '#d8dce2', sh=0.1)
    thin(cv, line(bez((0.43, 0.46), (0.46, 0.60), (0.62, 0.62), 12), mw(0.008, 0.003)), '#c8eef8', sh=0.1)
    cv.add('#5ad8ff', blur(ell(0.43, 0.30, 0.2, 0.2), 0.06) * 0.25)


@building('transhuman', 'lab')
def hz_containment_insectary(cv):
    cv.fill(vgrad('#f4f6f8', '#c8ccd2', 0.0, 1.0))
    door = rect(0.22, 0.20, 0.78, 0.92)
    S(cv, sub(rect(0.16, 0.14, 0.84, 0.94), door), '#e8eaee', bv=0.012, gl=0.5, sh=0.4)                    # the thick sealed frame
    def inside_room(c):
        c.fill(vgrad('#e8f0f4', '#a8b8c4', 0.2, 0.92))
        for y in (0.42, 0.66, 0.88):
            S(c, rect(0.22, y, 0.78, y + 0.02), '#9aa2ac', bv=0.003, gl=0.6, sh=0.2)                         # steel racks
            for x in (0.30, 0.50, 0.70):
                m = rect(x - 0.08, y - 0.18, x + 0.08, y)
                c.over('#f8fafc', m * 0.6)
                c.over('#6a7480', lines([((xx, y - 0.18), (xx, y)) for xx in np.arange(x - 0.08, x + 0.081, 0.02)] + [((x - 0.08, yy), (x + 0.08, yy)) for yy in np.arange(y - 0.18, y + 0.001, 0.02)], mw(0.004, 0.0015)) * 0.7)
                rng = c.rng
                for _ in range(6):
                    c.over('#1a1a1e', ell(x - 0.06 + 0.12 * rng.random(), y - 0.16 + 0.14 * rng.random(), 0.005, 0.003))
        for x in (0.22, 0.78):
            S(c, rect(x - 0.01, 0.2, x + 0.01, 0.92), '#9aa2ac', bv=0.003, sh=0.1)
    inside(cv, door, inside_room)
    cv.add('#ffffff', door * blur(poly([(0.24, 0.22), (0.40, 0.22), (0.30, 0.60), (0.24, 0.60)]), 0.01) * 0.35)
    D(cv, union(rect(0.49, 0.20, 0.51, 0.92), rect(0.66, 0.50, 0.70, 0.58)), '#c8ccd4')
    S(cv, rrect(0.42, 0.04, 0.58, 0.12, 0.03), '#ff3a2a', bv=0.02, gl=0.8, sh=0.3)                          # red warning light
    cv.glow(ell(0.50, 0.08, 0.06, 0.03), '#ff3a2a', 0.08, 0.9)


@building('transhuman', 'space')
def hz_regolith_bioreactor(cv):
    for x in (0.26, 0.74):
        S(cv, rect(x - 0.03, 0.06, x + 0.03, 0.94), '#9aa2ac', bv=0.01, gl=0.5, sh=0.4)                        # steel frame
    S(cv, rect(0.20, 0.04, 0.80, 0.12), '#b8bec6', bv=0.012, gl=0.6, sh=0.4)
    S(cv, rect(0.20, 0.86, 0.80, 0.96), '#b8bec6', bv=0.012, gl=0.6, sh=0.4)
    cyl = rect(0.30, 0.12, 0.70, 0.86)
    cv.over(vgrad('#8aff6a', '#2a9a3a', 0.12, 0.86), cyl * 0.92)                                            # bright green water
    cv.glow(cyl, '#6aff7a', 0.05, 0.4)
    gravel = cyl * band(0.70, 2)
    rng = cv.rng
    cv.over('#7a7a74', gravel)
    for _ in range(40):
        x, y = 0.31 + 0.38 * rng.random(), 0.71 + 0.14 * rng.random()
        S(cv, ell(x, y, 0.016, 0.011) * cyl, ('#9a9a92', '#6a6a64', '#b0aca0')[int(rng.integers(3))], bv=0.004, gl=0.2, sh=0.1, ol=0.3)
    for _ in range(18):
        x, y = 0.33 + 0.34 * rng.random(), 0.16 + 0.52 * rng.random()
        r = 0.006 + 0.012 * rng.random()
        cv.add('#e8fff0', ring(x, y, r, r, mw(0.006, 0.002)) * 0.8)
    cv.add('#ffffff', cyl * blur(rect(0.33, 0.12, 0.38, 0.86), 0.008) * 0.45)
    for y in (0.30, 0.52):
        D(cv, rect(0.30, y, 0.70, y + 0.012), '#c8ccd4')


@building('transhuman', 'mars', horizon=0.62)
def hz_perchlorate_bioremediation_plant(cv):
    thin(cv, line([(XL, 0.50), (XR, 0.50)], mw(0.02, 0.008)), '#8a9098', sh=0.3)                            # the pipe run
    slurry = ('#b84a2a', '#9a5a38', '#7a5a42')
    for i, x in enumerate((0.20, 0.50, 0.80)):
        m = union(rect(x - 0.12, 0.40, x + 0.12, 0.86), ell(x, 0.40, 0.12, 0.04), ell(x, 0.86, 0.12, 0.04))
        S(cv, m, hgrad('#e8eaee', '#7a808a', x - 0.12, x + 0.12), bv=0.04, gl=0.6, sh=0.4)
        S(cv, ell(x, 0.40, 0.12, 0.04), '#c8ccd2', bv=0.008, gl=0.6, sh=0)
        S(cv, ell(x, 0.62, 0.065), '#2a2e34', bv=0.01, gl=0.5, sh=0.2)                                       # the window onto the slurry
        cv.over(slurry[i], ell(x, 0.63, 0.052))
        cv.add('#ffffff', ell(x - 0.02, 0.60, 0.015, 0.01) * 0.6)
        if i < 2:
            thin(cv, line([(x + 0.12, 0.74), (x + 0.18, 0.74)], mw(0.016, 0.006)), '#9aa0a8', sh=0.2)
        thin(cv, line([(x, 0.36), (x, 0.50)], mw(0.016, 0.006)), '#9aa0a8', sh=0.2)


if __name__ == '__main__':
    run('icons_r11_rx', ICONS, 'r11_rx', procs=4)
