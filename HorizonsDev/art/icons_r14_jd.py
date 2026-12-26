"""Round 14 "Cavalcade" - thread JD "the Deed" (land records, notaries, cadastre): 7 technology icons, 10 building
icons, 2 World Wonders (Cadastre of Orange, Napoleonic Cadastre) and the capstone Land Registry Court (icon + splash)
of content/r14/staging/JD/_work/art_JD.tsv. Painter r14-art-t3, 2026-12-06.

Maps, registers and deeds are objects: ruled dashes and coloured parcels, never letters or digits; seals are plain
wax discs. The Cadastre of Orange is drawn as its marble fragments look (a grid of centuriae on white marble, the
broken edges); its splash sets the slabs on a portico wall beside the great stage wall of the theatre of Orange.

    python icons_r14_jd.py [ids] --procs 4                                                         -> out/r14_jd/icon
    $env:PAINT_MODE='splash'; python icons_r14_jd.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_jd/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r8_units_a import lightpool, bez3                                    # noqa: F401
from icons_r11_wm import figure, blobm, tex, specks, table                      # noqa: F401
from icons_r11_rl import ruled                                                  # noqa: F401
from icons_r9_charter import seal as wax                                        # noqa: F401
from icons_r11_jb import pigeonholes                                            # noqa: F401
from icons_r11_pa import arcade, rarch                                          # noqa: F401
from icons_r11_le import tome                                                   # noqa: F401
from icons_r11_ea import window_lit                                             # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05

PAPER = '#f2e8cc'
INK = '#4a3a2a'
FIELDS = ('#a8c878', '#c8d890', '#e0d088', '#98b868', '#d8c078', '#b8d088')
PLAN = ('#c8dca0', '#e8e0b0', '#d8e8b8', '#f0d8c0', '#c0d8a8')


# ===================================================================================== helpers
def bil(Q, u, v):
    """Point (u, v) in 0..1 of the quad Q = (tl, tr, br, bl)."""
    (a, b), (c, d), (e, f), (g, h) = Q
    tx, ty = a + (c - a) * u, b + (d - b) * u
    bx, by = g + (e - g) * u, h + (f - h) * u
    return (tx + (bx - tx) * v, ty + (by - ty) * v)


def quad(Q):
    return poly(list(Q))


def parcels(cv, Q, nx, ny, cols, seed=1, jit=0.28, ink=INK, a=0.8, lw=None, hi=None, hic='#ffd040', skip=None):
    """A map of parcels inside quad Q: a jittered grid of nx x ny cells, coloured from cols, edged in ink.
    hi = (i, j) cell to highlight; skip(i, j) -> True leaves a cell blank (a half-drawn plan)."""
    rng = np.random.default_rng(seed)
    U = np.linspace(0, 1, nx + 1)
    V = np.linspace(0, 1, ny + 1)
    G = [[(u + (rng.uniform(-jit, jit) / nx if 0 < i < nx else 0), v + (rng.uniform(-jit, jit) / ny if 0 < j < ny else 0))
          for i, u in enumerate(U)] for j, v in enumerate(V)]
    P = [[bil(Q, *G[j][i]) for i in range(nx + 1)] for j in range(ny + 1)]
    segs = []
    for j in range(ny):
        for i in range(nx):
            q = [P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]]
            if skip and skip(i, j):
                continue
            cv.over(cols[int(rng.integers(len(cols)))], poly(q) * 0.9)
            segs += [(q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])]
    cv.over(ink, lines(segs, lw or mw(0.006, 0.0022)) * a)
    if hi:
        i, j = hi
        q = poly([P[j][i], P[j][i + 1], P[j + 1][i + 1], P[j + 1][i]])
        cv.glow(q, hic, 0.02, 0.6)
        cv.over(hic, q * 0.85)
    return P


def river(cv, Q, uv, w, col='#6a9ad0', edge=None):
    pts = bez3(*[bil(Q, *p) for p in uv], n=30) if len(uv) == 4 else [bil(Q, *p) for p in uv]
    m = line(pts, w)
    cv.over(col, m)
    if edge:
        cv.over(edge, sub(line(pts, w + mw(0.008, 0.003)), m) * 0.7)
    return m


def sheet(cv, Q, col=PAPER, sh=0.35, bv=0.006):
    S(cv, quad(Q), vgrad(lighten(col, 0.06), darken(col, 0.06), min(p[1] for p in Q), max(p[1] for p in Q)), bv=bv, gl=0.2, sh=sh, ol=0.45)
    return quad(Q)


def dashes(cv, Q, u0, u1, v0, v1, n, col=INK, a=0.6, w=None):
    """Ruled 'writing' inside quad Q: n rows of broken dashes from u0..u1 at v0..v1 (no letters)."""
    segs = []
    for k in range(n):
        v = v0 + (v1 - v0) * (k + 0.5) / n
        u = u0
        i = 0
        while u < u1:
            L = (u1 - u0) * (0.10 + 0.13 * (((k * 5 + i * 3) % 5) / 4))
            segs.append((bil(Q, u, v), bil(Q, min(u1, u + L), v)))
            u += L + (u1 - u0) * 0.05
            i += 1
    cv.over(col, lines(segs, w or mw(0.007, 0.0026)) * a)


def tripod(cv, x, top, base, spread, col='#8a6a3a', w=None):
    w = w or mw(0.018, 0.008)
    for dx in (-spread, spread * 0.15, spread):
        thin(cv, line([(x, top), (x + dx, base)], w), col if dx != spread * 0.15 else darken(col, 0.25), sh=0.2)


def plane_table(cv, x, top, base, s, paper=PAPER, plan=True, seed=3, half=False):
    """A surveyor's plane table: tripod, a board seen from above at an angle, a pinned sheet, a brass alidade."""
    tripod(cv, x, top + s * 0.06, base, s * 0.42)
    Q = ((x - s * 0.46, top - s * 0.05), (x + s * 0.40, top - s * 0.13), (x + s * 0.52, top + s * 0.06), (x - s * 0.36, top + s * 0.14))
    S(cv, poly([Q[3], Q[2], (Q[2][0], Q[2][1] + s * 0.04), (Q[3][0], Q[3][1] + s * 0.04)]), '#5a3a1e', bv=0.004, sh=0.3)
    S(cv, quad(Q), '#8a5a2e', bv=0.006, gl=0.3, sh=0.35)
    P = tuple(bil(Q, u, v) for u, v in ((0.07, 0.10), (0.93, 0.10), (0.93, 0.90), (0.07, 0.90)))
    sheet(cv, P, paper, sh=0.1)
    if plan:
        parcels(cv, P, 4, 3, PLAN, seed=seed, skip=(lambda i, j: i >= 2 and j + i > 3) if half else None)
        if half:
            cv.over(INK, lines([(bil(P, 0.5 + 0.1 * k, 0.2), bil(P, 0.62 + 0.12 * k, 0.85)) for k in range(3)], mw(0.006, 0.002)) * 0.5)
    for (u, v) in ((0.12, 0.16), (0.88, 0.16), (0.88, 0.84), (0.12, 0.84)):
        px, py = bil(P, u, v)
        cv.over('#3a3a3a', ell(px, py, s * 0.012))
    a, b = bil(P, 0.18, 0.70), bil(P, 0.86, 0.30)
    S(cv, line([a, b], s * 0.045), BRASS, bv=0.006, gl=0.7, sh=0.35)
    for p in (a, b):
        S(cv, rect(p[0] - s * 0.012, p[1] - s * 0.11, p[0] + s * 0.012, p[1]), '#c8a040', bv=0.004, gl=0.6, sh=0.3)
    return Q


def theodolite(cv, x, base, s, body='#e8c030'):
    """A mid-century theodolite on a wooden tripod: yellow standard, telescope, levelling head."""
    top = base - s * 0.62
    tripod(cv, x, top, base, s * 0.30, col='#9a6a3a')
    S(cv, rect(x - s * 0.10, top - s * 0.03, x + s * 0.10, top + s * 0.02), '#3a3a40', bv=0.004, gl=0.4, sh=0.3)
    S(cv, union(rect(x - s * 0.08, top - s * 0.20, x - s * 0.04, top - s * 0.03), rect(x + s * 0.04, top - s * 0.20, x + s * 0.08, top - s * 0.03),
                rect(x - s * 0.08, top - s * 0.06, x + s * 0.08, top - s * 0.02)), body, bv=0.006, gl=0.5, sh=0.3)
    tel = rot(rrect(x - s * 0.16, top - s * 0.19, x + s * 0.14, top - s * 0.13, s * 0.02), 6, x, top - s * 0.16)
    S(cv, tel, '#2a2a30', bv=0.006, gl=0.6, sh=0.3)
    S(cv, ell(x + s * 0.15, top - s * 0.17, s * 0.022, s * 0.035), '#8ab0d0', bv=0.004, gl=0.8, sh=0)
    S(cv, ell(x, top - s * 0.16, s * 0.03), '#3a3a40', bv=0.004, gl=0.5, sh=0)


