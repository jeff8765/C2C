# -*- coding: ascii -*-
"""Generator for Horizons batch DK (round 8 "Crescendo"): the Chronicle - the memory of humankind kept for deep time.

    python gen_dk.py            (writes everything)
    python gen_dk.py --table    (also prints the table of what is made)

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_DK_CIV4BuildingInfos.xml       stations, ordinary buildings, wonders, epilogue reward
  Modules\\Horizons\\Horizons_DK_CIV4ProjectInfo.xml         the three-project megaproject chain
  Modules\\Horizons\\Horizons_DK_CIV4EventTriggerInfos.xml   six chronicle events + the Epilogue
  Modules\\Horizons\\Horizons_DK_CIV4EventInfos.xml          their choices
  Modules\\Horizons\\Horizons_DK_CIV4NewConceptInfos.xml     two concept pages
  XML\\GameText\\Modules\\Horizons\\Horizons_DK_CIV4GameText.xml   every text, the four technologies included
  techs_DK.tsv, art_DK.tsv
Edit here and re-run; never hand-edit the generated files. notes_DK.md is written by hand.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DK = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DK))
MOD = os.path.dirname(HZ)
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
DA_VICTORY = os.path.join(HZ, 'staging', 'DA', 'Modules', 'Horizons', 'Horizons_DA_CIV4VictoryInfo.xml')
GLOBAL_TEXT = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Global_CIV4GameText.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6, 'PROJECT': 8}
FINALE_COST = 150000            # guide 5.1: about 150,000 (the Dyson Swarm Coordinator costs 160,000)

EARTH = ['MAPCATEGORY_EARTH']
ORBIT = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']                 # "space cities" (ROUND3_GUIDE)
EARTH_ORBIT = EARTH + ORBIT
ALL_SOL = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
           'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC']
VICTORY = 'VICTORY_HZ_CHRONICLE'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'DK' or d.get('type') == 'TECH_HZ_DEEP_TIME_ARCHIVES':
            rows[d['type']] = d
    return rows


PLAN_ROWS = plan_rows()
PLAN_DK = dict((t, d) for t, d in PLAN_ROWS.items() if d['thread'] == 'DK')


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 / x8 (projects)."""
    return COST_BASE[int(PLAN_ROWS[tech]['cost_col'])] * MULT[kind]


def chronicle_culture():
    """The native condition of VICTORY_HZ_CHRONICLE as batch DA wrote it: (level display name, number of cities)."""
    level, n = 'CULTURELEVEL_MONUMENTAL', 3
    try:
        x = io.open(DA_VICTORY, encoding='utf-8').read()
        x = re.sub(r'<!--.*?-->', '', x, flags=re.S)
        m = re.search(r'<Type>VICTORY_HZ_CHRONICLE</Type>(.*?)</VictoryInfo>', x, re.S)
        if m:
            c = re.search(r'<CityCulture>(\w+)</CityCulture>', m.group(1))
            k = re.search(r'<iNumCultureCities>(\d+)</iNumCultureCities>', m.group(1))
            level = c.group(1) if c else level
            n = int(k.group(1)) if k else n
    except IOError:
        pass
    name = level.replace('CULTURELEVEL_', '').capitalize()
    try:
        g = io.open(GLOBAL_TEXT, encoding='utf-8', errors='replace').read()
        m = re.search(r'<Tag>TXT_KEY_%s</Tag>\s*<English>([^<]+)</English>' % level, g)
        if m:
            name = m.group(1).strip()
    except IOError:
        pass
    return level, name, n


CULTURE_LEVEL, CULTURE_NAME, CULTURE_CITIES = chronicle_culture()
NUMWORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 10: 'ten'}
CULTURE_RULE = '%s cities of %s culture' % (NUMWORD.get(CULTURE_CITIES, str(CULTURE_CITIES)), CULTURE_NAME)


# ------------------------------------------------------------------ XML value helpers (TK pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_greater(n):
    return ('ConstructCondition', ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])]))


def doubling():
    return ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))


def victory():
    return ('VictoryThresholds', ('raw', [('VictoryThreshold', [('VictoryType', VICTORY), ('iThreshold', 1)])]))


DTA = 'TECH_HZ_DEEP_TIME_ARCHIVES'          # batch CT's technology: the Hall of the Ages sits on it (guide 5.2)
DTS, LH, MI, AR = ('TECH_HZ_DEEP_TIME_SEMIOTICS', 'TECH_HZ_LIVING_HERITAGE', 'TECH_HZ_MILLENNIAL_INSTITUTIONS',
                   'TECH_HZ_ANCESTRAL_RECONSTRUCTION')
HALL, CRAFTS, WONDERS, FINALE = ('BUILDING_HZ_CHRONICLE_HALL', 'BUILDING_HZ_CHRONICLE_CRAFTS',
                                 'BUILDING_HZ_CHRONICLE_WONDERS', 'BUILDING_HZ_CHRONICLE_FINALE')
REWARD = 'BUILDING_HZ_POSSESSION_FOR_ALL_TIME'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[DTS] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:6;FLAVOR_SCIENCE:4', '',
    'Sandia National Laboratories, K. M. Trauth, S. C. Hora and R. V. Guzowski, Expert Judgment on Markers to Deter '
    'Inadvertent Human Intrusion into the Waste Isolation Pilot Plant, SAND92-1382 (printed November 1993), the '
    'message of the markers (wording as quoted by Wikipedia, Long-term nuclear waste warning messages)',
    "How do you write to someone who will live ten thousand years after every language you know has died? In 1960 "
    "the Dutch mathematician Hans Freudenthal published Lincos, a language built up from counting and logic for minds "
    "that share nothing with us but arithmetic. On 16 November 1974 the Arecibo radio telescope sent 1,679 binary "
    "digits toward the star cluster M13: a picture of numbers, DNA, a human figure and the telescope itself, and in "
    "1977 the two Voyager probes set out with golden records for whoever might find them. On Earth the problem became "
    "practical, because nuclear waste stays dangerous far longer than any script has lasted. In 1984 the semiotician "
    "Thomas Sebeok wrote Communication Measures to Bridge Ten Millennia for the Human Interference Task Force of the "
    "American nuclear-waste programme, and in 1993 experts gathered by Sandia National Laboratories designed warning "
    "markers for the Waste Isolation Pilot Plant in New Mexico, in several languages, in pictures and in the shape of "
    "the land itself. Whole Brain Emulation showed how minds hold meaning; an archive spread across worlds and ages, "
    "Data Archival, must first be legible to whoever finds it.",
    '"This place is a message... and part of a system of messages... pay attention to it! Sending this message was '
    'important to us." - Sandia National Laboratories, 1993',
    "Deep-Time Semiotics brings the Marker Stoneworks, the Plaque Engravers' Works and the Landscape of Thorns, and "
    "begins the Chronicle's undertakings with the Universal Catalogue; it leads to Data Archival.",
    'A tall rough granite marker stone, its face carved with a simple screaming face and three small pictographs '
    'beneath. Granite grey, rust red and a pale sky.')
TECHS[LH] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:7;FLAVOR_GROWTH:3', 'iHappiness:1',
    'UNESCO, Convention for the Safeguarding of the Intangible Cultural Heritage, adopted in Paris on 17 October 2003, '
    'Article 2, paragraph 1 (ich.unesco.org/en/convention)',
    "A culture survives in archives only as a specimen; it lives only while people practise it. Japan's Law for the "
    "Protection of Cultural Properties of 1950 protected skills as well as things: masters of crafts and of the "
    "performing arts are named preservers of important intangible cultural properties - the Living National "
    "Treasures - and paid to keep their arts alive. Hebrew, for centuries a language of prayer and learning, became a "
    "mother tongue again after Eliezer Ben-Yehuda settled in Jerusalem in 1881 and spoke only Hebrew at home. In New "
    "Zealand the first Maori language nest opened in 1982, and Hawaiian families followed with the Punana Leo "
    "preschools from 1984. In 1976 the voyaging canoe Hokule'a sailed from Hawaii to Tahiti, navigated without "
    "instruments by the Micronesian master Mau Piailug, and brought back to life a way of finding islands that had "
    "nearly been lost. UNESCO gave such living heritage a convention of its own in 2003. Geosculpting reshaped whole "
    "worlds; Living Heritage makes sure that every world carries its people's ways alive, and Cultural Evolution "
    "needs that to hold scattered societies together.",
    '"This intangible cultural heritage, transmitted from generation to generation, is constantly recreated by '
    'communities and groups..." - UNESCO, 2003',
    "Living Heritage makes your people a little happier and brings the Language Nest, the Atelier of Living Treasures "
    "and the voyaging canoe Hokule'a; it leads to Cultural Evolution.",
    'A small wooden carved canoe paddle crossed with a weaver\'s shuttle trailing a bright thread, on a sunrise disc. '
    'Warm wood brown, red-orange thread, sunrise gold.')
