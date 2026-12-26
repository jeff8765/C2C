"""Round 17 "Mosaic" - batch FP (Prehistoric): 42 button icons (29 ordinary buildings, 3 National Wonders, 10 World
Wonders) and 10 World Wonder splashes (icon 64 + splash 720 x 480 from ONE scene each) of
content/r17/staging/FP/_work/art_FP.tsv. Painter r17-art3, 2026-12-19.

The Stone Age: hearths, racks, pits, shelters of hide, bone and brush, caves, tracks and mines under open sky; the
craft's own object shown large where the request asks for it. Figures are the kit's faceless silhouettes in hide.

    python icons_r17_fp.py [ids] --procs 3                                                         -> out/r17_fp/icon
    $env:PAINT_MODE='splash'; python icons_r17_fp.py [ids] --procs 3; Remove-Item Env:PAINT_MODE   -> out/r17_fp/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve, tufts, ridge                          # noqa: F401
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, basket, palm_tree, blobm, tex, specks, smoke, spread_tree   # noqa: F401
from icons_r12_ke import water, foam, rocks, reeds                              # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
ERA = 'prehistoric'

FURS = (('#7a5a3a', '#4a3624', '#8a6a48'), ('#8e6e4c', '#54402c', '#a0805c'), ('#5e4630', '#3a2c20', '#705842'),
        ('#a08058', '#5a4430', '#b09068'), ('#6a5040', '#40302a', '#7c624e'))
HIDE = '#b08a5e'
IVORY = '#efe6cc'
BONE = '#e8dcbc'
OCHRE = '#b0402a'
SKIN = '#b8845a'

# custom poses (body units of pz: x forward, y up, feet at 0)
RUN = dict(h=(0.10, 0.90), n=(0.07, 0.78), p=(0.0, 0.47), l1=[(0.18, 0.28), (0.14, 0.02)], l2=[(-0.06, 0.22), (-0.26, 0.16)],
           a1=[(0.12, 0.60), (0.22, 0.70)], a2=[(-0.10, 0.64), (-0.16, 0.52)])
THROW = dict(h=(0.02, 0.92), n=(0.0, 0.80), p=(-0.02, 0.46), l1=[(0.12, 0.24), (0.22, 0.0)], l2=[(-0.08, 0.24), (-0.18, 0.0)],
             a1=[(-0.10, 0.86), (-0.20, 0.96)], a2=[(0.14, 0.72), (0.28, 0.78)])
DANCE = dict(h=(0.20, 0.70), n=(0.14, 0.62), p=(-0.02, 0.40), l1=[(0.12, 0.22), (0.10, 0.0)], l2=[(-0.08, 0.20), (-0.12, 0.0)],
             a1=[(0.02, 0.74), (-0.12, 0.86)], a2=[(-0.02, 0.72), (-0.18, 0.80)])
BOUND = dict(h=(0.0, 0.90), n=(0.0, 0.78), p=(0.0, 0.46), l1=[(0.03, 0.24), (0.05, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
             a1=[(0.08, 0.60), (0.10, 0.50)], a2=[(0.06, 0.60), (0.09, 0.50)])
LEAD = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.07, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
            a1=[(0.10, 0.60), (0.20, 0.50)], a2=[(-0.06, 0.62), (-0.09, 0.47)])
CHILD = dict(h=(0.0, 0.92), n=(0.0, 0.80), p=(0.0, 0.46), l1=[(0.04, 0.24), (0.07, 0.0)], l2=[(-0.03, 0.24), (-0.06, 0.0)],
             a1=[(0.06, 0.66), (0.10, 0.84)], a2=[(-0.06, 0.62), (-0.09, 0.47)])


# ===================================================================================== people and things
def fur(cv, x, base, s, d=1, pose='stand', i=0, hat='hair', skin=None, **kw):
    """A person in hide clothing (bare hair or a hood)."""
    c = FURS[i % len(FURS)]
    return figure(cv, x, base, s, d=d, pose=pose, coat=c[0], legs=c[1], skin=skin or SKINS[2 + (i % 3)], hat=hat,
                  hatc=c[2] if hat == 'hood' else None, **kw)


def spear_(cv, P, s, d=1, L=1.25, col='#7a5a34', tip='#8a8478', up=0.8):
    """A wooden spear with a stone point through the leading hand (up = steepness)."""
    hx, hy = P['a1'][1]
    ang = math.atan2(up, 0.35)
    dx, dy = math.cos(ang) * d, -math.sin(ang)
    a = (hx - dx * s * L * 0.45, hy - dy * s * L * 0.45)
    b = (hx + dx * s * L * 0.55, hy + dy * s * L * 0.55)
    thin(cv, line([a, b], s * 0.025), col)
    px, py = -dy, dx
    S(cv, poly([(b[0] + dx * s * 0.10, b[1] + dy * s * 0.10), (b[0] + px * s * 0.03, b[1] + py * s * 0.03),
                (b[0] - px * s * 0.03, b[1] - py * s * 0.03)]), tip, bv=0.003, gl=0.4, sh=0.1)


def bow_(cv, P, s, d=1, col='#6a4a2a'):
    hx, hy = P['a1'][1]
    pts = bez3((hx - d * s * 0.02, hy - s * 0.36), (hx + d * s * 0.14, hy - s * 0.16), (hx + d * s * 0.14, hy + s * 0.16),
               (hx - d * s * 0.02, hy + s * 0.36), n=16)
    thin(cv, line(pts, s * 0.03), col)
    cv.over('#e8e0cc', lines([((hx - d * s * 0.02, hy - s * 0.36), (hx - d * s * 0.02, hy + s * 0.36))], 0.0025) * 0.9)


def campfire(cv, x, base, s, smoke_=True, glow=0.4):
    thin(cv, union(line([(x - s * 0.5, base), (x + s * 0.4, base - s * 0.12)], s * 0.12), line([(x + s * 0.5, base), (x - s * 0.4, base - s * 0.12)], s * 0.12)), '#3a2618')
    K.flame(cv, x, base - s * 0.05, s * 1.3)
    lightpool(cv, x, base - s * 0.4, s * 6, '#ffa040', glow)
    if smoke_:
        smoke(cv, x + s * 0.2, base - s * 2.2, s * 0.6, n=5, col='#d0ccc4', a=0.45, drift=(0.03, -0.07))


def hide_tent(cv, cx, base, w, h, col=HIDE, flaps=False):
    """A conical tent of sewn hides with its poles crossing above the smoke hole."""
    top = base - h
    poles = [((cx - w * 0.05, top + h * 0.06), (cx + w * 0.12, top - h * 0.18)), ((cx + w * 0.05, top + h * 0.06), (cx - w * 0.14, top - h * 0.16)),
             ((cx, top + h * 0.06), (cx + w * 0.01, top - h * 0.20)), ((cx - w * 0.02, top + h * 0.06), (cx - w * 0.06, top - h * 0.19))]
    thin(cv, lines(poles, max(0.004, w * 0.022)), '#4a3020')
    m = poly([(cx - w / 2, base), (cx - w * 0.06, top), (cx + w * 0.06, top), (cx + w / 2, base)])
    S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(col, 0.4), lines([((cx - w * 0.04, top + h * 0.05), (cx - w * 0.30, base)), ((cx + w * 0.04, top + h * 0.05), (cx + w * 0.22, base)),
                                     ((cx - w * 0.36, base - h * 0.3), (cx + w * 0.36, base - h * 0.3)),
                                     ((cx - w * 0.22, base - h * 0.62), (cx + w * 0.22, base - h * 0.62))], mw(0.005, 0.0025)) * m * 0.6)
    if flaps:
        for k in (-1, 1):
            S(cv, poly([(cx + k * w * 0.04, top + h * 0.04), (cx + k * w * 0.20, top - h * 0.02), (cx + k * w * 0.12, top + h * 0.22)]),
              darken(col, 0.1), bv=0.005, gl=0.2, sh=0.2)
    D(cv, poly([(cx - w * 0.13, base), (cx - w * 0.02, base - h * 0.42), (cx + w * 0.08, base)]), '#2a1e14', depth=-1)
    return m


def brush_hut(cv, cx, base, w, h, col='#8a7048', lit=0.0):
    """An oval hut of branches and brushwood."""
    m = ell(cx, base, w / 2, h) * band(-9, base)
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), base - h, base), bv=0.012, gl=0.15, sh=0.35)
    rng = cv.rng
    segs = []
    for _ in range(int(40 * w / 0.2)):
        a = math.pi * (0.1 + 0.8 * rng.random())
        r0 = 0.3 + 0.7 * rng.random()
        x0, y0 = cx - math.cos(a) * w / 2 * r0, base - math.sin(a) * h * r0
        segs.append(((x0, y0), (x0 + (rng.random() - 0.5) * w * 0.25, y0 + h * 0.18)))
    cv.over(darken(col, 0.45), lines(segs, mw(0.003, 0.0015)) * m * 0.7)
    cv.over(lighten(col, 0.3), lines([((a[0] + 0.003, a[1]), (b[0] + 0.003, b[1])) for a, b in segs[::3]], mw(0.002, 0.001)) * m * 0.5)
    D(cv, ell(cx + w * 0.12, base, w * 0.11, h * 0.42) * band(-9, base), '#22180e', depth=-1)
    if lit:
        cv.add('#ffb060', ell(cx + w * 0.12, base - h * 0.12, w * 0.06, h * 0.2) * lit)
    return m


def flake(cv, x, y, s, col='#9a9a9a'):
    """A knapped flake (an angular shape with a light face)."""
    rng = cv.rng
    a = rng.random() * math.pi
    pts = []
    for k in range(5):
        t = a + k * 2 * math.pi / 5 + (rng.random() - 0.5) * 0.6
        r = s * (0.6 + 0.5 * rng.random()) * (1.6 if k in (0, 3) else 1.0)
        pts.append((x + math.cos(t) * r, y + math.sin(t) * r * 0.6))
    S(cv, poly(pts), vgrad(lighten(col, 0.25), darken(col, 0.25), y - s, y + s), bv=s * 0.3, gl=0.6, sh=0.3, ol=0.5)


def dugout(cv, cx, wl, L, d=1, col='#5a3a22', people=0, tool=None):
    """A log boat on the water line wl; optional paddlers (tool='spear': the first one spears fish)."""
    h = L * 0.10
    m = poly([(cx - L / 2, wl - h), (cx + L / 2, wl - h * 1.2), (cx + L * 0.44, wl + h * 0.4), (cx - L * 0.44, wl + h * 0.4)])
    for k in range(people):
        x = cx + (k - (people - 1) / 2) * L * 0.36
        P = fur(cv, x, wl + h * 0.2, L * 0.55, d=d, pose='kneel' if not (tool == 'spear' and k == 0) else 'hold', i=k)
        if tool == 'spear' and k == 0:
            spear_(cv, P, L * 0.55, d=d, up=-1.6, L=1.3)
        else:
            hx, hy = P['a1'][1]
            thin(cv, line([(hx - d * L * 0.06, hy - L * 0.10), (hx + d * L * 0.10, wl + h * 0.6)], L * 0.02), '#6a4a2a')
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.3), wl - h, wl + h * 0.4), bv=h * 0.5, gl=0.3, sh=0.3)
    cv.add('#ffffff', line([(cx - L * 0.5, wl + h * 0.5), (cx + L * 0.5, wl + h * 0.5)], 0.003) * 0.4)


def mammoth(cv, cx, base, s, d=1, col='#6a4026', tusk_c=IVORY):
    """A woolly mammoth in side view; (cx, base) = under the belly at foot level, s = height of the head dome."""
    P = lambda u, v: (cx + d * u * s, base - v * s)
    far = darken(col, 0.32)
    for u in (-0.30, 0.14):
        S(cv, poly([P(u - 0.07, 0.56), P(u + 0.07, 0.56), P(u + 0.06, 0.02), P(u - 0.06, 0.02)]), far, bv=s * 0.03, gl=0.1, sh=0.2)
    body = union(ell(*P(-0.06, 0.60), s * 0.40, s * 0.25), ell(*P(0.14, 0.72), s * 0.26, s * 0.25), ell(*P(-0.34, 0.56), s * 0.17, s * 0.20),
                 ell(*P(0.32, 0.86), s * 0.15, s * 0.15), poly([P(0.20, 0.96), P(0.40, 0.92), P(0.50, 0.70), P(0.46, 0.54), P(0.26, 0.56)]))
    legs = union(*[poly([P(u - 0.07, 0.56), P(u + 0.07, 0.56), P(u + 0.065, 0.0), P(u - 0.065, 0.0)]) for u in (-0.20, 0.26)])
    fr = []
    for i, u in enumerate(np.arange(-0.48, 0.38, 0.06)):
        fr += [P(u, 0.46), P(u + 0.03, 0.30 - 0.03 * (i % 2))]
    fringe = poly([P(-0.50, 0.52)] + fr + [P(0.38, 0.52)])
    trunk = taper(bez3(P(0.45, 0.72), P(0.58, 0.48), P(0.52, 0.20), P(0.44, 0.08), n=18), s * 0.11, s * 0.045)
    tail = taper([P(-0.48, 0.66), P(-0.54, 0.50)], s * 0.04, s * 0.02)
    m = union(body, legs, fringe, trunk, tail)
    S(cv, m, vgrad(lighten(col, 0.14), darken(col, 0.28), base - s, base), bv=s * 0.06, gl=0.12, sh=0.3, ol=0.55)
    hair = [(P(u, 0.85 - 0.25 * abs(u)), P(u - 0.04, 0.34)) for u in np.arange(-0.46, 0.40, 0.045)]
    cv.mul(lines(hair, mw(0.004, 0.002)) * m, 0.28)
    cv.over(lighten(col, 0.35), lines([(P(u, 0.84 - 0.2 * abs(u)), P(u - 0.02, 0.62)) for u in np.arange(-0.40, 0.30, 0.09)], mw(0.003, 0.0015)) * m * 0.5)
    S(cv, ell(*P(0.24, 0.78), s * 0.06, s * 0.09), darken(col, 0.25), bv=0.004, gl=0.1, sh=0.1, ol=0.3)
    cv.over('#140c08', ell(*P(0.38, 0.80), s * 0.022, s * 0.02))
    tusk = taper(bez3(P(0.44, 0.60), P(0.62, 0.38), P(0.86, 0.40), P(0.84, 0.62), n=20), s * 0.055, s * 0.02)
    S(cv, tusk, vgrad('#fffaf0', darken(tusk_c, 0.2), base - s * 0.62, base - s * 0.38), bv=s * 0.02, gl=0.5, sh=0.2, ol=0.5)
    return P


def antelope(cv, x, base, s, d=1, col='#b8763a', kudu=False):
    """A small antelope in side view (s = body length); kudu=True: long spiral horns and pale stripes."""
    body = ell(x, base - s * 0.45, s * 0.36, s * 0.15)
    neck = line([(x + d * s * 0.28, base - s * 0.52), (x + d * s * 0.42, base - s * 0.80)], s * 0.09)
    head = ell(x + d * s * 0.47, base - s * 0.84, s * 0.09, s * 0.06)
    for k in (-0.24, -0.16, 0.18, 0.26):
        thin(cv, line([(x + d * k * s, base - s * 0.40), (x + d * k * s, base)], s * 0.05), darken(col, 0.2), sh=0.1, ow=mw(0.005, 0.003))
    S(cv, union(body, neck, head), vgrad(lighten(col, 0.15), darken(col, 0.2), base - s * 0.9, base), bv=0.008, gl=0.3, sh=0.25, ow=mw(0.006, 0.003))
    if kudu:
        cv.over('#f4ece0', lines([((x + d * u * s, base - s * 0.58), (x + d * (u - 0.02) * s, base - s * 0.34)) for u in (-0.2, -0.1, 0.0, 0.1)], mw(0.004, 0.002)) * body * 0.8)
        pts = [(x + d * s * (0.45 + 0.06 * math.sin(t * 3.0)), base - s * (0.88 + 0.08 * t)) for t in np.linspace(0, 5, 20)]
        thin(cv, line(pts, s * 0.025), '#3a2a1e', sh=0, ow=mw(0.004, 0.002))
    else:
        D(cv, ell(x, base - s * 0.38, s * 0.30, s * 0.05), '#f0e8d8')
        thin(cv, curve([(x + d * s * 0.45, base - s * 0.88), (x + d * s * 0.40, base - s * 1.04), (x + d * s * 0.46, base - s * 1.14)], s * 0.025), '#3a2a1e', sh=0)


def cattle(cv, cx, base, u, d=1, col='#7a4a2a', horns='#ece4d0'):
    """A long-horned cow in side view, head low (u = body length)."""
    for k, dk in ((0.26, 0.35), (-0.30, 0.35), (0.20, 0), (-0.36, 0)):
        thin(cv, line([(cx + d * k * u, base - u * 0.30), (cx + d * (k + 0.03) * u, base)], u * 0.075), darken(col, dk), sh=0.1)
    body = union(ell(cx - d * u * 0.05, base - u * 0.42, u * 0.42, u * 0.17), ell(cx + d * u * 0.22, base - u * 0.46, u * 0.18, u * 0.18),
                 poly([(cx + d * u * 0.34, base - u * 0.58), (cx + d * u * 0.56, base - u * 0.46), (cx + d * u * 0.60, base - u * 0.30), (cx + d * u * 0.46, base - u * 0.32), (cx + d * u * 0.30, base - u * 0.36)]))
    S(cv, body, vgrad(lighten(col, 0.15), darken(col, 0.3), base - u * 0.62, base - u * 0.25), bv=0.012, gl=0.35, sh=0.35)
    S(cv, line([(cx + d * u * 0.36, base - u * 0.52), (cx + d * u * 0.18, base - u * 0.62), (cx + d * u * 0.10, base - u * 0.70)], u * 0.035), horns, bv=0.004, gl=0.5, sh=0.1)
    S(cv, line([(cx + d * u * 0.44, base - u * 0.54), (cx + d * u * 0.56, base - u * 0.68), (cx + d * u * 0.70, base - u * 0.72)], u * 0.035), horns, bv=0.004, gl=0.5, sh=0.1)
    D(cv, ell(cx + d * u * 0.46, base - u * 0.44, u * 0.02), '#101010')


def wildcat(cv, x, base, s, d=1, col='#a8926c', stripe='#3e3022', stalk=False):
    """An African wildcat (s = sitting height). Sitting in side view, tail round the front feet; stalk=True: crouched low."""
    P = lambda u, v: (x + d * u * s, base - v * s)
    if stalk:
        body = blob([P(-0.55, 0.06), P(-0.50, 0.26), P(-0.10, 0.34), P(0.25, 0.30), P(0.35, 0.12), P(0.30, 0.02), P(-0.40, 0.02)])
        head = ell(*P(0.42, 0.26), s * 0.14, s * 0.12)
        ears = polys([[P(0.32, 0.32), P(0.33, 0.46), P(0.42, 0.36)], [P(0.44, 0.36), P(0.52, 0.47), P(0.54, 0.33)]])
        tail = taper([P(-0.52, 0.18), P(-0.78, 0.24), P(-0.98, 0.20)], s * 0.08, s * 0.065)
        legs = lines([(P(0.20, 0.10), P(0.30, 0.0)), (P(-0.40, 0.10), P(-0.46, 0.0))], s * 0.08)
        m = union(body, head, ears, tail, legs)
        eye = P(0.48, 0.28)
        tip = P(-0.98, 0.20)
        rings = [(P(-0.66 - 0.09 * k, 0.29), P(-0.66 - 0.09 * k, 0.13)) for k in range(3)]
        strp = [(P(u, 0.34), P(u - 0.04, 0.16)) for u in (-0.32, -0.18, -0.04, 0.10)]
    else:
        body = blob([P(-0.26, 0.0), P(-0.32, 0.28), P(-0.20, 0.58), P(0.04, 0.70), P(0.20, 0.56), P(0.22, 0.26), P(0.20, 0.0)])
        legs = union(line([P(0.12, 0.50), P(0.16, 0.02)], s * 0.10), line([P(0.02, 0.50), P(0.06, 0.02)], s * 0.09))
        head = ell(*P(0.12, 0.80), s * 0.16, s * 0.14)
        ears = polys([[P(0.0, 0.88), P(0.02, 1.04), P(0.12, 0.93)], [P(0.15, 0.93), P(0.24, 1.04), P(0.26, 0.88)]])
        tail = taper([P(-0.24, 0.04), P(0.02, -0.03), P(0.30, 0.03)], s * 0.08, s * 0.065)
        m = union(body, legs, head, ears, tail)
        eye = P(0.20, 0.82)
        tip = P(0.30, 0.03)
        rings = [(P(0.04 + 0.08 * k, 0.07), P(0.04 + 0.08 * k, -0.06)) for k in range(3)]
        strp = [(P(u, 0.60 - abs(u) * 0.5), P(u - 0.06, 0.20)) for u in (-0.20, -0.10, 0.0)]
    S(cv, m, vgrad(lighten(col, 0.18), darken(col, 0.18), base - s, base), bv=s * 0.05, gl=0.25, sh=0.3, ol=0.55, ow=mw(0.008, 0.003))
    cv.over(stripe, lines(strp + rings, mw(0.010, s * 0.03)) * m * 0.7)
    cv.over('#1a120c', ell(tip[0], tip[1], s * 0.05, s * 0.04) * m)
    D(cv, ell(eye[0], eye[1], s * 0.035, s * 0.028), '#c8c040', bv=0.002, gl=0.8, ol=0.6)
    cv.over('#100c08', ell(eye[0], eye[1], s * 0.008, s * 0.024))
    return m


def arm(cv, p0, p1, w, skin=SKIN, hand=True):
    """A bare forearm from p0 (elbow side, may lie outside the frame) to the wrist p1, ending in a closed hand."""
    S(cv, taper([p0, p1], w, w * 0.78), skin, bv=w * 0.35, gl=0.3, sh=0.3, ol=0.55)
    if not hand:
        return p1
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    hx, hy = p1[0] + ux * w * 0.55, p1[1] + uy * w * 0.55
    ang = math.degrees(math.atan2(-uy, ux))
    m = union(rot(ell(hx, hy, w * 0.78, w * 0.58), ang, hx, hy), ell(hx - uy * w * 0.45, hy + ux * w * 0.45, w * 0.26, w * 0.24))
    S(cv, m, lighten(skin, 0.04), bv=w * 0.3, gl=0.3, sh=0.25, ol=0.55)
    cv.over(darken(skin, 0.35), lines([((hx + ux * w * 0.3 + uy * w * 0.3 * k, hy + uy * w * 0.3 - ux * w * 0.3 * k),
                                        (hx + ux * w * 0.65 + uy * w * 0.3 * k, hy + uy * w * 0.65 - ux * w * 0.3 * k)) for k in (-0.6, 0.0, 0.6)], mw(0.006, 0.002)) * m * 0.5)
    return (hx, hy)


def head_side(cv, cx, cy, s, d=1, skin=SKIN, hair='#2a1c12', eye=True):
    """A head in profile facing d (s = head height incl. neck stub); returns the point mapper P(u, v)."""
    P = lambda u, v: (cx + d * u * s, cy + v * s)
    face = poly([P(-0.30, -0.36), P(0.10, -0.46), P(0.30, -0.36), P(0.36, -0.18), P(0.35, -0.10), P(0.47, 0.04), P(0.37, 0.09), P(0.39, 0.14),
                 P(0.36, 0.17), P(0.38, 0.22), P(0.34, 0.32), P(0.18, 0.42), P(0.13, 0.64), P(-0.18, 0.64), P(-0.20, 0.36), P(-0.40, 0.10), P(-0.42, -0.10)])
    skull = ell(*P(-0.04, -0.08), s * 0.40, s * 0.40)
    m = union(face, skull)
    S(cv, m, vgrad(lighten(skin, 0.1), darken(skin, 0.18), cy - s * 0.5, cy + s * 0.6), bv=s * 0.06, gl=0.3, sh=0.3, ol=0.55)
    hm = union(blob([P(-0.46, 0.20), P(-0.48, -0.14), P(-0.30, -0.44), P(0.06, -0.52), P(0.30, -0.40), P(0.28, -0.30), P(0.04, -0.32),
                     P(-0.16, -0.20), P(-0.22, 0.04), P(-0.26, 0.26)]))
    S(cv, hm, hair, bv=s * 0.05, gl=0.2, sh=0.1, ol=0.5)
    S(cv, ell(*P(-0.08, 0.0), s * 0.07, s * 0.10), darken(skin, 0.05), bv=s * 0.03, gl=0.2, sh=0.1, ol=0.45)
    if eye:
        cv.over('#1a120c', ell(*P(0.25, -0.08), s * 0.04, s * 0.025))
        cv.over(darken(skin, 0.4), line([P(0.18, -0.16), P(0.32, -0.15)], mw(0.008, 0.003)) * 0.7)
    cv.over(darken(skin, 0.45), line([P(0.30, 0.165), P(0.37, 0.165)], mw(0.007, 0.0025)) * 0.8)
    return P


def soil(cv, y0, top, bot, t=0.2, m=None):
    g = band(y0, 1.02) if m is None else m
    cv.over(vgrad(top, bot, y0, 1.0), g)
    if t:
        tex(cv, g, t, 40)
    return g


def log_(cv, x0, x1, y0, y1, col='#7a5434', end=-1, bark=True):
    """A felled log lying across the picture (side view); end = -1 / 1: the cut end with its rings on the left / right."""
    h = y1 - y0
    S(cv, rrect(x0, y0, x1, y1, h * 0.45), vgrad(lighten(col, 0.18), darken(col, 0.35), y0, y1), bv=h * 0.25, gl=0.2, sh=0.35)
    if bark:
        cv.over(darken(col, 0.4), lines([((x, y0 + h * 0.15), (x + h * 0.3, y1 - h * 0.15)) for x in np.arange(x0 + h * 0.5, x1 - h * 0.5, mw(0.06, 0.03))], mw(0.006, 0.002)) * 0.35)
    ex = x0 + h * 0.22 if end < 0 else x1 - h * 0.22
    S(cv, ell(ex, (y0 + y1) / 2, h * 0.26, h * 0.5), '#d8b888', bv=h * 0.06, gl=0.3, sh=0.1, ol=0.5)
    cv.over('#a8804a', union(ring(ex, (y0 + y1) / 2, h * 0.15, h * 0.30, mw(0.006, 0.002)), ring(ex, (y0 + y1) / 2, h * 0.07, h * 0.14, mw(0.006, 0.002))) * 0.6)


def cave_mouth(cx, base, w, h):
    return blob([(cx - w / 2, base), (cx - w * 0.47, base - h * 0.5), (cx - w * 0.30, base - h * 0.90), (cx, base - h), (cx + w * 0.30, base - h * 0.88),
                 (cx + w * 0.48, base - h * 0.48), (cx + w / 2, base)])


def antler(cv, x, y, s, ang=0.0, d=1, col='#d8c49a'):
    """A shed red-deer antler: a curved beam with three tines (s = length)."""
    T = lambda pts: tp([(d * u, v) for (u, v) in pts], x, y, s, ang)
    beam = T([(-0.5, 0.30), (-0.25, 0.12), (0.05, -0.02), (0.30, -0.18), (0.48, -0.40)])
    m = taper(beam, s * 0.12, s * 0.05)
    for (a, b) in (((-0.30, 0.15), (-0.26, -0.14)), ((0.02, -0.01), (0.12, -0.30)), ((0.30, -0.18), (0.52, -0.14))):
        m = union(m, taper(T([a, b]), s * 0.07, s * 0.028))
    m = union(m, ell(*T([(-0.52, 0.31)])[0], s * 0.10, s * 0.08))
    S(cv, m, vgrad(lighten(col, 0.15), darken(col, 0.25), y - s * 0.4, y + s * 0.3), bv=s * 0.03, gl=0.3, sh=0.3, ol=0.55)


def bone_pt(cv, x0, y0, x1, y1, w, col=BONE):
    """A bone point from its base (x0, y0) to the tip (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    px, py = -dy / L, dx / L
    m = poly([(x0 + px * w * 0.5, y0 + py * w * 0.5), (x0 + dx * 0.55 + px * w * 0.5, y0 + dy * 0.55 + py * w * 0.5), (x1, y1),
              (x0 + dx * 0.55 - px * w * 0.5, y0 + dy * 0.55 - py * w * 0.5), (x0 - px * w * 0.5, y0 - py * w * 0.5)])
    S(cv, m, vgrad(lighten(col, 0.08), darken(col, 0.2), min(y0, y1) - w, max(y0, y1) + w), bv=w * 0.35, gl=0.5, sh=0.3, ol=0.55)
    return m


def nodule(cv, x, y, r, col='#2e3038', cortex='#e8e2d4'):
    """A flint nodule: knobbly black stone with patches of white chalky cortex."""
    m = blobm(x, y, r, r * 0.78, cv.rng, 0.3, 8)
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.2), y - r, y + r), bv=r * 0.4, gl=0.5, sh=0.35, ol=0.5)
    cv.over(cortex, inter(m, union(ell(x - r * 0.4, y - r * 0.4, r * 0.5, r * 0.35), ell(x + r * 0.5, y + r * 0.3, r * 0.35, r * 0.3))) * 0.85)
    return m


