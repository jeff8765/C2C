# -*- coding: utf-8 -*-
"""Generator of batch OH (round 3 "Orbitals"): habitat hulls, life support and the per-citizen districts of orbital
cities.  One table (B) holds every number; run it to rewrite the building XML, the text, the art requests and the
balance table in notes_OH.md.

    python gen_oh.py

All OH buildings are ordinary buildings for both orbital map categories (cislunar habitats and deep-space colonies).
Engine facts the numbers rely on (DLL source of this build, engine\\c2c\\Sources):
  * YieldPerPopChanges / CommercePerPopChanges are hundredths per citizen (CvCity::getExtraYield100, getBuildingCommerce100)
  * iHappinessPercentPerPopulation / iHealthPercentPerPopulation are percent of the population (CvCity.cpp 8341, 8477)
  * building TechYieldChanges are hundredths (space-city-rebalance memory), wrapped in <TechYield>
  * food eaten = pop * (3.6 + 0.2 * pop)  (getFoodConsumedPerPopulation100: 4 per head, +0.2 per head per citizen)
  * disease, air and water pollution each rise by 1 per citizen per turn (CIV4PropertyInfos.xml,
    PROPERTYSOURCE_ATTRIBUTE_CONSTANT) - hence the population-scaled sinks on the life-support chain
  * iPrereqPopulation is continuous (CvCity::checkBuildings) - a food building must never carry it; the hulls use a
    one-time ConstructCondition instead
"""
import io, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CATS = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']

SCI, ENG, MER, ART, DOC, LAW, INV = ('SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER', 'SPECIALIST_MERCHANT', 'SPECIALIST_ARTIST',
                                     'SPECIALIST_DOCTOR', 'SPECIALIST_LAWYER', 'SPECIALIST_INVESTIGATOR')
CIT = 'SPECIALIST_CITIZEN'
DIS, AIR, WAT, CRI, EDU, TOU = ('PROPERTY_DISEASE', 'PROPERTY_AIR_POLLUTION', 'PROPERTY_WATER_POLLUTION', 'PROPERTY_CRIME',
                                'PROPERTY_EDUCATION', 'PROPERTY_TOURISM')

B = []


def add(key, name, tech, cost, advisor, flavors, sound, pedia, strategy, art, **kw):
    d = dict(key=key, name=name, tech=tech, cost=cost, advisor=advisor, flavors=flavors, sound=sound, pedia=pedia,
             strategy=strategy, art=art)
    d.update(kw)
    B.append(d)


# ------------------------------------------------------------------------------------------------ hulls (food, room)
add('BERNAL_SPHERE', 'Bernal Sphere', 'TECH_PLANETARY_MANUFACTURING', 5255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 9)], 'AS2D_BUILD_SPACEWAY',
    "In 1929 the crystallographer John Desmond Bernal described a hollow sphere some ten miles across, filled with air, in which twenty or thirty thousand people would live weightless: a permanent home in space. Gerard O'Neill's study groups of 1975 shrank the idea to something a first generation could build and set it spinning - a sphere about five hundred metres wide for ten thousand people, turning to give its equator weight, lit by mirrors through windows near its poles, shielded by a shell of lunar slag, with rings of farms stacked at its ends. A sphere is the cheapest shape for holding air, which is why most free cities begin as one.",
    "The first hull of an orbital city: a little food and happiness and room for specialists. Every larger hull needs it. Once Orbital Megastructures is known, new orbital cities are founded with one.",
    ("A polished metal sphere with a band of windows round its equator, a stack of three ring-shaped farm discs at each pole, and two flat mirror rings angled beside it. Black space, the blue limb of Earth in a lower corner.", "steel frame; silver sphere, warm window glow"),
    food=40, happy=2, slots={SCI: 2, ENG: 2, ART: 2}, free_tech='TECH_ORBITAL_MEGASTRUCTURES', asset=6)

add('STANFORD_TORUS', 'Stanford Torus', 'TECH_ORBITAL_FLIGHT', 5955, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 10)], 'AS2D_BUILD_SPACEWAY',
    "The 1975 NASA summer study at Stanford University and Ames Research Center designed a settlement for ten thousand people as a wheel: a tube 130 metres thick bent into a ring 1.8 kilometres across, turning once a minute so that its outer floor has the weight of Earth. A great mirror floating above the hub turns sunlight down through chevron shields that stop cosmic rays but pass light. Inside, the ground curves upward in both directions; farms, houses and a river share one valley. The torus gives up the sphere's economy of air for a floor where every home has full gravity.",
    "Second hull: more food, more specialist slots, and happiness that grows with the population. Needs a Bernal Sphere. With Colony Arcology new orbital cities are founded with one.",
    ("A large wheel seen at three-quarter angle: a thick ring, six thin spokes, a central hub. Above it floats a big tilted oval mirror catching the Sun and throwing a pale beam onto the hub. A small Earth far away.", "steel frame; white ring, golden mirror"),
    food=90, happy=2, happy_pct=4, slots={SCI: 2, ENG: 2, MER: 2, DOC: 2}, req=['BERNAL_SPHERE'], free_tech='TECH_COLONY_ARCOLOGY', asset=6)

add('CYLINDER_ARCHIPELAGO', 'Cylinder Archipelago', 'TECH_ASTEROID_EXTRACTION', 8855, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 12)], 'AS2D_BUILD_SPACEWAY',
    "A single cylinder is a town; a city is many. Once asteroid rock can be delivered by the megaton, hulls are cast in series and flown in formation a few kilometres apart, joined by cable ferries and by nothing else - each with its own spin, its own weather, its own bylaws. Paired cylinders turn in opposite senses so that the pair can keep its long axis toward the Sun without fuel, as O'Neill specified in 1974. Between them hang the farm cylinders, kept at perpetual summer. From a ferry the archipelago is a shoal of bright rods against the dark.",
    "Third hull and the first big step in food, with happiness in proportion to population; its farms improve again with Extraterrestrial Agriculture. Needs a Stanford Torus.",
    ("Five or six slender cylinders, each with three long mirror strips folded out from it like petals, floating in loose parallel formation and receding into the distance. Tiny ferry lights between them, a sun glint on the nearest.", "steel frame; deep blue-black space, silver and pale gold"),
    food=500, tech_food=[('TECH_EXTRATERRESTRIAL_AGRICULTURE', 500)], happy=3, happy_pct=6,
    slots={SCI: 3, ENG: 3, MER: 3, ART: 3}, req=['STANFORD_TORUS'], asset=10)

