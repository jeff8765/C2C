# -*- coding: utf-8 -*-
"""Batch UR: role scan + upgrade-hiding simulation over the STAGED batch (read-only).

Same checks as the units planner's content\\r11\\units\\_work\\build_plan.py (itself role_scan.py of round 8), but the
new units are read from staging\\UR\\Modules\\Horizons\\Horizons_UR_CIV4UnitInfos.xml with their OWN tags (not the
clone's), and the live edges from zDepend_Horizons_UR_CIV4UnitInfos.xml.  Hiding model = CvCity::allUpgradesAvailable
(CvCity.cpp 2301, recursive) on technology columns only (round-11 grid, cols_ur.py); per edge the resource / building / civic gates of source and
target are printed (DECISIONS_R11 7.4: a target with a gate its source lacks is not "available" where the gate is
unmet - the source then hides later or never there, never earlier).
Writes _work\\role_scan_ur.txt; last line RESULT ..."""
import io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'content', 'r11', 'units', '_work'))
from common import U, T, L, num  # noqa: E402
import live_units as LU  # noqa: E402
sys.path.insert(0, HERE)
import cols_ur as C  # noqa: E402  (every column on the round-11 grid)

MODF = os.path.join(HERE, '..', 'Modules', 'Horizons')
recs = {}
LU.scan([os.path.join(MODF, 'Horizons_UR_CIV4UnitInfos.xml')], lambda p: 'UR', recs, {'UnitInfo'})
P = dict((t, r) for (k, t), r in recs.items())
mrecs = {}
LU.scan([os.path.join(MODF, 'zDepend_Horizons_UR_CIV4UnitInfos.xml')], lambda p: 'UR', mrecs, {'UnitInfo'})
MERGE = dict((t, L(r, 'UnitUpgrades')) for (k, t), r in mrecs.items())
for t, r in P.items():
    r['_col'] = max(C.newcol(x) for x in [r['PrereqTech']] + L(r, 'TechTypes'))
FROM = {}
for s, ts in MERGE.items():
    for t in ts:
        FROM.setdefault(t, []).append(s)
for t, r in P.items():
    for u in L(r, 'UnitUpgrades'):
        if u in P:
            FROM.setdefault(u, []).append(t)


def rec(t):
    return P[t] if t in P else U[t]


_UC = {}


def ucol(t):
    if t in P:
        return P[t]['_col']
    if t not in _UC:
        _UC[t] = C.ucol_new(t) if U[t]['_status'] == 'ok' else None
    return _UC[t]


KEY = {'COUNTER', 'CITY_DEFENSE', 'ATTACK_CITY', 'COLLATERAL', 'ESCORT_SEA', 'ATTACK_SEA', 'ASSAULT_SEA', 'DEFENSE_AIR',
       'ATTACK_AIR', 'CARRIER_SEA', 'MISSILE_CARRIER_SEA', 'EXPLORE', 'EXPLORE_SEA', 'HUNTER', 'PROPERTY_CONTROL', 'HEALER',
       'HEALER_SEA', 'INVESTIGATOR', 'WORKER', 'WORKER_SEA', 'SETTLER_SEA', 'PIRATE_SEA', 'MISSILE_AIR'}


def roles(r):
    g = lambda k: r.get(k) or ''
    ais = set(x.replace('UNITAI_', '') for x in L(r, 'UnitAIs') if x.startswith('UNITAI_'))
    return {'ai': g('DefaultUnitAI').replace('UNITAI_', ''), 'prop': 'PropertyManipulators' in r,
            'invest': g('iInvestigation'), 'intercept': g('iInterceptionProbability'), 'cargo': g('iCargo'),
            'heal': bool(r.get('HealUnitCombatTypes')), 'builds': bool(r.get('Builds')), 'trade': g('iBaseTrade'),
            'cats': set(L(r, 'MapCategoryTypes')), 'bombard': num(g('iBombardRate')),
            'collateral': num(g('iCollateralDamage')), 'aircombat': num(g('iAirCombat')), 'food': g('iBaseFoodChange'),
            'hurry': g('iBaseHurry'), 'actions': 'Actions' in r, 'spy': g('bSpy') == '1' or g('bInvestigate') == '1',
            'specialcargo': g('SpecialCargo'), 'domain': g('Domain'), 'ais': ais,
            'hidden': g('bHiddenNationality') == '1'}


