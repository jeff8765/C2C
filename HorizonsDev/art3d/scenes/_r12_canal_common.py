# -*- coding: ascii -*-
"""Canal tile models of round 12, batch KA (IMPROVEMENT_HZ_BARGE_CANAL, IMPROVEMENT_HZ_SHIP_CANAL).

The exe draws a primary improvement's art-define NIF once at the plot centre and the tile does not know its
neighbours, while canal tiles form chains north-south or east-west, turn, and meet the coast. The answer here:

* WATER IN A CROSS: a square turning basin in the middle and four straight arms that reach every plot edge. The
  cross-section of an arm is the same at all four edges, so two canal tiles side by side always join into one
  straight channel, whichever direction the chain runs; an L-turn or a T simply uses two or three arms. Arms that
  lead to a tile without a canal are short dead-end stubs (the price of not knowing the neighbours).
* ENDS DIVE INTO THE GROUND instead of stopping with an edge: from the plot line (s = 90) to s = 104 every height
  of the arm (water and banks) is pulled down toward z = -9, so on flat ground the water meets the terrain about
  3 units beyond the plot line and ends in the terrain's own soft shoreline. In a chain the neighbour's arm is at
  full height there and hides the sunk part (union of two identical solids): seamless, no blending, no sorting.
* LOW: the water is an opaque sheet at z = 2.5 (above the +-2 units a flat plot varies) whose edge hides under the
  banks; the banks are low embankments (barge: earth and grass with a gravel towpath, crest 5; ship: vertical cut
  stone walls to 7.6 with a paved quay) whose outer slope fades out by alpha into the terrain (no plate, no wall
  outside, nothing ends at z = 0 - README rule "no slabs, no walls").
* Details: barge canal - two timber mitre-gate pairs (a lock) in the east and west arms with balance beams, four
  bollards; ship canal - a lock of two steel gate pairs in the east and west arms with control kiosks, mooring
  bollards along the basin quays, red / green navigation lights at the basin corners.

Geometry: the bank is swept along the water's outline (15 stations per quadrant, a profile of 9-10 rows), built
for one quadrant and turned by 90 degrees three times; the water and the bank share one folded texture mapping
(u = |x|, v = |y|) so the four quadrants match. One 256 x 256 DXT5 texture.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import _r8_gfx_improvements_common as G  # noqa: E402
from _r8_gfx_improvements_common import C  # noqa: E402
import _r12_model_c_common as R  # noqa: E402
import meshkit as mk  # noqa: E402
import texkit as tk  # noqa: E402

ZW = 2.5            # the water surface
ZS = -20.0          # heights are pulled toward this at the arm ends (pass 2: deeper and shorter, was -9 / 104)
S0, S1 = 90.0, 98.0
FOLD = 108.0        # folded uv extent (|x|, |y| in 0..108)
S_ARM = [98.0, 94.0, 90.0, 72.0]
Y_ST = [-98.0, -94.0, -90.0, -60.0, -30.0, 0.0, 30.0, 60.0, 90.0, 94.0, 98.0]   # stations of a straight tile

PARAMS = {
    'barge': dict(WA=24.0, WB=52.0, D=14.0, e=1.2,
                  prof_d=[0.0, 1.2, 2.5, 3.2, 7.4, 9.0, 11.0, 12.6, 14.0],
                  prof_z=[1.6, 3.4, 4.6, 5.0, 5.0, 4.3, 2.0, -0.6, -4.0],
                  alpha=(8.6, 13.2)),
    'ship': dict(WA=36.0, WB=68.0, D=16.0, e=0.08,
                 prof_d=[0.15, 1.2, 9.0, 10.5, 12.0, 13.5, 15.0, 16.0],
                 prof_z=[7.6, 7.8, 7.8, 7.0, 4.6, 1.8, -1.6, -5.0],
                 alpha=(10.6, 15.2), wall=(0.6, 7.6)),
}


def squash(z, s):
    k = np.clip((S1 - np.asarray(s, np.float64)) / (S1 - S0), 0.0, 1.0)
    return ZS + (np.asarray(z, np.float64) - ZS) * k


def signed_dist(ax, ay, WA2, WB2):
    """Signed distance (negative in the water) from folded quadrant points (ax, ay >= 0) to the water outline."""
    Q = [(130.0, WA2), (WB2, WA2), (WB2, WB2), (WA2, WB2), (WA2, 130.0)]
    d = G.seg_dist(ax, ay, Q)
    inside = (ay <= WA2) | (ax <= WA2) | ((ax <= WB2) & (ay <= WB2))
    return np.where(inside, -d, d)


def iso(d, WA2, WB2):
    """The bank line at distance d outside the water, quadrant x > 0, y > 0, from the east arm's tip round the
    basin corner to the north arm's tip (15 stations, the same count for every d)."""
    pts = [(s, WA2 + d) for s in S_ARM]
    pts.append((WB2 + d, WA2 + d))                            # concave corner (mitre)
    pts.append((WB2 + d, WB2))                                # convex corner: an arc of radius d
    for a in (22.5, 45.0, 67.5, 90.0):
        r = math.radians(a)
        pts.append((WB2 + d * math.cos(r), WB2 + d * math.sin(r)))
    pts.append((WA2 + d, WB2 + d))                            # concave corner
    pts += [(WA2 + d, s) for s in S_ARM[::-1]]
    return np.array(pts)


