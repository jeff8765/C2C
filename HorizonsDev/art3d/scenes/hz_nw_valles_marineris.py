# -*- coding: utf-8 -*-
"""Valles Marineris: the canyon system of Mars, 4,000 km long and up to 7 km deep.

Brief (staging/AS/art_AS.tsv): a main trench across the plot from west to east, one or two narrower parallel
chasms, the western end fraying into a maze of short intersecting troughs (Noctis Labyrinthus); steep spurred walls
with horizontal layers; landslide fans on the floor; a pale flat-topped mesa in the middle of the floor; a darker
floor with dune patches; faint morning haze lying in the canyon.

Version 2 (after the review of 2026-11-13: version 1 was a 19-unit plateau slab with a square outline that glared on
the grey MARTIAN_ROCKY terrain; that output is backed up outside the out folder). There is NO slab now: the plot's
surface stays the terrain. A model cannot dig, so the only relief is the canyon's own RIMS and WALLS:
three long, irregular troughs (main trench, a narrower parallel chasm to the north, a short one to the south-east)
and the western maze, each defined by a distance field. Across a trough: a floor 2.5 above the ground (painted dark,
dunes, shaded), steep layered walls up to a rim crest 5-12 units high (it rises and dips along the canyon), then the rim's outer flank, concave, falling over
18-30 units to -12 and on to -34 (rough-ground rule: no cut edge where the game's ground is lower) - so the outline follows the troughs,
never a square, and the terrain itself shows between them.
The rims' narrow outer flanks are painted a dark talus brown chosen against the three Mars terrains' real means
(rocky 82 79 75, barren 154 48 0, desert 159 101 23): darker than all three, so on every one it reads as the shaded
flank of a rim rather than as a patch of foreign ground. The depth is paint plus shading: dark floor, ambient occlusion
and the game sun's shadow baked from the rims.
Part 1 'canyon' (opaque, 512 DXT1, box_unwrap): heightfield 64 x 64 over 176 units, everything sunk dropped.
Part 2 'haze' (blend, 256 DXT5): a patchy morning-mist sheet 3 units above the trough floors only.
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

NAME = 'hz_nw_valles_marineris'
TERRAINS = ['martian_rocky', 'martian_barren', 'martian_desert']
SIZE = 176.0
FLOOR = 2.5                       # review rule: flat surfaces at z >= 2.5 (flat plots rise up to 2 above the centre)
DUST = '#5c4a3e'                  # dark rock-and-dust talus: reads as the rims' shaded flanks on grey, red and ochre                  # neutral dusty grey-brown between the three Mars terrains
MESA = (12.0, -7.0, 10.0, 5.0, 6.0)        # x, y, half-length, half-width, height
FANS = [(-20.0, 6.0, -1), (40.0, 5.0, -1), (-4.0, -18.0, 1)]   # wall foot, side (-1: from the north wall)

# troughs: polylines (x, y) with a half-width per vertex
TROUGHS = [
    [(-46, -2, 7.0), (-28, -6, 11.0), (-2, -4, 13.5), (24, -8, 12.5), (48, -4, 10.0), (64, -7, 6.0), (72, -6, 2.5)],
    [(-30, 47, 2.0), (-14, 48, 5.0), (10, 44, 6.0), (34, 48, 5.0), (52, 46, 2.0)],
    [(4, -50, 1.5), (22, -49, 4.5), (44, -53, 5.0), (60, -50, 1.5)],
]
# the western maze (Noctis Labyrinthus): a lattice of short crossing troughs west of the main trench
MAZE = [(-56, 2, 75, 10, 3.5), (-60, 18, 10, 9, 3.0), (-66, 4, -20, 7, 3.0), (-52, 24, 70, 7, 2.5),
        (-62, -12, -60, 8, 3.0), (-52, -18, 20, 8, 2.5), (-68, 22, 40, 6, 2.5)]


# rough-ground rule (2026-11-13): every flank must slope down to about -34 inside the plot, so the whole layout is
# drawn 18 percent smaller than first designed (x and y scaled about the centre)
K = 0.82
TROUGHS = [[(x * K, y * K, w * 0.9) for x, y, w in line] for line in TROUGHS]
MAZE = [(x * K, y * K, a, L * K, w * 0.9) for x, y, a, L, w in MAZE]
FANS = [(x * K, y * K, sd) for x, y, sd in FANS]
MESA = (MESA[0] * K, MESA[1] * K, MESA[2] * K, MESA[3] * K, MESA[4])


def _seg_dist(X, Y, a, b):
    """Distance to segment a-b and the interpolation parameter along it."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy), t


