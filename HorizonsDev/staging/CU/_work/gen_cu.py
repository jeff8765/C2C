# -*- coding: ascii -*-
"""Generator for Horizons batch CU (round 8 "Crescendo"): the thread "the Bell" - public safety and disaster.

    python gen_cu.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CU_CIV4BuildingInfos.xml     10 ordinary buildings, 5 World Wonders, 2 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_CU_CIV4GameText.xml   buildings + the four texts of the 8 technologies
  techs_CU.tsv, art_CU.tsv, rehome_CU.tsv, gp_names_CU.tsv, hints_CU.json
Edit here and re-run; never hand-edit the generated files. notes_CU.md is written by hand.

Switches (guide 3 items 2 and 4):
  USE_PREPAREDNESS  Preparedness sources (batch YP's PROPERTY_HZ_PREPAREDNESS); off = no source and no strategy line
  USE_TRADITION     the capstone's FreePromoTypes block (batch NT's PROMOTION_HZ_TRADITION_BELL)
"""
import io, json, os, sys

USE_PREPAREDNESS = True
USE_TRADITION = True
# test hook only (verify both states): CU_SWITCHES=00 / 01 / 10 / 11 overrides the two lines above for one run
if os.environ.get('CU_SWITCHES') in ('00', '01', '10', '11'):
    USE_PREPAREDNESS, USE_TRADITION = (os.environ['CU_SWITCHES'][0] == '1', os.environ['CU_SWITCHES'][1] == '1')

HERE = os.path.dirname(os.path.abspath(__file__))
CU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CU))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
# space cities of every kind except the Jovian category (its cities also carry SOLAR_SYSTEM; ROUND3_GUIDE)
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
         'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
PREP = 'PROPERTY_HZ_PREPAREDNESS'
WARDEN = 'SPECIALIST_HZ_WARDEN'
TRADITION = 'PROMOTION_HZ_TRADITION_BELL'
PREP_LINE = " It raises the city's Preparedness."


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CU' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CU = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6 (space buildings too)."""
    return COST_BASE[int(PLAN_CU[tech]['cost_col'])] * MULT[kind]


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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def pop_gate(n):
    # reviewer r8-rev-threads-3: one-time 'needs n citizens to BUILD it' (the TH / TB form); iPrereqPopulation is
    # a continuous gate that switches a feeding / healing wonder off when the city shrinks (REVIEW_R7 finding 9)
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n - 1)])])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def statprops(pairs):                         # static <Properties> / <PropertiesAllCities> entries
    return ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', v)]) for p, v in pairs])


def sources(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


def wardens(n):
    return [('SpecialistCounts', specialists([(WARDEN, n)]))]


FR, QU, BC, SR, CD, SW, XR, RF = ('TECH_HZ_FAMINE_RELIEF', 'TECH_HZ_QUARANTINE', 'TECH_HZ_BUILDING_CODES',
                                  'TECH_HZ_SEA_RESCUE', 'TECH_HZ_CIVIL_DEFENSE', 'TECH_HZ_SPACE_WEATHER_FORECASTING',
                                  'TECH_HZ_EXISTENTIAL_RISK_STUDIES', 'TECH_HZ_CIVILIZATIONAL_REFUGES')
HARBORS = ['BUILDING_HARBOR', 'BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT',
           'BUILDING_OCEAN_ADMINISTRATION']
FLOOD_DEFENCES = ['BUILDING_LEVEE', 'BUILDING_SEAWALLS', 'BUILDING_ADVANCED_FLOODWALL', 'BUILDING_RIVER_ADMINISTRATION',
                  'BUILDING_OCEAN_ADMINISTRATION']   # reviewer: the Advanced Floodwall obsoletes into it

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[FR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_GOLD:2', 'iHealth:1',
    'Mencius, Book I Part I, chapter 3 (King Hui of Liang), trans. James Legge, The Chinese Classics vol. 2 '
    '(Wikisource, The_Works_of_Mencius/chapter01)',
    "Every farming people knew the bad year, and some states learned to prepare for it. In the state of Wei, in the "
    "late fifth century BC, the minister Li Kui made the government buy grain for its granaries when harvests were "
    "good, to steady prices and to have food when the crops failed. Under the Han dynasty the first ever-normal "
    "granary was built in 54 BC: officials bought grain when it was plentiful and sold it in lean years, so that prices "
    "stayed level and the poor did not starve. Rome took another road. In 123 BC the popular assembly approved the "
    "grain law of Gaius Gracchus, which let citizens buy a monthly ration below the market price, and Augustus later "
    "took personal charge of the free grain of the city, brought by ship from Egypt and Africa. Money to buy grain and "
    "Canal Systems to carry it made such reserves possible. The common store was the first insurance against "
    "disaster, and the habit of pooling resources against misfortune runs on into the Guilds.",
    '"There are people dying from famine on the roads, and you do not issue the stores of your granaries for them." '
    '- Mencius',
    "Famine Relief brings the Ever-Normal Granary, which keeps food in store and the city healthy, and the Horrea "
    "Galbae, the great grain warehouses of Rome; it leads on to Guilds.",
    'A plump sack of grain tied with a cord, a few golden ears of wheat and millet spilling from its mouth, standing on '
    'a stone step. Straw gold, burlap brown and a touch of red cord.')
TECHS[QU] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_GOLD:3', '',
    'Title of the ordinance of the Great Council of Ragusa, 27 July 1377 (Liber viridis): "Veniens de locis '
    'pestiferis non intret Ragusinum vel districtum" - Latin as given by G. Ravancic, Radovi Zavod za hrvatsku '
    'povijest 53 (2021), p. 82; English rendering of the title by the batch author',
    "When the Black Death returned again and again after 1348, the trading cities of the Adriatic could not simply "
    "close their gates: they lived by ships and caravans. In 1377 Ragusa, today's Dubrovnik, ordered a "
    "month of isolation for travellers from places struck by plague. The rule came "
    "from observation, not from medical theory, and it worked well enough that Ragusa kept it. Venice issued similar orders "
    "in 1403 and in 1423 built a permanent plague hospital on the island of Santa Maria di Nazareth, whose name, worn "
    "down to lazzaretto, became the word for such places. In 1448 the Venetian Senate lengthened the wait to forty "
    "days, quaranta giorni, which gave quarantine its name, and health offices spread from port to port. Isolation "
    "let the harbours stay open: the long-distance trade of Mercantilism was carried on behind it.",
    '"Whoever comes from places of plague shall not enter Ragusa or its district." - Great Council of Ragusa, 1377',
    "Quarantine brings the Lazaretto, which keeps a port open and its people healthier, and the Lazareti of Dubrovnik "
    "for the caravan trade; it leads on to Mercantilism.",
    'A small sailing ship riding at anchor with a yellow quarantine flag at its masthead. Sea blue, weathered brown '
    'and bright yellow.')