def chain_coil(cv, cx, cy, r, col='#7a7a80'):
    """A surveyor's chain lying coiled: concentric rings of links, two brass handles."""
    for k, rr in enumerate((r, r * 0.78, r * 0.56)):
        n = int(10 + 8 * rr / r)
        for i in range(n):
            a0 = 2 * math.pi * i / n
            px, py = cx + rr * math.cos(a0), cy + rr * 0.55 * math.sin(a0)
            D(cv, ring(px, py, r * 0.10, r * 0.06, mw(0.007, 0.003)), lighten(col, 0.1 * k), gl=0.6, ol=0.5)
    for (dx, dy) in ((r * 1.15, -r * 0.1), (-r * 0.2, r * 0.75)):
        S(cv, ring(cx + dx, cy + dy, r * 0.14, r * 0.12, mw(0.014, 0.005)), BRASS, bv=0.004, gl=0.7, sh=0.2)


def ledger_stack(cv, x0, x1, base, n, h, cols, band_=GOLD):
    """Folio ledgers lying in a pile, spines to the viewer: thick cloth covers, gilt bands, a pale label."""
    y = base
    for k in range(n):
        off = ((k * 37) % 5 - 2) * 0.008
        a, b = x0 + off, x1 + off
        c = cols[k % len(cols)]
        S(cv, rrect(a, y - h, b, y, h * 0.25), vgrad(lighten(c, 0.18), darken(c, 0.3), y - h, y), bv=h * 0.3, gl=0.45, sh=0.35)
        D(cv, union(rect(a + (b - a) * 0.10, y - h * 0.9, a + (b - a) * 0.15, y - h * 0.1), rect(b - (b - a) * 0.15, y - h * 0.9, b - (b - a) * 0.10, y - h * 0.1)), band_, gl=0.6)
        D(cv, rect(a + (b - a) * 0.40, y - h * 0.7, a + (b - a) * 0.60, y - h * 0.3), '#e8dcb8', gl=0.2)
        y -= h
    return y


def sloped_desk(cv, x, base, w, h, col='#5a3a22', book_=True):
    S(cv, union(rect(x - w * 0.45, base - h * 0.6, x - w * 0.38, base), rect(x + w * 0.38, base - h * 0.6, x + w * 0.45, base)), darken(col, 0.2), bv=0.003, sh=0.2)
    S(cv, poly([(x - w / 2, base - h * 0.62), (x + w / 2, base - h * 0.62), (x + w / 2, base - h * 0.9), (x - w / 2, base - h * 0.75)]), col, bv=0.006, gl=0.3, sh=0.3)
    if book_:
        S(cv, poly([(x - w * 0.36, base - h * 0.70), (x + w * 0.36, base - h * 0.78), (x + w * 0.36, base - h * 0.95), (x - w * 0.36, base - h * 0.84)]), PAPER, bv=0.004, gl=0.2, sh=0.2)
        cv.over('#7a6a50', line([(x, base - h * 0.74), (x, base - h * 0.90)], mw(0.006, 0.002)) * 0.6)


def stone_door(cv, cx, base, w, h, stone='#a8a49a', hole='#2a2018'):
    """A classical stone doorway: pilasters, entablature, pediment; returns the opening mask."""
    S(cv, rect(cx - w / 2, base - h, cx + w / 2, base), vgrad(lighten(stone, 0.1), darken(stone, 0.15), base - h, base), bv=0.012, gl=0.2, sh=0.35)
    op = rarch(cx, base - h * 0.62, w * 0.56, base)
    D(cv, op, hole, depth=-1)
    for k in (-1, 1):
        S(cv, rect(cx + k * w * 0.39 - w * 0.06, base - h * 0.78, cx + k * w * 0.39 + w * 0.06, base), lighten(stone, 0.12), bv=0.006, gl=0.3, sh=0.25)
    S(cv, rect(cx - w * 0.56, base - h * 0.86, cx + w * 0.56, base - h * 0.78), lighten(stone, 0.08), bv=0.006, gl=0.3, sh=0.3)
    S(cv, poly([(cx - w * 0.60, base - h * 0.86), (cx + w * 0.60, base - h * 0.86), (cx, base - h * 1.12)]), lighten(stone, 0.04), bv=0.008, gl=0.3, sh=0.3)
    return op


# ===================================================================================== technologies
@tech('classical')
def hz_tech_centuriation(cv):
    """A Roman groma over a field cut into neat squares."""
    Q = ((0.24, 0.62), (0.78, 0.62), (0.94, 0.90), (0.06, 0.90))
    S(cv, quad(Q), '#9ab860', bv=0.01, gl=0.2, sh=0.35, ol=0.5)
    parcels(cv, Q, 4, 3, ('#c8b048', '#8ab050', '#d8c060', '#a0c060'), seed=7, jit=0.0, ink='#7a5a30', a=0.95, lw=mw(0.012, 0.004))
    sx, top = 0.40, 0.22
    thin(cv, line([(sx, 0.86), (sx, top)], mw(0.026, 0.01)), '#5a5e66', sh=0.35)
    S(cv, poly([(sx - 0.02, 0.84), (sx + 0.02, 0.84), (sx, 0.92)]), '#4a4e56', bv=0.004, sh=0.2)
    cx, cy = 0.56, 0.20
    thin(cv, line([(sx, top + 0.01), (cx, cy)], mw(0.022, 0.008)), '#6a6e76', sh=0.2)
    ends = [(cx - 0.26, cy + 0.02), (cx + 0.26, cy - 0.02), (cx - 0.07, cy + 0.08), (cx + 0.07, cy - 0.08)]
    thin(cv, union(line([ends[0], ends[1]], mw(0.026, 0.01)), line([ends[2], ends[3]], mw(0.026, 0.01))), '#7a7e86', sh=0.3)
    S(cv, ell(cx, cy, 0.022), BRASS, bv=0.006, gl=0.6, sh=0.2)
    for (ex, ey) in ends:
        L = 0.30 if ey > cy else 0.26
        cv.over('#2a2a2a', line([(ex, ey), (ex, ey + L)], mw(0.006, 0.002)) * 0.9)
        S(cv, poly([(ex - 0.022, ey + L), (ex + 0.022, ey + L), (ex, ey + L + 0.055)]), '#c89040', bv=0.006, gl=0.6, sh=0.3)


@tech('classical')
def hz_tech_property_registers(cv):
    """A clay jar holding two rolled deeds, one tied and sealed with clay, one opened."""
    shadow_under(cv, 0.50, 0.88, 0.50)
    # the open deed behind, leaning right, its sheet hanging over the rim
    S(cv, rot(rrect(0.53, 0.14, 0.62, 0.52, 0.04), -14, 0.57, 0.50), '#e8d4a0', bv=0.01, gl=0.4, sh=0.3)
    D(cv, rot(ell(0.575, 0.15, 0.045, 0.02), -14, 0.57, 0.50), '#b89a60')
    flap = poly([(0.60, 0.40), (0.86, 0.38), (0.88, 0.70), (0.64, 0.66)])
    S(cv, flap, vgrad('#f2e2b4', '#d8c08a', 0.38, 0.70), bv=0.006, gl=0.2, sh=0.35)
    ruled(cv, flap, 0.66, 0.84, 0.43, 0.64, 5, col='#6a4a2a', a=0.7)
    # the tied deed
    d = rrect(0.36, 0.12, 0.47, 0.52, 0.05)
    S(cv, d, hgrad('#f0dcaa', '#b8985e', 0.36, 0.47), bv=0.014, gl=0.4, sh=0.3)
    D(cv, ell(0.415, 0.13, 0.055, 0.02), '#a88a52')
    D(cv, union(rect(0.355, 0.27, 0.475, 0.29), rect(0.355, 0.33, 0.475, 0.35)), '#7a3a1e')
    S(cv, blobm(0.415, 0.31, 0.05, 0.045, cv.rng, k=0.2), '#8a3a26', bv=0.012, gl=0.4, sh=0.3)
    D(cv, ring(0.415, 0.31, 0.022, 0.02, mw(0.008, 0.003)), '#5a2214')
    # the jar
    body = union(ell(0.47, 0.68, 0.23, 0.22), rect(0.33, 0.42, 0.61, 0.52))
    S(cv, body, rgrad(0.40, 0.58, 0.32, '#d8845a', '#8a3e22'), bv=0.04, gl=0.4, sh=0.4)
    S(cv, rrect(0.30, 0.42, 0.64, 0.47, 0.02), '#c06a42', bv=0.01, gl=0.4, sh=0.2)
    D(cv, union(arc(0.47, 0.66, 0.20, 0.05, 0, 180, mw(0.012, 0.004)), arc(0.47, 0.72, 0.20, 0.06, 0, 180, mw(0.010, 0.004))), '#5a2214', ol=0.2)


