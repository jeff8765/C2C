# -*- coding: utf-8 -*-
"""Avenue of the Baobabs: a red dirt track across the plot, lined on both sides by ten tall bottle-trunked baobabs.

* Part 'avenue' (opaque, 512 DXT1): the trees only (trunks reach down to -34, so no foot floats over a dropped or
  rough ground; the small shrub domes were removed for the same reason); the rest is the terrain's own ground.
  Trunks: straight, smooth, slightly bottle-shaped (10 sides) 40-66 units tall and 12-14 across (about five to six
  times as tall as wide; a game mountain is about 85), grey-brown with a reddish tint. At the very top a small flat
  crown: six short stubby branches spreading out and up like roots, most ending in a flat pad of leaves.
  Silhouette = tall bare pillars with tufts, exaggerated in height and straightness.
* Part 'track' (blended, 256 DXT5, no depth write, z 2.5 like the other land decals): the red laterite road running
  south-west to north-east as a soft-edged decal - wheel ruts, ragged edges that fade into the ground, both ends
  fading out well inside the plot. In-game pictures (2026-11-13) showed the earlier opaque road strip and the two
  rice-paddy boxes as loose flat boards with hard straight edges on the textured terrain; both are gone.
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
import _m3_common as m3  # noqa: E402

NAME = 'hz_nw_baobabs'
ANG = math.radians(32.0)                                   # road direction (east = 0, counter-clockwise)
DIR = np.array([math.cos(ANG), math.sin(ANG)])
NRM = np.array([-DIR[1], DIR[0]])
HALF_LEN = 86.0 / max(abs(DIR[0]), abs(DIR[1])) - 3.0     # the strip stops 3 units short of the plot edge
TRACK_W = 10.0                                             # half-width of the decal strip (alpha fades inside it)


def track_mesh(n=26):
    """The decal strip: u runs along the road (0..1), v across it (0..1)."""
    sv = np.linspace(-HALF_LEN, HALF_LEN, n)
    offs = np.array([-TRACK_W, -TRACK_W / 2, 0.0, TRACK_W / 2, TRACK_W])
    v, uv = [], []
    for i, si in enumerate(sv):
        wig = 1.2 * math.sin(si / 23.0)
        for o in offs:
            p = DIR * si + NRM * (o + wig)
            v.append((p[0], p[1], 2.5))
            uv.append((i / (n - 1.0), (o + TRACK_W) / (2 * TRACK_W)))
    k = len(offs)
    f = []
    for i in range(n - 1):
        for j in range(k - 1):
            a = i * k + j
            f += [(a, a + k + 1, a + 1), (a, a + k, a + k + 1)]
    m = mk.Mesh(np.array(v), f, uv=np.array(uv))
    fn = m.face_normals()
    flip = fn[:, 2] < 0
    m.f[flip] = m.f[flip][:, ::-1]
    m.v[:, :2] = np.clip(m.v[:, :2], -88, 88)
    m.n = np.tile([0.0, 0.0, 1.0], (m.nvert, 1))
    return m


def track_texture(size=256):
    """Laterite with two wheel ruts; alpha soft and ragged across, fading out over the last fifth at both ends."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size
    L = 2 * HALF_LEN
    along = xx * L                                           # model units along the road
    across = (yy - 0.5) * 2 * TRACK_W                        # model units across, 0 at the centre line
    P = tk.p3(along, across)
    n1 = tk.fbm(P, 1 / 9.0, 4, 3).reshape(xx.shape)
    n2 = tk.fbm(P, 1 / 3.0, 3, 5).reshape(xx.shape)
    col = tk.mix(np.tile(tk.C('#c0643a'), (size * size, 1)), tk.C('#d68452'), n1.ravel()).reshape(size, size, 3)
    rut = np.exp(-((np.abs(across) - 2.6) / 0.9) ** 2)
    col = col * (1 - 0.2 * rut)[..., None] * (0.92 + 0.12 * n2)[..., None]
    edge = 5.0 + 3.0 * (tk.fbm(tk.p3(along, 0.0), 1 / 12.0, 3, 7).reshape(xx.shape) - 0.5) * 2
    a = tk.smoothstep(edge + 3.5, edge - 1.0, np.abs(across))
    a = a * (0.75 + 0.25 * tk.smoothstep(0.25, 0.6, n2))                    # dusty, broken surface
    ends = tk.smoothstep(0.0, 0.2, xx) * tk.smoothstep(1.0, 0.8, xx)
    img = np.zeros((size, size, 4))
    img[..., :3] = np.clip(col, 0, 1)
    img[..., 3] = np.clip(a * ends * 0.9, 0, 1)
    img[..., 3][(yy < 0.02) | (yy > 0.98)] = 0.0
    return img


