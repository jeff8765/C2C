# -*- coding: ascii -*-
"""Checker for batch RQ (read-only): the rules of a round-11 thread that validate_r11.py does not know.

    python verify_rz.py          last line: VERIFY_RQ: ERRORS n  WARNINGS m

Checks: quotas (ROUND11_GUIDE 4.1), one ordinary building per technology, prices equal the house rule at the
(plan or provisional) cost_col, every text key present in the GameText file and referenced keys defined, word windows
(PRIMER 5), quotes <= 220 characters, Strategy without digits, World Wonder value >= the core median of the era per
1,000 hammers (tools/wonder_rebalance.py value model), capstone >= 1.5 x investment rule (PRIMER 4.2), the round-9
space caps by hand (ROUND9_GUIDE 5), unit upgrade targets at later columns, and a source line in notes_RQ.md for every
item and technology.
"""
import io, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_rq as G  # noqa: E402

sys.path.insert(0, os.path.join(G.HZ, 'tools'))
import wonder_rebalance as W  # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


def words(s):
    return len(s.split())


def ln(el):
    return el.tag.rsplit('}', 1)[-1] if isinstance(el.tag, str) else None


# ------------------------------------------------------------------ parse what the generator wrote
BFILE = os.path.join(G.RQ, 'Modules', 'Horizons', 'Horizons_RQ_CIV4BuildingInfos.xml')
UFILE = os.path.join(G.RQ, 'Modules', 'Horizons', 'Horizons_RQ_CIV4UnitInfos.xml')
TFILE = os.path.join(G.RQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RQ_CIV4GameText.xml')
broot = etree.parse(BFILE).getroot()
blds = {}
for b in broot.iter():
    if ln(b) == 'BuildingInfo':
        k = {}
        for c in b:
            if ln(c):
                k[ln(c)] = c
        blds[k['Type'].text] = k
troot = etree.parse(TFILE).getroot()
texts = {}
for t in troot.iter():
    if ln(t) == 'TEXT':
        tag = [c for c in t if ln(c) == 'Tag'][0].text
        eng = [c for c in t if ln(c) == 'English'][0].text
        if tag in texts:
            err('duplicate text key %s' % tag)
        texts[tag] = eng

# ------------------------------------------------------------------ quotas
T = len(G.ORDER)
reg = [e for e in G.SPEC if e['kind'] == 'REG']
ww = [e for e in G.SPEC if e['kind'] == 'WW']
nw = [e for e in G.SPEC if e['kind'] == 'NW']
space = [e for e in G.SPEC if G.is_space(e)]
if len(reg) < T + 1:
    err('ordinary buildings %d < T + 1 = %d' % (len(reg), T + 1))
for t in G.ORDER:
    if not [e for e in reg if e['tech'] == t]:
        err('no ordinary building on %s' % t)
# review: T = 5 after the drop; round half up (2.5 -> 3), Python's round() would give 2 - the thread keeps 3
if len(ww) != int(T / 2.0 + 0.5):
    err('World Wonders %d != round(T/2) = %d' % (len(ww), int(T / 2.0 + 0.5)))
for t in G.ORDER:
    if len([e for e in ww if e['tech'] == t]) > 1:
        err('more than one World Wonder on %s' % t)
if [e['key'] for e in nw] != ['HZ_CAPSTONE_QUEST']:
    err('National Wonders must be exactly the capstone: %s' % [e['key'] for e in nw])
late = G.ORDER[-2:]
if len([e for e in space if e['tech'] in late]) < 2:
    err('fewer than 2 space buildings on the latest technologies %s' % late)
if not (2 <= len(G.UNITS) <= 3):
    err('units %d not in 2..3' % len(G.UNITS))
if len(G.REHOME) > 6:
    err('re-homes %d > 6' % len(G.REHOME))
cap = [e for e in nw if e.get('capstone')]
# RQ has six technologies and starts in the Industrial era: the capstone (International Polar Commission, 1879) sits on
# the second one; never on the first, never on the last two (notes section 2 - a coordinator decision)
if cap and not (1 <= G.ORDER.index(cap[0]['tech']) <= len(G.ORDER) - 3):
    err('capstone on the first or one of the last two technologies')
elif cap and G.ORDER.index(cap[0]['tech']) < 2:
    warn('capstone on technology %d of %d (coordinator decision, notes section 2)'
         % (G.ORDER.index(cap[0]['tech']) + 1, len(G.ORDER)))

# ------------------------------------------------------------------ prices
for e in G.SPEC:
    t = 'BUILDING_' + e['key']
    got = int(blds[t]['iCost'].text)
    if got != G.cost(e):
        err('%s iCost %d != rule %d' % (t, got, G.cost(e)))
    if G.is_space(e) and blds[t]['iHurryCostModifier'].text != '10000':
        err('%s space building without iHurryCostModifier 10000' % t)

# ------------------------------------------------------------------ texts
need = []
for t in G.ORDER:
    need += ['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')]
