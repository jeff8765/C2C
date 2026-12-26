"""Round 11 "Grandeur" - thread RK, the Kiln: buildings, World Wonders and the capstone of batch RK.

    python icons_r11_rk.py [ids] [--procs 4]                                   -> art/out/r11_rk/
    $env:PAINT_MODE='splash'; python icons_r11_rk.py; Remove-Item Env:PAINT_MODE

Painter r11-art-b3.  Self-contained: figure() / MORE_POSES copied from icons_r11_wm.py.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_threads_a import hat_m, HATC          # noqa: E402  (round-8 hats, as the kit imports them)
from icons_r8_units_a import fig as _fig            # noqa: E402
import kit_people as KP

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)


# ===================================================================================== people (copied from icons_r11_wm)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'kneel': dict(h=(0.04, 0.72), n=(0.02, 0.60), p=(-0.02, 0.30), l1=[(0.16, 0.30), (0.17, 0.0)], l2=[(-0.04, 0.02), (-0.22, 0.02)],
                  a1=[(0.10, 0.44), (0.22, 0.40)], a2=[(0.06, 0.44), (0.16, 0.40)]),
    'work': dict(h=(0.10, 0.80), n=(0.07, 0.70), p=(-0.02, 0.44), l1=[(0.10, 0.24), (0.14, 0.0)], l2=[(-0.04, 0.23), (-0.08, 0.0)],
                 a1=[(0.16, 0.54), (0.28, 0.46)], a2=[(0.12, 0.54), (0.24, 0.42)]),
    'push': dict(h=(0.14, 0.82), n=(0.10, 0.72), p=(-0.04, 0.44), l1=[(0.06, 0.24), (0.12, 0.0)], l2=[(-0.10, 0.22), (-0.22, 0.0)],
                 a1=[(0.22, 0.66), (0.34, 0.62)], a2=[(0.18, 0.64), (0.30, 0.60)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(0.06, 0.88), n=(0.03, 0.78), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.12, 0.76), (0.16, 0.88)], a2=[(0.10, 0.70), (0.14, 0.84)]),
    'offer': dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.64), (0.30, 0.66)], a2=[(0.12, 0.64), (0.26, 0.62)]),
    'raise1': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                   a1=[(0.12, 0.84), (0.20, 0.98)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull',
              'futou', 'tonsure', 'feather')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None,
           weapon_=None, wang=None, armc=None, sh=0.2, apron=None):
    """A person as r11kit.person, plus round-8 hats (HATM_KINDS), extra poses (MORE_POSES), robe=colour (a long robe or
    skirt instead of legs) and apron=colour."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    P['_pose'] = pose if isinstance(pose, str) else 'custom'
    P['_wang'] = wang if wang is not None else 82
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if hat in HATM_KINDS else (None, None))
    hc = HATC.get(hat, '#2a1e16') if hatc is None else hatc
    seat = isinstance(pose, str) and pose in ('sit', 'kneel')
    if robe is not None:
        for k in ('l1', 'l2'):
            if not seat:
                P.pop(k, None)

    def before():
        if back is not None:
            S(cv, back, hc, bv=hr * 0.4, gl=0.25, sh=0.1, ol=0.45)
        if robe is not None:
            n_, p_ = P['n'], P['p']
            hem = base if not seat else p_[1] + s * 0.06
            S(cv, poly([(n_[0] - s * 0.09, n_[1] + s * 0.02), (n_[0] + s * 0.09, n_[1] + s * 0.02), (p_[0] + s * 0.15, hem), (p_[0] - s * 0.15, hem)]),
              vgrad(lighten(robe, 0.08), darken(robe, 0.2), n_[1], hem), bv=s * 0.04, gl=0.2, sh=sh, ol=0.5)

    def mid():
        if hat in HEADGEAR and hat not in ('hair', 'none'):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif hat == 'hair':
            headgear(cv, 'hair', hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
        if apron:
            n_, p_ = P['n'], P['p']
            D(cv, poly([(n_[0] - s * 0.05, n_[1] + s * 0.08), (n_[0] + s * 0.06, n_[1] + s * 0.08), (p_[0] + s * 0.10, p_[1] + s * 0.16),
                        (p_[0] - s * 0.08, p_[1] + s * 0.16)]), apron)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    if robe is not None and not seat:
        for k in (-1, 1):
            S(cv, ell(P['p'][0] + k * s * 0.06 + d * s * 0.03, base - s * 0.01, s * 0.05, s * 0.025), '#2a2018', bv=0.004, sh=0.1, ol=0.4)
    if weapon_:
        weapon(cv, weapon_, P, s, d)
        wx, wy = P['a1'][1]
        cv.shape(ell(wx, wy, s * 0.068 * 0.62), skin, bevel=s * 0.02, shadow=0.1, outline=0.5, ow=0.005)
    return P


def xl(pad=0.0):
    return (0.0 if ICON else XMIN) - pad


def xr(pad=0.0):
    return (1.0 if ICON else XMAX) + pad


def arch_windows(cv, x0, x1, top, bot, n, col, glow=None, w=0.5):
    """n round-headed windows evenly spaced between x0 and x1 (w = fraction of the bay)."""
    bay = (x1 - x0) / n
    m = Z()
    for i in range(n):
        xc = x0 + (i + 0.5) * bay
        hw = bay * w / 2
        m = union(m, rect(xc - hw, top + hw, xc + hw, bot), ell(xc, top + hw, hw))
    D(cv, m, col, depth=-1)
    if glow:
        cv.glow(m, glow, 0.02, 0.7)
    return m


def rainbow(cv, p, q0, q1, a=0.85):
    """a spectrum fan from point p spreading between the end points q0 (red side) and q1 (violet side)"""
    cols = ('#ff3a2a', '#ff9a2a', '#ffe23a', '#4ad04a', '#3a8aff', '#8a4aff')
    n = len(cols)
    for i, c in enumerate(cols):
        t0, t1 = i / n, (i + 1) / n
        a0 = (q0[0] + (q1[0] - q0[0]) * t0, q0[1] + (q1[1] - q0[1]) * t0)
        a1 = (q0[0] + (q1[0] - q0[0]) * t1, q0[1] + (q1[1] - q0[1]) * t1)
        cv.over(c, poly([p, a0, a1]) * a)


def cone_pyro(cv, cx, cy, s, col='#e8d0a0', bent=0.0):
    """a pyrometric (Seger / Orton) cone: a slender three-sided pyramid on a pad, the tip bent over by `bent`"""
    tip = (cx + bent * s * 0.35, cy - s * 0.5 + abs(bent) * s * 0.12)
    S(cv, poly([(cx - s * 0.12, cy + s * 0.42), (cx + s * 0.12, cy + s * 0.42), (cx + s * 0.03, cy - s * 0.25), tip, (cx - s * 0.02, cy - s * 0.25)]),
      vgrad(lighten(col, 0.1), darken(col, 0.2), cy - s * 0.5, cy + s * 0.42), bv=0.006, gl=0.4, sh=0.25)
    D(cv, line([(cx, cy + s * 0.40), (cx + s * 0.015, cy - s * 0.22)], mw(0.006, 0.0025)), darken(col, 0.25))


def bottle_kiln(cv, cx, base, w, h, col=BRICK):
    """a bottle-shaped kiln (hovel) with a short neck"""
    pts = []
    for t in np.linspace(0, 1, 18):
        y = base - h * t
        r = w / 2 * (1.0 - 0.15 * t) if t < 0.55 else w / 2 * (0.92 - 1.25 * (t - 0.55))
        pts.append((cx + max(r, w * 0.11), y))
    m = poly(pts + [(2 * cx - x, y) for x, y in pts[::-1]])
    S(cv, m, vgrad(lighten(col, 0.12), darken(col, 0.25), base - h, base), bv=0.02, gl=0.25, sh=0.35)
    cv.over(darken(col, 0.3), lines([((cx - w, y), (cx + w, y)) for y in np.arange(base - h + 0.03, base, 0.035)], mw(0.005, 0.002)) * m * 0.3)
    return base - h


# ===================================================================================== RK: the Kiln
@building('medieval', 'country', tod='day')
def hz_dragon_kiln(cv):
    S(cv, poly([(xl(0.1), 0.94), (xl(0.1), 0.86), (0.30, 0.78), (0.62, 0.62), (0.86, 0.50), (xr(0.1), 0.46), (xr(0.1), 1.02), (xl(0.1), 1.02)]),
      vgrad('#7ab04a', '#3a6a2a', 0.46, 1.0), bv=0.02, gl=0.15, sh=0.2, ol=0.3)                 # the green hillside
    for x, y, s in ((0.18, 0.80, 0.16), (0.90, 0.50, 0.20)):
        K.tree(cv, x, y, s, kind='pine', leaf='#2f5a2c')
    kiln_long(cv, 0.10, 0.80, 0.88, 0.30, climb=0.36)
    for t in (0.18, 0.38, 0.58, 0.78):                                              # art fix pass: fire glowing at the stoking holes
        glowdot(cv, 0.10 + 0.70 * t, 0.88 - 0.36 * t - 0.07, 0.022, '#ffb040', 1.0)
    for t in (0.30, 0.52, 0.72, 0.98):                                              # and thick smoke rising up the slope
        K.puff(cv, 0.10 + 0.70 * t, 0.88 - 0.36 * t - 0.27, 0.05 + 0.02 * t, 4, col='#7a7a78', drift=(0.03, -0.05), a=0.85)
    vase(cv, 0.86, 0.84, 0.14, kind='jar', deco=None, col='#6a8a7a')
    vase(cv, 0.74, 0.88, 0.10, kind='jar', deco=None, col='#d8c8a8')


@building('renaissance', 'workshop')
def hz_plate_glass_works(cv):
    # the iron casting table seen a little from above: top face and front face
    S(cv, poly([(0.04, 0.62), (0.96, 0.62), (0.98, 0.72), (0.02, 0.72)]), '#4a4a52', bv=0.008, gl=0.4, sh=0.35)
    S(cv, rect(0.02, 0.72, 0.98, 0.80), '#2a2a30', bv=0.008, gl=0.3, sh=0.4)
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.03, 0.80, x + 0.03, 0.92), '#2a2a30', bv=0.006, sh=0.3)
    # rolled sheet behind the roller (cooling, pale blue) and the molten pool ahead of it (glowing)
    D(cv, poly([(0.08, 0.635), (0.50, 0.635), (0.50, 0.71), (0.06, 0.71)]), vgrad('#d8f0ff', '#8ab8d0', 0.63, 0.71), gl=0.9)
    pool = union(ell(0.72, 0.672, 0.16, 0.034), poly([(0.52, 0.64), (0.66, 0.64), (0.66, 0.70), (0.52, 0.71)]))
    cv.over('#ffb040', pool)
    cv.over('#fff2a0', ell(0.70, 0.668, 0.08, 0.016))
    cv.glow(pool, '#ff8a2a', 0.06, 1.0)
    # the heavy iron roller lying across the table, with its iron yoke
    S(cv, union(ell(0.50, 0.565, 0.085), rect(0.50, 0.48, 0.58, 0.65), ell(0.58, 0.565, 0.05, 0.085)) * band(-9, 0.66),
      rgrad(0.47, 0.53, 0.14, '#9aa0aa', '#2a2c32'), bv=0.03, gl=0.8, sh=0.35)
    S(cv, ell(0.50, 0.565, 0.085), rgrad(0.47, 0.53, 0.12, '#b8bec8', '#3a3c42'), bv=0.03, gl=0.8, sh=0.3)
    D(cv, ell(0.50, 0.565, 0.02), '#2a2a30')
    thin(cv, union(line([(0.50, 0.565), (0.30, 0.38)], mw(0.022, 0.009)), line([(0.24, 0.40), (0.36, 0.34)], mw(0.026, 0.01))), '#3a3a40', sh=0.3)
    # a crucible on its crane pouring a glowing stream
    thin(cv, line([(0.80, 0.0), (0.80, 0.20)], mw(0.012, 0.005)), '#3a3a40')
    S(cv, poly([(0.72, 0.20), (0.90, 0.22), (0.86, 0.36), (0.74, 0.34)]), '#5a4a42', bv=0.01, gl=0.3, sh=0.35)
    S(cv, line([(0.75, 0.33), (0.74, 0.65)], mw(0.026, 0.012)), '#ffb848', bv=0.008, gl=0.6, sh=0, ol=0.2)
    cv.glow(line([(0.75, 0.33), (0.74, 0.65)], 0.02), '#ff8a2a', 0.04, 0.9)


