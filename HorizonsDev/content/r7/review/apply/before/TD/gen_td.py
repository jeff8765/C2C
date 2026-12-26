# -*- coding: utf-8 -*-
# Generator for Horizons batch TD (round 7 "Tapestry", thread "the Deep": the far Solar System and the road beyond).
# ONE table (TECHS, BLD, REHOME, GP, HINTS) holds every name, number and text; everything else is written from it.
#   python gen_td.py      -> techs_TD.tsv, Modules\Horizons\Horizons_TD_CIV4BuildingInfos.xml,
#                            XML\GameText\Modules\Horizons\Horizons_TD_CIV4GameText.xml, art_TD.tsv,
#                            rehome_TD.tsv, gp_names_TD.tsv, hints_TD.json
# Costs: the mod's cost table (survey\house_cost_rule.txt) at the technology's cost_col of TECH_PLAN_R7.tsv
# (ordinary x1, National Wonder x2, World Wonder x6); space buildings iHurryCostModifier 10000, Earth 100.
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)

CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
ORB = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
LUNAR = ['MAPCATEGORY_LUNAR']
VENUS = ['MAPCATEGORY_VENUSIAN']
EARTH = ['MAPCATEGORY_EARTH']
# colonies that stand on a world with weather: Mars, Venus, Titan
AIRY = ['MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC']
# the four surface colonies with their own map category
SURFACE = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC']
# every city that stands on a body (JOVIAN = Mercury, asteroids, the giants and their moons, Kuiper objects)
BODIES = SURFACE + ['MAPCATEGORY_JOVIAN']
# cities ON an icy moon (JOVIAN; Titan has its own category) or in open space BESIDE one (a deep-space city on a
# space plot is SOLAR_SYSTEM only); the terrain gate (vicinity) names the moons
ICY = ['MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
# every space city, as the FutureBuildings "Sol-wide" buildings list it
ALLSPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']

# cost table base at the plan's cost_col of each technology of the thread (verify_td.py re-reads both files)
COST_COL = {'TECH_HZ_OCEAN_WORLDS': 111, 'TECH_HZ_CLOSED_ECOSYSTEMS': 117, 'TECH_HZ_BEAMED_PROPULSION': 118,
            'TECH_HZ_SELF_REPLICATING_MACHINES': 121, 'TECH_HZ_LAUNCH_LOOPS': 124, 'TECH_HZ_STATITES': 125,
            'TECH_HZ_PLANETARY_SUNSHADES': 126, 'TECH_HZ_GENERATION_SHIPS': 127,
            'TECH_HZ_GRAVITATIONAL_LENSING': 129}
BASE = {111: 5055, 117: 6405, 118: 6655, 121: 7505, 124: 8405, 125: 8755, 126: 9105, 127: 9455, 129: 10155}
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

WORLDSHIPS = ['UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI', 'UNIT_HZ_WORLDSHIP_BARNARDS_STAR',
              'UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI', 'UNIT_HZ_WORLDSHIP_ROSS_128', 'UNIT_HZ_WORLDSHIP_TAU_CETI',
              'UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR']


def cost(tech, cls):
    return BASE[COST_COL[tech]] * MULT[cls]


# ====================================================================================== technologies
# type, name (plan), advisor, flavors, effect, quote, quote_source, pedia, strategy, icon brief
TECHS = [
    dict(type='TECH_HZ_OCEAN_WORLDS', name='Ocean World Exploration', adv='ADVISOR_SCIENCE',
         flav='FLAVOR_SCIENCE:7;FLAVOR_GROWTH:3', eff='',
         quote='"Subsurface life may be widespread among the planetary bodies of our solar system, since many of them '
               'have equally suitable conditions below, while having totally inhospitable surfaces." - Thomas Gold',
         qsrc='Thomas Gold (1920-2004), "The deep, hot biosphere", Proceedings of the National Academy of Sciences 89 '
              '(13), 6045-6049, 1992: a sentence of the abstract',
         pedia="Several moons of the outer Solar System keep oceans of liquid water under shells of ice. Gerard "
               "Kuiper found water ice on Europa in 1957. In 1971 John Lewis showed that the heat of radioactive decay "
               "could melt the inside of a large icy moon, and in 1979 Stanton Peale and Patrick Cassen pointed to a "
               "stronger source, the tides raised by a giant planet. The Galileo orbiter then found that Europa answers "
               "Jupiter's magnetic field as a shell of salt water would. Its ocean is thought to be about 100 "
               "kilometers deep under 10 to 30 kilometers of ice, and to hold two to three times the water of all the "
               "seas of Earth. In 2005 the Cassini probe saw jets of ice rising from the south pole of Saturn's small "
               "moon Enceladus, fed by an ocean that girdles the whole moon. Titan, Ganymede and Callisto hide oceans "
               "too. To reach them a probe must melt its way down, a method first tried in the Greenland ice in the "
               "1960s. The exploration comes with the Transhuman age and prepares Abyss Colonization.",
         strat="Opens the Cryobot Hangar, a research post for cities at the ocean moons, and the Enceladus Abyssal "
               "Observatory, which makes every such post pay more.",
         icon='A small torpedo-shaped probe with a glowing orange nose melting straight down through pale blue ice '
              'toward dark water below. Ice blue, white and orange.'),
    dict(type='TECH_HZ_CLOSED_ECOSYSTEMS', name='Closed Ecosystems', adv='ADVISOR_GROWTH',
         flav='FLAVOR_GROWTH:7;FLAVOR_SCIENCE:3', eff='',
         quote='"Everything must go somewhere." - Barry Commoner',
         qsrc='Barry Commoner (1917-2012), The Closing Circle: Nature, Man, and Technology (1971), chapter 2: the '
              'second of his four laws of ecology',
         pedia="A closed ecosystem trades energy with the outside but no matter: every breath, crop and drop of water "
               "must come round again. The mineralogist Vladimir Vernadsky taught in The Biosphere (1926) that the "
               "Earth itself is such a system. Engineers have tried to build small ones. In BIOS-3, an underground "
               "steel chamber of 315 cubic meters finished at Krasnoyarsk in 1972, tanks of the alga Chlorella and "
               "plant rooms under xenon lamps renewed the air for crews of up to three; the longest stay lasted 180 "
               "days. Biosphere 2 in Arizona sealed eight people under glass from September 1991 to September 1993. "
               "Its oxygen fell from 20.9 to 14.5 percent, because fresh concrete was quietly taking up carbon dioxide, "
               "and nearly all its pollinating insects died. In 2018 volunteers in the Lunar Palace 1 of Beijing "
               "completed a run of 370 days. Each attempt taught the same lesson: the smallest members of the system "
               "decide its fate. The craft grows out of Gaia Ecology, and Extraterrestrial Agriculture depends on it.",
         strat="Opens Soil Bed Scrubbers, which clean the air of any space city, and the Vernadsky Biosphere, a food "
               "wonder for an orbital city.",
         icon='A sealed glass sphere holding a small green tree, water and soil, with a circular arrow around it. '
              'Green, glass blue and brown.'),
    dict(type='TECH_HZ_BEAMED_PROPULSION', name='Beamed Propulsion', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:3', eff='',
         quote='"Given ships or sails adapted to the breezes of heaven, there will be those who will not shrink from '
               'even that vast expanse." - Johannes Kepler',
         qsrc="Johannes Kepler, Dissertatio cum Nuncio Sidereo (1610), his open letter to Galileo, in Edward Rosen's "
              "translation, Kepler's Conversation with Galileo's Sidereal Messenger (1965), p. 39",
         pedia="A rocket must carry both its energy and its propellant. Beamed propulsion leaves the power plant at "
               "home and sends the energy across space as light or microwaves. Robert Forward proposed sails pushed "
               "by lasers in 1962, and Gyorgy Marx described an interstellar vehicle driven by a laser beam in Nature "
               "in 1966. In 1972 Arthur Kantrowitz suggested a nearer use: lasers on the ground that heat the "
               "propellant of a craft and lift it to orbit. Forward's Starwisp of 1985 was a sail of fine wire mesh "
               "riding a beam of microwaves. A first small proof came on 2 October 2000 at White Sands, when a craft "
               "of 51 grams climbed 71 meters on pulses of laser light. The price is paid in optics: a beam spreads "
               "with distance, so the sender needs lenses or arrays of great size, and a sail must shed the heat it "
               "takes up. Once paid, it buys ships without engines and timetables without fuel. The craft follows "
               "Photonic Satellites and, joined to the active structures of Launch Loops, leads to Statites.",
         strat="Opens the Beamrider Terminal, which gives an orbital city production, gold and a trade route, more so "
               "with Lightsail Film.",
         icon='A round silver sail seen at an angle, pushed from behind by a single straight red beam. Silver, red '
              'and black.'),
    dict(type='TECH_HZ_SELF_REPLICATING_MACHINES', name='Self-Replicating Machines', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_PRODUCTION:8;FLAVOR_SCIENCE:3', eff='',
         quote='"Anybody who looks at living organisms knows perfectly well that they can produce other organisms '
               'like themselves." - John von Neumann',
         qsrc='John von Neumann (1903-1957), lectures at the University of Illinois, December 1949, published in '
              'Theory of Self-Reproducing Automata, ed. Arthur W. Burks (University of Illinois Press, 1966), fifth '
              'lecture, p. 78; reprinted in Papers of John von Neumann on Computing and Computer Theory (MIT Press, '
              '1987), pp. 481-482',
         pedia="Can a machine build a copy of itself? In lectures of 1948 and 1949 the mathematician John von "
               "Neumann showed that in principle it can. His imagined machine floated in a sea of spare parts, read a "
               "description of itself, put the copy together and then copied the description as well: a universal "
               "constructor. He later recast the proof for a grid of simple cells, and it was published after his "
               "death as Theory of Self-Reproducing Automata (1966). Edward F. Moore proposed artificial living "
               "plants in 1956, machines that would take their materials from air, water and soil and run on "
               "sunlight. Lionel Penrose built wooden blocks that copied their own linkages, and Freeman Dyson "
               "imagined in 1970 a replicator on Enceladus sending ice to Mars. In the summer of 1980 a NASA study at "
               "Santa Clara designed a lunar factory that would grow from a seed of 100 tons and duplicate itself in "
               "a year, importing only its computer chips, as an animal takes in vitamins. Building on "
               "Nano-Disassembly, the technology opens the way to Nanotroids and to Planetary Megastructures.",
         strat="Opens the Seed Factory for colonies on moons and planets and the Universal Constructor, a lunar "
               "wonder that plants a Seed Factory in every such colony.",
         icon='A grey gear wheel with a smaller copy of itself budding from its rim. Steel grey and amber.'),
    dict(type='TECH_HZ_LAUNCH_LOOPS', name='Launch Loops', adv='ADVISOR_ECONOMY',
         flav='FLAVOR_GOLD:6;FLAVOR_PRODUCTION:4', eff='iGlobalTradeModifier:5',
         quote='"Another one of my projects was to construct a ring around the equator which would, of course, float '
               'freely and could be arrested in its spinning motion by reactionary forces..." - Nikola Tesla',
         qsrc='Nikola Tesla, My Inventions (Electrical Experimenter, 1919), chapter 3; the sentence goes on: "thus '
              'enabling travel at a rate of about one thousand miles an hour, impracticable by rail" (cut, marked by '
              'the dots)',
         pedia="A tower or a ring too heavy for any material can still stand if something in motion holds it up. "
               "Keith Lofstrom described the launch loop in 1981: an iron rotor about 2,000 kilometers long, running "
               "at 14 kilometers a second inside an airless sheath and bent back at each end by magnets. Its momentum "
               "carries the sheath in an arc 80 kilometers high, above nearly all the air, and vehicles of some five "
               "tons ride the moving iron to orbital speed at a gentle 3 g. In 1982 Paul Birch carried the idea round "
               "the globe with the orbital ring, a rotor circling the Earth faster than orbital speed inside "
               "stations that stand still, from which cables hang to the ground. The space fountain, worked out by "
               "Roderick Hyde and others, stands a tower on a stream of pellets. All are active structures: they "
               "must be powered and steered every second, and their designers gave as much thought to failure as to "
               "flight. The loops come with the Stellar age, serve the Launch Arcology and, with Beamed Propulsion, "
               "lead to Statites.",
         strat="Makes trade routes pay a little more everywhere and opens the Space Fountain, a port for colonies "
               "on Mars, Venus and Titan.",
         icon='A long low arch of bright line rising from the curve of a planet and coming down again, a small '
              'capsule riding along its top. Electric blue, white and dark blue.'),
    dict(type='TECH_HZ_STATITES', name='Statites', adv='ADVISOR_SCIENCE',
         flav='FLAVOR_PRODUCTION:5;FLAVOR_GROWTH:4;FLAVOR_SCIENCE:3', eff='',
         quote='"In this paper I describe a completely new type of space vehicle, called a statite - a spacecraft '
               'that does not orbit." - Robert L. Forward',
         qsrc='Robert L. Forward (1932-2002), "The Statite: A Non-Orbiting Spacecraft", AIAA paper 89-2546 (1989), '
              'first sentence of the abstract (the quotation marks round the word statite are dropped and the double '
              'hyphen is written as a single one)',
         pedia="Everything else in space falls around something. A statite stands still. In 1989 Robert Forward "
               "described a spacecraft that does not orbit: a sail so light that the push of sunlight on it matches "
               "the pull of gravity, so that it can hang over a chosen place instead of circling. His first use was "
               "modest, a relay hovering 30 to 300 Earth radii out over the night side of a pole, in view of the high "
               "latitudes that satellites above the equator serve badly; he was granted a patent in 1993. Colin "
               "McInnes reached the same idea independently and called it a halo orbit. Because sunlight and the "
               "gravity of the Sun both weaken with the square of the distance, a sail that can hover over the Sun "
               "at one distance can hover at any other, and a great many can share the sky without the traffic "
               "rules of orbits. No true station-keeping statite has yet flown. The technology joins the active "
               "structures of Launch "
               "Loops to the sails of Beamed Propulsion, and Star Lifting is built on it.",
         strat="Opens two buildings that hang on sunlight, the Polesitter Relay for colonies on a world's surface "
               "and the Statite Daylight Array for cities of the outer system, and the Statite Power Constellation, "
               "a wonder of the inner system.",
         icon='A square silver sail hanging motionless above the pole of a small blue planet, a thin thread down to a '
              'tiny payload, the Sun as a yellow dot behind. Silver, yellow and blue.'),
    dict(type='TECH_HZ_PLANETARY_SUNSHADES', name='Planetary Sunshades', adv='ADVISOR_GROWTH',
         flav='FLAVOR_GROWTH:7;FLAVOR_PRODUCTION:2', eff='iHealth:1',
         quote='"This is the goal: To make available for life every place where life is possible. To make '
               'inhabitable all worlds as yet uninhabitable, and all life purposeful." - Hermann Oberth',
         qsrc='Hermann Oberth (1894-1989), Man Into Space: New Projects for Rocket and Space Travel (1957; '
              'translated by G. P. H. Freville from Menschen im Weltraum), p. 167',
         pedia="The climate of a planet begins with the sunlight that reaches it, and that can be changed from "
               "space. Hermann Oberth proposed mirrors 100 to 300 kilometers wide in 1923, to send extra light where "
               "it was wanted. On 4 February 1993 the Russian experiment Znamya 2 unfolded a mirror 20 meters across "
               "beside the station Mir and swept a spot of light five kilometers wide, about as bright as a full "
               "moon, across Europe. Shade is the opposite task. In 1989 James Early proposed a glass shield 2,000 "
               "kilometers across, made of lunar material and parked 1.5 million kilometers sunward of the Earth, "
               "where the pulls of Earth and Sun let it keep station; later designs replace it with a cloud of "
               "trillions of small discs. Turning aside about 2 percent of the sunlight would be enough to halt a "
               "warming. In 1991 Paul Birch showed how a slatted shade could cool Venus until its carbon dioxide "
               "rained out and froze. The craft grows from Planetary Terraforming and is needed for Lunar "
               "Terraforming.",
         strat="Adds a little health in every city, and opens the Sunlight Bureau, which feeds and cheers colonies "
               "on the Moon, Mars, Venus and Titan, and the Venus Sunshade.",
         icon='A dark round disc standing in front of a bright yellow Sun, casting a soft shadow on a small planet. '
              'Gold, black and blue.'),
    dict(type='TECH_HZ_GENERATION_SHIPS', name='Generation Ships', adv='ADVISOR_CULTURE',
         flav='FLAVOR_CULTURE:6;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:2', eff='',
         quote='"Sooner or later this pressure, or perhaps the knowledge of the imminent failure of the sun, would '
               'force some more adventurous colony to set out beyond the bounds of the solar system." - J. D. Bernal',
         qsrc='J. D. Bernal (1901-1971), The World, the Flesh and the Devil: An Enquiry into the Future of the Three '
              'Enemies of the Rational Soul (1929), chapter II, "The World"',
         pedia="No engine that known physics allows will carry people to another star within a lifetime. The honest "
               "answer is a ship that is a world: those who board it will not arrive, their descendants will. Robert "
               "Goddard wrote of an interstellar ark in 1918, in a note called The Ultimate Migration, with its crew "
               "asleep. Konstantin Tsiolkovsky described a Noah's Ark crossing in many generations in 1928, and J. D. "
               "Bernal in 1929 pictured his inhabited globes setting out beyond the Sun. In 1964 Robert Enzmann "
               "proposed a ship some 600 meters long behind a ball of three million tons of frozen deuterium, with a "
               "first crew of 200. Later studies named the largest designs world ships and asked how few travelers "
               "could found a healthy people; the estimates run from 160 to tens of thousands. Such a ship needs the "
               "sealed ecology of Closed Ecosystems, a society able to keep its skills for centuries, and the "
               "engines of Fusion Spacecraft. It prepares Planet Scouting, for a ship must know where it is going.",
         strat="Opens the Generation School for orbital cities, the Worldship Provisioning Yard, which speeds the "
               "building of worldships, and the British Interplanetary Society, the capstone of the Deep.",
         icon='A long cylinder ship with a ring of lit windows, very small against a field of stars, a faint trail '
              'behind it. Steel grey, warm yellow lights and deep blue.'),
    dict(type='TECH_HZ_GRAVITATIONAL_LENSING', name='Gravitational Lensing', adv='ADVISOR_SCIENCE',
         flav='FLAVOR_SCIENCE:9;FLAVOR_CULTURE:2', eff='',
         quote='"Of course, there is no hope of observing this phenomenon directly." - Albert Einstein',
         qsrc='Albert Einstein, "Lens-Like Action of a Star by the Deviation of Light in the Gravitational Field", '
              'Science 84, 506-507 (4 December 1936)',
         pedia="Mass bends the path of light. Einstein's general relativity predicted by how much, and in 1919 "
               "expeditions organised by Frank Dyson and Arthur Eddington measured the shift of stars beside the eclipsed "
               "Sun. A mass can therefore act as a lens. Orest Khvolson wrote of it in 1924; Einstein, urged by the "
               "amateur Rudi Mandl, published the calculation for a single star in 1936 and doubted that the effect "
               "would ever be seen; Fritz Zwicky pointed out in 1937 that whole galaxies would serve better. The "
               "first lens was found in 1979, a quasar seen twice. Since 2003 the brief brightening of a distant "
               "star, as a nearer star and its planets drift across the line of sight, has revealed new worlds, about "
               "ninety of them by 2020. The nearest great lens is the Sun itself. Its gravity brings light to a focus "
               "that begins about 550 astronomical units out, as Von Eshleman noted in 1979, and a telescope placed "
               "there could map a planet of another star. The craft follows Cosmic Perspective and serves Planet "
               "Scouting.",
         strat="Opens the Microlensing Observatory, a strong research building for orbital cities.",
         icon='A bright ring of light around a small dark disc, with one ray bending round the disc to a point. '
              'White, gold and black.'),
]

# ====================================================================================== buildings
# key (Type without BUILDING_), cls REG/NW/WW, name, cats, tech, adv, sound, flav, effect keys, pedia, strategy,
# art (icon brief, splash brief or None)
BLD = [
    # ---------------------------------------------------------------- Ocean World Exploration (cost column 111)
    dict(key='HZ_CRYOBOT_HANGAR', cls='REG', name='Cryobot Hangar', cats=ICY,
         tech='TECH_HZ_OCEAN_WORLDS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_SCIENCE', 7)],
         terrain=['TERRAIN_EUROPA', 'TERRAIN_ENCELADUS', 'TERRAIN_GANYMEDE', 'TERRAIN_CALLISTO', 'TERRAIN_TITAN',
                  'TERRAIN_TRITON'],
         commerce=(0, 40, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         pedia="A cryobot is a probe that melts its way down through ice, heated from within and pulled by its own "
               "weight, while the hole freezes shut behind it. The German physicist Karl Philberth built the first "
               "in the 1960s, and it sank more than 1,000 meters into the Greenland ice sheet, paying out its own "
               "cable as it went. On an ocean moon the probe must cross kilometers of ice far colder and harder than "
               "any on Earth before it can release the small swimming vehicle it carries. The hangar keeps a fleet of "
               "them: it is workshop, clean room and listening post in one.",
         strat="Needs an ocean moon within the city's reach: Europa, Enceladus, Ganymede, Callisto or Titan, or "
               "Triton, where an ocean is suspected. Research and posts for two scientists.",
         icon='A slim silver probe with a glowing orange tip standing nose-down in a rack, frost on the floor. '
              'Silver, orange and ice blue.', splash=None),
    dict(key='HZ_ENCELADUS_ABYSSAL_OBSERVATORY', cls='WW', name='Enceladus Abyssal Observatory', cats=DEEP,
         tech='TECH_HZ_OCEAN_WORLDS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 3)],
         terrain=['TERRAIN_ENCELADUS'], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE', 'BUILDING_HZ_CRYOBOT_HANGAR'],
         gp=('UNIT_SCIENTIST', 3), commerce=(0, 0, 30, 0), cpp=(0, 50, 0, 0),
         gbec=[('BUILDING_HZ_CRYOBOT_HANGAR', (0, 10, 0, 0)), ('BUILDING_FB5_EUROPA_OCEAN_DRILL', (0, 10, 0, 0))],
         pedia="Enceladus is a moon of Saturn only about 500 kilometers across, found by William Herschel on 28 "
               "August 1789. In 2005 the Cassini probe saw jets of water vapor and ice rising from four long cracks "
               "at its south pole; more than a hundred have been counted since, and they feed a faint ring of "
               "Saturn. Under the shell of ice lies an ocean that girdles the moon and rests on rock. Cassini flew "
               "through the jets and found salt, organic molecules and hydrogen gas, a sign of hot springs on the "
               "sea floor; phosphates were reported in 2023. Nowhere else does a sea of another world throw samples "
               "into space. The observatory goes the other way: instruments lowered through the vents to the ocean "
               "floor and cabled to the surface, like the sea-floor observatories of Earth, to watch that water for "
               "years instead of hours.",
         strat="Needs a deep-space city beside Enceladus that has a Cryobot Hangar. Research that grows with the "
               "city, Great Scientist points, and more research from every Cryobot Hangar and Europan Ocean Drill "
               "Station you own.",
         icon='A white ice moon with blue stripes at its pole and a fan of pale jets; below the ice a small lit '
              'station on a dark sea floor. White, pale blue and deep blue.',
         splash='Cutaway view: at the top the cracked white surface of Enceladus under a black sky with Saturn and its '
                'rings large on the horizon and plumes of ice rising; a lit shaft runs down through blue ice into a '
                'dark ocean, where a cluster of instrument towers and lamps stands beside pale mineral chimneys on the '
                'sea floor. White, blue-black and warm lamp yellow.'),
    # ---------------------------------------------------------------- Closed Ecosystems (117)
    dict(key='HZ_SOIL_BED_SCRUBBERS', cls='REG', name='Soil Bed Scrubbers', cats=ALLSPACE,
         tech='TECH_HZ_CLOSED_ECOSYSTEMS', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 6)], ints=[('iHealth', 3)], props=[('PROPERTY_AIR_POLLUTION', -40)],
         pedia="Sealed air slowly fills with traces of gas given off by plastics, paints, machines and living "
               "things; in the first ten months of Biosphere 2 the instruments of the crew counted 130 of them. The "
               "builders of that glasshouse in Arizona had answered with soil. Its farm was laid out as a soil bed "
               "reactor: fans could push the whole air of the building up through about a meter of living earth in "
               "a day, and the microbes of the soil consumed what they found. The scrubbers of a habitat are the "
               "same idea in trays and drums, beds of planted soil through which the air is always passing.",
         strat="For every space city: cleaner air and better health. It is one of the three buildings the British "
               "Interplanetary Society asks for.",
         icon='A tray of dark soil with green shoots, pale arrows of air rising through it. Brown, green and '
              'sky blue.', splash=None),
    dict(key='HZ_VERNADSKY_BIOSPHERE', cls='WW', name='Vernadsky Biosphere', cats=ORB,
         tech='TECH_HZ_CLOSED_ECOSYSTEMS', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_SCIENCE', 3)],
         incity=['BUILDING_HZ_SOIL_BED_SCRUBBERS'], prereqpop=60,
         ints=[('iGlobalHealth', 2)], commerce=(0, 0, 40, 0), ypp=(150, 0, 0),
         gbec=[('BUILDING_HZ_SOIL_BED_SCRUBBERS', (0, 6, 0, 0)), ('BUILDING_FB12_CLOSED_BIOSPHERE_DECK', (0, 6, 0, 0)),
               ('BUILDING_FB8_BIOSPHERE_TORUS', (0, 6, 0, 0))],
         pedia="Vladimir Vernadsky (1863-1945), born in Saint Petersburg, was a mineralogist who came to see living "
               "matter as a geological force. The word biosphere had been coined by the geologist Eduard Suess in "
               "1875; Vernadsky's book The Biosphere of 1926 gave it its modern meaning, the thin shell of the Earth "
               "in which life catches sunlight and keeps the elements in circulation. He was also the first "
               "president of the Ukrainian Academy of Sciences. The habitat that bears his name tests his idea at "
               "human scale: a sealed world in orbit, entered with seeds, soil and water and then closed to "
               "everything but light and heat. It is meant to run without resupply for longer than any of its "
               "builders will live, and every habitat that comes after copies what it learns.",
         strat="Needs an orbital city of at least 60 citizens while it is being built, with Soil Bed Scrubbers. Food for every "
               "citizen of its city, health in all your cities, and research from every Soil Bed Scrubbers, Closed "
               "Biosphere Deck and Closed Biosphere Torus you own.",
         icon='A glass sphere in space filled with green forest and a blue lake, sunlight entering from one side. '
              'Green, blue and black.',
         splash='Inside a great glass-walled sphere in orbit: terraced forest, fields and a small lake curving up '
                'the walls, mist near the axis, tiny figures on a footbridge; through the glass the black sky and a '
                'distant Sun. Deep greens, water blue, soft gold light.'),
    # ---------------------------------------------------------------- Beamed Propulsion (118)
    dict(key='HZ_BEAMRIDER_TERMINAL', cls='REG', name='Beamrider Terminal', cats=ORB,
         tech='TECH_HZ_BEAMED_PROPULSION', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_PRODUCTION', 5), ('FLAVOR_GOLD', 5)], ints=[('iTradeRoutes', 1)],
         yields=(0, 25, 0), commerce=(20, 0, 0, 0), bym=[('BONUS_HZ_LIGHTSAIL_FILM', (0, 10, 0))],
         pedia="A freighter that rides a beam has no engine to speak of. A station at the port of departure sends "
               "it on its way with laser light or microwaves, and a station at the far end slows it down again; "
               "between the two it coasts. The terminal is one end of such a line: a field of emitters fed by the "
               "power of the city, a tracking array that holds the beam on a sail thousands of kilometers away, and "
               "a loft where sails are inspected, patched and folded. Robert Forward worked out in 1984 how a beam "
               "from home could even bring a distant sail to a stop, by bouncing the light back from a second, "
               "larger sail flying ahead of it.",
         strat="Production, gold and a trade route for an orbital city; its production grows further while the "
               "city has Lightsail Film. One of the three buildings the British Interplanetary Society asks for.",
         icon='A dish-shaped emitter on a station arm sending a thin red beam toward a tiny silver sail far away. '
              'Steel grey, red and silver.', splash=None),
    # ---------------------------------------------------------------- Self-Replicating Machines (121)
    dict(key='HZ_SEED_FACTORY', cls='REG', name='Seed Factory', cats=BODIES,
         tech='TECH_HZ_SELF_REPLICATING_MACHINES', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 7)], yields=(0, 30, 0), ymod=(0, 10, 0), specs=[('SPECIALIST_ENGINEER', 1)],
         pedia="The NASA summer study of 1980 on machines that copy themselves called its starting package a seed: "
               "about 100 tons of equipment landed on the Moon, able to dig, refine, cast, cut and assemble, and so "
               "to build the rest of a factory, a second seed included, within a year. A seed factory is the working "
               "form of that plan. It arrives as a few shiploads, lives on local rock and sunlight, and grows until "
               "it fills the ground allotted to it. Only the most intricate parts, the computer chips above all, "
               "still come from outside, the vitamins of its diet. How far it grows is decided by its keepers, not "
               "by its appetite.",
         strat="For colonies that stand on a moon, a planet or an asteroid: production, a further share of "
               "production and a post for an engineer. The Universal Constructor gives one to every such colony.",
         icon='A boxy grey machine on rocky ground with a smaller identical machine half built beside it. Grey, '
              'rust and amber.', splash=None),
    dict(key='HZ_UNIVERSAL_CONSTRUCTOR', cls='WW', name='The Universal Constructor', cats=LUNAR,
         tech='TECH_HZ_SELF_REPLICATING_MACHINES', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 10)],
         incity=['BUILDING_SPACE_COLONY_LUNAR_BASE', 'BUILDING_HZ_SEED_FACTORY'],
         freebuilding='BUILDING_HZ_SEED_FACTORY', gp=('UNIT_GREAT_ENGINEER', 3),
         yields=(0, 60, 0), commerce=(0, 0, 30, 0),
         pedia="John von Neumann (1903-1957) asked what the smallest machine would be that could build any machine, "
               "itself included. His answer, worked out in lectures of 1948 and 1949, had three parts: a constructor "
               "that builds whatever a written description specifies, a copier that duplicates the description, and "
               "a controller that sets the one to work after the other. Life divides the labor in the same way, as "
               "the discovery of the structure of DNA showed a few years later. The NASA study of 1980 at Santa "
               "Clara placed its version on the Moon, and so does this one: a factory able to make every one of its "
               "own parts from lunar rock, and therefore able to make another factory for any world that has rock "
               "under it.",
         strat="Needs a lunar city with a Seed Factory. It puts a Seed Factory into every one of your colonies on "
               "a moon, a planet or an asteroid, and gives its own city production and Great Engineer points.",
         icon='A large grey factory block on the Moon with three smaller copies of itself in a row beside it, the '
              'Earth above. Grey, white and blue.',
         splash='A lunar plain under a black sky with the Earth low over the horizon: one great factory of gantries '
                'and furnaces in the foreground, and behind it a line of identical factories in every stage of '
                'building, from bare foundations to finished halls, fading toward the horizon. Grey, furnace orange, '
                'Earth blue.'),
    # ---------------------------------------------------------------- Launch Loops (124)
    dict(key='HZ_SPACE_FOUNTAIN', cls='REG', name='Space Fountain', cats=AIRY,
         tech='TECH_HZ_LAUNCH_LOOPS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 7), ('FLAVOR_PRODUCTION', 2)],
         ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 20)], commerce=(40, 0, 0, 0),
         pedia="A space fountain is a tower held up by a stream of pellets instead of by the strength of its walls. "
               "An accelerator in the ground fires the pellets up an airless tube; a station at the top catches "
               "them with magnets, turns them round and sends them down again, and the force of turning them "
               "carries the weight of the station. The idea came out of an exchange in the early 1980s among Robert "
               "Forward, Marvin Minsky, John McCarthy, Hans Moravec, Roderick Hyde and Lowell Wood, and Hyde worked "
               "out the engineering. It needs no extraordinary material and can stand anywhere, at a pole as well "
               "as on the equator, and its top is a port above the weather. Like every active structure it stands "
               "only while its power lasts, so the streams are built in several independent sets.",
         strat="A port above the air for colonies on Mars, Venus and Titan: two more trade routes, more income from "
               "all of the city's routes, and gold.",
         icon='A thin tower of light rising from a red-brown planet to a small platform above the clouds, bright '
              'dots streaming up and down it. Rust red, white and gold.', splash=None),
    # ---------------------------------------------------------------- Statites (125)
    dict(key='HZ_STATITE_DAYLIGHT_ARRAY', cls='REG', name='Statite Daylight Array', cats=DEEP,
         tech='TECH_HZ_STATITES', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_OBSERVATORY',
         flav=[('FLAVOR_GROWTH', 7)],
         terrain=['TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT'],
         ints=[('iHealth', 2)], yields=(60, 0, 0), ypp=(50, 0, 0),
         pedia="At Saturn the Sun gives one ninetieth of the light it gives the Earth, at Neptune one nine-hundredth. "
               "A statite is not troubled by that: the sunlight that holds it up and the gravity that pulls it down "
               "fade together, so a sail that can hover over the Sun at one distance can hover at any other. The "
               "array is a flock of such sails hung on the line between the Sun and the city, each one a mirror "
               "tilted to add its light to the farms and collectors of the habitat. It turns a city of lamps into "
               "a city of daylight.",
         strat="For deep-space cities of the outer system and beyond: food, more food for every citizen, and a "
               "little health.",
         icon='A cluster of small square mirrors hanging in black space, each sending a pale beam onto a small '
              'cylinder habitat. Silver, pale gold and black.', splash=None),
    dict(key='HZ_POLESITTER_RELAY', cls='REG', name='Polesitter Relay', cats=SURFACE,
         tech='TECH_HZ_STATITES', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_OBSERVATORY',
         flav=[('FLAVOR_GOLD', 5), ('FLAVOR_CULTURE', 3)],
         ints=[('iMaintenanceModifier', -15), ('iTradeRoutes', 1)], commerce=(20, 0, 15, 0),
         pedia="Satellites that stand over the equator serve the middle of a world well and its poles badly: from "
               "high latitudes they sit on the horizon or below it. Robert Forward's answer, in the paper of 1989 "
               "that introduced the statite, was a relay that does not orbit at all. It hangs on a solar sail far "
               "out over the night side of a pole, 30 to 300 radii of the planet away, while the world turns beneath "
               "it. A signal needs seconds for the round trip, 4.2 seconds at 100 Earth radii, so the relay suits "
               "broadcasts, data and weather pictures better than conversation. One of them keeps a whole polar "
               "region in touch.",
         strat="For colonies on the Moon, Mars, Venus and Titan: lower upkeep, a trade route, gold and culture.",
         icon='A small square sail high above the white polar cap of a planet, thin signal lines fanning down to '
              'the surface. Silver, white and blue.', splash=None),
    dict(key='HZ_STATITE_POWER_CONSTELLATION', cls='WW', name='Statite Power Constellation', cats=DEEP,
         tech='TECH_HZ_STATITES', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_PRODUCTION', 9), ('FLAVOR_GOLD', 4)],
         terrain=['TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_INNER_SOLAR_SYSTEM'],
         incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         commerce=(0, 0, 30, 0), ypp=(0, 150, 0), freebonus=[('BONUS_HZ_BEAMED_POWER', 3)],
         gbec=[('BUILDING_HZ_PHASED_ARRAY_TRANSMITTER', (10, 0, 0, 0))],
         pedia="The orbits near the Sun are crowded roads: everything on them moves fast and nearly in one plane. "
               "Statites need no road. A sail that is light enough can hang motionless anywhere in the sunlight, "
               "over the poles of the Sun as easily as over its equator, and its neighbors hang beside it without "
               "ever crossing its path. The constellation puts that freedom to work with true station-keeping "
               "statites: thousands of "
               "hovering collectors spread above the Sun, each turning sunlight into a beam of power for the "
               "habitats of the inner system. It is a small thing beside a full swarm, and it is the pattern on "
               "which a swarm is built.",
         strat="Needs a deep-space city with open space of the inner system within its reach. Production for every citizen "
               "of its city, Beamed Power for the empire, and more gold from every Phased-Array Power Transmitter "
               "you own.",
         icon='A ring of tiny square sails hanging above the top of a large yellow Sun, thin beams leading away '
              'from them. Yellow, silver and black.',
         splash='Looking down on the pole of the Sun, its surface a boiling gold: above it hangs a wide, still '
                'constellation of thousands of square mirror sails in ordered rings, each sending a hair-thin beam '
                'outward to small habitats in the distance. Gold, white and black.'),
    # ---------------------------------------------------------------- Planetary Sunshades (126)
    dict(key='HZ_SUNLIGHT_BUREAU', cls='REG', name='Sunlight Bureau', cats=SURFACE,
         tech='TECH_HZ_PLANETARY_SUNSHADES', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_UNIVERSITY',
         flav=[('FLAVOR_GROWTH', 7)], ints=[('iHappiness', 2), ('iHealth', 1)], yields=(50, 0, 0),
         pedia="Once a world has mirrors and shades in its sky, somebody must decide where the light goes. Hermann "
               "Oberth already expected the space mirror he described in 1929 to save harvests from the night "
               "frosts of spring and autumn, and Krafft Ehricke later named the two kinds of mirror he proposed "
               "lunetta, for moonlight to order, and soletta, for added daylight. The bureau is the office that "
               "keeps the timetable: which fields get a longer evening, which city a cooler noon, how long the "
               "polar night may last. Its accounts are kept in hours of sun.",
         strat="For colonies on the Moon, Mars, Venus and Titan: food from longer growing light, and happier, "
               "somewhat healthier people.",
         icon='A desk globe with a small mirror on one side throwing light on it and a small shade on the other. '
              'Brass, gold and blue.', splash=None),
    dict(key='HZ_VENUS_SUNSHADE', cls='WW', name='Venus Sunshade', cats=VENUS,
         tech='TECH_HZ_PLANETARY_SUNSHADES', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_GOLD', 3)],
         incity=['BUILDING_SPACE_COLONY_VENUS'],
         ints=[('iHealth', 4), ('iHappiness', 2)], yields=(60, 0, 0), commerce=(0, 0, 40, 0),
         gbpm=[('BUILDING_TERRAFORMED_VENUS', 25), ('BUILDING_VENUS_CO2_REMOVAL', 25)],
         gbec=[('BUILDING_SPACE_COLONY_VENUS', (10, 10, 0, 0))],
         pedia="Venus receives nearly twice the sunlight of the Earth and holds it under an atmosphere of carbon "
               "dioxide ninety times as heavy as ours; its surface stands at 464 degrees Celsius. Carl Sagan "
               "suggested in 1961 that algae might thin that air, and later withdrew the idea. In 1991 Paul Birch "
               "proposed in the Journal of the British Interplanetary Society to begin with shade instead: a screen "
               "of slatted mirrors near the point between Venus and the Sun where a spacecraft keeps pace with the "
               "planet. Kept in the dark, Venus would cool until its carbon dioxide turned liquid, below 31 degrees, "
               "and then froze, below minus 57. The sunshade of the colonists does not finish that work. It takes "
               "the first degrees off a world, and makes every later step cheaper.",
         strat="Needs a city on Venus. Food, health, happiness and culture for that city, gold and research from "
               "every Venus colony you own, and faster work on Venus CO2 Removal and Terraformed Venus everywhere.",
         icon='A dark slatted screen between a bright Sun and the pale yellow disc of Venus, half the planet in its '
              'shadow. Gold, cream and black.',
         splash='Seen from space: the huge yellow-white crescent of Venus, and between it and a fierce Sun a vast '
                'screen of tilted mirror slats like a window blind, its shadow spreading over the cloud tops; small '
                'tender craft work along its edge. Cream, gold and deep black.'),
    # ---------------------------------------------------------------- Generation Ships (127)
    dict(key='HZ_WORLDSHIP_PROVISIONING_YARD', cls='REG', name='Worldship Provisioning Yard', cats=ORB,
         tech='TECH_HZ_GENERATION_SHIPS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_CULTURE', 3)],
         incity=['BUILDING_HZ_WORLDSHIP_YARD'], specs=[('SPECIALIST_ENGINEER', 2)],
         upm=[(u, 30) for u in WORLDSHIPS],
         pedia="A worldship cannot send home for a spare part. Everything its people may need for centuries has to "
               "be aboard when it leaves, or be something they can make on the way: seed stocks, machine tools, the "
               "tools that make the tools, and several of each. The provisioning yard is where that inventory is "
               "gathered and tested beside the hull. Its clerks keep the longest list of stores ever written, and "
               "its engineers have one rule for every item on it: if the crew cannot repair it, it does not go.",
         strat="Built beside the Worldship Yard: every worldship is finished faster in this city, and it adds "
               "posts for two engineers.",
         icon='A stack of crates and a large gear being hoisted toward the open hull of a great ship. Steel grey, '
              'wood brown and yellow.', splash=None),
    dict(key='HZ_GENERATION_SCHOOL', cls='REG', name='Generation School', cats=ORB,
         tech='TECH_HZ_GENERATION_SHIPS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY',
         flav=[('FLAVOR_SCIENCE', 5), ('FLAVOR_CULTURE', 4)],
         ints=[('iGreatPeopleRateModifier', 20)], commerce=(0, 20, 0, 0),
         specs=[('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_ENGINEER', 2), ('SPECIALIST_DOCTOR', 1),
                ('SPECIALIST_ARTIST', 1)],
         props=[('PROPERTY_EDUCATION', 15)],
         pedia="A ship that travels for centuries arrives with none of the people who built it. What the founders "
               "knew must pass through many pairs of hands, and J. D. Bernal already saw in 1929 that such a voyage "
               "would require a perfection of educational method that his own age could hardly demand. A generation "
               "school trains for it: every pupil learns a trade the community cannot afford to lose and a second "
               "one in reserve, and learns to teach both. Habitats that will never leave the Sun keep such schools "
               "too, for the same reason that a village keeps a seed store.",
         strat="For orbital cities: more great people, posts for scientists, engineers, a doctor and an artist, "
               "research and education. One of the three buildings the British Interplanetary Society asks for.",
         icon='An open book whose pages show a gear, a leaf and a star, held by two hands of different ages. '
              'Parchment, green and deep blue.', splash=None),
    dict(key='HZ_BRITISH_INTERPLANETARY_SOCIETY', cls='NW', name='British Interplanetary Society', cats=EARTH,
         tech='TECH_HZ_GENERATION_SHIPS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY',
         flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 3)], noscale=True,
         amount=[('BUILDING_HZ_SOIL_BED_SCRUBBERS', 3), ('BUILDING_HZ_BEAMRIDER_TERMINAL', 2),
                 ('BUILDING_HZ_GENERATION_SCHOOL', 2)],
         gp=('UNIT_GREAT_ENGINEER', 2), commerce=(0, 30, 15, 0),
         specs=[('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_ENGINEER', 1)],
         gbec=[('BUILDING_HZ_SOIL_BED_SCRUBBERS', (0, 3, 0, 0)), ('BUILDING_HZ_BEAMRIDER_TERMINAL', (5, 0, 0, 0)),
               ('BUILDING_HZ_GENERATION_SCHOOL', (0, 5, 0, 0)), ('BUILDING_HZ_CRYOBOT_HANGAR', (0, 5, 0, 0)),
               ('BUILDING_HZ_MICROLENSING_OBSERVATORY', (0, 5, 0, 0))],
         props=[('PROPERTY_EDUCATION', 10)],
         pedia="The British Interplanetary Society was founded in Liverpool on 13 October 1933 by Philip Cleator, "
               "and it is the oldest body of space enthusiasts still at work. Kept from testing rockets by the "
               "Explosives Act of 1875, its members designed instead: by the end of the 1930s they had drawn a ship "
               "to land people on the Moon. Its journal, begun in 1934, became the home of the long view. Paul "
               "Birch's orbital rings and his sunshade for Venus first appeared there, and so did Project Daedalus, "
               "the society's own study, published in 1978, of a fusion probe that would pass Barnard's Star at 12 "
               "percent of the speed of light. Arthur C. Clarke was among its chairmen. From its house in South "
               "Lambeth Road in London it still keeps to its motto: from imagination to reality.",
         strat="The capstone of the Deep, built on Earth: needs three Soil Bed Scrubbers, two Beamrider Terminals "
               "and two Generation Schools in your space cities. It gives research, Great Engineer points and "
               "specialists, and makes those buildings, every Cryobot Hangar and every Microlensing Observatory "
               "pay more.",
         icon='A London terrace house front in pale brick with a small rocket-and-planet emblem over the door. '
              'Cream, brick red and dark blue.',
         splash='A meeting room lined with bookshelves and models of spacecraft, a long table with drawings of a '
                'great starship spread over it, men and women of many decades leaning over them; a tall window '
                'shows a rainy London street. Warm wood, paper white and blue-grey.'),
    # ---------------------------------------------------------------- Gravitational Lensing (129)
    dict(key='HZ_MICROLENSING_OBSERVATORY', cls='REG', name='Microlensing Observatory', cats=ORB,
         tech='TECH_HZ_GRAVITATIONAL_LENSING', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
         flav=[('FLAVOR_SCIENCE', 8)], commerce=(0, 40, 0, 0), cmod=(0, 20, 0, 0),
         specs=[('SPECIALIST_SCIENTIST', 2)],
         pedia="When one star passes almost exactly in front of another, the gravity of the nearer one focuses the "
               "light of the farther, which brightens for days or weeks and then fades. If the nearer star has a "
               "planet, the planet adds a brief flicker of its own, a matter of hours. Bohdan Paczynski proposed in "
               "1986 to watch millions of stars at once for such events, and the surveys OGLE and MOA found the "
               "first planet in this way in 2003. The method finds worlds too cold and too far from their suns for "
               "other techniques. The observatory does its watching from space, where the sky never clouds over.",
         strat="Research, a further share of the city's research, and posts for two scientists in an orbital city.",
         icon='A small bright star with a ring of light around it and a tiny second spark beside it, seen through a '
              'telescope aperture. White, gold and midnight blue.', splash=None),
]

