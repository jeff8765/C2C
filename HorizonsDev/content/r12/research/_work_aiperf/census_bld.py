"""census_bld.py - building-graph census for the r12-aiperf paper (read-only): how many buildings are 'enablers'
(named in another building's PrereqInCityBuildings / PrereqOrBuildings = CvBuildingInfo::EnablesOtherBuildings, the
free-bonus half ignored here), how many have a ConstructCondition, how many enablers each building has, how many
buildings carry the tags the AI valuation may miss. Counts entries of Assets\XML + Assets\Modules merged by Type
(a later file adds to an earlier one; good enough for counts). Output census_bld.txt."""
import os, collections
import xml.etree.ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ROOTS = [os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'census_bld.txt')

def s(t):
    return t.split('}', 1)[-1]

B = {}
for r in ROOTS:
    for d, _, fs in os.walk(r):
        for f in fs:
            if not f.lower().endswith('.xml'):
                continue
            p = os.path.join(d, f)
            try:
                root = ET.parse(p).getroot()
            except Exception:
                continue
            for el in root.iter():
                if s(el.tag) != 'BuildingInfo':
                    continue
                ty = None
                for ch in el:
                    if s(ch.tag) == 'Type':
                        ty = (ch.text or '').strip()
                if not ty:
                    continue
                rec = B.setdefault(ty, {'incity': set(), 'or': set(), 'cond': False, 'tags': set(), 'hz': False, 'tech': ''})
                if 'Horizons' in p or 'FutureBuildings' in p:
                    rec['hz'] = True
                for ch in el:
                    t = s(ch.tag)
                    rec['tags'].add(t)
                    if t == 'PrereqInCityBuildings':
                        for g in ch.iter():
                            if s(g.tag) in ('BuildingType', 'PrereqInCityBuilding') and g.text and g.text.strip().startswith('BUILDING_'):
                                rec['incity'].add(g.text.strip())
                    elif t == 'PrereqOrBuildings':
                        for g in ch.iter():
                            if g.text and g.text.strip().startswith('BUILDING_'):
                                rec['or'].add(g.text.strip())
                    elif t == 'ConstructCondition' and len(list(ch)) > 0:
                        rec['cond'] = True
                    elif t == 'PrereqTech' and ch.text:
                        rec['tech'] = ch.text.strip()
enablers = collections.Counter()
for ty, r in B.items():
    for x in r['incity'] | r['or']:
        enablers[x] += 1
with open(OUT, 'w') as o:
    o.write('buildings: %d (pack files: %d)\n' % (len(B), sum(1 for r in B.values() if r['hz'])))
    o.write('enablers (named in another PrereqInCity / PrereqOr): %d; pack-file enablers: %d\n' % (
        len(enablers), sum(1 for x in enablers if x in B and B[x]['hz'])))
    o.write('buildings with a ConstructCondition: %d\n' % sum(1 for r in B.values() if r['cond']))
    o.write('mean dependents per enabler: %.1f, max %d (%s)\n' % (
        sum(enablers.values()) / float(max(1, len(enablers))), max(enablers.values()), enablers.most_common(1)[0][0]))
    tagc = collections.Counter()
    for r in B.values():
        for t in r['tags']:
            tagc[t] += 1
    for t in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iPopulationgrowthratepercentage', 'PrereqAmountBuildings',
              'PrereqNumOfBuildings', 'iNumCitiesPrereq', 'iMinPopulation', 'iMaxPopulation', 'FreeBuilding',
              'ExtraFreeBuildings', 'PropertyManipulators', 'BonusYieldChanges', 'TechYieldChanges', 'TechCommerceChanges',
              'YieldChanges', 'CommerceChanges', 'YieldModifiers', 'CommerceModifiers', 'PrereqVicinityBonus',
              'PrereqOrVicinityBonuses', 'PrereqRawVicinityBonus', 'TerrainYieldChanges', 'SpecialistYieldChanges',
              'GlobalYieldModifiers', 'AreaYieldModifiers', 'iHealth', 'iHappiness', 'FreeSpecialistCounts',
              'iFreeSpecialist', 'ImprovementYieldChanges', 'PlotYieldChanges', 'iFoodKept', 'iMaintenanceModifier',
              'iGreatPeopleRateChange', 'iExperience', 'FreePromoTypes', 'UnitCombatProdModifiers'):
        o.write('  tag %-32s %5d buildings\n' % (t, tagc.get(t, 0)))
print(open(OUT).read())
