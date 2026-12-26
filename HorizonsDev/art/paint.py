"""Procedural painter core: supersampled canvas, bevel-lit shapes, gradients, frames.

Three output modes, chosen with the environment variable PAINT_MODE *before* this module is imported:

    icon    (default)  square canvas            -> 64 x 64 button
    event              square canvas            -> 256 x 256 event-popup picture
    splash             3:2 widescreen canvas    -> 720 x 480 wonder splash

Coordinates passed to every helper are normalised: the unit is the canvas HEIGHT, y runs 0..1
downward, and x = 0..1 is the central square. In the square modes that square is the whole
picture. In splash mode the picture extends beyond it on both sides: visible x runs from XMIN
(-0.25) to XMAX (1.25). A scene written for the square therefore renders unchanged as an icon and,
in splash mode, as the same subject centred in a wider landscape. Anything meant to span the whole
picture (ground, sea, horizon bands, long walls) must be drawn from XMIN to XMAX, not 0 to 1.
"""
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import cv2
import paint_light as L2
import paint_raster as R2

cv2.setNumThreads(1)          # many scenes render side by side, one process each

MODE = os.environ.get('PAINT_MODE', 'icon').lower()
if MODE == 'splash':
    U, W, H = 960, 1440, 960
    OUT_W, OUT_H = 720, 480
elif MODE == 'event':
    U, W, H = 640, 640, 640
    OUT_W, OUT_H = 256, 256
elif MODE == 'portrait':
    # leader picture, 352 x 452 (taller than wide): the visible x range is only XMIN (0.11) .. XMAX (0.89)
    U, W, H = 904, 704, 904
    OUT_W, OUT_H = 352, 452
elif MODE == 'flag':
    # civilization flag emblem, 128 x 128: paint WHITE on BLACK - brightness becomes the alpha channel when packed
    U, W, H = 512, 512, 512
    OUT_W, OUT_H = 128, 128
else:
    MODE = 'icon'
    U, W, H = 384, 384, 384
    OUT_W, OUT_H = 64, 64

X0 = (W - U) // 2            # pixel x of normalised x = 0
R = U                        # legacy alias: pixels per unit
OUT = OUT_W
WIDE = (W != H)
XMIN = -X0 / float(U)        # visible normalised x range
XMAX = (W - X0) / float(U)

_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
XN = (_xx - X0) / (U - 1)
YN = _yy / (U - 1)


def Z():
    """Empty mask."""
    return np.zeros((H, W), np.float32)


def full3(col):
    """H x W x 3 array filled with one colour (writable copy)."""
    return np.broadcast_to(C(col), (H, W, 3)).copy()


# ----------------------------------------------------------------- colour utils
def C(h):
    """'#rrggbb' or (r,g,b 0..255) or float tuple -> float rgb array."""
    if isinstance(h, str):
        h = h.lstrip('#')
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    a = np.array(h, np.float32)
    if a.max() > 1.0:
        a = a / 255.0
    return a


def mix(a, b, t):
    return C(a) * (1 - t) + C(b) * t


def lighten(c, t):
    return mix(c, (1.0, 1.0, 1.0), t)


def darken(c, t):
    return mix(c, (0.0, 0.0, 0.0), t)


def sat(c, k):
    c = C(c)
    g = c.mean()
    return np.clip(g + (c - g) * k, 0, 1)


# ----------------------------------------------------------------- mask helpers
_SOFT = 0.6 * U / 384.0      # default anti-alias blur, scaled with resolution


def _new():
    """(picture, drawing) for one mask: draw with Pillow's methods, then _arr(picture)."""
    d = R2.Draw()
    return d, d


def _arr(im, soft=0.6):
    if isinstance(im, R2.Draw):
        return R2.mask(im.ops, H, W, soft * U / 384.0, L2.gauss)
    a = np.asarray(im, np.float32) / 255.0
    if soft:
        a = L2.gauss(a, soft * U / 384.0)
    return a


def _px(x):
    return X0 + x * U


def _p(pts):
    return [(X0 + x * U, y * U) for x, y in pts]


def poly(pts, soft=0.6):
    im, d = _new()
    d.polygon(_p(pts), fill=255)
    return _arr(im, soft)


