# -*- coding: ascii -*-
"""Generator for Horizons batch QF (round 4 "Curiosities"): Follies - whimsical wonders from Rome to the Solar System.

    python gen_qf.py

One data table (SPEC) -> the building XML, the game text XML and the art request TSV, plus a self-check printout.
Edit here, then re-run; do not hand-edit the generated files.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(QF))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

EARTH = ['MAPCATEGORY_EARTH']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']


def earth_cost(tech, kind):
    """The validator's cost table: base cost of the tech column x6 for a World Wonder, x2 for a National Wonder."""
    return COST_BASE[R['techs'][tech]['x']] * (6 if kind == 'WW' else 2)


# ------------------------------------------------------------------ XML value helpers (FW / HC pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: an OR list, CONTINUOUS requirement
    return ('raw', [('Bonus', b) for b in items])


def bonus_prod(pairs):
    return ('raw', [('BonusProductionModifier', [('BonusType', b), ('iProductonModifier', n)]) for b, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def bonus_health(pairs):
    return ('raw', [('BonusHealthChange', [('BonusType', b), ('iHealthChange', h)]) for b, h in pairs])


def bonus_commerce100(pairs):                 # flat commerce in hundredths per bonus the city has (CvCity::getBuildingCommerce100)
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def terrains(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n, double=True):
    out = [('CommerceChanges', commerce(0, 0, n))]
    if double:                                # culture doubles after 1000 years, as most core Earth wonders do
        out.append(('CommerceChangeDoubleTimes', commerce(0, 0, 1000)))
    return out


FRUITS = ['BONUS_APPLE', 'BONUS_BANANA', 'BONUS_COCONUT', 'BONUS_DATES', 'BONUS_FIG', 'BONUS_GRAPES', 'BONUS_LEMONS',
          'BONUS_MANGO', 'BONUS_MELONS', 'BONUS_PAPAYA', 'BONUS_POMEGRANATE', 'BONUS_PRICKLY_PEAR', 'BONUS_FRUIT']

# ------------------------------------------------------------------ the spec
# key = Type without BUILDING_; kind WW / NW; sizes = iCost Size/Count/Materials/Complexity ratings (descriptive only);
# gates / eff = ordered (tag, value) lists; gp = (great person unit, points) or None; props = per-turn property sources;
# space = orbital house rules (iHurryCostModifier 10000, iAsset 20, explicit house cost).
SPEC = []


def W(**k):
    SPEC.append(k)


# ======================================================================================= CLASSICAL
W(key='HZ_TOMB_OF_EURYSACES', kind='WW', name='Tomb of Eurysaces the Baker', tech='TECH_CONCRETE', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 1),
  gates=[('iPrereqPopulation', 3), ('PrereqOrBuildings', blist(['BUILDING_BAKERY', 'BUILDING_FOOD_MANUFACTURING_DISTRICT']))],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_CEMENT', 50)]))] + culture(2) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_BAKERY', (0, 0, 1)), ('BUILDING_FOOD_MANUFACTURING_DISTRICT', (0, 0, 1))]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 3)], flav=[('CULTURE', 6), ('GROWTH', 2)], nuke=True)

W(key='HZ_BRONZE_IMMORTAL', kind='WW', name='The Bronze Immortal', tech='TECH_ANCIENT_MEDICINE', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 1), obsolete='TECH_MEDICINE',
  gates=[('iPrereqPopulation', 3)],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_BRONZE_WARES', 50)])), ('iHealth', 2),
       ('BonusHealthChanges', bonus_health([('BONUS_JADE', 2)]))] + culture(2),
  gp=('UNIT_DOCTOR', 1), props=[('TOURISM', 3)], flav=[('GROWTH', 6), ('CULTURE', 2)], nuke=False)

W(key='HZ_REVOLVING_DINING_ROOM', kind='WW', name="Nero's Revolving Dining Room", tech='TECH_WATERWHEELS', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_PALACE', 'BUILDING_FORBIDDEN_PALACE']))],
  eff=[('iHappiness', 3), ('iMaintenanceModifier', 25)] + culture(3),
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 4)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=False)