@tech('medieval')
def hz_tech_notarial_registers(cv):
    """An open leather register with a quill, beside a sheet bearing a notary's drawn sign of interlaced loops."""
    sh = poly([(0.56, 0.12), (0.90, 0.16), (0.86, 0.56), (0.52, 0.52)])
    S(cv, sh, '#f2e6c4', bv=0.006, gl=0.2, sh=0.35)
    kx, ky = 0.71, 0.30
    # the notary's sign: a stem on a stepped base, crowned by an interlaced knot of loops
    knot = union(*[ring(kx + 0.05 * math.cos(math.radians(a)), ky + 0.05 * math.sin(math.radians(a)), 0.05, 0.03, mw(0.012, 0.0045))
                   for a in (0, 180)] + [ring(kx, ky, 0.035, 0.08, mw(0.012, 0.0045))])
    cv.over('#1e1a16', knot)
    cv.over('#1e1a16', line([(kx, ky + 0.08), (kx, 0.47)], mw(0.014, 0.005)))
    for k, w in enumerate((0.03, 0.05, 0.07)):
        cv.over('#1e1a16', rect(kx - w, 0.44 + 0.02 * k, kx + w, 0.452 + 0.02 * k))
    D(cv, ell(kx, ky, 0.012), '#c89a30', gl=0.6)
    # the register
    w = 0.70
    S(cv, poly([(0.10, 0.60), (0.80, 0.60), (0.84, 0.92), (0.06, 0.92)]), '#5a2e16', bv=0.02, gl=0.4, sh=0.45)
    for k in (-1, 1):
        pg = poly([(0.45, 0.58 + 0.03), (0.45 + k * 0.34, 0.56), (0.45 + k * 0.37, 0.86), (0.45, 0.89)])
        S(cv, pg, vgrad('#f6ecd0', '#dccaa0', 0.56, 0.9), bv=0.008, gl=0.2, sh=0.2, ol=0.4)
        Qp = ((0.45 + k * 0.05, 0.62), (0.45 + k * 0.30, 0.61), (0.45 + k * 0.32, 0.84), (0.45 + k * 0.05, 0.85))
        dashes(cv, Qp if k > 0 else (Qp[1], Qp[0], Qp[3], Qp[2]), 0.0, 1.0, 0.0, 1.0, 6, col='#3a2a1a', a=0.6)
    D(cv, rect(0.443, 0.58, 0.457, 0.89), '#a8906a')
    quill(cv, 0.30, 0.42, 0.42, ang=-30)


@tech('renaissance')
def hz_tech_cadastral_survey(cv):
    """A plane table on its tripod in a green field: a half-drawn parcel map, a brass sighting rule."""
    S(cv, blobm(0.5, 0.86, 0.46, 0.08, cv.rng, k=0.1), '#6aa040', bv=0.01, gl=0.2, sh=0.2, ol=0.4)
    plane_table(cv, 0.50, 0.40, 0.88, 0.80, seed=11, half=True)


@tech('industrial')
def hz_tech_title_registration(cv):
    """A certificate of title: ruled lines, a coloured parcel plan in its corner, a red wax seal."""
    Q = ((0.16, 0.14), (0.84, 0.10), (0.88, 0.86), (0.12, 0.90))
    sheet(cv, Q, '#f4ecd6', sh=0.45)
    inner = tuple(bil(Q, u, v) for u, v in ((0.06, 0.05), (0.94, 0.05), (0.94, 0.95), (0.06, 0.95)))
    cv.over('#2a4a8a', sub(quad(inner), quad(tuple(bil(Q, u, v) for u, v in ((0.08, 0.065), (0.92, 0.065), (0.92, 0.935), (0.08, 0.935))))) * 0.85)
    dashes(cv, Q, 0.18, 0.82, 0.10, 0.20, 2, col='#2a2a3a', a=0.8, w=mw(0.012, 0.004))
    dashes(cv, Q, 0.12, 0.88, 0.26, 0.52, 5, col='#4a4a5a', a=0.6)
    P = tuple(bil(Q, u, v) for u, v in ((0.12, 0.58), (0.56, 0.58), (0.56, 0.90), (0.12, 0.90)))
    S(cv, quad(P), '#f8f2e0', bv=0.003, gl=0.1, sh=0, ol=0.5)
    parcels(cv, P, 3, 2, ('#e8f0d8', '#f0e8d0'), seed=5, a=0.9, hi=(1, 0), hic='#e86a5a')
    river(cv, P, [(0.0, 0.85), (0.4, 0.75), (0.7, 1.0), (1.0, 0.8)], mw(0.014, 0.005), '#4a8ad0')
    dashes(cv, Q, 0.62, 0.88, 0.60, 0.70, 2, col='#4a4a5a', a=0.5)
    wax(cv, 0.72, 0.70, 0.09, '#c0281e', tl=1.4)


@tech('atomic')
def hz_tech_land_consolidation(cv):
    """A landscape: scattered crooked strip fields on the left become a few large hedged fields on the right, a
    straight new farm road between them."""
    tile = rrect(0.10, 0.12, 0.90, 0.88, 0.03)
    S(cv, tile, '#8ab0d8', bv=0.012, gl=0.2, sh=0.45, ol=0.6)
    def land(c):
        c.over(vgrad('#7ab0e0', '#d8ecf4', 0.12, 0.36), rect(0.0, 0.0, 1.0, 0.37))
        K.hills(c, 0.35, '#8aa888', 0.015)
        ground = ((0.10, 0.36), (0.90, 0.36), (1.25, 0.95), (-0.25, 0.95))
        c.over('#7a9a48', quad(ground))
        left = (ground[0], bil(ground, 0.47, 0.0), bil(ground, 0.47, 1.0), ground[3])
        right = (bil(ground, 0.53, 0.0), ground[1], ground[2], bil(ground, 0.53, 1.0))
        parcels(c, left, 7, 4, ('#c8b048', '#8ab050', '#d8c868', '#a0c060', '#b89a48', '#78a040', '#e0d080'), seed=17, jit=0.45, ink='#5a4a28', a=0.9)
        P = parcels(c, right, 2, 2, ('#a8c860', '#d8c868', '#88b850', '#c0d070'), seed=19, jit=0.04, ink='#2e5a2a', a=1.0, lw=mw(0.022, 0.008))
        for j in range(3):
            for i in range(3):
                if j < 2:
                    a, b = P[j][i], P[j + 1][i]
                    for t in np.linspace(0.1, 0.9, 5):
                        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                        S(c, ell(x, y - 0.008, 0.008 + 0.018 * t * (y - 0.3), 0.008 + 0.014 * (y - 0.3)), '#2e6a2a', bv=0.004, gl=0.2, sh=0.1, ol=0.35)
        road = poly([bil(ground, 0.485, 0.0), bil(ground, 0.515, 0.0), bil(ground, 0.53, 1.0), bil(ground, 0.47, 1.0)])
        S(c, road, '#e0d4b8', bv=0.004, gl=0.2, sh=0, ol=0.4)
    inside(cv, tile, land)


