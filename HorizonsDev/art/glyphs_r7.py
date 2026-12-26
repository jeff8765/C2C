# -*- coding: utf-8 -*-
"""Round 7 "Tapestry": the 17 font glyphs of the new map resources (batch TR, font cells 233-249).

    python glyphs_r7.py            draw all 17 glyphs, both sizes, into art/prod/glyph/, and proof sheets (a) + (b)
                                   into art/out/r7_glyphs/
    python glyphs_r7.py --patch    also build the two patched font textures in a scratch folder with
                                   content/r7/bonus_probe/font_patch.py and write proof sheet (c)

Every glyph is drawn by code at 8x the cell size (light from the upper left, like the live symbols), reduced with
premultiplied alpha, and then corrected by hand per size (FIX below).  Each size is drawn for itself: the drawing
functions get the canvas and look at `c.small` to leave out details that turn to mud at 16 px.
Coordinates are always in a 20 x 20 unit space (y down); the 16 px canvas maps the same space onto 16 px.
Writes nothing outside art/prod/glyph/ and art/out/r7_glyphs/ (the scratch folder of --patch is deleted again).
"""
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
PROD = os.path.join(HERE, 'prod', 'glyph')
OUT = os.path.join(HERE, 'out', 'r7_glyphs')
FONTS = os.path.join(MOD, 'Assets', 'res', 'Fonts')
FONT_PATCH = os.path.join(HZ, 'content', 'r7', 'bonus_probe', 'font_patch.py')

F = 8                              # supersampling factor
LIGHT = (-0.55, -0.835)            # direction TO the light (upper left)
CLEAR = (255, 255, 255, 0)         # fully transparent pixel, as in the empty cells of both font textures


def clamp(v, a=0, b=255):
    return a if v < a else b if v > b else v


def mix(c0, c1, t):
    return tuple(int(round(c0[i] + (c1[i] - c0[i]) * t)) for i in range(len(c0)))


