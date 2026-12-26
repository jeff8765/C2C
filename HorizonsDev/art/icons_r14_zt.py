"""Round 14 "Cavalcade" - batch ZT (Part III World Wonders, Information era): 10 wonders, icon 64 + splash 720 x 480
from one scene each (@wonder).  Requests: content/r14/staging/ZT/art_ZT.tsv; facts: ZT/notes_ZT.md.
Painter r14-art-w2, 2026-12-05.  No text, flags, logos or likenesses.  Space scenes: one Sun, black shadows.

    python icons_r14_zt.py [ids] --procs 4                                                         -> out/r14_zt/icon
    $env:PAINT_MODE='splash'; python icons_r14_zt.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zt/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ph import ellpts, glowline, sun, rock_blob, truss                # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, smoke                      # noqa: F401
from icons_r8_world_b import ridge, blob, curve                                 # noqa: F401
from icons_r12_ke import water                                                  # noqa: F401
from icons_r11_rv import dish_                                                  # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05


def vfade(y1):
    """1 at the top, 0 at y1"""
    return np.clip(1 - YN / y1, 0, 1)


def gold_box(cv, x, y, w, h, ang=0, col='#d8a83a'):
    m = rot(rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2), ang, x, y)
    S(cv, m, rgrad(x - w * 0.3, y - h * 0.3, max(w, h) * 1.2, lighten(col, 0.35), darken(col, 0.35)), bv=min(w, h) * 0.2, gl=0.8, sh=0.3)
    cv.over(darken(col, 0.4), rot(lines([((x - w / 2, y), (x + w / 2, y)), ((x, y - h / 2), (x, y + h / 2))], mw(0.005, 0.002)), ang, x, y) * m * 0.4)
    return m


def panel(cv, p0, p1, w, col='#2a4aa8', cells=6):
    """a flat solar wing from p0 to p1, width w, with cell lines"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
    m = poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)])
    S(cv, m, hgrad(lighten(col, 0.25), darken(col, 0.2), min(x0, x1), max(x0, x1) + 0.001), bv=0.004, gl=0.7, sh=0.3, ol=0.6)
    segs = [((x0 + (x1 - x0) * t + nx, y0 + (y1 - y0) * t + ny), (x0 + (x1 - x0) * t - nx, y0 + (y1 - y0) * t - ny)) for t in np.linspace(0, 1, cells + 1)[1:-1]]
    segs.append(((x0, y0), (x1, y1)))
    cv.over('#c8d0e0', lines(segs, mw(0.004, 0.0015)) * m * 0.5)
    return m


# ===================================================================================== 11 Maunakea
def obs_dome(cv, x, base, r, col='#f2f2f0', kind='dome', open_=False, beam=None):
    """an observatory: a drum with a hemispherical dome ('dome') or a silver cylinder enclosure ('drum')"""
    if kind == 'drum':
        m = union(rect(x - r, base - r * 1.5, x + r, base), ell(x, base - r * 1.5, r, r * 0.25))
        S(cv, m, hgrad(lighten(col, 0.15), darken(col, 0.35), x - r, x + r), bv=r * 0.2, gl=0.7, sh=0.35, ol=0.55)
        D(cv, rect(x - r * 0.15, base - r * 1.55, x + r * 0.15, base - r * 0.5), darken(col, 0.4), depth=-1)
        top = (x, base - r * 1.6)
    else:
        S(cv, rect(x - r * 0.95, base - r * 0.55, x + r * 0.95, base), hgrad(lighten(col, 0.05), darken(col, 0.3), x - r, x + r), bv=r * 0.1, gl=0.3, sh=0.35, ol=0.55)
        m = ell(x, base - r * 0.55, r, r) * band(-9, base - r * 0.55)
        S(cv, m, rgrad(x - r * 0.4, base - r * 1.2, r * 1.6, '#ffffff', darken(col, 0.3)), bv=r * 0.3, gl=0.7, sh=0.35, ol=0.55)
        top = (x, base - r * 1.5)
        if open_:
            D(cv, rect(x - r * 0.16, base - r * 1.52, x + r * 0.16, base - r * 0.6), '#14141a', depth=-1)
    if beam is not None:
        glowline(cv, [top, beam], mw(0.008, 0.003), '#ffb040', core='#fff0c0', strength=0.7, core_a=0.5)


@wonder('information', 'space', people='none', stars=0)
def hz_maunakea_observatories(cv):
    """Maunakea, 4,207 m, Hawaii: thirteen observatories on the red cinder summit above the cloud deck; laser guide
    stars of the adaptive optics; the summit is sacred in Native Hawaiian tradition."""
    cv.fill(vgrad('#141a3e', '#e88a5a', 0.0, 0.58))
    cv.over('#2a2a5a', vfade(0.30) * 0.6)
    K.stars(cv, 25 if ICON else 90, region=lambda x, y: y < 0.30)
    # the sea of clouds below the summit, lit by the set sun
    cl = Z()
    for i, x in enumerate(np.linspace(XL, XR, 18 if ICON else 44)):
        cl = union(cl, ell(x, 0.60 + 0.02 * math.sin(i * 1.7), 0.07, 0.035))
    cl = union(cl, band(0.60, 1.02))
    if ICON:
        cl = union(cl, ell(0.0, 0.62, 0.2, 0.06), ell(1.0, 0.60, 0.2, 0.06))
    cv.over(vgrad('#ffd8c8', '#b0a0b8', 0.56, 0.80), cl)
    # the summit ridge with its cinder cones
    prof = [(XL, 0.76), (-0.10, 0.68), (0.06, 0.585), (0.22, 0.53), (0.40, 0.52), (0.58, 0.51), (0.76, 0.53), (0.94, 0.58), (1.10, 0.66), (XR, 0.74)]
    if ICON:
        prof = [(0.0, 0.76), (0.14, 0.66), (0.32, 0.58), (0.56, 0.56), (0.78, 0.60), (0.92, 0.68), (1.0, 0.74)]
    ridge(cv, prof, '#a8583a', '#5a2a1e', y_bottom=1.05, bv=0.0)
    rng = cv.rng
    for _ in range(40 if ICON else 120):
        x, y = randx(rng), 0.62 + 0.38 * rng.random()
        cv.over('#4a2014', ell(x, y, 0.006 + 0.01 * rng.random(), 0.003 + 0.004 * rng.random()) * 0.5)
    if ICON:
        obs_dome(cv, 0.30, 0.61, 0.11, col='#f2f2f0')
        obs_dome(cv, 0.54, 0.58, 0.12, col='#f2f2f0')
        obs_dome(cv, 0.78, 0.62, 0.08, col='#c8ccd4', kind='drum')
        return
    domes = [(0.06, 0.59, 0.045, 'dome', '#c8ccd4'),
             (0.18, 0.545, 0.055, 'drum', '#c8ccd4'), (0.30, 0.535, 0.065, 'dome', '#f2f2f0'), (0.44, 0.527, 0.065, 'dome', '#f2f2f0'),
             (0.58, 0.52, 0.06, 'dome', '#c8ccd4'), (0.70, 0.53, 0.05, 'drum', '#d8dce2'), (0.82, 0.545, 0.045, 'dome', '#f2f2f0'),
             (0.94, 0.585, 0.045, 'dome', '#e8e8e8')]
    for (x, b, r, k, c) in domes:
        op = x in (0.30, 0.44)
        obs_dome(cv, x, b, r, col=c, kind=k, open_=op, beam=((x - 0.10, 0.02) if x < 0.4 else (x + 0.06, 0.0)) if op else None)
    # foreground cinder cone with a small stone shrine (ahu)
    S(cv, blob([(XL, 1.02), (XL, 0.84), (-0.10, 0.78), (0.04, 0.76), (0.16, 0.80), (0.30, 1.02)]), vgrad('#9a4a30', '#3a1a10', 0.76, 1.0), bv=0.02, gl=0.1, sh=0.3, ol=0.4)
    for i, (dx, dy, w) in enumerate(((0, 0, 0.05), (0.004, -0.022, 0.04), (-0.002, -0.040, 0.03), (0.002, -0.054, 0.02))):
        S(cv, ell(0.0 + dx, 0.755 + dy, w / 2, 0.012), '#6a6058' if i % 2 else '#7a7068', bv=0.004, gl=0.2, sh=0.3, ol=0.5)


