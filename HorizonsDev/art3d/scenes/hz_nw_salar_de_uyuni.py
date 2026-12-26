# -*- coding: utf-8 -*-
"""Salar de Uyuni: a dazzling white salt flat netted with raised polygon ridges, a quarter of it under a mirror-thin
sheet of water that reflects the sky, and one small rocky island of giant columnar cacti.

The flat itself is the wonder, with a soft edge:
  * 'salt' (blend, no depth write, 512 DXT5): a round sheet (r = 87, 64 x 12 polar grid) floating 2.6 above the ground
    at its rim and 3.0 in the middle (the kit's flat-decal pattern, as great_red_spot.py). Texture: brilliant white
    salt; a jittered-hexagon Voronoi net (cells about 18 units, a tenth of the plot) of grey-white ridges, embossed
    (lit side light, north-west side shadowed, as the game's sun would do it); the water sheet (pale sky blue, a
    darker band of the island's reflection on the side towards the camera); alpha 1 inside r = 60, fading to 0 at a
    ragged r = 84 - the salt melts into whatever terrain is around it.
  * 'island' (opaque, 256 DXT1): Isla Incahuasi - a rough coral-like rock mound (r about 26, 17 high) north-west of
    the centre with 13 columnar cacti (some with an arm), 9-17 units tall.
Brief: HorizonsDev/staging/AN/art_AN.tsv (hz_nw_salar_de_uyuni): exaggerate the polygon ridges and the whiteness,
keep the island small.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import meshkit as mk  # noqa: E402
import nifkit  # noqa: E402
import texkit as tk  # noqa: E402
import _m2_common as c2  # noqa: E402

NAME = 'hz_nw_salar_de_uyuni'
TERRAINS = ['salt_flats', 'desert']
RS = 87.0                      # salt sheet radius
ISLE = (-20.0, 16.0, 26.0, 17.0)   # x, y, radius, height
WATER = (-6.0, -34.0, 46.0)    # centre and radius of the wet quarter


def hex_seeds(spacing=18.0, jitter=4.5, seed=2):
    rng = np.random.default_rng(seed)
    pts = []
    for j in range(-7, 8):
        for i in range(-7, 8):
            x = (i + 0.5 * (j % 2)) * spacing
            y = j * spacing * 0.866
            if np.hypot(x, y) < 120:
                pts.append((x + rng.uniform(-jitter, jitter), y + rng.uniform(-jitter, jitter)))
    return np.array(pts)


SEEDS = hex_seeds()


def border(x, y):
    P = np.stack([np.ravel(x), np.ravel(y)], 1)
    b = np.empty(len(P))
    for s in range(0, len(P), 40000):
        D = np.linalg.norm(P[s:s + 40000, None, :] - SEEDS[None, :, :], axis=2)
        D.sort(axis=1)
        b[s:s + 40000] = D[:, 1] - D[:, 0]
    return b.reshape(np.shape(x))


def isle_mask(x, y):
    ix, iy, ir, _ = ISLE
    a = np.arctan2(y - iy, x - ix)
    rr = ir * (1 + 0.18 * np.sin(3 * a + 0.5) + 0.1 * np.sin(5 * a + 2))
    return tk.smoothstep(rr + 2, rr - 3, np.hypot(x - ix, (y - iy) * 1.1))


def salt_texture(size=512):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    x = (xx - 0.5) * 2 * RS
    y = -(yy - 0.5) * 2 * RS                                  # v runs south
    r = np.hypot(x, y)
    P = np.stack([x.ravel(), y.ravel(), np.zeros(x.size)], 1)
    n = tk.fbm(P, 1 / 12.0, 3, 5).reshape(x.shape)
    salt = np.ones(x.shape + (3,)) * tk.C('#f6f6f1')
    salt = salt * (0.96 + 0.05 * n)[..., None]
    # embossed polygon ridges: the line itself grey-white, its sun side brighter, its north-west side shaded
    b = border(x, y)
    line = tk.smoothstep(1.9, 0.5, b)
    e = 1.4
    sx, sy = 0.79, -0.61                                       # the sun's horizontal direction
    shade = border(x + sx * e, y + sy * e) - border(x - sx * e, y - sy * e)
    ridge = tk.C('#aeaea4')
    salt = salt * (1 - 0.55 * line[..., None]) + ridge * 0.55 * line[..., None]
    salt = salt * (1 + 0.14 * np.clip(shade, -1, 1) * tk.smoothstep(3.0, 0.9, b))[..., None]
    # the wet quarter: pale sky blue mirror, thin white lines still showing, the island's reflection towards the camera
    wx, wy, wr = WATER
    wa = np.arctan2(y - wy, x - wx)
    wedge = wr * (1 + 0.15 * np.sin(3 * wa + 1.0) + 0.08 * np.sin(7 * wa))
    wet = tk.smoothstep(wedge + 3, wedge - 3, np.hypot(x - wx, y - wy))
    sky = tk.mix(np.tile(tk.C('#aac8e6'), (x.size, 1)), tk.C('#d6e6f4'), (tk.smoothstep(-80, 20, y)).ravel()).reshape(x.shape + (3,))
    sky = sky * (1 - 0.12 * line[..., None])
    ix, iy, ir, ih = ISLE
    refl = isle_mask(x, y + 0.84 * ih * 0.8) * (y < iy)
    cact = tk.smoothstep(0.62, 0.7, tk.fbm(np.stack([x.ravel() * 0.9, np.zeros(x.size), np.zeros(x.size)], 1), 1 / 2.0, 1, 9).reshape(x.shape))
    refl_c = tk.mix(np.tile(tk.C('#6a6058'), (x.size, 1)), tk.C('#4c6a4a'), (cact * 0.6).ravel()).reshape(x.shape + (3,))
    sky = sky * (1 - 0.7 * refl[..., None]) + refl_c * 0.7 * refl[..., None]
    col = salt * (1 - wet[..., None]) + sky * wet[..., None]
    rag = c2.ragged_radius(x, y, 74, 8, seed=27, lobes=3.0)
    a = tk.smoothstep(rag + 11, rag - 12, r)
    return np.concatenate([np.clip(col, 0, 1), a[..., None]], -1)


def salt_sheet(seg=64, rings=12):
    v, f = [np.array([0.0, 0.0, 3.0])], []
    for k in range(1, rings + 1):
        t = k / rings
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        v.append(np.stack([RS * t * np.cos(a), RS * t * np.sin(a), np.full(seg, 2.6 + 0.4 * (1 - t * t))], 1))
    v = np.vstack(v)
    for j in range(seg):
        f.append((0, 1 + j, 1 + (j + 1) % seg))
    for k in range(1, rings):
        b0, b1 = 1 + (k - 1) * seg, 1 + k * seg
        for j in range(seg):
            jn = (j + 1) % seg
            f += [(b0 + j, b1 + j, b1 + jn), (b0 + j, b1 + jn, b0 + jn)]
    m = mk.Mesh(v, f)
    mk.planar_uv(m, extent=(-RS, RS, -RS, RS))
    m.n = np.tile([0.0, 0.0, 1.0], (len(v), 1))
    return m


def isle_heights(X, Y):
    ix, iy, ir, ih = ISLE
    msk = isle_mask(X, Y)
    knob = c2.ridged2(X, Y, 1 / 6.0, 3, 41)
    d = np.hypot(X - ix, (Y - iy) * 1.1) / ir
    H = ih * np.clip(1 - d ** 2, 0, 1) ** 0.6 * (0.75 + 0.4 * knob) * msk + 3.4 * msk
    return np.where(H < 3.2, -4.5, H)


def cactus(h, seed):
    rng = np.random.default_rng(seed)
    parts = [mk.column(1.5, h, seg=6, rings=3, taper=0.92, jitter=0.06, seed=seed, cap='dome', cap_h=0.7, z0=-1.0)]
    if rng.random() < 0.55:
        ang = rng.uniform(0, 2 * np.pi)
        z0 = h * rng.uniform(0.35, 0.55)
        ox, oy = 3.0 * np.cos(ang), 3.0 * np.sin(ang)
        arm = mk.column(1.1, h * 0.35, seg=6, rings=2, taper=0.9, jitter=0.05, seed=seed + 1, cap='dome', cap_h=0.7, z0=0.0)
        arm.translate(ox, oy, z0)
        elbow = mk.box(3.2, 1.8, 1.8, z0=z0 - 0.4).rotate_z(np.degrees(ang)).translate(ox * 0.5, oy * 0.5, 0)
        parts += [arm, elbow]
    return mk.merge(parts)


def island():
    ix, iy, ir, ih = ISLE
    m = c2.polar_mesh(isle_heights, ir + 7, n_theta=40, n_r=11, cx=ix, cy=iy).crease_normals(55)
    m.c = np.tile([0.0, 0.0, 0.0, 1.0], (m.nvert, 1))
    rng = np.random.default_rng(13)
    pts = mk.scatter(13, radius=ir * 0.78, min_dist=6.5, seed=19)
    cs = []
    for i, (x, y) in enumerate(pts):
        z = float(isle_heights(np.array([x + ix]), np.array([y + iy]))[0])
        if z < 3.5:
            continue
        c = cactus(rng.uniform(9, 17), 200 + i)
        c.rotate_z(rng.uniform(0, 360)).translate(x + ix, y + iy, z)
        cs.append(c.colors((0, 1, 0, 1)))
    return mk.merge([m] + cs)


def isle_shader(S):
    P, N, C = S['P'], S['N'], S['C']
    z = P[:, 2]
    rock = tk.mix(np.tile(tk.C('#6a5a50'), (len(P), 1)), tk.C('#8a786a'), tk.fbm(P, 1 / 2.0, 3, 3))
    rock = tk.mix(rock, tk.C('#4a3e38'), tk.smoothstep(0.6, 0.8, tk.ridged(P, 1 / 3.0, 2, 4)) * 0.6)    # coral holes
    rock = tk.mix(rock, tk.C('#a49a8a'), tk.smoothstep(5, 3.4, z) * 0.6)                             # salty foot
    cac = tk.mix(np.tile(tk.C('#467a46'), (len(P), 1)), tk.C('#5f9258'), 0.5 + 0.5 * np.sin(np.arctan2(P[:, 1], P[:, 0]) * 9))
    cac = tk.mix(cac, tk.C('#d8d0b0'), tk.smoothstep(0.8, 0.95, N[:, 2]) * 0.6)                    # pale spiny tops
    col = np.where((C[:, 1] > 0.5)[:, None], cac, rock)
    ao = PROBE.ao(P, N, radius=12, dirs=8, steps=6, strength=0.6)
    return np.clip(col * (0.7 + 0.3 * ao)[:, None], 0, 1)


def build():
    global PROBE
    isl = island()
    isl = mk.box_unwrap(isl, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(isl, res=192)
    img = tk.bake(isl, 256, isle_shader, ss=2)
    isl.c = None
    sheet = salt_sheet()
    print(mk.budget([sheet, isl]), '| island charts %d, %.2f texels per unit' % (isl.charts, isl.texel_density))
    parts = [nifkit.Part('island', isl, NAME + '_island.dds'),
             nifkit.Part('salt', sheet, NAME + '.dds', kind='blend', emissive=(0.12, 0.12, 0.12))]
    notes = [
        'Exaggerated: the polygon net (cells about 18 units with embossed grey ridges, so the flat reads as salt and not as sand or snow), the whiteness (#f6f6f1 with a little emissive) and the mirror quarter with the island\'s reflection painted towards the camera.',
        'Compromised: the flat is one blended sheet 2.6-3.0 above the ground so its edge can fade into the terrain - the reflection is painted for the default camera and is wrong from other angles; Isla Incahuasi is 54 units across, larger than true scale but small in the plot, and its cacti are a few pixels at game zoom.',
        'Only the game can tell: how the blended sheet sorts against units, rivers and neighbouring features (it writes no depth), and whether the terrain bumps of a salt-flats plot ever rise through a sheet 2.6 above z = 0.',
    ]
    return c2.finish(NAME, parts, {NAME + '_island.dds': (img, 'dxt1'), NAME + '.dds': (salt_texture(), 'dxt5')},
                     TERRAINS, refs=('uluru', 'pamukkale'), notes=notes,
                     btn=dict(terrain='desert', pitch=55, zoom=1.0, target_z=0.2))


if __name__ == '__main__':
    build()
