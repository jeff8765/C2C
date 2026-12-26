"""Horizons round 7 "Tapestry", batch TH - the thread "the Hearth" (food and drink): painter TH.

7 technology emblems (fin(cv, 'azure'), no badge), 9 ordinary buildings (bronze before the Industrial era, steel
from it on) and 5 wonders drawn as icon + splash from ONE scene function (4 World Wonders: gold; Les Halles is the
thread's National Wonder: silver). Technology icons show the OBJECT of the craft; building icons show the PLACE.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
from paint import *
import paint as _P
import kit as K
import kit_extra as X
from icons_r2_fw_a import rects, lines, ells, polys, fig, bez, blade
import kit_people as KP

ICON = (MODE == 'icon')


# ============================================================== helpers
def mw(i, o):
    """Mode-dependent size: thin things must survive the 6x reduction of an icon."""
    return i if ICON else o


OW = mw(0.012, 0.0045)


def sh(cv, m, col, bv=0.02, gl=0.3, sd=0.3, ol=0.55, ow=None, depth=1.0, grad=0.18, amb=0.5, sh_off=None):
    kw = {}
    if sh_off is not None:
        kw['sh_off'] = sh_off
    cv.shape(m, col, bevel=bv, depth=depth, gloss=gl, shadow=sd, outline=ol, ow=OW if ow is None else ow, grad=grad,
             ambient=amb, **kw)


def det(cv, m, col, bv=0.006, gl=0.2, ol=0.0, depth=1.0):
    """Detail sitting ON another shape (no shadow, no outline by default)."""
    cv.shape(m, col, bevel=bv, gloss=gl, shadow=0, outline=ol, ow=OW * 0.6, depth=depth)


def rp(p, c, deg):
    """Rotate point p about c by deg degrees COUNTER-clockwise on screen (matches paint.rot)."""
    a = math.radians(deg)
    dx, dy = p[0] - c[0], p[1] - c[1]
    return (c[0] + dx * math.cos(a) + dy * math.sin(a), c[1] - dx * math.sin(a) + dy * math.cos(a))


def lens(cx, cy, L, Wd, ang=0.0, soft=0.6):
    """Pointed lens (leaf, petal, fillet) of length L and width Wd, its axis ang degrees CCW from +x."""
    hl, hw = L / 2.0, Wd / 2.0
    r = (hl * hl + hw * hw) / (2 * hw)
    d = r - hw
    m = inter(ell(cx, cy - d, r, soft=soft), ell(cx, cy + d, r, soft=soft))
    return rot(m, ang, cx, cy) if ang else m


def spot(x, y, r):
    d = np.sqrt((XN - x) ** 2 + (YN - y) ** 2)
    return np.clip(1 - d / r, 0, 1) ** 2


def hardband(m, yc, w):
    """m restricted to |YN - yc| < w (yc may be an array: a curved band)."""
    return m * np.clip((w - np.abs(YN - yc)) * U / 1.5, 0, 1)


def edge_band(m, w):
    """Inner rim of a mask, w wide."""
    d = ndi.distance_transform_edt(m > 0.5) / float(U)
    return np.clip(1 - d / w, 0, 1) * (m > 0.5)


def glassy(cv, m, tint='#e6f6ff', a=0.3, rim=0.012, rimc=None, ol=0.5, sd=0.25):
    """Transparent glass body: shadow, dark outline, faint tint and a bright rim."""
    if sd:
        cv.mul(blur(shift(m, 0.012, 0.02), 0.02) * (1 - m), sd)
    om = np.clip(blur(m, OW * 0.6) * 2.6, 0, 1)
    cv.over((0.04, 0.06, 0.08), np.clip(om - m, 0, 1) * ol)
    cv.over(tint, m * a)
    cv.over(rimc or lighten(tint, 0.6), blur(edge_band(m, rim).astype(np.float32), 0.002) * 0.65)


def glint(cv, x, y, r, a=0.9, col='#ffffff'):
    m = union(poly([(x - r, y), (x, y - r * 0.16), (x + r, y), (x, y + r * 0.16)]),
              poly([(x, y - r), (x + r * 0.16, y), (x, y + r), (x - r * 0.16, y)]))
    cv.add(col, m * a)
    cv.glow(ell(x, y, r * 0.2), col, r * 0.5, 0.6)


def steam(cv, x, y0, h, n=2, w=0.012, a=0.5, amp=0.02, phase=0.0, col='#ffffff'):
    segs = []
    for k in range(n):
        pts = []
        for i in range(17):
            t = i / 16.0
            pts.append((x + (k - (n - 1) / 2.0) * w * 2.8 + amp * math.sin(t * 6 + phase + k * 1.9) * (0.3 + t), y0 - h * t))
        segs.append(pts)
    m = lines(segs, w)
    fade = np.clip((YN - (y0 - h)) / max(h, 1e-3), 0, 1) * np.clip((y0 - YN) / (h * 0.25) + 0.2, 0, 1)
    cv.add(col, blur(m, w * 0.5) * fade * a)


def shards(rng, x0, y0, x1, y1, n, size, base=128, flat=0.6):
    """Brightness map of broken pottery: many small polygons with dark joints, 0..1."""
    im = Image.new('L', (W, H), base)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        cx = x0 + (x1 - x0) * rng.random()
        cy = y0 + (y1 - y0) * rng.random()
        r = size * (0.5 + 0.9 * rng.random())
        a0 = rng.random() * 6.283
        k = int(rng.integers(3, 6))
        pts = [(cx + r * (0.6 + 0.5 * rng.random()) * math.cos(a0 + 2 * math.pi * j / k),
                cy + r * flat * (0.6 + 0.5 * rng.random()) * math.sin(a0 + 2 * math.pi * j / k)) for j in range(k)]
        d.polygon(_P._p(pts), fill=int(70 + 185 * rng.random()), outline=25)
    return np.asarray(im, np.float32) / 255.0


def tex(cv, m, amt=0.2, scale=20, octv=3):
    n = noise(cv.rng, scale, octv)
    cv.img = cv.img * (1 - m[..., None] * amt * (0.5 - n)[..., None] * 2)


def metal_field(x0, x1, col='#c8d0d8', hi=0.3, k=0.35):
    """Stainless cylinder colour field across x0..x1: dark edges, a bright vertical highlight left of centre."""
    t = np.clip((XN - x0) / max(1e-4, x1 - x0), 0, 1)
    b = 0.55 + k * np.clip(np.sin(math.pi * t), 0, 1) ** 0.7 +0.45 * np.exp(-((t - hi) / 0.07) ** 2) - 0.12 * t
    return np.clip(C(col) * b[..., None], 0, 1)


def dressel(cx, cy, r, ang=0.0, broken=False):
    """Masks of a globular Dressel-20 oil amphora: (jar, inside). inside = the dark inner wall seen through a break."""
    body = ell(cx, cy, r, r * 0.92)
    neck = rect(cx - r * 0.27, cy - r * 1.16, cx + r * 0.27, cy - r * 0.78)
    rim = rrect(cx - r * 0.36, cy - r * 1.30, cx + r * 0.36, cy - r * 1.10, r * 0.08)
    toe = ell(cx, cy + r * 0.93, r * 0.13, r * 0.11)
    hw = r * 0.13
    hd = union(arc(cx - r * 0.40, cy - r * 0.92, r * 0.20, r * 0.18, 90, 270, hw),
               arc(cx + r * 0.40, cy - r * 0.92, r * 0.20, r * 0.18, -90, 90, hw))
    jar = union(body, neck, rim, toe, hd)
    inside = Z()
    if broken:
        jag = poly([(cx + r * 0.05, cy - r * 1.5), (cx + r * 1.4, cy - r * 1.5), (cx + r * 1.4, cy + r * 0.25),
                    (cx + r * 0.78, cy + r * 0.12), (cx + r * 0.62, cy + r * 0.34), (cx + r * 0.38, cy + r * 0.05),
                    (cx + r * 0.22, cy - r * 0.22), (cx + r * 0.02, cy - r * 0.30), (cx + r * 0.12, cy - r * 0.62),
                    (cx - r * 0.06, cy - r * 0.86)])
        jar = sub(jar, jag)
        inside = inter(ell(cx, cy, r * 0.86, r * 0.80), jag)
    if ang:
        jar = rot(jar, ang, cx, cy)
        inside = rot(inside, ang, cx, cy)
    return jar, inside


def amph_side(cx, cy, L, ang=0.0):
    """Mask of a slim transport amphora seen from the side, L long (used small, in loads and on barges)."""
    m = union(ell(cx, cy, L * 0.22, L * 0.30),
              poly([(cx - L * 0.16, cy + L * 0.1), (cx + L * 0.16, cy + L * 0.1), (cx + L * 0.03, cy + L * 0.5), (cx - L * 0.03, cy + L * 0.5)]),
              rect(cx - L * 0.06, cy - L * 0.48, cx + L * 0.06, cy - L * 0.22),
              lines([((cx - L * 0.06, cy - L * 0.42), (cx - L * 0.15, cy - L * 0.36), (cx - L * 0.15, cy - L * 0.22)),
                     ((cx + L * 0.06, cy - L * 0.42), (cx + L * 0.15, cy - L * 0.36), (cx + L * 0.15, cy - L * 0.22))], L * 0.04))
    return rot(m, ang, cx, cy) if ang else m


def folk(cv, x, base, s, d=1, top='#8a3a2a', bottom=None, skin='#c8946a', hair='#3a2a1c', arm=0, arm2=0, stride=0.12,
         lean=0.0, robe=None, hat=None, wig=None, sh_=0.25, clip=None, rimc=None):
    """A small person for the splash crowds. robe = colour of a long robe to the ankles; hat = (kind, colour) with
    kind in cap / fez / kalpak / brim; wig = colour of a powdered wig; clip = only draw above this y (seated people
    behind a table). Returns (front hand, head centre, head radius)."""
    m, hand, (hx, hy), hr = fig(x, base, s, d, arm, arm2, stride, lean)
    if robe:
        m = union(m, poly([(x - s * 0.14, base - s * 0.70), (x + s * 0.14, base - s * 0.70), (x + s * 0.17, base - s * 0.03),
                           (x - s * 0.17, base - s * 0.03)]))
    cm = (YN < clip) if clip is not None else 1.0
    ow = mw(0.008, max(0.0022, s * 0.022))
    bv = max(0.003, s * 0.03)
    body = m * cm
    cv.shape(body, bottom if bottom is not None else darken(top, 0.35), bevel=bv, gloss=0.15, shadow=sh_, outline=0.55, ow=ow)
    upper = body * (YN < base - s * 0.43) if not robe else body * (YN < base - s * 0.02)
    cv.shape(upper, robe or top, bevel=bv, gloss=0.2, shadow=0, outline=0)
    if robe:
        cv.shape(body * (YN < base - s * 0.43) * (YN > base - s * 0.80) * ell(x, base - s * 0.6, s * 0.10, s * 0.2), top,
                 bevel=bv, gloss=0.2, shadow=0, outline=0)
    head = KP.peg_m(hx, hy, hr, d)
    cv.shape(head, skin, bevel=bv, gloss=0.2, shadow=0, outline=0.45, ow=ow * 0.8)
    KP.peg_face(cv, hx, hy, hr, d, skin, hair)
    if wig:
        wm = union(KP.peg_hair(hx, hy, hr, d),
                   ell(hx - d * hr * 0.75, hy + hr * 0.15, hr * 0.42, hr * 0.62), ell(hx - d * hr * 1.0, hy + hr * 0.55, hr * 0.35, hr * 0.3))
        cv.shape(wm, wig, bevel=bv, gloss=0.3, shadow=0, outline=0.35, ow=ow * 0.7)
    elif hair:
        cv.shape(KP.peg_hair(hx, hy, hr, d), hair, bevel=bv,
                 shadow=0, outline=0.3, ow=ow * 0.7)
    if hat:
        kind, hc = hat
        if kind == 'kalpak':
            hm = poly([(hx - hr * 0.95, hy - hr * 0.3), (hx + hr * 0.95, hy - hr * 0.3), (hx + hr * 0.8, hy - hr * 2.0), (hx - hr * 0.8, hy - hr * 2.0)])
        elif kind == 'fez':
            hm = poly([(hx - hr * 0.85, hy - hr * 0.4), (hx + hr * 0.85, hy - hr * 0.4), (hx + hr * 0.65, hy - hr * 1.5), (hx - hr * 0.65, hy - hr * 1.5)])
        elif kind == 'brim':
            hm = union(rect(hx - hr * 1.5, hy - hr * 0.55, hx + hr * 1.5, hy - hr * 0.35), ell(hx, hy - hr * 0.6, hr * 0.85, hr * 0.7) * (YN < hy - hr * 0.45))
        elif kind == 'tricorn':
            hm = poly([(hx - hr * 1.5, hy - hr * 0.45), (hx, hy - hr * 1.35), (hx + hr * 1.5, hy - hr * 0.45), (hx, hy - hr * 0.75)])
        else:
            hm = union(ell(hx, hy - hr * 0.3, hr * 1.02, hr * 0.8) * (YN < hy - hr * 0.2),
                       rect(min(hx, hx + d * hr * 1.5), hy - hr * 0.35, max(hx, hx + d * hr * 1.5), hy - hr * 0.15))
        cv.shape(hm, hc, bevel=bv, gloss=0.25, shadow=0, outline=0.4, ow=ow * 0.7)
    if hand is not None and (clip is None or hand[1] < clip):
        cv.shape(KP.hand_at(hand[0], hand[1], s * 0.04), skin, bevel=0.002, shadow=0, outline=0.3, ow=ow * 0.6)
        KP.far_hand(cv, m, skin)
    if rimc:
        allm = union(body, head)
        cv.add(rimc, np.clip(allm - shift(allm, 0.003, 0.0), 0, 1) * 0.6)
    return hand, (hx, hy), hr


def donkey(cv, x, base, s, d=1, col='#857a6e', load='#c8743c', lit=None):
    """A pack donkey, s = shoulder height; load = colour of the amphorae slung over its back (None = no load)."""
    ow = mw(0.008, max(0.0022, s * 0.02))
    legs = lines([((x + d * s * 0.30, base - s * 0.55), (x + d * s * 0.34, base)), ((x + d * s * 0.18, base - s * 0.55), (x + d * s * 0.12, base)),
                  ((x - d * s * 0.30, base - s * 0.55), (x - d * s * 0.36, base)), ((x - d * s * 0.18, base - s * 0.55), (x - d * s * 0.16, base))], s * 0.075)
    body = ell(x, base - s * 0.66, s * 0.44, s * 0.21)
    neck = poly([(x + d * s * 0.22, base - s * 0.76), (x + d * s * 0.46, base - s * 1.04), (x + d * s * 0.60, base - s * 0.96), (x + d * s * 0.42, base - s * 0.60)])
    head = rot(ell(x + d * s * 0.66, base - s * 0.92, s * 0.19, s * 0.085), -38 * d, x + d * s * 0.66, base - s * 0.92)
    ears = lines([((x + d * s * 0.50, base - s * 1.06), (x + d * s * 0.44, base - s * 1.30)), ((x + d * s * 0.55, base - s * 1.05), (x + d * s * 0.58, base - s * 1.29))], s * 0.06)
    tail = line([(x - d * s * 0.42, base - s * 0.72), (x - d * s * 0.50, base - s * 0.40)], s * 0.045)
    m = union(legs, body, neck, head, ears, tail)
    cv.shape(m, col, bevel=max(0.003, s * 0.05), gloss=0.15, shadow=0.25, outline=0.55, ow=ow)
    det(cv, rot(ell(x + d * s * 0.76, base - s * 0.84, s * 0.08, s * 0.06), -38 * d, x + d * s * 0.76, base - s * 0.84) * head, '#d8d0c4', bv=0.002)
    if load:
        pad = ell(x, base - s * 0.86, s * 0.30, s * 0.07)
        cv.shape(pad, '#6a4a2c', bevel=0.003, gloss=0.1, shadow=0, outline=0.4, ow=ow)
        for ox, a in ((-0.12, 12), (0.14, -12)):
            am = amph_side(x + ox * s, base - s * 0.60, s * 0.70, ang=a)
            cv.shape(am, load, bevel=max(0.002, s * 0.05), gloss=0.35, shadow=0.2, outline=0.55, ow=ow)
        cv.shape(line([(x - s * 0.12, base - s * 0.86), (x + s * 0.14, base - s * 0.86)], s * 0.03), '#4a3020', bevel=0, shadow=0, outline=0.3, ow=ow)
    if lit:
        cv.add(lit, np.clip(m - shift(m, 0.004, 0.003), 0, 1) * 0.5)


def bunch(cv, x, y0, L, col='#8a66cc', stem='#5a7a3a', n=7, spread=0.5, thick=None):
    """A bunch of lavender hung head-down from a nail at (x, y0): string, tie, stems fanning down, purple spikes."""
    th = thick or mw(0.010, 0.004)
    sh(cv, line([(x, y0), (x, y0 + L * 0.12)], th * 0.6), '#d8c8a0', bv=0, sd=0.1, ol=0.3)
    stems, spikes = [], Z()
    for i in range(n):
        t = (i / (n - 1.0) - 0.5) * spread
        ex, ey = x + math.sin(t) * L * 0.55, y0 + L * 0.12 + math.cos(t) * L * 0.55
        stems.append(((x, y0 + L * 0.14), (ex, ey)))
        sx, sy = x + math.sin(t) * L * 0.88, y0 + L * 0.12 + math.cos(t) * L * 0.88
        spikes = union(spikes, lens((ex + sx) / 2, (ey + sy) / 2, L * 0.42, L * 0.10, 90 - math.degrees(t)))
    sh(cv, lines(stems, th * 0.8), stem, bv=0, sd=0.15, ol=0.35)
    sh(cv, spikes, col, bv=mw(0.012, 0.006), gl=0.3, sd=0.2, ol=0.5)
    n_ = noise(cv.rng, 60, 2)
    cv.over(lighten(col, 0.35), spikes * np.clip((n_ - 0.55) * 4, 0, 1) * 0.6)
    sh(cv, ell(x, y0 + L * 0.14, L * 0.05, L * 0.035), '#c8a050', bv=0.004, sd=0, ol=0.4)


def loaf(cv, ax, ay, by, hw, paper='#1f3e96', ytop=None, sparkle=True):
    """A sugarloaf: brilliant white cone, its lower part wrapped in blue paper with a ragged top edge and twine."""
    cone = union(poly([(ax, ay), (ax - hw, by), (ax + hw, by)]), ell(ax, by, hw, hw * 0.2))
    sh(cv, cone, '#fbfbf7', bv=hw * 0.35, gl=0.35, sd=0.35, ol=0.6)
    cv.mul(cone * np.clip((XN - (ax - hw * 0.2)) / (hw * 1.4), 0, 1) * 0.22)
    yt = ytop if ytop is not None else ay + (by - ay) * 0.52
    hwy = hw * (yt - ay) / (by - ay)
    e = hw * 0.07
    zig = [(ax - hwy - e, yt + 0.03 * (by - ay)), (ax - hwy * 0.55, yt - 0.01 * (by - ay)), (ax - hwy * 0.2, yt + 0.025 * (by - ay)),
           (ax + hwy * 0.15, yt - 0.025 * (by - ay)), (ax + hwy * 0.55, yt + 0.015 * (by - ay)), (ax + hwy + e, yt - 0.01 * (by - ay))]
    pm = union(poly(zig + [(ax + hw + e, by), (ax - hw - e, by)]), ell(ax, by, hw + e, hw * 0.22))
    sh(cv, pm, paper, bv=hw * 0.25, gl=0.3, sd=0.2, ol=0.55)
    cf = lines([((ax - hw * 0.35, yt + (by - yt) * 0.2), (ax - hw * 0.5, by - (by - yt) * 0.1)),
                ((ax + hw * 0.25, yt + (by - yt) * 0.15), (ax + hw * 0.45, by - (by - yt) * 0.15))], mw(0.008, 0.003))
    cv.add(lighten(paper, 0.5), cf * pm * 0.35)
    ty = yt + (by - yt) * 0.42
    tw = hardband(pm, ty + hw * 0.15 * (1 - np.clip(((XN - ax) / (hw * 1.1)) ** 2, 0, 1)), mw(0.012, 0.005))
    det(cv, tw, '#d8c08a', bv=0.003)
    if sparkle:
        glint(cv, ax - hwy * 0.35, ay + (yt - ay) * 0.55, hw * 0.28, 0.9)
        glint(cv, ax + hwy * 0.1, ay + (yt - ay) * 0.25, hw * 0.16, 0.7)
    return cone


def palm(x, base, s, lean=0.06):
    """Mask of a coconut palm (trunk + fronds)."""
    tx, ty = x + lean * s, base - s
    trunk = line(bez((x, base), (x - lean * s * 0.3, base - s * 0.5), (tx, ty)), s * 0.05)
    fr = []
    for a in (-170, -140, -110, -70, -40, -10, 200):
        ex, ey = tx + s * 0.42 * math.cos(math.radians(a)), ty + s * 0.42 * math.sin(math.radians(a)) + s * 0.16
        mx, my = tx + s * 0.25 * math.cos(math.radians(a)), ty + s * 0.25 * math.sin(math.radians(a)) - s * 0.04
        fr.append(blade(bez((tx, ty), (mx, my), (ex, ey), 10), s * 0.07, s * 0.01))
    return union(trunk, *fr)


# ============================================================== TECHNOLOGIES (azure, emblem)
def hz_tech_dairying():
    """Prehistoric cheese strainer: a round-bellied clay sieve pot pierced with rows of holes, milk dripping out."""
    cv = Canvas(70101)
    K.parchment(cv, '#cfe2ae')
    cx, cy, rx, ry = 0.5, 0.42, 0.27, 0.25
    for x, yd in ((0.40, 0.81), (0.50, 0.86), (0.60, 0.80)):
        sh(cv, line([(x, 0.62), (x, yd - 0.115)], 0.026), '#fdfcf6', bv=0.01, gl=0.5, sd=0.18, ol=0.4)
        sh(cv, X.drop(x, yd, 0.12), '#ffffff', bv=0.025, gl=0.8, sd=0.22, ol=0.45)
    body = union(ell(cx, cy, rx, ry), ell(cx, 0.655, 0.11, 0.035))
    neck = union(poly([(0.37, 0.15), (0.63, 0.15), (0.60, 0.24), (0.40, 0.24)]), ell(cx, 0.152, 0.135, 0.04))
    sh(cv, union(body, neck), '#bb6a38', bv=0.07, gl=0.25, sd=0.35)
    tex(cv, union(body, neck), 0.12, 22)
    sh(cv, ell(cx, 0.150, 0.105, 0.025), '#4a200c', bv=0.012, depth=-1.0, gl=0, sd=0, ol=0.3)
    hs = []
    for yy, k in ((0.30, 4), (0.39, 5), (0.48, 5), (0.57, 4)):
        hw = rx * math.sqrt(max(0.0, 1 - ((yy - cy) / ry) ** 2))
        for i in range(k):
            t = -1 + 2.0 * i / (k - 1)
            u = 0.80 * t
            hs.append((cx + hw * u, yy, 0.024 * math.sqrt(1 - u * u) + 0.006, 0.024))
    hm = ells(hs)
    sh(cv, hm, '#3a1606', bv=0.014, depth=-1.0, gl=0, sd=0, ol=0.25, ow=0.006)
    # milk oozing from the lowest holes
    for (x, y, _, _) in hs[-4:]:
        if abs(x - cx) < 0.18:
            det(cv, union(line([(x, y + 0.01), (x, y + 0.045)], 0.014), ell(x, y + 0.05, 0.012)), '#ffffff', bv=0.004, gl=0.6)
    cv.add('#ffffff', ell(cx - 0.12, cy - 0.10, 0.05, 0.08, soft=6) * 0.35)
    return fin(cv, 'azure')


def hz_tech_oil_pressing():
    """A plump golden drop of olive oil falling from a sprig of three green olives."""
    cv = Canvas(70102)
    K.parchment(cv, '#e8d49c')
    twig = blade([(0.88, 0.15), (0.72, 0.18), (0.56, 0.215), (0.40, 0.225), (0.24, 0.20)], 0.045, 0.022)
    sh(cv, twig, '#5a3a20', bv=0.012, gl=0.2, sd=0.3)
    for (lx, ly, L, a) in ((0.185, 0.31, 0.28, 59), (0.80, 0.29, 0.26, -59)):
        lm = lens(lx, ly, L, 0.075, a)
        sh(cv, lm, '#93a886', bv=0.02, gl=0.35, sd=0.3)
        ca, sa = math.cos(math.radians(a)), -math.sin(math.radians(a))
        det(cv, line([(lx - ca * L * 0.42, ly - sa * L * 0.42), (lx + ca * L * 0.42, ly + sa * L * 0.42)], 0.008) * lm, '#d6e2c8', bv=0)
    sh(cv, lines([((0.43, 0.22), (0.425, 0.30)), ((0.58, 0.21), (0.585, 0.29)), ((0.505, 0.22), (0.505, 0.37))], 0.014), '#4a3a1c', bv=0, sd=0.2, ol=0.4)
    for (ox, oy, a, c) in ((0.415, 0.355, 18, '#6f9428'), (0.595, 0.345, -18, '#7a9a2c'), (0.505, 0.445, 0, '#64881f')):
        om = rot(ell(ox, oy, 0.072, 0.092), a, ox, oy)
        sh(cv, om, c, bv=0.04, gl=0.7, sd=0.3)
        cv.add('#ffffff', ell(ox - 0.025, oy - 0.03, 0.015, 0.022, soft=2) * 0.55)
    # trickle from the lowest olive to the drop
    cv.over('#f2c232', line([(0.505, 0.535), (0.505, 0.585)], 0.012) * 0.9)
    dm = X.drop(0.5, 0.73, 0.30)
    cv.glow(dm, '#ffcf40', 0.05, 0.6)
    sh(cv, dm, vgrad('#ffe580', '#d4920c', 0.58, 0.88), bv=0.07, depth=1.4, gl=0.8, sd=0.35, ol=0.55)
    cv.add('#ffffff', ell(0.455, 0.735, 0.022, 0.04, soft=2) * 0.8)
    glint(cv, 0.465, 0.70, 0.04, 0.8)
    return fin(cv, 'azure')


def hz_tech_distillation():
    """A glass alembic: round flask on a small flame, copper still-head with a long spout dripping one clear drop."""
    cv = Canvas(70103)
    K.parchment(cv, '#e6d4a6')
    fx = 0.33
    K.flame(cv, fx, 0.905, 0.17)
    stand = union(ring(fx, 0.785, 0.13, 0.028, 0.018), lines([((fx - 0.12, 0.79), (fx - 0.16, 0.905)), ((fx + 0.12, 0.79), (fx + 0.16, 0.905))], 0.02))
    sh(cv, stand, '#3a3634', bv=0.006, gl=0.4, sd=0.2)
    ball = ell(fx, 0.62, 0.17, 0.16)
    neck = rect(fx - 0.045, 0.35, fx + 0.045, 0.50)
    gm = union(ball, neck)
    glassy(cv, gm, '#d6ecf6', a=0.55, rim=0.014)
    liq = ball * np.clip((YN - 0.66) * U / 2, 0, 1)
    cv.over('#7fbce0', liq * 0.75)
    cv.add('#ffffff', hardband(ball, 0.66, 0.004) * 0.6)
    for (bx, by, br) in ((fx + 0.04, 0.72, 0.014), (fx - 0.05, 0.70, 0.010), (fx + 0.0, 0.69, 0.008)):
        cv.add('#ffffff', ring(bx, by, br, br, 0.005) * 0.6)
    cv.add('#ffffff', ell(fx - 0.09, 0.57, 0.03, 0.055, soft=2) * 0.75)
    cv.add('#ffffff', rect(fx - 0.03, 0.37, fx - 0.015, 0.48, soft=1) * 0.6)
    # copper still head with its long beak
    spout = blade([(fx + 0.07, 0.30), (0.50, 0.36), (0.64, 0.45), (0.80, 0.585)], 0.05, 0.022)
    sh(cv, spout, '#c06a32', bv=0.014, gl=0.6, sd=0.3)
    head = union(ell(fx, 0.31, 0.12, 0.105) * (YN < 0.335), rrect(fx - 0.13, 0.31, fx + 0.13, 0.36, 0.015))
    sh(cv, head, '#cc7438', bv=0.04, gl=0.7, sd=0.3)
    sh(cv, ell(fx, 0.20, 0.025, 0.02), '#e08a48', bv=0.012, gl=0.7, sd=0, ol=0.5)
    cv.add('#ffe0b8', ell(fx - 0.05, 0.25, 0.025, 0.03, soft=2) * 0.6)
    dm = X.drop(0.805, 0.70, 0.12)
    cv.glow(dm, '#bfe8ff', 0.03, 0.6)
    sh(cv, dm, '#e6f6ff', bv=0.03, depth=1.4, gl=0.9, sd=0.2, ol=0.5)
    return fin(cv, 'azure')


def hz_tech_sugar_refining():
    """A tall white sugarloaf half wrapped in blue paper, with steel sugar nips beside it."""
    cv = Canvas(70104)
    K.parchment(cv, '#e2cfa4')
    loaf(cv, 0.38, 0.10, 0.86, 0.20)
    # sugar nips: two crossed steel arms with half-moon blades, a rivet at the pivot
    st = '#9aa6b2'
    jaws = union(pie(0.700, 0.300, 0.058, 90, 270), pie(0.790, 0.300, 0.058, -90, 90))
    arms = union(line([(0.70, 0.30), (0.745, 0.50), (0.845, 0.865)], 0.034), line([(0.79, 0.30), (0.745, 0.50), (0.655, 0.865)], 0.034))
    sh(cv, union(jaws, arms), st, bv=0.016, gl=0.7, sd=0.35)
    det(cv, union(arc(0.700, 0.300, 0.050, 0.050, 100, 260, 0.008), arc(0.790, 0.300, 0.050, 0.050, -80, 80, 0.008)), '#e6edf2', bv=0)
    sh(cv, ell(0.745, 0.50, 0.024), '#d8e0e8', bv=0.012, gl=0.8, sd=0, ol=0.5)
    sh(cv, union(ell(0.655, 0.865, 0.03), ell(0.845, 0.865, 0.03)), '#7a8692', bv=0.014, gl=0.6, sd=0.2, ol=0.5)
    # a few sugar crumbs at the blades
    for (x, y, r) in ((0.745, 0.38, 0.012), (0.725, 0.42, 0.008), (0.76, 0.43, 0.009)):
        sh(cv, regpoly(x, y, r, 5, 0.3), '#ffffff', bv=0.004, gl=0.5, sd=0.15, ol=0.35)
    return fin(cv, 'azure')


def hz_tech_coffeehouses():
    """A tall Ottoman copper coffee pot pouring into a small cup, steam rising."""
    cv = Canvas(70105)
    K.parchment(cv, '#ead8ae')
    px, py, ang = 0.37, 0.44, -32
    pv = (px, py + 0.10)
    belly = ell(px, py + 0.10, 0.16, 0.15)
    neckm = poly([(px - 0.13, py + 0.06), (px + 0.13, py + 0.06), (px + 0.07, py - 0.15), (px - 0.07, py - 0.15)])
    lip = ell(px, py - 0.165, 0.09, 0.028)
    foot = poly([(px - 0.09, py + 0.22), (px + 0.09, py + 0.22), (px + 0.115, py + 0.285), (px - 0.115, py + 0.285)])
    lid = union(ell(px, py - 0.18, 0.075, 0.05) * (YN < py - 0.17), ell(px, py - 0.245, 0.022))
    spout = blade(bez((px + 0.12, py + 0.13), (px + 0.31, py + 0.11), (px + 0.30, py - 0.14), 16), 0.06, 0.026)
    handle = union(arc(px - 0.15, py - 0.01, 0.075, 0.15, 105, 255, 0.032),
                   lines([((px - 0.17, py + 0.13), (px - 0.12, py + 0.13)), ((px - 0.17, py - 0.15), (px - 0.07, py - 0.13))], 0.03))
    cop = '#c8743c'
    R = lambda m: rot(m, ang, pv[0], pv[1])
    sh(cv, R(handle), darken(cop, 0.15), bv=0.012, gl=0.5, sd=0.3)
    sh(cv, R(spout), cop, bv=0.016, gl=0.6, sd=0.3)
    potm = R(union(belly, neckm, foot))
    sh(cv, potm, cop, bv=0.06, gl=0.75, sd=0.35)
    det(cv, R(union(hardband(neckm, py - 0.02, 0.008), hardband(belly, py + 0.20, 0.008))), '#8a4a20', bv=0.002)
    sh(cv, R(lip), '#d8884a', bv=0.012, gl=0.6, sd=0, ol=0.5)
    sh(cv, R(lid), '#d8884a', bv=0.02, gl=0.7, sd=0.15, ol=0.5)
    tip = rp((px + 0.30, py - 0.14), pv, ang)
    # the cup and the pour
    cx, cy = 0.745, 0.80
    sh(cv, ell(cx, 0.875, 0.15, 0.032), '#efe2c6', bv=0.012, gl=0.4, sd=0.3)
    cupm = union(poly([(cx - 0.10, 0.735), (cx + 0.10, 0.735), (cx + 0.07, 0.855), (cx - 0.07, 0.855)]), ell(cx, 0.855, 0.07, 0.02))
    sh(cv, ring(cx + 0.105, 0.785, 0.03, 0.035, 0.016), '#efe2c6', bv=0.006, gl=0.4, sd=0.2)
    sh(cv, cupm, '#f6ecd6', bv=0.03, gl=0.5, sd=0.3)
    det(cv, hardband(cupm, 0.765, 0.008), '#b04a2a', bv=0)
    sh(cv, ell(cx, 0.737, 0.095, 0.02), '#3a1e10', bv=0.006, depth=-1, gl=0.2, sd=0, ol=0.4)
    sm = line(bez((tip[0] + 0.005, tip[1] + 0.01), (tip[0] + 0.02, tip[1] + 0.12), (cx + 0.005, 0.74)), 0.022)
    sh(cv, sm, '#4a2614', bv=0.008, gl=0.5, sd=0.15, ol=0.4)
    steam(cv, cx - 0.06, 0.70, 0.17, n=2, w=0.014, a=0.7, amp=0.02)
    return fin(cv, 'azure')


def hz_tech_cold_chain():
    """A white refrigerated truck box with a big blue snowflake and the cooling unit on its front."""
    cv = Canvas(70106)
    cv.fill(vgrad('#e6f4fc', '#7cb0d6', 0.0, 1.0))
    cv.add('#ffffff', spot(0.38, 0.36, 0.7) * 0.35)
    cv.over(vgrad('#9aa8b6', '#5a6876', 0.80, 1.0), band(0.80, 1.01))
    cv.mul(blur(ell(0.5, 0.80, 0.42, 0.025), 0.01), 0.45)
    sh(cv, rect(0.09, 0.685, 0.90, 0.745), '#2a3038', bv=0.01, gl=0.3, sd=0.3)
    sh(cv, rrect(0.09, 0.21, 0.665, 0.70, 0.02), '#f6f9fc', bv=0.03, gl=0.3, sd=0.35)
    det(cv, rect(0.09, 0.665, 0.665, 0.685), '#c8d0d8', bv=0.004)
    cab = poly([(0.70, 0.42), (0.815, 0.42), (0.905, 0.565), (0.905, 0.735), (0.70, 0.735)])
    sh(cv, cab, '#2f6db5', bv=0.03, gl=0.5, sd=0.3)
    det(cv, poly([(0.725, 0.45), (0.805, 0.45), (0.87, 0.555), (0.725, 0.555)]), '#c8ecfb', bv=0.008, gl=0.7)
    det(cv, rect(0.86, 0.68, 0.915, 0.735), '#b8c2cc', bv=0.006, gl=0.6)
    unit = rrect(0.655, 0.245, 0.735, 0.43, 0.012)
    sh(cv, unit, '#8a96a3', bv=0.016, gl=0.5, sd=0.3)
    cv.over('#3a444e', lines([((0.67, y), (0.72, y)) for y in (0.29, 0.325, 0.36, 0.395)], 0.01) * unit * 0.8)
    for wx in (0.20, 0.335, 0.80):
        sh(cv, ell(wx, 0.765, 0.064), '#1c2026', bv=0.02, gl=0.4, sd=0.35)
        det(cv, ell(wx, 0.765, 0.03), '#b8c2cc', bv=0.012, gl=0.7)
    # the snowflake
    sx, sy, R = 0.375, 0.455, 0.175
    segs = []
    for k in range(6):
        a = math.radians(90 + 60 * k)
        ex, ey = sx + R * math.cos(a), sy - R * math.sin(a)
        segs.append(((sx, sy), (ex, ey)))
        for f, bl in ((0.55, 0.36), (0.80, 0.22)):
            bx, by = sx + R * f * math.cos(a), sy - R * f * math.sin(a)
            for s_ in (-1, 1):
                b = a + s_ * math.radians(50)
                segs.append(((bx, by), (bx + R * bl * math.cos(b), by - R * bl * math.sin(b))))
    sf = union(lines(segs, 0.03), regpoly(sx, sy, 0.045, 6, math.pi / 6))
    sh(cv, sf, '#2b7fd6', bv=0.012, gl=0.6, sd=0.15, ol=0.45)
    glint(cv, 0.58, 0.27, 0.035, 0.7)
    return fin(cv, 'azure')


def hz_tech_cellular_agriculture():
    """A laboratory flask in which a small pink cut of meat grows from a cluster of round cells."""
    cv = Canvas(70107)
    K.interior(cv, '#163626', '#4f9a74')
    fl = union(poly([(0.425, 0.13), (0.575, 0.13), (0.575, 0.39), (0.83, 0.80), (0.79, 0.875), (0.21, 0.875), (0.17, 0.80), (0.425, 0.39)]),
               ell(0.5, 0.86, 0.30, 0.02))
    cv.mul(blur(shift(fl, 0.014, 0.022), 0.02), 0.4)
    om = np.clip(blur(fl, OW * 0.6) * 2.6, 0, 1)
    cv.over((0.03, 0.06, 0.05), np.clip(om - fl, 0, 1) * 0.55)
    cv.over('#e8fff4', fl * 0.20)
    liq = fl * np.clip((YN - 0.56) * U / 2, 0, 1)
    cv.over('#f8dfe2', liq * 0.40)
    cv.add('#ffffff', hardband(fl, 0.56, 0.004) * 0.5)
    rng = np.random.default_rng(7)
    cells = []
    for i in range(16):
        x = 0.30 + 0.40 * rng.random()
        y = 0.86 - 0.10 * rng.random() * (1 - abs(x - 0.5) / 0.25)
        cells.append((x, min(y, 0.835), 0.038 + 0.014 * rng.random()))
    cells.sort(key=lambda c: c[1])
    for (x, y, r) in cells:
        sh(cv, ell(x, y, r), '#f6aabb', bv=r * 0.6, gl=0.5, sd=0.12, ol=0.4, ow=0.008)
        det(cv, ell(x + r * 0.15, y + r * 0.1, r * 0.35), '#c25c78', bv=0.004)
    meat = rot(union(ell(0.50, 0.645, 0.175, 0.09), ell(0.40, 0.665, 0.09, 0.075), ell(0.61, 0.625, 0.10, 0.07)), -8, 0.5, 0.65)
    sh(cv, meat, '#d84a5e', bv=0.045, gl=0.45, sd=0.3)
    fat = np.clip(meat - shift(meat, 0.0, 0.024), 0, 1)
    det(cv, fat, '#fbe6dc', bv=0.006, gl=0.4)
    marb = lines([bez((0.38, 0.67), (0.47, 0.63), (0.58, 0.66), 10), bez((0.48, 0.69), (0.56, 0.67), (0.63, 0.635), 10)], 0.007)
    cv.over('#f6c8cc', marb * meat * 0.55)
    # glass rim, highlight, lip
    cv.over('#f4fffa', blur(edge_band(fl, 0.012).astype(np.float32), 0.002) * 0.6)
    cv.add('#ffffff', poly([(0.44, 0.17), (0.455, 0.17), (0.455, 0.40), (0.25, 0.76), (0.235, 0.75), (0.44, 0.39)], soft=2) * 0.6)
    cv.over('#e8fff4', lines([((0.70, y), (0.74, y)) for y in (0.62, 0.68, 0.74)], 0.008) * 0.6)
    sh(cv, rrect(0.405, 0.105, 0.595, 0.145, 0.012), '#e0f4ea', bv=0.012, gl=0.7, sd=0.2, ol=0.5)
    return fin(cv, 'azure')


# ============================================================== BUILDINGS
def hz_creamery():
    """Cool whitewashed dairy: a tall wooden plunger churn with iron hoops, butter on a board, a pan of cream."""
    cv = Canvas(70201)
    cv.fill(vgrad('#eef4f6', '#b8c4c8', 0.0, 0.80))
    tex(cv, band(0, 0.8), 0.06, 12)
    win = rrect(0.68, 0.12, 0.90, 0.42, 0.01)
    sh(cv, win, vgrad('#bfe2f6', '#e8f6fc', 0.12, 0.42), bv=0.006, depth=-1, gl=0, sd=0, ol=0.5)
    cv.over('#5a646a', union(rect(0.785, 0.12, 0.80, 0.42), rect(0.68, 0.265, 0.90, 0.28)) * 0.9)
    cv.add('#e8f6ff', poly([(0.68, 0.42), (0.90, 0.42), (0.70, 0.80), (0.40, 0.80)], soft=8) * 0.18)
    cv.over(vgrad('#a8a69e', '#6e6c66', 0.78, 1.0), band(0.78, 1.01))
    cx = 0.45
    churn = poly([(cx - 0.12, 0.30), (cx + 0.12, 0.30), (cx + 0.16, 0.845), (cx - 0.16, 0.845)])
    churn = union(churn, ell(cx, 0.845, 0.16, 0.025))
    sh(cv, rect(cx - 0.016, 0.10, cx + 0.016, 0.30), '#d0a466', bv=0.01, gl=0.4, sd=0.3)
    sh(cv, ell(cx, 0.10, 0.022, 0.016), '#d0a466', bv=0.008, gl=0.4, sd=0, ol=0.5)
    sh(cv, churn, '#a8743e', bv=0.05, gl=0.25, sd=0.35)
    staves = lines([((cx - 0.12 + 0.24 * t, 0.30), (cx - 0.16 + 0.32 * t, 0.86)) for t in (0.2, 0.4, 0.6, 0.8)], 0.006)
    cv.mul(staves * churn, 0.35)
    for y in (0.36, 0.58, 0.79):
        hw = 0.12 + 0.04 * (y - 0.30) / 0.545
        hm = hardband(churn, y + 0.02 * (1 - np.clip(((XN - cx) / hw) ** 2, 0, 1)), 0.017)
        det(cv, hm, '#3c3a3a', bv=0.008, gl=0.5)
    sh(cv, ell(cx, 0.30, 0.125, 0.03), '#8a5a2c', bv=0.012, gl=0.3, sd=0.1, ol=0.5)
    sh(cv, rect(cx - 0.016, 0.20, cx + 0.016, 0.30) * (YN < 0.29), '#d0a466', bv=0.008, gl=0.4, sd=0, ol=0.4)
    # pan of cream
    side = poly([(0.085, 0.835), (0.365, 0.835), (0.335, 0.905), (0.115, 0.905)])
    sh(cv, side, '#a85e36', bv=0.016, gl=0.5, sd=0.35)
    sh(cv, ell(0.225, 0.835, 0.14, 0.036), '#c8784a', bv=0.006, gl=0.4, sd=0, ol=0.5)
    det(cv, ell(0.225, 0.838, 0.122, 0.027), '#fff6dc', bv=0.01, gl=0.5)
    # butter on its board
    sh(cv, poly([(0.60, 0.80), (0.905, 0.80), (0.885, 0.86), (0.585, 0.86)]), '#b8864a', bv=0.01, gl=0.3, sd=0.35)
    bf = rect(0.645, 0.67, 0.835, 0.815)
    bt = poly([(0.645, 0.67), (0.835, 0.67), (0.86, 0.635), (0.67, 0.635)])
    bs = poly([(0.835, 0.67), (0.86, 0.635), (0.86, 0.78), (0.835, 0.815)])
    sh(cv, union(bf, bt, bs), '#f2cc44', bv=0.012, gl=0.5, sd=0.35)
    det(cv, bt, '#fde58a', bv=0.006, gl=0.4)
    det(cv, bs, '#d8a82a', bv=0.004)
    cv.mul(lines([((0.67 + 0.035 * i, 0.70), (0.67 + 0.035 * i, 0.79)) for i in range(5)], 0.006) * bf, 0.18)
    return fin(cv, 'bronze')


def hz_oil_mill():
    """A great stone edge-runner standing on its rim in a round stone trough, crushing seeds; a jar of golden oil."""
    cv = Canvas(70202)
    cv.fill(vgrad('#5a4230', '#2a1c12', 0.0, 0.85))
    cv.add('#ffd9a0', spot(0.2, 0.2, 0.7) * 0.25)
    sh(cv, rect(XMIN, 0.07, XMAX, 0.12), '#3a2818', bv=0.01, gl=0.2, sd=0.3)
    cv.over(vgrad('#6a5440', '#3a2a1c', 0.80, 1.0), band(0.80, 1.01))
    sh(cv, rect(0.75, 0.10, 0.82, 0.68), '#7a5230', bv=0.02, gl=0.3, sd=0.3)
    side = union(rect(0.09, 0.70, 0.91, 0.82), ell(0.5, 0.82, 0.41, 0.065))
    top = ell(0.5, 0.70, 0.41, 0.095)
    sh(cv, union(side, top), '#908a80', bv=0.03, gl=0.15, sd=0.4)
    tex(cv, union(side, top), 0.25, 26)
    inner = ell(0.5, 0.70, 0.33, 0.062)
    sh(cv, inner, '#4a3a28', bv=0.014, depth=-1, gl=0, sd=0, ol=0.3)
    rng = np.random.default_rng(3)
    seeds = [(0.2 + 0.6 * rng.random(), 0.68 + 0.05 * rng.random(), 0.013 + 0.008 * rng.random()) for _ in range(28)]
    cv.shape(ells([(x, y, r, r * 0.7) for (x, y, r) in seeds]) * inner, '#9a6a34', bevel=0.006, gloss=0.4, shadow=0, outline=0.3, ow=0.005)
    # the beam from the stone's axle to the post
    sh(cv, rect(0.40, 0.425, 0.79, 0.475), '#8a5a30', bv=0.012, gl=0.3, sd=0.3)
    sx, sy, r = 0.39, 0.44, 0.255
    sh(cv, ell(sx + 0.05, sy, r * 0.97, r), '#6c6862', bv=0.03, gl=0.1, sd=0.4)
    face = ell(sx, sy, r)
    sh(cv, face, '#a8a49c', bv=0.05, gl=0.2, sd=0.0)
    tex(cv, face, 0.3, 30)
    cv.mul(lines([((sx + r * 0.25 * math.cos(a), sy + r * 0.25 * math.sin(a)), (sx + r * 0.92 * math.cos(a), sy + r * 0.92 * math.sin(a)))
                  for a in np.linspace(0, 2 * math.pi, 13)[:-1]], 0.006) * face, 0.2)
    sh(cv, rect(sx - 0.045, sy - 0.045, sx + 0.045, sy + 0.045), '#8a5a30', bv=0.012, gl=0.3, sd=0.3)
    det(cv, ell(sx, sy, 0.014), '#3a2412', bv=0.004)
    # nuts and flaxseed spilled in front
    for (x, y, rr, c) in ((0.16, 0.885, 0.026, '#7a4a24'), (0.22, 0.90, 0.022, '#8a5a2c'), (0.28, 0.885, 0.02, '#6a3e1c'),
                          (0.19, 0.86, 0.018, '#9a6a34'), (0.34, 0.905, 0.016, '#a07a3c')):
        sh(cv, ell(x, y, rr, rr * 0.75), c, bv=0.01, gl=0.5, sd=0.3, ol=0.5)
    # jar of golden oil
    jar = union(rrect(0.69, 0.665, 0.885, 0.905, 0.035), rrect(0.745, 0.60, 0.83, 0.68, 0.01))
    sh(cv, jar, vgrad('#ffe17a', '#c88a10', 0.62, 0.90), bv=0.03, gl=0.7, sd=0.4)
    sh(cv, rrect(0.735, 0.585, 0.84, 0.62, 0.01), '#d8c0a0', bv=0.008, gl=0.4, sd=0, ol=0.5)
    cv.add('#ffffff', rect(0.705, 0.69, 0.72, 0.88, soft=2) * 0.55)
    cv.glow(jar, '#ffcf50', 0.03, 0.25)
    return fin(cv, 'bronze')


def hz_stillroom():
    """A whitewashed stillroom: a small copper still on a brick stove drips rosewater into a glass bottle; lavender hangs
    from the beam, rose petals lie about."""
    cv = Canvas(70203)
    cv.fill(vgrad('#f6f1e6', '#cfc4b0', 0.0, 0.84))
    tex(cv, band(0, 0.84), 0.07, 10)
    cv.over(vgrad('#b8684a', '#7a3e2a', 0.84, 1.0), band(0.84, 1.01))
    sh(cv, rect(XMIN, 0.07, XMAX, 0.115), '#5a3c24', bv=0.01, gl=0.2, sd=0.35)
    for (bx, L) in ((0.15, 0.20), (0.62, 0.17), (0.85, 0.21)):
        bunch(cv, bx, 0.115, L)
    # brick stove with its fire
    st = rect(0.13, 0.565, 0.55, 0.90)
    sh(cv, st, '#b45a3c', bv=0.012, gl=0.2, sd=0.4)
    mort = union(*[rect(0.13, y, 0.55, y + 0.006) for y in np.arange(0.60, 0.90, 0.04)])
    vj = Z()
    for i, y in enumerate(np.arange(0.565, 0.90, 0.04)):
        for x in np.arange(0.15 + (0.04 if i % 2 else 0.0), 0.55, 0.08):
            vj = union(vj, rect(x, y, x + 0.005, y + 0.04))
    cv.over('#e8d8c0', union(mort, vj) * st * 0.6)
    fire = union(rect(0.27, 0.75, 0.41, 0.89), ell(0.34, 0.75, 0.07, 0.05))
    sh(cv, fire, '#1a0c06', bv=0.01, depth=-1, gl=0, sd=0, ol=0.4)
    cv.glow(fire, '#ff8a2a', 0.04, 0.6)
    K.flame(cv, 0.34, 0.885, 0.10, glow=False)
    sh(cv, rect(0.11, 0.545, 0.57, 0.585), '#d8cfc0', bv=0.008, gl=0.3, sd=0.3)
    # the still
    pot = union(ell(0.34, 0.455, 0.14, 0.10), rect(0.20, 0.455, 0.48, 0.545))
    sh(cv, pot, '#c8703a', bv=0.04, gl=0.7, sd=0.35)
    sh(cv, rect(0.315, 0.33, 0.365, 0.39), '#b8642e', bv=0.01, gl=0.5, sd=0.2)
    sh(cv, ell(0.34, 0.31, 0.075, 0.065), '#d07a3e', bv=0.03, gl=0.75, sd=0.25)
    sh(cv, blade([(0.39, 0.29), (0.52, 0.335), (0.68, 0.43)], 0.032, 0.018), '#c06a32', bv=0.01, gl=0.6, sd=0.3)
    cv.add('#ffe0b8', ell(0.30, 0.28, 0.02, 0.025, soft=2) * 0.6)
    # small table, bottle of rosewater
    sh(cv, rect(0.585, 0.865, 0.905, 0.895), '#8a5a34', bv=0.008, gl=0.3, sd=0.35)
    bot = union(ell(0.735, 0.775, 0.105, 0.095), rect(0.715, 0.57, 0.755, 0.70))
    glassy(cv, bot, '#f2e6ee', a=0.35, rim=0.012)
    pk = ell(0.735, 0.775, 0.105, 0.095) * np.clip((YN - 0.72) * U / 2, 0, 1)
    sh(cv, pk, vgrad('#f8a8c0', '#d8507a', 0.72, 0.87), bv=0.02, gl=0.5, sd=0, ol=0)
    cv.add('#ffffff', ell(0.70, 0.75, 0.016, 0.035, soft=2) * 0.7)
    sh(cv, X.drop(0.685, 0.505, 0.05), '#fbe0ea', bv=0.012, gl=0.9, sd=0.1, ol=0.4)
    # rose petals
    for (x, y, a, c) in ((0.62, 0.915, 20, '#e8607e'), (0.69, 0.925, -30, '#f07a96'), (0.80, 0.918, 60, '#d84a6c'),
                         (0.45, 0.92, -10, '#f07a96'), (0.86, 0.85, 10, '#e8607e'), (0.17, 0.54, 30, '#e8607e')):
        sh(cv, lens(x, y, 0.045, 0.026, a), c, bv=0.008, gl=0.4, sd=0.25, ol=0.45, ow=0.008)
    return fin(cv, 'bronze')


def hz_sugar_refinery():
    """Rows of upside-down earthenware sugar moulds on racks, dark syrup dripping into pots, a finished sugarloaf."""
    cv = Canvas(70204)
    cv.fill(vgrad('#6a4a32', '#2a1a10', 0.0, 1.0))
    cv.add('#ffd9a0', spot(0.5, 0.15, 0.7) * 0.2)
    terr = '#b8693a'
    # back row
    for x in (0.12, 0.30, 0.48, 0.66, 0.84):
        sh(cv, poly([(x - 0.065, 0.19), (x + 0.065, 0.19), (x + 0.008, 0.37), (x - 0.008, 0.37)]), mix(terr, '#3a2414', 0.45), bv=0.02, gl=0.2, sd=0.2, ol=0.45)
        sh(cv, ell(x, 0.41, 0.035, 0.03), mix('#8a4a28', '#3a2414', 0.45), bv=0.01, gl=0.2, sd=0.2, ol=0.4)
    sh(cv, rect(XMIN, 0.165, XMAX, 0.205), mix('#8a5a30', '#3a2414', 0.3), bv=0.008, gl=0.2, sd=0.3)
    for x in (0.12, 0.30, 0.48, 0.66, 0.84):
        det(cv, ell(x, 0.18, 0.06, 0.016), '#c8b490', bv=0.004)
    # front row
    xs = (0.17, 0.41, 0.63)
    for x in xs:
        sh(cv, poly([(x - 0.105, 0.48), (x + 0.105, 0.48), (x + 0.013, 0.76), (x - 0.013, 0.76)]), terr, bv=0.035, gl=0.3, sd=0.3)
    sh(cv, rect(XMIN, 0.455, XMAX, 0.51), '#8a5a30', bv=0.012, gl=0.3, sd=0.35)
    for x in xs:
        sh(cv, ell(x, 0.475, 0.105, 0.028), '#c87a46', bv=0.008, gl=0.3, sd=0, ol=0.5)
        det(cv, ell(x, 0.478, 0.088, 0.02), '#e8d6b0', bv=0.006, gl=0.3)
        sh(cv, X.drop(x, 0.795, 0.05), '#3a1a06', bv=0.01, gl=0.8, sd=0.1, ol=0.3)
        pot = union(ell(x, 0.865, 0.08, 0.055), rect(x - 0.055, 0.81, x + 0.055, 0.84))
        sh(cv, pot, '#8a4a28', bv=0.025, gl=0.35, sd=0.4)
        sh(cv, ell(x, 0.815, 0.06, 0.014), '#2a1206', bv=0.004, depth=-1, gl=0.3, sd=0, ol=0.4)
    loaf(cv, 0.835, 0.46, 0.895, 0.085, ytop=0.68)
    return fin(cv, 'bronze')


def hz_rum_distillery():
    """A squat copper pot still with a swan-neck pipe, an oak cask, a glass of amber rum; Caribbean light through
    the doorway."""
    cv = Canvas(70205)
    cv.fill(vgrad('#4a3424', '#22160e', 0.0, 0.82))
    door = rect(0.57, 0.12, 0.90, 0.80)
    sky = vgrad('#5cc0ea', '#e6f8ff', 0.12, 0.55)
    cv.over(sky, door)
    cv.over('#1fa8b8', door * band(0.52, 0.60))
    cv.add('#ffffff', door * hardband(band(0, 1), 0.525, 0.004) * 0.5)
    cv.over(vgrad('#f6e2a8', '#e0c080', 0.60, 0.80), door * band(0.60, 0.81))
    pm = palm(0.82, 0.70, 0.46, 0.1) * door
    cv.over('#2f6a3a', pm)
    cv.add('#ffffff', spot(0.72, 0.30, 0.25) * door * 0.3)
    jamb = sub(rect(0.545, 0.095, 0.925, 0.80), door)
    sh(cv, jamb, '#5a3a22', bv=0.012, gl=0.2, sd=0.3)
    cv.over(vgrad('#6a4a32', '#3a2618', 0.80, 1.0), band(0.80, 1.01))
    cv.add('#ffe6a8', poly([(0.57, 0.80), (0.90, 0.80), (0.70, 1.0), (0.30, 1.0)], soft=6) * 0.3)
    # firebox and still
    sh(cv, rect(0.10, 0.76, 0.58, 0.905), '#9a4a30', bv=0.012, gl=0.2, sd=0.4)
    fo = rrect(0.27, 0.80, 0.41, 0.905, 0.02)
    sh(cv, fo, '#1a0a04', bv=0.008, depth=-1, gl=0, sd=0, ol=0.3)
    cv.glow(fo, '#ff7a20', 0.03, 0.8)
    cv.add('#ffb050', fo * 0.6)
    body = union(ell(0.34, 0.60, 0.225, 0.165), rect(0.115, 0.60, 0.565, 0.73), ell(0.34, 0.73, 0.225, 0.04))
    sh(cv, body, '#c86a34', bv=0.06, gl=0.75, sd=0.4)
    det(cv, hardband(body, 0.66, 0.006), '#8a4420', bv=0)
    sh(cv, rect(0.30, 0.38, 0.38, 0.46), '#b8622e', bv=0.012, gl=0.5, sd=0.25)
    sh(cv, ell(0.34, 0.37, 0.085, 0.06), '#d07a3e', bv=0.03, gl=0.75, sd=0.25)
    neck = bez((0.37, 0.33), (0.47, 0.13), (0.66, 0.30), 20) + [(0.71, 0.40)]
    sh(cv, blade(neck, 0.042, 0.024), '#c86a34', bv=0.012, gl=0.7, sd=0.35)
    cv.add('#fff0d8', ell(0.27, 0.53, 0.04, 0.05, soft=3) * 0.45)
    # cask on its side
    cask = inter(ell(0.755, 0.745, 0.17, 0.135), rect(0.605, 0.6, 0.905, 0.89))
    sh(cv, cask, '#8a5a30', bv=0.03, gl=0.35, sd=0.4)
    cv.mul(lines([((0.61, y), (0.90, y)) for y in (0.67, 0.71, 0.75, 0.79, 0.83)], 0.004) * cask, 0.3)
    for x in (0.64, 0.685, 0.825, 0.87):
        det(cv, cask * np.clip((0.012 - np.abs(XN - x)) * U / 1.5, 0, 1), '#3a3430', bv=0.004, gl=0.5)
    # glass of rum on the cask
    gl_ = poly([(0.705, 0.505), (0.805, 0.505), (0.797, 0.615), (0.713, 0.615)])
    glassy(cv, gl_, '#f6f0e0', a=0.35, rim=0.008)
    rum = gl_ * np.clip((YN - 0.54) * U / 2, 0, 1)
    sh(cv, rum, vgrad('#f0a030', '#a8560c', 0.54, 0.62), bv=0.01, gl=0.5, sd=0, ol=0)
    cv.glow(rum, '#ffb040', 0.02, 0.4)
    cv.add('#ffffff', rect(0.715, 0.515, 0.725, 0.605, soft=1.5) * 0.6)
    return fin(cv, 'bronze')


def hz_chocolate_house():
    """A tall silver chocolate pot with a wooden mill through its lid, a cup of frothy chocolate and a fan of
    playing cards on a green gaming table."""
    cv = Canvas(70206)
    cv.fill(vgrad('#6e1e1e', '#3a0e0e', 0.0, 0.60))
    dam = (np.sin(XN * 60) * np.sin(YN * 60) > 0.6).astype(np.float32)
    cv.add('#c08a4a', blur(dam, 0.003) * band(0, 0.58) * 0.12)
    cv.add('#ffcf80', spot(0.2, 0.18, 0.45) * 0.35)
    cv.over(vgrad('#2f7a4a', '#123a22', 0.58, 1.0), band(0.585, 1.01))
    cv.add('#ffffff', hardband(band(0, 1), 0.59, 0.004) * 0.25)
    tex(cv, band(0.59, 1), 0.08, 50)
    # pot
    px = 0.42
    sh(cv, line([(0.31, 0.53), (0.13, 0.475)], 0.042), '#3a2010', bv=0.014, gl=0.4, sd=0.35)
    sh(cv, line([(0.33, 0.535), (0.285, 0.52)], 0.05), '#c8d0d8', bv=0.012, gl=0.7, sd=0.2)
    sh(cv, rect(px - 0.012, 0.08, px + 0.012, 0.30), '#7a4a24', bv=0.008, gl=0.4, sd=0.3)
    sh(cv, ell(px, 0.09, 0.022, 0.018), '#8a5a2c', bv=0.01, gl=0.4, sd=0, ol=0.5)
    spout = poly([(0.495, 0.36), (0.595, 0.30), (0.585, 0.345), (0.505, 0.425)])
    body = union(ell(px, 0.63, 0.135, 0.175), poly([(0.305, 0.62), (0.535, 0.62), (0.495, 0.315), (0.345, 0.315)]),
                 poly([(px - 0.085, 0.78), (px + 0.085, 0.78), (px + 0.11, 0.835), (px - 0.11, 0.835)]), spout)
    sh(cv, body, '#d6dde4', bv=0.06, gl=0.85, sd=0.4)
    cv.mul(body * np.clip(1 - np.abs(XN - (px + 0.06)) / 0.02, 0, 1), 0.35)
    cv.mul(body * np.clip(1 - np.abs(XN - (px - 0.10)) / 0.012, 0, 1), 0.25)
    cv.add('#ffe0b0', body * spot(px - 0.05, 0.50, 0.12) * 0.4)
    sh(cv, ell(px, 0.31, 0.085, 0.035), '#e6ecf2', bv=0.014, gl=0.8, sd=0.1, ol=0.5)
    sh(cv, rect(px - 0.012, 0.20, px + 0.012, 0.31) * (YN < 0.30), '#7a4a24', bv=0.006, gl=0.4, sd=0, ol=0.4)
    sh(cv, ell(px, 0.295, 0.02, 0.01), '#9aa4ae', bv=0.004, gl=0.5, sd=0, ol=0.3)
    # cup of chocolate
    cx = 0.75
    sh(cv, ell(cx, 0.80, 0.135, 0.03), '#f4efe6', bv=0.01, gl=0.4, sd=0.35)
    sh(cv, ring(cx + 0.10, 0.70, 0.032, 0.04, 0.016), '#f4efe6', bv=0.006, gl=0.4, sd=0.2)
    cup = union(poly([(cx - 0.09, 0.62), (cx + 0.09, 0.62), (cx + 0.07, 0.785), (cx - 0.07, 0.785)]), ell(cx, 0.785, 0.07, 0.016))
    sh(cv, cup, '#f8f4ec', bv=0.03, gl=0.5, sd=0.35)
    det(cv, hardband(cup, 0.67, 0.009), '#2f5aa8', bv=0)
    sh(cv, ell(cx, 0.62, 0.09, 0.022), '#4a2414', bv=0.006, gl=0.3, sd=0, ol=0.4)
    froth = ells([(cx - 0.04, 0.606, 0.04, 0.026), (cx + 0.03, 0.60, 0.045, 0.03), (cx - 0.005, 0.585, 0.035, 0.025), (cx + 0.06, 0.612, 0.025, 0.016)])
    sh(cv, froth, '#d8b08a', bv=0.016, gl=0.5, sd=0.15, ol=0.4)
    for (x, y, r) in ((cx - 0.03, 0.598, 0.008), (cx + 0.02, 0.588, 0.006), (cx + 0.045, 0.603, 0.007)):
        cv.add('#ffffff', ring(x, y, r, r, 0.003) * 0.5)
    # fan of cards
    pv = (0.215, 0.915)
    for k, a in enumerate((40, 20, 0, -20)):
        cm = rot(rrect(pv[0] - 0.055, pv[1] - 0.17, pv[0] + 0.055, pv[1], 0.012), a, pv[0], pv[1])
        sh(cv, cm, '#faf6ee', bv=0.008, gl=0.3, sd=0.3, ol=0.6)
        c = rp((pv[0], pv[1] - 0.115), pv, a)
        pip = rot(poly([(c[0], c[1] - 0.03), (c[0] + 0.02, c[1]), (c[0], c[1] + 0.03), (c[0] - 0.02, c[1])]), a, c[0], c[1])
        det(cv, pip, '#c8202a' if k % 2 == 0 else '#1a1a22', bv=0.004, gl=0.4)
    return fin(cv, 'bronze')


def hz_cold_store():
    """A heavy insulated cold-store door open a crack: cold mist rolls out; inside, hanging carcasses and frosted crates."""
    cv = Canvas(70207)
    rib = 0.5 + 0.5 * np.sin(XN * 2 * math.pi / 0.035)
    cv.fill(vgrad('#94a2b0', '#5e6c7a', 0.0, 0.88) * (0.9 + 0.12 * rib)[..., None])
    cv.over(vgrad('#a8aeb4', '#6a7078', 0.88, 1.0), band(0.88, 1.01))
    sh(cv, sub(rect(0.13, 0.10, 0.90, 0.90), rect(0.18, 0.15, 0.86, 0.885)), '#4a5562', bv=0.02, gl=0.4, sd=0.35)
    gap = rect(0.18, 0.15, 0.86, 0.885)
    cv.over(vgrad('#d8eef8', '#4f7aa0', 0.15, 0.885), gap)
    fr = np.clip((noise(cv.rng, 30, 3) - 0.45) * 2.5, 0, 1)
    cv.over('#ffffff', gap * fr * 0.25)
    cv.over('#7a8a9a', rect(0.18, 0.19, 0.86, 0.205) * 0.9)
    # carcasses, far to near
    for (x, top, h, k) in ((0.60, 0.205, 0.30, 0.55), (0.70, 0.205, 0.32, 0.5), (0.80, 0.205, 0.34, 0.45),
                           (0.64, 0.205, 0.48, 0.0), (0.79, 0.205, 0.50, 0.0)):
        cv.over('#3a3a40', line([(x, top), (x, top + 0.03)], 0.007) * 0.9)
        cv.over('#3a3a40', arc(x + 0.008, top + 0.035, 0.008, 0.008, 0, 200, 0.005) * 0.9)
        t0 = top + 0.04
        # a side of beef hung by the hind leg: narrow shank at the hook, broad haunch and ribs, tapering neck
        cm = union(poly([(x - h * 0.03, t0), (x + h * 0.03, t0), (x + h * 0.16, t0 + h * 0.30), (x + h * 0.15, t0 + h * 0.70),
                         (x + h * 0.06, t0 + h), (x - h * 0.05, t0 + h), (x - h * 0.13, t0 + h * 0.62), (x - h * 0.12, t0 + h * 0.28)]),
                   ell(x + h * 0.02, t0 + h * 0.38, h * 0.15, h * 0.16))
        c = mix('#b8303c', '#a8c8e0', k)
        sh(cv, cm, c, bv=0.025, gl=0.35, sd=0.25 * (1 - k), ol=0.5 * (1 - k * 0.6))
        fc = mix('#f6ece4', '#d8ecf8', k)
        ribs = lines([bez((x - h * 0.12, t0 + h * f), (x, t0 + h * (f + 0.04)), (x + h * 0.14, t0 + h * f), 8) for f in (0.50, 0.60, 0.70, 0.80)], mw(0.009, 0.004))
        cv.over(fc, ribs * cm * 0.75)
        cv.over(fc, np.clip(cm - shift(cm, -0.012, 0), 0, 1) * 0.8)
        cv.over('#ffffff', cm * fr * 0.3)
    # crates, frosted
    for (x0, y0, x1, y1) in ((0.56, 0.74, 0.72, 0.885), (0.70, 0.70, 0.86, 0.885), (0.62, 0.62, 0.78, 0.74)):
        cm = rect(x0, y0, x1, y1)
        sh(cv, cm, '#7a6a5a', bv=0.01, gl=0.2, sd=0.3)
        cv.mul(lines([((x0, y0 + (y1 - y0) * f), (x1, y0 + (y1 - y0) * f)) for f in (0.33, 0.66)], 0.006) * cm, 0.4)
        cv.over('#f4faff', cm * band(y0, y0 + 0.02) * 0.9)
        cv.over('#ffffff', cm * fr * 0.35)
    # the door, slid most of the way across
    dm = rect(0.15, 0.13, 0.555, 0.895)
    sh(cv, dm, '#c8d2dc', bv=0.03, gl=0.4, sd=0.45)
    cv.mul(lines([((0.17, y), (0.53, y)) for y in np.arange(0.20, 0.88, 0.07)], 0.006) * dm, 0.15)
    det(cv, rect(0.54, 0.13, 0.565, 0.895), '#e8c040', bv=0.006, gl=0.4)
    sh(cv, rrect(0.47, 0.42, 0.50, 0.66, 0.012), '#3a4450', bv=0.01, gl=0.6, sd=0.3)
    sh(cv, rect(0.43, 0.52, 0.51, 0.56), '#56606c', bv=0.008, gl=0.6, sd=0.25)
    cv.over('#ffffff', dm * np.clip((noise(cv.rng, 50, 2) - 0.6) * 3, 0, 1) * np.clip((XN - 0.40) / 0.15, 0, 1) * 0.5)
    # mist rolling out over the threshold
    n = noise(cv.rng, 9, 4)
    mist = np.clip((n - 0.30) * 2.4, 0, 1) * np.clip(1 - np.abs(YN - 0.85) / 0.13, 0, 1)
    mist = mist * np.clip(1.5 - np.abs(XN - 0.60) / 0.36, 0, 1)
    mist = union(mist, np.clip((n - 0.4) * 3, 0, 1) * np.clip(1 - np.abs(XN - 0.575) / 0.05, 0, 1) * band(0.35, 0.9))
    cv.over('#f4faff', blur(mist, 0.008) * 0.95)
    cv.add('#ffffff', blur(mist, 0.03) * 0.25)
    cv.add('#cfe8ff', blur(gap * band(0.6, 0.9), 0.04) * 0.2)
    return fin(cv, 'steel')


def hz_frozen_food_plant():
    """A conveyor carries frozen fish fillets and green peas into a plate freezer that breathes white frost."""
    cv = Canvas(70208)
    cv.fill(vgrad('#dfe8ee', '#8a9eae', 0.0, 0.86))
    cv.over(vgrad('#9aa6b0', '#5a6670', 0.86, 1.0), band(0.86, 1.01))
    # plate freezer
    fx0, fx1 = 0.58, 0.91
    front = rect(fx0, 0.17, fx1, 0.86)
    sh(cv, front, metal_field(fx0, fx1, '#c8d2da', 0.25), bv=0.02, gl=0.4, sd=0.4)
    for y in np.arange(0.22, 0.50, 0.055):
        det(cv, rect(fx0 + 0.02, y, fx1 - 0.02, y + 0.018), '#4a5662', bv=0.004, depth=-1)
        cv.over('#ffffff', rect(fx0 + 0.02, y + 0.018, fx1 - 0.02, y + 0.024) * 0.5)
    mouth = rect(fx0 + 0.0, 0.53, fx1 - 0.06, 0.67)
    sh(cv, mouth, '#1c3448', bv=0.01, depth=-1, gl=0, sd=0, ol=0.4)
    cv.add('#6fc0ff', blur(mouth, 0.02) * mouth * 0.6)
    for y in (0.56, 0.60, 0.64):
        cv.over('#bfe4ff', rect(fx0 + 0.04, y, fx1 - 0.08, y + 0.008) * 0.6)
    sh(cv, rect(fx0, 0.70, fx1, 0.86) * 0 + rrect(fx1 - 0.08, 0.70, fx1 - 0.02, 0.80, 0.01), '#2f8a4a', bv=0.006, gl=0.5, sd=0.2, ol=0.4)
    fr = np.clip((noise(cv.rng, 34, 3) - 0.48) * 3, 0, 1)
    cv.over('#ffffff', front * fr * 0.35)
    # conveyor
    top = poly([(0.05, 0.615), (0.62, 0.565), (0.62, 0.635), (0.05, 0.70)])
    rail = poly([(0.05, 0.70), (0.62, 0.635), (0.62, 0.67), (0.05, 0.74)])
    sh(cv, lines([((0.12, 0.72), (0.12, 0.87)), ((0.40, 0.69), (0.40, 0.87))], 0.022), '#7a8692', bv=0.006, gl=0.4, sd=0.3)
    sh(cv, rail, metal_field(0.05, 0.62, '#c8d2da', 0.2, 0.1), bv=0.008, gl=0.5, sd=0.35)
    sh(cv, top, '#3a4048', bv=0.008, gl=0.2, sd=0.2)
    cv.mul(lines([((x, 0.62 - (x - 0.05) * 0.088), (x - 0.01, 0.70 - (x - 0.05) * 0.114)) for x in np.arange(0.08, 0.62, 0.05)], 0.004) * top, 0.35)
    yc = lambda x: 0.655 - 0.075 * (x - 0.05) / 0.57
    for x in (0.15, 0.41):
        fm = lens(x, yc(x) - 0.012, 0.15, 0.058, 6)
        sh(cv, fm, '#f6dccc', bv=0.02, gl=0.4, sd=0.3, ol=0.5)
        det(cv, lens(x, yc(x) - 0.012, 0.11, 0.016, 6), '#eeb49c', bv=0.004)
        cv.over('#ffffff', fm * fr * 0.4)
    rng = np.random.default_rng(11)
    for x in (0.28, 0.53):
        tray = poly([(x - 0.065, yc(x) - 0.005), (x + 0.065, yc(x) - 0.012), (x + 0.06, yc(x) + 0.02), (x - 0.06, yc(x) + 0.028)])
        sh(cv, tray, '#d8e0e6', bv=0.006, gl=0.5, sd=0.3, ol=0.5)
        pe = []
        for i in range(18):
            px_ = x + (rng.random() - 0.5) * 0.11
            py_ = yc(x) - 0.004 - rng.random() * 0.035 * (1 - abs(px_ - x) / 0.07)
            pe.append((px_, py_, 0.016, 0.016))
        pe.sort(key=lambda p: p[1])
        for p in pe:
            sh(cv, ell(p[0], p[1], p[2]), '#5cb83a', bv=0.008, gl=0.6, sd=0.1, ol=0.4, ow=0.007)
    # frost breathing out of the mouth
    n = noise(cv.rng, 8, 4)
    fm = np.clip((n - 0.38) * 2.3, 0, 1) * spot(0.56, 0.58, 0.26)
    cv.over('#f6fbff', blur(fm, 0.008) * 0.9)
    return fin(cv, 'steel')


def hz_precision_fermentation_plant():
    """A gleaming stainless fermentation tank with pipes and a sight glass of cloudy liquid; a glass of milk."""
    cv = Canvas(70209)
    cv.fill(vgrad('#8aa29a', '#46605a', 0.0, 0.86))
    cv.add('#e8fff4', spot(0.55, 0.3, 0.6) * 0.25)
    cv.over(vgrad('#b8c4c0', '#7a8884', 0.86, 1.0), band(0.86, 1.01))
    cv.mul(lines([((x, 0.86), (x + (x - 0.5) * 0.4, 1.0)) for x in np.arange(XMIN, XMAX, 0.12)], 0.004), 0.25)
    # pipe run behind
    pipe = lines([((0.55, 0.15), (0.55, 0.115), (0.875, 0.115), (0.875, 0.86)), ((0.74, 0.62), (0.875, 0.62))], 0.03)
    sh(cv, pipe, '#c0c8d0', bv=0.01, gl=0.7, sd=0.35)
    for (x, y) in ((0.875, 0.30), (0.875, 0.75)):
        sh(cv, rect(x - 0.025, y - 0.012, x + 0.025, y + 0.012), '#9aa4ae', bv=0.006, gl=0.6, sd=0.2)
    hw = union(ring(0.875, 0.45, 0.045, 0.045, 0.014), lines([((0.83, 0.45), (0.92, 0.45)), ((0.875, 0.405), (0.875, 0.495))], 0.01))
    sh(cv, hw, '#3fae5a', bv=0.006, gl=0.6, sd=0.3)
    # tank
    x0, x1 = 0.34, 0.74
    tank = union(rect(x0, 0.22, x1, 0.70), ell(0.54, 0.22, 0.20, 0.075), poly([(x0, 0.70), (x1, 0.70), (0.58, 0.80), (0.50, 0.80)]))
    sh(cv, lines([((0.37, 0.68), (0.35, 0.90)), ((0.71, 0.68), (0.73, 0.90)), ((0.54, 0.75), (0.54, 0.90))], 0.022), '#9aa4ae', bv=0.006, gl=0.5, sd=0.3)
    sh(cv, tank, metal_field(x0, x1, '#d0d8de', 0.28), bv=0.03, gl=0.5, sd=0.45)
    for y in (0.30, 0.66):
        det(cv, hardband(tank, y, 0.006), '#8a949e', bv=0.002)
    sh(cv, rrect(0.47, 0.16, 0.57, 0.20, 0.01), '#aab4be', bv=0.008, gl=0.6, sd=0.2)
    # sight glass
    sg = rrect(0.49, 0.34, 0.585, 0.62, 0.035)
    sh(cv, sg, '#7a848e', bv=0.012, gl=0.6, sd=0.3)
    win = rrect(0.505, 0.355, 0.57, 0.605, 0.025)
    cv.over('#6a7a82', win)
    cl = win * np.clip((YN - 0.43) * U / 2, 0, 1)
    cv.over(vgrad('#f4f6ee', '#d8dccf', 0.43, 0.6), cl)
    cv.over('#ffffff', cl * np.clip((noise(cv.rng, 40, 3) - 0.45) * 3, 0, 1) * 0.5)
    cv.add('#ffffff', rect(0.512, 0.37, 0.522, 0.59, soft=1.5) * 0.6)
    for y in (0.35, 0.61):
        for x in (0.50, 0.575):
            det(cv, ell(x, y, 0.007), '#c8d0d8', bv=0.003, gl=0.7)
    # control box with green light
    sh(cv, rrect(0.36, 0.40, 0.44, 0.50, 0.008), '#e6ecee', bv=0.008, gl=0.5, sd=0.3)
    cv.glow(ell(0.38, 0.425, 0.012), '#5aff7a', 0.02, 0.9)
    det(cv, ell(0.38, 0.425, 0.010), '#7aff96', bv=0.004, gl=0.9)
    det(cv, rect(0.395, 0.455, 0.43, 0.47), '#2a3a34', bv=0.002)
    # glass of milk in front
    g = poly([(0.125, 0.56), (0.305, 0.56), (0.29, 0.885), (0.14, 0.885)])
    glassy(cv, g, '#f2fbff', a=0.25, rim=0.01)
    milk = g * np.clip((YN - 0.60) * U / 2, 0, 1)
    sh(cv, milk, '#fbfbf6', bv=0.03, gl=0.4, sd=0, ol=0)
    det(cv, ell(0.2155, 0.60, 0.083, 0.012) * g, '#ffffff', bv=0.003)
    cv.add('#ffffff', rect(0.142, 0.58, 0.156, 0.87, soft=1.5) * 0.5)
    return fin(cv, 'steel')


# ============================================================== WONDERS
# ---------------------------------------------------------------- Monte Testaccio
def _mound(cv, cx, base, hw, top, n=4, seed=5, size=0.018, grass=0.3, limec='#f2efe6'):
    """A terraced hill of broken amphora sherds; returns its mask and the tiers' top y and half widths."""
    rng = np.random.default_rng(seed)
    tiers = []
    for i in range(n):
        yb = base - (base - top) * i / n
        yt = base - (base - top) * (i + 1) / n
        wb = hw * (1 - 0.72 * i / n)
        wt = hw * (1 - 0.72 * (i + 0.85) / n)
        tiers.append((yb, yt, wb, wt))
    tex_ = shards(rng, cx - hw - 0.05, top - 0.05, cx + hw + 0.05, base + 0.02, int(900 * hw * (base - top) / (size * size * 1.2)), size)
    allm = Z()
    for (yb, yt, wb, wt) in reversed(tiers):
        face = poly([(cx - wb, yb), (cx + wb, yb), (cx + wt, yt), (cx - wt, yt)])
        tm = union(face, ell(cx, yt, wt, (yb - yt) * 0.18) * (YN < yt + 0.01))
        allm = union(allm, tm)
        col = full3('#c46a36') * (0.55 + 0.75 * tex_)[..., None]
        sh(cv, tm, np.clip(col, 0, 1), bv=mw(0.015, 0.006), gl=0.15, sd=0.35, ol=0.5)
        cv.mul(tm * np.clip((XN - cx) / wb, 0, 1) * 0.3)
        lime = hardband(tm, yt + (yb - yt) * 0.06, (yb - yt) * 0.07)
        cv.over(limec, lime * np.clip((noise(cv.rng, 30, 2) - 0.25) * 2.5, 0, 1) * 0.85)
        if grass:
            gm = tm * np.clip((noise(cv.rng, 16, 3) - 0.62) * 4, 0, 1) * np.clip((YN - yt) / (yb - yt) - 0.4, 0, 1)
            cv.over('#5f9a3a', gm * grass * 2.5)
    return allm, tiers


