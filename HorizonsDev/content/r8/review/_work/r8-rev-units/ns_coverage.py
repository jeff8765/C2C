# -*- coding: utf-8 -*-
"""Reviewer check: which live units are space craft (by map category / combat) and whether NS covers them."""
import csv, os, re, io, sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
T = os.path.join(HZ, 'content', 'r8', 'research', 'r8-res-units', 'units_r8.tsv')
NS = os.path.join(HZ, 'staging', 'NS', 'subcombats_NS.tsv')

ns = {}
for row in csv.reader(io.open(NS, encoding='utf-8'), delimiter='\t'):
    if row and row[0] in ('unit', 'skip'):
        ns[row[1]] = (row[0], row[3])

SPACE = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN',
         'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_GALACTIC', 'MAPCATEGORY_TRANSTELLAR'}
rows = list(csv.DictReader(io.open(T, encoding='utf-8'), delimiter='\t'))
print('rows', len(rows))
seen = set()
for r in rows:
    cats = set((r['cats'] or '').replace(',', ' ').split())
    combat = r['Combat'] or ''
    spacey = bool(cats & SPACE) or 'SPACE' in combat
    if not spacey:
        continue
    if r['kind'] not in ('general', 'pack'):
        continue
    seen.add(r['Type'])
    tag = ns.get(r['Type'], ('MISSING', ''))
    print('%-8s %-36s %-26s %-28s %-14s %-10s x%-4s s%-4s %s | %s' % (
        tag[0], r['Type'], r['name'][:26], combat, r['Domain'], r['status'], r['x'], r['str'], r['AI'], ','.join(sorted(c.replace('MAPCATEGORY_', '') for c in cats))))
print('--- NS rows not in the space list')
for t in ns:
    if t not in seen:
        print(t, ns[t])