# ====================================================================================== re-homes
# type, kind, old_tech, new_tech, why (incl. the verdict of tools\rehome_check.py, 2026-11-14)
# Only the 15 rows the coordinator ACCEPTED on 2026-11-14 are here. Rejected (reasons in notes_TD.md), never to be
# re-added or claimed by a text of this batch: BUILDING_FB7_DEEP_REPLICATOR_GRID, BUILDING_FB10_CLARKE_ORBITAL_RING.
REHOME = [
    ('BUILDING_FB5_EUROPA_OCEAN_DRILL', 'building', 'TECH_SUBTERRANEAN_EXPLORATION', 'TECH_HZ_OCEAN_WORLDS',
     'drilling through the ice of Europa to its ocean is the technology itself; SAFE-EARLIER by 8 (the Europan '
     'Hydrothermal Farm, which needs it, becomes usable at 115 instead of 119)'),
    ('BUILDING_FB12_CLOSED_BIOSPHERE_DECK', 'building', 'TECH_GAIA_ECOLOGY', 'TECH_HZ_CLOSED_ECOSYSTEMS',
     'a closed biosphere by name and text; SAFE-LATER by 1, nothing stranded'),
    ('BUILDING_FB8_BIOSPHERE_TORUS', 'building', 'TECH_ASTROECOLOGY', 'TECH_HZ_CLOSED_ECOSYSTEMS',
     'a habitat that closes its own loops; SAFE-EARLIER by 7 (it keeps its Stellar-style cost of 11255)'),
    ('BUILDING_DEEP_SPACE_ECOSYSTEM', 'building', 'TECH_GAIA_ECOLOGY', 'TECH_HZ_CLOSED_ECOSYSTEMS',
     'its own text calls it a closed, engineered ecosystem; SAFE-LATER by 1, nothing stranded (it is the only '
     'source of Deep Space Lifeforms, which nothing needs before 117)'),
    ('BUILDING_HZ_SAILBEAM_ARRAY', 'building', 'TECH_SOLAR_ORDNANCE', 'TECH_HZ_BEAMED_PROPULSION',
     'laser-pushed sails are the plan note of Beamed Propulsion; SAFE-EARLIER by 3'),
    ('BUILDING_HZ_LIGHTSAIL_COURIER_PORT', 'building', 'TECH_ASTEROID_EXTRACTION', 'TECH_HZ_BEAMED_PROPULSION',
     'a port of light sails (the guide gives light sails to this thread; its text names laser-pushed sails); '
     'SAFE-EARLIER by 1'),
    ('BUILDING_LOFSTROM_LOOP', 'building', 'TECH_HYPERMAGNETICS', 'TECH_HZ_LAUNCH_LOOPS',
     'the Lofstrom loop is the launch loop; SAFE-LATER by 12, nothing stranded (the Orbital Ring, which needs it, '
     'sits at 126); a whole era later, accepted: a minor building whose name must agree with the technology'),
    ('BUILDING_ORBITAL_RING', 'building', 'TECH_ATOMIC_SCALE_ENGINEERING', 'TECH_HZ_LAUNCH_LOOPS',
     'the orbital ring is the second half of the plan note (the technology was first named Orbital Rings); '
     'SAFE-EARLIER by 2 (it still waits for the Spacescraper at 126, so nothing changes in play)'),
    ('BUILDING_NEPTUNE_ORBITAL_RING', 'building', 'TECH_PLANET_CRACKING', 'TECH_HZ_LAUNCH_LOOPS',
     'an orbital ring round Neptune; SAFE-EARLIER by 6'),
    ('BUILDING_MERCURY_SUNSHADE', 'building', 'TECH_PLANETARY_DEFENSES', 'TECH_HZ_PLANETARY_SUNSHADES',
     'a sunshade for a planet, on a defence technology today; SAFE-LATER by 7, nothing stranded (it keeps its '
     'second technology Asteroid Extraction)'),
    ('BUILDING_HZ_WORLDSHIP_YARD', 'building', 'TECH_NUCLEAR_PULSE_PROPULSION', 'TECH_HZ_GENERATION_SHIPS',
     'worldships are generation ships; alone the tool says RISKY (later by 5; 2 stranded: the worldships Alpha '
     'Centauri at 122 and Barnard\'s Star at 126, which need the yard) - a joint move with the next two rows; '
     'accepted, and the yard moves in any case: if the unit rows fall, the two ships simply wait for the yard at 127 '
     '(the four later ships sit at 128 to 133)'),
    ('UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI', 'unit', 'TECH_NUCLEAR_PULSE_PROPULSION', 'TECH_HZ_GENERATION_SHIPS',
     'the first worldship, moves with its yard; SAFE-LATER by 5, nothing stranded; accepted, applied once the '
     'tools engineer has cleared unit merge entries'),
    ('UNIT_HZ_WORLDSHIP_BARNARDS_STAR', 'unit', 'TECH_FUSION_SPACECRAFT', 'TECH_HZ_GENERATION_SHIPS',
     'the second worldship, moves with its yard; SAFE-LATER by 1, nothing stranded; accepted, applied once the '
     'tools engineer has cleared unit merge entries'),
    ('BUILDING_KUIPER_BELT_ENZMANN_STARSHIP', 'building', 'TECH_COSMIC_PERSPECTIVE', 'TECH_HZ_GENERATION_SHIPS',
     'Enzmann\'s starship of 1964 is a generation ship; SAFE-EARLIER by 1'),
    ('BUILDING_HZ_SOLAR_GRAVITATIONAL_LENS', 'building', 'TECH_PLANET_SCANNING', 'TECH_HZ_GRAVITATIONAL_LENSING',
     'the telescope at the focus of the Sun is the plan note of the technology; SAFE-EARLIER by 3'),
]