def bent_flame(cv, x, base, s, lean=1.0):
    """A fire flattened by wind blowing to the right."""
    pts = [(x - s * 0.32, base), (x - s * 0.28, base - s * 0.30), (x + s * (0.05 + 0.3 * lean), base - s * 0.62), (x + s * (0.55 + 0.6 * lean), base - s * 0.58),
           (x + s * (0.30 + 0.5 * lean), base - s * 0.38), (x + s * (0.70 + 0.5 * lean), base - s * 0.28), (x + s * 0.40, base - s * 0.08), (x + s * 0.32, base)]
    cv.glow(ell(x + s * 0.3 * lean, base - s * 0.25, s * 0.6, s * 0.3), '#ff9a2c', s * 0.5, 0.8)
    S(cv, blob(pts), '#f0621c', bv=s * 0.1, gl=0.2, sh=0, ol=0.35)
    S(cv, blob([(x - s * 0.18, base), (x - s * 0.10, base - s * 0.26), (x + s * (0.30 + 0.4 * lean), base - s * 0.36), (x + s * 0.30, base - s * 0.10), (x + s * 0.20, base)]),
      '#ffd23a', bv=s * 0.06, gl=0.3, sh=0, ol=0)


def stone_ring(cv, cx, cy, rx, ry, n, cols, r, front=None):
    """Stones on an ellipse; front=True: only the near half, False: only the far half, None: all."""
    rng = cv.rng
    for k in range(n):
        a = 2 * math.pi * (k + 0.5 * rng.random()) / n
        near = math.sin(a) > 0
        if front is not None and near != front:
            continue
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        rr = r * (0.8 + 0.4 * rng.random())
        c = cols[k % len(cols)]
        S(cv, blobm(x, y, rr, rr * 0.7, rng, 0.2, 7), vgrad(lighten(c, 0.2), darken(c, 0.3), y - rr, y + rr), bv=rr * 0.4, gl=0.3, sh=0.3, ol=0.5)


def staff_post(cv, x, top, base, w, col='#5a341c', shell='#eef2f4'):
    """A carved staff: dark wood with carved rings, a knob head and shell inlay."""
    S(cv, rrect(x - w / 2, top, x + w / 2, base, w * 0.4), hgrad(lighten(col, 0.2), darken(col, 0.3), x - w / 2, x + w / 2), bv=w * 0.35, gl=0.35, sh=0.3)
    S(cv, ell(x, top, w * 0.85, w * 1.1), lighten(col, 0.05), bv=w * 0.35, gl=0.4, sh=0.25)
    cv.over(darken(col, 0.45), lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(top + w * 2.2, base - w, w * 1.6)], mw(0.007, 0.003)) * 0.8)
    return rrect(x - w / 2, top, x + w / 2, base, w * 0.4)


# ===================================================================================== ordinary buildings
@building(ERA, 'night', tod='night')
def hz_gossip_circle(cv):
    cv.fill(vgrad('#121c44', '#3a3250', 0.0, 1.0))
    K.stars(cv, 16, region=lambda x, y: y < 0.30)
    lightpool(cv, 0.70, 1.05, 0.80, '#ff8a30', 0.55)
    S(cv, ell(0.70, 1.02, 0.30, 0.20), '#5a4030', bv=0.03, gl=0.2, sh=0.3)          # the listener's hide shoulders
    head_side(cv, 0.68, 0.46, 0.40, d=1, skin='#a8744a', hair='#1e140c')
    S(cv, ell(0.28, 1.04, 0.30, 0.22), '#7a5636', bv=0.03, gl=0.2, sh=0.3)          # the whisperer's
    head_side(cv, 0.30, 0.52, 0.42, d=1, skin='#c8925a', hair='#2a1a10')
    arm(cv, (0.40, 1.06), (0.51, 0.70), 0.10, skin='#c08a54', hand=False)
    cup = union(sub(ell(0.545, 0.55, 0.06, 0.11), ell(0.585, 0.55, 0.045, 0.09)), ell(0.525, 0.65, 0.05, 0.05))   # the hand cupped beside the mouth
    S(cv, cup, vgrad('#e0a870', '#a8744a', 0.44, 0.70), bv=0.018, gl=0.4, sh=0.35)
    cv.over('#8a5a34', lines([((0.50, 0.50 + 0.04 * k), (0.53, 0.505 + 0.04 * k)) for k in range(3)], mw(0.007, 0.0025)) * cup * 0.7)
    cv.add('#ff9a40', blur(rect(0.40, 0.55, 1.0, 1.0), 0.15) * 0.18)


@building(ERA, 'river', tod='dawn', horizon=0.40)
def hz_hunting_blind(cv):
    wm = band(0.40, 1.02)
    water(cv, wm, '#e8bca0', '#3a5a78', 0.40, 1.0, n=10, a=0.35)
    reeds(cv, 0.02, 0.30, 0.52, 0.24, 40, col='#6a7a3a', head='#6a4a2a')
    reeds(cv, 0.74, 0.99, 0.50, 0.22, 36, col='#5a6a34', head='#6a4a2a')
    cv.mul(blur(ell(0.48, 0.82, 0.32, 0.05), 0.02), 0.5)                              # reflection
    body = union(ell(0.46, 0.68, 0.29, 0.105), poly([(0.22, 0.64), (0.10, 0.55), (0.14, 0.62), (0.24, 0.70)]))
    S(cv, body, vgrad('#e4c87e', '#8a6a34', 0.57, 0.79), bv=0.03, gl=0.3, sh=0.3)
    cv.over('#a8884a', lines([((0.14, y), (0.76, y - 0.01)) for y in np.arange(0.60, 0.78, 0.02)], mw(0.004, 0.0015)) * body * 0.6)
    D(cv, ell(0.44, 0.68, 0.17, 0.055), '#f4f0e6', bv=0.012, gl=0.5)                   # white feathers bound on the flank
    cv.over('#c8c0b0', lines([((0.30 + 0.035 * k, 0.645), (0.34 + 0.035 * k, 0.70)) for k in range(8)], mw(0.005, 0.002)) * ell(0.44, 0.68, 0.17, 0.055) * 0.7)
    cv.over('#4a2e14', lines([((x, 0.58), (x - 0.01, 0.79)) for x in (0.26, 0.62)], mw(0.014, 0.005)) * body * 0.9)   # the bindings
    D(cv, ell(0.70, 0.66, 0.06, 0.07) * body, '#2a2420')                                # dark breast
    S(cv, taper([(0.68, 0.64), (0.72, 0.52), (0.73, 0.45)], 0.075, 0.05), '#8a3a1e', bv=0.02, gl=0.3, sh=0.2)
    S(cv, ell(0.74, 0.42, 0.075, 0.062), '#8a3a1e', bv=0.02, gl=0.4, sh=0.2)            # the canvasback's red head
    S(cv, poly([(0.79, 0.40), (0.91, 0.45), (0.80, 0.46)]), '#262220', bv=0.006, gl=0.4, sh=0.1)
    cv.over('#e03a20', ell(0.755, 0.41, 0.012, 0.010))
    cv.add('#ffffff', ring(0.46, 0.79, 0.36, 0.05, mw(0.006, 0.002)) * 0.35)


@building(ERA, 'interior')
def hz_herb_lore_hut(cv):
    cv.fill(vgrad('#6a4c30', '#2a1c10', 0.0, 0.8))
    tex(cv, band(-1, 2), 0.25, 30)
    cv.add('#ffd8a0', blur(ell(0.5, 0.45, 0.35, 0.3), 0.1) * 0.25)
    thin(cv, lines([((0.0, 0.62), (0.50, -0.02)), ((1.0, 0.62), (0.50, -0.02))], 0.05), '#4a3018')     # rafters
    cv.over('#c8a058', lines([((x, 0.0), (x + (0.5 - x) * 0.1, 0.6)) for x in np.arange(0.0, 1.0, 0.05)], mw(0.006, 0.002)) * 0.15)
    log_(cv, -0.05, 1.05, 0.15, 0.20, col='#5a3a1e', bark=False)
    herbs = ((0.16, '#5a8a3a', '#f4f0e0'), (0.33, '#7a9a7a', None), (0.50, '#4a7a2a', '#f0c030'), (0.67, '#8aa06a', '#b07ad0'), (0.84, '#5a7a3a', None))
    for (x, c, fl) in herbs:
        cv.over('#d8c090', line([(x, 0.18), (x, 0.24)], mw(0.008, 0.003)))
        S(cv, rect(x - 0.025, 0.22, x + 0.025, 0.26), '#c8a868', bv=0.004, sh=0.1)
        m = poly([(x - 0.03, 0.25), (x + 0.03, 0.25), (x + 0.075, 0.48), (x, 0.52), (x - 0.075, 0.48)])
        S(cv, m, vgrad(lighten(c, 0.15), darken(c, 0.25), 0.25, 0.52), bv=0.02, gl=0.2, sh=0.3)
        cv.over(darken(c, 0.4), lines([((x, 0.27), (x + k * 0.05, 0.50)) for k in (-1, -0.4, 0.3, 0.9)], mw(0.005, 0.002)) * m * 0.6)
        if fl:
            cv.over(fl, ells([(x + 0.05 * (cv.rng.random() - 0.5) * 2, 0.40 + 0.10 * cv.rng.random(), 0.012, 0.010) for _ in range(6)]) * m)
    soil(cv, 0.78, '#5a4028', '#2a1c10', 0.2)
    bowl = ell(0.50, 0.80, 0.22, 0.12) * band(0.78, 9)
    S(cv, union(bowl, ell(0.50, 0.78, 0.22, 0.05)), vgrad('#b0aaa0', '#5a5650', 0.74, 0.92), bv=0.03, gl=0.3, sh=0.4)
    D(cv, ell(0.50, 0.78, 0.18, 0.035), '#3a3a28', depth=-1)
    cv.over('#5a8a3a', ells([(0.46, 0.775, 0.06, 0.018), (0.55, 0.78, 0.05, 0.015)]) * 0.9)
    S(cv, taper([(0.56, 0.78), (0.74, 0.56)], 0.05, 0.065), vgrad('#c8c0b0', '#7a7468', 0.55, 0.80), bv=0.02, gl=0.4, sh=0.3)