for e in G.SPEC:
    need += ['TXT_KEY_BUILDING_' + e['key'] + s for s in ('', '_PEDIA', '_STRATEGY')]
for r in G.UNITS:
    need += ['TXT_KEY_' + r['t'] + s for s in ('', '_PEDIA', '_HELP')]
for k in need:
    if k not in texts or not (texts[k] or '').strip():
        err('missing text %s' % k)
for k in texts:
    if k not in need:
        warn('extra text key %s' % k)
for t in G.ORDER:
    n = words(texts['TXT_KEY_' + t + '_PEDIA'])
    if not 120 <= n <= 200:
        err('%s pedia %d words (120-200)' % (t, n))
    q = texts['TXT_KEY_' + t + '_QUOTE']
    if len(q) > 220 or not re.match(r'^".+" - [A-Z]', q):
        err('%s quote shape / length %d' % (t, len(q)))
    if re.search(r'\d', texts['TXT_KEY_' + t + '_STRATEGY']):
        err('%s strategy has digits' % t)
for e in G.SPEC:
    n = words(e['pedia'])
    lo, hi = (60, 110) if G.is_space(e) else (90, 160)
    if not lo <= n <= hi:
        err('%s pedia %d words (%d-%d)' % (e['key'], n, lo, hi))
    if re.search(r'\d', e['strategy']):
        err('%s strategy has digits' % e['key'])
    if len(re.findall(r'[.!?](\s|$)', e['strategy'])) > 2:
        err('%s strategy longer than two sentences' % e['key'])
for k, v in texts.items():
    if re.search(r'[^\x20-\x7e]', v or '') or re.search(r'[<>&%]', v or ''):
        err('%s: forbidden character' % k)

