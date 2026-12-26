# -*- coding: utf-8 -*-
"""peek.py TYPE [TYPE...] : selected merged tags of live units"""
import sys
from common import U, L
KEYS = ['_name', '_tech', '_col', '_origin', 'Combat', 'DefaultUnitAI', 'UnitAIs', 'iCombat', 'iCost', 'iMoves', 'UnitUpgrades',
        'iMaxGlobalInstances', 'iMaxPlayerInstances', 'BonusType', 'PrereqBonuses', 'PrereqAndBuildings', 'PrereqOrBuildings',
        'HealUnitCombatTypes', 'iInvestigation', 'bInvestigate', 'iCargo', 'SpecialCargo', 'MapCategoryTypes', 'ObsoleteTech',
        'iInterceptionProbability', 'iBombardRate', 'iCollateralDamage', 'Builds', '_art', 'Domain', 'TrainCondition']
for t in sys.argv[1:]:
    r = U.get(t)
    if not r:
        print(t, 'NOT FOUND')
        continue
    print('== ' + t)
    for k in KEYS:
        v = r.get(k)
        if v in (None, '', []):
            continue
        if isinstance(v, list):
            v = ','.join(x.replace('UNITCOMBAT_', '').replace('UNITAI_', '') for x in v)[:200]
        print('   %s: %s' % (k, str(v)[:200]))
    if 'PropertyManipulators' in r:
        print('   PropertyManipulators: %s' % str(r['PropertyManipulators'])[:160])
