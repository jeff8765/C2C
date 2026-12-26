import sys
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, dump, tech
ICE = ('TERRAIN_URANUS', 'TERRAIN_UMBRIEL', 'TERRAIN_NEPTUNE', 'TERRAIN_TRITON')
hits = []
for t, b in sorted(B.items()):
    terr = vals(b, 'PrereqOrTerrain', 'TerrainType') + vals(b, 'PrereqAndTerrain', 'TerrainType')
    if any(x in ICE for x in terr):
        hits.append(t)
print(len(hits), 'buildings gated on ice-giant terrains')
for t in hits:
    b = B[t]
    pt = tech(b)
    ti = T.get(pt, {})
    print('#####', t, '|', NAMES.get(t), '|', pt, ti.get('era'), ti.get('x'), 'DISABLED' if ti.get('disabled') else '')
    dump(t)
