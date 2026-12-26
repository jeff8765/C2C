# -*- coding: utf-8 -*-
"""Read-only: print the planned UE slots with their clone, sources and targets (key tags from live_units.pkl)."""
import csv, io, os, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'content', 'r11', 'units', '_work'))
from common import U, T  # noqa

KEYS = ['MapCategoryTypes', 'SubCombatTypes', 'bOnlyDefensive', 'iHurryCostModifier', 'Combat', 'Domain', 'DefaultUnitAI', '_tech', '_col', 'TechTypes', 'iCost', 'iCombat', 'iAirCombat', 'iMoves',
        'iAirRange', 'iCargo', 'SpecialCargo', 'DomainCargo', 'Special', 'iInterceptionProbability', 'iBombRate',
        'iBombardRate', 'iCollateralDamage', 'iWithdrawalProb', 'BonusType', 'PrereqBonuses', 'PrereqOrBonuses',
        'PrereqAndBuildings', 'PrereqOrBuildings', 'TrainCondition', 'UnitUpgrades', 'UnitAIs', 'NotUnitAIs',
        'ObsoleteTech', 'iMinAreaSize', 'HealUnitCombatTypes', 'iHeal', 'Builds', 'iWorkRate', 'bNoDefensiveBonus',
        'iBaseUpkeep', 'iAsset', 'iPower', 'FreePromotions', 'PrereqOrCivics', 'bSuicide', 'iNukeRange', 'iDropRange',
        '_file', '_merges']


def show(t, keys=KEYS):
    r = U.get(t)
    if not r:
        print('   %s: NOT LIVE' % t)
        return
    print('   %s "%s" [%s]' % (t, r['_name'], r['_status']))
    for k in keys:
        v = r.get(k)
        if v in (None, '', []):
            continue
        if isinstance(v, list):
            v = ' '.join(v)
        print('      %-26s %s' % (k, v[:240] if isinstance(v, str) else v))


if __name__ != "__main__":
    rows = []
else:
  rows = [r for r in csv.DictReader(io.open(os.path.join(HZ, 'content', 'r11', 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'),
                                  delimiter='\t') if r['batch'] == 'UE']
want = sys.argv[1:]
for r in rows:
    if want and r['slot'] not in want:
        continue
    print('=' * 100)
    print(r['slot'], r['type'], r['name'], r['tech'], r['tech_col'], '|', r['strength_note'])
    print(' clone:')
    show(r['clone'])
    for x in r['upgrades_from'].split():
        if x != '-' and x != r['clone']:
            print(' from:')
            show(x, ['Combat', '_col', 'iCost', 'iCombat', 'iAirCombat', 'BonusType', 'PrereqBonuses', 'PrereqOrBonuses',
                     'PrereqAndBuildings', 'PrereqOrBuildings', 'TrainCondition', 'UnitUpgrades', 'UnitAIs', 'iCargo',
                     'SpecialCargo', 'iInterceptionProbability', 'Builds', '_file'])
    for x in r['upgrades_to'].split():
        if x != '-':
            print(' to:')
            show(x, ['Combat', '_col', '_tech', 'iCost', 'iCombat', 'iAirCombat', 'BonusType', 'PrereqBonuses', 'PrereqOrBonuses',
                     'PrereqAndBuildings', 'PrereqOrBuildings', 'TrainCondition', 'UnitAIs', 'iCargo', 'SpecialCargo', 'MapCategoryTypes', '_file', 'UnitUpgrades'])
