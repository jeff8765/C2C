"""Read only: edge columns / rows of the player's save copy (from _work_census/save_grid.json) and the row through the Sun."""
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, '..', '_work_census', 'save_grid.json')))
k0 = G['0,0']
print('fields of a plot:', k0)
codes = {}
try:
    import sys
    sys.path.insert(0, os.path.join(HERE, '..', '_work_census'))
except Exception:
    pass


def summary(cells):
    c = Counter()
    for p in cells:
        v = G['%d,%d' % p]
        c[tuple((k, str(v.get(k))) for k in ('pt', 'ter', 'feat', 'area', 'own') if k in v)] += 1
    return c.most_common(6)


W = H = 164
for name, cells in (('west col x=0', [(0, y) for y in range(H)]), ('east col x=163', [(163, y) for y in range(H)]),
                    ('south row y=0', [(x, 0) for x in range(W)]), ('north row y=163', [(x, 163) for x in range(W)])):
    print(name, summary(cells))
print('row y=56, x 0..30:')
for x in range(0, 31):
    v = G['%d,56' % x]
    print(x, {k: v[k] for k in v if k in ('pt', 'ter', 'feat', 'area')})