TECHS[MI] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_CULTURE:5;FLAVOR_GROWTH:2', '',
    'Edmund Burke, Reflections on the Revolution in France (1790), pp. 143-144 of the first edition (as given by '
    'Wikiquote, Reflections on the Revolution in France)',
    "An archive outlives its makers only while someone keeps it, and a few human institutions have kept a promise for "
    "centuries. At Ise in Japan the shrines have been rebuilt beside their old sites every twenty years since 690, "
    "the sixty-second time in 2013, so that no generation ever forgets the carpenters' skill. Kongo Gumi, temple "
    "builders founded in Osaka in 578, worked for more than fourteen centuries before a larger firm absorbed it in "
    "2006. In 1789 Benjamin Franklin left a thousand pounds each to Boston and Philadelphia, to be lent to young "
    "workmen for two hundred years. In 1996 the Long Now Foundation set out to build a clock that will run for ten "
    "thousand years, and states began to give the unborn a voice: Hungary elected a Parliamentary Commissioner for "
    "Future Generations in 2008, and Wales passed its Well-being of Future Generations Act in 2015. Cultural Evolution "
    "held scattered worlds together; Millennial Institutions bind them to their own future, and Data Archival "
    "depends on them.",
    '"...it becomes a partnership not only between those who are living, but between those who are living, those who '
    'are dead, and those who are to be born." - Edmund Burke',
    "Millennial Institutions brings the Lodge of the Long Build, the Perpetual Trust House and the Halberstadt "
    "Organ, and the second undertaking of the Chronicle, the Copies on Every World; it leads to Data Archival.",
    'An hourglass made of two interlocking wooden shrine roofs, sand of gold running between them. Cypress wood, '
    'gold and deep green.')
TECHS[AR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_CULTURE:5', '',
    'Sir Thomas Browne, Hydriotaphia, Urn Burial (1658), chapter V (as given by Wikiquote, Thomas Browne)',
    "Reconstruction, not resurrection: rebuilding the lives of the dead as faithfully as the evidence allows. The "
    "Moscow librarian Nikolai Fyodorov taught that the common task of humankind was to restore its ancestors to life; "
    "his disciples published his Philosophy of the Common Task in 1906 and 1913, and as a teenager Konstantin "
    "Tsiolkovsky studied for three years in the Moscow library where Fyodorov worked. Science took the humbler road. From the "
    "1930s the Soviet anthropologist Mikhail Gerasimov rebuilt faces from skulls, Yaroslav the Wise and Ivan the "
    "Terrible among them. In 2010 a team led by Svante Paabo in Leipzig published a draft of the Neanderthal genome, "
    "read from bones about forty thousand years old, and a finger bone from a Siberian cave revealed the Denisovans, "
    "a people known almost only from their DNA. By 2016 programs trained on a dead person's messages could answer in "
    "that person's voice, and raised the question of what such a likeness owes the dead. Data Archival keeps the "
    "traces; Ancestral Reconstruction rebuilds whole lives from them, and Posthumanism grows out of that long view of "
    "who we have been.",
    '"But the iniquity of oblivion blindly scattereth her poppy, and deals with the memory of men without distinction '
    'to merit of perpetuity." - Sir Thomas Browne',
    "Ancestral Reconstruction brings the Reconstruction Laboratory, the Lineage Archive, the Book of All Who Lived, the "
    "Deep-Future Deposit and the Long Chronicle itself; it leads to Posthumanism.",
    'A human skull in profile, half of it covered by a sculptor\'s clay face being modelled over it, a strand of DNA '
    'curling behind. Bone white, terracotta and cyan.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW / MARKER / FINALE / REWARD; cats = map categories;
# sizes = iCost Size/Count/Materials/Complexity (None = not written)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ the stations (guide 5.2: Types and names fixed)
B(key='HZ_CHRONICLE_HALL', kind='NW', station=1, name='Hall of the Ages', tech=DTA, adv='ADVISOR_CULTURE', cats=EARTH,
  sizes=(1, 0, 0, 2), hurry=100,
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_CAPSTONE_TALE', 1), ('BUILDING_HZ_CAPSTONE_BRUSH', 1)])),
         ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 15, 30)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_MUSEUM', (0, 0, 2))])),
       ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 2)]))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 15), ('EDUCATION', 15)], flav=[('CULTURE', 7), ('SCIENCE', 3)], nuke=True,
  summary='station 1: +15 research, +30 culture, 2 Artist slots, every Museum +2 culture, Great Artist points, '
          '+15 tourism +15 education; needs the capstones of the Tale and the Brush',
  pedia="A national hall of the whole human record: not a museum of one age or one art, but a house in which every "
        "era a people has lived through keeps rooms of its own - its documents and objects, its pictures and voices "
        "- copied onto media made to last. Its ancestors are older than the idea of deep time. Thucydides wrote his "
        "history to be a possession for all time. In May 1940 Oglethorpe University, near Atlanta, sealed its Crypt of "
        "Civilization, a chamber of books, films and everyday things that is not to be opened until the year 8113, "
        "and in 1992 UNESCO began its Memory of the World programme for documents of lasting worth. A Hall of the Ages "
        "joins the arts of the Tale and the Brush to the durable archives of the deep-time age; it is where a "
        "civilization begins to write its own long chronicle.",
  strategy="The first station of the Chronicle: research, culture, Artist slots and Great Artists in this city, and "
           "every Museum you own earns more culture. It needs the capstones of the Tale and the Brush. A National Wonder.",
  icon='A long vaulted gallery seen end-on, its arches receding, each arch a different colour for a different age, a '
       'warm light at the far end. Stone white, gold and a band of many colours.',
  splash='The interior of a vast, quiet hall in a future city: a central gallery of tall arches runs into the '
         'distance, and each bay holds the objects of one age - a flint hand-axe on a plinth, a clay tablet, an '
         'illuminated book, a printing press, a film camera, a glowing crystal data block - with visitors of all ages '
         'walking between them. At the far end an empty bay waits under a soft light. Pale stone, warm gold light, '
         'touches of colour in each bay.')

B(key='HZ_CHRONICLE_CRAFTS', kind='MARKER', station=2, name='The Crafts Remembered', adv='ADVISOR_CULTURE', cats=ALL_SOL,
  eff=[('iHappiness', 3), ('iGlobalGreatPeopleRateModifier', 10), ('CommerceChanges', commerce(0, 25, 50)),
       ('GlobalCommerceModifiers', commerce(0, 3, 5))],
  flav=[('CULTURE', 5), ('SCIENCE', 3)],
  summary='station 2 (granted): +25 research +50 culture +3 happy in the capital, +10 percent Great People everywhere, '
          '+3 percent research +5 percent culture empire-wide',
  help="Station 2 of the Chronicle. It cannot be built: it is placed in your capital, once the Hall of the Ages "
       "stands in your empire, when your team owns at least 20 of the 39 thread capstones - the National Wonders that "
       "crown each craft of the Tapestry and the Crescendo. The count is checked every fifth turn; if the capital is "
       "lost, the record is placed again while the condition still holds.",
  pedia="Every craft has its hall, where the masters keep the rules, the tools and the names of those who came "
        "before: the guilds of the medieval cities, the royal colleges and academies, the institutes and societies of "
        "the industrial age. A civilization that has founded the great halls of twenty crafts and more holds the "
        "knowledge of how things are made, and not only of what was made. The Crafts Remembered marks that "
        "achievement in the Chronicle: the masters of every hall teach together in the capital, and the young of "
        "every city can learn a craft from its first principles.",
  strategy="The reward for keeping twenty crafts alive in their great halls: more Great People in every city and "
           "more research and culture across the empire.",
  icon='A ring of small craft tools - a shuttle, a quill, a brush, a compass, a chisel, a lens - around a gold laurel '
       'wreath. Gold, dark blue and parchment.',
  splash=None)

B(key='HZ_CHRONICLE_WONDERS', kind='MARKER', station=3, name='The Wonders Kept', adv='ADVISOR_CULTURE', cats=ALL_SOL,
  eff=[('iGlobalHappiness', 1), ('CommerceChanges', commerce(25, 0, 50)), ('GlobalCommerceModifiers', commerce(3, 0, 5))],
  props=[('TOURISM', 50)], flav=[('CULTURE', 5), ('GOLD', 3)],
  summary='station 3 (granted): +25 gold +50 culture +50 tourism in the capital, +1 happy in every city, +3 percent '
          'gold +5 percent culture empire-wide',
  help="Station 3 of the Chronicle. It cannot be built: it is placed in your capital, once the Hall of the Ages "
       "stands in your empire, when your team owns at least 30 World Wonders, at least two of them from each of nine "
       "different eras (the era of a wonder's technology). The count is checked every fifth turn; if the capital is "
       "lost, the record is placed again while the condition still holds.",
  pedia="The wonders of the past are a heavy inheritance. Stone weathers, wood burns, and what one age builds the next "
        "often pulls down for its quarry. UNESCO's World Heritage Convention of 1972 asked the nations to care for the "
        "places of outstanding value to all humankind, and the work of keeping them - repairing and recording them, "
        "guarding them against war, weather and crowds - never ends. A civilization that holds thirty great works of "
        "nine ages has made itself the keeper of the human story in stone, metal and light. The Wonders Kept marks "
        "that in the Chronicle.",
  strategy="The reward for keeping thirty wonders of nine ages: happiness in every city, more gold and culture across "
           "the empire, and visitors to the capital.",
  icon='Three tiny silhouettes - a pyramid, a domed temple and a slender space tower - standing inside an open cupped '
       'hand. Sand gold, white and deep blue.',
  splash=None)

