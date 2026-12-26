"""Round 14 "Cavalcade" - batch ZP: 7 World Wonders (Classical / Medieval), icon 64 + splash 720 x 480 from ONE scene
each, of staging/ZP/_work/art_ZP.tsv. Painter r14-art-w1, 2026-12-05.

    python icons_r14_zp.py [ids] --procs 4                                                         -> out/r14_zp/icon
    $env:PAINT_MODE='splash'; python icons_r14_zp.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_zp/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_world_b import blob, curve, tufts                                  # noqa: F401
from icons_r8_units_a import lightpool                                           # noqa: F401
from icons_r11_wm import figure, palm_tree, blobm, tex, smoke, spread_tree       # noqa: F401
from icons_r11_pa import rarch, lead_dome                                        # noqa: F401
from icons_r12_ke import water, courses                                          # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
LIME = '#efe8d8'
ROBES = ('#f2ece0', '#d8c8a8', '#a8b8c8', '#c8a878', '#e8dcc8')


# ===================================================================================== helpers
def colonnade(cv, x0, x1, base, top, n, col=MARBLE, ent=0.05, shade='#5a6a78'):
    """A row of n plain marble columns under an architrave; the gaps show a shaded walk (shade=None: open)."""
    if shade:
        D(cv, rect(x0, top, x1, base), shade, depth=-1)
    g = (x1 - x0) / n
    cw = g * 0.36
    for i in range(n + 1):
        x = x0 + g * i
        S(cv, rect(x - cw / 2, top, x + cw / 2, base), hgrad(lighten(col, 0.08), darken(col, 0.22), x - cw / 2, x + cw / 2), bv=cw * 0.25, gl=0.4, sh=0.3, ol=0.45)
        S(cv, rect(x - cw * 0.75, top, x + cw * 0.75, top + cw * 0.35), col, bv=cw * 0.12, gl=0.3, sh=0.2, ol=0.4)
        S(cv, rect(x - cw * 0.7, base - cw * 0.3, x + cw * 0.7, base), darken(col, 0.05), bv=cw * 0.1, sh=0.2, ol=0.4)
    S(cv, rect(x0 - cw, top - ent, x1 + cw, top), vgrad(lighten(col, 0.05), darken(col, 0.12), top - ent, top), bv=0.006, gl=0.3, sh=0.35)
    cv.over(darken(col, 0.3), line([(x0 - cw, top - ent * 0.45), (x1 + cw, top - ent * 0.45)], mw(0.006, 0.002)) * 0.6)


def exedra(cv, cx, cy, rx, ry, col=MARBLE, h=0.04):
    """A curved stone bench (the exedra) seen from inside the curve: ends near us, middle far."""
    up = band(-9, cy + 0.001)
    back = sub(ell(cx, cy, rx * 1.07, ry * 1.55), ell(cx, cy, rx, ry)) * up
    S(cv, back, vgrad(lighten(col, 0.06), darken(col, 0.18), cy - ry * 1.55, cy), bv=0.008, gl=0.35, sh=0.35)
    a, b = rx * 0.84, ry * 0.70
    seat = sub(ell(cx, cy, rx, ry), ell(cx, cy, a, b)) * up
    S(cv, seat, lighten(col, 0.04), bv=0.006, gl=0.5, sh=0.25)
    face = sub(ell(cx, cy, a, b), ell(cx, cy + h, a, b)) * band(-9, cy + h)
    S(cv, face, darken(col, 0.18), bv=0.004, gl=0.1, sh=0.0, ol=0.4)
    for k in (-1, 1):                                                   # lion-foot ends of the bench
        S(cv, rect(cx + k * (rx + a) / 2 - (rx - a) * 0.6, cy - 0.01, cx + k * (rx + a) / 2 + (rx - a) * 0.6, cy + h), darken(col, 0.08), bv=0.004, gl=0.3, sh=0.3)


def open_scroll(cv, cx, cy, w, h, ang=0, col='#efe2bc', ink='#5a4a3a'):
    """A papyrus roll opened flat: a pale sheet between two rolls."""
    R_ = (lambda m: rot(m, ang, cx, cy)) if ang else (lambda m: m)
    S(cv, R_(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)), vgrad(lighten(col, 0.08), darken(col, 0.1), cy - h / 2, cy + h / 2), bv=0.004, gl=0.2, sh=0.3, ol=0.45)
    cols = [((cx - w * 0.38 + w * 0.26 * j, cy - h * 0.32 + h * 0.13 * i), (cx - w * 0.18 + w * 0.26 * j, cy - h * 0.32 + h * 0.13 * i)) for j in range(3) for i in range(6)]
    cv.over(ink, R_(lines(cols, mw(0.006, 0.002))) * 0.45)
    for k in (-1, 1):
        S(cv, R_(ell(cx + k * w / 2, cy, h * 0.14, h * 0.56)), darken(col, 0.12), bv=h * 0.06, gl=0.4, sh=0.3, ol=0.5)


def scroll_rack(cv, x0, y0, x1, y1, col='#7a5a3a', ends='#e8d8b0'):
    """Pigeonholes of a scroll library, the round ends of the rolls in each hole."""
    S(cv, rect(x0, y0, x1, y1), col, bv=0.006, gl=0.2, sh=0.35)
    nx, ny = max(2, int((x1 - x0) / 0.045)), max(2, int((y1 - y0) / 0.045))
    gx, gy = (x1 - x0) / nx, (y1 - y0) / ny
    holes = union(*[rect(x0 + gx * i + gx * 0.1, y0 + gy * j + gy * 0.1, x0 + gx * (i + 1) - gx * 0.1, y0 + gy * (j + 1) - gy * 0.1) for i in range(nx) for j in range(ny)])
    D(cv, holes, '#2a1e14', depth=-1)
    r = min(gx, gy) * 0.16
    cv.over(ends, ells([(x0 + gx * (i + 0.5) + gx * 0.2 * ((k % 2) - 0.5), y0 + gy * (j + 0.5) + gy * 0.18 * (k // 2 - 0.5), r, r)
                        for i in range(nx) for j in range(ny) for k in range(4)]) * holes * 0.9)


def path_pts(pts, n=60):
    """A smooth path through pts (Catmull-Rom), returned as n (x, y) samples."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(2, n // (len(pts) - 1)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(pts[-1])
    return out


def ribbon(pts, w0, w1):
    """A band along pts whose width runs from w0 (first point) to w1 (last): perspective roads, walls, canals."""
    n = len(pts)
    m = Z()
    for i in range(n - 1):
        t = i / max(1, n - 2)
        m = union(m, line([pts[i], pts[i + 1]], w0 + (w1 - w0) * t))
    return m


def brick_wall(cv, pts, w0, w1, h0, h1, col='#b04a2e'):
    """A thick brick wall snaking along pts (near -> far): a dark sunlit side face under a lighter walkway top."""
    side = Z()
    n = len(pts)
    for i in range(n - 1):
        t = i / max(1, n - 2)
        h = h0 + (h1 - h0) * t
        w = w0 + (w1 - w0) * t
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        side = union(side, poly([(xa, ya), (xb, yb), (xb, yb + h), (xa, ya + h)]), line([(xa, ya + h / 2), (xb, yb + h / 2)], w * 0.3))
    S(cv, side, darken(col, 0.18), bv=0.004, gl=0.15, sh=0.35, ol=0.5)
    top = ribbon(pts, w0, w1)
    cv.over(darken(col, 0.5), lines([((x, y + 0.004), (x, y + 0.012)) for (x, y) in pts[::2]], 0.002) * side * 0.6)
    S(cv, top, vgrad(lighten(col, 0.18), col, 0.3, 1.0), bv=0.004, gl=0.3, sh=0.2, ol=0.45)
    return side


