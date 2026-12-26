# -*- coding: ascii -*-
"""Generator for Horizons batch CZ (round 8 "Crescendo"): the thread "the Beast" - people and animals.

    python gen_cz.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CZ_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CZ_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CZ.tsv, art_CZ.tsv, rehome_CZ.tsv, gp_names_CZ.tsv, hints_CZ.json
Edit here and re-run; never hand-edit the generated files. notes_CZ.md is written by hand.
Pattern: round 7 batch TK (gen_tk.py); round-8 changes: plan TECH_PLAN_R8.tsv, space buildings, the capstone's
tradition promotion (guide 4.3).
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CZ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CZ))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# switches (guide 4.3 / 3 item 2): the capstone carries the tradition promotion of batch NT
USE_TRADITION = True
TRADITION = 'PROMOTION_HZ_TRADITION_BEAST'
CAPSTONE = 'HZ_CAPSTONE_BEAST'

EARTH = ['MAPCATEGORY_EARTH']
MARS_MOON = ['MAPCATEGORY_MARTIAN', 'MAPCATEGORY_LUNAR']
MARS = ['MAPCATEGORY_MARTIAN']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CZ':
            rows[d['type']] = d
    return rows


PLAN_CZ = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CZ[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK / QF pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def ucxp(pairs):
    return ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', u), ('iExperience', n)]) for u, n in pairs])


def ucprod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)]) for u, n in pairs])


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])


def vicinity(items):
    return ('raw', [('VicinityBonus', b) for b in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


HH, DA, MN, ZG, ET, RW, AM = ('TECH_HZ_HONEY_HUNTING', 'TECH_HZ_DRAUGHT_ANIMALS', 'TECH_HZ_MENAGERIES',
                              'TECH_HZ_ZOOLOGICAL_GARDENS', 'TECH_HZ_ETHOLOGY', 'TECH_HZ_REWILDING',
                              'TECH_HZ_ASSISTED_MIGRATION')
WILD_WOODS = ['FEATURE_FOREST', 'FEATURE_JUNGLE']
PARKS = ['BUILDING_RANGER_STATION', 'BUILDING_STATE_PARK', 'BUILDING_NATIONAL_PARK', 'BUILDING_HZ_WILDLIFE_CORRIDOR']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[HH] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_CULTURE:2', 'bGoodyTech:1',
    'Gospel of Matthew 3:4, King James Version (1611); text checked on biblegateway.com (KJV)',
    "Long before bees were kept in hives, people robbed their wild nests. Honey was the richest food a forager could "
    "find, and the wax of the comb had uses of its own: warmed and worked together with plant resins it made a glue for "
    "fixing stone points to their shafts, one of the first Adhesives. Rock paintings show the hunt "
    "itself. The best known, in the Cuevas de la Arana near Bicorp in Valencia, is thought to be about "
    "8,000 years old, although dating rock art is difficult: a small figure clings to ropes or lianas high on a rock "
    "face and reaches into a nest while the bees fly around it. The method has hardly changed since. Hunters calm the "
    "bees with smoke, climb trees or hang from cliffs on ladders of rope and cut out the comb, often destroying the "
    "colony. Keeping bees in hives, close at hand, began as an easier way of having the same nest every year.",
    '"And his meat was locusts and wild honey." - Gospel of Matthew 3:4',
    "Honey Hunting brings the Honey Hunters' Camp, food and cheer for any town near the woods, and the painted shelter "
    "of the Cuevas de la Arana; it leads to Adhesives.",
    'A slab of golden honeycomb dripping honey, held up in a hand, with three bees and a curl of grey smoke. Amber '
    'gold, warm brown and grey.')
TECHS[DA] = (
    'ADVISOR_GROWTH', 'FLAVOR_PRODUCTION:5;FLAVOR_GROWTH:4;FLAVOR_GOLD:2', 'iWorkerSpeedModifier:5',
    'Book of Proverbs 14:4, King James Version (1611); text checked on biblegateway.com (KJV)',
    "Cattle, sheep and goats were first kept for their meat. In the fourth millennium BC in the Near East, and in "
    "Europe by the beginning of the third, people learned to use living animals for their strength and their produce "
    "as well, which the archaeologist Andrew Sherratt in 1981 called the secondary products revolution: traction, milk, "
    "wool, riding and pack transport. Oxen were yoked in pairs to the plough and to wagons; a pot from Bronocice in "
    "southern Poland, made in the middle of the fourth millennium BC, carries some of the oldest known pictures of a "
    "four-wheeled wagon with a shaft for its team. The donkey, tamed in north-east Africa some five to seven thousand "
    "years ago, became the pack animal of the ancient world. Old Assyrian merchants sent donkey caravans about 1,000 "
    "kilometres from Assur to Kanesh in Anatolia, some six weeks on the road. An ox could break ground a hoe could not, "
    "so the Plough rests on Draught Animals, and the goods that pack trains brought down to the harbours filled the "
    "ships that the raiders of Piracy hunted.",
    '"Where no oxen are, the crib is clean: but much increase is by the strength of the ox." - Book of Proverbs 14:4',
    "Draught Animals lets your workers labour faster and brings the Ox Wagon Yard and the Shepherd's Fold; it opens the "
    "way to the Plough and to Piracy.",
    'A wooden double yoke resting on the necks of two ox heads seen from the front. Ochre, dark brown and cream.')
TECHS[MN] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:5;FLAVOR_GROWTH:2;FLAVOR_GOLD:2', '',
    'First Book of Kings 10:22, King James Version (1611); text checked on biblegateway.com (KJV)',
    "Rulers have always kept beasts that nobody else could. The Assyrian king Ashurnasirpal II claimed to have caught "
    "fifteen lions and taken fifty cubs, which he caged and bred. In China the Book of Songs praises the spirit park "
    "of King Wen of Zhou, where the does lay at rest and fish leapt in the pond, and Persian kings and governors "
    "stocked walled parks with game. Such collections showed that a ruler's reach went beyond his own lands, and rare "
    "animals became a currency between courts: the elephant Abul-Abbas, a gift of the caliph Harun al-Rashid, reached "
    "Charlemagne at Aachen in 802. Gifts of this kind were part of Diplomacy, and the keepers who lived with the "
    "animals, like every herder and hunter, read coming weather in the way they behaved, an old strand of Weather "
    "Lore.",
    '"Once in three years came the navy of Tharshish, bringing gold, and silver, ivory, and apes, and peacocks." '
    '- First Book of Kings 10:22',
    "Menageries brings the Royal Hunting Park, where riders and hunters train, and the Tower Menagerie; it leads to "
    "Diplomacy and Weather Lore.",
    'A maned lion seated proudly on a stone plinth behind an ornate wrought-iron grille. Gold, black and deep red.')
TECHS[ZG] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:4;FLAVOR_GROWTH:2', '',
    'Charles Darwin, letter to Susan Darwin, [1 April 1838], Darwin Correspondence Project DCP-LETT-407 '
    '(darwinproject.ac.uk); "&" of the manuscript written as "and"',
    "In the eighteenth and nineteenth centuries the royal menagerie became a collection kept for study and opened to "
    "the public. The menagerie in the park of Schoenbrunn in Vienna, shown to guests in 1752, is the oldest zoo still "
    "open. The Zoological Society of London, founded in 1826 by Stamford Raffles and Humphry Davy, opened its gardens "
    "in Regent's Park to its fellows in 1828 and to the paying public in 1847, and Londoners shortened zoological "
    "gardens to zoo; there in 1838 the young Charles Darwin watched an orangutan sulk like a child. In 1872 Anton Dohrn "
    "founded a zoological station at Naples, paid for by the laboratory tables it rented to visiting scientists and by "
    "its public aquarium, and stations on its plan made Marine Biology a science of the shore. Zoos also learned that "
    "keeping could save: Przewalski's horse, last seen in the wild in 1969, survived only in zoos, descended from just "
    "eleven founders, and in 1992 sixteen of its descendants were released in Mongolia.",
    '"The keeper showed her an apple, but would not give it her, whereupon she threw herself on her back, kicked and '
    'cried, precisely like a naughty child." - Charles Darwin',
    "Zoological Gardens brings the Zoological Station, the Tiergarten Schoenbrunn and the Zoological Society of London, "
    "the crown of the Beast; it leads to Marine Biology.",
    'A curved wrought-iron zoo gate with a giraffe\'s head and long neck rising above the arch. Black iron, leaf green '
    'and tawny yellow.')
TECHS[ET] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2;FLAVOR_CULTURE:2', '',
    'Nobel Assembly at the Karolinska Institute, prize motivation of the Nobel Prize in Physiology or Medicine 1973 '
    '(as listed in "List of Nobel laureates in Physiology or Medicine", en.wikipedia.org)',
    "Ethology is the biology of behaviour: what an animal does, how the behaviour develops, what it is for and how it "
    "evolved. Its founders worked in the field and among their animals rather than in the laboratory. In his book of "
    "1935 on the companion in the world of birds, Konrad Lorenz described how a young greylag goose attaches itself to "
    "the first moving thing it sees, which he called imprinting; Niko Tinbergen studied sticklebacks and the begging "
    "of gull chicks with simple models; Karl von Frisch showed how a honeybee's dance tells the hive the direction and "
    "distance of food. The three shared the Nobel Prize in Physiology or Medicine in 1973. From 1960 Jane Goodall, "
    "watching the chimpanzees of Gombe in Tanzania, saw wild apes make and use tools, and long field studies of "
    "elephants, wolves and whales followed. Ecological Engineering, which builds and restores whole living "
    "communities, depends on this knowledge: a released animal must know how to find food, avoid its enemies and "
    "live with its own kind, and behaviour decides whether a restoration succeeds.",
    '"For their discoveries concerning organization and elicitation of individual and social behaviour patterns." '
    '- Nobel Prize citation, 1973',
    "Ethology brings the Ethology Field Station and the Gombe Stream Research Centre, a wonder for scientists; it "
    "leads to Ecological Engineering.",
    'A grey greylag goose walking, followed by a line of four fluffy goslings, a pair of field binoculars in the corner. '
    'Soft grey, orange and cream.')
TECHS[RW] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_CULTURE:3;FLAVOR_SCIENCE:3', '',
    'Aldo Leopold, A Sand County Almanac (1949), "Thinking Like a Mountain", pp. 130-133 (as given by '
    'en.wikiquote.org, Aldo Leopold)',
    "Rewilding sets out to restore wild nature over whole landscapes, with the large animals that shape them, and then "
    "to let natural processes run with as little management as possible. The word appeared in print around 1990 among "
    "American wilderness activists, and in 1998 the biologists Michael Soule and Reed Noss gave it a scientific "
    "programme summed up as cores, corridors and carnivores: large protected cores, links between them, and the return "
    "of the predators and keystone species that regulate the rest. Wolves, killed out of Yellowstone by 1926, were "
    "brought back from Canada in 1995 and 1996; as the elk herds shrank, willows and aspens recovered along the "
    "streams and beaver colonies returned. In the Netherlands konik horses, Heck cattle and red deer were set loose on "
    "the reclaimed land of the Oostvaardersplassen in the 1980s, where without predators many starved in hard "
    "winters; in Siberia, Pleistocene Park set out to rebuild the grassland of the mammoth steppe. Industrial Ecology, "
    "which tries to make industry as self-sustaining as an ecosystem, grew from the same thinking.",
    '"I now suspect that just as a deer herd lives in mortal fear of its wolves, so does a mountain live in mortal fear '
    'of its deer." - Aldo Leopold',
    "Rewilding brings the Reintroduction Centre, which makes cities healthier and draws visitors; it leads to "
    "Industrial Ecology.",
    'A grey wolf\'s head in profile, looking over a green valley with a winding blue river. Grey, green and blue.')
TECHS[AM] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_SCIENCE:4', '',
    'Charles Darwin, On the Origin of Species (1859, first edition), chapter VI "Difficulties on Theory" '
    '(Project Gutenberg ebook 1228)',
    "Climate is now moving faster than many species can follow. Assisted migration, also called assisted colonization "
    "or managed relocation, means deliberately moving a species to a place where it has never lived because its old "
    "range is becoming unlivable. The term entered conservation journals in 2004 and was argued over in papers by "
    "McLachlan, Hellmann and Schwartz (2007) and by Hoegh-Guldberg and colleagues (2008). Volunteers calling "
    "themselves the Torreya Guardians, formed in 2004, carried the Florida torreya, a tree left in a few ravines, north "
    "into North Carolina, where it now grows and seeds. The danger is plain: a "
    "species moved to a new land may become an invader and drive out the natives, as Darwin saw in New Zealand. On a "
    "terraformed world every animal arrives by assisted migration, and soil animals, pollinators, grazers and "
    "predators must come in an order each new community can bear - the field of Astroecology.",
    '"The endemic productions of New Zealand, for instance, are perfect one compared with another; but they are now '
    'rapidly yielding before the advancing legions of plants and animals introduced from Europe." - Charles Darwin',
    "Assisted Migration brings the Faunal Translocation Station and the Martian Grazing Range, which make green land "
    "on Mars and the Moon pay; it leads to Astroecology.",
    'A shaggy musk ox standing on a patch of green grass under a dusky orange Martian sky, a small dome in the distance. '
    'Rust red, green and dark brown.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('obsolete', None)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


# ------------------------------------------------------------------ Honey Hunting (Prehistoric, cost column 4)
B(key='HZ_HONEY_HUNTERS_CAMP', kind='REG', name="Honey Hunters' Camp", tech=HH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrFeature', features(WILD_WOODS))],
  eff=[('iHappiness', 1), ('YieldChanges', yields(1))],
  props=[], flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='+1 food, +1 happiness; needs forest or jungle in reach',
  pedia="A honey hunters' camp is a seasonal base in bee country: a place to keep the ropes, ladders, smoking torches "
        "and baskets of the hunt, and to press the comb into honey and wax. The craft is still alive. In the Himalayan "
        "foothills of Nepal, Gurung hunters go out twice a year to the cliffs where the giant honey bee builds its "
        "combs, drive the bees off with smoke and cut the comb free while hanging from long rope ladders. In the "
        "mangrove forests of the Sundarbans the honey collectors called mawals risk death from tigers. In the "
        "forests of medieval Germany the Zeidler made a trade of it, cutting nest holes about six metres up in old "
        "trees and closing them with a board, halfway between robbing wild bees and keeping them. Wherever it was "
        "practised, the camp turned a dangerous harvest into a share of sweetness for the whole band.",
  strategy="Wild honey and wax feed the band and sweeten its life: this city gains food and happiness. It needs forest or "
           "jungle nearby, where wild bees nest.",
  icon='A rope ladder hanging down a dark cliff face to a big crescent of golden honeycomb, a smoking torch below. '
       'Amber, dark grey and rope brown.',
  splash=None)

B(key='HZ_CUEVAS_DE_LA_ARANA', kind='WW', name='Cuevas de la Arana', tech=HH, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_HONEY_HUNTERS_CAMP']))],
  eff=[('CommerceChanges', commerce(0, 0, 2))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HONEY_HUNTERS_CAMP', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 2)], flav=[('CULTURE', 5), ('GROWTH', 2)], nuke=True,
  summary="+2 culture (doubles), every Honey Hunters' Camp +1 culture, Great Artist points; needs a Honey Hunters' Camp",
  pedia="The rock shelters of La Arana, the spider, lie in the valley of the river Escalona near Bicorp in the Valencian "
        "Community of eastern Spain. A local teacher, Jaume Gari i Poch, found their paintings early in the twentieth "
        "century. Besides a hunt of wild goats with bows and arrows, one shelter shows a small human figure clinging "
        "to lianas or ropes high on a rock face and reaching into a bees' nest while the bees fly around. The painting "
        "is thought to be about 8,000 years old, although the dating of such art is disputed, and it is often called "
        "the earliest known picture of bees and of people taking their honey. The shelters belong to the Rock Art of "
        "the Iberian Mediterranean Basin, a World Heritage Site that gathers hundreds of painted shelters of the "
        "region's early hunters and farmers.",
  strategy="The oldest picture of a honey hunt makes this city a place of lasting culture and Great Artists, and every "
           "Honey Hunters' Camp in your realm gains culture. It needs a Honey Hunters' Camp.",
  icon='A red-ochre stick figure on a pale rock face, climbing long dangling lines towards a dark hole ringed by tiny '
       'flying bees. Red ochre on cream limestone.',
  splash='A sunlit limestone rock shelter in a dry Mediterranean ravine above a stream, pines and scrub around it. On '
         'the pale overhang, small red-ochre paintings: a figure hanging from long lines of rope or lianas, reaching '
         'into a crack with a swarm of tiny bees, and a hunting scene of archers and wild goats. In the foreground a '
         'group of early hunters in hides looks up at the painting, one holding a smoking torch and a leather bag. Warm '
         'ochre, cream stone and pine green.')

# ------------------------------------------------------------------ Draught Animals (Ancient, cost column 21)
B(key='HZ_OX_WAGON_YARD', kind='REG', name='Ox Wagon Yard', tech=DA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_WHEELWRIGHT', 'BUILDING_CARRIAGE_BUILDER']))],
  obsolete='TECH_MOTORIZED_TRANSPORTATION',
  eff=[('YieldChanges', yields(0, 2)),
       ('UnitCombatProdModifiers', ucprod([('UNITCOMBAT_MOTILITY_ANIMAL_DRAWN', 10)]))],
  props=[], flav=[('PRODUCTION', 5)],
  summary='+2 production, +10 percent production of animal-drawn units; needs a Wheelwright (or Carriage Builder); '
          'obsolete with Motorized Transportation',
  pedia="Once oxen could be yoked to a shaft, heavy loads no longer had to be dragged or carried on human backs. The "
        "first wagons, known from pictures on a pot from Bronocice in Poland and from signs on clay tablets at Uruk in "
        "Mesopotamia in the second half of the fourth millennium BC, rolled on solid wooden wheels behind a pair of "
        "oxen at a walking pace. An ox wagon yard kept what such a team needed: yokes and shafts, wagons and spare "
        "wheels, a byre and fodder for the animals, and the drivers who knew them. Slow as they were, ox teams hauled "
        "timber, stone and harvests for five thousand years, pulled the trek wagons of southern Africa in the nineteenth "
        "century and still work in many villages today.",
  strategy="Ox teams haul for the whole town: this city gains production and builds wagons, chariots and other "
           "animal-drawn units faster. It needs a Wheelwright, and its work ends when motor transport arrives.",
  icon='A heavy wooden wagon with solid disc wheels drawn by two yoked oxen, seen from the side. Ochre, brown and '
       'straw yellow.',
  splash=None)

B(key='HZ_SHEPHERDS_FOLD', kind='REG', name="Shepherd's Fold", tech=DA, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqVicinityBonuses', vicinity(['BONUS_SHEEP']))],
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+1 food, +1 gold; needs sheep in reach',
  pedia="In much of the world herds did not stay in one place. Transhumance, the seasonal movement of flocks between "
        "summer pastures in the mountains and winter grazing in the lowlands, was practised long before written "
        "history. The fold, a pen of stones, hurdles or thorn bushes, kept the flock safe at night from wolves and "
        "thieves, and the shepherds moved with their dogs and pack animals. In Castile the sheep owners' association "
        "called the Mesta, whose earliest surviving charter Alfonso X issued in 1273, sent between 1.7 and 3.5 million "
        "sheep a year along its drove roads in the sixteenth century, and its fine wool was sold across Europe; it was "
        "dissolved in 1836. In the Polish mountains shepherds still lead their flocks up to the high pastures on St "
        "Wojciech's Day in April and bring them down at Michaelmas, and the Bakhtiari of Iran made their great "
        "migrations across the Zagros into the twentieth century.",
  strategy="Flocks that move with the seasons give this city milk, cheese and wool: food and gold. It needs sheep "
           "nearby.",
  icon='A round dry-stone sheep fold on a hillside with a few white sheep inside and a shepherd\'s crook leaning on the '
       'wall. Grey stone, white and grass green.',
  splash=None)

# ------------------------------------------------------------------ Menageries (Ancient, cost column 31)
B(key='HZ_ROYAL_HUNTING_PARK', kind='REG', name='Royal Hunting Park', tech=MN, adv='ADVISOR_CULTURE',
  sizes=(2, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)),
       ('UnitCombatFreeExperiences', ucxp([('UNITCOMBAT_MOUNTED', 2), ('UNITCOMBAT_HUNTER', 2)]))],
  props=[], flav=[('CULTURE', 4), ('MILITARY', 2)],
  summary='+1 happiness, +2 culture, +2 experience for mounted units and hunters built here',
  pedia="Kings kept wild beasts to hunt them in private. The reliefs of Ashurbanipal from Nineveh, carved about 645 to "
        "635 BC, show lions let out of wooden crates into a ring of soldiers for the king to kill. "
        "Persian kings and governors laid out walled parks stocked with game, which the Greeks called paradeisoi. "
        "Xenophon, marching with Cyrus the Younger in 401 BC, saw at Celaenae in Phrygia a palace and a large park full "
        "of wild beasts, which Cyrus hunted on horseback whenever he wished to give himself or his horses exercise. "
        "Such parks were displays of power and schools of horsemanship at once, and their keepers learned to feed, "
        "house and breed animals that no farmer kept.",
  strategy="Hunting in the royal park keeps riders and hunters sharp: mounted units and hunters trained in this city "
           "start with more experience, and the park adds culture and happiness.",
  icon='A crowned rider on a galloping horse, spear raised, chasing a stag between stylised trees inside a crenellated '
       'park wall. Gold, deep green and brick red.',
  splash=None)

B(key='HZ_TOWER_MENAGERIE', kind='WW', name='Tower Menagerie', tech=MN, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 5),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_ROYAL_HUNTING_PARK', 'BUILDING_GOVERNORS_MENAGERIE',
                                                          'BUILDING_ZOO']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_ROYAL_HUNTING_PARK', 1)]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('GOLD', 2)], nuke=True,
  summary='+3 culture (doubles), +1 happiness, +1 happy in every city with a Royal Hunting Park, Great Statesman points; '
          'needs pop 5 and a Royal Hunting Park, a menagerie or a Zoo',
  pedia="For six hundred years the kings of England kept wild animals in the Tower of London. Payments to the keepers "
        "of lions appear in the records of 1210 to 1212 under King John. The Emperor Frederick II sent Henry III three "
        "leopards about 1235; Haakon IV of Norway sent him a polar bear, which Londoners watched fishing in the Thames "
        "on a chain; and Louis IX of France sent an African elephant, kept in a wooden house built for it, which died "
        "in 1258. By the eighteenth century the menagerie was open to visitors, who paid three half-pence or brought "
        "a cat or a dog to feed the lions. After the death of George IV in 1830 the Duke of Wellington ordered it "
        "closed: most of the animals went to the Zoological Society's new gardens in Regent's Park in 1831, and the "
        "last left the Tower in 1835.",
  strategy="Beasts sent as gifts between kings make this city famous: lasting culture, happiness and Great Statesmen, "
           "and every Royal Hunting Park in your realm makes its city happier. It needs a Royal Hunting Park, a "
           "menagerie or a zoo.",
  icon='A white polar bear on a chain standing in the river at the foot of a grey stone tower with a royal banner. '
       'White, stone grey, river blue and red.',
  splash='The Tower of London in the thirteenth century, seen from the Thames at low tide: the pale stone keep and '
         'walls, and on the foreshore a great white bear on a long chain catching a fish while townsfolk in hoods '
         'crowd the bank to watch. Through a gate in the walls a lion paces behind iron bars, and a keeper carries a '
         'basket of meat. Grey stone, white, river brown and royal red and gold.')

# ------------------------------------------------------------------ Zoological Gardens (Renaissance, cost column 60)
B(key='HZ_ZOOLOGICAL_STATION', kind='REG', name='Zoological Station', tech=ZG, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(0, 4)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5)],
  summary='+4 research, 1 Scientist slot, +3 education; coastal',
  pedia="A zoological station is a laboratory set where the animals live, with tanks of running sea water, boats to "
        "collect specimens and rooms for visiting scientists. The model was the station that the German zoologist "
        "Anton Dohrn founded at Naples in 1872, with early support from the German government, Thomas Huxley and "
        "Charles Darwin. Dohrn paid its running costs by renting out laboratory tables by the year, more than fifty a "
        "year by 1909, by selling journals and specimens, and from its public aquarium. Francis Balfour, Ray Lankester, "
        "August Weismann, Ernest Everett Just and Thomas Hunt Morgan were among those who worked there. Stations on "
        "the same plan followed on many coasts, among them Plymouth and Woods Hole, both opened in 1888, and much early "
        "work in embryology and marine biology was done at their benches.",
  strategy="A research station on the shore adds research, a Scientist and education to this city. It must be built on "
           "the coast.",
  icon='A white seaside laboratory building with tall windows and a glass aquarium tank in front holding a jellyfish '
       'and a starfish. White, sea blue and sandy yellow.',
  splash=None)

B(key=CAPSTONE, kind='NW', name='Zoological Society of London', tech=ZG, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_ZOOLOGICAL_STATION', 2), ('BUILDING_HZ_ROYAL_HUNTING_PARK', 3)]))],
  eff=[('CommerceChanges', commerce(0, 3, 2)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ZOOLOGICAL_STATION', (0, 2)),
                                               ('BUILDING_HZ_ROYAL_HUNTING_PARK', (0, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='capstone: every Zoological Station +2 research, every Royal Hunting Park +1 culture; +3 research, +2 '
          'culture, +10 education, Great Scientist points; needs 2 Zoological Stations and 3 Royal Hunting Parks; '
          'units trained here get the Tradition of the Beast',
  pedia="The Zoological Society of London was founded in April 1826 by Sir Stamford Raffles, Sir Humphry Davy and others, "
        "who wanted London to have a collection like the Jardin des Plantes in Paris: living animals for study at "
        "leisure, with a museum and a library, that should also interest and amuse the public. Raffles died that July. "
        "The Society's gardens in Regent's Park opened to its fellows in 1828, King George IV granted it a royal "
        "charter in 1829, and in 1831 William IV gave it the royal menagerie of the Tower. Its Proceedings have "
        "appeared since 1830 and continue as the Journal of Zoology. In 1931 it opened Whipsnade, the first open "
        "zoological park, and in the early 1960s it founded the Institute of Zoology for research on the health, "
        "breeding and survival of wild animals.",
  strategy="The learned society that crowns the Beast makes every Zoological Station and Royal Hunting Park in your "
           "realm worth more and adds research, culture, education and Great Scientists here, and units trained in "
           "this city carry the Tradition of the Beast. It needs several Zoological Stations and Royal Hunting Parks; "
           "a National Wonder.",
  icon='A heraldic shield with a lion and a giraffe facing each other above an open book, under a small crown. Gold, '
       'dark green and crimson.',
  splash='A Regency garden in London in 1828: elegant gravel walks and new animal houses among young trees, a bear on '
         'a tall climbing pole in a sunken pit, llamas in a paddock, fellows of the Society in top hats and ladies in '
         'bonnets strolling with guides, and in front a gentleman scientist sketching a parrot at a table with an '
         'open notebook. Spring green, cream stucco, gold and dark coats.')

B(key='HZ_TIERGARTEN_SCHOENBRUNN', kind='WW', name='Tiergarten Schoenbrunn', tech=ZG, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_ZOO']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 4))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_ZOO', (0, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 5), ('SCIENCE', 3)], nuke=True,
  summary='+4 culture (doubles), +2 happiness, every Zoo +1 culture, Great Scientist points; needs pop 8 and a Zoo',
  pedia="The zoo in the park of Schoenbrunn Palace in Vienna was the idea of Francis Stephen of Lorraine, husband of "
        "Maria Theresa. In 1745 he had the architect Jean Nicolas Jadot de Ville-Issey design a menagerie for him, and "
        "in the summer of 1752 it was shown to guests. Its enclosures were laid out around an octagonal pavilion, "
        "finished in 1759, which is still the centre of the zoo. An Indian elephant arrived in 1770 and a giraffe, a "
        "gift of the Viceroy of Egypt, in 1828, and in 1906 the first elephant to be conceived in a zoo was born there. "
        "It is the oldest zoo in the world still in operation: some 17 hectares of grounds in the palace park, "
        "visited by more than two million people a year.",
  strategy="The oldest zoo still open draws crowds for ever: lasting culture, happiness and Great Scientists here, and "
           "every Zoo in your realm earns culture. It needs a Zoo in the city.",
  icon='A small octagonal baroque pavilion with a green copper dome, wedge-shaped enclosures spreading out from it like '
       'the spokes of a wheel. Imperial yellow, copper green and white.',
  splash='The baroque menagerie of Schoenbrunn in the eighteenth century, seen from above: an elegant octagonal '
         'pavilion with a domed roof at the centre, wedge-shaped enclosures fanning out from it behind '
         'decorative walls, with an elephant, deer, ostriches and exotic birds inside. Courtiers in powdered wigs and '
         'silk gowns stroll on the paths, and the yellow palace and its formal gardens stretch away in the distance. '
         'Schoenbrunn yellow, copper green and soft blue sky.')

# ------------------------------------------------------------------ Ethology (Atomic, cost column 85)
B(key='HZ_ETHOLOGY_FIELD_STATION', kind='REG', name='Ethology Field Station', tech=ET, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_RANGER_STATION', 'BUILDING_ZOO', 'BUILDING_HZ_ZOOLOGICAL_STATION']))],
  eff=[('CommerceChanges', commerce(0, 4, 2))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+4 research, +2 culture, +5 education; needs a Ranger Station, a Zoo or a Zoological Station',
  pedia="Ethology was made outdoors. Its stations were places where animals could be watched living their own lives: a "
        "house by a river with a flock of free-flying geese, a canvas hide on the dunes beside a colony of gulls, a "
        "hut in the forest near a band of apes. Observers learned to tell individual animals apart, to record what "
        "they did hour by hour and season by season, and then to test their ideas with simple experiments in the "
        "field, such as painted models of a parent's head shown to hungry chicks to find out which mark makes them "
        "beg. The work was cheap in equipment and costly in patience. Field stations of this kind trained generations "
        "of students, and the films and popular books of their scientists made the lives of animals known to a wide "
        "public.",
  strategy="Patient watching of animals in the wild adds research, culture and education to this city. It needs a Ranger "
           "Station, a Zoo or a Zoological Station.",
  icon='A green canvas observation hide on a dune with a pair of binoculars and a notebook in front of it, gulls '
       'overhead. Khaki green, sand and white.',
  splash=None)

B(key='HZ_GOMBE_STREAM_RESEARCH_CENTRE', kind='WW', name='Gombe Stream Research Centre', tech=ET, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 10),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_ETHOLOGY_FIELD_STATION']))],
  eff=[('CommerceModifiers', commerce(0, 10)), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_ETHOLOGY_FIELD_STATION', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10), ('TOURISM', 3)], flav=[('SCIENCE', 7), ('CULTURE', 3)], nuke=True,
  summary='+10 percent research, +3 culture (doubles), every Ethology Field Station +2 research, Great Scientist points; '
          'needs pop 10 and an Ethology Field Station',
  pedia="On 14 July 1960 Jane Goodall, a young Englishwoman with no degree, sent and funded by the palaeoanthropologist "
        "Louis Leakey, arrived at Gombe Stream on the eastern shore of Lake Tanganyika in Tanzania to study wild "
        "chimpanzees. She watched a grey-chinned male she named David Greybeard push stalks of grass into a termite "
        "mound and pull them out covered with termites, a wild animal using a tool, and Leakey answered that now we must "
        "redefine tool, redefine man, or accept chimpanzees as humans. She went on to find that chimpanzees hunt "
        "and eat monkeys and, between 1974 and 1978, that two communities could wage a war. The Gombe Stream Research "
        "Centre was set up in 1967 to carry on the work, and its records of individual chimpanzees now span "
        "generations. Goodall died in 2025.",
  strategy="The longest study of wild apes makes this city a centre of research and lasting culture and trains Great "
           "Scientists, and every Ethology Field Station in your realm adds research. It needs an Ethology Field "
           "Station and a large population.",
  icon='A chimpanzee crouched by a red termite mound, poking a long grass stem into a hole. Dark brown, rusty red and '
       'forest green.',
  splash='A forested valley above the blue water of Lake Tanganyika: a young woman researcher in khaki with her hair '
         'tied back sits quietly in the undergrowth with a notebook, watching a grey-chinned chimpanzee fish for '
         'termites with a grass stem at a tall red termite mound while a mother and infant look on. Morning light '
         'through the trees, rich greens, red earth and lake blue.')

# ------------------------------------------------------------------ Rewilding (Information, cost column 88)
B(key='HZ_REINTRODUCTION_CENTRE', kind='REG', name='Reintroduction Centre', tech=RW, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(PARKS))],
  eff=[('iHealth', 2), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))],
  props=[('AIR_POLLUTION', -25), ('WATER_POLLUTION', -25), ('TOURISM', 3)], flav=[('GROWTH', 4), ('CULTURE', 3)],
  summary='+2 health, +1 happiness, +3 culture, -25 air and water pollution, +3 tourism; needs a Ranger Station, a '
          'State Park, the National Park or a Wildlife Corridor',
  pedia="Bringing a lost species home is slow work. Animals are bred in captivity or caught where they are still "
        "common, checked for disease and held for weeks in pens at the release site so that they learn the place "
        "before the gates open; the fourteen wolves brought from Alberta to Yellowstone in January 1995 spent the "
        "winter in pens in the Lamar Valley and were set free that March. The Arabian oryx, hunted out of the wild by "
        "1972, was bred from a herd started in 1962 by the Phoenix Zoo and the Fauna and Flora Preservation Society, "
        "was returned to Oman from 1980 and in 2011 became the first animal to move from extinct in the wild back to "
        "vulnerable.",
  strategy="Returning wolves, horses and beavers to the land around this city makes it healthier and cleaner, adds "
           "culture and draws visitors. It needs a Ranger Station, a State Park, the National Park or a Wildlife "
           "Corridor.",
  icon='An open wooden gate of a release pen with a grey wolf stepping out into tall grass towards distant mountains. '
       'Wood brown, grey and meadow green.',
  splash=None)

# ------------------------------------------------------------------ Assisted Migration (Transhuman, cost column 118)
B(key='HZ_FAUNAL_TRANSLOCATION_STATION', kind='REG', name='Faunal Translocation Station', tech=AM, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], cats=MARS_MOON,
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)])),
       ('TerrainYieldChanges', terrain_yields([('TERRAIN_GREEN_MARS', (1,)), ('TERRAIN_GREEN_MOON', (1,))]))],
  props=[], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='+1 food on every worked green Mars or green Moon plot, +10 research, 1 Scientist slot, +2 happiness; Mars '
          'and Moon cities',
  pedia="A world made green still has no animals. A faunal translocation station is the gateway through which they "
        "come: a quarantine and breeding hall under pressure domes where founder stocks, shipped as frozen embryos, "
        "eggs and young animals, are raised, screened for disease and given time to adjust, before they are released "
        "in stages, first into pens on the new land and then into the open. The plan follows the practice of "
        "conservation translocation on Earth and decades of experiments that kept rodents, fish and insects alive in "
        "orbit. The order of arrival matters: earthworms, soil mites and pollinators first, so that the new soil "
        "lives and the plants set seed, then grazers, and predators last, when there is enough for them to eat.",
  strategy="Founder animals raised here make the green land of Mars and the Moon richer: every green plot this city "
           "works yields more food, and the station adds research and happiness. It can be built in any Martian or "
           "lunar city and pays more as the land turns green.",
  icon='A pressure dome with a row of glass pens inside holding a small deer, a beehive and a tray of earthworms, red '
       'ground outside. Glass blue, rust red and green.',
  splash=None)

B(key='HZ_MARTIAN_GRAZING_RANGE', kind='REG', name='Martian Grazing Range', tech=AM, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), cats=MARS,
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_GREEN_MARS'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_FAUNAL_TRANSLOCATION_STATION']))],
  eff=[('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 10)),
       ('TerrainYieldChanges', terrain_yields([('TERRAIN_GREEN_MARS', (0, 0, 1))]))],
  props=[], flav=[('GROWTH', 4), ('CULTURE', 3)],
  summary='+1 commerce on every worked green Mars plot, +2 health, +2 happiness, +10 culture; Mars; needs green Mars '
          'in reach and a Faunal Translocation Station',
  pedia="A cold, thin-aired Mars made green would first carry tundra and steppe, not forest. The model for keeping "
        "such land open is Pleistocene Park in north-east Siberia, where Russian ecologists have released Yakutian "
        "horses, moose, reindeer, musk oxen, bison and yaks to turn mossy tundra back into the grassland of the "
        "ice-age mammoth steppe. Grazing animals crop and fertilise the grass and trample the snow so that the winter "
        "cold reaches the frozen ground, and open grassland reflects more sunlight than forest. On a young Mars, hardy "
        "grazers bred for the cold would do the same work on the new meadows and give the settlers wool, hides and "
        "the sight of herds under an open sky.",
  strategy="Herds on the green steppe make this Martian city healthier and happier and add culture, and every green "
           "plot it works yields more commerce. It needs green land nearby and a Faunal Translocation Station in the "
           "city.",
  icon='A small herd of shaggy musk oxen and horses grazing on a green slope under a butterscotch Martian sky, a red '
       'crater rim behind. Green, rust and pale gold.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know round-8 technologies (exit 3, "not a technology of the game or of the round-7 plan");
# each row was therefore run against a live technology of the SAME cost column as a proxy (notes_CZ.md)
REHOME = [
    ('BUILDING_FARM_ANIMAL_OXEN', 'building', 'TECH_TRADE', DA,
     'Farm - Animal (Oxen) raises oxen, the draught animal of the technology. rehome_check.py cannot judge round-8 '
     'technologies; proxy run against TECH_POTTERY (cost column 21 = Draught Animals): VERDICT: SAFE-EARLIER (column '
     '25 -> 21; nothing stranded)'),
    ('BUILDING_GOVERNORS_MENAGERIE', 'building', 'TECH_MONARCHY', MN,
     'A ruler\'s collection of wild animals is exactly a menagerie. rehome_check.py cannot judge round-8 technologies; '
     'proxy run against TECH_LINGUISTICS (cost column 31 = Menageries): VERDICT: SAFE-SAME (31 -> 31; nothing '
     'stranded). In research order it can come later than today, because Menageries also needs Falconry'),
    ('BUILDING_REWILDERNESS', 'building', 'TECH_GAIA_ECOLOGY', RW,
     'Its own pedia defines rewilding. rehome_check.py cannot judge round-8 technologies; proxy run against TECH_CLONING '
     '(cost column 88 = Rewilding): VERDICT: SAFE-EARLIER (116 -> 88; nothing stranded; it still waits for its '
     'Chemosynthesis Plant Farm, column 106)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Niko Tinbergen', 'Dutch-British ethologist, 1907-1988; gulls and sticklebacks, the four questions of ethology; Nobel 1973'),
    ('UNIT_SCIENTIST', 'Karl von Frisch', 'Austrian ethologist, 1886-1982; the dance language of honeybees; Nobel 1973'),
    ('UNIT_SCIENTIST', 'Jane Goodall', 'English primatologist, 1934-2025; chimpanzees of Gombe from 1960, tool use'),
    ('UNIT_SCIENTIST', 'Anton Dohrn', 'German zoologist, 1840-1909; founded the Naples Zoological Station (1872)'),
    ('UNIT_SCIENTIST', 'Charles Elton', 'English ecologist, 1900-1991; The Ecology of Invasions by Animals and Plants (1958)'),
    ('UNIT_SCIENTIST', 'Michael Soule', 'American conservation biologist, 1936-2020; with Reed Noss framed rewilding (1998)'),
    ('UNIT_GREAT_STATESMAN', 'Stamford Raffles', 'British colonial administrator, 1781-1826; founder and first president of the Zoological Society of London'),
    ('UNIT_MERCHANT', 'Carl Hagenbeck', 'German animal dealer, 1844-1913; opened his Tierpark at Stellingen with barless moated enclosures (1907)'),
    ('UNIT_GREAT_ENGINEER', 'Jean Nicolas Jadot', 'Lorraine architect, 1710-1761; designed the menagerie of Schoenbrunn (1745-1752)'),
    ('UNIT_ARTIST', 'Gerald Durrell', 'English naturalist and writer, 1925-1995; founded the Jersey Zoo for captive breeding (1959)'),
]

HINTS = [
    "The Zoological Society of London, the Beast's crown, needs Royal Hunting Parks and Zoological Stations: start the "
    "parks early, at Menageries, and the stations on your coasts once you reach Zoological Gardens.",
    "On Mars and the Moon a Faunal Translocation Station adds food to every green plot its city works, so build it "
    "before the terraforming crews turn the land green.",
]


# ====================================================================================== EMIT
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e['key'] == CAPSTONE and USE_TRADITION:
        # guide 4.3: exactly this block, immediately before <MapCategoryTypes> (schema line 1024)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return sorted(PLAN_CZ, key=lambda x: float(PLAN_CZ[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CZ[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CZ if t not in TECHS] + [t for t in TECHS if t not in PLAN_CZ]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CZ (round 8 "Crescendo", thread "the Beast"): people and animals - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CZ, 'Modules', 'Horizons', 'Horizons_CZ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CZ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CZ_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CZ, 'techs_CZ.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CZ[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CZ, 'art_CZ.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CZ, 'rehome_CZ.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CZ, 'gp_names_CZ.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CZ, 'hints_CZ.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
