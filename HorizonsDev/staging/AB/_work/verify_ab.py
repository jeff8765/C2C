"""verify_ab.py - batch AB rules the general validator cannot know.  Run:  python verify_ab.py

Independent of gen_ab.py: the feature lists are copied from ROUND6_GUIDE (AN / AS tables) and SURVEY_R6 section c,
the Earth envelope is measured from the 21 LIVE Wonder of Nature buildings at run time.
"""
import collections
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
AB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AB))
MOD = os.path.dirname(HZ)
AB = os.environ.get('VERIFY_AB_DIR', AB)     # mutation tests point this at a modified copy
BLD = os.path.join(AB,'Modules', 'Horizons', 'Horizons_AB_CIV4BuildingInfos.xml')
TXT = os.path.join(AB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AB_CIV4GameText.xml')
ART = os.path.join(AB, 'art_AB.tsv')
REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))

AN = ('GRAND_CANYON MONUMENT_VALLEY BEAR_LODGE GIANT_SEQUOIAS GREAT_GEYSIR TORRES_DEL_PAINE SALAR_DE_UYUNI IGUAZU_FALLS '
      'PERITO_MORENO GALAPAGOS MATTERHORN MAELSTROM CAPPADOCIA TSINGY RICHAT DALLOL SOSSUSVLEI BAOBABS ZHANGJIAJIE '
      'ZHANGYE_DANXIA KAILASH HA_LONG_BAY CHOCOLATE_HILLS HEAVEN_LAKE BUNGLE_BUNGLE TWELVE_APOSTLES EREBUS '
      'GREAT_BLUE_HOLE').split()
# AS wonder -> (body group, terrain categories the body's terrain carries)
AS = {'TYCHO': 'Moon', 'SHACKLETON': 'Moon', 'CALORIS': 'Mercury', 'MAXWELL_MONTES': 'Venus', 'OLYMPUS_MONS': 'Mars',
      'VALLES_MARINERIS': 'Mars', 'GREAT_RED_SPOT': 'Jupiter', 'LOKI_PATERA': 'Io', 'CONAMARA_CHAOS': 'Europa',
      'VALHALLA': 'Callisto', 'SATURN_HEXAGON': 'Saturn', 'SHANGRI_LA': 'Titan', 'TIGER_STRIPES': 'Enceladus',
      'WUNDA': 'Umbriel', 'GREAT_DARK_SPOT': 'Neptune', 'TRITON_GEYSERS': 'Triton', 'HALLEY': 'Outer',
      'ARROKOTH': 'Outer'}
# P2K_CIV4TerrainInfos: categories of each body's terrain; expected building categories and colony core
BODY_CATS = {'Moon': ['MAPCATEGORY_LUNAR'], 'Mars': ['MAPCATEGORY_MARTIAN'], 'Venus': ['MAPCATEGORY_VENUSIAN'],
             'Titan': ['MAPCATEGORY_TITANIC'], 'Mercury': ['MAPCATEGORY_SOLAR_SYSTEM'],
             'Outer': ['MAPCATEGORY_SOLAR_SYSTEM']}
for b in ('Jupiter', 'Io', 'Europa', 'Callisto', 'Saturn', 'Enceladus', 'Umbriel', 'Neptune', 'Triton'):
    BODY_CATS[b] = ['MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM']
BODY_CORE = {'Moon': 'LUNAR_BASE', 'Mars': 'MARTIAN', 'Venus': 'VENUS', 'Titan': 'TITAN_BASE'}
COLONY_TECH = {'LUNAR_BASE': 'LUNAR_COLONIZATION', 'MARTIAN': 'PLANETARY_COLONIZATION',
               'VENUS': 'PLANETARY_COLONIZATION', 'TITAN_BASE': 'ABYSS_COLONIZATION', 'DEEP_SPACE': 'DEEP_SPACE_COLONIES'}
OLD22 = ('AUYANTEPUI GREAT_BARRIER EVEREST FUJI AURORA BAIKAL BARRINGER_CRATER BASALT_ORGAN DEVILS_TABLE SOPKA KRAKATOA '
         'NGORONGORO_CRATER NUKUORO PAMUKKALE PRAVCICKA_BRANA SHARK_BAY SINAI SUGARLOAF ULURU VICTORIA_FALLS '
         'KILIMANJARO DEAD_SEA').split()
