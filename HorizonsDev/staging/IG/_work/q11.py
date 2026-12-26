import sys, collections, re
sys.path.insert(0, r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\staging\RS\_work')
import lib
from lib import B, T, BO, NAMES, vals, tech, leaves, cats, is_live, free_bonuses, req_bonuses
for k in ('BONUS_HEAVY_WATER', 'BONUS_NANOTUBES', 'BONUS_SYNTHETIC_DIAMOND', 'BONUS_METHANE_ICE', 'BONUS_CARBON_DIOXIDE_ICE', 'BONUS_ORGANIC_VOLATILES', 'BONUS_HELIUM_3'):
    bo = BO[k]
    print(k, dict((a, b) for a, b in bo.items() if isinstance(b, str)))
    prods = [t for t, b in B.items() if is_live(b) and any(bn == k for bn, n in free_bonuses(b))]
    cons = [(t, kind) for t, b in B.items() if is_live(b) for kind, bn in req_bonuses(b) if bn == k]
    print('   producers:', prods)
    print('   consumers:', cons[:12], len(cons))
    # other uses (bonus-conditional effects)
    uses = collections.Counter()
    for t, b in B.items():
        if not is_live(b): continue
        for tag in ('BonusHealthChanges', 'BonusHappinessChanges', 'BonusYieldModifiers', 'BonusYieldChanges', 'BonusCommercePercentChanges', 'BonusProductionModifiers'):
            if k in vals(b, tag):
                uses[tag] += 1
    print('   conditional uses:', dict(uses))
