# -*- coding: utf-8 -*-
"""READ-ONLY: compact summary of live units (scalars + key lists).  python brief.py TYPE ..."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
want = sys.argv[1:]
found = {}
for rel in R['kinds']['UnitInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<UnitInfo>.*?</UnitInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b)
        if t and t.group(1).strip() in want and t.group(1).strip() not in found:
            found[t.group(1).strip()] = (rel, b)
for w in want:
    if w not in found:
        print('### %s NOT FOUND' % w); continue
    rel, b = found[w]
    sc = re.findall(r'<(i\w+|b\w+|f\w+|Combat|Domain|DefaultUnitAI|PrereqTech|ObsoleteTech|BonusType|Special|FormationType|Capture|Advisor)>([^<]*)</', b)
    lists = {}
    for tag in ('UnitUpgrades', 'UnitAIs', 'NotUnitAIs', 'PrereqOrBuildings', 'PrereqAndBuildings', 'PrereqBonuses', 'Builds', 'TechTypes', 'MapCategoryTypes', 'FreePromotions', 'TerrainImpassableTypes', 'TerrainPassableTechs', 'SpecialCargo', 'HealUnitCombatTypes', 'Actions', 'PropertyManipulators', 'SupersedingUnits', 'TrainCondition', 'CargoTypes', 'FeatureImpassableTypes', 'UnitCombatMods', 'BuildingTypes', 'ReligionSpreads'):
        mm = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, flags=re.S)
        if mm:
            vals = re.findall(r'>([A-Z][A-Z0-9_]+)<', mm.group(1))
            nums = re.findall(r'<(i\w+)>(-?\d+)<', mm.group(1))
            lists[tag] = (vals, nums)
    print('### %s  (%s)' % (w, rel))
    print('   ' + ' '.join('%s=%s' % (k, v.strip()) for k, v in sc if k not in ('iGroupSize','fMaxSpeed','fPadTime','iMeleeWaveSize','iRangedWaveSize','iRequired')))
    for k, (v, n) in lists.items():
        if k == 'Builds':
            print('   %s: %d builds: %s' % (k, len(v), ' '.join(x.replace('BUILD_', '') for x in v)))
        else:
            print('   %s: %s %s' % (k, ' '.join(v), ' '.join('%s=%s' % x for x in n)))
    sub = re.search(r'<SubCombatTypes>(.*?)</SubCombatTypes>', b, flags=re.S)
    if sub:
        print('   SubCombat: ' + ' '.join(x.replace('UNITCOMBAT_', '') for x in re.findall(r'>(UNITCOMBAT_\w+)<', sub.group(1))))
    arts = re.findall(r'<(?:Early|Middle|Late)ArtDefineTag>(\w+)<', b)
    print('   art: ' + ' '.join(arts))