# ===================================================================================== 12 Live Aid
def stage(cv, cx, base, w, h, back='#c8282a', lights=True):
    """an open-air concert stage: a black truss roof on towers, a lit backdrop, speaker stacks at the sides"""
    S(cv, rect(cx - w / 2, base - h * 0.25, cx + w / 2, base), '#2a2a30', bv=0.006, sh=0.3)
    bm = rect(cx - w * 0.42, base - h * 0.92, cx + w * 0.42, base - h * 0.25)
    cv.over(vgrad(lighten(back, 0.2), darken(back, 0.3), base - h, base - h * 0.25), bm)
    cv.glow(bm, back, 0.05, 0.4)
    for x in (cx - w * 0.47, cx + w * 0.47):
        S(cv, rect(x - w * 0.04, base - h * 1.05, x + w * 0.04, base - h * 0.25), '#1a1a1e', bv=0.004, sh=0.3)
        S(cv, rect(x - w * 0.07, base - h * 0.75, x + w * 0.07, base - h * 0.25), '#22222a', bv=0.006, gl=0.3, sh=0.3)
        for y in np.linspace(base - h * 0.68, base - h * 0.32, 3):
            D(cv, ell(x, y, w * 0.035), '#0a0a0c', depth=-1)
    roof = poly([(cx - w * 0.55, base - h * 1.0), (cx + w * 0.55, base - h * 1.0), (cx + w * 0.50, base - h * 1.14), (cx - w * 0.50, base - h * 1.14)])
    S(cv, roof, '#2a2a30', bv=0.006, gl=0.2, sh=0.4)
    cv.over('#6a6a74', lines([((x, base - h * 1.0), (x + w * 0.05, base - h * 1.14)) for x in np.linspace(cx - w * 0.5, cx + w * 0.45, 12)], mw(0.006, 0.002)) * roof * 0.7)
    if lights:
        for x in np.linspace(cx - w * 0.38, cx + w * 0.38, 6):
            cv.add('#fff0c0', poly([(x - 0.006, base - h * 0.99), (x + 0.006, base - h * 0.99), (x + w * 0.10, base - h * 0.25), (x - w * 0.10, base - h * 0.25)]) * 0.10)
            glowdot(cv, x, base - h * 0.98, mw(0.010, 0.004), '#fff6d0')
    for x in np.linspace(cx - w * 0.2, cx + w * 0.2, 3):
        figure(cv, x, base - h * 0.25, h * 0.30, d=1, pose='both' if x > cx else 'stand', coat='#f4f4f0' if x == cx else '#1a1a1e', legs='#2a3a6a', hat='hair')


def fans(cv, x0, x1, y, s, n=None):
    cols = ['#d83a3a', '#f4f4f0', '#2a5ab0', '#f0c030', '#3a3a40', '#4aa04a', '#e870a0']
    busts(cv, list(np.linspace(x0, x1, n or int((x1 - x0) / (s * 0.55)))), y, s, cols, hats=('hair', 'hair', 'cap'))


@wonder('information', 'city', tod='day', horizon=0.62, people='none', clouds=0.3)
def hz_live_aid(cv):
    """13 July 1985: Wembley Stadium, London and JFK Stadium, Philadelphia at once, joined by satellite television."""
    if ICON:
        cv.fill(vgrad('#3a6ab8', '#bfe0f5', 0.0, 0.66))
        cv.over('#7a7a80', band(0.66, 1.02))
        stage(cv, 0.42, 0.74, 0.62, 0.48)
        # the uplink dish and its beam to the globe
        thin(cv, line([(0.86, 0.74), (0.86, 0.56)], 0.02), '#8a9098')
        dish_(cv, 0.86, 0.50, 0.09, ang=-40)
        glowline(cv, bez((0.88, 0.45), (0.92, 0.32), (0.84, 0.22), 12), 0.012, '#9ae0ff', strength=0.7)
        K.planet(cv, 0.80, 0.16, 0.07, 'earth')
        fans(cv, 0.06, 0.94, 0.95, 0.16)
        return
    # two skies: London daylight on the left, the evening in Philadelphia on the right
    split = np.clip((XN - 0.50) / 0.04 + 0.5, 0, 1)
    cv.over('#1e2250', split * np.clip(1 - YN / 0.62, 0, 1) * 0.75)
    cv.over('#e87a5a', split * np.clip((YN - 0.30) / 0.32, 0, 1) * band(0, 0.62) * 0.5)
    # Wembley's twin towers behind the left stage; the open bowl of JFK Stadium on the right
    for x in (-0.10, 0.10):
        S(cv, rect(x - 0.035, 0.34, x + 0.035, 0.62), hgrad('#ffffff', '#b8b4aa', x - 0.035, x + 0.035), bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(x, 0.34, 0.035, 0.05) * band(-9, 0.34), '#f2f0ea', bv=0.01, gl=0.4, sh=0.2)
        thin(cv, line([(x, 0.29), (x, 0.24)], 0.003), '#6a6a6a', sh=0)
        D(cv, rect(x - 0.012, 0.40, x + 0.012, 0.47), '#3a3a40', depth=-1)
    S(cv, rect(-0.25, 0.52, 0.48, 0.64), '#d8d4ca', bv=0.008, sh=0.3)
    S(cv, poly([(0.54, 0.64), (0.58, 0.50), (1.30, 0.47), (1.30, 0.64)]), vgrad('#4a4256', '#2a2434', 0.47, 0.64), bv=0.008, sh=0.3)
    # a plain lighting rig over the right-hand stage: two towers and a truss of lamps, beams falling
    for x in (0.62, 1.16):
        thin(cv, line([(x, 0.64), (x, 0.28)], 0.010), '#2a2a30', sh=0.2)
    thin(cv, lines([((0.60, 0.28), (1.18, 0.28)), ((0.60, 0.31), (1.18, 0.31))], 0.006), '#2a2a30', sh=0.2)
    thin(cv, lines([((x, 0.28), (x + 0.03, 0.31)) for x in np.arange(0.60, 1.17, 0.03)], 0.0025), '#2a2a30', sh=0)
    for x in np.linspace(0.68, 1.10, 5):
        cv.add('#fff0c0', poly([(x - 0.006, 0.32), (x + 0.006, 0.32), (x + 0.06, 0.70), (x - 0.06, 0.70)]) * 0.08)
        glowdot(cv, x, 0.322, 0.012, '#fff4d0')
    cv.over('#5a5a60', band(0.64, 1.02))
    stage(cv, 0.12, 0.78, 0.46, 0.34, back='#c8282a', lights=False)
    stage(cv, 0.88, 0.78, 0.46, 0.34, back='#2a5ac8')
    thin(cv, line([(0.50, 0.0), (0.50, 1.0)], 0.004), '#f4f4f0', sh=0, ol=0)
    # the satellite link: beams arc from both stadiums through a satellite to a globe of glowing screens
    gx, gy, gr = 0.50, 0.20, 0.13
    for (sx, c) in ((0.30, '#ffd070'), (0.70, '#9ae0ff')):
        glowline(cv, bez((sx, 0.50), ((sx + gx) / 2, 0.36), (gx + (sx - gx) * 0.6, gy + 0.10), 16), 0.006, c, strength=0.6)
    K.planet(cv, gx, gy, gr, 'earth')
    rng = cv.rng
    for _ in range(18):
        a, d = rng.random() * 6.28, rng.random() ** 0.5 * gr * 0.85
        x, y = gx + d * math.cos(a), gy + d * math.sin(a)
        cv.glow(rect(x - 0.008, y - 0.006, x + 0.008, y + 0.006), '#bff0ff', 0.012, 0.6)
        cv.over('#e8faff', rect(x - 0.006, y - 0.004, x + 0.006, y + 0.004))
    fans(cv, -0.24, 0.48, 0.96, 0.13)
    fans(cv, 0.52, 1.24, 0.96, 0.13)


