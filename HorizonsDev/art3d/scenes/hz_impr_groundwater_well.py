# -*- coding: utf-8 -*-
"""Groundwater Well (IMPROVEMENT_GROUNDWATER_WELL) for the complementary place, home CW (-5, 0): r10-art-a,
2026-11-17 (decision 36: its stand-in OilWell.nif is an oil pump and misleads). A farm well head, compact
(27 x 22, 25 high): a steel borehole casing with a small green electric pump on it, a pipe up to a galvanised
water tank on four legs, a down-pipe to a long concrete stock trough with water in it. Every part that touches the
ground runs on down to z -40 (no pad, no plate).

    python scenes/hz_impr_groundwater_well.py        (writes art3d/out/r10/hz_impr_groundwater_well/)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402
import _r10_single_common as ss  # noqa: E402

NAME = 'hz_impr_groundwater_well'
TANK = (6.0, 4.0, 4.3, 10.0, 16.5)          # x, y, radius, bottom, top
CASING = (-4.0, 3.5)
TROUGH = (-2.0, -6.0, 15.0, 3.2, 2.0)       # x, y, length, width, height
SCALE = 1.35                                # the whole well, applied to the finished geometry (reads at game zoom; 27 wide)


def atlas():
    A = sc.Atlas(128)
    A.add('tank', 0, 0, 64, 64)
    A.add('roof', 64, 0, 32, 32)
    A.add('leg', 96, 0, 16, 32)
    A.add('pump', 64, 32, 32, 32)
    A.add('casing', 112, 0, 16, 32)
    A.add('pipe', 96, 32, 16, 32)
    A.add('concrete', 0, 64, 64, 32)
    A.add('water', 0, 96, 64, 32)

    def tank(U, V, iw, ih):
        col = sc.metal('#b9bfc4', 11, 0.06)(U, V, iw, ih)
        ribs = np.abs(((V * 9) % 1.0) - 0.5) < 0.09                    # corrugated rings
        col = sc.lay(col, sc.C('#8d949a'), ribs * 0.7)
        return sc.lay(col, sc.C('#5d646a'), (V > 0.9).astype(float))
    A.paint('tank', tank)
    A.paint('roof', sc.metal('#8f969c', 12, 0.08))
    A.paint('leg', sc.metal('#6f767c', 13, 0.06))
    A.paint('pump', lambda U, V, iw, ih: sc.lay(sc.metal('#3f7f4f', 14, 0.06)(U, V, iw, ih), sc.C('#2a3a2e'), sc.box(U, V, 0.15, 0.85, 0.4, 0.55)))
    A.paint('casing', sc.metal('#7a5a3e', 15, 0.12))
    A.paint('pipe', sc.metal('#9aa0a6', 16, 0.05))

    def concrete(U, V, iw, ih):
        col = sc.metal('#a8a49a', 17, 0.10)(U, V, iw, ih)
        return sc.lay(col, sc.C('#6b675e'), (V > 0.85).astype(float) * 0.6)  # damp foot

    def water(U, V, iw, ih):
        n = sc.noise(U, V, iw, ih, 5.0, 18) - 0.5
        col = sc.C('#2f6f8f')[None, None, :] * (1 + 0.25 * n[..., None])
        col = sc.lay(col, sc.C('#8fc3d6'), np.clip(n * 3 - 0.6, 0, 1) * 0.6)
        return sc.lay(col, sc.C('#b3afa5'), sc.border(U, V, iw, ih, 5.0))     # the trough's rim
    A.paint('concrete', concrete)
    A.paint('water', water)
    return A


def main():
    A = atlas()
    B = sc.Builder()
    tx, ty, tr, tb, tt = TANK
    for dx in (-1, 1):
        for dy in (-1, 1):
            sc.post(B, A, 'well', tx + dx * 3.1, ty + dy * 3.1, tb + 0.2, 0.75, 'leg')
    ss.tube(B, A, 'well', tx, ty, tb, tt, tr, tr, 12, 'tank')
    ss.tube(B, A, 'well', tx, ty, tb - 0.01, tb, tr * 0.2, tr, 12, 'roof')         # floor (seen from below only)
    ss.cone_up(B, A, 'well', tx, ty, tt, tt + 2.2, tr + 0.3, 12, 'roof')
    cx, cy = CASING
    ss.tube(B, A, 'well', cx, cy, sc.BASE, 2.4, 0.85, 0.85, 8, 'casing', cap=True, cap_cell='casing')
    ss.box3(B, A, 'well', (cx, cy, 3.6), (3.2, 2.2, 2.4), 'pump', faces='nsewt')
    ss.box3(B, A, 'well', (cx - 2.2, cy, 3.6), (1.2, 1.6, 1.6), 'pipe', faces='nsewt')  # motor end
    # rising main: pump -> up the tank's west leg -> into the tank
    ss.box3(B, A, 'well', ((cx + 1.6 + tx - tr + 0.4) / 2, cy, 3.6), (tx - tr + 0.4 - cx - 1.6, 0.6, 0.6), 'pipe', faces='nsewt')
    ss.tube(B, A, 'well', tx - tr + 0.4, cy, 3.3, 13.0, 0.32, 0.32, 6, 'pipe')
    # down-pipe from the tank to the trough's east end
    ex = TROUGH[0] + TROUGH[2] / 2 - 1.2
    ss.tube(B, A, 'well', ex, ty - tr + 0.3, 2.8, tb, 0.32, 0.32, 6, 'pipe')
    ss.box3(B, A, 'well', (ex, (ty - tr + 0.3 + TROUGH[1]) / 2, 2.9), (0.6, (ty - tr + 0.3) - TROUGH[1], 0.6), 'pipe', faces='nsewt')
    gx, gy, gl, gw, gh = TROUGH
    sc.block(B, A, 'well', gx, gy, gl, gw, gh, 'concrete', 'concrete', 'water')
    for part in B.P.values():
        part['v'] = [np.asarray(v) * SCALE for v in part['v']]
    ss.write_single(NAME, B, A, [('well', 'opaque', {})],
                    notes='Groundwater well (all x 1.35): tank r 5.8 on 4 legs (z 13.5-25.2), casing + green pump, rising main, down-pipe, '
                          'concrete trough 20 x 4.3 x 2.7 with water; legs, casing and trough walls run to z -54. '
                          'Home CW (-5,0), scale 1, no translate correction (the model is centred on its own origin).')
    ss.review_single(NAME, 'CW', ['grassland', 'plains', 'desert', 'lush', 'tundra', 'scrub', 'snow', 'marsh'],
                     centre=('crops', 'farm'), live='oilwell', live_scale=0.8, live_offset=(-49.5, -51.0), low_target_z=8.0)


if __name__ == '__main__':
    main()
