"""Round 14 "Cavalcade" - thread JE, the Desk (offices and clerical work): 4 technology icons, 10 buildings, 2 World
Wonders (Somerset House, the Larkin Administration Building) and the capstone (Central Records Office), icon +
splash from one scene for the wonders.  Requests: content/r14/staging/JE/_work/art_JE.tsv.  Painter r14-art-w2,
2026-12-06.  Writing is drawn as wavy strokes and dashes - nothing readable, no digits; no logos, no likenesses;
technology icons carry no seal (decision 33).

    python icons_r14_je.py [ids] --procs 4                                                         -> out/r14_je/icon
    $env:PAINT_MODE='splash'; python icons_r14_je.py [ids] --procs 4; Remove-Item Env:PAINT_MODE   -> out/r14_je/splash
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r11kit import *          # noqa: F401,F403
from icons_r11_wm import figure, crowd, tex, specks                             # noqa: F401
from icons_r8_world_b import ridge, blob, curve                                 # noqa: F401
from icons_r12_ke import water                                                  # noqa: F401
from icons_r11_ea import screen                                                 # noqa: F401
from icons_r8_threads_a import room, busts                                      # noqa: F401

ICONS = {}
tech, building, wonder, unit, civic, promo, event = kinds(ICONS)
XL, XR = XMIN - 0.05, XMAX + 0.05
PORTLAND = '#ece6d6'
LARKIN = '#7a2e22'


# ===================================================================================== shared motifs
def script(cv, x0, x1, y0, y1, n, col='#4a2a14', a=0.85, w=None, mirror=False, seed=0):
    """lines of handwriting as wavy strokes (unreadable on purpose)"""
    rng = np.random.default_rng(seed)
    m = Z()
    for y in np.linspace(y0, y1, n):
        L = (x1 - x0) * (0.7 + 0.3 * rng.random())
        xs = np.linspace(x0, x0 + L, 24)
        ph = rng.random() * 6
        pts = [(x if not mirror else x1 - (x - x0), y + (y1 - y0) / n * 0.18 * math.sin(i * 1.7 + ph)) for i, x in enumerate(xs)]
        m = union(m, line(pts, w or mw(0.007, 0.0025)))
    cv.over(col, m * a)


def typewriter(cv, x, y, s, col='#1a1a1e'):
    """a black office typewriter seen from the front: body, keyboard rows, platen, a sheet"""
    S(cv, rect(x - s * 0.16, y - s * 0.40, x + s * 0.16, y - s * 0.16), '#f4f0e4', bv=s * 0.01, gl=0.2, sh=0.2)
    S(cv, poly([(x - s * 0.5, y), (x + s * 0.5, y), (x + s * 0.42, y - s * 0.2), (x - s * 0.42, y - s * 0.2)]), col, bv=s * 0.05, gl=0.6, sh=0.4, ol=0.6)
    S(cv, rrect(x - s * 0.46, y - s * 0.28, x + s * 0.46, y - s * 0.18, s * 0.05), '#2a2a30', bv=s * 0.03, gl=0.6, sh=0.3)
    for r in range(2):
        for k in np.linspace(-0.36, 0.36, 7 - r):
            cv.over('#d8d4c8', ell(x + k * s, y - s * (0.06 + 0.07 * r), s * 0.03, s * 0.022) * 0.9)


def ledger(cv, x, base, w, h, cover='#2a4a3a', bands=4):
    """a tall bound ledger standing, its spine toward us with raised bands (no digits)"""
    S(cv, rect(x - w / 2, base - h, x + w / 2, base), hgrad(lighten(cover, 0.15), darken(cover, 0.35), x - w / 2, x + w / 2), bv=w * 0.12, gl=0.4, sh=0.4, ol=0.6)
    for k in range(bands):
        y = base - h + h * (k + 1) / (bands + 1)
        S(cv, rect(x - w / 2, y - h * 0.02, x + w / 2, y + h * 0.02), '#c8a040', bv=0.003, gl=0.6, sh=0.1)
    D(cv, rect(x - w * 0.3, base - h * 0.88, x + w * 0.3, base - h * 0.80), '#b02a24')


def shelves_of(cv, x0, x1, y0, y1, rows, item_w, cols=('#7a3a2a', '#3a4a6a', '#5a4a2a', '#2a4a3a'), frame='#2a2a2e', boxes=False):
    """shelving filled with bound volumes (or identical archive boxes)"""
    rng = cv.rng
    S(cv, rect(x0, y0, x1, y1), frame, bv=0.004, gl=0.2, sh=0.4)
    hh = (y1 - y0) / rows
    for r in range(rows):
        top, bot = y0 + r * hh + hh * 0.12, y0 + (r + 1) * hh - hh * 0.06
        x = x0 + 0.006
        while x < x1 - item_w:
            w = item_w * (1.0 if boxes else 0.7 + 0.6 * rng.random())
            col = '#b8946a' if boxes else cols[int(rng.integers(len(cols)))]
            S(cv, rect(x, top + (0 if boxes else hh * 0.1 * rng.random()), min(x + w, x1 - 0.004), bot), col, bv=0.003, gl=0.3, sh=0.15, ol=0.4)
            if boxes:
                D(cv, rect(x + w * 0.3, top + (bot - top) * 0.25, x + w * 0.7, top + (bot - top) * 0.45), '#f2ead6')
            x += w + 0.003
        S(cv, rect(x0, bot, x1, bot + hh * 0.06), lighten(frame, 0.2), bv=0.002, sh=0.2)


# ===================================================================================== technologies
@tech('renaissance', mark=False)
def hz_tech_document_copying(cv):
    """the letter-copy: a written sheet and its faint mirror-image copy on thin tissue, a quill across both"""
    S(cv, rot(rect(0.10, 0.18, 0.56, 0.84), 4, 0.33, 0.51), '#f4ead0', bv=0.006, gl=0.2, sh=0.4, ol=0.5)
    script(cv, 0.15, 0.51, 0.26, 0.76, 9, seed=1)
    tis = rot(rect(0.46, 0.14, 0.90, 0.80), -5, 0.68, 0.47)
    S(cv, tis, '#e4e4e8', bv=0.004, gl=0.3, sh=0.3, ol=0.4)
    cv.over('#f8f8fa', tis * 0.3)
    script(cv, 0.51, 0.86, 0.22, 0.72, 9, col='#8a7a8a', a=0.55, mirror=True, seed=1)
    quill(cv, 0.52, 0.56, 0.78, ang=-38, ink=False)


@tech('industrial', mark=False)
def hz_tech_vertical_filing(cv):
    """the vertical file: a tall steel cabinet, one drawer out, tabbed folders standing in it"""
    cx = 0.44
    S(cv, rect(cx - 0.20, 0.08, cx + 0.20, 0.94), hgrad('#b8bec6', '#5a606a', cx - 0.2, cx + 0.2), bv=0.02, gl=0.5, sh=0.45, ol=0.6)
    for k, y in enumerate((0.10, 0.30, 0.50, 0.72)):
        if k == 1:
            continue
        D(cv, rect(cx - 0.17, y + 0.01, cx + 0.17, y + 0.18), '#9aa0a8')
        S(cv, rrect(cx - 0.06, y + 0.07, cx + 0.06, y + 0.10, 0.01), '#d8dce2', bv=0.004, gl=0.8, sh=0.2)
        D(cv, rect(cx - 0.03, y + 0.03, cx + 0.03, y + 0.06), '#f2ead6')
    # the open drawer, drawn forward and lower right
    D(cv, rect(cx - 0.17, 0.31, cx + 0.17, 0.48), '#1a1c20', depth=-1)
    x0, x1, y0, y1 = cx - 0.12, cx + 0.42, 0.40, 0.62
    for i, x in enumerate(np.linspace(x0 + 0.04, x1 - 0.06, 9)):
        S(cv, poly([(x, y1 - 0.04), (x + 0.05, y1 - 0.04), (x + 0.05, y0 - 0.05 + 0.01 * (i % 2)), (x, y0 - 0.03)]), '#e8c878' if i % 3 else '#f2ead6',
          bv=0.004, gl=0.2, sh=0.2, ol=0.45)
        S(cv, rect(x + (0.0 if i % 2 else 0.02), y0 - 0.08, x + (0.025 if i % 2 else 0.045), y0 - 0.04), '#f2ead6' if i % 3 else '#e8c878', bv=0.002, sh=0.1, ol=0.4)
    S(cv, poly([(x0, y0 + 0.02), (x1, y0 + 0.02), (x1, y1), (x0, y1)]), hgrad('#c8ced6', '#7a808a', x0, x1), bv=0.012, gl=0.5, sh=0.45, ol=0.6)
    S(cv, rrect(x1 - 0.18, y0 + 0.10, x1 - 0.06, y0 + 0.13, 0.01), '#e8ecf0', bv=0.004, gl=0.8, sh=0.2)


@tech('atomic', mark=False)
def hz_tech_office_management(cv):
    """the planned open office from above: clusters of desks among potted plants and curved screens"""
    cv.over('#d8ccb0', rect(0.06, 0.06, 0.94, 0.94))
    for (cx, cy) in ((0.30, 0.30), (0.70, 0.30), (0.30, 0.70), (0.70, 0.70)):
        for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            x, y = cx + dx * 0.065, cy + dy * 0.05
            S(cv, rect(x - 0.06, y - 0.045, x + 0.06, y + 0.045), '#f2eee4', bv=0.006, gl=0.3, sh=0.35, ol=0.5)
            S(cv, ell(x + dx * 0.05, y + dy * 0.065, 0.025, 0.025), '#4a6a8a', bv=0.006, gl=0.4, sh=0.3)
        S(cv, line([(cx - 0.12, cy - 0.005), (cx, cy + 0.01), (cx + 0.12, cy - 0.005)], 0.022), '#7a8a7a', bv=0.006, gl=0.3, sh=0.3)
    for (x, y) in ((0.5, 0.5), (0.12, 0.5), (0.88, 0.5), (0.5, 0.12), (0.5, 0.88)):
        S(cv, ell(x, y, 0.065, 0.065), '#3a8a3a', bv=0.03, gl=0.3, sh=0.4, ol=0.5)
        cv.over('#5aaa4a', star(x, y, 0.05, 7, 0.5) * 0.7)


@tech('atomic', mark=False)
def hz_tech_telework(cv):
    """work from home: a laptop open on a small wooden table by the window, a cup, the city far off"""
    wm = rect(0.10, 0.08, 0.90, 0.56)
    cv.over(vgrad('#9ac0e0', '#e8eef2', 0.08, 0.56), wm)
    for i, x in enumerate(np.linspace(0.14, 0.86, 9)):
        h = 0.06 + 0.10 * ((i * 5) % 4) / 3
        cv.over('#8a96a6', rect(x - 0.035, 0.56 - h, x + 0.035, 0.56) * wm)
    thin(cv, lines([((0.10, 0.08), (0.90, 0.08)), ((0.10, 0.08), (0.10, 0.56)), ((0.90, 0.08), (0.90, 0.56)), ((0.50, 0.08), (0.50, 0.56)), ((0.10, 0.32), (0.90, 0.32))], 0.018), '#f2eee4', sh=0.3)
    S(cv, rect(0.04, 0.70, 0.96, 0.78), vgrad('#c8905a', '#8a5a30', 0.70, 0.78), bv=0.01, gl=0.4, sh=0.45)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.02, 0.78, x + 0.02, 0.98), '#7a4e2a', bv=0.006, sh=0.3)
    sm = poly([(0.28, 0.70), (0.62, 0.70), (0.66, 0.40), (0.32, 0.40)])
    S(cv, poly([(0.26, 0.68), (0.64, 0.68), (0.68, 0.36), (0.30, 0.36)]), '#3a3e46', bv=0.01, gl=0.5, sh=0.4)
    cv.glow(sm, '#5ab8ff', 0.04, 0.5)
    cv.over(vgrad('#7ad0ff', '#2a6ab8', 0.40, 0.70), sm)
    S(cv, poly([(0.20, 0.71), (0.70, 0.71), (0.74, 0.76), (0.16, 0.76)]), '#9aa0a8', bv=0.008, gl=0.6, sh=0.4)
    S(cv, union(rect(0.76, 0.58, 0.86, 0.71), ell(0.81, 0.71, 0.05, 0.015)), '#f2f2ee', bv=0.01, gl=0.5, sh=0.4)
    cv.over('#6a3a1e', ell(0.81, 0.585, 0.045, 0.012))
    thin(cv, arc(0.87, 0.64, 0.025, 0.03, 270, 450, 0.012), '#f2f2ee', sh=0.2)


# ===================================================================================== buildings, Document Copying (Renaissance)
@building('renaissance', 'interior')
def hz_scriveners_office(cv):
    """a scrivener's tall sloping desk, quill in the inkwell, a long written sheet hanging over its edge"""
    cv.fill(vgrad('#b89a70', '#7a5a3a', 0.0, 0.80))
    cv.over(vgrad('#6a4a2a', '#3a2614', 0.80, 1.0), band(0.80, 1.02))
    for x in (0.22, 0.78):
        S(cv, rect(x - 0.03, 0.46, x + 0.03, 0.96), '#4a2e18', bv=0.008, gl=0.3, sh=0.4)
    S(cv, rect(0.20, 0.86, 0.80, 0.89), '#4a2e18', bv=0.004, sh=0.3)
    top = poly([(0.10, 0.50), (0.90, 0.50), (0.84, 0.28), (0.16, 0.28)])
    S(cv, top, vgrad('#7a4e2a', '#4a2e18', 0.28, 0.5), bv=0.012, gl=0.4, sh=0.45, ol=0.6)
    sheet = poly([(0.30, 0.30), (0.62, 0.30), (0.64, 0.50), (0.62, 0.84), (0.34, 0.86), (0.32, 0.50)])
    S(cv, sheet, vgrad('#f4e8c8', '#d8c498', 0.3, 0.86), bv=0.006, gl=0.2, sh=0.35, ol=0.5)
    script(cv, 0.35, 0.60, 0.34, 0.80, 11, col='#2a1a10', seed=3)
    S(cv, ell(0.76, 0.30, 0.05, 0.03), '#1a1a1e', bv=0.008, gl=0.6, sh=0.3)
    S(cv, rect(0.72, 0.30, 0.80, 0.34), '#2a2a30', bv=0.006, gl=0.6, sh=0.3)
    quill(cv, 0.80, 0.16, 0.34, ang=-62, ink=False)


