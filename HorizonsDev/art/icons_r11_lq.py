"""Round 11 "Grandeur" - thread LQ "the Quantum" (air pressure, fields, statistical and solid-state physics,
entanglement, dark matter): 9 buildings, 4 World Wonders, 1 capstone National Wonder (icon + splash).
Painter r11-art-b6, 2026-11-28.  Requests: staging/LQ/art_LQ.tsv (tech icons are another painter's), facts:
staging/LQ/notes_LQ.md.

    python icons_r11_lq.py [ids] [--procs 4]                        -> art/out/r11_lq/ icons, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_lq.py; Remove-Item Env:PAINT_MODE
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
import kit_scenery as KS
from icons_r8_threads_a import hat_m, HATC             # round-8 hats (top hat, bowler ...)
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== own motifs
def xl(pad=0.04):
    return pad if ICON else XMIN - 0.05


def xr(pad=0.04):
    return 1 - pad if ICON else XMAX + 0.05


MORE_POSES = {
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
}


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, skin=None, hat='hair', hatc=None):
    """r11kit.person plus the round-8 hats (top, bowler, ...) and the extra poses above"""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (hat in HATC and hat not in HEADGEAR) else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)

    def mid():
        if hat in HEADGEAR and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


def chain(cv, p0, p1, link=0.03, col=IRON):
    """a chain of oval links from p0 to p1"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1.0
    n = max(2, int(L / (link * 0.8)))
    ang = math.degrees(math.atan2(-(y1 - y0), x1 - x0))
    m = Z()
    for i in range(n):
        t = (i + 0.5) / n
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        r = ring(x, y, link * 0.55, link * (0.34 if i % 2 else 0.24), mw(0.014, 0.0045))
        m = union(m, rot(r, ang, x, y))
    S(cv, m, col, bv=0.004, gl=0.7, sh=0.3, ol=0.5)


def glowline(cv, pts, w, col, core='#ffffff', strength=0.9, size=None, core_a=0.85):
    m = line(pts, w)
    cv.glow(m, col, size or w * 3.0, strength)
    cv.add(col, m * 0.8)
    cv.add(core, line(pts, w * 0.45) * core_a)
    return m


def small_sat(cv, cx, cy, s, body='#e0b040', wing='#2a4fb3', ang=0.0, glow='#9ad8ff'):
    """a small science satellite: foil box, two wings, a glass chamber glowing with an atom cloud"""
    for k in (-1, 1):
        solar_wing(cv, cx + k * s * 0.55, cy, s * 0.55, s * 0.22, ang, col=wing)
    S(cv, rot(rect(cx - s * 0.2, cy - s * 0.2, cx + s * 0.2, cy + s * 0.2), ang, cx, cy), rgrad(cx - s * 0.08, cy - s * 0.08, s * 0.4, lighten(body, 0.3), darken(body, 0.4)), bv=s * 0.06, gl=0.9, sh=0.3)
    S(cv, ell(cx, cy, s * 0.11), '#1a2a3a', bv=0.006, gl=0.9, sh=0, ol=0.5)
    cv.glow(ell(cx, cy, s * 0.06), glow, s * 0.12, 1.0)
    glowdot(cv, cx, cy, s * 0.035, glow, 1.0)


def clock_face(cv, cx, cy, r, glow='#ffd870', h1=-60, h2=30):
    cv.glow(ell(cx, cy, r), glow, r * 1.4, 0.6)
    S(cv, ell(cx, cy, r), '#fff8e8', bv=r * 0.2, gl=0.6, sh=0.2)
    S(cv, ring(cx, cy, r, r, max(r * 0.18, mw(0.012, 0.005))), '#d8a83a', bv=0.004, gl=0.8, sh=0)
    for a, L in ((h1, 0.55), (h2, 0.8)):
        aa = math.radians(a)
        cv.over('#2a2a2a', line([(cx, cy), (cx + math.cos(aa) * r * L, cy + math.sin(aa) * r * L)], max(r * 0.12, mw(0.008, 0.003))))


