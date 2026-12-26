# -*- coding: utf-8 -*-
"""Round-11 units planner: validate plan_rows.ROWS against the live game, write ..\\UNITS_PLAN_R11.tsv and
..\\role_scan_r11.txt (role_scan.py's checks over every new edge + an upgrade-hiding simulation after CvCity.cpp
2026-2131 / 2301). Read-only for the game."""
import collections, csv, io, os, re, sys
from common import U, T, L, num, generic, strength, HERE
from roles import role, era_of
from plan_rows import ROWS, MERGE_ONLY

OUT = os.path.dirname(HERE)
R11 = os.path.dirname(OUT)
probs, notes = [], []
SC = {'E': 'MAPCATEGORY_EARTH'}


def cats_of(s):
    return ['MAPCATEGORY_' + c if c != 'E' else 'MAPCATEGORY_EARTH' for c in s.split()]


P = collections.OrderedDict()
for row in ROWS:
    b, suf, name, ro, tech, clone, s, c, frm, to, cats, donor, why = row
    t = 'UNIT_HZ_' + suf
    if t in P:
        probs.append('duplicate Type %s' % t)
    col = T[tech]['col'] if tech in T else None
    P[t] = dict(batch=b, type=t, name=name, role=ro, tech=tech, col=col, clone=clone, s=s, c=c,
                frm=[x for x in frm.split() if x != '-'], to=[x for x in to.split() if x != '-'], cats=cats_of(cats),
                donor=donor, why=why)


def ucol(t):
    if t in P:
        return P[t]['col']
    return U[t]['_col'] if t in U else None


def uname(t):
    return P[t]['name'] if t in P else (U[t]['_name'] if t in U else t)


def ustr(t):
    return P[t]['s'] if t in P else (strength(U[t]) if t in U else '?')


def ucost(t):
    return P[t]['c'] if t in P else (U[t].get('iCost') if t in U else '?')


# ---------------------------------------------------------------- per-slot checks
for t, p in P.items():
    if p['tech'] not in T or not T[p['tech']]['live']:
        probs.append('%s: tech %s not live' % (t, p['tech']))
        continue
    if p['col'] < 25:
        probs.append('%s: tech %s at column %d (cut-off 24)' % (t, p['tech'], p['col']))
    cl = U.get(p['clone'])
    if not cl or cl['_status'] != 'ok':
        probs.append('%s: clone %s not a live unit' % (t, p['clone']))
    else:
        if generic(cl) and role(cl) != p['role']:
            notes.append('%s: clone %s role "%s" (plan role "%s")' % (t, p['clone'], role(cl), p['role']))
        if era_of(cl['_col']) != era_of(p['col']):
            notes.append('%s: clone %s is %s x%s, slot is %s x%s' % (t, p['clone'], era_of(cl['_col']), cl['_col'], era_of(p['col']), p['col']))
    d = U.get(p['donor'])
    if not d or not d.get('_art'):
        probs.append('%s: art donor %s has no live art define' % (t, p['donor']))
    for x in p['frm'] + p['to']:
        if x not in U and x not in P:
            probs.append('%s: upgrade partner %s unknown' % (t, x))
        elif x in U and U[x]['_status'] != 'ok':
            probs.append('%s: upgrade partner %s is dead' % (t, x))
    for x in p['frm']:
        if ucol(x) is not None and not ucol(x) < p['col']:
            probs.append('%s x%s: source %s x%s is not earlier' % (t, p['col'], x, ucol(x)))
    for x in p['to']:
        if ucol(x) is not None and not ucol(x) > p['col']:
            probs.append('%s x%s: target %s x%s is not later' % (t, p['col'], x, ucol(x)))

# ---------------------------------------------------------------- names
def norm(s):
    s = re.sub(r'<[^>]*>|\[[^\]]*\]', '', s or '').lower().strip()
    s = re.sub(r'^the\s+', '', s)
    return re.sub(r'[^a-z0-9]', '', s)


reg_names, reg_types = collections.defaultdict(list), set()
for r in csv.DictReader(io.open(os.path.join(R11, 'names_existing_r11.tsv'), encoding='utf-8'), delimiter='\t'):
    reg_types.add(r['type'])
    if r['name']:
        reg_names[norm(r['name'])].append('%s %s' % (r['kind'], r['type']))
seen = {}
for t, p in P.items():
    if t in reg_types:
        probs.append('%s: Type already exists' % t)
    n = norm(p['name'])
    if n in reg_names:
        probs.append('%s "%s": display name taken by %s' % (t, p['name'], '; '.join(reg_names[n][:3])))
    if n in seen:
        probs.append('%s "%s": same name as %s' % (t, p['name'], seen[n]))
    seen[n] = t

