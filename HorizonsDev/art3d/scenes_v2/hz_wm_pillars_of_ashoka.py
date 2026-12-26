# -*- coding: utf-8 -*-
"""Pillars of Ashoka (city wonder, lot 36 x 36): the Sarnath pillar - polished sandstone shaft, lotus bell, wheel abacus, four
lions back to back under the great wheel of the law - and a Vaishali pillar with one sitting lion; stone railings, monks in
saffron. The lions stand on the diagonals: the city shows every lot across a corner, so one lion always looks at the player
and two stand in profile, as on the emblem of India."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import math               # noqa: E402
import numpy as np        # noqa: E402
import meshkit as mk      # noqa: E402
import nifkit             # noqa: E402
import sculpt as sc       # noqa: E402
import statue as st       # noqa: E402
from patch import Paint   # noqa: E402

NAME = 'hz_wm_pillars_of_ashoka'
SAND, LIGHT, MANE, GOLD = '#ecca92', '#ffe9bd', '#cb9656', '#f0b83c'


def p_shaft(P):
    """Polished sandstone (v 0 = top): faint clouds, the edict in lines of small dark signs low down."""
    h, w = 256, 96
    img = P._base('#efd8ac', h, w, 0.07, 3, 9)
    rng = np.random.default_rng(4)
    for r in range(9):
        y = 158 + r * 7
        for x in range(3, w - 4, 5):
            if rng.random() < 0.88:
                k = rng.integers(3)
                img[y:y + 4, x + (k == 1)] *= 0.42
                img[y + (0 if k == 0 else 3 if k == 1 else 2), x:x + 3] *= 0.42
    return img


def p_abacus(P):
    """Frieze: wheels with spokes between a bull, a horse, a lion and an elephant (dark in the light stone)."""
    h, w = 64, 512
    img = P._base('#f6e2b8', h, w, 0.05, 20, 4)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    dark = np.zeros((h, w))
    for k in range(4):
        cx = 64 + 128 * k
        r, a = np.hypot(x - cx, y - 32), np.arctan2(y - 32, x - cx)
        wheel = np.maximum(np.maximum(sc.sstep(4.2, 2.6, np.abs(r - 20)), sc.sstep(7.0, 5.0, r)), (r < 20) * sc.sstep(0.36, 0.20, np.abs(np.mod(a * 4 / np.pi, 1) - 0.5)))
        dark = np.maximum(dark, wheel)
        bx = np.mod(128 * k + x - x, w)                                       # an animal walks between two wheels
        c = 128 * k
        u = np.mod(x - c + 64, w) - 64
        body = (np.hypot(u / 17.0, (y - 30) / 9.0) < 1) | (np.hypot((u - 19) / 7.5, (y - 23) / 7.5) < 1)
        legs = (np.abs(np.abs(u) - 11) < 2.6) & (y > 30) & (y < 49)
        dark = np.maximum(dark, (body | legs) * 0.85)
    band = (y < 7) | (y > 57)
    img = img * (1 - 0.62 * dark)[..., None]
    img[band] = sc.C('#fff0cc') * 0.98
    return img


def lion(S, c, facing, k=1.0, sitting=False):
    """Forepart of a lion that looks along `facing` (degrees, 0 = -y); sitting = the whole animal on its haunches. Made for the
    game's view from above: the mane is a scalloped collar that leans back, the face lies light in the middle of it."""
    a = math.radians(facing)
    fw, sd, up = np.array([math.sin(a), -math.cos(a), 0]), np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.0])
    c = np.asarray(c, float)
    q = lambda f, s, z: c + k * (f * fw + s * sd + z * up)
    if sitting:
        S.limb(q(-1.9, 0, 1.4), q(0.9, 0, 3.6), 1.60 * k, 1.40 * k, SAND)
        for s in (-1, 1):
            S.ball(q(-1.5, s * 1.25, 1.2), (1.0 * k, 1.5 * k, 1.2 * k), SAND, turn=facing)
            S.limb(q(-1.4, s * 1.5, 0.35), q(0.3, s * 1.5, 0.35), 0.45 * k, 0.42 * k, SAND)
        S.path([q(-3.0, 0.2, 0.8), q(-3.1, 1.2, 0.5), q(-2.1, 2.1, 0.5)], [0.34 * k, 0.32 * k, 0.45 * k], MANE)
    else:
        S.limb(q(0.2, 0, 1.2), q(1.5, 0, 3.4), 1.35 * k, 1.30 * k, SAND)
    m = q(2.15 if not sitting else 1.75, 0, 5.30)                                     # the collar: centre, its two axes
    n = 0.82 * fw + 0.57 * up
    v = -0.57 * fw + 0.82 * up
    S.limb(m - 0.45 * k * n, m + 0.0 * k * n, 1.35 * k, 1.55 * k, MANE)
    for i in range(14):
        t = 2 * math.pi * (i + 0.5) / 14
        e = math.sin(t) * sd + math.cos(t) * v
        r = 1.86 + (0.40 if abs(t - math.pi) < 0.7 else 0.0)                             # longer on the chest
        S.limb(m + k * (0.90 * e + 0.30 * n), m + k * (r * e - 0.15 * n), 0.42 * k, 0.34 * k, MANE)
    f = lambda y, z, d: m + k * (y * sd + z * v + d * n)                              # the face lies in the collar's plane
    S.limb(f(0, 0.42, 0.45), f(0, -0.05, 0.75), 0.95 * k, 0.95 * k, LIGHT)
    S.limb(f(-0.26, -0.35, 1.35), f(0.26, -0.35, 1.35), 0.58 * k, 0.58 * k, LIGHT)
    S.limb(f(0, 0.55, 1.15), f(0, -0.10, 1.78), 0.34 * k, 0.40 * k, LIGHT)
    S.limb(f(0, -1.08, 0.95), f(0, -1.15, 1.35), 0.46 * k, 0.40 * k, LIGHT)
    S.limb(f(-0.30, -0.82, 1.62), f(0.30, -0.82, 1.62), 0.17 * k, 0.17 * k, '#4a2218')
    S.limb(f(-0.14, -0.10, 2.10), f(0.14, -0.10, 2.10), 0.19 * k, 0.19 * k, '#5a3a26')
    for s in (-1, 1):
        S.ball(f(s * 0.58, 0.36, 1.38), 0.27 * k, '#3f2616')
        S.ball(f(s * 1.02, 1.22, 0.42), 0.38 * k, SAND)
        S.path([q(1.7, s * 0.85, 3.4), q(2.35, s * 0.90, 1.9), q(2.40, s * 0.90, 0.5)], [0.72 * k, 0.52 * k, 0.46 * k], SAND)
        S.ball(q(2.80, s * 0.92, 0.42), (0.62 * k, 0.88 * k, 0.44 * k), LIGHT, turn=facing)


