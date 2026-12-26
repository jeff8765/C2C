# -*- coding: ascii -*-
"""Generator for Horizons batch CC (round 8 "Crescendo"): the thread "the Cloud" - weather and climate.

    python gen_cc.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CC_CIV4BuildingInfos.xml     ordinary buildings, World Wonders, the capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_CC_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CC.tsv, art_CC.tsv, rehome_CC.tsv, gp_names_CC.tsv, hints_CC.json
Edit here and re-run; never hand-edit the generated files. notes_CC.md is written by hand.

Switches (guide 3.4 and 4.3):
  USE_PREPAREDNESS  the PROPERTY_HZ_PREPAREDNESS sources of batch YP (off = the sources are left out)
  USE_TRADITION     the capstone's FreePromoTypes PROMOTION_HZ_TRADITION_CLOUD of batch NT
"""
import io, json, os, sys

USE_PREPAREDNESS = True
USE_TRADITION = True

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH_DIR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BATCH_DIR))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
EARTH = ['MAPCATEGORY_EARTH']
MARS = ['MAPCATEGORY_MARTIAN']
WORLDS = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC']
CAPSTONE = 'HZ_CAPSTONE_CLOUD'
TRADITION = 'PROMOTION_HZ_TRADITION_CLOUD'


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CC' and d.get('round') == '8':
            rows[d['type']] = d
    return rows


PLAN_CC = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CC[tech]['cost_col'])] * MULT[kind]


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


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


WR, RG, CL, AC, UA, SG, PC = ('TECH_HZ_WIND_ROSE', 'TECH_HZ_RAIN_GAUGES', 'TECH_HZ_CLIMATOLOGY',
                              'TECH_HZ_ATMOSPHERIC_CHEMISTRY', 'TECH_HZ_UPPER_AIR_SOUNDINGS',
                              'TECH_HZ_SOLAR_GEOENGINEERING', 'TECH_HZ_PLANETARY_CLIMATE_ENGINEERING')
PORTS = ['BUILDING_HARBOR', 'BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT',
         'BUILDING_OCEAN_ADMINISTRATION']
PREP = 'HZ_PREPAREDNESS'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[WR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GOLD:2;FLAVOR_GROWTH:2', 'bGoodyTech:1',
    'Vitruvius, De architectura I.6.4 (about 30-15 BC), trans. M. H. Morgan, The Ten Books on Architecture (1914), '
    'Project Gutenberg ebook 20239',
    "Sailors, herders and farmers everywhere gave their winds names, and many peoples counted them by the quarters of "
    "the sky. The Greeks set them in order around the whole horizon. Aristotle's Meteorologica, written about 340 BC, "
    "placed ten or twelve winds in a circle, and early in the third century BC Timosthenes of Rhodes, admiral and chief "
    "pilot of Ptolemy II, fixed a rose of twelve winds and tied each one to a people who lived in its direction, "
    "so that a wind also named a course. In Athens the octagonal Tower of the Winds, credited to Andronikos of Kyrrhos "
    "and usually dated to about 50 BC, carved one wind on each of its eight sides, and a bronze Triton on its roof "
    "turned to show which one was blowing. Vitruvius told the builders of towns to lay out their streets between the "
    "winds. Knowing which wind comes in which season of the calendar gave seamen their passages across the Indian "
    "Ocean, and with them the Drug Trade in pepper, incense and medicines; written down as signs and sayings, the same "
    "knowledge became Weather Lore.",
    '"Some have held that there are only four winds... But more careful investigators tell us that there are eight." '
    '- Vitruvius',
    "Wind Rose lets your towns lay out a Square of the Winds for health and learning, and opens the way to Weather Lore "
    "and the Drug Trade.",
    'A circular wind rose of twelve points carved in pale stone, the north point marked by a small bronze arrow. '
    'Sandstone beige, bronze and sky blue.')
TECHS[RG] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', '',
    'Kautilya, Arthashastra, book II, chapter 24 "The Superintendent of Agriculture", trans. R. Shamasastry (1915), '
    'as given by wisdomlib.org (Kautilya Arthashastra)',
    "A harvest can be foretold, and taxed, by how much rain has fallen. India's Arthashastra, the old treatise on "
    "statecraft, has the officials of the state storehouse measure the rain and lists how much each region should "
    "expect. In 1247 the Song mathematician Qin Jiushao described basins for catching rain and snow and worked out "
    "rainfall from them in his Mathematical Treatise in Nine Sections. In 1441 King Sejong of Joseon ordered the royal "
    "office of astronomy and weather to make a standard iron gauge, the cheugugi, and in 1442 every provincial "
    "governor was told to set up an identical gauge in the "
    "courtyard of his office, so that the rain of the whole kingdom was measured in the same way and written into the "
    "royal records. In England Christopher Wren and Robert Hooke built a self-emptying tipping-bucket gauge in 1662, and "
    "Richard Towneley kept a record of the rain from 1677 to 1694. Rainfall written down as numbers rather than "
    "remembered as a good or bad year is what Weather Forecasting was built on.",
    '"The quantity of rain that falls in the country of Jangala is 16 dronas; half as much more in moist countries..." '
    '- Kautilya, Arthashastra',
    "Rain Gauges brings the Rain Gauge Station, a small source of food, gold and Preparedness, and the Joseon Rain Gauge "
    "Network that puts one in every city; it leads to Weather Forecasting.",
    'A small cylindrical iron rain gauge standing on a square grey stone pedestal, a few drops falling into it. '
    'Iron dark grey, granite grey and rain blue.')
