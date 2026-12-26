# -*- coding: utf-8 -*-
"""Mount Erebus: a broad ice volcano - basalt ridges breaking through the snow of its upper flanks, crevasses and
wind-scoured blue ice lower down, a wide ragged summit crater with a glowing lava lake in its inner pit, the Side
Crater beside it, pale fumarolic ice towers with wisps of steam, and a steam plume drifting east.

Pass 2 (2026-11-13, after the kit owner's review "smooth white lampshade"); pass 1 is kept in
out/hz_nw_erebus/_prev_2026-11-13/.

Parts (one 512 DXT1 atlas for the first two, one 256 DXT5 steam texture for the last two):
  * 'volcano' (opaque): circular contour mesh, 64 spokes; a broad shield with a shoulder (z ~ 40-43 at r < 44), the
    young summit cone standing on it (ragged rim 71-77 at r = 27), crater floor 7 below the rim, an inner pit (r < 14) 4
    deeper; radial basalt ribs (+-3.5) on the upper flanks, the Side Crater (r 8, 5 deep) west-south-west of the
    summit, an ice-shelf step at the foot.
  * 'lava' (opaque, emissive 0.95): the pit floor (r 11.5) - orange-yellow with black crust plates; split from the
    same unwrapped mesh so it shares the atlas.
  * 'towers' (opaque): six fumarolic ice towers (6-sided spires 7-10 high) on the upper flanks. Their UVs all point
    at one pale patch of the steam texture, so they are uniformly pale (the pass-1 towers baked into tiny atlas
    charts came out dark and read as holes).
  * 'plume' (blend, no depth write): the summit plume - three crossed single-sided ribbons rising 60 units and
    bending east, grey-white with puffs so it shows on white ground - plus a small wisp over each ice tower and over
    the Side Crater.
Ground: everything off the landmark sinks to z = -34 (review 2026-11-13, r6-3d: the wonder may stand on hills); the
mesh's outer rings lie beyond r = 84 and are always sunk.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_erebus).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m2_common as c2  # noqa: E402

NAME = 'hz_nw_erebus'
TERRAINS = ['ice', 'permafrost', 'jagged', 'tundra']
TOP = 74.0          # mean rim crest
RIM = 27.0
FLOOR = TOP - 7.0   # crater floor
PIT = 14.0
LAVA_R = 11.5
LAVA_Z = FLOOR - 4.0
SIDE = (-31.0, -11.0, 8.0)          # the Side Crater: centre and radius
SINK = -34.0
TOWER_A = [35, 80, 125, 250, 300, 340]


def rim_height(a):
    p = tk.p3(np.cos(a) * 2.2, np.sin(a) * 2.2)
    return TOP + 6.0 * (tk.ridged(p, 1.0, 2, 61).reshape(np.shape(a)) - 0.5)


def ribs_at(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    return tk.ridged(tk.p3(np.cos(a) * 4.0, np.sin(a) * 4.0, r / 45.0), 1.0, 2, 3).reshape(np.shape(X))


def rib_mask(X, Y):
    """0..1 per direction and distance: only some ribs break through, for different lengths."""
    a = np.arctan2(Y, X)
    r = np.hypot(X, Y)
    n = tk.fbm(tk.p3(np.cos(a) * 3.0, np.sin(a) * 3.0, r / 14.0), 1.0, 2, 62).reshape(np.shape(X))
    return tk.smoothstep(0.45, 0.6, n)


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    edge = c2.ragged_radius(X, Y, 70, 4, seed=41, lobes=2.0)   # in-game fix 2026-11-13: was 77 +- 5
    # a broad shield to a summit plateau (old caldera), the young summit cone on top of it
    # pass 2b: the shield has a shoulder (smoothstep profile) so the summit cone stands visibly on a plateau
    us = np.clip((r - 44) / (edge - 44), 0, 1)
    shield = 40 * (1 - us * us * (3 - 2 * us)) ** 0.85
    shield = np.where(r < 44, 40 + 3 * (1 - r / 44), shield)
    rh = rim_height(a)
    uc = np.clip((r - RIM) / (46 - RIM), 0, 1)
    summit = np.where(r < 46, rh - (rh - 39) * uc ** 0.9, 0.0)
    cone = np.maximum(shield, summit)
    # basalt ribs breaking through the snow (upper flanks, some of them only) and the general roughness
    ribs = (ribs_at(X, Y) - 0.5) * rib_mask(X, Y)
    cone = cone + 3.5 * ribs * tk.smoothstep(RIM + 1, RIM + 8, r) * tk.smoothstep(14, 34, cone)
    cone = cone + 2.0 * (c2.fbm2(X, Y, 1 / 9.0, 3, 5) - 0.5) * tk.smoothstep(2, 10, cone)
    # the Side Crater
    sx, sy, sr = SIDE
    ds = np.hypot(X - sx, Y - sy)
    cone = cone - 5.0 * tk.smoothstep(sr, sr * 0.45, ds) + 1.6 * np.exp(-((ds - sr) / 1.6) ** 2)
    # ice-shelf step at the foot: a low terrace 3 units high that slopes off
    shelf = 3.2 * tk.smoothstep(edge + 6.0, edge - 2.0, r)          # in-game fix 2026-11-13: was a 2.5-unit ice cliff (a vertical side)
    H = np.maximum(cone, shelf)
    # crater: ragged rim crest, flat floor, inner pit, lava
    inside = r < RIM
    rimz = rh - 7.0 * tk.smoothstep(RIM - 1.0, RIM - 6.0, r)
    pit = np.where(r < PIT, FLOOR - 4.0 * tk.smoothstep(PIT, PIT - 2.0, r), FLOOR)
    craterz = np.minimum(rimz, np.where(r < RIM - 5.0, pit, rimz))
    craterz = craterz + 0.9 * (c2.fbm2(X, Y, 1 / 4.0, 2, 7) - 0.5) * (r > LAVA_R + 0.5)
    H = np.where(inside, craterz, H)
    H = np.where(r < LAVA_R, LAVA_Z, H)
    # review 2026-11-13 (r6-3d): sink the off-landmark ground to -34 (was -4.5) - the wonder may stand on a hills
    # plot whose ground falls up to ~30 units towards the plot edge; a -4.5 apron would hang above it
    # and the ragged ice-shelf edge (up to r ~ 86) must not touch the grid's outer ring, or the rim stays at ~-22
    H = np.where(np.maximum(np.abs(X), np.abs(Y)) > 82.0, SINK, H)
    # pass 2 (M2): in addition the mesh's outer rings (r > 84) are always sunk
    H = np.where(r > 84.0, SINK, H)
    return np.where(H < 0.6, SINK, H)


def tower_spots():
    rng = np.random.default_rng(7)
    out = []
    for ang in np.radians(TOWER_A):
        rr = rng.uniform(34, 44)
        x, y = rr * np.cos(ang), rr * np.sin(ang)
        out.append((x, y, float(heights(np.array([x]), np.array([y]))[0]), rng.uniform(7, 10)))
    return out


def ice_towers():
    parts = []
    for k, (x, y, z, h) in enumerate(tower_spots()):
        c = mk.column(2.4, h, seg=6, rings=3, taper=0.45, jitter=0.22, seed=300 + k, cap='dome', cap_h=0.8, z0=-3.0)
        c.translate(x, y, z)
        parts.append(c)
    m = mk.merge(parts)
    m.uv = np.tile([0.5, 0.32], (m.nvert, 1))              # one pale patch of the steam texture
    return m


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    nz = N[:, 2]
    # snow, blue in the hollows
    n1 = tk.fbm(P, 1 / 8.0, 3, 11)
    snow = tk.mix(np.tile(tk.C('#f1f4f8'), (len(P), 1)), tk.C('#c9d8e8'), tk.smoothstep(0.5, 0.75, n1) * 0.6)
    # wind-scoured blue ice: broad patches on the flanks
    blue = tk.smoothstep(0.58, 0.7, tk.fbm(P * np.array([1.0, 1.0, 0.3]), 1 / 14.0, 3, 12)) * tk.smoothstep(8, 18, z) * (r > RIM + 4)
    col = tk.mix(snow, tk.C('#8db4d8'), blue * 0.75)
    # crevasse lines across the slope (lower and middle flanks)
    a = np.arctan2(y, x)
    crev = tk.smoothstep(0.82, 0.93, tk.ridged(tk.p3(r * 0.5, np.cos(a) * 6, np.sin(a) * 6), 1 / 1.6, 1, 33))
    crev = crev * tk.smoothstep(0.35, 0.55, tk.fbm(P, 1 / 7.0, 2, 34)) * tk.smoothstep(4, 10, z) * tk.smoothstep(46, 34, z)
    col = tk.mix(col, tk.C('#7393b2'), crev * 0.6)
    # basalt breaking through: the rib crests and outcrop patches on the upper flanks, the dark rim
    ribs = ribs_at(x, y)
    rock = tk.mix(np.tile(tk.C('#2f2b2c'), (len(P), 1)), tk.C('#4a4442'), tk.fbm(P, 1 / 2.5, 2, 24))
    out = tk.smoothstep(0.66, 0.8, ribs) * rib_mask(x, y) * tk.smoothstep(24 + 10 * tk.fbm(P, 1 / 9.0, 2, 63), 40, z)
    out = out + tk.smoothstep(0.6, 0.72, tk.fbm(P, 1 / 6.0, 3, 23)) * tk.smoothstep(30, 44, z)
    out = out + tk.smoothstep(0.55, 0.3, nz) * tk.smoothstep(30, 45, z) * 0.7                  # steep = blown bare
    out = out + tk.smoothstep(RIM + 5, RIM + 1, r) * 0.9
    out = np.clip(out * tk.smoothstep(0.3, 0.5, tk.fbm(P, 1 / 3.0, 2, 25) + 0.2), 0, 1)
    col = tk.mix(col, rock, out * 0.9)
    # the Side Crater: dark ash inside, a yellow sulphur stain
    sx, sy, sr = SIDE
    ds = np.hypot(x - sx, y - sy)
    side = tk.smoothstep(sr + 1, sr - 1.5, ds)
    col = tk.mix(col, tk.mix(np.tile(tk.C('#4e4644'), (len(P), 1)), tk.C('#c8b04a'), tk.smoothstep(0.55, 0.7, tk.fbm(P, 1 / 2.0, 2, 26)) * 0.6), side)
    # the main crater: dark rock and ash walls, grey steaming floor, the glow of the lake on the pit walls
    crater = tk.smoothstep(RIM - 0.5, RIM - 3.0, r)
    walls = tk.mix(np.tile(tk.C('#3e3636'), (len(P), 1)), tk.C('#635854'), tk.fbm(P, 1 / 3.0, 2, 5))
    col = tk.mix(col, walls, crater)
    floor = tk.smoothstep(RIM - 5.5, RIM - 7.0, r) * (r > PIT)
    col = tk.mix(col, tk.C('#8f8a88'), floor * 0.6)
    glow = tk.smoothstep(PIT + 4.0, LAVA_R, r) * crater
    col = tk.mix(col, tk.C('#e0602a'), glow * 0.8)
    # ice shelf at the foot: crevasses (blue-grey lines)
    shelf = tk.smoothstep(6, 3, z) * (r > 50)
    sc = tk.smoothstep(0.6, 0.8, tk.ridged(P * np.array([1.0, 1.0, 0.1]), 1 / 5.0, 2, 33))
    col = tk.mix(col, tk.C('#9fb6cb'), shelf * sc * 0.7)
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.7)
    col = col * (0.64 + 0.36 * ao)[:, None]
    # lava lake: bright orange-yellow with black crust plates
    cr = tk.ridged(P * np.array([1.0, 1.0, 0.0]), 1 / 3.0, 2, 71)
    lava = tk.mix(np.tile(tk.C('#ff7418'), (len(P), 1)), tk.C('#ffd650'), tk.smoothstep(0.45, 0.1, r / LAVA_R) * 0.8)
    lava = tk.mix(lava, tk.C('#1c1210'), tk.smoothstep(0.6, 0.78, cr) * tk.smoothstep(0.4, 0.85, r / LAVA_R))
    lava = tk.mix(lava, tk.C('#3a1a10'), tk.smoothstep(0.9, 1.0, r / LAVA_R))
    is_lava = (r < LAVA_R + 0.05) & (z < LAVA_Z + 0.5)
    return np.clip(np.where(is_lava[:, None], lava, col), 0, 1)


def steam_texture(size=256):
    """u across a ribbon, v along it (0 at the vent). Grey-white puffs, dense near the vent; the block around
    (u 0.5, v 0.32) is also the colour of the ice towers."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    P = np.stack([xx.ravel() * 4.0, yy.ravel() * 9.0, np.zeros(xx.size)], 1)
    puff = tk.fbm(P, 1.0, 5, 19).reshape(size, size)
    side = np.exp(-((xx - 0.5) / (0.2 + 0.18 * yy)) ** 2)
    along = tk.smoothstep(0.0, 0.04, yy) * tk.smoothstep(1.0, 0.75, yy)
    a = np.clip(side * along * (0.75 + 0.6 * tk.smoothstep(0.3, 0.7, puff)), 0, 1)
    rgb = np.ones((size, size, 3)) * tk.C('#e4e8ec')
    rgb = rgb * (0.74 + 0.26 * tk.smoothstep(0.25, 0.75, puff))[..., None]           # shaded puffs
    rgb = tk.mix(rgb.reshape(-1, 3), tk.C('#a9a2a0'), (tk.smoothstep(0.15, 0.0, yy) * 0.5).ravel()).reshape(size, size, 3)
    # the towers' patch: pale, a touch blue
    tw = (np.abs(xx - 0.5) < 0.06) & (np.abs(yy - 0.32) < 0.06)
    rgb[tw] = tk.C('#eef3f8')
    return np.concatenate([np.clip(rgb, 0, 1), a[..., None]], -1)