# ===================================================================================== 13 SESAME
@wonder('information', 'desert', tod='day', horizon=0.40, ground='#c8a878', people='none', clouds=0.2)
def hz_sesame_synchrotron(cv):
    """Allan, Jordan (inaugurated 16 May 2017): a synchrotron light source shared by its founding members, the ring
    hall on a dry hillside, powered by its own solar plant."""
    if ICON:
        # inside the ring hall: the storage ring curving away round the hall, magnets along it, one beamline
        cv.fill(vgrad('#ece8e0', '#c0b8ac', 0.0, 0.52))
        for x in np.arange(0.30, 1.0, 0.18):
            cv.over(vgrad('#9ac0e0', '#d8e8f2', 0.06, 0.18), rect(x, 0.08, x + 0.12, 0.18))
        cv.over(vgrad('#a8a49a', '#6a665e', 0.52, 1.0), band(0.52, 1.02))
        cv.over('#8a8478', lines([((0.5 + (x - 0.5) * 0.3, 0.52), (x, 1.02)) for x in np.linspace(-1.0, 2.0, 13)], 0.003) * band(0.52, 1.02) * 0.4)
        ecx, ecy, erx, ery = 1.20, 1.18, 1.10, 0.66
        ts = np.linspace(math.pi * 1.06, math.pi * 1.50, 60)
        pts = [(ecx + erx * math.cos(t), ecy + ery * math.sin(t)) for t in ts]
        def sc(y):
            return 0.35 + 0.65 * np.clip((y - 0.50) / 0.48, 0, 1)
        # beamline: a straight pipe leaving the ring tangentially toward a hutch on the right
        t0 = math.pi * 1.30
        bx, by = ecx + erx * math.cos(t0), ecy + ery * math.sin(t0)
        thin(cv, line([(bx, by), (0.92, 0.80)], 0.016), '#c8ccd2', sh=0.3, ol=0.5)
        for f in (0.35, 0.65):
            S(cv, ell(bx + (0.92 - bx) * f, by + (0.80 - by) * f, 0.018, 0.018), '#e8a030', bv=0.004, gl=0.5, sh=0.2)
        S(cv, rect(0.82, 0.66, 0.99, 0.86), vgrad('#f2eee0', '#c8c2b0', 0.66, 0.86), bv=0.008, gl=0.3, sh=0.4, ol=0.55)
        D(cv, rect(0.86, 0.70, 0.95, 0.80), '#3a4a5a', depth=-1)
        cv.glow(rect(0.87, 0.71, 0.94, 0.79), '#9ad8ff', 0.02, 0.4)
        # the vacuum pipe, then the magnets on it - far ones first
        for a_, b_ in zip(pts[:-1], pts[1:]):
            thin(cv, line([a_, b_], 0.008 + 0.022 * float(sc(a_[1]))), '#b8bcc4', sh=0.3, ol=0.5)
        for i, t in enumerate(np.linspace(math.pi * 1.49, math.pi * 1.10, 9)):
            x, y = ecx + erx * math.cos(t), ecy + ery * math.sin(t)
            k = sc(y)
            col = '#2a5ab8' if i % 3 else '#d8402a'
            w_, h_ = 0.085 * k, 0.10 * k
            S(cv, rect(x - w_, y - h_, x + w_, y + h_ * 0.5), vgrad(lighten(col, 0.2), darken(col, 0.3), y - h_, y + h_ * 0.5), bv=0.008 * k, gl=0.5, sh=0.4, ol=0.55)
            S(cv, rect(x - w_ * 0.7, y + h_ * 0.5, x + w_ * 0.7, y + h_ * 1.1), '#8a8e96', bv=0.004, sh=0.3)
            cv.over('#c8a040', rect(x - w_, y - h_ * 0.15, x + w_, y + h_ * 0.05) * 0.8)
        return
    # inside the ring hall: high windows on the hillside and its solar field
    cv.fill(vgrad('#e8e4dc', '#b8b0a4', 0.0, 0.62))
    for x in np.arange(XMIN + 0.04, XMAX, 0.16):
        wm = rect(x, 0.06, x + 0.12, 0.22)
        cv.over(vgrad('#9ac0e0', '#d8e8f2', 0.06, 0.16), wm)
        cv.over('#c8a070', wm * band(0.16, 0.30))
        for k in range(3):
            cv.over('#2a3a7a', rect(x + 0.01 + k * 0.04, 0.185, x + 0.04 + k * 0.04, 0.20) * 0.9)
        thin(cv, line([(x + 0.06, 0.06), (x + 0.06, 0.22)], 0.004), '#8a8478', sh=0)
    cv.over(vgrad('#a8a49a', '#6a665e', 0.60, 1.0), band(0.60, 1.02))
    # the storage ring: a grey vacuum pipe carried round the hall on magnets
    cx, cy, rx, ry = 0.40, 0.70, 1.05, 0.22
    ringm = ring(cx, cy, rx, ry, 0.018) * band(0.40, 1.1)
    S(cv, ringm, '#9aa0a8', bv=0.006, gl=0.5, sh=0.3)
    for i, t in enumerate(np.linspace(math.pi * 1.04, math.pi * 1.96, 16)):
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        if XMIN - 0.05 < x < XMAX + 0.05 and y < 0.62:
            sc = 0.6 + 0.6 * (y - 0.48) / 0.14
            col = '#2a5ab8' if i % 3 else '#c83a2a'
            S(cv, rect(x - 0.025 * sc, y - 0.035 * sc, x + 0.025 * sc, y + 0.025 * sc), col, bv=0.006, gl=0.5, sh=0.35)
    for i, t in enumerate(np.linspace(math.pi * 0.10, math.pi * 0.85, 7)):
        x, y = cx + rx * math.cos(t), cy + ry * math.sin(t)
        if XMIN - 0.1 < x < XMAX + 0.1:
            col = '#2a5ab8' if i % 3 else '#c83a2a'
            S(cv, rect(x - 0.05, y - 0.08, x + 0.05, y + 0.03), col, bv=0.01, gl=0.5, sh=0.35)
    # beamlines to the experiment huts on the right
    for (x0, y0, x1, y1) in ((0.86, 0.50, 1.20, 0.56), (0.70, 0.49, 1.00, 0.60)):
        thin(cv, line([(x0, y0), (x1, y1)], 0.008), '#c8ccd2', sh=0.25)
        S(cv, rect(x1 - 0.05, y1 - 0.08, x1 + 0.08, y1 + 0.03), '#e8e4d0', bv=0.006, gl=0.3, sh=0.35)
        D(cv, rect(x1 - 0.02, y1 - 0.05, x1 + 0.02, y1 + 0.03), '#4a5a6a', depth=-1)
    # the shared table: scientists round a sample
    table(cv, 0.16, 0.54, 0.84, 0.08, top='#e8e8e4')
    S(cv, rect(0.33, 0.80, 0.37, 0.82), '#f2c040', bv=0.003, gl=0.7, sh=0.2)
    for (x, d_, c, h, sk) in ((0.14, 1, '#f4f4f0', 'hair', 2), (0.25, 1, '#2a4a7a', 'bun', 0), (0.45, -1, '#f4f4f0', 'hair', 4), (0.56, -1, '#6a4a3a', 'hair', 1)):
        figure(cv, x, 0.97, 0.32, d=d_, pose='hold', coat=c, legs='#3a3a44', skin=SKINS[sk], hat=h)