add('HABITAT_CONSTELLATION', 'Habitat Constellation', 'TECH_COLONY_ARCOLOGY', 16255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 14)], 'AS2D_BUILD_SPACEWAY',
    "With arcology methods carried into orbit, hulls stop being separate projects. Yards turn out cylinders the way a mill turns out sheet, and the city becomes a constellation: hundreds of worlds on shared orbits, arranged in shells so that none shades another, their waste heat carried off by radiators the size of counties. Traffic control, the air accounts and the school calendar are run for the whole constellation; everything else is local. A citizen can change climate, language and gravity by taking a twenty-minute ferry.",
    "Fourth hull, a megastructure: several thousand food and happiness in proportion to population. Needs a Cylinder Archipelago, and the city must keep more than 100 people until the hull is finished.",
    ("Dozens of small habitats - short cylinders and little spheres - arranged in two concentric spiral shells around one bright central hub station, like a constellation drawn in lights; faint thin lines link neighbours.", "steel frame; indigo background, white and amber points"),
    food=2500, happy=4, happy_pct=8, slots={SCI: 4, ENG: 4, MER: 4, ART: 4}, req=['CYLINDER_ARCHIPELAGO'], pop_gt=100, asset=20)

add('HABITAT_BELT', 'Habitat Belt', 'TECH_PLANET_CRACKING', 24255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 16)], 'AS2D_BUILD_SPACEWAY',
    "When whole planetoids can be taken apart, mass stops being the limit. The belt is what follows: a band of habitats sharing one orbit, so many that from far off they merge into a thin bright ring. Each hull is still only a few kilometres of steel and soil, built to designs centuries old; the novelty is number. The rubble of one mid-sized asteroid, spun into cylinders, has floor enough for a population larger than the Earth's. The belt is shepherded like a planetary ring, its members nudged by light pressure on their mirrors so that none drifts into a neighbour.",
    "Fifth hull: more food again and room for hundreds more citizens. Needs a Habitat Constellation, and the city must keep more than 160 people until the hull is finished.",
    ("A great arc of countless tiny bright habitats curving across the whole picture round a small distant sun, like a planetary ring made of separate points; the three nearest are resolved as cylinders with mirror petals.", "steel frame; black space, the arc in warm white"),
    food=4500, happy=5, happy_pct=10, slots={SCI: 5, ENG: 5, MER: 5, ART: 5}, req=['HABITAT_CONSTELLATION'], pop_gt=160, asset=20)

add('SUNWARD_HABITAT_SHELL', 'Sunward Habitat Shell', 'TECH_ASTROENGINEERING', 36255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 18)], 'AS2D_BUILD_SPACEWAY',
    "The last hull is not a thing but a place: a share of the swarm itself. Collectors that drink the Sun are followed sunward by the people who tend them, and their habitats take station among the mirrors in a shell that slowly thickens round the star. Light that would have fallen on nothing lights farms instead. Seen from the old worlds the Sun dims by a hair in a band along the ecliptic; seen from inside the shell the sky is full of neighbours. A city that reaches this stage counts its people as worlds once counted nations.",
    "Final hull: enormous food, more with Stellar Engine and again with the last technology. Needs a Habitat Belt and a Swarm Collector Station, and the city must keep more than 220 people until the hull is finished.",
    ("The Sun large at the left, partly veiled by a curved lattice of countless small dark plates and specks (a segment of a shell around it). In the right foreground one cylinder habitat with mirror petals, lit hard from the left.", "steel frame; orange-white sun, dark plates, long shadows"),
    food=4000, tech_food=[('TECH_STELLAR_ENGINE', 3000), ('TECH_KARDASHEV_ASCENSION', 10000)], happy=6, happy_pct=12,
    slots={SCI: 6, ENG: 6, MER: 6, ART: 6}, req=['HABITAT_BELT'], req_live=['BUILDING_SWARM_COLLECTOR'], pop_gt=220, asset=20)

# ------------------------------------------------------------------------------------------------ life support (health)
add('SLAG_SHIELD_SHELL', 'Slag Shield Shell', 'TECH_PLANETARY_EXTRACTION', 4755, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 8)], 'AS2D_BUILD_FACTORY',
    "Free space is a radiation field. Cosmic rays and solar storms would give anyone living behind thin walls a lethal dose within a few years, and the only cheap answer is mass: about four and a half tonnes over every square metre. O'Neill's teams proposed the tailings of lunar ore - glassy slag left when the metal has been taken - packed into a stationary shell around the spinning hull, so that the shield need not carry its own weight. It is the dullest structure in a habitat and outweighs all the rest together.",
    "Health for an orbital city - a fixed amount and a share that grows with population - and a brake on disease. First link of the life-support chain. Once Orbital Megastructures is known, new orbital cities are founded with one.",
    ("Cutaway: a bright spinning ring habitat nested inside a thick rough grey-brown shell of rubble; one quarter of the shell is cut away to show the hull within. Faint pale streaks (radiation) arrive from the upper left and stop at the shell.", "steel frame; dull brown shell, bright interior"),
    health=3, health_pct=4, props=[(DIS, 'const', -15)], free_tech='TECH_ORBITAL_MEGASTRUCTURES', asset=6)

add('RADIATOR_VANE_ARRAY', 'Radiator Vane Array', 'TECH_PHOTON_THERMODYNAMICS', 5355, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 8)], 'AS2D_BUILD_FACTORY',
    "A habitat can always get more sunlight; what it cannot do is shed heat except by glowing it away. Every watt that enters as light must leave as infrared from a surface at room temperature, and that sets the size of a city more surely than its walls do. Radiators are therefore the largest things the inhabitants ever build: vanes of tube and sheet filled with ammonia, held edge-on to the Sun, tens of square metres for each person. Engineers judge a habitat by its vanes the way sailors judge a ship by her rig.",
    "Health in proportion to population, and clean air: it removes air pollution as fast as the citizens make it. Needs a Slag Shield Shell. With Colony Arcology new orbital cities are founded with one.",
    ("A small habitat hub at the centre of a huge fan of long flat radiator vanes, like the feathers of a spread wing, glowing dull red-orange at their roots and fading to black at the tips; a white sun at the far left, the vanes edge-on to it.", "steel frame; black background, ember reds"),
    health=1, health_pct=6, props=[(AIR, 'pop', -1)], req=['SLAG_SHIELD_SHELL'], free_tech='TECH_COLONY_ARCOLOGY', asset=6)

