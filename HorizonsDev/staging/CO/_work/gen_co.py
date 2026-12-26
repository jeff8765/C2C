# -*- coding: ascii -*-
"""Generator for Horizons batch CO (round 8 "Crescendo"): the thread "the Home" - domestic life and city services.

    python gen_co.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CO_CIV4BuildingInfos.xml     ordinary buildings (Earth and space), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_CO_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CO.tsv, art_CO.tsv, rehome_CO.tsv, gp_names_CO.tsv, hints_CO.json
Edit here and re-run; never hand-edit the generated files. notes_CO.md is written by hand.

Switches (guide 3.4 and 4.3):
  USE_PREPAREDNESS  sources of PROPERTY_HZ_PREPAREDNESS (batch YP) on five buildings - off if YP's game probe fails
  USE_TRADITION     the capstone's free promotion PROMOTION_HZ_TRADITION_HOME (batch NT)
"""
import io, json, os, sys

USE_PREPAREDNESS = True
USE_TRADITION = True

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CO))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
SURFACE = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN']            # Moon and Mars colonies (the NASA study's targets)
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND3_GUIDE
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'HOME'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CO':
            rows[d['type']] = d
    return rows


PLAN_CO = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CO[tech]['cost_col'])] * MULT[kind]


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


def bonushappy(pairs):
    return ('raw', [('BonusHappinessChange', [('BonusType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


WG, WC, HA, AC, SU, HO, GA = ('TECH_HZ_WINDOW_GLASS', 'TECH_HZ_WATER_CLOSETS', 'TECH_HZ_HOME_APPLIANCES',
                              'TECH_HZ_AIR_CONDITIONING', 'TECH_HZ_SUBURBIA', 'TECH_HZ_HOME_AUTOMATION',
                              'TECH_HZ_GROWN_ARCHITECTURE')

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[WG] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_CULTURE:2;FLAVOR_SCIENCE:2', '',
    'Seneca, Epistulae morales ad Lucilium 86.8 (about AD 64-65), trans. R. M. Gummere, Ad Lucilium epistulae morales '
    'vol. 2 (Loeb, 1920), Letter 86 "On Scipio\'s villa" (Wikisource)',
    "Glass Blowing had made glass cheap, and in the first century AD Roman builders began to set it in windows. The "
    "earliest panes were cast on flat beds of sand or stone, thick, greenish and only half clear, and they went first "
    "into the bath-houses, where they let in the light and kept in the heat; panes and pieces of window glass have been "
    "found at Pompeii and Herculaneum. The philosopher Seneca counted windows which admit the clear light through "
    "transparent tiles among the inventions of his own lifetime. From the late third century glassmakers slit a blown "
    "cylinder and flattened it into a sheet, and later the spun disc of crown glass, made in Normandy and Venice, gave "
    "thinner and brighter panes. For centuries a glazed window was a luxury of churches, palaces and rich houses; in "
    "England glass became common in ordinary homes only in the early seventeenth century. A warm, dry room full of "
    "daylight changed how people lived indoors, and the coloured windows of Stained Glass are window glass first.",
    '"...nowadays, however, people regard baths as fit only for moths if they have not been so arranged that they '
    'receive the sun all day long through the widest of windows..." - Seneca',
    "Window Glass brings the Glazier's Shop, which makes homes healthier and happier wherever glassware is at hand; it "
    "leads on to Stained Glass.",
    'A small window of four pale green Roman glass panes in a dark wooden frame, a bright beam of sunlight falling '
    'through it. Pale green, warm gold and dark brown.')
TECHS[WC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:2;FLAVOR_PRODUCTION:1', 'iHealth:1',
    'Benjamin Disraeli, Chancellor of the Exchequer, House of Commons, 15 July 1858, Metropolis Local Management Act '
    'Amendment Bill - Leave (Hansard HC Deb vol 151 cc1508-40; api.parliament.uk historic-hansard)',
    "Flushing privies were built here and there from the end of the sixteenth century, but the water closet became "
    "practical only when pumped mains brought water into houses and when two craftsmen cured its faults: in 1775 the Scottish watchmaker Alexander Cumming "
    "patented a pipe bent below the pan, whose standing water kept the smell of the drain out of the house, and in 1778 "
    "Joseph Bramah patented a closet sealed by a hinged flap. At the Great Exhibition of 1851, 827,280 visitors paid a "
    "penny to use the public closets of George Jennings. But closets flushed into cesspits and old sewers, and those ran "
    "into the Thames; in the hot summer of 1858 the stench of the river, the Great Stink, drove Parliament to pay for "
    "Joseph Bazalgette's great intercepting sewers. Clean water in and foul water out became the ground on which "
    "Modern Health Care was built.",
    '"That noble river, so long the pride and joy of Englishmen... has really become a Stygian pool, reeking with '
    'ineffable and intolerable horrors." - Benjamin Disraeli',
    "Water Closets bring Valve Closets and the Public Wash House for healthier towns, and the model village of "
    "Saltaire; they lead on to Modern Health Care.",
    'A white glazed porcelain toilet pan with a high wall cistern and a hanging pull chain, seen from the side. White, '
    'polished brass and deep blue.')
TECHS[HA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:3', '',
    'Hans Rosling, "The magic washing machine", talk at TEDWomen, Washington DC, December 2010 (transcript, ted.com)',
    "As electric wiring reached ordinary houses in the early twentieth century, machines began to take over housework. "
    "Powered suction cleaners appeared in England in 1901, and in 1907 a store janitor in Canton, Ohio, made a "
    "portable electric sweeper whose patent was sold the next year to a firm that put it into mass production. "
    "Electric washing machines were advertised from 1904, and sales in the United States reached 800,000 in 1928; by "
    "1940 about three in five of the country's 25 million wired homes had one. Electric irons, toasters and, from 1927, "
    "electric refrigerators for the kitchen followed. Historians of technology have argued that these machines changed "
    "housework rather than ending it, for standards of cleanliness rose with every new device. They became the core of "
    "household spending and of Consumerism, and the same compressors soon cooled whole rooms with Air Conditioning.",
    '"Thank you, industrialization. Thank you, steel mill. Thank you, power station. And thank you, chemical processing '
    'industry that gave us time to read books." - Hans Rosling',
    "Home Appliances open the Launderette, the Frankfurt Kitchen and the Deutscher Werkbund, the National Wonder of the "
    "Home; they lead on to Consumerism and Air Conditioning.",
    'A round-windowed white washing machine with a swirl of blue water and soap bubbles behind its glass door. White, '
    'chrome and bright blue.')
TECHS[AC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:2;FLAVOR_GOLD:2', 'iHappiness:1',
    'Willis H. Carrier, "Apparatus for Treating Air", US patent 808,897, granted 2 January 1906, first sentence of the '
    'specification (Google Patents, checked by the reviewer 2026-11-15); replaces a Lee Kuan Yew quotation known only '
    'from a secondary source',
    "In July 1902 the young engineer Willis Carrier drew up a system for a Brooklyn printing company troubled by summer "
    "humidity; it controlled the moisture of the air as well as its temperature. In 1906 Stuart Cramer named the "
    "practice air conditioning in a paper for the cotton manufacturers, whose mills needed it too, and Carrier patented "
    "his spray apparatus for treating air. For a generation it served factories first. The first house fitted with it, "
    "a Minneapolis mansion of 1914, may never have been lived in; room units that sat on a window ledge went on sale in "
    "1932, and by 1947 one cheap window model alone had sold more than 43,000. In 1954 an experimental estate in "
    "Austin, Texas, was built with air conditioning in every house. Cooled homes, offices and hotels opened hot regions "
    "to mass settlement and to Tourism: the share of Americans living in the Sun Belt rose from about a quarter at the "
    "start of the century to three in ten by 2007.",
    '"The object of the invention is to provide an efficient practical apparatus... which will thoroughly separate all '
    'solid impurities, floating particles, and noxious material from the air..." - Willis Carrier, 1906',
    "Air Conditioning brings the Cooling Centre, a refuge that keeps a city healthy and ready through heat waves; it "
    "leads on to Tourism.",
    'A square window air-conditioning unit set in a brick wall, three curling lines of cold blue air flowing out of its '
    'grille. Cream, steel grey and icy blue.')
TECHS[SU] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_GOLD:3;FLAVOR_CULTURE:1', '',
    'Lewis Mumford, The City in History (1961), chapter "Suburbia - and Beyond", p. 486 (as given by Wikiquote, '
    'Lewis Mumford)',
    "The suburb promised a house with a garden away from the work and smoke of the city, joined to it by a railway. In "
    "1869 Frederick Law Olmsted and Calvert Vaux laid out Riverside, outside Chicago, with curving streets along the "
    "river and a village square at its station, and from 1915 London's Metropolitan Railway sold its country line as "
    "Metro-land and built estates beside its stations. The mass suburb followed state credit: the United States created "
    "the Federal Housing Administration in 1934 to insure long mortgages, and between 1947 and 1951 one builder put up "
    "17,447 houses at Levittown on Long Island for returning veterans, who moved in with almost nothing down. The same "
    "agencies and the deeds of such estates kept Black families out of them. Single-use zoning, the car and the "
    "motorway spread suburbs over vast areas, and along their highways chains of motels and drive-in restaurants grew "
    "by selling Franchises to local owners. Critics called it sprawl, and in 1993 the Congress for the New Urbanism "
    "was founded to build walkable towns instead.",
    '"Thus the ultimate effect of the suburban escape in our time is, ironically, a low-grade uniform environment from '
    'which escape is impossible." - Lewis Mumford',
    "Suburbia brings the Zoning Board and the Adventure Playground, and Levittown, the first mass-built suburb; it leads "
    "on to Franchises and New Urbanism.",
    'A small white house with a pitched red roof, a green lawn and a picket fence, a curving street behind it. Red, '
    'white and lawn green.')
TECHS[HO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:3;FLAVOR_GOLD:2', '',
    'Mark Weiser, "The Computer for the 21st Century", Scientific American vol. 265 no. 3, September 1991, p. 94 '
    '(opening sentences; text reproduced at calmtech.com)',
    "The idea of a house run by a machine is older than the personal computer. In the mid-1960s a Westinghouse engineer "
    "built a home computer, ECHO IV, from surplus industrial control boards; it kept the household accounts and "
    "calendar, set the clocks, managed the air conditioning and read a weather station, and it was shown to the public "
    "in 1966. In 1975 Pico Electronics of Glenrothes in Scotland devised X10, a way of sending commands to lamps and "
    "appliances over the house's own power wiring, and its modules were on sale in American shops by 1978. Cheap "
    "sensors, home networks and the internet then joined the pieces: thermostats that learn their owners' habits, "
    "robot vacuum cleaners, voice-controlled speakers, and locks and alarms that report to a phone. The same parts let "
    "a monitoring centre watch over an old person living alone. The computer that disappears into the walls of a house "
    "is the first step towards Ubiquitous Computing.",
    '"The most profound technologies are those that disappear. They weave themselves into the fabric of everyday life '
    'until they are indistinguishable from it." - Mark Weiser',
    "Home Automation brings the Telecare Centre, which keeps a city's households healthy and safe; it leads on to "
    "Ubiquitous Computing.",
    'The outline of a house with a glowing round thermostat dial at its centre and thin signal arcs reaching out to a '
    'lamp and a window. Night blue, warm amber and white.')
TECHS[GA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:2', '',
    'Henry David Thoreau, Walden; or, Life in the Woods (1854), chapter "Economy" (Project Gutenberg ebook 205)',
    "Some structures are grown rather than built. In the hills of Meghalaya in north-east India, Khasi and Jaintia "
    "villagers lead the aerial roots of the rubber fig across streams until they thicken into living bridges; the "
    "Scottish geographer Henry Yule described them with astonishment in 1844, and the best known is thought to be about "
    "two hundred years old. At the University of Stuttgart architects named the method Baubotanik in 2007 and have "
    "since planted a footbridge, a tower and a three-storey cube of plane trees. Fungi offer a second material: "
    "mycelium, the thread-like body of a fungus, can be grown through a filler in a mould and dried into light, solid "
    "bricks, and architects have raised pavilions of them. In 2018 NASA's advanced "
    "concepts programme funded a study of habitats grown from mycelium on the Moon or Mars, whose walls could be "
    "repaired by waking the dormant fungus. Designer Microbiology shapes the organisms; Evolved Construction raises "
    "whole cities this way.",
    '"What of architectural beauty I now see, I know has gradually grown from within outward, out of the necessities '
    'and character of the indweller, who is the only builder..." - Henry David Thoreau',
    "Grown Architecture brings Mycelium Habitats for the Moon and Mars, the Mycelium Joinery for orbital cities and the "
    "Living Root Bridges; it leads on to Evolved Construction.",
    'A small house shape formed entirely of living, twisting tree roots with a few green leaves sprouting from its roof. '
    'Bark brown, leaf green and cream.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# cats: map categories (default Earth); space buildings take iHurryCostModifier 10000 and iConquestProb 66
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Window Glass (Classical, cost column 40)
B(key='HZ_GLAZIERS_SHOP', kind='REG', name="Glazier's Shop", tech=WG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_GLASSWARE')],
  eff=[('iHealth', 1), ('iHappiness', 1)], props=[], flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 health, +1 happiness; needs Glassware',
  pedia="A glazier cuts glass to size and fixes it in a window. For most of history panes were small, because no "
        "glassmaker could make a large clear sheet, so the glazier set them in grooved strips of lead soldered into a "
        "lattice, or later in wooden glazing bars, and sealed them against the weather. In London the glaziers formed a "
        "guild by the fourteenth century and received a royal charter in 1638; their motto asks God for light. Glass "
        "came into the windows of ordinary English houses only in the early seventeenth century, and from 1696 to 1851 "
        "the English state taxed houses by the number of their windows, a tax that many called a tax on light and air. "
        "A glazed window kept out wind and rain while it let in the day, so that a room could be warm, dry and bright "
        "at once.",
  strategy="Glass in the windows makes this city's homes healthier and happier. It needs glassware, and several "
           "Glazier's Shops are needed for the Deutscher Werkbund.",
  icon='A glazier\'s bench with a diamond-patterned leaded window leaning against it, a glass cutter and a roll of lead '
       'strip beside it. Pale green glass, dull lead grey and warm wood.',
  splash=None)

# ------------------------------------------------------------------ Water Closets (Renaissance, cost column 59)
B(key='HZ_VALVE_CLOSETS', kind='REG', name='Valve Closets', tech=WC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_WATER_PIPES', 'BUILDING_SEWER_SYSTEM']))],
  eff=[('iHealth', 2)], props=[('DISEASE', -10), ('WATER_POLLUTION', 3)], flav=[('GROWTH', 4)],
  summary='+2 health, -10 disease, +3 water pollution per turn; needs Water Pipes and a Sewer System',
  pedia="The Scottish watchmaker Alexander Cumming patented in 1775 the first flushing closet of the modern kind: the "
        "pan emptied through a sliding valve into a pipe bent below it, and the bend held standing water that kept the "
        "smell of the drain out of the house. Three years later Joseph Bramah, who had been fitting closets in London "
        "for a Mr Allen, patented an improved closet in which a hinged flap sealed the bottom of the pan and did not "
        "freeze in cold weather as the sliding valve did; closets of his kind were still being made well into the "
        "nineteenth century. They spread through British town houses as water companies piped water into them, and "
        "from 1844 new buildings in London had to be joined to a sewer. Closets made the house cleaner and the river "
        "dirtier: every flush ran into a cesspit or a sewer, and the sewers ran into the Thames.",
  strategy="Flushing closets make this city healthier and cut disease, but they foul its water until better sewage "
           "works are built. They need Water Pipes and a Sewer System.",
  icon='A Georgian water closet: a mahogany seat box with a brass pull handle and a white bowl, a lead pipe bending '
       'below it. Mahogany red, brass and white.',
  splash=None)

B(key='HZ_PUBLIC_WASH_HOUSE', kind='REG', name='Public Wash House', tech=WC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('Bonus', 'BONUS_SOAP'), ('PrereqInCityBuildings', blist(['BUILDING_WATER_PIPES']))],
  eff=[('iHealth', 1), ('iHappiness', 1)], props=[('DISEASE', -5)], flav=[('GROWTH', 3)],
  summary='+1 health, +1 happiness, -5 disease per turn; needs Soap and Water Pipes',
  pedia="When cholera reached Liverpool in 1832, Kitty Wilkinson, a working woman of the town, let her neighbours "
        "use her own boiler, house and yard to wash their clothes and bedding for a penny a week, and showed them how "
        "to clean them with chloride of lime. In May 1842 Liverpool opened a public baths and wash-house in Frederick "
        "Street, the first known warm fresh-water public wash-house, and in 1846 Kitty Wilkinson became superintendent "
        "of the public baths. That same year Parliament passed the Baths and Washhouses Act, the first law that let "
        "British towns build public baths and wash-houses, and one of London's first, at Goulston Square in "
        "Whitechapel, was open by 1847. In a wash-house a family without a copper of its own or a yard could boil, "
        "rinse, wring and dry its laundry in clean surroundings.",
  strategy="Clean clothes and bedding for those who cannot wash at home make this city healthier and happier and slow "
           "the spread of disease. It needs soap and Water Pipes.",
  icon='A long brick wash-house hall with a row of steaming wooden washtubs and a woman in a shawl wringing a sheet. '
       'Brick red, steam white and soap blue.',
  splash=None)

B(key='HZ_SALTAIRE', kind='WW', name='Saltaire', tech=WC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 7)])]), ('bRiver', 1),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_PUBLIC_WASH_HOUSE']))],
  eff=[('YieldModifiers', yields(0, 15)), ('iHealth', 2),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_PUBLIC_WASH_HOUSE', 1)]))],
  gp=('UNIT_MERCHANT', 2), props=[('CRIME', -10), ('TOURISM', 4)], flav=[('PRODUCTION', 5), ('GROWTH', 3)], nuke=True,
  summary='+15 percent production, +2 health, -10 crime, every Public Wash House +1 happiness, Great Merchant points; '
          'needs pop 8, a river and a Public Wash House',
  pedia="Titus Salt became the largest employer in Bradford by weaving alpaca wool from Peru into a lustrous cloth. In "
        "1851 he began a new mill three miles away at Shipley, between the River Aire, the Leeds and Liverpool Canal "
        "and the Midland Railway, and it opened with a banquet on 20 September 1853, his fiftieth birthday. Around it "
        "he built a village for his workers: houses, wash-houses with tap water and baths, schools, almshouses, an "
        "infirmary, an institute with a library, a reading room and a gymnasium, a park and allotments, but no "
        "beershop, for he forbade them. By 1871 about 4,400 people lived in its 800 dwellings. Salt left no statement "
        "of his purposes, and historians weigh Christian duty and good business against the wish to control his "
        "workforce. Saltaire has been a World Heritage Site since 2001.",
  strategy="A model mill town: this city's industry works harder and its people are healthier and better behaved, and "
           "every Public Wash House you own makes its city happier. It needs a river and a Public Wash House.",
  icon='The long sandstone mill of Saltaire with its tall Italianate chimney beside a river, a row of terraced houses '
       'in front. Honey sandstone, slate grey and river green.',
  splash='A summer afternoon in 1870s Yorkshire: the long honey-coloured stone mill of Saltaire with its Italianate '
         'chimney tower stands between a canal with a horse-drawn barge and the River Aire, while in front neat streets '
         'of stone terraced houses run uphill. Mill girls in aprons cross the bridge, children play outside the '
         'institute, and laundry hangs in the yard of the wash-house. Golden stone, slate roofs, green park and blue '
         'water.')