def baobab(i, x, y, h, r, rng):
    zs = np.array([-3, 0, 0.12, 0.3, 0.55, 0.8, 0.94, 1.0]) * h
    zs[0] = -34.0                                            # trunks reach well below a dropped or rough ground
    t = np.clip(zs / h, 0, 1)
    rad = r * (1.12 - 0.3 * t + 0.12 * np.sin(np.pi * np.clip(t * 1.6, 0, 1)))      # bottle: full low, slim neck
    rad[-1] *= 0.92
    lean = rng.uniform(0, 2 * np.pi)
    b = 0.012 * h * t ** 2
    pts = np.stack([x + b * math.cos(lean), y + b * math.sin(lean), zs], 1)
    tr = m3.tube(pts, rad, seg=10)
    parts = [tr.colors((0.4, 0, 0, 1))]
    top = pts[-1] - [0, 0, 1.0]
    nb = 6
    a0 = rng.uniform(0, 2 * np.pi)
    for k in range(nb):
        a = a0 + 2 * np.pi * k / nb + rng.uniform(-0.3, 0.3)
        el = rng.uniform(0.45, 0.85)
        L = rng.uniform(9, 13)
        d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
        start = top + np.r_[d[:2] * r * 0.4, 0]
        mid = start + d * L * 0.55 + [0, 0, 0.8]
        end = start + d * L + np.r_[rng.uniform(-1, 1, 2), 1.5]
        parts.append(m3.tube([start, mid, end], [r * 0.32, r * 0.22, r * 0.1], seg=5).colors((0.4, 0, 0, 1)))
        if k % 3 != 2 or k == 2:                             # sparse but readable: most branches carry a flat pad
            e = mk.ellipsoid(rng.uniform(5.5, 7.0), rng.uniform(4.5, 5.5), rng.uniform(1.8, 2.4), seg=6, rings=3)
            e.translate(*(end + [0, 0, 0.6]))
            parts.append(e.colors((0.8, 0, 0, 1)))
    return parts


def shrub(x, y, s):
    d = mk.dome(4.0 * s, 3.4 * s, 3.2 * s, seg=6, rings=2, z0=-1.0)
    d.translate(x, y, 0)
    return d.colors((1.0, 0, 0, 1))


def build_mesh():
    rng = np.random.default_rng(11)
    parts = []
    # five trees each side, staggered, the tallest towards the middle
    for side in (-1, 1):
        for k in range(5):
            s = -68 + 34 * k + (7 if side > 0 else -7) + rng.uniform(-3, 3)
            p = DIR * s + NRM * side * rng.uniform(16, 19)
            if np.max(np.abs(p)) > 80:
                p = p * 80 / np.max(np.abs(p))
            h = 64 - 14 * (abs(s) / 75.0) ** 1.5 + rng.uniform(-3, 3)
            r = rng.uniform(6.0, 7.0)
            parts += baobab(len(parts), p[0], p[1], h, r, rng)
    return mk.merge(parts)


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    kind = C[:, 0]
    K = len(P)
    z = P[:, 2]
    # bark: smooth grey-brown with a red tint, faint vertical folds, darker at the foot
    fold = tk.fbm(P * np.array([1.0, 1.0, 0.08]), 1 / 1.8, 2, 21)
    bark = tk.mix(np.tile(tk.C('#b88e74'), (K, 1)), tk.C('#c9a088'), fold)
    bark = bark * (0.82 + 0.18 * tk.smoothstep(0, 10, z))[:, None]
    leaf = tk.mix(np.tile(tk.C('#4a7a2a'), (K, 1)), tk.C('#2f5a1e'), tk.fbm(P, 1 / 2.0, 2, 31))
    shr = tk.mix(np.tile(tk.C('#4a6a2a'), (K, 1)), tk.C('#33501e'), tk.fbm(P, 1 / 2.0, 2, 41))
    col = bark
    col = tk.mix(col, leaf, tk.smoothstep(0.65, 0.75, kind) * tk.smoothstep(0.92, 0.85, kind))
    col = tk.mix(col, shr, tk.smoothstep(0.92, 0.98, kind))
    ao = PROBE.ao(P, N, radius=20, dirs=10, steps=8, strength=0.6)
    col = col * (0.62 + 0.38 * ao)[:, None]
    return np.clip(col, 0, 1)


def build():
    global PROBE
    m = build_mesh()
    m = mk.box_unwrap(m, texels=512, pad_px=3)
    PROBE = tk.HeightProbe(m, res=320)
    img = tk.bake(m, 512, shader, ss=2)
    m.c = None
    print(mk.budget(m), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    tr = track_mesh()
    print(mk.budget([m, tr]))
    parts = [nifkit.Part('avenue', m, NAME + '.dds', kind='opaque'),
             nifkit.Part('track', tr, NAME + '_track.dds', kind='blend')]
    d = landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_track.dds': (track_texture(), 'dxt5')},
                        terrain=['scrub', 'plains', 'grassland'], refs=['everest', 'uluru'])
    return d


if __name__ == '__main__':
    build()
