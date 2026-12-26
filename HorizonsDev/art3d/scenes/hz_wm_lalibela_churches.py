# -*- coding: ascii -*-
"""Round 12 "Worldwright", Act II (batch VL) - Rock-Hewn Churches of Lalibela (BUILDING_HZ_LALIBELA_CHURCHES), lot
LSYSTEM_2x2 (36 x 36 world units). Version 3 = "Lalibela, pass 2" (2026-12-02, after Stage B of BENCH_R12.md: v2's
square trench rim stood on a hill city as a red-brown block with sloped sides - DECISIONS_R12 section 20).
v2 is kept as staging\\VL\\_work\\hz_wm_lalibela_churches.py.bak_r12lali (+ the .nif / .dds .bak_r12lali there).

The emblem of the eleven churches: Bete Giyorgis, the Church of Saint George (en.wikipedia.org "Church of Saint
George, Lalibela", staging\\VL\\_work\\refs\\wp_Church_of_Saint_George__Lalibela.txt: "carved downwards from a type of
volcanic tuff. This is the sole architectural material"; "stands in an artificial trench"). The Greek-cross plan
with three nested crosses on the flat roof, the stepped plinth and the window register are the familiar aerial
picture (commonly given; the pack's splash paints exactly this view).

v3: the church is the figure, the surround is a natural low outcrop of red tuff.
* Church: Greek cross 17.2 across (arms 6.0 wide), on a plinth step 0.5 wider, roof at 8.0 (v2: 19 across, roof
  6.0, no plinth) - it rises about 6 units out of the rock rim instead of sitting level with it.
* Rim: ONE closed rock mass on a polar grid (28 columns, every column its own jittered angle, inner radius, crest
  height and width - no straight edge, no flat top, outline round-irregular instead of a square whose corners stood
  19.5 from the centre). Profile per column: trench floor edge -> inner wall -> rounded crest 1.0-2.65 high ->
  outer face to the ground at r 11.9-13.8 -> skirt in the SAME rock (strata, no dark band) with a broken ledge about
  2 units below ground, steep (about 75 degrees) down to z -20. Steep on purpose: on falling ground the exposed rock
  ends where the skirt meets the slope, i.e. about tilt x 13 units below the origin; a gentle skirt would expose
  more (it meets a falling slope far out).
* Six tors (faceted rounded rocks, in clusters, running on down to z -14) straddle the outline and break the plan
  outline; seven talus boulders lie wholly UNDER the flat ground against the skirt (tops 1.7-3 below z 0) - unseen on
  flat ground, they come out as scattered rocks at the foot of the exposed face when the ground falls away; two
  small fallen blocks lie in the trench corners.
* The trench floor (dark tuff, z 0.3) is enclosed on every side by the rim's inner wall (crest never below 1.0), so
  its edge is never seen - on a hill it stays a pit floor; on the rising side the terrain simply buries it.

    python scenes\\hz_wm_lalibela_churches.py [quick|full]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _r12_skyline_common as S  # noqa: E402
from _r12_skyline_common import G, tk  # noqa: E402
from _r8_gfx_improvements_common import fill, lay, noise_img  # noqa: E402

import meshkit as mk  # noqa: E402

NAME = 'hz_wm_lalibela_churches'
LSYS = 'LSYSTEM_2x2'
TUFF = '#b2735a'
DARK = '#2a1a14'

AW = 3.0                     # half-width of an arm
AL = 8.6                     # reach of an arm from the centre
PL = 0.5                     # plinth step: outline offset
ZF = 0.3                     # trench floor
ZP = 1.1                     # plinth top
ZT = 8.0                     # roof height
BASE = G.BASE                # -20
NCOL = 28                    # rim columns
RNG = np.random.default_rng(1212)

# ------------------------------------------------------------------------------------------------ texture atlas
A = G.Atlas(256)
A.add('roof', 128, 0, 128, 128, pad=4)
A.grid(['wall', 'wall_end', 'plinth', 'church_foot', 'spare1', 'spare2', 'spare3', 'spare4'], 0, 0, 4, 32)
A.add('boulder', 0, 64, 64, 64, pad=3)
A.add('floor', 64, 64, 64, 64, pad=3)
A.add('rim_out', 0, 128, 256, 80, pad=3)       # u = angle around (0..1 = 360 degrees), v = depth below the crest
A.add('rim_in', 0, 208, 256, 48, pad=3)        # u = angle, v = crest (0) .. trench floor (1)
DV = 24.0                                      # rim_out: depth (units below the local crest) at v = 1


def tuff(U, V, iw, ih, base=TUFF, seed=0, amp=0.1):
    col = fill(U, base) * (1 - amp + 2 * amp * noise_img(U, V, iw, ih, 0.3, seed))[..., None]
    lich = noise_img(U, V, iw, ih, 0.12, seed + 7) > 0.68
    return lay(col, '#8d8a62', lich * 0.35)


def ring_noise(U, V, rad, height, scale, seed, octaves=3):
    """Noise seamless around the strip: U (0..1) runs once round a circle of `rad` texture units, V over `height`."""
    a = 2 * np.pi * U
    P = np.stack([(rad * np.cos(a)).ravel(), (rad * np.sin(a)).ravel(), (V * height).ravel()], 1)
    return tk.fbm(P, scale, octaves, seed).reshape(U.shape)


def p_roof(U, V, iw, ih):
    """The roof seen from above over the whole cross (U = x, V = -y over -AL..AL): three nested carved crosses."""
    X = (U - 0.5) * 2 * AL
    Y = (0.5 - V) * 2 * AL
    col = tuff(U, V, iw, ih, base='#c4866c', seed=1, amp=0.07)

    def cross_d(w, l):
        return np.minimum(np.maximum(np.abs(X) - w, np.abs(Y) - l), np.maximum(np.abs(X) - l, np.abs(Y) - w))
    for (w, l) in ((AW - 0.75, AL - 0.75), (AW - 1.6, AL - 1.6), (AW - 2.35, AL - 2.35)):
        d = cross_d(w, l)
        col = lay(col, '#6e3e2c', (np.abs(d) < 0.2) * 1.0)
        col = lay(col, '#e6b39a', ((d > 0.2) & (d < 0.38)) * 1.0)
    return lay(col, '#dca085', (cross_d(AW, AL) > -0.3) * 1.0)


def p_wall(end):
    """A church wall (v 0 = the roof edge, 1 = the plinth top): a cornice, two registers of windows (upper arched,
    lower square, as on Bete Giyorgis), a door on the arm ends; slightly darker toward the foot."""
    def f(U, V, iw, ih):
        col = tuff(U, V, iw, ih, seed=2 + end)
        col = lay(col, '#dca085', (V < 0.06) * 1.0)
        col = lay(col, '#7a4433', ((V >= 0.06) & (V < 0.095)) * 1.0)
        spots = (0.5,) if end else (0.27, 0.73)
        w = 0.085 if end else 0.07
        for uc in spots:
            m = G.box_mask(U, V, uc - w, uc + w, 0.22, 0.42) + (np.hypot((U - uc) / w, (V - 0.22) / w) < 1) * (V < 0.22)
            col = lay(col, DARK, np.clip(m, 0, 1))
            if not end:
                col = lay(col, DARK, G.box_mask(U, V, uc - w * 0.8, uc + w * 0.8, 0.55, 0.68))
        if end:
            col = lay(col, DARK, G.box_mask(U, V, 0.41, 0.59, 0.70, 1.0))
        return col * (1 - 0.25 * np.clip((V - 0.6) / 0.4, 0, 1))[..., None]
    return f


def p_plinth(U, V, iw, ih):
    """The stepped plinth (v 0 = its top edge): pale top edge, two step lines."""
    col = tuff(U, V, iw, ih, base='#b77a60', seed=5, amp=0.08)
    col = lay(col, '#d69a80', (V < 0.12) * 1.0)
    return lay(col, '#80493a', (np.abs(V - 0.5) < 0.05) * 0.8)


def p_rim_out(U, V, iw, ih):
    """The outcrop's outside (v 0 = the local crest, v 1 = DV units deeper): weathered pale crest, then red tuff with
    wavy bedding planes and ledges, lichen; the same rock all the way down (no dark skirt)."""
    rad = iw / (2 * np.pi)
    n1 = ring_noise(U, V, rad, ih, 0.08, 31)
    n2 = ring_noise(U, V, rad, ih, 0.22, 32)
    depth = V * DV
    col = fill(U, '#a8664e') * (0.84 + 0.30 * n2)[..., None]
    bed = np.modf(depth / 1.7 + 1.2 * n1 + 10)[0]
    col *= (0.90 + 0.16 * bed)[..., None]
    col = lay(col, '#7d4636', (bed > 0.92) * 0.55)                     # bedding joints
    top = np.clip(1 - (depth - 0.35) / 0.6, 0, 1)                     # weathered crest
    col = lay(col, '#c98d70', top * (0.75 + 0.25 * n2))
    lich = ring_noise(U, V, rad, ih, 0.15, 33) > 0.66
    col = lay(col, '#8d8a62', lich * 0.30)
    # vertical joints (columnar weathering of the tuff): wavy dark lines, broken
    uu = U * 23 + 0.9 * ring_noise(U, V, rad, ih, 0.05, 34)
    joint = (np.abs(np.modf(uu)[0] - 0.5) < 0.045) & (ring_noise(U, V, rad, ih, 0.1, 35) > 0.42)
    col = lay(col, '#6a3a2c', joint * 0.6)
    return col


def p_rim_in(U, V, iw, ih):
    """The trench wall (v 0 = crest, 1 = the trench floor): tool-marked tuff growing darker downward."""
    rad = iw / (2 * np.pi)
    n2 = ring_noise(U, V, rad, ih, 0.2, 41)
    col = fill(U, '#9c5e48') * (0.86 + 0.26 * n2)[..., None]
    col = lay(col, '#c98a6e', np.clip(1 - (V - 0.08) / 0.1, 0, 1))
    return col * (1 - 0.48 * V)[..., None]


def p_floor(U, V, iw, ih):
    col = tuff(U, V, iw, ih, base='#4a2c20', seed=15, amp=0.15)
    return col


A.paint('roof', p_roof)
A.paint('wall', p_wall(0))
A.paint('wall_end', p_wall(1))
A.paint('plinth', p_plinth)
A.paint('church_foot', lambda U, V, iw, ih: tuff(U, V, iw, ih, base='#8a5040', seed=4))
A.paint('boulder', lambda U, V, iw, ih: tuff(U, V, iw, ih, base='#ad6c52', seed=21, amp=0.16))
A.paint('floor', p_floor)
A.paint('rim_out', p_rim_out)
A.paint('rim_in', p_rim_in)
for k in range(1, 5):
    A.paint('spare%d' % k, G.p_flat('#808080', 0.0, 20 + k))

B = G.Builder()
P = 'solid'

# ------------------------------------------------------------------------------------------------ the church


def cross_outline(w, l):
    return [(-w, -l), (w, -l), (w, -w), (l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w)]


ENDS = {0, 3, 6, 9}
OUT_W = cross_outline(AW, AL)
OUT_P = cross_outline(AW + PL, AL + PL)
for i in range(12):
    # plinth: a pale step from the trench floor to ZP
    p0, p1 = np.array(OUT_P[i]), np.array(OUT_P[(i + 1) % 12])
    e = p1 - p0
    G.wall(B, A, P, p0, p1, ZF, ZP, 'plinth', (e[1], -e[0], 0.0), base=ZF)   # below ZF: hidden by the enclosed floor
    # walls from the plinth top to the roof
    p0, p1 = np.array(OUT_W[i]), np.array(OUT_W[(i + 1) % 12])
    e = p1 - p0
    G.wall(B, A, P, p0, p1, ZP, ZT, 'wall_end' if i in ENDS else 'wall', (e[1], -e[0], 0.0), base=ZP)

u0, v0, u1, v1 = A.uv('roof')


def roof_quad(x0, y0, x1, y1, z=ZT, cell=None):
    pts = np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]])
    if cell is None:
        uv = np.stack([u0 + (u1 - u0) * (pts[:, 0] + AL) / (2 * AL), v0 + (v1 - v0) * (AL - pts[:, 1]) / (2 * AL)], 1)
    else:
        uv = G.quad_uv(A.uv(cell))
    B.poly(P, pts, uv, out=(0, 0, 1), local=False)


def cross_top(w, l, z, cell=None):
    roof_quad(-w, -w, w, w, z, cell)
    roof_quad(-w, w, w, l, z, cell)
    roof_quad(-w, -l, w, -w, z, cell)
    roof_quad(w, -w, l, w, z, cell)
    roof_quad(-l, -w, -w, w, z, cell)


cross_top(AW, AL, ZT)
# the plinth's top ring between the two outlines: 12 trapezoids
cu = A.uv('plinth')
for i in range(12):
    a0, a1 = np.array(OUT_P[i]), np.array(OUT_P[(i + 1) % 12])
    b0, b1 = np.array(OUT_W[i]), np.array(OUT_W[(i + 1) % 12])
    pts = np.array([[a0[0], a0[1], ZP], [a1[0], a1[1], ZP], [b1[0], b1[1], ZP], [b0[0], b0[1], ZP]])
    uv = np.array([[cu[0], cu[1]], [cu[2], cu[1]], [cu[2], cu[1] + 0.1 * (cu[3] - cu[1])], [cu[0], cu[1] + 0.1 * (cu[3] - cu[1])]])
    B.poly(P, pts, uv, out=(0, 0, 1), local=False)

# ------------------------------------------------------------------------------------------------ the rim (outcrop)


def smooth_noise(theta, seed, terms=((2, 1.0), (3, 0.7), (5, 0.45), (7, 0.3))):
    """A smooth periodic function of the angle in about -1..1."""
    r = np.random.default_rng(seed)
    out = np.zeros_like(theta)
    tot = 0.0
    for (f, a) in terms:
        out += a * np.sin(f * theta + r.uniform(0, 2 * np.pi))
        tot += a
    return out / tot * 1.6


def ray_exit(theta, w, l):
    """Distance from the centre along angle theta to the edge of the cross with half-width w and reach l."""
    c, s = abs(math.cos(theta)), abs(math.sin(theta))
    t1 = min(w / c if c > 1e-9 else 1e9, l / s if s > 1e-9 else 1e9)
    t2 = min(l / c if c > 1e-9 else 1e9, w / s if s > 1e-9 else 1e9)
    return max(t1, t2)


step = 2 * np.pi / NCOL
TH = np.arange(NCOL) * step + RNG.uniform(-0.28, 0.28, NCOL) * step + 0.11
n_in = smooth_noise(TH, 1)
n_h = smooth_noise(TH, 2)
n_w = smooth_noise(TH, 3)
n_l = smooth_noise(TH, 4)
hf = RNG.uniform(-1, 1, NCOL)                  # per-column roughness

R_IN = np.array([max(ray_exit(t, AW + PL, AL + PL) + 0.85, 10.2 + 0.45 * a + 0.15 * b)
                 for t, a, b in zip(TH, n_in, hf)])
HC = np.clip(1.75 + 0.75 * n_h + 0.3 * hf, 1.0, 2.7)            # crest height: saddles and humps
W_CREST = 0.55 + 0.25 * (n_w + 1) / 2 + 0.1 * hf                # inner wall top -> crest
W_OUT = np.clip(0.7 + 0.9 * (n_w + 1) / 2 + 0.35 * RNG.uniform(-1, 1, NCOL) + 0.2 * HC, 0.6, 2.4)   # crest -> foot
LEDGE_Z = -1.9 - 0.9 * n_l + 0.5 * hf          # the broken bedding ledge below ground
LEDGE_W = np.clip(0.4 + 0.9 * smooth_noise(TH, 5, ((3, 1.0), (4, 0.8), (6, 0.5))) + 0.35 * RNG.uniform(-1, 1, NCOL), 0.0, 1.4)
JIT = RNG.uniform(-1, 1, (NCOL, 12, 2))        # per-vertex roughness of the outer face and skirt (radius, height)


def profile(k):
    """(r, z) rings of column k from the trench floor edge out and down to BASE."""
    ri, h, wc, wo = R_IN[k], HC[k], W_CREST[k], W_OUT[k]
    rc = ri + wc
    rf = rc + 0.35 + wo
    lz, lw = LEDGE_Z[k], LEDGE_W[k]
    j = JIT[k]
    return [
        (ri, ZF),                                   # 0 trench floor edge (foot of the trench wall)
        (rc, h - 0.3 - 0.1 * hf[k]),                # 1 inner shoulder
        (rc + 0.3, h),                              # 2 crest
        (rc + 0.35 + 0.35 * wo, h - 0.45 - 0.15 * hf[k]),   # 3 outer shoulder
        (rf - 0.15 + 0.2 * j[5, 0], 0.4 * h),       # 4 outer face
        (rf, 0.0),                                  # 5 FOOT (flat ground)
        (rf + 0.3 + 0.3 * j[7, 0], lz + 0.6 + 0.3 * j[7, 1]),   # 6 skirt
        (rf + 0.35 + lw + 0.25 * j[8, 0], lz),                  # 7 ledge (missing where lw ~ 0)
        (rf + 0.55 + lw + 0.5 * j[9, 0], lz - 2.4 + 0.6 * j[9, 1]),   # 8
        (rf + 1.2 + lw + 0.7 * j[10, 0], lz - 6.5 + 1.0 * j[10, 1]),  # 9
        (rf + 3.6 + lw, BASE),                      # 10
    ]


PROF = [profile(k) for k in range(NCOL)]
NR = len(PROF[0])
FOOT = 5
INNER = 1                                           # rings 0..1 are the trench wall (rim_in strip)


def rim_vertex(k, i):
    kk = k % NCOL
    t = TH[kk] + (2 * np.pi if k >= NCOL else 0.0)
    r, z = PROF[kk][i]
    return np.array([r * math.cos(t), r * math.sin(t), z])


def rim_uv(k, i, inner):
    kk = k % NCOL
    u = (k if k < NCOL else NCOL) / float(NCOL)
    z = PROF[kk][i][1]
    h = HC[kk]
    if inner:
        c = A.uv('rim_in')
        v = np.clip((h - z) / (h - ZF), 0, 1)
    else:
        c = A.uv('rim_out')
        v = np.clip((h - z) / DV, 0, 1)
    return np.array([c[0] + (c[2] - c[0]) * u, c[1] + (c[3] - c[1]) * v])


for k in range(NCOL):
    for i in range(NR - 1):
        inner = i < INNER
        a, b = rim_vertex(k, i), rim_vertex(k + 1, i)
        c, d = rim_vertex(k + 1, i + 1), rim_vertex(k, i + 1)
        ua, ub, uc, ud = (rim_uv(k, i, inner), rim_uv(k + 1, i, inner), rim_uv(k + 1, i + 1, inner), rim_uv(k, i + 1, inner))
        # front = away from the rock: d(profile) x d(angle)
        for tri, uvs in (((a, b, c), (ua, ub, uc)), ((a, c, d), (ua, uc, ud))):
            di = (c + d) / 2 - (a + b) / 2
            dt = (b + c) / 2 - (a + d) / 2
            B.poly(P, np.array(tri), np.array(uvs), out=np.cross(di, dt), local=False)

# the trench floor: a fan from the centre to the floor edge ring (the church covers the middle)
fu = A.uv('floor')
RMAX = R_IN.max() + 0.5


def floor_uv(p):
    return [fu[0] + (fu[2] - fu[0]) * (0.5 + p[0] / (2 * RMAX)), fu[1] + (fu[3] - fu[1]) * (0.5 - p[1] / (2 * RMAX))]


ctr = np.array([0.0, 0.0, ZF])
for k in range(NCOL):
    a, b = rim_vertex(k, 0), rim_vertex(k + 1, 0)
    B.poly(P, np.array([ctr, a, b]), np.array([floor_uv(ctr), floor_uv(a), floor_uv(b)]), out=(0, 0, 1), local=False)

# ------------------------------------------------------------------------------------------------ tors and boulders
bu = A.uv('boulder')


def tor(x, y, rx, ry, top, deep, rot, seed, seg=7, amp=0.2, hd=None):
    """A faceted rock: a rounded crown (dome height hd over its widest ring) that runs on down, steep and slightly
    flaring, to `deep` (under the ground, open there). Every vertex is roughened (radius +-amp, height a little)."""
    r = np.random.default_rng(seed)
    hd = 0.85 * min(rx, ry) if hd is None else hd
    prof = [(0.0, top), (0.5, top - 0.2 * hd), (0.86, top - 0.58 * hd), (1.0, top - hd)]
    if deep < top - hd - 0.5:
        prof += [(1.05, max(deep, top - hd - 2.5)), (1.12, deep)]
    ang = np.arange(seg) * 2 * np.pi / seg + r.uniform(-0.25, 0.25, seg) * 2 * np.pi / seg
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    rings = []
    for i, (f, z) in enumerate(prof):
        ring = []
        for k in range(seg):
            if f == 0.0:
                ring.append(np.array([x, y, z]))
                continue
            g = f * (1 + amp * r.uniform(-1, 1))
            lx, ly = rx * g * math.cos(ang[k]), ry * g * math.sin(ang[k])
            zz = z + (0.12 * hd * r.uniform(-1, 1) if 0 < i < 4 else 0.0)
            ring.append(np.array([x + ca * lx - sa * ly, y + sa * lx + ca * ly, zz]))
        rings.append(ring)
    R = max(rx, ry) * 1.3

    def uv(p):
        return [bu[0] + (bu[2] - bu[0]) * np.clip(0.5 + (p[0] - x) / (2 * R), 0, 1),
                bu[1] + (bu[3] - bu[1]) * np.clip(0.5 - (p[1] - y) / (2 * R) + 0.03 * (top - p[2]), 0, 1)]
    ctr = np.array([x, y, 0.0])
    for i in range(len(rings) - 1):
        for k in range(seg):
            a, b = rings[i][k], rings[i][(k + 1) % seg]
            c, d = rings[i + 1][(k + 1) % seg], rings[i + 1][k]
            tris = [(a, d, c)] if i == 0 else [(a, d, c), (a, c, b)]
            for tri in tris:
                m = (tri[0] + tri[1] + tri[2]) / 3.0
                o = m - np.array([x, y, min(m[2], top - hd) - 0.5 * hd])
                B.poly(P, np.array(tri), np.array([uv(q) for q in tri]), out=o, local=False)


def col_at(theta):
    k = int(np.argmin(np.abs((TH - theta + np.pi) % (2 * np.pi) - np.pi)))
    return k


TORS = [  # angle (deg), radial offset from the foot, rx, ry, height over the local crest (uneven on purpose: clusters
    (8, 0.1, 2.9, 2.0, 1.0),      # and gaps, so that from above the rim does not read as a toothed wheel)
    (31, 0.6, 1.6, 1.3, -0.2),
    (122, 0.2, 2.4, 1.8, 0.6),
    (207, 0.0, 3.0, 2.1, 0.9),
    (229, 0.5, 1.7, 1.4, 0.0),
    (305, 0.3, 2.0, 1.5, 0.3),
]
for j, (deg, dr, rx, ry, dh) in enumerate(TORS):
    t = math.radians(deg)
    k = col_at(t)
    rf = PROF[k][FOOT][0]
    r = rf + dr
    tor(r * math.cos(t), r * math.sin(t), rx, ry, HC[k] + dh, -14.0, deg + 90 + 20 * j, 50 + j, seg=6)

# talus: boulders lying UNDER the flat ground against the skirt (tops 1.5-3.5 below z 0): invisible on flat ground,
# they come out as scattered rocks at the foot of the exposed face when the ground falls away (hill city)
TALUS = [(0, 1.6, 1.7, -2.0), (52, 2.0, 1.9, -2.6), (105, 1.7, 1.6, -1.8), (155, 2.2, 2.0, -3.0), (208, 1.6, 1.6, -1.8),
         (260, 2.1, 1.9, -2.8), (310, 1.7, 1.6, -2.0)]
for j, (deg, dr, rx, ztop) in enumerate(TALUS):
    t = math.radians(deg)
    rf = PROF[col_at(t)][FOOT][0]
    r = rf + dr
    tor(r * math.cos(t), r * math.sin(t), rx, rx * 0.8, ztop, -14.0, deg * 1.7, 60 + j, seg=5, amp=0.25)

# two small fallen blocks in the trench corners (on the floor)
for j, deg in enumerate((50, 222)):
    t = math.radians(deg)
    r = 0.5 * (R_IN[col_at(t)] + ray_exit(t, AW + PL, AL + PL))
    tor(r * math.cos(t), r * math.sin(t), 0.85, 0.65, ZF + 0.8, ZF - 0.4, deg, 80 + j, seg=6, amp=0.15, hd=1.0)

SPEC = [(P, 'opaque', {})]
META = {
    'type': 'BUILDING_HZ_LALIBELA_CHURCHES',
    'art_define': 'ART_DEF_BUILDING_HZ_LALIBELA_CHURCHES',
    'LSystem': LSYS,
    'nif': 'Art/Terrain/Horizons/%s/%s.nif' % (NAME, NAME),
    'fInterfaceScale': 1.4,
    'facing': 'a Greek cross in a round-irregular rock-cut pit: the same from every side; no preferred side.',
}
NOTES = ('Lalibela v3 (pass 2, Bete Giyorgis): Greek-cross church 17.2 across on a plinth, roof at 8.0 with three '
         'nested carved crosses, two window registers; trench floor at 0.3 enclosed by an irregular red-tuff outcrop rim '
         '(crest 1.0-2.65, outer foot r 11.9-13.8, steep rock skirt with a broken ledge to z -20), six tors on the rim, '
         'seven talus boulders under the ground. No ground sheet, no straight outer wall.')

if __name__ == '__main__':
    print('rim: inner r %.1f..%.1f, crest %.2f..%.2f, foot r %.1f..%.1f' % (
        R_IN.min(), R_IN.max(), HC.min(), HC.max(), min(p[FOOT][0] for p in PROF), max(p[FOOT][0] for p in PROF)))
    S.main(NAME, B, A, SPEC, META, NOTES, neighbours=('stonehenge', 'kremlin', 'angkor_wat'))
