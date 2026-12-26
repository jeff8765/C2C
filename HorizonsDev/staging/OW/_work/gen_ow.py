# -*- coding: utf-8 -*-
# Generator for Horizons batch OW (round 3 "Orbitals": World and National Wonders of orbital cities).
# One data table -> building XML, game text XML, art request TSV.  Edit here, then: python gen_ow.py
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
BOTH = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
EARTH = ['MAPCATEGORY_EARTH']

HULLS = ['BUILDING_HZ_BERNAL_SPHERE', 'BUILDING_HZ_STANFORD_TORUS', 'BUILDING_HZ_CYLINDER_ARCHIPELAGO',
         'BUILDING_HZ_HABITAT_CONSTELLATION', 'BUILDING_HZ_HABITAT_BELT', 'BUILDING_HZ_SUNWARD_HABITAT_SHELL']
# Only the three seed ships: OU's Emigrant Liner and Exodus Fleet are Earth-only (Commercial Spaceport / Space
# Station), and UnitProductionModifiers is city-local, so they could never benefit in an orbital city.
OU_UNITS = ['UNIT_HZ_HABITAT_SEEDSHIP', 'UNIT_HZ_COLONY_ARK', 'UNIT_HZ_SWARM_SEEDER']

# Each entry: key (Type without BUILDING_), cls WW/NW, name, cats, tech, cost, advisor, sound, flavors,
# then effect keys. Yields are (food, production, commerce); commerces (gold, research, culture, espionage).
B = [
    dict(key='HZ_NOORDUNGS_WHEEL', cls='WW', name="Noordung's Wheel", cats=CIS, tech='TECH_MESH_NETWORKS', cost=27255,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY', flav=[('FLAVOR_SCIENCE', 10)],
         incity=['BUILDING_CISLUNAR_MICROSATELLITE_CONSTELLATION'],
         ints=[('iLineOfSight', 2)],
         commerce=(0, 0, 30, 0), cpp=(0, 100, 0, 0)),
    dict(key='HZ_ORBITAL_HERITAGE_TRUST', cls='NW', name='Orbital Heritage Trust', cats=CIS, tech='TECH_LUNAR_TOURISM',
         cost=20255, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM', flav=[('FLAVOR_CULTURE', 10)],
         amount=[('BUILDING_SKYLAB', 1), ('BUILDING_MIR', 1)],
         commerce=(20, 0, 30, 0), gbec=[('BUILDING_SPACE_COLONY_CISLUNAR', (0, 0, 15, 0))],
         props=[('PROPERTY_TOURISM', 20)]),
    dict(key='HZ_KALPANA_ONE', cls='WW', name='Kalpana One', cats=CIS, tech='TECH_AUTOMATED_URBANIZATION', cost=27755,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL', flav=[('FLAVOR_GROWTH', 10)],
         prereqpop=20, ints=[('iHealth', 2), ('iHealthPercentPerPopulation', 15)],
         commerce=(0, 0, 30, 0), props=[('PROPERTY_DISEASE', -15)]),
    dict(key='HZ_TSIOLKOVSKYS_GREENHOUSE', cls='WW', name="Tsiolkovsky's Greenhouse", cats=BOTH,
         tech='TECH_VERTICAL_FARMING', cost=28255, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_GREENHOUSE',
         flav=[('FLAVOR_GROWTH', 10)], prereqpop=15, ints=[('iGlobalHealth', 1)],
         commerce=(0, 0, 20, 0), ypp=(500, 0, 0)),
    dict(key='HZ_ISLAND_ONE', cls='WW', name='Island One', cats=CIS, tech='TECH_SUPERSTRONG_ALLOYS', cost=28755,
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_GOLD', 10), ('FLAVOR_GROWTH', 5)],
         incity=['BUILDING_HZ_BERNAL_SPHERE'], ints=[('iHappiness', 3)],
         commerce=(40, 0, 20, 0), gbec=[('BUILDING_HZ_BERNAL_SPHERE', (3, 0, 2, 0))]),
    dict(key='HZ_ALDRIN_CYCLERS', cls='WW', name='The Aldrin Cyclers', cats=BOTH, tech='TECH_PLANETARY_ECONOMICS',
         cost=29255, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR', flav=[('FLAVOR_GOLD', 10)],
         incity=['BUILDING_HZ_RING_BAZAAR'],
         ints=[('iTradeRoutes', 2), ('iGlobalTradeRoutes', 1), ('iTradeRouteModifier', 25)],
         commerce=(40, 0, 20, 0)),
    dict(key='HZ_HABITAT_REGISTRY', cls='NW', name='Habitat Registry', cats=BOTH, tech='TECH_BINARY_LEGISLATION',
         cost=21755, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE', flav=[('FLAVOR_GOLD', 10)],
         amount=[('BUILDING_SPACE_COLONY_CISLUNAR', 4)], noscale=True,
         commerce=(20, 0, 15, 0),
         gbec=[('BUILDING_SPACE_COLONY_CISLUNAR', (8, 6, 0, 0)), ('BUILDING_SPACE_COLONY_DEEP_SPACE', (8, 6, 0, 0))]),
    dict(key='HZ_ORBITAL_MIGRATION_AUTHORITY', cls='NW', name='Orbital Migration Authority', cats=BOTH,
         tech='TECH_PLANETARY_TRADE', cost=21755, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AIRPORT',
         flav=[('FLAVOR_GROWTH', 10)], prereqpop=30,
         ints=[('iPopulationgrowthratepercentage', -20), ('iGlobalPopulationChange', 1)],
         commerce=(20, 0, 15, 0), unitprod=[(u, 50) for u in OU_UNITS]),
    dict(key='HZ_HULL_STANDARDS_BUREAU', cls='NW', name='Hull Standards Bureau', cats=BOTH,
         tech='TECH_MEGASTRUCTURE_ENGINEERING', cost=22255, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 10)], incity=['BUILDING_HZ_ZERO_G_ASSEMBLY_HALLS'],
         yields=(0, 30, 0), commerce=(0, 0, 15, 0),
         specs=[('SPECIALIST_ENGINEER', 2)], gbpm=[(h, 25) for h in HULLS]),
    dict(key='HZ_CORIOLIS_CLINIC', cls='NW', name='The Coriolis Clinic', cats=BOTH, tech='TECH_SPECULATIVE_PHYSIOLOGY',
         cost=22755, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL', flav=[('FLAVOR_GROWTH', 10)],
         prereqpop=40, ints=[('iHealth', 3), ('iGlobalHealth', 2)], commerce=(0, 20, 15, 0),
         specs=[('SPECIALIST_DOCTOR', 3)], props=[('PROPERTY_DISEASE', -25)]),
    dict(key='HZ_GREAT_LIGHTSAIL_REGATTA', cls='WW', name='The Great Lightsail Regatta', cats=BOTH,
         tech='TECH_PHOTONIC_SATELLITES', cost=31755, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COLOSSEUM',
         flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_GROWTH', 4)], incity=['BUILDING_HZ_SUNWARD_PROMENADE'],
         ints=[('iGlobalHappiness', 2), ('iHappinessPercentPerPopulation', 10)],
         commerce=(0, 0, 60, 0), props=[('PROPERTY_TOURISM', 20)]),
    dict(key='HZ_DROPLET_CURTAIN', cls='WW', name='The Droplet Curtain', cats=BOTH, tech='TECH_THERMAL_NEGATION',
         cost=32255, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_PRODUCTION', 10)],
         incity=['BUILDING_HZ_RADIATOR_VANE_ARRAY'], prereqpop=60,
         commerce=(0, 0, 20, 0), ypp=(0, 100, 0)),
    dict(key='HZ_BUBBLEWORLD', cls='WW', name='Bubbleworld', cats=DEEP, tech='TECH_ASTEROID_EXTRACTION', cost=32755,
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_PRODUCTION', 10)],
         incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'], feature=['FEATURE_ASTEROIDS'],
         ints=[('iHappiness', 2)], yields=(0, 60, 0), commerce=(0, 0, 30, 0),
         specs=[('SPECIALIST_ENGINEER', 2)], gp=('UNIT_GREAT_ENGINEER', 3)),
    dict(key='HZ_CERES_MEGASATELLITE', cls='WW', name='Ceres Megasatellite', cats=DEEP, tech='TECH_COLONY_ARCOLOGY',
         cost=34255, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 8)],
         incity=['BUILDING_SPACE_COLONY_DEEP_SPACE', 'BUILDING_HZ_HABITAT_CONSTELLATION'],
         terrain=['TERRAIN_ASTEROID_SURFACE'], yields=(40, 0, 0), commerce=(0, 0, 30, 0),
         gbec=[('BUILDING_HZ_HABITAT_CONSTELLATION', (5, 5, 0, 0))]),
    dict(key='HZ_MONUMENT_TO_THE_FIRST_BILLION', cls='WW', name='Monument to the First Billion', cats=BOTH,
         tech='TECH_COLONY_GOVERNANCE', cost=35255, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM',
         flav=[('FLAVOR_CULTURE', 10)], prereqpop=150, ints=[('iGlobalHappiness', 1)],
         cpp=(0, 0, 150, 0), props=[('PROPERTY_TOURISM', 15)]),
    dict(key='HZ_SUNLIGHT_COMMONS', cls='WW', name='The Sunlight Commons', cats=BOTH, tech='TECH_COSMIC_PERSPECTIVE',
         cost=35755, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_GROWTH', 10)],
         incity=['BUILDING_HZ_HABITAT_LEAGUE_CHAMBER'],
         ints=[('iHealth', 3), ('iGlobalHappiness', 2), ('iGlobalHealth', 2)],
         yields=(50, 0, 0), commerce=(0, 0, 40, 0)),
    dict(key='HZ_BERNAL_ACADEMY', cls='NW', name='The Bernal Academy', cats=BOTH, tech='TECH_DATA_ARCHIVAL', cost=25255,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', flav=[('FLAVOR_SCIENCE', 10)],
         incity=['BUILDING_HZ_FREEFALL_INSTITUTES'], commerce=(0, 40, 20, 0),
         specs=[('SPECIALIST_SCIENTIST', 2)], gbec=[('BUILDING_HZ_FREEFALL_INSTITUTES', (0, 4, 0, 0))],
         props=[('PROPERTY_EDUCATION', 20)]),
    dict(key='HZ_DYSON_TREE_GROVE', cls='WW', name='The Dyson Tree Grove', cats=DEEP, tech='TECH_ADAPTIVE_RADIATION',
         cost=36755, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_ARBORETUM', flav=[('FLAVOR_GROWTH', 10)],
         incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         terrain=['TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT'],
         ints=[('iGlobalHealth', 2), ('iHealthPercentPerPopulation', 10)], commerce=(0, 0, 40, 0),
         ypp=(250, 0, 0), props=[('PROPERTY_AIR_POLLUTION', -20)]),
    dict(key='HZ_TOPOPOLIS', cls='WW', name='The Topopolis', cats=DEEP, tech='TECH_ORBITAL_ENGINEERING', cost=60255,
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_GOLD', 8)],
         incity=['BUILDING_SPACE_COLONY_DEEP_SPACE', 'BUILDING_HZ_HABITAT_BELT'],
         terrain=['TERRAIN_INNER_SOLAR_SYSTEM'], prereqpop=250, ints=[('iGlobalHappiness', 2)],
         yields=(4000, 0, 0), ypp=(0, 150, 250)),
    dict(key='HZ_SPACE_STUDIES_INSTITUTE', cls='NW', name='Space Studies Institute', cats=EARTH,
         tech='TECH_LUNAR_BASES', cost=5010, hurry=100, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_SCIENCE', 10)], prereqpop=12, commerce=(0, 15, 5, 0),
         specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
         gbpm=[('BUILDING_HZ_SLAG_SHIELD_SHELL', 25), ('BUILDING_HZ_BERNAL_SPHERE', 25)],
         props=[('PROPERTY_EDUCATION', 5)]),
]

