# -*- coding: utf-8 -*-
"""Round 8 "Crescendo": the 15 new font signs - six religions (FA FB), eight corporations (FC), one city property (YP).

    python glyphs_r8.py            draw every sign in both font sizes into art/prod/glyph/ and write the preview sheet
                                   art/out/r8_glyphs_preview.png (real size + x3, beside live signs, dark and light)
    python glyphs_r8.py --proof    also art/out/r8_glyphs_cells_proof.png: the religion, corporation and property rows of
                                   BOTH font textures with the new signs placed in their cells IN MEMORY (x3), and a
                                   check that every target cell is today's white placeholder (or empty) - nothing is
                                   written to the game's font files

Interface for the font tool (same as round 7's glyphs_r7.py: files in art/prod/glyph/, 20 x 20 and 16 x 16 RGBA,
transparent background, drawn for each size by itself):

    CELLS        list of dicts, one per font cell to fill (2 per religion / corporation, 1 for the property):
                 {'id', 'variant' ('plain' | 'star'), 'code' (vanilla character code), 'row', 'col',
                  'png20', 'png16' (file names in art/prod/glyph/)}
                 row = (code - 8475) // 25, col = (code - 8475) % 25 (ENGINE_FACTS_R8_FAITH 3.1 / 3.2); the cell of a
                 code is x = col * pitch, y = y0 + row * pitch in GameFont.tga (pitch 21, y0 72) and GameFont_75.tga
                 (pitch 17, y0 56).
    write_all()  draws all signs, writes the files, returns {(id, variant, size): PIL image}
    draw(gid, variant, size) -> PIL RGBA image of one sign

File names: <id>.png / <id>_16.png for the plain sign, <id>_star.png / <id>_star_16.png for the holy city /
headquarters sign (the same badge with a small gold star at the top right, as the live cells). The ids are the ids of
the `glyph` rows of staging/FA FB FC YP art tables.
Religion TGA t -> codes 8550 + 2t (plain) and 8551 + 2t (star); corporation TGA t -> 8650 + 2t and 8651 + 2t
(CvInfos.cpp setChar / setHolyCityChar / setHeadquarterChar); the property Preparedness has FontButtonIndex 16 =
row 12 cell 16 = code 8791 (one cell, no star).
Writes nothing outside art/prod/glyph/ and art/out/.
"""
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
PROD = os.path.join(HERE, 'prod', 'glyph')
OUT = os.path.join(HERE, 'out')
FONTS = os.path.join(MOD, 'Assets', 'res', 'Fonts')

F = 8                              # supersampling factor
LIGHT = (-0.55, -0.835)            # direction TO the light (upper left)
CLEAR = (255, 255, 255, 0)         # fully transparent pixel


def clamp(v, a=0, b=255):
    return a if v < a else b if v > b else v


def mix(c0, c1, t):
    return tuple(int(round(c0[i] + (c1[i] - c0[i]) * t)) for i in range(len(c0)))


def catmull(pts, closed=False, steps=10):
    n = len(pts)
    if n < 3:
        return list(pts)
    out = []
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[(i + 1) % n] if closed else pts[i + 1]
        p3 = pts[(i + 2) % n] if closed else pts[min(i + 2, n - 1)]
        for s in range(steps):
            t = s / float(steps)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