def catmull(pts, closed=False, steps=10):
    """smooth curve through pts (Catmull-Rom)"""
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
    def __init__(self, size):
        self.size = size
        self.small = size < 20
        self.N = size * F
        self.k = self.N / 20.0          # hi-res pixels per unit
        self.px = 20.0 / size           # units per final pixel
        self.im = Image.new('RGBA', (self.N, self.N), (0, 0, 0, 0))
        self.rot = None                 # (cx, cy, angle) applied to every point

    # ---- geometry -> masks ------------------------------------------------------------------------------------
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

    def poly(self, pts):
        m = self.blank()
        ImageDraw.Draw(m).polygon([self.P(x, y) for x, y in pts], fill=255)
        return m

    def blob(self, pts, steps=10):
        return self.poly(catmull(pts, True, steps))

    def ell_pts(self, cx, cy, rx, ry, ang=0.0, n=72):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        out = []
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
        return out

    def ell(self, cx, cy, rx, ry, ang=0.0):
        return self.poly(self.ell_pts(cx, cy, rx, ry, ang))

    def rrect(self, cx, cy, w, h, r, ang=0.0):
        pts = []
        for (qx, qy, a0) in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                             (-w / 2 + r, -h / 2 + r, 180)):
            for i in range(10):
                t = math.radians(a0 + 9 * i)
                pts.append((qx + r * math.cos(t), qy + r * math.sin(t)))
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        return self.poly([(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts])

    def stroke(self, pts, w0, w1=None, smooth=True, steps=12):
        """tapered round-capped stroke along pts; widths in units"""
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

    # ---- mask algebra -----------------------------------------------------------------------------------------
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
        """shrink the mask by w final pixels"""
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

    # ---- painting ---------------------------------------------------------------------------------------------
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

    # ---- result -----------------------------------------------------------------------------------------------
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
# the 17 symbols
# =====================================================================================================================

def g_ginseng(c):
    s = c.small
    # leaves: three leaflets on a short stem
    green_hi, green, green_lo = (175, 240, 110), (85, 180, 55), (35, 105, 30)
    c.line([(10, 8.5), (10, 4.4)], 1.1, (70, 140, 45))
    for (x, y, a) in ((5.4, 4.4, -28), (10.0, 2.2, 90), (14.6, 4.4, 28)):
        m = c.ell(x, y, 3.5 if not s else 3.6, 1.75 if not s else 2.0, a)
        c.grad(m, green_hi, green, green_lo)
        c.rim(m, (30, 90, 25), 0.7)
    c.dot(10, 4.7, 1.0 if not s else 0.9, (235, 50, 45))
    # root: body, two legs, two arms
    root = c.ell(10, 11.2, 3.2, 3.6)
    root = c.OR(root, c.stroke([(8.8, 12.8), (7.4, 15.8), (5.6, 19.0)], 3.0, 1.1))
    root = c.OR(root, c.stroke([(11.2, 12.8), (12.6, 15.8), (14.6, 19.0)], 3.0, 1.1))
    root = c.OR(root, c.stroke([(7.8, 10.4), (5.8, 11.8), (3.8, 13.8)], 1.8, 0.7))
    root = c.OR(root, c.stroke([(12.2, 10.2), (14.2, 11.4), (16.4, 12.8)], 1.8, 0.7))
    c.grad(root, (255, 248, 220), (238, 206, 150), (170, 122, 68), spread=0.8)
    if not s:
        for y in (9.6, 11.4, 13.2):
            c.line([(8.2, y), (11.8, y + 0.2)], 0.7, (175, 130, 72), 190)
    c.rim(root, (125, 82, 40), 1.0)


def g_sandalwood(c):
    s = c.small
    # smoke first (behind the log): an S-wisp, light core, darker edge
    wisp = [(10.4, 10.0), (12.8, 7.2), (10.6, 4.6), (13.2, 2.2), (16.0, 0.8)]
    m = c.stroke(wisp, 2.8 if not s else 3.2, 1.2)
    c.flat(m, (140, 140, 170), 235)
    c.flat(c.erode(m, 0.7), (245, 245, 255), 240)
    # log: axis from A (face, front left) to B (back right)
    A, B, r = (4.6, 15.4), (17.0, 12.2), 3.6
    ax, ay = B[0] - A[0], B[1] - A[1]
    L = math.hypot(ax, ay)
    nx, ny = -ay / L * r, ax / L * r
    ang = math.degrees(math.atan2(ay, ax))
    body = c.poly([(A[0] + nx, A[1] + ny), (B[0] + nx, B[1] + ny), (B[0] - nx, B[1] - ny), (A[0] - nx, A[1] - ny)])
    body = c.OR(body, c.ell(B[0], B[1], 1.4, r, ang))
    c.grad(body, (255, 222, 140), (222, 165, 75), (130, 85, 30), mode='lin', light=(-0.2, -0.98))
    if not s:
        for t, off in ((0.35, -1.4), (0.6, 0.9), (0.8, -0.4)):
            px, py = A[0] + ax * t, A[1] + ay * t
            c.line([(px - 1.6, py + off - 0.35), (px + 1.6, py + off + 0.0)], 0.6, (140, 92, 38), 200)
    c.rim(body, (95, 58, 20), 1.0)
    face = c.ell(A[0], A[1], 1.7, r, ang)
    c.grad(face, (255, 235, 170), (240, 200, 120), (190, 140, 60), mode='rad')
    if not s:
        c.flat(c.SUB(c.ell(A[0], A[1], 1.0, 1.9, ang), c.ell(A[0], A[1], 0.55, 1.15, ang)), (190, 135, 55), 220)
    else:
        c.dot(A[0], A[1], 0.7, (185, 130, 50))
    c.rim(face, (130, 85, 30), 0.9)


def g_cinchona(c):
    s = c.small
    # glossy leaf behind, right
    leaf = c.ell(14.4, 11.2, 5.6, 3.0, -58)
    c.grad(leaf, (150, 240, 120), (50, 170, 70), (20, 90, 35))
    c.line([(11.6, 15.8), (17.2, 6.6)], 0.8, (25, 100, 40), 220)
    c.flat(c.ell(13.0, 9.6, 1.4, 0.7, -58), (240, 255, 230), 210)
    c.rim(leaf, (20, 80, 30), 0.8)
    # rolled bark quill, diagonal, with the curl seen end-on at the top
    A, B = (4.0, 16.2), (8.6, 5.6)
    ang = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    w = 5.8 if not s else 6.2
    quill = c.stroke([A, B], w, smooth=False)
    c.grad(quill, (235, 150, 100), (185, 85, 48), (105, 40, 18), light=(-0.9, -0.43))
    # the edge of the rolled sheet along the tube
    c.line([(A[0] + 1.6, A[1] + 0.4), (B[0] + 1.8, B[1] + 0.9)], 0.7, (250, 185, 140), 200, smooth=False)
    if not s:
        for (x0, y0, x1, y1) in ((3.6, 15.0, 5.2, 11.8), (5.0, 12.0, 6.2, 9.4)):
            c.line([(x0, y0), (x1, y1)], 0.6, (120, 50, 25), 200, smooth=False)
    c.rim(quill, (85, 30, 12), 1.0)
    end = c.ell(B[0], B[1], 1.6, w / 2.0, ang)
    c.grad(end, (245, 185, 140), (215, 130, 85), (160, 80, 45), mode='rad')
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    sp = []
    for i in range(0, 22):
        t = i * 0.45
        f = 1.0 - t / 11.0
        lx, ly = 1.15 * math.cos(t) * f, (w / 2.0 - 0.7) * math.sin(t) * f
        sp.append((B[0] + lx * ca - ly * sa, B[1] + lx * sa + ly * ca))
    c.line(sp, 0.75 if not s else 0.9, (100, 38, 15), 235, smooth=False)
    c.rim(end, (85, 30, 12), 0.8)


def g_camphor(c):
    s = c.small
    # laurel leaf behind, from lower left to upper right
    pts = [(5.0, 18.6), (7.6, 12.0), (12.0, 6.0), (19.4, 0.8), (17.4, 8.0), (12.6, 14.4)]
    leaf = c.blob(pts)
    c.grad(leaf, (165, 235, 115), (75, 165, 60), (25, 85, 30))
    c.line([(5.4, 18.0), (12.2, 9.8), (18.8, 1.4)], 0.7, (30, 95, 35), 220)
    c.rim(leaf, (25, 75, 28), 0.8)
    # white crystal block (isometric cube) in front, lower left
    cx, cy, a = 6.6, 13.0, 4.6      # front-top corner (cx, cy - 2.4), half width a
    ft, rt, bt, lt = (cx, cy - 2.4), (cx + a, cy - 4.8), (cx, cy - 7.2), (cx - a, cy - 4.8)
    rb, fb, lb = (cx + a, cy + 2.4), (cx, cy + 4.8), (cx - a, cy + 2.4)
    cube = c.poly([bt, rt, rb, fb, lb, lt])
    c.grad(c.poly([ft, rt, bt, lt]), (255, 255, 255), (248, 251, 255), (226, 234, 245))
    c.grad(c.poly([lt, ft, fb, lb]), (240, 245, 252), (220, 228, 240), (196, 206, 224))
    c.grad(c.poly([ft, rt, rb, fb]), (205, 216, 234), (178, 192, 214), (148, 162, 190))
    c.line([ft, fb], 0.6, (150, 165, 195), 200, smooth=False)
    if not s:
        c.line([(cx - a + 1.0, cy - 2.0), (cx - 1.0, cy - 0.6)], 0.6, (255, 255, 255), 220, smooth=False)
    c.rim(cube, (80, 96, 128), 1.0)


def g_cork_oak(c):
    s = c.small
    # curved slab of stripped bark, standing behind on the left: a half pipe seen from its open side, rough
    # grey-brown outer skin as the left edge, the tan-orange cork of the inside filling the hollow
    slab = c.blob([(2.6, 1.0), (6.8, 1.2), (8.8, 4.0), (9.4, 10.0), (8.2, 16.6), (4.6, 18.8), (0.8, 16.6),
                   (0.6, 9.0), (1.0, 3.4)], steps=8)
    c.grad(slab, (250, 170, 110), (220, 120, 65), (150, 70, 30))
    skin = c.SUB(slab, c.blob([(4.4, 1.6), (7.4, 1.6), (9.0, 4.6), (9.6, 10.0), (8.6, 16.2), (5.6, 18.0),
                               (3.6, 16.4), (3.0, 9.4), (3.4, 4.0)], steps=8))
    c.grad(skin, (145, 128, 110), (98, 84, 70), (55, 46, 38))
    if not s:
        for y in (4.6, 8.2, 12.0, 15.4):
            c.line([(0.9, y), (2.6, y + 0.9)], 0.6, (45, 36, 30), 230, smooth=False)
    c.rim(slab, (70, 38, 18), 0.9)
    # cork stopper in front, right: short, slightly tapered, speckled, top face visible
    X, yt, yb, rt, rb = 13.4, 7.4, 17.4, 5.0, 4.2
    body = c.poly([(X - rt, yt), (X + rt, yt), (X + rb, yb), (X - rb, yb)])
    body = c.OR(body, c.ell(X, yb, rb, 1.5))
    c.grad(body, (240, 200, 140), (205, 150, 88), (125, 80, 35), light=(-0.98, -0.2))
    rnd = random.Random(5 + c.size)
    for i in range(12 if not s else 6):
        y = rnd.uniform(yt + 2.0, yb + 0.6)
        half = rt + (rb - rt) * (y - yt) / (yb - yt) - 1.0
        c.dot(X + rnd.uniform(-half, half), y, 0.5 if not s else 0.55, (120, 75, 32), 235)
    c.rim(body, (95, 58, 22), 1.0)
    top = c.ell(X, yt, rt, 1.9)
    c.grad(top, (255, 228, 180), (232, 190, 132), (185, 140, 85), mode='rad')
    for (x, y) in (((11.4, 7.0), (14.6, 6.6), (15.4, 8.0), (12.6, 8.2)) if not s else ((11.8, 7.2), (14.8, 7.6))):
        c.dot(x, y, 0.45 if not s else 0.5, (140, 95, 48), 230)
    c.rim(top, (105, 66, 28), 0.9)


def g_yerba_mate(c):
    s = c.small
    # silver straw (bombilla) first, the part inside the gourd is hidden by the gourd
    straw = [(9.4, 9.0), (15.6, 2.4), (17.6, 1.6)]
    m = c.stroke(straw, 1.6 if not s else 1.9, smooth=False)
    c.flat(m, (95, 100, 110))
    c.flat(c.erode(m, 0.35), (228, 232, 240))
    # gourd: round body with a short neck
    body = c.OR(c.ell(9.0, 12.6, 6.6, 6.3), c.ell(9.0, 7.6, 4.4, 2.6))
    c.grad(body, (230, 170, 95), (170, 100, 45), (90, 45, 15), mode='rad', focus=(6.5, 10.0))
    c.rim(body, (70, 35, 12), 1.0)
    # silver collar and the green yerba in the mouth
    collar = c.SUB(c.ell(9.0, 6.8, 4.3, 1.9), c.ell(9.0, 6.6, 3.2, 1.2))
    c.flat(collar, (215, 220, 230))
    c.rim(collar, (110, 115, 125), 0.6)
    herb = c.ell(9.0, 6.6, 3.2, 1.2)
    c.grad(herb, (170, 220, 90), (100, 160, 45), (55, 100, 25))
    # straw again above the herb (it stands in the herb)
    m2 = c.AND(m, c.SUB(c.blank().point(lambda v: 255), c.ell(9.0, 9.5, 6.6, 3.2)))
    c.flat(m2, (95, 100, 110))
    c.flat(c.AND(c.erode(m, 0.35), m2), (232, 236, 244))
    if not s:
        c.line([(3.6, 13.0), (14.4, 13.0)], 0.6, (120, 65, 25), 160)


def g_betel(c):
    s = c.small
    # heart-shaped leaf, point at the bottom left
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x, y))
    sx, sy, ang = 0.46, 0.60, math.radians(28)
    ca, sa = math.cos(ang), math.sin(ang)
    X0, Y0 = 9.4, 7.6
    T = lambda x, y: (X0 + sx * x * ca - sy * y * sa, Y0 + sx * x * sa + sy * y * ca)
    leaf = c.poly([T(x, y) for x, y in pts])
    c.grad(leaf, (175, 245, 120), (80, 180, 55), (30, 100, 30))
    # midrib and curved side veins
    tip, notch = T(0, 17), T(0, -5)
    c.line([notch, tip], 0.7, (35, 105, 30), 230)
    if not s:
        for f in (0.25, 0.5):
            mx, my = T(0, -5 + 22 * f)
            c.line([(mx, my), T(-6.5, -5 + 22 * f - 4.0), T(-10, -5 + 22 * f - 4.6)], 0.5, (45, 120, 38), 170)
            c.line([(mx, my), T(6.5, -5 + 22 * f - 4.0), T(10, -5 + 22 * f - 4.6)], 0.5, (45, 120, 38), 170)
    c.rim(leaf, (28, 85, 25), 0.9)
    # areca nut, front right, with a strip of leaf wrapped round it
    nut = c.ell(14.6, 14.6, 3.9, 3.7)
    c.grad(nut, (240, 145, 100), (180, 70, 40), (95, 30, 12), mode='rad')
    if not s:
        c.line([(13.6, 12.0), (16.4, 13.6), (17.0, 16.6)], 0.6, (120, 40, 18), 180)
    c.rim(nut, (75, 22, 8), 1.0)
    # the edge of the leaf folded over the nut's left side
    band = c.AND(c.grow(nut, 0.3), c.poly([(9.0, 10.0), (12.4, 10.0), (13.2, 19.6), (9.0, 19.6)]))
    c.grad(band, (170, 240, 115), (85, 185, 60), (35, 105, 30), light=(-0.98, -0.2))
    c.rim(band, (28, 85, 25), 0.7)