# ------------------------------------------------------------------ text
T = {}
T['HZ_NOORDUNGS_WHEEL'] = (
    "In 1929 Herman Potocnik, a Slovene engineer and former officer of the Austro-Hungarian army, published in Berlin, "
    "under the pen name Hermann Noordung, The Problem of Space Travel: The Rocket Motor. Its best-known pages describe "
    "the first space station worked out by an engineer rather than a novelist: a wheel-shaped living module, the "
    "Wohnrad, turning slowly so that its crew would feel weight, linked by cables to a separate observatory and to a "
    "power station that gathered sunlight with a mirror. Noordung placed the station in geostationary orbit, hanging "
    "over one point of the Equator, as a post for watching the Earth, for science and for communication. He died of "
    "pneumonia the same year, aged 36. His wheel shaped the station designs of Wernher von Braun and many others, and "
    "NASA published an English translation of the book in 1995.",
    "Turns the population of a near-Earth habitat into research: every citizen adds to the city's science, and the "
    "station widens its view. Build it early in a growing cislunar city.")
T['HZ_ORBITAL_HERITAGE_TRUST'] = (
    "Neither of the great early stations survives in orbit. Skylab, launched in 1973 and crewed three times, fell back "
    "over Western Australia in 1979; Mir, assembled module by module from 1986 and home to visitors from many nations, "
    "was steered into the Pacific Ocean in 2001. The Orbital Heritage Trust keeps what is left: recovered fragments, "
    "the backup hardware preserved in museums, logbooks, voice recordings and film, and full-size replicas built to "
    "the original drawings and hung inside a cislunar habitat, where visitors float through the cramped modules the "
    "first long-stay crews called home. Its archive is the first thing every newly founded habitat asks to copy.",
    "Needs both Skylab and Mir in your empire. Every cislunar colony you own gains culture, and the host city draws "
    "tourists.")
