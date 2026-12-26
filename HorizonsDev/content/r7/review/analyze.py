# -*- coding: utf-8 -*-
"""Round-7 balance review: table, era sums, outliers, costs. Writes under HZ\\content\\r7\\review only."""
import os, sys, collections, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import *

live = load_live()
LB = live['buildings']
BON = dict(live['bonuses'])
BON.update(load_tr_bonuses())
NEW, TEXTS = load_staged()
NEWTYPES = set(r['type'] for r in NEW)
LIVETYPES = set(r['type'] for r in LB)
overlap = NEWTYPES & LIVETYPES


def era_of(r):
    t = r['tech']
    return TECH_ERA.get(t, '?')


def colmax(r):
    cs = [COSTCOL.get(t) for t in [r['tech']] + r['techtypes'] if t in COSTCOL]
    return max(cs) if cs else None


def is_earth(r):
    return (not r['mapcats']) or ('EARTH' in r['mapcats'])


for r in NEW:
    r['era'] = era_of(r)
    r['col'] = COSTCOL.get(r['tech'])
    r['colmax'] = colmax(r)
    r['earth'] = is_earth(r)


def live_ok(r):
    if r['type'] in NEWTYPES:
        return False
    if not r['cost'] or r['cost'] <= 0 or r['auto'] or r['special']:
        return False
    t = r['tech']
    if not t or t not in COSTCOL or t in DISABLED or t == 'TECH_DUMMY':
        return False
    if r['cls'] == 'TEAM':
        return False
    return True


LIVE = [r for r in LB if live_ok(r)]
for r in LIVE:
    r['era'] = era_of(r)
    r['col'] = COSTCOL.get(r['tech'])
    r['earth'] = is_earth(r)

# ------------------------------------------------------------------ 1. the table
with open(os.path.join(OUT, 'buildings_r7.tsv'), 'w', encoding='utf-8', newline='') as fo:
    fo.write('\t'.join(['batch', 'type', 'name', 'class', 'tech', 'era', 'cost_col', 'x_new', 'cost', 'house_cost',
                        'cost_ok', 'mapcats', 'obsolete', 'obsolete_col', 'effects', 'requirements']) + '\n')
    for r in NEW:
        hc = house_cost(r['col'], r['cls']) if r['col'] is not None and r['cls'] in ('REG', 'NW', 'WW') else ''
        r['house'] = hc
        ok = 'ok' if hc == r['cost'] else 'DIFF'
        fo.write('\t'.join(str(x) for x in [r['batch'], r['type'], r['name'], r['cls'], r['tech'], r['era'], r['col'],
                                             XNEW.get(r['tech']), r['cost'], hc, ok, ','.join(r['mapcats']),
                                             r['obsolete'], COSTCOL.get(r['obsolete'], ''), r['eff'], r['req']]) + '\n')

# ------------------------------------------------------------------ 2. era sums
KEYS = ['n', 'YieldChanges.F', 'YieldChanges.P', 'YieldChanges.C', 'CommerceChanges.gold', 'CommerceChanges.res',
        'CommerceChanges.cult', 'CommerceChanges.esp', 'YieldModifiers.F', 'YieldModifiers.P', 'YieldModifiers.C',
        'CommerceModifiers.gold', 'CommerceModifiers.res', 'CommerceModifiers.cult', 'CommerceModifiers.esp',
        'iHappiness', 'iHealth', 'iGreatPeopleRateChange', 'iGreatPeopleRateModifier', 'iTradeRoutes',
        'iTradeRouteModifier', 'iForeignTradeRouteModifier', 'SpecialistCounts', 'FreeSpecialistCounts',
        'iFreeSpecialist', 'iMaintenanceModifier', 'iMilitaryProductionModifier', 'iFoodKept',
        'YieldPerPopChanges.F', 'YieldPerPopChanges.P', 'YieldPerPopChanges.C', 'CommercePerPopChanges.res',
        'PM.CRIME', 'PM.DISEASE', 'PM.EDUCATION', 'PM.AIR_POLLUTION', 'PM.WATER_POLLUTION', 'PM.TOURISM',
        'PM.FLAMMABILITY', 'Prop.FLAMMABILITY', 'iDefense', 'iEspionageDefense']
ERA_LIST = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
            'NANOTECH', 'TRANSHUMAN', 'GALACTIC']


def sums(rows):
    s = collections.Counter()
    for r in rows:
        s['n'] += 1
        for k, v in r['f'].items():
            s[k] += v
    return s