def lost(a, c):
    out = []
    if a['prop'] and not c['prop']:
        out.append('PropertyManipulators')
    if a['invest'] and not c['invest']:
        out.append('investigation')
    if a['intercept'] and num(a['intercept']) > num(c['intercept']) + 15:
        out.append('interception %s -> %s' % (a['intercept'], c['intercept'] or 0))
    if a['cargo'] and not c['cargo']:
        out.append('cargo %s' % a['cargo'])
    if a['heal'] and not c['heal']:
        out.append('healing')
    if a['builds'] and not c['builds']:
        out.append('builds')
    if a['trade'] and not c['trade']:
        out.append('trade')
    if a['ai'] != c['ai'] and a['ai'] in ('PROPERTY_CONTROL', 'HEALER', 'HEALER_SEA', 'WORKER', 'WORKER_SEA', 'SETTLE', 'MERCHANT',
                                          'INVESTIGATOR', 'INFILTRATOR', 'SPY', 'MISSIONARY'):
        out.append('default AI %s -> %s' % (a['ai'], c['ai']))
    if a['cats'] and c['cats'] and not a['cats'] & c['cats']:
        out.append('no shared map category')
    if a['bombard'] and c['bombard'] < a['bombard'] * 0.6:
        out.append('bombard %d -> %d' % (a['bombard'], c['bombard']))
    if a['collateral'] >= 20 and c['collateral'] < a['collateral'] * 0.5:
        out.append('collateral %d -> %d' % (a['collateral'], c['collateral']))
    if a['aircombat'] >= 20 and not c['aircombat']:
        out.append('air combat')
    if a['actions'] and not c['actions']:
        out.append('outcome actions')
    if a['spy'] and not c['spy']:
        out.append('spy / investigate')
    if a['specialcargo'] and a['specialcargo'] != c['specialcargo'] and a['cargo']:
        out.append('special cargo %s -> %s' % (a['specialcargo'], c['specialcargo'] or '-'))
    if a['domain'] and c['domain'] and a['domain'] != c['domain']:
        out.append('domain %s -> %s' % (a['domain'], c['domain']))
    if a['hidden'] and not c['hidden']:
        out.append('hidden nationality')
    gone = sorted((a['ais'] - c['ais']) & KEY)
    if gone:
        out.append('UnitAIs lost %s' % ','.join(gone))
    return out


def gates(r):
    g = set()
    for k in ('BonusType',):
        if r.get(k) and r.get(k) != 'NONE':
            g.add('bonus ' + r[k])
    po = L(r, 'PrereqBonuses')
    if po:
        g.add('one of ' + '/'.join(sorted(po)))
    for b in L(r, 'PrereqAndBuildings'):
        g.add('building ' + b)
    pb = L(r, 'PrereqOrBuildings')
    if pb:
        g.add('one building of ' + '/'.join(sorted(pb)))
    tc = r.get('TrainCondition') or ''
    for b in re.findall(r'BONUS_\w+', tc if isinstance(tc, str) else ' '.join(tc)):
        g.add('bonus ' + b)
    pc = [x for x in L(r, 'PrereqOrCivics') if x.startswith('CIVIC_')]
    if pc:
        g.add('one civic of ' + '/'.join(sorted(pc)))
    return g


# ------------------------------------------------------------- edges
edges = []
for s, ts in MERGE.items():
    for t in ts:
        edges.append((s, t, 'merge'))
for t, r in P.items():
    for u in L(r, 'UnitUpgrades'):
        edges.append((t, u, 'own'))

UP = dict((t, [u for u in L(r, 'UnitUpgrades') if u in U and U[u]['_status'] == 'ok' and u not in L(r, 'SupersedingUnits')])
          for t, r in U.items())


def graph(with_batch):
    g = dict((t, list(v)) for t, v in UP.items())
    if with_batch:
        for t, r in P.items():
            g[t] = list(L(r, 'UnitUpgrades'))
        for s, ts in MERGE.items():
            g[s] = g.get(s, []) + [x for x in ts if x not in g.get(s, [])]
    return g


def cats(t):
    return L(rec(t), 'MapCategoryTypes')


def trainable(t, X, cat):
    c = ucol(t)
    cs = cats(t)
    return c is not None and c <= X and (not cs or cat in cs)


def hidden_from(t, g, cat):
    memo = {}

    def avail(u, X):
        key = (u, X)
        if key in memo:
            return memo[key]
        memo[key] = False
        ups = g.get(u, [])
        r = (bool(ups) and any(avail(v, X) for v in ups)) or trainable(u, X, cat)
        memo[key] = r
        return r
    for X in range((ucol(t) or 0), 200):
        memo.clear()
        ups = g.get(t, [])
        if ups and all(avail(v, X) for v in ups):
            return X
    return None


