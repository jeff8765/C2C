# -*- coding: utf-8 -*-
"""Round 9 "Firmament": the 14 font signs of the new open-space map resources (batch BR, FontButtonIndex -100 ... -87
= font symbol row 13, columns 0-13).

    python glyphs_r9.py            draw every sign in both font sizes into art/prod/glyph/ and write the contact sheet
                                   art/out/r9_glyphs_preview.png (live signs beside the new ones at real size and x3,
                                   dark and light; per resource its icon, the sign x4 / x5 and at real size)
    python glyphs_r9.py --proof    also art/out/r9_glyphs_cells_proof.png: rows 13-17 of BOTH installed font textures
                                   with the 14 signs placed in row 13 IN MEMORY (x3), and a check that every target
                                   cell is empty today - nothing is written to the game's font files

Interface for the font tool (round 7's: core_units.painted_glyph reads art/prod/glyph/<id>.png, 20 x 20, and the
optional <id>_16.png, 16 x 16; RGBA, transparent background, each size drawn by itself):

    GLYPHS       list of (id, bonus Type, FontButtonIndex, drawing function); id = the `glyph` row of art_BR.tsv
    CELLS        list of dicts {'id', 'bonus', 'index', 'row', 'col', 'png20', 'png16'}; row = 17 + index // 25,
                 col = index % 25 (Python floor division: -100 -> row 13 col 0, -87 -> row 13 col 13); the cell of a
                 row / col is x = col * pitch, y = y0 + row * pitch in GameFont.tga (pitch 21, y0 72) and
                 GameFont_75.tga (pitch 17, y0 56)
    write_all()  draws all signs, writes the files, returns {(id, size): PIL image}
    draw(gid, size) -> PIL RGBA image of one sign

Drawing helpers (Canvas: supersampled masks in a 20 x 20 unit space, y down) come from glyphs_r8.py.
Writes nothing outside art/prod/glyph/ and art/out/.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glyphs_r8 import Canvas, CLEAR, F  # noqa: E402  (the shared drawing kit of rounds 7 / 8)

HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
PROD = os.path.join(HERE, 'prod', 'glyph')
OUT = os.path.join(HERE, 'out')
ICONS = os.path.join(HERE, 'out', 'png')            # icons_r9_charter.py's 64 px resource icons
FONTS = os.path.join(MOD, 'Assets', 'res', 'Fonts')


# =====================================================================================================================
# small shared pieces
# =====================================================================================================================
def edge(c, m, col, w=0.6, alpha=255):
    """a contour OUTSIDE the mask, w final pixels wide (drawn before the shape)"""
    c.flat(c.SUB(c.grow(m, w), m), col, alpha)


def glow(c, m, col, blur, alpha):
    """soft light round a mask (blur in final pixels)"""
    c.flat(m.filter(ImageFilter.GaussianBlur(F * blur)), col, alpha)


def lit_edge(c, m, col, dx, dy, alpha=230):
    """sunlit crescent: the part of the mask that is not covered by the mask shifted by (dx, dy) final pixels"""
    sh = Image.new('L', m.size, 0)
    sh.paste(m, (int(round(dx * F)), int(round(dy * F))))
    c.flat(c.SUB(m, sh), col, alpha)


def lumpy(c, cx, cy, rx, ry, seed, k=0.12, ang=0.0, n=9):
    """an irregular rock outline"""
    rnd = random.Random(seed)
    a0 = math.radians(ang)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        f = 1.0 + rnd.uniform(-k, k)
        x, y = rx * f * math.cos(t), ry * f * math.sin(t)
        pts.append((cx + x * math.cos(a0) - y * math.sin(a0), cy + x * math.sin(a0) + y * math.cos(a0)))
    return c.blob(pts, 8)


def arc_pts(cx, cy, r, a0, a1, n=40, ry=None):
    ry = r if ry is None else ry
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


# =====================================================================================================================
# the 14 signs
# =====================================================================================================================
def g_geostationary_arc(c):
    """Geostationary Arc: the blue limb of the Earth below, a white arc over it with one gold square bead (a
    satellite with two short blue panels) at its top."""
    s = c.small
    earth = c.AND(c.ell(10, 27.5, 13.5), c.full())
    c.grad(earth, (170, 225, 255), (46, 132, 236), (12, 52, 140), mode='rad', focus=(7.0, 15.0))
    if not s:
        c.flat(c.AND(earth, c.blob([(4.0, 17.4), (7.2, 15.6), (9.6, 16.6), (8.0, 18.6), (5.0, 19.2)], 6)), (90, 170, 90), 200)
    lit_edge(c, earth, (225, 245, 255), 0, 1.0, 230)
    pts = arc_pts(10, 21.5, 15.0, 213, 327)
    arc = c.stroke(pts, (1.9 if not s else 2.3) * c.px)
    edge(c, arc, (30, 34, 56), 0.55)
    c.flat(arc, (255, 250, 228))
    # the bead: gold box with two short blue wings, sitting on the arc's top
    by = 21.5 - 15.0
    k = 1.75 if not s else 2.05
    wings = c.OR(c.poly([(10 - k - 3.0, by - 1.0), (10 - k + 0.2, by - 1.0), (10 - k + 0.2, by + 1.0), (10 - k - 3.0, by + 1.0)]),
                 c.poly([(10 + k - 0.2, by - 1.0), (10 + k + 3.0, by - 1.0), (10 + k + 3.0, by + 1.0), (10 + k - 0.2, by + 1.0)]))
    box = c.poly([(10 - k, by - k), (10 + k, by - k), (10 + k, by + k), (10 - k, by + k)])
    edge(c, c.OR(wings, box), (20, 24, 44), 0.6)
    c.grad(wings, (120, 170, 255), (40, 90, 210), (16, 40, 120))
    c.grad(box, (255, 244, 170), (240, 190, 50), (160, 104, 10))


def g_lagrange_point(c):
    """Lagrange Point: a green ring (the balance point, as the icon's L4 / L5 marks) with a white dot in its centre."""
    s = c.small
    r0, r1 = (4.3, 8.0) if not s else (4.1, 8.3)
    ring = c.ring(10, 10, r0, r1)
    glow(c, ring, (60, 255, 120), 1.0, 120)
    edge(c, ring, (6, 48, 20), 0.6)
    c.grad(ring, (200, 255, 200), (60, 210, 100), (14, 112, 46), mode='rad', focus=(6.5, 6.0))
    if not s:
        c.flat(c.ring(10, 10, 5.9, 6.5), (210, 255, 220), 120)
    dot = c.ell(10, 10, 1.9 if not s else 2.2)
    edge(c, dot, (6, 48, 20), 0.5)
    c.grad(dot, (255, 255, 255), (246, 252, 248), (190, 214, 200), mode='rad')


def g_minimoon(c):
    """Minimoon: a small grey potato-shaped rock with a thin white loop (its temporary orbit) around it."""
    s = c.small
    ang = -38
    outer = c.ell(10, 10.4, 9.0, 5.8, ang)
    w = (0.9 if not s else 1.15) * c.px
    loop = c.SUB(outer, c.ell(10, 10.4, 9.0 - w, 5.8 - w, ang))
    rock = lumpy(c, 10.2, 10.4, 5.4, 3.5, 7, 0.14, 48)
    # loop part behind the rock: the half above the loop's long axis
    c.rotate(10, 10.4, ang)
    upper = c.poly([(-5, -5), (25, -5), (25, 10.4), (-5, 10.4)])
    c.rotate(0, 0, 0)
    back = c.AND(loop, upper)
    front = c.SUB(loop, upper)
    c.flat(back, (200, 214, 240), 200)
    edge(c, rock, (34, 32, 30), 0.6)
    c.grad(rock, (236, 232, 222), (160, 154, 144), (72, 68, 62), mode='rad', focus=(8.0, 7.6))
    if not s:
        for (x, y, rr) in ((12.2, 11.6, 0.75), (9.0, 12.2, 0.55), (12.0, 8.4, 0.5)):
            c.dot(x, y, rr, (90, 86, 80), 220)
    edge(c, front, (30, 36, 60), 0.4, 200)
    c.flat(front, (250, 252, 255))


def g_graveyard_orbit(c):
    """Graveyard Orbit: a tilted old satellite drum, grey with a gold foil band, its one blue solar wing torn off
    at the end."""
    s = c.small
    c.rotate(10, 10, -24)
    # the wing on the left, its outer end torn (jagged)
    wing = c.poly([(0.6, 7.4), (7.8, 7.4), (7.8, 12.6), (2.2, 12.6), (3.2, 11.2), (1.4, 10.4), (2.6, 9.4), (1.2, 8.6)]) if not s else \
        c.poly([(0.4, 7.2), (7.8, 7.2), (7.8, 12.8), (2.0, 12.8), (3.1, 11.0), (1.0, 10.0), (2.4, 8.8)])
    strut = c.stroke([(7.4, 10.0), (10.0, 10.0)], 1.0, smooth=False)
    body = c.poly([(10.0, 6.0), (16.2, 6.0), (16.2, 14.0), (10.0, 14.0)])
    body = c.OR(body, c.ell(10.0, 10.0, 1.6, 4.0))
    cap = c.ell(16.2, 10.0, 1.9, 4.0)
    c.rotate(0, 0, 0)
    allm = c.OR(c.OR(wing, strut), c.OR(body, cap))
    edge(c, allm, (24, 22, 26), 0.6)
    c.flat(strut, (120, 116, 110))
    c.grad(wing, (130, 170, 240), (50, 80, 160), (18, 30, 80))
    if not s:
        c.rotate(10, 10, -24)
        c.line([(5.0, 8.6), (5.0, 11.4)], 0.5, (20, 30, 70), 220, smooth=False)
        c.line([(2.4, 10.0), (7.8, 10.0)], 0.5, (20, 30, 70), 220, smooth=False)
        c.rotate(0, 0, 0)
    c.grad(body, (236, 236, 240), (160, 162, 170), (70, 72, 80), light=(-0.2, -0.98))
    c.rotate(10, 10, -24)
    band = c.AND(body, c.poly([(12.2, 0), (14.0, 0), (14.0, 20), (12.2, 20)]))
    c.rotate(0, 0, 0)
    c.grad(band, (255, 236, 150), (220, 170, 50), (130, 90, 10), light=(-0.2, -0.98))
    c.grad(cap, (255, 255, 255), (214, 216, 224), (130, 132, 142), mode='rad')


def g_low_energy_corridor(c):
    """Low-Energy Corridor: two crossing cyan curves (the interplanetary transport network's tubes), a white point
    where they cross."""
    s = c.small
    A = [(0.8, 4.6), (5.4, 5.4), (10.0, 10.0), (14.6, 14.6), (19.2, 15.4)]
    B = [(4.6, 19.2), (5.4, 14.6), (10.0, 10.0), (14.6, 5.4), (15.4, 0.8)]
    w = (1.5 if not s else 1.8) * c.px
    ma, mb = c.stroke(A, w), c.stroke(B, w)
    both = c.OR(ma, mb)
    glow(c, both, (40, 220, 255), 1.1, 150)
    edge(c, both, (6, 52, 84), 0.55)
    c.flat(mb, (60, 200, 240))
    c.flat(ma, (130, 246, 255))
    if not s:
        c.flat(c.stroke(A, 0.5 * c.px), (230, 255, 255), 200)
    dot = c.ell(10, 10, 1.8 if not s else 2.0)
    glow(c, dot, (220, 255, 255), 0.8, 200)
    c.flat(dot, (255, 255, 255))


def g_extinct_comet(c):
    """Extinct Comet: a black oval nucleus, its sunlit edge pale, with a short faint grey tail (it no longer
    outgasses)."""
    s = c.small
    # the tail widens away from the nucleus (a fan, not a handle)
    tail = c.poly([(9.6, 8.0), (19.6, 14.0), (19.6, 17.4), (17.4, 19.6), (14.0, 19.6), (8.0, 9.6)])
    c.flat(tail.filter(ImageFilter.GaussianBlur(F * 0.7)), (150, 146, 140), 150)
    c.flat(c.poly([(10.4, 9.6), (19.4, 16.0), (16.0, 19.4)]).filter(ImageFilter.GaussianBlur(F * 0.4)), (206, 202, 194), 140)
    nuc = lumpy(c, 8.6, 8.8, 7.4, 4.4, 3, 0.07, 32, n=10) if not s else lumpy(c, 8.6, 8.8, 7.6, 4.8, 3, 0.07, 32, n=10)
    edge(c, nuc, (120, 112, 104), 0.55)
    c.grad(nuc, (70, 64, 58), (34, 31, 29), (12, 11, 10))
    lit_edge(c, nuc, (246, 226, 186), 1.1 if not s else 1.2, 1.1 if not s else 1.2, 245)
    if not s:
        c.flat(c.ell(7.0, 8.6, 1.6, 0.5, 32), (110, 102, 94), 160)


def g_carbonaceous_asteroid(c):
    """Carbonaceous Asteroid: a dark grey diamond (the spinning-top shape of Ryugu and Bennu) with lighter boulders
    and a pale equatorial ridge."""
    s = c.small
    pts = [(1.2, 10.2), (5.4, 5.4), (10.0, 1.6), (14.8, 5.2), (18.8, 9.8), (14.6, 14.6), (10.0, 18.4), (5.4, 14.8)]
    m = c.blob(pts, 3)
    edge(c, m, (16, 15, 15), 0.6)
    c.grad(m, (150, 140, 132), (88, 82, 78), (34, 32, 30), light=(-0.85, -0.5))
    c.flat(c.AND(m, c.stroke([(1.0, 10.2), (6.0, 11.2), (10.0, 11.4), (14.0, 11.0), (19.0, 9.8)], 1.2 if not s else 1.5)),
           (184, 176, 166), 200)
    dots = [(6.4, 8.2, 0.75), (11.4, 6.2, 0.7), (13.6, 13.6, 0.65), (8.0, 14.4, 0.6), (10.0, 4.0, 0.5), (15.6, 9.0, 0.5),
            (4.4, 11.8, 0.5)]
    if s:
        dots = [(6.4, 8.0, 0.8), (12.0, 6.6, 0.75), (12.8, 14.0, 0.7), (7.6, 14.4, 0.65)]
    for (x, y, r) in dots:
        c.dot(x, y, r, (196, 190, 180))
    lit_edge(c, m, (236, 218, 184), 0.9, 0.5, 220)


def g_earth_trojan(c):
    """Earth Trojan: a grey rock and, ahead of it on the same faint orbit arc, the small blue Earth."""
    s = c.small
    pts = arc_pts(10, 25.0, 17.0, 208, 332)
    arc = c.stroke(pts, (1.0 if not s else 1.2) * c.px)
    edge(c, arc, (20, 26, 60), 0.4, 180)
    c.flat(arc, (200, 214, 250), 230)
    ex = 3.4
    ey = 25.0 - math.sqrt(17.0 ** 2 - (ex - 10) ** 2)
    e = c.ell(ex, ey, 2.4 if not s else 2.7)
    glow(c, e, (90, 170, 255), 1.0, 180)
    edge(c, e, (8, 24, 70), 0.5)
    c.grad(e, (190, 230, 255), (50, 140, 250), (14, 60, 170), mode='rad')
    tx = 13.4
    ty = 25.0 - math.sqrt(17.0 ** 2 - (tx - 10) ** 2)
    rock = lumpy(c, tx, ty, 5.0, 4.3, 21, 0.10, -10)
    edge(c, rock, (32, 30, 28), 0.6)
    c.grad(rock, (240, 236, 228), (168, 162, 152), (80, 76, 70), mode='rad', focus=(tx - 2.0, ty - 2.2))
    if not s:
        c.dot(tx + 1.4, ty + 1.0, 0.6, (100, 96, 90), 220)
        c.dot(tx - 1.2, ty + 2.0, 0.45, (100, 96, 90), 200)


def g_trojan_swarm(c):
    """Trojan Swarm: a cluster of five reddish rocks of different sizes (the dark red D-type Jupiter Trojans)."""
    s = c.small
    rocks = [(7.0, 7.6, 3.9, 3.3, 1), (14.6, 4.6, 2.4, 2.1, 2), (13.4, 12.8, 3.6, 3.1, 3), (4.8, 15.4, 2.6, 2.3, 4),
             (17.4, 9.4, 1.6, 1.5, 5)]
    if s:
        rocks = [(7.0, 7.6, 4.1, 3.5, 1), (14.8, 4.4, 2.7, 2.4, 2), (13.4, 13.0, 3.8, 3.3, 3), (4.6, 15.6, 2.9, 2.6, 4),
                 (17.6, 9.6, 2.0, 1.9, 5)]
    allm = c.blank()
    ms = []
    for (x, y, rx, ry, sd) in rocks:
        m = lumpy(c, x, y, rx, ry, 40 + sd, 0.12, sd * 37)
        ms.append((m, x, y, rx))
        allm = c.OR(allm, m)
    edge(c, allm, (44, 16, 8), 0.6)
    for (m, x, y, rx) in ms:
        c.grad(m, (250, 176, 132), (192, 96, 60), (96, 40, 22), mode='rad', focus=(x - rx * 0.4, y - rx * 0.45))


def g_centaur_planetoid(c):
    """Centaur Planetoid: a reddish world in a pale halo (Chiron's faint coma)."""
    s = c.small
    halo = c.ell(10, 10, 9.6)
    c.flat(halo.filter(ImageFilter.GaussianBlur(F * 1.2)), (205, 222, 255), 150)
    c.flat(c.ring(10, 10, 7.6, 8.6), (226, 236, 255), 130)
    r = 6.2 if not s else 6.5
    disc = c.ell(10, 10, r)
    edge(c, disc, (56, 18, 8), 0.5)
    c.grad(disc, (255, 168, 120), (204, 88, 56), (96, 30, 18), mode='rad', focus=(7.8, 7.6))
    if not s:
        c.flat(c.AND(disc, c.blob([(9.6, 11.4), (12.4, 10.6), (14.0, 12.8), (11.6, 14.2)], 6)), (240, 230, 226), 150)
        c.flat(c.AND(disc, c.ell(7.6, 12.0, 1.4, 0.8, 20)), (240, 230, 226), 130)


def g_jupiter_family_comet(c):
    """Jupiter-Family Comet: a dark double lump (a contact binary, as 67P) with a short white tail, lit from the
    lower left."""
    s = c.small
    tail = c.poly([(11.0, 7.0), (14.0, 0.4), (17.6, 0.4), (19.6, 2.4), (19.6, 6.0), (13.0, 9.0)])
    c.flat(tail.filter(ImageFilter.GaussianBlur(F * 0.6)), (220, 234, 255), 200)
    c.flat(c.poly([(12.0, 8.0), (16.0, 0.8), (19.2, 4.0)]).filter(ImageFilter.GaussianBlur(F * 0.4)), (255, 255, 255), 220)
    big = lumpy(c, 7.2, 13.0, 5.0, 4.2, 5, 0.06, 20, n=8)
    small = lumpy(c, 12.4, 7.8, 3.3, 3.0, 6, 0.06, 0, n=8)
    neck = c.stroke([(8.6, 11.4), (11.4, 8.8)], 3.4 if not s else 3.8, smooth=False)
    m = c.OR(c.OR(big, small), neck)
    edge(c, m, (130, 124, 118), 0.55)
    c.grad(m, (84, 76, 70), (42, 38, 35), (14, 13, 12), light=(-0.6, 0.6))
    lit_edge(c, m, (248, 232, 200), 1.1 if not s else 1.2, -1.1 if not s else -1.2, 245)


def g_scattered_disc_object(c):
    """Scattered-Disc Object: a cold white world, half in shadow, with one grey patch."""
    s = c.small
    r = 8.2 if not s else 8.5
    disc = c.ell(10, 10, r)
    edge(c, disc, (40, 42, 62), 0.55)
    c.grad(disc, (255, 255, 255), (226, 230, 242), (60, 64, 88), mode='rad', focus=(6.0, 5.8), spread=0.95)
    # the night side: a soft terminator across the lower right
    night = c.AND(disc, c.ell(14.6, 14.6, 9.0))
    c.flat(c.AND(night, c.SUB(c.full(), c.ell(4.6, 4.6, 11.2))).filter(ImageFilter.GaussianBlur(F * 0.5)), (28, 30, 48), 200)
    c.flat(c.AND(disc, c.blob([(6.6, 8.4), (9.6, 7.4), (11.0, 9.4), (9.2, 11.4), (6.6, 10.8)], 6)), (130, 124, 140), 230)
    if not s:
        c.dot(6.4, 13.0, 0.6, (176, 172, 186), 200)


def g_gravitational_focus(c):
    """Gravitational Focus: a thin yellow ring of lensed light round a black disc, and the thin focal line through
    it."""
    s = c.small
    # a horizontal focal line through the whole cell, so the sign does not read as a magnifying glass
    line_m = c.stroke([(0.4, 10.0), (19.6, 10.0)], (0.9 if not s else 1.1) * c.px, smooth=False)
    edge(c, line_m, (60, 40, 0), 0.4, 200)
    c.flat(line_m, (255, 236, 160))
    disc = c.ell(10, 10, 5.0 if not s else 4.8)
    ring = c.ring(10, 10, 5.0 if not s else 4.8, 6.6 if not s else 6.9)
    glow(c, ring, (255, 210, 90), 1.0, 170)
    edge(c, ring, (60, 40, 0), 0.5)
    c.grad(ring, (255, 252, 210), (252, 208, 70), (190, 122, 10), mode='rad', focus=(6.0, 6.0))
    c.flat(disc, (6, 6, 12))
    if not s:
        c.flat(c.ring(10, 10, 5.0, 5.5), (60, 52, 40), 200)
    for x in (1.0, 19.0):
        c.dot(x, 10.0, 0.8 if not s else 0.75, (255, 250, 220))


def g_heliopause(c):
    """Heliopause: the edge of the Sun's bubble - a blue curved band outside, a violet one beside it inside, a thin
    white line between them."""
    s = c.small
    cx, cy = 28.6, 10.0
    blue = arc_pts(cx, cy, 20.0, 147, 213)
    vio = arc_pts(cx, cy, 15.2, 140, 220)
    w = (2.4 if not s else 2.6) * c.px
    mb, mv = c.stroke(blue, w), c.stroke(vio, w)
    glow(c, mb, (60, 130, 255), 1.0, 160)
    glow(c, mv, (170, 80, 255), 1.0, 160)
    edge(c, c.OR(mb, mv), (14, 10, 50), 0.55)
    c.flat(mb, (96, 160, 255))
    c.flat(mv, (186, 110, 255))
    if not s:
        c.flat(c.stroke(blue, 0.6 * c.px), (210, 230, 255), 210)
        c.flat(c.stroke(vio, 0.6 * c.px), (236, 210, 255), 210)
        c.dot(4.4, 5.0, 0.8, (255, 255, 255))


# =====================================================================================================================
# the table
# =====================================================================================================================
GLYPHS = [
    ('hz_glyph_geostationary_arc', 'BONUS_HZ_GEOSTATIONARY_ARC', -100, g_geostationary_arc),
    ('hz_glyph_lagrange_point', 'BONUS_HZ_LAGRANGE_POINT', -99, g_lagrange_point),
    ('hz_glyph_minimoon', 'BONUS_HZ_MINIMOON', -98, g_minimoon),
    ('hz_glyph_graveyard_orbit', 'BONUS_HZ_GRAVEYARD_ORBIT', -97, g_graveyard_orbit),
    ('hz_glyph_low_energy_corridor', 'BONUS_HZ_LOW_ENERGY_CORRIDOR', -96, g_low_energy_corridor),
    ('hz_glyph_extinct_comet', 'BONUS_HZ_EXTINCT_COMET', -95, g_extinct_comet),
    ('hz_glyph_carbonaceous_asteroid', 'BONUS_HZ_CARBONACEOUS_ASTEROID', -94, g_carbonaceous_asteroid),
    ('hz_glyph_earth_trojan', 'BONUS_HZ_EARTH_TROJAN', -93, g_earth_trojan),
    ('hz_glyph_trojan_swarm', 'BONUS_HZ_TROJAN_SWARM', -92, g_trojan_swarm),
    ('hz_glyph_centaur_planetoid', 'BONUS_HZ_CENTAUR_PLANETOID', -91, g_centaur_planetoid),
    ('hz_glyph_jupiter_family_comet', 'BONUS_HZ_JUPITER_FAMILY_COMET', -90, g_jupiter_family_comet),
    ('hz_glyph_scattered_disc_object', 'BONUS_HZ_SCATTERED_DISC_OBJECT', -89, g_scattered_disc_object),
    ('hz_glyph_gravitational_focus', 'BONUS_HZ_GRAVITATIONAL_FOCUS', -88, g_gravitational_focus),
    ('hz_glyph_heliopause', 'BONUS_HZ_HELIOPAUSE', -87, g_heliopause),
]

# hand corrections after the drawing: FIX[(id, size)] = {(x, y): (r, g, b, a) or None (= clear)}
FIX = {}

CELLS = []
for _gid, _bonus, _idx, _fn in GLYPHS:
    CELLS.append({'id': _gid, 'bonus': _bonus, 'index': _idx, 'row': 17 + _idx // 25, 'col': _idx % 25,
                  'png20': _gid + '.png', 'png16': _gid + '_16.png'})


def draw(gid, size):
    fn = dict((g[0], g[3]) for g in GLYPHS)[gid]
    c = Canvas(size)
    fn(c)
    im = c.result()
    px = im.load()
    for (x, y), v in FIX.get((gid, size), {}).items():
        px[x, y] = CLEAR if v is None else v
    return im


def write_all():
    os.makedirs(PROD, exist_ok=True)
    new = {}
    for cell in CELLS:
        for size in (20, 16):
            im = draw(cell['id'], size)
            new[(cell['id'], size)] = im
            im.save(os.path.join(PROD, cell['png20'] if size == 20 else cell['png16']))
    return new


# =====================================================================================================================
# contact sheet and proof
# =====================================================================================================================
SPEC = {20: dict(fn='GameFont.tga', pitch=21, y0=72), 16: dict(fn='GameFont_75.tga', pitch=17, y0=56)}
DARK, BLACK, LIGHT_BG = (43, 31, 22), (8, 8, 10), (226, 208, 166)     # dark brown panel, black, parchment
# live bonus signs to compare with: 45 (the P2K space resources' shared sign), a mixed handful, round 7's 233-249
LIVE = [45, 10, 15, 19, 40, 59, 60, 36, 22, 171, 192, 228, 141, 187, 232, 233, 240, 241, 244, 246]


def cell_box(size, row, col):
    sp = SPEC[size]
    x0, y0 = col * sp['pitch'], sp['y0'] + row * sp['pitch']
    return (x0, y0, x0 + size, y0 + size)


def live(size, tex):
    return [tex.crop(cell_box(size, 17 + i // 25, i % 25)) for i in LIVE]


def strip(cells, size, bg, gap=4):
    w = gap
    for g in cells:
        w += (size + gap) if g is not None else size // 2
    out = Image.new('RGBA', (w, size + 2 * gap), bg + (255,))
    x = gap
    for g in cells:
        if g is None:
            x += size // 2
            continue
        out.alpha_composite(g, (x, gap))
        x += size + gap
    return out


def on(im, bg, z=1):
    b = Image.new('RGBA', im.size, bg + (255,))
    b.alpha_composite(im)
    return b.resize((im.size[0] * z, im.size[1] * z), Image.NEAREST) if z > 1 else b


def preview(new):
    """Top: the live signs, a gap, the 14 new ones - real size on dark brown, black and parchment, 20 px then 16 px -
    and the same block x3. Below: one tile per resource: its icon, the 20 px sign x4 and the 16 px sign x5 on dark and
    on parchment, and both at real size."""
    rows = []
    for size in (20, 16):
        tex = Image.open(os.path.join(FONTS, SPEC[size]['fn'])).convert('RGBA')
        seq = live(size, tex) + [None, None] + [new[(g[0], size)] for g in GLYPHS]
        for bg in (DARK, BLACK, LIGHT_BG):
            rows.append(strip(seq, size, bg))
    W = max(r.size[0] for r in rows)
    H = sum(r.size[1] for r in rows)
    block = Image.new('RGBA', (W, H), (128, 128, 128, 255))
    y = 0
    for r in rows:
        block.paste(r, (0, y))
        y += r.size[1]
    big = block.resize((W * 3, H * 3), Image.NEAREST)

    tiles = []
    for gid, bonus, idx, _ in GLYPHS:
        name = gid[len('hz_glyph_'):]
        t = Image.new('RGBA', (2 * 80 + 64 + 3 * 8 + 44, 200), (60, 60, 64, 255))
        ip = os.path.join(ICONS, 'hz_bonus_%s.png' % name)
        if os.path.isfile(ip):
            t.alpha_composite(Image.open(ip).convert('RGBA').resize((64, 64), Image.LANCZOS), (4, 4))
        g20, g16 = new[(gid, 20)], new[(gid, 16)]
        x = 4 + 64 + 8
        t.alpha_composite(on(g20, DARK, 4), (x, 4))
        t.alpha_composite(on(g20, LIGHT_BG, 4), (x + 88, 4))
        t.alpha_composite(on(g16, DARK, 5), (x, 92))
        t.alpha_composite(on(g16, LIGHT_BG, 5), (x + 88, 92))
        xr = x + 88 + 80 + 8
        for k, (g, bg) in enumerate(((g20, DARK), (g20, LIGHT_BG), (g16, DARK), (g16, LIGHT_BG))):
            t.alpha_composite(on(g, bg), (xr, 4 + k * 24))
        d = ImageDraw.Draw(t)
        d.text((4, 74), '%d' % idx, fill=(230, 230, 230, 255))
        d.text((4, 176), name[:30], fill=(230, 230, 230, 255))
        tiles.append(t)
    per = 5
    tw, th = tiles[0].size
    grid = Image.new('RGBA', (per * (tw + 6), ((len(tiles) + per - 1) // per) * (th + 6)), (40, 40, 44, 255))
    for i, t in enumerate(tiles):
        grid.paste(t, ((i % per) * (tw + 6), (i // per) * (th + 6)))

    WW = max(W * 3, grid.size[0])
    out = Image.new('RGB', (WW, H + 8 + H * 3 + 8 + grid.size[1]), (128, 128, 128))
    out.paste(block.convert('RGB'), (0, 0))
    out.paste(big.convert('RGB'), (0, H + 8))
    out.paste(grid.convert('RGB'), (0, H + 8 + H * 3 + 8))
    p = os.path.join(OUT, 'r9_glyphs_preview.png')
    out.save(p)
    return p


def proof(new):
    """Place the 14 signs into copies of both installed textures in memory and show rows 13-17 x3; check the
    targets are empty (transparent) today."""
    parts, lines = [], []
    for size in (20, 16):
        sp = SPEC[size]
        tex = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        pat = tex.copy()
        bad = 0
        for cell in CELLS:
            box = cell_box(size, cell['row'], cell['col'])
            if any(v[3] != 0 for v in tex.crop(box).getdata()):
                bad += 1
                lines.append('%s %s index %d (row %d col %d): target cell is NOT empty'
                             % (sp['fn'], cell['id'], cell['index'], cell['row'], cell['col']))
            pat.paste(Image.new('RGBA', (size, size), (0, 0, 0, 0)), box[:2])
            pat.paste(new[(cell['id'], size)], box[:2])
        top, bot = sp['y0'] + 13 * sp['pitch'], sp['y0'] + 18 * sp['pitch']
        crop = pat.crop((0, top, 25 * sp['pitch'], bot))
        for bg in (DARK, LIGHT_BG):
            parts.append(on(crop, bg, 3).convert('RGB'))
        lines.append('%s: %d cells placed in row 13, %d not empty before' % (sp['fn'], len(CELLS), bad))
    Wd = max(p.size[0] for p in parts)
    out = Image.new('RGB', (Wd, sum(p.size[1] + 6 for p in parts)), (255, 0, 255))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.size[1] + 6
    path = os.path.join(OUT, 'r9_glyphs_cells_proof.png')
    out.save(path)
    return path, lines


if __name__ == '__main__':
    new = write_all()
    print('wrote %d files to %s' % (len(new), PROD))
    print(preview(new))
    if '--proof' in sys.argv:
        p, ls = proof(new)
        for l in ls:
            print(l)
        print(p)
    print('DONE')
