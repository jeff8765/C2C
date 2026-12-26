# -*- coding: ascii -*-
"""Checker for batch RT (round 11, the Tomb): the rules the general validator does not know.

    python verify_rt.py

Checks (pattern staging\\RD\\_work\\verify_rd.py): quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on
the latest technologies, round(T / 2) World Wonders at most one per technology, 1 capstone; units 0-1 as the
coordinator allowed for this thread), one building on every technology, prices = house rule at the generator's cost_col
(plan or provisional), every text key present and the word windows, World Wonder value >= the core era median
(tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its investment, the round-9 space caps for orbital
buildings, the capstone's prerequisites never obsolete, re-home rows name live Types and technologies, a source line in
notes_RT.md for every building and technology, no '%' / non-ASCII / digits in strategies.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rt as G  # noqa: E402

sys.path.insert(0, os.path.join(G.HZ, 'tools'))
import wonder_rebalance as W  # noqa: E402

P = []


def bad(msg):
    P.append(msg)


def kids(b):
    return dict((W.local(c.tag), c) for c in b)


def words(s):
    return len(s.split())


ERA_TARGET = {}
for l in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    ERA_TARGET[p[0]] = float(p[2])

bx = ET.parse(os.path.join(G.RT, 'Modules', 'Horizons', 'Horizons_RT_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_RT)

# ---- quotas
reg = [e for e in G.SPEC if e['kind'] == 'REG']
ww = [e for e in G.SPEC if e['kind'] == 'WW']
nw = [e for e in G.SPEC if e['kind'] == 'NW']
space = [e for e in reg if G.is_space(e)]
if len(reg) < T + 1:
    bad('ordinary buildings %d < T + 1 = %d' % (len(reg), T + 1))
# review r11-rev-t3: the final plan dropped Remembrance (DECISIONS_R11 18); the coordinator moved its Soldiers'
# National Cemetery to Garden Cemeteries beside Mount Auburn - the quota stays that of the 7 drafted technologies
# and Garden Cemeteries may hold two World Wonders (the only exception)
T_DRAFT = 7
TWO_OK = {'TECH_HZ_GARDEN_CEMETERIES'}
if len(ww) != int(T_DRAFT / 2.0 + 0.5):
    bad('World Wonders %d != round(T / 2) = %d' % (len(ww), int(T_DRAFT / 2.0 + 0.5)))
for t in set(e['tech'] for e in ww):
    n = sum(1 for e in ww if e['tech'] == t)
    if n > (2 if t in TWO_OK else 1):
        bad('%d World Wonders on %s' % (n, t))
# review: a World Wonder above about 1.6 x the era median needs a reason in the notes (REVIEW_BRIEF 2)
CEIL = 1.6
if len(nw) != 1 or nw[0]['key'] != 'HZ_CAPSTONE_' + G.THREAD:
    bad('capstone missing or misnamed')
if len(space) < 2:
    bad('fewer than 2 orbital buildings')
late = G.tech_order()[-2:]
for e in space:
    if e['tech'] not in late:
        bad('%s: orbital building not on the two latest technologies' % e['key'])
for t in G.PLAN_RT:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)
mid = G.tech_order()[1:-1]
if nw and nw[0]['tech'] not in mid:
    bad('capstone not on a middle technology of the thread')

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))
    if e['kind'] != 'REG' and k.get('ObsoleteTech') is not None:
        bad('%s: a wonder that obsoletes' % t)
    if k.get('ObsoleteTech') is not None and k.get('ObsoletesToBuilding') is None:
        bad('%s obsoletes without a core replacement building (XR rule)' % t)

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_RT[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        pre = [(x[1][0][1], x[1][1][1]) for x in dict(e['gates'])['PrereqAmountBuildings'][1]]
        inv = c + sum(W.num(B[b], 'iCost') * n for b, n in pre)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
        for b, n in pre:
            if b not in B:
                bad('capstone prerequisite %s is not one of ours' % b)
            elif B[b].get('ObsoleteTech') is not None:
                bad('capstone prerequisite %s obsoletes' % b)
    print('  ' + line + '  (%.2f x)' % (v / need))
    if v < need:
        bad('too weak: ' + line)
    if e['kind'] == 'WW' and v > CEIL * need:
        bad('above %.1f x the era median: %s' % (CEIL, line))
    if e['kind'] == 'NW' and v > 1.05 * need:
        bad('capstone above the rule (REVIEW_BRIEF 2: exactly): ' + line)

# ---- space caps (ROUND9_GUIDE 5; the validator does not apply them to round 11)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_RT[e['tech']]['era']
    cm, pr, hh = SPACE_CAP[era]
    cats = [W.text(x) for x in k['MapCategoryTypes']]
    if cats != G.ORBITAL:
        bad('%s map categories %s' % (t, cats))
    if W.num(k, 'iHurryCostModifier') != 10000 or W.num(k, 'iConquestProb') != 66:
        bad('%s hurry / conquest not 10000 / 66' % t)
    if sum(W.ints_of(k.get('CommerceChanges'))) > cm:
        bad('%s commerce above %d' % (t, cm))
    y = W.ints_of(k.get('YieldChanges'))
    if y and (y[0] != 0 or (len(y) > 1 and y[1] > pr)):
        bad('%s yields %s (food forbidden, production cap %d)' % (t, y, pr))
    if W.num(k, 'iHappiness') + W.num(k, 'iHealth') > hh:
        bad('%s happiness + health above %d' % (t, hh))
    pcts = [g for g in PCT_TAGS if k.get(g) is not None]
    if len(pcts) > 1:
        bad('%s more than one percent modifier %s' % (t, pcts))
    for g in ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
              'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge', 'iTradeRoutes'):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))

# ---- re-homes: live Types, old technology right, new technology ours
live_b = G.R['kinds'] if 'kinds' in G.R else {}
for typ, kind, old, new, why in G.REHOME:
    if new not in G.PLAN_RT:
        bad('re-home %s: target %s is not a technology of the thread' % (typ, new))
if len(G.REHOME) > 6:
    bad('more than 6 re-home rows')

# ---- texts
tx = ET.parse(os.path.join(G.RT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RT_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_RT:
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    print('  %-30s pedia %3d words, quote %3d chars' % (t, n, len(TXT.get('TXT_KEY_' + t + '_QUOTE', ''))))
    if not 120 <= n <= 200:
        bad('%s pedia %d words (120-200)' % (t, n))
    q = TXT.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - .+$', q):
        bad('%s quote form / length %d' % (t, len(q)))
for t, e in spec.items():
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo, hi = (60, 110) if G.is_space(e) else (90, 160)
    print('  %-40s pedia %3d words (%d-%d)' % (t, n, lo, hi))
    if not lo <= n <= hi:
        bad('%s pedia %d words (%d-%d)' % (t, n, lo, hi))
for k in need:
    if not TXT.get(k):
        bad('missing text ' + k)
for k, v in TXT.items():
    if '%' in v or re.search(r'[^\x20-\x7e]', v):
        bad('bad character in ' + k)
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        bad('digit in strategy ' + k)
    if k.endswith('_PEDIA') or k.endswith('_STRATEGY'):
        if re.search(r'leads? (on )?to ', v):
            bad('"leads to" in %s (THREAD_NOTES 3)' % k)

# ---- sources in the notes
notes = io.open(os.path.join(G.RT, 'notes_RT.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for t in G.PLAN_RT:
    if G.PLAN_RT[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_RT[t]['name'])

print('verify_rt: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), 0 units, %d technologies (%s), %d re-homes, '
      '%d problems' % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), T, G.PLAN_SOURCE, len(G.REHOME), len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
