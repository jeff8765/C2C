# -*- coding: utf-8 -*-
"""Sturgeon (map resource, sea and lake; round 7 batch TR): a great grey sturgeon arching out of the water - snout
just entering the surface at one end, the shark-like (heterocercal) tail leaving it at the other - with its rows of
pale bony plates (scutes), ripple rings and foam where it breaks the surface.

Origin = the water surface. A static pose (the kit has no animation). Exaggerated thickness so that it reads at the
game's zoom (body 17 units deep, 16 wide).
* Part 'fish' (opaque, 256 DXT1): body swept along an arched spine (snout at +x, z +1; back up to +24; tail lobe
  tips at z +16 and -4), long flattened snout with four barbels, pectoral, pelvic, dorsal and anal fins as thin
  plates, the tail as one plate; 5 rows of scutes (dorsal, two lateral, two ventral) as small pyramids.
  Slate grey back, lighter flanks, white belly, ivory scutes.
* Part 'ripples' (blended, 256 DXT5, z 1.2-1.6): splash + ripple rings at both water entries and a broad faint ring.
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

NAME = 'hz_bn_sturgeon'
T_BODY, T_SCUTE, T_FIN, T_BARBEL = 1, 2, 3, 4
SPINE = [(41, 0, 1.0), (34, 0.5, 6.5), (22, 1.5, 12.0), (6, 2, 14.5), (-10, 1, 14.0), (-23, -1, 11.5), (-34, -2.5, 8.0)]
K = 30
TT = [0, 0.03, 0.1, 0.18, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0]
RY = [0.6, 1.6, 3.4, 5.8, 8.0, 8.4, 7.2, 5.0, 3.0, 2.0]        # dorsal-ventral half-depth
RX = [0.9, 2.5, 4.6, 6.8, 8.2, 8.2, 6.8, 4.6, 2.7, 1.8]        # half-width (snout flattened: wider than deep)


def spine():
    P = mk.spline(np.array(SPINE, np.float64), n=200)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.linspace(0, d[-1], K)
    # denser near the snout: remap
    s = d[-1] * (np.linspace(0, 1, K) ** 1.15)
    Q = np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1)
    t = s / d[-1]
    T = np.gradient(Q, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.array([0.0, 0.0, 1.0]) - T[:, 2:3] * T
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    Lv = np.cross(T, U)
    return Q, t, T, U, Lv


Q, TQ, TAN, UP, LAT = spine()
RYQ, RXQ = np.interp(TQ, TT, RY), np.interp(TQ, TT, RX)


def at(t):
    """Spine point, frame and radii at parameter t (0 = snout, 1 = tail root)."""
    i = [np.interp(t, TQ, Q[:, k]) for k in range(3)]
    T = np.array([np.interp(t, TQ, TAN[:, k]) for k in range(3)]); T /= np.linalg.norm(T)
    U = np.array([np.interp(t, TQ, UP[:, k]) for k in range(3)]); U = U - (U @ T) * T; U /= np.linalg.norm(U)
    return np.array(i), T, U, np.cross(T, U), float(np.interp(t, TT, RY)), float(np.interp(t, TT, RX))


def body():
    # pentagonal hint: the scute keels push the section out a little at the dorsal and lateral rows
    def ridge(th):
        return 1.0 + 0.06 * math.cos(th) ** 8 + 0.05 * math.cos(th - 1.75) ** 8 + 0.05 * math.cos(th + 1.75) ** 8
    m = E.sweep(Q, UP, RXQ, RYQ, seg=12, cap0=True, cap1=True, ridge=ridge)
    m.c[:, 0] = T_BODY / 20.0
    # the sweep's 'up' is the spine's U; its 'side' is T x U - fine for a symmetric body
    return m


def scute(t, th, size):
    p, T, U, Lv, ry, rx = at(t)
    nrm = math.cos(th) * U + math.sin(th) * Lv
    pos = p + math.cos(th) * ry * U + math.sin(th) * rx * Lv - nrm * 0.3
    c = mk.cone(size, size * 0.95, seg=4)
    c.scale(1.35, 0.8, 1.0)                          # longer along the body
    c = E.frame_to(c, pos, T, nrm)
    return E.tag(c.crease_normals(30.0), T_SCUTE)


def scutes():
    out = []
    for t in np.linspace(0.2, 0.72, 11):
        out.append(scute(t, 0.0, 2.0))
    for side in (1.75, -1.75):
        for t in np.linspace(0.2, 0.86, 13):
            out.append(scute(t, side, 1.5))
    for side in (2.5, -2.5):
        for t in np.linspace(0.3, 0.62, 5):
            out.append(scute(t, side, 1.0))
    return out


def plate(t, pts, th=0.0, thick=0.9, swing=0.0):
    """A fin plate: pts in (along the body towards the tail, out from the body) at spine parameter t, sticking out
    in direction th around the body (0 = dorsal), optionally swung back by `swing` degrees."""
    p, T, U, Lv, ry, rx = at(t)
    out_dir = math.cos(th) * U + math.sin(th) * Lv
    base = p + math.cos(th) * ry * 0.8 * U + math.sin(th) * rx * 0.8 * Lv
    m = E.fin(pts, thick)
    if swing:
        m.rotate_z(swing)
    return E.tag(E.frame_to(m, base, T, out_dir), T_FIN)


def fins():
    out = []
    out.append(plate(0.77, [(-1, 0), (4, 0), (3.5, 4.5), (1.5, 5.0)], 0.0))                # dorsal
    out.append(plate(0.80, [(-1, 0), (3.5, 0), (3.5, 3.8), (2, 4.2)], math.pi))            # anal
    for sd in (1, -1):
        out.append(plate(0.22, [(-1, 0), (3, 0), (7.5, 5.5), (5, 6.5)], sd * 2.2, 0.7))     # pectorals
        out.append(plate(0.62, [(-1, 0), (3, 0), (4.5, 3.5), (2.5, 4.0)], sd * 2.5, 0.7))   # pelvics
    # heterocercal tail at the end of the spine: long upper lobe, short lower lobe
    p, T, U, Lv, ry, rx = at(1.0)
    tail = E.fin([(-3, 2.2), (3, 4.0), (19, 14.0), (17.5, 10.0), (12, 5.5), (8, 0.5), (11, -9.0), (6, -7.0), (-3, -2.2)],
                 1.1)
    out.append(E.tag(E.frame_to(tail, p, T, U), T_FIN))
    return out


def barbels():
    out = []
    p, T, U, Lv, ry, rx = at(0.06)
    for k, side in enumerate((-1.1, -0.4, 0.4, 1.1)):
        a = p - U * ry * 0.9 + Lv * side
        b = a - U * 2.6 + T * 1.2 + Lv * side * 0.4
        out.append(E.tag(m3.limb(a, b, 0.32, 0.22, seg=4), T_BARBEL))
    return out


def shader(S):
    P, N, C = S['P'], S['N'], S['C']
    t = E.tid(C)
    K_ = len(P)
    tb, dors = C[:, 1], C[:, 2]                         # along the body; 1 = dorsal, 0 = belly
    n1 = tk.fbm(P, 1 / 2.0, 3, 1)
    n2 = tk.fbm(P, 1 / 6.0, 3, 2)
    back = tk.mix(np.tile(tk.C('#6a6e70'), (K_, 1)), tk.C('#7c7e7a'), n2)
    flank = tk.mix(np.tile(tk.C('#a4aaac'), (K_, 1)), tk.C('#b8bcbc'), n1 * 0.6)
    belly = np.tile(tk.C('#eeebe2'), (K_, 1))
    col = tk.mix(belly, flank, tk.smoothstep(0.18, 0.4, dors))
    col = tk.mix(col, back, tk.smoothstep(0.55, 0.85, dors))
    col = col * (0.92 + 0.12 * n1)[:, None]
    col = tk.mix(col, tk.C('#6e777e'), tk.smoothstep(0.08, 0.0, tb) * 0.5)               # snout tip
    eye = tk.smoothstep(0.03, 0.012, np.abs(tb - 0.115)) * tk.smoothstep(0.12, 0.04, np.abs(dors - 0.68))
    col = tk.mix(col, tk.C('#141618'), eye)
    gill = tk.smoothstep(0.012, 0.004, np.abs(tb - 0.2)) * tk.smoothstep(0.75, 0.6, dors) * tk.smoothstep(0.15, 0.3, dors)
    col = tk.mix(col, tk.C('#3a3f44'), gill * 0.8)
    sc = tk.mix(np.tile(tk.C('#ece4cc'), (K_, 1)), tk.C('#c8c0a8'), n1)
    fn = tk.mix(np.tile(tk.C('#78828a'), (K_, 1)), tk.C('#9aa2a8'), n2)
    bb = np.tile(tk.C('#d8d0bc'), (K_, 1))
    col = np.where((t == T_SCUTE)[:, None], sc, col)
    col = np.where((t == T_FIN)[:, None], fn, col)
    col = np.where((t == T_BARBEL)[:, None], bb, col)
    col = tk.mix(col, tk.C('#2a3a40'), tk.smoothstep(0.5, -1.5, P[:, 2]) * 0.35)        # wet, under the surface
    return np.clip(col, 0, 1)


def ripple_mesh(rects):
    head = Q[0]
    tailp = at(1.0)[0]
    parts = [E.to_rect(E.decal(0, 13.0, 1.3, seg=18, x=head[0] - 1, y=head[1], sx=1.15), rects[0]),
             E.to_rect(E.decal(0, 15.0, 1.4, seg=18, x=tailp[0] - 3, y=tailp[1], rot=30), rects[0]),
             E.to_rect(E.decal(0.55, 1.0, 1.2, seg=32, sx=52, sy=30, x=2, y=0), rects[1])]
    return mk.merge(parts)


def build():
    parts = [body()] + scutes() + fins() + barbels()
    m = mk.merge(parts)
    m = mk.box_unwrap(m, texels=256, pad_px=2)
    img = tk.bake(m, 256, shader, ss=2)
    m.c = None
    rip, rects = E.atlas([E.ripple_texture(128, rings=(0.38, 0.6, 0.82), width=0.05, core=0.3),
                          E.ripple_texture(128, rings=(0.62, 0.8, 0.95), width=0.035, core=0.0, seed=3)], 2)
    rp = ripple_mesh(rects)
    print(mk.budget([m, rp]), '| charts %d, %.2f texels per unit' % (m.charts, m.texel_density))
    P = [nifkit.Part('fish', m, NAME + '.dds', kind='opaque'),
         nifkit.Part('ripples', rp, NAME + '_ripples.dds', kind='blend', emissive=(0.25, 0.25, 0.25))]
    return landmark.finish(NAME, P, {NAME + '.dds': (img, 'dxt1'), NAME + '_ripples.dds': (rip, 'dxt5')},
                           terrain=['coast', 'coast_polar', 'lake_shore', 'lake'], refs=())


if __name__ == '__main__':
    build()
