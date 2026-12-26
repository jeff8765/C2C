# -*- coding: utf-8 -*-
"""Fairy Chimneys of Cappadocia: pale tuff cones, several wearing dark basalt caps, in a shallow valley closed on the
north by a rounded, fluted tuff cliff with wavy pink and white bands (brief: staging/AN/art_AN.tsv).

Part 'tuff' (opaque, 512 atlas): eleven chimneys (stacked rings; flared feet below the ground), six dark capstones
(flattened ellipsoids, wider than the neck they sit on), the back cliff (a lofted ridge with vertical flutes), a few
poplars. Cave doors, windows and a dovecote row are painted on three chimneys and the cliff.
Part 'valley' (blended decal, 256 DXT5): pale dusty valley floor with vineyard rows, fading out ragged so it sits on
rocky, plains and barren ground.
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

NAME = 'hz_nw_cappadocia'
TERRAINS = ['rocky', 'plains', 'barren']

# x, y, height (to the neck / tip), base radius, capped, caves (0 none, 1 doors and windows, 2 dovecote)
CHIMNEYS = [(-36, 20, 46, 8.0, 1, 1), (-26, 27, 38, 7.0, 1, 0), (-45, 31, 30, 6.5, 0, 0),      # group, left
            (-6, 32, 52, 9.0, 1, 0), (7, 23, 36, 7.5, 0, 2),                                      # group, middle
            (37, 29, 46, 8.5, 1, 0), (47, 19, 30, 6.5, 1, 0), (28, 15, 26, 6.0, 0, 0),           # group, right
            (-24, -14, 36, 8.0, 1, 0), (4, -18, 30, 9.5, 0, 1), (34, -26, 34, 7.5, 1, 0),        # singles
            (63, -2, 28, 7.0, 0, 0), (-63, -4, 30, 7.5, 1, 0), (-50, -46, 20, 6.5, 0, 0), (52, -52, 18, 6.0, 0, 0)]


def chimney(i, x, y, h, rb, capped):
    rng = np.random.default_rng(100 + i)
    n = 10
    a = 2 * np.pi * (np.arange(n) + rng.uniform(-0.15, 0.15, n)) / n
    rr = 1 + 0.06 * rng.uniform(-1, 1, n)
    ol = np.stack([np.cos(a) * rr, np.sin(a) * rr], 1)
    lean = rng.uniform(0, 2 * np.pi)
    lv = np.array([np.cos(lean), np.sin(lean)]) * rng.uniform(0.02, 0.05)
    if capped:
        prof = [(-3, 1.3), (0, 1.18), (0.12, 0.92), (0.3, 0.7), (0.5, 0.52), (0.7, 0.4), (0.86, 0.33), (1.0, 0.3)]
    else:
        prof = [(-3, 1.3), (0, 1.18), (0.12, 0.94), (0.3, 0.8), (0.5, 0.64), (0.68, 0.5), (0.82, 0.38), (0.92, 0.28)]
    levels = [(z if z < 0 else z * h, s * rb) for z, s in prof]
    m = cm.stack(ol, levels, x, y, top='dome', top_h=1.2 if capped else 0.06 * h, top_r=0.65,
                 shift=lambda z: tuple(lv * max(z, 0)))
    parts = [cm.tag(m, 0, 0, 0, 0)]
    if capped:
        tip = np.array([x, y]) + lv * h
        cr = rb * 0.3 * 2.7                                           # mushroom hat, well wider than the neck
        cap = mk.ellipsoid(cr, cr * 0.92, 5.2, seg=9, rings=5)
        cap.v[:, 2] = np.where(cap.v[:, 2] < 0, cap.v[:, 2] * 0.45, cap.v[:, 2])     # flatter underside
        cap.rotate_z(rng.uniform(0, 360)).rotate_x(rng.uniform(-8, 8)).translate(tip[0], tip[1], h + 1.6)
        parts.append(cm.tag(cap.smooth_normals(), 1, 0, 0, 0))
    return parts


def cliff():
    """The rounded, fluted tuff ridge closing the valley on the north: lobes and spurs reaching south, rain flutes
    down its face, its ends and its back sinking below the ground inside the plot."""
    sx, sy, cy = 176.0, 52.0, 62.0
    X, Y = mk.field(46, 15, sx, sy, 0.0, cy)
    p = tk.p3(X, Y)
    yc = 76 + 4 * np.sin(X / 23.0)
    ext = 24 + 9 * np.sin(X / 11.0 + 1.3) + 6 * (tk.fbm(p, 1 / 14.0, 2, 4).reshape(X.shape) - 0.5)
    hum = 0.72 + 0.28 * np.cos(X / 15.0 + 0.8) ** 2                    # a row of rounded hummocks, not a wall
    Hc = 25 * hum * tk.smoothstep(88, 58, np.abs(X + 6 * np.sin(Y / 9.0))) * (0.85 + 0.3 * tk.fbm(p, 1 / 30.0, 2, 6).reshape(X.shape))
    s = np.clip((yc - Y) / ext, 0, 1.2)
    front = np.clip(1 - s ** 2, 0, 1) ** 0.75                            # rounded, steepening face
    back = np.clip((88 - Y) / np.maximum(88 - yc, 1), 0, 1) ** 1.1
    H = Hc * np.where(Y < yc, front, back)
    flutes = tk.ridged(p * np.array([1.0, 0.25, 0]), 1 / 5.0, 2, 8).reshape(X.shape)
    H = H - 3.0 * flutes * tk.smoothstep(0.1, 0.8, s) * (H > 4)
    H = np.where(H < 0.6, -4.0, H)
    m = mk.heightfield(H, sx, sy, 0.0, cy, skirt=4.0, uv=False)
    return cm.tag(m, 0, 1, 0, 0)


def poplars():
    pts = np.array([(-6, -50), (-1, -47), (4, -52), (20, -2), (-48, 4), (70, -28), (-72, -26)], np.float64)
    rng = np.random.default_rng(3)
    out = []
    for x, y in pts:
        h = rng.uniform(11, 15)
        p = mk.ellipsoid(1.7, 1.7, h / 2, seg=6, rings=4, z0=h / 2 - 0.5)
        out.append(p.translate(x, y, 0))
    return cm.tag(mk.merge(out), 0, 0, 1, 0)


def build_mesh():
    parts = []
    for i, (x, y, h, rb, capped, caves) in enumerate(CHIMNEYS):
        ps = chimney(i, x, y, h, rb, capped)
        ps[0].c[:, 3] = caves / 4.0 + 0.01                        # cave style in the 4th tag channel
        parts += ps
    parts += [cliff(), poplars()]
    m = mk.merge(parts)
    return m.crease_normals(55.0)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    z = P[:, 2]
    capw, cliffw, treew, cave = C[:, 0], C[:, 1], C[:, 2], C[:, 3]
    # tuff: cream to pink, vertical rain runnels, faint bands
    run = tk.fbm(P * np.array([1.0, 1.0, 0.08]), 1 / 1.2, 3, 4)
    tuff = tk.mix(np.tile(tk.C('#cdbd9e'), (len(P), 1)), tk.C('#cfa892'), tk.smoothstep(0.3, 0.75, tk.fbm(P, 1 / 14.0, 3, 7)))
    tuff = tuff * (0.88 + 0.16 * run)[:, None]
    # the cliff: wavy pink and white bands
    wav = z + 2.5 * np.sin(P[:, 0] / 9.0) + 2 * tk.fbm(P, 1 / 10.0, 2, 3)
    bandc = tk.bands(wav, [4, 9, 12, 17, 20, 25], ['#c9bba0', '#c4a490', '#d2c6ae', '#bf9a86', '#cdbfa6',
                                                     '#c4a28e', '#cfc1a8'], soft=2.5)
    bandc = bandc * (1 - 0.15 * tk.smoothstep(0.7, 0.95, N[:, 2]))[:, None]           # weathered grey-buff tops
    tuff = tk.mix(tuff, bandc * (0.9 + 0.12 * run)[:, None], cliffw)
    # darker foot (dust, shade) and green scrub on gentle ground
    tuff = tk.mix(tuff, tk.C('#b9a88c'), tk.smoothstep(4, -2, z) * 0.6)
    # cave openings: doors low, windows higher, on chimneys tagged with cave style
    style = np.round(cave * 4)
    lat = np.arctan2(P[:, 1], P[:, 0])
    u = (P[:, 0] * 0.7 + P[:, 1] * 0.7)                                        # coordinate along the wall
    win = ((np.abs(((u / 3.2) % 3.0) - 1.5) < 0.42) & (np.abs(((z - 3) / 6.5) % 2.0 - 1.0) < 0.28) & (z > 3) & (z < 26))
    door = (np.abs((u / 5.0) % 4.0 - 2.0) < 0.35) & (z > -1) & (z < 4.5)
    dove = (np.abs((u / 1.6) % 2.0 - 1.0) < 0.35) & (np.abs(z - 22) < 0.9) | (np.abs((u / 1.6) % 2.0 - 1.0) < 0.35) & (np.abs(z - 25.5) < 0.9)
    side = N[:, 2] < 0.6
    hole = side & (((style == 1) & (win | door)) | ((style == 2) & (dove | door)))
    cl_hole = side & (cliffw > 0.5) & (win & (np.abs(P[:, 0]) < 40) | door & (np.abs(P[:, 0] + 20) < 30)) & (z < 18)
    tuff[hole | cl_hole] = tk.C('#2e2622')
    # capstones: dark grey-brown basalt, a little lighter on top
    capc = tk.mix(np.tile(tk.C('#3a3330'), (len(P), 1)), tk.C('#58504a'), tk.smoothstep(0.2, 0.9, N[:, 2]) * 0.6)
    capc = capc * (0.85 + 0.3 * tk.fbm(P, 1 / 1.5, 2, 9))[:, None]
    col = tk.mix(tuff, capc, capw)
    # poplars: slim, green, sunlit tops
    tree = tk.mix(np.tile(tk.C('#4e6e2e'), (len(P), 1)), tk.C('#7a9640'), tk.smoothstep(0.3, 0.9, tk.fbm(P, 1 / 1.2, 2, 5)))
    col = tk.mix(col, tree, treew)
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.85)
    return np.clip(col * (0.6 + 0.4 * ao)[:, None], 0, 1)


def valley_texture(res=256, size=176.0):
    """A thin veil of tuff dust between the chimneys: mid-toned (the grounds are dark: rocky 82 79 75, barren
    58 47 32, plains 125 105 39), at most 55 % opaque, ragged, with two small vineyard patches."""
    P = cm.decal_points(res, size)
    n = tk.fbm(P, 1 / 20.0, 4, 3)
    col = tk.mix(np.tile(tk.C('#9a8a70'), (len(P), 1)), tk.C('#b2a184'), tk.smoothstep(0.3, 0.75, n))
    a = cm.ragged_alpha(P, 30, 74, seed=9, wobble=0.25, sx=1.0, sy=1.0) * (0.35 + 0.25 * n)
    return np.concatenate([col, a[:, None]], 1).reshape(res, res, 4)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=256)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    deck = cm.ground_decal(176.0, n=12, z=2.5)
    print(mk.budget([m, deck]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    parts = [nifkit.Part('tuff', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('valley', deck, NAME + '_valley.dds', kind='blend')]
    tex = {NAME + '.dds': (img, 'dxt1'), NAME + '_valley.dds': (valley_texture(), 'dxt5')}
    return landmark.finish(NAME, parts, tex, terrain=TERRAINS, refs=['everest', 'uluru'])


if __name__ == '__main__':
    build()