def bell(W, x, y, z, r, k, seg=24):
    """The turned-down lotus: lip, belly with petals (texture), neck."""
    W.drum(x, y, [(r * 1.02, z), (r * 1.62, z + 0.10 * k), (r * 1.80, z + 0.55 * k), (r * 1.72, z + 1.4 * k), (r * 1.42, z + 2.7 * k), (r * 1.12, z + 3.6 * k),
                  (r * 1.06, z + 3.9 * k)], 'bell', seg=seg, turn=1.0, ao=[0.45, 0.72, 1, 1, 1, 0.92, 0.70])
    W.drum(x, y, [(r * 1.30, z + 3.9 * k), (r * 1.36, z + 4.15 * k), (r * 1.30, z + 4.4 * k)], 'plain', seg=seg, ao=[0.7, 1, 0.8])


def railing(W, x, y, half, z, h=2.3, n=4):
    """Stone railing round a square, a gap in the middle of every side (the four entrances of a vedika)."""
    for s in range(4):
        G = W.frame(x, y, 90 * s)
        for e in (-1, 1):
            u0, u1 = e * half, e * half * 0.30
            for k in range(n):
                u = u0 + (u1 - u0) * k / (n - 1.0)
                if k == 0 and e == 1:
                    continue                                              # the corner post belongs to the next side
                X, Y, _ = G(u, -half, 0)
                W.box(X, Y, 90 * s, 0.62, 0.62, z, z + h, 'plain', 'plain', foot=0.7)
            X, Y, _ = G((u0 + u1) / 2, -half, 0)
            for zz in (0.62, 1.35):
                W.box(X, Y, 90 * s, abs(u1 - u0), 0.26, z + zz, z + zz + 0.36, 'plain', 'plain', foot=0.8)
            W.box(X, Y, 90 * s, abs(u1 - u0) + 0.7, 0.80, z + h, z + h + 0.38, 'plain', 'plain', foot=0.85)


def wheel(cx, cy, cz, R, col, spokes=12):
    """The wheel of the law, upright, its face toward +-y."""
    ms = []
    t = mk.torus(R, R * 0.13, 24, 6)
    ms.append(t)
    h = mk.torus(R * 0.16, R * 0.12, 10, 6)
    ms.append(h)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        b = mk.box(R * 0.95, R * 0.075, R * 0.09, z0=-R * 0.045)
        b.translate(R * 0.52, 0, 0)
        c, s = math.cos(a), math.sin(a)
        b.v = b.v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.0]])
        ms.append(b)
    out = []
    for m in ms:
        v = m.v
        m.v = np.stack([cx + v[:, 0], cy + v[:, 2], cz + v[:, 1]], 1)
        m.f = m.f[:, ::-1].copy()
        m.uv = np.stack([m.v[:, 0] * 0.1, m.v[:, 2] * 0.1], 1)
        m.n = nifkit.vertex_normals(m.v, m.f)
        out.append(st.tinted(m, col))
    return out