class Canvas(object):
    """Supersampled RGBA canvas; coordinates are always in a 20 x 20 unit space (y down)."""

    def __init__(self, size):
        self.size = size
        self.small = size < 20
        self.N = size * F
        self.k = self.N / 20.0
        self.px = 20.0 / size           # units per final pixel
        self.im = Image.new('RGBA', (self.N, self.N), (0, 0, 0, 0))
        self.rot = None

    def P(self, x, y):
        if self.rot:
            cx, cy, a = self.rot
            ca, sa = math.cos(a), math.sin(a)
            x, y = cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca
        return (x * self.k, y * self.k)

    def rotate(self, cx, cy, deg):
        self.rot = (cx, cy, math.radians(deg)) if deg else None

    def blank(self):
        return Image.new('L', (self.N, self.N), 0)

    def full(self):
        return Image.new('L', (self.N, self.N), 255)

    def poly(self, pts):
        m = self.blank()
        ImageDraw.Draw(m).polygon([self.P(x, y) for x, y in pts], fill=255)
        return m

    def blob(self, pts, steps=10):
        return self.poly(catmull(pts, True, steps))

    def ell_pts(self, cx, cy, rx, ry, ang=0.0, n=90):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        return out

    def ell(self, cx, cy, rx, ry=None, ang=0.0):
        return self.poly(self.ell_pts(cx, cy, rx, rx if ry is None else ry, ang))

    def ring(self, cx, cy, r0, r1, ry_k=1.0, ang=0.0):
        return self.SUB(self.ell(cx, cy, r1, r1 * ry_k, ang), self.ell(cx, cy, r0, r0 * ry_k, ang))

    def rrect(self, x0, y0, x1, y1, r):
        cx, cy, w, h = (x0 + x1) / 2.0, (y0 + y1) / 2.0, x1 - x0, y1 - y0
        pts = []
        for (qx, qy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                             (-w / 2 + r, -h / 2 + r, 180)):
            for i in range(10):
                t = math.radians(a0 + 9 * i)
                pts.append((cx + qx + r * math.cos(t), cy + qy + r * math.sin(t)))
        return self.poly(pts)

    def stroke(self, pts, w0, w1=None, smooth=True, steps=12):
        """round-capped stroke along pts; widths in UNITS"""
        w1 = w0 if w1 is None else w1
        path = catmull(pts, False, steps) if smooth and len(pts) > 2 else self._dense(pts)
        L = [0.0]
        for i in range(1, len(path)):
            L.append(L[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))
        tot = L[-1] or 1.0
        m = self.blank()
        d = ImageDraw.Draw(m)
        for i in range(len(path)):
            r = (w0 + (w1 - w0) * L[i] / tot) / 2.0 * self.k
            x, y = self.P(*path[i])
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        return m

    def _dense(self, pts):
        out = []
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 4))
            for s in range(n):
                out.append((x0 + (x1 - x0) * s / float(n), y0 + (y1 - y0) * s / float(n)))
        out.append(pts[-1])
        return out

    def star(self, cx, cy, r, inner=0.45, n=5, rot=-90.0):
        pts = []
        for i in range(2 * n):
            rr = r if i % 2 == 0 else r * inner
            a = math.radians(rot) + math.pi * i / n
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return self.poly(pts)

    @staticmethod
    def AND(a, b):
        return ImageChops.multiply(a, b)

    @staticmethod
    def SUB(a, b):
        return ImageChops.subtract(a, b)

    @staticmethod
    def OR(a, b):
        return ImageChops.lighter(a, b)

    def erode(self, m, w):
        """shrink the mask by w FINAL pixels"""
        r = max(1, int(round(w * F)))
        out = m
        while r > 0:
            s = min(r, 4)
            out = out.filter(ImageFilter.MinFilter(2 * s + 1))
            r -= s
        return out

    def grow(self, m, w):
        r = max(1, int(round(w * F)))
        out = m
        while r > 0:
            s = min(r, 4)
            out = out.filter(ImageFilter.MaxFilter(2 * s + 1))
            r -= s
        return out

    def flat(self, m, col, alpha=255):
        a = m if alpha == 255 else m.point(lambda v: v * alpha // 255)
        layer = Image.new('RGBA', (self.N, self.N), tuple(col[:3]) + (0,))
        layer.putalpha(a)
        self.im.alpha_composite(layer)

    def grad(self, m, hi, base, lo, mode='lin', light=LIGHT, focus=None, spread=1.0, alpha=255):
        """shaded fill: lin = linear along the light direction, rad = round body with a highlight toward the light"""
        bb = m.getbbox()
        if not bb:
            return
        x0, y0, x1, y1 = bb
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        R = max(x1 - x0, y1 - y0) / 2.0 * spread
        lx, ly = light
        if focus is not None:
            hx, hy = self.P(*focus)
        else:
            hx, hy = cx + lx * R * 0.45, cy + ly * R * 0.45
        lut = []
        for v in range(256):
            t = v / 127.5 - 1.0
            lut.append(mix(base, hi, t) if t >= 0 else mix(base, lo, -t))
        tv = Image.new('L', (x1 - x0, y1 - y0), 0)
        data = []
        for y in range(y0, y1):
            for x in range(x0, x1):
                if mode == 'lin':
                    t = ((x - cx) * lx + (y - cy) * ly) / R
                else:
                    t = 1.0 - 2.0 * math.hypot(x - hx, y - hy) / (1.55 * R)
                data.append(int(clamp((t + 1.0) * 127.5)))
        tv.putdata(data)
        rgb = Image.merge('RGB', [tv.point([lut[i][c] for i in range(256)]) for c in range(3)])
        layer = Image.new('RGBA', (self.N, self.N), (0, 0, 0, 0))
        layer.paste(rgb, (x0, y0))
        layer.putalpha(m if alpha == 255 else m.point(lambda v: v * alpha // 255))
        self.im.alpha_composite(layer)

    def rim(self, m, col, w=1.0, alpha=215):
        self.flat(self.SUB(m, self.erode(m, w)), col, alpha)

    def outline(self, m, col, w=0.6, alpha=255):
        """a contour OUTSIDE the mask, w final pixels wide (drawn before the shape itself)"""
        self.flat(self.SUB(self.grow(m, w), m), col, alpha)

    def dot(self, x, y, r, col, alpha=255):
        """round dot, r in FINAL pixels"""
        m = self.blank()
        cx, cy = self.P(x, y)
        rr = r * F
        ImageDraw.Draw(m).ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=255)
        self.flat(m, col, alpha)

    def line(self, pts, w, col, alpha=255, w1=None, smooth=True):
        """stroke with width in FINAL pixels"""
        self.flat(self.stroke(pts, w * self.px, (w1 if w1 is not None else w) * self.px, smooth), col, alpha)

    def result(self):
        im = self.im.convert('RGBa').reduce(F).convert('RGBA')
        px = im.load()
        for y in range(self.size):
            for x in range(self.size):
                r, g, b, a = px[x, y]
                if a < 26:
                    px[x, y] = CLEAR
                elif a > 235:
                    px[x, y] = (r, g, b, 255)
        return im


# =====================================================================================================================
# shared pieces: the round badge of the live religion / corporation rows and the holy-city / headquarters star
# =====================================================================================================================
def badge(c, hi, base, lo, rim):
    """Coin-like disc filling the cell (as the live badges: diameter 20, lit from the upper left, a darker rim)."""
    disc = c.ell(10, 10, 9.85)
    c.grad(disc, hi, base, lo, mode='rad', focus=(6.8, 6.2))
    c.rim(disc, rim, 0.9 if c.small else 1.0, 235)
    return disc


def inner(c):
    """the face of the badge inside its rim (to clip emblems)"""
    return c.ell(10, 10, 9.85 - 1.2 * c.px)


def holy_star(c):
    """small gold star at the top right, half over the badge, as on the live holy-city / headquarters cells"""
    s = c.small
    cx, cy, r = (16.0, 3.9, 3.95) if not s else (15.7, 4.2, 4.5)
    st = c.star(cx, cy, r, 0.48)
    c.flat(c.grow(st, 0.55), (70, 40, 5), 235)
    c.grad(st, (255, 248, 170), (250, 205, 50), (190, 120, 10), spread=0.8)


# =====================================================================================================================
# the six religions
# =====================================================================================================================
OCHRE = ((240, 120, 76), (204, 74, 42), (130, 40, 18))
WHITE = (252, 248, 240)


def g_dreaming(c):
    """The Dreaming: the waterhole sign of desert painting - two rings and a centre dot, red ochre, white outline."""
    s = c.small
    badge(c, (150, 92, 54), (98, 54, 28), (44, 22, 10), (26, 12, 4))
    if not s:
        parts = [c.ring(10, 10, 4.95, 7.15), c.ring(10, 10, 2.35, 3.85), c.ell(10, 10, 1.2)]
        ow = 0.55
    else:
        parts = [c.ring(10, 10, 5.3, 7.45), c.ring(10, 10, 2.55, 3.95), c.ell(10, 10, 1.35)]
        ow = 0.5
    allm = c.blank()
    for m in parts:
        allm = c.OR(allm, m)
    c.flat(c.grow(allm, ow), WHITE)
    c.grad(allm, *OCHRE, mode='rad', focus=(7.5, 7.0), spread=1.0)


def g_bon(c):
    """Bon: the sacred mountain of Zhangzhung - a white peak with a small sun disc above it, white on deep blue."""
    s = c.small
    badge(c, (90, 130, 228), (34, 66, 168), (12, 26, 92), (6, 12, 48))
    face = inner(c)
    pk = [(1.0, 16.8), (4.6, 12.6), (6.1, 12.6), (10.0, 6.4), (13.9, 12.6), (15.4, 12.6), (19.0, 16.8), (19.0, 20), (1.0, 20)]
    if s:
        pk = [(1.0, 16.6), (5.2, 11.9), (10.0, 6.2), (14.8, 11.9), (19.0, 16.6), (19.0, 20), (1.0, 20)]
    m = c.AND(c.poly(pk), face)
    c.grad(m, (255, 255, 255), (238, 244, 255), (186, 202, 236))
    shade = c.AND(m, c.poly([(10.0, 6.4), (19.5, 18.0), (19.5, 20), (10.0, 20)]))
    c.flat(shade, (150, 172, 222), 150)
    c.rim(m, (20, 36, 96), 0.7, 200)
    sun = c.ell(10, 3.6 if not s else 3.5, 1.9 if not s else 2.15)
    c.flat(c.grow(sun, 0.4), (20, 36, 96), 160)
    c.grad(sun, (255, 255, 255), (250, 250, 246), (210, 214, 230), mode='rad')


PHRYGIAN = [(-0.46, 0.0), (-0.52, -0.30), (-0.42, -0.62), (-0.16, -0.88), (0.14, -0.98), (0.40, -0.93), (0.56, -0.74),
            (0.54, -0.56), (0.42, -0.52), (0.38, -0.40), (0.44, 0.0)]


def g_mithraism(c):
    """Mithraism: a red Phrygian cap with its forward-curled top, red on a night-blue badge, white outline."""
    s = c.small
    badge(c, (80, 96, 178), (34, 46, 118), (10, 14, 50), (6, 8, 30))
    cx, base, h = (9.6, 15.9, 11.8) if not s else (9.6, 16.0, 12.4)
    cap = c.blob([(cx + u * h, base + v * h) for (u, v) in PHRYGIAN], steps=6)
    c.flat(c.grow(cap, 0.6 if not s else 0.55), WHITE)
    c.grad(cap, (255, 120, 100), (204, 40, 32), (120, 14, 12))
    brim = c.AND(cap, c.poly([(0, base - 2.0), (20, base - 2.0), (20, 20), (0, 20)]))
    c.flat(brim, (130, 18, 16), 230)
    if not s:
        c.line([(cx - 0.2 * h, base - 0.62 * h), (cx + 0.12 * h, base - 0.86 * h)], 0.6, (255, 170, 150), 170)


def g_manichaeism(c):
    """Manichaeism: Light and Darkness mixed - a disc half gold, half indigo, split on the diagonal, on a dark badge."""
    s = c.small
    badge(c, (58, 54, 110), (24, 22, 58), (6, 6, 20), (2, 2, 10))
    r = 6.9 if not s else 7.3
    disc = c.ell(10, 10, r)
    c.flat(c.grow(disc, 0.6), (250, 205, 70))
    light = c.AND(disc, c.poly([(-1, -1), (21, -1), (-1, 21)]))
    dark = c.SUB(disc, light)
    c.grad(dark, (110, 104, 220), (62, 54, 170), (30, 24, 96))
    c.grad(light, (255, 248, 190), (250, 196, 50), (200, 128, 20), mode='rad', focus=(6.5, 6.5))
    c.line([(10 - r * 0.72, 10 + r * 0.72), (10 + r * 0.72, 10 - r * 0.72)], 0.5, (255, 240, 180), 180, smooth=False)


def g_spiritism(c):
    """Spiritism: a tiny open book with a white spark above it, white and pale blue on a dark-blue badge."""
    s = c.small
    badge(c, (72, 104, 188), (30, 56, 128), (10, 20, 62), (6, 12, 38))
    y0 = 9.0 if not s else 8.8
    left = c.poly([(10, y0 + 2.6), (6.6, y0 + 0.9), (2.8, y0 + 1.3), (2.8, y0 + 6.9), (6.6, y0 + 6.5), (10, y0 + 7.9)])
    right = c.poly([(10, y0 + 2.6), (13.4, y0 + 0.9), (17.2, y0 + 1.3), (17.2, y0 + 6.9), (13.4, y0 + 6.5), (10, y0 + 7.9)])
    book = c.OR(left, right)
    cover = c.poly([(10, y0 + 3.4), (6.6, y0 + 1.8), (2.0, y0 + 2.1), (2.0, y0 + 7.8), (6.6, y0 + 7.5), (10, y0 + 9.2),
                    (13.4, y0 + 7.5), (18.0, y0 + 7.8), (18.0, y0 + 2.1), (13.4, y0 + 1.8)])
    c.grad(cover, (110, 150, 220), (40, 70, 150), (16, 30, 80))
    c.rim(cover, (8, 16, 46), 0.6, 220)
    c.grad(left, (255, 255, 255), (244, 248, 255), (200, 214, 240))
    c.grad(right, (240, 246, 255), (214, 228, 250), (166, 188, 228))
    c.line([(10, y0 + 2.8), (10, y0 + 7.7)], 0.7 if not s else 0.8, (70, 100, 170), 240, smooth=False)
    if not s:
        for k in range(3):
            yy = y0 + 3.0 + 1.3 * k
            c.line([(4.0, yy - 0.5), (8.6, yy + 0.4)], 0.45, (140, 165, 215), 210, smooth=False)
            c.line([(11.4, yy + 0.4), (16.0, yy - 0.5)], 0.45, (140, 165, 215), 210, smooth=False)
    sx, sy = 10.0, (4.4 if not s else 4.2)
    glow = c.ell(sx, sy, 3.4).filter(ImageFilter.GaussianBlur(F * 0.9))
    c.flat(glow, (200, 225, 255), 170)
    c.flat(c.star(sx, sy, 3.9 if not s else 4.3, 0.28, n=4, rot=-90), (255, 255, 255))


def g_gaianism(c):
    """Gaianism: a small blue globe with a green leaf curling round its lower half, on a dark badge."""
    s = c.small
    badge(c, (56, 76, 136), (22, 34, 80), (6, 10, 30), (3, 5, 16))
    gx, gy, gr = 10.0, 8.6, (5.0 if not s else 5.3)
    globe = c.ell(gx, gy, gr)
    c.grad(globe, (190, 230, 255), (64, 146, 246), (20, 62, 160), mode='rad', focus=(gx - 2.0, gy - 2.2))
    if not s:
        c.flat(c.AND(globe, c.blob([(8.0, 6.4), (10.4, 5.6), (11.6, 7.4), (10.0, 9.2), (8.4, 8.6)], 6)), (90, 180, 90), 220)
    c.rim(globe, (10, 30, 80), 0.6, 210)
    # the leaf: a crescent round the lower half, its tip curling up at the right
    pts_out, pts_in = [], []
    ro, ri = gr + 2.5, gr + 0.7
    for i in range(25):
        t = math.radians(165 - 150 * i / 24.0)
        w = math.sin(math.pi * i / 24.0)
        pts_out.append((gx + (ri + (ro - ri) * (0.15 + 0.85 * w)) * math.cos(t), gy + (ri + (ro - ri) * (0.15 + 0.85 * w)) * math.sin(t) * 1.0 + 0.6))
        pts_in.append((gx + ri * math.cos(t), gy + ri * math.sin(t) + 0.6))
    leaf = c.poly(pts_out + pts_in[::-1])
    c.flat(c.grow(leaf, 0.45), (10, 40, 14), 220)
    c.grad(leaf, (196, 255, 140), (92, 206, 76), (30, 116, 40))
    mid = [(gx + (ri + (ro - ri) * 0.45 * math.sin(math.pi * i / 12.0)) * math.cos(math.radians(160 - 140 * i / 12.0)),
            gy + (ri + (ro - ri) * 0.45 * math.sin(math.pi * i / 12.0)) * math.sin(math.radians(160 - 140 * i / 12.0)) + 0.6) for i in range(13)]
    if not s:
        c.line(mid, 0.45, (40, 120, 40), 200)


# =====================================================================================================================
# the eight corporations
# =====================================================================================================================
WHITE_BADGE = ((255, 255, 255), (238, 234, 226), (176, 170, 158), (96, 88, 78))
NAVY_BADGE = ((70, 92, 160), (26, 42, 96), (8, 14, 42), (4, 8, 26))


def g_hansa(c):
    """Hanseatic League: a single-masted cog with a square sail, dark red on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    red, red_hi, red_lo = (138, 22, 22), (206, 60, 50), (80, 10, 10)
    hull = c.poly([(2.4, 11.2), (4.8, 11.2), (5.2, 12.8), (14.8, 12.8), (15.2, 11.0), (17.6, 11.0), (16.6, 14.0), (14.0, 16.2),
                   (6.0, 16.2), (3.4, 14.2)])
    mast = c.stroke([(10, 13.0), (10, 2.0)], 1.2 if not s else 1.4, smooth=False)
    sail = c.blob([(6.6, 4.0), (10, 3.7), (13.4, 4.0), (13.9, 6.2), (13.4, 8.6), (10, 8.3), (6.6, 8.6), (6.1, 6.2)], 4)
    c.flat(mast, red_lo)
    c.flat(c.stroke([(5.8, 3.7), (14.2, 3.7)], 0.9 if not s else 1.1, smooth=False), red_lo)
    c.flat(c.stroke([(10, 8.6), (4.2, 11.4)], 0.5 if not s else 0.7, smooth=False), red_lo, 200)
    c.flat(c.stroke([(10, 8.6), (15.8, 11.2)], 0.5 if not s else 0.7, smooth=False), red_lo, 200)
    c.grad(sail, (250, 110, 90), (210, 52, 42), (140, 24, 18))
    if not s:
        for x in (8.0, 12.0):
            c.line([(x, 4.4), (x, 8.9)], 0.4, (140, 24, 18), 170, smooth=False)
    c.rim(sail, (90, 12, 10), 0.6, 220)
    c.grad(hull, red_hi, red, red_lo)
    c.rim(hull, (60, 6, 6), 0.6, 230)
    if not s:
        c.line([(5.6, 13.2), (14.4, 13.2)], 0.45, (230, 120, 100), 160, smooth=False)
    pen = c.poly([(10.4, 1.9), (13.8, 2.6), (10.4, 3.3)])
    c.flat(pen, red)


def g_voc(c):
    """Dutch East India Company: the company mark - a V with an O on its left arm and a C on its right arm, black on
    a white badge (the twin of the corporation button)."""
    s = c.small
    badge(c, *WHITE_BADGE)
    ink = (22, 22, 22)
    w = 1.9 if not s else 2.2
    V = c.OR(c.stroke([(4.8, 4.0), (10, 15.8)], w, smooth=False), c.stroke([(15.2, 4.0), (10, 15.8)], w, smooth=False))
    if not s:
        V = c.OR(V, c.OR(c.stroke([(3.6, 4.0), (6.2, 4.0)], 1.0, smooth=False), c.stroke([(13.8, 4.0), (16.4, 4.0)], 1.0, smooth=False)))
    O = c.ring(6.4, 9.0, 1.5 if not s else 1.4, 2.6 if not s else 2.9)
    Cm = c.SUB(c.ring(13.6, 9.0, 1.5 if not s else 1.4, 2.6 if not s else 2.9), c.poly([(13.6, 9.0), (17.5, 6.6), (17.5, 11.4)]))
    oc = c.OR(O, Cm)
    c.flat(oc, ink)
    c.flat(c.SUB(c.grow(V, 0.5), V), (238, 234, 226))
    c.flat(V, ink)
    if not s:
        top = c.AND(oc, c.poly([(0, 0), (20, 0), (20, 8.2), (0, 8.2)]))
        c.flat(c.SUB(c.grow(top, 0.45), top), (238, 234, 226))
        c.flat(top, ink)


def g_clean_room_foundries(c):
    """Clean Room Foundries: a square silicon chip with short pins on all four sides, steel blue on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    blue, hi, lo = (58, 106, 156), (130, 170, 214), (28, 58, 96)
    pins = c.blank()
    offs = (-2.4, 0.0, 2.4) if not s else (-2.3, 0.0, 2.3)
    pw, pl = (0.65, 1.9) if not s else (0.75, 2.0)
    for o in offs:
        for (x0, y0, x1, y1) in ((10 + o - pw, 4.0, 10 + o + pw, 4.0 + pl + 1.0), (10 + o - pw, 16.0 - pl - 1.0, 10 + o + pw, 16.0),
                                 (4.0, 10 + o - pw, 4.0 + pl + 1.0, 10 + o + pw), (16.0 - pl - 1.0, 10 + o - pw, 16.0, 10 + o + pw)):
            pins = c.OR(pins, c.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]))
    c.grad(pins, (190, 210, 230), (120, 150, 186), (70, 96, 130))
    chip = c.rrect(6.1, 6.1, 13.9, 13.9, 0.8)
    c.grad(chip, hi, blue, lo)
    c.rim(chip, (16, 36, 66), 0.7, 230)
    core = c.rrect(8.3, 8.3, 11.7, 11.7, 0.4)
    c.grad(core, (210, 230, 250), (150, 190, 228), (90, 130, 180))


