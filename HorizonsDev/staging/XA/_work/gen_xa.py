# -*- coding: ascii -*-
"""Generator for Horizons batch XA (round 8 "Crescendo"): "the Almanac" - 30 ordinary buildings and 10 World Wonders
on LIVE technologies for seven themes no thread owns (ROUND8_GUIDE 4.2 / 12.6, pack_topics_r8.md Part 2):

    G03 prehistoric healing          G07 calendars and the reckoning of years   G16 instrument makers
    G24 anatomy and dissection       G25 apprentices and mechanics' institutes  G47 unions and cooperatives (buildings)
    G60 startups and venture capital

    python gen_xa.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_XA_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_XA_CIV4GameText.xml
  art_XA.tsv
Edit here and re-run; never hand-edit the generated files. notes_XA.md is written by hand.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
XA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(XA))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def _tsv(path):
    lines = io.open(path, encoding='utf-8-sig').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


# frozen cost columns of the live technologies (ROUND8_GUIDE 1.4: never the live grid column)
COST_COL = dict((r['type'], int(r['cost_col'])) for r in _tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')))


def cost(tech, kind):
    return COST_BASE[COST_COL[tech]] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', 'SPECIALIST_' + s), ('iSpecialistCount', n)]) for s, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', 'UNITCOMBAT_' + u), ('iHeal', n)]) for u, n in pairs])


def free_bonus(b, n=1):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)])])


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


HEALERS = ['BUILDING_HEALERS_HUT', 'BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_MEDICAL_CLINIC',
           'BUILDING_HEALTHCARE_MEGACOMPLEX']
MARKETS = ['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT', 'BUILDING_MODERN_OFFICES']
PORTS = ['BUILDING_HARBOR', 'BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT',
         'BUILDING_OCEAN_ADMINISTRATION']
FORGES = ['BUILDING_FORGE', 'BUILDING_FOUNDRY', 'BUILDING_METALS_MEGACOMPLEX']
PRINTERS = ['BUILDING_PRINTERS_WORKSHOP', 'BUILDING_FACTORY_BOOKS', 'BUILDING_MANUFACTURING_DISTRICT']

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / WW; theme = G-number of pack_topics_r8.md Part 2;
# sizes = iCost Size / Count / Materials / Complexity ratings (the core habit; not read by the DLL)
SPEC = []


def B(**k):
    SPEC.append(k)


# ============================================================ G03 Prehistoric healing
B(key='HZ_SPLINT_BINDER', kind='REG', theme='G03', name='Splint Binder', tech='TECH_BINDING', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_STORAGE_PIT', 'BUILDING_GRANARY', 'BUILDING_BARTER_POST',
                                                          'BUILDING_TRADING_POST']))],
  obsolete='TECH_MEDICINE',
  eff=[('iHealth', 1), ('CommerceChanges', commerce(-1)), ('HealUnitCombatTypes', heal([('HEALS_AS_PEOPLE', 3)]))],
  props=[], flav=[('GROWTH', 3), ('MILITARY', 1)],
  summary='+1 health, -1 gold, units of people heal +3 here; needs a storage pit or barter post (or successors)',
  pedia="A broken arm or leg heals crooked unless the ends of the bone are set back in line and held still for weeks. "
        "The oldest splints that survive come from Egypt: graves of the Fifth Dynasty at Naga ed-Deir, some four and a "
        "half thousand years old, held bodies with splints still bound around their broken limbs, as the anatomist "
        "Grafton Elliot Smith described in 1908. The craft is probably far older than any grave that shows it. "
        "Skeletons from long before writing show broken bones that knitted again, and the Neanderthal known as "
        "Shanidar 1 lived on for years with healed fractures. To bind a splint needs only what the first makers of "
        "cord already had: straight sticks or strips of bark, a soft padding of moss or skin, and strong cord wound "
        "tight, but not too tight.",
  strategy="Splinted limbs mend straight: wounded units recover faster in this city and its people are a little "
           "healthier. It needs a storage pit or a barter post.",
  icon='Two straight wooden splints bound with crossed cords around a forearm, a coil of plant-fibre cord beside them. '
       'Wood brown, fibre tan and skin ochre.',
  splash=None)

B(key='HZ_BIRCH_TAR_HEALER', kind='REG', theme='G03', name='Birch Tar Healer', tech='TECH_ADHESIVES', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrFeature', features(['FEATURE_FOREST', 'FEATURE_FOREST_YOUNG', 'FEATURE_FOREST_ANCIENT']))],
  obsolete='TECH_ANTIBIOTICS',
  eff=[('iHealth', 1)],
  props=[('DISEASE', -3)], flav=[('GROWTH', 3)],
  summary='+1 health, disease -3 per turn; needs forest near the city',
  pedia="Heat birch bark where little air can reach it and it gives up a black, sticky tar. Neanderthals were already "
        "making it some 200,000 years ago, as finds at Campitello in Italy show, and later at Konigsaue in Germany, to "
        "fix stone tools into handles, and it stayed the great glue of the Stone Age: the Iceman Otzi, who died in the "
        "Alps about 5,300 years "
        "ago, still hafted his arrowheads and copper axe with it. People also chewed it. Lumps of birch tar bearing the "
        "prints of teeth, some of them children's, have been found at Huseby Klev in Sweden, nearly ten thousand years "
        "old, and at Kierikki in Finland. Chewing softened the glue, but the tar's phenols are strongly antiseptic, and "
        "birch tar went into later ointments for wounds. Otzi also carried two pieces of birch polypore fungus on "
        "leather thongs, perhaps a remedy for the whipworm in his gut.",
  strategy="Antiseptic tar from the birch woods keeps wounds clean: a little more health and less disease in this "
           "city. It needs forest near the city.",
  icon='A small clay pot of glossy black birch tar standing on a curl of white birch bark, a chewed dark lump beside it. '
       'White, black and birch-bark grey.',
  splash=None)

B(key='HZ_BOW_DRILL_TOOTH_HEALER', kind='REG', theme='G03', name='Bow-Drill Tooth Healer', tech='TECH_BEAD_MAKING',
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_BEADWORKER', 'BUILDING_BEADMAKERS_WORKSHOP', 'BUILDING_FACTORY_BEADS',
                                      'BUILDING_MANUFACTURING_DISTRICT']))],
  obsolete='TECH_MEDICINE',
  eff=[('iHealth', 1), ('iHappiness', 1)],
  props=[], flav=[('GROWTH', 2), ('CULTURE', 1)],
  summary='+1 health, +1 happiness; needs a Beadworker (or its successors)',
  pedia="Mehrgarh, near the Bolan Pass in Balochistan, is one of the oldest farming villages of South Asia. In its "
        "graves archaeologists found eleven molar crowns, from nine adults who lived between 7,500 and 9,000 years "
        "ago, with small round holes drilled into them. The holes are half a millimetre to three and a half "
        "millimetres deep, and some have edges smoothed by later chewing, so the patients were alive when they were "
        "drilled. The study published in Nature in 2006 called it a long tradition of proto-dentistry in an early "
        "farming culture. The tool was most likely the bow-driven flint drill with which the people of Mehrgarh bored "
        "their beads of lapis lazuli, turquoise and carnelian: the bead makers' skill turned to easing a toothache.",
  strategy="A tooth healer takes away the misery of toothache: this city is a little healthier and happier. It needs "
           "a Beadworker, whose drill it borrows.",
  icon='A bow drill with a leather thong wound round its shaft and a sharp flint point, beside a single molar with a tiny '
       'round hole. Wood brown, flint grey and tooth ivory.',
  splash=None)

B(key='HZ_TREPANATION_HUT', kind='REG', theme='G03', name='Trepanation Hut', tech='TECH_SHAMANISM', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(HEALERS))],
  obsolete='TECH_MEDICINE',
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 1, 1))],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 2), ('SCIENCE', 2)],
  summary='+1 health, +1 research, +1 culture, education +2; needs a Healer\'s Hut (or successors)',
  pedia="Trepanation, cutting or scraping a hole through the skull of a living person, is the oldest surgery that has "
        "left clear traces. More than 1,500 trepanned skulls of the Neolithic are known, between five and ten in every "
        "hundred skulls of that age. At Ensisheim in Alsace a man buried about 5000 BC had two large openings in his "
        "skull, and the front one had healed completely. Healing is the striking thing: many patients lived for months "
        "or years, the bone growing a smooth rim round the hole. The surgeons worked with flint and obsidian, most "
        "often by scraping the bone away little by little. Why they did it is less certain. Some cases follow a blow "
        "to the head, where lifting out broken bone helps; others may have been treatments for fits or headaches, or "
        "rites whose meaning is lost.",
  strategy="The first surgeons add health, research and a little culture to this city. It needs a Healer's Hut or a "
           "later house of healing.",
  icon='A human skull seen from above with a neat round opening in it, a flint scraper lying beside it. Bone white and '
       'flint grey on dark earth brown.',
  splash=None)

B(key='HZ_SHANIDAR_CAVE', kind='WW', theme='G03', name='Shanidar Cave', tech='TECH_NATUROPATHY', adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 1),
  gates=[('iPrereqPopulation', 3), ('PrereqOrBuildings', blist(['BUILDING_HZ_SPLINT_BINDER'] + HEALERS))],
  eff=[('iHealth', 1), ('iAreaHealth', 1), ('CommerceChanges', commerce(0, 0, 2))] + doubling() +
      [('HealUnitCombatTypes', heal([('HEALS_AS_PEOPLE', 5)]))],
  gp=('UNIT_DOCTOR', 2), props=[('TOURISM', 2)], flav=[('GROWTH', 5), ('CULTURE', 2)], nuke=True,
  summary='+1 health here and +1 in the area, +2 culture (doubles), units of people heal +5, Great Doctor points; '
          'needs pop 3 and a Splint Binder or Healer\'s Hut',
  pedia="Shanidar Cave opens high on Bradost Mountain in the Zagros, above the Great Zab river in Iraqi Kurdistan. In "
        "the 1950s Ralph Solecki and his teams dug down through its floor and found the remains of Neanderthal adults "
        "and infants. One of them, Shanidar 1, had lived with a crushed eye socket that left him partly or wholly "
        "blind on one side, a withered right arm, broken legs that made him limp, and bony growths in his ears that "
        "would have made him deaf. His bones had healed: he survived for years, which he could hardly have done "
        "unless others fed and protected him. Another man, Shanidar 4, lay in soil rich in flower pollen and became "
        "famous as the flower burial, although burrowing rodents may have brought the pollen. Excavations that began "
        "again in 2014 found more Neanderthals, among them a woman in her forties.",
  strategy="The oldest known proof of care for the injured: this city and its neighbours are healthier, wounded units "
           "recover quickly here, and it draws Great Doctors. It needs a Splint Binder or a Healer's Hut.",
  icon='A cave mouth under a great limestone overhang on a green mountainside, a small fire glowing inside. Limestone '
       'grey, green and firelight orange.',
  splash='The wide mouth of Shanidar Cave under its limestone overhang, high above a river valley in the Zagros '
         'mountains at dusk. Inside, by a fire, a Neanderthal family tends an older man with a withered arm and a '
         'scarred eye: one offers him food, another binds his leg, and sprigs of yellow and blue flowers lie near a '
         'sleeping place. Warm firelight against cool mountain blues and greys.')

# ============================================================ G07 Calendars and the reckoning of years
B(key='HZ_CALENDAR_PRIESTS_HOUSE', kind='REG', theme='G07', name="Calendar Priests' House", tech='TECH_PRIESTHOOD',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_STARGAZERS_HUT', 'BUILDING_OBSERVATORY']))],
  obsolete='TECH_ASTRONOMY',
  eff=[('CommerceChanges', commerce(-1, 2))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('RELIGION', 2)],
  summary='-1 gold, +2 research, education +3; needs a Stargazer\'s Hut',
  pedia="In the first cities the calendar belonged to the temples. The Babylonian year was counted in months of the "
        "Moon, each beginning when the new crescent was first seen low in the west at sunset, and twelve such months "
        "fall about eleven days short of the seasons; at first an extra month was added by decree whenever the year "
        "drifted too far. Scribes in Babylon kept nightly records of the sky, the Astronomical Diaries, whose "
        "surviving tablets run from 652 to 61 BC, and from about 499 BC the extra months followed a fixed rule, seven in "
        "every nineteen years. In Egypt the civil year had twelve months of thirty days and five added days, while the "
        "rising of the star Sirius at dawn heralded the Nile flood. Priests watched, counted and announced the "
        "festivals, the days of sowing and the days of tribute.",
  strategy="Keepers of the calendar add research and education at a small cost in gold. It needs a Stargazer's Hut, "
           "and the calendar wonders build on it.",
  icon='A clay tablet incised with rows of wedge-shaped signs under a thin crescent moon and one bright star. Clay '
       'brown, night blue and silver.',
  splash=None)

B(key='HZ_PARAPEGMA_STONE', kind='REG', theme='G07', name='Parapegma Stone', tech='TECH_CALENDAR', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  obsolete='TECH_PRINTING_PRESS',
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(0, 0, 1))],
  props=[], flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 food, +1 culture; obsolete with Printing Press',
  pedia="A parapegma was a public calendar for people who could not afford to be wrong about the seasons. In the Greek "
        "world it was cut in stone: a column of drilled holes, one for each day, with notes beside them of the stars "
        "that rose or set at dawn and the weather to expect, and a peg moved from hole to hole as the days passed. The "
        "best surviving examples are fragments from Miletus in Asia Minor, of the second century BC, found by German "
        "excavators early in the twentieth century and now in Berlin. An inscription from Miletus also records the "
        "summer solstice observed at Athens in 432 BC, when Meton began his cycle of nineteen years with seven extra "
        "months. Ptolemy later collected such star and weather lists in his book on the phases of the fixed stars.",
  strategy="A stone calendar in the market tells farmers when to sow: a little more food and culture. Printed almanacs "
           "make it obsolete.",
  icon='A grey stone slab with a column of drilled holes, a wooden peg in one of them and small star signs carved beside '
       'the holes. Marble grey, wood brown and gold stars.',
  splash=None)

B(key='HZ_CALENDAR_STAVE_CARVER', kind='REG', theme='G07', name='Calendar Stave Carver', tech='TECH_CROP_ROTATION',
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), gates=[],
  obsolete='TECH_COMPULSORY_EDUCATION',
  eff=[('YieldModifiers', yields(5)), ('CommerceChanges', commerce(0, 0, 1))],
  props=[], flav=[('GROWTH', 4), ('CULTURE', 1)],
  summary='+5 percent food, +1 culture; obsolete with Compulsory Education',
  pedia="In medieval Scandinavia the year could be carried in the hand. A runic calendar was a flat staff of wood, "
        "sometimes of bone or horn, cut with a row of runes for the days of the week through the whole year and a "
        "second row of nineteen signs, the Golden Numbers, that marked the new moons of each year of the Moon's "
        "nineteen-year cycle, so that one staff served for any year. Further marks and little pictures picked out the "
        "feast days and the turns of the farming year. The oldest known, from Nykoping in Sweden, is believed to date "
        "from the thirteenth century; the oldest Norwegian primstav, of 1457, carries pictures instead of runes. Most "
        "surviving staves were carved in the sixteenth and seventeenth centuries, and in the north they were still "
        "in use in the nineteenth.",
  strategy="Carved calendars in every farmhouse keep the farming year in step: this city grows food a little faster "
           "and gains some culture.",
  icon='A long flat wooden staff carved with a row of runes, notches and tiny pictures of a sun and a crescent moon. '
       'Pale wood and dark incised lines.',
  splash=None)

B(key='HZ_ALMANAC_OFFICE', kind='REG', theme='G07', name='Almanac Office', tech='TECH_PRINTING_PRESS',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_PAPER'), ('PrereqOrBuildings', blist(PRINTERS))],
  eff=[('CommerceChanges', commerce(3, 0, 1))],
  props=[('EDUCATION', 3)], flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+3 gold, +1 culture, education +3; needs Paper and a Printer\'s Workshop (or successors)',
  pedia="The almanac was the first printed book that almost everyone owned. Each year it set out the calendar with its "
        "feasts, the phases of the Moon, eclipses, tides and weather signs, advice on planting and on health, and "
        "usually an astrologer's predictions. Gutenberg's press at Mainz printed one in 1457. In England the trade was "
        "so profitable that in 1603 King James I granted the right to print almanacs to the Stationers' Company of "
        "London, whose members shared it as the English Stock; by the middle of the seventeenth century some 400,000 "
        "almanacs were sold every year, second only to the Bible. The monopoly lasted until the bookseller Thomas "
        "Carnan broke it in the courts in 1775. In Philadelphia Benjamin Franklin published Poor Richard's Almanack "
        "every year from 1732 to 1758.",
  strategy="The year's almanac sells everywhere: gold, a little culture and education. It needs paper and a printer's "
           "workshop.",
  icon='A small printed pamphlet open at a calendar page with a woodcut moon, sun and zodiac wheel. Paper cream, black '
       'ink and red rubrics.',
  splash=None)

B(key='HZ_CHANKILLO', kind='WW', theme='G07', name='Thirteen Towers of Chankillo', tech='TECH_CALENDAR',
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 4),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_CALENDAR_PRIESTS_HOUSE', 'BUILDING_HZ_PARAPEGMA_STONE',
                                      'BUILDING_STARGAZERS_HUT', 'BUILDING_OBSERVATORY']))],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(0, 1, 3))] + doubling(),
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 3)], flav=[('SCIENCE', 4), ('GROWTH', 3), ('CULTURE', 2)], nuke=True,
  summary='+2 food, +1 research, +3 culture (doubles), Great Scientist points; needs pop 4 and a Calendar Priests\' '
          'House, Parapegma Stone or Stargazer\'s Hut',
  pedia="On a low ridge in the coastal desert of the Casma valley in Peru stand thirteen stone towers, evenly spaced "
        "along about 300 metres, so that the ridge forms a toothed horizon with narrow gaps between them. They were "
        "built around 250 BC beside a fortified hilltop temple. Seen from a marked observation point, the Sun at the "
        "winter solstice rises behind the tower at one end; day by day over six months the sunrise moves along the "
        "row, gap by gap, until at the summer solstice it reaches the tower at the other end, and then it walks back. "
        "An observer could tell the date to within a day or two. Archaeologists recognised the ridge as a solar "
        "observatory in 2007, the oldest known in the Americas, and UNESCO listed the Chankillo Archaeoastronomical "
        "Complex as a World Heritage Site in 2021.",
  strategy="A horizon calendar for a whole valley: food, lasting culture and Great Scientists for this city. It needs a "
           "Calendar Priests' House, a Parapegma Stone or a Stargazer's Hut.",
  icon='Thirteen small square stone towers in a row along a desert ridge, a rising sun showing through one gap. Sand '
       'ochre, stone brown and gold.',
  splash='Dawn in the Peruvian coastal desert: a low ridge crowned by thirteen evenly spaced stone towers, the Sun\'s '
         'disc just breaking above the ridge between two of them. In the foreground an Andean astronomer in a woven '
         'tunic stands on a stone observation platform with his arm raised toward the gap, while farmers with digging '
         'sticks and baskets wait below. Ochre sand, pink sky and gold sunlight.')

B(key='HZ_RECKONING_OF_TIME', kind='WW', theme='G07', name='The Reckoning of Time', tech='TECH_THEOLOGY',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 2),
  gates=[('iPrereqPopulation', 5),
         ('PrereqOrBuildings', blist(['BUILDING_LIBRARY', 'BUILDING_SCHOOL_OF_SCRIBES', 'BUILDING_CHURCH_SCHOOL']))],
  eff=[('CommerceChanges', commerce(0, 4, 3))] + doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CALENDAR_PRIESTS_HOUSE', (0, 1)),
                                              ('BUILDING_HZ_CALENDAR_STAVE_CARVER', (0, 0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8)], flav=[('SCIENCE', 5), ('RELIGION', 2)], nuke=True,
  summary='+4 research, +3 culture (doubles), education +8, every Calendar Priests\' House +1 research and every Calendar '
          'Stave Carver +1 culture, Great Scientist points; needs pop 5 and a Library, School of Scribes or Church School',
  pedia="Bede, a monk of the twin monastery of Wearmouth and Jarrow in Northumbria, wrote his long book On the "
        "Reckoning of Time, De temporum ratione, in the 720s. Its subject was the computus, the reckoning of the date "
        "of Easter, which depends on both the Sun and the Moon, and Bede explained it so clearly that the book was "
        "copied and taught for centuries. Along the way he showed how to count on the fingers, described the calendars "
        "of other peoples, his own English among them, and set out the link between the Moon and the tides, which "
        "rise twice a day in step with it. The last part is a chronicle of the world. Bede counted years from the "
        "birth of Christ, as Dionysius Exiguus had done in his Easter tables of 525, and his books spread the Anno "
        "Domini count through the early Middle Ages.",
  strategy="The handbook of the medieval calendar brings research, lasting culture and Great Scientists, and every "
           "Calendar Priests' House and Calendar Stave Carver you own becomes more useful. It needs a library or a "
           "school.",
  icon='An open medieval manuscript with a circular Easter table of interlocking rings, a quill laid across it. Vellum '
       'cream with red and blue ink.',
  splash='A stone scriptorium at Jarrow in the eighth century: an elderly Northumbrian monk at a sloping desk writes on '
         'vellum by a narrow window, a large circular table of Easter dates painted on the page; young monks beside '
         'him count on their fingers, and through the window the grey tide runs up the estuary under a pale moon. Stone '
         'grey, vellum cream, deep red and blue.')

# ============================================================ G16 Instrument makers
B(key='HZ_GAMELAN_FORGE', kind='REG', theme='G16', name='Gamelan Forge', tech='TECH_SMITHING', adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_BRONZE_WARES'), ('PrereqOrBuildings', blist(FORGES))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)),
       ('ExtraFreeBonuses', free_bonus('BONUS_PERCUSSION_INSTRUMENTS'))],
  props=[], flav=[('CULTURE', 4), ('PRODUCTION', 1)],
  summary='+1 happiness, +2 culture, 1 free Percussion Instruments; needs Bronze Wares and a Forge (or successors)',
  pedia="The bronze gongs and keyed metallophones of a Javanese or Balinese gamelan are not cast but forged. The smith "
        "works an alloy of about ten parts copper to three of tin, a bronze so hard that it must be hammered while "
        "glowing hot, heated and beaten again and again until the instrument takes its shape and its voice. Forming a "
        "large hanging gong takes days, and only the most experienced smiths would make one, for the work was held to "
        "be spiritually dangerous. Ensembles of drums, flutes, bells and metallophones already appear on the reliefs "
        "of Borobudur in the eighth century, and the gamelan took its present form at the court of Majapahit. Courts "
        "gave their finest sets honorific names, and the old sacred sets Kanjeng Kyai Guntur Sari and Guntur Madu "
        "still sound at the Sekaten festival. UNESCO inscribed gamelan on its list of the intangible heritage of "
        "humanity in 2021.",
  strategy="Forged bronze for the orchestras of the courts: this city gains culture and happiness and a supply of "
           "percussion instruments. It needs bronze wares and a forge.",
  icon='A large round bronze gong with a raised central boss hanging in a carved red-and-gold wooden frame, a padded '
       'mallet beside it. Bronze gold, red and black.',
  splash=None)

B(key='HZ_ORGAN_BUILDERS_WORKSHOP', kind='REG', theme='G16', name="Organ Builder's Workshop", tech='TECH_ACOUSTICS',
  adv='ADVISOR_CULTURE', sizes=(2, 1, 1, 3), gates=[('PrereqBonuses', bonuses(['BONUS_TIN_INGOTS', 'BONUS_TIN_WARES']))],
  eff=[('CommerceChanges', commerce(1, 0, 2)), ('SpecialistCounts', specialists([('ENGINEER', 1)]))],
  props=[], flav=[('CULTURE', 3), ('PRODUCTION', 2)],
  summary='+1 gold, +2 culture, 1 Engineer slot; needs Tin Ingots or Tin Wares',
  pedia="An organ is a building inside a building: hundreds or thousands of pipes of tin, lead and wood, wind chests, "
        "bellows, and a mechanism that joins each key to its pipes. The first large one described in detail stood in "
        "Winchester in the tenth century, with 400 pipes; it took two players, and seventy men to blow it. The organ "
        "installed at Halberstadt in 1361 had twenty bellows worked by ten men and keys so broad they were struck with "
        "the fist, but it is the first known with the chromatic order of keys still used today. Organ building became "
        "one of the most demanding crafts of Europe, joining metal casting, joinery, acoustics and mechanics, and "
        "masters such as Arp Schnitger in northern Germany and Gottfried Silbermann in Saxony left instruments, built "
        "around 1700, that are still played.",
  strategy="Organ builders add culture, some gold and a place for an engineer to this city. They need tin.",
  icon='A row of tall silver organ pipes of graded heights rising from a carved wooden case, a small hammer and a tuning '
       'cone in front. Silver, dark oak and gold.',
  splash=None)

B(key='HZ_HARPSICHORD_WORKSHOP', kind='REG', theme='G16', name='Harpsichord Workshop', tech='TECH_FREE_ARTISTRY',
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_PRIME_TIMBER')],
  obsolete='TECH_ROMANTICISM',
  eff=[('CommerceChanges', commerce(2, 0, 3)), ('SpecialistCounts', specialists([('ARTIST', 1)]))],
  props=[], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+2 gold, +3 culture, 1 Artist slot; needs Prime Timber; obsolete with Romanticism',
  pedia="In a harpsichord each key lifts a jack with a small quill that plucks its string. For more than a century the "
        "most admired harpsichords and virginals came from one family workshop in Antwerp. Hans Ruckers, born in "
        "Mechelen, joined the city's Guild of Saint Luke, the guild of the painters, in 1579, and his sons Joannes and "
        "Andreas carried on his work well into the seventeenth century; around thirty-five instruments by Joannes "
        "alone survive. Their soundboards were painted with flowers and birds and their lids often with Latin "
        "mottoes. Ruckers instruments were so prized that in the eighteenth century Paris makers such as Pascal Taskin "
        "rebuilt and enlarged them for new music, a work called ravalement. In the end the harpsichord gave way to the "
        "piano, which could play both soft and loud.",
  strategy="Harpsichord makers add culture, gold and a place for an artist. They need fine timber, and the piano makes "
           "them obsolete.",
  icon='A wing-shaped harpsichord with its lid raised, the inside of the lid painted with flowers above a band with a '
       'motto. Black, gold and soft green.',
  splash=None)

B(key='HZ_PIANO_MANUFACTORY', kind='REG', theme='G16', name='Piano Manufactory', tech='TECH_ROMANTICISM',
  adv='ADVISOR_ECONOMY', sizes=(2, 1, 2, 2),
  gates=[('Bonus', 'BONUS_PRIME_TIMBER'), ('PrereqBonuses', bonuses(['BONUS_IRON_WARES', 'BONUS_STEEL_WARES']))],
  eff=[('CommerceChanges', commerce(3, 0, 2)), ('ExtraFreeBonuses', free_bonus('BONUS_STRING_INSTRUMENTS'))],
  props=[], flav=[('GOLD', 3), ('CULTURE', 3), ('PRODUCTION', 1)],
  summary='+3 gold, +2 culture, 1 free String Instruments; needs Prime Timber and Iron or Steel Wares',
  pedia="In the nineteenth century the piano became the instrument of the middle-class home, and making it became an "
        "industry. The London firm founded in 1728 by the Swiss harpsichord maker Burkat Shudi, and carried on by his "
        "son-in-law John Broadwood, a Scottish joiner, turned to pianos and grew into one of the largest makers in the "
        "world: in the 1850s it built about 2,500 instruments a year. In 1817 the firm sent Beethoven a six-octave "
        "piano, which he kept for the rest of his life. Piano making joined the cabinetmaker's craft to metalwork. As "
        "strings grew thicker and their tension higher, makers in London, Paris and New York braced their cases with "
        "iron and finally cast the whole frame in iron, which let the piano fill a concert hall. Factories in Germany, "
        "France, Britain and America competed for a mass market.",
  strategy="A piano in every parlour: this city earns gold and culture and supplies string instruments. It needs fine "
           "timber and iron or steel wares.",
  icon='An upright piano in polished dark wood with its keyboard lid open and gilt candle holders on its front. Rosewood '
       'brown, ivory and black keys, gold.',
  splash=None)

B(key='HZ_CREMONA_VIOLIN_MAKERS', kind='WW', theme='G16', name='Cremona Violin Makers', tech='TECH_HUMANISM',
  adv='ADVISOR_CULTURE', sizes=(1, 0, 1, 3),
  gates=[('iPrereqPopulation', 6),
         ('PrereqOrBuildings', blist(['BUILDING_STRING_INSTRUMENT_MAKER', 'BUILDING_MUSIC_FACTORY']))],
  eff=[('CommerceChanges', commerce(0, 0, 5))] + doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_STRING_INSTRUMENT_MAKER', (0, 0, 1))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('GOLD', 1)], nuke=True,
  summary='+5 culture (doubles), every String Instrument Maker +1 culture, Great Artist points; needs pop 6 and a '
          'String Instrument Maker',
  pedia="In the Lombard city of Cremona the violin took the form it still has. Andrea Amati, who died in 1577, is "
        "credited with designing the family of violin, viola and cello, and his surviving instruments include fourteen "
        "of a set of thirty-eight ordered for the French court of King Charles IX. His grandson Nicolo Amati taught a "
        "generation of makers, and in the town's workshops Andrea Guarneri, his grandson Giuseppe Guarneri del Gesu "
        "and Antonio Stradivari carried the craft to its height. Stradivari, who worked until his death in 1737, made "
        "some 1,100 instruments; about 650 survive, and those of his golden period from 1700 to 1725 are still the most "
        "prized violins in the world. In 2012 UNESCO recognised the traditional violin craftsmanship of Cremona as "
        "intangible heritage of humanity.",
  strategy="The violin's home town: lasting culture and Great Artists, and every String Instrument Maker you own earns "
           "more culture. It needs a String Instrument Maker.",
  icon='A violin seen from the front, its orange-brown varnish glowing, scroll and f-holes crisp, a bow laid diagonally '
       'across it. Amber, dark brown and gold.',
  splash='A Cremona workshop in the early eighteenth century: an old master luthier in a white apron holds a newly '
         'varnished violin up to the light of a tall window, while apprentices carve scrolls and bend ribs at benches '
         'hung with violin bodies drying in the sun; outside, the brick bell tower of Cremona cathedral rises over red '
         'roofs. Amber varnish, warm wood, terracotta and morning gold.')

B(key='HZ_CRISTOFORI_PIANOFORTE', kind='WW', theme='G16', name="Cristofori's Pianoforte", tech='TECH_SCIENTIFIC_METHOD',
  adv='ADVISOR_CULTURE', sizes=(1, 0, 1, 3),
  gates=[('iPrereqPopulation', 6),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_HARPSICHORD_WORKSHOP', 'BUILDING_HZ_PIANO_MANUFACTORY']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 4))] + doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_HARPSICHORD_WORKSHOP', (0, 0, 1)),
                                              ('BUILDING_HZ_PIANO_MANUFACTORY', (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 5), ('PRODUCTION', 2)], nuke=True,
  summary='+1 happiness, +4 culture (doubles), every Harpsichord Workshop +1 culture, every Piano Manufactory +2 gold, '
          'Great Engineer points; needs pop 6 and a Harpsichord Workshop',
  pedia="Bartolomeo Cristofori, born in Padua in 1655, was hired in 1688 by Prince Ferdinando de' Medici to care for "
        "the musical instruments of the court in Florence. An inventory of the Medici instruments made in 1700 records "
        "a new invention of his: a harpsichord that makes the soft and the loud, an arpicembalo che fa il piano e il "
        "forte. Instead of plucking the string, each key threw a small leather-tipped hammer at it; a jack let the "
        "hammer fly free over the last part of its travel, so that it struck and fell back at once, and a check caught "
        "it. For the first time a player could shade every note by touch. A description by Scipione Maffei, printed in "
        "Venice in 1711, carried the idea to other makers. Three of Cristofori's pianos survive, all from the 1720s, "
        "in New York, Rome and Leipzig.",
  strategy="The birth of the piano brings lasting culture, happiness and Great Engineers, and makes every Harpsichord "
           "Workshop and Piano Manufactory you own more rewarding. It needs a Harpsichord Workshop.",
  icon='An early pianoforte in a plain cypress case on a carved stand, one small hammer drawn large above its open '
       'keyboard. Pale wood, black and gold.',
  splash='A room of the Medici palace in Florence around 1700: the instrument maker Bartolomeo Cristofori, in a plain '
         'dark coat, lifts the lid of his new keyboard instrument to show its row of small hammers to a prince in lace '
         'and a powdered wig, while a court musician tries the keys and an old harpsichord stands behind them. '
         'Tapestries, gilt frames, warm candlelight and a terracotta floor.')

# ============================================================ G24 Anatomy and dissection
B(key='HZ_ANATOMY_THEATRE', kind='REG', theme='G24', name='Anatomy Theatre', tech='TECH_ANATOMY', adv='ADVISOR_SCIENCE',
  sizes=(2, 1, 1, 2), gates=[('PrereqInCityBuildings', blist(['BUILDING_ANATOMY_LAB']))],
  eff=[('CommerceChanges', commerce(0, 2, 2)), ('SpecialistCounts', specialists([('DOCTOR', 1)]))],
  props=[('EDUCATION', 4), ('TOURISM', 2)], flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+2 research, +2 culture, 1 Doctor slot, education +4, tourism +2; needs an Anatomy Lab',
  pedia="An anatomy theatre was built so that many people could watch one dissection. The first permanent one, "
        "opened at the University of Padua in January 1595 under the anatomist Girolamo Fabrici of Acquapendente, is a "
        "steep wooden funnel of railed galleries rising round a central table; a French visitor wrote in 1739 that up "
        "to five hundred students could attend a lesson. Leiden built its theatre in 1596, Bologna's carved wooden "
        "theatre dates from 1637, and Olaus Rudbeck set one under the cupola of the Gustavianum at Uppsala in 1663. "
        "Dissections were held in the cold of winter, when a body kept longest, and many cities admitted the paying "
        "public as well as students, so that the lesson in anatomy was also a spectacle, with skeletons and grave "
        "mottoes about death on show around the room.",
  strategy="Public dissections teach students and draw crowds: research, culture and a place for a doctor. It needs an "
           "Anatomy Lab.",
  icon='A steep oval wooden theatre of stacked railed galleries seen from above, a small table at the bottom under a '
       'white sheet. Dark wood brown and candle gold.',
  splash=None)

B(key='HZ_ANATOMICAL_WAX_WORKSHOP', kind='REG', theme='G24', name='Anatomical Wax Workshop', tech='TECH_ENLIGHTENMENT',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 3),
  gates=[('Bonus', 'BONUS_WAX'),
         ('PrereqOrBuildings', blist(['BUILDING_ANATOMY_LAB', 'BUILDING_HZ_ANATOMY_THEATRE', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 3, 1))],
  props=[('EDUCATION', 5), ('TOURISM', 3)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+3 research, +1 culture, education +5, tourism +3; needs Wax and an Anatomy Lab, Anatomy Theatre or University',
  pedia="Bodies decay; wax does not. In 1771 the naturalist Felice Fontana persuaded Grand Duke Leopold of Tuscany to "
        "pay for a workshop in Florence that would copy dissections in coloured wax, so that anatomy could be taught "
        "without a body on the table. It belonged to the new museum of natural history later called La Specola. Its "
        "chief modeller from 1782, Clemente Susini, made or oversaw more than two thousand models: muscles, nerves and "
        "organs, and whole reclining figures that could be taken apart layer by layer. When the Emperor Joseph II saw "
        "them in 1780 he ordered a set for Vienna. Between 1781 and 1786 about a thousand pieces were made and carried "
        "over the mountains by mules to the new academy for military surgeons, the Josephinum, which still keeps 1,192 "
        "of them.",
  strategy="Wax bodies that never decay teach anatomy and draw visitors: research, education and tourism. It needs wax "
           "and an Anatomy Lab, an Anatomy Theatre or a University.",
  icon='A delicate wax model of a human heart and lungs in natural colours under a glass dome on a carved wooden base. '
       'Pink, deep red, ivory and glass blue.',
  splash=None)

B(key='HZ_DISSECTING_ROOM', kind='REG', theme='G24', name='Dissecting Room', tech='TECH_MEDICINE', adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4)), ('SpecialistCounts', specialists([('DOCTOR', 1)]))],
  props=[('EDUCATION', 5), ('CRIME', -5)], flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+4 research, 1 Doctor slot, education +5, crime -5; needs a Hospital or a University',
  pedia="Every surgeon must first learn the body, and in the early nineteenth century the anatomy schools of Britain "
        "could not lawfully get enough bodies. Since the Murder Act of 1752 only the corpses of executed murderers "
        "could be dissected, so the schools bought from body snatchers, the resurrection men who robbed fresh graves. "
        "In 1828 the murders committed in Edinburgh by William Burke and William Hare, who sold their victims to an "
        "anatomist, shocked the country, and the Anatomy Act of 1832 answered them: licensed teachers of anatomy could "
        "receive unclaimed bodies from hospitals, workhouses and prisons, and inspectors of anatomy recorded every "
        "one. The trade of the resurrection men came to an end. The dissecting room of the medical school, with its "
        "tables, skylights and strict register, became a regular part of a doctor's training.",
  strategy="A lawful supply of bodies for teaching: research and a place for a doctor, and the end of grave robbing "
           "lowers crime. It needs a Hospital or a University.",
  icon='A plain wooden dissecting table under a tall skylight, surgical instruments laid out on a white cloth beside it. '
       'Grey, white and steel.',
  splash=None)

B(key='HZ_VESALIUS_FABRICA', kind='WW', theme='G24', name="Vesalius' Fabrica", tech='TECH_PRINTING_PRESS',
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 3),
  gates=[('iPrereqPopulation', 6),
         ('PrereqOrBuildings', blist(['BUILDING_ANATOMY_LAB', 'BUILDING_HZ_ANATOMY_THEATRE']))],
  eff=[('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_ANATOMY_LAB', (0, 2))]))],
  gp=('UNIT_DOCTOR', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('GROWTH', 1)], nuke=True,
  summary='+10 percent research, every Anatomy Lab +2 research, education +10, Great Doctor points; needs pop 6 and an '
          'Anatomy Lab or Anatomy Theatre',
  pedia="In June 1543 the printer Johannes Oporinus of Basel published De humani corporis fabrica, On the Fabric of the "
        "Human Body, in seven books, by Andreas Vesalius, a professor of anatomy at Padua who was 28 years old. For "
        "more than a thousand years anatomy had been taught from Galen, who had dissected apes and other animals. "
        "Vesalius dissected human bodies with his own hands, and his book corrected some three hundred of Galen's "
        "errors. Its more than 250 woodcuts, now thought to come from the studio of Titian, show flayed figures "
        "standing in the hills of the Veneto, cut so finely that they set a new standard for scientific pictures. "
        "Vesalius sent the printer careful instructions, and Oporinus printed his letter in the book. More than 700 "
        "copies of the editions of 1543 and 1555 survive.",
  strategy="The founding book of modern anatomy raises research in this city, draws Great Doctors and makes every "
           "Anatomy Lab you own more productive. It needs an Anatomy Lab or an Anatomy Theatre.",
  icon='An open folio with a woodcut of a flayed standing figure in a landscape, a scalpel laid across the page. Paper '
       'cream, black ink and a red ribbon.',
  splash='The printing house of Johannes Oporinus in Basel in 1543: pressmen pull fresh sheets of the great anatomy '
         'book from a wooden press, and a large woodcut of a standing muscle man in a hilly landscape dries on a line; '
         'the young Vesalius in a dark academic gown checks a proof against a skeleton hanging by the window. Ink '
         'black, paper cream, warm oak and grey Rhine light.')

# ============================================================ G25 Apprentices and mechanics' institutes
B(key='HZ_AKHI_LODGE', kind='REG', theme='G25', name='Akhi Lodge', tech='TECH_GUILDS', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  obsolete='TECH_INDUSTRIAL_LIFESTYLE',
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('EDUCATION', 3)], flav=[('PRODUCTION', 3), ('CULTURE', 1), ('GROWTH', 1)],
  summary='+1 happiness, +1 production, +1 culture, education +3; obsolete with Industrial Lifestyle',
  pedia="In the towns of Anatolia in the thirteenth and fourteenth centuries the young craftsmen of a trade bound "
        "themselves into brotherhoods, the akhis, under the ideals of futuwwa, the code of generosity, courage and "
        "loyalty. Each brotherhood chose a leader, the akhi, who kept a lodge where the members brought their day's "
        "earnings in the evening, ate together and gave shelter to travellers. The Moroccan traveller Ibn Battuta, "
        "crossing Anatolia in the 1330s, stayed in their lodges from town to town and could not praise their "
        "hospitality enough: he had seen nobody so eager to welcome strangers. The brotherhoods trained the young men "
        "of their crafts and held them to rules of work and conduct, and they honoured Ahi Evran, a tanner who died "
        "at Kirsehir in 1261, as their patron. Under the Ottomans they were gradually reorganised into the craft "
        "guilds of the empire.",
  strategy="A brotherhood of young craftsmen gives this city hospitality, skill and order: happiness, production, "
           "culture and education.",
  icon='A low domed stone lodge with an open door and a lamp glowing inside, a leather apron and a round loaf before it. '
       'Sandstone, warm amber and leather brown.',
  splash=None)

B(key='HZ_MASTERPIECE_HALL', kind='REG', theme='G25', name='Masterpiece Hall', tech='TECH_CHARTERS', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_AKHI_LODGE', 'BUILDING_GUILD_HALL', 'BUILDING_APPRENTICE_WORKSHOP']))],
  obsolete='TECH_ASSEMBLY_LINE',
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('EDUCATION', 2)], flav=[('PRODUCTION', 4), ('CULTURE', 2)],
  summary='+5 percent production, +2 culture, education +2; needs an Akhi Lodge, Guild Hall or Apprentice Workshop; '
          'obsolete with Assembly Line',
  pedia="Before a journeyman could open his own workshop, take apprentices and sell under his own name, many guilds made "
        "him prove his skill with a masterpiece, a piece of work judged by the masters of the trade. The demands were "
        "exact. Between 1531 and 1572 a goldsmith who wished to become a master in Nuremberg had to make a columbine "
        "cup, a die for a steel seal and a gold ring set with stones. The guild rules of Aberdeen of 1579 already speak "
        "of the masterstik, and in seventeenth-century London the Goldsmiths' Company had candidates make their "
        "masterpiece under supervision in its own hall; the Company still asks for one today. The test kept up the "
        "quality of a town's goods and its good name, but it could be long and costly, and a guild could also use it "
        "to keep newcomers out.",
  strategy="Masters judged by masters keep the town's crafts honest: more production and some culture. It needs an Akhi "
           "Lodge, a Guild Hall or an Apprentice Workshop.",
  icon='An ornate gilded cup shaped like a columbine flower standing on a red velvet cushion, a master\'s seal beside it. '
       'Gold, deep red and black.',
  splash=None)

B(key='HZ_JOURNEYMENS_HOSTEL', kind='REG', theme='G25', name="Journeymen's Hostel", tech='TECH_RENAISSANCE_LIFESTYLE',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_MASTERPIECE_HALL', 'BUILDING_HZ_AKHI_LODGE', 'BUILDING_GUILD_HALL']))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 2))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  summary='+1 production, +2 research, education +3; needs a Masterpiece Hall, Akhi Lodge or Guild Hall',
  pedia="Having finished his apprenticeship, a young craftsman in Germany or France was expected to travel before he "
        "could settle as a master. The German journeyman on the road is still bound by old rules: at least three years "
        "and a day away, never coming within fifty kilometres of his home town, unmarried and free of debt, in the "
        "black corduroy and broad hat of his trade, and returning with no more money than he set out with. The French "
        "compagnons make their Tour de France, changing town every six months to a year. On the road they stayed in "
        "houses of their own, the German Herberge or the French cayenne kept by the mother of the compagnons, where "
        "they found shelter and news of work. They carried the methods of one town to the next, and a good master "
        "valued what a stranger brought.",
  strategy="Travelling journeymen bring the skills of other towns: research, a little production and education. It "
           "needs a Masterpiece Hall, an Akhi Lodge or a Guild Hall.",
  icon='A wanderer\'s bundle tied to a twisted walking staff with a broad black hat resting on it, before the arched door '
       'of an inn with a hanging guild sign. Black, timber brown and brass.',
  splash=None)

B(key='HZ_MECHANICS_INSTITUTE', kind='REG', theme='G25', name="Mechanics' Institute", tech='TECH_STEAM_POWER',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 3, 1)), ('SpecialistCounts', specialists([('ENGINEER', 1)]))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 4), ('PRODUCTION', 2)],
  summary='+3 research, +1 culture, 1 Engineer slot, education +8; needs a Library',
  pedia="The machines of the industrial revolution needed workers who understood them, and working men in the new "
        "towns wanted the science their employers had. On 16 October 1821 the Edinburgh School of Arts was founded, "
        "the first mechanics' institute, with evening lectures for artisans; its first lecture was on chemistry, and "
        "within a month 452 men had subscribed. Glasgow and London followed in 1823, the London institute led by the "
        "physician George Birkbeck, whose name its successor, Birkbeck College, still bears. By 1850 there were more "
        "than seven hundred in England, and they spread overseas: the first in Australia opened in Hobart in 1827. "
        "Most had a lending library, a lecture hall and classes, paid for by members' subscriptions and by local "
        "industrialists who wanted skilled hands.",
  strategy="Evening classes and a library for working people: research, education and a place for an engineer. It "
           "needs a Library.",
  icon='A classical stone doorway with a blank lintel and a gear wheel in its pediment, an oil lamp and a stack of books '
       'on the step. Sandstone, lamp yellow and iron grey.',
  splash=None)

B(key='HZ_TRADE_SCHOOL', kind='REG', theme='G25', name='Trade School', tech='TECH_MACHINE_TOOLS', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldModifiers', yields(0, 5))],
  props=[('EDUCATION', 6), ('CRIME', -3)], flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  summary='+5 percent production, education +6, crime -3',
  pedia="As factories replaced workshops, fewer young people could learn a trade through a long apprenticeship, and "
        "schools began to teach the trades directly. In 1881 Richard Tylden Auchmuty, a New York architect, founded the "
        "New York Trade School to teach young men plumbing and other building trades in short, practical courses. The "
        "financier John Pierpont Morgan later gave it an endowment, and the state chartered it as a technical school. "
        "Schools of crafts and trades opened across Europe and America, with workshops beside the classrooms where "
        "pupils worked metal, wood and, soon, electrical wiring under instructors from industry. The New York school "
        "was renamed the Voorhees Technical Institute in 1961 and merged in 1971 into the college that is today the "
        "New York City College of Technology.",
  strategy="Practical schooling for the trades: more production and education in this city, and fewer idle youths on "
           "the streets.",
  icon='A school workbench with a vice, a coil of copper pipe and a T-square, a slate board behind it with a pipe '
       'drawing. Brick red, copper and slate grey.',
  splash=None)

B(key='HZ_ARTS_ET_METIERS', kind='WW', theme='G25', name='Conservatoire des Arts et Metiers', tech='TECH_REPLACEABLE_PARTS',
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 5, 3))] + doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_MECHANICS_INSTITUTE', (0, 2)),
                                              ('BUILDING_HZ_TRADE_SCHOOL', (1, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 10), ('TOURISM', 5)], flav=[('SCIENCE', 5), ('PRODUCTION', 3)],
  nuke=True,
  summary='+5 research, +3 culture (doubles), every Mechanics\' Institute +2 research and every Trade School +1 gold +1 '
          'research, education +10, Great Engineer points; needs pop 8 and a University',
  pedia="On 10 October 1794, in the middle of the French Revolution, the Abbe Henri Gregoire persuaded the National "
        "Convention to found a conservatory of arts and trades: a depository of machines, models, tools, drawings, "
        "descriptions and books in all the useful arts, where craftsmen could see how things were made and how they "
        "might be improved. Its collections were set up in the empty medieval priory of Saint-Martin-des-Champs in "
        "Paris, which opened to visitors in 1802. On 25 November 1819 it began to teach as well: three new chairs, of "
        "applied mechanics, applied chemistry and industrial economics, gave public lectures to working people, the "
        "last of them held by the economist Jean-Baptiste Say. It is still a school for adults who study while they "
        "work, and its museum shows Foucault's pendulum swinging under the old church vault.",
  strategy="A museum and school of all the useful arts: research, lasting culture and Great Engineers, and every "
           "Mechanics' Institute and Trade School you own teaches more. It needs a University.",
  icon='A Gothic church nave with an early steam carriage in front and a great pendulum bob hanging on a long wire. Stone '
       'grey, brass and deep blue.',
  splash='Inside the former priory church of Saint-Martin-des-Champs in Paris around 1850: under the Gothic vault stand '
         'early machines, a steam carriage, looms and model bridges, while a lecturer at a podium explains a working '
         'model to a crowd of workers in blue smocks and craftsmen in caps; a long pendulum swings in the nave. Stone '
         'grey, brass, smock blue and warm gaslight.')

# ============================================================ G47 Unions and cooperatives (buildings)
B(key='HZ_COOPERATIVE_STORE', kind='REG', theme='G47', name='Cooperative Store', tech='TECH_LABOR_UNIONS',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MARKETS))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2))],
  props=[('CRIME', -3)], flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+1 happiness, +2 gold, crime -3; needs a Trading Post (or successors)',
  pedia="A consumer cooperative is a shop owned by its customers. After the Rochdale Pioneers showed in 1844 how to run "
        "one, the idea spread through the industrial towns of Britain and then of Europe: members bought a share, "
        "elected their committee on the rule of one member, one vote, and received the surplus back as a dividend in "
        "proportion to what they had bought. Prices were the ordinary ones, but the goods were sold for cash, honestly "
        "weighed and unadulterated, at a time when flour was often cut with chalk and short weight was common. The "
        "dividend, left to accumulate in the society, became many a working family's savings. Local stores joined in "
        "wholesale societies with their own factories, farms, ships and banks, and many put part of their surplus into "
        "reading rooms and classes for their members.",
  strategy="A shop owned by its customers returns its profit to them: gold and happiness, and a little less crime. It "
           "needs a trading post or a later market.",
  icon='A modest shop front with a striped awning, sacks of flour and a weighing scale in the window and a beehive '
       'emblem over the door. Brick red, cream and green.',
  splash=None)

B(key='HZ_COOPERATIVE_DAIRY', kind='REG', theme='G47', name='Cooperative Dairy', tech='TECH_AGRICULTURAL_ENGINEERING',
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_COW', 'BONUS_MILK']))],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+2 food, +1 gold; needs Cow or Milk',
  pedia="On 10 June 1882 the farmers of Hjedding, near Olgod in West Jutland, founded the first cooperative dairy of "
        "Denmark. The mechanical cream separator, invented a few years before, made a large central dairy far better "
        "than butter churned on each farm, but no smallholder could build one alone. So they built it together: each "
        "farmer delivered his milk, the dairy made the butter with a steam-driven separator and churn, and the returns "
        "were shared by the milk each had supplied, with one vote for every member however many cows he kept. The "
        "idea ran through the Danish countryside, and within a decade there were hundreds of cooperative dairies, "
        "followed by cooperative slaughterhouses, whose butter and bacon won the British market. The Hjedding dairy "
        "moved to Olgod in 1905, and its first building became a museum in 1948.",
  strategy="Farmers who pool their milk get more from it: food and gold for this city. It needs cows or milk.",
  icon='A small white dairy with a tall brick chimney, milk churns lined up on a cart at its door. White, red roof tiles '
       'and steel.',
  splash=None)

B(key='HZ_UNION_HIRING_HALL', kind='REG', theme='G47', name='Union Hiring Hall', tech='TECH_INDUSTRIALISM',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[('bWater', 1), ('PrereqOrBuildings', blist(PORTS))],
  eff=[('iHappiness', 1), ('iTradeRouteModifier', 5)],
  props=[('CRIME', -10)], flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+1 happiness, +5 percent trade route yield, crime -10; coastal, needs a Harbor (or successors)',
  pedia="For generations dock work was handed out at the shape-up: each morning the men gathered at the pier gates and "
        "a foreman picked the day's gangs, favouring his friends and those who paid him back. In 1934 the longshoremen "
        "of the Pacific coast of the United States struck for eighty-three days to end it, and the strike grew into a "
        "general strike in San Francisco. The federal arbitration board that settled it gave them hiring halls: each "
        "port had one hall, and the dispatchers who sent the gangs to the ships had to be union members, chosen by the "
        "men in yearly elections. Work was handed out by rotation and shared fairly, and the kickbacks of the "
        "shape-up ended. The hiring hall became the centre of waterfront life, and the union defended it in every "
        "later dispute.",
  strategy="Fair turns at the dock end bribes and quarrels: much less crime, more happiness and better trade in this "
           "port. It needs a coast and a harbor or a later port.",
  icon='A large blackboard listing gang numbers under a round clock in a plain hall, a longshoreman\'s cargo hook and cap '
       'hanging below it. Blackboard green, chalk white and denim blue.',
  splash=None)

B(key='HZ_FAIR_TRADE_COOPERATIVE', kind='REG', theme='G47', name='Fair Trade Cooperative', tech='TECH_GLOBALIZATION',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_COFFEE', 'BONUS_COCOA', 'BONUS_TEA', 'BONUS_SUGAR', 'BONUS_BANANA']))],
  eff=[('iHappiness', 1), ('iTradeRouteModifier', 10), ('CommerceChanges', commerce(3))],
  props=[], flav=[('GOLD', 4), ('GROWTH', 1)],
  summary='+1 happiness, +10 percent trade route yield, +3 gold; needs Coffee, Cocoa, Tea, Sugar or Banana',
  pedia="Small growers of coffee, cocoa and tea often had to sell to whoever came up the road, at whatever price the "
        "world market had fallen to. In the isthmus of Tehuantepec in Oaxaca, Mexico, indigenous coffee farmers formed "
        "a cooperative union, UCIRI, in the early 1980s, to process and sell their beans themselves. With a Dutch "
        "development agency they devised a label: coffee bought directly from such cooperatives, at a guaranteed "
        "minimum price and with a premium for village projects, could carry a seal that shoppers would recognise. The "
        "first such label, named Max Havelaar after a Dutch novel about colonial exploitation, went on sale in the "
        "Netherlands on 15 November 1988 with UCIRI's coffee. Labels for bananas, cocoa, tea, sugar and many other "
        "goods followed in country after country.",
  strategy="Growers who sell together at a fair price: this city's trade routes earn more, with gold and happiness. It "
           "needs coffee, cocoa, tea, sugar or bananas.",
  icon='A burlap coffee sack with a few red coffee cherries spilling out and two clasped hands stamped on it. Burlap '
       'tan, cherry red and leaf green.',
  splash=None)

B(key='HZ_PLATFORM_COOPERATIVE', kind='REG', theme='G47', name='Platform Cooperative', tech='TECH_ONLINE_COMMUNITY',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(6))],
  props=[], flav=[('GOLD', 4), ('GROWTH', 1)],
  summary='+1 happiness, +6 gold; needs power',
  pedia="When the internet made it possible to hire drivers, cleaners, photographers and rooms through an app, the "
        "owners of the app took a share of every job. From 2014 writers and organisers began to argue for platform "
        "cooperatives: online marketplaces owned and governed by the people who work through them or use them, on the "
        "old cooperative rule of one member, one vote. A conference at The New School in New York in November 2015 "
        "gave the movement its name and its network, and in the same year the city council of Barcelona began a "
        "programme to support such cooperatives. Since then worker-owned apps for taxi drivers and delivery riders, "
        "cooperatives of stock photographers, home cleaners and musicians, and cooperatively owned booking sites have "
        "appeared in many countries, most of them small beside their commercial rivals.",
  strategy="An online marketplace owned by the people who work on it: gold and happiness for this city. It needs power.",
  icon='A smartphone whose screen shows a ring of linked figures around a small house, a cooperative circle emblem. '
       'Blue, white and green.',
  splash=None)

B(key='HZ_ROCHDALE_PIONEERS', kind='WW', theme='G47', name='Rochdale Pioneers', tech='TECH_LABOR_UNIONS',
  adv='ADVISOR_ECONOMY', sizes=(1, 0, 1, 1),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COOPERATIVE_STORE']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(4, 0, 3))] + doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_COOPERATIVE_STORE', (2,)),
                                              ('BUILDING_HZ_COOPERATIVE_DAIRY', (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 4)], flav=[('GOLD', 5), ('GROWTH', 2), ('CULTURE', 1)], nuke=True,
  summary='+2 happiness, +4 gold, +3 culture (doubles), every Cooperative Store +2 gold and every Cooperative Dairy +1 '
          'gold, Great Merchant points; needs pop 8 and a Cooperative Store',
  pedia="In 1844 twenty-eight working men of Rochdale in Lancashire, most of them weavers, formed the Rochdale Society "
        "of Equitable Pioneers, registered on 24 October. With the little capital they had saved, on 21 December they "
        "opened a shop on the ground floor of an old warehouse at 31 Toad Lane, selling butter, sugar, flour and "
        "oatmeal. Cooperative shops had been tried before, and many had failed, but the Pioneers ran theirs on rules "
        "that became famous as the Rochdale Principles: open membership, democratic control with one member, one vote, "
        "a dividend on purchases, limited interest on capital, trading for cash, political and religious neutrality, "
        "and money set aside for education. The society prospered, and its principles, adopted by the International "
        "Co-operative Alliance in 1937, still guide cooperatives around the world. The Toad Lane shop is now a museum.",
  strategy="The pioneers of cooperation: happiness, lasting culture and Great Merchants here, and every Cooperative "
           "Store and Cooperative Dairy you own earns more gold. It needs a Cooperative Store.",
  icon='A small Victorian shop front in dark brick with a blank hand-painted sign board, sacks and a candle box in the '
       'window. Brick brown, cream and lamp gold.',
  splash='Toad Lane, Rochdale, on a cold December evening in 1844: a modest shop in a brick warehouse lit by candles, '
         'its shutters just opened, while a handful of weavers in caps and shawls stand proudly behind a counter with '
         'sacks of flour and oatmeal, a small tub of butter and a sugar loaf; neighbours peer in from the wet cobbled '
         'street. Brick brown, candle gold and slate grey.')

B(key='HZ_MAISON_DU_PEUPLE', kind='WW', theme='G47', name='Maison du Peuple', tech='TECH_CIVIL_ENGINEERING',
  adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 10),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_COOPERATIVE_STORE', 'BUILDING_LABOR_UNION']))],
  eff=[('iHappiness', 2), ('iAreaHappiness', 1), ('CommerceChanges', commerce(0, 0, 5))] + doubling(),
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 5), ('GROWTH', 2)], nuke=True,
  summary='+2 happiness here and +1 in the area, +5 culture (doubles), Great Statesman points; needs pop 10 and a '
          'Cooperative Store or the Labor Union',
  pedia="The Belgian Workers' Party, founded in 1885, grew up together with the cooperatives of Brussels, and in 1896 it "
        "asked the architect Victor Horta to build a house of the people. Opened on 2 April 1899, the Maison du Peuple "
        "curved around a small square behind a front of white cast iron, glass and brick that showed its structure "
        "openly, the boldest of Horta's Art Nouveau works. The ground floor held shops and a cafe, the floors above the "
        "party's offices, meeting rooms and a library, and the top a great hall for more than two thousand people "
        "under exposed iron girders, where meetings, lectures and concerts were held. The building was pulled down in "
        "1965, despite an international protest signed by more than seven hundred architects, and pieces of its "
        "ironwork were scattered.",
  strategy="A palace of the workers' movement: lasting culture, happiness for the city and the land around it, and "
           "Great Statesmen. It needs a Cooperative Store or the Labor Union.",
  icon='A curved Art Nouveau front of slender white iron columns and large glass panes, a red banner along the roofline. '
       'White, glass blue and red.',
  splash='Brussels around 1900: the curving white iron-and-glass front of the Maison du Peuple glows in the evening, its '
         'great top-floor hall lit for a meeting; workers, women in shawls and children stream in past the ground-floor '
         'shop and cafe, and red banners hang from the iron balconies. White iron, glass reflecting a violet sky, brick '
         'red and banner red.')

# ============================================================ G60 Startups and venture capital
B(key='HZ_VENTURE_CAPITAL_FIRM', kind='REG', theme='G60', name='Venture Capital Firm', tech='TECH_APPLIED_ECONOMICS',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2), gates=[('PrereqInCityBuildings', blist(['BUILDING_BANK']))],
  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(2, 2)),
       ('SpecialistCounts', specialists([('MERCHANT', 1)]))],
  props=[], flav=[('GOLD', 4), ('SCIENCE', 3)],
  summary='+3 gold, +2 percent gold, +2 percent research, 1 Merchant slot; needs a Bank',
  pedia="Banks lend against security, and a new company with an idea and no profits has none. In 1946 in Boston, "
        "Georges Doriot, a professor at the Harvard Business School, founded the American Research and Development "
        "Corporation with Ralph Flanders and Karl Compton, the president of MIT: the first true venture capital firm, "
        "set up to buy stakes in young companies built by scientists and engineers. Its greatest bet came in 1957, "
        "when it paid 70,000 dollars for 70 percent of the Digital Equipment Corporation, started by two engineers in "
        "an old woollen mill. By 1971 that stake was worth 355 million dollars. Venture firms pool money from wealthy "
        "investors and funds, expect most of their companies to fail, and hope that a few will grow enormous; from the "
        "1970s they financed much of the computer industry.",
  strategy="Patient money for risky ideas raises this city's gold and research and adds a place for a merchant. It "
           "needs a Bank.",
  icon='An open leather briefcase with a green seedling sprouting from a heap of gold coins inside it. Brown leather, '
       'gold and green.',
  splash=None)

B(key='HZ_STARTUP_INCUBATOR', kind='REG', theme='G60', name='Startup Incubator', tech='TECH_MANUFACTURING',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2)),
       ('SpecialistCounts', specialists([('ENGINEER', 1), ('MERCHANT', 1)]))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 3)],
  summary='+3 production, +2 gold, 1 Engineer and 1 Merchant slot; needs a Factory',
  pedia="When the farm-machinery maker Massey-Harris closed its works at Batavia in western New York in the late 1950s, "
        "it left a huge empty factory and a town with nearly one worker in five out of a job. Joseph Mancuso, put in "
        "charge of filling the building, did not look for one big tenant. From 1959 he let small parts of it to many "
        "small firms on short leases, with shared office machines, secretaries and business advice, so that a new "
        "company did not have to pay for everything at once. One early tenant hatched chickens, and Mancuso liked to "
        "say that while they incubated chickens he incubated businesses. His Batavia Industrial Center is counted as "
        "the first business incubator; thousands now work the same way, many of them beside universities.",
  strategy="Cheap space and shared services let new firms grow: production, gold and places for an engineer and a "
           "merchant. It needs a Factory.",
  icon='An old brick factory hall divided into small lit workshops, a cracked eggshell with a green sprout in front. '
       'Brick red, warm light and green.',
  splash=None)

B(key='HZ_GARAGE_WORKSHOP', kind='REG', theme='G60', name='Garage Workshop', tech='TECH_PERSONAL_COMPUTERS',
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(3, 5)), ('SpecialistCounts', specialists([('ENGINEER', 1)]))],
  props=[], flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+3 gold, +5 research, 1 Engineer slot; needs Computers',
  pedia="In 1938 the young engineer David Packard and his wife Lucile rented a flat at 367 Addison Avenue in Palo Alto, "
        "California, and his friend Bill Hewlett slept in the shed. In the one-car garage behind the house the two men "
        "built their first product, an audio oscillator, and in 1939 they formed their partnership, settling the order "
        "of their names with the toss of a coin. Walt Disney's studio bought eight of the oscillators to test the "
        "sound systems for the film Fantasia. In 1987 California made the garage a historical landmark as the "
        "birthplace of Silicon Valley. The story was repeated in the 1970s, when the first personal computers were "
        "put together in garages and spare bedrooms: a bench, a soldering iron, a few friends and no money is how "
        "many firms of the electronic age began.",
  strategy="A bench, a soldering iron and an idea: research, gold and a place for an engineer. It needs computers.",
  icon='An open wooden garage door with a workbench inside, a small oscilloscope glowing green and a soldering iron on '
       'the bench. Wood brown, green glow and grey.',
  splash=None)

B(key='HZ_COWORKING_SPACE', kind='REG', theme='G60', name='Coworking Space', tech='TECH_CLOUD_COMPUTING',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(5, 3, 2))],
  props=[], flav=[('GOLD', 3), ('SCIENCE', 2), ('CULTURE', 1)],
  summary='+5 gold, +3 research, +2 culture; needs power',
  pedia="Laptops, wireless networks and software kept on distant servers meant that much office work could be done "
        "anywhere, but working alone at home was lonely and a rented office too dear for a freelancer or a company of "
        "two. In the 1990s European hackerspaces had already shown programmers sharing a room, tools and know-how. In "
        "2005 a programmer in San Francisco opened what is usually counted as the first coworking space: desks rented "
        "in a shared room, with a kitchen, a meeting table and other people to talk to. The idea spread fast. Studies "
        "found the number of coworking spaces and desks roughly doubling every year from 2006 to 2015, and by 2017 "
        "there were thousands in the United States and as many in Asia. Many new companies took their first desks in "
        "one.",
  strategy="Shared desks for freelancers and small firms add gold, research and culture. It needs power.",
  icon='A long shared table with several open laptops and coffee cups under hanging lamps, a whiteboard behind. Warm '
       'wood, white and orange.',
  splash=None)

B(key='HZ_CROWDFUNDING_PLATFORM', kind='REG', theme='G60', name='Crowdfunding Platform', tech='TECH_DIRECT_MERCHANDISING',
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(4, 0, 6))],
  props=[], flav=[('CULTURE', 3), ('GOLD', 3)],
  summary='+4 gold, +6 culture; needs power',
  pedia="Asking many people for small sums is old. In 1885 Joseph Pulitzer's newspaper The World raised more than "
        "100,000 dollars from over 160,000 givers, some of whom gave fifteen cents, to build the pedestal of the Statue "
        "of Liberty, and printed the names of the donors. The internet made it cheap and fast. In 1997 fans of the "
        "British band Marillion raised 60,000 dollars online to pay for a North American tour, and from the early "
        "2000s websites let artists, inventors and causes post a project, set a target and collect pledges, often in "
        "return for a copy of the finished work. Crowdfunding sites raised 89 million dollars in 2010 and 2.66 billion "
        "in 2012, and by 2015 more than 34 billion a year worldwide, as loans and shares as well as gifts.",
  strategy="Many small gifts fund artists and inventors: culture and gold for this city. It needs power.",
  icon='A stream of small gold coins rising from a crowd of tiny figures into a glowing lightbulb. Gold, white and '
       'violet.',
  splash=None)

B(key='HZ_HALLE_FREYSSINET', kind='WW', theme='G60', name='Halle Freyssinet', tech='TECH_VIRTUAL_SOCIETY',
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 1),
  gates=[('iPrereqPopulation', 12),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_STARTUP_INCUBATOR', 'BUILDING_HZ_COWORKING_SPACE']))],
  eff=[('CommerceModifiers', commerce(10, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_STARTUP_INCUBATOR', (3,)),
                                              ('BUILDING_HZ_COWORKING_SPACE', (0, 2))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 5), ('SCIENCE', 4)], nuke=True,
  summary='+10 percent gold and research, every Startup Incubator +3 gold and every Coworking Space +2 research, Great '
          'Merchant points; needs pop 12 and a Startup Incubator or Coworking Space',
  pedia="Between 1927 and 1929 the engineer Eugene Freyssinet, a pioneer of reinforced and prestressed concrete, built "
        "a long freight hall for the railway beside the Gare d'Austerlitz in Paris, its roof a row of thin concrete "
        "vaults lit by long skylights. Trains unloaded goods there for most of the century. When the freight trade "
        "left, the hall was protected as a historic monument and rebuilt inside, and in June 2017 it opened as "
        "Station F, the largest campus for new companies in the world: some 34,000 square metres with room for up to "
        "a thousand young firms and three thousand desks, with investors, workshops, public offices and a restaurant "
        "under the same vaults. It was meant to make Paris a capital of new enterprise, and companies from dozens of "
        "countries took desks there.",
  strategy="A railway hall turned into a city of young firms: gold and research grow here, Great Merchants are drawn to "
           "it, and every Startup Incubator and Coworking Space you own earns more. It needs a Startup Incubator or a "
           "Coworking Space.",
  icon='A long hall of thin white concrete vaults with strips of skylight, filled with small glowing desks. Concrete '
       'white, glass blue and warm light.',
  splash='Inside the Halle Freyssinet in Paris: the immense row of thin white concrete vaults of a 1920s railway freight '
         'hall, long skylights pouring in daylight, now filled with glass meeting rooms, rows of desks, plants and '
         'hundreds of young people working at laptops; an old rail track still runs along the concrete floor. Concrete '
         'white, glass blue, green plants and warm wood.')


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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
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
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    L.append(('iConquestProb', 100 if e['kind'] == 'WW' else 75))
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


def text_entries():
    out = []
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    keys = [e['key'] for e in SPEC]
    if len(set(keys)) != len(keys):
        sys.exit('duplicate keys')
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch XA (round 8 "Crescendo", the Almanac): %d ordinary buildings and %d World Wonders '
           'on live technologies for themes no thread owns - prehistoric healing, calendars, instrument makers, anatomy, '
           'apprentices and mechanics\' institutes, unions and cooperatives, startups -->' % (n['REG'], n['WW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(XA, 'Modules', 'Horizons', 'Horizons_XA_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(XA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_XA_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' World Wonder splash; no readable text.')))
    write(os.path.join(XA, 'art_XA.tsv'), '\n'.join(art) + '\n')

    # the table of what was made (pasted into notes_XA.md by hand)
    rows = ['| name | class | theme | technology (cost column) | iCost | effect |', '|---|---|---|---|---|---|']
    for e in SPEC:
        rows.append('| %s | %s | %s | %s (%d) | %d | %s |' % (e['name'], e['kind'], e['theme'], e['tech'],
                                                            COST_COL[e['tech']], cost(e['tech'], e['kind']), e['summary']))
    write(os.path.join(HERE, 'table_XA.md'), '\n'.join(rows) + '\n')

    print('written: %d buildings (%d REG, %d WW), %d text entries, %d art rows'
          % (len(SPEC), n['REG'], n['WW'], len(text_entries()), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-4s %-32s %-28s %6d  %s' % (e['kind'], e['theme'], e['key'], e['tech'], cost(e['tech'], e['kind']),
                                                  e['summary'][:70]))


if __name__ == '__main__':
    main()
