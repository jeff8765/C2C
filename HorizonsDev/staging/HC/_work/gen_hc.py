# -*- coding: ascii -*-
"""Generator for the Horizons HC batch (Classical + Medieval): 22 World Wonders and 4 ordinary buildings.

    python gen_hc.py        writes the two staged XML files next to this folder and prints a self-check

The data below is the single source of truth; the XML files are regenerated from it.
"""
import os, re, sys, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # ...\staging\HC
S = os.path.abspath(os.path.join(ROOT, '..', '..'))
OUT_B = os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_HC_CIV4BuildingInfos.xml')
OUT_T = os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_HC_CIV4GameText.xml')


# ------------------------------------------------------------------ tiny XML node helpers
def leaf(tag, val):
    return (tag, str(val))


def node(tag, *children):
    return (tag, list(children))


def lst(tag, child, values):
    return node(tag, *[leaf(child, v) for v in values])


def commerce(tag, *vals):          # gold, research, culture, espionage
    return lst(tag, 'iCommerce', vals)


def yields(tag, *vals):            # food, production, commerce
    return lst(tag, 'iYield', vals)


def buildings(tag, *types):
    return lst(tag, 'BuildingType', ['BUILDING_' + t for t in types])


def bonuses(*types):               # OR list
    return lst('PrereqBonuses', 'Bonus', ['BONUS_' + t for t in types])


def terrains(*types):
    return node('PrereqOrTerrain', *[node('PrereqTerrain', leaf('TerrainType', 'TERRAIN_' + t), leaf('bPrereqTerrain', 1)) for t in types])


def amount(*pairs):
    return node('PrereqAmountBuildings', *[node('PrereqBuilding', leaf('BuildingType', 'BUILDING_' + b), leaf('iNumBuildingNeeded', n)) for b, n in pairs])


def bonus_prod(*pairs):
    return node('BonusProductionModifiers', *[node('BonusProductionModifier', leaf('BonusType', 'BONUS_' + b), leaf('iProductonModifier', n)) for b, n in pairs])


def slots(*pairs):
    return node('SpecialistCounts', *[node('SpecialistCount', leaf('SpecialistType', 'SPECIALIST_' + s), leaf('iSpecialistCount', n)) for s, n in pairs])


def free_specialists(*pairs):
    return node('FreeSpecialistCounts', *[node('FreeSpecialistCount', leaf('SpecialistType', 'SPECIALIST_' + s), leaf('iFreeSpecialistCount', n)) for s, n in pairs])


def great_people(unit, rate):
    return [leaf('GreatPeopleUnitType', 'UNIT_' + unit), leaf('iGreatPeopleRateChange', rate)]


def combat_xp(*pairs):
    return node('UnitCombatFreeExperiences', *[node('UnitCombatFreeExperience', leaf('UnitCombatType', 'UNITCOMBAT_' + c), leaf('iExperience', n)) for c, n in pairs])


def domain_xp(*pairs):
    return node('DomainFreeExperiences', *[node('DomainFreeExperience', leaf('DomainType', 'DOMAIN_' + d), leaf('iExperience', n)) for d, n in pairs])


def combat_prod(*pairs):
    return node('UnitCombatProdModifiers', *[node('UnitCombatProdModifier', leaf('UnitCombatProd', 'UNITCOMBAT_' + c), leaf('iUnitCombatProdModifier', n)) for c, n in pairs])


def global_building_commerce(*pairs):
    return node('GlobalBuildingExtraCommerces', *[node('BuildingExtraCommerce', leaf('BuildingType', 'BUILDING_' + b), commerce('CommerceChanges', *vals)) for b, vals in pairs])


def building_happiness(*pairs):
    return node('BuildingHappinessChanges', *[node('BuildingHappinessChange', leaf('BuildingType', 'BUILDING_' + b), leaf('iHappinessChange', n)) for b, n in pairs])


def flavors(*pairs):
    return node('Flavors', *[node('Flavor', leaf('FlavorType', 'FLAVOR_' + f), leaf('iFlavor', n)) for f, n in pairs])


