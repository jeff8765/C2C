# -*- coding: utf-8 -*-
"""Arrokoth, seen by New Horizons in 2019: two smooth deep red lobes that touch at a bright narrow neck, a snowman lying down.
The big lobe (Wenu) is a thick pancake of a dozen low mounds with paler creases, the small one (Weeyo) carries the large
round dent Sky. The broad faces are turned towards the camera; a soft shadow lies on the ground of the Kuiper belt terrain."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import extras as ex       # noqa: E402
import k_water as kw      # noqa: E402

NAME = 'hz_nw_arrokoth'
TERRAINS = ['transneptunian_space', 'kuiper_belt_object']
AT = np.array([0.0, 0.0, 49.0])
TURN = kw.rot(31, 0, 20)
BIG, SMALL = (32.5, 30.0, 18.0), (21.5, 20.5, 17.5)
XB, XS = -20.5, 28.0                                                        # middles of the lobes along the long axis


def seen(x, u):
    """Direction, in the bodies' own frame, of what the camera sees x to the right and u up."""
    return TURN.T @ (ex.VIEW + x * kw.SCREEN_X + u * kw.SCREEN_U)


def lobe(axes, x, w, h, seed, mounds=(), crater=None):
    B = kw.Body(axes, w, h, 2.25)
    p0 = B.local()
    B.r = B.r * (1 + 0.030 * B.noise(1.3, 3, seed))
    B.crease = np.zeros((h, w))
    if len(mounds):
        best, second = np.zeros((h, w)), np.zeros((h, w))
        for a, b, rad, hi in mounds:
            d = seen(a, b)
            c = p0.reshape(-1, 3)[np.argmax(B.D.reshape(-1, 3) @ (d / np.linalg.norm(d)))]
            q = np.linalg.norm(p0 - c, axis=-1) / rad * (1 + 0.12 * fbm3(p0, 1 / 9.0, 3, seed + 3))
            e = hi * np.clip(1 - q * q, 0, 1) ** 0.75
            second = np.maximum(second, np.minimum(best, e))
            best = np.maximum(best, e)
        B.crease = np.exp(-((best - second) / 0.75) ** 2) * sstep(0.15, 0.8, best + second)
        B.r = B.r + best
    if crater is not None:
        a, b, rad, dep = crater
        q = B.dent(seen(a, b), rad, dep, 0.9, seed + 5, 0.30)
        B.sky = q
    B.place(AT + TURN @ np.array([x, 0, 0]), TURN)
    return B


def paint(B, seed, small):
    P = B.p
    big, mid, fine = fbm3(P, 1 / 17.0, 4, seed + 20), fbm3(P, 1 / 6.0, 4, seed + 21), fbm3(P, 1 / 1.8, 3, seed + 22)
    col = ramp(np.clip(0.5 + 0.75 * big + 0.55 * mid + 0.25 * fine, 0, 1), [(0.0, '#4a2216'), (0.35, '#63301f'), (0.65, '#7a402b'), (1.0, '#96593f')])
    if small:
        col = col * np.array([0.97, 0.92, 0.90])
        rim = np.exp(-((B.sky - 1.03) / 0.13) ** 2) * sstep(-0.25, 0.25, mid)
        col = lerp(col, '#a86c4e', 0.45 * rim)
        col = lerp(col, '#4a2015', 0.35 * sstep(0.95, 0.4, B.sky))
        spots = np.exp(-((B.sky - 0.35) / 0.16) ** 2) * sstep(0.10, 0.3, mid)
        col = lerp(col, '#c08a68', 0.55 * spots)
    col = lerp(col, '#a96f50', 0.42 * B.crease * sstep(-0.15, 0.30, mid))
    col = lerp(col, '#e9c6ab', 0.92 * sstep(0.30, 0.92, B.near + 0.16 * mid))  # the bright collar
    return col


def light(B, col):
    ao = np.clip(B.ao, 0, 1)
    lit = (0.15 * ao)[..., None] * np.array([0.80, 0.95, 1.25]) + (1.06 * B.lit * (0.45 + 0.55 * ao))[..., None] * np.array([1.05, 1.0, 0.92])
    return np.clip(col * lit, 0, 1)


