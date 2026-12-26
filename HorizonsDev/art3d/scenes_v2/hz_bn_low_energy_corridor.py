# -*- coding: utf-8 -*-
"""Low-energy corridor: the tubes of the Interplanetary Transport Network. Two tubes of flight paths wind through space, close to a
narrow neck and open again; a ring of light marks the neck, and a freighter on three blue ion engines rides through one of them."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_low_energy_corridor'
TERRAINS = ['outer_solar_system']
AT = (0.0, 0.0, 44.0)
TUBE, LINE, STAR, FLAME = (0, 256, 512, 384), (0, 484, 512, 508), (384, 0, 512, 128), (0, 452, 256, 476)
#        three points of the middle line on each side of the neck, width at the neck and at the ends, turns
TUBES = [([(-80, -6, 14), (-52, 4, 10), (-24, 5, 2), (0, 0, 0), (24, -6, -2), (52, -5, 4), (80, 10, 10)], 5.0, 15.5, 0.55),
         ([(-44, -52, 18), (-27, -35, 12), (-11, -16, 4), (0, 0, 0), (9, 16, -6), (24, 33, -14), (46, 46, -24)], 5.0, 14.0, -0.55)]


def middle(pts, n):
    """smooth line through the points"""
    p = np.asarray(pts, float)
    t, u = np.linspace(-1, 1, len(p)), np.linspace(-1, 1, n)
    return np.stack([np.polyval(np.polyfit(t, p[:, i], 5), u) for i in range(3)], 1), u


def tube(pts, r0, r1, turns, n=30, m=13):
    c, u = middle(pts, n)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    a = np.cross(d, [0.0, 0.0, 1.0])
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(d, a)
    r = r0 + (r1 - r0) * np.abs(u) ** 1.35
    ang = np.linspace(0, 2 * np.pi, m)[None] + 2 * np.pi * turns * u[:, None]
    return c[:, None] + r[:, None, None] * (np.cos(ang)[..., None] * a[:, None] + np.sin(ang)[..., None] * b[:, None])


def threads(col, pale, f=2):
    """the wall of a tube: fine paths along it, brighter and dimmer ones, a breath of colour between them"""
    w, h = (TUBE[2] - TUBE[0]) * f, 128 * f
    t, v = np.linspace(-1, 1, w), (np.arange(h) + 0.5) / h
    rng = np.random.default_rng(5)
    a, k = np.zeros((h, w)), 12
    for i in range(k):
        d = np.abs(((v - (i + 0.5) / k) + 0.5) % 1 - 0.5) * k
        s = rng.uniform(0.40, 1.0)
        pulse = 0.72 + 0.28 * np.sin(2 * np.pi * (t * rng.integers(2, 5) + rng.random()))
        a += s * (np.exp(-(d / 0.075) ** 2) + 0.22 * np.exp(-(d / 0.24) ** 2))[:, None] * pulse[None]
    a = 1.02 * a + 0.085
    a *= (sstep(1.0, 0.45, np.abs(t)) * (0.68 + 0.32 * np.exp(-(t / 0.30) ** 2)))[None]
    return shrink(lerp(C(col)[None, None] * np.ones((h, w, 1)), pale, np.clip(a * 1.1, 0, 1)), a, f, col)


def freighter():
    """own axes: x = the way it flies"""
    c = Craft((-49.0, 4.4, 10.0), ks.spin(-52, 0, 0), 1.02, 41)
    m, blue = steel('#aeb0b6', 0.4), cells('#24307a', 1.5)
    f = ks.spin(0, 90, 0)                                                                            # drums along x
    c.add('drum', (2.6, 2.6, 4.6, 0.5), paint('#dcd8cf', bands=((-1.6, -0.2, '#d9691f'),), worn=0.2, lines=2.3), at=(3.0, 0, 0), rot=f, seg=16)
    c.add('drum', (2.4, 1.3, 1.1, 0.2), white('#c9cbca'), at=(8.6, 0, 0), rot=f, seg=14)
    c.add('drum', (0.9, 0.9, 0.5), dark('#1c2433'), at=(9.6, 0, 0), rot=f, seg=10)
    c.add('box', (1.9, 1.9, 1.9, 0.2), foil('#c98b32', 0.9), at=(-3.6, 0, 0))
    for y, z in ((1.0, -0.8), (-1.0, -0.8), (0.0, 1.1)):                                             # engines
        c.add('drum', (0.95, 0.62, 0.9), steel('#7f828b', 0.5), at=(-6.2, y, z), rot=f, seg=10)
        c.add('drum', (0.72, 0.40, 0.5), lambda q, nl, seed: (np.tile([0.75, 1.5, 3.2], (len(q), 1)), 0 * q, 0.0, 0.0), at=(-6.8, y, z), rot=f, cut=True)
    for s in (1, -1):                                                                                # round fans of cells
        c.rod((-3.6, 1.9 * s, 0), (-3.6, 5.2 * s, 0), 0.25, m)
        c.add('drum', (5.4, 5.4, 0.10), blue, at=(-3.6, 10.2 * s, 0), seg=18)
        c.add('hoop', (5.4, 0.16), m, at=(-3.6, 10.2 * s, 0.05))
        for a in range(5):
            b = math.radians(36 * a)
            c.rod((-3.6 - 5.3 * math.cos(b), 10.2 * s - 5.3 * math.sin(b), 0.16), (-3.6 + 5.3 * math.cos(b), 10.2 * s + 5.3 * math.sin(b), 0.16), 0.09, m)
    c.rod((2.0, 0, 2.4), (2.0, 0, 4.2), 0.18, m)
    c.add('dish', (2.8, 0.75, 0.08), white(), at=(2.0, 0, 4.2), rot=along((0.35, -0.2, 1.0)), seg=12)
    return c


def star(k=128, f=4):
    """light where the tubes meet"""
    n = k * f
    c = (np.arange(n) + 0.5) / n * 2 - 1
    X, Y = np.meshgrid(c, -c)
    r, b = np.hypot(X, Y), np.arctan2(Y, X)
    a = np.exp(-(r / 0.055) ** 2) + 0.45 * np.exp(-(r / 0.16) ** 1.4) + 0.10 * np.exp(-(r / 0.42) ** 2)
    for q in (0.12, 0.12 + np.pi / 2):
        d = np.abs(np.sin(b - q)) * r
        a += 0.55 * np.exp(-(d / (0.012 + 0.02 * np.exp(-r / 0.1))) ** 1.6) * np.exp(-(r / 0.36) ** 1.5)
    a = np.clip(a, 0, 1) * sstep(1.0, 0.75, r)
    return shrink(lerp(C('#38c8e8')[None, None] * np.ones((n, n, 1)), '#f4feff', np.clip(a * 1.3, 0, 1)), a, f, '#38c8e8')


def build(n=768):
    F = freighter()
    c, u = middle(TUBES[0][0], 200)                                                                  # it follows the tube
    i = np.abs(c[:, 0] - F.C[0]).argmin()
    d = c[i + 1] - c[i - 1]
    d = d / np.linalg.norm(d)
    x, up = d, np.array([0.10, 0.80, 0.60])
    z = up - d * (up @ d)
    z = z / np.linalg.norm(z)
    F.C, F.turn = c[i], np.stack([x, np.cross(z, x), z], 1)
    body, tex = assemble(NAME, [(F, (0, 0, 250))], AT)
    tex[TUBE[1]:TUBE[1] + 64], tex[TUBE[1] + 64:TUBE[3]] = threads('#2fb6e0', '#d8fbff')[::2], threads('#7a86ff', '#eceaff')[::2]
    tex[STAR[1]:STAR[3], STAR[0]:STAR[2]] = star()
    v = np.abs((np.arange(24) + 0.5) / 24 * 2 - 1)
    ring = np.exp(-(v / 0.20) ** 2) + 0.35 * np.exp(-(v / 0.55) ** 1.5)
    tex[LINE[1]:LINE[3]] = np.dstack([lerp(C('#38c8e8')[None, None] * np.ones((24, 512, 1)), '#f4feff', np.exp(-(v / 0.25) ** 2)[:, None] * np.ones((1, 512))),
                                      np.tile((np.clip(ring, 0, 1) * sstep(1.0, 0.8, v))[:, None], (1, 512))])
    t = np.linspace(0, 1, 256)                                                                       # ion beam
    beam = np.exp(-(v[:, None] / (0.20 + 0.45 * t[None])) ** 2) * ((1 - t) ** 1.7)[None] * sstep(1.0, 0.8, v)[:, None]
    tex[FLAME[1]:FLAME[3], :256] = np.dstack([lerp(C('#3f74ff')[None, None] * np.ones((24, 256, 1)), '#eaf4ff', np.clip(beam * 1.2 - 0.25, 0, 1)), np.clip(beam * 1.05, 0, 1)])
    y = TUBE[1]
    ms = [sheet(tube(*TUBES[1]), (0, y + 64, 512, y + 128), AT), sheet(tube(*TUBES[0]), (0, y, 512, y + 64), AT)]
    c, _ = middle(TUBES[0][0], 61)
    a = np.linspace(0, 2 * np.pi, 41)
    d = c[31] - c[29]
    e1 = np.cross(d, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(d / np.linalg.norm(d), e1)
    for r, w in ((6.6, 2.4), (9.6, 1.2)):
        ms.append(ks.path_mesh(r * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2), w, AT, (0.02, 485.0 / 512, 0.98, 507.0 / 512)))
    ms.append(card((0, 0, 1), 46, 46, STAR, AT))
    for p in ((-7.0, 1.0, -0.8), (-7.0, -1.0, -0.8), (-7.0, 0.0, 1.1)):
        q = np.array([np.array(p) - [k * 17.0, 0, 0] for k in np.linspace(0, 1, 5)]) * F.size @ F.turn.T + F.C
        ms.append(ks.path_mesh(q, np.linspace(1.9, 4.4, 5), AT, (0.004, (FLAME[1] + 1) / 512.0, 0.496, (FLAME[3] - 1) / 512.0)))
    return [body, glow(NAME, ms)], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
