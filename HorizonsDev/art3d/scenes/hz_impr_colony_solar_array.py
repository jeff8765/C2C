# -*- coding: utf-8 -*-
"""A4 Colony Solar Array (IMPROVEMENT_COLONY_SOLAR_ARRAY, Moon / Mars / Venus ground): rung 1's geometry
(hz_impr_solar_panels.rows) with a space finish - dark gunmetal cells (no Earth blue), wide gold-foil (polyimide
multilayer insulation) rims and undersides, dust-grey frames - standing on ballast sleds laid on the regolith
instead of posts driven into the soil. Three band pieces of 50 x 50.

    python scenes/hz_impr_colony_solar_array.py      (writes art3d/out/r10/hz_impr_colony_solar_array/)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402
import hz_impr_solar_panels as a1  # noqa: E402

NAME = 'hz_impr_colony_solar_array'


def gold_foil(U, V, iw, ih, seed=7):
    n1 = sc.noise(U, V, iw, ih, 3.0, seed) - 0.5
    n2 = sc.noise(U, V, iw, ih, 1.2, seed + 1) - 0.5
    crinkle = np.clip(0.5 + 1.6 * n1 + 0.9 * n2, 0, 1)
    return sc.lay(np.broadcast_to(sc.C('#a67a1e'), U.shape + (3,)).copy(), sc.C('#f0cf62'), crinkle)


def face_colony(U, V, iw, ih):
    """Dark gunmetal cells (36 x 12), a dust film toward the low edge, gold-foil rims top and bottom."""
    nx, ny = 36, 12
    n = sc.noise(U, V, iw, ih, 3.0, 17) - 0.5
    col = sc.C('#2c3036')[None, None, :] * (1 + 0.2 * n[..., None])
    col = sc.lay(col, sc.C('#8d8a82'), 0.28 * np.clip(V - 0.45, 0, 1) / 0.55)           # regolith dust settles low
    col = sc.lay(col, sc.C('#6c7078'), 0.5 * sc.frame_lines(U, V, iw, ih, nx, ny, 0.6))
    col = sc.lay(col, sc.C('#9a978f'), sc.frame_lines(U, V, iw, ih, 6, 1, 1.0))
    rim = ((V * ih) < 9) | ((V * ih) > ih - 9)
    col = sc.lay(col, gold_foil(U, V, iw, ih), rim.astype(float))
    return np.clip(col, 0, 1)


def sled(B, A, x, y, d):
    """A ballast sled under one post pair: a low dust-grey beam (1.8 wide, d + 1.2 long, 0.6 above the origin) whose
    sides run on down to BASE; its north end is not drawn (never seen from the game camera)."""
    x0, x1, y0, y1, zt = x - 0.9, x + 0.9, y - d / 2 - 0.6, y + d / 2 + 0.6, 0.6
    base = sc.BASE
    uv = sc.quad_uv(A.uv('pad'))
    B.poly('panels', np.array([[x0, y0, base], [x1, y0, base], [x1, y0, zt], [x0, y0, zt]]), uv, out=(0, -1, 0))
    B.poly('panels', np.array([[x1, y0, base], [x1, y1, base], [x1, y1, zt], [x1, y0, zt]]), uv, out=(1, 0, 0))
    B.poly('panels', np.array([[x0, y1, base], [x0, y0, base], [x0, y0, zt], [x0, y1, zt]]), uv, out=(-1, 0, 0))
    B.poly('panels', np.array([[x0, y0, zt], [x1, y0, zt], [x1, y1, zt], [x0, y1, zt]]), uv, out=(0, 0, 1))


def main():
    def extra(A):
        A.add('pad', 84, 88, 32, 32)
        A.paint('pad', sc.metal('#a19d94', 9, 0.10))
    A = a1.atlas(face_colony, '#b9b6ae', '#c49a35', '#a7a39a', extra)
    A.paint('back', lambda U, V, iw, ih: gold_foil(U, V, iw, ih, 23))
    A.paint('edge', lambda U, V, iw, ih: gold_foil(U, V, iw, ih, 29))
    pieces = {}
    for pc in sc.PIECES:
        B = sc.Builder()
        a1.rows(B, A, pads=sled, sides=3)
        pieces[pc] = B
    sc.write_type(NAME, pieces, A, [('panels', 'opaque', {})],
                  notes='A4: A1 geometry (4 rows x 2 tables, 27 degrees, z 3.0-6.45) on 12 ballast sleds per piece '
                        '(posts stand on the sleds at z 0.6; the sleds run down to z -40). Gold foil = edges, '
                        'underside and the face rims.')
    a1.band(A, NAME, pads=sled, sides=3, finish=['lunar_regolith', 'martian_desert', 'venus', 'green_moon'])
    sc.review(NAME, ['lunar_regolith', 'lunar_highland', 'lunar_mare', 'martian_desert', 'martian_plains', 'martian_barren',
                     'green_mars', 'green_moon', 'venus'], centre='mine', west=None, east=None)


if __name__ == '__main__':
    main()
