import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves, cats, is_live, dump
def count(tag, leaf=None, live_only=True, space_only=False):
    c = collections.Counter()
    for t, b in B.items():
        if live_only and not is_live(b): continue
        if space_only and cats(b) == ['MAPCATEGORY_EARTH']: continue
        for v in vals(b, tag, leaf):
            c[v] += 1
    return c
print('GreatPeopleUnitType:', count('GreatPeopleUnitType').most_common(20))
print('SpecialistCounts types:', count('SpecialistCounts', 'SpecialistType').most_common(30))
print('FreeSpecialistCounts types:', count('FreeSpecialistCounts', 'SpecialistType').most_common(30))
print('PropertyType:', count('PropertyManipulators', 'PropertyType').most_common(30))
print('PropertySourceType:', count('PropertyManipulators', 'PropertySourceType').most_common(30))
print('ConstructSound:', count('ConstructSound').most_common(80))
print('Flavors:', count('Flavors', 'FlavorType').most_common(30))
for tag in ('iWorkerSpeedModifier', 'iHealRateChange', 'iFoodKept', 'iLineOfSight', 'iNukeModifier', 'iAirModifier', 'iEspionageDefense', 'iTradeRouteModifier', 'iForeignTradeRouteModifier', 'iGreatPeopleRateModifier', 'iGlobalHealth', 'iGlobalHappiness', 'iGlobalTradeRoutes', 'iPopulationgrowthratepercentage', 'iWarWearinessModifier', 'iAllCityDefense', 'iLocalDynamicDefense', 'iMinDefense', 'iCoastalTradeRoutes', 'iGlobalGreatPeopleRateModifier', 'iAnarchyModifier', 'iGoldenAgeModifier', 'iUnitUpgradePriceModifier'):
    c = count(tag)
    print(tag, sorted(c.items(), key=lambda kv: -kv[1])[:16])
# examples
for tag in ('iWorkerSpeedModifier', 'iHealRateChange', 'iNukeModifier'):
    ex = [t for t, b in B.items() if is_live(b) and isinstance(b.get(tag), str)]
    print(tag, 'examples:', ', '.join('%s(%s)' % (t.replace('BUILDING_', ''), B[t][tag]) for t in ex[:14]))
