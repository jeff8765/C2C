# -*- coding: utf-8 -*-
"""Round-7 review: costs, obsolescence, requirement chains, bonuses, unlocks, capstones, free things, per-citizen tags,
wonder-vs-ordinary score. Output: checks.txt (read-only on everything else)."""
import os, sys, re, glob, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import *

live = load_live()
BON = dict(live['bonuses'])
TRB = load_tr_bonuses()
BON.update(TRB)
NEW, TEXTS = load_staged()
NEWBY = dict((r['type'], r) for r in NEW)
LIVEBY = dict((r['type'], r) for r in live['buildings'])
for r in NEW + live['buildings']:
    r['col'] = COSTCOL.get(r['tech'])
    r['era'] = TECH_ERA.get(r['tech'], '?')
    r['earth'] = (not r['mapcats']) or ('EARTH' in r['mapcats'])
O = []


def P(s=''):
    O.append(s)


def colstr(t):
    return '%s(c%s,x%s)' % (t.replace('TECH_', ''), COSTCOL.get(t), XNEW.get(t))


# ------------------------------------------------------------------ costs
P('=== COSTS (house table at the PrereqTech cost_col; x1 / NW x2 / WW x6)')
for r in NEW:
    hc = house_cost(r['col'], r['cls']) if r['col'] is not None else None
    cm = [COSTCOL.get(t) for t in [r['tech']] + r['techtypes'] if t in COSTCOL]
    hcmax = house_cost(max(cm), r['cls']) if cm else None
    if r['cost'] != hc:
        P('  %s %s %s %s: cost %s, table %s (earth=%s, hurry %s)' % (r['batch'], r['cls'], r['type'], colstr(r['tech']),
                                                                       r['cost'], hc, r['earth'], r['hurry']))
    elif hcmax != hc:
        P('  %s %s %s: TechTypes %s raise the gate to column %s (table there %s, cost %s)' % (
            r['batch'], r['cls'], r['type'], r['techtypes'], max(cm), hcmax, r['cost']))
    if not r['earth'] and r['hurry'] != 10000:
        P('  %s %s: space building with iHurryCostModifier %s' % (r['batch'], r['type'], r['hurry']))

# ------------------------------------------------------------------ obsolescence
P('')
P('=== OBSOLETE TECH vs building tech (x_new = woven grid column)')
for r in NEW:
    ob = r['obsolete']
    if not ob:
        continue
    bx, ox = XNEW.get(r['tech']), XNEW.get(ob)
    note = ''
    if ob in DISABLED:
        note = 'OBSOLETE TECH DISABLED (never obsoletes)'
    elif ox is None:
        note = 'OBSOLETE TECH UNKNOWN'
    elif bx is not None and ox <= bx:
        note = 'OBSOLETE AT OR BEFORE ITS OWN TECH'
    elif bx is not None and ox - bx <= 8:
        note = 'short life: %d columns' % (ox - bx)
    if note:
        P('  %s %s %s: tech %s obsolete %s -> %s' % (r['batch'], r['cls'], r['type'], colstr(r['tech']), colstr(ob), note))

# ------------------------------------------------------------------ requirement chains
P('')
P('=== BUILDING REQUIREMENTS (PrereqInCity / PrereqOr / PrereqAmount / ReplacementBuildings)')


def find(t):
    if t in NEWBY:
        return NEWBY[t], 'r7:' + NEWBY[t]['batch']
    if t in LIVEBY:
        return LIVEBY[t], 'live'
    return None, 'MISSING'


replaced_by = collections.defaultdict(list)
for r in NEW + live['buildings']:
    for x in r['replacement']:
        replaced_by[r['type']].append(x)