@building('renaissance', 'interior')
def hz_copying_room(cv):
    """the cast-iron copying press: a screw and crossbar over a plate, a thick copy-book of thin pages under it"""
    cv.fill(vgrad('#d8c8a8', '#a8946e', 0.0, 0.84))
    cv.over(vgrad('#7a5a3a', '#4a3420', 0.84, 1.0), band(0.84, 1.02))
    S(cv, rect(0.10, 0.80, 0.90, 0.90), '#5a3a20', bv=0.01, gl=0.3, sh=0.45)
    iron = '#2a2a2e'
    S(cv, union(rect(0.16, 0.74, 0.84, 0.80), rect(0.18, 0.36, 0.28, 0.76), rect(0.72, 0.36, 0.82, 0.76),
                rrect(0.14, 0.28, 0.86, 0.40, 0.04)), vgrad('#4a4a52', '#141418', 0.28, 0.8), bv=0.02, gl=0.5, sh=0.45, ol=0.6)
    cv.over('#c8a040', lines([((0.18, 0.34), (0.82, 0.34)), ((0.20, 0.72), (0.80, 0.72))], 0.008) * 0.9)
    S(cv, ell(0.50, 0.34, 0.07, 0.05), '#c8a040', bv=0.01, gl=0.8, sh=0.2)
    S(cv, rect(0.47, 0.12, 0.53, 0.52), hgrad('#8a8e96', '#3a3e46', 0.47, 0.53), bv=0.008, gl=0.7, sh=0.3)
    cv.over('#1a1a1e', lines([((0.47, y), (0.53, y + 0.015)) for y in np.arange(0.12, 0.28, 0.025)], 0.004) * 0.7)
    S(cv, rect(0.20, 0.10, 0.80, 0.14), iron, bv=0.008, gl=0.6, sh=0.4)
    for x in (0.20, 0.80):
        S(cv, ell(x, 0.12, 0.04, 0.04), '#c8a040', bv=0.01, gl=0.8, sh=0.3)
    S(cv, rect(0.30, 0.52, 0.70, 0.57), '#3a3a40', bv=0.008, gl=0.5, sh=0.3)
    S(cv, rect(0.30, 0.57, 0.70, 0.74), '#6a2a22', bv=0.01, gl=0.3, sh=0.3)
    cv.over('#f2ead6', lines([((0.31, y), (0.69, y)) for y in np.arange(0.585, 0.73, 0.012)], 0.004) * 0.9)


