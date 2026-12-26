# -*- coding: utf-8 -*-
"""Private helpers of round-8 modeller r8-gfx-improvements (tile-improvement models of batches WI and WT).
Not part of the kit (the kit's modules are not changed).

An improvement model differs from a landmark: it is built of many small man-made things (houses, beds, poles) that
share ONE swatch atlas texture, the way Firaxis' own improvement models share citybld_an.dds:

    A = Atlas(256)                      named texel rectangles ("swatches"), painted by small functions of (U, V)
    B = Builder()                       flat-shaded polygons per part, each mapped into a swatch
    house(B, A, ...), bed(...), post(...), tree(...)         man-made pieces (every ground-touching solid runs on
                                                              down to z = -20: nothing ends at z = 0, brief R7/R8)
    decal_mesh(...) + paint_decal(...)  ONE soft blended ground sheet (paths, yards, contact shadows), alpha 0 well
                                        before its ragged rim - no plot-sized plate (README rule "no slabs")

Review sheets (review()): the model alone, with EIGHT neighbours (3 x 3 copies), beside live models (hamlet west,
farm east) at game zoom, and on rough ground (drop 0 / 6). Staging (stage()): nifkit.verify + texkit.verify_dds on the
source, copy, verify the COPY, compare bytes.

Model folders: out/hz_impr_<name>/, staged as staging/<B>/Assets/art/Terrain/Horizons/hz_impr_<name>/ (the pack's
model root: integrate.py uninstall removes Assets/art/Terrain/Horizons as a whole).
Live reference models (extracted from the game's FPKs): out/hz_r8_live/<name>/.
"""
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART3D = os.path.dirname(HERE)
if ART3D not in sys.path:
    sys.path.insert(0, ART3D)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import preview  # noqa: E402
import texkit as tk  # noqa: E402

HZ = os.path.dirname(ART3D)
OUT = os.path.join(ART3D, 'out')
LIVE = os.path.join(OUT, 'hz_r8_live')
STAGING = os.path.join(HZ, 'staging')
PLOT = 180.0
BASE = -20.0            # every ground-touching solid runs on down to here (flat plots; brief R7: -20 flat, -34 hills)
ZB = -1.0               # the visible part of a wall starts here; below it only a dark strip (never seen)

LIVE_MODELS = {         # name -> (nif under out/hz_r8_live, art-define fScale, terrain)
    'hamlet': ('hamlet/hamlet.nif', 1.0, 'land'),
    'farm': ('farm/an_eu_farm01.nif', 1.0, 'land'),
    'crops': ('farm/crops_w.nif', 1.0, 'land'),
    'martian_farm': ('condenser/condenser.nif', 0.15, 'land'),
    'fishing_boats': ('waterworked/waterworked.nif', 1.0, 'water'),
    'nets': ('nets/nets.nif', 1.0, 'water'),
}


# ================================================================================================ colour helpers
def C(h):
    return tk.C(h)


def h1(x, seed=0):
    """Hash of integer-ish arrays to 0..1 (per board, per shingle ...)."""
    x = np.asarray(x, np.float64)
    return np.modf(np.abs(np.sin(x * 12.9898 + seed * 78.233 + 0.5) * 43758.5453))[0]


def box_mask(U, V, u0, u1, v0, v1):
    return ((U >= u0) & (U <= u1) & (V >= v0) & (V <= v1)).astype(np.float64)


def lay(col, colour, mask):
    """Paint `colour` over col where mask (0..1)."""
    m = np.asarray(mask, np.float64)[..., None]
    return col * (1 - m) + np.asarray(C(colour) if isinstance(colour, str) else colour, np.float64) * m


def fill(U, colour):
    return np.broadcast_to(C(colour), U.shape + (3,)).copy()


def mix_rgb(a, b, t):
    """Blend two colours (rgb triples or (...,3) arrays) by t (...) -> (..., 3)."""
    t = np.asarray(t, np.float64)[..., None]
    return np.asarray(a, np.float64) * (1 - t) + np.asarray(b, np.float64) * t


def noise_img(U, V, iw, ih, scale, seed, octaves=3):
    P = np.stack([U.ravel() * iw, V.ravel() * ih, np.zeros(U.size)], 1)
    return tk.fbm(P, scale, octaves, seed).reshape(U.shape)


# ================================================================================================ painters
# Swatch painters for Atlas.paint: each returns f(U, V, iw, ih) -> (h, w, 3|4); U left to right, V top to bottom.
def p_flat(base, amp=0.08, seed=0, scale=0.25):
    def f(U, V, iw, ih):
        return fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, scale, seed))[..., None]
    return f


def p_wall_long(base, n=7, seed=0, windows=((0.12, 0.30), (0.70, 0.88)), plinth=0.80, glass='#26303a'):
    def f(U, V, iw, ih):
        row = np.floor(V * n)
        fr = V * n - row
        col = fill(U, base) * (1 + 0.12 * (h1(row, seed) - 0.5))[..., None]
        col *= (1 - 0.22 * (fr > 0.80))[..., None]
        col *= (1 - 0.28 * (V < 0.07))[..., None]
        col = lay(col, '#4a3c2e', ((U < 0.035) | (U > 0.965)) * 0.8)
        for u0, u1 in windows:
            col = lay(col, '#ece8dd', box_mask(U, V, u0, u1, 0.20, 0.57))
            col = lay(col, glass, box_mask(U, V, u0 + 0.03, u1 - 0.03, 0.24, 0.53))
            col = lay(col, '#5b6f7c', box_mask(U, V, u0 + 0.03, u1 - 0.03, 0.24, 0.31))
            col = lay(col, '#ece8dd', box_mask(U, V, (u0 + u1) / 2 - 0.012, (u0 + u1) / 2 + 0.012, 0.24, 0.53))
        if plinth < 1:
            st = noise_img(U, V, iw, ih, 0.35, seed + 9)
            col = lay(col, C('#8b8579') * (0.85 + 0.3 * st)[..., None], (V > plinth))
            col = lay(col, '#5e594f', (np.abs(V - plinth) < 0.012))
        return col
    return f


def p_wall_end(base, n=7, seed=0, eave_v=0.53, window=True):
    def f(U, V, iw, ih):
        col = fill(U, base)
        upper = V < eave_v
        k = np.where(upper, 1 + 0.10 * (h1(np.floor(U * 11), seed + 3) - 0.5), 1 + 0.12 * (h1(np.floor(V * n * 2), seed) - 0.5))
        col *= k[..., None]
        lines = np.where(upper, (np.modf(U * 11)[0] > 0.84), (np.modf(V * n * 2)[0] > 0.80))
        col *= (1 - 0.2 * lines)[..., None]
        col = lay(col, '#4a3c2e', ((U < 0.035) | (U > 0.965)) * 0.8)
        if window:
            col = lay(col, '#ece8dd', box_mask(U, V, 0.34, 0.66, 0.60, 0.83))
            col = lay(col, '#26303a', box_mask(U, V, 0.37, 0.63, 0.63, 0.80))
            col = lay(col, '#5b6f7c', box_mask(U, V, 0.37, 0.63, 0.63, 0.68))
            col = lay(col, '#ece8dd', box_mask(U, V, 0.40, 0.60, 0.27, 0.43))
            col = lay(col, '#26303a', box_mask(U, V, 0.43, 0.57, 0.30, 0.40))
        st = noise_img(U, V, iw, ih, 0.35, seed + 9)
        col = lay(col, C('#8b8579') * (0.85 + 0.3 * st)[..., None], (V > 0.89))
        return col
    return f


def p_roof(base, seed=0, n=8):
    def f(U, V, iw, ih):
        row = np.floor(V * n)
        fr = V * n - row
        colj = np.floor(U * 10 + 0.5 * (row % 2))
        k = 1 + 0.16 * (h1(row * 31 + colj, seed) - 0.5) + 0.06 * (h1(row, seed + 1) - 0.5)
        col = fill(U, base) * k[..., None]
        col *= (1 - 0.25 * (fr > 0.80))[..., None]
        col *= (1 - 0.12 * (np.modf(U * 10 + 0.5 * (row % 2))[0] < 0.06))[..., None]
        col = lay(col, C(base) * 0.72, V < 0.06)
        col *= (1 - 0.18 * (V > 0.95))[..., None]
        return col
    return f


def p_corrugated(base, seed=0, ribs=24, along='U', door=None):
    """Corrugated metal (sheds, barns of the space age): ribs across U (or V), a darker bottom edge; door = (u0, u1,
    v0) a big dark door opening from v0 to the bottom."""
    def f(U, V, iw, ih):
        t = U if along == 'U' else V
        col = fill(U, base) * (1 - 0.13 * (np.modf(t * ribs)[0] > 0.55))[..., None]
        col *= (0.94 + 0.12 * noise_img(U, V, iw, ih, 0.12, seed))[..., None]
        col *= (1 - 0.2 * (V > 0.93))[..., None]
        if door:
            u0, u1, v0 = door
            col = lay(col, '#2a2a28', box_mask(U, V, u0, u1, v0, 1.0))
            col = lay(col, C(base) * 0.7, box_mask(U, V, u0 - 0.02, u0, v0, 1.0) + box_mask(U, V, u1, u1 + 0.02, v0, 1.0))
        return col
    return f