T['HZ_KALPANA_ONE'] = (
    "Kalpana One is a space settlement design that Al Globus and colleagues presented in 2007: a short, wide cylinder "
    "for about 3,000 residents, spun on its axis to give Earth-normal gravity on its inner surface and shaped so that "
    "the spin stays stable on its own - a long, thin cylinder left to itself would slowly start to tumble. Later "
    "work by Globus and others argued that settlements like it could "
    "orbit low over the Equator, under the shelter of Earth's magnetic field, needing far less heavy radiation "
    "shielding and only a short trip from home. The design is named for Kalpana Chawla, the Indian-born NASA "
    "astronaut who died in the Columbia accident in 2003.",
    "A healthy home for a crowd: the city gains health in proportion to its population. The city must have at least "
    "20 citizens to build it; take it in a cislunar city that is about to outgrow its health.")
T['HZ_TSIOLKOVSKYS_GREENHOUSE'] = (
    "Konstantin Tsiolkovsky, the nearly deaf schoolteacher of Kaluga who published the rocket equation in 1903, was "
    "also the first to think seriously about how people could live in space for good. In his novel Beyond the Planet "
    "Earth, begun in 1896 and published in full in 1920, and in essays of the same years, he described greenhouses "
    "circling the Earth: long transparent chambers, turned slowly for weight, where plants in full sunlight would grow "
    "food, take up the carbon dioxide people breathe out and give back oxygen. Closed loops of plants, people and "
    "waste, he argued, could keep a colony alive with almost nothing brought up from the ground. Plant-based life "
    "support has been studied ever since, from the sealed BIOS-3 experiments in Krasnoyarsk to the plant chambers "
    "of today's space stations.",
    "A food wonder for orbital megacities: every citizen adds food, which raises the size the city can reach. The city must have at "
    "least 15 citizens to build it; choose one where food, not happiness or health, holds it back.")
T['HZ_ISLAND_ONE'] = (
    "Island One was the first settlement in the plan that the Princeton physicist Gerard K. O'Neill set out in the "
    "1970s: in Physics Today in 1974, in the NASA summer studies of 1975 and 1976 and in his book The High Frontier "
    "(1976). It is a Bernal sphere, a hollow ball about half a kilometre across, turning about twice a minute to give "
    "Earth gravity at its equator, for some ten thousand people. It was to stand at the L5 point of the Earth-Moon "
    "system, built almost entirely from lunar soil thrown off the Moon by an electromagnetic mass driver and "
    "protected by a thick shell of lunar slag. Its people would earn their living building solar power satellites "
    "to sell energy to Earth.",
    "The model every later sphere copies: each Bernal Sphere hull you own earns gold and culture. Build it in the "
    "first cislunar city that raises a Bernal Sphere.")
T['HZ_ALDRIN_CYCLERS'] = (
    "In 1985 Buzz Aldrin, the Apollo 11 astronaut whose doctoral thesis had been on orbital rendezvous, proposed a "
    "way to travel between Earth and Mars without throwing away a ship each time. A large station would be placed "
    "on an orbit around the Sun that swings past Earth, out to Mars and back again on a schedule that repeats with "
    "every Earth-Mars synodic period, so that it never needs to brake or refuel. Passengers would ride small taxis "
    "up to meet it, live in comfort aboard for the months of the crossing, and leave by taxi at the far end; a "
    "second cycler would carry the traffic home. Later studies at Purdue University and elsewhere refined the "
    "orbits, and the stations are now known as Aldrin cyclers.",
    "Trade and travel between worlds: extra trade routes here and in every city, and richer routes from this city "
    "(an orbital city trades only with cities joined to it by trajectory routes). Best in a busy market habitat.")
