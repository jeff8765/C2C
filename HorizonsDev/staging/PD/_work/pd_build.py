# -*- coding: utf-8 -*-
"""Horizons batch PD: generates the three deliverable XML files from the page / hint texts below.

    python pd_build.py

Writes (relative to S\\staging\\PD):
    Modules\\Horizons\\Horizons_PD_CIV4NewConceptInfos.xml
    Modules\\Horizons\\Horizons_PD_CIV4Hints.xml
    XML\\GameText\\Modules\\Horizons\\Horizons_PD_CIV4GameText.xml
The texts are the single source; edit them here and re-run, then run pd_check.py and hz_validate.py.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..'))

P2 = '[PARAGRAPH:2]'
NL = '[NEWLINE]'
BU = '[NEWLINE][ICON_BULLET]'
FOOD, PROD, RES, GOLD, CULT, HAPPY, HEALTHY, UNHEALTHY = ('[ICON_FOOD]', '[ICON_PRODUCTION]', '[ICON_RESEARCH]', '[ICON_GOLD]',
                                                           '[ICON_CULTURE]', '[ICON_HAPPY]', '[ICON_HEALTHY]', '[ICON_UNHEALTHY]')


def L(target, text):
    return '[LINK=%s]%s[\\LINK]' % (target, text)


def B(text):
    return '[BOLD]%s[\\BOLD]' % text


def HL(text):
    return '[COLOR_HIGHLIGHT_TEXT]%s[COLOR_REVERT]' % text


def H(text, first=False):
    """section heading; a blank line before it unless it opens the page"""
    return ('' if first else P2) + B(text) + NL


def T(t, text):
    return L('TECH_' + t, text)


def Bd(t, text):
    return L('BUILDING_' + t, text)


def U(t, text):
    return L('UNIT_' + t, text)


def I(t, text):
    return L('IMPROVEMENT_' + t, text)


def C(t, text):
    return L('CONCEPT_HZ_SOL_' + t, text)


def Cv(t, text):
    return L('CIVIC_' + t, text)


PAGES = []   # (NAME, title, body)


def page(name, title, *chunks):
    PAGES.append((name, title, ''.join(chunks)))


# ------------------------------------------------------------------------------------------------ 01
page('SOL_OVERVIEW', 'Sol 01 - The Road to the Dyson Swarm',
     "In this version of Caveman2Cosmos the technology tree ends inside the Solar System: it stops in the Stellar era, and its last "
     "technology opens the ", C('VICTORY', 'Dyson Swarm victory'), ".",
     P2, B('The eras after Information'),
     BU, HL('Nanotech'), " - the first colonies. ", T('ADVANCED_ENVIRONMENTAL_SYSTEMS', 'Advanced Environmental Systems'),
     " opens cislunar space, ", T('LUNAR_COLONIZATION', 'Lunar Colonization'), " the Moon, and ",
     T('PLANETARY_COLONIZATION', 'Planetary Colonization'), " Mars and Venus.",
     BU, HL('Transhuman'), " - ", T('DEEP_SPACE_COLONIES', 'Deep Space Colonies'),
     " opens Mercury, the asteroid belt and the giant planets, ", T('ABYSS_COLONIZATION', 'Abyss Colonization'),
     " opens Titan, and the first orbital megastructures are raised.",
     BU, HL('Stellar'), " - space cities grow enormous, the swarm closes around the Sun and the game is decided.",
     H('How it ends'),
     "Research ", T('KARDASHEV_ASCENSION', 'Kardashev Ascension'), ", the last and by far the most expensive technology, then complete the ",
     Bd('DYSON_SWARM_COORDINATOR', 'Dyson Swarm Coordinator'), " in the deep-space city that holds the ",
     Bd('SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere'),
     ". Getting there takes colonies on several worlds, a ladder of megastructures and an enormous amount of research. The older "
     "victories are still in the game - the Space Race can be won a whole era earlier - so decide at setup which ones you allow.",
     H('What you need'),
     "A map that contains space. On the ", C('MAP', 'Sol map'),
     " every civilization starts on Earth and the rest of the map is the Solar System.",
     H('The rest of this guide'),
     C('VICTORY', 'Sol 02'), " the victory step by step. ", C('CITIES', 'Sol 03'), " space cities and colony cores. ",
     C('FOOD', 'Sol 04'), " food. ", C('INDUSTRY', 'Sol 05'), " industry. ", C('CISLUNAR_LUNA', 'Sol 06'), " cislunar space and Luna. ",
     C('MARS_VENUS', 'Sol 07'), " Mars and Venus. ", C('BELT_JUPITER', 'Sol 08'), " Mercury, the Belt and Jupiter. ",
     C('TITAN_OUTER', 'Sol 09'), " Titan and the outer system. ", C('RESEARCH', 'Sol 10'), " research and the swarm. ",
     C('WONDERS_CIVICS', 'Sol 11'), " wonders and civics. ", C('MAP', 'Sol 12'), " the map.")

# ------------------------------------------------------------------------------------------------ 02
page('SOL_VICTORY', 'Sol 02 - The Dyson Swarm Victory',
     "Completing the ", Bd('DYSON_SWARM_COORDINATOR', 'Dyson Swarm Coordinator'),
     " wins the game, if the game was set up for it. The Dyson Swarm victory must be enabled, or the Coordinator cannot be built at "
     "all. Mastery must be off, because it overrides every other victory. And Space Race, still in the game and winnable an era "
     "earlier, is best switched off.",
     P2, B('The megastructure ladder'),
     BU, Bd('CISLUNAR_ECONOMY', 'Cislunar Economy'),
     " - a National Wonder built on Earth. It needs several cislunar and lunar colonies and a list of Earth and lunar buildings, so "
     "read its entry early. It gives all your cities the effect that every O'Neill Cylinder requires.",
     BU, Bd('DEEP_SPACE_ONEILL_CYLINDER', "Deep Space O'Neill Cylinder"), " (", T('ORBITAL_MEGASTRUCTURES', 'Orbital Megastructures'), "), ",
     Bd('DEEP_SPACE_BISHOP_RING', 'Deep Space Bishop Ring'), " (", T('COLONY_ARCOLOGY', 'Colony Arcology'), ") and ",
     Bd('DEEP_SPACE_MCKENDREE_CYLINDER', 'Deep Space McKendree Cylinder'), " (", T('PLANET_ENGINEERING', 'Planet Engineering'),
     ") - built in deep-space cities. The Ring and the McKendree each need the one before in the same city and manufactured "
     "resources, mostly from other deep-space buildings.",
     BU, Bd('SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere'), " (", T('ASTROENGINEERING', 'Astroengineering'),
     ") - World Wonder. Needs a Bishop Ring in its city and three McKendree Cylinders in your empire.",
     BU, Bd('SOLAR_MATRIOSHKA_BRAIN', 'Solar Matrioshka Brain'), " (", T('STELLAR_COMPUTING', 'Stellar Computing'),
     ") - World Wonder. Needs a McKendree Cylinder in its city, and only the owner of the Dyson Sphere can build it.",
     P2, B('The Coordinator'),
     BU, "Technology: ", T('KARDASHEV_ASCENSION', 'Kardashev Ascension'), ".",
     BU, "City: the one that holds the Solar Dyson Sphere, with a population of at least 100.",
     BU, "Empire: the Solar Matrioshka Brain and five McKendree Cylinders, whatever the size of the map. One cylinder per city, "
     "so that means five developed deep-space cities.",
     BU, "Base cost 160,000 ", PROD, " before speed and difficulty modifiers. Gold cannot realistically rush it.",
     P2, B('Wonder slots'), NL,
     "The Sphere, the Brain and the Coordinator are all World Wonders, and a city can hold only as many as its culture "
     "level allows: one at first, two from Fledgling, four at Refined (unless the game option Disable - Wonder Limits is on). The "
     "Sphere city must keep a slot free for the Coordinator.",
     P2, "Sphere and Brain are unique in the world: whoever holds the Sphere city holds the only road to this victory - and it can "
     "be conquered.")

# ------------------------------------------------------------------------------------------------ 03
page('SOL_CITIES', 'Sol 03 - Space Cities and Colony Cores',
     B('A different kind of city'), NL,
     "Space terrain yields no food and no production. A space city lives on its buildings and on the improvements that space workers "
     "build around it. Its building list is different too: almost every Earth building may exist only on Earth plots, and each kind of "
     "space plot - Cislunar, Lunar, Martian, Venusian, Jovian, Titanic and Solar System - has a list of its own. Mercury, asteroids, "
     "the giant planets, their moons other than Titan, and Kuiper belt objects are Jovian and Solar System plots at once, so a city "
     "founded on one builds from both lists. A city in open space is a Solar System city only.",
     P2, B('Founding'),
     BU, U('CISLUNARSETTLER', 'Cislunar Settler'), ": trained in an Earth city with a ", Bd('SPACE_STATION', 'Space Station'),
     " or in a cislunar city with a ", Bd('CISLUNAR_FACTORY', 'Cislunar Factory'), ".",
     BU, U('LUNARSETTLER', 'Lunar Settler'), " and ", U('PLANETARYSETTLER', 'Planetary Settler'),
     " (Mars and Venus): the same buildings, plus Rocket Fuel.",
     BU, U('ONEILLSETTLER', 'Deep Space Settler'), ": founds on any plot that can hold a city. Needs a ",
     Bd('CISLUNAR_SPACEPORT', 'Cislunar Spaceport'), " or a ", Bd('DEEP_SPACE_DOCKING_BAY', 'Deep Space Docking Bay'), ".",
     BU, U('MARSSETTLER', 'Martian Settler'), " and ", U('VENUS_SETTLER', 'Venus Settler'),
     ": trained on those planets, for further cities there.",
     NL, "The Cislunar, Lunar, Planetary and Deep Space Settlers found their city with a special mission button, Land, which appears "
     "on a valid plot; the Martian and Venus Settlers use the ordinary command.",
     P2, B('Colony cores'), NL,
     "Every space city automatically receives the free Space Colony building of its body, provided you know the technology that "
     "opens it: ",
     Bd('SPACE_COLONY_CISLUNAR', 'Cislunar'), ", ", Bd('SPACE_COLONY_LUNAR_BASE', 'Lunar Base'), ", ",
     Bd('SPACE_COLONY_MARTIAN', 'Martian'), ", ", Bd('SPACE_COLONY_VENUS', 'Venus'), ", ",
     Bd('SPACE_COLONY_TITAN_BASE', 'Titan Base'), " or ", Bd('SPACE_COLONY_DEEP_SPACE', 'Deep Space'),
     ". Most cores start the city with a block of ", PROD, " and some ", RES,
     ", and all of them grow with your technologies: about a dozen techs add ", FOOD, ", ", HAPPY, " and ", HEALTHY,
     ", with by far the largest steps in the Stellar era (see ", C('FOOD', 'Sol 04'),
     "). Many other space buildings require the core. Most cores carry gold upkeep - the Lunar Base far more than the others - and "
     "the Martian core starts with a heavy health penalty, so a young colony is a burden before it is an asset.")

# ------------------------------------------------------------------------------------------------ 04
page('SOL_FOOD', 'Sol 04 - Feeding a Space City',
     "The plots around a space city yield no food until they are improved, and no improvement feeds more than a few citizens of a "
     "large city. Almost all the food of a space city comes from buildings - above all from its ", C('CITIES', 'colony core'), ".",
     P2, B("The core's food ladder"), NL,
     "Every core gains ", FOOD, " at certain technologies, and all six end up at about 15,800:",
     BU, "Nanotech - ", T('VERTICAL_FARMING', 'Vertical Farming'), " and ", T('ACCELERATED_GERMINATION', 'Accelerated Germination'),
     ", 600 together (cislunar, lunar, Martian and Venus cores only).",
     BU, "Transhuman - roughly 2,200 to 2,800 from four or five techs, among them ",
     T('ARTIFICIAL_PHOTOSYNTHESIS', 'Artificial Photosynthesis'), " and ",
     T('EXTRATERRESTRIAL_AGRICULTURE', 'Extraterrestrial Agriculture'), ".",
     BU, "Stellar - ", T('COLONY_ARCOLOGY', 'Colony Arcology'), " 375, ", T('ECOSYNTHESIS', 'Ecosynthesis'), " 625, ",
     T('STAR_LIFTING', 'Star Lifting'), " 1,500, ", T('STELLAR_ENGINE', 'Stellar Engine'), " 3,000 and ",
     T('KARDASHEV_ASCENSION', 'Kardashev Ascension'), " 7,500.",
     NL, "More than four fifths of the ladder arrives in the Stellar era, which is why space populations explode there. The same "
     "techs raise the core's ", HAPPY, " and ", HEALTHY, ", so the new citizens can be kept content and well.",
     P2, B('Why it takes so much'), NL,
     "Citizens do not eat a fixed amount: every additional citizen raises what each one consumes. Twice the population needs "
     "between three and four times the food.",
     P2, B('Other sources'),
     BU, "Food buildings, most of them with tech steps of their own: ", Bd('CISLUNAR_ENHANCED_ALGAE_FARM', 'Cislunar Enhanced Algae Farm'), ", ",
     Bd('LUNAR_GREENHOUSE_COMPLEX', 'Lunar Greenhouse Complex'), ", ", Bd('VENUS_AGRODOME', 'Venus Agrodome'), ", ",
     Bd('TITAN_BIOFACTORY', 'Titan Biofactory'), ", ", Bd('DEEP_SPACE_FARM', 'Deep Space Farm'), " and, anywhere off Earth, ",
     Bd('FB6_STACKED_HYDROPONIC_TIERS', 'Stacked Hydroponic Tiers'), ".",
     BU, "Tile improvements that grow with technology: ", I('COLONY_HYDROPONICS', 'Colony Hydroponics'), " (Moon and Mars), ",
     I('MARTIAN_FARM', 'Martian Farm'), ", ", I('VENUS_AERIAL_FARM', 'Venus Aerial Farm'), " and ",
     I('PARATERRAFORMED_ASTEROID', 'Paraterraformed Asteroid'), ".",
     NL, "A percentage food bonus multiplies only the food from worked tiles and trade routes, not the flat food of buildings, so in "
     "space it matters far less than it does on Earth.")

# ------------------------------------------------------------------------------------------------ 05
page('SOL_INDUSTRY', 'Sol 05 - Industry Off-Earth',
     B('Production cannot be bought'), NL,
     "Almost every space building, and every space settler, carries a hurry price dozens of times the normal one - up to a hundred "
     "times. In practice gold cannot rush them: a colony develops at the speed of its own ", PROD, ".",
     P2, B('Where production comes from'), NL,
     "Mostly from buildings, which give flat amounts: the colony core, factories, power plants and megastructures. Worked tiles add "
     "more once they are improved. Remember how the game adds them up: percentage bonuses multiply only what a city draws from its "
     "worked tiles and trade routes, and the flat yields of buildings are added afterwards, unmultiplied.",
     P2, B('Tile improvements'),
     BU, "Moon and Mars: ", I('COLONY_MANUFACTORY', 'Colony Manufactory'), ", ", I('COLONY_SOLAR_ARRAY', 'Colony Solar Array'), ", ",
     I('LUNAR_MINE', 'Lunar Mine'), " and ", I('MARTIAN_MINE', 'Martian Mine'), ".",
     BU, "Cislunar space: ", I('SPACE_SOLAR_ARRAY', 'Space Solar Array'), ". Open deep space: ",
     I('SOLAR_CONCENTRATOR', 'Solar Concentrator'), ", later ", I('ARCOLOGY_MOON', 'Arcology Moon'), ".",
     BU, "Mercury: ", I('MERCURY_SOLAR_ARRAY', 'Mercury Solar Array'), ". Gas giants: ", I('JOVIAN_SCOOP', 'Jovian Scoop'),
     ". The Sun itself: ", I('SUN_SCOOP', 'Sun Scoop'), ".",
     NL, "They are built by space workers - the ", U('CONSTRUCTION_SHIP', 'Construction Ship'), ", ",
     U('LUNAR_WORKER', 'Lunar Worker'), " and ", U('MARTIAN_WORKER', 'Martian Worker'), " on the Moon and Mars, the ",
     U('MAGSAIL_WORKER', 'Magsail Worker'), " and the ", U('NANOWORKER', 'Nanoworker'),
     " in open space and on the other bodies - and all of them gain yields with later technologies.",
     P2, B('Heavy-industry chains'), NL,
     "Cislunar space, Mars, Venus, Titan and deep space each have a chain of three buildings worth 100, 200 and 300 percent ", PROD,
     "; the last needs a powered city. On Mars, for example: ", Bd('FB7_MARTIAN_ELECTROWINNING', 'Areian Electrowinning Smelter'), ", ",
     Bd('FB7_MARTIAN_FABRICATION_COMPLEX', 'Martian Fabrication Complex'), ", ",
     Bd('FB7_MARTIAN_CRUSTAL_MEGAWORKS', 'Crustal Extraction Megaworks'), ". Luna relies instead on its ",
     Bd('LUNAR_ROCK_QUARRY', 'Lunar Rock Quarry'), " and ", Bd('LUNAR_CONCRETE_MILL', 'Lunar Concrete Mill'),
     ". Because these are percentages, they reward cities that work many improved production tiles.")

# ------------------------------------------------------------------------------------------------ 06
page('SOL_CISLUNAR_LUNA', 'Sol 06 - Cislunar Space and Luna',
     B('Cislunar space'), NL,
     "The ring of space around Earth is the first place you can settle (",
     T('ADVANCED_ENVIRONMENTAL_SYSTEMS', 'Advanced Environmental Systems'),
     ") and the gateway to everything beyond: ", U('CONSTRUCTION_SHIP', 'Construction Ships'), " and the first ",
     U('ONEILLSETTLER', 'Deep Space Settlers'), " are trained here. Settlers and worker ships trained on Earth fly out by themselves: "
     "they cross the sea and the thin ring of orbit, which stops ordinary units.",
     BU, "Science: ", Bd('CISLUNAR_LABS', 'Cislunar Labs'), ", ", Bd('CISLUNAR_TELESCOPE', 'Cislunar Telescope'), ", ",
     Bd('CISLUNAR_BIG_BANG_OBSERVATORY', 'Cislunar Big Bang Observatory'), " and ",
     Bd('CISLUNAR_PARTICLE_ACCELERATOR', 'Cislunar Particle Accelerator'), " give several thousand ", RES, " between them.",
     BU, "Industry: ", Bd('CISLUNAR_FACTORY', 'Cislunar Factory'), ", ", Bd('CISLUNAR_SOLAR_ARRAY', 'Cislunar Solar Array'),
     " (power, and the array a ", Bd('SWARM_COLLECTOR', 'Swarm Collector Station'), " asks for), then the chain ",
     Bd('FB7_CISLUNAR_MELT_FOUNDRY', 'Containerless Melt Foundry'), ", ", Bd('FB7_CISLUNAR_HULL_YARDS', 'Electron-Beam Hull Yards'), ", ",
     Bd('FB7_CISLUNAR_ALLOY_MEGAWORKS', 'Freefall Alloy Megaworks'), ".",
     BU, "Trade: ", Bd('CISLUNAR_SPACEPORT', 'Cislunar Spaceport'), ", ", Bd('FB4_CISLUNAR_TRAFFIC_AUTHORITY', 'Cislunar Traffic Authority'),
     ", ", Bd('FB4_CISLUNAR_MAGSAIL_TUGS', 'Magsail Tug Flotilla'), ".",
     BU, "Megastructure: ", Bd('CISLUNAR_ONEILL_CYLINDER', "Cislunar O'Neill Cylinder"), ", which also widens the city's workable radius.",
     BU, "Wonders: ", Bd('FB10_SKYHOOK_TERMINUS', 'The Grand Skyhook Terminus'), ", ", Bd('FB10_CLARKE_ORBITAL_RING', 'The Clarke Ring'),
     ", ", Bd('L5_COLONY', 'L5 Colony'), "; National Wonders ", Bd('FB10_HALO_ORBIT_OBSERVATORY', 'The Halo Orbit Observatory'), " and ",
     Bd('FB10_VAN_ALLEN_SANCTUARY', 'The Van Allen Sanctuary'), ".",
     P2, B('Luna'), NL,
     "Settled with ", T('LUNAR_COLONIZATION', 'Lunar Colonization'),
     ". The Lunar Base core supplies Moon Rocks and a scientist slot, but its upkeep is very heavy: count the cost of every lunar city.",
     BU, "Production: ", Bd('LUNAR_ROCK_QUARRY', 'Lunar Rock Quarry'), " and ", Bd('LUNAR_CONCRETE_MILL', 'Lunar Concrete Mill'),
     " are cheap and add 200 and 300 percent ", PROD, ", though they cut military production by as much. Later: ",
     Bd('FB7_LUNAR_CRATER_MEGAFOUNDRY', 'Crater Wall Megafoundry'), " and ", Bd('FB7_LUNAR_CASTING_HALLS', 'Low-Gravity Casting Halls'), ".",
     BU, "Food: ", Bd('LUNAR_HYDROPONICS_FARM', 'Lunar Hydroponics Farm'), ", then ",
     Bd('LUNAR_GREENHOUSE_COMPLEX', 'Lunar Greenhouse Complex'), "; on the tiles, ", I('COLONY_HYDROPONICS', 'Colony Hydroponics'), ".",
     BU, "Wonders: ", Bd('LUNAR_SOLAR_ARRAY', 'Lunar Solar Array'),
     " (the only lunar building that lets a city host a Swarm Collector Station), ", Bd('LUNA_RING', 'Luna Ring'), ", ",
     Bd('TERRAFORMED_LUNA', 'Terraformed Luna'), "; National Wonder ", Bd('FB6_LUNAR_MASS_DRIVER_GRID', 'Lunar Mass Driver Grid'),
     ", worth a trade route in every city.")

# ------------------------------------------------------------------------------------------------ 07
page('SOL_MARS_VENUS', 'Sol 07 - Mars and Venus',
     "Both planets are settled by the ", U('PLANETARYSETTLER', 'Planetary Settler'), " (",
     T('PLANETARY_COLONIZATION', 'Planetary Colonization'), "). Once a colony has a ", Bd('MARTIAN_FACTORY', 'Martian Factory'), " or ",
     Bd('VENUS_CARBONWORKS', 'Venus Carbonworks'), " it can train settlers and workers of its own.",
     P2, B('Mars'), NL,
     "The Martian core starts with a heavy health penalty, so health buildings come first. Cities can be founded on barren, plains, "
     "rocky and permafrost terrain, not on ice, desert or dunes.",
     BU, "Water, soil, food: ", Bd('FB4_CHRYSE_AQUIFER_BORE', 'Chryse Aquifer Bore'), ", ",
     Bd('FB4_MARTIAN_AEROPONIC_TERRACE', 'Martian Aeroponic Terrace'), ", ",
     Bd('FB4_PERCHLORATE_REMEDIATION_WORKS', 'Perchlorate Remediation Works'), ", ",
     Bd('FB4_MARTIAN_MICROBIOME_VATS', 'Martian Soil Microbiome Vats'), "; on the tiles, ", I('MARTIAN_FARM', 'Martian Farm'), ".",
     BU, "City ladder: ", Bd('MARTIAN_CITY', 'Martian City'), ", ", Bd('MARTIAN_METROPOLIS', 'Martian Metropolis'), ", ",
     Bd('MARTIAN_MEGACITY', 'Martian Megacity'), ", ", Bd('MARTIAN_ARCOLOGY', 'Martian Arcology'), " - each adds ", RES, " and ", CULT,
     " and opens the next tier of buildings.",
     BU, "Industry: the smelter, fabrication and megaworks chain described in ", C('INDUSTRY', 'Sol 05'), ".",
     BU, "Wonders: ", Bd('PHOBOS_INDUSTRIAL_COMPLEX', 'Phobos Industrial Complex'), ", ", Bd('RING_OF_MARS', 'Ring of Mars'), ", ",
     Bd('TERRAFORMED_MARS', 'Terraformed Mars'), "; National Wonder ", Bd('FB6_MARTIAN_ECOPOIESIS_BUREAU', 'Martian Ecopoiesis Bureau'),
     ", worth health in every city.",
     P2, B('Venus'), NL,
     "Venusian colonies begin in the clouds; surface cities and factories come later.",
     BU, Bd('VENUS_CARBONWORKS', 'Venus Carbonworks'), " makes Nanotubes - one of the resources a Bishop Ring of the ",
     C('VICTORY', 'victory ladder'), " needs.",
     BU, "Power and industry: ", Bd('VENUS_VERTICAL_WIND_FARM', 'Venus Vertical Wind Farm'), ", ",
     Bd('FB4_SUPERROTATION_WIND_FARM', 'Superrotation Wind Farm'), ", ", Bd('VENUS_FUSION_PLANT', 'Venus Fusion Plant'), "; the chain ",
     Bd('FB7_VENUS_SOLAR_CRACKING', 'Solar-Thermal Cracking Plant'), ", ", Bd('FB7_VENUS_ACID_REACTOR_HALLS', 'Acid-Immune Reactor Halls'),
     ", ", Bd('FB7_VENUS_DEEP_ATMOSPHERE_REFINERY', 'Deep Atmosphere Refinery Complex'), ".",
     BU, "Food and science: ", Bd('VENUS_AGRODOME', 'Venus Agrodome'), ", ", I('VENUS_AERIAL_FARM', 'Venus Aerial Farm'), " tiles, ",
     Bd('VENUS_SURFACE_PROBE', 'Venus Surface Probe'), ".",
     BU, "Wonders: ", Bd('TERRAFORMED_VENUS', 'Terraformed Venus'), ", ", Bd('ARTIFICIAL_VENUS_ROTATION', 'Artificial Venus Rotation'),
     "; National Wonder ", Bd('FB6_VENUSIAN_AEROSTAT_CAPITOL', 'Venusian Aerostat Capitol'), ", worth happiness in every city.")

# ------------------------------------------------------------------------------------------------ 08
page('SOL_BELT_JUPITER', 'Sol 08 - Mercury, the Belt and Jupiter',
     "Everything beyond the cislunar ring except Mars, Venus and Titan is deep space. One settler and one core serve all of it: the ",
     U('ONEILLSETTLER', 'Deep Space Settler'), " and ", Bd('SPACE_COLONY_DEEP_SPACE', 'Space Colony - Deep Space'), " (",
     T('DEEP_SPACE_COLONIES', 'Deep Space Colonies'), ").",
     P2, B('Where to found'), NL,
     "Deep-space buildings come in two kinds. Solar System buildings can be raised by any deep-space city, though many ask for a "
     "particular terrain - Mercury, an asteroid, Jupiter, a moon - on a plot the city owns within its work area. Jovian buildings "
     "can only be raised by a city founded on a body (see ", C('CITIES', 'Sol 03'), "), and most of them ask for a terrain as well.",
     BU, B('Mercury'), ": ", I('MERCURY_SOLAR_ARRAY', 'Mercury Solar Array'), " tiles, ",
     Bd('FB4_MERCURY_PHOTOVOLTAIC_BARRENS', 'Mercurian Photovoltaic Barrens'), ", ", Bd('MERCURY_COLONY', 'Mercury Colony'),
     "; World Wonder ", Bd('MERCURY_ANTIMATTER_FACTORY', 'Mercury Antimatter Factory'), ".",
     BU, B('The Belt'), ": ", Bd('FB4_RUBBLE_PILE_SWARM_MINERS', 'Rubble Pile Swarm Miners'), ", ",
     Bd('ASTEROID_EPITAXY_FACTORY', 'Asteroid Epitaxy Factory'), " and the ", I('PARATERRAFORMED_ASTEROID', 'Paraterraformed Asteroid'),
     " improvement; National Wonder ", Bd('FB6_BELT_LOGISTICS_DIRECTORATE', 'Belt Logistics Directorate'), ".",
     BU, B('Jupiter'), ": ", I('JOVIAN_SCOOP', 'Jovian Scoop'), " and ", I('JOVIAN_FLOATING_CITY', 'Jovian Floating City'),
     " on the planet, ", I('JOVIAN_LUNAR_BASE', 'Jovian Lunar Base'), " on the moons. Jovian buildings: ",
     Bd('FB5_AEROSTAT_ANCHORAGE', 'Aerostat Anchorage'), ", ", Bd('FB5_HELIUM_THREE_SCOOP', 'Helium-3 Scoop Fleet'), ", ",
     Bd('FB5_GREAT_RED_SPOT_OBSERVATORY', 'Great Red Spot Observatory'), ", ", Bd('FB5_IO_SULFUR_WORKS', 'Io Sulfur Works'), ", ",
     Bd('FB5_EUROPA_OCEAN_DRILL', 'Europan Ocean Drill Station'), " and the National Wonder ",
     Bd('FB6_JOVIAN_VOLATILES_CONSORTIUM', 'Jovian Volatiles Consortium'), ". Solar System World Wonders: ",
     Bd('JOVIAN_MAGNETOSPHERE_POWER_PLANT', 'Jovian Magnetosphere Power Plant'), " and ", Bd('JOVIAN_CORE_PROBE', 'Jovian Core Probe'), ".",
     P2, B('Industry'), NL,
     "A deep-space city takes one of two chains, never both: ", Bd('FB7_JOVIAN_HELIUM_SEPARATION', 'Helium-3 Separation Plant'),
     " and its successors if it stands on a body, or ", Bd('FB7_DEEP_FABRICATOR_SWARM', 'Autonomous Fabricator Swarm'),
     " and its successors if it owns open space within its work area.",
     P2, B('Megastructures'), NL,
     "Only deep-space cities can raise the Deep Space O'Neill Cylinder, Bishop Ring and McKendree Cylinder that lead to the ",
     C('VICTORY', 'Dyson Swarm'), ". Plan for at least five such cities.")

# ------------------------------------------------------------------------------------------------ 09
page('SOL_TITAN_OUTER', 'Sol 09 - Titan and the Outer System',
     B('Titan'), NL,
     "Titan is the one outer world with a plot kind and a colony core of its own. A ", U('ONEILLSETTLER', 'Deep Space Settler'),
     " can enter it only after ", T('ABYSS_COLONIZATION', 'Abyss Colonization'), "; the city then receives ",
     Bd('SPACE_COLONY_TITAN_BASE', 'Space Colony - Titan Base'), ", which also powers it.",
     BU, "Buildings: ", Bd('TITAN_BIOFACTORY', 'Titan Biofactory'), ", ", Bd('TITAN_AIRPORT', 'Titan Airport'), " and ",
     Bd('TITAN_ARCOLOGY', 'Titan Arcology'), ", ", Bd('FB5_CRYOGENIC_CHEMISTRY_INSTITUTE', 'Cryogenic Chemistry Institute'), ", ",
     Bd('FB5_TITAN_CRYOVOLCANIC_TAP', 'Cryovolcanic Heat Tap'), "; the chain ",
     Bd('FB7_TITAN_FEEDSTOCK_REFINERY', 'Hydrocarbon Feedstock Refinery'), ", ",
     Bd('FB7_TITAN_POLYMER_COMBINE', 'Programmable Polymer Combine'), ", ", Bd('FB7_TITAN_CARBON_MEGAWORKS', 'Closed-Carbon Megaworks'), ".",
     BU, "Shore: ", Bd('FB5_KRAKEN_MARE_PORT', 'Kraken Mare Port'), " (two trade routes) and, after it, ",
     Bd('FB5_TITAN_SHORELINE_PROMENADE', 'Shoreline Promenade'), " need one of Titan's small methane seas within the city's work area.",
     BU, "Wonders: ", Bd('TERRAFORMED_TITAN', 'Terraformed Titan'), ", ", Bd('COMPUTRONIUM_TITAN', 'Computronium Titan'),
     "; National Wonder ", Bd('FB6_TITAN_CRYOCHEMICAL_CONSERVATORY', 'Titan Cryochemical Conservatory'), ".",
     BU, "Limits: a Titan city is not a Solar System city. It cannot build the megastructure ladder, and it cannot host a ",
     Bd('SWARM_COLLECTOR', 'Swarm Collector Station'), " because no solar array building exists for Titan.",
     P2, B('Saturn'), NL,
     "Saturn is a gas giant like Jupiter: ", I('JOVIAN_SCOOP', 'Jovian Scoops'), " and ",
     I('JOVIAN_FLOATING_CITY', 'Jovian Floating Cities'), " work on it, the Jovian buildings of ", C('BELT_JUPITER', 'Sol 08'),
     " that ask for a gas giant apply, and ", Bd('SATURN_CLOUD_CITY', 'Saturn Cloud City'), " leads to the World Wonder ",
     Bd('TERRAFORMED_SATURN', 'Terraformed Saturn'), ".",
     P2, B('The Kuiper fringe'), NL,
     "Transneptunian space is closed to Deep Space Settlers until ", T('SOLAR_ORDNANCE', 'Solar Ordnance'),
     ". Kuiper belt objects reward the trip: ", Bd('FB5_KUIPER_ICE_TERMINAL', 'Kuiper Ice Terminal'), " and ",
     Bd('KUIPER_BELT_OUTPOST', 'Kuiper Belt Outpost'), " supply Rocket Fuel, and ", Bd('FB5_LONG_BASELINE_ARRAY', 'Long-Baseline Array'),
     " (built on a ", Bd('FB5_SUNWARD_RELAY_MAST', 'Sunward Relay Mast'), ") is a strong research building of the outer dark. A city "
     "there may hold only one of four prizes: the National Wonder ",
     Bd('PLUTO_RESEARCH_BASE', 'Pluto Research Base'), " or the World Wonders ", Bd('ERIS_COLONY', 'Eris Colony'), ", ",
     Bd('HAUMEA_COLONY', 'Haumea Colony'), " and ", Bd('MAKEMAKE_COLONY', 'Makemake Colony'), ".",
     P2, B('Uranus and Neptune'), NL,
     "The two ice giants count as gas giants like Jupiter and Saturn, and have the moons Umbriel and Triton. Their own buildings, "
     "such as ", Bd('URANUS_HELIUM_3_MINE', 'Uranus Helium 3 Mine'), ", ", Bd('NEPTUNE_WIND_TURBINE', 'Neptune Wind Turbine'), " and ",
     Bd('TRITON_COLONY', 'Triton Colony'), ", need those terrains within the city's work area.")

# ------------------------------------------------------------------------------------------------ 10
page('SOL_RESEARCH', 'Sol 10 - Research and the Swarm Economy',
     "The last technology, ", T('KARDASHEV_ASCENSION', 'Kardashev Ascension'), ", has a base cost of 6,000,000 ", RES,
     " - more than thirty times the technologies just before it - and it cannot be traded. No Earth-bound economy pays that in "
     "reasonable time. The swarm does.",
     P2, B('Research in space'), NL,
     "Space science buildings give large flat amounts of ", RES,
     ": laboratories, telescopes and probes worth hundreds to more than a thousand each. Unlike food and production, ", RES,
     " from buildings is multiplied by the city's research bonuses, so put the two in the same cities.",
     P2, B('The swarm'),
     BU, Bd('SWARM_COLLECTOR', 'Swarm Collector Station'), " (", T('ASTROENGINEERING', 'Astroengineering'), "): 2,000 ", RES,
     " and power. Needs a solar array building in the city - a Cislunar, Martian or Venus Solar Array, a Venus Orbital Solar Array or "
     "any Deep Space Solar Array.",
     BU, Bd('SWARM_RELAY', 'Swarm Computation Relay'), " (", T('STELLAR_COMPUTING', 'Stellar Computing'), "): 3,000 ", RES,
     " and 50 percent more research in the city. Needs the Collector.",
     BU, Bd('SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere'), ": 25,000 ", RES, ", 1,000 ", GOLD, ", and 100 ", PROD,
     " in every one of your cities.",
     BU, Bd('SOLAR_MATRIOSHKA_BRAIN', 'Solar Matrioshka Brain'), ": 50,000 ", RES, " and a free technology.",
     P2, B('Who can join'), NL,
     "Every cislunar, Martian and Venusian city can host a Collector and a Relay, and so can a deep-space city that owns open space, "
     "a planet or an asteroid within its work area - in practice nearly all of them. On Luna the only qualifying array is the ",
     Bd('LUNAR_SOLAR_ARRAY', 'Lunar Solar Array'), ", a World Wonder, so a single lunar city in the world can. Titan cities cannot.",
     P2, B('Advice'), NL,
     "Raise a Collector and a Relay in every eligible city as soon as the techs arrive. Stack research multipliers in the Dyson "
     "Sphere city - the Relay itself, ", Bd('FB6_EMULATED_FACULTY_HALL', 'Emulated Faculty Hall'), ", ",
     Bd('FB6_ORBITAL_LYCEUM', 'Orbital Lyceum'), ", ", Bd('FB6_HABITAT_QUANTUM_ANNEX', 'Habitat Quantum Annex'),
     " - and add the Matrioshka Brain there if its ", C('VICTORY', 'wonder slots'), " allow. That city must also reach 100 population "
     "and find 160,000 ", PROD, " for the Coordinator, so make it your best.")

# ------------------------------------------------------------------------------------------------ 11
page('SOL_WONDERS_CIVICS', 'Sol 11 - Wonders and Civics of the Stellar Era',
     B('Wonders worth planning for'),
     BU, Bd('FB10_CLARKE_ORBITAL_RING', 'The Clarke Ring'),
     " (cislunar): two trade routes in every city, happiness everywhere and cheaper maintenance across the empire.",
     BU, Bd('FB10_LAGRANGE_CONCORD', 'The Lagrange Concord'),
     " (cislunar or deep space): happiness in every city, lower maintenance and less war weariness.",
     BU, Bd('FB10_INTERPLANETARY_CLEARING_HOUSE', 'The Interplanetary Clearing House'), " and ",
     Bd('FB10_FREE_FALL_OLYMPIAD', 'The Free-Fall Olympiad'),
     " (any off-Earth city): trade routes and maintenance relief; happiness and faster great people.",
     BU, Bd('FB10_KESSLER_RECLAMATION', 'The Kessler Reclamation'), " (cislunar or deep space): health in every city.",
     BU, Bd('JOVIAN_MAGNETOSPHERE_POWER_PLANT', 'Jovian Magnetosphere Power Plant'),
     " (needs a Bishop Ring, and Jupiter within the city's work area): 500 ", PROD, " in one building.",
     BU, Bd('GRAND_UNIFIED_ACCELERATOR', 'Grand Unified Accelerator'), " (needs a McKendree Cylinder): 1,000 ", RES, ".",
     BU, "One National Wonder for each kind of colony, built in a city of that kind: ",
     Bd('FB6_CISLUNAR_SHIPWRIGHT_ASSEMBLY', 'Cislunar Shipwright Assembly'), ", ", Bd('FB6_LUNAR_MASS_DRIVER_GRID', 'Lunar Mass Driver Grid'),
     ", ", Bd('FB6_MARTIAN_ECOPOIESIS_BUREAU', 'Martian Ecopoiesis Bureau'), ", ",
     Bd('FB6_VENUSIAN_AEROSTAT_CAPITOL', 'Venusian Aerostat Capitol'), ", ", Bd('FB6_BELT_LOGISTICS_DIRECTORATE', 'Belt Logistics Directorate'),
     ", ", Bd('FB6_JOVIAN_VOLATILES_CONSORTIUM', 'Jovian Volatiles Consortium'), " and ",
     Bd('FB6_TITAN_CRYOCHEMICAL_CONSERVATORY', 'Titan Cryochemical Conservatory'), ".",
     NL, "World and National Wonders each use one of their city's wonder slots, which grow with its culture level (see ",
     C('VICTORY', 'Sol 02'), ").",
     P2, B('Civics of the Stellar era'), NL,
     "Stellar technologies add late choices to every civic category. The ones that shape a space empire:",
     BU, "Government - ", Cv('GALACTIC_FEDERATION', 'Sol Federation'), " (happiness, trade routes, research and culture) against ",
     Cv('UNIVERSAL_EMPIRE', 'Sol Imperium'), " (production, espionage and low war weariness, at the price of unhappiness).",
     BU, "Economy - ", Cv('AUTARKY', 'Habitat Autarky'), " (cheaper maintenance and health, but no foreign trade) against ",
     Cv('PANDIMENSIONAL', 'Swarm Economics'), " (more trade routes and higher yields).",
     BU, "Workforce - ", Cv('EMULATED_LABOR', 'Emulated Labor'), ": free Android Worker specialists and faster workers.",
     BU, "Agriculture - ", Cv('ECOSYNTHETIC', 'Ecosynthetic Farming'), ": food and health.",
     BU, "Power - ", Cv('ASCENDANCY', 'Ascendancy'), ", unlocked by Kardashev Ascension itself.",
     BU, "Also: ", Cv('CLOSED_LOOP', 'Closed Loop'), " (Garbage), ", Cv('TOTAL_ARCHIVE', 'Total Archive'), " (Education), ",
     Cv('ADAPTED_LINEAGES', 'Adapted Lineages'), " (Society) and ", Cv('AUTONOMOUS_SWARMS', 'Autonomous Swarms'), " (Military).",
     NL, "All of them carry high or extreme upkeep, so compare before you switch.")

# ------------------------------------------------------------------------------------------------ 12
page('SOL_MAP', 'Sol 12 - The Sol Map',
     B('Starting a game'), NL,
     "Choose Single Player, then Custom Game, and pick the Sol script (file C2C_Sol) in the map list. No other map script generates "
     "space. In the victory list keep Dyson Swarm enabled. Switch off Mastery, which overrides every other victory, and Space Race, "
     "which can end the game an era early. Time, if left on, ends the game on a fixed last turn. Scientific cannot be won: "
     "its ", Bd('ASCENSION_GATE', 'Ascension Gate'), " needs buildings that can no longer be built.",
     P2, B('What it generates'), NL,
     "A square map without wrap.",
     BU, "Earth: a round world of fractal continents in the centre, closed by an ocean rim. Every civilization starts here. Climate "
     "and sea level are Earth's alone.",
     BU, "Around Earth: a thin ring of orbit, which stops ordinary units, then cislunar space, with the cratered Moon to the "
     "north-east.",
     BU, "The inner system: the Sun and Mercury to the west, Venus to the south, Mars to the east; near-Earth asteroids just outside "
     "cislunar space; and the asteroid belt at the outer edge, with a few rocks large enough to found a city on.",
     BU, "The outer system, one giant planet in each corner: Jupiter to the north-west with Io, Europa, Ganymede and Callisto; "
     "Saturn to the south-east with its ring, Titan and Enceladus; Uranus to the south-west with its ring and Umbriel; Neptune to "
     "the north-east with Triton. Beyond them lie Kuiper belt objects, sednoids and the Oort cloud.",
     P2, B('Options'), NL,
     "One custom option, 'Earth size (space gets the rest)': Standard Earth, Large Earth or Small Earth. A Standard Earth has about "
     "0.6 of the plots of an ordinary map of the same size, and space comes on top: a Standard Sol map has about 2.5 times an "
     "ordinary one's plots.",
     P2, B('Good to know'),
     BU, "Every world is on every map, in the same place. What varies is Earth itself, the terrain pattern of the Moon, Venus and "
     "Mars, the scatter of asteroids, craters, sednoids and Kuiper belt objects, and the resources.",
     BU, "The space features that buildings and improvements need - asteroids, craters, planetary rings, small moons, sednoids, the "
     "Oort cloud - are all placed.")

# ================================================================================================ hints
HINTS = [
    "Every space city automatically receives a free Space Colony building for its body; that colony core is the city's main source of food.",
    "Space terrain yields no food and no production: a space city lives on its buildings and on improved tiles.",
    "Almost every space building costs dozens of times the normal price to hurry with gold - up to a hundred times - so space cities have to build with production.",
    "The Dyson Swarm Coordinator can only be built when the Dyson Swarm victory is enabled, and it does not end the game if the Mastery victory is enabled too.",
    "The Dyson Swarm Coordinator must be built in the city that holds the Solar Dyson Sphere, and that city needs a population of at least 100.",
    "The Dyson Swarm Coordinator also needs a Solar Matrioshka Brain and five Deep Space McKendree Cylinders in your empire, which means at least five developed deep-space cities.",
    "Cities on Jupiter, Saturn and their moons (except Titan) are Jovian and Solar System cities at once, so they can also build deep-space buildings.",
    "The megastructure ladder starts on Earth: a Deep Space O'Neill Cylinder needs the effect of the Cislunar Economy national wonder.",
    "More than four fifths of a colony core's food arrives with five Stellar-era technologies, from Colony Arcology to Kardashev Ascension.",
    "Kardashev Ascension, the last technology, costs more than thirty times as much research as the technologies before it and cannot be traded.",
    "A Swarm Collector Station needs a solar array building in its city, such as a Cislunar Solar Array or a Deep Space Solar Array.",
    "A Swarm Computation Relay needs a Swarm Collector Station in its city and raises that city's research by 50 percent.",
    "The Solar Dyson Sphere adds 100 production to every one of your cities, on Earth and in space.",
    "The Solar Matrioshka Brain grants a free technology, and only the owner of the Solar Dyson Sphere can build it.",
    "Titan cities cannot host a Swarm Collector Station: no solar array building exists for Titan.",
    "Space settlers and worker ships fly out from Earth by themselves: they can cross the sea and the ring of orbit, which is impassable to ordinary units.",
    "Cislunar Settlers are trained in an Earth city with a Space Station or in a cislunar city with a Cislunar Factory.",
    "A Deep Space Settler needs a Cislunar Spaceport or a Deep Space Docking Bay in the city that trains it.",
    "A Deep Space Settler cannot enter Titan before Abyss Colonization, or transneptunian space before Solar Ordnance.",
    "Percentage bonuses to food and production multiply only what a city gets from worked tiles and trade routes; flat yields from buildings are added on top.",
    "Cislunar space, Mars, Venus, Titan and deep space each have a three-step heavy-industry chain worth 100, 200 and 300 percent production; the third step needs a powered city.",
    "A deep-space city can follow the Helium-3 Separation Plant chain or the Autonomous Fabricator Swarm chain, but never both.",
    "The Lunar Base colony core carries far heavier gold upkeep than any other core; count the cost before founding many lunar cities.",
    "A Sun Scoop can only be built on the Sun itself; Magsail Workers and Nanoworkers can do it once you know Star Lifting.",
    "A city can hold only as many World Wonders as its culture level allows, so keep a slot free for the Dyson Swarm Coordinator in the city that holds the Solar Dyson Sphere.",
    "Venus Carbonworks makes Nanotubes, one of the resources a Deep Space Bishop Ring requires.",
    "The Clarke Ring, a cislunar World Wonder, adds two trade routes in every city and lowers maintenance across your empire.",
    "The Space Race victory can still be won an era before the Dyson Swarm, so switch it off at setup if you want to play for the swarm.",
    "On the Sol map every civilization starts on Earth, and the giant planets sit in the four corners: Jupiter north-west, Saturn south-east, Uranus south-west and Neptune north-east.",
    "Each citizen of a big city eats more than each citizen of a small one: twice the population needs between three and four times the food.",
]


# ================================================================================================ writers
def check_ascii(s, what):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as e:
        raise SystemExit('non-ASCII in %s: %r' % (what, s[max(0, e.start - 20):e.start + 20]))
    for bad in ('%', '<', '>', '&'):
        if bad in s:
            raise SystemExit('forbidden character %r in %s' % (bad, what))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    assert len(PAGES) == 12, len(PAGES)
    assert len(HINTS) == 30, len(HINTS)
    # ---- concept infos
    o = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch PD: player guide to the Solar System endgame (Civilopedia, Concepts, C2C Concepts tab) -->',
         '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<NewConceptInfos>']
    for name, title, body in PAGES:
        o += ['\t\t<NewConceptInfo>',
              '\t\t\t<Type>CONCEPT_HZ_%s</Type>' % name,
              '\t\t\t<Description>TXT_KEY_CONCEPT_HZ_%s</Description>' % name,
              '\t\t\t<Civilopedia>TXT_KEY_CONCEPT_HZ_%s_PEDIA</Civilopedia>' % name,
              '\t\t</NewConceptInfo>']
    o += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PD_CIV4NewConceptInfos.xml'), '\n'.join(o))
    # ---- hints
    o = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch PD: loading-screen hints about the Solar System endgame -->',
         '<Civ4Hints xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
         '\t<HintInfos>']
    for i in range(len(HINTS)):
        o += ['\t\t<HintInfo>', '\t\t\t<Description>TXT_KEY_HZ_HINT_%d</Description>' % (i + 1), '\t\t</HintInfo>']
    o += ['\t</HintInfos>', '</Civ4Hints>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PD_CIV4Hints.xml'), '\n'.join(o))
    # ---- text
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def entry(tag, eng):
        check_ascii(eng, tag)
        return ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    for name, title, body in PAGES:
        o += entry('TXT_KEY_CONCEPT_HZ_%s' % name, title)
        o += entry('TXT_KEY_CONCEPT_HZ_%s_PEDIA' % name, body)
    for i, h in enumerate(HINTS):
        o += entry('TXT_KEY_HZ_HINT_%d' % (i + 1), h)
    o += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PD_CIV4GameText.xml'), '\n'.join(o))
    # ---- word counts
    for name, title, body in PAGES:
        words = len(re.sub(r'\[[^\]]*\]', ' ', body).split())
        print('%-22s %-48s %4d words %5d chars' % (name, title, words, len(body)))
    print('hints: %d, chars min/max %d/%d' % (len(HINTS), min(map(len, HINTS)), max(map(len, HINTS))))


if __name__ == '__main__':
    main()