add('COMET_CISTERN', 'Comet Cistern', 'TECH_KUIPER_BELT_EXPLORATION', 6555, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 9)], 'AS2D_BUILD_AQUEDUCT',
    "Water is shielding, air, propellant and crop all at once, and the inner system is short of it. A habitat that means to grow buys a comet. A captured nucleus a few kilometres across, wrapped in reflective film so that it does not boil away, is parked beside the city and tapped for a century: water for the farms, nitrogen and carbon for soil and air, and ice left over to hang in the shield. Citizens who have never seen rain speak of the cistern the way river peoples speak of the river.",
    "Health in proportion to population, some food, and clean water: it removes water pollution as fast as the citizens make it. Needs a Radiator Vane Array.",
    ("A dark irregular comet nucleus wrapped in a silvery net of foil, with three pipes leading from it to a small ring habitat at the lower right; a faint blue-white haze of vapour around the nucleus, stars behind.", "steel frame; silver foil, pale blue vapour"),
    food=60, health=2, health_pct=8, props=[(WAT, 'pop', -1)], req=['RADIATOR_VANE_ARRAY'], asset=10)

add('WILDERNESS_CYLINDER', 'Wilderness Cylinder', 'TECH_ASTROECOLOGY', 12255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 10), ('FLAVOR_CULTURE', 4)], 'AS2D_BUILD_ARBORETUM',
    "Not every hull is for people. Ecologists of the orbital cities learned early that a biosphere of a few crops and their keepers is brittle, and that the cure is room given over to things nobody planted on purpose. A wilderness cylinder holds forest, marsh and open water with no inhabitants but wardens; its air and water are exchanged with the city's, and its ten thousand species do quietly what machines do at great expense. It is also where citizens go to be somewhere that was not designed.",
    "Health in proportion to population, happiness and culture, and a living check on disease that grows with the city. Needs a Comet Cistern.",
    ("Inside a cylinder: forest and marsh covering the ground, which curves up on the left and right and meets overhead; a lake in the middle distance, a bright line of light along the axis, a flight of birds. No buildings at all.", "steel frame; lush greens, blue haze with distance"),
    health=2, health_pct=10, happy=4, commerce=[0, 0, 20, 0], props=[(DIS, 'pop', -1), (AIR, 'const', -30)], req=['COMET_CISTERN'], asset=14)

add('ECOPOIESIS_CORE', 'Ecopoiesis Core', 'TECH_ECOSYNTHESIS', 15255, 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 12)], 'AS2D_BUILD_GREENHOUSE',
    "Ecopoiesis - the making of a home - is the word for starting a living system where there was none. By the time whole ecosystems can be written to order, a city no longer nurses the fragile descendant of an Earth farm; it runs a designed biosphere whose every cycle of carbon, nitrogen and water closes on itself. The core is the reference copy and the control room: seed vaults, culture tanks and the models that say what a billion people can breathe. Nothing leaves the city as waste any more, because nothing in it is.",
    "Last link of the life-support chain: health in proportion to population, and disease, air pollution and water pollution removed in step with the number of citizens. Needs a Wilderness Cylinder.",
    ("A glowing green sphere - a miniature living world - held in a ring-shaped machine cradle; three curved pipes loop out of the cradle and back into it, one blue, one green, one amber. Dark interior backdrop with soft reflections.", "steel frame; emerald glow on dark teal"),
    health=3, health_pct=12, props=[(DIS, 'pop', -1), (AIR, 'pop', -1), (WAT, 'pop', -1)], req=['WILDERNESS_CYLINDER'], asset=14)

# ------------------------------------------------------------------------------------------------ work (production per citizen)
add('SPINDLE_WORKSHOPS', 'Spindle Workshops', 'TECH_AUTOMATED_ROBOTICS', 4955, 'ADVISOR_ECONOMY', [('FLAVOR_PRODUCTION', 9)], 'AS2D_BUILD_FACTORY',
    "The axis of a spinning habitat is the one place in it with no weight, and industry moves there at once. Along the spindle, workshops handle loads no crane could lift in gravity, melt metal without crucibles and pass finished parts straight out through the hub airlock. Because a workshop needs hands and eyes more than it needs floor, the spindle is where a growing population first becomes an asset instead of a cost: every new arrival is another shift.",
    "Production from every citizen: the larger the city, the more it makes. First of the three work districts. With Planet Cracking new orbital cities are founded with one.",
    ("Looking down the axis of a cylinder habitat: a central truss spindle with box-shaped workshops clustered along it, two robot arms, a white welding spark with a small glow; the inhabited landscape curves all around the edge of the picture.", "steel frame; grey-blue machinery, one hot spark"),
    ypp=[0, 100, 0], slots={ENG: 3}, free_tech='TECH_PLANET_CRACKING', asset=6)

add('ZERO_G_ASSEMBLY_HALLS', 'Zero-G Assembly Halls', 'TECH_MEGASTRUCTURE_ENGINEERING', 6955, 'ADVISOR_ECONOMY', [('FLAVOR_PRODUCTION', 11)], 'AS2D_BUILD_FACTORY',
    "A megastructure is assembled, not built: millions of identical members brought together by crews who think in three dimensions. The assembly halls are pressurised volumes large enough to hold a ship's frame, where riggers in free fall and their machines work around the clock. An Earth shipyard was limited by its slipways; a hall is limited only by how many trained people the city can put into it.",
    "A larger share of production from every citizen. Needs Spindle Workshops.",
    ("The inside of an enormous hall: a triangulated truss frame half assembled in the middle, small floating figures and two tugs with thruster glints around it, and a great circular door standing open to black space with stars.", "steel frame; cool white work lights, yellow truss"),
    ypp=[0, 300, 0], slots={ENG: 4}, req=['SPINDLE_WORKSHOPS'], asset=10)

add('SWARM_FABRICATION_COMMONS', 'Swarm Fabrication Commons', 'TECH_MOLECULAR_ASSEMBLY', 13255, 'ADVISOR_ECONOMY', [('FLAVOR_PRODUCTION', 14)], 'AS2D_BUILD_NANOFACTORY',
    "When matter can be assembled molecule by molecule, the factory disappears into the furniture. The commons is the shared pool of assemblers, feedstock and designs on which every citizen may draw; what a person can make is bounded by imagination and by the city's mass budget, not by employment. Output is counted as it was in the workshops, per head - only the figure is now very large.",
    "The greatest production per citizen. Needs Zero-G Assembly Halls.",
    ("A cloud of tiny glowing motes condensing into a half-finished object - a large gear wheel, solid on the left and still a swarm of sparks on the right - above a ring of six feedstock tanks.", "steel frame; teal motes, golden finished metal"),
    ypp=[0, 600, 0], slots={ENG: 6}, req=['ZERO_G_ASSEMBLY_HALLS'], asset=14)