def _ravenhead_interior(cv):
    """splash only: inside the casting hall (Ravenhead, Lancashire, c. 1780)"""
    brick = '#8a4a32'
    cv.fill(vgrad('#5a3024', '#2a1610', 0.0, 0.78))
    cv.over(darken(brick, 0.4), lines([((XMIN, y), (XMAX, y)) for y in np.arange(0.06, 0.78, 0.024)], 0.0018) * 0.35)
    for x in np.arange(XMIN + 0.08, XMAX, 0.22):                       # tall arched windows, grey daylight through the smoke
        m = union(rect(x - 0.045, 0.18, x + 0.045, 0.58), ell(x, 0.18, 0.045))
        cv.over(vgrad('#c8c4b8', '#8a8478', 0.12, 0.58), m)
        cv.over('#3a2a20', lines([((x, 0.13), (x, 0.58)), ((x - 0.045, 0.36), (x + 0.045, 0.36))], 0.003) * m)
    for x in np.arange(XMIN, XMAX + 0.1, 0.22):                        # roof trusses vanishing into the smoke
        S(cv, union(line([(x - 0.13, 0.12), (x, 0.0), (x + 0.13, 0.12)], 0.012), line([(x - 0.13, 0.12), (x + 0.13, 0.12)], 0.01),
                    line([(x, 0.0), (x, 0.12)], 0.007)), '#2a1a12', bv=0.003, gl=0.1, sh=0.1, ol=0.3)
    cv.over('#4a3a32', blur(band(-0.1, 0.16), 0.04) * 0.6)
    cv.over(vgrad('#5a4434', '#2a1e16', 0.78, 1.0), band(0.78, 1.02))
    # the furnace on the left: a brick bank with glowing mouths
    S(cv, rect(XMIN - 0.05, 0.34, -0.02, 0.80), '#6a3a28', bv=0.012, sh=0.4)
    for y in (0.46, 0.64):
        mouth = union(rect(-0.20, y, -0.10, y + 0.10), ell(-0.15, y, 0.05, 0.03))
        cv.over('#ffc860', mouth)
        cv.glow(mouth, '#ff8a2a', 0.08, 1.0)
    cv.add('#ff8a3a', blur(ell(-0.05, 0.75, 0.6, 0.35), 0.1) * 0.35)
    # the crane swinging a crucible of molten glass over the table
    S(cv, rect(0.02, 0.10, 0.05, 0.80), '#3a2a1e', bv=0.006, sh=0.3)
    S(cv, line([(0.035, 0.14), (0.62, 0.20)], 0.016), '#3a2a1e', bv=0.004, sh=0.3)
    thin(cv, line([(0.035, 0.40), (0.30, 0.18)], 0.008), '#3a2a1e')
    thin(cv, lines([((0.56, 0.20), (0.53, 0.34)), ((0.56, 0.20), (0.62, 0.34))], 0.004), '#1a1a1a')
    S(cv, poly([(0.50, 0.34), (0.66, 0.34), (0.63, 0.46), (0.53, 0.46)]), '#4a4048', bv=0.01, gl=0.3, sh=0.3)
    cv.over('#ffd060', ell(0.58, 0.345, 0.07, 0.015))
    cv.glow(ell(0.58, 0.35, 0.07, 0.02), '#ff9a3a', 0.05, 0.9)


