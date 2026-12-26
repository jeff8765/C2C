# -*- coding: utf-8 -*-
"""Generator for the Horizons batch HP staging files (Prehistoric era: 11 World Wonders, 8 ordinary buildings).
Writes the two deliverable XML files from the specs below so that boilerplate and key names cannot drift."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BATCH = 'HP'


# ---------------------------------------------------------------- tag helpers
def lst(tag, child, values):
    return (tag, [(child, v) for v in values])


def earth():
    return lst('MapCategoryTypes', 'MapCategoryType', ['MAPCATEGORY_EARTH'])


def trim(vals):
    vals = list(vals)
    while len(vals) > 1 and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(gold=0, research=0, culture=0, espionage=0):
    """CommerceChanges: gold, research, culture, espionage (trailing zeros dropped)."""
    return lst('CommerceChanges', 'iCommerce', [str(v) for v in trim([gold, research, culture, espionage])])


def yields(food=0, production=0, commerce_=0):
    """YieldChanges: food, production, commerce (trailing zeros dropped)."""
    return lst('YieldChanges', 'iYield', [str(v) for v in trim([food, production, commerce_])])


def flavors(*pairs):
    return ('Flavors', [('Flavor', [('FlavorType', f), ('iFlavor', str(n))]) for f, n in pairs])


def sources(*pairs):
    return ('PropertyManipulators', [('PropertySource', [
        ('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p), ('iAmountPerTurn', str(n))]) for p, n in pairs])


def properties(*pairs):
    return ('Properties', [('Property', [('PropertyType', p), ('iPropertyValue', str(n))]) for p, n in pairs])


def combat_xp(*pairs):
    return ('UnitCombatFreeExperiences', [('UnitCombatFreeExperience', [
        ('UnitCombatType', u), ('iExperience', str(n))]) for u, n in pairs])


def domain_xp(*pairs):
    return ('DomainFreeExperiences', [('DomainFreeExperience', [
        ('DomainType', d), ('iExperience', str(n))]) for d, n in pairs])


def domain_prod(*pairs):
    return ('DomainProductionModifiers', [('DomainProductionModifier', [
        ('DomainType', d), ('iProductionModifier', str(n))]) for d, n in pairs])


def unit_prod(*pairs):
    return ('UnitProductionModifiers', [('UnitProductionModifier', [
        ('UnitType', u), ('iProductionModifier', str(n))]) for u, n in pairs])


def or_terrain(*terrains):
    return ('PrereqOrTerrain', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', '1')]) for t in terrains])


def specialists(*pairs):
    return ('SpecialistCounts', [('SpecialistCount', [
        ('SpecialistType', s), ('iSpecialistCount', str(n))]) for s, n in pairs])


def tech_commerce(*rows):
    """rows: (tech, gold, research, culture) in hundredths (100 = +1)."""
    return ('TechCommerceChanges', [('TechCommerceChange', [
        ('TechType', r[0]),
        lst('CommercePercents', 'iCommercePercent', [str(v) for v in trim(r[1:])])]) for r in rows])


def bonus_yield(*rows):
    """rows: (bonus, food, production, commerce)."""
    return ('BonusYieldChanges', [('BonusYieldChange', [
        ('BonusType', r[0]),
        lst('YieldChanges', 'iYield', [str(v) for v in trim(r[1:])])]) for r in rows])


def cost(n, size, count, materials, complexity, hurry=100):
    return [('iCost', str(n)), ('iCostSizeModifier', str(size)), ('iCostCountModifier', str(count)),
            ('iCostMaterialsModifier', str(materials)), ('iCostComplexityModifier', str(complexity)),
            ('iHurryCostModifier', str(hurry))]


def to_ancient_customs():
    """The mod's sweep for Prehistoric camp facilities: obsolete at City Planning, folded into Ancient Customs."""
    return [('ObsoleteTech', 'TECH_CITY_PLANNING'), ('ObsoletesToBuilding', 'BUILDING_ANCIENT_CUSTOMS'),
            lst('ReplacementBuildings', 'BuildingType', ['BUILDING_ANCIENT_CUSTOMS'])]