# ======================================================================================= MEDIEVAL
W(key='HZ_CROOKED_SPIRE', kind='WW', name='The Crooked Spire', tech='TECH_ARCHITECTURE', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 3)],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_LEAD_INGOTS', 50)]))] + culture(3),
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('CRIME', -20), ('TOURISM', 4)], flav=[('CULTURE', 5), ('GROWTH', 2)], nuke=True)

# ======================================================================================= RENAISSANCE
W(key='HZ_HELLBRUNN_TRICK_FOUNTAINS', kind='WW', name='Trick Fountains of Hellbrunn', tech='TECH_FREE_ARTISTRY',
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 3), ('bFreshWater', 1)],
  eff=[('iHappiness', 2), ('BuildingHappinessChanges', bhappy([('BUILDING_PALACE', 1)]))] + culture(3),
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 6)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True)

W(key='HZ_DUNMORE_PINEAPPLE', kind='WW', name='The Dunmore Pineapple', tech='TECH_BOTANY', adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 1),
  gates=[('iPrereqPopulation', 3), ('PrereqBonuses', bonus_or(FRUITS))],
  eff=culture(3) + [('BonusCommercePercentChanges', bonus_commerce100([(b, (100,)) for b in FRUITS]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True)

# ======================================================================================= INDUSTRIAL
W(key='HZ_ORNAMENTAL_HERMITAGE', kind='NW', name='Ornamental Hermitage', tech='TECH_ROMANTICISM', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_TAVERN', 'BUILDING_PUB', 'BUILDING_DIVE_BAR']))],
  eff=[('CommerceChanges', commerce(0, 0, 2)),
       ('BuildingHappinessChanges', bhappy([('BUILDING_TAVERN', 1), ('BUILDING_PUB', 1), ('BUILDING_DIVE_BAR', 1)]))],
  gp=None, props=[('TOURISM', 2)], flav=[('GROWTH', 5), ('CULTURE', 2)], nuke=False)

W(key='HZ_WINCHESTER_HOUSE', kind='WW', name="Sarah Winchester's House", tech='TECH_ELECTRICITY', adv='ADVISOR_MILITARY',
  sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 3)],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_PRIME_TIMBER', 50)])), ('iEspionageDefense', 30)] + culture(3),
  gp=('UNIT_GREAT_SPY', 2), props=[('TOURISM', 6)], flav=[('ESPIONAGE', 6), ('CULTURE', 2)], nuke=True)

W(key='HZ_CHEVALS_IDEAL_PALACE', kind='WW', name="Cheval's Ideal Palace", tech='TECH_IMPRESSIONISM', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_POST_OFFICE']))],
  eff=[('BonusProductionModifiers', bonus_prod([('BONUS_STONE', 50)])), ('iWorkerSpeedModifier', 20)] + culture(4),
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('PRODUCTION', 3)], nuke=True)

# ======================================================================================= ATOMIC
W(key='HZ_BIG_DUCK', kind='NW', name='The Big Duck', tech='TECH_CONSUMERISM', adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 2)), ('FreeBuilding', 'BUILDING_FLOCKS_OF_DUCK')],
  gp=None, props=[('TOURISM', 4)], flav=[('GROWTH', 4), ('GOLD', 2)], nuke=False)

W(key='HZ_ROCK_GARDEN_CHANDIGARH', kind='WW', name='Rock Garden of Chandigarh', tech='TECH_RECYCLING', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_RECYCLING_CENTER']))],
  eff=culture(6) + [('GlobalBuildingExtraCommerces', gbec([('BUILDING_RECYCLING_CENTER', (0, 0, 2))]))],
  gp=('UNIT_ARTIST', 2), props=[('AIR_POLLUTION', -10), ('WATER_POLLUTION', -10), ('TOURISM', 8)],
  flav=[('CULTURE', 6), ('GROWTH', 3)], nuke=True)