g0, g1 = graph(False), graph(True)
out, nlost, nlater, nbad, ninh, ngate = [], 0, 0, 0, 0, 0
for a, b, kind in sorted(edges, key=lambda e: (ucol(e[0]) or 0, e[0])):
    ra, rb = roles(rec(a)), roles(rec(b))
    lo = lost(ra, rb)
    flag = 'ok'
    if lo:
        # inherited: the live line already loses the same at this target (a live source / a live sibling edge into b)
        inh = set()
        for s in ([a] if a in U else []) + [x for x in FROM.get(a, []) if x in U]:
            if b in L(U[s], 'UnitUpgrades') or s != a:
                inh |= set(lost(roles(U[s]), rb))
        if a in P:
            # every LIVE ancestor (through new units) whose own live edge already goes to b with the same loss
            todo, seen = list(FROM.get(a, [])), set()
            while todo:
                s = todo.pop()
                if s in seen:
                    continue
                seen.add(s)
                if s in P:
                    todo += FROM.get(s, [])
                elif b in L(U[s], 'UnitUpgrades'):
                    inh |= set(lost(roles(U[s]), rb))
        if kind == 'merge' and a in U:
            others = L(U[a], 'UnitUpgrades')
            h0 = hidden_from(a, g0, (cats(a) or ['MAPCATEGORY_EARTH'])[0])
            h1 = hidden_from(a, g1, (cats(a) or ['MAPCATEGORY_EARTH'])[0])
            if others and h0 is not None and h1 is not None and h1 >= h0:
                flag = 'ok (optional upgrade, source not hidden earlier; would lose: %s)' % '; '.join(lo)
        if flag == 'ok':
            rest = [x for x in lo if x not in inh]
            if not rest:
                flag = 'ok (inherited from the live line: %s)' % '; '.join(lo)
                ninh += 1
            else:
                flag = 'ROLE LOST: ' + '; '.join(rest)
                nlost += 1
    if not (ucol(b) or 0) > (ucol(a) or 0):
        flag += ' ; TARGET NOT LATER'
        nlater += 1
    ga, gb = gates(rec(a)), gates(rec(b))
    extra = sorted(gb - ga)
    gnote = ' | target gates the source lacks: %s' % '; '.join(extra) if extra else ' | no extra gate on the target'
    if extra:
        ngate += 1
    out.append('%-5s %-40s x%-4s -> %-40s x%-4s %s%s' % (kind, a, ucol(a), b, ucol(b), flag, gnote))

hid = []
nwin = 0   # review r11-rev-u2: DECISIONS_R11 10, 8-column rule (new units, and live units newly hidden by our edges)
for t in sorted(set(a for a, b, k in edges if k == 'merge')):
    for cat in (cats(t) or ['MAPCATEGORY_EARTH']):
        h0, h1 = hidden_from(t, g0, cat), hidden_from(t, g1, cat)
        mark = 'same' if h0 == h1 else 'later (a second target)'
        if h1 is not None and (h0 is None or h1 < h0):
            mark = 'EARLIER' if h0 is not None else 'newly hidden (line end gets its first target)'
        if h1 is not None and h1 <= (ucol(t) or 0):
            mark = 'NEVER TRAINABLE'
        if mark in ('EARLIER', 'NEVER TRAINABLE'):
            nbad += 1
        if h1 is not None and h1 != h0 and h1 - (ucol(t) or 0) < 8:
            mark += ' ; WINDOW %d < 8' % (h1 - (ucol(t) or 0))
            nwin += 1
        hid.append('%-40s x%-4s %-12s hidden from x%s before, x%s after: %s' % (t, ucol(t), cat.replace('MAPCATEGORY_', ''), h0, h1, mark))
for t in P:
    for cat in cats(t)[:1]:
        h = hidden_from(t, g1, cat)
        if h is not None and h <= ucol(t):
            nbad += 1
            hid.append('%-40s x%-4s NEW unit hidden at its own column (x%s) NEVER TRAINABLE' % (t, ucol(t), h))
        else:
            w = '' if h is None or h - ucol(t) >= 8 else ' ; WINDOW %d < 8' % (h - ucol(t))
            nwin += 1 if w else 0
            hid.append('%-40s x%-4s NEW unit trainable from x%s, hidden from x%s%s' % (t, ucol(t), ucol(t), h, w))

res = ('RESULT: %d edges, %d with a role lost, %d with a target not later, %d hidden-line faults (EARLIER / NEVER '
       'TRAINABLE), %d windows under 8 columns, %d losses inherited from the live line, %d edges whose target has a gate '
       'the source lacks (listed)' % (len(edges), nlost, nlater, nbad, nwin, ninh, ngate))
with io.open(os.path.join(HERE, 'role_scan_ur.txt'), 'w', encoding='utf-8') as f:
    f.write('# batch UR - role scan over the STAGED units (own tags) + hiding simulation (tech columns) + gate list per edge\n\n')
    f.write('== edges\n' + '\n'.join(out) + '\n\n== hiding\n' + '\n'.join(hid) + '\n\n' + res + '\n')
print(res)