@tech('atomic')
def hz_tech_land_information_systems(cv):
    """A glowing screen showing a map of coloured land parcels, one highlighted."""
    S(cv, rect(0.44, 0.76, 0.56, 0.86), '#5a6068', bv=0.006, gl=0.4, sh=0.3)
    S(cv, rrect(0.28, 0.84, 0.72, 0.90, 0.015), '#4a5058', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rrect(0.10, 0.16, 0.90, 0.78, 0.03), '#2a2e36', bv=0.014, gl=0.5, sh=0.45)
    scr = rect(0.15, 0.21, 0.85, 0.73)
    cv.over('#0a1a3a', scr)
    Q = ((0.15, 0.21), (0.85, 0.21), (0.85, 0.73), (0.15, 0.73))
    parcels(cv, Q, 5, 4, ('#123a5a', '#0e3050', '#16446a'), seed=9, ink='#5aff90', a=0.95, lw=mw(0.009, 0.003), hi=(2, 1), hic='#7aff9a')
    river(cv, Q, [(0.0, 0.8), (0.3, 0.6), (0.6, 1.0), (1.0, 0.85)], mw(0.016, 0.006), '#3a8aff')
    cv.glow(scr, '#3aff9a', 0.03, 0.2)
    cv.add('#ffffff', scr * blur(poly([(0.15, 0.21), (0.55, 0.21), (0.15, 0.55)]), 0.01) * 0.10)


# ===================================================================================== buildings
@building('classical', 'country', tod='day', horizon=0.44, clouds=0.3)
def hz_boundary_stone_field(cv):
    left = poly([(XL, 0.44), (0.52, 0.44), (0.42, 1.02), (XL, 1.02)])
    right = poly([(0.52, 0.44), (XR, 0.44), (XR, 1.02), (0.42, 1.02)])
    cv.over(vgrad('#9a7048', '#6a4426', 0.44, 1.0), left)
    cv.over(vgrad('#8a6038', '#5a3a1e', 0.44, 1.0), right)
    cv.over('#4a2e16', lines([((0.52 - 0.05 * k, 0.44), (-0.6 + 0.12 * k, 1.02)) for k in range(14)], mw(0.008, 0.003)) * left * 0.6)
    cv.over('#3a2412', lines([((XL, 0.46 + 0.035 * k * (1 + 0.06 * k)), (XR, 0.46 + 0.035 * k * (1 + 0.06 * k))) for k in range(16)], mw(0.008, 0.003)) * right * 0.55)
    verge = poly([(0.50, 0.44), (0.54, 0.44), (0.47, 1.02), (0.37, 1.02)])
    cv.over('#6a9a40', verge)
    tex(cv, verge, 0.3, 40)
    # the stone: weathered, rounded top, the decussis cut into the top face
    st = poly([(0.36, 0.86), (0.37, 0.46), (0.42, 0.40), (0.60, 0.39), (0.64, 0.45), (0.65, 0.86)])
    S(cv, st, hgrad('#aaa698', '#5e5a50', 0.36, 0.65), bv=0.03, gl=0.25, sh=0.5)
    tex(cv, st, 0.35, 30)
    top = poly([(0.37, 0.46), (0.42, 0.40), (0.60, 0.39), (0.64, 0.45), (0.58, 0.49), (0.42, 0.50)])
    S(cv, top, '#c4c0b2', bv=0.008, gl=0.3, sh=0, ol=0.4)
    D(cv, union(line([(0.43, 0.42), (0.58, 0.48)], mw(0.016, 0.005)), line([(0.58, 0.41), (0.43, 0.48)], mw(0.016, 0.005))), '#3a362e', depth=-1)
    cv.over('#7a9a3a', lines([((x, 0.87), (x + 0.01 * ((k % 3) - 1), 0.82)) for k, x in enumerate(np.arange(0.33, 0.69, 0.025))], mw(0.010, 0.004)) * 0.9)


@building('classical', 'town', tod='day', horizon=0.62)
def hz_agrimensors_school(cv):
    house(cv, 0.58, 0.84, 0.62, 0.36, wall='#d8a85a', roof='gable', roofc=TILE, rh=0.12, windows='none', door=False, courses=None)
    S(cv, rect(0.25, 0.46, 0.91, 0.50), '#e8d0a0', bv=0.004, gl=0.3, sh=0.2)
    for x in (0.32, 0.48, 0.64, 0.80):
        S(cv, rect(x - 0.025, 0.50, x + 0.025, 0.82), hgrad('#f4ead4', '#b8a888', x - 0.025, x + 0.025), bv=0.01, gl=0.3, sh=0.3)
        S(cv, rect(x - 0.035, 0.49, x + 0.035, 0.515), '#f0e4cc', bv=0.004, sh=0.1)
    D(cv, rect(0.53, 0.56, 0.59, 0.82), '#3a2a1a', depth=-1)
    S(cv, rect(0.22, 0.82, 0.94, 0.86), '#c8bca0', bv=0.004, gl=0.2, sh=0.3)
    # the decempeda leaning by the door: a rod painted in bands
    rod = line([(0.66, 0.84), (0.70, 0.36)], mw(0.022, 0.008))
    S(cv, rod, '#e8e0d0', bv=0.004, gl=0.4, sh=0.3)
    cv.over('#a82a1e', rod * union(*[band(0.36 + 0.096 * k, 0.36 + 0.096 * k + 0.048) for k in range(5)]))
    # the easel with a wax board and a geometry figure
    for (a, b) in (((0.18, 0.90), (0.28, 0.42)), ((0.40, 0.90), (0.30, 0.42)), ((0.29, 0.92), (0.29, 0.44))):
        thin(cv, line([a, b], mw(0.016, 0.006)), '#6a4422', sh=0.25)
    bd = rrect(0.12, 0.40, 0.46, 0.70, 0.01)
    S(cv, bd, '#7a5a30', bv=0.01, gl=0.3, sh=0.4)
    D(cv, rect(0.145, 0.425, 0.435, 0.675), '#c89a40', gl=0.3)
    g = union(ring(0.29, 0.55, 0.10, 0.10, mw(0.010, 0.004)), line([(0.29, 0.45), (0.205, 0.60), (0.375, 0.60), (0.29, 0.45)], mw(0.010, 0.004)),
              line([(0.29, 0.45), (0.29, 0.60)], mw(0.008, 0.003)))
    cv.over('#4a2e10', g * 0.9)


@building('classical', 'interior')
def hz_archive_of_deeds(cv):
    pigeonholes(cv, 0.10, 0.90, 0.10, 0.80, rows=4, col='#5a3a1e', ends='#e8d4a0')
    rng = np.random.default_rng(12)
    for r in range(4):
        for c in range(10):
            if rng.random() < 0.45:
                x, y = 0.10 + (c + 0.5) * 0.075, 0.10 + (r + 0.5) * 0.175
                S(cv, ell(x + 0.012, y + 0.055, 0.016), '#b02a1e', bv=0.004, gl=0.5, sh=0.2, ol=0.4)
    S(cv, rect(0.06, 0.80, 0.94, 0.86), '#4a2e16', bv=0.006, gl=0.3, sh=0.4)
    for x0, y in ((0.18, 0.79), (0.52, 0.79)):
        S(cv, union(rect(x0, y - 0.05, x0 + 0.26, y), ell(x0 + 0.26, y - 0.025, 0.012, 0.025)), vgrad('#f2e0b0', '#c8a870', y - 0.05, y), bv=0.012, gl=0.4, sh=0.35)
        D(cv, ell(x0, y - 0.025, 0.012, 0.025), '#a88a52')
        S(cv, ell(x0 + 0.13, y - 0.02, 0.022), '#b02a1e', bv=0.006, gl=0.5, sh=0.3)