def _mound2(cv, cx, base, hw, top, n=4, seed=5, size=0.018, grass=0.35, limec='#f4f1e8', light=1.0):
    """A ROUND terraced hill of sherds: n stacked domes, each a little narrower, a lime-white ledge along each top.
    Returns (mask, list of (centre y of each dome top, half width))."""
    rng = np.random.default_rng(seed)
    step = (base - top) / (n + 0.6)
    tex_ = shards(rng, cx - hw - 0.05, top - 0.05, cx + hw + 0.05, base + 0.02,
                  int(700 * hw * (base - top) / (size * size)), size)
    col = np.clip(full3('#c46a36') * (0.55 + 0.75 * tex_)[..., None], 0, 1)
    allm = Z()
    tops = []
    for i in reversed(range(n)):
        b = base - i * step
        w = hw * (1 - 0.70 * i / n)
        h = step * 1.6
        dm = ell(cx, b, w, h) * (YN < b + 0.002)
        if i == 0:
            dm = union(dm, rect(cx - w, b - 0.002, cx + w, base + 0.03) * (YN < base + 0.03))
        allm = union(allm, dm)
        sh(cv, dm, col, bv=mw(0.03, 0.012), gl=0.15, sd=0.35, ol=0.5)
        cv.mul(dm * np.clip((XN - cx) / w, 0, 1) * 0.35 * light)
        rimb = edge_band(dm * (YN < b - h * 0.25), mw(0.018, 0.007)).astype(np.float32)
        cv.over(limec, blur(rimb, 0.002) * np.clip((noise(cv.rng, 30, 2) - 0.2) * 2.5, 0, 1) * 0.9)
        if grass:
            gm = dm * np.clip((noise(cv.rng, 14, 3) - 0.60) * 4, 0, 1) * np.clip((YN - (b - h)) / h - 0.45, 0, 1)
            cv.over('#5f9a3a', gm * grass * 2.5)
        tops.append((b - h, w))
    return allm, tops