TECHS[BC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3', '',
    'Code of Hammurabi, law 229, trans. L. W. King (Avalon Project, Yale Law School, avalon.law.yale.edu/ancient/'
    'hamcode.asp)',
    "The oldest building law known stands in the code of the Babylonian king Hammurabi, of the eighteenth century BC: "
    "a builder whose house fell and killed its owner was to be put to death. Modern codes were born from fire. After "
    "the Great Fire of London in September 1666, the Rebuilding Act of February 1667 set the widths of streets and "
    "the heights of houses and called for brick and stone in place of timber. The London Building Act of 1774 sorted "
    "houses into rates, each with its own rules for walls and foundations, banned most outside woodwork and charged "
    "surveyors with inspecting new work; from 1844 they were called district surveyors. New York's tenement laws of "
    "1867, 1879 and 1901 demanded fire escapes, windows open to the air in every room and courtyards, and Baltimore "
    "adopted a new code after its great fire of 1904. Firefighting had learned to fight fires; codes, inspectors and "
    "fireproof construction prevented them, and prepared the way for Fire Suppression.",
    '"If a builder build a house for some one, and does not construct it properly, and the house which he built fall '
    'in and kill its owner, then that builder shall be put to death." - Code of Hammurabi',
    "Building Codes brings the District Surveyor's Office and the Fire Alarm Telegraph, which make cities harder to "
    "burn, and the Monument to the Great Fire of London; it leads on to Fire Suppression.",
    'A rolled architectural plan tied with a red ribbon and stamped with a round official seal, a brick resting on it. '
    'Paper cream, brick red and ink blue.')
TECHS[SR] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_MILITARY:2;FLAVOR_GOLD:2', '',
    'Jack Phillips, chief wireless operator of RMS Titanic, reply to Harold Cottam of the Carpathia, 15 April 1912 '
    '(as given in en.wikipedia.org/wiki/Harold_Cottam, from Cottam\'s account)',
    "Shipwreck on a stormy coast was long left to luck and to the courage of fishermen. On 30 January 1790 a boat "
    "built at South Shields by Henry Greathead, with a curved keel and room for twenty people, made its first trial, "
    "and he went on to build thirty-one lifeboats. In 1824 William Hillary, who lived on the Isle of Man, founded the "
    "National Institution for the Preservation of Life from Shipwreck, renamed the Royal National Lifeboat "
    "Institution in 1854 and crewed to this day mostly by volunteers. The United States organised its coastal "
    "stations as the Life-Saving Service in 1878. Radio then gave ships a voice: the Berlin convention of 1906 adopted "
    "SOS, the Titanic called for help with both CQD and SOS in April 1912, and the first Safety of Life at Sea "
    "convention of 1914 prescribed lifeboats and continuous radio watches, though the war kept it from coming into "
    "force. In 1915 the Life-Saving Service and the Revenue Cutter Service were merged to form the Coast Guard of "
    "the United States.",
    '"Come at once. We have struck a berg. It\'s a CQD, old man." - Jack Phillips, wireless operator of the Titanic, 1912',
    "Sea Rescue brings the Lifeboat Station to your coasts and the Royal National Lifeboat Institution; it leads on to "
    "the Coast Guard.",
    'An orange cork lifebuoy ring with a white rope looped around it, a few drops of sea spray flying. Bright orange, '
    'white and storm grey.')
TECHS[CD] = (
    'ADVISOR_MILITARY', 'FLAVOR_GROWTH:4;FLAVOR_MILITARY:3', '',
    'Stanley Baldwin, House of Commons, 10 November 1932 (as given in en.wikipedia.org/wiki/'
    'The_bomber_will_always_get_through)',
    "The bombing of towns in the First World War showed that the next war would be fought over homes as well as "
    "fronts. In 1924 a British committee began to study how the civil population could be protected, and the Air Raid "
    "Precautions Act of December 1937 obliged every local authority to build its own service. In the course of the "
    "war about 1.4 million air raid wardens, most of them part-time volunteers, enforced the blackout, reported where "
    "bombs fell and led people to shelters, while control centres sounded the sirens; from 1941 the service was "
    "called Civil Defence. The atomic bomb made the task far larger. Britain raised the Civil Defence Corps in 1949, "
    "and in the United States President Truman created the Federal Civil Defense Administration in December 1950, "
    "which in its early years planned above all to evacuate the cities. The American highway law of 1956 named the "
    "new roads the National System of Interstate and Defense Highways. Warning the public of attack from the air led "
    "on to Integrated Air Defense.",
    '"I think it is well also for the man in the street to realise that there is no power on earth that can protect '
    'him from being bombed. Whatever people may tell him, the bomber will always get through." - Stanley Baldwin',
    "Civil Defense brings the Wardens' Post, the Delta Works and the Emergency Planning College that crowns the Bell; "
    "it leads on to Integrated Air Defense.",
    'A steel air raid siren on a short pole, its round horn mouth facing the viewer, sound rings spreading out from '
    'it. Steel grey, signal yellow and night blue.')
TECHS[SW] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'Richard C. Carrington, "Description of a Singular Appearance seen in the Sun on September 1, 1859", Monthly '
    'Notices of the Royal Astronomical Society 20 (1859) 13-15 (transcription at pwg.gsfc.nasa.gov/Education/'
    'whcarr.html)',
    "On 1 September 1859 the astronomers Richard Carrington and Richard Hodgson each saw patches of brilliant white "
    "light flare up within a group of sunspots. Within a day a great magnetic storm struck the Earth: aurorae were "
    "seen as far south as Cuba and Hawaii, telegraph lines across Europe and North America failed and gave their "
    "operators shocks, and some lines worked on the current of the storm alone. A century later the danger had grown "
    "with the wires. In early August 1972, between the flights of Apollo 16 and Apollo 17, a burst of solar particles "
    "struck that could have given astronauts walking on the Moon a lethal dose, and on 13 March 1989 a storm shut down "
    "the grid of Hydro-Quebec for nine hours. Forecasters now watch the Sun from space: SOHO since 1995, and DSCOVR, "
    "launched in February 2015 to the point between Sun and Earth, warns of a surge 15 to 60 minutes ahead; Europe's "
    "Vigil is planned to watch from the side. Warnings let crews and grids take cover, and Electromagnetic Field "
    "Shielding builds that cover into ships and habitats.",
    '"...being somewhat flurried by the surprise, I hastily ran to call some one to witness the exhibition with me." '
    '- Richard Carrington, 1859',
    "Space Weather Forecasting brings the Flare Watch Station to your space cities; it leads on to Electromagnetic "
    "Field Shielding.",
    'A blazing orange Sun with one bright loop of flare arching from its edge, and a small white warning triangle in '
    'front. Fiery orange, gold and black.')