def ell(cx, cy, rx, ry=None, soft=0.6):
    ry = rx if ry is None else ry
    im, d = _new()
    d.ellipse([_px(cx - rx), (cy - ry) * U, _px(cx + rx), (cy + ry) * U], fill=255)
    return _arr(im, soft)


def rect(x0, y0, x1, y1, soft=0.6):
    im, d = _new()
    d.rectangle([_px(x0), y0 * U, _px(x1), y1 * U], fill=255)
    return _arr(im, soft)


def band(y0, y1, soft=0.6):
    """Horizontal band spanning the whole picture width."""
    return rect(XMIN - 0.1, y0, XMAX + 0.1, y1, soft)


def rrect(x0, y0, x1, y1, rad, soft=0.6):
    im, d = _new()
    d.rounded_rectangle([_px(x0), y0 * U, _px(x1), y1 * U], radius=rad * U, fill=255)
    return _arr(im, soft)


def line(pts, w, soft=0.6, round_caps=True):
    im, d = _new()
    d.line(_p(pts), fill=255, width=max(1.0, w * U), joint='curve', caps=round_caps)
    return _arr(im, soft)


def arc(cx, cy, rx, ry, a0, a1, w, soft=0.6):
    """Elliptical arc stroke; angles in degrees measured clockwise on screen from +x."""
    n = max(8, int(abs(a1 - a0) / 4))
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return line(pts, w, soft)


def ring(cx, cy, rx, ry, w, soft=0.6):
    return np.clip(ell(cx, cy, rx + w / 2, ry + w / 2, soft) - ell(cx, cy, rx - w / 2, ry - w / 2, soft), 0, 1)


def pie(cx, cy, r, a0, a1, soft=0.6):
    im, d = _new()
    d.pieslice([_px(cx - r), (cy - r) * U, _px(cx + r), (cy + r) * U], a0, a1, fill=255)
    return _arr(im, soft)