# ---------------------------------------------------------------- strength notes + TSV
hdr = 'batch slot type name role era tech tech_col clone strength_note upgrades_from upgrades_to max_instances map_categories art_donor why'.split()
cnt = collections.Counter()
rows = []
for t, p in P.items():
    cnt[p['batch']] += 1
    slot = '%s%02d' % (p['batch'], cnt[p['batch']])
    p['slot'] = slot
    nb = []
    for x in p['frm'][:2]:
        nb.append('from %s s%s c%s x%s' % (uname(x), ustr(x), ucost(x), ucol(x)))
    for x in p['to'][:2]:
        nb.append('to %s s%s c%s x%s' % (uname(x), ustr(x), ucost(x), ucol(x)))
    cl = U.get(p['clone'], {})
    if p['batch'] == 'UM':
        nb.append('clone %s s%s c%s x%s' % (cl.get('_name'), strength(cl) if cl else '?', cl.get('iCost'), cl.get('_col')))
    sn = 's%s c%s (%s)' % (p['s'], p['c'], '; '.join(nb) if nb else 'line end')
    mi = 'iMaxGlobalInstances 1' if p['batch'] == 'UM' else '-'
    rows.append([p['batch'], slot, t, p['name'], p['role'], era_of(p['col']), p['tech'], str(p['col']), p['clone'], sn,
                 ' '.join(p['frm']) or '-', ' '.join(p['to']) or '-', mi, ' '.join(p['cats']), p['donor'], p['why']])
with io.open(os.path.join(OUT, 'UNITS_PLAN_R11.tsv'), 'w', encoding='utf-8') as f:
    f.write('\t'.join(hdr) + '\n')
    for r in rows:
        f.write('\t'.join(x.replace('\t', ' ') for x in r) + '\n')

# ---------------------------------------------------------------- role scan
KEY = {'COUNTER', 'CITY_DEFENSE', 'ATTACK_CITY', 'COLLATERAL', 'ESCORT_SEA', 'ATTACK_SEA', 'ASSAULT_SEA', 'DEFENSE_AIR',
       'ATTACK_AIR', 'CARRIER_SEA', 'MISSILE_CARRIER_SEA', 'EXPLORE', 'EXPLORE_SEA', 'HUNTER', 'PROPERTY_CONTROL', 'HEALER',
       'HEALER_SEA', 'INVESTIGATOR', 'WORKER', 'WORKER_SEA', 'SETTLER_SEA'}


def roles_live(r, cats=None):
    g = lambda k: r.get(k) or ''
    ais = set(x.replace('UNITAI_', '') for x in L(r, 'UnitAIs') if x.startswith('UNITAI_'))
    return {'ai': g('DefaultUnitAI').replace('UNITAI_', ''), 'prop': 'PropertyManipulators' in r,
            'invest': g('iInvestigation'), 'intercept': g('iInterceptionProbability'), 'cargo': g('iCargo'),
            'heal': bool(r.get('HealUnitCombatTypes')), 'builds': bool(r.get('Builds')), 'trade': g('iBaseTrade'),
            'cats': set(cats if cats is not None else L(r, 'MapCategoryTypes')), 'bombard': num(g('iBombardRate')),
            'collateral': num(g('iCollateralDamage')), 'aircombat': num(g('iAirCombat')), 'food': g('iBaseFoodChange'),
            'hurry': g('iBaseHurry'), 'actions': 'Actions' in r, 'spy': g('bSpy') == '1' or g('bInvestigate') == '1',
            'specialcargo': g('SpecialCargo'), 'domain': g('Domain'), 'ais': ais}


_RC = {}


def roles_of(t):
    """planned unit = its clone's role tags UNITED with every source's (the role-union rule of the brief)."""
    if t not in P:
        return roles_live(U[t])
    if t in _RC:
        return _RC[t]
    r = roles_live(U[P[t]['clone']], P[t]['cats'])
    for s in P[t]['frm']:
        a = roles_of(s)
        r['ais'] |= a['ais']
        for k in ('bombard', 'collateral', 'aircombat'):
            r[k] = max(r[k], a[k])
        for k in ('intercept', 'invest', 'cargo'):
            if num(a[k]) > num(r[k]):
                r[k] = a[k]
        for k in ('prop', 'heal', 'builds', 'actions', 'spy'):
            r[k] = r[k] or a[k]
        if not r['specialcargo']:
            r['specialcargo'] = a['specialcargo']
    _RC[t] = r
    return r