def hz_monte_testaccio():
    cv = Canvas(70301)
    if ICON:
        K.sky(cv, 'noon', horizon=0.84, sun=(0.84, 0.20, 0.05, '#fff2c0'), clouds=0.3)
        K.land(cv, '#5f9a3a', 0.84)
        K.hills(cv, 0.80, '#6a9a4a', 0.02)
        m, tops = _mound2(cv, 0.555, 0.885, 0.45, 0.46, n=4, seed=5, size=0.024)
        jar, ins = dressel(0.585, 0.345, 0.115, ang=-28, broken=True)
        sh(cv, jar, '#d8804a', bv=0.045, gl=0.4, sd=0.4)
        det(cv, ins, '#7a3a1c', bv=0.01, depth=-1)
        for (x, y, a) in ((0.43, 0.465, 10), (0.69, 0.465, -20), (0.48, 0.445, 40)):
            sh(cv, rot(poly([(x - 0.03, y), (x + 0.025, y - 0.012), (x + 0.03, y + 0.01), (x - 0.02, y + 0.012)]), a, x, y), '#c8703a', bv=0.006, gl=0.3, sd=0.25, ol=0.45)
    else:
        _testaccio_splash(cv)
    return fin(cv, 'gold', 'gold')


def _roman_bldg(cv, x0, x1, base, top, col='#c89a6a', roof='#a8482c', arches=0, rng=None):
    """A Roman brick building: wall, low tiled roof, optional arched doorways (horrea)."""
    wm = rect(x0, top, x1, base)
    sh(cv, wm, col, bv=0.005, gl=0.15, sd=0.3, ol=0.45)
    tex(cv, wm, 0.15, 60)
    rh = (base - top) * 0.22
    rm = poly([(x0 - 0.008, top + 0.002), (x1 + 0.008, top + 0.002), (x1 - rh * 0.6, top - rh), (x0 + rh * 0.6, top - rh)])
    sh(cv, rm, roof, bv=0.004, gl=0.2, sd=0.25, ol=0.45)
    cv.mul(lines([((x, top - rh), (x, top)) for x in np.arange(x0 + 0.01, x1, 0.012)], 0.0015) * rm, 0.3)
    if arches:
        am = Z()
        aw = (x1 - x0) / arches
        for i in range(arches):
            ax = x0 + aw * (i + 0.5)
            am = union(am, rect(ax - aw * 0.28, top + (base - top) * 0.35, ax + aw * 0.28, base), ell(ax, top + (base - top) * 0.35, aw * 0.28, aw * 0.28))
        det(cv, am, '#2a1a12', bv=0.003, depth=-1)
    return wm


