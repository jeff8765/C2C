# -*- coding: utf-8 -*-
"""One-off: revision 2 of the page / hint texts in pd_build.py (exact-match replacements; aborts if any anchor is missing)."""
import io, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, '..', 'pd_build.py')
s = io.open(PATH, encoding='utf-8').read()
n = [0]


def rep(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit('anchor found %d times:\n%s' % (s.count(old), old[:200]))
    s = s.replace(old, new)
    n[0] += 1


def block(marker_from, marker_to, new):
    """replace everything from the line starting marker_from up to (not including) the line starting marker_to"""
    global s
    a = s.index(marker_from)
    b = s.index(marker_to, a)
    s = s[:a] + new + s[b:]
    n[0] += 1


# ---------------------------------------------------------------- 01
rep('''     "In this version of Caveman2Cosmos the game ends inside the Solar System. Faster-than-light travel, other stars and alien "
     "civilizations are not part of the endgame: the technology tree stops in the Stellar era, and its last technology opens the ",
     C('VICTORY', 'Dyson Swarm victory'), ".",
''', '''     "In this version of Caveman2Cosmos the technology tree ends inside the Solar System: it stops in the Stellar era, and its last "
     "technology opens the ", C('VICTORY', 'Dyson Swarm victory'), ".",
''')
rep('''     ". Getting there takes colonies on several worlds, a ladder of megastructures and an enormous amount of research.",
''', '''     ". Getting there takes colonies on several worlds, a ladder of megastructures and an enormous amount of research. The older "
     "victories are still in the game - the Space Race can be won a whole era earlier - so decide at setup which ones you allow.",
''')

# ---------------------------------------------------------------- 02
block("page('SOL_VICTORY',", "# ------------------------------------------------------------------------------------------------ 03", '''page('SOL_VICTORY', 'Sol 02 - The Dyson Swarm Victory',
     "Completing the ", Bd('DYSON_SWARM_COORDINATOR', 'Dyson Swarm Coordinator'),
     " wins the game, if the game was set up for it. The Dyson Swarm victory must be enabled, or the Coordinator cannot be built at "
     "all. Mastery must be off, because it overrides every other victory. And the Space Race victory, which is still in the game and "
     "can be won an era earlier, is best switched off.",
     P2, B('The megastructure ladder'),
     BU, Bd('CISLUNAR_ECONOMY', 'Cislunar Economy'),
     " - a National Wonder built on Earth. It needs several cislunar and lunar colonies and a list of Earth and lunar buildings, so "
     "read its entry early. It gives all your cities the effect that every O'Neill Cylinder requires.",
     BU, Bd('DEEP_SPACE_ONEILL_CYLINDER', "Deep Space O'Neill Cylinder"), " (", T('ORBITAL_MEGASTRUCTURES', 'Orbital Megastructures'), "), ",
     Bd('DEEP_SPACE_BISHOP_RING', 'Deep Space Bishop Ring'), " (", T('COLONY_ARCOLOGY', 'Colony Arcology'), ") and ",
     Bd('DEEP_SPACE_MCKENDREE_CYLINDER', 'Deep Space McKendree Cylinder'), " (", T('PLANET_ENGINEERING', 'Planet Engineering'),
     ") - built in deep-space cities. Each needs the one before it in the same city, plus manufactured resources from other "
     "deep-space buildings.",
     BU, Bd('SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere'), " (", T('ASTROENGINEERING', 'Astroengineering'),
     ") - World Wonder. Needs a Bishop Ring in its city and three McKendree Cylinders in your empire.",
     BU, Bd('SOLAR_MATRIOSHKA_BRAIN', 'Solar Matrioshka Brain'), " (", T('STELLAR_COMPUTING', 'Stellar Computing'),
     ") - World Wonder. Needs a McKendree Cylinder in its city, and only the owner of the Dyson Sphere can build it.",
     P2, B('The Coordinator'),
     BU, "Technology: ", T('KARDASHEV_ASCENSION', 'Kardashev Ascension'), ".",
     BU, "City: the one that holds the Solar Dyson Sphere, with a population of at least 100.",
     BU, "Empire: the Solar Matrioshka Brain and five McKendree Cylinders, whatever the size of the map. A city holds one cylinder, "
     "so that means five developed deep-space cities.",
     BU, "Base cost 160,000 ", PROD, " before speed and difficulty modifiers. Gold cannot realistically rush it.",
     P2, B('Wonder slots'), NL,
     "The Sphere, the Brain and the Coordinator are all World Wonders, and a city can hold only as many World Wonders as its culture "
     "level allows: one at first, two from Fledgling, four at Refined (unless the game option Disable - Wonder Limits is on). The "
     "Sphere city must keep a slot free for the Coordinator.",
     P2, "The Sphere and the Brain are unique in the world. Whoever holds the Sphere city holds the only road to this victory - and "
     "that city can be conquered.")

''')

# ---------------------------------------------------------------- 03
rep('''     NL, "The first four found their city with a special action button, 'Build a city on this plot', which appears on a valid plot.",
''', '''     NL, "The Cislunar, Lunar, Planetary and Deep Space Settlers found their city with a special mission button, Land, which appears "
     "on a valid plot; the Martian and Venus Settlers use the ordinary command.",
''')
rep('''     "Every space city automatically receives the free Space Colony building of its body: ",
''', '''     "Every space city automatically receives the free Space Colony building of its body, provided you know the technology that "
     "opens it: ",
''')
rep('''     "). Many other space buildings require the core. Cores also carry gold upkeep - the Lunar Base far more than the others - and "
     "the Martian core starts with a heavy health penalty, so a young colony is a burden before it is an asset.")
''', '''     "). Many other space buildings require the core. Most cores carry gold upkeep - the Lunar Base far more than the others - and "
     "the Martian core starts with a heavy health penalty, so a young colony is a burden before it is an asset.")
''')
rep('''     "Space terrain yields no food and no production. A space city lives on its buildings and on the improvements that space workers "
     "build around it. Its building list is different too: almost every Earth building may exist only on Earth plots, and each kind of "
     "space plot - Cislunar, Lunar, Martian, Venusian, Jovian, Titanic and Solar System - has a list of its own. Mercury, asteroids, "
     "Jupiter, Saturn, their moons other than Titan, and Kuiper belt objects are Jovian and Solar System plots at once, so a city "
     "founded on one of them builds from both lists. A city in open space is a Solar System city only.",
''', '''     "Space terrain yields no food and no production. A space city lives on its buildings and on the improvements that space workers "
     "build around it. Its building list is different too: almost every Earth building may exist only on Earth plots, and each kind of "
     "space plot - Cislunar, Lunar, Martian, Venusian, Jovian, Titanic and Solar System - has a list of its own. Mercury, asteroids, "
     "the giant planets, their moons other than Titan, and Kuiper belt objects are Jovian and Solar System plots at once, so a city "
     "founded on one builds from both lists. A city in open space is a Solar System city only.",
''')

# ---------------------------------------------------------------- 04
rep('''     BU, "Transhuman - between 2,200 and 2,800 from four or five techs, among them ",''',
    '''     BU, "Transhuman - roughly 2,200 to 2,800 from four or five techs, among them ",''')
rep('''     "Citizens do not eat a fixed amount: every additional citizen raises what each one consumes. Twice the population needs nearly "
     "four times the food.",
''', '''     "Citizens do not eat a fixed amount: every additional citizen raises what each one consumes. Twice the population needs "
     "between three and four times the food.",
''')

# ---------------------------------------------------------------- 05
rep('''     "Almost every space building, and every space settler, carries a hurry price fifty to a hundred times the normal one. In "
     "practice gold cannot rush them: a colony develops at the speed of its own ", PROD, ".",
''', '''     "Almost every space building, and every space settler, carries a hurry price dozens of times the normal one - up to a hundred "
     "times. In practice gold cannot rush them: a colony develops at the speed of its own ", PROD, ".",
''')

# ---------------------------------------------------------------- 07
rep('''     BU, Bd('VENUS_CARBONWORKS', 'Venus Carbonworks'), " supplies Nanotubes - one of the resources a Bishop Ring of the ",''',
    '''     BU, Bd('VENUS_CARBONWORKS', 'Venus Carbonworks'), " makes Nanotubes - one of the resources a Bishop Ring of the ",''')

# ---------------------------------------------------------------- 08
block("page('SOL_BELT_JUPITER',", "# ------------------------------------------------------------------------------------------------ 09", '''page('SOL_BELT_JUPITER', 'Sol 08 - Mercury, the Belt and Jupiter',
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

''')

# ---------------------------------------------------------------- 09
rep('''     Bd('KUIPER_BELT_OUTPOST', 'Kuiper Belt Outpost'), " supply Rocket Fuel, and ", Bd('FB5_LONG_BASELINE_ARRAY', 'Long-Baseline Array'),
     " is a strong research building. A city there may hold only one of four prizes: the National Wonder ",
''', '''     Bd('KUIPER_BELT_OUTPOST', 'Kuiper Belt Outpost'), " supply Rocket Fuel, and ", Bd('FB5_LONG_BASELINE_ARRAY', 'Long-Baseline Array'),
     " (built on a ", Bd('FB5_SUNWARD_RELAY_MAST', 'Sunward Relay Mast'), ") is a strong research building of the outer dark. A city "
     "there may hold only one of four prizes: the National Wonder ",
''')
rep('''     P2, "Buildings also exist for Uranus, Neptune and their moons. They need those terrains inside the city's borders, so they "
     "matter only on maps that contain them.")
''', '''     P2, B('Uranus and Neptune'), NL,
     "The two ice giants count as gas giants like Jupiter and Saturn, and have the moons Umbriel and Triton. Their own buildings, "
     "such as ", Bd('URANUS_HELIUM_3_MINE', 'Uranus Helium 3 Mine'), ", ", Bd('NEPTUNE_WIND_TURBINE', 'Neptune Wind Turbine'), " and ",
     Bd('TRITON_COLONY', 'Triton Colony'), ", need those terrains within the city's work area.")
''')

# ---------------------------------------------------------------- 10
rep('''     "Every cislunar, Martian, Venusian and deep-space city can host a Collector and a Relay. On Luna the only qualifying array is the ",
''', '''     "Every cislunar, Martian and Venusian city can host a Collector and a Relay, and so can a deep-space city that owns open space, "
     "a planet or an asteroid within its work area - in practice nearly all of them. On Luna the only qualifying array is the ",
''')
rep('''     "Raise a Collector and a Relay in every eligible city as soon as the techs arrive. Build the Matrioshka Brain in the Dyson "
     "Sphere city and stack research multipliers there: the Relay itself, ", Bd('FB6_EMULATED_FACULTY_HALL', 'Emulated Faculty Hall'),
     ", ", Bd('FB6_ORBITAL_LYCEUM', 'Orbital Lyceum'), " and ", Bd('FB6_HABITAT_QUANTUM_ANNEX', 'Habitat Quantum Annex'),
     ". That city must also reach 100 population and find 160,000 ", PROD, " for the Coordinator, so make it your best.")
''', '''     "Raise a Collector and a Relay in every eligible city as soon as the techs arrive. Stack research multipliers in the Dyson "
     "Sphere city - the Relay itself, ", Bd('FB6_EMULATED_FACULTY_HALL', 'Emulated Faculty Hall'), ", ",
     Bd('FB6_ORBITAL_LYCEUM', 'Orbital Lyceum'), ", ", Bd('FB6_HABITAT_QUANTUM_ANNEX', 'Habitat Quantum Annex'),
     " - and add the Matrioshka Brain there if its ", C('VICTORY', 'wonder slots'), " allow. That city must also reach 100 population "
     "and find 160,000 ", PROD, " for the Coordinator, so make it your best.")
''')

# ---------------------------------------------------------------- 11
rep('''     " (needs a Bishop Ring and Jupiter inside the city's borders): 500 ", PROD, " in one building.",
''', '''     " (needs a Bishop Ring, and Jupiter within the city's work area): 500 ", PROD, " in one building.",
''')
rep('''     P2, B('Civics of the Stellar era'), NL,
''', '''     NL, "World and National Wonders each use one of their city's wonder slots, which grow with its culture level (see ",
     C('VICTORY', 'Sol 02'), ").",
     P2, B('Civics of the Stellar era'), NL,
''')

# ---------------------------------------------------------------- 12
block("page('SOL_MAP',", "# ================================================================================================ hints", '''page('SOL_MAP', 'Sol 12 - The Sol Map',
     B('Starting a game'), NL,
     "Choose Single Player, then Custom Game, and pick the Sol script (file C2C_Sol) in the map list. It is an advanced script, so it "
     "is not offered under Play Now. In the victory list keep Dyson Swarm enabled; switch off Mastery, which overrides every other "
     "victory, and Space Race, which can end the game an era early. The other map scripts generate Earth only, and without space "
     "terrain the space units and buildings have nowhere to go.",
     P2, B('What it generates'), NL,
     "A square map that does not wrap, always laid out the same way.",
     BU, "Earth: a round world of fractal continents in the centre, closed by an ocean rim. Every civilization starts here. Rivers, "
     "lakes, climate and sea level are Earth's alone.",
     BU, "Around Earth: a thin ring of orbit, then cislunar space, with the cratered Moon to the north-east.",
     BU, "The inner system: the Sun and Mercury to the west, Venus to the south, Mars to the east. Near-Earth asteroids drift just "
     "outside cislunar space, and the asteroid belt closes the inner system; a few of its rocks are large enough to found a city on.",
     BU, "The outer system, one giant planet in each corner: Jupiter to the north-west with Io, Europa, Ganymede and Callisto; "
     "Saturn to the south-east with its ring, Titan and Enceladus; Uranus to the south-west with its ring and Umbriel; Neptune to "
     "the north-east with Triton. Beyond them lie Kuiper belt objects, sednoids and the Oort cloud.",
     P2, B('Options'), NL,
     "One custom option, 'Earth size (space gets the rest)': Standard Earth, Large Earth or Small Earth. With Standard Earth the "
     "planet is about as big as on an ordinary map of the same world size; space comes on top.",
     P2, B('Good to know'),
     BU, "Every body is always there. The dice decide Earth's continents, the terrain mix of the Moon, Venus and Mars, and where "
     "the asteroids, craters and Kuiper belt objects fall - not where the worlds are.",
     BU, "The space features that some buildings and improvements need - asteroids, craters, planetary rings, small moons, sednoids, "
     "the Oort cloud - are all placed.",
     BU, "Space plots are worthless until improved. What matters is which bodies lie within a city's work area (see ",
     C('BELT_JUPITER', 'Sol 08'), ").")

''')

# ---------------------------------------------------------------- hints
rep('''    "Almost every space building costs fifty to a hundred times the normal price to hurry with gold, so space cities have to build with production.",
''', '''    "Almost every space building costs dozens of times the normal price to hurry with gold - up to a hundred times - so space cities have to build with production.",
''')
rep('''    "The Dyson Swarm Coordinator also needs a Solar Matrioshka Brain and five Deep Space McKendree Cylinders in your empire - more cylinders on maps larger than Standard.",
''', '''    "The Dyson Swarm Coordinator also needs a Solar Matrioshka Brain and five Deep Space McKendree Cylinders in your empire, which means at least five developed deep-space cities.",
''')
rep('''    "Colony Hydroponics on the Moon and Mars gains food at a dozen technologies, from Augmented Consumables to Kardashev Ascension.",
''', '''    "A city can hold only as many World Wonders as its culture level allows, so keep a slot free for the Dyson Swarm Coordinator in the city that holds the Solar Dyson Sphere.",
''')
rep('''    "Venus Carbonworks supplies Nanotubes, one of the resources a Deep Space Bishop Ring requires.",
''', '''    "Venus Carbonworks makes Nanotubes, one of the resources a Deep Space Bishop Ring requires.",
''')
rep('''    "The Free-Fall Olympiad and The Interplanetary Clearing House can be built in any city off Earth.",
''', '''    "The Space Race victory can still be won an era before the Dyson Swarm, so switch it off at setup if you want to play for the swarm.",
''')
rep('''    "On the Sol map every civilization starts on Earth; Jupiter lies in the north-west corner of the map and Saturn in the south-east.",
''', '''    "On the Sol map every civilization starts on Earth, and the giant planets sit in the four corners: Jupiter north-west, Saturn south-east, Uranus south-west and Neptune north-east.",
''')
rep('''    "Each citizen of a big city eats more than each citizen of a small one: twice the population needs nearly four times the food.",
''', '''    "Each citizen of a big city eats more than each citizen of a small one: twice the population needs between three and four times the food.",
''')

io.open(PATH, 'w', encoding='utf-8', newline='\n').write(s)
print('replacements applied: %d' % n[0])