TECHS[CL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', '',
    'Edmond Halley, title of his paper in Philosophical Transactions of the Royal Society of London 16 (1686), '
    'pp. 153-168 (OpenAlex record of DOI 10.1098/rstl.1686.0026); a title used as an honest epigraph (DECISIONS_R8 '
    'rule 4)',
    "Weather is what happens on a given day; climate is what the averages of many years say. In 1686 Edmond Halley "
    "published a chart of the trade winds and monsoons of the tropical seas and tried to explain them by the heat of "
    "the Sun. From the 1720s the Royal Society, whose secretary James Jurin encouraged weather observing abroad, "
    "collected the weather diaries of correspondents in Britain and Scandinavia, and George Hadley, who for seven years "
    "interpreted such diaries for the Society, published in 1735 what Halley had missed: the turning of the Earth "
    "bends the air that flows towards the equator, so that the trade winds blow from the east. In 1780 the Elector "
    "Palatine Karl Theodor founded at Mannheim a society that sent identical instruments to observers from Greenland "
    "to the Urals and had them read three times a day at the same hours. In 1817 Alexander von Humboldt joined places "
    "of equal average temperature by lines, the isotherms, and showed that climate does not follow latitude alone. "
    "Averages kept long enough are what the Climate Models of a later age set out to explain.",
    '"An historical account of the trade winds, and monsoons, observable in the seas between and near the Tropicks, '
    'with an attempt to assign the physical cause of the said winds." - Edmond Halley, 1686',
    "Climatology brings the Climatological Station and the Societas Meteorologica Palatina, research and Preparedness "
    "from long records; it leads to Climate Models.",
    'A small globe crossed by three wavy isotherm lines, red near the equator shading to blue near the pole, with two '
    'curved trade-wind arrows over the ocean. Ocean blue, red and white.')
TECHS[AC] = (
    'ADVISOR_GROWTH', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:4', 'iHealth:1',
    'Roger Revelle and Hans E. Suess, "Carbon Dioxide Exchange Between Atmosphere and Ocean and the Question of an '
    'Increase of Atmospheric CO2 during the Past Decades", Tellus 9 (1957), pp. 18-27, the sentence on p. 19 (DOI '
    '10.3402/tellusa.v9i1.9075; read in the scanned PDF of the journal site tellusjournal.org)',
    "The air is a chemical system as well as a moving one. In 1930 the British mathematician Sydney Chapman explained "
    "how sunlight makes and unmakes the ozone layer high above the ground. In Los Angeles, Arie Haagen-Smit showed from "
    "1948 onwards that the city's smog was cooked by sunlight out of the exhaust of cars and industry, and the first "
    "controls on car exhaust followed his work. In March 1958 Charles David Keeling began measuring carbon dioxide on "
    "Mauna Loa in Hawaii; his curve has risen every year since. James Lovelock, who had built instruments for NASA to "
    "read the air of other planets, found man-made chlorofluorocarbons in the air from Britain to Antarctica in the "
    "early 1970s, and in 1974 Mario Molina and Sherwood Rowland warned that these gases would destroy ozone. The "
    "Antarctic ozone hole was reported in 1985, the Montreal Protocol of 1987 phased the gases out, and Paul Crutzen, "
    "Molina and Rowland shared the Nobel Prize in 1995. Knowing what is in the air made Ecological Engineering "
    "possible, and it told the instruments sent into the upper air what to look for.",
    '"...human beings are now carrying out a large scale geophysical experiment of a kind that could not have happened '
    'in the past nor be reproduced in the future." - Roger Revelle and Hans Suess',
    "Atmospheric Chemistry makes all your cities a little healthier and brings the Smog Control Board and the Mauna "
    "Loa Observatory; it leads to Ecological Engineering and Upper-Air Soundings.",
    'A glass sampling flask with a curling wisp of grey air inside and three small coloured molecule models (two '
    'spheres joined to one) floating above it. Glass white, smoke grey and ozone blue.')
TECHS[UA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2;FLAVOR_MILITARY:2', '',
    'Lewis Fry Richardson, Weather Prediction by Numerical Process (Cambridge University Press, 1922), preface, p. vii '
    '(Dover edition p. xi), as quoted by Peter Lynch, The Emergence of Numerical Weather Prediction (2006), chapter 1',
    "Weather is made in three dimensions, but until about 1900 almost every observation was taken at the ground. "
    "Meteorologists sent instruments up on kites and then on unmanned balloons that carried recording thermometers and "
    "barometers and were picked up wherever they fell. From such flights near Paris Leon Teisserenc de Bort announced "
    "in 1902, at almost the same time as Richard Assmann in Berlin, that above about eleven kilometres the temperature "
    "stops falling: the stratosphere. Vilhelm Bjerknes and his school in Bergen described air masses and the fronts "
    "between them from 1919, and in the 1920s Wasaburo Oishi, launching balloons at Tateno in Japan, found the strong "
    "westerly winds high over his country now called the jet stream. On 30 January 1930 Pavel Molchanov flew a "
    "radiosonde that radioed its readings back as it rose, and in time about thirteen hundred stations released them "
    "twice a day. Upper-air data made computed forecasts possible, and in 1961, rerunning such a model of the weather, "
    "Edward Lorenz found that tiny differences in the starting numbers grow until they change everything: the "
    "beginning of Chaos Theory.",
    '"Perhaps some day in the dim future it will be possible to advance the computations faster than the weather '
    'advances... But that is a dream." - Lewis Fry Richardson',
    "Upper-Air Soundings brings the Radiosonde Station, the Weather Forecast Office and the Bergen Geophysical "
    "Institute, the Cloud's capstone; it leads to Chaos Theory.",
    'A white weather balloon rising against a deep blue sky, a small box hanging from it on a long line with three '
    'radio arcs coming from it. White, deep blue and orange.')
