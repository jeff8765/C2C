# -*- coding: utf-8 -*-
"""A5 Rectenna Field (IMPROVEMENT_HZ_RECTENNA_FIELD): the receiving antenna of space-based solar power - rows of
open wire-mesh screens tilted up toward the satellite, each screen a grid of small dipoles with their rectifier
diodes, held high (6.6 to 13) on thin posts so that the crop under them gets light and shows through. The mesh is
ALPHA-CUTOUT (hard edge at 128) and two-sided; its texture's smaller mip levels keep the wire coverage as a dither
(save_cutout), so the screens stay a see-through stipple at every zoom instead of vanishing.
Three band pieces of 55 x 42, 13 high.

    python scenes/hz_impr_rectenna_field.py          (writes art3d/out/r10/hz_impr_rectenna_field/)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import _r10_solar_common as sc  # noqa: E402

NAME = 'hz_impr_rectenna_field'
ROW_Y = (-13.0, 0.0, 13.0)
SCREEN_X = (-14.5, 14.5)
SCREEN_W, SCREEN_L, TILT, ZL = 26.0, 9.0, 45.0, 6.6


def mesh_rgba(U, V, iw, ih):
    """Wire grid (pitch ~6 texels, wires 1.6 wide), a dipole bar with a dark diode in every second cell, a solid
    dark-aluminium frame 3 texels wide and two cross-beams; alpha 1 on metal, 0 in the holes."""
    x = U * iw
    y = V * ih
    p = 6.1
    gx = np.abs((x % p) - p / 2)
    gy = np.abs((y % p) - p / 2)
    wire = np.clip(1.6 / 2 + 0.5 - np.minimum(p / 2 - gx, p / 2 - gy), 0, 1)
    cx = np.floor(x / p)
    cy = np.floor(y / p)
    fx = (x % p) / p
    fy = (y % p) / p
    dip = ((cx + cy) % 2 == 0) & (np.abs(fy - 0.5) < 0.11) & (np.abs(fx - 0.5) < 0.36)
    diode = dip & (np.abs(fx - 0.5) < 0.1)
    frame = sc.border(U, V, iw, ih, 3.0)
    beam = (np.abs(U - 1 / 3) * iw < 1.2) | (np.abs(U - 2 / 3) * iw < 1.2)
    a = np.clip(wire + dip + frame + beam, 0, 1)
    a = (a > 0.5).astype(float)
    col = np.broadcast_to(sc.C('#cfd5dc'), U.shape + (3,)).copy()
    col = sc.lay(col, sc.C('#c7ccd2'), 0.5 * (sc.noise(U, V, iw, ih, 8.0, 3) > 0.5))
    col = sc.lay(col, sc.C('#59606b'), np.clip(frame + beam, 0, 1))
    col = sc.lay(col, sc.C('#2a2d33'), diode.astype(float))
    return np.concatenate([col, a[..., None]], -1)


def main():
    A = sc.Atlas(256)
    A.add('mesh', 0, 0, 256, 96, pad=0)
    A.add('post', 0, 100, 16, 32)
    A.paint('mesh', mesh_rgba)
    A.paint('post', sc.metal('#9aa1a8', 3))
    t = math.radians(TILT)
    d = SCREEN_L * math.cos(t)
    rise = SCREEN_L * math.sin(t)
    pieces = {}
    for pc in sc.PIECES:
        B = sc.Builder()
        for y in ROW_Y:
            for x in SCREEN_X:
                y0, y1 = y - d / 2, y + d / 2
                pts = np.array([[x - SCREEN_W / 2, y0, ZL], [x + SCREEN_W / 2, y0, ZL],
                                [x + SCREEN_W / 2, y1, ZL + rise], [x - SCREEN_W / 2, y1, ZL + rise]])
                B.poly('mesh', pts, sc.quad_uv(A.uv('mesh')), out=(0, -math.sin(t), math.cos(t)))
                for px in (x - 10.5, x, x + 10.5):
                    sc.post(B, A, 'posts', px, y0 + 0.4, ZL + rise * 0.4 / d, 0.55, 'post')
                    sc.post(B, A, 'posts', px, y1 - 0.4, ZL + rise - rise * 0.4 / d, 0.55, 'post')
        pieces[pc] = B
    sc.write_type(NAME, pieces, A, [('posts', 'opaque', {}), ('mesh', 'cutout', {'double_sided': True})],
                  notes='A5: 3 rows x 2 mesh screens (26 x 9 at 45 degrees, z %.1f-%.1f), one two-sided cutout quad each; '
                        '6 posts per screen (0.55 wide) to z -40. Texture DXT5, level 0 = hard 0 / 1 alpha, smaller levels '
                        'dithered at the averaged coverage.' % (ZL, ZL + rise))
    band(A)
    sc.review(NAME, ['grassland', 'plains', 'lush', 'desert', 'tundra', 'ice', 'salt_flats', 'lunar_regolith', 'martian_desert', 'muddy'],
              centre=('crops', 'farm'), west=('crops', 'vfarm'), east='mine')


def band(A):
    """Merged band: three rows (y BAND_Y -14 / 0 / +14) of six mesh screens across x -85..85, short posts."""
    xs, gap = sc.even(6, 25.8)
    t = math.radians(TILT)
    d = SCREEN_L * math.cos(t)
    rise = SCREEN_L * math.sin(t)
    old = sc.BASE
    sc.BASE = sc.BAND_BASE
    try:
        B = sc.Builder()
        for y in (-14.0, 0.0, 14.0):
            y = sc.BAND_Y + y
            for x in xs:
                y0, y1 = y - d / 2, y + d / 2
                pts = np.array([[x - 12.9, y0, ZL], [x + 12.9, y0, ZL], [x + 12.9, y1, ZL + rise], [x - 12.9, y1, ZL + rise]])
                B.poly('mesh', pts, sc.quad_uv(A.uv('mesh')), out=(0, -math.sin(t), math.cos(t)))
                for px in (x - 10.4, x, x + 10.4):
                    sc.post(B, A, 'posts', px, y0 + 0.4, ZL + rise * 0.4 / d, 0.55, 'post')
                    sc.post(B, A, 'posts', px, y1 - 0.4, ZL + rise - rise * 0.4 / d, 0.55, 'post')
    finally:
        sc.BASE = old
    sc.write_band(NAME, B, [('posts', 'opaque', {}), ('mesh', 'cutout', {'double_sided': True})],
                  notes='band: 3 rows x 6 screens (25.8 x 9, gaps %.1f) across x -85..85; posts to z %g' % (gap, sc.BAND_BASE))
    sc.review_band(NAME, ['grassland', 'plains', 'lush', 'lunar_regolith', 'ice'], centre=('crops', 'farm'))


if __name__ == '__main__':
    main()
