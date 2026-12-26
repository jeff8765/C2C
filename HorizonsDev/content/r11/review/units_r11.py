# -*- coding: utf-8 -*-
"""Round 11 integration: ONE role scan and ONE window check over every round-11 unit together (read-only).

Units: every UnitInfo of every registry batch's Horizons_<B>_CIV4UnitInfos.xml (own tags, as staged); merge edges:
every batch's zDepend_Horizons_<B>_CIV4UnitInfos.xml UnitUpgrades; live units and their upgrade graph: the units
planner's snapshot of the installed game (content\\r11\\units\\_work\\live_units.pkl via common.py).  Columns: the
final round-11 grid (content\\r11\\weave\\grid_after.tsv, through staging\\UB\\_work\\cols_ub.py, imported read-only).

Hiding model = CvCity::allUpgradesAvailable (CvCity.cpp 2301, recursive) on technology columns, per map category
(the unit's first category) - the model of every unit batch's role_scan_<b>.py, run once on the WHOLE graph:
  * every edge (own or merge): roles the target loses (inherited / sibling-covered losses excused as in the batch
    scans), target not later, gates the target has and the source lacks (listed);
  * every live source of a merge edge: hidden earlier than without round 11, or never trainable = FAULT;
  * every round-11 unit: window = first column at which ALL its upgrade targets are available - its column; under 8 =
    WINDOW fault (DECISIONS_R11 10, general rule);
  * copies: two round-11 units cloned from the same unit, at the same column, with the same default AI = DUPLICATE;
  * WN builds (decision 15): the listed worker units carry the WN builds whose technology is not later than the
    unit's last trainable column (its own column + window, or the end of the grid).
Writes content\\r11\\review\\UNITS_R11.txt; last line RESULT ...
"""
import csv
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, os.path.join(R11, 'units', '_work'))
from common import U, L, num  # noqa: E402
import live_units as LU  # noqa: E402
sys.path.insert(0, os.path.join(HZ, 'staging', 'UB', '_work'))
import cols_ub as C  # noqa: E402

WINDOW = 8
codes = []
for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = l.split('\t')
    if c and c[0] and not (len(c) > 3 and c[3].startswith('dropped')):
        codes.append(c[0])

P, ORIGIN, CLONE = {}, {}, {}
MERGE = {}           # live (or other) Type -> [targets added by merge entries]
MERGE_BY = {}
for b in codes:
    mod = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons')
    f = os.path.join(mod, 'Horizons_%s_CIV4UnitInfos.xml' % b)
    if os.path.exists(f):
        recs = {}
        LU.scan([f], lambda p: b, recs, {'UnitInfo'})
        for (k, t), r in recs.items():
            P[t] = r
            ORIGIN[t] = b
        s = io.open(f, encoding='utf-8').read()
        for m in re.finditer(r'<!--\s*([^:<>]*?):\s*clone of (UNIT_\w+)', s):
            CLONE[m.group(1).strip()] = m.group(2)
        for m in re.finditer(r'<Type>(UNIT_\w+)</Type>', s):
            pass
    zf = os.path.join(mod, 'zDepend_Horizons_%s_CIV4UnitInfos.xml' % b)
    if os.path.exists(zf):
        mrecs = {}
        LU.scan([zf], lambda p: b, mrecs, {'UnitInfo'})
        for (k, t), r in mrecs.items():
            ups = L(r, 'UnitUpgrades')
            if ups:
                MERGE.setdefault(t, [])
                for u in ups:
                    if u not in MERGE[t]:
                        MERGE[t].append(u)
                        MERGE_BY[(t, u)] = b
            if L(r, 'Builds'):
                r2 = MERGE_BY.setdefault(('BUILDS', t), [])
                r2 += [x for x in L(r, 'Builds') if x not in r2]


def text_name(t):
    return P[t].get('Description', '') if t in P else ''


# clone by display name in the comment -> map to Type via the Description text key's tail is unreliable; use order
def clone_of(t):
    r = P[t]
    # the comment names the display name; match it against the Type's tail
    tail = t.replace('UNIT_HZ_', '').replace('_', ' ').lower()
    for name, cl in CLONE.items():
        if re.sub(r'[^a-z ]', '', name.lower()).replace('  ', ' ').strip() == re.sub(r'[^a-z ]', '', tail).strip():
            return cl
    for name, cl in CLONE.items():
        if re.sub(r'[^a-z]', '', name.lower()) == re.sub(r'[^a-z]', '', tail):
            return cl
    return r.get('_clone', '?')