def properties(*pairs):            # per-turn property sources
    return node('PropertyManipulators', *[node('PropertySource', leaf('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                               leaf('PropertyType', 'PROPERTY_' + p), leaf('iAmountPerTurn', n)) for p, n in pairs])


def culture(n):                    # wonder culture that doubles after 1000 years, as the core wonders do
    return [commerce('CommerceChanges', 0, 0, n), commerce('CommerceChangeDoubleTimes', 0, 0, 1000)]


def cost(icost, size, count, materials, complexity):
    return [leaf('iCost', icost), leaf('iCostSizeModifier', size), leaf('iCostCountModifier', count),
            leaf('iCostMaterialsModifier', materials), leaf('iCostComplexityModifier', complexity)]


def flat(items):
    out = []
    for i in items:
        if isinstance(i, list):
            out.extend(flat(i))
        elif i is not None:
            out.append(i)
    return out


def head(name, wonder, advisor, sound=None):
    t = 'BUILDING_HZ_' + name
    h = [leaf('Type', t)]
    if wonder:
        h.append(leaf('iMaxGlobalInstances', 1))
    h += [node('MapCategoryTypes', leaf('MapCategoryType', 'MAPCATEGORY_EARTH')),
          leaf('Description', 'TXT_KEY_' + t),
          leaf('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          leaf('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          leaf('Advisor', 'ADVISOR_' + advisor),
          leaf('ArtDefineTag', 'ART_DEF_' + t)]
    if wonder:
        h.append(leaf('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + name))
    if sound:
        h.append(leaf('ConstructSound', sound))
    h.append(leaf('fVisibilityPriority', 1))
    return h


def wonder_tail(team_share=False):
    t = [leaf('iConquestProb', 100), leaf('iHurryCostModifier', 100)]
    if team_share:
        t.append(leaf('bTeamShare', 1))
    t.append(leaf('bNukeImmune', 1))
    return t


# ------------------------------------------------------------------ the buildings
B = []          # (comment, [nodes])
T = {}          # text key -> English


def add(name, english, comment, nodes, pedia, strategy):
    t = 'BUILDING_HZ_' + name
    B.append((comment, flat(nodes)))
    T['TXT_KEY_' + t] = english
    T['TXT_KEY_' + t + '_PEDIA'] = ' '.join(pedia.split())
    T['TXT_KEY_' + t + '_STRATEGY'] = ' '.join(strategy.split())


# ============================== CLASSICAL WORLD WONDERS ==============================

add('EUCLIDS_ELEMENTS', "Euclid's Elements",
    'Classical WW: the textbook - research in every Mathematics Academy, scientists at home',
    [head('EUCLIDS_ELEMENTS', True, 'SCIENCE', 'AS2D_BUILD_LIBRARY'),
     leaf('PrereqTech', 'TECH_GEOMETRY'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqOrBuildings', 'MATHEMATICS_ACADEMY', 'MATHEMATICS_DEPARTMENT'),
     leaf('ObsoleteTech', 'TECH_ABSTRACT_MATHEMATICS'),
     cost(1350, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 4, 2),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     global_building_commerce(('MATHEMATICS_ACADEMY', (0, 2)), ('MATHEMATICS_DEPARTMENT', (0, 2))),
     slots(('SCIENTIST', 2)),
     great_people('SCIENTIST', 2),
     leaf('iAsset', 8),
     flavors(('SCIENCE', 10)),
     wonder_tail(),
     properties(('EDUCATION', 10))],
    """The Elements is a treatise in thirteen books compiled by the Greek mathematician Euclid at Alexandria around 300 BC.
    Drawing on earlier work by Eudoxus, Theaetetus and others, it builds plane and solid geometry and the theory of numbers
    from a short list of definitions, postulates and common notions, proving each proposition from those before it. Among
    its results are the Pythagorean theorem, the infinity of the prime numbers and the construction of the five regular
    solids. Translated into Arabic and then Latin, and first printed at Venice in 1482, it has gone through more than a
    thousand editions and served as the standard textbook of geometry for over two thousand years. Its method of rigorous
    deduction from stated axioms became the model for mathematical and scientific reasoning.""",
    """Euclid's Elements adds research to every Mathematics Academy in your empire and gives its home city room for
    Scientists and a source of Great Scientist points. Build it in a city that already has a Mathematics Academy, and
    spread academies through your other cities to make the most of it.""")

add('SPARTAN_SCYTALE', 'Spartan Scytale',
    'Classical WW: secure dispatches - espionage, espionage defence, better spies',
    [head('SPARTAN_SCYTALE', True, 'MILITARY', 'AS2D_BUILD_BARRACKS'),
     leaf('PrereqTech', 'TECH_CRYPTOGRAPHY'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqOrBuildings', 'BARRACKS', 'GARRISON', 'MILITARY_BASE'),
     leaf('ObsoleteTech', 'TECH_ENCRYPTION_MACHINES'),
     cost(1350, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 0, 2, 6),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     great_people('GREAT_SPY', 2),
     combat_xp(('SPY', 2)),
     leaf('iEspionageDefense', 20),
     leaf('iAsset', 6),
     leaf('iPower', 2),
     flavors(('ESPIONAGE', 10), ('MILITARY', 4)),
     wonder_tail()],
    """The scytale was a wooden staff used by the Spartans to carry official dispatches. According to Plutarch's Life of
    Lysander, the ephors kept one staff and gave an identical one to each departing commander. A long strip of leather or
    parchment was wound around the staff and the message written along its length. Unwound, the strip showed only
    disconnected letters, and it could be read again only by winding it around a staff of the same thickness. This makes
    the scytale one of the earliest described devices for a transposition cipher. The word appears in Greek poetry as
    early as the seventh century BC, and Plutarch tells how the ephors used such a dispatch to summon the admiral Lysander
    home. Some modern scholars doubt that it was a true cipher rather than a simple means of authenticating messages.""",
    """The Spartan Scytale generates espionage, shields its city against enemy spies and gives extra experience to spies
    trained there. Build it in a city with a Barracks if you expect a contest of intelligence with your neighbours.""")

add('HELEPOLIS', 'Helepolis of Rhodes',
    'Classical WW: the great siege tower - faster and better siege units in one city',
    [head('HELEPOLIS', True, 'MILITARY', 'AS2D_BUILD_SIEGE_WORKSHOP'),
     leaf('PrereqTech', 'TECH_ANCIENT_BALLISTICS'),
     leaf('iPrereqPopulation', 3),
     leaf('Bonus', 'BONUS_IRON_WARES'),
     buildings('PrereqInCityBuildings', 'SIEGE_WEAPONS_WORKSHOP'),
     leaf('ObsoleteTech', 'TECH_GUNPOWDER'),
     cost(1458, 3, 0, 2, 2),
     bonus_prod(('PRIME_TIMBER', 50)),
     great_people('GREAT_ENGINEER', 1),
     combat_xp(('SIEGE', 2)),
     combat_prod(('SIEGE', 25)),
     leaf('iAsset', 6),
     leaf('iPower', 6),
     flavors(('MILITARY', 10), ('PRODUCTION', 3)),
     wonder_tail()],
    """The Helepolis, or Taker of Cities, was the most famous siege tower of the ancient world and probably the largest. It was built by the engineer Epimachus of Athens for Demetrius Poliorcetes, who brought it against the island city of Rhodes in the siege of 305 to 304 BC.
    Ancient writers describe a tapering wooden tower some forty metres high, set on eight great wheels and moved by relays
    of thousands of men. Its three exposed sides were plated with iron against fire, and its nine storeys held catapults
    and bolt-throwers that fired through shuttered ports. The Rhodians damaged its armour and are said to have bogged it
    down by flooding the ground before their wall. Demetrius abandoned the siege, and the Rhodians sold the engines he
    left behind to pay for the Colossus that later stood at their harbour.""",
    """The Helepolis speeds the construction of siege units in its city and sends them out with extra experience. Build
    it in a city with a Siege Weapons Workshop and Iron Wares when you plan to break walled cities; it becomes obsolete
    with Gunpowder.""")

add('EXAMINATION_HALL', 'Imperial Examination Hall',
    'Classical WW: officials chosen on merit - empire-wide Great People rate, cheaper home city, education',
    [head('EXAMINATION_HALL', True, 'ECONOMY', 'AS2D_BUILD_COURTHOUSE'),
     leaf('PrereqTech', 'TECH_MERITOCRACY'),
     leaf('iPrereqPopulation', 3),
     amount(('LIBRARY', 3)),
     buildings('PrereqInCityBuildings', 'LIBRARY'),
     leaf('ObsoleteTech', 'TECH_COMPULSORY_EDUCATION'),
     cost(1458, 3, 0, 1, 1),
     culture(4),
     great_people('GREAT_STATESMAN', 2),
     leaf('iGlobalGreatPeopleRateModifier', 10),
     leaf('iMaintenanceModifier', -10),
     leaf('iAsset', 10),
     flavors(('GOLD', 6), ('SCIENCE', 6)),
     wonder_tail(team_share=True),
     properties(('EDUCATION', 15), ('TOURISM', 3))],
    """For some thirteen centuries the Chinese empire chose many of its officials by written examination. The system took
    shape under the Sui dynasty around AD 605, grew under the Tang and reached its mature form under the Song, when
    thousands of candidates competed for the highest degree, the jinshi. Examinations were held in walled compounds
    containing long rows of brick cells, in which each candidate was shut for days to write essays on the classics, on
    policy and on poetry. The Jiangnan Examination Hall at Nanjing, founded in 1168, eventually held more than twenty
    thousand cells. Papers were recopied by clerks and the names sealed so that examiners could not favour anyone. The
    examinations opened government to talent beyond the great families and bound the educated class to the state until
    they were abolished in 1905.""",
    """The Imperial Examination Hall raises the birth rate of Great People in all of your cities, lowers maintenance in
    its own city and spreads education there. It suits a growing empire that already has several Libraries and wants a
    steady supply of Great People.""")

add('ROYAL_ROAD', 'The Royal Road',
    'Classical WW: the Persian courier road - cheaper upkeep of a wide empire, a trade route',
    [head('ROYAL_ROAD', True, 'ECONOMY'),
     leaf('PrereqTech', 'TECH_MAIL'),
     leaf('iPrereqPopulation', 3),
     leaf('iCitiesPrereq', 4),
     bonuses('HORSE'),
     buildings('PrereqOrBuildings', 'TRAILS', 'ROADS', 'PAVED_ROADS'),
     leaf('ObsoleteTech', 'TECH_TELEGRAPH'),
     cost(1296, 3, 1, 1, 1),
     culture(2),
     great_people('MERCHANT', 2),
     leaf('iTradeRoutes', 1),
     leaf('iTradeRouteModifier', 25),
     leaf('iGlobalMaintenanceModifier', -5),
     leaf('iAsset', 8),
     flavors(('GOLD', 10)),
     wonder_tail(team_share=True)],
    """The Royal Road was the great highway of the Achaemenid Persian empire, organised by Darius I around 500 BC. It ran about 2,700 kilometres from Sardis, near the Aegean coast, to the royal capital at Susa. The Greek
    historian Herodotus counted 111 posting stations along it, each with fresh horses and riders, so that royal messages
    passed from hand to hand without stopping. A journey that took an ordinary traveller about three months could be
    covered by the king's couriers in little more than a week. Herodotus wrote that neither snow, rain, heat nor darkness
    kept these riders from completing their appointed course with all speed. The road carried troops, tribute and trade
    as well as dispatches, and it allowed a single court to govern provinces spread across thousands of kilometres.""",
    """The Royal Road lowers maintenance costs in every one of your cities and gives the city that holds it an extra
    trade route with richer trade. It rewards a sprawling empire, and its couriers need a supply of Horses.""")

add('PANTHEON', 'Pantheon of Rome',
    'Classical WW: the concrete dome - culture, a free Engineer, Great Engineer points',
    [head('PANTHEON', True, 'CULTURE'),
     leaf('PrereqTech', 'TECH_CONCRETE'),
     leaf('iPrereqPopulation', 3),
     leaf('Bonus', 'BONUS_CEMENT'),
     cost(1458, 3, 0, 2, 2),
     bonus_prod(('MARBLE', 50)),
     culture(8),
     free_specialists(('ENGINEER', 1)),
     great_people('GREAT_ENGINEER', 2),
     leaf('iAsset', 12),
     flavors(('CULTURE', 10), ('PRODUCTION', 5)),
     wonder_tail(),
     properties(('TOURISM', 6))],
    """The Pantheon in Rome was completed around AD 126 under the emperor Hadrian, on the site of an earlier building
    raised by Marcus Agrippa, whose name still stands on the porch. Behind a portico of sixteen granite columns lies a
    circular hall covered by a coffered dome about 43 metres across, exactly as wide as it is high. The dome is made of
    unreinforced concrete, mixed with lighter stone as it rises, and is open to the sky through a round oculus some eight to nine metres wide. No larger dome of its kind has ever been built. Converted to a church in 609, the building has
    been in continuous use for nineteen centuries, and its proportions were studied by Brunelleschi, Michelangelo and the
    architects of countless later domes.""",
    """The Pantheon of Rome provides strong culture, a free Engineer and Great Engineer points. Build it in a city that
    has Cement when you want to push its borders outward and prepare for later wonders.""")

add('SIGIRIYA', 'Sigiriya',
    'Classical WW: the Lion Rock - defence, culture and tourism for a hill city',
    [head('SIGIRIYA', True, 'CULTURE'),
     leaf('PrereqTech', 'TECH_POETRY'),
     leaf('iPrereqPopulation', 3),
     leaf('Bonus', 'BONUS_BRICKS'),
     terrains('HILL', 'PEAK'),
     cost(1680, 3, 0, 1, 2),
     culture(6),
     slots(('ARTIST', 2)),
     great_people('ARTIST', 2),
     leaf('iDefense', 50),
     leaf('iAsset', 10),
     leaf('iPower', 2),
     flavors(('CULTURE', 10), ('MILITARY', 4)),
     wonder_tail(),
     properties(('TOURISM', 8))],
    """Sigiriya, the Lion Rock, is a column of rock rising about 180 metres above the plains of central Sri Lanka. King
    Kashyapa I, who seized the throne around AD 477, built his palace on its flat summit and laid out a city with moats,
    ramparts and terraced water gardens at its foot. Visitors climbed past a polished wall and a gallery of painted
    female figures, then passed between the paws of a colossal brick lion to reach the final stair. After Kashyapa was
    defeated in 495 the site became a monastery, which lasted until about the fourteenth century. Over those centuries
    travellers scratched hundreds of verses on the Mirror Wall, among the oldest surviving poetry in the Sinhala
    language. Sigiriya was inscribed as a World Heritage Site in 1982.""",
    """Sigiriya strengthens the defence of its city while producing culture, attracting visitors and giving room for
    Artists. Build it in a city with hills or peaks near a contested border, where you want both safety and cultural
    pressure.""")

add('TOWER_OF_THE_WINDS', 'Tower of the Winds',
    'Classical WW: the Athenian clock and weather tower - free Weather Vanes in every city, research',
    [head('TOWER_OF_THE_WINDS', True, 'SCIENCE', 'AS2D_BUILD_OBSERVATORY'),
     leaf('PrereqTech', 'TECH_WEATHER_LORE'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqOrBuildings', 'SUNDIAL', 'WATERCLOCK', 'TOWNCLOCK'),
     cost(1620, 1, 0, 2, 2),
     bonus_prod(('MARBLE', 100)),
     commerce('CommerceChanges', 0, 4, 3),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     great_people('SCIENTIST', 2),
     leaf('FreeBuilding', 'BUILDING_WEATHER_VANES'),
     leaf('iAsset', 8),
     flavors(('SCIENCE', 8), ('GROWTH', 6)),
     wonder_tail(team_share=True),
     properties(('TOURISM', 3))],
    """The Tower of the Winds stands in the Roman Agora of Athens. It was designed by the astronomer Andronicus of
    Cyrrhus, probably in the first century BC, as a public timepiece and weather station. The octagonal tower of Pentelic
    marble is about twelve metres tall. Each of its eight faces looks toward a point of the compass and carries a relief
    of the wind that blows from that direction, from Boreas in the north to Zephyrus in the west. Sundials were engraved
    below the reliefs, a water clock fed from a spring on the Acropolis ran inside, and a bronze Triton on the roof
    turned to point at the prevailing wind. Merchants in the market could thus read the hour and judge the sailing
    weather at a glance. The tower survives almost complete.""",
    """The Tower of the Winds places free Weather Vanes in every one of your cities and adds research in its own. Build
    it in a city with a Sundial when you have many cities that would otherwise each have to build Weather Vanes.""")

add('DUJIANGYAN', 'Dujiangyan Irrigation System',
    'Classical WW: Li Bing\'s damless river works - food on river tiles, stored food, health',
    [head('DUJIANGYAN', True, 'GROWTH', 'AS2D_BUILD_AQUEDUCT'),
     leaf('PrereqTech', 'TECH_CANAL_SYSTEMS'),
     leaf('iPrereqPopulation', 3),
     leaf('bRiver', 1),
     buildings('PrereqInCityBuildings', 'IRRIGATION_CANALS'),
     cost(1512, 3, 1, 1, 2),
     leaf('iHealth', 1),
     yields('RiverPlotYieldChanges', 1),
     culture(2),
     great_people('GREAT_ENGINEER', 2),
     leaf('iFoodKept', 15),
     leaf('iAsset', 8),
     flavors(('GROWTH', 10)),
     wonder_tail(),
     properties(('TOURISM', 3))],
    """The Dujiangyan irrigation system was built on the Min River in Sichuan around 256 BC by Li Bing, governor of Shu
    for the state of Qin. Instead of a dam it uses the shape of the riverbed. An artificial levee called the Fish Mouth splits the river into an outer channel that carries floodwater away and an inner channel that feeds the fields. A low
    spillway, the Flying Sand Weir, returns surplus water and silt to the main stream, and a narrow cut through Mount
    Yulei, the Bottle-Neck Channel, admits a steady flow to the Chengdu Plain. Levees were built from bamboo baskets
    filled with stones. The works ended the plain's yearly floods and still irrigate more than 5,000 square kilometres of
    farmland. They were inscribed as a World Heritage Site in 2000.""",
    """The Dujiangyan Irrigation System adds food to the river tiles worked by its city, keeps part of the food store
    when the city grows and improves health. Build it in a riverside city with Irrigation Canals that you want to grow
    very large.""")

add('DERINKUYU', 'Derinkuyu Underground City',
    'Classical WW: the Cappadocian refuge - strong defence, bombard protection, calm in wartime',
    [head('DERINKUYU', True, 'MILITARY', 'AS2D_BUILD_WALLS'),
     leaf('PrereqTech', 'TECH_SIEGE_WARFARE'),
     leaf('iPrereqPopulation', 3),
     terrains('HILL', 'PEAK'),
     buildings('PrereqInCityBuildings', 'CELLAR'),
     leaf('ObsoleteTech', 'TECH_RIFLING'),
     cost(1512, 3, 0, 0, 2),
     leaf('iDefense', 75),
     leaf('iBombardDefense', 25),
     leaf('iWarWearinessModifier', -25),
     leaf('iAsset', 6),
     leaf('iPower', 6),
     flavors(('MILITARY', 10)),
     wonder_tail()],
    """Derinkuyu is the deepest of the underground cities cut into the soft volcanic rock of Cappadocia in central
    Anatolia. Its first chambers may have been dug by the Phrygians in the eighth or seventh century BC, and it was
    greatly enlarged in Byzantine times, when the people of the region needed refuge from repeated raids. The city
    descends about 85 metres through many levels of stables, cellars, kitchens, wells, wine presses and meeting halls,
    supplied with air by deep shafts. Each level could be sealed from the inside by rolling a great stone disc across the
    passage. As many as 20,000 people with their animals and stores are thought to have been able to shelter there.
    Abandoned in 1923, the city was found again in 1963 when a resident broke through a wall of his house.""",
    """Derinkuyu makes its city very hard to storm or bombard and keeps its people calm in wartime. Build it in a city
    with hills or peaks on a dangerous frontier; it becomes obsolete with Rifling.""")

add('BATHS_OF_CARACALLA', 'Baths of Caracalla',
    'Classical WW: the imperial thermae - health and happiness, happier Bath Houses everywhere',
    [head('BATHS_OF_CARACALLA', True, 'GROWTH', 'AS2D_BUILD_BATH_HOUSE'),
     leaf('PrereqTech', 'TECH_SANITATION'),
     leaf('iPrereqPopulation', 7),
     buildings('PrereqInCityBuildings', 'BATH_HOUSE'),
     leaf('ObsoleteTech', 'TECH_MODERN_SANITATION'),
     cost(1620, 3, 0, 2, 2),
     bonus_prod(('MARBLE', 50), ('CEMENT', 50)),
     leaf('iHealth', 2),
     leaf('iHappiness', 1),
     culture(4),
     building_happiness(('BATH_HOUSE', 1)),
     great_people('ARTIST', 2),
     leaf('iAsset', 10),
     flavors(('GROWTH', 10), ('CULTURE', 4)),
     wonder_tail(team_share=True),
     properties(('TOURISM', 4))],
    """The Baths of Caracalla were the second largest public baths of ancient Rome, opened around AD 216 in the reign of
    the emperor whose name they bear. The complex covered about 25 hectares. Its central block held a cold hall with
    soaring cross vaults, a warm room, a domed hot room and an open-air swimming pool, flanked by exercise courts, while the outer precinct contained gardens, shops and Greek and Latin libraries. A branch aqueduct supplied the
    water, and furnaces beneath the floors heated the rooms through hollow walls. Some 1,600 people could bathe at one time, and admission was free. The baths remained in use until 537, when besieging Goths cut the aqueducts
    of Rome. Their vast halls later inspired the designers of great railway stations.""",
    """The Baths of Caracalla bring health and happiness to their city and make every Bath House in your empire a source
    of happiness. Build them in a large city once Bath Houses are common in your lands.""")

# ============================== CLASSICAL ORDINARY BUILDINGS ==============================

add('GEOMETERS_COURT', "Geometer's Court",
    'Classical ordinary: a little research and education',
    [head('GEOMETERS_COURT', False, 'SCIENCE'),
     leaf('PrereqTech', 'TECH_GEOMETRY'),
     buildings('PrereqOrBuildings', 'SCHOOL_OF_SCRIBES', 'LIBRARY'),
     leaf('ObsoleteTech', 'TECH_COMPULSORY_EDUCATION'),
     cost(225, 1, 1, 0, 1),
     commerce('CommerceChanges', 0, 2),
     leaf('iAsset', 2),
     flavors(('SCIENCE', 8)),
     leaf('iHurryCostModifier', 100),
     properties(('EDUCATION', 3))],
    """Practical geometry began with the measuring of land. Egyptian surveyors, whom the Greeks called rope-stretchers,
    used knotted cords to restore field boundaries after each Nile flood and to set out the foundations of temples. Greek
    teachers turned these rules into a subject of proof, drawing their figures with a stick in a tray of sand or dust and
    working with only a straightedge and compass. A gnomon, an upright rod casting a shadow, let them find the height of
    the sun, the length of the year and the latitude of a place. By the Classical age geometers were employed to plan
    streets, tunnels and aqueducts, to divide estates and to settle boundary disputes. Their teaching needed no more than
    a shaded courtyard, a sand tray and a few instruments.""",
    """The Geometer's Court gives a small, cheap boost to research and education. Build it in cities that already have a
    School of Scribes or a Library.""")

add('CIPHER_OFFICE', 'Cipher Office',
    'Classical ordinary: a little espionage and espionage defence for a small upkeep',
    [head('CIPHER_OFFICE', False, 'MILITARY'),
     leaf('PrereqTech', 'TECH_CRYPTOGRAPHY'),
     bonuses('TABLETS', 'SCROLLS', 'PAPER', 'BOOKS'),
     leaf('ObsoleteTech', 'TECH_ENCRYPTION_MACHINES'),
     cost(225, 1, 1, 1, 2),
     commerce('CommerceChanges', -1, 0, 0, 3),
     leaf('iEspionageDefense', 3),
     leaf('iAsset', 2),
     flavors(('ESPIONAGE', 8)),
     leaf('iHurryCostModifier', 100)],
    """Rulers and generals have always needed to send orders that an enemy could not read. In the fourth century BC the
    Greek writer Aeneas Tacticus listed ways of hiding messages, and the historian Polybius described a grid that turned
    each letter into a pair of numbers. Julius Caesar wrote to his officers in a cipher that shifted every letter three
    places along the alphabet, and ancient Indian texts count secret writing among the skills of a courtier. By the ninth
    century the Arab scholar al-Kindi had shown how such ciphers could be broken by counting how often each letter
    appears. Courts therefore kept trusted clerks to encipher outgoing letters, seal them and decipher replies, an office
    that grew into the cipher bureaus of later states.""",
    """The Cipher Office produces a little espionage and makes its city harder for enemy spies to work in, at a small
    cost in gold. Build it in your capital and in other cities that enemy agents are likely to target.""")

add('BALLISTA_RANGE', 'Ballista Range',
    'Classical ordinary: experience for siege units',
    [head('BALLISTA_RANGE', False, 'MILITARY', 'AS2D_BUILD_BARRACKS'),
     leaf('PrereqTech', 'TECH_ANCIENT_BALLISTICS'),
     buildings('PrereqInCityBuildings', 'SIEGE_WEAPONS_WORKSHOP'),
     leaf('ObsoleteTech', 'TECH_GUNPOWDER'),
     cost(243, 2, 1, 1, 1),
     combat_xp(('SIEGE', 2)),
     leaf('iAsset', 2),
     leaf('iPower', 2),
     flavors(('MILITARY', 8)),
     leaf('iHurryCostModifier', 100)],
    """The ballista was a torsion engine that stored energy in twisted skeins of sinew or hair and released it through
    two wooden arms to hurl bolts or stone balls. Such engines developed from the bolt-throwers built for Dionysius I of
    Syracuse around 399 BC, and the engineers of Alexandria later worked out formulas relating the size of the spring to
    the weight of the shot. Roman legions carried dozens of them; the writer Vegetius assigns one light ballista to each
    century. The machines were powerful but temperamental. Their springs slackened in damp weather and had to be tuned,
    and a crew needed long practice to judge range and to load quickly. Armies therefore set aside ground where
    artillerymen could drill against marked targets before they were trusted in a siege.""",
    """The Ballista Range gives extra experience to siege units built in its city. Add it to a city with a Siege Weapons
    Workshop that will supply your siege train.""")

add('MERIT_ROLL_OFFICE', 'Merit Roll Office',
    'Classical ordinary: slightly lower maintenance and crime',
    [head('MERIT_ROLL_OFFICE', False, 'ECONOMY'),
     leaf('PrereqTech', 'TECH_MERITOCRACY'),
     buildings('PrereqOrBuildings', 'TOWN_HALL', 'CITY_COUNCIL', 'METROPOLITAN_ADMINISTRATION'),
     leaf('ObsoleteTech', 'TECH_MANAGEMENT'),
     cost(243, 1, 1, 1, 1),
     leaf('iMaintenanceModifier', -5),
     leaf('iAsset', 2),
     flavors(('GOLD', 8)),
     leaf('iHurryCostModifier', 100),
     properties(('CRIME', -3))],
    """Long before written examinations, governments looked for ways to judge their servants by performance rather than
    birth. In Han China local officials sent yearly accounts of population, harvests, taxes and lawsuits to the capital,
    where they were graded and the best men marked for promotion. Under the Tang a Bureau of Merit Assessments in the
    Ministry of Personnel ranked every official each year in nine grades according to fixed standards of conduct and
    results. Achaemenid kings were praised by Greek writers for keeping records of those who had served them well, and
    Roman emperors advanced governors through a recognised ladder of posts. An office that kept such rolls gave rulers a
    check on corruption and gave able officials a reason to serve honestly.""",
    """The Merit Roll Office trims city maintenance and reduces crime slightly. Build it in established cities that have
    a Town Hall or City Council once more urgent buildings are done.""")

# ============================== MEDIEVAL WORLD WONDERS ==============================

add('DOMESDAY_BOOK', 'Domesday Book',
    'Medieval WW: the great survey - gold in every city, cheaper home city',
    [head('DOMESDAY_BOOK', True, 'ECONOMY', 'AS2D_BUILD_COURTHOUSE'),
     leaf('PrereqTech', 'TECH_SURVEYING'),
     leaf('iPrereqPopulation', 3),
     amount(('COURTHOUSE', 3)),
     buildings('PrereqInCityBuildings', 'SURVEYORS_OFFICE'),
     leaf('ObsoleteTech', 'TECH_STATISTICS'),
     cost(1860, 0, 1, 0, 2),
     culture(2),
     commerce('GlobalCommerceModifiers', 3),
     great_people('MERCHANT', 2),
     leaf('iMaintenanceModifier', -15),
     leaf('iAsset', 10),
     flavors(('GOLD', 10)),
     wonder_tail(team_share=True)],
    """Domesday Book is the record of a survey of England ordered by William the Conqueror at Christmas 1085 and carried
    out in 1086. Royal commissioners travelled the shires and questioned sworn juries in each district about every manor:
    who held it, how much land and how many ploughs, mills, fisheries and peasants it had, and what it had been worth
    before the Norman Conquest and since. The returns were written up in Latin in two volumes covering more than 13,000
    places. The survey told the king what his kingdom contained and what taxes and services its landholders owed him.
    Within a century it was known as Domesday, the Day of Judgement, because its testimony could not be appealed. It is
    preserved in the National Archives at Kew and was still cited in court in modern times.""",
    """The Domesday Book increases gold income in all of your cities and lowers maintenance in its own. Build it in a
    city with a Surveyor's Office once your empire has several Courthouses.""")

add('WINDMILLS_OF_NASHTIFAN', 'Windmills of Nashtifan',
    'Medieval WW: the vertical-axis mills of Khorasan - food and production for a dry city',
    [head('WINDMILLS_OF_NASHTIFAN', True, 'GROWTH', 'AS2D_BUILD_GRANARY'),
     leaf('PrereqTech', 'TECH_WINDMILLS'),
     leaf('iPrereqPopulation', 3),
     terrains('DESERT', 'DUNES', 'SCRUB', 'BARREN'),
     buildings('PrereqOrBuildings', 'GRANARY', 'MODERN_GRANARY'),
     leaf('ObsoleteTech', 'TECH_STEAM_POWER'),
     cost(1920, 2, 2, 1, 1),
     leaf('iHealth', 1),
     yields('YieldChanges', 4, 3),
     culture(2),
     great_people('GREAT_ENGINEER', 2),
     leaf('iAsset', 8),
     flavors(('GROWTH', 8), ('PRODUCTION', 6)),
     wonder_tail(),
     properties(('TOURISM', 3))],
    """Nashtifan is a small town in the dry uplands of Khorasan in north-eastern Iran, a region swept through the summer by a strong seasonal wind often called the wind of 120 days. On a ridge above the town stands a line of about thirty windmills of clay, straw and timber.
    Unlike European mills they turn on vertical shafts: tall wooden blades stand inside a mud-brick housing open on one
    side, and the wind drives them round like a revolving door, turning millstones in a chamber below. Mills of this kind
    were described in eastern Persia by geographers of the ninth and tenth centuries, which makes the design among the
    oldest known. The mills of Nashtifan are thought to have ground grain for many centuries, and several still work.
    Iran registered them as national heritage in 2002.""",
    """The Windmills of Nashtifan add food and production to their city and improve its health. They can only be built
    where desert, dunes, scrub or barren land lies nearby, and serve best in a dry city that is short of food.""")

add('BOOK_OF_OPTICS', 'Book of Optics',
    'Medieval WW: Ibn al-Haytham\'s treatise - research and a free Scientist in one city',
    [head('BOOK_OF_OPTICS', True, 'SCIENCE', 'AS2D_BUILD_LIBRARY'),
     leaf('PrereqTech', 'TECH_OPTICS'),
     leaf('iPrereqPopulation', 3),
     leaf('Bonus', 'BONUS_GLASSWARE'),
     buildings('PrereqInCityBuildings', 'LIBRARY'),
     leaf('ObsoleteTech', 'TECH_PHYSICS'),
     cost(1992, 0, 0, 0, 2),
     commerce('CommerceChanges', 0, 4, 2),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     commerce('CommerceModifiers', 0, 10),
     free_specialists(('SCIENTIST', 1)),
     great_people('SCIENTIST', 2),
     leaf('iAsset', 10),
     flavors(('SCIENCE', 10)),
     wonder_tail(),
     properties(('EDUCATION', 12))],
    """The Book of Optics, in Arabic Kitab al-Manazir, was written in Cairo between about 1011 and 1021 by the
    mathematician Ibn al-Haytham, known in Europe as Alhazen. In seven books it overturned the old belief that the eye
    sees by sending out rays. Ibn al-Haytham argued that light travels in straight lines from every point of an object
    into the eye, and he supported each claim with experiments on reflection, refraction and the dark chamber, or camera
    obscura. He also studied the anatomy of the eye, the illusions of vision and the mathematics of curved mirrors.
    Translated into Latin around 1200, the work shaped the optics of Roger Bacon, Witelo and Kepler. Its insistence that
    theories be tested by controlled experiment makes it a landmark in the history of scientific method.""",
    """The Book of Optics raises research in its city, supplies a free Scientist and produces Great Scientist points.
    Build it in your best science city, which needs a Library and Glassware.""")

add('LAZZARETTO_VECCHIO', 'Lazzaretto Vecchio',
    'Medieval WW: the Venetian plague island - disease control and health',
    [head('LAZZARETTO_VECCHIO', True, 'GROWTH', 'AS2D_BUILD_DOCTORS_OFFICE'),
     leaf('PrereqTech', 'TECH_PLAGUE_MEDICINE'),
     leaf('iPrereqPopulation', 7),
     leaf('bWater', 1),
     leaf('iMinAreaSize', 10),
     buildings('PrereqOrBuildings', 'HARBOR', 'PORT', 'COMMERCIAL_PORT'),
     leaf('ObsoleteTech', 'TECH_ANTIBIOTICS'),
     cost(2064, 2, 0, 1, 1),
     leaf('iHealth', 2),
     culture(2),
     leaf('iGlobalHealth', 1),
     slots(('DOCTOR', 2)),
     great_people('DOCTOR', 2),
     leaf('iAsset', 8),
     flavors(('GROWTH', 10)),
     wonder_tail(team_share=True),
     properties(('DISEASE', -40))],
    """The Lazzaretto Vecchio is a small island in the Venetian lagoon, close to the Lido. In 1423 the Venetian Senate
    ordered that a hospital be set up there to isolate people struck by plague, the first permanent institution of its
    kind. The island already held a church and monastery of Saint Mary of Nazareth, and its name, probably worn down from Nazareth to lazzaretto, became the word for a quarantine station across Europe. In 1468 a second island, the Lazzaretto Nuovo, was assigned
    to ships, cargoes and travellers who were merely suspected of carrying infection and who had to wait there for forty
    days. In the great epidemics of 1576 and 1630 thousands died on the old island, and excavations have uncovered mass
    graves holding more than 1,500 victims. The system let Venice go on trading with the East while limiting the plague.""",
    """The Lazzaretto Vecchio sharply cuts disease in its city, gives room for Doctors there and adds a little health
    in every city you own. Build it in a large coastal city that has a Harbor or Port.""")

add('TABULA_ROGERIANA', 'Tabula Rogeriana',
    'Medieval WW: al-Idrisi\'s world map - a trade route, foreign trade, sea experience',
    [head('TABULA_ROGERIANA', True, 'ECONOMY'),
     leaf('PrereqTech', 'TECH_CARTOGRAPHY'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqInCityBuildings', 'CARTOGRAPHERS_SHOP'),
     leaf('ObsoleteTech', 'TECH_SEXTANT'),
     cost(2136, 0, 0, 2, 2),
     bonus_prod(('SILVER_WARES', 50)),
     commerce('CommerceChanges', 0, 3, 3),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     great_people('SCIENTIST', 2),
     domain_xp(('SEA', 2)),
     leaf('iTradeRoutes', 1),
     leaf('iForeignTradeRouteModifier', 25),
     leaf('iAsset', 10),
     flavors(('GOLD', 8), ('SCIENCE', 4)),
     wonder_tail()],
    """The Tabula Rogeriana, known in Arabic as the Book of Roger, is a description of the world completed in 1154 by the geographer
    Muhammad al-Idrisi at the court of the Norman king Roger II of Sicily in Palermo. Over some fifteen years al-Idrisi
    compared Greek and Arabic authorities with the reports of travellers and of agents the king sent abroad. The result
    was a text with seventy regional maps which, joined together, show Europe, Asia and northern Africa with south at the
    top. A large map engraved on a disc of silver accompanied it but was destroyed within a few years. The book describes
    roads, distances, harbours, products and peoples from the British Isles to China. It remained one of the most
    accurate pictures of the known world for the next three centuries, and several manuscript copies survive.""",
    """The Tabula Rogeriana gives its city an extra trade route and richer foreign trade, with extra experience for ships
    built there. Build it in a trading city with a Cartographer's Shop, ideally on the coast.""")

add('DAMASCUS_FORGES', 'Damascus Steel Forges',
    'Medieval WW: watered-steel blades - experienced melee units, gold from the blade trade',
    [head('DAMASCUS_FORGES', True, 'MILITARY', 'AS2D_BUILD_FORGE'),
     leaf('PrereqTech', 'TECH_CRUCIBLE_STEEL'),
     leaf('iPrereqPopulation', 3),
     leaf('Bonus', 'BONUS_STEEL_INGOTS'),
     buildings('PrereqOrBuildings', 'FORGE', 'FOUNDRY'),
     leaf('ObsoleteTech', 'TECH_RIFLING'),
     cost(2136, 1, 1, 2, 2),
     commerce('CommerceChanges', 4, 0, 2),
     commerce('CommerceChangeDoubleTimes', 0, 0, 1000),
     great_people('GREAT_ENGINEER', 2),
     combat_xp(('MELEE', 3)),
     leaf('iAsset', 8),
     leaf('iPower', 6),
     flavors(('MILITARY', 10), ('GOLD', 3)),
     wonder_tail()],
    """Damascus steel is the name Europeans gave to the patterned blades forged in the Near East from about the third century onward. Smiths worked small cakes of crucible steel, known as wootz, that were made in southern India and Sri Lanka and carried west by merchants. Slow forging at low heat arranged the hard carbides in the metal into bands, which etching revealed as the flowing pattern called watering. Good blades held a keen edge yet bent without breaking, and stories of their sharpness spread with the Crusades. The scholars al-Kindi and al-Biruni wrote about such swords and the places where they were made. The name probably comes from Damascus, where many were sold. The craft declined in the eighteenth century and was afterwards lost, perhaps because the ores that gave the Indian steel its properties ran out or the trade in ingots was broken, and its exact methods are still debated.""",
    """The Damascus Steel Forges give extra experience to melee units trained in their city and earn gold from the trade
    in blades. Build them in your main military city, which needs a Forge and Steel Ingots; they become obsolete with
    Rifling.""")

add('ALTHING', 'The Althing',
    'Medieval WW: the Icelandic assembly - less war weariness everywhere, stability, a happy home city',
    [head('ALTHING', True, 'GROWTH'),
     leaf('PrereqTech', 'TECH_PARLIAMENTS'),
     leaf('iPrereqPopulation', 3),
     leaf('iCitiesPrereq', 4),
     leaf('ObsoleteTech', 'TECH_REPRESENTATIVE_DEMOCRACY'),
     cost(2208, 1, 0, 0, 1),
     leaf('iHappiness', 2),
     culture(4),
     great_people('GREAT_STATESMAN', 2),
     leaf('iGlobalWarWearinessModifier', -20),
     leaf('iAsset', 10),
     flavors(('GROWTH', 8), ('MILITARY', 3)),
     wonder_tail(team_share=True),
     leaf('iRevIdxNational', -3),
     properties(('TOURISM', 3))],
    """The Althing is the national assembly of Iceland, founded around 930 by the Norse settlers of the island. For two
    weeks each midsummer chieftains and free farmers from every district rode to Thingvellir, the Assembly Plains, a rift
    valley beside a lake in the south-west. From the Law Rock an elected Lawspeaker recited the laws from memory, a third
    of them each year, and announced new decisions. A law council made and amended laws, courts for the four quarters of
    the island heard disputes, and feuds that might have ended in bloodshed were settled by compensation. There was no
    king and no officer to enforce a verdict. After Iceland accepted Norwegian rule in 1262 the assembly lost its
    lawmaking power, and it was dissolved in 1800, but it was restored in the 1840s and sits today in Reykjavik.""",
    """The Althing reduces war weariness throughout your empire, steadies the realm against unrest and makes its own
    city happier. Build it when long wars or a restless population threaten your stability.""")

add('MAGNA_CARTA', 'Magna Carta',
    'Medieval WW: the Great Charter - happiness in every city, less crime at home, lawyers',
    [head('MAGNA_CARTA', True, 'ECONOMY', 'AS2D_BUILD_COURTHOUSE'),
     leaf('PrereqTech', 'TECH_WARRANTS_AND_DECREES'),
     leaf('iPrereqPopulation', 3),
     buildings('PrereqInCityBuildings', 'COURTHOUSE'),
     leaf('ObsoleteTech', 'TECH_CONSTITUTION'),
     cost(2208, 0, 0, 0, 1),
     culture(4),
     leaf('iGlobalHappiness', 1),
     slots(('LAWYER', 2)),
     great_people('GREAT_STATESMAN', 2),
     leaf('iAsset', 10),
     flavors(('GROWTH', 8), ('CULTURE', 4)),
     wonder_tail(team_share=True),
     properties(('CRIME', -20))],
    """Magna Carta, the Great Charter, was sealed by King John of England at Runnymede on the Thames on 15 June 1215.
    Rebel barons, angered by heavy taxes and failed wars, had seized London and forced the king to accept a list of
    sixty-three clauses limiting his power. Most dealt with feudal dues, but a few became famous. No free man was to be
    imprisoned or dispossessed except by the lawful judgement of his peers or the law of the land; justice was not to be
    sold, denied or delayed; and no extraordinary tax was to be levied without the common counsel of the realm. The charter was annulled by the pope that same summer, but it was reissued in 1216, 1217 and 1225 and entered the statute roll in 1297.
    Later ages read it as the foundation of government under law.""",
    """Magna Carta adds happiness in all of your cities and cuts crime in its own, with room for Lawyers there. Build it
    in a city with a Courthouse when unrest is holding back your growth.""")

add('MONT_SAINT_MICHEL', 'Mont-Saint-Michel',
    'Medieval WW: the tidal island - strong defence and culture for a walled coastal city',
    [head('MONT_SAINT_MICHEL', True, 'CULTURE', 'AS2D_BUILD_CASTLE'),
     leaf('PrereqTech', 'TECH_ARCHITECTURE'),
     leaf('iPrereqPopulation', 3),
     leaf('bWater', 1),
     leaf('iMinAreaSize', 10),
     buildings('PrereqOrBuildings', 'WALLS', 'HIGH_WALLS'),
     cost(1920, 3, 0, 2, 2),
     bonus_prod(('STONE', 100)),
     culture(6),
     commerce('CommerceModifiers', 0, 0, 10),
     great_people('ARTIST', 2),
     leaf('iDefense', 75),
     leaf('iAsset', 12),
     leaf('iPower', 4),
     flavors(('CULTURE', 10), ('MILITARY', 5)),
     wonder_tail(),
     properties(('TOURISM', 8))],
    """Mont-Saint-Michel is a granite islet about a kilometre off the coast of Normandy, in a bay whose tides rise and
    fall by as much as fourteen metres. Tradition holds that Bishop Aubert of Avranches founded a sanctuary there in 708,
    and a community of Benedictine monks was installed in 966. Over the following centuries an abbey church was raised on
    the summit and, after a fire in 1204, the three-storey Gothic range known as the Marvel was built against the
    northern slope. A walled village grew below. During the Hundred Years' War the mount was fortified and withstood
    every English attack, although the surrounding country fell. It later served as a prison until 1863. Reached at low
    tide across the sands, the mount has drawn travellers for more than a thousand years and became a World Heritage
    Site in 1979.""",
    """Mont-Saint-Michel fortifies a coastal city and makes it a strong source of culture and tourism. Build it in a
    walled port whose borders you want to hold and push outward.""")

add('QHAPAQ_NAN', 'Qhapaq Nan',
    'Medieval WW: the Inca road system - faster workers everywhere, a trade route',
    [head('QHAPAQ_NAN', True, 'ECONOMY'),
     leaf('PrereqTech', 'TECH_MOUNTAINEERING'),
     leaf('iPrereqPopulation', 3),
     terrains('PEAK', 'HILL'),
     buildings('PrereqOrBuildings', 'ROADS', 'PAVED_ROADS'),
     leaf('ObsoleteTech', 'TECH_RAILROAD'),
     cost(2208, 3, 2, 1, 1),
     bonus_prod(('STONE', 50)),
     culture(2),
     great_people('GREAT_ENGINEER', 2),
     leaf('iTradeRoutes', 1),
     leaf('iWorkerSpeedModifier', 25),
     leaf('iAsset', 10),
     flavors(('PRODUCTION', 8), ('GOLD', 5)),
     wonder_tail(team_share=True),
     properties(('TOURISM', 3))],
    """The Qhapaq Nan, the Royal Road, was the highway network of the Inca empire. Built largely in the fifteenth century
    on the routes of older Andean states, it grew to more than 30,000 kilometres of road in what are now Peru, Ecuador,
    Colombia, Bolivia, Chile and Argentina. Two trunk routes, one along the coast and one through the highlands, were
    joined by roads that crossed the mountains. Engineers paved marshy ground, cut stairways into slopes above 4,000
    metres and hung suspension bridges of twisted grass across gorges. Way stations and storehouses stood a day's march
    apart. The Inca had no wheeled vehicles or riding animals, so everything moved on foot or on llamas, while relay runners could carry a message as much as 240 kilometres in a day. Six countries share the surviving roads, a World Heritage
    Site since 2014.""",
    """The Qhapaq Nan lets your workers build improvements faster everywhere and gives its city an extra trade route.
    Build it in a city among hills or peaks that already has Roads, while you still have much land to improve.""")

add('GRAND_CANAL', 'The Grand Canal',
    'Medieval WW: the grain canal of China - trade routes and food for a river or coastal city',
    [head('GRAND_CANAL', True, 'ECONOMY', 'AS2D_BUILD_RIVER_PORT'),
     leaf('PrereqTech', 'TECH_CIVIL_SERVICE'),
     leaf('iPrereqPopulation', 7),
     leaf('bWater', 1),
     leaf('bRiver', 1),
     leaf('iMinAreaSize', 10),
     amount(('GRANARY', 4)),
     leaf('ObsoleteTech', 'TECH_RAILROAD'),
     cost(1800, 3, 2, 1, 2),
     yields('YieldChanges', 3),
     culture(3),
     great_people('MERCHANT', 2),
     leaf('iTradeRoutes', 2),
     leaf('iAsset', 12),
     flavors(('GOLD', 8), ('GROWTH', 6)),
     wonder_tail(),
     properties(('TOURISM', 3))],
    """The Grand Canal of China is the longest artificial waterway in the world, running about 1,800 kilometres from
    Hangzhou in the south to Beijing in the north. Its oldest section was dug in 486 BC, but the canal became a single system in the first decade of the seventh century, when the Sui emperor Yang linked existing channels to join the Yangtze and Yellow rivers.
    Its chief purpose was to carry tax grain from the rice lands of the south to the capitals and armies of the north. In
    984 the official Qiao Weiyue built on it the first known pound lock, and under the Yuan dynasty a shorter summit
    route was cut across Shandong to reach Beijing. Millions of labourers built and maintained it. The canal declined in
    the nineteenth century and was named a World Heritage Site in 2014.""",
    """The Grand Canal adds extra trade routes and food to its city. Build it in a large city on a river or the coast
    once several of your cities have Granaries to fill its barges.""")


# ------------------------------------------------------------------ writers
def render(n, depth, out):
    tag, val = n
    ind = '\t' * depth
    if isinstance(val, list):
        out.append('%s<%s>' % (ind, tag))
        for c in val:
            render(c, depth + 1, out)
        out.append('%s</%s>' % (ind, tag))
    else:
        out.append('%s<%s>%s</%s>' % (ind, tag, val, tag))


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def write_buildings():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch HC: 22 World Wonders and 4 ordinary buildings of the Classical and Medieval eras -->',
           '<!-- generated from _work/gen_hc.py; new Types only, nothing existing is patched -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for comment, nodes in B:
        out.append('\t\t<!-- %s -->' % comment.replace('--', '-'))
        out.append('\t\t<BuildingInfo>')
        for n in nodes:
            render(n, 3, out)
        out.append('\t\t</BuildingInfo>')
    out += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    data = '\n'.join(out)
    data.encode('ascii')
    with open(OUT_B, 'w', newline='\n') as f:
        f.write(data)


def write_text():
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for comment, nodes in B:
        t = dict((k, v) for k, v in nodes if not isinstance(v, list))['Type']
        for suffix in ('', '_PEDIA', '_STRATEGY'):
            k = 'TXT_KEY_' + t + suffix
            out += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(T[k]), '\t</TEXT>']
    out += ['</Civ4GameText>', '']
    data = '\n'.join(out)
    data.encode('ascii')
    with open(OUT_T, 'w', newline='\n') as f:
        f.write(data)


def selfcheck():
    ok = True
    # every assigned row is implemented exactly (Type, name, tech, cost, class)
    rows = [r for r in csv.reader(open(os.path.join(S, 'content', 'assignments_costed.tsv'), encoding='utf-8'), delimiter='\t') if r and r[0] == 'HC']
    mine = {}
    for comment, nodes in B:
        d = dict((k, v) for k, v in nodes if not isinstance(v, list))
        mine[d['Type']] = d
    for r in rows:
        cls, t, name, tech, cost_ = r[1], r[2], r[3], r[4], r[7]
        d = mine.get(t)
        if d is None:
            print('MISSING', t); ok = False; continue
        ww = d.get('iMaxGlobalInstances') == '1'
        if (cls == 'WW') != ww or d['PrereqTech'] != tech or d['iCost'] != cost_ or T['TXT_KEY_' + t] != name:
            print('MISMATCH', t, cls, ww, d['PrereqTech'], tech, d['iCost'], cost_, T['TXT_KEY_' + t], name); ok = False
    if len(rows) != len(B):
        print('COUNT', len(rows), len(B)); ok = False
    # text rules
    for k, v in T.items():
        if re.search(r'[%<>&\[\]]', v) or any(ord(c) > 126 or ord(c) < 32 for c in v):
            print('BAD CHAR', k); ok = False
        n = len(v.split())
        if k.endswith('_PEDIA') and not (90 <= n <= 160):
            print('PEDIA LENGTH', k, n); ok = False
        if k.endswith('_STRATEGY'):
            sents = len(re.findall(r'[.!?](\s|$)', v))
            if sents > 2 or re.search(r'\d', v):
                print('STRATEGY', k, 'sentences=%d' % sents, 'digits' if re.search(r'\d', v) else ''); ok = False
    words = sorted((len(v.split()), k) for k, v in T.items() if k.endswith('_PEDIA'))
    print('pedia words: min %d (%s), max %d (%s)' % (words[0][0], words[0][1], words[-1][0], words[-1][1]))
    print('buildings: %d   text keys: %d   selfcheck %s' % (len(B), len(T), 'OK' if ok else 'FAILED'))
    return ok


if __name__ == '__main__':
    write_buildings()
    write_text()
    sys.exit(0 if selfcheck() else 1)