def rot90(v, k):
    c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][k % 4]
    out = v.copy()
    out[:, 0] = c * v[:, 0] - s * v[:, 1]
    out[:, 1] = s * v[:, 0] + c * v[:, 1]
    return out


def fold_uv(A, cell, X, Y):
    u0, v0, u1, v1 = A.uv(cell)
    return np.stack([u0 + (u1 - u0) * np.clip(np.abs(X) / FOLD, 0, 1), v0 + (v1 - v0) * np.clip(np.abs(Y) / FOLD, 0, 1)], 1)


def bank_mesh(P, A):
    WA2, WB2 = P['WA'] / 2, P['WB'] / 2
    rows = [iso(d, WA2, WB2) for d in P['prof_d']]
    nr, ns = len(rows), len(rows[0])
    V = np.vstack([np.c_[r, np.full(ns, z)] for r, z in zip(rows, P['prof_z'])])
    s = np.maximum(np.abs(V[:, 0]), np.abs(V[:, 1]))
    V[:, 2] = squash(V[:, 2], s)
    F = []
    for i in range(nr - 1):
        for j in range(ns - 1):
            a, b, c, d = i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j
            F += [(a, b, c), (a, c, d)]
    F = np.array(F, np.int64)
    # drop degenerate triangles (the arc at d = 0, the mitre at d = D) and orient every face upward
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    area = np.linalg.norm(n, axis=1)
    F = F[area > 1e-6]
    n = n[area > 1e-6]
    F[n[:, 2] < 0] = F[n[:, 2] < 0][:, ::-1]
    used = np.unique(F)
    remap = -np.ones(len(V), np.int64)
    remap[used] = np.arange(len(used))
    V, F = V[used], remap[F]
    meshes = []
    for k in range(4):
        v = rot90(V, k)
        m = mk.Mesh(v, F.copy())
        m.uv = fold_uv(A, 'bank', v[:, 0], v[:, 1])
        m.smooth_normals()
        meshes.append(m)
    m = mk.merge(meshes)
    m.uv = np.vstack([x.uv for x in meshes])
    m.n = np.vstack([x.n for x in meshes])
    return m


def water(B, A, P):
    WA2, WB2, e = P['WA'] / 2, P['WB'] / 2, P['e']
    up = (0, 0, 1)

    def quad(pts):
        pts = np.asarray(pts, np.float64)
        B.poly('water', pts, fold_uv(A, 'water', pts[:, 0], pts[:, 1]), out=up, local=False)
    for k in range(4):                                         # basin quadrants
        sx, sy = [(1, 1), (-1, 1), (-1, -1), (1, -1)][k]
        h = WB2 + e
        quad([(0, 0, ZW), (sx * h, 0, ZW), (sx * h, sy * h, ZW), (0, sy * h, ZW)])
    for k in range(4):                                         # arms, each in two halves and two lengths
        for side in (1, -1):
            w = side * (WA2 + e)
            for s0, s1 in ((WB2 + e, S0), (S0, S1)):
                pts = np.array([(s0, 0, squash(ZW, s0)), (s1, 0, squash(ZW, s1)), (s1, w, squash(ZW, s1)), (s0, w, squash(ZW, s0))])
                quad(rot90(pts, k))