B(key='HZ_CHRONICLE_FINALE', kind='FINALE', station=4, name='The Long Chronicle', tech=AR, adv='ADVISOR_CULTURE',
  cats=ALL_SOL, sizes=None, hurry=10000,
  gates=[('PrereqAmountBuildings', amount([(HALL, 1), (CRAFTS, 1), (WONDERS, 1)])), ('bForceNoPrereqScaling', 1),
         pop_greater(40)],
  eff=[('bGoldenAge', 1), ('iGlobalHappiness', 3), ('iGlobalGreatPeopleRateModifier', 25),
       ('CommerceChanges', commerce(0, 300, 500)), ('GlobalCommerceModifiers', commerce(5, 10, 25))],
  gp=('UNIT_ARTIST', 5), props=[('TOURISM', 100), ('EDUCATION', 50)], flav=[('CULTURE', 10), ('SCIENCE', 5)],
  nuke=True, conquest=0, asset=20,
  summary='finale: wins the Chronicle victory (with %s); a golden age, +3 happy in every city, +25 percent Great People, '
          '+5/+10/+25 percent gold/research/culture empire-wide, +300 research +500 culture here; needs stations 1-3 '
          'and a city of more than 40 while it is built' % CULTURE_RULE,
  help="The finale of the Chronicle. It needs the Hall of the Ages, The Crafts Remembered and The Wonders Kept in "
       "your empire. Completing it wins the Chronicle victory at the end of the turn if your team also has %s and the "
       "victory is switched on; in a Mastery game it is recorded as fulfilled, and its Epilogue tells the ending." % CULTURE_RULE,
  pedia="The Long Chronicle is the record of a whole people's history - every era, every craft, every wonder, every "
        "life that left a trace - written in many copies on media that outlast empires, readable by anyone who comes "
        "after, and kept by institutions sworn to keep it. It draws on everything that came before it: the "
        "semioticians who learned to write for strangers, the keepers of living heritage, the institutions that keep "
        "their promises for centuries, the patient reconstruction of the dead, the halls of the crafts and the "
        "wonders of every age. No one has built such a thing yet. Its forerunners are small and real: a crypt sealed "
        "near Atlanta in 1940 for the year 8113, golden records on probes leaving the Sun, a nickel disc engraved with "
        "pages in more than a thousand languages. The Long Chronicle makes them one.",
  strategy="The finale of the Chronicle: it wins the destiny for a civilization that also has %s. It brings a golden "
           "age, happiness and culture everywhere, faster Great People and a flood of research. It needs the Hall of "
           "the Ages, The Crafts Remembered and The Wonders Kept." % CULTURE_RULE,
  icon='An endless book seen from above, its pages fanning out into a spiral that becomes a galaxy of stars. White '
       'pages, gold edges, deep night blue.',
  splash='A vast circular reading room floating above the Earth at night, its glass dome open to the stars. Shelves '
         'of shining crystal plates spiral upward without end; at the centre stands a lectern with a great open book '
         'whose pages glow, and around it people of every age and many worlds - in Earth clothes, in pressure suits, '
         'in habitat dress - read together. Through the dome, city lights on the Earth below and distant habitats '
         'catch the sunrise. Deep blue, gold light and crystal white.')

B(key='HZ_POSSESSION_FOR_ALL_TIME', kind='REWARD', name='A Possession for All Time', adv='ADVISOR_CULTURE', cats=ALL_SOL,
  eff=[('iGlobalHappiness', 2), ('iGlobalHealth', 2), ('iGlobalGreatPeopleRateModifier', 15),
       ('CommerceChanges', commerce(0, 200, 300)), ('GlobalCommerceModifiers', commerce(10, 10, 15))],
  props=[('TOURISM', 50)], flav=[('CULTURE', 8)],
  summary='epilogue reward (granted): +2 happy +2 health in every city, +15 percent Great People, +10/+10/+15 percent '
          'gold/research/culture empire-wide, +200 research +300 culture here',
  help="The lasting reward of the Chronicle. It cannot be built: the Epilogue places it in the city of the Long "
       "Chronicle on the turn the Long Chronicle is completed.",
  pedia="Thucydides of Athens wrote that he had composed his history not as an essay to win the applause of the "
        "moment, but as a possession for all time. A civilization that has finished its Long Chronicle has made that "
        "boast true of itself: whatever becomes of its cities, the record of who its people were will be there for "
        "whoever comes after. This is the fellowship that keeps it - the readers, copyists and teachers who carry the "
        "Chronicle forward, each generation handing it to the next, as the Ise carpenters hand on their shrine.",
  strategy="The lasting reward of the Chronicle's Epilogue: happiness, health, faster Great People and more of every "
           "kind of commerce across the empire.",
  icon='Two hands, one old and one young, holding the same open book between them. Warm skin tones, cream pages, '
       'gold light.',
  splash=None)

# ------------------------------------------------------------------ Deep-Time Semiotics (Transhuman, cost column 115)
B(key='HZ_MARKER_STONEWORKS', kind='REG', name='Marker Stoneworks', tech=DTS, adv='ADVISOR_CULTURE', cats=EARTH,
  sizes=(1, 1, 1, 1), hurry=100, gates=[],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 0, 12))],
  props=[('TOURISM', 5)], flav=[('CULTURE', 4)],
  summary='+12 culture, +1 health, +5 tourism',
  pedia="In 1993 a panel of experts gathered by Sandia National Laboratories proposed how to keep people ten "
        "thousand years from now away from the Waste Isolation Pilot Plant in New Mexico, where waste from making "
        "nuclear weapons lies in salt some 650 metres down. Its answer was a system, not a sign: earthworks around the "
        "site, granite monoliths carved with warnings in several languages and with faces and pictures, markers "
        "buried in the ground, and rooms of information, each layer saying more than the last. A marker stoneworks is "
        "the yard where such messages are cut: masons who work the hardest stone, and semioticians who argue over "
        "every pictograph, since a sign that means danger to us may mean treasure to someone else.",
  strategy="Masons and semioticians carve messages to be read in ten thousand years: culture, visitors and a little "
           "health for this city. The Landscape of Thorns needs one in its city.",
  icon='A stonemason\'s mallet and chisel in front of a granite slab carved with a simple pictograph of a falling '
       'figure. Granite grey, steel and rust red.',
  splash=None)

B(key='HZ_PLAQUE_ENGRAVERS', kind='REG', name="Plaque Engravers' Works", tech=DTS, adv='ADVISOR_CULTURE', cats=ORBIT,
  sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('CommercePerPopChanges', commerce(0, 0, 75)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 2)]))],
  flav=[('CULTURE', 5)],
  summary='+0.75 culture per citizen, 2 Artist slots; space cities',
  pedia="Pioneer 10 and Pioneer 11, launched in 1972 and 1973, each carried a gold-anodized aluminium plaque designed "
        "by Carl Sagan and Frank Drake: a man and a woman, the hydrogen atom as a unit of length, and the Sun's place "
        "among fourteen pulsars. In the habitats of the Stellar age every hull, probe and station carries such a "
        "plate, telling in pictures and numbers who made it and when. The engravers' works where they are designed "
        "and cut is a meeting place of artists, physicists and linguists.",
  strategy="Every hull and probe receives its message plate: culture that grows with the city and two Artist slots. "
           "Space cities only.",
  icon='A small gold plaque engraved with a starburst of pulsar lines and two tiny human outlines, catching the '
       'light. Gold on black.',
  splash=None)

B(key='HZ_LANDSCAPE_OF_THORNS', kind='WW', name='The Landscape of Thorns', tech=DTS, adv='ADVISOR_CULTURE', cats=EARTH,
  sizes=(2, 0, 2, 2), hurry=100,
  gates=[('iPrereqPopulation', 20), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MARKER_STONEWORKS']))],
  eff=[('iGlobalHealth', 1), ('CommerceChanges', commerce(0, 0, 40)), doubling(),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_MARKER_STONEWORKS', (0, 0, 3))]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 15)], flav=[('CULTURE', 6), ('GROWTH', 2)], nuke=True,
  summary='+40 culture (doubles), +1 health in every city, every Marker Stoneworks +3 culture, Great Artist points; '
          'needs pop 20 and a Marker Stoneworks',
  pedia="The most striking design in Sandia's 1993 study of markers for the Waste Isolation Pilot Plant was the "
        "Landscape of Thorns, conceived by the architect Michael Brill: a field of huge stone or concrete spikes "
        "jutting at all angles out of the ground above the repository, so that the place itself would say keep away "
        "without a single word. Its designers wanted it to look dangerous and useless, a place no one would want to "
        "farm or build on for ten thousand years. The plan actually adopted for the site is plainer, with earthworks "
        "and granite monuments. A civilization that buries the waste of its power for longer than history finally "
        "raises the Landscape of Thorns: the first monument made to be understood by strangers.",
  strategy="A monument that warns without words: lasting culture and Great Artists here, health in every city, and "
           "every Marker Stoneworks you own earns more culture. It needs a Marker Stoneworks.",
  icon='A field of jagged black stone spikes jutting at all angles from bare ground under a red sky. Black, rust red '
       'and ochre.',
  splash='A desert plain at dusk in the far future: hundreds of enormous dark stone spikes burst out of the ground at '
         'every angle over a wide square of land, like thorns or broken bones, casting long shadows. At the edge a '
         'small group of people in plain clothes look on from beside a carved granite monolith covered in pictographs '
         'and lines of script in several alphabets. Ochre ground, black stone, a blood-orange sky.')

# ------------------------------------------------------------------ Living Heritage (Stellar, cost column 125)
B(key='HZ_LANGUAGE_NEST', kind='REG', name='Language Nest', tech=LH, adv='ADVISOR_CULTURE', cats=ALL_SOL,
  sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 20))],
  props=[('EDUCATION', 10)], flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='+2 happy, +20 culture, +10 education; any city on any world',
  pedia="In 1982 the first kohanga reo, language nest, opened at Wainuiomata near Wellington: a preschool where "
        "Maori elders spoke to small children only in Maori, at a time when few children still grew up speaking it. "
        "Three years later more than three hundred were open, and in 1984 Hawaiian families opened the first Punana "
        "Leo, the voice nest, at Kekaha on Kauai. The idea is simple - children learn a language from those who love "
        "them, by living in it - and Fijian, Samoan, Tongan and other communities have used it too. On every settled "
        "world a language nest keeps the old tongues of a people in the mouths of its youngest.",
  strategy="Children learn the old tongues by living in them: happiness, culture and education for any city on any "
           "world. Hokule'a needs one in its city.",
  icon='A round woven nest holding three small speech bubbles of different colours. Straw gold, red, green and blue.',
  splash=None)