def g_lapis_lazuli(c):
    s = c.small
    # polished tablet: rounded rectangle, tilted, deep ultramarine, gold flecks, a white calcite streak
    m = c.rrect(10, 10.5, 16.0, 11.0, 3.2, -18)
    c.grad(m, (95, 135, 240), (35, 62, 185), (12, 22, 95))
    if not s:
        c.line([(4.8, 13.6), (8.0, 12.0), (11.0, 13.2)], 0.7, (170, 185, 230), 170)
    rnd = random.Random(3)
    fl = [(7.0, 9.4), (11.6, 8.0), (13.8, 11.6), (9.4, 14.2), (15.2, 7.6), (5.6, 12.6), (11.0, 11.0)]
    for (x, y) in (fl if not s else fl[:5]):
        c.dot(x, y, 0.55 if not s else 0.6, (255, 215, 60))
    c.flat(c.ell(6.8, 7.2, 2.0, 0.9, -18), (215, 230, 255), 170)
    c.rim(m, (10, 18, 70), 1.0)


def g_opals(c):
    s = c.small
    # horizontal oval cabochon: dark body with vivid flashes, pale rim
    m = c.ell(10, 10.5, 9.0, 6.6)
    c.grad(m, (70, 80, 140), (30, 34, 75), (12, 12, 35), mode='rad')
    rnd = random.Random(11)
    cols = [(60, 230, 120), (70, 150, 255), (245, 60, 60), (255, 190, 50), (60, 230, 230), (190, 90, 255)]
    layer = Image.new('RGBA', (c.N, c.N), (0, 0, 0, 0))
    patches = [((5.0, 8.6), 0), ((10.0, 7.2), 1), ((14.6, 9.0), 2), ((7.2, 13.0), 3), ((12.4, 13.0), 0),
               ((16.2, 12.6), 1), ((3.6, 11.6), 2), ((10.0, 10.4), 4)]
    if s:
        patches = [((5.0, 8.8), 0), ((10.4, 7.6), 1), ((15.0, 9.8), 2), ((7.4, 13.2), 2), ((12.8, 12.8), 0),
                   ((10.0, 10.4), 1)]
    d = ImageDraw.Draw(layer)
    for (x, y), ci in patches:
        pts = []
        rr = rnd.uniform(1.6, 2.4) if not s else 2.3
        for i in range(7):
            t = 2 * math.pi * i / 7 + rnd.uniform(-0.3, 0.3)
            r2 = rr * rnd.uniform(0.6, 1.1)
            pts.append(c.P(x + r2 * math.cos(t) * 1.25, y + r2 * math.sin(t)))
        d.polygon(pts, fill=cols[ci] + (235,))
    la = ImageChops.multiply(layer.getchannel('A'), c.erode(m, 0.8))
    layer.putalpha(la)
    c.im.alpha_composite(layer)
    c.flat(c.ell(6.2, 7.0, 2.6, 1.2, -15), (255, 255, 255), 200)
    c.rim(m, (175, 185, 220), 0.9)


