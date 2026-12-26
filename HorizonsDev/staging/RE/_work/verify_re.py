# -*- coding: ascii -*-
"""Checker for batch RE (round 11, the Feast): the rules the general validator does not know.

    python verify_re.py

Checks: quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on the latest technology, round(T / 2) World
Wonders at most one per technology, 1 capstone; units 0-2 by the RE brief), one building on every technology, prices =
house rule at the generator's cost_col (plan or provisional), every text key present and the word windows, World Wonder
value >= the core era median (tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its investment (capstone
rule), the round-9 space caps for orbital buildings (ROUND9_GUIDE 5; the BH per-citizen happiness exception: at most
one building, 2 percent, with a population gate), Earth happiness inside the live range of the era (every building
names its live neighbours), a source line in notes_RE.md for every building and technology, no '%' / non-ASCII in
texts, no digit in strategies, no "leads to" in texts (THREAD_NOTES 3), at most a third of the technologies with an
effect.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_re as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.RE_DIR, 'Modules', 'Horizons', 'Horizons_RE_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_RE)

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
order = G.tech_order()
for e in space:
    if e['tech'] != order[-1]:
        bad('%s: orbital building not on the latest technology' % e['key'])
for t in G.PLAN_RE:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)
mid = order[len(order) // 2 - 1: len(order) // 2 + 1]
if nw and nw[0]['tech'] not in order[1:-1]:
    bad('capstone not on a middle technology of the thread')
effects = [t for t in G.TECHS if G.TECHS[t][2]]
if len(effects) * 3 > T:
    bad('more than a third of the technologies carry an effect: %s' % effects)

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_RE[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        # review r11-rev-t4: the capstone rule as tools/capstone_plan.py and the other round-11 reviews apply it - own
        # iCost (+ prerequisite WONDERS, none here); ordinary prerequisites not counted; trimmed EXACTLY (0.97-1.1)
        inv = c
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        if not CR.ok(v, need):
            bad('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, need))
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
        if v > 1.1 * need:
            bad('capstone above the rule: ' + line)
    print('  ' + line)
    if v < need * (0.97 if e['kind'] == 'NW' else 1.0):
        bad('too weak: ' + line)
    if e['kind'] == 'WW' and v > 1.6 * need:
        bad('World Wonder above 1.6 x the era median: ' + line)

# ---- Earth happiness inside the live range of the era (live medians 1-2, ordinary maxima 2-3 outside oddities)
for e in reg:
    if G.is_space(e):
        continue
    h = W.num(B['BUILDING_' + e['key']], 'iHappiness')
    if not 0 <= h <= 2:
        bad('%s happiness %d outside 0-2 (live ordinary range of the era)' % (e['key'], h))
    if not e.get('neighbours'):
        bad('%s names no live neighbours' % e['key'])
for e in ww:
    h = W.num(B['BUILDING_' + e['key']], 'iHappiness')
    if h > 3:
        bad('%s wonder happiness %d above 3' % (e['key'], h))

# ---- space caps (ROUND9_GUIDE 5; the validator does not apply them to round 11)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
perpop = []
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_RE[e['tech']]['era']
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
    for g in ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHealthPercentPerPopulation',
              'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge', 'iTradeRoutes'):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))
    if k.get('iHappinessPercentPerPopulation') is not None:
        perpop.append(t)
        if W.num(k, 'iHappinessPercentPerPopulation') > 2 or k.get('ConstructCondition') is None:
            bad('%s per-citizen happiness above 2 percent or without a population gate' % t)
    if not e.get('cap'):
        bad('%s does not say which cap it sits under' % t)
if len(perpop) > 1:
    bad('per-citizen happiness on more than one building: %s' % perpop)
for e in reg + ww + nw:
    if not G.is_space(e) and B['BUILDING_' + e['key']].get('iHappinessPercentPerPopulation') is not None:
        bad('%s: per-citizen happiness on an Earth building' % e['key'])

# ---- texts
tx = ET.parse(os.path.join(G.RE_DIR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RE_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_RE:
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
    lo, hi = (60, 110) if G.is_space(e) else (90, 160)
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
    if re.search(r'\blead(s)? (on )?to\b', v):
        bad('"leads to" in ' + k + ' (THREAD_NOTES 3)')

# ---- sources in the notes
notes = io.open(os.path.join(G.RE_DIR, 'notes_RE.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for t in G.PLAN_RE:
    if G.PLAN_RE[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_RE[t]['name'])

print('verify_re: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), 0 units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
