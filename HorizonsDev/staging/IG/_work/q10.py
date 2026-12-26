import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, NAMES, vals, tech, leaves, cats, is_live, dump
byname = dict((v, k) for k, v in NAMES.items() if v)
for nm in ('Superconducting Grid', 'Superconducting Storm Shelter', 'Shepherded Asteroid Warrens', 'Globe Theatre', 'Bulk Diamond Plant'):
    t = byname.get(nm)
    if t:
        pt = tech(B[t]); ti = T.get(pt, {})
        print('#####', t, pt, ti.get('x'), 'live' if is_live(B[t]) else 'DEAD')
        dump(t)
for t in ('BUILDING_DEEP_SPACE_BISHOP_RING', 'BUILDING_VENUS_CARBONWORKS', 'BUILDING_DEEP_SPACE_JOVIAN_TROJAN_MINE'):
    pt = tech(B[t]); ti = T.get(pt, {})
    print('#####', t, pt, ti.get('x'), 'live' if is_live(B[t]) else 'DEAD')
    dump(t)
