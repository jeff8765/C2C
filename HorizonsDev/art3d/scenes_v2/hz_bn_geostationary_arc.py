# -*- coding: utf-8 -*-
"""Geostationary arc: satellites that stand still over the turning Earth, one behind the other on the same bright line, all with the
same face to the ground; below them the edge of the Earth with its thin blue air. The orderly sister of the Graveyard Orbit."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_geostationary_arc'
TERRAINS = ['orbit']
AT = (0.0, 0.0, 44.0)
R, TOP = 150.0, 17.0                                                                                 # bow of the arc on the screen, height of its middle
RE, EDGE = 112.0, -15.0                                                                              # the same for the edge of the Earth
SLOTS = [(-25.5, 0), (-12.7, 1), (0.0, 0), (12.7, 1), (25.5, 0)]                                     # degrees along the arc, kind of satellite


def on_arc(deg, up=0.0):
    a = np.radians(deg)
    return np.stack([(R + up) * np.sin(a), (R + up) * np.cos(a) - R + TOP, 14.0 * np.cos(a * 2.2) - 6.0], -1)


def attitude():
    """own axes: x = north (the wings), z = towards the ground"""
    x = np.array([0.36, 0.66, 0.66])
    x = x / np.linalg.norm(x)
    z = np.array([0.10, -0.74, 0.66])
    z = z - x * (x @ z)
    z = z / np.linalg.norm(z)
    return np.stack([x, np.cross(z, x), z], 1)


def comsat():
    c = Craft(on_arc(0.0), attitude(), 0.92, 31)
    blue, m = cells('#1c3076', 1.3), steel('#b1b3b8', 0.4)
    c.add('box', (2.5, 2.3, 3.6, 0.2), foil('#c98b32', 1.0))
    for s in (1, -1):
        c.add('box', (0.12, 2.0, 2.9, 0.05), white('#c9cbca'), at=(2.55 * s, 0, 0))                   # radiators
        c.rod((2.6 * s, 0, 0), (5.4 * s, 0, 0), 0.24, m)
        c.rod((5.4 * s, -1.9, 0), (5.4 * s, 1.9, 0), 0.20, m)
        for k in range(3):
            c.add('box', (2.55, 2.5, 0.13, 0.03), blue, at=((8.1 + 5.35 * k) * s, 0, 0))
        c.rod((0, 2.2 * s, 1.2), (0, 4.6 * s, 0.7), 0.20, m)                                         # reflectors east and west
        c.add('dish', (5.6, 1.25, 0.12), white('#c4c5c1', inner='#8f8d88'), at=(0, 5.9 * s, 0.3), rot=along((0.0, -0.36 * s, 1.0)), seg=16)
    c.add('drum', (1.7, 1.0, 1.3), steel('#8d8f95', 0.4), at=(0, 0, 4.7), seg=10)
    c.add('drum', (0.35, 0.8, 0.8), white(), at=(0.5, 0.4, 6.4), seg=8)
    return c


def weather():
    """watches clouds: one wing, a boom on the cold side, two eyes towards the ground"""
    c = Craft(on_arc(0.0), attitude(), 0.92, 33)
    blue, m = cells('#1c3076', 1.3), steel('#b1b3b8', 0.4)
    c.add('box', (2.7, 2.6, 3.0, 0.2), foil('#aeb1b8', 1.0, 0.45))
    c.add('box', (0.12, 2.2, 2.4, 0.05), white('#d2d3d0'), at=(2.75, 0, 0))
    c.rod((-2.7, 0, 0), (-5.6, 0, 0), 0.26, m)
    c.rod((-5.6, -2.0, 0), (-5.6, 2.0, 0), 0.20, m)
    for k in range(3):
        c.add('box', (2.55, 2.9, 0.13, 0.03), blue, at=(-8.3 - 5.35 * k, 0, 0))
    c.rod((2.8, 0, -1.0), (16.0, 0, -1.0), 0.27, m)
    c.add('drum', (1.5, 0.2, 1.7), white('#c9cbca'), at=(17.4, 0, -1.0), rot=along((1, 0, 0)), seg=10)
    c.add('box', (1.1, 1.0, 1.0, 0.1), foil('#c98b32', 0.8, quilt=0), at=(1.3, -1.2, 3.9))
    c.add('drum', (0.72, 0.72, 0.7), dark('#1a2030'), at=(1.3, -1.2, 4.6), cut=True)
    c.add('drum', (1.1, 1.1, 1.1, 0.1), steel('#d3d4d6', 0.3), at=(-1.1, 1.0, 4.0), seg=12)
    c.add('drum', (0.8, 0.8, 0.8), dark('#1a2030'), at=(-1.1, 1.0, 5.0), cut=True)
    c.rod((0.6, 2.6, 1.6), (0.6, 4.2, 2.6), 0.16, m)
    c.add('dish', (3.4, 0.8, 0.09), white('#c4c5c1', inner='#8f8d88'), at=(0.6, 4.6, 2.6), rot=along((0.2, 0.25, 1.0)), seg=12)
    return c


W, H = 160.0, 38.0                                                                                    # the card with the edge of the Earth
BOX = (0, 390, 512, 512)


def earth(f=3, seed=4):
    """the edge of the Earth: air in three blues, clouds over a dark sea, everything fades downwards and to the sides"""
    w, h = (BOX[2] - BOX[0]) * f, (BOX[3] - BOX[1]) * f
    X, Y = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * W, (0.5 - (np.arange(h) + 0.5) / h) * H + EDGE - H / 2 + 7.0)
    r = np.hypot(X, Y - EDGE + RE)
    d = RE - r                                                                                        # depth below the edge
    a = np.arctan2(X, Y - EDGE + RE)
    far = np.sqrt(np.clip(1 - (np.clip(r, 0, RE) / RE) ** 2, 0, 1))                                   # the ball turns away towards its edge
    P = np.stack([a * RE * 0.55, far * RE * 0.62], -1)
    q = P + 3.4 * np.stack([noise(P, 9.0, 3, 3), noise(P, 9.0, 3, 4)], -1) * 2
    cl = 0.75 * noise(q * [0.55, 1.0], 9.0, 6, 7) + 0.55 * noise(q * [0.35, 1.0], 3.6, 5, 8)
    cloud = sstep(0.02, 0.26, cl)
    sea = lerp(C('#06173c')[None, None] * np.ones((h, w, 1)), '#0f3f7c', np.clip(0.5 + 1.2 * noise(P, 16.0, 3, 9), 0, 1))
    land = sstep(0.03, 0.09, noise(P + 2.0 * np.stack([noise(P, 5.0, 4, 21), noise(P, 5.0, 4, 22)], -1), 34.0, 3, 12 + seed)) * 0.80
    sea = lerp(sea, lerp('#33502f', '#94804f', sstep(-0.1, 0.2, noise(P, 9.0, 4, 13))), land)
    lit = 0.46 + 0.54 * sstep(-70, 60, X)
    col = lerp(sea, '#e8f0fb', cloud * 0.92) * lit[..., None]
    col = lerp(col, '#4d9bf2', 0.80 * np.exp(-np.clip(d, 0, None) / 2.6))                               # haze of the air near the edge
    air = np.where(d < 0, np.exp(d / 1.5), 0.0)
    A = np.where(d >= 0, sstep(27.5, 5.0, d) * 0.97, np.clip(air * 0.95, 0, 1))
    col = np.where((d < 0)[..., None], lerp(C('#2563d8')[None, None] * np.ones((h, w, 1)), '#a9dcff', np.exp(d / 0.7)), col)
    col = lerp(col, '#e9f7ff', 0.85 * np.exp(-(d / 0.42) ** 2))
    low = sstep(H - 7.0, 12.0, EDGE - Y + 0.0022 * X * X)                                             # below lies the night
    col = np.where((d >= 0)[..., None], col * (0.18 + 0.82 * low)[..., None], col)
    A = A * sstep(W * 0.5, W * 0.30, np.abs(X)) * sstep(0.0, 0.45, low)
    return shrink(col, A, f, '#2563d8')


def line(w=512, h=24):
    """the arc: white core, blue glow, a small stroke at every place"""
    t, v = np.linspace(-1, 1, w), (np.arange(h) + 0.5) / h * 2 - 1
    core, halo = np.exp(-(v / 0.13) ** 2)[:, None], np.exp(-(np.abs(v) / 0.40) ** 1.5)[:, None]
    ph = np.abs((np.arange(w) / w * 60) % 1 - 0.5)
    tick = sstep(0.13, 0.05, ph)[None] * sstep(0.62, 0.50, np.abs(v))[:, None]
    a = np.maximum(0.95 * core, 0.66 * tick) + 0.40 * halo
    col = lerp(C('#58b2ff')[None, None] * np.ones((h, w, 1)), '#f2fbff', np.clip(np.maximum(core, 0.8 * tick), 0, 1))
    return np.dstack([col, np.clip(a, 0, 1) * (sstep(1.0, 0.72, np.abs(t))[None] * sstep(1.0, 0.85, np.abs(v))[:, None])])


def build(n=768):
    kinds = [(comsat(), (0, 0, 250)), (weather(), (256, 0, 250))]
    more = [(k, on_arc(d), -d, 1.0) for d, k in SLOTS]
    tex, ms = np.zeros((512, 512, 4)), []
    for c, box in kinds:
        tex[box[1]:box[1] + box[2], box[0]:box[0] + box[2]] = c.render(box[2])
    for k, centre, roll, size in more:
        ms.append(kinds[k][0].mesh(kinds[k][1], AT, centre, roll, size))
    body = nifkit.Part('craft', mk.merge(ms), NAME + '.dds', kind='cutout_nb', double_sided=True, emissive=(0.05, 0.05, 0.05))
    tex[BOX[1]:BOX[3], BOX[0]:BOX[2]] = earth()
    tex[360:384, :] = line()
    arc = ks.path_mesh(on_arc(np.linspace(-30.5, 30.5, 57)), 4.4, AT, (0.002, 361.0 / 512, 0.998, 383.0 / 512))
    g = np.linspace(-0.5, 0.5, 2)
    ground = sheet([[(x * W, EDGE + 7.0 - (0.5 - y) * H, -16.0) for y in g[::-1]] for x in g], BOX, AT)
    return [body, glow(NAME, [ground, arc])], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