# ------------------------------------------------------------------------------------------------ minds (research per citizen)
add('RING_COLLEGES', 'Ring Colleges', 'TECH_ADVANCED_COMPUTERS', 5155, 'ADVISOR_SCIENCE', [('FLAVOR_SCIENCE', 9)], 'AS2D_BUILD_UNIVERSITY',
    "A habitat of ten thousand has no room for a population that cannot mend an air plant, and schooling in orbit is accordingly long and universal. The colleges occupy a whole arc of the ring: lecture terraces, laboratories with windows on vacuum, a library that is also the backup of the city's operating manuals. Research is a by-product of teaching everyone, and it grows with the number taught.",
    "Research from every citizen. First of the three districts of the mind. With Planet Cracking new orbital cities are founded with one.",
    ("Terraced college buildings with colonnades on a ring floor that curves up to the left and right; in the centre a domed library, behind it a tall window full of stars. Warm lamplight in the windows.", "steel frame; sandstone and warm light against starry blue"),
    cpp=[0, 100, 0, 0], slots={SCI: 3}, props=[(EDU, 'const', 10)], free_tech='TECH_PLANET_CRACKING', asset=6)

add('FREEFALL_INSTITUTES', 'Freefall Institutes', 'TECH_WHOLE_BRAIN_EMULATION', 7255, 'ADVISOR_SCIENCE', [('FLAVOR_SCIENCE', 11)], 'AS2D_BUILD_LABORATORY',
    "Minds that can be copied, paused and run in parallel do not need lecture halls, but they still need each other. The institutes gather embodied scholars and emulated ones around problems too large for either: a seminar may hold forty people and four thousand instances. Because an emulation counts as a citizen and thinks as one, the city's research rises with its census as directly as its appetite for power.",
    "A larger share of research from every citizen, and education that keeps pace with the population. Needs Ring Colleges.",
    ("A spherical chamber: six weightless scholars floating around a large glowing lattice of nodes and links, some of the figures drawn as pale translucent silhouettes (the emulated ones).", "steel frame; violet-blue chamber, white-gold lattice"),
    cpp=[0, 200, 0, 0], slots={SCI: 4}, props=[(EDU, 'pop', 1)], req=['RING_COLLEGES'], asset=10)

add('SWARM_ACADEMY', 'Swarm Academy', 'TECH_STELLAR_COMPUTING', 14855, 'ADVISOR_SCIENCE', [('FLAVOR_SCIENCE', 14)], 'AS2D_BUILD_LABORATORY',
    "At the scale of a swarm, science is done by populations. The academy is the protocol by which a billion people and the thinking machines among them pose questions, divide them, check one another and remember the answers - a university with the membership of a species. Its campus is wherever its members are; its one great building is the archive, kept cold in the shadow of the collectors.",
    "The greatest research per citizen, and a second measure of education that grows with the city. Needs Freefall Institutes.",
    ("A dark monolithic archive block floating in space, edge-lit, with thin bright beams of light fanning out from it to a dozen small habitats scattered around the picture.", "steel frame; cold blue-white beams on black"),
    cpp=[0, 400, 0, 0], slots={SCI: 6}, props=[(EDU, 'pop', 1)], req=['FREEFALL_INSTITUTES'], asset=14)

# ------------------------------------------------------------------------------------------------ markets (gold per citizen)
add('RING_BAZAAR', 'Ring Bazaar', 'TECH_MEGACORPORATIONS', 4855, 'ADVISOR_ECONOMY', [('FLAVOR_GOLD', 9)], 'AS2D_BUILD_MARKETPLACE',
    "Everything in a habitat was brought there or grown there, so everything has a price and a pedigree. The bazaar is the stretch of the main concourse where both are argued over: lunar titanium, orbital glass, strawberries, hours of an engineer's time, cubic metres of shielded storage. Chartered companies keep their counting-houses on the mezzanine. Trade here is not the surplus of the city but its metabolism, and it thickens with every new household.",
    "Gold from every citizen. First of the three market districts. With Planet Cracking new orbital cities are founded with one.",
    ("A market concourse curving upward into the distance: stalls with striped awnings on both sides, stacked crates, hanging lamps, the silhouettes of a crowd.", "steel frame; lantern golds and reds"),
    cpp=[100, 0, 0, 0], slots={MER: 3}, free_tech='TECH_PLANET_CRACKING', asset=6)

add('INTER_HABITAT_EXCHANGE', 'Inter-Habitat Exchange', 'TECH_KNOWLEDGE_MERCANTILISM', 7455, 'ADVISOR_ECONOMY', [('FLAVOR_GOLD', 11)], 'AS2D_BUILD_MARKETPLACE',
    "Once ideas are goods, the busiest cargo between hulls weighs nothing. The exchange clears designs, licences and futures among the habitats of the constellation and beyond, and its floor - a sphere with traders standing on every inner surface - has no up. A city's weight in the exchange is the number of its people: each is a customer, an inventor and a share of the collateral.",
    "A larger share of gold from every citizen and an extra trade route (an orbital city trades only with cities joined to it by trajectory routes). Needs a Ring Bazaar.",
    ("A spherical trading floor seen from inside: small figures standing all over the inner surface, heads toward the centre, where a cluster of glowing panels floats.", "steel frame; gold and amber on dark bronze"),
    cpp=[200, 0, 0, 0], slots={MER: 4}, trade=1, req=['RING_BAZAAR'], asset=10)

add('SWARM_BOURSE', 'Swarm Bourse', 'TECH_CLOSED_ECONOMIES', 12455, 'ADVISOR_ECONOMY', [('FLAVOR_GOLD', 14)], 'AS2D_BUILD_MARKETPLACE',
    "A closed economy wastes nothing and so must price everything, down to the heat a citizen sheds. The bourse is where the swarm keeps those accounts: energy, mass, air and attention traded in one book across every habitat of the nation. It replaced money with something stranger and steadier. A treasurer of the old world would recognise only the principle - that wealth is people who trust one another's ledgers.",
    "The greatest gold per citizen. Needs an Inter-Habitat Exchange.",
    ("A great abacus hanging in space in front of the Sun: a frame of thin wires strung with glowing beads, some of the beads drawn as tiny habitats.", "steel frame; orange sun disc, black frame, golden beads"),
    cpp=[400, 0, 0, 0], slots={MER: 6}, req=['INTER_HABITAT_EXCHANGE'], asset=14)