def table(cv, x0, x1, y, h, top='#7a5030'):
    for x in (x0 + 0.03, x1 - 0.03):
        S(cv, rect(x - 0.01, y, x + 0.01, y + h), darken(top, 0.4), bv=0.004, sh=0.25)
    S(cv, rect(x0, y - 0.02, x1, y + 0.01), top, bv=0.006, gl=0.3, sh=0.35)


# ===================================================================================== 14 Argo
def argo(cv, x, top, L, tilt=0.0, col='#f0c020', sub=False):
    """an Argo profiling float: a slim pressure tube, a damper disc, the sensor head and its antenna"""
    w = L * 0.09
    ang = tilt
    m = rot(union(rrect(x - w, top, x + w, top + L, w * 0.9), rect(x - w * 0.6, top + L * 0.95, x + w * 0.6, top + L * 1.05)), ang, x, top + L / 2)
    S(cv, m, hgrad(lighten(col, 0.3), darken(col, 0.3), x - w, x + w), bv=w * 0.6, gl=0.6, sh=0.3 if not sub else 0.1, ol=0.55)
    S(cv, rot(ell(x, top + L * 0.32, w * 2.2, w * 0.4), ang, x, top + L / 2), '#2a2a30', bv=w * 0.2, gl=0.5, sh=0.2)
    S(cv, rot(rect(x - w * 0.5, top - L * 0.06, x + w * 0.5, top + L * 0.02), ang, x, top + L / 2), '#3a3a40', bv=w * 0.2, sh=0.1)
    tipx, tipy = tp([(0.0, -0.5)], x, top + L / 2, L, ang)[0]
    thin(cv, line([(tipx, tipy), (tipx + (tipx - x) * 0.4, tipy - L * 0.32)], mw(0.008, 0.003)), '#1a1a1e', sh=0)


@wonder('information', 'sea', tod='day', horizon=0.40, water='#1a5a8a', people='none', clouds=0.4)
def hz_argo_float_array(cv):
    """Argo (2000 - ): some four thousand robot floats drift at 1,000 m, dive to 2,000 m, rise every ten days
    measuring temperature and salt, and send their profile by satellite from the surface."""
    if ICON:
        cv.over(vgrad('#2a7ab0', '#0a2a50', 0.48, 1.0), band(0.48, 1.02))
        argo(cv, 0.52, 0.30, 0.56)
        cv.over('#2a6a9a', band(0.48, 1.02) * 0.35)
        cv.add('#ffffff', ring(0.52, 0.48, 0.10, 0.02, 0.006) * 0.8)
        cv.add('#9ad0f0', band(0.47, 0.49) * 0.4)
        K.satellite(cv, 0.80, 0.16, 0.22, ang=-20)
        for k in range(4):
            cv.add('#bff0ff', arc(0.56, 0.20, 0.05 + 0.04 * k, 0.05 + 0.04 * k, 300, 345, 0.008) * 0.6)
        return
    # cross-section: sky and surface above, the water column fading to deep blue
    surf = 0.26
    cv.over(vgrad('#2a8ac0', '#020c22', surf, 1.0), band(surf, 1.02))
    cv.add('#9ad8f8', band(surf - 0.004, surf + 0.006) * 0.6)
    for i in range(6):
        x = XMIN + 0.2 + 0.28 * i
        cv.add('#bff0ff', blur(poly([(x - 0.02, surf), (x + 0.03, surf), (x + 0.14, 0.9), (x + 0.04, 0.9)]), 0.03) * 0.08)
    K.satellite(cv, 0.92, 0.10, 0.18, ang=-15)
    for k in range(5):
        cv.add('#bff0ff', line([(0.70 + 0.04 * k, surf - 0.02 - 0.035 * k), (0.72 + 0.04 * k, surf - 0.03 - 0.035 * k)], 0.004) * 0.8)
    # the research ship lowering a float on its crane
    ship(cv, 0.02, surf + 0.01, 0.30, kind='supply', d=1, hull='#e8e8ea', trim='#c83a2a', upper='#f4f4f0', funnel='#2a4a8a')
    thin(cv, line([(0.14, surf - 0.12), (0.22, surf - 0.16), (0.22, surf - 0.06)], 0.005), '#d8a030', sh=0.1)
    argo(cv, 0.22, surf - 0.06, 0.07)
    # floats at many depths: at the surface sending, drifting, sinking, rising
    argo(cv, 0.66, surf - 0.06, 0.13)
    argo(cv, 0.40, 0.46, 0.12, tilt=4, sub=True)
    argo(cv, 0.98, 0.58, 0.11, tilt=-3, sub=True)
    argo(cv, -0.12, 0.70, 0.10, sub=True)
    argo(cv, 1.16, 0.40, 0.10, sub=True)
    for (x, y, up) in ((0.40, 0.44, True), (0.98, 0.56, False), (-0.12, 0.68, True)):
        for k in range(3):
            yy = y - 0.03 - 0.03 * k if up else y + 0.16 + 0.03 * k
            cv.add('#bff0ff', ring(x + 0.01 * k, yy, 0.006, 0.006, 0.002) * 0.6)
    cv.over('#000814', np.clip((YN - 0.55) / 0.45, 0, 1) * 0.25)
    for (cx, cy, n, c) in ((0.20, 0.60, 14, '#a8c8d8'), (1.10, 0.76, 10, '#8ab0c8'), (0.62, 0.86, 8, '#6a90a8')):
        rng = cv.rng
        for _ in range(n):
            fish(cv, cx + (rng.random() - 0.5) * 0.18, cy + (rng.random() - 0.5) * 0.08, 0.025, col=c, d=1)


