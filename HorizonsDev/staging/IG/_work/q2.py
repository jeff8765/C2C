import sys, json
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, dump, tech
for t in ('BUILDING_SPACE_COLONY_DEEP_SPACE', 'BUILDING_NEPTUNE_ATMOSPHERIC_PROBE', 'BUILDING_URANUS_ATMOSPHERIC_PROBE', 'BUILDING_DEEP_SPACE_ORBITAL_BASE', 'BUILDING_EFFECT_SOLAR_ECONOMY', 'BUILDING_HELIUM_3_IMPORTER'):
    if t in B:
        b = B[t]
        pt = tech(b); ti = T.get(pt, {})
        print('#####', t, '|', NAMES.get(t), '|', pt, ti.get('era'), ti.get('x'), 'DISABLED' if ti.get('disabled') else '')
        dump(t)
    else:
        print('MISSING', t)
rows = json.load(open('mapfix/terrain_rows.json', encoding='utf-8'))
print(type(rows), len(rows))
if isinstance(rows, dict):
    for k in list(rows)[:3]:
        print(k, rows[k])
    for k, v in rows.items():
        if any(s in k for s in ('URANUS', 'UMBRIEL', 'NEPTUNE', 'TRITON', 'JUPITER', 'GANYMEDE', 'TITAN')):
            print(k, v)
else:
    for r in rows[:2]:
        print(r)
    for r in rows:
        s = json.dumps(r)
        if any(x in s for x in ('TERRAIN_URANUS', 'TERRAIN_UMBRIEL', 'TERRAIN_NEPTUNE', 'TERRAIN_TRITON', 'TERRAIN_JUPITER', 'TERRAIN_GANYMEDE')):
            print(s[:900])
