# Summary of the WC units: key tags per unit, plus references that might still point at the clone's people.
import os
import re
from lxml import etree

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
P = os.path.join(HZ, 'staging', 'WC', 'Modules', 'Horizons', 'Horizons_WC_CIV4UnitInfos.xml')
root = etree.parse(P, etree.XMLParser(remove_comments=True)).getroot()


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else None


KEYS = ['PrereqTech', 'ObsoleteTech', 'iCost', 'iCombat', 'iMoves', 'Domain', 'Combat', 'DefaultUnitAI',
        'iMaxGlobalInstances', 'iMaxPlayerInstances', 'iBaseTrade', 'iTradeMultiplier', 'iBaseDiscover',
        'iBaseHurry', 'iWorkRate', 'iCargo', 'iAirRange', 'iCollateralDamage', 'iAsset', 'iPower', 'bFoodProduction',
        'iTradeMultiplier', 'iEspionagePoints', 'iBaseCulture', 'iCultureMultiplier', 'iBaseDiscover', 'iBaseHeal']
for u in root.iter():
    if ln(u) != 'UnitInfo':
        continue
    d = {}
    lists = {}
    for c in u:
        n = ln(c)
        if n is None:
            continue
        if len(c):
            vals = [(x.text or '').strip() for x in c.iter() if ln(x) and not len(x) and (x.text or '').strip()]
            lists[n] = vals
        else:
            d[n] = (c.text or '').strip()
    t = d['Type']
    print('==', t, '| tech', d.get('PrereqTech'), '| obs', d.get('ObsoleteTech'), '| cost', d.get('iCost'),
          '| str', d.get('iCombat'), '| mv', d.get('iMoves'), '| combat', d.get('Combat'), '| AI', d.get('DefaultUnitAI'))
    other = {k: v for k, v in d.items() if k in KEYS and k not in ('PrereqTech', 'ObsoleteTech', 'iCost', 'iCombat',
                                                                    'iMoves', 'Combat', 'DefaultUnitAI')}
    print('   ', other)
    for k in ('Upgrades', 'TechTypes', 'PrereqAndBonuses', 'PrereqOrBonuses', 'SubCombatTypes', 'Builds', 'Buildings',
              'ForceBuildings', 'PrereqAndBuildings', 'PrereqOrBuildings', 'UnitAIs', 'FreePromotions',
              'PrereqBuildings', 'PrereqOrVicinityBonuses', 'GreatPeoples', 'Actions', 'CommerceChanges',
              'PrereqAndTechs', 'MapCategoryTypes', 'DisallowedTraitTypes', 'PrereqOrBuildingClasses'):
        if k in lists:
            print('    %s: %s' % (k, lists[k][:20]))
    for k in sorted(lists):
        if k not in ('Upgrades', 'TechTypes', 'PrereqAndBonuses', 'PrereqOrBonuses', 'SubCombatTypes', 'Builds',
                     'Buildings', 'ForceBuildings', 'PrereqAndBuildings', 'PrereqOrBuildings', 'UnitAIs',
                     'FreePromotions', 'PrereqBuildings', 'PrereqOrVicinityBonuses', 'GreatPeoples', 'Actions',
                     'CommerceChanges', 'PrereqAndTechs', 'MapCategoryTypes', 'UnitMeshGroups', 'DisallowedTraitTypes',
                     'PrereqOrBuildingClasses'):
            print('    +%s: %s' % (k, lists[k][:12]))
    # any leftover culture reference
    s = etree.tostring(u, encoding='unicode')
    for m in sorted(set(re.findall(r'(?:BONUS|UNITCOMBAT_CULTURE|BUILDING_CULTURE)_[A-Z_]+', s))):
        if 'HZ_' not in m:
            print('    ref:', m)