B(key='HZ_LIVING_TREASURES_ATELIER', kind='REG', name='Atelier of Living Treasures', tech=LH, adv='ADVISOR_CULTURE',
  cats=EARTH, sizes=(1, 1, 1, 2), hurry=100, gates=[('PrereqInCityBuildings', blist(['BUILDING_MUSEUM']))],
  eff=[('CommerceChanges', commerce(5, 0, 25)), ('SpecialistCounts', specialists([('SPECIALIST_ARTIST', 2)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 10)], flav=[('CULTURE', 5), ('GOLD', 2)],
  summary='+5 gold +25 culture, 2 Artist slots, Great Artist points, +10 tourism; needs a Museum',
  pedia="Japan's law of 1950 on cultural properties protected skills as well as things. Under it the state names "
        "masters of crafts such as pottery, textiles, lacquerware, metalwork and papermaking, and of the performing "
        "arts, preservers of important intangible cultural properties - known everywhere as Living National Treasures "
        "- and gives each of them a yearly grant to keep the art alive. South Korea set up a system of its own, and "
        "UNESCO has published guidelines for others. An atelier of living treasures is the workshop where such masters "
        "teach: apprentices learn by hand and eye what no archive can hold, so that a craft is kept by doing it.",
  strategy="Masters of the old crafts teach their apprentices here: culture, some gold, Artist slots and Great "
           "Artists. It needs a Museum.",
  icon='A master\'s hand guiding a younger hand on a lacquer brush over a red lacquered bowl. Lacquer red, black and '
       'gold.',
  splash=None)

B(key='HZ_HOKULEA', kind='WW', name="Hokule'a", tech=LH, adv='ADVISOR_CULTURE', cats=EARTH, sizes=(2, 0, 1, 2), hurry=100,
  gates=[('bWater', 1), ('iPrereqPopulation', 20), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LANGUAGE_NEST']))],
  eff=[('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 0, 50)), doubling(),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LANGUAGE_NEST', (0, 0, 4))]))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 20)], flav=[('CULTURE', 6), ('GROWTH', 2)], nuke=True,
  summary='+50 culture (doubles), +1 happy in every city, every Language Nest +4 culture, Great Artist points; '
          'coastal, needs pop 20 and a Language Nest',
  pedia="The Polynesian Voyaging Society, founded in Hawaii in 1973 by the anthropologist Ben Finney, the artist Herb "
        "Kawainui Kane and the sailor Tommy Holmes, built a double-hulled voyaging canoe of the old pattern and "
        "launched it on 8 March 1975 as Hokule'a, star of gladness, the Hawaiian name of Arcturus. On 1 May 1976 it "
        "sailed from Maui for Tahiti, navigated by the Micronesian master Mau Piailug by stars, swells and birds "
        "alone, and arrived after thirty-four days to a welcome of thousands. Hawaiians learned the art again, and "
        "from 2014 to 2017 Hokule'a sailed around the world. Ben Finney went on to write about how humans might one "
        "day migrate to the stars.",
  strategy="The canoe that brought wayfinding back to life: lasting culture and Great Artists here, happiness in "
           "every city, and every Language Nest you own earns more culture. It needs a coastal city with a Language Nest.",
  icon='A double-hulled Polynesian voyaging canoe with two crab-claw sails under a single bright star. Red-brown '
       'sails, dark hulls, ocean blue.',
  splash='Open Pacific Ocean at dawn: a double-hulled voyaging canoe with two red-brown crab-claw sails runs before '
         'the wind over long blue swells. On the deck between the hulls an elderly navigator sits still, reading the '
         'swells and the last stars, while young crew members watch him. Ahead, low on the horizon, a single bright '
         'star and a line of seabirds. Deep ocean blue, warm dawn gold, red-brown sails.')

# ------------------------------------------------------------------ Millennial Institutions (Stellar, cost column 128)
# r8-rev-destiny (review 2026-11-15): was "Office for Future Generations" (Hungary 2008, Wales 2015) - that subject is
# the live pack National Wonder BUILDING_HZ_FUTURE_GENERATIONS "Commissioner for Future Generations" (batch FW).
# Re-subjected to the cathedral works that keep a building for centuries; effects and role unchanged.
B(key='HZ_LONG_BUILD_LODGE', kind='REG', name='Lodge of the Long Build', tech=MI, adv='ADVISOR_ECONOMY',
  cats=ALL_SOL, sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('iMaintenanceModifier', -10), ('iHealth', 2), ('iHappiness', 1)],
  flav=[('GOLD', 4), ('GROWTH', 3)],
  summary='-10 percent maintenance, +2 health, +1 happy; any city on any world',
  pedia="Some buildings are never finished, and the bodies that look after them outlive every builder. The "
        "Veneranda Fabbrica del Duomo di Milano was created in 1387 by Gian Galeazzo Visconti to build the cathedral "
        "of Milan; more than six hundred years later it still maintains, preserves and restores it. The cathedral "
        "workshops of Europe, the Bauhuetten, grew up on the building sites of the Middle Ages and still keep many "
        "trades working side by side; in 2020 UNESCO chose their craft practices for its Register of Good "
        "Safeguarding Practices. In the Stellar age a great habitat is such a building: its lodge trains each "
        "generation to keep in repair what the last one built, and a city that mends instead of replacing is cheaper "
        "to run.",
  strategy="Workshops that keep the city's fabric in repair from one generation to the next: this city is cheaper "
           "to run and healthier, and its people a little happier. Any city on any world; the Halberstadt Organ "
           "needs one in its city.",
  icon="A stone mason's mallet and chisel crossed over one carved block, set into an old wall where a single new pale "
       "stone replaces a worn one. Warm sandstone, iron grey and soft gold.",
  splash=None)

B(key='HZ_PERPETUAL_TRUST', kind='REG', name='Perpetual Trust House', tech=MI, adv='ADVISOR_ECONOMY', cats=ORBIT,
  sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('CommercePerPopChanges', commerce(100)), ('CommerceModifiers', commerce(10))],
  flav=[('GOLD', 6)],
  summary='+1 gold per citizen, +10 percent gold; space cities',
  pedia="In 1789 Benjamin Franklin added to his will a gift of a thousand pounds each to Boston and Philadelphia, to "
        "be lent at interest to young married workmen and to grow for two hundred years; after the first century "
        "Boston used part of its fund for a technical school, opened in 1908. Trusts meant to outlast their founders "
        "are older than banks, and the Stellar age needs them more than ever: a habitat must pay for repairs its "
        "builders will never see. A perpetual trust house manages such funds, lending to the young and paying for "
        "the long work.",
  strategy="Endowments that outlive their founders make this space city richer as it grows. Space cities only.",
  icon='A heavy old iron strongbox with its lid open, a young green sapling growing out of the coins inside. Iron '
       'grey, gold and green.',
  splash=None)

B(key='HZ_HALBERSTADT_ORGAN', kind='WW', name='The Halberstadt Organ', tech=MI, adv='ADVISOR_CULTURE', cats=EARTH,
  sizes=(2, 0, 1, 2), hurry=100,
  gates=[('iPrereqPopulation', 25), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LONG_BUILD_LODGE']))],
  eff=[('CommerceChanges', commerce(0, 0, 50)), doubling(), ('CommerceModifiers', commerce(0, 0, 25)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LONG_BUILD_LODGE', (0, 0, 3)),
                                               ('BUILDING_10000_YEAR_CLOCK', (0, 0, 25))]))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 15)], flav=[('CULTURE', 7)], nuke=True,
  summary='+50 culture (doubles), +25 percent culture here, every Lodge of the Long Build +3 culture, the 10,000 '
          'Year Clock +25 culture, Great Artist points; needs pop 25 and a Lodge of the Long Build',
  pedia="In 1987 John Cage wrote ORGAN2/ASLSP, a piece for organ to be played as slowly as possible. In the church of "
        "Saint Burchardi in Halberstadt, Germany, a performance began on 5 September 2001 with a rest that lasted "
        "until February 2003, and it is planned to end on 5 September 2640, 639 years later - as long as had passed "
        "between the building of the town's great cathedral organ in about 1361 and the year 2000. A small organ was "
        "built for it, weights hold down its pedals, and its chords change only every year or two, before audiences "
        "who come to hear a single new note. No one alive at its beginning will hear its end. That is the point: it "
        "is a promise handed down.",
  strategy="A performance that lasts more than six centuries: lasting culture and Great Artists, more culture in "
           "this city, and more culture for every Lodge of the Long Build and for the 10,000 Year Clock if you "
           "own them. It needs a Lodge of the Long Build.",
  icon='Three organ pipes of different heights, a small sandbag resting on a pedal below them, one long sound wave '
       'flowing out. Silver pipes, sand brown, soft gold.',
  splash='The bare stone interior of a Romanesque church in winter light: in an otherwise empty transept stands a '
         'small, plain organ in a clear acrylic case, a few tall pipes rising from it and sandbags resting on its '
         'pedals. A handful of visitors sit on simple chairs, eyes closed, listening to one long chord; a calendar '
         'board on the wall lists the dates of the chord changes far into the future. Cold grey stone, pale light, '
         'warm wood.')