def square_fort(cv, cx, base, w, h, col='#b04a2e'):
    """A square brick fort in three-quarter view with round corner towers."""
    d = w * 0.35
    S(cv, poly([(cx - w / 2, base - h), (cx + w / 2, base - h), (cx + w / 2 + d, base - h - d * 0.5), (cx - w / 2 + d, base - h - d * 0.5)]), lighten(col, 0.12), bv=0.004, gl=0.2, sh=0.2)
    S(cv, poly([(cx + w / 2, base - h), (cx + w / 2 + d, base - h - d * 0.5), (cx + w / 2 + d, base - d * 0.5), (cx + w / 2, base)]), darken(col, 0.25), bv=0.004, sh=0.3)
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(col, darken(col, 0.12), base - h, base), bv=0.005, gl=0.2, sh=0.35)
    courses(cv, rect(cx - w / 2, base - h, cx + w / 2, base), base - h, base, h / 4, darken(col, 0.4), a=0.4)
    D(cv, rarch(cx, base - h * 0.45, w * 0.18, base), '#2a1810', depth=-1)
    for (x, y) in ((cx - w / 2, base), (cx + w / 2, base), (cx + w / 2 + d, base - d * 0.5)):
        r = w * 0.10
        S(cv, union(rect(x - r, y - h * 1.25, x + r, y), ell(x, y - h * 1.25, r, r * 0.4)), hgrad(lighten(col, 0.15), darken(col, 0.25), x - r, x + r), bv=r * 0.4, gl=0.3, sh=0.3)


def kiln(cv, x, base, s, col='#a85a3a'):
    S(cv, ell(x, base, s * 0.5, s * 0.55) * band(-9, base), vgrad(lighten(col, 0.1), darken(col, 0.25), base - s * 0.55, base), bv=s * 0.1, gl=0.2, sh=0.3)
    D(cv, rarch(x, base - s * 0.12, s * 0.22, base), '#2a1208', depth=-1)
    cv.glow(ell(x, base - s * 0.06, s * 0.06, s * 0.05), '#ff8a2a', s * 0.15, 0.7)
    smoke(cv, x + s * 0.05, base - s * 0.7, s * 0.18, n=4, col='#b8b0a8', a=0.55)


def glyph_rows(cv, m, x0, x1, y0, y1, rows, col, dark):
    """Rows of square carved glyph blocks filling the box (the Copan risers)."""
    h = (y1 - y0) / rows
    q = h * 0.8
    blocks, cores = [], []
    for j in range(rows):
        y = y0 + h * j + h * 0.1
        x = x0
        while x + q < x1:
            blocks.append(rrect(x, y, x + q, y + q, q * 0.2))
            cores.append(ell(x + q * 0.5, y + q * 0.5, q * 0.22, q * 0.2))
            x += q * 1.12
    if blocks:
        cv.over(dark, union(*blocks) * m * 0.55)
        cv.over(lighten(col, 0.1), union(*cores) * m * 0.5)


def seated_ruler(cv, cx, base, s, col='#9aa894'):
    """A life-size seated stone ruler in a tall headdress, carved in the round (simplified block)."""
    body = union(rrect(cx - s * 0.26, base - s * 0.62, cx + s * 0.26, base, s * 0.08), rrect(cx - s * 0.36, base - s * 0.22, cx + s * 0.36, base, s * 0.06))
    S(cv, body, hgrad(lighten(col, 0.12), darken(col, 0.25), cx - s * 0.36, cx + s * 0.36), bv=s * 0.08, gl=0.2, sh=0.35)
    S(cv, ell(cx, base - s * 0.74, s * 0.15, s * 0.15), lighten(col, 0.05), bv=s * 0.05, gl=0.2, sh=0.3)
    S(cv, poly([(cx - s * 0.30, base - s * 0.80), (cx - s * 0.22, base - s * 1.12), (cx + s * 0.22, base - s * 1.12), (cx + s * 0.30, base - s * 0.80)]), darken(col, 0.05), bv=s * 0.05, gl=0.2, sh=0.3)
    cv.over(darken(col, 0.4), lines([((cx - s * 0.18, base - s * 0.45), (cx + s * 0.18, base - s * 0.45)), ((cx - s * 0.2, base - s * 0.95), (cx + s * 0.2, base - s * 0.95))], mw(0.008, 0.002)) * 0.6)


def macaw(cv, x, y, s, d=1):
    """A scarlet macaw perched: red body, blue-yellow wing, long tail."""
    tail = poly([(x - d * s * 0.05, y + s * 0.15), (x - d * s * 0.02, y + s * 0.95), (x + d * s * 0.08, y + s * 0.15)])
    S(cv, tail, '#c8281e', bv=s * 0.03, gl=0.3, sh=0.2, ol=0.4)
    S(cv, ell(x, y, s * 0.13, s * 0.22), '#e0301e', bv=s * 0.05, gl=0.4, sh=0.3, ol=0.45)
    S(cv, ell(x - d * s * 0.03, y + s * 0.06, s * 0.08, s * 0.16), '#2a5ab8', bv=s * 0.03, gl=0.3, sh=0.0, ol=0.35)
    cv.over('#f0c030', ell(x - d * s * 0.03, y - s * 0.03, s * 0.06, s * 0.05) * 0.9)
    S(cv, ell(x + d * s * 0.05, y - s * 0.24, s * 0.09, s * 0.08), '#e0301e', bv=s * 0.03, gl=0.4, sh=0.2, ol=0.4)
    cv.over('#f4f0e8', ell(x + d * s * 0.08, y - s * 0.25, s * 0.035, s * 0.03))
    cv.over('#2a2420', poly([(x + d * s * 0.12, y - s * 0.28), (x + d * s * 0.2, y - s * 0.22), (x + d * s * 0.12, y - s * 0.18)]))


def jungle(cv, x0, x1, base, h, rng, cols=('#2a5a2a', '#3a6a32', '#2a4a26', '#4a7a3a')):
    """A dense band of rainforest crowns."""
    x = x0
    k = 0
    while x < x1:
        r = h * (0.35 + 0.3 * rng.random())
        c = cols[k % len(cols)]
        S(cv, blobm(x, base - r * 0.9, r * 1.1, r, rng, 0.25, 9), vgrad(lighten(c, 0.18), darken(c, 0.2), base - r * 2, base), bv=r * 0.2, gl=0.2, sh=0.3, ol=0.4)
        x += r * 1.2
        k += 1


def horseshoe(cx, spring, w, bottom):
    """A horseshoe-arch opening: the arc runs past the half circle; the jambs are narrower than the arc."""
    r = w / 2
    return union(ell(cx, spring, r, r * 1.05), rect(cx - r * 0.82, spring, cx + r * 0.82, bottom))


def tile_roof(cv, x0, x1, eave, h, col='#2a8a5a', d=0.0):
    """A pitched roof of glazed green tile seen from the side: rows of round tiles."""
    m = poly([(x0 - 0.01, eave), (x0 + h * 0.6 + d, eave - h), (x1 - h * 0.6 + d, eave - h), (x1 + 0.01, eave)])
    S(cv, m, vgrad(lighten(col, 0.25), darken(col, 0.2), eave - h, eave), bv=0.006, gl=0.6, sh=0.35)
    cv.over(darken(col, 0.35), lines([((x, eave), (x + (0.5 - (x - x0) / max(1e-6, x1 - x0)) * h * 0.8 + d, eave - h)) for x in np.arange(x0, x1, mw(0.04, 0.014))], mw(0.008, 0.003)) * m * 0.6)
    cv.add('#ffffff', line([(x0 + h * 0.6 + d, eave - h + 0.004), (x1 - h * 0.6 + d, eave - h + 0.004)], mw(0.008, 0.003)) * 0.35)
    return m


