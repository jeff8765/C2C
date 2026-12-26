# -*- coding: utf-8 -*-
"""Gravitational focus: from 550 AU on, the pull of the Sun bends the light of a far world to a point. The small Sun inside its Einstein
ring, in which the far world shows as two bent slivers of blue; the light runs together in a cone, and a telescope waits at its tip."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_gravitational_focus'
TERRAINS = ['transneptunian_space']
AT = (0.0, 0.0, 46.0)
SUN_AT = np.array([-31.0, 9.0, -10.0])
AXIS = np.array([0.80, -0.27, 0.54]) / np.linalg.norm([0.80, -0.27, 0.54])
FOCUS, RING = 70.0, 25.0
E1 = np.cross([0.0, 1.0, 0.0], AXIS) / np.linalg.norm(np.cross([0.0, 1.0, 0.0], AXIS))
E2 = np.cross(AXIS, E1)
DISC, RAYS, BEAM = (0, 256, 256, 512), (256, 256, 512, 384), (256, 400, 512, 424)


def disc(k=256, f=3):
    """the ring as a telescope sees it: thin and warm, with the far world drawn out into two slivers; in the middle the Sun"""
    n = k * f
    c = ((np.arange(n) + 0.5) / n * 2 - 1) * 1.38
    X, Y = np.meshgrid(c, -c)
    r, b = np.hypot(X, Y), np.arctan2(Y, X)
    P = np.stack([np.cos(b), np.sin(b)], -1)
    w = 1 + 0.45 * noise(P, 0.9, 3, 3)
    ring = np.exp(-(np.abs(r - 1) / (0.020 * w)) ** 1.8) * (0.72 + 0.7 * noise(P, 0.6, 3, 4)) + 0.26 * np.exp(-(np.abs(r - 1) / 0.065) ** 1.4)
    col, A = C('#ffc873')[None, None] * np.ones((n, n, 1)), np.clip(ring, 0, 1)
    col = lerp(col, '#fff6df', np.clip(ring, 0, 1) ** 1.5)
    for b0, wide, thick, q in ((0.75, 0.52, 0.060, 1.0), (0.75 + np.pi + 0.1, 0.36, 0.044, 0.9)):        # the far world: sea, land and cloud, bent
        t = (b - b0 + np.pi) % (2 * np.pi) - np.pi
        h = thick * np.sqrt(np.clip(1 - (t / wide) ** 2, 0, 1))
        m = sstep(1.0, 0.72, np.abs(r - 1) / np.maximum(h, 1e-4)) * (np.abs(t) < wide)
        s = np.stack([t * 6.0, (r - 1) * 26.0], -1)
        g = lerp(lerp('#2c7fd6', '#4d9f5c', sstep(0.04, 0.12, noise(s, 1.1, 4, 6))), '#f6fbff', sstep(0.05, 0.22, noise(s, 0.8, 4, 9)))
        col, A = lerp(col, g * q, m), np.maximum(A, m)
        A = np.maximum(A, 0.34 * np.exp(-(np.abs(r - 1) / 0.12) ** 1.5) * np.exp(-(t / wide) ** 2))
    d = r / 0.105                                                                                    # the Sun
    A = np.maximum(A, np.clip(sstep(1.05, 0.95, d) + 0.62 * np.exp(-np.clip(d - 1, 0, None) / 0.55) + 0.14 * np.exp(-np.clip(d - 1, 0, None) / 2.2), 0, 1) * (r < 0.93))
    col = lerp(col, lerp('#ffe9ad', '#ffffff', sstep(1.0, 0.2, d)), sstep(6.0, 1.0, d))
    A = A * sstep(1.36, 1.22, r)
    return shrink(col, A, f, '#ffc873')


def rays(f=2):
    """light on its way from the ring (left) to the focus (right)"""
    w, h = 256 * f, 128 * f
    t, v = np.linspace(0, 1, w), (np.arange(h) + 0.5) / h
    rng, a = np.random.default_rng(8), np.zeros((h, w))
    for i in range(16):
        d = np.abs(((v - (i + rng.uniform(0.3, 0.7)) / 16) + 0.5) % 1 - 0.5) * 16
        a += rng.uniform(0.30, 1.0) * (np.exp(-(d / 0.10) ** 2) + 0.25 * np.exp(-(d / 0.32) ** 2))[:, None] * (0.75 + 0.25 * np.sin(2 * np.pi * (t * 3 + rng.random())))[None]
    a = (0.34 * a + 0.030) * (0.40 + 0.60 * t ** 2)[None] * sstep(0.0, 0.10, t)[None]
    return shrink(lerp(C('#ffbf66')[None, None] * np.ones((h, w, 1)), '#fff3d6', np.clip(1.4 * a, 0, 1)), a, f, '#ffbf66')


def telescope():
    """own axes: -x = towards the Sun"""
    x = AXIS
    z = np.array([0.05, 0.86, 0.50])
    z = z - x * (z @ x)
    z = z / np.linalg.norm(z)
    c = Craft(SUN_AT + AXIS * (FOCUS + 5.0), np.stack([x, np.cross(z, x), z], 1), 1.12, 51)
    m, f = steel('#b4b6bc', 0.45), ks.spin(0, 90, 0)
    c.add('drum', (4.3, 4.3, 5.4, 0.2), foil('#c98b32', 1.1, 0.5), at=(-1.0, 0, 0), rot=f, seg=20)    # tube
    c.add('drum', (4.9, 4.9, 1.3, 0.1), white('#cfd0cd'), at=(-6.6, 0, 0), rot=f, seg=20)              # shade
    c.add('drum', (3.95, 3.95, 5.6), dark('#141319'), at=(-6.2, 0, 0), rot=f, cut=True)
    c.add('drum', (3.9, 3.9, 0.15), mirror('#ffdf9e', 0.55), at=(-0.9, 0, 0), rot=f, seg=16)
    c.add('hoop', (4.35, 0.26), m, at=(0.8, 0, 0), rot=f)
    c.add('drum', (4.0, 3.0, 1.5, 0.2), white('#c4c5c3'), at=(6.0, 0, 0), rot=f, seg=16)
    c.add('box', (1.4, 2.5, 2.5, 0.2), foil('#a9acb4', 0.9, 0.45), at=(8.4, 0, 0))
    for s in (1, -1):                                                                                # radiators and the three warm batteries on their booms
        c.add('box', (2.5, 3.4, 0.12, 0.03), white('#d4d5d2'), at=(8.0, 6.3 * s, 0.0), rot=ks.spin(24 * s, 0, 0))
        c.rod((8.4, 0, 2.4 * s), (12.6, 0, 9.2 * s), 0.24, m)
        c.add('drum', (1.0, 1.0, 1.9, 0.15), steel('#5d5a5a', 0.3), at=(13.5, 0, 10.6 * s), rot=along((0.53, 0, 0.85 * s)), seg=10)
    c.add('dish', (6.4, 1.5, 0.12), white('#c9cbca', inner='#8f8d88'), at=(10.2, 0, 0), rot=along((1.0, 0.30, 0.10)), seg=16)
    c.rod((10.2, 0, 0), (13.6, 0.7, 0.2), 0.15, m)
    return c


def build(n=768):
    T = telescope()
    body, tex = assemble(NAME, [(T, (0, 0, 250))], AT)
    tex[DISC[1]:DISC[3], DISC[0]:DISC[2]] = disc()
    tex[RAYS[1]:RAYS[3], RAYS[0]:RAYS[2]] = rays()
    v, t = np.abs((np.arange(24) + 0.5) / 24 * 2 - 1), np.linspace(-1, 1, 256)
    a = (np.exp(-(v / 0.16) ** 2) + 0.35 * np.exp(-(v / 0.5) ** 1.5))[:, None] * (np.exp(-(t / 0.22) ** 2) * 0.85 + 0.35 * sstep(1.0, 0.2, np.abs(t)))[None]
    tex[BEAM[1]:BEAM[3], BEAM[0]:BEAM[2]] = np.dstack([lerp(C('#ffbf66')[None, None] * np.ones((24, 256, 1)), '#fffaf0', np.clip(a, 0, 1)), np.clip(a, 0, 1) * sstep(1.0, 0.8, v)[:, None]])
    ang, s = np.linspace(0, 2 * np.pi, 33), np.linspace(0, 1, 9)
    tip = SUN_AT + AXIS * FOCUS
    edge = SUN_AT + RING * (np.cos(ang)[:, None] * E1 + np.sin(ang)[:, None] * E2)
    cone = np.array([[e + (tip - e) * k * 0.985 for e in edge] for k in s])
    q = RING * 1.38 * 2
    ms = [card(SUN_AT, q, q, DISC, AT, E1, E2), sheet(cone, RAYS, AT),
          ks.path_mesh(np.array([tip + AXIS * k for k in np.linspace(-14, 14, 9)]), 3.4, AT, (257.0 / 512, 401.0 / 512, 511.0 / 512, 423.0 / 512))]
    return [body, glow(NAME, ms)], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
