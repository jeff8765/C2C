"""Round 14 "Cavalcade" - thread NM, the Mend (heritage conservation): 3 technology icons, 10 buildings, 2 World
Wonders (Skansen, Warsaw Old Town Reconstruction) and the capstone (Monuments Commission), icon + splash from one
scene for the wonders.  Requests: content/r14/staging/NM/_work/art_NM.tsv (as fixed by the review: Skansen's bell
tower, the capstone's glass case, Warsaw's plain fountain - no mermaid).  Painter r14-art-w2, 2026-12-06.
No text or digits ("numbered" entries are dashes), no flags, no likenesses; technology icons carry no seal (decision 33).

    python icons_r14_nm.py [ids] --procs 4                                                         -> out/r14_nm/icon
    $env:PAINT_MODE='splash'; python icons_r14_nm.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_nm/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_ph import glowline                                               # noqa: F401
from icons_r11_wm import figure, crowd, tex, specks, smoke, basket               # noqa: F401
from icons_r8_world_b import ridge, blob, curve, earth                          # noqa: F401
from icons_r12_ke import water                                                  # noqa: F401
from icons_r11_ea import screen                                                 # noqa: F401
from icons_r8_threads_a import room                                             # noqa: F401
from icons_r8_units_a import bez3                                               # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
FALU = '#9a2a1e'
OAKD = '#4a2e1a'


# ===================================================================================== shared motifs
def facade_m(cx, base, w, h):
    """mask of a Gothic cathedral west front: two towers with spires, a gabled nave between"""
    tw = w * 0.26
    m = union(rect(cx - w / 2, base - h * 0.62, cx - w / 2 + tw, base), rect(cx + w / 2 - tw, base - h * 0.62, cx + w / 2, base),
              poly([(cx - w / 2, base - h * 0.62), (cx - w / 2 + tw / 2, base - h), (cx - w / 2 + tw, base - h * 0.62)]),
              poly([(cx + w / 2 - tw, base - h * 0.62), (cx + w / 2 - tw / 2, base - h), (cx + w / 2, base - h * 0.62)]),
              rect(cx - w / 2 + tw * 0.9, base - h * 0.45, cx + w / 2 - tw * 0.9, base),
              poly([(cx - w / 2 + tw * 0.9, base - h * 0.45), (cx, base - h * 0.62), (cx + w / 2 - tw * 0.9, base - h * 0.45)]))
    return m


def facade_details(cx, base, w, h, lw):
    """line work of the front: rose window, portals, tower openings (segments + rings as one mask)"""
    tw = w * 0.26
    m = ring(cx, base - h * 0.32, w * 0.11, w * 0.11, lw)
    for x in (cx - w / 2 + tw / 2, cx, cx + w / 2 - tw / 2):
        pw = w * (0.08 if x != cx else 0.12)
        m = union(m, line([(x - pw, base), (x - pw, base - h * 0.12), (x, base - h * 0.2), (x + pw, base - h * 0.12), (x + pw, base)], lw))
    for x in (cx - w / 2 + tw / 2, cx + w / 2 - tw / 2):
        m = union(m, line([(x - w * 0.04, base - h * 0.42), (x - w * 0.04, base - h * 0.52), (x, base - h * 0.56), (x + w * 0.04, base - h * 0.52), (x + w * 0.04, base - h * 0.42)], lw))
    return m


def entry_lines(cv, x0, x1, y0, y1, n, col='#3a2a1e', a=0.8, w=None):
    """ledger entries as dashes (no digits, no letters)"""
    rng = cv.rng
    segs = []
    for y in np.linspace(y0, y1, n):
        segs.append(((x0, y), (x0 + (x1 - x0) * 0.12, y)))
        segs.append(((x0 + (x1 - x0) * 0.2, y), (x0 + (x1 - x0) * (0.5 + 0.45 * rng.random()), y)))
    cv.over(col, lines(segs, w or mw(0.006, 0.002)) * a)


def birch_(cv, x, base, h, lean=0.0):
    thin(cv, line([(x, base), (x + lean, base - h)], h * 0.07), '#ece8e0', sh=0.2, ol=0.5)
    cv.over('#2a2a2a', lines([((x + lean * f - h * 0.03, base - h * f), (x + lean * f + h * 0.01, base - h * f)) for f in (0.2, 0.35, 0.55, 0.7)], mw(0.006, 0.0025)) * 0.7)
    for (dx, dy, r) in ((0, 0.85, 0.22), (-0.12, 0.70, 0.18), (0.12, 0.68, 0.18), (0.0, 0.62, 0.15)):
        S(cv, ell(x + lean + dx * h, base - h * dy, r * h, r * h * 0.9), '#5a9a3a', bv=0.01, gl=0.2, sh=0.25, ol=0.45)


def log_house(cv, cx, base, w, h, col='#7a4a2a', roof='turf', paint=None):
    """a log farmhouse: horizontal logs (or Falu-red boards), a turf or shingle roof"""
    wall = paint or col
    m = rect(cx - w / 2, base - h, cx + w / 2, base)
    S(cv, m, vgrad(lighten(wall, 0.1), darken(wall, 0.2), base - h, base), bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    cv.over(darken(wall, 0.45), lines([((cx - w / 2, y), (cx + w / 2, y)) for y in np.arange(base - h + h * 0.18, base, h * 0.16)], mw(0.006, 0.002)) * m * 0.6)
    rc = '#5a8a3a' if roof == 'turf' else '#4a3a30'
    S(cv, poly([(cx - w * 0.6, base - h + 0.005), (cx, base - h - w * 0.32), (cx + w * 0.6, base - h + 0.005)]), vgrad(lighten(rc, 0.12), darken(rc, 0.2), base - h - w * 0.3, base - h),
      bv=0.01, gl=0.2, sh=0.35, ol=0.55)
    D(cv, rect(cx - w * 0.08, base - h * 0.62, cx + w * 0.08, base), '#2a1a10', depth=-1)
    D(cv, rect(cx + w * 0.20, base - h * 0.70, cx + w * 0.36, base - h * 0.40), '#f2e8c8')


def scaffold(cv, x0, x1, y0, y1, col='#8a6a42', nx=4, ny=4):
    segs = [((x, y0), (x, y1)) for x in np.linspace(x0, x1, nx)] + [((x0, y), (x1, y)) for y in np.linspace(y0, y1, ny)]
    segs += [((np.linspace(x0, x1, nx)[i], y0 + (y1 - y0) * (i % 2)), (np.linspace(x0, x1, nx)[i + 1], y0 + (y1 - y0) * ((i + 1) % 2))) for i in range(nx - 1)]
    thin(cv, lines(segs, mw(0.010, 0.004)), col, sh=0.25, ol=0.5)
    for y in np.linspace(y0, y1, ny)[1:]:
        S(cv, rect(x0, y - mw(0.012, 0.005), x1, y), '#b08a5a', bv=0.003, gl=0.3, sh=0.25)


def burgher(cv, cx, base, w, h, col, top='gable'):
    """a tall narrow burgher house with an attic or stepped gable, rows of windows"""
    m = rect(cx - w / 2, base - h, cx + w / 2, base)
    if top == 'gable':
        m = union(m, poly([(cx - w * 0.36, base - h), (cx - w * 0.2, base - h - w * 0.35), (cx + w * 0.2, base - h - w * 0.35), (cx + w * 0.36, base - h)]))
    elif top == 'step':
        for k in range(3):
            m = union(m, rect(cx - w * (0.42 - 0.13 * k), base - h - w * 0.13 * (k + 1), cx + w * (0.42 - 0.13 * k), base - h))
    else:
        m = union(m, rect(cx - w / 2, base - h - w * 0.10, cx + w / 2, base - h))
    S(cv, m, vgrad(lighten(col, 0.1), darken(col, 0.15), base - h, base), bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    rows = max(2, int(h / (w * 0.55)))
    for i in range(rows):
        y = base - h + h * (i + 0.45) / rows
        for k in (-1, 0, 1):
            D(cv, rect(cx + k * w * 0.28 - w * 0.07, y - h * 0.05 / rows * 3, cx + k * w * 0.28 + w * 0.07, y + h * 0.04 / rows * 3), '#3a3a44', depth=-1)
    cv.over(darken(col, 0.3), lines([((cx - w / 2, base - h * 0.78), (cx + w / 2, base - h * 0.78))], mw(0.005, 0.002)) * 0.6)


def cave_beast(cv, x, y, s, d=1, kind='aurochs', col='#a83a24', a=0.85):
    """a flat cave-painting animal (no shading): a heavy body, a hump, short thick legs, a low head"""
    P = lambda u, v: (x + d * u * s, y + v * s)
    m = union(ell(*P(0, 0), s * 0.46, s * 0.24), ell(*P(0.18, -0.10), s * 0.24, s * 0.20),
              poly([P(0.30, -0.18), P(0.56, -0.06), P(0.66, 0.10), P(0.54, 0.16), P(0.34, 0.12)]),
              taper([P(-0.28, 0.14), P(-0.30, 0.40)], s * 0.10, s * 0.06), taper([P(-0.12, 0.16), P(-0.12, 0.40)], s * 0.10, s * 0.06),
              taper([P(0.18, 0.16), P(0.20, 0.40)], s * 0.10, s * 0.06), taper([P(0.32, 0.14), P(0.36, 0.38)], s * 0.10, s * 0.06),
              taper([P(-0.44, -0.04), P(-0.56, 0.18)], s * 0.05, s * 0.02))
    if kind == 'aurochs':
        m = union(m, curve([P(0.50, -0.08), P(0.54, -0.22), P(0.66, -0.26)], s * 0.04))
    else:
        m = union(m, curve([P(0.26, -0.22), P(0.42, -0.24), P(0.54, -0.12)], s * 0.07), ell(*P(0.62, 0.10), s * 0.10, s * 0.07))
    cv.over(col, blur(m, 0.003) * a)


# ===================================================================================== technologies
@tech('atomic', mark=False)
def hz_tech_monument_protection(cv):
    """the conservator's first act: a column capital braced in timber, a survey tag on it"""
    cx = 0.5
    S(cv, rect(cx - 0.13, 0.50, cx + 0.13, 0.95), hgrad('#d8d2c4', '#8a8478', cx - 0.13, cx + 0.13), bv=0.02, gl=0.2, sh=0.35, ol=0.55)
    cv.over('#6a645a', lines([((x, 0.52), (x, 0.95)) for x in np.linspace(cx - 0.09, cx + 0.09, 5)], 0.008) * 0.45)
    cap = union(rect(cx - 0.24, 0.38, cx + 0.24, 0.46), poly([(cx - 0.18, 0.46), (cx + 0.18, 0.46), (cx + 0.13, 0.52), (cx - 0.13, 0.52)]))
    S(cv, cap, vgrad('#e8e2d4', '#9a9488', 0.38, 0.52), bv=0.02, gl=0.25, sh=0.35, ol=0.55)
    for k in (-1, 1):                                                                # volutes, one chipped
        S(cv, ell(cx + k * 0.24, 0.47, 0.07, 0.07), '#d8d2c4', bv=0.02, gl=0.2, sh=0.3, ol=0.55)
        cv.over('#7a746a', arc(cx + k * 0.24, 0.47, 0.04, 0.04, 0, 300, 0.012) * 0.8)
    S(cv, rect(cx - 0.28, 0.32, cx + 0.28, 0.38), '#d0cabc', bv=0.01, gl=0.2, sh=0.3)
    cv.mul(poly([(cx + 0.10, 0.32), (cx + 0.28, 0.32), (cx + 0.28, 0.36)]), 0.6)          # a broken corner
    tex(cv, union(cap, rect(cx - 0.13, 0.5, cx + 0.13, 0.95)), 0.3, 30)
    # timber bracing round the neck
    for x in (cx - 0.32, cx + 0.32):
        S(cv, rect(x - 0.025, 0.26, x + 0.025, 0.95), vgrad('#b08050', '#6a4426', 0.3, 0.95), bv=0.008, gl=0.3, sh=0.35)
    for y in (0.56, 0.70):
        S(cv, rect(cx - 0.36, y - 0.025, cx + 0.36, y + 0.02), '#a07040', bv=0.008, gl=0.3, sh=0.35)
    # the survey tag
    thin(cv, line([(cx + 0.06, 0.52), (cx + 0.10, 0.60)], 0.006), '#2a2a2a', sh=0)
    S(cv, rot(rrect(cx + 0.05, 0.60, cx + 0.17, 0.68, 0.01), -12, cx + 0.11, 0.64), '#c8302a', bv=0.006, gl=0.4, sh=0.3)
    D(cv, ell(cx + 0.08, 0.62, 0.008), '#f2e8d8')