def wall(B, A, P):
    """Ship canal: vertical cut-stone faces along the water outline (seen from the water side), z 0.6..7.6."""
    WA2, WB2 = P['WA'] / 2, P['WB'] / 2
    zb, zt = P['wall']
    Q = [(s, WA2) for s in S_ARM] + [(WB2, WA2), (WB2, WB2), (WA2, WB2)] + [(WA2, s) for s in S_ARM[::-1]]
    Q = np.array(Q)
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
    u0, v0, u1, v1 = A.uv('wall')
    for k in range(4):
        q = rot90(np.c_[Q, np.zeros(len(Q))], k)[:, :2]
        for j in range(len(q) - 1):
            a, b = q[j], q[j + 1]
            t = (b - a) / np.linalg.norm(b - a)
            towater = np.array([-t[1], t[0], 0.0])
            sa, sb = max(abs(a[0]), abs(a[1])), max(abs(b[0]), abs(b[1]))
            pts = np.array([(a[0], a[1], squash(zb, sa)), (b[0], b[1], squash(zb, sb)),
                            (b[0], b[1], squash(zt, sb)), (a[0], a[1], squash(zt, sa))])
            ua, ub = u0 + (u1 - u0) * (L[j] / L[-1]), u0 + (u1 - u0) * (L[j + 1] / L[-1])
            B.poly('bank_wall', pts, np.array([(ua, v1), (ub, v1), (ub, v0), (ua, v0)]), out=towater, local=False)


# ================================================================================================ painting
def paint(A, kind, P):
    WA2, WB2 = P['WA'] / 2, P['WB'] / 2
    x, y, w, h, pad = A.rects['bank']
    iw = w - 2 * pad
    xs = (np.arange(iw) + 0.5) / iw * FOLD
    AX, AY = np.meshgrid(xs, xs)
    d = signed_dist(AX, AY, WA2, WB2)
    PP = np.stack([AX.ravel(), AY.ravel(), np.zeros(AX.size)], 1)
    nz = lambda sc, sd: tk.fbm(PP, sc, 3, sd).reshape(AX.shape)
    n1, n2, n3 = nz(1 / 3.0, 11), nz(1 / 9.0, 12), nz(1 / 1.2, 13)
    if kind == 'barge':
        grass = G.mix_rgb(C('#5f7433'), C('#4f6529'), n2) * (0.9 + 0.2 * n3)[..., None]
        earth = G.mix_rgb(C('#6e5d41'), C('#5d4d36'), n1)
        col = grass
        col = G.lay(col, C('#b09f77') * 1.0, tk.smoothstep(3.0, 3.5, d) * tk.smoothstep(7.6, 7.1, d))   # towpath
        col = col * np.where((d > 3.2) & (d < 7.6), 0.9 + 0.2 * n3, 1.0)[..., None]
        col = G.mix_rgb(col, earth, tk.smoothstep(2.9, 2.3, d) * np.clip(0.8 + 0.4 * (n1 - 0.5), 0, 1))
        col = G.mix_rgb(col, C('#463f30'), tk.smoothstep(1.0, 0.3, d))                                 # wet line
        a = tk.smoothstep(P['alpha'][1], P['alpha'][0], d + 2.4 * (n2 - 0.5))
    else:
        grass = G.mix_rgb(C('#5e7334'), C('#4e6329'), n2) * (0.9 + 0.2 * n3)[..., None]
        paving = C('#a8a294') * (0.92 + 0.16 * n3)[..., None]
        joints = (np.abs(((d - 1.6) / 3.0) % 1.0 - 0.5) > 0.45) & (d > 1.6) & (d < 9.0)
        col = grass
        col = G.lay(col, C('#6f6a5e'), tk.smoothstep(11.0, 10.4, d))                                     # kerb / verge
        col = np.where(((d < 9.6) & (d > 0.0))[..., None], paving, col)
        col = G.lay(col, C('#7f796f'), joints * 0.6)
        col = G.lay(col, C('#cfc8b6'), tk.smoothstep(0.4, 0.7, d) * tk.smoothstep(1.7, 1.4, d))       # coping
        col = G.lay(col, C('#7a746b'), tk.smoothstep(0.6, 0.3, d))                                      # wall top
        a = tk.smoothstep(P['alpha'][1], P['alpha'][0], d + 2.4 * (n2 - 0.5))
    A.put('bank', np.concatenate([col, a[..., None]], -1))
    # water: darker in the channel's middle, greener at the edges, faint long ripples
    x, y, w, h, pad = A.rects['water']
    iw = w - 2 * pad
    xs = (np.arange(iw) + 0.5) / iw * FOLD
    AX, AY = np.meshgrid(xs, xs)
    d = signed_dist(AX, AY, WA2, WB2)
    t = np.clip(-d / (WA2 if kind == 'barge' else WA2), 0, 1)
    deep, shal = (('#2c5866', '#4a7468') if kind == 'barge' else ('#25506a', '#3f6b6c'))
    col = G.mix_rgb(C(shal), C(deep), tk.smoothstep(0.0, 0.8, t))
    PP = np.stack([AX.ravel(), AY.ravel(), np.zeros(AX.size)], 1)
    col = col * (0.95 + 0.1 * tk.fbm(PP, 1 / 6.0, 2, 21).reshape(AX.shape))[..., None]
    A.put('water', col)