# ======================================================================================= STELLAR (orbital house rules)
W(key='HZ_RUSSELLS_TEAPOT', kind='WW', name="Russell's Teapot", tech='TECH_COSMIC_PERSPECTIVE', adv='ADVISOR_CULTURE',
  sizes=(3, 0, 1, 2), space=True, cost=35755, cats=DEEP,
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_INNER_SOLAR_SYSTEM'])),
         ('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_DEEP_SPACE']))],
  eff=[('iGlobalHappiness', 1), ('iGlobalHealth', 1), ('CommerceChanges', commerce(0, 0, 20))],
  gp=None, props=[], flav=[('CULTURE', 4), ('GROWTH', 4)], nuke=False)


# ------------------------------------------------------------------ text: (pedia, strategy)
T = {}
T['HZ_TOMB_OF_EURYSACES'] = (
    "Outside the gate of Rome now called Porta Maggiore stands the tomb of Marcus Vergilius Eurysaces, built between "
    "about 50 and 20 BC. Eurysaces was a baker and a contractor, probably a freed slave who had grown rich on bread, "
    "and he made sure nobody would forget it. The walls of his tomb are pierced by rows of round openings thought to "
    "show kneading basins or grain measures, and a frieze along the top shows the whole business: grain delivered and "
    "recorded, ground and sifted, dough kneaded, loaves shaped and baked, then weighed and carried away. An inscription found "
    "beside the tomb, probably his, says that his wife Atistia was laid to rest in a breadbasket. The tomb survived "
    "because a tower of the city walls was built around it in the fifth century; it was uncovered again in 1838. "
    "Its inscription calls him baker and contractor and ends with a word that may mean: it is obvious.",
    "Bread made Eurysaces rich and he wanted the world to know it: with his tomb every bakery in your empire becomes a "
    "little monument and adds culture.")
T['HZ_BRONZE_IMMORTAL'] = (
    "Emperor Wu of Han, who ruled China from 141 to 87 BC, built a great empire and very much wanted to keep it, "
    "preferably forever. He listened to magicians who promised elixirs and meetings with immortals, and since "
    "immortals were said to like high places, he raised towers and terraces for them. In his palace grounds he set up "
    "a bronze figure of an immortal on a tall column, holding up a plate to catch the pure dew of heaven; later "
    "writers say the emperor drank it mixed with powdered jade. He died at nearly seventy, a long life for "
    "the time and a short one for an immortal. More than three centuries later a Wei emperor had the old Han bronzes "
    "carted off to his capital; the dew plate broke as it was being moved, and the heaviest figures were left behind. "
    "The Tang poet Li He later imagined the bronze immortal weeping as it was loaded.",
    "Dew from heaven and powdered jade keep this city healthier, and here jade even counts as medicine; immortality is "
    "not included, and the effect fades once Medicine is discovered.")
T['HZ_REVOLVING_DINING_ROOM'] = (
    "After the great fire of AD 64 the emperor Nero built himself a new palace across the burnt heart of Rome: the "
    "Golden House, with gilded halls, an artificial lake and parkland where streets had stood. The historian Suetonius "
    "describes its dining rooms, with ceilings of ivory panels that turned to shower flowers on the guests and pipes "
    "that sprinkled them with perfume, and a main banquet hall that was round and turned constantly, day and night, "
    "like the heavens. In 2009 archaeologists on the Palatine Hill uncovered the base of a round building around a "
    "massive central pillar and proposed that it was this hall, turned by some machinery, perhaps driven by water. When "
    "the house was finished, Suetonius says, Nero's only praise was that he could at last begin to live like a human "
    "being. His successors buried the palace and built the Colosseum where its lake had been.",
    "A banquet that never stops turning makes this palace city much happier, at the price of a heavier upkeep. It can "
    "only be built in a city with a palace, so build it where you can afford a little extravagance.")