def g_nitre(c):
    s = c.small
    # small black powder keg behind, right
    kx, ky, kw, kh = 14.6, 12.0, 4.4, 7.4
    keg = c.blob([(kx - kw + 0.6, ky - kh / 2), (kx, ky - kh / 2 - 0.4), (kx + kw - 0.6, ky - kh / 2), (kx + kw, ky),
                  (kx + kw - 0.6, ky + kh / 2), (kx, ky + kh / 2 + 0.4), (kx - kw + 0.6, ky + kh / 2), (kx - kw, ky)])
    c.grad(keg, (130, 120, 115), (60, 55, 55), (22, 20, 20), light=(-0.98, -0.2))
    for y in ((ky - 2.4, ky + 2.4) if not s else (ky - 2.2, ky + 2.2)):
        c.flat(c.AND(keg, c.poly([(0, y - 0.55), (20, y - 0.55), (20, y + 0.55), (0, y + 0.55)])), (190, 190, 195))
    c.rim(keg, (15, 12, 12), 0.9)
    # fuse
    c.line([(kx + 0.4, ky - kh / 2), (kx + 1.6, ky - kh / 2 - 2.0), (kx + 3.2, ky - kh / 2 - 2.4)], 0.8,
           (200, 170, 110))
    # heap of white crystals, front left
    heap = c.blob([(0.8, 18.6), (2.4, 13.0), (5.6, 8.6), (8.2, 8.0), (11.0, 12.2), (13.6, 18.6)], steps=6)
    c.grad(heap, (255, 255, 255), (232, 236, 242), (170, 178, 192), light=(-0.7, -0.7))
    rnd = random.Random(5)
    shards = [(3.4, 15.6, -60), (6.6, 12.4, -100), (9.6, 14.6, -40), (5.0, 10.8, -130), (8.4, 10.0, -70),
              (11.4, 16.6, -30), (2.2, 17.4, -150)]
    for (x, y, a) in (shards if not s else shards[:4]):
        t = math.radians(a)
        L = 2.4 if not s else 2.8
        tipx, tipy = x + L * math.cos(t), y + L * math.sin(t)
        nx, ny = -math.sin(t) * 0.8, math.cos(t) * 0.8
        p = [(x + nx, y + ny), (tipx, tipy), (x - nx, y - ny)]
        c.flat(c.poly(p), (255, 255, 255))
        c.flat(c.poly([(x - nx, y - ny), (tipx, tipy), (x, y)]), (190, 200, 216))
    c.rim(heap, (110, 120, 140), 0.9)