# ===================================================================================== Renaissance
@building('renaissance', 'workshop')
def hz_barometer_maker(cv):
    wood = '#7a4a26'
    S(cv, rect(0.04, 0.78, 0.96, 0.84), '#5a3a20', bv=0.008, gl=0.3, sh=0.4)          # the bench
    S(cv, rect(0.08, 0.84, 0.13, 1.02), '#4a2e18', bv=0.004, sh=0.3)
    S(cv, rect(0.87, 0.84, 0.92, 1.02), '#4a2e18', bv=0.004, sh=0.3)
    S(cv, union(rect(0.43, 0.12, 0.57, 0.78), ell(0.5, 0.60, 0.17, 0.17)), vgrad(lighten(wood, 0.15), darken(wood, 0.3), 0.1, 0.78), bv=0.02, gl=0.5, sh=0.45)   # the banjo case
    S(cv, poly([(0.40, 0.13), (0.5, 0.05), (0.60, 0.13)]), darken(wood, 0.1), bv=0.008, gl=0.4, sh=0.3)
    S(cv, ell(0.5, 0.04, 0.02), BRASS, bv=0.004, gl=0.7, sh=0.2)
    D(cv, rect(0.485, 0.16, 0.515, 0.44), '#e8f2f6', gl=0.9)                            # the glass tube, mercury in it
    D(cv, rect(0.492, 0.28, 0.508, 0.44), '#c8ccd4', gl=0.95)
    S(cv, ell(0.5, 0.60, 0.13), rgrad(0.46, 0.56, 0.18, '#fff0b8', '#b88a30'), bv=0.02, gl=0.8, sh=0.2)   # the brass dial
    S(cv, ring(0.5, 0.60, 0.13, 0.13, mw(0.014, 0.006)), darken(BRASS, 0.2), bv=0.004, gl=0.7, sh=0)
    cv.over('#5a3a1a', lines([((0.5 + 0.10 * math.cos(math.radians(a)), 0.60 + 0.10 * math.sin(math.radians(a))),
                                (0.5 + 0.12 * math.cos(math.radians(a)), 0.60 + 0.12 * math.sin(math.radians(a)))) for a in range(150, 400, 20)], mw(0.006, 0.0025)) * 0.8)
    cv.over('#1a1a1a', line([(0.5, 0.60), (0.56, 0.53)], mw(0.012, 0.005)))
    S(cv, union(rect(0.12, 0.30, 0.24, 0.78), ell(0.18, 0.62, 0.10, 0.10)), vgrad(lighten(wood, 0.25), darken(wood, 0.15), 0.3, 0.78), bv=0.012, gl=0.3, sh=0.4)   # an unfinished case
    D(cv, ell(0.18, 0.62, 0.065), '#3a2414', depth=-1)
    for i in range(3):                                                                 # glass tubes waiting on the bench
        thin(cv, line([(0.66 + i * 0.03, 0.77), (0.92, 0.70 - i * 0.03)], mw(0.008, 0.003)), '#d8eef4', sh=0.15)
    S(cv, rrect(0.70, 0.72, 0.84, 0.78, 0.01), '#9a6a3a', bv=0.006, sh=0.3)               # a plane


@wonder('renaissance', 'town', tod='day', people='none', ground='#b0a078')
def hz_magdeburg_hemispheres(cv):
    cop = COPPER
    if not ICON:                                                                        # the horse teams and the tribune
        for k in (-1, 1):
            for j, x in enumerate((0.16, -0.04) if k < 0 else (0.84, 1.04)):
                horse(cv, x, 0.92 + 0.02 * j, 0.20, d=k, col=('#6a3a20', '#3a2416')[j], legs='gallop', head='fwd', tail='hang')
        S(cv, rect(1.06, 0.38, 1.28, 0.62), '#7a2a24', bv=0.01, sh=0.35)
        S(cv, poly([(1.04, 0.40), (1.17, 0.26), (1.30, 0.40)]), '#c8a040', bv=0.01, sh=0.3)
        for x in (1.11, 1.17, 1.23):
            figure(cv, x, 0.58, 0.14, d=-1, pose='sit', coat='#b02a2a' if x != 1.17 else '#3a2a6a', legs='#2a2a2a', hat='hair')
        S(cv, rect(-0.24, 0.62, -0.18, 0.80), '#6a4a2a', bv=0.006, sh=0.3)                   # the air pump on its stand
        S(cv, rect(-0.26, 0.52, -0.16, 0.62), BRASS, bv=0.01, gl=0.7, sh=0.3)
        S(cv, line([(-0.16, 0.54), (-0.08, 0.48)], mw(0.01, 0.006)), IRON, bv=0.003, sh=0.2)
        figure(cv, -0.10, 0.88, 0.24, d=1, pose='stand', coat='#141418', legs='#141418', hat='kettle', hatc='#141418')
    for k in (-1, 1):                                                                   # chains pulling both ways
        chain(cv, (0.5 + k * 0.33, 0.50), (0.5 + k * (0.52 if ICON else 0.70), 0.60 if ICON else 0.74), link=0.06)
    r = 0.24
    for k in (-1, 1):
        m = ell(0.5, 0.48, r) * (rect(0.5, 0, 2, 2) if k > 0 else rect(-2, 0, 0.5, 2))
        S(cv, m, rgrad(0.42, 0.38, r * 1.6, lighten(cop, 0.4), darken(cop, 0.45)), bv=r * 0.4, gl=0.8, sh=0.45)
        S(cv, ring(0.5 + k * (r + 0.05), 0.50, 0.05, 0.05, mw(0.024, 0.01)), IRON, bv=0.008, gl=0.7, sh=0.3)
    S(cv, rect(0.488, 0.48 - r - 0.01, 0.512, 0.48 + r + 0.01), darken(cop, 0.2), bv=0.006, gl=0.6, sh=0.2)   # the flange at the seam
    S(cv, union(rect(0.48, 0.48 - r - 0.07, 0.52, 0.48 - r), ell(0.5, 0.48 - r - 0.08, 0.035, 0.02)), BRASS, bv=0.008, gl=0.7, sh=0.2)   # the stopcock