# ------------------------------------------------------------------ Home Appliances (Industrial, cost column 70)
B(key='HZ_LAUNDERETTE', kind='REG', name='Launderette', tech=HA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_WATER_PIPES']))],
  eff=[('CommerceChanges', commerce(2)), ('iHappiness', 1),
       ('BonusHappinessChanges', bonushappy([('BONUS_WASHER_DRYER', 1)]))],
  props=[('DISEASE', -4)], flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+2 gold, +1 happiness (+1 more with Washer Dryers), -4 disease per turn; needs power and Water Pipes',
  pedia="Many households that could not afford an electric washing machine could pay to use one. The first known "
        "self-service laundry, called a washateria, opened in Fort Worth, Texas, on 18 April 1934, and coin-operated "
        "machines, credited to a New York inventor, followed in the 1950s. Britain's first launderette opened in "
        "Queensway, London, on 9 May 1949, and from the 1960s launderettes were common in towns and suburbs. For "
        "people in small flats, bedsits and lodging houses they took the place of the copper boiler and the public "
        "wash-house, with machines that did the scrubbing and the wringing. As home machines grew cheaper their number "
        "fell from the mid-1980s, to about 3,000 in Britain by 2010; in the United States about 85 percent of "
        "households now own a washing machine.",
  strategy="Washing machines for hire earn gold and make this city happier and healthier, and happier still once "
           "washer-dryers are to be had. It needs power and Water Pipes.",
  icon='A row of three front-loading washing machines with round glass doors, one full of tumbling coloured laundry. '
       'White, chrome and bright primary colours.',
  splash=None)