TECHS[SG] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_SCIENCE:4', '',
    'Paul J. Crutzen, "Albedo Enhancement by Stratospheric Sulfur Injections: A Contribution to Resolve a Policy '
    'Dilemma?", Climatic Change 77 (2006), abstract (DOI 10.1007/s10584-006-9101-y; text read through the Semantic '
    'Scholar record)',
    "There are two ways to stop a planet warming from the gases already in its air: take the gases out, as Carbon "
    "Capture does, or reflect a little more sunlight back to space. The second was proposed in "
    "1974 by the Soviet climatologist Mikhail Budyko, who suggested a thin veil of sulphate droplets in the "
    "stratosphere such as large volcanic eruptions leave behind. In 1990 the British cloud physicist John Latham "
    "proposed brightening low clouds over the sea with a fine spray of seawater, and in 1991 the eruption of Mount "
    "Pinatubo in the Philippines showed the effect at full scale, cooling the globe by about half a degree for up to "
    "three years. In 2006 the Nobel laureate Paul Crutzen called for serious research, while insisting that cutting "
    "emissions was by far the better way. Reflecting sunlight would not stop the oceans turning more acid, would have "
    "to be kept up for generations and would change rain as well as heat, so who may decide to use it is argued over "
    "by scientists and governments; only small field trials have been made. Steering the sunlight that reaches a "
    "region is a step towards Weather Control.",
    '"By far the preferred way to resolve the policy makers\' dilemma is to lower the emissions of the greenhouse '
    'gases." - Paul Crutzen',
    "Solar Geoengineering brings the Cloud Brightening Station for coastal cities and the Cloud-Brightening Fleet, "
    "which makes all your cities healthier; it leads to Weather Control.",
    'A blue Earth seen from space with a faint thin white veil over part of it, and a few golden sun rays turning back '
    'from the veil into space. Ocean blue, white and gold.')
TECHS[PC] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:6;FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:2', '',
    'Samaneh Ansari, Edwin S. Kite, Ramses Ramirez, Liam J. Steele and Hooman Mohseni, "Feasibility of keeping Mars '
    'warm with nanoparticles", Science Advances 10 (2024), eadn4650, abstract, first sentence',
    "Mars was once warmer and wetter, and its ground still holds a great deal of ice, so the first step in making it "
    "habitable is to warm it. In 1973 Carl Sagan suggested darkening the polar caps so that they would absorb more "
    "sunlight. In 1991 Christopher McKay, Owen Toon and James Kasting showed how factories of potent fluorine-bearing "
    "greenhouse gases could start a warming that would release the carbon dioxide frozen in the ground, and in 2005 "
    "Margarita Marinova, McKay and Hiroshi Hashimoto worked out which gases would do it best. In 2018 Bruce Jakosky and "
    "Christopher Edwards found that the carbon dioxide still within reach on Mars could not thicken its air enough by "
    "itself. Newer schemes warm by other means: Robin Wordsworth and colleagues proposed in 2019 that a layer of silica "
    "aerogel could keep the ground beneath it warm enough for liquid water, and in 2024 Samaneh Ansari, Edwin Kite and "
    "colleagues calculated that nanorods made from Martian materials could warm the planet thousands of times more "
    "effectively than the best gases. Engineering a world's climate is the physical half of Paraterraforming and of "
    "terraforming itself; Weather Control was its rehearsal on Earth.",
    '"One-third of Mars\' surface has shallow-buried H2O, but it is currently too cold for use by life." - Samaneh '
    'Ansari and colleagues',
    "Planetary Climate Engineering brings warming works and a climate office to your cities on Mars and the other "
    "worlds; it leads to Paraterraforming.",
    'The planet Mars seen whole, its upper half rust red and its lower half turning green and blue, with a thin bright '
    'line of atmosphere around the limb. Rust red, green and pale blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# cats = map categories (Earth unless given); space = True for buildings off Earth (iHurryCostModifier 10000)
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Wind Rose (Classical, cost column 36)
B(key='HZ_SQUARE_OF_THE_WINDS', kind='REG', name='Square of the Winds', tech=WR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_STONE', 'BONUS_MARBLE']))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 1, 1))],
  props=[('EDUCATION', 2)], flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='+1 health, +1 research, +1 culture, +2 education; needs Stone or Marble',
  pedia="Vitruvius, writing for the builders of Roman towns, gave the winds a whole chapter. Cold winds, he wrote, are "
        "disagreeable, hot winds enervating and moist winds unhealthy, so the streets should be laid out between the "
        "winds rather than along them. To find their directions he told the surveyor to set a level marble table in "
        "the middle of the town, mark on it the shadow of a pointer in the morning and the afternoon, and draw the "
        "winds around it. Some towns kept such a circle where everyone could see it. In Thugga, the Roman city of "
        "Dougga in today's Tunisia, a small square between the Temple of Mercury and the market takes its name from "
        "the great wind rose cut into its paving, with the names of twelve winds. Medieval sea charts later redrew the "
        "same circle as the compass rose.",
  strategy="A square that keeps the town's streets out of the unhealthy winds and shows every citizen the circle of "
           "the winds: a little health, research and culture. It needs Stone or Marble.",
  icon='A small paved town square seen from above with a large twelve-pointed wind rose cut into the paving stones. '
       'Pale limestone, sand and a touch of bronze.',
  splash=None)

# ------------------------------------------------------------------ Rain Gauges (Medieval, cost column 46)
B(key='HZ_RAIN_GAUGE_STATION', kind='REG', name='Rain Gauge Station', tech=RG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_COPPER_WARES', 'BONUS_BRONZE_WARES', 'BONUS_IRON_WARES']))],
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(1))],
  props=[(PREP, 2)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='+1 food, +1 gold, Preparedness +2 a turn; needs Copper, Bronze or Iron Wares',
  pedia="A rain gauge is the simplest of scientific instruments: a vessel of known width left in the open, and a rule "
        "to measure what it catches. What makes it useful is the record. Joseon Korea set its gauges on stone stands "
        "high enough to keep out splashing water, and its officials wrote down every fall of rain; the official "
        "measurements from the late eighteenth century onwards still survive. In England Christopher Wren and Robert "
        "Hooke built a gauge in 1662 that tipped and emptied itself at each measure of rain, and Richard Towneley kept "
        "a record of the rain from 1677 to 1694. The rain books of observatories, estates and parishes that followed "
        "told farmers when to sow, engineers how large to make their drains and bridges, and officials which "
        "districts were heading for a flood or a hungry year.",
  strategy="Measured rain means better-timed sowing, fairer taxes and an early warning of floods and droughts: a little "
           "food, more gold and some Preparedness. It needs metal wares.",
  icon='A plain metal cylinder rain gauge on a square stone stand in a courtyard, rain falling into it. Dark iron, grey '
       'stone and rain blue.',
  splash=None)

