# -*- coding: utf-8 -*-
"""Shackleton: the crater on the Moon's south pole whose floor has not seen the Sun for billions of years.

Brief (staging/AS/art_AS.tsv): a perfectly round simple bowl (no peak, no terraces) about 75 percent of the plot,
smooth steep walls, depth exaggerated; the WHOLE interior near-black (20,22,28) whatever the game's light, a faint
bluish frost sheen on the floor (55,62,75); one third of the rim crest bright sunlit grey (195,193,187) as if lit by
a Sun skimming the horizon, the rest mid-grey (120,118,115); grey regolith around with small craters dark inside.

One opaque part (512 DXT1, planar uvs): a polar heightfield (88 x 26 rings). Rim crest 30 units at r = 58 (the
brief's one-third depth would be a 45-unit volcano from outside; 30 + a black interior reads as a pit), a parabolic
bowl to a small floor at +1, the outer flank reaching the ground at r = 82 and sunk to -4 by r = 88. The darkness is
PAINTED: the interior texture is near-black, so the game's sun can only lift it to a dark grey. The lit arc faces
north-east to east (the far side of the bowl from the game's camera and on the side of the game's sun, so the light
agrees with it): its crest and upper outer flank are bright, with a thin bright lip just inside the crest.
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

NAME = 'hz_nw_shackleton'
TERRAINS = ['lunar_highland', 'lunar_regolith']
R = 58.0            # rim crest radius
RIM = 30.0          # rim crest height
RF = 14.0           # small flat floor
RG = 82.0           # flank reaches the ground (a wide, low flank: a steep one reads as a pot)
RS = 88.0           # sunk to -4
FLOOR = 1.0
SIZE = 176.0
LIT_A = np.radians(40.0)      # centre of the sunlit arc (north-east)
LIT_W = np.radians(62.0)      # half-width of the arc (a third of the circumference)


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    crest = RIM + 1.2 * np.sin(3 * a + 0.5) + 0.8 * np.cos(7 * a)
    t = np.clip((r - RF) / (R - RF), 0, 1)
    bowl = FLOOR + (crest - FLOOR) * (0.55 * t ** 2 + 0.45 * t ** 1.3)    # smooth, steepening to the crest
    s = np.clip((r - R) / (RG - R), 0, 1)
    flank = crest * (1 - s) ** 2.6
    flank = np.where(r > RG, -4.0 * np.clip((r - RG) / (RS - RG), 0, 1), flank)
    flank += 1.0 * (cm.fbm2(X, Y, 1 / 8.0, 2, 5) - 0.5) * (r < RG - 2) * (r > R + 2)
    return np.where(r <= R, bowl, flank)


def lit_arc(a):
    """1 on the sunlit third of the rim, 0 elsewhere, soft ends."""
    da = np.abs(np.angle(np.exp(1j * (a - LIT_A))))
    return tk.smoothstep(LIT_W, LIT_W * 0.6, da)


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    n1 = tk.fbm(P, 1 / 4.0, 3, 11)
    n2 = tk.fbm(P, 1 / 15.0, 3, 12)
    lit = lit_arc(a)
    # --- interior: near-black, the floor with a faint bluish frost sheen
    inside = np.tile(tk.C('#14161c'), (len(P), 1)) * (0.85 + 0.3 * n1)[:, None]
    frost = tk.smoothstep(RF + 12, RF - 2, r) * tk.smoothstep(0.45, 0.75, n2) * (0.6 + 0.4 * n1)
    inside = tk.mix(inside, tk.C('#2a303c'), frost * 0.8)
    # a thin bright lip just inside the crest on the lit arc, a dim one elsewhere
    # the low Sun skims over the crest and lights a crescent on the upper inner wall of the lit side; the rest of
    # the rim keeps only a thin grey lip
    reach = 6.0 + 9.0 * lit * (0.7 + 0.3 * n2)
    lip = tk.smoothstep(R - reach, R - reach + 3.5, r) * (r <= R)
    lipcol = tk.mix(np.tile(tk.C('#5e5d5a'), (len(P), 1)), tk.C('#d0cec6'), lit)
    lipcol = lipcol * (0.75 + 0.45 * tk.fbm(P, 1 / 2.5, 3, 31))[:, None]      # rubble, not polished metal
    inside = tk.mix(inside, lipcol, lip * (0.5 + 0.5 * lit))
    # --- crest and outer flank: regolith grey, bright on the lit arc
    out_t = np.clip((r - R) / (RG - R), 0, 1)
    rego = tk.mix(np.tile(tk.C('#525252'), (len(P), 1)), tk.C('#646463'), n2)
    rego = rego * (0.85 + 0.3 * n1)[:, None]
    sun = tk.mix(np.tile(tk.C('#c8c6c0'), (len(P), 1)), tk.C('#e2e0d8'), n1)
    sunlit = lit * tk.smoothstep(0.45, 0.0, out_t)                      # bright at the crest, fading down the flank
    outside = tk.mix(rego, sun, sunlit)
    # small craters on the flank, dark inside on the same side as the big one's shadow
    sh, rim = cm.craterlets(P, n=12, rmin=1.5, rmax=3.5, extent=84, seed=3,
                            avoid=lambda cx, cy: not (R + 5 < np.hypot(cx, cy) < RG - 3))
    outside = outside * (1 + 0.4 * sh)[:, None] + 0.08 * rim[:, None]
    col = np.where((r <= R)[:, None], inside, outside)
    col = tk.mix(col, cm.terrain_rgb(TERRAINS[0]) * 0.8, tk.smoothstep(RG - 10, RS, r) * 0.7)
    ao = PROBE.ao(P, N, radius=30, dirs=10, steps=8, strength=0.8)
    shade = np.where(r <= R, 1.0, 0.75 + 0.25 * ao)
    # the flank turned away from the game's sun would go black in its light (ambient 0.3): a little fill there,
    # none on the lit arc, so the contrast stays where the brief wants it
    L = np.array([0.567, -0.434, 0.700]) / np.linalg.norm([0.567, -0.434, 0.700])
    lam = np.clip(N @ L, 0, 1)
    shade = shade * np.where(r > R, 1.0 + 0.3 * (1 - lam) * (1 - lit), 1.0)
    return np.clip(col * shade[:, None], 0, 1)


def build():
    global PROBE
    radii = cm.graded_radii([(0, RF, 4), (RF, R, 14), (R, RG, 6), (RG, RS, 2)])
    m = cm.polar_mesh(radii, 88, heights, skirt=3.0)
    m.crease_normals(55.0)
    cm.planar(m, SIZE)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m))
    parts = [nifkit.Part('crater', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS[0], refs=['everest', 'uluru'])
    cm.extra_previews(NAME, TERRAINS)
    cm.button(NAME, TERRAINS[0], pitch=60, frame=0.95, target_z=2.0, contrast=1.2)
    cm.notes(NAME,
             'the depth (a 30-unit rim around a bowl painted black) and the contrast: the interior is near-black paint, the sunlit third of the rim near-white',
             'the floor sits 1 unit above the terrain, so the pit is an illusion of paint and rim height; the lit arc is fixed to the north-east because the game sun never moves; the real rim is barely raised at all',
             'whether the game sun lifts the black paint into a grey that still reads as shadow, and whether the bright arc looks like light or like snow at the real zoom')


if __name__ == '__main__':
    build()