T['HZ_HABITAT_REGISTRY'] = (
    "A planet has borders; a habitat has an orbit, a hull number and a population that changes every time a ferry "
    "docks. The Habitat Registry is the census office of the free-flying cities. It records every hull, its orbit, "
    "its owners and its people, issues the papers that let a citizen move from one habitat to another, and publishes "
    "each year the figures from which taxes, seats in assemblies and traffic slots are counted. Its archive is "
    "written into many habitats at once, so that no single accident can erase it, and its yearly count is the "
    "first number every orbital government quotes.",
    "Pays for itself in a large orbital empire: every cislunar and deep-space colony you own earns gold and research. "
    "Needs four cislunar colonies before it can be built.")
T['HZ_ORBITAL_MIGRATION_AUTHORITY'] = (
    "Moving a billion people off a planet is a logistics problem before it is anything else. The Orbital Migration "
    "Authority plans it. It matches families on Earth with habitats that have room for them, books their passage "
    "years ahead, launches the seed ships that start new habitats for them, runs the quarantine and training halls "
    "where emigrants learn to walk, sleep and cook in spin gravity, and pays the habitats that take them in. Its reception concourse, where new arrivals "
    "first look up and see the far side of their city hanging overhead, is the place where most orbital citizens "
    "begin their new lives.",
    "Speeds growth: one extra citizen in every city at once, faster growth here, and this city builds Habitat "
    "Seedships, Colony Arks and Swarm Seeders faster. The city must have at least 30 citizens to build it.")
T['HZ_HULL_STANDARDS_BUREAU'] = (
    "The first habitats were built by hand, each to its own drawings. The Hull Standards Bureau ended that. It fixes "
    "the sizes of hull plates, frame rings, spin bearings, airlocks and docking collars, tests every new alloy and "
    "seal before it may be used, and certifies the yards that make them. A section made in one yard now fits a hull "
    "built by another, so a city can grow by ordering parts instead of designing them. Its test range, where sample "
    "hull sections are spun and pressurised until they fail, is where every new habitat design has to prove itself "
    "before anyone is allowed to live in it.",
    "Makes every hull of the habitat chain faster to build in all your cities. Build it in an industrial habitat "
    "with Zero-G Assembly Halls before a wave of hull upgrades.")
T['HZ_CORIOLIS_CLINIC'] = (
    "Children born in a spinning habitat grow up with Coriolis forces that bend a thrown ball sideways and turn a "
    "quick movement of the head into vertigo, with weight that falls away toward the hub, and with a mix of "
    "radiation and low-gravity hours no Earth physician has studied. The Coriolis Clinic is the hospital and "
    "research centre for them. It builds on experiments begun in the 1960s, when Ashton Graybiel's team at "
    "Pensacola let volunteers live for days in a slowly rotating room to learn how people adapt. Its wards treat "
    "the spin-born of every habitat, and its findings set the spin rates new hulls are built for.",
    "Medicine for the spin-born: better health in all your cities, doctor slots and less disease here. The city "
    "must have at least 40 citizens to build it.")
T['HZ_GREAT_LIGHTSAIL_REGATTA'] = (
    "A solar sail needs no fuel: sunlight pressing on a huge, thin mirror gives a push that is tiny but never stops. "
    "Japan's IKAROS proved the idea on its way to Venus in 2010, and the Planetary Society's LightSail 2 raised its "
    "own orbit with sunlight in 2019. The Regatta imagines what the orbital peoples might make of sails once they "
    "are cheap: a race around the inner Solar System, run every few years, in which crews angle their sails to "
    "spiral sunward, swing past Venus and climb back to a finish line among the home habitats. Each race lasts "
    "months, and the city that stages it fills its promenades with festivals, wagers and the long wait for the "
    "sails to come home.",
    "A festival city: happiness grows with its population, and every city is a little happier. Build it in a large "
    "habitat with a Sunward Promenade.")
T['HZ_DROPLET_CURTAIN'] = (
    "Every machine in space ends by turning its power into heat, and in a vacuum the only way to get rid of heat is "
    "to radiate it away. Radiator panels are heavy, so in the 1980s American engineers studied the liquid droplet "
    "radiator: a stream of hot oil or molten metal sprayed across open space as a sheet of fine droplets, which cool "
    "by glowing and are caught by a collector and pumped back. The Droplet Curtain is that idea at the scale of a "
    "city: kilometres of dull red droplets streaming from the habitat's hub to a catcher ring, carrying away the "
    "waste heat of its foundries and workshops so that every worker can run more machines.",
    "Heat, not power, limits industry in space: with this curtain every citizen adds production. Build it in an "
    "industrial habitat with a Radiator Vane Array; the city must have at least 60 citizens to build it.")
T['HZ_BUBBLEWORLD'] = (
    "In the early 1960s Dandridge M. Cole, an aerospace engineer at General Electric and one of the first writers to "
    "treat the asteroids as places to live, described how to make a habitat from a single asteroid. A hole is drilled "
    "into a nickel-iron asteroid and filled with water; giant mirrors then focus sunlight on the slowly turning body "
    "until the metal melts. As the water flashes to steam it blows the molten iron out like a glassblower's bubble, "
    "leaving a hollow shell that is spun for gravity, filled with air and lit through windows and mirrors. Cole set "
    "out the idea with Donald W. Cox in Islands in Space (1964). He died in 1965, before the age of spaceflight he "
    "predicted had properly begun.",
    "A deep-space foundry: a large production bonus, engineer slots and great engineers. Needs an asteroid field "
    "within the city's reach.")