def wonder(name, advisor, tech, gates, obsolete, costrow, effects, asset, flav, tail=(), power=None, sound=None):
    t = 'BUILDING_HZ_' + name
    rows = [('Type', t), ('iMaxGlobalInstances', '1'), earth(),
            ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
            ('Advisor', advisor), ('ArtDefineTag', 'ART_DEF_' + t), ('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + name)]
    if sound:
        rows.append(('ConstructSound', sound))
    rows.append(('fVisibilityPriority', '1'))
    rows.append(('PrereqTech', tech))
    rows.extend(gates)
    rows.append(('ObsoleteTech', obsolete))
    rows.extend(costrow)
    rows.extend(effects)
    rows.append(('iAsset', str(asset)))
    if power:
        rows.append(('iPower', str(power)))
    rows.append(flav)
    rows.append(('iConquestProb', '100'))
    rows.append(('bNukeImmune', '1'))
    rows.extend(tail)
    return rows


def regular(name, advisor, tech, gates, obsolete_rows, costrow, effects, flav, tail=()):
    t = 'BUILDING_HZ_' + name
    rows = [('Type', t), earth(),
            ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
            ('Advisor', advisor), ('ArtDefineTag', 'ART_DEF_' + t), ('fVisibilityPriority', '1'),
            ('PrereqTech', tech)]
    rows.extend(gates)
    rows.extend(obsolete_rows)
    rows.extend(costrow)
    rows.extend(effects)
    rows.append(flav)
    rows.extend(tail)
    return rows


# ---------------------------------------------------------------- the buildings
B = []

# ============================ World Wonders ============================

# 1. Laetoli Footprints - upright walkers on the open plain: experienced scouts.
B.append(wonder(
    'LAETOLI_FOOTPRINTS', 'ADVISOR_MILITARY', 'TECH_NOMADISM',
    gates=[or_terrain('TERRAIN_GRASSLAND', 'TERRAIN_PLAINS', 'TERRAIN_SCRUB')],
    obsolete='TECH_SEDENTARY_LIFESTYLE',
    costrow=cost(60, 1, 0, 0, 0),
    effects=[commerce(culture=1),
             combat_xp(('UNITCOMBAT_RECON', 2))],
    asset=2, power=1,
    flav=flavors(('FLAVOR_MILITARY', 4), ('FLAVOR_CULTURE', 3))))

# 2. Olduvai Gorge - cradle of the Oldowan toolkit: production and faster workers.
B.append(wonder(
    'OLDUVAI_GORGE', 'ADVISOR_ECONOMY', 'TECH_CHOPPING',
    gates=[lst('PrereqInCityBuildings', 'BuildingType', ['BUILDING_STONE_TOOL_MAKER'])],
    obsolete='TECH_COPPER_WORKING',
    costrow=cost(210, 2, 0, 1, 1),
    effects=[yields(production=2),
             ('iWorkerSpeedModifier', '15')],
    asset=4,
    flav=flavors(('FLAVOR_PRODUCTION', 8))))

# 3. Lion-Man of Hohlenstein - the first imagined being: culture that grows with the arts.
B.append(wonder(
    'LION_MAN', 'ADVISOR_CULTURE', 'TECH_SCRAPING',
    gates=[lst('PrereqInCityBuildings', 'BuildingType', ['BUILDING_STORYTELLER'])],
    obsolete='TECH_SCULPTURE',
    costrow=cost(210, 0, 0, 1, 2),
    effects=[commerce(culture=2),
             tech_commerce(('TECH_CARVING', 0, 0, 100), ('TECH_PETROGLYPHS', 0, 0, 100), ('TECH_PERSONAL_ADORNMENTS', 0, 0, 100)),
             specialists(('SPECIALIST_PRIEST', 1))],
    asset=4,
    flav=flavors(('FLAVOR_CULTURE', 8), ('FLAVOR_RELIGION', 2)),
    tail=[sources(('PROPERTY_EDUCATION', 1))]))

# 4. Schoningen Spears - planned big-game hunting: experienced hunters and throwers.
B.append(wonder(
    'SCHONINGEN_SPEARS', 'ADVISOR_MILITARY', 'TECH_SHARPENING',
    gates=[lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_HUNTING_INSTRUCTIONS', 'BUILDING_MASTER_HUNTER_TRADITION'])],
    obsolete='TECH_BRONZE_WORKING',
    costrow=cost(240, 0, 1, 1, 1),
    effects=[yields(food=1),
             combat_xp(('UNITCOMBAT_HUNTER', 2), ('UNITCOMBAT_THROWING', 2))],
    asset=3, power=3,
    flav=flavors(('FLAVOR_MILITARY', 8))))

# 5. Divje Babe Flute - the first instrument: a happier city and music in every camp.
B.append(wonder(
    'DIVJE_BABE_FLUTE', 'ADVISOR_CULTURE', 'TECH_PREHISTORIC_MUSIC',
    gates=[lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_MUSIC_HUT', 'BUILDING_PERCUSSION_INSTRUMENT_MAKER'])],
    obsolete='TECH_MUSICAL_NOTATION',
    costrow=cost(150, 0, 0, 0, 1),
    effects=[('iHappiness', '1'),
             commerce(culture=2),
             ('FreeBuilding', 'BUILDING_MUSIC_HUT')],
    asset=3,
    flav=flavors(('FLAVOR_CULTURE', 8), ('FLAVOR_GROWTH', 3))))

# 6. Sibudu Cave - bedding of insect-repelling leaves, and a long run of inventions: health.
B.append(wonder(
    'SIBUDU_CAVE', 'ADVISOR_GROWTH', 'TECH_COMPOSITE_TOOLS',
    gates=[or_terrain('TERRAIN_HILL', 'TERRAIN_PEAK')],
    obsolete='TECH_MASONRY',
    costrow=cost(300, 1, 0, 0, 1),
    effects=[('iHealth', '2'),
             commerce(research=1)],
    asset=5,
    flav=flavors(('FLAVOR_GROWTH', 8), ('FLAVOR_SCIENCE', 2)),
    tail=[sources(('PROPERTY_DISEASE', -5))]))

# 7. The Sahul Crossing - the first great sea voyage: coastal trade and experienced crews.
B.append(wonder(
    'SAHUL_CROSSING', 'ADVISOR_ECONOMY', 'TECH_RAFT_BUILDING',
    gates=[('bWater', '1'), ('iMinAreaSize', '10')],
    obsolete='TECH_SEAFARING',
    costrow=cost(336, 1, 1, 1, 2),
    effects=[yields(commerce_=2),
             ('iTradeRoutes', '1'),
             ('iTradeRouteModifier', '10'),
             domain_xp(('DOMAIN_SEA', 2))],
    asset=5, power=2,
    flav=flavors(('FLAVOR_GOLD', 6), ('FLAVOR_MILITARY', 2))))

# 8. Wonderwerk Hearth - the oldest tended fire: cooked food here, health in every camp.
B.append(wonder(
    'WONDERWERK_HEARTH', 'ADVISOR_GROWTH', 'TECH_NOCTURNALISM',
    gates=[lst('PrereqOrBuildings', 'BuildingType', ['BUILDING_FIRE_PIT', 'BUILDING_BONFIRE', 'BUILDING_IMU', 'BUILDING_CHARCOAL_BURNER'])],
    obsolete='TECH_CUISINE',
    costrow=cost(480, 1, 0, 1, 0),
    effects=[yields(food=3),
             ('iGlobalHealth', '1')],
    asset=6,
    flav=flavors(('FLAVOR_GROWTH', 10)),
    tail=[properties(('PROPERTY_FLAMMABILITY', 2))]))

# 9. Kilns of Dolni Vestonice - the first fired clay: artists.
B.append(wonder(
    'DOLNI_VESTONICE', 'ADVISOR_CULTURE', 'TECH_EARTH_OVEN',
    gates=[lst('PrereqBonuses', 'Bonus', ['BONUS_CLAY', 'BONUS_FINE_CLAY'])],
    obsolete='TECH_ORNAMENTATION',
    costrow=cost(480, 1, 1, 1, 2),
    effects=[commerce(gold=1, culture=3),
             specialists(('SPECIALIST_ARTIST', 1)),
             ('GreatPeopleUnitType', 'UNIT_ARTIST'),
             ('iGreatPeopleRateChange', '2')],
    asset=8,
    flav=flavors(('FLAVOR_CULTURE', 10)),
    tail=[properties(('PROPERTY_FLAMMABILITY', 2))]))

# 10. Nabta Playa - the desert calendar circle: research and the first great scientist points.
B.append(wonder(
    'NABTA_PLAYA', 'ADVISOR_SCIENCE', 'TECH_ARITHMETIC',
    gates=[or_terrain('TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB')],
    obsolete='TECH_CALENDAR',
    costrow=cost(444, 2, 1, 1, 1),
    effects=[commerce(research=2, culture=1),
             ('GreatPeopleUnitType', 'UNIT_SCIENTIST'),
             ('iGreatPeopleRateChange', '1')],
    asset=8, sound='AS2D_BUILD_STONEHENGE',
    flav=flavors(('FLAVOR_SCIENCE', 10)),
    tail=[sources(('PROPERTY_EDUCATION', 2), ('PROPERTY_TOURISM', 3))]))

# 11. Catalhoyuk - the great town without streets: a city that grows.
B.append(wonder(
    'CATALHOYUK', 'ADVISOR_GROWTH', 'TECH_MYSTICISM',
    gates=[('iPrereqPopulation', '6')],
    obsolete='TECH_CITY_PLANNING',
    costrow=cost(588, 3, 2, 1, 1),
    effects=[('iFoodKept', '20'),
             ('iHappiness', '1'),
             commerce(culture=4)],
    asset=10,
    flav=flavors(('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 4)),
    tail=[sources(('PROPERTY_TOURISM', 3))]))

# ============================ ordinary buildings ============================

# Trail Cairn - waymarks: a little commerce.
B.append(regular(
    'TRAIL_CAIRN', 'ADVISOR_ECONOMY', 'TECH_NOMADISM',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(10, 0, 1, 0, 0),
    effects=[yields(commerce_=1)],
    flav=flavors(('FLAVOR_GOLD', 3))))

# Hide Scraping Rack - cleaned hides: a little production and gold.
B.append(regular(
    'HIDE_SCRAPING_RACK', 'ADVISOR_ECONOMY', 'TECH_SCRAPING',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(35, 0, 1, 1, 0),
    effects=[yields(production=1),
             commerce(gold=1)],
    flav=flavors(('FLAVOR_PRODUCTION', 3), ('FLAVOR_GOLD', 3))))

# Chopping Ground - working timber: production, more with Wood.
B.append(regular(
    'CHOPPING_GROUND', 'ADVISOR_ECONOMY', 'TECH_CHOPPING',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(35, 1, 0, 0, 0),
    effects=[yields(production=1),
             bonus_yield(('BONUS_WOOD', 0, 1))],
    flav=flavors(('FLAVOR_PRODUCTION', 5))))

# Awl Maker's Hearth - bone awls, needles and beads: culture and learning by the fire.
B.append(regular(
    'AWL_MAKERS_HEARTH', 'ADVISOR_CULTURE', 'TECH_PIERCING',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(35, 0, 1, 1, 1),
    effects=[commerce(culture=1)],
    flav=flavors(('FLAVOR_CULTURE', 4), ('FLAVOR_SCIENCE', 2)),
    tail=[properties(('PROPERTY_FLAMMABILITY', 1)),
          sources(('PROPERTY_EDUCATION', 1))]))

# Spear Hardening Pit - fire-shaped spear points: melee experience.
B.append(regular(
    'SPEAR_HARDENING_PIT', 'ADVISOR_MILITARY', 'TECH_SHARPENING',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(40, 0, 1, 0, 0),
    effects=[combat_xp(('UNITCOMBAT_MELEE', 1))],
    flav=flavors(('FLAVOR_MILITARY', 6)),
    tail=[properties(('PROPERTY_FLAMMABILITY', 1))]))

# Hafting Bench - stone heads on wooden hafts: quicker hafted-weapon units.
B.append(regular(
    'HAFTING_BENCH', 'ADVISOR_MILITARY', 'TECH_COMPOSITE_TOOLS',
    gates=[], obsolete_rows=to_ancient_customs(),
    costrow=cost(50, 0, 1, 1, 1),
    effects=[unit_prod(('UNIT_STONE_MACEMAN', 10), ('UNIT_STONE_AXEMAN', 10), ('UNIT_STONE_SPEARMAN', 10),
                       ('UNIT_OBSIDIAN_MACEMAN', 10), ('UNIT_OBSIDIAN_AXEMAN', 10), ('UNIT_OBSIDIAN_SPEARMAN', 10),
                       ('UNIT_OBSIDIAN_SWORDSMAN', 10))],
    flav=flavors(('FLAVOR_MILITARY', 5), ('FLAVOR_PRODUCTION', 2))))

# Raft Landing - coast or river: a little food, quicker water units.
B.append(regular(
    'RAFT_LANDING', 'ADVISOR_GROWTH', 'TECH_RAFT_BUILDING',
    gates=[('bWater', '1'), ('bRiver', '1')],
    obsolete_rows=[('ObsoleteTech', 'TECH_CITY_PLANNING')],
    costrow=cost(56, 1, 1, 1, 1),
    effects=[yields(food=1),
             domain_prod(('DOMAIN_SEA', 10))],
    flav=flavors(('FLAVOR_GROWTH', 4), ('FLAVOR_MILITARY', 2))))

# Night Watch Fire - a fire kept through the night: less crime, criminals caught; costs upkeep.
B.append(regular(
    'NIGHT_WATCH_FIRE', 'ADVISOR_MILITARY', 'TECH_NOCTURNALISM',
    gates=[],
    obsolete_rows=[('ObsoleteTech', 'TECH_LAW_ENFORCEMENT')],
    costrow=cost(80, 0, 1, 0, 0),
    effects=[commerce(gold=-1),
             ('iInvestigation', '5')],
    flav=flavors(('FLAVOR_MILITARY', 3), ('FLAVOR_GROWTH', 2)),
    tail=[properties(('PROPERTY_FLAMMABILITY', 2)),
          sources(('PROPERTY_CRIME', -5))]))


# ---------------------------------------------------------------- the text
T = {}

T['LAETOLI_FOOTPRINTS'] = ('Laetoli Footprints',
    "About 3.66 million years ago a volcano in what is now northern Tanzania dusted the plain at Laetoli with fine ash. "
    "A light rain turned the ash to something like wet cement, and across it walked three upright hominins: two side by side, "
    "and a third stepping in the tracks of the larger. More ash fell and sealed the trail. Mary Leakey's team uncovered it in 1978 - "
    "about seventy prints running for some 27 metres. The feet that made them had a heel that struck the ground first, an arch, "
    "and a big toe in line with the others, so their owners, probably Australopithecus afarensis, walked much as we do. "
    "The trail proved that our ancestors stood and walked on two legs long before they had large brains or made stone tools.",
    "Recon units trained in this city start with experience, and the site adds a little culture when your camp has almost none. "
    "Build it early if you mean to explore widely; it needs grassland, plains or scrub nearby and is lost at Sedentary Lifestyle.")

T['OLDUVAI_GORGE'] = ('Olduvai Gorge',
    "Olduvai Gorge is a steep ravine some 48 kilometres long, cut through the eastern Serengeti plain in northern Tanzania. "
    "Its walls expose layers of lake sediment and volcanic ash that record almost two million years of life beside a vanished lake. "
    "Louis and Mary Leakey searched the gorge for decades. In 1959 Mary found the skull of a robust hominin, now called "
    "Paranthropus boisei, and a year later the team recovered the first remains of Homo habilis, 'handy man'. With the bones lay "
    "simple stone tools - cobbles with a few flakes struck off to leave a cutting edge - which gave their name to the Oldowan, "
    "the oldest widespread toolmaking tradition. The ash layers could be dated by radioactive decay, and they gave early human "
    "evolution its first firm timescale.",
    "Adds production to the city and lets every worker of your tribe finish improvements faster. It needs a Stone Tool Maker "
    "in the city and becomes obsolete with Copper Working.")

T['LION_MAN'] = ('Lion-Man of Hohlenstein',
    "The Lion-Man is a figure 31 centimetres tall, carved from a mammoth tusk about 40,000 years ago: a human body standing "
    "upright, with the head of a cave lion. Its fragments were dug out of the Hohlenstein-Stadel cave in the Swabian Jura of "
    "southern Germany in August 1939, days before war ended the excavation, and lay unrecognised in a museum box for thirty "
    "years until they were pieced together. It is the oldest known sculpture of a creature that does not exist. Whoever made it "
    "could picture something never seen and hold that image through the long work of shaping ivory with stone tools - by modern "
    "experiment, well over three hundred hours. The surface is worn smooth by handling, and the figure was found in a small "
    "chamber deep in the cave, apart from the living area.",
    "A steady source of early culture that grows as you learn Carving, Petroglyphs and Personal Adornments, with room for one "
    "priest and a little education. It needs a Storyteller in the city.")

T['SCHONINGEN_SPEARS'] = ('Schoningen Spears',
    "Between 1994 and 1999, archaeologists working ahead of an open-cast coal mine at Schoningen in northern Germany found a "
    "set of wooden spears preserved in the mud of an ancient lakeshore. Estimates of their age run from about 200,000 to 300,000 "
    "years; either way they are the oldest complete hunting weapons known. Most were cut from slender spruce trunks about two "
    "metres long, with the point shaped from the hard base of the tree and the weight set forward like a modern javelin. Around "
    "them lay the butchered bones of many wild horses. The makers lived long before our own species reached Europe, and their "
    "spears ended an old argument: these people were not scavengers but hunters who planned ahead, shaped their weapons with "
    "care and worked together to bring down large, fast prey.",
    "Hunters and throwing units trained in this city start with extra experience, and the city gains a little food. "
    "It needs Hunting Instructions in the city and becomes obsolete with Bronze Working.")

T['DIVJE_BABE_FLUTE'] = ('Divje Babe Flute',
    "In 1995 the archaeologist Ivan Turk, digging in the Divje Babe cave above the Idrijca river in western Slovenia, found "
    "the thighbone of a young cave bear pierced by a row of round holes. It lay near a hearth in a layer left by Neanderthals "
    "between about 50,000 and 60,000 years ago. If the holes were made on purpose, the bone is a flute and the oldest musical "
    "instrument yet found - and proof that Neanderthals made music. Not everyone accepts this. Some researchers argue that the "
    "holes are tooth marks left by a hyena or another carnivore; others reply that their size and spacing fit a playable "
    "instrument, and replicas have been played. The bone is kept in the National Museum of Slovenia in Ljubljana. The oldest "
    "undisputed flutes, made of bird bone and mammoth ivory, come from caves in southern Germany and are about 40,000 years old.",
    "Makes the city happier and more cultured and puts a free Music Hut in every city you own. It needs a Music Hut or a "
    "Percussion Instrument Maker in the city.")

T['SIBUDU_CAVE'] = ('Sibudu Cave',
    "Sibudu is a rock shelter in a sandstone cliff above the uThongathi River in KwaZulu-Natal, South Africa, about fifteen "
    "kilometres from the Indian Ocean. People returned to it again and again between roughly 77,000 and 38,000 years ago, and "
    "its layers hold a remarkable run of early inventions. The oldest levels contain bedding of sedges and rushes topped with "
    "aromatic leaves that repel insects, renewed from time to time and sometimes burned to clear out pests. Later come stone "
    "points whose damage and glue traces suggest they tipped arrows some 64,000 years ago, a bone needle, and compound "
    "adhesives cooked from plant gum and red ochre to fix stone tools to their handles. Making such glue means following many "
    "steps in the right order and judging the heat of a fire - evidence of planning and abstract thought of a thoroughly "
    "modern kind.",
    "A health wonder: it makes the city healthier, steadily reduces disease there and adds a little research. It can only be "
    "built where hills or peaks lie within the city's reach.")

T['SAHUL_CROSSING'] = ('The Sahul Crossing',
    "During the last ice age so much water was locked up in glaciers that Australia, New Guinea and Tasmania were joined in a "
    "single continent, which geologists call Sahul. Even then it was never linked to Asia. Between the two lay the islands of "
    "Wallacea, divided by deep channels that stayed open sea, and any route across required a chain of voyages, at least one "
    "of them some seventy kilometres or more. People made that crossing at least 50,000 years ago, and evidence from northern "
    "Australia may push it back to 65,000. No boat or raft of the time survives, but the settlers came in numbers large enough "
    "to found a lasting population, which points to families crossing on purpose rather than castaways. It is the earliest "
    "great sea crossing by modern humans that we can be sure of, and it opened a continent no human had seen.",
    "For a city on the sea coast: extra commerce, one more trade route with better income from all its routes, and experience "
    "for the water units built there. Build it in the seaside city that will be your first port.")

T['WONDERWERK_HEARTH'] = ('Wonderwerk Hearth',
    "Wonderwerk Cave runs about 140 metres into a hillside near Kuruman in South Africa's Northern Cape. Deep inside, some "
    "thirty metres from the entrance, excavators found a layer about one million years old containing the ash of grasses and "
    "leaves and scraps of burnt bone, lying among handaxes of the kind made by Homo erectus. Seen under the microscope the ash "
    "had not been washed or blown in, and that far from daylight a bush fire is not a likely cause. Published in 2012, it is "
    "the oldest secure evidence that early humans tended fire where they lived. Fire changed what it meant to be human. Cooking "
    "drew more nourishment from the same food and made it safer; flames kept the cold and the big cats at a distance; and "
    "firelight added hours to the day, when work was over and people could sit and talk.",
    "Adds food to the city and health to every city you own. It needs a Fire Pit or one of the later fire buildings in the "
    "city, and is superseded when you learn Cuisine.")

T['DOLNI_VESTONICE'] = ('Kilns of Dolni Vestonice',
    "On the slopes below the Pavlov Hills in Moravia, in today's Czech Republic, mammoth hunters camped between about 29,000 "
    "and 25,000 BC. Among their huts archaeologists found something no one expected from the Ice Age: kilns, and around them "
    "thousands of fragments of fired clay. The best-known piece, a figure of a woman eleven centimetres tall discovered in "
    "1925, is among the oldest ceramic objects known; with it came small bears, lions, mammoths and owls modelled from the "
    "local loess. These people were firing clay thousands of years before anyone made a pot. Many figurines had shattered in "
    "the heat, and some researchers think that was the point - wet clay placed in the fire to burst before an audience. One "
    "figure still carries the fingerprint of a child who handled it before it was fired.",
    "A wonder for a city of artists: culture and a little gold, a place for one artist and great artist points. You must have "
    "Clay or Fine Clay to build it.")

T['NABTA_PLAYA'] = ('Nabta Playa',
    "Nabta Playa is a dry basin in the Nubian Desert of southern Egypt, about a hundred kilometres west of Abu Simbel. Some ten "
    "thousand years ago the summer monsoon reached this far north and each year filled the basin with a shallow lake. Cattle "
    "herders gathered at its edge, dug deep wells, and buried cattle under mounds of stone. Nearly seven thousand years ago they "
    "set up a ring of upright sandstone slabs barely four metres across, with pairs of taller stones forming sightlines. One "
    "line runs north to south; another points to where the sun rose at midsummer, the season when the rains came. Larger "
    "standing stones were set in rows across the basin. Described by Fred Wendorf and the astronomer J. McKim Malville in 1998, "
    "the circle is among the oldest known devices for marking the turn of the year, older than Stonehenge by more than a "
    "thousand years.",
    "Your first source of great scientist points, with research and steadily rising education besides. It can only be raised "
    "where desert, dunes or scrub lie within the city's reach, and the Calendar makes it obsolete.")

T['CATALHOYUK'] = ('Catalhoyuk',
    "Catalhoyuk stood on the Konya Plain of central Anatolia, in modern Turkey, and was lived in for well over a thousand "
    "years from about 7400 BC. At its height several thousand people lived there, yet it had no streets. Its mud-brick houses "
    "were built wall against wall in a solid block, and people came and went across the flat roofs, climbing down a ladder "
    "through a hole that also let out the smoke of the hearth. Inside, walls were plastered and replastered, painted with "
    "hunting scenes and patterns, and set with the horned skulls of wild bulls. The dead were buried beneath the sleeping "
    "platforms. Nothing marks out a palace, a temple or a rich quarter: every household stored its own food and looked much "
    "like its neighbours. First excavated by James Mellaart in the 1960s and later by Ian Hodder, the site became a World "
    "Heritage Site in 2012.",
    "A wonder for your largest settlement: the city keeps part of its food store each time it grows, and gains happiness and "
    "culture. It needs a good-sized population, and City Planning makes it obsolete.")

T['TRAIL_CAIRN'] = ('Trail Cairn',
    "A cairn is a heap of stones piled up by hand, and it is among the simplest and most lasting marks people leave on a "
    "landscape. The word comes from the Scottish Gaelic 'carn'. Travellers have raised cairns for as long as there have been "
    "paths to follow: to show the line of a trail across open ground where there is nothing else to steer by, to mark a ford, "
    "a pass, a spring or a cache of food, and to guide the way home in snow or mist. In the Arctic the Inuit build them in "
    "forms called inuksuit; in mountains and deserts across the world herders and walkers still add a stone as they pass. "
    "Because a cairn is only stacked rock it is almost impossible to date, but people who move with the seasons cannot do "
    "without such signs.",
    "A cheap first building that adds a little commerce from the day your tribe starts to move about. Worth its small cost "
    "in any camp.")

T['HIDE_SCRAPING_RACK'] = ('Hide Scraping Rack',
    "A fresh hide rots within days unless it is cleaned. The skin is pegged out on the ground or laced into a wooden frame, "
    "and the fat and flesh are scraped from the inner side with a stone edge; the hair may be scraped from the outer side as "
    "well. Stone scrapers are among the most common tools on sites of the last few hundred thousand years, and wear on their "
    "edges, seen under the microscope, shows that many were used on hides. Neanderthals in south-western France also made "
    "lissoirs, smoothing tools ground from deer ribs, about 50,000 years ago; leather workers use the same kind of tool today "
    "to burnish a hide and make it supple and resistant to water. Cleaned and softened skins became clothing, bedding, bags, "
    "straps and the coverings of shelters.",
    "A simple workplace that adds a little production and gold. Build it once the more urgent food and storage buildings are "
    "in place.")

T['CHOPPING_GROUND'] = ('Chopping Ground',
    "The chopper is the oldest kind of heavy tool: a cobble with flakes knocked from one end to leave a stout, jagged edge. It "
    "will hack through a branch, split a long bone for its marrow or grub out a root, and for more than a million years it and "
    "the later handaxe were the main means of working wood. Wood itself seldom survives, so the evidence is mostly indirect - "
    "plant residues and wear on stone edges - but a few finds are direct. At Kalambo Falls in Zambia, waterlogged ground "
    "preserved two logs that had been shaped and notched to fit together about 476,000 years ago, the oldest known wooden "
    "structure. A place set aside for chopping, with its stump, its litter of chips and its heavy stones kept to hand, turned "
    "fallen timber into firewood, poles, digging sticks and spear shafts.",
    "Adds production, and more if the city has Wood. A sound early build for any camp, best where timber is already being "
    "gathered.")

T['AWL_MAKERS_HEARTH'] = ("Awl Maker's Hearth",
    "An awl is a pointed tool of bone or antler for piercing holes in hide, so that pieces can be laced together with sinew "
    "or thong. Bone awls about 75,000 years old come from Blombos Cave in South Africa, found with shell beads that had been "
    "pierced and strung. The eyed needle followed: one of the oldest, some 50,000 years old, was found in Denisova Cave in "
    "Siberia. Awl and needle look like small things, but they made fitted clothing possible - trousers, sleeves, hoods and "
    "boots sewn close enough to keep out the wind - and with it life in the coldest lands of the Ice Age. The work was fine "
    "and slow, done sitting down, in good light and near warmth. Splitting, grinding and polishing slivers of bone was a skill "
    "that the young learned by watching at the fireside.",
    "Adds a little culture and slowly raises education in the city. A cheap way to start your borders and your learning "
    "growing.")

T['SPEAR_HARDENING_PIT'] = ('Spear Hardening Pit',
    "The oldest spears were simply sharpened poles. The tip of one made of yew, about 400,000 years old, was found at "
    "Clacton-on-Sea in England in 1911, and a complete yew spear some 125,000 years old lay among the bones of an elephant at "
    "Lehringen in Germany. Hunters in many parts of the world are known to have held a wooden point in the fire, turning it in "
    "the embers and scraping away the char. Modern tests show that this makes the surface a little harder but the wood more "
    "brittle; the real gain may be that charring makes a point much quicker to shape with a stone edge. Either way the fire "
    "pit became a place of weapon making, and of the talk about hunts past and hunts to come that went with it.",
    "Melee units trained in the city start with a little experience. Build it in the camp that trains your warriors.")

T['HAFTING_BENCH'] = ('Hafting Bench',
    "Hafting means fixing a stone head to a handle or shaft, and it turned a tool held in the fist into an axe, a mace or a "
    "spear with far more reach and force. It is also the first technology to combine several materials - stone, wood, binding "
    "and glue - each prepared separately and then assembled. Stone points from Kathu Pan in South Africa, around 500,000 years "
    "old, carry damage suggesting they were mounted as spear tips. Neanderthals fixed their flints with tar distilled from "
    "birch bark, which they were making in Italy some 200,000 years ago, and lashed the join with sinew or plant fibre. A "
    "hafted tool could be repaired: when the head broke or wore out it was cut free and a new one set in the old handle, so "
    "the hafter's bench was seldom idle.",
    "Speeds the training of stone-headed and obsidian-edged macemen, axemen, spearmen and swordsmen in the city. Build it "
    "where you raise your fighters.")

T['RAFT_LANDING'] = ('Raft Landing',
    "No one knows when the first raft was launched, because rafts are made of things that rot: logs, bamboo or bundles of "
    "reeds, lashed together with vine or hide. The evidence is where people turned up. Humans reached Australia across open "
    "sea at least 50,000 years ago, and obsidian from the island of Melos was being carried to the Greek mainland some 13,000 "
    "years ago. The oldest boat that survives is a dugout pine log from Pesse in the Netherlands, about 10,000 years old. A "
    "raft needs little skill to build and will carry a family, a kill or a load of flint across water that would otherwise be "
    "a barrier. A landing - a firm, gently shelving bank where rafts could be hauled out, loaded and repaired - made a river "
    "into a road.",
    "For a city on the coast or beside a river: adds a little food and speeds the building of water units. A useful first "
    "step toward the sea.")

T['NIGHT_WATCH_FIRE'] = ('Night Watch Fire',
    "Darkness was the dangerous time. Lions, leopards and hyenas hunt by night, and a sleeping camp is easy to raid. A fire "
    "kept burning through the night gave light to see by, held most predators back and gave the watcher a place to sit. "
    "Studies of living hunter-gatherers suggest the watch often keeps itself: among the Hadza of Tanzania, researchers who "
    "tracked a camp of some thirty adults for twenty nights found only eighteen minutes in which everybody was asleep at once, "
    "because young and old naturally sleep at different hours. Night was also when stories were told. Among the Ju/'hoansi of "
    "southern Africa, daytime talk is mostly about practical matters and complaints, but most firelight talk is storytelling. "
    "The watch fire guarded the camp and held it together.",
    "Lowers crime in the city and helps your law enforcement units catch criminals, at a small cost in gold. Build it when "
    "rogues and thieves begin to trouble a growing camp.")


# ---------------------------------------------------------------- writers
def render(node, depth):
    tag, val = node
    pad = '\t' * depth
    if isinstance(val, list):
        out = ['%s<%s>' % (pad, tag)]
        for c in val:
            out.extend(render(c, depth + 1))
        out.append('%s</%s>' % (pad, tag))
        return out
    return ['%s<%s>%s</%s>' % (pad, tag, val, tag)]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def main():
    lines = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch %s: Prehistoric era - 11 World Wonders (early human sites) and 8 ordinary camp buildings -->' % BATCH,
             '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
             '\t<BuildingInfos>']
    names = []
    for rows in B:
        t = rows[0][1]
        names.append(t[len('BUILDING_HZ_'):])
        seen = set()
        for r in rows:
            assert r[0] not in seen, (t, r[0])
            seen.add(r[0])
        lines.append('\t\t<BuildingInfo>')
        for r in rows:
            lines.extend(render(r, 3))
        lines.append('\t\t</BuildingInfo>')
    lines += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p1 = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH)
    os.makedirs(os.path.dirname(p1), exist_ok=True)
    data = '\n'.join(lines)
    data.encode('ascii')
    with open(p1, 'w', encoding='ascii', newline='\n') as fh:
        fh.write(data)

    assert sorted(names) == sorted(T.keys()), (set(names) ^ set(T.keys()))
    tl = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    report = []
    for n in names:
        name, pedia, strat = T[n]
        for suffix, text in (('', name), ('_PEDIA', pedia), ('_STRATEGY', strat)):
            text = re.sub(r'\s+', ' ', text).strip()
            text.encode('ascii')
            assert '%' not in text and '[' not in text and ']' not in text, (n, suffix)
            assert '<' not in text and '>' not in text and '&' not in text, (n, suffix)
            tl += ['\t<TEXT>', '\t\t<Tag>TXT_KEY_BUILDING_HZ_%s%s</Tag>' % (n, suffix), '\t\t<English>%s</English>' % esc(text), '\t</TEXT>']
        wp = len(pedia.split())
        ws = len(strat.split())
        sent = len(re.findall(r'[.!?](?:\s|$)', strat))
        digits = bool(re.search(r'\d', strat))
        flag = '' if 90 <= wp <= 160 else '   <-- PEDIA LENGTH'
        if sent > 2:
            flag += '   <-- STRATEGY SENTENCES'
        if digits:
            flag += '   <-- STRATEGY HAS NUMBER'
        report.append('%-22s pedia %3d words, strategy %2d words / %d sentences%s' % (n, wp, ws, sent, flag))
    tl += ['</Civ4GameText>', '']
    p2 = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH)
    os.makedirs(os.path.dirname(p2), exist_ok=True)
    data = '\n'.join(tl)
    data.encode('ascii')
    with open(p2, 'w', encoding='ascii', newline='\n') as fh:
        fh.write(data)
    print('\n'.join(report))
    print('wrote', p1)
    print('wrote', p2)


if __name__ == '__main__':
    main()