def lost(a, c):
    out = []
    if a['prop'] and not c['prop']:
        out.append('PropertyManipulators')
    if a['invest'] and not c['invest']:
        out.append('investigation %s' % a['invest'])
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
    if a['ai'] != c['ai'] and a['ai'] in ('PROPERTY_CONTROL', 'HEALER', 'WORKER', 'WORKER_SEA', 'SETTLE', 'MERCHANT',
                                          'INVESTIGATOR', 'INFILTRATOR', 'SPY', 'MISSIONARY'):
        out.append('default AI %s -> %s' % (a['ai'], c['ai']))
    if a['cats'] and c['cats'] and not a['cats'] & c['cats']:
        out.append('no shared map category')
    if a['bombard'] and c['bombard'] < a['bombard'] * 0.6:
        out.append('bombard %d -> %d' % (a['bombard'], c['bombard']))
    if a['collateral'] >= 20 and c['collateral'] < a['collateral'] * 0.5:
        out.append('collateral %d -> %d' % (a['collateral'], c['collateral']))
    if a['aircombat'] >= 20 and not c['aircombat']:
        out.append('air combat %d' % a['aircombat'])
    if a['food'] and not c['food']:
        out.append('hurry food')
    if a['hurry'] and not c['hurry']:
        out.append('hurry production')
    if a['actions'] and not c['actions']:
        out.append('outcome actions')
    if a['spy'] and not c['spy']:
        out.append('spy / investigate')
    if a['specialcargo'] and a['specialcargo'] != c['specialcargo'] and a['cargo']:
        out.append('special cargo %s -> %s' % (a['specialcargo'], c['specialcargo'] or '-'))
    if a['domain'] and c['domain'] and a['domain'] != c['domain']:
        out.append('domain %s -> %s' % (a['domain'], c['domain']))
    gone = sorted((a['ais'] - c['ais']) & KEY)
    if gone:
        out.append('UnitAIs lost %s' % ','.join(gone))
    return out


def lkeys(lo):
    ks = set()
    for x in lo:
        if x.startswith('UnitAIs lost '):
            ks |= set('ai:' + y for y in x[len('UnitAIs lost '):].split(','))
        else:
            ks.add(re.split(r'\s\d|\s-|\s[A-Z_]{4,}', x)[0])
    return ks


edges = []
for t, p in P.items():
    for x in p['frm']:
        edges.append((x, t, 'merge' if x in U else 'own'))
    for x in p['to']:
        edges.append((t, x, 'own'))
edges = sorted(set(edges), key=lambda e: (P[e[0]]['slot'] if e[0] in P else P[e[1]]['slot'], e[0]))
for mb, ms, mt, mw in MERGE_ONLY:
    if ms not in U or mt not in U:
        probs.append('merge-only %s -> %s: unknown unit' % (ms, mt))
    elif not U[mt]['_col'] > U[ms]['_col']:
        probs.append('merge-only %s -> %s: target not later' % (ms, mt))
    edges.append((ms, mt, 'merge'))

# ---------------------------------------------------------------- hiding simulation (tech columns only; gates ignored)
UP = dict((t, [u for u in L(r, 'UnitUpgrades') if u in U and U[u]['_status'] == 'ok'
               and u not in L(r, 'SupersedingUnits')]) for t, r in U.items())


def graph(with_plan):
    g = dict((t, list(v)) for t, v in UP.items())
    if with_plan:
        for t, p in P.items():
            g[t] = list(p['to'])
            for x in p['frm']:
                if x in U and t not in g[x]:
                    g[x] = g[x] + [t]
        for mb, ms, mt, mw in MERGE_ONLY:
            if mt not in g[ms]:
                g[ms] = g[ms] + [mt]
    return g


def cats(t):
    return P[t]['cats'] if t in P else L(U[t], 'MapCategoryTypes')


def trainable(t, X, cat):
    c = ucol(t)
    cs = cats(t)
    return c is not None and c <= X and (not cs or cat in cs)


def hidden_from(t, g, cat):
    memo = {}

    def avail(u, X, depth):
        key = (u, X)
        if key in memo:
            return memo[key]
        memo[key] = False
        ups = g.get(u, [])
        r = (bool(ups) and any(avail(v, X, depth + 1) for v in ups)) or trainable(u, X, cat)
        memo[key] = r
        return r
    c0 = ucol(t) or 0
    for X in range(c0, 165):
        memo.clear()
        ups = g.get(t, [])
        if ups and all(avail(v, X, 1) for v in ups):
            return X
    return None


g0, g1 = graph(False), graph(True)
touched = sorted(set(a for a, b, k in edges if k == 'merge'))
hid = []
nbad = 0
for t in touched:
    for cat in (cats(t) or ['MAPCATEGORY_EARTH']):
        h0, h1 = hidden_from(t, g0, cat), hidden_from(t, g1, cat)
        mark = 'same'
        if h1 is not None and (h0 is None or h1 < h0):
            mark = 'EARLIER' if h0 is not None else 'newly hidden (line end gets its first target)'
        if h1 is not None and h1 <= (ucol(t) or 0):
            mark = 'NEVER TRAINABLE'
            nbad += 1
        if mark == 'EARLIER':
            nbad += 1
        if mark != 'same' or cat == (cats(t) or ['MAPCATEGORY_EARTH'])[0]:
            hid.append('%-40s x%-4s %-22s hidden from x%s before, x%s after: %s' % (
                t, ucol(t), cat.replace('MAPCATEGORY_', ''), h0, h1, mark))
