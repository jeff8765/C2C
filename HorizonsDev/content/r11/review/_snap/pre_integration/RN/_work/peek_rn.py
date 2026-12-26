# -*- coding: ascii -*-
"""Batch RN: print key fields of the live sea-worker units as the game merges them (read-only)."""
import os, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'staging', 'UR', '_work'))
from livexml_ur import load, child, ln  # noqa: E402

UNITS, ARTS, ORIGIN = load()
KEYS = ('PrereqTech', 'TechTypes', 'ObsoleteTech', 'UnitUpgrades', 'iWorkRate', 'iMoves', 'iCost', 'Combat', 'SubCombatTypes',
        'DefaultUnitAI', 'UnitAIs', 'BonusType', 'PrereqBonuses', 'PrereqAndBuildings', 'PrereqOrBuildings', 'Capture',
        'MapCategoryTypes', 'Builds', 'iAsset', 'iPower', 'bNoBadGoodies', 'Domain', 'iCombat', 'TrainCondition')


def flat(e):
    k = [c for c in e if ln(c)]
    if not k:
        return (e.text or '').strip()
    return '{' + ' '.join(flat(c) for c in k) + '}'


for t in sys.argv[1:]:
    u = UNITS.get(t)
    print('##', t, ORIGIN.get(t))
    if u is None:
        continue
    for k in KEYS:
        c = child(u, k)
        if c is not None:
            v = flat(c)
            if k == 'Builds':
                v = '%d builds' % len([x for x in c if ln(x)])
            print('   %s = %s' % (k, v[:400]))
    mg = child(u, 'UnitMeshGroups')
    print('   art:', [ (x.text or '').strip() for x in mg.iter() if ln(x) == 'EarlyArtDefineTag'])