T['HZ_CROOKED_SPIRE'] = (
    "The spire of the Church of St Mary and All Saints in Chesterfield, in the English Midlands, was added in the "
    "fourteenth century and has been getting stranger ever since. It twists by about forty-five degrees, so that its "
    "tip now leans almost three metres away from its true centre. The usual explanations are green, unseasoned timber "
    "and too little cross-bracing, made worse by the tons of lead sheeting laid over it in the seventeenth century, "
    "and perhaps by the sun warming that lead more on the southern side than on the northern. Local stories blame the "
    "Devil. In the best known, a "
    "blacksmith of nearby Bolsover shod the Devil so clumsily that the Devil leapt over the spire in pain and twisted "
    "it out of shape. Chesterfield is proud of it all the same: the town's football club is still called the "
    "Spireites.",
    "All the crookedness in town has gone into the spire, so crime falls in this city while visitors come to stare.")
T['HZ_HELLBRUNN_TRICK_FOUNTAINS'] = (
    "In the 1610s Markus Sittikus von Hohenems, Prince-Archbishop of Salzburg, built himself a summer palace at "
    "Hellbrunn, just outside the city, and filled its gardens with water jokes: grottoes where water sings like birds, "
    "statues that spit, a crown lifted high on a jet of water, and paths that suddenly spray whoever walks on them. The "
    "best is a stone table in a little open-air theatre, with stone seats around it. At a sign from the host, water "
    "shot up from hidden jets in the seats and soaked his guests, all but the archbishop himself, whose seat had no "
    "jet. Etiquette, the guides say, did not allow a guest to stand up before the host did. A mechanical theatre of "
    "little figures driven by water was added around 1750. The fountains still work and the guides still "
    "soak the visitors. The archbishop's seat is still dry.",
    "Soaked guests laugh, so this city becomes happier and draws visitors, and your capital, like the archbishop on his "
    "dry seat, is happier still. The city needs fresh water.")
T['HZ_DUNMORE_PINEAPPLE'] = (
    "In eighteenth-century Britain a pineapple was the last word in luxury. It had to be grown in heated "
    "glasshouses at enormous cost, and a hostess who could set one on her table had made her point; the story goes "
    "that confectioners even hired pineapples out by the day, to be admired and handed back uneaten. At Dunmore Park "
    "the Earl of Dunmore went further. His walled garden had hothouses warmed by furnaces, their "
    "smoke let out through chimneys disguised as urns, and in their midst a garden pavilion with the date 1761 "
    "carved over its arch. It is crowned by a huge stone pineapple, every leaf separately drained so that "
    "frost cannot crack it, probably added after the earl came home in 1776 from Virginia, where he had been the last "
    "royal governor. Today the Pineapple belongs to the National Trust for Scotland and is let to holidaymakers, so "
    "a pineapple can still be hired.",
    "Fruit becomes a showpiece people pay to look at: every kind of fruit this city can obtain earns it gold. The city "
    "needs at least one kind of fruit.")
T['HZ_ORNAMENTAL_HERMITAGE'] = (
    "In eighteenth-century Britain many fashionable landscape gardens had a ruin, a grotto and a hermitage, a rustic "
    "hut where visitors could enjoy a pleasant melancholy. Some owners went further and hired a hermit to live in it. "
    "The most famous story comes from Painshill in Surrey, where Charles Hamilton is said to have advertised for a man "
    "to live in his hermitage for seven years, with a Bible, a pair of spectacles, a mat, a hassock and an hourglass, "
    "and his food brought from the house, on condition that he never cut his beard or nails, never left the grounds "
    "and never spoke to the servants. The reward, it is said, ran to hundreds of guineas. The man who took the post, "
    "it is said, lasted three weeks; in the version Painshill tells, he was spotted drinking in the local pub. No copy "
    "of the advertisement has ever turned up, so the whole tale may be a legend.",
    "Every tavern, pub and bar in your empire makes its city happier, because that, the story goes, is where the "
    "hermit went; it can only be built in a city that has one. A National Wonder.")