# ===================================================================================== Industrial
@building('industrial', 'interior')
def hz_theoretical_physics_seminar(cv):
    S(cv, rect(0.06, 0.08, 0.94, 0.58), '#5a3a22', bv=0.01, sh=0.45)                    # blackboard in its frame
    S(cv, rect(0.09, 0.11, 0.91, 0.55), vgrad('#2e5a44', '#1c3a2c', 0.1, 0.55), bv=0.006, gl=0.1, sh=0, ol=0.4)
    chalk = '#eef2e8'
    cv.over(chalk, line([(0.14, 0.46)] + [(0.14 + 0.30 * t, 0.46 - 0.30 * math.exp(-((t - 0.35) / 0.18) ** 2)) for t in np.linspace(0, 1, 30)], mw(0.012, 0.005)) * 0.9)
    cv.over(chalk, lines([((0.14, 0.48), (0.46, 0.48)), ((0.14, 0.48), (0.14, 0.14))], mw(0.009, 0.004)) * 0.8)
    cv.over(chalk, line([(0.54 + 0.012 * math.sin(t * 6), 0.16 + 0.10 * t) for t in np.linspace(0, 1, 16)], mw(0.01, 0.004)) * 0.9)   # an integral sign
    cv.over(chalk, lines([((0.60, 0.22), (0.66, 0.22)), ((0.63, 0.19), (0.63, 0.25)), ((0.70, 0.18), (0.84, 0.18)), ((0.70, 0.24), (0.80, 0.24))], mw(0.008, 0.0035)) * 0.8)
    cv.over(chalk, ring(0.74, 0.40, 0.08, 0.06, mw(0.008, 0.0035)) * 0.8)
    cv.over(chalk, lines([((0.60, 0.40), (0.88, 0.40)), ((0.74, 0.30), (0.74, 0.50))], mw(0.006, 0.0025)) * 0.6)
    S(cv, poly([(0.14, 0.62), (0.40, 0.62), (0.36, 0.92), (0.18, 0.92)]), '#7a5030', bv=0.01, gl=0.3, sh=0.45)   # the lectern
    S(cv, poly([(0.10, 0.58), (0.44, 0.58), (0.42, 0.64), (0.12, 0.64)]), '#8a6038', bv=0.008, gl=0.4, sh=0.3)
    for i, (col, w) in enumerate((('#7a2a24', 0.24), ('#2a3a6a', 0.22), ('#3a5a3a', 0.25), ('#8a6a3a', 0.21), ('#5a2a4a', 0.23))):   # a stack of journals
        y = 0.88 - i * 0.045
        S(cv, rect(0.70 - w / 2 + (i % 2) * 0.01, y - 0.04, 0.70 + w / 2 + (i % 2) * 0.01, y), col, bv=0.006, gl=0.3, sh=0.3)
        D(cv, rect(0.70 - w / 2 + 0.02, y - 0.03, 0.70 + w / 2, y - 0.01), '#f2e8cf')


@building('industrial', 'workshop', tod='night')
def hz_spark_gap_laboratory(cv):
    cv.mul(band(-1, 2), 0.55)
    S(cv, rect(0.02, 0.70, 0.98, 0.78), '#5a3a22', bv=0.008, gl=0.3, sh=0.4)            # the table
    S(cv, rect(0.04, 0.78, 0.96, 0.84), '#3a2414', bv=0.006, sh=0.3)
    S(cv, rrect(0.24, 0.56, 0.56, 0.70, 0.02), '#2a2a2e', bv=0.01, gl=0.4, sh=0.4)          # induction coil
    S(cv, rect(0.28, 0.58, 0.52, 0.66), '#b0702a', bv=0.012, gl=0.6, sh=0)
    cv.over('#6a3a10', lines([((x, 0.58), (x, 0.66)) for x in np.arange(0.29, 0.52, 0.02)], mw(0.005, 0.002)) * 0.6)
    for x, d in ((0.24, 1), (0.56, -1)):                                               # two rods ending in brass balls
        S(cv, rect(x - 0.012, 0.36, x + 0.012, 0.58), '#e8e0cc', bv=0.006, gl=0.5, sh=0.3)
        S(cv, line([(x, 0.36), (x + d * 0.10, 0.36)], mw(0.018, 0.007)), BRASS, bv=0.006, gl=0.7, sh=0.3)
        S(cv, ell(x + d * 0.12, 0.36, 0.045), rgrad(x + d * 0.10, 0.34, 0.07, '#fff0b0', '#9a6a20'), bv=0.02, gl=0.9, sh=0.3)
    sp = [(0.405, 0.36), (0.39, 0.33), (0.41, 0.38), (0.395, 0.35), (0.40, 0.36)]
    sp = [(0.405, 0.36), (0.415, 0.33), (0.385, 0.38), (0.405, 0.34), (0.395, 0.36)]
    sp = [(0.36, 0.36), (0.38, 0.33), (0.40, 0.385), (0.42, 0.34), (0.44, 0.36)]
    glowline(cv, sp, mw(0.012, 0.005), '#6ab8ff', strength=1.0, size=0.05)
    cv.glow(ell(0.40, 0.36, 0.05), '#4a8aff', 0.08, 0.6)
    S(cv, rect(0.78, 0.40, 0.80, 0.70), '#e8e0cc', bv=0.004, sh=0.3)                    # Hertz's wire ring on its stand
    S(cv, sub(ring(0.79, 0.30, 0.11, 0.11, mw(0.016, 0.007)), rect(0.77, 0.38, 0.81, 0.43)), '#d8883a', bv=0.006, gl=0.7, sh=0.3)
    glowdot(cv, 0.79, 0.41, 0.008, '#8ac8ff', 0.8)