NOTECH = []
for t, r in P.items():
    tl = [x for x in [r.get('PrereqTech')] + L(r, 'TechTypes') if x and x != 'NONE']
    if not tl:
        NOTECH.append('%s (%s)' % (t, ORIGIN[t]))
    r['_col'] = max(C.newcol(x) for x in tl) if tl else 0

_UC = {}


def rec(t):
    return P[t] if t in P else U.get(t)


def ucol(t):
    if t in P:
        return P[t]['_col']
    if t not in U:
        return None
    if t not in _UC:
        _UC[t] = C.ucol_new(t) if U[t]['_status'] == 'ok' else None
    return _UC[t]


# role helpers: the batch scans' own (role_scan_ub.py), copied by reading - identical logic
_rs = io.open(os.path.join(HZ, 'staging', 'UB', '_work', 'role_scan_ub.py'), encoding='utf-8').read()
_ns = {'L': L, 'num': num, 're': re}
exec(compile(_rs[_rs.index('KEY = {'):_rs.index('# ------------------------------------------------------------- edges')],
             'role_scan_ub.py (helpers)', 'exec'), _ns)
roles, lost, gates = _ns['roles'], _ns['lost'], _ns['gates']

UP = dict((t, [u for u in L(r, 'UnitUpgrades') if u in U and U[u]['_status'] == 'ok' and u not in L(r, 'SupersedingUnits')])
          for t, r in U.items())


def graph(with_r11):
    g = dict((t, list(v)) for t, v in UP.items())
    if with_r11:
        for t, r in P.items():
            g[t] = [x for x in L(r, 'UnitUpgrades') if x in P or x in U]
        for s, ts in MERGE.items():
            g[s] = g.get(s, []) + [x for x in ts if x not in g.get(s, [])]
    return g


def cats(t):
    return L(rec(t), 'MapCategoryTypes') if rec(t) else []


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


FROM = {}
for s, ts in MERGE.items():
    for t in ts:
        FROM.setdefault(t, []).append(s)
for t, r in P.items():
    for u in L(r, 'UnitUpgrades'):
        FROM.setdefault(u, []).append(t)

edges = []
missing = []
for s, ts in MERGE.items():
    for t in ts:
        if rec(s) is None or rec(t) is None:
            missing.append('merge %s -> %s (%s): %s unknown' % (s, t, MERGE_BY.get((s, t)), s if rec(s) is None else t))
            continue
        edges.append((s, t, 'merge:' + MERGE_BY.get((s, t), '?')))
for t, r in P.items():
    for u in L(r, 'UnitUpgrades'):
        if rec(u) is None:
            missing.append('own %s -> %s (%s): target unknown' % (t, u, ORIGIN[t]))
            continue
        edges.append((t, u, 'own:' + ORIGIN[t]))

g0, g1 = graph(False), graph(True)
out, nlost, nlater, nbad, ninh, ngate = [], 0, 0, 0, 0, 0
for a, b, kind in sorted(edges, key=lambda e: (ucol(e[0]) or 0, e[0])):
    ra, rb = roles(rec(a)), roles(rec(b))
    lo = lost(ra, rb)
    flag = 'ok'
    if lo:
        inh = set()
        for s in ([a] if a in U else []) + [x for x in FROM.get(a, []) if x in U]:
            if b in L(U[s], 'UnitUpgrades') or s != a:
                inh |= set(lost(roles(U[s]), rb))
        if a in P:
            todo, seen = list(FROM.get(a, [])), set()
            while todo:
                s = todo.pop()
                if s in seen:
                    continue
                seen.add(s)
                if s in P:
                    todo += FROM.get(s, [])
                elif s in U and b in L(U[s], 'UnitUpgrades'):
                    inh |= set(lost(roles(U[s]), rb))
        if kind.startswith('merge') and a in U:
            others = L(U[a], 'UnitUpgrades')
            h0 = hidden_from(a, g0, (cats(a) or ['MAPCATEGORY_EARTH'])[0])
            h1 = hidden_from(a, g1, (cats(a) or ['MAPCATEGORY_EARTH'])[0])
            if others and h0 is not None and h1 is not None and h1 >= h0:
                flag = 'ok (optional upgrade, source not hidden earlier; would lose: %s)' % '; '.join(lo)
        if flag == 'ok':
            rest = [x for x in lo if x not in inh]
            sib = [c for c in g1.get(a, []) if c != b and rec(c)]
            covered = [x for x in rest if any(x not in lost(ra, roles(rec(c))) for c in sib)]
            rest = [x for x in rest if x not in covered]
            if not rest and covered:
                flag = 'ok (kept by a sibling target: %s)' % '; '.join(covered)
                ninh += 1
            elif not rest:
                flag = 'ok (inherited from the live line: %s)' % '; '.join(lo)
                ninh += 1
            else:
                flag = 'ROLE LOST: ' + '; '.join(rest)
                nlost += 1
    if not (ucol(b) or 0) > (ucol(a) or 0):
        flag += ' ; TARGET NOT LATER'
        nlater += 1
    extra = sorted(gates(rec(b)) - gates(rec(a)))
    if extra:
        ngate += 1
    out.append('%-10s %-40s x%-4s -> %-40s x%-4s %s%s' % (kind, a, ucol(a), b, ucol(b), flag,
                                                          (' | target gates the source lacks: ' + '; '.join(extra)) if extra else ''))

