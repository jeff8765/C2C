# -*- coding: utf-8 -*-
"""Monument Valley: the two Mittens and Merrick Butte on a red sand plain (brief: staging/AN/art_AN.tsv).

Part 'buttes' (opaque, 512 atlas): three lofted rock bodies - each one outline swept from a wide talus skirt (pale
orange Organ Rock debris, lower third) up a sheer rust-red De Chelly cliff to a thin dark caprock - plus the two
thumbs, free-standing spires beside the Mittens' palms with a wide gap so the mitten reads from above.
Part 'sand' (blended decal, 256 DXT5, 2.5 above the ground): the red sand plain with sage dots, its edge ragged and
fading to nothing so it lies on desert, scrub and badland alike.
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
import _m1_common as cm  # noqa: E402

NAME = 'hz_nw_monument_valley'
TERRAINS = ['desert', 'scrub', 'badland']


def butte_profile(H, talus_top, skirt, cliff_amp=1.0, taper=0.0):
    """(z, offset, noise) levels: concave talus skirt from -4 to talus_top, then a sheer cliff to H."""
    # rim fix 2026-11-13 (M3): the talus no longer ends in an open edge at -4 - it keeps sloping out and down to -34
    prof = [(-34.0, skirt + 16.4, 2.0)]
    for t in np.linspace(0, 1, 7):
        z = -4 + (talus_top + 4) * t
        prof.append((z, skirt * (1 - t) ** 1.7 + 0.4, 1.8 * (1 - t) + 0.6))
    for t in np.linspace(0, 1, 6)[1:]:
        z = talus_top + (H - 3.2 - talus_top) * t
        prof.append((z, -taper * t, cliff_amp))
    prof += [(H - 2.8, 0.35 - taper, 0.5), (H, -0.4 - taper, 0.5)]
    return prof


def build_mesh():
    parts = []
    # name, centre, palm (w, d), H, thumb (w, d, H frac, gap)
    for i, (cx, cy, w, d, H, thumb) in enumerate([
            (-46.0, 32.0, 25.0, 13.0, 72.0, (9.0, 8.5, 0.88, 7.5)),        # West Mitten
            (20.0, 46.0, 23.0, 12.5, 66.0, (8.5, 8.0, 0.86, 7.5)),         # East Mitten
            (40.0, -36.0, 40.0, 22.0, 48.0, None)]):                        # Merrick Butte
        talus = 0.32 * H
        palm = cm.blob(w, d, n=36 if thumb else 40, power=7.0, noise=0.04, seed=11 + i, rot=6 * (i - 1))
        m = cm.loft(palm, butte_profile(H, talus, 16.0 if thumb else 18.0, 1.0, 0.6), cx, cy, seed=3 + i,
                    rfreq=1 / 7.0, top='dome', top_h=0.8, top_r=0.6)
        parts.append(cm.tag(m, talus / 100.0, H / 100.0))
        if thumb:
            tw, td, hf, gap = thumb
            th = H * hf
            ol = cm.blob(tw, td, n=16, power=2.6, noise=0.08, seed=31 + i)
            tx = cx + w / 2 + gap + tw / 2
            t = cm.loft(ol, butte_profile(th, talus, 10.0, 0.7, 1.6), tx, cy + 1.0, seed=7 + i,
                        rfreq=1 / 6.0, top='dome', top_h=2.5, top_r=0.5)
            parts.append(cm.tag(t, talus / 100.0, th / 100.0))
    # the Three Sisters: a row of thin spires on one small talus cone, front left (scale, not to confuse)
    base = cm.loft(cm.blob(22, 9, n=18, power=2.2, noise=0.1, seed=41),
                   [(-34, 24, 1.5), (-4, 10, 1.5), (0, 8, 1.5), (4, 4.5, 1.2), (8, 1.5, 0.8), (10, 0.3, 0.5)], -50, -42, seed=9,
                   top='dome', top_h=1.0)
    parts.append(cm.tag(base, 0.10, 0.12))
    for k, (dx, h) in enumerate([(-7, 30), (0, 36), (7, 26)]):
        s = cm.loft(cm.blob(4.6, 4.6, n=10, power=2.0, noise=0.1, seed=50 + k),
                    [(6, 1.2), (12, 0.2), (h * 0.6, -0.4), (h - 2, -0.9), (h, -1.2)], -50 + dx, -42, seed=12 + k,
                    top='dome', top_h=1.8, top_r=0.4)
        parts.append(cm.tag(s, 0.10, h / 100.0))
    m = mk.merge(parts)
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)                         # rim fix (M3): only deep talus feet are clipped
    return m.crease_normals(38.0)


SAND = '#a8522a'          # (180, 95, 55) deepened: the game's desert is already orange (159, 101, 23)
TALUS = '#c07444'         # (200, 130, 80), a little redder so it does not read pink
CLIFF = '#a8441e'         # (160, 65, 35), a little more saturated
CAP = '#5e3a2a'           # darker than (110, 60, 40) so the cap reads


def rock_shader(S):
    P, N, Ct = S['P'], S['N'], S['C']
    z = P[:, 2]
    talus_top, top = Ct[:, 0] * 100, Ct[:, 1] * 100
    n1 = tk.fbm(P, 1 / 6.0, 3, 21)
    # talus: pale orange debris with darker gullies (streaks running down the slope)
    gully = tk.fbm(P * np.array([1.0, 1.0, 0.15]), 1 / 3.0, 3, 5)
    tal = tk.mix(np.tile(tk.C(TALUS), (len(P), 1)), tk.C('#9a5534'), tk.smoothstep(0.55, 0.75, gully) * 0.6)
    tal = tk.mix(tal, tk.C(SAND), tk.smoothstep(talus_top * 0.45, -2, z))           # foot: into the plain's sand
    tal = tk.mix(tal, tk.C('#7f8a68'), (tk.fbm(P, 1 / 2.0, 2, 77) > 0.7) * (z < talus_top * 0.6) * 0.6)  # sage
    # cliff: rust red, lighter orange near its foot, dark desert-varnish streaks hanging from the top
    streak = tk.fbm(P * np.array([1.0, 1.0, 0.06]), 1 / 1.6, 3, 9)
    rel = np.clip((z - talus_top) / np.maximum(top - talus_top, 1), 0, 1)
    cl = tk.mix(np.tile(tk.C('#c0663a'), (len(P), 1)), tk.C(CLIFF), tk.smoothstep(0.0, 0.35, rel))
    cl = tk.mix(cl, tk.C('#5a2c1c'), tk.smoothstep(0.58, 0.8, streak) * (0.3 + 0.5 * rel))
    bed = 0.5 + 0.5 * np.sin(z * 0.9 + 3 * tk.fbm(P, 1 / 14.0, 2, 4))
    cl = cl * (0.96 + 0.06 * bed)[:, None]
    col = tk.mix(tal, cl, tk.smoothstep(talus_top - 1.5, talus_top + 0.8, z + 1.5 * (n1 - 0.5)))
    # caprock band and the top
    col = tk.mix(col, tk.C(CAP), tk.smoothstep(top - 3.6, top - 2.6, z))
    flat_top = (N[:, 2] > 0.6) & (z > top - 3)
    col[flat_top] = tk.mix(col[flat_top], tk.C('#6d5a3e'), 0.4 * tk.fbm(P[flat_top], 1 / 3.0, 2, 8))
    col = col * (0.85 + 0.25 * n1)[:, None]
    ao = PROBE.ao(P, N, radius=24, dirs=10, steps=8, strength=0.9)
    shade = 0.55 + 0.45 * ao
    shade = shade + (1 - shade) * tk.smoothstep(9, 2, z) * 0.7          # no dark moat where the talus meets the sand
    return np.clip(col * shade[:, None], 0, 1)


def sand_texture(res=256, size=176.0):
    P = cm.decal_points(res, size)
    n = tk.fbm(P, 1 / 22.0, 4, 3)
    col = tk.mix(np.tile(tk.C(SAND), (len(P), 1)), tk.C('#c26a36'), tk.smoothstep(0.35, 0.75, n))
    rip = 0.5 + 0.5 * np.sin(P[:, 0] * 0.5 + P[:, 1] * 0.25 + 6 * tk.fbm(P, 1 / 30.0, 2, 4))
    col = col * (0.93 + 0.08 * rip)[:, None]
    sage = tk.noise3(P, 1 / 1.4, 61) * (0.6 + 0.6 * tk.fbm(P, 1 / 25.0, 2, 62))
    col = tk.mix(col, tk.C('#76805e'), tk.smoothstep(0.62, 0.7, sage) * 0.7)
    # alpha: the red sand gathers around the buttes and streams off them with the wind (WSW -> ENE), so the patch
    # has no rug-like outline; the outer zone drifts to an orange-brown between desert, scrub and badland
    wx, wy = np.cos(0.35), np.sin(0.35)
    warp = (tk.fbm(P, 1 / 14.0, 3, 71) - 0.5) * 16
    a = np.zeros(len(P))
    for cx, cy, rad in [(-38, 30, 34), (28, 44, 32), (40, -36, 34), (-50, -42, 18), (-5, 2, 36)]:
        dx, dy = P[:, 0] - cx, P[:, 1] - cy
        along, across = dx * wx + dy * wy, -dx * wy + dy * wx
        r = np.hypot(np.where(along > 0, along * 0.55, along), across * 1.15) + warp
        a = 1 - (1 - a) * (1 - tk.smoothstep(rad + 16, rad - 6, r))
    streak = 0.75 + 0.25 * tk.fbm(P * np.array([1.0, 3.0, 1.0]), 1 / 8.0, 2, 72)
    a = np.clip(a * streak, 0, 1) * 0.9
    edge_x = np.clip((88 - np.abs(P[:, 0])) / 10, 0, 1) * np.clip((88 - np.abs(P[:, 1])) / 10, 0, 1)
    a = a * edge_x
    col = tk.mix(col, tk.C('#8f5c34'), (1 - tk.smoothstep(0.2, 0.85, a)) * 0.6)
    img = np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)
    return img


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, rock_shader, ss=2)
    m.c = None
    deck = cm.ground_decal(176.0, n=12, z=2.5)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('buttes', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('sand', deck, NAME + '_sand.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_sand.dds': (sand_texture(), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
