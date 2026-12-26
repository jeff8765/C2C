# -*- coding: utf-8 -*-
"""Grand Canyon: a winding gorge cut into a striped mesa plateau.

One heightfield (52 x 52, skirted) fills the plot: a plateau 44 units high with stepped outer slopes; the Colorado's
canyon winds west to east through it with terraced walls, two side canyons, and an inner gorge with the river.
Colours follow the real rock column from rim to river: Kaibab limestone (pale grey-cream, the rim), Toroweap, the
Coconino sandstone (the pale band below the rim), Hermit shale and Supai group (red slopes and ledges), the Redwall
limestone (a tall red-stained cliff), Bright Angel shale (grey-green platform), Tapeats sandstone, Vishnu schist
(dark) in the inner gorge; pines on the rim plateau.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_grand_canyon'
TOP = 44.0          # rim height (model units; Everest's model peaks at 114, Kilimanjaro 57, Uluru 17)
SIZE = 172.0        # footprint, the plot is 180


def _p(X, Y):
    return np.c_[np.ravel(X), np.ravel(Y), np.zeros(np.size(X))]


def canyon_distance(X, Y):
    """Distance (model units) from the nearest canyon floor: the main gorge west to east plus two side canyons."""
    X, Y = np.asarray(X, np.float64), np.asarray(Y, np.float64)
    cl = 13 * np.sin(X / 38.0 + 0.6) + 6 * np.sin(X / 15.0 + 2.0)           # the river's centre line
    d = np.abs(Y - cl)
    for x0, sgn in ((-38.0, 1), (40.0, -1)):                                 # side canyons from the north / south rim
        reach = sgn * (Y - cl)
        bx = x0 + 9 * np.sin(reach / 16.0) - sgn * 0.25 * reach
        ds = np.hypot(X - bx, np.clip(reach - 34, 0, None)) * 2.1 + 9
        d = np.minimum(d, np.where(reach > 0, ds, 1e9))
    return d + (tk.fbm(_p(X, Y), 1 / 22.0, 3, 11).reshape(X.shape) - 0.5) * 6


def outline(X, Y):
    """1 on the plateau, falling to 0 at its ragged outer edge (a rounded, eroded block filling most of the plot)."""
    a = np.arctan2(Y, X)
    r = np.hypot(X, Y)
    n = tk.fbm(_p(np.cos(a) * 3, np.sin(a) * 3), 1.0, 3, 17).reshape(np.shape(X))
    # superellipse radius: square-ish but with rounded, eroded corners
    sq = (np.abs(X) ** 4 + np.abs(Y) ** 4) ** 0.25
    rr = 0.55 * sq + 0.45 * r
    edge = 70 + (n - 0.5) * 16
    return np.clip((edge + 14 - rr) / 22.0, 0, 1)


def canyon_heights(X, Y):
    d = canyon_distance(X, Y)
    # wall profile: inner gorge, Tonto platform, then the stepped walls up to the rim (about 60 units rim to rim)
    prof = np.interp(d, [0, 4, 8, 15, 21, 26, 31, 37, 43, 50], [2.5, 3.5, 10, 12, 15, 24, 28, 37, 41, TOP])
    prof = mk.terrace(prof, 4.5, 0.55) * 0.55 + prof * 0.45
    # the plateau's own outer slopes: stepped like the canyon walls, down to the ground
    o = outline(X, Y)
    plateau = mk.terrace(TOP * o, 7.5, 0.55)
    h = np.minimum(prof, plateau)
    h += (tk.fbm(_p(X, Y), 1 / 9.0, 3, 4).reshape(X.shape) - 0.5) * 1.4 * (h > 6)
    # everything off the plateau (and the canyon floor where it leaves the plateau) sinks 4 units below the
    # ground: the terrain hides it, so no square apron shows around the landmark
    h = np.where(plateau < 3.0, -4.0, h)
    return h


# rock column, bottom to top: (top of the layer in model units, colour)
COLUMN = [(4.0, '#3c3838'),     # Vishnu schist, inner gorge
          (7.5, '#5a4a3e'),     # Tapeats sandstone
          (13.0, '#8a8c74'),    # Bright Angel shale / Tonto platform, grey-green
          (16.0, '#9a7a5e'),    # Muav limestone
          (24.0, '#a8553a'),    # Redwall limestone (red-stained cliff)
          (31.0, '#b4613f'),    # Supai group, red ledges
          (35.0, '#c0714c'),    # Hermit shale, red slope
          (38.5, '#e3d2ad'),    # Coconino sandstone, the pale band
          (41.0, '#c9a77f'),    # Toroweap
          (99.0, '#d6cdb6')]    # Kaibab limestone, rim


def shader(S):
    P, N = S['P'], S['N']
    z = P[:, 2] + (tk.fbm(P, 1 / 30.0, 2, 3) - 0.5) * 2.2         # wavy contacts
    tops = np.array([c[0] for c in COLUMN])
    cols = np.array([tk.C(c[1]) for c in COLUMN])
    k = np.searchsorted(tops, z)
    col = cols[np.clip(k, 0, len(cols) - 1)]
    # fine bedding and weathering streaks
    bed = 0.5 + 0.5 * np.sin(z * 2.6 + 3 * tk.fbm(P, 1 / 18.0, 2, 8))
    col = col * (0.9 + 0.12 * bed)[:, None]
    col = col * (0.88 + 0.24 * tk.fbm(P, 1 / 6.0, 3, 21))[:, None]
    flat = N[:, 2]
    d = canyon_distance(P[:, 0], P[:, 1])
    # plateau top: Kaibab limestone under pinyon-juniper and ponderosa forest
    top = (P[:, 2] > TOP - 4) & (flat > 0.75)
    forest = tk.smoothstep(0.3, 0.6, tk.fbm(P, 1 / 30.0, 3, 42))
    pines = (tk.fbm(P, 1 / 3.0, 2, 41) > 0.55).astype(float)
    ground = tk.mix(col, tk.C('#9a9474'), 0.55)
    ground = tk.mix(ground, tk.C('#4c5a36'), (0.35 + 0.5 * forest)[:, None] * 0.8)
    ground = tk.mix(ground, tk.C('#2f4026'), (pines * forest)[:, None] * 0.8)
    col[top] = ground[top]
    # talus: flatter ledges inside the canyon catch reddish debris
    ledge = (flat > 0.75) & (P[:, 2] < TOP - 4) & (P[:, 2] > 8) & (d < 46)
    col[ledge] = tk.mix(col[ledge], tk.C('#b07a55'), 0.35)
    # the Colorado in the bottom of the gorge (inside the canyon only)
    river = tk.smoothstep(3.6, 2.2, d) * (flat > 0.6)
    col = tk.mix(col, tk.C('#4f6f55'), river)
    ao = PROBE.ao(P, N, radius=30, dirs=10, steps=8, strength=0.9)
    col = col * (0.55 + 0.45 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    X, Y = mk.field(52, 52, SIZE)
    H = canyon_heights(X, Y)
    m = mk.heightfield(H, SIZE, skirt=4.0, uv=False)
    m.crease_normals(55.0)
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    part = nifkit.Part('grand_canyon', m, NAME + '.dds', kind='opaque')
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    return landmark.finish(NAME, [part], {NAME + '.dds': (img, 'dxt1')}, terrain='desert', refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
