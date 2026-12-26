# -*- coding: utf-8 -*-
"""READ-ONLY role scan + upgrade-hiding simulation for batch UD, on the STAGED XML (not on the plan's clone guess).

For every upgrade edge that touches a UD unit (own lists and merge entries) it compares what the source does with
what the target does (the checks of content/r8/review/_work/r8-rev-units/role_scan.py and of the round-11 planner's
build_plan.py, plus two finer ones: every healed unit class and every property type of the source must survive in
the target). A trainable target hides its source (CvCity::canTrain 2301 -> allUpgradesAvailable, CvCity.cpp
2026-2131): a target that lacks a role of the source takes that role out of the build list.
Hiding simulation: allUpgradesAvailable with tech columns only, in the LIVE grid and in the round-11 grid
(content/r11/weave/grid_after.tsv); gates are listed per edge for the hand check in notes_UD.md.
python role_scan_ud.py   -> prints the scan; last line RESULT ..."""
import os, re, sys
from lxml import etree
from live_ud import load, ln, kids
import gen_ud as G

LIVE = load('UnitInfo')
path = os.path.join(G.UD, 'Modules', 'Horizons', 'Horizons_UD_CIV4UnitInfos.xml')
def _entries(p):
    root = G.strip_ns(etree.parse(p, etree.XMLParser(remove_comments=True)).getroot())
    return dict(((u.find('Type').text or '').strip(), u) for u in root.iter('UnitInfo'))


NEW = _entries(path)
mpath = os.path.join(G.UD, 'Modules', 'Horizons', 'zDepend_Horizons_UD_CIV4UnitInfos.xml')
MERGE = _entries(mpath)


def el(t):
    return NEW.get(t) if t in NEW else LIVE.get(t)


def v(e, tag):
    c = G.child(e, tag)
    if c is None:
        return ''
    if kids(c):
        return ' '.join((x.text or '').strip() for x in c.iter() if ln(x) and not kids(x) and (x.text or '').strip())
    return (c.text or '').strip()


def L(e, tag):
    c = G.child(e, tag)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c.iter() if ln(x) and not kids(x) and (x.text or '').strip()]


def num(s):
    try:
        return int(s)
    except (TypeError, ValueError):
        return 0


def ucol(t, grid):
    e = el(t)
    techs = [v(e, 'PrereqTech')] + [x for x in L(e, 'TechTypes') if x.startswith('TECH_')]
    cols = [grid.get(x) for x in techs if x]
    cols = [c for c in cols if c is not None]
    return max(cols) if cols else None


def heals(e):
    c = G.child(e, 'HealUnitCombatTypes')
    out = {}
    if c is not None:
        for h in kids(c):
            out[v(h, 'UnitCombatType')] = num(v(h, 'iHeal'))
    return out


def propset(e):
    c = G.child(e, 'PropertyManipulators')
    out = {}
    if c is not None:
        for s in kids(c):
            if v(s, 'GameObjectType') == 'GAMEOBJECT_CITY':
                out[v(s, 'PropertyType')] = num(v(s, 'iAmountPerTurn'))
    return out


def roles(t):
    e = el(t)
    return {'ai': v(e, 'DefaultUnitAI').replace('UNITAI_', ''),
            'ais': set(x.replace('UNITAI_', '') for x in L(e, 'UnitAIs') if x.startswith('UNITAI_')),
            'props': propset(e), 'invest': num(v(e, 'iInvestigation')), 'intercept': num(v(e, 'iInterceptionProbability')),
            'cargo': num(v(e, 'iCargo')), 'specialcargo': v(e, 'SpecialCargo'), 'heals': heals(e),
            'builds': set(L(e, 'Builds')), 'trade': num(v(e, 'iBaseTrade')), 'cats': set(L(e, 'MapCategoryTypes')),
            'bombard': num(v(e, 'iBombardRate')), 'collateral': num(v(e, 'iCollateralDamage')),
            'aircombat': num(v(e, 'iAirCombat')), 'actions': G.child(e, 'Actions') is not None,
            'domain': v(e, 'Domain'), 'drop': num(v(e, 'iDropRange')), 'esp': num(v(e, 'iEspionagePoints'))}


