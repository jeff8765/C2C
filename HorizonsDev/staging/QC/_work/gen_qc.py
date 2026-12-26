# -*- coding: utf-8 -*-
# Generator for Horizons batch QC (round 4 "Curiosities": cabinets of curiosity - collections, puzzles, hoax machines).
# One data table -> building XML, game text XML, art request TSV.  Edit here, then:  python gen_qc.py
# 8 World Wonders, 3 ordinary buildings, 1 set National Wonder (The Kunstkammer).
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
QC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(QC))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'WW': 6, 'NW': 2, 'REG': 1}


def cost(tech, cls):
    return COST_BASE[R['techs'][tech]['x']] * MULT[cls]


# ------------------------------------------------------------------ block helpers (value shapes copied from live entries)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def percents(g=0, r=0, c=0, e=0):            # hundredths of a point (100 = +1), same order
    return ('list', 'iCommercePercent', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def amounts(items):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', 1)]) for b in items])


def pop_gate(n):
    # one-time "city needs at least n citizens to BUILD it" (CvCity::canConstruct); never iPrereqPopulation, which is
    # re-checked every turn and switches a finished building off when the city shrinks (round-3 coordinator rule)
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])])


def spec_commerce(pairs):
    return ('raw', [('SpecialistCommerceChange', [('SpecialistType', s), ('CommerceChanges', c)]) for s, c in pairs])


def bonus_commerce(pairs):
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', c)]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', c)]) for b, c in pairs])


def spec_slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', f), ('iFlavor', n)]) for f, n in pairs])


CULTURE_DOUBLES = commerce(0, 0, 1000)       # culture doubles after 1000 game years, as on the live culture wonders