def square_minaret(cv, x, base, h, w, col='#f2ece0', trim='#2a8a5a'):
    """The Maghrebi square minaret: a plain shaft, a band of tile, a small lantern with a ribbed dome."""
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(col, 0.08), darken(col, 0.2), x - w / 2, x + w / 2), bv=w * 0.1, gl=0.2, sh=0.35)
    D(cv, union(*[rect(x - w * 0.12, base - h * t, x + w * 0.12, base - h * t + w * 0.35) for t in (0.45, 0.70)]), '#3a2a22', depth=-1)
    D(cv, rect(x - w / 2, base - h, x + w / 2, base - h + w * 0.22), trim)
    S(cv, rect(x - w * 0.56, base - h - w * 0.10, x + w * 0.56, base - h), lighten(col, 0.05), bv=0.003, sh=0.2)
    lw = w * 0.42
    S(cv, rect(x - lw / 2, base - h - w * 0.62, x + lw / 2, base - h - w * 0.10), col, bv=0.004, gl=0.2, sh=0.3)
    S(cv, ell(x, base - h - w * 0.62, lw * 0.55, lw * 0.5) * band(-9, base - h - w * 0.62), trim, bv=0.004, gl=0.6, sh=0.2)
    thin(cv, line([(x, base - h - w * 0.62 - lw * 0.5), (x, base - h - w * 1.05)], mw(0.008, 0.003)), GOLD, sh=0)
    for k in range(3):
        S(cv, ell(x, base - h - w * (0.80 + 0.09 * k), w * 0.045, w * 0.045), GOLD, bv=0.002, gl=0.7, sh=0)


def pavilion(cv, cx, base, w, h, col='#f2ece0', roof='#2a8a5a', wood='#7a4a2a'):
    """The Saadian fountain pavilion: slender paired columns, carved arches, a pyramidal green tile roof."""
    D(cv, rect(cx - w / 2, base - h, cx + w / 2, base), '#4a3a30', depth=-1)
    for x in np.linspace(cx - w / 2, cx + w / 2, 4):
        S(cv, rect(x - w * 0.03, base - h, x + w * 0.03, base), '#f4f0e8', bv=0.003, gl=0.4, sh=0.3)
    S(cv, rect(cx - w / 2 - 0.004, base - h - h * 0.28, cx + w / 2 + 0.004, base - h), col, bv=0.004, gl=0.2, sh=0.3)
    cv.over('#b8a890', lines([((x, base - h - h * 0.26), (x + w / 12, base - h - h * 0.02)) for x in np.linspace(cx - w / 2, cx + w / 2 - w / 12, 6)], mw(0.006, 0.002)) * 0.5)
    S(cv, rect(cx - w / 2 - 0.012, base - h - h * 0.34, cx + w / 2 + 0.012, base - h - h * 0.28), wood, bv=0.003, sh=0.3)
    S(cv, poly([(cx - w / 2 - 0.02, base - h - h * 0.33), (cx, base - h - h * 0.95), (cx + w / 2 + 0.02, base - h - h * 0.33)]),
      vgrad(lighten(roof, 0.25), darken(roof, 0.15), base - h - h * 0.95, base - h * 1.3), bv=0.006, gl=0.6, sh=0.3)
    thin(cv, line([(cx, base - h - h * 0.95), (cx, base - h - h * 1.15)], mw(0.008, 0.003)), GOLD, sh=0)


def twin_shrine(cv, cx, base, w, h, c1, c2='#f4f0e6'):
    """A Mexica temple shrine: a walled room, a tall roof comb striped in its god's colour and white."""
    S(cv, rect(cx - w / 2, base - h * 0.5, cx + w / 2, base), vgrad(lighten(c2, 0.04), darken(c2, 0.12), base - h * 0.5, base), bv=0.004, gl=0.2, sh=0.3)
    D(cv, rect(cx - w * 0.16, base - h * 0.36, cx + w * 0.16, base), '#2a1a14', depth=-1)
    comb = rect(cx - w * 0.46, base - h, cx + w * 0.46, base - h * 0.5)
    S(cv, comb, c1, bv=0.004, gl=0.3, sh=0.3)
    n = 5
    cv.over(c2, union(*[rect(cx - w * 0.46 + w * 0.92 * (i + 0.3) / n, base - h, cx - w * 0.46 + w * 0.92 * (i + 0.7) / n, base - h * 0.5) for i in range(n)]) * 0.9)
    D(cv, rect(cx - w * 0.5, base - h * 0.54, cx + w * 0.5, base - h * 0.48), darken(c1, 0.2))


def step_pyramid(cv, cx, base, w, h, tiers, col, top_w=None):
    """A stepped pyramid seen from the front: tiers of talus, each tier a slightly darker band."""
    top_w = top_w or w * 0.5
    th = h / tiers
    for i in range(tiers):
        ww0 = w - (w - top_w) * i / tiers
        ww1 = w - (w - top_w) * (i + 0.8) / tiers
        y0, y1 = base - th * i, base - th * (i + 1)
        S(cv, poly([(cx - ww0 / 2, y0), (cx - ww1 / 2, y1 + th * 0.15), (cx - ww1 / 2, y1), (cx + ww1 / 2, y1), (cx + ww1 / 2, y1 + th * 0.15), (cx + ww0 / 2, y0)]),
          vgrad(lighten(col, 0.06), darken(col, 0.16), y1, y0), bv=0.005, gl=0.2, sh=0.3)
        D(cv, rect(cx - ww1 / 2, y1 + th * 0.12, cx + ww1 / 2, y1 + th * 0.18), darken(col, 0.22))


def serpent_head(cv, x, base, s, d=1, col='#5a8a5a'):
    S(cv, union(rrect(x - s * 0.5, base - s * 0.55, x + s * 0.5, base, s * 0.12), ell(x + d * s * 0.25, base - s * 0.62, s * 0.22, s * 0.12)), col, bv=s * 0.1, gl=0.3, sh=0.35)
    D(cv, rect(x - s * 0.42, base - s * 0.22, x + s * 0.42, base - s * 0.14), '#2a2a1e', depth=-1)
    cv.over('#f4f0e0', ells([(x + k * s * 0.18, base - s * 0.20, s * 0.04, s * 0.06) for k in (-1.5, -0.5, 0.5, 1.5)]))
    S(cv, ell(x - s * 0.18, base - s * 0.42, s * 0.08, s * 0.07), '#f0c030', bv=0.002, gl=0.5, sh=0.0)


def canoe(cv, cx, wl, L, d=1, col='#6a4a2a', people=1):
    S(cv, poly([(cx - L / 2, wl - L * 0.04), (cx + L / 2, wl - L * 0.05), (cx + L * 0.42, wl + L * 0.03), (cx - L * 0.42, wl + L * 0.03)]), col, bv=0.004, gl=0.3, sh=0.2)
    for k in range(people):
        x = cx + (k - (people - 1) / 2) * L * 0.3
        figure(cv, x, wl + L * 0.01, L * 0.42, d=d, pose='work', coat='#e8e0cc', legs='#e8e0cc', skin=SKINS[3], hat='hair')


def meridian_arc(cv, cx, cy, r, a0, a1, w, rail=MARBLE, ticks=40):
    """The Fakhri sextant: two marble rails along an arc (centre cx, cy; radius r; angles a0..a1, clockwise from +x)
    with graduation marks between them, set in a dark trench."""
    trench = arc(cx, cy, r, r, a0, a1, w * 2.0)
    S(cv, trench, '#2a2228', bv=0.0, gl=0.0, sh=0.4, ol=0.3, depth=-1)
    for dr in (-w * 0.55, w * 0.55):
        S(cv, arc(cx, cy, r + dr, r + dr, a0, a1, w * 0.42), vgrad('#ffffff', '#b8b4c8', cy - r, cy + r), bv=w * 0.14, gl=0.7, sh=0.35, ol=0.45)
    marks = []
    for k in range(ticks + 1):
        a = math.radians(a0 + (a1 - a0) * k / ticks)
        lng = 0.45 if k % 5 == 0 else 0.25
        marks.append(((cx + math.cos(a) * (r - w * lng), cy + math.sin(a) * (r - w * lng)), (cx + math.cos(a) * (r + w * lng), cy + math.sin(a) * (r + w * lng))))
    cv.over('#d8c898', lines(marks, mw(0.006, 0.0025)) * 0.85)