@building('renaissance', 'town', tod='day', horizon=0.86)
def hz_stationers_shop(cv):
    """a stationer's window: reams of paper, bottles of ink and bound ledgers under a striped awning"""
    S(cv, rect(0.04, 0.06, 0.96, 0.92), '#2a3a6a', bv=0.01, gl=0.2, sh=0.4, ol=0.6)
    win = rect(0.12, 0.34, 0.88, 0.80)
    cv.over(vgrad('#f2e8d0', '#c8b48a', 0.34, 0.80), win)
    for (x0, n) in ((0.16, 6), (0.62, 5)):                                              # reams of paper
        for k in range(n):
            S(cv, rect(x0, 0.76 - 0.035 * (k + 1), x0 + 0.20, 0.76 - 0.035 * k), '#f8f4ea' if k % 2 else '#ece4d0', bv=0.003, gl=0.2, sh=0.15, ol=0.4)
            cv.over('#c83a2a' if k % 2 else '#3a5a9a', rect(x0 + 0.08, 0.76 - 0.035 * (k + 1), x0 + 0.11, 0.76 - 0.035 * k) * 0.8)
    for (x, c) in ((0.42, '#1a1a3a'), (0.48, '#3a1a1a'), (0.54, '#1a2a1a')):           # ink bottles
        S(cv, union(rect(x - 0.025, 0.66, x + 0.025, 0.76), rect(x - 0.01, 0.62, x + 0.01, 0.66)), c, bv=0.008, gl=0.8, sh=0.3)
    for (x, c) in ((0.40, '#7a2a22'), (0.46, '#2a4a3a'), (0.52, '#5a3a1e'), (0.58, '#2a3a6a')):   # ledgers on the shelf
        S(cv, rect(x - 0.025, 0.40, x + 0.025, 0.56), c, bv=0.006, gl=0.4, sh=0.2)
        cv.over('#c8a040', rect(x - 0.025, 0.45, x + 0.025, 0.46) * 0.9)
    S(cv, rect(0.12, 0.56, 0.88, 0.58), '#5a3a1e', bv=0.003, sh=0.2)
    thin(cv, lines([((0.12, 0.34), (0.88, 0.34)), ((0.12, 0.80), (0.88, 0.80)), ((0.12, 0.34), (0.12, 0.80)), ((0.88, 0.34), (0.88, 0.80)), ((0.36, 0.34), (0.36, 0.80)), ((0.64, 0.34), (0.64, 0.80))], 0.012), '#1e2a4a', sh=0.2)
    cv.add('#ffffff', poly([(0.14, 0.36), (0.24, 0.36), (0.16, 0.50)]) * 0.3)
    awning(cv, 0.02, 0.98, 0.14, col='#c83a2a', stripe='#f4ece0', drop=0.14)


