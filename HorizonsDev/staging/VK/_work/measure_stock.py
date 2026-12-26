# -*- coding: ascii -*-
"""Per-shape bounds of the stock wonder models copied by r12-eng-skyline (research\\_work_skyline\\models), drawn
size = NIF units x fScale x CITY_BUILDING_SCALE 0.25. Separates shadow planes (flat shapes with a *shadow* texture)
from the building itself, because the paper's footprints include the planes. Read only.

    python -I measure_stock.py > measure_stock_out.txt
"""
import os
import sys

HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(HZ, 'art3d'))
import numpy as np  # noqa: E402
import nifkit  # noqa: E402

M = os.path.join(HZ, 'content', 'r12', 'research', '_work_skyline', 'models')
ROWS = [  # folder, nif, fScale, lot
    ('the_great_pyramid', 'Pyramid.nif', 3.03, '4x4'),
    ('stonehenge', 'Stonehenge.nif', 1.54, '3x3'),
    ('taj_mahal', 'TajMahal.nif', 1.5, '3x3'),
    ('hagia_sophia', 'HagiaSophia.nif', 1.5, '3x3'),
    ('statue_of_liberty', 'StatueofLiberty.nif', 2.2, '3x3'),
    ('the_hanging_gardens', 'BabylonGardens.nif', 1.66, '3x3'),
    ('terracotta_army', 'Xian.nif', 1.0, '3x3'),
    ('eiffel_tower', 'EiffelTower.nif', 1.5, '2x2'),
    ('angkor_wat', 'AngkorWat.nif', 1.25, '2x2'),
    ('the_kremlin', 'Kremlin.nif', 1.21, '2x2'),
    ('mausoleum_of_maussollos', 'Halicarnassus.nif', 1.65, '2x2'),
    ('pyramid_of_the_sun', 'sacrificial_pyramid.nif', 2.5, '2x2'),
    ('the_oracle', 'Oracle.nif', 2.43, '1x1'),
    ('the_parthenon', 'Parthenon.nif', 2.25, '1x2'),
    ('the_great_sphinx', 'Sphinx.nif', 1.3, '4x2'),
    ('temple_of_artemis', 'Temple_of_Artemis.nif', 1.7, '2x3'),
    ('notre_dame', 'NotreDame.nif', 1.86, '2x4'),
]
for folder, nif, sc, lot in ROWS:
    m = nifkit.load(os.path.join(M, folder, nif))
    k = sc * 0.25
    body = []
    print('%s (%s, fScale %.2f) -> drawn x %.3f' % (folder, lot, sc, k))
    for s in m['shapes']:
        v = np.asarray(s['v'], np.float64)
        if not len(v):
            continue
        lo, hi = v.min(0) * k, v.max(0) * k
        t = s['props']['textures'].get('base', (None,))[0]
        flat = (hi[2] - lo[2]) < 0.6
        shadow = flat or (t and 'shadow' in t.lower())
        if not shadow and not s.get('hidden'):
            body.append(v * k)
        print('   %-28s %-34s tris %4d  x %6.1f..%6.1f  y %6.1f..%6.1f  z %6.1f..%6.1f %s%s' % (
            s.get('name', '?')[:28], str(t)[:34], len(s['f']), lo[0], hi[0], lo[1], hi[1], lo[2], hi[2],
            'SHADOW/FLAT' if shadow else '', ' hidden' if s.get('hidden') else ''))
    if body:
        b = np.vstack(body)
        lo, hi = b.min(0), b.max(0)
        print('   BUILDING drawn size: %.1f x %.1f, z %.1f..%.1f (lot %s = %s units at 18 per lot unit)' % (
            hi[0] - lo[0], hi[1] - lo[1], lo[2], hi[2], lot, ' x '.join(str(int(c) * 18) for c in lot.split('x'))))
