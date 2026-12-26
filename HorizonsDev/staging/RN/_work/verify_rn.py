# -*- coding: ascii -*-
"""Checker for batch RN (round 11, the Net): the rules the general validator does not know.

    python verify_rn.py

Checks: quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on the latest technology, round(T / 2) World Wonders
at most one per technology, 1 capstone, 2-3 units), one building on every technology, prices = house rule at the
generator's cost_col (plan or provisional), World Wonder value >= the core era median (tools\\wonder_rebalance.py
value()), the capstone >= 1.5 x its investment, the round-9 space caps for orbital buildings (incl. NO food and no growth
rate: R9-E8), the thread's own food rule (only the Fisheries Quota Board adds food, and only on seafood tiles; no flat food,
no food kept, no population), every Earth building coastal, unit windows (target column after the unit's window) and a
role scan of every new upgrade edge, texts (keys, word windows, quote form, no VERIFY left), a source line in notes_RN.md
for every building, unit and technology, no '%' / non-ASCII in texts.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rn as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.RN, 'Modules', 'Horizons', 'Horizons_RN_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_RN)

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
if not 2 <= len(G.UNITS) <= 3:
    bad('units %d not 2-3' % len(G.UNITS))
for t in G.PLAN_RN:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)
mid = G.tech_order()[len(G.PLAN_RN) // 2]
if nw and nw[0]['tech'] not in G.tech_order()[2:5]:
    bad('capstone not on a middle technology of the thread (%s)' % nw[0]['tech'])

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_RN[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        # review r11-rev-t4: the capstone rule as tools/capstone_plan.py and the other round-11 thread reviews apply it:
        # investment = own iCost + prerequisite WONDERS (none here); the ordinary prerequisites are not counted.
        inv = c
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        if not CR.ok(v, need):
            bad('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, need))
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
    print('  ' + line)
    if v < need * (0.97 if e['kind'] == 'NW' else 1.0):     # capstone_plan.py accepts 0.97 x the target
        bad('too weak: ' + line)
    if e['kind'] == 'NW' and v > 1.3 * need:       # DECISIONS_R11 10: capstones trimmed to the rule exactly
        bad('capstone above 1.3 x the rule: ' + line)

# ---- the thread's food rule (THREAD_NOTES 9, PRIMER 4.1 / 8.2): no flat food, no food kept, no population
FOOD_OK = {'BUILDING_HZ_FISHERIES_QUOTA_BOARD'}
for t, k in B.items():
    y = W.ints_of(k.get('YieldChanges'))
    if y and y[0] != 0:
        bad('%s flat food %d' % (t, y[0]))
    for g in ('iFoodKept', 'iGlobalPopulationChange', 'YieldPerPopChanges', 'TerrainYieldChanges', 'PlotYieldChanges'):
        if k.get(g) is not None:
            bad('%s food-type tag %s' % (t, g))
    if k.get('BonusYieldChanges') is not None and t not in FOOD_OK:
        bad('%s BonusYieldChanges outside the one allowed building' % t)
    if k.get('BonusYieldChanges') is not None:
        for by in k['BonusYieldChanges']:
            bk = kids(by)
            vals = W.ints_of(bk.get('YieldChanges'))
            if W.text(bk.get('BonusType')) not in G.SEAFOOD_MAP or vals[:1] != [1] or any(vals[1:]):
                bad('%s BonusYieldChanges not +1 food on a seafood resource' % t)
    if not G.is_space(spec[t]) and spec[t]['kind'] != 'NW' and W.text(k.get('bWater')) != '1':
        bad('%s: Earth building without the coast rule' % t)

# ---- space caps (ROUND9_GUIDE 5; R11-SPACE applies them too)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_RN[e['tech']]['era']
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
    if pcts:
        bad('%s percent / growth modifier %s (R9-E8 counts growth as food)' % (t, pcts))
    for g in ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
              'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge', 'iTradeRoutes',
              'BonusYieldChanges'):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))

# ---- units: columns (new grid) and role scan
ux = G.etree.parse(os.path.join(G.RN, 'Modules', 'Horizons', 'Horizons_RN_CIV4UnitInfos.xml')).getroot()
NEWU = dict((G.child(u, 'Type').text, u) for u in ux.iter() if G.ln(u) == 'UnitInfo')
LIVEU = G.load_live_units()[0]


def ucol(t):
    if t in NEWU:
        r = [x for x in G.UNITS if x['t'] == t][0]
        return G.unit_col(r)
    tech = G.leaf(LIVEU[t], 'PrereqTech')
    return G.GRID_X.get(tech, -1), G.GRID_X.get(tech, -1)


def roles(u):
    ais = set(x.text for x in u.iter() if G.ln(x) == 'UnitAIType')
    return dict(ai=G.child(u, 'DefaultUnitAI').text, combat=G.child(u, 'Combat').text, ais=ais,
                prop=G.child(u, 'PropertyManipulators') is not None,
                cats=sorted(x.text for x in G.child(u, 'MapCategoryTypes')),
                bld=sorted(x.text for x in (G.child(u, 'PrereqAndBuildings') if G.child(u, 'PrereqAndBuildings') is not None
                                            else [])),
                bonus=G.leaf(u, 'BonusType'))


for r in G.UNITS:
    lo, hi = G.unit_col(r)
    u = NEWU[r['t']]
    if G.leaf(u, 'PrereqTech') != r['tech']:
        bad('%s PrereqTech %s' % (r['t'], G.leaf(u, 'PrereqTech')))
    for src in r['frm']:
        slo, shi = ucol(src)
        if shi >= lo:
            bad('%s: source %s at x%d not before x%d' % (r['t'], src, shi, lo))
    a = roles(u)
    for tgt in r['upg']:
        tlo, thi = ucol(tgt)
        print('  window %s x%d-%d -> %s x%d (%d columns at least)' % (r['t'], lo, hi, tgt, tlo, tlo - hi))
        if tlo - hi < 8:          # DECISIONS_R11 10: trainable for at least 8 columns of the new grid
            bad('%s -> %s: target x%d leaves fewer than 8 columns after x%d' % (r['t'], tgt, tlo, hi))
        tu = NEWU.get(tgt) if tgt in NEWU else LIVEU.get(tgt)
        b2 = roles(tu)
        lost = sorted(a['ais'] - b2['ais'])
        line = '%s -> %s: ai %s/%s combat %s/%s prop %s/%s cats %s/%s buildings %s/%s bonus %s/%s lost UnitAIs %s' % (
            r['t'], tgt, a['ai'], b2['ai'], a['combat'], b2['combat'], a['prop'], b2['prop'], a['cats'], b2['cats'],
            a['bld'], b2['bld'], a['bonus'] or '-', b2['bonus'] or '-', lost or '-')
        print('  role scan ' + line)
        if a['ai'] != b2['ai'] or a['combat'] != b2['combat'] or (a['prop'] and not b2['prop']) or lost or a['cats'] != b2['cats']:
            bad('role scan: ' + line)
    for src in r['frm']:                  # the new merge edge INTO the unit: the live source keeps its other targets
        s = LIVEU[src]
        tg = [x.text for x in G.child(s, 'UnitUpgrades')] if G.child(s, 'UnitUpgrades') is not None else []
        print('  merge edge %s -> %s (live targets kept: %s)' % (src, r['t'], ', '.join(tg) or 'none'))
        if not tg:
            bad('%s: the new edge would be the ONLY target of %s (hiding rule)' % (r['t'], src))

# ---- texts
tx = ET.parse(os.path.join(G.RN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RN_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_RN:
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 120 <= n <= 200:
        bad('%s pedia %d words (120-200)' % (t, n))
    q = TXT.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - .+$', q):
        bad('%s quote form / length %d' % (t, len(q)))
    if 'VERIFY' in G.TECHS[t]['quote_source'] or 'VERIFY' in q:
        bad('%s quote not verified yet' % t)
for t, e in spec.items():
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_STRATEGY')]
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo, hi = (60, 110) if G.is_space(e) else (90, 160)
    if not lo <= n <= hi:
        bad('%s pedia %d words (%d-%d)' % (t, n, lo, hi))
for r in G.UNITS:
    need += ['TXT_KEY_' + r['t'] + s for s in ('', '_PEDIA', '_HELP')]
for k in need:
    if not TXT.get(k):
        bad('missing text ' + k)
for k, v in TXT.items():
    if '%' in v or re.search(r'[^\x20-\x7e]', v):
        bad('bad character in ' + k)
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        bad('digit in strategy ' + k)
    if k.endswith('_STRATEGY') and len(re.findall(r'[.!?](\s|$)', v)) > 2:
        bad('strategy longer than two sentences ' + k)

# ---- sources in the notes
notes = io.open(os.path.join(G.RN, 'notes_RN.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for r in G.UNITS:
    if r['name'] not in src:
        bad('no source line for %s' % r['name'])
for t in G.PLAN_RN:
    if G.PLAN_RN[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_RN[t]['name'])

print('verify_rn: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), %d units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), len(G.UNITS), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