@wonder('industrial', 'town', tod='day', clouds=0.6, people='crowd', ground='#8a8478')
def hz_cavendish_laboratory(cv):
    stone, slate = '#b8b2a2', '#4a4e58'
    if not ICON:                                                                        # the narrow lane: walls on both sides
        for (x0, x1) in ((XMIN - 0.05, -0.02), (1.02, XMAX + 0.05)):
            house(cv, (x0 + x1) / 2, 0.86, x1 - x0, 0.50, wall='#8a8478', roof='gable', roofc=slate, rh=0.10, windows='rows', door=False, courses='stone')
    S(cv, rect(0.04, 0.34, 0.96, 0.86), vgrad(lighten(stone, 0.08), darken(stone, 0.18), 0.34, 0.86), bv=0.01, gl=0.15, sh=0.4)   # the long front
    S(cv, poly([(0.02, 0.35), (0.10, 0.22), (0.90, 0.22), (0.98, 0.35)]), vgrad('#6a7080', slate, 0.22, 0.35), bv=0.01, gl=0.3, sh=0.3)
    for x in (0.16, 0.84):
        S(cv, poly([(x - 0.07, 0.36), (x, 0.24), (x + 0.07, 0.36)]), stone, bv=0.008, sh=0.3)    # gabled dormers
        D(cv, union(rect(x - 0.02, 0.29, x + 0.02, 0.35), ell(x, 0.29, 0.02)), '#2e3440', depth=-1)
    lit = not ICON
    for x in (0.13, 0.25, 0.75, 0.87):                                                   # tall mullioned windows
        for y in (0.42, 0.62):
            wm = union(rect(x - 0.035, y, x + 0.035, y + 0.14), poly([(x - 0.035, y + 0.005), (x, y - 0.03), (x + 0.035, y + 0.005)]))
            D(cv, wm, '#ffd88a' if (lit and y > 0.5 and x > 0.7) else '#2e3440', depth=-1)
            cv.over(stone, line([(x, y - 0.02), (x, y + 0.14)], mw(0.008, 0.003)) * wm)
    if lit:
        cv.glow(rect(0.71, 0.62, 0.91, 0.76), '#ffcc66', 0.03, 0.6)
        figure(cv, 0.75, 0.76, 0.12, d=1, pose='work', coat='#1e1e24', legs='#1e1e24', hat='hair')
        cv.over('#c8902a', rect(0.82, 0.70, 0.90, 0.72))
    S(cv, rect(0.36, 0.14, 0.64, 0.86), vgrad(lighten(stone, 0.12), darken(stone, 0.12), 0.14, 0.86), bv=0.01, gl=0.2, sh=0.45)   # the gateway range
    S(cv, poly([(0.34, 0.15), (0.5, 0.04), (0.66, 0.15)]), slate, bv=0.01, gl=0.3, sh=0.3)
    gate = union(rect(0.42, 0.56, 0.58, 0.86), poly([(0.42, 0.565), (0.46, 0.50), (0.5, 0.48), (0.54, 0.50), (0.58, 0.565)]))
    D(cv, gate, '#2a3a2e', depth=-1)
    cv.over('#1a2a20', lines([((0.46, 0.56), (0.46, 0.86)), ((0.54, 0.56), (0.54, 0.86))], mw(0.006, 0.0025)) * gate)
    shield(cv, 0.5, 0.36, 0.13, col='#3a5a3a', rim='#d8d0b8')                              # the carved arms over the gate
    D(cv, union(rect(0.40, 0.22, 0.60, 0.27)), lighten(stone, 0.05))
    D(cv, union(rect(0.43, 0.23, 0.47, 0.27), rect(0.53, 0.23, 0.57, 0.27)), '#2e3440', depth=-1)