@wonder('renaissance', 'town', tod='dusk', people='none', flank=None)
def hz_ravenhead_casting_hall(cv):
    if not ICON:
        _ravenhead_interior(cv)
        # the long iron casting table, the poured sheet glowing, workmen with the roller
        S(cv, poly([(0.06, 0.64), (1.12, 0.64), (1.16, 0.72), (0.02, 0.72)]), '#3a3a42', bv=0.008, gl=0.4, sh=0.4)
        S(cv, rect(0.02, 0.72, 1.16, 0.78), '#22222a', bv=0.006, sh=0.4)
        cv.over('#ffb848', poly([(0.44, 0.65), (0.86, 0.65), (0.88, 0.71), (0.42, 0.71)]))
        cv.glow(rect(0.42, 0.64, 0.88, 0.72), '#ff8a2a', 0.06, 0.9)
        D(cv, poly([(0.10, 0.65), (0.42, 0.65), (0.42, 0.71), (0.08, 0.71)]), '#9ac0d0', gl=0.8)
        S(cv, ell(0.42, 0.615, 0.055), rgrad(0.40, 0.59, 0.09, '#b8bec8', '#2a2c32'), bv=0.02, gl=0.8, sh=0.3)     # the roller, end on
        D(cv, ell(0.42, 0.615, 0.012), '#1a1a1e')
        for i, (x, pose, d) in enumerate(((0.24, 'push', 1), (0.31, 'push', 1), (0.98, 'stand', -1), (1.06, 'work', -1), (0.70, 'stand', -1))):
            figure(cv, x, 0.94 + 0.01 * (i % 2), 0.30, d=d, pose=pose, coat=('#6a5a4a', '#5a4a3a', '#7a6a52', '#4a4038', '#6a4a3a')[i],
                   legs='#2a2420', hat=('cap', 'hair', 'hair', 'cap', 'hair')[i], apron='#7a5a3a', skin=SKINS[1 + i % 3])
        thin(cv, union(line([(0.27, 0.80), (0.38, 0.62)], 0.008), line([(0.34, 0.80), (0.40, 0.63)], 0.008)), '#3a3a40')
        return
    # icon: the very long brick hall at dusk, its arched windows lit by the furnaces
    brick = '#9a4a32'
    S(cv, rect(0.06, 0.46, 0.94, 0.86), vgrad(lighten(brick, 0.08), darken(brick, 0.2), 0.46, 0.86), bv=0.01, gl=0.15, sh=0.4)
    cv.over(darken(brick, 0.4), lines([((0.06, y), (0.94, y)) for y in np.arange(0.48, 0.86, 0.022)], 0.006) * rect(0.06, 0.46, 0.94, 0.86) * 0.3)
    S(cv, poly([(0.03, 0.47), (0.18, 0.34), (0.82, 0.34), (0.97, 0.47)]), vgrad('#5a5a66', '#2a2a32', 0.34, 0.47), bv=0.01, gl=0.25, sh=0.3)
    arch_windows(cv, 0.08, 0.92, 0.54, 0.80, 6, '#ffc060', glow='#ff8a2a', w=0.46)
    for x in (0.22, 0.78):                                             # tall chimneys with smoke
        chimney(cv, x, 0.36, h=0.26, w=0.06, col='#7a3a28', smoke=False)
        K.puff(cv, x + 0.02, 0.06, 0.05, 4, col='#4a4448', drift=(0.04, -0.02), a=0.8)
    cv.add('#ff8a3a', blur(rect(0.06, 0.84, 0.94, 0.90), 0.03) * 0.25)