def p_wall(U, V, iw, ih):
    rows = 6
    r = np.floor(V * rows)
    off = (r % 2) * 0.5
    jx = np.abs(((U * 7 + off) % 1.0) - 0.5) > 0.47
    jy = np.abs(((V * rows) % 1.0) - 0.5) > 0.42
    col = G.fill(U, '#86807a') * (0.9 + 0.2 * G.h1(r * 31 + np.floor(U * 7 + off), 3))[..., None]
    col = G.lay(col, '#5a554e', (jx | jy) * 0.8)
    return G.lay(col, '#3c4238', tk.smoothstep(0.72, 0.92, V))   # damp band at the waterline


def build(kind, variant='cross'):
    P = PARAMS[kind]
    A = G.Atlas(256)
    A.add('bank', 0, 0, 128, 128, pad=2)
    A.add('water', 128, 0, 64, 64, pad=2)
    A.add('wall', 192, 0, 64, 32, pad=2)
    A.grid(['timber', 'timber_dark', 'beam', 'stone', 'bollard', 'steel', 'white', 'roof',
            'red', 'green', 'pole', 'deck'], 128, 64, 8, 16)
    paint(A, kind, P)
    A.paint('wall', p_wall)
    A.paint('timber', G.p_flat('#6b5238', 0.10, 31))
    A.paint('timber_dark', G.p_flat('#3f3226', 0.08, 32))
    A.paint('beam', G.p_flat('#e2ddd0', 0.04, 33))
    A.paint('stone', G.p_flat('#8d877c', 0.08, 34))
    A.paint('bollard', G.p_flat('#2b2b2b', 0.05, 35))
    A.paint('steel', G.p_flat('#5d6266', 0.06, 36))
    A.paint('white', G.p_flat('#dcdad2', 0.03, 37))
    A.paint('roof', G.p_flat('#3e4447', 0.05, 38))
    A.paint('red', G.p_flat('#d2261c', 0.02, 39))
    A.paint('green', G.p_flat('#1fbf45', 0.02, 40))
    A.paint('pole', G.p_flat('#ece9e0', 0.02, 41))
    A.paint('deck', G.p_flat('#8a7354', 0.08, 42))

    B = G.Builder()
    if variant != 'cross':
        straight(B, A, P, kind, 0 if variant == 'ns' else 1)
        return B, A, P
    B.add_mesh('bank', bank_mesh(P, A), local=False)
    water(B, A, P)
    WA2, WB2 = P['WA'] / 2, P['WB'] / 2
    if kind == 'barge':
        wall_crest = 5.0
        for sx in (1, -1):                                     # a lock: two mitre-gate pairs in the E and W arms
            for gx in (WB2 + 9.0, WB2 + 27.0):
                lock_gate(B, A, sx * gx, WA2 + 0.6, 2.4 * sx, 0.6, wall_crest + 0.2, 1.1, 'timber_dark', 'deck')
                for sy in (1, -1):                             # balance beams on the towpath
                    B.set_frame(sx * (gx + 4.2), sy * (WA2 + 4.2), 0)
                    G.box(B, A, 'details', 0, 0, 8.0, 0.9, wall_crest - 0.3, wall_crest + 0.7, 'beam', 'beam', faces='nsewt')
                    B.set_frame()
        for sx in (1, -1):
            for sy in (1, -1):
                G.post(B, A, 'details', sx * (WB2 + 2.6), sy * (WB2 + 2.6), 6.1, 0.55, 'bollard', seg=5, base=3.0, cap='bollard')
    else:
        crest = 7.8
        for sx in (1, -1):                                     # a lock: two steel gate pairs, a kiosk at each
            for gx in (WB2 + 8.0, WB2 + 32.0):
                lock_gate(B, A, sx * gx, WA2 + 0.2, 3.2 * sx, 0.5, crest + 0.1, 1.4, 'steel', 'steel')
                B.set_frame(sx * gx, WA2 + 5.5, 0)
                G.box(B, A, 'details', 0, 0, 4.4, 3.6, crest - 0.5, crest + 3.6, 'white', 'roof', faces='nsewt')
                B.set_frame()
                B.set_frame(sx * (gx + 3.5), -(WA2 + 3.2), 0)
                G.box(B, A, 'details', 0, 0, 7.0, 1.0, crest - 0.2, crest + 0.8, 'beam', 'beam', faces='nsewt')
                B.set_frame()
        for k in range(4):                                     # mooring bollards on the basin quays
            for sy in (1, -1):
                for f in (0.0, 1.0):
                    p = rot90(np.array([[WB2 + 1.9, sy * (WA2 + 3.0 + f * (WB2 - WA2 - 6.0)), 0.0]]), k)[0]
                    G.post(B, A, 'details', p[0], p[1], crest + 1.0, 0.5, 'bollard', seg=5, base=crest - 1.0, cap='bollard')
        for sx in (1, -1):                                     # navigation lights at the basin corners
            for sy in (1, -1):
                x, y = sx * (WB2 + 3.0), sy * (WB2 + 3.0)
                G.post(B, A, 'details', x, y, crest + 6.0, 0.35, 'pole', seg=4, base=crest - 1.0)
                B.set_frame(x, y, 0)
                G.box(B, A, 'lights', 0, 0, 1.4, 1.4, crest + 6.0, crest + 7.4, 'green' if sx > 0 else 'red',
                      'green' if sx > 0 else 'red', faces='nsewt')
                B.set_frame()
        wall(B, A, P)
    return B, A, P