@building(ERA, 'night', tod='night', horizon=0.20)
def hz_communal_hearth(cv):
    cv.fill(vgrad('#2e2016', '#4a3424', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.3, 30)
    lightpool(cv, 0.5, 0.56, 0.70, '#ff8a30', 0.6)
    cols = ('#8a8070', '#a09484', '#7a7266', '#9a8a74')
    stone_ring(cv, 0.5, 0.58, 0.32, 0.17, 18, cols, 0.055, front=False)
    S(cv, ell(0.5, 0.58, 0.26, 0.12), '#2a140c', bv=0.02, gl=0.1, sh=0.1)
    cv.over('#ff7a20', ells([(0.5 + 0.22 * (cv.rng.random() - 0.5) * 2, 0.58 + 0.08 * (cv.rng.random() - 0.5) * 2, 0.015, 0.008) for _ in range(30)]) * 0.8)
    thin(cv, lines([((0.32, 0.62), (0.66, 0.54)), ((0.36, 0.52), (0.68, 0.62))], 0.03), '#3a2414')
    K.flame(cv, 0.50, 0.62, 0.30)
    K.flame(cv, 0.38, 0.62, 0.16)
    K.flame(cv, 0.62, 0.63, 0.18)
    for (a, b, mx, my) in (((0.04, 0.24), (0.52, 0.40), 0.36, 0.33), ((0.98, 0.20), (0.48, 0.38), 0.64, 0.31)):   # meat on sticks
        thin(cv, line([a, b], 0.016), '#6a4a2a')
        S(cv, ell(mx, my, 0.07, 0.04), vgrad('#b0583a', '#5a2414', my - 0.04, my + 0.04), bv=0.02, gl=0.4, sh=0.3)
    stone_ring(cv, 0.5, 0.58, 0.32, 0.17, 18, cols, 0.06, front=True)
    for (p0, p1) in (((-0.06, 1.06), (0.20, 0.88)), ((1.06, 1.06), (0.80, 0.88)), ((-0.08, 0.56), (0.11, 0.66)), ((1.08, 0.54), (0.89, 0.64))):
        arm(cv, p0, p1, 0.075, skin=SKINS[(int(p0[0] * 3) + int(p0[1] * 5)) % 3 + 2])
    cv.add('#ff9a40', blur(ell(0.5, 0.7, 0.6, 0.4), 0.1) * 0.12)


@building(ERA, 'river', tod='day', horizon=0.30)
def hz_hammerstone_quarry(cv):
    rng = cv.rng
    K.hills(cv, 0.30, '#7a9a6a', 0.02)
    water(cv, band(0.30, 0.50), '#8ac0e0', '#3a7aa8', 0.30, 0.50, n=10, a=0.4)
    soil(cv, 0.48, '#d0c0a0', '#8a7a62', 0.25)
    cv.over('#a89878', ells([(rng.random(), 0.52 + 0.46 * rng.random(), 0.010, 0.006) for _ in range(70)]) * 0.7)
    heap = []
    for row, (y, n, r) in enumerate(((0.92, 5, 0.06), (0.84, 4, 0.06), (0.76, 3, 0.055), (0.69, 2, 0.05))):
        for i in range(n):
            heap.append((0.08 + 0.06 * row + i * 0.105 + 0.01 * rng.random(), y, r))
    for j, p in enumerate(heap):
        rocks(cv, [p], col=('#a89a84', '#8a8478', '#b8a88c', '#9a8e7a')[j % 4])
    S(cv, blobm(0.70, 0.84, 0.15, 0.09, rng, 0.2, 7), vgrad('#6a6e78', '#2e3038', 0.75, 0.93), bv=0.03, gl=0.5, sh=0.4)   # the core
    D(cv, ell(0.66, 0.79, 0.09, 0.03), '#d8d0bc')
    D(cv, poly([(0.74, 0.76), (0.84, 0.78), (0.80, 0.84)]), '#8a90a0', gl=0.6)
    flake(cv, 0.90, 0.68, 0.025, '#7a7e88')
    cv.add('#fff8d0', lines([((0.83, 0.74), (0.90, 0.70)), ((0.82, 0.76), (0.91, 0.77)), ((0.82, 0.72), (0.86, 0.64))], mw(0.007, 0.0025)) * 0.8)
    hx, hy = arm(cv, (1.08, 0.26), (0.80, 0.50), 0.085, skin='#b07a4c')
    rocks(cv, [(hx - 0.07, hy + 0.04, 0.085)], col='#c8b48e')                             # the hammerstone in the hand
    S(cv, ells([(hx - 0.035 + 0.008 * k, hy - 0.02 + 0.03 * k, 0.026, 0.017) for k in range(3)]), '#b88252', bv=0.008, gl=0.3, sh=0.25)
    cv.add('#ffffff', arc(0.70, 0.70, 0.16, 0.16, 200, 260, mw(0.008, 0.003)) * 0.4)


@building(ERA, 'steppe', tod='noon', horizon=0.58, ground='#d8b468')
def hz_runners_camp(cv):
    rng = cv.rng
    cv.add('#fff0c0', blur(band(0.50, 0.60), 0.03) * 0.3)
    for (x, h) in ((0.12, 0.14), (0.62, 0.10)):
        S(cv, union(line([(x, 0.60), (x - 0.01, 0.60 - h * 0.6)], 0.008), ell(x, 0.60 - h * 0.75, h * 0.5, h * 0.14)), '#5a6a2a', bv=0.006, gl=0.1, sh=0.1)
    antelope(cv, 0.84, 0.66, 0.15, d=1, col='#a07a54', kudu=True)
    cv.over('#e8d0a0', blur(ell(0.78, 0.66, 0.04, 0.01), 0.01) * 0.6)
    tufts(cv, rng, -0.02, 1.02, 0.60, 1.0, 50, 0.05, '#a8883a')
    P = figure(cv, 0.40, 0.95, 0.70, d=1, pose=RUN, coat='#7a4a2a', legs='#7a5034', skin='#8a5a38', hat='hair')
    hx, hy = P['a2'][1]
    thin(cv, line([(hx - 0.10, hy + 0.10), (hx + 0.14, hy - 0.16)], 0.014), '#6a4a2a')
    cv.over('#e8d4a8', blur(union(ell(0.20, 0.93, 0.06, 0.02), ell(0.12, 0.90, 0.04, 0.02)), 0.01) * 0.6)


@building(ERA, 'coast', tod='storm', horizon=0.40, water='#4a6a78')
def hz_windbreak(cv):
    soil(cv, 0.56, '#cbbd98', '#8a7c60', 0.2)
    cv.add('#ffffff', lines([((x, y), (x + 0.16, y + 0.01)) for (x, y) in ((0.05, 0.18), (0.30, 0.26), (0.60, 0.14), (0.10, 0.48), (0.70, 0.50))], mw(0.006, 0.002)) * 0.35)
    cols = ('#8a8a86', '#a8a094', '#6a6a68', '#9a9a90', '#b8ae9c')
    rng = cv.rng
    cx, cy, rx, ry = 0.50, 0.80, 0.36, 0.14

    def wall(front):
        for row in range(3):
            for k in range(14):
                a = math.radians(70 + 220 * (k + 0.5 * (row % 2)) / 14)
                if (math.sin(a) > 0) != front:
                    continue
                x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry - row * 0.05
                r = 0.042 + 0.01 * rng.random()
                c = cols[(k + row) % len(cols)]
                S(cv, ell(x, y, r, r * 0.62), vgrad(lighten(c, 0.2), darken(c, 0.3), y - r, y + r), bv=r * 0.4, gl=0.4, sh=0.3, ol=0.5)
    wall(False)
    bent_flame(cv, 0.52, 0.82, 0.20, lean=1.2)
    smoke(cv, 0.72, 0.66, 0.05, n=6, col='#d8d4cc', a=0.55, drift=(0.10, -0.012))
    wall(True)


@building(ERA, 'interior')
def hz_bone_point_carver(cv):
    cv.fill(vgrad('#5a4434', '#2e2218', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.25, 30)
    lightpool(cv, 0.3, 0.2, 0.8, '#ffe0b0', 0.25)
    antler(cv, 0.26, 0.34, 0.36, ang=15)
    antler(cv, 0.34, 0.26, 0.32, ang=-20, d=-1, col='#c8b088')
    antler(cv, 0.18, 0.44, 0.28, ang=5, col='#e0cca4')
    top = poly([(0.04, 0.66), (0.16, 0.52), (0.96, 0.48), (0.98, 0.62)])
    S(cv, union(top, poly([(0.04, 0.66), (0.98, 0.62), (0.96, 0.94), (0.06, 0.96)])), vgrad('#c8845a', '#7a4428', 0.62, 0.96), bv=0.02, gl=0.2, sh=0.4)
    S(cv, top, vgrad('#e8a878', '#c07a50', 0.48, 0.66), bv=0.01, gl=0.3, sh=0)
    tex(cv, top, 0.3, 50)
    for o in (-0.035, 0.035):                                                         # the grooves
        D(cv, line([(0.18, 0.60 + o), (0.92, 0.55 + o)], 0.028), '#8a4a2a', depth=-1)
    bone_pt(cv, 0.14, 0.62, 0.88, 0.555, 0.045)
    arm(cv, (1.04, 0.16), (0.60, 0.52), 0.085, skin='#b07a4c')
    cv.over('#f4e8d0', ells([(0.30 + 0.5 * cv.rng.random(), 0.60 + 0.06 * cv.rng.random(), 0.004, 0.003) for _ in range(30)]) * 0.7)


@building(ERA, 'forest', tod='day', horizon=0.50)
def hz_shaft_scrapers_bench(cv):
    soil(cv, 0.84, '#6a5a3a', '#3a3020', 0.2)
    for x in (0.18, 0.80):
        S(cv, rect(x - 0.03, 0.78, x + 0.03, 0.96), '#4a3020', bv=0.01, sh=0.3)
    log_(cv, 0.04, 0.96, 0.66, 0.82, col='#7a5434', end=-1)
    S(cv, line([(0.02, 0.62), (0.98, 0.54)], 0.032), vgrad('#f0d8a0', '#b8945a', 0.52, 0.64), bv=0.01, gl=0.4, sh=0.35)
    S(cv, line([(0.66, 0.568), (0.98, 0.54)], 0.034), '#7a5a34', bv=0.01, gl=0.2, sh=0.0)   # bark not yet scraped
    sc = poly([(0.50, 0.50), (0.64, 0.48), (0.66, 0.56), (0.615, 0.585), (0.585, 0.555), (0.55, 0.585), (0.50, 0.57)])
    S(cv, sc, vgrad('#c8ccd4', '#6a6e78', 0.48, 0.59), bv=0.012, gl=0.6, sh=0.35)
    arm(cv, (0.78, -0.06), (0.60, 0.42), 0.08, skin='#b07a4c')
    for (x, y, r) in ((0.44, 0.66, 0.022), (0.40, 0.72, 0.02), (0.47, 0.75, 0.018), (0.36, 0.90, 0.02), (0.50, 0.92, 0.022), (0.28, 0.93, 0.018)):
        S(cv, arc(x, y, r, r * 0.8, 160, 520, mw(0.010, 0.004)), '#f4e2b4', bv=0.003, gl=0.4, sh=0.2, ol=0.4)


@building(ERA, 'country', tod='day', horizon=0.52, ground='#5a8a3a')
def hz_barkcloth_beater(cv):
    palm_tree(cv, 0.10, 0.56, 0.42, lean=0.06, col='#3a8a3a')
    palm_tree(cv, 0.90, 0.54, 0.36, lean=-0.05, col='#4a9a3a')
    for (x, a) in ((0.30, 30), (0.70, -30)):
        S(cv, rot(ell(x, 0.50, 0.14, 0.05), a, x, 0.50), '#3a7a2a', bv=0.01, gl=0.3, sh=0.2)
    log_(cv, 0.04, 0.96, 0.70, 0.88, col='#6a4428', end=1)
    strip = poly([(0.14, 0.70), (0.82, 0.70), (0.84, 0.72), (0.80, 0.83), (0.18, 0.83), (0.12, 0.72)])
    S(cv, strip, vgrad('#fbf2da', '#d8c8a0', 0.70, 0.84), bv=0.008, gl=0.3, sh=0.3)
    cv.over('#b8a478', lines([((x, 0.71), (x + 0.02, 0.83)) for x in np.arange(0.18, 0.80, 0.025)], mw(0.004, 0.0015)) * strip * 0.5)
    hd = rot(rrect(0.34, 0.40, 0.62, 0.54, 0.02), -12, 0.48, 0.47)
    thin(cv, line([(0.60, 0.43), (0.88, 0.26)], 0.04), '#a87a40')
    S(cv, hd, vgrad('#b0aca0', '#6a665e', 0.40, 0.56), bv=0.02, gl=0.4, sh=0.35)
    cv.over('#4a4842', rot(lines([((x, 0.43), (x, 0.53)) for x in np.arange(0.37, 0.61, 0.03)], mw(0.008, 0.003)), -12, 0.48, 0.47) * hd * 0.7)
    arm(cv, (1.06, 0.10), (0.86, 0.25), 0.08, skin='#9a6a44')
    cv.add('#ffffff', union(arc(0.50, 0.70, 0.20, 0.20, 200, 240, mw(0.008, 0.003)), arc(0.50, 0.70, 0.26, 0.26, 205, 235, mw(0.008, 0.003))) * 0.5)


@building(ERA, 'country', tod='dusk', horizon=0.74, ground='#4a4a30')
def hz_peacemaking_circle(cv):
    lightpool(cv, 0.5, 0.86, 0.4, '#ff9a40', 0.3)
    for k in range(9):                                                                 # the circle sitting far behind
        a = 2 * math.pi * k / 9 + 0.3
        x, y = 0.5 + math.cos(a) * 0.36, 0.84 + math.sin(a) * 0.05
        figure(cv, x, y, 0.12, d=1 if x < 0.5 else -1, pose='sit', coat='#3a2a20', legs='#2a2018', skin='#5a3a24', hat='hair')
    K.flame(cv, 0.5, 0.86, 0.06)
    staff = staff_post(cv, 0.47, 0.12, 0.92, 0.055)
    for y in np.arange(0.24, 0.84, 0.085):
        D(cv, regpoly(0.47, y, 0.022, 4, 45), '#eef4f8', bv=0.006, gl=0.9)
    cv.add('#8ad8e8', union(*[regpoly(0.47, y, 0.012, 4, 45) for y in np.arange(0.24, 0.84, 0.085)]) * 0.3)
    D(cv, union(ell(0.455, 0.115, 0.010, 0.012), ell(0.485, 0.115, 0.010, 0.012)), '#eef4f8', gl=0.9)
    arm(cv, (0.96, 0.72), (0.56, 0.50), 0.085, skin='#a8744a')
    cv.over('#d8c098', blur(union(ell(0.40, 0.93, 0.05, 0.02), ell(0.55, 0.93, 0.05, 0.02)), 0.01) * 0.7)
    cv.over('#f4e8c8', lines([((0.40, 0.95), (0.32, 0.97)), ((0.54, 0.95), (0.62, 0.97)), ((0.43, 0.93), (0.38, 0.89)), ((0.51, 0.93), (0.56, 0.89))], mw(0.008, 0.003)) * 0.8)


@building(ERA, 'interior')
def hz_slotted_point_maker(cv):
    cv.fill(vgrad('#3a2a1e', '#22180e', 0.0, 1.0))
    hide = blob([(0.02, 0.12), (0.40, 0.04), (0.80, 0.08), (0.98, 0.30), (0.96, 0.70), (0.82, 0.96), (0.40, 0.98), (0.06, 0.88), (0.04, 0.50)])
    S(cv, hide, rgrad(0.45, 0.45, 0.6, '#d4ae7e', '#8a6440'), bv=0.03, gl=0.1, sh=0.3)
    tex(cv, hide, 0.2, 40)
    T = lambda pts: tp(pts, 0.50, 0.52, 1.0, 35)
    body = poly(T([(-0.42, -0.03), (0.20, -0.035), (0.44, 0.0), (0.20, 0.035), (-0.42, 0.03), (-0.45, 0.0)]))
    blades = Z()
    for side in (-1, 1):
        for k in range(7):
            u = -0.30 + 0.085 * k
            blades = union(blades, poly(T([(u - 0.035, side * 0.030), (u + 0.04, side * 0.030), (u + 0.025, side * 0.062), (u - 0.03, side * 0.058)])))
    S(cv, blades, vgrad('#9aa0ac', '#3a3e48', 0.2, 0.8), bv=0.006, gl=0.7, sh=0.35, ol=0.6)
    S(cv, body, vgrad('#f4ead0', '#c8b48a', 0.2, 0.8), bv=0.018, gl=0.5, sh=0.3)
    cv.over('#8a6a40', line(T([(-0.40, 0.0), (0.30, 0.0)]), mw(0.006, 0.002)) * 0.5)
    S(cv, blobm(0.80, 0.84, 0.07, 0.05, cv.rng, 0.2, 7), vgrad('#7a7e88', '#3a3e48', 0.78, 0.9), bv=0.02, gl=0.5, sh=0.3)
    for (x, y, a) in ((0.20, 0.82, 20), (0.28, 0.88, -10)):
        S(cv, rot(ell(x, y, 0.045, 0.012), a, x, y), '#8a90a0', bv=0.004, gl=0.7, sh=0.3)


@building(ERA, 'forest', tod='dusk', horizon=0.40, ground='#3a5a2a')
def hz_hidden_cache(cv):
    tufts(cv, cv.rng, -0.02, 1.02, 0.44, 1.0, 60, 0.05, '#2a4a1e')
    slab = poly([(0.20, 0.66), (0.26, 0.34), (0.80, 0.30), (0.82, 0.64)])
    S(cv, slab, vgrad('#a8a49a', '#6a6660', 0.30, 0.66), bv=0.02, gl=0.3, sh=0.4)          # the lid stone, lifted on edge
    tex(cv, slab, 0.3, 40)
    S(cv, union(line([(0.86, 0.66), (0.78, 0.38)], 0.02)), '#6a4a2a', bv=0.006, sh=0.3)
    S(cv, ell(0.50, 0.74, 0.34, 0.13), vgrad('#6a5034', '#3a2818', 0.6, 0.88), bv=0.02, gl=0.1, sh=0.3)
    pit = ell(0.50, 0.74, 0.28, 0.10)
    D(cv, pit, '#1a120a', depth=-1)
    bund = ell(0.45, 0.74, 0.15, 0.065)
    S(cv, bund, vgrad('#d0aa78', '#8a6440', 0.67, 0.81), bv=0.02, gl=0.3, sh=0.3)
    cv.over('#4a2e18', lines([((0.40, 0.68), (0.38, 0.80)), ((0.50, 0.68), (0.52, 0.80))], mw(0.010, 0.004)) * bund * 0.9)
    thin(cv, line([(0.34, 0.70), (0.18, 0.62)], 0.018), '#7a5434')                          # a haft out of the bundle
    for k in range(3):
        S(cv, rot(rrect(0.62 + 0.04 * k, 0.70, 0.645 + 0.04 * k, 0.79, 0.01), -10 + 8 * k, 0.63 + 0.04 * k, 0.75), '#7a2a1a', bv=0.006, gl=0.3, sh=0.3)


@building(ERA, 'country', tod='dawn', horizon=0.56)
def hz_axe_makers_bench(cv):
    log_(cv, 0.02, 0.98, 0.62, 0.88, col='#7a5434', end=-1)
    T = lambda pts: tp(pts, 0.48, 0.56, 0.62, 18)
    axe = poly(T([(-0.46, 0.02), (-0.40, -0.14), (-0.20, -0.24), (0.10, -0.22), (0.36, -0.10), (0.56, 0.0), (0.36, 0.10), (0.10, 0.22), (-0.20, 0.24), (-0.40, 0.15)]))
    S(cv, axe, vgrad('#9a948a', '#3e3a36', 0.40, 0.72), bv=0.02, gl=0.6, sh=0.45, ol=0.65)
    for k, (u0, sgn) in enumerate(((-0.36, -1), (-0.22, 1), (-0.18, -1), (-0.02, 1), (0.02, -1), (0.16, 1), (0.20, -1), (0.34, 1), (-0.38, 1))):
        scar = poly(T([(u0 - 0.08, sgn * 0.24), (u0 + 0.10, sgn * 0.22), (u0 + 0.02, sgn * 0.02)]))
        D(cv, scar * axe, '#c8c2b6' if k % 2 else '#6a665e', gl=0.6, ol=0.5, depth=-1 if k % 3 == 0 else 1)
    cv.over('#2a2622', line(T([(-0.42, 0.0), (0.52, 0.0)]), mw(0.006, 0.002)) * axe * 0.5)
    S(cv, poly(T([(-0.46, 0.02), (-0.40, -0.14), (-0.30, -0.06), (-0.34, 0.10)])), '#d8c8a8', bv=0.01, gl=0.3, sh=0, ol=0.5)   # cortex at the butt
    rocks(cv, [(0.84, 0.60, 0.07)], col='#a8906c')
    for (x, y, s) in ((0.16, 0.64, 0.025), (0.24, 0.70, 0.02), (0.72, 0.72, 0.022), (0.34, 0.94, 0.025), (0.62, 0.95, 0.02), (0.86, 0.93, 0.022)):
        flake(cv, x, y, s, '#a89a86')


@building(ERA, 'meadow', tod='day', horizon=0.64)
def hz_tent_maker(cv):
    tufts(cv, cv.rng, -0.02, 1.02, 0.66, 1.0, 50, 0.045, '#4a7a2a')
    hide_tent(cv, 0.40, 0.90, 0.58, 0.66, flaps=True)
    smoke(cv, 0.42, 0.14, 0.03, n=4, col='#e8e4dc', a=0.6, drift=(0.03, -0.05))
    for (a, b) in (((0.68, 0.92), (0.70, 0.42)), ((0.92, 0.92), (0.94, 0.42)), ((0.66, 0.46), (0.96, 0.46)), ((0.66, 0.86), (0.96, 0.86))):
        thin(cv, line([a, b], 0.02), '#5a3a20')
    hide = blob([(0.71, 0.50), (0.82, 0.48), (0.91, 0.51), (0.92, 0.68), (0.90, 0.82), (0.82, 0.84), (0.72, 0.82), (0.70, 0.66)])
    S(cv, hide, vgrad('#e0c090', '#a88050', 0.48, 0.84), bv=0.012, gl=0.2, sh=0.25)
    cv.over('#e8dcc0', lines([((0.71, 0.52), (0.68, 0.47)), ((0.91, 0.51), (0.95, 0.47)), ((0.72, 0.80), (0.68, 0.85)), ((0.90, 0.80), (0.95, 0.85)),
                              ((0.70, 0.66), (0.67, 0.66)), ((0.92, 0.66), (0.95, 0.66))], mw(0.006, 0.002)))


@building(ERA, 'country', tod='dusk', horizon=0.66, ground='#3a3024')
def hz_spear_maker(cv):
    cv.over('#2a1e30', band(-1, 2) * 0.35)
    for x in np.arange(0.80, 0.97, 0.03):                                               # the bundle of finished shafts
        thin(cv, line([(x, 0.94), (x + 0.04, 0.10)], 0.014), '#8a6a40', sh=0.1)
    thin(cv, lines([((0.79, 0.40), (0.98, 0.40)), ((0.80, 0.74), (0.98, 0.74))], 0.012), '#c8a870', sh=0)
    S(cv, ell(0.62, 0.86, 0.26, 0.07), '#2a1610', bv=0.02, sh=0.2)
    rng = cv.rng
    coals = [(0.62 + 0.21 * (rng.random() - 0.5) * 2, 0.86 + 0.05 * (rng.random() - 0.5) * 2, 0.025, 0.014) for _ in range(24)]
    cv.over('#ff6a1a', ells(coals) * 0.9)
    cv.over('#ffd060', ells([(x, y - 0.004, r * 0.5, r * 0.4) for (x, y, r, _) in coals[::2]]) * 0.8)
    cv.glow(ell(0.62, 0.84, 0.22, 0.05), '#ff7a20', 0.08, 0.8)
    lightpool(cv, 0.60, 0.82, 0.55, '#ff8a30', 0.5)
    P = fur(cv, 0.14, 0.94, 0.56, d=1, pose='kneel', i=1)
    hx, hy = P['a1'][1]
    ux, uy = 0.70 - hx, 0.80 - hy
    a = (hx - ux * 0.45, hy - uy * 0.45)
    S(cv, line([a, (0.70, 0.80)], 0.03), vgrad('#e8c888', '#9a7040', 0.3, 0.8), bv=0.01, gl=0.5, sh=0.35)
    S(cv, line([(hx + ux * 0.72, hy + uy * 0.72), (0.71, 0.805)], 0.032), '#2a1a10', bv=0.01, gl=0.3, sh=0.1)   # the charred, hardened point
    cv.glow(ell(0.70, 0.80, 0.02, 0.015), '#ff8a30', 0.03, 0.8)
    S(cv, ells([(hx, hy, 0.03, 0.026), (P['a2'][1][0], P['a2'][1][1], 0.028, 0.024)]), '#b07a4c', bv=0.008, gl=0.3, sh=0.2)


@building(ERA, 'interior')
def hz_initiation_lodge(cv):
    cv.fill(vgrad('#3e2818', '#1a100a', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.25, 30)
    lightpool(cv, 0.95, 0.70, 0.9, '#ff9a40', 0.45)
    S(cv, ell(0.40, 1.05, 0.36, 0.20), '#7a5636', bv=0.03, gl=0.2, sh=0.3)
    P = head_side(cv, 0.40, 0.46, 0.58, d=1, skin='#c08a58', hair='#1a120c')
    dots = []
    for row, (v0, u0, u1, n) in enumerate(((0.02, 0.06, 0.30, 5), (0.10, 0.04, 0.26, 5), (0.18, 0.06, 0.24, 4), (-0.28, 0.0, 0.24, 5))):
        for k in range(n):
            dots.append(P(u0 + (u1 - u0) * k / max(1, n - 1), v0 + 0.03 * (k % 2) * 0))
    cv.over('#20242e', ells([(x, y, 0.010, 0.010) for (x, y) in dots]) * 0.9)
    cv.over('#20242e', ells([P(0.28 + 0.02 * k, 0.26 + 0.035 * k) + (0.009, 0.009) for k in range(3)]) * 0.9)
    S(cv, line([(0.70, 0.95), (0.93, 0.70)], 0.014), '#f0e6cc', bv=0.004, gl=0.5, sh=0.3)
    D(cv, ell(0.915, 0.725, 0.006, 0.006), '#3a2a1e')
    shell = ell(0.80, 0.90, 0.11, 0.07) * band(0.88, 9)
    S(cv, union(shell, ell(0.80, 0.88, 0.11, 0.03)), vgrad('#f4e8e0', '#b89a88', 0.84, 0.97), bv=0.02, gl=0.6, sh=0.3)
    D(cv, ell(0.80, 0.88, 0.09, 0.022), '#141012', depth=-1)
    cv.add('#ff9a40', blur(rect(0.5, 0.2, 1.0, 1.0), 0.15) * 0.12)


@building(ERA, 'night', tod='night', horizon=0.38, ground='#3a3028')
def hz_stone_roasting_pit(cv):
    soil(cv, 0.30, '#4a3a2a', '#2a2016', 0.25)
    S(cv, ell(0.50, 0.56, 0.46, 0.22), vgrad('#7a5a3a', '#3a2a1c', 0.34, 0.78), bv=0.02, gl=0.1, sh=0.3)   # the dug-out spoil round the pit
    pit = ell(0.50, 0.56, 0.38, 0.16)
    cv.over(rgrad(0.50, 0.58, 0.40, '#ff9a40', '#5a1a0a'), pit)                          # the glowing sand bed
    tex(cv, pit, 0.3, 50)
    sand = rgrad(0.50, 0.58, 0.40, '#ff9a40', '#5a1a0a')
    rng = cv.rng
    for (x, y, w, h) in ((0.30, 0.56, 0.15, 0.11), (0.52, 0.60, 0.17, 0.12), (0.72, 0.54, 0.14, 0.10)):
        blk = blobm(x, y - h * 0.4, w / 2, h * 0.62, rng, 0.25, 7)
        S(cv, blk, vgrad('#9a8a78', '#4a4038', y - h, y), bv=0.015, gl=0.25, sh=0.3)
        tex(cv, blk, 0.35, 60)
        cv.over(sand, blk * band(y - h * 0.15, 9))                                        # half sunk in the sand
        cv.add('#ff8a30', blk * band(y - h * 0.5, y) * 0.25)
    cv.over('#ffd060', ells([(0.5 + 0.32 * (rng.random() - 0.5) * 2, 0.56 + 0.12 * (rng.random() - 0.5) * 2, 0.008, 0.005) for _ in range(40)]) * pit * 0.8)
    thin(cv, lines([((0.36, 0.48), (0.62, 0.42)), ((0.40, 0.42), (0.66, 0.50))], 0.024), '#1e120a')
    for (x, y, s) in ((0.44, 0.49, 0.08), (0.58, 0.47, 0.10)):
        K.flame(cv, x, y, s)
    smoke(cv, 0.58, 0.26, 0.04, n=5, col='#8a8a90', a=0.4, drift=(0.02, -0.05))
    lightpool(cv, 0.5, 0.52, 0.6, '#ff8a30', 0.35)
    # one block taken out and split: the glossy, heat-treated face
    S(cv, poly([(0.08, 0.98), (0.10, 0.84), (0.26, 0.82), (0.30, 0.96)]), vgrad('#a8a29a', '#5a5450', 0.82, 0.98), bv=0.015, gl=0.3, sh=0.4)
    S(cv, poly([(0.34, 0.97), (0.36, 0.83), (0.54, 0.84), (0.52, 0.98)]), vgrad('#a8502a', '#4a1a10', 0.83, 0.98), bv=0.015, gl=0.9, sh=0.4)
    cv.add('#ffe0c0', line([(0.39, 0.86), (0.48, 0.88)], mw(0.010, 0.004)) * 0.7)


@building(ERA, 'country', tod='dusk', horizon=0.64, ground='#3a4a2a')
def hz_hilltop_beacon(cv):
    K.hills(cv, 0.62, '#6a6a8a', 0.03)
    cv.over('#e8a070', curve([(0.70, 0.66), (0.80, 0.72), (0.74, 0.80), (0.90, 0.88)], 0.012) * 0.6)
    hill = blob([(-0.10, 1.05), (-0.05, 0.80), (0.20, 0.62), (0.45, 0.50), (0.62, 0.48), (0.80, 0.56), (1.10, 0.76), (1.10, 1.05)])
    S(cv, hill, vgrad('#4a5a30', '#1e2614', 0.48, 1.0), bv=0.02, gl=0.1, sh=0.3)
    poles = [((0.60 + 0.11 * k / 4, 0.50), (0.60 - 0.01 * k / 4, 0.10)) for k in range(-4, 5)]
    m = poly([(0.47, 0.51), (0.58, 0.11), (0.63, 0.11), (0.74, 0.51)])
    S(cv, m, vgrad('#a88450', '#5a4024', 0.1, 0.52), bv=0.012, gl=0.2, sh=0.35)
    cv.over('#3a2814', lines(poles, mw(0.010, 0.004)) * m * 0.8)
    cv.over('#d8b880', lines([((0.50 + 0.03 * k, 0.48 - 0.04 * (k % 3)), (0.53 + 0.03 * k, 0.30 + 0.02 * (k % 2))) for k in range(7)], mw(0.006, 0.002)) * m * 0.5)
    P = fur(cv, 0.30, 0.64, 0.34, d=1, pose='raise', i=2)
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy + 0.02), (hx + 0.01, hy - 0.06)], 0.014), '#5a3a20')
    K.flame(cv, hx + 0.01, hy - 0.05, 0.08)
    lightpool(cv, hx, hy - 0.06, 0.25, '#ffa040', 0.35)