T['HZ_CERES_MEGASATELLITE'] = (
    "In 2021 Pekka Janhunen of the Finnish Meteorological Institute proposed settling the dwarf planet Ceres not on "
    "its surface, where gravity is only about three hundredths of Earth's, but above it. His megasatellite is a flat "
    "disc of thousands of rotating cylindrical habitats, each spun for full Earth gravity and held in a common frame "
    "in orbit around Ceres. Material would be lifted from Ceres by a space elevator, and Ceres has what the Moon "
    "lacks: plenty of water and nitrogen, the stuff of air and soil. Because new cylinders can be added to the disc "
    "one at a time, Janhunen described the settlement as growable, a world that is never finished.",
    "Rewards a swarm of linked habitats: each Habitat Constellation you own earns gold and research, and the host "
    "city gains food. Needs a deep-space city with an asteroid's surface within its reach and a Habitat Constellation.")
T['HZ_MONUMENT_TO_THE_FIRST_BILLION'] = (
    "No one will know the exact day, but one year the demographers will agree that it has happened: the billionth "
    "human being born away from the Earth. The Monument marks that moment. It hangs in free fall along the axis of a "
    "great habitat, a slowly turning ring of a billion names, each etched no larger than a grain of sand on panels "
    "of foamed glass, so that a visitor drifting along it sees only a shimmer until the light catches the name of "
    "someone they know. Every habitat sends the children born in that year to find their own names.",
    "Celebrates the crowd: a great city gains culture for every citizen, and all your cities are happier. The city "
    "must have at least 150 citizens to build it.")
T['HZ_SUNLIGHT_COMMONS'] = (
    "In space, daylight is made, not given. Every habitat steers sunlight through mirrors and louvres to make its "
    "own day and night, and once habitats fly in their thousands, one habitat's mirror is another's shadow. The "
    "Sunlight Commons is the agreement, and the machine, that settles it: a lattice of steerable mirrors between the "
    "habitats of the swarm, run by a league office that shares out light the way old river towns shared out water, "
    "so that every city receives a fair dawn, noon and dusk. Its great mirror hall, where the light of the whole "
    "swarm is balanced, is open to every visitor.",
    "Shares light across the swarm: every city gains happiness and health, and the host city gains food. Build it "
    "in a habitat with a Habitat League Chamber.")
T['HZ_BERNAL_ACADEMY'] = (
    "In 1929 the young physicist J. D. Bernal imagined, in The World, the Flesh and the Devil, a hollow globe in "
    "space, miles across, where tens of thousands of people would live; the Bernal sphere still carries his name. "
    "The Bernal Academy, named in his honour, is the university of the swarm. It has no single campus but a "
    "curriculum taught in every free-fall institute of the empire, professors who lecture to a hundred habitats at "
    "once, and one central hall where examinations are sat in zero gravity. Its graduates design the habitats their "
    "children will live in.",
    "Education across the swarm: every Freefall Institutes district you own gains research, and this city gains "
    "scientists and education.")
T['HZ_DYSON_TREE_GROVE'] = (
    "The physicist Freeman Dyson liked to ask what life could do once it left the Earth. In his Bernal Lecture of "
    "1972 and again in his book Imagined Worlds (1997) he suggested that trees could be engineered to grow on "
    "comets. Rooted in the ice, they would draw water, carbon and nitrogen from the comet itself, and in the weak "
    "gravity they could grow far larger than any tree on Earth, with an airtight living canopy that holds an "
    "atmosphere around their trunks for people and animals. The Grove imagines the first forest of them in the "
    "outer Solar System, a green island in the dark far beyond Neptune.",
    "Living air for the outer dark: the trees feed this city and keep it healthy in proportion to its population, "
    "and all your cities gain health. Needs a city in trans-Neptunian space or near a Kuiper belt object.")
T['HZ_TOPOPOLIS'] = (
    "The American futurist Patrick Gunkel gave the name topopolis to a habitat that is nothing but a tube: a "
    "rotating cylinder perhaps a few kilometres wide, made so long that it closes into a loop around its star, or "
    "winds around it many times like a coil of rope. Spinning on its own long axis gives gravity along its whole "
    "inner surface, sunlight enters through windows along its length, and the living area is limited only by the "
    "material that can be found to build it. Writers have called it cosmic spaghetti. A topopolis around the Sun "
    "would be a single city with one street that runs all the way around the inner Solar System.",
    "The final orbital megacity: a vast harvest raises the city's ceiling, and every citizen adds production and "
    "even more commerce. Needs a Habitat Belt "
    "and the inner Solar System within reach, and the city must have at least 250 citizens to build it.")
T['HZ_SPACE_STUDIES_INSTITUTE'] = (
    "Gerard K. O'Neill founded the Space Studies Institute in Princeton, New Jersey, in 1977, as a private, "
    "non-profit body to pay for the research his studies of space settlement said was needed and no government "
    "was funding. Its money, raised largely from members, went to three things: mass drivers, the electromagnetic "
    "catapults that could throw lunar soil into space, of which O'Neill, Henry Kolm and their students built "
    "working models; ways to turn lunar and asteroid material into metal, glass and oxygen; and the design of "
    "habitats and of solar power satellites built from that material. Its Princeton conferences on space "
    "manufacturing brought engineers together for decades. O'Neill died in 1992; the institute carried on his work.",
    "The Earth-side root of the orbital age: research and scientist slots here, and Slag Shield Shells and Bernal "
    "Spheres are built faster in all your habitats. The city must have at least 12 citizens to build it.")

# ------------------------------------------------------------------ art requests: (icon subject, splash subject, notes)
A = {}
A['HZ_NOORDUNGS_WHEEL'] = (
    "A single white spoked wheel station seen three-quarters on, its rim a fat tube with small square windows, a short "
    "axle hub in the middle; beside it a small cylinder (observatory) joined by two thin cables; Earth's blue curve "
    "fills the lower edge.",
    "A 1920s engineering-drawing style space station in geostationary orbit: a large white wheel (thick hollow rim, "
    "six spokes, central hub) turning slowly; to its right a small cylindrical observatory and a power module with a "
    "big round concave mirror catching the Sun, all three tied together by thin cables and hoses. The whole Earth "
    "below-left as a blue disc with white cloud swirls, black sky, hard sunlight from the right.",
    "Palette white, pale grey, ochre mirror glint, Earth blue; slightly retro, clean shapes, no text.")
