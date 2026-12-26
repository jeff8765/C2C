# -*- coding: utf-8 -*-
"""Guano - map resource model, round 7 (brief: staging/TR/art_TR.tsv, hz_bn_guano).

A stepped knoll of dark brown coastal rock, every ledge and the domed top thickly crusted chalk white and pale yellow
with guano, white drips running down the dark risers; on the side facing the camera the diggers have cut the two
lower steps back into one tall face that shows the deposit's layers (pale yellow, ochre, buff, brown) above a trampled
working floor; a few seabirds (guanay cormorants: dark backs, white fronts) stand on the top and a ledge.
Stands on desert, barren, rocky, scrub, dunes and salt flats next to the sea, flat or hills: the dark risers carry it
on the pale grounds, the white crown on the dark ones. Every part runs down to -34 (hills).

Part 'guano' (opaque, one 256 DXT1 atlas; the bottom 32 rows are a swatch strip for the birds).
"""
import math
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
import _m1_common as m1  # noqa: E402
import _r7_mod_d_common as cm  # noqa: E402

NAME = 'hz_bn_guano'
TERRAINS = ['rocky', 'desert', 'salt_flats', 'scrub', 'dunes', 'barren']

# (z, offset beyond the top outline) bottom to top; 'r' = riser row, 't' = tread row (for the cut and the tags)
# review 1: five even steps read as a white layer cake - now three tall, irregular dark risers and a white crown
LEVELS = [(-34.0, 40.0, 'f'), (-8.0, 27.0, 'f'), (0.0, 22.0, 'r'),
          (10.0, 19.8, 't'), (11.0, 15.0, 'r'),
          (21.0, 13.2, 't'), (22.0, 8.6, 'r'),
          (31.0, 7.0, 't'), (32.0, 3.6, 'r'),
          (37.0, 2.0, 't')]
# the diggers' cut on the camera side: the rows of the two lower steps replaced by (z, offset) of a tall straight face
CUT = {3: (0.9, 13.4), 4: (2.2, 12.8), 5: (19.0, 12.0)}
CUT_DIR, CUT_HALF, CUT_SOFT = -100.0, 27.0, 11.0


def knoll():
    outline = m1.blob(46, 38, n=40, power=2.3, noise=0.10, seed=17, rot=-8)
    n = len(outline)
    nrm = m1.outline_normals(outline)
    ang = np.degrees(np.arctan2(outline[:, 1], outline[:, 0]))
    d = (ang - CUT_DIR + 180) % 360 - 180
    w = tk.smoothstep(CUT_HALF + CUT_SOFT, CUT_HALF, np.abs(d))            # 1 inside the cut sector
    rows, tags = [], []
    for k, (z, off, kind) in enumerate(LEVELS):
        zz = np.full(n, z)
        oo = np.full(n, off)
        if k in CUT:
            cz, co = CUT[k]
            zz = zz * (1 - w) + cz * w
            oo = oo * (1 - w) + co * w
        # rock noise: risers bulge in and out, a little more low down
        step = max(k - 2, 0) // 2                                       # the riser + tread pair this row belongs to
        P3 = np.c_[outline, np.full(n, step * 9.0)]
        amp = 3.2 if z > -1 else 4.0
        oo = oo + amp * (2 * tk.fbm(P3, 1 / 8.0, 3, 5 + step) - 1) * (1 - 0.7 * w * (k in CUT))
        shift = np.array([[(-1.5, 0.5), (1.8, 1.6), (-0.8, 3.0), (1.2, 4.0), (0.5, 4.5)][min(step, 4)]])
        q = outline + nrm * oo[:, None] + shift * (z > 0)
        rows.append(np.c_[q, zz])
        tags.append(np.stack([w * (k in CUT), np.full(n, 1.0 if kind == 't' else 0.0)], 1))
    # dome on the top outline
    last = rows[-1]
    ctr = last.mean(0)
    for f_, dz in ((0.62, 2.6), (0.25, 4.0)):
        r_ = ctr + (last - ctr) * f_
        r_[:, 2] = last[:, 2] + dz
        rows.append(r_)
        tags.append(np.stack([np.zeros(n), np.ones(n)], 1))
    apex = ctr.copy()
    apex[2] = last[:, 2].mean() + 4.6
    v = np.vstack(rows + [apex[None, :]])
    c = np.vstack(tags + [np.array([[0.0, 1.0]])])
    R = len(rows)
    f = []
    for k in range(R - 1):
        for j in range(n):
            a, b = k * n + j, k * n + (j + 1) % n
            f += [(a, b, b + n), (a, b + n, a + n)]
    A = R * n
    for j in range(n):
        f.append(((R - 1) * n + j, (R - 1) * n + (j + 1) % n, A))
    m = mk.Mesh(v, f)
    m.c = np.c_[c, np.zeros((len(c), 2))]
    if m.face_normals()[:, 2].mean() < 0:
        m.f = m.f[:, ::-1].copy()
    m.smooth_normals()
    return m