MOUNDS = [(-0.08, 0.06, 9.5, 2.0), (-0.72, 0.10, 12.0, 2.7), (-0.40, -0.66, 10.5, 2.3), (0.42, -0.50, 11.5, 2.5), (0.62, 0.30, 8.5, 1.7), (0.16, 0.72, 11.5, 2.6),
          (-0.52, 0.88, 9.5, 2.0), (-1.60, -0.50, 12.0, 2.6), (-1.50, 0.75, 11.0, 2.3), (0.05, -1.45, 11.0, 2.4), (1.4, -0.9, 9.0, 1.8), (0.5, 1.9, 10.0, 2.0)]


def ground_shadow(n=256):
    box = (-92.0, 60.0, -50.0, 76.0)
    X, Y = kw.box_grid(n, box)
    s = np.zeros((n, n))
    for x, ax in ((XB, BIG), (XS, SMALL)):
        c = AT + TURN @ np.array([x, 0, 0])
        k = c[2] * 0.62                                                      # pulled in a little: the shadow stays on its own plot
        cx, cy = c[0] - SUN[0] / SUN[2] * k, c[1] - SUN[1] / SUN[2] * k
        q = np.hypot((X - cx) / (ax[0] * 1.02), (Y - cy) / (ax[1] * 0.92))
        s = np.maximum(s, sstep(1.28, 0.62, q))
    return kw.rgba(np.zeros((n, n, 3)), 0.44 * s), box                        # pure black: nothing of it shows on open space


def build(n=768):
    m = 512 if n >= 700 else 384
    a = lobe(BIG, XB, m, m // 2, 3, MOUNDS)
    b = lobe(SMALL, XS, m, m // 2, 4, crater=(0.32, 0.12, 10.5, 5.2))
    a.dent(seen(-0.95, -0.35), 3.8, 0.9, 0.08, 31)
    a.dent(seen(0.25, 0.28), 3.0, 0.6, 0.05, 32)
    kw.join(a, b, 11.0)
    for B, q in ((a, 1.0), (b, 0.8)):
        pits = np.clip(0.42 - cells3(B.p, 1 / 5.5, 7), 0, 1) / 0.42
        B.r = B.r + 0.34 * q * fbm3(B.p, 1 / 5.0, 5, 9) - 0.42 * pits ** 1.4
        B.place(B.C, TURN)
    kw.light_bodies([a, b], reach=15.0, soft=0.14, sun=kw.low_phase(0.42))
    img = np.concatenate([light(a, paint(a, 3, False)), light(b, paint(b, 4, True))], 0)
    tex = resize(img, 512)
    sh, box = ground_shadow()
    e = 0.5 / 512
    parts = [nifkit.Part('big', a.mesh(56, 28, (0, e, 1, 0.5 - e)), NAME + '.dds', emissive=(0.06, 0.06, 0.06)),
             nifkit.Part('small', b.mesh(46, 23, (0, 0.5 + e, 1, 1 - e)), NAME + '.dds', emissive=(0.06, 0.06, 0.06)),
             kw.decal('shadow', NAME + '_shadow.dds', sh, box, 8, 8, 2.5, 'blend')]
    return parts, {NAME + '.dds': (tex, 'dxt1'), NAME + '_shadow.dds': (sh, 'dxt5')}


def cells3(P, scale, seed):
    """Distance to the nearest of many scattered points in space (small round pits)."""
    from scipy.spatial import cKDTree
    q = P * scale
    lo, hi = q.min((0, 1)) - 1, q.max((0, 1)) + 1
    g = np.stack(np.meshgrid(*[np.arange(math.floor(a), math.ceil(b)) for a, b in zip(lo, hi)], indexing='ij'), -1).reshape(-1, 3)
    pts = g + np.random.default_rng(seed).random(g.shape)
    return cKDTree(pts).query(q.reshape(-1, 3))[0].reshape(P.shape[:2])


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