def p_glass(U, V, iw, ih):
    col = tk.ramp(V.ravel(), [(0, '#c6e6ee'), (0.5, '#86bfcf'), (1, '#5f9bb0')]).reshape(U.shape + (3,))
    col = lay(col, '#e8f4f4', (np.abs(np.modf(U + V * 0.6)[0] - 0.35) < 0.05) * 0.5)
    frame = (U < 0.05) | (U > 0.95) | (np.abs(U - 0.5) < 0.022) | (V < 0.05) | (np.abs(V - 0.52) < 0.02)
    col = lay(col, '#eef0ec', frame)
    col = lay(col, '#6f777b', V > 0.90)
    return col


def p_stone(base='#8e887c', mortar='#5f5a50', rows=5, cols=4, seed=2):
    def f(U, V, iw, ih):
        row = np.floor(V * rows)
        fr = V * rows - row
        cj = np.modf(U * cols + 0.5 * (row % 2))[0]
        col = fill(U, base) * (1 + 0.16 * (h1(row * 7 + np.floor(U * cols + 0.5 * (row % 2)), seed) - 0.5))[..., None]
        return lay(col, mortar, (fr > 0.86) | (cj < 0.06))
    return f


def p_foliage(base, seed, light=0.25, fruit=None, fruit_density=0.0, fruit_size=0.07):
    """Leaves: noisy base colour, lighter toward the top of the swatch (top-down crowns: lighter in the middle);
    fruit = colour of round fruit dots scattered over it."""
    def f(U, V, iw, ih):
        nz = noise_img(U, V, iw, ih, 0.45, seed)
        col = fill(U, base) * (0.72 + 0.56 * nz)[..., None]
        r = np.hypot(U - 0.5, V - 0.5)
        col *= (1 + light * (0.5 - r))[..., None]
        if fruit:
            cells = 1.0 / fruit_size
            cx, cy = np.floor(U * cells), np.floor(V * cells)
            ox, oy = h1(cx * 17 + cy, seed + 5), h1(cx * 3 + cy * 29, seed + 6)
            dx = np.modf(U * cells)[0] - (0.25 + 0.5 * ox)
            dy = np.modf(V * cells)[0] - (0.25 + 0.5 * oy)
            on = (h1(cx * 7 + cy * 13, seed + 7) < fruit_density) & (np.hypot(dx, dy) < 0.26)
            col = lay(col, fruit, on.astype(np.float64))
            col = lay(col, '#ffd9c8', (on & (np.hypot(dx + 0.08, dy + 0.08) < 0.08)).astype(np.float64) * 0.7)
        return col
    return f


def p_bark_birch(U, V, iw, ih):
    col = fill(U, '#e6e2d8') * (0.92 + 0.12 * noise_img(U, V, iw, ih, 0.3, 3))[..., None]
    marks = (np.modf(V * 9 + 0.3 * h1(np.floor(U * 4), 4))[0] < 0.12) & (h1(np.floor(V * 9) * 5 + np.floor(U * 4), 6) < 0.6)
    return lay(col, '#2d2a26', marks.astype(np.float64) * 0.85)


def p_canvas(base, seed=0, seams=4):
    def f(U, V, iw, ih):
        col = fill(U, base) * (0.93 + 0.12 * noise_img(U, V, iw, ih, 0.2, seed))[..., None]
        col *= (1 - 0.15 * (np.modf(U * seams)[0] < 0.05))[..., None]
        return col * (1 - 0.15 * V)[..., None]
    return f


def p_hay(base='#c9a85a', seed=0):
    def f(U, V, iw, ih):
        st = noise_img(U * np.array(1.0), V * 0.25, iw, ih, 0.6, seed)
        return fill(U, base) * (0.78 + 0.4 * st)[..., None]
    return f


def p_coat(base, seed=0, patch=None, patch_amount=0.0, dark=None):
    """An animal's coat: base colour with shaggy noise; patch = colour of large patches (a cow's white), dark = a
    darker colour along the top of the swatch (mane, back stripe)."""
    def f(U, V, iw, ih):
        col = fill(U, base) * (0.82 + 0.3 * noise_img(U, V, iw, ih, 0.5, seed))[..., None]
        if patch:
            pn = noise_img(U, V, iw, ih, 0.09, seed + 3)
            col = lay(col, patch, (pn > 1 - patch_amount).astype(np.float64))
        if dark:
            col = lay(col, dark, (V < 0.22).astype(np.float64) * 0.8)
        return col
    return f


def p_tuft(colours, seed=0, blades=11, width=0.07, flowers=None, flower_amount=0.0):
    """A grass / sedge tuft card with alpha (cutout): `blades` tapering blades rising from the bottom centre and
    fanning out, coloured from the colours list; optional flower heads (colour) near the blade tips."""
    def f(U, V, iw, ih):
        rng = np.random.default_rng(seed)
        a = np.zeros(U.shape)
        col = np.zeros(U.shape + (3,))
        z = 1 - V                                   # 0 at the bottom, 1 at the top
        for b in range(blades):
            base_u = 0.5 + rng.uniform(-0.12, 0.12)
            tip_u = 0.5 + rng.uniform(-0.48, 0.48)
            top = rng.uniform(0.55, 0.98)
            t = np.clip(z / top, 0, 1)
            cu = base_u + (tip_u - base_u) * t ** 1.6
            wdt = width * (1 - t) + 0.008
            on = (np.abs(U - cu) < wdt) & (z <= top)
            c = C(colours[b % len(colours)]) * (0.7 + 0.45 * z)[..., None]
            col = np.where(on[..., None], c, col)
            a = np.maximum(a, on.astype(np.float64))
            if flowers and rng.random() < flower_amount:
                fl = np.hypot((U - tip_u) * 1.0, (z - top) * 1.0) < 0.06
                col = np.where(fl[..., None], C(flowers), col)
                a = np.maximum(a, fl.astype(np.float64))
        return np.concatenate([col, a[..., None]], -1)
    return f


def p_reeds(seed=0, stems=14, head='#6b4a2c', stem='#7d8c3c'):
    """Reed / bulrush card with alpha: straight stems, a few with a brown cigar head."""
    def f(U, V, iw, ih):
        rng = np.random.default_rng(seed)
        a = np.zeros(U.shape)
        col = np.zeros(U.shape + (3,))
        z = 1 - V
        for b in range(stems):
            u = rng.uniform(0.06, 0.94)
            lean = rng.uniform(-0.08, 0.08)
            top = rng.uniform(0.6, 1.0)
            cu = u + lean * z
            on = (np.abs(U - cu) < 0.022 * (1.2 - z)) & (z <= top)
            col = np.where(on[..., None], C(stem) * (0.75 + 0.4 * z)[..., None], col)
            a = np.maximum(a, on.astype(np.float64))
            if rng.random() < 0.5:
                hd = (np.abs(U - (u + lean * top)) < 0.04) & (z > top - 0.16) & (z < top - 0.02)
                col = np.where(hd[..., None], C(head), col)
                a = np.maximum(a, hd.astype(np.float64))
        return np.concatenate([col, a[..., None]], -1)
    return f


def p_plot(beds, seed, soil='#3f2d1d', path='#8c7f63', rows_per_bed=3, row_w=0.25, edge=0.08, alpha=1.0):
    """A cultivated patch for the blended ground part: len(beds) beds across V, `rows_per_bed` crop rows along U,
    earth paths between beds, a soft ragged outline. beds = [(colour 1, colour 2), ...] alternating along the row;
    a bed of (None, None) is bare soil (fallow)."""
    nb = len(beds)

    def f(U, V, iw, ih):
        k = V * nb
        b = np.clip(np.floor(k), 0, nb - 1)
        fb = k - b
        col = fill(U, soil) * (0.88 + 0.24 * noise_img(U, V, iw, ih, 0.5, seed))[..., None]
        tuft = noise_img(U, V, iw, ih, 0.7, seed + 3)
        for i, (c1, c2) in enumerate(beds):
            if c1 is None:
                continue
            inbed = (b == i) & (fb > 0.10) & (fb < 0.90)
            rr = np.modf(np.clip((fb - 0.10) / 0.80, 0, 0.999) * rows_per_bed)[0]
            row = np.abs(rr - 0.5) < row_w + 0.12 * (tuft - 0.5)
            plant = np.where((np.floor(U * 9 + i) % 2 == 0)[..., None], C(c1), C(c2))
            m = (inbed & row).astype(np.float64)[..., None]
            col = col * (1 - m) + plant * (0.8 + 0.4 * tuft)[..., None] * m
        pth = (fb <= 0.06) | (fb >= 0.94)
        col = lay(col, path, pth * 0.8)
        rag = 0.03 * (noise_img(U, V, iw, ih, 0.25, seed + 7) - 0.5)
        al = (tk.smoothstep(0.0, edge, U + rag) * tk.smoothstep(1.0, 1 - edge, U - rag) *
              tk.smoothstep(0.0, edge * 1.25, V + rag) * tk.smoothstep(1.0, 1 - edge * 1.25, V - rag)) * alpha
        return np.concatenate([col, al[..., None]], -1)
    return f


