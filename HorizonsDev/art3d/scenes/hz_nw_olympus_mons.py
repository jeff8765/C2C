# -*- coding: utf-8 -*-
"""Olympus Mons: the largest volcano of the Solar System, a shield 600 km wide and 22 km high on Mars.

Brief (staging/AS/art_AS.tsv): a broad dome filling nearly the whole plot, about 80 percent of the game mountain;
a ring of sheer cliffs about a third of the total height all round its base (the basal scarp, up to 8 km high in
reality); a smooth, gently convex dome above; at the top five or six overlapping round calderas with flat floors and
steep walls, together a sixth of the dome's width, one larger than the rest; faint radial lava-flow ridges;
butterscotch dust, darker basalt streaks, dark caldera floors, rust-brown cliffs; a lobed, grooved aureole beyond the
scarp on one side (north-west, as on Mars).

One opaque part (512 DXT1, planar uvs: the only steep faces are the scarp and the caldera walls, a few units tall):
a polar heightfield (96 segments x 30 rings, dense at the summit and the scarp). Summit 44 units (Everest's model
114, Kilimanjaro 57), scarp 8-21 high at r = 66-78 with a wandering, lobed outline, the scarp foot sunk to -4; in the
north-west the aureole's low grooved lobes (up to 4 units) reach out to r = 88.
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

NAME = 'hz_nw_olympus_mons'
TERRAINS = ['martian_plains', 'martian_barren', 'martian_rocky']
SIZE = 178.0
H = 44.0            # summit (lower than the brief's 80 percent: at that height a dome this wide reads as a bun)
SC = 17.0           # top of the basal scarp
RD = 72.0           # mean radius of the scarp
CALDERAS = [(2.0, -1.0, 13.0, 10.0), (-10.0, 7.0, 7.0, 7.0), (10.5, 9.5, 6.5, 6.0), (-5.0, -12.5, 6.0, 6.5),
            (-14.0, -4.0, 5.0, 4.5), (9.5, -12.0, 4.5, 4.5)]
AUR = np.radians(135.0)     # direction of the aureole (north-west)


def scarp_radius(a):
    return RD + 3.0 * np.sin(3 * a + 0.4) + 2.2 * np.cos(5 * a + 1.3) + 1.5 * np.sin(9 * a + 0.7) + 0.8 * np.cos(14 * a)


DRAPE = np.radians(10.0)    # the sector (east) where younger lava flows have buried the scarp


def scarp_height(a):
    """The scarp is not even: 9-24 units high around the shield, and buried under flows in the east."""
    n = cm.fbm2(np.cos(a) * 2.0, np.sin(a) * 2.0, 1.0, 3, 61)
    return SC * (0.45 + 0.75 * n)


def drape(a):
    da = np.abs(np.angle(np.exp(1j * (a - DRAPE))))
    return tk.smoothstep(0.75, 0.35, da)


def aureole(X, Y):
    """0..1 lobes of grooved landslide terrain beyond the scarp, on the north-west side."""
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    da = np.angle(np.exp(1j * (a - AUR)))
    lobe = tk.smoothstep(1.1, 0.4, np.abs(da)) * tk.smoothstep(scarp_radius(a) - 1, scarp_radius(a) + 3, r)
    lobe = lobe * tk.smoothstep(89.0, 82.0, r + 6 * np.cos(da * 5))
    return lobe


def heights(X, Y):
    r = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    rs = scarp_radius(a)
    # the dome: gently convex from the summit to the scarp top
    u = np.clip(r / rs, 0, 1)
    sc = scarp_height(a)
    dr = drape(a)
    dome = sc + (H - sc) * (1 - u ** 1.25) ** 1.1            # a broad shield: long, faint, nearly straight flanks
    dome += 1.2 * (cm.fbm2(X, Y, 1 / 10.0, 2, 3) - 0.5)
    # faint radial lava-flow ridges
    flows = cm.fbm2(X + 9 * np.cos(a) * cm.fbm2(X, Y, 1 / 25.0, 2, 13), Y + 9 * np.sin(a) * cm.fbm2(X, Y, 1 / 25.0, 2, 14), 1 / 9.0, 2, 4)
    dome += 2.4 * (flows - 0.5) * tk.smoothstep(16, 32, r)
    # the calderas: overlapping flat-floored pits with steep walls
    lip = np.zeros(np.shape(X))
    for cx, cy, cr, dep in CALDERAS:
        d = np.hypot(X - cx, Y - cy)
        lip = np.maximum(lip, 1.3 * np.exp(-((d - 1.1 * cr) / (0.12 * cr + 0.8)) ** 2))
    dome = dome + lip
    for cx, cy, cr, dep in CALDERAS:
        d = np.hypot(X - cx, Y - cy)
        floor = H - dep
        dome = np.minimum(dome, floor + (dome - floor) * tk.smoothstep(0.8 * cr, 1.02 * cr, d))
    # the basal scarp: sheer, from its top down to -4 within 3 units - except in the east, where flows pour over
    # it as a steep apron reaching 12 units further out
    run = 3.0 + 11.0 * dr
    h = np.where(r <= rs, dome, sc - (sc + 4.0) * np.clip((r - rs) / run, 0, 1) ** (1.0 - 0.4 * dr))
    # beyond it: sunk, except the aureole's low grooved lobes
    au = aureole(X, Y)
    groove = 0.5 + 0.5 * np.sin(a * 60.0 + 3 * cm.fbm2(X, Y, 1 / 12.0, 2, 9))
    h = np.where(r > rs + 3.0, np.maximum(-4.0, -4.0 + au * (6.5 + 2.0 * groove)), h)
    return h


def shader(S):
    P, N = S['P'], S['N']
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    rs = scarp_radius(a)
    n1 = tk.fbm(P, 1 / 5.0, 3, 11)
    n2 = tk.fbm(P, 1 / 18.0, 3, 12)
    # dome: butterscotch dust with darker lobate lava flows (long in the radial direction, wiggly, broken)
    wig = 1.6 * tk.fbm(P, 1 / 14.0, 2, 23)
    q = np.c_[r * 0.08, (a + 0.35 * wig) * 7.0, np.zeros(len(P))]
    streak = tk.fbm(q, 1.0, 3, 21) * 0.65 + tk.fbm(P, 1 / 7.0, 2, 22) * 0.35
    dome = tk.mix(np.tile(tk.C('#a4562c'), (len(P), 1)), tk.C('#b86a38'), n2)
    dome = tk.mix(dome, tk.C('#6a3a2a'), tk.smoothstep(0.53, 0.66, streak) * 0.6 * tk.smoothstep(20, 34, r))
    dome = tk.mix(dome, tk.C('#c88a58'), tk.smoothstep(0.42, 0.3, streak) * 0.35)      # pale dust between flows
    dome = dome * (0.92 + 0.14 * n1)[:, None]
    # calderas: dark floors, rusty walls
    inpit = np.zeros(len(P))
    for cx, cy, cr, dep in CALDERAS:
        d = np.hypot(x - cx, y - cy)
        inpit = np.maximum(inpit, tk.smoothstep(1.02 * cr, 0.85 * cr, d))
    wallc = tk.mix(np.tile(tk.C('#6a3e2a'), (len(P), 1)), tk.C('#4a2c20'), n1)
    floorc = tk.mix(np.tile(tk.C('#2e1e18'), (len(P), 1)), tk.C('#3c2820'), n2)
    pit = tk.mix(wallc, floorc, tk.smoothstep(0.6, 0.85, N[:, 2]))
    col = tk.mix(dome, pit, inpit * tk.smoothstep(H - 0.5, H - 2.5, z))
    # the scarp: rust-brown cliff with horizontal lava layers
    cliff = tk.smoothstep(0.6, 0.3, N[:, 2]) * (r > rs - 4) * (1 - drape(a))
    layers = 0.5 + 0.5 * np.sin(z * 1.3 + 2 * n2)
    cliffc = tk.mix(np.tile(tk.C('#5e3424'), (len(P), 1)), tk.C('#3e2218'), layers * 0.7) * (0.85 + 0.3 * n1)[:, None]
    col = tk.mix(col, cliffc, cliff)
    # a darker band of talus at the scarp foot, then the aureole's grooved orange ground melting into the plain
    groove = 0.5 + 0.5 * np.sin(a * 60.0 + 3 * tk.fbm(P, 1 / 12.0, 2, 9))
    aur = tk.mix(np.tile(tk.C('#94502e'), (len(P), 1)), tk.C('#b06a3a'), groove)
    out = (r > rs + 1.5) & (drape(a) < 0.5)
    col = np.where(out[:, None], aur, col)
    col = tk.mix(col, cm.terrain_rgb(TERRAINS[0]), tk.smoothstep(1.0, -3.0, z) * 0.8)
    # caldera lips: a pale rim of fresh rock around each pit, so the pits read as holes from above
    lipm = np.zeros(len(P))
    for cx, cy, cr, dep in CALDERAS:
        d = np.hypot(x - cx, y - cy)
        lipm = np.maximum(lipm, np.exp(-((d - 1.08 * cr) / 1.6) ** 2))
    col = tk.mix(col, tk.C('#d49a68'), lipm * 0.6 * (z > H - 3))
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.95)
    shd = PROBE.shadow(P, N, soft=1.5)
    # strong shading in the calderas and on the scarp (where the depth and the cliff must read); soft elsewhere
    deep = np.clip(inpit + cliff, 0, 1)
    shade = (0.75 + 0.25 * ao) * (1 - deep) + (0.4 + 0.6 * ao) * (0.45 + 0.55 * shd) * deep
    col = col * shade[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    radii = cm.graded_radii([(0, 15, 9), (15, 66, 12), (66, 78, 6), (78, 88, 3)])
    m = cm.polar_mesh(radii, 96, heights, skirt=2.0)
    m = cm.drop_sunk(m, z=-33.9)          # rough-ground rule: keep the -4 shelf, it becomes the outer slope
    m.crease_normals(50.0)
    cm.planar(m, SIZE)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    print(mk.budget(m))
    # rough-ground rule 2026-11-13: outside the escarpment's foot everything slopes outward and down to -34 (was a
    # -4 shelf with a vertical edge out to r 88); the escarpment itself stays a cliff
    m = cm.slope_rim_ragged(m, lambda a: scarp_radius(a) + 3.5, amp=2.0, power=1.3)
    parts = [nifkit.Part('volcano', m, NAME + '.dds', kind='opaque')]
    landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS[0], refs=['everest', 'uluru'])
    cm.extra_previews(NAME, TERRAINS)
    cm.button(NAME, TERRAINS[0], pitch=45, frame=1.0, target_z=25.0, contrast=1.2)
    cm.notes(NAME,
             'the height (44 units on a 144-unit shield, 1:3.3 - the real one is 1:27), the basal scarp (8-21 units, a third of the height, sheer except where flows bury it in the east) and the summit calderas (six pits 9-22 units wide)',
             'the shield had to end inside the plot, so the gentle outer slopes are short and the aureole is only a fringe in the north-west; the scarp height varies 9-24 units and is buried in one sector, a simplification of the real broken scarp',
             'how a 20-unit cliff ring meets the bumps of the Mars terrain (its foot is sunk 4 units), and whether three very different Mars terrains (grey rocky, orange plains, red barren) all sit well under the orange aureole')


if __name__ == '__main__':
    build()