@building(ERA, 'country', tod='day', horizon=0.40)
def hz_drystone_builder(cv):
    rng = cv.rng
    for (y, c) in ((0.40, '#8ab05a'), (0.52, '#7aa04a')):
        cv.over(c, band(y, y + 0.12) * 0.5)
    cols = ('#a8a294', '#8a8478', '#b8b0a0', '#9a9284', '#c0b8a6')
    P = fur(cv, 0.76, 0.86, 0.58, d=-1, pose='work', i=0)                                 # the builder behind the wall
    pts = [(-0.05 + 0.08 * k, 0.56 + 0.022 * k + 0.004 * k * k * 0.4) for k in range(15)]
    for row in range(4):
        for i, (x, y) in enumerate(pts):
            if (i + row) % 1 == 0:
                c = cols[(i * 3 + row) % len(cols)]
                xx, yy = x + 0.04 * (row % 2), y - row * 0.055 + 0.12
                w = 0.05 + 0.01 * rng.random()
                S(cv, rrect(xx - w, yy - 0.03, xx + w, yy + 0.025, 0.02), vgrad(lighten(c, 0.2), darken(c, 0.25), yy - 0.03, yy + 0.025), bv=0.012, gl=0.3, sh=0.3)
    rocks(cv, [(0.10, 0.92, 0.06), (0.20, 0.95, 0.05), (0.14, 0.85, 0.05), (0.28, 0.93, 0.045), (0.04, 0.84, 0.045)], col='#a09888')
    hx, hy = P['a1'][1]
    slab = rot(rrect(hx - 0.16, hy - 0.02, hx + 0.08, hy + 0.05, 0.02), 4, hx - 0.04, hy)
    S(cv, slab, vgrad('#d8d0c0', '#8a8478', hy - 0.02, hy + 0.05), bv=0.012, gl=0.3, sh=0.45)
    S(cv, ells([P['a1'][1] + (0.022, 0.02), P['a2'][1] + (0.022, 0.02)]), SKINS[3], bv=0.006, gl=0.3, sh=0.2)


@building(ERA, 'steppe', tod='day', horizon=0.62, ground='#b8a862')
def hz_dart_range(cv):
    tufts(cv, cv.rng, -0.02, 1.02, 0.64, 1.0, 40, 0.04, '#8a7a3a')
    thin(cv, line([(0.84, 0.92), (0.84, 0.42)], 0.02), '#5a3a20')
    tg = ell(0.84, 0.46, 0.065, 0.11)
    S(cv, tg, vgrad('#e8d080', '#a88a40', 0.35, 0.57), bv=0.015, gl=0.3, sh=0.3)
    cv.over('#8a7030', lines([((0.80, y), (0.88, y + 0.02)) for y in (0.40, 0.48)], mw(0.008, 0.003)) * tg)
    thin(cv, line([(0.70, 0.40), (0.84, 0.46)], 0.012), '#7a5434', sh=0.1)
    P = figure(cv, 0.30, 0.94, 0.62, d=1, pose=THROW, coat='#7a5636', legs='#5a4030', skin='#a8744a', hat='hair')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx - 0.12, hy + 0.04)], 0.016), '#5a3a20')                 # the spear-thrower
    a, b = (hx - 0.13, hy + 0.05), (hx + 0.52, hy - 0.06)
    thin(cv, line([a, b], 0.012), '#a8804a', sh=0.1)
    S(cv, poly([(b[0] + 0.05, b[1] - 0.01), (b[0], b[1] - 0.016), (b[0], b[1] + 0.016)]), '#8a8478', bv=0.004, gl=0.5, sh=0.1)
    cv.over('#c8402a', polys([[(a[0], a[1]), (a[0] + 0.05, a[1] - 0.02), (a[0] + 0.04, a[1])], [(a[0], a[1]), (a[0] + 0.05, a[1] + 0.02), (a[0] + 0.04, a[1])]]))


@building(ERA, 'forest', tod='day', horizon=0.36)
def hz_swidden_field(cv):
    rng = cv.rng
    for x in np.arange(-0.04, 1.06, 0.09):
        K.tree(cv, x, 0.46 + 0.02 * rng.random(), 0.20, kind='round', leaf='#2f6a2c')
    clr = blob([(-0.10, 0.56), (0.30, 0.48), (0.70, 0.48), (1.10, 0.56), (1.10, 0.92), (0.50, 0.98), (-0.10, 0.92)])
    cv.over(vgrad('#4a4440', '#1e1a18', 0.48, 0.98), clr)
    tex(cv, clr, 0.35, 40)
    cv.over('#a8a29a', ells([(rng.random(), 0.52 + 0.4 * rng.random(), 0.02, 0.006) for _ in range(30)]) * clr * 0.5)
    for (x, y, w, h) in ((0.18, 0.66, 0.05, 0.08), (0.42, 0.60, 0.04, 0.06), (0.80, 0.70, 0.055, 0.09), (0.64, 0.58, 0.035, 0.05)):
        S(cv, union(rect(x - w / 2, y - h, x + w / 2, y), ell(x, y - h, w / 2, w * 0.2)), vgrad('#3a2a20', '#0e0a08', y - h, y), bv=0.008, gl=0.2, sh=0.3)
    sprouts = [(0.12 + 0.09 * i + 0.03 * (j % 2), 0.74 + 0.07 * j) for i in range(9) for j in range(3)]
    for (x, y) in sprouts:
        S(cv, union(rot(ell(x - 0.012, y - 0.012, 0.014, 0.006), 30, x, y), rot(ell(x + 0.012, y - 0.012, 0.014, 0.006), -30, x, y)), '#5ac83a', bv=0.003, gl=0.4, sh=0.1, ol=0.4)
    smoke(cv, 0.60, 0.40, 0.04, n=6, col='#c8c4bc', a=0.55, drift=(0.02, -0.06))
    cv.glow(ell(0.60, 0.48, 0.02, 0.01), '#ff7a20', 0.03, 0.7)
    for (x, s) in ((0.0, 0.30), (0.98, 0.28)):
        K.tree(cv, x, 1.02, s, kind='round', leaf='#3a7a30')


@building(ERA, 'interior')
def hz_obsidian_workshop(cv):
    cv.fill('#c8a860')
    m = band(-1, 2)
    cv.over('#a88840', union(*[rect(x, y, x + 0.06, y + 0.03) for x in np.arange(-0.02, 1.0, 0.12) for y in np.arange(0.0, 1.0, 0.06)]) * 0.5)
    cv.over('#a88840', union(*[rect(x + 0.06, y + 0.03, x + 0.12, y + 0.06) for x in np.arange(-0.02, 1.0, 0.12) for y in np.arange(0.0, 1.0, 0.06)]) * 0.5)
    tex(cv, m, 0.15, 40)
    for k in range(5):                                                                  # the blades, laid out in a fan
        ang = 8 + 17 * k
        bx, by = 0.44 + 0.035 * k, 0.88
        L, w = 0.44, 0.045
        bl = rot(poly([(bx, by), (bx + L * 0.12, by - w / 2), (bx + L * 0.85, by - w * 0.35), (bx + L, by), (bx + L * 0.12, by + w / 2)]), ang, bx, by)
        S(cv, bl, '#14141c', bv=0.008, gl=0.95, sh=0.35, ol=0.6)
        cv.add('#9ab0d0', rot(line([(bx + L * 0.1, by - w * 0.12), (bx + L * 0.86, by - w * 0.1)], mw(0.007, 0.0025)), ang, bx, by) * 0.55)
    core = poly([(0.10, 0.84), (0.14, 0.46), (0.22, 0.40), (0.34, 0.42), (0.40, 0.50), (0.36, 0.84), (0.24, 0.90)])
    S(cv, core, hgrad('#3a3a48', '#0a0a10', 0.10, 0.40), bv=0.02, gl=0.9, sh=0.4)
    cv.add('#a8b8d8', lines([((0.16 + 0.05 * k, 0.48), (0.15 + 0.05 * k, 0.84)) for k in range(5)], mw(0.006, 0.002)) * core * 0.4)
    cv.add('#ffffff', line([(0.17, 0.52), (0.17, 0.70)], mw(0.012, 0.004)) * 0.6)


