# -*- coding: ascii -*-
"""Checker for batch RG (round 11): the rules of ROUND11_GUIDE 4.1-4.3 that the general validator does not know.

    python verify_rg.py          last line: RG VERIFY: ERRORS n  WARNINGS m

Checks: quotas; one ordinary building on every technology; space buildings on the latest technology with the
round-9 caps (ROUND9_GUIDE 5) by hand; prices = house rule at cost_col (re-computed from the plan / provisional);
World Wonders >= the core era median value per 1,000 hammers (tools/wonder_rebalance.py value()); capstone >= 1.5 x
its own cost x the era value; every text key present and in its word window; technology effects on <= 1/3;
units: upgrade targets later than the unit, map categories as the table says, no merge edges, not planned by a unit
batch; every item named in the Sources section of notes_RG.md. Pattern: staging/RW/_work/verify_rw.py.
"""
import csv, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rg as G   # noqa: E402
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


bfile = os.path.join(G.RG, 'Modules', 'Horizons', 'Horizons_RG_CIV4BuildingInfos.xml')
ufile = os.path.join(G.RG, 'Modules', 'Horizons', 'Horizons_RG_CIV4UnitInfos.xml')
tfile = os.path.join(G.RG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RG_CIV4GameText.xml')
B = dict((kids(b)['Type'].text, kids(b)) for b in ET.parse(bfile).getroot().iter() if local(b.tag) == 'BuildingInfo')
U = dict((kids(u)['Type'].text, kids(u)) for u in ET.parse(ufile).getroot().iter() if local(u.tag) == 'UnitInfo')
TX = {}
for t in ET.parse(tfile).getroot():
    k = kids(t)
    TX[k['Tag'].text] = k['English'].text or ''
SPEC = dict(('BUILDING_' + e['key'], e) for e in G.SPEC)
TECHS = G.our_techs()

# ---------------------------------------------------------------- quotas
T = len(TECHS)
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
if [e['key'] for e in nw] != ['HZ_CAPSTONE_GUILD']:
    err('capstone: %s' % [e['key'] for e in nw])
if not 2 <= len(G.UNITS) <= 3:
    err('units %d not in 2..3' % len(G.UNITS))
for t in TECHS:
    if not [e for e in reg if e['tech'] == t]:
        err('no ordinary building on %s' % t)
latest = TECHS[-1]
for e in space:
    if e['tech'] != latest:
        err('space building %s not on the latest technology' % e['key'])
cap_tech = nw[0]['tech'] if nw else None
if cap_tech and not 0 < TECHS.index(cap_tech) < T - 1:
    err('capstone not on a middle technology')
eff = [t for t in TECHS if G.TECHS[t][2]]
if len(eff) * 3 > T:
    err('technology effects on %d of %d (> 1/3)' % (len(eff), T))

# ---------------------------------------------------------------- prices
for t, k in B.items():
    want = G.cost(SPEC[t])
    if int(k['iCost'].text) != want:
        err('%s iCost %s != rule %d' % (t, k['iCost'].text, want))
    if k['PrereqTech'].text not in TECHS:
        err('%s PrereqTech %s not a thread technology' % (t, k['PrereqTech'].text))
    if 'ObsoleteTech' in k:
        warn('%s obsoletes: XR rule (ObsoletesToBuilding a core target) applies' % t)

# ---------------------------------------------------------------- values (wonder_rebalance model)
TG = {}
for l in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    TG[p[0]] = float(p[2])


def era_of(tech):
    row = G.PLAN_RG.get(tech) or G.DRAFT_ALL[tech]
    return G.era_key(row['era'])


print('values (yield equivalents per turn; per 1,000 hammers vs the core era median):')
for t, k in B.items():
    e = SPEC[t]
    era = era_of(e['tech'])
    v = W.value(k, W.era_index(era))[0]
    c = int(k['iCost'].text)
    per = v / c * 1000
    line = '  %-3s %-36s %6.1f  per1000 %5.2f  era median %5.2f (%s)' % (e['kind'], t, v, per, TG[era], era[8:])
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

# ---------------------------------------------------------------- space caps (ROUND9_GUIDE 5), ordinary buildings
CAPS = {'NANOTECH': (40, 10, 4), 'TRANSHUMAN': (60, 15, 5), 'GALACTIC': (90, 25, 5)}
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
                       'DomainProductionModifiers', 'iGreatGeneralRateModifier') if x in k]
    pmax = max([int(x.text) for p in pct for x in k[p].iter() if (x.text or '').strip().lstrip('-').isdigit()] + [0])
    per_pop = [x for x in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                           'iHealthPercentPerPopulation') if x in k]
    cats = [x.text for x in k['MapCategoryTypes']]
    print('  space %-30s commerce %d/%d production %d/%d happy+health %d/%d slots %d/2 percent %s (max %d/3) food %d'
          % (e['key'], com, cc, prod, cp, hh, chh, slots, pct or '-', pmax, food))
    if com > cc or prod > cp or hh > chh or slots > 2 or food or per_pop or len(pct) > 1 or pmax > 3:
        err('%s breaks the round-9 caps' % e['key'])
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
for u in G.UNITS:
    need('TXT_KEY_' + u['t'])
    p = need('TXT_KEY_%s_PEDIA' % u['t'])
    need('TXT_KEY_%s_HELP' % u['t'])
    if not WIN['unit'][0] <= words(p) <= WIN['unit'][1]:
        warn('%s pedia %d words' % (u['t'], words(p)))