# ------------------------------------------------------------------ Ancestral Reconstruction (Stellar, cost column 130)
B(key='HZ_RECONSTRUCTION_LABORATORY', kind='REG', name='Reconstruction Laboratory', tech=AR, adv='ADVISOR_SCIENCE',
  cats=EARTH_ORBIT, sizes=(1, 1, 1, 2), hurry=10000, gates=[],
  eff=[('CommerceChanges', commerce(0, 30, 20)), ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 15)], flav=[('SCIENCE', 5), ('CULTURE', 3)],
  summary='+30 research +20 culture, 2 Scientist slots, Great Scientist points, +15 education; Earth and space cities',
  pedia="A reconstruction laboratory brings together what each science can say about the dead: ancient DNA, read "
        "from bone by methods developed since the 1990s; faces modelled on skulls, as Mikhail Gerasimov first did in "
        "the 1930s; diet and travels read from the chemistry of teeth; and the written records that name, count and "
        "judge. In 2012 the bones of King Richard III were found under a car park in Leicester, and in 2013 they were "
        "identified by DNA shared with living descendants of his sister. Its work is reconstruction, not "
        "resurrection: the laboratory publishes what is known, what is guessed and what can never be known.",
  strategy="Scientists rebuild the lives of the dead from every trace: research, culture, Scientist slots and Great "
           "Scientists, in Earth and space cities.",
  icon='A skull half covered with a sculpted clay face, a DNA double helix glowing beside it. Bone white, terracotta '
       'and cyan.',
  splash=None)

B(key='HZ_LINEAGE_ARCHIVE', kind='REG', name='Lineage Archive', tech=AR, adv='ADVISOR_CULTURE', cats=ORBIT,
  sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('iHappinessPercentPerPopulation', 5), ('CommercePerPopChanges', commerce(0, 0, 50))],
  flav=[('CULTURE', 4), ('GROWTH', 3)],
  summary='happiness of 5 percent of the population, +0.5 culture per citizen; space cities',
  pedia="Demographers estimate that more than a hundred billion people have lived on Earth. A lineage archive gathers "
        "for one habitat the record of its people's ancestors - births and burials, letters and photographs, genomes "
        "and the reconstructions that join them into lives. Its reading rooms are always full: children come to meet "
        "their great-grandparents, and the old come to leave their own story for those who will come after them.",
  strategy="Families meet their ancestors here: happiness that grows with the city and culture from every citizen. "
           "Space cities only; the Book of All Who Lived needs one in its city.",
  icon='A family tree drawn as glowing branches inside the curved window of a space habitat. Soft gold, green and '
       'deep blue.',
  splash=None)

B(key='HZ_BOOK_OF_ALL_WHO_LIVED', kind='WW', name='The Book of All Who Lived', tech=AR, adv='ADVISOR_SCIENCE', cats=ORBIT,
  sizes=(2, 0, 1, 3), hurry=10000,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LINEAGE_ARCHIVE'])), pop_greater(80)],
  eff=[('iGlobalGreatPeopleRateModifier', 10), ('CommerceChanges', commerce(0, 200, 200)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_RECONSTRUCTION_LABORATORY', (0, 10, 5)),
                                               ('BUILDING_HZ_LINEAGE_ARCHIVE', (0, 0, 10)),
                                               ('BUILDING_ENCYCLOPEDIA_GALACTICA', (0, 50, 25))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 30)], flav=[('SCIENCE', 6), ('CULTURE', 6)], nuke=True, asset=20,
  summary='+200 research +200 culture, +10 percent Great People everywhere, every Reconstruction Laboratory +10 research '
          '+5 culture, every Lineage Archive +10 culture, the Encyclopedia Galactica +50 research +25 culture; space '
          'city with a Lineage Archive and more than 80 people while it is built',
  pedia="Fyodorov dreamt of raising every ancestor; the Book of All Who Lived attempts what can honestly be done. It "
        "is a single record, kept in many copies, of every human life that left any trace - a name in a register, a "
        "skeleton, a genome carried by descendants, a voice on a recording - joined and reconstructed as far as the "
        "evidence allows, with every gap marked as a gap. More than a hundred billion people have lived, and most left "
        "almost nothing. The Book keeps a page for each of them anyway, because they were here.",
  strategy="A page for everyone who ever lived: great research and culture here, more Great People everywhere, and "
           "more from every Reconstruction Laboratory and Lineage Archive you own and from the Encyclopedia Galactica. "
           "It needs a large space city with a Lineage Archive.",
  icon='An enormous open book floating in space, its pages made of countless tiny lit windows like a city at night. '
       'Black, warm gold and white.',
  splash='A great cylindrical archive habitat turning slowly in sunlit space, its inner surface lined from end to end '
         'with terraces of softly glowing pages, each page a lit panel with a name and a small portrait or a blank '
         'outline where none survives. Readers drift along the terraces; through the end window the blue Earth and '
         'the Moon hang in the dark. Warm gold light, deep space black, blue Earth.')

# ---------------------------------------------------------------- the megaproject chain (guide 5.3, template 8d)
# key = Type without PROJECT_; prereq = the project before it; eff = ONE empire-wide effect of ENDGAME 4b
PROJECTS = [
    dict(key='HZ_DK_CATALOGUE', name='The Universal Catalogue', tech=DTS, prereq=None,
         eff=[('CommerceModifiers', commerce(0, 5, 5))],
         summary='+5 percent research and culture in every city',
         pedia="In 1895 Paul Otlet and Henri La Fontaine began the Universal Bibliographic Repertory in Brussels, a "
               "card index meant to list everything ever published; by 1934 it held more than fifteen million cards. The "
               "Universal Catalogue finishes their work across worlds: one index of every archive, library, museum "
               "and record office of the civilization, in every medium, with a description of each item that a "
               "stranger could read. It is the first great undertaking of the Chronicle, because before a record can "
               "be kept, someone must know what there is and where it lies.",
         icon='A long wooden card-index drawer pulled open, its cards turning into tiny points of light as they rise '
              'out of it. Oak brown, cream cards, gold light.',
         splash='A vast hall of card-index cabinets from the 1900s, drawer upon drawer up to a vaulted ceiling, slowly '
                'giving way in the distance to walls of glowing data panels; clerks in period dress and archivists in '
                'modern clothes work side by side, pulling cards and scanning them into light. Oak, brass and warm '
                'gold fading to cool blue light.'),
    dict(key='HZ_DK_COPIES', name='The Copies on Every World', tech=MI, prereq='HZ_DK_CATALOGUE',
         eff=[('iGlobalHappiness', 1)],
         summary='+1 happiness in every city',
         pedia="Lots of copies keep stuff safe: the motto of a system begun at the libraries of Stanford University in "
               "1999, in which many libraries each hold a copy of the same digital journals and check them against "
               "one another, so that no single fire, failure or forgery can lose the record. The same rule kept the "
               "classical texts alive through the Middle Ages, when a book survived if it had been copied often "
               "enough. The second undertaking of the Chronicle sends complete copies of the record to every settled "
               "world, each kept by its own institution and checked against all the others.",
         icon='Five identical small books arranged in a ring around a tiny Earth, thin lines linking each to the '
              'next. Blue, white and gold.',
         splash='Cargo bays of several spacecraft and a planetary landing pad shown as one panorama: in each, careful '
                'hands set an identical sealed archive case of glass and metal into a waiting cradle - on Earth, on '
                'the Moon, on red Mars, in a turning habitat. Thin lines of light link the cases across the scene. '
                'Steel, crystal white, red Mars dust and blue Earth.'),
    dict(key='HZ_DK_DEEP_DEPOSIT', name='The Deep-Future Deposit', tech=AR, prereq='HZ_DK_COPIES',
         eff=[('CommerceModifiers', commerce(0, 5, 10))],
         summary='+5 percent research and +10 percent culture in every city',
         pedia="Copies on living worlds last only as long as those worlds stay civilized. The last undertaking of the "
               "Chronicle places sealed copies where nothing disturbs them for millions of years: in permanently "
               "shadowed craters near the poles of the Moon, among the stable Trojan points of the giant planets, and "
               "on slow orbits far from the Sun, written in engraved metal and fused glass, with a key to reading "
               "them carved first. Time capsules are an old habit - the Crypt of Civilization near Atlanta was sealed in "
               "1940 for the year 8113 - but this one is meant for whoever comes after us, however long that takes.",
         icon='A small sealed metal capsule resting in the dark floor of a crater, a thin crescent of sunlight on '
              'the rim above. Black, silver and a sliver of white.',
         splash='The floor of a permanently shadowed crater near the lunar south pole: in perfect darkness, lit only '
                'by the lamps of two astronauts and a small rover, a squat sealed vault of polished metal stands on '
                'its pad, its door engraved with simple diagrams and a counting scheme. High above, sunlight touches '
                'only the crater rim. Black, silver, white lamp light.'),
]

# ---------------------------------------------------------------- chronicle events (guide 5.3) + the Epilogue (5.1)
# One-time milestones in the manner of round 1's Sol Chronicle (batch EV): iWeight -1, not recurring, bPickCity +
# BuildingsRequired, a world-news text so rivals hear of it, choice 1 always free. NOT paced. Choice effects:
# happyturns, bxc=(building, commerce, n) on the trigger's building in the picked city, unit=(Earth great person, n),
# spec=(great specialist, n) where the city may be in space, build=(event-only building).
TRIGGERS = []


def ev(desc, **fx):
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, building, news, text, art, events, source=''):
    TRIGGERS.append(dict(name=name, building=building, news=news, text=text, art=art, events=events, source=source))


C_GOLD, C_RES, C_CUL = 'COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE'
GA, GS, GE = 'SPECIALIST_GREAT_ARTIST', 'SPECIALIST_GREAT_SCIENTIST', 'SPECIALIST_GREAT_ENGINEER'

