# -*- coding: utf-8 -*-
"""k_ground - ground cover of the terraformed worlds (features FEATURE_HZ_* of round 12: folders hz_ft_mars, hz_ft_moon, hz_ft_venus).

    T = Field(NAME, seed)           a Tile (see patch.py) of 216 x 216 units: larger than the plot, so that the ragged patches of
                                    neighbouring plots grow into one another; nothing in it has to repeat
    a = T.cover(r, wobble, ...)     ragged round-square outline with bays and islands of its own (blended covers)
    a = T.piece(...)                piece of a jigsaw puzzle: fits every other piece on all four sides, yet has a wavy outline (cut covers)
    parts, tex = T.done(col, a, F, B, cut=False)
    show(OUT.png, [(parts, tex), ...], terrain)    the three varieties alone and as a block of 3 x 3 plots
    save(folder, {name: (parts, tex)})             all models of one folder -> out_v2/<folder>/, verified

What the engine wants (tried out in the game in round 12 and written down in scenes/_r12_ft_common.py):
  * such a feature may lie on hundreds of plots, under improvements and beside cities: flat, cheap (at most about 450 triangles);
  * THE ENGINE LIFTS FEATURES BY 6 UNITS: the origin of a feature lies 6 units above the ground in the middle of the plot (5.8 measured at
    sea; on land 6.0 +- 0.3, 2026-12-23, by the harvester of the Open Sky Fields that stuck out of a cover), that of improvements,
    resources and units on the ground. Covers drawn at z 2.2 therefore lay 8 units high: solar arrays were buried, units stood in them up
    to the knees. All heights here are given above the GROUND and turned into model heights by LIFT;
  * flat plots rise at most 2.0 above their middle (7 tiles of the game measured), the pictures of the improvements lie at 2.5, solar
    panels at 3.8: a cover belongs at 2.2 to 2.8 above the ground. Blended covers have their centre a little further north, so the engine
    draws them first and the improvement over them;
  * on TERRAIN_VENUS the engine paints the ground over everything that is BLENDED. There the cover is alpha-tested without
    blending (kind 'cutout_nb'): done(..., cut=True) makes a crisp, gritty edge for that;
  * such a cover WRITES DEPTH and hides whatever lies lower. Each variety has its own height, because neighbours overlap and would flicker
    at one height: Field(..., z=CUT_Z[v], north=0.0).
"""
import os
import re

import numpy as np

import meshkit as mk      # noqa: F401
import nifkit
import sculpt as sc
import texkit as tk
import trees_v2
from patch import Tile, Paint, face_light, UP, PLOT             # noqa: F401
from patch import Build as _Build
from sculpt import lerp, ramp, sstep, tint, C                   # noqa: F401

NORTH = 7.0                 # units by which the cover is shifted north (drawing order, see above)
LIFT = 6.0                  # the engine draws features that much higher than improvements, resources and units (see above)
Z = 2.3 - LIFT              # blended covers (Mars, Moon): 2.3 above the ground
CUT_Z = tuple(h - LIFT for h in (2.2, 2.5, 2.8))        # alpha-tested covers (Venus), by variety


class Build(_Build):
    """patch.Build whose texture is shared by the varieties of a feature (paint its cells with the same seeds every time)"""

    def finish(self, parts, tex, name='buildings'):
        keep = self.T.name
        self.T.name = base(keep)
        try:
            _Build.finish(self, parts, tex, name)
        finally:
            self.T.name = keep


def base(name):
    return re.sub(r'_v\d$', '', name)


def plants(name, kinds, seed, v, **k):
    """trees_v2.Foliage with one texture for all varieties"""
    F = trees_v2.Foliage(base(name), kinds, seed, **k)
    F.rng = np.random.default_rng(seed * 31 + v)
    return F


