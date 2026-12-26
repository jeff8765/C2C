"""Round 11 "Grandeur" - thread RO, the Harbor: buildings, World Wonders and the capstone of batch RO.

    python icons_r11_ro.py [ids] [--procs 4]                                   -> art/out/r11_ro/
    $env:PAINT_MODE='splash'; python icons_r11_ro.py; Remove-Item Env:PAINT_MODE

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


# ===================================================================================== ship motifs (copied from icons_r11_ur)
def hull(cv, xs, xb, wl, fb, col, bow='raked', stern='transom', sheer=0.0, keel=0.012, sh=0.25):
    """A hull in side view from stern x xs to bow x xb on waterline wl, freeboard fb. Returns H (X(t), Y(t) deck line)."""
    d = 1 if xb > xs else -1
    L = abs(xb - xs)

    def X(t):
        return xs + (xb - xs) * t

    def Y(t):
        return wl - fb - sheer * ((2 * t - 1) ** 2) * (1.0 if t > 0.5 else 0.7)
    bd, bw = {'raked': (0.035, -0.02), 'clipper': (0.07, -0.03), 'plumb': (0.0, 0.0), 'spoon': (0.05, -0.05)}[bow]
    sd, sw = {'transom': (0.0, 0.02), 'round': (-0.02, 0.05), 'high': (-0.03, 0.06)}[stern]
    top = [(X(t), Y(t)) for t in np.linspace(0, 1, 14)]
    top[-1] = (X(1) + d * bd * L, Y(1))
    top[0] = (X(0) + d * sd * L, Y(0))
    pts = top + [(X(1) + d * bw * L, wl + keel), (X(0) + d * sw * L, wl + keel)]
    m = poly(pts)
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.28), wl - fb - sheer, wl + keel), bv=0.01, gl=0.35, sh=sh)
    return dict(X=X, Y=Y, d=d, L=L, wl=wl, fb=fb, m=m, xs=xs, xb=xb)


def funnel(cv, x, yb, h, w, col='#1e1e22', rake=0.0, cap='#1a1a1a', band_=None, smoke=None, d=1):
    tx = x - d * rake * h
    m = poly([(x - w / 2, yb), (x + w / 2, yb), (tx + w / 2, yb - h), (tx - w / 2, yb - h)])
    S(cv, m, col, bv=0.006, gl=0.45, sh=0.25)
    if band_:
        D(cv, m * band(yb - h * 0.75, yb - h * 0.55), band_, ol=0.2)
    if cap:
        D(cv, m * band(yb - h - 0.01, yb - h * 0.88), cap, ol=0.2)
    if smoke:
        sx, sy = tx, yb - h
        pts = [(sx, sy), (sx - d * 0.08, sy - 0.05), (sx - d * 0.2, sy - 0.07), (sx - d * 0.36, sy - 0.06)]
        cv.over(smoke, blur(taper(pts, 0.035, 0.09), 0.012) * 0.75)
    return tx, yb - h


def foam(cv, x0, x1, wl, a=0.55):
    cv.over('#ffffff', blur(rect(min(x0, x1), wl - 0.004, max(x0, x1), wl + 0.008), 0.006) * a)


def sail_ship(cv, cx, wl, L, d=1, hull_c='#3a2a1e', sail='#f0e8d4', masts=3, furled=False):
    """a small three-masted square-rigger in side view (for harbours and splashes)"""
    H = hull(cv, cx - d * L / 2, cx + d * L / 2, wl, L * 0.11, hull_c, bow='raked', stern='high', sheer=L * 0.03)
    for i in range(masts):
        t = 0.25 + 0.25 * i if masts == 3 else 0.5
        mx, my = H['X'](t), H['Y'](t)
        mh = L * (0.75 if i == 1 else 0.62)
        thin(cv, line([(mx, my), (mx, my - mh)], mw(0.008, 0.003)), '#4a3020', sh=0.1)
        for k in range(3):
            y0 = my - mh * (0.95 - 0.28 * k)
            w = L * (0.07 + 0.025 * k)
            if furled:
                thin(cv, line([(mx - w, y0), (mx + w, y0)], mw(0.008, 0.003)), '#e8e0cc', sh=0.05)
            else:
                S(cv, poly([(mx - w * 0.85, y0), (mx + w * 0.85, y0), (mx + w, y0 + mh * 0.24), (mx - w, y0 + mh * 0.24)]), sail, bv=0.006, gl=0.3, sh=0.12, ol=0.45)
    return H


def gaff_cutter(cv, cx, wl, L, d=1, hull_c='#1a1a1e', sail='#f4efe2', pennant='#c8302a'):
    """a revenue cutter: one tall raked mast, a huge gaff mainsail on a long boom overhanging the stern, a topsail,
    a long bowsprit with two jibs"""
    H = hull(cv, cx - d * L / 2, cx + d * L / 2, wl, L * 0.10, hull_c, bow='plumb', stern='transom', sheer=L * 0.02)
    D(cv, H['m'] * band(wl - L * 0.07, wl - L * 0.055), '#e8e0c8', ol=0.2)                 # a pale strake with two gun ports
    for t in (0.42, 0.62):
        D(cv, rect(H['X'](t) - L * 0.015, wl - L * 0.075, H['X'](t) + L * 0.015, wl - L * 0.05), '#141414')
    mx, my = H['X'](0.62), H['Y'](0.62)
    top = (mx - d * L * 0.05, my - L * 0.95)
    thin(cv, line([(mx, my), top], mw(0.012, 0.005)), '#5a3a1a')
    boom_end = (H['X'](-0.10), my - L * 0.08)
    gaff_end = (H['X'](0.02), my - L * 0.66)
    main = poly([(mx - d * L * 0.01, my - L * 0.10), (mx - d * L * 0.035, my - L * 0.70), gaff_end, boom_end])
    S(cv, main, vgrad(lighten(sail, 0.05), darken(sail, 0.14), my - L * 0.7, my), bv=0.012, gl=0.3, sh=0.2, ol=0.5)
    S(cv, poly([(mx - d * L * 0.04, my - L * 0.72), (top[0], top[1]), gaff_end]), sail, bv=0.008, gl=0.3, sh=0.15, ol=0.5)   # topsail
    thin(cv, union(line([(mx, my - L * 0.08), boom_end], mw(0.01, 0.004)), line([(mx - d * L * 0.035, my - L * 0.70), gaff_end], mw(0.01, 0.004))), '#5a3a1a', sh=0.1)
    bx, by = H['X'](1.0), H['Y'](1.0)
    tip = (bx + d * L * 0.42, by - L * 0.05)
    thin(cv, line([(bx, by), tip], mw(0.01, 0.004)), '#5a3a1a', sh=0.1)
    S(cv, poly([(mx + d * L * 0.01, my - L * 0.86), tip, (mx + d * L * 0.06, my - L * 0.06)]), sail, bv=0.008, gl=0.3, sh=0.15, ol=0.5)
    S(cv, poly([(mx + d * L * 0.02, my - L * 0.62), (bx + d * L * 0.16, by - L * 0.02), (mx + d * L * 0.30, my - L * 0.04)]), darken(sail, 0.05), bv=0.006, gl=0.3, sh=0.1, ol=0.5)
    if pennant:                                                                         # a long plain masthead pennant
        S(cv, poly([top, (top[0] - d * L * 0.20, top[1] + L * 0.02), (top[0], top[1] + L * 0.035)]), pennant, bv=0.003, gl=0.2, sh=0.1, ol=0.4)
    return H


def paddle_tug(cv, cx, wl, L, d=1, hull_c='#1a1a1e', band_='#c8302a'):
    """a stubby side-paddle steam tug: a big paddle box amidships, a tall funnel with a red band, a towing hook aft"""
    H = hull(cv, cx - d * L / 2, cx + d * L / 2, wl, L * 0.13, hull_c, bow='plumb', stern='round', sheer=L * 0.02)
    D(cv, H['m'] * band(wl - L * 0.13, wl - L * 0.115), '#d8c8a0', ol=0.2)
    S(cv, rect(cx - L * 0.22, H['Y'](0.5) - L * 0.09, cx + L * 0.14, H['Y'](0.5) + 0.004), '#e8e0cc', bv=0.006, gl=0.3, sh=0.2)
    pb = union(ell(cx - d * L * 0.02, wl - L * 0.10, L * 0.19, L * 0.17) * band(-9, wl - L * 0.05))
    S(cv, pb, vgrad('#3a3a42', '#141418', wl - L * 0.27, wl), bv=0.02, gl=0.4, sh=0.3)
    cv.over('#d8c8a0', union(*[line([(cx - d * L * 0.02, wl - L * 0.07), (cx - d * L * 0.02 + L * 0.17 * math.cos(math.radians(a)), wl - L * 0.07 - L * 0.17 * math.sin(math.radians(a)))],
                                    mw(0.008, 0.003)) for a in (20, 55, 90, 125, 160)]) * pb * 0.8)
    fx = cx + d * L * 0.05
    funnel(cv, fx, H['Y'](0.5) - L * 0.08, L * 0.42, L * 0.07, col='#1a1a1e', band_=band_, smoke='#3a3a40', d=d)
    thin(cv, line([(cx + d * L * 0.32, H['Y'](0.8)), (cx + d * L * 0.32, H['Y'](0.8) - L * 0.30)], mw(0.008, 0.003)), '#4a3020')
    return H


# ===================================================================================== RO: the Harbor
@building('classical', 'sea', tod='day', horizon=0.40)
def hz_harbor_mole(cv):
    stone = '#d8b880'
    S(cv, poly([(0.0, 0.70), (0.30, 0.64), (0.40, 0.70), (0.0, 0.80)]), '#c8a870', bv=0.01, sh=0.3)          # the shore
    arm = taper(bez((0.06, 0.78), (0.70, 0.86), (0.84, 0.46), 24), 0.11, 0.07)
    S(cv, arm, vgrad(lighten(stone, 0.1), darken(stone, 0.25), 0.46, 0.92), bv=0.02, gl=0.2, sh=0.45)
    cv.over(darken(stone, 0.35), lines([(p, (p[0] + 0.01, p[1] + 0.04)) for p in bez((0.10, 0.76), (0.70, 0.84), (0.84, 0.47), 14)], mw(0.006, 0.0025)) * arm * 0.5)
    cv.over('#ffffff', blur(taper(bez((0.10, 0.86), (0.78, 0.96), (0.94, 0.48), 24), 0.03, 0.02), 0.01) * 0.75)   # foam on the seaward side
    S(cv, union(rect(0.81, 0.36, 0.87, 0.48), poly([(0.80, 0.36), (0.84, 0.31), (0.88, 0.36)])), '#e8dcc0', bv=0.006, sh=0.3)  # a small beacon tower
    cv.glow(ell(0.84, 0.34, 0.015), '#ffd060', 0.03, 0.8)
    galley_m = poly([(0.30, 0.64), (0.58, 0.64), (0.62, 0.60), (0.56, 0.68), (0.32, 0.68), (0.26, 0.60)])
    S(cv, galley_m, '#6a4428', bv=0.01, gl=0.3, sh=0.3)                                     # a moored ship in the lee
    thin(cv, line([(0.44, 0.64), (0.44, 0.44)], mw(0.01, 0.004)), '#4a3020')
    S(cv, poly([(0.36, 0.46), (0.52, 0.46), (0.53, 0.58), (0.35, 0.58)]), '#f0e4c8', bv=0.008, gl=0.3, sh=0.2)
    D(cv, rect(0.355, 0.50, 0.525, 0.52), '#a83a2a')


def _cothon_far(cv):
    """splash: the rectangular merchant basin beyond with ships, the city behind"""
    S(cv, poly([(XMIN - 0.1, 0.40), (XMAX + 0.1, 0.40), (XMAX + 0.1, 0.30), (XMIN - 0.1, 0.30)]), '#c8a870', bv=0.006, sh=0.2)
    far_town(cv, 0.31, '#d8c8a8', 2)
    basin = poly([(-0.24, 0.50), (-0.02, 0.50), (0.02, 0.62), (-0.24, 0.66)])
    cv.over('#2a6a9a', basin)
    for x in (-0.20, -0.12, -0.05):
        S(cv, poly([(x - 0.03, 0.56), (x + 0.03, 0.56), (x + 0.02, 0.58), (x - 0.02, 0.58)]), '#6a4428', bv=0.004, sh=0.2)
        S(cv, poly([(x - 0.012, 0.50), (x + 0.012, 0.50), (x + 0.014, 0.555), (x - 0.014, 0.555)]), '#f0e4c8', bv=0.004, sh=0.1)
    if not ICON:
        for x in (1.06, 1.16):
            K.tree(cv, x, 0.84, 0.20, kind='palm', leaf='#4a8a3a')


@wonder('classical', 'sea', tod='noon', horizon=0.30, people='none', splash=_cothon_far)
def hz_cothon_of_carthage(cv):
    ochre, col_ = '#d8b070', '#f4eee0'
    cx, cy, rx, ry = 0.5, 0.62, 0.46, 0.30
    S(cv, poly([(xl(0.1), 0.40), (xr(0.1), 0.40), (xr(0.1), 1.02), (xl(0.1), 1.02)]), vgrad('#d8b880', '#a8844a', 0.40, 1.0), bv=0.0, sh=0, ol=0)   # the land
    S(cv, ell(cx, cy, rx, ry), ochre, bv=0.02, gl=0.2, sh=0.3)
    # the ring of ship sheds: radial slots, each with a white column between, bows of warships in them
    for a in np.arange(0, 360, 10):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        p0 = (cx + rx * 0.80 * ca, cy + ry * 0.80 * sa)
        p1 = (cx + rx * 0.97 * ca, cy + ry * 0.97 * sa)
        D(cv, line([p0, p1], mw(0.024, 0.01)), '#5a3a20', depth=-1)
        q = (cx + rx * 0.80 * math.cos(math.radians(a + 5)), cy + ry * 0.80 * math.sin(math.radians(a + 5)))
        S(cv, ell(q[0], q[1] - 0.008, 0.008, 0.01), col_, bv=0.004, gl=0.5, sh=0.15, ol=0.3)
    water = ell(cx, cy, rx * 0.78, ry * 0.78)
    cv.over(vgrad('#2a7ab8', '#12406a', cy - ry, cy + ry), water)
    cv.add('#ffffff', blur(ring(cx, cy, rx * 0.76, ry * 0.76, 0.006), 0.004) * 0.4)
    # the round island with the admiral's tower and a causeway
    S(cv, rect(cx - 0.02, cy + ry * 0.16, cx + 0.02, cy + ry * 0.8), ochre, bv=0.006, sh=0.2)
    S(cv, ell(cx, cy, rx * 0.30, ry * 0.30), ochre, bv=0.016, gl=0.2, sh=0.4)
    for a in np.arange(0, 360, 20):
        D(cv, line([(cx + rx * 0.22 * math.cos(math.radians(a)), cy + ry * 0.22 * math.sin(math.radians(a))),
                    (cx + rx * 0.29 * math.cos(math.radians(a)), cy + ry * 0.29 * math.sin(math.radians(a)))], mw(0.016, 0.006)), '#5a3a20', depth=-1)
    S(cv, union(rect(cx - 0.05, cy - 0.20, cx + 0.05, cy + 0.01), ell(cx, cy + 0.01, 0.05, 0.015)), vgrad(col_, '#c8b490', cy - 0.2, cy), bv=0.012, gl=0.3, sh=0.4)
    S(cv, union(rect(cx - 0.065, cy - 0.23, cx + 0.065, cy - 0.20), poly([(cx - 0.05, cy - 0.23), (cx, cy - 0.27), (cx + 0.05, cy - 0.23)])), '#b84a32', bv=0.006, sh=0.3)
    D(cv, rect(cx - 0.012, cy - 0.15, cx + 0.012, cy - 0.10), '#3a2a20', depth=-1)
    for a in (200, 250, 300, 340):                                                     # a few warships under oars in the basin
        x, y = cx + rx * 0.55 * math.cos(math.radians(a)), cy + ry * 0.55 * math.sin(math.radians(a))
        S(cv, rot(ell(x, y, 0.04, 0.010), -a + 90, x, y), '#3a2a1e', bv=0.004, sh=0.2)


@building('industrial', 'harbour', tod='day')
def hz_bonded_warehouse(cv):
    brick = '#9a4a32'
    S(cv, rect(0.04, 0.08, 0.96, 0.86), vgrad(lighten(brick, 0.06), darken(brick, 0.2), 0.08, 0.86), bv=0.01, sh=0.3)
    cv.over(darken(brick, 0.4), lines([((0.04, y), (0.96, y)) for y in np.arange(0.10, 0.86, 0.025)], mw(0.006, 0.0025)) * rect(0.04, 0.08, 0.96, 0.86) * 0.35)
    door = union(rect(0.22, 0.30, 0.78, 0.86), ell(0.50, 0.30, 0.28, 0.12))
    S(cv, door * band(0.18, 0.9), '#5a3a22', bv=0.01, gl=0.2, sh=0, ol=0.6, depth=-0.6)
    cv.over('#3a2414', lines([((x, 0.18), (x, 0.86)) for x in np.arange(0.28, 0.78, 0.07)], mw(0.008, 0.003)) * door * 0.7)
    D(cv, rect(0.495, 0.20, 0.505, 0.86), '#2a1a0e')
    for y in (0.36, 0.70):                                                              # iron straps
        D(cv, rect(0.23, y, 0.77, y + 0.025), '#2a2a2e')
    # the heavy padlock on the hasp, the red wax seal on a cord
    S(cv, arc(0.50, 0.50, 0.05, 0.06, 180, 360, mw(0.022, 0.009)), '#8a8e96', bv=0.006, gl=0.7, sh=0.3)
    S(cv, rrect(0.43, 0.50, 0.57, 0.62, 0.02), rgrad(0.47, 0.53, 0.12, '#5a5e66', '#1e1e22'), bv=0.016, gl=0.7, sh=0.4)
    D(cv, union(ell(0.50, 0.55, 0.012), rect(0.496, 0.55, 0.504, 0.59)), '#0a0a0a')
    thin(cv, line([(0.56, 0.60), (0.60, 0.68)], mw(0.008, 0.003)), '#c8a060')
    S(cv, ell(0.61, 0.70, 0.04), rgrad(0.60, 0.69, 0.05, '#e04a3a', '#7a1410'), bv=0.012, gl=0.5, sh=0.35)
    D(cv, ring(0.61, 0.70, 0.022, 0.022, mw(0.006, 0.0025)), '#6a1008')
    # barrels and sacks stacked beside
    for (x, y) in ((0.12, 0.80), (0.12, 0.64)):
        S(cv, union(rect(x - 0.075, y - 0.08, x + 0.075, y + 0.06), ell(x, y - 0.08, 0.075, 0.02)), '#8a5a2a', bv=0.02, gl=0.3, sh=0.4)
        D(cv, union(rect(x - 0.075, y - 0.05, x + 0.075, y - 0.04), rect(x - 0.075, y + 0.02, x + 0.075, y + 0.03)), '#2a2a2e')
    for (x, y) in ((0.86, 0.80), (0.92, 0.70)):
        S(cv, union(ell(x, y, 0.07, 0.06), ell(x, y - 0.06, 0.04, 0.03)), '#d8c8a0', bv=0.02, gl=0.2, sh=0.4)


def _livorno_quay(cv):
    """splash: ships of many rigs at anchor and merchants bargaining on the quay"""
    for x, k, c in ((-0.18, 3, '#4a3020'), (1.12, 2, '#2a2a30'), (1.22, 3, '#6a3a20')):
        sail_ship(cv, x, 0.66, 0.16, d=1 if x < 0.5 else -1, hull_c=c, masts=k if k != 2 else 1, furled=(x > 1.15))
    for i, (x, hat, coat, d) in enumerate(((-0.20, 'turban', '#2a5a8a', 1), (-0.13, 'top', '#1a1a1e', -1), (1.04, 'hair', '#8a2a2a', 1), (1.11, 'turban', '#c89a3a', -1), (1.20, 'top', '#2a2a30', -1))):
        figure(cv, x, 0.97, 0.18, d=d, pose='offer' if i % 2 else 'stand', coat=coat, legs='#3a3430', hat=hat, skin=SKINS[(i + 1) % 4])
    for x in (-0.06, 0.96):
        S(cv, union(rect(x - 0.03, 0.88, x + 0.03, 0.95), ell(x, 0.88, 0.03, 0.01)), '#8a5a2a', bv=0.01, gl=0.3, sh=0.3)


@wonder('industrial', 'harbour', tod='day', people='none', splash=_livorno_quay)
def hz_porto_mediceo(cv):
    terra, stone = '#b85a3a', '#c8c0b0'
    # the old fortress: a squat brick keep on a bastion, left
    S(cv, poly([(0.02, 0.86), (0.04, 0.56), (0.40, 0.56), (0.44, 0.86)]), vgrad(lighten(terra, 0.08), darken(terra, 0.22), 0.56, 0.86), bv=0.012, gl=0.15, sh=0.4)
    S(cv, rect(0.10, 0.30, 0.30, 0.58), vgrad(lighten(terra, 0.05), darken(terra, 0.2), 0.30, 0.58), bv=0.012, gl=0.15, sh=0.4)
    S(cv, union(*[rect(x, 0.27, x + 0.03, 0.31) for x in np.arange(0.10, 0.30, 0.05)], rect(0.09, 0.30, 0.31, 0.32)), darken(terra, 0.08), bv=0.004, sh=0.2)
    D(cv, union(rect(0.18, 0.40, 0.22, 0.48), rect(0.08, 0.66, 0.12, 0.70), rect(0.32, 0.66, 0.36, 0.70)), '#2a1a12', depth=-1)
    # the old stone lighthouse on its own rock: two square stages with a lantern
    lx = 0.80
    S(cv, ell(lx, 0.86, 0.12, 0.03), '#6a6a68', bv=0.01, sh=0.3)
    S(cv, poly([(lx - 0.07, 0.86), (lx - 0.06, 0.42), (lx + 0.06, 0.42), (lx + 0.07, 0.86)]), vgrad(stone, darken(stone, 0.2), 0.42, 0.86), bv=0.012, gl=0.2, sh=0.4)
    D(cv, rect(lx - 0.075, 0.42, lx + 0.075, 0.45), lighten(stone, 0.1))
    S(cv, poly([(lx - 0.05, 0.42), (lx - 0.045, 0.20), (lx + 0.045, 0.20), (lx + 0.05, 0.42)]), vgrad(stone, darken(stone, 0.2), 0.20, 0.42), bv=0.012, gl=0.2, sh=0.4)
    D(cv, rect(lx - 0.06, 0.19, lx + 0.06, 0.215), lighten(stone, 0.1))
    S(cv, rect(lx - 0.03, 0.12, lx + 0.03, 0.19), '#f4f0d8', bv=0.006, gl=0.8, sh=0.2)
    S(cv, poly([(lx - 0.04, 0.12), (lx, 0.07), (lx + 0.04, 0.12)]), '#4a4a50', bv=0.006, sh=0.2)
    cv.glow(ell(lx, 0.155, 0.025), '#fff2b0', 0.04, 0.8)
    for y in (0.30, 0.56, 0.72):
        D(cv, rect(lx - 0.008, y, lx + 0.008, y + 0.04), '#3a3a40', depth=-1)
    # the bronze statue on its tall pedestal on the quay, front centre
    S(cv, rect(0.48, 0.74, 0.62, 0.90), '#e8e0d0', bv=0.01, gl=0.2, sh=0.45)
    S(cv, rect(0.46, 0.72, 0.64, 0.75), '#f0e8d8', bv=0.006, sh=0.3)
    figure(cv, 0.55, 0.72, 0.24, d=-1, pose='point', coat='#5a4a2a', legs='#5a4a2a', hat='hair', hatc='#4a3a20', skin='#6a5a30')


@building('renaissance', 'harbour', tod='day', horizon=0.34)
def hz_wet_dock(cv):
    stone = '#b8b0a0'
    S(cv, poly([(xl(0.1), 0.34), (xr(0.1), 0.34), (xr(0.1), 1.02), (xl(0.1), 1.02)]), vgrad('#c8c0b0', '#9a9488', 0.34, 1.0), bv=0.0, sh=0, ol=0)
    S(cv, poly([(0.06, 0.38), (0.94, 0.38), (0.99, 0.80), (0.01, 0.80)]), '#8a8478', bv=0.01, sh=0.3)            # the stone walls
    basin = poly([(0.12, 0.42), (0.88, 0.42), (0.93, 0.78), (0.07, 0.78)])
    S(cv, basin, vgrad('#4a8a8a', '#1e4a52', 0.42, 0.78), bv=0.016, gl=0.4, sh=0, ol=0.7, depth=-1)
    cv.add('#ffffff', lines([((x, y), (x + 0.08, y)) for y in (0.70, 0.74) for x in (0.2, 0.5, 0.7)], mw(0.006, 0.0025)) * basin * 0.25)
    cv.over(darken(stone, 0.4), lines([((0.06 + 0.88 * t - 0.05 * t, 0.38), (0.01 + 0.98 * t, 0.80)) for t in np.linspace(0, 1, 12)], mw(0.005, 0.002)) * sub(poly([(0.06, 0.38), (0.94, 0.38), (0.99, 0.80), (0.01, 0.80)]), basin) * 0.4)
    sail_ship(cv, 0.50, 0.66, 0.56, d=1, hull_c='#2a2018', furled=True)
    # the closed mitre gates of the lock in front, meeting in a V that points against the sea
    cv.over('#2a5a7a', band(0.86, 1.02) * 0.9)
    S(cv, rect(xl(0.1), 0.80, xr(0.1), 0.86), '#9a9488', bv=0.008, sh=0.3)
    for k in (-1, 1):
        g = poly([(0.5 + k * 0.30, 0.86), (0.5 + k * 0.30, 0.78), (0.5, 0.72), (0.5, 0.80)])
        S(cv, g, '#5a3a22', bv=0.01, gl=0.3, sh=0.45, ol=0.7)
        cv.over('#2a1a0e', lines([((0.5 + k * 0.30 * t, 0.78 - 0.06 * (1 - t)), (0.5 + k * 0.30 * t, 0.86 - 0.06 * (1 - t))) for t in np.linspace(0.15, 0.85, 5)], mw(0.008, 0.003)) * g * 0.8)
        thin(cv, line([(0.5 + k * 0.30, 0.78), (0.5 + k * 0.44, 0.74)], mw(0.022, 0.009)), '#4a3020', sh=0.35)   # balance beams


def _west_india_splash(cv):
    """splash: cranes swinging hogsheads ashore, watchmen with lanterns along the high outer wall"""
    for x in (-0.14, 1.08):
        S(cv, rect(x - 0.012, 0.36, x + 0.012, 0.72), '#4a3a2a', bv=0.004, sh=0.3)
        S(cv, line([(x, 0.38), (x + 0.12, 0.44)], 0.01), '#4a3a2a', bv=0.003, sh=0.3)
        thin(cv, line([(x + 0.11, 0.44), (x + 0.11, 0.56)], 0.003), '#2a2a2a')
        S(cv, union(rect(x + 0.09, 0.56, x + 0.13, 0.61), ell(x + 0.11, 0.56, 0.02, 0.006)), '#8a5a2a', bv=0.006, gl=0.3, sh=0.3)
    for i, x in enumerate((-0.20, -0.04, 1.02, 1.18)):
        P = figure(cv, x, 0.96, 0.17, d=1 if x < 0.5 else -1, pose='hold', coat='#1e2a4a', legs='#2a2a30', hat='top', hatc='#1a1a1e')
        glowdot(cv, P['a1'][1][0], P['a1'][1][1] + 0.01, 0.008, '#ffd070', 0.9)


@wonder('renaissance', 'harbour', tod='day', national=True, people='none', horizon=0.62, splash=_west_india_splash)
def hz_capstone_harbor(cv):
    brick = '#7a5038'
    # the long five-storey warehouse range behind the dock
    S(cv, rect(xl(0.05) if not ICON else 0.04, 0.22, xr(0.05) if not ICON else 0.96, 0.60), vgrad(lighten(brick, 0.08), darken(brick, 0.18), 0.22, 0.60), bv=0.01, gl=0.15, sh=0.35)
    x0, x1 = (0.04, 0.96) if ICON else (XMIN, XMAX)
    S(cv, rect(x0, 0.19, x1, 0.225), darken(brick, 0.25), bv=0.004, sh=0.2)
    wm = Z()
    for r in range(5):
        y = 0.25 + r * 0.068
        for x in np.arange(x0 + 0.03, x1 - 0.02, 0.06):
            wm = union(wm, rect(x, y, x + 0.022, y + 0.036))
    D(cv, wm, '#1e1a18', depth=-1)
    for x in np.arange(x0 + 0.20, x1, 0.30):                                     # loading doors with hoist beams
        D(cv, rect(x - 0.02, 0.25, x + 0.02, 0.58), '#3a2418', depth=-1)
        thin(cv, line([(x, 0.205), (x + 0.04, 0.205)], mw(0.01, 0.004)), '#2a2a2a')
    # the high dock wall and quay
    S(cv, rect(x0, 0.58, x1, 0.64), '#8a7a68', bv=0.006, sh=0.3)
    # the basin with tall West Indiamen moored
    cv.over(vgrad('#6a7a84', '#3a4a54', 0.64, 1.0), band(0.645, 1.02))
    for x, L in ((0.30, 0.42), (0.74, 0.36)) if ICON else ((0.30, 0.42), (0.74, 0.36), (-0.06, 0.30), (1.10, 0.32)):
        sail_ship(cv, x, 0.84, L, d=1, hull_c='#1e1a18', furled=True)
        foam(cv, x - L / 2, x + L / 2, 0.84, 0.25)


@building('industrial', 'harbour', tod='day')
def hz_dredge_yard(cv):
    cv.over(vgrad('#8a7048', '#5a4428', 0.62, 0.86), band(0.62, 0.86) * 0.7)          # muddy water
    # the hopper barge, heaped with mud
    S(cv, poly([(0.56, 0.70), (0.98, 0.70), (0.96, 0.80), (0.58, 0.80)]), '#5a3a2a', bv=0.01, gl=0.3, sh=0.35)
    S(cv, union(ell(0.77, 0.70, 0.18, 0.05) * band(-9, 0.70)), '#6a4a2a', bv=0.02, gl=0.2, sh=0.2)
    # the black bucket dredger: hull, deckhouse, tall gantry and the ladder of buckets
    H = hull(cv, 0.04, 0.58, 0.76, 0.06, '#1a1a1e', bow='plumb', stern='transom')
    D(cv, H['m'] * band(0.73, 0.745), '#a83a2a', ol=0.2)
    S(cv, rect(0.08, 0.58, 0.26, 0.70), '#e8e0cc', bv=0.006, sh=0.25)
    D(cv, rect(0.10, 0.61, 0.24, 0.64), '#2a3a4a')
    funnel(cv, 0.17, 0.58, 0.16, 0.04, col='#1a1a1e', band_='#a83a2a', smoke='#4a4448')
    thin(cv, union(line([(0.34, 0.70), (0.42, 0.22)], mw(0.022, 0.009)), line([(0.50, 0.70), (0.42, 0.22)], mw(0.022, 0.009))), '#2a2a30', sh=0.35)
    lad = [(0.42, 0.24), (0.66, 0.92)]
    ang = math.atan2(lad[1][1] - lad[0][1], lad[1][0] - lad[0][0])
    nx, ny = math.sin(ang), -math.cos(ang)                                           # the side the buckets hang on
    thin(cv, line(lad, mw(0.034, 0.014)), '#2a2a30', sh=0.4)
    for t in np.linspace(0.04, 0.88, 7):
        x, y = lad[0][0] + (lad[1][0] - lad[0][0]) * t, lad[0][1] + (lad[1][1] - lad[0][1]) * t
        bx, by = x + nx * 0.035, y + ny * 0.035
        S(cv, rot(union(rect(bx - 0.035, by - 0.022, bx + 0.035, by + 0.012), ell(bx, by + 0.012, 0.035, 0.016)), -math.degrees(ang) + 90 - 90, bx, by),
          '#b8501e', bv=0.008, gl=0.4, sh=0.3, ol=0.6)
        D(cv, ell(bx, by - 0.018, 0.028, 0.008), '#4a3018')
    S(cv, ell(0.42, 0.24, 0.035), '#4a4e56', bv=0.008, gl=0.6, sh=0.3)              # the top tumbler


@building('atomic', 'sea', tod='storm', horizon=0.60)
def hz_storm_surge_barrier(cv):
    cv.over('#3a4a5a', band(-0.1, 0.3) * 0.25)
    for x in (0.10, 0.40, 0.70) if ICON else (-0.20, 0.10, 0.40, 0.70, 1.00):     # the shining steel gates between the piers
        g = union(ell(x + 0.15, 0.70, 0.13, 0.12) * band(-9, 0.70), rect(x + 0.02, 0.70, x + 0.28, 0.74))
        S(cv, g, vgrad('#e0e6ec', '#6a7480', 0.58, 0.74), bv=0.02, gl=0.8, sh=0.35)
        cv.over('#5a6470', lines([((x + 0.15 + 0.13 * math.cos(math.radians(a)), 0.70 + 0.12 * math.sin(math.radians(a))),
                                  (x + 0.15, 0.70)) for a in (200, 230, 260, 290, 320, 340)], mw(0.006, 0.0025)) * g * 0.6)
    for x in (0.10, 0.40, 0.70, 1.00) if ICON else (-0.20, 0.10, 0.40, 0.70, 1.00, 1.30):   # concrete piers with hooded steel roofs
        S(cv, rect(x - 0.035, 0.52, x + 0.035, 0.84), vgrad('#e8e4dc', '#9a968e', 0.52, 0.84), bv=0.01, gl=0.3, sh=0.4)
        S(cv, union(ell(x, 0.52, 0.05, 0.10) * band(-9, 0.52), poly([(x - 0.05, 0.52), (x, 0.36), (x + 0.05, 0.52)])),
          hgrad('#f4f6f8', '#7a8490', x - 0.05, x + 0.05), bv=0.016, gl=0.9, sh=0.3)
    cv.over('#ffffff', blur(band(0.80, 0.84), 0.01) * 0.4)


def _dike_close(cv):
    """splash: the closing of the last gap - a crane dropping a load of boulder clay, crowds cheering on the dike"""
    # the last gap far out on the dike, open water still running through it, a crane on the dike dropping boulder clay
    cv.over('#5a7a8a', poly([(0.488, 0.50), (0.512, 0.50), (0.515, 0.53), (0.485, 0.53)]))
    S(cv, rect(0.528, 0.40, 0.536, 0.52), '#2a2a30', bv=0.002, sh=0.2)
    S(cv, line([(0.532, 0.41), (0.50, 0.44)], 0.005), '#2a2a30', bv=0.002, sh=0.2)
    thin(cv, line([(0.50, 0.44), (0.50, 0.49)], 0.002), '#1a1a1a')
    S(cv, ell(0.50, 0.495, 0.009, 0.007), '#5a4a3a', bv=0.003, sh=0.2)
    # crowds in caps and coats along both edges of the dike in front, cheering
    coats = ('#2a2a30', '#4a3a2a', '#3a4a5a', '#5a4a3a')
    for side, xs in ((-1, np.linspace(0.20, 0.36, 5)), (1, np.linspace(0.64, 0.80, 5))):
        for i, x in enumerate(xs):
            y = 0.84 + 0.12 * (abs(x - 0.5) - 0.14) / 0.16
            figure(cv, x, y, 0.13 + 0.04 * (abs(x - 0.5) - 0.14) / 0.16, d=-side, pose='raise1' if i % 2 else 'stand', coat=coats[i % 4],
                   legs='#2a2a30', hat='cap' if i % 3 else 'bowler', skin=SKINS[i % 3])


@wonder('atomic', 'sea', tod='day', horizon=0.46, people='none', flank=None, splash=_dike_close)
def hz_afsluitdijk(cv):
    # the calm lake on the right is lighter and greener than the grey sea on the left
    cv.over(vgrad('#8ab8c8', '#5a9aa8', 0.46, 1.0), poly([(0.52, 0.46), (xr(0.1), 0.46), (xr(0.1), 1.02), (0.70, 1.02)]))
    cv.over(vgrad('#5a6a7a', '#2a3a4a', 0.46, 1.0), poly([(xl(0.1), 0.46), (0.48, 0.46), (0.28, 1.02), (xl(0.1), 1.02)]) * 0.85)
    # the dead-straight dike running to the horizon: grass slopes, basalt toe, the road on top
    dk = poly([(0.47, 0.46), (0.53, 0.46), (0.86, 1.02), (0.14, 1.02)])
    S(cv, dk, vgrad('#8ab060', '#4a7a3a', 0.46, 1.0), bv=0.0, gl=0.1, sh=0.2, ol=0.4)
    D(cv, poly([(0.47, 0.46), (0.484, 0.46), (0.24, 1.02), (0.14, 1.02)]), '#4a4a4c')
    D(cv, poly([(0.493, 0.46), (0.507, 0.46), (0.62, 1.02), (0.38, 1.02)]), '#5a5a60')
    cv.over('#f4f0e0', line([(0.50, 0.47), (0.50, 1.0)], mw(0.008, 0.003)) * 0.8)
    cv.over('#ffffff', blur(line([(0.47, 0.46), (0.14, 1.02)], 0.015), 0.01) * 0.6)    # surf on the seaward toe
    # the small stone monument tower beside the road
    S(cv, union(rect(0.60, 0.52, 0.68, 0.80), rect(0.585, 0.78, 0.695, 0.82)), vgrad('#d8d4cc', '#8a8680', 0.5, 0.82), bv=0.01, gl=0.3, sh=0.4)
    S(cv, rect(0.595, 0.49, 0.685, 0.53), '#c8c4bc', bv=0.006, sh=0.3)
    D(cv, union(rect(0.625, 0.58, 0.655, 0.66), rect(0.625, 0.70, 0.655, 0.74)), '#3a3a40', depth=-1)
    S(cv, union(line([(0.62, 0.76), (0.66, 0.76)], mw(0.01, 0.004))), '#c8c4bc', bv=0.003, sh=0.1)


@building('atomic', 'sea', tod='day', horizon=0.56)
def hz_offshore_launch_pad(cv):
    ship(cv, 0.18, 0.60, 0.22, kind='supply', d=1, hull='#e05a2a', upper='#f2efe8')
    # four legs into the sea, the square deck, the red-and-white launch tower and a rocket
    for x in (0.34, 0.50, 0.80, 0.92):
        S(cv, rect(x - 0.018, 0.66, x + 0.018, 0.94), vgrad('#e8a030', '#6a4a20', 0.66, 0.94), bv=0.006, gl=0.4, sh=0.3)
    S(cv, poly([(0.28, 0.62), (0.98, 0.62), (0.98, 0.68), (0.28, 0.68)]), '#8a9098', bv=0.008, gl=0.4, sh=0.4)
    D(cv, rect(0.28, 0.68, 0.98, 0.70), '#e8a030')
    tx = 0.56
    S(cv, rect(tx - 0.045, 0.14, tx + 0.045, 0.62), '#c8ccd2', bv=0.006, sh=0.35)
    cv.over('#e8601e', union(*[rect(tx - 0.045, y, tx + 0.045, y + 0.03) for y in np.arange(0.16, 0.6, 0.08)]) * 0.9)
    cv.over('#5a5e66', lines([((tx - 0.045, y), (tx + 0.045, y + 0.04)) for y in np.arange(0.14, 0.6, 0.04)], mw(0.005, 0.002)) * 0.6)
    K.rocket(cv, 0.72, 0.62, 0.46, col='#f4f4f2', trim='#2a2a30')
    for t in (0.26, 0.40):
        thin(cv, line([(tx + 0.045, t), (0.70, t + 0.02)], mw(0.008, 0.003)), '#8a9098')
    cv.over('#ffffff', blur(rect(0.30, 0.92, 0.96, 0.95), 0.006) * 0.5)


def _san_marco_splash(cv):
    """splash: the second platform with engineers watching"""
    for x in (1.00, 1.22):
        S(cv, rect(x - 0.012, 0.66, x + 0.012, 0.80), '#6a6e76', bv=0.004, sh=0.3)
    S(cv, rect(0.96, 0.62, 1.26, 0.67), '#d8dce0', bv=0.006, sh=0.35)
    S(cv, rect(1.04, 0.54, 1.18, 0.62), '#f2f2ee', bv=0.006, sh=0.3)
    D(cv, rect(1.06, 0.56, 1.16, 0.59), '#2a3a4a')
    for i, x in enumerate((0.99, 1.02, 1.21)):
        figure(cv, x, 0.62, 0.09, d=-1, pose='look', coat='#f4f0e6', legs='#c8b490', hat='hair', skin=SKINS[2 + i % 3])


@wonder('atomic', 'coast', tod='noon', horizon=0.50, people='none', splash=_san_marco_splash, water='#2aa8b0')
def hz_san_marco_platform(cv):
    # the palm-fringed coast behind
    S(cv, poly([(xl(0.1), 0.50), (xr(0.1), 0.50), (xr(0.1), 0.56), (xl(0.1), 0.57)]), '#e8d8a8', bv=0.004, sh=0.1)
    for x in (np.arange(0.04, 1.0, 0.11) if ICON else np.arange(XMIN, XMAX, 0.1)):
        K.tree(cv, x, 0.53, 0.10, kind='palm', leaf='#3a8a3a')
    cv.over(vgrad('#5ad0c8', '#1a8a98', 0.58, 1.0), band(0.57, 1.02))
    cv.add('#ffffff', lines([((x, y), (x + 0.06, y)) for y in np.arange(0.62, 1.0, 0.05) for x in np.arange(XMIN, XMAX, 0.17) + (y * 3) % 0.1], mw(0.005, 0.002)) * 0.25)
    # the low square platform on stilts
    for x in (0.18, 0.34, 0.66, 0.82):
        S(cv, rect(x - 0.016, 0.76, x + 0.016, 0.94), '#5a5e66', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rect(0.10, 0.70, 0.90, 0.77), vgrad('#f4f4f0', '#b8bcc0', 0.70, 0.77), bv=0.008, gl=0.4, sh=0.4)
    D(cv, rect(0.10, 0.77, 0.90, 0.785), '#e8601e')
    if ICON:
        # the slim four-stage rocket on its inclined launcher rail
        thin(cv, line([(0.40, 0.70), (0.58, 0.20)], mw(0.026, 0.01)), '#8a8e96', sh=0.35)
        S(cv, rect(0.36, 0.62, 0.48, 0.70), '#6a6e76', bv=0.006, sh=0.3)
        S(cv, rot(union(rect(0.497, 0.16, 0.533, 0.62), ell(0.515, 0.16, 0.018, 0.04)), -20, 0.515, 0.40), '#f4f4f0', bv=0.012, gl=0.6, sh=0.35)
        cv.over('#2a2a30', rot(union(rect(0.497, 0.30, 0.533, 0.315), rect(0.497, 0.44, 0.533, 0.455), rect(0.497, 0.54, 0.533, 0.555)), -20, 0.515, 0.40))
    else:
        # the rocket rising on its white plume
        cv.over('#ffffff', blur(taper([(0.50, 0.70), (0.52, 0.40), (0.55, 0.18)], 0.14, 0.03), 0.02) * 0.85)
        K.puff(cv, 0.44, 0.66, 0.08, 5, col='#f4f2ee', drift=(-0.06, -0.01), a=0.9)
        K.puff(cv, 0.60, 0.66, 0.08, 5, col='#f4f2ee', drift=(0.06, -0.01), a=0.9)
        S(cv, rot(union(rect(0.552, 0.02, 0.578, 0.17), ell(0.565, 0.02, 0.013, 0.03)), -6, 0.565, 0.10), '#f4f4f0', bv=0.008, gl=0.6, sh=0.3)
        cv.glow(ell(0.556, 0.18, 0.015), '#ffd060', 0.03, 1.0)


@building('nanotech', 'moon', sky_body='earth', sky_pos=(0.80, 0.18, 0.08))
def hz_sintered_landing_pad(cv):
    # the low berm, the fused grey pad, a ring of blue lights
    S(cv, ell(0.5, 0.80, 0.46, 0.13), '#8a8680', bv=0.02, gl=0.2, sh=0.4)
    S(cv, ell(0.5, 0.80, 0.40, 0.105), vgrad('#5a5856', '#3a3836', 0.70, 0.90), bv=0.012, gl=0.5, sh=0, ol=0.6, depth=-0.5)
    cv.over('#2a2826', union(ring(0.5, 0.80, 0.26, 0.068, mw(0.006, 0.0025)), ring(0.5, 0.80, 0.14, 0.036, mw(0.006, 0.0025))) * 0.6)
    for a in np.arange(0, 360, 30):
        glowdot(cv, 0.5 + 0.36 * math.cos(math.radians(a)), 0.80 + 0.094 * math.sin(math.radians(a)), 0.009, '#4ab8ff', 1.0)
    # a lander coming down on its engine
    S(cv, union(rect(0.43, 0.28, 0.57, 0.40), poly([(0.45, 0.28), (0.50, 0.22), (0.55, 0.28)])), '#e8e4d8', bv=0.012, gl=0.6, sh=0.4)
    S(cv, rect(0.41, 0.40, 0.59, 0.46), '#d8a84a', bv=0.008, gl=0.8, sh=0.3)
    for k in (-1, 1):
        thin(cv, line([(0.5 + k * 0.08, 0.44), (0.5 + k * 0.14, 0.54)], mw(0.012, 0.005)), '#9aa0aa', sh=0.3)
    cv.add('#ffe8b0', blur(poly([(0.48, 0.46), (0.52, 0.46), (0.56, 0.66), (0.44, 0.66)]), 0.02) * 0.7)


@building('nanotech', 'orbit', limb_y=0.94)
def hz_lander_berth(cv):
    # the station's side: a big truss and an open hangar ring
    module_cyl(cv, 0.50, 0.14, 1.2, 0.07, 0, col='#d8dce2', windows=True)
    S(cv, ring(0.50, 0.52, 0.34, 0.30, 0.07), vgrad('#e8ecf0', '#7a828c', 0.22, 0.82), bv=0.02, gl=0.6, sh=0.45)
    thin(cv, union(line([(0.40, 0.20), (0.40, 0.24)], mw(0.03, 0.012)), line([(0.60, 0.20), (0.60, 0.24)], mw(0.03, 0.012))), '#9aa0aa')
    cv.over('#141820', ell(0.50, 0.52, 0.27, 0.235))
    for a in np.arange(0, 360, 30):
        glowdot(cv, 0.50 + 0.30 * math.cos(math.radians(a)), 0.52 + 0.265 * math.sin(math.radians(a)), 0.009, '#ffb040', 0.9)
    # the squat four-legged lander nestled inside
    S(cv, rect(0.40, 0.40, 0.60, 0.56), vgrad('#ffffff', '#c8ccd0', 0.40, 0.56), bv=0.016, gl=0.6, sh=0.4)
    S(cv, rect(0.38, 0.56, 0.62, 0.62), '#d8a84a', bv=0.01, gl=0.9, sh=0.3)
    D(cv, rect(0.46, 0.43, 0.54, 0.48), '#2a3a4a')
    for k in (-1, 1):
        thin(cv, union(line([(0.5 + k * 0.10, 0.60), (0.5 + k * 0.17, 0.70)], mw(0.014, 0.006)), line([(0.5 + k * 0.05, 0.62), (0.5 + k * 0.08, 0.71)], mw(0.012, 0.005))), '#b8bec8', sh=0.3)
        S(cv, ell(0.5 + k * 0.17, 0.71, 0.03, 0.01), '#9aa0aa', bv=0.004, sh=0.2)
    thin(cv, line(bez((0.62, 0.50), (0.72, 0.48), (0.78, 0.36), 12), mw(0.016, 0.006)), '#e8a030', sh=0.3)   # fuel lines
    thin(cv, line(bez((0.62, 0.53), (0.74, 0.54), (0.80, 0.42), 12), mw(0.012, 0.005)), '#4a8ac8', sh=0.3)


@unit('sea', 'renaissance', tod='day', horizon=0.62)
def hz_revenue_cutter(cv):
    gaff_cutter(cv, 0.40, 0.80, 0.50, d=1)
    cv.over('#ffffff', blur(poly([(0.66, 0.80), (0.84, 0.78), (0.70, 0.82)]), 0.008) * 0.8)
    foam(cv, 0.12, 0.66, 0.80, 0.5)


@unit('sea', 'industrial', tod='day', horizon=0.56)
def hz_steam_tug(cv):
    # the dismasted ship astern on the tow, the stubby paddle tug ahead
    H = hull(cv, 0.0, 0.42, 0.70, 0.11, '#6a4a30', bow='raked', stern='high', sheer=0.025)
    D(cv, H['m'] * band(0.62, 0.645), '#e8dcc0', ol=0.2)
    for t in (0.3, 0.5, 0.7):
        D(cv, rect(H['X'](t) - 0.012, 0.623, H['X'](t) + 0.012, 0.643), '#1a1410')
    for t, h in ((0.28, 0.20), (0.58, 0.12)):                                     # broken mast stumps, a trailing rope
        x, y = H['X'](t), H['Y'](t)
        thin(cv, poly([(x - 0.01, y), (x + 0.01, y), (x + 0.012, y - h + 0.02), (x + 0.02, y - h), (x - 0.004, y - h + 0.015), (x - 0.012, y - h)]), '#5a3a20', sh=0.25)
    cv.over('#3a2a1a', line(bez((H['X'](0.28), H['Y'](0.28) - 0.16), (0.04, 0.62), (0.02, 0.72), 10), mw(0.006, 0.0025)) * 0.8)
    T = paddle_tug(cv, 0.68, 0.82, 0.40, d=1)
    thin(cv, line(bez((T['X'](0.08), T['Y'](0.08) - 0.02), (0.44, 0.78), (H['X'](1.0), H['Y'](1.0)), 12), mw(0.012, 0.005)), '#c8a870', sh=0.15)
    foam(cv, 0.48, 0.90, 0.82, 0.6)
    cv.over('#ffffff', blur(poly([(0.88, 0.80), (0.96, 0.78), (0.92, 0.84)]), 0.008) * 0.8)


if __name__ == '__main__':
    run('icons_r11_ro', ICONS, 'r11_ro', procs=4)