def g_shackleton_ice(c):
    """Shackleton Ice Company: a white crescent Moon cradling a pale blue ice crystal, on a dark grey badge."""
    s = c.small
    badge(c, (100, 106, 116), (58, 62, 70), (24, 26, 30), (12, 13, 16))
    cres = c.SUB(c.ell(9.2, 10.8, 6.6), c.ell(11.6, 8.6, 5.6))
    c.grad(cres, (255, 255, 255), (232, 236, 242), (160, 168, 182))
    c.rim(cres, (40, 44, 52), 0.6, 200)
    c.rotate(11.7, 8.9, -25)
    cr_ = c.poly([(11.7, 3.9), (13.9, 6.3), (13.9, 11.5), (11.7, 13.9), (9.5, 11.5), (9.5, 6.3)]) if not s else \
        c.poly([(11.7, 3.6), (14.1, 6.2), (14.1, 11.6), (11.7, 14.2), (9.3, 11.6), (9.3, 6.2)])
    c.rotate(0, 0, 0)
    c.flat(c.grow(cr_, 0.5), (20, 60, 100), 220)
    c.grad(cr_, (235, 250, 255), (160, 220, 255), (70, 150, 210))
    if not s:
        c.rotate(11.7, 8.9, -25)
        c.line([(10.6, 6.6), (10.6, 11.2)], 0.5, (255, 255, 255), 200, smooth=False)
        c.rotate(0, 0, 0)


