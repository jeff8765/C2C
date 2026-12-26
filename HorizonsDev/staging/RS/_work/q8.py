from lib import *
import sys
cat = sys.argv[1]
xmax = int(sys.argv[2]) if len(sys.argv) > 2 else 999
only_file = sys.argv[3] if len(sys.argv) > 3 else None
rows = []
for t, b in B.items():
    if not is_live(b): continue
    if cat not in cats(b): continue
    if only_file and only_file not in b['_file']: continue
    x = x_of(b) or 0
    if x > xmax: continue
    terr = vals(b, 'PrereqOrTerrain', 'TerrainType')
    w = 'WW' if b.get('iMaxGlobalInstances') else ('NW' if b.get('iMaxPlayerInstances') else ('auto' if b.get('bAutoBuild') == '1' else ''))
    rows.append((x, t, NAMES.get(t) or '', w, tech(b) or '', b.get('iCost') or '', ','.join(x_.replace('TERRAIN_', '') for x_ in terr), ','.join(x_.replace('BUILDING_', '') for x_ in vals(b, 'PrereqInCityBuildings')), '|'.join(x_.replace('BUILDING_', '') for x_ in vals(b, 'PrereqOrBuildings')), len(cats(b))))
rows.sort()
for r in rows:
    print('x%-3d %-46s %-36s %-4s %-32s c=%-6s terr=[%s] in=[%s] or=[%s] ncat=%d' % r)
print(len(rows))