def p_strip(c1, c2, seed, kind='grain', soil='#4a3826', edge=0.06, alpha=1.0):
    """One long field strip for the blended ground part (U along the strip): grain (gold, fine streaks), rows
    (green plant rows on soil, rows along U), fallow (brown furrows); soft ragged ends and sides."""
    def f(U, V, iw, ih):
        nz = noise_img(U, V, iw, ih, 0.5, seed)
        if kind == 'grain':
            col = fill(U, c1) * (0.85 + 0.3 * nz)[..., None]
            col = lay(col, c2, (np.modf(V * 9 + 0.15 * nz)[0] < 0.25).astype(np.float64) * 0.5)
        elif kind == 'rows':
            col = fill(U, soil) * (0.85 + 0.3 * nz)[..., None]
            on = np.abs(np.modf(V * 5)[0] - 0.5) < 0.26 + 0.1 * (nz - 0.5)
            plant = np.where((np.floor(U * 16) % 2 == 0)[..., None], C(c1), C(c2))
            col = np.where(on[..., None], plant * (0.8 + 0.4 * nz)[..., None], col)
        else:
            col = fill(U, c1) * (0.82 + 0.3 * nz)[..., None]
            col *= (1 - 0.22 * (np.modf(V * 7)[0] < 0.35))[..., None]
        rag = 0.04 * (noise_img(U, V, iw, ih, 0.2, seed + 5) - 0.5)
        al = (tk.smoothstep(0.0, edge, U + rag) * tk.smoothstep(1.0, 1 - edge, U - rag) *
              tk.smoothstep(0.0, 0.18, V + rag) * tk.smoothstep(1.0, 0.82, V - rag)) * alpha
        return np.concatenate([col, al[..., None]], -1)
    return f


# ================================================================================================ atlas
class Atlas(object):
    """A square texture of named swatches. add(name, x, y, w, h) reserves a texel rectangle; uv(name) is its inner
    rectangle (u0, v0, u1, v1) inset by `pad` texels (v down: texel row 0 = v 0, as nifkit, the previewer and the
    game read it); paint(name, fn) fills it with fn(U, V, iw, ih) -> (h, w, 3|4), U, V in 0..1 over the inner
    rectangle (the pad repeats the edge so filtering and the first mip levels do not bleed)."""

    def __init__(self, size=256):
        self.size = size
        self.img = np.zeros((size, size, 4))
        self.img[..., :3] = 0.35
        self.img[..., 3] = 1.0
        self.rects = {}

    def add(self, name, x, y, w, h, pad=2):
        assert name not in self.rects, name
        assert 0 <= x and x + w <= self.size and 0 <= y and y + h <= self.size, (name, x, y, w, h)
        for k, (a, b, c, d, _) in self.rects.items():
            assert x + w <= a or a + c <= x or y + h <= b or b + d <= y, ('overlap', name, k)
        self.rects[name] = (x, y, w, h, pad)

    def grid(self, names, x0, y0, cols, cell, pad=2):
        for i, n in enumerate(names):
            if n:
                self.add(n, x0 + (i % cols) * cell, y0 + (i // cols) * cell, cell, cell, pad)

    def uv(self, name):
        x, y, w, h, pad = self.rects[name]
        S = float(self.size)
        return np.array([(x + pad) / S, (y + pad) / S, (x + w - pad) / S, (y + h - pad) / S])

    def paint(self, name, fn):
        x, y, w, h, pad = self.rects[name]
        iw, ih = w - 2 * pad, h - 2 * pad
        u = np.clip((np.arange(w) + 0.5 - pad) / iw, 0, 1)
        v = np.clip((np.arange(h) + 0.5 - pad) / ih, 0, 1)
        U, V = np.meshgrid(u, v)
        col = np.asarray(fn(U, V, iw, ih), np.float64)
        if col.shape[-1] == 3:
            col = np.concatenate([col, np.ones(col.shape[:2] + (1,))], -1)
        self.img[y:y + h, x:x + w] = np.clip(col, 0, 1)

    def put(self, name, rgba):
        """Paste a finished (h, w, 3|4) image into the swatch's inner rectangle (pad = edge repeat)."""
        x, y, w, h, pad = self.rects[name]
        a = np.asarray(rgba, np.float64)
        if a.shape[-1] == 3:
            a = np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)
        assert a.shape[:2] == (h - 2 * pad, w - 2 * pad), (name, a.shape, (h - 2 * pad, w - 2 * pad))
        a = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), mode='edge')
        self.img[y:y + h, x:x + w] = np.clip(a, 0, 1)


# ================================================================================================ geometry
def newell(p):
    p = np.asarray(p, np.float64)
    q = np.roll(p, -1, 0)
    return np.array([np.sum((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])),
                     np.sum((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])),
                     np.sum((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1]))])


class Builder(object):
    """Flat-shaded convex polygons per part; every polygon gets its own vertices, uvs and normal. A transform
    (rotation about z in degrees + translation) can be set for the pieces built in a local frame."""

    def __init__(self):
        self.P = {}
        self.order = []
        self.set_frame()

    def set_frame(self, x=0.0, y=0.0, rot=0.0, z=0.0):
        a = math.radians(rot)
        self.R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
        self.t = np.array([x, y, z], np.float64)

    def world(self, pts):
        return np.asarray(pts, np.float64) @ self.R.T + self.t

    def _part(self, part):
        if part not in self.P:
            self.P[part] = {'v': [], 'uv': [], 'n': [], 'f': [], 'nv': 0}
            self.order.append(part)
        return self.P[part]

    def poly(self, part, pts, uvs, out=None, normal=None, local=True):
        """Convex polygon (K,3) with uvs (K,2), fan-triangulated; `out` (a direction in the same frame as pts)
        decides which side is the front - the winding is reversed if it disagrees. normal: explicit per-vertex
        normals (K,3) instead of the flat face normal (smooth pieces)."""
        pts = np.asarray(pts, np.float64)
        uvs = np.asarray(uvs, np.float64)
        if local:
            pts = self.world(pts)
            if out is not None:
                out = np.asarray(out, np.float64) @ self.R.T
            if normal is not None:
                normal = np.asarray(normal, np.float64) @ self.R.T
        nn = newell(pts)
        if out is not None and nn @ np.asarray(out, np.float64) < 0:
            pts, uvs, nn = pts[::-1], uvs[::-1], -nn
            if normal is not None:
                normal = normal[::-1]
        ln = np.linalg.norm(nn)
        if ln < 1e-9:
            return
        nn = nn / ln
        p = self._part(part)
        base = p['nv']
        K = len(pts)
        p['v'].append(pts)
        p['uv'].append(uvs)
        p['n'].append(np.tile(nn, (K, 1)) if normal is None else normal / np.linalg.norm(normal, axis=1, keepdims=True))
        p['f'] += [(base, base + i, base + i + 1) for i in range(1, K - 1)]
        p['nv'] += K

    def add_mesh(self, part, m, local=True):
        """A finished mesh (v, f, uv, n) - smooth pieces such as tanks and tree crowns."""
        v = self.world(m.v) if local else np.asarray(m.v, np.float64)
        n = (np.asarray(m.n, np.float64) @ self.R.T) if local else np.asarray(m.n, np.float64)
        p = self._part(part)
        base = p['nv']
        p['v'].append(v)
        p['uv'].append(np.asarray(m.uv, np.float64))
        p['n'].append(n)
        p['f'] += [tuple(x) for x in (np.asarray(m.f, np.int64) + base)]
        p['nv'] += len(v)

    def mesh(self, part):
        p = self.P[part]
        return mk.Mesh(np.vstack(p['v']), np.array(p['f'], np.int64), uv=np.vstack(p['uv']), n=np.vstack(p['n']))

    def tris(self):
        return dict((k, len(self.P[k]['f'])) for k in self.order)


def rect_uv(r, corners_u, corners_v):
    """uvs inside swatch rect r = (u0, v0, u1, v1) for fractional coordinates (0..1 each, v 0 = top)."""
    u0, v0, u1, v1 = r
    return np.stack([u0 + (u1 - u0) * np.asarray(corners_u, np.float64),
                     v0 + (v1 - v0) * np.asarray(corners_v, np.float64)], 1)


def quad_uv(r):
    """BL, BR, TR, TL -> the swatch's corners."""
    return rect_uv(r, [0, 1, 1, 0], [1, 1, 0, 0])


def wall(B, A, part, p0, p1, z0, z1, cell, out, under='stone', base=BASE):
    """A vertical wall from p0 to p1 (2D, local frame; the outside is `out`), visible from z0 to z1 and mapped onto
    `cell`; below z0 a strip down to `base` mapped onto `under` (never seen, keeps the wall in the ground)."""
    a = np.r_[p0, z0]
    b = np.r_[p1, z0]
    pts = np.array([a, b, np.r_[p1, z1], np.r_[p0, z1]])
    B.poly(part, pts, quad_uv(A.uv(cell)), out=out)
    if base < z0:
        pts = np.array([np.r_[p0, base], np.r_[p1, base], b, a])
        B.poly(part, pts, quad_uv(A.uv(under)), out=out)


