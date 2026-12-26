# -*- coding: utf-8 -*-
"""Red Coral (map resource, sea; round 7 batch TR): a small coral-fishing boat at anchor with its wooden cross dredge
(the "St Andrew's cross" of the Mediterranean coral fishers) hanging over the side, and just under the surface a pale
rock with branching red coral sprigs, seen through the water; a blended wave decal round hull and dredge.

Origin = the water surface (sea plot). The game draws its own half-transparent water over everything under z = 0.
* Part 'boat' (opaque, the 256 texture DXT1): double-ended open boat (50 x 16, keel at -5, gunwale +3.5..+5), weathered
  blue sides with a cream sheer strake, planked deck; a mast (+31) with a lateen yard and the sail furled along it;
  a heap of harvested red coral amidships (above water, full strength: the signature colour); the cross dredge (two
  beams 26 long, awash at z 0) with net bags hanging from its arms, a rope to the gunwale; an anchor line at the bow.
  A pale submerged rock (top -9, flanks to -24 along a ragged outline) under and beside the boat.
* Part 'coral' (opaque, same texture, emissive 0.5 so the red still reads through 50 % water): nine fan-shaped
  colonies on the rock, tips at -1.5..-0.5; red coral bits caught in the dredge nets.
* Part 'surf' (blended, 256 DXT5, z 1.2-1.5): wake ring round the hull, ripples round the dredge.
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
import _r7_mod_e_common as E  # noqa: E402

NAME = 'hz_bn_red_coral'
T_ROCK, T_HULL, T_DECK, T_WOOD, T_SAIL, T_CORAL, T_NET, T_ROPE = 1, 2, 3, 4, 5, 6, 7, 8
BOAT = (8.0, 14.0, 14.0)            # centre x, y, heading (degrees, bow towards +x turned)
DREDGE = (-2.0, -14.0, 20.0)        # centre x, y, turn
L, B = 50.0, 16.0


def place(m, x, y, rot):
    m.rotate_z(rot)
    m.translate(x, y, 0)
    return m


# ------------------------------------------------------------------------------------------------ boat
def hull():
    K = 15
    t = np.linspace(0, 1, K)
    xs = (t - 0.5) * L
    half = np.sin(np.pi * np.clip(t, 0.0, 1.0)) ** 0.7
    rx = 0.4 + (B / 2 - 0.4) * half                    # beam
    ry = 1.0 + 6.0 * half ** 0.6                        # depth half-axis
    zc = -0.8 + 2.2 * (2 * t - 1) ** 4                  # ends rise (sheer)
    P = np.stack([xs, np.zeros(K), zc], 1)
    U = np.tile([0.0, 0.0, 1.0], (K, 1))
    m = E.sweep(P, U, rx, ry, seg=12, cap0=True, cap1=True)
    deck = 3.6 + 1.6 * (2 * m.v[:, 0] / L) ** 4        # deck line with sheer
    m.v[:, 2] = np.minimum(m.v[:, 2], deck)
    m.v[:, 2] = np.maximum(m.v[:, 2], -5.0)            # flat keel line
    m.c = None
    m = m.crease_normals(40.0)
    return E.tag(m, T_HULL)


def rig():
    parts = []
    mast = m3.limb((L * 0.18, 0, 3.5), (L * 0.16, 0, 31.0), 1.1, 0.7, seg=6)
    parts.append(E.tag(mast, T_WOOD))
    # lateen yard slanting down to the bow, sail furled along it (a fat cream roll)
    a, b = np.array([L * 0.47, 0.6, 7.0]), np.array([-L * 0.3, 0.6, 33.0])
    parts.append(E.tag(m3.limb(a, b, 0.45, 0.35, seg=5), T_WOOD))
    s0, s1 = a + (b - a) * 0.12, a + (b - a) * 0.86
    sail = E.sweep([s0, (s0 + s1) / 2 + [0, 0.5, -0.6], s1], [[0, 0, 1]] * 3, [1.0, 1.6, 0.9], [1.1, 1.8, 1.0], seg=6)
    parts.append(E.tag(sail, T_SAIL))
    # thwarts / gunwale cap pieces: two cross benches give the open boat some structure
    for x in (-L * 0.25, L * 0.32):
        bx = mk.box(1.6, B * 0.75, 0.8, z0=3.6)
        bx.translate(x, 0, 0)
        parts.append(E.tag(bx, T_WOOD))
    # tiller
    parts.append(E.tag(m3.limb((-L * 0.48, 0, 5.0), (-L * 0.36, 0.5, 6.5), 0.4, 0.35, seg=4), T_WOOD))
    # anchor line from the bow into the water
    parts.append(E.tag(m3.limb((L * 0.5, 0, 4.6), (L * 0.5 + 9, 1.0, -8.0), 0.35, 0.35, seg=4, cap_top=False), T_ROPE))
    return parts


def coral_heap():
    """Harvested coral piled amidships: a low red mound bristling with short branches."""
    parts = []
    d = mk.dome(10.0, 5.6, 3.2, seg=10, rings=3, z0=3.4)
    d.translate(-2.0, 0, 0)
    parts.append(E.tag(d, T_CORAL))
    r = np.random.default_rng(4)
    for k in range(9):
        x0, y0 = -2 + r.uniform(-6, 6), r.uniform(-3.2, 3.2)
        z0 = 4.0 + 1.5 * (1 - (abs(x0 + 2) / 7.5) ** 2)
        ang = r.uniform(0, 2 * np.pi)
        tip = (x0 + 4 * math.cos(ang), y0 + 2.0 * math.sin(ang), z0 + r.uniform(1.5, 3.0))
        parts.append(E.tag(m3.limb((x0, y0, z0 - 0.5), tip, 0.7, 0.35, seg=4), T_CORAL))
    return parts


def boat():
    parts = [hull()] + rig()
    co = coral_heap()
    x, y, h = BOAT
    for p in parts + co:
        place(p, x, y, h)
    return parts, co


# ------------------------------------------------------------------------------------------------ dredge
def dredge():
    parts, coral = [], []
    x, y, rot = DREDGE
    for a in (45, -45):
        bm = mk.box(26.0, 1.8, 1.8, z0=-1.0)
        bm.rotate_z(a)
        parts.append(E.tag(bm, T_WOOD))
    # net bags at the four arm ends (dark tangled mesh, hanging under the water) with coral bits caught in them
    r = np.random.default_rng(9)
    for k, a in enumerate((45, 135, 225, 315)):
        ex, ey = 12.0 * math.cos(math.radians(a)), 12.0 * math.sin(math.radians(a))
        bag = mk.ellipsoid(3.2, 2.6, 4.0, seg=7, rings=4, z0=-3.2)
        bag = mk.displace(bag, 0.8, 1 / 2.0, 2, seed=k)
        bag.translate(ex, ey, 0)
        parts.append(E.tag(bag, T_NET))
        for j in range(3):
            bx, by = ex + r.uniform(-2, 2), ey + r.uniform(-2, 2)
            coral.append(E.tag(m3.limb((bx, by, -1.0), (bx + r.uniform(-2, 2), by + r.uniform(-2, 2), 1.4), 0.6, 0.3,
                                       seg=4), T_CORAL))
    # rope up to the boat's gunwale (in the dredge frame: towards +y)
    bx, by, h = BOAT
    c, s = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
    gx, gy = bx + 1.0 - x, by - B / 2 + 1.0 - y
    gx, gy = gx * c - gy * s, gx * s + gy * c
    parts.append(E.tag(m3.limb((0, 0, 0.8), (gx, gy, 4.8), 0.4, 0.4, seg=4), T_ROPE))
    for p in parts + coral:
        place(p, x, y, rot)
    return parts, coral


# ------------------------------------------------------------------------------------------------ reef + colonies
RX, RY, RC = 34.0, 27.0, (-10.0, -4.0)
rng = np.random.default_rng(3)
PH = rng.uniform(0, 2 * np.pi, 3)


def reef_z(s):
    return -8.5 - 12.0 * np.clip(s, 0, None) ** 2.2


def rock():
    radii = np.array([0.15, 0.32, 0.5, 0.66, 0.8, 0.92, 1.05, 1.2, 1.35])
    nseg = 22
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    w = 1 + 0.15 * (0.5 * np.sin(2 * a + PH[0]) + 0.3 * np.sin(3 * a + PH[1]) + 0.2 * np.sin(5 * a + PH[2]))
    Rr, A = np.meshgrid(radii, a, indexing='ij')
    W = np.broadcast_to(w, Rr.shape)
    X, Y = Rr * W * np.cos(A) * RX + RC[0], Rr * W * np.sin(A) * RY + RC[1]
    Z = reef_z(Rr) + 2.5 * (tk.fbm(tk.p3(X / 8.0, Y / 8.0), 1.0, 3, 6).reshape(X.shape) - 0.5) * 2 * (Rr < 1.0)
    v = np.vstack([[[RC[0], RC[1], reef_z(0.0) + 0.5]], np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)])
    f = []
    j = np.arange(nseg)
    jn = (j + 1) % nseg
    f.append(np.stack([np.zeros(nseg, np.int64), 1 + j, 1 + jn], 1))
    for k in range(len(radii) - 1):
        b0, b1 = 1 + k * nseg, 1 + (k + 1) * nseg
        f += [np.stack([b0 + j, b1 + j, b1 + jn], 1), np.stack([b0 + j, b1 + jn, b0 + jn], 1)]
    m = mk.Mesh(v, np.vstack(f))
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    return E.tag(m.smooth_normals(), T_ROCK)


def colony(x, y, z0, h, face, seed):
    """A fan of red coral: trunk, then two orders of forking branches in a (roughly) vertical plane."""
    r = np.random.default_rng(seed)
    fv = np.array([math.cos(math.radians(face)), math.sin(math.radians(face)), 0.0])
    out = []

    def grow(p, d, length, rad, depth):
        q = p + d * length
        out.append(E.tag(m3.limb(p, q, rad, rad * 0.75, seg=4, cap_top=(depth == 0)), T_CORAL))
        if depth == 0:
            return
        for sgn in (-1, 1):
            ang = sgn * r.uniform(0.35, 0.65)
            nd = d * math.cos(ang) + fv * math.sin(ang)
            nd = nd + r.uniform(-0.15, 0.15, 3) * [1, 1, 0]
            nd /= np.linalg.norm(nd)
            grow(q, nd, length * r.uniform(0.62, 0.78), rad * 0.72, depth - 1)
        if depth == 2 and r.random() < 0.6:
            grow(q, d, length * 0.6, rad * 0.7, depth - 2)

    base = np.array([x, y, z0 - 1.5])
    grow(base, np.array([0, 0, 1.0]), h * 0.4, 2.4, 2)
    return out


def colonies():
    pts = [(-22, -12, 30), (-6, -22, -20), (-32, 2, 70), (8, -4, 10), (-14, 6, -40), (-22, -27, 15), (12, -22, 80), (-36, -14, 50), (-8, -6, 120)]
    out = []
    for i, (x, y, face) in enumerate(pts):
        s = math.hypot((x - RC[0]) / RX, (y - RC[1]) / RY)
        z0 = float(reef_z(s))
        h = -0.8 - z0                                  # tips just under the surface
        out += colony(x, y, z0, h, face, 50 + i)
    return out


# ------------------------------------------------------------------------------------------------ paint
def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    t = E.tid(C)
    K = len(P)
    z = P[:, 2]
    n1 = tk.fbm(P, 1 / 2.5, 3, 1)
    n2 = tk.fbm(P, 1 / 9.0, 3, 2)
    bx, by, bh = BOAT
    c, s = math.cos(math.radians(-bh)), math.sin(math.radians(-bh))
    lx = (P[:, 0] - bx) * c - (P[:, 1] - by) * s           # boat-local coordinates
    ly = (P[:, 0] - bx) * s + (P[:, 1] - by) * c
    # rock: pale limestone (it is seen through the water at half strength: paint it light), darker toward the floor
    rk = tk.mix(np.tile(tk.C('#d8d2b8'), (K, 1)), tk.C('#b4ad94'), n2)
    rk = tk.mix(rk, tk.C('#8f8a70'), tk.smoothstep(0.55, 0.8, tk.ridged(P, 1 / 4.0, 3, 5)) * 0.6)
    rk = tk.mix(rk, tk.C('#2c4a5a'), tk.smoothstep(-12, -22, z) * 0.85)
    # hull: weathered blue, cream sheer strake, red-brown bottom, dark wet band at the waterline
    hl = tk.mix(np.tile(tk.C('#2f6aa0'), (K, 1)), tk.C('#5d8fb8'), tk.smoothstep(0.5, 0.8, n1) * 0.6)
    hl = tk.mix(hl, tk.C('#ece4cc'), tk.smoothstep(2.9, 3.1, z) * tk.smoothstep(3.7, 3.5, z))
    hl = tk.mix(hl, tk.C('#7a3a26'), tk.smoothstep(0.3, -0.3, z))
    hl = tk.mix(hl, tk.C('#2a3238'), tk.smoothstep(0.7, 0.1, z) * tk.smoothstep(-0.6, 0.1, z) * 0.5)
    top = tk.smoothstep(0.75, 0.95, N[:, 2])                  # the flat deck of the hull mesh
    plank = 0.5 + 0.5 * np.sin(ly * 2.4)
    dk = tk.mix(np.tile(tk.C('#a8865a'), (K, 1)), tk.C('#c8a678'), plank * 0.5 + 0.3 * n1)
    rim = tk.smoothstep(B / 2 - 2.2, B / 2 - 1.2, np.abs(ly) + 2.0 * (np.abs(lx) / (L / 2)) ** 4 * B / 2)
    dk = tk.mix(dk, tk.C('#3b6f9e'), rim)                     # painted gunwale cap
    hl = tk.mix(hl, dk, top)
    wd = tk.mix(np.tile(tk.C('#7a5a3a'), (K, 1)), tk.C('#a07a50'), n1)
    wd = tk.mix(wd, tk.C('#3a2c20'), tk.smoothstep(0.5, -0.8, z) * 0.7)
    sl = tk.mix(np.tile(tk.C('#efe6cc'), (K, 1)), tk.C('#d6c8a4'), n1)
    co = tk.mix(np.tile(tk.C('#ff3020'), (K, 1)), tk.C('#f01a14'), n1)
    co = tk.mix(co, tk.C('#ff7a5a'), tk.smoothstep(0.7, 0.95, N[:, 2]) * 0.4)
    nt = tk.mix(np.tile(tk.C('#5a4e3e'), (K, 1)), tk.C('#8a7a5c'), tk.smoothstep(0.4, 0.6, tk.fbm(P, 1 / 0.9, 2, 7)))
    rp = tk.mix(np.tile(tk.C('#b8a47c'), (K, 1)), tk.C('#8a7650'), n1)
    col = rk
    for tag_, cc in ((T_HULL, hl), (T_WOOD, wd), (T_SAIL, sl), (T_CORAL, co), (T_NET, nt), (T_ROPE, rp)):
        col = np.where((t == tag_)[:, None], cc, col)
    ao = PROBE.ao(P, N, radius=10, dirs=8, steps=6, strength=0.45)
    ao = np.where((t == T_CORAL) | (t == T_SAIL), 0.6 + 0.4 * ao, ao)
    return np.clip(col * (0.62 + 0.38 * ao)[:, None], 0, 1)


def surf_mesh(rects):
    bx, by, bh = BOAT
    hullring = E.decal(0.52, 1.0, 1.25, seg=28, sx=L * 0.75, sy=B * 1.3, rot=bh, x=bx, y=by)
    E.to_rect(hullring, rects[0])
    dx, dy, dr = DREDGE
    rip = E.decal(0, 21.0, 1.4, seg=20, x=dx, y=dy, rot=dr)
    E.to_rect(rip, rects[1])
    an = E.decal(0.4, 4.5, 1.5, seg=12, x=bx + (L * 0.5 + 9) * math.cos(math.radians(bh)),
                 y=by + (L * 0.5 + 9) * math.sin(math.radians(bh)))
    E.to_rect(an, rects[1])
    return mk.merge([hullring, rip, an])


def build():
    global PROBE
    bparts, bcoral = boat()
    dparts, dcoral = dredge()
    solid = mk.merge([rock()] + bparts + dparts)
    coral = mk.merge(colonies() + bcoral + dcoral)
    # one atlas for both opaque parts: unwrap together, then split by the coral tag
    allm = mk.merge([solid, coral])
    allm = mk.box_unwrap(allm, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(allm, res=256, ground=-24.0)
    img = tk.bake(allm, 256, shader, ss=2)
    is_coral = E.tid(allm.c)[allm.f[:, 0]] == T_CORAL
    pa, pb = _split(allm, ~is_coral), _split(allm, is_coral)
    surf, rects = E.atlas([E.surf_texture(128, seed=2, inner=0.6, density=0.9),
                           E.ripple_texture(128, rings=(0.35, 0.55, 0.75, 0.92), width=0.05, core=0.0)], 2)
    foam = surf_mesh(rects)
    print(mk.budget([pa, pb, foam]), '| charts %d, %.2f texels per unit' % (allm.charts, allm.texel_density))
    parts = [nifkit.Part('boat', pa, NAME + '.dds', kind='opaque'),
             nifkit.Part('coral', pb, NAME + '.dds', kind='opaque', emissive=(0.5, 0.5, 0.5)),
             nifkit.Part('surf', foam, NAME + '_surf.dds', kind='blend', emissive=(0.25, 0.25, 0.25))]
    return landmark.finish(NAME, parts, {NAME + '.dds': (img, 'dxt1'), NAME + '_surf.dds': (surf, 'dxt5')},
                           terrain=E.SEA_TERRAINS[:3], refs=())


def _split(m, keep):
    f = m.f[keep]
    used = np.unique(f)
    remap = -np.ones(len(m.v), np.int64)
    remap[used] = np.arange(len(used))
    return mk.Mesh(m.v[used], remap[f], m.uv[used], m.n[used], None)


if __name__ == '__main__':
    build()