@tech('information', mark=False)
def hz_tech_digital_heritage(cv):
    """a Gothic arch, half stone, half a scanned point cloud"""
    cx, base = 0.5, 0.90
    outer = union(rect(cx - 0.32, 0.46, cx + 0.32, base), ell(cx - 0.32 + 0.64 * 0.5, 0.46, 0.32, 0.36) * band(-9, 0.46))
    pts_l = bez((cx - 0.32, 0.46), (cx - 0.30, 0.20), (cx, 0.10), 16)
    pts_r = bez((cx, 0.10), (cx + 0.30, 0.20), (cx + 0.32, 0.46), 16)
    outer = poly([(cx - 0.32, base)] + pts_l + pts_r[1:] + [(cx + 0.32, base)])
    il = bez((cx - 0.18, 0.50), (cx - 0.17, 0.30), (cx, 0.24), 14)
    ir = bez((cx, 0.24), (cx + 0.17, 0.30), (cx + 0.18, 0.50), 14)
    inner = poly([(cx - 0.18, base)] + il + ir[1:] + [(cx + 0.18, base)])
    arch = sub(outer, inner)
    left = arch * (XN < cx)
    S(cv, left, hgrad('#e4dccc', '#8a8274', cx - 0.32, cx), bv=0.02, gl=0.25, sh=0.4, ol=0.55)
    cv.over('#6a6458', lines([((cx - 0.32, y), (cx - 0.18, y)) for y in np.arange(0.52, base, 0.08)], 0.006) * left * 0.5)
    right = arch * (XN >= cx)
    rng = cv.rng
    for _ in range(420):
        x, y = cx + 0.33 * rng.random(), 0.08 + 0.83 * rng.random()
        if right[min(int(y * (right.shape[0] - 1)), right.shape[0] - 1), min(int((x - XMIN) / (XMAX - XMIN) * (right.shape[1] - 1)), right.shape[1] - 1)] > 0.5:
            cv.glow(ell(x, y, 0.006), '#5ae8ff', 0.008, 0.25)
            cv.over('#bff8ff', ell(x, y, 0.0055))
    cv.add('#5ae8ff', line([(cx, 0.06), (cx, 0.94)], 0.006) * 0.6)