def _testaccio_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#6a8cc8', '#f8cf96', 0.0, 0.64))
    n = noise(rng, 4, 3)
    cv.over('#fff0d8', np.clip((n - 0.55) * 2.4, 0, 1) * 0.35 * np.clip(1 - YN / 0.6, 0, 1))
    cv.add('#ffd890', spot(-0.10, 0.40, 0.8) * 0.6)
    cv.over('#fff8e0', ell(-0.10, 0.40, 0.03, soft=2))
    for (cx_, cy_, rx_) in ((0.15, 0.16, 0.16), (0.88, 0.12, 0.12), (1.15, 0.24, 0.10), (-0.15, 0.22, 0.09)):
        cl = ells([(cx_, cy_, rx_, rx_ * 0.18), (cx_ - rx_ * 0.4, cy_ - 0.012, rx_ * 0.4, rx_ * 0.14), (cx_ + rx_ * 0.3, cy_ - 0.016, rx_ * 0.45, rx_ * 0.16)], soft=6)
        cv.over('#ffe2c0', cl * 0.55)
        cv.mul(shift(cl, 0, 0.01) * (1 - cl), 0.06)
    K.hills(cv, 0.575, '#8a9a72', 0.03)
    for (px_, pb, ps) in ((-0.20, 0.60, 0.10), (-0.12, 0.59, 0.08), (0.90, 0.62, 0.09), (1.21, 0.60, 0.10)):
        sh(cv, line([(px_, pb), (px_ + 0.01, pb - ps * 0.9)], 0.006), '#5a4030', bv=0, sd=0.15, ol=0.4)
        sh(cv, ells([(px_ + 0.01, pb - ps, ps * 0.55, ps * 0.20), (px_ - ps * 0.2, pb - ps * 0.92, ps * 0.3, ps * 0.14)]), '#3f5a32', bv=0.006, gl=0.2, sd=0.2, ol=0.45)
    for x in np.arange(XMIN - 0.02, 0.30, 0.065):
        top = 0.57 + 0.04 * rng.random()
        _roman_bldg(cv, x, x + 0.055 + 0.02 * rng.random(), 0.66, top, col=mix('#e0c8a0', '#c89a70', rng.random()))
    K.pyramid(cv, 1.10, 0.665, 0.12, 0.17, '#efebe2')
    K.land(cv, '#8a8a52', 0.655)
    for x in np.arange(0.86, XMAX + 0.05, 0.07):
        top = 0.59 + 0.03 * rng.random()
        if abs(x - 1.10) > 0.08:
            _roman_bldg(cv, x, x + 0.06, 0.67, top, col=mix('#e0c8a0', '#c89a70', rng.random()))
    # the mound of sherds
    m, tops = _mound2(cv, 0.55, 0.775, 0.58, 0.25, n=5, seed=8, size=0.009, grass=0.12)
    sm = lambda x: 0.775 - (0.775 - 0.25) / 5.6 * 4 - (0.775 - 0.25) / 5.6 * 1.6 * math.sqrt(max(0.0, 1 - ((x - 0.55) / (0.58 * (1 - 0.70 * 4 / 5))) ** 2))
    # the ramp, dusty with lime
    ramp = line([(-0.03, 0.785), (0.70, 0.505), (0.40, 0.300)], 0.03)
    sh(cv, ramp, '#b8946a', bv=0.006, gl=0.15, sd=0.35, ol=0.5)
    tex(cv, ramp, 0.25, 80)
    cv.over('#f4f0e6', ramp * np.clip((noise(rng, 60, 2) - 0.55) * 3, 0, 1) * 0.35)
    # donkeys with jars climbing, a driver behind
    S1 = lambda t: (-0.03 + 0.73 * t, 0.785 - 0.28 * t)
    folk(cv, 0.06, 0.755, 0.085, d=1, top='#a8724a', skin='#b8845a', arm=(70, 40), arm2=-20, stride=0.25, lean=0.15, rimc='#ffe0b0')
    sh(cv, line([(0.085, 0.70), (0.12, 0.66)], 0.003), '#4a3020', bv=0, sd=0.1, ol=0.3)
    for t in (0.24, 0.47, 0.70):
        x, y = S1(t)
        donkey(cv, x, y + 0.004, 0.066, d=1, col='#6a5e54', load='#d8844a', lit='#ffe0b0')
    donkey(cv, 0.56, 0.415, 0.058, d=-1, col='#62564c', load='#d8844a', lit='#ffe0b0')
    # whole jars waiting on the summit, workers smashing and laying sherds, lime scattered
    for (x, dx) in ((0.40, 0.0), (0.425, 0.0), (0.41, -0.012)):
        jar, _ = dressel(x, sm(x) - 0.022 + (0.0 if dx == 0 else -0.03), 0.017, ang=8)
        sh(cv, jar, '#d07a44', bv=0.006, gl=0.35, sd=0.3, ol=0.5)
    for (x, s, kw) in ((0.49, 0.075, dict(arm=165, arm2=-30, top='#b05a3a', stride=0.2)),
                       (0.61, 0.07, dict(arm=(60, 80), arm2=(40, 70), lean=0.7, top='#8a6a4a', stride=0.3)),
                       (0.71, 0.075, dict(arm=100, arm2=30, top='#c8a070', stride=0.15))):
        hand, (hx, hy), hr = folk(cv, x, sm(x) + 0.004, s, d=1, skin='#b07a50', hair='#2a1e14', rimc='#ffe0b0', **kw)
        if x == 0.49 and hand is not None:
            sh(cv, union(line([hand, (hand[0] + 0.02, hand[1] - 0.025)], 0.004), rect(hand[0] + 0.012, hand[1] - 0.04, hand[0] + 0.034, hand[1] - 0.026)), '#5a3a22', bv=0.002, sd=0.2, ol=0.4)
            jar, ins = dressel(x + 0.04, sm(x + 0.04) - 0.016, 0.016, ang=-20, broken=True)
            sh(cv, jar, '#d07a44', bv=0.005, gl=0.35, sd=0.3, ol=0.5)
            det(cv, ins, '#7a3a1c', bv=0.002, depth=-1)
        if x == 0.71 and hand is not None:
            pf = Z()
            for k in range(7):
                pf = union(pf, ell(hand[0] + 0.012 + 0.012 * k + 0.006 * rng.random(), hand[1] + 0.006 * k - 0.004 * rng.random(), 0.008 + 0.002 * k, soft=3))
            cv.over('#ffffff', pf * 0.6)
            sh(cv, ell(x - 0.02, sm(x) - 0.03, 0.014, 0.012), '#a8844a', bv=0.003, gl=0.2, sd=0.2, ol=0.4)
    # warehouses on the river, the quay, the Tiber and barges
    _roman_bldg(cv, XMIN - 0.05, 0.20, 0.835, 0.66, col='#c8875a', arches=7)
    _roman_bldg(cv, 0.93, XMAX + 0.05, 0.835, 0.69, col='#c8875a', arches=4)
    sh(cv, rect(XMIN - 0.1, 0.83, XMAX + 0.1, 0.87), '#cbb592', bv=0.006, gl=0.2, sd=0.3, ol=0.45)
    cv.mul(lines([((x, 0.83), (x, 0.87)) for x in np.arange(XMIN, XMAX, 0.05)], 0.0015), 0.3)
    river = band(0.87, 1.01)
    cv.over(vgrad('#5a96a2', '#1f4a5a', 0.87, 1.0), river)
    n2 = noise(rng, 40, 2)
    gl_ = (np.sin(YN * 260 + n2 * 6) > 0.8).astype(np.float32)
    cv.add('#ffe0b0', blur(gl_, 0.0015) * river * 0.35)
    for (bx0, bx1) in ((-0.20, 0.20), (0.38, 0.76)):
        hull = poly([(bx0 - 0.03, 0.885), (bx1 + 0.03, 0.885), (bx1, 0.935), (bx0, 0.935)])
        sh(cv, hull, '#5a3a22', bv=0.006, gl=0.3, sd=0.3, ol=0.5)
        det(cv, rect(bx0 - 0.025, 0.885, bx1 + 0.025, 0.893), '#7a5232', bv=0.002)
        for row, yy in enumerate((0.87, 0.85)):
            xs = np.arange(bx0 + 0.02 + 0.012 * row, bx1 - 0.01, 0.026)
            for x in xs:
                jar, _ = dressel(x, yy, 0.013, ang=(rng.random() - 0.5) * 20)
                sh(cv, jar, mix('#d07a44', '#b8602e', rng.random()), bv=0.004, gl=0.35, sd=0.2, ol=0.5)
    sh(cv, line([(0.70, 0.88), (0.80, 0.84)], 0.006), '#8a6a44', bv=0, sd=0.2, ol=0.4)
    for (x, d, lean) in ((0.26, -1, 0.1), (0.82, -1, 0.15), (0.90, 1, 0.1)):
        hand, (hx, hy), hr = folk(cv, x, 0.86, 0.095, d=d, top='#c8a070', skin='#b07a50', arm=(150, 140), arm2=10, stride=0.25, lean=lean, rimc='#ffe0b0')
        am = amph_side(hx + d * 0.012, hy - 0.006, 0.05, ang=-75 * d)
        sh(cv, am, '#d07a44', bv=0.004, gl=0.35, sd=0.2, ol=0.5)
    cv.add('#ffb060', band(0, 1.01) * 0.05)