def g_guano(c):
    s = c.small
    # rock
    rock = c.blob([(1.0, 18.8), (1.6, 13.4), (4.4, 10.4), (8.6, 9.2), (13.0, 9.8), (16.8, 11.8), (18.8, 15.6),
                   (18.6, 18.8)], steps=8)
    c.grad(rock, (175, 160, 140), (120, 104, 88), (60, 50, 42))
    # white cap with drips
    cap = c.poly([(0, 0), (20, 0), (20, 13.2), (17.6, 13.8), (16.8, 15.6), (15.6, 13.4), (12.0, 12.6), (10.8, 15.0),
                  (9.6, 12.4), (6.2, 13.0), (5.0, 15.4), (4.0, 13.0), (0, 14.4)])
    capm = c.AND(rock, cap)
    c.grad(capm, (255, 255, 252), (238, 236, 228), (190, 186, 175))
    c.rim(rock, (50, 40, 32), 1.0)
    # seabird (guanay cormorant): dark back, white front, standing on the rock top
    body = c.ell(11.4, 5.6, 2.4, 4.2, 12)
    c.grad(body, (110, 115, 135), (55, 60, 78), (25, 28, 40))
    belly = c.AND(body, c.ell(9.9, 6.0, 1.8, 3.6, 12))
    c.flat(belly, (245, 245, 245))
    head = c.ell(10.2, 1.9 if not s else 2.2, 1.5, 1.4)
    c.grad(head, (110, 115, 135), (50, 55, 72), (25, 28, 40), mode='rad')
    c.line([(9.0, 2.1 if not s else 2.4), (6.4, 2.8 if not s else 3.0)], 0.9, (245, 165, 40), w1=0.6)
    if not s:
        c.dot(9.8, 1.6, 0.35, (230, 60, 40))
    c.rim(c.OR(body, head), (20, 22, 32), 0.7)
    # feet
    c.line([(10.6, 9.4), (10.4, 10.4)], 0.7, (230, 140, 60))
    c.line([(12.0, 9.4), (12.2, 10.4)], 0.7, (230, 140, 60))


def g_malachite(c):
    s = c.small
    # botryoidal outline, polished face with concentric light / dark green bands round an off-centre eye
    def shape(scale, fx, fy):
        pts = []
        for i in range(90):
            t = 2 * math.pi * i / 90
            r = 1.0 + 0.07 * math.sin(5 * t + 0.6)
            pts.append((fx + (10.0 - fx) * scale + 8.8 * scale * r * math.cos(t),
                        fy + (10.6 - fy) * scale + 7.8 * scale * r * math.sin(t)))
        return c.poly(pts)

    fx, fy = 8.0, 9.0
    outer = shape(1.0, fx, fy)
    bands = [(1.0, (30, 120, 70)), (0.84, (110, 210, 145)), (0.70, (20, 95, 55)), (0.56, (90, 195, 130)),
             (0.42, (15, 80, 45)), (0.28, (130, 225, 160)), (0.14, (20, 95, 55))]
    if s:
        bands = [(1.0, (30, 120, 70)), (0.78, (110, 210, 145)), (0.56, (15, 85, 50)), (0.34, (110, 215, 150)),
                 (0.14, (15, 85, 50))]
    for sc, col in bands:
        c.flat(shape(sc, fx, fy), col)
    c.flat(c.ell(6.0, 5.6, 2.6, 1.1, -25), (240, 255, 245), 150)
    c.rim(outer, (8, 50, 28), 1.0)


def g_alabaster(c):
    s = c.small
    # vase profile: half widths by height
    prof = [(1.2, 3.6), (2.4, 3.5), (2.9, 2.3), (4.8, 2.1), (6.2, 3.4), (7.8, 5.2), (10.4, 6.0), (12.8, 5.4),
            (14.8, 3.9), (16.2, 2.4), (17.0, 2.5), (17.6, 3.6), (18.8, 3.6)]
    left = [(10 - w, y) for y, w in prof]
    right = [(10 + w, y) for y, w in reversed(prof)]
    vase = c.poly(left + right)
    # glow: a soft warm halo round the body
    glow = c.ell(10, 10.6, 8.6, 9.4).filter(ImageFilter.GaussianBlur(F * 1.4))
    c.flat(glow, (255, 230, 150), 120)
    # handles
    for sgn in (-1, 1):
        h = c.stroke([(10 + sgn * 2.2, 4.6), (10 + sgn * 5.0, 4.4), (10 + sgn * 5.4, 7.0)], 1.1)
        c.flat(h, (215, 205, 185))
        c.rim(h, (130, 115, 95), 0.5)
    c.grad(vase, (255, 253, 245), (240, 232, 214), (180, 165, 140), mode='rad', focus=(8.2, 9.0))
    # inner light: warm translucent core
    c.flat(c.ell(10.2, 10.6, 2.6, 3.4).filter(ImageFilter.GaussianBlur(F * 1.0)), (255, 248, 215), 200)
    if not s:
        c.line([(6.8, 8.4), (13.2, 8.4)], 0.6, (190, 175, 150), 170)
    c.rim(vase, (125, 108, 85), 1.0)