def g_lagrange_habitat(c):
    """Lagrange Habitat Company: a wheel habitat seen at an angle, a green ring with spokes, on a white badge."""
    s = c.small
    badge(c, *WHITE_BADGE)
    g_hi, g, g_lo = (120, 210, 130), (46, 154, 74), (20, 90, 40)
    ang = -18
    spokes = c.blank()
    c.rotate(10, 10, ang)
    for a in (20, 110, 200, 290):
        t = math.radians(a)
        spokes = c.OR(spokes, c.stroke([(10, 10), (10 + 6.4 * math.cos(t), 10 + 2.9 * math.sin(t))], 0.8 if not s else 1.0, smooth=False))
    c.rotate(0, 0, 0)
    c.flat(spokes, (30, 110, 56))
    ring_ = c.SUB(c.ell(10, 10, 8.0, 4.0, ang), c.ell(10, 10, 5.4, 2.0, ang)) if not s else \
        c.SUB(c.ell(10, 10, 8.2, 4.3, ang), c.ell(10, 10, 5.2, 1.9, ang))
    c.grad(ring_, g_hi, g, g_lo)
    c.rim(ring_, (14, 66, 30), 0.6, 220)
    hub = c.ell(10, 10, 1.6 if not s else 1.8)
    c.grad(hub, (170, 236, 170), (80, 190, 100), (30, 110, 50), mode='rad')