earlier = set()
for t in touched:
    for cat in (cats(t) or ['MAPCATEGORY_EARTH']):
        h0, h1 = hidden_from(t, g0, cat), hidden_from(t, g1, cat)
        if h1 is not None and (h0 is None or h1 < h0):
            earlier.add(t)
scan = []
nlost = nlater = nharm = ninh = 0
for a, b, kind in edges:
    ra, rb = roles_of(a), roles_of(b)
    lo = lost(ra, rb)
    later = (ucol(b) or 0) > (ucol(a) or 0)
    others = [x for x in L(U[a], 'UnitUpgrades')] if (kind == 'merge') else []
    tail = (' | live targets kept: %s' % (','.join(others) if others else 'NONE (line end; the new unit becomes its only target)')) if kind == 'merge' else ''
    if not lo:
        flag = 'ok'
    elif kind == 'merge' and a not in earlier:
        flag = 'ok (optional upgrade, source not hidden earlier; would lose: %s)' % '; '.join(lo)
        nharm += 1
    else:
        inh = set()
        if kind == 'own':
            # hidden only when ALL targets are available: a role kept by another target is not lost
            for o in P[a]['to']:
                if o != b:
                    inh |= (lkeys(lost(ra, rb)) - lkeys(lost(ra, roles_of(o))))
        if kind == 'own':
            # the unit is hidden when ALL its targets are available; if a live source / the clone already
            # upgrades into one of those targets with the same loss, the live line loses it at that point anyway
            for s in [x for x in P[a]['frm'] if x in U] + [P[a]['clone']]:
                for o in P[a]['to']:
                    if o in U and o in L(U[s], 'UnitUpgrades'):
                        inh |= lkeys(lost(roles_live(U[s]), roles_of(o)))
        if lo and lkeys(lo) <= inh:
            flag = 'ok (inherited: the live edge of its source / clone to the same target loses the same: %s)' % '; '.join(lo)
            ninh += 1
        else:
            flag = 'ROLE LOST: ' + '; '.join(lo)
            nlost += 1
    if not later:
        nlater += 1
        flag += ' ; TARGET NOT LATER'
    scan.append('%-5s %-40s x%-4s -> %-40s x%-4s %s%s' % (kind, a, ucol(a), b, ucol(b), flag, tail))
# planned units: are they trainable at their own column (no target at or before it)?
for t in P:
    for cat in P[t]['cats'][:1]:
        h = hidden_from(t, g1, cat)
        if h is not None and h <= P[t]['col']:
            nbad += 1
            hid.append('%-40s x%-4s planned unit hidden at its own column (x%s) NEVER TRAINABLE' % (t, P[t]['col'], h))

with io.open(os.path.join(OUT, 'role_scan_r11.txt'), 'w', encoding='utf-8') as f:
    f.write('# Round 11 units plan - role scan (role_scan.py checks) and upgrade-hiding simulation\n')
    f.write('# generated by units\\_work\\build_plan.py from live_units.pkl (live game as loaded) + plan_rows.py\n')
    f.write('# planned units are scanned with their CLONE\'s role tags and their own map categories (authors keep them)\n')
    f.write('# hiding model: CvCity::allUpgradesAvailable (CvCity.cpp 2026-2131) with tech columns only; bonus / building\n')
    f.write('#   gates ignored (a gated target hides later or never, so the columns below are the EARLIEST possible)\n\n')
    f.write('== edges: %d (merge = edge from a live unit into a planned one, own = the planned unit\'s own list)\n' % len(edges))
    f.write('\n'.join(scan) + '\n\n')
    f.write('== hiding: live units that get a merge edge (per map category of the unit)\n')
    f.write('\n'.join(hid) + '\n\n')
    f.write('RESULT: %d edges, %d with a role lost, %d with a target not later, %d hidden-line faults '
            '(EARLIER / NEVER TRAINABLE); accepted: %d optional merges whose source keeps its old hiding column, '
            '%d losses inherited from the live line\n' % (len(edges), nlost, nlater, nbad, nharm, ninh))
print('slots', len(P), dict(collections.Counter(p['batch'] for p in P.values())))
print('PROBLEMS %d' % len(probs))
for x in probs:
    print('  ' + x)
print('NOTES %d' % len(notes))
for x in notes:
    print('  ' + x)
print('ROLE SCAN: %d edges, %d role lost, %d not later, %d hiding faults' % (len(edges), nlost, nlater, nbad))