def straight(B, A, P, kind, k):
    """A straight tile (pass 2, decision 21): the cross's north and south arms joined into one channel along y
    (k = 0, the _NS model) or turned to run along x (k = 1, _EW). Same cross-section, profile, textures and arm-end
    taper as the cross, so a straight tile and a cross join without a seam. uvs take the colour of a far arm of the
    cross (folded v fixed at |y| = 100, where the colour depends on the distance from the channel's side only)."""
    WA2, e = P['WA'] / 2, P['e']
    VFAR = 100.0
    # ---- banks: one side built at x > 0, the other by a half turn
    rows = [np.array([(WA2 + d, y) for y in Y_ST]) for d in P['prof_d']]
    ns = len(Y_ST)
    V = np.vstack([np.c_[r, np.full(ns, z)] for r, z in zip(rows, P['prof_z'])])
    V[:, 2] = squash(V[:, 2], np.abs(V[:, 1]))
    F = []
    for i in range(len(rows) - 1):
        for j in range(ns - 1):
            a, b, c, d = i * ns + j, i * ns + j + 1, (i + 1) * ns + j + 1, (i + 1) * ns + j
            F += [(a, b, c), (a, c, d)]
    F = np.array(F, np.int64)
    p0, p1, p2 = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    n = np.cross(p1 - p0, p2 - p0)
    F[n[:, 2] < 0] = F[n[:, 2] < 0][:, ::-1]
    meshes = []
    for h in (0, 2):
        v = rot90(rot90(V, h), k)
        m = mk.Mesh(v, F.copy())
        m.uv = fold_uv(A, 'bank', rot90(V, h)[:, 0], np.full(len(V), VFAR))
        m.smooth_normals()
        meshes.append(m)
    m = mk.merge(meshes)
    m.uv = np.vstack([x.uv for x in meshes])
    m.n = np.vstack([x.n for x in meshes])
    B.add_mesh('bank', m, local=False)
    # ---- water: two halves across, three lengths (the two end pieces dive)
    up = (0, 0, 1)
    for side in (1, -1):
        w = side * (WA2 + e)
        for y0, y1 in ((-S1, -S0), (-S0, S0), (S0, S1)):
            pts = np.array([(0, y0, squash(ZW, abs(y0))), (w, y0, squash(ZW, abs(y0))),
                            (w, y1, squash(ZW, abs(y1))), (0, y1, squash(ZW, abs(y1)))])
            uv = fold_uv(A, 'water', pts[:, 0], np.full(4, VFAR))
            B.poly('water', rot90(pts, k), uv, out=up, local=False)
    # ---- details
    if kind == 'barge':
        for sx, y in ((1, 34.0), (-1, -48.0)):                    # two bollards on the towpaths
            p = rot90(np.array([[sx * (WA2 + 5.4), y, 0.0]]), k)[0]
            G.post(B, A, 'details', p[0], p[1], 6.1, 0.55, 'bollard', seg=5, base=3.0, cap='bollard')
    else:
        zb, zt = P['wall']
        u0, v0, u1, v1 = A.uv('wall')
        for side in (1, -1):                                     # the cut-stone walls, seen from the water
            x = side * WA2
            for j in range(ns - 1):
                ya, yb = Y_ST[j], Y_ST[j + 1]
                pts = np.array([(x, ya, squash(zb, abs(ya))), (x, yb, squash(zb, abs(yb))),
                                (x, yb, squash(zt, abs(yb))), (x, ya, squash(zt, abs(ya)))])
                ua, ub = u0 + (u1 - u0) * (ya + 98) / 196, u0 + (u1 - u0) * (yb + 98) / 196
                B.poly('bank_wall', rot90(pts, k), np.array([(ua, v1), (ub, v1), (ub, v0), (ua, v0)]),
                       out=rot90(np.array([[-side, 0.0, 0.0]]), k)[0], local=False)
            for y in (-50.0, -10.0, 30.0, 70.0):                 # mooring bollards on the quays
                p = rot90(np.array([[side * (WA2 + 1.9), y + (8.0 if side < 0 else 0.0), 0.0]]), k)[0]
                G.post(B, A, 'details', p[0], p[1], 8.8, 0.5, 'bollard', seg=5, base=6.8, cap='bollard')