def g_outer_volatiles(c):
    """Outer System Volatiles Company: a rounded fuel tank with a single drop above it, orange on a dark-blue badge."""
    s = c.small
    badge(c, *NAVY_BADGE)
    o_hi, o, o_lo = (255, 196, 110), (240, 138, 42), (160, 70, 10)
    tank = c.rrect(6.6, 9.4, 13.4, 16.6, 2.6) if not s else c.rrect(6.3, 9.2, 13.7, 16.8, 2.8)
    c.grad(tank, o_hi, o, o_lo)
    if not s:
        for y in (11.4, 14.6):
            c.flat(c.AND(tank, c.poly([(0, y - 0.35), (20, y - 0.35), (20, y + 0.35), (0, y + 0.35)])), (170, 80, 14), 220)
    c.rim(tank, (60, 26, 4), 0.6, 220)
    dx, dy, dh = 10.0, 2.6, 5.4
    drop = c.poly([(dx, dy)] + [(dx + 2.0 * math.cos(math.radians(a)), dy + dh - 2.0 + 2.0 * math.sin(math.radians(a))) for a in range(-30, 211, 10)])
    c.grad(drop, o_hi, o, o_lo, mode='rad', focus=(dx - 0.8, dy + dh - 2.6))
    c.rim(drop, (60, 26, 4), 0.6, 220)