@building('industrial', 'workshop')
def hz_optical_glassworks(cv):
    # a beam of daylight, a prism splitting it into a spectrum across the bench
    cv.add('#fff6d8', poly([(0.30, -0.02), (0.40, -0.02), (0.70, 0.38), (0.66, 0.44)]) * 0.35)
    rainbow(cv, (0.74, 0.44), (0.99, 0.56), (0.99, 0.80), a=0.75)
    S(cv, poly([(0.62, 0.52), (0.74, 0.30), (0.86, 0.52)]), vgrad('#f4fcff', '#9ad0e8', 0.30, 0.52), bv=0.012, gl=0.95, sh=0.35, ol=0.45)
    S(cv, rect(0.02, 0.74, 0.98, 0.80), '#6a4a2a', bv=0.008, sh=0.4)                        # the bench
    # the fired clay pot, cracked open, the clear block of glass inside
    clay = '#b0683a'
    # the fired crucible: a round-bellied pot with a thick rim, a jagged piece broken out of its front
    cx = 0.32
    pot = union(ell(cx, 0.55, 0.23, 0.20), poly([(cx - 0.18, 0.36), (cx + 0.18, 0.36), (cx + 0.22, 0.52), (cx - 0.22, 0.52)]))
    S(cv, pot, rgrad(cx - 0.08, 0.46, 0.3, lighten(clay, 0.15), darken(clay, 0.35)), bv=0.03, gl=0.25, sh=0.45)
    S(cv, union(ell(cx, 0.36, 0.20, 0.05), rect(cx - 0.20, 0.33, cx + 0.20, 0.36)), lighten(clay, 0.08), bv=0.01, gl=0.3, sh=0.2)
    D(cv, ell(cx, 0.345, 0.16, 0.03), darken(clay, 0.5), depth=-1)
    hole = poly([(cx - 0.12, 0.44), (cx - 0.04, 0.40), (cx + 0.02, 0.45), (cx + 0.10, 0.41), (cx + 0.15, 0.50), (cx + 0.12, 0.62),
                 (cx + 0.05, 0.66), (cx - 0.03, 0.62), (cx - 0.10, 0.67), (cx - 0.15, 0.56)])
    D(cv, hole, darken(clay, 0.55), depth=-1)
    S(cv, poly([(cx - 0.10, 0.45), (cx + 0.11, 0.44), (cx + 0.12, 0.64), (cx - 0.09, 0.66)]) * hole, vgrad('#f4fdff', '#7ab8d8', 0.44, 0.66),
      bv=0.016, gl=0.95, sh=0, ol=0.4)                                                          # the clear glass block inside
    cv.add('#ffffff', line([(cx - 0.07, 0.48), (cx + 0.06, 0.47)], mw(0.014, 0.006)) * hole * 0.8)
    for (x, y, a) in ((0.60, 0.72, 10), (0.70, 0.76, -25)):                                     # the broken pieces on the bench
        S(cv, rot(poly([(x - 0.06, y + 0.02), (x - 0.02, y - 0.04), (x + 0.05, y - 0.03), (x + 0.06, y + 0.02)]), a, x, y), clay, bv=0.01, gl=0.2, sh=0.4)


def _fraunhofer(cv):
    """splash only: on the right, the open glass hut: a young man at a telescope, a prism, the spectrum with dark lines"""
    S(cv, rect(1.00, 0.52, XMAX + 0.05, 0.92), '#d8ccb0', bv=0.01, sh=0.4)
    D(cv, rect(1.03, 0.56, XMAX + 0.05, 0.90), '#3a2a20', depth=-1)
    cv.add('#ff9a3a', blur(rect(1.18, 0.60, XMAX + 0.05, 0.90), 0.04) * 0.6)            # the furnace glow at the back
    S(cv, rect(1.12, 0.66, 1.21, 0.76), '#f4f0e6', bv=0.004, sh=0.2)                       # the white card
    cols = ('#ff3a2a', '#ff9a2a', '#ffe23a', '#4ad04a', '#3a8aff', '#8a4aff')
    for i, c in enumerate(cols):
        cv.over(c, rect(1.125 + i * 0.013, 0.69, 1.138 + i * 0.013, 0.73))
    cv.over('#1a1a1a', lines([((1.145, 0.69), (1.145, 0.73)), ((1.163, 0.69), (1.163, 0.73)), ((1.181, 0.69), (1.181, 0.73))], 0.0025))
    S(cv, poly([(1.08, 0.74), (1.10, 0.70), (1.12, 0.74)]), '#cfeaf8', bv=0.004, gl=0.9, sh=0.2)
    thin(cv, lines([((1.04, 0.88), (1.06, 0.74)), ((1.08, 0.88), (1.06, 0.74))], 0.004), '#5a3a22')
    S(cv, line([(1.03, 0.73), (1.09, 0.71)], 0.012), BRASS, bv=0.003, gl=0.7, sh=0.1)
    figure(cv, 1.04, 0.90, 0.18, d=1, pose='look', coat='#3a4a6a', legs='#3a3430', hat='hair', hatc='#5a3a1e')


@wonder('industrial', 'mountain', tod='day', people='none', splash=_fraunhofer)
def hz_benediktbeuern_glass_hut(cv):
    cream, dome = '#efe4c8', '#4a5a54'
    if not ICON:
        for x in (-0.22, -0.12):
            K.tree(cv, x, 0.86, 0.26, kind='pine', leaf='#2f5a2c')
        for i, x in enumerate((-0.04, 0.02)):
            figure(cv, x, 0.94, 0.17, d=1, pose='walk' if i else 'stand', coat='#1e1e22', robe='#1e1e22', hat='hair', hatc='#3a2a1a')
    # the abbey church: nave and two towers with onion cupolas
    S(cv, rect(0.50, 0.48, 0.90, 0.86), vgrad(cream, darken(cream, 0.15), 0.48, 0.86), bv=0.01, sh=0.35)
    S(cv, poly([(0.48, 0.49), (0.70, 0.36), (0.92, 0.49)]), '#7a4a3a', bv=0.01, sh=0.3)
    for x in (0.50, 0.86):
        S(cv, rect(x - 0.06, 0.26, x + 0.06, 0.86), vgrad(lighten(cream, 0.05), darken(cream, 0.18), 0.26, 0.86), bv=0.01, gl=0.2, sh=0.4)
        D(cv, union(rect(x - 0.022, 0.32, x + 0.022, 0.40), ell(x, 0.32, 0.022)), '#3a3a40', depth=-1)
        D(cv, rect(x - 0.065, 0.42, x + 0.065, 0.435), lighten(cream, 0.1))
        pts = [(x + 0.07 * math.sin(math.pi * t) ** 0.8 * (1 - 0.55 * t), 0.26 - 0.15 * t) for t in np.linspace(0, 1, 16)]
        S(cv, poly(pts + [(2 * x - px, py) for px, py in pts[::-1]]), rgrad(x - 0.02, 0.18, 0.08, lighten(dome, 0.3), darken(dome, 0.3)), bv=0.016, gl=0.5, sh=0.3)
        S(cv, line([(x, 0.11), (x, 0.06)], mw(0.012, 0.005)), GOLD, bv=0.003, gl=0.7, sh=0.1)
    D(cv, union(rect(0.64, 0.66, 0.72, 0.86), ell(0.68, 0.66, 0.04)), '#3a2a20', depth=-1)
    # the low stone glass hut with its tall chimney and glowing furnace door
    house(cv, 0.22, 0.88, 0.32, 0.18, wall='#c8bca0', roof='gable', roofc='#5a4a42', rh=0.08, courses='stone', windows='none', door=False)
    door = union(rect(0.17, 0.78, 0.27, 0.88), ell(0.22, 0.78, 0.05, 0.035))
    cv.over('#ffb848', door)
    cv.glow(door, '#ff8a2a', 0.04, 0.9)
    chimney(cv, 0.32, 0.72, h=0.30, w=0.05, col='#9a8a78', smoke=False)
    K.puff(cv, 0.34, 0.38, 0.045, 4, col='#e8e6e2', drift=(0.04, -0.03), a=0.8)