T['HZ_WINCHESTER_HOUSE'] = (
    "Sarah Winchester, widow of William Wirt Winchester of the Winchester Repeating Arms Company, inherited one of the "
    "great American fortunes of her time. In 1886 she bought an eight-room farmhouse in the Santa Clara Valley of "
    "California, named it Llanada Villa, and for the next twenty years she kept building, changing her mind and "
    "building again. By her death in 1922 it had about 160 rooms, a staircase of forty-four tiny steps that rises "
    "only about three metres, and stairs and doors that lead nowhere, many of them, it seems, left behind when the "
    "great earthquake of 1906 wrecked a seven-storey tower and the upper floors. Months after her death the house "
    "opened to tourists as a mystery house, and in time a story spread that a medium had told her to keep building "
    "forever to confuse restless spirits. No evidence for the story has ever been found.",
    "Enemy spies lose their way among the stairs to nowhere, so their missions against this city cost more, and the "
    "house trains Great Spies of its own.")
T['HZ_CHEVALS_IDEAL_PALACE'] = (
    "One day in 1879 Ferdinand Cheval, a country postman at Hauterives in south-eastern France, tripped over a stone on "
    "his round. It was so strangely shaped that it woke a dream he had carried for years: to build a palace of his "
    "own. For the next thirty-three years he collected stones as he walked his daily round, first in his pockets, then "
    "in a basket, then in a wheelbarrow, and built in his spare hours, alone, with lime and cement. The result, finished "
    "in 1912, is a fantasy of grottoes, towers, giants, animals and temples in a dozen styles. One inscription counts "
    "the cost: ten thousand days, ninety-three thousand hours, thirty-three years of trials. His neighbours thought him "
    "mad; the Surrealists thought him a genius; and in 1969 France made his palace a protected historic monument.",
    "If one postman with a wheelbarrow could build a palace in his spare time, your workers can hurry too: they build "
    "improvements faster in every city. The city needs a Post Office.")
T['HZ_BIG_DUCK'] = (
    "In 1931 Martin Maurer, a duck farmer on Long Island, New York, wanted a shop that no passing driver could miss. A "
    "carpenter and two brothers who had built stage sets for New York theatres made him a duck about six metres tall, "
    "of cement over a wooden frame and wire mesh, with a door in its breast and the tail lights of a Model T Ford for "
    "eyes, and from it he sold ducks and duck eggs. The Big Duck was moved to the hamlet of Flanders a few years later "
    "and has been moved twice more since. It also entered the language of architecture: in Learning from Las Vegas, "
    "Robert Venturi, Denise Scott Brown and Steven Izenour took it as the model of a building whose whole shape "
    "announces what it sells, and called every such building a duck. Architects have argued about ducks ever since. "
    "This one is a protected landmark with a shop inside.",
    "A giant duck attracts real ones: every one of your cities on Earth receives a flock of ducks for a little food "
    "and culture. A National Wonder.")
T['HZ_ROCK_GARDEN_CHANDIGARH'] = (
    "When the new Indian city of Chandigarh was built in the 1950s to a plan by Le Corbusier, villages were cleared to "
    "make room for it and their rubble was carted away. Nek Chand, a road inspector of the Public Works Department, "
    "saw something else in it. From the late 1950s, in secret and in his spare time, he began to gather stones and "
    "scrap, and then to build a kingdom of his own in a wooded gorge near the city, on a forest reserve where building "
    "was forbidden: figures of people, animals and dancers made of broken pottery, glass bangles, tiles, old sinks, "
    "electrical scrap and broken pipes, among walls, courtyards and waterfalls. When officials found it in 1975 it "
    "covered about twelve acres and was entirely illegal. Instead of bulldozing it, the city gave Nek Chand a salary "
    "and a team of workers. It has grown much larger since and holds thousands of figures.",
    "Rubbish becomes art: every Recycling Center in your empire adds culture, and pollution falls in this city. It "
    "must be built in a city with a Recycling Center.")