def tiled_band(cv, x0, x1, y0, y1, c1='#2a9ab0', c2='#1a4a8a'):
    m = rect(x0, y0, x1, y1)
    cv.over(c1, m)
    q = (y1 - y0)
    cv.over(c2, union(*[regpoly(x, (y0 + y1) / 2, q * 0.42, 4, 45) for x in np.arange(x0 + q / 2, x1, q)]) * m * 0.9)


# ===================================================================================== the wonders
def _mouseion_splash(cv):
    pass


@wonder('classical', 'coast', tod='day', horizon=0.46, water='#2a7ab0', people='none', clouds=0.15, splash=_mouseion_splash)
def hz_mouseion_of_alexandria(cv):
    pav = band(0.58, 1.02)
    cv.over(vgrad('#efe6d0', '#c8b894', 0.58, 1.0), pav)
    cv.over('#a89a7a', lines([((XL, y), (XR, y)) for y in (0.66, 0.76, 0.88)] + [((0.5 + k * 0.08, 0.58), (0.5 + k * 0.30, 1.02)) for k in range(-9, 10)], mw(0.006, 0.002)) * pav * 0.35)
    if ICON:
        colonnade(cv, 0.10, 0.90, 0.60, 0.20, 4, shade=None)
        exedra(cv, 0.50, 0.86, 0.40, 0.17, h=0.06)
        open_scroll(cv, 0.50, 0.70, 0.38, 0.085, ang=-3)
        return
    # the house of the Muses: the oikos (dining hall) on the left, the scroll room on the right, the peripatos behind
    for (x, h, l) in ((-0.06, 0.44, 0.03), (0.08, 0.40, -0.02), (0.92, 0.42, -0.03), (1.06, 0.46, 0.02)):
        palm_tree(cv, x, 0.40, h * 0.6, lean=l, col='#3a7a3a')
    S(cv, rect(-0.24, 0.24, 0.06, 0.60), vgrad('#f4efe4', '#c8c0b0', 0.24, 0.60), bv=0.008, gl=0.3, sh=0.35)
    S(cv, poly([(-0.26, 0.24), (-0.09, 0.15), (0.08, 0.24)]), vgrad('#f8f4ec', '#d0c8b8', 0.15, 0.24), bv=0.006, gl=0.3, sh=0.3)
    D(cv, rect(-0.21, 0.32, 0.03, 0.60), '#5a4a3e', depth=-1)
    S(cv, rect(-0.19, 0.48, 0.01, 0.51), '#8a5a34', bv=0.004, sh=0.3)
    cv.over('#e8dcc0', lines([((-0.18 + 0.04 * k, 0.475), (-0.165 + 0.04 * k, 0.475)) for k in range(5)], 0.006) * 0.9)
    for x in np.linspace(-0.20, 0.0, 4):
        figure(cv, x, 0.60, 0.10, d=1, pose='sit', coat=ROBES[int(x * 50) % 5], robe=ROBES[int(x * 50) % 5], skin=SKINS[1])
    for x in (-0.21, -0.09, 0.03):
        S(cv, rect(x - 0.012, 0.30, x + 0.012, 0.60), MARBLE, bv=0.006, gl=0.4, sh=0.3)
    colonnade(cv, 0.10, 0.90, 0.60, 0.24, 8)
    S(cv, rect(0.94, 0.20, 1.24, 0.60), vgrad('#f4efe4', '#c8c0b0', 0.20, 0.60), bv=0.008, gl=0.3, sh=0.35)
    D(cv, rect(0.98, 0.28, 1.20, 0.60), '#4a3c32', depth=-1)
    scroll_rack(cv, 1.00, 0.30, 1.18, 0.52)
    figure(cv, 1.08, 0.60, 0.12, d=-1, pose='hold', coat='#c8a878', robe='#c8a878', skin=SKINS[2])
    exedra(cv, 0.50, 0.90, 0.40, 0.15, h=0.05)
    seats = [(0.16, 0.88, 1), (0.28, 0.835, 1), (0.72, 0.835, -1), (0.84, 0.88, -1)]
    for i, (x, b, d) in enumerate(seats):
        P = figure(cv, x, b, 0.18, d=d, pose='sit', coat=ROBES[i], robe=ROBES[(i + 2) % 5], skin=SKINS[1 + i % 3])
    figure(cv, 0.44, 0.94, 0.24, d=1, pose='point', coat='#f2ece0', robe='#e8dcc8', skin=SKINS[2])
    figure(cv, 0.58, 0.95, 0.23, d=-1, pose='offer', coat='#a8b8c8', robe='#8aa0b8', skin=SKINS[1])
    open_scroll(cv, 0.52, 0.86, 0.10, 0.03, ang=-4)
    open_scroll(cv, 0.22, 0.97, 0.14, 0.04, ang=8)
    ship(cv, 1.18, 0.50, 0.10, kind='sail', d=-1)
    K.lighthouse(cv, -0.20, 0.47, 0.20, 0.03, col='#ece4d0', stripe='#ece4d0', beam=False)


def _elephant_wall(cv, x0, x1, top, base, col='#f2f0ea'):
    """The terrace wall of the stupa: a row of elephant foreparts standing out of the wall."""
    S(cv, rect(x0, top, x1, base), vgrad('#f4f2ec', '#c8c4b8', top, base), bv=0.004, gl=0.2, sh=0.3)
    h = base - top
    n = max(4, int((x1 - x0) / (h * 0.9)))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        m = union(ell(x, top + h * 0.40, h * 0.30, h * 0.30), rect(x - h * 0.08, top + h * 0.45, x + h * 0.08, base - h * 0.05),
                  ell(x - h * 0.28, top + h * 0.40, h * 0.16, h * 0.24), ell(x + h * 0.28, top + h * 0.40, h * 0.16, h * 0.24),
                  rect(x - h * 0.26, top + h * 0.6, x - h * 0.14, base), rect(x + h * 0.14, top + h * 0.6, x + h * 0.26, base))
        S(cv, m, col, bv=h * 0.08, gl=0.3, sh=0.25, ol=0.45)