@building('atomic', 'industrial', tod='day')
def hz_glass_wool_plant(cv):
    house(cv, 0.32, 0.70, 0.58, 0.26, wall='#a8acb2', roof='sawtooth', roofc='#6a6e76', windows='none', door=False)
    D(cv, rect(0.42, 0.56, 0.60, 0.70), '#2a2e34', depth=-1)                                 # the outlet
    chimney(cv, 0.12, 0.44, h=0.26, w=0.05, col='#8a8e96')
    S(cv, poly([(0.40, 0.70), (0.98, 0.70), (0.98, 0.76), (0.40, 0.76)]), '#4a4e56', bv=0.006, sh=0.35)   # the belt
    for x in np.arange(0.44, 0.98, 0.08):
        S(cv, ell(x, 0.77, 0.018), '#2a2e34', bv=0.004, sh=0.2)
    wool = '#f2c840'
    sheet = poly([(0.44, 0.665), (0.74, 0.665), (0.74, 0.705), (0.44, 0.705)])
    sheet = union(sheet, ells([(x, 0.665, 0.02, 0.012) for x in np.arange(0.45, 0.75, 0.025)]))
    S(cv, sheet, wool, bv=0.01, gl=0.15, sh=0.2)
    # the thick fluffy roll at the end of the belt
    cx, cy, r = 0.74, 0.50, 0.21
    rng = cv.rng
    fluff = blur(union(ell(cx, cy, r), ells([(cx + r * 0.97 * math.cos(a), cy + r * 0.97 * math.sin(a), 0.016 + 0.01 * rng.random(), 0.016 + 0.01 * rng.random())
                                            for a in np.linspace(0, 2 * math.pi, 46)])), 0.004)
    S(cv, fluff, rgrad(cx - 0.06, cy - 0.06, r * 1.4, '#ffe890', '#c89a20'), bv=0.03, gl=0.1, sh=0.45, ol=0.4)
    spiral = [(cx + r * (0.12 + 0.85 * t) * math.cos(t * 6 * math.pi), cy + r * (0.12 + 0.85 * t) * math.sin(t * 6 * math.pi)) for t in np.linspace(0, 1, 120)]
    cv.over('#a87a18', line(spiral, mw(0.012, 0.005)) * 0.75)
    D(cv, ell(cx, cy, r * 0.10), '#6a4a10', depth=-1)
    # the unrolled blanket from the belt into the roll
    S(cv, poly([(0.44, 0.665), (0.70, 0.665), (0.74, 0.71), (0.44, 0.71)]), '#f2c840', bv=0.01, gl=0.1, sh=0.2, ol=0.4)


@building('atomic', 'country', tod='dusk')
def hz_ceramic_insulator_works(cv):
    bottle_kiln(cv, 0.20, 0.86, 0.26, 0.40, col='#9a5a3a')
    K.puff(cv, 0.21, 0.42, 0.04, 3, col='#c8b8b0', a=0.6)
    for x in (0.06, 0.94):                                          # a power line behind
        thin(cv, line([(x, 0.86), (x, 0.42)], mw(0.016, 0.006)), '#4a4448')
    cv.over('#2a2428', lines([((0.0, 0.44), (1.0, 0.46))], mw(0.006, 0.002)) * 0.7)
    # the great porcelain insulator: a stack of ribbed sheds on a steel cap
    cx = 0.60
    S(cv, rect(cx - 0.05, 0.80, cx + 0.05, 0.90), '#7a8088', bv=0.008, gl=0.5, sh=0.35)
    S(cv, rect(cx - 0.035, 0.22, cx + 0.035, 0.82), vgrad('#ffffff', '#c8ccd0', 0.22, 0.82), bv=0.012, gl=0.8, sh=0.3)
    for i, y in enumerate(np.linspace(0.30, 0.76, 7)):
        w = 0.15 if i % 2 == 0 else 0.11
        S(cv, union(ell(cx, y, w, 0.03), poly([(cx - w, y), (cx - 0.03, y - 0.05), (cx + 0.03, y - 0.05), (cx + w, y)])),
          hgrad('#ffffff', '#b8bcc4', cx - w, cx + w), bv=0.012, gl=0.9, sh=0.3, ol=0.5)
    S(cv, union(rect(cx - 0.045, 0.16, cx + 0.045, 0.23), ell(cx, 0.16, 0.045, 0.015)), '#8a9098', bv=0.006, gl=0.6, sh=0.2)
    pts = [(cx, 0.15), (cx - 0.04, 0.11), (cx + 0.03, 0.08), (cx - 0.02, 0.04), (cx + 0.05, 0.01)]
    cv.glow(line(pts, 0.012), '#7ac8ff', 0.04, 1.0)
    cv.over('#e8f6ff', line(pts, mw(0.012, 0.004)))


def _odeillo_heliostats(cv, rows):
    for (y, n, w, x0, x1) in rows:
        for x in np.linspace(x0, x1, n):
            thin(cv, line([(x, y + w * 0.9), (x, y + w * 1.6)], mw(0.008, 0.003)), '#5a5a60')
            S(cv, poly([(x - w, y - w * 0.4), (x + w, y - w * 0.5), (x + w * 0.95, y + w * 0.8), (x - w * 0.95, y + w * 0.9)]),
              vgrad('#e8f4ff', '#6a8aa8', y - w * 0.5, y + w * 0.9), bv=0.004, gl=0.9, sh=0.2, ol=0.5)