# ------------------------------------------------------------------ the table
# key: Type without BUILDING_ ; cls WW / NW / REG ; sizes: iCostSize/Count/Materials/Complexity ratings (house style)
# gates: list of (tag, value) placed before ObsoleteTech ; eff: list of (tag, value) in output order ; gp: (unit, points)
B = [
    dict(key='HZ_MAKAPANSGAT_PEBBLE', cls='WW', name='Makapansgat Pebble', tech='TECH_GATHERING',
         obs='TECH_SCULPTURE', adv='ADVISOR_CULTURE', sound=None, sizes=(0, 0, 0, 1), asset=2,
         gates=[('bWater', 1), ('bRiver', 1)],
         eff=[('CommerceChanges', commerce(0, 0, 1)), ('iHappiness', 1), ('iLineOfSight', 1)],
         gp=None, flav=[('FLAVOR_CULTURE', 4), ('FLAVOR_GROWTH', 2)]),
    dict(key='HZ_PHAISTOS_DISC', cls='WW', name='Phaistos Disc', tech='TECH_IDEOGRAMS',
         obs='TECH_UNIVERSAL_TRANSLATOR', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_LIBRARY', sizes=(0, 0, 1, 2), asset=6,
         gates=[('PrereqOrBuildings', blist(['BUILDING_TABLET_MAKER', 'BUILDING_ANTIQUE_SHOP']))],
         eff=[('CommerceChanges', commerce(0, 0, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('SpecialistCommerceChanges', spec_commerce([('SPECIALIST_SCIENTIST', commerce(0, 0, 1)),
                                                           ('SPECIALIST_GREAT_SCIENTIST', commerce(0, 0, 1))])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 3)]))],
         gp=('UNIT_ARTIST', 1), flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_SCIENCE', 4)]),
    dict(key='HZ_ENNIGALDI_NANNAS_MUSEUM', cls='WW', name="Ennigaldi-Nanna's Museum", tech='TECH_HERITAGE',
         obs=None, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM', sizes=(0, 0, 1, 2), asset=8,
         # the Stele and the two buildings that later replace it (a prerequisite must be an ACTIVE building)
         gates=[('PrereqOrBuildings', blist(['BUILDING_STELE', 'BUILDING_FUNERARY_SERVICES',
                                             'BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT']))],
         eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('FreeSpecialistCounts', free_spec([('SPECIALIST_SCIENTIST', 1)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 4)]))],
         gp=('UNIT_SCIENTIST', 1), flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_SCIENCE', 4)]),
    dict(key='HZ_HEROS_AUTOMATON_THEATRE', cls='WW', name="Hero's Automaton Theatre", tech='TECH_ANCIENT_MACHINERY',
         obs='TECH_MOTION_PICTURES', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_THEATRE', sizes=(0, 0, 1, 2), asset=8,
         gates=[('PrereqOrBuildings', blist(['BUILDING_PUPPET_THEATER', 'BUILDING_THEATRE']))],
         eff=[('CommerceChanges', commerce(0, 0, 3)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('BuildingHappinessChanges', bhappy([('BUILDING_PUPPET_THEATER', 1), ('BUILDING_THEATRE', 1)])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 4)]))],
         gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GROWTH', 6)]),
    dict(key='HZ_VOYNICH_MANUSCRIPT', cls='WW', name='Voynich Manuscript', tech='TECH_ALCHEMY',
         obs=None, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', sizes=(3, 0, 1, 2), asset=10,
         gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
         eff=[('CommerceChanges', commerce(0, 2, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('iGreatPeopleRateModifier', 25),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 5)]))],
         gp=('UNIT_GREAT_SPY', 2), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_ESPIONAGE', 4), ('FLAVOR_CULTURE', 2)]),
    dict(key='HZ_MUSEUM_WORMIANUM', cls='WW', name='Museum Wormianum', tech='TECH_CRITICAL_THOUGHT',
         obs=None, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_MUSEUM', sizes=(3, 0, 1, 2), asset=10,
         gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_CABINET_OF_CURIOSITIES']))],
         eff=[('CommerceChanges', commerce(0, 4, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('BonusCommercePercentChanges', bonus_commerce([('BONUS_IVORY', percents(0, 0, 200)),
                                                              ('BONUS_WHALE', percents(0, 0, 200))])),
              ('SpecialistCounts', spec_slots([('SPECIALIST_SCIENTIST', 2)])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 15), ('PROPERTY_TOURISM', 4)]))],
         gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 4)]),
    dict(key='HZ_KEMPELENS_CHESS_TURK', cls='WW', name="Kempelen's Chess Turk", tech='TECH_ENLIGHTENMENT',
         obs='TECH_COMPUTER_SCIENCE', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_THEATRE', sizes=(3, 0, 1, 2), asset=10,
         gates=[('PrereqOrBuildings', blist(['BUILDING_WATCHMAKERS_SHOP', 'BUILDING_HYPERMARKET']))],
         eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES), ('iHappiness', 2),
              ('FreeSpecialistCounts', free_spec([('SPECIALIST_SPY', 1)])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 6)]))],
         gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_ESPIONAGE', 4), ('FLAVOR_PRODUCTION', 2)]),
    dict(key='HZ_BARNUMS_AMERICAN_MUSEUM', cls='WW', name="Barnum's American Museum", tech='TECH_JOURNALISM',
         obs=None, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COLOSSEUM', sizes=(3, 0, 1, 2), asset=10,
         gates=[('ConstructCondition', pop_gate(8)), ('PrereqInCityBuildings', blist(['BUILDING_THEATRE']))],
         eff=[('CommerceChanges', commerce(8, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES), ('iHappiness', 2),
              ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_DIME_MUSEUM', 1)])),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 10)]))],
         gp=('UNIT_MERCHANT', 2), flav=[('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 4), ('FLAVOR_GROWTH', 4)]),
    # ---- ordinary buildings
    dict(key='HZ_CABINET_OF_CURIOSITIES', cls='REG', name='Cabinet of Curiosities', tech='TECH_HUMANISM',
         obs=None, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM', sizes=(1, 1, 1, 1), asset=2,
         gates=[],
         eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 3), ('PROPERTY_TOURISM', 1)]))],
         gp=None, flav=[('FLAVOR_CULTURE', 4)]),
    dict(key='HZ_DIME_MUSEUM', cls='REG', name='Dime Museum', tech='TECH_GAS_LIGHTING',
         obs=None, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_THEATRE', sizes=(1, 1, 1, 1), asset=2,
         gates=[],
         eff=[('CommerceChanges', commerce(2, 0, 1)), ('iHappiness', 1),
              ('PropertyManipulators', props([('PROPERTY_TOURISM', 2)]))],
         gp=None, flav=[('FLAVOR_GOLD', 3), ('FLAVOR_GROWTH', 3)]),
    dict(key='HZ_ESCAPE_ROOM', cls='REG', name='Escape Room', tech='TECH_ONLINE_COMMUNITY',
         obs=None, adv='ADVISOR_CULTURE', sound=None, sizes=(1, 1, 1, 1), asset=2,
         gates=[],
         eff=[('CommerceChanges', commerce(3, 0, 2)), ('iHappiness', 2),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 6)]))],
         gp=None, flav=[('FLAVOR_GROWTH', 3), ('FLAVOR_GOLD', 2)]),
    # ---- the set National Wonder: needs three of the batch's World Wonders; the Voynich Manuscript and the Museum
    # Wormianum never go obsolete (anchors, see horizons-pack.md: obsolete prerequisites are waived)
    dict(key='HZ_KUNSTKAMMER', cls='NW', name='The Kunstkammer', tech='TECH_ENLIGHTENMENT',
         obs=None, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM', sizes=(2, 0, 1, 2), asset=6,
         gates=[('ConstructCondition', pop_gate(7)),
                ('PrereqAmountBuildings', amounts(['BUILDING_HZ_VOYNICH_MANUSCRIPT', 'BUILDING_HZ_MUSEUM_WORMIANUM',
                                                   'BUILDING_HZ_KEMPELENS_CHESS_TURK']))],
         eff=[('CommerceChanges', commerce(0, 0, 4)), ('CommerceChangeDoubleTimes', CULTURE_DOUBLES),
              ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CABINET_OF_CURIOSITIES', commerce(0, 1, 2)),
                                                     ('BUILDING_MUSEUM', commerce(0, 1, 2))])),
              ('PropertyManipulators', props([('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 8)]))],
         gp=('UNIT_ARTIST', 2), flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_SCIENCE', 4)]),
]

# ------------------------------------------------------------------ text: (pedia, strategy)
T = {}
T['HZ_MAKAPANSGAT_PEBBLE'] = (
    "In 1925 Wilfred Eitzman, a local schoolteacher, picked a reddish-brown pebble of jasperite out of a dolomite cave "
    "in the Makapan Valley of South Africa. It fits in the palm of a hand, and natural weathering has pitted and chipped "
    "it into a face: two deep-set eyes, a brow and a small mouth, with more faces appearing when it is turned. The cave "
    "deposit is between two and a half and three million years old and also held the bones of australopithecines, "
    "while the nearest stone of this kind lies kilometres away. Eitzman suggested that it had been carried into the "
    "cave because of its face, and in 1974 the anatomist Raymond Dart argued that one of those early hominins had done "
    "it. No human hand ever worked it, and nobody can prove the story. If it is true, this is the oldest thing anyone ever "
    "kept just because it looked back.",
    "A tiny wonder for a river or coastal city at the very start: a little happiness and culture, and the city sees a "
    "little farther with the pebble keeping watch. Its charm fades once your sculptors can carve faces of their own.")
T['HZ_PHAISTOS_DISC'] = (
    "On 3 July 1908 the Italian archaeologist Luigi Pernier, excavating the Minoan palace of Phaistos in southern "
    "Crete, found a disc of fired clay about sixteen centimetres across. Both faces carry a spiral of 242 little "
    "pictures made from 45 different signs - a walking man, a head with a crest of feathers, a fish and a ship among "
    "them - divided into 61 groups by incised lines. Each sign was pressed into the wet clay with its own stamp, which "
    "makes the disc an early example of printing with movable type, thousands of years before Gutenberg. It is the "
    "only known text in its script, and most scholars doubt that it can be read unless more turn up. That has not "
    "stopped anyone. Since 1908 the disc has been confidently deciphered as a prayer, a board game and a geometric "
    "theorem, among many other things, and never the same way twice.",
    "Scholars who cannot read it write about it instead: every Scientist in your empire, settled Great Scientists "
    "included, adds culture. It needs a "
    "Tablet Maker or an Antique Shop, and it stays a mystery until someone develops a Universal Translator.")
T['HZ_ENNIGALDI_NANNAS_MUSEUM'] = (
    "In 1925 the archaeologist Leonard Woolley, digging at Ur in southern Iraq, came upon half a dozen objects of very "
    "different ages lying together on one floor: a Kassite boundary stone carved with the emblems of gods, a fragment "
    "of a statue of King Shulgi, who had ruled Ur some fifteen hundred years earlier, and a clay foundation cone of a "
    "king of Larsa. A little way off lay a small clay drum inscribed in Sumerian and Babylonian that copied old royal "
    "bricks 'for the marvel of beholders'; Woolley called it the earliest museum label known. The collection belonged "
    "to Ennigaldi, high priestess of the moon god at Ur in the sixth century BC and "
    "daughter of Nabonidus, the last king of Babylon, himself a keen digger of ancient foundations. Nabonidus "
    "once dated a foundation deposit of an early king to 3,200 years before his own time. He was out by about fifteen "
    "hundred years, but nobody could check.",
    "The first museum, with the first labels: culture and education for the city, and a free Scientist to look after "
    "the collection. It needs a Stele in the city, or one of the buildings that later take its place.")
T['HZ_HEROS_AUTOMATON_THEATRE'] = (
    "Hero of Alexandria, an engineer who probably worked in the first century AD, wrote a book on making automata, and "
    "its most charming chapter describes a theatre that ran itself. Before the guests a wooden cart rolled out on its "
    "own, driven by a falling weight and cords wound around its axle, and stopped. On it stood a little temple with a "
    "statue of Dionysus. A flame leapt up on the altar, wine and milk spurted from the god's cup and staff, and small "
    "figures of his followers danced around the temple to the sound of drums and cymbals. Then the god turned, the show "
    "was played again on the other side, and the cart rolled back to where it had started. Every move was set in "
    "advance by the way the cords were wound, and a modern professor of robotics has called the cart a programmable "
    "machine. Nobody had to pull a single string.",
    "Mechanical puppets improve every show: each Puppet Theater and Theatre in your empire makes its city happier, and "
    "the wonder draws Great Engineers. It needs a Puppet Theater or Theatre in the city and goes out of date once "
    "motion pictures arrive.")
T['HZ_VOYNICH_MANUSCRIPT'] = (
    "About 240 pages of calfskin vellum, radiocarbon-dated at the University of Arizona in 2009 to between 1404 and "
    "1438, are covered in a flowing script that belongs to no known language. The pictures do not help: plants nobody "
    "has convincingly identified, star charts, rows of apothecary jars, and pools of green water joined by pipes. Its first certain "
    "owner, the Prague alchemist Georg Baresch, wrote in 1639 to the Jesuit scholar Athanasius Kircher for help; a "
    "later letter repeats a story that Emperor Rudolf II had paid 600 ducats for it. The book dealer Wilfrid Voynich "
    "bought it in 1912. In 1921 a professor announced that microscopic shorthand hidden in its letters proved it the "
    "work of Roger Bacon; the shorthand was cracks in the dried ink. The codebreaker William Friedman and his study "
    "groups failed too. A later dealer, unable to sell it, gave it to Yale in 1969, where it still waits for a reader.",
    "A book nobody can read draws every kind of genius to a city with a Library: Great People are born faster there, "
    "and the would-be codebreakers earn Great Spy points. It never goes out of date, because nobody has read it yet.")
T['HZ_MUSEUM_WORMIANUM'] = (
    "Ole Worm, a Danish physician and professor at the University of Copenhagen, filled his house with the world: "
    "minerals, plants, stuffed animals, fossils and objects made by the peoples of the Americas. Collectors of his day "
    "prized the unicorn horn as an antidote to poison. In 1638 Worm argued in a dissertation that these horns came from "
    "no unicorn but from the narwhal, an Arctic whale whose single spiral tooth can grow longer than a man, and his "
    "collection held a narwhal skull with the tusk still in place to show it. He died in 1654, having stayed in "
    "Copenhagen to treat the sick during a plague. A year later his son published the catalogue, Museum Wormianum, "
    "whose engraving of the crowded room became the classic image of a cabinet of curiosities, and King Frederick III "
    "bought the collection. Soon afterwards the same king had a throne made of narwhal tusks, presented as unicorn "
    "horn.",
    "A scholar's museum for a city with a Cabinet of Curiosities: research, Scientist posts and Great Scientists, and "
    "the city gains culture if it has Ivory or Whales. The unicorns are optional.")
T['HZ_KEMPELENS_CHESS_TURK'] = (
    "In 1770 Wolfgang von Kempelen, an official of Empress Maria Theresa, showed at Schoenbrunn Palace a life-size "
    "figure in Ottoman robes and a turban, seated behind a cabinet topped by a chessboard. Before each game its cabinet "
    "was opened on a thicket of gears; then the figure played, and usually won. Over the next 84 years, between long "
    "spells in storage, it was shown across Europe and America. Benjamin Franklin played it in Paris; in 1809, the "
    "story goes, Napoleon tried illegal moves until it swept the pieces off the board. Poe wrote an essay to expose "
    "it; Edmund Cartwright, wondering whether weaving could be harder than chess, went on to build a power loom. The "
    "secret was a strong player folded inside, who followed the game through magnets under the board and worked the "
    "arm by candlelight. Fire destroyed it in Philadelphia in 1854; three years later the son of its last owner "
    "published the full secret.",
    "Machines that seem to run themselves usually have somebody inside: this city gets a free Spy, happier crowds and "
    "Great Engineer points. It needs a Watchmaker's Shop or a Hypermarket and retires once real computers learn the "
    "game.")
T['HZ_BARNUMS_AMERICAN_MUSEUM'] = (
    "In 1841 the showman Phineas Taylor Barnum bought Scudder's American Museum on Broadway in New York on credit "
    "and reopened it under his own name; it drew crowds until fire destroyed it in 1865. A quarter of a dollar bought "
    "stuffed animals, "
    "menageries, an aquarium and moral plays in a lecture room; at its peak the museum stayed open fifteen "
    "hours a day and drew up to 15,000 visitors daily. Its most famous exhibit was the Feejee Mermaid, the upper half "
    "of a monkey sewn to the tail of a fish, which Barnum rented from a Boston museum for twelve and a half dollars a "
    "week and announced through letters to the newspapers about a Dr. Griffin, played by one of his assistants. When "
    "a holiday crowd would not leave, Barnum later wrote, he had a sign painted reading To the Egress; visitors hoping "
    "for a rare animal found themselves in the street.",
    "Gold, happiness and crowds of tourists for a large city with a Theatre, and every Dime Museum in your empire "
    "becomes a little more cheerful. Build it once your people have money to spend on humbug.")
T['HZ_CABINET_OF_CURIOSITIES'] = (
    "From the sixteenth century, princes, physicians, apothecaries and scholars all over Europe filled a room or a "
    "cabinet with things that made visitors stare: shells and corals, minerals and fossils, carved coconut cups, "
    "ancient coins, clockwork toys and the skins of strange birds. The Germans called such a room a Wunderkammer, a "
    "chamber of wonders. Much of it was not what it claimed to be. The unicorn horns were narwhal tusks; the tongue "
    "stones that, as Pliny reported without believing it, were said to fall from the sky during eclipses of the moon "
    "were fossil sharks' teeth, as the anatomist Nicolas Steno argued in 1667 after dissecting a shark's head; and the "
    "birds of paradise reached Europe without their feet, so that "
    "collectors decided the birds never landed. Arranged, labelled and argued over, these cabinets became the seed of "
    "natural history and of the modern museum.",
    "A small local chamber of wonders: a little culture, happiness and education, and visitors who come to stare. A "
    "Kunstkammer makes every cabinet in your empire richer.")
T['HZ_DIME_MUSEUM'] = (
    "Barnum's success in New York found imitators everywhere. In the 1880s and 1890s dime museums opened in cities "
    "across the United States as cheap palaces of wonder for the new working crowds: for a dime a visitor could see "
    "stuffed animals and live ones, waxworks, mechanical marvels and a show in the lecture hall, all in an hour off "
    "from the factory. Their owners borrowed Barnum's methods along with his exhibits - loud banners, outrageous claims, "
    "a band on the balcony - and their tiny stages trained a generation of performers. The young Harry Houdini spent "
    "years on their stages before vaudeville made him a star. After 1900 the dime museums faded as their audiences moved "
    "on to vaudeville and then to the moving pictures.",
    "A cheap palace of wonders: a little gold, culture and happiness, and a few tourists. Barnum's American Museum "
    "makes every one of them more cheerful.")
T['HZ_ESCAPE_ROOM'] = (
    "In 2007 SCRAP, the publisher of a free magazine in Kyoto, turned a computer game into a room. Online escape-the-room "
    "games, in which a player clicks around a locked room for clues, had become a craze in Japan, and the company "
    "wondered what would happen if real people were shut in instead. Teams of friends and strangers paid to be locked "
    "up with padlocks, hidden compartments, ciphers and a clock, usually with an hour to get out. Within a few years "
    "the idea had spread to Europe and North America, and by the 2010s thousands of escape rooms were open around the "
    "world, in old shops, basements and offices, built as pirate ships, laboratories, tombs and spy hideouts. It may be "
    "the only kind of locked room that people book weeks in advance.",
    "Happiness, ticket money and a little culture, and teams who think their way out raise the city's education. "
    "Worth building wherever the crowds are bored.")
T['HZ_KUNSTKAMMER'] = (
    "Kunstkammer, art chamber, and Wunderkammer, chamber of wonders, were the names German princes gave to the "
    "collecting rooms that became a mark of rank from the sixteenth century. Emperor Rudolf II's in Prague was "
    "unrivalled north of the Alps: corals and gems, clocks and automata, paintings and natural wonders of every kind, "
    "and a letter of the 1660s claims that he paid 600 ducats for a book nobody could read. In Copenhagen the royal "
    "Kunstkammer of Frederick III took in the whole museum of Ole Worm after his death in 1654. In St Petersburg Peter "
    "the Great opened his Kunstkamera in 1714 and bought entire Dutch cabinets for it; the story goes that, rather than "
    "charge admission, he had visitors offered coffee or a glass of vodka. The princely chambers were the parents of "
    "the national museum: in 1825 the Danish one was broken up to found new museums, among them the National Museum "
    "of Denmark.",
    "Own the Voynich Manuscript, the Museum Wormianum and Kempelen's Chess Turk, and the national chamber of wonders "
    "lends out its treasures: every Cabinet of Curiosities and Museum in your empire gains research and culture. The "
    "host city draws tourists and Great Artists.")

# ------------------------------------------------------------------ art requests: (icon subject, splash subject, notes)
A = {}
A['HZ_MAKAPANSGAT_PEBBLE'] = (
    "A smooth, rounded reddish-brown pebble resting on pale cave dust. Its natural dark pits and one chipped groove make "
    "an unmistakable face - two deep-set eyes and a small pursed mouth - looking straight at the viewer, slightly "
    "surprised.",
    "Inside a dim dolomite cave in the South African bush, looking out through the entrance at a bright golden savanna. "
    "In the foreground, on a flat rock in a pool of light, sits the reddish-brown pebble with its accidental face (two "
    "dark eye-pits, a small mouth). Squatting in front of it, nose to nose with the pebble, is a small hairy early "
    "hominin (an australopithecine: upright body, ape-like face, long arms), studying it with great seriousness. Warm "
    "late-afternoon light, dust in the air.",
    "Ochre, rust red, bone white and savanna gold; gentle comedy - the hominin and the pebble are clearly looking at "
    "each other. No text.")
A['HZ_PHAISTOS_DISC'] = (
    "A round, pinkish-buff clay disc seen face-on, covered by a tight spiral of small stamped pictograms running from "
    "the rim to the centre - a walking man, a head with a feathered crest, a fish, a little ship - split into "
    "compartments by thin incised lines.",
    "A museum showcase at night, lit from below: the round clay disc stands upright on a stand, its spiral of stamped "
    "signs crisp, a mirror behind it showing the other side. Around the case, a scholar's desperate workspace: open "
    "notebooks, magnifying glasses, and a cork board covered in pinned sheets of scribbled guesses linked by red string, "
    "each sheet in a different hand and each contradicting the next (scribbles only, no readable words). An empty chair "
    "and a cold cup of coffee.",
    "Terracotta, warm museum gold and deep blue shadows; the disc's little pictograms should be clear and charming. No "
    "readable text anywhere.")
A['HZ_ENNIGALDI_NANNAS_MUSEUM'] = (
    "A small barrel-shaped clay drum covered in tiny wedge-shaped cuneiform marks, standing like a museum label in "
    "front of the broken stone head of a bearded Mesopotamian king.",
    "Ur in the sixth century BC: a mud-brick room in a temple-palace, lit by shafts of sun from high windows. Half a "
    "dozen old objects of very different ages stand together on the floor and on low benches: a broken fragment of a "
    "black stone statue of a king, a rounded boundary stone carved with divine emblems, a clay cone. Nearby, on its own "
    "little stand, a single small clay drum covered in cuneiform - the first museum label. A young Babylonian "
    "priestess-princess in a fringed robe and headband straightens it with great care, while in the doorway a bored "
    "visitor is studying the wrong object.",
    "Mud-brick ochre, black stone, touches of lapis blue; calm and dusty, with a gentle joke about museum visitors. No "
    "text.")
A['HZ_HEROS_AUTOMATON_THEATRE'] = (
    "A small four-wheeled wooden cart carrying a tiny columned temple with a statue of Dionysus holding a cup, a little "
    "flame on an altar in front, cords running down to the axle.",
    "Alexandria, first century AD, a banquet hall: a waist-high wooden cart has rolled out across the mosaic floor by "
    "itself. On it a miniature columned temple: a statue of Dionysus spills wine from his cup, a flame leaps on a tiny "
    "altar, and small bronze dancing women whirl around him to tiny drums and cymbals. Guests on couches stare in "
    "delight; one suspicious guest lifts a curtain looking for whoever pulls the strings - there is nobody. In the "
    "shadows a weight on a cord sinks slowly inside a tall tube.",
    "Bronze, polished wood, oil-lamp glow, Greek-Egyptian interior; wonder and mild suspicion. No text.")
A['HZ_VOYNICH_MANUSCRIPT'] = (
    "An open vellum book: on the left page a strange painted plant with knotted roots and mismatched leaves, on the "
    "right page lines of neat looping handwriting in an alphabet that does not exist.",
    "A rare-book reading room at night: the manuscript lies open on a cushioned cradle under a green reading lamp, "
    "showing a page of impossible painted plants and a page of round green pools joined by little pipes. Around the "
    "long table, three generations of would-be decipherers have fallen asleep over their notes - a monk with a quill, "
    "a 1940s codebreaker in shirtsleeves with stacks of punched cards, and a modern student with a laptop. The book "
    "seems to glow faintly, quite pleased with itself.",
    "Vellum cream, faded greens and browns, iron-gall ink, lamplight; cosy and slightly absurd. The script must look "
    "like writing but must not use real letters. No readable text.")
A['HZ_MUSEUM_WORMIANUM'] = (
    "A narwhal skull with its long, straight, spiral-grooved tusk lying across a small wooden shelf, the tusk running "
    "diagonally across the whole button.",
    "Ole Worm's cabinet in Copenhagen, 1650s, in the spirit of the famous engraving: a wood-panelled room lined to the "
    "ceiling with shelves of small labelled boxes, shells, minerals, antlers and horns; a stuffed polar bear cub, birds "
    "and large fish hang from the ceiling. On the table lies a narwhal skull with its tusk. A bearded scholar in black "
    "with a white ruff points triumphantly from a 'unicorn horn' in a gilded case to the identical tusk on the skull, "
    "while a richly dressed nobleman clutches his own expensive unicorn horn in dismay.",
    "Dark oak, parchment, ivory white, muted greens, warm window light; engraving-like clarity. The box labels are "
    "marks only, no readable words.")
A['HZ_KEMPELENS_CHESS_TURK'] = (
    "A carved wooden automaton in a turban and robes seated behind a cabinet with a chessboard on top, one hand lifting "
    "a chess piece; a tiny pair of human eyes peeks out of a crack in the cabinet's door.",
    "Schoenbrunn Palace, 1809: in a gilded hall the chess automaton - a stately carved figure in 18th-century Ottoman "
    "costume with a turban, fur-trimmed robe and long pipe, seated behind a large wooden cabinet whose doors stand open "
    "on brass gears - has just swept every piece off the board with one arm; the pieces fly through the air. Across "
    "the table a man in a grey military coat and bicorne hat (Napoleon, seen in profile) leans back in "
    "astonishment while courtiers gasp. A cut-away of the cabinet shows the secret: a cramped chess master with a "
    "candle, grinning.",
    "Gold, crimson, mahogany and brass, theatrical candlelight; playful, like a stage illusion revealed. Paint the "
    "automaton as a dignified mannequin, not a caricature. No text.")
A['HZ_BARNUMS_AMERICAN_MUSEUM'] = (
    "A tall showman's banner painted with a grinning mermaid that has a monkey's face and a fish's tail, beside a big "
    "pointing-hand sign aimed at an open door.",
    "New York, 1840s: the five-storey American Museum on Broadway, its whole facade covered in huge painted banners of "
    "exotic animals and one enormous mermaid, flags on the roof and a brass band on a balcony. Crowds in top hats and "
    "bonnets push in at the front door. In the foreground a cheerful family follows a giant pointing-hand sign and "
    "steps through a side door straight out onto the street, while the ticket seller behind them is already holding "
    "out his hand again.",
    "Victorian reds, golds and greens, bustle and gaslight glow; comic but warm. Signs and banners carry pictures only, "
    "no readable words.")
A['HZ_CABINET_OF_CURIOSITIES'] = (
    "A tall wooden cabinet with its doors flung open, the shelves crammed with a spiral shell, a branch of red coral, a "
    "small stuffed crocodile, a coconut cup on a silver stand, a long spiral narwhal tusk and a bright bird of paradise "
    "skin with no feet.",
    None,
    "Rich browns, coral red, gold and ivory; tidy clutter. No text.")
A['HZ_DIME_MUSEUM'] = (
    "A narrow Victorian storefront under a striped awning and a glowing gas lamp; in its window a stuffed bear standing "
    "on its hind legs and a wax figure in a top hat; a single silver dime in the foreground.",
    None,
    "Gaslight amber, red-and-cream stripes, night-blue street; cheerful. No text.")
A['HZ_ESCAPE_ROOM'] = (
    "A heavy wooden door with a big brass padlock, the key hanging on a hook just out of reach above it, an hourglass on "
    "the floor and a cipher wheel chalked on the wall.",
    None,
    "Moody purple and amber light, puzzle-box feel. No text.")
A['HZ_KUNSTKAMMER'] = (
    "An ornate ebony and gilt cabinet with many little drawers; on top stand a spiral narwhal tusk, a small open book "
    "of strange writing and a tiny turbaned chess automaton.",
    "A long vaulted princely chamber in a Renaissance palace, every wall covered with cabinets, shelves and painted "
    "panels: coral trees, ostrich eggs mounted in silver, a crocodile hanging from the ceiling, clocks and automata, a "
    "spiral narwhal tusk in a gilded stand, an old vellum book under glass, and in the middle of the room a turbaned "
    "chess automaton. A small boy in 18th-century clothes stares at everything at once, while a footman offers him a "
    "cup of coffee from a silver tray.",
    "Gilt, ebony, coral red, candle glow; abundance and joyful wonder. No text.")


# ------------------------------------------------------------------ writers
def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(b):
    t = 'BUILDING_' + b['key']
    cls = b['cls']
    L = [('Type', t)]
    if cls == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif cls == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', b['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if cls in ('WW', 'NW'):
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    if b['sound']:
        L.append(('ConstructSound', b['sound']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', b['tech'])]
    L += b['gates']
    if b['obs']:
        L.append(('ObsoleteTech', b['obs']))
    s = b['sizes']
    L += [('iCost', cost(b['tech'], cls)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    pm = None
    for tag, v in b['eff']:
        if tag == 'PropertyManipulators':
            pm = v
            continue
        L.append((tag, v))
    if b['gp']:
        L += [('GreatPeopleUnitType', b['gp'][0]), ('iGreatPeopleRateChange', b['gp'][1])]
    L.append(('iAsset', b['asset']))
    L.append(('Flavors', flavors(b['flav'])))
    if cls == 'WW':
        L += [('iConquestProb', 100), ('bNukeImmune', 1)]
    elif cls == 'NW':
        L.append(('bNeverCapture', 1))
    if pm:
        L.append(('PropertyManipulators', pm))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def check_text():
    problems = []
    for b in B:
        k = b['key']
        if k not in T or k not in A:
            problems.append('%s: text or art missing' % k)
            continue
        pedia, strat = T[k]
        icon, splash, notes = A[k]
        if (b['cls'] in ('WW', 'NW')) != (splash is not None):
            problems.append('%s: splash request must exist exactly for wonders' % k)
        for f, s in (('name', b['name']), ('pedia', pedia), ('strat', strat), ('icon', icon), ('splash', splash or ''),
                     ('notes', notes)):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s):
                problems.append('%s %s: non-ASCII or control character' % (k, f))
            if any(ch in s for ch in '%<>&\t'):
                problems.append('%s %s: forbidden character' % (k, f))
        n = words(pedia)
        if not 90 <= n <= 160:
            problems.append('%s: pedia has %d words (90-160)' % (k, n))
        if re.search(r'\d', strat):
            problems.append('%s: strategy contains a digit' % k)
        if len(re.findall(r'[.!?](\s|$)', strat)) > 2:
            problems.append('%s: strategy has more than two sentences' % k)
    return problems


def main():
    problems = check_text()
    keys = [b['key'] for b in B]
    if len(set(keys)) != len(keys):
        problems.append('duplicate key')
    # every set member must be one of this batch's World Wonders; at least one member must never go obsolete
    by = dict((b['key'], b) for b in B)
    for b in B:
        for tag, v in b['gates']:
            if tag == 'PrereqAmountBuildings':
                members = [m[1][0][1] for m in v[1]]
                anchors = [m for m in members if m[len('BUILDING_'):] in by and not by[m[len('BUILDING_'):]]['obs']]
                if not anchors:
                    problems.append('%s: set has no never-obsolete anchor' % b['key'])
                for m in members:
                    mb = by.get(m[len('BUILDING_'):])
                    if mb is None or mb['cls'] != 'WW':
                        problems.append('%s: set member %s is not a WW of this batch' % (b['key'], m))
                    elif R['techs'][mb['tech']]['x'] > R['techs'][b['tech']]['x']:
                        problems.append('%s: member %s unlocks after the set' % (b['key'], m))
                    elif mb['obs'] and R['techs'][mb['obs']]['x'] <= R['techs'][b['tech']]['x']:
                        problems.append('%s: member %s is obsolete before the set unlocks' % (b['key'], m))

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QC (round 4 "Curiosities"): cabinets of curiosity - 8 World Wonders, '
           '3 ordinary buildings and 1 set National Wonder -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for b in B:
        xml += building_xml(b)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(QC, 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_QC_CIV4BuildingInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(xml))

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    p = os.path.join(QC, 'XML', 'GameText', 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_QC_CIV4GameText.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(tx))

    rows = ['id\tkind\ttitle\tsubject\tnotes']
    for b in B:
        i = b['key'].lower()
        icon, splash, notes = A[b['key']]
        rows.append('\t'.join((i, 'icon', b['name'], icon, notes + ' 64x64 button: one bold silhouette, readable at 64 px.')))
        if splash:
            kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
            rows.append('\t'.join((i, 'splash', b['name'], splash, notes + ' 720x480 %s splash.' % kind)))
    open(os.path.join(QC, 'art_requests_QC.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(rows) + '\n')

    n = dict((c, sum(1 for b in B if b['cls'] == c)) for c in ('WW', 'NW', 'REG'))
    print('buildings %d (WW %d, NW %d, regular %d)' % (len(B), n['WW'], n['NW'], n['REG']))
    for b in B:
        x = R['techs'][b['tech']]
        print('  %-3s x%-3d %-34s %-26s %6d  obs %-26s pedia %3d w, strategy %2d w' % (
            b['cls'], x['x'], b['key'], b['tech'], cost(b['tech'], b['cls']), b['obs'] or '-',
            words(T[b['key']][0]), words(T[b['key']][1])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
    else:
        print('no problems')


if __name__ == '__main__':
    main()