def g_mica(c):
    s = c.small
    # a stack of thin sheets seen from above at an angle, each one shifted and turned a little more than the one
    # below, so that the pile fans out upward: silver-grey faces (smoky amber on alternate sheets), a bright glint
    # on each, dark bronze edges showing between the layers
    sheet = [(-9.0, 0.0), (0.4, -3.4), (9.4, 0.0), (0.0, 3.4)]
    layers = [(15.2, 4, (175, 155, 125)), (11.8, -2, (185, 188, 198)), (8.4, -8, (185, 160, 125)),
              (5.0, -14, (205, 208, 218))]
    if s:
        layers = [(14.8, 4, (175, 155, 125)), (10.4, -5, (185, 188, 198)), (6.0, -14, (205, 208, 218))]
    for i, (cy, ang, base) in enumerate(layers):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        cx = 9.6 + (i - 1.5) * 0.6
        G = lambda x, y: (cx + x * ca - y * sa, cy + x * sa + y * ca)
        face = c.poly([G(x, y) for x, y in sheet])
        edge = c.poly([G(x, y + 1.3) for x, y in sheet])
        c.flat(edge, (95, 70, 40))
        c.grad(face, (252, 252, 255), base, mix(base, (40, 35, 30), 0.55))
        c.flat(c.AND(face, c.stroke([G(-3.2, 1.2), G(2.6, -1.6)], 0.9 if not s else 1.2, smooth=False)),
               (255, 255, 255), 220)
        c.rim(c.OR(face, edge), (80, 58, 30), 0.8, 230)


def g_oysters(c):
    s = c.small
    # upper valve (lid), hinged at the upper left and raised: a rough brown-grey shell behind, upper right
    lid = c.blob([(2.4, 3.6), (7.0, 0.8), (13.4, 0.8), (18.6, 2.6), (19.0, 6.0), (14.6, 7.0), (7.0, 6.0)])
    c.grad(lid, (160, 145, 120), (110, 96, 78), (55, 46, 36))
    for (x0, y0, x1, y1) in (((5.4, 3.2, 16.4, 2.8), (6.4, 5.0, 17.2, 5.0)) if not s else ((5.8, 3.6, 16.6, 3.6),)):
        c.line([(x0, y0), (x1, y1)], 0.6, (70, 60, 48), 210, smooth=False)
    c.rim(lid, (45, 38, 30), 0.9)
    # lower valve: an irregular teardrop, narrow at the hinge (upper left), wide and wavy at the lower right;
    # rough outer rim, white-lavender nacre inside, grey-white body with a darker frilled edge
    bowl = c.blob([(1.0, 5.4), (5.4, 5.0), (11.0, 6.6), (16.6, 9.0), (19.2, 13.0), (17.6, 17.4), (14.4, 19.2),
                   (10.4, 18.0), (6.2, 15.4), (2.6, 11.6)])
    c.grad(bowl, (175, 160, 138), (122, 108, 90), (62, 52, 42))
    inner = c.erode(bowl, 1.4 if not s else 1.3)
    c.grad(inner, (255, 252, 255), (228, 220, 238), (175, 162, 195), mode='rad')
    meat = c.blob([(6.6, 9.4), (11.0, 9.6), (15.8, 11.8), (16.6, 15.0), (13.6, 16.6), (9.6, 14.6)])
    c.flat(c.grow(meat, 0.6), (120, 112, 104))
    c.grad(meat, (245, 242, 235), (212, 206, 196), (160, 152, 142), mode='rad')
    c.rim(bowl, (48, 40, 32), 1.0)


def g_red_coral(c):
    s = c.small
    hi, base, lo = (255, 170, 150), (240, 70, 60), (165, 25, 35)
    br = [([(10.0, 18.8), (10.2, 15.0), (10.0, 12.6)], 2.4, 1.9),
          ([(10.0, 13.2), (7.4, 10.6), (5.4, 7.0), (4.6, 3.0)], 1.9, 1.2),
          ([(10.0, 13.2), (12.8, 10.4), (14.8, 7.0), (15.6, 3.0)], 1.9, 1.2),
          ([(10.0, 12.6), (10.6, 8.0), (9.6, 2.0)], 1.7, 1.1)]
    if not s:
        br += [([(6.4, 8.6), (3.6, 8.0), (1.8, 6.0)], 1.2, 0.9),
               ([(14.0, 8.4), (16.8, 8.0), (18.2, 6.2)], 1.2, 0.9),
               ([(10.4, 7.0), (12.6, 4.6)], 1.1, 0.9),
               ([(5.2, 6.2), (7.0, 3.6)], 1.0, 0.9),
               ([(12.0, 11.6), (15.4, 13.4), (17.6, 12.2)], 1.2, 0.9),
               ([(8.6, 12.0), (5.0, 13.6), (2.8, 12.4)], 1.2, 0.9)]
    else:
        br += [([(14.2, 8.0), (17.4, 7.2)], 1.6, 1.4), ([(6.2, 8.4), (2.8, 7.6)], 1.6, 1.4)]
    m = c.blank()
    for pts, w0, w1 in br:
        k = 1.3 if s else 1.2
        m = c.OR(m, c.stroke(pts, w0 * k, w1 * k))
    c.grad(m, hi, base, lo, spread=0.6)
    c.rim(m, (120, 15, 25), 0.8, 200)
    if not s:
        for (x, y) in ((4.6, 3.0), (15.6, 3.0), (9.6, 2.0), (1.8, 6.0), (18.2, 6.2)):
            c.dot(x - 0.2, y - 0.2, 0.45, (255, 175, 160), 220)