B(key='HZ_FRANKFURT_KITCHEN', kind='WW', name='Frankfurt Kitchen', tech=HA, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_LAUNDERETTE']))],
  eff=[('CommerceChanges', commerce(0, 0, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HOUSING_APARTMENTS', 1), ('BUILDING_HOUSING_PROJECTS', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 4), ('CULTURE', 3)], nuke=True,
  summary='+4 culture (doubles), every city with Housing (Apartments) or Housing (Projects) +1 happiness, Great '
          'Engineer points; needs pop 8 and a Launderette',
  pedia="In the late 1920s Frankfurt am Main, under the architect and planner Ernst May, built thousands of flats "
        "for working families in its New Frankfurt social housing programme, and in 1926 the young Austrian "
        "architect Margarete Schuette-Lihotzky designed their kitchen. Only 1.9 by 3.4 metres, it was laid out like a "
        "workshop after the efficiency studies of the American home economist Christine Frederick, to save steps: "
        "cooker, sink, work surface and cupboards together, storage bins for flour and sugar, a removable waste "
        "drawer, a fold-down ironing board and a sliding door to the living room. About 10,000 were fitted, and it "
        "became the forerunner of the modern fitted kitchen. Tenants found it too small for two people, and later "
        "critics argued that it shut the housewife away from her family. Most were torn out in the 1960s and 1970s; "
        "examples survive in the Museum of Modern Art in New York and the Victoria and Albert Museum in London.",
  strategy="The kitchen that made small flats work brings lasting culture and Great Engineers, and every city with "
           "Housing (Apartments) or Housing (Projects) is happier. It needs a Launderette.",
  icon='A narrow fitted kitchen seen from the doorway: blue-green cupboards, a row of small pull-out storage bins and '
       'a window at the end. Blue-green, steel and white.',
  splash='Frankfurt in 1927: inside a new flat of the social housing estates, a woman stands at the window worktop of '
         'a narrow fitted kitchen with blue-green cabinets, rows of labelled pull-out bins, a gas cooker and a '
         'sliding door half open on the living room, where a child sits at a table. Through the window, flat-roofed '
         'white housing blocks and gardens in the sun. Blue-green, white and warm daylight.')

# the capstone's Type is fixed by the guide (1.3): BUILDING_HZ_CAPSTONE_HOME; the display name is ours
B(key='HZ_CAPSTONE_HOME', kind='NW', name='Deutscher Werkbund', tech=HA, adv='ADVISOR_CULTURE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_GLAZIERS_SHOP', 3), ('BUILDING_HZ_VALVE_CLOSETS', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_GLAZIERS_SHOP', (1, 0, 1)),
                                               ('BUILDING_HZ_VALVE_CLOSETS', (1,))]))],
  gp=('UNIT_ARTIST', 1), props=[('EDUCATION', 5)], prep=10, flav=[('CULTURE', 4), ('GOLD', 3)], nuke=False,
  tradition=True,
  summary="capstone: every Glazier's Shop +1 gold +1 culture, every Valve Closets +1 gold; +3 culture, +5 education, "
          "Preparedness 10, Great Artist points, the Home's tradition for units trained here; needs 3 Glazier's Shops "
          "and 2 Valve Closets",
  pedia="In 1907 twelve architects and twelve manufacturing firms joined together in Munich, at the instigation of the architect "
        "Hermann Muthesius, to found the Deutscher Werkbund, an association that would bring good design into German "
        "industrial goods. Its founders, among them Peter Behrens and Richard Riemerschmid, worked on everything from "
        "household wares to whole housing estates, a range its motto put as \"from the sofa cushion to city-building\". "
        "By 1914 it had 1,870 members. Its exhibition at Cologne that year showed Bruno Taut's Glass Pavilion, paid for "
        "by the glass industry and ringed with the poet Paul Scheerbart's sayings, such as \"Colored glass destroys "
        "hatred\". In 1927 its Stuttgart exhibition built the Weissenhof Estate, 21 buildings with 60 "
        "dwellings by 17 European architects under Ludwig Mies van der Rohe, to show that sound, affordable modern "
        "homes could be built quickly. The Werkbund shaped the Bauhaus and modern industrial design, and it was "
        "refounded after the Second World War.",
  strategy="The National Wonder of the Home: every Glazier's Shop and every set of Valve Closets you own earns more, "
           "units trained here carry the Home's tradition, and this city becomes much readier for disaster. It needs "
           "several Glazier's Shops and Valve Closets.",
  icon='A plain square emblem with a bold black W above a simple house outline and a coffee pot silhouette. Black, '
       'white and signal red.',
  splash='Stuttgart, summer 1927: visitors in light suits and cloche hats walk up a hillside among the white, flat-'
         'roofed houses of the Weissenhof Estate, with long ribbon windows and roof terraces; in the foreground a '
         'table displays simple modern lamps, chairs of bent steel tube and kitchen ware, and a banner of the Werkbund '
         'exhibition hangs between two houses. White walls, blue sky, green hillside and touches of red.')