REEF = {'FEATURE_GREAT_BARRIER_REEF_BEACON', 'FEATURE_GREAT_BARRIER_REEF_LIGHTHOUSE'}
GAS = {'GREAT_RED_SPOT', 'SATURN_HEXAGON', 'GREAT_DARK_SPOT'}
GENERIC = {  # Type -> (era of its tech, feature set, earth?)
    'BUILDING_HZ_PILGRIMS_REST': (('C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL'), 'earth'),
    'BUILDING_HZ_LANDSCAPE_PAINTERS_COLONY': (('C2C_ERA_RENAISSANCE',), 'earth'),
    'BUILDING_HZ_SCENIC_RAILWAY': (('C2C_ERA_INDUSTRIAL',), 'earth'),
    'BUILDING_HZ_VISITOR_CENTRE': (('C2C_ERA_ATOMIC',), 'earth'),
    'BUILDING_HZ_FIELD_RESEARCH_STATION': (('C2C_ERA_INFORMATION',), 'earth'),
    'BUILDING_HZ_ROVER_TRAIL': (('C2C_ERA_NANOTECH',), 'solid'),
    'BUILDING_HZ_PLANETARY_PARK': (('C2C_ERA_TRANSHUMAN',), 'space'),
}
SPACE_COST = {'C2C_ERA_NANOTECH': (4555, 5955), 'C2C_ERA_TRANSHUMAN': (5955, 8855), 'C2C_ERA_GALACTIC': (10855, 15255)}

problems = []
checks = [0]


def ok(cond, msg):
    checks[0] += 1
    if not cond:
        problems.append(msg)


