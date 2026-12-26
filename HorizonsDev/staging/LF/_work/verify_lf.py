# -*- coding: ascii -*-
"""Checker for batch LF (round 11, the Frost): the rules the general validator does not know.

    python verify_lf.py

Checks: quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 space buildings on the two latest technologies, round(T / 2)
World Wonders at most one per technology, 1 capstone, units 0-2 as the coordinator asked for LF), one building on every
technology, prices = house rule at the generator's cost_col (plan or provisional), every text key present and the word
windows, World Wonder value >= the core era median (tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its
investment (capstone rule), the round-9 space caps for orbital / lunar buildings (ROUND9_GUIDE 5, by hand), the unit's
window on the NEW grid (>= 8 columns before its upgrade target, DECISIONS_R11 10), the role scan of its upgrade edge, a
source line in notes_LF.md for every building, unit and technology, no '%' / non-ASCII in texts.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_lf as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.LF, 'Modules', 'Horizons', 'Horizons_LF_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_LF)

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
    bad('fewer than 2 space buildings')
late = G.tech_order()[-2:]
for e in space:
    if e['tech'] not in late:
        bad('%s: space building not on the two latest technologies' % e['key'])
if not 0 <= len(G.UNITS) <= 2:
    bad('units %d not 0-2' % len(G.UNITS))
for t in G.PLAN_LF:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind'], e.get('price_col')):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'], e.get('price_col'))))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_LF[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        # review r11-rev-t6: the capstone rule of tools/capstone_plan.py - investment = prerequisite WONDERS' iCost + its
        # own; the prerequisites here are ordinary buildings, so the investment is its own iCost. Trimmed EXACTLY: the
        # value must lie within 0.97 - 1.10 of the target
        inv = c
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        if not CR.ok(v, need):
            bad('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, need))
        if v > need * 1.10:
            bad('capstone above the rule: %.1f > 1.10 x %.1f' % (v, need))
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
    print('  ' + line)
    if v < need * (0.97 if e['kind'] == 'NW' else 1.0):    # capstone_plan.py accepts >= 0.97 x the target
        bad('too weak: ' + line)

# ---- space caps (ROUND9_GUIDE 5; the validator does not apply them to round 11)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_LF[e['tech']]['era']
    if era not in SPACE_CAP:
        era = 'C2C_ERA_NANOTECH'    # a waiting space building (price_col): capped by the era of the first space city
    cm, pr, hh = SPACE_CAP[era]
    cats = [W.text(x) for x in k['MapCategoryTypes']]
    if cats not in (G.ORBITAL, G.LUNAR):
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
    print('  space %-40s %s cats %s: commerce %d/%d, production %s/%d, happy+health %d/%d'
          % (t, era[8:], '+'.join(c[12:] for c in cats), sum(W.ints_of(k.get('CommerceChanges'))), cm,
             (y[1] if len(y) > 1 else 0), pr, W.num(k, 'iHappiness') + W.num(k, 'iHealth'), hh))

# ---- units: window on the NEW grid (live techs: weave\grid_after.tsv; own techs: plan x or the draft window)
GRID = {}
for l in io.open(os.path.join(G.R11, 'weave', 'grid_after.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    if len(p) >= 3 and p[2].strip():
        GRID[p[0]] = int(p[2])
LIVE_TARGET_TECH = {'UNIT_LIBERTY_MERCHANT': 'TECH_SUBMARINE_WARFARE'}
# Ice Trade: from Food Preservation (new 80) to Refrigeration (new 85) -> its column lies in 81..84 until the plan says
DRAFT_WINDOW = {G.IT: (GRID['TECH_FOOD_PRESERVATION'] + 1, GRID['TECH_REFRIGERATION'] - 1)}
for _t in list(DRAFT_WINDOW):
    if G.PLAN_LF[_t]['state'] == 'plan':
        DRAFT_WINDOW[_t] = (int(G.PLAN_LF[_t]['x']), int(G.PLAN_LF[_t]['x']))
for r in G.UNITS:
    lo, hi = DRAFT_WINDOW[r['tech']]
    for tgt in r['upg']:
        tc = GRID[LIVE_TARGET_TECH[tgt]]
        print('  window %s: source column %d-%d, target %s column %d -> %d-%d columns'
              % (r['t'], lo, hi, tgt, tc, tc - hi, tc - lo))
        if tc - hi < 8:
            bad('%s -> %s: window %d < 8 columns' % (r['t'], tgt, tc - hi))

# ---- role scan of every own upgrade edge (DECISIONS_R11 7.5): the target must carry the source's roles
_uf = os.path.join(G.LF, 'Modules', 'Horizons', 'Horizons_LF_CIV4UnitInfos.xml')
NEWU = {}
if os.path.isfile(_uf):
    ux = G.etree.parse(_uf).getroot()
    NEWU = dict((G.child(u, 'Type').text, u) for u in ux.iter() if G.ln(u) == 'UnitInfo')
LIVEU = G.load_live('UnitInfo') if G.UNITS else {}


def roles(u):
    ais = set(x.text for x in u.iter() if G.ln(x) == 'UnitAIType')
    return dict(ai=G.child(u, 'DefaultUnitAI').text, combat=G.child(u, 'Combat').text, ais=ais,
                prop=G.child(u, 'PropertyManipulators') is not None, cats=sorted(x.text for x in G.child(u, 'MapCategoryTypes')))


for r in G.UNITS:
    a = roles(NEWU[r['t']])
    for tgt in r['upg']:
        tu = NEWU.get(tgt) if tgt in NEWU else LIVEU.get(tgt)
        if tu is None:
            bad('%s -> %s: unknown target' % (r['t'], tgt))
            continue
        b2 = roles(tu)
        lost = sorted(a['ais'] - b2['ais'])
        line = '%s -> %s: ai %s/%s combat %s/%s prop %s/%s cats %s/%s lost UnitAIs %s' % (
            r['t'], tgt, a['ai'], b2['ai'], a['combat'], b2['combat'], a['prop'], b2['prop'], a['cats'], b2['cats'], lost or '-')
        print('  role scan ' + line)
        if a['ai'] != b2['ai'] or a['combat'] != b2['combat'] or (a['prop'] and not b2['prop']) or lost or a['cats'] != b2['cats']:
            bad('role scan: ' + line)

# ---- texts
tx = ET.parse(os.path.join(G.LF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LF_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_LF:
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

# ---- sources in the notes
notes = io.open(os.path.join(G.LF, 'notes_LF.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for r in G.UNITS:
    if r['name'] not in src:
        bad('no source line for %s' % r['name'])
for t in G.PLAN_LF:
    if G.PLAN_LF[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_LF[t]['name'])

print('verify_lf: %d buildings (REG %d incl. %d space, WW %d, NW %d), %d units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), len(G.UNITS), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