def floor_distance(X, Y):
    """Signed distance in units from the floor edge of the whole system (< 0 on a trough floor)."""
    X = np.asarray(X, np.float64)
    Y = np.asarray(Y, np.float64)
    d = np.full(X.shape, 1e9)
    for line in TROUGHS:
        for (x0, y0, w0), (x1, y1, w1) in zip(line[:-1], line[1:]):
            dist, t = _seg_dist(X, Y, (x0, y0), (x1, y1))
            d = np.minimum(d, dist - (w0 + (w1 - w0) * t))
    for (x0, y0, ang, L, w) in MAZE:
        a = np.radians(ang)
        ux, uy = np.cos(a), np.sin(a)
        dist, t = _seg_dist(X, Y, (x0 - L * ux, y0 - L * uy), (x0 + L * ux, y0 + L * uy))
        d = np.minimum(d, dist - w)
    # spurs and gullies: the wall line wanders
    # spurs and gullies (short wavelength) and bays (long wavelength): the wall line wanders
    return d + 4.0 * (cm.fbm2(X, Y, 1 / 6.0, 3, 11) - 0.5) + 6.0 * (cm.fbm2(X, Y, 1 / 22.0, 2, 12) - 0.5)


def crest_height(X, Y):
    return 8.5 + 3.5 * (cm.fbm2(X, Y, 1 / 18.0, 3, 41) - 0.5) * 2         # 5-12: the rims rise and dip


def back_slope(X, Y):
    """Length of the rim's outer flank: wanders between 22 and 36 units so the outline is ragged (in-game pictures
    2026-11-13: a 5-13 unit flank showed as a straight brown wall on the game's terrain)."""
    return 24.0 + 6.0 * (cm.fbm2(X, Y, 1 / 13.0, 3, 43) - 0.5) * 2


def mesa_shape(X, Y):
    """< 1 inside the mesa: a rounded lozenge with a ragged, wandering outline (no straight edges)."""
    mx, my, ml, mw, mh = MESA
    a = np.arctan2((Y - my) / mw, (X - mx) / ml)
    e = np.hypot((X - mx) / ml, (Y - my) / mw)
    return e / (0.85 + 0.35 * cm.fbm2(np.cos(a) * 2.0, np.sin(a) * 2.0, 1.0, 3, 77))