# ====================================================================================== great people, hints
GP = [
    ('UNIT_SCIENTIST', 'Thomas Gold', 'Austrian-born astrophysicist (1920-2004): "The deep, hot biosphere" (1992), life below the surface of other worlds'),
    ('UNIT_SCIENTIST', 'Stanton Peale', 'American astrophysicist (1937-2015): tidal heating of the moons of the giant planets, 1979'),
    ('UNIT_SCIENTIST', 'Barry Commoner', 'American biologist (1917-2012): The Closing Circle (1971), the four laws of ecology'),
    ('UNIT_SCIENTIST', 'Lionel Penrose', 'British geneticist (1898-1972): built self-reproducing chains of wooden blocks, Nature 1957'),
    ('UNIT_SCIENTIST', 'Edward F. Moore', 'American mathematician (1925-2003): "Artificial Living Plants" (Scientific American, 1956), a practical self-reproducing machine'),
    ('UNIT_SCIENTIST', 'Orest Khvolson', 'Russian physicist (1852-1934): first described the ring image of a gravitational lens in print, 1924'),
    ('UNIT_SCIENTIST', 'Fritz Zwicky', 'Swiss astronomer (1898-1974): galaxies as gravitational lenses, 1937'),
    ('UNIT_SCIENTIST', 'Von Eshleman', 'American radio scientist (1924-2017): the Sun as a gravitational lens for a spacecraft, Science 1979'),
    ('UNIT_SCIENTIST', 'Bohdan Paczynski', 'Polish astronomer (1940-2007): proposed microlensing surveys, 1986'),
    ('UNIT_GREAT_ENGINEER', 'Paul Birch', 'British engineer (1956-2012): orbital rings (1982) and a sunshade for Venus (1991) in the Journal of the British Interplanetary Society'),
    ('UNIT_GREAT_ENGINEER', 'Arthur Kantrowitz', 'American physicist and engineer (1913-2008): propulsion to orbit by ground-based lasers, 1972'),
    ('UNIT_GREAT_ENGINEER', 'Philip Cleator', 'British engineer and writer (1908-1994): founded the British Interplanetary Society in Liverpool, 1933'),
]
HINTS = [
    "The Universal Constructor, a wonder for a lunar city, puts a Seed Factory into every colony you own on a "
    "moon, a planet or an asteroid: one wonder, a factory everywhere.",
    "Three Soil Bed Scrubbers, two Beamrider Terminals and two Generation Schools in your space cities let a city on "
    "Earth found the British Interplanetary Society, which makes each of those buildings pay research or gold.",
]


