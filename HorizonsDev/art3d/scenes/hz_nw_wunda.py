# -*- coding: utf-8 -*-
"""Wunda Crater (Umbriel, terrain UMBRIEL) - a dark crater whose floor holds a bright ring.

The mod's Umbriel terrain is BRIGHT white-grey (222, 218, 217), whereas the real Umbriel is one of the darkest moons;
so the landmark brings its own dark ground: a charcoal crater with a dark ejecta apron that fades into the white
terrain, and the pale ring on the floor - bright on dark on bright, contrast is the point.
* 'crater' (opaque): a polar heightfield (48 segments) - a rounded rim 13 units high at radius 63 (crater 126 across,
  70 percent of the plot), inner wall down to a flat floor at z 2 (the floor must stay above the terrain, which
  would hide anything below z 0), a broad concave outer flank sinking under the ground (-4) by radius 89. Baked 512 DXT1: charcoal
  with a faint brown tint inside, the ejecta on the outer flank fading to the terrain's grey, softened small craters, and the ring (radii 21-42, slightly out of round and patchy: outer edge two thirds of the crater's
  width, band one sixth) in cream white with frosted, fuzzy edges. Ambient occlusion baked.
* 'apron' (blend, z 0.5): the dark ground beyond the rim, fully dark where the flank dips under the terrain and
  fading to nothing at radius 89, with a few small soft craters.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import _m5_common as c5  # noqa: E402  M5's private helpers
import _m4_common as cm  # noqa: E402  slope_rim_ragged (rough-ground fix by M4, 2026-11-13)
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_nw_wunda'
RIM, RIM_H, FLOOR_R, FLOOR_Z = 63.0, 13.0, 47.0, 2.0
RING0, RING1 = 21.0, 42.0
SMALL = [(-70, -52, 7), (72, 48, 6), (-58, 66, 5), (80, -30, 5), (40, -78, 4.5), (-84, 18, 4)]


def height(X, Y, R, TH):
    n = c5.fbm2(np.cos(TH) * 2.0, np.sin(TH) * 2.0, 1.0, 3, 3)
    rim_h = RIM_H + 3.0 * (n - 0.5)
    inner = FLOOR_Z + (rim_h - FLOOR_Z) * tk.smoothstep(FLOOR_R, RIM + 1.0, R) ** 1.2
    t = np.clip((89.0 - R) / (89.0 - RIM), 0, 1)
    outer = -4.0 + (rim_h + 4.0) * t ** 2.2
    H = np.where(R <= RIM, inner, outer)
    floor_n = c5.fbm2(X / 14.0, Y / 14.0, 1.0, 3, 4)
    return H + (R < FLOOR_R) * 0.8 * (floor_n - 0.5)


def ring_mask(X, Y):
    R = np.hypot(X, Y)
    n = c5.fbm2(X / 9.0, Y / 9.0, 1.0, 4, 6)
    th = np.arctan2(Y, X)
    wob = c5.fbm2(np.cos(th) * 3.0, np.sin(th) * 3.0, 1.0, 3, 7) - 0.5     # ring a little out of round
    R = R * (1 + 0.06 * wob)
    fz = 3.0 + 4.0 * n                       # frosted, fuzzy edge width
    patch = c5.fbm2(X / 6.0, Y / 6.0, 1.0, 3, 8)
    return tk.smoothstep(RING0 - fz, RING0 + fz, R) * tk.smoothstep(RING1 + fz, RING1 - fz, R) * (0.65 + 0.5 * patch)


def small_craters(X, Y):
    """darkening/brightening pattern of a few softened craters (returns brightness multiplier)."""
    m = np.ones(np.shape(X))
    for (cx, cy, r) in SMALL:
        d = np.hypot(X - cx, Y - cy) / r
        m = m * (1 - 0.35 * np.exp(-(d / 0.7) ** 2)) * (1 + 0.25 * np.exp(-((d - 1.0) / 0.25) ** 2))
    return m


def shader_factory(m):
    probe = tk.HeightProbe(m, res=256)

    def shader(S):
        P, N = S['P'], S['N']
        X, Y = P[:, 0], P[:, 1]
        n = tk.fbm(P, 1 / 8.0, 4, 11)
        dark = tk.ramp(n, [(0.0, '#36322e'), (0.5, '#45413c'), (1.0, '#544f49')])
        ring = tk.ramp(n, [(0.0, '#d2cbbb'), (1.0, '#f2ecdf')])
        R = np.hypot(X, Y)
        ejecta = tk.ramp(n, [(0.0, '#8c8780'), (0.5, '#a39e97'), (1.0, '#bab5ae')])
        col = tk.mix(dark, ejecta, tk.smoothstep(RIM + 1.0, 75.0, R + 5.0 * (n - 0.5)))
        col = tk.mix(col, ring, np.clip(ring_mask(X, Y), 0, 1))
        col = col * small_craters(X, Y)[:, None]
        ao = probe.ao(P, N, radius=30.0, dirs=10, steps=8)
        return col * (0.55 + 0.45 * ao)[:, None]
    return shader


def apron_texture(size=256):
    X, Y = c5.texel_world(size, 89.0, 89.0)
    R = np.hypot(X, Y)
    n = c5.fbm2(X / 10.0, Y / 10.0, 1.0, 4, 11)
    col = c5.ramp2(n, [(0.0, '#8c8780'), (0.5, '#a39e97'), (1.0, '#bab5ae')]) * small_craters(X, Y)[..., None]
    n2 = c5.fbm2(X / 25.0, Y / 25.0, 1.0, 3, 12)
    a = tk.smoothstep(89.0, 76.0, R + 10.0 * (n2 - 0.5)) * 0.9
    return c5.rgba(col, a)


def build():
    radii = [6, 12, 17, 21, 25, 29, 33, 37, 41, 44, 47, 50, 53, 56, 59, 61, 63, 65, 67, 70, 74, 78, 82, 86, 89]
    m = c5.polar_field(radii, 48, height)
    img = tk.bake(m, 512, shader_factory(m))
    # review 2026-11-13 (r6-3d): apron decal at z 2.5 (was 0.5) - flat plots rise up to 2 above their centre
    apron = c5.polar_field([66, 74, 80, 85, 89], 48, lambda X, Y, R, TH: np.full(np.shape(X), 2.5))
    apron.f = apron.f[48:]                      # drop the centre fan: the crater covers it
    keep = np.unique(apron.f)
    remap = -np.ones(len(apron.v), np.int64)
    remap[keep] = np.arange(len(keep))
    apron = mk.Mesh(apron.v[keep], remap[apron.f], uv=apron.uv[keep], n=apron.n[keep])
    # rough-ground rule 2026-11-13 (fix by M4): the crater's outer flank slopes outward and down to -34 (was -4)
    m = cm.slope_rim_ragged(m, 68.0, amp=3.0)
    parts = [nifkit.Part('crater', m, NAME + '.dds'),
             nifkit.Part('apron', apron, NAME + '_apron.dds', kind='blend')]
    print(mk.budget([m, apron]))
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_apron.dds': (apron_texture(), 'dxt5')},
                        terrain='umbriel', refs=['uluru'])
    c5.button(NAME, 'umbriel', target=(0.0, 4.0, 0.0), dist=270.0, pitch=62.0)
    c5.write_notes(NAME,
                   'contrast: the crater and its apron are near-black charcoal and the ring a bright cream band with frosted edges; the bowl is 12 units deep under a 14-unit rounded rim (Wunda is really a shallow 131 km crater), so it reads as a dark eye with a pale iris',
                   'the mod\'s Umbriel terrain is bright white, so the landmark carries its own dark ground that fades out at the plot edge (a dark stain on a white moon - the opposite of the real Umbriel); the crater floor sits 2 units above the ground because the terrain hides anything below z 0',
                   'whether the dark apron\'s soft fade looks natural against the real umbriel.dds blending, and whether the rim\'s 14 units read as a crater rather than a ring wall at the game camera')
    return d


if __name__ == '__main__':
    build()