B(key='HZ_JOSEON_RAIN_GAUGE_NETWORK', kind='WW', name='Joseon Rain Gauge Network', tech=RG, adv='ADVISOR_GROWTH',
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 4)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_RAIN_GAUGE_STATION']))],
  eff=[('FreeBuilding', 'BUILDING_HZ_RAIN_GAUGE_STATION'), ('CommerceChanges', commerce(0, 3, 2))] + culture_doubling(1),
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 2)], flav=[('GROWTH', 5), ('SCIENCE', 4)], nuke=True,
  summary='a Rain Gauge Station in every city on Earth; +3 research, +2 culture (doubles), Great Scientist points; '
          'needs pop 5 and a Rain Gauge Station',
  pedia="Joseon Korea lived by its rice harvest, and the court wanted to know exactly how much rain each part of the "
        "kingdom received. In 1441 King Sejong ordered the Gwansanggam, the royal office of astronomy, the calendar "
        "and the weather, to make a standard rain gauge of iron. In 1442 the design was fixed for the whole "
        "country, and every provincial governor was ordered to set up an identical gauge, the "
        "cheugugi, in the courtyard of his office, on a stone stand high enough to keep out splashes, and to report "
        "the rain in the same measure. A graduated stone pillar in the stream of the capital, by the Supyo bridge, "
        "measured the height of the water. Centuries before Europe had anything like it, a whole kingdom measured its "
        "rain the same way. A gauge made for the provincial office of Gongju survives as a National Treasure of Korea.",
  strategy="The king's gauges in every province: a Rain Gauge Station appears in each of your cities on Earth, and this "
           "city gains research, lasting culture and Great Scientists. It needs a Rain Gauge Station.",
  icon='A dark iron rain gauge on a carved stone stand in front of a Korean palace hall with a curved tiled roof. '
       'Iron grey, granite, red pillars and green roof tiles.',
  splash='The courtyard of a Joseon provincial office in summer rain: a cylindrical iron rain gauge on a carved granite '
         'stand in the centre, a clerk in a black horsehair hat and white robe measuring the water with a graduated '
         'ruler while another writes the figure in a ledger under the eaves. Behind them the red pillars and curved '
         'grey-green tiled roof of the office hall, and green hills in the mist. Grey, red, white and rain-washed green.')

# ------------------------------------------------------------------ Climatology (Renaissance, cost column 60)
B(key='HZ_CLIMATOLOGICAL_STATION', kind='REG', name='Climatological Station', tech=CL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_RAIN_GAUGE_STATION']))],
  eff=[('CommerceChanges', commerce(0, 3)), ('YieldChanges', yields(1))],
  props=[('EDUCATION', 3), (PREP, 2)], flav=[('SCIENCE', 4), ('GROWTH', 2)],
  summary='+3 research, +1 food, +3 education, Preparedness +2 a turn; needs a Rain Gauge Station',
  pedia="A climatological station measures the same few things at the same hours every day, for as long as it can: "
        "the highest and lowest temperature, the rain, the damp of the air, the wind and the state of the sky. The "
        "first were private houses whose owners kept weather diaries, such as the naturalist Gilbert White at "
        "Selborne, who measured his rain from 1779. In time the instruments were made alike and set alike: "
        "thermometers came to hang in a white louvred box, the screen designed by the Scottish engineer Thomas "
        "Stevenson around 1864, which keeps off sun and rain but lets the air through. From such records the weather "
        "services drew up the averages of each place, and since 1935 thirty-year averages have served as the normals "
        "of climate. The normals tell an engineer how much rain a drain must carry, a farmer when the last frost is "
        "likely and a city how hot its summers run.",
  strategy="Long, careful records add research, a little food and education, and raise Preparedness. Several are "
           "needed for the Bergen Geophysical Institute. It needs a Rain Gauge Station.",
  icon='A white louvred instrument screen on legs on a lawn, with a rain gauge and a small wind vane beside it. White, '
       'grass green and grey.',
  splash=None)

B(key='HZ_SOCIETAS_METEOROLOGICA_PALATINA', kind='WW', name='Societas Meteorologica Palatina', tech=CL,
  adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_CLIMATOLOGICAL_STATION']))],
  eff=[('CommerceChanges', commerce(0, 6, 2))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 8)], flav=[('SCIENCE', 6), ('CULTURE', 2)], nuke=True,
  summary='+6 research, +2 culture (doubles), 2 Scientist slots, Great Scientist points, +8 education; needs pop 6 and '
          'a Climatological Station',
  pedia="In 1780 Karl Theodor, Elector Palatine, added a meteorological class to the academy of sciences of his "
        "capital, Mannheim: the Societas Meteorologica Palatina, with Johann Jakob Hemmer as its secretary. At the "
        "Elector's expense it sent identical, calibrated instruments - two thermometers, a barometer, a hygrometer and "
        "a compass for the variation of the needle - with instructions and printed forms to observers who agreed to "
        "read them at seven in the morning, two in the afternoon and nine at night, the Mannheim hours. Thirty-nine "
        "stations took part, most of them in Europe from Italy to Scandinavia and Russia, but also at Godthaab in "
        "Greenland, at Pyschminsk in the Urals and at Cambridge in Massachusetts. Its yearbooks, the Ephemerides, "
        "appeared from 1783 to 1795; after Hemmer's death in 1790 and the war that reached Mannheim in 1795 the society "
        "came to an end. Later meteorologists drew climate zones and weather maps from its numbers.",
  strategy="The first society to organise and publish weather observations from many countries brings research, "
           "Scientist slots and Great Scientists, and culture that grows with age. It needs a Climatological Station.",
  icon='An eighteenth-century brass barometer and thermometer mounted on a carved wooden board under the Palatine '
       'electoral crown. Brass, walnut brown and blue.',
  splash='A study in the electoral palace of Mannheim around 1785: a secretary in a powdered wig sorts a long table of '
         'printed observation forms arrived from many countries, beside wooden crates of identical barometers and '
         'thermometers packed in straw ready to be sent out, and a map of Europe with pins from Greenland to the Urals '
         'on the wall. Through a tall window the baroque palace courtyard and a grey sky. Warm wood, brass, paper white '
         'and powder blue.')