def g_sturgeon(c):
    s = c.small
    c.rotate(10, 10, -14)
    # tail (heterocercal: long upper lobe swept up, short lower lobe)
    tail = c.poly([(14.4, 9.0), (17.6, 6.6), (20.4, 3.8), (19.4, 8.6), (19.8, 14.2), (17.4, 12.4), (14.4, 11.8)])
    c.grad(tail, (215, 228, 242), (150, 170, 192), (95, 112, 135))
    c.rim(tail, (28, 36, 52), 1.0, 255)
    # body: long spindle with a pointed, slightly up-turned snout
    top = [(-0.2, 9.4), (1.8, 8.6), (4.4, 7.2), (7.4, 6.6), (10.6, 7.0), (13.4, 8.2), (15.8, 9.2)]
    bot = [(15.8, 11.8), (13.4, 12.8), (10.6, 13.8), (7.4, 14.2), (4.4, 13.4), (2.0, 11.6), (0.0, 9.8)]
    body = c.poly(catmull(top, False, 6) + catmull(bot, False, 6))
    c.grad(body, (230, 240, 250), (170, 188, 208), (115, 132, 155), light=(0.0, -1.0))
    belly = c.AND(body, c.poly([(0, 11.2), (20, 11.0), (20, 20), (0, 20)]))
    c.grad(belly, (255, 255, 255), (244, 246, 248), (212, 218, 226), light=(0.0, -1.0))
    # dorsal and pectoral fins
    fins = c.OR(c.poly([(11.4, 7.6), (13.4, 5.2), (14.2, 8.4)]), c.poly([(4.4, 13.0), (7.6, 15.6), (7.2, 13.6)]))
    c.flat(fins, (125, 145, 170))
    c.rim(fins, (28, 36, 52), 0.7, 255)
    c.rim(body, (28, 36, 52), 1.0, 255)
    # scutes: pale bony studs along the back (and, at 20 px, along the flank)
    def yback(x, line):
        for i in range(len(line) - 1):
            if line[i][0] <= x <= line[i + 1][0]:
                f = (x - line[i][0]) / (line[i + 1][0] - line[i][0])
                return line[i][1] + (line[i + 1][1] - line[i][1]) * f
        return line[-1][1]
    xs = [3.4, 5.6, 7.8, 10.0, 12.2, 14.4] if not s else [3.6, 6.6, 9.6, 12.6]
    for x in xs:
        y = yback(x, top) + 0.6
        c.dot(x, y, 1.05 if not s else 1.1, (60, 75, 98))
        c.dot(x, y, 0.6 if not s else 0.65, (255, 255, 250))
    if not s:
        for x in (5.0, 7.6, 10.2, 12.8):
            c.dot(x, 10.8, 0.5, (95, 112, 138), 230)
    # eye and barbels
    c.dot(2.8, 9.8, 0.55, (15, 15, 15))
    if not s:
        c.line([(1.6, 10.6), (1.6, 12.4)], 0.5, (70, 85, 105), 230, smooth=False)
        c.line([(2.6, 11.0), (2.8, 12.8)], 0.5, (70, 85, 105), 230, smooth=False)
    c.rotate(0, 0, 0)


GLYPHS = [
    ('ginseng', 233, g_ginseng), ('sandalwood', 234, g_sandalwood), ('cinchona', 235, g_cinchona),
    ('camphor', 236, g_camphor), ('cork_oak', 237, g_cork_oak), ('yerba_mate', 238, g_yerba_mate),
    ('betel', 239, g_betel), ('lapis_lazuli', 240, g_lapis_lazuli), ('opals', 241, g_opals),
    ('nitre', 242, g_nitre), ('guano', 243, g_guano), ('malachite', 244, g_malachite),
    ('alabaster', 245, g_alabaster), ('mica', 246, g_mica), ('oysters', 247, g_oysters),
    ('red_coral', 248, g_red_coral), ('sturgeon', 249, g_sturgeon),
]

# hand corrections after the drawing: FIX[(name, size)] = {(x, y): (r, g, b, a) or None (= clear)}
FIX = {}


def draw(name, fn, size):
    c = Canvas(size)
    fn(c)
    im = c.result()
    px = im.load()
    for (x, y), v in FIX.get((name, size), {}).items():
        px[x, y] = CLEAR if v is None else v
    return im


# =====================================================================================================================
# proof sheets
# =====================================================================================================================
SPEC = {20: dict(fn='GameFont.tga', pitch=21, y0=72), 16: dict(fn='GameFont_75.tga', pitch=17, y0=56)}
LIVE = [10, 15, 19, 40, 59, 60, 56, 55, 72, 36, 22, 171, 192, 228, 38, 141, 187, 232, 109, 35]
DARK, DARK2, LIGHT_BG = (43, 31, 22), (8, 8, 10), (226, 208, 166)