# ====================================================================================== writers
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def vec(tag, child, vals, ind=3):
    out = ['\t' * ind + '<%s>' % tag]
    for v in vals:
        out.append(tagline(ind + 1, child, v))
    out.append('\t' * ind + '</%s>' % tag)
    return out


def pairs(tag, item, k1, k2, rows, ind=3):
    """<tag><item><k1>a</k1><k2>b</k2></item>...</tag>"""
    out = ['\t' * ind + '<%s>' % tag]
    for a, b in rows:
        out += ['\t' * (ind + 1) + '<%s>' % item, tagline(ind + 2, k1, a), tagline(ind + 2, k2, b),
                '\t' * (ind + 1) + '</%s>' % item]
    out.append('\t' * ind + '</%s>' % tag)
    return out


def building_xml(b):
    t = 'BUILDING_' + b['key']
    cls = b['cls']
    ww, nw = cls == 'WW', cls == 'NW'
    earth = b['cats'] == EARTH
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    if ww:
        L.append(tagline(3, 'iMaxGlobalInstances', 1))
    if nw:
        L.append(tagline(3, 'iMaxPlayerInstances', 1))
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t)]
    if ww or nw:
        L.append(tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']))
    L.append(tagline(3, 'PrereqTech', b['tech']))
    if nw:
        L.append(tagline(3, 'bNeverCapture', 1))
    L.append(tagline(3, 'iCost', cost(b['tech'], cls)))
    cm = (3, 0, 1, 2) if ww else ((1, 0, 0, 1) if nw else (1, 1, 1, 1))
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), cm):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 100 if earth else 10000))
    L.append(tagline(3, 'iConquestProb', 100 if ww else 66))
    L += vec('MapCategoryTypes', 'MapCategoryType', b['cats'])
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('incity'):
        L += vec('PrereqInCityBuildings', 'BuildingType', b['incity'])
    if b.get('noscale'):
        L.append(tagline(3, 'bForceNoPrereqScaling', 1))
    if b.get('amount'):
        L.append('\t\t\t<PrereqAmountBuildings>')
        for x, n in b['amount']:
            L += ['\t\t\t\t<PrereqBuilding>', tagline(5, 'BuildingType', x), tagline(5, 'iNumBuildingNeeded', n),
                  '\t\t\t\t</PrereqBuilding>']
        L.append('\t\t\t</PrereqAmountBuildings>')
    if b.get('prereqpop'):
        # one-time gate while it is built (ROUND3_GUIDE): "more than N-1" = N and up
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['prereqpop'] - 1),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    if b.get('freebuilding'):
        L.append(tagline(3, 'FreeBuilding', b['freebuilding']))
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iAsset', 20 if ww else (10 if nw else 6)))
    L.append(tagline(3, 'fVisibilityPriority', 1))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', b['ymod'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('ypp'):
        L += vec('YieldPerPopChanges', 'iYield', b['ypp'])
    if b.get('cpp'):
        L += vec('CommercePerPopChanges', 'iCommerce', b['cpp'])
    if b.get('specs'):
        L += pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType', 'iSpecialistCount', b['specs'])
    if b.get('freebonus'):
        L += pairs('ExtraFreeBonuses', 'ExtraFreeBonus', 'FreeBonus', 'iNumFreeBonuses', b['freebonus'])
    if b.get('bym'):
        L.append('\t\t\t<BonusYieldModifiers>')
        for x, ys in b['bym']:
            L += ['\t\t\t\t<BonusYieldModifier>', tagline(5, 'BonusType', x)] + vec('YieldModifiers', 'iYield', ys, 5) + \
                 ['\t\t\t\t</BonusYieldModifier>']
        L.append('\t\t\t</BonusYieldModifiers>')
    if b.get('upm'):
        L += pairs('UnitProductionModifiers', 'UnitProductionModifier', 'UnitType', 'iProductionModifier', b['upm'])
    if b.get('gbpm'):
        L += pairs('GlobalBuildingProductionModifiers', 'BuildingProductionModifier', 'BuildingType',
                   'iProductionModifier', b['gbpm'])
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x)] + \
                 vec('CommerceChanges', 'iCommerce', cs, 5) + ['\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L += pairs('Flavors', 'Flavor', 'FlavorType', 'iFlavor', b['flav'])
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def all_texts():
    """(key, text) of every game text of the batch, in file order."""
    out = []
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        out += [(k, t['name']), (k + '_PEDIA', t['pedia']), (k + '_QUOTE', t['quote']), (k + '_STRATEGY', t['strat'])]
    for b in BLD:
        k = 'TXT_KEY_BUILDING_' + b['key']
        out += [(k, b['name']), (k + '_PEDIA', b['pedia']), (k + '_STRATEGY', b['strat'])]
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def nwords(s):
    import re
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def main():
    for k, s in all_texts():
        assert all(ord(ch) < 128 for ch in s), (k, s)
        for bad in ('%', '<', '>', '&', '--', '\t'):
            assert bad not in s, (k, bad)
    # building file
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch TD (round 7 "Tapestry", thread the Deep: the far Solar System and the road '
          'beyond). Generated by staging/TD/_work/gen_td.py -->',
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in BLD:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_TD_CIV4BuildingInfos.xml'), '\n'.join(bx))
    # game text
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in all_texts():
        tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TD_CIV4GameText.xml'), '\n'.join(tx))
    # techs_TD.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join((t['type'], t['adv'], t['flav'], t['eff'], t['qsrc'])))
    write(os.path.join(OUT, 'techs_TD.tsv'), '\n'.join(rows) + '\n')
    # art_TD.tsv
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        rows.append('\t'.join(('hz_tech_' + t['type'][len('TECH_HZ_'):].lower(), 'icon', t['name'] + ' (technology)', t['icon'])))
    for b in BLD:
        i = b['key'].lower()
        kind = {'REG': 'building', 'NW': 'National Wonder', 'WW': 'World Wonder'}[b['cls']]
        rows.append('\t'.join((i, 'icon', '%s (%s)' % (b['name'], kind), b['icon'])))
        if b['cls'] != 'REG':
            rows.append('\t'.join((i, 'splash', '%s (%s)' % (b['name'], kind), b['splash'])))
    write(os.path.join(OUT, 'art_TD.tsv'), '\n'.join(rows) + '\n')
    # rehome_TD.tsv
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(OUT, 'rehome_TD.tsv'), '\n'.join(rows) + '\n')
    # gp_names_TD.tsv, hints_TD.json
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(OUT, 'gp_names_TD.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(OUT, 'hints_TD.json'), json.dumps(HINTS, indent=1) + '\n')
    # report
    print('technologies %d, buildings %d (REG %d, WW %d, NW %d), re-homes %d, gp names %d'
          % (len(TECHS), len(BLD), sum(b['cls'] == 'REG' for b in BLD), sum(b['cls'] == 'WW' for b in BLD),
             sum(b['cls'] == 'NW' for b in BLD), len(REHOME), len(GP)))
    for t in TECHS:
        print('%-34s pedia %3d words  quote %3d chars  strat %2d words'
              % (t['type'], nwords(t['pedia']), len(t['quote']), nwords(t['strat'])))
    for b in BLD:
        print('%-36s %s %-33s cost %6d  pedia %3d words  strat %2d words'
              % (b['key'], b['cls'], b['tech'], cost(b['tech'], b['cls']), nwords(b['pedia']), nwords(b['strat'])))


if __name__ == '__main__':
    main()
