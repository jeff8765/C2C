"""Generate HL building XML from compact specs (hand-checked output is what ships)."""
import os, sys
OUT = sys.argv[1]

COSTMOD = {  # size, count, materials, complexity (per-era medians of live National Wonders)
    'PRE': (1, 0, 0, 1), 'ANC': (2, 0, 1, 1), 'CLA': (2, 0, 1, 1), 'REN': (2, 0, 1, 2),
    'IND': (3, 0, 1, 2), 'ATO': (3, 0, 2, 2), 'INF': (2, 0, 1, 2)}
ASSET = {'PRE': 4, 'ANC': 6, 'CLA': 8, 'REN': 6, 'IND': 8, 'ATO': 8, 'INF': 7}

def commerce(vals, tag='CommerceChanges', inner='iCommerce', ind=3):
    t = '\t' * ind
    while vals and vals[-1] == 0:
        vals = vals[:-1]
    s = '%s<%s>\n' % (t, tag)
    for v in vals:
        s += '%s\t<%s>%d</%s>\n' % (t, inner, v, inner)
    return s + '%s</%s>\n' % (t, tag)

def prop(pairs):
    s = '\t\t\t<PropertyManipulators>\n'
    for p, v in pairs:
        s += ('\t\t\t\t<PropertySource>\n'
              '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>\n'
              '\t\t\t\t\t<PropertyType>%s</PropertyType>\n'
              '\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>\n'
              '\t\t\t\t</PropertySource>\n') % (p, v)
    return s + '\t\t\t</PropertyManipulators>\n'

def flavors(pairs):
    s = '\t\t\t<Flavors>\n'
    for f, v in pairs:
        s += '\t\t\t\t<Flavor>\n\t\t\t\t\t<FlavorType>%s</FlavorType>\n\t\t\t\t\t<iFlavor>%d</iFlavor>\n\t\t\t\t</Flavor>\n' % (f, v)
    return s + '\t\t\t</Flavors>\n'

def culture(n):
    return commerce([0, 0, n]) + commerce([0, 0, 1000], 'CommerceChangeDoubleTimes')

def gp(unit, n):
    return '\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>\n\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>\n' % (unit, n)

def entry(name, era, tech, cost, members, advisor, pop, body, flav):
    t = 'BUILDING_HZ_' + name
    sz, cn, ma, cx = COSTMOD[era]
    s = '\t\t<BuildingInfo>\n'
    s += '\t\t\t<Type>%s</Type>\n' % t
    s += '\t\t\t<iMaxPlayerInstances>1</iMaxPlayerInstances>\n'
    s += '\t\t\t<MapCategoryTypes>\n\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>\n\t\t\t</MapCategoryTypes>\n'
    s += '\t\t\t<Description>TXT_KEY_%s</Description>\n' % t
    s += '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>\n' % t
    s += '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>\n' % t
    s += '\t\t\t<PrereqTech>%s</PrereqTech>\n' % tech
    if pop:
        s += '\t\t\t<iPrereqPopulation>%d</iPrereqPopulation>\n' % pop
    s += '\t\t\t<PrereqAmountBuildings>\n'
    for m in members:
        s += '\t\t\t\t<PrereqBuilding>\n\t\t\t\t\t<BuildingType>%s</BuildingType>\n\t\t\t\t\t<iNumBuildingNeeded>1</iNumBuildingNeeded>\n\t\t\t\t</PrereqBuilding>\n' % m
    s += '\t\t\t</PrereqAmountBuildings>\n'
    s += '\t\t\t<iCost>%d</iCost>\n' % cost
    s += '\t\t\t<iCostSizeModifier>%d</iCostSizeModifier>\n\t\t\t<iCostCountModifier>%d</iCostCountModifier>\n' % (sz, cn)
    s += '\t\t\t<iCostMaterialsModifier>%d</iCostMaterialsModifier>\n\t\t\t<iCostComplexityModifier>%d</iCostComplexityModifier>\n' % (ma, cx)
    s += '\t\t\t<iHurryCostModifier>100</iHurryCostModifier>\n'
    s += '\t\t\t<Advisor>%s</Advisor>\n' % advisor
    s += body
    s += '\t\t\t<iAsset>%d</iAsset>\n' % ASSET[era]
    s += flavors(flav)
    s += '\t\t\t<bNeverCapture>1</bNeverCapture>\n'
    s += '\t\t\t<fVisibilityPriority>1</fVisibilityPriority>\n'
    s += '\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>\n' % t
    s += '\t\t\t<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>\n' % name
    s += '\t\t</BuildingInfo>\n'
    return s