# ------------------------------------------------------------------------------------------------ culture (per citizen)
add('SUNWARD_PROMENADE', 'Sunward Promenade', 'TECH_TRANSHUMAN_LIFESTYLE', 6055, 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 10)], 'AS2D_BUILD_COLOSSEUM',
    "Every habitat has one street that faces the windows. On the promenade the mirrored Sun comes up along the floor instead of over it, and the city turns out at that hour to walk, to be seen and to argue about art. Galleries, theatres and cafes take the sunward frontage; rents there pay for half the city's orchestras. Visitors from planets find the promenade the first place that makes a habitat feel like a city rather than a ship.",
    "Culture from every citizen, with happiness. First of the cultural districts.",
    ("An elegant boulevard with a row of trees and lamp posts running beside a long window wall; through the windows a low mirrored sun throws long golden light across the paving; a few strolling figures.", "steel frame; gold light, long shadows"),
    cpp=[0, 0, 100, 0], happy=2, slots={ART: 3}, props=[(TOU, 'const', 5)], asset=10)

add('AXIAL_PARK', 'Axial Park', 'TECH_WEIGHTLESS_FLIGHT', 6755, 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 10), ('FLAVOR_GROWTH', 4)], 'AS2D_BUILD_COLOSSEUM',
    "Halfway to the axis of a habitat weight falls to a tenth, and at the axis it is gone. The park is laid out along that centreline: nets, perches and a kilometre of open air where citizens strap on wings and fly under their own power, as O'Neill promised in 1976 that they would. Children learn to fly before they can swim. The games invented there - and the ballet - exist nowhere else in the Solar System.",
    "Culture from every citizen, with happiness and health.",
    ("Three human figures with large strapped-on wings flying in the open middle of a cylinder habitat; the green landscape curves all the way round them, a bright sunline runs along the axis behind.", "steel frame; bright sky blue and green, white wings"),
    cpp=[0, 0, 150, 0], happy=3, health=2, props=[(TOU, 'const', 8)], asset=10)

add('FESTIVAL_OF_A_THOUSAND_HULLS', 'Festival of a Thousand Hulls', 'TECH_CULTURAL_EVOLUTION', 12755, 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 14)], 'AS2D_BUILD_COLOSSEUM',
    "Once a year by the old calendar every habitat of the nation turns its mirrors a few degrees and for one night becomes a lantern. The festival began as a navigation drill and became the high holiday of the orbital peoples: processions through the docking tubes, regattas of light sails, and at midnight a wave of reflected sunlight passed from hull to hull round the whole belt, visible from Earth without a telescope. Its size is its meaning - nobody celebrates it alone.",
    "The greatest culture per citizen and much happiness. Needs a Sunward Promenade.",
    ("Night in space: a chain of habitat cylinders receding into the distance, each one blazing like a lantern with a star-shaped flare; two small triangular light sails cross the foreground.", "steel frame; deep violet night, warm white and rose flares"),
    cpp=[0, 0, 300, 0], happy=5, slots={ART: 4}, props=[(TOU, 'const', 20)], req=['SUNWARD_PROMENADE'], asset=14)

# ------------------------------------------------------------------------------------------------ civic
add('HABITAT_ASSEMBLY_HALL', 'Habitat Council Hall', 'TECH_BINARY_LEGISLATION', 6355, 'ADVISOR_ECONOMY', [('FLAVOR_GOLD', 6), ('FLAVOR_GROWTH', 4)], 'AS2D_BUILD_COURTHOUSE',
    "A habitat is the most governed place people have ever lived: air, water and spin are public works, and a mistake in any of them is everyone's last. The council hall is where that is kept honest. Its chamber seats the elected wardens of every sector, and its ledgers - the air accounts, the structural surveys, the votes - are open to any citizen at any hour. Orbital constitutions differ wildly; nearly all begin with the same sentence about the right to breathe.",
    "Lower maintenance and crime control that grows with the city: it removes crime in step with the number of citizens. In games played with the Revolutions option it also steadies the city's loyalty.",
    ("A circular council chamber: tiers of seats around a central round table, and above it a domed skylight full of stars.", "steel frame; blue-grey stone, soft white light from above"),
    maint=-15, revidx=-5, slots={LAW: 3}, props=[(CRI, 'pop', -1)], asset=10)

add('HULL_WARDEN_NETWORK', 'Hull Warden Network', 'TECH_MOLECULAR_SCANNING', 8255, 'ADVISOR_MILITARY', [('FLAVOR_ESPIONAGE', 10)], 'AS2D_BUILD_COMMAND_BUNKER',
    "The wardens began as the people who walk the hull looking for leaks, and never lost the habit of knowing everything. With molecular sensing in every air return, a warden's console shows a pressure loss, a chemical spill or a stranger's unlicensed reactor in the same glance. Citizens accept it as sailors accept a watch; outsiders call it the most thorough police in history. Both are right.",
    "Espionage from every citizen, and crime removed in step with the number of citizens.",
    ("A curved section of habitat hull drawn as a dark arc studded with small glowing sensor nodes; thin teal scanning beams sweep from the nodes; in the foreground the silhouette of one warden at a round console.", "steel frame; teal on near-black"),
    cpp=[0, 0, 0, 100], slots={INV: 3}, props=[(CRI, 'pop', -1)], asset=10)