@wonder('industrial', 'town', national=True, tod='day', flank='trees', people='crowd', ground='#8a9a68')
def hz_capstone_quantum(cv):
    brick = '#a84a32'
    lit = not ICON
    for x0, x1 in ((0.04, 0.38), (0.62, 0.96)):                                         # the broad red-brick wings
        b = house(cv, (x0 + x1) / 2, 0.84, x1 - x0, 0.36, wall=brick, roof='hip', roofc='#4a4448', rh=0.07, windows='arched', courses='brick', door=False, storeys=2,
                  lit=False)
        if lit:
            for x in np.arange(x0 + 0.04, x1, 0.085):
                cv.glow(rect(x - 0.012, 0.70, x + 0.012, 0.78), '#ff7a2a', 0.02, 0.6)
    S(cv, rect(0.36, 0.30, 0.64, 0.84), vgrad(lighten(brick, 0.1), darken(brick, 0.2), 0.3, 0.84), bv=0.01, gl=0.2, sh=0.45)   # the central tower block
    S(cv, rect(0.41, 0.10, 0.59, 0.32), vgrad(lighten(brick, 0.12), darken(brick, 0.15), 0.1, 0.32), bv=0.01, gl=0.2, sh=0.4)
    S(cv, union(ell(0.5, 0.10, 0.09, 0.06) * band(-9, 0.10), rect(0.40, 0.09, 0.60, 0.11)), '#5a7a6a', bv=0.012, gl=0.5, sh=0.3)   # copper cupola
    S(cv, line([(0.5, 0.04), (0.5, 0.0)], mw(0.01, 0.004)), GOLD, bv=0.003, sh=0.1)
    cv.over(darken(brick, 0.35), lines([((0.36, y), (0.64, y)) for y in np.arange(0.33, 0.84, 0.03)], mw(0.004, 0.0015)) * rect(0.36, 0.30, 0.64, 0.84) * 0.35)
    D(cv, union(rect(0.36, 0.42, 0.64, 0.44), rect(0.41, 0.20, 0.59, 0.215)), '#e8d8b8')
    D(cv, union(rect(0.46, 0.15, 0.54, 0.26), ell(0.5, 0.15, 0.04)), '#2e3440' if not lit else '#ffb060', depth=-1)
    for x in (0.42, 0.58):
        D(cv, union(rect(x - 0.025, 0.48, x + 0.025, 0.60), ell(x, 0.48, 0.025)), '#2e3440' if not lit else '#ff8a3a', depth=-1)
    D(cv, union(rect(0.45, 0.66, 0.55, 0.84), ell(0.5, 0.66, 0.05)), '#3a2a20', depth=-1)
    if lit:
        cv.glow(rect(0.40, 0.46, 0.60, 0.60), '#ff7a2a', 0.03, 0.6)
    w = (0.80, 0.94)                                                                    # the brass standard weight in front
    S(cv, union(rect(w[0] - 0.07, w[1] - 0.14, w[0] + 0.07, w[1]), ell(w[0], w[1] - 0.14, 0.07, 0.02)), hgrad('#fff0b0', '#8a6020', w[0] - 0.07, w[0] + 0.07), bv=0.02, gl=0.9, sh=0.45)
    S(cv, union(rect(w[0] - 0.025, w[1] - 0.20, w[0] + 0.025, w[1] - 0.15), ell(w[0], w[1] - 0.205, 0.035, 0.022)), hgrad('#fff0b0', '#8a6020', w[0] - 0.035, w[0] + 0.035), bv=0.01, gl=0.9, sh=0.3)


# ===================================================================================== Atomic
@building('atomic', 'lab')
def hz_crystal_growth_laboratory(cv):
    for x in (0.16, 0.84):                                                               # the puller's frame
        S(cv, rect(x - 0.025, 0.06, x + 0.025, 0.88), '#8a929c', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(0.12, 0.06, 0.88, 0.12), '#6a727c', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rect(0.42, 0.12, 0.58, 0.16), '#4a5058', bv=0.006, sh=0.3)
    thin(cv, line([(0.5, 0.16), (0.5, 0.26)], mw(0.008, 0.003)), '#c8ccd4', sh=0.1)
    S(cv, rrect(0.22, 0.60, 0.78, 0.88, 0.04), vgrad('#a8b0b8', '#4a5058', 0.60, 0.88), bv=0.02, gl=0.6, sh=0.45)   # the furnace
    win = ell(0.5, 0.70, 0.17, 0.07)
    D(cv, win, '#3a1a08', depth=-1)
    cv.over(vgrad('#fff0a0', '#ff6a10', 0.64, 0.76), ell(0.5, 0.71, 0.15, 0.05))
    cv.glow(win, '#ff9a2a', 0.06, 1.0)
    ingot = union(rect(0.43, 0.27, 0.57, 0.58), poly([(0.43, 0.58), (0.57, 0.58), (0.52, 0.68), (0.48, 0.68)]), ell(0.5, 0.27, 0.07, 0.015))
    S(cv, ingot, hgrad('#ffffff', '#5a626c', 0.43, 0.57), bv=0.03, gl=1.0, sh=0.35)          # the shining silicon crystal
    cv.add(vgrad('#000000', '#ffa040', 0.48, 0.68), ingot * band(0.48, 0.70) * 0.6)
    cv.add('#ffffff', rect(0.455, 0.30, 0.47, 0.56) * 0.5)


@building('atomic', 'hall')
def hz_bubble_chamber_hall(cv):
    for k in (-1, 1):                                                                    # the magnet coils behind
        S(cv, rrect(0.5 + k * 0.40 - 0.07, 0.16, 0.5 + k * 0.40 + 0.07, 0.80, 0.03), '#3a5a8a', bv=0.02, gl=0.5, sh=0.4)
    S(cv, ell(0.5, 0.48, 0.36), rgrad(0.42, 0.40, 0.5, '#c8ccd2', '#4a5058'), bv=0.05, gl=0.7, sh=0.5)   # the big round steel tank
    D(cv, ells([(0.5 + 0.33 * math.cos(math.radians(a)), 0.48 + 0.33 * math.sin(math.radians(a)), 0.012, 0.012) for a in range(0, 360, 20)]), '#6a7078')
    win = ell(0.5, 0.48, 0.25)
    D(cv, win, '#0a0e14', depth=-1, gl=0.9)
    tracks = []
    for (x0, y0, r0, a0, turns, sgn) in ((0.38, 0.40, 0.10, 0, 2.2, 1), (0.60, 0.56, 0.08, 90, 1.8, -1), (0.56, 0.36, 0.05, 200, 1.4, 1)):
        pts = []
        for t in np.linspace(0, 1, 60):
            a = math.radians(a0 + sgn * 360 * turns * t)
            rr = r0 * (1 - 0.85 * t)
            pts.append((x0 + rr * math.cos(a), y0 + rr * math.sin(a)))
        tracks.append(pts)
    tracks.append([(0.27, 0.62), (0.40, 0.52), (0.52, 0.46), (0.73, 0.32)])
    cv.over('#f4f8ff', lines(tracks, mw(0.008, 0.003)) * win * 0.95)
    cv.add('#7ab8ff', win * 0.08)
    S(cv, rect(0.36, 0.84, 0.64, 0.88), '#5a6068', bv=0.006, sh=0.3)
    person(cv, 0.86, 0.92, 0.22, d=-1, pose='stand', coat='#e8e4d8', legs='#3a3a40', head='hair')


