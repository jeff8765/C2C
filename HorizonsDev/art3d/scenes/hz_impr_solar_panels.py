# -*- coding: utf-8 -*-
"""A1 Solar Panels (IMPROVEMENT_SOLAR_PANELS, rung 1, Solar Power): fixed-tilt rows of bright blue polycrystalline
panels on low galvanised frames, facing south (toward the game camera). Three band pieces of 50 x 50, about 7 high:
four east-west rows per piece, two tables per row with a gap, four posts per table, ground showing between rows.
Also the geometry A4 (Colony Solar Array) re-uses with its own finish: see rows() and hz_impr_colony_solar_array.py.

    python scenes/hz_impr_solar_panels.py            (writes art3d/out/r10/hz_impr_solar_panels/)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402

NAME = 'hz_impr_solar_panels'

# geometry (world units; piece origin = its centre on the ground; +y north = away from the camera)
ROW_Y = (-21.75, -7.25, 7.25, 21.75)   # four rows, pitch 14.5 (about 50 deep, decision 36); ground shows between them
TABLE_X = (-13.25, 13.25)       # two tables per row, 23.5 long, 3 apart
TABLE_W, TABLE_L, TILT, ZL = 23.5, 7.6, 27.0, 3.0      # low edge 3 above the origin (flat plots vary +-2)


def atlas(face_fn, edge, back, post_c, extra=None):
    A = sc.Atlas(256)
    A.add('face', 0, 0, 248, 84)
    A.add('edge', 0, 88, 32, 16)
    A.add('back', 32, 88, 32, 16)
    A.add('post', 64, 88, 16, 32)
    A.paint('face', face_fn)
    A.paint('edge', sc.metal(edge, 1))
    A.paint('back', sc.metal(back, 2))
    A.paint('post', sc.metal(post_c, 3))
    if extra:
        extra(A)
    return A


def rows(B, A, pads=None, sides=4, xs=TABLE_X, w=TABLE_W, y0=0.0):
    """The rung-1 rows of one piece (or, with xs / w / y0, of the merged band). pads(B, A, x, y, d) is called under
    every post pair (A4's ballast sleds)."""
    import math
    t = math.radians(TILT)
    d = TABLE_L * math.cos(t)
    rise = TABLE_L * math.sin(t)
    for y in ROW_Y:
        y = y0 + y
        for x in xs:
            sc.panel(B, A, 'panels', (x, y), (1, 0), w, TABLE_L, TILT, ZL, 'face', 'edge', 'back')
            for px in (x - (w / 2 - 3.25), x + (w / 2 - 3.25)):
                yf, yb = y - d / 2 + 0.9, y + d / 2 - 0.9
                base = sc.BASE if pads is None else 0.6
                sc.post(B, A, 'panels', px, yf, ZL - 0.35 + rise * 0.9 / d, 0.8, 'post', base=base, sides=sides)
                sc.post(B, A, 'panels', px, yb, ZL + rise - 0.35 - rise * 0.9 / d, 0.8, 'post', base=base, sides=sides)
                if pads is not None:
                    pads(B, A, px, y, d)


def face_poly_blue(U, V, iw, ih):
    """6 x 2 portrait modules of 6 x 6 cells; polycrystalline blue with flake noise, silver module frames."""
    nx, ny = 36, 12
    cell = np.floor(U * nx) + 97 * np.floor(V * ny)
    base = sc.C('#2a5cb4')
    flake = sc.noise(U, V, iw, ih, 2.2, 5) - 0.5
    col = base[None, None, :] * (1 + 0.35 * flake[..., None] + 0.12 * (sc.h1(cell, 3)[..., None] - 0.5))
    col = col * (1 + 0.16 * (1 - V)[..., None])                         # sky reflection toward the top edge
    col = sc.lay(col, sc.C('#9db3d6'), 0.45 * sc.frame_lines(U, V, iw, ih, nx, ny, 0.6))
    col = sc.lay(col, sc.C('#c9ced4'), sc.frame_lines(U, V, iw, ih, 6, 2, 1.1))
    col = sc.lay(col, sc.C('#d4d8dc'), sc.border(U, V, iw, ih, 2.2))
    return np.clip(col, 0, 1)


def main():
    A = atlas(face_poly_blue, '#c3c8ce', '#d9dbd8', '#8f969c')
    pieces = {}
    for pc in sc.PIECES:
        B = sc.Builder()
        rows(B, A)
        pieces[pc] = B
    sc.write_type(NAME, pieces, A, [('panels', 'opaque', {})],
                  notes='A1: 4 rows x 2 tables per piece (23.5 x 7.6 at 27 degrees, low edge z 3.0, high 6.45), 4 posts '
                        'per table to z -40. Same three pieces at sw / s / se.')
    band(A)
    sc.review(NAME, ['desert', 'grassland', 'plains', 'lush', 'barren', 'rocky', 'tundra', 'salt_flats', 'dunes', 'marsh'])


def band(A, name=NAME, pads=None, sides=4, finish=None):
    """The merged band <name>_band.nif (tile coordinates): the same four rows, six tables per row spread evenly
    over x -85..85 (gaps 3), short supports (sc.BAND_BASE)."""
    xs, gap = sc.even(6, 25.8)
    old = sc.BASE
    sc.BASE = sc.BAND_BASE
    try:
        B = sc.Builder()
        rows(B, A, pads=pads, sides=sides, xs=xs, w=25.8, y0=sc.BAND_Y)
    finally:
        sc.BASE = old
    sc.write_band(name, B, [('panels', 'opaque', {})],
                  notes='band: 4 rows x 6 tables (25.8 x 7.6, gaps %.1f) across x -85..85, rows at y %s, supports to z %g' % (
                      gap, ', '.join('%g' % (sc.BAND_Y + y) for y in ROW_Y), sc.BAND_BASE))
    sc.review_band(name, finish or ['desert', 'grassland', 'lush', 'barren', 'tundra'])


if __name__ == '__main__':
    main()
