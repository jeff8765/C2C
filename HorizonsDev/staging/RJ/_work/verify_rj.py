# -*- coding: ascii -*-
"""Checker for batch RJ (round 11): the rules of ROUND11_GUIDE 4.1-4.3 that the general validator does not know.

    python verify_rj.py          last line: RJ VERIFY: ERRORS n  WARNINGS m

Checks: quotas (units: 0 accepted for this thread, task note "none is acceptable"); one ordinary building on every
technology; space buildings on the latest technology with the round-9 caps (ROUND9_GUIDE 5) by hand; prices = house
rule at cost_col (re-computed from the plan / provisional); World Wonders >= the core era median value per 1,000
hammers (tools/wonder_rebalance.py value()); capstone >= 1.5 x its own cost x the era value; every resource named by a
building is live and tradeable (TechCityTrade) no later than the building's technology; tags in schema order; every
text key present and in its word window; technology effects on <= 1/3; every item named in the Sources section of
notes_RJ.md.
Pattern: staging/RC/_work/verify_rc.py.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rj as G   # noqa: E402
sys.path.insert(0, os.path.join(G.HZ, 'tools'))
import wonder_rebalance as W   # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)
    print('ERROR', m)


def warn(m):
    WARN.append(m)
    print('WARN ', m)


def local(t):
    return t.split('}')[-1]


def kids(b):
    return dict((local(c.tag), c) for c in b)


bfile = os.path.join(G.RJ, 'Modules', 'Horizons', 'Horizons_RJ_CIV4BuildingInfos.xml')
tfile = os.path.join(G.RJ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RJ_CIV4GameText.xml')
BEL = [b for b in ET.parse(bfile).getroot().iter() if local(b.tag) == 'BuildingInfo']
B = dict((kids(b)['Type'].text, kids(b)) for b in BEL)
TX = {}
for t in ET.parse(tfile).getroot():
    k = kids(t)
    TX[k['Tag'].text] = k['English'].text or ''
SPEC = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)

# ---------------------------------------------------------------- quotas
T = len(G.MUST)
reg = [e for e in G.SPEC if e['kind'] == 'REG']
ww = [e for e in G.SPEC if e['kind'] == 'WW']
nw = [e for e in G.SPEC if e['kind'] == 'NW']
space = [e for e in reg if G.is_space(e)]
if len(reg) < T + 1:
    err('ordinary buildings %d < T+1 = %d' % (len(reg), T + 1))
if len(space) < 2:
    err('space buildings %d < 2' % len(space))
if len(ww) != int(T / 2.0 + 0.5):
    err('World Wonders %d != round(T/2) = %d' % (len(ww), int(T / 2.0 + 0.5)))
if len(set(e['tech'] for e in ww)) != len(ww):
    err('two World Wonders on one technology')
if [e['key'] for e in nw] != ['HZ_CAPSTONE_JEWEL']:
    err('capstone: %s' % [e['key'] for e in nw])
if len(G.UNIT_SPEC) > 3:
    err('units %d > 3' % len(G.UNIT_SPEC))
if not G.UNIT_SPEC:
    print('INFO  no units (accepted for the Jewel by the task; reason in notes_RJ.md section 3)')
for t in G.MUST:
    if not [e for e in reg if e['tech'] == t]:
        err('no ordinary building on %s' % t)
latest = G.tech_order()[-1]
for e in space:
    if e['tech'] != latest:
        err('space building %s not on the latest technology' % e['key'])
eff = [t for t in G.MUST if G.TECHS[t][2]]
if len(eff) * 3 > T:
    err('technology effects on %d of %d (> 1/3)' % (len(eff), T))
WHITE_EARLY = ('iTradeRoutes:1', 'iHealth:1', 'iHappiness:1', 'bGoodyTech:1', 'DomainExtraMoves:DOMAIN_SEA=1',
               'iGlobalTradeModifier:5')
for t in eff:
    e_ = G.TECHS[t][2]
    era = (G.PLAN_ROWS.get(t) or {}).get('era') or G.DRAFT_ROWS[t]['era']
    if e_ in WHITE_EARLY and era not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        err('%s: effect %s outside the first three eras' % (t, e_))

# ---------------------------------------------------------------- prices, technologies, schema order
for el in BEL:
    k = kids(el)
    t = k['Type'].text
    want = G.cost(SPEC[t])
    if int(k['iCost'].text) != want:
        err('%s iCost %s != rule %d' % (t, k['iCost'].text, want))
    if k['PrereqTech'].text not in G.MUST:
        err('%s PrereqTech %s not a thread technology' % (t, k['PrereqTech'].text))
    idx = [G.ORDER_OF[local(c.tag)] for c in el]
    if idx != sorted(idx):
        err('%s tags not in schema order' % t)

# ---------------------------------------------------------------- resources named by buildings
LIVE_X = dict((t, d['gx']) for t, d in G.R['techs'].items())
BTRADE = {}
from lxml import etree   # noqa: E402
for rel in G.R['kinds']['BonusInfo']['files']:
    p = os.path.join(G.MOD, rel)
    if not os.path.isfile(p):
        continue
    for b in etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot().iter('{*}BonusInfo', 'BonusInfo'):
        d = dict((local(c.tag), (c.text or '').strip()) for c in b if isinstance(c.tag, str))
        if d.get('Type'):
            BTRADE.setdefault(d['Type'], d.get('TechCityTrade', ''))


def tech_x(t):
    if t in G.PLAN_ROWS:
        return float(G.PLAN_ROWS[t]['x_new'])
    if t in LIVE_X:
        return float(LIVE_X[t])
    d = G.DRAFT_ROWS[t]
    return max([LIVE_X.get(x, 0) for x in re.findall(r'TECH_[A-Z0-9_]+', d['from'] + ' ' + d['also'])] + [0]) + 1


for t, k in B.items():
    for el in BEL:
        if kids(el)['Type'].text != t:
            continue
        for x in el.iter():
            if local(x.tag) in ('BonusType', 'FreeBonus'):
                bt = x.text.strip()
                if bt not in BTRADE:
                    err('%s names unknown resource %s' % (t, bt))
                    continue
                tc = BTRADE[bt]
                if tc and LIVE_X.get(tc, 0) > tech_x(k['PrereqTech'].text):
                    err('%s: %s is tradeable only from %s (column %s), after the building' % (t, bt, tc, LIVE_X.get(tc)))

# ---------------------------------------------------------------- values (wonder_rebalance model)
TG = {}
for l in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    TG[p[0]] = float(p[2])


def era_of(tech):
    if tech in G.PLAN_ROWS:
        return 'C2C_ERA_' + G.PLAN_ROWS[tech]['era']
    return 'C2C_ERA_' + G.DRAFT_ROWS[tech]['era']


print('values (yield equivalents per turn; per 1,000 hammers vs the core era median):')
for t, k in B.items():
    e = SPEC[t]
    era = era_of(e['tech'])
    v = W.value(k, W.era_index(era))[0]
    c = int(k['iCost'].text)
    per = v / c * 1000
    line = '  %-3s %-36s %6.1f  per1000 %5.2f  era median %5.2f' % (e['kind'], t, v, per, TG[era])
    if e['kind'] == 'WW' and per < TG[era]:
        err('%s value %.2f per 1,000 < era median %.2f' % (t, per, TG[era]))
    if e['kind'] == 'NW':
        # tools/capstone_plan.py: 1.5 x (prerequisite buildings' iCost x count + own iCost) x the era value per 1,000
        # review: capstone_plan.py's investment counts prerequisite WONDERS only (capstone_scan.py); RJ's are ordinary
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        target = 1.5 * TG[era] * inv / 1000.0
        line += '  capstone target %.1f (investment %d)' % (target, inv)
        if not CR.ok(v, target):
            err('%s capstone value %.1f not within 5 percent of target %.1f' % (t, v, target))
        elif v > 2 * target:
            warn('%s capstone value %.1f > 2 x target %.1f (DECISIONS_R11 10, RP: trimmed to the rule)' % (t, v, target))
    print(line)

# ---------------------------------------------------------------- space caps (ROUND9_GUIDE 5), Nanotech ordinary
CAPS = {'NANOTECH': (40, 10, 4), 'TRANSHUMAN': (60, 15, 5), 'STELLAR': (90, 25, 5)}
for e in space:
    k = B['BUILDING_' + e['key']]
    era = era_of(e['tech'])[8:]
    cc, cp, chh = CAPS[era]
    com = sum(int(x.text) for x in k['CommerceChanges']) if 'CommerceChanges' in k else 0
    yl = [int(x.text) for x in k['YieldChanges']] if 'YieldChanges' in k else [0]
    food = yl[0] if yl else 0
    prod = yl[1] if len(yl) > 1 else 0
    hh = sum(int(k[x].text) for x in ('iHappiness', 'iHealth') if x in k)
    slots = sum(int(x.text) for x in k['SpecialistCounts'].iter() if local(x.tag) == 'iSpecialistCount') \
        if 'SpecialistCounts' in k else 0
    pct = [x for x in ('CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'iGreatPeopleRateModifier',
                       'UnitCombatProdModifiers', 'iGreatGeneralRateModifier') if x in k]
    per_pop = [x for x in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                           'iHealthPercentPerPopulation') if x in k]
    cats = [x.text for x in k['MapCategoryTypes']]
    print('  space %-30s commerce %d/%d production %d/%d happy+health %d/%d slots %d/2 percent %s food %d'
          % (e['key'], com, cc, prod, cp, hh, chh, slots, pct or '-', food))
    if com > cc or prod > cp or hh > chh or slots > 2 or food or per_pop or len(pct) > 1:
        err('%s breaks the round-9 caps' % e['key'])
    if sorted(cats) != sorted(G.SPACE):
        err('%s map categories %s' % (e['key'], cats))
    if k['iHurryCostModifier'].text != '10000' or k['iConquestProb'].text != '66':
        err('%s space shape (hurry 10000, conquest 66)' % e['key'])
    if [k[x].text for x in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                            'iCostComplexityModifier')] != ['1', '1', '1', '1']:
        err('%s space ratings not 1/1/1/1' % e['key'])

# ---------------------------------------------------------------- texts
WIN = {'tech': (120, 200), 'building': (90, 160), 'space': (60, 110)}


def words(s):
    return len(s.split())


def need(key):
    if key not in TX or not TX[key].strip():
        err('text missing: %s' % key)
        return ''
    return TX[key]


for t in G.MUST:
    need('TXT_KEY_' + t)
    p = need('TXT_KEY_%s_PEDIA' % t)
    q = need('TXT_KEY_%s_QUOTE' % t)
    s = need('TXT_KEY_%s_STRATEGY' % t)
    if not WIN['tech'][0] <= words(p) <= WIN['tech'][1]:
        warn('%s pedia %d words' % (t, words(p)))
    if len(q) > 220 or not re.match(r'^".+" - [A-Z]', q):
        err('%s quote shape / length %d' % (t, len(q)))
    if re.search(r'\d', s):
        warn('%s strategy has digits' % t)
    if not G.TECHS[t][3].strip():
        err('%s quote source missing' % t)
for e in G.SPEC:
    t = 'TXT_KEY_BUILDING_' + e['key']
    need(t)
    p = need(t + '_PEDIA')
    s = need(t + '_STRATEGY')
    w = WIN['space'] if G.is_space(e) else WIN['building']
    if not w[0] <= words(p) <= w[1]:
        warn('%s pedia %d words (window %d-%d)' % (e['key'], words(p), w[0], w[1]))
    if re.search(r'\d', s) or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        warn('%s strategy: digits or more than two sentences' % e['key'])
for k, v in TX.items():
    if re.search(r'[^\x20-\x7e]', v) or re.search(r'[%<>&]', v):
        err('%s: non-ASCII or forbidden character' % k)

# ---------------------------------------------------------------- sources
notes = io.open(os.path.join(G.RJ, 'notes_RJ.md'), encoding='utf-8').read()
src = notes.split('## 4. Sources', 1)
if len(src) < 2:
    err('notes_RJ.md has no "## 4. Sources" section')
else:
    s = src[1]
    for t in G.MUST:
        if t not in s:
            err('no source line for %s' % t)
    for e in G.SPEC:
        if 'BUILDING_' + e['key'] not in s:
            err('no source line for BUILDING_%s' % e['key'])

print('RJ VERIFY: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