@building('classical', 'town', tod='noon', horizon=0.70)
def hz_tabellions_stall(cv):
    arcade(cv, XL, XR, 0.14, 0.72, 4 if ICON else 7, '#e0c898', hole='#9a7a56', spring=0.5, open_w=0.66, trim='#f0dcb0')
    cv.over('#c87a4a', band(0.08, 0.14))
    S(cv, band(0.11, 0.15), '#b0603a', bv=0.006, gl=0.3, sh=0.3)
    cv.over('#3a2414', blur(poly([(0.05, 0.72), (0.95, 0.72), (1.0, 0.80), (0.0, 0.80)]), 0.02) * 0.3)
    # the desk
    S(cv, poly([(0.14, 0.62), (0.86, 0.62), (0.92, 0.70), (0.08, 0.70)]), '#a8703a', bv=0.008, gl=0.4, sh=0.4)
    S(cv, rect(0.10, 0.70, 0.90, 0.90), vgrad('#8a5a2a', '#5a3a1a', 0.70, 0.90), bv=0.008, gl=0.2, sh=0.4)
    D(cv, rect(0.16, 0.74, 0.84, 0.86), '#7a4a22', depth=-1)
    # wax tablet diptych, open
    for x0 in (0.18, 0.33):
        S(cv, poly([(x0, 0.56), (x0 + 0.14, 0.56), (x0 + 0.15, 0.66), (x0 - 0.01, 0.66)]), '#7a4a22', bv=0.005, gl=0.3, sh=0.3)
        D(cv, poly([(x0 + 0.015, 0.57), (x0 + 0.125, 0.57), (x0 + 0.13, 0.65), (x0 + 0.01, 0.65)]), '#3a2a18', depth=-1)
        cv.over('#d8b878', lines([((x0 + 0.03, 0.59 + 0.018 * k), (x0 + 0.11, 0.59 + 0.018 * k)) for k in range(3)], mw(0.006, 0.002)) * 0.7)
    thin(cv, line([(0.36, 0.69), (0.50, 0.60)], mw(0.012, 0.004)), '#c8a040', sh=0.3)
    # the scroll, half written
    S(cv, poly([(0.52, 0.52), (0.80, 0.52), (0.84, 0.66), (0.54, 0.66)]), '#f0e0b4', bv=0.005, gl=0.2, sh=0.3)
    ruled(cv, poly([(0.55, 0.54), (0.70, 0.54), (0.72, 0.64), (0.56, 0.64)]), 0.55, 0.72, 0.55, 0.64, 4, col='#3a2a1a', a=0.7)
    S(cv, union(rect(0.78, 0.51, 0.86, 0.66), ell(0.82, 0.51, 0.04, 0.012)), hgrad('#f0e0b4', '#b89a60', 0.78, 0.86), bv=0.01, gl=0.4, sh=0.3)


@building('medieval', 'town', tod='day', horizon=0.80)
def hz_notarys_office(cv):
    for (x, w, h, c) in ((0.12, 0.26, 0.62, '#c8a880'), (0.88, 0.26, 0.56, '#b8987a')):
        house(cv, x, 0.86, w, h, wall=c, roof='none', windows='rows', courses='stone', winc='#3a3a30')
    house(cv, 0.50, 0.86, 0.50, 0.74, wall='#e0c49a', roof='none', windows='none', door=False, courses='stone')
    S(cv, rect(0.24, 0.10, 0.76, 0.14), '#c8aa80', bv=0.006, gl=0.3, sh=0.3)
    # ground-floor arcade: the carved doorway and a shop arch with the seal-press
    arcade(cv, 0.26, 0.74, 0.54, 0.86, 2, '#d8b88e', hole='#2a2016', spring=0.62, open_w=0.74)
    for cx_ in (0.38, 0.62):
        D(cv, ring(cx_, 0.645, 0.09, 0.09, mw(0.014, 0.006)) * band(0.5, 0.65), '#a88a60')
    D(cv, rect(0.31, 0.66, 0.45, 0.86), '#4a3020')
    D(cv, union(rect(0.32, 0.68, 0.37, 0.85), rect(0.39, 0.68, 0.44, 0.85)), '#5a3a24', gl=0.3)
    window_lit(cv, 0.53, 0.64, 0.71, 0.80, col='#f0c070', bars=False)
    px, py = 0.62, 0.80
    S(cv, union(rect(px - 0.06, py - 0.015, px + 0.06, py), rect(px - 0.05, py - 0.12, px - 0.035, py), rect(px + 0.035, py - 0.12, px + 0.05, py),
                rect(px - 0.06, py - 0.135, px + 0.06, py - 0.115)), BRASS, bv=0.004, gl=0.7, sh=0.3)
    S(cv, rect(px - 0.008, py - 0.115, px + 0.008, py - 0.05), '#a88030', bv=0.003, gl=0.6, sh=0)
    S(cv, rect(px - 0.03, py - 0.055, px + 0.03, py - 0.035), BRASS, bv=0.003, gl=0.6, sh=0.2)
    thin(cv, line([(px - 0.09, py - 0.15), (px + 0.09, py - 0.11)], mw(0.008, 0.003)), '#8a6a2a', sh=0.1)
    S(cv, union(ell(px - 0.09, py - 0.15, 0.012), ell(px + 0.09, py - 0.11, 0.012)), BRASS, bv=0.004, gl=0.7, sh=0.1)
    # upper floors: shuttered windows
    for y in (0.20, 0.37):
        for x in (0.36, 0.64):
            D(cv, rarch(x, y + 0.04, 0.10, y + 0.12), '#2a2a26', depth=-1)
            for k in (-1, 1):
                S(cv, rect(x + k * 0.05 - 0.025 + k * 0.025, y + 0.0, x + k * 0.05 + 0.025 + k * 0.025, y + 0.12), '#2a5a3a', bv=0.004, gl=0.3, sh=0.25)
                cv.over('#1a3a24', lines([((x + k * 0.075 - 0.02, y + 0.02 + 0.02 * j), (x + k * 0.075 + 0.02, y + 0.02 + 0.02 * j)) for j in range(5)], mw(0.004, 0.0015)) * 0.6)


@building('renaissance', 'interior', horizon=0.40)
def hz_cadastral_office(cv):
    window_lit(cv, 0.62, 0.08, 0.84, 0.34, col='#e8f0f8', frame='#5a4a3a')
    Q = ((0.16, 0.44), (0.84, 0.44), (0.98, 0.84), (0.02, 0.84))
    S(cv, poly([Q[3], Q[2], (0.98, 0.90), (0.02, 0.90)]), '#4a2e16', bv=0.006, gl=0.2, sh=0.4)
    S(cv, quad(Q), '#6a4424', bv=0.008, gl=0.3, sh=0.35)
    M = tuple(bil(Q, u, v) for u, v in ((0.08, 0.06), (0.70, 0.06), (0.72, 0.92), (0.06, 0.92)))
    sheet(cv, M, '#eee2c0', sh=0.2)
    parcels(cv, M, 5, 3, ('#c8e0a8', '#e8dca8', '#f0c8b0', '#b8d898', '#e8e8c0'), seed=21, a=0.85)
    river(cv, M, [(0.0, 0.3), (0.4, 0.5), (0.6, 0.1), (1.0, 0.3)], mw(0.016, 0.006), '#7aa8d8')
    # brass protractor on the map
    px, py = bil(M, 0.42, 0.78)
    pm = sub(ell(px, py, 0.17, 0.10) * band(-9, py), ell(px, py, 0.10, 0.06) * band(-9, py + 0.001))
    S(cv, pm, BRASS, bv=0.006, gl=0.7, sh=0.35)
    cv.over('#7a5a1a', lines([((px + 0.135 * math.cos(a), py - 0.08 * math.sin(a)), (px + 0.165 * math.cos(a), py - 0.098 * math.sin(a))) for a in np.linspace(0.1, 3.04, 10)], mw(0.005, 0.002)))
    S(cv, rect(px - 0.17, py - 0.008, px + 0.17, py + 0.004), BRASS, bv=0.003, gl=0.7, sh=0.2)
    # the ledger
    L = ((0.74, 0.50), (0.94, 0.50), (0.97, 0.74), (0.75, 0.74))
    S(cv, quad(L), '#3a2a1a', bv=0.006, gl=0.3, sh=0.4)
    sheet(cv, tuple(bil(L, u, v) for u, v in ((0.06, 0.05), (0.94, 0.05), (0.94, 0.92), (0.06, 0.92))), '#f4ead0', sh=0)
    dashes(cv, L, 0.12, 0.88, 0.10, 0.85, 6, col='#3a2a1a', a=0.55)