# ===================================================================================== 15 Guggenheim Bilbao
def ti_sail(cv, x0, base, w, h, lean=1, col='#c8ccd4', seed=0):
    """one billowing titanium form: a flat foot, a swelling flank, a curling crest that overhangs to a point"""
    d = lean
    xa, xb = (x0, x0 + w) if d > 0 else (x0 + w, x0)
    left = bez((xa, base), (xa - d * w * 0.25, base - h * 0.55), (xa + d * w * 0.08, base - h), 12)
    crest = bez((xa + d * w * 0.08, base - h), (xa + d * w * 0.55, base - h * 1.12), (xb + d * w * 0.18, base - h * 0.78), 12)
    right = bez((xb + d * w * 0.18, base - h * 0.78), (xb - d * w * 0.05, base - h * 0.55), (xb, base), 12)
    m = poly(left + crest[1:] + right[1:])
    S(cv, m, hgrad('#f6f8fa', darken(col, 0.38), min(xa, xb), max(xa, xb)) if d > 0 else hgrad(darken(col, 0.38), '#f6f8fa', min(xa, xb), max(xa, xb)),
      bv=0.012, gl=0.9, sh=0.35, ol=0.6)
    segs = []
    for k in range(1, 7):
        f = k / 7
        segs.append(bez((xa - d * w * 0.05 * math.sin(f * 3), base - h * f), ((xa + xb) / 2, base - h * f - h * 0.10 * f), (xb + d * w * 0.1 * f, base - h * f * 0.8), 10))
    for sg in segs:
        cv.over(darken(col, 0.3), line(sg, mw(0.004, 0.0015)) * m * 0.35)
    cv.add('#ffffff', line(crest[2:9], mw(0.008, 0.003)) * 0.55)
    return m


def guggenheim(cv, cx, base, s):
    """Gehry's museum (1997): limestone blocks and glass under a cluster of curving titanium forms"""
    P = lambda u, v: (cx + u * s, base + v * s)
    S(cv, rect(*P(-0.50, -0.26), *P(-0.24, 0.0)), '#d8c8a0', bv=0.01, gl=0.2, sh=0.35, ol=0.55)
    cv.over('#a89870', lines([(P(-0.50, -v), P(-0.24, -v)) for v in (0.08, 0.16)], mw(0.004, 0.0015)) * 0.6)
    ti_sail(cv, P(-0.44, 0)[0], base - s * 0.20, s * 0.30, s * 0.42, lean=1, seed=1)
    S(cv, rect(*P(-0.16, -0.62), *P(0.06, 0.0)), vgrad('#9ac0d8', '#4a6a8a', base - s * 0.6, base), bv=0.006, gl=0.8, sh=0.3, ol=0.55)
    cv.over('#2a3a4a', lines([(P(u, -0.62), P(u, 0.0)) for u in np.arange(-0.14, 0.06, 0.04)], mw(0.004, 0.0015)) * 0.6)
    ti_sail(cv, P(-0.06, 0)[0], base - s * 0.30, s * 0.30, s * 0.55, lean=-1, seed=2)
    ti_sail(cv, P(0.04, 0)[0], base - s * 0.22, s * 0.34, s * 0.44, lean=1, seed=3)
    ti_sail(cv, P(-0.30, 0)[0], base, s * 0.34, s * 0.30, lean=-1, seed=4)
    ti_sail(cv, P(0.22, 0)[0], base, s * 0.40, s * 0.32, lean=1, seed=5)


@wonder('information', 'river', tod='day', horizon=0.56, ground='#6a8a4a', people='none', clouds=0.4)
def hz_guggenheim_bilbao(cv):
    """Guggenheim Museum Bilbao (1997) on the Nervion: curving titanium, limestone and glass beside the river."""
    if not ICON:
        ridge(cv, [(XL, 0.50), (0.0, 0.42), (0.3, 0.46), (0.6, 0.40), (0.9, 0.44), (XR, 0.40)], '#5a8a4a', '#4a7a3a', y_bottom=0.60)
        # the old bridge on the right, rust-red steel
        S(cv, rect(0.86, 0.50, XR, 0.53), '#9a3a2a', bv=0.004, gl=0.3, sh=0.3)
        for x in np.arange(0.90, XR, 0.08):
            thin(cv, lines([((x, 0.53), (x + 0.04, 0.50)), ((x + 0.04, 0.50), (x + 0.08, 0.53))], 0.004), '#7a2a1e', sh=0)
            S(cv, rect(x - 0.008, 0.53, x + 0.008, 0.70), '#8a8478', bv=0.003, sh=0.2)
    cv.over(vgrad('#3a6a5a', '#1a3a32', 0.70, 1.0), band(0.70, 1.02))
    water(cv, band(0.70, 1.02), '#3a6a5a', '#1a3a32', 0.70, 1.0, n=14, a=0.3)
    S(cv, rect(XL, 0.68, XR, 0.71), '#c8bca0', bv=0.004, sh=0.3)
    s = 0.82 if ICON else 0.56
    guggenheim(cv, 0.48 if ICON else 0.50, 0.70, s)
    cv.add('#e8eef2', blur(rect(0.2, 0.72, 0.8, 0.86), 0.03) * 0.15)
    if not ICON:
        # the plaza on the left with visitors, a bronze spider sculpture
        S(cv, rect(XL, 0.66, 0.12, 0.70), '#d8cca8', bv=0.004, sh=0.2)
        sx, sy = -0.08, 0.50
        S(cv, ell(sx, sy, 0.03, 0.02), '#3a3028', bv=0.006, gl=0.4, sh=0.2)
        for k in (-1, 1):
            for j, (a, b) in enumerate(((0.05, 0.14), (0.08, 0.16), (0.10, 0.15), (0.12, 0.12))):
                thin(cv, line([(sx, sy), (sx + k * a, sy - 0.06 + j * 0.01), (sx + k * b, 0.67)], 0.004), '#3a3028', sh=0.1)
        for (x, c) in ((-0.20, '#c83a3a'), (-0.15, '#2a5a9a'), (0.04, '#e8c040'), (0.08, '#3a3a40')):
            figure(cv, x, 0.69, 0.08, d=1, pose='walk', coat=c, legs='#2a2a30', hat='hair')