# ------------------------------------------------------------------ values (wonder_rebalance model)
targets = {}
for l in io.open(os.path.join(G.HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    targets[p[0]] = float(p[2])
report = []
for e in G.SPEC:
    t = 'BUILDING_' + e['key']
    era = G.tech_era(e['tech'])
    v = W.value(blds[t], W.era_index(era))[0]
    c = int(blds[t]['iCost'].text)
    per = v / (c / 1000.0)
    line = '%-44s %-22s value %6.1f  per 1000 %5.2f' % (t, era[8:], v, per)
    if e['kind'] == 'WW':
        line += '  target %.2f' % targets[era]
        if per < targets[era]:
            err('%s value %.2f per 1000 below the era median %.2f' % (t, per, targets[era]))
    if e['kind'] == 'NW' and e.get('capstone'):
        # review: tools/capstone_plan.py model - investment = own iCost + prerequisite WONDERS only (here: none)
        inv = c
        for pr in blds[t]['PrereqAmountBuildings']:
            bt = [x for x in pr if ln(x) == 'BuildingType'][0].text
            n = int([x for x in pr if ln(x) == 'iNumBuildingNeeded'][0].text)
            if 'iMaxGlobalInstances' in blds[bt] or 'iMaxPlayerInstances' in blds[bt]:
                inv += int(blds[bt]['iCost'].text) * n
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(t)
        tgt = 1.5 * targets[era] * inv / 1000.0
        if not CR.ok(v, tgt):
            err('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (t, v, tgt))
        if v > tgt * 1.05:
            err('%s above the capstone rule: %.1f > 1.05 x %.1f' % (t, v, tgt))
        line += '  capstone target %.1f (investment %d)' % (tgt, inv)
        if v < tgt * 0.95:
            err('%s capstone value %.1f < 1.5 x rule %.1f' % (t, v, tgt))
    report.append(line)

# ------------------------------------------------------------------ space caps (ROUND9_GUIDE 5, Transhuman ordinary)
CAPS = {'C2C_ERA_NANOTECH': (40, 10), 'C2C_ERA_TRANSHUMAN': (60, 15), 'C2C_ERA_GALACTIC': (90, 25)}
for e in space:
    t = 'BUILDING_' + e['key']
    k = blds[t]
    era = G.tech_era(e['tech'])
    # review: a waiting space building (TechTypes on a later live technology) is capped by the later era
    for at in e.get('and_techs', []):
        ae = G.R['techs'][at]['era']
        if W.ERAS.index(ae) > W.ERAS.index(era):
            era = ae
    mult = {'REG': 1, 'NW': 2, 'WW': 4}[e['kind']]
    com = sum(int(x.text) for x in k['CommerceChanges']) if 'CommerceChanges' in k else 0
    prod = int(list(k['YieldChanges'])[1].text) if 'YieldChanges' in k and len(list(k['YieldChanges'])) > 1 else 0
    if com > CAPS[era][0] * mult:
        err('%s flat commerce %d > cap %d' % (t, com, CAPS[era][0] * mult))
    if prod > CAPS[era][1] * mult:
        err('%s production %d > cap' % (t, prod))
    if 'YieldChanges' in k and int(list(k['YieldChanges'])[0].text) > 0:
        err('%s gives food' % t)
    for tag in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                'iHealthPercentPerPopulation', 'iFreeTechs', 'iGlobalPopulationChange', 'iTradeRoutes'):
        if tag in k:
            err('%s has forbidden %s' % (t, tag))
    pct = [int(x.text) for x in k['CommerceModifiers']] if 'CommerceModifiers' in k else []
    lim = {'REG': 3, 'NW': 8, 'WW': 15}[e['kind']]
    if len([p for p in pct if p]) > 1 or any(p > lim for p in pct):
        err('%s percent modifiers %s beyond the cap' % (t, pct))
    if 'SpecialistCounts' in k and sum(int(x.text) for x in k['SpecialistCounts'].iter() if ln(x) == 'iSpecialistCount') > 2:
        err('%s more than 2 specialist slots' % t)
    hh = sum(int(k[x].text) for x in ('iHappiness', 'iHealth') if x in k)
    if hh > 5:
        err('%s happiness + health %d > 5' % (t, hh))
    cats = [x.text for x in k['MapCategoryTypes']]
    # round 11 (DECISIONS_R11 10): orbital CISLUNAR + SOLAR_SYSTEM, or named worlds where the thing belongs there
    named = {'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN',
             'MAPCATEGORY_TITANIC'}
    if cats != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'] and not (cats and set(cats) <= named):
        err('%s map categories %s' % (t, cats))
    if not e.get('space'):
        err('%s: no cap note' % t)

# ------------------------------------------------------------------ units
uroot = etree.parse(UFILE).getroot()
col = dict((t, i) for i, t in enumerate(G.ORDER))
for u in uroot.iter():
    if ln(u) != 'UnitInfo':
        continue
    k = dict((ln(c), c) for c in u if ln(c))
    t = k['Type'].text
    tech = k['PrereqTech'].text
    for x in (k['UnitUpgrades'] if 'UnitUpgrades' in k else []):
        tgt = x.text
        mine = [r for r in G.UNITS if r['t'] == tgt]
        if mine:
            if col[mine[0]['tech']] <= col[tech]:
                err('%s upgrades to %s at an earlier or equal technology' % (t, tgt))
        else:
            ti = G.R['techs']
            warn('%s upgrades to live %s: check its column is later than %s (plan)' % (t, tgt, tech))
    if 'MapCategoryTypes' not in k:
        err('%s without MapCategoryTypes' % t)

# ------------------------------------------------------------------ sources in the notes
notes = io.open(os.path.join(G.RQ, 'notes_RQ.md'), encoding='utf-8').read()
src = notes.split('## 5. Sources', 1)
if len(src) < 2:
    err('notes_RQ.md has no "## 5. Sources" section')
else:
    body = src[1]
    for e in G.SPEC:
        if ('BUILDING_' + e['key']) not in body:
            err('no source line for BUILDING_%s in notes_RQ.md' % e['key'])
    for t in G.ORDER:
        if t not in body:
            err('no source line for %s in notes_RQ.md' % t)
    for r in G.UNITS:
        if r['t'] not in body:
            err('no source line for %s in notes_RQ.md' % r['t'])

for l in report:
    print(l)
for m in WARN:
    print('WARN ', m)
for m in ERR:
    print('ERROR', m)
print('VERIFY_RQ: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
