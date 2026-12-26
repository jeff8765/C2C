# -*- coding: ascii -*-
"""Generator for Horizons batch DG (round 8 "Crescendo", family Destinies): the Garden - Mars and other worlds made
to live, Earth restored.

    python gen_dg.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_DG_CIV4BuildingInfos.xml       5 stations, 8 ordinary buildings, 3 World Wonders,
                                                            the Epilogue's reward building
  Modules\\Horizons\\Horizons_DG_CIV4ProjectInfo.xml         the megaproject chain (3 team projects)
  Modules\\Horizons\\Horizons_DG_CIV4EventTriggerInfos.xml   6 chronicle events + the Epilogue (iWeight -1, not paced)
  Modules\\Horizons\\Horizons_DG_CIV4EventInfos.xml          their choices
  Modules\\Horizons\\Horizons_DG_CIV4NewConceptInfos.xml     two Civilopedia concept pages
  XML\\GameText\\Modules\\Horizons\\Horizons_DG_CIV4GameText.xml all texts (the four technologies included)
  techs_DG.tsv, art_DG.tsv, hints_DG.json
Edit here and re-run; never hand-edit the generated files. notes_DG.md is written by hand; _work\\verify_dg.py checks.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DG))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6, 'PROJECT': 8}

# ------------------------------------------------------------------ technologies and their cost columns (the plan)
AM, VI, ER, GS = ('TECH_HZ_ARTIFICIAL_MAGNETOSPHERES', 'TECH_HZ_VOLATILE_IMPORT', 'TECH_HZ_EARTH_RESTORATION',
                  'TECH_HZ_GUIDED_SUCCESSION')
ECO = 'TECH_HZ_ECOPOIESIS'          # thread CG; station 1 sits on it (guide 5.2)
MY_TECHS = [AM, VI, ER, GS]


def plan_rows():
    p = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    out = {}
    for ln in lines[1:]:
        d = dict(zip(head, ln.split('\t')))
        out[d.get('type')] = d
    return out


PLAN = plan_rows()
COST_COL = {}
for _t in MY_TECHS + [ECO]:
    COST_COL[_t] = int(float(PLAN[_t]['cost_col']))


def cost(tech, kind):
    return COST_BASE[COST_COL[tech]] * MULT[kind]


FINALE_COST = 150000      # guide 5.1: "about 150,000" (the Dyson Swarm Coordinator costs 160,000)

# ------------------------------------------------------------------ map categories and live Types used
EARTH, MARTIAN, LUNAR, VENUSIAN = 'MAPCATEGORY_EARTH', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_VENUSIAN'
SOLAR, JOVIAN, TITANIC, CISLUNAR = ('MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC',
                                    'MAPCATEGORY_CISLUNAR')
SOL = [EARTH, CISLUNAR, LUNAR, MARTIAN, VENUSIAN, SOLAR, JOVIAN, TITANIC]   # the marker template (ENDGAME 8b)
GM, GL = 'TERRAIN_GREEN_MARS', 'TERRAIN_GREEN_MOON'
MARS_CORE = 'BUILDING_SPACE_COLONY_MARTIAN'
TERRAFORMED = ['BUILDING_TERRAFORMED_' + b for b in (
    'MARS', 'VENUS', 'MERCURY', 'LUNA', 'TITAN', 'CERES', 'PLUTO', 'EUROPA', 'GANYMEDE', 'CALLISTO', 'OBERON',
    'TITANIA', 'TRITON', 'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE')]          # the 17 live ones (notes_DA 3.3)
# The Great Restoration's three live kinds (none obsoletes, none is replaced: _work\look_dg.py --replaced)
DAC, REWILD, BRA = ('BUILDING_HZ_DIRECT_AIR_CAPTURE_PLANT', 'BUILDING_REWILDERNESS',
                    'BUILDING_BIOSPHERE_RESTORATION_AGENCY')
RESTORATION_COUNTS = [(DAC, 4), (REWILD, 3), (BRA, 2)]
CAPSTONES = ['BUILDING_HZ_CAPSTONE_GROVE', 'BUILDING_HZ_CAPSTONE_CLOUD']    # fixed Types (guide 1.3), batches CG / CC
VICTORY = 'VICTORY_HZ_GARDEN'
STATIONS = ['BUILDING_HZ_GARDEN_INSTITUTE', 'BUILDING_HZ_GARDEN_RESTORATION', 'BUILDING_HZ_GARDEN_GREEN_MARS',
            'BUILDING_HZ_GARDEN_LIVING_WORLDS']


# ------------------------------------------------------------------ XML value helpers (TK / WT pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]) or [0])


def commerce(g=0, r=0, c=0, e=0):
    return ('list', 'iCommerce', trim([g, r, c, e]) or [0])


def or_terrain(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs, free=False):
    if free:
        return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def gbpm(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_over(n):
    return ('raw', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def victory():
    return ('raw', [('VictoryThreshold', [('VictoryType', VICTORY), ('iThreshold', 1)])])


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies (texts; the weave tool writes the XML)
TECHS = []


def T(**k):
    TECHS.append(k)


T(type=AM, advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:6;FLAVOR_GROWTH:3', effects='',
  quote_source='J. L. Green, J. Hollingsworth, D. Brain, V. Airapetian, A. Glocer, A. Pulkkinen, C. Dong and R. Bamford, '
               '"A Future Mars Environment for Science and Exploration", Planetary Science Vision 2050 Workshop 2017, '
               'LPI Contribution No. 1989, abstract 8250, caption of Figure 2 (www.hou.usra.edu/meetings/V2050/pdf/8250.pdf)',
  pedia="The Earth's magnetic field holds the solar wind at bay; Mars lost its global field billions of years ago, and "
        "its air has been leaking into space ever since. Orbiters have measured the loss: Mars Express and, from "
        "September 2014, NASA's MAVEN watched the solar wind carry ions away from the upper atmosphere, faster still "
        "during solar storms, while only scattered patches of magnetised crust survive in the southern highlands. At "
        "NASA's Planetary Science Vision 2050 workshop in 2017, Jim Green and colleagues proposed a magnetic dipole of "
        "one or two tesla at the Mars-Sun L1 point, so that the planet would lie in the sheltered tail of an artificial "
        "magnetosphere and its atmosphere could thicken; Ruth Bamford and colleagues later weighed a ring of charged "
        "particles drawn from Phobos along its orbit (Acta Astronautica, 2022). The same physics explains the small "
        "natural magnetospheres that keep the solar wind off the lunar swirls such as Reiner Gamma. An artificial "
        "magnetosphere is the first condition of every terraforming: no atmosphere made for Mars or the Moon would "
        "stay without one.",
  quote='"A future Mars protected from the direct solar wind should come to a new equilibrium allowing an extensive '
        'atmosphere to support liquid water on its surface." - James L. Green',
  strategy="Artificial Magnetospheres brings the Aurora Watch Station and the Mini-Magnetosphere Canopy for colonies "
           "without a magnetic field, and the first great undertaking of the Garden, the L1 Dipole Shield.",
  icon='A bar magnet drawn as a glowing blue coil with curved field lines sweeping round a small red planet, a '
       'stream of yellow solar-wind particles deflected around them. Blue, rust red, yellow.')

T(type=VI, advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:4;FLAVOR_GOLD:2', effects='',
  quote_source='R. M. Zubrin and C. P. McKay, "Technological Requirements for Terraforming Mars", AIAA-93-2005 (1993), '
               'section "Moving Ammonia Asteroids" (marspapers.org/paper/Zubrin_1993_3.pdf)',
  pedia="Mars, the Moon and Venus lack exactly the substances a living world needs most - water, nitrogen and "
        "hydrogen - while the outer Solar System holds them in vast amounts as ice. In 1993 Robert Zubrin and "
        "Christopher McKay worked out how to bring them in: an ammonia-rich body of ten billion tonnes, about 2.6 "
        "kilometres across, orbiting beyond Saturn could be pushed by nuclear thermal engines, burning its own ammonia "
        "as propellant, onto a path that a giant planet's gravity would bend towards Mars. Each impact would melt a "
        "trillion tonnes of water and warm the planet by about three degrees. Martyn Fogg surveyed such imports in his "
        "textbook Terraforming (1995), and Paul Birch proposed turning the carbon dioxide of Venus into water and "
        "graphite with hydrogen brought from the giant planets (1991). Volatile Import needs the heavy engines and the "
        "routine traffic of a civilization at home in the whole Solar System, and every terraforming of the inner "
        "worlds depends on it: none of them can be given air and seas from its own small store.",
  quote='"...strange as it may seem, it is easier to move an asteroid from the outer solar system to Mars than it is '
        'to do so from the Main Belt or any other inner solar system orbit." - Robert Zubrin and Christopher McKay',
  strategy="Volatile Import opens the Comet Steering Station, the Ice Receiving Basin and the Nitrogen Export Works, the "
           "Borealis Sea and the Kuiper Ice Convoys.",
  icon='A white comet of ice with a small rocket engine strapped to its side, its exhaust curving its path towards a '
       'red planet. White, steel grey, rust red.')

T(type=ER, advisor='ADVISOR_GROWTH', flavors='FLAVOR_GROWTH:6;FLAVOR_CULTURE:4', effects='iHealth:1',
  quote_source='Edward O. Wilson, Half-Earth: Our Planet\'s Fight for Life (Liveright, 2016), opening pages (as given by '
               'the E. O. Wilson Biodiversity Foundation, eowilsonfoundation.org, and Aeon)',
  pedia="In September 1974 Gerard O'Neill argued in Physics Today that colonies and power stations in space would "
        "relieve the Earth of its heavy industry, and he made the case again in The High Frontier (1976). Healing "
        "damaged land is older and practical: a closed ironworks in the Ruhr has become a public park, rivers freed of "
        "their dams have filled again with salmon, and the United Nations proclaimed 2021 to 2030 the Decade on "
        "Ecosystem Restoration. E. O. Wilson asked in Half-Earth (2016) that half of the planet's land and sea be left "
        "to the rest of life, and the Kunming-Montreal framework of December 2022 set the goal of protecting 30 percent "
        "by 2030. Earth Restoration is that work done at the scale of a whole world, once the Stellar economy has "
        "carried its mines, smelters and power plants into space: rewetting peat bogs and deltas, rewilding steppe and "
        "forest, cleaning the air of the industrial centuries. It rests on the science of whole biospheres, and it is "
        "the first duty of a civilization that means to care for life over millennia.",
  quote='"I am convinced that only by setting aside half the planet in reserve, or more, can we save the living part '
        'of the environment and achieve the stabilization required for our own survival." - Edward O. Wilson',
  strategy="Earth Restoration brings The Great Restoration, the station of the Garden that heals the home world, the "
           "Brownfield Reclamation Office, the River Restoration Authority and the Mammoth Steppe Reserve, and a little "
           "health in every city.",
  icon='A cupped pair of green leaves sheltering a small blue-and-green Earth, a broken factory chimney crumbling away '
       'below. Green, ocean blue, grey.')

T(type=GS, advisor='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:5;FLAVOR_GROWTH:5', effects='',
  quote_source='Frederic E. Clements, Plant Succession: An Analysis of the Development of Vegetation (Carnegie '
               'Institution of Washington, Publication 242, 1916), chapter I "Concept and causes of succession", opening '
               'paragraph (full text: archive.org, item cu31924000531818)',
  pedia="Bare ground is never colonised all at once. Frederic Clements described in Plant Succession (1916) how "
        "pioneer plants prepare the ground for those that follow until a stable community is reached, and nature has "
        "repeated the experiment before scientists' eyes. Melchior Treub landed on Krakatau in 1886, three years after "
        "the eruption had buried it in ash, and found the first pioneer plants already growing; Surtsey rose from the "
        "sea off Iceland on 14 November 1963, was declared a nature reserve in 1965 while it was still erupting, and "
        "has been watched plot by plot ever since, with only scientists allowed to land; the slopes of Mount St Helens "
        "have been followed since the eruption of 18 May 1980. In 2004 James Graham described the greening of Mars as "
        "ecological succession on a planetary scale, from microbes and lichens to tundra and finally forest. Guided "
        "Succession puts that knowledge to work on the new green land of other worlds: the right pioneers sown in the "
        "right order, so that stable communities can form - the ground from which species fitted to the new worlds "
        "will one day arise.",
  quote='"As an organism the formation arises, grows, matures, and dies... each climax formation is able to reproduce '
        'itself, repeating with essential fidelity the stages of its development." - Frederic Clements',
  strategy="Guided Succession brings the Succession Survey Station, the Jezero Succession Reserve, the last great "
           "undertaking (The First Sowing) and The Garden of Worlds, the finale of the Garden.",
  icon='Three sprouts in a row on bare red ground, growing taller from left to right: a crust of lichen, a tuft of '
       'moss and grass, a small tree. Rust red, green, pale sky.')

# ---------------------------------------------------------------- buildings
# kind: REG / NW / WW (built), MARKER (granted station, iCost -1), FINALE (station 5), REWARD (granted by the Epilogue)
SPEC = []


def B(**k):
    SPEC.append(k)


# ===== stations (guide 5.2: Types and display names fixed)
B(key='HZ_GARDEN_INSTITUTE', kind='NW', name='Institute of Planetary Ecology', tech=ECO, cats=[EARTH], station=1,
  adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 1), hurry=100,
  gates=[('PrereqAmountBuildings', amount([(b, 1) for b in CAPSTONES])), ('bForceNoPrereqScaling', 1)],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 60, 20)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 3)])),
       ('GlobalBuildingProductionModifiers', gbpm([(b, 20) for b in TERRAFORMED]))],
  props=[], flav=[('SCIENCE', 8), ('GROWTH', 6)],
  summary='station 1: +60 research +20 culture, 3 scientists, +2 health; every Terraformed World Wonder builds 20 '
          'percent faster; needs the capstones of the Grove and the Cloud',
  pedia="In the mid-1970s scientists at NASA's Ames Research Center asked whether Mars could ever carry life brought "
        "from the Earth. Their report, On the Habitability of Mars: An Approach to Planetary Ecosynthesis (NASA SP-414, "
        "1976), found no fundamental, insuperable limit to the ability of Mars to support a terrestrial ecology - only "
        "that its air lacked the oxygen people need to live there unaided. The Institute of Planetary Ecology is the "
        "heir of that study: the place where a civilization's ecologists, soil scientists and climatologists plan the "
        "greening of other worlds and the healing of their own, train the crews who carry the work out and keep the "
        "accounts of every planet's air, water and soil. Its founding takes both the old craft of gardens and the "
        "science of climate.",
  strategy="The first station of the Garden: research, scientists and health, and every Terraformed World Wonder is "
           "built faster. It needs the capstones of the Grove and the Cloud in your empire; owning it starts the count "
           "for the two granted stations, The Greening of Mars and Three Living Worlds.",
  icon='A low glass-roofed institute building with a great globe of Mars, half red and half green, set in its '
       'courtyard. Glass, rust red, green.',
  splash='A broad research campus on the Earth at dawn: low buildings of glass and pale stone around a courtyard where '
         'a large model globe of Mars, half rust red and half green with blue lakes, turns slowly. Scientists with '
         'soil cores and seed trays cross the lawns; on a wall screen a map of Mars shows plots coloured by the life '
         'already sown. Pale gold light, glass, red and green.')

B(key='HZ_GARDEN_RESTORATION', kind='NW', name='The Great Restoration', tech=ER, cats=[EARTH], station=2,
  adv='ADVISOR_GROWTH', sizes=(1, 0, 0, 1), hurry=100,
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_GARDEN_INSTITUTE', 1)] + RESTORATION_COUNTS)),
         ('bForceNoPrereqScaling', 1)],
  eff=[('iGlobalHealth', 2), ('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 0, 50)),
       ('GlobalBuildingExtraCommerces', gbec([(DAC, (5,)), (REWILD, (0, 0, 10)), (BRA, (0, 10))]))],
  props=[('AIR_POLLUTION', -50), ('WATER_POLLUTION', -50)], flav=[('GROWTH', 8), ('CULTURE', 4)],
  summary='station 2: +2 health and +1 happiness in every city, +50 culture; every Direct Air Capture Plant +5 gold, '
          'every Rewilderness +10 culture, every Biosphere Restoration Agency +10 research; needs the Institute, 4 '
          'Direct Air Capture Plants, 3 Rewildernesses, 2 Biosphere Restoration Agencies',
  pedia="The Great Restoration is the moment a civilization turns from taking to giving back: the office, the law and "
        "the budget that commit it to heal its home planet as carefully as it greens the others. It gathers what "
        "earlier generations began piece by piece - capturing carbon from the air, rewilding land, the restoration "
        "agencies of the terraforming age - into one undertaking with one aim, a living Earth. The United Nations' "
        "Decade on Ecosystem Restoration (2021 to 2030) and the pledge of December 2022 to protect thirty percent of "
        "land and sea by 2030 were its first sketches; in the Stellar age, with heavy industry gone into space, the "
        "goal can be the whole planet.",
  strategy="The second station of the Garden: health and happiness in every city, and more from the Direct Air Capture "
           "Plants, Rewildernesses and Biosphere Restoration Agencies you own. It needs the Institute of Planetary "
           "Ecology and four Direct Air Capture Plants, three Rewildernesses and two Biosphere Restoration Agencies in "
           "your empire.",
  icon='A green Earth held in a ring of hands of many colours, a tree growing from the top of the globe. Green, blue, '
       'warm brown.',
  splash='A wide valley on the restored Earth: a river winding freely through wetlands and young forest where a '
         'motorway and a factory town once stood, their last ruins overgrown at the edge of the picture. Herds graze '
         'on the far slopes, cranes fly over the reeds, and on a terrace of the old town hall people gather to sign '
         'the charter of the Restoration. Late summer light, green, blue, grey stone.')

B(key='HZ_GARDEN_GREEN_MARS', kind='MARKER', name='The Greening of Mars', cats=SOL, station=3,
  adv='ADVISOR_GROWTH',
  eff=[('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 0, 50)),
       ('GlobalBuildingExtraCommerces', gbec([(MARS_CORE, (0, 10, 15))]))],
  props=[], flav=[('GROWTH', 5), ('CULTURE', 3)],
  summary='station 3 (granted): +1 happiness in every city, +50 culture in the capital; every Martian colony core +10 '
          'research +15 culture',
  pedia="This station is not built: it is reached. It stands for the day when a quarter of the red planet has turned "
        "green under the care of one civilization - lichen and moss on the high plains, meadows and young woods in "
        "the lowlands, the first lakes in the craters. Nothing like it has been done before; on the Earth the "
        "nearest experience is the slow return of life to bare ground on volcanic islands and glacier forelands, "
        "which takes decades for every square kilometre. On Mars it is the work of generations and of many cities.",
  help="Granted in your capital, never built. Your team must own the Institute of Planetary Ecology and know Planetary "
       "Terraforming, and the Green Mars plots inside your team's borders must number at least a quarter (rounded up) "
       "of all Martian land plots on the map, and never fewer than 12. Checked every few turns; once granted it stays, "
       "and if the capital is lost it is granted again while the condition holds.",
  strategy="Turn Mars green with Martian Workers (their order Terraform towards Green Mars, from Planetary "
           "Terraforming) and hold the "
           "land: when a quarter of the planet is green and yours, this station appears in your capital, every city "
           "is a little happier and every Martian colony gains research and culture.",
  icon='The disc of Mars a quarter green, the green spreading from a crater lake like a stain of moss. Rust red, '
       'green, blue.')

B(key='HZ_GARDEN_LIVING_WORLDS', kind='MARKER', name='Three Living Worlds', cats=SOL, station=4,
  adv='ADVISOR_GROWTH',
  eff=[('iGlobalHealth', 1), ('CommerceChanges', commerce(0, 0, 50)),
       ('GlobalBuildingExtraCommerces', gbec([(b, (0, 25, 25)) for b in TERRAFORMED]))],
  props=[], flav=[('GROWTH', 5), ('SCIENCE', 3)],
  summary='station 4 (granted): +1 health in every city, +50 culture in the capital; every Terraformed World Wonder '
          'you own +25 research +25 culture',
  pedia="Three Living Worlds marks the moment a civilization holds three of the great terraformings of the Solar "
        "System - a Mars, a Venus or a Luna, a Titan, a moon of the giants or a giant itself - each made to carry an "
        "atmosphere and life. Every one of them is the work of a century. Holding three means that the civilization's "
        "gardeners are no longer experimenting with worlds: they practise a craft, and they know how to keep what "
        "they have made.",
  help="Granted in your capital, never built. Your team must own the Institute of Planetary Ecology and at least three "
       "of the seventeen Terraformed World Wonders (Mars, Venus, Mercury, Luna, Titan, Ceres, Pluto, Europa, Ganymede, "
       "Callisto, Oberon, Titania, Triton, Jupiter, Saturn, Uranus, Neptune). Checked every few turns; once granted it "
       "stays, and if the capital is lost it is granted again while the condition holds.",
  strategy="Build or win three of the Terraformed World Wonders: this station then appears in your capital, every "
           "city gains health and each Terraformed World Wonder you own gives research and culture.",
  icon='Three small globes in a row, red-green, ochre-green and grey-green, each with a thin blue rim of air. Green, '
       'blue, ochre.')

B(key='HZ_GARDEN_FINALE', kind='FINALE', name='The Garden of Worlds', tech=GS, cats=SOL, station=5,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2), hurry=10000,
  gates=[('PrereqAmountBuildings', amount([(b, 1) for b in STATIONS])), ('bForceNoPrereqScaling', 1),
         ('ConstructCondition', pop_over(40))],
  eff=[('bGoldenAge', 1), ('iGlobalHappiness', 3), ('iGlobalHealth', 4), ('CommerceChanges', commerce(0, 300, 400)),
       ('GlobalCommerceModifiers', commerce(5, 10, 15)),
       ('GreatPeopleUnitType', 'UNIT_SCIENTIST'), ('iGreatPeopleRateChange', 5)],
  props=[('TOURISM', 100)], flav=[('GROWTH', 10), ('CULTURE', 6), ('SCIENCE', 5)],
  summary='finale: a Golden Age, +3 happiness and +4 health in every city, +5/+10/+15 percent gold/research/culture '
          'everywhere, +300 research +400 culture here, Great Scientist points; needs stations 1-4 and a city of more '
          'than 40 people while it is built; wins the Garden',
  pedia="The Garden of Worlds is not one garden but the living memory of all of them: a garden and a seed archive "
        "where the communities of every world a civilization has made to live grow side by side - the restored "
        "steppes, bogs and river valleys of the Earth, the lichen fields, tundra and lake shores of Mars, the "
        "low-gravity orchards of the Moon - and are studied and kept against any loss. It is the gardeners' answer "
        "to the question their own work raises: a world that has been made to live must be looked after for as long "
        "as people last, and so must the knowledge of how it was done. Its completion fulfils the destiny of the "
        "Garden.",
  help="The finale of the Garden. When it is completed, the Garden destiny is fulfilled: the Garden victory is won at "
       "the end of that turn if that victory is enabled (and Mastery is not), and the Epilogue tells the story's end "
       "in any game.",
  strategy="The finale of the Garden: it needs the Institute of Planetary Ecology, The Great Restoration, The Greening "
           "of Mars and Three Living Worlds in your empire, and a city of more than 40 people while it is being built. "
           "It brings a Golden Age, happiness and health in every city and more gold, research and culture everywhere "
           "- and it wins the Garden if that victory is in play.",
  icon='A great round garden seen from above, divided like a compass into four quarters of different greens and '
       'reds, a small Earth, Mars and Moon set as fountains at its centre. Green, rust red, blue, gold.',
  splash='A vast garden under a clear dome of sky on a greened Mars: terraced quarters, each holding the life of '
         'another world - Earth meadows and oaks, Martian lichen fields and dwarf larches around a blue lake, '
         'silver-leaved lunar orchards under lamps - joined by stone paths that meet at a round archive building. '
         'People of every age walk the paths; above, a pale blue sky with the small Sun, and two tiny moons. Green, '
         'blue, rust red, gold.')

B(key='HZ_GARDENERS_COVENANT', kind='REWARD', name="The Gardeners' Covenant", cats=SOL,
  adv='ADVISOR_GROWTH',
  eff=[('iGlobalHappiness', 2), ('iGlobalHealth', 3), ('CommerceChanges', commerce(0, 200, 200)),
       ('GlobalCommerceModifiers', commerce(5, 10, 10))],
  props=[('TOURISM', 50)], flav=[('GROWTH', 8)],
  summary='Epilogue reward (granted): +2 happiness and +3 health in every city, +5/+10/+10 percent '
          'gold/research/culture everywhere, +200 research +200 culture here',
  pedia="When the Garden of Worlds was complete, its builders bound themselves and every generation after them by a "
        "covenant: that no world made to live would be allowed to die, that the home planet would be cared for as "
        "carefully as the newest, and that each generation would hand on to the next more life than it had received. "
        "The covenant is read aloud each year in every city, and every gardener swears to it.",
  help="Granted by the Epilogue of the Garden in the city of The Garden of Worlds, never built.",
  strategy="The lasting reward of the Garden's Epilogue: happiness and health in every city and more gold, research "
           "and culture across your empire.",
  icon='An open book with a green leaf pressed between its pages, a ribbon in the colours of Earth, Mars and the Moon. '
       'Parchment, green, blue, rust red.')

# ===== Artificial Magnetospheres (Transhuman; cost column from the plan)
B(key='HZ_AURORA_WATCH_STATION', kind='REG', name='Aurora Watch Station', tech=AM, cats=[MARTIAN, LUNAR],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 25)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('SCIENCE', 6), ('GROWTH', 2)],
  summary='+25 research, 1 scientist, +1 health',
  pedia="Mars has aurora, but not like the Earth's. With no global magnetic field to steer them to the poles, the "
        "particles of a solar storm strike its upper air almost anywhere: in 2014 the MAVEN orbiter recorded aurora "
        "spread across much of the planet, and it later found a second kind made by protons of the solar wind itself. "
        "The same storms bring radiation down to the ground and carry air away. An Aurora Watch Station keeps "
        "magnetometers, particle counters and ultraviolet cameras on the sky, warns the colony to take cover when a "
        "storm arrives and measures, year after year, how much atmosphere the planet is still losing. On the airless "
        "Moon it counts the particles alone.",
  strategy="Watches the solar wind over a Martian or lunar city: research and a scientist, and a little health from "
           "its storm warnings.",
  icon='A small domed observatory on red ground under a sky crossed by green and violet curtains of aurora, a '
       'magnetometer mast beside it. Rust red, green, violet.')

B(key='HZ_MINI_MAGNETOSPHERE_CANOPY', kind='REG', name='Mini-Magnetosphere Canopy', tech=AM, cats=[LUNAR, SOLAR],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('iHealth', 3), ('iHappiness', 1)],
  props=[], flav=[('GROWTH', 6)],
  summary='+3 health, +1 happiness',
  pedia="The Moon has no global magnetic field, but some of its rocks are strongly magnetised, and above them the "
        "solar wind is turned aside. The bright, swirling markings of Reiner Gamma lie under such a pocket: they stay "
        "pale because they are sheltered from the particles that darken the ground around them. In 2012 Ruth Bamford "
        "and colleagues showed, in theory and in a laboratory plasma tunnel, how a field of modest strength can open "
        "such a bubble, a mini-magnetosphere, because the electric field at its edge does most of the deflecting. A "
        "canopy of superconducting coils above a settlement on an airless body does the same on purpose, keeping the "
        "worst of the solar wind and of solar storms off the domes and the people below.",
  strategy="A magnetic shelter for a city on the Moon or another airless body: health and a little happiness.",
  icon='A ring of superconducting coils on pylons around a cluster of grey domes, a faint blue bubble arching over '
       'them that deflects a stream of yellow particles. Grey, blue, yellow.')

# ===== Volatile Import (Stellar)
B(key='HZ_COMET_STEERING_STATION', kind='REG', name='Comet Steering Station', tech=VI, cats=[SOLAR, JOVIAN, TITANIC],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('YieldChanges', yields(0, 30)), ('iTradeRoutes', 1)],
  props=[], flav=[('PRODUCTION', 6), ('GOLD', 3)],
  summary='+30 production, +1 trade route',
  pedia="Moving a mountain of ice across the Solar System begins with finding it and ends with timing. A Comet "
        "Steering Station charts the icy bodies of the outer system, chooses those rich in water and ammonia, and "
        "sends out the tugs and engines that push them, often for years, onto paths that a giant planet's gravity "
        "bends towards the inner worlds. Humanity first deliberately changed the orbit of a celestial body on 26 "
        "September 2022, "
        "when NASA's DART spacecraft struck the little moon Dimorphos and shortened its orbit around the asteroid "
        "Didymos by about half an hour; a steering station does the same slowly and on purpose, with bodies thousands "
        "of times heavier.",
  strategy="Production and a trade route for a city of the outer system, where the icy bodies are found and sent on "
           "their way.",
  icon='A control tower on an icy moon with a long-range dish aimed at a distant comet, a dotted curved trajectory '
       'drawn across the dark sky. Ice white, steel, deep blue.')

B(key='HZ_ICE_RECEIVING_BASIN', kind='REG', name='Ice Receiving Basin', tech=VI, cats=[MARTIAN, LUNAR],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('bProvidesFreshWater', 1), ('iHealth', 2), ('iHappiness', 1)],
  props=[], flav=[('GROWTH', 7)],
  summary='the city has fresh water; +2 health, +1 happiness',
  pedia="Imported ice does not arrive gently. A receiving basin is the target end of the volatile trade: a wide crater "
        "or excavated hollow, kept clear of settlement, where blocks of ice slowed in orbit come down and melt, and "
        "from which pipelines carry the water to the city's reservoirs. Where Zubrin and McKay's great ammonia "
        "impactors were meant to warm a whole planet, a basin takes smaller deliveries - each one a city's water for "
        "years. It gives a dry colony something it has never had: running fresh water.",
  strategy="Gives a Martian or lunar city fresh water, with health and a little happiness.",
  icon='A wide crater holding a pool of meltwater with steaming ice blocks at its edge and a pipeline running to a '
       'domed city. Blue, white, rust red.')

B(key='HZ_NITROGEN_EXPORT_WORKS', kind='REG', name='Nitrogen Export Works', tech=VI, cats=[VENUSIAN],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), hurry=10000, gates=[],
  eff=[('CommerceChanges', commerce(40)), ('iTradeRoutes', 1)],
  props=[], flav=[('GOLD', 7), ('PRODUCTION', 2)],
  summary='+40 gold, +1 trade route',
  pedia="Venus has too much of almost everything in its air - including one thing the other worlds need. Its "
        "atmosphere is only about 3.5 percent nitrogen, but it is so dense, some ninety times the mass of the Earth's, "
        "that Venus holds several times as much nitrogen as the entire atmosphere of the Earth. Mars has only a thin "
        "trace, and a breathable atmosphere needs a large share of an inert gas besides oxygen. The Nitrogen Export "
        "Works separates nitrogen from the carbon dioxide high in the Venusian clouds, liquefies it and launches it "
        "in tankers towards Mars and the Moon, making the hottest planet the supplier of the gentlest gas.",
  strategy="A Venusian city exports nitrogen to the worlds being terraformed: gold and a trade route.",
  icon='A floating aerostat factory in yellow Venusian clouds, a tanker rocket rising from its deck marked with the '
       'letter N. Yellow, white, steel.')

# ===== Earth Restoration (Stellar)
B(key='HZ_BROWNFIELD_RECLAMATION_OFFICE', kind='REG', name='Brownfield Reclamation Office', tech=ER, cats=[EARTH],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), hurry=100, gates=[],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 15))],
  props=[('AIR_POLLUTION', -30), ('WATER_POLLUTION', -30), ('TOURISM', 5)], flav=[('GROWTH', 4), ('CULTURE', 3)],
  summary='+2 happiness, +15 culture, less air and water pollution, tourism',
  pedia="The Thyssen ironworks at Duisburg-Meiderich in the Ruhr made pig iron from 1901 until 1985 and left polluted "
        "ground behind. Instead of clearing it, the landscape architects Latz and Partner turned it from 1991 into a "
        "public park: climbers use the concrete walls of the old bunkers, divers explore a flooded gas tank, gardens "
        "grow between the blast furnaces and the soil is slowly cleaned as plants take hold. A Brownfield Reclamation "
        "Office does this wherever industry has left: it surveys abandoned works and mines, removes or seals what is "
        "poisonous, and gives the land back to people and to wildlife.",
  strategy="Cleans up the land the old industries left behind: happiness, culture and visitors, and less air and "
           "water pollution in the city.",
  icon='A rusting blast furnace overgrown with green vines, a climber on its wall and a tree growing from its top. '
       'Rust brown, green, sky blue.')

B(key='HZ_RIVER_RESTORATION_AUTHORITY', kind='REG', name='River Restoration Authority', tech=ER, cats=[EARTH],
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1), hurry=100, gates=[('bRiver', 1)],
  eff=[('YieldChanges', yields(8)), ('iHealth', 2)],
  props=[('WATER_POLLUTION', -40), ('TOURISM', 5)], flav=[('GROWTH', 6)],
  summary='+8 food, +2 health, less water pollution, tourism; needs a river',
  pedia="For about a century two dams blocked the Elwha River on the Olympic Peninsula of Washington State, and its salmon "
        "runs dwindled almost to nothing. The removal of the Elwha Dam began in September 2011, and that of the "
        "taller Glines Canyon Dam was completed on 26 August 2014; until 2024 it was the largest dam removal in "
        "history. About ten million tonnes of trapped sediment moved downstream towards the river's mouth, and "
        "salmon and other sea-run fish swam back into the valley. A River Restoration Authority does the same for "
        "every river it can reach: it takes down obsolete dams and weirs, reconnects floodplains and wetlands, and "
        "lets the fish return.",
  strategy="Frees the river of a river city: food, health and visitors, and cleaner water.",
  icon='A broken concrete dam at the edge of a forested river, a salmon leaping in the free-flowing water. Grey, '
       'green, river blue, silver.')

# ===== Guided Succession (Stellar)
B(key='HZ_SUCCESSION_SURVEY_STATION', kind='REG', name='Succession Survey Station', tech=GS, cats=[MARTIAN, LUNAR],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1), hurry=10000, gates=[('PrereqOrTerrain', or_terrain([GM, GL]))],
  eff=[('iHealth', 1), ('CommerceChanges', commerce(0, 40, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)]))],
  props=[], flav=[('SCIENCE', 7), ('GROWTH', 3)],
  summary='+40 research +10 culture, 2 scientists, +1 health; needs green Mars or green Moon in reach',
  pedia="On Surtsey, the volcanic island that rose off Iceland in 1963, botanists have recorded every plant species "
        "that arrived, beginning with a sea rocket found on the northern shore in 1965, and only scientists may land "
        "so that nothing is brought in by accident. A Succession Survey Station watches new green land on another "
        "world the same way: a grid of permanent plots revisited season after season, where every kind of microbe, "
        "lichen, moss and grass is counted, the soil is cored and the young ecosystem's breathing is measured. Its "
        "records decide which pioneers are sown next, and where the ground is best left alone.",
  strategy="Studies the young ecosystems of the green land around a Martian or lunar city: research, scientists and a "
           "little culture. Needs Green Mars or Green Moon terrain in the city's reach.",
  icon='A small field hut beside a grid of square survey plots marked with white posts on patchy green and red '
       'ground, a scientist kneeling with a soil corer. Green, rust red, white.')

# ===== World Wonders
B(key='HZ_BOREALIS_SEA', kind='WW', name='Borealis Sea', tech=VI, cats=[MARTIAN],
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2), hurry=10000,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ICE_RECEIVING_BASIN']))],
  eff=[('iHealth', 4), ('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 50)),
       ('GlobalBuildingProductionModifiers', gbpm([('BUILDING_TERRAFORMED_MARS', 25)])),
       ('GlobalBuildingExtraCommerces', gbec([(MARS_CORE, (10, 0, 10))]))],
  props=[('TOURISM', 20)], flav=[('GROWTH', 7), ('CULTURE', 5)],
  summary='+4 health +3 happiness +50 culture here; every Martian colony core +10 gold +10 culture; Terraformed Mars '
          'builds 25 percent faster; needs an Ice Receiving Basin in the city',
  pedia="Most of the northern third of Mars is one vast lowland, Vastitas Borealis, lying four to five kilometres "
        "below the planet's mean radius, and many scientists think an ocean once filled it: orbiters have shown what "
        "may be ancient shorelines along its edges, and the radar of Mars Express found its surface more like "
        "low-density sediment than lava. On a Mars given water from outside, the lowland is where the water gathers. "
        "The Borealis Sea is the first open sea of another world - shallow at first and grey under the thin air, fed "
        "by imported ice and by melted ground ice - with ports, ferries and fishing boats along a coast that no map "
        "has shown for billions of years.",
  strategy="The first sea of Mars: health, happiness and culture for this city, gold and culture for every Martian "
           "colony, and Terraformed Mars is built faster. Needs an Ice Receiving Basin in the city.",
  icon='A wide grey-blue sea under a butterscotch sky with a harbour of a Martian town on its shore and a ferry '
       'leaving it. Blue, rust red, butterscotch.',
  splash='The southern shore of the Borealis Sea on a half-greened Mars: low waves breaking on dark sand below red '
         'cliffs patched with green lichen, a harbour town of domes and steep roofs with ferries and fishing boats '
         'at its quay, and the sea stretching to a flat horizon under a pale butterscotch sky turning blue overhead. '
         'People in light coats and breathing masks walk on the jetty. Grey-blue, rust red, green, butterscotch.')

B(key='HZ_MAMMOTH_STEPPE_RESERVE', kind='WW', name='Mammoth Steppe Reserve', tech=ER, cats=[EARTH],
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2), hurry=100,
  gates=[('PrereqOrTerrain', or_terrain(['TERRAIN_TUNDRA', 'TERRAIN_TAIGA', 'TERRAIN_PERMAFROST']))],
  eff=[('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 0, 40)),
       ('GlobalBuildingExtraCommerces', gbec([(REWILD, (0, 0, 10)), ('BUILDING_HZ_WILDLIFE_CORRIDOR', (0, 0, 5))]))],
  props=[('AIR_POLLUTION', -50), ('TOURISM', 20)], flav=[('GROWTH', 6), ('CULTURE', 6)],
  summary='+1 happiness in every city, +40 culture; every Rewilderness +10 culture and every Wildlife Corridor +5 '
          'culture; less air pollution, tourism; needs tundra, taiga or permafrost in reach',
  pedia="During the last ice age a grassland of mammoths, woolly rhinoceroses, horses, bison, reindeer and saiga "
        "stretched from the Iberian Peninsula across Eurasia and Beringia into north-western Canada - the mammoth "
        "steppe. Since 1996 the Pleistocene Park on the Kolyma River near Chersky, in north-eastern Siberia, has tried "
        "to bring a piece of it back, with Yakutian horses, reindeer, moose, musk oxen, bison and yaks grazing behind "
        "its fences. It is also a climate measure: animals that trample and scrape away the snow let the winter cold "
        "reach deep into the ground and help to keep the permafrost, and the carbon it holds, frozen. The Mammoth "
        "Steppe Reserve is that experiment at the scale of a continent: an open, grazed north protected for good.",
  strategy="Brings back the great herds of the north: happiness in every city, culture here, and more culture from "
           "every Rewilderness and Wildlife Corridor you own. Needs tundra, taiga or permafrost in the city's reach.",
  icon='A herd of shaggy horses and musk oxen on a wide golden steppe, low larch woods and a pale northern sky behind. '
       'Gold, brown, pale blue.',
  splash='The restored mammoth steppe of north-eastern Siberia in early autumn: an endless golden grassland with '
         'scattered larches and pools, a herd of bison and shaggy Yakutian horses grazing in the foreground, musk '
         'oxen and reindeer further off, and a low wooden research station with a weather mast on a rise. A wide '
         'pale sky with long clouds; the Kolyma river glints in the distance. Gold, ochre, green, pale blue.')

B(key='HZ_JEZERO_SUCCESSION_RESERVE', kind='WW', name='Jezero Succession Reserve', tech=GS, cats=[MARTIAN],
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2), hurry=10000,
  gates=[('PrereqOrTerrain', or_terrain([GM])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_SUCCESSION_SURVEY_STATION']))],
  eff=[('CommerceChanges', commerce(0, 100, 50)),
       ('FreeSpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2)], free=True)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SUCCESSION_SURVEY_STATION', (0, 15, 5))]))],
  props=[('TOURISM', 15)], flav=[('SCIENCE', 8), ('GROWTH', 4)],
  summary='+100 research +50 culture, 2 free scientists; every Succession Survey Station +15 research +5 culture; '
          'needs Green Mars in reach and a Succession Survey Station in the city',
  pedia="Jezero is a crater about 45 kilometres wide on the edge of the Isidis basin that once held a lake; the delta "
        "its river built is still there, and on 18 February 2021 the rover Perseverance landed beside it to look for "
        "signs of ancient life. On a greening Mars the crater becomes the planet's Surtsey: a reserve where "
        "succession is watched more than steered, part of its floor sown with pioneers and part left to whatever the "
        "winds bring, with only scientists allowed to work inside. What grows there - and what does not - teaches the "
        "gardeners of the whole planet, and the old lake bed, searched for the first life of Mars, becomes the place "
        "where its second life is recorded.",
  strategy="The great field laboratory of the living Mars: research, culture and free scientists here, and every "
           "Succession Survey Station you own does more. Needs Green Mars in the city's reach and a Succession Survey "
           "Station in the city.",
  icon='A round crater seen from above, half green and half red, with the fan of an old river delta on its western '
       'side. Green, rust red, sand.',
  splash='The floor of Jezero crater on a greening Mars, seen from its rim: the old river delta spreading in pale '
         'fingers across the floor, half of it green with moss and low shrubs in a neat grid of survey plots, half '
         'left bare and red with only the first lichens. A line of small white field huts, a scientist on a path '
         'between the plots, the far crater wall under a sky turning from butterscotch to blue. Green, rust red, '
         'pale sand, blue.')

# ---------------------------------------------------------------- the megaproject chain (template ENDGAME 8d)
PROJ = []


def P(**k):
    PROJ.append(k)


P(key='DG_L1_SHIELD', name='L1 Dipole Shield', tech=AM, prereq=None, cats=[EARTH, MARTIAN],
  eff=[('iGlobalHealth', 1)],
  summary='+1 health in every city of the team',
  pedia="At NASA's Planetary Science Vision 2050 workshop in 2017, Jim Green and colleagues proposed a magnetic "
        "shield for Mars: a dipole field of perhaps one or two tesla, generated at the Mars-Sun L1 point about a "
        "million kilometres sunward of the planet and strong enough that Mars would lie in the sheltered tail of "
        "this artificial magnetosphere. With the solar wind held off, they argued, the planet's atmosphere would stop "
        "being stripped away and could thicken; a warming of about four degrees would release the carbon dioxide "
        "frozen over the northern polar cap. The shield is a station of superconducting coils and the power plants "
        "that feed them, kept at the L1 point for as long as Mars is to keep its air.",
  strategy="The first great undertaking of the Garden: health in every city. It opens the Kuiper Ice Convoys.",
  icon='A ring-shaped station of glowing coils hanging in space between a small yellow Sun and Mars, curved field '
       'lines bending the solar wind around the planet. Blue, yellow, rust red.',
  splash='Deep space between the Sun and Mars: a great ring station of superconducting coils and radiator fins hangs '
         'in the foreground, faint blue magnetic field lines curving out from it in a wide teardrop that encloses the '
         'small red disc of Mars far behind; a glittering stream of solar-wind particles from the bright Sun on the '
         'left is turned aside around it. Black, blue, gold, rust red.')

P(key='DG_ICE_CONVOYS', name='Kuiper Ice Convoys', tech=VI, prereq='DG_L1_SHIELD',
  cats=[EARTH, MARTIAN, SOLAR, JOVIAN, TITANIC],
  eff=[('CommerceModifiers', commerce(10))],
  summary='+10 percent gold in every city of the team',
  pedia="Zubrin and McKay's plan of 1993 needed patience more than miracles: find ammonia-rich bodies in the outer "
        "Solar System, set nuclear engines on them that burn their own ice as propellant, push for ten years and let "
        "them coast for twenty more. Forty such missions, they reckoned, would double the nitrogen in the air of "
        "Mars, and one launched every year would give most of the planet a temperate climate within about half a "
        "century. They also warned that each impact would release as much energy as seventy thousand one-megaton "
        "bombs, so the convoys aim at empty ground far from any town. The Kuiper Ice Convoys are that programme "
        "carried out over generations: survey ships, tugs and tracking stations that keep a steady rain of ice and "
        "gas falling on the inner worlds.",
  strategy="The second great undertaking of the Garden: ice and gases become the trade of the Solar System, ten "
           "percent more gold in every city. Needs the L1 Dipole Shield; opens The First Sowing.",
  icon='A line of icy bodies with rocket engines at their sides strung out along a curving path towards a red planet. '
       'White, blue, rust red.',
  splash='The outer Solar System: a convoy of icy bodies, each with a nuclear engine and a small tug clamped to its '
         'side, strung out along a gently curving line of exhaust plumes against the stars; the ringed disc of '
         'Saturn glows behind them, and far ahead a tiny red Mars. Ice white, blue, gold, black.')

P(key='DG_FIRST_SOWING', name='The First Sowing', tech=GS, prereq='DG_ICE_CONVOYS', cats=[EARTH, MARTIAN, LUNAR],
  eff=[('iGlobalHappiness', 2)],
  summary='+2 happiness in every city of the team',
  pedia="James Graham's plan of 2004 for the living Mars began with the smallest organisms: once the planet was warm "
        "and wet enough, microbes, algae and lichens would be spread first, then mosses, then the plants of the polar "
        "deserts and the tundra, each preparing the ground for the next, until forest could stand in the lowlands. "
        "The First Sowing is the moment that plan becomes a campaign: aircraft and landers spread inoculum and seed "
        "over whole regions at once, in the order the succession surveys have tested, and the slow greening of the "
        "planet begins in earnest.",
  strategy="The last great undertaking of the Garden: two more happiness in every city. Needs the Kuiper Ice Convoys.",
  icon='A low-flying aircraft trailing a green cloud of seed and spores over red Martian plains. Green, rust red, '
       'white.',
  splash='A wide Martian plain at morning: a line of long-winged aircraft flies low over the red ground, each trailing '
         'a pale green cloud of spores and seed that settles in broad bands; behind them earlier bands already show '
         'as a faint green wash on the land, and a small crater lake shines in the distance under a butterscotch sky. '
         'Rust red, pale green, gold.')

# ---------------------------------------------------------------- chronicle events (guide 5.3) and the Epilogue (5.1)
# Every trigger: iWeight -1, not recurring, bPickCity + BuildingsRequired (one building), WorldNewsTexts, not paced.
# Every choice is free; none uses iCulture, iTechPercent, a gold cost or a population loss (memory
# c2c-event-authoring-gotchas): a -1 trigger whose choices were all unavailable would re-fire every turn.
EVENTS = []


def E(**k):
    EVENTS.append(k)


def gold(n, rnd):
    return [('iGold', n), ('iRandomGold', rnd), ('bGameSpeedScale', 1)]


def happy_turns(n):
    return [('iHappyTurns', n)]


def free_spec(spec, n):
    return [('FreeSpecialistCounts', specialists([(spec, n)], free=True))]


def bxc(building, ctype, n):
    return [('BuildingExtraCommerces', ('raw', [('BuildingExtraCommerce', [('Building', building),
                                                                            ('CommerceType', ctype),
                                                                            ('iExtraCommerce', n)])]))]


def grant(building):
    return [('Building', building), ('iBuildingChange', 1)]


E(key='INSTITUTE', building='BUILDING_HZ_GARDEN_INSTITUTE', station=1,
  news="The %s1_civ_adjective people have founded an Institute of Planetary Ecology, to plan the greening of dead "
       "worlds and the healing of their own.",
  body="In %s2_city the Institute of Planetary Ecology opens its doors. Its first hall holds a globe of Mars as it is - "
       "red, dry and cold - and beside it an empty pedestal for the Mars that our grandchildren's grandchildren may "
       "walk on. The founders have drawn up the long plan: shield the planet, give it water and air, sow it in the "
       "right order, and all the while heal the Earth we came from. They ask how the beginning should be marked.",
  choices=[("Send the first survey teams to Mars at once.", free_spec('SPECIALIST_SCIENTIST', 3)),
           ("Endow the Institute for a generation.", bxc('BUILDING_HZ_GARDEN_INSTITUTE', 'COMMERCE_RESEARCH', 40)),
           ("Open its gardens to everyone in the city.", happy_turns(20))],
  art='The opening day of a research institute on Earth: a crowd in a glass-roofed hall around a large globe of Mars '
      'beside an empty pedestal, a scientist unrolling a long plan on a table. Warm light, rust red, green.')

E(key='RESTORATION', building='BUILDING_HZ_GARDEN_RESTORATION', station=2,
  news="The %s1_civ_adjective people have begun the Great Restoration of their home world.",
  body="The charter of the Great Restoration is signed in %s2_city. The last smelters and power plants of the old "
       "industrial heartlands are being shut down as their work moves into space, and the land they leave is not "
       "to be built on again: bogs will be rewetted, rivers set free, the steppe given back to the herds. Old people "
       "who remember the smog have come to watch. The Restoration's first commissioners ask for a beginning.",
  choices=[("Declare a holiday for the home world.", happy_turns(20)),
           ("Give the first restored land to the people of the city.", [('iHealth', 2)]),
           ("Fund the Restoration's work from the city's treasury of culture.",
            bxc('BUILDING_HZ_GARDEN_RESTORATION', 'COMMERCE_CULTURE', 50))],
  art='A crowd on the steps of an old town hall at the signing of a charter, behind them a closed factory with cold '
      'chimneys and green hills beyond. Grey stone, green, warm light.')

E(key='GREEN_MARS', building='BUILDING_HZ_GARDEN_GREEN_MARS', station=3,
  news="A quarter of Mars is green under the care of the %s1_civ_adjective people.",
  body="The survey is complete, and %s2_city has the news first: a quarter of Mars is green. From orbit the planet "
       "shows a new colour along its lowlands and crater floors - lichen and moss on the high plains, meadows in the "
       "valleys, the first dark woods around the lakes. The air is still too thin to breathe, but the colonists "
       "walk out in light masks where their grandparents needed pressure suits. The gardeners ask what to do with "
       "the day.",
  choices=[("Let the colonists walk out under the open sky.", happy_turns(30)),
           ("Sell the first Martian harvests across the Solar System.", gold(50000, 25000)),
           ("Found a school of Martian ecology in the capital.", free_spec('SPECIALIST_SCIENTIST', 3))],
  art='Mars seen from orbit, its northern lowlands and crater floors washed with green around blue lakes, a thin '
      'blue haze along the limb. Rust red, green, blue, black space.')

E(key='LIVING_WORLDS', building='BUILDING_HZ_GARDEN_LIVING_WORLDS', station=4,
  news="The %s1_civ_adjective people now keep three living worlds.",
  body="With the third terraformed world in our care, the gardeners of %s2_city have done what no one had done "
       "before: they have learned the craft. Each world taught a different lesson - one too cold, one too hot, one "
       "too small to hold its air without help - and each lesson is now written down. Delegates from all three "
       "worlds have come to the capital and ask how the day should be remembered.",
  choices=[("Hold a festival on all three worlds at once.", happy_turns(30)),
           ("Train a new generation of planetary gardeners.", free_spec('SPECIALIST_GREAT_SCIENTIST', 1)),
           ("Open the living worlds to travellers.", gold(60000, 30000))],
  art='Three delegates in different coats standing before three hanging globes - a greened Mars, a cloudy Venus, a '
      'green and grey Moon - in a great hall. Rust red, ochre, grey, green.')

E(key='BOREALIS', building='BUILDING_HZ_BOREALIS_SEA', station=0,
  news="The %s1_civ_adjective people have filled the first sea of Mars.",
  body="Waves are breaking on a Martian shore. The Borealis Sea below %s2_city is still shallow and grey, and its "
       "water is cold enough to stop a heart, but the wind raises whitecaps on it and the first boats have put out "
       "from the harbour. Children who have never seen the oceans of the Earth stand at the water's edge and watch "
       "a horizon made of water. The harbour master asks how the sea should be opened.",
  choices=[("Launch the first ships of the Borealis Sea.", bxc('BUILDING_HZ_BOREALIS_SEA', 'COMMERCE_GOLD', 50)),
           ("Name its coasts after the explorers of Mars.", [('iHappy', 2)]),
           ("Let the people come down to the shore.", happy_turns(20))],
  art='Children in warm coats and small breathing masks at the edge of a grey Martian sea, low waves breaking, a '
      'harbour with a few boats and red cliffs behind. Grey-blue, rust red, butterscotch sky.')

E(key='MAMMOTH', building='BUILDING_HZ_MAMMOTH_STEPPE_RESERVE', station=0,
  news="Great herds roam the north again in the Mammoth Steppe Reserve of the %s1_civ_adjective people.",
  body="The rangers of the Mammoth Steppe Reserve near %s2_city send word that the herds have crossed the river: "
       "tens of thousands of horses, bison, musk oxen and reindeer moving south together over the grass, as their "
       "kind did before the ice age ended. Where they pass, the snow is trampled and the frozen ground beneath stays "
       "frozen. The rangers ask what the city should do.",
  choices=[("Keep the herds' paths secret and leave them in peace.", [('iHealth', 2)]),
           ("Open the reserve to visitors for one summer each year.",
            bxc('BUILDING_HZ_MAMMOTH_STEPPE_RESERVE', 'COMMERCE_GOLD', 40)),
           ("Let the children name the first calf born in the reserve.", happy_turns(20))],
  art='A great herd of bison and shaggy horses crossing a shallow northern river onto golden grassland, a ranger on '
      'horseback watching from a low hill. Gold, brown, river blue.')

E(key='EPILOGUE', building='BUILDING_HZ_GARDEN_FINALE', station=5,
  news="The %s1_civ_adjective people have completed the Garden of Worlds. Where there was dust, there is life.",
  body="It is done, and it will never be done. In %s2_city the last quarter of the Garden of Worlds has been planted, "
       "and its paths join the life of every world we have made to live: the oaks and meadows of the Earth, the "
       "lichens, larches and lakes of Mars, the silver orchards of the Moon. Ten generations ago Mars was a desert of "
       "rust under a black-blue sky, and the Earth was choking on its own smoke. Now there are rivers on Mars that "
       "no one alive remembers being dug, and wolves in valleys where factories stood. Nothing in this work was "
       "quick, and nothing in it will stay without care: a world made to live must be looked after for as long as "
       "people last. So the gardeners have written a covenant, that no world we have greened will be let die and "
       "that every generation will hand on more life than it received. The whole people is invited to swear to it. "
       "The gardeners ask only how the day should be kept.",
  choices=[("Swear the covenant together, in every city, at the same hour.",
            grant('BUILDING_HZ_GARDENERS_COVENANT') + happy_turns(20)),
           ("Swear the covenant, and send the best young scientists to the worlds still barren.",
            grant('BUILDING_HZ_GARDENERS_COVENANT') + free_spec('SPECIALIST_GREAT_SCIENTIST', 2)),
           ("Swear the covenant, and give the Garden's first seeds to every city.",
            grant('BUILDING_HZ_GARDENERS_COVENANT') + [('iHealth', 5)])],
  art='A great crowd standing among the terraces of a vast garden on a greened Mars at sunset, hands raised to swear '
      'an oath, a round archive building at the centre and a pale blue sky above. Green, gold, rust red, blue.')

# ---------------------------------------------------------------- concept pages (as round 1's PD Sol pages)
L = lambda t, s: '[LINK=%s]%s[\\LINK]' % (t, s)
NL, P2, BUL = '[NEWLINE]', '[PARAGRAPH:2]', '[NEWLINE][ICON_BULLET]'


def bold(s):
    return '[BOLD]%s[\\BOLD]' % s


CONCEPTS = [
    dict(key='DG_GARDEN', name='Destiny - The Garden',
         text=(bold('The Garden') + " is one of the five destinies that can end a civilization's story in the "
               "Stellar age: the destiny of life. A people that takes this road makes dead worlds live and heals the "
               "living one it came from - Mars turned green, other worlds given air and water, the Earth restored "
               "once its heavy industry has gone into space. It is won by gardening, not by conquest." + P2 +
               bold('The five stations') +
               BUL + '1. ' + L('BUILDING_HZ_GARDEN_INSTITUTE', 'Institute of Planetary Ecology') + ' - a National '
               'Wonder on ' + L(ECO, 'Ecopoiesis') + '; it needs the capstones of the Grove and the Cloud in your '
               'empire.' +
               BUL + '2. ' + L('BUILDING_HZ_GARDEN_RESTORATION', 'The Great Restoration') + ' - a National Wonder on '
               + L(ER, 'Earth Restoration') + ', built on Earth; it needs the Institute and live restoration '
               'buildings: four ' + L(DAC, 'Direct Air Capture Plants') + ', three ' + L(REWILD, 'Rewildernesses')
               + ' and two ' + L(BRA, 'Biosphere Restoration Agencies') + '.' +
               BUL + '3. ' + L('BUILDING_HZ_GARDEN_GREEN_MARS', 'The Greening of Mars') + ' - placed in your capital '
               'when a quarter of all Martian land on the map (and never fewer than 12 plots) is ' +
               L(GM, 'Green Mars') + ' inside your borders.' +
               BUL + '4. ' + L('BUILDING_HZ_GARDEN_LIVING_WORLDS', 'Three Living Worlds') + ' - placed in your capital '
               'when you own three of the seventeen Terraformed World Wonders, such as ' +
               L('BUILDING_TERRAFORMED_MARS', 'Terraformed Mars') + ' or ' +
               L('BUILDING_TERRAFORMED_LUNA', 'Terraformed Luna') + '.' +
               BUL + '5. ' + L('BUILDING_HZ_GARDEN_FINALE', 'The Garden of Worlds') + ' - the finale, a World '
               'Wonder on ' + L(GS, 'Guided Succession') + ' that needs the other four stations.' + P2 +
               bold('How it is won') + NL + "Completing the Garden of Worlds wins the Garden victory at the end of "
               "that turn, if the Garden victory is enabled at game setup. In a game with the Mastery victory no "
               "other victory ends the game; the destiny is then recorded as fulfilled, and in every game the "
               "Epilogue tells the end of the story and grants " +
               L('BUILDING_HZ_GARDENERS_COVENANT', "The Gardeners' Covenant") + ", a lasting reward for the whole "
               "empire." + P2 + bold('What you need') + NL + "A map with Mars: the Solar System map or a map like "
               "it. On a map without Martian land the Greening of Mars, and so the Garden, cannot be completed. The "
               "computer players build the institutes for their own value but do not terraform plots, so the "
               "Garden is above all a road for the human player.")),
    dict(key='DG_GARDEN_ROAD', name='Destiny - The Road of the Garden',
         text=(bold('Before the road') + NL + "The Garden's first station needs the capstones of two threads of "
               "craft that begin long before space: the Grove (gardens and designed landscapes) and the Cloud "
               "(weather and climate). Build their ordinary buildings early and raise both capstones whenever their "
               "technologies allow; they never go out of date." + P2 + bold('The technologies of the road') +
               BUL + L(AM, 'Artificial Magnetospheres') + ' (Transhuman) - shelter from the solar wind: the ' +
               L('BUILDING_HZ_AURORA_WATCH_STATION', 'Aurora Watch Station') + ', the ' +
               L('BUILDING_HZ_MINI_MAGNETOSPHERE_CANOPY', 'Mini-Magnetosphere Canopy') + ' and the ' +
               L('PROJECT_HZ_DG_L1_SHIELD', 'L1 Dipole Shield') + '.' +
               BUL + L(ECO, 'Ecopoiesis') + ' - the ' + L('BUILDING_HZ_GARDEN_INSTITUTE', 'Institute of Planetary '
               'Ecology') + '.' +
               BUL + L(VI, 'Volatile Import') + ' (Stellar) - water and gas for the dry worlds: the ' +
               L('BUILDING_HZ_COMET_STEERING_STATION', 'Comet Steering Station') + ', the ' +
               L('BUILDING_HZ_ICE_RECEIVING_BASIN', 'Ice Receiving Basin') + ' (fresh water for a Martian or lunar '
               'city), the ' + L('BUILDING_HZ_NITROGEN_EXPORT_WORKS', 'Nitrogen Export Works') + ' on Venus, the ' +
               L('BUILDING_HZ_BOREALIS_SEA', 'Borealis Sea') + ' and the ' +
               L('PROJECT_HZ_DG_ICE_CONVOYS', 'Kuiper Ice Convoys') + '.' +
               BUL + L(ER, 'Earth Restoration') + ' - the ' + L('BUILDING_HZ_GARDEN_RESTORATION',
                                                                  'The Great Restoration') + ', the ' +
               L('BUILDING_HZ_BROWNFIELD_RECLAMATION_OFFICE', 'Brownfield Reclamation Office') + ', the ' +
               L('BUILDING_HZ_RIVER_RESTORATION_AUTHORITY', 'River Restoration Authority') + ' and the ' +
               L('BUILDING_HZ_MAMMOTH_STEPPE_RESERVE', 'Mammoth Steppe Reserve') + '.' +
               BUL + L(GS, 'Guided Succession') + ' - the ' +
               L('BUILDING_HZ_SUCCESSION_SURVEY_STATION', 'Succession Survey Station') + ', the ' +
               L('BUILDING_HZ_JEZERO_SUCCESSION_RESERVE', 'Jezero Succession Reserve') + ', ' +
               L('PROJECT_HZ_DG_FIRST_SOWING', 'The First Sowing') + ' and the finale.' + P2 +
               bold('Greening Mars') + NL + "With " + L('TECH_PLANETARY_TERRAFORMING', 'Planetary Terraforming') +
               ", the " + L('UNIT_MARTIAN_WORKER', 'Martian Worker') + " can turn any Martian plot into " +
               L(GM, 'Green Mars') + " with the order Terraform towards Green Mars (from " +
               L('TECH_LUNAR_TERRAFORMING', 'Lunar Terraforming') + " the " + L('UNIT_LUNAR_WORKER', 'Lunar Worker') +
               " does the same for the Moon). Green land pays at once - new improvements and "
               "buildings grow on it - and it is what the third station counts: a quarter of every Martian plot on "
               "the map, inside your borders. Found or win enough Martian cities to hold that much land, and keep "
               "your workers terraforming for many turns." + P2 + bold('Living worlds') + NL + "The seventeen "
               "Terraformed World Wonders each need a long list of buildings in their own city - read the entry of " +
               L('BUILDING_TERRAFORMED_MARS', 'Terraformed Mars') + " early. The Institute of Planetary Ecology "
               "makes every one of them faster to build, and the Borealis Sea speeds Terraformed Mars further. Each "
               "is unique in the world: rivals may take the bodies you are waiting for." + P2 +
               bold('The great undertakings') + NL + "Three projects of your team follow one another: the L1 Dipole "
               "Shield, the Kuiper Ice Convoys and The First Sowing. They are not stations, but each brings health, "
               "gold or happiness to every city of yours." + P2 + bold('The finale') + NL + "When the four stations "
               "stand, a city of more than 40 people can build " + L('BUILDING_HZ_GARDEN_FINALE',
                                                                      'The Garden of Worlds') +
               " (base cost 150,000 production; it cannot be bought with gold). Its Epilogue follows on the same "
               "turn.")),
]

HINTS = [
    "The Garden's Institute of Planetary Ecology needs the capstones of the Grove and the Cloud - and it makes every "
    "Terraformed World Wonder faster to build.",
    "An Ice Receiving Basin gives a Martian or lunar city fresh water, and a city with one can raise the Borealis Sea, "
    "the first sea of Mars.",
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


def btype(e):
    return 'BUILDING_' + e['key']


def bcost(e):
    k = e['kind']
    if k in ('MARKER', 'REWARD'):
        return -1
    if k == 'FINALE':
        return FINALE_COST
    return cost(e['tech'], k)


def building_xml(e):
    t = btype(e)
    k = e['kind']
    L_ = [('Type', t)]
    if k in ('WW', 'FINALE'):
        L_.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    if e.get('station'):
        L_.append(('VictoryThresholds', victory()))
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
    if k not in ('MARKER', 'REWARD'):
        s = e['sizes']
        L_ += [('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]), ('iCostMaterialsModifier', s[2]),
               ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', e['hurry'])]
    L_ += e['eff']
    L_.append(('iAsset', {'WW': 20, 'FINALE': 20, 'NW': 12, 'REG': 6, 'MARKER': 5, 'REWARD': 5}[k]))
    L_.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L_ += [('iConquestProb', 100), ('bNukeImmune', 1)]
    elif k == 'FINALE':
        L_ += [('iConquestProb', 0), ('bNukeImmune', 1)]
    elif k == 'NW':
        L_.append(('bNeverCapture', 1))
    elif k in ('MARKER', 'REWARD'):
        L_ += [('bNeverCapture', 1), ('bNukeImmune', 1)]
    else:
        L_.append(('iConquestProb', 66))
    if e['props']:
        L_.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<!-- %s: %s -->' % (e['name'], e['summary'])]
    out.append('\t\t<BuildingInfo>')
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def ptype(p):
    return 'PROJECT_HZ_' + p['key']


def project_xml(p):
    t = ptype(p)
    L_ = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('MapCategoryTypes', [('MapCategoryType', c) for c in p['cats']]),
          ('TechPrereq', p['tech']), ('iMaxTeamInstances', 1), ('iCost', cost(p['tech'], 'PROJECT'))]
    if p['prereq']:
        L_.append(('PrereqProjects', [('PrereqProject', [('ProjectType', 'PROJECT_HZ_' + p['prereq']),
                                                         ('iNeeded', 1)])]))
    L_ += p['eff']
    L_ += [('MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + p['key']),
           ('Button', 'Art/Interface/Buttons/Horizons/hz_proj_%s.dds' % p['key'].lower())]
    out = ['\t\t<!-- %s: %s -->' % (p['name'], p['summary']), '\t\t<ProjectInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ProjectInfo>')
    return out


BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'


def trig_type(ev):
    return 'EVENTTRIGGER_HZ_DG_' + ev['key']


def ev_type(ev, i):
    return 'EVENT_HZ_DG_%s_%d' % (ev['key'], i)


def trigger_xml(ev):
    t = trig_type(ev)
    L_ = [('Type', t), ('WorldNewsTexts', [('Text', 'TXT_KEY_' + t)]),
          ('TriggerTexts', [('TriggerText', [('Text', 'TXT_KEY_EVENT_TRIGGER_HZ_DG_%s_1' % ev['key']), ('Era', 'NONE')])]),
          ('EventArt', 'Art/Event_Images/Horizons/hz_dg_%s.dds' % ev['key'].lower()),
          ('iPercentGamesActive', 100), ('iWeight', -1),
          ('BuildingsRequired', [('Building', ev['building'])]), ('iNumBuildings', 1),
          ('Events', [('Event', ev_type(ev, i + 1)) for i in range(len(ev['choices']))]),
          ('bPickCity', 1), ('bShowPlot', 0)]
    out = ['\t\t<EventTriggerInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</EventTriggerInfo>')
    return out


def event_xml(ev):
    out = []
    for i, (txt, eff) in enumerate(ev['choices']):
        L_ = [('Type', ev_type(ev, i + 1)), ('Description', 'TXT_KEY_' + ev_type(ev, i + 1)), ('bPickCity', 1)]
        L_ += eff
        L_ += [('Button', BUTTON), ('iAIValue', 1)]
        out.append('\t\t<EventInfo>')
        for tag, v in L_:
            emit_value(out, 3, tag, v)
        out.append('\t\t</EventInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for e in TECHS:
        t = 'TXT_KEY_' + e['type']
        out += [(t, PLAN[e['type']]['name']), (t + '_PEDIA', e['pedia']), (t + '_QUOTE', e['quote']),
                (t + '_STRATEGY', e['strategy'])]
    for e in SPEC:
        t = 'TXT_KEY_' + btype(e)
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
        if e.get('help'):
            out.append((t + '_HELP', e['help']))
    for p in PROJ:
        t = 'TXT_KEY_' + ptype(p)
        out += [(t, p['name']), (t + '_PEDIA', p['pedia']), (t + '_STRATEGY', p['strategy'])]
    for ev in EVENTS:
        out += [('TXT_KEY_' + trig_type(ev), ev['news']),
                ('TXT_KEY_EVENT_TRIGGER_HZ_DG_%s_1' % ev['key'], ev['body'])]
        for i, (txt, eff) in enumerate(ev['choices']):
            out.append(('TXT_KEY_' + ev_type(ev, i + 1), txt))
    for c in CONCEPTS:
        t = 'TXT_KEY_CONCEPT_HZ_' + c['key']
        out += [(t, c['name']), (t + '_PEDIA', c['text'])]
    return out      # the two hints go to hints_DG.json only (the tools turn them into hint entries, as for round 7)


def head(comment):
    return ["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s -->' % comment]


def main():
    M = os.path.join(DG, 'Modules', 'Horizons')
    # buildings
    x = head('Horizons module, batch DG (round 8 "Crescendo"): the Garden - five stations of the destiny (two built '
             'National Wonders, two markers granted by HzCrescendo.py, the finale), %d ordinary buildings, %d World '
             'Wonders and the Epilogue\'s reward. Stations carry the VictoryThreshold of VICTORY_HZ_GARDEN; no building '
             'has a VictoryPrereq. Generated by HorizonsDev/staging/DG/_work/gen_dg.py - edit there.'
             % (sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW')))
    x += ['<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        x += building_xml(e)
    x += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(M, 'Horizons_DG_CIV4BuildingInfos.xml'), '\n'.join(x))
    # projects
    x = head('Horizons module, batch DG (round 8 "Crescendo"): the megaproject chain of the Garden - three team '
             'projects, each requiring the one before (PrereqProjects), each with one empire-wide effect. Tied to the '
             'road by technology only. Generated by HorizonsDev/staging/DG/_work/gen_dg.py - edit there.')
    x += ['<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<ProjectInfos>']
    for p in PROJ:
        x += project_xml(p)
    x += ['\t</ProjectInfos>', '</Civ4ProjectInfo>', '']
    write(os.path.join(M, 'Horizons_DG_CIV4ProjectInfo.xml'), '\n'.join(x))
    # triggers
    x = head('Horizons module, batch DG (round 8 "Crescendo"): the chronicle events of the Garden (one-time milestones, '
             'iWeight -1, fire when the building exists, not paced) and its Epilogue. Pure XML. Generated by '
             'HorizonsDev/staging/DG/_work/gen_dg.py - edit there.')
    x += ['<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventTriggerInfos>']
    for ev in EVENTS:
        x += trigger_xml(ev)
    x += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>', '']
    write(os.path.join(M, 'Horizons_DG_CIV4EventTriggerInfos.xml'), '\n'.join(x))
    # events
    x = head('Horizons module, batch DG (round 8 "Crescendo"): the choices of the Garden\'s chronicle events and '
             'Epilogue - all free; no iCulture, no iTechPercent, no cost. Generated by '
             'HorizonsDev/staging/DG/_work/gen_dg.py - edit there.')
    x += ['<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventInfos>']
    for ev in EVENTS:
        x += event_xml(ev)
    x += ['\t</EventInfos>', '</Civ4EventInfos>', '']
    write(os.path.join(M, 'Horizons_DG_CIV4EventInfos.xml'), '\n'.join(x))
    # concepts
    x = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch DG (round 8 "Crescendo"): two Civilopedia concept pages on the Garden. Generated '
         'by HorizonsDev/staging/DG/_work/gen_dg.py - edit there. -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<NewConceptInfos>']
    for c in CONCEPTS:
        t = 'CONCEPT_HZ_' + c['key']
        x += ['\t\t<NewConceptInfo>', '\t\t\t<Type>%s</Type>' % t, '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
              '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t, '\t\t</NewConceptInfo>']
    x += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    write(os.path.join(M, 'Horizons_DG_CIV4NewConceptInfos.xml'), '\n'.join(x))
    # text
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(DG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DG_CIV4GameText.xml'), '\n'.join(txt))
    # techs_DG.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for e in TECHS:
        rows.append('\t'.join((e['type'], e['advisor'], e['flavors'], e['effects'], e['quote_source'])))
    write(os.path.join(DG, 'techs_DG.tsv'), '\n'.join(rows) + '\n')
    # hints
    write(os.path.join(DG, 'hints_DG.json'), json.dumps(HINTS, indent=2) + '\n')
    # art requests
    art = ['id\tkind\tsubject\tbrief']
    for e in TECHS:
        art.append('\t'.join(('hz_tech_' + e['type'][len('TECH_HZ_'):].lower(), 'icon',
                              PLAN[e['type']]['name'] + ' (technology)',
                              e['icon'] + ' Technology icon: one bold emblem, readable at 48 px; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        what = {'REG': 'building', 'NW': 'National Wonder', 'WW': 'World Wonder', 'MARKER': 'destiny station (granted)',
                'FINALE': 'World Wonder, finale of the Garden', 'REWARD': 'granted building (Epilogue reward)'}[e['kind']]
        art.append('\t'.join((i, 'icon', '%s (%s)' % (e['name'], what),
                              e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e.get('splash'):
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' Wonder splash; no readable text.')))
    for p in PROJ:
        i = 'hz_proj_' + p['key'].lower()
        art.append('\t'.join((i, 'icon', p['name'] + ' (project)', p['icon'] + ' Button icon; no text.')))
        art.append('\t'.join((i, 'splash', p['name'] + ' (project)', p['splash'] + ' Project splash; no readable text.')))
    for ev in EVENTS:
        art.append('\t'.join(('hz_dg_' + ev['key'].lower(), 'event', 'event %s' % trig_type(ev),
                              ev['art'] + ' Event picture; no readable text.')))
    write(os.path.join(DG, 'art_DG.tsv'), '\n'.join(art) + '\n')

    print('written: %d techs, %d buildings, %d projects, %d triggers (%d choices), %d concepts, %d text keys, %d art rows'
          % (len(TECHS), len(SPEC), len(PROJ), len(EVENTS), sum(len(ev['choices']) for ev in EVENTS), len(CONCEPTS),
             len(text_entries()), len(art) - 1))
    for e in SPEC:
        print('  %-7s %-34s %-34s %7d  %s' % (e['kind'], btype(e), e.get('tech') or '-', bcost(e), e['summary']))
    for p in PROJ:
        print('  PROJECT %-32s %-34s %7d  %s' % (ptype(p), p['tech'], cost(p['tech'], 'PROJECT'), p['summary']))


if __name__ == '__main__':
    main()