@tech('stellar', field='moon', mark=False, horizon=0.46, sky_body='earth', sky_pos=(0.80, 0.24, 0.09))
def hz_tech_off_world_heritage(cv):
    """the first bootprints kept as they are: one clear bootprint in the regolith, a low marker rope round it"""
    cx, cy = 0.50, 0.71
    posts = [(0.16, 0.58), (0.84, 0.58), (0.94, 0.86), (0.06, 0.86)]
    def post(x, y, s_):
        S(cv, rect(x - 0.012 * s_, y - 0.10 * s_, x + 0.012 * s_, y), '#d8dce2', bv=0.004, gl=0.5, sh=0.3, ol=0.5)
        S(cv, ell(x, y - 0.10 * s_, 0.016 * s_, 0.012 * s_), '#e8a030', bv=0.003, gl=0.4, sh=0.1)
    def rope(a, b, s_):
        (x0, y0), (x1, y1) = a, b
        thin(cv, line(bez((x0, y0 - 0.09 * s_), ((x0 + x1) / 2, (y0 + y1) / 2 - 0.04 * s_), (x1, y1 - 0.09 * s_), 16), 0.007), '#e8a030', sh=0.2, ol=0.4)
    for (x, y) in posts[:2]:
        post(x, y, 0.8)
    rope(posts[0], posts[1], 0.8)
    rope(posts[1], posts[2], 0.9)
    rope(posts[3], posts[0], 0.9)
    # the print: broad toe, narrow waist, round heel; pressed into the dust (shadowed lip, lit far wall), faint bars
    sole = rot(union(ell(cx, cy - 0.11, 0.10, 0.12), ell(cx, cy + 0.14, 0.075, 0.085),
                     poly([(cx - 0.09, cy - 0.10), (cx + 0.09, cy - 0.10), (cx + 0.065, cy + 0.14), (cx - 0.065, cy + 0.14)])), -18, cx, cy)
    sole = ndi_scale(sole, k=0.72, cy=cy)
    sh_ = np.clip(sole - np.roll(np.roll(sole, 6, axis=0), 6, axis=1), 0, 1)
    lit = np.clip(np.roll(np.roll(sole, -6, axis=0), -6, axis=1) - sole, 0, 1)
    cv.mul(blur(sole, 0.004), 0.72)
    cv.mul(blur(sh_, 0.004), 0.55)
    cv.add('#f4f0e8', blur(lit, 0.003) * 0.45)
    for k in range(-7, 8):
        bar = rot(rect(cx - 0.11, cy + k * 0.028 - 0.005, cx + 0.11, cy + k * 0.028 + 0.005), -18, cx, cy)
        cv.add('#d8d2c8', ndi_scale(bar, k=0.72, cy=cy) * np.clip(sole - blur(sh_, 0.01) * 2, 0, 1) * 0.16)
    rope(posts[2], posts[3], 1.0)
    for (x, y) in posts[2:]:
        post(x, y, 1.0)


def ndi_scale(m, k=0.45, cy=0.70):
    """squash a mask vertically about cy (a print seen at a low angle)"""
    from scipy import ndimage as ndi_
    H = m.shape[0]
    yy = np.arange(H)[:, None] / (H - 1)
    src = (cy + (yy - cy) / k) * (H - 1)
    xx = np.arange(m.shape[1])[None, :]
    return ndi_.map_coordinates(m, [np.broadcast_to(src, m.shape), np.broadcast_to(xx, m.shape)], order=1, mode='constant')


# ===================================================================================== buildings, Monument Protection (Atomic)
@building('atomic', 'interior')
def hz_monuments_office(cv):
    """an inventory of monuments: an open register of numbered entries, a church sketched on its page, a round stamp"""
    cv.fill(vgrad('#6a4a30', '#3a2616', 0.0, 1.0))
    S(cv, poly([(0.06, 0.30), (0.94, 0.30), (0.98, 0.90), (0.02, 0.90)]), '#2e3a2a', bv=0.01, gl=0.2, sh=0.4)   # green desk blotter
    for side in (-1, 1):
        pg = poly([(0.5, 0.36), (0.5 + side * 0.42, 0.34), (0.5 + side * 0.44, 0.82), (0.5, 0.86)])
        S(cv, pg, vgrad('#f4ecd8', '#d8ccb0', 0.34, 0.86), bv=0.01, gl=0.2, sh=0.4, ol=0.5)
    cv.mul(blur(rect(0.47, 0.36, 0.53, 0.86), 0.01) * 0.5)
    entry_lines(cv, 0.12, 0.44, 0.42, 0.80, 8)
    m = facade_m(0.72, 0.74, 0.26, 0.34)
    cv.over('#3a2a1e', sub(blur(m, 0.002), ndi.grey_erosion(m, size=(5, 5))) * 0.9)
    cv.over('#3a2a1e', facade_details(0.72, 0.74, 0.26, 0.34, 0.005) * 0.8)
    S(cv, ell(0.80, 0.84, 0.10, 0.10), '#b8302a', bv=0.02, gl=0.4, sh=0.4)          # the inspector's stamp, its round face
    D(cv, ring(0.80, 0.84, 0.065, 0.065, 0.012), '#8a1e18')
    D(cv, star(0.80, 0.84, 0.035, 5, 0.45), '#8a1e18')