def bird(seed, facing):
    """A standing guanay cormorant, about 7.5 units tall: upright body, head, bill; strip t = 1 white front, 0 dark."""
    rng = np.random.default_rng(seed)
    body = mk.ellipsoid(1.9, 1.7, 3.0, seg=6, rings=4, z0=0.0)
    body.rotate_x(-12)                                          # leaning forward a little (forward = -y here)
    body.translate(0, 0, 2.2)
    head = mk.ellipsoid(1.05, 1.25, 1.0, seg=5, rings=3)
    head.translate(0, -0.6, 6.0)
    neck = mk.cylinder(0.8, 2.0, seg=5, caps=False, z0=4.2)
    neck.translate(0, -0.4, 0)
    bill = mk.cone(0.35, 2.0, seg=3, cap=False)
    bill.rotate_x(90)                                           # point along -y
    bill.translate(0, -1.7, 6.0)
    fwd = np.array([0.0, -1.0, 0.0])
    for part, kind in ((body, 'body'), (neck, 'neck'), (head, 'head'), (bill, 'bill')):
        if part.n is None:
            part.smooth_normals()
        if kind in ('body', 'neck'):
            front = np.clip(part.n @ fwd, -1, 1)
            t = np.clip(0.5 + 0.9 * front, 0, 1) * np.where(part.v[:, 2] > 1.0, 1.0, 0.6)
            cm.strip_uv(part, 0.02, 0.30, t)
        elif kind == 'head':
            cm.strip_uv(part, 0.02, 0.30, np.zeros(part.nvert))
        else:
            cm.strip_uv(part, 0.33, 0.38, np.full(part.nvert, 0.5))
    m = mk.merge([body, neck, head, bill])
    m.scale(1.35 + rng.uniform(-0.08, 0.08))
    m.rotate_z(facing)
    return m


def build_mesh():
    m = knoll()
    m = mk.drop_sunk(m, z=-33.9)
    probe = tk.HeightProbe(m, res=192)
    birds = []
    # review 1: all faced the camera and read as white dots - mixed headings so dark backs show too
    spots = [(-6, 8, 0, 10), (5, 5, 0, 150), (14, 11, -1.0, 80), (-15, 3, -1.0, -120),
             (-31, 4, -0.6, 200), (22, -12, -0.6, -15)]
    for i, (x, y, dz, face) in enumerate(spots):
        z = float(probe.height(np.array([x]), np.array([y]))[0]) + dz - 0.4
        b = bird(40 + i, face)
        b.translate(x, y, z)
        birds.append(b)
    return m, birds


ROCK = '#4b3d32'
ROCK_D = '#2f2620'
CHALK = '#f1efe7'
YELLOW = '#e5d79b'