KEY = {'COUNTER', 'CITY_DEFENSE', 'ATTACK_CITY', 'COLLATERAL', 'ESCORT_SEA', 'ATTACK_SEA', 'ASSAULT_SEA', 'DEFENSE_AIR',
       'ATTACK_AIR', 'CARRIER_SEA', 'MISSILE_CARRIER_SEA', 'EXPLORE', 'EXPLORE_SEA', 'HUNTER', 'PROPERTY_CONTROL', 'HEALER',
       'HEALER_SEA', 'INVESTIGATOR', 'WORKER', 'WORKER_SEA', 'SETTLER_SEA', 'PARADROP', 'SPY', 'INFILTRATOR'}


def lost(a, c):
    out = []
    for p, x in a['props'].items():
        if p not in c['props'] or (c['props'][p] > 0) != (x > 0):
            out.append('property %s' % p)
    if a['invest'] and not c['invest']:
        out.append('investigation %d' % a['invest'])
    if a['intercept'] and a['intercept'] > c['intercept'] + 15:
        out.append('interception %d -> %d' % (a['intercept'], c['intercept']))
    if a['cargo'] and not c['cargo']:
        out.append('cargo %d' % a['cargo'])
    for h, x in a['heals'].items():
        if x and c['heals'].get(h, 0) < 0.6 * x:
            out.append('healing %s %d -> %d' % (h.replace('UNITCOMBAT_HEALS_AS_', ''), x, c['heals'].get(h, 0)))
    if a['builds'] and not c['builds']:
        out.append('builds')
    elif a['builds'] - c['builds']:
        out.append('builds %d missing (%s)' % (len(a['builds'] - c['builds']), ','.join(sorted(a['builds'] - c['builds']))[:80]))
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
    if a['actions'] and not c['actions']:
        out.append('outcome actions')
    if a['specialcargo'] and a['cargo'] and a['specialcargo'] != c['specialcargo']:
        out.append('special cargo %s -> %s' % (a['specialcargo'], c['specialcargo'] or '-'))
    if a['domain'] and c['domain'] and a['domain'] != c['domain']:
        out.append('domain %s -> %s' % (a['domain'], c['domain']))
    if a['drop'] and not c['drop']:
        out.append('drop range %d' % a['drop'])
    gone = sorted((a['ais'] - c['ais']) & KEY)
    if gone:
        out.append('UnitAIs lost %s' % ','.join(gone))
    return out


def gates(t):
    e = el(t)
    g = []
    for tag in ('BonusType', 'PrereqBonuses', 'TrainCondition', 'PrereqOrBuildings', 'PrereqAndBuildings'):
        x = v(e, tag).replace('GOM_BONUS ', '')
        if x:
            g.append('%s=%s' % ({'BonusType': 'bonus', 'PrereqBonuses': 'orbonus', 'TrainCondition': 'cond',
                                 'PrereqOrBuildings': 'orbld', 'PrereqAndBuildings': 'andbld'}[tag], x.replace(' ', ',')))
    return '; '.join(g) or 'none'


# ------------------------------------------------------------------ the graph before / after
def ups(t, after):
    e = el(t)
    u = [x for x in L(e, 'UnitUpgrades') if x in LIVE or x in NEW]
    if after and t in MERGE:
        u += [x for x in L(MERGE[t], 'UnitUpgrades') if x not in u]
    sup = set(L(e, 'SupersedingUnits'))
    return [x for x in u if x not in sup]


def hidden_from(t, after, grid, cat='MAPCATEGORY_EARTH'):
    if not after and t in NEW:
        return None
    memo = {}

    def avail(u, X):
        if (u, X) in memo:
            return memo[(u, X)]
        memo[(u, X)] = False
        us = ups(u, after) if (after or u not in NEW) else []
        c = ucol(u, grid)
        cs = L(el(u), 'MapCategoryTypes')
        r = (bool(us) and any(avail(w, X) for w in us)) or (c is not None and c <= X and (not cs or cat in cs))
        memo[(u, X)] = r
        return r
    c0 = ucol(t, grid) or 0
    for X in range(c0, 200):
        memo.clear()
        us = ups(t, after)
        if us and all(avail(w, X) for w in us):
            return X
    return None


edges = []
for t, e in NEW.items():
    for x in L(e, 'UnitUpgrades'):
        edges.append((t, x, 'own'))
for t, m in MERGE.items():
    for x in L(m, 'UnitUpgrades'):
        edges.append((t, x, 'merge'))

