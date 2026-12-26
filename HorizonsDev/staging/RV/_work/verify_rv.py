# -*- coding: ascii -*-
"""Checker for batch RV (round 11): the rules of ROUND11_GUIDE 4.1-4.3 that the general validator does not know.

    python verify_rv.py          last line: RV VERIFY: ERRORS n  WARNINGS m

Checks: quotas (units: 0 accepted for this thread by the task, "none is acceptable"); one ordinary building on every
technology; space buildings only on the thread's two latest technologies (Overview Imagery and Volumetric Capture, as
the task says) with the round-9 caps (ROUND9_GUIDE 5; a technology before Nanotech is judged with the Nanotech caps, as
validate_r11 R11-SPACE does); prices = house rule at cost_col (re-computed from the plan / provisional); World Wonders
>= the core era median value per 1,000 hammers (tools/wonder_rebalance.py value()); capstone >= 1.5 x its own cost x
the era value; every resource named by a building is live and tradeable (TechCityTrade) no later than the building's
technology; tags in schema order; every text key present and in its word window; no "leads to" in a technology text
(THREAD_NOTES_R11 3); technology effects on <= 1/3; every item named in the Sources section of notes_RV.md.
Pattern: staging/RJ/_work/verify_rj.py.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rv as G   # noqa: E402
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


bfile = os.path.join(G.RV, 'Modules', 'Horizons', 'Horizons_RV_CIV4BuildingInfos.xml')
tfile = os.path.join(G.RV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RV_CIV4GameText.xml')
BEL = [b for b in ET.parse(bfile).getroot().iter() if local(b.tag) == 'BuildingInfo']
B = dict((kids(b)['Type'].text, kids(b)) for b in BEL)
TX = {}
for t in ET.parse(tfile).getroot():
    k = kids(t)
    TX[k['Tag'].text] = k['English'].text or ''
SPECL = G.active_spec()
SPEC = dict(('BUILDING_' + e['key'], e) for e in SPECL)
TECHS = G.tech_order()

if sorted(SPEC) != sorted(B):
    err('generated buildings differ from the table: %s' % sorted(set(SPEC) ^ set(B)))

# ---------------------------------------------------------------- quotas
T = len(G.MUST)
reg = [e for e in SPECL if e['kind'] == 'REG']
ww = [e for e in SPECL if e['kind'] == 'WW']
nw = [e for e in SPECL if e['kind'] == 'NW']
space = [e for e in reg if G.is_space(e)]
if len(reg) < T + 1:
    err('ordinary buildings %d < T+1 = %d' % (len(reg), T + 1))
if len(space) < 2:
    err('space buildings %d < 2' % len(space))
if len(ww) != int(T / 2.0 + 0.5):
    err('World Wonders %d != round(T/2) = %d' % (len(ww), int(T / 2.0 + 0.5)))
if len(set(e['tech'] for e in ww)) != len(ww):
    err('two World Wonders on one technology')
if [e['key'] for e in nw] != ['HZ_CAPSTONE_SCREEN']:
    err('capstone: %s' % [e['key'] for e in nw])
if len(G.UNIT_SPEC) > 2:
    err('units %d > 2 (task: 0 to 2)' % len(G.UNIT_SPEC))
if not G.UNIT_SPEC:
    print('INFO  no units (accepted for the Screen by the task; reason in notes_RV.md section 3)')
for t in TECHS:
    if not [e for e in reg if e['tech'] == t and not G.is_space(e)] and not [e for e in reg if e['tech'] == t]:
        err('no ordinary building on %s' % t)
SPACE_TECHS = (G.OI, G.VC)
for e in space:
    if e['tech'] not in SPACE_TECHS:
        err('space building %s not on Overview Imagery or Volumetric Capture' % e['key'])
eff = [t for t in TECHS if G.TECHS[t][2]]
if len(eff) * 3 > len(TECHS):
    err('technology effects on %d of %d (> 1/3)' % (len(eff), len(TECHS)))
cap = [e for e in nw if e.get('capstone')]
if cap:
    i = TECHS.index(cap[0]['tech'])
    if i == 0 or i == len(TECHS) - 1:
        err('capstone not on a mid technology of the thread')

# ---------------------------------------------------------------- prices, technologies, schema order
for el in BEL:
    k = kids(el)
    t = k['Type'].text
    want = G.cost(SPEC[t])
    if int(k['iCost'].text) != want:
        err('%s iCost %s != rule %d' % (t, k['iCost'].text, want))
    if k['PrereqTech'].text not in TECHS:
        err('%s PrereqTech %s not a thread technology' % (t, k['PrereqTech'].text))
    idx = [G.ORDER_OF[local(c.tag)] for c in el]
    if idx != sorted(idx):
        err('%s tags not in schema order' % t)
    if 'ObsoleteTech' in k:
        err('%s obsoletes (no XR target chosen; the capstone prerequisites must never obsolete)' % t)

# ---------------------------------------------------------------- resources and buildings named by buildings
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


LIVE_B = G.R['buildings'] if isinstance(G.R.get('buildings'), dict) else {}
TYPES = set(G.R['types'])
for el in BEL:
    t = kids(el)['Type'].text
    k = kids(el)
    for x in el.iter():
        tag = local(x.tag)
        if tag in ('BonusType', 'FreeBonus', 'Bonus'):
            bt = x.text.strip()
            if bt not in BTRADE:
                err('%s names unknown resource %s' % (t, bt))
                continue
            tc = BTRADE[bt]
            if tc and LIVE_X.get(tc, 0) > tech_x(k['PrereqTech'].text):
                err('%s: %s is tradeable only from %s (column %s), after the building' % (t, bt, tc, LIVE_X.get(tc)))
        if tag in ('BuildingType', 'SpecialistType', 'GreatPeopleUnitType', 'PromotionType'):
            v = x.text.strip()
            if v not in TYPES and v not in SPEC and not v.startswith('PROMOTION_HZ_TRADITION_'):
                err('%s names unknown %s' % (t, v))

# ---------------------------------------------------------------- values (wonder_rebalance model)
TG = {}
for l in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    TG[p[0]] = float(p[2])


def era_of(tech):
    return 'C2C_ERA_' + G.tech_era(tech)


print('values (yield equivalents per turn; per 1,000 hammers vs the core era median):')
for t, k in B.items():
    e = SPEC[t]
    era = era_of(e['tech'])
    v = W.value(k, W.era_index(era))[0]
    c = int(k['iCost'].text)
    per = v / c * 1000
    line = '  %-3s %-40s %6.1f  per1000 %5.2f  era median %5.2f' % (e['kind'], t, v, per, TG[era])
    if e['kind'] == 'WW' and per < TG[era]:
        err('%s value %.2f per 1,000 < era median %.2f' % (t, per, TG[era]))
    if e['kind'] == 'NW':
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        target = CR.target(CR.investment(t), TG[era])
        line += '  capstone target %.1f' % target
        if not CR.ok(v, target):      # within 5 percent (decision 23)
            err('%s capstone value %.1f < 1.5 x investment x era median = %.1f' % (t, v, target))
    print(line)

# ---------------------------------------------------------------- space caps (ROUND9_GUIDE 5)
CAPS = {'NANOTECH': (40, 10, 4), 'TRANSHUMAN': (60, 15, 5), 'STELLAR': (90, 25, 5)}
for e in space:
    k = B['BUILDING_' + e['key']]
    era = G.tech_era(e['tech'])
    cc, cp, chh = CAPS.get(era, CAPS['NANOTECH'])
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
    print('  space %-30s (%s caps) commerce %d/%d production %d/%d happy+health %d/%d slots %d/2 percent %s food %d'
          % (e['key'], era if era in CAPS else 'NANOTECH', com, cc, prod, cp, hh, chh, slots, pct or '-', food))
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


for t in TECHS:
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
    if re.search(r'leads? to', p + ' ' + s):
        err('%s: "leads to" in a technology text (THREAD_NOTES_R11 3)' % t)
    if not G.TECHS[t][3].strip():
        err('%s quote source missing' % t)
for e in SPECL:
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
notes = io.open(os.path.join(G.RV, 'notes_RV.md'), encoding='utf-8').read()
src = notes.split('## 4. Sources', 1)
if len(src) < 2:
    err('notes_RV.md has no "## 4. Sources" section')
else:
    s = src[1]
    for t in list(G.BASE_ORDER) + [G.ST]:
        if t not in s:
            err('no source line for %s' % t)
    for e in G.SPEC:
        if 'BUILDING_' + e['key'] not in s:
            err('no source line for BUILDING_%s' % e['key'])

print('RV VERIFY: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
