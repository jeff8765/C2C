# -*- coding: utf-8 -*-
"""Wind turbines for the complementary place (decision 36, rc3_gfx2 pictures), r10-art-a 2026-11-17.

hz_impr_wind_turbine     - land: a white tapered tower sunk to z -40 (no ground disc, no hut: on a hill the live
                           model's disc floated with a second piece of mast and hut under it), nacelle, spinner and
                           three blades; hub at z 68, blades 28 long (the live windmill_mod.nif as drawn at the NE
                           home: about 97 to the top blade tip). Rotor facing south (toward the camera), nacelle yawed
                           20 degrees so its side shows. Static (the kit writes no animation).
hz_impr_offshore_turbine - water: the same top on a monopile: dark pile from the sea floor (-30) to the surface,
                           yellow transition piece (-1..8) with a boat ladder, a small grey deck, tower from z 8.
Both one model at the NE home, scale 1.

    python scenes/hz_impr_wind_turbine.py            (writes art3d/out/r10/hz_impr_wind_turbine/ and .../hz_impr_offshore_turbine/)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402
import _r10_single_common as ss  # noqa: E402

HUB_Z, BLADE, YAW = 68.0, 28.0, 20.0
TOWER_TOP = 66.0


def atlas():
    A = sc.Atlas(128)
    A.add('tower', 0, 0, 32, 128)
    A.add('nacelle', 32, 0, 32, 32)
    A.add('blade', 32, 32, 32, 64)
    A.add('hub', 64, 0, 32, 32)
    A.add('yellow', 64, 32, 32, 32)
    A.add('pile', 96, 0, 32, 64)
    A.add('deck', 64, 64, 32, 32)
    A.add('dark', 96, 64, 32, 32)

    def tower(U, V, iw, ih):
        col = sc.metal('#dfe2e4', 1, 0.02)(U, V, iw, ih)
        col = col * (0.93 + 0.07 * (1 - V))[..., None]                 # a little greyer toward the foot
        col = sc.lay(col, sc.C('#c9ccce'), (np.abs(V - 0.985) < 0.012).astype(float))   # flange near the ground
        return col

    def nacelle(U, V, iw, ih):
        col = sc.metal('#e6e8e9', 2, 0.02)(U, V, iw, ih)
        return sc.lay(col, sc.C('#9aa0a5'), sc.box(U, V, 0.1, 0.9, 0.62, 0.70))

    def blade(U, V, iw, ih):
        col = sc.metal('#d9dde0', 3, 0.02)(U, V, iw, ih)
        col = sc.lay(col, sc.C('#9aa2a8'), (np.abs(U - 0.5) > 0.38).astype(float) * 0.8)   # darker edges: reads on snow
        return sc.lay(col, sc.C('#c33a2c'), (V < 0.08).astype(float) * 0.9)      # red tip band (V 0 = tip)

    def pile(U, V, iw, ih):
        col = sc.metal('#3f4549', 4, 0.06)(U, V, iw, ih)
        return sc.lay(col, sc.C('#4d5a3a'), np.clip((V - 0.0) * 1.2, 0, 1) * 0.5 * (V < 0.25))   # weed at the top

    def deck(U, V, iw, ih):
        col = sc.metal('#8f9599', 5, 0.08)(U, V, iw, ih)
        g = sc.frame_lines(U, V, iw, ih, 8, 8, 0.6)
        return sc.lay(col, sc.C('#6c7175'), g * 0.6)
    A.paint('tower', tower)
    A.paint('nacelle', nacelle)
    A.paint('blade', blade)
    A.paint('hub', sc.metal('#f1f2f3', 6, 0.02))
    A.paint('yellow', sc.metal('#f0c419', 7, 0.05))
    A.paint('pile', pile)
    A.paint('deck', deck)
    A.paint('dark', sc.metal('#55595c', 8, 0.05))
    return A


def top(B, A):
    """Nacelle, spinner and blades, yawed YAW degrees; rotor plane at local y = -4.4 facing south."""
    B.set_frame(0.0, 0.0, YAW)
    ss.box3(B, A, 'turbine', (0.0, 1.2, HUB_Z), (2.8, 8.0, 2.9), 'nacelle', faces='nsewtb')
    # spinner: a short pyramid pointing south
    r, y0, y1 = 1.5, -2.8, -5.4
    pts = [np.array([r * math.cos(2 * math.pi * k / 6), y0, HUB_Z + r * math.sin(2 * math.pi * k / 6)]) for k in range(6)]
    tip = np.array([0.0, y1, HUB_Z])
    for k in range(6):
        p, q = pts[k], pts[(k + 1) % 6]
        B.poly('turbine', np.array([p, q, tip]), sc.rect_uv(A.uv('hub'), [0, 1, 0.5], [1, 1, 0]),
               out=((p + q) / 2 - np.array([0, y0, HUB_Z])) + np.array([0, -0.6, 0]))
    # blades: flat tapered blades in the rotor plane (two-sided part)
    shape = [(1.0, -0.9), (1.0, 0.9), (5.0, 2.0), (BLADE, 0.5), (BLADE, -0.4), (5.0, -1.4)]   # wide enough to read at game zoom
    for a in (10.0, 130.0, 250.0):
        t = math.radians(a)
        rad = np.array([math.sin(t), 0.0, math.cos(t)])
        chd = np.array([math.cos(t), 0.0, -math.sin(t)])
        P = [np.array([0.0, -4.4, HUB_Z]) + rad * rr + chd * c for rr, c in shape]
        uv = sc.rect_uv(A.uv('blade'), [0.5 + c for _, c in shape], [1 - rr / BLADE for rr, _ in shape])
        B.poly('blades', np.array(P), uv, out=(0, -1, 0))
    B.set_frame()


def land():
    A = atlas()
    B = sc.Builder()
    ss.tube(B, A, 'turbine', 0, 0, sc.BASE, 0.0, 2.55, 2.4, 10, 'tower')
    ss.tube(B, A, 'turbine', 0, 0, 0.0, TOWER_TOP, 2.4, 1.35, 10, 'tower')
    ss.tube(B, A, 'turbine', 0, 0, TOWER_TOP, HUB_Z - 1.4, 1.35, 1.3, 10, 'tower')
    top(B, A)
    name = 'hz_impr_wind_turbine'
    ss.write_single(name, B, A, [('turbine', 'opaque', {}), ('blades', 'opaque', {'double_sided': True})],
                    notes='Land wind turbine: tower z -40..66 (radius 2.55 -> 1.35), nacelle 8 long at z 68, spinner, three '
                          'blades 28 long (tip top z 96); no ground disc, no hut. Home NE (4,4), scale 1.')
    ss.review_single(name, 'NE', ['tundra', 'grassland', 'plains', 'desert', 'lush', 'snow', 'rocky', 'salt_flats'],
                     centre='town', live='windmill_mod', live_scale=1.0, low_target_z=40.0)


def offshore():
    A = atlas()
    B = sc.Builder()
    ss.tube(B, A, 'turbine', 0, 0, -30.0, -1.0, 2.7, 2.7, 10, 'pile')
    ss.tube(B, A, 'turbine', 0, 0, -1.0, 8.0, 2.8, 2.8, 10, 'yellow')
    # deck: a small octagonal platform at z 8 (top + rim), the tower stands on it
    ss.tube(B, A, 'turbine', 0, 0, 7.4, 8.0, 4.6, 4.6, 8, 'dark', cap=True, cap_cell='deck')
    ss.box3(B, A, 'turbine', (0.0, -3.15, 3.3), (1.4, 0.5, 8.6), 'yellow', faces='sewt')       # boat ladder
    ss.tube(B, A, 'turbine', 0, 0, 8.0, TOWER_TOP, 2.2, 1.35, 10, 'tower')
    ss.tube(B, A, 'turbine', 0, 0, TOWER_TOP, HUB_Z - 1.4, 1.35, 1.3, 10, 'tower')
    top(B, A)
    name = 'hz_impr_offshore_turbine'
    ss.write_single(name, B, A, [('turbine', 'opaque', {}), ('blades', 'opaque', {'double_sided': True})],
                    notes='Offshore wind turbine: monopile z -30..-1 (dark), yellow transition piece -1..8 with a boat '
                          'ladder, octagonal deck r 4.6 at z 8, tower 8..66, nacelle at z 68, blades 28. Origin = the water '
                          'surface. Home NE (4,4); scale 1 for the Offshore Wind Farm, about 0.8 for the Sea Mill.')
    ss.review_single(name, 'NE', ['coast', 'sea', 'coast_tropical', 'coast_polar', 'lake', 'ocean'],
                     centre='fishing_boats', live='windmill_mod', live_scale=1.0, hill=False)


if __name__ == '__main__':
    land()
    offshore()