hid = []
for t in sorted(MERGE):
    if t not in U:
        continue
    for cat in (cats(t) or ['MAPCATEGORY_EARTH']):
        h0, h1 = hidden_from(t, g0, cat), hidden_from(t, g1, cat)
        mark = 'same' if h0 == h1 else 'later (a second target)'
        if h1 is not None and (h0 is None or h1 < h0):
            mark = 'EARLIER' if h0 is not None else 'newly hidden (line end gets its first target)'
        if h1 is not None and h1 <= (ucol(t) or 0):
            mark = 'NEVER TRAINABLE'
        if mark in ('EARLIER', 'NEVER TRAINABLE'):
            nbad += 1
        if mark == 'newly hidden (line end gets its first target)' and h1 - (ucol(t) or 0) < WINDOW:
            mark += ' - LIVE WINDOW %d' % (h1 - (ucol(t) or 0))
        hid.append('LIVE %-40s x%-4s %-12s hidden from x%s before, x%s after: %s' % (
            t, ucol(t), cat.replace('MAPCATEGORY_', ''), h0, h1, mark))
# live units that are upgrade targets of NOTHING new but whose whole line changed: covered by the merge sources above
nwin = 0
WIN = {}
for t in sorted(P, key=lambda x: (ORIGIN[x], x)):
    for cat in (cats(t) or ['MAPCATEGORY_EARTH'])[:1]:
        h = hidden_from(t, g1, cat)
        WIN[t] = h
        if h is not None and h <= ucol(t):
            nbad += 1
            hid.append('NEW  %-40s %s x%-4s NEVER TRAINABLE (hidden at x%s)' % (t, ORIGIN[t], ucol(t), h))
        else:
            w = 'no upgrade target' if not g1.get(t) else ('never hidden' if h is None else 'window %d' % (h - ucol(t)))
            if h is not None and h - ucol(t) < WINDOW:
                nwin += 1
                w += ' WINDOW UNDER %d COLUMNS' % WINDOW
            hid.append('NEW  %-40s %s x%-4s hidden from x%s: %s' % (t, ORIGIN[t], ucol(t), h, w))

# copies of the same clone at the same column with the same role
dup = {}
for t in P:
    # a world-unique formation (UM, iMaxGlobalInstances 1, never upgrades - decision 7.3) is not the same role as a
    # trainable line unit of the same clone
    uniq = 'world-unique' if num(P[t].get('iMaxGlobalInstances'), 0) > 0 else ''
    cl = clone_of(t)
    if cl == '?' and ucol(t):          # no clone comment: compare by combat class instead (a looser test)
        cl = 'combat ' + (P[t].get('Combat') or '?')
    key = (cl, ucol(t), (P[t].get('DefaultUnitAI') or '') + (' ' + uniq if uniq else ''))
    dup.setdefault(key, []).append(t)
dups = ['%s x%s %s: %s' % (k[0], k[1], k[2], ', '.join('%s (%s)' % (t, ORIGIN[t]) for t in v))
        for k, v in sorted(dup.items(), key=lambda kv: str(kv[0])) if len(v) > 1 and k[0] != '?']
unknown_clone = sorted(t for t in P if clone_of(t) == '?')

# WN builds (decision 15)
WN_LAND = ['BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_CATTLE_RANCH', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_POLDER',
           'BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_SALTPETRE_BEDS']
