import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves, cats
ABB = {'MAPCATEGORY_CISLUNAR': 'Ci', 'MAPCATEGORY_LUNAR': 'Lu', 'MAPCATEGORY_MARTIAN': 'Ma', 'MAPCATEGORY_VENUSIAN': 'Ve', 'MAPCATEGORY_JOVIAN': 'Jo', 'MAPCATEGORY_TITANIC': 'Ti', 'MAPCATEGORY_SOLAR_SYSTEM': 'So', 'MAPCATEGORY_EARTH': 'Ea'}
SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag ConstructSound fVisibilityPriority PrereqTech iCost iHurryCostModifier iConquestProb MapCategoryTypes Flavors iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier iAsset'.split())
def eff(b):
    out = []
    for k, v in b.items():
        if k.startswith('_') or k in SKIP: continue
        if isinstance(v, str):
            out.append('%s=%s' % (k, v))
        else:
            lv = leaves(v, k)
            if k in ('YieldChanges', 'YieldModifiers', 'CommerceChanges', 'CommerceModifiers'):
                out.append('%s=%s' % ({'YieldChanges': 'Y', 'YieldModifiers': 'Y%', 'CommerceChanges': 'C', 'CommerceModifiers': 'C%'}[k], '/'.join(x for _, x in lv)))
            elif k == 'PrereqOrTerrain':
                out.append('TERR[' + ','.join(x.replace('TERRAIN_', '') for n, x in lv if n == 'TerrainType') + ']')
            elif k == 'PrereqInCityBuildings':
                out.append('REQ[' + ','.join(x.replace('BUILDING_', '') for n, x in lv) + ']')
            else:
                out.append('%s{%s}' % (k, ' '.join(x for _, x in lv)))
    return '; '.join(out)
rows = []
for t, b in B.items():
    if not re.match(r'BUILDING_FB(4|5|6|7|8|9|10|11|12)_', t): continue
    c = cats(b)
    if c == ['MAPCATEGORY_EARTH']: continue
    pt = tech(b); x = T[pt]['x']
    cl = 'WW' if b.get('iMaxGlobalInstances') == '1' else ('NW' if b.get('iMaxPlayerInstances') == '1' else '  ')
    rows.append((x, t, cl, b.get('iCost'), ''.join(ABB[z] for z in c), pt, eff(b)))
rows.sort()
only = sys.argv[1] if len(sys.argv) > 1 else None
for x, t, cl, cost, c, pt, e in rows:
    if only == 'deep' and not ('So' in c or 'Jo' in c or 'Ti' in c): continue
    print('%3d %s %-5s %-14s %-44s %-30s %s' % (x, cl, cost, c, t.replace('BUILDING_', ''), pt.replace('TECH_', ''), e))