# ===================================================================================== Somerset House
def barge(cv, x, wl, s, d=1):
    """a Thames sailing barge: a low black hull, a tall mast, a red-brown spritsail and a foresail"""
    hull = poly([(x - s * 0.5, wl - s * 0.08), (x + s * 0.5, wl - s * 0.08), (x + s * 0.44 * 1, wl + s * 0.02), (x - s * 0.46, wl + s * 0.02)])
    S(cv, hull, '#2a2420', bv=0.004, gl=0.3, sh=0.35, ol=0.55)
    mx = x - d * s * 0.05
    thin(cv, line([(mx, wl - s * 0.08), (mx, wl - s * 0.95)], s * 0.025), '#4a3020', sh=0.2)
    S(cv, poly([(mx + d * s * 0.02, wl - s * 0.90), (mx + d * s * 0.02, wl - s * 0.14), (mx - d * s * 0.42, wl - s * 0.14), (mx - d * s * 0.40, wl - s * 0.72)]),
      vgrad('#b0583a', '#7a3220', wl - s * 0.9, wl - s * 0.14), bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    thin(cv, line([(mx + d * s * 0.02, wl - s * 0.14), (mx - d * s * 0.40, wl - s * 0.74)], s * 0.012), '#3a2414', sh=0)
    S(cv, poly([(mx + d * s * 0.04, wl - s * 0.86), (mx + d * s * 0.04, wl - s * 0.14), (x + d * s * 0.48, wl - s * 0.12)]), '#a8603e', bv=0.005, gl=0.2, sh=0.3, ol=0.5)


# ===================================================================================== Somerset House body
def somerset(cv, cx, wl, s, wide=False):
    """the river front of Somerset House (Chambers, 1776-96): an arcaded rusticated base with water gates rising from
    the river, a terrace, a long pale front with a pedimented centre and a small dome"""
    P = lambda u, v: (cx + u * s, wl + v * s)
    hw = 1.10 if wide else 0.48
    base = rect(*P(-hw, -0.22), *P(hw, 0.0))
    S(cv, base, vgrad('#d8d0bc', '#9a927e', wl - s * 0.22, wl), bv=0.006, gl=0.2, sh=0.4, ol=0.55)
    cv.over('#8a8270', lines([(P(-hw, -v), P(hw, -v)) for v in (0.05, 0.10, 0.15)], mw(0.004, 0.0015)) * base * 0.5)
    n = 15 if wide else 7
    for i, u in enumerate(np.linspace(-hw + hw / n, hw - hw / n, n)):
        big = abs(u) < 0.01
        r = s * (0.075 if big else 0.045)
        a = union(rect(*P(u - r / s, -0.10 if big else -0.07), *P(u + r / s, 0.0)), ell(*P(u, -0.10 if big else -0.07), r, r) * band(-9, wl - s * (0.10 if big else 0.07)))
        D(cv, a, '#2a2a30', depth=-1)
    S(cv, rect(*P(-hw, -0.25), *P(hw, -0.22)), '#e8e2d2', bv=0.004, sh=0.3)
    thin(cv, lines([(P(u, -0.25), P(u, -0.28)) for u in np.arange(-hw, hw, 0.03)], mw(0.006, 0.002)), '#e8e2d2', sh=0)
    fw = hw * (0.92 if wide else 0.96)
    front = rect(*P(-fw, -0.56), *P(fw, -0.25))
    S(cv, front, vgrad('#f4f0e6', '#c8c0aa', wl - s * 0.56, wl - s * 0.25), bv=0.006, gl=0.2, sh=0.35, ol=0.55)
    for row, v in enumerate((-0.30, -0.42, -0.51)):
        for u in np.arange(-fw + 0.04, fw - 0.02, 0.06 if wide else 0.075):
            if abs(u) < 0.12:
                continue
            hh = 0.06 if row < 2 else 0.035
            D(cv, rect(*P(u - 0.015, v - hh), *P(u + 0.015, v)), '#3a3e48', depth=-1)
    # the centre: columns, pediment, the small dome on its drum
    S(cv, rect(*P(-0.14, -0.60), *P(0.14, -0.25)), '#f6f2e8', bv=0.006, gl=0.2, sh=0.3, ol=0.5)
    for u in np.linspace(-0.11, 0.11, 4):
        S(cv, rect(*P(u - 0.014, -0.55), *P(u + 0.014, -0.30)), hgrad('#ffffff', '#c8c0aa', cx + (u - 0.014) * s, cx + (u + 0.014) * s), bv=0.004, gl=0.3, sh=0.2)
    S(cv, poly([P(-0.17, -0.60), P(0.0, -0.68), P(0.17, -0.60)]), '#f2ece0', bv=0.006, gl=0.2, sh=0.3, ol=0.55)
    S(cv, rect(*P(-0.06, -0.76), *P(0.06, -0.68)), '#e8e2d2', bv=0.004, sh=0.2)
    S(cv, ell(*P(0.0, -0.76), s * 0.07, s * 0.07) * band(-9, wl - s * 0.76), '#8a9a98', bv=0.01, gl=0.5, sh=0.3)
    S(cv, rect(*P(-0.012, -0.87), *P(0.012, -0.82)), '#e8e2d2', bv=0.002, sh=0.1)
    S(cv, rect(*P(-fw - 0.01, -0.58), *P(fw + 0.01, -0.555)), '#e8e2d2', bv=0.004, sh=0.2)


@wonder('renaissance', 'river', tod='day', horizon=0.40, ground='#7a8a6a', people='none', clouds=0.4)
def hz_somerset_house(cv):
    """Somerset House, London (Sir William Chambers, from 1776): built for government offices - the Navy Board, the
    tax offices, the learned societies - its river front stood on arches in the Thames before the Embankment."""
    wl = 0.78 if ICON else 0.74
    cv.over(vgrad('#8a9a90', '#4a5a52', wl, 1.0), band(wl - 0.005, 1.02))
    water(cv, band(wl, 1.02), '#8a9a90', '#4a5a52', wl, 1.0, n=14, a=0.3)
    if not ICON:
        for x in np.linspace(XL, XR, 18):
            h = 0.05 + 0.05 * ((x * 31) % 1)
            house(cv, x, 0.50, 0.08, h, wall='#a8a090', roof='gable', roofc='#6a5a4a', windows='rows', door=False)
        cv.over('#b8c4cc', band(0.30, 0.51) * 0.45)
        S(cv, rect(-0.26, 0.48, -0.22, 0.30), '#b8b0a0', bv=0.004, sh=0.2) if False else None
    somerset(cv, 0.5, wl, 0.74 if ICON else 0.52, wide=not ICON)
    cv.add('#e8e4d8', blur(rect(0.06, wl + 0.01, 0.94, wl + 0.10), 0.02) * 0.15)
    if not ICON:
        for (x, k, d_) in ((-0.12, 'sail', 1), (0.30, 'rowing', 1), (0.82, 'rowing', -1), (1.12, 'sail', -1)):
            if k == 'sail':
                barge(cv, x, 0.90, 0.22, d=d_)
            else:
                boat(cv, x, 0.88, 0.10, d=d_, hull='#5a3a20')
        for (x, h, c) in ((0.10, 'tricorn', '#2a2a4a'), (0.16, 'bicorne', '#1e2a5a'), (0.62, 'tricorn', '#5a3a2a'), (0.86, 'bicorne', '#1e2a5a'), (0.92, 'tricorn', '#3a3a3a')):
            person(cv, x, 0.615, 0.075, d=1 if x < 0.5 else -1, pose='walk', coat=c, legs='#e8e2d2', head=h)


# ===================================================================================== buildings, Vertical Filing (Industrial)
@building('industrial', 'hall')
def hz_clerical_office(cv):
    """the clerks' hall: rows of small desks with black typewriters under tall arched windows"""
    room(cv, (0.32, 0.20, 0.68, 0.56), (0.5, 0.40), vgrad('#e8dcc4', '#c8b898', 0.0, 0.6), vgrad('#8a6a48', '#4a3420', 0.5, 1.0), ceil='#d8ccb0')
    for side in (-1, 1):
        for f in (0.0, 0.45, 0.75):
            x = 0.5 + side * (0.20 + 0.28 * f)
            y0, y1 = 0.22 - 0.16 * f, 0.50 + 0.10 * f
            w = 0.03 + 0.05 * f
            m = union(rect(x - w, y0 + w, x + w, y1), ell(x, y0 + w, w, w * 1.2) * band(-9, y0 + w))
            cv.over('#f4f8ff', m)
            cv.glow(m, '#fff8e0', 0.03, 0.3)
    for row in range(3):
        f = row / 2
        y = 0.60 + 0.16 * f
        for side in (-1, 1):
            x = 0.5 + side * (0.10 + 0.18 * f)
            w = 0.06 + 0.07 * f
            S(cv, rect(x - w, y, x + w, y + 0.02 + 0.02 * f), '#7a4e2a', bv=0.004, gl=0.3, sh=0.35)
            for k in (-1, 1):
                S(cv, rect(x + k * w * 0.8 - 0.006, y + 0.02, x + k * w * 0.8 + 0.006, y + 0.08 + 0.08 * f), '#4a2e18', bv=0.002, sh=0.2)
            typewriter(cv, x, y + 0.002, 0.10 + 0.10 * f)


@building('industrial', 'interior')
def hz_filing_registry(cv):
    """the card index: a long wooden drawer of upright cards with a brass pull, one card lifted out"""
    cv.fill(vgrad('#3a4a3a', '#1e2a20', 0.0, 1.0))
    x0, x1 = 0.10, 0.90
    S(cv, poly([(x0, 0.56), (x1, 0.40), (x1, 0.62), (x0, 0.90)]), vgrad('#c8904a', '#7a4e20', 0.4, 0.9), bv=0.012, gl=0.4, sh=0.45, ol=0.6)
    S(cv, poly([(x0, 0.56), (x0 + 0.06, 0.52), (x0 + 0.06, 0.84), (x0, 0.90)]), '#a8743a', bv=0.008, gl=0.3, sh=0.3)
    for i, t in enumerate(np.linspace(0.06, 0.95, 30)):
        x = x0 + 0.06 + (x1 - x0 - 0.06) * t
        ytop = 0.52 - 0.15 * t - (0.03 if i % 7 == 0 else 0.0)
        S(cv, poly([(x - 0.012, ytop + 0.04), (x + 0.008, ytop), (x + 0.008, ytop + 0.12), (x - 0.012, ytop + 0.16)]), '#f8f4ea', bv=0.002, gl=0.2, sh=0.15, ol=0.35)
        if i % 7 == 0:
            cv.over('#c8a040', rect(x - 0.01, ytop + 0.005, x + 0.006, ytop + 0.02) * 0.9)
    S(cv, poly([(x0 + 0.06, 0.52), (x1, 0.37), (x1, 0.42), (x0 + 0.06, 0.57)]) * 0.0 + Z(), '#000000', bv=0)
    S(cv, ell(x0 + 0.03, 0.73, 0.03, 0.05), '#d8b040', bv=0.01, gl=0.9, sh=0.3)
    S(cv, rot(rect(0.50, 0.10, 0.72, 0.28), -10, 0.61, 0.19), '#fcfaf2', bv=0.006, gl=0.3, sh=0.45, ol=0.5)
    cv.over('#c83a2a', rot(rect(0.50, 0.12, 0.72, 0.13), -10, 0.61, 0.19) * 0.8)
    cv.over('#7a8a9a', rot(lines([((0.52, y), (0.68, y)) for y in (0.17, 0.20, 0.23)], 0.004), -10, 0.61, 0.19) * 0.6)


@building('industrial', 'workshop')
def hz_duplicating_room(cv):
    """a hand-cranked stencil duplicator: a big inked drum on a green body, fresh copies fanning out"""
    S(cv, rect(0.10, 0.70, 0.80, 0.90), vgrad('#3a6a4a', '#1e3a28', 0.7, 0.9), bv=0.015, gl=0.4, sh=0.45, ol=0.6)
    for x in (0.16, 0.74):
        S(cv, rect(x - 0.04, 0.38, x + 0.04, 0.72), '#2e5a3e', bv=0.01, gl=0.4, sh=0.4)
    S(cv, rrect(0.16, 0.36, 0.74, 0.62, 0.13), vgrad('#3a3a40', '#0e0e12', 0.36, 0.62), bv=0.04, gl=0.6, sh=0.45, ol=0.6)
    cv.add('#ffffff', line([(0.24, 0.42), (0.66, 0.42)], 0.012) * 0.3)
    S(cv, ell(0.78, 0.49, 0.05, 0.05), '#c8ccd2', bv=0.01, gl=0.8, sh=0.3)
    thin(cv, line([(0.78, 0.49), (0.90, 0.32)], 0.03), '#c8ccd2', sh=0.3)
    S(cv, rect(0.87, 0.24, 0.93, 0.33), '#1a1a1e', bv=0.008, gl=0.5, sh=0.3)
    for k in range(6):
        a = -8 + 7 * k
        S(cv, rot(rect(0.06, 0.74, 0.40, 0.80), a, 0.06, 0.80), '#fbf9f2', bv=0.003, gl=0.2, sh=0.25, ol=0.4)
        cv.over('#3a3a48', rot(lines([((0.10, 0.765), (0.34, 0.765)), ((0.10, 0.78), (0.30, 0.78))], 0.004), a, 0.06, 0.80) * 0.6)


@wonder('industrial', 'industrial', tod='day', horizon=0.84, people='none', clouds=0.3)
def hz_larkin_administration_building(cv):
    """The Larkin Administration Building, Buffalo (Frank Lloyd Wright, 1904-06; demolished 1950): a dark red brick
    block with stair towers at its corners, the offices round a skylit central light court."""
    if ICON:
        cv.fill(vgrad('#8a9cb0', '#d0d4d8', 0.0, 0.90))
        base = 0.92
        BR, BRD = '#8a3426', '#3e140e'
        def bricks(m, y0):
            cv.over('#2e0e0a', lines([((0.0, y), (1.0, y)) for y in np.arange(y0, base, 0.018)], 0.003) * m * 0.45)
        main = rect(0.22, 0.30, 0.78, base)
        S(cv, main, hgrad(BR, BRD, 0.22, 0.78), bv=0.01, gl=0.15, sh=0.45, ol=0.6)
        bricks(main, 0.31)
        for x in (0.42, 0.50, 0.58):                                                     # deep recessed window strips
            D(cv, rect(x - 0.03, 0.36, x + 0.03, 0.84), '#24100c', depth=-1)
            cv.over('#5a6470', lines([((x - 0.03, y), (x + 0.03, y)) for y in (0.48, 0.60, 0.72)], 0.006) * 0.7)
        S(cv, rect(0.20, 0.27, 0.80, 0.31), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
        for x in (0.13, 0.87):                                                           # the corner stair towers
            tw = rect(x - 0.09, 0.16, x + 0.09, base)
            S(cv, tw, hgrad('#9a4030', BRD, x - 0.09, x + 0.09), bv=0.012, gl=0.15, sh=0.45, ol=0.6)
            bricks(tw, 0.18)
            S(cv, rect(x - 0.10, 0.14, x + 0.10, 0.18), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
            D(cv, rect(x - 0.02, 0.24, x + 0.02, 0.86), '#2a120c', depth=-1)
        for x in (0.32, 0.68):                                                           # piers carrying the sculpted globes
            pr = rect(x - 0.035, 0.22, x + 0.035, base)
            S(cv, pr, hgrad('#a04434', BRD, x - 0.035, x + 0.035), bv=0.008, gl=0.2, sh=0.4, ol=0.55)
            S(cv, rect(x - 0.045, 0.20, x + 0.045, 0.23), '#e8dcc0', bv=0.004, gl=0.3, sh=0.3)
            S(cv, ell(x, 0.15, 0.05, 0.05), rgrad(x - 0.018, 0.13, 0.07, '#f4ecd8', '#8a8070'), bv=0.02, gl=0.5, sh=0.35, ol=0.55)
            cv.over('#7a7262', (ring(x, 0.15, 0.05, 0.018, 0.005) + ring(x, 0.15, 0.018, 0.05, 0.005)) * 0.6)
        cv.over('#4a4440', band(base, 1.02))
        return
    # the light court, about 1906, looking down its length: galleries on four storeys under the glass roof
    vx, vy = 0.50, 0.50
    bx0, bx1, by0, by1 = 0.24, 0.76, 0.14, 0.80
    def py(xb, yb, xs):                                   # screen y of the receding line through (xb, yb) at x = xs
        return vy + (yb - vy) * (xs - vx) / (xb - vx)
    def side(xb, y0, y1):                                 # side-wall band between back heights y0, y1
        xe = XL - 0.02 if xb < vx else XR + 0.02
        return poly([(xb, y0), (xe, py(xb, y0, xe)), (xe, py(xb, y1, xe)), (xb, y1)])
    cv.fill('#d8c8a8')
    # the glass roof: bright panes between the receding lines, ribs to the vanishing point
    roof = poly([(XL - 0.02, py(bx0, by0, XL - 0.02)), (bx0, by0), (bx1, by0), (XR + 0.02, py(bx1, by0, XR + 0.02)), (XR + 0.02, -0.5), (XL - 0.02, -0.5)])
    cv.over(vgrad('#ffffff', '#e4ecf0', -0.2, by0), roof)
    cv.glow(roof, '#fffaf0', 0.05, 0.5)
    ribs = [((bx0 + (bx1 - bx0) * f, by0), (vx + (bx0 + (bx1 - bx0) * f - vx) * 4.0, vy + (by0 - vy) * 4.0)) for f in np.linspace(0, 1, 9)]
    ribs += [((XL - 0.1, y), (XR + 0.1, y)) for y in (by0 - 0.05, by0 - 0.10)]
    cv.over('#7a7a72', lines(ribs, 0.004) * roof * 0.8)
    # the back wall and the two long side walls, each with four gallery parapets
    levels = [(0.20, 0.25), (0.35, 0.40), (0.50, 0.55), (0.65, 0.70)]
    cv.over('#b8a68a', rect(bx0, by0, bx1, by1))
    for xb in (bx0, bx1):
        cv.over('#a8967a', side(xb, by0, by1))
    for (a, b) in levels:                                  # the dark gallery floor zone under each parapet's lip
        cv.over('#6a5a46', rect(bx0, a - 0.11, bx1, a) * 0.6)
        for xb in (bx0, bx1):
            cv.over('#6a5a46', side(xb, a - 0.11, a) * 0.6)
    for (a, b) in levels:                                  # clerks at the parapets, then the white parapets
        busts(cv, list(np.linspace(bx0 + 0.04, bx1 - 0.04, 9)), a + 0.01, 0.035, ['#f2eee4', '#2a2a30', '#e8e0d0'], hats=('bun', 'hair'), dim=0.15, jit=0.2)
        S(cv, rect(bx0, a, bx1, b), vgrad('#fffcf4', '#ddd4c2', a, b), bv=0.003, gl=0.3, sh=0.3, ol=0.45)
        for xb in (bx0, bx1):
            S(cv, side(xb, a, b), vgrad('#fffcf4', '#d4cab6', a, b), bv=0.004, gl=0.3, sh=0.35, ol=0.5)
    # brick piers: on the back wall, and down the side walls getting wider as they come near
    for x in np.linspace(bx0, bx1, 5):
        S(cv, rect(x - 0.014, by0, x + 0.014, by1), hgrad('#a04838', '#5a2016', x - 0.014, x + 0.014), bv=0.004, gl=0.2, sh=0.3)
    for z in (1.0, 1.45, 2.1, 3.2):
        for xb in (bx0, bx1):
            x = vx + (xb - vx) * z
            w = 0.016 * z
            if XL - 0.1 < x < XR + 0.1:
                S(cv, rect(x - w, py(xb, by0, x), x + w, py(xb, by1, x)), hgrad('#a84a3a', '#5a2016', x - w, x + w), bv=0.006, gl=0.2, sh=0.4, ol=0.5)
    # shafts of daylight from the roof
    for x in (0.36, 0.58):
        cv.add('#fff6d8', blur(poly([(x - 0.06, by0), (x + 0.06, by0), (x + 0.20, 1.0), (x - 0.02, 1.0)]), 0.03) * 0.16)
    # the floor of the court: rows of steel desks receding, clerks with typewriters in the nearest row
    floor = poly([(XL - 0.02, py(bx0, by1, XL - 0.02)), (bx0, by1), (bx1, by1), (XR + 0.02, py(bx1, by1, XR + 0.02)), (XR + 0.02, 1.1), (XL - 0.02, 1.1)])
    cv.over(vgrad('#b8a888', '#7a6a50', by1, 1.0), floor)
    for z in (1.06, 1.14):
        y = vy + (by1 - vy) * z
        for x in np.linspace(bx0 + 0.03, bx1 - 0.03, 6):
            xx = vx + (x - vx) * z
            S(cv, rect(xx - 0.03 * z, y - 0.012, xx + 0.03 * z, y), '#5a5e66', bv=0.002, gl=0.4, sh=0.3)
    y = 0.93
    for j, x in enumerate(np.arange(XMIN + 0.10, XMAX - 0.05, 0.30)):
        figure(cv, x - 0.07, y + 0.09, 0.20, d=1, pose='sit', coat='#f4f0e6', robe='#2a2a30', hat='bun', hatc='#4a3020', skin=SKINS[j % 3])
        S(cv, rect(x - 0.06, y - 0.01, x + 0.11, y + 0.01), '#5a5e66', bv=0.004, gl=0.5, sh=0.35)
        for xx in (x - 0.05, x + 0.10):
            S(cv, rect(xx - 0.006, y + 0.01, xx + 0.006, y + 0.10), '#3a3e46', bv=0.002, sh=0.2)
        typewriter(cv, x + 0.01, y - 0.01, 0.10)
        S(cv, rect(x + 0.07, y - 0.05, x + 0.105, y - 0.01), '#b8946a', bv=0.003, gl=0.3, sh=0.2)


# ===================================================================================== buildings, Office Management (Atomic)
@building('atomic', 'interior')
def hz_stenographers_bureau(cv):
    """a shorthand notebook open on the desk, its page of flowing strokes, a pencil across it"""
    cv.fill(vgrad('#8aa0b8', '#4a5a70', 0.0, 1.0))
    S(cv, poly([(0.20, 0.06), (0.82, 0.10), (0.78, 0.94), (0.14, 0.90)]), '#fcfcf8', bv=0.01, gl=0.2, sh=0.45, ol=0.55)
    cv.over('#9ac0e0', lines([((0.20 - 0.004 * k, 0.20 + 0.07 * k), (0.80 - 0.004 * k, 0.23 + 0.07 * k)) for k in range(10)], 0.004) * 0.6)
    cv.over('#d84a4a', line([(0.30, 0.07), (0.25, 0.91)], 0.004) * 0.6)
    for k in range(5):
        x = 0.30 + 0.11 * k
        S(cv, ring(x, 0.07, 0.022, 0.03, 0.008), '#8a8e96', bv=0.003, gl=0.7, sh=0.2)
    rng = np.random.default_rng(5)
    m = Z()
    for k in range(9):
        y = 0.24 + 0.07 * k
        x = 0.32
        while x < 0.74:
            a, b = 0.02 + 0.04 * rng.random(), (rng.random() - 0.5) * 0.06
            m = union(m, curve([(x, y), (x + a * 0.4, y + b), (x + a, y - b * 0.5)], 0.005))
            x += a + 0.015
    cv.over('#3a3a44', m * 0.85)
    S(cv, rot(rect(0.18, 0.62, 0.92, 0.66), 28, 0.55, 0.64), '#e8c030', bv=0.008, gl=0.5, sh=0.4)
    S(cv, rot(poly([(0.92, 0.62), (0.98, 0.64), (0.92, 0.66)]), 28, 0.55, 0.64), '#e8c8a0', bv=0.004, sh=0.2)
    S(cv, rot(rect(0.14, 0.62, 0.19, 0.66), 28, 0.55, 0.64), '#e88a9a', bv=0.004, sh=0.2)


@building('atomic', 'city', tod='dusk', horizon=0.86)
def hz_office_tower(cv):
    """a slim glass and steel office tower, its grid of lit windows rising into the dusk"""
    x0, x1 = 0.32, 0.68
    m = rect(x0, 0.06, x1, 0.90)
    S(cv, m, hgrad('#4a6a8a', '#1a2a3e', x0, x1), bv=0.01, gl=0.7, sh=0.45, ol=0.6)
    rng = cv.rng
    for y in np.arange(0.09, 0.88, 0.035):
        for x in np.arange(x0 + 0.02, x1 - 0.02, 0.04):
            if rng.random() < 0.55:
                cv.over('#ffd88a', rect(x, y, x + 0.028, y + 0.022))
    cv.over('#9aa0a8', lines([((x, 0.06), (x, 0.90)) for x in np.arange(x0, x1 + 0.01, 0.04)], 0.004) * 0.7)
    cv.add('#ffc8a0', poly([(x0, 0.06), (x0 + 0.08, 0.06), (x0, 0.40)]) * 0.25)
    S(cv, rect(x0 + 0.04, 0.02, x1 - 0.04, 0.06), '#5a6070', bv=0.004, sh=0.3)
    thin(cv, line([(0.5, 0.02), (0.5, -0.06)], 0.008), '#8a9098', sh=0)
    for (x, h) in ((0.16, 0.36), (0.86, 0.30)):
        S(cv, rect(x - 0.10, 0.90 - h, x + 0.10, 0.90), '#3a3e50', bv=0.006, gl=0.3, sh=0.4)
        for y in np.arange(0.92 - h, 0.88, 0.05):
            cv.over('#e8c070', rect(x - 0.07, y, x + 0.07, y + 0.015) * 0.6)


@building('atomic', 'interior')
def hz_records_centre(cv):
    """an intermediate records store: tall grey shelving of identical archive boxes, a reel of microfilm in front"""
    cv.fill(vgrad('#c8ccd0', '#8a9096', 0.0, 1.0))
    for (x0, x1) in ((0.04, 0.46), (0.54, 0.96)):
        shelves_of(cv, x0, x1, 0.04, 0.88, 5, 0.075, frame='#5a6068', boxes=True)
    cx, cy, r = 0.50, 0.80, 0.16
    S(cv, ell(cx, cy, r, r), '#1a1a1e', bv=0.02, gl=0.6, sh=0.45, ol=0.6)
    D(cv, ring(cx, cy, r * 0.75, r * 0.75, 0.01), '#3a3a40')
    S(cv, ell(cx, cy, r * 0.30, r * 0.30), '#c8ccd2', bv=0.01, gl=0.8, sh=0.2)
    for a in range(0, 360, 120):
        D(cv, ell(cx + r * 0.55 * math.cos(math.radians(a)), cy + r * 0.55 * math.sin(math.radians(a)), r * 0.12, r * 0.12), '#5a5a60', depth=-1)
    thin(cv, curve([(cx + r, cy), (cx + r + 0.08, cy + 0.06), (cx + r + 0.20, cy + 0.12)], 0.03), '#2a2a2e', sh=0.3)


@wonder('atomic', 'interior', national=True, people='none')
def hz_capstone_desk(cv):
    """A central record office of the Victorian kind (the type of London's Public Record Office, 1838): bound
    volumes on cast-iron galleries under skylights; the register and the seal of the office."""
    if ICON:
        cv.fill(vgrad('#3a2a1e', '#1e140c', 0.0, 0.55))
        S(cv, poly([(0.0, 0.55), (1.0, 0.55), (1.0, 1.0), (0.0, 1.0)]), vgrad('#2a5a3a', '#123020', 0.55, 1.0), bv=0.0, gl=0.2, sh=0.0, ol=0.0)
        cv.over('#c8a040', lines([((0.0, 0.58), (1.0, 0.58))], 0.008) * 0.8)
        bx0, bx1, bt = 0.12, 0.52, 0.16                                                  # a tall ledger standing, front cover
        S(cv, rect(bx0 + 0.02, bt + 0.02, bx1 + 0.02, 0.86), '#f2ead6', bv=0.004, sh=0.3)
        cv.over('#c8bca0', lines([((bx1, y), (bx1 + 0.02, y)) for y in np.arange(bt + 0.04, 0.86, 0.01)], 0.002) * 0.8)
        S(cv, rect(bx0, bt, bx1, 0.86), hgrad('#8a3424', '#4a160e', bx0, bx1), bv=0.016, gl=0.4, sh=0.45, ol=0.6)
        S(cv, rect(bx0, bt, bx0 + 0.07, 0.86), hgrad('#3a2a1a', '#6a4a2a', bx0, bx0 + 0.07), bv=0.01, gl=0.4, sh=0.3)
        for y in (bt + 0.03, 0.83):
            S(cv, rect(bx0, y - 0.015, bx1, y + 0.015), '#3a2a1a', bv=0.004, gl=0.3, sh=0.2)
        S(cv, rect(bx0 + 0.14, 0.38, bx1 - 0.06, 0.52), '#c8a040', bv=0.006, gl=0.7, sh=0.3)
        D(cv, rect(bx0 + 0.16, 0.40, bx1 - 0.08, 0.50), '#6a2a1a')
        sx, sb = 0.74, 0.88
        S(cv, ell(sx, sb - 0.01, 0.17, 0.045), '#2a1a0e', bv=0.0, gl=0.0, sh=0.0)
        S(cv, rect(sx - 0.15, sb - 0.12, sx + 0.15, sb - 0.02), hgrad('#f4d878', '#7a5612', sx - 0.15, sx + 0.15), bv=0.02, gl=0.8, sh=0.35, ol=0.55)
        S(cv, ell(sx, sb - 0.02, 0.15, 0.035) * band(sb - 0.02, 9), '#7a5612', bv=0.006, gl=0.4, sh=0.3)
        S(cv, ell(sx, sb - 0.12, 0.15, 0.04), '#f0d070', bv=0.01, gl=0.8, sh=0.2)
        S(cv, poly([(sx - 0.06, sb - 0.14), (sx + 0.06, sb - 0.14), (sx + 0.035, sb - 0.20), (sx - 0.035, sb - 0.20)]), '#c8a040', bv=0.008, gl=0.8, sh=0.3)
        S(cv, union(ell(sx, sb - 0.30, 0.065, 0.10), rect(sx - 0.03, sb - 0.24, sx + 0.03, sb - 0.19)), hgrad('#8a5a30', '#3a2210', sx - 0.065, sx + 0.065), bv=0.02, gl=0.5, sh=0.35, ol=0.55)
        return
    cv.fill(vgrad('#d8d4c8', '#a8a090', 0.0, 1.0))
    for x in np.arange(XMIN + 0.10, XMAX, 0.30):                                         # skylights
        cv.over('#f4f6f8', poly([(x - 0.10, 0.0), (x + 0.10, 0.0), (x + 0.07, 0.06), (x - 0.07, 0.06)]))
        cv.add('#fffaf0', blur(poly([(x - 0.07, 0.06), (x + 0.07, 0.06), (x + 0.16, 0.9), (x - 0.02, 0.9)]), 0.03) * 0.15)
    for k, (y0, y1) in enumerate(((0.08, 0.36), (0.40, 0.68))):                         # two galleries of shelves
        shelves_of(cv, XL, XR, y0, y1, 3, 0.022, cols=('#7a3a2a', '#5a4a2a', '#e8dcc0', '#3a4a3a', '#8a6a3a'), frame='#2a2a2e')
        S(cv, rect(XL, y1, XR, y1 + 0.025), '#1e1e22', bv=0.004, gl=0.4, sh=0.4)
        thin(cv, lines([((x, y1 - 0.06), (x, y1)) for x in np.arange(XL, XR, 0.03)] + [((XL, y1 - 0.06), (XR, y1 - 0.06))], 0.003), '#1e1e22', sh=0)
        for x in np.arange(XMIN + 0.05, XMAX, 0.30):
            thin(cv, line([(x, y0), (x, y1 + 0.03)], 0.012), '#1e1e22', sh=0.3)
    P = figure(cv, 0.30, 0.68, 0.22, d=1, pose='carry', coat='#1e1e24', legs='#2a2a30', hat='hair')
    hx, hy = P['a1'][1]
    ledger(cv, hx + 0.02, hy + 0.03, 0.04, 0.07, cover='#6a2a1e', bands=2)
    shelves_of(cv, XL, XR, 0.72, 0.96, 2, 0.022, cols=('#7a3a2a', '#5a4a2a', '#e8dcc0', '#3a4a3a'), frame='#2a2a2e')
    cv.over(vgrad('#8a7a62', '#5a4a36', 0.94, 1.0), band(0.94, 1.02))
    # the high desk below, a clerk writing
    S(cv, poly([(0.62, 0.80), (0.90, 0.80), (0.88, 0.74), (0.64, 0.74)]), '#6a4422', bv=0.006, gl=0.3, sh=0.4)
    for x in (0.66, 0.86):
        S(cv, rect(x - 0.01, 0.80, x + 0.01, 1.0), '#4a2e18', bv=0.003, sh=0.3)
    S(cv, poly([(0.70, 0.745), (0.82, 0.745), (0.81, 0.775), (0.71, 0.775)]), '#f2ead6', bv=0.002, sh=0.1)
    P = figure(cv, 0.96, 1.0, 0.28, d=-1, pose='work', coat='#2a2a30', legs='#1e1e22', hat='hair', hatc='#6a6a6a')


@building('atomic', 'city', tod='day', horizon=0.90)
def hz_telework_hub(cv):
    """a shared workplace behind a big street window: long tables, laptops, plants"""
    S(cv, rect(0.02, 0.04, 0.98, 0.94), '#3a3e46', bv=0.01, gl=0.3, sh=0.4, ol=0.6)
    win = rect(0.08, 0.14, 0.92, 0.88)
    cv.over(vgrad('#f4f0e6', '#d8ccb0', 0.14, 0.88), win)
    cv.over('#c8a070', rect(0.08, 0.66, 0.92, 0.88) * 0.6)
    for (x, y) in ((0.20, 0.22), (0.50, 0.22), (0.80, 0.22)):
        cv.add('#fff8e0', ell(x, y, 0.08, 0.02) * 0.6)
        glowdot(cv, x, y, 0.012, '#fffaf0')
    for (y, x0, x1, s, fs) in ((0.54, 0.18, 0.82, 0.09, 0.20), (0.74, 0.12, 0.88, 0.13, 0.28)):
        xs_ = np.linspace(x0 + 0.08, x1 - 0.08, 3)
        for i, x in enumerate(xs_):
            figure(cv, x + 0.03 * (1 if i % 2 else -1), y + fs * 0.58, fs, d=1 if i % 2 else -1, pose='sit',
                   coat=('#c84a3a', '#3a6aa8', '#e8c040', '#5a8a4a')[(i + int(y * 10)) % 4], legs='#2a2a34', hat='hair' if i % 2 else 'bun',
                   skin=SKINS[(i * 2 + int(y * 10)) % 5])
        S(cv, rect(x0, y, x1, y + 0.025), '#c89060', bv=0.006, gl=0.4, sh=0.4)
        for x in (x0 + 0.02, x1 - 0.02):
            S(cv, rect(x - 0.008, y + 0.025, x + 0.008, y + fs * 0.55), '#3a3a40', bv=0.002, sh=0.2)
        for i, x in enumerate(xs_):
            lx = x - 0.04 * (1 if i % 2 else -1)
            S(cv, poly([(lx - s * 0.3, y), (lx + s * 0.3, y), (lx + s * 0.32, y - s * 0.4), (lx - s * 0.28, y - s * 0.4)]), '#4a4e58', bv=0.004, gl=0.4, sh=0.2)
            cv.over('#9ad8ff', poly([(lx - s * 0.24, y - 0.008), (lx + s * 0.24, y - 0.008), (lx + s * 0.26, y - s * 0.36), (lx - s * 0.22, y - s * 0.36)]) * 0.9)
    for x in (0.12, 0.88):
        S(cv, rect(x - 0.04, 0.78, x + 0.04, 0.88), '#c8b8a0', bv=0.006, sh=0.3)
        S(cv, ell(x, 0.72, 0.07, 0.08), '#3a8a3a', bv=0.02, gl=0.3, sh=0.3)
    cv.add('#ffffff', poly([(0.08, 0.14), (0.30, 0.14), (0.08, 0.50)]) * 0.18)
    thin(cv, lines([((0.08, 0.14), (0.92, 0.14)), ((0.08, 0.88), (0.92, 0.88)), ((0.08, 0.14), (0.08, 0.88)), ((0.92, 0.14), (0.92, 0.88)), ((0.50, 0.14), (0.50, 0.88))], 0.014), '#2a2e36', sh=0.2)


if __name__ == '__main__':
    run(__name__, ICONS, 'r14_je', procs=4)