# ------------------------------------------------------------------ Air Conditioning (Industrial, cost column 70)
B(key='HZ_COOLING_CENTRE', kind='REG', name='Cooling Centre', tech=AC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1)],
  eff=[('iHealth', 2), ('iHappiness', 1)], props=[], prep=5, flav=[('GROWTH', 4)],
  summary='+2 health, +1 happiness, Preparedness 5; needs power',
  pedia="A cooling centre is an air-conditioned public building, often a library, community hall or senior centre, "
        "opened to anyone who needs to escape dangerous heat. The need was shown in Chicago in July 1995, when five "
        "days of heat killed about 739 people more than usual, most of them old and poor, in flats without air "
        "conditioning or whose owners could not afford to run it, and who often kept their windows shut for fear of "
        "crime. The city's five cooling centres were not fully used, and its heat emergency warning came only on the "
        "last day. In the summer of 2003 a heat wave killed more than 70,000 people across Europe, almost 15,000 of "
        "them in France, and the next year France drew up a national heat wave plan with timely warnings and cooled "
        "rooms in centres for the elderly. Many cities now open cooling centres whenever dangerous heat is forecast.",
  strategy="A refuge from deadly heat keeps this city healthier and happier and makes it readier for disaster. It needs "
           "power.",
  icon='A public hall doorway with a blue snowflake sign over it and an old man with a cane stepping in out of a red '
       'blaze of sun. Cool blue, white and hot red.',
  splash=None)