@wonder('classical', 'country', tod='day', horizon=0.70, ground='#c8b484', people='none', clouds=0.1)
def hz_ruwanwelisaya(cv):
    cv.over(vgrad('#163e94', '#8ab8e4', 0.0, 0.70), band(-1, 0.70))
    if not ICON:
        K.hills(cv, 0.70, '#7a9a6a', 0.02)
        for x in (XL + 0.05, -0.10, 0.02, 0.98, 1.10, XR - 0.05):
            palm_tree(cv, x, 0.74, 0.24 + 0.06 * abs(math.sin(x * 9)), lean=0.02 * math.sin(x * 7), col='#3a8a3a')
    court = band(0.80, 1.02)
    cv.over(vgrad('#e8dcc0', '#c0ae88', 0.80, 1.0), court)
    if not ICON:
        cv.over('#a8987a', lines([((XL, y), (XR, y)) for y in (0.86, 0.93)] + [((x, 0.80), (x + (x - 0.5) * 0.3, 1.02)) for x in np.arange(XL, XR, 0.08)], 0.002) * court * 0.4)
    cx = 0.50
    base = 0.90 if ICON else 0.80
    s = 0.95 if ICON else 0.86
    _elephant_wall(cv, cx - 0.48 * s, cx + 0.48 * s, base - 0.07 * s, base)
    y = base - 0.07 * s
    for i in range(3):                                                   # the three basal rings
        ww = (0.42 - 0.025 * i) * s
        S(cv, rect(cx - ww, y - 0.025 * s, cx + ww, y), vgrad('#ffffff', '#d0ccc4', y - 0.025 * s, y), bv=0.004, gl=0.4, sh=0.3)
        y -= 0.025 * s
    rx, ry = 0.36 * s, 0.34 * s                                          # the bubble dome
    dome = ell(cx, y + ry * 0.12, rx, ry * 1.12) * band(-9, y)
    S(cv, dome, rgrad(cx - rx * 0.4, y - ry * 0.7, rx * 1.8, '#ffffff', '#b8bcc8'), bv=rx * 0.18, gl=0.7, sh=0.35)
    top = y - ry * 1.0
    S(cv, rect(cx - 0.065 * s, top - 0.07 * s, cx + 0.065 * s, top + 0.01), hgrad('#ffffff', '#c8c4c0', cx - 0.065 * s, cx + 0.065 * s), bv=0.006, gl=0.4, sh=0.3)   # the square chamber
    D(cv, rect(cx - 0.07 * s, top - 0.075 * s, cx + 0.07 * s, top - 0.062 * s), '#e8e4dc')
    y2 = top - 0.075 * s
    S(cv, rect(cx - 0.035 * s, y2 - 0.035 * s, cx + 0.035 * s, y2), '#f2f0ea', bv=0.004, gl=0.4, sh=0.3)
    y2 -= 0.035 * s
    sp = poly([(cx - 0.035 * s, y2), (cx - 0.006 * s, y2 - 0.24 * s), (cx + 0.006 * s, y2 - 0.24 * s), (cx + 0.035 * s, y2)])
    S(cv, sp, hgrad('#fff0b0', '#b8862a', cx - 0.035 * s, cx + 0.035 * s), bv=0.006, gl=0.8, sh=0.3)
    cv.over('#a87a20', lines([((cx - 0.03 * s * (1 - t), y2 - 0.30 * s * t), (cx + 0.03 * s * (1 - t), y2 - 0.24 * s * t)) for t in np.linspace(0.05, 0.5, 7)], mw(0.006, 0.002)) * sp * 0.7)
    glowdot(cv, cx, y2 - 0.25 * s, mw(0.016, 0.006), '#fffbe8', 0.9)
    if not ICON:
        for i, (x, d) in enumerate(((0.06, 1), (0.14, 1), (0.22, 1), (0.80, -1), (0.88, -1), (0.96, -1), (1.06, -1), (-0.06, 1))):
            P = figure(cv, x, 0.94 + 0.02 * (i % 2), 0.15, d=d, pose='offer' if i % 3 == 0 else 'walk', coat='#f6f4ee', robe='#f6f4ee', skin=SKINS[2 + i % 3], hat='hair')
            hx, hy = P['a1'][1]
            S(cv, union(ell(hx, hy - 0.010, 0.010, 0.012), ell(hx - 0.008, hy - 0.004, 0.007, 0.006), ell(hx + 0.008, hy - 0.004, 0.007, 0.006)), '#f08ab0', bv=0.003, gl=0.4, sh=0.1, ol=0.4)


def _gorgan_splash(cv):
    pass


def _gorgan_scene(cv):
    """The splash: the red-brick wall running away across the plain, a fort against its south face at intervals,
    the water-filled ditch along its north side; the open steppe beyond, the farmland of Gorgan in front."""
    rng = cv.rng
    hz = 0.40
    cv.over(vgrad('#c8b47a', '#d4bc7c', hz, 0.70), band(hz, 1.02))            # the steppe, north of the wall
    cv.over('#b8a878', blur(band(hz, hz + 0.012), 0.006) * 0.8)
    pts = path_pts([(XL, 0.90), (0.06, 0.82), (0.40, 0.70), (0.74, 0.61), (1.04, 0.55), (XR, 0.52)], 90)
    depth = lambda y: max(0.0, min(1.0, (y - 0.50) / 0.40))
    for _ in range(160):
        x, y = XL + (XR - XL) * rng.random(), hz + 0.02 + 0.24 * rng.random() ** 1.4
        cv.over('#a8955a', ell(x, y, 0.004 + 0.012 * depth(y + 0.25), 0.002 + 0.004 * depth(y + 0.25)) * 0.7)
    for (x, y) in ((0.30, 0.47), (0.36, 0.475), (0.33, 0.465), (0.86, 0.45), (0.90, 0.452)):   # horses grazing far out
        cv.over('#5a4030', union(ell(x, y, 0.010, 0.004), rect(x - 0.008, y, x - 0.006, y + 0.006), rect(x + 0.006, y, x + 0.008, y + 0.006), ell(x + 0.011, y - 0.003, 0.004, 0.003)) * 0.8)
    can = [(x, y - 0.012 - 0.05 * depth(y)) for (x, y) in pts]               # the ditch on the north side
    cw = [0.006 + 0.05 * depth(y) for (x, y) in pts]
    S(cv, union(*[line([can[i], can[i + 1]], cw[i]) for i in range(len(can) - 1)]), vgrad('#7aa0b8', '#4a7a98', 0.5, 1.0), bv=0.003, gl=0.6, sh=0.0, ol=0.35)
    south = poly(pts + [(XR, 1.04), (XL, 1.04)])
    VP = (1.70, 0.44)
    cols = ['#7aa84a', '#9aba58', '#c8c068', '#6a9a40', '#b0b858', '#88b050']
    ys = np.linspace(0.40, 3.2, 15)
    for k in range(len(ys) - 1):                                          # strips of farmland running to the east
        strip = poly([VP, (XL - 0.6, ys[k]), (XL - 0.6, ys[k + 1])]) * south
        cv.over(cols[k % len(cols)], strip)
        cv.over(darken(cols[k % len(cols)], 0.2), lines([(VP, (XL - 0.6, ys[k] + (ys[k + 1] - ys[k]) * t)) for t in np.linspace(0.1, 0.9, 6)], mw(0.004, 0.0012)) * strip * 0.4)
    cv.over('#5a7a34', lines([(VP, (XL - 0.6, y)) for y in ys], mw(0.008, 0.002)) * south * 0.6)
    for (x, s) in ((-0.16, 0.10), (0.20, 0.06), (0.98, 0.04)):              # field-side trees
        S(cv, blobm(x, 0.97 - s * 1.2 if x < 0 else 0.86 - s * 0.6, s * 0.45, s * 0.55, rng, 0.3, 9), '#3a6a2a', bv=0.01, gl=0.2, sh=0.3, ol=0.4)
    brick_wall(cv, pts, 0.060, 0.008, 0.105, 0.010, col='#b0482c')
    for f in (0.10, 0.40, 0.66, 0.85):                                     # forts against the south face, at intervals
        i = int(len(pts) * f)
        fx, fy = pts[i]
        d = depth(fy)
        w, h = 0.04 + 0.22 * d, 0.02 + 0.10 * d
        square_fort(cv, fx + w * 0.1, fy + 0.012 + h * 1.3 + 0.10 * d, w, h)
    for (x, b_, s) in ((0.56, 0.80, 0.07), (0.64, 0.78, 0.06)):
        kiln(cv, x, b_, s)
    for (x, b_, s) in ((1.04, 0.96, 0.24), (1.18, 0.93, 0.22)):
        mounted(cv, x, b_, s, mount='horse', d=-1, mcol='#7a5034', coat='#6a3a2a', head='helmet', headc='#9aa0a8', weapon_='lance')


