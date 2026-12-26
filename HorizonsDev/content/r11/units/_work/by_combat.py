# -*- coding: utf-8 -*-
"""Dump generic live units per Combat class, sorted by column -> by_combat.txt"""
import collections, io, os
from common import U, T, num, L, generic, strength, HERE

g = collections.defaultdict(list)
for t, r in U.items():
    if generic(r):
        g[r.get('Combat') or '-'].append(r)
out = io.open(os.path.join(HERE, 'by_combat.txt'), 'w', encoding='utf-8')
print('generic', sum(len(v) for v in g.values()))
for c in sorted(g, key=lambda c: -len(g[c])):
    out.write('== %s (%d)\n' % (c, len(g[c])))
    for r in sorted(g[c], key=lambda r: (r['_col'] or 0)):
        ups = ','.join('%s(%s)' % (u.replace('UNIT_', ''), U[u]['_col'] if u in U else '?') for u in L(r, 'UnitUpgrades'))
        out.write('  x%-4s %-34s %-28s s%-4s c%-6s m%s %-16s %-6s %s -> %s\n' % (
            r['_col'], r['Type'][:34], r['_name'][:28], strength(r), r.get('iCost'), r.get('iMoves'),
            (r.get('DefaultUnitAI') or '').replace('UNITAI_', '')[:16], (r.get('Domain') or '').replace('DOMAIN_', '')[:6],
            ','.join(x.replace('MAPCATEGORY_', '')[:4] for x in L(r, 'MapCategoryTypes')), ups))