# ------------------------------------------------------------------ Atmospheric Chemistry (Atomic, cost column 85)
B(key='HZ_SMOG_CONTROL_BOARD', kind='REG', name='Smog Control Board', tech=AC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHealth', 1)],
  props=[('AIR_POLLUTION', -25)], flav=[('GROWTH', 4)],
  summary='-25 air pollution a turn, +1 health',
  pedia="Smog was first a word for coal smoke and fog together, and in December 1952 such a smog lay over London for "
        "five days and killed thousands of people; Parliament passed the Clean Air Act in 1956. Los Angeles had a "
        "different kind, a brown haze on sunny days with no coal fires to blame. From 1948 the Dutch-born chemist Arie "
        "Haagen-Smit of the California Institute of Technology showed that it was made by sunlight acting on unburned "
        "hydrocarbons and nitrogen oxides from car exhausts and industry. On that evidence California set up a board "
        "to control pollution from motor vehicles in 1960, the first emission control fitted to cars followed in "
        "1961, and in 1968 Haagen-Smit became the first chairman of the state's Air Resources Board. Boards like it "
        "measure the air, set limits for each source of pollution and enforce them.",
  strategy="Measuring and limiting what goes into the air keeps the city's air cleaner and its people healthier.",
  icon='A city skyline under a brown haze with a clear blue band above it, and a round gauge dial in front with its '
       'needle pointing to the green. Brown, blue, white and green.',
  splash=None)

B(key='HZ_MAUNA_LOA_OBSERVATORY', kind='WW', name='Mauna Loa Observatory', tech=AC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('iPrereqPopulation', 8),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_SMOG_CONTROL_BOARD',
                                                          'BUILDING_HZ_CLIMATOLOGICAL_STATION']))],
  eff=[('CommerceChanges', commerce(0, 6)), ('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SMOG_CONTROL_BOARD', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 10)], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=True,
  summary='+6 research, +10 percent research, every Smog Control Board +2 research, Great Scientist points, '
          '+10 education; needs pop 8 and a Smog Control Board or a Climatological Station',
  pedia="On 28 June 1956 the United States Weather Bureau opened an observatory on the northern flank of Mauna Loa, "
        "the great volcano of the island of Hawaii, at about 3,400 metres, far above local smoke and dust and in the "
        "middle of the Pacific. In March 1958 Charles David Keeling of the Scripps Institution of Oceanography began "
        "to measure carbon dioxide there continuously. Within a few years his record showed two things: a yearly "
        "breathing, as the plants of the northern hemisphere take up carbon dioxide in summer and give it back in "
        "winter, and beneath it a steady rise, from about 315 parts per million at the start to more than 400 in the "
        "2010s. The Keeling Curve became one of the best-known graphs in science. The observatory has also measured "
        "ozone and the sunlight reaching the ground since its early years.",
  strategy="The world's best-known record of the air brings research and Great Scientists here, and every Smog Control "
           "Board you own earns research. It needs a Smog Control Board or a Climatological Station.",
  icon='A small white observatory building with a tall instrument tower on a black lava slope, a rising saw-toothed '
       'red curve drawn in the sky above. Lava black, white and red.',
  splash='The Mauna Loa Observatory at dawn: low white buildings and a tall lattice sampling tower on a field of black '
         'lava at the edge of the clouds, the great dome of the volcano rising behind and the Pacific far below under '
         'a sea of cloud. A scientist in a 1950s jacket carries glass sampling flasks across the lava, and a faint '
         'saw-toothed red line climbs across the dawn sky like a graph. Black, white, rose and deep blue.')

# ------------------------------------------------------------------ Upper-Air Soundings (Atomic, cost column 85)
B(key='HZ_RADIOSONDE_STATION', kind='REG', name='Radiosonde Station', tech=UA, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_METEOROLOGY_LAB', 'BUILDING_HZ_CLIMATOLOGICAL_STATION']))],
  eff=[('CommerceChanges', commerce(0, 4)), ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 2)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('MILITARY', 1)],
  summary='+4 research, +3 education, +2 experience for air units built here; needs a Meteorology Lab or a '
          'Climatological Station',
  pedia="An hour before midnight and noon by Greenwich time, about thirteen hundred stations around the world fill a "
        "balloon with hydrogen or helium and let it go with a radiosonde hanging beneath it, a light box of sensors and "
        "a radio transmitter. As the balloon climbs, for an hour or two and to thirty kilometres or more, the sonde "
        "sends down temperature, pressure and humidity, and the drift of the balloon gives the wind at every height "
        "until it bursts. The first was flown by Pavel Molchanov on 30 January 1930, and by the Second World War they "
        "were in regular use. The soundings are the backbone of the maps of the upper air from which forecasters start "
        "their models and airlines plan their routes.",
  strategy="Balloons into the upper air bring research and education, and air units built here start out knowing the "
           "winds aloft. It needs a Meteorology Lab or a Climatological Station.",
  icon='A white balloon rising from a small concrete launch hut, a little sensor box on a line beneath it sending '
       'radio arcs. White, concrete grey and orange.',
  splash=None)

B(key='HZ_WEATHER_FORECAST_OFFICE', kind='REG', name='Weather Forecast Office', tech=UA, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_RADIOSONDE_STATION', 'BUILDING_WEATHER_STATION']))],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(2)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[(PREP, 5)], flav=[('GROWTH', 4), ('GOLD', 2)],
  summary='Preparedness +5 a turn, +2 food, +2 gold, 1 Scientist slot; needs a Radiosonde Station or a Weather Station',
  pedia="A forecast office turns observations into warnings. The first public storm warnings were issued in Britain in "
        "1861 by Robert FitzRoy's Meteorological Department from reports sent by telegraph, and daily forecasts in "
        "the newspapers followed. Once radiosondes flew, forecasters drew charts of the upper air as well as of the "
        "ground, and from the 1950s computers ran the equations. A modern office, such as one of the 122 local "
        "offices of the United States National Weather Service, issues forecasts for its own area several times a "
        "day, and watches and warnings when storms, floods, heat or ice threaten. Its forecasters know the hills and "
        "valleys of their district and the people who must act on a warning: harbour masters, farmers, road crews and "
        "the emergency services.",
  strategy="Forecasts and warnings let a city prepare: a large step in Preparedness, more food from better-timed "
           "farming, gold from forecasts sold, and a Scientist slot. It needs a Radiosonde Station or a Weather Station.",
  icon='A weather map on a screen with isobars and a red storm symbol, a forecaster\'s hand pointing at it. Screen blue, '
       'white lines and storm red.',
  splash=None)