# ------------------------------------------------------------------ Suburbia (Atomic, cost column 85)
B(key='HZ_ZONING_BOARD', kind='REG', name='Zoning Board', tech=SU, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_CITY_COUNCIL']))],
  eff=[('CommerceChanges', commerce(4))], props=[('AIR_POLLUTION', -5)], prep=2, flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+4 gold, -5 air pollution per turn, Preparedness 2; needs a City Council',
  pedia="Zoning divides a city into districts and decides what may be built in each: houses here, shops there, "
        "factories somewhere else, and how high and how bulky. New York adopted the first citywide zoning code in the "
        "United States in 1916, chiefly to stop huge buildings from blocking light and air from the streets, and in "
        "1926 the Supreme Court upheld zoning in a case from the village of Euclid, Ohio, so that single-use zoning is "
        "still called Euclidean. Districts reserved for single-family houses gave the suburbs their shape, and critics "
        "blame them for sprawl and racial segregation; one of the first American zoning laws, Modesto's of 1885, was "
        "aimed at the Chinese laundries of its Chinatown. Zoning also keeps homes off dangerous ground: since 1968 "
        "American towns that want federal flood insurance must restrict building on their flood plains.",
  strategy="Keeping factories away from homes and houses off flood plains earns gold, cleans the air and makes this "
           "city readier for disaster. It needs a City Council.",
  icon='A city map divided into neatly coloured zones of yellow, red and grey, with a rubber stamp pressing down on '
       'it. Yellow, brick red and slate grey.',
  splash=None)