def regpoly(cx, cy, r, n, rot=0.0, soft=0.6):
    pts = [(cx + r * math.cos(rot + 2 * math.pi * i / n), cy + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
    return poly(pts, soft)


def star(cx, cy, r, n=5, inner=0.45, rot=-math.pi / 2, soft=0.6):
    pts = []
    for i in range(2 * n):
        rr = r if i % 2 == 0 else r * inner
        a = rot + math.pi * i / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly(pts, soft)


def union(*ms):
    out = ms[0]
    for m in ms[1:]:
        out = np.maximum(out, m)
    return out


def sub(a, b):
    return a * (1 - b)


def inter(a, b):
    return np.minimum(a, b)


def blur(m, s):
    return L2.gauss(np.asarray(m, np.float32), s * U)


def shift(m, dx, dy):
    return cv2.warpAffine(np.asarray(m, np.float32), np.float32([[1, 0, dx * U], [0, 1, dy * U]]), (W, H), flags=cv2.INTER_LINEAR)


def rot(m, deg, cx=0.5, cy=0.5):
    """Rotate a mask about (cx, cy). Positive deg = COUNTER-clockwise on screen, negative = clockwise."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    mat = np.array([[ca, sa], [-sa, ca]])
    c = np.array([cy * U, X0 + cx * U])
    off = c - mat @ c
    return np.clip(ndi.affine_transform(m, mat, offset=off, order=1, mode='constant', cval=0.0), 0, 1)


# ----------------------------------------------------------------- gradients / noise
def vgrad(top, bottom, y0=0.0, y1=1.0):
    t = np.clip((YN[:, :1] - y0) / max(1e-6, (y1 - y0)), 0, 1)[..., None]
    return np.array(np.broadcast_to(C(top) * (1 - t) + C(bottom) * t, (H, W, 3)), np.float32)


def hgrad(left, right, x0=0.0, x1=1.0):
    t = np.clip((XN[:1] - x0) / max(1e-6, (x1 - x0)), 0, 1)[..., None]
    return np.array(np.broadcast_to(C(left) * (1 - t) + C(right) * t, (H, W, 3)), np.float32)


def rgrad(cx, cy, r, inner, outer, power=1.0):
    d = np.sqrt((XN - cx) ** 2 + (YN - cy) ** 2) / r
    t = np.clip(d, 0, 1)[..., None] ** power
    return C(inner) * (1 - t) + C(outer) * t


def agrad(c0, c1, ang_deg):
    a = math.radians(ang_deg)
    t = (XN - 0.5) * math.cos(a) + (YN - 0.5) * math.sin(a)
    t = np.clip(t + 0.5, 0, 1)[..., None]
    return C(c0) * (1 - t) + C(c1) * t


def noise(rng, scale=8, octaves=3, persistence=0.5):
    """Smooth value noise in 0..1 over the whole canvas; `scale` = cells per unit height."""
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    s = scale
    for _ in range(octaves):
        g = rng.random((int(s * H / U) + 2, int(s * W / U) + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= persistence
        s *= 2
    out = out / tot
    if MODE != 'icon' and s < U / 5.0:               # fine octaves below those the scene asked for (they do not touch the scene's random numbers)
        r2 = np.random.default_rng(int(rng.bit_generator.state['state']['state']) & 0xffffffff)
        amp *= 0.85 / tot
        while s < U / 5.0:
            g = r2.random((int(s * H / U) + 2, int(s * W / U) + 2)).astype(np.float32)
            out += amp * (cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) - 0.5)
            amp *= persistence
            s *= 2
        out = np.clip(out, 0, 1)
    return out


def randx(rng):
    """Random normalised x anywhere in the visible picture."""
    return XMIN + (XMAX - XMIN) * rng.random()


# ----------------------------------------------------------------- canvas
FRAMES = {
    'gold': ('#f6d77a', '#b07a1c'),
    'silver': ('#e6ecf2', '#7c8794'),
    'bronze': ('#c89562', '#6e4424'),
    'steel': ('#9db0c4', '#3f4f61'),
    'cyan': ('#7fe6ff', '#0d7fa3'),
    'violet': ('#c9a6ff', '#6a3fc0'),
    'jade': ('#9be8b5', '#1f7a4a'),
    'crimson': ('#ff9a8a', '#9c2424'),
    'ice': ('#d8f6ff', '#4d9cc0'),
    'azure': ('#8fb6ff', '#2346a8'),
    'copper': ('#f0a878', '#8a4520'),
    'wood': ('#6a5646', '#2a211b'),
}


class Canvas:
    LIGHT = (-0.55, -0.70)

    def __init__(self, seed=0):
        self.img = np.zeros((H, W, 3), np.float32)
        self.rng = np.random.default_rng(seed)

    # -- compositing (compiled loops that only touch covered pixels: paint_light.py)
    def _own(self):
        """self.img as a picture that nobody else holds: a scene may have kept the old one to blend it back later"""
        a = self.img
        if sys.getrefcount(a) > 3 or a.base is not None or a.dtype != np.float32 or not a.flags.c_contiguous or not a.flags.writeable or a.shape != (H, W, 3):
            self.img = np.array(np.broadcast_to(a, (H, W, 3)), np.float32, order='C')
        return self.img

    @staticmethod
    def _col(col):
        if isinstance(col, np.ndarray) and col.ndim == 3:
            return np.ascontiguousarray(col if col.shape[:2] in ((H, W), (1, 1)) else np.broadcast_to(col, (H, W, 3)), np.float32)
        return C(col).reshape(1, 1, 3)

    @staticmethod
    def _mask(a):
        a = np.asarray(a, np.float32)
        return np.ascontiguousarray(a if a.shape == (H, W) else np.broadcast_to(a, (H, W)))

    def fill(self, col):
        self.img[...] = col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col)

    def over(self, col, a):
        L2.over(self._own(), self._col(col), self._mask(a))

    def add(self, col, a):
        """Screen-style additive light."""
        L2.add(self._own(), self._col(col), self._mask(a))

    def mul(self, a, strength=1.0):
        """Darken by mask a (0..1)."""
        L2.mul(self._own(), self._mask(a), float(strength))

    # -- lit shape
    def shape(self, m, col, bevel=0.035, depth=1.0, gloss=0.25, shadow=0.35, outline=0.55,
              sh_off=(0.012, 0.02), sh_blur=0.02, ambient=0.5, grad=0.18, ow=0.012):
        """Composite mask m with colour (rgb or HxWx3) as a solid piece: form and bevel under a warm key light with cool
        shade, a soft cast shadow and a dark contour in the colour of the piece (paint_light.py does the work, only inside the
        window that the piece covers)."""
        L2.shape(self._own(), self._mask(m), col if isinstance(col, np.ndarray) and col.ndim == 3 else C(col), U, MODE,
                 bevel, depth, gloss, shadow, outline, sh_off, sh_blur, ambient, grad, ow, self.LIGHT)

    def flat(self, m, col, a=1.0):
        self.over(col, m * a)

    def glow(self, m, col, size=0.04, strength=0.8):
        self.add(col, np.clip(blur(m, size) * strength, 0, 1))

    # -- finishing
    def vignette(self, strength=0.35, power=2.2):
        dx = (_xx - (W - 1) / 2.0) / (W / 2.0)
        dy = (_yy - (H - 1) / 2.0) / (H / 2.0)
        d = np.sqrt(dx * dx + dy * dy) / 1.414
        self.img = self.img * (1 - strength * np.clip(d, 0, 1)[..., None] ** power)

    def grain(self, amt=0.035, scale=90):
        n = noise(self.rng, scale, 2) - 0.5
        self.img = np.clip(self.img + n[..., None] * amt * 2, 0, 1)

    def frame(self, kind='bronze', w=0.05):
        """Bevelled metal frame around a square picture (icon / event modes only)."""
        if WIDE:
            return
        pal = FRAMES[kind]
        outer = rect(0, 0, 1, 1, 0)
        inner = rrect(w, w, 1 - w, 1 - w, 0.035, 0.6)
        fm = sub(outer, inner)
        seat = sub(rrect(w - 0.004, w - 0.004, 1 - w + 0.004, 1 - w + 0.004, 0.035, 0.6),
                   rrect(w + 0.014, w + 0.014, 1 - w - 0.014, 1 - w - 0.014, 0.03, 1.2))
        self.mul(seat, 0.55)
        g = agrad(pal[0], pal[1], 55)
        self.shape(fm, g, bevel=w * 0.5, depth=1.3, gloss=0.5, shadow=0, outline=0, grad=0)
        edge = sub(outer, rect(0.008, 0.008, 0.992, 0.992, 0))
        self.over((0.02, 0.02, 0.03), edge * 0.85)

    def badge(self, kind='gold'):
        """Small star gem at top-left (gold = World Wonder, silver = National Wonder). Icon mode only."""
        if MODE != 'icon':
            return
        cx, cy, r = 0.165, 0.165, 0.115
        disc = ell(cx, cy, r)
        self.mul(blur(shift(disc, 0.01, 0.014), 0.012), 0.45)
        self.shape(disc, '#1b2440' if kind == 'gold' else '#2a2f3a', bevel=0.02, gloss=0.3, shadow=0, outline=0.7)
        col = '#ffd45a' if kind == 'gold' else '#e8edf3'
        st = star(cx, cy + 0.004, r * 0.78)
        self.shape(st, col, bevel=0.012, gloss=0.6, shadow=0, outline=0.4, ow=0.006)

    def render(self, sharpen=True):
        a = (np.clip(self.img, 0, 1) * 255 + 0.5).astype(np.uint8)
        im = Image.fromarray(a, 'RGB').resize((OUT_W, OUT_H), Image.LANCZOS)
        if sharpen and MODE == 'icon':
            im = im.filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=0))
        return im.convert('RGBA')

    def render_big(self, size=256):
        a = (np.clip(self.img, 0, 1) * 255 + 0.5).astype(np.uint8)
        return Image.fromarray(a, 'RGB').resize((int(size * W / H), size), Image.LANCZOS)


def fin(cv, frame='bronze', badge=None, vig=0.3):
    """Standard finish for every scene. Call it last and return its result.

    icon   : vignette, grain, metal frame, optional star badge
    event  : vignette, grain, dark wooden picture frame (the frame argument is ignored)
    splash : soft vignette, fine grain, no frame, no badge
    """
    if MODE == 'splash':
        cv.img = L2.finish(cv.img, U, MODE)
        cv.vignette(0.34, 2.2)
        return cv
    if MODE == 'portrait':
        cv.img = L2.finish(cv.img, U, MODE)
        cv.vignette(0.28, 2.2)
        return cv
    if MODE == 'flag':
        return cv
    if MODE == 'event':
        cv.img = L2.finish(cv.img, U, MODE)
        cv.vignette(vig)
        cv.frame('wood', 0.06)
        return cv
    cv.img = L2.finish(cv.img, U, MODE)
    cv.vignette(vig)
    cv.frame(frame)
    if badge:
        cv.badge(badge)
    return cv
