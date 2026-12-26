# -*- coding: ascii -*-
"""Generator for the Horizons HT batch (Atomic era): writes the building XML and the text XML.
The two XML files are the deliverables; this script only exists so that boilerplate stays consistent."""
import io, os, re, sys

S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
OUT = os.path.join(S, "staging", "HT")
BFILE = os.path.join(OUT, "Modules", "Horizons", "Horizons_HT_CIV4BuildingInfos.xml")
TFILE = os.path.join(OUT, "XML", "GameText", "Modules", "Horizons", "Horizons_HT_CIV4GameText.xml")


# ----------------------------------------------------------------------------------------------- xml helpers
def T(n):
    return '\t' * n


def leaf(tag, val, d=3):
    return '%s<%s>%s</%s>\n' % (T(d), tag, val, tag)


def ilist(tag, vals, item, d=3):
    """<tag><item>v</item>...</tag>  (positional lists and simple lists of identifiers)"""
    s = '%s<%s>\n' % (T(d), tag)
    for v in vals:
        s += '%s<%s>%s</%s>\n' % (T(d + 1), item, v, item)
    s += '%s</%s>\n' % (T(d), tag)
    return s


def pairs(tag, item, k1, k2, rows, d=3):
    """<tag><item><k1>a</k1><k2>b</k2></item>...</tag>"""
    s = '%s<%s>\n' % (T(d), tag)
    for a, b in rows:
        s += '%s<%s>\n' % (T(d + 1), item)
        s += '%s<%s>%s</%s>\n' % (T(d + 2), k1, a, k1)
        s += '%s<%s>%s</%s>\n' % (T(d + 2), k2, b, k2)
        s += '%s</%s>\n' % (T(d + 1), item)
    s += '%s</%s>\n' % (T(d), tag)
    return s


def keyed_lists(tag, item, key, inner, inner_item, rows, d=3):
    """<tag><item><key>K</key><inner><inner_item>v</inner_item>...</inner></item>...</tag>"""
    s = '%s<%s>\n' % (T(d), tag)
    for k, vals in rows:
        s += '%s<%s>\n' % (T(d + 1), item)
        s += '%s<%s>%s</%s>\n' % (T(d + 2), key, k, key)
        s += '%s<%s>\n' % (T(d + 2), inner)
        for v in vals:
            s += '%s<%s>%s</%s>\n' % (T(d + 3), inner_item, v, inner_item)
        s += '%s</%s>\n' % (T(d + 2), inner)
        s += '%s</%s>\n' % (T(d + 1), item)
    s += '%s</%s>\n' % (T(d), tag)
    return s


def props(rows, d=3):
    s = '%s<PropertyManipulators>\n' % T(d)
    for p, v in rows:
        s += '%s<PropertySource>\n' % T(d + 1)
        s += '%s<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>\n' % T(d + 2)
        s += '%s<PropertyType>%s</PropertyType>\n' % (T(d + 2), p)
        s += '%s<iAmountPerTurn>%d</iAmountPerTurn>\n' % (T(d + 2), v)
        s += '%s</PropertySource>\n' % T(d + 1)
    s += '%s</PropertyManipulators>\n' % T(d)
    return s


def flavors(rows, d=3):
    return pairs('Flavors', 'Flavor', 'FlavorType', 'iFlavor', rows, d)