@wonder('atomic', 'mountain', tod='day', flank='pines', people='crowd')
def hz_solar_furnace_of_odeillo(cv):
    # the building whose north face is one great concave mirror of thousands of small panes
    S(cv, rect(0.10, 0.08, 0.90, 0.66), '#d8d4cc', bv=0.012, gl=0.2, sh=0.4)
    mir = rect(0.14, 0.11, 0.86, 0.62)
    cv.over(vgrad('#9ab8d8', '#5a7a5a', 0.11, 0.62), mir)                                     # the reflected slope, upside down
    cv.over(rgrad(0.50, 0.40, 0.40, '#ffffff', '#b8d0e8'), mir * ell(0.50, 0.40, 0.30, 0.22) * 0.8)
    bow = 0.035                                                                               # grid lines bowed: a concave dish
    segs = []
    for x in np.arange(0.14, 0.87, 0.045):
        k = (x - 0.5) / 0.36
        segs += list(zip([(x - bow * k * (1 - ((y - 0.365) / 0.255) ** 2), y) for y in np.linspace(0.11, 0.62, 9)][:-1],
                         [(x - bow * k * (1 - ((y - 0.365) / 0.255) ** 2), y) for y in np.linspace(0.11, 0.62, 9)][1:]))
    for y in np.arange(0.11, 0.63, 0.04):
        k = (y - 0.365) / 0.255
        pts = [(x, y - bow * k * (1 - ((x - 0.5) / 0.36) ** 2)) for x in np.linspace(0.14, 0.86, 9)]
        segs += list(zip(pts[:-1], pts[1:]))
    cv.over('#2a4058', lines(segs, mw(0.005, 0.0018)) * mir * 0.65)
    cv.mul(mir * (1 - blur(ell(0.50, 0.37, 0.34, 0.24), 0.06)), 0.45)                        # darker toward the rim
    cv.add('#fff2c0', blur(ell(0.50, 0.37, 0.10, 0.07), 0.04) * 0.5)
    # the slim focal tower in front, its white-hot point
    S(cv, rect(0.46, 0.44, 0.54, 0.86), vgrad('#e8e4dc', '#a8a49c', 0.44, 0.86), bv=0.01, gl=0.3, sh=0.35)
    S(cv, rect(0.43, 0.40, 0.57, 0.46), '#c8c4bc', bv=0.008, sh=0.3)
    cv.add('#fff6c0', poly([(0.20, 0.16), (0.80, 0.16), (0.50, 0.42)]) * 0.12)
    cv.glow(ell(0.50, 0.43, 0.03), '#ffd860', 0.10, 1.0)
    cv.over('#ffffff', ell(0.50, 0.43, 0.022))
    # the terraces of flat heliostats down the slope in front
    S(cv, poly([(xl(0.1), 0.80), (xr(0.1), 0.80), (xr(0.1), 1.02), (xl(0.1), 1.02)]), vgrad('#7a9a5a', '#4a6a3a', 0.8, 1.0), bv=0.0, sh=0, ol=0)
    _odeillo_heliostats(cv, [(0.76, 6, 0.035, 0.12, 0.88), (0.87, 5, 0.045, 0.16, 0.84)] if ICON else
                        [(0.76, 12, 0.035, -0.20, 1.20), (0.87, 10, 0.045, -0.16, 1.16)])


def _capstone_lab(cv):
    """splash only: the ceramic laboratory of the 1890s: test kiln, wheel, shelves of glazed test tiles"""
    for row, y in enumerate((0.22, 0.36, 0.50)):                       # shelves of test tiles on the left wall
        S(cv, rect(XMIN + 0.02, y + 0.06, 0.18, y + 0.075), '#6a4a2a', bv=0.004, sh=0.3)
        for i, x in enumerate(np.arange(XMIN + 0.04, 0.17, 0.035)):
            c = ('#3a7ab0', '#c8a040', '#4a9a6a', '#a83a2a', '#e8e0d0', '#6a4a8a')[(i + row * 2) % 6]
            S(cv, rect(x, y, x + 0.028, y + 0.058), c, bv=0.004, gl=0.7, sh=0.2, ol=0.4)
    # the small brick test kiln with a glowing spy hole
    S(cv, union(rect(0.36, 0.40, 0.70, 0.86), ell(0.53, 0.40, 0.17, 0.08)), vgrad('#a8603a', '#6a3a22', 0.32, 0.86), bv=0.02, sh=0.4)
    cv.over('#5a2a18', lines([((0.36, y), (0.70, y)) for y in np.arange(0.42, 0.86, 0.03)], 0.002) * rect(0.36, 0.32, 0.70, 0.86) * 0.5)
    S(cv, rect(0.50, 0.12, 0.56, 0.34), '#7a4a32', bv=0.006, sh=0.3)
    cv.over('#ffc050', ell(0.53, 0.62, 0.035))
    cv.glow(ell(0.53, 0.62, 0.03), '#ff8a2a', 0.05, 0.9)
    D(cv, rect(0.40, 0.70, 0.66, 0.84), '#3a2418', depth=-1)
    S(cv, rect(0.84, 0.70, 1.02, 0.74), '#6a4a2a', bv=0.006, sh=0.3)                     # the wheel
    S(cv, ell(0.93, 0.70, 0.07, 0.015), '#8a7a6a', bv=0.004, sh=0.1)
    for x in (0.86, 1.00):
        thin(cv, line([(x, 0.74), (x, 0.86)], 0.006), '#4a3a2a')
    # the professor holding up a row of cones; students in shirtsleeves and aprons
    P = figure(cv, 0.24, 0.94, 0.42, d=1, pose='raise1', coat='#2a2a30', legs='#2a2a30', hat='hair', hatc='#5a4a3a', skin=SKINS[0])
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.012, hx + 0.06, hy + 0.004), '#c8b490', bv=0.003, sh=0.1)
    for i in range(4):
        cone_pyro(cv, hx - 0.025 + i * 0.025, hy - 0.035, 0.05, bent=(0.0, 0.2, 0.6, 1.0)[i])
    for i, (x, d) in enumerate(((0.78, -1), (0.92, -1), (1.08, -1), (-0.10, 1))):
        figure(cv, x, 0.95, 0.38, d=d, pose='stand', coat='#f0ece0', legs='#3a3430', hat='hair', hatc=('#2a1e16', '#6a4a2a', '#3a2a1a', '#8a6a3a')[i],
               apron='#c8b490', skin=SKINS[i % 3])


@wonder('atomic', 'interior', national=True, people='none', splash=None)
def hz_capstone_kiln(cv):
    scarlet = '#8a1a20'
    if ICON:
        cv.fill(rgrad(0.5, 0.45, 0.7, '#b0282a', '#3a080c'))
        r, cx, cy = 0.36, 0.5, 0.5
    else:
        _capstone_lab(cv)
        r, cx, cy = 0.09, 1.14, 0.30
    # the round plaque: a grey ring, a scarlet field, a cone, a flask and a gear in gold
    S(cv, ell(cx, cy, r), rgrad(cx - r * 0.3, cy - r * 0.3, r * 1.6, '#e8e8ec', '#6a6e76'), bv=r * 0.12, gl=0.6, sh=0.45)
    S(cv, ell(cx, cy, r * 0.80), rgrad(cx - r * 0.2, cy - r * 0.2, r * 1.2, '#b02a2e', scarlet), bv=r * 0.06, gl=0.3, sh=0, ol=0.5)
    cv.over('#d8d8dc', ring(cx, cy, r * 0.70, r * 0.70, mw(0.008, 0.003)) * 0.6)
    gear(cv, cx, cy + r * 0.20, r * 0.62, col=GOLD, teeth=12, hole=0.4)
    cone_pyro(cv, cx - r * 0.22, cy - r * 0.08, r * 0.80, col='#f2dc8a', bent=0.5)
    if ICON:                                                # the kit's flask cannot draw this small (splash wall plaque)
        flask(cv, cx + r * 0.26, cy - r * 0.06, r * 0.58, liquid='#f0c040')