A['HZ_ORBITAL_HERITAGE_TRUST'] = (
    "A gold-coloured cylinder (Skylab) with one wing-like solar panel and a white cross-shaped cluster of modules "
    "(Mir) side by side inside a large dark glass display dome, lit by a warm spotlight.",
    "Inside a huge transparent museum hall in a cislunar habitat: two full-size replica space stations float side by "
    "side - on the left Skylab, a long gold-and-white cylinder with a windmill-shaped solar array and one long wing; "
    "on the right Mir, a cluster of white cylindrical modules joined at a ball-shaped node with dark blue solar "
    "panels. Small floating visitors in coloured jumpsuits drift among them; through the far window, the Moon.",
    "Museum lighting, warm gold highlights against dark blue; reverent, quiet mood.")
A['HZ_KALPANA_ONE'] = (
    "A short, wide silver drum (wider than it is long) seen at an angle, a ring of windows around its rim, sitting "
    "just above the curved horizon of a cloud-covered Earth.",
    "A compact rotating space settlement in low orbit just above the Equator: a short fat cylinder, wider than long, "
    "brushed silver with a band of long windows around its curved side and flat end caps with docking ports at the "
    "centres; slight motion-blur streaks show it spinning. Below, very close, the blue-white limb of the Earth with "
    "an equatorial ocean and clouds; thin atmosphere glow along the horizon; Sun behind the viewer.",
    "Silver, white and ocean blue; feeling of a near, homely orbit.")
A['HZ_TSIOLKOVSKYS_GREENHOUSE'] = (
    "A long transparent tube full of bright green plants, slightly bent, with a small conical mirror at one end "
    "throwing a beam of sunlight along it; black background.",
    "Konstantin Tsiolkovsky's orbital greenhouse as an engineer would build it: a long transparent glass-and-frame "
    "cylinder, slowly turning, packed with rows of green crops and small fruit trees growing inward from the walls; "
    "a large flat mirror angled beside it reflects a broad beam of sunlight down its length. In the distance two "
    "more greenhouses like it; below, the Earth as a blue crescent; the Sun a white disc at upper left.",
    "Strong greens against black space, yellow sunlight; hopeful, early-20th-century visionary feel.")
A['HZ_ISLAND_ONE'] = (
    "A white sphere with a broad equatorial band of windows, two thin ring-shaped radiator fins and a flat mirror "
    "beside it, the grey Moon small in the corner.",
    "Gerard O'Neill's Island One at the L5 point: a large white sphere about half a kilometre across with a wide "
    "glazed band around its equator (sunlit interior visible as green terraces), small cylindrical docking hubs at "
    "both poles, and ring-shaped agricultural modules stacked like coins beside it. A long straight mass-driver "
    "track on the grey Moon in the background flings tiny packets of soil toward it; Earth a small blue disc far "
    "away. Hard sunlight from the left.",
    "1970s NASA concept-art feel: whites, soft greens, lunar grey.")
A['HZ_ALDRIN_CYCLERS'] = (
    "A chunky white station with a spinning ring on a thin oval orbit line that loops between a small blue dot "
    "(Earth) and a small red dot (Mars).",
    "A large cycler station - a central cylinder with a rotating habitat ring and long solar wings - coasting on a "
    "huge elliptical orbit drawn as a faint golden line that sweeps past Earth (blue disc, left) and Mars (red disc, "
    "right). A small taxi craft with a bright engine flame approaches to dock. Black sky, the Sun a bright point "
    "beyond the frame casting light from the top.",
    "Clear diagram-like composition; blue, red, gold; sense of a timetable in the sky.")
A['HZ_HABITAT_REGISTRY'] = (
    "A rotating ring of small hexagonal tiles, each a tiny habitat icon, around a central glowing data sphere.",
    "The registry hall inside a cylinder habitat: a tall circular chamber whose curved walls are covered floor to "
    "ceiling in thousands of small glowing tiles, each tile showing a little silhouette of a different habitat "
    "(spheres, cylinders, rings). In the middle floats a large translucent globe of light, with clerks in grey "
    "uniforms drifting around it on tethers. Cool blue and white light.",
    "Blues and whites, orderly grid; bureaucratic but grand.")
A['HZ_ORBITAL_MIGRATION_AUTHORITY'] = (
    "A large arched doorway full of tiny people silhouettes walking toward a starry opening, the blue Earth behind "
    "them.",
    "A huge reception concourse at the hub of a habitat: a wide curved hall with a glass floor; crowds of new "
    "arrivals with luggage stream in from a docking tunnel on the left and look up in wonder - overhead the far "
    "side of the cylinder city hangs upside down, green parks and white buildings. Through a round window behind "
    "them, the Earth they left, blue and white.",
    "Warm interior light against cool space; hopeful mood; many small figures, bold shapes.")
A['HZ_HULL_STANDARDS_BUREAU'] = (
    "A curved steel hull plate with a large stamped circular seal shape on it, a calliper and a bolt beside it.",
    "A vast test range in free fall: a row of identical curved hull sections and frame rings, stencilled with "
    "colour-coded bands, floats in a long open truss gantry; one section in the centre is being spun up between "
    "two huge clamps, bright sparks and a cloud of frost where it is failing. Engineers in orange suits watch from "
    "a control pod; Earth a small blue crescent behind.",
    "Industrial greys and steel blue with safety orange; precise, engineered.")