for r in NEW:
    items = [('incity', t) for t in r['incity']] + [('or', t) for t in r['orb']] + \
            [('amount', t) for t, n in r['amount']]
    ors_dead = []
    for kind, t in items:
        b, where = find(t)
        msgs = []
        if b is None:
            msgs.append('UNKNOWN building')
        else:
            if where.startswith('r7:') and b['batch'] != r['batch']:
                msgs.append('names ANOTHER round-7 batch (%s)' % b['batch'])
            if b['tech'] in DISABLED:
                msgs.append('its tech %s is DISABLED' % b['tech'])
            if b['col'] is not None and r['col'] is not None and b['col'] > r['col']:
                msgs.append('available only at column %s (this one %s)' % (b['col'], r['col']))
            if b['obsolete'] and XNEW.get(b['obsolete']) is not None and XNEW.get(r['tech']) is not None and \
                    XNEW[b['obsolete']] <= XNEW[r['tech']]:
                msgs.append('OBSOLETE (%s) before this building\'s tech' % b['obsolete'])
                if kind == 'or':
                    ors_dead.append(t)
            elif b['obsolete'] and kind in ('incity', 'amount'):
                if not r['obsolete'] or (XNEW.get(b['obsolete'], 999) < XNEW.get(r['obsolete'], 999)):
                    msgs.append('goes obsolete at %s (before this building%s)' % (
                        colstr(b['obsolete']), ', which has none' if not r['obsolete'] else ' at ' + r['obsolete']))
            if kind in ('incity',) and replaced_by.get(t):
                msgs.append('is REPLACEABLE by %s (sole PrereqInCity: replacing locks this out unless listed as Or)' %
                            ','.join(replaced_by[t]))
            if not b['earth'] == r['earth'] and not (set(b['mapcats']) & set(r['mapcats'])):
                msgs.append('map categories differ: %s vs %s' % (b['mapcats'], r['mapcats']))
        if msgs:
            P('  %s %s %s %s %s [%s]: %s' % (r['batch'], r['cls'], r['type'], kind, t, where, '; '.join(msgs)))
    if r['orb'] and len(ors_dead) == len(r['orb']):
        P('  %s %s: ALL PrereqOrBuildings obsolete before its tech' % (r['batch'], r['type']))
    for x in r['replacement']:
        b, where = find(x)
        if b is None:
            P('  %s %s: ReplacementBuildings names unknown %s' % (r['batch'], r['type'], x))

# ------------------------------------------------------------------ bonuses
P('')
P('=== BONUS AVAILABILITY (gate = TechCityTrade; source = map reveal if placed, else earliest producing building)')
producers = collections.defaultdict(list)
ALLBY = dict(LIVEBY)
ALLBY.update(NEWBY)


def bcol(r, depth=0):
    """column at which a building can exist: own tech if buildable, else (auto-built providers) the earliest of the
    buildings that trigger it."""
    if r['tech'] and r['tech'] not in DISABLED and r['col'] is not None and r['cost'] and r['cost'] > 0:
        return r['col']
    if depth > 2:
        return None
    if r['auto'] or not r['cost']:
        trig = r['orb'] + r['incity']
        cs = [bcol(ALLBY[t], depth + 1) for t in trig if t in ALLBY]
        cs = [c for c in cs if c is not None]
        if cs:
            c = min(cs) if r['orb'] else max(cs)
            if r['tech'] and r['col'] is not None:
                c = max(c, r['col'])
            return c
    return None


for r in NEW + live['buildings']:
    if r['tech'] in DISABLED:
        continue
    c = bcol(r)
    if c is None:
        continue
    for b in r['freebonus']:
        producers[b].append((c, r['type']))


def avail(b):
    info = BON.get(b)
    if info is None:
        return None, 'UNKNOWN BONUS'
    trade = info['trade']
    tc = COSTCOL.get(trade, 0) if trade else 0
    placed = info['placement'] not in ('', '-1')
    rc = COSTCOL.get(info['reveal'], 0) if info['reveal'] else 0
    srcs = []
    if placed:
        srcs.append((rc, 'map'))
    if producers.get(b):
        c, t = min(producers[b])
        srcs.append((c, t.replace('BUILDING_', '')))
    if not srcs:
        return 999, 'NO SOURCE (not placed, no producer)'
    s = min(srcs)
    a = max(tc, s[0])
    return a, 'trade %s c%s, source %s c%s%s' % (trade.replace('TECH_', '') or '-', tc, s[1], s[0],
                                                 (', obsolete ' + info['obsolete']) if info['obsolete'] else '')