def build():
    P = Paint(5)
    W = st.City(NAME, 256)
    W.cell('shaft', p_shaft(P), 96, 144, wrap=True)
    ab = p_abacus(P)
    W.cell('stone', P.stone('#dcc08e', 96, 192, 3, 0.62, 0.10), 80, 72)
    W.cell('top', P.stone('#e8cf9e', 96, 96, 4, 0.72, 0.08), 78, 72)
    h, w = 64, 256
    y, x = np.mgrid[0:h, 0:w].astype(float)
    b = P._base('#f1dbb0', h, w, 0.05, 9, 4)
    u = np.abs(np.mod(x / w * 16, 1) - 0.5) * 2                                  # petals: light ribs, dark seams, pointed below
    b *= (1 - 0.50 * sc.sstep(0.72 + 0.18 * (1 - y / h), 1.0, u) + 0.07 * sc.sstep(0.3, 0.0, u))[..., None]
    b[y < 5] *= 0.8
    W.cell('bell', b, 128, 40, wrap=True)
    W.cell('plain', P._base('#efd9ae', 32, 32, 0.06, 4, 4), 30, 30)
    W.cell('abacus', ab, 256, 40, wrap=True)
    ms = []
    # ---- the pillar of Sarnath
    x0, y0 = -4.6, 4.2
    W.frustum(x0, y0, 0, (15.6, 15.6), (14.8, 14.8), 0.0, 0.9, 'stone', 'top', down=True)
    W.frustum(x0, y0, 0, (7.4, 7.4), (7.0, 7.0), 0.9, 2.0, 'stone', 'top')
    railing(W, x0, y0, 5.6, 0.9)
    W.drum(x0, y0, [(2.55, 2.0), (2.40, 2.5), (2.32, 3.0), (2.10, 12.0), (1.80, 22.0)], 'shaft', seg=20, ao=[0.55, 0.85, 1, 1, 0.92], v=[1, 0.98, 0.96, 0.52, 0.0])
    bell(W, x0, y0, 21.9, 2.05, 1.10)
    za = 26.7
    W.drum(x0, y0, [(3.60, za), (3.60, za + 2.4)], 'abacus', seg=24, ao=[0.92, 1], cap='top', smooth=False)
    S = st.Solid()
    for a in (45, 135, 225, 315):
        lion(S, (x0, y0, za + 2.4), a, 1.10)
    S.limb((x0, y0, za + 4.0), (x0, y0, za + 9.4), 1.45, 0.75, SAND)
    ms.append(S.mesh(0.40, blend=0.20, texel=0.10, reach=2.0, soft=0.09, floor=za + 2.45, ao=0.80))
    ms += wheel(x0, y0, za + 13.1, 3.7, GOLD)
    # ---- the pillar of Vaishali
    x1, y1 = 9.6, -8.2
    W.frustum(x1, y1, 0, (10.0, 10.0), (9.4, 9.4), 0.0, 0.8, 'stone', 'top', down=True)
    W.frustum(x1, y1, 0, (5.6, 5.6), (5.3, 5.3), 0.8, 1.7, 'stone', 'top')
    W.drum(x1, y1, [(1.95, 1.7), (1.82, 2.1), (1.76, 2.6), (1.60, 9.0), (1.42, 15.0)], 'shaft', seg=18, ao=[0.55, 0.85, 1, 1, 0.92], v=[1, 0.98, 0.96, 0.52, 0.0])
    bell(W, x1, y1, 14.9, 1.50, 0.82, seg=20)
    zb = 14.9 + 4.4 * 0.82
    W.box(x1, y1, 0, 5.0, 5.0, zb, zb + 1.1, 'plain', 'top', foot=0.85)
    S = st.Solid()
    lion(S, (x1, y1, zb + 1.1), 0, 0.92, sitting=True)
    ms.append(S.mesh(0.42, blend=0.20, texel=0.10, reach=2.0, soft=0.09, floor=zb + 1.15, ao=0.80))
    # ---- monks
    A = st.Solid()
    rng = np.random.default_rng(3)
    for px, py, f in ((x0 - 1.6, y0 - 6.7, 10), (x0 + 0.9, y0 - 6.8, -20), (x0 + 6.7, y0 + 1.0, 95), (x0 + 6.6, y0 - 1.6, 80), (x0 - 6.7, y0 + 0.4, 265), (x0 + 0.6, y0 + 6.7, 170),
                      (x1 - 3.4, y1 - 3.2, 150), (x1 + 3.4, y1 + 2.9, 330)):
        col = ('#f08a1c', '#e0701a', '#f5a42a')[int(rng.integers(3))]
        st.person(A, (px, py, 0.85), f, 3.7 * (0.94 + 0.12 * rng.random()), skin='#b0764a', kilt=col, shirt=col, hair='#8a5a3a', fat=1.35, stride=0.04)
    ms.append(A.mesh(0.46, blend=0.14, texel=0.10, reach=1.0, soft=0.07, floor=0.8, ao=0.65))
    parts, tex = [nifkit.Part('solid', mk.merge(ms), NAME + '.dds', kind='opaque', emissive=st.GLOW)], {NAME + '.dds': (st.stone_tile(128, 5, 0.09), 'dxt1')}
    W.finish(parts, tex)
    return parts, tex


if __name__ == '__main__':
    import cityview
    cityview.main(NAME, build, lot=36.0)