# ---------------------------------------------------------------- Kolossi Sugar Works
def _keep(cv, x0, x1, base, top, side=0.06, col='#d8b070', ow_=None, win=True):
    """The square keep of Kolossi: plain three-storey block with a crenellated parapet and a machicolation over the door."""
    fw = x1 - x0
    face = rect(x0, top, x1, base)
    sidem = poly([(x1, top), (x1 + side, top + side * 0.15), (x1 + side, base), (x1, base)])
    sh(cv, union(face, sidem), col, bv=mw(0.012, 0.005), gl=0.2, sd=0.4)
    tex(cv, union(face, sidem), 0.18, mw(30, 60))
    det(cv, sidem, darken(col, 0.28), bv=0.004)
    merl = Z()
    nm = 6
    for i in range(nm):
        a = x0 + fw * i / nm + fw * 0.02
        merl = union(merl, rect(a, top - fw * 0.07, a + fw / nm * 0.55, top + 0.002))
    for i in range(2):
        a = x1 + side * (0.15 + 0.45 * i)
        merl = union(merl, poly([(a, top - fw * 0.07 + side * 0.03), (a + side * 0.3, top - fw * 0.07 + side * 0.05), (a + side * 0.3, top + side * 0.05), (a, top + side * 0.03)]))
    sh(cv, merl, col, bv=mw(0.006, 0.003), gl=0.2, sd=0.2, ol=0.5)
    h = base - top
    for f in (0.35, 0.68):
        det(cv, rect(x0, top + h * f, x1 + side, top + h * f + h * 0.012), darken(col, 0.15), bv=0.002)
    if win:
        wm = Z()
        for (fx, fy) in ((0.22, 0.18), (0.75, 0.18), (0.25, 0.50), (0.78, 0.52), (0.5, 0.84)):
            wx, wy = x0 + fw * fx, top + h * fy
            ww, wh = fw * 0.045, h * 0.06
            wm = union(wm, rect(wx - ww, wy - wh * 0.4, wx + ww, wy + wh), ell(wx, wy - wh * 0.4, ww, ww))
        det(cv, wm, '#2a1e14', bv=0.004, depth=-1)
    mx = x0 + fw * 0.5
    mach = union(rect(mx - fw * 0.10, top + h * 0.08, mx + fw * 0.10, top + h * 0.15),
                 polys([[(mx - fw * 0.09 + k * fw * 0.06, top + h * 0.15), (mx - fw * 0.07 + k * fw * 0.06, top + h * 0.15),
                         (mx - fw * 0.075 + k * fw * 0.06, top + h * 0.18)] for k in range(4)]))
    sh(cv, mach, lighten(col, 0.05), bv=mw(0.006, 0.003), gl=0.2, sd=0.35, ol=0.5)
    return face


def _hall(cv, x0, x1, base, top, col='#ccA466', arches=4, chim=None, glow=False, awf=0.22):
    """The long low vaulted sugar hall: stone walls with buttresses, a gently curved vault roof, pointed openings."""
    w = x1 - x0
    h = base - top
    if arches == 0:
        roof = union(rect(x0, top, x1, base), poly([(x0 + w * 0.01, top + 0.001), (x1 - w * 0.01, top + 0.001), (x1 - w * 0.04, top - h * 0.10), (x0 + w * 0.04, top - h * 0.10)]))
    else:
        roof = union(rect(x0, top, x1, base), ell((x0 + x1) / 2, top, w / 2, (base - top) * 0.22) * (YN < top + 0.01))
    sh(cv, roof, col, bv=mw(0.012, 0.005), gl=0.2, sd=0.4)
    tex(cv, roof, 0.16, mw(30, 60))
    cv.mul(roof * (YN < top) * 0.15)
    am = Z()
    bm = Z()
    for i in range(arches):
        ax = x0 + w * (i + 0.5) / arches
        aw = w / arches * awf
        am = union(am, rect(ax - aw, top + h * 0.40, ax + aw, base), inter(ell(ax - aw * 0.6, top + h * 0.40, aw * 1.6, h * 0.22), ell(ax + aw * 0.6, top + h * 0.40, aw * 1.6, h * 0.22)) * (YN < top + h * 0.41))
        if i > 0:
            bx = x0 + w * i / arches
            bm = union(bm, poly([(bx - w * 0.018, top + h * 0.05), (bx + w * 0.018, top + h * 0.05), (bx + w * 0.03, base), (bx - w * 0.03, base)]))
    if arches == 0:
        # plain long wall: one pointed doorway, a row of small high windows, buttresses
        dx = x0 + w * 0.62
        dw = w * 0.07
        am = union(rect(dx - dw, top + h * 0.45, dx + dw, base),
                   inter(ell(dx - dw * 0.55, top + h * 0.45, dw * 1.55, h * 0.25), ell(dx + dw * 0.55, top + h * 0.45, dw * 1.55, h * 0.25)) * (YN < top + h * 0.46))
        for k in range(5):
            wx = x0 + w * (0.1 + 0.2 * k)
            if abs(wx - dx) > w * 0.1:
                am = union(am, rect(wx - w * 0.012, top + h * 0.22, wx + w * 0.012, top + h * 0.38))
        for k in (1, 2, 3):
            bx = x0 + w * k / 4.0 - w * 0.06
            bm = union(bm, poly([(bx - w * 0.015, top + h * 0.35), (bx + w * 0.015, top + h * 0.35), (bx + w * 0.03, base), (bx - w * 0.03, base)]))
    if glow:
        cv.over('#2a160a', am)
        cv.add('#ff9a3a', am * vgrad('#000000', '#ffffff', top + h * 0.3, base)[..., 0] * 0.55)
    else:
        det(cv, am, '#2a1e14', bv=0.004, depth=-1)
    sh(cv, bm, darken(col, 0.06), bv=mw(0.006, 0.003), gl=0.2, sd=0.3, ol=0.45)
    if chim:
        for cxm in chim:
            cm = rect(cxm - w * 0.025, top - h * 0.55, cxm + w * 0.025, top + 0.01)
            sh(cv, cm, darken(col, 0.05), bv=mw(0.005, 0.003), gl=0.2, sd=0.3, ol=0.5)
    return roof


def _cane(cv, x, base, h, lean=0.0, col='#6aa83a', s=1.0, seed=0):
    """A sugarcane stalk with nodes and two or three long arching leaves."""
    rng = np.random.default_rng(seed)
    tx = x + lean * h
    w = mw(0.016, 0.006) * s
    st = line([(x, base), (tx, base - h)], w)
    sh(cv, st, '#8aa848', bv=0, sd=0.2, ol=0.45, ow=mw(0.008, 0.003))
    for f in np.arange(0.12, 0.95, 0.13):
        nx, ny = x + (tx - x) * f, base - h * f
        cv.over('#4a6a24', ell(nx, ny, w * 0.7, w * 0.25) * 0.8)
    for k in range(3):
        f = 0.55 + 0.18 * k
        nx, ny = x + (tx - x) * f, base - h * f
        d = 1 if (k + seed) % 2 else -1
        L = h * (0.45 + 0.2 * rng.random())
        path = bez((nx, ny), (nx + d * L * 0.5, ny - L * 0.45), (nx + d * L * 0.95, ny + L * 0.05), 12)
        sh(cv, blade(path, w * 1.6, w * 0.2), col, bv=0, sd=0.15, ol=0.4, ow=mw(0.007, 0.0025))


def hz_kolossi_sugar_works():
    cv = Canvas(70302)
    if ICON:
        K.sky(cv, 'day', horizon=0.80, clouds=0.25)
        K.land(cv, '#7ab048', 0.80)
        _hall(cv, 0.08, 0.50, 0.82, 0.58, col='#c8a066', arches=0, chim=(0.38,))
        K.puff(cv, 0.38, 0.40, 0.05, 4, '#e8e4dc', drift=(0.03, -0.03), a=0.7)
        _keep(cv, 0.44, 0.76, 0.82, 0.21, side=0.08, col='#dcb474')
        sh(cv, union(rect(0.565, 0.70, 0.635, 0.82), ell(0.60, 0.70, 0.035, 0.03)), '#3a2a1a', bv=0.006, depth=-1, sd=0, ol=0.4)
        for i, (x, h, l) in enumerate(((0.13, 0.36, 0.05), (0.26, 0.31, -0.06), (0.86, 0.35, -0.05), (0.73, 0.30, 0.06), (0.40, 0.27, 0.03))):
            _cane(cv, x, 0.955, h, l, seed=i, s=1.3)
    else:
        _kolossi_splash(cv)
    return fin(cv, 'gold', 'gold')


def _kolossi_splash(cv):
    rng = cv.rng
    K.sky(cv, 'day', horizon=0.60, sun=(1.12, 0.10, 0.035, '#fffbe0'), clouds=0.2)
    K.hills(cv, 0.53, '#a8b4c8', amp=0.035, seed_scale=2)
    K.hills(cv, 0.565, '#8a9a9a', amp=0.02, seed_scale=4)
    K.land(cv, '#cbb27c', 0.585)
    # the cane field behind the yard
    K.hills(cv, 0.575, '#5f9a34', amp=0.01, seed_scale=40)
    cv.mul(band(0.56, 0.66) * np.clip((np.sin(XN * 520 + noise(rng, 20, 2) * 30) - 0.3) * 2, 0, 1) * (YN > 0.565), 0.25)
    cv.over('#cbb27c', band(0.655, 1.01))
    K.land(cv, '#cbb27c', 0.655, haze=0)
    # the keep and its gate wall
    _keep(cv, 0.37, 0.61, 0.745, 0.10, side=0.075, col='#dcb474')
    sh(cv, union(rect(0.475, 0.39, 0.505, 0.45), ell(0.49, 0.39, 0.015, 0.012)), '#2a1e14', bv=0.003, depth=-1, sd=0, ol=0.4)
    wall = rect(0.12, 0.66, 0.40, 0.765)
    sh(cv, wall, '#d2ac6c', bv=0.005, gl=0.2, sd=0.35, ol=0.5)
    tex(cv, wall, 0.18, 60)
    merl = union(*[rect(x, 0.645, x + 0.02, 0.662) for x in np.arange(0.125, 0.40, 0.035)])
    sh(cv, merl, '#d2ac6c', bv=0.003, gl=0.2, sd=0.2, ol=0.45)
    gate = union(rect(0.235, 0.69, 0.295, 0.765), ell(0.265, 0.69, 0.03, 0.025))
    det(cv, gate, '#2a1e14', bv=0.003, depth=-1)
    # the long vaulted sugar hall, fire glowing in its arches, smoke from its chimneys
    _hall(cv, 0.68, 1.24, 0.755, 0.52, col='#cfa868', arches=4, chim=(0.80, 1.07), glow=True, awf=0.33)
    w = 1.24 - 0.68
    for i in range(4):
        ax = 0.68 + w * (i + 0.5) / 4
        pan = ell(ax, 0.74, 0.035, 0.012)
        cv.glow(pan, '#ff8a2a', 0.02, 0.6)
        sh(cv, pan, '#d07a3c', bv=0.004, gl=0.7, sd=0, ol=0.5)
        hand, _, _ = folk(cv, ax - 0.03, 0.752, 0.085, d=1, top='#3a2a1c', skin='#5a3a24', hair='#1a120c', arm=(70, 40), arm2=(50, 60), stride=0.15, lean=0.3, sh_=0)
        if hand is not None:
            sh(cv, line([(hand[0] - 0.01, hand[1] - 0.02), (ax + 0.01, 0.738)], 0.004), '#7a5a3a', bv=0, sd=0, ol=0.4)
    for x in (0.80, 1.07):
        K.puff(cv, x, 0.37, 0.04, 6, '#ece8e0', drift=(-0.025, -0.04), a=0.75)
    # the crushing mill in the yard
    mx = 0.83
    sh(cv, union(rect(mx - 0.12, 0.83, mx + 0.12, 0.865), ell(mx, 0.865, 0.12, 0.022)), '#9a948a', bv=0.006, gl=0.15, sd=0.35, ol=0.5)
    sh(cv, ell(mx, 0.83, 0.12, 0.024), '#aaa49a', bv=0.004, gl=0.1, sd=0, ol=0.45)
    sh(cv, rect(mx + 0.06, 0.70, mx + 0.075, 0.83), '#7a5232', bv=0.003, gl=0.2, sd=0.3, ol=0.45)
    sh(cv, rect(mx - 0.06, 0.758, mx + 0.075, 0.770), '#8a5a30', bv=0.003, gl=0.2, sd=0.3, ol=0.45)
    sh(cv, ell(mx - 0.01 + 0.012, 0.765, 0.068, 0.068), '#6c6862', bv=0.006, gl=0.1, sd=0.35, ol=0.5)
    st = ell(mx - 0.01, 0.765, 0.068)
    sh(cv, st, '#a8a49c', bv=0.012, gl=0.2, sd=0, ol=0.5)
    tex(cv, st, 0.25, 90)
    det(cv, rect(mx - 0.022, 0.753, mx + 0.002, 0.777), '#8a5a30', bv=0.003)
    for k in range(5):
        x = mx - 0.10 + 0.03 * k
        sh(cv, line([(x, 0.835), (x + 0.05, 0.818)], 0.005), '#9ab84a', bv=0, sd=0.1, ol=0.35)
    hand, (hx, hy), hr = folk(cv, 0.68, 0.875, 0.12, d=1, top='#e8dcc4', skin='#9a6a44', arm=(150, 140), arm2=10, stride=0.25, lean=0.15)
    bun = union(*[line([(hx - 0.06, hy + 0.01 + 0.004 * k), (hx + 0.07, hy - 0.01 + 0.004 * k)], 0.006) for k in range(4)])
    sh(cv, bun, '#a8c058', bv=0, sd=0.2, ol=0.45)
    hand, _, _ = folk(cv, 0.97, 0.885, 0.12, d=-1, top='#c8b48a', skin='#9a6a44', arm=(60, 70), arm2=(40, 80), stride=0.2, lean=0.7)
    if hand is not None:
        sh(cv, line([(hand[0] + 0.005, hand[1] - 0.005), (hand[0] - 0.06, hand[1] - 0.01)], 0.006), '#a8c058', bv=0, sd=0.2, ol=0.4)
    # racks of white sugar cones drying in the yard
    for (rx0, rx1, ry) in ((1.02, 1.24, 0.80), (1.02, 1.24, 0.88)):
        sh(cv, rect(rx0, ry, rx1, ry + 0.012), '#8a5a30', bv=0.003, gl=0.2, sd=0.3, ol=0.45)
        for x in np.arange(rx0 + 0.015, rx1 - 0.005, 0.03):
            sh(cv, union(poly([(x, ry - 0.06), (x - 0.012, ry), (x + 0.012, ry)]), ell(x, ry, 0.012, 0.003)), '#fbfbf6', bv=0.005, gl=0.4, sd=0.25, ol=0.45)
    sh(cv, lines([((1.025, 0.80), (1.025, 0.93)), ((1.235, 0.80), (1.235, 0.93))], 0.006), '#7a4a28', bv=0, sd=0.3, ol=0.45)
    # the Hospitaller knight at the gate
    kx, kb, ks = 0.30, 0.83, 0.17
    hand, (hx, hy), hr = folk(cv, kx, kb, ks, d=1, top='#1c1c22', robe='#1c1c22', bottom='#2a2a30', skin='#c8946a', hair='#4a3020',
                              arm=(15, 10), arm2=(20, 40), stride=0.08)
    cross = lines([((kx, kb - ks * 0.70), (kx, kb - ks * 0.48)), ((kx - ks * 0.07, kb - ks * 0.62), (kx + ks * 0.07, kb - ks * 0.62))], ks * 0.035)
    det(cv, cross, '#f6f6f2', bv=0.002, gl=0.3)
    sh(cv, union(line([(kx - ks * 0.12, kb - ks * 0.42), (kx - ks * 0.20, kb - ks * 0.10)], ks * 0.025), line([(kx - ks * 0.14, kb - ks * 0.38), (kx - ks * 0.08, kb - ks * 0.40)], ks * 0.03)),
       '#b8c0c8', bv=0.002, gl=0.7, sd=0.2, ol=0.5)
    # sugarcane in front, a cutter at work
    for i, x in enumerate(np.arange(XMIN - 0.02, 0.10, 0.035)):
        _cane(cv, x + 0.01 * rng.random(), 1.02, 0.30 + 0.14 * rng.random(), (rng.random() - 0.5) * 0.12, seed=i, s=1.2)
    hand, _, _ = folk(cv, 0.13, 0.97, 0.20, d=1, top='#e6d8bc', skin='#9a6a44', arm=(120, 100), arm2=(40, 60), stride=0.2, lean=0.35, hat=('brim', '#c8b070'))
    if hand is not None:
        sh(cv, line([hand, (hand[0] + 0.05, hand[1] - 0.03)], 0.006), '#c8d0d8', bv=0, sd=0.2, ol=0.45)
    for i, x in enumerate((0.19, 0.215)):
        _cane(cv, x, 1.02, 0.12 + 0.04 * rng.random(), 0.12, seed=i + 20, s=1.2)


# ---------------------------------------------------------------- Cafe Procope
def _sign(cv, x0, y0, x1, y1, red='#b02428', gold='#e8b84a'):
    """A red-and-gold shop sign with no lettering: gilt border and a gilt coffee-pot emblem."""
    bm = rrect(x0, y0, x1, y1, (y1 - y0) * 0.12)
    sh(cv, bm, gold, bv=mw(0.012, 0.005), gl=0.7, sd=0.4)
    inner = rrect(x0 + (y1 - y0) * 0.1, y0 + (y1 - y0) * 0.1, x1 - (y1 - y0) * 0.1, y1 - (y1 - y0) * 0.1, (y1 - y0) * 0.08)
    sh(cv, inner, red, bv=mw(0.012, 0.005), gl=0.3, sd=0, ol=0.4, depth=-0.6)
    cx, cy, s = (x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0)
    pot = union(ell(cx, cy + s * 0.08, s * 0.16, s * 0.17), poly([(cx - s * 0.12, cy + s * 0.04), (cx + s * 0.12, cy + s * 0.04), (cx + s * 0.06, cy - s * 0.2), (cx - s * 0.06, cy - s * 0.2)]),
                ell(cx, cy - s * 0.25, s * 0.035), blade(bez((cx + s * 0.12, cy + s * 0.1), (cx + s * 0.28, cy + s * 0.05), (cx + s * 0.27, cy - s * 0.17), 10), s * 0.06, s * 0.03),
                arc(cx - s * 0.17, cy - s * 0.02, s * 0.07, s * 0.12, 100, 260, s * 0.035))
    det(cv, pot, gold, bv=mw(0.008, 0.004), gl=0.7, ol=0.3)
    for sx in (-1, 1):
        det(cv, star(cx + sx * (x1 - x0) * 0.33, cy, s * 0.1, 4, 0.4), gold, bv=0.003, gl=0.6, ol=0.3)
    return bm