for r in NEW:
    c = r['col']
    groups = []
    if r['bonus']:
        groups.append(('Bonus', r['bonus']))
    if r['prereqbonuses']:
        groups.append(('PrereqBonuses(OR)', r['prereqbonuses']))
    if r['rawvic']:
        groups.append(('RawVicinityBonus', r['rawvic']))
    if r['vicinity']:
        groups.append(('Vicinity(OR)', r['vicinity']))
    for kind, bl in groups:
        res = [(b,) + avail(b) for b in bl]
        best = min(x[1] if x[1] is not None else 999 for x in res)
        if best > c:
            P('  %s %s %s c%s %s: earliest usable at c%s -> %s' % (r['batch'], r['cls'], r['type'], c, kind, best,
                                                                   ' | '.join('%s: %s' % (x[0].replace('BONUS_', ''), x[2]) for x in res)))
        for x in res:
            info = BON.get(x[0])
            if info and info['obsolete'] and XNEW.get(info['obsolete'], 999) <= XNEW.get(r['tech'], 0):
                P('  %s %s: bonus %s is OBSOLETE (%s) before the building' % (r['batch'], r['type'], x[0], info['obsolete']))
    late = []
    for k, b in r['condbonus']:
        a, why = avail(b)
        if a is None or a > (c or 0) + 6:
            late.append('%s %s (c%s: %s)' % (k, b.replace('BONUS_', ''), a, why))
    if late:
        P('  %s %s %s c%s effect bonuses usable late: %s' % (r['batch'], r['cls'], r['type'], c, '; '.join(sorted(set(late)))))
    for b in r['freebonus']:
        if b not in BON:
            P('  %s %s: gives unknown bonus %s' % (r['batch'], r['type'], b))