@building('information', 'lab')
def hz_quantum_optics_laboratory(cv):
    cv.mul(band(-1, 2), 0.25)
    cv.add('#2a3a6a', band(-1, 2) * 0.25)
    S(cv, poly([(0.0, 0.96), (0.08, 0.40), (0.92, 0.40), (1.0, 0.96)]), vgrad('#22242a', '#0c0d10', 0.40, 0.96), bv=0.01, gl=0.2, sh=0.4)   # the black table
    cv.over('#34363e', ells([(x, y, 0.004, 0.003) for y in np.arange(0.44, 0.94, 0.05) for x in np.arange(0.10, 0.92, 0.05)]) * 0.9)
    S(cv, rrect(0.06, 0.62, 0.24, 0.74, 0.01), '#3a3e48', bv=0.008, gl=0.5, sh=0.4)          # the laser
    glowline(cv, [(0.24, 0.68), (0.44, 0.62)], mw(0.016, 0.006), '#3aff6a', strength=1.0)
    S(cv, rot(rect(0.42, 0.57, 0.50, 0.67), 20, 0.46, 0.62), '#bfeaff', bv=0.008, gl=0.9, sh=0.3, ol=0.45)   # the crystal
    cv.glow(ell(0.46, 0.62, 0.03), '#9affb0', 0.05, 0.8)
    for (mx, my), (ex, ey) in (((0.78, 0.46), (0.86, 0.80)), ((0.78, 0.84), (0.90, 0.56))):   # two beams, mirrors, detectors
        glowline(cv, [(0.47, 0.62), (mx, my)], mw(0.012, 0.005), '#3aff6a', strength=0.9)
        glowline(cv, [(mx, my), (ex, ey)], mw(0.012, 0.005), '#3aff6a', strength=0.9)
        S(cv, rot(rect(mx - 0.008, my - 0.04, mx + 0.008, my + 0.04), 30, mx, my), '#d8dce4', bv=0.004, gl=0.9, sh=0.3)
        S(cv, rrect(ex - 0.04, ey - 0.03, ex + 0.04, ey + 0.03, 0.008), '#5a5e68', bv=0.006, gl=0.5, sh=0.35)
    S(cv, rrect(0.30, 0.10, 0.70, 0.30, 0.02), '#1a1e28', bv=0.01, gl=0.5, sh=0.35)          # a coincidence counter screen
    cv.add('#3aff6a', lines([[(0.33 + 0.34 * t, 0.26 - 0.12 * math.cos(math.pi * 2 * t) ** 2) for t in np.linspace(0, 1, 30)]], mw(0.008, 0.003)) * 0.8)


@wonder('information', 'desert', tod='night', people='none', ground='#5a4a3a', horizon=0.72)
def hz_micius_satellite(cv):
    if ICON:                                                                            # in orbit, a green beam down to Earth
        K.space(cv, '#060a1e', nstars=70)
        K.limb(cv, 'earth', y=0.86, r=0.9)
        glowline(cv, [(0.56, 0.48), (0.30, 0.90)], mw(0.014, 0.005), '#3aff6a', strength=1.0)
        cv.glow(ell(0.30, 0.90, 0.03, 0.012), '#3aff6a', 0.04, 0.9)
        cx, cy = 0.58, 0.40
    else:                                                                               # night over the ground station
        K.mountains(cv, 0.72, '#2a2a3a', n=5, height=0.16, snow=False)
        cv.over('#3a3028', band(0.72, 1.02))
        S(cv, rect(0.20, 0.70, 0.40, 0.86), '#e8e8e4', bv=0.01, gl=0.3, sh=0.4)               # the observatory with its dome open
        S(cv, sub(ell(0.30, 0.70, 0.11, 0.10) * band(-9, 0.70), rot(rect(0.28, 0.58, 0.33, 0.71), -30, 0.30, 0.66)), '#f4f4f0', bv=0.02, gl=0.5, sh=0.35)
        glowline(cv, [(0.31, 0.64), (0.58, 0.30)], mw(0.008, 0.003), '#3aff6a', strength=1.0)
        cv.glow(ell(0.31, 0.64, 0.01), '#3aff6a', 0.02, 0.9)
        glowline(cv, [(1.16, 0.72), (0.62, 0.30)], mw(0.004, 0.0016), '#3aff6a', strength=0.5, core_a=0.4)
        S(cv, rect(1.13, 0.70, 1.19, 0.73), '#c8c8c4', bv=0.003, sh=0.2)
        cx, cy = 0.60, 0.28
    s = 0.40 if ICON else 0.14
    for k in (-1, 1):
        solar_wing(cv, cx + k * s * 0.62, cy - k * s * 0.05, s * 0.70, s * 0.30, 8, col='#2a4fb3')
    S(cv, rot(rect(cx - s * 0.24, cy - s * 0.22, cx + s * 0.24, cy + s * 0.22), 8, cx, cy), rgrad(cx - s * 0.1, cy - s * 0.1, s * 0.5, '#ffe68a', '#9a6a1a'), bv=s * 0.08, gl=0.9, sh=0.35)
    S(cv, rot(union(rect(cx - s * 0.10, cy - s * 0.52, cx + s * 0.10, cy - s * 0.20), ell(cx, cy - s * 0.52, s * 0.10, s * 0.035)), 8, cx, cy), '#e8ecf2', bv=s * 0.04, gl=0.8, sh=0.3)   # the telescope
    D(cv, rot(ell(cx, cy - s * 0.52, s * 0.07, s * 0.022), 8, cx, cy), '#1a2a3a')