def heights(X, Y):
    d = floor_distance(X, Y)
    crest = crest_height(X, Y)
    L = back_slope(X, Y)
    W = 7.0                                                    # wall width (top view)
    wall = FLOOR + (crest - FLOOR) * tk.smoothstep(0.0, W, d) ** 0.8
    wall = 0.65 * wall + 0.35 * mk.terrace(wall, 3.0, 0.5)     # ledges
    out = np.clip((d - W - 1.5) / L, 0, 1)
    # the rim's outer flank: concave (steepest at the crest, a long low toe), reaching the ground about half-way
    # out and then diving on to -10, so where the game's ground lies lower the flank still slopes instead of
    # ending in a wall
    back = (crest + 12.0) * (1 - out) ** 1.6 - 12.0
    # ... and below -12 on down to -34 over 12 more units (rough or lower ground never meets a cut edge)
    back = np.where(out >= 1.0, -12.0 - 22.0 * np.clip((d - W - 1.5 - L) / 12.0, 0, 1), back)
    h = np.where(d < 0, FLOOR, np.where(d < W + 1.5, wall, back))
    # the mesa: pale layered rock standing on the main floor
    mx, my, ml, mw, mh = MESA
    md = mesa_shape(X, Y)
    h = np.where(d < 0, np.maximum(h, FLOOR + mh * tk.smoothstep(1.0, 0.45, md) ** 0.7), h)
    # landslide fans: low lobes from the wall foot onto the floor
    for fx, fy, side in FANS:
        rr = np.hypot((X - fx) * 0.8, (Y - fy))
        lobe = np.clip(1 - rr / 13.0, 0, 1) * ((Y - fy) * side > -4)
        h = np.where(d < 2, np.maximum(h, FLOOR + 4.0 * lobe ** 1.5), h)
    # dunes on the floor
    h = h + 0.4 * (cm.fbm2(X, Y, 1 / 4.0, 2, 19) - 0.5) * (d < -1)
    # nothing may reach the plot border: a rounded, ragged cap slopes everything down to -34 by the border (a ramp,
    # never a square cut)
    a = np.arctan2(Y, X)
    e = (np.abs(X) ** 4 + np.abs(Y) ** 4) ** 0.25 + 5.0 * (cm.fbm2(np.cos(a) * 3, np.sin(a) * 3, 1.0, 2, 91) - 0.5)
    cap = 12.0 - 46.0 * np.clip((e - 58.0) / 28.0, 0, 1) ** 1.3
    h = np.minimum(h, cap)
    return h


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    n1 = tk.fbm(P, 1 / 4.0, 3, 11)
    n2 = tk.fbm(P, 1 / 16.0, 3, 12)
    d = floor_distance(x, y)
    crest = crest_height(x, y)
    # walls: dark brown and light tan layers, streaked
    zz = z + 0.8 * (n2 - 0.5)
    wall = tk.bands(zz, [2.0, 3.8, 5.4, 7.0, 8.4], ['#3e2a22', '#6a4430', '#b08860', '#5e3c2c', '#b89070', '#7a5038'], soft=0.8)
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.12]), 1 / 2.0, 3, 17)
    wall = wall * (0.8 + 0.3 * streak)[:, None]
    # floor: dark, with darker dune patches - it must read as deep
    dunes = tk.smoothstep(0.5, 0.65, tk.fbm(P * np.array([1.0, 2.4, 1.0]), 1 / 6.0, 3, 23))
    floor = tk.mix(np.tile(tk.C('#3e2820'), (len(P), 1)), tk.C('#261e1c'), dunes * 0.85) * (0.9 + 0.2 * n1)[:, None]
    # rim crest: a band of pale caprock; outer back slope: neutral dust rendered as flat ground
    cap = tk.mix(np.tile(tk.C('#6e5646'), (len(P), 1)), tk.C('#9a7c64'), tk.smoothstep(0.45, 0.7, tk.fbm(P, 1 / 5.0, 3, 45)))
    dust = np.tile(tk.C(DUST), (len(P), 1)) * (0.85 + 0.25 * n2)[:, None] * (0.9 + 0.15 * n1)[:, None]
    sh, rim = cm.craterlets(P, n=26, rmin=1.2, rmax=3.5, extent=84, seed=4)
    dust = dust * (1 + 0.5 * sh)[:, None] + 0.05 * rim[:, None]
    out = tk.mix(cap, dust, tk.smoothstep(6.5, 9.0, d))
    out = cm.flat_look(out, N, 0.5)
    col = np.where((d < -0.3)[:, None] & (z < FLOOR + 1.5)[:, None], floor, np.where((d < 8.0)[:, None], wall, out))
    col = tk.mix(col, cm.flat_look(cap, N, 0.7), tk.smoothstep(crest - 1.0, crest - 0.2, z) * (d > 4) * (d < 10) * 0.8)
    # landslide fans: lighter, streaky debris
    fan = np.zeros(len(P))
    for fx, fy, side in FANS:
        rr = np.hypot((x - fx) * 0.8, (y - fy))
        ang = np.arctan2(y - fy, x - fx)
        fan = np.maximum(fan, tk.smoothstep(13.0, 7.0, rr) * ((y - fy) * side > -4) * (0.8 + 0.2 * np.sin(ang * 9.0 + 4 * n2)))
    col = tk.mix(col, tk.C('#7e563e') * (0.9 + 0.2 * n1)[:, None], fan * (d < 2) * 0.7)
    # the mesa: light cream-tan layered rock
    mx, my, ml, mw, mh = MESA
    # in-game pictures 2026-11-13: the old box-shaped pale mesa read as a loose beige quad. Now a ragged, rounded
    # lump in muted tan whose colour blends into the floor over its lower slopes
    lay = 0.5 + 0.5 * np.sin(z * 2 * np.pi / 3.0)
    mcol = tk.mix(np.tile(tk.C('#8e7056'), (len(P), 1)), tk.C('#a8886a'), lay) * (0.88 + 0.2 * n1)[:, None]
    wm = tk.smoothstep(1.0, 0.6, mesa_shape(x, y)) * tk.smoothstep(FLOOR + 0.5, FLOOR + 3.0, z) * (d < 0)
    col = tk.mix(col, mcol, wm)
    # light: occlusion and the game sun's shadow from the rims - the depth is in the shading
    ao = PROBE.ao(P, N, radius=22, dirs=10, steps=8, strength=0.95)
    shd = PROBE.shadow(P, N, soft=1.5)
    inside = d < 8.0
    shade = np.where(inside, (0.45 + 0.55 * ao) * (0.5 + 0.5 * shd), 0.9 + 0.1 * ao)
    return np.clip(col * shade[:, None], 0, 1)