A['HZ_CORIOLIS_CLINIC'] = (
    "A white circular ward with a red-and-white medical cross on the floor, the curved floor rising up at both "
    "sides to show it is part of a turning ring.",
    "A bright hospital ward inside the rim of a rotating habitat: the floor curves visibly upward at both ends; "
    "children play with a ball whose path bends in a curve (show the curved trail as a dotted line); doctors in "
    "white watch at screens; a large window in the floor shows stars streaming past as the ring turns.",
    "White, pale teal and soft red; gentle, caring mood.")
A['HZ_GREAT_LIGHTSAIL_REGATTA'] = (
    "Three huge square sails of silvery foil, tiny dots of craft at their centres, racing diagonally across black "
    "space toward a bright yellow Sun.",
    "A solar-sail race: half a dozen enormous square and diamond-shaped sails of gleaming silver foil, each with a "
    "small craft at its centre and coloured team stripes along the edges, sweep in a loose line toward the Sun "
    "(a blazing white-yellow disc at upper right); Venus a small pale disc in their path. In the foreground the "
    "edge of a habitat promenade with cheering spectators and banners.",
    "Silver and gold glints on black, bright team colours; festive and fast.")
A['HZ_DROPLET_CURTAIN'] = (
    "A vertical sheet of glowing orange-red dots falling from a dark ring at the top into a curved catcher at the "
    "bottom.",
    "A great liquid droplet radiator: from a dark spray bar on the hub of a cylinder habitat, a wide flat sheet of "
    "millions of tiny glowing droplets streams kilometres across black space, bright orange near the spray bar and "
    "fading to dull red and then dark as it cools, into a curved collector ring. The habitat's industrial "
    "end cap with lit foundry windows on the left; stars faint behind.",
    "Black, deep red and orange glow; the curtain should read as one bold luminous band.")
A['HZ_BUBBLEWORLD'] = (
    "A glowing orange molten metal bubble swelling out of a dark asteroid, a huge round mirror focusing a beam on "
    "it.",
    "Making a bubbleworld: a lumpy dark nickel-iron asteroid half melted, its glowing orange metal ballooning out "
    "into a smooth, shiny, elongated bubble as steam bursts from it; three giant concave mirrors around it focus "
    "white beams of sunlight onto the body. In the background, a finished bubbleworld: a smooth metallic "
    "ellipsoid with a band of windows, spinning. Other asteroids scattered in the dark.",
    "Molten orange and metallic grey on black; drama of the forge.")
A['HZ_CERES_MEGASATELLITE'] = (
    "A flat disc made of many small parallel cylinders packed side by side, a dark grey dwarf planet below it with "
    "a thin elevator line rising to the disc.",
    "Pekka Janhunen's Ceres megasatellite: a vast thin disc made of hundreds of identical silver cylinders lying "
    "side by side in a lattice frame, seen from above at an angle, orbiting high over Ceres - a dark grey cratered "
    "globe with a few bright white salt spots. A thin straight space-elevator cable rises from Ceres to the disc. "
    "The Sun small and distant at upper left.",
    "Muted greys and silver with tiny bright highlights; scale should feel enormous.")
A['HZ_MONUMENT_TO_THE_FIRST_BILLION'] = (
    "A slowly turning ring made of shimmering glass panels covered in tiny dots of light, a single figure floating "
    "at its centre.",
    "Inside the axis of a huge cylinder habitat: a monumental ring of foamed-glass panels hangs in free fall, "
    "covered in a fine shimmer of microscopic names that glint like frost where the light hits them. Families "
    "and children float along it, one child pointing at a highlighted spot. Far below and around, the green "
    "curved landscape of the cylinder city wraps up and over.",
    "Pearl white, soft gold and green; solemn and joyful.")
A['HZ_SUNLIGHT_COMMONS'] = (
    "A hexagonal lattice of small square mirrors, each throwing a thin beam of sunlight to a different tiny habitat.",
    "A lattice of thousands of steerable flat mirrors spread like a honeycomb between many habitats of the swarm "
    "(cylinders, spheres, rings); each mirror sends a narrow golden beam to its own habitat, the beams forming a "
    "fan of light. In the centre a domed hall of glass, glowing. The Sun a brilliant disc at the top edge.",
    "Gold beams on deep blue-black; geometric, radiant.")
A['HZ_BERNAL_ACADEMY'] = (
    "An open book whose pages curve into the shape of a hollow sphere, a small star of light at its centre.",
    "A great spherical examination hall in zero gravity: students in simple robes float at desks fixed in rings "
    "around the inside of a glass sphere, all facing a lecturer at the centre; through the glass, other habitats "
    "of the swarm hang in space, each with a small bright window showing other students listening in.",
    "Warm ivory and wood tones inside, dark blue space outside; scholarly calm.")
A['HZ_DYSON_TREE_GROVE'] = (
    "A tall green tree with a huge spreading crown growing from a small dirty-white comet, its canopy closed into a "
    "bubble.",
    "Freeman Dyson's comet trees far beyond Neptune: a dark, icy comet nucleus with several giant trees rooted in it, "
    "their trunks rising hundreds of metres and their dense leafy canopies joining into a translucent green dome "
    "that holds air; warm light from small windows among the branches. Around it, black space and a few other "
    "comets with smaller trees; the Sun only a bright star.",
    "Deep greens and icy blue-white on black; quiet, lonely, alive.")
A['HZ_TOPOPOLIS'] = (
    "A thin glowing tube curving in a great circle around a bright yellow Sun.",
    "A topopolis around the Sun: a single narrow habitat tube, ribbed and studded with lights, curving away into a "
    "vast ring that circles the Sun (a brilliant white-yellow disc in the centre); in the foreground a close-up "
    "section of the tube shows long window strips and greenery inside; the ring dwindles to a thread on the far "
    "side of the Sun. Mercury a tiny dark dot.",
    "Black, gold and white; immense scale, strong curve.")