@building('renaissance', 'interior', horizon=0.30)
def hz_parcel_map_office(cv):
    cv.over(vgrad('#6a4426', '#3a2414', 0.30, 1.0), band(0.30, 1.02))
    cv.over('#2a180c', lines([((XL, y), (XR, y)) for y in np.arange(0.36, 1.0, 0.07)], mw(0.006, 0.002)) * 0.4)
    # a basket of rolled maps on the left
    for (x, y, a) in ((0.14, 0.30, 12), (0.20, 0.28, -6), (0.10, 0.34, -16)):
        S(cv, rot(union(rect(x - 0.03, y, x + 0.03, y + 0.32), ell(x, y, 0.03, 0.012)), a, x, y + 0.3), hgrad('#f0e4c4', '#b8a47a', x - 0.03, x + 0.03), bv=0.01, gl=0.4, sh=0.3)
    # the map sheet held open: a roll at its right end, a brass ruler across
    Q = ((0.22, 0.20), (0.82, 0.24), (0.86, 0.86), (0.20, 0.82))
    sheet(cv, Q, '#f4ead0', sh=0.45)
    P = tuple(bil(Q, u, v) for u, v in ((0.06, 0.06), (0.94, 0.06), (0.94, 0.94), (0.06, 0.94)))
    parcels(cv, P, 4, 4, ('#f4ead0', '#efe2c4'), seed=31, ink='#2a2a2a', a=0.85, lw=mw(0.008, 0.003))
    rng = np.random.default_rng(31)
    for i in range(4):
        for j in range(4):
            x, y = bil(P, (i + 0.5) / 4 + rng.uniform(-0.04, 0.04), (j + 0.5) / 4)
            cv.over('#c0281e', union(rect(x - 0.016, y - 0.008, x + 0.016, y + 0.008)) * 0.9)
    river(cv, P, [(0.0, 0.62), (0.35, 0.48), (0.6, 0.8), (1.0, 0.7)], mw(0.014, 0.005), '#5a8ac8')
    S(cv, union(rect(0.80, 0.22, 0.90, 0.88), ell(0.85, 0.22, 0.05, 0.016)), hgrad('#f8f0dc', '#b8a47a', 0.80, 0.90), bv=0.014, gl=0.4, sh=0.4)
    rl = rot(rect(0.10, 0.50, 0.96, 0.55), 14, 0.53, 0.52)
    S(cv, rl, BRASS, bv=0.006, gl=0.7, sh=0.45)
    cv.over('#7a5a1a', rl * lines([((x, 0.3), (x, 0.8)) for x in np.arange(0.12, 0.96, 0.04)], mw(0.004, 0.0015)) * rot(band(0.50, 0.515), 14, 0.53, 0.52))


@building('industrial', 'interior', horizon=0.72)
def hz_land_registry(cv):
    # the parcel plan pinned to the wall
    Q = ((0.48, 0.08), (0.90, 0.10), (0.90, 0.46), (0.48, 0.44))
    sheet(cv, Q, '#f2ead4', sh=0.35)
    P = tuple(bil(Q, u, v) for u, v in ((0.06, 0.08), (0.94, 0.08), (0.94, 0.92), (0.06, 0.92)))
    parcels(cv, P, 4, 3, ('#d8e8c0', '#f4d8c8', '#e8e4c8'), seed=41, a=0.85)
    for (u, v) in ((0.04, 0.05), (0.96, 0.05), (0.96, 0.95), (0.04, 0.95)):
        x, y = bil(Q, u, v)
        S(cv, ell(x, y, 0.012), '#c8a040', bv=0.003, gl=0.7, sh=0.2)
    # table, the stack of folio ledgers, a stamp and a seal
    S(cv, rect(XL, 0.74, XR, 0.80), '#5a3a20', bv=0.006, gl=0.3, sh=0.4)
    S(cv, rect(XL, 0.80, XR, 1.02), '#3a2414', bv=0.006, gl=0.1, sh=0.2)
    top = ledger_stack(cv, 0.10, 0.44, 0.745, 8, 0.075, ('#1e4a2e', '#2a5a3a', '#1a3e28', '#24523a'))
    S(cv, rrect(0.56, 0.66, 0.72, 0.745, 0.01), '#3a3a40', bv=0.006, gl=0.5, sh=0.35)
    S(cv, union(rect(0.625, 0.56, 0.655, 0.66), ell(0.64, 0.55, 0.035, 0.03)), '#7a4a22', bv=0.01, gl=0.5, sh=0.3)
    wax(cv, 0.82, 0.70, 0.06, '#c0281e', tails=False)


@building('atomic', 'country', tod='day', horizon=0.40, clouds=0.4)
def hz_land_consolidation_board(cv):
    cv.over(vgrad('#c8c060', '#a8a840', 0.40, 1.0), band(0.40, 1.02))
    cv.over('#8a8a30', lines([((0.62 + (x - 0.62) * 0.15, 0.40), (x, 1.02)) for x in np.arange(XL, XR, 0.08)], mw(0.007, 0.0025)) * 0.35)
    road = poly([(0.60, 0.40), (0.64, 0.40), (0.98, 1.02), (0.66, 1.02)])
    S(cv, road, vgrad('#d8d0c0', '#a8a090', 0.40, 1.0), bv=0.004, gl=0.2, sh=0.2, ol=0.35)
    specks(cv, road, 60, 0.004, '#7a7468', 0.6)
    for (x, h) in ((0.36, 0.05), (0.18, 0.06), (0.90, 0.04)):
        S(cv, ell(x, 0.395, h * 0.9, h * 0.5) * band(-9, 0.405), '#4a7a3a', bv=0.006, gl=0.2, sh=0.1, ol=0.3)
    # new boundary pegs along the road
    for k, t in enumerate((0.2, 0.4, 0.65)):
        x, y = 0.62 + (0.83 - 0.62) * t * 1.2 - 0.05, 0.40 + 0.62 * t * 1.0
        S(cv, rect(x - 0.008, y - 0.05 * (0.5 + t), x + 0.008, y), '#e8e0d0', bv=0.003, sh=0.2)
        D(cv, rect(x - 0.008, y - 0.05 * (0.5 + t), x + 0.008, y - 0.03 * (0.5 + t)), '#c8281e')
    theodolite(cv, 0.30, 0.92, 0.80)


@building('atomic', 'lab', horizon=0.78)
def hz_parcel_database_centre(cv):
    cv.over('#c8d0d8', band(0.0, 0.78))
    for k, x in enumerate(np.arange(XL + 0.02, XR, 0.16)):
        S(cv, rect(x, 0.16, x + 0.15, 0.78), vgrad('#a8b0b8', '#6a7078', 0.16, 0.78), bv=0.008, gl=0.3, sh=0.3)
        for (dy, r) in ((0.26, 0.035), (0.26, 0.035)):
            for dx in (0.04, 0.11):
                S(cv, ell(x + dx, 0.16 + dy, r), '#2a2e34', bv=0.004, gl=0.6, sh=0)
                D(cv, ell(x + dx, 0.16 + dy, r * 0.35), '#8a9098')
        D(cv, rect(x + 0.02, 0.36, x + 0.13, 0.46), '#1a2430', depth=-1)
        for j in range(3):
            glowdot(cv, x + 0.03 + 0.03 * j, 0.52, 0.006, ('#ff5a3a', '#5aff7a', '#ffd040')[(j + k) % 3], 0.7)
    # the large monitor in front with the parcel map
    S(cv, rect(0.46, 0.80, 0.54, 0.90), '#3a3e46', bv=0.004, gl=0.4, sh=0.3)
    S(cv, rrect(0.16, 0.38, 0.84, 0.82, 0.03), '#2a2e36', bv=0.012, gl=0.5, sh=0.5)
    scr = (0.21, 0.43, 0.79, 0.77)
    cv.over('#0a2040', rect(*scr))
    Q = ((scr[0], scr[1]), (scr[2], scr[1]), (scr[2], scr[3]), (scr[0], scr[3]))
    parcels(cv, Q, 4, 3, ('#2a7a4a', '#3a8a5a', '#4a6a2a', '#2a5a7a', '#6a8a3a'), seed=51, ink='#c8ffd8', a=0.8, lw=mw(0.007, 0.0025), hi=(1, 1), hic='#ffd040')
    cv.glow(rect(*scr), '#5affa0', 0.03, 0.15)