B(key='HZ_ADVENTURE_PLAYGROUND', kind='REG', name='Adventure Playground', tech=SU, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_ELEMENTARY_SCHOOL']))],
  eff=[('iHappiness', 2)], props=[('EDUCATION', 4), ('CRIME', -4)], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+2 happiness, +4 education, -4 crime per turn; needs an Elementary School',
  pedia="The Danish landscape architect Carl Theodor Sorensen noticed that children preferred heaps of scrap to the "
        "tidy playgrounds he designed, and in 1931 he proposed a junk playground in which children could build, dig "
        "and shape a world of their own. The first opened in 1943 at Emdrup in Copenhagen, during the German "
        "occupation, with loose timber, tools and scrap and a trained leader instead of fixed swings and slides. In "
        "1946 the English landscape architect Marjory Allen, Lady Allen of Hurtwood, popularised the idea in a book "
        "called Why Not Use Our Bomb Sites Like This?, and in Britain such places were named adventure playgrounds to "
        "make them acceptable to the councils. Staffed by playworkers, they spread across Europe, and about a thousand "
        "exist, most of them in England, Denmark, France, Germany, the Netherlands and Switzerland.",
  strategy="Children who build their own world are happier, learn more and stay out of trouble. It needs an Elementary "
           "School.",
  icon='A ramshackle children\'s fort of planks and old doors with a rope ladder and a small flag on top. Weathered '
       'wood brown, rope tan and a bright red flag.',
  splash=None)

