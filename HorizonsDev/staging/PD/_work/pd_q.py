# -*- coding: utf-8 -*-
"""usage: python pd_q.py <regex on Type> [...]   -- prints compact info, who grants it for free, and who requires it"""
import sys, re
from pd_lib import *
pats = [re.compile(a) for a in sys.argv[1:]]
free_by = collections.defaultdict(list)
req_by = collections.defaultdict(list)
for r in rows:
    e = r['e']
    for tag in ('FreeBuilding', 'FreeAreaBuilding'):
        v = e.get(tag)
        if v:
            free_by[v].append(r['t'])
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
        el = e.el(tag)
        if el is not None:
            for c in M.kids(el):
                req_by[M.txt(c)].append((r['t'], tag, r['live']))
    el = e.el('PrereqAmountBuildings')
    if el is not None:
        for c in M.kids(el):
            req_by[M.kidtxt(c, 'BuildingType')].append((r['t'], 'amount x' + str(M.kidtxt(c, 'iNumBuildingNeeded')), r['live']))
for r in rows:
    if any(p.search(r['t']) for p in pats):
        sys.stdout.write(('LIVE ' if r['live'] else 'DEAD ') + '[' + r['src'] + '] ' + line(r, True))
        if free_by.get(r['t']):
            sys.stdout.write('     GRANTED FREE BY: %s\n' % ', '.join(free_by[r['t']]))
        rb = [x for x in req_by.get(r['t'], []) if x[2]]
        if rb:
            sys.stdout.write('     REQUIRED BY (live, %d): %s\n' % (len(rb), ', '.join('%s(%s)' % (a.replace('BUILDING_', ''), b.replace('Prereq', '').replace('Buildings', '')) for a, b, c in rb[:40])))