T['HZ_RUSSELLS_TEAPOT'] = (
    "In 1952 the philosopher Bertrand Russell, writing an essay for a magazine that never printed it, needed an example "
    "of a claim that nobody could disprove. He chose a china teapot revolving about the Sun in an elliptical orbit "
    "between the Earth and Mars, too small to be revealed even by the most powerful telescopes. Nobody could prove it "
    "was not there, he wrote, but anyone who insisted on being believed for that reason would rightly be thought to be "
    "talking nonsense: the burden of proof lies with the one who makes the claim. The essay was finally published in "
    "1997, and the teapot has been orbiting philosophy lectures ever since. In the age of the swarm, a society of "
    "philosophers with a sense of humour has a real one made of fine white china and quietly sets it on Russell's "
    "orbit. Exactly where, they decline to say.",
    "Nobody will ever see it, yet every one of your cities feels a little happier and healthier for knowing it is up "
    "there. Build it in a deep-space colony with the inner Solar System within reach.")

# ------------------------------------------------------------------ art requests: (icon subject, splash subject, notes)
A = {}
A['HZ_TOMB_OF_EURYSACES'] = (
    "A squat pale stone tomb whose wall is pierced by rows of round holes like the mouths of kneading drums, with a fat "
    "round loaf of bread balanced proudly on top.",
    "Ancient Rome on a golden morning beside a great double-arched city gate: a pale travertine tomb with rows of round "
    "cylinder-shaped openings in its walls and a long carved frieze of tiny figures milling grain, kneading, baking and "
    "weighing loaves. In front, a proud plump baker in a white toga holds up a round loaf to passing travellers and a "
    "donkey on the stone road, a basket of loaves at his feet.",
    "Warm cream stone, bread browns and clear blue sky; affectionate and slightly comic.")
A['HZ_BRONZE_IMMORTAL'] = (
    "A slim bronze figure in flowing robes on top of a very tall column, holding a wide shallow plate up to the sky, a "
    "single sparkling dew drop falling into it.",
    "Dawn in a vast Han dynasty palace garden: a slender bronze column rises far above red-pillared halls and terraces, "
    "topped by a robed bronze immortal holding a broad plate up to a pink sky to catch the dew. Far below, a richly "
    "dressed emperor in black and red Han robes sips hopefully from a tiny cup while a court magician grinds green jade "
    "in a mortar beside him; two courtiers look up at the column doubtfully.",
    "Bronze green-gold, vermilion pillars, jade green, misty pink dawn; gentle humour.")
A['HZ_REVOLVING_DINING_ROOM'] = (
    "A round banquet hall seen from above, its floor a turning disc drawn with curved motion lines, rose petals falling "
    "on it from an ivory ceiling.",
    "Inside the round banquet hall of a Roman palace at night: guests in togas recline on couches around low tables "
    "while the whole room slowly turns (soft circular motion streaks, one dizzy guest clutching his goblet); panels of "
    "the ivory ceiling swing open to rain rose petals and fine jets sprinkle perfume. Through the arches the starry sky "
    "seems to turn with the room. In the centre a young emperor with a laurel wreath beams with delight.",
    "Gold, ivory, deep red and starry blue; lavish and playful.")
A['HZ_CROOKED_SPIRE'] = (
    "A tall church spire clearly twisted like a corkscrew and leaning to one side, its lead tiles in a herringbone "
    "pattern.",
    "An English market town on a bright day: above red-brick rooftops and a busy market square rises a medieval stone "
    "church whose tall lead-covered spire is twisted like a stick of barley sugar and leans visibly off true. "
    "Townspeople below crane their necks; one woman tilts her head sideways to make it look straight. High in the "
    "clouds a tiny horned silhouette hops away holding one sore foot.",
    "Grey lead, golden stone, green hills; cheerful English daylight. The twist must read at a glance.")
A['HZ_HELLBRUNN_TRICK_FOUNTAINS'] = (
    "A long stone table with stone stools, thin jets of water spurting up from every stool except one at the head, "
    "where a figure in red sits perfectly dry.",
    "An early 17th-century garden theatre of rocks and statues: a long stone table with stone stools; fine jets of "
    "water burst up from every stool, drenching laughing and startled courtiers in lace collars and feathered hats, "
    "while at the head of the table a smiling prince-archbishop in red robes sits perfectly dry and raises his glass. "
    "Fountains, grottoes and summer sunlight sparkling on the spray behind.",
    "Sparkling water and sunlight, lush green, rich red robes; slapstick but elegant.")
