# -*- coding: utf-8 -*-
"""Cork Oak (map resource BONUS_HZ_CORK_OAK, round 7 batch TR): one gnarled cork oak, freshly harvested.

What stands on the plot (about 110 across, 55 high; plot = 180):
* A short, thick, gnarled trunk standing in the SOUTH half of the clump and leaning a little toward the camera,
  stripped of its cork from the ground to a ragged cut line at z ~22: the signature rust-red / orange of a freshly
  stripped cork oak, exaggerated in size (17 units across) so that it reads at game zoom. Above the cut the trunk and
  the main limbs keep their thick grey ribbed cork bark, which stands proud of the stripped wood (a real ledge).
* Five main limbs spread out and up to a wide, flat-topped, uneven umbrella crown of small dark olive leaves (solid
  displaced clumps with gaps between them). The crown sits NORTH of the trunk on purpose: the game camera looks north
  and 50 degrees down, so a crown centred over the trunk would hide the red stripped trunk under it.
* Three curved slabs of stripped bark leaning against the foot of the trunk (two nested on the east side showing
  their grey ribbed outside, one on the west side turned to show its honey-coloured inside).
* No ground of its own (dry grass, plains, scrub or rocky ground shows around it). Every part that touches the
  ground runs on down to z = -34 (the resource may stand on hills): the trunk as a straight column, the slabs as
  their own leaning sheets.
One opaque part + one double-sided part (none needed here: all closed solids), one 256 DXT1 texture.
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

NAME = 'hz_bn_cork_oak'
TERRAINS = ['plains', 'scrub', 'rocky']
TX, TY = 0.0, -16.0              # trunk foot
CUT = 29.0                       # height of the stripping cut

K_TRUNK, K_LIMB, K_CROWN, K_SLAB = 0.1, 0.2, 0.3, 0.5


def trunk():
    zs = np.array([-34.0, -6.0, 0.0, 2.5, 8.0, 15.0, 22.0, CUT - 0.2, CUT + 0.2, 33.0, 36.0])
    off = np.array([[0, 0], [0, 0], [0, 0], [0.3, -0.3], [1.0, -1.0], [0.6, -1.8], [1.6, -2.4], [2.6, -2.2],
                    [2.6, -2.2], [3.0, -1.4], [3.0, -0.4]])
    rad = np.array([9.2, 9.2, 9.2, 9.6, 8.6, 8.2, 8.0, 7.6, 8.6, 8.2, 7.4])
    pts = np.c_[TX + off[:, 0], TY + off[:, 1], zs]
    t = B.tube(pts, rad, seg=11, cap=True)
    t = mk.displace(t, 0.7, 1 / 4.0, 2, seed=3, mask=(t.v[:, 2] > 1).astype(float))     # gnarled, knobbly
    return B.tag(t, K_TRUNK, 1.0)


LIMBS = [  # end point (x, y, z), start radius
    ((-34, 6, 40), 4.6), ((30, 10, 41), 4.6), ((2, 26, 45), 4.2), ((40, -8, 35), 3.6), ((-40, -10, 34), 3.6),
    ((-10, 36, 39), 3.4)]


def limbs(rng):
    out = []
    base = np.array([TX + 3.0, TY - 0.4, 34.0])
    for k, (end, r0) in enumerate(LIMBS):
        end = np.array(end, np.float64) + [0, 0, 6.0]
        d = end - base
        mid1 = base + d * 0.35 + np.r_[rng.uniform(-3, 3, 2), 4.0]
        mid2 = base + d * 0.7 + np.r_[rng.uniform(-3, 3, 2), 2.0]
        pts = np.array([base - [0, 0, 4], mid1, mid2, end])
        out.append(B.tag(B.tube(pts, [r0, r0 * 0.78, r0 * 0.55, r0 * 0.35], seg=7), K_LIMB, k / 10.0))
        # one crooked side branch
        sb = mid2 + np.r_[rng.uniform(-10, 10, 2), rng.uniform(4, 8)]
        out.append(B.tag(B.tube([mid1 * 0.5 + mid2 * 0.5, sb], [r0 * 0.4, r0 * 0.2], seg=5), K_LIMB, k / 10.0))
    return out


CLUMPS = [  # centre, radii
    ((-34, 8, 43), (21, 17, 9)), ((30, 12, 44), (22, 17, 9)), ((2, 26, 46), (22, 18, 8)),
    ((42, -6, 38), (16, 14, 8)), ((-42, -8, 37), (16, 14, 8)), ((-12, 38, 42), (18, 14, 8)),
    ((18, 40, 41), (17, 13, 8)), ((-16, 14, 47), (16, 13, 6)), ((20, 22, 47), (15, 12, 6))]


def crown():
    out = []
    for k, (c, r) in enumerate(CLUMPS):
        e = B.blob(r[0], r[1], r[2], (c[0], c[1], c[2] + 6.0), seed=40 + k, amt=0.3, scale=1 / 7.0, seg=11, rings=6)
        e.v[:, 2] = np.maximum(e.v[:, 2], c[2] + 6.0 - r[2] * 0.55)      # flattish undersides, umbrella-like
        e.smooth_normals()
        out.append(B.tag(e, K_CROWN, k / 10.0))
    return out


def slabs():
    out = []
    # (direction from the trunk in degrees, inside out?, width, height above ground, lean degrees, extra gap)
    spec = [(-25.0, False, 13.0, 19.0, 10.0, 0.0), (-40.0, False, 12.0, 16.0, 14.0, 2.8),
            (-150.0, True, 12.5, 17.0, 11.0, 0.0)]
    for k, (ang, inside, w, h, lean, gap) in enumerate(spec):
        s = B.curved_slab(w, h + 34.0, 1.8, 3.4, K_SLAB, seg=6, rows=4)
        s.translate(0, 0, -34.0)
        # lean the top toward the trunk: local +y is the concave inside; the trunk lies at local +y (normal case)
        s.rotate_x(-lean if not inside else lean)
        a = math.radians(ang)
        d = np.array([math.cos(a), math.sin(a)])
        if not inside:
            phi = math.degrees(math.atan2(d[0], -d[1]))          # local -y (convex outside) -> d
        else:
            phi = math.degrees(math.atan2(-d[0], d[1]))          # local +y (concave inside) -> d
        s.rotate_z(phi)
        dist = 9.6 + 1.8 + h * math.tan(math.radians(lean)) * 0.9 + gap
        s.translate(TX + 2.0 + d[0] * dist, TY - 1.5 + d[1] * dist, 0)
        s.c[:, 1] = k / 10.0
        out.append(s)
    return out


def shader(S, probe):
    P, N, Cc = S['P'], S['N'], S['C']
    kind, idx, outer = Cc[:, 0], Cc[:, 1], Cc[:, 2]
    K = len(P)
    z = P[:, 2]
    cutn = CUT + 1.2 * (tk.fbm(P, 1 / 3.0, 2, 5) - 0.5) * 2
    # stripped wood: bright rust-red / orange, faint vertical grain, slightly darker at the very foot
    grain = tk.fbm(P * np.array([1.0, 1.0, 0.15]), 1 / 1.2, 2, 9)
    red = tk.mix(np.tile(tk.C('#c4502a'), (K, 1)), tk.C('#dc6a34'), grain)
    red = red * (0.85 + 0.15 * tk.smoothstep(-2, 6, z))[:, None]
    # cork bark: thick grey ribs with deep dark furrows, a little lichen
    rib = tk.fbm(P * np.array([1.0, 1.0, 0.22]), 1 / 1.6, 3, 11)
    bark = tk.mix(np.tile(tk.C('#6c675e'), (K, 1)), tk.C('#878073'), tk.smoothstep(0.5, 0.7, rib))
    bark = tk.mix(bark, tk.C('#36332e'), tk.smoothstep(0.42, 0.28, rib) * 0.85)
    bark = tk.mix(bark, tk.C('#8f9a6a'), tk.smoothstep(0.66, 0.78, tk.fbm(P, 1 / 4.0, 2, 13)) * 0.35)
    wood = np.where(((kind < 0.15) & (z < cutn))[:, None] | ((kind > 0.15) & (kind < 0.25) & (z < cutn + 7))[:, None], red, bark)
    # thin dark line at the cut
    wood = wood * (1 - 0.35 * np.exp(-((z - cutn) / 0.5) ** 2) * (kind < 0.25))[:, None]
    # crown: dark olive, clumpy, lighter sunlit tops, darker undersides
    cl = tk.fbm(P, 1 / 2.6, 3, 21)
    crown = tk.mix(np.tile(tk.C('#323f1a'), (K, 1)), tk.C('#475524'), tk.smoothstep(0.35, 0.65, cl))
    crown = tk.mix(crown, tk.C('#68743a'), tk.smoothstep(0.62, 0.75, tk.fbm(P, 1 / 1.3, 2, 23)) * tk.smoothstep(0.2, 0.8, N[:, 2]) * 0.8)
    crown = crown * (0.62 + 0.38 * tk.smoothstep(-0.7, 0.5, N[:, 2]))[:, None]
    # slabs: grey ribbed outside, honey / rust inside and cut edges
    sl_out = tk.mix(np.tile(tk.C('#736e63'), (K, 1)), tk.C('#8d8678'), tk.smoothstep(0.45, 0.7, rib))
    sl_out = tk.mix(sl_out, tk.C('#4a463f'), tk.smoothstep(0.4, 0.28, rib) * 0.8)
    sl_in = tk.mix(np.tile(tk.C('#c98c4c'), (K, 1)), tk.C('#b0602e'), tk.smoothstep(0.4, 0.7, grain))
    slab = tk.mix(sl_in, sl_out, tk.smoothstep(0.4, 0.6, outer))
    col = wood
    col = np.where((np.abs(kind - K_CROWN) < 0.05)[:, None], crown, col)
    col = np.where((np.abs(kind - K_SLAB) < 0.05)[:, None], slab, col)
    # occlusion: probe of the trunk, limbs and slabs only (the crown would black out everything under it)
    ao = probe.ao(P, N, radius=14, dirs=8, steps=6, strength=0.5)
    foot = 0.75 + 0.25 * tk.smoothstep(-4, 8, z)
    shade = np.where(np.abs(kind - K_CROWN) < 0.05, 1.0, (0.7 + 0.3 * ao) * foot)
    return np.clip(col * shade[:, None], 0, 1)


def build():
    rng = np.random.default_rng(5)
    meshes = [trunk()] + limbs(rng) + crown() + slabs()
    notes = ('Cork oak: trunk stripped to z %.0f (rust-red), grey cork bark above, crown north of the trunk so the red '
             'trunk stays in view of the game camera; trunk and slabs reach z -34 (hill plots).' % CUT)
    return B.build(NAME, meshes, shader, TERRAINS, notes=notes,
                   probe_filter=lambda c: np.abs(c[:, 0] - K_CROWN) > 0.05)


if __name__ == '__main__':
    build()
    if len(sys.argv) > 1 and sys.argv[1] == 'review':
        B.review(NAME, TERRAINS)