def load(path):
    s = open(path, encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', s)
    s = re.sub(r'\s\w+:schemaLocation="[^"]*"', '', s)
    return ET.fromstring(s.encode('utf-8'))


def ints(node):
    return [int(c.text) for c in node] if node is not None else []


def tech_x(t):
    return REFS['techs'][t]['x']


# ------------------------------------------------------------------ live envelope from the 21 core buildings
live = [b for b in load(os.path.join(MOD, 'Assets', 'XML', 'Buildings', 'Regular_CIV4BuildingInfos.xml')).iter('BuildingInfo')
        if (b.findtext('Type') or '').startswith('BUILDING_WONDER_OF_NATURE_')]
ok(len(live) == 21, 'expected 21 live Wonder of Nature buildings, found %d' % len(live))
ENV = collections.defaultdict(lambda: [10 ** 9, -10 ** 9])
LIVE_TAGS = set()
GP_TYPES = set()


def widen(key, v):
    ENV[key][0] = min(ENV[key][0], v)
    ENV[key][1] = max(ENV[key][1], v)


def measure(b, record):
    """Return dict key -> value for envelope keys of one building; record=True widens ENV."""
    m = {}
    for tag in ('iHealth', 'iGlobalHealth', 'iHappiness', 'iTradeRoutes', 'iDefense', 'iGreatPeopleRateChange', 'iAsset'):
        m[tag] = int(b.findtext(tag) or 0)
    y = ints(b.find('YieldChanges')) + [0, 0, 0]
    c = ints(b.find('CommerceChanges')) + [0, 0, 0, 0]
    for i, n in enumerate('FPC'):
        m['yield_' + n] = y[i]
    m['yield_total'] = sum(y[:3])
    for i, n in enumerate(('gold', 'research', 'culture')):
        m['comm_' + n] = c[i]
    tys = b.findall('TechYieldChanges/TechYieldChange')
    tcs = b.findall('TechCommerceChanges/TechCommerceChange')
    m['n_techyield'] = len(tys)
    m['n_techcomm'] = len(tcs)
    vals = [v for t in tys for v in ints(t.find('TechYield')) if v] + [v for t in tcs for v in ints(t.find('CommercePercents')) if v]
    if vals:
        m['ladder_min'] = min(vals)
        m['ladder_max'] = max(vals)
    for t in b.findall('TechHappinessChanges/TechHappinessChange'):
        m['techhappy'] = max(m.get('techhappy', 0), int(t.findtext('iHappiness')))
    for t in b.findall('TechSpecialistChanges/TechSpecialistChange/SpecialistCounts/SpecialistCount'):
        m['techspec'] = max(m.get('techspec', 0), int(t.findtext('iSpecialistCount')))
    m['n_techhealth'] = len(b.findall('TechHealthChanges/TechHealthChange'))
    if record:
        for k, v in m.items():
            widen(k, v)
    return m


for b in live:
    measure(b, True)
    LIVE_TAGS.update(c.tag for c in b)
    GP_TYPES.add(b.findtext('GreatPeopleUnitType'))
# ladder minimum: smallest non-zero absolute value used live (negative steps exist: -600 .. -200 / -300)
ALLOWED_EXTRA = {'Strategy', 'iHurryCostModifier', 'Flavors'}   # pack house rules (AUTHOR_GUIDE)

# ------------------------------------------------------------------ staged files
root = load(BLD)
blds = dict((b.findtext('Type'), b) for b in root.iter('BuildingInfo'))
ok(len(blds) == 53 == len(list(root.iter('BuildingInfo'))), 'expected 53 unique buildings, found %d' % len(blds))
want = set('BUILDING_HZ_WONDER_OF_NATURE_' + n for n in AN + list(AS)) | set(GENERIC)
ok(set(blds) == want, 'Type set differs: missing %s extra %s' % (sorted(want - set(blds)), sorted(set(blds) - want)))

text = {}
for t in load(TXT).iter('TEXT'):
    text[t.findtext('Tag')] = t.findtext('English')


def feats(b):
    return [f.findtext('FeatureType') for f in b.findall('PrereqOrFeature/PrereqFeature')]


def cats(b):
    return [c.text for c in b.findall('MapCategoryTypes/MapCategoryType')]


for t, b in blds.items():
    pt = (b.findtext('PrereqTech') or '')
    ok(pt in REFS['techs'] and REFS['techs'][pt]['enabled'], '%s: PrereqTech %s missing or disabled' % (t, pt))
    for key, suf in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        ok(b.findtext(key) == 'TXT_KEY_' + t + suf, '%s: <%s> key' % (t, key))
        ok(('TXT_KEY_' + t + suf) in text, '%s: text %s missing' % (t, 'TXT_KEY_' + t + suf))
    ok(b.findtext('ArtDefineTag') == 'ART_DEF_' + t, '%s: ArtDefineTag' % t)
    ok(b.find('EnabledCivilizationTypes') is None, '%s: EnabledCivilizationTypes must not be copied' % t)
    ok(all(f.findtext('bPrereqFeature') == '1' for f in b.findall('PrereqOrFeature/PrereqFeature')), '%s: bPrereqFeature' % t)

# ---- 28 Earth Wonder of Nature buildings: exactly their own feature, inside the live envelope
for n in AN:
    t = 'BUILDING_HZ_WONDER_OF_NATURE_' + n
    b = blds.get(t)
    if b is None:
        continue
    ok(feats(b) == ['FEATURE_PLATY_HZ_NW_' + n], '%s: PrereqOrFeature must be exactly its own feature, is %s' % (t, feats(b)))
    ok(cats(b) == ['MAPCATEGORY_EARTH'], '%s: map category' % t)
    for tag, v in (('PrereqTech', 'TECH_LANGUAGE'), ('iCost', '10'), ('iConquestProb', '70'), ('Advisor', 'ADVISOR_CULTURE'),
                   ('iCostSizeModifier', '1'), ('iCostCountModifier', '1'), ('iCostMaterialsModifier', '1'),
                   ('iCostComplexityModifier', '1'), ('iHurryCostModifier', '100')):
        ok(b.findtext(tag) == v, '%s: <%s> %s, live pattern %s' % (t, tag, b.findtext(tag), v))
    extra = set(c.tag for c in b) - LIVE_TAGS - ALLOWED_EXTRA
    ok(not extra, '%s: tags no live Wonder of Nature uses: %s' % (t, sorted(extra)))
    ok(b.findtext('GreatPeopleUnitType') in GP_TYPES, '%s: great person type %s outside live set %s' % (t, b.findtext('GreatPeopleUnitType'), GP_TYPES))
    m = measure(b, False)
    for k, v in m.items():
        ok(k in ENV, '%s: %s has no live counterpart' % (t, k))
        if k in ENV:
            lo, hi = ENV[k]
            ok(lo <= v <= hi, '%s: %s = %d outside live envelope %d..%d' % (t, k, v, lo, hi))
    tour = b.find('PropertyManipulators/PropertySource')
    ok(tour is not None and tour.findtext('PropertyType') == 'PROPERTY_TOURISM' and tour.findtext('iAmountPerTurn') == '3'
       and tour.findtext('Active/Has/ID') == 'TECH_EXPLORATION', '%s: live tourism block' % t)
    for tt in [x.findtext('PrereqTech') for x in b.findall('TechYieldChanges/TechYieldChange')] + \
              [x.findtext('TechType') for x in b.findall('TechCommerceChanges/TechCommerceChange')] + \
              [x.findtext('PrereqTech') for x in b.iter() if x.tag in ('TechHappinessChange', 'TechHealthChange', 'TechSpecialistChange')]:
        ok(tt in REFS['techs'] and REFS['techs'][tt]['enabled'], '%s: ladder tech %s' % (t, tt))

# variety: not all the same mix
mixes = collections.Counter()
for n in AN:
    b = blds['BUILDING_HZ_WONDER_OF_NATURE_' + n]
    mixes[(b.findtext('GreatPeopleUnitType'), tuple(ints(b.find('YieldChanges'))), tuple(ints(b.find('CommerceChanges'))))] += 1
ok(max(mixes.values()) <= 2, 'Earth Wonders of Nature repeat one mix too often: %s' % mixes.most_common(2))

# ---- 18 space Wonder of Nature buildings
for n, body in AS.items():
    t = 'BUILDING_HZ_WONDER_OF_NATURE_' + n
    b = blds.get(t)
    if b is None:
        continue
    ok(feats(b) == ['FEATURE_PLATY_HZ_NW_' + n], '%s: PrereqOrFeature must be exactly its own feature, is %s' % (t, feats(b)))
    ok(cats(b) == BODY_CATS[body], '%s: categories %s, body %s needs %s' % (t, cats(b), body, BODY_CATS[body]))
    core = BODY_CORE.get(body, 'DEEP_SPACE')
    ok([x.text for x in b.findall('PrereqInCityBuildings/BuildingType')] == ['BUILDING_SPACE_COLONY_' + core], '%s: colony core' % t)
    pt = b.findtext('PrereqTech')
    ok(tech_x(pt) >= tech_x('TECH_' + COLONY_TECH[core]), '%s: %s comes before the body colony tech' % (t, pt))
    era = REFS['techs'][pt]['era']
    cost = int(b.findtext('iCost'))
    lo, hi = SPACE_COST.get(era, (0, -1))
    ok(cost % 100 == 55 and lo <= cost <= hi, '%s: iCost %d not in house style for %s (%d..%d, ends 55)' % (t, cost, era, lo, hi))
    ok(b.findtext('iHurryCostModifier') == '10000' and b.findtext('iConquestProb') == '66', '%s: hurry 10000 / conquest 66' % t)
    ok(b.findtext('iMaxGlobalInstances') is None and b.findtext('iMaxPlayerInstances') is None, '%s: must be ordinary' % t)
    c = ints(b.find('CommerceChanges')) + [0, 0, 0, 0]
    ok(c[1] + c[2] >= 2 * (c[0] + 3), '%s: effects must lean to research and culture' % t)
    ok(c[1] <= 40 and c[2] <= 30 and int(b.findtext('iHappiness') or 0) <= 4, '%s: above the ordinary space-building envelope' % t)
    ok(int((b.find('CommerceModifiers') is not None and ints(b.find('CommerceModifiers'))[1]) or 0) <= 15, '%s: modifier' % t)

# ---- generic line
earth50 = set('FEATURE_PLATY_' + f for f in OLD22) | set('FEATURE_PLATY_HZ_NW_' + n for n in AN)
space18 = set('FEATURE_PLATY_HZ_NW_' + n for n in AS)
solid = set('FEATURE_PLATY_HZ_NW_' + n for n in AS if n not in GAS)
for t, (eras, kind) in GENERIC.items():
    b = blds.get(t)
    if b is None:
        continue
    f = feats(b)
    ok(len(f) == len(set(f)), '%s: duplicate features' % t)
    f = set(f)
    pt = b.findtext('PrereqTech')
    ok(REFS['techs'][pt]['era'] in eras, '%s: tech %s era %s, want %s' % (t, pt, REFS['techs'][pt]['era'], eras))
    cost = int(b.findtext('iCost'))
    if kind == 'earth':
        ok(f - REEF == earth50 and len(earth50) == 50, '%s: Earth list incomplete: missing %s extra %s' % (t, sorted(earth50 - f), sorted(f - REEF - earth50)))
        ok(cats(b) == ['MAPCATEGORY_EARTH'], '%s: categories' % t)
        base = REFS['cost_base'][str(tech_x(pt))]
        ok(cost == base, '%s: iCost %d, cost table %d' % (t, cost, base))
        c = ints(b.find('CommerceChanges')) + [0, 0, 0]
        ok(max(c) <= 5 and int(b.findtext('iHappiness') or 0) <= 2, '%s: above same-era ordinary envelope' % t)
    else:
        want_f = space18 if kind == 'space' else solid
        ok(f == want_f, '%s: space list: missing %s extra %s' % (t, sorted(want_f - f), sorted(f - want_f)))
        need = set(c for n in AS for c in BODY_CATS[AS[n]] if ('FEATURE_PLATY_HZ_NW_' + n) in f)
        ok(need <= set(cats(b)) and 'MAPCATEGORY_EARTH' not in cats(b), '%s: categories %s miss %s' % (t, cats(b), sorted(need - set(cats(b)))))
        lo, hi = SPACE_COST[REFS['techs'][pt]['era']]
        ok(cost % 100 == 55 and lo <= cost <= hi, '%s: iCost %d outside house style' % (t, cost))
        ok(b.findtext('iHurryCostModifier') == '10000', '%s: hurry' % t)
    # Review A, AB-2: a civilization that receives its first wonder late (Great Survey) must still be able to build
    # every landmark - so no ObsoleteTech, no ReplacementBuildings, and no prerequisite building or bonus.
    for tag in ('ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding', 'PrereqInCityBuildings',
                'PrereqOrBuildings', 'Bonus', 'PrereqBonuses'):
        ok(b.find(tag) is None, '%s: <%s> would lock out a late-game civilization' % (t, tag))

# all 46 Wonder of Nature buildings: never obsolete either
for t, b in blds.items():
    if t not in GENERIC:
        ok(b.find('ObsoleteTech') is None and b.find('ReplacementBuildings') is None, '%s: must never obsolete' % t)
# fresh-water landmarks say so in plain words (Review A item 3)
for t, b in blds.items():
    if b.findtext('bProvidesFreshWater') == '1':
        ok('gives the city fresh water' in text.get('TXT_KEY_' + t + '_STRATEGY', '').lower(), '%s: strategy must say it gives fresh water' % t)

# ---- texts
names = {}
for line in open(os.path.join(HZ, 'content', 'r6', 'names_existing_r6.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = line.split('\t')
    if len(p) > 2:
        names.setdefault(re.sub(r'[^a-z0-9]+', ' ', p[2].lower()).strip(), p[1])
for k, v in text.items():
    ok(all(ord(ch) < 128 for ch in v), '%s: not ASCII' % k)
    ok(not any(ch in v for ch in '%<>&'), '%s: forbidden character' % k)
    ok(v == v.strip() and '  ' not in v, '%s: stray spaces' % k)
for t in blds:
    nm, pe, st = text.get('TXT_KEY_' + t, ''), text.get('TXT_KEY_' + t + '_PEDIA', ''), text.get('TXT_KEY_' + t + '_STRATEGY', '')
    wc = len(pe.split())
    if t in GENERIC:
        ok(70 <= wc <= 110, '%s: pedia %d words (generic 70-110)' % (t, wc))
    else:
        ok(re.match(r'^Wonder of Nature \([A-Z][A-Za-z.\' -]+\)$', nm) is not None, '%s: name %r' % (t, nm))
        ok(40 <= wc <= 70, '%s: pedia %d words (40-70)' % (t, wc))
    ok(not re.search(r'\d', st) and st.count('.') <= 2 and 8 <= len(st.split()) <= 40, '%s: strategy shape' % t)
    key = re.sub(r'[^a-z0-9]+', ' ', nm.lower()).strip()
    ok(key not in names, '%s: name "%s" collides with %s' % (t, nm, names.get(key)))
ok(len(text) == 3 * 53, 'text keys %d, want 159' % len(text))
ok(len(set(text[k] for k in text if k.endswith('_PEDIA'))) == 53, 'two pedias are identical')

# ---- art
rows = [r.split('\t') for r in open(ART, encoding='utf-8').read().splitlines()]
ok(rows[0] == ['id', 'kind', 'subject', 'brief'], 'art header')
alias = dict((r[0], r[2]) for r in rows[1:] if r[2].startswith('= '))
for n in AN + list(AS):
    ok(alias.get('hz_wonder_of_nature_' + n.lower()) == '= hz_nw_' + n.lower(), 'art alias for %s' % n)
real = [r for r in rows[1:] if not r[2].startswith('= ')]
ok(sorted(r[0] for r in real) == sorted('hz_' + t[len('BUILDING_HZ_'):].lower() for t in GENERIC)
   and all(r[1] == 'icon' and len(r[2].split()) <= 6 and len(r[3]) > 80 for r in real), 'art rows for the generic line')
ok(len(rows) == 1 + 46 + 7, 'art row count %d' % (len(rows) - 1))

for p in problems:
    print('PROBLEM', p)
print('envelope (live 21):', dict((k, tuple(v)) for k, v in sorted(ENV.items())))
print('verify_ab: %d checks, %d problems' % (checks[0], len(problems)))
sys.exit(1 if problems else 0)
