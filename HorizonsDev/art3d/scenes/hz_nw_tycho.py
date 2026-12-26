# -*- coding: utf-8 -*-
"""Tycho: the Moon's young rayed crater - terraced walls, flat floor, central peaks, bright rays.

Brief (staging/AS/art_AS.tsv): crater about 70 percent of the plot, sharp rim about 30 percent of the game mountain,
inner walls in two or three terraces, flat floor with dark impact-melt patches, two or three central peaks half as
high as the rim, depth exaggerated to about 1/6 of the width; a narrow dark ejecta collar outside the rim, then 10-15
crisp bright rays to the plot edges on light grey highland.

Part 1 'crater' (opaque, 512 DXT1, planar top-down uvs: the walls are at most about 50 degrees steep, so the
stretch is small and the texel density is 2.9 per unit instead of 1.3 with an atlas): a polar heightfield (88
segments x 31 rings) - floor at +1.5 (a model cannot dig into the terrain: the rim is built up and the floor painted
darker and shadowed so it reads as deep), terraced walls up to a 25-unit crest at r = 52, the outer flank landing on
the ground at r = 68 and sinking to -4 at r = 76 so the terrain hides its edge. The game's sun shadow (ESE, 44 deg) is
baked into the bowl at part strength: the sun never moves in this game, and the shadow is what makes a bowl read.
Part 2 'rays' (blend, 512 DXT5): a flat sheet 2.5 above the ground outside the rim, the rays continuing those painted
on the flank, fading out before the plot edge.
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

NAME = 'hz_nw_tycho'
TERRAIN = 'lunar_highland'
R = 52.0            # rim crest radius (crater 104 wide: smaller than the brief's 70 percent so the rays get room)
RIM = 25.0          # rim crest height (Everest 114, the large lunar crater feature 44)
FLOOR = 1.5
RF = 23.0           # floor radius
RG = 68.0           # the outer flank reaches the ground here
RS = 76.0           # ... and is sunk to -4 here (end of the mesh)
SIZE = 176.0

rng = np.random.default_rng(7)
PEAKS = [(-2.5, 1.5, 15.0, 5.5), (4.5, -3.5, 11.0, 4.5), (1.5, 6.5, 8.0, 4.0), (-7.0, -5.0, 6.0, 3.5)]
RAYS = [(a, rng.uniform(0.6, 1.0), rng.uniform(0.7, 1.3), rng.uniform(85, 140)) for a in
        np.radians([8, 31, 57, 84, 112, 133, 161, 189, 214, 238, 262, 291, 317, 341]) + rng.uniform(-0.08, 0.08, 14)]


def rim_wobble(a):
    """Tycho is slightly polygonal: radius and crest height vary around the rim."""
    return (2.2 * np.cos(6 * a + 0.4) + 1.2 * np.sin(3 * a + 1.1) + 0.8 * np.cos(11 * a)), \
           (1.8 * np.sin(4 * a + 0.3) + 1.0 * np.cos(9 * a + 2.0))


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    dr, dz = rim_wobble(a)
    rr = r * R / (R + dr)                                         # normalised radius (crest at R everywhere)
    crest = RIM + dz
    # walls: concave ramp from the floor to the crest; two irregular slump terraces in the upper half
    t = np.clip((rr - RF) / (R - RF), 0, 1)
    wall = FLOOR + (crest - FLOOR) * t ** 1.7
    jit = 2.5 * (cm.fbm2(X, Y, 1 / 14.0, 2, 21) - 0.5)
    stepped = mk.terrace(wall + jit, (RIM - FLOOR) / 2.6, 0.5) - jit
    wall = np.where(wall > 9.0, 0.55 * stepped + 0.45 * wall, wall)
    # floor: hummocky, a hair higher toward the walls
    floor = FLOOR + 0.6 * cm.fbm2(X, Y, 1 / 7.0, 2, 3) + 0.8 * np.clip((rr - RF + 6) / 6, 0, 1)
    h = np.where(rr < RF, floor, np.maximum(wall, floor))
    # central peak cluster
    for px, py, ph, pw in PEAKS:
        d = np.hypot(X - px, Y - py)
        h = np.maximum(h, FLOOR + ph * np.exp(-(d / pw) ** 1.6))
    # outer flank: crest down to the ground at RG, then sunk to -4 by RS
    s = np.clip((rr - R) / (RG - R), 0, 1)
    flank = crest * (1 - s) ** 2.4
    flank = np.where(rr > RG, -4.0 * np.clip((rr - RG) / (RS - RG), 0, 1), flank)
    flank += 0.8 * (cm.fbm2(X, Y, 1 / 9.0, 2, 5) - 0.5) * (rr < RG - 2)
    h = np.where(rr <= R, h, flank)
    return h


def ray_mask(X, Y):
    """0..1 brightness of the ray system at model points (shared by the flank texture and the ray decal)."""
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    m = np.zeros(np.shape(X))
    wig = (cm.fbm2(X, Y, 1 / 30.0, 2, 41) - 0.5) * 0.10
    for a0, strength, wide, length in RAYS:
        da = np.angle(np.exp(1j * (a + wig - a0)))
        w = (1.9 + 0.03 * r) * wide                                # half-width in units, widening outward
        core = np.exp(-(da * r / w) ** 2) * tk.smoothstep(length, length - 25, r)
        m = np.maximum(m, core * strength)
    # rays are streaky and broken, brightest near the crater
    streak = cm.fbm2(X * 0.5 + 3 * np.cos(np.arctan2(Y, X)), Y * 0.5 + 3 * np.sin(np.arctan2(Y, X)), 1 / 6.0, 3, 9)
    m = m * (0.55 + 0.6 * streak)
    # a fainter bright haze of fine ejecta between the rays near the rim
    haze = 0.22 * np.exp(-np.clip(r - R - 8, 0, None) / 14.0) * (r > R + 4)
    return np.clip(np.maximum(m, haze), 0, 1)


def crater_shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    dr, _ = rim_wobble(a)
    rr = r * R / (R + dr)
    n1 = tk.fbm(P, 1 / 5.0, 3, 11)
    n2 = tk.fbm(P, 1 / 18.0, 3, 12)
    # inner walls and rim: fresh grey, brightening to near-white at the crest, streaky downslope
    up = np.clip((z - FLOOR) / (RIM - FLOOR), 0, 1)
    wall = tk.mix(np.tile(tk.C('#8e8d89'), (len(P), 1)), tk.C('#d6d6d1'), (up ** 1.3)[:, None])
    wall = tk.mix(wall, tk.C('#767470'), tk.smoothstep(0.55, 0.8, n1) * 0.5)
    # floor: darker grey with dark frozen melt pools - it must read as deep
    floor = tk.mix(np.tile(tk.C('#666664'), (len(P), 1)), tk.C('#3c3a38'), tk.smoothstep(0.46, 0.6, n2))
    floor = floor * (0.9 + 0.2 * n1)[:, None]
    # central peaks: bright rock
    peak = tk.mix(np.tile(tk.C('#c4c3be'), (len(P), 1)), tk.C('#8f8d88'), tk.smoothstep(0.5, 0.75, n1))
    col = tk.mix(floor, wall, tk.smoothstep(RF - 1, RF + 6, rr))
    col = tk.mix(col, peak, tk.smoothstep(4.0, 7.0, z) * (rr < RF + 2))
    # outside the rim: bright crest, then the dark ejecta collar, then grey highland with rays
    out_t = np.clip((rr - R) / 15.0, 0, 1)
    collar = tk.mix(np.tile(tk.C('#7a7875'), (len(P), 1)), tk.C('#8e8c88'), tk.smoothstep(0.35, 1.0, out_t))
    collar = collar * (0.85 + 0.3 * n1)[:, None]
    rays = ray_mask(x, y)
    collar = tk.mix(collar, tk.C('#e6e6e1'), (rays * tk.smoothstep(0.15, 0.6, out_t))[:, None] * 0.9)
    col = np.where((rr > R + 0.5)[:, None], collar, col)
    # far edge of the flank: towards the terrain colour (it sinks under it anyway)
    col = tk.mix(col, cm.terrain_rgb(TERRAIN), tk.smoothstep(RG - 4, RS, r) * 0.6)
    # light: ambient occlusion + the game sun's shadow in the bowl, at part strength
    ao = PROBE.ao(P, N, radius=34, dirs=12, steps=8, strength=0.9)
    sh = PROBE.shadow(P, N, soft=3.0)
    bowl = rr < R
    shade = np.where(bowl, (0.55 + 0.45 * ao) * (0.45 + 0.55 * sh), 0.8 + 0.2 * ao)
    # the outer flank facing away from the sun goes almost black in the game's light (ambient 0.3): a little fill
    lam = np.clip(N @ (np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])), 0, 1)
    shade = shade * np.where(~bowl, 1.0 + 0.45 * (1 - lam) * (N[:, 2] < 0.97), 1.0)
    return np.clip(col * shade[:, None], 0, 1)


def rays_texture(N=512):
    X, Y = cm.tex_xy(N, SIZE)
    m = ray_mask(X, Y)
    r = np.hypot(X, Y)
    n = cm.fbm2(X, Y, 1 / 3.0, 2, 77)
    col = np.ones((N, N, 3)) * tk.C('#ecebe6')
    col = col * (0.92 + 0.08 * n)[..., None]
    edge = np.maximum(np.abs(X), np.abs(Y))
    fade = tk.smoothstep(88.0, 79.0, edge) * tk.smoothstep(R + 3, R + 9, r)
    a = np.clip(m * 1.25, 0, 0.95) * fade
    return cm.rgba(col, a)


def build():
    global PROBE
    radii = cm.graded_radii([(0, RF - 3, 7), (RF - 3, R, 15), (R, RG, 6), (RG, RS, 2)])
    m = cm.polar_mesh(radii, 88, heights, skirt=3.0)
    m.crease_normals(48.0)
    cm.planar(m, SIZE + 8)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, crater_shader, ss=2)
    print(mk.budget(m))
    rays = cm.sheet(20, SIZE, z=2.5, keep=lambda x, y: np.hypot(x, y) > R + 2)
    parts = [nifkit.Part('crater', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('rays', rays, NAME + '_rays.dds', kind='blend', emissive=(0.08, 0.08, 0.08))]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_rays.dds': (rays_texture(), 'dxt5')},
                    terrain=TERRAIN, refs=['everest', 'uluru'])
    cm.button(NAME, TERRAIN, pitch=60, frame=0.95, target_z=2.0, contrast=1.3)
    cm.notes(NAME,
             'depth (1/6 of the width instead of 1/18), the rim (28 units, 0.25 of Everest), the terraces and the rays (wider and brighter than real, so they survive at 120 px)',
             'the floor cannot lie below the terrain: it sits 1.5 above it and reads as deep only through its darker paint and the baked sun shadow; the rays stop at the plot edge',
             'whether the ray decal at +2.5 clears the bumps of the real lunar terrain and sorts well against units; how the game colours the rocky texture the Moon uses')


if __name__ == '__main__':
    build()