def g_sunward_power(c):
    """Sunward Power Company: a rayed sun with a thin lightning stroke across it, yellow on a dark-blue badge."""
    s = c.small
    badge(c, *NAVY_BADGE)
    y_hi, y, y_lo = (255, 250, 170), (246, 204, 48), (190, 130, 10)
    rays = c.blank()
    n = 12 if not s else 8
    for i in range(n):
        a = 2 * math.pi * i / n
        a1, a2 = a - math.pi / n * 0.55, a + math.pi / n * 0.55
        rays = c.OR(rays, c.poly([(10 + 3.6 * math.cos(a1), 10 + 3.6 * math.sin(a1)), (10 + 7.6 * math.cos(a), 10 + 7.6 * math.sin(a)),
                                  (10 + 3.6 * math.cos(a2), 10 + 3.6 * math.sin(a2))]))
    c.grad(rays, y_hi, y, y_lo)
    disc = c.ell(10, 10, 4.4)
    c.grad(disc, y_hi, y, y_lo, mode='rad')
    bolt = c.poly([(11.4, 4.2), (8.2, 10.4), (10.3, 10.4), (8.6, 15.8), (12.2, 9.0), (10.1, 9.0), (12.3, 4.2)])
    c.flat(bolt, (26, 42, 96))


def g_deep_space_shipwrights(c):
    """Deep Space Shipwrights: a wide square sail with a small hull at its centre, white on a deep-violet badge."""
    s = c.small
    badge(c, (120, 78, 190), (68, 32, 126), (26, 10, 56), (14, 4, 32))
    k = 6.9 if not s else 7.4
    sail = c.poly([(10, 10 - k), (10 + k, 10), (10, 10 + k), (10 - k, 10)])
    c.grad(sail, (255, 255, 255), (236, 232, 248), (184, 172, 214))
    c.rim(sail, (40, 18, 80), 0.6, 210)
    c.line([(10, 10 - k + 0.6), (10, 10 + k - 0.6)], 0.5 if not s else 0.6, (100, 70, 160), 220, smooth=False)
    c.line([(10 - k + 0.6, 10), (10 + k - 0.6, 10)], 0.5 if not s else 0.6, (100, 70, 160), 220, smooth=False)
    hull = c.rrect(8.6, 8.4, 11.4, 11.6, 0.9)
    c.flat(c.grow(hull, 0.5), (60, 30, 110))
    c.grad(hull, (255, 255, 255), (232, 228, 246), (170, 160, 200))