def hz_cafe_procope():
    cv = Canvas(70303)
    if ICON:
        cv.fill(vgrad('#3a2214', '#1e120a', 0.0, 0.80))
        win = rect(0.16, 0.12, 0.84, 0.66)
        cv.over(vgrad('#ffcf70', '#c8701c', 0.12, 0.66), win)
        cv.add('#fff0c0', spot(0.46, 0.30, 0.3) * win * 0.6)
        for x in (0.3, 0.56):
            cv.glow(ell(x, 0.24, 0.02), '#fff4c8', 0.03, 0.8)
        cv.over('#7a3018', win * band(0.44, 0.66) * 0.55)
        fr = union(sub(rect(0.13, 0.09, 0.87, 0.69), win), rect(0.495, 0.12, 0.505 + 0.01, 0.66), rect(0.16, 0.38, 0.84, 0.395))
        sh(cv, fr, '#2a3a2a', bv=0.01, gl=0.3, sd=0.35)
        cv.over(vgrad('#8a7a6a', '#4a3e34', 0.80, 1.0), band(0.80, 1.01))
        cv.mul(np.clip((np.sin(XN * 70) * np.sin(YN * 50 + 1) - 0.7) * 3, 0, 1) * band(0.80, 1), 0.25)
        sh(cv, lines([((0.92, 0.09), (0.60, 0.09)), ((0.92, 0.17), (0.80, 0.09))], 0.014), '#1a1a1e', bv=0.004, gl=0.4, sd=0.35)
        sh(cv, lines([((0.64, 0.09), (0.64, 0.135)), ((0.86, 0.09), (0.86, 0.135))], 0.008), '#1a1a1e', bv=0, sd=0.2, ol=0.4)
        _sign(cv, 0.54, 0.13, 0.91, 0.36)
        # the table
        sh(cv, union(rect(0.485, 0.68, 0.515, 0.885), ell(0.5, 0.885, 0.12, 0.025)), '#1e1e22', bv=0.008, gl=0.5, sd=0.4)
        sh(cv, union(ell(0.5, 0.665, 0.33, 0.07), rect(0.17, 0.665, 0.83, 0.69), ell(0.5, 0.69, 0.33, 0.07)), '#ece8e0', bv=0.012, gl=0.5, sd=0.4)
        det(cv, ell(0.5, 0.665, 0.33, 0.07), '#f8f6f2', bv=0.01, gl=0.6)
        # book
        lp = poly([(0.20, 0.645), (0.37, 0.625), (0.385, 0.675), (0.215, 0.70)])
        rpg = poly([(0.37, 0.625), (0.51, 0.645), (0.505, 0.70), (0.385, 0.675)])
        sh(cv, union(lp, rpg), '#f4ead0', bv=0.008, gl=0.3, sd=0.3, ol=0.55)
        det(cv, rpg, '#e6dab8', bv=0.004)
        cv.mul(lines([((0.23 + 0.0, 0.655 + 0.012 * i - 0.0), (0.355, 0.638 + 0.012 * i)) for i in range(3)] +
                     [((0.395, 0.643 + 0.012 * i), (0.49, 0.655 + 0.012 * i)) for i in range(3)], 0.004), 0.3)
        # inkwell and quill
        sh(cv, union(rrect(0.235, 0.575, 0.295, 0.635, 0.01), rect(0.252, 0.56, 0.278, 0.58)), '#1c1c24', bv=0.01, gl=0.6, sd=0.35)
        qp = bez((0.268, 0.585), (0.22, 0.45), (0.13, 0.34), 14)
        vane = blade(qp[3:], 0.008, 0.055)
        sh(cv, union(line(qp, 0.008), vane), '#f6f2ea', bv=0.008, gl=0.4, sd=0.3, ol=0.5)
        cv.mul(lines([(qp[i], (qp[i][0] - 0.02, qp[i][1] + 0.01)) for i in range(5, 14, 2)], 0.003) * vane, 0.25)
        # cup and saucer
        cx = 0.665
        sh(cv, ell(cx, 0.645, 0.085, 0.022), '#ffffff', bv=0.008, gl=0.5, sd=0.3)
        cup = union(poly([(cx - 0.055, 0.565), (cx + 0.055, 0.565), (cx + 0.04, 0.635), (cx - 0.04, 0.635)]), ell(cx, 0.635, 0.04, 0.012))
        sh(cv, ring(cx + 0.065, 0.59, 0.02, 0.022, 0.01), '#ffffff', bv=0.004, gl=0.4, sd=0.2)
        sh(cv, cup, '#ffffff', bv=0.02, gl=0.5, sd=0.3)
        det(cv, hardband(cup, 0.575, 0.005), '#d8a830', bv=0)
        sh(cv, ell(cx, 0.565, 0.055, 0.014), '#3a1e10', bv=0.004, depth=-1, gl=0.2, sd=0, ol=0.4)
        steam(cv, cx, 0.55, 0.13, n=2, w=0.012, a=0.55, amp=0.015)
    else:
        _procope_splash(cv)
    return fin(cv, 'gold', 'gold')


def _candle(cv, x, y, h=0.03, w=0.006, glow=0.6):
    sh(cv, rect(x - w / 2, y - h, x + w / 2, y), '#f6f0e0', bv=0.002, gl=0.3, sd=0, ol=0.3)
    cv.glow(ell(x, y - h - 0.008, 0.012), '#ffcf70', 0.05, glow)
    cv.add('#fff4c8', lens(x, y - h - 0.008, 0.016, 0.007, 90))


def _chandelier(cv, x, y, rx, top=0.04):
    sh(cv, line([(x, top), (x, y - 0.03)], 0.003), '#8a6a2a', bv=0, sd=0.1, ol=0.3)
    cv.glow(ell(x, y - 0.02, rx * 1.2, 0.06), '#ffb850', 0.10, 0.5)
    body = union(ring(x, y, rx, rx * 0.25, 0.006), ell(x, y + 0.005, 0.012, 0.02), ell(x, y - 0.025, 0.008, 0.015),
                 lines([((x, y - 0.03), (x - rx * 0.7, y - 0.004)), ((x, y - 0.03), (x + rx * 0.7, y - 0.004))], 0.003))
    sh(cv, body, '#e0b450', bv=0.003, gl=0.7, sd=0.15, ol=0.45)
    for k in range(7):
        a = math.pi * k / 6.0
        cx_, cy_ = x + rx * math.cos(a), y + rx * 0.25 * math.sin(a) - 0.002
        _candle(cv, cx_, cy_, 0.02, 0.005, 0.35)
    for k in range(6):
        a = math.pi * (k + 0.5) / 6.0
        cv.add('#ffffff', ell(x + rx * 0.8 * math.cos(a), y + 0.02 + rx * 0.2 * math.sin(a), 0.003, 0.008) * 0.6)


def _cafe_table(cv, x, ty, rx, floor, items=()):
    sh(cv, union(rect(x - 0.008, ty, x + 0.008, floor - 0.01), ell(x, floor - 0.008, rx * 0.4, 0.008)), '#2a1e16', bv=0.003, gl=0.4, sd=0.35, ol=0.5)
    top = union(ell(x, ty, rx, rx * 0.22), rect(x - rx, ty, x + rx, ty + 0.01), ell(x, ty + 0.01, rx, rx * 0.22))
    sh(cv, top, '#ece6dc', bv=0.006, gl=0.5, sd=0.4, ol=0.5)
    det(cv, ell(x, ty, rx, rx * 0.22), '#f6f2ec', bv=0.005, gl=0.6)
    for (ix, kind) in items:
        if kind == 'cup':
            sh(cv, ell(ix, ty + 0.002, 0.022, 0.006), '#ffffff', bv=0.002, gl=0.4, sd=0.2, ol=0.4)
            cm = union(poly([(ix - 0.013, ty - 0.022), (ix + 0.013, ty - 0.022), (ix + 0.01, ty), (ix - 0.01, ty)]))
            sh(cv, cm, '#ffffff', bv=0.004, gl=0.5, sd=0.2, ol=0.45)
            det(cv, ell(ix, ty - 0.022, 0.013, 0.004), '#3a1e10', bv=0.001)
        elif kind == 'sorbet':
            sh(cv, union(poly([(ix - 0.012, ty - 0.03), (ix + 0.012, ty - 0.03), (ix + 0.003, ty - 0.012), (ix - 0.003, ty - 0.012)]), rect(ix - 0.002, ty - 0.012, ix + 0.002, ty),
                         ell(ix, ty, 0.01, 0.003)), '#e6f2fa', bv=0.003, gl=0.6, sd=0.2, ol=0.45)
            sh(cv, ell(ix, ty - 0.034, 0.013, 0.01), '#f6c8d8', bv=0.004, gl=0.4, sd=0, ol=0.4)
        elif kind == 'paper':
            sh(cv, rot(rect(ix - 0.03, ty - 0.008, ix + 0.03, ty + 0.006), 8, ix, ty), '#f4ead0', bv=0.002, gl=0.2, sd=0.2, ol=0.45)
        elif kind == 'pot':
            pm = union(ell(ix, ty - 0.02, 0.016, 0.02), rect(ix - 0.008, ty - 0.05, ix + 0.008, ty - 0.03), line([(ix + 0.014, ty - 0.02), (ix + 0.03, ty - 0.045)], 0.005))
            sh(cv, pm, '#c8743c', bv=0.004, gl=0.7, sd=0.25, ol=0.45)


def _seated(cv, x, ty, floor, s, d=1, coat='#3a4a6a', wig='#ece8e0', skin='#d8a882', arm=(60, 90), arm2=(40, 80), lean=0.15, hat=None, vest=None):
    """A man in a coat and powdered wig seated at a table whose top is at ty: draws the legs and chair under the
    table first, then the clipped upper body. Returns (hand, head)."""
    seat = floor - 0.26 * s
    legc = darken(coat, 0.45)
    sh(cv, lines([((x, seat), (x + d * 0.14 * s, seat + 0.01 * s), (x + d * 0.16 * s, floor - 0.01))], 0.07 * s), legc, bv=0.002, gl=0.2, sd=0.25, ol=0.5)
    sh(cv, union(rect(x - d * 0.10 * s - 0.004, seat - 0.25 * s, x - d * 0.10 * s + 0.004, floor), rect(x - 0.12 * s, seat, x + 0.10 * s, seat + 0.012),
                 rect(x + d * 0.08 * s - 0.003, seat, x + d * 0.08 * s + 0.003, floor)), '#4a2a18', bv=0.002, gl=0.3, sd=0.2, ol=0.45)
    hand, head, hr = folk(cv, x, floor + 0.17 * s, s, d=d, top=coat, bottom=legc, skin=skin, wig=wig, arm=arm, arm2=arm2, lean=lean,
                          stride=0.0, clip=ty + 0.006, sh_=0.2, hat=hat, rimc='#ffcf80')
    if vest:
        det(cv, poly([(x + d * 0.02 * s - 0.03 * s, floor + 0.17 * s - 0.74 * s), (x + d * 0.02 * s + 0.03 * s, floor + 0.17 * s - 0.74 * s),
                      (x + d * 0.04 * s, ty + 0.005), (x + d * 0.0, ty + 0.005)]) * (YN < ty + 0.006), vest, bv=0.002)
    return hand, head


def _procope_splash(cv):
    rng = cv.rng
    floor = 0.985
    cv.fill(vgrad('#a02a24', '#5c1612', 0.0, 0.68))
    pat = ((np.abs(((XN * 18) % 1) - 0.5) + np.abs(((YN * 12) % 1) - 0.5)) < 0.18).astype(np.float32)
    cv.add('#e0a050', blur(pat, 0.002) * band(0.05, 0.60) * 0.10)
    sh(cv, band(0, 0.045), '#3a1a10', bv=0.004, gl=0.2, sd=0.4, ol=0.5)
    det(cv, band(0.045, 0.052), '#d8a840', bv=0.002, gl=0.7)
    wain = band(0.58, 0.70)
    sh(cv, wain, '#4a2a18', bv=0.004, gl=0.3, sd=0.3, ol=0.5)
    for x in np.arange(XMIN + 0.02, XMAX, 0.13):
        det(cv, rect(x, 0.598, x + 0.10, 0.683), '#5a3420', bv=0.004, depth=-1)
    det(cv, band(0.578, 0.586), '#d8a840', bv=0.002, gl=0.7)
    # mirrors in gilt frames
    for (x0, x1) in ((-0.21, 0.13), (0.31, 0.67)):
        fm = rect(x0, 0.10, x1, 0.53)
        sh(cv, fm, '#d8a840', bv=0.008, gl=0.8, sd=0.45, ol=0.5)
        mm = rect(x0 + 0.018, 0.118, x1 - 0.018, 0.512)
        cv.over(vgrad('#c89a60', '#5a2e1a', 0.12, 0.51), mm)
        cv.over('#8a2a20', mm * band(0.30, 0.52) * 0.35)
        for k in range(4):
            gx = x0 + 0.05 + (x1 - x0 - 0.1) * k / 3.0
            cv.add('#fff0c0', mm * spot(gx, 0.24 + 0.03 * (k % 2), 0.05) * 0.8)
        cv.add('#ffffff', mm * poly([(x0 + 0.03, 0.12), (x0 + 0.08, 0.12), (x0 + 0.03, 0.30)], soft=4) * 0.18)
        sh(cv, union(ell((x0 + x1) / 2, 0.095, 0.05, 0.025), star((x0 + x1) / 2, 0.09, 0.02, 6, 0.5)), '#e0b450', bv=0.004, gl=0.8, sd=0.2, ol=0.45)
    for x in (0.22, 0.79):
        sh(cv, union(rect(x - 0.004, 0.30, x + 0.004, 0.36), arc(x, 0.30, 0.03, 0.02, 0, 180, 0.005)), '#d8a840', bv=0.002, gl=0.7, sd=0.2, ol=0.4)
        for dx in (-0.03, 0.03):
            _candle(cv, x + dx, 0.30, 0.03, 0.007, 0.7)
    # the window, and across the street the theatre
    win = rect(0.90, 0.10, 1.22, 0.62)
    cv.over(vgrad('#141c3a', '#2a2a48', 0.10, 0.62), win)
    fac = rect(0.90, 0.20, 1.30, 0.62)
    cv.over(vgrad('#c8b898', '#8a7a62', 0.2, 0.62), fac * win)
    cv.over('#e0d0b0', rect(0.90, 0.20, 1.30, 0.235) * win)
    pil = union(*[rect(x, 0.235, x + 0.016, 0.62) for x in np.arange(0.93, 1.25, 0.075)])
    cv.over('#a8987a', pil * win)
    for x in np.arange(0.955, 1.22, 0.075):
        dm = union(rect(x, 0.45, x + 0.04, 0.62), ell(x + 0.02, 0.45, 0.02, 0.02))
        cv.over('#ffb850', dm * win)
        cv.over('#ffe0a0', rect(x + 0.005, 0.29, x + 0.035, 0.37) * win)
    cv.over('#e8dcc0', poly([(0.95, 0.20), (1.16, 0.20), (1.055, 0.15)]) * win)
    cv.add('#ffcf80', spot(1.06, 0.60, 0.2) * win * 0.4)
    bars = union(sub(rect(0.88, 0.085, 1.24, 0.635), win), *[rect(x, 0.10, x + 0.008, 0.62) for x in (0.98, 1.06, 1.14)],
                 *[rect(0.90, y, 1.22, y + 0.008) for y in (0.23, 0.36, 0.49)])
    sh(cv, bars, '#3a2416', bv=0.004, gl=0.3, sd=0.4, ol=0.5)
    for (x0, x1, dx) in ((0.86, 0.94, 1), (1.18, 1.26, -1)):
        dr = union(poly([(x0, 0.08), (x1, 0.08), (x1 if dx == -1 else x0 + 0.05, 0.66), (x0 if dx == 1 else x1 - 0.05, 0.66)]))
        sh(cv, dr, '#8a1a1a', bv=0.01, gl=0.3, sd=0.4, ol=0.5)
        cv.mul(lines([((x0 + 0.02 * k, 0.09), (x0 + 0.02 * k + dx * 0.01, 0.65)) for k in range(1, 4)], 0.003) * dr, 0.3)
    _chandelier(cv, 0.06, 0.22, 0.075)
    _chandelier(cv, 0.68, 0.20, 0.085)
    # the floor
    fl = band(0.70, 1.01)
    cv.over(vgrad('#5a3420', '#22120a', 0.70, 1.0), fl)
    cv.mul(lines([((x, 0.70), (0.5 + (x - 0.5) * 3.0, 1.0)) for x in np.arange(XMIN - 0.3, XMAX + 0.3, 0.06)], 0.002) * fl, 0.4)
    cv.add('#ffb860', spot(0.5, 0.80, 0.6) * fl * 0.2)
    # back tables: two men arguing on the left, a reader and a drinker on the right
    _cafe_table(cv, 0.03, 0.735, 0.085, 0.86)
    _seated(cv, -0.09, 0.735, 0.86, 0.31, d=1, coat='#2f4a7a', arm=(80, 70), arm2=(40, 80), skin='#d8a882')
    _seated(cv, 0.15, 0.735, 0.86, 0.31, d=-1, coat='#6a4a2a', wig='#d8d4cc', arm=(110, 130), arm2=(50, 70), lean=0.3)
    _cafe_table(cv, 0.03, 0.735, 0.085, 0.86, items=((0.0, 'cup'), (0.06, 'sorbet')))
    _cafe_table(cv, 0.80, 0.735, 0.085, 0.86)
    hand, _ = _seated(cv, 0.69, 0.735, 0.86, 0.31, d=1, coat='#4a5a3a', wig='#ece8e0', arm=(70, 140), arm2=(50, 70))
    if hand is not None:
        sh(cv, poly([(hand[0] - 0.008, hand[1] - 0.02), (hand[0] + 0.012, hand[1] - 0.02), (hand[0] + 0.009, hand[1]), (hand[0] - 0.006, hand[1])]), '#ffffff', bv=0.002, sd=0, ol=0.4)
    hand, _ = _seated(cv, 0.91, 0.735, 0.86, 0.31, d=-1, coat='#5a2a4a', wig='#e0dcd4', arm=(80, 60), arm2=(80, 60))
    if hand is not None:
        sh(cv, rot(rect(hand[0] - 0.05, hand[1] - 0.045, hand[0] + 0.005, hand[1] + 0.02), -6, hand[0], hand[1]), '#f2e8cc', bv=0.003, gl=0.2, sd=0.3, ol=0.5)
        cv.mul(lines([((hand[0] - 0.045, hand[1] - 0.035 + 0.01 * k), (hand[0] - 0.005, hand[1] - 0.035 + 0.01 * k)) for k in range(6)], 0.0015), 0.3)
    _cafe_table(cv, 0.80, 0.735, 0.085, 0.86, items=((0.77, 'cup'), (0.84, 'pot')))
    # front: the writer at his manuscript
    tx, ty = 0.60, 0.80
    hand, head = _seated(cv, 0.67, ty, floor, 0.46, d=-1, coat='#7a2a2a', wig='#f2f0ea', arm=(60, 110), arm2=(50, 100), lean=0.45, vest='#d8b860')
    _cafe_table(cv, tx, ty, 0.13, floor, items=((0.52, 'cup'), (0.68, 'sorbet')))
    sh(cv, rot(rect(0.55, ty - 0.012, 0.63, ty + 0.012), -5, 0.59, ty), '#f6eed8', bv=0.002, gl=0.2, sd=0.25, ol=0.45)
    cv.mul(lines([((0.56, ty - 0.006 + 0.006 * k), (0.62, ty - 0.009 + 0.006 * k)) for k in range(4)], 0.0015), 0.35)
    if hand is not None:
        hx_, hy_ = 0.605, ty - 0.008
        sh(cv, ell(hx_, hy_, 0.012), '#d8a882', bv=0.003, gl=0.2, sd=0.2, ol=0.4)
        qp = bez((hx_ - 0.004, hy_ + 0.004), (hx_ - 0.02, hy_ - 0.05), (hx_ - 0.05, hy_ - 0.10), 12)
        sh(cv, union(line(qp, 0.003), blade(qp[3:], 0.003, 0.018)), '#f6f2ea', bv=0.003, gl=0.4, sd=0.2, ol=0.45)
    # the orator waving his manuscript
    ox = 0.30
    hand, (hx, hy), hr = folk(cv, ox, floor, 0.50, d=1, top='#2f5a3a', bottom='#2a2a2a', skin='#e0b08a', wig='#f2f0ea', arm=(170, 160), arm2=(20, 50),
                              stride=0.18, lean=0.1, rimc='#ffcf80')
    det(cv, poly([(ox - 0.012, floor - 0.50 * 0.74), (ox + 0.025, floor - 0.50 * 0.74), (ox + 0.02, floor - 0.50 * 0.48), (ox - 0.008, floor - 0.50 * 0.48)]), '#c83a2a', bv=0.003)
    det(cv, poly([(ox + 0.0, floor - 0.50 * 0.76), (ox + 0.03, floor - 0.50 * 0.76), (ox + 0.015, floor - 0.50 * 0.70)]), '#ffffff', bv=0.002)
    if hand is not None:
        pg = rot(rect(hand[0] - 0.035, hand[1] - 0.06, hand[0] + 0.02, hand[1] + 0.012), -18, hand[0], hand[1])
        sh(cv, pg, '#f8f0da', bv=0.004, gl=0.3, sd=0.3, ol=0.5)
        cv.mul(rot(lines([((hand[0] - 0.03, hand[1] - 0.05 + 0.009 * k), (hand[0] + 0.012, hand[1] - 0.05 + 0.009 * k)) for k in range(6)], 0.002), -18, hand[0], hand[1]) * pg, 0.3)
        pg2 = rot(rect(hand[0] - 0.03, hand[1] - 0.045, hand[0] + 0.022, hand[1] + 0.018), 10, hand[0], hand[1])
        sh(cv, pg2 * (1 - pg), '#efe4c8', bv=0.003, gl=0.2, sd=0.0, ol=0.4)
    # the waiter in a long robe and tall cap, coffee pot in hand
    wx = 1.02
    hand, (hx, hy), hr = folk(cv, wx, floor, 0.47, d=-1, top='#8a2a2a', robe='#2a3a6a', bottom='#1a2448', skin='#c8946a', hair='#1a120c',
                              arm=(80, 60), arm2=(20, 30), stride=0.2, hat=('kalpak', '#2a1a14'), rimc='#ffcf80')
    det(cv, rect(wx - 0.47 * 0.15, floor - 0.47 * 0.47, wx + 0.47 * 0.15, floor - 0.47 * 0.43), '#d8a840', bv=0.003, gl=0.6)
    sh(cv, union(line([(hx - 0.004, hy + hr * 0.6), (hx + 0.003, hy + hr * 1.6)], 0.01)), '#1a120c', bv=0, sd=0, ol=0.3)
    if hand is not None:
        px_, py_ = hand[0] - 0.03, hand[1] + 0.005
        pot = union(ell(px_, py_ + 0.03, 0.032, 0.035), poly([(px_ - 0.024, py_ + 0.02), (px_ + 0.024, py_ + 0.02), (px_ + 0.014, py_ - 0.03), (px_ - 0.014, py_ - 0.03)]),
                    ell(px_, py_ - 0.035, 0.016, 0.01), blade(bez((px_ - 0.025, py_ + 0.035), (px_ - 0.07, py_ + 0.03), (px_ - 0.065, py_ - 0.03), 10), 0.012, 0.006),
                    arc(px_ + 0.03, py_ + 0.0, 0.015, 0.03, -80, 80, 0.006))
        sh(cv, pot, '#c8743c', bv=0.008, gl=0.75, sd=0.3, ol=0.5)
        steam(cv, px_ - 0.065, py_ - 0.04, 0.08, n=2, w=0.005, a=0.4, amp=0.01)
    cv.add('#ffb860', band(0, 1.01) * 0.04)