B(key=CAPSTONE, kind='NW', name='Bergen Geophysical Institute', tech=UA, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_RAIN_GAUGE_STATION', 3), ('BUILDING_HZ_CLIMATOLOGICAL_STATION', 2),
                                           ('BUILDING_HZ_RADIOSONDE_STATION', 1)]))],
  eff=[('CommerceChanges', commerce(0, 5, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_RAIN_GAUGE_STATION', (0, 1)),
                                               ('BUILDING_HZ_CLIMATOLOGICAL_STATION', (0, 1)),
                                               ('BUILDING_HZ_RADIOSONDE_STATION', (0, 1))]))],
  gp=('UNIT_SCIENTIST', 1), props=[('EDUCATION', 10), (PREP, 10)], flav=[('SCIENCE', 6), ('GROWTH', 3)], nuke=False,
  tradition=True,
  summary='capstone: every Rain Gauge Station, Climatological Station and Radiosonde Station +1 '
          'research; +5 research, +3 culture, +10 education, Preparedness +10 a turn, Great Scientist points, Tradition '
          'of the Cloud for units trained here; needs 3 Rain Gauge Stations, 2 Climatological Stations, 1 Radiosonde '
          'Station',
  pedia="In 1904 the Norwegian physicist Vilhelm Bjerknes set out a plan to make forecasting a branch of physics: "
        "observe the present state of the atmosphere well enough, apply the laws of motion and heat, and compute the "
        "next state. In 1912 he became the first director of the new Geophysical Institute at Leipzig, and in 1917, in "
        "the middle of the First World War, he returned to Norway and founded the Geophysical Institute in Bergen. "
        "Around him gathered young assistants, among them his son Jacob, Halvor Solberg, Tor Bergeron, Carl-Gustaf "
        "Rossby, Sverre Petterssen and Erik Palmen. Drawing weather maps in great detail, they found the sharp "
        "boundaries between warm and cold air masses, which they called fronts, and described how the storms of the "
        "middle latitudes are born and die. Their forecasting office became a weather bureau in 1919, and the methods "
        "of the Bergen school were carried by its pupils to weather services around the world.",
  strategy="The academy of the Cloud: every Rain Gauge Station, Climatological Station and Radiosonde Station you own "
           "earns more research, and this city gains Preparedness, education and Great Scientists%s. A National "
           "Wonder; it needs several of those stations." % (
               ', and ships built here carry the Tradition of the Cloud' if USE_TRADITION else ''),
  icon='A heraldic shield showing a cold front drawn as a blue line with triangles and a warm front as a red line with '
       'half-circles, over a stylised Norwegian sea. Blue, red and white.',
  splash='A bright drawing office in Bergen around 1920: young meteorologists in waistcoats bend over a long table '
         'covered with a hand-drawn weather map of the North Atlantic, blue and red front lines sweeping round a '
         'storm, while an older bearded professor points to it. Through tall windows the harbour of Bergen with its '
         'wooden quay houses, fishing boats and low rain clouds over the mountains. Warm wood, paper white, ink blue '
         'and red.')

# ------------------------------------------------------------------ Solar Geoengineering (Nanotech, cost column 107)
B(key='HZ_CLOUD_BRIGHTENING_STATION', kind='REG', name='Cloud Brightening Station', tech=SG, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bWater', 1), ('PrereqOrBuildings', blist(PORTS))],
  eff=[('YieldChanges', yields(6)), ('iHealth', 3)],
  props=[], flav=[('GROWTH', 5)],
  summary='+6 food, +3 health; coastal, needs a harbor or a later port',
  pedia="Clouds over the sea are whiter when their droplets are many and small, and the exhaust of ships already draws "
        "bright lines of such cloud across satellite pictures of the ocean. In 1990 the British cloud physicist John "
        "Latham proposed doing the same on purpose with a fine mist of seawater: the salt crystals left when the spray "
        "dries seed extra droplets, and the brighter cloud reflects more sunlight before it reaches the water. Small "
        "field trials began in the 2020s over Australia's Great Barrier Reef, where scientists sprayed seawater to see "
        "whether brighter clouds could shade and cool the corals in a hot summer. How much cooling such spraying gives, "
        "and what it does to rain downwind, is still being measured. A station of this kind would shade the reefs, "
        "fisheries and beaches of its own stretch of coast.",
  strategy="Brighter clouds over a hot coast shade its reefs and fisheries: more food and health for a coastal city. It "
           "needs a harbor or a later port.",
  icon='A row of fine white spray plumes rising from nozzles on a pier into a low bright white cloud over a turquoise '
       'sea. Turquoise, white and pale grey.',
  splash=None)