@building('atomic', 'workshop')
def hz_restoration_workshop(cv):
    """a mason's mallet and chisel on a carved block; a detached fresco fragment on the wall"""
    fr = poly([(0.20, 0.10), (0.62, 0.08), (0.72, 0.20), (0.66, 0.44), (0.40, 0.48), (0.22, 0.40)])
    S(cv, fr, '#e0d4b8', bv=0.006, gl=0.0, sh=0.4, ol=0.55)
    cv.over(vgrad('#6a90b0', '#a8b8b8', 0.08, 0.48), fr * 0.85)
    cv.over('#d8c08a', ell(0.44, 0.30, 0.10, 0.12) * fr * 0.7)
    cv.over('#a85a3a', poly([(0.36, 0.48), (0.42, 0.34), (0.50, 0.34), (0.56, 0.48)]) * fr * 0.7)
    cv.over('#f2e8d0', ring(0.44, 0.20, 0.05, 0.05, 0.012) * fr * 0.6)
    tex(cv, fr, 0.4, 25)
    cv.over('#6a5a4a', lines([((0.30, 0.14), (0.38, 0.30)), ((0.54, 0.12), (0.60, 0.40))], 0.004) * fr * 0.5)
    blk = rect(0.14, 0.56, 0.86, 0.92)
    S(cv, blk, vgrad('#e0c494', '#a07a4a', 0.56, 0.92), bv=0.02, gl=0.2, sh=0.45, ol=0.6)
    tex(cv, blk, 0.25, 30)
    for k in range(5):                                                                    # a carved rosette frieze
        x = 0.24 + 0.13 * k
        D(cv, star(x, 0.74, 0.05, 6, 0.55), '#c8a070', depth=-1 if k % 2 else 1)
    S(cv, rot(rect(0.40, 0.50, 0.80, 0.53), -18, 0.6, 0.515), '#a8acb2', bv=0.006, gl=0.7, sh=0.35)        # chisel
    S(cv, rot(rect(0.70, 0.49, 0.80, 0.545), -18, 0.75, 0.515), '#6a4a2a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, rot(rect(0.18, 0.47, 0.42, 0.50), 20, 0.3, 0.485), '#8a5a30', bv=0.006, gl=0.3, sh=0.35)           # mallet handle
    S(cv, rot(rrect(0.10, 0.36, 0.22, 0.54, 0.03), 20, 0.16, 0.45), '#b07a44', bv=0.02, gl=0.3, sh=0.4)


@building('atomic', 'meadow', tod='day', horizon=0.46, clouds=0.4)
def hz_open_air_museum(cv):
    """old farm buildings moved to a hillside park: a turf-roofed log house, a small stave church, visitors"""
    ridge(cv, [(0.0, 0.62), (0.4, 0.52), (1.0, 0.58)], '#6aa84a', '#4a8a3a', y_bottom=1.05)
    cx_ = 0.77
    S(cv, rect(cx_ - 0.10, 0.56, cx_ + 0.10, 0.70), vgrad('#8a5a34', '#4a2e1a', 0.56, 0.70), bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    cv.over('#3a2414', lines([((x, 0.56), (x, 0.70)) for x in np.arange(cx_ - 0.09, cx_ + 0.10, 0.025)], 0.004) * 0.6)
    D(cv, union(rect(cx_ - 0.025, 0.62, cx_ + 0.025, 0.70), ell(cx_, 0.62, 0.025, 0.02)), '#2a1a10', depth=-1)
    for (w_, yb, yt) in ((0.15, 0.57, 0.47), (0.10, 0.47, 0.38), (0.065, 0.38, 0.30)):
        S(cv, poly([(cx_ - w_, yb), (cx_ - w_ * 0.45, yt), (cx_ + w_ * 0.45, yt), (cx_ + w_, yb)]), vgrad('#5a4030', '#2a1a12', yt, yb), bv=0.006, gl=0.25, sh=0.35, ol=0.55)
        cv.over('#7a5a40', lines([((cx_ - w_ * f, yb - (yb - yt) * (1 - f) / 0.55), (cx_ - w_ * f + 0.001, yb)) for f in ()], 0.003))
        S(cv, rect(cx_ - w_ * 0.45, yt - 0.03, cx_ + w_ * 0.45, yt), '#7a4e2c', bv=0.004, gl=0.2, sh=0.3)
    S(cv, poly([(cx_ - 0.025, 0.27), (cx_, 0.14), (cx_ + 0.025, 0.27)]), '#3a2418', bv=0.004, gl=0.25, sh=0.3, ol=0.55)
    for k in (-1, 1):                                                                   # the carved ridge heads
        thin(cv, curve([(cx_ + k * 0.04, 0.38), (cx_ + k * 0.07, 0.34), (cx_ + k * 0.08, 0.36)], 0.008), '#2a1a10', sh=0)
    log_house(cv, 0.36, 0.80, 0.46, 0.20)
    thin(cv, curve([(0.30, 1.0), (0.46, 0.90), (0.62, 0.84), (0.72, 0.72)], 0.03), '#c8b088', sh=0, ol=0.2)
    figure(cv, 0.58, 0.92, 0.16, d=1, pose='walk', coat='#2a5a9a', legs='#3a3a40', hat='hair')
    figure(cv, 0.66, 0.88, 0.14, d=1, pose='walk', coat='#c83a3a', robe='#c83a3a', hat='bun')


@building('atomic', 'desert', tod='night', horizon=0.54, ground='#a8804a', clouds=0.0)
def hz_antiquities_guard_post(cv):
    """a warden's hut and lantern by a fenced excavation, broken amphorae in the trench"""
    tr = poly([(0.10, 0.70), (0.66, 0.66), (0.72, 0.86), (0.06, 0.92)])
    cv.over('#4a3018', tr)
    cv.over('#6a4a28', poly([(0.10, 0.70), (0.66, 0.66), (0.64, 0.72), (0.12, 0.76)]) * 0.8)
    for (x, y, a) in ((0.22, 0.84, 30), (0.40, 0.80, -20), (0.54, 0.82, 70)):
        am = rot(union(ell(x, y, 0.05, 0.025), poly([(x + 0.04, y - 0.01), (x + 0.09, y - 0.005), (x + 0.09, y + 0.005), (x + 0.04, y + 0.01)])), a, x, y)
        S(cv, am, '#c8703a', bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(0.30, 0.88), (0.34, 0.86), (0.36, 0.89)]), '#b8602a', bv=0.003, sh=0.2)
    for x in np.linspace(0.06, 0.70, 7):
        thin(cv, line([(x, 0.66 + (x - 0.06) * -0.05 + 0.02), (x, 0.58 + (x - 0.06) * -0.05)], 0.012), '#5a4028', sh=0.2)
    thin(cv, lines([((0.06, 0.63), (0.70, 0.60)), ((0.06, 0.67), (0.70, 0.64))], 0.006), '#8a8478', sh=0)
    h = house(cv, 0.82, 0.70, 0.26, 0.22, wall='#c8a878', roof='flat', windows='none', door=True, doorc='#2a1e14')
    D(cv, rect(0.74, 0.54, 0.80, 0.60), '#ffd070')
    cv.glow(rect(0.74, 0.54, 0.80, 0.60), '#ffc040', 0.04, 0.6)
    thin(cv, line([(0.92, 0.70), (0.92, 0.40)], 0.012), '#3a2a1a')
    glowdot(cv, 0.92, 0.38, 0.022, '#ffd870')
    cv.add('#ffc060', np.clip(1 - np.hypot(XN - 0.92, YN - 0.40) / 0.45, 0, 1) ** 2 * 0.35)


@building('atomic', 'interior')
def hz_building_archive(cv):
    """measured drawings of old buildings: rolls in pigeonholes, a church elevation pinned on a board"""
    cv.fill(vgrad('#8a6a48', '#5a4028', 0.0, 1.0))
    S(cv, rect(0.04, 0.10, 0.44, 0.96), '#7a4e2a', bv=0.01, gl=0.2, sh=0.4)
    for r in range(5):
        for c in range(3):
            x0, y0 = 0.07 + c * 0.12, 0.13 + r * 0.165
            D(cv, rect(x0, y0, x0 + 0.105, y0 + 0.145), '#2a1a10', depth=-1)
            for (dx, dy) in ((0.028, 0.10), (0.072, 0.10), (0.050, 0.05)):
                S(cv, ell(x0 + dx, y0 + dy, 0.022, 0.022), '#f2ecdc', bv=0.006, gl=0.3, sh=0.25)
                D(cv, ell(x0 + dx, y0 + dy, 0.008, 0.008), '#c8c0a8')
    S(cv, rect(0.48, 0.14, 0.96, 0.84), '#1e4a8a', bv=0.01, gl=0.3, sh=0.45, ol=0.6)
    m = facade_m(0.72, 0.78, 0.36, 0.56)
    cv.over('#e8f0ff', sub(blur(m, 0.002), ndi.grey_erosion(m, size=(5, 5))) * 0.9)
    cv.over('#e8f0ff', facade_details(0.72, 0.78, 0.36, 0.56, 0.006) * 0.8)
    for (x, y) in ((0.51, 0.17), (0.93, 0.17), (0.51, 0.81), (0.93, 0.81)):
        S(cv, ell(x, y, 0.014), '#c83a2a', bv=0.004, gl=0.6, sh=0.2)