GRIDS = (('live', G.LIVE_COL), ('r11', G.NEW_COL))
nlost = nlater = nhide = 0
print('== edges: %d' % len(edges))
for a, b, kind in edges:
    ra, rb = roles(a), roles(b)
    lo = lost(ra, rb)
    others = [x for x in L(el(a), 'UnitUpgrades') if x != b] if kind == 'merge' else [x for x in L(NEW[a], 'UnitUpgrades') if x != b]
    # hidden only when ALL targets are available: a role kept by another target is not lost
    lo_eff = [x for x in lo if all(x in lost(ra, roles(o)) for o in others)]
    inh = ''
    if lo_eff and kind == 'own':
        # inherited: the clone / a live source already loses the same role on one of its own live edges, so the
        # live line drops it at that point anyway (the planner's rule, widened to any live target of the clone)
        clone = [s['src'] for s in G.UNITS if s['type'] == a][0]
        srcs = [clone] + [s for s, m in MERGE.items() if a in L(m, 'UnitUpgrades')]
        ks = lambda x: re.split(r' \d| [A-Z_]{4,}| \(| ->', x)[0]
        live_lost = set()
        for s in srcs:
            for o in ups(s, False):
                live_lost |= set(ks(y) for y in lost(roles(s), roles(o)))
        if all(ks(x) in live_lost for x in lo_eff):
            inh = 'ok (inherited from the live line %s: %s)' % (','.join(srcs), '; '.join(lo_eff))
            lo_eff = []
    cols = []
    for gname, grid in GRIDS:
        ca, cb = ucol(a, grid), ucol(b, grid)
        if ca is None or cb is None or not cb > ca:
            nlater += 1
            cols.append('%s %s->%s NOT LATER' % (gname, ca, cb))
        else:
            cols.append('%s x%s->x%s' % (gname, ca, cb))
    if kind == 'merge':
        hid = []
        for gname, grid in GRIDS:
            h0, h1 = hidden_from(a, False, grid), hidden_from(a, True, grid)
            mark = 'same' if h1 == h0 else ('later' if (h0 is not None and (h1 is None or h1 > h0)) else 'EARLIER' if h0 is not None else 'first target')
            hid.append('%s hidden x%s -> x%s %s' % (gname, h0, h1, mark))
        hidtxt = '; '.join(hid)
    else:
        hidtxt = ''
    if lo_eff:
        # a loss on a merge edge harms only if the source is hidden earlier than today
        if kind == 'merge' and 'EARLIER' not in hidtxt and 'first target' not in hidtxt:
            flag = 'ok (optional edge, source not hidden earlier; would lose: %s)' % '; '.join(lo_eff)
        else:
            flag = 'ROLE LOST: ' + '; '.join(lo_eff)
            nlost += 1
    else:
        flag = inh or ('ok' + (' (losses covered by other targets: %s)' % '; '.join(lo) if lo else ''))
    print('%-5s %-36s -> %-36s %s | %s' % (kind, a, b, ', '.join(cols), flag))
    if hidtxt:
        print('      %s | other targets kept: %s' % (hidtxt, ','.join(others) or 'NONE (line end)'))
        if 'EARLIER' in hidtxt:
            nhide += 1
    print('      gates %s: %s' % (a, gates(a)))
    print('      gates %s: %s' % (b, gates(b)))

print('== the new units: hidden at their own column?')
for t in NEW:
    for gname, grid in GRIDS:
        h = hidden_from(t, True, grid)
        c = ucol(t, grid)
        if h is not None and h <= c:
            nhide += 1
            print('NEVER TRAINABLE %s %s: x%s hidden x%s' % (t, gname, c, h))
# review r11-rev-u2: DECISIONS_R11 10, last ruling - a unit is trainable for at least 8 columns of the NEW grid before
# all its upgrade targets are available; also live line ends that get their first target from this batch.
nwin = 0
print('== windows on the round-11 grid (8-column rule)')
for t in list(NEW) + [m for m in MERGE if hidden_from(m, False, G.NEW_COL) is None]:
    h = hidden_from(t, True, G.NEW_COL)
    c = ucol(t, G.NEW_COL)
    w = None if h is None else h - c
    bad = w is not None and w < 8
    nwin += 1 if bad else 0
    print('%-8s %-36s x%-4s hidden from x%-5s window %s%s' % ('new' if t in NEW else 'live', t, c, h, w if w is not None else '-',
                                                             '  WINDOW < 8' if bad else ''))
print('RESULT: %d edges, %d with a role lost, %d not later, %d hidden-line faults, %d windows under 8 columns'
      % (len(edges), nlost, nlater, nhide, nwin))