def box(B, A, part, cx, cy, sx, sy, z0, z1, side, top, under='stone', base=None, faces='nsewt', zb=None):
    """An axis-aligned box in the local frame: sides on `side` (one swatch, stretched per face), top on `top`.
    base: run the sides on down to this height with the `under` swatch below zb (default z0)."""
    x0, x1, y0, y1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2
    zb = z0 if zb is None else zb
    sides = {'s': ((x0, y0), (x1, y0), (0, -1, 0)), 'e': ((x1, y0), (x1, y1), (1, 0, 0)),
             'n': ((x1, y1), (x0, y1), (0, 1, 0)), 'w': ((x0, y1), (x0, y0), (-1, 0, 0))}
    for k, (p, q, o) in sides.items():
        if k in faces:
            if base is not None:
                wall(B, A, part, np.array(p), np.array(q), zb, z1, side, o, under, base)
            else:
                wall(B, A, part, np.array(p), np.array(q), z0, z1, side, o, under, z0)
    if 't' in faces and top:
        pts = np.array([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
        B.poly(part, pts, quad_uv(A.uv(top)), out=(0, 0, 1))


def house(B, A, x, y, rot, w, d, eave, ridge, walls, roof, porch=0.0, porch_w=4.4, porch_d=3.4, chimney=0.25,
          o=1.3, part='buildings', glass_part='glass', glass='glass', porch_roof='porch_roof', stone='stone',
          hip=False):
    """A gabled house in a local frame (ridge along local x, front = local -y), turned by `rot` degrees and placed at
    (x, y). walls = (long-wall swatch, gable-end swatch); roof = roof swatch (v 0 = ridge). porch: None or the
    porch's x offset along the front (an airlock-style glass porch from the ground to below the eave).
    chimney: None or its x position as a fraction of w (on the back slope)."""
    B.set_frame(x, y, rot)
    wl, we = walls
    hw, hd = w / 2.0, d / 2.0
    wall(B, A, part, np.array([-hw, -hd]), np.array([hw, -hd]), ZB, eave, wl, (0, -1, 0))
    wall(B, A, part, np.array([hw, hd]), np.array([-hw, hd]), ZB, eave, wl, (0, 1, 0))
    # gable ends: a pentagon from ZB to the apex, v measured from the apex
    for sx in (1, -1):
        X = sx * hw
        pts = np.array([[X, -hd * sx, ZB], [X, hd * sx, ZB], [X, hd * sx, eave], [X, 0, ridge], [X, -hd * sx, eave]])
        u = (pts[:, 1] * sx + hd) / d
        v = (ridge - pts[:, 2]) / (ridge - ZB)
        B.poly(part, pts, rect_uv(A.uv(we), u, v), out=(sx, 0, 0))
        und = np.array([[X, -hd * sx, BASE], [X, hd * sx, BASE], [X, hd * sx, ZB], [X, -hd * sx, ZB]])
        B.poly(part, und, quad_uv(A.uv(stone)), out=(sx, 0, 0))
    # roof: two slopes with an overhang o at eaves and gables
    tanp = (ridge - eave) / hd
    ze = eave - o * tanp
    for sy in (-1, 1):
        pts = np.array([[-hw - o, sy * (hd + o), ze], [hw + o, sy * (hd + o), ze], [hw + o, 0, ridge + 0.05],
                        [-hw - o, 0, ridge + 0.05]])
        B.poly(part, pts, quad_uv(A.uv(roof)), out=(0, sy, 1))
        # the overhang's underside (seen from low angles): the same slope, facing down, a dark swatch
        pts2 = pts.copy()
        pts2[:, 2] -= 0.35
        B.poly(part, pts2, quad_uv(A.uv('stone_dark')), out=(0, -sy * 0.2, -1))
    # fascia boards along the eaves and the gable rakes give the roof its thickness at game zoom
    for sy in (-1, 1):
        a, b = np.array([-hw - o, sy * (hd + o)]), np.array([hw + o, sy * (hd + o)])
        wall(B, A, part, a if sy < 0 else b, b if sy < 0 else a, ze - 0.45, ze, 'fascia', (0, sy, 0), base=ze - 0.45)
    if chimney is not None:
        cx = (chimney - 0.5) * w
        cy = hd * 0.45
        zr = eave + (hd - cy) * tanp
        box(B, A, part, cx, cy, 1.9, 1.9, zr - 1.5, ridge + 2.2, stone, 'stone_dark', faces='nsewt')
    if porch is not None:
        pz = min(eave - 1.4, 6.0)
        px0, px1 = porch - porch_w / 2, porch + porch_w / 2
        py0, py1 = -hd - porch_d, -hd
        for p, q, out in (((px0, py0), (px1, py0), (0, -1, 0)), ((px1, py0), (px1, py1), (1, 0, 0)),
                          ((px0, py1), (px0, py0), (-1, 0, 0))):
            wall(B, A, glass_part, np.array(p), np.array(q), ZB + 1.6, pz, glass, out, under=stone, base=BASE)
        pts = np.array([[px0 - 0.3, py0 - 0.3, pz], [px1 + 0.3, py0 - 0.3, pz], [px1 + 0.3, py1, pz + 0.6],
                        [px0 - 0.3, py1, pz + 0.6]])
        B.poly(glass_part, pts, quad_uv(A.uv(porch_roof)), out=(0, -0.2, 1))
    B.set_frame()


def bed(B, A, x, y, rot, w, d, top, cell, side='bed_side', part='buildings', soil=None, band=1.0, flare=0.5):
    """A raised garden bed: crop rows on top (u along local x), timber sides, run down to BASE (soil = a swatch:
    a timber band of height `band`, below it an earth bank flaring outward - see flared())."""
    B.set_frame(x, y, rot)
    if soil is None:
        box(B, A, part, 0, 0, w, d, ZB, top, side, cell, under=side, base=BASE, faces='nsewt')
    else:
        flared(B, A, part, w, d, top, band, side, cell, soil, flare)
    B.set_frame()


def flat_patch(B, A, part, x, y, rot, w, d, cell, z=2.75):
    """A flat face-up quad (w along local x) at height z, mapped onto `cell` - for a blended part (garden plots,
    field strips): the swatch's own alpha gives it a soft outline, and it never shows a side on any ground."""
    B.set_frame(x, y, rot)
    pts = np.array([[-w / 2, -d / 2, z], [w / 2, -d / 2, z], [w / 2, d / 2, z], [-w / 2, d / 2, z]])
    B.poly(part, pts, quad_uv(A.uv(cell)), out=(0, 0, 1))
    B.set_frame()


def flared(B, A, part, w, d, top, band, side, cell, soil, flare=0.5, base=BASE):
    """A low rectangular block whose top (`cell`) sits at `top` with a vertical edging band (`side`) of height
    `band`; below the band its sides slope OUTWARD (flare units per unit of depth) down to `base` on the `soil`
    swatch - on low ground it shows as a bank of earth, never as a tall crate (brief: mounds slope under the ground
    on every side)."""
    hw, hd = w / 2.0, d / 2.0
    zb = top - band
    e = flare * (zb - base)
    corners = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    outs = [(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)]
    for i in range(4):
        p, q = np.array(corners[i]), np.array(corners[(i + 1) % 4])
        wall(B, A, part, p, q, zb, top, side, outs[i], base=zb)
        P0 = np.r_[p + np.sign(p) * e, base]
        Q0 = np.r_[q + np.sign(q) * e, base]
        pts = np.array([P0, Q0, np.r_[q, zb], np.r_[p, zb]])
        o = np.array(outs[i], np.float64)
        o[2] = flare
        B.poly(part, pts, quad_uv(A.uv(soil)), out=o)
    pts = np.array([[-hw, -hd, top], [hw, -hd, top], [hw, hd, top], [-hw, hd, top]])
    B.poly(part, pts, quad_uv(A.uv(cell)), out=(0, 0, 1))


def cone_mesh(r, h, z0, seg, A, cell, r_top=0.0, wob=0.0, seed=0):
    """A smooth cone / frustum side (no caps) with uvs: u around, v from top (0) to bottom (1) of the swatch."""
    m = mk.cylinder(r, h, seg=seg, r_top=r_top, caps=False, z0=z0, smooth=True)
    if wob:
        rng = np.random.default_rng(seed)
        k = 1 + wob * rng.uniform(-1, 1, len(m.v))
        m.v[:, :2] *= k[:, None]
        m.smooth_normals()
    u0, v0, u1, v1 = A.uv(cell)
    ang = (np.arctan2(m.v[:, 1], m.v[:, 0]) / (2 * np.pi)) % 1.0
    t = (m.v[:, 2] - z0) / h
    m.uv = np.stack([u0 + (u1 - u0) * ang, v0 + (v1 - v0) * (1 - t)], 1)
    return m


def conifer(B, A, x, y, h, r, cell='foliage_dark', trunk='trunk', part='buildings', seed=0):
    """A small spruce / larch: two stacked cones on a short trunk that runs on down to BASE."""
    B.set_frame(x, y, 0)
    t = mk.cylinder(0.55, 2.5 - BASE, seg=5, caps=False, z0=BASE, smooth=False)
    t.uv = rect_uv(A.uv(trunk), (np.arctan2(t.v[:, 1], t.v[:, 0]) / (2 * np.pi)) % 1.0, 1 - (t.v[:, 2] - BASE) / (2.5 - BASE))
    B.add_mesh(part, t)
    B.add_mesh(part, cone_mesh(r, h * 0.62, 1.8, 8, A, cell, wob=0.12, seed=seed))
    B.add_mesh(part, cone_mesh(r * 0.72, h * 0.55, 1.8 + h * 0.45, 7, A, cell, wob=0.12, seed=seed + 1))
    B.set_frame()


def tank_tower(B, A, x, y, r=5.0, z_tank=21.0, h_tank=7.0, legs=3.4, part='buildings'):
    """A water tower: a round tank (smooth sides) with a conical roof on four splayed legs and a riser pipe."""
    B.set_frame(x, y, 0)
    side = mk.cylinder(r, h_tank, seg=14, caps=False, z0=z_tank, smooth=True)
    u0, v0, u1, v1 = A.uv('tank')
    ang = (np.arctan2(side.v[:, 1], side.v[:, 0]) / (2 * np.pi)) % 1.0
    side.uv = np.stack([u0 + (u1 - u0) * ang, v0 + (v1 - v0) * (1 - (side.v[:, 2] - z_tank) / h_tank)], 1)
    # the seam (u 0 / 1) shares vertices: duplicate them so the wrap does not run backwards across the swatch
    side = _unseam(side, (u0, u1))
    B.add_mesh(part, side)
    roof = mk.cylinder(r + 0.5, 3.6, seg=14, r_top=0.0, caps=False, z0=z_tank + h_tank, smooth=True)
    ru = A.uv('tank_roof')
    roof.uv = rect_uv(ru, 0.5 + roof.v[:, 0] / (2 * (r + 0.5)) * 0.98, 0.5 - roof.v[:, 1] / (2 * (r + 0.5)) * 0.98)
    B.add_mesh(part, roof)
    under = mk.disc(r, seg=14, z=z_tank).flip()
    under.uv = rect_uv(A.uv('steel'), 0.5 + under.v[:, 0] / (2 * r), 0.5 + under.v[:, 1] / (2 * r))
    B.add_mesh(part, under)
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        _leg(B, A, part, np.array([sx * legs * 1.25, sy * legs * 1.25, BASE]), np.array([sx * legs * 0.82, sy * legs * 0.82, z_tank + 0.2]), 0.45)
    _leg(B, A, part, np.array([0, 0, BASE]), np.array([0, 0, z_tank + 0.2]), 0.55)
    B.set_frame()


def _leg(B, A, part, p0, p1, r):
    """A square post from p0 to p1 (local frame), four faces on the steel swatch."""
    d = p1 - p0
    d = d / np.linalg.norm(d)
    a = np.cross(d, [0, 0, 1.0])
    if np.linalg.norm(a) < 1e-6:
        a = np.array([1.0, 0, 0])
    a = a / np.linalg.norm(a)
    b = np.cross(d, a)
    ring0 = [p0 + r * (sa * a + sb * b) for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    ring1 = [p1 + r * (sa * a + sb * b) for sa, sb in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    c = (p0 + p1) / 2
    for i in range(4):
        j = (i + 1) % 4
        pts = np.array([ring0[i], ring0[j], ring1[j], ring1[i]])
        out = (pts.mean(0) - c)
        out[2] = 0
        B.poly(part, pts, quad_uv(A.uv('steel')), out=out)


def _unseam(m, urange):
    """Cylinder side meshes from meshkit share the vertices at angle 0; give the closing triangles their own copies
    with u = u1 so the texture does not run backwards over the whole swatch there."""
    u0, u1 = urange
    v, uv, n, f = m.v.copy(), m.uv.copy(), m.n.copy(), m.f.copy()
    ang = np.arctan2(v[:, 1], v[:, 0])
    seam = np.abs(ang) < 1e-6
    out_f = []
    extra_v, extra_uv, extra_n = [], [], []
    idx = {}
    for tri in f:
        us = uv[tri, 0]
        if seam[tri].any() and (us.max() - us.min()) > 0.5 * (u1 - u0):
            new = []
            for k in tri:
                if seam[k]:
                    if k not in idx:
                        idx[k] = len(v) + len(extra_v)
                        extra_v.append(v[k])
                        extra_uv.append([u1, uv[k, 1]])
                        extra_n.append(n[k])
                    new.append(idx[k])
                else:
                    new.append(k)
            out_f.append(new)
        else:
            out_f.append(list(tri))
    if extra_v:
        v = np.vstack([v, extra_v])
        uv = np.vstack([uv, extra_uv])
        n = np.vstack([n, extra_n])
    return mk.Mesh(v, np.array(out_f, np.int64), uv=uv, n=n)


# ================================================================================================ more pieces
def lumpy(rx, ry, rz, zc, seg, rings, A, cell, amp=0.15, seed=0, scale=0.35, z_floor=None):
    """A lumpy ellipsoid centred at height zc (crown, cushion, bush, hay heap): every vertex pushed in or out along
    its radius by smooth noise (+-amp), smooth normals, top-down planar uvs into `cell` (crowns are seen from above).
    z_floor: flatten the underside at that height (a heap sitting on the ground)."""
    m = mk.ellipsoid(rx, ry, rz, seg=seg, rings=rings, z0=zc)
    q = m.v - np.array([0.0, 0.0, zc])
    k = 1 + amp * (2 * tk.fbm(m.v * np.array([1, 1, 1.0]) + seed * 13.1, scale, 2, seed) - 1)
    m.v = np.array([0.0, 0.0, zc]) + q * k[:, None]
    if z_floor is not None:
        m.v[:, 2] = np.maximum(m.v[:, 2], z_floor)
    m.smooth_normals()
    u0, v0, u1, v1 = A.uv(cell)
    R = max(rx, ry) * (1 + amp)
    m.uv = np.stack([u0 + (u1 - u0) * np.clip(0.5 + m.v[:, 0] / (2 * R), 0, 1),
                     v0 + (v1 - v0) * np.clip(0.5 - m.v[:, 1] / (2 * R), 0, 1)], 1)
    return m


def post(B, A, part, x, y, z_top, r, cell, seg=4, base=BASE, rot=45.0, r_top=None, cap=None):
    """An upright post / trunk / pole from `base` to z_top (seg-sided, faceted), uvs: u around, v down the swatch.
    cap: a swatch for a flat top (None: open - only for things whose top is hidden). x, y are WORLD coordinates:
    post() sets its own frame and resets it afterwards (a caller working in a local frame must convert)."""
    B.set_frame(x, y, rot)
    m = mk.cylinder(r, z_top - base, seg=seg, r_top=r if r_top is None else r_top, caps=False, z0=base, smooth=False)
    u0, v0, u1, v1 = A.uv(cell)
    ang = (np.arctan2(m.v[:, 1], m.v[:, 0]) / (2 * np.pi)) % 1.0
    m.uv = np.stack([u0 + (u1 - u0) * ang, v0 + (v1 - v0) * (z_top - m.v[:, 2]) / (z_top - base)], 1)
    B.add_mesh(part, m)
    if cap:
        rt = r if r_top is None else r_top
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        pts = np.stack([rt * np.cos(a), rt * np.sin(a), np.full(seg, z_top)], 1)
        B.poly(part, pts, rect_uv(A.uv(cap), 0.5 + 0.5 * np.cos(a), 0.5 - 0.5 * np.sin(a)), out=(0, 0, 1))
    B.set_frame()


def round_tree(B, A, x, y, h, r, crown, trunk='trunk', part='buildings', seed=0, seg=7, rings=4, squash=0.85,
               trunk_r=0.6, amp=0.16):
    """A small round-crowned tree (dwarf fruit tree, willow bush): a lumpy crown of radius r whose top is at h, on a
    short trunk that runs on down to BASE."""
    zc = h - r * squash
    post(B, A, part, x, y, zc - r * squash * 0.4, trunk_r, trunk, seg=4)
    B.set_frame(x, y, 0)
    B.add_mesh(part, lumpy(r, r, r * squash, zc, seg, rings, A, crown, amp=amp, seed=seed))
    B.set_frame()


def cone_tree(B, A, x, y, h, r, crown, trunk='trunk', part='buildings', seed=0, tiers=2, seg=7, trunk_r=0.5,
              base_z=None, wob=0.12):
    """A conifer (pine, spruce, larch): `tiers` stacked cones narrowing upward from base_z (default h * 0.18) to h,
    on a trunk that runs on down to BASE."""
    z0 = h * 0.18 if base_z is None else base_z
    post(B, A, part, x, y, z0 + 1.0, trunk_r, trunk, seg=4)
    B.set_frame(x, y, 0)
    span = h - z0
    for t in range(tiers):
        a = z0 + span * t * 0.36
        top = h if t == tiers - 1 else a + span * 0.62
        rr = r * (1 - 0.30 * t)
        B.add_mesh(part, cone_mesh(rr, top - a, a, seg, A, crown, wob=wob, seed=seed + 7 * t))
        if t == 0:                     # the underside of the lowest tier (seen from low angles): a dark disc
            d = mk.disc(rr, seg=seg, z=a).flip()
            d.uv = rect_uv(A.uv(crown), 0.5 + d.v[:, 0] / (2 * rr) * 0.2, 0.95 + 0 * d.v[:, 1])
            B.add_mesh(part, d)
    B.set_frame()


def birch(B, A, x, y, h, r, crown, bark='bark_birch', part='buildings', seed=0):
    """A birch: a slender white trunk up to about 0.45 h, an upright oval crown above it."""
    zc = h - r * 1.25
    post(B, A, part, x, y, zc - r * 0.6, 0.45, bark, seg=4, r_top=0.3)
    B.set_frame(x, y, 0)
    B.add_mesh(part, lumpy(r, r * 0.9, r * 1.3, zc, 6, 4, A, crown, amp=0.18, seed=seed))
    B.set_frame()


def cards(B, A, part, x, y, w, h, cell, angles=(-45.0, 45.0), z0=-1.5, lean=0.0, up=0.85):
    """Vertical cards for a 'cutout' part (grass tufts, reeds, flowers), SINGLE-sided: one card per angle in
    `angles` (0 = facing south, toward the game camera, which always looks north), so every card is seen from its
    front (the game does not flip normals on back faces; the previewer does - single-sided cards look the same in
    both). Normals lean up (`up`) so a tuft is lit like the ground it stands on. From z0 (below the ground) to h."""
    for th in angles:
        t = np.radians(th)
        nh = np.array([np.sin(t), -np.cos(t), 0.0])
        tv = np.array([np.cos(t), np.sin(t), 0.0])
        c = np.array([x, y, 0.0])
        pts = np.array([c - tv * w / 2 + [0, 0, z0], c + tv * w / 2 + [0, 0, z0],
                        c + tv * w / 2 + [0, 0, h] + tv * lean, c - tv * w / 2 + [0, 0, h] + tv * lean])
        nrm = nh * (1 - up) + np.array([0, 0, up])
        nrm = np.tile(nrm / np.linalg.norm(nrm), (4, 1))
        B.poly(part, pts, quad_uv(A.uv(cell)), out=nh, normal=nrm, local=False)


def hedge(B, A, part, path, h, w, cell, seed=0, step=4.0, base=BASE):
    """A hedge / windbreak along a 2D polyline: vertical sides from `base`, a lumpy rounded top (noise in width and
    height), closed ends. uvs: u along the hedge (stretched over the swatch), v from the top down."""
    P = mk.spline(np.asarray(path, np.float64), n=max(4, int(np.sum(np.linalg.norm(np.diff(path, axis=0), axis=1)) / step) + 1))
    K = len(P)
    d = np.gradient(P, axis=0)
    nrm = np.stack([d[:, 1], -d[:, 0]], 1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    prof = [(-0.5, base), (-0.5, 0.35), (-0.40, 0.78), (-0.18, 1.0), (0.18, 0.97), (0.40, 0.76), (0.5, 0.33), (0.5, base)]
    rng = np.random.default_rng(seed)
    ww = w * (1 + 0.22 * (rng.random(K) - 0.5))
    hh = h * (1 + 0.25 * (rng.random(K) - 0.5))
    rows = []
    for k in range(K):
        row = []
        for (o, t) in prof:
            z = t if t == base else t * hh[k]
            row.append([P[k, 0] + nrm[k, 0] * o * ww[k], P[k, 1] + nrm[k, 1] * o * ww[k], z])
        rows.append(row)
    R = np.array(rows)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    L = L / max(L[-1], 1e-9)
    vprof = [1.0, 0.75, 0.35, 0.05, 0.05, 0.35, 0.75, 1.0]
    u0, v0, u1, v1 = A.uv(cell)
    cen = np.r_[P.mean(0), h * 0.5]
    for k in range(K - 1):
        for j in range(len(prof) - 1):
            pts = np.array([R[k, j], R[k + 1, j], R[k + 1, j + 1], R[k, j + 1]])
            uv = np.array([[u0 + (u1 - u0) * L[k], v0 + (v1 - v0) * vprof[j]], [u0 + (u1 - u0) * L[k + 1], v0 + (v1 - v0) * vprof[j]],
                           [u0 + (u1 - u0) * L[k + 1], v0 + (v1 - v0) * vprof[j + 1]], [u0 + (u1 - u0) * L[k], v0 + (v1 - v0) * vprof[j + 1]]])
            mid = pts.mean(0)
            o = np.r_[(mid[:2] - (P[k] + P[k + 1]) / 2), 0.0]
            if np.linalg.norm(o) < 1e-6 or (j in (2, 3, 4)):
                o = o + np.array([0, 0, 1.0])
            B.poly(part, pts, uv, out=o, local=False)
    for k, sgn in ((0, -1), (K - 1, 1)):
        pts = R[k]
        tang = np.r_[d[k] / max(np.linalg.norm(d[k]), 1e-9), 0.0] * sgn
        uv = rect_uv(A.uv(cell), np.linspace(0, 1, len(prof)), vprof)
        B.poly(part, pts, uv, out=tang, local=False)


def fence(B, A, part, path, h, post_cell, rail_cell, spacing=6.0, closed=False):
    """A post-and-rail fence along a 2D polyline: square posts (from BASE) at every corner and about every `spacing`
    units, two square rails between neighbouring posts."""
    P = np.asarray(path, np.float64)
    if closed:
        P = np.vstack([P, P[:1]])
    pts = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / spacing)))
        for i in range(1, n + 1):
            pts.append(a + (b - a) * i / n)
    pts = np.array(pts)
    for q in (pts[:-1] if closed else pts):
        post(B, A, part, q[0], q[1], h, 0.32, post_cell, seg=4, cap=post_cell)
    for a, b in zip(pts[:-1], pts[1:]):
        for zr in (h * 0.45, h * 0.85):
            _rail(B, A, part, a, b, zr, 0.16, rail_cell)


def _rail(B, A, part, a, b, z, r, cell):
    d = b - a
    L = np.linalg.norm(d)
    if L < 1e-6:
        return
    t = d / L
    n = np.array([-t[1], t[0]])
    corners = [(n * r, r), (-n * r, r), (-n * r, -r), (n * r, -r)]
    for i in range(4):
        (o1, z1), (o2, z2) = corners[i], corners[(i + 1) % 4]
        pts = np.array([np.r_[a + o1, z + z1], np.r_[b + o1, z + z1], np.r_[b + o2, z + z2], np.r_[a + o2, z + z2]])
        out = np.r_[(o1 + o2) / 2, (z1 + z2) / 2]
        B.poly(part, pts, quad_uv(A.uv(cell)), out=out, local=False)


def quadruped(B, A, part, x, y, rot, L, coat, head_cell=None, leg_cell=None, kind='cow', graze=False):
    """A grazing animal in a few boxes (horse or cow), L = body length: body, neck + head, four legs that run on down
    to BASE (no animal floats on low ground). Front = local +x."""
    head_cell = head_cell or coat
    leg_cell = leg_cell or coat
    B.set_frame(x, y, rot)
    if kind == 'horse':
        W, H, leg = 0.30 * L, 0.36 * L, 0.55 * L
    else:
        W, H, leg = 0.40 * L, 0.42 * L, 0.42 * L
    zb, zt = leg, leg + H
    box(B, A, part, 0, 0, L, W, zb, zt, coat, coat, faces='nsewt', base=None)
    B.poly(part, np.array([[-L / 2, -W / 2, zb], [L / 2, -W / 2, zb], [L / 2, W / 2, zb], [-L / 2, W / 2, zb]]),
           quad_uv(A.uv(coat)), out=(0, 0, -1))
    hx = L / 2 + 0.18 * L
    if kind == 'horse':
        hz0, hz1 = (zb + 0.1 * L, zb + 0.55 * L) if graze else (zt - 0.05 * L, zt + 0.42 * L)
        box(B, A, part, L / 2 + 0.06 * L, 0, 0.22 * L, 0.16 * L, zt - 0.25 * L, hz1 - 0.05 * L, coat, coat, faces='nsewt')
        box(B, A, part, hx, 0, 0.32 * L, 0.15 * L, hz1 - 0.16 * L, hz1, head_cell, head_cell, faces='nsewt')
    else:
        hz1 = zt - 0.15 * L if graze else zt + 0.05 * L
        box(B, A, part, hx - 0.02 * L, 0, 0.26 * L, 0.24 * L, hz1 - 0.26 * L, hz1, head_cell, head_cell, faces='nsewt')
    for sx in (-1, 1):
        for sy in (-1, 1):
            lx, ly = sx * (L / 2 - 0.09 * L), sy * (W / 2 - 0.06 * L)
            box(B, A, part, lx, ly, 0.11 * L, 0.11 * L, ZB, zb + 0.05, leg_cell, None, faces='nsew', base=BASE, under=leg_cell)
    B.set_frame()


def tent(B, A, part, x, y, rot, w, d, h, cell, end_cell=None, skirt=0.4):
    """An A-frame tent (ridge along local x): two canvas slopes from the ground to the ridge, triangular ends; the
    canvas runs on down below the ground (vertical skirts to BASE)."""
    end_cell = end_cell or cell
    B.set_frame(x, y, rot)
    hw, hd = w / 2.0, d / 2.0
    for sy in (-1, 1):
        pts = np.array([[-hw, sy * hd, skirt], [hw, sy * hd, skirt], [hw, 0, h], [-hw, 0, h]])
        B.poly(part, pts, quad_uv(A.uv(cell)), out=(0, sy, 1))
        wall(B, A, part, np.array([-hw, sy * hd]) if sy < 0 else np.array([hw, sy * hd]),
             np.array([hw, sy * hd]) if sy < 0 else np.array([-hw, sy * hd]), BASE, skirt, cell, (0, sy, 0), base=BASE)
    for sx in (-1, 1):
        pts = np.array([[sx * hw, -hd, skirt], [sx * hw, hd, skirt], [sx * hw, 0, h]])
        B.poly(part, pts, rect_uv(A.uv(end_cell), [0, 1, 0.5], [1, 1, 0]), out=(sx, 0, 0))
        wall(B, A, part, np.array([sx * hw, -hd * sx]), np.array([sx * hw, hd * sx]), BASE, skirt, cell, (sx, 0, 0), base=BASE)
    B.set_frame()


def boat(B, A, part, x, y, rot, L, W, H, hull, deck, cabin=None, z_water=0.0):
    """A small flat-bottomed work boat (bow = local +x): a hull prism from below the water line to H above it with a
    pointed bow and a square stern, a deck on top, optionally a small wheelhouse (`cabin` swatch)."""
    B.set_frame(x, y, rot)
    out = np.array([[-L / 2, -W / 2], [L * 0.28, -W / 2], [L / 2, 0], [L * 0.28, W / 2], [-L / 2, W / 2]])
    zb, zt = z_water - 1.6, z_water + H
    for i in range(len(out)):
        p, q = out[i], out[(i + 1) % len(out)]
        e = q - p
        o = np.array([e[1], -e[0], 0.0])
        pts = np.array([np.r_[p, zb], np.r_[q, zb], np.r_[q, zt], np.r_[p, zt]])
        B.poly(part, pts, quad_uv(A.uv(hull)), out=o)
    u = (out[:, 0] + L / 2) / L
    v = (W / 2 - out[:, 1]) / W
    B.poly(part, np.c_[out, np.full(len(out), zt)], rect_uv(A.uv(deck), u, v), out=(0, 0, 1))
    if cabin:
        box(B, A, part, -L * 0.18, 0, L * 0.22, W * 0.62, zt, zt + H * 1.6, cabin, cabin, faces='nsewt')
    B.set_frame()


def square_decal_mesh(half, z, A, cell, n=12):
    """A flat square sheet +-half at height z, n x n cells, planar uvs over the swatch - for ground sheets that must
    reach the plot's corners (plot-filling improvements); its alpha decides what shows."""
    X, Y = mk.field(n + 1, n + 1, 2 * half)
    V = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)
    f = mk._grid_faces(n + 1, n + 1)
    m = mk.Mesh(V, f, n=np.tile([0.0, 0.0, 1.0], (len(V), 1)))
    u0, v0, u1, v1 = A.uv(cell)
    m.uv = np.stack([u0 + (u1 - u0) * (V[:, 0] + half) / (2 * half), v0 + (v1 - v0) * (half - V[:, 1]) / (2 * half)], 1)
    if (m.face_normals()[:, 2] < 0).any():
        m.f = m.f[:, ::-1].copy()
    return m


# ================================================================================================ ground decal
def decal_mesh(R, z, A, cell, rings=5, seg=40, seed=0, wob=0.0):
    """A flat polar sheet of radius R at height z (face up) mapped planar onto swatch `cell` over [-R, R]^2."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    V = [np.array([[0.0, 0.0, z]])]
    for k in range(1, rings + 1):
        t = k / float(rings)
        rr = R * t * (1 + wob * (h1(np.arange(seg) + 17 * k, seed) - 0.5) * (k == rings))
        V.append(np.stack([rr * np.cos(a), rr * np.sin(a), np.full(seg, z)], 1))
    V = np.vstack(V)
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(V, np.array(f, np.int64), n=np.tile([0.0, 0.0, 1.0], (len(V), 1)))
    u0, v0, u1, v1 = A.uv(cell)
    m.uv = np.stack([u0 + (u1 - u0) * (V[:, 0] + R) / (2 * R), v0 + (v1 - v0) * (R - V[:, 1]) / (2 * R)], 1)
    return m


def tile_noise(X, Y, scale, octaves=3, seed=0, period=PLOT):
    """fbm noise that repeats every `period` units in x and y (the four shifted copies blended by position, then the
    contrast restored): a plot-filling pattern that continues seamlessly into a neighbouring copy of the model."""
    u = np.clip((X + period / 2) / period, 0, 1)
    v = np.clip((Y + period / 2) / period, 0, 1)

    def n(dx, dy):
        return tk.fbm(np.stack([(X + dx).ravel(), (Y + dy).ravel(), np.zeros(X.size)], 1), scale, octaves, seed).reshape(X.shape)
    w = [(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v]
    t = w[0] * n(0, 0) + w[1] * n(-period, 0) + w[2] * n(0, -period) + w[3] * n(-period, -period)
    k = np.sqrt(sum(x * x for x in w))
    return 0.5 + (t - 0.5) / k


def edge_profile(t, seed, period=PLOT):
    """A smooth periodic function of the position t along a plot edge, -1..1 (identical on opposite edges)."""
    rng = np.random.default_rng(seed)
    out = np.zeros_like(np.asarray(t, np.float64))
    amp = (0.55, 0.35, 0.22, 0.12)
    for k, a in enumerate(amp):
        out = out + a * np.sin(2 * np.pi * (k + 1) * np.asarray(t) / period + rng.uniform(0, 2 * np.pi))
    return np.clip(out / sum(amp) * 1.6, -1, 1)


def edge_mask(X, Y, seed, depth=26.0, cut=6.0, soft=14.0, half=PLOT / 2):
    """1 inside, 0 outside an indented square: along each edge the boundary moves in and out with edge_profile
    (identical on opposite edges, periodic), from flush with the plot edge (content meets the neighbour's) to about
    depth + cut units inside (a hole straddling the edge). Alone: a ragged, broken outline; with neighbours: one
    continuous area with irregular holes on the plot lines, never a grid of separate tiles."""
    mx = tk.smoothstep(0, soft, (half - np.abs(X)) + depth * edge_profile(Y, seed) - cut)
    my = tk.smoothstep(0, soft, (half - np.abs(Y)) + depth * edge_profile(X, seed + 1) - cut)
    return np.minimum(mx, my)               # min, not product: the plot corners are no deeper holes than the edges


def wrap_scatter(n, min_dist, seed, inside=None, half=PLOT / 2, tries=80):
    """Points (K,2) in the plot square, at least min_dist apart MEASURED ACROSS THE PLOT EDGES (wrap-around), so a
    neighbouring copy continues the pattern without crowding at the shared edge; inside(x, y) -> bool filter."""
    rng = np.random.default_rng(seed)
    pts = []
    for _ in range(n * tries):
        if len(pts) >= n:
            break
        q = rng.uniform(-half, half, 2)
        if inside is not None and not inside(q[0], q[1]):
            continue
        if pts:
            d = np.abs(np.array(pts) - q)
            d = np.minimum(d, 2 * half - d)
            if (np.hypot(d[:, 0], d[:, 1]) < min_dist).any():
                continue
        pts.append(q)
    return np.array(pts).reshape(-1, 2)


def decal_points(A, cell, R):
    """World (x, y) of every texel centre of swatch `cell` (inner rectangle) for a decal of radius R."""
    x, y, w, h, pad = A.rects[cell]
    iw, ih = w - 2 * pad, h - 2 * pad
    xs = -R + (np.arange(iw) + 0.5) / iw * 2 * R
    ys = R - (np.arange(ih) + 0.5) / ih * 2 * R
    X, Y = np.meshgrid(xs, ys)
    return X, Y


def seg_dist(X, Y, path):
    """Distance from points to a polyline (K,2)."""
    P = np.asarray(path, np.float64)
    d = np.full(X.shape, np.inf)
    for a, b in zip(P[:-1], P[1:]):
        ab = b - a
        L2 = max(ab @ ab, 1e-9)
        t = np.clip(((X - a[0]) * ab[0] + (Y - a[1]) * ab[1]) / L2, 0, 1)
        dx, dy = X - (a[0] + t * ab[0]), Y - (a[1] + t * ab[1])
        d = np.minimum(d, np.hypot(dx, dy))
    return d


def over(top_rgb, top_a, bot_rgb, bot_a):
    """Straight-alpha 'over' compositing of two layers (rgb (...,3), alpha (...))."""
    a = top_a + bot_a * (1 - top_a)
    c = (top_rgb * top_a[..., None] + bot_rgb * (bot_a * (1 - top_a))[..., None]) / np.maximum(a, 1e-6)[..., None]
    return c, a


def sun_shadow(solids, X, Y, z, res=320, extent=None):
    """Sun visibility (0..1) and an occlusion term at ground points (X, Y, z) from the solid meshes (HeightProbe:
    top-down heights, the game's sun from the east-south-east)."""
    m = mk.merge([mk.Mesh(s.v, s.f) for s in solids])
    if extent is None:
        R = max(np.abs(X).max(), np.abs(Y).max()) + 20
        extent = (-R, R, -R, R)
    probe = tk.HeightProbe(m, res=res, extent=extent, ground=-50.0)
    P = np.stack([X.ravel(), Y.ravel(), np.full(X.size, z)], 1)
    N = np.tile([0.0, 0.0, 1.0], (len(P), 1))
    vis = probe.shadow(P, N, length=120.0, steps=40, soft=2.5).reshape(X.shape)
    ao = probe.ao(P, N, radius=9.0, dirs=12, steps=6, strength=1.0).reshape(X.shape)
    inside = (probe.height(X.ravel(), Y.ravel()).reshape(X.shape) > z + 0.5)
    return vis, ao, inside


# ================================================================================================ output and review
def finish(name, B, A, parts_spec, terrains=('green_mars', 'green_moon'), notes=''):
    """parts_spec: [(part, kind, kwargs)] in draw order; one shared texture <name>.dds (DXT5 when the atlas has
    alpha below 1, else DXT1)."""
    tex = name + '.dds'
    fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    parts = []
    for part, kind, kw in parts_spec:
        if part not in B.P:
            continue
        m = B.mesh(part)
        parts.append(nifkit.Part(part, m, tex, kind=kind, **kw))
    print('triangles per part:', B.tris(), 'total', sum(B.tris().values()))
    return landmark.finish(name, parts, {tex: (A.img if fmt == 'dxt5' else A.img[..., :3], fmt)}, terrain=list(terrains),
                           refs=(), notes=notes)


def quick(name, B, A, parts_spec, terrain='green_mars', dist=260.0, nine=True, target_z=6.0):
    """Iteration helper: write out/<name>/<name>.nif + .dds (nifkit.write re-reads and checks them) and ONE sheet
    out/<name>/quick.png: an oblique close-up and (nine=True) the 3 x 3 block at game zoom enlarged x2."""
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    tex = name + '.dds'
    fmt = 'dxt5' if (A.img[..., 3] < 0.999).any() else 'dxt1'
    tk.save(A.img if fmt == 'dxt5' else A.img[..., :3], os.path.join(d, tex), fmt)
    parts = [nifkit.Part(p, B.mesh(p), tex, kind=k, **kw) for p, k, kw in parts_spec if p in B.P]
    nif = os.path.join(d, name + '.nif')
    nifkit.write(nif, parts)
    print('quick: triangles per part', B.tris(), 'total', sum(B.tris().values()))
    ss = 2
    m = preview.Model(nif, 1.0)
    cam = preview.oblique(target=(0, 0, target_z), dist=dist, pitch=45, W=900 * ss, H=620 * ss, fov=40)
    tiles = [('%s close-up on %s' % (name, terrain), _render([m], cam, terrain, ss))]
    if nine:
        ms = [preview.Model(nif, 1.0, (dx, dy, 0.0)) for dy in (-PLOT, 0.0, PLOT) for dx in (-PLOT, 0.0, PLOT)]
        cam = _game_cam(ss)
        b = _render(ms, cam, terrain, ss, grid=False)
        b = b.crop((b.width // 2 - 225, b.height // 2 - 140, b.width // 2 + 225, b.height // 2 + 140)).resize((900, 560), Image.LANCZOS)
        tiles.append(('3 x 3 at game zoom, enlarged x2', b))
    out = _sheet(os.path.join(d, 'quick.png'), tiles)
    print(out)
    return out


def live_model(key, offset=(0.0, 0.0, 0.0)):
    rel, sc, _ = LIVE_MODELS[key]
    p = os.path.join(LIVE, rel)
    m = preview.Model(p, sc, offset, label=key)
    # the untextured pick sphere is never drawn; shapes whose texture we did not extract are left out (not magenta)
    m.shapes = [s for s in m.shapes if s['tex_name'] and nifkit.find_texture(p, s['tex_name']) is not None]
    return m


def _game_cam(ss, W=640, H=420, target=(0.0, 0.0, 0.0), px=120.0):
    dist = 1700.0
    cam = None
    for _ in range(3):
        cam = preview.oblique(target=target, dist=dist, pitch=50, W=W * ss, H=H * ss, fov=40)
        p = cam.project(np.array([[target[0] - PLOT / 2, target[1], target[2]], [target[0] + PLOT / 2, target[1], target[2]]]))
        dist *= (abs(p[0][1] - p[0][0]) / ss) / px
    return cam


def _render(models, cam, terrain, ss, grid=True):
    return preview._to_im(preview._downsample(preview.render(models, cam, terrain, grid=grid), ss))


def review(name, terrain='green_mars', water=False, extra=None):
    """out/<name>/review/: nine.png (3 x 3 copies: oblique + game zoom x2), live.png (game zoom x2 between live
    models), rough.png (land only: uneven ground drop 0 / 6 and relief 8 / 16)."""
    d = os.path.join(OUT, name)
    rd = os.path.join(d, 'review')
    os.makedirs(rd, exist_ok=True)
    nif = os.path.join(d, name + '.nif')
    ss = 2
    outs = []
    # ---- nine copies
    nine = [preview.Model(nif, 1.0, (dx, dy, 0.0)) for dy in (-PLOT, 0.0, PLOT) for dx in (-PLOT, 0.0, PLOT)]
    cam = preview.oblique(target=(0, 0, 10.0), dist=820, pitch=50, W=760 * ss, H=560 * ss, fov=40)
    a = _render(nine, cam, terrain, ss)
    cam = _game_cam(ss)
    b = _render(nine, cam, terrain, ss, grid=False)
    b = b.crop((b.width // 2 - 230, b.height // 2 - 150, b.width // 2 + 230, b.height // 2 + 140)).resize((920, 580), Image.LANCZOS)
    outs.append(_sheet(os.path.join(rd, 'nine.png'), [('%s: 3 x 3 copies on %s, oblique' % (name, terrain), a),
                                                     ('game zoom (plot ~120 px), no plot lines, enlarged x2', b)]))
    # ---- beside live improvements (west / east), game zoom
    keys = ('fishing_boats', 'nets') if water else ('hamlet', 'farm')
    ms = [preview.Model(nif, 1.0)] + [live_model(k, (dx, 0, 0)) for k, dx in zip(keys, (-PLOT, PLOT))]
    if extra:
        ms += extra
    cam = _game_cam(ss)
    c = _render(ms, cam, terrain, ss)
    c = c.crop((c.width // 2 - 230, c.height // 2 - 110, c.width // 2 + 230, c.height // 2 + 90)).resize((920, 400), Image.LANCZOS)
    cam = preview.oblique(target=(0, 0, 8.0), dist=700, pitch=45, W=760 * ss, H=420 * ss, fov=40)
    e = _render(ms, cam, terrain, ss)
    outs.append(_sheet(os.path.join(rd, 'live.png'), [('game zoom x2: west %s, centre %s, east %s (live models at their art-define scale)' % (keys[0], name, keys[1]), c),
                                                     ('oblique close-up of the same row', e)]))
    # ---- rough ground (land)
    if not water:
        tiles = []
        for relief, drop in ((8, 0), (16, 0), (16, 6)):
            tm = preview.with_rough([preview.Model(nif, 1.0)], terrain, relief, drop=drop)
            cam = preview.oblique(target=(0, 0, 8.0), dist=330, pitch=40, W=520 * ss, H=380 * ss, fov=40)
            tiles.append(('rough relief %d, drop %d' % (relief, drop), _render(tm, cam, terrain, ss)))
            cam = preview.oblique(target=(0, 0, 4.0), dist=250, pitch=14, yaw=35, W=520 * ss, H=300 * ss, fov=40)
            tiles.append(('low side view (yaw 35, pitch 14), relief %d drop %d' % (relief, drop), _render(tm, cam, terrain, ss)))
        outs.append(_sheet(os.path.join(rd, 'rough.png'), tiles, cols=2))
    print('\n'.join(outs))
    return outs


def _sheet(path, tiles, cols=1):
    W = max(t[1].width for t in tiles)
    H = max(t[1].height for t in tiles)
    rows = (len(tiles) + cols - 1) // cols
    im = Image.new('RGB', (cols * (W + 8) + 8, rows * (H + 24) + 8), (30, 32, 36))
    dr = ImageDraw.Draw(im)
    for k, (label, t) in enumerate(tiles):
        x, y = 8 + (k % cols) * (W + 8), 8 + (k // cols) * (H + 24)
        dr.text((x, y), label, fill=(225, 225, 225))
        im.paste(t, (x, y + 16))
    im.save(path)
    return path


def stage(name, batch):
    """Verify the model's files in out/<name>/, copy them (nif + its .dds textures, no png / button / report) to
    staging/<batch>/Assets/art/Terrain/Horizons/<name>/, verify the COPY and compare the bytes."""
    d = os.path.join(OUT, name)
    files = [name + '.nif'] + sorted(f for f in os.listdir(d) if f.endswith('.dds') and not f.endswith('_button.dds'))
    rep, ok = [], True
    for f in files:
        r = _check(os.path.join(d, f))
        ok &= r is True
        rep.append('source %s: %s' % (f, 'verified' if r is True else 'PROBLEM %s' % r))
    if not ok:
        print('\n'.join(rep))
        raise SystemExit('not staged: the source does not verify')
    dst = os.path.join(STAGING, batch, 'Assets', 'art', 'Terrain', 'Horizons', name)
    os.makedirs(dst, exist_ok=True)
    for f in files:
        shutil.copyfile(os.path.join(d, f), os.path.join(dst, f))
    for f in files:
        p = os.path.join(dst, f)
        r = _check(p)
        same = open(p, 'rb').read() == open(os.path.join(d, f), 'rb').read()
        ok &= (r is True) and same
        rep.append('staged %s: %s, identical bytes %s' % (os.path.relpath(p, HZ), 'verified' if r is True else 'PROBLEM %s' % r, same))
    extra = sorted(set(os.listdir(dst)) - set(files))
    if extra:
        rep.append('NOTE: other files in the staged folder: %s' % extra)
    print('\n'.join(rep))
    if not ok:
        raise SystemExit('staged copy does not verify')
    return rep


def _check(p):
    """True if nifkit.verify / texkit.verify_dds pass (they raise AssertionError with the problems), else the text."""
    try:
        if p.lower().endswith('.nif'):
            nifkit.verify(p)
        else:
            tk.verify_dds(p)
        return True
    except AssertionError as e:
        return str(e)