B(key='HZ_CLOUD_BRIGHTENING_FLEET', kind='WW', name='Cloud-Brightening Fleet', tech=SG, adv='ADVISOR_GROWTH',
  sizes=(3, 0, 1, 3), gates=[('bWater', 1), ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', 11)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_CLOUD_BRIGHTENING_STATION']))],
  eff=[('iGlobalHealth', 2), ('YieldChanges', yields(10))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2)], flav=[('GROWTH', 6), ('PRODUCTION', 2)], nuke=True,
  summary='+2 health in all your cities, +10 food here, Great Engineer points; coastal, needs pop 12 and a Cloud '
          'Brightening Station',
  pedia="To cool the whole planet rather than one coast, John Latham and the engineer Stephen Salter designed a fleet "
        "of about 1,500 unmanned ships that would cruise the oceans spraying seawater into the low clouds. Their "
        "published design of 2008 drives each ship with Flettner rotors, tall spinning cylinders that turn the wind "
        "into thrust, and sends the spray up through very fine nozzles. Because the brightened clouds last only days, "
        "such a fleet could be turned down quickly if its effects were not wanted, but its designers and their critics "
        "agree that it would also shift rainfall, and that it would do nothing for the acid in the sea. No such fleet "
        "has been built. Here one sails, steered from a single port by an office answerable to the nations of the world.",
  strategy="A fleet that cools the whole world a little: every city you own is healthier, and this port gains food and "
           "Great Engineers. It needs a Cloud Brightening Station.",
  icon='A sleek unmanned ship with three tall white spinning rotor cylinders, a plume of white spray rising from its '
       'stern into a bright cloud. White, sea blue and silver.',
  splash='Open ocean under a hot sky: a line of sleek unmanned ships, each with three tall white rotor cylinders, '
         'stretching to the horizon, every one sending a fine white plume of spray up into a field of low clouds that '
         'shine brighter and whiter than the clouds beyond. In the foreground waves and flying spray, far behind a '
         'coastal port with a control tower. Deep blue sea, brilliant white and silver.')

# ------------------------------------------------------------------ Planetary Climate Engineering (Transhuman, cost column 120)
B(key='HZ_AEROGEL_WARMING_CANOPY', kind='REG', name='Aerogel Warming Canopy', tech=PC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), cats=MARS, space=True,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_MARTIAN']))],
  eff=[('YieldChanges', yields(25)), ('iHealth', 2)],
  props=[], flav=[('GROWTH', 6)],
  summary='Mars: +25 food, +2 health; needs the Martian colony core',
  pedia="In 2019 Robin Wordsworth, Laura Kerber and Charles Cockell proposed warming patches of Mars without changing "
        "the whole planet. Silica aerogel, a solid that is almost all air, lets visible light through but blocks "
        "ultraviolet and holds in heat, as the glass of a greenhouse does. Laid over icy ground, a thin layer could "
        "keep the soil beneath it warm enough for liquid water without any power at all. Here such canopies stretch "
        "over the fields of a Martian city: whole valley floors under a pale, glassy sheet, with water and crops "
        "beneath it.",
  strategy="Warm ground under a glassy sheet feeds a Martian city and shields it from ultraviolet: much more food and "
           "some health.",
  icon='A Martian valley covered by a pale translucent sheet, green crops and a blue pool visible beneath it, red rocks '
       'around. Rust red, pale blue-white and green.',
  splash=None)

B(key='HZ_NANOROD_WARMING_PLANT', kind='REG', name='Nanorod Warming Plant', tech=PC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), cats=MARS, space=True,
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist(['BUILDING_SPACE_COLONY_MARTIAN']))],
  eff=[('iHealth', 3), ('iHappiness', 2)],
  props=[], flav=[('GROWTH', 5), ('PRODUCTION', 2)],
  summary='Mars: +3 health and +2 happiness; needs power and the Martian colony core',
  pedia="Greenhouse gases strong enough to warm Mars need elements that are rare on its surface. In 2024 Samaneh "
        "Ansari, Edwin Kite and colleagues proposed a different warming agent: conductive nanorods about nine "
        "micrometres long, made from materials readily available on Mars. Like the planet's own dust, the rods would "
        "be lifted high into the air, where they let sunlight through but block the heat rising from the ground. Their "
        "climate models found that releasing about thirty litres a second, if the particles stay aloft for some ten "
        "years, could warm the planet by thirty degrees or more and start to melt the ice. Here a plant makes the rods "
        "and lets them go into the wind over its own city's stretch of Mars, a first step towards warming the whole "
        "world.",
  strategy="A plant that warms the Martian air around its city: a healthier and happier settlement. It needs power.",
  icon='A squat industrial plant on red Martian ground with a tall stack releasing a faint shimmering dark plume into '
       'a pink sky. Rust red, steel grey and dusky pink.',
  splash=None)

B(key='HZ_PLANETARY_CLIMATE_OFFICE', kind='REG', name='Planetary Climate Office', tech=PC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), cats=WORLDS, space=True, gates=[],
  eff=[('CommerceChanges', commerce(0, 20)), ('iHappiness', 2)],
  props=[(PREP, 10)], flav=[('SCIENCE', 4), ('GROWTH', 4)],
  summary='Moon, Mars, Venus, Titan: +20 research, +2 happiness, Preparedness +10 a turn',
  pedia="A world whose climate is being engineered needs an office that watches it and decides how hard to push: how "
        "much gas to release, which canopies to open, when to stop. The climate office of a settlement models its "
        "world, from the thin air of Mars and the clouds of Venus to the sealed domes of the Moon, issues the warnings "
        "for dust storms and cold snaps, and keeps the stores and shelters for the day a model proves wrong. It answers "
        "to the people whose sky it changes, because the climate of a whole world is shared by everyone on it.",
  strategy="The office that steers a world's climate brings research and contentment, and makes the city much readier "
           "for storms and failures.",
  icon='A domed control room seen from outside, a glowing globe of a red planet inside it banded with weather lines. '
       'Rust red, glass blue and amber.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
