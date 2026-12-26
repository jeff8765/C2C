# -*- coding: utf-8 -*-
"""The README's worked example: a red sandstone butte with a talus apron (about 30 lines)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import landmark, nifkit, meshkit as mk, texkit as tk

NAME = 'hz_example_butte'
X, Y = mk.field(40, 40, 170)                                 # 40 x 40 grid over 170 x 170 units (plot = 180)
r = np.hypot(X, Y * 1.4)                                     # an oval footprint, longer east-west
cliff = mk.edge_falloff(X, Y * 1.4, 34, 40)                  # 1 inside r = 34, 0 beyond r = 40: a steep wall
apron = np.clip((70 - r) / 36, 0, 1) ** 1.5                  # a talus slope out to r = 70
H = 58 * cliff + 12 * apron                                  # 58 units of cliff on 12 of talus (Everest's model: 114)
H += 3 * (tk.fbm(tk.p3(X, Y), 1 / 14.0, 3, 1).reshape(X.shape) - 0.5) * (H > 1)
H = np.where(H < 0.5, -4.0, H)                               # off the landmark: sink under the terrain
m = mk.heightfield(H, 170, skirt=4, uv=False).crease_normals(50)
m = mk.box_unwrap(m, texels=512)                             # atlas: cliffs get their own charts
probe = tk.HeightProbe(m)

def shader(S):
    P, N = S['P'], S['N']
    col = tk.bands(P[:, 2] + 3 * tk.fbm(P, 1 / 25.0, 2, 4), [10, 22, 34, 46, 54],
                   ['#9a5a3a', '#b8683f', '#c98a5c', '#a5502f', '#c7774a', '#d9b08a'], soft=2.0)
    col = tk.mix(col, tk.C('#8a7a55'), (N[:, 2] > 0.8) * 0.5)          # flat ground: dusty scrub
    return col * (0.55 + 0.45 * probe.ao(P, N))[:, None]                 # baked ambient occlusion

img = tk.bake(m, 512, shader)
print(mk.budget(m))
landmark.finish(NAME, [nifkit.Part('butte', m, NAME + '.dds')], {NAME + '.dds': (img, 'dxt1')},
                terrain='desert', refs=['uluru', 'everest'])