trigger('DK_HALL', HALL,
        news='The %s1_civ_adjective people have opened a Hall of the Ages, to keep the record of every era of their '
             'history for whoever comes after.',
        text='The doors of the Hall of the Ages in %s2_city open on a long gallery with one room for every age our '
             'people have lived through: the first tools and the first songs written down, the plays and pictures of '
             'a hundred generations, all copied onto media made to last. At the far end an empty room waits for the '
             'ages still to come. The keepers ask how the opening should be marked.',
        art=('The Hall of the Ages opens', 'Schoolchildren in bright clothes stream through tall open doors into a '
             'long arched gallery; in the first bay a flint hand-axe on a plinth, in the next a clay tablet, further on '
             'a printing press and a film camera, and at the far end an empty bay lit from above.',
             'Pale stone, warm gold light, the children\'s colours.'),
        events=[ev('Let every schoolchild walk the gallery this year.', happyturns=10),
                ev('Lay the founding chronicle in the first vault.', bxc=(HALL, C_CUL, 10)),
                ev('Invite the great artists of the age to fill the empty room.', unit=('UNIT_ARTIST', 1))])

trigger('DK_CRAFTS', CRAFTS,
        news='The masters of twenty crafts have gathered in the %s1_civ_adjective capital, and the great halls of '
             'their trades now teach as one.',
        text='For the first time the masters of twenty crafts have met under one roof in %s2_city: weavers and '
             'clockmakers, surgeons and actors, mapmakers and engineers, each bringing the rules, the tools and the '
             'roll of names of their hall. They have agreed to teach together, so that no craft will ever again '
             'depend on a single guild. They ask the government to mark the day.',
        art=('The crafts remembered', 'A long table in a grand old hall where masters of many crafts sit together, '
             'each with the emblem of a guild on a banner behind - a shuttle, a clock, a scalpel, a theatre mask, a '
             'compass - while apprentices crowd the doorway to watch.',
             'Dark wood, banner colours, candle gold.'),
        events=[ev('Hold a fair of the crafts in every square.', happyturns=10),
                ev('Found a school of all the crafts in the capital.', bxc=(CRAFTS, C_RES, 25)),
                ev('Ask the masters to choose the best apprentice of the age.', spec=(GE, 1))])

trigger('DK_WONDERS', WONDERS,
        news='The %s1_civ_adjective people now keep thirty wonders of nine ages, and travellers from every world '
             'come to see them.',
        text='The keepers of our wonders have finished their great survey in %s2_city. Thirty works of nine ages '
             'stand in our care, from the oldest stones to the newest towers in orbit, each one repaired, measured '
             'and recorded down to its last carving. Travellers from every world are asking to see them, and the '
             'keepers ask what they should be told.',
        art=('The wonders kept', 'Restorers on scaffolding around an ancient stone wonder, measuring and recording '
             'with lasers and notebooks, while in the background a line of travellers in Earth clothes and habitat '
             'suits waits at the gate and a slender orbital tower rises into the sky.',
             'Sandstone, steel scaffolding, blue sky.'),
        events=[ev('Open every wonder to visitors free for a season.', happyturns=10),
                ev('Charge a fair fee and spend it on repairs.', bxc=(WONDERS, C_GOLD, 50)),
                ev('Commission an artist to paint all thirty.', spec=(GA, 1))])

trigger('DK_THORNS', 'BUILDING_HZ_LANDSCAPE_OF_THORNS',
        news='Over the buried waste of the nuclear age the %s1_civ_adjective people have raised the Landscape of '
             'Thorns, a warning meant to be understood in ten thousand years.',
        text='The last stone thorn has been set in the field outside %s2_city. Visitors find the place frightening, '
             'and that is what it was built to be: a landscape that says keep away to anyone, in any age, without a '
             'word. At its edge a granite monolith repeats the warning in pictures and in seven languages. The '
             'designers ask whether anything more should be added.',
        art=('The last thorn', 'A crane lowers a huge dark stone spike into place at the edge of a field of '
             'hundreds of others leaning at all angles; workers in hard hats step back, and a granite monolith '
             'covered with pictographs stands in the foreground.',
             'Ochre dust, black stone, a hard white sky.'),
        events=[ev('Hold a day of remembrance for the reason it was built.', happyturns=8),
                ev('Carve the warning in every living language as well.',
                   bxc=('BUILDING_HZ_LANDSCAPE_OF_THORNS', C_CUL, 15)),
                ev("Send the designers' drawings to every school of art.", unit=('UNIT_ARTIST', 1))])

trigger('DK_ORGAN', 'BUILDING_HZ_HALBERSTADT_ORGAN',
        news='A new chord has sounded in the %s1_civ_adjective Halberstadt Organ, part of a performance that will '
             'last more than six centuries.',
        text='In %s2_city the day has come when the slowest piece of music ever played changes its chord. Hundreds '
             'have travelled to hear it: the weights are lifted from one pedal and set on another, a new note joins '
             'the old ones, and nothing else will happen for years. An old woman who heard the first note as a child '
             'sits in the front row. How shall we mark the day?',
        art=('A new note', 'Inside a bare stone church a volunteer lifts a small sandbag from one organ pedal to '
             'another while a packed audience on simple chairs listens with eyes closed; in the front row an old '
             'woman smiles.',
             'Grey stone, winter light, warm faces.'),
        events=[ev('Ring the town bells when the chord changes.', happyturns=8),
                ev('Endow the performance until its last note.', bxc=('BUILDING_HZ_HALBERSTADT_ORGAN', C_CUL, 20)),
                ev('Commission a new work for the next six centuries.', unit=('UNIT_ARTIST', 1))])

trigger('DK_ALL_WHO_LIVED', 'BUILDING_HZ_BOOK_OF_ALL_WHO_LIVED',
        news='The %s1_civ_adjective Book of All Who Lived has written its hundred-billionth page: one for every '
             'person known to have lived.',
        text='In %s2_city the readers of the Book of All Who Lived have opened its hundred-billionth page. Most pages '
             'hold only a little: a name in a parish register, a skeleton under a farmhouse floor, a stretch of '
             'genome shared by distant cousins. Some hold nothing at all but the knowledge that someone was there. '
             'The keepers ask how the day should be kept.',
        art=('The hundred-billionth page', 'A young reader floating in a habitat archive touches a glowing page '
             'that shows only a blank outline of a person and a single line of text, while around her endless '
             'terraces of lit pages curve away.',
             'Gold light, deep blue shadow.'),
        events=[ev('Let everyone read the page of one ancestor aloud tonight.', happyturns=10),
                ev('Train more readers to fill the empty pages.', bxc=('BUILDING_HZ_BOOK_OF_ALL_WHO_LIVED', C_RES, 50)),
                ev('Name a great scholar keeper of the Book.', spec=(GS, 1))])

# The Epilogue (guide 5.1): fires on the turn the finale is completed, Mastery or not; every choice grants the
# lasting reward building; never iTechPercent, never setWinner.
trigger('DK_EPILOGUE', FINALE,
        news='The %s1_civ_adjective people have completed the Long Chronicle. Whatever becomes of them, the record of '
             'who they were will outlast them.',
        text='It is finished, and it will never be finished. In %s2_city the keepers have sealed the last copy of the '
             'Long Chronicle and sent the others on their way: to the reading rooms of every city, to the vaults of '
             'the Moon, to the slow orbits beyond the last planet. Everything we were is in it. The hand-axe and the '
             'first written word; the songs, the plays and the pictures; the halls where our crafts were taught and '
             'the wonders we raised and kept; the names of a hundred billion dead, and our own. It is written so that '
             'a stranger can read it, and kept by people who have promised to keep it for longer than any empire has '
             'lasted. Long ago a historian of Athens wrote that he had made his work a possession for all time. We '
             'have made ours. No one knows who will read it, and that was never the point. The point was that we '
             'would not be forgotten by accident, that what we learned would not have to be learned again, and that '
             'whoever comes after us will know that we were here, and what we hoped for them. The first page is '
             'waiting to be read.',
        art=('The Long Chronicle', 'At night under an open dome, a keeper in a plain robe closes and seals a great '
             'glowing book on a lectern, while through the dome streaks of light - copies on their way - rise toward '
             'the Moon and the stars; a crowd of people of every age and many worlds stands in silence around the '
             'lectern.',
             'Night blue, gold book light, silver streaks.'),
        events=[ev('Read the first page aloud in every city tonight.', build=REWARD, happyturns=20),
                ev('Give the keepers their charter for all time.', build=REWARD, spec=(GA, 2)),
                ev('Leave the next page blank for the ages to come.', build=REWARD, spec=(GS, 2))])

# ---------------------------------------------------------------- concept pages (guide 5.3, as batch PD)
def L(t, s):
    return '[LINK=%s]%s[\\LINK]' % (t, s)