# =====================================================================================================================
# the property: Preparedness
# =====================================================================================================================
def g_preparedness(c):
    """Preparedness: a bell with a short clapper seen from the front, safety orange with a thin dark outline."""
    s = c.small
    cx = 10.0
    body = c.blob([(cx - 2.6, 3.2), (cx - 3.6, 5.6), (cx - 4.0, 9.6), (cx - 5.2, 12.6), (cx - 7.6, 14.3), (cx + 7.6, 14.3), (cx + 5.2, 12.6),
                   (cx + 4.0, 9.6), (cx + 3.6, 5.6), (cx + 2.6, 3.2), (cx, 2.4)], 6)
    lip = c.rrect(cx - 8.2, 13.2, cx + 8.2, 15.7, 1.2)
    loop = c.ring(cx, 2.1, 0.75, 1.75) if not s else c.ring(cx, 2.2, 0.7, 1.85)
    clap = c.ell(cx, 17.0, 1.75 if not s else 1.95)
    allm = c.OR(c.OR(body, lip), c.OR(loop, clap))
    c.flat(c.grow(allm, 0.75), (58, 28, 4))
    c.grad(c.OR(loop, clap), (255, 200, 110), (232, 116, 0), (150, 64, 0))
    c.grad(body, (255, 196, 96), (240, 120, 0), (164, 66, 0))
    c.grad(lip, (255, 186, 80), (226, 106, 0), (150, 58, 0))
    c.line([(cx - 2.2, 4.6), (cx - 3.0, 9.0), (cx - 4.6, 12.0)], 0.7 if not s else 0.8, (255, 236, 190), 200)
    c.flat(c.AND(body, c.poly([(0, 12.4), (20, 12.4), (20, 13.4), (0, 13.4)])), (150, 60, 0), 160)


# =====================================================================================================================
# the table: (id, kind, number, function); kind 'rel' -> TGA index, 'corp' -> TGA index, 'prop' -> FontButtonIndex
# =====================================================================================================================
GLYPHS = [
    ('hz_rel_dreaming', 'rel', 29, g_dreaming),
    ('hz_rel_bon', 'rel', 30, g_bon),
    ('hz_rel_mithraism', 'rel', 31, g_mithraism),
    ('hz_rel_manichaeism', 'rel', 32, g_manichaeism),
    ('hz_rel_spiritism', 'rel', 33, g_spiritism),
    ('hz_rel_gaianism', 'rel', 34, g_gaianism),
    ('hz_corp_hansa', 'corp', 23, g_hansa),
    ('hz_corp_voc', 'corp', 24, g_voc),
    ('hz_corp_clean_room_foundries', 'corp', 25, g_clean_room_foundries),
    ('hz_corp_shackleton_ice', 'corp', 26, g_shackleton_ice),
    ('hz_corp_lagrange_habitat', 'corp', 27, g_lagrange_habitat),
    ('hz_corp_outer_volatiles', 'corp', 28, g_outer_volatiles),
    ('hz_corp_sunward_power', 'corp', 29, g_sunward_power),
    ('hz_corp_deep_space_shipwrights', 'corp', 30, g_deep_space_shipwrights),
    ('hz_glyph_preparedness', 'prop', 16, g_preparedness),
]

# hand corrections after the drawing: FIX[(id, variant, size)] = {(x, y): (r, g, b, a) or None (= clear)}
FIX = {}


def _codes(kind, num):
    if kind == 'rel':
        return [('plain', 8550 + 2 * num), ('star', 8551 + 2 * num)]
    if kind == 'corp':
        return [('plain', 8650 + 2 * num), ('star', 8651 + 2 * num)]
    return [('plain', 8475 + 12 * 25 + num)]          # properties: row 12, cell = FontButtonIndex


def _file(gid, variant, size):
    return gid + ('_star' if variant == 'star' else '') + ('' if size == 20 else '_16') + '.png'


CELLS = []
for _gid, _kind, _num, _fn in GLYPHS:
    for _variant, _code in _codes(_kind, _num):
        CELLS.append({'id': _gid, 'variant': _variant, 'code': _code, 'row': (_code - 8475) // 25, 'col': (_code - 8475) % 25,
                      'png20': _file(_gid, _variant, 20), 'png16': _file(_gid, _variant, 16)})


def draw(gid, variant, size):
    fn = dict((g[0], g[3]) for g in GLYPHS)[gid]
    c = Canvas(size)
    fn(c)
    if variant == 'star':
        holy_star(c)
    im = c.result()
    px = im.load()
    for (x, y), v in FIX.get((gid, variant, size), {}).items():
        px[x, y] = CLEAR if v is None else v
    return im


