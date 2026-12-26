# -*- coding: utf-8 -*-
"""A2 Photovoltaic Park (IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK, rung 2, Renewable Energy): single-axis tracker rows.
The rows run north-south (the real layout of a horizontal single-axis tracker) and the panels are turned 30 degrees
toward the east (the morning position), so from the game camera they read as long receding stripes - the
silhouette rung 1's east-west rows do not have. Deep navy monocrystalline cells with white corner gaps, silver
frames, one centre pile per 6 units. One white inverter / transformer hut in the south-east piece.
Three band pieces of 55 x 52, about 8 high.

    python scenes/hz_impr_photovoltaic_park.py       (writes art3d/out/r10/hz_impr_photovoltaic_park/)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402

NAME = 'hz_impr_photovoltaic_park'
ROW_X = (-22.0, -11.0, 0.0, 11.0, 22.0)     # five north-south rows, 11 apart: 5 of ground between rows
SEG_Y = (-13.0, 13.0)                         # two tracker segments per row, 25 long, 1 apart (about 52 deep)
SEG_W, PANEL_L, TURN, AXIS_Z = 25.0, 6.4, 30.0, 5.6
HUT = (21.5, -17.0, 8.0, 7.0, 6.2)            # x, y, size x, size y, wall height (south-east piece, replaces a segment)


def face_mono_navy(U, V, iw, ih):
    """13 modules along the tracker (U), each 6 x 12 monocrystalline cells with the white diamond gaps at the cell
    corners that mark mono cells; silver module frames."""
    nx, ny = 78, 12
    fu = (U * nx) % 1.0
    fv = (V * ny) % 1.0
    corner = np.clip(0.22 - (np.minimum(fu, 1 - fu) + np.minimum(fv, 1 - fv)), 0, 1) / 0.22
    base = sc.C('#1e3270')
    n = sc.noise(U, V, iw, ih, 5.0, 11) - 0.5
    col = base[None, None, :] * (1 + 0.15 * n[..., None]) * (1 + 0.2 * (1 - V)[..., None])
    col = sc.lay(col, sc.C('#c8d0dc'), np.clip(corner * 1.6, 0, 1) * 0.8)
    col = sc.lay(col, sc.C('#4c5f8f'), 0.35 * sc.frame_lines(U, V, iw, ih, nx, ny, 0.5))
    col = sc.lay(col, sc.C('#c4cad1'), sc.frame_lines(U, V, iw, ih, 13, 1, 1.0))
    col = sc.lay(col, sc.C('#d0d5da'), sc.border(U, V, iw, ih, 2.0))
    return np.clip(col, 0, 1)


def hut_wall(door):
    def fn(U, V, iw, ih):
        col = sc.metal('#e4e2da', 21, 0.04)(U, V, iw, ih)
        ribs = np.abs(((U * 14) % 1.0) - 0.5) < 0.08
        col = sc.lay(col, sc.C('#c9c7bf'), ribs * 0.6)
        if door:
            col = sc.lay(col, sc.C('#3b4048'), sc.box(U, V, 0.18, 0.40, 0.25, 1.0))
            col = sc.lay(col, sc.C('#e2b23a'), sc.box(U, V, 0.58, 0.72, 0.30, 0.42))      # warning sign
            col = sc.lay(col, sc.C('#5a6068'), sc.box(U, V, 0.58, 0.86, 0.55, 0.80))      # louvre
        else:
            col = sc.lay(col, sc.C('#5a6068'), sc.box(U, V, 0.15, 0.85, 0.35, 0.60))
        col = sc.lay(col, sc.C('#6e6a60'), (V > 0.93).astype(float))                    # dirty foot
        return col
    return fn


def main():
    A = sc.Atlas(256)
    A.add('face', 0, 0, 248, 84)
    A.add('edge', 0, 88, 32, 16)
    A.add('back', 32, 88, 32, 16)
    A.add('post', 64, 88, 16, 32)
    A.add('hut_front', 84, 88, 64, 48)
    A.add('hut_side', 152, 88, 64, 48)
    A.add('hut_roof', 220, 88, 32, 32)
    A.paint('face', face_mono_navy)
    A.paint('edge', sc.metal('#c0c5cb', 1))
    A.paint('back', sc.metal('#cfd2d0', 2))
    A.paint('post', sc.metal('#8c9399', 3))
    A.paint('hut_front', hut_wall(True))
    A.paint('hut_side', hut_wall(False))
    A.paint('hut_roof', sc.metal('#a7aaa8', 4, 0.08))
    zl = AXIS_Z - PANEL_L / 2 * math.sin(math.radians(TURN))
    pieces = {}
    for pc in sc.PIECES:
        B = sc.Builder()
        for x in ROW_X:
            for y in SEG_Y:
                if pc == 'se' and x == ROW_X[-1] and y < 0:
                    continue                                    # the hut stands here
                sc.panel(B, A, 'panels', (x, y), (0, 1), SEG_W, PANEL_L, TURN, zl, 'face', 'edge', 'back', facing=(1, 0))
                for py in (y - 8.0, y + 8.0):
                    sc.post(B, A, 'panels', x, py, AXIS_Z - 0.3, 0.8, 'post')
        if pc == 'se':
            hx, hy, sx, sy, hz = HUT
            sc.block(B, A, 'panels', hx, hy, sx, sy, hz, 'hut_front', 'hut_side', 'hut_roof', roof=0.9)
        pieces[pc] = B
    sc.write_type(NAME, pieces, A, [('panels', 'opaque', {})],
                  notes='A2: 5 north-south rows x 2 tracker segments (25 x 6.4, turned 30 degrees east, axis z 5.6: '
                        'edges at z %.2f / %.2f), 2 piles per segment to z -40; the south-east piece has the inverter '
                        'hut (8 x 7, 6.2 high + 0.9 roof pitch) in place of one segment.' % (zl, zl + PANEL_L * math.sin(math.radians(TURN))))
    band(A, zl)
    sc.review(NAME, ['grassland', 'desert', 'plains', 'lush', 'barren', 'rocky', 'tundra', 'salt_flats', 'scrub', 'muddy'])


def band(A, zl):
    """Merged band: 15 north-south rows 11.5 apart across x -80.5..80.5, two 25-long segments each, ONE inverter hut
    (front of the easternmost row), short piles (sc.BAND_BASE)."""
    old = sc.BASE
    sc.BASE = sc.BAND_BASE
    try:
        B = sc.Builder()
        xs = [-80.5 + 11.5 * k for k in range(15)]
        for x in xs:
            for y in SEG_Y:
                y = sc.BAND_Y + y
                if x == xs[-1] and y < sc.BAND_Y:
                    continue
                sc.panel(B, A, 'panels', (x, y), (0, 1), SEG_W, PANEL_L, TURN, zl, 'face', 'edge', 'back', facing=(1, 0))
                for py in (y - 8.0, y + 8.0):
                    sc.post(B, A, 'panels', x, py, AXIS_Z - 0.3, 0.8, 'post')
        hx, hy, sx, sy, hz = HUT
        sc.block(B, A, 'panels', xs[-1] - 0.5, sc.BAND_Y + hy, sx, sy, hz, 'hut_front', 'hut_side', 'hut_roof', roof=0.9)
    finally:
        sc.BASE = old
    sc.write_band(NAME, B, [('panels', 'opaque', {})],
                  notes='band: 15 N-S tracker rows (x -80.5..80.5, 11.5 apart) x 2 segments, one inverter hut; piles to z %g' % sc.BAND_BASE)
    sc.review_band(NAME, ['grassland', 'desert', 'lush', 'barren', 'tundra'])


if __name__ == '__main__':
    main()