TECHS[XR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_GROWTH:2', '',
    'Russell-Einstein Manifesto, London, 9 July 1955, closing paragraph (Pugwash Conferences, pugwash.org/1955/07/09/'
    'statement-manifesto)',
    "From June 1947 the Bulletin of the Atomic Scientists, published in Chicago by scientists who had worked on the "
    "Manhattan Project, showed on its cover a clock set at seven minutes to midnight, and in 1955 Bertrand Russell, "
    "Albert Einstein and nine others warned that nuclear war put the whole human race at risk. Existential risk "
    "studies turned such warnings into a field of research. In 2002 the philosopher Nick Bostrom gave it its name, "
    "for risks that would end humanity or permanently cripple its future. Research centres followed: the Future "
    "of Humanity Institute at Oxford in 2005, the Centre for the Study of Existential Risk at Cambridge in 2012 and "
    "the Future of Life Institute in 2014. They compare dangers that are rare but final: nuclear war, pandemics and "
    "engineered organisms, extreme climate change, impacts from space and technologies not yet built. Among its chief "
    "concerns is a machine intelligence whose "
    "aims differ from ours, and its work on aligning such systems comes before Synthetic Sentience.",
    '"If you can do so, the way lies open to a new Paradise; if you cannot, there lies before you the risk of '
    'universal death." - Bertrand Russell and Albert Einstein, 1955',
    "Existential Risk Studies brings the Local Resilience Forum and the Doomsday Clock; it leads on to Synthetic "
    "Sentience.",
    'A clock face showing a few minutes to midnight, its minute hand bright red, the top quarter of the dial lit '
    'against a dark ground. Black, white and alarm red.')
TECHS[RF] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3', '',
    'Carl Sagan, Pale Blue Dot: A Vision of the Human Future in Space (1994), p. 371 (as given by en.wikiquote.org, '
    'Carl Sagan)',
    "A refuge is meant not to save everyone but to make sure that someone is left to start again. The idea grew from "
    "the shelters of the nuclear age and from the gene banks of the twentieth century. On 26 February 2008 the "
    "Svalbard Global Seed Vault opened 130 metres inside a sandstone mountain on Spitsbergen, kept at minus 18 "
    "degrees and built to hold 4.5 million seed samples as a backup for the world's gene banks; in 2015 a research "
    "centre cut off by the war in Syria made the first withdrawal to rebuild its collections. Writers on global "
    "catastrophe proposed going further, to self-sufficient, remote and permanently occupied settlements, and argued "
    "that a refuge housing as few as a hundred people would significantly improve the chances of human survival. "
    "Sealed against disease, fallout or a darkened sky, stocked with seeds, tools and records, and fed by the closed "
    "farming of Vertical Farming, a refuge on Earth rehearses the strongest refuge of all, a settlement on another "
    "world: the reasoning runs on into Deep Space Colonies.",
    '"...every surviving civilization is obliged to become spacefaring - not because of exploratory or romantic '
    'zeal, but for the most practical reason imaginable: staying alive." - Carl Sagan',
    "Civilizational Refuges brings the Deep Refuge to Earth and the Refuge Biome to your space cities; it leads on to "
    "Deep Space Colonies.",
    'A heavy round vault door set into grey rock, half open, a green seedling growing in the warm light from inside. '
    'Granite grey, steel and leaf green.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity;
# prep = Preparedness source per turn (2 / 5 / 10) or 0; space = space-city building; extrapolated = imagined future
SPEC = []


def B(**k):
    k.setdefault('prep', 0)
    k.setdefault('space', False)
    k.setdefault('extrapolated', False)
    k.setdefault('props', [])
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


# ------------------------------------------------------------------ Famine Relief (Classical, cost column 40)
B(key='HZ_EVER_NORMAL_GRANARY', kind='REG', name='Ever-Normal Granary', tech=FR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_GRANARY', 'BUILDING_MODERN_GRANARY']))],
  eff=[('iFoodKept', 10), ('iHealth', 1)], prep=2, flav=[('GROWTH', 5)],
  summary='+10 percent food kept, +1 health, Preparedness 2; needs a Granary or Modern Granary',
  pedia="The ever-normal granary was the Chinese state's answer to the swing between glut and famine. Officials "
        "bought grain when harvests were good and prices low, stored it, and sold it when harvests failed and prices "
        "rose, so that the market stayed level, as the name promised. Li Kui's Law of Equalising Purchases in the "
        "state of Wei had pointed the way in the fifth century BC; the first true ever-normal granary was built in "
        "54 BC, and dynasty after dynasty revived the system. Under the Qing a nationwide network of state granaries "
        "held between 2.2 and 3.3 million tonnes of grain, until the Taiping Rebellion of the 1850s destroyed it. In "
        "the twentieth century the American agriculture secretary Henry A. Wallace borrowed the name, which he had met "
        "in a study of Confucian economics, and the Agricultural Adjustment Act of 1938 put his ever-normal granary "
        "plan into law.",
  strategy="A granary that buys in good years and sells in bad ones keeps more food in store when the city grows and "
           "keeps its people healthy. It needs a Granary.",
  icon='A row of round thatched clay granary bins on a low stone platform, a bronze steelyard balance hanging in '
       'front with a sack of grain on its hook. Straw yellow, earth brown and bronze.',
  splash=None)