A['HZ_DUNMORE_PINEAPPLE'] = (
    "A small classical stone garden pavilion crowned by an enormous carved stone pineapple.",
    "A walled Scottish garden under a soft grey-blue sky: long glasshouses with smoking chimneys lean against the old "
    "brick wall, and in the middle rises a classical stone pavilion with an arched doorway, crowned by a gigantic "
    "carved stone pineapple with every leaf sharply cut. In the foreground an 18th-century footman carries a single "
    "real pineapple on a silver tray like a crown jewel, and two elegantly dressed guests bow to it.",
    "Golden stone, mossy greens, soft Scottish light; witty.")
A['HZ_ORNAMENTAL_HERMITAGE'] = (
    "A rustic hut of rough logs and roots with a thatched roof, an hourglass on the windowsill and an empty stool in "
    "front of the door.",
    "An 18th-century English landscape garden at dusk: a picturesque hermitage of twisted roots and thatch on a wooded "
    "slope above a lake, with a Bible, spectacles, an hourglass and a straw mat left neatly on a stool outside - but "
    "nobody there. In the valley below glow the windows of a village pub, and through one of them a long-bearded man "
    "in a hermit's robe can be seen raising a tankard with the locals.",
    "Romantic greens and violet dusk, warm amber pub light; gentle comedy.")
A['HZ_WINCHESTER_HOUSE'] = (
    "A rambling Victorian mansion of towers and gables in cut-away, with a staircase that ends against a ceiling.",
    "A cut-away view of a huge rambling Victorian mansion of turrets, gables and bay windows among orchard trees: "
    "inside, a staircase climbs straight into the ceiling, a door on an upper floor opens onto thin air, a zig-zag "
    "staircase has dozens of tiny steps, and a bewildered spy in a trench coat holds his map upside down in a corridor "
    "that leads nowhere. Carpenters are busy adding yet another wing at the back.",
    "Victorian reds, cream and dark wood, warm afternoon light; puzzle-box humour, not spooky.")
A['HZ_CHEVALS_IDEAL_PALACE'] = (
    "A postman's wheelbarrow piled with knobbly stones in front of a fantastic tower made of pebbles.",
    "A sunny village garden in the south of France: a fantastic palace of pebbles and cement covered in grottoes, "
    "little towers, giant figures, animals and tiny temples, every surface knobbly with stones. In front, a moustached "
    "country postman in a peaked cap and blue uniform, a leather mail bag over his shoulder, pushes a wheelbarrow full "
    "of stones towards it, a letter sticking out of his pocket.",
    "Ochre, sand and grey stone under blue sky; playful naive-art detail.")
A['HZ_BIG_DUCK'] = (
    "A giant white duck-shaped building with a small door in its chest and red tail-light eyes.",
    "A sunny Long Island roadside in the 1930s: a huge white concrete duck, about two storeys tall, stands beside a "
    "two-lane country road, with a door in its breast and red car tail lights for eyes; a blank painted sign board "
    "leans by the door. An old black car has stopped and a family stares up at it, while a line of real white ducks "
    "waddles past its feet. Flat green fields and a farmhouse behind.",
    "White, sky blue and field green; cheerful Americana. No readable text.")
A['HZ_ROCK_GARDEN_CHANDIGARH'] = (
    "A small dancing figure made of broken colourful crockery and glass bangles.",
    "A shady sculpture garden in north India: hundreds of figures of people, animals and dancers made of broken china, "
    "coloured glass bangles and tiles stand in rows along winding stone walls and arches, with a small waterfall; one "
    "figure is made of old sinks and bicycle frames. A modest man in a white cap places a new figure while visitors in "
    "bright saris and kurtas stroll by.",
    "Bright mosaic colours on grey-brown stone, dappled shade; joyful.")
