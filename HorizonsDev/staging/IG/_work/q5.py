import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, BO, NAMES, vals, tech, leaves, is_live, free_bonuses, req_bonuses, cats
want = ['BONUS_HEAVY_WATER', 'BONUS_HYDROGEN', 'BONUS_METHANE_ICE', 'BONUS_CARBON_DIOXIDE_ICE', 'BONUS_ORGANIC_VOLATILES', 'BONUS_FERTILIZERS', 'BONUS_FERTILIZER', 'BONUS_SYNTHETIC_DIAMOND', 'BONUS_HELIUM_3', 'BONUS_ROCKET_FUEL', 'BONUS_ULTRAFUEL', 'BONUS_METALLIC_HYDROGEN', 'BONUS_AEROGEL', 'BONUS_NANOTUBES', 'BONUS_GRAPHENE', 'BONUS_FULLERENE', 'BONUS_CARBYNE', 'BONUS_DIAMOND_NANOTHREADS', 'BONUS_PHARMACEUTICALS', 'BONUS_SMART_MEDICINE', 'BONUS_CHEMICALS', 'BONUS_ALGAE', 'BONUS_SOYLENT_GREEN', 'BONUS_BIOPOLYMERS']
prod = collections.defaultdict(list); cons = collections.defaultdict(list)
for t, b in B.items():
    if not is_live(b): continue
    for bn, n in free_bonuses(b):
        prod[bn].append(t)
    for kind, bn in req_bonuses(b):
        cons[bn].append(t)
for k in want:
    bo = BO.get(k)
    if not bo:
        print(k, 'MISSING'); continue
    tr = bo.get('TechReveal'); ti = T.get(tr, {})
    print('%-28s %-22s reveal=%s x=%s %s | producers=%d consumers(req)=%d' % (k, bo.get('_name'), tr, ti.get('x'), 'DISABLED' if ti.get('disabled') else '', len(prod[k]), len(cons[k])))
    sp = [t for t in prod[k] if cats(B[t]) != ['MAPCATEGORY_EARTH']]
    print('     space producers:', ', '.join(sp[:8]))
    sc = [t for t in cons[k] if cats(B[t]) != ['MAPCATEGORY_EARTH']]
    print('     space consumers:', len(sc), ', '.join(sc[:8]))