# ===================================================================================== World Wonders and the capstone
def orange_slab(cv, x0, y0, x1, y1, seed=1, broken=True, a=1.0, entries=True):
    """A marble cadastral tablet of Orange: white marble, a grid of centuriae, a winding river, ruled 'entries'."""
    rng = np.random.default_rng(seed)
    pts = [(x0, y0 + (y1 - y0) * 0.22), (x0 + (x1 - x0) * 0.16, y0 + (y1 - y0) * 0.06), (x0 + (x1 - x0) * 0.30, y0), (x1, y0), (x1, y1),
           (x0 + (x1 - x0) * 0.58, y1), (x0 + (x1 - x0) * 0.50, y1 - (y1 - y0) * 0.06), (x0 + (x1 - x0) * 0.40, y1), (x0, y1)] if broken else \
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    slab = poly(pts)
    S(cv, slab, vgrad('#f6f4ee', '#c8c4bc', y0, y1), bv=0.012, gl=0.35, sh=0.45, ol=0.5)
    tex(cv, slab, 0.12, 25)
    nx, ny = 6, 4
    W, H = (x1 - x0), (y1 - y0)
    segs = [((x0 + W * i / nx, y0), (x0 + W * i / nx, y1)) for i in range(1, nx)] + [((x0, y0 + H * j / ny), (x1, y0 + H * j / ny)) for j in range(1, ny)]
    cv.over('#6a6a70', lines(segs, mw(0.008, 0.0028)) * slab * 0.8)
    pr = bez3((x0 + W * 0.05, y1), (x0 + W * 0.35, y0 + H * 0.45), (x0 + W * 0.55, y0 + H * 1.05), (x1, y0 + H * 0.15), n=30)
    rv = line(pr, mw(0.03, 0.012))
    cv.over('#9ab8d0', rv * slab * 0.9)
    cv.over('#5a7a98', sub(line(pr, mw(0.04, 0.016)), rv) * slab * 0.8)
    rows = []
    for i in range(nx):
        for j in range(ny):
            if entries and rng.random() < 0.55:
                cx, cy = x0 + W * (i + 0.5) / nx, y0 + H * (j + 0.5) / ny
                rows += [((cx - W * 0.05, cy - H * 0.05), (cx + W * 0.04, cy - H * 0.05)), ((cx - W * 0.05, cy + H * 0.03), (cx + W * 0.02, cy + H * 0.03))]
    cv.over('#8a8680', lines(rows, mw(0.006, 0.0022)) * slab * 0.8)
    return slab


def orange_splash(cv):
    """The marble plan fragments large on a limestone wall; a magistrate and a farmer small below them."""
    cv.fill(vgrad('#e0c494', '#b8945e', 0.0, 0.86))
    tex(cv, band(-1, 2), 0.18, 20)
    cv.over('#9a7a4a', lines([((XL, y), (XR, y)) for y in np.arange(0.10, 0.86, 0.12)] +
                             [((x + 0.08 * (k % 2), 0.10 + 0.12 * k), (x + 0.08 * (k % 2), 0.22 + 0.12 * k)) for k in range(7) for x in np.arange(XL, XR, 0.16)],
                             mw(0.008, 0.003)) * 0.35)
    S(cv, rect(XL, 0.0, XR, 0.06), '#ead6ac', bv=0.006, gl=0.3, sh=0.35)
    for k, (x0, y0, x1, y1) in enumerate(((-0.22, 0.12, 0.30, 0.74), (0.36, 0.10, 0.80, 0.56), (0.86, 0.14, 1.22, 0.70), (0.40, 0.60, 0.74, 0.80))):
        orange_slab(cv, x0, y0, x1, y1, seed=k + 3, broken=True, entries=False)
    cv.over(vgrad('#c8b088', '#9a8058', 0.86, 1.0), band(0.86, 1.02))
    S(cv, rect(XL, 0.85, XR, 0.87), '#d8c098', bv=0.003, gl=0.3, sh=0.3)
    figure(cv, 0.84, 0.97, 0.17, d=-1, pose='point', coat='#f2eee2', robe='#f2eee2', skin=SKINS[1], hat='hair')
    figure(cv, 0.96, 0.97, 0.16, d=-1, pose='stand', coat='#8a6a42', legs='#5a4030', skin=SKINS[3], hat='hair')


@wonder('classical', 'town', people='none', tod='day', horizon=0.70)
def hz_cadastre_of_orange(cv):
    if not ICON:
        orange_splash(cv)
        return
    cv.fill(vgrad('#d8b888', '#a8885a', 0.0, 1.0))
    tex(cv, band(-1, 2), 0.18, 20)
    cv.over('#8a6a40', lines([((0, y), (1, y)) for y in np.arange(0.12, 1.0, 0.16)], mw(0.008, 0.003)) * 0.4)
    orange_slab(cv, 0.10, 0.20, 0.90, 0.84, seed=2)


def napoleonic_splash(cv):
    cv.fill(vgrad('#6aa8e0', '#e0eef4', 0.0, 0.46))
    K.hills(cv, 0.44, '#8aa880', 0.02)
    cv.over(vgrad('#8ab860', '#5a9a3a', 0.44, 1.0), band(0.44, 1.02))
    # hedged fields running away to the village
    for k, x in enumerate(np.arange(-0.9, 2.0, 0.30)):
        cv.over('#2e5a2a', line([(0.5 + (x - 0.5) * 0.10, 0.46), (x, 1.02)], mw(0.02, 0.008)) * 0.8)
    for y in (0.48, 0.53, 0.61):
        cv.over('#2e5a2a', blur(band(y - 0.004 * (1 + (y - 0.44) * 10), y + 0.004 * (1 + (y - 0.44) * 10)), 0.003) * 0.7)
    for (x0, x1, y, c) in ((XL, 0.2, 0.50, '#c8c060'), (0.62, XR, 0.56, '#d0c868')):
        cv.over(c, rect(x0, y - 0.02, x1, y + 0.03) * 0.55)
    # village and church spire
    for (x, w, h, c) in ((0.66, 0.08, 0.06, '#e8dcc4'), (0.76, 0.07, 0.05, '#dcd0b8'), (0.98, 0.08, 0.06, '#e8dcc4'), (0.50, 0.07, 0.05, '#e0d4bc')):
        house(cv, x, 0.46, w, h, wall=c, roof='hip', roofc='#8a5a4a', rh=0.04, windows='none', door=False)
    house(cv, 0.86, 0.46, 0.06, 0.10, wall='#d8ccb0', roof='spire', roofc='#5a5a62', rh=0.14, windows='none', door=False, courses='stone')
    K.tree(cv, 1.14, 0.47, 0.14)
    # the chain stretched across the meadow, ranging poles
    cy0, cy1 = 0.80, 0.70
    for t in np.arange(0, 1, 0.025):
        x, y = -0.12 + 0.46 * t, 0.80 - 0.08 * t + 0.02 * math.sin(math.pi * t)
        D(cv, ring(x, y, 0.006, 0.004, 0.003), '#8a8a90', gl=0.6, ol=0.5)
    for (x, b, h) in ((0.40, 0.72, 0.20), (1.18, 0.66, 0.16)):
        pole = rect(x - 0.005, b - h, x + 0.005, b)
        S(cv, pole, '#f0ece0', bv=0.002, gl=0.3, sh=0.2)
        cv.over('#c8281e', pole * union(*[band(b - h + k * h / 5, b - h + k * h / 5 + h / 10) for k in range(5)]))
    figure(cv, -0.17, 0.86, 0.26, d=1, pose='brace', coat='#6a5a42', legs='#d8d0b8', skin=SKINS[2], hat='cap', hatc='#3a3a42')
    figure(cv, 0.36, 0.76, 0.22, d=-1, pose='hold', coat='#8a6a4a', legs='#d8d0b8', skin=SKINS[1], hat='hair')
    # the surveyor at his plane table, sighting through the alidade
    plane_table(cv, 0.62, 0.70, 0.96, 0.34, seed=61)
    figure(cv, 0.48, 0.97, 0.36, d=1, pose='work', coat='#1e2a4e', legs='#e0d8c0', skin=SKINS[1], hat='bicorne', hatc='#1a1a1e')
    # the mayor with a register under his arm
    P = figure(cv, 0.92, 0.95, 0.33, d=-1, pose='carry', coat='#1a1a22', legs='#2a2a30', skin=SKINS[1], hat='top')
    hx, hy = P['a1'][1]
    S(cv, rect(hx - 0.04, hy - 0.035, hx + 0.03, hy + 0.025), '#5a2a18', bv=0.004, gl=0.4, sh=0.2)
    figure(cv, 1.06, 0.96, 0.30, d=-1, pose='stand', coat='#5a4a3a', legs='#3a3028', skin=SKINS[2], hat='hair')


