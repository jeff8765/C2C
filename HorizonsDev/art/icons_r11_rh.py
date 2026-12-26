"""Round 11 "Grandeur" - thread RH, the Saddle: herders, riding schools, stock yards and legged robots (14 buildings,
5 of them World / National Wonders with splashes, 3 unit buttons).

    python icons_r11_rh.py [ids] [--procs 4]                                -> art/out/r11_rh/icon, big, sheets, lint
    $env:PAINT_MODE='splash'; python icons_r11_rh.py; Remove-Item Env:PAINT_MODE     -> the 5 splashes

Painter r11-art-b1, 2026-11-28. Wonders hand-drawn as themselves (Palmyra starts from the r11kit sample scene).
figure() is copied from icons_r11_wm (never imported); rider() seats a figure on the saddle line (the kit's riding
pose stands too high, ART_FIXLIST 2); layer_rot() paints a group on a scratch layer and rotates it (the levade);
legbot() is this thread's own legged robot (the kit's quadruped_robot reads as a table).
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


# ===================================================================================== people (thread-local copies)
MORE_POSES = {
    'sit': dict(h=(0.02, 0.76), n=(0.0, 0.64), p=(-0.02, 0.32), l1=[(0.20, 0.32), (0.20, 0.0)], l2=[(0.17, 0.31), (0.15, 0.0)],
                a1=[(0.08, 0.46), (0.22, 0.46)], a2=[(0.06, 0.46), (0.18, 0.47)]),
    'point': dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                  a1=[(0.16, 0.76), (0.32, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'look': dict(h=(-0.02, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.06, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
                 a1=[(0.06, 0.62), (0.08, 0.47)], a2=[(-0.06, 0.62), (-0.09, 0.47)]),
    'lead': dict(h=(0.03, 0.92), n=(0.02, 0.80), p=(0.0, 0.46), l1=[(0.10, 0.25), (0.17, 0.0)], l2=[(-0.05, 0.23), (-0.14, 0.02)],
                 a1=[(-0.06, 0.64), (-0.16, 0.62)], a2=[(0.07, 0.62), (0.13, 0.50)]),
}
HATM_KINDS = ('top', 'boater', 'bowler', 'wig', 'toque', 'basin', 'bonnet', 'long', 'bun', 'coif', 'veil', 'skull', 'futou', 'tonsure')


def figure(cv, cx, base, s, d=1, pose='stand', coat='#7a3a2a', legs=None, robe=None, skin=None, hat='hair', hatc=None, armc=None, sh=0.2):
    """A person (copied from icons_r11_wm.figure): round-8 hats, extra poses, robe = a long robe to the feet;
    hat may be a function hat(P) that draws custom headgear."""
    J = dict(MORE_POSES.get(pose) or POSES.get(pose)) if isinstance(pose, str) else dict(pose)
    P, T = pz(cx, base, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']
    hr = s * 0.077
    back, top = (hat_m(hx, hy, hr, hat, d) if (isinstance(hat, str) and hat in HATM_KINDS) else (None, None))
    hc = (HATC.get(hat, '#2a1e16') if isinstance(hat, str) else '#2a1e16') if hatc is None else hatc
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
        if callable(hat):
            hat(P)
        elif hat in HEADGEAR and hat not in ('none',):
            headgear(cv, hat, hx, hy, s, d, hatc)
        elif top is not None:
            KP.put_on(cv, hat, top, hc, hx, hy, hr, d, skin)
    _fig(cv, P, s, coat, legc=legs, armc=armc, skin=skin, feet='#2a2018', mid=mid, before=before)
    return P


RIDE = dict(p=(0.0, 0.0), n=(0.03, 0.36), h=(0.05, 0.48), l1=[(0.14, -0.13), (0.09, -0.34)],
            a1=[(0.10, 0.18), (0.21, 0.21)], a2=[(0.10, 0.20), (0.21, 0.18)])


def rider(cv, back, s, d=1, coat='#7a3a2a', legs=None, hat='hair', hatc=None, skin=None, a1=None, a2=None, saddle='#4a2a14', lean=0.0):
    """A rider SEATED on the saddle line (back = the horse's back anchor): pelvis on the back, thigh along the flank,
    lower leg hanging. s = standing height of the rider (about 0.85 x the horse unit); lean > 0 leans forward."""
    bx, by = back
    if saddle is not None:
        S(cv, poly([(bx - s * 0.16, by - s * 0.02), (bx + s * 0.16, by - s * 0.02), (bx + s * 0.13, by + s * 0.10), (bx - s * 0.13, by + s * 0.10)]),
          saddle, bv=0.008, gl=0.3, sh=0.15, ol=0.45)
    J = dict(RIDE)
    J['n'] = (0.03 + lean * 0.3, 0.36)
    J['h'] = (0.05 + lean * 0.4, 0.48)
    if a1:
        J['a1'] = a1
    if a2:
        J['a2'] = a2
    P, T = pz(bx - d * s * 0.02, by + s * 0.02, s, d, **J)
    skin = SKINS[1] if skin is None else skin
    hx, hy = P['h']

    def mid():
        if callable(hat):
            hat(P)
        elif isinstance(hat, str) and hat in HATM_KINDS:
            b_, t_ = hat_m(hx, hy, s * 0.077, hat, d)
            S(cv, t_, hatc if hatc is not None else HATC.get(hat, '#2a1e16'), bv=0.006, gl=0.3, sh=0, ol=0.45)
        elif hat and hat != 'none':
            headgear(cv, hat, hx, hy, s, d, hatc)
    _fig(cv, P, s, coat, legc=legs, skin=skin, feet='#2a2018', mid=mid)
    return P


def wide_hat(cv, s, col='#7a5a3a', brim=2.3, crown=0.85):
    """-> hat(P): a wide-brimmed hat (cowboy / riding master)."""
    def f(P):
        hx, hy = P['h']
        rx, ry = s * 0.072, s * 0.082
        S(cv, ell(hx, hy - ry * 0.5, rx * brim, ry * 0.22), darken(col, 0.1), bv=rx * 0.15, gl=0.3, sh=0, ol=0.45)
        S(cv, union(ell(hx, hy - ry * 0.85, rx * crown, ry * 0.6) * band(-9, hy - ry * 0.5), rect(hx - rx * crown, hy - ry * 0.9, hx + rx * crown, hy - ry * 0.5)), col, bv=rx * 0.3, gl=0.3, sh=0, ol=0.45)
    return f


def layer_rot(cv, draw, deg, px, py):
    """Paint draw(c) on two scratch canvases (black and white ground) to recover colour and alpha, rotate the layer
    by deg (CCW on screen) about (px, py) and composite it onto cv. Returns rot_pt(x, y) for anchors."""
    cb, cw = Canvas(7), Canvas(7)
    cw.img[...] = 1.0
    draw(cb)
    draw(cw)
    a = np.clip(1.0 - (cw.img - cb.img).mean(axis=2), 0, 1)
    pre = cb.img
    t = math.radians(deg)
    c_, s_ = math.cos(t), math.sin(t)
    pc, pr = X0 + px * U, py * U
    mat = np.array([[c_, s_], [-s_, c_]])
    off = [pr - c_ * pr - s_ * pc, pc + s_ * pr - c_ * pc]
    a2 = ndi.affine_transform(a, mat, offset=off, order=1, mode='constant', cval=0.0)
    p2 = np.stack([ndi.affine_transform(pre[..., k], mat, offset=off, order=1, mode='constant', cval=0.0) for k in range(3)], axis=-1)
    cv.img = np.clip(cv.img * (1 - a2[..., None]) + p2, 0, 1)

    def rot_pt(x, y):
        return (px + (x - px) * c_ + (y - py) * s_, py - (x - px) * s_ + (y - py) * c_)
    return rot_pt


def levade_horse(cv, cx, base, u, d=1, col='#f2f0ea', mane='#d8d4cc', deg=32, cloth=None):
    """A horse in the levade (forehand raised, hindquarters lowered), drawn level and rotated about the hind hooves.
    Returns the rotated back anchor."""
    legs_ = ([(0.24, 0.56), (0.36, 0.44), (0.27, 0.33)], [(0.15, 0.56), (0.27, 0.42), (0.18, 0.31)],
             [(-0.22, 0.58), (-0.40, 0.36), (-0.34, 0.03)], [(-0.31, 0.58), (-0.48, 0.36), (-0.42, 0.03)])
    hold = {}

    def draw(c):
        A = horse(c, cx, base, u, d=d, col=col, mane=mane, legs=legs_, head='low', tail='hang', bridle='#5a3a20')
        if cloth:
            bx, by = A['back']
            S(c, poly([(bx - u * 0.17, by - 0.004), (bx + u * 0.17, by - 0.004), (bx + u * 0.15, by + u * 0.20), (bx - u * 0.15, by + u * 0.20)]), cloth, bv=0.008, gl=0.3, sh=0.15)
            D(c, rect(bx - u * 0.15, by + u * 0.17, bx + u * 0.15, by + u * 0.20), GOLD)
        hold['back'] = A['back']
    rp = layer_rot(cv, draw, deg * d, cx + d * (-0.38) * u, base - 0.03 * u)
    return rp(*hold['back'])


def cattle(cv, cx, base, u, d=1, col='#7a4a2a', patch=None, horns='#ece4d0', long_=1.0):
    """A long-horned steer in side view, head low (u = body length); copied from icons_r11_ub.cattle, + patches."""
    for k, dk in ((0.26, 0.35), (-0.30, 0.35), (0.20, 0), (-0.36, 0)):
        thin(cv, line([(cx + d * k * u, base - u * 0.30), (cx + d * (k + 0.03) * u, base)], u * 0.075), darken(col, dk), sh=0.1)
    body = union(ell(cx - d * u * 0.05, base - u * 0.42, u * 0.42, u * 0.17), ell(cx + d * u * 0.22, base - u * 0.46, u * 0.18, u * 0.18),
                 poly([(cx + d * u * 0.34, base - u * 0.58), (cx + d * u * 0.56, base - u * 0.46), (cx + d * u * 0.60, base - u * 0.30), (cx + d * u * 0.46, base - u * 0.32), (cx + d * u * 0.30, base - u * 0.36)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), base - u * 0.62, base - u * 0.25), bv=0.012, gl=0.35, sh=0.35)
    if patch:
        cv.over(patch, inter(body, union(ell(cx - d * u * 0.12, base - u * 0.44, u * 0.14, u * 0.10), ell(cx + d * u * 0.16, base - u * 0.38, u * 0.10, u * 0.08))) * 0.9)
    D(cv, ell(cx + d * u * 0.58, base - u * 0.31, u * 0.05, u * 0.04), '#d8b8a0')
    L = long_
    S(cv, line([(cx + d * u * 0.36, base - u * 0.52), (cx + d * u * (0.36 - 0.18 * L), base - u * (0.52 + 0.10 * L)), (cx + d * u * (0.36 - 0.26 * L), base - u * (0.52 + 0.18 * L))], u * 0.035), horns, bv=0.004, gl=0.5, sh=0.1)
    S(cv, line([(cx + d * u * 0.44, base - u * 0.54), (cx + d * u * (0.44 + 0.12 * L), base - u * (0.54 + 0.14 * L)), (cx + d * u * (0.44 + 0.26 * L), base - u * (0.54 + 0.18 * L))], u * 0.035), horns, bv=0.004, gl=0.5, sh=0.1)
    D(cv, ell(cx + d * u * 0.46, base - u * 0.44, u * 0.02), '#101010')
    thin(cv, line([(cx - d * u * 0.46, base - u * 0.50), (cx - d * u * 0.52, base - u * 0.22)], u * 0.03), darken(col, 0.3), sh=0)


def legbot(cv, cx, base, s, d=1, col='#4a4e56', joint='#1e1e24', load=None, lamp=False, slim=False, raise_=False, tilt=0.0):
    """A quadruped legged robot in profile (s = length): thick jointed legs with knees bending backward, a body
    box, a sensor head; load = colour of two packs on the back; raise_ lifts one fore foot; tilt shifts the body
    down at the front (walking down a slope)."""
    bw, bh = s * (0.70 if not slim else 0.62), s * (0.20 if not slim else 0.13)
    by = base - s * 0.52
    lw = 1.0 if not slim else 0.7
    hips = [(-0.26, 1), (-0.18, 0), (0.18, 1), (0.26, 0)]
    for i, (hx_, far) in enumerate(hips):
        hip = (cx + d * hx_ * s, by + bh * 0.3 + (tilt * s * hx_ * d * -0.3 if tilt else 0) + (tilt * hx_ * s * 0.4))
        fore = hx_ > 0
        foot = (hip[0] + d * s * (0.02 if fore else -0.02), base - (s * 0.16 if (raise_ and fore and not far) else 0) + (tilt * hx_ * s * 0.6))
        knee = ((hip[0] + foot[0]) / 2 - d * s * (0.09 if fore else -0.09) * (1 if not (raise_ and fore and not far) else -0.6),
                (hip[1] + foot[1]) / 2 - s * 0.02)
        c = darken(col, 0.3) if far else col
        S(cv, taper([hip, knee], s * 0.075 * lw, s * 0.055 * lw), c, bv=0.012, gl=0.6, sh=0.3)
        S(cv, taper([knee, foot], s * 0.05 * lw, s * 0.035 * lw), c, bv=0.01, gl=0.6, sh=0.3)
        S(cv, ell(knee[0], knee[1], s * 0.035 * lw), joint, bv=0.006, gl=0.7, sh=0.1)
        S(cv, ell(foot[0], foot[1] - s * 0.012, s * 0.034 * lw, s * 0.024 * lw), '#1e1e22', bv=0.004, gl=0.5, sh=0.2)
    bm = rrect(cx - bw / 2, by - bh / 2, cx + bw / 2, by + bh / 2, bh * 0.35)
    if tilt:
        bm = rot(bm, -tilt * 40 * d, cx, by)
    S(cv, bm, vgrad(lighten(col, 0.25), darken(col, 0.3), by - bh / 2, by + bh / 2), bv=0.02, gl=0.7, sh=0.4)
    hx = cx + d * (bw / 2 + s * 0.05)
    hy = by - bh * 0.1 + (tilt * s * 0.18)
    S(cv, rrect(hx - s * 0.07, hy - bh * 0.4, hx + s * 0.07, hy + bh * 0.35, s * 0.02), lighten(col, 0.1), bv=0.01, gl=0.7, sh=0.3)
    D(cv, rect(hx + d * s * 0.0 - s * 0.03, hy - bh * 0.15, hx + s * 0.03 + d * s * 0.02, hy + bh * 0.05), '#4ad0ff')
    if lamp:
        lx_, ly_ = hx + d * s * 0.07, hy - bh * 0.05
        glowdot(cv, lx_, ly_, s * 0.025, '#fffbe0', 1.0)
    if load is not None:
        for k in (-1, 1):
            S(cv, rrect(cx + k * s * 0.15 - s * 0.13, by - bh / 2 - s * 0.15, cx + k * s * 0.15 + s * 0.13, by - bh / 2 + s * 0.03, s * 0.03),
              vgrad(lighten(load, 0.2), darken(load, 0.25), by - bh / 2 - s * 0.15, by - bh / 2), bv=0.012, gl=0.35, sh=0.3)
        D(cv, rect(cx - s * 0.30, by - bh / 2 - s * 0.09, cx + s * 0.30, by - bh / 2 - s * 0.07), '#2a2a2a')
    return dict(head=(hx, hy), back=(cx, by - bh / 2))


# ===================================================================================== Pastoral Nomadism (Ancient)
@building('ancient', 'steppe', tod='day')
def hz_felt_makers_yard(cv):
    yurt(cv, 0.26, 0.68, 0.44, 0.36, felt='#ece4d2')
    yurt(cv, 0.80, 0.62, 0.28, 0.23, felt='#e4dccb')
    # the reed mat laid out, and the felt rolled up in it, bound with ropes
    S(cv, poly([(0.04, 0.84), (0.18, 0.74), (0.62, 0.74), (0.56, 0.86)]), '#c8b070', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#8a7038', lines([((0.18 + 0.04 * i, 0.74), (0.04 + 0.052 * i, 0.84)) for i in range(11)], mw(0.005, 0.002)) * 0.6)
    roll = union(rect(0.12, 0.72, 0.56, 0.86), ell(0.56, 0.79, 0.04, 0.07))
    S(cv, roll, vgrad('#f2ead8', '#b8a888', 0.72, 0.86), bv=0.035, gl=0.4, sh=0.45)
    S(cv, ell(0.12, 0.79, 0.04, 0.07), '#e8dcc0', bv=0.01, gl=0.3, sh=0.2)
    D(cv, union(ring(0.12, 0.79, 0.025, 0.045, mw(0.006, 0.0025)), ring(0.12, 0.79, 0.012, 0.022, mw(0.006, 0.0025))), '#a89878')
    for x in (0.24, 0.36, 0.48):
        D(cv, rect(x - 0.012, 0.72, x + 0.012, 0.86), '#7a5a32')
    # a stack of dyed felt squares
    for i, c in enumerate(('#2a4a8a', '#c83a2a', '#e8dcc0', '#2a6a5a', '#c83a2a')):
        y = 0.92 - i * 0.04
        S(cv, poly([(0.62, y), (0.70, y - 0.04), (0.96, y - 0.04), (0.92, y)]), c, bv=0.006, gl=0.3, sh=0.3)
        S(cv, rect(0.62, y, 0.92, y + 0.035), darken(c, 0.15), bv=0.004, gl=0.2, sh=0.25)
    D(cv, union(*[ell(0.80 + 0.04 * k, 0.72, 0.012, 0.006) for k in (-1, 0, 1)]), '#f4e8b0')


def coiled_panther(cv, cx, cy, r, col=GOLD):
    """The Arzhan gold panther: a feline curled into a ring, head over its own tail, round punched spirals."""
    S(cv, ring(cx, cy, r, r * 0.92, r * 0.42), rgrad(cx - r * 0.4, cy - r * 0.5, r * 2.2, lighten(col, 0.35), darken(col, 0.35)), bv=r * 0.18, gl=0.9, sh=0.45)
    for a in np.linspace(0.6, 5.4, 7):
        x, y = cx + r * math.cos(a), cy + r * 0.92 * math.sin(a)
        D(cv, ring(x, y, r * 0.09, r * 0.09, mw(0.006, 0.003)), darken(col, 0.35))
    hx, hy = cx - r * 0.55, cy - r * 0.70
    S(cv, union(ell(hx, hy, r * 0.34, r * 0.28), ell(hx - r * 0.24, hy + r * 0.06, r * 0.18, r * 0.14)), rgrad(hx - r * 0.1, hy - r * 0.1, r * 0.6, lighten(col, 0.4), darken(col, 0.25)), bv=r * 0.1, gl=0.9, sh=0.3)
    S(cv, union(ell(hx + r * 0.16, hy - r * 0.24, r * 0.09), ell(hx - r * 0.06, hy - r * 0.28, r * 0.09)), col, bv=r * 0.04, gl=0.8, sh=0.1)
    D(cv, ell(hx - r * 0.06, hy - r * 0.02, r * 0.06), '#5a3a0a')
    for a in (2.2, 3.4, 4.6):
        x, y = cx + r * 1.22 * math.cos(a), cy + r * 1.1 * math.sin(a)
        S(cv, ell(x, y, r * 0.13), col, bv=r * 0.05, gl=0.8, sh=0.2)


@wonder('ancient', 'steppe', flank=['tents'], tod='day', people='none', horizon=0.60, ground='#8aa058', splash=lambda cv: _arzhan_splash(cv))
def hz_arzhan_kurgan(cv):
    K.mountains(cv, 0.62, '#7a90b0', n=5, height=0.16)
    cv.over('#8aa058', band(0.60, 1.02))
    # the low wide stone mound; on its right the wheel of larch-log chambers not yet covered
    W_ = 0.46 if ICON else 0.70
    mound = ell(0.5, 0.74, W_, 0.16) * band(-9, 0.74)
    S(cv, mound, vgrad('#b4b0a6', '#6a6660', 0.58, 0.74), bv=0.04, gl=0.2, sh=0.35)
    rng = cv.rng
    st = Z()
    for _ in range(int(160 * W_)):
        x, y = 0.5 + (rng.random() - 0.5) * 2 * W_, 0.58 + 0.16 * rng.random()
        st = union(st, ell(x, y, 0.010 + 0.008 * rng.random(), 0.007))
    cv.over('#5a5650', st * mound * 0.45)
    logs = inter(mound, poly([(0.62, 0.74), (0.62, 0.55), (1.0 if ICON else 1.25, 0.55), (1.0 if ICON else 1.25, 0.74)]))
    S(cv, logs, vgrad('#b08a5a', '#6a4a2a', 0.58, 0.74), bv=0.01, gl=0.25, sh=0.0)
    cv.over('#4a2e14', union(*[ring(0.5, 0.70, W_ * k, 0.12 * k, mw(0.008, 0.003)) for k in (0.35, 0.6, 0.85)],
                             lines([((0.5, 0.70), (0.5 + W_ * math.cos(a), 0.70 + 0.14 * math.sin(a))) for a in np.linspace(-1.4, 0.3, 7)], mw(0.008, 0.003))) * logs * 0.8)
    # a ring of horse skulls laid at the foot of the mound
    for x in np.linspace(0.5 - W_ * 0.9, 0.5 + W_ * 0.9, 9 if ICON else 14):
        y = 0.75 + 0.03 * (1 - ((x - 0.5) / W_) ** 2)
        S(cv, union(ell(x, y, 0.016, 0.010), ell(x + 0.014, y + 0.003, 0.010, 0.007)), '#efe8d8', bv=0.004, gl=0.3, sh=0.2)
    coiled_panther(cv, 0.50, 0.87, 0.075)


def _arzhan_splash(cv):
    # herders on horseback riding round the mound, smoke from fires
    for i, x in enumerate((-0.20, -0.08, 1.06, 1.18)):
        d = 1 if x < 0.5 else -1
        A = horse(cv, x, 0.93, 0.13, d=d, col=('#7a4a28', '#3a2a20', '#b0884a', '#5a3a28')[i], legs='trot', head='fwd', tail='flow')
        rider(cv, A['back'], 0.11, d=d, coat=('#a8281e', '#2a4a8a', '#c8a050', '#5a6a3a')[i], legs='#3a2a20', hat='hood', hatc='#6a4a2a')
    for x in (-0.14, 1.12):
        cv.over('#e8e4dc', blur(union(ell(x, 0.56, 0.02), ell(x + 0.01, 0.50, 0.03), ell(x + 0.03, 0.43, 0.04)), 0.012) * 0.6)
        S(cv, poly([(x - 0.03, 0.62), (x, 0.58), (x + 0.03, 0.62)]), '#ff9a3a', bv=0.003, gl=0.4, sh=0, ol=0.3)


# ===================================================================================== Camel Saddles (Ancient)
@building('ancient', 'desert', tod='noon')
def hz_camel_saddler(cv):
    S(cv, ell(0.46, 0.935, 0.30, 0.03), '#8a6a3a', bv=0.004, sh=0, ol=0)                         # art fix pass: a shadow, a darker coat -
    A = camel(cv, 0.46, 0.93, 0.60, d=1, col='#a87444', legs='stand')                               # the thin pale legs now read on the sand
    sx, sy = A['seat']
    S(cv, poly([(sx - 0.17, sy + 0.02), (sx + 0.15, sy + 0.02), (sx + 0.13, sy + 0.12), (sx - 0.15, sy + 0.12)]), '#a8281e', bv=0.01, gl=0.25, sh=0.2)   # blanket
    cv.over('#e8c040', lines([((sx - 0.16, sy + 0.05 + 0.025 * i), (sx + 0.14, sy + 0.05 + 0.025 * i)) for i in range(3)], mw(0.008, 0.003)) * 0.8)
    for k in (-1, 1):                                                                                   # the two high wooden arches
        S(cv, line([(sx + k * 0.11, sy + 0.04), (sx + k * 0.08, sy - 0.12), (sx + k * 0.05, sy - 0.15)], mw(0.026, 0.012)), '#8a5a2a', bv=0.008, gl=0.4, sh=0.3)
        S(cv, ell(sx + k * 0.05, sy - 0.16, 0.022), '#c89a5a', bv=0.006, gl=0.6, sh=0.2)
    S(cv, line([(sx - 0.10, sy - 0.04), (sx + 0.10, sy - 0.04)], mw(0.02, 0.008)), '#7a4a22', bv=0.006, gl=0.3, sh=0.2)
    for k, c in ((-1, '#2a4a8a'), (1, '#2a6a4a')):                                                      # striped saddle bags
        bx = sx + k * 0.15
        m = rrect(bx - 0.06, sy + 0.04, bx + 0.06, sy + 0.20, 0.02)
        S(cv, m, c, bv=0.012, gl=0.25, sh=0.3)
        cv.over('#e8dcc0', union(*[rect(bx - 0.06, sy + 0.07 + 0.04 * i, bx + 0.06, sy + 0.085 + 0.04 * i) for i in range(3)]) * m * 0.9)
        D(cv, ells([(bx - 0.04 + 0.04 * j, sy + 0.215, 0.008, 0.012) for j in range(3)]), '#c83a2a')


@wonder('ancient', 'desert', flank=['palms', 'columns'], tod='dusk', people='none', splash=lambda cv: _palmyra_splash(cv))
def hz_great_colonnade_of_palmyra(cv):
    lime = '#e8c890'
    for x in (0.10, 0.20, 0.80, 0.90) + ((-0.10, -0.20, 1.10, 1.20) if not ICON else ()):  # the colonnade, brackets half-way up
        S(cv, rect(x - 0.025, 0.40, x + 0.025, 0.86), vgrad(lighten(lime, 0.1), darken(lime, 0.2), 0.4, 0.86), bv=0.012, sh=0.3)
        S(cv, rect(x - 0.045, 0.36, x + 0.045, 0.40), lime, bv=0.008, sh=0.2)
        S(cv, rect(x - 0.04, 0.58, x + 0.045, 0.61), darken(lime, 0.08), bv=0.006, sh=0.2)
        if not ICON:
            figure(cv, x, 0.58, 0.07, d=1, pose='stand', coat='#8a6a3a', legs='#8a6a3a', skin='#8a6a3a', robe='#8a6a3a', hat='hair', hatc='#7a5a2a')
    S(cv, rect(XMIN - 0.1 if not ICON else 0.04, 0.33, XMAX + 0.1 if not ICON else 0.96, 0.36), darken(lime, 0.05), bv=0.008, sh=0.3)
    # the Monumental Arch: three openings, the middle one higher (sample scene of r11kit)
    arch_m = sub(rect(0.27, 0.22, 0.73, 0.86), union(union(rect(0.43, 0.46, 0.57, 0.87), ell(0.5, 0.46, 0.07)),
                                                  union(rect(0.305, 0.58, 0.385, 0.87), ell(0.345, 0.58, 0.04)),
                                                  union(rect(0.615, 0.58, 0.695, 0.87), ell(0.655, 0.58, 0.04))))
    S(cv, arch_m, vgrad(lighten(lime, 0.12), darken(lime, 0.25), 0.22, 0.86), bv=0.012, gl=0.2, sh=0.4)
    D(cv, union(rect(0.26, 0.20, 0.74, 0.24), rect(0.27, 0.44, 0.73, 0.455)), lighten(lime, 0.1))
    cv.over(darken(lime, 0.35), lines([((0.30, 0.30), (0.40, 0.30)), ((0.60, 0.30), (0.70, 0.30)), ((0.46, 0.33), (0.54, 0.33))], mw(0.008, 0.003)) * 0.5)
    if ICON:
        A = camel(cv, 0.66, 0.95, 0.26, d=-1, col='#b0804a', legs='walk')                 # a camel in front
        sx, sy = A['seat']
        S(cv, rrect(sx - 0.07, sy - 0.03, sx + 0.07, sy + 0.05, 0.02), '#e8dcc0', bv=0.008, gl=0.3, sh=0.3)


def _palmyra_splash(cv):
    # a caravan coming down the street at sunset, merchants greeting it; the Temple of Bel on the right
    S(cv, rect(1.04, 0.44, 1.30, 0.80), vgrad('#f0c890', '#a07850', 0.44, 0.80), bv=0.01, sh=0.3)
    for x in np.arange(1.06, 1.30, 0.035):
        S(cv, rect(x - 0.008, 0.48, x + 0.008, 0.80), '#e8c08a', bv=0.003, sh=0.2)
        S(cv, poly([(x - 0.012, 0.44), (x - 0.012, 0.425), (x - 0.004, 0.425), (x - 0.004, 0.415), (x + 0.004, 0.415), (x + 0.004, 0.425), (x + 0.012, 0.425), (x + 0.012, 0.44)]), '#e8c08a', bv=0.002, sh=0.1)
    for i, x in enumerate((-0.18, -0.02, 0.32)):
        A = camel(cv, x, 0.97, 0.16, d=1, col=('#b0804a', '#c8965a', '#a87444')[i], legs='walk')
        sx, sy = A['seat']
        S(cv, union(rrect(sx - 0.05, sy - 0.03, sx + 0.05, sy + 0.04, 0.015), ell(sx, sy - 0.03, 0.04, 0.02)), ('#e8dcc0', '#c8a878', '#d8c8a0')[i], bv=0.008, gl=0.3, sh=0.3)
    figure(cv, 1.0, 0.98, 0.18, d=-1, pose='point', coat='#7a2a4a', robe='#7a2a4a', hat='turban')
    figure(cv, 1.08, 0.98, 0.17, d=-1, pose='look', coat='#2a4a6a', robe='#2a4a6a', hat='turban', hatc='#e8c040')


# ===================================================================================== Riding Academies (Renaissance)
@building('renaissance', 'interior')
def hz_riding_academy(cv):
    cv.fill(vgrad('#f2ece0', '#c8bea8', 0.0, 0.66))
    cv.over('#4a2e18', lines([((x, 0.0), (x, 0.66)) for x in np.arange(0.0, 1.05, 0.25)], mw(0.026, 0.01)))   # dark oak posts and beams
    cv.over('#4a2e18', band(0.0, 0.06))
    cv.over('#4a2e18', band(0.60, 0.66))
    for x in (0.12, 0.37, 0.62, 0.87):
        D(cv, union(rect(x - 0.05, 0.14, x + 0.05, 0.42), ell(x, 0.14, 0.05)), '#cfe0e8')
    cv.over(vgrad('#e2c890', '#b89a5a', 0.66, 1.0), band(0.66, 1.02))                                     # the sand
    cv.over('#a8884a', lines([((x, 0.98), (x + 0.3, 0.70)) for x in np.arange(-0.4, 1.0, 0.12)], mw(0.004, 0.0015)) * band(0.66, 1.02) * 0.4)
    for x in (0.14, 0.86):                                                                                # the two pillars
        S(cv, rect(x - 0.03, 0.30, x + 0.03, 0.92), vgrad('#8a6a42', '#4a3018', 0.3, 0.92), bv=0.012, gl=0.3, sh=0.4)
        S(cv, ell(x, 0.30, 0.035, 0.012), '#6a4a2a', bv=0.004, sh=0.1)
        thin(cv, line([(x, 0.56), (0.5 + (x - 0.5) * 0.4, 0.60)], mw(0.006, 0.0025)), '#c8a060', sh=0)
    A = horse(cv, 0.50, 0.92, 0.48, d=1, col='#6a3e22', legs='trot', head='low', tail='swish')
    rider(cv, A['back'], 0.40, d=1, coat='#2a3a6a', legs='#f0ece0', hat='tricorn')


@wonder('renaissance', 'hall', people='none', splash=lambda cv: _spanish_school_splash(cv))
def hz_winter_riding_school(cv):
    cv.fill(vgrad('#fbf8f2', '#e2dccc', 0.0, 0.70))
    # the gallery: white columns carrying a balcony, chandeliers
    S(cv, rect(lx(), 0.30, rx_(), 0.35), '#f6f2ea', bv=0.008, gl=0.3, sh=0.3)
    D(cv, rect(lx(), 0.33, rx_(), 0.345), GOLD)
    for x in np.arange(lx() + 0.06, rx_(), 0.16):
        S(cv, rect(x - 0.025, 0.06, x + 0.025, 0.30), hgrad('#ffffff', '#d8d2c4', x - 0.025, x + 0.025), bv=0.006, gl=0.3, sh=0.25)
        S(cv, rect(x - 0.03, 0.35, x + 0.03, 0.70), hgrad('#ffffff', '#d8d2c4', x - 0.03, x + 0.03), bv=0.006, gl=0.3, sh=0.25)
        D(cv, rect(x - 0.036, 0.35, x + 0.036, 0.37), GOLD)
    cv.over('#f0e8d8', lines([((x, 0.26), (x + 0.03, 0.30)) for x in np.arange(lx(), rx_(), 0.03)], mw(0.006, 0.0025)) * 0.8)
    for x in ((0.30, 0.70) if ICON else (-0.10, 0.30, 0.70, 1.10)):
        thin(cv, line([(x, 0.0), (x, 0.08)], mw(0.006, 0.002)), GOLD, sh=0)
        S(cv, union(ell(x, 0.12, 0.06, 0.03), poly([(x - 0.06, 0.12), (x, 0.20), (x + 0.06, 0.12)])), '#f0e8c8', bv=0.006, gl=0.9, sh=0.15)
        for k in (-1, 0, 1):
            glowdot(cv, x + k * 0.045, 0.095, 0.008, '#fff4c0', 0.9)
    cv.over(vgrad('#efe2c4', '#c8b48a', 0.70, 1.0), band(0.70, 1.02))
    back = levade_horse(cv, 0.56, 0.95, 0.40, d=1, col='#f4f2ec', mane='#dcd8d0', deg=30, cloth='#3a2a5a')
    rider(cv, back, 0.36, d=1, coat='#6a4a2a', legs='#f0ece0', hat='bicorne', saddle=None, lean=0.25,
          a1=[(0.14, 0.18), (0.24, 0.24)], a2=[(0.12, 0.20), (0.24, 0.22)])


def _spanish_school_splash(cv):
    for row in range(2):                                                                     # courtiers in the gallery
        for i, x in enumerate(np.arange(-0.20 + row * 0.07, 1.25, 0.14)):
            c = ('#7a2a4a', '#2a4a7a', '#c8a050', '#3a6a4a', '#8a3a2a')[(i + row) % 5]
            S(cv, ell(x, 0.27, 0.022, 0.026), SKINS[0], bv=0.006, gl=0.2, sh=0, ol=0.4)
            S(cv, ell(x, 0.31, 0.03, 0.025) * band(-9, 0.30), c, bv=0.006, gl=0.2, sh=0, ol=0.4)
            S(cv, ell(x - 0.004, 0.252, 0.024, 0.016) * band(-9, 0.26), '#efebe2', bv=0.004, gl=0.2, sh=0, ol=0.3)
    S(cv, rect(1.12, 0.40, 1.24, 0.66), GOLD, bv=0.01, gl=0.6, sh=0.3)                               # an equestrian portrait at the end
    S(cv, rect(1.135, 0.42, 1.225, 0.64), '#5a4a3a', bv=0.004, sh=0, ol=0.4)
    A = horse(cv, 1.18, 0.62, 0.06, d=-1, col='#e8e0d0', legs='walk', head='high')
    for x, d in ((-0.12, 1), (1.10, -1)):                                                    # more white horses at the piaffe
        A = horse(cv, x, 0.95, 0.26, d=d, col='#f4f2ec', mane='#dcd8d0', legs='trot', head='low', tail='hang')
        bx, by = A['back']
        S(cv, poly([(bx - 0.045, by - 0.004), (bx + 0.045, by - 0.004), (bx + 0.04, by + 0.05), (bx - 0.04, by + 0.05)]), '#3a2a5a', bv=0.006, gl=0.3, sh=0.15)
        D(cv, rect(bx - 0.04, by + 0.042, bx + 0.04, by + 0.05), GOLD)
        rider(cv, A['back'], 0.22, d=d, coat='#6a4a2a', legs='#f0ece0', hat='bicorne', saddle=None)


# ===================================================================================== Veterinary Schools (Renaissance)
@building('renaissance', 'town', tod='day', ground='#b8a888')
def hz_veterinary_college(cv):
    stone = '#e8dcc0'
    b = house(cv, 0.50, 0.86, 0.90, 0.40, wall=stone, roof='hip', roofc='#4a5a78', rh=0.12, windows='rows', door=False, courses='stone', storeys=2)
    D(cv, union(rect(0.36, 0.60, 0.64, 0.86), ell(0.50, 0.60, 0.14, 0.12)), '#3a2a1e', depth=-1)          # the arched gate
    D(cv, sub(ell(0.50, 0.60, 0.16, 0.14), ell(0.50, 0.60, 0.14, 0.12)) * band(-9, 0.60), lighten(stone, 0.12))
    S(cv, ell(0.50, 0.40, 0.06), '#f4ecd8', bv=0.01, gl=0.4, sh=0.3)                                        # a gilt horseshoe over it
    S(cv, sub(ell(0.50, 0.40, 0.045, 0.05), ell(0.50, 0.42, 0.025, 0.035)) * (1 - rect(0.47, 0.42, 0.53, 0.5)), GOLD, bv=0.006, gl=0.8, sh=0.2)
    A = horse(cv, 0.52, 0.86, 0.30, d=-1, col='#8a5a34', legs='walk', head='high')                          # a horse led out through the gate
    figure(cv, 0.28, 0.88, 0.34, d=-1, pose='lead', coat='#3a4a6a', legs='#e8e0d0', hat='tricorn')
    thin(cv, line([A['mouth'], (0.33, 0.65)], mw(0.006, 0.0025)), '#2a1a10', sh=0)


@wonder('renaissance', 'town', national=True, people='none', tod='dawn', ground='#c8b898', splash=lambda cv: _lyon_splash(cv))
def hz_capstone_saddle(cv):
    # the courtyard of the old coaching inn in the faubourg de la Guillotiere: wooden galleries round a cobbled yard
    S(cv, rect(lx(), 0.14, rx_(), 0.74), vgrad('#e8dcc0', '#b8a888', 0.14, 0.74), bv=0.008, sh=0.3)
    S(cv, poly([(lx() - 0.02, 0.15), (lx() + 0.04, 0.06), (rx_() - 0.04, 0.06), (rx_() + 0.02, 0.15)]), '#b0603e', bv=0.01, gl=0.2, sh=0.3)
    for y in (0.30, 0.50):                                                                       # two storeys of wooden galleries
        S(cv, rect(lx(), y, rx_(), y + 0.03), '#6a4424', bv=0.006, gl=0.3, sh=0.35)
        cv.over('#5a3a1e', lines([((x, y + 0.03), (x, y + 0.10)) for x in np.arange(lx(), rx_(), 0.025)], mw(0.006, 0.0025)) * 0.9)
        S(cv, rect(lx(), y + 0.10, rx_(), y + 0.115), '#6a4424', bv=0.004, sh=0.25)
        for x in np.arange(lx() + 0.04, rx_(), 0.20):
            S(cv, rect(x - 0.012, y - 0.16 if y > 0.4 else 0.15, x + 0.012, y), '#5a3a1e', bv=0.004, sh=0.25)
    D(cv, union(*[rect(x - 0.03, 0.18, x + 0.03, 0.27) for x in np.arange(lx() + 0.14, rx_(), 0.20)]), '#2a2a34', depth=-1)
    cv.over(vgrad('#a8a090', '#7a7266', 0.74, 1.0), band(0.74, 1.02))
    cv.over('#5a5248', lines([((x, 0.74), (x - 0.1, 1.0)) for x in np.arange(lx(), rx_() + 0.2, 0.06)], mw(0.005, 0.002)) * band(0.74, 1.02) * 0.4)
    # the royal shield with three gold fleurs-de-lis over the gate, above a horseshoe
    S(cv, poly([(0.42, 0.06), (0.58, 0.06), (0.58, 0.14), (0.50, 0.20), (0.42, 0.14)]), '#1e3a8a', bv=0.008, gl=0.5, sh=0.35)
    for (x, y) in ((0.465, 0.09), (0.535, 0.09), (0.50, 0.145)):
        S(cv, union(ell(x, y - 0.008, 0.007, 0.014), ell(x - 0.012, y, 0.008, 0.005), ell(x + 0.012, y, 0.008, 0.005), rect(x - 0.012, y + 0.006, x + 0.012, y + 0.011)), GOLD, bv=0.003, gl=0.8, sh=0)
    # a horse held by a groom, its master pointing to the foreleg
    A = horse(cv, 0.50, 0.94, 0.46, d=1, col='#7a4a28', legs='stand', head='high')
    figure(cv, 0.88, 0.97, 0.40, d=-1, pose='lead', coat='#5a4a3a', legs='#3a3430', hat='cap', hatc='#4a4650')
    thin(cv, line([A['mouth'], (0.94, 0.66)], mw(0.006, 0.0025)), '#2a1a10', sh=0)
    figure(cv, 0.16, 0.97, 0.42, d=1, pose='point', coat='#2a3a6a', legs='#2a2a30', hat='wig')


def _lyon_splash(cv):
    for i, x in enumerate((-0.20, -0.10, 1.06, 1.16, 1.24)):                                  # students in long coats
        figure(cv, x, 0.98 - 0.01 * (i % 2), 0.30, d=1 if x < 0.5 else -1, pose='look', coat=('#2a3a6a', '#3a4a7a', '#4a3a2a', '#2a3a6a', '#5a4a3a')[i],
               robe=('#2a3a6a', '#3a4a7a', '#4a3a2a', '#2a3a6a', '#5a4a3a')[i], hat=('tricorn', 'hair', 'tricorn', 'hair', 'tricorn')[i])


# ===================================================================================== Ranching (Industrial)
@building('industrial', 'country', tod='day', ground='#c8b060')
def hz_estancia(cv):
    house(cv, 0.52, 0.64, 0.80, 0.16, wall='#f4f2ea', roof='hip', roofc='#b0533a', rh=0.08, windows='rows', door=True, storeys=1)
    S(cv, rect(0.10, 0.64, 0.94, 0.66), '#d8d2c4', bv=0.004, sh=0.2)
    for x in (0.18, 0.34, 0.70, 0.86):
        S(cv, rect(x - 0.008, 0.52, x + 0.008, 0.64), '#6a4a2a', bv=0.003, sh=0.2)
    S(cv, rect(0.06, 0.505, 0.98, 0.52), '#b0533a', bv=0.004, sh=0.25)
    K.tree(cv, 0.08, 0.64, 0.30, kind='round', leaf='#3a6a2c')
    # the wooden corral, cattle in front
    for x in np.arange(0.02, 1.0, 0.12):
        S(cv, rect(x - 0.012, 0.70, x + 0.012, 0.86), '#7a5432', bv=0.004, sh=0.3)
    for y in (0.73, 0.79):
        S(cv, rect(0.0, y, 1.0, y + 0.018), '#9a6a3e', bv=0.004, gl=0.3, sh=0.3)
    cattle(cv, 0.30, 0.96, 0.36, d=1, col='#5a3420', horns='#ece4d0', long_=0.6)
    cattle(cv, 0.72, 0.94, 0.30, d=-1, col='#2a2420', patch='#f4f0e8', long_=0.6)


@wonder('industrial', 'industrial', flank=['skyline'], tod='day', people='none', ground='#8a7a5a', splash=lambda cv: _stockyards_splash(cv))
def hz_union_stock_yards(cv):
    lime = '#c8c0a8'
    # pens and packing-house chimneys behind
    for x in ((0.10, 0.88) if ICON else (-0.20, 0.10, 0.88, 1.18)):
        chimney(cv, x, 0.56, 0.24, w=0.04)
    cv.over('#8a6a4a', lines([((x, 0.60), (x, 0.70)) for x in np.arange(lx(), rx_(), 0.05)] + [((lx(), 0.62), (rx_(), 0.62)), ((lx(), 0.67), (rx_(), 0.67))], mw(0.008, 0.003)) * 0.8)
    # the limestone gate: a great round arch, a lower side arch, steep gables
    gate = union(rect(0.14, 0.30, 0.70, 0.90), rect(0.70, 0.46, 0.92, 0.90))
    gate = union(gate, poly([(0.12, 0.31), (0.42, 0.10), (0.72, 0.31)]), poly([(0.68, 0.47), (0.81, 0.33), (0.94, 0.47)]))
    S(cv, sub(gate, union(union(rect(0.28, 0.56, 0.56, 0.91), ell(0.42, 0.56, 0.14, 0.13)), union(rect(0.76, 0.66, 0.87, 0.91), ell(0.815, 0.66, 0.055, 0.05)))),
      vgrad(lighten(lime, 0.1), darken(lime, 0.25), 0.1, 0.9), bv=0.012, gl=0.2, sh=0.45)
    cv.over(darken(lime, 0.35), lines([((0.14, y), (0.92 if y > 0.47 else 0.70, y)) for y in np.arange(0.36, 0.90, 0.05)], mw(0.005, 0.002)) * gate * 0.4)
    S(cv, sub(ell(0.42, 0.56, 0.16, 0.15), ell(0.42, 0.56, 0.14, 0.13)) * band(-9, 0.58), lighten(lime, 0.08), bv=0.006, gl=0.3, sh=0)
    S(cv, poly([(0.12, 0.31), (0.42, 0.10), (0.72, 0.31), (0.69, 0.32), (0.42, 0.13), (0.15, 0.32)]), '#5a8a7a', bv=0.006, gl=0.4, sh=0.2)
    # the steer's head carved over the arch (Sherman)
    hx, hy = 0.42, 0.35
    for k in (-1, 1):                                                                       # horns sweeping out and up, ears below them
        S(cv, line([(hx + k * 0.035, hy - 0.045), (hx + k * 0.09, hy - 0.06), (hx + k * 0.115, hy - 0.10)], mw(0.018, 0.008)), '#d8d0b8', bv=0.004, gl=0.4, sh=0.25)
        S(cv, rot(ell(hx + k * 0.065, hy - 0.01, 0.03, 0.013), -k * 20, hx + k * 0.065, hy - 0.01), '#aaa28a', bv=0.006, gl=0.3, sh=0.2)
    face = union(poly([(hx - 0.05, hy - 0.05), (hx + 0.05, hy - 0.05), (hx + 0.032, hy + 0.06), (hx - 0.032, hy + 0.06)]), ell(hx, hy - 0.05, 0.05, 0.02))
    S(cv, face, vgrad('#c8c0a8', '#9a9278', hy - 0.07, hy + 0.06), bv=0.014, gl=0.3, sh=0.3)
    S(cv, ell(hx, hy + 0.07, 0.04, 0.028), '#a8a088', bv=0.01, gl=0.3, sh=0.15)              # the muzzle
    D(cv, ells([(hx - 0.016, hy + 0.074, 0.007, 0.006), (hx + 0.016, hy + 0.074, 0.007, 0.006)]), '#5a5444')
    D(cv, ells([(hx - 0.036, hy - 0.012, 0.006, 0.004), (hx + 0.036, hy - 0.012, 0.006, 0.004)]), '#5a5444')
    D(cv, ell(hx, hy - 0.04, 0.025, 0.01), '#d4ccb4')                                        # the curl on the brow
    cattle(cv, 0.42, 0.94, 0.20, d=1, col='#6a3a22', long_=0.9)


def _stockyards_splash(cv):
    for row, y in enumerate((0.74, 0.82, 0.90)):                                             # the grid of pens filled with steers
        for x in np.arange(XMIN + 0.02, -0.02, 0.07):
            cattle(cv, x + 0.02 * row, y + 0.06, 0.07 + 0.01 * row, d=1, col=('#6a3a22', '#2a2420', '#8a5a34')[int(x * 31) % 3], long_=0.8)
        for x in np.arange(1.02, XMAX, 0.07):
            cattle(cv, x + 0.02 * row, y + 0.06, 0.07 + 0.01 * row, d=-1, col=('#6a3a22', '#2a2420', '#8a5a34')[int(x * 31) % 3], long_=0.8)
    cv.over('#7a5a3a', lines([((x, 0.70), (x, 0.98)) for x in list(np.arange(XMIN, 0.0, 0.08)) + list(np.arange(1.0, XMAX, 0.08))] +
                             [((XMIN, y), (0.0, y)) for y in (0.76, 0.84, 0.92)] + [((1.0, y), (XMAX, y)) for y in (0.76, 0.84, 0.92)], 0.004) * 0.9)
    for x in (-0.22, 1.20):                                                                   # stock cars on the edge
        S(cv, rect(x - 0.06, 0.62, x + 0.06, 0.69), '#8a3a2a', bv=0.004, sh=0.2)
    A = horse(cv, 1.08, 0.99, 0.16, d=-1, col='#7a4a28', legs='walk', head='high')
    rider(cv, A['back'], 0.14, d=-1, coat='#5a4a3a', legs='#3a3a40', hat=wide_hat(cv, 0.14, '#4a3a2a'))


# ===================================================================================== Livestock Genomics (Information)
@building('information', 'country', tod='day', ground='#6a9a48')
def hz_genomic_breeding_centre(cv):
    S(cv, rect(0.20, 0.30, 0.96, 0.70), vgrad('#e8f2f8', '#9ac0d8', 0.3, 0.7), bv=0.008, gl=0.6, sh=0.35)      # the glass laboratory
    cv.over('#6a8aa0', lines([((x, 0.30), (x, 0.70)) for x in np.arange(0.20, 0.97, 0.076)] + [((0.20, 0.50), (0.96, 0.50))], mw(0.006, 0.0025)) * 0.7)
    S(cv, rect(0.18, 0.27, 0.98, 0.31), '#f4f6f8', bv=0.006, sh=0.3)
    cv.add('#ffffff', poly([(0.30, 0.30), (0.40, 0.30), (0.30, 0.50)]) * 0.35)
    S(cv, rect(0.70, 0.70, 0.94, 0.74), '#d8dce0', bv=0.004, sh=0.3)                                      # the step and the steaming dewar
    S(cv, union(rect(0.78, 0.60, 0.86, 0.70), ell(0.82, 0.60, 0.04, 0.012)), vgrad('#e8ecf0', '#8a929a', 0.6, 0.7), bv=0.01, gl=0.8, sh=0.3)
    cv.over('#ffffff', blur(union(ell(0.82, 0.56, 0.02), ell(0.80, 0.51, 0.025), ell(0.83, 0.46, 0.02)), 0.01) * 0.75)
    cattle(cv, 0.38, 0.92, 0.42, d=1, col='#2a2420', patch='#f4f0e8', long_=0.3)                            # a cow and her calf
    cattle(cv, 0.72, 0.94, 0.22, d=1, col='#2a2420', patch='#f4f0e8', long_=0.0)


# ===================================================================================== Legged Robots (Transhuman)
@building('transhuman', 'lab')
def hz_gait_laboratory(cv):
    for x in (0.10, 0.90):                                                                               # two camera poles
        S(cv, rect(x - 0.015, 0.16, x + 0.015, 0.84), '#3a3e46', bv=0.004, gl=0.5, sh=0.3)
        for y in (0.22, 0.46):
            S(cv, rrect(x - 0.04, y - 0.025, x + 0.04, y + 0.025, 0.01), '#2a2e34', bv=0.006, gl=0.5, sh=0.3)
            glowdot(cv, x + (0.04 if x < 0.5 else -0.04), y, 0.01, '#ff4a3a', 0.9)
    S(cv, poly([(0.14, 0.94), (0.20, 0.80), (0.80, 0.80), (0.86, 0.94)]), '#2a2e34', bv=0.01, gl=0.4, sh=0.4)       # the treadmill
    S(cv, poly([(0.18, 0.86), (0.22, 0.80), (0.78, 0.80), (0.82, 0.86)]), '#4a4e56', bv=0.004, gl=0.3, sh=0)
    cv.over('#5a5e66', lines([((0.22 + 0.06 * i, 0.80), (0.18 + 0.068 * i, 0.86)) for i in range(10)], mw(0.004, 0.0015)) * 0.5)
    for (x, y) in ((0.30, 0.835), (0.46, 0.83), (0.58, 0.84), (0.70, 0.83)):                             # glowing footfall pads
        cv.glow(ell(x, y, 0.03, 0.01), '#7fe8ff', 0.02, 0.9)
        D(cv, ell(x, y, 0.025, 0.008), '#bff4ff')
    legbot(cv, 0.50, 0.83, 0.52, d=1, col='#5a5e66', joint='#1e1e24', raise_=True)
    D(cv, rect(0.36, 0.50, 0.46, 0.52), '#e8742a')


@building('transhuman', 'orbit', limb_y=0.96)
def hz_hull_walker_bay(cv):
    hull = ell(0.30, 1.18, 0.95, 0.78)
    S(cv, hull, rgrad(0.10, 0.50, 1.1, '#ffffff', '#8a929c'), bv=0.03, gl=0.6, sh=0.4)
    cv.over('#9aa2ac', union(*[ring(0.30, 1.18, 0.95 * k, 0.78 * k, mw(0.006, 0.0025)) for k in (0.92, 0.84)]) * hull * 0.6)
    cv.over('#7a828c', lines([((0.30 + 0.95 * math.cos(a), 1.18 + 0.78 * math.sin(a)), (0.30 + 0.70 * math.cos(a), 1.18 + 0.58 * math.sin(a))) for a in np.linspace(-1.6, -0.2, 8)], mw(0.006, 0.0025)) * hull * 0.5)
    D(cv, union(rrect(0.10, 0.50, 0.20, 0.56, 0.01), rrect(0.66, 0.66, 0.76, 0.72, 0.01)), '#2a3a5a')
    # a six-legged walker clinging to the curve
    bx, by = 0.52, 0.44
    for k, (fx, fy) in enumerate(((0.30, 0.48), (0.40, 0.42), (0.36, 0.52), (0.66, 0.52), (0.72, 0.60), (0.58, 0.56))):
        kx, ky = (bx + fx) / 2 + (-0.02 if fx < bx else 0.03), min(by, fy) - 0.10
        c = '#6a727c' if k % 2 else '#a8b0b8'
        S(cv, taper([(bx, by), (kx, ky)], 0.03, 0.022), c, bv=0.006, gl=0.6, sh=0.3)
        S(cv, taper([(kx, ky), (fx, fy)], 0.022, 0.014), c, bv=0.005, gl=0.6, sh=0.3)
        S(cv, ell(kx, ky, 0.014), '#2a2e34', bv=0.004, gl=0.6, sh=0.1)
        S(cv, ell(fx, fy, 0.016, 0.01), '#e0a030', bv=0.004, gl=0.5, sh=0.2)
    S(cv, rot(rrect(bx - 0.10, by - 0.05, bx + 0.10, by + 0.05, 0.03), -20, bx, by), vgrad('#e8ecf0', '#6a727c', by - 0.06, by + 0.06), bv=0.02, gl=0.8, sh=0.4)
    S(cv, ell(bx + 0.10, by - 0.04, 0.035, 0.03), '#3a3e46', bv=0.008, gl=0.6, sh=0.2)
    glowdot(cv, bx + 0.115, by - 0.045, 0.012, '#7fe8ff', 0.9)


@building('transhuman', 'moon', horizon=0.52)
def hz_regolith_hauler_depot(cv):
    S(cv, poly([(-0.1, 0.40), (0.30, 0.52), (1.1, 0.96), (1.1, 1.1), (-0.1, 1.1)]), vgrad('#8a8a86', '#4a4a48', 0.4, 1.0), bv=0.02, gl=0.1, sh=0.2)   # the crater slope
    cv.over('#2a2a2a', poly([(0.30, 0.52), (1.1, 0.96), (1.1, 1.0), (0.32, 0.56)]) * 0.35)
    S(cv, poly([(0.62, 0.52), (0.78, 0.46), (1.1, 0.50), (1.1, 0.60)]), '#6a6a66', bv=0.01, sh=0.2)
    for (x, y) in ((0.16, 0.78), (0.30, 0.90), (0.10, 0.94)):
        D(cv, ell(x, y, 0.05, 0.016), '#3a3a38', depth=-1)
    cv.over('#d8d6d0', blur(union(ell(0.26, 0.60, 0.04, 0.02), ell(0.20, 0.58, 0.03, 0.02)), 0.01) * 0.6)
    legbot(cv, 0.52, 0.80, 0.54, d=1, col='#e8e4dc', joint='#2a2a30', load='#e0782a', tilt=0.25)


# ===================================================================================== units
@unit('country', 'industrial', tod='day', ground='#c8a868')
def hz_cattle_drive_outfit(cv):
    cv.over('#e0caa0', blur(union(ell(0.20, 0.86, 0.20, 0.08), ell(0.08, 0.80, 0.12, 0.08)), 0.03) * 0.75)    # dust
    cattle(cv, 0.72, 0.94, 0.30, d=1, col='#a84a2a', patch='#f4ece0')
    cattle(cv, 0.86, 0.80, 0.22, d=1, col='#6a3a22')
    A = horse(cv, 0.34, 0.95, 0.44, d=1, col='#8a5a34', legs='trot', head='fwd', tail='flow')
    P = rider(cv, A['back'], 0.38, d=1, coat='#c8a060', legs='#3a4a6a', hat=wide_hat(cv, 0.38, '#6a4a2a'),
              a1=[(0.12, 0.30), (0.10, 0.48)])
    hx, hy = P['a1'][1]
    cv.over('#c8a060', ring(hx + 0.02, hy - 0.06, 0.07, 0.025, mw(0.008, 0.003)))                    # the rope coil swung overhead
    S(cv, poly([(P['n'][0] - 0.03, P['n'][1] + 0.01), (P['n'][0] + 0.03, P['n'][1] + 0.01), (P['n'][0], P['n'][1] + 0.04)]), '#c8281e', bv=0.003, sh=0)


@unit('country', 'transhuman', tod='day')
def hz_robot_mule(cv):
    for k, (hip, knee, ank) in enumerate((((0.24, 0.06), (0.30, 0.46), (0.20, 0.82)), ((0.20, 0.06), (0.10, 0.44), (0.12, 0.86)))):   # a soldier striding ahead
        c = '#5a6040' if k else '#6a7048'
        S(cv, taper([hip, knee, ank], 0.10, 0.075), c, bv=0.015, gl=0.3, sh=0.3)
        cv.over('#3a4028', ells([(knee[0] - 0.01, knee[1] - 0.12, 0.03, 0.02), (knee[0] + 0.01, knee[1] + 0.10, 0.025, 0.018)]) * 0.6)
        S(cv, union(rrect(ank[0] - 0.045, ank[1] - 0.08, ank[0] + 0.045, ank[1] + 0.06, 0.02), ell(ank[0] + 0.05, ank[1] + 0.045, 0.065, 0.028)), '#2a2418', bv=0.012, gl=0.5, sh=0.35)
    legbot(cv, 0.64, 0.92, 0.56, d=-1, col='#4a5236', joint='#1e1e18', load='#6a7448')
    D(cv, rect(0.56, 0.40, 0.60, 0.43), '#e8742a')


@unit('moon', 'transhuman', horizon=0.62)
def hz_lava_tube_walker(cv):
    pit = ell(0.56, 0.86, 0.34, 0.11)
    S(cv, pit, '#050506', bv=0.0, sh=0, ol=0.6, depth=-1)
    cv.over('#6a6a66', inter(sub(ell(0.56, 0.86, 0.34, 0.11), ell(0.58, 0.90, 0.32, 0.10)), band(0.70, 0.88)) * 0.9)     # the lit far rim
    cv.add('#fff8d0', blur(poly([(0.30, 0.56), (0.42, 0.88), (0.68, 0.94)]), 0.03) * pit * 0.45)                   # the beam into the dark
    legbot(cv, 0.34, 0.80, 0.42, d=1, col='#c8ccd2', joint='#2a2e34', slim=True, lamp=True, tilt=0.45)


if __name__ == '__main__':
    run('icons_r11_rh', ICONS, 'r11_rh', procs=4)
