# -*- coding: ascii -*-
"""Independent review checks for the IG batch (beyond hz_validate): gates, prerequisite chains, envelope."""
import sys, re, json, collections
from lxml import etree
S = r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad'
sys.path.insert(0, S + r'\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves, cats, is_live

root = etree.parse(S + r'\staging\IG\Modules\Horizons\Horizons_IG_CIV4BuildingInfos.xml', etree.XMLParser(remove_comments=True)).getroot()
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'


def ln(e):
    return e.tag.rsplit('}', 1)[-1]


mine = collections.OrderedDict()
for bi in root.iter(NS + 'BuildingInfo'):
    d = collections.OrderedDict()
    for c in bi:
        if len(c):
            d[ln(c)] = [(ln(x), (x.text or '').strip()) for x in c.iter() if x is not c and not len(x)]
        else:
            d[ln(c)] = (c.text or '').strip()
    mine[d['Type']] = d
print(len(mine), 'entries parsed')
ICE = set(['TERRAIN_URANUS', 'TERRAIN_UMBRIEL', 'TERRAIN_NEPTUNE', 'TERRAIN_TRITON'])
MYCATS = set(['MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM'])
problems = []
GATES = ('Bonus', 'PrereqBonuses', 'PrereqVicinityBonuses', 'VicinityBonus', 'RawVicinityBonus', 'PrereqRawVicinityBonuses',
         'ConstructCondition', 'PrereqOrFeature', 'PrereqOrImprovement', 'PrereqAmountBuildings', 'PrereqOrBuildings',
         'PrereqNotInCityBuildings', 'bPrereqPower', 'iPrereqPopulation', 'PrereqAndCivics', 'PrereqOrCivics', 'PrereqReligion',
         'ObsoleteTech', 'ReplacementBuildings', 'PrereqCultureLevel', 'bWater', 'bRiver', 'bFreshWater', 'iMinLatitude',
         'iMaxLatitude', 'SpecialBuildingType', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'PrereqGameOption', 'iMinAreaSize')


def P(t, msg):
    problems.append((t, msg))
    print('  !!', t, msg)


def chain(b, terr, myx, depth=0, seen=None):
    """Check that building b can exist in a city that has terrain `terr` in its radius, by tech column myx."""
    if seen is None:
        seen = set()
    if b in seen:
        return
    seen.add(b)
    if b in mine:
        e = mine[b]
        t2 = [v for n, v in e['PrereqOrTerrain'] if n == 'TerrainType']
        if terr not in t2:
            P(b, 'own prerequisite has a different terrain gate %s (wanted %s)' % (t2, terr))
        if T[e['PrereqTech']]['x'] > myx:
            P(b, 'own prerequisite unlocks later (x%d after x%d)' % (T[e['PrereqTech']]['x'], myx))
        print('   %s%s: (this batch) tech %s x%d' % ('  ' * depth, b, e['PrereqTech'], T[e['PrereqTech']]['x']))
        for n, v in e['PrereqInCityBuildings']:
            chain(v, terr, myx, depth + 1, seen)
        return
    e = B.get(b)
    if e is None:
        P(b, 'prerequisite does not exist')
        return
    if not is_live(e):
        P(b, 'prerequisite is dead (disabled tech)')
    c = set(cats(e))
    if c and not (c & MYCATS):
        P(b, 'prerequisite map categories %s do not overlap' % sorted(c))
    terrs = vals(e, 'PrereqOrTerrain', 'TerrainType')
    if terrs and terr not in terrs:
        P(b, 'prerequisite terrain list %s lacks %s' % (terrs, terr))
    if vals(e, 'PrereqAndTerrain', 'TerrainType'):
        P(b, 'prerequisite has PrereqAndTerrain')
    xs = [T[t]['x'] for t in lib.techs(e) if t in T]
    if xs and max(xs) > myx:
        P(b, 'prerequisite unlocks later (x%d after x%d)' % (max(xs), myx))
    extra = [k for k in e if k in GATES]
    print('   %s%s: tech %s x%s, cats %s, terr %s, auto=%s, cost %s%s' % (
        '  ' * depth, b, tech(e), max(xs) if xs else None, sorted(x.replace('MAPCATEGORY_', '') for x in c),
        [x.replace('TERRAIN_', '') for x in terrs], e.get('bAutoBuild'), e.get('iCost'),
        ('  EXTRA GATES: %s' % extra) if extra else ''))
    for v in vals(e, 'PrereqInCityBuildings'):
        chain(v, terr, myx, depth + 1, seen)


print('==== gates and prerequisite chains')
for t, e in mine.items():
    terr = [v for n, v in e['PrereqOrTerrain'] if n == 'TerrainType']
    assert len(terr) == 1 and terr[0] in ICE, (t, terr)
    assert set(v for n, v in e['MapCategoryTypes']) == MYCATS
    x = T[e['PrereqTech']]['x']
    assert not T[e['PrereqTech']]['disabled']
    reqs = [v for n, v in e['PrereqInCityBuildings']]
    assert reqs[0] == 'BUILDING_SPACE_COLONY_DEEP_SPACE'
    print('%s  [%s x%d] also requires %s' % (t, terr[0], x, reqs[1:]))
    for r in reqs:
        chain(r, terr[0], x)

print('==== envelope against FB4-6 and FB8-12 space buildings of the same class')


def cls(b):
    if b.get('iMaxGlobalInstances') == '1':
        return 'WW'
    if b.get('iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


env = collections.defaultdict(lambda: collections.defaultdict(list))
for t, b in B.items():
    if not re.match(r'BUILDING_FB(4|5|6|8|9|10|11|12)_', t):      # FB7 (the +100..300 production chain) deliberately excluded
        continue
    if cats(b) == ['MAPCATEGORY_EARTH']:
        continue
    c = cls(b)
    for k, v in b.items():
        if k.startswith('_'):
            continue
        if isinstance(v, str):
            if re.match(r'^-?\d+$', v):
                env[c][k].append(int(v))
        elif k in ('YieldChanges', 'YieldModifiers', 'CommerceChanges', 'CommerceModifiers'):
            for i, (n, x) in enumerate(leaves(v, k)):
                env[c]['%s[%d]' % (k, i)].append(int(x))
        elif k == 'SpecialistCounts':
            lv = leaves(v, k)
            for i in range(0, len(lv), 2):
                env[c]['slots'].append(int(lv[i + 1][1]))
        elif k == 'PropertyManipulators':
            lv = [x for n, x in leaves(v, k)]
            for i in range(0, len(lv), 3):
                env[c][lv[i + 1]].append(int(lv[i + 2]))
SKIP = ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'bNeverCapture', 'fVisibilityPriority', 'iHurryCostModifier')
for t, e in mine.items():
    c = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
    items = []
    for k, v in e.items():
        if isinstance(v, str):
            if re.match(r'^-?\d+$', v):
                items.append((k, int(v)))
        elif k in ('YieldChanges', 'YieldModifiers', 'CommerceChanges', 'CommerceModifiers'):
            for i, (n, x) in enumerate(v):
                items.append(('%s[%d]' % (k, i), int(x)))
        elif k == 'SpecialistCounts':
            for i in range(0, len(v), 2):
                items.append(('slots', int(v[i + 1][1])))
        elif k == 'PropertyManipulators':
            for i in range(0, len(v), 3):
                items.append((v[i + 1][1], int(v[i + 2][1])))
    for k, val in items:
        if k in SKIP:
            continue
        ref = env[c].get(k)
        short = t.replace('BUILDING_HZ_', '')
        if not ref:
            ref2 = env['REG'].get(k) or env['NW'].get(k) or env['WW'].get(k)
            print('   %-32s %-22s = %-6s (no %s precedent in the FB space set; other classes: %s)' % (short, k, val, c, (min(ref2), max(ref2)) if ref2 else 'NONE'))
            continue
        lo, hi = min(ref), max(ref)
        if val > hi or val < lo:
            print('   %-32s %-22s = %-6s OUTSIDE the %s range [%s, %s]' % (short, k, val, c, lo, hi))
print('==== production modifiers')
for t, e in mine.items():
    ym = e.get('YieldModifiers')
    if ym:
        print('  ', t, 'YieldModifiers', [x for n, x in ym])
    for k in e:
        if 'Production' in k:
            print('  ', t, k, e[k])
print('problems:', len(problems))