def haze_texture(N=256):
    X, Y = cm.tex_xy(N, SIZE)
    d = floor_distance(X, Y)
    n = cm.fbm2(X * 0.35, Y, 1 / 6.0, 4, 61)                      # streaks along the troughs
    cloud = tk.smoothstep(0.48, 0.75, n)
    inside = tk.smoothstep(1.0, -5.0, d)
    a = np.clip(cloud * inside * 0.3, 0, 1)
    col = np.ones((N, N, 3)) * tk.C('#efe8e2') * (0.94 + 0.06 * n)[..., None]
    return cm.rgba(col, a)


def build():
    global PROBE
    X, Y = mk.field(54, 54, SIZE)
    m = mk.heightfield(heights(X, Y), SIZE, skirt=0, uv=False)
    m = cm.drop_sunk(m, z=-33.9)          # keep the flanks down to -34 (rough-ground rule)
    m.crease_normals(55.0)
    m = cm.drop_sunk(mk.box_unwrap(m, texels=512, pad_px=3), z=-33.9)
    PROBE = tk.HeightProbe(m, res=384)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    haze = cm.sheet(10, SIZE, z=FLOOR + 3.0, keep=lambda x, y: floor_distance(x, y) < 2.0)
    parts = [nifkit.Part('canyon', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('haze', haze, NAME + '_haze.dds', kind='blend', double_sided=True, emissive=(0.1, 0.1, 0.1))]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_haze.dds': (haze_texture(), 'dxt5')},
                    terrain=TERRAINS, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAINS[1], pitch=66, frame=0.9, target_z=4.0, contrast=1.2)
    cm.notes(NAME,
             'the rims (5-12 units above the ground) and the darkness of the floors: the real canyon is 7 km deep and 200 km wide; here the depth is a dark floor, layered walls, occlusion and the baked sun shadow of the rims; landslide fans, the mesa and the western maze are enlarged',
             'a model cannot dig, so the floors lie 2.5 above the terrain and the troughs are framed by raised rims instead of being cut into the ground; the rims\' outer slopes are a neutral dust colour that has to sit on grey, red and ochre Mars terrains alike; the troughs end inside the plot instead of running on into the neighbours',
             'whether the dusty rim slopes melt into the real Mars terrains under the game\'s terrain lighting, and whether the haze sheet sorts well with units standing in the canyon')


if __name__ == '__main__':
    build()
