"""Print a live neighbour (same class, same live column, else the nearest column) next to each staged item.
python -B neigh.py <staging folder>      (reads the value tool's caches only; writes nothing)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools'))
sys.path.insert(0, TOOLS)
import value_r17 as V  # noqa: E402

folder = os.path.abspath(sys.argv[1])
mine, g = V.evaluate([folder])
g2, rows, base = V.live()
live = [r for r in rows if r['cls'] in ('ordinary', 'national wonder', 'world wonder') and r.get('per1000') and r['x'] >= 0
        and r['icost'] > 0 and not r['type'].startswith('BUILDING_HZ_') is None]
for r in mine:
    cands = [o for o in rows if o['cls'] == r['cls'] and o.get('per1000') and o['icost'] > 0 and o['x'] >= 0
             and '_CULTURE_' not in o['type']]
    best = None
    for d in range(0, 6):
        near = [o for o in cands if abs(o['x'] - r['x']) == d]
        if near:
            best = min(near, key=lambda o: abs(o['per1000'] - r['per1000']))
            break
    nb = '-' if best is None else '%s (col %d, %s, %.2f per 1000)' % (best['type'], best['x'], best.get('origin', '?'),
                                                                       best['per1000'])
    print('%-44s col %3d %-15s %6.2f per 1000 | live neighbour %s' % (r['type'], r['x'], V.CLS_SHORT[r['cls']],
                                                                      r['per1000'], nb))