def cell_box(size, idx):
    sp = SPEC[size]
    r, col = 17 + idx // 25, idx % 25
    x0, y0 = col * sp['pitch'], sp['y0'] + r * sp['pitch']
    return (x0, y0, x0 + size, y0 + size)


def live_cells(size, src=FONTS, idx=LIVE):
    im = Image.open(os.path.join(src, SPEC[size]['fn'])).convert('RGBA')
    return [im.crop(cell_box(size, i)) for i in idx]


def row_image(cells, size, bg, gap):
    w = len(cells) * (size + gap) + gap
    out = Image.new('RGBA', (w, size + 2 * gap), bg + (255,))
    for i, g in enumerate(cells):
        out.alpha_composite(g, (gap + i * (size + gap), gap))
    return out


def sheet_a(new):
    """real size: per background a block with live 20 / new 20 / live 16 / new 16"""
    blocks = []
    for bg in (DARK, DARK2, LIGHT_BG):
        rows = []
        for size in (20, 16):
            rows.append(row_image(live_cells(size), size, bg, 4))
            rows.append(row_image([new[(n, size)] for n, _, _ in GLYPHS], size, bg, 4))
        blocks += rows
    W = max(r.size[0] for r in blocks)
    H = sum(r.size[1] for r in blocks)
    out = Image.new('RGBA', (W, H), (128, 128, 128, 255))
    y = 0
    for r in blocks:
        out.paste(r, (0, y))
        y += r.size[1]
    return out.convert('RGB')


def magnify(im, z):
    return im.resize((im.size[0] * z, im.size[1] * z), Image.NEAREST)


def sheet_b(new, size, z=8, per_row=9):
    """magnified: live comparison row, then the new glyphs in rows of per_row, each on dark and on light"""
    out_rows = []
    lv = live_cells(size)[:per_row]
    names = [n for n, _, _ in GLYPHS]
    groups = [lv] + [[new[(n, size)] for n in names[i:i + per_row]] for i in range(0, len(names), per_row)]
    for g in groups:
        for bg in (DARK, LIGHT_BG):
            out_rows.append(magnify(row_image(g, size, bg, 2), z))
    W = max(r.size[0] for r in out_rows)
    out = Image.new('RGB', (W, sum(r.size[1] for r in out_rows) + 4 * len(out_rows)), (255, 0, 255))
    y = 0
    for r in out_rows:
        out.paste(r.convert('RGB'), (0, y))
        y += r.size[1] + 4
    return out


def write_all():
    os.makedirs(PROD, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    new = {}
    for name, idx, fn in GLYPHS:
        for size in (20, 16):
            im = draw(name, fn, size)
            new[(name, size)] = im
            path = os.path.join(PROD, 'hz_glyph_%s%s.png' % (name, '' if size == 20 else '_16'))
            im.save(path)
    sheet_a(new).save(os.path.join(OUT, 'a_real_size.png'))
    for size in (20, 16):
        sheet_b(new, size).save(os.path.join(OUT, 'b_x8_%d.png' % size))
    print('wrote %d glyph files to %s and sheets a, b to %s' % (len(new), PROD, OUT))
    return new


def patch_sheet(new):
    tmp = tempfile.mkdtemp(prefix='r7glyph_')
    try:
        args = [sys.executable, FONT_PATCH, tmp]
        for name, idx, _ in GLYPHS:
            args.append('%d=%s,%s' % (idx, os.path.join(PROD, 'hz_glyph_%s.png' % name),
                                      os.path.join(PROD, 'hz_glyph_%s_16.png' % name)))
        r = subprocess.run(args, capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode:
            print(r.stderr)
            raise SystemExit('font_patch.py failed')
        parts = []
        for size in (20, 16):
            sp = SPEC[size]
            orig = Image.open(os.path.join(FONTS, sp['fn'])).convert('RGBA')
            pat = Image.open(os.path.join(tmp, sp['fn'])).convert('RGBA')
            W, H = orig.size
            cells = [cell_box(size, i) for _, i, _ in GLYPHS]
            po, pp = orig.load(), pat.load()
            diff_out = diff_in = 0
            for y in range(H):
                for x in range(W):
                    if po[x, y] != pp[x, y]:
                        if any(a <= x < c and b <= y < d for (a, b, c, d) in cells):
                            diff_in += 1
                        else:
                            diff_out += 1
            # cells read back from the patched texture must equal the glyph files
            same = all(pat.crop(cell_box(size, i)).tobytes() == new[(n, size)].tobytes() for n, i, _ in GLYPHS)
            print('%s: %d pixels changed inside the 17 cells, %d outside; patched cells == glyph files: %s'
                  % (sp['fn'], diff_in, diff_out, same))
            top = sp['y0'] + 17 * sp['pitch']
            crop = pat.crop((0, top, 25 * sp['pitch'], H))
            for bg in (DARK, LIGHT_BG):
                b = Image.new('RGBA', crop.size, bg + (255,))
                b.alpha_composite(crop)
                parts.append(magnify(b, 3 if size == 20 else 4).convert('RGB'))
        W = max(p.size[0] for p in parts)
        out = Image.new('RGB', (W, sum(p.size[1] + 6 for p in parts)), (255, 0, 255))
        y = 0
        for p in parts:
            out.paste(p, (0, y))
            y += p.size[1] + 6
        out.save(os.path.join(OUT, 'c_patched_bonus_rows.png'))
        print('wrote', os.path.join(OUT, 'c_patched_bonus_rows.png'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    new = write_all()
    if '--patch' in sys.argv:
        patch_sheet(new)