B(key='HZ_HORREA_GALBAE', kind='WW', name='Horrea Galbae', tech=FR, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 1), gates=[('ConstructCondition', pop_gate(6)),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_EVER_NORMAL_GRANARY']))],
  eff=[('iFoodKept', 25), ('iHealth', 2), ('CommerceChanges', commerce(3, 0, 2))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_EVER_NORMAL_GRANARY', 1)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 5), ('GOLD', 3)], nuke=True,
  summary='+25 percent food kept, +2 health, +3 gold, +2 culture (doubles), +1 happy in every city with an '
          'Ever-Normal Granary, Great Merchant points; needs pop 6 and an Ever-Normal Granary',
  pedia="The Horrea Galbae were among the largest warehouses of ancient Rome, on the plain south of the Aventine between "
        "the Tiber and the mound now called Monte Testaccio. They were probably built in the late Republic on an "
        "estate of the noble family of the Sulpicii Galbae, behind the tomb of one of them, and took the name Galbae "
        "in the reign of the emperor Galba. Three long courtyards, each surrounded by colonnades of storerooms, held "
        "some 140 rooms on the ground floor alone, over about 21,000 square metres. Here the state kept the grain of "
        "the annona, the public supply that fed some 200,000 citizens under Augustus, beside olive oil, wine, other "
        "food, clothing and even marble. Oil from southern Spain was probably decanted here, and the empty amphorae "
        "were thrown onto the neighbouring mound, which grew from them into a hill.",
  strategy="Rome's great storehouse keeps grain in this city through lean seasons, earns gold and Great Merchants, "
           "and makes every city with an Ever-Normal Granary happier. It needs an Ever-Normal Granary.",
  icon='A long arcaded Roman warehouse front of red brick with a row of dark doorways and grain sacks stacked at one '
       'door. Brick red, travertine cream and shadow brown.',
  splash='Rome in the first century AD: the long brick courtyards of the Horrea Galbae seen from above, their '
         'colonnades of storerooms busy with porters carrying grain sacks and amphorae from carts and river barges, '
         'clerks with wax tablets counting loads, the Tiber with moored barges on one side and the growing mound of '
         'broken amphorae of Monte Testaccio behind. Warm afternoon light; brick red, travertine, olive green and '
         'river blue.')

# ------------------------------------------------------------------ Quarantine (Medieval, cost column 49)
B(key='HZ_LAZARETTO', kind='REG', name='Lazaretto', tech=QU, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bWater', 1), ('PrereqOrBuildings', blist(HARBORS))],
  eff=[('CommerceChanges', commerce(-1)), ('iTradeRouteModifier', 5)], props=[('DISEASE', -10)],
  flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='-10 disease per turn, +5 percent trade route yield, -1 gold; coastal, needs a harbor',
  pedia="A lazaretto was a quarantine station for ships, crews, travellers and goods. Venice built the first "
        "permanent one in 1423 on the island of Santa Maria di Nazareth, and the word, probably shaped also by the "
        "name of Saint Lazarus, patron of lepers, passed into every language of the Mediterranean. Ragusa had "
        "ordered a month of isolation for arrivals from plague areas in 1377 and in 1429 decided to build an "
        "isolation house on the islet of Supetar. A lazaretto kept the sick apart from those who were merely "
        "suspected, held goods in its warehouses, fumigated letters, and released travellers only after a fixed "
        "number of days. Malta built a wooden lazaretto on Manoel Island in 1592, and Philadelphia built one in 1799 "
        "after the yellow fever of 1793. A port with a good lazaretto could go on trading while plague raged "
        "elsewhere.",
  strategy="A quarantine station keeps disease out of this port while the ships keep coming, so its trade routes earn "
           "a little more. It needs a coast and a harbor.",
  icon='A low walled quarantine compound on a small island, a jetty with a moored boat and a yellow flag on a pole. '
       'Stone white, sea blue and flag yellow.',
  splash=None)

B(key='HZ_LAZARETI_DUBROVNIK', kind='WW', name='Lazareti of Dubrovnik', tech=QU, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', pop_gate(5)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LAZARETTO']))],
  eff=[('iTradeRoutes', 1), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LAZARETTO', (2,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('DISEASE', -15), ('TOURISM', 2)], flav=[('GOLD', 5), ('GROWTH', 3)], nuke=True,
  summary='+1 trade route, every Lazaretto +2 gold, -15 disease, Great Merchant points; needs pop 5 and a Lazaretto',
  pedia="Ragusa, the merchant republic now called Dubrovnik, invented quarantine in 1377 and spent three centuries "
        "perfecting it. Its isolation houses moved from the islet of Supetar (1429) to a hospital outside the walls "
        "(1466) and to the island of Lokrum (1534). By then plague had grown rarer in Europe but still raged in the "
        "Ottoman lands, Ragusa's chief trading partner, whose caravans arrived on the road from Constantinople. In "
        "1590 the republic decided to build a lazaretto for that trade outside its eastern gate at Ploce; the design "
        "was fixed in 1627 and building went on into the 1640s, paid for by the customs duties on the goods it would "
        "hold. Five long halls with warehouses on each side and small lodgings around an upper courtyard, all within "
        "a wall, let merchants and their bales wait out the quarantine beside the city that needed them. It is the "
        "best preserved of the city's lazarettos.",
  strategy="The caravan lazaretto brings this city an extra trade route, makes every Lazaretto you own earn gold and "
           "trains Great Merchants. It needs a Lazaretto.",
  icon='A row of long stone halls with low tiled roofs stepping down to the sea beside a city wall, a caravan of mules '
       'at the gate. Limestone white, terracotta and Adriatic blue.',
  splash='Dubrovnik in the seventeenth century: outside the eastern gate of the walled city, the five long stone '
         'halls of the lazaretto at Ploce step down toward the sea, their courtyards full of bales of wool and hides '
         'being aired, a mule caravan from the Balkan hills waiting at the outer wall while a health officer in a '
         'dark cloak checks papers. Galleys lie in the old harbour beyond. Bright Adriatic light; white limestone, '
         'terracotta roofs, deep blue sea.')

# ------------------------------------------------------------------ Building Codes (Industrial, cost column 70)
B(key='HZ_DISTRICT_SURVEYORS_OFFICE', kind='REG', name="District Surveyor's Office", tech=BC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(-2))] + wardens(1) + [('Properties', statprops([('FLAMMABILITY', -20)]))],
  prep=5, flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='flammability -20, 1 Civil Warden slot, -2 gold, Preparedness 5',
  pedia="The London Building Act of 1774, drafted by the architects Robert Taylor and George Dance the Younger, sorted "
        "new houses into rates by size and value and laid down for each the strength of its walls and foundations. "
        "It largely banned outside woodwork, which had carried fire from house to house, and made every parish keep "
        "fire engines, water and ladders. To see the rules obeyed, the Act gave surveyors the duty to inspect new "
        "work under oath; from 1844 they bore the title of district surveyor, and records of their returns survive "
        "from 1774. Every growing city came to need such an office, where plans were checked before a brick was laid "
        "and builders could be made to put right what was unsafe. Its quiet work prevented fires and collapses that "
        "never happened, and so never made the news.",
  strategy="Inspectors who check every plan make this city much harder to burn, and the office employs a Civil "
           "Warden.",
  icon='A surveyor\'s leather-bound notebook open on a drawing of a house front, a brass measuring tape and a '
       'plumb bob beside it. Leather brown, brass and paper cream.',
  splash=None)

