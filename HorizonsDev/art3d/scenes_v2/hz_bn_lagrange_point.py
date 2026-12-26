# -*- coding: utf-8 -*-
"""Lagrange point: nothing is there but balance, so what circles it shows it. A space telescope with a mirror of golden hexagons
and a kite of a sunshield flies the green halo orbit, a small solar observatory the second one; in the middle the saddle of the
pull of two worlds, drawn as faint lines in a cloud of dust."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_lagrange_point'
TERRAINS = ['cislunar_space']
AT = (0.0, 0.0, 44.0)
GREEN, PALE = '#46e58c', '#dcffe8'
#        half axes      turn on the screen: tilt about x, roll        width  brightest at (degrees)
LOOPS = [((57.0, 47.0), (-60.0, 0.0, -13.0), 4.6, -48.0), ((31.0, 27.0), (52.0, 0.0, 50.0), 3.4, 128.0)]


def on_loop(i, deg):
    (a, b), t, _, _ = LOOPS[i]
    deg = np.radians(deg)
    return np.stack([a * np.cos(deg), b * np.sin(deg), 0 * deg], -1) @ ks.spin(*t).T


def gold(k):
    """polished gold, every segment tilted a little otherwise. The mirror looks away from the sun: it gets light of its own"""
    b = np.random.default_rng(70 + k).normal(0, 1.0, 3)

    def f(q, nl, seed):
        front = nl[:, 2] > 0.7
        g = 1.0 + 0.085 * b[0] + 0.10 * q[:, 1] - 0.16 * q[:, 0]
        rim = np.maximum(np.abs(q[:, 0]), 0.5 * np.abs(q[:, 0]) + 0.8660254 * np.abs(q[:, 1])) > 0.60
        c = np.where(front[:, None], lerp('#f0a52a', '#ffd983', np.clip(0.42 + 0.20 * b[1] - 0.35 * q[:, 0], 0, 1)) * g[:, None], C('#3a3128')[None])
        c = np.where((front & rim)[:, None], c * 0.60, c) * np.where(front[:, None], np.array([2.75, 2.15, 1.55]), 1.0)
        return c, np.tile(b * 0.05, (len(q), 1)), 0.10, np.where(front, 0.8, 0.1)
    return f


def film(col, seam='#8f88a0'):
    """thin silvered film, pulled tight from the corners: soft folds"""
    def f(q, nl, seed):
        a = np.arctan2(q[:, 1], q[:, 0])
        r = np.hypot(q[:, 0], q[:, 1])
        w = np.sin(a * 13 + 3.5 * nb_noise(q, 6.0, seed)) * sstep(1.5, 7.0, r)
        c = tint(col, 1.0 + 0.035 * w + 0.12 * nb_noise(q, 4.0, seed + 1) + 0.020 * (q[:, 0] - 0.6 * q[:, 1]))
        c = lerp(c, seam, 0.40 * (np.abs((q[:, 1] / 3.1) % 1 - 0.5) > 0.475))
        t = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * (0.055 * w)[:, None]
        return c, t, 0.22, 0.6
    return f


def nb_noise(q, period, seed):
    import k_craft_nb as nb
    return nb.value(np.asarray(q, float), period, 3, seed)


def shield(c):
    """four films, the lowest is the largest; below them bus, solar panel, little dish. z = up, away from the sun"""
    for i, (col, k) in enumerate((('#cfcbe0', 0.93), ('#cdbbd6', 0.96), ('#cfb3c6', 0.98), ('#d6a9b6', 1.0))):
        c.add('kite', (7.6 * k, 11.0 * k, 0.05), film(col), at=(0, 0, -0.62 * i))
    c.rod((-7.4, 0, -1.0), (7.4, 0, -1.0), 0.20, steel('#8a8c92', 0.4))
    c.rod((0, -10.8, -1.0), (0, 10.8, -1.0), 0.20, steel('#8a8c92', 0.4))
    c.add('box', (1.7, 1.7, 0.9, 0.15), foil('#b9b9bd', 0.8, 0.5, quilt=0), at=(0, 0, -3.4))
    c.add('box', (1.5, 2.8, 0.08), cells('#27336b', 0.75), at=(0, -4.6, -3.9), rot=ks.spin(12, 0, 0))
    c.rod((0, 1.4, -4.0), (0, 2.8, -5.2), 0.10, steel())
    c.add('dish', (0.9, 0.35, 0.05), white(), at=(0, 2.8, -5.3), rot=along((0.2, 0.3, -1.0)), seg=10)


ZC, BIG = 5.6, 1.22                                                                                  # middle of the mirror; it is drawn a little larger than it is


def mirror18(c):
    """tower, instruments, back plate, eighteen segments round an empty middle (flat sides above and below); it looks along -y"""
    front = along((0, -1, 0))
    c.add('box', (0.9, 0.9, 1.0, 0.1), steel('#5b5c62', 0.3), at=(0, 1.3, 0.9))
    c.add('box', (2.1, 1.4, 2.0, 0.2), foil('#8f8f96', 0.8, 0.5, quilt=0), at=(0, 2.4, ZC - 0.6))
    c.add('hexa', (2.95 * BIG, 0.30), steel('#2c2b2f', 0.2, 0.2), at=(0, 0.9, ZC), rot=front)
    k = 0
    for p in range(-2, 3):
        for q in range(-2, 3):
            if abs(p + q) > 2 or (p, q) == (0, 0):
                continue
            z, x = 1.38 * BIG * (p + 0.5 * q), 1.38 * BIG * 0.8660254 * q
            c.add('hexa', (0.66 * BIG, 0.10), gold(k), at=(x, 0.2 - 0.022 * (x * x + z * z), ZC + z), rot=front)
            k += 1
    c.add('drum', (0.72, 0.46, 0.55), dark('#26221f'), at=(0, -0.3, ZC), rot=front, seg=8)


def legs(c):
    """second mirror on its three legs"""
    s = np.array([0, -7.6, ZC])
    for x, z in ((0, 4.2), (-3.7, -2.1), (3.7, -2.1)):
        c.rod((x, 0.2, ZC + z), s, 0.13, steel('#8b8a92', 0.3))
    c.add('drum', (0.72, 0.72, 0.14), steel('#d8a848', 0.4), at=s, rot=along((0, -1, 0)), seg=10)


def telescope():
    """three layers with the same place and turn"""
    out = []
    for i in range(3):
        c = Craft(on_loop(0, -52.0) + [-1.0, 4.0, 4.0], ks.spin(-66, -27, 7), 1.92, 21)
        for j, g in enumerate((shield, mirror18, legs)):
            c.ghost = i != j
            if (i, j) != (1, 2):                                                                     # (thin legs would darken the segments they stand on)
                g(c)
        out.append(c)
    return out


def observatory():
    """a small watcher of the sun: gold drum, four blue wings, a boom"""
    c = Craft(on_loop(1, 118.0), ks.spin(-64, 24, -20), 1.35, 23)
    m = steel('#a9abb0', 0.4)
    c.add('hexa', (2.7, 1.6), foil('#c98b32', 0.9, 0.6, quilt=0))
    c.add('drum', (1.3, 1.3, 0.8, 0.1), steel('#777a82', 0.5), at=(0, 0, 2.2), seg=10)
    c.add('drum', (0.55, 0.75, 0.6), dark('#22242c'), at=(1.5, 0.6, 2.0), seg=8)
    for a in (28.0, 118.0, 208.0, 298.0):
        R = ks.spin(0, 0, a)
        c.rod(R @ (2.5, 0, 0), R @ (3.7, 0, 0), 0.22, m)
        c.add('box', (2.5, 1.9, 0.10, 0.02), cells('#21357c', 1.1), at=R @ (6.2, 0, 0), rot=R)
    R = ks.spin(0, 0, 73.0)
    c.rod(R @ (2.4, 0, 0), R @ (12.0, 0, 0), 0.13, m)
    c.add('ball', (0.45,), steel('#c9b27a', 0.5), at=R @ (12.2, 0, 0), seg=6)
    return c


def saddle(k):
    """picture of the middle: lines of equal pull (two families of hyperbolas and the crossing between them), dust, a soft heart"""
    n = 4 * k
    c = ((np.arange(n) + 0.5) / n * 2 - 1)
    X, Y = np.meshgrid(c, -c)
    a = math.radians(-13.0)
    u, v = X * math.cos(a) + Y * math.sin(a), (-X * math.sin(a) + Y * math.cos(a)) / 0.62
    r = np.hypot(X, Y)
    F = u * u - 0.72 * v * v
    g = np.hypot(2 * u, 2 * 0.72 * v / 0.62) + 0.03
    lines = np.zeros_like(F)
    for lev, w in ((0.0, 1.0), (0.055, 0.72), (-0.055, 0.72), (0.16, 0.5), (-0.16, 0.5), (0.34, 0.32), (-0.34, 0.32)):
        d = np.abs(F - lev) / g
        lines = np.maximum(lines, w * (np.exp(-(d / 0.0085) ** 2) + 0.20 * np.exp(-(d / 0.030) ** 2)))
    lines *= sstep(0.98, 0.42, r)
    P = np.stack([X.ravel() * 3.0, Y.ravel() * 3.0, np.zeros(n * n)], 1)
    cloud = np.clip(0.55 + 1.3 * nb_noise(P, 1.1, 5).reshape(n, n), 0, 1)
    haze = 0.32 * np.exp(-(r / 0.36) ** 1.6) * (0.55 + 0.45 * cloud) + 0.10 * sstep(0.95, 0.1, r) * cloud
    heart = np.exp(-(r / 0.050) ** 2) + 0.42 * np.exp(-(r / 0.125) ** 1.5)
    A = 1 - (1 - 0.46 * np.clip(lines, 0, 1)) * (1 - haze) * (1 - np.clip(heart, 0, 1))
    col = lerp(C(GREEN)[None, None] * np.ones((n, n, 1)), PALE, np.clip(0.35 * lines + 1.3 * heart, 0, 1))
    rng = np.random.default_rng(4)                                                                   # grains of dust, lit from the right
    for _ in range(46):
        q, b = rng.uniform(0.12, 0.86) ** 0.8, rng.uniform(0, 2 * math.pi)
        x, y, R = q * math.cos(b), 0.72 * q * math.sin(b), rng.uniform(0.006, 0.017)
        d = np.hypot(X - x, Y - y) / R
        m = sstep(1.15, 0.85, d)
        lit = np.clip(0.42 + 0.62 * ((X - x) * 0.8 - (Y - y) * 0.5) / R, 0.12, 1.0)[..., None] * C('#e9cdb0')
        col, A = lerp(col, lit, m), np.maximum(A, m * 0.95)
    col, A = np.clip(col, 0, 1), np.clip(A, 0, 1)
    small = lambda f: f.reshape((k, 4, k, 4) + f.shape[2:]).mean((1, 3))
    a_ = small(A)
    rgb = small(col * A[..., None]) / np.maximum(a_, 1e-3)[..., None]
    return np.dstack([np.where(a_[..., None] > 0.004, rgb, C(GREEN)), a_])


def ribbon(w, h):
    """one loop from tail (left) to head (right): white line in a green glow that fades along the tail"""
    t, v = np.linspace(0, 1, w), np.abs((np.arange(h) + 0.5) / h * 2 - 1)
    a = np.exp(-(v / 0.17) ** 2)[:, None] * 0.95 + np.exp(-(v / 0.42) ** 1.6)[:, None] * 0.36
    b = 0.34 + 0.66 * t ** 1.7
    col = lerp(C(GREEN)[None, None] * np.ones((h, w, 1)), PALE, np.exp(-(v / 0.20) ** 2)[:, None] * (0.35 + 0.65 * t))
    return np.dstack([col, np.clip(a * b, 0, 1) * sstep(1.0, 0.86, v)[:, None]])


def build(n=768):
    T = telescope()
    crafts = [(T[0], (0, 0, 286)), (T[1], (288, 0, 152)), (T[2], (196, 288, 192)), (observatory(), (388, 288, 124))]
    body, tex = assemble(NAME, crafts, AT)
    tex[288:480, 0:192] = saddle(192)
    tex[484:510, :] = ribbon(512, 26)
    ms = []
    for i, (_, _, w, head) in enumerate(LOOPS):
        deg = head - np.linspace(360.0, 0.0, 97 if i == 0 else 73)
        p = on_loop(i, deg)
        near = p[:, 2] / np.abs(p[:, 2]).max()
        ms.append(ks.path_mesh(p, w * (1 + 0.30 * near), AT, (0.004, 485.0 / 512, 0.996, 509.0 / 512)))
    s = 27.0
    q = np.array([(-s, -s, -6.0), (s, -s, -6.0), (s, s, -6.0), (-s, s, -6.0)])
    e = 0.75 / 512
    uv = np.array([(e, 480.0 / 512 - e), (192.0 / 512 - e, 480.0 / 512 - e), (192.0 / 512 - e, 288.0 / 512 + e), (e, 288.0 / 512 + e)])
    ms.insert(0, mk.Mesh(ks.to_world(q, AT), np.array([(0, 1, 2), (0, 2, 3)]), uv, np.tile([0.0, 0.0, 1.0], (4, 1))))
    glow = nifkit.Part('halo', mk.merge(ms), NAME + '.dds', kind='blend', double_sided=True, emissive=(1.0, 1.0, 1.0))
    return [body, glow], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