# The tool does not know round-8 technologies (2026-11-14): each row was checked against a LIVE proxy technology with
# the same cost column; the verdict and the proxy are quoted.
REHOME = [
    ('BUILDING_HZ_TOWER_OF_THE_WINDS', 'building', 'TECH_WEATHER_LORE', WR,
     'The Tower of the Winds is the wind rose in stone (eight winds, one on each face, and a Triton vane) - the subject '
     'of Wind Rose, cost column 36. rehome_check.py with proxy TECH_SPICE_TRADE (cost column 36): VERDICT: SAFE-EARLIER '
     '(column 39 -> 36; nothing stranded). Round-1 pack wonder (batch HC): coordinator decides; its FreeBuilding Weather '
     'Vanes would then come three columns before Weather Lore'),
    ('BUILDING_CLIMATE_GEOENGINEERING', 'building', 'TECH_DYSTOPIA_PATHOGENS', SG,
     'Its pedia: "the use of upper atmospheric aerosols to reflect sunlight and counter global warming" - stratospheric '
     'aerosol injection IS Solar Geoengineering (cost column 107); it sits oddly on Dystopia Pathogens. rehome_check.py '
     'with proxy TECH_ENVIRONMENTAL_ECONOMICS (cost column 107): VERDICT: SAFE-EARLIER (column 109 -> 107; nothing '
     'stranded; only references: Ultima Tower production bonus and the three global-warming pollution levels that it '
     'replaces)'),
    ('BUILDING_MARTIAN_CFC_GENERATOR', 'building', 'TECH_APOCALYPTIC_PATHOGENS', PC,
     'The factory of fluorine-bearing greenhouse gases of McKay, Toon and Kasting (1991) is the core of Planetary '
     'Climate Engineering (cost column 120); it sits oddly on Apocalyptic Pathogens (AND Animamaterials). '
     'rehome_check.py with proxy TECH_NANO_DISASSEMBLY (cost column 120): VERDICT: SAFE-LATER (nothing stranded) '
     '(column 116 -> 120; Terraformed Mars, which needs one, is on Planetary Terraforming, column 125)'),
    ('BUILDING_MARTIAN_ALBEDO_REDUCTION', 'building', 'TECH_APOCALYPTIC_PATHOGENS', PC,
     'Darkening the Martian surface to warm it (Sagan 1973) is Planetary Climate Engineering (cost column 120); it sits '
     'oddly on Apocalyptic Pathogens (AND Animamaterials). rehome_check.py with proxy TECH_NANO_DISASSEMBLY (cost '
     'column 120): VERDICT: SAFE-LATER (nothing stranded) (column 116 -> 120)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ADMIRAL', 'Timosthenes of Rhodes', 'navigator of Ptolemy II, early 3rd century BC; the rose of twelve winds (Agathemerus)'),
    ('UNIT_SCIENTIST', 'Qin Jiushao', 'Song mathematician, 13th century; rain and snow gauges in the Mathematical Treatise in Nine Sections (1247)'),
    ('UNIT_SCIENTIST', 'Luke Howard', 'English chemist, 1772-1864; named the clouds (On the Modifications of Clouds, 1803)'),
    ('UNIT_SCIENTIST', 'Eunice Foote', 'American scientist, 1819-1888; carbon dioxide warms in sunlight (1856)'),
    ('UNIT_SCIENTIST', 'John Tyndall', 'Irish physicist, 1820-1893; absorption of radiant heat by water vapour and carbon dioxide (1859-61)'),
    ('UNIT_SCIENTIST', 'Wladimir Koppen', 'climatologist, 1846-1940; the climate classification (1900)'),
    ('UNIT_SCIENTIST', 'Svante Arrhenius', 'Swedish chemist, 1859-1927; carbon dioxide and the temperature of the ground (1896)'),
    ('UNIT_SCIENTIST', 'Leon Teisserenc de Bort', 'French meteorologist, 1855-1913; discovered the stratosphere (1902)'),
    ('UNIT_SCIENTIST', 'Vilhelm Bjerknes', 'Norwegian physicist, 1862-1951; founded the Bergen school (1917)'),
    ('UNIT_GREAT_ENGINEER', 'Pavel Molchanov', 'Soviet meteorologist, 1893-1941; flew the first radiosonde (30 January 1930)'),
    ('UNIT_SCIENTIST', 'Charles David Keeling', 'American chemist, 1928-2005; the Mauna Loa carbon dioxide record (from 1958)'),
    ('UNIT_SCIENTIST', 'Mikhail Budyko', 'Soviet climatologist, 1920-2001; energy balance of the climate, stratospheric aerosols (1974)'),
]

HINTS = [
    "The Joseon Rain Gauge Network puts a Rain Gauge Station into every one of your cities on Earth - and the Bergen "
    "Geophysical Institute, the Cloud's capstone, needs several Rain Gauge Stations.",
    "On Mars, the Nanorod Warming Plant makes its city healthier and happier, and the "
    "Planetary Climate Office is one of the few ways to raise Preparedness in a city on another world.",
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


def active_props(e):
    return [(p, a) for p, a in e['props'] if USE_PREPAREDNESS or p != PREP]


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = e.get('space', False)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('tradition') and USE_TRADITION:
        # guide 4.3: immediately before MapCategoryTypes (schema order)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', TRADITION)])])))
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
    pr = active_props(e)
    if pr:
        L.append(('PropertyManipulators', props(pr)))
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


def ordered_techs():
    return sorted(PLAN_CC, key=lambda x: float(PLAN_CC[x]['x_new']))


def text_entries():
    out = []
    for t in ordered_techs():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CC[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def art_id(key):
    return 'hz_' + key[len('HZ_'):].lower()


def main():
    missing = [t for t in PLAN_CC if t not in TECHS] + [t for t in TECHS if t not in PLAN_CC]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    counts = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CC (round 8 "Crescendo", thread "the Cloud"): weather and climate - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder (the capstone). Generated by _work\\gen_cc.py; '
           'USE_PREPAREDNESS=%s USE_TRADITION=%s -->' % (counts['REG'], counts['WW'], counts['NW'], USE_PREPAREDNESS,
                                                           USE_TRADITION),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BATCH_DIR, 'Modules', 'Horizons', 'Horizons_CC_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BATCH_DIR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CC_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ordered_techs():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(BATCH_DIR, 'techs_CC.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in ordered_techs():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CC[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = art_id(e['key'])
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(BATCH_DIR, 'art_CC.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(BATCH_DIR, 'rehome_CC.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(BATCH_DIR, 'gp_names_CC.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(BATCH_DIR, 'hints_CC.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings (%s), %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints; '
          'USE_PREPAREDNESS=%s USE_TRADITION=%s'
          % (len(SPEC), ', '.join('%s %d' % kv for kv in sorted(counts.items())), len(text_entries()), len(art) - 1,
             len(REHOME), len(GP), len(HINTS), USE_PREPAREDNESS, USE_TRADITION))
    for e in SPEC:
        print('  %-3s %-32s %-38s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