CONCEPTS = [
    ('CONCEPT_HZ_DK_CHRONICLE', 'Destiny - The Chronicle',
     "[BOLD]The Chronicle[\\BOLD] is one of the five destinies that can end a civilization's story in the Stellar age: "
     "the destiny of memory. A people that takes this road makes sure that everything it was - its crafts, its "
     "wonders, its arts and its dead - is kept whole and readable for whoever comes after. It is won by keeping, not "
     "by conquest.[PARAGRAPH:2][BOLD]The four stations[\\BOLD][NEWLINE][ICON_BULLET]1. " + L(HALL, 'Hall of the Ages') +
     " - a National Wonder on " + L(DTA, 'Deep-Time Archives') + "; it needs the capstones of the Tale and the Brush "
     "in your empire.[NEWLINE][ICON_BULLET]2. " + L(CRAFTS, 'The Crafts Remembered') + " - placed in your capital "
     "when your team owns at least 20 of the 39 thread capstones, the National Wonders that crown each craft (such as "
     "the " + L('BUILDING_HZ_CLOCKMAKERS_COMPANY', 'Worshipful Company of Clockmakers') + ").[NEWLINE][ICON_BULLET]3. " +
     L(WONDERS, 'The Wonders Kept') + " - placed in your capital when your team owns at least 30 World Wonders, two "
     "or more from each of nine eras.[NEWLINE][ICON_BULLET]4. " + L(FINALE, 'The Long Chronicle') + " - the finale, a "
     "World Wonder on " + L(AR, 'Ancestral Reconstruction') + " that needs the other three stations.[PARAGRAPH:2]"
     "[BOLD]How it is won[\\BOLD][NEWLINE]Completing the Long Chronicle wins the Chronicle victory at the end of that "
     "turn, if the Chronicle victory is switched on in the game's setup and your team also has " + CULTURE_RULE +
     ". The victory screen shows every station with your count and that of your best rival.[PARAGRAPH:2][BOLD]Games "
     "with Mastery[\\BOLD][NEWLINE]While the Mastery victory is switched on, no other victory ends the game. The "
     "Chronicle is then recorded as fulfilled when the Long Chronicle is completed, and its Epilogue tells the ending "
     "and grants " + L(REWARD, 'A Possession for All Time') + ", which lasts for the rest of the game."),
    ('CONCEPT_HZ_DK_CHRONICLE_ROAD', 'Destiny - The Road of the Chronicle',
     "[BOLD]The technologies of the road[\\BOLD][NEWLINE][ICON_BULLET]" + L(DTS, 'Deep-Time Semiotics') +
     " (Transhuman): " + L('BUILDING_HZ_MARKER_STONEWORKS', 'Marker Stoneworks') + ", " +
     L('BUILDING_HZ_PLAQUE_ENGRAVERS', "Plaque Engravers' Works") + " (space cities), the World Wonder " +
     L('BUILDING_HZ_LANDSCAPE_OF_THORNS', 'The Landscape of Thorns') + " and the first undertaking, " +
     L('PROJECT_HZ_DK_CATALOGUE', 'The Universal Catalogue') + ".[NEWLINE][ICON_BULLET]" + L(LH, 'Living Heritage') +
     " (Stellar): " + L('BUILDING_HZ_LANGUAGE_NEST', 'Language Nest') + " (any world), " +
     L('BUILDING_HZ_LIVING_TREASURES_ATELIER', 'Atelier of Living Treasures') + " and the World Wonder " +
     L('BUILDING_HZ_HOKULEA', "Hokule'a") + ".[NEWLINE][ICON_BULLET]" + L(MI, 'Millennial Institutions') +
     " (Stellar): " + L('BUILDING_HZ_LONG_BUILD_LODGE', 'Lodge of the Long Build') + " (any world), " +
     L('BUILDING_HZ_PERPETUAL_TRUST', 'Perpetual Trust House') + " (space cities), the World Wonder " +
     L('BUILDING_HZ_HALBERSTADT_ORGAN', 'The Halberstadt Organ') + " and the second undertaking, " +
     L('PROJECT_HZ_DK_COPIES', 'The Copies on Every World') + ".[NEWLINE][ICON_BULLET]" +
     L(AR, 'Ancestral Reconstruction') + " (Stellar): " +
     L('BUILDING_HZ_RECONSTRUCTION_LABORATORY', 'Reconstruction Laboratory') + ", " +
     L('BUILDING_HZ_LINEAGE_ARCHIVE', 'Lineage Archive') + " (space cities), the World Wonder " +
     L('BUILDING_HZ_BOOK_OF_ALL_WHO_LIVED', 'The Book of All Who Lived') + " (space cities), the last undertaking, " +
     L('PROJECT_HZ_DK_DEEP_DEPOSIT', 'The Deep-Future Deposit') + ", and the finale.[PARAGRAPH:2][BOLD]Walking the "
     "road[\\BOLD][NEWLINE][ICON_BULLET]Start early. A thread's capstone is founded on one of its technologies, from "
     "the Bronze Age on, and needs several of the thread's own buildings in your empire. The capstones of the Tale "
     "and the Brush come first, for the Hall of the Ages.[NEWLINE][ICON_BULLET]Keep your wonders. Only the wonders "
     "your team owns count, so a wonder lost in war is lost to the Chronicle. Spread them over the eras - two from "
     "each of nine eras - rather than piling them into the last one.[NEWLINE][ICON_BULLET]The two granted stations "
     "are checked every fifth turn once the Hall of the Ages stands. They sit in your capital; if the capital falls "
     "they are lost, and they are placed again in your new capital while the condition still holds."
     "[NEWLINE][ICON_BULLET]Raise " + CULTURE_RULE + ": the Language Nest, the Atelier of Living Treasures and the "
     "wonders of the road add culture, and the undertakings of the Chronicle raise it in every city."
     "[NEWLINE][ICON_BULLET]The finale needs a city of more than 40 people while it is built, and it cannot be "
     "hurried with gold. The 10,000 Year Clock and the Encyclopedia Galactica are not stations, but the Halberstadt "
     "Organ and the Book of All Who Lived add to them if you own them."),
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


def bcost(e):
    if e['kind'] in ('MARKER', 'REWARD'):
        return -1
    if e['kind'] == 'FINALE':
        return FINALE_COST
    return cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L_ = [('Type', t)]
    if k in ('WW', 'FINALE'):
        L_.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    if e.get('station'):
        L_.append(victory())
    L_.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L_ += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
           ('Strategy', 'TXT_KEY_' + t + '_STRATEGY')]
    if e.get('help'):
        L_.append(('Help', 'TXT_KEY_' + t + '_HELP'))
    L_ += [('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k in ('NW', 'WW', 'FINALE'):
        L_.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L_.append(('fVisibilityPriority', 1))
    if e.get('tech'):
        L_.append(('PrereqTech', e['tech']))
    L_ += e.get('gates', [])
    L_.append(('iCost', bcost(e)))
    if e.get('sizes'):
        s = e['sizes']
        L_ += [('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]), ('iCostMaterialsModifier', s[2]),
               ('iCostComplexityModifier', s[3])]
    if e.get('hurry'):
        L_.append(('iHurryCostModifier', e['hurry']))
    L_ += e['eff']
    if e.get('gp'):
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    space = any(c != 'MAPCATEGORY_EARTH' for c in e['cats'])
    L_.append(('iAsset', e.get('asset', {'WW': 20 if space else 10, 'NW': 6, 'REG': 4, 'FINALE': 20,
                                         'MARKER': 5, 'REWARD': 5}[k])))
    L_.append(('Flavors', flavors(e['flav'])))
    if k in ('WW', 'FINALE'):
        L_.append(('iConquestProb', e.get('conquest', 100)))
    elif k in ('NW', 'MARKER', 'REWARD'):
        L_.append(('bNeverCapture', 1))
    else:
        L_.append(('iConquestProb', 66 if space else 75))
    if e.get('nuke') or k in ('MARKER', 'REWARD'):
        L_.append(('bNukeImmune', 1))
    if e.get('props'):
        L_.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<!-- %s: %s -->' % (e['name'], e['summary'])]
    out.append('\t\t<BuildingInfo>')
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def project_xml(p):
    t = 'PROJECT_' + p['key']
    L_ = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH_ORBIT]), ('TechPrereq', p['tech']),
          ('iMaxTeamInstances', 1), ('iCost', cost(p['tech'], 'PROJECT'))]
    if p['prereq']:
        L_.append(('PrereqProjects', ('raw', [('PrereqProject', [('ProjectType', 'PROJECT_' + p['prereq']),
                                                                 ('iNeeded', 1)])])))
    L_ += p['eff']
    L_ += [('MovieDefineTag', 'ART_DEF_MOVIE_' + p['key']),
           ('Button', 'Art/Interface/Buttons/Horizons/%s.dds' % proj_art(p))]
    out = ['\t\t<!-- %s: %s -->' % (p['name'], p['summary']), '\t\t<ProjectInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ProjectInfo>')
    return out


def proj_art(p):
    return 'hz_proj_' + p['key'][len('HZ_'):].lower()


BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'


def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def ev_art(t):
    return 'hz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def emit_trigger(t):
    L_ = ['\t\t<EventTriggerInfo>', tagline(3, 'Type', ttype(t)),
          '\t\t\t<WorldNewsTexts>', tagline(4, 'Text', k_news(t)), '\t\t\t</WorldNewsTexts>',
          '\t\t\t<TriggerTexts>', '\t\t\t\t<TriggerText>', tagline(5, 'Text', k_text(t)), tagline(5, 'Era', 'NONE'),
          '\t\t\t\t</TriggerText>', '\t\t\t</TriggerTexts>',
          tagline(3, 'EventArt', 'Art/Event_Images/Horizons/%s.dds' % ev_art(t)),
          tagline(3, 'iPercentGamesActive', 100), tagline(3, 'iWeight', -1),
          '\t\t\t<BuildingsRequired>', tagline(4, 'Building', t['building']), '\t\t\t</BuildingsRequired>',
          tagline(3, 'iNumBuildings', 1), '\t\t\t<Events>']
    L_ += [tagline(4, 'Event', etype(t, i + 1)) for i in range(len(t['events']))]
    L_ += ['\t\t\t</Events>', tagline(3, 'bPickCity', 1), tagline(3, 'bShowPlot', 0), '\t\t</EventTriggerInfo>']
    return L_