def plume():
    t = np.linspace(0, 1, 9)
    path = np.stack([2 + 44 * t ** 1.5, 2 + 10 * t, LAVA_Z + 2 + 60 * t ** 0.8], 1)
    w = 22 + 46 * t
    parts = [c2.ribbon(path, w, (np.cos(np.radians(ang)), np.sin(np.radians(ang)))) for ang in (0, 55, 125)]
    # wisps: one over each ice tower and one over the Side Crater (the soft part of the texture only)
    t2 = np.linspace(0, 1, 4)
    sx, sy, sr = SIDE
    spots = [(x, y, z + h, 9.0) for (x, y, z, h) in tower_spots()]
    spots.append((sx, sy, float(heights(np.array([sx]), np.array([sy]))[0]) + 1.0, 14.0))
    for (x, y, z0, h) in spots:
        p2 = np.stack([x + 4 * t2, y + 1 * t2, z0 + h * t2], 1)
        parts.append(c2.ribbon(p2, 3 + 7 * t2, (1.0, 0.25), v0=0.3, v1=1.0))
    return mk.merge(parts)


def build():
    global PROBE
    levels = np.r_[np.linspace(2.5, LAVA_R, 4), LAVA_R + 0.3, np.linspace(PIT - 2.0, PIT + 0.5, 3), np.linspace(PIT + 2.5, RIM - 6, 3),
                   np.linspace(RIM - 4.5, RIM + 1.5, 5), np.linspace(RIM + 4, 77, 20), 80.5, 84.5, 86.0]
    # in-game fix 2026-11-13: off the landmark the ground slopes on down below the game's ground (c2.toe; outermost ring stays at -34)
    v = c2.contour_mesh(lambda X, Y: c2.toe(X, Y, heights(X, Y), rim_last=64), levels, n_theta=64)
    v.crease_normals(45)
    m = mk.box_unwrap(v, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(mk.Mesh(v.v, v.f), res=256)
    img = tk.bake(m, 512, shader, ss=2)
    cen = m.v[m.f].mean(1)
    lava_faces = (np.hypot(cen[:, 0], cen[:, 1]) < LAVA_R) & (cen[:, 2] < LAVA_Z + 0.5)
    lava, rest = c2.split(m, lava_faces)
    tw = ice_towers()
    pl = plume()
    print(mk.budget([rest, lava, tw, pl]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('volcano', rest, NAME + '.dds'),
             nifkit.Part('lava', lava, NAME + '.dds', emissive=(0.95, 0.95, 0.95)),
             nifkit.Part('towers', tw, NAME + '_plume.dds'),
             nifkit.Part('plume', pl, NAME + '_plume.dds', kind='blend', emissive=(0.15, 0.15, 0.15))]
    notes = [
        'Exaggerated: the summit crater (54 units across, a ragged rim; the real one is about 500 m on a mountain 30 km wide) and its lava lake (23 units, emissive 0.95, glow painted on the pit walls); the basalt ribs and blue ice that break the snow; the plume (60 units, grey-white puffs so it shows on white ground).',
        'Compromised: the plume and wisps are crossed single-sided ribbons facing the game camera (from the north they vanish); the six ice towers are 7-10 unit spires, a few pixels at game zoom, coloured from one pale patch of the steam texture rather than baked; the Side Crater is a simple bowl.',
        'Only the game can tell: whether the blended plume and wisps sort cleanly against units and other blended features, whether the emissive lava reads as glow under the game\'s colour grading, and how much of the shield the hill relief buries on a hills plot.',
    ]
    return c2.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_plume.dds': (steam_texture(), 'dxt5')},
                     TERRAINS, refs=('everest', 'kilimanjaro'), notes=notes,
                     btn=dict(terrain='ice', pitch=34, zoom=1.0, target_z=0.55))


if __name__ == '__main__':
    build()