class Field(Tile):
    def __init__(self, name, seed=1, n=512, half=108.0, z=Z, north=NORTH):
        Tile.__init__(self, name, seed, n, half)
        self.z, self.north = z, north
        self.Y = self.Y + north

    def at(self, field, x, y):
        return Tile.at(self, field, x, y - self.north)

    def cover(self, r=100.0, wobble=0.13, soft=16.0, grit=11.0, seed=0, p=5.0, gaps=0.0, period=52.0):
        """0..1: a round square with a ragged edge; gaps (0..1) = how much of the inside is left open, in patches of `period` units."""
        a = np.arctan2(self.Y, self.X)
        q = (np.abs(self.X) ** p + np.abs(self.Y) ** p) ** (1 / p)
        rr = r * (1 + wobble * sc.fbm(np.cos(a) * 1.9, np.sin(a) * 1.9, 1.0, 4, self.seed * 7 + seed))
        d = rr - q + grit * self.noise(11, 4, 71 + seed)
        if gaps:
            g = self.noise(period, 4, 73 + seed)                                       # -1..1
            d = np.minimum(d, (g - (gaps * 1.3 - 0.75)) * 40.0 + 4.0 * self.noise(9, 4, 74 + seed))
        e = np.maximum(np.abs(self.X), np.abs(self.Y - self.north))
        return sstep(0, soft, d) * sstep(self.half - 0.5, self.half - 5, e)

    def outline(self, amp=9.0, over=8.0, bulge=12.0, seed=0):
        """Units inside (+) or outside (-) a jigsaw piece. The right side of the plot is the line x = 90 + f(y), the left side x = -90 + f(y),
        upper and lower side y = +-90 + g(x), with f and g repeating every plot and the same for ALL pieces: so any piece closes up with
        any neighbour, while the outline has bays and tongues of `amp` units. `over` = overlap; `bulge` = tongues of this piece alone,
        which lie over (or under) the neighbour: overlapping plates need different heights (k_inlay.py: one slope for all plates).
        With over=3 the bright ground of Venus looked through the seams in crumbs (0.1 to 0.8 % of the area, 2026-12-24)."""
        w = 2 * np.pi / PLOT

        def wave(t, ph):
            s = sum(q * np.sin(k * w * t + p) for k, q, p in zip((1, 2, 3, 5, 8), (0.50, 0.62, 0.50, 0.30, 0.16), ph))
            return s / 1.55
        f, g = amp * wave(self.Y, (0.6, 2.1, 4.4, 1.2, 5.0)), amp * wave(self.X, (3.9, 0.3, 2.6, 5.5, 1.7))
        out = []
        for t, h, sd in ((self.X, f, 61), (self.Y, g, 63)):
            room = np.maximum(self.half - 5.0 - PLOT / 2 - over - np.sign(t) * h, 0)                     # the plate ends there
            own = np.minimum(bulge * np.clip(1.8 * self.noise(46, 3, sd + seed), 0, 1), room)
            out.append(PLOT / 2 + over + own - np.abs(t - h))
        return np.minimum(out[0], out[1])

    def corners(self, d, free=3.2, way=13.0, least=2.8, seed=0):
        """The narrowest and the widest fringe (what lies over the edge of the plot), in units; d = outline() with its grain.
        Widest: it steps back at the corners. A road that crosses a corner belongs to two plots; the other two do not know of it, and their fringe
        would hide the piece that the engine draws beside a cover. `way` = room for the road.
        Narrowest: `least` everywhere. Without it the ground looked through in brown crumbs where four snowfields meet (run v3road2).
        The grain only adds to both, and the edge is steep there, so that the grit of done() has little to gnaw at."""
        steep = 2.5
        a, b = np.abs(self.X), np.abs(self.Y)
        over, along = np.maximum(a, b) - PLOT / 2, PLOT / 2 - np.minimum(a, b)                  # units over the edge, units from the corner
        grain = 3.4 * np.clip(0.5 + 0.9 * self.noise(8, 3, 77 + seed), 0, 1)                    # wavy everywhere: no straight piece
        grain = grain * (0.5 + 0.5 * sstep(way, 2 * way, along))                                # at the corner itself 5 units at most (k_inlay.reach)
        d = np.maximum(d, steep * (least - over + grain))
        return np.where(over > 0, np.minimum(d, steep * (np.maximum(free, along - way) - over + grain)), d)

    def piece(self, soft=8.0, grit=7.0, seed=0, gaps=0.0, period=52.0, **k):
        """0..1 like cover(), with the outline of a jigsaw piece"""
        d = self.corners(self.outline(seed=seed, **k) + grit * self.noise(11, 4, 71 + seed), seed=seed)
        if gaps:
            g = self.noise(period, 4, 73 + seed)
            d = np.minimum(d, (g - (gaps * 1.3 - 0.75)) * 40.0 + 4.0 * self.noise(9, 4, 74 + seed))
        e = np.maximum(np.abs(self.X), np.abs(self.Y - self.north))
        return sstep(-soft / 2, soft / 2, d) * sstep(self.half - 0.5, self.half - 4, e)

    def done(self, col, alpha, F=None, B=None, cut=False, tex=512, dust=None, dusty=0.92, **k):
        if cut:                                             # a hard edge at 0.5: gritty, with islands, and dusted with the colour of the ground around
            g = 0.30 * self.noise(5, 3, 91) + 0.22 * self.noise(2.2, 2, 92) + 0.34 * self.noise(12, 4, 93)
            if dust is not None:
                q = sstep(1.0, 0.45, alpha + 0.5 * g * (1 - alpha))
                ground = tint(lerp(C(dust), C(dust) * 0.80, 0.5 + 0.8 * self.noise(9, 4, 94)), 1 + 0.20 * self.photo('sand', 36))
                col = lerp(col, ground, dusty * q)
                self.H = self.H * (1 - 0.8 * q)
                if k.get('emissive') is not None:
                    k['emissive'] = k['emissive'] * (1 - q)[..., None]
            alpha = np.clip(0.5 + (alpha - 0.5 + g * (1 - np.abs(2 * alpha - 1))) * 3.0, 0, 1)
            full = np.ones(alpha.shape)
            parts, textures = self.finish(col, full, F, B, z=self.z, tex=tex, **k)
            fn = self.name + '.dds'
            img = textures[fn][0]
            import cv2
            m = cv2.resize(alpha.astype(np.float32), (tex, tex), interpolation=cv2.INTER_AREA) if tex != self.n else alpha.astype(np.float32)
            img = np.concatenate([img[..., :3], m[..., None]], -1)
            img[[0, 1, -2, -1], :, 3] = 0
            img[:, [0, 1, -2, -1], 3] = 0
            textures[fn] = (img, 'dxt5')
            p = parts[0]
            keep = self._used(alpha, p)
            parts[0] = nifkit.Part('ground', mk.Mesh(p.v, p.f[keep], p.uv, np.tile(UP, (len(p.v), 1))), fn, kind='cutout_nb')
        else:
            parts, textures = self.finish(col, alpha, F, B, z=self.z, tex=tex, **k)
        parts[0].v = parts[0].v + np.array([0.0, self.north, 0.0])
        return parts, textures

    def _used(self, alpha, p):
        """triangles of the ground whose cell shows anything"""
        out = []
        for a, b, c in p.f:
            q = p.v[[a, b, c]]
            x0, x1, y0, y1 = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max()
            i0, i1 = int((self.half - y1) / self.dx), int((self.half - y0) / self.dx)
            j0, j1 = int((x0 + self.half) / self.dx), int((x1 + self.half) / self.dx)
            out.append(alpha[max(i0, 0):i1 + 1, max(j0, 0):j1 + 1].max() > 0.45)
        return np.array(out, bool)