@building('information', 'lab')
def hz_heat_shield_tile_plant(cv):
    # a curved belly panel of black silica tiles, white blankets above it
    S(cv, poly([(0.04, 0.10), (0.96, 0.10), (0.96, 0.24), (0.04, 0.28)]), '#f2f2ee', bv=0.01, gl=0.4, sh=0.3)
    panel = poly([(0.04, 0.28), (0.96, 0.24), (0.96, 0.62), (0.04, 0.70)])
    S(cv, panel, vgrad('#2a2a30', '#141418', 0.24, 0.70), bv=0.012, gl=0.5, sh=0.4)
    segs = [((x, 0.28 - 0.04 * x), (x, 0.70 - 0.08 * x)) for x in np.arange(0.04, 0.97, 0.075)]
    segs += [((0.04, 0.28 + t * 0.42), (0.96, 0.24 + t * 0.38)) for t in np.linspace(0.12, 0.88, 6)]
    cv.over('#5a5e66', lines(segs, mw(0.006, 0.0025)) * panel * 0.9)
    D(cv, poly([(0.48, 0.42), (0.56, 0.415), (0.56, 0.49), (0.48, 0.495)]), '#08080a', depth=-1)   # the gap the new tile fills
    # the new tile, held up, white stencil marks on its face
    t = rot(rrect(0.40, 0.66, 0.66, 0.90, 0.015), -12, 0.53, 0.78)
    S(cv, t, rgrad(0.46, 0.72, 0.3, '#3a3a42', '#101014'), bv=0.016, gl=0.6, sh=0.5)
    cv.over('#f4f4f0', rot(union(rect(0.44, 0.70, 0.56, 0.725), rect(0.44, 0.74, 0.50, 0.765), rect(0.53, 0.74, 0.60, 0.765)), -12, 0.53, 0.78) * 0.9)
    S(cv, rect(0.70, 0.86, 0.98, 0.90), '#c8ccd2', bv=0.006, sh=0.3)                       # a stack of finished tiles
    for i in range(3):
        S(cv, rect(0.74 - 0.01 * i, 0.82 - 0.045 * i, 0.94 - 0.01 * i, 0.86 - 0.045 * i), '#1e1e24', bv=0.006, gl=0.5, sh=0.3, ol=0.6)
        D(cv, rect(0.78 - 0.01 * i, 0.835 - 0.045 * i, 0.84 - 0.01 * i, 0.845 - 0.045 * i), '#e8e8e4')


def _arcjet_cell(cv):
    """splash only: the test cell around the chamber: pipes, cable trays, instrument racks, engineers at a window"""
    cv.over('#1a1e24', band(-0.1, 1.1) * (1 - rect(0.0, 0.0, 1.0, 1.0)))
    for y, c in ((0.08, '#6a6e76'), (0.14, '#8a6a3a'), (0.90, '#5a5e66')):
        S(cv, rect(XMIN, y - 0.018, XMAX, y + 0.018), c, bv=0.01, gl=0.6, sh=0.3)
    for x in (-0.20, -0.08):
        S(cv, rect(x - 0.05, 0.30, x + 0.05, 0.84), '#3a3e46', bv=0.008, sh=0.4)
        for i, y in enumerate(np.arange(0.34, 0.80, 0.07)):
            D(cv, rect(x - 0.04, y, x + 0.04, y + 0.045), '#20242a', depth=-1)
            glowdot(cv, x - 0.025 + 0.025 * (i % 3), y + 0.022, 0.006, '#ffb040', 0.8)
    S(cv, rect(1.04, 0.26, 1.24, 0.62), '#4a4e56', bv=0.012, sh=0.4)                       # the thick observation window
    cv.over(vgrad('#3a3a6a', '#1a1a30', 0.30, 0.58), rect(1.07, 0.30, 1.21, 0.58))
    cv.add('#a080ff', rect(1.07, 0.30, 1.21, 0.58) * 0.15)
    for i, x in enumerate((1.11, 1.18)):
        busts(cv, [x], 0.56, 0.10, ['#d8dce2' if i else '#3a4a6a'], hats=('hair',))


@wonder('information', 'lab', people='none', splash=_arcjet_cell)
def hz_arc_jet_complex(cv):
    # the steel test chamber: dark ribbed walls
    cv.fill(rgrad(0.5, 0.5, 0.75, '#4a4e5a', '#14161c'))
    cv.over('#2a2e36', lines([((x, 0.0), (x, 1.0)) for x in np.arange(0.06, 1.0, 0.11)], mw(0.012, 0.005)) * 0.5)
    # the nozzle from the left
    S(cv, poly([(0.0, 0.36), (0.20, 0.36), (0.34, 0.44), (0.34, 0.56), (0.20, 0.64), (0.0, 0.64)]), vgrad('#e8ecf2', '#7a828c', 0.36, 0.64), bv=0.02, gl=0.8, sh=0.4)
    D(cv, union(rect(0.08, 0.36, 0.10, 0.64), rect(0.15, 0.36, 0.17, 0.64)), '#5a626c')
    # the plasma jet: violet sheath, blue-white core
    jet = poly([(0.34, 0.45), (0.70, 0.36), (0.70, 0.64), (0.34, 0.55)])
    cv.glow(jet, '#9a5aff', 0.10, 1.0)
    cv.add('#8a4aff', blur(jet, 0.02) * 0.8)
    cv.add('#c8d8ff', blur(poly([(0.34, 0.48), (0.70, 0.46), (0.70, 0.54), (0.34, 0.52)]), 0.012) * 0.9)
    # the sample: a black disc on a sting, white-hot at its centre
    S(cv, rect(0.80, 0.47, 1.02, 0.53), '#8a9098', bv=0.008, gl=0.6, sh=0.3)
    S(cv, ell(0.74, 0.50, 0.045, 0.15), '#1a1a1e', bv=0.012, gl=0.5, sh=0.4)
    cv.over('#fff8e0', ell(0.72, 0.50, 0.022, 0.08))
    cv.glow(ell(0.72, 0.50, 0.03, 0.10), '#ffffff', 0.08, 1.0)
    cv.add('#ffe8c0', ell(0.70, 0.50, 0.012, 0.05) * 0.8)


