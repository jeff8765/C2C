# -*- coding: ascii -*-
"""Checker for batch LB (round 11, the Beacon): the rules the general validator does not know.

    python verify_lb.py

Checks: quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on the latest technologies, round(T / 2) World
Wonders at most one per technology, 1 capstone; units 0-2 by the task), one building on every technology, prices =
house rule at the generator's cost_col (plan or provisional), every text key present and the word windows, World
Wonder value >= the core era median (tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its investment
(capstone rule), the round-9 space caps for orbital buildings and the space wonder (ROUND9_GUIDE 5, by hand), named
buildings in bonus lists exist, a source line in notes_LB.md for every building and technology, no '%' / non-ASCII.
Pattern: staging\\RD\\_work\\verify_rd.py.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_lb as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.LB, 'Modules', 'Horizons', 'Horizons_LB_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_LB)

# ---- quotas
reg = [e for e in G.SPEC if e['kind'] == 'REG']
ww = [e for e in G.SPEC if e['kind'] == 'WW']
nw = [e for e in G.SPEC if e['kind'] == 'NW']
space = [e for e in reg if G.is_space(e)]
if len(reg) < T + 1:
    bad('ordinary buildings %d < T + 1 = %d' % (len(reg), T + 1))
if len(ww) != int(T / 2.0 + 0.5):
    bad('World Wonders %d != round(T / 2) = %d' % (len(ww), int(T / 2.0 + 0.5)))
if len(set(e['tech'] for e in ww)) != len(ww):
    bad('two World Wonders on one technology')
if len(nw) != 1 or nw[0]['key'] != 'HZ_CAPSTONE_' + G.THREAD:
    bad('capstone missing or misnamed')
if len(space) < 2:
    bad('fewer than 2 orbital buildings')
late = G.tech_order()[-2:]
for e in space:
    if e['tech'] not in late:
        bad('%s: orbital building not on the two latest technologies' % e['key'])
if not 0 <= len(G.UNITS) <= 2:
    bad('units %d not 0-2' % len(G.UNITS))
for t in G.PLAN_LB:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)
mid = G.tech_order()[1:-1]
if nw and nw[0]['tech'] not in mid:
    bad('capstone not on a middle technology')

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))

# ---- bonus lists and gates name live or own buildings
LIVE_B = set()
for rel in G.R['kinds']['BuildingInfo']['files']:
    try:
        txt = io.open(os.path.join(G.MOD, rel), encoding='utf-8', errors='replace').read()
    except IOError:
        continue
    LIVE_B.update(re.findall(r'<Type>(BUILDING_[A-Z0-9_]+)</Type>', re.sub(r'<!--.*?-->', '', txt, flags=re.S)))
for t, k in B.items():
    for el in k.values():
        for x in el.iter():
            if W.local(x.tag) == 'BuildingType' and x.text not in LIVE_B and x.text not in spec:
                bad('%s names unknown building %s' % (t, x.text))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_LB[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        # review: tools/capstone_plan.py's model - investment = own iCost + prerequisite WONDERS only (here none);
        # trimmed EXACTLY (<= 1.05 x)
        inv = c + sum(W.num(B['BUILDING_' + s['key']], 'iCost') * n for s in G.SPEC for b, n in
                      [(x[1][0][1], x[1][1][1]) for x in dict(e['gates'])['PrereqAmountBuildings'][1]]
                      if 'BUILDING_' + s['key'] == b and s['kind'] != 'REG')
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        if not CR.ok(v, need):
            bad('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, need))
        if v > need * 1.05:
            bad('capstone above the rule: %.1f > 1.05 x %.1f' % (v, need))
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
    print('  ' + line)
    if (v < need) if e['kind'] == 'WW' else (v < need * 0.95):
        bad('too weak: ' + line)

# ---- space caps (ROUND9_GUIDE 5; the validator does not apply them to round 11)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
FORBIDDEN = ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_LB[e['tech']]['era']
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
    for g in pcts:
        vals = W.ints_of(k.get(g)) if len(k.get(g)) else [W.num(k, g)]
        if max(abs(x) for x in vals) > 3:
            bad('%s %s above 3 percent' % (t, g))
    for g in FORBIDDEN + ('iTradeRoutes',):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))
# the space wonder: no food, percent <= 15 local / 3 global, trade routes <= 1, flat output <= 12 x the ordinary cap
for e in ww:
    if not G.is_space(e):
        continue
    t = 'BUILDING_' + e['key']
    k = B[t]
    cm, pr, hh = SPACE_CAP[G.PLAN_LB[e['tech']]['era']]
    y = W.ints_of(k.get('YieldChanges'))
    if y and y[0] != 0:
        bad('%s food' % t)
    if sum(W.ints_of(k.get('CommerceChanges'))) > 12 * cm or (len(y) > 1 and y[1] > 12 * pr):
        bad('%s flat output above 12 x the ordinary cap' % t)
    for g in ('CommerceModifiers', 'YieldModifiers'):
        if k.get(g) is not None and max(abs(x) for x in W.ints_of(k.get(g))) > 15:
            bad('%s %s above 15 percent' % (t, g))
    for g in ('GlobalCommerceModifiers', 'GlobalYieldModifiers'):
        if k.get(g) is not None and max(abs(x) for x in W.ints_of(k.get(g))) > 3:
            bad('%s %s above 3 percent' % (t, g))
    if W.num(k, 'iTradeRoutes') > 1:
        bad('%s trade routes above 1' % t)
    for g in FORBIDDEN:
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))
    if W.num(k, 'iHurryCostModifier') != 10000 or W.num(k, 'iAsset') != 20:
        bad('%s hurry / asset not 10000 / 20' % t)

# ---- texts
tx = ET.parse(os.path.join(G.LB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LB_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_LB:
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 120 <= n <= 200:
        bad('%s pedia %d words (120-200)' % (t, n))
    q = TXT.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - .+$', q):
        bad('%s quote form / length %d' % (t, len(q)))
for t, e in spec.items():
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if G.is_space(e):
        lo, hi = (60, 160) if e['kind'] == 'WW' else (60, 110)     # DECISIONS_R11 10 (PH): real-proposal space wonders 90-160
    else:
        lo, hi = (90, 160)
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
    if k.endswith('_PEDIA') and re.search(r'leads? (on )?to\b', v[-120:]):
        bad('pedia ends with a "leads to" sentence (THREAD_NOTES 3): ' + k)

# ---- sources in the notes
notes = io.open(os.path.join(G.LB, 'notes_LB.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for t in G.PLAN_LB:
    if G.PLAN_LB[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_LB[t]['name'])

print('verify_lb: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), %d units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), len(G.UNITS), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
