# -*- coding: ascii -*-
"""Generator for the Horizons batch HN staging files (buildings + game text).

Run:  python gen.py        -> writes the two XML files below ..\ (the HN staging folder)
All XML shapes are copied from live core entries (see notes_HN.md for the sources).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
B_PATH = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_HN_CIV4BuildingInfos.xml')
T_PATH = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_HN_CIV4GameText.xml')
NL = '\r\n'


# ----------------------------------------------------------------------------- tiny XML tree helpers
def leaf(tag, val):
    return (tag, str(val))


def node(tag, children):
    return (tag, list(children))


def emit(el, depth, out):
    tag, val = el
    ind = '\t' * depth
    if isinstance(val, list):
        out.append('%s<%s>' % (ind, tag))
        for c in val:
            emit(c, depth + 1, out)
        out.append('%s</%s>' % (ind, tag))
    else:
        out.append('%s<%s>%s</%s>' % (ind, tag, val, tag))


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(tag, gold=0, research=0, culture=0, espionage=0):
    """positional: gold, research, culture, espionage (trailing zeros dropped)"""
    return node(tag, [leaf('iCommerce', v) for v in trim([gold, research, culture, espionage])])


def yields(tag, food=0, prod=0, comm=0):
    """positional: food, production, commerce (trailing zeros dropped)"""
    return node(tag, [leaf('iYield', v) for v in trim([food, prod, comm])])


def blist(tag, buildings):
    return node(tag, [leaf('BuildingType', b) for b in buildings])


def amount(pairs):
    return node('PrereqAmountBuildings', [
        node('PrereqBuilding', [leaf('BuildingType', b), leaf('iNumBuildingNeeded', n)]) for b, n in pairs])


def or_terrain(terrains):
    return node('PrereqOrTerrain', [
        node('PrereqTerrain', [leaf('TerrainType', t), leaf('bPrereqTerrain', 1)]) for t in terrains])


def gbec(items):
    """items: (building, dict(gold=, research=, culture=, espionage=))"""
    return node('GlobalBuildingExtraCommerces', [
        node('BuildingExtraCommerce', [leaf('BuildingType', b), commerce('CommerceChanges', **kw)]) for b, kw in items])


def gbpm(pairs):
    return node('GlobalBuildingProductionModifiers', [
        node('BuildingProductionModifier', [leaf('BuildingType', b), leaf('iProductionModifier', n)]) for b, n in pairs])


def bonus_yield_mod(items):
    """items: (bonus, dict(food=, prod=, comm=))"""
    return node('BonusYieldModifiers', [
        node('BonusYieldModifier', [leaf('BonusType', b), yields('YieldModifiers', **kw)]) for b, kw in items])


def spec_slots(pairs):
    return node('SpecialistCounts', [
        node('SpecialistCount', [leaf('SpecialistType', s), leaf('iSpecialistCount', n)]) for s, n in pairs])


def free_spec(pairs):
    return node('FreeSpecialistCounts', [
        node('FreeSpecialistCount', [leaf('SpecialistType', s), leaf('iFreeSpecialistCount', n)]) for s, n in pairs])


def combat_xp(pairs):
    return node('UnitCombatFreeExperiences', [
        node('UnitCombatFreeExperience', [leaf('UnitCombatType', c), leaf('iExperience', n)]) for c, n in pairs])


def domain_xp(pairs):
    return node('DomainFreeExperiences', [
        node('DomainFreeExperience', [leaf('DomainType', d), leaf('iExperience', n)]) for d, n in pairs])


def combat_prod(pairs):
    return node('UnitCombatProdModifiers', [
        node('UnitCombatProdModifier', [leaf('UnitCombatProd', c), leaf('iUnitCombatProdModifier', n)]) for c, n in pairs])


def unit_prod(pairs):
    return node('UnitProductionModifiers', [
        node('UnitProductionModifier', [leaf('UnitType', u), leaf('iProductionModifier', n)]) for u, n in pairs])


def flavors(pairs):
    return node('Flavors', [node('Flavor', [leaf('FlavorType', f), leaf('iFlavor', n)]) for f, n in pairs])


def static_props(pairs):
    return node('Properties', [node('Property', [leaf('PropertyType', p), leaf('iPropertyValue', n)]) for p, n in pairs])


def prop_sources(pairs):
    return node('PropertyManipulators', [
        node('PropertySource', [leaf('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), leaf('PropertyType', p),
                                leaf('iAmountPerTurn', n)]) for p, n in pairs])


# ----------------------------------------------------------------------------- entry builder
ORDER = ['iHealth', 'iGlobalHealth', 'YieldChanges', 'CommerceChanges', 'GlobalCommerceModifiers', 'BonusYieldModifiers',
         'GlobalBuildingExtraCommerces', 'GlobalBuildingProductionModifiers', 'SpecialistCounts', 'FreeSpecialistCounts',
         'UnitCombatFreeExperiences', 'DomainFreeExperiences', 'UnitCombatProdModifiers', 'UnitProductionModifiers',
         'iTradeRoutes', 'iCoastalTradeRoutes', 'iTradeRouteModifier', 'iForeignTradeRouteModifier',
         'iSpaceProductionModifier', 'iGreatPeopleRateModifier']


def building(name, ww, advisor, tech, cost, costmods, flav, effects, obsolete=None, pop=None, power=False, water=False,
             bonus=None, or_bonuses=None, terrain=None, in_city=None, or_buildings=None, amounts=None,
             gp=None, free_building=None, asset=None, mil_power=None, nuke_immune=False, props=None, sources=None):
    t = 'BUILDING_HZ_' + name
    c = [leaf('Type', t)]
    if ww:
        c.append(leaf('iMaxGlobalInstances', 1))
    c.append(node('MapCategoryTypes', [leaf('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    c += [leaf('Description', 'TXT_KEY_' + t), leaf('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          leaf('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), leaf('Advisor', advisor), leaf('ArtDefineTag', 'ART_DEF_' + t)]
    if ww:
        c += [leaf('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + name), leaf('fVisibilityPriority', 1)]
    c.append(leaf('PrereqTech', tech))
    if obsolete:
        c.append(leaf('ObsoleteTech', obsolete))
    if pop:
        c.append(leaf('iPrereqPopulation', pop))
    if power:
        c.append(leaf('bPrereqPower', 1))
    if water:
        c += [leaf('bWater', 1), leaf('iMinAreaSize', 10)]
    if bonus:
        c.append(leaf('Bonus', bonus))
    if or_bonuses:
        c.append(node('PrereqBonuses', [leaf('Bonus', b) for b in or_bonuses]))
    if terrain:
        c.append(or_terrain(terrain))
    if in_city:
        c.append(blist('PrereqInCityBuildings', in_city))
    if or_buildings:
        c.append(blist('PrereqOrBuildings', or_buildings))
    if amounts:
        c.append(amount(amounts))
    c.append(leaf('iCost', cost))
    for tag, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), costmods):
        c.append(leaf(tag, v))
    c.append(leaf('iHurryCostModifier', 100))
    eff = dict((e[0], e) for e in effects)
    assert len(eff) == len(effects), 'duplicate effect tag in ' + name
    for k in eff:
        assert k in ORDER, 'effect %s of %s has no place in ORDER' % (k, name)
    for k in ORDER:
        if k in eff:
            c.append(eff[k])
    if gp:
        c += [leaf('GreatPeopleUnitType', gp[0]), leaf('iGreatPeopleRateChange', gp[1])]
    if free_building:
        c.append(leaf('FreeBuilding', free_building))
    if asset:
        c.append(leaf('iAsset', asset))
    if mil_power:
        c.append(leaf('iPower', mil_power))
    c.append(flavors(flav))
    if ww:
        c.append(leaf('iConquestProb', 100))
    if nuke_immune:
        c.append(leaf('bNukeImmune', 1))
    if props:
        c.append(static_props(props))
    if sources:
        c.append(prop_sources(sources))
    return node('BuildingInfo', c)


SCI, ENG, MER = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER', 'SPECIALIST_MERCHANT'

BUILDINGS = [
    # ------------------------------------------------------------------ World Wonders
    building('SKUNK_WORKS', True, 'ADVISOR_MILITARY', 'TECH_STEALTH', 11070, (2, 0, 2, 2),
             [('FLAVOR_MILITARY', 10), ('FLAVOR_ESPIONAGE', 3)],
             [commerce('CommerceChanges', espionage=8),
              domain_xp([('DOMAIN_AIR', 4)]),
              combat_prod([('UNITCOMBAT_STEALTH', 20)])],
             pop=13, power=True,
             in_city=['BUILDING_HZ_RADAR_SIGNATURE_RANGE'],
             or_buildings=['BUILDING_FACTORY_AIRCRAFT', 'BUILDING_MILITARY_INDUSTRIAL_COMPLEX'],
             gp=('UNIT_GREAT_ENGINEER', 2), asset=10, mil_power=8),

    building('NATIONAL_IGNITION_FACILITY', True, 'ADVISOR_SCIENCE', 'TECH_CONTROLLED_PLASMA', 13830, (3, 0, 2, 2),
             [('FLAVOR_SCIENCE', 10), ('FLAVOR_MILITARY', 2)],
             [commerce('CommerceChanges', gold=-20, research=30),
              free_spec([(SCI, 2)]),
              gbpm([('BUILDING_D_T_FUSION_POWER_PLANT', 10)])],
             pop=13, power=True,
             in_city=['BUILDING_HZ_PLASMA_PHYSICS_LAB'],
             amounts=[('BUILDING_HZ_PLASMA_PHYSICS_LAB', 3)],
             gp=('UNIT_SCIENTIST', 2), asset=10, mil_power=6),

    building('ROSLIN_INSTITUTE', True, 'ADVISOR_SCIENCE', 'TECH_CLONING', 11550, (2, 0, 1, 2),
             [('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 6)],
             [yields('YieldChanges', food=4),
              commerce('CommerceChanges', gold=-10, research=15),
              bonus_yield_mod([('BONUS_SHEEP', dict(food=5)), ('BONUS_COW', dict(food=5)), ('BONUS_PIG', dict(food=5))]),
              spec_slots([(SCI, 2)])],
             pop=7, power=True,
             in_city=['BUILDING_BIOLOGY_LAB', 'BUILDING_LABORATORY'],
             gp=('UNIT_SCIENTIST', 2), asset=10),

    building('SHANGHAI_MAGLEV', True, 'ADVISOR_ECONOMY', 'TECH_MAGNETIC_LEVITATION', 11550, (3, 0, 2, 2),
             [('FLAVOR_GOLD', 10), ('FLAVOR_GROWTH', 2)],
             [gbec([('BUILDING_MAGLEV_STATION', dict(gold=2))]),
              leaf('iTradeRoutes', 1),
              leaf('iTradeRouteModifier', 25)],
             pop=13, power=True,
             in_city=['BUILDING_MAGLEV_STATION', 'BUILDING_COMMERCIAL_AIRPORT'],
             asset=10, sources=[('PROPERTY_TOURISM', 5)]),

    building('TAT_8', True, 'ADVISOR_ECONOMY', 'TECH_FIBER_OPTICS', 11070, (3, 0, 2, 2),
             [('FLAVOR_GOLD', 10)],
             [commerce('CommerceChanges', gold=8),
              gbec([('BUILDING_TELEPHONE_NETWORK', dict(gold=2))]),
              leaf('iForeignTradeRouteModifier', 50)],
             pop=7, power=True, water=True,
             bonus='BONUS_FIBER_OPTIC_CABLES',
             in_city=['BUILDING_TELEPHONE_NETWORK'],
             gp=('UNIT_MERCHANT', 2), asset=10, nuke_immune=True),

    building('ALPHAGO_MATCH', True, 'ADVISOR_SCIENCE', 'TECH_NEURAL_NETWORKS', 13230, (0, 0, 0, 2),
             [('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 4)],
             [commerce('CommerceChanges', research=10, culture=10),
              gbec([('BUILDING_ARTIFICIAL_INTELLIGENCE_LAB', dict(research=3))])],
             pop=13, power=True,
             in_city=['BUILDING_ARTIFICIAL_INTELLIGENCE_LAB'],
             amounts=[('BUILDING_ARTIFICIAL_INTELLIGENCE_LAB', 3)],
             asset=10, nuke_immune=True),

    building('HUMAN_CONNECTOME', True, 'ADVISOR_SCIENCE', 'TECH_BRAIN_MACHINE_INTERFACE', 17910, (0, 0, 0, 2),
             [('FLAVOR_SCIENCE', 10), ('FLAVOR_GROWTH', 3)],
             [leaf('iHealth', 2),
              commerce('CommerceChanges', gold=-10, research=20),
              gbec([('BUILDING_NEUROSCIENCE_CENTER', dict(research=5)), ('BUILDING_MRI_LAB', dict(research=3))]),
              free_spec([(SCI, 2)])],
             pop=13, power=True,
             or_bonuses=['BONUS_COMPUTERS'],
             in_city=['BUILDING_NEUROSCIENCE_CENTER'],
             amounts=[('BUILDING_MRI_LAB', 5)],
             gp=('UNIT_SCIENTIST', 2), asset=10),

    building('SPACEPORT_AMERICA', True, 'ADVISOR_ECONOMY', 'TECH_SPACE_TOURISM', 13230, (3, 0, 1, 2),
             [('FLAVOR_GOLD', 10), ('FLAVOR_CULTURE', 3)],
             [commerce('CommerceChanges', gold=20, culture=5),
              leaf('iSpaceProductionModifier', 15)],
             power=True,
             terrain=['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB'],
             or_buildings=['BUILDING_EFFECT_LAUNCH_SITE', 'BUILDING_COMMERCIAL_SPACEPORT'],
             gp=('UNIT_MERCHANT', 2), asset=10, sources=[('PROPERTY_TOURISM', 10)]),

    building('REPRAP_PROJECT', True, 'ADVISOR_ECONOMY', 'TECH_3D_PRINTING', 13230, (0, 0, 1, 2),
             [('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 3)],
             [gbpm([('BUILDING_3D_PRINTING_MILL', 10)])],
             pop=7, power=True,
             in_city=['BUILDING_MAKERSPACE'],
             amounts=[('BUILDING_MAKERSPACE', 3)],
             gp=('UNIT_GREAT_ENGINEER', 3), free_building='BUILDING_MAKERSPACE', asset=10, nuke_immune=True),

    building('KALUNDBORG_SYMBIOSIS', True, 'ADVISOR_GROWTH', 'TECH_INDUSTRIAL_ECOLOGY', 15030, (3, 0, 1, 2),
             [('FLAVOR_GROWTH', 8), ('FLAVOR_PRODUCTION', 6)],
             [leaf('iHealth', 2),
              yields('YieldChanges', prod=5),
              free_spec([(ENG, 2)])],
             pop=13, power=True,
             in_city=['BUILDING_INDUSTRIAL_PARK', 'BUILDING_RECYCLING_CENTER'],
             amounts=[('BUILDING_RECYCLING_CENTER', 4)],
             asset=10, sources=[('PROPERTY_AIR_POLLUTION', -40), ('PROPERTY_WATER_POLLUTION', -40)]),

    building('OSIRIS_REX', True, 'ADVISOR_SCIENCE', 'TECH_ASTEROID_MINING', 16470, (1, 0, 2, 2),
             [('FLAVOR_SCIENCE', 10)],
             [commerce('CommerceChanges', research=30, culture=5),
              gbpm([('BUILDING_CAPTURED_ASTEROID', 10), ('BUILDING_ASTEROID_MINE', 10)]),
              free_spec([(SCI, 2)])],
             or_buildings=['BUILDING_EFFECT_LAUNCH_SITE', 'BUILDING_COMMERCIAL_SPACEPORT'],
             amounts=[('BUILDING_JET_PROPULSION_LABORATORY', 1)],
             asset=10, nuke_immune=True, sources=[('PROPERTY_EDUCATION', 5)]),

    building('LIGO', True, 'ADVISOR_SCIENCE', 'TECH_IMAGINARY_PHYSICS', 13230, (3, 0, 2, 2),
             [('FLAVOR_SCIENCE', 10)],
             [commerce('CommerceChanges', gold=-15, research=25),
              spec_slots([(SCI, 3)]),
              leaf('iGreatPeopleRateModifier', 20)],
             power=True,
             in_city=['BUILDING_PHYSICS_LAB', 'BUILDING_ACCELERATOR'],
             gp=('UNIT_SCIENTIST', 3), asset=10),

    building('CRISPR_TOOLKIT', True, 'ADVISOR_SCIENCE', 'TECH_GENE_MANIPULATION', 11070, (0, 0, 0, 2),
             [('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 8)],
             [leaf('iGlobalHealth', 1),
              yields('YieldChanges', food=3),
              gbec([('BUILDING_GENE_FARMING_LAB', dict(research=3)), ('BUILDING_MOLECULAR_BIOLOGY_LAB', dict(research=2))])],
             pop=7, power=True,
             bonus='BONUS_ENZYMES',
             in_city=['BUILDING_MOLECULAR_BIOLOGY_LAB'],
             gp=('UNIT_DOCTOR', 2), asset=10, nuke_immune=True),

    building('WORLD_WIDE_WEB', True, 'ADVISOR_SCIENCE', 'TECH_KNOWLEDGE_MANAGEMENT', 12030, (0, 0, 0, 2),
             [('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 6)],
             [gbec([('BUILDING_COMPUTER_NETWORK', dict(research=2, culture=2))])],
             pop=7, power=True,
             bonus='BONUS_COMPUTERS',
             in_city=['BUILDING_COMPUTER_NETWORK'],
             amounts=[('BUILDING_COMPUTER_NETWORK', 5)],
             gp=('UNIT_SCIENTIST', 2), asset=10, nuke_immune=True, sources=[('PROPERTY_EDUCATION', 20)]),

    # ------------------------------------------------------------------ ordinary buildings
    building('RADAR_SIGNATURE_RANGE', False, 'ADVISOR_MILITARY', 'TECH_STEALTH', 1845, (2, 0, 1, 2),
             [('FLAVOR_MILITARY', 10)],
             [commerce('CommerceChanges', espionage=2),
              combat_xp([('UNITCOMBAT_STEALTH', 3)])],
             obsolete='TECH_PLANETARY_DEFENSES',
             in_city=['BUILDING_RADAR_STATION'],
             or_buildings=['BUILDING_MILITARY_AIRBASE', 'BUILDING_AEROSPACE_COMPLEX'],
             asset=4, mil_power=4),

    building('PLASMA_PHYSICS_LAB', False, 'ADVISOR_SCIENCE', 'TECH_CONTROLLED_PLASMA', 2305, (2, 0, 2, 2),
             [('FLAVOR_SCIENCE', 10)],
             [commerce('CommerceChanges', gold=-8, research=6),
              spec_slots([(SCI, 1)])],
             power=True,
             in_city=['BUILDING_PHYSICS_LAB', 'BUILDING_LABORATORY'],
             asset=4, props=[('PROPERTY_FLAMMABILITY', 10)], sources=[('PROPERTY_EDUCATION', 4)]),

    building('COILGUN_PROVING_GROUND', False, 'ADVISOR_MILITARY', 'TECH_COILGUN', 2865, (2, 0, 2, 2),
             [('FLAVOR_MILITARY', 10)],
             [combat_xp([('UNITCOMBAT_DREADNOUGHT', 2), ('UNITCOMBAT_SIEGE', 2)]),
              unit_prod([('UNIT_PLASMA_ARMOR', 10)])],
             obsolete='TECH_WEAPONIZED_ANTIMATTER', power=True,
             bonus='BONUS_COPPER_WIRES',
             in_city=['BUILDING_MILITARY_BASE'],
             asset=5, mil_power=8),

    building('LIFE_SUPPORT_DEMONSTRATOR', False, 'ADVISOR_SCIENCE', 'TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', 3245, (2, 0, 1, 2),
             [('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 4)],
             [leaf('iHealth', 1),
              commerce('CommerceChanges', gold=-10, research=5),
              spec_slots([(SCI, 1)])],
             power=True,
             in_city=['BUILDING_HYDROPONICS_LAB'],
             asset=4, sources=[('PROPERTY_WATER_POLLUTION', -5)]),
]

# ----------------------------------------------------------------------------- text
# (type suffix, English name, pedia, strategy)
TEXT = [
    ('SKUNK_WORKS', "Skunk Works",
     "The Skunk Works is the popular name of Lockheed's Advanced Development Projects division, founded at Burbank, "
     "California, in 1943, when the engineer Clarence 'Kelly' Johnson was given a small team and a rented circus tent "
     "in which to design a jet fighter for the Army Air Forces. The XP-80 prototype was delivered in 143 days. The "
     "nickname came from the 'Skonk Works', a foul-smelling backwoods still in the comic strip Li'l Abner. Working in "
     "secrecy, with few people and little paperwork, the group went on to build the U-2 spy plane, which first flew "
     "in 1955, the Mach 3 SR-71 Blackbird, and the F-117 Nighthawk, the first operational aircraft shaped to evade "
     "radar, which flew in 1981 under Johnson's successor Ben Rich. The division later moved to Palmdale, and its "
     "name has become a general term for any small, independent team set loose on a hard problem.",
     "Air units trained in this city start with extra experience and stealth aircraft are built faster, while its "
     "secret projects yield espionage. Build it in the airbase city where you mean to raise your air force."),

    ('NATIONAL_IGNITION_FACILITY', "National Ignition Facility",
     "The National Ignition Facility at Lawrence Livermore National Laboratory in California houses the most "
     "energetic laser ever built. In a hall the size of three football fields, 192 beams are fired within "
     "billionths of a second at a peppercorn-sized capsule of frozen hydrogen fuel, held in a gold "
     "cylinder at the centre of a spherical chamber ten metres across. The X-rays produced crush the fuel until its "
     "nuclei fuse. Built between 1997 and 2009 for about 3.5 billion dollars, chiefly to study the physics of "
     "nuclear weapons without explosive tests, the facility at first fell well short of its goal. On 5 December "
     "2022, however, a shot delivering 2.05 megajoules of laser light released 3.15 megajoules of fusion energy, the "
     "first controlled fusion reaction to give out more energy than was delivered to its target. The lasers drew far "
     "more electricity than that, but ignition had been achieved.",
     "A large research wonder that also brings free scientists and speeds construction of D-T Fusion Power Plants in "
     "all your cities. It needs several Plasma Physics Laboratories first, so plan it for an empire that already "
     "invests in physics."),

    ('ROSLIN_INSTITUTE', "Roslin Institute",
     "The Roslin Institute grew out of animal breeding research begun at the University of Edinburgh in 1919 and took "
     "its present name in 1993, when its laboratories stood in the village of Roslin in Midlothian, Scotland. Its "
     "purpose is practical: to understand the genetics, growth and diseases of farm animals well enough to make them "
     "healthier and more productive. In 1990 scientists there, working with a commercial partner, produced Tracy, a "
     "sheep whose milk contained a human protein of medical value. Megan and Morag, two lambs cloned from cultured "
     "embryo cells in 1995, prepared the way for the famous Dolly a year later, and Polly, born in 1997, was a cloned "
     "sheep that also carried a human gene. The institute joined the University of Edinburgh in 2008 and moved to a "
     "new campus at Easter Bush in 2011. Its later work includes pigs whose edited genes protect them from a costly "
     "viral disease.",
     "Adds food and research to its city and raises the city's food output further for each kind of livestock it has "
     "access to. Best in a growing city supplied with sheep, cattle and pigs."),

    ('SHANGHAI_MAGLEV', "Shanghai Maglev",
     "The Shanghai maglev is the first high-speed magnetic levitation railway to enter commercial service. Built with "
     "German Transrapid technology, it runs 30 kilometres between Longyang Road station in Pudong and Shanghai Pudong "
     "International Airport. Construction began in 2001, a ceremonial first run carried the Chinese premier Zhu "
     "Rongji and the German chancellor Gerhard Schroeder on 31 December 2002, and regular public service followed in "
     "2004. The trains do not roll on wheels: electromagnets lift them about a centimetre clear of the guideway, and "
     "a travelling magnetic field in the track pulls them along. In service they reached 431 kilometres per hour and "
     "covered the route in under eight minutes, and a test run in 2003 touched 501 kilometres per hour. The line was "
     "costly and plans to extend it were shelved, but it showed that maglev trains could carry paying passengers "
     "every day.",
     "Gives its city an extra and more profitable trade route plus tourism, and makes every Maglev Station you own "
     "earn gold. Build it in a large trading city with an airport once you start laying maglev lines."),

    ('TAT_8', "TAT-8",
     "TAT-8 was the eighth transatlantic telephone cable and the first to carry its signals as pulses of laser light "
     "through glass fibres instead of electric current through copper. Built by a consortium led by the American "
     "Telephone and Telegraph Company, British Telecom and France Telecom, it entered service on 14 December 1988. "
     "The cable ran from Tuckerton, New Jersey, to a branching unit on the seabed off Europe, where it split to land "
     "at Widemouth Bay in England and Penmarch in France. It could carry about 40,000 telephone conversations at "
     "once, roughly ten times the capacity of the last copper cable, and repeaters every few dozen kilometres "
     "regenerated the light along the way. Some forecasters expected that capacity to last a decade; it was fully used "
     "within eighteen months. TAT-8 was retired in 2002, by which time far larger fibre cables had taken its place.",
     "Makes every Telephone Network you own earn gold and greatly increases the yield of foreign trade routes in its "
     "own city. A sound investment for a wide trading empire; it must be built on the coast."),

    ('ALPHAGO_MATCH', "The AlphaGo Match",
     "In March 2016 the Go program AlphaGo, built by the London company DeepMind, played five games against Lee Sedol "
     "of South Korea, one of the strongest players of the modern era, at the Four Seasons Hotel in Seoul. Go had long "
     "been thought beyond the reach of computers, because it has vastly more possible positions than chess. AlphaGo "
     "combined deep neural networks, trained on human games and on millions of games against itself, with a tree "
     "search. It won the match four games to one before an online audience put at more than 200 million. Its 37th move in "
     "the second game, a play no professional would have chosen, changed how experts thought about the board; Lee's "
     "brilliant 78th move in the fourth game earned the only human win. The Korea Baduk Association awarded AlphaGo "
     "an honorary professional ninth dan, and the match is widely seen as the moment machine learning came of age.",
     "Every Artificial Intelligence Lab you own produces more research, and the host city gains research and culture. "
     "Worth staging once you have AI labs in several cities."),

    ('HUMAN_CONNECTOME', "Human Connectome Project",
     "The Human Connectome Project was launched by the United States National Institutes of Health, which in 2010 "
     "awarded about 40 million dollars to two research consortia, one led by Washington University in St. Louis and "
     "the University of Minnesota, the other by Massachusetts General Hospital and the University of California, Los "
     "Angeles. Its aim was to chart the wiring of the living human brain. Over five years the larger consortium "
     "scanned 1,200 healthy young adults, many of them twins and their siblings, with magnetic resonance imaging "
     "methods that trace bundles of nerve fibres and reveal which regions are active together. All of the data were "
     "released freely to researchers. In 2016 the project produced a map dividing each half of the cerebral cortex "
     "into 180 distinct areas, nearly a hundred of them not described before. Later studies extended the methods "
     "across the human lifespan and to disorders of the brain.",
     "Adds research to every Neuroscience Center and MRI Lab in your empire and gives its city free scientists and "
     "better health. Aim for it if you have built up medical research across many cities."),

    ('SPACEPORT_AMERICA', "Spaceport America",
     "Spaceport America, in the Jornada del Muerto desert basin of southern New Mexico, was the first spaceport in "
     "the world designed and built for commercial spaceflight. The state chose the site for its high elevation, dry "
     "weather, sparse population and the restricted airspace of the neighbouring White Sands Missile Range. Small "
     "suborbital rockets began flying from it in 2006, a runway some three kilometres long was completed in 2010, and "
     "the low, curving terminal and hangar designed by the British firm Foster and Partners was dedicated in October "
     "2011. Its anchor tenant, Virgin Galactic, carried its founder Richard Branson to the edge of space from the "
     "site in July 2021 and flew its first paying customers in 2023, years later than first promised. Built with "
     "more than 200 million dollars of public money, the spaceport is a wager that travel beyond the atmosphere can "
     "become an ordinary business.",
     "Brings in gold and tourism and speeds spaceship construction in its city. It can only be built by a city that "
     "has desert or scrub nearby and access to a launch site."),

    ('REPRAP_PROJECT', "RepRap Project",
     "The RepRap project, short for replicating rapid prototyper, was founded in 2005 by Adrian Bowyer, an "
     "engineering lecturer at the University of Bath in England. His aim was a cheap desktop machine that could print "
     "most of the plastic parts needed to build a copy of itself, with all of its designs given away under an "
     "open-source licence. The first model, named Darwin, was finished in 2007, and in May 2008 a Darwin produced a "
     "complete set of its own printable parts, which were assembled into a working child machine. Later designs "
     "called Mendel and Huxley were simpler and smaller. Because anyone could copy and improve them, RepRap printers "
     "spread quickly among hobbyists, and several of the companies that brought three-dimensional printing into "
     "homes, schools and workshops, among them MakerBot, Ultimaker and Prusa Research, began with RepRap designs.",
     "Places a free Makerspace in every one of your cities and speeds construction of 3D Printing Mills, with a "
     "strong flow of Great Engineer points. The more cities you have, the more it is worth."),

    ('KALUNDBORG_SYMBIOSIS', "Kalundborg Symbiosis",
     "At Kalundborg, a harbour town on the Danish island of Zealand, a group of neighbouring industries has spent "
     "decades turning one another's leftovers into raw materials. The arrangement began in 1961 with a pipeline "
     "bringing lake water to a new oil refinery, and in 1972 the refinery started piping surplus gas to a nearby "
     "plasterboard factory. Further links followed, each a private deal that saved both parties money: steam from "
     "the power station went to the refinery and to a pharmaceutical works, its waste heat warmed the town's homes, "
     "gypsum scrubbed from its flue gases replaced imported rock in the plasterboard plant, and sludge from "
     "fermentation became fertiliser for local farms. Nobody planned the network as a whole. Only in 1989 was it "
     "given the name industrial symbiosis, and it has since become the standard example of how a cluster of "
     "factories can cut its waste, water use and emissions together.",
     "Sharply reduces air and water pollution in its city while adding production, free engineers and health. Build "
     "it in your dirtiest industrial centre once several of your cities have Recycling Centers."),

    ('OSIRIS_REX', "OSIRIS-REx",
     "OSIRIS-REx was a NASA mission, led by the University of Arizona, to collect a sample from the near-Earth "
     "asteroid Bennu and bring it home. The spacecraft was launched from Cape Canaveral in September 2016 and arrived "
     "in December 2018 at Bennu, a dark, carbon-rich pile of rubble about 500 metres across whose surface proved far "
     "rougher than expected. After nearly two years of mapping, on 20 October 2020 it touched the surface "
     "for a few seconds with a sampling head on a long arm and fired a burst of nitrogen gas to sweep "
     "loose material into its collector. The sample capsule parachuted into the Utah desert on 24 September 2023 "
     "carrying 121.6 grams of dust and pebbles, about twice the mission's goal. Laboratories found water-bearing "
     "clays, salts and a rich mix of organic molecules, including amino acids, in material left over from the birth "
     "of the Solar System.",
     "A research wonder that also provides free scientists and speeds construction of Captured Asteroids and "
     "Asteroid Mines in all your cities. Take it when you are preparing to exploit the asteroids."),

    ('LIGO', "LIGO",
     "The Laser Interferometer Gravitational-Wave Observatory consists of two identical detectors in the United "
     "States, at Hanford in Washington state and Livingston in Louisiana, some 3,000 kilometres apart. "
     "Each is an L-shaped instrument with arms four kilometres long, kept under high vacuum, in which laser beams "
     "bounce between suspended mirrors. A passing gravitational wave stretches one arm and squeezes the other by "
     "about a thousandth of the width of a proton, and comparing the two sites separates a real signal from local "
     "noise. Conceived by Rainer Weiss, Kip Thorne and Ronald Drever and funded by the National Science Foundation, "
     "LIGO searched without success from 2002 to 2010. After a major upgrade it recorded, on 14 September 2015, the "
     "ripples from two black holes that had merged more than a billion years earlier, confirming a prediction Albert "
     "Einstein made in 1916. Weiss, Thorne and Barry Barish shared the 2017 Nobel Prize in Physics.",
     "Turns a physics city into a home for Great Scientists: more research, extra scientist slots and a faster great "
     "people rate. Pair it with a city that already has an Accelerator and runs many specialists."),

    ('CRISPR_TOOLKIT', "CRISPR Toolkit",
     "CRISPR is a method of editing genes borrowed from bacteria, which keep fragments of viral DNA in their genomes "
     "and use them to recognise and cut the genes of returning viruses. The repeated sequences involved were first "
     "noticed in 1987, and the Spanish microbiologist Francisco Mojica later proposed that they belong to a "
     "microbial immune system. In 2012 Emmanuelle Charpentier and Jennifer Doudna showed that one of its enzymes, "
     "Cas9, can be steered by a short piece of RNA to cut any chosen stretch of DNA, and within months others were "
     "using it in human and animal cells. Because a new target needs only a new guide RNA, the technique is far "
     "cheaper and quicker than earlier methods. It is used to study disease, improve crops and livestock, and treat "
     "patients; the first CRISPR-based therapy, for sickle cell disease, was approved in 2023. Charpentier and "
     "Doudna received the 2020 Nobel Prize in Chemistry.",
     "Improves health in all your cities and adds research to every Gene Farming Lab and Molecular Biology Lab, with "
     "a little extra food at home. Valuable for a wide empire that struggles with unhealthiness."),

    ('WORLD_WIDE_WEB', "World Wide Web",
     "The World Wide Web was invented by the British computer scientist Tim Berners-Lee at CERN, the European "
     "particle physics laboratory near Geneva. In March 1989 he proposed a system for linking documents held on "
     "different computers, and by the end of 1990, working with Robert Cailliau, he had written the first web server "
     "and the first browser on a NeXT workstation. The Web is not the Internet but a service carried by it, built "
     "on three simple ideas: an address for every document, a common language for writing pages, and a protocol for "
     "fetching them. On 30 "
     "April 1993 CERN released the software into the public domain, and in the same year the graphical Mosaic "
     "browser made the Web easy for ordinary people to use. Berners-Lee founded the World Wide Web Consortium in "
     "1994 to keep its standards open. Two decades later there were more than a billion websites.",
     "Every Computer Network you own produces extra research and culture, and the home city gains education. "
     "Excellent for a large, well-wired empire; it requires Computer Networks in several cities."),

    ('RADAR_SIGNATURE_RANGE', "Radar Signature Range",
     "A radar signature range is an outdoor test site where engineers measure how strongly an aircraft, missile or "
     "ship reflects radar. A scale model or a full-size mock-up is mounted on a tall pylon, often on a dry lake bed "
     "far from other reflecting objects, and illuminated by radars of different frequencies while it is slowly "
     "turned, so that its echo can be plotted from every direction. The United States Air Force opened its RATSCAT "
     "range at White Sands, New Mexico, in 1963. In 1976 competing stealth designs from Lockheed and Northrop were "
     "compared there, and Lockheed's faceted model returned so little energy that a new low-reflection pole had to be "
     "built, because the mount showed up more clearly than the aircraft. Measurements of this kind, together with "
     "computer prediction, shaped every later stealth aircraft, and such ranges remain among the most closely "
     "guarded of test sites.",
     "Stealth units built in this city begin with extra experience, and the range adds a little espionage. Build it "
     "in the city that produces your stealth aircraft; the Skunk Works requires one."),

    ('PLASMA_PHYSICS_LAB', "Plasma Physics Laboratory",
     "Plasma, a gas so hot that its atoms are stripped of their electrons, is the state of matter in which light "
     "nuclei can be made to fuse. Laboratories devoted to it grew out of the secret fusion programmes of the early "
     "1950s, among them Project Matterhorn at Princeton University, begun in 1951 under the astrophysicist Lyman "
     "Spitzer, and the Soviet work that produced the tokamak, a ring-shaped magnetic bottle. In 1958 the United "
     "States, Britain and the Soviet Union declassified their research at a conference in Geneva, and plasma physics "
     "became an open international science. When a British team confirmed in 1969 that a Russian tokamak had reached "
     "about ten million degrees, laboratories around the world adopted the design. Their machines, such as the Joint "
     "European Torus in England, which released 16 megawatts of fusion power in 1997, supplied the knowledge on which "
     "later reactors depend.",
     "A modest research building with a scientist slot for a city that already has a Physics Lab and a Laboratory. "
     "Several are required before the National Ignition Facility can be built."),

    ('COILGUN_PROVING_GROUND', "Coilgun Proving Ground",
     "A coilgun fires a projectile with magnetism instead of gunpowder: a row of electromagnet coils along the barrel "
     "is switched on and off in sequence, each pulling the projectile onward. The "
     "Norwegian physicist Kristian Birkeland patented such an electric cannon in 1901 and built several prototypes, "
     "but a public demonstration in the Norwegian capital in 1903 ended in a spectacular short circuit, and the "
     "venture found no buyers. The idea returned whenever switching and energy storage improved, and by the late "
     "twentieth century laboratory coilguns were launching sizeable projectiles from banks of capacitors. Unlike a "
     "railgun, a coilgun needs no sliding electrical contact with its projectile, so its barrel wears slowly, but "
     "timing many very large pulses of current to within millionths of a second is difficult. A proving ground "
     "provides the instrumented ranges, high-speed cameras and pulsed-power supplies needed to turn such experiments "
     "into dependable weapons.",
     "Dreadnought and siege units trained here gain experience, and Plasma Armor is built faster. Useful in a "
     "dedicated military production city that already has a Military Base."),

    ('LIFE_SUPPORT_DEMONSTRATOR', "Closed-Loop Life Support Demonstrator",
     "A closed-loop life support demonstrator is a sealed habitat on the ground in which a crew lives for weeks or "
     "months on air, water and food that are continually recycled, as they must be on a long space voyage. "
     "The Soviet BIOS-3 facility in Krasnoyarsk, completed in 1972, housed crews of up to three for as long as 180 "
     "days, with wheat and vegetables grown under lamps supplying oxygen and part of the diet. In 1997 four "
     "volunteers spent 91 days in a NASA test chamber in Houston, recycling their water and using "
     "wheat to help refresh the air. The European MELiSSA programme, begun in 1989, runs a pilot plant in Barcelona "
     "that links tanks of bacteria and algae with plant chambers. In Beijing, student crews lived in the Lunar "
     "Palace 1 facility for 370 days in 2017 and 2018, regenerating nearly all of their oxygen and water and much of "
     "their food.",
     "Provides some research, a scientist slot, a little health and cleaner water for a city that already has a "
     "Hydroponics Lab."),
]

BANNED_WORDS = re.compile(r"\b(stars?|stellar|interstellar|alien|aliens|galax(y|ies)|galactic|exoplanets?|light-years?|"
                          r"ftl|warp|faster-than-light|extraterrestrials?)\b", re.I)


def check_text():
    problems = []
    names = set()
    for suf, name, pedia, strat in TEXT:
        for label, s in (('name', name), ('pedia', pedia), ('strategy', strat)):
            try:
                s.encode('ascii')
            except UnicodeEncodeError:
                problems.append('%s %s: non-ASCII' % (suf, label))
            for ch in '%<>&[]"':
                if ch in s:
                    problems.append('%s %s: contains %r' % (suf, label, ch))
            if '  ' in s:
                problems.append('%s %s: double space' % (suf, label))
            m = BANNED_WORDS.search(s.replace('Virgin Galactic', 'Virgin G.'))   # real company name, kept on purpose
            if m:
                problems.append('%s %s: banned word %r' % (suf, label, m.group(0)))
        n = len(pedia.split())
        n2 = len(re.findall(r'[A-Za-z0-9]+', pedia))    # stricter count: hyphenated words and 1,200 count as several
        if not (90 <= n and n2 <= 160):
            problems.append('%s pedia: %d words by whitespace, %d by token (want 90-160 under both)' % (suf, n, n2))
        ns = len(re.findall(r'[.!?](\s|$)', strat))
        if not 1 <= ns <= 2:
            problems.append('%s strategy: %d sentences (want 1-2)' % (suf, ns))
        if re.search(r'\d', strat.replace('3D Printing', '').replace('D-T', '')):
            problems.append('%s strategy: quotes a number' % suf)
        names.add(name)
        print('%-28s pedia %3d words (%3d tokens), strategy %2d words' % (suf, n, n2, len(strat.split())))
    return problems


def main():
    problems = check_text()
    types = [b[1][0][1] for b in BUILDINGS]
    tsuf = [t[0] for t in TEXT]
    if [t.replace('BUILDING_HZ_', '') for t in types] != tsuf:
        problems.append('building list and text list differ in order or content')
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        return 1
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch HN: 14 Information-era World Wonders and 4 ordinary buildings '
           '(3 Information, 1 early Nanotech) -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b in BUILDINGS:
        emit(b, 2, out)
    out += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    for p in (B_PATH, T_PATH):
        d = os.path.dirname(p)
        if not os.path.isdir(d):
            os.makedirs(d)
    with open(B_PATH, 'wb') as f:
        f.write(NL.join(out).encode('ascii'))
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for suf, name, pedia, strat in TEXT:
        key = 'TXT_KEY_BUILDING_HZ_' + suf
        for k, v in ((key, name), (key + '_PEDIA', pedia), (key + '_STRATEGY', strat)):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    with open(T_PATH, 'wb') as f:
        f.write(NL.join(tx).encode('ascii'))
    print('wrote', B_PATH)
    print('wrote', T_PATH)
    return 0


if __name__ == '__main__':
    sys.exit(main())