# ---------------------------------------------------------------- Rungis
def hz_rungis_market():
    cv = Canvas(70304)
    if ICON:
        cv.fill(vgrad('#8a949c', '#6a747c', 0.0, 1.0))
        tex(cv, band(0, 1), 0.08, 30)
        cv.over(vgrad('#5f9a3a', '#3f7a2a', 0.0, 0.22), band(0.0, 0.245))
        for i, x in enumerate(np.arange(0.06, 0.98, 0.075)):
            sh(cv, ell(x, 0.20 + 0.012 * (i % 2), 0.045, 0.035), '#3f8a3a' if i % 2 else '#4f9a3a', bv=0.02, gl=0.3, sd=0.3, ol=0.4)
        cv.over(vgrad('#6aaa44', '#4f8a34', 0.88, 1.0), band(0.885, 1.01))
        # the hall: one long low barrel roof seen from above, its curved end towards the right
        roof = union(rect(0.09, 0.27, 0.80, 0.56), ell(0.80, 0.415, 0.12, 0.145))
        roof = inter(roof, rect(0.0, 0.27, 0.93, 0.56))
        cyl = np.clip(1.0 - 0.55 * ((YN - 0.355) / 0.2) ** 2, 0.25, 1.1)
        rc = full3('#d6dce2') * cyl[..., None]
        sh(cv, roof, np.clip(rc, 0, 1), bv=0.02, gl=0.4, sd=0.5)
        cv.mul(lines([((x, 0.275), (x, 0.555)) for x in np.arange(0.12, 0.80, 0.05)], 0.006) * roof, 0.16)
        det(cv, union(rect(0.10, 0.335, 0.80, 0.352), rect(0.10, 0.39, 0.80, 0.402)), '#d6f0fc', bv=0.004, gl=0.6)
        wall = rect(0.09, 0.555, 0.90, 0.615)
        sh(cv, wall, '#4a545e', bv=0.008, gl=0.2, sd=0.3)
        tx = (0.17, 0.33, 0.49, 0.65, 0.81)
        cols = ['#2f8a4a', '#2f6db5', '#3f9a3a', '#c83a2a', '#2f8a4a']
        for i, x in enumerate(tx):
            det(cv, rect(x - 0.05, 0.565, x + 0.05, 0.615), '#ffe9a8', bv=0.003)
            sh(cv, rect(x - 0.052, 0.59, x + 0.052, 0.745), vgrad('#ffffff', '#c8d0d8', 0.59, 0.745), bv=0.014, gl=0.4, sd=0.5)
            sh(cv, rrect(x - 0.047, 0.74, x + 0.047, 0.815, 0.014), cols[i], bv=0.014, gl=0.5, sd=0.45)
            det(cv, rect(x - 0.036, 0.755, x + 0.036, 0.78), '#2a3a48', bv=0.003, gl=0.6)
        rng = np.random.default_rng(9)
        for x in (0.25, 0.41, 0.57, 0.73):
            pal = rect(x - 0.022, 0.66, x + 0.022, 0.71)
            sh(cv, pal, '#8a6a44', bv=0.004, gl=0.2, sd=0.35, ol=0.5)
            for k in range(4):
                c = ('#5cc040', '#e84a2a', '#f0a020', '#5cc040')[(k + int(x * 10)) % 4]
                det(cv, ell(x - 0.011 + 0.022 * (k % 2), 0.672 + 0.02 * (k // 2), 0.011), c, bv=0.006, gl=0.6, ol=0.3)
    else:
        _rungis_splash(cv)
    return fin(cv, 'gold', 'gold')


def _lightcone(cv, x, y, w, y1, col='#ffb860', a=0.25):
    cm = poly([(x - 0.01, y), (x + 0.01, y), (x + w, y1), (x - w, y1)], soft=8)
    cv.add(col, cm * (1 - 0.6 * np.clip((YN - y) / max(1e-3, y1 - y), 0, 1)) * a)
    cv.glow(ell(x, y, 0.012, 0.008), col, 0.06, 1.0)
    cv.add('#fff6e0', ell(x, y, 0.012, 0.007))
    cv.add(col, ell(x, y1, w * 1.1, 0.03, soft=20) * a * 1.2)


def _crates_pallet(cv, x0, base, n, rng, kinds=('#e84a2a', '#5cc040', '#f0a020'), cw=0.05, ch=0.03, rows=2):
    """A pallet stacked with open crates of produce (tomatoes, lettuces, oranges)."""
    sh(cv, rect(x0 - 0.004, base - 0.012, x0 + n * cw + 0.004, base), '#8a6a44', bv=0.002, gl=0.2, sd=0.35, ol=0.45)
    for r in range(rows):
        for i in range(n):
            x = x0 + i * cw
            yb = base - 0.012 - r * ch
            col = kinds[(i + r + int(rng.integers(0, 3))) % len(kinds)]
            es = [(x + cw * (0.2 + 0.2 * k), yb - ch * 0.95 + 0.002 * (k % 2), cw * 0.13, cw * 0.11) for k in range(4)]
            sh(cv, ells(es), col, bv=0.004, gl=0.6, sd=0.1, ol=0.4)
            cm = rect(x + 0.002, yb - ch * 0.85, x + cw - 0.002, yb)
            sh(cv, cm, '#d8c8a8' if r % 2 == 0 else '#c8b490', bv=0.002, gl=0.2, sd=0.2, ol=0.45)


def _forklift(cv, x, base, s, d=-1, col='#f0a020', load=True, rng=None):
    """A small forklift seen from the side, forks forward (direction d), a driver under the cage."""
    w = s
    body = rrect(x - w * 0.35, base - w * 0.45, x + w * 0.30, base - w * 0.12, w * 0.05)
    cnt = rrect(min(x - d * w * 0.38, x - d * w * 0.18), base - w * 0.55, max(x - d * w * 0.38, x - d * w * 0.18), base - w * 0.12, w * 0.04)
    mast = rect(x + d * w * 0.34 - w * 0.03, base - w * 1.05, x + d * w * 0.34 + w * 0.03, base - w * 0.05)
    cage = lines([((x - d * w * 0.15, base - w * 0.45), (x - d * w * 0.15, base - w * 0.95), (x + d * w * 0.25, base - w * 0.95), (x + d * w * 0.28, base - w * 0.45))], w * 0.03)
    sh(cv, mast, '#3a3e44', bv=0.002, gl=0.4, sd=0.3, ol=0.5)
    folk(cv, x + d * w * 0.02, base - w * 0.30, w * 0.7, d=d, top='#3a5a8a', skin='#c8946a', arm=(80, 30), arm2=None, stride=0.0, clip=base - w * 0.42, sh_=0)
    sh(cv, union(body, cnt), col, bv=0.006, gl=0.5, sd=0.35, ol=0.5)
    sh(cv, cage, '#2a2e34', bv=0, gl=0.4, sd=0.2, ol=0.4)
    for wx, r in ((x + d * w * 0.18, w * 0.12), (x - d * w * 0.22, w * 0.10)):
        sh(cv, ell(wx, base - r, r), '#1a1c20', bv=0.004, gl=0.3, sd=0.3, ol=0.5)
        det(cv, ell(wx, base - r, r * 0.4), '#9aa4ae', bv=0.002, gl=0.6)
    fy = base - w * 0.42
    sh(cv, rect(min(x + d * w * 0.34, x + d * w * 0.95), fy, max(x + d * w * 0.34, x + d * w * 0.95), fy + w * 0.04), '#3a3e44', bv=0.002, gl=0.4, sd=0.25, ol=0.45)
    if load:
        x0 = min(x + d * w * 0.38, x + d * w * 0.92)
        _crates_pallet(cv, x0, fy, 2, rng or np.random.default_rng(1), cw=w * 0.27, ch=w * 0.20, rows=2)
    cv.glow(ell(x + d * w * 0.30, base - w * 0.5, 0.004), '#fff2c0', 0.02, 0.8)


def _truck_front(cv, x, wall_b, s, cab='#2f6db5', lit=True):
    """A refrigerated truck backed into its bay, seen head-on: trailer front with the cooling unit, cab, headlights."""
    sh(cv, rect(x - s * 0.55, wall_b - s * 1.35, x + s * 0.55, wall_b - s * 0.45), vgrad('#f2f4f6', '#9aa4ae', wall_b - s * 1.35, wall_b - s * 0.45), bv=0.004, gl=0.4, sd=0.4, ol=0.5)
    sh(cv, rrect(x - s * 0.22, wall_b - s * 1.25, x + s * 0.22, wall_b - s * 0.95, s * 0.03), '#7a8692', bv=0.003, gl=0.5, sd=0.2, ol=0.45)
    cv.over('#3a444e', lines([((x - s * 0.18, wall_b - s * (1.20 - 0.07 * k)), (x + s * 0.18, wall_b - s * (1.20 - 0.07 * k))) for k in range(4)], 0.002) * 0.7)
    cb = rrect(x - s * 0.50, wall_b - s * 0.80, x + s * 0.50, wall_b + s * 0.10, s * 0.08)
    sh(cv, cb, cab, bv=0.006, gl=0.6, sd=0.4, ol=0.5)
    det(cv, rrect(x - s * 0.42, wall_b - s * 0.72, x + s * 0.42, wall_b - s * 0.40, s * 0.04), '#1a2438', bv=0.003, gl=0.8)
    cv.add('#6a8ac0', poly([(x - s * 0.4, wall_b - s * 0.70), (x - s * 0.1, wall_b - s * 0.70), (x - s * 0.3, wall_b - s * 0.42), (x - s * 0.4, wall_b - s * 0.42)]) * 0.25)
    det(cv, rect(x - s * 0.30, wall_b - s * 0.30, x + s * 0.30, wall_b - s * 0.12), darken(cab, 0.4), bv=0.002)
    for dx in (-0.38, 0.38):
        if lit:
            cv.glow(ell(x + s * dx, wall_b - s * 0.20, s * 0.06), '#fff6d8', s * 0.5, 0.9)
        det(cv, ell(x + s * dx, wall_b - s * 0.20, s * 0.06, s * 0.045), '#fffbe8', bv=0.002, gl=0.9)
    sh(cv, rect(x - s * 0.52, wall_b + s * 0.05, x + s * 0.52, wall_b + s * 0.14), '#9aa4ae', bv=0.002, gl=0.5, sd=0.3, ol=0.45)
    for dx in (-0.36, 0.36):
        sh(cv, rect(x + s * dx - s * 0.08, wall_b + s * 0.12, x + s * dx + s * 0.08, wall_b + s * 0.28), '#14161a', bv=0.002, gl=0.2, sd=0.3, ol=0.4)


def _rungis_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#03071a', '#1c2850', 0.0, 0.50))
    K.stars(cv, 40, region=lambda x, y: y < 0.25)
    cv.add('#ff9a40', np.clip(1 - np.abs(YN - 0.40) / 0.12, 0, 1) ** 2 * 0.25)
    # a plane climbing from the airport, lights blinking
    px, py, a = 1.02, 0.12, 14
    pl = rot(union(rrect(px - 0.07, py - 0.006, px + 0.07, py + 0.006, 0.006),
                   poly([(px - 0.01, py), (px + 0.025, py), (px - 0.02, py + 0.04), (px - 0.035, py + 0.04)]),
                   poly([(px - 0.01, py), (px + 0.025, py), (px - 0.005, py - 0.03), (px - 0.02, py - 0.03)]),
                   poly([(px + 0.05, py), (px + 0.07, py), (px + 0.075, py - 0.03), (px + 0.065, py - 0.03)])), a, px, py)
    sh(cv, pl, '#3a4258', bv=0.002, gl=0.4, sd=0, ol=0.4)
    for (lx, ly, c) in ((px - 0.03, py + 0.042, '#ff4a3a'), (px - 0.02, py - 0.032, '#4aff6a'), (px + 0.07, py - 0.005, '#ffffff'), (px - 0.07, py + 0.0, '#ffffff')):
        q = rp((lx, ly), (px, py), a)
        cv.glow(ell(q[0], q[1], 0.003), c, 0.012, 0.9)
        cv.add(c, ell(q[0], q[1], 0.003))
    # elevated motorway behind, streams of head- and tail-lights
    sh(cv, band(0.255, 0.272), '#1a1e2a', bv=0.002, gl=0.2, sd=0.2, ol=0.4)
    cv.add('#ffb050', band(0.255, 0.258) * 0.6)
    for k in range(70):
        x = XMIN + (XMAX - XMIN) * rng.random()
        c = '#fff4d8' if k % 2 else '#ff3a2a'
        y = 0.262 if k % 2 else 0.266
        cv.glow(ell(x, y, 0.002), c, 0.006, 0.8)
        cv.add(c, rect(x - 0.012, y - 0.001, x + 0.012, y + 0.001, soft=1.5) * 0.7)
    for x in np.arange(XMIN, XMAX, 0.11):
        cv.glow(ell(x, 0.235, 0.003), '#ffa040', 0.02, 0.7)
    # halls stretching away: a second row of roofs behind, then distant gable ends towards the right
    cv.over('#1e2434', poly([(XMIN - 0.1, 0.33), (0.80, 0.33), (1.30, 0.42), (1.30, 0.46), (XMIN - 0.1, 0.46)]))
    cv.add('#cfe8ff', lines([((XMIN, 0.318), (0.80, 0.318))], 0.004) * 0.35)
    cv.over('#2a3040', band(0.30, 0.33) * (XN < 0.80))
    cv.add('#e8f4ff', band(0.312, 0.318) * (XN < 0.80) * 0.45)
    for (gx, gb, gs) in ((1.24, 0.50, 0.06), (1.13, 0.505, 0.09), (0.98, 0.52, 0.13)):
        gm = union(rect(gx - gs, gb - gs * 0.55, gx + gs, gb), ell(gx, gb - gs * 0.55, gs, gs * 0.30) * (YN < gb - gs * 0.55))
        sh(cv, gm, '#4a5262', bv=0.003, gl=0.3, sd=0.3, ol=0.5)
        for k in range(3):
            bx = gx - gs * 0.6 + gs * 0.6 * k
            cv.add('#f2f8ff', rect(bx - gs * 0.18, gb - gs * 0.35, bx + gs * 0.18, gb) * 0.8)
        cv.add('#ffb860', spot(gx, gb, gs * 1.5) * 0.25)
    # the near hall: long low wall under its curved roof, loading bays alight
    hr = poly([(XMIN - 0.1, 0.355), (0.84, 0.355), (0.84, 0.335), (XMIN - 0.1, 0.335)])
    roofm = union(rect(XMIN - 0.1, 0.33, 0.84, 0.37), ell(0.84, 0.37, 0.05, 0.04) * (XN > 0.84))
    sh(cv, roofm, vgrad('#c8d0d8', '#6a747e', 0.33, 0.37), bv=0.004, gl=0.5, sd=0.3, ol=0.5)
    wall = rect(XMIN - 0.1, 0.37, 0.86, 0.62)
    sh(cv, wall, vgrad('#4a525e', '#2e343e', 0.37, 0.62), bv=0.004, gl=0.2, sd=0.3, ol=0.5)
    end = poly([(0.86, 0.37), (0.94, 0.395), (0.94, 0.585), (0.86, 0.62)])
    sh(cv, union(end, ell(0.90, 0.385, 0.045, 0.035) * (YN < 0.39)), '#3a424e', bv=0.003, gl=0.2, sd=0.3, ol=0.5)
    bays = np.arange(-0.16, 0.86, 0.14)
    trucks = {1: '#2f6db5', 3: '#c83a2a', 5: '#2f8a4a', 6: '#e8e8ec'}
    for i, bx in enumerate(bays):
        dm = rect(bx - 0.05, 0.47, bx + 0.05, 0.62)
        if i in trucks:
            cv.over('#0a0e14', dm)
        else:
            cv.over(vgrad('#f6fbff', '#c8dcec', 0.47, 0.62), dm)
            cv.add('#e8f4ff', blur(dm, 0.03) * 0.7)
            cv.add('#dceeff', poly([(bx - 0.05, 0.62), (bx + 0.05, 0.62), (bx + 0.14, 0.78), (bx - 0.14, 0.78)], soft=10) * 0.45)
        det(cv, rect(bx - 0.055, 0.465, bx + 0.055, 0.475), '#e0a020', bv=0.002)
    cv.add('#ffffff', lines([((XMIN, 0.40), (0.86, 0.40))], 0.003) * 0.25)
    for x in np.arange(XMIN + 0.02, 0.86, 0.035):
        cv.add('#cfe8ff', rect(x, 0.39, x + 0.02, 0.405) * 0.35)
    # the apron
    ap = band(0.62, 1.01)
    cv.over(vgrad('#2a2a30', '#0e0e12', 0.62, 1.0), ap)
    tex(cv, ap, 0.15, 60)
    cv.add('#e8e0c0', lines([((0.5 + (x - 0.5) * 0.4, 0.66), (0.5 + (x - 0.5) * 1.6, 1.0)) for x in np.arange(-0.6, 1.8, 0.3)], 0.003) * ap * 0.35)
    for x in (-0.06, 0.62, 1.16):
        cv.add('#ff9a40', ell(x, 0.80, 0.25, 0.10, soft=30) * 0.18)
    for i, bx in enumerate(bays):
        if i in trucks:
            _truck_front(cv, bx, 0.665, 0.10, cab=trucks[i])
    # floodlights on tall masts
    for x in (-0.04, 0.58, 1.18):
        sh(cv, rect(x - 0.005, 0.12, x + 0.005, 0.80), '#4a4e58', bv=0.002, gl=0.4, sd=0.3, ol=0.5)
        sh(cv, rect(x - 0.03, 0.115, x + 0.03, 0.13), '#3a3e48', bv=0.002, gl=0.4, sd=0.2, ol=0.5)
        for dx in (-0.02, 0.0, 0.02):
            _lightcone(cv, x + dx, 0.132, 0.12, 0.85, '#ffb860', 0.16)
        cv.glow(rect(x - 0.03, 0.125, x + 0.03, 0.135), '#ffd090', 0.05, 0.9)
    # produce under bright lamps, buyers in white coats
    cv.add('#fff6e0', ell(0.30, 0.88, 0.30, 0.08, soft=20) * 0.25)
    _crates_pallet(cv, 0.12, 0.93, 4, rng, cw=0.055, ch=0.035, rows=2)
    _crates_pallet(cv, 0.40, 0.95, 3, rng, kinds=('#5cc040', '#8ad050', '#e84a2a'), cw=0.055, ch=0.035, rows=1)
    hand, _, _ = folk(cv, 0.06, 0.95, 0.24, d=1, top='#f4f6f8', bottom='#2a3040', skin='#d8a882', hair='#3a2a1c', arm=(100, 80), arm2=(30, 60), stride=0.1, lean=0.2, rimc='#ffe0b0')
    if hand is not None:
        sh(cv, ell(hand[0] + 0.01, hand[1] - 0.012, 0.018, 0.015), '#7ad050', bv=0.006, gl=0.5, sd=0.2, ol=0.45)
    folk(cv, 0.36, 0.975, 0.25, d=-1, top='#f4f6f8', bottom='#2a3040', skin='#c8946a', hair='#1a120c', arm=(60, 90), arm2=(40, 70), stride=0.15, lean=0.65, rimc='#ffe0b0')
    hand, _, _ = folk(cv, 0.53, 0.985, 0.26, d=-1, top='#f4f6f8', bottom='#3a3a3a', skin='#e0b090', hair='#8a8a8a', arm=(70, 100), arm2=(30, 30), stride=0.1, lean=0.1, rimc='#ffe0b0')
    if hand is not None:
        sh(cv, rot(rect(hand[0] - 0.02, hand[1] - 0.03, hand[0] + 0.012, hand[1] + 0.01), 10, hand[0], hand[1]), '#e8e4d8', bv=0.002, gl=0.2, sd=0.2, ol=0.45)
    _forklift(cv, 0.86, 0.93, 0.16, d=-1, rng=rng)
    _forklift(cv, 0.30, 0.71, 0.08, d=1, rng=rng)
    if WIDE:
        _crates_pallet(cv, 1.04, 0.97, 3, rng, cw=0.055, ch=0.035, rows=3)


# ---------------------------------------------------------------- Les Halles
def _pavilion(cv, cx, base, s, glow=False, iron='#2f5a48', glass='#9cc4dc', brick='#b8705a', lantern=True):
    """A Baltard pavilion of Les Halles: glazed iron bays with arched heads, a skirt roof, a louvred clerestory,
    an arched upper roof and a lantern on top. s = width."""
    hw = s / 2
    h = s * 0.92
    b0 = base
    lo_t = b0 - h * 0.40
    # lower storey
    lower = rect(cx - hw * 0.86, lo_t, cx + hw * 0.86, b0)
    sh(cv, lower, iron, bv=mw(0.008, 0.004), gl=0.3, sd=0.4)
    nb = 4
    bw = hw * 1.72 / nb
    for i in range(nb):
        bx = cx - hw * 0.86 + bw * (i + 0.5)
        pane = union(rect(bx - bw * 0.38, lo_t + h * 0.08, bx + bw * 0.38, b0 - h * 0.05), ell(bx, lo_t + h * 0.08, bw * 0.38, bw * 0.3) * (YN < lo_t + h * 0.09))
        if glow:
            cv.over(vgrad('#ffe08a', '#e8902a', lo_t, b0), pane)
        else:
            cv.over(vgrad(lighten(glass, 0.3), darken(glass, 0.25), lo_t, b0), pane)
        mull = union(rect(bx - mw(0.004, 0.0015), lo_t, bx + mw(0.004, 0.0015), b0),
                     *[rect(bx - bw * 0.38, y, bx + bw * 0.38, y + mw(0.006, 0.002)) for y in np.arange(lo_t + h * 0.12, b0, h * 0.075)])
        cv.over(iron, mull * pane * 0.9)
        det(cv, rect(bx - bw * 0.38, b0 - h * 0.08, bx + bw * 0.38, b0), brick, bv=0.003)
    # skirt roof
    sk = poly([(cx - hw, lo_t + 0.002), (cx + hw, lo_t + 0.002), (cx + hw * 0.66, lo_t - h * 0.13), (cx - hw * 0.66, lo_t - h * 0.13)])
    sh(cv, sk, '#7a8a96' if not glow else '#5a6470', bv=mw(0.01, 0.004), gl=0.4, sd=0.4)
    cv.over(iron, lines([((cx + hw * t, lo_t), (cx + hw * 0.66 * t, lo_t - h * 0.13)) for t in np.linspace(-0.9, 0.9, 9)], mw(0.005, 0.0018)) * sk * 0.7)
    # clerestory with louvres
    c_t = lo_t - h * 0.25
    cl = rect(cx - hw * 0.62, c_t, cx + hw * 0.62, lo_t - h * 0.125)
    sh(cv, cl, iron, bv=mw(0.006, 0.003), gl=0.3, sd=0.3)
    lv = cl * (np.sin((YN - c_t) * 2 * math.pi / mw(0.022, 0.009)) > 0.0)
    cv.over('#ffd27a' if glow else lighten(glass, 0.15), lv * 0.75)
    cv.over(iron, cl * union(*[rect(cx + hw * t - mw(0.004, 0.0015), c_t, cx + hw * t + mw(0.004, 0.0015), lo_t) for t in np.linspace(-0.6, 0.6, 7)]))
    # arched upper roof
    ar = ell(cx, c_t + 0.002, hw * 0.70, h * 0.12) * (YN < c_t + 0.004)
    sh(cv, ar, vgrad(lighten(glass, 0.35), '#7a8a96', c_t - h * 0.12, c_t) if not glow else '#6a7480', bv=mw(0.016, 0.006), gl=0.5, sd=0.3)
    cv.over(iron, lines([((cx + hw * 0.7 * math.cos(a), c_t - h * 0.12 * math.sin(a)), (cx + hw * 0.7 * math.cos(a) * 0.98, c_t)) for a in np.linspace(0.3, math.pi - 0.3, 7)],
                        mw(0.005, 0.0018)) * ar * 0.7)
    top = c_t - h * 0.12
    if lantern:
        lt = rect(cx - hw * 0.14, top - h * 0.10, cx + hw * 0.14, top + h * 0.01)
        sh(cv, lt, iron, bv=mw(0.006, 0.003), gl=0.3, sd=0.3)
        cv.over('#ffd27a' if glow else lighten(glass, 0.2), rect(cx - hw * 0.10, top - h * 0.085, cx + hw * 0.10, top - h * 0.01) * 0.85)
        cv.over(iron, union(*[rect(cx + hw * t - mw(0.003, 0.0012), top - h * 0.1, cx + hw * t + mw(0.003, 0.0012), top) for t in (-0.05, 0.0, 0.05)]))
        lr = ell(cx, top - h * 0.10, hw * 0.18, h * 0.05) * (YN < top - h * 0.098)
        sh(cv, lr, '#6a7a86', bv=mw(0.008, 0.003), gl=0.5, sd=0.2)
        sh(cv, union(line([(cx, top - h * 0.15), (cx, top - h * 0.20)], mw(0.008, 0.003)), ell(cx, top - h * 0.205, mw(0.01, 0.004))), iron, bv=0.002, gl=0.5, sd=0.1, ol=0.4)
    if glow:
        cv.glow(lower, '#ffb04a', s * 0.06, 0.35)
    return lower


def _crate(cv, x0, y0, x1, y1, kind, rng):
    """A wooden market crate heaped with cabbages, carrots or tomatoes."""
    w = x1 - x0
    if kind == 'cabbage':
        for (fx, fy, r) in ((0.25, 0.0, 0.26), (0.72, 0.02, 0.25), (0.5, -0.12, 0.25)):
            m = ell(x0 + w * fx, y0 + w * fy, w * r)
            sh(cv, m, '#6fbf4a', bv=w * 0.15, gl=0.4, sd=0.3, ol=0.5)
            cv.over('#a8e07a', lines([bez((x0 + w * fx - w * r * 0.6, y0 + w * fy), (x0 + w * fx, y0 + w * fy - w * r * 0.5), (x0 + w * fx + w * r * 0.6, y0 + w * fy), 8)], mw(0.006, 0.0025)) * m * 0.6)
    elif kind == 'carrot':
        for k in range(6):
            a = -30 + 12 * k + 6 * rng.random()
            px, py = x0 + w * (0.15 + 0.14 * k), y0 + w * 0.02
            cm = rot(poly([(px - w * 0.07, py), (px + w * 0.07, py), (px, py + w * 0.45)]), a, px, py)
            sh(cv, cm, '#f07a1a', bv=w * 0.05, gl=0.4, sd=0.25, ol=0.5)
            tp = rp((px, py - w * 0.12), (px, py), a)
            sh(cv, lines([((px, py), (tp[0] - w * 0.06, tp[1])), ((px, py), (tp[0] + w * 0.05, tp[1] - w * 0.02))], mw(0.012, 0.004)), '#4a9a2a', bv=0, sd=0.15, ol=0.4)
    else:
        es = []
        for k in range(7):
            es.append((x0 + w * (0.12 + 0.13 * k), y0 + w * (0.02 - 0.08 * (k % 2)), w * 0.14))
        for (x, y, r) in es:
            sh(cv, ell(x, y, r), '#d8302a', bv=r * 0.6, gl=0.7, sd=0.2, ol=0.5)
    cm = rect(x0, y0, x1, y1)
    sh(cv, cm, '#b8864a', bv=mw(0.008, 0.003), gl=0.2, sd=0.4)
    cv.mul(lines([((x0, y0 + (y1 - y0) * f), (x1, y0 + (y1 - y0) * f)) for f in (0.33, 0.66)], mw(0.006, 0.002)) * cm, 0.45)


def hz_les_halles():
    cv = Canvas(70305)
    if ICON:
        K.sky(cv, 'day', horizon=0.82, clouds=0.25)
        cv.over(vgrad('#9a948a', '#6a645c', 0.82, 1.0), band(0.82, 1.01))
        _pavilion(cv, 0.52, 0.84, 0.80)
        rng = np.random.default_rng(4)
        for (x0, kind) in ((0.12, 'cabbage'), (0.40, 'carrot'), (0.66, 'tomato')):
            _crate(cv, x0, 0.825, x0 + 0.22, 0.92, kind, rng)
    else:
        _halles_splash(cv)
    return fin(cv, 'silver', 'silver')


def _gaslamp(cv, x, base, h):
    sh(cv, union(rect(x - 0.004, base - h, x + 0.004, base), rect(x - 0.01, base - 0.02, x + 0.01, base)), '#1e2a24', bv=0.002, gl=0.4, sd=0.3, ol=0.5)
    lm = poly([(x - 0.018, base - h - 0.05), (x + 0.018, base - h - 0.05), (x + 0.012, base - h), (x - 0.012, base - h)])
    cv.glow(lm, '#ffc860', 0.08, 0.9)
    sh(cv, lm, '#ffe6a0', bv=0.003, gl=0.6, sd=0, ol=0.5)
    sh(cv, poly([(x - 0.022, base - h - 0.05), (x + 0.022, base - h - 0.05), (x, base - h - 0.07)]), '#1e2a24', bv=0.002, gl=0.4, sd=0, ol=0.5)
    cv.add('#ffc860', ell(x, base + 0.01, 0.12, 0.035, soft=20) * 0.25)


def _cart(cv, x, base, s, d=1, load='cabbage', rng=None):
    """A two-wheeled market cart heaped with produce."""
    rng = rng or np.random.default_rng(2)
    bed = poly([(x - s * 0.6, base - s * 0.42), (x + s * 0.6, base - s * 0.42), (x + s * 0.55, base - s * 0.30), (x - s * 0.55, base - s * 0.30)])
    sh(cv, line([(x + d * s * 0.55, base - s * 0.36), (x + d * s * 1.15, base - s * 0.22)], s * 0.03), '#5a3a20', bv=0, sd=0.25, ol=0.45)
    es = []
    for k in range(14):
        es.append((x - s * 0.5 + s * rng.random(), base - s * 0.45 - s * 0.25 * rng.random() * (1 - abs(rng.random() - 0.5)), s * 0.10))
    es.sort(key=lambda e: e[1])
    for (ex, ey, r) in es:
        if load == 'cabbage':
            sh(cv, ell(ex, ey, r), mix('#5fae3a', '#8ad060', rng.random()), bv=r * 0.5, gl=0.4, sd=0.2, ol=0.45)
        else:
            sh(cv, rot(lens(ex, ey, r * 2.6, r * 0.7), 20 - 40 * rng.random(), ex, ey), '#f07a1a', bv=r * 0.3, gl=0.4, sd=0.2, ol=0.45)
    sh(cv, bed, '#8a5a30', bv=0.003, gl=0.2, sd=0.35, ol=0.5)
    wr = s * 0.30
    wm = union(ring(x, base - wr, wr, wr, s * 0.035), lines([((x + wr * math.cos(a), base - wr + wr * math.sin(a)), (x - wr * math.cos(a), base - wr - wr * math.sin(a))) for a in np.linspace(0, math.pi, 5)[:-1]], s * 0.018))
    sh(cv, wm, '#4a2e18', bv=0.002, gl=0.3, sd=0.3, ol=0.5)


def _halles_splash(cv):
    rng = cv.rng
    cv.fill(vgrad('#060a1e', '#283258', 0.0, 0.66))
    K.stars(cv, 30, region=lambda x, y: y < 0.3)
    # Saint-Eustache behind, to the right
    ch = '#2c2c40'
    sh(cv, rect(0.92, 0.33, XMAX + 0.1, 0.66), ch, bv=0.003, gl=0.2, sd=0.2, ol=0.5)
    sh(cv, poly([(0.92, 0.335), (XMAX + 0.1, 0.335), (XMAX + 0.1, 0.25), (0.99, 0.25)]), '#24243a', bv=0.003, gl=0.2, sd=0.1, ol=0.5)
    for x in np.arange(0.95, XMAX, 0.05):
        sh(cv, union(rect(x, 0.30, x + 0.012, 0.50), arc(x + 0.025, 0.33, 0.025, 0.04, 180, 360, 0.006)), '#34344a', bv=0.002, gl=0.2, sd=0.1, ol=0.45)
        cv.add('#ffb860', union(rect(x + 0.018, 0.42, x + 0.032, 0.52), ell(x + 0.025, 0.42, 0.007, 0.01)) * 0.35)
    tw = union(rect(1.00, 0.10, 1.09, 0.34), ell(1.045, 0.10, 0.03, 0.035) * (YN < 0.10), line([(1.045, 0.06), (1.045, 0.03)], 0.004))
    sh(cv, tw, '#30304a', bv=0.004, gl=0.2, sd=0.2, ol=0.5)
    for y in (0.15, 0.24):
        cv.add('#ffcf80', union(rect(1.02, y, 1.03, y + 0.05), rect(1.06, y, 1.07, y + 0.05)) * 0.3)
    # houses on the left
    for x in np.arange(XMIN - 0.02, 0.10, 0.08):
        t = 0.30 + 0.04 * rng.random()
        hm = rect(x, t, x + 0.075, 0.66)
        sh(cv, hm, mix('#3a3448', '#4a4054', rng.random()), bv=0.003, gl=0.2, sd=0.2, ol=0.45)
        sh(cv, poly([(x - 0.003, t), (x + 0.078, t), (x + 0.07, t - 0.03), (x + 0.005, t - 0.03)]), '#2a2a3a', bv=0.002, gl=0.3, sd=0.1, ol=0.45)
        for yy in np.arange(t + 0.03, 0.62, 0.055):
            for xx in (x + 0.012, x + 0.045):
                if rng.random() < 0.6:
                    cv.add('#ffc870', rect(xx, yy, xx + 0.016, yy + 0.028) * 0.7)
    # the pavilions, glowing, a glazed covered street between them
    _pavilion(cv, -0.03, 0.66, 0.46, glow=True)
    cs = union(rect(0.15, 0.50, 0.30, 0.66), ell(0.225, 0.50, 0.075, 0.035) * (YN < 0.50))
    sh(cv, cs, '#2f5a48', bv=0.003, gl=0.3, sd=0.2, ol=0.5)
    cv.over('#7a8a96', ell(0.225, 0.50, 0.068, 0.03) * (YN < 0.497) * 0.9)
    cv.over('#ffd27a', rect(0.16, 0.52, 0.29, 0.66) * 0.75)
    cv.over('#2f5a48', union(*[rect(x, 0.52, x + 0.004, 0.66) for x in np.arange(0.17, 0.29, 0.025)]) * 0.9)
    _pavilion(cv, 0.56, 0.715, 0.66, glow=True)
    # cobbled street, wet with gaslight
    st = band(0.70, 1.01)
    cv.over(vgrad('#2e2a26', '#141210', 0.70, 1.0), st)
    cob = np.clip((np.sin(XN * 150) * np.sin(YN * 110) - 0.2) * 3, 0, 1)
    cv.mul(cob * st, 0.25)
    cv.add('#ffb050', ell(0.56, 0.76, 0.30, 0.05, soft=16) * 0.4)
    cv.add('#ffb050', ell(-0.03, 0.73, 0.22, 0.04, soft=16) * 0.3)
    wet = np.clip((noise(rng, 12, 3) - 0.55) * 4, 0, 1) * st
    cv.add('#ffc870', wet * np.clip(1 - np.abs(XN - 0.56) / 0.45, 0, 1) * 0.18)
    _gaslamp(cv, 0.17, 0.80, 0.22)
    _gaslamp(cv, 0.97, 0.80, 0.22)
    # a stall of flowers and butter by the pavilion door, its market woman
    hand, _, _ = folk(cv, 0.41, 0.80, 0.19, d=1, top='#3a3a5a', robe='#4a3a5a', skin='#e0b090', hair=None, arm=(70, 60), arm2=(40, 60), stride=0.0,
                      hat=('cap', '#f2eee6'), rimc='#ffcf80')
    det(cv, rect(0.395, 0.80 - 0.19 * 0.45, 0.425, 0.79), '#f2eee6', bv=0.002)
    sh(cv, union(rect(0.30, 0.765, 0.52, 0.778), lines([((0.31, 0.775), (0.31, 0.83)), ((0.51, 0.775), (0.51, 0.83))], 0.006)), '#8a5a30', bv=0.002, gl=0.2, sd=0.35, ol=0.5)
    for x in (0.33, 0.37):
        sh(cv, ell(x, 0.762, 0.02, 0.014) * (YN < 0.766), '#f6d860', bv=0.006, gl=0.5, sd=0.2, ol=0.45)
    for x in (0.44, 0.48):
        sh(cv, rect(x - 0.012, 0.74, x + 0.012, 0.766), '#6a6a72', bv=0.002, gl=0.4, sd=0.2, ol=0.45)
        for k in range(7):
            c = ('#e8405a', '#f6e0f0', '#f0c030', '#c060c0')[k % 4]
            sh(cv, ell(x - 0.016 + 0.032 * rng.random(), 0.735 - 0.02 * rng.random(), 0.007), c, bv=0.003, gl=0.4, sd=0.1, ol=0.4)
    # carts of cabbages and carrots
    _cart(cv, 0.00, 0.93, 0.20, d=1, load='cabbage', rng=rng)
    folk(cv, 0.24, 0.94, 0.20, d=1, top='#5a4a3a', skin='#d8a882', arm=(40, 20), arm2=(30, 30), stride=0.3, lean=0.3, hat=('cap', '#2a2a2a'), rimc='#ffcf80')
    _cart(cv, 1.12, 0.95, 0.18, d=-1, load='carrot', rng=rng)
    # porters (the forts des Halles in their broad hats) with sides of meat; a fishwife with her basket
    for (x, d) in ((0.66, -1), (0.84, 1)):
        s = 0.24
        # the side of beef rides on the shoulder and hangs down the back
        mx, my = x - d * s * 0.10, 0.96 - s * 0.72
        L = s * 0.62
        mm = union(poly([(mx - L * 0.04, my - L * 0.25), (mx + L * 0.06, my - L * 0.25), (mx + L * 0.17, my + L * 0.05), (mx + L * 0.15, my + L * 0.45),
                         (mx + L * 0.05, my + L * 0.75), (mx - L * 0.06, my + L * 0.75), (mx - L * 0.15, my + L * 0.40), (mx - L * 0.13, my + L * 0.02)]),
                   ell(mx + L * 0.01, my + L * 0.12, L * 0.15, L * 0.16))
        mm = rot(mm, -d * 18, mx, my)
        sh(cv, mm, '#b8303c', bv=0.006, gl=0.35, sd=0.3, ol=0.5)
        ribs = lines([bez((mx - L * 0.12, my + L * f), (mx, my + L * (f + 0.04)), (mx + L * 0.14, my + L * f), 8) for f in (0.25, 0.37, 0.49)], 0.003)
        cv.over('#f2e6dc', rot(ribs, -d * 18, mx, my) * mm * 0.75)
        cv.over('#f2e6dc', np.clip(mm - shift(mm, -0.008 * d, 0), 0, 1) * 0.85)
        bt = rp((mx + L * 0.01, my - L * 0.27), (mx, my), -d * 18)
        sh(cv, union(ell(bt[0] - 0.006, bt[1], 0.008), ell(bt[0] + 0.006, bt[1], 0.008)), '#f4eee2', bv=0.003, gl=0.4, sd=0.15, ol=0.45)
        folk(cv, x, 0.96, s, d=d, top='#e8e4dc', bottom='#3a3a44', skin='#d8a882', arm=(165, 150), arm2=(30, 50), stride=0.25, lean=0.25,
             hat=('brim', '#e8e0cc'), rimc='#ffcf80')
    hand, (hx, hy), hr = folk(cv, 0.52, 0.985, 0.22, d=-1, top='#3a4a6a', robe='#2a3a4a', skin='#e0b090', hair='#3a2a1c', arm=(170, 160), arm2=(170, 160), stride=0.1,
                              hat=('cap', '#f2eee6'), rimc='#ffcf80')
    bk = union(ell(hx, hy - 0.06, 0.05, 0.016), poly([(hx - 0.05, hy - 0.06), (hx + 0.05, hy - 0.06), (hx + 0.04, hy - 0.035), (hx - 0.04, hy - 0.035)]))
    for k in range(4):
        sh(cv, lens(hx - 0.03 + 0.02 * k, hy - 0.07, 0.045, 0.012, 20 - 10 * k), '#c8d8e0', bv=0.003, gl=0.8, sd=0.1, ol=0.4)
    sh(cv, bk, '#a8783a', bv=0.004, gl=0.2, sd=0.3, ol=0.5)
    cv.add('#ffb860', band(0, 1.01) * 0.03)


ICONS = {
    'hz_tech_dairying': hz_tech_dairying,
    'hz_tech_oil_pressing': hz_tech_oil_pressing,
    'hz_tech_distillation': hz_tech_distillation,
    'hz_tech_sugar_refining': hz_tech_sugar_refining,
    'hz_tech_coffeehouses': hz_tech_coffeehouses,
    'hz_tech_cold_chain': hz_tech_cold_chain,
    'hz_tech_cellular_agriculture': hz_tech_cellular_agriculture,
    'hz_creamery': hz_creamery,
    'hz_oil_mill': hz_oil_mill,
    'hz_stillroom': hz_stillroom,
    'hz_sugar_refinery': hz_sugar_refinery,
    'hz_rum_distillery': hz_rum_distillery,
    'hz_chocolate_house': hz_chocolate_house,
    'hz_cold_store': hz_cold_store,
    'hz_frozen_food_plant': hz_frozen_food_plant,
    'hz_precision_fermentation_plant': hz_precision_fermentation_plant,
    'hz_monte_testaccio': hz_monte_testaccio,
    'hz_kolossi_sugar_works': hz_kolossi_sugar_works,
    'hz_cafe_procope': hz_cafe_procope,
    'hz_rungis_market': hz_rungis_market,
    'hz_les_halles': hz_les_halles,
}

SPLASH_IDS = ['hz_monte_testaccio', 'hz_kolossi_sugar_works', 'hz_cafe_procope', 'hz_rungis_market', 'hz_les_halles']

def _chunk_sheets(keys, per=15):
    """Review sheets of at most `per` icons (true 64 px shown 2x above the 192 px preview): out/r7_th_icon_N.png."""
    from PIL import ImageDraw as _D
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    paths = []
    for si in range(0, len(keys), per):
        ch = keys[si:si + per]
        c = 5
        rows = (len(ch) + c - 1) // c
        sh_ = Image.new('RGB', (c * 340 + 8, rows * 222 + 8), (40, 40, 44))
        d = _D.Draw(sh_)
        for i, k in enumerate(ch):
            x, y = 8 + (i % c) * 340, 8 + (i // c) * 222
            try:
                sm = Image.open(os.path.join(out, 'png', k + '.png')).convert('RGB')
                bg = Image.open(os.path.join(out, 'big', k + '.png')).convert('RGB')
            except Exception:
                continue
            sh_.paste(sm.resize((128, 128), Image.NEAREST), (x, y))
            sh_.paste(sm.resize((48, 48), Image.LANCZOS), (x + 40, y + 140))
            sh_.paste(bg, (x + 136, y))
            d.text((x, y + 198), k[:44], fill=(220, 220, 220))
        p = os.path.join(out, 'r7_th_icon_%d.png' % (si // per + 1))
        sh_.save(p)
        paths.append(p)
    return paths


def _splash_sheet():
    """Contact sheet of all five splashes from the files already rendered: out/r7_th_splash.png (480 x 320 each)."""
    from PIL import ImageDraw as _D
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
    sh_ = Image.new('RGB', (2 * 488 + 8, 3 * 340 + 8), (40, 40, 44))
    d = _D.Draw(sh_)
    for i, k in enumerate(SPLASH_IDS):
        x, y = 8 + (i % 2) * 488, 8 + (i // 2) * 340
        sh_.paste(Image.open(os.path.join(out, 'splash', k + '.png')).convert('RGB').resize((480, 320), Image.LANCZOS), (x, y))
        d.text((x, y + 322), k, fill=(220, 220, 220))
    p = os.path.join(out, 'r7_th_splash.png')
    sh_.save(p)
    return p


if __name__ == '__main__':
    from sheet import run
    if MODE == 'splash' and os.environ.get('TH_SHEET_ONLY'):
        print(_splash_sheet())
    elif MODE == 'splash':
        keys = [k for k in (sys.argv[1:] or SPLASH_IDS) if k in SPLASH_IDS]
        run('icons_r7_th', 'r7_th', keys=keys, procs=int(os.environ.get('TH_PROCS', '3')))
    else:
        keys = [k for k in sys.argv[1:] if k in ICONS] or list(ICONS.keys())
        run('icons_r7_th', 'r7_th', keys=keys, procs=8)
        if MODE == 'icon':
            for p in _chunk_sheets(keys):
                print(p)
    print('R7TH_DONE')