# ===================================================================================== Nanotech
@building('nanotech', 'mountain', tod='day', horizon=0.30)
def hz_underground_physics_laboratory(cv):
    hill = poly([(-0.02, 0.36), (0.20, 0.24), (0.46, 0.20), (0.74, 0.26), (1.02, 0.34), (1.02, 1.02), (-0.02, 1.02)])
    S(cv, hill, vgrad('#8a6a48', '#3a2a1e', 0.2, 1.0), bv=0.01, gl=0.1, sh=0.3)              # the hill cut open
    cv.over('#5a8a3a', poly([(-0.02, 0.36), (0.20, 0.24), (0.46, 0.20), (0.74, 0.26), (1.02, 0.34), (1.02, 0.38), (0.74, 0.30), (0.46, 0.24), (0.20, 0.28), (-0.02, 0.40)]))
    for y in (0.46, 0.58, 0.72):
        cv.over('#2a1e14', line([(-0.02, y + 0.03), (0.3, y), (0.7, y + 0.02), (1.02, y - 0.01)], mw(0.008, 0.003)) * 0.5)
    S(cv, rect(0.24, 0.10, 0.28, 0.25), '#5a5e66', bv=0.004, sh=0.3)                      # the headframe and shaft
    S(cv, rect(0.36, 0.10, 0.40, 0.24), '#5a5e66', bv=0.004, sh=0.3)
    S(cv, line([(0.22, 0.10), (0.42, 0.10)], mw(0.016, 0.006)), '#4a4e56', bv=0.004, sh=0.3)
    wheel(cv, 0.32, 0.10, 0.04, col='#3a3e46', spokes=6)
    D(cv, rect(0.30, 0.24, 0.34, 0.70), '#1a120c', depth=-1)
    hall = union(rect(0.28, 0.70, 0.86, 0.90), ell(0.57, 0.70, 0.29, 0.07) * band(-9, 0.71))
    D(cv, hall, '#2a2018', depth=-1)
    cv.over(vgrad('#ffe0a0', '#c88a4a', 0.56, 0.90), hall * 0.85)
    cv.glow(hall, '#ffcc80', 0.03, 0.5)
    S(cv, ell(0.64, 0.79, 0.10), rgrad(0.60, 0.75, 0.14, '#e8eef4', '#7a8490'), bv=0.03, gl=0.7, sh=0.35)   # the round detector tank
    D(cv, ells([(0.64 + 0.065 * math.cos(math.radians(a)), 0.79 + 0.065 * math.sin(math.radians(a)), 0.009, 0.009) for a in range(0, 360, 45)]), '#c89a3a')
    person(cv, 0.40, 0.895, 0.11, d=1, pose='stand', coat='#e86a2a', legs='#3a3a40', head='hardhat')