add('HABITAT_LEAGUE_CHAMBER', 'Habitat League Chamber', 'TECH_COLONY_GOVERNANCE', 12955, 'ADVISOR_ECONOMY', [('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 4)], 'AS2D_BUILD_COURTHOUSE',
    "No orbital city is self-sufficient and none wants a master. The league is the answer the free cities found: a standing congress of habitats that settles orbits, air debts and the duty to rescue a neighbour, and speaks for the hulls in the councils of the worlds. Its chamber moves from member to member; to host it marks a habitat as one of the capitals of space.",
    "Lower maintenance, happiness, more Great People, and a third measure of crime control that grows with the city. Needs a Habitat Council Hall.",
    ("A large round table with many seats inside a transparent dome; outside the dome a dozen habitats of different shapes hang in space; coloured pennants stand round the table.", "steel frame; clear dome, pennants in several colours"),
    maint=-20, happy=3, gpp_mod=25, slots={LAW: 4}, props=[(CRI, 'pop', -1)], req=['HABITAT_ASSEMBLY_HALL'], asset=14)

# ------------------------------------------------------------------------------------------------ citizens
add('OPEN_WORKSHOPS', 'Open Workshops', 'TECH_PERSONAL_ROBOTS', 5655, 'ADVISOR_ECONOMY', [('FLAVOR_PRODUCTION', 8)], 'AS2D_BUILD_FACTORY',
    "Cheap robots made every pair of hands a foreman's. The open workshops are tool libraries with benches attached: any citizen without an assigned post can walk in, take a team of machines and make something the city needs. Economists were surprised by how much gets made. In a habitat nobody is idle for long - there is always a list.",
    "Every Engineer working in this city gives one more production, and so does every ordinary Citizen without a post.",
    ("A workbench with tools hung on a board behind it, two small helper robots and one human figure at work; a wide shutter stands open onto a habitat street.", "steel frame; workshop browns, bright tool highlights"),
    citizen_y=[0, 1, 0], spec_y={ENG: [0, 1, 0]}, asset=6)

add('VOCATION_EXCHANGE', 'Vocation Exchange', 'TECH_TRANSHUMANISM', 7655, 'ADVISOR_ECONOMY', [('FLAVOR_SCIENCE', 6), ('FLAVOR_GOLD', 6)], 'AS2D_BUILD_UNIVERSITY',
    "When bodies and minds can be refitted for a task, a trade is no longer a lifetime's commitment. The exchange matches citizens to the work the city lacks this season - reef tending, hull survey, tutoring - and arranges the training or the augmentation. It keeps the specialist rolls full and gives everyone else a reason to be curious.",
    "Gold and research from every citizen of this city; every Scientist, Merchant and Artist working here gives one more of what they make, and there are more specialist slots of four kinds.",
    ("A hall with four tall arched doorways side by side, each marked above by a simple emblem - a flask, a gear, a coin, a lyre - and a few figures choosing between them.", "steel frame; four doorways lit in four colours"),
    cpp=[50, 50, 0, 0], spec_c={SCI: [0, 1, 0, 0], MER: [1, 0, 0, 0], ART: [0, 0, 1, 0]}, slots={SCI: 4, ENG: 4, MER: 4, ART: 4}, asset=10)

add('POSTHUMAN_GUILDS', 'Posthuman Guilds', 'TECH_POSTHUMANISM', 13655, 'ADVISOR_ECONOMY', [('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 6)], 'AS2D_BUILD_FACTORY',
    "The oldest institutions of the orbital cities are the newest in form. A guild is a lineage of skill - riggers, gardeners, air-makers - whose members may be born, built or copied, and who hold their craft in common across centuries and bodies. Membership is the one honour a habitat cannot inherit or buy. The guilds turn a population into a workforce without ever issuing an order.",
    "Every Engineer, Scientist, Merchant and Artist working in this city gives one more of what they make, on top of Open Workshops and the Vocation Exchange. Needs Open Workshops.",
    ("Three guild banners hanging in a hall, bearing a gear, a leaf and a flame; beneath them three figures stand together: a human, a robot and a glowing translucent silhouette.", "steel frame; rich banner colours, dark hall"),
    spec_y={ENG: [0, 1, 0]}, spec_c={SCI: [0, 1, 0, 0], MER: [1, 0, 0, 0], ART: [0, 0, 1, 0]},
    req=['OPEN_WORKSHOPS'], asset=14)


# ================================================================================================ writers
def T(n):
    return '\t' * n


def spec_tables(d):
    """Per-city specialist bonuses of a building: ([(specialist, [food, production, commerce])], [(specialist, [gold,
    research, culture, espionage])]).  `citizen_y` / `citizen_c` are the plain Citizen; `spec_y` / `spec_c` name others."""
    ly, lc = [], []
    if d.get('citizen_y'):
        ly.append((CIT, d['citizen_y']))
    if d.get('citizen_c'):
        lc.append((CIT, d['citizen_c']))
    for sp in (SCI, ENG, MER, ART, DOC, LAW, INV):
        if sp in d.get('spec_y', {}):
            ly.append((sp, d['spec_y'][sp]))
        if sp in d.get('spec_c', {}):
            lc.append((sp, d['spec_c'][sp]))
    return ly, lc


def xml_building(d):
    t = 'BUILDING_HZ_' + d['key']
    L = []
    a = L.append
    a(T(2) + '<BuildingInfo>')
    a(T(3) + '<Type>%s</Type>' % t)
    a(T(3) + '<Description>TXT_KEY_%s</Description>' % t)
    a(T(3) + '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a(T(3) + '<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a(T(3) + '<Advisor>%s</Advisor>' % d['advisor'])
    a(T(3) + '<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    a(T(3) + '<PrereqTech>%s</PrereqTech>' % d['tech'])
    a(T(3) + '<iCost>%d</iCost>' % d['cost'])
    for m in ('Size', 'Count', 'Materials', 'Complexity'):
        a(T(3) + '<iCost%sModifier>1</iCost%sModifier>' % (m, m))
    a(T(3) + '<iHurryCostModifier>10000</iHurryCostModifier>')
    a(T(3) + '<iConquestProb>66</iConquestProb>')
    a(T(3) + '<MapCategoryTypes>')
    for c in CATS:
        a(T(4) + '<MapCategoryType>%s</MapCategoryType>' % c)
    a(T(3) + '</MapCategoryTypes>')
    reqs = ['BUILDING_HZ_' + r for r in d.get('req', [])] + d.get('req_live', [])
    if reqs:
        a(T(3) + '<PrereqInCityBuildings>')
        for r in reqs:
            a(T(4) + '<BuildingType>%s</BuildingType>' % r)
        a(T(3) + '</PrereqInCityBuildings>')
    if d.get('pop_gt'):
        a(T(3) + '<ConstructCondition>')
        a(T(4) + '<Greater>')
        a(T(5) + '<AttributeType>ATTRIBUTE_POPULATION</AttributeType>')
        a(T(5) + '<Constant>%d</Constant>' % d['pop_gt'])
        a(T(4) + '</Greater>')
        a(T(3) + '</ConstructCondition>')
    if d.get('free_tech'):
        a(T(3) + '<NewCityFree>')
        a(T(4) + '<Has>')
        a(T(5) + '<GOMType>GOM_TECH</GOMType>')
        a(T(5) + '<ID>%s</ID>' % d['free_tech'])
        a(T(4) + '</Has>')
        a(T(3) + '</NewCityFree>')
    if d.get('health'):
        a(T(3) + '<iHealth>%d</iHealth>' % d['health'])
    if d.get('happy'):
        a(T(3) + '<iHappiness>%d</iHappiness>' % d['happy'])
    if d.get('health_pct'):
        a(T(3) + '<iHealthPercentPerPopulation>%d</iHealthPercentPerPopulation>' % d['health_pct'])
    if d.get('happy_pct'):
        a(T(3) + '<iHappinessPercentPerPopulation>%d</iHappinessPercentPerPopulation>' % d['happy_pct'])
    if d.get('maint'):
        a(T(3) + '<iMaintenanceModifier>%d</iMaintenanceModifier>' % d['maint'])
    if d.get('revidx'):
        a(T(3) + '<iRevIdxLocal>%d</iRevIdxLocal>' % d['revidx'])
    if d.get('gpp_mod'):
        a(T(3) + '<iGreatPeopleRateModifier>%d</iGreatPeopleRateModifier>' % d['gpp_mod'])
    if d.get('trade'):
        a(T(3) + '<iTradeRoutes>%d</iTradeRoutes>' % d['trade'])
    a(T(3) + '<iAsset>%d</iAsset>' % d.get('asset', 6))
    a(T(3) + '<fVisibilityPriority>1</fVisibilityPriority>')
    if d.get('food') or d.get('prod'):
        a(T(3) + '<YieldChanges>')
        for v in (d.get('food', 0), d.get('prod', 0), 0):
            a(T(4) + '<iYield>%d</iYield>' % v)
        a(T(3) + '</YieldChanges>')
    if d.get('ypp'):
        a(T(3) + '<YieldPerPopChanges>')
        for v in d['ypp']:
            a(T(4) + '<iYield>%d</iYield>' % v)
        a(T(3) + '</YieldPerPopChanges>')
    if d.get('tech_food'):
        a(T(3) + '<TechYieldChanges>')
        for tech, amt in d['tech_food']:
            a(T(4) + '<TechYieldChange>')
            a(T(5) + '<PrereqTech>%s</PrereqTech>' % tech)
            a(T(5) + '<TechYield>')
            a(T(6) + '<iYield>%d</iYield>' % (amt * 100))
            a(T(5) + '</TechYield>')
            a(T(4) + '</TechYieldChange>')
        a(T(3) + '</TechYieldChanges>')
    if d.get('commerce'):
        a(T(3) + '<CommerceChanges>')
        for v in d['commerce']:
            a(T(4) + '<iCommerce>%d</iCommerce>' % v)
        a(T(3) + '</CommerceChanges>')
    if d.get('cpp'):
        a(T(3) + '<CommercePerPopChanges>')
        for v in d['cpp']:
            a(T(4) + '<iCommerce>%d</iCommerce>' % v)
        a(T(3) + '</CommercePerPopChanges>')
    if d.get('slots'):
        a(T(3) + '<SpecialistCounts>')
        for s in (SCI, ENG, MER, ART, DOC, LAW, INV):
            if s in d['slots']:
                a(T(4) + '<SpecialistCount>')
                a(T(5) + '<SpecialistType>%s</SpecialistType>' % s)
                a(T(5) + '<iSpecialistCount>%d</iSpecialistCount>' % d['slots'][s])
                a(T(4) + '</SpecialistCount>')
        a(T(3) + '</SpecialistCounts>')
    ly, lc = spec_tables(d)
    if ly:
        a(T(3) + '<LocalSpecialistYieldChanges>')
        for sp, vals in ly:
            a(T(4) + '<LocalSpecialistYieldChange>')
            a(T(5) + '<SpecialistType>%s</SpecialistType>' % sp)
            a(T(5) + '<YieldChanges>')
            for v in vals:
                a(T(6) + '<iYield>%d</iYield>' % v)
            a(T(5) + '</YieldChanges>')
            a(T(4) + '</LocalSpecialistYieldChange>')
        a(T(3) + '</LocalSpecialistYieldChanges>')
    if lc:
        a(T(3) + '<LocalSpecialistCommerceChanges>')
        for sp, vals in lc:
            a(T(4) + '<LocalSpecialistCommerceChange>')
            a(T(5) + '<SpecialistType>%s</SpecialistType>' % sp)
            a(T(5) + '<CommerceChanges>')
            for v in vals:
                a(T(6) + '<iCommerce>%d</iCommerce>' % v)
            a(T(5) + '</CommerceChanges>')
            a(T(4) + '</LocalSpecialistCommerceChange>')
        a(T(3) + '</LocalSpecialistCommerceChanges>')
    if d.get('props'):
        a(T(3) + '<PropertyManipulators>')
        for prop, mode, v in d['props']:
            a(T(4) + '<PropertySource>')
            a(T(5) + '<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>')
            a(T(5) + '<PropertyType>%s</PropertyType>' % prop)
            if mode == 'const':
                a(T(5) + '<iAmountPerTurn>%d</iAmountPerTurn>' % v)
            else:
                a(T(5) + '<iAmountPerTurn>')
                a(T(6) + '<Mult>')
                a(T(7) + '<AttributeType>ATTRIBUTE_POPULATION</AttributeType>')
                a(T(7) + '<Constant>%d</Constant>' % v)
                a(T(6) + '</Mult>')
                a(T(5) + '</iAmountPerTurn>')
            a(T(4) + '</PropertySource>')
        a(T(3) + '</PropertyManipulators>')
    a(T(3) + '<ConstructSound>%s</ConstructSound>' % d['sound'])
    a(T(3) + '<Flavors>')
    for f, v in d['flavors']:
        a(T(4) + '<Flavor>')
        a(T(5) + '<FlavorType>%s</FlavorType>' % f)
        a(T(5) + '<iFlavor>%d</iFlavor>' % v)
        a(T(4) + '</Flavor>')
    a(T(3) + '</Flavors>')
    a(T(2) + '</BuildingInfo>')
    return '\n'.join(L)


def check_ascii(s, where):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as e:
        raise SystemExit('non-ASCII in %s: %r' % (where, s[max(0, e.start - 20):e.start + 20]))
    for ch in '%<>&':
        if ch in s:
            raise SystemExit('forbidden character %r in %s' % (ch, where))


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)
    print('wrote %s (%d bytes)' % (os.path.relpath(path, OUT), len(text)))


def pop_for(food):
    # pop * (3.6 + 0.2 pop) = food
    return (-3.6 + math.sqrt(3.6 * 3.6 + 0.8 * food)) / 0.4


def main():
    keys = [d['key'] for d in B]
    assert len(keys) == len(set(keys))
    for d in B:
        for r in d.get('req', []):
            assert r in keys, (d['key'], r)
        check_ascii(d['name'], d['key'] + ' name')
        check_ascii(d['pedia'], d['key'] + ' pedia')
        check_ascii(d['strategy'], d['key'] + ' strategy')
        check_ascii(d['art'][0] + d['art'][1], d['key'] + ' art')
        n = len(d['pedia'].split())
        assert 55 <= n <= 165, (d['key'], n)
        assert d['cost'] % 100 == 55, d['key']
    x = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch OH (round 3 "Orbitals"): habitat hulls, life support and per-citizen districts of orbital cities. Generated by staging/OH/_work/gen_oh.py -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         T(1) + '<BuildingInfos>']
    for d in B:
        x.append(xml_building(d))
    x += [T(1) + '</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_OH_CIV4BuildingInfos.xml'), '\n'.join(x))

    g = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for d in B:
        t = 'BUILDING_HZ_' + d['key']
        for suf, val in (('', d['name']), ('_PEDIA', d['pedia']), ('_STRATEGY', d['strategy'])):
            g += [T(1) + '<TEXT>', T(2) + '<Tag>TXT_KEY_%s%s</Tag>' % (t, suf), T(2) + '<English>%s</English>' % val, T(1) + '</TEXT>']
    g += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OH_CIV4GameText.xml'), '\n'.join(g))

    rows = []
    for d in B:
        rows.append('\t'.join(['hz_' + d['key'].lower(), 'icon', d['name'], d['art'][0], d['art'][1]]))
    write(os.path.join(OUT, 'art_requests_OH.tsv'), '\n'.join(rows) + '\n')

    # ---- balance table: what a city that owns the whole OH set gets, era by era
    eras = [('end of Nanotech (x109)', 109, 589), ('end of Transhuman (x122)', 122, 2768), ('Stellar x129', 129, None),
            ('late Stellar, before the last tech (x135)', 135, None), ('with the last tech (x137)', 137, None)]
    techx = {}
    import json
    refs = json.load(open(os.path.join(os.path.dirname(os.path.dirname(OUT)), 'tools', 'hz_refs.json'), encoding='utf-8'))
    for k, v in refs['techs'].items():
        techx[k] = v['x']
    # food of the auto-built colony core by tech column (P2K, incl. the 2026 ladders), plus about 800 from tiles / farms late
    core = [(100, 5), (102, 9), (105, 250), (106, 350), (111, 125), (111, 700), (115, 250), (122, 1100), (124, 375), (132, 625),
            (132, 1500), (135, 3000), (137, 7500)]
    lines = ['| stage | food before | hull food | population before | population with hulls | per-citizen production | research | gold | culture | happiness from OH | health from OH |',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    for label, x, _ in eras:
        base = sum(v for cx, v in core if cx <= x) + (800 if x >= 122 else (300 if x >= 110 else 100))
        hull = 0
        ypp = cpp_r = cpp_g = cpp_c = 0
        hp = hh = fh = fhh = 0
        for d in B:
            if techx[d['tech']] > x:
                continue
            hull += d.get('food', 0)
            for tech, amt in d.get('tech_food', []):
                if techx[tech] <= x:
                    hull += amt
            ypp += d.get('ypp', [0, 0, 0])[1]
            c = d.get('cpp', [0, 0, 0, 0])
            cpp_g += c[0]
            cpp_r += c[1]
            cpp_c += c[2]
            hp += d.get('happy_pct', 0)
            hh += d.get('health_pct', 0)
            fh += d.get('happy', 0)
            fhh += d.get('health', 0)
        p0 = pop_for(base)
        p1 = pop_for(base + hull)
        lines.append('| %s | %d | %d | %d | %d | %+d | %+d | %+d | %+d | %+d (%d percent + %d) | %+d (%d percent + %d) |' % (
            label, base, hull, p0, p1, ypp * p1 / 100, cpp_r * p1 / 100, cpp_g * p1 / 100, cpp_c * p1 / 100,
            hp * p1 / 100 + fh, hp, fh, hh * p1 / 100 + fhh, hh, fhh))
    notes = io.open(os.path.join(HERE, 'notes_head.md'), encoding='ascii').read() if os.path.exists(os.path.join(HERE, 'notes_head.md')) else ''
    tab = ['| building | tech | x | cost | effect |', '|---|---|---|---|---|']
    for d in B:
        eff = []
        if d.get('food'):
            eff.append('+%d food' % d['food'])
        for tech, amt in d.get('tech_food', []):
            eff.append('+%d food with %s' % (amt, tech.replace('TECH_', '').replace('_', ' ').title()))
        if d.get('ypp'):
            eff.append('+%g production per citizen' % (d['ypp'][1] / 100.0))
        if d.get('cpp'):
            for nm, v in zip(('gold', 'research', 'culture', 'espionage'), d['cpp']):
                if v:
                    eff.append('+%g %s per citizen' % (v / 100.0, nm))
        if d.get('happy_pct'):
            eff.append('happiness +%d percent of population' % d['happy_pct'])
        if d.get('health_pct'):
            eff.append('health +%d percent of population' % d['health_pct'])
        if d.get('happy'):
            eff.append('+%d happy' % d['happy'])
        if d.get('health'):
            eff.append('+%d health' % d['health'])
        if d.get('slots'):
            eff.append('slots: ' + ', '.join('%d %s' % (v, k.replace('SPECIALIST_', '').lower()) for k, v in d['slots'].items()))
        ly, lc = spec_tables(d)
        for sp, vals in ly:
            eff.append('each %s here ' % sp.replace('SPECIALIST_', '').title() + ' '.join('+%d %s' % (v, nm) for nm, v in zip(('food', 'production', 'commerce'), vals) if v))
        for sp, vals in lc:
            eff.append('each %s here ' % sp.replace('SPECIALIST_', '').title() + ' '.join('+%d %s' % (v, nm) for nm, v in zip(('gold', 'research', 'culture', 'espionage'), vals) if v))
        for prop, mode, v in d.get('props', []):
            eff.append('%s %s%d%s per turn' % (prop.replace('PROPERTY_', '').replace('_', ' ').lower(), '' if v < 0 else '+', v, ' x population' if mode == 'pop' else ''))
        if d.get('maint'):
            eff.append('maintenance %d percent' % d['maint'])
        if d.get('gpp_mod'):
            eff.append('great people +%d percent' % d['gpp_mod'])
        if d.get('trade'):
            eff.append('+%d trade route' % d['trade'])
        if d.get('req') or d.get('req_live'):
            eff.append('needs ' + ', '.join([r.replace('_', ' ').title() for r in d.get('req', [])] + [r.replace('BUILDING_', '').replace('_', ' ').title() for r in d.get('req_live', [])]))
        if d.get('pop_gt'):
            eff.append('city must exceed %d population to build' % d['pop_gt'])
        if d.get('free_tech'):
            eff.append('free in new orbital cities once %s is known' % d['free_tech'].replace('TECH_', '').replace('_', ' ').title())
        tab.append('| %s | %s | %d | %d | %s |' % (d['name'], d['tech'].replace('TECH_', ''), techx[d['tech']], d['cost'], '; '.join(eff)))
    write(os.path.join(OUT, 'notes_OH.md'), notes + '\n## Buildings (generated)\n\n' + '\n'.join(tab) +
          '\n\n## What a city owning the whole set gets (generated; model: food eaten = pop x (3.6 + 0.2 pop))\n\n' + '\n'.join(lines) + '\n')
    print('%d buildings' % len(B))


if __name__ == '__main__':
    main()