B(key='HZ_LEVITTOWN', kind='WW', name='Levittown', tech=SU, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 9)])]), ('PrereqInCityBuildings', blist(['BUILDING_HZ_ZONING_BOARD']))],
  eff=[('iPopulationgrowthratepercentage', -20), ('CommerceChanges', commerce(8)),
       ('BuildingHappinessChanges', bhappy([('BUILDING_HOUSING_SUBURBS', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('AIR_POLLUTION', 5), ('TOURISM', 2)], flav=[('GROWTH', 6), ('GOLD', 3)],
  nuke=True,
  summary='city grows 20 percent faster, +8 gold, every city with Housing (Suburbs) +1 happiness, +5 air pollution, '
          'Great Engineer points; needs pop 10 and a Zoning Board',
  pedia="On Long Island, east of New York City, the builders Levitt and Sons put up 17,447 houses between 1947 and "
        "1951 for veterans returning from the Second World War. The work ran like an assembly line in reverse: the "
        "house was broken into 26 steps, each done by its own crew moving from one concrete slab to the next with "
        "pre-cut timber, and by July 1948 about thirty houses were finished a day. A house cost about 8,000 dollars, "
        "and with veterans' benefits and mortgages insured by the Federal Housing Administration a family needed only "
        "about 400 dollars to move in. Levittown became the pattern of the American mass suburb. It was also a pattern "
        "of exclusion: clause 25 of its first leases barred anyone other than members of the Caucasian race, and the "
        "town was not integrated until long after the Supreme Court had declared such covenants unenforceable in "
        "1948.",
  strategy="Houses for all at assembly-line speed: this city grows faster and earns gold, every city with Housing "
           "(Suburbs) is happier, and the commuters' cars foul the air. It needs a Zoning Board.",
  icon='Rows of identical small white houses with pitched roofs along a curving street, one young tree in each front '
       'yard. White, grey roofs and fresh green.',
  splash='Long Island, 1949: a sunny new suburb of identical small white houses with steep grey roofs stretches along '
         'curving streets into the distance; in the foreground a crew unloads pre-cut timber from a truck onto a fresh '
         'concrete slab, a young family with a baby carriage stands on a new lawn, and a row of parked cars gleams '
         'beside saplings. Bright white, roof grey, lawn green and blue sky.')

# ------------------------------------------------------------------ Home Automation (Information, cost column 93)
B(key='HZ_TELECARE_CENTRE', kind='REG', name='Telecare Centre', tech=HO, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_TELEPHONE_NETWORK', 'BUILDING_COMPUTER_NETWORK']))],
  eff=[('iHealth', 2), ('iHappiness', 2)], props=[], prep=2, flav=[('GROWTH', 4)],
  summary='+2 health, +2 happiness, Preparedness 2; needs power and a Telephone Network or Computer Network',
  pedia="Telecare helps old, sick or disabled people to live safely in their own homes. An alarm button worn by the "
        "person, and sensors that notice a fall, smoke, a flood, a gas leak or a person with dementia leaving the "
        "house, send a signal through a unit in the home to a monitoring centre staffed day and night, whose operators "
        "call a relative, a doctor or the emergency services. In England the Department of Health published Building "
        "Telecare in England in 2005, with a grant for councils, and in May 2008 the Whole System Demonstrator trial, "
        "then the largest randomised trial of its kind, began with 6,191 patients in Newham, Kent and Cornwall. Its "
        "telehealth results showed fewer deaths and less use of hospitals; its findings on telecare were promised but "
        "never published, and one analysis judged telecare on its own not to be cost-effective.",
  strategy="Alarms and sensors that summon help keep this city's people healthier and happier and make it readier for "
           "disaster. It needs power and a Telephone Network or a Computer Network.",
  icon='A wristband alarm with a glowing red button sending signal arcs to a small monitoring headset. Soft white, '
       'signal red and calm teal.',
  splash=None)

# ------------------------------------------------------------------ Grown Architecture (Nanotech, cost column 109)
B(key='HZ_MYCELIUM_HABITAT', kind='REG', name='Mycelium Habitat', tech=GA, adv='ADVISOR_GROWTH', cats=SURFACE,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 2), ('iHappiness', 2), ('iMaintenanceModifier', -10)], props=[], prep=10,
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='Moon and Mars: +2 health, +2 happiness, -10 percent maintenance, Preparedness 10',
  pedia="Carrying a house to Mars is costly; growing one there may not be. In 2018 NASA's Innovative Advanced Concepts "
        "programme funded a study at its Ames Research Center of habitats grown at their destination from fungal "
        "mycelium, the branching, thread-like body of a fungus. A light shell would be landed with dried feedstock and "
        "dormant fungus inside, then moistened and warmed until the mycelium filled it, and heated again to stop the "
        "growth. Regolith or water could be packed around it against radiation, dark melanised fungi might absorb some "
        "of it, and the dormant mycelium could later be woken to repair or extend the walls. At the end of its life "
        "the material would become fertiliser for the colony's farms. A colony district grown this way is "
        "extrapolation; nothing of the kind has yet been built off the Earth.",
  strategy="Walls grown on the spot that can heal themselves make a lunar or Martian city much readier for disaster, "
           "healthier, happier and cheaper to run. Space buildings cannot be bought with gold.",
  icon='A pale domed habitat with a fibrous white surface like a mushroom cap, half buried in red regolith, a warm '
       'light glowing at its round door. Fungal white, Mars red and amber.',
  splash=None)

B(key='HZ_MYCELIUM_JOINERY', kind='REG', name='Mycelium Joinery', tech=GA, adv='ADVISOR_GROWTH', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappinessPercentPerPopulation', 5), ('YieldChanges', yields(0, 5))], props=[],
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='orbital cities: happiness of 5 percent of the population, +5 production',
  pedia="In an orbital city every chair, partition and panel launched from a planet costs fuel. Mycelium offers "
        "another way: on Earth the thread-like body of fungi is already grown through a filler in moulds to make light "
        "bricks and panels, and separate pieces can be joined by letting living mycelium knit them together before "
        "it is dried. A joinery of this kind would grow furniture, inner walls and insulation for a habitat from its "
        "own plant waste, shaped to the curved floors of a spinning hull, and return them to the farms as compost when "
        "the residents want something new. Nothing of the sort has yet been built in space; it is the joiner's old "
        "trade carried on with a living material.",
  strategy="Grown furniture and inner walls make an orbital city feel like home, adding happiness that grows with its "
           "population, and turn its waste into useful material. Space buildings cannot be bought with gold.",
  icon='A smooth cream-coloured chair grown from mycelium, its surface showing fine white threads, floating in a round '
       'habitat window with stars behind. Cream, white and deep space blue.',
  splash=None)

B(key='HZ_LIVING_ROOT_BRIDGES', kind='WW', name='Living Root Bridges', tech=GA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 11)])]), ('bRiver', 1),
                             ('PrereqOrFeature', features(['FEATURE_JUNGLE', 'FEATURE_BAMBOO', 'FEATURE_FOREST']))],
  eff=[('CommerceChanges', commerce(0, 0, 10))] + culture_doubling(1) +
      [('iAreaHealth', 2), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_LIVING_BUILDINGS', (0, 0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 8), ('AIR_POLLUTION', -20)], flav=[('CULTURE', 5), ('GROWTH', 4)],
  nuke=True,
  summary='+10 culture (doubles), +2 health in every city of the continent, every Living Buildings +2 culture, -20 air '
          'pollution, Great Engineer points; needs pop 12, a river and woodland nearby',
  pedia="In the wet hills of Meghalaya in north-east India, Khasi and Jaintia villagers have long built bridges that "
        "grow. They lead the pliable aerial roots of the rubber fig, Ficus elastica, across a stream, sometimes "
        "through the split trunks of areca palms or along a frame of wood or bamboo, and tie and twist them together as "
        "they thicken. A bridge can take up to fifteen years to become usable and may then last for centuries. The "
        "longest known, near Pynursla, spans more than 50 metres, and the double-decker bridge at Nongriat is thought "
        "to be about two hundred years old. The Scottish geographer Henry Yule described such bridges with "
        "astonishment in 1844. Architects who now grow load-bearing structures from living trees cite them as their "
        "oldest precedent: a structure that is planted, tended and handed down like a garden.",
  strategy="Bridges that grow stronger as they age bring lasting culture, cleaner air and better health to the whole "
           "continent, and every Living Buildings you own adds culture. It needs a river and woodland nearby.",
  icon='A bridge of thick twisted living roots arching over a rushing stream between two mossy banks. Root brown, moss '
       'green and white water.',
  splash='A misty rainforest gorge in Meghalaya: a double-decker bridge of thick, twisted living fig roots spans a '
         'clear turquoise stream over smooth boulders, ferns and moss on every root, a Khasi villager with a cane '
         'basket on her back crossing the upper span while children wade below. Deep greens, root brown, turquoise '
         'water and soft white mist.')

