# -*- coding: utf-8 -*-
"""Arrokoth (terrains TRANSNEPTUNIAN_SPACE, KUIPER_BELT_OBJECT) - a red contact binary floating above the plot.

Parts:
* 'body' (opaque): two lobes touching edge to edge, 105 units end to end (60 percent of the plot), shaped after the
  2026 revision (Porter et al., "The Shape of (486958) Arrokoth"): the big lobe Wenu a flattened but fairly thick
  pancake 64 x 60 x 38 units covered in a dozen low rounded mounds, the small lobe Weeyo roughly SPHERICAL (radius
  21.5) with one large round crater on its far end; volume ratio about 1.8 : 1 (study: about 2 : 1). The pair lies
  nearly flat (tilted 12 degrees towards the camera, turned 18 degrees), centred at z 49 like the mod's asteroids. Baked 512
  DXT1 (box_unwrap atlas): matte deep red-brown (150, 75, 55) with slight variation, a paler collar at the neck,
  dark crater floor.
* 'shadow' (blend, z 1): a faint dark disc under the body so it can be placed over its plot (README convention); on
  the khaki Kuiper-belt terrain it reads as a soft shadow, on black space it vanishes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import _m5_common as c5  # noqa: E402  M5's private helpers
import landmark  # noqa: E402
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402

NAME = 'hz_nw_arrokoth'
CZ = 49.0
BIG = dict(c=(-21.0, 0.0, 0.0), r=(32.0, 30.0, 19.0))
SMALL = dict(c=(30.0, 0.0, 0.0), r=(21.5, 21.5, 21.5))
NECK = np.array([9.8, 0.0, 0.0])
CRATER = np.array([30.0, 0.0, 0.0]) + 21.5 * np.array([0.75, -0.15, 0.6]) / np.linalg.norm([0.75, -0.15, 0.6])   # far end, towards the top
TILT, TURN = 12.0, 18.0


def rot():
    a, b = np.radians(TILT), np.radians(TURN)
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Rz = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]])
    return Rz @ Rx


def place(p):
    return np.asarray(p, np.float64) @ rot().T + np.array([0, 0, CZ])


def lobe(spec, seed, mounds=0, crater=None):
    m = mk.ellipsoid(*spec['r'], seg=48, rings=24)
    m.translate(*spec['c'])
    rng = np.random.RandomState(seed)
    if mounds:
        idx = rng.choice(len(m.v), mounds, replace=False)
        for i in idx:
            c = m.v[i].copy()
            d = np.linalg.norm(m.v - c, axis=1)
            r = rng.uniform(8.0, 11.0)
            m.v += m.n * (2.6 * np.clip(1 - (d / r) ** 2, 0, 1) ** 2)[:, None]
        m.smooth_normals()
    if crater is not None:
        d = np.linalg.norm(m.v - crater, axis=1)
        R = 10.5
        prof = -4.5 * np.clip(1 - (d / R) ** 2, 0, 1) + 1.2 * np.exp(-((d - R) / 2.0) ** 2)
        m.v += m.n * prof[:, None]
        m.smooth_normals()
    mk.displace(m, 0.9, 1 / 6.0, octaves=3, seed=seed + 10)
    return m


def body():
    a = lobe(BIG, 3, mounds=13)
    a.colors((1, 0, 0, 1))
    b = lobe(SMALL, 4, crater=CRATER)
    b.colors((0, 1, 0, 1))
    m = mk.merge([a, b])
    R = rot()
    m.v = m.v @ R.T + np.array([0, 0, CZ])
    m.n = m.n @ R.T
    return m


def shader(S):
    P, N, Cc = S['P'], S['N'], S['C']
    n = tk.fbm(P, 1 / 10.0, 4, 5)
    n2 = tk.fbm(P, 1 / 3.5, 3, 6)
    col = tk.ramp(0.7 * n + 0.3 * n2, [(0.0, '#5e2a1d'), (0.4, '#733626'), (0.7, '#86432f'), (1.0, '#985238')])
    # small lobe a touch darker / redder
    col = tk.mix(col, col * np.array([0.95, 0.9, 0.88]), Cc[:, 1])
    neck = np.linalg.norm(P - place(NECK), axis=1)
    col = tk.mix(col, tk.ramp(n2, [(0.0, '#c89276'), (1.0, '#e2b494')]), 0.9 * tk.smoothstep(17.0, 7.0, neck + 4 * (n - 0.5)))
    cr = np.linalg.norm(P - place(CRATER), axis=1)
    col = col * (1 - 0.35 * tk.smoothstep(9.0, 3.0, cr))[:, None]
    return col


def shadow_rgba(size=128):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5)
    u, v = xx / size * 2 - 1, yy / size * 2 - 1
    r = np.hypot(u, v)
    a = tk.smoothstep(1.0, 0.25, r) * 0.38
    return c5.rgba(np.broadcast_to(tk.C('#140c08'), a.shape + (3,)), a)


def build():
    m = body()
    mu = mk.box_unwrap(m, texels=512)
    img = tk.bake(mu, 512, shader)
    mu.c = None
    # review 2026-11-13 (r6-3d): shadow decal at z 2.5 (was 1.0) - flat plots rise up to 2 above their centre
    sh = c5.quad(0, 0, 2.5, 66.0, 44.0, (np.cos(np.radians(TURN)), np.sin(np.radians(TURN)), 0), (-np.sin(np.radians(TURN)), np.cos(np.radians(TURN)), 0))
    parts = [nifkit.Part('body', mu, NAME + '.dds'),
             nifkit.Part('shadow', sh, NAME + '_shadow.dds', kind='blend')]
    print(mk.budget([mu, sh]))
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_shadow.dds': (shadow_rgba(), 'dxt5')},
                        terrain=['transneptunian_space', 'kuiper_belt_object'], refs=['uluru'])
    c5.button(NAME, 'transneptunian_space', target=(0.0, 0.0, CZ), dist=215.0, pitch=50.0)
    c5.write_notes(NAME,
                   'size (105 units - the real thing is 36 km), the narrow neck with a pale collar, the big lobe\'s mounds, and the redness (deep brick red-brown so it reads on black space and on the khaki Kuiper-belt terrain); shape per the 2026 revision: a thick pancake joined to a near-sphere',
                   'two merged ellipsoids with noise and gaussian mounds rather than a sculpted shape; the game sun lights it like everything else (no faint low-angle sunlight)',
                   'whether a body floating at z 27-71 reads as hovering over its plot in the game (asteroids do the same) and whether the faint shadow disc helps on kbo.dds or looks like a stain')
    return d


if __name__ == '__main__':
    build()