@wonder('nanotech', 'snow', tod='day', horizon=0.62, people='none', clouds=0.2)
def hz_gran_sasso_underground_laboratory(cv):
    lime, snow = '#c8c4bc', '#f4f8fa'
    pk = [(xl(0.0), 0.62), (0.05, 0.45), (0.10, 0.40), (0.17, 0.25), (0.22, 0.225), (0.29, 0.13), (0.325, 0.105), (0.37, 0.155), (0.41, 0.165), (0.47, 0.235), (0.515, 0.215), (0.575, 0.125), (0.61, 0.105),
          (0.66, 0.175), (0.72, 0.205), (0.79, 0.300), (0.85, 0.325), (0.93, 0.440), (0.97, 0.46), (xr(0.0), 0.62)]
    if not ICON:
        pk = [(XMIN - 0.05, 0.56), (-0.20, 0.48), (-0.14, 0.40), (-0.09, 0.405), (-0.03, 0.335), (0.03, 0.350), (0.07, 0.330)] + pk[3:-3] + [(0.92, 0.40), (0.98, 0.385), (1.04, 0.32), (1.08, 0.335), (1.16, 0.44), (XMAX + 0.05, 0.52)]
    mtn = poly(pk + [(pk[-1][0], 1.02), (pk[0][0], 1.02)])
    S(cv, mtn, vgrad(lighten(lime, 0.1), darken(lime, 0.45), 0.12, 1.0), bv=0.02, gl=0.15, sh=0.3)    # the limestone massif
    KS.rock_face(cv, mtn, 31, snow=0.33, ribs=1.25)
    hall = union(rect(0.18, 0.62, 0.82, 0.90), ell(0.50, 0.62, 0.32, 0.12) * band(-9, 0.63))     # the vaulted hall inside the rock
    rim = union(rect(0.155, 0.62, 0.845, 0.90), ell(0.50, 0.62, 0.345, 0.150) * band(-9, 0.63))
    D(cv, rim, '#8f877a', bv=0.010)                                                              # its concrete lining
    cv.over('#5a5248', lines([((0.50 + 0.300 * math.cos(math.radians(a)), 0.62 + 0.110 * math.sin(math.radians(a))), (0.50 + 0.360 * math.cos(math.radians(a)), 0.62 + 0.160 * math.sin(math.radians(a)))) for a in range(190, 351, 16)], mw(0.006, 0.003)) * rim * 0.7)
    D(cv, hall, '#2a2420', depth=-1)
    cv.over(vgrad('#fff2c8', '#c8a060', 0.50, 0.90), hall * 0.9)
    cv.glow(hall, '#ffe0a0', 0.04, 0.6)
    cv.over('#ffffff', ells([(0.24 + 0.08 * i, 0.58 + 0.012 * abs(i - 3.5), 0.008, 0.005) for i in range(8)]) * 0.9)
    S(cv, union(rect(0.30, 0.58, 0.46, 0.90), ell(0.38, 0.58, 0.08, 0.02)), hgrad('#f4f6f8', '#7a828c', 0.30, 0.46), bv=0.02, gl=0.8, sh=0.35)   # tall steel water tank
    cv.over('#4a5058', lines([((0.30, 0.70 + 0.08 * t), (0.46, 0.62 + 0.08 * t)) for t in range(3)], mw(0.007, 0.003)) * 0.8)
    for x in (0.56, 0.72):
        S(cv, rect(x - 0.005, 0.72, x + 0.005, 0.90), '#c8a030', bv=0, sh=0.2)
    S(cv, rect(0.54, 0.72, 0.74, 0.74), '#c8a030', bv=0.003, sh=0.2)
    S(cv, union(rect(0.58, 0.62, 0.70, 0.72), ell(0.64, 0.62, 0.06, 0.02)), hgrad('#e8ecf0', '#6a7280', 0.58, 0.70), bv=0.012, gl=0.8, sh=0.3)   # the cryostat on its scaffold
    for x in (0.52, 0.78):
        person(cv, x, 0.90, 0.07, d=1 if x < 0.6 else -1, pose='stand', coat='#e86a2a', legs='#3a3a40', head='hardhat')
    tun = union(rect(0.88, 0.80, 0.98, 0.90), ell(0.93, 0.80, 0.05, 0.04))                   # the motorway tunnel mouth
    tun = union(rect(0.86, 0.82, 0.94, 0.90), ell(0.90, 0.82, 0.04, 0.035))
    D(cv, tun, '#1a1410', depth=-1)
    cv.glow(ell(0.90, 0.86, 0.025), '#ffe0a0', 0.03, 0.8)


@building('nanotech', 'space', neb='#2a3a7a')
def hz_atom_interferometer_baseline(cv):
    K.planet(cv, 0.90, 0.92, 0.26, 'earth')
    glowline(cv, [(0.26, 0.30), (0.72, 0.62)], mw(0.012, 0.005), '#ff3a3a', strength=1.0)
    small_sat(cv, 0.26, 0.30, 0.36, ang=-20)
    small_sat(cv, 0.72, 0.62, 0.32, body='#d8dce4', ang=-20)


@building('nanotech', 'space', neb='#2a1a5a')
def hz_dark_matter_clock_network(cv):
    pts = [(0.5 + 0.34 * math.cos(math.radians(a)), 0.50 + 0.26 * math.sin(math.radians(a))) for a in range(-90, 270, 51)]
    cv.over('#e8c060', lines([[pts[i], pts[(i + 1) % len(pts)]] for i in range(len(pts))] + [[pts[i], pts[(i + 3) % len(pts)]] for i in range(len(pts))], mw(0.006, 0.0025)) * 0.55)
    wave = [(x, 0.50 + 0.16 * math.sin((x - 0.1) * 9.0) - (x - 0.5) * 0.4) for x in np.linspace(-0.05, 1.05, 80)]
    m = line(wave, mw(0.05, 0.02))
    cv.glow(m, '#a060ff', 0.06, 0.6)
    cv.add('#9a6aff', m * 0.35)
    for i, (x, y) in enumerate(pts):
        clock_face(cv, x, y, 0.07, h1=-60 + 40 * i, h2=30 + 70 * i)


if __name__ == '__main__':
    run('icons_r11_lq', ICONS, 'r11_lq', procs=4)