A['HZ_RUSSELLS_TEAPOT'] = (
    "A tiny white china teapot floating alone in black space on a faint dotted ellipse.",
    "Deep space between the Earth (a small blue dot at the left) and Mars (a small red dot at the right), the Sun "
    "glowing far off: a vast empty starfield. In the exact centre, so small it is almost invisible, a dainty white "
    "china teapot with blue flowers sits on a faint dotted elliptical orbit line. In a lower corner, behind the window "
    "of a space habitat, a group of robed philosophers peers through a huge telescope pointed in completely the wrong "
    "direction.",
    "Black space with small blue and red dots and one tiny white teapot; the joke is how small it is.")


# ------------------------------------------------------------------ emit
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def cost_of(e):
    return e['cost'] if e.get('space') else earth_cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = e.get('space', False)
    L = [('Type', t)]
    L.append(('iMaxGlobalInstances', 1) if e['kind'] == 'WW' else ('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t), ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']),
          ('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost_of(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if space else 10))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    else:
        L.append(('bNeverCapture', 1))
    if e['nuke']:
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def main():
    problems = []
    keys = set()
    for e in SPEC:
        k = e['key']
        if k in keys:
            problems.append('duplicate key ' + k)
        keys.add(k)
        if k not in T or k not in A:
            problems.append('%s: missing text or art' % k)
            continue
        pedia, strat = T[k]
        for label, s in (('name', e['name']), ('pedia', pedia), ('strategy', strat), ('icon', A[k][0]),
                         ('splash', A[k][1]), ('notes', A[k][2])):
            if any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(pedia) <= 160:
            problems.append('%s pedia %d words' % (k, words(pedia)))
        if re.search(r'\d', strat):
            problems.append('%s strategy has a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', strat)) > 2:
            problems.append('%s strategy has more than two sentences' % k)
        if e['kind'] == 'NW' and e.get('space'):
            problems.append('%s: no space National Wonders in this batch' % k)
        tech = R['techs'].get(e['tech'])
        if tech is None or not tech['enabled']:
            problems.append('%s: tech %s unknown or disabled' % (k, e['tech']))
        if e.get('obsolete') and R['techs'][e['obsolete']]['x'] <= tech['x']:
            problems.append('%s: obsolete tech not later than prereq' % k)
    nww = sum(1 for e in SPEC if e['kind'] == 'WW')
    print('entries %d (WW %d, NW %d)' % (len(SPEC), nww, len(SPEC) - nww))
    for e in SPEC:
        x = R['techs'][e['tech']]
        print('  %-2s x%-3d %-11s %-30s %-34s %6d  pedia %3d w  strat %2d w' % (
            e['kind'], x['x'], x['era'].replace('C2C_ERA_', ''), e['key'], e['tech'], cost_of(e), words(T[e['key']][0]),
            words(T[e['key']][1])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QF (round 4 "Curiosities"): Follies - %d whimsical World Wonders and %d National '
           'Wonders, Classical to Stellar -->' % (nww, len(SPEC) - nww),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(QF, 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_QF_CIV4BuildingInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        for k, v in ((t, e['name']), (t + '_PEDIA', T[e['key']][0]), (t + '_STRATEGY', T[e['key']][1])):
            txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    p = os.path.join(QF, 'XML', 'GameText', 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_QF_CIV4GameText.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(txt))

    rows = ['id\tkind\ttitle\tsubject\tnotes']
    for e in SPEC:
        i = e['key'].lower()
        icon, splash, notes = A[e['key']]
        label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
        rows.append('\t'.join((i, 'icon', e['name'], icon, notes + ' 64x64 button: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', e['name'], splash, notes + ' 720x480 %s splash; no text.' % label)))
    open(os.path.join(QF, 'art_requests_QF.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(rows) + '\n')
    print('written: building XML, game text, art requests (%d rows)' % (len(rows) - 1))


if __name__ == '__main__':
    main()
