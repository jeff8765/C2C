from lib import *
import sys
# list live buildings by tech
for tname in sys.argv[1:]:
    print('##', tname, T[tname]['x'] if tname in T else '?')
    for t, b in sorted(B.items()):
        if tname in techs(b) and is_live(b):
            terr = vals(b, 'PrereqOrTerrain', 'TerrainType')
            print('   %-48s %-40s %-30s c=%-6s terr=%s incity=%s' % (t, NAMES.get(t), ','.join(c.replace('MAPCATEGORY_', '') for c in cats(b)), b.get('iCost'), ','.join(x.replace('TERRAIN_', '') for x in terr), ','.join(x.replace('BUILDING_', '') for x in vals(b, 'PrereqInCityBuildings'))))