B(key='HZ_FIRE_ALARM_TELEGRAPH', kind='REG', name='Fire Alarm Telegraph', tech=BC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_TELEGRAPH_STATION', 'BUILDING_TELEPHONE_NETWORK']))],
  eff=[('CommerceChanges', commerce(-1)), ('iHappiness', 1), ('Properties', statprops([('FLAMMABILITY', -15)]))],
  prep=2, flav=[('GROWTH', 3), ('PRODUCTION', 2)],
  summary='flammability -15, +1 happiness, -1 gold, Preparedness 2; needs a Telegraph Station or Telephone Network',
  pedia="In 1848 William F. Channing and the inventor Moses G. Farmer showed the mayor of Boston how a telegraph "
        "signal could ring a bell. The city paid for a working system, and on 29 April 1852 it went into service "
        "with 40 street boxes and 19 alarm bells, run from a central office in Court Square. Pulling the handle of a "
        "box set a spring-driven wheel turning that tapped out the box's number on a line of its own, so the "
        "operators knew at once where the fire was and could send the right companies. The system was patented in "
        "1857; John N. Gamewell acquired the rights in 1859, and the company that bore his name had fitted fire "
        "alarm telegraphs in about 500 cities by 1890. The red street box became part of the city for a century, and in many towns the "
        "boxes still stand.",
  strategy="Alarm boxes on every street bring the fire companies sooner, so this city burns less and its people feel "
           "safer. It needs a Telegraph Station or a Telephone Network.",
  icon='A red cast-iron fire alarm box on a post, its little door open on a pull handle, a brass bell above it. '
       'Fire-engine red, brass and black.',
  splash=None)