for k, v in TX.items():
    if re.search(r'[^\x20-\x7e]', v) or re.search(r'[%<>&]', v):
        err('%s: non-ASCII or forbidden character' % k)

# ---------------------------------------------------------------- units
LIVE_X = dict((t, d['gx']) for t, d in G.R['techs'].items())


def window(tech):
    """(lo, hi) live column window: plan x_new, else after every from / also column and before every to column"""
    if tech in G.PLAN_RG:
        x = float(G.PLAN_RG[tech]['x_new'])
        return x, x
    if tech in LIVE_X:
        return LIVE_X[tech], LIVE_X[tech]
    d = G.DRAFT_ALL[tech]
    lo = max([LIVE_X.get(t, 0) for t in re.findall(r'TECH_[A-Z0-9_]+', d['from'] + ' ' + d['also'])] + [0]) + 1
    to = [LIVE_X[t] for t in re.findall(r'TECH_[A-Z0-9_]+', d['to']) if t in LIVE_X]
    hi = (min(to) - 1) if to else 999
    return lo, hi


LU = dict((r['Type'], r) for r in csv.DictReader(io.open(os.path.join(G.R11, 'units', '_work', 'live_units.tsv'),
                                                          encoding='utf-8'), delimiter='\t'))
plan_units = io.open(os.path.join(G.R11, 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8').read()
for u in G.UNITS:
    k = U[u['t']]
    mc = k.get('MapCategoryTypes')
    if mc is None or [x.text for x in mc] != u['cats']:
        err('%s map categories' % u['t'])
    if k['PrereqTech'].text != u['tech']:
        err('%s PrereqTech' % u['t'])
    lo, hi = window(u['tech'])
    print('  unit %-28s column window %s-%s, upgrades %s' % (u['t'], lo, hi, u['upg']))
    for tgt in u['upg']:
        tx = int(LU[tgt]['col'])
        if tx <= hi:
            (err if tx <= lo else warn)('%s upgrade target %s at column %d not after the unit (window %s-%s)'
                                        % (u['t'], tgt, tx, lo, hi))
    if u['t'] in plan_units or ('\t%s\t' % u['name']) in plan_units:
        err('%s is planned by a unit batch' % u['t'])
if os.path.isfile(os.path.join(G.RG, 'Modules', 'Horizons', 'zDepend_Horizons_RG_CIV4UnitInfos.xml')):
    warn('merge edges exist: run the role scan')

# ---------------------------------------------------------------- sources
notes = io.open(os.path.join(G.RG, 'notes_RG.md'), encoding='utf-8').read()
src = notes.split('## 4. Sources', 1)
if len(src) < 2:
    err('notes_RG.md has no "## 4. Sources" section')
else:
    s = src[1]
    for t in TECHS:
        if t not in s:
            err('no source line for %s' % t)
    for e in G.SPEC:
        if 'BUILDING_' + e['key'] not in s:
            err('no source line for BUILDING_%s' % e['key'])
    for u in G.UNITS:
        if u['t'] not in s:
            err('no source line for %s' % u['t'])

print('RG VERIFY: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
