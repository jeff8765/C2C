# -*- coding: ascii -*-
"""Checker for batch LM (round 11, the Mirror): the rules the general validator does not know.

    python verify_lm.py

Checks (pattern staging\\RD\\_work\\verify_rd.py): quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on the
latest technologies, round(T / 2) World Wonders at most one per technology, 1 capstone; units 0 - the thread has none,
notes_LM.md says why), one ordinary building on every technology, prices = house rule at the generator's cost_col (plan
or provisional), every text key present and the word windows, World Wonder value >= the core era median
(tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its investment (capstone rule), the capstone carries the
tradition, the round-9 space caps for orbital buildings (ROUND9_GUIDE 5, by hand), a source line in notes_LM.md for
every building and technology, no '%' / non-ASCII / digits in strategy texts, no neighbour-technology sentence ("leads
to") in texts (THREAD_NOTES 3).
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_lm as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.LM, 'Modules', 'Horizons', 'Horizons_LM_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_LM)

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
for t in G.PLAN_LM:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)
cap = B.get('BUILDING_HZ_CAPSTONE_' + G.THREAD)
if cap is not None:
    promos = [W.text(x) for x in cap['FreePromoTypes'].iter() if W.local(x.tag) == 'PromotionType'] \
        if cap.get('FreePromoTypes') is not None else []
    if promos != ['PROMOTION_HZ_TRADITION_' + G.THREAD]:
        bad('capstone tradition block %s' % promos)
    if cap.get('ObsoleteTech') is not None:
        bad('capstone obsoletes')
for t, k in B.items():
    if k.get('ObsoleteTech') is not None and k.get('ObsoletesToBuilding') is None:
        bad('%s obsoletes without a core replacement building (XR rule)' % t)

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_LM[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        # review r11-rev-t6: the capstone rule of tools/capstone_plan.py - investment = prerequisite WONDERS' iCost + its
        # own; the prerequisites here are ordinary buildings, so the investment is its own iCost; trimmed EXACTLY
        inv = c
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        if not CR.ok(v, need):
            bad('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, need))
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
        if v > need * 1.10:
            bad('capstone above the rule: ' + line)
    print('  ' + line)
    if v < need * (0.97 if e['kind'] == 'NW' else 1.0):    # capstone_plan.py accepts >= 0.97 x the target
        bad('too weak: ' + line)
    if e['kind'] == 'WW' and v > need * 1.6:
        bad('above 1.6 x the era median: ' + line)

# ---- space caps (ROUND9_GUIDE 5; R11-SPACE in the validator applies round 9's code as well)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_LM[e['tech']]['era']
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
    sl = sum(int(x.text) for x in k['SpecialistCounts'].iter() if W.local(x.tag) == 'iSpecialistCount') \
        if k.get('SpecialistCounts') is not None else 0
    if sl > 2:
        bad('%s specialist slots %d > 2' % (t, sl))
    pcts = [g for g in PCT_TAGS if k.get(g) is not None]
    if len(pcts) > 1:
        bad('%s more than one percent modifier %s' % (t, pcts))
    for g in pcts:
        vals = W.ints_of(k.get(g)) if len(k.get(g)) else [W.num(k, g)]
        if max(abs(x) for x in vals) > 3:
            bad('%s %s above 3 percent' % (t, g))
    for g in ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
              'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge', 'iTradeRoutes',
              'iPrereqPopulation'):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))
    print('  space %-36s commerce %2d/%d  happy+health %d/%d  slots %d  percent %s' % (
        t, sum(W.ints_of(k.get('CommerceChanges'))), cm, W.num(k, 'iHappiness') + W.num(k, 'iHealth'), hh, sl,
        pcts or '-'))

# ---- texts
tx = ET.parse(os.path.join(G.LM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LM_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_LM:
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    print('  words %-44s %d' % (t + '_PEDIA', n))
    if not 120 <= n <= 200:
        bad('%s pedia %d words (120-200)' % (t, n))
    q = TXT.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - .+$', q):
        bad('%s quote form / length %d' % (t, len(q)))
for t, e in spec.items():
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo, hi = (60, 110) if G.is_space(e) else (90, 160)
    print('  words %-44s %d (%d-%d)' % (t + '_PEDIA', n, lo, hi))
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
    if re.search(r'\bleads? (on )?to\b', v):
        bad('neighbour sentence ("leads to") in ' + k)
    if k.endswith('_STRATEGY') and len([s for s in re.split(r'(?<=[.!?])\s+', v) if s]) > 2:
        bad('strategy of more than two sentences ' + k)

# ---- sources in the notes
notes = io.open(os.path.join(G.LM, 'notes_LM.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for t in G.PLAN_LM:
    if G.PLAN_LM[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_LM[t]['name'])

print('verify_lm: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), 0 units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