# ===================================================================================== World Wonders
def bell_tower(cv, cx, base, h, col=FALU):
    """a tall Swedish wooden bell tower: a tapering timber stage, an open belfry, a steep shingled spire"""
    w = h * 0.30
    body = poly([(cx - w / 2, base), (cx - w * 0.30, base - h * 0.52), (cx + w * 0.30, base - h * 0.52), (cx + w / 2, base)])
    S(cv, body, hgrad(lighten(col, 0.15), darken(col, 0.3), cx - w / 2, cx + w / 2), bv=0.008, gl=0.2, sh=0.4, ol=0.6)
    cv.over(darken(col, 0.45), lines([((x, base), (cx + (x - cx) * 0.6, base - h * 0.52)) for x in np.linspace(cx - w * 0.45, cx + w * 0.45, 6)], mw(0.005, 0.002)) * body * 0.5)
    S(cv, poly([(cx - w * 0.42, base - h * 0.52), (cx + w * 0.42, base - h * 0.52), (cx + w * 0.34, base - h * 0.56), (cx - w * 0.34, base - h * 0.56)]), '#3a2a22', bv=0.004, sh=0.3)
    bel = rect(cx - w * 0.28, base - h * 0.70, cx + w * 0.28, base - h * 0.56)
    S(cv, bel, darken(col, 0.1), bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    for x in (cx - w * 0.14, cx + w * 0.14):
        D(cv, rect(x - w * 0.07, base - h * 0.68, x + w * 0.07, base - h * 0.58), '#1a1210', depth=-1)
    S(cv, poly([(cx - w * 0.36, base - h * 0.70), (cx, base - h), (cx + w * 0.36, base - h * 0.70)]), vgrad('#5a4a40', '#2a201c', base - h, base - h * 0.7), bv=0.008, gl=0.25, sh=0.35, ol=0.6)
    thin(cv, line([(cx, base - h), (cx, base - h * 1.06)], mw(0.008, 0.003)), '#c8a040', sh=0)


@wonder('atomic', 'country', tod='dusk', horizon=0.56, ground='#5a8a3a', people='none', clouds=0.25, sun=(0.10, 0.44, 0.04, '#ffe0a0'))
def hz_skansen(cv):
    """Skansen, Djurgarden, Stockholm (Artur Hazelius, 1891): the first open-air museum - farmhouses, a church, a
    bell tower and workshops of old Sweden rebuilt on the hill above the city's water."""
    hz = 0.56
    # the water below and the city's spires across the bay
    cv.over(vgrad('#8ab0c8', '#4a7898', hz - 0.04, hz + 0.10), band(hz - 0.04, hz + 0.12))
    water(cv, band(hz - 0.04, hz + 0.12), '#8ab0c8', '#4a7898', hz - 0.04, hz + 0.12, n=10, a=0.35)
    for i, x in enumerate(np.arange(XL, XR, 0.035)):
        hh = 0.015 + 0.02 * ((i * 7) % 5) / 4
        cv.over(('#b8aa96', '#a89a8a', '#c8b8a0', '#9a8e84')[i % 4], rect(x, hz - 0.035 - hh, x + 0.036, hz - 0.03) * (0.85 if not ICON else 0.7))
    for x in ((0.62, 0.74, 0.84, 0.94) if ICON else (-0.10, 0.02, 0.62, 0.78, 0.90, 1.04, 1.18)):
        h = 0.05 + 0.04 * ((x * 37) % 1)
        S(cv, rect(x - 0.012, hz - 0.04 - h, x + 0.012, hz - 0.03), '#8a8a90', bv=0.002, sh=0.1, ol=0.3)
        S(cv, poly([(x - 0.014, hz - 0.04 - h), (x, hz - 0.10 - h), (x + 0.014, hz - 0.04 - h)]), '#4a7a6a', bv=0.002, sh=0.1, ol=0.3)
    cv.over('#7a8090', band(hz - 0.045, hz - 0.03) * (0.5 if ICON else 0.7))
    # the hill
    hill = blob([(XL, 0.70), (0.0, 0.62), (0.30, 0.56), (0.60, 0.58), (0.90, 0.66), (XR, 0.74), (XR, 1.05), (XL, 1.05)])
    S(cv, hill, vgrad('#6aa04a', '#3a6a2a', 0.56, 1.0), bv=0.02, gl=0.1, sh=0.3, ol=0.4)
    if ICON:
        birch_(cv, 0.14, 0.86, 0.36, lean=-0.02)
        birch_(cv, 0.82, 0.90, 0.32, lean=0.02)
        bell_tower(cv, 0.48, 0.88, 0.80)
        return
    birch_(cv, -0.18, 0.84, 0.30)
    log_house(cv, 0.02, 0.80, 0.22, 0.12, paint=FALU, roof='shingle')
    birch_(cv, 0.18, 0.78, 0.30, lean=-0.02)
    bell_tower(cv, 0.36, 0.76, 0.56)
    birch_(cv, 0.50, 0.70, 0.26)
    X.windmill(cv, 0.68, 0.70, 0.36, col='#7a5a3a', blade='#e8dcc0')
    log_house(cv, 0.98, 0.84, 0.26, 0.14)
    birch_(cv, 1.16, 0.86, 0.30, lean=0.02)
    thin(cv, curve([(XL, 0.98), (0.2, 0.92), (0.5, 0.94), (0.8, 0.90), (XR, 0.96)], 0.035), '#d8c8a0', sh=0, ol=0.2)
    # women in folk costume with baskets, a glass-blower at his open door
    for (x, d_, c, ap) in ((0.30, 1, '#2a3a7a', '#e8d040'), (0.46, 1, '#a82a2a', '#f2f0e8'), (0.58, -1, '#2a5a3a', '#e8d040')):
        P = figure(cv, x, 0.96, 0.18, d=d_, pose='carry', coat=c, robe=c, hat='coif', hatc='#f4f0e4', skin=SKINS[0])
        hx, hy = P['a1'][1]
        basket(cv, hx + d_ * 0.01, hy + 0.02, 0.05, 0.03, heap='#c8a050')
    D(cv, rect(0.95, 0.76, 0.99, 0.84), '#ffb050')
    cv.glow(rect(0.95, 0.76, 0.99, 0.84), '#ff9030', 0.03, 0.6)
    P = figure(cv, 0.91, 0.92, 0.17, d=1, pose='hold', coat='#5a4a3a', legs='#3a3028', hat='hair')
    hx, hy = P['a1'][1]
    thin(cv, line([(hx, hy), (hx + 0.06, hy - 0.02)], 0.004), '#3a3a3a', sh=0)
    glowdot(cv, hx + 0.065, hy - 0.022, 0.008, '#ff9a40')


@wonder('atomic', 'town', tod='day', horizon=0.80, people='none', clouds=0.35)
def hz_warsaw_old_town_reconstruction(cv):
    """The Old Town of Warsaw, destroyed in 1944 and rebuilt 1945-1960s from old drawings and Bellotto's paintings:
    the Market Square's tall burgher houses, the castle tower behind."""
    cols = ['#d8a048', '#c86a4a', '#e8dcc0', '#7aa070', '#d88a7a', '#c8b060', '#9ab0c8', '#b84a3a']
    if not ICON:
        # the castle's clock tower behind the roofs
        S(cv, rect(1.06, 0.12, 1.14, 0.60), hgrad('#e8a878', '#a8684a', 1.06, 1.14), bv=0.006, gl=0.2, sh=0.3)
        S(cv, poly([(1.05, 0.12), (1.10, 0.0), (1.15, 0.12)]), '#3a5a4a', bv=0.006, sh=0.2)
        D(cv, ell(1.10, 0.20, 0.022), '#f2e8c8')
    xs = np.linspace(0.06, 0.94, 7) if ICON else np.linspace(XMIN + 0.04, XMAX - 0.04, 16)
    w = (xs[1] - xs[0]) * 1.01
    for i, x in enumerate(xs):
        h = (0.50 + 0.10 * ((i * 7) % 3) / 2) if ICON else (0.42 + 0.08 * ((i * 7) % 3) / 2)
        if not ICON and i in (5, 12):
            hb = h * 0.62
            burgher(cv, x, 0.70, w, hb, '#a8583a', top='flat')
            cv.over('#5a2414', lines([((x - w / 2, y), (x + w / 2, y)) for y in np.arange(0.70 - hb, 0.70, 0.012)], 0.0015) * rect(x - w / 2, 0.70 - hb - 0.02, x + w / 2, 0.70) * 0.5)
            cv.over('#a8583a', poly([(x - w / 2, 0.70 - hb), (x - w / 4, 0.70 - hb - 0.03), (x, 0.70 - hb - 0.01), (x + w / 4, 0.70 - hb - 0.04), (x + w / 2, 0.70 - hb)]))
            scaffold(cv, x - w * 0.55, x + w * 0.55, 0.70 - hb - 0.04, 0.70, nx=4, ny=4)
            continue
        burgher(cv, x, 0.82 if ICON else 0.70, w, h, cols[i % len(cols)], top=('gable', 'flat', 'step')[i % 3])
    si = 2 if ICON else 9
    scaffold(cv, xs[si] - w * 0.55, xs[si] + w * 0.55, (0.82 if ICON else 0.70) - (0.56 if ICON else 0.48), 0.82 if ICON else 0.70, nx=4, ny=5)
    cv.over(vgrad('#b8b0a0', '#8a8478', 0.82 if ICON else 0.70, 1.0), band(0.82 if ICON else 0.70, 1.02))
    cv.over('#6a6458', lines([((x, 0.70), (0.5 + (x - 0.5) * 2.5, 1.02)) for x in np.linspace(-0.2, 1.2, 15)], mw(0.004, 0.0015)) * band(0.70, 1.02) * 0.3)
    # a small bronze fountain in the square
    fx, fb = (0.50, 0.95) if ICON else (0.50, 0.90)
    s = 0.14 if ICON else 0.10
    S(cv, ell(fx, fb, s * 1.4, s * 0.30), '#8a8478', bv=0.01, gl=0.3, sh=0.4)
    D(cv, ell(fx, fb - s * 0.06, s * 1.2, s * 0.20), '#6a9ab8', depth=-1)
    S(cv, union(rect(fx - s * 0.12, fb - s * 0.9, fx + s * 0.12, fb - s * 0.1), ell(fx, fb - s * 0.9, s * 0.42, s * 0.12)), '#5a6a4a', bv=0.006, gl=0.5, sh=0.3)
    cv.add('#dff4ff', line(bez((fx, fb - s), (fx + s * 0.5, fb - s * 1.4), (fx + s * 0.9, fb - s * 0.2), 10), mw(0.010, 0.004)) * 0.7)
    cv.add('#dff4ff', line(bez((fx, fb - s), (fx - s * 0.5, fb - s * 1.4), (fx - s * 0.9, fb - s * 0.2), 10), mw(0.010, 0.004)) * 0.7)
    if ICON:
        return
    # masons with salvaged bricks; the architect compares the facade with an old painted view
    for (x, d_, p) in ((0.14, 1, 'work'), (0.24, -1, 'carry'), (0.76, 1, 'work')):
        figure(cv, x, 0.96, 0.20, d=d_, pose=p, coat='#6a6a70', legs='#3a3a40', hat='cap')
    for (x, y) in ((0.18, 0.95), (0.20, 0.93), (0.22, 0.95), (0.80, 0.96)):
        S(cv, rect(x - 0.015, y - 0.01, x + 0.015, y), '#a84a2a', bv=0.002, sh=0.2)
    bx, by = 0.98, 0.70
    thin(cv, lines([((bx - 0.05, 0.96), (bx, by)), ((bx + 0.05, 0.96), (bx, by)), ((bx, 0.96), (bx, by + 0.02))], 0.006), '#6a4a2a', sh=0.2)
    S(cv, rect(bx - 0.08, by - 0.10, bx + 0.08, by + 0.02), '#5a4a2a', bv=0.006, gl=0.3, sh=0.3)
    pic = rect(bx - 0.07, by - 0.09, bx + 0.07, by + 0.01)
    cv.over(vgrad('#9ab8d0', '#d8c8a0', by - 0.09, by - 0.03), pic)
    for i, x in enumerate(np.linspace(bx - 0.06, bx + 0.06, 6)):
        cv.over(cols[i], rect(x - 0.01, by - 0.05 - 0.01 * (i % 2), x + 0.01, by + 0.01) * pic)
    figure(cv, 1.12, 0.97, 0.21, d=-1, pose='point', coat='#3a3a44', legs='#2a2a30', hat='hair')


# ===================================================================================== buildings, Digital Heritage (Information)
@building('information', 'city', tod='day', horizon=0.66)
def hz_heritage_agency(cv):
    """a modern agency block keeping an old classical portico in its front; a planning map on an easel"""
    S(cv, rect(0.12, 0.10, 0.88, 0.86), vgrad('#9ac4e0', '#4a7a9a', 0.10, 0.86), bv=0.01, gl=0.8, sh=0.4, ol=0.6)
    cv.over('#2a4a6a', lines([((x, 0.10), (x, 0.86)) for x in np.arange(0.16, 0.88, 0.06)] + [((0.12, y), (0.88, y)) for y in np.arange(0.16, 0.86, 0.07)], mw(0.006, 0.002)) * 0.6)
    cv.add('#ffffff', poly([(0.12, 0.10), (0.30, 0.10), (0.12, 0.40)]) * 0.25)
    S(cv, poly([(0.22, 0.40), (0.50, 0.28), (0.78, 0.40)]), '#f2eee4', bv=0.01, gl=0.3, sh=0.4, ol=0.55)
    D(cv, poly([(0.30, 0.38), (0.50, 0.31), (0.70, 0.38)]), '#d8d2c4')
    S(cv, rect(0.20, 0.40, 0.80, 0.44), '#ece6da', bv=0.006, sh=0.3)
    for x in np.linspace(0.26, 0.74, 5):
        S(cv, rect(x - 0.025, 0.44, x + 0.025, 0.82), hgrad('#ffffff', '#b8b2a4', x - 0.025, x + 0.025), bv=0.008, gl=0.3, sh=0.3)
    S(cv, rect(0.18, 0.82, 0.82, 0.88), '#d8d2c4', bv=0.006, sh=0.3)
    thin(cv, lines([((0.84, 0.96), (0.88, 0.70)), ((0.94, 0.96), (0.88, 0.70)), ((0.88, 0.96), (0.88, 0.72))], 0.008), '#6a4a2a', sh=0.2)
    S(cv, rect(0.80, 0.62, 0.96, 0.76), '#f2ecd8', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#5a9a4a', blob([(0.82, 0.66), (0.86, 0.63), (0.90, 0.66), (0.88, 0.72), (0.83, 0.72)]) * 0.8)
    cv.over('#4a7ab0', line([(0.81, 0.70), (0.86, 0.68), (0.95, 0.65)], 0.004) * 0.9)


@building('information', 'lab')
def hz_heritage_data_centre(cv):
    """a server rack, and on the wall screen a cathedral front captured as a cloud of coloured points"""
    S(cv, rect(0.06, 0.16, 0.30, 0.92), vgrad('#3a3e46', '#1a1c22', 0.16, 0.92), bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    for y in np.arange(0.20, 0.88, 0.06):
        D(cv, rect(0.09, y, 0.27, y + 0.045), '#2a2e36')
        for k in range(3):
            cv.over(('#5ae05a', '#ffb040', '#5ac8ff')[k], ell(0.12 + 0.02 * k, y + 0.022, 0.006) * 0.9)
    def pc(cv):
        cv.fill(vgrad('#0a1020', '#141c34', 0.12, 0.80))
        m = facade_m(0.66, 0.74, 0.40, 0.56)
        rng = cv.rng
        for _ in range(2200):
            x, y = 0.44 + 0.44 * rng.random(), 0.16 + 0.60 * rng.random()
            iy = min(int(y * (m.shape[0] - 1)), m.shape[0] - 1)
            ix = min(int((x - XMIN) / (XMAX - XMIN) * (m.shape[1] - 1)), m.shape[1] - 1)
            if m[iy, ix] > 0.5:
                c = mix('#5ae8ff', '#ffb040', (0.74 - y) / 0.56)
                cv.over(c, ell(x, y, 0.0045))
    screen(cv, 0.40, 0.12, 0.94, 0.80, pc)


@building('information', 'interior')
def hz_replica_gallery(cv):
    """a full-size copy of a painted cave: red and black aurochs and horses on the rock, soft lamps, a visitor"""
    cv.fill(rgrad(0.5, 0.40, 0.75, '#d8a870', '#3a2210', 1.0))
    tex(cv, band(-1, 2), 0.35, 22)
    cave_beast(cv, 0.42, 0.30, 0.38, d=1, kind='aurochs', col='#2a1a14')
    cave_beast(cv, 0.70, 0.54, 0.28, d=-1, kind='horse', col='#a8321e')
    cave_beast(cv, 0.26, 0.58, 0.24, d=1, kind='horse', col='#8a2a1a')
    for x in (0.12, 0.88):
        cv.add('#ffd8a0', np.clip(1 - np.hypot(XN - x, YN - 0.94) / 0.5, 0, 1) ** 2 * 0.4)
        glowdot(cv, x, 0.94, 0.02, '#fff0c0')
    figure(cv, 0.58, 1.02, 0.40, d=-1, pose='stand', coat='#1a1410', legs='#1a1410', skin='#1a1410', hat='hair', hatc='#1a1410', sh=0)


@building('information', 'underwater')
def hz_underwater_heritage_station(cv):
    """an archaeologist diver with a lamp measuring a wooden wreck through a grid frame"""
    for k in range(7):                                                                   # wreck ribs and keel
        x = 0.14 + 0.11 * k
        thin(cv, curve([(x, 0.90), (x - 0.02, 0.76), (x + 0.01, 0.62 + 0.03 * abs(k - 3))], 0.028), '#5a3a20', sh=0.3, ol=0.5)
    S(cv, rect(0.08, 0.86, 0.92, 0.91), '#4a3018', bv=0.006, gl=0.2, sh=0.3)
    cv.over('#3a5a50', band(0.88, 1.02) * 0.6)
    g = lines([((0.20, 0.70), (0.80, 0.70)), ((0.80, 0.70), (0.86, 0.92)), ((0.86, 0.92), (0.14, 0.92)), ((0.14, 0.92), (0.20, 0.70)),
               ((0.50, 0.70), (0.50, 0.92)), ((0.17, 0.81), (0.83, 0.81))], 0.012)
    thin(cv, g, '#e8c030', sh=0.2)
    # the diver, swimming level, lamp beam on the timbers
    dx, dy = 0.50, 0.38
    cv.add('#fff0b0', blur(poly([(dx + 0.16, dy + 0.02), (dx + 0.22, dy + 0.01), (0.86, 0.80), (0.56, 0.84)]), 0.03) * 0.35)
    S(cv, rect(dx - 0.14, dy - 0.07, dx + 0.02, dy - 0.03), '#e8e030', bv=0.01, gl=0.5, sh=0.3)            # tank
    S(cv, ell(dx, dy, 0.18, 0.05), '#1a1c22', bv=0.02, gl=0.4, sh=0.3)
    S(cv, ell(dx + 0.20, dy - 0.01, 0.05, 0.045), '#1a1c22', bv=0.01, gl=0.4, sh=0.3)
    D(cv, ell(dx + 0.22, dy - 0.01, 0.03, 0.025), '#7ab8d8')
    for k in (-1, 1):
        thin(cv, line([(dx - 0.16, dy + k * 0.01), (dx - 0.30, dy + k * 0.04)], 0.03), '#1a1c22', sh=0.2)
        S(cv, rot(ell(dx - 0.34, dy + k * 0.05, 0.06, 0.018), k * 15, dx - 0.34, dy + k * 0.05), '#e8e030', bv=0.006, sh=0.2)
    thin(cv, line([(dx + 0.06, dy + 0.03), (dx + 0.16, dy + 0.02)], 0.024), '#1a1c22', sh=0.2)
    glowdot(cv, dx + 0.18, dy + 0.02, 0.018, '#fff4c0')


@building('stellar', 'moon', horizon=0.52, sky_body='earth', sky_pos=(0.78, 0.20, 0.08))
def hz_landing_site_reserve(cv):
    """a historic landing site kept untouched: the lander's base stage, the bootprint trail, a ring of marker posts"""
    cx, base = 0.50, 0.74
    posts = [(cx + 0.40 * math.cos(t), base + 0.10 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
    def post(x, y):
        S(cv, rect(x - 0.01, y - 0.10, x + 0.01, y), '#d8dce2', bv=0.004, gl=0.5, sh=0.3)
        S(cv, rect(x - 0.014, y - 0.115, x + 0.014, y - 0.10), '#e8a030', bv=0.003, sh=0.1)
    for (x, y) in posts:
        if y <= base:
            post(x, y)
    for k in (-1, 1):
        thin(cv, line([(cx + k * 0.12, base - 0.12), (cx + k * 0.24, base + 0.02)], 0.014), '#c8ccd2')
        S(cv, ell(cx + k * 0.24, base + 0.02, 0.04, 0.012), '#9aa0a8', bv=0.003, sh=0.2)
    S(cv, poly([(cx - 0.16, base - 0.22), (cx + 0.16, base - 0.22), (cx + 0.18, base - 0.08), (cx - 0.18, base - 0.08)]),
      hgrad('#ffe080', '#a8741e', cx - 0.18, cx + 0.18), bv=0.012, gl=0.9, sh=0.4, ol=0.6)
    cv.over('#7a5a1a', lines([((cx - 0.06, base - 0.22), (cx - 0.07, base - 0.08)), ((cx + 0.06, base - 0.22), (cx + 0.07, base - 0.08))], 0.004) * 0.6)
    thin(cv, line([(cx, base - 0.08), (cx, base + 0.01)], 0.012), '#c8ccd2')
    rng = cv.rng
    for i in range(9):                                                                     # bootprint trail
        x, y = 0.24 + 0.06 * i, 0.94 - 0.012 * i + 0.012 * (i % 2)
        cv.mul(rot(ell(x, y, 0.016, 0.008), 10, x, y), 0.5)
    for (x, y) in posts:
        if y > base:
            post(x, y)


# ===================================================================================== capstone
def glass_case_model(cv, cx, base, s):
    """a plaster cathedral model under a tall glass case on a carved plinth"""
    S(cv, rect(cx - s * 0.42, base - s * 0.14, cx + s * 0.42, base), vgrad('#7a4a28', '#3a2010', base - s * 0.14, base), bv=s * 0.02, gl=0.3, sh=0.4, ol=0.6)
    cv.over('#2a1a0c', lines([((x, base - s * 0.12), (x, base - s * 0.02)) for x in np.linspace(cx - s * 0.36, cx + s * 0.36, 7)], mw(0.006, 0.002)) * 0.6)
    S(cv, rect(cx - s * 0.46, base - s * 0.17, cx + s * 0.46, base - s * 0.13), '#8a5a30', bv=s * 0.01, gl=0.4, sh=0.3)
    mb = base - s * 0.17
    m = facade_m(cx, mb, s * 0.56, s * 0.62)
    S(cv, m, hgrad('#ffffff', '#b8b4a8', cx - s * 0.28, cx + s * 0.28), bv=s * 0.02, gl=0.3, sh=0.3, ol=0.5)
    cv.over('#8a867a', facade_details(cx, mb, s * 0.56, s * 0.62, mw(0.006, 0.002)) * 0.8)
    case = rect(cx - s * 0.40, base - s * 0.86, cx + s * 0.40, mb)
    cv.over('#c8e0f0', case * 0.12)
    thin(cv, lines([((cx - s * 0.40, mb), (cx - s * 0.40, base - s * 0.86)), ((cx + s * 0.40, mb), (cx + s * 0.40, base - s * 0.86)),
                    ((cx - s * 0.40, base - s * 0.86), (cx + s * 0.40, base - s * 0.86))], mw(0.010, 0.004)), '#c8a050', sh=0.2)
    cv.add('#ffffff', lines([((cx - s * 0.32, base - s * 0.80), (cx - s * 0.18, base - s * 0.56)), ((cx + s * 0.20, base - s * 0.80), (cx + s * 0.30, base - s * 0.64))], mw(0.010, 0.004)) * 0.5)


@wonder('information', 'interior', national=True, people='none')
def hz_capstone_mend(cv):
    """A monuments commission of the nineteenth century (the type of the French Commission des monuments
    historiques, 1837): commissioners over drawings, the register of protected buildings, plaster models."""
    cv.fill(vgrad('#5a3a22', '#2e1c10', 0.0, 0.78))
    cv.over('#24160c', lines([((x, 0.0), (x, 0.78)) for x in np.arange(XMIN, XMAX, 0.12 if not ICON else 0.16)], mw(0.008, 0.003)) * 0.6)
    for x in np.arange(XMIN, XMAX, 0.12 if not ICON else 0.16):
        for (y0, y1) in ((0.06, 0.40), (0.46, 0.74)):
            D(cv, rect(x + 0.02, y0, x + (0.10 if not ICON else 0.14), y1), '#4e321e', depth=1)
    cv.over(vgrad('#4a2e1a', '#1e120a', 0.78, 1.0), band(0.78, 1.02))
    if ICON:
        cv.add('#ffe8c0', blur(ell(0.5, 0.42, 0.40, 0.40), 0.08) * 0.20)
        glass_case_model(cv, 0.5, 0.96, 0.92)
        return
    # the tall window with a Gothic tower outside
    wx0, wx1 = 0.86, 1.14
    wm = rect(wx0, 0.06, wx1, 0.62)
    cv.over(vgrad('#b8d0e4', '#e8ecf0', 0.06, 0.62), wm)
    S(cv, rect(0.98, 0.18, 1.04, 0.62) * wm, '#a8a49a', bv=0.004, sh=0.1)
    S(cv, poly([(0.97, 0.18), (1.01, 0.06), (1.05, 0.18)]) * wm, '#8a867c', bv=0.004, sh=0.1)
    thin(cv, lines([((wx0, 0.06), (wx0, 0.62)), ((wx1, 0.06), (wx1, 0.62)), ((1.0, 0.06), (1.0, 0.62)), ((wx0, 0.34), (wx1, 0.34)), ((wx0, 0.06), (wx1, 0.06))], 0.012), '#3a2414', sh=0.2)
    cv.add('#fff4e0', poly([(wx0, 0.62), (wx1, 0.62), (0.80, 1.0), (0.30, 1.0)]) * 0.12)
    S(cv, rect(0.24, 0.08, 0.54, 0.34), '#c8a050', bv=0.008, gl=0.6, sh=0.4, ol=0.6)           # a framed measured elevation
    cv.over('#e8dcc0', rect(0.26, 0.10, 0.52, 0.32))
    fm = facade_m(0.39, 0.30, 0.18, 0.18)
    cv.over('#6a4a2a', sub(blur(fm, 0.0015), ndi.grey_erosion(fm, size=(3, 3))) * 0.9)
    cv.over('#6a4a2a', facade_details(0.39, 0.30, 0.18, 0.18, 0.0015) * 0.8)
    thin(cv, line([(0.68, 0.0), (0.68, 0.10)], 0.004), '#c8a050', sh=0)                  # chandelier
    S(cv, ell(0.68, 0.13, 0.08, 0.02), '#c8a050', bv=0.004, gl=0.7, sh=0.3)
    for k in range(-3, 4):
        glowdot(cv, 0.68 + k * 0.024, 0.105 - 0.008 * (3 - abs(k)) * 0.3, 0.008, '#ffe8a0')
    cv.add('#ffe0a0', blur(ell(0.68, 0.14, 0.30, 0.20), 0.08) * 0.12)
    # side table with plaster models: a cathedral, a city gate
    S(cv, rect(-0.22, 0.56, 0.12, 0.60), '#6a4022', bv=0.006, gl=0.3, sh=0.4)
    m = facade_m(-0.12, 0.56, 0.12, 0.16)
    S(cv, m, '#f2f0ea', bv=0.004, gl=0.3, sh=0.3)
    S(cv, union(rect(0.0, 0.46, 0.10, 0.56), poly([(-0.005, 0.46), (0.05, 0.40), (0.105, 0.46)])), '#e8e4dc', bv=0.004, gl=0.3, sh=0.3)
    D(cv, ell(0.05, 0.53, 0.02, 0.03) * band(-9, 0.56), '#5a4a3a', depth=-1)
    # the long table with drawings and the open register; commissioners bending over it
    for (x, d_, c) in ((0.12, 1, '#2a2a30'), (0.30, 1, '#3a3430'), (0.66, -1, '#22262e'), (0.84, -1, '#2a2a30')):
        figure(cv, x, 0.92, 0.36, d=d_, pose='work', coat=c, legs='#1a1a1e', hat='hair', hatc='#5a5a5a' if x > 0.5 else '#2a1e16')
    S(cv, poly([(0.10, 0.70), (0.90, 0.70), (0.96, 0.78), (0.04, 0.78)]), '#5a3a1e', bv=0.008, gl=0.4, sh=0.4, ol=0.6)
    S(cv, rect(0.06, 0.78, 0.94, 0.82), '#3a2410', bv=0.004, sh=0.3)
    for (x, a, col) in ((0.22, -6, '#f2ead6'), (0.38, 4, '#e8dcc0'), (0.70, -3, '#f2ead6')):
        S(cv, rot(rect(x - 0.07, 0.71, x + 0.07, 0.76), a, x, 0.735), col, bv=0.003, gl=0.2, sh=0.2)
        fm = facade_m(x, 0.755, 0.06, 0.04) if x != 0.38 else union(rect(x - 0.04, 0.73, x + 0.04, 0.755), rect(x - 0.05, 0.725, x - 0.03, 0.755))
        cv.over('#5a4a3a', sub(fm, ndi.grey_erosion(fm, size=(3, 3))) * 0.8)
    for side in (-1, 1):
        S(cv, poly([(0.54, 0.715), (0.54 + side * 0.08, 0.71), (0.54 + side * 0.085, 0.765), (0.54, 0.77)]), '#f4ecd8', bv=0.003, gl=0.2, sh=0.3)
    entry_lines(cv, 0.465, 0.53, 0.725, 0.76, 4, w=0.0015)
    entry_lines(cv, 0.55, 0.615, 0.725, 0.76, 4, w=0.0015)
    glass_case_model(cv, 1.18, 0.96, 0.30)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_nm', procs=4)
