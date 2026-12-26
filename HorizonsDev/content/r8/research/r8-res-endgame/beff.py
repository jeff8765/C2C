"""Effect summary of named buildings (merged view of all entries): python beff.py TYPE ..."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inv

SKIP = set('Type Description Civilopedia Help Strategy Advisor ArtDefineTag MovieDefineTag fVisibilityPriority Button '
           'PrereqTech TechTypes MapCategoryTypes PrereqInCityBuildings PrereqAmountBuildings PrereqOrBuildings iCost '
           'iHurryCostModifier iMaxGlobalInstances iMaxPlayerInstances bForceOverwrite Flavors ConstructSound '
           'iConquestProb bNukeImmune iAsset iPower iCostSizeModifier iCostCountModifier iCostMaterialsModifier '
           'iCostComplexityModifier GreatPeopleUnitType iGreatPeopleRateChange bCenterInCity bForceNoPrereqScaling '
           'NotGameOptions PrereqGameOptions iAIWeight SpecialBuildingType bNeverCapture'.split())
want = set(sys.argv[1:])
out = {}
for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
    if ty not in want:
        continue
    parts = out.setdefault(ty, [])
    for c in e:
        if c.tag in SKIP:
            continue
        if len(c) == 0:
            v = (c.text or '').strip()
            if v and v != '0':
                parts.append('%s=%s' % (c.tag, v))
        else:
            vals = [x.strip() for x in c.itertext() if x.strip()]
            parts.append('%s[%s]' % (c.tag, ' '.join(vals)[:120]))
for ty in sys.argv[1:]:
    print(ty, ':', '; '.join(out.get(ty, ['?']))[:900])
    print()
