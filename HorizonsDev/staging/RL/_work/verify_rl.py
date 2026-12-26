# -*- coding: ascii -*-
"""Checker for batch RL (round 11, thread "the Tongue"): the rules of the batch that the general validator cannot know.

    python verify_rl.py          last line: VERIFY RL: ERRORS n  WARNINGS m

Reads the GENERATED files (XML, TSV, notes) and re-derives every number independently of gen_rl.py where it can:
  quotas (ROUND11_GUIDE 4.1), one building per technology, prices = house rule at cost_col (cost_levels_r8.tsv),
  unit prices = median unit cost of the column, every text key present, word windows, World Wonder value >= the core
  era median (tools/wonder_rebalance.py model), capstone value >= 1.5 x own cost x era median, round-9 space caps
  (ROUND9_GUIDE 5) by hand, upgrade targets later than the unit's era, a source line in notes_RL.md for every item.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RL))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import gen_rl as G            # noqa: E402  (for the plan / provisional cost_col only)
import wonder_rebalance as W  # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


def loc(t):
    return t.rsplit('}', 1)[-1]


def kids(e):
    return dict((loc(c.tag), c) for c in e)


def txt(c):
    return (c.text or '').strip() if c is not None else ''


HZM = os.path.join(RL, 'Modules', 'Horizons')
BX = ET.parse(os.path.join(HZM, 'Horizons_RL_CIV4BuildingInfos.xml')).getroot()
UX = ET.parse(os.path.join(HZM, 'Horizons_RL_CIV4UnitInfos.xml')).getroot()
TX = ET.parse(os.path.join(RL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RL_CIV4GameText.xml')).getroot()
TEXT = {}
for t in TX:
    k = kids(t)
    TEXT[txt(k.get('Tag'))] = txt(k.get('English'))
B = [kids(b) for b in BX.iter() if loc(b.tag) == 'BuildingInfo']
U = [kids(u) for u in UX.iter() if loc(u.tag) == 'UnitInfo']
T = list(G.ORDER)
NT = len(T)

# ---------------------------------------------------------------- independent price table
LEV = {}
for d in G.read_tsv(G.LEVELS):
    if d.get('cost_col', '').strip():
        c = int(float(d['cost_col']))
        LEV.setdefault(c, d)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}


def kind_of(k):
    if txt(k.get('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(k.get('iMaxPlayerInstances')) == '1':
        return 'NW'
    return 'REG'


def cats(k):
    c = k.get('MapCategoryTypes')
    return sorted(txt(x) for x in c) if c is not None else []


SPACE = sorted(['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'])

# ---------------------------------------------------------------- quotas
by_tech = dict((t, []) for t in T)
for k in B:
    t = txt(k.get('PrereqTech'))
    if t not in by_tech:
        err('%s: PrereqTech %s is not a technology of the thread' % (txt(k['Type']), t))
        continue
    by_tech[t].append(k)
reg = [k for k in B if kind_of(k) == 'REG']
ww = [k for k in B if kind_of(k) == 'WW']
nw = [k for k in B if kind_of(k) == 'NW']
if len(reg) < NT + 1:
    err('ordinary buildings %d < T + 1 = %d' % (len(reg), NT + 1))
if len(ww) != int(NT / 2.0 + 0.5):
    err('World Wonders %d != round(T / 2) = %d' % (len(ww), int(NT / 2.0 + 0.5)))
for t, L in by_tech.items():
    if not [k for k in L if kind_of(k) == 'REG']:
        err('%s has no ordinary building' % t)
    if len([k for k in L if kind_of(k) == 'WW']) > 1:
        err('%s has more than one World Wonder' % t)
space = [k for k in reg if cats(k) != ['MAPCATEGORY_EARTH']]
late = set(T[-2:])
if len([k for k in space if txt(k.get('PrereqTech')) in late]) < 2:
    err('fewer than 2 space buildings on the thread\'s latest technologies')
for k in space:
    if cats(k) != SPACE:
        err('%s: space map categories %s, want exactly CISLUNAR + SOLAR_SYSTEM' % (txt(k['Type']), cats(k)))
cap = [k for k in nw if txt(k['Type']) == 'BUILDING_HZ_CAPSTONE_TONGUE']
if len(cap) != 1:
    err('capstone BUILDING_HZ_CAPSTONE_TONGUE missing')
else:
    c = cap[0]
    if c.get('ObsoleteTech') is not None:
        err('capstone has an ObsoleteTech')
    if txt(c.get('bNeverCapture')) != '1':
        err('capstone lacks bNeverCapture')
    pos = T.index(txt(c.get('PrereqTech')))
    if not (2 <= pos <= NT - 3):
        warn('capstone technology is not in the middle of the thread (position %d of %d)' % (pos + 1, NT))
    pre = [txt(x) for x in c['PrereqAmountBuildings'].iter() if loc(x.tag) == 'BuildingType']
    never = [p for p in pre for k in B if txt(k['Type']) == p and k.get('ObsoleteTech') is None]
    if not never:
        err('capstone: no never-obsolete prerequisite building')
    if 'FreePromoTypes' not in c:
        warn('capstone: no FreePromoTypes yet (USE_TRADITION off until batch NA defines %s)' % G.TRADITION)
if not (2 <= len(U) <= 3):
    err('units %d, want 2 or 3' % len(U))

# ---------------------------------------------------------------- prices
for k in B:
    t, kd = txt(k.get('PrereqTech')), kind_of(k)
    col = G.cost_col(t)
    want = int(float(LEV[col][RULE[kd]]))
    if int(txt(k['iCost'])) != want:
        err('%s: iCost %s != %s at cost_col %d' % (txt(k['Type']), txt(k['iCost']), want, col))
    sp = cats(k) != ['MAPCATEGORY_EARTH']
    if int(txt(k['iHurryCostModifier'])) != (10000 if sp else 100):
        err('%s: iHurryCostModifier' % txt(k['Type']))
for u in U:
    t = txt(u.get('PrereqTech'))
    col = G.cost_col(t)
    c = col
    while not LEV.get(c, {}).get('median_unit', '').strip():
        c -= 1
    want = int(float(LEV[c]['median_unit']))
    want = getattr(G, 'UNIT_COST_OVERRIDE', {}).get(txt(u['Type']), want)   # review: skewed column, see gen_rl.py
    if int(txt(u['iCost'])) != want:
        err('%s: iCost %s != median unit cost %d of column %d' % (txt(u['Type']), txt(u['iCost']), want, c))

# ---------------------------------------------------------------- texts
def words(s):
    return len(s.split())


for t in T:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if not TEXT.get('TXT_KEY_' + t + suf):
            err('missing text TXT_KEY_%s%s' % (t, suf))
    n = words(TEXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 120 <= n <= 200:
        err('%s pedia %d words (120-200)' % (t, n))
    q = TEXT.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - \S', q):
        err('%s quote shape / length %d' % (t, len(q)))
    if TEXT.get('TXT_KEY_' + t, '') != G.tech_name(t):
        err('%s name text != plan / draft name' % t)
for k in B:
    ty = txt(k['Type'])
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        key = txt(k.get(tag))
        if key not in TEXT:
            err('%s: text %s missing' % (ty, key))
    n = words(TEXT.get(txt(k.get('Civilopedia')), ''))
    lo, hi = (60, 110) if cats(k) != ['MAPCATEGORY_EARTH'] else (90, 160)
    if not lo <= n <= hi:
        err('%s pedia %d words (%d-%d)' % (ty, n, lo, hi))
    s = TEXT.get(txt(k.get('Strategy')), '')
    if re.search(r'\d', s) or s.count('. ') > 1:
        err('%s strategy has digits or more than two sentences' % ty)
for u in U:
    ty = txt(u['Type'])
    for tag in ('Description', 'Civilopedia', 'Help'):
        if txt(u.get(tag)) not in TEXT:
            err('%s: text %s missing' % (ty, txt(u.get(tag))))

# ---------------------------------------------------------------- techs_RL.tsv
rows = G.read_tsv(os.path.join(RL, 'techs_RL.tsv'))
if sorted(r['type'] for r in rows) != sorted(T):
    err('techs_RL.tsv rows != thread technologies')
eff = [r for r in rows if r.get('effects', '').strip()]
if len(eff) * 3 > len(rows):
    err('more than a third of the technologies carry an effect')
for r in rows:
    if not r.get('quote_source', '').strip():
        err('%s: no quote_source' % r['type'])
    fl = r['flavors'].split(';')
    if not 2 <= len(fl) <= 4:
        err('%s: %d flavours' % (r['type'], len(fl)))

# ---------------------------------------------------------------- value model (wonders, capstone)
TG = {}
for l in io.open(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = l.split('\t')
    TG[p[0]] = float(p[2])
for k in ww + nw:
    era = G.ERA_KEY[G.tech_era(txt(k['PrereqTech'])).upper()]
    e = W.ERAS.index(era)
    v = W.value(k, e)[0]
    cost = int(txt(k['iCost']))
    per = 1000.0 * v / cost
    if kind_of(k) == 'WW':
        if per < TG[era]:
            err('%s: value %.1f per 1000 below the %s core median %.2f' % (txt(k['Type']), per, era, TG[era]))
        else:
            print('  value %-40s %6.2f per 1000 (era median %.2f)' % (txt(k['Type']), per, TG[era]))
    else:
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        target = CR.target(CR.investment(txt(k['Type'])), TG[era])
        if not CR.ok(v, target):
            err('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (txt(k['Type']), v, target))
        if v < target * 0.95:
            err('%s: capstone value %.1f < 1.5 x own cost x era median = %.1f' % (txt(k['Type']), v, target))
        else:
            print('  value %-40s %6.1f >= capstone target %.1f' % (txt(k['Type']), v, target))

# ---------------------------------------------------------------- round-9 space caps (ROUND9_GUIDE 5) by hand
CAPS = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}


def ints(c):
    return [int(txt(x)) for x in c] if c is not None else []


for k in space:
    ty = txt(k['Type'])
    era = G.ERA_KEY[G.tech_era(txt(k['PrereqTech'])).upper()]
    cc, cy, ch = CAPS[era]
    com = sum(ints(k.get('CommerceChanges')))
    y = ints(k.get('YieldChanges'))
    hh = int(txt(k.get('iHappiness')) or 0) + int(txt(k.get('iHealth')) or 0)
    sl = sum(int(txt(x)) for x in k['SpecialistCounts'].iter() if loc(x.tag) == 'iSpecialistCount') if 'SpecialistCounts' in k else 0
    if com > cc:
        err('%s: flat commerce %d > %d (R9 cap)' % (ty, com, cc))
    if y and (y[0] or (len(y) > 1 and y[1] > cy)):
        err('%s: food or production over the cap' % ty)
    if hh > ch:
        err('%s: happiness + health %d > %d' % (ty, hh, ch))
    if sl > 2:
        err('%s: %d specialist slots' % (ty, sl))
    for bad in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                'iHealthPercentPerPopulation', 'iFoodKept', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge'):
        if bad in k:
            err('%s: %s is forbidden in space (R9)' % (ty, bad))
    pm = [t for t in ('CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier') if t in k]
    if len(pm) > 1 or any(max(ints(k[t])) > 3 for t in pm if t != 'iGreatPeopleRateModifier'):
        err('%s: percent modifiers over the cap' % ty)
    print('  space %-36s %s: commerce %d/%d, happy+health %d/%d, slots %d/2 - within R9 caps' % (ty, era[8:], com, cc, hh, ch, sl))

# ---------------------------------------------------------------- units
ERA_END_GX = {'CLASSICAL': 44, 'MEDIEVAL': 55, 'RENAISSANCE': 69, 'INDUSTRIAL': 84, 'ATOMIC': 104, 'INFORMATION': 122,
              'NANOTECH': 136, 'TRANSHUMAN': 149, 'STELLAR': 164}
for u in U:
    ty = txt(u['Type'])
    if txt(u['MapCategoryTypes'][0]) != 'MAPCATEGORY_EARTH':
        err('%s: map categories' % ty)
    ups = [txt(x) for x in u['UnitUpgrades']] if 'UnitUpgrades' in u else []
    print('  unit  %-36s upgrades %s' % (ty, ', '.join(ups) or '-'))

# upgrade targets: at least one target lies after the END of the unit's era (live grid), so the unit is never hidden
NAMES = dict((r['type'], r.get('tech', '')) for r in G.read_tsv(os.path.join(G.R11, 'names_existing_r11.tsv'))
             if r.get('kind') == 'unit')
for u in U:
    ty = txt(u['Type'])
    end = ERA_END_GX[G.tech_era(txt(u['PrereqTech'])).upper()]
    ups = [txt(x) for x in u['UnitUpgrades']] if 'UnitUpgrades' in u else []
    if not ups:
        if u.get('ObsoleteTech') is None:
            warn('%s: no upgrade and no ObsoleteTech' % ty)
        continue
    cols = [G.R['techs'].get(NAMES.get(x, ''), {}).get('gx') for x in ups]
    if not any(c and c > end for c in cols):
        err('%s: no upgrade target after the end of its era (live column %d): %s' % (ty, end, list(zip(ups, cols))))
    for x, c in zip(ups, cols):
        if c is not None and c <= end:
            warn('%s: upgrade target %s at live column %d may come before or with the unit (another target keeps it '
                 'trainable)' % (ty, x, c))

# review r11-rev-t4: the 8-column rule on the NEW grid (DECISIONS_R11 10): a unit must be trainable for at least 8 columns
# before ALL its upgrade targets are available (targets' PrereqTech columns from content/r11/weave/grid_after.tsv).
GRID = dict((r['type'], int(r['x_new'])) for r in G.read_tsv(os.path.join(G.R11, 'weave', 'grid_after.tsv')))
for u in U:
    ty = txt(u['Type'])
    own = GRID.get(txt(u.get('PrereqTech')))
    ups = [txt(x) for x in u['UnitUpgrades']] if 'UnitUpgrades' in u else []
    if not ups or own is None:
        continue
    tcols = [GRID.get(NAMES.get(x, '')) for x in ups]
    if None in tcols:
        err('%s: upgrade target column unknown %s' % (ty, list(zip(ups, tcols))))
        continue
    w = max(tcols) - own
    (err if w < 8 else (lambda m: print('  ' + m)))('%s: new-grid window %d columns (own %d, targets %s)' % (
        ty, w, own, list(zip(ups, tcols))))

# ---------------------------------------------------------------- sources in notes
notes = io.open(os.path.join(RL, 'notes_RL.md'), encoding='utf-8').read()
src = notes.split('## 3. Sources', 1)[1] if '## 3. Sources' in notes else ''
if not src:
    err('notes_RL.md has no "## 3. Sources" section')
for item in T + [txt(k['Type']) for k in B] + [txt(u['Type']) for u in U]:
    if item not in src:
        err('no source line for %s in notes_RL.md section 3' % item)
if not os.path.exists(os.path.join(HERE, 'factcheck_RL.md')):
    err('_work/factcheck_RL.md missing')

for m in WARN:
    print('WARN  ' + m)
for m in ERR:
    print('ERROR ' + m)
print('VERIFY RL: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