def emit_event(t, i, e):
    L_ = ['\t\t<EventInfo>', tagline(3, 'Type', etype(t, i)), tagline(3, 'Description', k_desc(t, i)),
          tagline(3, 'bPickCity', 1)]
    if e.get('unit'):
        L_ += [tagline(3, 'FreeUnit', e['unit'][0]), tagline(3, 'iNumFreeUnits', e['unit'][1])]
    if e.get('build'):
        L_ += [tagline(3, 'Building', e['build']), tagline(3, 'iBuildingChange', 1)]
    if e.get('bxc'):
        b, c, n = e['bxc']
        L_ += ['\t\t\t<BuildingExtraCommerces>', '\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'Building', b),
               tagline(5, 'CommerceType', c), tagline(5, 'iExtraCommerce', n), '\t\t\t\t</BuildingExtraCommerce>',
               '\t\t\t</BuildingExtraCommerces>']
    if e.get('happyturns'):
        L_.append(tagline(3, 'iHappyTurns', e['happyturns']))
    if e.get('spec'):
        L_ += ['\t\t\t<FreeSpecialistCounts>', '\t\t\t\t<FreeSpecialistCount>', tagline(5, 'SpecialistType', e['spec'][0]),
               tagline(5, 'iFreeSpecialistCount', e['spec'][1]), '\t\t\t\t</FreeSpecialistCount>',
               '\t\t\t</FreeSpecialistCounts>']
    L_ += [tagline(3, 'Button', BUTTON), tagline(3, 'iAIValue', 1), '\t\t</EventInfo>']
    return L_


def b_art(e):
    return 'hz_' + e['key'][len('HZ_'):].lower()


def text_entries():
    """(key, English, kind) for every text of the batch."""
    out = []
    for t in sorted(PLAN_DK, key=lambda x: float(PLAN_DK[x]['x_new'])):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_DK[t]['name'], 'name'), (base + '_PEDIA', pedia, 'tech_pedia'),
                (base + '_QUOTE', quote, 'quote'), (base + '_STRATEGY', strat, 'strategy')]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        space_only = all(c != 'MAPCATEGORY_EARTH' for c in e['cats'])
        out += [(t, e['name'], 'name'), (t + '_PEDIA', e['pedia'], 'space_pedia' if space_only else 'pedia'),
                (t + '_STRATEGY', e['strategy'], 'strategy')]
        if e.get('help'):
            out.append((t + '_HELP', e['help'], 'help'))
    for p in PROJECTS:
        t = 'TXT_KEY_PROJECT_' + p['key']
        out += [(t, p['name'], 'name'), (t + '_PEDIA', p['pedia'], 'pedia')]
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news'))
        out.append((k_text(t), t['text'], 'epilogue' if t['name'] == 'DK_EPILOGUE' else 'body'))
        for i, e in enumerate(t['events']):
            out.append((k_desc(t, i + 1), e['desc'], 'button'))
    for ctype, title, body in CONCEPTS:
        out += [('TXT_KEY_' + ctype, title, 'name'), ('TXT_KEY_' + ctype + '_PEDIA', body, 'concept')]
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def words(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,-]*", re.sub(r'%s\d+_[a-z_]+', 'X', s)))


LIMITS = {'tech_pedia': (120, 200), 'pedia': (90, 160), 'space_pedia': (60, 110), 'body': (55, 100),
          'epilogue': (150, 260), 'button': (3, 14), 'news': (8, 30), 'strategy': (10, 55), 'help': (20, 90),
          'concept': (150, 450)}


def selfcheck():
    bad = []
    keys = set()
    for k, v, kind in text_entries():
        if k in keys:
            bad.append('%s: duplicate key' % k)
        keys.add(k)
        if any(ord(ch) > 127 for ch in v) or any(ch in v for ch in '<>&') or re.search(r'%(?!s[12]_)', v):
            bad.append('%s: forbidden character' % k)
        if '--' in v:
            bad.append('%s: long dash' % k)
        lim = LIMITS.get(kind)
        n = words(v)
        if lim and not lim[0] <= n <= lim[1]:
            bad.append('%s: %d words, want %d-%d' % (k, n, lim[0], lim[1]))
        if kind == 'quote' and (len(v) > 220 or not re.match(r'^".+" - [A-Z]', v)):
            bad.append('%s: quote format or length %d' % (k, len(v)))
    missing = [t for t in PLAN_DK if t not in TECHS] + [t for t in TECHS if t not in PLAN_DK]
    if missing:
        bad.append('techs not matching the plan: %s' % missing)
    for t in TRIGGERS:
        e0 = t['events'][0]          # choice 1: always applicable - no cost, no culture, no unit, only festival turns
        if not e0.get('happyturns') or any(e0.get(x) for x in ('unit', 'spec', 'bxc', 'gold', 'culture')):
            bad.append('%s: choice 1 is not the plainly free one' % t['name'])
        for e in t['events']:
            if e.get('bxc') and e['bxc'][0] != t['building']:
                bad.append('%s: bxc names another building' % t['name'])
    if bad:
        print('\n'.join(bad))
        sys.exit('gen_dk: self-check FAILED (%d)' % len(bad))


def main():
    selfcheck()
    gen = 'Generated by HorizonsDev/staging/DK/_work/gen_dk.py - edit there.'
    mods = os.path.join(DK, 'Modules', 'Horizons')
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW', 'MARKER', 'FINALE', 'REWARD'))
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch DK (round 8 "Crescendo"): the Chronicle, the memory of humankind kept for deep '
          'time - the four stations of VICTORY_HZ_CHRONICLE (Hall of the Ages, two markers granted by HzCrescendo.py, '
          'the finale), %d ordinary buildings, %d World Wonders and the Epilogue reward. No VictoryPrereq anywhere. '
          '%s -->' % (n['REG'], n['WW'], gen),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        bx += building_xml(e)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(mods, 'Horizons_DK_CIV4BuildingInfos.xml'), bx)

    px = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch DK (round 8 "Crescendo"): the megaproject chain of the Chronicle - three team '
          'projects, each requiring the one before. No victory thresholds. %s -->' % gen,
          '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<ProjectInfos>']
    for p in PROJECTS:
        px += project_xml(p)
    px += ['\t</ProjectInfos>', '</Civ4ProjectInfo>']
    write(os.path.join(mods, 'Horizons_DK_CIV4ProjectInfo.xml'), px)

    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch DK (round 8 "Crescendo"): the chronicle events of the Chronicle (one-time '
            'milestones, iWeight -1, fire when the building exists, not paced) and its Epilogue. Pure XML. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch DK (round 8 "Crescendo"): the choices of the chronicle events and the Epilogue. '
           'Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventInfos>']
    for t in TRIGGERS:
        trig += emit_trigger(t)
        for i, e in enumerate(t['events']):
            evs += emit_event(t, i + 1, e)
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    write(os.path.join(mods, 'Horizons_DK_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(mods, 'Horizons_DK_CIV4EventInfos.xml'), evs)

    cx = ['<?xml version="1.0"?>',
          '<!-- Horizons module, batch DK (round 8 "Crescendo"): two Civilopedia concept pages on the Chronicle. %s -->' % gen,
          '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<NewConceptInfos>']
    for ctype, title, body in CONCEPTS:
        cx += ['\t\t<NewConceptInfo>', tagline(3, 'Type', ctype), tagline(3, 'Description', 'TXT_KEY_' + ctype),
               tagline(3, 'Civilopedia', 'TXT_KEY_' + ctype + '_PEDIA'), '\t\t</NewConceptInfo>']
    cx += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>']
    write(os.path.join(mods, 'Horizons_DK_CIV4NewConceptInfos.xml'), cx)

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v, kind in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>']
    write(os.path.join(DK, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DK_CIV4GameText.xml'), txt)

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_DK, key=lambda x: float(PLAN_DK[x]['x_new'])):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(DK, 'techs_DK.tsv'), rows)

    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_DK, key=lambda x: float(PLAN_DK[x]['x_new'])):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_DK[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    labels = {'NW': 'National Wonder', 'WW': 'World Wonder', 'FINALE': 'World Wonder (the finale of the Chronicle)'}
    for e in SPEC:
        i = b_art(e)
        what = {'MARKER': ' (granted station of the Chronicle)', 'REWARD': ' (granted by the Epilogue)'}.get(e['kind'], '')
        art.append('\t'.join((i, 'icon', e['name'] + what,
                              e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] in labels:
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % labels[e['kind']])))
    for p in PROJECTS:
        art.append('\t'.join((proj_art(p), 'icon', p['name'] + ' (project)',
                              p['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((proj_art(p), 'splash', p['name'] + ' (project)', p['splash'] + ' Project splash; no readable text.')))
    for t in TRIGGERS:
        title, subject, pal = t['art']
        art.append('\t'.join((ev_art(t), 'event', title, '%s %s Event picture, no text; used by %s.' % (subject, pal, ttype(t)))))
    write(os.path.join(DK, 'art_DK.tsv'), art)

    print('gen_dk: %d buildings (%s), %d projects, %d triggers, %d events, %d concepts, %d text entries, %d art rows; '
          'victory culture rule: %s'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(PROJECTS), len(TRIGGERS),
             sum(len(t['events']) for t in TRIGGERS), len(CONCEPTS), len(text_entries()), len(art) - 1, CULTURE_RULE))
    if '--table' in sys.argv:
        print('\n| name | class | technology | cost | effect |\n|---|---|---|---|---|')
        for e in SPEC:
            print('| %s | %s | %s | %s | %s |' % (e['name'], e['kind'], (e.get('tech') or '-').replace('TECH_HZ_', ''),
                                                  bcost(e), e['summary']))
        for p in PROJECTS:
            print('| %s | project | %s | %d | %s |' % (p['name'], p['tech'].replace('TECH_HZ_', ''),
                                                        cost(p['tech'], 'PROJECT'), p['summary']))


if __name__ == '__main__':
    main()