WN_SEA = ['BUILD_HZ_BREAKWATER', 'BUILD_HZ_HYDROPHONE_ARRAY']
LISTED = {'UNIT_HZ_TUNNEL_BORING_CREW': WN_LAND, 'UNIT_HZ_FABRI': WN_LAND, 'UNIT_HZ_CANDANGOS': WN_LAND,
          'UNIT_HZ_CORVEE_LABOURERS': WN_LAND, 'UNIT_HZ_STEAM_SHOVEL_CREW': WN_LAND, 'UNIT_HZ_SWARM_BUILDERS': WN_LAND,
          'UNIT_HZ_UTILITY_FOG_CREW': WN_LAND, 'UNIT_HZ_NANOFACTORY_CREW': WN_LAND,
          'UNIT_HZ_GADITAN_HIPPOS': WN_SEA, 'UNIT_HZ_STEAM_TRAWLER': WN_SEA, 'UNIT_HZ_URINATORES': WN_SEA,
          'UNIT_HZ_BUCKET_DREDGER': WN_SEA, 'UNIT_HZ_PLATFORM_SUPPLY_VESSEL': WN_SEA,
          'UNIT_HZ_COMBAT_ENGINEER_VEHICLE': []}
BTECH = {}
_bf = os.path.join(HZ, 'staging', 'WN', 'Modules', 'Horizons', 'Horizons_WN_CIV4BuildInfos.xml')
_bs = re.sub(r'<!--.*?-->', '', io.open(_bf, encoding='utf-8').read(), flags=re.S)
for m in re.finditer(r'<BuildInfo>.*?</BuildInfo>', _bs, re.S):
    ty = re.search(r'<Type>(\w+)</Type>', m.group(0)).group(1)
    te = re.search(r'<PrereqTech>(\w+)</PrereqTech>', m.group(0)).group(1)
    BTECH[ty] = C.newcol(te)
wn = []
nwn = 0
for t, want in LISTED.items():
    if t not in P:
        wn.append('%-36s NOT STAGED' % t)
        nwn += 1
        continue
    last = (WIN.get(t) - 1) if WIN.get(t) else 999
    has = set(L(P[t], 'Builds'))
    reach = [x for x in want if BTECH[x] <= last]
    miss = [x for x in reach if x not in has]
    extra = [x for x in has if x.startswith('BUILD_HZ_') and x in BTECH and x not in want]
    if t == 'UNIT_HZ_COMBAT_ENGINEER_VEHICLE':
        extra = [x for x in has if x in BTECH]
    if miss or extra:
        nwn += 1
    wn.append('%-36s %s x%s-%s carries %d of %d reachable WN builds%s%s%s' % (
        t, ORIGIN[t], ucol(t), last if last != 999 else 'end', len([x for x in reach if x in has]), len(reach),
        (' MISSING ' + ' '.join(miss)) if miss else '', (' UNEXPECTED ' + ' '.join(extra)) if extra else '',
        ('; out of reach: ' + ' '.join('%s(x%d)' % (x, BTECH[x]) for x in want if x not in reach)) if len(reach) < len(want) else ''))

res = ('RESULT: %d round-11 units, %d edges (%d merge), %d with a role lost, %d with a target not later, %d hidden-line '
       'faults (EARLIER / NEVER TRAINABLE), %d windows under %d columns, %d duplicate copies, %d unknown edge ends, '
       '%d WN build faults; %d losses excused (inherited / sibling), %d edges with target gates (listed)'
       % (len(P), len(edges), len([e for e in edges if e[2].startswith('merge')]), nlost, nlater, nbad, nwin, WINDOW,
          len(dups), len(missing), nwn, ninh, ngate))
with io.open(os.path.join(HERE, 'UNITS_R11.txt'), 'w', encoding='utf-8') as f:
    f.write('# round 11 - one role scan + window check over every round-11 unit (units_r11.py)\n\n')
    f.write('== edges\n' + '\n'.join(out) + '\n\n== hiding and windows\n' + '\n'.join(hid) + '\n\n== duplicate copies '
            '(same clone, column, default AI)\n' + ('\n'.join(dups) or '(none)') + '\n\nunits whose clone comment was not '
            'found: ' + (' '.join(unknown_clone) or 'none') + '\n\n== unknown edge ends\n' + ('\n'.join(missing) or '(none)')
            + '\n\nunits without a technology (column 0; great people / executives): ' + (' '.join(NOTECH) or 'none')
            + '\n\n== WN builds (decision 15)\n' + '\n'.join(wn) + '\n\n' + res + '\n')
print(res)
for x in [l for l in hid if 'WINDOW UNDER' in l or 'NEVER' in l or 'EARLIER' in l] + [l for l in out if 'ROLE LOST' in l or 'NOT LATER' in l] + dups + missing + [w for w in wn if 'MISSING' in w or 'UNEXPECTED' in w or 'NOT STAGED' in w]:
    print('  ' + x[:220])
