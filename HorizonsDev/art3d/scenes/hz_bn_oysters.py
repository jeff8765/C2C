# -*- coding: utf-8 -*-
"""Oysters (map resource, sea; round 7 batch TR): a low reef of rough grey oyster shells breaking the water surface,
weathered marker stakes round it, a ring of pale foam at the waterline.

Origin = the water surface (sea plot). The game draws its own half-transparent water over everything under z = 0.
* Part 'reef' (opaque, one 256 texture DXT1): an oval mound of shell rubble, 56 x 42 above the water, its flanks
  sloping on under the water to about -24 (the sea floor) along a ragged outline (about 104 x 78 there, seen at half
  strength); clusters of big upright oyster shells (exaggerated: 9-15 units long, so each is 6-10 px at game zoom)
  standing on it like a real intertidal reef, a few opened shells showing their white nacre; four weathered marker
  stakes (oyster-farm boundary posts) rising from -22 to +11..+16.
* Part 'foam' (blended, 256 DXT5, z 1.2-1.6): the surf ring along the reef's waterline + small rings round the stakes.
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
import _r7_mod_e_common as E  # noqa: E402

NAME = 'hz_bn_oysters'
RX, RY, ROT = 42.0, 32.0, 12.0          # reef half-axes at s = 1 (z -8) and its turn (degrees)
T_MOUND, T_SHELL, T_NACRE, T_STAKE = 1, 2, 3, 4
STAKES = [(-44, 10, 16.5, 2.3), (-6, 37, 14.0, 2.2), (41, 21, 17.0, 2.4), (39, -23, 12.5, 2.2)]   # x, y, top, r

rng = np.random.default_rng(7)
PH = rng.uniform(0, 2 * np.pi, 3)


def wob(a):
    return 1 + 0.13 * (0.5 * np.sin(2 * a + PH[0]) + 0.3 * np.sin(3 * a + PH[1]) + 0.2 * np.sin(5 * a + PH[2]))


def to_world(u, v):
    """Unit reef coordinates -> model xy (oval, wobbly outline, turned)."""
    a = np.arctan2(v, u)
    w = wob(a)
    x, y = u * RX * w, v * RY * w
    c, s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
    return x * c - y * s, x * s + y * c


def s_of(x, y):
    """Inverse: reef radius s (1 = the -8 contour) of a model point."""
    c, s = math.cos(math.radians(-ROT)), math.sin(math.radians(-ROT))
    xr, yr = x * c - y * s, x * s + y * c
    u, v = xr / RX, yr / RY
    return np.hypot(u, v) / wob(np.arctan2(v, u))


CLUSTERS = []


def profile(s):
    return 4.4 - 9.6 * np.clip(s, 0, None) ** 3 - 5.0 * np.clip(s - 0.95, 0, None) ** 2 * 10


def height(x, y):
    s = s_of(x, y)
    z = profile(s)
    top = tk.smoothstep(0.85, 0.45, s)
    z = z + 1.6 * (tk.fbm(tk.p3(np.asarray(x) / 7.0, np.asarray(y) / 7.0), 1.0, 3, 5).reshape(np.shape(x)) - 0.5) * 2 * top
    for cx, cy, h in CLUSTERS:
        z = z + h * np.exp(-((np.asarray(x) - cx) ** 2 + (np.asarray(y) - cy) ** 2) / (2 * 6.0 ** 2)) * top
    return z


def mound():
    radii = np.array([0.1, 0.22, 0.34, 0.46, 0.57, 0.66, 0.74, 0.82, 0.91, 1.02, 1.15, 1.32])
    nseg = 22
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    R, A = np.meshgrid(radii, a, indexing='ij')
    U, V = R * np.cos(A), R * np.sin(A)
    X, Y = to_world(U, V)
    v = [np.array([[0.0, 0.0, 0.0]]), np.stack([X.ravel(), Y.ravel(), np.zeros(X.size)], 1)]
    f = []
    j = np.arange(nseg)
    jn = (j + 1) % nseg
    f.append(np.stack([np.zeros(nseg, np.int64), 1 + j, 1 + jn], 1))
    for k in range(len(radii) - 1):
        b0, b1 = 1 + k * nseg, 1 + (k + 1) * nseg
        f += [np.stack([b0 + j, b1 + j, b1 + jn], 1), np.stack([b0 + j, b1 + jn, b0 + jn], 1)]
    v = np.vstack(v)
    v[:, 2] = height(v[:, 0], v[:, 1])
    m = mk.Mesh(v, np.vstack(f))
    if np.mean(m.face_normals()[:, 2]) < 0:
        m.f = m.f[:, ::-1].copy()
    return E.tag(m.smooth_normals(), T_MOUND)


def shell_base(seed, open_=False):
    """One oyster valve: a flattened, irregular, slightly cupped oval (long axis x), 1 unit long half-axis."""
    m = mk.ellipsoid(1.0, 0.62, 0.2 if not open_ else 0.12, seg=7, rings=3)
    r = np.random.default_rng(seed)
    a = np.arctan2(m.v[:, 1], m.v[:, 0])
    m.v[:, 0] *= 1 + 0.12 * np.sin(3 * a + r.uniform(0, 6))
    m.v[:, 1] *= 1 + 0.1 * np.sin(2 * a + r.uniform(0, 6))
    m.v[:, 2] += 0.18 * (m.v[:, 0] ** 2 + m.v[:, 1] ** 2) * (1 if open_ else 0.5)   # cupped
    m.v[:, 0] += 0.25 * m.v[:, 1] ** 2                                              # beak bends a little
    return m.smooth_normals()


def shells():
    global CLUSTERS
    r = np.random.default_rng(11)
    centres = [(-14, 6), (6, 12), (20, -2), (-4, -8), (-26, -6), (10, -15), (24, 12), (-12, 18), (-22, -16)]
    CLUSTERS = [(to_world(cx / RX * 0.95, cy / RY * 0.95)[0], to_world(cx / RX * 0.95, cy / RY * 0.95)[1], 2.6)
                for cx, cy in centres]
    out = []
    for ci, (cx, cy, _) in enumerate(CLUSTERS):
        n = int(r.integers(4, 6))
        base_ang = r.uniform(0, 360)
        for k in range(n):
            L = r.uniform(5.0, 7.5)                       # half-length: shells 10-15 units long (exaggerated)
            m = shell_base(100 * ci + k).scale(L, L, L)
            m.rotate_x(r.uniform(55, 80))                 # standing on edge, beak down, like a living reef cluster
            m.rotate_y(r.uniform(-25, 25))
            ang = base_ang + 360.0 * k / n + r.uniform(-20, 20)
            m.rotate_z(ang)
            dx, dy = 3.0 * math.cos(math.radians(ang + 90)), 3.0 * math.sin(math.radians(ang + 90))
            x, y = cx + dx + r.uniform(-1, 1), cy + dy + r.uniform(-1, 1)
            z = float(height(np.array([x]), np.array([y]))[0]) + L * 0.25
            m.translate(x, y, z)
            out.append(E.tag(m, T_SHELL, r.uniform(0, 1), 0.0))
    # opened valves lying flat, nacre up (white spots that catch the eye)
    for k, (x, y) in enumerate([(-6, 2), (15, 5), (-20, -14), (2, -20), (28, -12)]):
        L = r.uniform(5.0, 6.5)
        m = shell_base(900 + k, open_=True).scale(L, L, L)
        m.rotate_x(r.uniform(-12, 12))
        m.rotate_z(r.uniform(0, 360))
        z = float(height(np.array([x]), np.array([y]))[0]) + 0.6
        m.translate(x, y, z)
        out.append(E.tag(m, T_NACRE, r.uniform(0, 1), 0.0))
    return out


def stakes():
    out = []
    r = np.random.default_rng(5)
    for i, (x, y, top, rad) in enumerate(STAKES):
        lean = r.uniform(0, 2 * np.pi)
        tip = np.array([x + 2.0 * math.cos(lean), y + 2.0 * math.sin(lean), top])
        bot = np.array([x - 1.5 * math.cos(lean), y - 1.5 * math.sin(lean), -22.0])
        pts = [bot, (bot + tip) / 2 + [r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4), 0], tip]
        m = E.sweep(pts, [[0, 0, 1]] * 3, [rad * 1.05, rad, rad * 0.8], [rad * 1.05, rad, rad * 0.8], seg=6,
                    cap0=False, cap1=True)
        out.append(E.tag(m, T_STAKE, r.uniform(0, 1), 0.0))
    return out


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    t = E.tid(C)
    K = len(P)
    z = P[:, 2]
    n1 = tk.fbm(P, 1 / 2.5, 3, 1)
    n2 = tk.fbm(P, 1 / 9.0, 3, 2)
    rid = tk.ridged(P, 1 / 3.5, 3, 4)
    # mound: shell rubble, grey and chalky white with dark crevices; green-brown weed at the waterline; under water
    # a pale-ish brown so the submerged reef still reads faintly through the water
    rub = tk.mix(np.tile(tk.C('#a9a69c'), (K, 1)), tk.C('#e3e0d6'), tk.smoothstep(0.45, 0.75, n1))
    rub = tk.mix(rub, tk.C('#56534c'), tk.smoothstep(0.55, 0.85, rid) * 0.75)
    rub = tk.mix(rub, tk.C('#8f8576'), tk.smoothstep(0.5, 0.8, n2) * 0.4)
    wet = tk.smoothstep(2.2, -0.2, z + 1.2 * (n2 - 0.5))
    rub = tk.mix(rub, tk.mix(np.tile(tk.C('#5d6440'), (K, 1)), tk.C('#3f3b30'), n1), wet * 0.8)
    under = tk.smoothstep(-1.0, -4.0, z)
    rub = tk.mix(rub, tk.mix(np.tile(tk.C('#857c5e'), (K, 1)), tk.C('#a59d80'), n2), under)
    rub = tk.mix(rub, tk.C('#2c4a5a'), tk.smoothstep(-6, -20, z) * 0.85)          # melt into the sea floor
    # shell exterior: layered frills (growth lines across the valve), grey with violet-brown streaks, pale lip
    q = P[:, 0] * 0.9 + P[:, 1] * 0.4
    frills = 0.5 + 0.5 * np.sin(np.hypot(P[:, 0], P[:, 1]) * 2.2 + C[:, 1] * 9 + 3 * n1)
    sh = tk.mix(np.tile(tk.C('#9d978e'), (K, 1)), tk.C('#d9d4c8'), frills * 0.7)
    sh = tk.mix(sh, tk.C('#6e5a62'), tk.smoothstep(0.62, 0.8, tk.fbm(P * [1, 1, 3], 1 / 3.0, 2, 8)) * 0.55)
    sh = tk.mix(sh, tk.C('#ebe8de'), tk.smoothstep(0.7, 0.95, N[:, 2]) * 0.25)
    sh = tk.mix(sh, tk.C('#4c5236'), tk.smoothstep(1.2, -0.5, z) * 0.6)
    # nacre: white, faintly pearly, with the dark purple muscle scar
    nac = tk.mix(np.tile(tk.C('#f3f1ea'), (K, 1)), tk.C('#e2e4ee'), n1 * 0.8)
    nac = tk.mix(nac, tk.C('#b8b2a6'), tk.smoothstep(0.35, 0.05, N[:, 2]))       # the rough outer side
    # stakes: silver-grey weathered wood, dark and weedy where wet, barnacle specks at the waterline
    grain = 0.5 + 0.5 * np.sin(P[:, 2] * 0.15 + 12 * tk.fbm(P * [3, 3, 0.3], 1 / 2.0, 2, 13))
    wd = tk.mix(np.tile(tk.C('#6a5440'), (K, 1)), tk.C('#9c8a70'), grain * 0.6)
    wd = tk.mix(wd, tk.C('#33302a'), tk.smoothstep(1.5, -0.5, z) * 0.85)
    barn = (tk.smoothstep(0.62, 0.7, n1) * tk.smoothstep(-1.5, 0.5, z) * tk.smoothstep(4.0, 1.5, z))
    wd = tk.mix(wd, tk.C('#e4e0d4'), barn)
    col = rub
    col = np.where((t == T_SHELL)[:, None], sh, col)
    col = np.where((t == T_NACRE)[:, None], nac, col)
    col = np.where((t == T_STAKE)[:, None], wd, col)
    ao = PROBE.ao(P, N, radius=10, dirs=8, steps=6, strength=0.6)
    return np.clip(col * (0.6 + 0.4 * ao)[:, None], 0, 1)


def foam_mesh(rects):
    # waterline of the reef: where profile(s) = 0, plus the cluster bumps -> measure per angle
    nseg = 32
    a = np.linspace(0, 2 * np.pi, nseg, endpoint=False)
    wl = []
    for ang in a:
        ss = np.linspace(0.3, 1.2, 200)
        X, Y = to_world(ss * math.cos(ang), ss * math.sin(ang))
        zz = height(X, Y)
        k = int(np.argmax(zz < 0.0)) if (zz < 0).any() else len(ss) - 1
        wl.append(np.hypot(X[k], Y[k]))
    wl = np.array(wl)
    k_in, k_out = 0.78, 1.38
    ring = mk.ring(k_in, k_out, seg=nseg, z=1.3)                 # uv spans -k_out..k_out
    ang_v = np.arctan2(ring.v[:, 1], ring.v[:, 0]) % (2 * np.pi)
    idx = np.round(ang_v / (2 * np.pi) * nseg).astype(int) % nseg
    ring.v[:, 0] *= wl[idx]
    ring.v[:, 1] *= wl[idx]
    ring.n = np.tile([0.0, 0.0, 1.0], (ring.nvert, 1))
    E.to_rect(ring, rects[0])
    parts = [ring]
    for i, (x, y, top, rad) in enumerate(STAKES):
        d = E.decal(rad * 0.6, rad * 4.2, 1.6, seg=10, x=x, y=y, rot=40 * i)
        parts.append(E.to_rect(d, rects[1]))
    return mk.merge(parts)


def build():
    global PROBE
    sh = shells()                                   # sets CLUSTERS (the mound bumps under them)
    parts = [mound()] + sh + stakes()
    m = mk.merge(parts)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    PROBE = tk.HeightProbe(m, res=256, ground=-24.0)
    img = tk.bake(m, 256, shader, ss=2)
    m.c = None
    surf, rects = E.atlas([E.surf_texture(128, seed=1, inner=1 / 1.38, density=1.25),
                           E.ripple_texture(128, rings=(0.45, 0.7, 0.92), width=0.06, core=0.3)], 2)
    foam = foam_mesh(rects)
    print(mk.budget([m, foam]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    P = [nifkit.Part('reef', m, NAME + '.dds', kind='opaque'),
         nifkit.Part('foam', foam, NAME + '_foam.dds', kind='blend', emissive=(0.25, 0.25, 0.25))]
    return landmark.finish(NAME, P, {NAME + '.dds': (img, 'dxt1'), NAME + '_foam.dds': (surf, 'dxt5')},
                           terrain=E.SEA_TERRAINS, refs=())


if __name__ == '__main__':
    build()
