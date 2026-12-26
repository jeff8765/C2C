# -*- coding: utf-8 -*-
"""Read-only probe: every UE slot's technology and its upgrade neighbours on the round-11 grid."""
import csv, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cols_ue as C  # noqa: E402
from common import U  # noqa: E402

R11 = os.path.join(HERE, '..', '..', '..', 'content', 'r11')
rows = [r for r in csv.DictReader(io.open(os.path.join(R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t')
        if r['batch'] == 'UE']
plan = dict((r['type'], r) for r in rows)
PREF = {'UNIT_HZ_SWARM_BUILDERS': 'TECH_HZ_SWARM_ROBOTICS', 'UNIT_HZ_SPACE_GUARD_CUTTER': 'TECH_HZ_SPACEPOWER_DOCTRINE',
        'UNIT_HZ_OUTER_PLANET_EXPEDITION_SHIP': 'TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS'}


def col(t):
    if t in plan:
        return C.newcol(plan[t]['tech'])
    return C.ucol_new(t)


for r in rows:
    t = r['type']
    frm = [x for x in r['upgrades_from'].split() if x != '-']
    to = [x for x in r['upgrades_to'].split() if x != '-']
    print('%s %-40s %-40s live x%s new x%s | from %s | to %s' % (
        r['slot'], t, r['tech'], r['tech_col'], C.newcol(r['tech']),
        ' '.join('%s@%s' % (x[5:], col(x)) for x in frm), ' '.join('%s@%s' % (x[5:], col(x)) for x in to)))
    if t in PREF:
        p = PREF[t]
        print('      prefers %s: plan11 %s  planx %s  grid %s' % (p, C.PLAN11.get(p), C.PLANX.get(p), C.GRID.get(p)))
for s, tg in (('UNIT_PLASMA_ARMOR', 'UNIT_STEALTH_ARMOR'), ('UNIT_STEALTH_ARMOR', 'UNIT_DREADNOUGHT'),
              ('UNIT_DROID_TANK', 'UNIT_DREADNOUGHT'), ('UNIT_FUTURE_ARMOR', 'UNIT_DREADNOUGHT')):
    print('merge-only %s@%s -> %s@%s' % (s, col(s), tg, col(tg)))
for x in ('UNIT_DEEPSPACE_INFANTRY', 'UNIT_HZ_SWARM_GUARDIAN', 'UNIT_HZ_ASSAULT_LANDER', 'UNIT_DIAMONDOID_TANK'):
    print(x, col(x) if x in U else 'not live')
print('missing from grid:', sorted(C.MISSING))