# ---------------------------------------------------------------- re-home proposals
# tools\rehome_check.py does not know the round-8 technologies (exit 3, "unknown technology"); every verdict below was
# taken with a PROXY: the live or round-7 technology with the same cost_col as the round-8 one (2026-11-15).
REHOME = [
    ('BUILDING_APPLIANCE_STORE', 'building', 'TECH_CONSUMERISM', HA,
     'The Appliance Store sells home appliances (its pedia: "Home appliances are electrical/mechanical machines..."). '
     'rehome_check.py with proxy TECH_RADIO (cost_col 70 = Home Appliances): VERDICT: SAFE-EARLIER (column 74 -> 70; '
     'nothing stranded; it still waits for its Shopping District at column 74)'),
    ('BUILDING_LIVING_BUILDINGS', 'building', 'TECH_EVOLVED_CONSTRUCTION', GA,
     'Living Buildings are "composed of biological material" (its pedia): grown architecture itself. rehome_check.py '
     'with proxy TECH_DESIGNER_MICROBIOLOGY (cost_col 109 = Grown Architecture): VERDICT: SAFE-EARLIER (column 114 -> '
     '109; nothing stranded; it still needs a Megatower)'),
    ('BUILDING_SMART_HOME_DISTRICT', 'building', 'TECH_NANOTECH_LIFESTYLE', HO,
     'The Smart Home District is a neighbourhood of automated homes (its pedia: "walls, windows and appliances form a '
     'single cooperating machine"). rehome_check.py with proxy TECH_HZ_STREAMING_MEDIA (cost_col 92, the prerequisite '
     'of Home Automation at 93): VERDICT: SAFE-EARLIER (column 99 -> 92.5; nothing stranded)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'John Harington', 'English courtier, 1560-1612; flushing privy at Kelston, The Metamorphosis of Ajax (1596)'),
    ('UNIT_GREAT_ENGINEER', 'Alexander Cumming', 'Scottish watchmaker, 1733-1814; first patent for a flush toilet with an S-trap (1775)'),
    ('UNIT_GREAT_ENGINEER', 'Joseph Bramah', 'English engineer, 1748-1814; flap-valve water closet patent (1778), lock, hydraulic press'),
    ('UNIT_DOCTOR', 'Kitty Wilkinson', 'Liverpool wash-house pioneer, 1785-1860; washed the clothes of her neighbours in the cholera of 1832'),
    ('UNIT_MERCHANT', 'Titus Salt', 'English mill owner, 1803-1876; built the model village of Saltaire'),
    ('UNIT_SCIENTIST', 'Ellen Swallow Richards', 'American chemist, 1843-1911; sanitary engineering and domestic science'),
    ('UNIT_GREAT_ENGINEER', 'Hubert Cecil Booth', 'English engineer, 1871-1955; one of the first powered vacuum cleaners (1901)'),
    ('UNIT_GREAT_ENGINEER', 'Willis Carrier', 'American engineer, 1876-1950; the first modern air-conditioning system (1902)'),
    ('UNIT_ARTIST', 'Hermann Muthesius', 'German architect, 1861-1927; moving spirit of the Deutscher Werkbund (1907)'),
    ('UNIT_GREAT_ENGINEER', 'Margarete Schuette-Lihotzky', 'Austrian architect, 1897-2000; designed the Frankfurt kitchen (1926)'),
    ('UNIT_ARTIST', 'Carl Theodor Sorensen', 'Danish landscape architect, 1893-1979; proposed the junk playground (1931)'),
    ('UNIT_GREAT_STATESMAN', 'Marjory Allen', 'Lady Allen of Hurtwood, English landscape architect and child-welfare campaigner, 1897-1976'),
]

HINTS = [
    "The Deutscher Werkbund needs Glazier's Shops and Valve Closets in your realm and makes every one of them earn more; "
    "it is the Home's capstone, and units trained in its city carry the Home's tradition.",
    "Saltaire makes every Public Wash House you own a source of happiness, the Frankfurt Kitchen cheers every city with "
    "apartments or housing projects, and Levittown does the same for the suburbs.",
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
    return e.get('cats', EARTH) != EARTH


def all_props(e):
    p = list(e['props'])
    if USE_PREPAREDNESS and e.get('prep'):
        p.append(('HZ_PREPAREDNESS', e['prep']))
    return p


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (guide 4.3, NT capstone_tag_NT.md)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + THREAD)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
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
          ('iHurryCostModifier', 10000 if space else 100)]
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
        L.append(('iConquestProb', 66 if space else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    p = all_props(e)
    if p:
        L.append(('PropertyManipulators', props(p)))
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
    return sorted(PLAN_CO, key=lambda x: float(PLAN_CO[x]['x_new']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CO[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CO if t not in TECHS] + [t for t in TECHS if t not in PLAN_CO]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CO (round 8 "Crescendo", thread "the Home"): domestic life and city services - '
           '%d ordinary buildings (%d of them for space cities), %d World Wonders, %d National Wonder -->' % (
               n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CO, 'Modules', 'Horizons', 'Horizons_CO_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CO, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CO_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CO, 'techs_CO.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CO[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CO, 'art_CO.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CO, 'rehome_CO.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CO, 'gp_names_CO.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CO, 'hints_CO.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints; '
          'USE_PREPAREDNESS=%s USE_TRADITION=%s'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS), USE_PREPAREDNESS, USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-28s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
