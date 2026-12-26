# -*- coding: utf-8 -*-
"""Betel (map resource BONUS_HZ_BETEL, round 7 batch TR): an areca palm with its nuts and a betel vine on a pole.

What stands on the plot (about 90 across, 62 high; plot = 180):
* One slender areca palm: a pale grey ringed trunk (exaggerated to 6-7 units across so it reads at game zoom), the
  smooth bright green crownshaft that marks the areca, and a small crown of eight arching feathery fronds (bright
  green strips with a herringbone of leaflets, double-sided). The fronds leave a gap toward the south so that the
  game camera sees the big bunch of ORANGE areca nuts hanging under the crownshaft - the signature colour.
* Beside it a short bamboo pole with a betel vine climbing it: a leafy green column with heart-shaped leaves
  standing out from it (double-sided).
* No ground of its own (the plot carries jungle, swamp or bamboo). Trunk, pole and vine stem run on down to
  z = -34 (the resource may stand on hills).
Parts: opaque plant + double-sided leaves, one 256 DXT1 texture.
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

NAME = 'hz_bn_betel'
TERRAINS = ['lush', 'grassland', 'muddy', 'marsh']
K_TRUNK, K_SHAFT, K_FROND, K_NUT, K_STALK, K_POLE, K_VINE, K_HEART = 0.1, 0.2, 0.3, 0.45, 0.55, 0.65, 0.75, 0.85
PALM = (-10.0, 2.0)
TOP = 56.0
POLE = (24.0, -12.0)


def palm():
    out = []
    x, y = PALM
    zs = np.array([-34.0, 0.0, 12.0, 24.0, 36.0, 46.0])
    bend = np.array([0.0, 0.0, 0.4, 1.2, 2.4, 3.4])
    pts = np.c_[x + bend, y - bend * 0.3, zs]
    out.append(B.tag(B.tube(pts, [3.6, 3.6, 3.4, 3.2, 3.0, 3.0], seg=8, cap=False), K_TRUNK))
    tx, ty = x + 3.4, y - 1.0
    shaft = B.column_profile([(45.5, 3.0), (47.0, 3.7), (52.0, 3.6), (TOP - 1.0, 3.0), (TOP + 1.0, 1.6)], seg=8,
                             cx=tx, cy=ty, top=True)
    out.append(B.tag(shaft, K_SHAFT))
    top = np.array([tx, ty, TOP])
    for k, deg in enumerate((-25.0, 15.0, 55.0, 95.0, 135.0, 175.0, 215.0)):   # no frond over the nuts (south)
        a = math.radians(deg)
        L = 34.0 if k % 2 else 38.0
        s = np.linspace(0, 1, 9)
        d = np.array([math.cos(a), math.sin(a)])
        lift = 12.0 if k % 2 else 9.0
        path = np.c_[top[0] + d[0] * L * s, top[1] + d[1] * L * s, top[2] + lift * s - (lift + 9.0) * s ** 2]
        w = 0.6 + 4.6 * np.sin(np.pi * np.clip(0.06 + 0.94 * s, 0, 1)) ** 0.6
        w[0] = 0.8
        r = B.ribbon(path, w)
        c = np.zeros((r.nvert, 4))
        c[:, 0] = K_FROND
        c[:, 1] = r.uv[:, 1]
        c[:, 2] = r.uv[:, 0]
        c[:, 3] = 0.5
        r.c = c
        out.append(r)
    # the nut bunch on the south side under the crownshaft: stalks and a heap of orange nuts
    bx, by, bz = tx + 1.0, ty - 8.0, 39.0
    out.append(B.tag(B.limb((tx + 0.5, ty - 2.5, 47.0), (bx, by, bz + 5.0), 1.3, 0.9, seg=5), K_STALK))
    rng = np.random.default_rng(4)
    for j in range(18):
        h = rng.uniform(0, 1)
        rr = 5.6 * (1 - 0.5 * h) * math.sqrt(rng.uniform(0.2, 1.0))
        a = rng.uniform(0, 2 * np.pi)
        sp = mk.ellipsoid(2.9, 2.9, 3.3, seg=7, rings=4)
        sp.translate(bx + rr * math.cos(a), by + rr * math.sin(a) * 0.8, bz - 6.0 + 12.0 * h)
        out.append(B.tag(sp, K_NUT, j / 20.0))
    core = B.blob(5.4, 4.6, 7.0, (bx, by, bz), seed=12, amt=0.15, seg=8, rings=5)
    out.append(B.tag(core, K_NUT, 0.9))
    return out


def heart(size):
    t = np.linspace(0, 2 * np.pi, 15, endpoint=False)
    x = 16 * np.sin(t) ** 3
    y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    pts = np.c_[x, -y + 5.0] * (size / 32.0)            # tip toward +y, notch at the stalk end (y ~ 0)
    m = mk.polygon([tuple(p) for p in pts], z=0.0)
    if m.face_normals()[:, 2].mean() < 0:
        m.f = m.f[:, ::-1].copy()
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def vine():
    out = []
    x, y = POLE
    out.append(B.tag(B.limb((x, y, -34.0), (x, y, 45.0), 1.7, 1.5, seg=6), K_POLE))
    col = B.column_profile([(-34.0, 2.0), (0.0, 2.4), (3.0, 6.0), (13.0, 8.0), (25.0, 7.6), (34.0, 6.0), (40.0, 3.0)],
                           seg=9, cx=x, cy=y, top=True, wobble=0.18, seed=6)
    col = mk.displace(col, 0.8, 1 / 3.0, 2, seed=8, mask=(col.v[:, 2] > 2).astype(float))
    out.append(B.tag(col, K_VINE))
    rng = np.random.default_rng(9)
    for j in range(20):
        z = 4.0 + 35.0 * (j + rng.uniform(0, 0.6)) / 20.0
        phi = math.degrees(2.4 * j) + rng.uniform(-15, 15)
        rad = 7.6 - 3.0 * max(0.0, (z - 30.0) / 10.0)
        lf = heart(rng.uniform(8.0, 10.0))
        lf.rotate_x(-rng.uniform(25, 45))
        lf.rotate_z(phi - 90.0)
        a = math.radians(phi)
        lf.translate(x + math.cos(a) * rad * 0.8, y + math.sin(a) * rad * 0.8, z)
        c = np.zeros((lf.nvert, 4))
        c[:, 0] = K_HEART
        c[:, 1] = 0.0
        c[:, 2] = 0.0
        c[:, 3] = 0.5
        lf.c = c
        out.append(lf)
    return out


def shader(S, probe):
    P, N, Cc = S['P'], S['N'], S['C']
    kind, ga, gb = Cc[:, 0], Cc[:, 1], Cc[:, 2]
    K = len(P)
    z = P[:, 2]

    def near(k):
        return (np.abs(kind - k) < 0.04)[:, None]
    # trunk: pale grey with dark leaf-scar rings
    ring = np.exp(-(((z / 3.1) % 1.0 - 0.5) / 0.12) ** 2)
    trunk = tk.mix(np.tile(tk.C('#cfc8b6'), (K, 1)), tk.C('#b9b29e'), tk.fbm(P, 1 / 2.0, 2, 3))
    trunk = tk.mix(trunk, tk.C('#6f685c'), ring * 0.8)
    trunk = trunk * (0.8 + 0.2 * tk.smoothstep(-2, 10, z))[:, None]
    shaft = tk.mix(np.tile(tk.C('#5aa23a'), (K, 1)), tk.C('#78b84a'), tk.fbm(P * [1, 1, 0.2], 1 / 1.5, 2, 5))
    # fronds: herringbone of leaflets with dark gaps and a pale midrib
    herr = ((ga * 26.0 - np.abs(gb - 0.5) * 3.2) % 1.0)
    leaflet = tk.smoothstep(0.0, 0.18, herr) * tk.smoothstep(1.0, 0.72, herr)
    frond = tk.mix(np.tile(tk.C('#2c6a1c'), (K, 1)), tk.C('#62b236'), leaflet)
    frond = tk.mix(frond, tk.C('#b8cf72'), np.exp(-((gb - 0.5) / 0.05) ** 2) * 0.8)
    frond = tk.mix(frond, tk.C('#a2a83e'), tk.smoothstep(0.75, 1.0, ga) * 0.35)        # sun-bleached tips
    nut = tk.mix(np.tile(tk.C('#f07a18'), (K, 1)), tk.C('#ffa630'), tk.fbm(P, 1 / 1.2, 2, 7))
    nut = tk.mix(nut, tk.C('#d0501a'), tk.smoothstep(0.65, 0.85, tk.fbm(P, 1 / 0.9, 2, 8)) * 0.5)
    stalk = np.tile(tk.C('#9aa848'), (K, 1))
    node = np.exp(-(((z / 7.0) % 1.0 - 0.5) / 0.05) ** 2)
    pole = tk.mix(np.tile(tk.C('#cbb46a'), (K, 1)), tk.C('#7d6a36'), node * 0.8)
    vn = tk.fbm(P, 1 / 1.4, 3, 11)
    vinec = tk.mix(np.tile(tk.C('#1f5a1c'), (K, 1)), tk.C('#3f8a2a'), tk.smoothstep(0.35, 0.7, vn))
    vinec = tk.mix(vinec, tk.C('#7cc04a'), tk.smoothstep(0.68, 0.8, tk.fbm(P, 1 / 0.8, 2, 13)) * 0.6)
    hearts = tk.mix(np.tile(tk.C('#3e9a2a'), (K, 1)), tk.C('#5fbf3c'), tk.fbm(P, 1 / 1.0, 2, 15))
    col = trunk
    for k, c in ((K_SHAFT, shaft), (K_FROND, frond), (K_NUT, nut), (K_STALK, stalk), (K_POLE, pole),
                 (K_VINE, vinec), (K_HEART, hearts)):
        col = np.where(near(k), c, col)
    ao = probe.ao(P, N, radius=14, dirs=8, steps=6, strength=0.5)
    shade = np.where(np.abs(kind - K_FROND) < 0.04, 1.0, 0.72 + 0.28 * ao)
    return np.clip(col * shade[:, None], 0, 1)


def build():
    meshes = palm() + vine()
    notes = 'Betel: areca palm with orange nut bunch (south side, a gap in the fronds above it) and a betel vine pole.'
    return B.build(NAME, meshes, shader, TERRAINS, notes=notes,
                   probe_filter=lambda c: (np.abs(c[:, 0] - K_FROND) > 0.04) & (np.abs(c[:, 0] - K_HEART) > 0.04))


if __name__ == '__main__':
    build()
    if len(sys.argv) > 1 and sys.argv[1] == 'review':
        B.review(NAME, TERRAINS)