# ----------------------------------------------------------------------------------------------- one entry
def entry(b):
    t = 'BUILDING_HZ_' + b['id']
    ww = b['cls'] == 'WW'
    g = b.get
    s = '%s<BuildingInfo>\n' % T(2)
    s += leaf('Type', t)
    if ww:
        s += leaf('iMaxGlobalInstances', 1)
    s += ilist('MapCategoryTypes', ['MAPCATEGORY_EARTH'], 'MapCategoryType')
    s += leaf('Description', 'TXT_KEY_' + t)
    s += leaf('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    s += leaf('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    s += leaf('Advisor', 'ADVISOR_' + b['advisor'])
    s += leaf('ArtDefineTag', 'ART_DEF_' + t)
    if ww:
        s += leaf('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + b['id'])
    if g('sound'):
        s += leaf('ConstructSound', b['sound'])
    s += leaf('fVisibilityPriority', 1)
    # ---- requirements
    s += leaf('PrereqTech', b['tech'])
    if g('pop'):
        s += leaf('iPrereqPopulation', b['pop'])
    if g('water'):
        s += leaf('bWater', 1)
    if g('minarea'):
        s += leaf('iMinAreaSize', b['minarea'])
    if g('power'):
        s += leaf('bPrereqPower', 1)
    if g('bonus'):
        s += leaf('Bonus', b['bonus'])
    if g('orbonus'):
        s += ilist('PrereqBonuses', b['orbonus'], 'Bonus')
    if g('orterrain'):
        s += pairs('PrereqOrTerrain', 'PrereqTerrain', 'TerrainType', 'bPrereqTerrain', [(x, 1) for x in b['orterrain']])
    if g('incity'):
        s += ilist('PrereqInCityBuildings', b['incity'], 'BuildingType')
    if g('orbuild'):
        s += ilist('PrereqOrBuildings', b['orbuild'], 'BuildingType')
    if g('amount'):
        s += pairs('PrereqAmountBuildings', 'PrereqBuilding', 'BuildingType', 'iNumBuildingNeeded', b['amount'])
    if g('replaced_by'):
        s += ilist('ReplacementBuildings', b['replaced_by'], 'BuildingType')
    if g('obsolete'):
        s += leaf('ObsoleteTech', b['obsolete'])
    # ---- cost
    s += leaf('iCost', b['cost'])
    cm = b['costmods']
    s += leaf('iCostSizeModifier', cm[0])
    s += leaf('iCostCountModifier', cm[1])
    s += leaf('iCostMaterialsModifier', cm[2])
    s += leaf('iCostComplexityModifier', cm[3])
    # ---- effects
    if g('health'):
        s += leaf('iHealth', b['health'])
    if g('happy'):
        s += leaf('iHappiness', b['happy'])
    if g('globalhappy'):
        s += leaf('iGlobalHappiness', b['globalhappy'])
    if g('yieldchg'):
        s += ilist('YieldChanges', b['yieldchg'], 'iYield')
    if g('globalyieldmod'):
        s += ilist('GlobalYieldModifiers', b['globalyieldmod'], 'iYield')
    if g('commerce'):
        s += ilist('CommerceChanges', b['commerce'], 'iCommerce')
    if g('commercedouble'):
        s += ilist('CommerceChangeDoubleTimes', b['commercedouble'], 'iCommerce')
    if g('commercemod'):
        s += ilist('CommerceModifiers', b['commercemod'], 'iCommerce')
    if g('techcommerce'):
        s += keyed_lists('TechCommerceChanges', 'TechCommerceChange', 'TechType', 'CommercePercents', 'iCommercePercent', b['techcommerce'])
    if g('globalbldcommerce'):
        s += keyed_lists('GlobalBuildingExtraCommerces', 'BuildingExtraCommerce', 'BuildingType', 'CommerceChanges', 'iCommerce', b['globalbldcommerce'])
    if g('bldhappy'):
        s += pairs('BuildingHappinessChanges', 'BuildingHappinessChange', 'BuildingType', 'iHappinessChange', b['bldhappy'])
    if g('globalbldprod'):
        s += pairs('GlobalBuildingProductionModifiers', 'BuildingProductionModifier', 'BuildingType', 'iProductionModifier', b['globalbldprod'])
    if g('slots'):
        s += pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType', 'iSpecialistCount', b['slots'])
    if g('freespec'):
        s += pairs('FreeSpecialistCounts', 'FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount', b['freespec'])
    if g('gp'):
        s += leaf('GreatPeopleUnitType', b['gp'][0])
        s += leaf('iGreatPeopleRateChange', b['gp'][1])
    if g('combatxp'):
        s += pairs('UnitCombatFreeExperiences', 'UnitCombatFreeExperience', 'UnitCombatType', 'iExperience', b['combatxp'])
    if g('domainxp'):
        s += pairs('DomainFreeExperiences', 'DomainFreeExperience', 'DomainType', 'iExperience', b['domainxp'])
    if g('unitprod'):
        s += pairs('UnitProductionModifiers', 'UnitProductionModifier', 'UnitType', 'iProductionModifier', b['unitprod'])
    if g('freepromo'):
        s += '%s<FreePromoTypes>\n' % T(3)
        for p in b['freepromo']:
            s += '%s<FreePromoType>\n%s<PromotionType>%s</PromotionType>\n%s</FreePromoType>\n' % (T(4), T(5), p, T(4))
        s += '%s</FreePromoTypes>\n' % T(3)
    if g('heal'):
        s += pairs('HealUnitCombatTypes', 'HealUnitCombatType', 'UnitCombatType', 'iHeal', b['heal'])
    for key, tag in (('airbomb', 'iDCMAirbombMission'), ('airmod', 'iAirModifier'), ('aircap', 'iAirUnitCapacity'),
                     ('espdef', 'iEspionageDefense'), ('maint', 'iMaintenanceModifier'), ('routes', 'iTradeRoutes'),
                     ('globalroutes', 'iGlobalTradeRoutes'), ('routemod', 'iTradeRouteModifier'),
                     ('spaceprod', 'iSpaceProductionModifier')):
        if g(key):
            s += leaf(tag, b[key])
    if g('freebuilding'):
        s += leaf('FreeBuilding', b['freebuilding'])
    if g('freebonus'):
        s += pairs('ExtraFreeBonuses', 'ExtraFreeBonus', 'FreeBonus', 'iNumFreeBonuses', b['freebonus'])
    # ---- bookkeeping
    if g('asset'):
        s += leaf('iAsset', b['asset'])
    if g('powerval'):
        s += leaf('iPower', b['powerval'])
    s += flavors(b['flavors'])
    if ww:
        s += leaf('iConquestProb', 100)
    elif g('conquest'):
        s += leaf('iConquestProb', b['conquest'])
    s += leaf('iHurryCostModifier', 100)
    if ww:
        s += leaf('bNukeImmune', 1)
    if g('static'):
        s += pairs('Properties', 'Property', 'PropertyType', 'iPropertyValue', b['static'])
    if g('props'):
        s += props(b['props'])
    s += '%s</BuildingInfo>\n' % T(2)
    return s


HZ = 'BUILDING_HZ_'
B = []

# =============================================================================================== WORLD WONDERS
B.append(dict(
    id='ZEPPELIN_WORKS', cls='WW', name='Zeppelin Works of Friedrichshafen', tech='TECH_ZEPPELINS', cost=5940,
    advisor='ECONOMY', sound='AS2D_BUILD_EARLY_AIRPORT', costmods=(3, 0, 2, 2),
    pop=7, water=1, bonus='BONUS_HYDROGEN', incity=['BUILDING_FACTORY'],
    commerce=[0, 0, 4], commercedouble=[0, 0, 1000],
    slots=[('SPECIALIST_ENGINEER', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
    unitprod=[('UNIT_AIRSHIP', 10)],
    routes=1, routemod=25,
    asset=10, flavors=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 4)],
    static=[('PROPERTY_FLAMMABILITY', 20)], props=[('PROPERTY_TOURISM', 6)],
    pedia=("Count Ferdinand von Zeppelin flew his first rigid airship, LZ 1, from a floating shed on Lake Constance near Friedrichshafen "
           "on 2 July 1900. When LZ 4 burned at Echterdingen in 1908, a spontaneous public collection raised more than six million marks, "
           "and with it he founded Luftschiffbau Zeppelin, whose sheds and workshops made the small lakeside town the centre of the airship "
           "world. DELAG, set up in 1909 to operate its ships, was the first passenger airline. The works built bombers and naval scouts "
           "during the First World War and, under Hugo Eckener, the great liners that followed: Graf Zeppelin, which circled the globe in "
           "1929 and ran a regular service to South America, and the 245 metre Hindenburg, the largest aircraft ever flown. Hindenburg's "
           "fiery loss at Lakehurst in May 1937 ended the age of the passenger airship."),
    strategy=("The first airline: it opens an extra trade route in its city, makes all of that city's trade routes more profitable and "
              "speeds the building of airships. Build it in a waterside factory city once you have hydrogen, and mind the added risk of fire."),
))

B.append(dict(
    id='CRADLE_OF_NAVAL_AVIATION', cls='WW', name='Cradle of Naval Aviation', tech='TECH_NAVAL_FLIGHT', cost=5940,
    advisor='MILITARY', sound='AS2D_BUILD_NAVAL_ACADEMY', costmods=(3, 0, 1, 2),
    pop=7, water=1, minarea=10, bonus='BONUS_AIRCRAFT', incity=['BUILDING_NAVAL_ACADEMY'],
    gp=('UNIT_GREAT_ADMIRAL', 2),
    domainxp=[('DOMAIN_SEA', 2), ('DOMAIN_AIR', 3)],
    unitprod=[('UNIT_SEAPLANE', 10), ('UNIT_EARLY_CARRIER', 10), ('UNIT_CARRIER', 10), ('UNIT_NUCLEAR_CARRIER', 10)],
    asset=10, powerval=8, flavors=[('FLAVOR_MILITARY', 10)],
    props=[('PROPERTY_EDUCATION', 10)],
    pedia=("Naval aviation began with Eugene Ely, who flew a Curtiss biplane off a platform on the cruiser USS Birmingham in November 1910 "
           "and landed on USS Pennsylvania two months later. In January 1914 the United States Navy sent its entire flying arm - nine "
           "officers, twenty-three men and seven aircraft - to the disused navy yard at Pensacola, Florida, creating its first naval air "
           "station. There, in November 1915, Henry Mustin made the first catapult launch from a ship under way. By the armistice of 1918 "
           "the station had trained about a thousand naval aviators, and in the Second World War it turned out many thousands more for the "
           "carrier fleets. Naval aviators still begin their training at Pensacola, which is also home to the Blue Angels display team and "
           "the National Naval Aviation Museum. The station calls itself the Cradle of Naval Aviation."),
    strategy=("Air and sea units trained in this coastal city start with extra experience, and seaplanes and aircraft carriers are built "
              "faster. Build it in the Naval Academy port where you mean to raise your carrier groups."),
))

B.append(dict(
    id='KEROMAN_SUBMARINE_BASE', cls='WW', name='Keroman Submarine Base', tech='TECH_SUBMARINE_WARFARE', cost=6180,
    advisor='MILITARY', sound='AS2D_BUILD_DRYDOCK_NEW', costmods=(3, 0, 2, 2),
    pop=7, water=1, minarea=10, bonus='BONUS_CEMENT', orbonus=['BONUS_STEEL_WARES'], incity=[HZ + 'SUBMARINE_PEN'],
    obsolete='TECH_FUSION',
    commerce=[0, 0, 2], commercedouble=[0, 0, 1000],
    gp=('UNIT_GREAT_ENGINEER', 2),
    combatxp=[('UNITCOMBAT_SUBMARINE', 4)],
    unitprod=[('UNIT_SUBMARINE', 10), ('UNIT_UBOAT', 10), ('UNIT_ATTACK_SUBMARINE', 10), ('UNIT_NUCLEAR_SUBMARINE', 10),
              ('UNIT_STEALTH_SUBMARINE', 10), ('UNIT_UNMANNED_SUBMARINE', 10)],
    heal=[('UNITCOMBAT_HEALS_AS_NAVAL', 10)],
    airmod=-25,
    asset=10, powerval=8, flavors=[('FLAVOR_MILITARY', 10)],
    props=[('PROPERTY_TOURISM', 2)],
    pedia=("After the fall of France in 1940, Admiral Karl Doenitz moved his U-boat command to Lorient on the coast of Brittany, far closer "
           "to the Atlantic convoy routes than any German port. On the Keroman peninsula the Organisation Todt, with some fifteen thousand "
           "workers, raised three colossal bunkers between 1941 and 1943. K1 and K2 held boats hauled from the water on a slipway and moved "
           "on a traverser into dry pens; K3 sheltered them afloat beneath a roof of reinforced concrete more than seven metres thick. "
           "Together they could protect about thirty submarines of the 2nd and 10th Flotillas. Allied bombing early in 1943 destroyed most "
           "of the town of Lorient yet left the pens almost untouched, and the garrison held out until May 1945. The French Navy used the "
           "base until 1997; it now houses a museum and a sailing centre."),
    strategy=("Submarines are built faster and start with extra experience here, ships in port are repaired quickly and air raids do far "
              "less damage to the city. Build it in the Submarine Pen port that will base your undersea fleet; it becomes obsolete with Fusion."),
))

B.append(dict(
    id='SOSUS_NETWORK', cls='WW', name='SOSUS Listening Network', tech='TECH_SONAR', cost=6780,
    advisor='MILITARY', sound='AS2D_BUILD_INTELLIGENCE_AGENCY', costmods=(3, 1, 2, 2),
    water=1, minarea=10, power=1, incity=[HZ + 'HYDROPHONE_STATION'], amount=[(HZ + 'HYDROPHONE_STATION', 3)],
    commerce=[0, 0, 0, 12],
    globalbldcommerce=[(HZ + 'HYDROPHONE_STATION', [0, 0, 0, 3])],
    gp=('UNIT_GREAT_SPY', 2),
    freepromo=['PROMOTION_SONAR'],
    asset=10, powerval=6, flavors=[('FLAVOR_ESPIONAGE', 10), ('FLAVOR_MILITARY', 6)],
    pedia=("The Sound Surveillance System grew from the wartime discovery by Maurice Ewing that low-frequency sound travels thousands of "
           "kilometres along a deep ocean layer, the SOFAR channel. In the early 1950s the United States Navy, working with Bell Laboratories "
           "under the name Project Caesar, laid arrays of hydrophones on the seabed and ran their cables ashore to secret stations "
           "described as oceanographic research posts. A trial array off Eleuthera in the Bahamas led to the first operational stations in "
           "1954, and chains followed along both American coasts and across the gap between Greenland, Iceland and Britain. Operators read "
           "paper traces for the telltale machinery tones of Soviet submarines, tracking them across whole ocean basins. The network also "
           "helped find the wrecks of the submarines Thresher and Scorpion. Partly betrayed by the Walker spy ring, it was declassified in "
           "1991 and has since served scientists studying whales and undersea earthquakes."),
    strategy=("Adds espionage in its city and from every Hydrophone Station you own, and ships built here start with the Sonar promotion. "
              "Worth building once several of your coastal cities have Hydrophone Stations."),
))

B.append(dict(
    id='BLETCHLEY_PARK', cls='WW', name='Bletchley Park', tech='TECH_EARLY_COMPUTING', cost=6780,
    advisor='MILITARY', sound='AS2D_BUILD_INTELLIGENCE_AGENCY', costmods=(2, 0, 1, 2),
    pop=7, power=1, incity=['BUILDING_CRYPTOLOGY_CENTER'],
    commerce=[-10, 8, 0, 15], commercemod=[0, 0, 0, 25],
    freespec=[('SPECIALIST_SPY', 1), ('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_GREAT_SPY', 2),
    asset=10, flavors=[('FLAVOR_ESPIONAGE', 10), ('FLAVOR_SCIENCE', 5)],
    props=[('PROPERTY_TOURISM', 4)],
    pedia=("In August 1939 the British Government Code and Cypher School moved to Bletchley Park, a Victorian country house in "
           "Buckinghamshire. Building on the pre-war breakthroughs of Polish mathematicians, Alan Turing and Gordon Welchman designed the "
           "Bombe, an electromechanical machine that from 1940 found the daily settings of the German Enigma cipher. The harder Lorenz "
           "teleprinter cipher of the German high command was broken with the help of Colossus, built by the Post Office engineer Tommy "
           "Flowers and running by early 1944 - the first programmable electronic digital computer. Working in wooden huts and later brick "
           "blocks, a staff that grew to nearly nine thousand, about three quarters of them women, produced the intelligence known as "
           "Ultra, which helped win the Battle of the Atlantic and prepare the Normandy landings. The work stayed secret until 1974. The "
           "site is now a museum."),
    strategy=("Adds espionage and research, raises all espionage produced in the city and brings a free spy and a free scientist. Build "
              "it in a powered city with a Cryptology Center when you want to out-spy your rivals."),
))

B.append(dict(
    id='KITTY_HAWK', cls='WW', name='Kitty Hawk', tech='TECH_FLIGHT', cost=5700,
    advisor='SCIENCE', sound='AS2D_BUILD_EARLY_AIRPORT', costmods=(1, 0, 1, 2),
    pop=3, orbuild=['BUILDING_BICYCLE_SHOP', 'BUILDING_MANUFACTURING_DISTRICT'],
    commerce=[0, 10, 4], commercedouble=[0, 0, 1000],
    techcommerce=[('TECH_AVIATION', [0, 700]), ('TECH_ADVANCED_AVIATION', [0, 700]), ('TECH_JET_PROPULSION', [0, 700]),
                  ('TECH_SUPERSONIC_FLIGHT', [0, 700])],
    freespec=[('SPECIALIST_ENGINEER', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
    asset=10, flavors=[('FLAVOR_SCIENCE', 10), ('FLAVOR_PRODUCTION', 4)],
    props=[('PROPERTY_TOURISM', 6)],
    pedia=("Wilbur and Orville Wright, bicycle makers from Dayton, Ohio, chose the remote dunes near Kitty Hawk on the Outer Banks of "
           "North Carolina for their flying experiments because the Weather Bureau's records promised steady winds, and the sand offered "
           "soft landings and privacy. After three seasons of gliding from 1900, and wind tunnel tests at home that corrected the published "
           "tables of lift, they returned with a powered machine driven by a twelve horsepower engine of their own make. On 17 December "
           "1903, at Kill Devil Hills, Orville flew 37 metres in twelve seconds; on the fourth flight of the day Wilbur covered 260 metres "
           "in 59 seconds. These were the first sustained, controlled flights of a powered heavier-than-air machine, made possible by the "
           "brothers' system of three-axis control. A granite monument, dedicated in 1932, crowns the dune from which they glided."),
    strategy=("Gives research that grows as you discover the later flight technologies, together with free engineers. It needs only a "
              "Bicycle Shop, so build it early in a small city that wants production and Great Engineers."),
))

B.append(dict(
    id='MOUNT_WILSON', cls='WW', name='Mount Wilson Observatory', tech='TECH_COSMOLOGY', cost=6180,
    advisor='SCIENCE', sound='AS2D_BUILD_OBSERVATORY', costmods=(2, 0, 2, 2),
    pop=7, orterrain=['TERRAIN_PEAK'], incity=['BUILDING_OBSERVATORY'], replaced_by=['BUILDING_POLLUTION_BLACKENED_SKIES'],
    commerce=[-10, 16, 3], commercedouble=[0, 0, 1000],
    globalbldcommerce=[('BUILDING_OBSERVATORY', [0, 2])],
    slots=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 2),
    asset=12, flavors=[('FLAVOR_SCIENCE', 10)],
    props=[('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 3)],
    pedia=("George Ellery Hale founded Mount Wilson Observatory in 1904 with money from the Carnegie Institution, on a 1,742 metre summit "
           "in the San Gabriel Mountains above Pasadena, California, where the air is unusually steady. Its solar towers revealed in 1908 "
           "that sunspots are magnetic. The 60 inch reflector of 1908 and the 100 inch Hooker telescope of 1917 were each in turn the "
           "largest working telescope in the world, the Hooker for three decades. With them Harlow Shapley showed that the Sun lies far from the centre of the Milky "
           "Way; Edwin Hubble, in 1923, found a variable star in the Andromeda nebula that proved it a separate galaxy; and in 1929 Hubble, "
           "using spectra taken by Milton Humason, found that distant galaxies recede faster the farther away they are - the first evidence "
           "of an expanding universe. The spreading lights of Los Angeles later ended its deep-sky work, though the observatory still "
           "operates."),
    strategy=("A strong source of research and scientist slots that also adds research to every Observatory you own. It needs an "
              "Observatory and a mountain peak near the city, and it stops working if pollution blackens the city's skies."),
))

B.append(dict(
    id='BRETTON_WOODS', cls='WW', name='Bretton Woods', tech='TECH_APPLIED_ECONOMICS', cost=6480,
    advisor='ECONOMY', sound='AS2D_BUILD_BANK', costmods=(1, 0, 1, 2),
    pop=7, incity=['BUILDING_HOTEL'], amount=[('BUILDING_BANK', 4)],
    commerce=[8],
    slots=[('SPECIALIST_MERCHANT', 2)], gp=('UNIT_MERCHANT', 2),
    globalroutes=1,
    asset=15, flavors=[('FLAVOR_GOLD', 10)],
    pedia=("For three weeks in July 1944, with the war still being fought, 730 delegates from 44 Allied nations met at the Mount "
           "Washington Hotel in Bretton Woods, New Hampshire, to design the post-war economic order. Guided chiefly by Harry Dexter White "
           "of the United States Treasury and the British economist John Maynard Keynes, the conference agreed to found the International "
           "Monetary Fund and the International Bank for Reconstruction and Development, the core of today's World Bank. Member currencies "
           "were tied to the United States dollar at rates that could move only within narrow limits, and the dollar itself was convertible "
           "into gold at 35 dollars an ounce. The aim was to prevent the competitive devaluations and trade barriers that had deepened the "
           "Great Depression. The system of fixed rates lasted until August 1971, when President Nixon suspended the dollar's convertibility "
           "into gold."),
    strategy=("Every one of your cities gains an extra trade route, and the host city earns gold and room for merchants. Build it in a "
              "city with a Hotel once you own enough Banks; the more cities you have, the more it is worth."),
))

B.append(dict(
    id='HABER_BOSCH_WORKS', cls='WW', name='Haber-Bosch Works', tech='TECH_AGRICHEMICALS', cost=6480,
    advisor='GROWTH', sound='AS2D_BUILD_FACTORY', costmods=(3, 0, 2, 2),
    pop=7, power=1, bonus='BONUS_HYDROGEN', incity=['BUILDING_FACTORY'],
    orbuild=['BUILDING_FERTILIZER_PLANT', 'BUILDING_MATERIALS_CONGLOMERATE'],
    health=-2,
    globalyieldmod=[5],
    gp=('UNIT_SCIENTIST', 2),
    asset=10, flavors=[('FLAVOR_GROWTH', 10), ('FLAVOR_PRODUCTION', 3)],
    static=[('PROPERTY_FLAMMABILITY', 15)],
    props=[('PROPERTY_AIR_POLLUTION', 10), ('PROPERTY_WATER_POLLUTION', 15)],
    pedia=("In 1909 the chemist Fritz Haber, at Karlsruhe, showed that nitrogen from the air and hydrogen could be combined into ammonia "
           "under high pressure. The firm BASF bought the process and its engineer Carl Bosch turned a laboratory apparatus into heavy "
           "industry, devising steel reactors able to withstand some 200 atmospheres at about 500 degrees Celsius, while Alwin Mittasch "
           "found a cheap iron catalyst. The first works opened at Oppau, near Ludwigshafen, in 1913, followed in 1917 by the vast Leuna "
           "plant. Synthetic ammonia freed farming from its dependence on Chilean nitrate and guano, but it also supplied the explosives "
           "that kept Germany fighting through the Allied blockade. Haber received the Nobel Prize for 1918 and Bosch shared that of 1931. "
           "Fertiliser made by the process is now estimated to feed nearly half of humanity."),
    strategy=("Raises food output in every one of your cities, at the price of pollution, fire risk and poorer health in the city that "
              "hosts it. Build it in a powered industrial city with a Fertilizer Plant as soon as your empire is large enough to profit."),
))

B.append(dict(
    id='CHAIN_HOME', cls='WW', name='Chain Home', tech='TECH_RADAR', cost=7080,
    advisor='MILITARY', sound='AS2D_BUILD_RADAR_TOWER_STATION', costmods=(3, 1, 2, 2),
    water=1, minarea=10, power=1, bonus='BONUS_STEEL_WARES', incity=['BUILDING_RADAR_STATION'],
    gp=('UNIT_GREAT_ENGINEER', 2),
    freebuilding='BUILDING_RADAR_STATION',
    asset=10, powerval=8, flavors=[('FLAVOR_MILITARY', 10)],
    pedia=("In February 1935 Robert Watson-Watt and Arnold Wilkins showed, near Daventry, that radio waves reflected from a bomber could "
           "be detected, and the Air Ministry soon began to build a chain of radio direction finding stations along the British coast. "
           "By the summer of 1940 some twenty Chain Home stations, each with steel transmitter masts 110 metres high and wooden receiver "
           "towers, looked out over the sea from the Isle of Wight to the Orkneys and could see formations assembling more than 150 "
           "kilometres away. Their plots, read largely by women of the auxiliary air force, were passed by telephone to a filter room and "
           "on to the fighter sectors, so that the outnumbered squadrons of Fighter Command could be sent to meet each raid instead of "
           "flying wasteful patrols. It was the first radar air defence system, and decisive in the Battle of Britain."),
    strategy=("Places a free Radar Station in every one of your cities, blunting enemy air raids across the whole empire. Build it in a "
              "powered coastal city that already has a Radar Station, before your rivals field bombers in strength."),
))

B.append(dict(
    id='ARECIBO', cls='WW', name='Arecibo Observatory', tech='TECH_RADIO_ASTRONOMY', cost=7680,
    advisor='SCIENCE', sound='AS2D_BUILD_OBSERVATORY', costmods=(3, 0, 2, 2),
    pop=7, power=1, bonus='BONUS_ALUMINUM_WARES', orterrain=['TERRAIN_HILL', 'TERRAIN_PEAK'], incity=['BUILDING_LABORATORY'],
    commerce=[0, 12],
    techcommerce=[('TECH_PLANETARY_EXPLORATION', [0, 800]), ('TECH_EXOPLANET_DISCOVERY', [0, 800]), ('TECH_ASTEROID_BELT_PROBES', [0, 800])],
    slots=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 2),
    asset=12, flavors=[('FLAVOR_SCIENCE', 10)],
    props=[('PROPERTY_EDUCATION', 8), ('PROPERTY_TOURISM', 3)],
    pedia=("Conceived by William Gordon of Cornell University to study the upper atmosphere, the Arecibo telescope in Puerto Rico was "
           "completed in 1963. Its fixed spherical reflector, 305 metres across and lined with tens of thousands of aluminium panels, "
           "filled a natural limestone sinkhole, while a 900 ton instrument platform hung on cables from three towers high above it. For "
           "53 years it was the largest single dish on Earth, and its powerful radar made it unique. Arecibo measured the true rotation of "
           "Mercury, mapped the surface of Venus and the shapes of passing asteroids, and found the first binary pulsar, whose slowly "
           "shrinking orbit gave the first evidence of gravitational waves and won a Nobel Prize. In 1992 it revealed the first planets "
           "known beyond the Solar System, circling a pulsar. After two cables failed, the platform fell into the dish on 1 December 2020."),
    strategy=("A research wonder that grows stronger as you discover planetary exploration, exoplanets and asteroid probes, with extra "
              "room for scientists. Build it in a powered hill city that already has a Laboratory."),
))

B.append(dict(
    id='VEHICLE_ASSEMBLY_BUILDING', cls='WW', name='Vehicle Assembly Building', tech='TECH_LUNAR_EXPLORATION', cost=9630,
    advisor='SCIENCE', sound='AS2D_BUILD_DEEP_SPACE_RESEARCH', costmods=(3, 0, 2, 2),
    power=1, bonus='BONUS_STEEL_WARES', incity=['BUILDING_EFFECT_LAUNCH_SITE'],
    commerce=[0, 6, 4],
    slots=[('SPECIALIST_ENGINEER', 3)], gp=('UNIT_GREAT_ENGINEER', 2),
    unitprod=[('UNIT_SATELLITE', 10), ('UNIT_LUNAR_ROVER', 10), ('UNIT_SPACE_SHUTTLE', 10), ('UNIT_PLANET_PROBE', 10),
              ('UNIT_SOLARSAIL_WORKER', 10)],
    spaceprod=25,
    asset=15, flavors=[('FLAVOR_SCIENCE', 8), ('FLAVOR_PRODUCTION', 8)],
    props=[('PROPERTY_TOURISM', 6)],
    pedia=("The Vehicle Assembly Building at the Kennedy Space Center on Merritt Island, Florida, was built between 1963 and 1966 so "
           "that the Saturn V Moon rocket could be put together upright and under cover. At 160 metres high, 218 long and 158 wide it "
           "encloses some 3.7 million cubic metres, and it remains one of the most voluminous buildings ever raised. Each of its four "
           "high bays opens through a door 139 metres tall that takes about three quarters of an hour to raise. Rockets were stacked "
           "inside on mobile launch platforms, then carried five and a half kilometres or more to the pads of Launch Complex 39 by "
           "tracked crawler-transporters moving at less than walking pace. The first Saturn V to fly rolled out in August 1967. The hall "
           "later served all 135 Space Shuttle missions and now assembles the Space Launch System."),
    strategy=("Speeds the building of satellites, rovers, shuttles, probes and spaceship parts in its city and makes room for more "
              "engineers. Build it in the powered city where your space programme launches; it needs a Launch Site, which the National "
              "Aerospace Agency provides."),
))

B.append(dict(
    id='HOMEBREW_COMPUTER_CLUB', cls='WW', name='Homebrew Computer Club', tech='TECH_PERSONAL_COMPUTERS', cost=8460,
    advisor='SCIENCE', sound='AS2D_BUILD_COMPUTER_NETWORK', costmods=(0, 0, 0, 2),
    pop=7, power=1, bonus='BONUS_MICROCHIPS', orbuild=['BUILDING_ELECTRONICS_STORE', 'BUILDING_HYPERMARKET'],
    commerce=[5, 10],
    freespec=[('SPECIALIST_ENGINEER', 1)], gp=('UNIT_GREAT_ENGINEER', 2),
    freebonus=[('BONUS_COMPUTERS', 1)],
    asset=10, flavors=[('FLAVOR_SCIENCE', 10), ('FLAVOR_GOLD', 4)],
    props=[('PROPERTY_EDUCATION', 5)],
    pedia=("On 5 March 1975 about thirty electronics enthusiasts gathered in Gordon French's garage in Menlo Park, California, to look at "
           "an Altair 8800, one of the first microcomputer kits. French and Fred Moore had called the meeting so that hobbyists could trade "
           "parts, circuits and advice, and the Homebrew Computer Club was born. It soon outgrew the garage and met in an auditorium at the "
           "Stanford Linear Accelerator Center, where Lee Felsenstein kept order with a pointer. Steve Wozniak, who was at the first "
           "meeting, went home and designed the computer that became the Apple I, and he and Steve Jobs showed it to the club in 1976. "
           "Other members founded Processor Technology, Cromemco and Osborne Computer. The club's free exchange of software provoked Bill "
           "Gates's angry Open Letter to Hobbyists. It met until 1986, having helped to launch the personal computer industry."),
    strategy=("Supplies the Computers resource and gives gold, research and a free engineer in its city. Build it as soon as you have "
              "microchips, to open up everything that needs computers and to gather Great Engineer points."),
))

B.append(dict(
    id='GUIDE_MICHELIN', cls='WW', name='Guide Michelin', tech='TECH_GASTRONOMY', cost=8070,
    advisor='CULTURE', sound='AS2D_BUILD_HOTEL', costmods=(0, 1, 0, 1),
    pop=7, bonus='BONUS_TIRES', orbuild=['BUILDING_CITY_BISTRO', 'BUILDING_UNIVERSAL_RESTAURANT'],
    commerce=[0, 0, 6],
    globalbldcommerce=[('BUILDING_CITY_BISTRO', [2]), ('BUILDING_UNIVERSAL_RESTAURANT', [2]), ('BUILDING_HOTEL', [2])],
    bldhappy=[('BUILDING_CITY_BISTRO', 1), ('BUILDING_UNIVERSAL_RESTAURANT', 1)],
    gp=('UNIT_MERCHANT', 2),
    asset=10, flavors=[('FLAVOR_CULTURE', 6), ('FLAVOR_GOLD', 6), ('FLAVOR_GROWTH', 4)],
    props=[('PROPERTY_TOURISM', 8)],
    pedia=("In 1900 the brothers Andre and Edouard Michelin, tyre makers of Clermont-Ferrand, printed nearly 35,000 copies of a pocket "
           "guide and gave it away to French motorists. At a time when France had only a few thousand cars, it listed fuel sellers, "
           "mechanics, hotels and maps, in the hope that people would drive more and wear out more tyres. From 1920 the guide was sold "
           "rather than given away, and it began to recommend restaurants. Stars for fine cooking appeared in 1926, and by 1936 the three "
           "ranks had their lasting definitions: one star for a very good restaurant, two for cooking worth a detour, three for cooking "
           "worth a special journey. The judgements are made by anonymous inspectors who always pay for their meals. Chefs have built and "
           "lost reputations on a star, and the red guides now cover cities on several continents."),
    strategy=("Makes every City Bistro and Universal Restaurant you own a source of happiness and extra gold, adds gold to your Hotels "
              "and draws tourists to its home city. Best for a large empire that already has restaurants and hotels in most cities."),
))

# =============================================================================================== ORDINARY BUILDINGS
B.append(dict(
    id='SEAPLANE_BASE', cls='REG', name='Seaplane Base', tech='TECH_NAVAL_FLIGHT', cost=990,
    advisor='MILITARY', sound='AS2D_BUILD_AIRFIELD', costmods=(2, 1, 1, 1),
    water=1, bonus='BONUS_AIRCRAFT',
    orbuild=['BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT', 'BUILDING_OCEAN_ADMINISTRATION'],
    obsolete='TECH_HYPERSONIC_FLIGHT',
    unitprod=[('UNIT_SEAPLANE', 10)],
    airbomb=2, aircap=2,
    asset=3, powerval=2, flavors=[('FLAVOR_MILITARY', 10)],
    pedia=("Before long concrete runways were common, the easiest airfield to find was a stretch of sheltered water. Henri Fabre made the "
           "first take-off from water in 1910, and by the First World War navies were building seaplane stations, with slipways, hangars "
           "and cranes, to send patrols out against submarines. Between the wars the flying boat became the long-distance airliner: Pan "
           "American's China Clipper crossed the Pacific by way of island bases in 1935, and Imperial Airways flew its Empire boats from "
           "Southampton Water to Africa, India and Australia. In the Second World War Catalinas and Sunderlands ranged far over the oceans "
           "from such bases to hunt U-boats and rescue airmen. The thousands of runways laid during that war made the land plane supreme, "
           "and most seaplane bases closed within a decade or two."),
    strategy=("Lets a coastal city hold more air units and builds seaplanes faster. Useful in ports that have no airport yet; it becomes "
              "obsolete with Hypersonic Flight."),
))

B.append(dict(
    id='AIRSHIP_MOORING_MAST', cls='REG', name='Airship Mooring Mast', tech='TECH_ZEPPELINS', cost=990,
    advisor='ECONOMY', sound='AS2D_BUILD_EARLY_AIRPORT', costmods=(1, 1, 1, 1),
    bonus='BONUS_STEEL_WARES', orbonus=['BONUS_HYDROGEN'],
    obsolete='TECH_HYPERSONIC_FLIGHT',
    unitprod=[('UNIT_AIRSHIP', 10)],
    routemod=5,
    asset=2, flavors=[('FLAVOR_GOLD', 8), ('FLAVOR_MILITARY', 3)],
    pedia=("An airship as long as an ocean liner is hard to handle on the ground: walking one into its shed could take several hundred "
           "men and was impossible in a crosswind. The mooring mast, developed in Britain at Pulham after the First World War, solved the "
           "problem by holding the ship by its nose so that it could swing freely with the wind while passengers, fuel, gas and water went "
           "aboard through the bow. The mast at Cardington, completed in 1926, stood some sixty metres high and had a lift for passengers, "
           "and others were raised at Montreal, Ismailia and Karachi for the planned imperial airship routes. The United States Navy even "
           "fitted one to a ship. The spire of the Empire State Building, opened in 1931, was promoted as a mast for transatlantic "
           "airships, but the winds around it made the idea unworkable."),
    strategy=("A cheap way to add a little to the city's trade route income and to build airships faster. It becomes obsolete with "
              "Hypersonic Flight."),
))

B.append(dict(
    id='SUBMARINE_PEN', cls='REG', name='Submarine Pen', tech='TECH_SUBMARINE_WARFARE', cost=1030,
    advisor='MILITARY', sound='AS2D_BUILD_DRYDOCK', costmods=(3, 0, 2, 1),
    water=1, bonus='BONUS_CEMENT', orbonus=['BONUS_STEEL_WARES'], orbuild=['BUILDING_DRYDOCK', 'BUILDING_NAVAL_YARD'],
    combatxp=[('UNITCOMBAT_SUBMARINE', 2)],
    airbomb=3, airmod=-10,
    asset=2, powerval=4, flavors=[('FLAVOR_MILITARY', 10)], conquest=75,
    pedia=("A submarine is at its most vulnerable in harbour, lying on the surface while her crew rests and dockyard hands repair her. In "
           "the Second World War Germany answered the threat from the air by building concrete shelters over the berths of its U-boats at "
           "Brest, Lorient, Saint-Nazaire, La Pallice and Bordeaux on the French Atlantic coast, at Bergen and Trondheim in Norway, and at "
           "Hamburg and Kiel. Each pen was a covered dock, wet or dry, closed by armoured doors and roofed with reinforced concrete from "
           "three and a half to seven metres thick, with workshops, stores, power plant and barracks under the same roof. Ordinary bombs "
           "barely chipped them; only the five and ten tonne Tallboy and Grand Slam bombs of 1944 and 1945 could break through. During the "
           "Cold War the Soviet Union tunnelled a submarine base into a hillside at Balaklava in Crimea."),
    strategy=("Submarines built in the city start with extra experience, and the bombproof pens reduce the damage air raids do to the "
              "city. Build it in the dockyard ports that will supply your submarine fleet."),
))

B.append(dict(
    id='HYDROPHONE_STATION', cls='REG', name='Hydrophone Station', tech='TECH_SONAR', cost=1130,
    advisor='MILITARY', sound='AS2D_BUILD_RADAR_TOWER_STATION', costmods=(1, 1, 2, 2),
    water=1, power=1, orbonus=['BONUS_COPPER_WIRES', 'BONUS_FIBER_OPTIC_CABLES'], incity=['BUILDING_HARBORMASTERS_OFFICE'],
    commerce=[-2, 0, 0, 3],
    airbomb=2, espdef=4,
    asset=2, powerval=2, flavors=[('FLAVOR_ESPIONAGE', 8), ('FLAVOR_MILITARY', 5)], conquest=33,
    pedia=("The hydrophone, an underwater microphone, was the first practical answer to the submarine. From 1915 the British Admiralty ran "
           "an experimental station at Hawkcraig on the Firth of Forth, and soon lines of hydrophones lay on the seabed across harbour "
           "mouths and straits, wired to huts ashore where listeners with headphones waited for the beat of a propeller. The physicist "
           "Ernest Rutherford was among the scientists who worked on the problem. A shore station could tell that a vessel was passing "
           "and, by comparing several microphones, roughly where; if it was in a controlled minefield, the mines could then be fired from "
           "the shore. Listening was later joined by active echo-ranging, called ASDIC or sonar, and by magnetic indicator loops, but "
           "passive arrays remained the quietest sentries of a naval port and grew, in the Cold War, into ocean-wide surveillance "
           "networks."),
    strategy=("Adds a little espionage and makes the city harder for enemy spies to work in, at a small cost in gold. Build one in each "
              "coastal city if you plan to construct the SOSUS Listening Network, which needs several and improves them all."),
))

B.append(dict(
    id='TABULATING_BUREAU', cls='REG', name='Tabulating Bureau', tech='TECH_EARLY_COMPUTING', cost=1130,
    advisor='ECONOMY', costmods=(1, 1, 1, 2),
    power=1, bonus='BONUS_PUNCH_CARDS', incity=['BUILDING_MODERN_OFFICES'],
    obsolete='TECH_DIGITIZATION',
    commerce=[0, 2],
    maint=-5,
    asset=3, flavors=[('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 3)],
    pedia=("Herman Hollerith's electric tabulating machines, which read holes punched in cards, counted the United States census of 1890 "
           "in a fraction of the time the previous count had taken by hand. His company, founded in 1896, became part of the firm renamed "
           "International Business Machines in 1924. In the following decades census offices, tax and pension administrations, railways, "
           "insurers and manufacturers all set up tabulating departments, where key-punch operators - most of them women - transferred "
           "records to cards, and sorters and tabulators processed them at hundreds of cards a minute. Smaller firms rented time from "
           "service bureaus. When the United States began its Social Security scheme in 1936, the records of 26 million workers were kept "
           "this way. Punched card accounting was the data processing industry before the electronic computer, and it bequeathed to the "
           "computer its cards, its codes and many of its customers."),
    strategy=("Lowers the city's maintenance costs and adds a little research. It needs punch cards, Modern Offices and electric power, "
              "and pays best in large, costly cities until Digitization makes it obsolete."),
))


# ----------------------------------------------------------------------------------------------- write
def main():
    for d in (os.path.dirname(BFILE), os.path.dirname(TFILE)):
        if not os.path.isdir(d):
            os.makedirs(d)
    x = "<?xml version='1.0' encoding='UTF-8'?>\n"
    x += "<!-- Horizons module, batch HT: Atomic era (tech columns 72-84) - 5 ordinary buildings, then 14 World Wonders -->\n"
    x += '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">\n'
    x += '\t<BuildingInfos>\n'
    # ordinary buildings first: two of the wonders name them as prerequisites
    for b in sorted(B, key=lambda q: 0 if q['cls'] == 'REG' else 1):
        x += entry(b)
    x += '\t</BuildingInfos>\n</Civ4BuildingInfos>\n'
    x.encode('ascii')
    io.open(BFILE, 'w', encoding='ascii', newline='\n').write(x)

    t = "<?xml version='1.0' encoding='UTF-8'?>\n"
    t += ('<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">\n')
    bad = 0
    for b in B:
        key = 'TXT_KEY_BUILDING_HZ_' + b['id']
        for suffix, val in (('', b['name']), ('_PEDIA', b['pedia']), ('_STRATEGY', b['strategy'])):
            val = re.sub(r'\s+', ' ', val).strip()
            for ch in '%<>&[]':
                if ch in val:
                    print('BAD CHAR %r in %s%s' % (ch, key, suffix))
                    bad += 1
            t += '\t<TEXT>\n\t\t<Tag>%s%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n' % (key, suffix, val)
        n = len(b['pedia'].split())
        ns = len(re.findall(r'[.!?](?:\s|$)', b['strategy']))
        flag = '' if 90 <= n <= 160 else '   <-- PEDIA LENGTH'
        if ns > 2:
            flag += '   <-- STRATEGY SENTENCES %d' % ns
        if re.search(r'\d', b['strategy']):
            flag += '   <-- DIGIT IN STRATEGY'
        print('%-28s %s x%s  pedia %3d words, strategy %2d words%s' % (b['id'], b['cls'], b['cost'], n, len(b['strategy'].split()), flag))
    t += '</Civ4GameText>\n'
    t.encode('ascii')
    io.open(TFILE, 'w', encoding='ascii', newline='\n').write(t)
    print('wrote %d buildings; text problems: %d' % (len(B), bad))


main()