B(key='HZ_GREAT_FIRE_MONUMENT', kind='WW', name='Monument to the Great Fire of London', tech=BC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_DISTRICT_SURVEYORS_OFFICE']))],
  eff=[('CommerceChanges', commerce(0, 2, 3))] + culture_doubling(1) +
      [('PropertiesAllCities', statprops([('FLAMMABILITY', -10)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 4), ('GROWTH', 3)], nuke=True,
  summary='flammability -10 in all your cities, +2 research, +3 culture (doubles), Great Engineer points; needs pop 8 '
          "and a District Surveyor's Office",
  pedia="The Great Fire of London began in Thomas Farriner's bakery in Pudding Lane on 2 September 1666 and burned for "
        "days through the old city. When London was rebuilt, it raised a memorial on the site of St Margaret, New "
        "Fish Street, the first church the fire destroyed. Designed by Robert Hooke, working with the Surveyor-General "
        "Christopher Wren, and built between 1671 and 1677, the Monument is a fluted Doric column of Portland stone 202 "
        "feet high, standing 202 feet from the spot where the fire began. A gilded urn of fire crowns it, and 311 steps "
        "lead to its viewing platform. Hooke and Wren meant the hollow column to serve also as a scientific instrument, "
        "a zenith telescope and a shaft for pendulum experiments, but the shaking of the traffic spoiled it. Words "
        "added in 1681 blamed the fire on Catholics; they were cut away in 1830.",
  strategy="London's memorial to its fire reminds every city of the danger: all your cities burn less easily, and "
           "this city gains research, lasting culture and Great Engineers. It needs a District Surveyor's Office.",
  icon='A tall fluted stone column topped by a gilded urn with golden flames, against a pale sky. Portland stone '
       'white, gold and sky blue.',
  splash='The City of London around 1680: the newly finished Monument, a tall pale fluted column crowned by a gilded '
         'urn of flames, rises above rebuilt brick houses with stone fronts and the new spire of a Wren church; '
         'carts and passers-by in the street below, a gentleman pointing up at the gallery, the dome of St Paul\'s '
         'under scaffolding in the distance. Clear morning light; white Portland stone, red brick and gold.')

# ------------------------------------------------------------------ Sea Rescue (Atomic, cost column 72)
B(key='HZ_LIFEBOAT_STATION', kind='REG', name='Lifeboat Station', tech=SR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bWater', 1), ('PrereqOrBuildings', blist(HARBORS))],
  eff=[('iHappiness', 1)] + wardens(1) + [('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  prep=5, flav=[('GROWTH', 4), ('MILITARY', 1)],
  summary='+1 happiness, 1 Civil Warden slot, +2 experience for ships built here, Preparedness 5; coastal, needs a '
          'harbor',
  pedia="A lifeboat station is a boathouse on an exposed coast, with a slipway or a mooring and a crew who live within "
        "reach of the alarm, keeping a boat built to go out when every other boat comes in. The first purpose-built "
        "lifeboats appeared in Britain late in the eighteenth century: Lionel Lukin patented an unsinkable boat in "
        "1785, and Henry Greathead's boat for South Shields made its first trial in 1790. Stations multiplied after "
        "1824 under the national institution founded by William Hillary, and in the United States under the "
        "Life-Saving Service, which had more than 270 stations by 1915. Its regulations of 1899 gave the American "
        "crews their unofficial motto: you have to go out, but you don't have to come back. The crews trained to "
        "launch into surf and darkness and to take people off wrecks, rocks and sandbanks.",
  strategy="A lifeboat crew makes this coastal city safer and happier, gives its new ships a little experience and "
           "employs a Civil Warden. It needs a coast and a harbor.",
  icon='A blue and white lifeboat sliding down a wooden slipway from an open boathouse into breaking surf. Navy blue, '
       'white and foam grey.',
  splash=None)

B(key='HZ_RNLI', kind='NW', name='Royal National Lifeboat Institution', tech=SR, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1), gates=[('bWater', 1), ('PrereqAmountBuildings', amount([('BUILDING_HZ_LIFEBOAT_STATION', 3)]))],
  eff=[('CommerceChanges', commerce(0, 0, 2)),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_LIFEBOAT_STATION', 1)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 3)]))],
  gp=('UNIT_GREAT_ADMIRAL', 1), prep=10, flav=[('GROWTH', 4), ('MILITARY', 2)],
  summary='+1 happy in every city with a Lifeboat Station, +3 experience for ships built here, +2 culture, Great '
          'Admiral points, Preparedness 10; coastal, needs 3 Lifeboat Stations',
  pedia="In 1822 shipwrecks on the coast of the Isle of Man moved William Hillary, a baronet who had settled near "
        "Douglas, to appeal to the British nation for a national institution to save life from shipwreck. On 4 March "
        "1824 a public meeting at the London Tavern founded the National Institution for the Preservation of Life "
        "from Shipwreck; the king allowed it the title Royal that same month, and in 1854 it became the Royal "
        "National Lifeboat Institution. Hillary himself commanded the Douglas lifeboat when the packet St George "
        "foundered on Conister Rock in 1830, and all twenty-two of her crew were saved. The Institution has always "
        "been a charity kept by legacies and donations, and nearly all its crews are volunteers. It saved 124 lives "
        "in its first year and 41,820 by the end of the century, and today it runs some 238 lifeboat stations.",
  strategy="The national lifeboat charity makes every city with a Lifeboat Station happier and gives this city's "
           "ships more experience. It needs several Lifeboat Stations. A National Wonder.",
  icon='A white lifebuoy ring framing a red ensign-style flag with a golden anchor and crown. Red, white and gold.',
  splash='A winter storm off a rocky northern coast in the 1830s: a big open rowing lifeboat with a crew in cork '
         'jackets climbs a huge grey wave toward a stranded paddle steamer on a reef, while on the shore townsfolk '
         'with lanterns haul on the launching ropes and a stone harbour tower stands against the spray. Dramatic '
         'grey-green sea, white foam, the warm gleam of lanterns and the blue of the lifeboat.')

# ------------------------------------------------------------------ Civil Defense (Atomic, cost column 84)
B(key='HZ_WARDENS_POST', kind='REG', name="Wardens' Post", tech=CD, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(-2))] + wardens(2) + [('iAirModifier', -15), ('iWarWearinessModifier', -10)],
  prep=5, flav=[('GROWTH', 3), ('MILITARY', 3)],
  summary='2 Civil Warden slots, -15 percent damage from air attack, -10 percent war weariness, -2 gold, '
          'Preparedness 5',
  pedia="Britain's Air Raid Precautions service organised its cities by posts. In the cities there were five wardens "
        "for every four or five thousand people, and in London about ten posts to the square mile, each with three to "
        "six wardens. The wardens, volunteers recruited from April 1937, some 1.4 million of them in the course of "
        "the war, most of them serving a few nights a week, enforced the blackout from September 1939 and reported "
        "where bombs fell, so that rescue and fire services could be sent. One in six was a woman. From 1941 the "
        "service was called Civil Defence, and from 1949 the Civil Defence Corps took up its duties for the atomic "
        "age. A post made civil defence a matter of neighbours: the people who knew the street watched over it.",
  strategy="Neighbourhood wardens make this city readier for war from the air: it suffers less from air attack and "
           "from war weariness, and the post employs two Civil Wardens.",
  icon='A steel helmet with a white W painted on its front, resting on a sandbag beside a hand rattle. Olive drab, '
       'white and sand brown.',
  splash=None)

B(key='HZ_DELTA_WORKS', kind='WW', name='Delta Works', tech=CD, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 2, 2), gates=[('bWater', 1), ('ConstructCondition', pop_gate(10)), ('PrereqOrBuildings', blist(FLOOD_DEFENCES))],
  eff=[('iHealth', 2), ('YieldChanges', yields(3)),
       ('BuildingHappinessChanges', bhappy([(b, 1) for b in FLOOD_DEFENCES]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 5), ('PRODUCTION', 3)], nuke=True,
  summary='+1 happy in every city with a Levee, Seawalls, Advanced Floodwall, River Administration or Ocean '
          'Administration, +3 food, +2 health, Great Engineer points; coastal, needs pop 10 and one of those flood '
          'defences',
  pedia="In the night of 31 January to 1 February 1953 a storm surge broke the dikes of the south-western "
        "Netherlands. The sea flooded 1,365 square kilometres, and 1,836 people died, most of them in Zeeland. The "
        "engineer Johan van Veen had warned since 1937 that the dikes were too low; within weeks he was secretary of a "
        "state commission whose plan shortened the coast by closing the sea arms of the delta. The Delta Act of 1958 "
        "made the plan law and set standards of safety, for the heart of Holland a flood expected once in ten "
        "thousand years. Thirteen dams and storm surge barriers were built between 1954 and 1997. The largest, the "
        "Oosterscheldekering, was finished in 1986 as an open barrier whose gates close against storms, so that the "
        "tide still runs in the estuary. The American Society of Civil Engineers counts the works among the Seven "
        "Wonders of the Modern World.",
  strategy="The Dutch answer to the sea makes every city behind a levee, seawall or later flood wall happier, feeds "
           "and heals this city and trains Great Engineers. It needs a coast and one of those flood defences.",
  icon='A massive concrete storm surge barrier with tall piers and lowered steel gates holding back grey waves on one '
       'side, calm water on the other. Concrete grey, steel blue and white foam.',
  splash='The Oosterscheldekering on a stormy autumn day: a line of huge concrete piers striding kilometres across the '
         'mouth of a Zeeland estuary, steel gates lowered between them, North Sea breakers smashing against the '
         'seaward side while the water behind lies calm; a road runs along the top with a few cars, and in the '
         'distance a church tower and green polders below sea level. Wide Dutch sky with racing clouds; slate grey, '
         'concrete white and polder green.')

B(key='HZ_CAPSTONE_BELL', kind='NW', name='Emergency Planning College', tech=CD, adv='ADVISOR_GROWTH',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_DISTRICT_SURVEYORS_OFFICE', 3),
                                           ('BUILDING_HZ_WARDENS_POST', 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 3))] + wardens(2) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_DISTRICT_SURVEYORS_OFFICE', 1),
                                            ('BUILDING_HZ_WARDENS_POST', 1)]))],
  gp=('UNIT_DOCTOR', 1), props=[('EDUCATION', 5)], prep=10, capstone=True, flav=[('GROWTH', 5), ('SCIENCE', 2)],
  summary="capstone: +1 happy in every city with a District Surveyor's Office and in every city with a Wardens' Post; "
          "2 Civil Warden slots, +3 research, education 5, Great Doctor points, Preparedness 10, Tradition of the "
          "Bell; needs 3 District Surveyor's Offices and 2 Wardens' Posts (not scaled by map size)",
  pedia="In 1937, as Britain prepared for air raids, the government bought a country house called the Hawkhills at "
        "Easingwold, north of York, and opened it as the second Anti-Gas School of the Home Office. After the war it "
        "trained the Civil Defence Corps, later became the Home Defence College and, from 1989, the Emergency Planning "
        "College. It is the British government's centre for short seminars, workshops and courses in crisis "
        "management and emergency planning, taught to people from the many services that must work together when "
        "disaster strikes, from councils, police and fire brigades to hospitals and utilities, and in growing numbers "
        "from private firms; by 2003 it counted some 6,500 delegates. Its courses are approved by the Civil "
        "Contingencies Secretariat of the Cabinet Office. Its lesson is that disasters are best met by people who have "
        "already rehearsed meeting them together.",
  strategy="The college of emergency planning crowns the Bell: every city with a District Surveyor's Office or a "
           "Wardens' Post is happier, this city employs Civil Wardens, and its healers and police learn the "
           "Tradition of the Bell. It needs several District Surveyor's Offices and Wardens' Posts. A National Wonder.",
  strategy_notrad="The college of emergency planning crowns the Bell: every city with a District Surveyor's Office or "
                  "a Wardens' Post is happier, and this city employs Civil Wardens. It needs several District "
                  "Surveyor's Offices and Wardens' Posts. A National Wonder.",
  icon='A bronze handbell above an open book, framed by a laurel wreath. Bronze, deep red and gold.',
  splash='A wood-panelled lecture room in a country house in the 1950s: civil defence instructors in uniform stand at '
         'a large table map of a town marked with coloured pins and wooden blocks, while men and women from the fire '
         'brigade, police, ambulance service and town hall lean over it planning an exercise; a hand bell and '
         'telephones on the table, tall windows onto a lawn and trees. Warm wood brown, uniform navy and the '
         'bright colours of the map pins.')