E = []
# 1 Cradle of Humankind: +1 happiness in every city
E.append(entry('LEGACY_CRADLE', 'PRE', 'TECH_COMPOSITE_TOOLS', 100,
    ['BUILDING_HZ_LAETOLI_FOOTPRINTS', 'BUILDING_HZ_OLDUVAI_GORGE', 'BUILDING_HZ_SIBUDU_CAVE'], 'ADVISOR_GROWTH', 0,
    commerce([2], 'YieldChanges', 'iYield') + commerce([0, 0, 1]) +
    '\t\t\t<iGlobalHappiness>1</iGlobalHappiness>\n',
    [('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 3)]))
# 2 Megalithic Heritage Trail: +2 culture from every Monument
E.append(entry('LEGACY_MEGALITHS', 'ANC', 'TECH_CEREMONY', 306,
    ['BUILDING_STONEHENGE', 'BUILDING_HZ_NEWGRANGE', 'BUILDING_HZ_NABTA_PLAYA'], 'ADVISOR_CULTURE', 0,
    culture(3) +
    '\t\t\t<GlobalBuildingExtraCommerces>\n\t\t\t\t<BuildingExtraCommerce>\n\t\t\t\t\t<BuildingType>BUILDING_MONUMENT</BuildingType>\n'
    + commerce([0, 0, 2], ind=5) + '\t\t\t\t</BuildingExtraCommerce>\n\t\t\t</GlobalBuildingExtraCommerces>\n' +
    gp('UNIT_PROPHET', 1) + prop([('PROPERTY_TOURISM', 5)]),
    [('FLAVOR_CULTURE', 10), ('FLAVOR_RELIGION', 3)]))
# 3 House of Tablets: -10 percent maintenance in every city
E.append(entry('LEGACY_TABLETS', 'ANC', 'TECH_ORATORY', 336,
    ['BUILDING_HZ_EPIC_OF_GILGAMESH', 'BUILDING_LIBRARY_OF_NINEVEH', 'BUILDING_HAMMURABI_STELE_OF_LAWS'], 'ADVISOR_ECONOMY', 0,
    culture(2) + '\t\t\t<iGlobalMaintenanceModifier>-10</iGlobalMaintenanceModifier>\n' +
    gp('UNIT_SCIENTIST', 1) + prop([('PROPERTY_EDUCATION', 5)]),
    [('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 2)]))
# 4 Legacy of the Roman Engineers: workers 30 percent faster
E.append(entry('LEGACY_ROME', 'CLA', 'TECH_PAVED_ROADS', 560,
    ['BUILDING_HZ_PANTHEON', 'BUILDING_HZ_BATHS_OF_CARACALLA', 'BUILDING_VIA_APPIA'], 'ADVISOR_GROWTH', 3,
    commerce([0, 2], 'YieldChanges', 'iYield') + culture(3) +
    '\t\t\t<iWorkerSpeedModifier>30</iWorkerSpeedModifier>\n' + gp('UNIT_GREAT_ENGINEER', 1),
    [('FLAVOR_PRODUCTION', 6), ('FLAVOR_GROWTH', 6), ('FLAVOR_CULTURE', 2)]))
# 5 Republic of Letters: +15 percent great people birth rate in every city
E.append(entry('LEGACY_LETTERS', 'REN', 'TECH_PHYSICS', 1030,
    ['BUILDING_HZ_ROYAL_SOCIETY', 'BUILDING_HZ_ENCYCLOPEDIE', 'BUILDING_ISAAC_NEWTONS_COLLEGE'], 'ADVISOR_SCIENCE', 7,
    culture(3) + gp('UNIT_SCIENTIST', 2) +
    '\t\t\t<iGlobalGreatPeopleRateModifier>15</iGlobalGreatPeopleRateModifier>\n' + prop([('PROPERTY_EDUCATION', 10)]),
    [('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 4)]))
# 6 Ironmasters' Institute: +25 percent production toward Foundries and Factories in every city
E.append(entry('LEGACY_IRON', 'IND', 'TECH_STEEL', 1480,
    ['BUILDING_HZ_MAUDSLAYS_WORKSHOP', 'BUILDING_HZ_SS_GREAT_BRITAIN', 'BUILDING_HZ_BROOKLYN_BRIDGE'], 'ADVISOR_ECONOMY', 7,
    commerce([0, 10], 'YieldModifiers', 'iYield') + culture(2) +
    '\t\t\t<GlobalBuildingProductionModifiers>\n'
    '\t\t\t\t<BuildingProductionModifier>\n\t\t\t\t\t<BuildingType>BUILDING_FOUNDRY</BuildingType>\n\t\t\t\t\t<iProductionModifier>25</iProductionModifier>\n\t\t\t\t</BuildingProductionModifier>\n'
    '\t\t\t\t<BuildingProductionModifier>\n\t\t\t\t\t<BuildingType>BUILDING_FACTORY</BuildingType>\n\t\t\t\t\t<iProductionModifier>25</iProductionModifier>\n\t\t\t\t</BuildingProductionModifier>\n'
    '\t\t\t</GlobalBuildingProductionModifiers>\n' + gp('UNIT_GREAT_ENGINEER', 2),
    [('FLAVOR_PRODUCTION', 10), ('FLAVOR_CULTURE', 2)]))
# 7 Interoceanic Canal Authority: +1 trade route in every city
E.append(entry('LEGACY_CANALS', 'IND', 'TECH_FOREIGN_POLICY', 1660,
    ['BUILDING_HZ_SUEZ_CANAL', 'BUILDING_HZ_PANAMA_CANAL'], 'ADVISOR_ECONOMY', 7,
    commerce([6, 0, 2]) + commerce([0, 0, 1000], 'CommerceChangeDoubleTimes') + gp('UNIT_MERCHANT', 2) +
    '\t\t\t<iGlobalTradeRoutes>1</iGlobalTradeRoutes>\n',
    [('FLAVOR_GOLD', 10), ('FLAVOR_CULTURE', 2)]))
# 8 Pioneers of Computing: +4 percent research in every city
E.append(entry('LEGACY_COMPUTING', 'ATO', 'TECH_PERSONAL_COMPUTERS', 2820,
    ['BUILDING_HZ_BLETCHLEY_PARK', 'BUILDING_CHURCH_TURING_THESIS', 'BUILDING_HZ_HOMEBREW_COMPUTER_CLUB'], 'ADVISOR_SCIENCE', 7,
    commerce([0, 5, 2]) + commerce([0, 0, 1000], 'CommerceChangeDoubleTimes') +
    commerce([0, 4], 'GlobalCommerceModifiers') + gp('UNIT_SCIENTIST', 2),
    [('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 2)]))
# 9 Museum of Flight: +3 percent culture in every city, tourism
E.append(entry('LEGACY_FLIGHT', 'ATO', 'TECH_LUNAR_EXPLORATION', 3210,
    ['BUILDING_HZ_MONTGOLFIER_WORKSHOP', 'BUILDING_HZ_KITTY_HAWK', 'BUILDING_HZ_VEHICLE_ASSEMBLY_BUILDING'], 'ADVISOR_CULTURE', 7,
    culture(6) + commerce([0, 0, 3], 'GlobalCommerceModifiers') + gp('UNIT_GREAT_ENGINEER', 2) +
    prop([('PROPERTY_EDUCATION', 5), ('PROPERTY_TOURISM', 10)]),
    [('FLAVOR_CULTURE', 10)]))
# 10 World Conservation Trust: +2 health in every city
E.append(entry('LEGACY_CONSERVATION', 'ATO', 'TECH_GENETICS', 3210,
    ['BUILDING_HZ_YELLOWSTONE', 'BUILDING_HZ_KEW_GARDENS', 'BUILDING_SVALBARD_GLOBAL_SEED_VAULT'], 'ADVISOR_GROWTH', 7,
    culture(3) + '\t\t\t<iGlobalHealth>2</iGlobalHealth>\n' + gp('UNIT_SCIENTIST', 2) +
    prop([('PROPERTY_AIR_POLLUTION', -10), ('PROPERTY_WATER_POLLUTION', -10)]),
    [('FLAVOR_GROWTH', 10), ('FLAVOR_CULTURE', 2)]))
# 11 Great Observatories Program: +25 percent research in the city, 2 free scientists
E.append(entry('LEGACY_OBSERVATORIES', 'INF', 'TECH_EXOPLANET_DISCOVERY', 3850,
    ['BUILDING_HZ_MOUNT_WILSON', 'BUILDING_HZ_ARECIBO', 'BUILDING_JAMES_WEBB_SPACE_TELESCOPE'], 'ADVISOR_SCIENCE', 7,
    culture(3) + commerce([0, 25], 'CommerceModifiers') +
    '\t\t\t<FreeSpecialistCounts>\n\t\t\t\t<FreeSpecialistCount>\n\t\t\t\t\t<SpecialistType>SPECIALIST_SCIENTIST</SpecialistType>\n\t\t\t\t\t<iFreeSpecialistCount>2</iFreeSpecialistCount>\n\t\t\t\t</FreeSpecialistCount>\n\t\t\t</FreeSpecialistCounts>\n'
    + gp('UNIT_SCIENTIST', 2) + prop([('PROPERTY_EDUCATION', 10)]),
    [('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 2)]))
# 12 Frontiers of Physics: one free technology
E.append(entry('LEGACY_PHYSICS', 'INF', 'TECH_CONTROLLED_PLASMA', 4610,
    ['BUILDING_HZ_NATIONAL_IGNITION_FACILITY', 'BUILDING_HZ_LIGO', 'BUILDING_CERN_ACCELERATOR'], 'ADVISOR_SCIENCE', 7,
    commerce([0, 20, 3]) + commerce([0, 0, 1000], 'CommerceChangeDoubleTimes') + gp('UNIT_SCIENTIST', 3) +
    '\t\t\t<iFreeTechs>1</iFreeTechs>\n',
    [('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 2)]))

head = ("<?xml version='1.0' encoding='UTF-8'?>\n"
        "<!-- Horizons module, batch HL: 12 legacy National Wonders, each buildable only by a player who owns a set of World Wonders -->\n"
        '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n\t<BuildingInfos>\n')
tail = '\t</BuildingInfos>\n</Civ4BuildingInfos>\n'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='ascii', newline='\n').write(head + ''.join(E) + tail)
print('wrote', OUT)