@building('transhuman', 'orbit', limb_y=0.92)
def hz_heat_shield_refit_bay(cv):
    # the open hangar: a lit truss box
    fr = '#c8ccd2'
    hang = rect(0.06, 0.12, 0.94, 0.70)
    cv.over('#2a3040', hang * 0.55)
    cv.add('#e8f0ff', blur(rect(0.10, 0.14, 0.90, 0.20), 0.02) * 0.5)
    thin(cv, union(*[line([(x, 0.12), (x, 0.70)], mw(0.016, 0.006)) for x in (0.06, 0.94)],
                   line([(0.06, 0.12), (0.94, 0.12)], mw(0.02, 0.008)), line([(0.06, 0.70), (0.94, 0.70)], mw(0.016, 0.006))), fr, sh=0.4)
    cv.over(fr, lines([((0.06 + i * 0.11, 0.12), (0.17 + i * 0.11, 0.06)) for i in range(8)] + [((0.06, 0.06), (0.94, 0.06))], mw(0.008, 0.003)) * 0.8)
    for x in (0.20, 0.50, 0.80):
        glowdot(cv, x, 0.15, 0.012, '#fff6d0', 0.9)
    # the winged spaceplane, nose left: white upper body, black belly
    body = union(poly([(0.12, 0.46), (0.22, 0.40), (0.78, 0.38), (0.86, 0.40), (0.86, 0.52), (0.20, 0.52)]), ell(0.15, 0.48, 0.05, 0.04))
    S(cv, poly([(0.44, 0.50), (0.84, 0.50), (0.86, 0.60), (0.62, 0.60)]), '#e8e8e4', bv=0.01, gl=0.5, sh=0.3)   # far wing
    S(cv, body, vgrad('#ffffff', '#c8ccd0', 0.38, 0.52), bv=0.02, gl=0.7, sh=0.45)
    D(cv, body * band(0.47, 0.53), '#18181c')
    S(cv, poly([(0.70, 0.40), (0.84, 0.24), (0.88, 0.24), (0.86, 0.40)]), '#f2f2ee', bv=0.008, gl=0.5, sh=0.3)    # fin
    D(cv, poly([(0.17, 0.43), (0.24, 0.415), (0.24, 0.44), (0.18, 0.45)]), '#1a2a3a')
    # the robot arm from the hangar roof, fitting a black tile to the belly
    thin(cv, line([(0.56, 0.12), (0.64, 0.30), (0.56, 0.60)], mw(0.03, 0.012)), '#e8a030', sh=0.4)
    for p in ((0.56, 0.12), (0.64, 0.30)):
        S(cv, ell(p[0], p[1], 0.025), '#5a5e66', bv=0.006, gl=0.6, sh=0.2)
    S(cv, rect(0.51, 0.58, 0.61, 0.62), '#141418', bv=0.006, gl=0.6, sh=0.3, ol=0.7)


@building('transhuman', 'space')
def hz_regolith_glass_fiber_mill(cv):
    K.planet(cv, 0.74, 0.30, 0.30, 'moon')
    # the charcoal mill frame, the small furnace, glowing strands drawn down onto the reel
    thin(cv, union(line([(0.14, 0.12), (0.14, 0.92)], mw(0.024, 0.01)), line([(0.14, 0.14), (0.62, 0.14)], mw(0.024, 0.01)),
                   line([(0.14, 0.88), (0.62, 0.88)], mw(0.02, 0.008))), '#4a4e56', sh=0.5)
    S(cv, rrect(0.22, 0.16, 0.54, 0.36, 0.02), vgrad('#5a5e66', '#2a2c32', 0.16, 0.36), bv=0.02, gl=0.6, sh=0.5)
    S(cv, rect(0.28, 0.36, 0.48, 0.40), '#d8a040', bv=0.006, gl=0.7, sh=0.2)              # the bushing
    cv.glow(rect(0.28, 0.36, 0.48, 0.40), '#ff9a2a', 0.04, 1.0)
    strands = [((0.30 + 0.03 * i, 0.40), (0.36 + 0.008 * i, 0.66)) for i in range(7)]
    cv.glow(lines(strands, 0.006), '#ffb040', 0.02, 0.9)
    cv.over('#ffd890', lines(strands, mw(0.006, 0.002)))
    S(cv, ell(0.40, 0.74, 0.16, 0.12), rgrad(0.36, 0.70, 0.2, '#6a6e76', '#1a1c22'), bv=0.03, gl=0.7, sh=0.5)   # the reel
    cv.over('#c88a3a', union(*[ring(0.40, 0.74, 0.16 * k, 0.12 * k, mw(0.008, 0.003)) for k in (0.55, 0.75, 0.92)]) * 0.9)
    S(cv, ell(0.40, 0.74, 0.04, 0.03), '#2a2c32', bv=0.008, gl=0.6, sh=0.2)


@building('transhuman', 'space')
def hz_habitat_glazing_works(cv):
    K.planet(cv, 0.44, 0.56, 0.20, 'earth')
    # the habitat wall, cut by one huge curved window
    win = union(ell(0.5, 0.62, 0.42, 0.50) * band(-9, 0.62), rect(0.08, 0.62, 0.92, 0.80))
    wall = sub(band(-0.2, 1.2), win)
    S(cv, wall, vgrad('#e8ecf0', '#9aa2ac', 0.0, 1.0), bv=0.02, gl=0.4, sh=0.0, ol=0.6)
    cv.over('#4a525c', union(arc(0.5, 0.62, 0.42, 0.50, 180, 360, mw(0.02, 0.008)), *[line([(x, 0.80), (x, 0.62 - 0.50 * math.sqrt(max(0, 1 - ((x - 0.5) / 0.42) ** 2)))], mw(0.014, 0.006))
                                                                                         for x in (0.24, 0.5, 0.76)]))
    cv.over('#7a828c', arc(0.5, 0.62, 0.30, 0.36, 180, 360, mw(0.012, 0.005)) * win)
    cv.add('#cfe8ff', blur(poly([(0.56, 0.12), (0.70, 0.14), (0.40, 0.80), (0.26, 0.80)]), 0.03) * win * 0.10)   # art fix pass: a broad soft glare on the pane (the thin streak read as a comet)
    S(cv, rect(0.02, 0.80, 0.98, 0.84), '#5a626c', bv=0.006, sh=0.3)                       # the gallery rail
    for i, x in enumerate((0.20, 0.30, 0.66)):
        figure(cv, x, 0.94, 0.18 + 0.02 * (i % 2), d=1 if x < 0.5 else -1, coat=('#3a5a8a', '#c86a3a', '#4a7a5a')[i], legs='#2a2a30')


if __name__ == '__main__':
    run('icons_r11_rk', ICONS, 'r11_rk', procs=4)