@wonder('classical', 'steppe', tod='day', horizon=0.40, ground='#8aa858', people='none', clouds=0.3, splash=_gorgan_splash)
def hz_great_wall_of_gorgan(cv):
    if not ICON:
        _gorgan_scene(cv)
        return
    K.mountains(cv, 0.41, '#5a7a5a', n=4 if ICON else 7, height=0.12, snow=False)
    rng = cv.rng
    for x in np.arange(XL if not ICON else -0.05, XR if not ICON else 1.05, 0.03):
        r = 0.02 + 0.012 * rng.random()
        S(cv, ell(x, 0.40 - 0.02 * rng.random(), r, r * 0.8), '#3a5a34', bv=0.004, gl=0.15, sh=0.0, ol=0.3)
    pl = band(0.40, 1.02)
    cv.over(vgrad('#9ab868', '#6a9a40', 0.40, 1.0), pl)
    tex(cv, pl, 0.2, 40)
    if ICON:
        pts = path_pts([(0.02, 0.98), (0.30, 0.80), (0.42, 0.64), (0.70, 0.56), (0.80, 0.48), (1.02, 0.44)], 40)
        w0, w1, h0, h1 = 0.10, 0.014, 0.13, 0.016
        sea = poly([(-0.05, 0.40), (0.30, 0.40), (0.20, 0.46), (-0.05, 0.50)])
        water(cv, sea, '#8a9aa4', '#6a7a84', 0.40, 0.50, n=3, a=0.3)
    else:
        pts = path_pts([(-0.30, 0.98), (0.04, 0.90), (0.22, 0.74), (0.50, 0.68), (0.66, 0.58), (0.92, 0.54), (1.10, 0.47), (1.32, 0.44)], 80)
        w0, w1, h0, h1 = 0.07, 0.010, 0.09, 0.012
    can = [(x + 0.03 + 0.02 * (1 - i / len(pts)), y + 0.02 + 0.04 * (1 - i / len(pts))) for i, (x, y) in enumerate(pts)]
    S(cv, ribbon(can, w0 * 0.6, w1 * 0.6), vgrad('#8ac0e0', '#3a7aa8', 0.4, 1.0), bv=0.003, gl=0.6, sh=0.0, ol=0.35)
    brick_wall(cv, pts, w0, w1, h0, h1, col='#b0482c')
    i = int(len(pts) * (0.42 if ICON else 0.36))
    fx, fy = pts[i]
    square_fort(cv, fx + (0.0 if ICON else 0.02), fy + (0.12 if ICON else 0.12), 0.26 if ICON else 0.22, 0.13 if ICON else 0.10)


def _copan_splash(cv):
    S(cv, union(rect(0.04, 0.68, 0.11, 0.97), ell(0.075, 0.68, 0.035, 0.02)), hgrad('#b0bca8', '#6a7a64', 0.04, 0.11), bv=0.01, gl=0.2, sh=0.35, ol=0.5)   # Stela M
    cv.over('#4a5a44', lines([((0.05, 0.72 + 0.03 * k), (0.10, 0.72 + 0.03 * k)) for k in range(8)], 0.003) * 0.6)
    S(cv, ell(0.20, 0.95, 0.06, 0.025), '#8a9a84', bv=0.008, gl=0.2, sh=0.35)
    S(cv, rect(0.14, 0.92, 0.26, 0.95), '#9aaa94', bv=0.006, gl=0.2, sh=0.3)
    for (x, y, d) in ((-0.10, 0.30, 1), (1.12, 0.26, -1), (1.02, 0.36, -1)):
        macaw(cv, x, y, 0.08, d=d)


@wonder('medieval', 'forest', tod='day', horizon=0.40, ground='#5a8a3a', people='none', clouds=0.3, splash=_copan_splash)
def hz_hieroglyphic_stairway(cv):
    rng = cv.rng
    STN = '#9aa892'
    jungle(cv, XL, XR, 0.46, 0.20, rng)
    plaza = band(0.86, 1.02) if ICON else band(0.88, 1.02)
    cv.over(vgrad('#8ab060', '#5a8a3a', 0.86, 1.0), plaza)
    base = 0.98 if ICON else 0.90
    top = 0.12 if ICON else 0.14
    bw, tw = (0.86, 0.40) if ICON else (0.62, 0.30)
    if not ICON:
        S(cv, poly([(0.5 - 0.62, base), (0.5 - 0.34, top + 0.06), (0.5 + 0.34, top + 0.06), (0.5 + 0.62, base)]), vgrad('#8a9a80', '#5a6a54', top, base), bv=0.01, gl=0.15, sh=0.35)
        tex(cv, poly([(0.5 - 0.62, base), (0.5 - 0.34, top + 0.06), (0.5 + 0.34, top + 0.06), (0.5 + 0.62, base)]), 0.3, 30)
    S(cv, rect(0.5 - tw * 0.55, top - 0.07, 0.5 + tw * 0.55, top + 0.01), vgrad('#a8b8a0', '#7a8a74', top - 0.07, top), bv=0.006, gl=0.2, sh=0.3)
    D(cv, rect(0.5 - tw * 0.12, top - 0.05, 0.5 + tw * 0.12, top + 0.01), '#2a2a22', depth=-1)
    for k in (-1, 1):                                                    # balustrades
        S(cv, poly([(0.5 + k * bw / 2, base), (0.5 + k * (bw / 2 + 0.05), base), (0.5 + k * (tw / 2 + 0.03), top), (0.5 + k * tw / 2, top)]), darken(STN, 0.1), bv=0.006, gl=0.2, sh=0.3)
    n = 13 if ICON else 18
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        y0, y1 = base - (base - top) * t0, base - (base - top) * t1
        w0, w1 = bw + (tw - bw) * t0, bw + (tw - bw) * t1
        tread = rect(0.5 - w1 / 2, y1, 0.5 + w1 / 2, y1 + (y0 - y1) * 0.22)
        riser = rect(0.5 - w0 / 2, y1 + (y0 - y1) * 0.22, 0.5 + w0 / 2, y0)
        S(cv, riser, vgrad(STN, darken(STN, 0.18), y1, y0), bv=0.002, gl=0.1, sh=0.15, ol=0.3)
        glyph_rows(cv, riser, 0.5 - w0 / 2 + 0.006, 0.5 + w0 / 2 - 0.006, y1 + (y0 - y1) * 0.26, y0 - (y0 - y1) * 0.06, 1, STN, '#3a4636')
        S(cv, tread, lighten(STN, 0.12), bv=0.002, gl=0.3, sh=0.0, ol=0.3)
    for t in ((0.22, 0.42, 0.66) if ICON else (0.12, 0.30, 0.48, 0.66, 0.84)):
        y = base - (base - top) * t
        seated_ruler(cv, 0.5, y, (0.13 if ICON else 0.09) * (1 - 0.35 * t))
    if ICON:
        macaw(cv, 0.86, 0.36, 0.12, d=-1)


def _qarawiyyin_splash(cv):
    circle = [(0.30, 1), (0.40, 1), (0.62, -1), (0.72, -1), (0.36, 1), (0.66, -1)]
    for i, (x, d) in enumerate(circle):
        P = figure(cv, x, 0.94 + (0.03 if i >= 4 else 0.0), 0.17, d=d, pose='sit', coat=('#e8dcc8', '#8a6a4a', '#d8ccb4', '#6a5a4a', '#c8b090', '#e0d4bc')[i],
                   robe=('#e8dcc8', '#8a6a4a', '#d8ccb4', '#6a5a4a', '#c8b090', '#e0d4bc')[i], skin=SKINS[2 + i % 2], hat='hood', hatc=('#e8dcc8', '#8a6a4a', '#d8ccb4', '#6a5a4a', '#c8b090', '#e0d4bc')[i])
        hx, hy = P['a1'][1]
        book(cv, hx + d * 0.01, hy, 0.03, cover='#6a2a1a', open_=True)
    figure(cv, 0.51, 0.90, 0.21, d=1, pose='sit', coat='#f4f0e8', robe='#f4f0e8', skin=SKINS[2], hat='turban', hatc='#f8f6f0')
    book(cv, 0.53, 0.83, 0.05, cover='#2a5a3a', open_=True)


