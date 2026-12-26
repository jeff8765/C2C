from lib import *
import collections
SPACE = ['MAPCATEGORY_CISLUNAR','MAPCATEGORY_LUNAR','MAPCATEGORY_MARTIAN','MAPCATEGORY_VENUSIAN','MAPCATEGORY_JOVIAN','MAPCATEGORY_TITANIC','MAPCATEGORY_SOLAR_SYSTEM']
# 1. bonuses produced per category by live buildings
prod = collections.defaultdict(lambda: collections.defaultdict(list))
for t, b in B.items():
    if not is_live(b): continue
    cs = cats(b) or ['(none)']
    for bon, n in free_bonuses(b):
        for c in cs:
            prod[c][bon].append(t)
for c in SPACE:
    print('\n## produced in', c, ':', len(prod[c]))
    for bon in sorted(prod[c]):
        print('   %-40s %s' % (bon, ', '.join(prod[c][bon][:4]) + (' ...(%d)' % len(prod[c][bon]) if len(prod[c][bon]) > 4 else '')))
# 2. bonuses required per category
need = collections.defaultdict(lambda: collections.defaultdict(list))
for t, b in B.items():
    if not is_live(b): continue
    cs = cats(b)
    if not cs or cs == ['MAPCATEGORY_EARTH']: continue
    for kind, bon in req_bonuses(b):
        for c in cs:
            need[c][bon].append((kind, t))
for c in SPACE:
    print('\n## required in', c, ':', len(need[c]))
    for bon in sorted(need[c]):
        local = bon in prod[c]
        earth = bon in prod['MAPCATEGORY_EARTH'] or bon in prod['(none)']
        ismap = 'TechReveal' in BO.get(bon, {}) and any(k in BO.get(bon, {}) for k in ('iPlacementOrder','TerrainBooleans'))
        print('   %-36s local-producer=%-5s earth-producer=%-5s mapbonus=%-5s users=%d e.g. %s' % (bon, local, earth, ismap, len(need[c][bon]), need[c][bon][0][1]))
