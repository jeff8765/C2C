# -*- coding: utf-8 -*-
"""Heliopause: where the wind of the Sun ends. Its glowing front bows against the gas between the stars, behind it the froth of magnetic
bubbles that the Voyagers found there; Voyager 1 crosses the edge, its white dish still turned home."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_heliopause'
TERRAINS = ['transneptunian_space']
AT = (0.0, 0.0, 44.0)
W, H = 168.0, 88.0
BOX = (0, 244, 512, 512)
BOW, TOP = 104.0, 27.0                                                                               # bow of the front, height of its middle


def front(f=3):
    import k_craft_nb as nb
    w, h = (BOX[2] - BOX[0]) * f, (BOX[3] - BOX[1]) * f
    X, Y = np.meshgrid(((np.arange(w) + 0.5) / w - 0.5) * W, (0.5 - (np.arange(h) + 0.5) / h) * H)
    a, r = np.arctan2(X, Y - TOP + BOW), np.hypot(X, Y - TOP + BOW)
    P = np.stack([a * 95.0, np.zeros_like(a)], -1)
    d = BOW + 3.4 * noise(P, 34.0, 3, 2) + 1.2 * noise(P, 9.0, 3, 3) - r                              # depth behind the front
    side = sstep(W * 0.50, W * 0.27, np.abs(X))
    # curtains: threads of plasma that run inwards from the front
    q = np.stack([a * 95.0 + 2.2 * noise(np.stack([a * 95.0, d], -1), 15.0, 3, 4), d * 0.10], -1)
    curtain = np.clip(0.42 + 1.05 * noise(q, 4.6, 4, 5) + 0.60 * noise(q, 1.3, 3, 6), 0, 1.3)
    A = 0.50 * curtain * np.exp(-np.clip(d, 0, None) / 21.0) * (d > 0) * sstep(-0.5, 2.0, d)
    # froth: bubbles near the front, smaller towards it
    e = np.zeros(d.shape)
    for size, k, seed in ((7.6, 1.0, 11), (4.1, 0.8, 12)):
        wob = np.stack([noise(np.stack([X, Y], -1), size * 1.6, 2, seed + 1), noise(np.stack([X, Y], -1), size * 1.6, 2, seed + 2)], -1) * size * 0.7
        p = np.stack([a.ravel() * 95.0 + wob[..., 0].ravel(), d.ravel() * 1.25 + wob[..., 1].ravel(), np.full(d.size, 0.4 * size)], 1)
        c, rnd = nb.facets(np.ascontiguousarray(p), size, seed)
        c, rnd = c.reshape(d.shape), rnd[:, 0].reshape(d.shape)
        wall = np.exp(-(c / (0.055 * size)) ** 1.3) + 0.30 * np.exp(-(c / (0.20 * size)) ** 1.5)
        e = np.maximum(e, k * wall * (0.25 + 0.75 * rnd) * (rnd > 0.22))
    froth = e * np.exp(-((d - 12.0) / 9.5) ** 2) * (d > 0)
    A = np.maximum(A, 0) + 0.34 * froth
    # the front itself, and the gas that piles up before it
    edge = np.exp(-np.clip(d, 0, None) / 1.15) * (d >= 0) + np.exp(d / 0.65) * (d < 0)
    glow_ = np.exp(-np.abs(d) / 4.6) * np.where(d < 0, 0.30, 0.42)
    A = A + (0.86 * edge + glow_) * (0.80 + 0.5 * noise(P, 21.0, 3, 8))
    mix = sstep(-62, 62, X + 14 * noise(np.stack([X, Y], -1), 40.0, 3, 9))[..., None]
    col = C('#4f9dff')[None, None] * (1 - mix) + C('#a35cff')[None, None] * mix
    col = lerp(col, '#ff8fd0', 0.35 * sstep(30, 80, X) * np.exp(-np.clip(d, 0, None) / 10.0))
    col = lerp(col, '#f3f1ff', np.clip(0.95 * edge + 0.40 * froth + 0.30 * (curtain - 0.55) * np.exp(-np.clip(d, 0, None) / 12.0), 0, 1))
    # wind between the stars: warm threads that bend round the bow
    u = np.stack([a * 60.0 + 0.05 * d, d * 1.0], -1)
    s = sstep(0.16, 0.34, noise(np.stack([u[..., 0] * 0.16, u[..., 1]], -1), 1.9, 3, 14)) * (d < -2.0) * np.exp((d + 2.0) / 7.0) * 0.42
    col, A = lerp(col, '#ffb98a', np.clip(3 * s, 0, 1) * (d < -2.0)), np.maximum(A, s)
    A = np.clip(A, 0, 1) * side * sstep(H * 0.5, H * 0.5 - 7.0, Y) * sstep(-H * 0.5, -H * 0.5 + 34.0, Y)
    return shrink(col, A, f, '#6f86ff')


def voyager():
    """own axes: z = where the dish looks (home); x = boom of the batteries, -x = boom of the instruments"""
    z = np.array([-0.30, -0.52, 0.80])
    z = z / np.linalg.norm(z)
    x = np.array([0.93, 0.12, 0.42])
    x = x - z * (x @ z)
    x = x / np.linalg.norm(x)
    c = Craft((26.0, TOP - 2.0, 13.0), np.stack([x, np.cross(z, x), z], 1), 1.0, 61)
    m, black = steel('#b9bbc1', 0.45), foil('#4a4648', 0.9, 0.55, quilt=0)
    c.add('dish', (8.6, 2.05, 0.14), white('#d3d4d0', inner='#a9a8a2'), at=(0, 0, 0.3), seg=20)
    c.rod((3.8, 2.4, 1.9), (0, 0, 5.6), 0.16, m)
    c.rod((-3.8, 2.4, 1.9), (0, 0, 5.6), 0.16, m)
    c.rod((0, -4.4, 1.9), (0, 0, 5.6), 0.16, m)
    c.add('drum', (0.9, 0.5, 0.5), white('#c9cbca'), at=(0, 0, 5.6), seg=10)
    c.add('drum', (3.3, 3.3, 1.1, 0.15), black, at=(0, 0, -1.7), seg=10)                              # the bus with ten sides
    c.add('hoop', (3.3, 0.18), m, at=(0, 0, -0.7))
    c.add('ball', (1.6,), foil('#c98b32', 0.8, 0.5, quilt=0), at=(0, 0, -3.0), seg=10)
    c.add('drum', (1.5, 1.5, 0.10), foil('#e0a63a', 3.0, 0.1, quilt=0), at=(2.3, -2.6, -1.7), rot=along((0.66, -0.75, 0.0)), seg=14)   # the golden record
    # three batteries in a row
    c.rod((3.0, 0.4, -1.9), (7.2, 1.0, -2.5), 0.28, m)
    for k in range(3):
        c.add('drum', (0.95, 0.95, 1.15, 0.12), steel('#6a6765', 0.35), at=(8.6 + 2.6 * k, 1.2 + 0.37 * k, -2.7 - 0.36 * k), rot=along((0.98, 0.14, -0.14)), seg=10)
    # instruments: lattice arm and the platform with its two eyes
    for y in (-0.45, 0.45):
        c.rod((-3.0, y, -1.7), (-10.2, y - 0.4, -2.5), 0.17, m)
    for k in range(5):
        c.rod((-3.2 - 1.5 * k, 0.45, -1.7), (-4.6 - 1.5 * k, -0.75, -1.9), 0.11, m)
    c.add('box', (1.2, 1.2, 1.0, 0.15), foil('#c98b32', 0.8, 0.5, quilt=0), at=(-11.2, -0.4, -2.6))
    c.add('drum', (0.62, 0.62, 1.5, 0.05), white('#c9cbca'), at=(-12.0, -1.0, -1.3), rot=along((-0.3, -0.75, 0.6)), seg=10)
    c.add('drum', (0.42, 0.42, 1.3, 0.05), steel('#5b5c62', 0.3), at=(-10.4, -1.2, -1.2), rot=along((-0.3, -0.75, 0.6)), seg=8)
    # long boom of the magnetometers and the two whips
    b0, b1 = np.array([0.8, 3.2, -1.9]), np.array([4.2, 17.6, -5.0])
    for dx, dz in ((0.38, 0.0), (-0.38, 0.0), (0.0, 0.62)):
        c.rod(b0 + [dx, 0, dz], b1 + [dx * 0.6, 0, dz * 0.6], 0.12, m)
    for k in range(9):
        p, q = b0 + (b1 - b0) * k / 9.0, b0 + (b1 - b0) * (k + 1) / 9.0
        c.rod(p + [0.36, 0, 0], q + [-0.36, 0, 0], 0.09, m)
    c.add('drum', (0.5, 0.5, 0.45), white(), at=b1, rot=along(b1 - b0), seg=8)
    c.rod((-0.9, -3.0, -2.2), (-10.5, -11.5, -6.0), 0.13, m)
    c.rod((0.9, -3.0, -2.2), (8.0, -13.0, -5.0), 0.13, m)
    return c


def build(n=768):
    V = voyager()
    body, tex = assemble(NAME, [(V, (134, 0, 242))], AT)
    tex[BOX[1]:BOX[3], BOX[0]:BOX[2]] = front()
    # the sheet leans back and curves away at its sides
    g = np.linspace(-0.5, 0.5, 13)
    P = [[(x * W, (0.5 - v) * H, -4.0 - 26.0 * (2 * x) ** 2 * 0.6 - 12.0 * (0.5 - v)) for v in np.linspace(0, 1, 4)] for x in g]
    return [body, glow(NAME, [sheet(P, BOX, AT)])], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
