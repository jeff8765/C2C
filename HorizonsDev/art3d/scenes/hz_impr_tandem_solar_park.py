# -*- coding: utf-8 -*-
"""A3 Tandem-Cell Solar Park (IMPROVEMENT_HZ_TANDEM_SOLAR_PARK, rung 3, Plastic Electronics): dense rows of dark
violet bifacial tandem modules (perovskite-on-silicon cells look dark blue-violet), frameless glass with light cell
gaps, raised high (low edge 4.4) and steep (35 degrees) so that the ground still shows UNDER the rows and between
them; five east-west rows per piece (rung 1 has four). Two white battery-storage containers: one at the west end of
the south-west piece's front row, one at the east end of the south-east piece's. Three band pieces of 58 x 51.

    python scenes/hz_impr_tandem_solar_park.py       (writes art3d/out/r10/hz_impr_tandem_solar_park/)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402

NAME = 'hz_impr_tandem_solar_park'
ROW_Y = (-23.0, -11.5, 0.0, 11.5, 23.0)    # five rows, pitch 11.5 (about 51 deep)
TABLE_X = (-14.5, 14.5)                   # two tables per row, 27.6 long, 1.4 apart
TABLE_W, TABLE_L, TILT, ZL = 27.6, 5.6, 35.0, 4.4
BATTERY = (21.5, -23.0, 13.0, 6.0, 6.5)   # |x|, y, size x, size y, height (west end in sw, east end in se)


def face_tandem(U, V, iw, ih):
    """Dark violet tandem cells, 60 x 12 over the table, light gaps between cells (frameless bifacial glass),
    a faint blue-violet sheen toward the top; thin silver rails top and bottom so each row reads on dark ground."""
    nx, ny = 60, 12
    n = sc.noise(U, V, iw, ih, 4.0, 31) - 0.5
    col = sc.C('#2b1d60')[None, None, :] * (1 + 0.18 * n[..., None])
    col = sc.lay(col, sc.C('#5b4aa8'), 0.35 * (1 - V) ** 2)
    col = sc.lay(col, sc.C('#9d98c0'), 0.28 * sc.frame_lines(U, V, iw, ih, nx, ny, 0.55))
    col = sc.lay(col, sc.C('#8f8cae'), 0.45 * sc.frame_lines(U, V, iw, ih, 10, 1, 0.8))
    rail = ((V * ih) < 2.5) | ((V * ih) > ih - 2.5)
    col = sc.lay(col, sc.C('#d6d8de'), rail.astype(float))
    return np.clip(col, 0, 1)


def battery_wall(kind):
    def fn(U, V, iw, ih):
        col = sc.metal('#ecebe6', 41, 0.03)(U, V, iw, ih)
        ribs = np.abs(((U * 22) % 1.0) - 0.5) < 0.07
        col = sc.lay(col, sc.C('#d2d1cb'), ribs * 0.7)
        if kind == 'front':           # three cabinet doors with vents, a teal stripe
            for k in range(3):
                u0 = 0.06 + k * 0.32
                col = sc.lay(col, sc.C('#555b63'), sc.box(U, V, u0 + 0.04, u0 + 0.24, 0.30, 0.52))
                col = sc.lay(col, sc.C('#c4c5c0'), 0.5 * sc.box(U, V, u0, u0 + 0.28, 0.16, 0.92) * (np.abs(U - (u0 + 0.28)) < 0.006))
            col = sc.lay(col, sc.C('#1f8a8a'), sc.box(U, V, 0.0, 1.0, 0.08, 0.15))
        else:                          # HVAC unit on the end wall
            col = sc.lay(col, sc.C('#5a6068'), sc.box(U, V, 0.2, 0.8, 0.25, 0.65))
            col = sc.lay(col, sc.C('#1f8a8a'), sc.box(U, V, 0.0, 1.0, 0.08, 0.15))
        col = sc.lay(col, sc.C('#77746c'), (V > 0.94).astype(float))
        return col
    return fn


def main():
    A = sc.Atlas(256)
    A.add('face', 0, 0, 248, 56)
    A.add('edge', 0, 60, 32, 16)
    A.add('back', 32, 60, 32, 16)
    A.add('post', 64, 60, 16, 32)
    A.add('bat_front', 84, 60, 96, 48)
    A.add('bat_side', 184, 60, 48, 48)
    A.add('bat_top', 0, 112, 64, 32)
    A.paint('face', face_tandem)
    A.paint('edge', sc.metal('#c9ccd3', 1))
    A.paint('back', sc.metal('#3e3560', 2))         # bifacial: the back is cells too
    A.paint('post', sc.metal('#8c9399', 3))
    A.paint('bat_front', battery_wall('front'))
    A.paint('bat_side', battery_wall('side'))
    A.paint('bat_top', sc.metal('#d9d8d2', 4, 0.05))
    t = math.radians(TILT)
    d = TABLE_L * math.cos(t)
    rise = TABLE_L * math.sin(t)
    pieces = {}
    for pc in sc.PIECES:
        B = sc.Builder()
        for y in ROW_Y:
            for x in TABLE_X:
                if y == ROW_Y[0] and ((pc == 'sw' and x < 0) or (pc == 'se' and x > 0)):
                    continue                                      # battery container stands here
                sc.panel(B, A, 'panels', (x, y), (1, 0), TABLE_W, TABLE_L, TILT, ZL, 'face', 'edge', 'back')
                for px in (x - 9.0, x + 9.0):
                    sc.post(B, A, 'panels', px, y - d / 2 + 0.8, ZL - 0.35 + rise * 0.8 / d, 0.9, 'post', sides=3)
                    sc.post(B, A, 'panels', px, y + d / 2 - 0.8, ZL + rise - 0.35 - rise * 0.8 / d, 0.9, 'post', sides=3)
        if pc in ('sw', 'se'):
            bx, by, sx, sy, hz = BATTERY
            bx = -bx if pc == 'sw' else bx
            sc.block(B, A, 'panels', bx, by, sx, sy, hz, 'bat_front', 'bat_side', 'bat_top')
        pieces[pc] = B
    Bb, gap = band(A, d, rise)
    sc.write_type(NAME, pieces, A, [('panels', 'opaque', {})],
                  notes='A3: 5 rows (pitch 11.5) x 2 tables (27.6 x 5.6 at 35 degrees, low edge z 4.4, high %.2f), '
                        '4 triangular posts per table to z -40; battery containers 13 x 6 x 6.5 at the outer end of the '
                        'front row of sw and se.' % (ZL + rise))
    band_write(Bb, gap)
    sc.review(NAME, ['grassland', 'desert', 'lush', 'barren', 'rocky', 'plains', 'tundra', 'salt_flats', 'jagged', 'marsh'])


def band(A, d, rise):
    """Merged band: the five rows with six tables each across x -85..85; the two battery containers stay (the
    rung's look), at both ends of the front row in place of its end tables; short supports (sc.BAND_BASE)."""
    xs, gap = sc.even(6, 27.0)
    old = sc.BASE
    sc.BASE = sc.BAND_BASE
    try:
        B = sc.Builder()
        for y in ROW_Y:
            y = sc.BAND_Y + y
            for i, x in enumerate(xs):
                if y == sc.BAND_Y + ROW_Y[0] and i in (0, len(xs) - 1):
                    continue
                sc.panel(B, A, 'panels', (x, y), (1, 0), 27.0, TABLE_L, TILT, ZL, 'face', 'edge', 'back')
                for px in (x - 9.0, x + 9.0):
                    sc.post(B, A, 'panels', px, y - d / 2 + 0.8, ZL - 0.35 + rise * 0.8 / d, 0.9, 'post', sides=3)
                    sc.post(B, A, 'panels', px, y + d / 2 - 0.8, ZL + rise - 0.35 - rise * 0.8 / d, 0.9, 'post', sides=3)
        bx, by, sx, sy, hz = BATTERY
        for x in (xs[0], xs[-1]):
            sc.block(B, A, 'panels', x, sc.BAND_Y + by, sx, sy, hz, 'bat_front', 'bat_side', 'bat_top')
    finally:
        sc.BASE = old
    return B, gap


def band_write(B, gap):
    sc.write_band(NAME, B, [('panels', 'opaque', {})],
                  notes='band: 5 rows x 6 tables (27.0 wide, gaps %.1f) across x -85..85, two battery containers; posts to z %g' % (gap, sc.BAND_BASE))
    sc.review_band(NAME, ['grassland', 'desert', 'lush', 'barren', 'tundra'])


if __name__ == '__main__':
    main()
