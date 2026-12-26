# -*- coding: ascii -*-
"""Checker for Horizons batch BL "Laboratories" (round 9). Reads the GENERATED files (not the generator's table),
SLOTS_R9.tsv, orbital_buildings_now_r9.tsv and the cost table, and checks the rules of ROUND9_GUIDE 4, 5, 6.1, 7:

  R1  slots: exactly one building on every technology whose `slots` names BL, and nothing elsewhere (34)
  R2  cost = rule_REG / rule_NW at the technology's cost_col
  R3  categories exactly MAPCATEGORY_CISLUNAR + MAPCATEGORY_SOLAR_SYSTEM
  R4  shape: iHurryCostModifier 10000; ordinary 1/1/1/1 + iConquestProb 66; NW iMaxPlayerInstances 1, bNeverCapture 1,
      count / materials 0, MovieDefineTag; Advisor, Flavors, ArtDefineTag everywhere
  R5  flat caps per era (NW twice): commerce sum 40/60/90, production 10/15/25, happiness+health 4/5/5, specialists 2
  R6  percent modifiers: an ordinary building at most one, of at most 3; a NW at most 8; maintenance -5/-10/-15
  R7  never: food, per-citizen tags, iPrereqPopulation, free techs / units / golden ages / population, work radius,
      trade routes, victory tags
  R8  five National Wonders, at least one per era
  R9  great-people rate on at most 6 buildings, at most 3 points each, NW up to 3 as well (guide 6.1)
  R10 at least a third of the batch does something besides research (specialist, education, culture, GP, other)
  R11 property sources: magnitude 5..35 a turn
  R12 prerequisite buildings: live orbital buildings or this batch's, unlocked no later than the building itself
  R13 texts: name / pedia / strategy for every building, every key used; pedia 60-160 words; strategy 1-2 sentences;
      ASCII; no percent sign, no raw < > &
  R14 art: an icon for every building, a splash for every NW, briefs of two sentences or more
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BL))
R9 = os.path.join(HZ, 'content', 'r9')
ERR = []


def err(rule, msg):
    ERR.append('%s %s' % (rule, msg))


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def strip_ns(tree):
    for el in tree.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return tree


def txt(el, tag, d=None):
    x = el.find(tag)
    return d if x is None else (x.text or '').strip()


def ints(el, tag, child):
    x = el.find(tag)
    return [] if x is None else [int(c.text) for c in x.findall(child)]


SLOTS = dict((d['type'], d) for d in read_tsv(os.path.join(R9, 'SLOTS_R9.tsv')))
MINE = [t for t, d in SLOTS.items() if 'BL' in d['slots'].split()]
RULE = {}
for d in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if d.get('cost_col'):
        RULE[int(d['cost_col'])] = {'REG': int(d['rule_REG']), 'NW': int(d['rule_NW'])}
ORB = dict((d['type'], d) for d in read_tsv(os.path.join(R9, 'orbital_buildings_now_r9.tsv')))

bfile = os.path.join(BL, 'Modules', 'Horizons', 'Horizons_BL_CIV4BuildingInfos.xml')
tfile = os.path.join(BL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BL_CIV4GameText.xml')
blds = strip_ns(ET.parse(bfile).getroot()).findall('BuildingInfos/BuildingInfo')
texts = dict((txt(t, 'Tag'), t.find('English').text or '') for t in strip_ns(ET.parse(tfile).getroot()).findall('TEXT'))
mine_types = dict((txt(b, 'Type'), b) for b in blds)

CAPS = {'Nanotech': (40, 10, 4), 'Transhuman': (60, 15, 5), 'Stellar': (90, 25, 5)}
MAINT = {'Nanotech': -5, 'Transhuman': -10, 'Stellar': -15}
FORBIDDEN = ['YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
             'iHealthPercentPerPopulation', 'iPrereqPopulation', 'FreeTechs', 'iFreeTechs', 'FreeUnits', 'FreeUnitClass',
             'iGoldenAgeModifier', 'bGoldenAge', 'iGlobalPopulationChange', 'iWorkableRadius', 'iTradeRoutes',
             'iGlobalTradeRoutes', 'iCoastalTradeRoutes', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds',
             'iFoodKept', 'iFreeSpecialist', 'FreeSpecialistCounts', 'NewCityFree', 'iPopulationChange']
PCT_TAGS = ['CommerceModifiers', 'YieldModifiers', 'iGreatPeopleRateModifier', 'iMilitaryProductionModifier',
            'iSpaceProductionModifier', 'iFreeExperience', 'iTradeRouteModifier', 'iForeignTradeRouteModifier',
            'iHealthPercentPerPopulation', 'iExperience', 'CommerceChangeDoubleTimes', 'SpecialistExtraCommerces']

# ------------------------------------------------------------------ R1 slots
per_tech = {}
for b in blds:
    per_tech.setdefault(txt(b, 'PrereqTech'), []).append(txt(b, 'Type'))
for t in MINE:
    if len(per_tech.get(t, [])) != 1:
        err('R1', '%s holds %d buildings, owes 1: %s' % (t, len(per_tech.get(t, [])), per_tech.get(t)))
for t in per_tech:
    if t not in MINE:
        err('R1', '%s is not a BL slot technology: %s' % (t, per_tech[t]))

nw_eras = []
gp_n = 0
other_n = 0
for b in blds:
    T = txt(b, 'Type')
    tech = txt(b, 'PrereqTech')
    row = SLOTS.get(tech)
    if row is None:
        continue
    era = row['era']
    nw = txt(b, 'iMaxPlayerInstances') == '1'
    kind = 'NW' if nw else 'REG'
    if nw:
        nw_eras.append(era)
    k = 2 if nw else 1
    # R2
    want = RULE[int(row['cost_col'])][kind]
    if int(txt(b, 'iCost')) != want:
        err('R2', '%s iCost %s, cost table says %d' % (T, txt(b, 'iCost'), want))
    # R3
    cats = sorted(c.text for c in b.findall('MapCategoryTypes/MapCategoryType'))
    if cats != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
        err('R3', '%s categories %s' % (T, cats))
    # R4
    if txt(b, 'iHurryCostModifier') != '10000':
        err('R4', '%s iHurryCostModifier' % T)
    ratings = [txt(b, t) for t in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                                   'iCostComplexityModifier')]
    if nw:
        if txt(b, 'bNeverCapture') != '1' or ratings[1] != '0' or ratings[2] != '0' or not txt(b, 'MovieDefineTag'):
            err('R4', '%s National Wonder shape' % T)
    else:
        if ratings != ['1'] * 4 or txt(b, 'iConquestProb') != '66':
            err('R4', '%s ordinary shape %s conquest %s' % (T, ratings, txt(b, 'iConquestProb')))
    for tag in ('Advisor', 'ArtDefineTag', 'Description', 'Civilopedia', 'Strategy'):
        if not txt(b, tag):
            err('R4', '%s lacks %s' % (T, tag))
    if b.find('Flavors/Flavor') is None:
        err('R4', '%s lacks Flavors' % T)
    # R5
    cm, prod, hh = CAPS[era]
    com = ints(b, 'CommerceChanges', 'iCommerce')
    yc = ints(b, 'YieldChanges', 'iYield')
    hap = int(txt(b, 'iHappiness', '0'))
    hea = int(txt(b, 'iHealth', '0'))
    spec = sum(int(txt(s, 'iSpecialistCount')) for s in b.findall('SpecialistCounts/SpecialistCount'))
    if sum(com) > cm * k or min(com + [0]) < 0:
        err('R5', '%s commerce %s over %d' % (T, com, cm * k))
    if len(yc) > 0 and yc[0] != 0:
        err('R7', '%s gives food %s' % (T, yc))
    if (yc[1] if len(yc) > 1 else 0) > prod * k:
        err('R5', '%s production %s over %d' % (T, yc, prod * k))
    if hap + hea > hh * k or hap < 0 or hea < 0:
        err('R5', '%s happiness+health %d over %d' % (T, hap + hea, hh * k))
    if spec > 2 * k:
        err('R5', '%s specialists %d' % (T, spec))
    # R6
    pct = []
    for tag in PCT_TAGS:
        x = b.find(tag)
        if x is None:
            continue
        vals = [int(c.text) for c in x.iter() if c is not x and c.text and re.match(r'^-?\d+$', c.text.strip())]
        pct += [(tag, v) for v in vals if v]
    if nw:
        if any(abs(v) > 8 for _, v in pct):
            err('R6', '%s NW percent modifier over 8: %s' % (T, pct))
    else:
        if len(pct) > 1 or any(abs(v) > 3 for _, v in pct):
            err('R6', '%s percent modifiers %s' % (T, pct))
    mm = int(txt(b, 'iMaintenanceModifier', '0'))
    if mm and (mm > 0 or mm < MAINT[era]):
        err('R6', '%s iMaintenanceModifier %d' % (T, mm))
    # R7
    for tag in FORBIDDEN:
        if b.find(tag) is not None:
            err('R7', '%s uses forbidden %s' % (T, tag))
    # R9 / R10
    gpr = int(txt(b, 'iGreatPeopleRateChange', '0'))
    if gpr:
        gp_n += 1
        if gpr > 3:
            err('R9', '%s great-people points %d' % (T, gpr))
    props = b.findall('PropertyManipulators/PropertySource')
    sprops = b.findall('Properties/Property')  # static form (decision 22; follow-up by r9-rev-b)
    if spec or gpr or props or sprops or(len(com) > 2 and com[2]) or (len(com) > 3 and com[3]) or hap or hea or \
            (len(yc) > 1 and yc[1]) or (com and com[0]):
        other_n += 1
    # R11
    for p in props:
        v = int(txt(p, 'iAmountPerTurn'))
        if not 5 <= abs(v) <= 35:
            err('R11', '%s property %s %d' % (T, txt(p, 'PropertyType'), v))
    # R12
    myx = int(row['x'])
    for pb in b.findall('PrereqInCityBuildings/BuildingType'):
        p = pb.text
        if p in ORB:
            px = int(ORB[p]['x'])
            if 'CISLUNAR' not in ORB[p]['categories'] or 'SOLAR_SYSTEM' not in ORB[p]['categories']:
                err('R12', '%s needs %s, which is not buildable in both orbital categories' % (T, p))
        elif p in mine_types:
            px = int(SLOTS[txt(mine_types[p], 'PrereqTech')]['x'])
        else:
            err('R12', '%s needs unknown %s' % (T, p))
            continue
        if px > myx:
            err('R12', '%s needs %s unlocked later (x%d > x%d)' % (T, p, px, myx))

# R8
if len(nw_eras) != 5 or set(nw_eras) != {'Nanotech', 'Transhuman', 'Stellar'}:
    err('R8', 'National Wonders: %s' % nw_eras)
if gp_n > 6:
    err('R9', '%d buildings with great-people points' % gp_n)
if other_n * 3 < len(blds):
    err('R10', 'only %d of %d do something besides research' % (other_n, len(blds)))

# ------------------------------------------------------------------ R13 texts
used = set()
for b in blds:
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        used.add(txt(b, tag))
for key in used:
    if key not in texts:
        err('R13', 'missing text %s' % key)
for key, v in texts.items():
    if key not in used:
        err('R13', 'unused text %s' % key)
    if re.search(r'[^\x20-\x7e]', v) or '%' in v or '<' in v or '>' in v or '&' in v:
        err('R13', '%s has a forbidden character' % key)
    if key.endswith('_PEDIA'):
        w = len(v.split())
        if not 60 <= w <= 160:
            err('R13', '%s %d words' % (key, w))
    if key.endswith('_STRATEGY'):
        s = len(re.findall(r'[.!?](\s|$)', v))
        if not 1 <= s <= 2:
            err('R13', '%s %d sentences' % (key, s))
raw = io.open(bfile, encoding='utf-8').read() + io.open(tfile, encoding='utf-8').read()
if re.search(r'[^\x09\x0a\x0d\x20-\x7e]', raw):
    err('R13', 'non-ASCII byte in the generated XML')

# ------------------------------------------------------------------ R14 art
art = read_tsv(os.path.join(BL, 'art_BL.tsv'))
have = set((a['id'], a['kind']) for a in art)
for b in blds:
    i = 'hz_' + txt(b, 'Type')[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        err('R14', 'no icon for %s' % i)
    if txt(b, 'iMaxPlayerInstances') == '1' and (i, 'splash') not in have:
        err('R14', 'no splash for %s' % i)
for a in art:
    if len(re.findall(r'\.(\s|$)', a['brief'])) < 2:
        err('R14', '%s %s brief has fewer than two sentences' % (a['id'], a['kind']))

for e in ERR:
    print(e)
eras = {}
for b in blds:
    k = (SLOTS[txt(b, 'PrereqTech')]['era'], 'NW' if txt(b, 'iMaxPlayerInstances') == '1' else 'REG')
    eras[k] = eras.get(k, 0) + 1
print('counts: %s' % ', '.join('%s %s %d' % (k[0], k[1], v) for k, v in sorted(eras.items())))
print('great-people buildings %d, buildings with a second use %d of %d' % (gp_n, other_n, len(blds)))
print('verify_bl: %d buildings, %d errors' % (len(blds), len(ERR)))
sys.exit(1 if ERR else 0)