def shader(S):
    P, N, Ct = S['P'], S['N'], S['C']
    z = P[:, 2]
    cut = Ct[:, 0]
    n1 = tk.fbm(P, 1 / 6.0, 3, 21)
    # dark rock risers with white drips hanging from every ledge
    rock = tk.mix(np.tile(tk.C(ROCK), (len(P), 1)), tk.C(ROCK_D), tk.smoothstep(0.45, 0.7, tk.fbm(P, 1 / 4.0, 3, 9)) * 0.7)
    rock = tk.mix(rock, tk.C('#6b5a48'), tk.smoothstep(0.0, -10.0, z))      # review 2: the sunk foot showed as a black skirt
    drip = tk.fbm(P * np.array([1.0, 1.0, 0.08]), 1 / 1.4, 3, 7)
    lvl = (z % 10.5) / 10.5                                          # height inside the current step (0 foot .. 1 lip)
    rock = tk.mix(rock, tk.C('#ddd8cb'), tk.smoothstep(0.6, 0.7, drip + 0.2 * lvl - 0.1) * tk.smoothstep(-2.0, 3.0, z) * 0.55)
    # guano crust on treads and the top: chalk white with pale yellow and grey patches
    crust = tk.mix(np.tile(tk.C(CHALK), (len(P), 1)), tk.C(YELLOW), tk.smoothstep(0.45, 0.7, tk.fbm(P, 1 / 10.0, 3, 3)) * 0.85)
    crust = tk.mix(crust, tk.C('#b9b3a4'), tk.smoothstep(0.66, 0.8, tk.fbm(P, 1 / 3.0, 2, 13)) * 0.5)
    flat = tk.smoothstep(0.42, 0.7, N[:, 2] + 0.15 * (n1 - 0.5))
    col = tk.mix(rock, crust, flat * tk.smoothstep(-1.0, 2.0, z))
    # the diggers' face: horizontal layers of the deposit, a white cap band at its lip
    zz = z + 1.2 * (tk.fbm(P, 1 / 12.0, 2, 4) - 0.5)
    strata = tk.bands(zz, [4.0, 6.5, 9.5, 11.0, 14.0, 16.5, 19.0],
                      ['#9b7b50', '#d9c38a', '#c6a35e', '#e8d9a6', '#b48f55', '#dcc690', '#c9ad6d', '#ece6d3'], soft=1.0)
    strata = strata * (0.9 + 0.2 * tk.fbm(P * np.array([1.0, 1.0, 4.0]), 1 / 3.0, 2, 8))[:, None]
    face_w = cut * tk.smoothstep(0.7, 0.35, N[:, 2]) * tk.smoothstep(1.4, 2.6, z)
    col = tk.mix(col, strata, face_w)
    floor_w = cut * tk.smoothstep(0.55, 0.8, N[:, 2]) * tk.smoothstep(4.0, 2.0, z)
    col = tk.mix(col, tk.C('#cbb685'), floor_w * 0.9)                    # trampled working floor
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=7, strength=0.8)
    shade = 0.6 + 0.4 * ao
    shade = shade + (1 - shade) * tk.smoothstep(-2.0, -10.0, z) * 0.6
    return np.clip(col * shade[:, None], 0, 1)


SWATCHES = [
    (0.02, 0.30, [(0.0, '#1d2128'), (0.35, '#2a3038'), (0.55, '#59606a'), (0.7, '#e9eaea'), (1.0, '#ffffff')]),  # cormorant
    (0.33, 0.38, [(0.0, '#6e6a62'), (1.0, '#8a857b')]),                                                          # bill
]


def build():
    global PROBE
    m, birds = build_mesh()
    m = m.crease_normals(55.0)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    cm.squeeze(m)
    PROBE = tk.HeightProbe(mk.merge([m] + birds), res=192)
    img = tk.bake(m, 256, shader, ss=2, pad=4)
    cm.paint_strip(img, SWATCHES)
    m.c = None
    out = mk.merge([m] + birds)
    out.c = None
    print(mk.budget([out]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('guano', out, NAME + '.dds', kind='opaque')]
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1')}, terrain=TERRAINS, refs=[])
    cm.check_sheet(NAME, TERRAINS)
    cm.hill_check(NAME)
    return d


if __name__ == '__main__':
    build()