# ------------------------------------------------------------------ Space Weather Forecasting (Information, column 98)
B(key='HZ_FLARE_WATCH_STATION', kind='REG', name='Flare Watch Station', tech=SW, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], space=True, extrapolated=True,
  eff=[('iHealthPercentPerPopulation', 5)], prep=5, flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+5 percent of the population as health, Preparedness 5; space cities',
  pedia="A flare watch station keeps a space city's own eye on the Sun. Its instruments take the warnings relayed "
        "from sentinels between the Sun and the Earth and beside the Sun, as DSCOVR has done since 2015 and Vigil is "
        "planned to do, and add detectors of its own for X-rays and fast particles. When a flare erupts the station "
        "sounds the alarm through the habitat: crews come in from outside, work moves to the shielded core, delicate "
        "equipment switches to safe modes and the storm shelters open. A few minutes of warning turn a solar storm "
        "from a disaster into an interruption.",
  strategy="Warnings of solar storms keep this space city's people healthier, more so the larger it grows.",
  icon='A small dish antenna and a slender sensor mast on a habitat hull, a bright solar flare looping beyond them. '
       'Hull grey, flare orange and black space.',
  splash=None)

# ------------------------------------------------------------------ Existential Risk Studies (Information, column 98)
B(key='HZ_LOCAL_RESILIENCE_FORUM', kind='REG', name='Local Resilience Forum', tech=XR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 3)), ('iHappiness', 1)], prep=5, flav=[('GROWTH', 3), ('SCIENCE', 3)],
  summary='+3 research, +1 happiness, Preparedness 5',
  pedia="Britain's Civil Contingencies Act of 2004, written after the fuel protests and floods of 2000 and the "
        "foot-and-mouth outbreak of 2001, obliges the services that answer emergencies to prepare for them "
        "together. Councils, police, fire and ambulance services, health bodies, the coastguard and the environment "
        "agencies, joined by utilities and transport companies, meet in a Local Resilience Forum for each police "
        "area. Their first duty is to assess the risks that could cause a major emergency there and to publish them "
        "in a Community Risk Register; then come plans and exercises, arrangements to warn and inform the public, "
        "and advice to local businesses on carrying on through a crisis. The forum brings the study of risk down to "
        "the scale of one city and its people.",
  strategy="Shared planning for every kind of emergency makes this city readier, adds research and keeps its people "
           "calmer.",
  icon='A round meeting table seen from above with five coloured service badges around it and a red-bordered risk '
       'register in the middle. Blue, red, green and white.',
  splash=None)

B(key='HZ_DOOMSDAY_CLOCK', kind='WW', name='Doomsday Clock', tech=XR, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 10, 4))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_LOCAL_RESILIENCE_FORUM', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 3)], flav=[('SCIENCE', 6), ('CULTURE', 3)], nuke=True,
  summary='every Local Resilience Forum +2 research, +10 research, +4 culture (doubles), Great Scientist points; '
          'needs pop 12 and a University',
  pedia="The Bulletin of the Atomic Scientists was founded in Chicago by scientists who had worked on the Manhattan "
        "Project, to warn the public about what they had made. For the cover of its issue of June 1947 the artist "
        "Martyl Langsdorf drew a clock with its hand at seven minutes to midnight; it was the only magazine cover she "
        "ever made. The image became the Doomsday Clock, reset by the Bulletin as the dangers grow or ease and now "
        "judged each January by its Science and Security Board, which also weighs threats from the life sciences "
        "and other new technologies. The hand stood farthest from midnight, seventeen minutes, in 1991. In January "
        "2026 it was set at 85 seconds to midnight, the closest it has ever been. The clock is a symbol, not a "
        "machine: a picture of a judgement, and a warning meant to be heard.",
  strategy="The world's best-known warning makes every Local Resilience Forum you own add research, and brings this "
           "city research, lasting culture and Great Scientists. It needs a University.",
  icon='A stark quarter clock face, black on white, its hands a few minutes before twelve. Black, white and a red '
       'minute hand.',
  splash='An editorial office in Chicago in 1947: on a drawing board lies the finished magazine cover, a plain orange '
         'field with a black quarter clock face whose hand stands at seven minutes to midnight; scientists in '
         'shirtsleeves and an artist with a brush look at it, a stack of journals and a window onto the city at '
         'dusk behind them. Muted 1940s browns and greys with the bright orange of the cover.')

# ------------------------------------------------------------------ Civilizational Refuges (Nanotech, column 106)
B(key='HZ_DEEP_REFUGE', kind='REG', name='Deep Refuge', tech=RF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], extrapolated=True,
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHealth', 2), ('iNukeModifier', -20)], prep=5,
  flav=[('GROWTH', 4), ('MILITARY', 2)],
  summary='-20 percent nuclear damage, +2 health, +2 culture, Preparedness 5',
  pedia="A deep refuge is a city's sealed reserve against the worst: a shelter cut deep into the rock beneath it, with "
        "its own air, water and power and farms grown under lamps, stocked with seed collections, medicines, tools "
        "and copies of the city's records. A small crew lives in it by turns and keeps it ready to close its doors "
        "and live alone for years. It joins the fallout shelters of the twentieth century to the argument of the "
        "scholars of global risk that self-sufficient, permanently occupied refuges would greatly improve the chance "
        "that civilization could start again after a catastrophe.",
  strategy="A sealed reserve below the city makes it readier for any disaster, shields it from nuclear attack, keeps "
           "its people healthier and its memory safe.",
  icon='A thick steel blast door set in a rock face, a seed packet, a book and a small plant on a shelf inside. '
       'Rock grey, steel and leaf green.',
  splash=None)