@wonder('renaissance', 'interior', people='none')
def hz_napoleonic_cadastre(cv):
    if not ICON:
        napoleonic_splash(cv)
        return
    cv.fill(vgrad('#6a4426', '#3a2414', 0.0, 1.0))
    cv.over('#2a180c', lines([((-0.1, y), (1.1, y + 0.1)) for y in np.arange(-0.1, 1.0, 0.12)], mw(0.006, 0.002)) * 0.4)
    Q = ((0.14, 0.14), (0.88, 0.10), (0.92, 0.86), (0.10, 0.90))
    sheet(cv, Q, '#f2e8cc', sh=0.5)
    P = tuple(bil(Q, u, v) for u, v in ((0.05, 0.05), (0.95, 0.05), (0.95, 0.95), (0.05, 0.95)))
    parcels(cv, P, 5, 5, ('#c8dca0', '#d8e4b0', '#e8e0b8', '#b8d090'), seed=71, ink='#5a4a3a', a=0.8)
    rv = river(cv, P, [(0.0, 0.25), (0.35, 0.45), (0.55, 0.05), (1.0, 0.30)], mw(0.035, 0.012), '#7aaee0', edge='#3a6a9a')
    for (u, v) in ((0.32, 0.62), (0.40, 0.66), (0.36, 0.72), (0.46, 0.60)):
        x, y = bil(P, u, v)
        S(cv, rect(x - 0.025, y - 0.018, x + 0.025, y + 0.018), '#d8586a', bv=0.003, gl=0.3, sh=0, ol=0.5)
    x, y = bil(P, 0.56, 0.72)
    S(cv, union(rect(x - 0.06, y - 0.02, x + 0.04, y + 0.02), ell(x + 0.04, y, 0.025)), '#8a8ea8', bv=0.003, gl=0.3, sh=0, ol=0.5)
    chain_coil(cv, 0.70, 0.74, 0.12)


def deed_court_splash(cv):
    wall, floor = '#7a5a3a', '#4a3020'
    room(cv, (0.04, 0.10, 0.96, 0.66), (0.5, 0.40), vgrad('#8a6a48', '#5a4028', 0.0, 0.66), vgrad('#5a3a22', '#2a1a10', 0.66, 1.0), ceil='#4a3422')
    # tall windows on the back wall, the city plan between them
    for x in (0.10, 0.82):
        window_lit(cv, x, 0.14, x + 0.10, 0.56, col='#dce8f0', frame='#3a2a1a')
    for x in (-0.18, 1.20):
        window_lit(cv, x - 0.05, 0.06, x + 0.05, 0.62, col='#d8e4ec', frame='#3a2a1a')
    Q = ((0.26, 0.14), (0.74, 0.14), (0.74, 0.50), (0.26, 0.50))
    S(cv, rect(0.24, 0.12, 0.76, 0.52), '#3a2414', bv=0.006, gl=0.3, sh=0.4)
    sheet(cv, Q, '#ece2c4', sh=0)
    parcels(cv, Q, 9, 5, ('#e8dcc0', '#f0d0c0', '#d8e0c0'), seed=81, a=0.6)
    river(cv, Q, [(0.0, 0.70), (0.35, 0.55), (0.65, 0.90), (1.0, 0.72)], mw(0.02, 0.012), '#6a98c8')
    # gaslight
    for x in (0.20, 0.80, -0.06, 1.06):
        thin(cv, line([(x, 0.24), (x, 0.30)], 0.004), '#3a3028', sh=0)
        glowdot(cv, x, 0.23, 0.012, '#ffe090', 0.9)
        lightpool(cv, x, 0.30, 0.18, '#ffc860', 0.25)
    # clerks at sloping desks with huge registers
    for (x, b, s, d) in ((0.12, 0.74, 0.26, 1), (0.40, 0.72, 0.24, 1), (0.66, 0.72, 0.24, -1), (-0.14, 0.78, 0.28, 1)):
        S(cv, rect(x - d * 0.06 - 0.03, b - s * 0.30, x - d * 0.06 + 0.03, b), '#3a2414', bv=0.003, sh=0.2)
        figure(cv, x - d * 0.04, b, s, d=d, pose='sit', coat='#1e1e26', legs='#2a2a30', skin=SKINS[1], hat='hair')
        sloped_desk(cv, x + d * 0.10, b, 0.11, s * 0.85)
    S(cv, rect(0.88, 0.60, 1.08, 0.74), '#4a2e18', bv=0.006, gl=0.3, sh=0.4)
    ledger_stack(cv, 0.90, 1.06, 0.60, 4, 0.04, ('#2a4a2e', '#5a2a1e', '#3a3a2a'))
    # the counter in front: the registrar hands a sealed certificate to a gentleman in a top hat
    figure(cv, 0.40, 0.98, 0.42, d=1, pose='offer', coat='#14141a', legs='#1e1e24', skin=SKINS[1], hat='hair', hatc='#8a8a8a')
    S(cv, rect(0.26, 0.80, 0.70, 0.84), '#6a4426', bv=0.006, gl=0.4, sh=0.4)
    S(cv, rect(0.28, 0.84, 0.68, 1.02), vgrad('#4a2e18', '#2a1a0c', 0.84, 1.0), bv=0.006, gl=0.2, sh=0.4)
    D(cv, union(rect(0.32, 0.87, 0.46, 0.98), rect(0.50, 0.87, 0.64, 0.98)), '#3a2412', depth=-1)
    S(cv, rect(0.70, 0.80, 0.72, 1.02), '#2a1a0c', bv=0.002, sh=0.1)
    S(cv, rot(rect(0.50, 0.66, 0.64, 0.71), -6, 0.57, 0.685), PAPER, bv=0.003, gl=0.3, sh=0.3)
    wax(cv, 0.585, 0.695, 0.016, '#c0281e', tl=1.2)
    figure(cv, 0.80, 0.98, 0.50, d=-1, pose='offer', coat='#2a2a3a', legs='#3a3a44', skin=SKINS[0], hat='top', hatc='#141418')
    thin(cv, line([(0.88, 0.98), (0.90, 0.74)], 0.005), '#1a1a1a', sh=0.2)


@wonder('renaissance', 'town', national=True, people='none', tod='day', horizon=0.86)
def hz_capstone_deed(cv):
    if not ICON:
        deed_court_splash(cv)
        return
    for x in (0.08, 0.92):
        S(cv, rect(x - 0.10, 0.10, x + 0.10, 0.90), '#8a8a84', bv=0.01, gl=0.2, sh=0.3)
    op = stone_door(cv, 0.50, 0.90, 0.72, 0.62, stone='#a8a69e')
    def inner(c):
        c.fill(vgrad('#3a2414', '#1a0e08', 0.4, 0.9))
        lightpool(c, 0.5, 0.62, 0.20, '#ffc860', 0.5)
        S(c, poly([(0.44, 0.90), (0.56, 0.90), (0.53, 0.70), (0.47, 0.70)]), '#5a3418', bv=0.004, gl=0.3, sh=0.3)
        S(c, poly([(0.36, 0.66), (0.64, 0.66), (0.68, 0.74), (0.32, 0.74)]), '#7a2a1e', bv=0.008, gl=0.4, sh=0.4)
        S(c, poly([(0.38, 0.62), (0.62, 0.62), (0.64, 0.68), (0.36, 0.68)]), '#f2e6c4', bv=0.004, gl=0.3, sh=0.2)
        c.over('#c8a040', union(rect(0.36, 0.665, 0.39, 0.74), rect(0.61, 0.665, 0.64, 0.74)))
    inside(cv, op, inner)
    # key and scroll carved in the pediment, gilded
    kb = union(ring(0.36, 0.36, 0.028, 0.028, 0.014), rect(0.385, 0.352, 0.50, 0.368), rect(0.47, 0.368, 0.48, 0.39), rect(0.49, 0.368, 0.50, 0.385))
    S(cv, kb, GOLD, bv=0.005, gl=0.7, sh=0.25)
    S(cv, union(rect(0.53, 0.335, 0.64, 0.375), ell(0.53, 0.355, 0.012, 0.022), ell(0.64, 0.355, 0.012, 0.022)), GOLD, bv=0.006, gl=0.6, sh=0.2)
    S(cv, rect(0.04, 0.88, 0.96, 0.94), '#9a9890', bv=0.006, gl=0.3, sh=0.3)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_jd', procs=4)
