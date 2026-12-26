# -*- coding: utf-8 -*-
"""Batch BR "Lodes" (round 9): THE table. Every name, number and text of the batch; gen_br.py writes the XML from it.

R = resources (BonusInfo + art define), I = improvements (+ one build each), B = buildings (one per resource).
Yields are (food, production, commerce). Technologies are live Types; cost columns come from SLOTS_R9.tsv.
Sources of every fact: notes_BR.md "Sources".
"""

SPACE_WORKERS = ['UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER']

ORBIT, CIS, INNER, OUTER, TNO = ('TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM',
                                 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE')
CAT = {ORBIT: 'MAPCATEGORY_CISLUNAR', CIS: 'MAPCATEGORY_CISLUNAR', INNER: 'MAPCATEGORY_SOLAR_SYSTEM',
       OUTER: 'MAPCATEGORY_SOLAR_SYSTEM', TNO: 'MAPCATEGORY_SOLAR_SYSTEM'}

# Rung technologies (TechYieldChanges) - the same techs that raise the live space improvements (cost column):
AP = 'TECH_ARTIFICIAL_PHOTOSYNTHESIS'     # 111
OM = 'TECH_ORBITAL_MEGASTRUCTURES'        # 115
PS = 'TECH_PHOTONIC_SATELLITES'           # 117
SO = 'TECH_SOLAR_ORDNANCE'                # 121
PM = 'TECH_PLANETARY_MEGASTRUCTURES'      # 122
CA = 'TECH_COLONY_ARCOLOGY'               # 124
MA = 'TECH_MOLECULAR_ASSEMBLY'            # 129
SL = 'TECH_STAR_LIFTING'                  # 132
APL = 'TECH_ARTIFICIAL_PLANETS'           # 133
AS = 'TECH_ARTIFICIAL_STARS'              # 134
SE = 'TECH_STELLAR_ENGINE'                # 135
KA = 'TECH_KARDASHEV_ASCENSION'           # 137

# Fallback glyph (DECISIONS 11, Q-A): if the row-13 cells (-100 ... -87) do not show in the game, every BR resource
# shares glyph 45, the glyph all three live P2K space resources already use.
GLYPH_FALLBACK = 45
USE_GLYPH_FALLBACK = False      # True = every BR art define gets GLYPH_FALLBACK instead of its row-13 cell

# ------------------------------------------------------------------------------------------------ resources
R = [
    dict(key='GEOSTATIONARY_ARC', name='Geostationary Arc', terr=[ORBIT], reveal='TECH_HZ_ORBITAL_SOLAR_POWER',
         yields=(0, 1, 3), tiles=280, uniq=6, glyph=-100, imp='GEOSTATIONARY_PLATFORM',
         pedia='[COLOR_HIGHLIGHT_TEXT]Geostationary Arc[COLOR_REVERT] is the narrow band of orbit about 35,800 kilometres '
               'above the equator where a satellite circles the Earth once a day and seems to stand still in the sky. '
               'Arthur C. Clarke described relay stations there in the magazine Wireless World in 1945, and Syncom 3 '
               'reached it in 1964. In 1968 Peter Glaser proposed in Science to collect sunlight in this orbit, where a '
               'satellite sees the Sun almost all the time, and to beam the power down as microwaves. The arc is a place '
               'rather than a thing: there is only so much of it, and every position in it is worth holding.',
         icon_brief='A thin bright arc curving across a black sky above the limb of the blue Earth, three tiny satellites '
                    'spaced along it like beads.',
         model_brief='No ground. Three to five small satellites (box bodies with two flat solar wings each, 12-18 units '
                     'long) spaced along a faint curved arc drawn as a thin blended ribbon about 140 units long, all '
                     'floating at z 35-50; optional faint dark-blue disc decal at z 3 (alpha 0.3). Static, about 600 '
                     'triangles.',
         glyph_brief='a white arc with one small square bead in its middle'),
    dict(key='LAGRANGE_POINT', name='Lagrange Point', terr=[CIS], reveal='TECH_MASS_DRIVER',
         yields=(0, 2, 2), tiles=1400, uniq=3, glyph=-99, imp='LAGRANGE_DEPOT',
         pedia='[COLOR_HIGHLIGHT_TEXT]Lagrange Point[COLOR_REVERT] is one of the five places where the pull of the '
               'Earth and the Moon and the motion of a small body around them balance. Joseph-Louis Lagrange found the '
               'two stable ones, L4 and L5, in his study of the three-body problem in 1772. In 1974 Gerard K. O\'Neill '
               'proposed in Physics Today to build the first large space colonies at L4 or L5 and to supply them with '
               'lunar soil thrown into space by an electromagnetic launcher, the machine soon called the mass driver; '
               'the L5 Society took its name from the idea in 1975. Whatever is parked '
               'near L4 or L5 stays there without fuel, which makes these points the natural depots of near-Earth space.',
         icon_brief='Five small white points arranged around a grey Moon and a blue Earth, the two stable points (L4, '
                    'L5) drawn as glowing green rings.',
         model_brief='No ground. A faint green blended halo loop (an ellipse about 110 x 60 units, tilted 30 degrees) '
                     'at z 40 with a small beacon sphere (12 units) at its centre and a dozen tiny drifting grains '
                     'around it. Static, under 500 triangles.',
         glyph_brief='a small green ring with a white dot in its centre'),
    dict(key='MINIMOON', name='Minimoon', terr=[CIS], reveal='TECH_HZ_IN_SITU_RESOURCES',
         yields=(0, 3, 0), tiles=1400, uniq=3, glyph=-98, imp='CAPTURE_RIG',
         pedia='[COLOR_HIGHLIGHT_TEXT]Minimoon[COLOR_REVERT] is a small asteroid that the Earth\'s gravity holds for a '
               'while before letting it go. 2006 RH120, a few metres across, circled the Earth from 2006 to 2007; 2020 '
               'CD3 was found in February 2020 near the end of a stay of more than a year; and 2024 PT5, about ten metres '
               'across, passed through the Earth-Moon system from 29 September to 25 November 2024 without completing a '
               'full circle. Such visitors arrive without anyone having to fetch them. A habitat that can match orbits '
               'with one can keep it for good and mine it in its own neighbourhood.',
         icon_brief='A small lumpy grey rock tumbling in black space, a thin looping dashed orbit line around a distant '
                    'blue Earth behind it.',
         model_brief='No ground. One lumpy grey-brown rock, 45-60 units across, centred at z 45, slightly tilted, with a '
                     'few bright metallic flecks; a faint dark disc decal at z 3 (alpha 0.35). Static, 800-1,200 '
                     'triangles.',
         glyph_brief='a small grey potato-shaped rock with a thin white loop around it'),
    dict(key='GRAVEYARD_ORBIT', name='Graveyard Orbit', terr=[CIS], reveal='TECH_HZ_ORBITAL_DEBRIS_REMEDIATION',
         yields=(0, 2, 1), tiles=2100, uniq=3, glyph=-97, imp='SALVAGE_TENDER',
         pedia='[COLOR_HIGHLIGHT_TEXT]Graveyard Orbit[COLOR_REVERT] is the band a few hundred kilometres above the '
               'geostationary arc where operators park satellites at the end of their working lives, so that dead '
               'machines do not drift through the working positions below. International guidelines set the least '
               'height of this disposal orbit. Hundreds of spent satellites and upper stages circle there: aluminium '
               'frames, solar cells, electronics and tanks that cost a great deal to lift and that nobody uses any more. '
               'It is the salvage yard of the first space age, and also its museum.',
         icon_brief='A loose cluster of dark, tumbling old satellites with faded solar panels against black space, one '
                    'of them catching the sunlight.',
         model_brief='No ground. Four to six small derelict satellites (drums, boxes, a cylinder with a broken solar '
                     'wing), 10-25 units each, scattered over about 120 units at z 30-60, each tilted differently; '
                     'dull grey and gold foil textures. Static, about 1,000 triangles.',
         glyph_brief='a tilted grey drum with one broken wing'),
    dict(key='LOW_ENERGY_CORRIDOR', name='Low-Energy Corridor', terr=[OUTER], reveal='TECH_ASTROGATION_CONSTELLATION',
         yields=(0, 0, 3), tiles=1000, uniq=4, glyph=-96, imp='CORRIDOR_BEACON',
         pedia='[COLOR_HIGHLIGHT_TEXT]Low-Energy Corridor[COLOR_REVERT] is a stretch of the paths between the planets '
               'that cost almost no fuel: tubes of orbits running through the Lagrange points of the Sun and each '
               'planet. Martin Lo called the whole web the Interplanetary Superhighway, Shane Ross the Interplanetary '
               'Transport Network. In 2000 they and their colleagues showed that comets such as Oterma switch between orbits outside and inside '
               'Jupiter\'s by following such tubes, and NASA\'s Genesis probe, launched in 2001, used them on its way to '
               'the Sun-Earth L1 point and back. Where several tubes cross, slow freight can change course for nothing '
               'but patience.',
         icon_brief='Several faint glowing tubes of light twisting through black space and crossing at one bright point, '
                    'a small cargo pod riding one of them.',
         model_brief='No ground. Two or three translucent blended ribbons (width 10-14 units) that curve through the plot '
                     'at z 30-55 and cross near the centre, faint cyan glow; a 6-unit bright node where they cross. '
                     'Static, under 400 triangles.',
         glyph_brief='two crossing cyan curves'),
    dict(key='EXTINCT_COMET', name='Extinct Comet', terr=[INNER], reveal='TECH_HZ_COMET_HARVESTING',
         yields=(1, 1, 0), tiles=2500, uniq=3, glyph=-95, imp='ASTEROID_PROCESSING_RIG', health=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Extinct Comet[COLOR_REVERT] is a comet that has lost the ices near its surface '
               'and now looks like an asteroid. A crust of dark dust seals in whatever water and frozen gases remain '
               'deeper down. Astronomers suspect several near-Earth asteroids of being such dead comets: 3200 Phaethon, '
               'discovered in 1983, is the parent body of the Geminid meteor shower, a habit usually left to comets. '
               'For a habitat in the inner system an extinct comet is a store of water and carbon much closer than the '
               'ices of the outer planets.',
         icon_brief='A dark, coal-black elongated rock with a faint pale streak of dust trailing behind it.',
         model_brief='No ground. A dark elongated nucleus (55-75 units long) at z 45 with a dusty matte surface and one '
                     'or two brighter pale scars; a very faint blended dust wisp behind it (alpha 0.2). Static, about '
                     '1,000 triangles.',
         glyph_brief='a black oval with a short grey tail'),
    dict(key='CARBONACEOUS_ASTEROID', name='Carbonaceous Asteroid', terr=[INNER], reveal='TECH_ASTEROID_EXTRACTION',
         yields=(1, 2, 0), tiles=2500, uniq=3, glyph=-94, imp='ASTEROID_PROCESSING_RIG', health=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Carbonaceous Asteroid[COLOR_REVERT] is one of the dark, primitive asteroids rich '
               'in carbon compounds and in clay minerals that hold water in their crystals. Two missions brought pieces '
               'of such bodies to Earth: the Japanese probe Hayabusa2 returned samples of Ryugu in December 2020, and '
               'NASA\'s OSIRIS-REx dropped its capsule with dust from Bennu in the desert of Utah in September 2023. '
               'Both samples held water-bearing minerals and organic molecules. Heated, such rock gives up water, carbon '
               'dioxide and a tar of organics: feedstock for air, plastics and fuel.',
         icon_brief='A dark spinning-top shaped asteroid strewn with boulders, faintly lit from one side.',
         model_brief='No ground. A dark spinning-top shaped rubble pile (diamond profile, 50-65 units wide) at z 45, '
                     'surface strewn with small boulders; very dark grey, matte. Static, 1,000-1,500 triangles.',
         glyph_brief='a dark grey diamond shape with lighter dots'),
    dict(key='EARTH_TROJAN', name='Earth Trojan', terr=[INNER], reveal='TECH_NANOMINING',
         yields=(0, 2, 1), tiles=7400, uniq=8, glyph=-93, imp='ASTEROID_PROCESSING_RIG',
         pedia='[COLOR_HIGHLIGHT_TEXT]Earth Trojan[COLOR_REVERT] is an asteroid that shares the Earth\'s orbit, '
               'running about sixty degrees ahead of it around the Sun near a Lagrange point of the Sun and the Earth. '
               'The first, 2010 TK7, about three hundred metres across, was found by the WISE infrared survey telescope '
               'and announced in 2011. The second, 2020 XL5, about a kilometre across, was found in December 2020, '
               'confirmed as a Trojan in February 2022 and should keep its place for at least four thousand years. Seen from the Earth such bodies stay near '
               'the Sun in the sky, which is why so few are known.',
         icon_brief='A small grey asteroid in black space with a faint blue dot of the Earth far in the distance at the '
                    'same height, a dashed arc joining them.',
         model_brief='No ground. A rounded grey stony asteroid (40-55 units) at z 45 with a faint blue-white rim light '
                     'on one side; faint dark disc decal at z 3. Static, about 900 triangles.',
         glyph_brief='a grey dot beside a small blue dot on one arc'),
    dict(key='TROJAN_SWARM', name='Trojan Swarm', terr=[OUTER], reveal='TECH_HZ_SELF_REPLICATING_MACHINES',
         yields=(0, 3, 1), tiles=1100, uniq=3, glyph=-92, imp='TROJAN_MINING_STATION',
         pedia='[COLOR_HIGHLIGHT_TEXT]Trojan Swarm[COLOR_REVERT] is part of the great clouds of asteroids that share '
               'Jupiter\'s orbit, sixty degrees ahead of the planet or behind it. Max Wolf found the first, 588 '
               'Achilles, in 1906, and the custom of naming them after the heroes of the Trojan War followed. More than '
               'ten thousand are known today. NASA\'s Lucy probe, launched in October 2021, is to visit several of them '
               'between 2027 and 2033, because they may be leftovers of the material from which the outer planets '
               'formed. For miners the swarm is a whole archipelago of bodies in one stable place.',
         icon_brief='A dense field of many small reddish-brown asteroids at different distances, a striped Jupiter '
                    'small and far behind.',
         model_brief='No ground. Eight to twelve small reddish-brown rocks (6-22 units) loosely grouped over about 130 '
                     'units at z 25-65, different sizes and tilts. Static, about 1,200 triangles.',
         glyph_brief='a cluster of five reddish dots'),
    dict(key='CENTAUR_PLANETOID', name='Centaur Planetoid', terr=[OUTER], reveal='TECH_KUIPER_BELT_EXPLORATION',
         yields=(1, 1, 1), tiles=1100, uniq=3, glyph=-91, imp='VOLATILE_EXTRACTION_RIG', health=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Centaur Planetoid[COLOR_REVERT] is an icy body that wanders between the orbits '
               'of Jupiter and Neptune. Charles Kowal found the first, 2060 Chiron, in 1977; years later it grew a faint '
               'coma like a comet. Centaurs are thought to have escaped from the Kuiper belt on their way inwards, and '
               'their orbits last only a few million years before a giant planet throws them out or turns them into '
               'short-period comets. One of them, 10199 Chariklo, even has two thin rings. For the outer system they '
               'are moving mines of ice.',
         icon_brief='A reddish icy body with a faint hazy coma, drifting between a pale Saturn on one side and a blue '
                    'Neptune far off on the other.',
         model_brief='No ground. A reddish-grey icy body (55-70 units) at z 45 with brighter frosty patches and a very '
                     'faint blended haze around it (alpha 0.15). Static, about 1,000 triangles.',
         glyph_brief='a reddish circle with a pale halo'),
    dict(key='JUPITER_FAMILY_COMET', name='Jupiter-Family Comet', terr=[OUTER], reveal='TECH_FUSION_SPACECRAFT',
         yields=(1, 1, 1), tiles=1100, uniq=3, glyph=-90, imp='VOLATILE_EXTRACTION_RIG', health=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Jupiter-Family Comet[COLOR_REVERT] is a short-period comet whose orbit Jupiter '
               'controls, coming back to the Sun every few years. The best known, 67P/Churyumov-Gerasimenko, was found '
               'in 1969: the European probe Rosetta accompanied it from August 2014 to September 2016, and its lander Philae '
               'touched down on it in November 2014. Rosetta measured the water the comet gave off and found its dust '
               'rich in organic molecules. Because such comets return on a known timetable, a crew can meet one, ride '
               'it through its active season and leave again.',
         icon_brief='A two-lobed dark comet nucleus with thin bright jets of gas and a soft tail, against black space.',
         model_brief='No ground. A dark two-lobed nucleus (60-75 units long) at z 45 with two or three thin bright '
                     'blended jets and a short soft tail pointing along a map diagonal. Static, about 1,200 triangles.',
         glyph_brief='a dark double lump with a short white tail'),
    dict(key='SCATTERED_DISC_OBJECT', name='Scattered-Disc Object', terr=[TNO], reveal='TECH_PLANET_SCOUTING',
         yields=(1, 2, 0), tiles=220, uniq=3, glyph=-89, imp='ICE_DWARF_STATION',
         pedia='[COLOR_HIGHLIGHT_TEXT]Scattered-Disc Object[COLOR_REVERT] is an icy dwarf world on a long, steep orbit '
               'beyond Neptune, flung there by encounters with the planet long ago. Eris, the largest known, was found on '
               'images taken in 2003 and announced in 2005. Because it seemed larger than Pluto, the International '
               'Astronomical Union defined the word planet in 2006 and made both of them dwarf planets. Such bodies are '
               'rock and ice under frosts of methane and nitrogen: the last great stores of volatiles before '
               'interstellar space.',
         icon_brief='A pale, almost white icy dwarf planet lit faintly by a tiny distant Sun.',
         model_brief='No ground. A pale grey-white sphere (50-65 units) at z 45 with soft brighter frost patches and a '
                     'darker band; faint dark disc decal at z 3. Static, about 800 triangles.',
         glyph_brief='a white circle with a small grey patch'),
    dict(key='GRAVITATIONAL_FOCUS', name='Gravitational Focus', terr=[TNO], reveal='TECH_HZ_GRAVITATIONAL_LENSING',
         yields=(0, 0, 4), tiles=650, uniq=6, glyph=-88, imp='FOCAL_STATION', happy=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Gravitational Focus[COLOR_REVERT] is the region beyond about 550 times the '
               'Earth\'s distance from the Sun where light from a distant source, bent by the Sun\'s gravity, comes to '
               'a focus. Von R. Eshleman pointed out in Science in 1979 that a receiver there could use the Sun as a '
               'lens of enormous gain, for observing and for communication over interstellar distances. Claudio Maccone '
               'has worked out such a mission, called FOCAL, since the 1990s. The focus is not a point but a line '
               'running outward from the Sun behind every star one might wish to watch.',
         icon_brief='A thin bright ring of light (an Einstein ring) around a dark disc, with a straight faint line '
                    'running out from it into black space.',
         model_brief='No ground. A thin glowing blended ring (diameter 60 units) at z 45, facing the camera at an angle, '
                     'with a faint straight line of light 150 units long passing through its centre. Static, under 300 '
                     'triangles.',
         glyph_brief='a thin yellow ring with a line through it'),
    dict(key='HELIOPAUSE', name='Heliopause', terr=[TNO], reveal='TECH_HZ_INTERSTELLAR_PRECURSORS',
         yields=(0, 0, 3), tiles=260, uniq=3, glyph=-87, imp='HELIOPAUSE_STATION', happy=1,
         pedia='[COLOR_HIGHLIGHT_TEXT]Heliopause[COLOR_REVERT] is the boundary where the wind of charged particles '
               'streaming from the Sun meets the thin gas between the stars and can push no further. Voyager 1 crossed '
               'it on 25 August 2012, about 121 times the Earth\'s distance from the Sun, and Voyager 2 followed on 5 '
               'November 2018. Their instruments saw the solar wind die away and the density of the surrounding plasma '
               'jump. Engineers at the Johns Hopkins Applied Physics Laboratory have since studied an Interstellar Probe '
               'that would cross it faster and sample what lies outside.',
         icon_brief='A huge faint curved glowing sheet, blue on one side and violet on the other, with a tiny probe '
                    'crossing it.',
         model_brief='No ground. A large translucent curved sheet (about 160 units wide, 70 high) standing at z 10-80 '
                     'across the plot, blended, pale blue fading to violet, alpha at most 0.3, with a soft bright edge. '
                     'Static, under 300 triangles.',
         glyph_brief='a blue curved line with a violet one beside it'),
]

# ------------------------------------------------------------------------------------------------ improvements
# base = YieldChanges; rungs = TechYieldChanges (same techs as the live ladders). Parity rule (DECISIONS 11, Q-D):
# improvement + resource tile never below the best live improvement of the terrain and at most 25 percent above
# (verify_br.py). Improvement food 0-2 (Q-F). nif / kfm / scale: a live model, as batch OT did.
I = [
    dict(key='GEOSTATIONARY_PLATFORM', name='Geostationary Platform', tech='TECH_HZ_ORBITAL_SOLAR_POWER',
         base=(0, 3, 5), rungs=[(OM, (0, 3, 4)), (CA, (1, 3, 3)), (SL, (1, 4, 4)), (SE, (0, 5, 5))],
         time=3000, gold=500, nif='Art/Units/FinalFrontier_Starbase/Starbase.nif',
         kfm='Art/Units/FinalFrontier_Starbase/Starbase.kfm', scale='0.3', hotkey='KB_S',
         pedia='A Geostationary Platform holds one of the positions of the arc: a frame of truss carrying collectors, '
               'transmitters and docking ports that keeps its place with small electric thrusters. Glaser\'s idea of '
               'beaming sunlight down as microwaves matters less to a habitat than the simpler gifts of the slot: power '
               'around the clock and a fixed line of sight to half the Earth. The platform pays for its position by '
               'relaying power and data to everything nearby.',
         icon_brief='A truss platform with wide square solar collectors and a dish antenna pointing down at a blue '
                    'Earth below.'),
    dict(key='LAGRANGE_DEPOT', name='Lagrange Depot', tech='TECH_MASS_DRIVER',
         base=(0, 3, 4), rungs=[(AP, (1, 0, 0)), (OM, (0, 7, 7)), (SO, (0, 1, 1)), (SL, (0, 5, 4)), (AS, (0, 4, 4)),
                                (SE, (1, 10, 10)), (KA, (0, 13, 14))],
         time=2500, gold=400, nif='Art/Units/FinalFrontier_Starbase/Starbase.nif',
         kfm='Art/Units/FinalFrontier_Starbase/Starbase.kfm', scale='0.2', hotkey='KB_L',
         pedia='A Lagrange Depot is a store that keeps itself in place. Tanks of propellant, bales of shielding and '
               'crates of spare parts are tethered into a loose cluster at a stable libration point, where they drift '
               'for years without needing fuel to stay put. Tugs from every habitat in near-Earth space take from it and '
               'add to it; the crew of the depot mostly counts, labels and inspects.',
         icon_brief='A loose cluster of white tanks and crates held together by thin tethers around a small control '
                    'module, the Moon in the background.'),
    dict(key='CAPTURE_RIG', name='Capture Rig', tech='TECH_HZ_IN_SITU_RESOURCES',
         base=(0, 4, 3), rungs=[(AP, (1, 0, 0)), (OM, (0, 8, 7)), (SO, (0, 1, 1)), (SL, (0, 5, 4)), (AS, (0, 4, 4)),
                                (SE, (1, 10, 10)), (KA, (0, 14, 13))],
         time=2500, gold=400, nif='Art/Structures/Improvements/Core_Mine/coremine.nif',
         kfm='Art/Structures/Improvements/Mine/Mine_Modern.kfm', scale='0.6', hotkey='KB_R',
         pedia='A Capture Rig matches orbits with a minimoon while the Earth still holds it, wraps the rock in a bag of '
               'woven fibre and fires slow electric thrusters until it is bound for good. Then the same rig becomes a '
               'mine: it cuts, crushes and sorts the body piece by piece and sends metal and stone to the habitats that '
               'bought the claim. Nothing has to be fetched from the belt; the rock came by itself.',
         icon_brief='A grey rock wrapped in a silver bag of netting, a small craft with blue thruster glow attached to '
                    'it.'),
    dict(key='SALVAGE_TENDER', name='Salvage Tender', tech='TECH_HZ_ORBITAL_DEBRIS_REMEDIATION',
         base=(1, 11, 11), rungs=[(SO, (0, 1, 1)), (SL, (0, 5, 4)), (AS, (0, 4, 4)), (SE, (1, 10, 10)), (KA, (0, 13, 14))],
         time=3000, gold=500, nif='Art/Units/FinalFrontier_Starbase/Starbase.nif',
         kfm='Art/Units/FinalFrontier_Starbase/Starbase.kfm', scale='0.15', hotkey='KB_S',
         pedia='A Salvage Tender works the graveyard orbit. It approaches a dead satellite, stops its tumble with a soft '
               'grapple, cuts away panels, tanks and wiring and sorts the metal for the smelters. Every object is first '
               'photographed and logged, because some of them are the first machines a people ever put into orbit. What '
               'can be used again is used again; what cannot is lowered to burn up in the atmosphere.',
         icon_brief='A small work craft with two robot arms holding an old drum-shaped satellite, sparks of a cutting '
                    'tool at the joint.'),
    dict(key='CORRIDOR_BEACON', name='Corridor Beacon', tech='TECH_ASTROGATION_CONSTELLATION',
         base=(0, 1, 6), rungs=[(SO, (0, 3, 5)), (PM, (0, 2, 3)), (MA, (0, 1, 3)), (SL, (0, 2, 4)), (APL, (0, 3, 7)),
                                (AS, (0, 4, 6)), (SE, (1, 4, 6)), (KA, (0, 1, 2))],
         time=2500, gold=400, nif='Art/Structures/buildings/Lighthouse/Lighthouse.nif', kfm='', scale='0.6',
         hotkey='KB_O',
         pedia='A Corridor Beacon marks a place where several low-energy paths cross. It carries clocks, radio ranging '
               'and a long memory of positions, so that slow freight in the network knows exactly when to nudge itself '
               'onto the next tube. A small crew answers questions from ships months away and keeps the timetables of '
               'transfers that take years. The beacon charges for its service by the tonne.',
         icon_brief='A slim beacon tower in space with a rotating light and three antennas, faint glowing paths of '
                    'light crossing behind it.'),
    dict(key='ASTEROID_PROCESSING_RIG', name='Asteroid Processing Rig', tech='TECH_NANOMINING',
         base=(0, 3, 3), rungs=[(PS, (0, 6, 2)), (SO, (0, 2, 2)), (PM, (0, 2, 2)), (MA, (1, 3, 2)), (SL, (0, 3, 3)),
                                (AS, (0, 6, 5)), (SE, (1, 6, 6)), (KA, (0, 2, 2))],
         time=3000, gold=500, nif='Art/Structures/Improvements/Core_Mine/coremine.nif',
         kfm='Art/Structures/Improvements/Mine/Mine_Modern.kfm', scale='0.8', hotkey='KB_A',
         pedia='An Asteroid Processing Rig fastens itself to a small body of the inner system and takes it apart from '
               'the outside in. A mirror heats the surface under a sealed hood; water, carbon dioxide and organic vapours '
               'are frozen out and stored, and the dry rock that remains is sorted for metals. The same rig serves a dead '
               'comet, a carbonaceous rock or an Earth Trojan; only the yield changes.',
         icon_brief='A dark asteroid with a domed hood on its surface, a bright mirror beside it focusing sunlight onto '
                    'the hood.'),
    dict(key='VOLATILE_EXTRACTION_RIG', name='Volatile Extraction Rig', tech='TECH_KUIPER_BELT_EXPLORATION',
         base=(1, 2, 2), rungs=[(SO, (0, 5, 2)), (PM, (0, 2, 2)), (MA, (0, 2, 2)), (SL, (0, 3, 3)), (APL, (0, 5, 5)),
                                (AS, (0, 5, 4)), (SE, (1, 5, 5)), (KA, (0, 1, 1))],
         time=3000, gold=500, nif='Art/Structures/Improvements/Condenser/condenser.nif', kfm='', scale='0.15',
         hotkey='KB_M',
         pedia='A Volatile Extraction Rig anchors to an icy body of the outer system and mines its ice. Drills and heated '
               'probes melt water, ammonia and frozen gases; distillers separate them; tanks full of the product leave '
               'by slow transfer for the habitats that need water, air and propellant. So far from the Sun the rig runs '
               'on a reactor, not on mirrors, and its radiators glow faintly against the dark.',
         icon_brief='A drilling rig standing on a pale icy surface, white vapour rising from a borehole into a tank, '
                    'a small reactor module with glowing radiator fins.'),
    dict(key='TROJAN_MINING_STATION', name='Trojan Mining Station', tech='TECH_HZ_SELF_REPLICATING_MACHINES',
         base=(0, 8, 3), rungs=[(PM, (0, 2, 2)), (MA, (0, 2, 2)), (SL, (0, 4, 2)), (APL, (1, 5, 4)), (AS, (0, 6, 4)),
                                (SE, (1, 6, 4)), (KA, (0, 1, 1))],
         time=3500, gold=600, nif='Art/Structures/Improvements/Core_Mine/coremine.nif',
         kfm='Art/Structures/Improvements/Mine/Mine_Modern.kfm', scale='1.0', hotkey='KB_T',
         pedia='A Trojan Mining Station works a group of bodies in Jupiter\'s Trojan swarm rather than a single rock. Its '
               'small mining craft fly out to neighbouring asteroids, take what is worth taking and come back, while the '
               'station refines, stores and ships the product. The swarm is large and its orbits are stable for billions '
               'of years, so a station can count on its claim for a very long time.',
         icon_brief='A central station among several small reddish asteroids, tiny craft flying between them on '
                    'dotted paths.'),
    dict(key='ICE_DWARF_STATION', name='Ice Dwarf Station', tech='TECH_PLANET_SCOUTING',
         base=(1, 11, 7), rungs=[(SL, (0, 3, 3)), (APL, (0, 5, 4)), (AS, (0, 5, 5)), (SE, (1, 5, 4)), (KA, (0, 2, 1))],
         time=4000, gold=700, nif='Art/Structures/Improvements/Condenser/condenser.nif', kfm='', scale='0.2',
         hotkey='KB_I',
         pedia='An Ice Dwarf Station sits on a body of the scattered disc. Its crews quarry ices of water, nitrogen and '
               'methane at temperatures not far above absolute zero and pack them for the long journey inwards. Few '
               'places are lonelier: light from the station takes more than half a day to reach the inner system, and '
               'the station is as much a waystation and radio relay for the far dark as it is a mine.',
         icon_brief='A small domed station with a tall antenna on a white frozen plain, a pinpoint Sun on the black '
                    'horizon.'),
    dict(key='FOCAL_STATION', name='Focal Station', tech='TECH_HZ_GRAVITATIONAL_LENSING',
         base=(0, 8, 13), rungs=[(SL, (0, 3, 3)), (APL, (0, 4, 5)), (AS, (0, 5, 5)), (SE, (1, 4, 5)), (KA, (0, 2, 2))],
         time=4000, gold=800, nif='Art/Structures/Improvements/Solar/soltown.nif', kfm='', scale='0.6', hotkey='KB_F',
         pedia='A Focal Station is a receiver placed on the focal line of the Sun\'s gravitational lens: a dish, a '
               'coronagraph to block the glare of the Sun itself, and engines to creep slowly outward along the line '
               'while it listens. Through the lens a faint signal from far away arrives very greatly amplified, which '
               'makes the station a relay for the longest links a people has as much as an instrument.',
         icon_brief='A large dish antenna with a black occulting disc in front of it, facing back towards a tiny Sun '
                    'surrounded by a thin ring of light.'),
    dict(key='HELIOPAUSE_STATION', name='Heliopause Station', tech='TECH_HZ_INTERSTELLAR_PRECURSORS',
         base=(0, 2, 5), rungs=[(SO, (0, 3, 5)), (PM, (0, 2, 2)), (MA, (0, 2, 2)), (SL, (0, 3, 3)), (APL, (0, 4, 6)),
                                (AS, (0, 5, 5)), (SE, (1, 4, 5)), (KA, (0, 1, 2))],
         time=4000, gold=700, nif='Art/Structures/buildings/Lighthouse/Lighthouse.nif', kfm='', scale='0.8',
         hotkey='KB_P',
         pedia='A Heliopause Station keeps watch at the edge of the Sun\'s wind. Its instruments measure particles and '
               'magnetic fields on both sides of the boundary, which moves in and out with the eleven-year cycle of the '
               'Sun, and it serves as the last relay for probes heading outward. It is the farthest place where a people '
               'keeps a permanent post, and its crews change only once in many years.',
         icon_brief='A lone station with long sensor booms, a faint glowing curtain of light (the boundary) stretching '
                    'behind it.'),
]

# ------------------------------------------------------------------------------------------------ buildings
# fx: yields (f,p,c), commerce (gold, research, culture, espionage), health, happy, specialists [(type, n)],
#     trademod, spacemod. Category: near-Earth resources CISLUNAR alone, the rest SOLAR_SYSTEM alone.
B = [
    dict(key='GEOSTATIONARY_POWER_RELAY', name='Geostationary Power Relay', res='GEOSTATIONARY_ARC',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 4), ('FLAVOR_GOLD', 4)],
         fx=dict(yields=(0, 8, 0), commerce=(20, 0, 0, 0)), one_line='+8 production, +20 gold',
         pedia='Power from a satellite in the geostationary arc does not have to go down to the Earth. A habitat beside '
               'its own slot receives it on a light rectenna, a mesh of small antennas and diodes that turns microwaves '
               'back into current, as Peter Glaser\'s proposal of 1968 described it for receivers on the ground. The '
               'relay buys power from the platforms by the hour and sells it on to the works and households of the '
               'habitat, which no longer have to build every collector themselves.',
         strategy='Gives production and gold. Build it in a near-Earth habitat that has a Geostationary Arc in its radius.',
         icon_brief='A wide flat mesh of fine wires (a rectenna) on the hull of a habitat, a faint beam of microwaves '
                    'coming down onto it from a bright point above.'),
    dict(key='KORDYLEWSKI_DUST_SURVEY', name='Kordylewski Dust Survey', res='LAGRANGE_POINT',
         advisor='ADVISOR_SCIENCE', flavors=[('FLAVOR_SCIENCE', 5), ('FLAVOR_CULTURE', 2)],
         fx=dict(commerce=(0, 15, 10, 0)), one_line='+15 research, +10 culture',
         pedia='In 1961 the Polish astronomer Kazimierz Kordylewski reported two faint clouds of dust at the points L4 '
               'and L5 of the Earth and the Moon. For decades many astronomers doubted them; in 2018 a Hungarian team '
               'published measurements of polarised light that support a cloud at L5. A habitat near a libration point '
               'sends sweeper craft through the cloud and catches its grains, dust gathered there from comets, from the '
               'Moon and from interplanetary space, and the survey publishes what they hold.',
         strategy='Gives research and some culture. Build it in a near-Earth habitat that has a Lagrange Point in its '
                  'radius.',
         icon_brief='A small sweeper craft with a wide glowing collector grid flying through a faint reddish cloud of '
                    'dust, the Earth and Moon small in the distance.'),
    dict(key='MINIMOON_ORE_WORKS', name='Minimoon Ore Works', res='MINIMOON',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 6)],
         fx=dict(yields=(0, 10, 0), specialists=[('SPECIALIST_ENGINEER', 1)]), one_line='+10 production, 1 engineer slot',
         pedia='Ore from a captured minimoon reaches the habitat in sorted lumps, and the Ore Works turns it into stock: '
               'crushers, magnetic separators and furnaces for the grains of iron and nickel that most small asteroids '
               'contain. Because the source circles in the habitat\'s own neighbourhood, the works never waits for '
               'freight from the belt, and its engineers can go out to the rock and back within a shift.',
         strategy='Gives production and a slot for an engineer. Build it in a near-Earth habitat that has a Minimoon in '
                  'its radius.',
         icon_brief='Glowing furnaces and conveyor belts inside a habitat bay, lumps of grey ore falling into a crusher.'),
    dict(key='DERELICT_HERITAGE_SURVEY', name='Derelict Heritage Survey', res='GRAVEYARD_ORBIT',
         advisor='ADVISOR_CULTURE', flavors=[('FLAVOR_CULTURE', 5), ('FLAVOR_SCIENCE', 2)],
         fx=dict(commerce=(0, 10, 20, 0), happy=2), one_line='+20 culture, +10 research, +2 happiness',
         pedia='Before the salvage tenders cut anything up, the Heritage Survey decides what to keep. Its archivists '
               'identify each derelict from old launch registers, photograph it and choose the machines that deserve to '
               'be preserved whole: early weather and communication satellites, spent rocket stages bearing the flags of '
               'states that no longer exist. Lower down, Vanguard 1, launched in 1958, is still the oldest human object '
               'circling the Earth; the survey treats every such survivor as a monument and every scrap as a document.',
         strategy='Gives culture, research and happiness. Build it in a near-Earth habitat that has a Graveyard Orbit in '
                  'its radius.',
         icon_brief='An old small spherical satellite with long thin antennas displayed in a softly lit museum bay, a '
                    'label plate beneath it.'),
    # review 2026-11-15: was "Transfer Window Office" (selling route plans and timetables) - too close to BE's
    # Trajectory Breeding Office, which sells evolved schedules; re-angled to the place itself: the toll of one
    # crossing. Same class, cost and effect.
    dict(key='CORRIDOR_TOLL_HOUSE', name='Corridor Toll House', res='LOW_ENERGY_CORRIDOR',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 6)],
         fx=dict(commerce=(35, 0, 0, 0), trademod=3), one_line='+35 gold, trade-route yield +3 percent',
         pedia='A crossing of low-energy paths is a narrow place. Freight drifting along one tube can switch to another '
               'only near the crossing and only while the planets stand right, and the habitat beside it holds the '
               'gate. The Toll House keeps the crossing in order: it counts the cargoes coming in on every tube, '
               'spaces the slow freighters so that none meet in the same narrow window, and charges a fee on every '
               'tonne that changes course on its watch. The fee is small; the traffic never stops.',
         strategy='Gives gold and raises the yield of trade routes, which pay only in a city joined to others by '
                  'trajectory routes. Build it in a deep-space habitat that has a Low-Energy Corridor in its radius.',
         icon_brief='A small toll office beside two crossing glowing paths in black space, slow cargo pods queued at '
                    'the crossing under a counter display.'),
    dict(key='COMET_WATER_WORKS', name='Comet Water Works', res='EXTINCT_COMET',
         advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 5)],
         fx=dict(yields=(6, 0, 0), health=2), one_line='+6 food, +2 health',
         pedia='Water from a dead comet leaves the processing rigs as dirty ice mixed with dust, carbon dioxide and '
               'ammonia. The Comet Water Works melts, filters and distils it into drinking water, separates the gases '
               'for the air plant and sends the rest to the greenhouses. A habitat of the inner system that draws its '
               'water from a neighbour instead of the outer planets lives with a wider margin and pays less for every '
               'litre.',
         strategy='Gives food and health. Build it in a deep-space habitat that has an Extinct Comet in its radius.',
         icon_brief='Tall clear distillation columns with blue water flowing between them, dark lumps of comet ice '
                    'melting in a heated tank.'),
    dict(key='CARBON_FEEDSTOCK_WORKS', name='Carbon Feedstock Works', res='CARBONACEOUS_ASTEROID',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 6)],
         fx=dict(yields=(0, 15, 0)), one_line='+15 production',
         pedia='A carbonaceous asteroid holds carbon in forms that industry can use directly: tar-like organic '
               'compounds, carbonates and grains of graphite. The Feedstock Works cracks and refines them into the raw '
               'material of plastics, composite fibres and lubricants, so that the factories of the habitat no longer '
               'depend on carbon shipped up from the Earth or down from the outer system.',
         strategy='Gives production. Build it in a deep-space habitat that has a Carbonaceous Asteroid in its radius.',
         icon_brief='Black crumbly rock fed into a hot retort, dark liquid and spools of black fibre coming out of the '
                    'other end.'),
    dict(key='TROJAN_WAYSTATION', name='Trojan Waystation', res='EARTH_TROJAN',
         advisor='ADVISOR_SCIENCE', flavors=[('FLAVOR_SCIENCE', 4), ('FLAVOR_GOLD', 3)],
         fx=dict(commerce=(10, 20, 0, 0), specialists=[('SPECIALIST_SCIENTIST', 1)]),
         one_line='+20 research, +10 gold, 1 scientist slot',
         pedia='An Earth Trojan keeps its distance from the Earth for thousands of years and can be reached with little '
               'fuel from near-Earth space, which makes it a natural stopping place. The Waystation on one gathers the '
               'scientists who study these rare bodies and the navigators who plan routes past them, and it rents berths '
               'to ships waiting for their next transfer. Its guest book is one of the longest in the inner system.',
         strategy='Gives research, gold and a slot for a scientist. Build it in a deep-space habitat that has an Earth '
                  'Trojan in its radius.',
         icon_brief='A small station docked to a grey asteroid, a ship waiting beside it, the blue Earth a bright dot '
                    'far away.'),
    # review 2026-11-15: was "Trojan Assay Office" - the same service as BE's Orbital Assay Office (assay offices are
    # BE's theme, DECISIONS 12); new subject on the same technology, same class, cost and effect.
    dict(key='TROJAN_CLAIMS_SURVEY', name='Trojan Claims Survey', res='TROJAN_SWARM',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_GOLD', 5), ('FLAVOR_SCIENCE', 2)],
         fx=dict(commerce=(30, 10, 0, 0)), one_line='+30 gold, +10 research',
         pedia='In the summer of 1980 a NASA study at the University of Santa Clara, published as Advanced Automation for '
               'Space Missions and edited by Robert Freitas and William Gilbreath, worked out a factory that could build '
               'copies of itself from the materials around it. In Jupiter\'s Trojan swarm such machines do work that no '
               'crew could finish: small prospector craft, each able to copy itself from the rock it lands on, spread '
               'through thousands of bodies, sample them and report back. The Claims Survey keeps those reports. It '
               'charts every body the craft have visited, registers the claims on it and sells the charts and the right '
               'to mine, and scientists read its archive of a swarm as old as the planets.',
         strategy='Gives gold and research. Build it in a deep-space habitat that has a Trojan Swarm in its radius.',
         icon_brief='A large wall chart of many small reddish asteroids, several marked with claim flags, and a tiny '
                    'spider-like prospector craft drawn beside a copy of itself.'),
    # review 2026-11-15: was "Centaur Ice Depot" - the same thing as the live Comet Cistern (round 3) on the same
    # technology (Kuiper Belt Exploration: a captured icy body tapped for water, air and farms); new subject, same
    # class, cost and effect.
    dict(key='CENTAUR_THOLIN_WORKS', name='Centaur Tholin Works', res='CENTAUR_PLANETOID',
         advisor='ADVISOR_GROWTH', flavors=[('FLAVOR_GROWTH', 4), ('FLAVOR_PRODUCTION', 2)],
         fx=dict(yields=(5, 5, 0), health=2), one_line='+5 food, +5 production, +2 health',
         pedia='In 1979 Carl Sagan and Bishun Khare gave the name tholins to the reddish-brown organic tars that form '
               'when ultraviolet light or charged particles strike simple ices and gases. Spectra suggest that tholins '
               'colour the red surfaces of many centaurs, bodies that have escaped inward from the Kuiper belt. In 1990 a '
               'team led by Carol Stoker of NASA\'s Ames Research Center reported in Icarus that many kinds of soil '
               'bacteria can live on laboratory tholins as their only source of carbon. The Tholin Works scrapes the '
               'red crust from a centaur, feeds it to vats of such bacteria and turns it into dark, living soil for the '
               'farms of the habitat, while the ice beneath goes to its water plant.',
         strategy='Gives food, production and health. Build it in a deep-space habitat that has a Centaur Planetoid in '
                  'its radius.',
         icon_brief='Shovelfuls of brick-red crust tipped into glowing culture vats, dark crumbly soil coming out at the '
                    'other end into green planting beds.'),
    dict(key='COMET_RENDEZVOUS_WORKS', name='Comet Rendezvous Works', res='JUPITER_FAMILY_COMET',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 4), ('FLAVOR_GOLD', 3)],
         fx=dict(yields=(0, 15, 0), commerce=(10, 0, 0, 0)), one_line='+15 production, +10 gold',
         pedia='A Jupiter-family comet comes back on a timetable, and the Rendezvous Works keeps it. Months before each '
               'passage close to the Sun it sends crews and equipment to meet the nucleus; they mine through the active '
               'season, when the ice is easiest to reach, and leave before the comet swings outward again. Between '
               'returns the works refits its craft, stores what was brought back and sells it.',
         strategy='Gives production and gold. Build it in a deep-space habitat that has a Jupiter-Family Comet in its '
                  'radius.',
         icon_brief='A team of small craft landing beside bright jets on a dark comet nucleus, a calendar of orbits '
                    'shown as a ring in the corner.'),
    dict(key='CRYOVOLATILE_WORKS', name='Cryovolatile Works', res='SCATTERED_DISC_OBJECT',
         advisor='ADVISOR_ECONOMY', flavors=[('FLAVOR_PRODUCTION', 5), ('FLAVOR_GROWTH', 2)],
         fx=dict(yields=(0, 20, 0), health=2), one_line='+20 production, +2 health',
         pedia='Nitrogen and methane ice from a body of the scattered disc are scarce in the inner system and precious: '
               'nitrogen for breathable air and for growing plants, methane for fuel and chemistry. The Cryovolatile '
               'Works receives the frozen cargo from the ice dwarf stations, separates it at very low temperatures and '
               'puts it to work in the industry of the habitat. Its tanks hold the coldest things the city owns.',
         strategy='Gives production and health. Build it in a deep-space habitat that has a Scattered-Disc Object in its '
                  'radius.',
         icon_brief='Frosted white tanks and pipes glittering with ice, pale blue vapour curling from a valve.'),
    dict(key='FOCAL_RELAY_EXCHANGE', name='Focal Relay Exchange', res='GRAVITATIONAL_FOCUS',
         advisor='ADVISOR_SCIENCE', flavors=[('FLAVOR_SCIENCE', 5), ('FLAVOR_ESPIONAGE', 2)],
         fx=dict(commerce=(0, 45, 0, 15)), one_line='+45 research, +15 espionage',
         pedia='Von Eshleman\'s paper of 1979 pointed out that the Sun\'s gravitational lens could carry signals as well '
               'as gather light. The Focal Relay Exchange uses the focal stations as amplifiers for the longest links '
               'of the habitat: messages to the most distant probes travel faster and more surely through them, and the '
               'exchange sells that capacity to scientists and to anyone whose secrets need a channel that few others '
               'can tap.',
         strategy='Gives research and espionage. Build it in a deep-space habitat that has a Gravitational Focus in its '
                  'radius.',
         icon_brief='A control room with screens showing a ring of light around a dark disc, operators routing signals '
                    'on a glowing switchboard.'),
    dict(key='HELIOPAUSE_WATCH', name='Heliopause Watch', res='HELIOPAUSE',
         advisor='ADVISOR_SCIENCE', flavors=[('FLAVOR_SCIENCE', 4), ('FLAVOR_CULTURE', 3)],
         fx=dict(commerce=(0, 30, 10, 0), happy=2), one_line='+30 research, +10 culture, +2 happiness',
         pedia='The Heliopause Watch keeps the record of the Sun\'s boundary: how far out it lies, how it breathes with '
               'the solar cycle and what passes through it. The data from its station reach the habitat with a delay of '
               'most of a day, and the Watch publishes them openly. Many citizens follow its reports the way earlier '
               'generations followed polar expeditions, and schoolchildren learn the date when the first probe crossed.',
         strategy='Gives research, culture and happiness. Build it in a deep-space habitat that has a Heliopause in its '
                  'radius.',
         icon_brief='A wall-sized display of a glowing curved boundary around a tiny Sun, people watching it in a '
                    'darkened hall.'),
]
