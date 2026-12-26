# -*- coding: ascii -*-
"""Checker for batch RU (round 11): the rules of ROUND11_GUIDE 4.1-4.3 that the general validator does not know.

    python verify_ru.py          last line: RU VERIFY: ERRORS n  WARNINGS m

Checks: quotas; one ordinary building on every technology; space buildings on the latest technology with the
round-9 caps (ROUND9_GUIDE 5) by hand; prices = house rule at cost_col (re-computed from the plan / provisional);
World Wonders >= the core era median value per 1,000 hammers (tools/wonder_rebalance.py value()); capstone >= 1.5 x
its own cost x the era value; every text key present and in its word window; technology effects on <= 1/3;
units: upgrade targets later than the unit on the NEW grid (weave\\grid_after.tsv; column window from the draft's
from / also / to columns while the plan lacks the technology), no merge edges, map categories (never GALACTIC);
every item named in the Sources section of notes_RU.md. Pattern: staging\\RC\\_work\\verify_rc.py.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ru as G   # noqa: E402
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


bfile = os.path.join(G.RU, 'Modules', 'Horizons', 'Horizons_RU_CIV4BuildingInfos.xml')
ufile = os.path.join(G.RU, 'Modules', 'Horizons', 'Horizons_RU_CIV4UnitInfos.xml')
tfile = os.path.join(G.RU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RU_CIV4GameText.xml')
B = dict((kids(b)['Type'].text, kids(b)) for b in ET.parse(bfile).getroot().iter() if local(b.tag) == 'BuildingInfo')
U = dict((kids(u)['Type'].text, kids(u)) for u in ET.parse(ufile).getroot().iter() if local(u.tag) == 'UnitInfo')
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
if len(ww) != round(T / 2.0):
    err('World Wonders %d != round(T/2) = %d' % (len(ww), round(T / 2.0)))
if len(set(e['tech'] for e in ww)) != len(ww):
    err('two World Wonders on one technology')
if [e['key'] for e in nw] != ['HZ_CAPSTONE_COURIER']:
    err('capstone: %s' % [e['key'] for e in nw])
if not 2 <= len(G.UNIT_SPEC) <= 3:
    err('units %d not in 2..3' % len(G.UNIT_SPEC))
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
for t in eff:
    tag = G.TECHS[t][2].split(':')[0]
    if tag == 'iPower' and not [u for u in G.UNIT_SPEC if u['tech'] == t]:
        err('%s: iPower without a military unit' % t)

# ---------------------------------------------------------------- prices
for t, k in B.items():
    want = G.cost(SPEC[t])
    if int(k['iCost'].text) != want:
        err('%s iCost %s != rule %d' % (t, k['iCost'].text, want))
    if k['PrereqTech'].text not in G.MUST:
        err('%s PrereqTech %s not a thread technology' % (t, k['PrereqTech'].text))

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
    line = '  %-3s %-40s %6.1f  per1000 %5.2f  era median %5.2f' % (e['kind'], t, v, per, TG[era])
    if e['kind'] == 'WW':
        if per < TG[era]:
            err('%s value %.2f per 1,000 < era median %.2f' % (t, per, TG[era]))
    if e['kind'] == 'NW':
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        target = CR.target(CR.investment(t), TG[era])
        line += '  capstone target %.1f' % target
        if not CR.ok(v, target):      # within 5 percent (decision 23)
            err('%s capstone value %.1f < 1.5 x investment x era median = %.1f' % (t, v, target))
        if v > 2.5 * target:
            warn('%s capstone value %.1f is more than 2.5 x its target %.1f (RP ruling: trim to the rule)' % (t, v, target))
    print(line)

# ---------------------------------------------------------------- space caps (ROUND9_GUIDE 5), Nanotech ordinary
CAPS = {'NANOTECH': (40, 10, 4)}
for e in space:
    k = B['BUILDING_' + e['key']]
    era = era_of(e['tech'])[8:]
    cc, cp, chh = CAPS[era]
    com = sum(int(x.text) for x in k['CommerceChanges']) if 'CommerceChanges' in k else 0
    prod = [int(x.text) for x in k['YieldChanges']] if 'YieldChanges' in k else [0]
    food = prod[0] if prod else 0
    prod = prod[1] if len(prod) > 1 else 0
    hh = sum(int(k[x].text) for x in ('iHappiness', 'iHealth') if x in k)
    slots = sum(int(x.text) for x in k['SpecialistCounts'].iter() if local(x.tag) == 'iSpecialistCount') \
        if 'SpecialistCounts' in k else 0
    pct = [x for x in ('CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'iGreatPeopleRateModifier',
                       'UnitCombatProdModifiers', 'iGreatGeneralRateModifier', 'iTradeRouteModifier',
                       'iForeignTradeRouteModifier') if x in k]
    per_pop = [x for x in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                           'iHealthPercentPerPopulation') if x in k]
    maint = int(k['iMaintenanceModifier'].text) if 'iMaintenanceModifier' in k else 0
    cats = [x.text for x in k['MapCategoryTypes']]
    print('  space %-36s commerce %d/%d production %d/%d happy+health %d/%d slots %d/2 percent %s maint %d food %d'
          % (e['key'], com, cc, prod, cp, hh, chh, slots, pct or '-', maint, food))
    if com > cc or prod > cp or hh > chh or slots > 2 or food or per_pop or len(pct) > 1:
        err('%s breaks the round-9 caps' % e['key'])
    if maint not in (0, -5, -10, -15) or 'iTradeRoutes' in k:
        err('%s maintenance %d / trade routes on an ordinary space building' % (e['key'], maint))
    if sorted(cats) != sorted(G.SPACE):
        err('%s map categories %s' % (e['key'], cats))
    if k['iHurryCostModifier'].text != '10000' or k['iConquestProb'].text != '66':
        err('%s space shape (hurry 10000, conquest 66)' % e['key'])

# ---------------------------------------------------------------- texts
WIN = {'tech': (120, 200), 'building': (90, 160), 'space': (60, 110), 'unit': (90, 170)}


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
for u in G.UNIT_SPEC:
    need('TXT_KEY_' + u['type'])
    p = need('TXT_KEY_%s_PEDIA' % u['type'])
    need('TXT_KEY_%s_HELP' % u['type'])
    if not WIN['unit'][0] <= words(p) <= WIN['unit'][1]:
        warn('%s pedia %d words' % (u['type'], words(p)))
for k, v in TX.items():
    if re.search(r'[^\x20-\x7e]', v) or re.search(r'[%<>&]', v):
        err('%s: non-ASCII or forbidden character' % k)

# ---------------------------------------------------------------- units (columns on the NEW grid)
def window(tech):
    """(lo, hi) new-grid column window: plan x_new / grid_after, else after every from / also column and before every
    to column of the draft row"""
    x = G.tech_col(tech)
    if x is not None:
        return x, x
    d = G.DRAFT_ROWS[tech]
    src = [G.tech_col(t) for t in re.findall(r'TECH_[A-Z0-9_]+', d['from'] + ' ' + d['also'])]
    lo = max([c for c in src if c is not None] + [0]) + 1
    to = [G.tech_col(t) for t in re.findall(r'TECH_[A-Z0-9_]+', d['to'])]
    to = [c for c in to if c is not None]
    hi = (min(to) - 1) if to else 999
    return lo, hi


for u in G.UNIT_SPEC:
    k = U[u['type']]
    mc = k.get('MapCategoryTypes')
    cats = [x.text for x in mc] if mc is not None else []
    if not cats or 'MAPCATEGORY_GALACTIC' in cats:
        err('%s map categories %s' % (u['type'], cats))
    if u.get('cats') and cats != u['cats']:
        err('%s map categories %s != %s' % (u['type'], cats, u['cats']))
    if k['PrereqTech'].text != u['tech']:
        err('%s PrereqTech' % u['type'])
    if k['ObsoleteTech'].text != u['obsolete']:
        err('%s ObsoleteTech' % u['type'])

import csv   # noqa: E402
LU = dict((r['Type'], r) for r in csv.DictReader(io.open(os.path.join(G.R11, 'units', '_work', 'live_units.tsv'),
                                                          encoding='utf-8'), delimiter='\t'))
for u in G.UNIT_SPEC:
    lo, hi = window(u['tech'])
    for a in u['and_techs']:
        alo, ahi = window(a)
        lo, hi = max(lo, alo), max(hi, ahi)
    ox = G.tech_col(u['obsolete'])
    print('  unit %-26s column window %s-%s, upgrades %s, obsolete at %s' % (u['type'], lo, hi, u['upgrades'], ox))
    for tgt in u['upgrades']:
        tx = G.tech_col(LU[tgt]['tech'])
        print('      target %s at new column %s' % (tgt, tx))
        if tx <= hi:
            (err if tx <= lo else warn)('%s upgrade target %s at column %s not after the unit (window %s-%s)'
                                        % (u['type'], tgt, tx, lo, hi))
        elif tx - hi < 6:
            warn('%s open for only %d columns before its upgrade target' % (u['type'], tx - hi))
    if ox is not None and ox <= hi:
        err('%s obsolete at column %s inside its own window %s-%s' % (u['type'], ox, lo, hi))
    if os.path.isfile(os.path.join(G.RU, 'Modules', 'Horizons', 'zDepend_Horizons_RU_CIV4UnitInfos.xml')):
        warn('merge edges exist: run the role scan')
plan_units = io.open(os.path.join(G.R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8').read()
for u in G.UNIT_SPEC:
    if u['type'] in plan_units or ('\t%s\t' % u['name']) in plan_units:
        err('%s is planned by a unit batch' % u['type'])

# ---------------------------------------------------------------- sources
notes = io.open(os.path.join(G.RU, 'notes_RU.md'), encoding='utf-8').read()
src = notes.split('## 4. Sources', 1)
if len(src) < 2:
    err('notes_RU.md has no "## 4. Sources" section')
else:
    s = src[1]
    for t in G.MUST:
        if t not in s:
            err('no source line for %s' % t)
    for e in G.SPEC:
        if 'BUILDING_' + e['key'] not in s:
            err('no source line for BUILDING_%s' % e['key'])
    for u in G.UNIT_SPEC:
        if u['type'] not in s:
            err('no source line for %s' % u['type'])

print('RU VERIFY: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
