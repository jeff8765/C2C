# -*- coding: utf-8 -*-
"""Caloris Basin: Mercury's great multi-ring impact basin.

Brief (staging/AS/art_AS.tsv): a ring of knobby, broken hills close to the plot's edge (about 25 percent of the game
mountain), a faint second ring of low ridges just inside, a smooth pale plain filling most of the plot, a few wrinkle
ridges snaking across it, and in the very centre a small crater from which twenty-odd thin dark troughs radiate
half-way to the rim like the legs of a spider (Pantheon Fossae). Plain warm light tan (MESSENGER's enhanced colour
makes it pale orange), rim hills darker grey-brown with a few dark bluish low-reflectance spots, troughs dark.

One opaque part (512 DXT1, planar uvs): a polar heightfield of 112 segments x 24 rings. The plain lies at +1 to +2
(it would really be a depression; here the hill ring around it is what makes it a basin), the second ring is a low
swell at r = 57, the main ring a band of separate knobs up to 24 units at r = 64-82 from a thresholded ridged noise,
the ring is about 30 separate knobby massifs (up to 24 units) standing on ground sunk to -4,
so the terrain shows between them. The troughs, the centre crater, the wrinkle ridges and the dark spots
are painted (they are a few units wide: geometry would cost thousands of triangles and not read better).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m4_common as cm  # noqa: E402

NAME = 'hz_nw_caloris'
TERRAIN = 'mercury'
SIZE = 178.0
RR = 73.0           # centre line of the main ring
RW = 9.0            # its half-width
R2 = 57.0           # the faint inner ring
REND = 89.0
HILL = 24.0

rng = np.random.default_rng(11)
TROUGHS = np.sort(rng.uniform(0, 2 * np.pi, 26))
TLEN = rng.uniform(22, 40, 26)


# the main ring: separate massifs (angle, radius, footprint radius, height), a broken ring with gaps
_k = []
_a = 0.0
while _a < 2 * np.pi - 0.15:
    _w = rng.uniform(9.0, 15.0)
    _k.append((_a, RR + rng.uniform(-5, 5), _w, rng.uniform(9, HILL)))
    _a += (_w * rng.uniform(0.95, 1.5)) / RR
KNOBS = _k


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    wob = 2.0 * np.sin(3 * a + 0.7) + 1.5 * np.cos(5 * a + 1.9)
    rr = r - wob
    # the plain: a disc at +1.2..1.7 that drops under the terrain just inside the ring
    plain = 1.2 + 0.5 * cm.fbm2(X, Y, 1 / 20.0, 2, 3)
    plain += 2.5 * np.exp(-((rr - R2) / 3.5) ** 2) * (0.4 + 0.9 * cm.fbm2(X, Y, 1 / 12.0, 2, 8))   # faint 2nd ring
    edge = tk.smoothstep(RR - 12, RR - 4, rr)
    h = plain * (1 - edge) + (-4.0) * edge
    # the massifs, each a knobbly mound rising from below the ground
    n = cm.fbm2(X, Y, 1 / 7.0, 3, 6)
    for a0, r0, w, hh in KNOBS:
        cx, cy = r0 * np.cos(a0), r0 * np.sin(a0)
        d = np.hypot(X - cx, (Y - cy)) / w
        bump = np.clip(1 - d * d, 0, None) ** 0.8
        h = np.maximum(h, -4.0 + (hh + 4.0) * bump * (0.7 + 0.6 * n))
    # a low, lumpy base joining the massifs into a ring (with a few saddles left open)
    base = 11.0 * np.exp(-((rr - RR) / 7.5) ** 2) * np.clip(0.3 + 1.1 * cm.fbm2(X, Y, 1 / 16.0, 2, 17) - 0.25, 0, 1)
    h = np.maximum(h, -4.0 + base * 1.35)
    # small hills scattered in the gaps and just outside
    h = np.maximum(h, -4.0 + 9.0 * np.clip((cm.fbm2(X, Y, 1 / 6.0, 2, 44) - 0.62) / 0.2, 0, 1)
                   * np.exp(-((rr - RR) / 12.0) ** 2))
    return np.where(r > REND - 2, np.minimum(h, -4.0 + 0 * h), h)


def trough_mask(x, y):
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    m = np.zeros(len(x))
    for a0, L in zip(TROUGHS, TLEN):
        da = np.angle(np.exp(1j * (a - a0)))
        d = np.abs(da) * r                                             # distance from the trough line, in units
        w = 0.8 + 0.02 * r
        m = np.maximum(m, np.exp(-(d / w) ** 2) * tk.smoothstep(4.0, 7.0, r) * tk.smoothstep(L, L - 8, r))
    return m


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    n1 = tk.fbm(P, 1 / 5.0, 3, 11)
    n2 = tk.fbm(P, 1 / 22.0, 3, 12)
    # plain: warm pale tan-orange, faintly mottled
    plain = tk.mix(np.tile(tk.C('#c0a07a'), (len(P), 1)), tk.C('#d4b893'), n2)
    plain = plain * (0.94 + 0.12 * n1)[:, None]
    # wrinkle ridges: thin sinuous lines, lit on the east side, shadowed on the west
    wr = tk.fbm(P * np.array([1.0, 0.45, 1.0]), 1 / 18.0, 3, 21)
    line = np.exp(-((wr - 0.5) / 0.012) ** 2) * tk.smoothstep(R2 - 4, R2 - 14, r) * tk.smoothstep(12, 18, r)
    plain = tk.mix(plain, tk.C('#e2cba8'), line * 0.55)
    # the central crater and the spider's troughs
    tr = trough_mask(x, y)
    plain = tk.mix(plain, tk.C('#4a4038'), tr * 0.9)
    cc = np.exp(-(r / 4.2) ** 4)
    plain = tk.mix(plain, tk.C('#3a332d'), cc * 0.9)
    plain = tk.mix(plain, tk.C('#e8d6b8'), np.exp(-((r - 5.0) / 1.0) ** 2) * 0.7)         # its bright rim
    # hills: grey-brown, darker on steep sides, with dark bluish low-reflectance spots
    hills = tk.mix(np.tile(tk.C('#857a6c'), (len(P), 1)), tk.C('#a0968a'), n1)
    spots = tk.smoothstep(0.62, 0.72, tk.fbm(P, 1 / 14.0, 2, 33))
    hills = tk.mix(hills, tk.C('#4b4d57'), spots * 0.8)
    hilly = tk.smoothstep(2.5, 7.0, z) * (r > R2 + 4)
    col = tk.mix(plain, hills, hilly)
    # outer apron: Mercury's own crust, melting into the terrain colour
    low = tk.smoothstep(2.5, -2.0, z) * (r > RR - 14)
    col = tk.mix(col, cm.terrain_rgb(TERRAIN) * 0.8, low)
    # small craters everywhere
    sh, rim = cm.craterlets(P, n=40, rmin=1.2, rmax=4.0, extent=86, seed=9,
                            avoid=lambda cx, cy: np.hypot(cx, cy) < 42 or np.hypot(cx, cy) > 86)
    col = col * (1 + 0.5 * sh)[:, None] + 0.1 * rim[:, None]
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.9)
    col = col * (0.6 + 0.4 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    radii = cm.graded_radii([(0, 50, 8), (50, 86, 15), (86, REND, 1)])
    m = cm.polar_mesh(radii, 112, heights, skirt=3.0)
    m.crease_normals(60.0)
    cm.planar(m, SIZE)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m))
    # rough-ground rule 2026-11-13: the rim massifs' outer foot slopes outward and down to -34 (was -7 at r 86)
    m = cm.slope_rim_ragged(m, 74.0, amp=4.0)
    parts = [nifkit.Part('basin', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=62, frame=0.92, target_z=3.0, contrast=1.25)
    cm.notes(NAME,
             'the rim massifs (24 units: the real Caloris Montes are 2 km high on a 1,550 km basin), the plain colour (MESSENGER enhanced colour) and the width and darkness of the Pantheon Fossae troughs',
             'the plain sits 1-2 units above the terrain instead of below it; the outer ejecta (Van Eyck formation) and the second, outer ring are left out; troughs and wrinkle ridges are paint, not relief',
             'whether the spider of dark lines survives the game\'s texture filtering at the real zoom, and whether the pale-lavender Mercury terrain makes the warm plain look like a foreign patch')


if __name__ == '__main__':
    build()