def write_all():
    os.makedirs(PROD, exist_ok=True)
    new = {}
    for cell in CELLS:
        for size in (20, 16):
            im = draw(cell['id'], cell['variant'], size)
            new[(cell['id'], cell['variant'], size)] = im
            im.save(os.path.join(PROD, cell['png20'] if size == 20 else cell['png16']))
    return new


# =====================================================================================================================
# preview and proof
# =====================================================================================================================
SPEC = {20: dict(fn='GameFont.tga', pitch=21, y0=72), 16: dict(fn='GameFont_75.tga', pitch=17, y0=56)}
BGS = [(43, 31, 22), (8, 8, 10), (226, 208, 166)]          # dark brown panel, black, parchment
LIVE = {'rel': [8550, 8552, 8554], 'rel_star': [8551, 8553, 8555], 'corp': [8650, 8652, 8666], 'corp_star': [8651, 8653, 8667],
        'prop': [8775, 8787, 8776]}


def cell_box(size, code):
    sp = SPEC[size]
    r, col = divmod(code - 8475, 25)
    x0, y0 = col * sp['pitch'], sp['y0'] + r * sp['pitch']
    return (x0, y0, x0 + size, y0 + size)


def live(size, codes, tex=None):
    tex = tex or Image.open(os.path.join(FONTS, SPEC[size]['fn'])).convert('RGBA')
    return [tex.crop(cell_box(size, c)) for c in codes]


def group_row(cells, size, bg, gap=4, sep=None):
    """cells: list of images or None (None = a wider gap)"""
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


def preview(new):
    """Real-size rows (dark brown, black, parchment; 20 px then 16 px), each group beside three live signs, and the
    same block enlarged x3 below."""
    rows = []
    for size in (20, 16):
        tex = Image.open(os.path.join(FONTS, SPEC[size]['fn'])).convert('RGBA')
        rel = [g[0] for g in GLYPHS if g[1] == 'rel']
        corp = [g[0] for g in GLYPHS if g[1] == 'corp']
        seq = (live(size, LIVE['rel'], tex) + [None] + [new[(i, 'plain', size)] for i in rel] + [None, None] +
               live(size, LIVE['rel_star'], tex) + [None] + [new[(i, 'star', size)] for i in rel] + [None, None] +
               live(size, LIVE['prop'], tex) + [None] + [new[('hz_glyph_preparedness', 'plain', size)]])
        seq2 = (live(size, LIVE['corp'], tex) + [None] + [new[(i, 'plain', size)] for i in corp] + [None, None] +
                live(size, LIVE['corp_star'], tex) + [None] + [new[(i, 'star', size)] for i in corp])
        for bg in BGS:
            rows.append(group_row(seq, size, bg))
        for bg in BGS:
            rows.append(group_row(seq2, size, bg))
    W = max(r.size[0] for r in rows)
    H = sum(r.size[1] for r in rows)
    block = Image.new('RGBA', (W, H), (128, 128, 128, 255))
    y = 0
    for r in rows:
        block.paste(r, (0, y))
        y += r.size[1]
    big = block.resize((W * 3, H * 3), Image.NEAREST)
    out = Image.new('RGB', (W * 3, H + 8 + H * 3), (128, 128, 128))
    out.paste(block.convert('RGB'), (0, 0))
    out.paste(big.convert('RGB'), (0, H + 8))
    p = os.path.join(OUT, 'r8_glyphs_preview.png')
    out.save(p)
    return p


def proof(new):
    """Place the new signs into copies of both textures in memory and show rows 3-12 enlarged; check the targets."""
    parts, lines = [], []
    for size in (20, 16):
        sp = SPEC[size]
        tex = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
        pat = tex.copy()
        for cell in CELLS:
            box = cell_box(size, cell['code'])
            before = tex.crop(box)
            vals = set(before.getdata())
            state = 'white' if vals == {(255, 255, 255, 255)} else ('empty' if all(v[3] == 0 for v in vals) else 'USED')
            if state == 'USED':
                lines.append('%s %s %s code %d: target cell is NOT a placeholder' % (sp['fn'], cell['id'], cell['variant'], cell['code']))
            clear = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            pat.paste(clear, box[:2])
            pat.paste(new[(cell['id'], cell['variant'], size)], box[:2])
        top, bot = sp['y0'] + 3 * sp['pitch'], sp['y0'] + 13 * sp['pitch']
        crop = pat.crop((0, top, 25 * sp['pitch'], bot))
        for bg in ((43, 31, 22), (226, 208, 166)):
            b = Image.new('RGBA', crop.size, bg + (255,))
            b.alpha_composite(crop)
            parts.append(b.resize((b.size[0] * 3, b.size[1] * 3), Image.NEAREST).convert('RGB'))
        lines.append('%s: %d cells placed' % (sp['fn'], len(CELLS)))
    W = max(p.size[0] for p in parts)
    out = Image.new('RGB', (W, sum(p.size[1] + 6 for p in parts)), (255, 0, 255))
    y = 0
    for p in parts:
        out.paste(p, (0, y))
        y += p.size[1] + 6
    path = os.path.join(OUT, 'r8_glyphs_cells_proof.png')
    out.save(path)
    return path, lines


if __name__ == '__main__':
    new = write_all()
    print('wrote %d files to %s' % (len(new), PROD))
    print(preview(new))
    if '--proof' in sys.argv:
        p, lines = proof(new)
        for l in lines:
            print(l)
        print(p)
    print('DONE')