def moved(parts, dx, dy, dz=0.0):
    import copy
    out = []
    for p in parts:
        q = copy.copy(p)
        q.v = np.asarray(p.v) + np.array([dx, dy, dz])
        out.append(q)
    return out


def show(out, models, terrain, zoom=1.0, block=True):
    """One row: every model alone; second row: nine plots with the three varieties mixed, larger."""
    import glview
    from PIL import Image
    pics = []
    for i, (parts, tex) in enumerate(models):
        q = out[:-4] + '_%d.png' % i
        glview.quick(moved(parts, 0, 0, LIFT), tex, [terrain], q, zoom=zoom, label='%d %d tris' % (i, sum(len(p.f) for p in parts)), compare=None)
        pics.append(Image.open(q).convert('RGB'))
        os.remove(q)
    if block:
        P, X, k = [], {}, 0
        for j in range(3):
            for i in range(3):
                parts, tex = models[(i + 2 * j + (j == 1)) % len(models)]
                P += moved(parts, (i - 1) * PLOT, (j - 1) * PLOT, LIFT)
                X.update(tex)
                k += 1
        q = out[:-4] + '_b.png'
        glview.quick(P, X, [terrain], q, zoom=0.36, label='nine plots, ' + terrain, compare=None)
        pics.append(Image.open(q).convert('RGB'))
        os.remove(q)
    w, h = max(p.width for p in pics), max(p.height for p in pics)
    cols = 2 if len(pics) > 1 else 1
    o = Image.new('RGB', (cols * w + (cols - 1) * 6, ((len(pics) + cols - 1) // cols) * (h + 6)), (18, 18, 20))
    for i, p in enumerate(pics):
        o.paste(p, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    o.save(out)
    print(out, o.size)


def save(folder, models, root=sc.OUT2, min_rgb=26.0):
    d = os.path.join(root, folder)
    os.makedirs(d, exist_ok=True)
    rep = []
    seen = {}
    for name in sorted(models):
        parts, tex = models[name]
        for fn, (img, fmt) in tex.items():
            if fn in seen:
                assert seen[fn] is img or np.array_equal(seen[fn], img), 'two different pictures named ' + fn
                continue
            seen[fn] = img
            r = tk.save(img, os.path.join(d, fn), fmt)
            v = tk.verify_dds(os.path.join(d, fn), min_rgb=min_rgb)
            rep.append('%-34s %d %s %.0f dB' % (fn, r['w'], fmt, v['psnr_rgb']))
    for name in sorted(models):
        q = nifkit.write(os.path.join(d, name + '.nif'), models[name][0])
        lo, hi = q['bounds']
        rep.append('%-34s %4d tris, x %.0f..%.0f y %.0f..%.0f z %.1f..%.1f' % (name, q['tris'], lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    want = {n + '.nif' for n in models} | set(seen)
    for f in os.listdir(d):
        if f.lower().endswith(('.nif', '.dds')) and f not in want:
            os.remove(os.path.join(d, f))
    for name in sorted(models):
        nifkit.verify(os.path.join(d, name + '.nif'))
    with open(os.path.join(d, 'report.txt'), 'w') as f:
        f.write('\n'.join(rep) + '\n')
    print('\n'.join(rep))


def main(folder, features, varieties=3):
    """python scenes_v2/<folder>.py KEY [t=TERRAIN] pic=OUT.png     three varieties of one feature
       python scenes_v2/<folder>.py save                            all of them -> out_v2/<folder>/
    features = {key: (nif base name, terrain for pictures, build(name, variety)[, number of varieties])}"""
    import sys
    import time
    a = sys.argv[1:]
    o = dict(x.split('=', 1) for x in a if '=' in x)
    name = lambda base, v: base if v == 0 else '%s_v%d' % (base, v)
    if 'save' in a:
        models = {}
        for key, (base, terrain, build, *n) in features.items():
            for v in range(n[0] if n else varieties):
                models[name(base, v)] = build(name(base, v), v)
        save(folder, models)
        return
    for key in [x for x in a if x in features]:
        base, terrain, build, *n = features[key]
        t0 = time.time()
        only = [int(x) for x in o['v'].split(',')] if 'v' in o else range(n[0] if n else varieties)
        M = [build(name(base, v), v) for v in only]
        show(o.get('pic', os.path.join(sc.OUT2, '_pics', base + '.png')), M, o.get('t', terrain))
        print('%s: %.0f s' % (key, time.time() - t0))