@building(ERA, 'country', tod='day', horizon=0.66)
def hz_chiefs_storehouse(cv):
    for x in (0.26, 0.42, 0.58, 0.74):
        S(cv, rect(x - 0.02, 0.56, x + 0.02, 0.92), vgrad('#6a4a2a', '#3a2614', 0.56, 0.92), bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(0.18, 0.54, 0.82, 0.59), '#7a5434', bv=0.008, gl=0.3, sh=0.4)
    walls = rect(0.26, 0.34, 0.74, 0.55)
    S(cv, walls, vgrad('#c8a868', '#8a6a3a', 0.34, 0.55), bv=0.01, gl=0.2, sh=0.3)
    cv.over('#6a5028', lines([((x, 0.34), (x, 0.55)) for x in np.arange(0.28, 0.74, 0.025)], mw(0.005, 0.002)) * walls * 0.6)
    D(cv, rect(0.44, 0.40, 0.56, 0.55), '#2a1a10', depth=-1)
    roof = poly([(0.12, 0.38), (0.50, 0.08), (0.88, 0.38)])
    S(cv, roof, vgrad('#d8b868', '#9a7a3a', 0.08, 0.38), bv=0.012, gl=0.2, sh=0.4)
    cv.over('#8a6a30', lines([((0.50, 0.08), (0.12 + 0.76 * t, 0.38)) for t in np.linspace(0.05, 0.95, 14)], mw(0.005, 0.002)) * roof * 0.5)
    for (x, c) in ((0.26, '#9a6a3a'), (0.36, '#b8904a'), (0.66, '#9a6a3a'), (0.76, '#c8a050')):
        basket(cv, x, 0.545, 0.09, 0.06, col=c, heap='#8a5a34' if c == '#9a6a3a' else '#e8c860')
    thin(cv, line([(0.60, 0.92), (0.66, 0.56)], 0.03), '#6a4a2a')
    cv.over('#3a2414', lines([((0.60 + 0.06 * t - 0.012, 0.92 - 0.36 * t), (0.60 + 0.06 * t + 0.012, 0.92 - 0.36 * t)) for t in np.linspace(0.1, 0.9, 6)], mw(0.008, 0.003)))
    staff_post(cv, 0.88, 0.42, 0.94, 0.035, col='#4a2a14')


@building(ERA, 'coast', tod='day', horizon=0.40, water='#2aa0b0')
def hz_sennit_braider(cv):
    soil(cv, 0.58, '#ecd8a8', '#c8a870', 0.15)
    palm_tree(cv, 0.08, 0.62, 0.50, lean=0.08, col='#3a8a3a')
    S(cv, line([(-0.04, 0.88), (1.04, 0.76)], 0.07), vgrad('#a8804a', '#5a3a1e', 0.72, 0.92), bv=0.02, gl=0.3, sh=0.4)
    for x in (0.18, 0.46, 0.76):
        y = 0.88 - (x + 0.04) * 0.111
        cv.over('#6a4a24', lines([((x + k * 0.012, y - 0.04), (x + k * 0.012 + 0.006, y + 0.04)) for k in range(5)], mw(0.006, 0.002)) * 0.9)
    for k in range(4):                                                                   # coils of finished cord
        S(cv, ring(0.80, 0.68, 0.12 - 0.024 * k, 0.05 - 0.01 * k, mw(0.016, 0.006)), '#8a5a2a', bv=0.004, gl=0.3, sh=0.2)
    thin(cv, curve([(0.92, 0.48), (0.96, 0.58), (0.90, 0.66)], 0.016), '#9a6a34', sh=0.1)
    P = figure(cv, 0.24, 0.90, 0.64, d=1, pose='sit', coat='#c8a870', legs='#7a5034', skin='#8a5a38', hat='hair')
    hx, hy = P['a1'][1]
    for k in range(8):                                                                   # the three-strand braid running to the coil
        t = k / 7
        x, y = hx + 0.03 + (0.86 - hx) * t * 0.9, hy + (0.60 - hy) * t
        S(cv, rot(ell(x, y, 0.028, 0.016), 35 * (-1) ** k, x, y), '#9a6a34', bv=0.006, gl=0.35, sh=0.25)
    for k in (-1, 0, 1):                                                                 # loose coconut-husk fibre
        thin(cv, curve([(hx, hy - 0.01), (hx + 0.02 + 0.04 * k, hy - 0.14), (hx + 0.08 + 0.10 * k, hy - 0.30)], 0.010), '#c8985a', sh=0)
    S(cv, ells([(hx, hy, 0.025, 0.022), (P['a2'][1][0], P['a2'][1][1], 0.025, 0.022)]), '#9a6a44', bv=0.006, gl=0.3, sh=0.2)



@building(ERA, 'country', tod='dusk', horizon=0.62)
def hz_ransom_hut(cv):
    brush_hut(cv, 0.26, 0.90, 0.56, 0.58, col='#8a6a40')
    D(cv, ell(0.33, 0.90, 0.08, 0.26) * band(-9, 0.90), '#140e08', depth=-1)
    P = figure(cv, 0.42, 0.93, 0.46, d=1, pose=BOUND, coat='#6a5a4a', legs='#4a3a30', skin='#9a6a44', hat='hair')
    hx, hy = P['a1'][1]
    S(cv, ring(hx, hy, 0.022, 0.016, mw(0.012, 0.005)), '#d8c090', bv=0.003, gl=0.3, sh=0.1)
    thin(cv, curve([(hx, hy + 0.01), (0.38, 0.80), (0.33, 0.74)], 0.008), '#d8c090', sh=0)
    Q = figure(cv, 0.80, 0.93, 0.50, d=-1, pose='offer', coat='#8a5a3a', legs='#5a4030', skin='#b07a4c', hat='hair')
    qx, qy = Q['a1'][1]
    S(cv, ell(qx - 0.03, qy - 0.03, 0.08, 0.05), vgrad('#d8b080', '#8a6440', qy - 0.08, qy), bv=0.012, gl=0.3, sh=0.3)
    cv.over('#4a2e18', line([(qx - 0.03, qy - 0.08), (qx - 0.03, qy + 0.02)], mw(0.008, 0.003)))
    cv.over('#e8e0c8', ells([(qx - 0.10 + 0.018 * k, qy + 0.02 + 0.012 * math.sin(k), 0.008, 0.008) for k in range(8)]))


@building(ERA, 'interior')
def hz_weapon_store(cv):
    cv.fill(vgrad('#ffe8b0', '#c89858', 0.0, 0.8))
    for x in np.arange(-0.02, 1.04, 0.085):                                              # the palisade from inside
        S(cv, poly([(x, 0.80), (x, 0.10), (x + 0.0375, 0.04), (x + 0.075, 0.10), (x + 0.075, 0.80)]), hgrad('#8a6440', '#4a3420', x, x + 0.075), bv=0.012, gl=0.2, sh=0.3)
    soil(cv, 0.78, '#6a5038', '#3a2a1c', 0.2)
    for x in (0.10, 0.90):
        S(cv, rect(x - 0.025, 0.24, x + 0.025, 0.90), '#5a3a1e', bv=0.008, gl=0.2, sh=0.35)
    for y in (0.30, 0.68):
        S(cv, rect(0.04, y - 0.018, 0.96, y + 0.018), '#6a4424', bv=0.008, gl=0.3, sh=0.35)
    for x in (0.18, 0.26, 0.34):                                                         # spears
        thin(cv, line([(x - 0.03, 0.92), (x + 0.02, 0.14)], 0.016), '#8a6438')
        S(cv, poly([(x + 0.02, 0.06), (x + 0.004, 0.15), (x + 0.036, 0.15)]), '#8a8478', bv=0.004, gl=0.5, sh=0.2)
    for x in (0.70, 0.78, 0.86):                                                         # clubs
        S(cv, union(line([(x, 0.92), (x + 0.03, 0.56)], 0.022), ell(x + 0.032, 0.54, 0.035, 0.045)), vgrad('#7a5030', '#3a2414', 0.5, 0.92), bv=0.01, gl=0.3, sh=0.3)
    sh_ = ell(0.53, 0.52, 0.14, 0.21)
    S(cv, sh_, vgrad('#d8b080', '#8a6440', 0.31, 0.73), bv=0.02, gl=0.3, sh=0.4)
    cv.over('#8a2a1a', lines([((0.43, 0.40), (0.48, 0.46)), ((0.48, 0.46), (0.53, 0.40)), ((0.53, 0.40), (0.58, 0.46)), ((0.58, 0.46), (0.63, 0.40)),
                              ((0.43, 0.58), (0.48, 0.64)), ((0.48, 0.64), (0.53, 0.58)), ((0.53, 0.58), (0.58, 0.64)), ((0.58, 0.64), (0.63, 0.58))], mw(0.016, 0.006)) * sh_)
    cv.over('#1e140c', ring(0.53, 0.52, 0.13, 0.20, mw(0.010, 0.004)) * 0.6)


@building(ERA, 'night', tod='night', horizon=0.56, ground='#2a2218')
def hz_trance_dance_circle(cv):
    lightpool(cv, 0.5, 0.74, 0.70, '#ff8a30', 0.55)
    for (x, b, s, d) in ((0.30, 0.70, 0.34, 1), (0.70, 0.70, 0.34, -1), (0.16, 0.84, 0.44, 1), (0.84, 0.84, 0.44, -1)):
        figure(cv, x, b, s, d=d, pose=DANCE, coat='#3a2618', legs='#2a1a10', skin='#4a2e1c', hat='hair')
    campfire(cv, 0.50, 0.80, 0.10, smoke_=False, glow=0.5)
    for (x, d) in ((0.08, 1), (0.36, 1), (0.64, -1), (0.92, -1)):
        P = figure(cv, x, 1.03, 0.30, d=d, pose='sit', coat='#2a1c12', legs='#1e140c', skin='#3a2416', hat='hair')
        hx, hy = P['a1'][1]
        cv.add('#ffd080', ell(hx, hy, 0.02, 0.02) * 0.4)


@building(ERA, 'meadow', tod='day', horizon=0.60, ground='#a8a050')
def hz_fodder_store(cv):
    tufts(cv, cv.rng, -0.02, 1.02, 0.62, 1.0, 40, 0.04, '#7a7a2a')
    thin(cv, line([(0.30, 0.94), (0.30, 0.08)], 0.02), '#5a3a20')
    stack = blob([(0.06, 0.92), (0.12, 0.62), (0.22, 0.30), (0.30, 0.16), (0.38, 0.30), (0.48, 0.62), (0.54, 0.92)])
    S(cv, stack, vgrad('#e8cc70', '#9a7a34', 0.16, 0.92), bv=0.03, gl=0.2, sh=0.4)
    cv.over('#a88a3a', lines([((0.30, 0.18), (0.06 + 0.48 * t, 0.92)) for t in np.linspace(0.05, 0.95, 16)], mw(0.005, 0.002)) * stack * 0.5)
    for (x, y) in ((0.20, 0.50), (0.40, 0.60), (0.28, 0.76), (0.44, 0.84), (0.14, 0.80)):
        S(cv, blobm(x, y, 0.045, 0.03, cv.rng, 0.4, 8), '#5a8a2a', bv=0.01, gl=0.2, sh=0.2)
    for x in (0.64, 0.94):
        thin(cv, line([(x, 0.94), (x, 0.30)], 0.022), '#5a3a20')
    for y in (0.34, 0.58):
        thin(cv, line([(0.60, y), (0.98, y)], 0.016), '#6a4424')
        for x in (0.70, 0.79, 0.88):
            thin(cv, line([(x, y), (x, y + 0.04)], 0.006), '#c8a870', sh=0)
            S(cv, blobm(x, y + 0.11, 0.045, 0.08, cv.rng, 0.35, 9), vgrad('#8aa040', '#5a6a2a', y, y + 0.2), bv=0.012, gl=0.2, sh=0.3)
            cv.over('#c8a040', ells([(x + 0.03 * (cv.rng.random() - 0.5), y + 0.07 + 0.08 * cv.rng.random(), 0.010, 0.008) for _ in range(4)]) * 0.8)


# ===================================================================================== National Wonders
def _assembly_splash(cv):
    """A great open meeting ground under old shade trees: chiefs seated in a wide circle on stools and mats, feathered
    cloaks and staffs, a speaker standing in the middle, smoke from cooking fires beyond."""
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.50, clouds=0.3)
    K.hills(cv, 0.48, '#9aaab0', 0.02)
    K.land(cv, '#c0a868', horizon=0.50, haze_col='#bfe0f5', haze=0.35)
    for (x, w, h) in ((-0.18, 0.10, 0.07), (0.02, 0.08, 0.06), (0.98, 0.09, 0.06), (1.16, 0.10, 0.07)):
        brush_hut(cv, x, 0.52, w, h, col='#9a8058')
        smoke(cv, x + 0.05, 0.40, 0.03, n=5, col='#e0dcd4', a=0.5, drift=(0.02, -0.06))
    for (x, b, h, w) in ((0.004, 0.86, 0.62, 0.56), (1.10, 0.84, 0.58, 0.52), (0.50, 0.58, 0.40, 0.56)):
        cv.mul(blur(ell(x, b + 0.02, w * 0.6, 0.05), 0.03), 0.6)
        spread_tree(cv, x, b, h, w, col='#4a7a34', trunk='#5a4030')
    cx, cy, rx, ry = 0.50, 0.78, 0.54, 0.12
    seats = []
    for k in range(14):
        a = 2 * math.pi * k / 14 + 0.1
        seats.append((math.sin(a), cx + math.cos(a) * rx, cy + math.sin(a) * ry))

    def chief(x, y, sn, k):
        s = 0.17 + 0.07 * (sn + 1) / 2
        d = 1 if x < cx else -1
        S(cv, ell(x, y + 0.004, s * 0.45, s * 0.08), '#d8c080', bv=0.004, gl=0.2, sh=0.2)
        S(cv, rect(x - s * 0.16, y - s * 0.20, x + s * 0.16, y), '#5a3418', bv=0.004, gl=0.3, sh=0.3)
        coat = ('#c83a24', '#8a5a34', '#d8a030', '#6a4a30')[k % 4]
        figure(cv, x - d * s * 0.02, y - s * 0.12, s, d=d, pose='sit', coat=coat, legs='#4a3020', skin=SKINS[2 + k % 3], hat='hair')
        if k % 3 == 0:
            thin(cv, line([(x + d * s * 0.22, y), (x + d * s * 0.26, y - s * 1.05)], max(0.004, s * 0.03)), '#4a2a14', sh=0.1)
    for (sn, x, y) in sorted(seats, key=lambda t: t[0]):
        if sn < 0:
            chief(x, y, sn, int(x * 37))
    P = figure(cv, cx, cy + 0.06, 0.30, d=1, pose='both', coat='#c83a24', legs='#4a3020', skin=SKINS[3], hat='hair')   # the speaker
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy + 0.10), (hx + 0.01, hy - 0.10)], 0.007), '#4a2a14', sh=0.1)          # the speaker's staff
    cv.over('#f4c838', ells([(hx + 0.01, hy - 0.105, 0.012, 0.012), (hx + 0.006, hy - 0.08, 0.008, 0.008)]))
    for (sn, x, y) in sorted(seats, key=lambda t: t[0]):
        if sn >= 0:
            chief(x, y, sn, int(x * 37))


@wonder(ERA, 'interior', national=True, people='none')
def hz_assembly_of_chiefs(cv):
    if not ICON:
        _assembly_splash(cv)
        return
    cv.fill(vgrad('#4a3020', '#1e140c', 0.0, 0.8))
    tex(cv, band(-1, 2), 0.25, 30)
    lightpool(cv, 0.5, 0.55, 0.6, '#ffc880', 0.35)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.03, 0.0, x + 0.03, 0.80), '#3a2414', bv=0.01, sh=0.3)
    mat = poly([(0.10, 0.72), (0.90, 0.72), (0.98, 0.96), (0.02, 0.96)])
    S(cv, mat, vgrad('#e0c88a', '#a88a50', 0.72, 0.96), bv=0.01, gl=0.2, sh=0.3)
    cv.over('#9a7a40', union(lines([((0.10 + 0.8 * t, 0.72), (0.02 + 0.96 * t, 0.96)) for t in np.linspace(0, 1, 14)], mw(0.006, 0.002)),
                             lines([((0.05, y), (0.95, y)) for y in (0.78, 0.84, 0.90)], mw(0.006, 0.002))) * mat * 0.6)
    S(cv, rrect(0.26, 0.82, 0.74, 0.88, 0.02), hgrad('#7a4a24', '#3a2010', 0.26, 0.74), bv=0.012, gl=0.3, sh=0.4)   # the stool's foot
    sup = poly([(0.34, 0.82), (0.40, 0.70), (0.38, 0.58), (0.62, 0.58), (0.60, 0.70), (0.66, 0.82)])
    S(cv, sup, hgrad('#8a5a2a', '#3a2010', 0.34, 0.66), bv=0.015, gl=0.35, sh=0.35)
    D(cv, union(ell(0.45, 0.70, 0.025, 0.06), ell(0.55, 0.70, 0.025, 0.06)), '#1e1008', depth=-1)   # carved openings
    seat = poly([(0.10, 0.44), (0.20, 0.52), (0.50, 0.555), (0.80, 0.52), (0.90, 0.44), (0.92, 0.50), (0.80, 0.60), (0.50, 0.62), (0.20, 0.60), (0.08, 0.50)])
    S(cv, seat, vgrad('#a06a34', '#4a2812', 0.44, 0.62), bv=0.015, gl=0.5, sh=0.4)
    cv.over('#2a1608', lines([((0.20 + 0.06 * k, 0.58), (0.22 + 0.06 * k, 0.61)) for k in range(11)], mw(0.006, 0.002)) * seat * 0.7)
    cloak = union(ell(0.52, 0.50, 0.30, 0.34) * band(0.50, 9), rect(0.30, 0.44, 0.74, 0.52))      # the feather cape spread over the seat
    cloak = sub(cloak, ell(0.52, 0.47, 0.07, 0.04))
    S(cv, cloak, vgrad('#e8402a', '#8a1a10', 0.44, 0.84), bv=0.02, gl=0.35, sh=0.45)
    hem = sub(ell(0.52, 0.50, 0.30, 0.34), ell(0.52, 0.50, 0.25, 0.29)) * band(0.50, 9)
    cv.over('#f4c838', union(hem, rect(0.30, 0.44, 0.74, 0.475), sub(ell(0.52, 0.64, 0.12, 0.10), ell(0.52, 0.60, 0.11, 0.09)) * band(0.62, 9)) * cloak)
    cv.over('#7a1208', union(*[arc(0.30 + 0.04 * i, 0.52 + 0.05 * j + 0.02 * (i % 2), 0.02, 0.016, 0, 180, mw(0.006, 0.002)) for i in range(12) for j in range(6)]) * cloak * 0.45)