# ===================================================================================== 16 Rubin
def rubin(cv, cx, base, s, slit=True):
    """the Rubin Observatory: a long white service building, and on its tall end the faceted white drum of the
    dome, its slit open on the short, wide telescope"""
    P = lambda u, v: (cx + u * s, base + v * s)
    S(cv, rect(*P(-0.62, -0.22), *P(0.20, 0.0)), hgrad('#f4f4f2', '#a8acb0', cx - s * 0.6, cx + s * 0.2), bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    cv.over('#8a9098', lines([(P(-0.60, -v), P(0.18, -v)) for v in (0.08, 0.15)], mw(0.004, 0.0015)) * 0.6)
    S(cv, rect(*P(-0.06, -0.42), *P(0.46, 0.0)), hgrad('#f4f4f2', '#9a9ea4', cx - s * 0.06, cx + s * 0.46), bv=0.008, gl=0.3, sh=0.35, ol=0.55)
    dm = poly([P(-0.06, -0.42), P(-0.06, -0.70), P(0.04, -0.84), P(0.36, -0.84), P(0.46, -0.70), P(0.46, -0.42)])
    S(cv, dm, hgrad('#ffffff', '#9aa0a8', cx - s * 0.06, cx + s * 0.46), bv=0.012, gl=0.5, sh=0.35, ol=0.6)
    cv.over('#8a9098', lines([(P(u, -0.42), P(u, -0.78)) for u in (0.06, 0.14, 0.26, 0.34)], mw(0.004, 0.0015)) * dm * 0.5)
    if slit:
        sm = poly([P(0.10, -0.86), P(0.30, -0.86), P(0.30, -0.50), P(0.10, -0.50)])
        D(cv, sm, '#0a0c14', depth=-1)
        S(cv, rect(*P(0.12, -0.70), *P(0.28, -0.62)), '#5a6068', bv=0.004, gl=0.5, sh=0.1, ol=0.4)
        S(cv, ell(*P(0.20, -0.71), s * 0.08, s * 0.025), '#9ab0c8', bv=0.004, gl=0.9, sh=0.1, ol=0.4)
        cv.over('#c8ccd4', lines([(P(0.13, -0.70), P(0.20, -0.80)), (P(0.27, -0.70), P(0.20, -0.80))], mw(0.006, 0.002)))


@wonder('information', 'night', tod='night', horizon=0.66, ground='#6a5034', people='none', clouds=0.0)
def hz_rubin_observatory(cv):
    """Vera C. Rubin Observatory, Cerro Pachon, Chile (first light 2025): an 8.4 m wide-field telescope that films
    the whole southern sky every few nights; moving asteroids leave trails between its frames."""
    rng = cv.rng
    cv.fill(vgrad('#04050c', '#18142a', 0.0, 0.66))
    # the Milky Way and a field of stars
    mw_ = blur(rot(band(0.20, 0.34), -22 if ICON else -14, 0.5, 0.27), 0.05)
    cv.add('#7a7aa0', mw_ * noise(rng, 6, 3) * 0.6)
    K.stars(cv, 70 if ICON else 220, region=lambda x, y: y < 0.62)
    # trails of moving asteroids
    for _ in range(4 if ICON else 12):
        x, y = randx(rng) if not ICON else 0.35 + 0.55 * rng.random(), 0.06 + 0.35 * rng.random()
        a = rng.random() * 0.6 - 0.3
        L = 0.04 + 0.05 * rng.random()
        glowline(cv, [(x, y), (x + L, y + L * a)], mw(0.006, 0.002), '#ffb070', strength=0.5, core_a=0.6)
    # the Andean ridge
    ridge(cv, [(XL, 0.70), (0.0, 0.62), (0.28, 0.56), (0.50, 0.52), (0.70, 0.55), (1.0, 0.62), (XR, 0.66)] if not ICON else
          [(0.0, 0.66), (0.30, 0.58), (0.52, 0.55), (0.76, 0.58), (1.0, 0.64)], '#8a6a44', '#3a2a1a', y_bottom=1.05)
    if not ICON:
        road = [(-0.15, 1.02), (0.05, 0.90), (0.40, 0.86), (0.20, 0.78), (0.10, 0.70), (0.34, 0.62), (0.40, 0.57)]
        thin(cv, curve(road, 0.012), '#b8a890', sh=0.1, ol=0.3)
    rubin(cv, 0.50 if ICON else 0.55, 0.57 if ICON else 0.55, 0.62 if ICON else 0.42)


# ===================================================================================== 17 IceCube
@wonder('information', 'snow', tod='day', horizon=0.30, people='none', clouds=0.0, sun=(0.84, 0.24, 0.03, '#fff4e0'))
def hz_icecube(cv):
    """IceCube, South Pole (completed 2010): 5,160 light sensors on 86 cables frozen 1,450-2,450 m deep in clear
    ice; a muon's cone of Cherenkov light crosses the lattice.  The IceCube Lab on stilts at the surface."""
    surf = 0.36 if ICON else 0.34
    cv.fill(vgrad('#6a9ad0', '#e4eef6', 0.0, surf))
    sx = 0.84 if ICON else 1.05
    cv.add('#fff4e0', np.clip(1 - np.hypot(XN - sx, YN - 0.22) / 0.18, 0, 1) ** 2 * 0.6)
    cv.over('#fffbf0', ell(sx, 0.22, 0.025))
    cv.over('#eef4f8', band(surf - 0.02, 1.02))
    deep = band(surf + 0.05, 1.02)
    cv.over(vgrad('#3a8ac8', '#04143a', surf + 0.05, 1.0), deep)
    cv.over(vgrad('#e8f4fa', '#6aa8d8', surf, surf + 0.06), band(surf - 0.005, surf + 0.06))
    rng = cv.rng
    # the lattice of strings: further strings smaller and dimmer
    cols = np.linspace(0.12, 0.88, 6) if ICON else np.linspace(XMIN + 0.05, XMAX - 0.05, 18)
    for row, (sc, a) in enumerate(((0.6, 0.45), (1.0, 1.0))):
        for i, x in enumerate(cols):
            xx = x + (0.06 if row == 0 else 0.0)
            top = surf + 0.10 + (0.03 if row == 0 else 0.0)
            cv.over('#c8d8e8', line([(xx, surf + 0.06), (xx, 0.98)], mw(0.006, 0.0015)) * 0.35 * a)
            for y in np.arange(top, 0.97, 0.10 if ICON else 0.07):
                r = mw(0.018, 0.008) * sc
                cv.glow(ell(xx, y, r), '#ffc040', r * 2.0, 0.6 * a)
                cv.over('#ffe8a0', ell(xx, y, r) * a)
    # the cone of light from a passing muon
    cone = poly([(0.15, 0.48), (0.95, 0.70), (0.90, 0.98), (0.15, 0.52)]) if ICON else poly([(-0.20, 0.50), (1.10, 0.66), (1.05, 1.02), (-0.20, 0.53)])
    cv.add('#7ad8ff', blur(cone, 0.03) * 0.25)
    glowline(cv, [(0.10, 0.50), (0.95, 0.70)] if ICON else [(-0.25, 0.51), (1.25, 0.70)], mw(0.008, 0.003), '#9ae8ff', strength=0.6, core_a=0.5)
    # the IceCube Lab on its stilts
    lx, lw = (0.50, 0.30) if ICON else (0.48, 0.20)
    lb = surf - 0.01
    for x in np.linspace(lx - lw * 0.42, lx + lw * 0.42, 4):
        S(cv, rect(x - 0.008, lb - 0.07, x + 0.008, lb), '#5a5e66', bv=0.003, sh=0.2)
    S(cv, rect(lx - lw / 2, lb - 0.16, lx + lw / 2, lb - 0.07), hgrad('#c8ccd2', '#7a8088', lx - lw / 2, lx + lw / 2), bv=0.006, gl=0.4, sh=0.35, ol=0.55)
    for x in (lx - lw * 0.36, lx + lw * 0.36):
        S(cv, rect(x - lw * 0.10, lb - 0.24, x + lw * 0.10, lb - 0.15), '#9aa0a8', bv=0.004, gl=0.4, sh=0.3)
    D(cv, rect(lx - lw * 0.30, lb - 0.13, lx + lw * 0.30, lb - 0.10), '#3a4a6a')
    if not ICON:
        for x in (0.10, 0.88, 1.10):
            S(cv, poly([(x - 0.02, surf - 0.01), (x + 0.02, surf - 0.01), (x + 0.01, surf - 0.03), (x - 0.01, surf - 0.03)]), '#c83a2a', bv=0.003, sh=0.2)


# ===================================================================================== 18 Rosetta
def comet67p(cv, cx, cy, s, ang=-20):
    """the two-lobed nucleus of 67P: a big body lobe and a smaller head on a neck, charcoal dark"""
    big = blob(tp([(-0.50, 0.05), (-0.40, -0.18), (-0.10, -0.22), (0.10, -0.12), (0.30, -0.10), (0.42, 0.04), (0.30, 0.22), (-0.10, 0.26), (-0.42, 0.22)], cx, cy, s, ang))
    head = blob(tp([(0.08, -0.16), (0.10, -0.40), (0.30, -0.50), (0.48, -0.40), (0.44, -0.20), (0.26, -0.12)], cx, cy, s, ang))
    neck = blob(tp([(0.0, -0.10), (0.12, -0.22), (0.30, -0.24), (0.34, -0.10), (0.20, -0.04)], cx, cy, s, ang))
    m = union(big, head, neck)
    S(cv, m, rgrad(cx - s * 0.1, cy - s * 0.35, s * 0.9, '#a8a298', '#18181a'), bv=s * 0.06, gl=0.2, sh=0.3, ol=0.6)
    tex(cv, m, 0.45, 30)
    return m


def jets(cv, pts, col='#e8e0d0', a=0.5):
    for (x, y, dx, dy, w) in pts:
        cv.add(col, blur(poly([(x, y), (x + dx - w, y + dy), (x + dx + w, y + dy)]), w * 0.4) * a)


def rosetta(cv, x, y, s, ang=-25):
    """Rosetta: a gold-foiled box, two 14 m solar wings, a large dish on one face"""
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    panel(cv, (x - dx * s * 0.12, y - dy * s * 0.12), (x - dx * s * 0.95, y - dy * s * 0.95), s * 0.16, cells=5)
    panel(cv, (x + dx * s * 0.12, y + dy * s * 0.12), (x + dx * s * 0.95, y + dy * s * 0.95), s * 0.16, cells=5)
    gold_box(cv, x, y, s * 0.20, s * 0.18, ang=ang)
    dish_(cv, x + dy * s * 0.18, y - dx * s * 0.18 + s * 0.02, s * 0.12, ang=-60, col='#f2f2f0')


@wonder('information', 'space', people='none', stars=60)
def hz_rosetta_comet_mission(cv):
    """Rosetta (ESA; launched 2 March 2004; first comet orbiter, 6 August 2014) and its lander Philae at comet
    67P/Churyumov-Gerasimenko, a two-lobed body 4 km long jetting gas and dust toward the Sun."""
    if not ICON:
        sun(cv, 1.30, 0.12, 0.04)
    else:
        cv.add('#ffd890', np.clip(1 - np.hypot(XN - 1.0, YN - 0.0) / 0.45, 0, 1) ** 2 * 0.5)
    cx, cy, s = (0.38, 0.66, 0.62) if ICON else (0.36, 0.66, 0.66)
    jets(cv, [(cx + s * 0.20, cy - s * 0.30, s * 0.30, -s * 0.30, s * 0.10), (cx + s * 0.05, cy - s * 0.14, s * 0.32, -s * 0.10, s * 0.10),
              (cx - s * 0.20, cy - s * 0.12, s * 0.10, -s * 0.40, s * 0.08)], a=0.35)
    m = comet67p(cv, cx, cy, s)
    if not ICON:
        # Philae: a small box on three legs, tilted in the shadow of a cliff
        px, py = cx - s * 0.10, cy + s * 0.02
        cv.mul(ell(px - 0.02, py, 0.06, 0.03) * m * 0.5)
        S(cv, rot(rect(px - 0.012, py - 0.022, px + 0.012, py - 0.002), 15, px, py), '#c8ccd2', bv=0.003, gl=0.5, sh=0.2)
        thin(cv, lines([((px, py - 0.005), (px - 0.02, py + 0.01)), ((px, py - 0.005), (px + 0.02, py + 0.006)), ((px, py - 0.005), (px + 0.004, py + 0.016))], 0.0025), '#9aa0a8', sh=0)
        cv.add('#e8e0d0', blur(ell(0.95, 0.30, 0.35, 0.18), 0.05) * 0.12)
    rosetta(cv, 0.72 if ICON else 0.86, 0.32 if ICON else 0.30, 0.42 if ICON else 0.34, ang=-25)


# ===================================================================================== 19 Hayabusa
def parachute(cv, x, y, r, load=None):
    m = ell(x, y, r, r * 0.55) * band(-9, y)
    S(cv, m, rgrad(x - r * 0.3, y - r * 0.4, r * 1.5, '#ffffff', '#b8bcc4'), bv=r * 0.2, gl=0.4, sh=0.3, ol=0.5)
    cv.over('#9aa0a8', lines([((x + r * k, y), (x + r * k * 0.5, y - r * 0.5)) for k in (-0.6, -0.2, 0.2, 0.6)], mw(0.006, 0.002)) * m * 0.6)
    ly = y + r * 0.9
    thin(cv, lines([((x + r * k, y), (x, ly)) for k in (-0.95, -0.4, 0.4, 0.95)], mw(0.004, 0.0015)), '#d8dce2', sh=0, ol=0.2)
    S(cv, ell(x, ly + r * 0.06, r * 0.14, r * 0.10), rgrad(x - 0.01, ly, r * 0.2, '#ffe0b0', '#8a5a3a'), bv=r * 0.05, gl=0.5, sh=0.2)
    cv.glow(ell(x, ly + r * 0.06, r * 0.10), '#ffa040', r * 0.3, 0.5)


def hayabusa_craft(cv, x, y, s):
    panel(cv, (x - s * 0.12, y), (x - s * 0.62, y), s * 0.14, cells=4)
    panel(cv, (x + s * 0.12, y), (x + s * 0.62, y), s * 0.14, cells=4)
    gold_box(cv, x, y, s * 0.22, s * 0.20)
    dish_(cv, x - s * 0.02, y - s * 0.16, s * 0.08, ang=-10)
    S(cv, rect(x - s * 0.015, y + s * 0.10, x + s * 0.015, y + s * 0.42), '#c8ccd2', bv=0.003, gl=0.5, sh=0.2)
    S(cv, ell(x, y + s * 0.43, s * 0.03, s * 0.012), '#9aa0a8', bv=0.002, sh=0.1)


@wonder('information', 'space', people='none', stars=60)
def hz_hayabusa_sample_return(cv):
    """Hayabusa (JAXA; 2003-2010): touched down on the rubble-pile asteroid Itokawa in 2005 and returned the first
    asteroid grains; its capsule came down by parachute near Woomera, South Australia, on 13 June 2010."""
    if ICON:
        cv.fill(vgrad('#0a1030', '#4a2a4a', 0.0, 0.78))
        K.stars(cv, 30, region=lambda x, y: y < 0.6)
        glowline(cv, [(0.98, 0.04), (0.62, 0.30)], 0.012, '#ff9a40', strength=0.6, core_a=0.3)
        cv.over(vgrad('#b8502a', '#6a2a14', 0.78, 1.0), band(0.78, 1.02))
        ridge(cv, [(0.0, 0.80), (0.3, 0.77), (0.6, 0.79), (1.0, 0.76)], '#9a4a2a', '#7a3a1e', y_bottom=0.84)
        parachute(cv, 0.50, 0.40, 0.26)
        return
    # left: the asteroid and the spacecraft touching it; right: the desert night and the return
    right = np.clip((XN - (0.64 - (YN - 0.5) * 0.12)) / 0.01, 0, 1)
    rock_blob(cv, 0.18, 0.74, 0.40, 0.18, col='#8a8478', ang=-8, craters=5, lumpy=0.6)
    cv.over('#a8a294', blur(ell(0.20, 0.70, 0.08, 0.05), 0.02) * 0.6)
    hayabusa_craft(cv, 0.20, 0.36, 0.36)
    night = vgrad('#0a1030', '#5a2a3a', 0.0, 0.80)
    cv.over(night, right)
    K.stars(cv, 40, region=lambda x, y: x > 0.7 and y < 0.6)
    cv.over(vgrad('#b8502a', '#5a2410', 0.80, 1.0), band(0.80, 1.02) * right)
    for x in np.arange(0.74, XR, 0.06):
        S(cv, ell(x, 0.80, 0.02, 0.012) * right, '#5a4a2a', bv=0.003, sh=0.1, ol=0.3)
    glowline(cv, [(XR, 0.02), (0.92, 0.28)], 0.010, '#ff9a40', strength=0.8, core_a=0.6)
    for k in range(4):
        glowline(cv, [(XR - 0.02 + 0.02 * k, 0.04 + 0.03 * k), (1.00 + 0.03 * k, 0.24 + 0.02 * k)], 0.004, '#ffb060', strength=0.5, core_a=0.3)
    parachute(cv, 0.90, 0.48, 0.12)
    thin(cv, line([(0.64 - (y - 0.5) * 0.12, y) for y in (0.0, 1.0)], 0.006), '#c8ccd2', sh=0.3)


# ===================================================================================== 20 DART
def didymos(cv, cx, cy, r):
    """a spinning-top asteroid: an equatorial ridge, rubble"""
    pts = [(-1.0, 0.05), (-0.75, -0.35), (-0.3, -0.62), (0.2, -0.60), (0.7, -0.35), (1.0, 0.0), (0.7, 0.38), (0.2, 0.62), (-0.35, 0.60), (-0.8, 0.35)]
    m = blob([(cx + u * r, cy + v * r * 0.92) for u, v in pts])
    S(cv, m, rgrad(cx - r * 0.4, cy - r * 0.5, r * 1.7, '#b8b0a2', '#1a1816'), bv=r * 0.3, gl=0.15, sh=0.3, ol=0.6)
    tex(cv, m, 0.4, 24)
    cv.add('#d8d0c0', line([(cx - r * 0.95, cy + 0.0), (cx - r * 0.3, cy + r * 0.08), (cx + r * 0.5, cy + r * 0.04)], r * 0.05) * m * 0.5)
    return m


def dart_craft(cv, x, y, s, ang=-30, trail=True):
    a = math.radians(ang)
    dx, dy = math.cos(a), -math.sin(a)
    nx, ny = -dy, dx
    if trail:
        cv.add('#7ab8ff', taper([(x - dx * s * 0.2, y - dy * s * 0.2), (x - dx * s * 2.4, y - dy * s * 2.4)], s * 0.10, s * 0.01) * 0.35)
    for k in (-1, 1):
        p0 = (x + nx * k * s * 0.12, y + ny * k * s * 0.12)
        p1 = (x + nx * k * s * 0.95, y + ny * k * s * 0.95)
        panel(cv, p0, p1, s * 0.20, col='#3a4a8a', cells=6)
    gold_box(cv, x, y, s * 0.24, s * 0.20, ang=ang, col='#c8c0a8')
    S(cv, ell(x + dx * s * 0.16, y + dy * s * 0.16, s * 0.05), '#2a2a30', bv=0.003, gl=0.6, sh=0.1)


@wonder('information', 'space', people='none', stars=70)
def hz_dart_planetary_defence_test(cv):
    """DART (NASA and APL): on 26 September 2022 it struck Dimorphos, the 160 m moonlet of the asteroid Didymos,
    and shortened its orbit - the first test of deflecting an asteroid; the Italian cubesat LICIACube watched."""
    if ICON:
        didymos(cv, 0.34, 0.70, 0.26)
        rock_blob(cv, 0.72, 0.62, 0.08, 0.06, col='#9a9284', ang=20, craters=2, lumpy=0.5)
        dart_craft(cv, 0.68, 0.30, 0.30, ang=-60)
        K.planet(cv, 0.88, 0.12, 0.035, 'earth')
        return
    K.planet(cv, 1.18, 0.14, 0.04, 'earth')
    didymos(cv, 0.22, 0.66, 0.34)
    mx, my = 0.74, 0.54
    rock_blob(cv, mx, my, 0.09, 0.07, col='#9a9284', ang=20, craters=3, lumpy=0.5)
    # the impact: a flash and a fan of ejecta streaming away
    rng = cv.rng
    for _ in range(80):
        a = math.radians(-160 + 120 * rng.random())
        L = 0.08 + 0.35 * rng.random() ** 1.5
        x1, y1 = mx + 0.03 + math.cos(a) * L, my - 0.04 + math.sin(a) * L * 0.8
        cv.add('#d8d0c0', line([(mx + 0.03, my - 0.04), (x1, y1)], 0.003) * (0.15 + 0.3 * rng.random()))
        cv.over('#c8c0b0', ell(x1, y1, 0.004) * 0.8)
    cv.glow(ell(mx + 0.03, my - 0.04, 0.03), '#ffffff', 0.10, 1.0)
    cv.add('#fff8e0', ell(mx + 0.03, my - 0.04, 0.025) * 0.9)
    path = [(1.25, -0.10), (mx + 0.04, my - 0.05)]
    for t in np.linspace(0, 0.9, 12):
        x, y = path[0][0] + (path[1][0] - path[0][0]) * t, path[0][1] + (path[1][1] - path[0][1]) * t
        cv.add('#7ab8ff', ell(x, y, 0.004) * 0.6)
    # LICIACube photographing from a distance
    lx, ly = 1.10, 0.62
    S(cv, rect(lx - 0.012, ly - 0.012, lx + 0.012, ly + 0.012), '#c8ccd2', bv=0.003, gl=0.6, sh=0.2)
    for k in (-1, 1):
        S(cv, rect(min(lx + k * 0.014, lx + k * 0.045), ly - 0.008, max(lx + k * 0.014, lx + k * 0.045), ly + 0.008), '#2a4aa8', bv=0.002, gl=0.7, sh=0.1)
    cv.add('#ffffff', ell(lx - 0.014, ly, 0.004) * 0.9)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zt', procs=4)