@wonder('medieval', 'town', tod='day', horizon=0.34, ground='#d8ccb0', people='none', clouds=0.1, splash=_qarawiyyin_splash)
def hz_al_qarawiyyin(cv):
    WH = '#f2ece0'
    GR = '#2a8a5a'
    if not ICON:                                                         # the old walled city climbing behind
        rng = cv.rng
        x = XL
        while x < XR:
            w = 0.05 + 0.05 * rng.random()
            y = 0.30 + 0.05 * rng.random()
            S(cv, rect(x, y, x + w, 0.44), mix('#e8dcc4', '#c8b48a', rng.random()), bv=0.003, gl=0.1, sh=0.2, ol=0.35)
            D(cv, rect(x + w * 0.3, y + 0.02, x + w * 0.42, y + 0.04), '#5a4a3a', depth=-1)
            x += w + 0.002
    floor = band(0.72, 1.02)
    cv.over(vgrad('#f4f0e8', '#c8c0b0', 0.72, 1.0), floor)
    cv.over('#2a5a6a', lines([((XL, y), (XR, y)) for y in np.arange(0.76, 1.0, 0.05)] + [((x, 0.72), (x + (x - 0.5) * 0.4, 1.02)) for x in np.arange(XL, XR, 0.07)], mw(0.006, 0.002)) * floor * 0.25)
    x0, x1 = (0.06, 0.94) if ICON else (XL, XR)
    eave = 0.44 if ICON else 0.42
    tile_roof(cv, x0, x1, eave, 0.12 if ICON else 0.08, col=GR)
    wall = rect(x0, eave, x1, 0.74)
    S(cv, wall, vgrad('#f8f4ec', '#d8d0c0', eave, 0.74), bv=0.006, gl=0.2, sh=0.3)
    n = 3 if ICON else 13
    g = (x1 - x0) / n
    holes = Z()
    for i in range(n):
        cx = x0 + g * (i + 0.5)
        holes = union(holes, horseshoe(cx, 0.56 if ICON else 0.55, g * 0.62, 0.74))
        cv.over('#c8b8a0', ring(cx, 0.56 if ICON else 0.55, g * 0.36, g * 0.37, mw(0.010, 0.003)) * 0.7)
    D(cv, holes, '#3a2a22', depth=-1)
    cv.over('#7a4a2a', rect(x0, eave, x1, eave + 0.02))
    if ICON:
        square_minaret(cv, 0.78, 0.44, 0.26, 0.13, col=WH, trim=GR)
        S(cv, ell(0.42, 0.86, 0.18, 0.05), '#e8e4dc', bv=0.01, gl=0.4, sh=0.35)
        D(cv, ell(0.42, 0.85, 0.14, 0.03), '#5aa8c8')
        S(cv, rect(0.41, 0.76, 0.43, 0.85), '#e8e4dc', bv=0.004, gl=0.4, sh=0.2)
        cv.add('#ffffff', line([(0.42, 0.76), (0.42, 0.72)], 0.008) * 0.6)
    else:
        square_minaret(cv, -0.08, 0.42, 0.28, 0.11, col=WH, trim=GR)
        pavilion(cv, 1.08, 0.86, 0.16, 0.20, roof=GR)
        S(cv, ell(1.08, 0.88, 0.07, 0.02), '#e8e4dc', bv=0.006, gl=0.4, sh=0.3)


def _templo_splash(cv):
    for (x, y, d, p) in ((-0.16, 0.62, 1, 2), (1.16, 0.60, -1, 1), (1.04, 0.66, -1, 2)):
        canoe(cv, x, y, 0.10, d=d, people=p)
    for x in (-0.20, -0.04, 1.06, 1.20):
        house(cv, x, 0.56, 0.08, 0.04, wall='#efe8d8', roof='flat', windows=None, door=True)


@wonder('medieval', 'river', tod='day', horizon=0.42, ground='#d8ccb0', people='none', clouds=0.2, splash=_templo_splash)
def hz_templo_mayor(cv):
    K.mountains(cv, 0.44, '#8a90a8', n=2 if ICON else 3, height=0.22 if ICON else 0.24, snow=True)
    lake = band(0.42, 0.58)
    water(cv, lake, '#b8c8d4', '#8aa0b0', 0.42, 0.58, n=5, a=0.35)
    if not ICON:
        cv.over('#8aa0b0', band(0.58, 0.64))
        S(cv, rect(XL, 0.60, XR, 0.66), '#d8ccb0', bv=0.0, gl=0.0, sh=0.0, ol=0.0)
        wallm = rect(XL, 0.66, XR, 0.72)                                 # the serpent wall of the precinct
        S(cv, wallm, vgrad('#efe8d8', '#c8bca4', 0.66, 0.72), bv=0.004, gl=0.2, sh=0.3)
        cv.over('#4a7a4a', union(*[ell(x, 0.69, 0.012, 0.015) for x in np.arange(XL + 0.02, XR, 0.05)]) * 0.8)
    plaza = band(0.58 if ICON else 0.72, 1.02)
    cv.over(vgrad('#e8e0cc', '#c8bca0', 0.58, 1.0), plaza)
    cx, base = 0.50, (0.96 if ICON else 0.92)
    W, H = (0.88, 0.50) if ICON else (0.84, 0.50)
    step_pyramid(cv, cx, base, W, H, 4, LIME, top_w=W * 0.62)
    top = base - H
    for k in (-1, 1):                                                    # the twin stairways
        sx = cx + k * W * 0.15
        sw0, sw1 = W * 0.22, W * 0.17
        st = poly([(sx - sw0 / 2, base), (sx - sw1 / 2, top), (sx + sw1 / 2, top), (sx + sw0 / 2, base)])
        S(cv, st, vgrad('#f4f0e6', '#c8bca4', top, base), bv=0.004, gl=0.2, sh=0.3)
        cv.over('#9a8a70', lines([((sx - sw0 / 2, y), (sx + sw0 / 2, y)) for y in np.arange(top + 0.02, base, 0.022 if ICON else 0.016)], mw(0.006, 0.0018)) * st * 0.7)
        for e in (-1, 1):
            S(cv, line([(sx + e * sw0 / 2, base), (sx + e * sw1 / 2, top)], mw(0.022, 0.009)), '#d8ccb0', bv=0.004, gl=0.3, sh=0.25)
        for e in (-1, 1):
            serpent_head(cv, sx + e * sw0 / 2, base + 0.005, 0.05 if ICON else 0.035, d=e)
    twin_shrine(cv, cx - W * 0.15, top, W * 0.24, 0.22 if ICON else 0.18, '#2a7ab8')
    twin_shrine(cv, cx + W * 0.15, top, W * 0.24, 0.22 if ICON else 0.18, '#b83a2a')


def drum_ring(cx, y, rx, ry, th):
    """A horizontal band round a drum seen from a little above: the front half of an ellipse, th thick."""
    us = np.linspace(-1, 1, 41)
    top = [(cx + rx * u, y + ry * math.sqrt(max(0.0, 1 - u * u))) for u in us]
    return poly(top + [(x, yy + th) for (x, yy) in top[::-1]])