def _hostage_splash(cv):
    """Two bands meeting at a shallow river ford under a grey sky: elders on each bank, young people crossing the
    water between them as pledges, gifts of hides and shell strings laid on the stones."""
    rng = cv.rng
    K.sky(cv, 'storm', horizon=0.44, clouds=0.55)
    K.hills(cv, 0.42, '#6a7a72', 0.03)
    K.land(cv, '#6a8a4a', horizon=0.44, haze_col='#9aa4ac', haze=0.45)
    riv = poly([(0.38, 0.44), (0.62, 0.44), (0.90, 1.02), (0.10, 1.02)])
    water(cv, riv, '#a8b8c0', '#5a7a8a', 0.44, 1.0, n=30, a=0.5)
    rocks(cv, [(0.30 + 0.40 * rng.random(), 0.60 + 0.36 * rng.random(), 0.012 + 0.02 * rng.random()) for _ in range(22)], col='#8a8a80')
    for (x0, x1) in ((XL, 0.14), (0.86, XR)):
        tufts(cv, rng, x0, x1, 0.50, 1.0, 40, 0.04, '#4a6a2a')
    for (x, d, i) in ((-0.20, 1, 0), (-0.08, 1, 2), (0.04, 1, 4)):
        fur(cv, x, 0.84 + 0.02 * i / 2, 0.30, d=d, pose='stand', i=i, hat='hood')
    for (x, d, i) in ((0.96, -1, 1), (1.08, -1, 3), (1.20, -1, 0)):
        fur(cv, x, 0.84 + 0.02 * (i % 2), 0.30, d=d, pose='stand', i=i, hat='hood')
    for (x, y, d, i) in ((0.38, 0.80, 1, 3), (0.62, 0.74, -1, 1)):                      # the pledges wading across
        fur(cv, x, y, 0.22, d=d, pose='walk', i=i)
        cv.over('#7a98a8', blur(rect(x - 0.06, y - 0.05, x + 0.06, y + 0.02), 0.004) * 0.85)
        cv.add('#ffffff', line([(x - 0.05, y - 0.05), (x + 0.05, y - 0.05)], 0.003) * 0.6)
    for (x, y) in ((0.16, 0.92), (0.84, 0.92)):                                          # gifts on the stones
        S(cv, ell(x, y + 0.02, 0.07, 0.03), '#9a9284', bv=0.008, gl=0.3, sh=0.3)
        S(cv, ell(x - 0.01, y - 0.01, 0.05, 0.03), vgrad('#d8b080', '#8a6440', y - 0.04, y + 0.02), bv=0.008, gl=0.3, sh=0.3)
        cv.over('#f4ecdc', ells([(x - 0.05 + 0.012 * k, y + 0.025 + 0.004 * (k % 2), 0.005, 0.004) for k in range(9)]))


@wonder(ERA, 'country', tod='day', horizon=0.40, national=True, people='none')
def hz_hostage_exchange(cv):
    if not ICON:
        _hostage_splash(cv)
        return
    st = poly([(0.44, 0.40), (0.56, 0.40), (0.68, 1.02), (0.34, 1.02)])
    water(cv, st, '#8ac0e0', '#3a7aa8', 0.40, 1.0, n=10, a=0.5)
    cv.over('#6a8a3a', blur(union(line([(0.44, 0.40), (0.34, 1.02)], 0.02), line([(0.56, 0.40), (0.68, 1.02)], 0.02)), 0.01) * 0.6)
    for side in (1, -1):
        fur(cv, 0.5 - side * 0.40, 0.70, 0.32, d=side, pose='stand', i=0 if side > 0 else 2, hat='hood')
        A = fur(cv, 0.5 - side * 0.33, 0.90, 0.50, d=side, pose=LEAD, i=3 if side > 0 else 4)
        hx, hy = A['a1'][1]
        figure(cv, hx + side * 0.04, 0.93, 0.27, d=side, pose=CHILD, coat='#d8b080' if side > 0 else '#b89870', legs='#8a6a4a', skin=SKINS[1], hat='hair')


def _beast_splash(cv):
    """A long timber lodge at the edge of a cold steppe, great tusked beasts and their keepers in a fenced yard, a herder
    with a goad leading one to water, snowy mountains far off."""
    rng = cv.rng
    K.sky(cv, 'arctic', horizon=0.50, clouds=0.25)
    K.mountains(cv, 0.50, '#a8b8cc', n=6, height=0.20, snow=True)
    K.land(cv, '#b0a676', horizon=0.50, haze_col='#e6f3fa', haze=0.35)
    tufts(cv, rng, XL, XR, 0.52, 1.0, 90, 0.035, '#8a8050')
    roof = poly([(-0.30, 0.60), (-0.18, 0.40), (0.66, 0.40), (0.78, 0.60)])
    S(cv, rect(-0.26, 0.56, 0.74, 0.68), vgrad('#a88a64', '#6a5034', 0.56, 0.68), bv=0.006, gl=0.1, sh=0.3)
    cv.over('#4a2e14', lines([((x, 0.56), (x, 0.68)) for x in np.arange(-0.25, 0.74, 0.03)], 0.002) * 0.6)
    D(cv, rect(0.20, 0.60, 0.28, 0.68), '#20140a', depth=-1)
    S(cv, roof, vgrad('#c8a868', '#8a6a3a', 0.40, 0.60), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#7a5a2a', lines([((x, 0.40), (x + (x - 0.24) * 0.12, 0.60)) for x in np.arange(-0.24, 0.72, 0.025)], 0.0015) * roof * 0.5)
    smoke(cv, 0.40, 0.30, 0.03, n=5, col='#e8e4dc', a=0.5, drift=(0.03, -0.05))
    mammoth(cv, -0.06, 0.82, 0.22, d=1, col='#6a4026')
    mammoth(cv, 0.36, 0.80, 0.20, d=-1, col='#5a3a24')
    for (x, d, i) in ((0.12, -1, 0), (0.52, 1, 2)):
        P = fur(cv, x, 0.83, 0.22, d=d, pose='hold', i=i, hat='hood')
        hx, hy = P['a1'][1]
        thin(cv, line([(hx, hy), (hx + d * 0.06, hy - 0.08)], 0.004), '#5a3a20', sh=0)
    posts = [(x, 0.86) for x in np.arange(-0.26, 0.70, 0.06)]
    thin(cv, lines([((x, y), (x, y - 0.12)) for (x, y) in posts], 0.008), '#5a3a20')
    thin(cv, lines([((-0.27, 0.78), (0.70, 0.78)), ((-0.27, 0.82), (0.70, 0.82))], 0.006), '#6a4424')
    pool = blob([(0.86, 0.86), (1.04, 0.83), (XR, 0.84), (XR, 0.96), (1.06, 0.97), (0.90, 0.93)])
    water(cv, pool, '#c8dce8', '#7aa0b8', 0.83, 0.97, n=8, a=0.5)
    cv.over('#f4f8fc', blur(band(0.88, 1.02), 0.02) * 0.2)
    mammoth(cv, 0.84, 0.98, 0.34, d=1, col='#6a4026')                                   # led down to the water
    P = fur(cv, 1.12, 0.96, 0.28, d=-1, pose='hold', i=1, hat='hood')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx - 0.10, hy - 0.06)], 0.005), '#5a3a20', sh=0)


@wonder(ERA, 'steppe', tod='day', horizon=0.58, ground='#a8a060', national=True, people='none')
def hz_beast_masters_lodge(cv):
    if not ICON:
        _beast_splash(cv)
        return
    roof = poly([(-0.04, 0.46), (0.10, 0.22), (0.90, 0.22), (1.04, 0.46)])
    S(cv, rect(0.0, 0.42, 1.0, 0.64), vgrad('#c8aa80', '#8a7050', 0.42, 0.64), bv=0.006, gl=0.1, sh=0.3)
    cv.over('#4a2e14', lines([((x, 0.42), (x, 0.64)) for x in np.arange(0.02, 1.0, 0.04)], mw(0.006, 0.002)) * 0.6)
    D(cv, rect(0.84, 0.48, 0.94, 0.64), '#20140a', depth=-1)
    S(cv, roof, vgrad('#c8a868', '#8a6a3a', 0.22, 0.46), bv=0.01, gl=0.2, sh=0.4)
    cv.over('#7a5a2a', lines([((x, 0.22), (x + (x - 0.5) * 0.2, 0.46)) for x in np.arange(0.06, 0.96, 0.035)], mw(0.005, 0.002)) * roof * 0.5)
    for x in (0.12, 0.88):
        S(cv, line([(x - 0.04, 0.15), (x + 0.04, 0.25)], 0.016), '#5a3a20', bv=0.004, sh=0.2)
        S(cv, line([(x + 0.04, 0.15), (x - 0.04, 0.25)], 0.016), '#5a3a20', bv=0.004, sh=0.2)
    P = mammoth(cv, 0.38, 0.97, 0.58, d=1, col='#5a3420')
    nx, ny = P(0.14, 0.97)
    R = figure(cv, nx, ny + 0.02, 0.26, d=1, pose='sit', coat='#8a5a34', legs='#5a3a20', skin='#a8744a', hat='hair')
    hx, hy = R['a1'][1]
    thin(cv, line([(hx - 0.02, hy - 0.04), (hx + 0.14, hy + 0.10)], 0.012), '#6a4424')


# ===================================================================================== World Wonders
def hyoid(cv, cx, cy, s, col=BONE, ang=0.0):
    """The U-shaped hyoid bone (front view): a curved body with two greater horns."""
    m = union(arc(cx, cy - s * 0.10, s * 0.50, s * 0.42, 15, 165, s * 0.14), ell(cx - s * 0.48, cy - s * 0.02, s * 0.08, s * 0.06),
              ell(cx + s * 0.48, cy - s * 0.02, s * 0.08, s * 0.06), ell(cx, cy + s * 0.31, s * 0.16, s * 0.08))
    if ang:
        m = rot(m, ang, cx, cy)
    S(cv, m, vgrad('#fffaf0', darken(col, 0.25), cy - s * 0.2, cy + s * 0.4), bv=s * 0.06, gl=0.5, sh=0.4, ol=0.6)
    return m


@wonder(ERA, 'mountain', tod='day', horizon=0.40, people='none', clouds=0.2)
def hz_kebara_cave(cv):
    rng = cv.rng
    LIME = '#d8ccb0'
    if ICON:
        ridge(cv, [(XL, 0.34), (0.40, 0.28), (0.70, 0.30), (XR, 0.26)], '#8aa86a', y_bottom=1.05)
        rock = blob([(0.04, 0.80), (0.08, 0.34), (0.30, 0.22), (0.62, 0.20), (0.92, 0.30), (0.96, 0.80)])
        S(cv, rock, vgrad(lighten(LIME, 0.06), darken(LIME, 0.3), 0.2, 0.8), bv=0.03, gl=0.2, sh=0.35)
        tex(cv, rock, 0.35, 30)
        cv.over(darken(LIME, 0.35), lines([((0.06, y), (0.96, y - 0.02)) for y in (0.34, 0.44)], mw(0.006, 0.002)) * rock * 0.4)
        mo = blob([(0.14, 0.74), (0.16, 0.50), (0.28, 0.36), (0.46, 0.33), (0.60, 0.40), (0.66, 0.56), (0.64, 0.74)])
        cv.over(vgrad('#3a2414', '#120a06', 0.34, 0.76), mo)
        cv.add('#ff9a40', blur(ell(0.40, 0.72, 0.12, 0.05), 0.03) * mo * 0.5)
        soil(cv, 0.74, '#6a9a3a', '#3a5a20', 0.2)
        for (x, r) in ((0.08, 0.06), (0.92, 0.07), (0.18, 0.04)):
            S(cv, blobm(x, 0.76, r, r * 0.7, rng, 0.3, 8), '#4a7a2a', bv=0.01, gl=0.2, sh=0.3)
        hyoid(cv, 0.70, 0.80, 0.38, ang=8)
        return
    # the splash: Kebara's mouth high on the Carmel escarpment; the coastal plain and the sea far below on the right
    K.sky(cv, 'day', horizon=0.46, clouds=0.25)
    cv.over(vgrad('#c4d8e4', '#9ab8cc', 0.44, 0.49), band(0.44, 0.49))                   # the sea
    cv.over(vgrad('#b8b47a', '#8a9a58', 0.49, 1.0), band(0.49, 1.02))                   # the coastal plain far below
    for _ in range(90):
        x, y = 0.6 + 0.7 * rng.random(), 0.50 + 0.45 * rng.random()
        cv.over('#6a7a40', ell(x, y, 0.006 + 0.012 * (y - 0.48), 0.003 + 0.004 * (y - 0.48)) * 0.7)
    rock = blob([(XL, 1.05), (XL, -0.10), (0.95, -0.10), (1.00, 0.20), (0.96, 0.46), (1.02, 0.70), (0.98, 1.05)])
    S(cv, rock, hgrad('#e4d8bc', '#9a8e74', XL, 1.0), bv=0.03, gl=0.2, sh=0.45)
    tex(cv, rock, 0.35, 30)
    cv.over('#8a7e64', lines([((XL, y), (1.0, y + 0.02)) for y in (0.10, 0.22, 0.86)], 0.003) * rock * 0.5)
    for (x, y) in ((0.98, 0.18), (1.0, 0.44), (-0.18, 0.06)):
        S(cv, blobm(x, y, 0.05, 0.035, rng, 0.3, 8), '#4a6a2a', bv=0.01, gl=0.2, sh=0.3)
    mo = cave_mouth(0.42, 0.80, 0.96, 0.66)
    cv.over(vgrad('#4a2e1a', '#140c06', 0.14, 0.80), mo)
    cv.over(vgrad('#6a4a30', '#3a2818', 0.72, 0.82), mo * band(0.72, 0.82))
    lightpool(cv, 0.42, 0.68, 0.42, '#ff9a40', 0.45)
    campfire(cv, 0.42, 0.77, 0.04)
    for (x, d, i, p) in ((0.14, 1, 0, 'sit'), (0.26, 1, 1, 'sit'), (0.56, -1, 2, 'sit'), (0.02, 1, 4, 'stand'), (0.76, -1, 1, 'stand')):
        fur(cv, x, 0.79, 0.24 if p == 'sit' else 0.27, d=d, pose=p, i=i)
    fur(cv, 0.66, 0.795, 0.28, d=-1, pose='both', i=3)                                  # the speaker
    lightpool(cv, 0.42, 0.72, 0.32, '#ff8a30', 0.25)
    ledge = blob([(XL, 1.05), (XL, 0.86), (0.30, 0.82), (0.70, 0.82), (1.00, 0.86), (1.02, 1.05)])
    S(cv, ledge, vgrad('#b8ac90', '#6a6048', 0.82, 1.0), bv=0.01, gl=0.1, sh=0.3)
    for (x, r) in ((-0.20, 0.06), (0.04, 0.05), (0.86, 0.06), (0.30, 0.04), (0.66, 0.045)):
        S(cv, blobm(x, 0.90, r, r * 0.7, rng, 0.3, 8), '#5a7a3a', bv=0.01, gl=0.2, sh=0.3)


def _plank_track(cv, pts, w0, w1, peg_every=3, col='#a8784a'):
    """The Sweet Track: split oak planks end to end on crossed pegs, a rail beneath (near -> far along pts)."""
    n = len(pts)
    pegs = []
    for i in range(0, n - 1, peg_every):
        t = i / max(1, n - 1)
        (x, y), w = pts[i], w0 + (w1 - w0) * t
        h = w * 0.9
        pegs += [((x - w * 0.7, y + h * 0.2), (x + w * 0.1, y - h)), ((x + w * 0.7, y + h * 0.2), (x - w * 0.1, y - h))]
    thin(cv, lines(pegs, max(0.003, w1 * 0.16)), '#5a3a20', sh=0.1)
    rail = Z()
    for i in range(n - 1):
        t = i / max(1, n - 2)
        rail = union(rail, line([(pts[i][0], pts[i][1] + (w0 + (w1 - w0) * t) * 0.18), (pts[i + 1][0], pts[i + 1][1] + (w0 + (w1 - w0) * t) * 0.18)], (w0 + (w1 - w0) * t) * 0.35))
    S(cv, rail, '#4a3020', bv=0.003, gl=0.1, sh=0.2, ol=0.4)
    deck = Z()
    for i in range(n - 1):
        t = i / max(1, n - 2)
        deck = union(deck, line([pts[i], pts[i + 1]], (w0 + (w1 - w0) * t) * 0.55))
    S(cv, deck, vgrad(lighten(col, 0.15), darken(col, 0.1), 0.3, 1.0), bv=0.004, gl=0.3, sh=0.3, ol=0.5)
    cv.over(darken(col, 0.45), lines([((pts[i][0], pts[i][1] - 0.01), (pts[i][0], pts[i][1] + 0.01)) for i in range(2, n - 1, 6)], 0.002) * deck * 0.6)
    return deck


@wonder(ERA, 'river', tod='dawn', horizon=0.42, ground='#5a7a4a', people='none', clouds=0.2)
def hz_sweet_track(cv):
    rng = cv.rng
    ridge(cv, [(XL, 0.40), (0.10, 0.34), (0.40, 0.36), (0.80, 0.32), (XR, 0.37)], '#4a6a4a', '#3a5a3a', y_bottom=0.44)
    marsh = band(0.42, 1.02)
    water(cv, marsh, '#d8c0b0', '#4a5a5a', 0.42, 1.0, n=20, a=0.3)
    cv.over('#f0e0d8', blur(band(0.40, 0.50), 0.03) * 0.5)
    for (x0, x1, b, h) in ((XL, 0.10, 0.62, 0.20), (0.62, XR, 0.58, 0.18), (XL, 0.30, 0.94, 0.30), (0.74, XR, 0.96, 0.30), (0.28, 0.46, 0.54, 0.10)):
        reeds(cv, x0, x1, b, h, int(160 * (x1 - x0)), col='#7a8a4a', head='#7a5a34', w=mw(0.006, 0.0035))
    if ICON:
        pts = [(0.30 + 0.24 * t, 1.02 - 0.58 * t ** 0.8) for t in np.linspace(0, 1, 40)]
        _plank_track(cv, pts, 0.32, 0.02, peg_every=4)
        for (x0, x1, b, h) in ((0.0, 0.22, 0.98, 0.30), (0.76, 1.0, 1.0, 0.32)):
            reeds(cv, x0, x1, b, h, 30, col='#8a9a4a', head='#7a5a34', w=0.008)
        return
    S(cv, blobm(0.86, 0.43, 0.12, 0.04, rng, 0.2, 9) * band(-9, 0.44), '#3a5a3a', bv=0.01, gl=0.1, sh=0.2)   # the island of trees
    pts = [(XL + (0.95 - XL) * t, 1.00 - 0.56 * t ** 0.9) for t in np.linspace(0, 1, 70)]
    _plank_track(cv, pts, 0.20, 0.016, peg_every=5)
    for (t, s, i, kind) in ((0.30, 0.30, 0, 'basket'), (0.44, 0.24, 1, 'bow'), (0.56, 0.20, 2, 'basket')):
        x, y = pts[int(t * 69)]
        P = fur(cv, x, y + 0.004, s, d=1, pose='walk', i=i, hat='hood' if i == 1 else 'hair')
        if kind == 'bow':
            bow_(cv, P, s)
        else:
            nx, ny = P['n']
            basket(cv, nx - s * 0.08, ny + s * 0.10, s * 0.22, s * 0.16, heap='#8a5a34')
    cv.over('#f4ecec', blur(band(0.60, 0.70), 0.04) * 0.25)


def shell_bead(cv, x, y, r, col='#c0583a'):
    m = ell(x, y, r, r * 0.8)
    S(cv, m, rgrad(x - r * 0.3, y - r * 0.3, r * 1.6, lighten(col, 0.35), darken(col, 0.25)), bv=r * 0.4, gl=0.7, sh=0.3, ol=0.55)
    cv.over('#2a120a', ell(x + r * 0.2, y - r * 0.1, r * 0.28, r * 0.24))


