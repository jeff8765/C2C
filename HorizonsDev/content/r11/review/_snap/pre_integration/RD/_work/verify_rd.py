# -*- coding: ascii -*-
"""Checker for batch RD (round 11, the Cradle): the rules the general validator does not know.

    python verify_rd.py

Checks: quotas (ROUND11_GUIDE 4.1: T + 1 ordinary incl. >= 2 orbital on the latest technologies, round(T / 2) World
Wonders at most one per technology, 1 capstone, 2-3 units), one building on every technology, prices = house rule at the
generator's cost_col (plan or provisional), every text key present and the word windows, World Wonder value >= the core
era median (tools\\wonder_rebalance.py value()), the capstone >= 1.5 x its investment (capstone rule), the round-9 space
caps for orbital buildings (ROUND9_GUIDE 5, by hand), unit upgrade targets at later columns, a source line in notes_RD.md
for every building, unit and technology, no '%' / non-ASCII in texts.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rd as G  # noqa: E402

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

bx = ET.parse(os.path.join(G.RD, 'Modules', 'Horizons', 'Horizons_RD_CIV4BuildingInfos.xml')).getroot()
B = dict((W.text(kids(b).get('Type')), kids(b)) for b in bx.iter() if W.local(b.tag) == 'BuildingInfo')
spec = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
T = len(G.PLAN_RD)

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
for t in G.PLAN_RD:
    if not any(e['tech'] == t for e in reg):
        bad('%s has no ordinary building' % t)

# ---- prices
for t, k in B.items():
    e = spec[t]
    if W.num(k, 'iCost') != G.cost(e['tech'], e['kind']):
        bad('%s iCost %s != rule %d' % (t, W.num(k, 'iCost'), G.cost(e['tech'], e['kind'])))

# ---- values: World Wonders >= core era median; capstone >= 1.5 x investment
for e in ww + nw:
    t = 'BUILDING_' + e['key']
    era = G.PLAN_RD[e['tech']]['era']
    ei = W.era_index(era)
    v = W.value(B[t], ei)[0]
    c = W.num(B[t], 'iCost')
    if e['kind'] == 'WW':
        need = ERA_TARGET[era] * c / 1000.0
        line = '%s value %.1f, need %.1f (%s median %.2f per 1000 x %d)' % (t, v, need, era[8:], ERA_TARGET[era], c)
    else:
        inv = c + sum(W.num(B['BUILDING_' + s['key']], 'iCost') * n for s in G.SPEC for b, n in
                      [(x[1][0][1], x[1][1][1]) for x in dict(e['gates'])['PrereqAmountBuildings'][1]]
                      if 'BUILDING_' + s['key'] == b)
        need = 1.5 * ERA_TARGET[era] * inv / 1000.0
        line = '%s value %.1f, need %.1f (1.5 x %s median x investment %d)' % (t, v, need, era[8:], inv)
    print('  ' + line)
    if v < need:
        bad('too weak: ' + line)

# ---- space caps (ROUND9_GUIDE 5; the validator does not apply them to round 11)
SPACE_CAP = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}
PCT_TAGS = ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iPopulationgrowthratepercentage')
for e in space:
    t = 'BUILDING_' + e['key']
    k = B[t]
    era = G.PLAN_RD[e['tech']]['era']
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
    for g in ('iFoodKept', 'YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
              'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge', 'iTradeRoutes'):
        if k.get(g) is not None:
            bad('%s forbidden space tag %s' % (t, g))

# ---- units: upgrade targets at later columns (draft / plan x of the technology, live column of a live unit)
live_col = {}
ul = os.path.join(G.R11, 'units', 'unit_lines_live.tsv')
for l in io.open(ul, encoding='utf-8').read().splitlines():
    p = l.split('\t')
    if len(p) > 6 and p[3].startswith('UNIT_'):
        try:
            live_col[p[3]] = int(p[6])
        except ValueError:
            pass
DRAFT_WINDOW = {G.OB: (58, 72), G.CP: (74, 79)}     # from / to columns of the draft rows (notes_RD.md)
for _t in list(DRAFT_WINDOW):
    if G.PLAN_RD[_t]['state'] == 'plan':
        DRAFT_WINDOW[_t] = (int(G.PLAN_RD[_t]['x']), int(G.PLAN_RD[_t]['x']))
own = dict((r['t'], r) for r in G.UNITS)
for r in G.UNITS:
    lo, hi = DRAFT_WINDOW[r['tech']]
    for tgt in r['upg']:
        if tgt in own:
            tlo = DRAFT_WINDOW[own[tgt]['tech']][0]
            if tlo <= hi:
                bad('%s -> %s: target window starts at %d, source window ends at %d' % (r['t'], tgt, tlo, hi))
        elif live_col.get(tgt, 0) <= hi:
            bad('%s -> %s: live target column %s not after %d' % (r['t'], tgt, live_col.get(tgt), hi))

# ---- role scan of every own upgrade edge (DECISIONS_R11 7.5; pattern content/r8/review/_work/r8-rev-units/role_scan.py):
# a trainable target hides its source (CvCity.cpp 2301), so the target must carry the source's roles
ux = G.etree.parse(os.path.join(G.RD, 'Modules', 'Horizons', 'Horizons_RD_CIV4UnitInfos.xml')).getroot()
NEWU = dict((G.child(u, 'Type').text, u) for u in ux.iter() if G.ln(u) == 'UnitInfo')
LIVEU = G.load_live('UnitInfo')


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
tx = ET.parse(os.path.join(G.RD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RD_CIV4GameText.xml')).getroot()
TXT = {}
for e in tx.iter():
    if W.local(e.tag) == 'TEXT':
        kk = kids(e)
        TXT[W.text(kk['Tag'])] = W.text(kk['English'])
need = []
for t in G.PLAN_RD:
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
notes = io.open(os.path.join(G.RD, 'notes_RD.md'), encoding='utf-8').read()
src = notes.split('## Sources', 1)[1] if '## Sources' in notes else ''
for e in G.SPEC:
    if e['name'] not in src:
        bad('no source line for %s' % e['name'])
for r in G.UNITS:
    if r['name'] not in src:
        bad('no source line for %s' % r['name'])
for t in G.PLAN_RD:
    if G.PLAN_RD[t]['name'] not in src:
        bad('no source line for technology %s' % G.PLAN_RD[t]['name'])

print('verify_rd: %d buildings (REG %d incl. %d orbital, WW %d, NW %d), %d units, %d technologies (%s), %d problems'
      % (len(G.SPEC), len(reg), len(space), len(ww), len(nw), len(G.UNITS), T, G.PLAN_SOURCE, len(P)))
for p in P:
    print('  PROBLEM ' + p)
sys.exit(1 if P else 0)
