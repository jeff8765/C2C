# -*- coding: utf-8 -*-
"""Graveyard orbit: dead satellites 300 km above the geostationary ring. A communications satellite with a snapped wing, a spent
rocket stage, an old drum with holes in its solar cells, Vanguard 1 with its whips, and scraps tumbling between them.
No line and no glow: the Geostationary Arc is the bright, orderly one, this is the dark, disorderly one."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculpt import *      # noqa: E402,F401,F403
import k_space as ks      # noqa: E402
from k_craft import *     # noqa: E402,F401,F403

NAME = 'hz_bn_graveyard_orbit'
TERRAINS = ['cislunar_space']
AT = (0.0, 0.0, 47.0)


def comsat():
    c = Craft((-35.0, 20.0, 2.0), ks.spin(-52, 28, 16), 1.36, 3)
    gold, blue, rim = foil(), cells('#1d2f6b', 1.45, fade=0.45, dead=0.10), steel('#a7a9ae', 0.4)
    c.add('box', (5.4, 4.6, 7.0, 0.35), gold)
    c.add('box', (5.7, 4.9, 0.45, 0.1), steel('#8d8f95', 0.5), at=(0, 0, 6.9))
    c.add('drum', (0.9, 1.9, 1.7), white(), at=(-2.6, 1.6, 8.6))                                     # horns and a stump of an antenna
    c.add('drum', (0.7, 1.5, 1.4), white(), at=(1.8, -1.9, 8.4))
    c.rod((2.6, 2.4, 7.0), (3.6, 3.0, 13.0), 0.28, rim)
    # one reflector still stands, on its arm
    c.rod((0, 4.6, 2.0), (0, 9.5, 5.2), 0.4, rim)
    c.add('dish', (9.0, 2.6, 0.22), white(inner='#8f8d88'), at=(0.0, 11.6, 3.6), rot=along((0.05, -0.62, 1.0)), seg=16)
    # right wing whole, three panels
    c.rod((5.3, 0, 0), (9.0, 0, 0), 0.42, rim)
    for i, x in enumerate((13.0, 21.6, 30.2)):
        c.add('box', (4.0, 4.3, 0.22, 0.05), blue, at=(x, 0, 0))
        if i < 2:
            c.rod((x + 4.0, -2.4, 0), (x + 4.7, -2.4, 0), 0.24, rim)
            c.rod((x + 4.0, 2.4, 0), (x + 4.7, 2.4, 0), 0.24, rim)
    # left wing: one panel, then a snapped one that hangs by a hinge, torn
    c.rod((-5.3, 0, 0), (-9.0, 0, 0), 0.42, rim)
    c.add('box', (4.0, 4.3, 0.22, 0.05), blue, at=(-13.0, 0, 0))
    c.add('box', (4.0, 4.3, 0.22, 0.05), blue, at=(-20.6, -2.2, 3.4), rot=ks.spin(-16, -40, 24))
    c.add('ball', (3.4,), dark(), at=(-23.6, -7.6, 5.4), cut=True)
    c.rod((-17.0, 2.4, 0.0), (-18.0, 1.6, 0.9), 0.2, rim)
    c.rod((-17.0, -1.0, 0.0), (-18.4, -3.0, 1.6), 0.16, rim)
    return c


def stage():
    c = Craft((33.0, -24.0, 6.0), ks.spin(24, -38, 58) @ ks.spin(90, 0, 0), 1.30, 5)
    c.add('drum', (6.1, 6.1, 12.5, 0.8), paint('#d9d5ca', bands=((8.2, 9.4, '#2a2c31'), (-4.2, 1.8, '#a63a2c')), soot=0.75, lines=6.2), at=(0, 0, 2.0), seg=20)
    c.add('ball', (1.9,), dark('#241f1c'), at=(3.6, -5.2, 5.5), cut=True)                            # a hole where something hit it
    c.add('drum', (5.2, 3.0, 1.7, 0.2), foil('#c9a052', 1.0, quilt=0), at=(0, 0, 16.0), seg=16)
    c.add('hoop', (3.1, 0.35), steel('#b9bbc0'), at=(0, 0, 17.8))
    c.add('drum', (3.4, 5.4, 1.5, 0.1), steel('#6d6b69', 0.4), at=(0, 0, -11.8), seg=16)
    for i in range(4):
        b = math.radians(90 * i + 30)
        c.add('ball', (1.35,), foil('#c4ab70', 0.8, 0.35, quilt=0), at=(4.6 * math.cos(b), 4.6 * math.sin(b), -12.6), seg=8)
    c.add('drum', (4.3, 1.15, 3.6), steel(heat=True), at=(0, 0, -16.4), seg=16)                      # the bell of the engine
    c.add('drum', (4.0, 0.7, 3.6), dark('#171414'), at=(0, 0, -16.9), cut=True)
    c.rod((-5.9, 1.0, 11.0), (-9.4, 2.5, 15.5), 0.22, steel())
    return c


def drum():
    c = Craft((36.0, 27.0, -6.0), ks.spin(-30, 18, -26) @ ks.spin(-58, 0, 0), 1.30, 7)
    c.add('drum', (7.2, 7.2, 4.0, 0.15), cells('#24387a', 1.25, wrap=7.2, dead=0.16, fade=0.35), at=(0, 0, 4.6), seg=20)
    c.add('drum', (7.2, 7.2, 4.0, 0.15), cells('#24387a', 1.25, wrap=7.2, dead=0.30, fade=0.55), at=(0, 0, -4.6), seg=20)
    c.add('drum', (6.8, 6.8, 0.9), steel('#8b8d93', 0.5), at=(0, 0, 0), seg=20)
    c.add('ball', (2.3,), dark(), at=(3.0, -7.0, -3.2), cut=True)
    c.add('drum', (6.4, 6.4, 0.4), foil('#c79a48', 0.9, 0.4, quilt=0), at=(0, 0, 8.6), seg=20)
    c.rod((0, 0, 8.6), (0, 0, 12.0), 0.7, steel())
    c.add('dish', (7.0, 1.9, 0.2), white(inner='#96948e'), at=(0, 0.6, 11.4), rot=along((0.30, -0.45, 1.0)), seg=16)
    c.rod((0.6, -0.4, 12.0), (1.9, -2.2, 16.2), 0.2, steel())
    c.add('drum', (6.2, 6.2, 0.3), foil('#b98d3f', 0.9, 0.4, quilt=0), at=(0, 0, -8.7), seg=20)
    c.add('drum', (3.0, 1.3, 1.7), steel('#a58d70', 0.5), at=(0, 0, -10.4), seg=12)
    c.add('drum', (2.6, 0.9, 1.7), dark(), at=(0, 0, -10.8), cut=True)
    return c


def vanguard():
    c = Craft((-30.0, -28.0, 11.0), ks.spin(-20, 24, 14), 1.25, 9)
    c.add('ball', (5.6,), mirror('#dfe2ea', 0.92), seg=14)
    c.add('hoop', (5.62, 0.16), steel('#6f7278', 0.3), rot=ks.spin(90, 0, 0))
    for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):                  # six whips
        d = np.array(d, float) @ ks.spin(17, 11, 23).T
        c.rod(d * 5.2, d * 6.8, 0.75, steel('#b98a3a', 0.6))
        c.rod(d * 6.8, d * 17.0, 0.24, steel('#d5d7dc', 0.5))
    return c


def panel():
    c = Craft((-1.0, -7.0, 14.0), ks.spin(-34, 32, 22), 1.35, 11)
    c.add('box', (4.2, 3.2, 0.18, 0.04), cells('#1d2f6b', 1.4, fade=0.3, dead=0.12))
    c.add('ball', (2.5,), dark(), at=(4.6, 2.4, 0), cut=True)
    c.add('ball', (1.5,), dark(), at=(1.4, 4.0, 0), cut=True)
    c.rod((-4.2, 0.8, 0), (-5.6, 1.6, 0.8), 0.18, steel())
    return c


def bottle():
    """pressure sphere of titanium, ripped off its pipe"""
    c = Craft((5.0, 43.0, 4.0), ks.spin(28, -24, 32), 1.15, 13)
    c.add('ball', (2.6,), steel('#a79a8b', 0.55, 0.7), seg=12)
    c.add('hoop', (2.62, 0.17), steel('#6b6258', 0.3), rot=ks.spin(90, 0, 0))
    c.rod((0, 0, 2.4), (0, 0, 3.7), 0.42, steel('#8d8478'))
    c.rod((0, 0, 3.7), (1.5, 0.3, 4.6), 0.24, steel('#8d8478'))
    return c


def shred():
    c = Craft((63.0, 3.0, 8.0), ks.spin(25, 40, -30), 1.35, 15)
    c.add('box', (3.6, 2.4, 0.16, 0.05), foil('#d09338', 1.0, 0.9, quilt=0))
    c.add('ball', (2.2,), dark(), at=(-3.6, 2.2, 0), cut=True)
    c.add('ball', (1.6,), dark(), at=(3.0, -2.7, 0), cut=True)
    return c


def boom():
    """a piece of a lattice boom, one end bent"""
    c = Craft((-68.0, -12.0, 4.0), ks.spin(20, 35, 24), 1.25, 17)
    m = steel('#b0b2b8', 0.5)
    for y, z in ((-1.1, -0.7), (1.1, -0.7), (0.0, 1.2)):
        c.rod((-6.0, y, z), (3.0, y, z), 0.17, m)
        c.rod((3.0, y, z), (6.4, y + 1.7, z + 1.0), 0.17, m)
    for i in range(4):
        x = -6.0 + 3.0 * i
        c.rod((x, -1.1, -0.7), (x, 1.1, -0.7), 0.13, m)
        c.rod((x, 1.1, -0.7), (x, 0.0, 1.2), 0.13, m)
        if i < 3:
            c.rod((x, -1.1, -0.7), (x + 3.0, 1.1, -0.7), 0.13, m)
            c.rod((x, 1.1, -0.7), (x + 3.0, 0.0, 1.2), 0.13, m)
    return c


def build(n=768):
    crafts = [(comsat(), (0, 0, 288)), (stage(), (288, 0, 224)), (drum(), (0, 288, 190)), (vanguard(), (190, 288, 190)),
              (panel(), (380, 224, 80)), (bottle(), (460, 224, 52)), (shred(), (380, 304, 64)), (boom(), (380, 368, 110))]
    more = [(5, (-64.0, 42.0, 6.0), 140.0, 0.8), (6, (3.0, -45.0, 0.0), 35.0, 1.0), (4, (63.0, -9.0, -8.0), 74.0, 0.72), (6, (-58.0, -47.0, 6.0), 200.0, 0.7),
            (6, (14.0, 6.0, 16.0), 110.0, 0.6)]
    part, tex = assemble(NAME, crafts, AT, copies=more)
    return [part], {NAME + '.dds': (tex, 'dxt5')}


if __name__ == '__main__':
    main(NAME, TERRAINS, build)