@wonder(ERA, 'mountain', tod='day', horizon=0.56, people='none', clouds=0.2)
def hz_grotte_des_pigeons(cv):
    rng = cv.rng
    LIME = '#e0d0b0'
    if ICON:
        hill = blob([(-0.10, 1.05), (-0.05, 0.40), (0.30, 0.18), (0.70, 0.14), (1.10, 0.30), (1.10, 1.05)])
        S(cv, hill, vgrad('#e8dcc0', '#a89878', 0.14, 1.0), bv=0.02, gl=0.2, sh=0.3)
        tex(cv, hill, 0.3, 30)
        for (x, y, s) in ((0.20, 0.30, 0.16), (0.82, 0.26, 0.18), (0.94, 0.44, 0.14), (0.08, 0.50, 0.14)):
            K.tree(cv, x, y, s, kind='pine', leaf='#3a6a34')
        mo = cave_mouth(0.56, 0.66, 0.54, 0.40)
        cv.over(vgrad('#2a1a10', '#0a0604', 0.26, 0.66), mo)
        pts = bez3((0.12, 0.62), (0.26, 0.98), (0.80, 0.98), (0.90, 0.60), n=13)
        thin(cv, line(bez3((0.12, 0.62), (0.26, 0.98), (0.80, 0.98), (0.90, 0.60), n=30), 0.008), '#3a2a1e', sh=0)
        for (x, y) in pts[1:-1]:
            shell_bead(cv, x, y, 0.040)
        return
    # the splash: from inside the great mouth, looking out over the dry valley; the bead-makers by their hearth
    K.sky(cv, 'day', horizon=0.50, clouds=0.3)
    cv.over('#a8c4d4', band(0.455, 0.47))                                                 # the sea, a thin line
    ridge(cv, [(XL, 0.47), (0.10, 0.40), (0.40, 0.44), (0.80, 0.38), (XR, 0.45)], '#b0a47a', '#9a8e62', y_bottom=0.66)
    ridge(cv, [(XL, 0.56), (0.30, 0.52), (0.70, 0.56), (XR, 0.53)], '#c8b888', '#a8986a', y_bottom=0.84)   # the dry valley
    for k in range(30):
        x = XL + (XR - XL) * rng.random()
        K.tree(cv, x, 0.46 + 0.14 * rng.random(), 0.06 + 0.04 * rng.random(), kind='pine' if k % 3 else 'round', leaf='#3a6a34' if k % 3 else '#4a6a3a')
    rockm = sub(band(-1, 2), blob([(-0.04, 0.90), (-0.02, 0.40), (0.14, 0.14), (0.50, 0.04), (0.86, 0.12), (1.04, 0.38), (1.06, 0.90)]))
    S(cv, rockm, vgrad('#7a6a58', '#2a2018', 0.0, 1.0), bv=0.03, gl=0.15, sh=0.5)
    tex(cv, rockm, 0.35, 30)
    floor = band(0.80, 1.02)
    cv.over(vgrad('#8a7458', '#3a2e20', 0.80, 1.0), floor)
    tex(cv, floor, 0.3, 40)
    lightpool(cv, 0.50, 0.86, 0.45, '#ff9a40', 0.4)
    campfire(cv, 0.50, 0.90, 0.05, smoke_=False)
    for (x, d, i) in ((0.24, 1, 0), (0.36, 1, 1), (0.66, -1, 2), (0.78, -1, 3)):
        P = fur(cv, x, 0.97, 0.32, d=d, pose='sit', i=i)
        hx, hy = P['a1'][1]
        thin(cv, line([(hx - d * 0.02, hy + 0.005), (hx + d * 0.06, hy + 0.012)], 0.004), '#e8d8c0', sh=0)
        cv.over('#c0583a', ells([(hx + d * 0.012 * k, hy + 0.006, 0.007, 0.006) for k in range(5)]))
    for (x, c) in ((0.06, '#8a6a3a'), (0.94, '#6a4a2a'), (1.10, '#8a6a3a')):
        basket(cv, x, 0.96, 0.10, 0.07, col='#b8904a', heap=c)
    S(cv, blob([(-0.22, 0.95), (-0.08, 0.93), (-0.02, 0.98), (-0.16, 1.0)]), '#b89068', bv=0.006, gl=0.2, sh=0.3)   # a hide with strung beads
    cv.over('#c0583a', ells([(-0.18 + 0.016 * k, 0.962 + 0.006 * (k % 2), 0.006, 0.005) for k in range(9)]))