B(key='HZ_REFUGE_BIOME', kind='REG', name='Refuge Biome', tech=RF, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[], space=True, extrapolated=True,
  eff=[('iHappinessPercentPerPopulation', 5)], prep=5, flav=[('GROWTH', 5)],
  summary='+5 percent of the population as happiness, Preparedness 5; space cities',
  pedia="In a large space city one district is built as a refuge biome: a sealed section with its own life support, "
        "power, farms and stores, able to cut itself off from the rest of the habitat at a moment's notice and keep "
        "part of the population alive for as long as it takes to make the whole city sound again. Drills bring the "
        "citizens into it by turns, so that everyone knows the way. It is the reasoning of civilizational refuges "
        "built into every habitat: no single accident, however large, should be able to end everything.",
  strategy="A sealed refuge district makes this space city readier and calmer, more so the larger it grows.",
  icon='A glowing green dome of plants enclosed inside a ring of heavy sealed bulkhead doors on a habitat hull. Leaf '
       'green, hull grey and amber light.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of _work\rehome_r8_cu.py,
# which runs tools\rehome_check.py's own model and judge with the round-8 plan added - see notes)
REHOME = [
    ('BUILDING_HZ_LAZZARETTO_VECCHIO', 'building', 'TECH_PLAGUE_MEDICINE', QU,
     'The first permanent lazaretto (Venice 1423) IS the subject of Quarantine (round-1 pack wonder, batch HC). '
     'rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing stranded) (column 46 -> 49.5)'),
    ('BUILDING_ORDINANCE_FIRE_CODE', 'building', 'TECH_CIVIL_ENGINEERING', BC,
     'A fire code is a building code. rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing stranded) (column 68 -> 70.5)'),
    ('BUILDING_BOMB_SHELTERS', 'building', 'TECH_FISSION', CD,
     'Public shelters are the core of civil defence. rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing stranded) '
     '(column 75 -> 84.5; the Bunker obsoletes into it only at Superstrong Alloys)'),
    ('BUILDING_CENTER_FOR_AI_SAFETY', 'building', 'TECH_COMPUTATIONAL_SOCIOLOGY', XR,
     'AI safety is a branch of existential risk studies. rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing stranded) '
     '(column 94 -> 98.5)'),
    ('BUILDING_CENTER_FOR_BIOTECH_SAFETY', 'building', 'TECH_COMPUTATIONAL_SOCIOLOGY', XR,
     'Biosafety against catastrophic risk is part of the field. rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing '
     'stranded) (column 94 -> 98.5)'),
    ('BUILDING_CENTER_FOR_NANOTECH_SAFETY', 'building', 'TECH_COMPUTATIONAL_SOCIOLOGY', XR,
     'Nanotechnology risk is part of the field. rehome_r8_cu.py: VERDICT: SAFE-LATER (nothing stranded) '
     '(column 94 -> 98.5)'),
    ('BUILDING_HZ_LUNAR_ARK', 'building', 'TECH_CRYONICS', RF,
     'A lunar ark is a civilizational refuge (round-6 pack wonder, batch AO; coordinator to confirm that no other '
     'round-8 batch wants it). rehome_r8_cu.py: VERDICT: SAFE-EARLIER (column 113 -> 106.5)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_STATESMAN', 'Li Kui', 'minister of Wei, c. 455-395 BC; Law of Equalising Purchases (state grain bought in good years)'),
    ('UNIT_MERCHANT', 'Nicholas Barbon', 'English economist and builder, c. 1640-1698; founded the Insurance Office for Houses (fire insurance) 1680-81'),
    ('UNIT_GREAT_ENGINEER', 'Jan van der Heyden', 'Dutch painter and inventor, 1637-1712; improved the fire hose (1672), ran the Amsterdam fire brigade'),
    ('UNIT_GREAT_ENGINEER', 'Henry Greathead', 'English boatbuilder, 1757-1818; his lifeboat made its first trial on 30 January 1790; built 31 lifeboats'),
    ('UNIT_GREAT_ADMIRAL', 'William Hillary', 'founder of the RNLI (1824), 1770-1847; commanded the Douglas lifeboat at the St George rescue (1830)'),
    ('UNIT_GREAT_ADMIRAL', 'Grace Darling', 'lighthouse keeper\'s daughter, 1815-1842; rowed out with her father to the Forfarshire wreck, 7 September 1838'),
    ('UNIT_GREAT_ENGINEER', 'James Braidwood', 'Scottish firemaster, 1800-1861; first municipal fire service (Edinburgh 1824), London Fire Engine Establishment 1833'),
    ('UNIT_GREAT_ENGINEER', 'Moses Farmer', 'American inventor, 1820-1893; built the Boston fire alarm telegraph with William F. Channing'),
    ('UNIT_GREAT_STATESMAN', 'Sumner Kimball', 'American administrator, 1834-1923; head of the US Life-Saving Service 1878-1915'),
    ('UNIT_SCIENTIST', 'Richard Carrington', 'English astronomer, 1826-1875; observed the solar flare of 1 September 1859'),
    ('UNIT_GREAT_ENGINEER', 'Johan van Veen', 'Dutch engineer, 1893-1959; father of the Delta Plan'),
    ('UNIT_ARTIST', 'Martyl Langsdorf', 'American artist, 1917-2013; drew the Doomsday Clock for the June 1947 Bulletin cover'),
]

HINTS = [
    "The Emergency Planning College, the Bell's crowning wonder, needs three District Surveyor's Offices and two "
    "Wardens' Posts in your empire however large the map, and every one of them grows happier once it stands.",
    "Lifeboat Stations, Wardens' Posts and the Emergency Planning College each offer jobs for Civil Wardens, the "
    "specialists who keep a city ready for disaster.",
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    # guide 4.3: the tradition block immediately before <MapCategoryTypes>
    if e.get('capstone') and USE_TRADITION:
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', TRADITION)])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in (SPACE if e['space'] else EARTH)]))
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
          ('iHurryCostModifier', 10000 if e['space'] else 100)]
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
        L.append(('iConquestProb', 66 if e['space'] else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    src = [('PROPERTY_' + p, a) for p, a in e['props']]
    if e['prep'] and USE_PREPAREDNESS:
        src.append((PREP, e['prep']))
    if src:
        L.append(('PropertyManipulators', sources(src)))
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


def strategy(e):
    base = e['strategy'] if USE_TRADITION or 'strategy_notrad' not in e else e['strategy_notrad']
    return base + (PREP_LINE if e['prep'] and USE_PREPAREDNESS else '')


def tech_order():
    return sorted(PLAN_CU, key=lambda x: float(PLAN_CU[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CU[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', strategy(e))]
    return out


def main():
    missing = [t for t in PLAN_CU if t not in TECHS] + [t for t in TECHS if t not in PLAN_CU]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CU (round 8 "Crescendo", thread "the Bell"): public safety and disaster - %d '
           'ordinary buildings, %d World Wonders, %d National Wonders (Preparedness %s, tradition %s) -->' % (
               n['REG'], n['WW'], n['NW'], 'on' if USE_PREPAREDNESS else 'off', 'on' if USE_TRADITION else 'off'),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CU, 'Modules', 'Horizons', 'Horizons_CU_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CU_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CU, 'techs_CU.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CU[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CU, 'art_CU.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CU, 'rehome_CU.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CU, 'gp_names_CU.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CU, 'hints_CU.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%d REG, %d WW, %d NW), %d text entries, %d art rows, %d re-homes, %d great-people '
          'names, %d hints; Preparedness %s, tradition %s'
          % (len(SPEC), n['REG'], n['WW'], n['NW'], len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS),
             'on' if USE_PREPAREDNESS else 'off', 'on' if USE_TRADITION else 'off'))
    for e in SPEC:
        print('  %-3s %-32s %-34s %6d  prep %-2s %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']),
                                                       e['prep'] or '-', e['summary']))


if __name__ == '__main__':
    main()