def round_observatory(cv, cx, base, rx, h, ry, cut=None):
    """The observatory as reconstructed: a three-storey round drum faced with glazed tilework, tiers of arched
    niches between turquoise bands. cut = (x0, x1, y0): the front left opened (a cutaway) from x0 to x1 below y0."""
    top = base - h
    body = union(rect(cx - rx, top, cx + rx, base), ell(cx, base, rx, ry) * band(base, 9))
    S(cv, body, hgrad('#f4dcae', '#9a6a48', cx - rx, cx + rx), bv=0.008, gl=0.3, sh=0.4)
    cv.over('#3a2418', blur(rect(cx + rx * 0.35, top - 0.1, cx + rx * 1.3, base + 0.1), 0.08) * body * 0.45)
    for k in range(3):                                                    # the three storeys of niches
        y0, y1 = top + h * k / 3, top + h * (k + 1) / 3
        for th in np.radians(np.arange(-78, 79, 13)):
            x = cx + rx * math.sin(th)
            dy = ry * math.cos(th)
            w = rx * 0.07 * math.cos(th) ** 0.8
            S(cv, rarch(x, y0 + h * 0.07 + w * 1.3 + dy, w * 1.3, y1 - 0.008 + dy), '#2a8aa0', bv=0.003, gl=0.5, sh=0.1, ol=0.3)
            D(cv, rarch(x, y0 + h * 0.07 + w * 1.25 + dy, w, y1 - 0.014 + dy), '#2a2030', depth=-1)
        ring_ = drum_ring(cx, y0, rx, ry, h * 0.06)
        cv.over('#1a5a9a', ring_)
        cv.over('#3ab0c0', union(*[regpoly(cx + rx * math.sin(t), y0 + ry * math.cos(t) + h * 0.03, h * 0.018 * math.cos(t) + 0.002, 4, 45) for t in np.radians(np.arange(-84, 85, 7))]) * ring_)
    S(cv, ell(cx, top, rx, ry), vgrad('#e8cc98', '#c8a070', top - ry, top + ry), bv=0.004, gl=0.3, sh=0.2)   # the roof
    S(cv, drum_ring(cx, top - 0.012, rx, ry, 0.016), '#d8b888', bv=0.003, gl=0.3, sh=0.2)
    if cut:
        x0, x1, yc = cut
        cm = rect(x0, yc, x1, base + ry * 2) * body
        cv.over(vgrad('#6a5040', '#2e2018', yc, base), cm)
        cv.add('#ffd8a0', blur(ell(x0 + (x1 - x0) * 0.3, base - 0.05, (x1 - x0) * 0.5, 0.12), 0.05) * cm * 0.12)
        cv.over('#8a6444', lines([((x, yc), (x, base)) for x in np.arange(x0 + 0.04, x1, 0.06)], mw(0.006, 0.002)) * cm * 0.5)
        for k in (1, 2):
            y = top + h * k / 3
            if y > yc:
                S(cv, rect(x0, y - 0.006, x1, y + 0.006) * body, '#c8a070', bv=0.002, gl=0.3, sh=0.3)
        S(cv, rect(x1 - 0.012, yc, x1, base) * body, '#b88a5a', bv=0.003, gl=0.3, sh=0.3)
        S(cv, rect(x0, yc - 0.008, x1, yc + 0.004) * body, '#d8b888', bv=0.003, gl=0.3, sh=0.3)
    return body


def _ulugh_splash(cv):
    for (x, b_, r) in ((-0.20, 0.56, 0.045), (-0.10, 0.57, 0.03), (1.15, 0.55, 0.04), (1.24, 0.56, 0.028)):   # Samarkand's domes in haze
        S(cv, rect(x - r * 0.9, b_, x + r * 0.9, b_ + 0.05), '#c8aa88', bv=0.003, sh=0.2)
        S(cv, ell(x, b_, r, r * 1.25) * band(-9, b_), '#4aa0b0', bv=0.006, gl=0.6, sh=0.2)
    for (x, d, c) in ((-0.16, 1, '#5a3a6a'), (-0.04, 1, '#2a5a5a')):
        figure(cv, x, 0.61, 0.13, d=d, pose='point' if c == '#2a5a5a' else 'stand', coat=c, robe=darken(c, 0.1), skin=SKINS[2], hat='turban', hatc='#f2ece0')


@wonder('medieval', 'country', tod='day', horizon=0.60, ground='#a88a64', people='none', clouds=0.15, splash=_ulugh_splash)
def hz_ulugh_beg_observatory(cv):
    """A true section through the observatory on its hill in Samarkand's late light: ground and drum both cut, the
    Fakhri sextant's paired marble rails lying in a trench between rock walls that descends from inside the
    building to the lower left, the arc's top rising inside the opened drum under a slit of light in the roof."""
    gy = 0.62 if ICON else 0.60
    cv.over(vgrad('#4a7ac0', '#f4d49a', 0.0, gy), band(-1, gy))
    cv.add('#fff0c0', blur(ell(-0.1 if not ICON else 0.0, gy - 0.05, 0.3, 0.12), 0.08) * 0.3)
    sec = band(gy, 1.02)                                                   # the hill in section
    cv.over(vgrad('#8a6446', '#3a281c', gy, 1.0), sec)
    cv.over('#7a5a40', union(*[curve([(XL, gy + d), (0.3, gy + d + 0.015), (0.8, gy + d - 0.01), (XR, gy + d + 0.01)], mw(0.006, 0.002)) for d in (0.08, 0.17, 0.27, 0.36)]) * 0.5)
    S(cv, rect(XL, gy - 0.008, XR, gy + 0.006), '#c8a878', bv=0.003, gl=0.3, sh=0.3)
    if ICON:
        cx, rx, h, ry = 0.56, 0.42, 0.34, 0.045
        C, R, a0, w = (0.26, 0.30), 0.62, 3, 0.045
        cut = (0.60, 0.96, gy - h * 0.90)
    else:
        cx, rx, h, ry = 0.56, 0.48, 0.42, 0.05
        C, R, a0, w = (0.20, 0.21), 0.72, 4, 0.036
        cut = (0.62, 1.01, gy - h * 0.90)
    top = gy - h
    round_observatory(cv, cx, gy, rx, h, ry, cut=cut)
    # the section continues below the drum: a trench between two rock walls, the arc lying in it
    trench = arc(C[0], C[1], R, R, a0, 93, w * 3.4)
    S(cv, trench, vgrad('#3a2c22', '#1e1612', C[1], C[1] + R), bv=0.0, gl=0.0, sh=0.5, ol=0.4, depth=-1)
    for k in (-1, 1):                                                     # the two rock walls of the trench
        rr = R + k * w * 1.75
        S(cv, arc(C[0], C[1], rr, rr, a0, 93, w * 0.55), vgrad('#c8b494', '#8a765c', C[1], C[1] + R), bv=w * 0.12, gl=0.3, sh=0.4, ol=0.55)
    joints = []
    for t in np.linspace(a0, 92, 30):
        aa = math.radians(t)
        for k in (-1, 1):
            r0, r1 = R + k * w * 1.5, R + k * w * 2.0
            joints.append(((C[0] + math.cos(aa) * r0, C[1] + math.sin(aa) * r0), (C[0] + math.cos(aa) * r1, C[1] + math.sin(aa) * r1)))
    cv.over('#5a4a38', lines(joints, mw(0.005, 0.0015)) * 0.6)
    meridian_arc(cv, C[0], C[1], R, a0, 90, w, ticks=60)
    xs = C[0] + math.cos(math.radians(a0)) * R                             # the slit of light in the roof over the arc's top
    ys = C[1] + math.sin(math.radians(a0)) * R
    S(cv, poly([(xs - 0.022, top - ry * 0.6), (xs + 0.022, top - ry * 0.6), (xs + 0.018, top + ry * 1.1), (xs - 0.018, top + ry * 1.1)]), '#fff6d8', bv=0.003, gl=0.9, sh=0.0, ol=0.5)
    cv.add('#fff0c0', blur(poly([(xs - 0.018, top + ry), (xs + 0.018, top + ry), (xs + 0.07, gy), (xs - 0.07, gy)]), 0.02) * 0.4)
    cv.add('#fff0c0', blur(rect(XL, 0.0, XR, gy), 0.1) * 0.05)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_zp', procs=4)