allkeys = collections.Counter()
for r in NEW:
    for k in r['f']:
        allkeys[k] += 1
extra = [k for k, _ in allkeys.most_common() if k not in KEYS and not k.startswith('has.')]

lines = []
era_rows = {}
for era in ERA_LIST:
    for scope in ('EARTH', 'SPACE'):
        def sel(r):
            return r['era'] == era and (r['earth'] if scope == 'EARTH' else not r['earth'])
        nreg = [r for r in NEW if sel(r) and r['cls'] == 'REG']
        lreg = [r for r in LIVE if sel(r) and r['cls'] == 'REG']
        nww = [r for r in NEW if sel(r) and r['cls'] == 'WW']
        lww = [r for r in LIVE if sel(r) and r['cls'] == 'WW']
        nnw = [r for r in NEW if sel(r) and r['cls'] == 'NW']
        if not (nreg or nww or nnw):
            continue
        era_rows[(era, scope)] = (sums(nreg), sums(lreg), sums(nww), sums(lww), sums(nnw))
with open(os.path.join(OUT, 'era_table.tsv'), 'w', encoding='utf-8', newline='') as fo:
    hdr = ['era', 'scope', 'key', 'new_REG', 'live_REG', 'ratio_REG', 'new_WW', 'live_WW', 'ratio_WW', 'new_NW']
    fo.write('\t'.join(hdr) + '\n')
    for (era, scope), (a, b, c, d, e) in era_rows.items():
        for k in KEYS + extra:
            if not any(x.get(k) for x in (a, b, c, d, e)):
                continue
            if k not in KEYS and not (a.get(k) or c.get(k) or e.get(k)):
                continue
            def ratio(x, y):
                if not y:
                    return 'new' if x else ''
                return '%.2f' % (float(x) / y)
            fo.write('\t'.join(str(z) for z in [era, scope, k, round(a.get(k, 0), 2), round(b.get(k, 0), 2),
                                                 ratio(a.get(k, 0), b.get(k, 0)), round(c.get(k, 0), 2),
                                                 round(d.get(k, 0), 2), ratio(c.get(k, 0), d.get(k, 0)),
                                                 round(e.get(k, 0), 2)]) + '\n')

# ------------------------------------------------------------------ 3. outliers per building
IGN = set(['iAsset'])


def comparables(r, width):
    return [x for x in LIVE if x['cls'] == r['cls'] and x['col'] is not None and r['col'] is not None
            and abs(x['col'] - r['col']) <= width and x['earth'] == r['earth']]


out = []
for r in NEW:
    if r['col'] is None:
        out.append((99, r['type'], 'NO COLUMN for tech %s' % r['tech']))
        continue
    width = 2
    comp = comparables(r, width)
    while len(comp) < 8 and width < 8:
        width += 1
        comp = comparables(r, width)
    for k, v in r['f'].items():
        if k.startswith('has.') or not v:
            continue
        vals = [x['f'].get(k, 0) for x in comp]
        if v > 0:
            best = max(vals) if vals else 0
            holder = [x for x in comp if x['f'].get(k, 0) == best and best > 0]
        else:
            best = min(vals) if vals else 0
            holder = [x for x in comp if x['f'].get(k, 0) == best and best < 0]
        nhave = sum(1 for z in vals if z)
        if best == 0:
            out.append((abs(v), r['type'], '%s %s col %s: %s=%s, NONE of %d live %s within +-%d cols has it' %
                        (r['batch'], r['cls'], r['col'], k, v, len(comp), r['cls'], width)))
        elif abs(v) > 1.5 * abs(best) + 1e-9:
            out.append((abs(v) / abs(best), r['type'], '%s %s col %s: %s=%s vs live max %s (%s; %d of %d have it, +-%d cols)' %
                        (r['batch'], r['cls'], r['col'], k, v, best, holder[0]['type'] if holder else '', nhave,
                         len(comp), width)))
out.sort(key=lambda x: (-x[0]))
with open(os.path.join(OUT, 'outliers.txt'), 'w', encoding='utf-8') as fo:
    for s, t, msg in out:
        fo.write('%7.2f  %-45s %s\n' % (s, t, msg))

print('overlap with live:', len(overlap))
print('new', len(NEW), 'live comparables', len(LIVE))
print('extra keys', extra)
cnt = collections.Counter((r['batch'], r['cls']) for r in NEW)
print(sorted(cnt.items()))
