# -*- coding: utf-8 -*-
"""Yerba Mate (map resource BONUS_HZ_YERBA_MATE, round 7 batch TR): three pruned yerba mate shrubs on red earth.

What stands on the plot (about 90 across, 40 high; plot = 180):
* Three bushy shrubs kept low and round by pruning: each a dense, lumpy, flat-topped dome of glossy dark green leaves
  (dark bottle green with pale glossy glints) on a few short grey-brown stems. They differ from the game's forest
  and jungle trees by form (wide, low, clipped domes on visible stems, no tall trunk) and by the glints.
* A small drying rack in the north-east: four posts, two rails and cross sticks, with one cut leafy branch (lighter,
  yellowish drying green) lying across it.
* A soft patch of the red earth (terra roja) yerba grows on, as one blended decal at z 3 with a ragged edge, no
  wider than the clump: it separates the dark shrubs from dark lush / muddy / marsh ground.
* Stems and posts run on down to z = -34 (the resource may stand on hills); the foliage starts above the ground.
Parts: opaque plant (256 DXT1) + blended ground decal (128 DXT5).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402
import _r7_mod_b_common as B  # noqa: E402

NAME = 'hz_bn_yerba_mate'
TERRAINS = ['lush', 'muddy', 'marsh']
K_STEM, K_LEAF, K_WOOD, K_BRANCH = 0.1, 0.3, 0.6, 0.8
SHRUBS = [(-25.0, -10.0, 17.0, 27.0), (23.0, -16.0, 15.5, 24.0), (-2.0, 22.0, 19.0, 30.0)]   # x, y, radius, foliage height
RACK = (35.0, 17.0)


def shrub(k, x, y, r, h, rng):
    out = []
    z0 = 6.5                                                        # foliage starts here; stems below
    for j in range(3):
        a = 2 * np.pi * j / 3 + rng.uniform(-0.4, 0.4)
        bx, by = x + 2.2 * math.cos(a), y + 2.2 * math.sin(a)
        tx, ty = x + 5.5 * math.cos(a), y + 5.5 * math.sin(a)
        out.append(B.tag(B.tube([(bx, by, -34.0), (bx, by, 0.0), (tx, ty, z0 + 6)], [1.6, 1.6, 1.0], seg=5), K_STEM))
    cz = z0 + h / 2
    blobs = [((x, y, cz + h * 0.08), (r * 0.62, r * 0.6, h * 0.42))]
    a0 = rng.uniform(0, 2 * np.pi)
    for j in range(5):
        a = a0 + 2 * np.pi * j / 5 + rng.uniform(-0.25, 0.25)
        rr = r * rng.uniform(0.48, 0.58)
        blobs.append(((x + r * 0.58 * math.cos(a), y + r * 0.58 * math.sin(a), z0 + h * rng.uniform(0.36, 0.52)),
                      (rr, rr * 0.9, h * rng.uniform(0.3, 0.38))))
    cap = z0 + h * 0.93
    for j, (c, rad) in enumerate(blobs):
        e = B.blob(rad[0], rad[1], rad[2], c, seed=60 + 10 * k + j, amt=0.4, scale=1 / 3.5, seg=8, rings=5)
        zz = e.v[:, 2]
        e.v[:, 2] = np.where(zz > cap, cap + (zz - cap) * 0.3, zz)          # clipped, flat-topped
        e.v[:, 2] = np.maximum(e.v[:, 2], z0 - 0.5 + 0.0 * zz)
        e.smooth_normals()
        out.append(B.tag(e, K_LEAF, k / 10.0))
    return out


def rack():
    x0, y0 = RACK
    out = []
    L, W, Hh = 22.0, 12.0, 12.0
    ang = math.radians(-20.0)
    ax = np.array([math.cos(ang), math.sin(ang), 0.0])
    ay = np.array([-math.sin(ang), math.cos(ang), 0.0])
    c = np.array([x0, y0, 0.0])
    corners = [c + ax * sx * L / 2 + ay * sy * W / 2 for sx in (-1, 1) for sy in (-1, 1)]
    for p in corners:
        out.append(B.tag(B.limb(p + [0, 0, -34.0], p + [0, 0, Hh + 1.5], 1.5, 1.3, seg=5), K_WOOD))
    for sy in (-1, 1):                                              # the two long rails
        p0 = c + ay * sy * W / 2 - ax * (L / 2 + 1.5) + [0, 0, Hh]
        p1 = c + ay * sy * W / 2 + ax * (L / 2 + 1.5) + [0, 0, Hh]
        out.append(B.tag(B.limb(p0, p1, 1.1, 1.1, seg=5, cap_bottom=True), K_WOOD))
    for t in np.linspace(-0.4, 0.4, 4):                             # cross sticks
        p0 = c + ax * t * L - ay * (W / 2 + 1.2) + [0, 0, Hh + 1.6]
        p1 = c + ax * t * L + ay * (W / 2 + 1.2) + [0, 0, Hh + 1.6]
        out.append(B.tag(B.limb(p0, p1, 0.8, 0.8, seg=4, cap_bottom=True), K_WOOD))
    # one cut leafy branch lying across the rack, drying
    br = B.tube([c - ax * 12 + ay * 2 + [0, 0, Hh + 3.0], c + ax * 2 + [0, 0, Hh + 3.6], c + ax * 13 - ay * 2 + [0, 0, Hh + 3.0]],
                [0.9, 0.8, 0.5], seg=4)
    out.append(B.tag(br, K_WOOD))
    for j, t in enumerate((-7.0, 0.0, 7.0)):
        e = B.blob(7.5, 4.8, 2.6, tuple(c + ax * t + ay * (0.6 - 0.6 * j) + [0, 0, Hh + 4.2]), seed=90 + j, amt=0.3,
                   scale=1 / 3.0, seg=8, rings=4)
        e.rotate_z(0)
        v = e.v - (c + ax * t + [0, 0, Hh + 4.2])
        R = np.array([[math.cos(ang), -math.sin(ang), 0], [math.sin(ang), math.cos(ang), 0], [0, 0, 1]])
        e.v = v @ R.T + (c + ax * t + ay * (0.6 - 0.6 * j) + [0, 0, Hh + 4.2])
        e.smooth_normals()
        out.append(B.tag(e, K_BRANCH))
    return out


def decal():
    m = B.decal_disc(46.0, z=3.0, seg=32, rings=4, cx=0.0, cy=2.0, rx=1.0, ry=0.86)
    size = 128
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    X = (xx - 0.5) * 92.0
    Y = -(yy - 0.5) * 92.0
    r = np.hypot(X, Y / 0.86)
    a = np.arctan2(Y, X)
    P = tk.p3(X, Y)
    edge = 34.0 + 7.0 * (tk.fbm(tk.p3(np.cos(a) * 3, np.sin(a) * 3), 1.0, 3, 7).reshape(X.shape) - 0.5) * 2
    n1 = tk.fbm(P, 1 / 7.0, 4, 3).reshape(X.shape)
    n2 = tk.fbm(P, 1 / 2.0, 3, 5).reshape(X.shape)
    col = tk.mix(np.tile(tk.C('#8e3620'), (size * size, 1)), tk.C('#b44e2c'), n1.ravel()).reshape(size, size, 3)
    col = col * (0.85 + 0.25 * n2)[..., None]
    alpha = tk.smoothstep(edge + 4.0, edge - 7.0, r) * (0.8 + 0.2 * tk.smoothstep(0.3, 0.6, n2))
    img = np.zeros((size, size, 4))
    img[..., :3] = np.clip(col, 0, 1)
    img[..., 3] = np.clip(alpha * 0.92, 0, 1)
    img[..., 3][(xx < 0.02) | (xx > 0.98) | (yy < 0.02) | (yy > 0.98)] = 0.0
    return m, img


def shader(S, probe):
    P, N, Cc = S['P'], S['N'], S['C']
    kind = Cc[:, 0]
    K = len(P)
    z = P[:, 2]
    stem = tk.mix(np.tile(tk.C('#6a5e50'), (K, 1)), tk.C('#857868'), tk.fbm(P, 1 / 1.5, 2, 3))
    # glossy dark leaves: dark bottle green, leaf-sized mottling, pale glints where leaves face the sky and the sun
    lf = tk.fbm(P, 1 / 1.1, 3, 31)
    leaf = tk.mix(np.tile(tk.C('#1c4a20'), (K, 1)), tk.C('#3a7230'), tk.smoothstep(0.35, 0.7, lf))
    glint = tk.smoothstep(0.6, 0.72, tk.fbm(P, 1 / 0.7, 2, 37)) * tk.smoothstep(-0.3, 0.5, N[:, 2])
    leaf = tk.mix(leaf, tk.C('#b8e08c'), glint * 0.8)
    leaf = tk.mix(leaf, tk.C('#3f7a34'), tk.smoothstep(0.55, 0.95, N[:, 2]) * 0.35)
    wood = tk.mix(np.tile(tk.C('#7a5634'), (K, 1)), tk.C('#9a7046'), tk.fbm(P * [1, 1, 0.3], 1 / 1.0, 2, 41))
    dry = tk.mix(np.tile(tk.C('#6f7f2c'), (K, 1)), tk.C('#9a9a3c'), tk.smoothstep(0.35, 0.7, tk.fbm(P, 1 / 1.0, 2, 43)))
    col = stem
    col = np.where((np.abs(kind - K_LEAF) < 0.05)[:, None], leaf, col)
    col = np.where((np.abs(kind - K_WOOD) < 0.05)[:, None], wood, col)
    col = np.where((np.abs(kind - K_BRANCH) < 0.05)[:, None], dry, col)
    ao = probe.ao(P, N, radius=18, dirs=8, steps=6, strength=0.6)
    under = np.where(np.abs(kind - K_LEAF) < 0.05, 0.7 + 0.3 * tk.smoothstep(-0.8, 0.3, N[:, 2]), 1.0)
    return np.clip(col * ((0.6 + 0.4 * ao) * under)[:, None], 0, 1)


def build():
    rng = np.random.default_rng(8)
    meshes = []
    for k, (x, y, r, h) in enumerate(SHRUBS):
        meshes += shrub(k, x, y, r, h, rng)
    meshes += rack()
    notes = 'Yerba mate: three clipped shrubs on stems, a drying rack, a red-earth decal (z 3, blended, 128 DXT5).'
    return B.build(NAME, meshes, shader, TERRAINS, decal=decal(), notes=notes)


if __name__ == '__main__':
    build()
    if len(sys.argv) > 1 and sys.argv[1] == 'review':
        B.review(NAME, TERRAINS)