A['HZ_SPACE_STUDIES_INSTITUTE'] = (
    "A straight metal track with a row of ring-shaped coils and a small bucket flying off its end.",
    "A 1970s university laboratory in Princeton: a long workbench with a working mass-driver model - a straight "
    "track of copper coil rings with a small bucket being fired along it in a blur; students in 1970s clothes "
    "watching; on the wall a large painted poster of a space colony sphere and a chalkboard with diagrams. Warm "
    "afternoon light through tall windows.",
    "Brown, copper, chalk white, faded poster colours; earnest, homemade science.")


# ------------------------------------------------------------------ writers
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def building_xml(b):
    t = 'BUILDING_' + b['key']
    ww = b['cls'] == 'WW'
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    L.append(tagline(3, 'iMaxGlobalInstances' if ww else 'iMaxPlayerInstances', 1))
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'PrereqTech', b['tech'])]
    if not ww:
        L.append(tagline(3, 'bNeverCapture', 1))
    L.append(tagline(3, 'iCost', b['cost']))
    if ww:
        cm = (3, 0, 1, 2)
    else:
        cm = (1, 0, 0, 1)
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), cm):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', b.get('hurry', 10000)))
    if ww:
        L.append(tagline(3, 'iConquestProb', 100))
    L.append('\t\t\t<MapCategoryTypes>')
    for c in b['cats']:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('feature'):
        L.append('\t\t\t<PrereqOrFeature>')
        for fe in b['feature']:
            L += ['\t\t\t\t<PrereqFeature>', tagline(5, 'FeatureType', fe), tagline(5, 'bPrereqFeature', 1),
                  '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        for x in b['incity']:
            L.append(tagline(4, 'BuildingType', x))
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('noscale'):
        L.append(tagline(3, 'bForceNoPrereqScaling', 1))
    if b.get('amount'):
        L.append('\t\t\t<PrereqAmountBuildings>')
        for x, n in b['amount']:
            L += ['\t\t\t\t<PrereqBuilding>', tagline(5, 'BuildingType', x), tagline(5, 'iNumBuildingNeeded', n),
                  '\t\t\t\t</PrereqBuilding>']
        L.append('\t\t\t</PrereqAmountBuildings>')
    if b.get('prereqpop'):
        # one-time gate (CvCity::canConstruct): "more than N-1" = N and up; never iPrereqPopulation (continuous)
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['prereqpop'] - 1),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iAsset', 20 if ww else 10))
    L.append(tagline(3, 'fVisibilityPriority', 1))

    def vec(tag, child, vals):
        out = ['\t\t\t<%s>' % tag]
        for v in vals:
            out.append(tagline(4, child, v))
        out.append('\t\t\t</%s>' % tag)
        return out
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('ypp'):
        L += vec('YieldPerPopChanges', 'iYield', b['ypp'])
    if b.get('cpp'):
        L += vec('CommercePerPopChanges', 'iCommerce', b['cpp'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('lsyc'):
        L.append('\t\t\t<LocalSpecialistYieldChanges>')
        for s, ys in b['lsyc']:
            L += ['\t\t\t\t<LocalSpecialistYieldChange>', tagline(5, 'SpecialistType', s), '\t\t\t\t\t<YieldChanges>']
            for y in ys:
                L.append(tagline(6, 'iYield', y))
            L += ['\t\t\t\t\t</YieldChanges>', '\t\t\t\t</LocalSpecialistYieldChange>']
        L.append('\t\t\t</LocalSpecialistYieldChanges>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            for c in cs:
                L.append(tagline(6, 'iCommerce', c))
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    if b.get('gbpm'):
        L.append('\t\t\t<GlobalBuildingProductionModifiers>')
        for x, n in b['gbpm']:
            L += ['\t\t\t\t<BuildingProductionModifier>', tagline(5, 'BuildingType', x),
                  tagline(5, 'iProductionModifier', n), '\t\t\t\t</BuildingProductionModifier>']
        L.append('\t\t\t</GlobalBuildingProductionModifiers>')
    if b.get('unitprod'):
        L.append('\t\t\t<UnitProductionModifiers>')
        for u, n in b['unitprod']:
            L += ['\t\t\t\t<UnitProductionModifier>', tagline(5, 'UnitType', u), tagline(5, 'iProductionModifier', n),
                  '\t\t\t\t</UnitProductionModifier>']
        L.append('\t\t\t</UnitProductionModifiers>')
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def esc(s):
    return s.replace('&', 'and')


def main():
    for b in B:
        assert b['key'] in T and b['key'] in A, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            assert all(ord(ch) < 128 for ch in s), (b['key'], s)
            assert '%' not in s and '<' not in s and '>' not in s and '&' not in s, (b['key'], s)
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch OW (round 3 "Orbitals"): 13 World Wonders and 7 National Wonders of orbital cities -->',
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(OUT, 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_OW_CIV4BuildingInfos.xml'), 'w', newline='\n').write('\n'.join(bx))

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    p = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons')
    if not os.path.isdir(p):
        os.makedirs(p)
    open(os.path.join(p, 'Horizons_OW_CIV4GameText.xml'), 'w', newline='\n').write('\n'.join(tx))

    rows = []
    for b in B:
        i = b['key'].lower()
        icon, splash, notes = A[b['key']]
        kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
        rows.append('\t'.join((i, 'icon', b['name'], icon, notes + ' 64x64 button: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash, notes + ' 720x480 %s splash; no text.' % kind)))
    open(os.path.join(OUT, 'art_requests_OW.tsv'), 'w', newline='\n').write(
        'id\tkind\ttitle\tsubject\tnotes\n' + '\n'.join(rows) + '\n')

    # report
    nww = sum(1 for b in B if b['cls'] == 'WW')
    print('buildings %d (WW %d, NW %d)' % (len(B), nww, len(B) - nww))
    for b in B:
        w = len(T[b['key']][0].split())
        print('%-36s %s %-32s pedia %3d words  strat %2d words' % (b['key'], b['cls'], b['tech'], w, len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
