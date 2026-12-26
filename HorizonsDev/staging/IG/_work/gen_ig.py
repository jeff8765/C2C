# -*- coding: ascii -*-
"""Generator for the Horizons IG ("Ice Giants") batch.

Writes, from the DATA table below:
  ..\Modules\Horizons\Horizons_IG_CIV4BuildingInfos.xml
  ..\XML\GameText\Modules\Horizons\Horizons_IG_CIV4GameText.xml
  ..\art_IG.tsv
  ..\_work\table_IG.md   (the table that goes into notes_IG.md)
Run:  python gen_ig.py
"""
import os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CORE = 'BUILDING_SPACE_COLONY_DEEP_SPACE'
ERA = {'C2C_ERA_NANOTECH': 'Nanotech', 'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
BODY_OF = {'TERRAIN_URANUS': 'Uranus', 'TERRAIN_UMBRIEL': 'Uranian moon', 'TERRAIN_NEPTUNE': 'Neptune', 'TERRAIN_TRITON': 'Triton'}


def B(key, name, terrain, tech, cost, advisor, sound, flavors, role, summary, pedia, strategy, art, cls='', req=(), **eff):
    d = dict(key=key, name=name, terrain=terrain, tech=tech, cost=cost, advisor=advisor, sound=sound, flavors=flavors,
             role=role, summary=summary, pedia=pedia, strategy=strategy, art=art, cls=cls, req=list(req))
    d.update(eff)
    return d


DATA = [
    # ------------------------------------------------------------------ URANUS, the planet
    B('URANIAN_METHANOTROPH_VATS', 'Methanotroph Protein Vats', 'TERRAIN_URANUS', 'TECH_DESIGNER_MICROBIOLOGY', 5255,
      'ADVISOR_GROWTH', 'AS2D_BUILD_GRANARY', [('FLAVOR_GROWTH', 8)],
      'food', '+18 food, +2 health',
      "Below the methane clouds of Uranus the air is hydrogen and helium with roughly two percent methane - a thin natural gas "
      "that never runs out. Bacteria that live on methane were already being grown into animal feed on Earth early in the "
      "twenty-first century, and the vats slung beneath Uranian aerostats use their engineered descendants to turn that gas into "
      "protein, fats and vitamins. The scarce ingredient is not carbon but oxygen, which the bacteria need in order to burn their "
      "fuel and which a hydrogen planet does not offer. It comes down from the moons as water ice, is split out by electrolysis, "
      "and every tonne is accounted for.",
      "A cheap early source of food and a little health for a city at Uranus. Build it soon after the colony is founded.",
      "A row of fat green-glowing cylindrical tanks hanging beneath a white aerostat envelope, drifting above the pale cyan cloud tops of Uranus.",
      health=2, yields=(18, 0, 0)),

    B('RECONNECTION_OBSERVATORY', 'Reconnection Observatory', 'TERRAIN_URANUS', 'TECH_HYPERMAGNETICS', 6555,
      'ADVISOR_SCIENCE', 'AS2D_BUILD_OBSERVATORY', [('FLAVOR_SCIENCE', 9)],
      'research', '+30 research, +15% research, 2 scientist slots',
      "The magnetic field of Uranus is like no other in the Solar System. Its axis is tilted fifty-nine degrees from the axis of "
      "rotation and offset from the centre of the planet by about a third of its radius, so the whole magnetosphere tumbles end "
      "over end once every seventeen hours. Models suggest that it opens to the solar wind and seals itself again in the course "
      "of each rotation. Magnetic reconnection - field lines snapping and rejoining with a sudden release of energy - is the "
      "process behind auroras and solar flares, and a standing nuisance inside fusion reactors. The observatory flies a ring of "
      "probes through the one place where it happens on a timetable.",
      "A research station for a city at Uranus, with flat research, a research multiplier and room for scientists. It pays best "
      "where other research buildings already stand.",
      "A small station with dish antennas among curving violet-white magnetic field lines that kink and cross each other, beside the pale cyan globe of Uranus tipped on its side.",
      commerce=(0, 30, 0, 0), commerce_mod=(0, 15, 0, 0), specialists=[('SPECIALIST_SCIENTIST', 2)]),

    B('TROPOPAUSE_SUPERCONDUCTOR_LOOP', 'Tropopause Superconductor Loop', 'TERRAIN_URANUS', 'TECH_THERMAL_NEGATION', 7455,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_ACCELERATOR', [('FLAVOR_GOLD', 8)],
      'upkeep / commerce', '-20% maintenance, +15 gold, +20 research',
      "Voyager 2 measured forty-nine kelvin at the top of the Uranian troposphere, the lowest temperature recorded in the "
      "atmosphere of any planet. That is far below the ninety or so kelvin at which the common ceramic superconductors lose all "
      "electrical resistance, so a cable hung at that height needs no refrigeration: the open air does the work that liquid "
      "nitrogen does on Earth. The loop is a ring of such cable hundreds of kilometres around, strung between tethered aerostats. "
      "It carries the power of a whole cloud city without loss, stores the surplus as a circulating current, and keeps the city's "
      "quantum processors cold for nothing.",
      "Cuts city maintenance sharply and adds some research and gold. Build it once a city at Uranus has grown large enough for "
      "upkeep to hurt.",
      "A thin glowing blue cable loop strung between three small white balloons high above a hazy cyan-and-white Uranian cloud deck, frost glittering along the cable.",
      scalars=[('iMaintenanceModifier', -20)], commerce=(15, 20, 0, 0)),

    B('RING_SHEPHERD_STATION', 'Ring Shepherd Station', 'TERRAIN_URANUS', 'TECH_ASTEROID_EXTRACTION', 7155,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_HARBOR', [('FLAVOR_PRODUCTION', 7)],
      'production', '+25 production, +15 gold, +2 health',
      "The rings of Uranus were discovered in 1977, when a star blinked out five times on either side of the planet as it "
      "drifted behind them. They are narrow, sharp-edged and about as dark as charcoal: bands of ice boulders coated in "
      "carbon-rich residue, most of them between a fifth of a metre and twenty metres across. The brightest, the epsilon ring, "
      "is held in line by two small moons, Cordelia and Ophelia, one on each side. A shepherd station does the same work on "
      "purpose. Its tugs pin a stretch of ring in place and feed it, boulder by boulder, into a mill that turns out water, "
      "oxygen and carbon.",
      "Gives a city at Uranus production, a little gold and some health from ring ice and carbon that would otherwise have to "
      "be shipped in.",
      "A boxy grey station with a bright thruster flare riding beside a thin, dark, sharp-edged ring of boulders, the pale cyan disc of Uranus behind.",
      health=2, yields=(0, 25, 0), commerce=(15, 0, 0, 0)),

    B('URANIAN_DEUTERIUM_TOWER', 'Deuterium Fractionation Tower', 'TERRAIN_URANUS', 'TECH_FUSION_SPACECRAFT', 12955,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_OIL_REFINERY', [('FLAVOR_GOLD', 9)],
      'commerce', '+40 gold, +15% gold, +1 trade route; needs Helium-3 Scoop Fleet',
      "Deuterium, the heavy isotope of hydrogen, is the first fuel of any fusion economy. Uranus carries about twice as much of "
      "it in every tonne of hydrogen as Jupiter or Saturn, sits in the shallowest gravity well of the four giant planets, and "
      "has an atmosphere already most of the way down to the twenty kelvin at which hydrogen liquefies. A fractionation tower "
      "is a distillation column a kilometre tall, hung beneath an aerostat. Liquid hydrogen boils in its base, and because the "
      "heavy molecules boil a couple of degrees warmer than the light ones they gather there, tray by tray, to be drawn off and "
      "frozen for the tankers.",
      "A late commerce building for a city at Uranus: gold, a gold multiplier and an extra trade route. Requires a Helium-3 "
      "Scoop Fleet in the city.",
      "A tall silver distillation column hanging from a broad white aerostat, wrapped in frost-white pipes, with a tanker docked beside it over deep cyan Uranian clouds.",
      req=['BUILDING_FB5_HELIUM_THREE_SCOOP'], scalars=[('iTradeRoutes', 1)], commerce=(40, 0, 0, 0), commerce_mod=(15, 0, 0, 0)),

    # ------------------------------------------------------------------ URANUS, the moons (TERRAIN_UMBRIEL)
    B('OBERON_CRATER_DEPOT', 'Oberon Crater-Floor Depot', 'TERRAIN_UMBRIEL', 'TECH_LUNAR_TRADE', 4955,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_AIRPORT', [('FLAVOR_GOLD', 7)],
      'trade / logistics', '+1 trade route, -10% maintenance, +12 production, +20 gold',
      "Oberon is the outermost of the five large moons of Uranus, nearly six hundred thousand kilometres out, and for part of "
      "every orbit it passes beyond the edge of the planet's magnetosphere altogether. Its surface is the oldest and most "
      "heavily cratered in the system, and the floors of its largest craters, among them the two-hundred-kilometre Hamlet, are "
      "covered with smooth dark material laid down after the impacts. Level ground, a quiet sky and the cheapest departure in "
      "the system made those floors the natural place to stack cargo. Ships bound inward from the outer dark call at Oberon "
      "first, and most never need to go any deeper.",
      "An early logistics base for a city on the moons of Uranus: an extra trade route, lower maintenance and a little "
      "production and gold.",
      "Rows of coloured cargo containers and a landed freighter on the smooth dark floor of a huge crater on grey icy Oberon, a small cyan Uranus in the black sky.",
      scalars=[('iMaintenanceModifier', -10), ('iTradeRoutes', 1)], yields=(0, 12, 0), commerce=(20, 0, 0, 0)),

    B('UMBRIEL_CARBON_WORKS', 'Umbriel Carbon Works', 'TERRAIN_UMBRIEL', 'TECH_NANOMINING', 6955,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_FACTORY', [('FLAVOR_PRODUCTION', 9)],
      'production', '+30 production, +10% production, +15 gold, 1 Nanotubes; needs Umbriel Colony',
      "Umbriel is the darkest of the large moons of Uranus, reflecting barely half as much light as its neighbour Ariel. Its "
      "ancient cratered crust of water ice is blanketed in dark material, probably the carbon-rich residue left behind when "
      "ices are broken down by radiation over billions of years. To a chemist that blanket is ore. The works scrape it up, bake "
      "out the volatiles and spin the carbon into nanotube cable, sheet and structural fibre, which is most of what a habitat "
      "is made of. The one bright mark on the moon, a ring of pale material on the floor of the crater Wunda, has been left "
      "untouched as a landmark.",
      "The industrial building of the Uranian moons: production, a small production multiplier and a supply of nanotubes. "
      "Requires an Umbriel Colony in the city.",
      "A black dusty moon surface with a factory of dark chimneys and glowing orange furnace mouths, a scraper machine in front and a bright white ring-shaped frost patch inside a crater behind.",
      req=['BUILDING_UMBRIEL_COLONY'], yields=(0, 30, 0), yield_mod=(0, 10, 0), commerce=(15, 0, 0, 0),
      bonuses=[('BONUS_NANOTUBES', 1)]),

    B('MESSINA_CHASMATA_REDOUBT', 'Messina Chasmata Redoubt', 'TERRAIN_UMBRIEL', 'TECH_ADVANCED_SHIELDING', 7255,
      'ADVISOR_MILITARY', 'AS2D_BUILD_WALLS', [('FLAVOR_MILITARY', 9)],
      'defence', '+35% defence, +30% bombard defence, -25% nuke damage',
      "Titania, the largest moon of Uranus, is split by canyons that probably opened when its interior froze, expanded and tore "
      "the crust apart. The greatest of them, Messina Chasmata, runs for about fifteen hundred kilometres from the equator "
      "almost to the south pole, in places fifty kilometres wide and several kilometres deep, between walls brightened by "
      "frost. A redoubt is cut into those walls rather than built on the plain above. Kilometres of ice overhead stop radiation, "
      "debris and most of what an enemy can throw down from orbit, and a canyon with only two ends is an easy thing to watch.",
      "A fortress for a city on the moons of Uranus. It adds strong defence and bombardment resistance and blunts nuclear "
      "attack, so build it in an exposed frontier colony.",
      "A view along a deep ice canyon with sheer pale blue-white walls, bunker doors and gun ports cut into one wall, and cyan Uranus in the strip of black sky above.",
      scalars=[('iNukeModifier', -25), ('iDefense', 35), ('iBombardDefense', 30)], asset=8),

    B('ARIEL_CHASMA_CANOPY', 'Ariel Chasma Canopy', 'TERRAIN_UMBRIEL', 'TECH_PARATERRAFORMING', 12255,
      'ADVISOR_GROWTH', 'AS2D_BUILD_ARBORETUM', [('FLAVOR_GROWTH', 9)],
      'happiness / health', '+3 happiness, +3 health, +15 food, +15 culture',
      "Ariel has the brightest and youngest surface of the moons of Uranus. It is crossed by fault valleys hundreds of "
      "kilometres long whose floors were flooded and smoothed by slow flows of icy slush, most likely water mixed with ammonia. "
      "A valley with sheer walls and a level floor is half a building already. The canopy is a transparent roof stretched from "
      "rim to rim across a reach of one such chasma, with air beneath it and soil spread over the old flows, and the ammonia in "
      "the ice supplies the nitrogen. The result is a strip of farms and parkland tens of kilometres long, lit by lamps and by "
      "a small, sharp Sun.",
      "The showpiece habitat of the Uranian moons, giving happiness, health, food and a little culture. Build it when the "
      "colony needs room to grow.",
      "A glass roof stretched across a straight-walled icy canyon with green fields and trees glowing inside, bright grey Ariel plains to either side and cyan Uranus on the horizon.",
      health=3, happiness=3, yields=(15, 0, 0), commerce=(0, 0, 15, 0)),

    B('MIRANDA_CORONA_INSTITUTE', 'Miranda Corona Institute', 'TERRAIN_UMBRIEL', 'TECH_GEOSCULPTING', 12455,
      'ADVISOR_SCIENCE', 'AS2D_BUILD_UNIVERSITY', [('FLAVOR_SCIENCE', 9)],
      'research', '+50 research, +15% research, 2 engineer slots, +2 great engineer points',
      "Miranda is less than five hundred kilometres across and has the most violently varied surface of any body its size. "
      "Three great ovals called coronae - Arden, Elsinore and Inverness, the last marked by a bright chevron - are racetracks "
      "of ridges and grooves hundreds of kilometres wide, and beside them stands a fault cliff that may be twenty kilometres "
      "high. They were once taken for the scars of a moon shattered and reassembled. The better explanation is that warm ice "
      "rose from below "
      "while tides kneaded the interior. The institute reads Miranda as a finished experiment in how a small world reshapes "
      "itself, and trains the engineers who mean to do the same on purpose.",
      "A late research building for the moons of Uranus that also has room for engineers and produces great engineer points.",
      "A domed institute building on grey ice beside a huge chevron-shaped pattern of bright and dark ridges, with a towering ice cliff in the distance.",
      commerce=(0, 50, 0, 0), commerce_mod=(0, 15, 0, 0), specialists=[('SPECIALIST_ENGINEER', 2)],
      gp=('UNIT_GREAT_ENGINEER', 2)),

    # ------------------------------------------------------------------ URANUS wonders
    B('WINTER_SOLETTA', 'The Winter Soletta', 'TERRAIN_URANUS', 'TECH_ORBITAL_MEGASTRUCTURES', 22755,
      'ADVISOR_GROWTH', 'AS2D_BUILD_SPACEWAY', [('FLAVOR_GROWTH', 10), ('FLAVOR_CULTURE', 5)],
      'growth (National Wonder)', '+20 food, +3 health, +3 happiness, +20 culture, +1 health in all cities; needs Cloud Deck Habitat',
      "Uranus rolls around the Sun on its side. Each pole spends forty-two years in unbroken daylight and then forty-two in "
      "unbroken night, and a cloud city that drifts into the winter hemisphere will not see the Sun again within a working "
      "lifetime. The Soletta is the answer: many thousands of thin-film mirrors on steep orbits that carry them out over the "
      "dark pole and clear of the planet's shadow, each one angled back at the same patch of cloud. The name was coined by "
      "Krafft Ehricke in the nineteen-seventies for orbiting mirrors that would bring extra sunlight to chosen regions of the "
      "Earth. Sunlight here is "
      "one part in three hundred and seventy of what Earth receives, and the Soletta gathers enough of it to give the winter "
      "cities a noon and their farms a harvest worth exporting.",
      "National Wonder for a city at Uranus that already has a Cloud Deck Habitat. It gives the city food, health, happiness "
      "and culture, and its surplus harvest adds a little health in every one of your cities.",
      "A swarm of large glittering square mirrors in orbit throwing pale golden beams onto the dark night side of a sideways cyan Uranus, with a patch of cloud lit warm where the beams land.",
      cls='NW', req=['BUILDING_FB5_CLOUD_DECK_HABITAT'], scalars=[('iGlobalHealth', 1)], health=3, happiness=3, yields=(20, 0, 0), commerce=(0, 0, 20, 0)),

    B('GLOBE_OF_MIRANDA', 'The Globe of Miranda', 'TERRAIN_UMBRIEL', 'TECH_CULTURAL_EVOLUTION', 35255,
      'ADVISOR_CULTURE', 'AS2D_BUILD_THEATRE', [('FLAVOR_CULTURE', 10)],
      'culture (World Wonder)', '+60 culture, +20% culture, 2 artist slots, +4 great artist points, +15 tourism, +2 happiness in all cities; needs Umbriel Colony',
      "The moons of Uranus are the only ones in the Solar System named from literature rather than myth: Titania and Oberon, "
      "Ariel, Puck, Cordelia, Ophelia, Juliet, and Miranda, who looked on strangers for the first time and said \"O brave new "
      "world, that has such people in't\". The great cliff on Miranda is Verona Rupes, named for the city of Romeo and Juliet. "
      "The Globe is a theatre cut into its face: tiers of seats in the ice, a stage on a ledge, and a drop of many kilometres "
      "behind the players. Its company performs the plays in rotation and the season is relayed to every habitat in Sol. A fall "
      "from the upper gallery would last for minutes. None has been recorded.",
      "World Wonder for a city on the moons of Uranus that has an Umbriel Colony. It is a very large source of culture with "
      "room for artists, great artist points and tourism, and it makes every one of your cities a little happier.",
      "An open-air theatre of curved seating tiers and a lit stage carved into the face of an immense pale ice cliff on Miranda, with cyan Uranus and its thin rings filling the black sky.",
      cls='WW', req=['BUILDING_UMBRIEL_COLONY'], scalars=[('iGlobalHappiness', 2)], commerce=(0, 0, 60, 0),
      commerce_mod=(0, 0, 20, 0), specialists=[('SPECIALIST_ARTIST', 2)], gp=('UNIT_ARTIST', 4),
      props=[('PROPERTY_TOURISM', 15)], complexity=2),

    # ------------------------------------------------------------------ NEPTUNE, the planet
    B('SHEARWATER_GLIDER_ROOST', 'Shearwater Glider Roost', 'TERRAIN_NEPTUNE', 'TECH_LEVITATION', 4755,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_AIRPORT', [('FLAVOR_GOLD', 7)],
      'trade', '+1 trade route, -10% maintenance, +15 gold',
      "Neptune has the fastest winds in the Solar System. Near the equator the air streams westward at well over a thousand "
      "kilometres an hour, at high latitudes it runs the other way, and between the two the speed of the wind differs by some "
      "two thousand. An albatross crosses oceans without flapping by diving and climbing through just such a gradient, "
      "taking a little energy from the wind at every turn; the trick is called dynamic soaring. The cargo gliders of Neptune, "
      "called shearwaters after another seabird that lives by it, do the same on a planetary scale and circle the globe in days "
      "without burning anything. A roost is where they are loaded, mended and sent out again.",
      "An early trade building for a city at Neptune: an extra trade route, lower maintenance and some gold. Cheap enough to "
      "build on arrival.",
      "Slender white long-winged gliders wheeling around a mast-like floating platform above deep-blue Neptunian cloud bands streaked with white cirrus.",
      scalars=[('iMaintenanceModifier', -10), ('iTradeRoutes', 1)], commerce=(15, 0, 0, 0)),

    B('NEPTUNIAN_DIAMOND_WORKS', 'Neptunian Diamond Works', 'TERRAIN_NEPTUNE', 'TECH_SUPERCHARGED_CRYSTALLOGRAPHY', 5455,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_FACTORY', [('FLAVOR_PRODUCTION', 8)],
      'production / commerce', '+20 production, +25 gold, 1 Synthetic Diamond',
      "Thousands of kilometres beneath the clouds of Neptune, methane is squeezed and heated until it comes apart, and its "
      "carbon is thought to fall toward the core as a slow rain of diamond. Nobody can reach that depth, and nobody needs to. "
      "Industrial diamond has been grown on Earth since the twentieth century from a hot plasma of hydrogen with a few percent "
      "of methane, and that recipe is very nearly the air of Neptune as it comes. The works draw atmosphere through a plasma "
      "chamber and plate it out as diamond sheet and grit for windows, bearings, heat spreaders and cutting tools, venting the "
      "leftover hydrogen back where it came from.",
      "An early industrial building for a city at Neptune, giving production and gold and a supply of synthetic diamond.",
      "A floating factory with a violet plasma glow in its chamber and a stack of sparkling clear diamond plates on its deck, deep-blue Neptune cloud bands below.",
      yields=(0, 20, 0), commerce=(25, 0, 0, 0), bonuses=[('BONUS_SYNTHETIC_DIAMOND', 1)]),

    B('KUIPER_CHANDLERY', 'Kuiper Chandlery', 'TERRAIN_NEPTUNE', 'TECH_KUIPER_BELT_EXPLORATION', 6355,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_MARKETPLACE', [('FLAVOR_GOLD', 9)],
      'commerce', '+30 gold, +10% gold, +15% trade route yield',
      "Neptune is the last planet, and beyond it lies the Kuiper belt: more than a hundred thousand icy bodies over a hundred "
      "kilometres across, spread between thirty and fifty times the Earth's distance from the Sun. Neptune's gravity has shaped "
      "that belt from the beginning. It holds Pluto and a crowd of smaller worlds in orbits that circle the Sun twice for every "
      "three circuits of its own, and its largest moon, Triton, is almost certainly a belt object that strayed too close and "
      "was captured. An expedition outward is provisioned here because there is nowhere later to do it. The chandlery sells "
      "reaction mass, spare "
      "parts, charts and credit, and buys whatever comes back.",
      "A commerce building for a city at Neptune: gold, a gold multiplier and more valuable trade routes. It is required for "
      "The Kuiper Gate.",
      "A cluttered orbital dockyard with fuel spheres, crates and a moored long-range ship, the blue disc of Neptune on one side and a scatter of faint icy bodies on the other.",
      scalars=[('iTradeRouteModifier', 15)], commerce=(30, 0, 0, 0), commerce_mod=(10, 0, 0, 0)),

    B('DARK_VORTEX_SONDE_FLEET', 'Dark Vortex Sonde Fleet', 'TERRAIN_NEPTUNE', 'TECH_SMART_DUST', 6755,
      'ADVISOR_SCIENCE', 'AS2D_BUILD_LABORATORY', [('FLAVOR_SCIENCE', 8)],
      'research', '+60 research, 1 scientist slot',
      "In 1989 Voyager 2 found a dark storm the size of the Earth in the southern hemisphere of Neptune, edged with white "
      "clouds of methane ice and flanked by the fastest winds ever measured on a planet, about two thousand kilometres an hour. "
      "Five years later the Hubble telescope looked again and it was gone. Others have come and gone since, each lasting a few "
      "years and wandering across latitudes as no storm on Jupiter does. How they form, and why they die, is still argued "
      "over. The fleet keeps millions of sensor motes adrift at every level of the atmosphere and waits, and when a vortex "
      "opens the nearest aerostats "
      "turn and follow it until it dies.",
      "A research building for a city at Neptune, with a large amount of flat research and room for a scientist.",
      "A huge dark oval storm with bright white cloud edges on blue Neptune, seen from above, with a few tiny balloon probes and a glittering trail of sensor dust drifting toward it.",
      commerce=(0, 60, 0, 0), specialists=[('SPECIALIST_SCIENTIST', 1)]),

    B('ADAMS_ARC_CONSERVANCY', 'Adams Arc Conservancy', 'TERRAIN_NEPTUNE', 'TECH_GRAVITY_CONTROL', 13455,
      'ADVISOR_CULTURE', 'AS2D_BUILD_MUSEUM', [('FLAVOR_CULTURE', 9)],
      'culture', '+35 culture, +3 happiness, 1 artist slot, +15 tourism',
      "The outermost ring of Neptune is named for John Couch Adams, and it is lumpy. Much of its dust is gathered into a few "
      "bright arcs, which the French astronomers who helped to find them named Liberte, Egalite, Fraternite and Courage. By "
      "ordinary mechanics such clumps should smear out around the ring within a few years. The pull of the small moon Galatea "
      "is thought to help hold them together, though not well enough: within decades of their discovery Liberte and Courage "
      "had all but faded away. The conservancy keeps what is left. Its tenders nudge the dust back into its lanes, and visitors come to see "
      "a revolutionary motto written around a planet and kept legible by hand.",
      "A late culture building for a city at Neptune: culture, happiness, tourism and room for an artist.",
      "Three bright clumpy arcs of a thin ring curving past blue Neptune, with a small tender spacecraft nudging the dust with a soft glow.",
      happiness=3, commerce=(0, 0, 35, 0), specialists=[('SPECIALIST_ARTIST', 1)], props=[('PROPERTY_TOURISM', 15)], asset=8),

    # ------------------------------------------------------------------ NEPTUNE, Triton and the small moons (TERRAIN_TRITON)
    B('TRITON_CRYOSTASIS_VAULTS', 'Triton Cryostasis Vaults', 'TERRAIN_TRITON', 'TECH_CRYONICS', 6455,
      'ADVISOR_GROWTH', 'AS2D_BUILD_HOSPITAL', [('FLAVOR_GROWTH', 8)],
      'health', '+4 health, 2 doctor slots, -20 disease; needs Triton Colony',
      "On Earth a body in cryonic suspension must be kept under liquid nitrogen at seventy-seven kelvin, and the nitrogen must "
      "be topped up for as long as anyone hopes to wake the sleeper. On Triton the ground itself is at thirty-eight kelvin, and "
      "nitrogen lies frozen on the surface as frost. A vault cut into the ice there needs no refrigeration and no power, only a "
      "door. The colony's physicians use it for patients whose injuries or illnesses cannot yet be treated, and its registry is "
      "the most carefully kept document on the moon. The oldest sleepers were laid down before the vaults had a name.",
      "The hospital of a Triton colony: plenty of health, room for doctors and less disease. Requires a Triton Colony in the "
      "city.",
      "Rows of frosted capsule pods glowing pale blue inside a vault cut into pinkish ice, a heavy round door standing open to a starry sky.",
      req=['BUILDING_TRITON_COLONY'], health=4, specialists=[('SPECIALIST_DOCTOR', 2)], props=[('PROPERTY_DISEASE', -20)]),

    B('PHAROS_CRATER_BEACON', 'Pharos Crater Beacon', 'TERRAIN_TRITON', 'TECH_PHOTONIC_SATELLITES', 7055,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_BROADCASTTOWER', [('FLAVOR_GOLD', 8)],
      'trade', '+20% trade route yield, +1 trade route, +20 gold, +1 sight',
      "Proteus is a dark, battered block of ice about four hundred kilometres across, close to the largest a moon can be before "
      "its own gravity pulls it into a sphere. One impact came near to destroying it and left a crater more than half as wide "
      "as the moon itself. The crater is called Pharos, after the island where the sea-god Proteus kept his seals - the same "
      "island on which Alexandria later raised its lighthouse. The beacon stands on the crater floor: a laser array that tells "
      "every ship inside the orbit of Triton where it is to within a few metres, and what time it is to within a few billionths "
      "of a second.",
      "A navigation beacon for a city near Triton. It makes the city's trade routes more valuable, adds another route and some "
      "gold, and extends the city's sight.",
      "A tall slender beacon tower on the floor of a vast crater on a dark lumpy moon, sending a sharp green laser beam into space, with blue Neptune large behind.",
      scalars=[('iTradeRoutes', 1), ('iTradeRouteModifier', 20), ('iLineOfSight', 1)], commerce=(20, 0, 0, 0)),

    B('NEREID_PICKET_STATION', 'Nereid Picket Station', 'TERRAIN_TRITON', 'TECH_PLANETARY_DEFENSES', 7355,
      'ADVISOR_MILITARY', 'AS2D_BUILD_COMMAND_BUNKER', [('FLAVOR_MILITARY', 8)],
      'defence / early warning', '+25% defence, +20% bombard defence, +10% espionage defence, +2 sight, +15 espionage',
      "Nereid follows one of the most eccentric orbits of any moon. Once in each of its year-long circuits it swoops to within a "
      "million and a half kilometres of Neptune, and half a year later it is nearly ten million kilometres out, far beyond the "
      "orbit of Triton. A watch post riding on it surveys the approaches to the whole system from a distance and an angle that "
      "never stop changing, which is exactly what is wanted for fixing the range of something faint and slow. The picket tracks "
      "stray ice from the Kuiper belt as a matter of routine. It was built to track other things.",
      "An early-warning post for a city near Triton: longer sight, protection against spies, some espionage and a moderate "
      "boost to the city's defences.",
      "A small dark irregular moon carrying radar dishes and a sensor mast, far from a small blue Neptune, with the long faint ellipse of its orbit traced among the stars.",
      scalars=[('iDefense', 25), ('iBombardDefense', 20), ('iEspionageDefense', 10), ('iLineOfSight', 2)],
      commerce=(0, 0, 0, 15), asset=8),

    B('CANTALOUPE_TERRAIN_FARMS', 'Cantaloupe Terrain Farms', 'TERRAIN_TRITON', 'TECH_EXTRATERRESTRIAL_AGRICULTURE', 7655,
      'ADVISOR_GROWTH', 'AS2D_BUILD_GREENHOUSE', [('FLAVOR_GROWTH', 9)],
      'food', '+25 food, +2 health; needs Nitrogen Geyser Station',
      "A wide region of Triton is covered by a landscape seen nowhere else: shallow pits thirty to forty kilometres across, all "
      "of much the same size, packed side by side like the skin of a melon. They are thought to mark blobs of lighter ice that rose slowly "
      "through the crust. To a farmer each one is a ready-made bowl. A dome is sprung from the rim, the floor is warmed from "
      "thirty-eight kelvin to a temperate afternoon, and nitrogen from the frost outside goes into the air and, by way of the "
      "fertiliser plant, into the soil. Seen from orbit at night, the lit domes look like frogspawn.",
      "The main farm of a Triton colony, giving plenty of food and some health. Requires a Nitrogen Geyser Station in the city.",
      "A pinkish dimpled icy Triton plain of round pits, several of them covered by glowing transparent domes with green inside, and blue Neptune on the horizon.",
      req=['BUILDING_FB5_NITROGEN_GEYSER_STATION'], health=2, yields=(25, 0, 0)),

    B('TRITON_PLUME_TERRACES', 'Triton Plume Terraces', 'TERRAIN_TRITON', 'TECH_COSMIC_PERSPECTIVE', 12855,
      'ADVISOR_CULTURE', 'AS2D_BUILD_PARK', [('FLAVOR_CULTURE', 8)],
      'happiness / culture', '+4 happiness, +30 culture, +15 gold, +12 tourism; needs Nitrogen Geyser Station',
      "Voyager 2 caught two geysers erupting on Triton in 1989, later named Hili and Mahilani: narrow columns of nitrogen and "
      "dark dust rising eight kilometres straight up, then bending sharply and trailing downwind for a hundred and fifty. More "
      "than a hundred dark streaks across the southern cap showed where others had been. All of this happens in an atmosphere "
      "some seventy thousand times thinner than Earth's, under a Sun shrunk to a dazzling point. The terraces are a town of "
      "galleries and promenades cut into a ridge above an active field. An eruption gives a few hours of warning, and when one "
      "is due the whole colony finds a reason to be at the windows.",
      "A late happiness and culture building for a Triton colony that also brings in gold and tourism. Requires a Nitrogen "
      "Geyser Station in the city.",
      "Tiered viewing galleries with lit windows on an icy ridge of pink-white Triton, watching a tall dark geyser plume rise straight up and bend sideways, with blue Neptune in the sky.",
      req=['BUILDING_FB5_NITROGEN_GEYSER_STATION'], happiness=4, commerce=(15, 0, 30, 0), props=[('PROPERTY_TOURISM', 12)], asset=8),

    # ------------------------------------------------------------------ NEPTUNE wonders
    B('LE_VERRIER_INSTITUTE', 'Le Verrier Institute', 'TERRAIN_NEPTUNE', 'TECH_ASTROGATION_CONSTELLATION', 22255,
      'ADVISOR_SCIENCE', 'AS2D_BUILD_OBSERVATORY', [('FLAVOR_SCIENCE', 10)],
      'research (National Wonder)', '+50 research, +15% research, 2 scientist slots, +3 great scientist points',
      "Neptune was found with a pen. By the eighteen-forties Uranus had strayed measurably from its predicted path, and Urbain "
      "Le Verrier in Paris, like John Couch Adams in Cambridge, worked out where an unseen planet would have to be in order to "
      "pull it so. On the night of 23 September 1846 Johann Galle in Berlin turned a telescope to the place Le Verrier had named and found "
      "Neptune within the hour, less than a degree away. The institute that bears his name orbits his planet and still does "
      "what he did: it predicts. Every ephemeris, launch window and collision warning used between the Sun and the Kuiper belt "
      "is computed here first.",
      "National Wonder for a city at Neptune. It adds a great deal of research, a research multiplier, room for scientists and "
      "great scientist points, so build it in your best outer-system research city.",
      "A domed orbital observatory with a large brass-coloured telescope and an armillary sphere emblem, blue Neptune beyond and fine white orbit ellipses drawn across the stars.",
      cls='NW', commerce=(0, 50, 0, 0), commerce_mod=(0, 15, 0, 0), specialists=[('SPECIALIST_SCIENTIST', 2)],
      gp=('UNIT_SCIENTIST', 3)),

    B('KUIPER_GATE', 'The Kuiper Gate', 'TERRAIN_NEPTUNE', 'TECH_PLANET_SCOUTING', 37255,
      'ADVISOR_ECONOMY', 'AS2D_BUILD_SPACEWAY', [('FLAVOR_GOLD', 10), ('FLAVOR_GROWTH', 6)],
      'trade (World Wonder)', '+2 trade routes, +1 trade route in all cities, +25% trade route yield, +2 health in all cities, +50 gold, +30 culture; needs Kuiper Chandlery',
      "Neptune is the last deep gravity well and the last thick atmosphere before the Kuiper belt, and the Gate is the machinery "
      "that makes use of both. Ice bound inward from the belt is aimed to graze the upper air behind a heat shield, shedding in "
      "minutes the speed that would otherwise cost a fortune in propellant, and is caught on the far side by waiting tugs. "
      "Ships bound outward fall close past the planet and fire their engines at the bottom of the dive, where every kilogram of "
      "fuel buys the most speed. A chain of tracking stations, shield foundries and tug depots keeps both streams moving, and "
      "has turned a frontier into a supply line.",
      "World Wonder for a city at Neptune that has a Kuiper Chandlery. It adds trade routes in the city and another in every "
      "one of your cities, makes the city's routes more valuable, and improves health everywhere with volatiles from the belt.",
      "A line of small orbital stations and tugs over deep-blue Neptune, with one glowing ice cargo streaking through the upper atmosphere behind a heat shield and a ship firing its engine outward toward the distant specks of the Kuiper belt.",
      cls='WW', req=['BUILDING_HZ_KUIPER_CHANDLERY'],
      scalars=[('iGlobalHealth', 2), ('iTradeRoutes', 2), ('iGlobalTradeRoutes', 1), ('iTradeRouteModifier', 25)],
      commerce=(50, 0, 30, 0), complexity=2),
]


# --------------------------------------------------------------------------------------------- writers
def T(n):
    return '\t' * n


def leaf(n, tag, val):
    return '%s<%s>%s</%s>' % (T(n), tag, val, tag)


def building_xml(d):
    t = 'BUILDING_HZ_' + d['key']
    L = [T(2) + '<BuildingInfo>']
    a = L.append
    a(leaf(3, 'Type', t))
    if d['cls'] == 'WW':
        a(leaf(3, 'iMaxGlobalInstances', 1))
    elif d['cls'] == 'NW':
        a(leaf(3, 'iMaxPlayerInstances', 1))
    a(leaf(3, 'Description', 'TXT_KEY_' + t))
    a(leaf(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'))
    a(leaf(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'))
    a(leaf(3, 'Advisor', d['advisor']))
    a(leaf(3, 'ArtDefineTag', 'ART_DEF_' + t))
    if d['cls']:
        a(leaf(3, 'MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + d['key']))
    a(leaf(3, 'PrereqTech', d['tech']))
    if d['cls'] == 'NW':
        a(leaf(3, 'bNeverCapture', 1))
    a(leaf(3, 'iCost', d['cost']))
    if d['cls'] == 'WW':
        mods = (3, 0, 1, d.get('complexity', 1))
    elif d['cls'] == 'NW':
        mods = (1, 0, 0, 1)
    else:
        mods = (1, 1, 1, 1)
    for tag, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'), mods):
        a(leaf(3, tag, v))
    a(leaf(3, 'iHurryCostModifier', 10000))
    if d['cls'] == 'WW':
        a(leaf(3, 'iConquestProb', 100))
    elif d['cls'] == '':
        a(leaf(3, 'iConquestProb', 66))
    # where it can be built
    a(T(3) + '<MapCategoryTypes>')
    a(leaf(4, 'MapCategoryType', 'MAPCATEGORY_JOVIAN'))
    a(leaf(4, 'MapCategoryType', 'MAPCATEGORY_SOLAR_SYSTEM'))
    a(T(3) + '</MapCategoryTypes>')
    a(T(3) + '<PrereqOrTerrain>')
    a(T(4) + '<PrereqTerrain>')
    a(leaf(5, 'TerrainType', d['terrain']))
    a(leaf(5, 'bPrereqTerrain', 1))
    a(T(4) + '</PrereqTerrain>')
    a(T(3) + '</PrereqOrTerrain>')
    a(T(3) + '<PrereqInCityBuildings>')
    for b in [CORE] + d['req']:
        a(leaf(4, 'BuildingType', b))
    a(T(3) + '</PrereqInCityBuildings>')
    # effects
    if d.get('gp'):
        a(leaf(3, 'GreatPeopleUnitType', d['gp'][0]))
        a(leaf(3, 'iGreatPeopleRateChange', d['gp'][1]))
    for tag, v in d.get('scalars', []):
        if tag in ('iDefense', 'iBombardDefense', 'iEspionageDefense', 'iLineOfSight'):
            continue
        a(leaf(3, tag, v))
    if d.get('health'):
        a(leaf(3, 'iHealth', d['health']))
    if d.get('happiness'):
        a(leaf(3, 'iHappiness', d['happiness']))
    for tag, v in d.get('scalars', []):
        if tag in ('iDefense', 'iBombardDefense', 'iEspionageDefense', 'iLineOfSight'):
            a(leaf(3, tag, v))
    a(leaf(3, 'iAsset', {'WW': 20, 'NW': 10}.get(d['cls'], d.get('asset', 6))))
    a(leaf(3, 'fVisibilityPriority', 1))
    for tag, sub, key in (('YieldChanges', 'iYield', 'yields'), ('YieldModifiers', 'iYield', 'yield_mod'),
                          ('CommerceChanges', 'iCommerce', 'commerce'), ('CommerceModifiers', 'iCommerce', 'commerce_mod')):
        if d.get(key):
            a(T(3) + '<%s>' % tag)
            for v in d[key]:
                a(leaf(4, sub, v))
            a(T(3) + '</%s>' % tag)
    if d.get('specialists'):
        a(T(3) + '<SpecialistCounts>')
        for s, n in d['specialists']:
            a(T(4) + '<SpecialistCount>')
            a(leaf(5, 'SpecialistType', s))
            a(leaf(5, 'iSpecialistCount', n))
            a(T(4) + '</SpecialistCount>')
        a(T(3) + '</SpecialistCounts>')
    if d.get('bonuses'):
        a(T(3) + '<ExtraFreeBonuses>')
        for bn, n in d['bonuses']:
            a(T(4) + '<ExtraFreeBonus>')
            a(leaf(5, 'FreeBonus', bn))
            a(leaf(5, 'iNumFreeBonuses', n))
            a(T(4) + '</ExtraFreeBonus>')
        a(T(3) + '</ExtraFreeBonuses>')
    if d.get('props'):
        a(T(3) + '<PropertyManipulators>')
        for p, n in d['props']:
            a(T(4) + '<PropertySource>')
            a(leaf(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'))
            a(leaf(5, 'PropertyType', p))
            a(leaf(5, 'iAmountPerTurn', n))
            a(T(4) + '</PropertySource>')
        a(T(3) + '</PropertyManipulators>')
    a(leaf(3, 'ConstructSound', d['sound']))
    a(T(3) + '<Flavors>')
    for f, n in d['flavors']:
        a(T(4) + '<Flavor>')
        a(leaf(5, 'FlavorType', f))
        a(leaf(5, 'iFlavor', n))
        a(T(4) + '</Flavor>')
    a(T(3) + '</Flavors>')
    a(T(2) + '</BuildingInfo>')
    return L


def esc(s):
    assert '<' not in s and '>' not in s and '&' not in s and '%' not in s, s
    return s


def main():
    refs = json.load(open(os.path.join(OUT, '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
    techs = refs['techs']
    # ---- sanity on the data itself
    keys = [d['key'] for d in DATA]
    assert len(keys) == len(set(keys)) == 24, len(keys)
    names = [d['name'].lower() for d in DATA]
    assert len(set(names)) == 24
    for d in DATA:
        for s in (d['name'], d['pedia'], d['strategy'], d['art']):
            s.encode('ascii')
            esc(s)
        wc = len(d['pedia'].split())
        assert 80 <= wc <= 140, (d['key'], wc)
        assert techs[d['tech']]['enabled'], d['tech']
        assert str(d['cost']).endswith('55')
        assert '\t' not in d['art'] and '\t' not in d['name']
    groups = [('Uranus: the planet (TERRAIN_URANUS)', 0, 5), ('Uranus: the moons (TERRAIN_UMBRIEL stands for Miranda, Ariel, Umbriel, Titania and Oberon)', 5, 10),
              ('Uranus: National Wonder and World Wonder', 10, 12), ('Neptune: the planet (TERRAIN_NEPTUNE)', 12, 17),
              ('Neptune: Triton, with Nereid and Proteus reached from it (TERRAIN_TRITON)', 17, 22), ('Neptune: National Wonder and World Wonder', 22, 24)]
    # ---- buildings
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch IG: 24 buildings for the Uranus and Neptune systems (20 ordinary, 2 National Wonders, 2 World Wonders) -->',
         '<!-- Every entry lists both map categories carried by the four ice-giant terrains, is tied to one body by PrereqOrTerrain,',
         '     and needs the deep-space colony core. No production modifier above 10, none on wonders. New file only: delete to revert. -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         T(1) + '<BuildingInfos>']
    for title, i0, i1 in groups:
        L.append(T(2) + '<!-- ===== %s ===== -->' % title)
        for d in DATA[i0:i1]:
            L.extend(building_xml(d))
    L += [T(1) + '</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(OUT, 'Modules', 'Horizons')
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, 'Horizons_IG_CIV4BuildingInfos.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(L))
    # ---- text
    X = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for d in DATA:
        t = 'TXT_KEY_BUILDING_HZ_' + d['key']
        for suf, val in (('', d['name']), ('_PEDIA', d['pedia']), ('_STRATEGY', d['strategy'])):
            X += [T(1) + '<TEXT>', leaf(2, 'Tag', t + suf), leaf(2, 'English', esc(val)), T(1) + '</TEXT>']
    X += ['</Civ4GameText>', '']
    p = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons')
    os.makedirs(p, exist_ok=True)
    open(os.path.join(p, 'Horizons_IG_CIV4GameText.xml'), 'w', encoding='ascii', newline='\n').write('\n'.join(X))
    # ---- art manifest: id, building, name, body, description, WW/NW/empty
    A = []
    for d in DATA:
        A.append('\t'.join(['hz_' + d['key'].lower(), 'building', d['name'], BODY_OF[d['terrain']], d['art'], d['cls']]))
    open(os.path.join(OUT, 'art_IG.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(A) + '\n')
    # ---- table for the notes
    M = ['| # | name | class | body | terrain gate | tech (grid x) | era | cost | role | effect | also requires |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    for i, d in enumerate(DATA, 1):
        tk = techs[d['tech']]
        summ = d['summary'].split('; needs')[0]
        M.append('| %d | %s | %s | %s | %s | %s (%d) | %s | %d | %s | %s | %s |' % (
            i, d['name'], d['cls'] or 'regular', BODY_OF[d['terrain']], d['terrain'], d['tech'].replace('TECH_', ''), tk['x'],
            ERA[tk['era']], d['cost'], d['role'], summ, ', '.join(b.replace('BUILDING_', '') for b in d['req']) or '-'))
    open(os.path.join(HERE, 'table_IG.md'), 'w', encoding='ascii', newline='\n').write('\n'.join(M) + '\n')
    # ---- console summary
    import collections
    era = collections.Counter((BODY_OF[d['terrain']], ERA[techs[d['tech']]['era']], d['cls'] or 'REG') for d in DATA)
    for k in sorted(era):
        print(k, era[k])
    for d in DATA:
        print('%-34s %3d words  x%d  %s' % (d['key'], len(d['pedia'].split()), techs[d['tech']]['x'], d['tech']))


if __name__ == '__main__':
    main()