# ------------------------------------------------------------------ unlocks per thread technology
P('')
P('=== WHAT EACH THREAD TECHNOLOGY UNLOCKS (staged buildings + staged XML of every staging batch + re-home proposals)')
refs = collections.defaultdict(list)
for p in glob.glob(os.path.join(HZ, 'staging', '*', 'Modules', 'Horizons', '*.xml')):
    batch = p.split(os.sep)[-4]
    s = open(p, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<(PrereqTech|TechPrereq|TechTypes|PrereqTechs|TechReveal|TechCityTrade|PrereqAndTechs|PrereqOrTechs|TechType)>\s*(TECH_HZ_[A-Z0-9_]+)', s):
        refs[m.group(2)].append('%s:%s' % (batch, m.group(1)))
    for m in re.finditer(r'<(PrereqTech|TechPrereq|TechReveal|TechCityTrade)>(TECH_HZ_[A-Z0-9_]+)</', s):
        pass
reh = collections.defaultdict(list)
for p in glob.glob(os.path.join(HZ, 'staging', 'T*', 'rehome_*.tsv')):
    for row in read_tsv(p):
        if row.get('new_tech'):
            reh[row['new_tech']].append(row['type'])
bld_by_tech = collections.defaultdict(list)
for r in NEW:
    bld_by_tech[r['tech']].append(r['type'])
    for t in r['techtypes']:
        bld_by_tech[t].append(r['type'] + '(AND)')
for t, row in PLAN.items():
    n_b = len(bld_by_tech.get(t, []))
    others = [x for x in refs.get(t, []) if ':PrereqTech' not in x or not x.startswith(row['thread'])]
    if n_b == 0:
        P('  %s %s (%s): NO staged building; other refs %s; re-homes %s' % (row['thread'], t, row['era'],
                                                                           others[:6], reh.get(t, [])))
    elif n_b == 1 and not reh.get(t):
        P('  (ok, one building) %s %s: %s' % (row['thread'], t, bld_by_tech[t]))

# ------------------------------------------------------------------ capstones and PrereqAmountBuildings
P('')
P('=== PrereqAmountBuildings (Duel = n*100/220, Huge = n*180/100; NWs as prereq are not scaled)')
for r in NEW:
    if not r['amount']:
        continue
    parts = []
    never = False
    for t, n in r['amount']:
        b, where = find(t)
        if b is None:
            parts.append('%s x%s UNKNOWN' % (t, n))
            continue
        lim = b['cls'] in ('WW', 'NW')
        if r['noscale'] or lim:
            duel = huge = n
        else:
            duel = max(1, n * 100 // 220)
            huge = n * 180 // 100
        gates = []
        if b['bonus']:
            gates.append('Bonus ' + ','.join(x.replace('BONUS_', '') for x in b['bonus']))
        if b['prereqbonuses']:
            gates.append('OrBonus ' + ','.join(x.replace('BONUS_', '') for x in b['prereqbonuses']))
        if b['rawvic']:
            gates.append('Vic ' + ','.join(x.replace('BONUS_', '') for x in b['rawvic']))
        if 'bWater=1' in b['req']:
            gates.append('coast')
        if 'bRiver=1' in b['req']:
            gates.append('river')
        if 'PrereqOrTerrain' in b['req']:
            gates.append('terrain')
        if 'iPrereqPopulation' in b['req'] or 'POPULATION' in b['req']:
            gates.append('pop')
        if not b['obsolete']:
            never = True
        parts.append('%s x%s (duel %s, huge %s; c%s; obs %s; gates: %s)' % (t.replace('BUILDING_', ''), n, duel, huge, b['col'],
                                                                            (b['obsolete'] or '-').replace('TECH_', ''), ', '.join(gates) or '-'))
    P('  %s %s %s c%s noscale=%s%s:' % (r['batch'], r['cls'], r['type'], r['col'], r['noscale'],
                                         '' if never else ' NO NEVER-OBSOLETE PREREQ'))
    for x in parts:
        P('      ' + x)

# ------------------------------------------------------------------ usual balance breakers
P('')
P('=== USUAL BALANCE BREAKERS (all)')
BREAK = ['FreeBuilding', 'FreeAreaBuilding', 'ExtraFreeBonuses', 'FreeBonus', 'FreeSpecialistCounts', 'iFreeSpecialist',
         'FreePromoTypes', 'FreePromotion', 'DomainFreeExperiences', 'UnitCombatFreeExperiences', 'iFreeExperience',
         'iGlobalFreeExperience', 'iTradeRoutes', 'iCoastalTradeRoutes', 'iGlobalTradeRoutes', 'iMaintenanceModifier',
         'iGlobalMaintenanceModifier', 'iAreaMaintenanceModifier', 'iGlobalPopulationChange', 'NewCityFree',
         'iFreeTechs', 'FreeTechs', 'iGreatPeopleRateModifier', 'iGlobalGreatPeopleRateModifier']
for tag in BREAK:
    hits = []
    for r in NEW:
        for part in r['eff'].split('; '):
            if part.startswith(tag + '='):
                hits.append('%s %s %s c%s: %s' % (r['batch'], r['cls'], r['type'], r['col'], part[:160]))
    if hits:
        P('  -- %s (%d)' % (tag, len(hits)))
        for h in hits:
            P('     ' + h)
P('')
P('=== EMPIRE-WIDE OR AREA EFFECTS ON ORDINARY BUILDINGS')
for r in NEW:
    if r['cls'] != 'REG':
        continue
    g = [p for p in r['eff'].split('; ') if p.startswith('Global') or p.startswith('iGlobal') or p.startswith('iArea')
         or p.startswith('FreeArea') or p.startswith('Area')]
    if g:
        P('  %s %s c%s: %s' % (r['batch'], r['type'], r['col'], '; '.join(g)))
P('')
P('=== PER-CITIZEN TAGS')
for r in NEW:
    g = [p for p in r['eff'].split('; ') if 'PerPop' in p]
    if g:
        P('  %s %s %s c%s maps %s: %s' % (r['batch'], r['cls'], r['type'], r['col'], ','.join(r['mapcats']), '; '.join(g)))
P('')
P('=== NEVER-OBSOLETE PERCENT MODIFIERS ON ORDINARY BUILDINGS')
for r in NEW:
    if r['cls'] != 'REG' or r['obsolete']:
        continue
    g = [p for p in r['eff'].split('; ') if p.split('=')[0] in ('YieldModifiers', 'CommerceModifiers', 'iTradeRouteModifier',
                                                                 'iForeignTradeRouteModifier', 'iGreatPeopleRateModifier',
                                                                 'iMilitaryProductionModifier', 'PowerYieldModifiers',
                                                                 'BonusYieldModifiers', 'iMaintenanceModifier')]
    if g:
        P('  %s %s %s c%s: %s' % (r['batch'], r['type'], r['era'], r['col'], '; '.join(g)))

# ------------------------------------------------------------------ crude value score: wonders vs ordinary
BASE = {'PREHISTORIC': 3, 'ANCIENT': 5, 'CLASSICAL': 8, 'MEDIEVAL': 12, 'RENAISSANCE': 18, 'INDUSTRIAL': 30,
        'ATOMIC': 45, 'INFORMATION': 65, 'NANOTECH': 90, 'TRANSHUMAN': 130, 'GALACTIC': 180}


def score(r, ncities=10):
    f = r['f']
    b = BASE.get(r['era'], 30)
    s = 0.0
    s += 2.5 * (f.get('YieldChanges.F', 0) + f.get('YieldChanges.P', 0)) + 1.5 * f.get('YieldChanges.C', 0)
    s += sum(f.get('CommerceChanges.' + c, 0) for c in CL)
    s += sum(f.get('TechCommerce.' + c, 0) for c in CL)
    s += b * (2.5 * f.get('YieldModifiers.P', 0) + 2.5 * f.get('YieldModifiers.F', 0)) / 100.0
    s += b * 2 * sum(f.get('CommerceModifiers.' + c, 0) for c in CL) / 100.0
    s += 3 * f.get('iHappiness', 0) + 2.5 * f.get('iHealth', 0) + 1.5 * f.get('iGreatPeopleRateChange', 0)
    s += 3 * f.get('iTradeRoutes', 0) + 3 * f.get('FreeSpecialistCounts', 0) + 3 * f.get('iFreeSpecialist', 0)
    s += 0.5 * f.get('SpecialistCounts', 0) + 2 * f.get('FreeBonus', 0)
    s += ncities * (3 * f.get('iGlobalHealth', 0) + b * 2 * sum(f.get('GlobalCommerceModifiers.' + c, 0) for c in CL) / 100.0
                    + b * 2.5 * f.get('GlobalYieldModifiers.P', 0) / 100.0)
    s += 3 * sum(f.get('GBExtraCommerce.' + c, 0) for c in CL)   # assume ~3 copies of the target building
    s += 0.2 * sum(abs(v) for k, v in f.items() if k.startswith('PM.') and 'POLLUTION' not in k)
    s += 25 * f.get('YieldPerPopChanges.F', 0) + 25 * f.get('YieldPerPopChanges.P', 0)
    return s


P('')
P('=== WORLD WONDERS: crude value score vs the best NEW ordinary building of the same thread and the best live ordinary within 2 columns')
LIVE_REG = [x for x in live['buildings'] if x['cls'] == 'REG' and x['cost'] and x['cost'] > 0 and x['col'] is not None
            and x['tech'] not in DISABLED and not x['special'] and x['type'] not in NEWBY]
for r in NEW:
    if r['cls'] != 'WW':
        continue
    s = score(r)
    same = [x for x in NEW if x['cls'] == 'REG' and x['batch'] == r['batch'] and x['col'] is not None and abs(x['col'] - r['col']) <= 4]
    bestn = max([(score(x), x['type']) for x in same] or [(0, '-')])
    lv = [x for x in LIVE_REG if abs(x['col'] - r['col']) <= 2 and x['earth'] == r['earth']]
    lsc = sorted([score(x) for x in lv])
    med = lsc[len(lsc) // 2] if lsc else 0
    p90 = lsc[int(len(lsc) * 0.9)] if lsc else 0
    flag = ''
    if s <= bestn[0]:
        flag = 'WEAKER THAN OWN ORDINARY'
    elif s < p90:
        flag = 'below live ordinary p90'
    P('  %-6s %s %-42s c%-3s score %6.1f | best own ordinary %6.1f %s | live ordinary median %.1f p90 %.1f  %s' % (
        r['batch'], r['era'][:4], r['type'].replace('BUILDING_HZ_', ''), r['col'], s, bestn[0],
        bestn[1].replace('BUILDING_HZ_', ''), med, p90, flag))

P('')
P('=== WORLD WONDERS vs LIVE WORLD WONDERS within 3 columns (same crude score; Earth vs space kept apart)')
LIVE_WW = [x for x in live['buildings'] if x['cls'] == 'WW' and x['cost'] and x['cost'] > 0 and x['col'] is not None
           and x['tech'] not in DISABLED and not x['special'] and x['type'] not in NEWBY]
rows = []
for r in NEW:
    if r['cls'] != 'WW':
        continue
    lv = sorted(score(x) for x in LIVE_WW if abs(x['col'] - r['col']) <= 3 and x['earth'] == r['earth'])
    if not lv:
        continue
    s = score(r)
    rank = sum(1 for v in lv if v < s) / float(len(lv))
    rows.append((rank, r, s, lv))
for rank, r, s, lv in sorted(rows, key=lambda x: x[0]):
    P('  %-6s %-42s c%-3s score %6.1f  percentile among %2d live WW: %3d%%  (live median %.1f, p75 %.1f)' % (
        r['batch'], r['type'].replace('BUILDING_HZ_', ''), r['col'], s, len(lv), int(100 * rank), lv[len(lv) // 2],
        lv[int(len(lv) * 0.75)]))
med = sorted(x[0] for x in rows)
P('  median percentile of the new WW: %d%%' % int(100 * med[len(med) // 2]))

open(os.path.join(OUT, 'checks.txt'), 'w', encoding='utf-8').write('\n'.join(O) + '\n')
print('lines', len(O))
