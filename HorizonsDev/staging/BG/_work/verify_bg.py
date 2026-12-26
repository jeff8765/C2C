# -*- coding: ascii -*-
"""Checker for Horizons batch BG "Charters" (round 9). Reads the GENERATED files (not the generator's table), the slot
plan and the cost table, and checks the rules of this batch (ROUND9_GUIDE 5 and 6.6, DECISIONS_R9 10):

  V1  exactly 40 buildings: the eight fixed charter Types + 32 line steps, every Type BUILDING_HZ_..., names unique
  V2  slots: the technologies are exactly batch BG's slots in SLOTS_R9.tsv (16 Nanotech / 12 Transhuman / 12 Stellar)
  V3  cost = rule_REG of cost_levels_r8.tsv at the technology's cost_col
  V4  shape: MapCategoryTypes exactly CISLUNAR + SOLAR_SYSTEM; iHurryCostModifier 10000; ratings 1/1/1/1;
      iConquestProb 66; no wonder tags; Strategy, Advisor, Flavors present
  V5  chains: a charter needs exactly BUILDING_HZ_BERNAL_SPHERE; step k needs its charter (and step k-1 for k > 1);
      never PrereqNotInCityBuildings or iPrereqPopulation (charters are not exclusive)
  V6  gates: ConstructCondition = Greater(ATTRIBUTE_POPULATION, 30 / 40 / 90 / 160 / 240) for charter / steps 1-4
  V7  eras: charter and step 1 Nanotech, step 2 Transhuman, step 3 Transhuman or Stellar, step 4 Stellar; the cost
      column never falls along a line
  V8  per-citizen effects only on the charter and the last step, at most one each, at most 25 hundredths (one commerce
      or yield kind); per-population happiness / health at most 5 percent; the Granary charter has none
  V9  caps per era (guide 5): flat commerce 40/60/90, production 10/15/25, happiness + health 4/5/5, specialist slots
      2; percent modifiers at most one per building, at most 5 on a charter / last step and 3 elsewhere;
      iMaintenanceModifier -5 at most (ordinary); defence and espionage defence at most 25; exactly one trade route (Free Port
      charter); property sources within -35..+35
  V10 food only in the Granary line, 120 at most over the line, none per citizen
  V11 never: free techs / units / bonuses, golden ages, population, work radius, victory tags, NewCityFree
  V12 texts: name / pedia / strategy for every building, every key used and present; pedia 80-160 words; strategy
      one or two sentences naming the gate; ASCII only, no % < > &
  V13 flavors: 10 on charters and last steps, 8 on the middle steps (comparable weight)
  V14 art: one icon row per building (id hz_<key>), briefs of two sentences or more
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BG))
if '--root' in sys.argv:
    BG = sys.argv[sys.argv.index('--root') + 1]
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9

ERR = []


def err(rule, msg):
    ERR.append('%s %s' % (rule, msg))


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def txt(el, tag):
    x = el.find(tag)
    return None if x is None else (x.text or '').strip()


def ints(el, tag, child):
    x = el.find(tag)
    return [] if x is None else [int(c.text) for c in x.findall(child)]


SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
MOD = os.path.join(BG, 'Modules', 'Horizons', 'Horizons_BG_CIV4BuildingInfos.xml')
GT = os.path.join(BG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BG_CIV4GameText.xml')
blds = strip_ns(ET.parse(MOD).getroot()).findall('BuildingInfos/BuildingInfo')
texts = dict((txt(t, 'Tag'), t.find('English').text or '') for t in strip_ns(ET.parse(GT).getroot()).findall('TEXT'))
raw = io.open(MOD, encoding='utf-8').read() + io.open(GT, encoding='utf-8').read()

GATES = [30, 40, 90, 160, 240]
CAP_COM = {'Nanotech': 40, 'Transhuman': 60, 'Stellar': 90}
CAP_PROD = {'Nanotech': 10, 'Transhuman': 15, 'Stellar': 25}
CAP_HH = {'Nanotech': 4, 'Transhuman': 5, 'Stellar': 5}
CAP_MAINT = {'Nanotech': -5, 'Transhuman': -5, 'Stellar': -5}   # validator R9-E7: -5 / -10 / -15 = ordinary / NW / WW
PCT_TAGS = ['CommerceModifiers', 'YieldModifiers', 'iMilitaryProductionModifier', 'UnitCombatProdModifiers',
            'DomainProductionModifiers', 'iGreatPeopleRateModifier', 'iSpaceProductionModifier',
            'iGlobalSpaceProductionModifier', 'iFreeExperience']
NEVER = ['FreeTechs', 'iFreeTechs', 'FreeBuilding', 'FreeUnits', 'iGoldenAge', 'iGlobalPopulationChange',
         'iPopulationChange', 'iWorkableRadius', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds',
         'NewCityFree', 'ExtraFreeBonuses', 'FreeBonus', 'iTechPercent', 'iFreePromotion', 'FreePromoTypes',
         'iPrereqPopulation', 'PrereqNotInCityBuildings', 'iMaxGlobalInstances', 'iMaxPlayerInstances',
         'MovieDefineTag', 'iGlobalTradeRoutes', 'iCoastalTradeRoutes']

# ------------------------------------------------------------------ index the batch
types = [txt(b, 'Type') for b in blds]
by_type = dict(zip(types, blds))
if len(blds) != 40:
    err('V1', '%d buildings, 40 wanted' % len(blds))
if len(set(types)) != len(types):
    err('V1', 'duplicate Types')
for t in hz_r9.CHARTERS:
    if t not in by_type:
        err('V1', 'fixed charter Type %s missing' % t)
names = [texts.get('TXT_KEY_' + t) for t in types]
if len(set(names)) != len(names):
    err('V1', 'duplicate display names')

# line structure from the prerequisites: charter -> steps
step_of, line_of = {}, {}
for t in hz_r9.CHARTERS:
    step_of[t], line_of[t] = 0, t
changed = True
while changed:
    changed = False
    for t, b in by_type.items():
        if t in step_of:
            continue
        reqs = [x.text for x in b.findall('PrereqInCityBuildings/BuildingType')]
        known = [r for r in reqs if r in step_of]
        if known and len(known) == len(reqs):
            step_of[t] = max(step_of[r] for r in known) + 1
            line_of[t] = line_of[known[0]]
            changed = True
for t in types:
    if t not in step_of:
        err('V5', '%s is not reachable from a charter' % t)

# ------------------------------------------------------------------ V2 slots
want = hz_r9.slots_of('BG', SLOTS)
have = {}
for b in blds:
    have[txt(b, 'PrereqTech')] = have.get(txt(b, 'PrereqTech'), 0) + 1
for tech in set(want) | set(have):
    if want.get(tech, 0) != have.get(tech, 0):
        err('V2', '%s: %d buildings, %d slots' % (tech, have.get(tech, 0), want.get(tech, 0)))
eras = {}
for b in blds:
    e = SLOTS.get(txt(b, 'PrereqTech'), {}).get('era', '?')
    eras[e] = eras.get(e, 0) + 1
if eras != {'Nanotech': 16, 'Transhuman': 12, 'Stellar': 12}:
    err('V2', 'era counts %s' % eras)

food_line = {}
trade_total = 0
for t, b in by_type.items():
    tech = txt(b, 'PrereqTech')
    s = SLOTS.get(tech)
    if not s:
        continue
    era = s['era']
    step = step_of.get(t, -1)
    line = line_of.get(t)
    # V3
    if int(txt(b, 'iCost')) != COSTS[s['cost_col']]['REG']:
        err('V3', '%s iCost %s, table %d' % (t, txt(b, 'iCost'), COSTS[s['cost_col']]['REG']))
    # V4
    cats = [c.text for c in b.findall('MapCategoryTypes/MapCategoryType')]
    if sorted(cats) != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
        err('V4', '%s categories %s' % (t, cats))
    for tag, v in (('iHurryCostModifier', '10000'), ('iConquestProb', '66'), ('iCostSizeModifier', '1'),
                   ('iCostCountModifier', '1'), ('iCostMaterialsModifier', '1'), ('iCostComplexityModifier', '1')):
        if txt(b, tag) != v:
            err('V4', '%s %s = %s' % (t, tag, txt(b, tag)))
    for tag in ('Strategy', 'Advisor', 'Flavors', 'Description', 'Civilopedia', 'ArtDefineTag'):
        if b.find(tag) is None:
            err('V4', '%s lacks %s' % (t, tag))
    # V5
    reqs = sorted(x.text for x in b.findall('PrereqInCityBuildings/BuildingType'))
    if step == 0 and reqs != [hz_r9.FIRST_HULL]:
        err('V5', '%s charter prerequisites %s' % (t, reqs))
    if step >= 1:
        exp = [line] + ([r for r, bb in by_type.items() if line_of.get(r) == line and step_of.get(r) == step - 1]
                        if step > 1 else [])
        if reqs != sorted(exp):
            err('V5', '%s prerequisites %s, wanted %s' % (t, reqs, sorted(exp)))
    # V6
    g = b.find('ConstructCondition/Greater')
    if g is None or txt(g, 'AttributeType') != 'ATTRIBUTE_POPULATION' or \
            0 <= step <= 4 and int(txt(g, 'Constant')) != GATES[step]:
        err('V6', '%s population gate wrong (step %d)' % (t, step))
    if step > 4:
        err('V6', '%s is step %d, a line has four steps' % (t, step))
    # V7
    ok = {0: ['Nanotech'], 1: ['Nanotech'], 2: ['Transhuman'], 3: ['Transhuman', 'Stellar'], 4: ['Stellar']}
    if era not in ok.get(step, []):
        err('V7', '%s step %d is %s' % (t, step, era))
    if step >= 1:
        prev = [r for r, bb in by_type.items() if line_of.get(r) == line and step_of.get(r) == step - 1]
        for p in prev:
            if SLOTS[txt(by_type[p], 'PrereqTech')]['cost_col'] > s['cost_col']:
                err('V7', '%s sits before its previous step %s' % (t, p))
    # V8 per citizen
    pp = []
    for tag in ('YieldPerPopChanges', 'CommercePerPopChanges'):
        child = 'iYield' if tag.startswith('Yield') else 'iCommerce'
        vals = ints(b, tag, child)
        nz = [v for v in vals if v]
        if nz:
            pp.append(tag)
            if len(nz) > 1 or max(nz) > 25 or min(nz) < 0:
                err('V8', '%s %s %s' % (t, tag, vals))
            if tag == 'YieldPerPopChanges' and vals and vals[0]:
                err('V10', '%s food per citizen' % t)
    for tag in ('iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation'):
        if txt(b, tag):
            pp.append(tag)
            if int(txt(b, tag)) > 5:
                err('V8', '%s %s %s' % (t, tag, txt(b, tag)))
    if pp and step not in (0, 4):
        err('V8', '%s (step %d) has per-citizen %s' % (t, step, pp))
    if len(pp) > 1:
        err('V8', '%s has %d per-citizen effects' % (t, len(pp)))
    if t == 'BUILDING_HZ_CHARTER_GRANARY' and pp:
        err('V8', 'the Granary charter has a per-citizen effect')
    # V9 caps
    com = sum(ints(b, 'CommerceChanges', 'iCommerce'))
    y = ints(b, 'YieldChanges', 'iYield') + [0, 0, 0]
    if com > CAP_COM[era]:
        err('V9', '%s flat commerce %d > %d' % (t, com, CAP_COM[era]))
    if y[1] > CAP_PROD[era]:
        err('V9', '%s flat production %d > %d' % (t, y[1], CAP_PROD[era]))
    if y[2]:
        err('V9', '%s flat yield commerce' % t)
    hh = int(txt(b, 'iHappiness') or 0) + int(txt(b, 'iHealth') or 0)
    if hh > CAP_HH[era]:
        err('V9', '%s happiness + health %d > %d' % (t, hh, CAP_HH[era]))
    sp = sum(int(txt(c, 'iSpecialistCount')) for c in b.findall('SpecialistCounts/SpecialistCount'))
    if sp > 2:
        err('V9', '%s %d specialist slots' % (t, sp))
    pct = []
    for tag in PCT_TAGS:
        el = b.find(tag)
        if el is None:
            continue
        vals = [int(x.text) for x in el.iter() if x.text and re.match(r'^-?\d+$', x.text.strip())]
        pct += [(tag, v) for v in vals if v]
    if len(pct) > 1:
        err('V9', '%s has %d percent modifiers %s' % (t, len(pct), pct))
    lim = 5 if step in (0, 4) else 3
    for tag, v in pct:
        if v > lim or v < 0:
            err('V9', '%s %s %d (cap %d)' % (t, tag, v, lim))
    m = int(txt(b, 'iMaintenanceModifier') or 0)
    if m < CAP_MAINT[era] or m > 0:
        err('V9', '%s iMaintenanceModifier %d (cap %d)' % (t, m, CAP_MAINT[era]))
    for tag in ('iDefense', 'iBombardDefense', 'iEspionageDefense'):
        if int(txt(b, tag) or 0) > 25:
            err('V9', '%s %s %s > 25' % (t, tag, txt(b, tag)))
    trade_total += int(txt(b, 'iTradeRoutes') or 0)
    if txt(b, 'iTradeRoutes') and t != 'BUILDING_HZ_CHARTER_FREE_PORT':
        err('V9', '%s has a trade route' % t)
    for ps in b.findall('PropertyManipulators/PropertySource'):
        a = txt(ps, 'iAmountPerTurn')
        if a is None or not re.match(r'^-?\d+$', a) or abs(int(a)) > 35:
            err('V9', '%s property source %s' % (t, a))
    # V10
    if y[0]:
        food_line[line] = food_line.get(line, 0) + y[0]
    # V11
    for tag in NEVER:
        if b.find(tag) is not None:
            err('V11', '%s has %s' % (t, tag))
    # V13
    fl = sum(int(txt(f, 'iFlavor')) for f in b.findall('Flavors/Flavor'))
    if fl != (10 if step in (0, 4) else 8):
        err('V13', '%s flavour weight %d' % (t, fl))
if trade_total != 1:
    err('V9', '%d trade routes in the batch, 1 wanted' % trade_total)
for line, f in food_line.items():
    if line != 'BUILDING_HZ_CHARTER_GRANARY':
        err('V10', 'food in the line of %s' % line)
    elif f > 120:
        err('V10', 'Granary line food %d > 120' % f)
lines = {}
for t in types:
    lines.setdefault(line_of.get(t), []).append(step_of.get(t))
for l, st in lines.items():
    if sorted(st) != [0, 1, 2, 3, 4]:
        err('V5', 'line %s steps %s' % (l, sorted(st)))

# ------------------------------------------------------------------ V12 texts
used = set(re.findall(r'TXT_KEY_[A-Z0-9_]+', io.open(MOD, encoding='utf-8').read()))
for k in used:
    if k not in texts:
        err('V12', 'missing text %s' % k)
for k in texts:
    if k not in used:
        err('V12', 'unused text %s' % k)
for k, v in texts.items():
    try:
        v.encode('ascii')
    except UnicodeEncodeError:
        err('V12', '%s not ASCII' % k)
    if re.search(r'[%<>&]', v):
        err('V12', '%s has a forbidden character' % k)
    if k.endswith('_PEDIA'):
        n = len(v.split())
        if not 80 <= n <= 160:
            err('V12', '%s %d words' % (k, n))
    if k.endswith('_STRATEGY'):
        n = len(re.findall(r'[.!?](\s|$)', v))
        if n > 2:
            err('V12', '%s has %d sentences' % (k, n))
        if 'citizens while it is being built' not in v:
            err('V12', '%s does not name the gate' % k)
try:
    raw.encode('ascii')
except UnicodeEncodeError:
    err('V12', 'non-ASCII byte in a generated file')

# ------------------------------------------------------------------ V14 art
art = io.open(os.path.join(BG, 'art_BG.tsv'), encoding='ascii').read().splitlines()
if art[0].split('\t') != ['id', 'kind', 'subject', 'brief']:
    err('V14', 'art header %r' % art[0])
rows = [r.split('\t') for r in art[1:] if r.strip()]
ids = [r[0] for r in rows if r[1] == 'icon']
for t in types:
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if i not in ids:
        err('V14', 'no icon request %s' % i)
for r in rows:
    if len(r) != 4 or len(re.findall(r'[.!?](\s|$)', r[3])) < 2:
        err('V14', 'art row %s brief too short or malformed' % r[0])
if len(rows) != len(types):
    err('V14', '%d art rows for %d buildings' % (len(rows), len(types)))

for e in ERR:
    print(e)
print('verify_bg: %d buildings, %d lines, %d text entries, %d art rows - ERRORS: %d' % (
    len(blds), len(lines), len(texts), len(rows), len(ERR)))
sys.exit(1 if ERR else 0)