@wonder(ERA, 'country', tod='day', horizon=0.52, ground='#6a9a4a', people='none', clouds=0.3)
def hz_border_cave(cv):
    rng = cv.rng
    ROCK = '#8a7a64'
    ridge(cv, [(XL, 0.54), (0.20, 0.48), (0.50, 0.52), (0.80, 0.46), (XR, 0.50)], '#7a9a7a', '#6a8a5a', y_bottom=0.66)
    cv.over(vgrad('#c8d8c8', '#a8c098', 0.62, 0.74), band(0.62, 0.74) * 0.7)          # the hazy lowveld far below
    over = blob([(XL, -0.1), (XR, -0.1), (XR, 0.30), (0.90, 0.36), (0.60, 0.34), (0.30, 0.37), (0.0, 0.33), (XL, 0.28)])
    if not ICON:
        over = union(over, blob([(XL, -0.1), (-0.06, 0.20), (-0.12, 0.50), (-0.08, 0.80), (XL, 0.90)]),
                     blob([(XR, -0.1), (1.12, 0.24), (1.16, 0.56), (1.20, 0.80), (XR, 0.86)]))
    S(cv, over, vgrad('#6a5a48', '#2a2018', -0.1, 0.37), bv=0.02, gl=0.15, sh=0.5)        # the overhang, seen from inside
    tex(cv, over, 0.35, 30)
    floor = blob([(XL, 0.70), (0.30, 0.68), (0.70, 0.69), (XR, 0.67), (XR, 1.05), (XL, 1.05)])
    S(cv, floor, vgrad('#9a8a70', '#5a4a38', 0.68, 1.0), bv=0.01, gl=0.1, sh=0.3)
    tex(cv, floor, 0.3, 40)
    if ICON:
        cv.over('#d8c080', lines([((0.06 + 0.04 * k, 0.74), (0.10 + 0.04 * k, 0.70)) for k in range(20)], mw(0.006, 0.002)) * 0.5)
        S(cv, line([(0.12, 0.94), (0.84, 0.48)], 0.045), vgrad('#c89a60', '#7a5430', 0.48, 0.94), bv=0.012, gl=0.4, sh=0.4)   # the notched stick
        cv.over('#4a2e14', lines([((0.20 + 0.06 * k, 0.89 - 0.038 * k), (0.215 + 0.06 * k, 0.905 - 0.038 * k + 0.02)) for k in range(8)], mw(0.012, 0.004)) * 0.9)
        S(cv, line([(0.74, 0.545), (0.86, 0.47)], 0.048), '#1a1410', bv=0.01, gl=0.6, sh=0.1)          # the dark poison tip
        bone_pt(cv, 0.36, 0.98, 0.78, 0.80, 0.05)
        bone_pt(cv, 0.50, 0.99, 0.90, 0.90, 0.045)
        return
    cv.over('#d8c080', blur(band(0.70, 0.76), 0.01) * 0.5)                                # grass bedding at the back
    cv.over('#a88a40', lines([((XL + 0.03 * k, 0.74), (XL + 0.03 * k + 0.03, 0.70)) for k in range(55)], 0.002) * 0.5)
    campfire(cv, 0.50, 0.86, 0.03)
    P = fur(cv, 0.36, 0.90, 0.24, d=1, pose='kneel', i=0)                                # smearing paste on a stick
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.04, hy + 0.03), (hx + 0.08, hy - 0.04)], 0.006), '#a87a40')
    S(cv, ell(hx + 0.02, 0.89, 0.025, 0.01), '#3a2a1e', bv=0.004, gl=0.4, sh=0.2)
    for (x, d, i, p) in ((0.66, -1, 2, 'sit'), (0.78, -1, 3, 'stand'), (0.14, 1, 1, 'sit')):
        fur(cv, x, 0.90, 0.22 if p == 'sit' else 0.24, d=d, pose=p, i=i)
    for k in range(3):
        bone_pt(cv, 0.22 + 0.03 * k, 0.95, 0.30 + 0.03 * k, 0.93, 0.01)
    thin(cv, curve([(0.96, 0.92), (1.02, 0.78), (0.98, 0.64)], 0.006), '#6a4a2a')        # a bow beside him
    hide = blob([(1.06, 0.92), (1.20, 0.90), (1.22, 0.97), (1.08, 0.99)])
    S(cv, hide, '#b89068', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#f4ecdc', ells([(1.08 + 0.013 * k, 0.945 + 0.01 * (k % 2), 0.005, 0.005) for k in range(10)]))   # ostrich eggshell beads


@wonder(ERA, 'country', tod='day', horizon=0.40, ground='#7aa04a', people='none', clouds=0.35)
def hz_spiennes_flint_mines(cv):
    rng = cv.rng
    for (y, c, c2) in ((0.42, '#8ab05a', '#76984c'), (0.50, '#7aa04a', '#68883e'), (0.60, '#6a9840', '#5a8236')):
        ridge(cv, [(XL, y + 0.02), (0.2, y), (0.6, y + 0.02), (XR, y - 0.01)], c, c2, y_bottom=1.05)
    for x in np.arange(XL, XR, 0.05):
        S(cv, blobm(x, 0.41, 0.035, 0.03, rng, 0.3, 8), '#3a5a2a', bv=0.006, gl=0.1, sh=0.1)   # the forest edge
    if ICON:
        for (x, y, r) in ((0.20, 0.52, 0.06), (0.80, 0.50, 0.05)):
            S(cv, ell(x, y, r * 1.3, r * 0.5), '#f0ece0', bv=0.006, sh=0.2)
            D(cv, ell(x, y, r, r * 0.35), '#3a3a30', depth=-1)
        S(cv, ell(0.40, 0.72, 0.26, 0.10), vgrad('#ffffff', '#c8c4b8', 0.62, 0.82), bv=0.012, gl=0.3, sh=0.3)   # chalk rim
        D(cv, ell(0.40, 0.72, 0.19, 0.065), '#141410', depth=-1)
        thin(cv, line([(0.34, 0.74), (0.44, 0.34)], 0.04), '#7a5434')                    # notched log ladder
        cv.over('#3a2414', lines([((0.37 + 0.0185 * k - 0.016, 0.66 - 0.06 * k), (0.37 + 0.0185 * k + 0.016, 0.66 - 0.06 * k)) for k in range(5)], 0.008))
        for (x, y, r) in ((0.74, 0.72, 0.07), (0.86, 0.70, 0.06), (0.80, 0.62, 0.06), (0.66, 0.66, 0.05)):
            nodule(cv, x, y, r)
        axe = blob(tp([(-0.5, 0.0), (-0.3, -0.18), (0.2, -0.20), (0.5, 0.0), (0.2, 0.20), (-0.3, 0.18)], 0.50, 0.90, 0.40, 8))
        S(cv, axe, vgrad('#8a8e98', '#3a3e48', 0.82, 0.98), bv=0.02, gl=0.6, sh=0.4)
        cv.over('#c8ccd4', union(*[ell(0.38 + 0.05 * k, 0.88 + 0.03 * (k % 2), 0.025, 0.018) for k in range(5)]) * axe * 0.4)
        return
    for _ in range(26):                                                                  # hollows and chalk spoil heaps
        x, y = XL + (XR - XL) * rng.random(), 0.44 + 0.24 * rng.random()
        r = 0.015 + 0.05 * (y - 0.42)
        S(cv, ell(x + r * 1.6, y - r * 0.2, r * 1.1, r * 0.55) * band(-9, y + r * 0.2), '#f4f0e4', bv=0.004, gl=0.3, sh=0.2)
        D(cv, ell(x, y, r, r * 0.35), '#3a3a28', depth=-1)
    S(cv, ell(0.50, 0.86, 0.28, 0.09), vgrad('#ffffff', '#c8c4b8', 0.77, 0.95), bv=0.012, gl=0.3, sh=0.3)
    D(cv, ell(0.50, 0.86, 0.20, 0.06), '#141410', depth=-1)
    thin(cv, line([(0.46, 0.90), (0.52, 0.56)], 0.03), '#7a5434')
    P = fur(cv, 0.52, 0.80, 0.26, d=1, pose='carry', i=0)                                # a miner climbing out with a basket
    hx, hy = P['a1'][1]
    basket(cv, hx + 0.02, hy + 0.04, 0.07, 0.05, heap='#2e3038')
    cv.over('#141410', ell(0.50, 0.86, 0.20, 0.06) * band(0.86, 9))
    for (x, y, r) in ((0.84, 0.90, 0.045), (0.90, 0.92, 0.04), (0.86, 0.85, 0.04), (0.18, 0.92, 0.04), (0.12, 0.90, 0.035)):
        nodule(cv, x, y, r)
    for (x, d, i) in ((1.04, -1, 1), (-0.08, 1, 2)):
        fur(cv, x, 0.94, 0.24, d=d, pose='kneel', i=i)
        flake(cv, x + d * 0.08, 0.94, 0.01, '#5a5e68')
    basket(cv, 0.72, 0.92, 0.08, 0.05, heap='#2e3038')


def haft(cv, x0, y0, x1, y1, w, col='#8a5a30'):
    S(cv, line([(x0, y0), (x1, y1)], w), vgrad(lighten(col, 0.2), darken(col, 0.2), min(y0, y1), max(y0, y1)), bv=w * 0.35, gl=0.4, sh=0.4)


@wonder(ERA, 'country', tod='day', horizon=0.50, ground='#9a8a5a', people='none', clouds=0.2)
def hz_howiesons_poort(cv):
    rng = cv.rng
    SAND = '#c87a4a'
    if ICON:
        wall = band(-1, 2)
        cv.over(vgrad('#e0a070', '#8a4a2a', 0.0, 1.0), wall)
        tex(cv, wall, 0.3, 30)
        cv.over('#9a5a34', lines([((0.0, y), (1.0, y + 0.03)) for y in (0.18, 0.30, 0.72, 0.86)], mw(0.008, 0.003)) * 0.5)
        lightpool(cv, 0.5, 0.5, 0.6, '#fff0d0', 0.2)
        haft(cv, 0.06, 0.94, 0.62, 0.38, 0.045)
        cres = sub(ell(0.72, 0.30, 0.16, 0.10), ell(0.64, 0.36, 0.15, 0.10))             # the backed crescent, set as the tip
        cv.over(OCHRE, blur(ell(0.62, 0.38, 0.06, 0.05), 0.006))
        S(cv, rot(cres, 40, 0.68, 0.33), vgrad('#e8ece8', '#8a948e', 0.18, 0.44), bv=0.012, gl=0.8, sh=0.4)
        S(cv, ell(0.62, 0.385, 0.045, 0.04), '#a83a24', bv=0.012, gl=0.6, sh=0.2)         # red ochre mastic
        trap = poly([(0.38, 0.62), (0.46, 0.60), (0.48, 0.70), (0.36, 0.70)])            # the trapeze, set as a barb
        S(cv, rot(trap, -40, 0.42, 0.65), vgrad('#f0f0ea', '#9aa49e', 0.58, 0.72), bv=0.008, gl=0.8, sh=0.35)
        S(cv, ell(0.42, 0.68, 0.03, 0.025), '#a83a24', bv=0.01, gl=0.6, sh=0.2)
        return
    # the splash: a sandstone shelter in a narrow pass; aloes and fynbos on the far flank
    slope = blob([(0.30, 1.05), (0.40, 0.56), (0.70, 0.30), (1.00, 0.12), (XR, 0.06), (XR, 1.05)])
    S(cv, slope, vgrad('#9a8a5a', '#6a6a3a', 0.06, 1.0), bv=0.02, gl=0.1, sh=0.3)
    tex(cv, slope, 0.3, 30)
    for _ in range(70):
        y = 0.20 + 0.76 * rng.random()
        x0 = 0.40 + max(0.0, 0.56 - y) / 0.44 * 0.60 + 0.03
        x = x0 + (XR - x0) * rng.random()
        S(cv, blobm(x, y, 0.02 + 0.02 * y, 0.014 + 0.012 * y, rng, 0.4, 8), mix('#5a6a3a', '#8a8a4a', rng.random()), bv=0.004, gl=0.1, sh=0.2)
    for (x, y) in ((0.62, 0.66), (0.86, 0.50), (0.98, 0.74), (1.16, 0.44), (0.76, 0.88)):          # aloes with red flower spikes
        k = 0.5 + y * 0.7
        S(cv, union(*[rot(ell(x, y - 0.03 * k, 0.009 * k, 0.05 * k), a, x, y) for a in (-60, -30, 0, 30, 60)]), '#5a8a6a', bv=0.004, gl=0.3, sh=0.2)
        thin(cv, line([(x, y - 0.06 * k), (x + 0.005, y - 0.17 * k)], 0.004), '#5a6a3a', sh=0)
        cv.over('#e04a2a', ell(x + 0.005, y - 0.17 * k, 0.008 * k, 0.026 * k))
    soil(cv, 0.92, '#b89a6a', '#7a6040', 0.25)                                             # the floor of the pass
    cliff = blob([(XL, 1.05), (XL, -0.10), (0.42, -0.10), (0.48, 0.10), (0.40, 0.20), (0.36, 0.24), (0.20, 0.27), (0.24, 0.40), (0.30, 0.70), (0.36, 1.05)])
    S(cv, cliff, vgrad('#e8aa78', '#9a5430', -0.1, 1.0), bv=0.03, gl=0.2, sh=0.45)
    tex(cv, cliff, 0.3, 30)
    cv.over('#a8603a', lines([((XL, y), (0.45, y + 0.02)) for y in (0.06, 0.14, 0.20)], 0.004) * cliff * 0.6)
    hollow = blob([(XL, 0.94), (XL, 0.26), (0.0, 0.24), (0.18, 0.28), (0.22, 0.44), (0.26, 0.94)])
    cv.over(vgrad('#7a4428', '#4a2818', 0.24, 0.94), hollow)
    tex(cv, hollow, 0.25, 40)
    cv.over(vgrad('#b08058', '#7a5438', 0.86, 1.0), hollow * band(0.86, 2))
    lightpool(cv, 0.0, 0.80, 0.30, '#ffd8a0', 0.2)
    for k in range(5):                                                                     # finished arrows against the rock
        thin(cv, line([(-0.20 + 0.022 * k, 0.94), (-0.17 + 0.026 * k, 0.56)], 0.005), '#8a5a30')
        cv.over('#e8ece8', ell(-0.17 + 0.026 * k, 0.555, 0.006, 0.012))
    P = fur(cv, -0.02, 0.95, 0.32, d=1, pose='sit', i=0)                                  # fixing a crescent with red glue
    hx, hy = P['a1'][1]
    thin(cv, line([(hx - 0.05, hy + 0.04), (hx + 0.10, hy - 0.04)], 0.007), '#8a5a30')
    cv.over(OCHRE, ell(hx + 0.09, hy - 0.035, 0.014, 0.012))
    cv.over('#e8ece8', ell(hx + 0.105, hy - 0.045, 0.012, 0.007))
    Q = fur(cv, 0.18, 0.96, 0.32, d=-1, pose='kneel', i=1)                                 # striking blades from a quartz core
    qx, qy = Q['a1'][1]
    S(cv, blobm(qx - 0.03, 0.94, 0.03, 0.024, rng, 0.2, 7), '#f0ece4', bv=0.006, gl=0.7, sh=0.3)
    for (x, y) in ((0.08, 0.97), (0.12, 0.985)):
        flake(cv, x, y, 0.008, '#e8e4dc')


@wonder(ERA, 'desert', tod='noon', horizon=0.46, ground='#c0603a', people='none', clouds=0.2)
def hz_kathu_pan(cv):
    rng = cv.rng
    if ICON:
        soil(cv, 0.46, '#d0704a', '#8a3a20', 0.3)
        tufts(cv, rng, 0.0, 1.0, 0.50, 0.98, 30, 0.04, '#b8a050')
        S(cv, blobm(0.82, 0.50, 0.10, 0.04, rng, 0.3, 9), '#6a7a3a', bv=0.01, gl=0.1, sh=0.2)
        haft(cv, 0.06, 0.96, 0.58, 0.44, 0.05, col='#9a6a34')
        T = lambda pts: tp(pts, 0.71, 0.29, 0.40, 45)
        pt = blob(T([(-0.50, 0.0), (-0.20, -0.22), (0.20, -0.16), (0.55, 0.0), (0.20, 0.16), (-0.20, 0.22)]))
        S(cv, pt, vgrad('#a89880', '#4a4030', 0.10, 0.50), bv=0.02, gl=0.5, sh=0.45)
        for k in range(5):
            (x, y), = T([(-0.30 + 0.15 * k, 0.08 * (-1) ** k)])
            D(cv, rot(ell(x, y, 0.035, 0.022), 45, x, y) * pt, '#c8b8a0' if k % 2 else '#6a5a48', gl=0.3)
        cv.over('#e8d8b0', lines([((0.52 + 0.012 * k, 0.52 - 0.012 * k), (0.60 + 0.012 * k, 0.44 - 0.012 * k)) for k in range(-2, 4)], mw(0.010, 0.004)) * 0.9)   # sinew binding
        return
    pan = blob([(-0.20, 0.58), (0.10, 0.53), (0.50, 0.52), (0.90, 0.54), (1.20, 0.57), (1.00, 0.62), (0.60, 0.64), (0.20, 0.63)])
    cv.over(vgrad('#f0e4cc', '#d0c0a0', 0.50, 0.70), pan)
    D(cv, ell(0.30, 0.585, 0.07, 0.016), '#3a2a20', depth=-1)                               # the sinkhole in the crust
    for _ in range(50):
        x, y = XL + (XR - XL) * rng.random(), 0.48 + 0.5 * rng.random()
        if not (y < 0.72 and -0.12 < x < 1.12):
            S(cv, blobm(x, y, 0.02 + 0.02 * (y - 0.46), 0.012 + 0.01 * (y - 0.46), rng, 0.4, 8), '#6a7a3a', bv=0.004, gl=0.1, sh=0.2)
    for k in range(9):                                                                   # the herd far away
        antelope(cv, 0.84 + 0.05 * k, 0.545 + 0.008 * (k % 3), 0.075, d=1, col='#8a5a34')
    for (x, d, i, p) in ((0.20, 1, 0, 'kneel'), (0.32, -1, 1, 'kneel')):
        P = fur(cv, x, 0.92, 0.26, d=d, pose=p, i=i)
    thin(cv, line([(0.12, 0.86), (0.40, 0.82)], 0.008), '#9a6a34')                         # a spear being bound between them
    S(cv, poly([(0.40, 0.80), (0.46, 0.81), (0.40, 0.84)]), '#7a6a58', bv=0.004, gl=0.4, sh=0.2)
    for (x, i) in ((0.56, 2), (0.70, 3), (0.84, 4)):
        P = fur(cv, x, 0.90 - 0.03 * (x - 0.5), 0.28, d=1, pose='walk', i=i)
        spear_(cv, P, 0.28, d=1, up=1.6)
    for (x, y) in ((0.10, 0.96), (0.42, 0.97)):
        S(cv, blob(tp([(-0.5, 0.0), (0.0, -0.25), (0.5, 0.0), (0.0, 0.25)], x, y, 0.06, 0)), '#8a7a60', bv=0.008, gl=0.4, sh=0.3)


@wonder(ERA, 'sea', tod='day', horizon=0.40, water='#2a78a8', people='none', clouds=0.3)
def hz_pinnacle_point(cv):
    rng = cv.rng
    Q = '#a89070'
    if ICON:
        head = poly([(0.24, 0.68), (0.30, 0.52), (0.38, 0.46), (0.44, 0.30), (0.56, 0.24), (0.64, 0.14), (0.80, 0.12), (0.92, 0.18), (1.06, 0.16), (1.06, 0.70)])
        S(cv, head, vgrad('#c8b090', '#6a5440', 0.12, 0.70), bv=0.02, gl=0.2, sh=0.4)
        tex(cv, head, 0.35, 30)
        cv.over('#6a5440', lines([((0.30, 0.50 + 0.02 * k), (1.06, 0.30 + 0.09 * k)) for k in range(4)], mw(0.008, 0.003)) * head * 0.5)
        D(cv, cave_mouth(0.64, 0.66, 0.20, 0.18), '#140e0a', depth=-1)                    # a sea cave at the surf line
        D(cv, cave_mouth(0.90, 0.40, 0.08, 0.06), '#140e0a', depth=-1)
        foam(cv, blur(union(ell(0.40, 0.66, 0.14, 0.04), ell(0.70, 0.68, 0.30, 0.03)), 0.01), a=0.8)
        ledge = blob([(-0.05, 0.80), (0.30, 0.74), (0.70, 0.76), (1.05, 0.72), (1.05, 1.05), (-0.05, 1.05)])
        S(cv, ledge, vgrad('#9a8a70', '#5a4a38', 0.72, 1.0), bv=0.02, gl=0.15, sh=0.4)
        tex(cv, ledge, 0.3, 40)
        mus = rot(blob([(0.14, 0.86), (0.24, 0.80), (0.40, 0.82), (0.44, 0.88), (0.30, 0.92)]), 10, 0.30, 0.86)
        S(cv, mus, vgrad('#4a5a8a', '#101828', 0.80, 0.92), bv=0.02, gl=0.9, sh=0.4)
        cv.over('#6a7aa8', ring(0.30, 0.86, 0.10, 0.04, mw(0.006, 0.002)) * mus * 0.5)
        bl = poly([(0.56, 0.92), (0.62, 0.84), (0.90, 0.80), (0.86, 0.88)])
        S(cv, bl, vgrad('#d86a4a', '#6a2414', 0.80, 0.92), bv=0.012, gl=0.95, sh=0.4)
        cv.add('#ffffff', line([(0.64, 0.855), (0.84, 0.825)], mw(0.008, 0.003)) * 0.6)
        return
    head = poly([(0.02, 0.86), (0.10, 0.64), (0.20, 0.46), (0.32, 0.32), (0.46, 0.22), (0.62, 0.14), (0.84, 0.10), (1.04, 0.14), (XR, 0.10), (XR, 0.86)])
    S(cv, head, vgrad('#c8b090', '#6a5440', 0.10, 0.86), bv=0.025, gl=0.2, sh=0.4)
    tex(cv, head, 0.35, 30)
    cv.over('#7a6450', lines([((0.0, 0.70), (XR, 0.40)), ((0.10, 0.60), (XR, 0.30)), ((0.30, 0.40), (XR, 0.20)), ((0.05, 0.80), (XR, 0.56))], 0.003) * head * 0.5)
    for (x, y, w, h) in ((0.24, 0.86, 0.14, 0.12), (0.96, 0.30, 0.08, 0.07), (1.16, 0.66, 0.10, 0.09)):
        D(cv, cave_mouth(x, y, w, h), '#140e0a', depth=-1)
    mo = cave_mouth(0.62, 0.52, 0.34, 0.24)                                              # the lived-in cave
    cv.over(vgrad('#3a2414', '#120a06', 0.28, 0.52), mo)
    lightpool(cv, 0.62, 0.48, 0.18, '#ff9a40', 0.5)
    campfire(cv, 0.56, 0.51, 0.02, smoke_=False)
    fur(cv, 0.70, 0.52, 0.16, d=-1, pose='kneel', i=3, hat='long')
    S(cv, ell(0.665, 0.515, 0.022, 0.006), '#9a8a7a', bv=0.003, sh=0.2)
    cv.over(OCHRE, ell(0.665, 0.51, 0.013, 0.004))
    foam(cv, blur(union(ell(-0.10, 0.86, 0.20, 0.03), ell(0.40, 0.86, 0.40, 0.025), ell(1.10, 0.86, 0.24, 0.03)), 0.015), a=0.85)
    rk = blob([(XL, 0.90), (0.10, 0.87), (0.40, 0.88), (0.70, 0.87), (XR, 0.89), (XR, 1.05), (XL, 1.05)])
    S(cv, rk, vgrad('#8a7a64', '#4a3e30', 0.87, 1.0), bv=0.02, gl=0.15, sh=0.4)
    cv.over('#1a2030', ells([(XL + (XR - XL) * rng.random(), 0.90 + 0.09 * rng.random(), 0.012, 0.006) for _ in range(60)]) * rk * 0.8)   # mussel beds
    for (x, d, i) in ((0.06, 1, 0), (0.30, -1, 1), (0.70, 1, 2), (0.94, -1, 4)):
        P = fur(cv, x, 0.96, 0.22, d=d, pose='work', i=i)
        hx, hy = P['a1'][1]
        S(cv, ell(hx - d * 0.02, hy + 0.04, 0.025, 0.03), '#a88058', bv=0.005, gl=0.2, sh=0.3)


def fish_face(cv, cx, cy, rx, ry, col='#c8a074'):
    """The Lepenski Vir sculpture: an egg-shaped boulder carved with a fish-like face."""
    m = ell(cx, cy, rx, ry)
    S(cv, m, rgrad(cx - rx * 0.4, cy - ry * 0.4, rx * 2.0, lighten(col, 0.2), darken(col, 0.35)), bv=rx * 0.2, gl=0.25, sh=0.45)
    tex(cv, m, 0.3, 40)
    dk = darken(col, 0.45)
    for k in (-1, 1):
        S(cv, ell(cx + k * rx * 0.36, cy - ry * 0.12, rx * 0.20, ry * 0.15), lighten(col, 0.05), bv=rx * 0.06, gl=0.5, sh=0.3, ol=0.6)
        D(cv, ell(cx + k * rx * 0.36, cy - ry * 0.12, rx * 0.07, ry * 0.06), dk, depth=-1)
        cv.over(dk, arc(cx + k * rx * 0.36, cy - ry * 0.12, rx * 0.27, ry * 0.22, 200, 340, mw(0.010, 0.004)))
    cv.over(dk, line([(cx, cy - ry * 0.10), (cx - rx * 0.05, cy + ry * 0.22), (cx + rx * 0.08, cy + ry * 0.24)], mw(0.012, 0.005)))
    cv.over(dk, arc(cx, cy + ry * 0.62, rx * 0.46, ry * 0.26, 200, 340, mw(0.020, 0.008)))   # the wide down-turned mouth
    cv.over(dk, arc(cx, cy + ry * 0.10, rx * 0.86, ry * 0.86, 30, 150, mw(0.008, 0.003)) * 0.5)


def trapezoid_hut(cv, cx, base, w, h, col='#a8885a'):
    """A Lepenski Vir house front: a trapezoid tent of poles and hides, wide at the base, on a plastered floor."""
    S(cv, ell(cx, base, w * 0.62, w * 0.10), '#d8b898', bv=0.006, gl=0.3, sh=0.2)
    m = poly([(cx - w / 2, base), (cx - w * 0.14, base - h), (cx + w * 0.14, base - h), (cx + w / 2, base)])
    S(cv, m, hgrad(lighten(col, 0.12), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=0.008, gl=0.2, sh=0.35)
    cv.over(darken(col, 0.4), lines([((cx - w * 0.14 + w * 0.28 * t, base - h), (cx - w / 2 + w * t, base)) for t in np.linspace(0, 1, 7)], mw(0.004, 0.002)) * m * 0.6)
    D(cv, poly([(cx - w * 0.10, base), (cx - w * 0.04, base - h * 0.5), (cx + w * 0.04, base - h * 0.5), (cx + w * 0.10, base)]), '#2a1a10', depth=-1)


@wonder(ERA, 'river', tod='day', horizon=0.42, people='none', clouds=0.3)
def hz_lepenski_vir(cv):
    rng = cv.rng
    for (pts, c) in (([(XL, 0.50), (XL, 0.04), (-0.10, 0.08), (0.06, 0.18), (0.20, 0.30), (0.34, 0.44), (0.42, 0.50)], '#4a6a3a'),
                     ([(XR, 0.50), (XR, 0.02), (1.14, 0.06), (0.98, 0.14), (0.84, 0.26), (0.68, 0.40), (0.60, 0.50)], '#3e5e34')):
        m = poly(pts)                                                                    # the steep wooded walls of the gorge
        S(cv, m, vgrad(c, '#24341e', 0.0, 0.50), bv=0.015, gl=0.1, sh=0.3)
        tex(cv, m, 0.4, 25)
        sd = 1 if pts[0][0] < 0 else -1
        cv.over('#8a8a7a', lines([((pts[i][0], pts[i][1] + 0.01), (pts[i][0] + sd * 0.04, pts[i][1] + 0.10)) for i in range(2, len(pts) - 1)], mw(0.012, 0.006)) * m * 0.6)
        for i in range(2, len(pts) - 1):
            S(cv, blobm(pts[i][0], pts[i][1] + 0.01, 0.045, 0.028, rng, 0.3, 8), '#2a4a24', bv=0.006, gl=0.1, sh=0.2)
    river = band(0.42, 0.74)
    water(cv, river, '#7aa8c0', '#3a6a88', 0.42, 0.74, n=24, a=0.45)
    for (x, y, r) in ((0.40, 0.56, 0.06), (0.62, 0.62, 0.05), (1.06, 0.52, 0.05), (-0.12, 0.60, 0.05)):   # whirlpools
        cv.add('#ffffff', union(ring(x, y, r, r * 0.3, 0.003), ring(x, y, r * 0.6, r * 0.18, 0.003)) * 0.45)
    if ICON:
        soil(cv, 0.72, '#c8b088', '#8a7050', 0.25)
        rocks(cv, [(0.12, 0.80, 0.05), (0.88, 0.78, 0.05)], col='#a89a84')
        S(cv, ell(0.50, 0.90, 0.32, 0.06), '#b8a888', bv=0.01, gl=0.2, sh=0.4)
        fish_face(cv, 0.50, 0.58, 0.28, 0.32)
        return
    terrace = blob([(XL, 0.76), (0.20, 0.72), (0.80, 0.73), (XR, 0.75), (XR, 1.05), (XL, 1.05)])
    S(cv, terrace, vgrad('#c8b088', '#8a7050', 0.72, 1.0), bv=0.01, gl=0.1, sh=0.3)
    for (x, b, w, h) in ((-0.16, 0.82, 0.24, 0.16), (0.10, 0.80, 0.22, 0.15), (0.84, 0.80, 0.22, 0.15), (1.10, 0.83, 0.24, 0.16)):
        trapezoid_hut(cv, x, b, w, h)
    for (x, y) in ((0.32, 0.92), (0.70, 0.93)):
        stone_ring(cv, x, y, 0.06, 0.018, 8, ('#9a9284', '#b8ae9c'), 0.012)
    campfire(cv, 0.32, 0.92, 0.02)
    fish_face(cv, 0.50, 0.82, 0.09, 0.11)
    for (x, y, d) in ((0.20, 0.62, 1), (0.78, 0.58, -1)):
        dugout(cv, x, y, 0.20, d=d, people=2, tool='spear')
    for (x, d, i) in ((0.62, -1, 0), (0.24, 1, 2)):
        fur(cv, x, 0.96, 0.22, d=d, pose='sit', i=i)


def round_hut(cv, cx, base, w, h, wall='#c8a878', roof='#a88a58'):
    """An early Neolithic round house of wattle and daub on a stone footing, a low domed roof of brush and mud."""
    S(cv, union(rect(cx - w / 2, base - h * 0.55, cx + w / 2, base), ell(cx, base, w / 2, w * 0.1)), hgrad(lighten(wall, 0.12), darken(wall, 0.3), cx - w / 2, cx + w / 2), bv=0.01, gl=0.2, sh=0.35)
    S(cv, union(rect(cx - w / 2, base - h * 0.12, cx + w / 2, base), ell(cx, base, w / 2, w * 0.1) * band(base, 9)), '#8a8478', bv=0.004, sh=0.1)
    S(cv, ell(cx, base - h * 0.55, w * 0.54, h * 0.45) * band(-9, base - h * 0.5), vgrad(lighten(roof, 0.15), darken(roof, 0.25), base - h, base - h * 0.5), bv=0.012, gl=0.2, sh=0.3)
    D(cv, rect(cx + w * 0.05, base - h * 0.42, cx + w * 0.22, base), '#2a1a10', depth=-1)


def grain_bin(cv, cx, base, w, h, col='#c8946a'):
    m = union(ell(cx, base - h * 0.45, w / 2, h * 0.48), rect(cx - w * 0.2, base - h, cx + w * 0.2, base - h * 0.8))
    S(cv, m, hgrad(lighten(col, 0.15), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=w * 0.12, gl=0.3, sh=0.4)
    S(cv, ell(cx, base - h, w * 0.22, w * 0.06), darken(col, 0.2), bv=0.004, gl=0.3, sh=0.1)
    D(cv, ell(cx, base - h, w * 0.16, w * 0.035), '#3a2414', depth=-1)
    return m


@wonder(ERA, 'coast', tod='day', horizon=0.40, water='#2a8ac0', ground='#c8a870', people='none', clouds=0.25)
def hz_shillourokambos(cv):
    rng = cv.rng
    if ICON:
        soil(cv, 0.62, '#d8b880', '#a88a58', 0.2)
        round_hut(cv, 0.30, 0.66, 0.42, 0.40)
        wall = union(ell(0.40, 0.98, 0.62, 0.20) * band(0.78, 9), rect(-0.22, 0.86, 1.02, 1.02))
        S(cv, wall, vgrad('#b8ac98', '#6a6458', 0.78, 1.0), bv=0.02, gl=0.2, sh=0.4)
        stones = [(x, y, 0.035, 0.022) for y in (0.86, 0.92, 0.98) for x in np.arange(-0.02 + 0.03 * ((y * 50) % 2), 1.0, 0.075)]
        cv.over('#5a564c', sub(wall, ells(stones)).clip(0, 1) * 0.5)
        grain_bin(cv, 0.80, 0.82, 0.26, 0.42)
        wildcat(cv, 0.42, 0.79, 0.40, d=1)
        return
    soil(cv, 0.50, '#d8b880', '#a88a58', 0.2)
    for (x, b, w, h) in ((-0.20, 0.56, 0.16, 0.14), (0.02, 0.58, 0.20, 0.17), (0.30, 0.56, 0.18, 0.15), (0.62, 0.57, 0.20, 0.17), (0.92, 0.56, 0.18, 0.15), (1.16, 0.58, 0.18, 0.16)):
        round_hut(cv, x, b, w, h)
    S(cv, ell(-0.06, 0.82, 0.16, 0.05), '#a89a84', bv=0.008, gl=0.2, sh=0.3)               # the cattle pen
    for k in range(9):
        x = -0.22 + 0.04 * k
        thin(cv, line([(x, 0.86), (x, 0.70)], 0.006), '#6a4a2a', sh=0.1)
    cattle(cv, -0.08, 0.84, 0.16, d=1, col='#7a4a2a')
    thin(cv, lines([((-0.24, 0.74), (0.12, 0.74)), ((-0.24, 0.80), (0.12, 0.80))], 0.006), '#6a4a2a', sh=0.1)
    for (x, b, s) in ((0.40, 0.80, 0.10), (0.52, 0.78, 0.12), (0.64, 0.80, 0.10)):
        grain_bin(cv, x, b, s * 0.6, s)
    S(cv, ell(0.80, 0.82, 0.07, 0.025), '#9a9284', bv=0.008, gl=0.2, sh=0.3)              # stone-lined pit store
    D(cv, ell(0.80, 0.82, 0.05, 0.015), '#2a1a10', depth=-1)
    wildcat(cv, 0.40, 0.96, 0.17, d=1, stalk=True)
    cv.over('#6a5a4a', union(ell(0.62, 0.955, 0.016, 0.009), ell(0.635, 0.947, 0.007, 0.006)))   # the mouse
    S(cv, ell(0.94, 0.94, 0.10, 0.04), vgrad('#b8ae9c', '#7a7266', 0.90, 0.98), bv=0.01, gl=0.2, sh=0.4)   # the well
    D(cv, ell(0.94, 0.935, 0.07, 0.025), '#141418', depth=-1)
    for (x, d, i, p) in ((0.22, 1, 0, 'work'), (1.06, -1, 1, 'carry'), (0.14, 1, 2, 'kneel')):
        P = fur(cv, x, 0.92, 0.22, d=d, pose=p, i=i)
        if p == 'carry':
            hx, hy = P['a1'][1]
            basket(cv, hx, hy + 0.02, 0.06, 0.04, heap='#e8c860')


if __name__ == '__main__':
    run(__name__, ICONS, 'r17_fp', procs=3)