def lock_gate(B, A, x, half, mitre, z0, z1, th, cell, top):
    """Two gate leaves across a channel at x (from y = +-half to the axis), meeting in a V that points `mitre`
    units along x (toward the upper pound)."""
    for sy in (1, -1):
        p0 = np.array([x, sy * half])
        p1 = np.array([x + mitre, 0.0])
        L = np.linalg.norm(p1 - p0)
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        c = (p0 + p1) / 2
        B.set_frame(c[0], c[1], ang)
        G.box(B, A, 'details', 0, 0, L + 0.6, th, z0, z1, cell, top, faces='nsewt')
        B.set_frame()


SPEC = [('water', 'opaque', {'emissive': (0.06, 0.08, 0.10)}), ('bank_wall', 'opaque', {}), ('details', 'opaque', {}),
        ('lights', 'opaque', {'emissive': (0.55, 0.55, 0.55)}), ('bank', 'blend_zw', {})]


def views(name, nif, terrains):
    """The brief's previews: close-up, game zoom alone, chains (row E-W, row N-S, L-turn, T, a 2-wide block), on the
    first terrain; the 3-in-a-row at game zoom on every terrain; rough ground."""
    t0 = terrains[0]
    d = os.path.dirname(nif)
    tiles = [('%s close-up on %s' % (name, t0), R.close_view(R.at(nif, [(0, 0)]), t0, dist=300)),
             ('game zoom, alone (plot ~120 px, enlarged x2)', R.game_view(R.at(nif, [(0, 0)]), t0))]
    out = [R.sheet(os.path.join(d, 'preview_close.png'), tiles)]
    out.append(chain_sheet(name, nif, t0))
    tiles = [('L-turn oblique close-up on %s' % t0, R.close_view(R.at(nif, [(-1, 0), (0, 0), (0, 1)]), t0,
                                                                  target=(-40, 40, 4.0), dist=520, pitch=48, W=900, H=600))]
    for t in terrains:
        tiles.append(('three in a row (E-W) at game zoom x2 on %s' % t, R.game_view(R.at(nif, [(-1, 0), (0, 0), (1, 0)]), t, crop=(300, 130))))
    out.append(R.sheet(os.path.join(d, 'preview_terrains.png'), tiles))
    out.append(R.sheet(os.path.join(d, 'preview_rough.png'), R.rough_tiles(nif, t0), cols=2))
    print('\n'.join(out))
    return out


def variant_of(cell, cells):
    """Decision 21's swap rule (KP applies it in the game): N and S neighbours canal (or water) and neither E nor W
    -> 'ns'; the mirror case -> 'ew'; everything else (bends, junctions, ends, single tiles) -> the cross."""
    i, j = cell
    n, s, e, w = (i, j + 1) in cells, (i, j - 1) in cells, (i + 1, j) in cells, (i - 1, j) in cells
    if n and s and not e and not w:
        return 'ns'
    if e and w and not n and not s:
        return 'ew'
    return 'cross'


def chain_models(nif, cells):
    base = nif[:-4]
    ms = []
    for c in cells:
        v = variant_of(c, set(cells))
        ms += R.at(base + ('' if v == 'cross' else '_' + v) + '.nif', [c])
    return ms


def chain_sheet(name, nif, t0):
    d = os.path.dirname(nif)
    chains = [('five in a row east-west (cross at the ends, straight between)', [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)], (0, 0)),
              ('four in a row north-south', [(0, -2), (0, -1), (0, 0), (0, 1)], (0, -0.5)),
              ('L-turn (west, centre, north): crosses only', [(-1, 0), (0, 0), (0, 1)], (0, 0)),
              ('a chain of seven with one turn', [(-3, 0), (-2, 0), (-1, 0), (0, 0), (0, 1), (0, 2), (1, 2)], (-1, 1)),
              ('two parallel runs and a junction (T)', [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (0, 1), (0, 2)], (0, 0.5)),
              ('the first pass for comparison: five in a row, all crosses', [(-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0)], (0, 0))]
    tiles = []
    for k, (label, cells, (ti, tj)) in enumerate(chains):
        ms = R.at(nif, cells) if k == len(chains) - 1 else chain_models(nif, cells)
        tiles.append(('%s - game zoom x2 on %s' % (label, t0),
                      R.game_view(ms, t0, target=(ti * R.PLOT, tj * R.PLOT, 0.0), crop=(330, 190))))
    return R.sheet(os.path.join(d, 'preview_chains.png'), tiles, cols=2)


def run(kind, mode):
    name = 'hz_impr_%s_canal' % kind
    if mode == 'stage':
        return R.stage_folder(name, 'KA', [name + '.nif', name + '_ns.nif', name + '_ew.nif', name + '.dds'])
    for v in ('ns', 'ew'):
        Bv, Av, Pv = build(kind, v)
        R.write_model(name, '%s_%s' % (name, v), Bv, Av, SPEC, name + '.dds')
    B, A, P = build(kind)
    nif, rep = R.write_model(name, name, B, A, SPEC, name + '.dds')
    if mode == 'chains':
        print(chain_sheet(name, nif, 'grassland'))
    if mode == 'full':
        views(name, nif, ['grassland', 'plains', 'desert', 'tundra'])
    elif mode == 'quick':
        t = 'grassland'
        d = os.path.dirname(nif)
        tiles = [('%s close-up' % name, R.close_view(R.at(nif, [(0, 0)]), t, dist=300)),
                 ('L-turn + row, game zoom x2', R.game_view(R.at(nif, [(-1, 0), (0, 0), (0, 1), (1, 0)]), t, crop=(300, 170)))]
        print(R.sheet(os.path.join(d, 'quick.png'), tiles))
    return nif
