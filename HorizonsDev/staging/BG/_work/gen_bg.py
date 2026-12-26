# -*- coding: ascii -*-
"""Generator of Horizons batch BG "Charters" (round 9 "Firmament", ROUND9_GUIDE 6.6).

    python gen_bg.py

Eight habitat charters (Types fixed by the guide) for orbital cities, each with a line of four buildings. Charters are
NOT exclusive (DECISIONS_R9 10): a city may hold all eight; size paces them through ONE-TIME population gates
(ConstructCondition Greater ATTRIBUTE_POPULATION): charter more than 30 citizens, line steps more than 40 / 90 / 160 /
240, each step needing its charter and the step before it in the city (PrereqInCityBuildings).

ONE table (LINES / B below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_BG_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BG_CIV4GameText.xml
  art_BG.tsv
  notes_BG.md            (= _work\\notes_head.md, hand-written, + the generated table and balance sums)
Edit here and re-run; never hand-edit the generated files.

Engine facts the batch relies on (DLL source HZ\\engine\\c2c\\Sources, read 2026-11-15):
  * ConstructCondition is read by CvBuildingInfo::read (CvBuildingInfo.cpp 2992, BoolExpr::read) and evaluated only in
    CvCity::canConstructInternal (CvCity.cpp 3015-3041), skipped when bTestVisible or bExposed. BoolExprGreater::evaluate
    (BoolExpr.cpp 1084) is a strict ">", CvGameObjectCity::getAttribute ATTRIBUTE_POPULATION (CvGameObject.cpp 929)
    returns CvCity::getPopulation(). CvCity::canContinueProduction (CvCity.cpp 3189) calls canConstruct(.., bContinue)
    every turn, so the city must stay above the line until the building is finished; a finished building is never
    re-tested (one-time gate).
  * PrereqInCityBuildings needs the prerequisite ACTIVE in the city (CvCity.cpp 2891-2904, isActiveBuilding).
  * iExperience is the XML name of the free-experience tag (CvBuildingInfo.cpp 2140); iSpaceProductionModifier only
    speeds spaceship projects (CvCity::getProductionModifier(ProjectTypes), CvCity.cpp 3970) - not used here.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BG))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9                                                     # read-only: slot plan and cost table

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
FIRST_HULL = 'BUILDING_HZ_BERNAL_SPHERE'
GATES = [30, 40, 90, 160, 240]          # charter, step 1 .. step 4: "more than N citizens while it is being built"

SCI, ENG, MER, ART, DOC, LAW, INV = ('SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER', 'SPECIALIST_MERCHANT',
                                     'SPECIALIST_ARTIST', 'SPECIALIST_DOCTOR', 'SPECIALIST_LAWYER',
                                     'SPECIALIST_INVESTIGATOR')
DIS, AIR, WAT, CRI, EDU, TOU = ('PROPERTY_DISEASE', 'PROPERTY_AIR_POLLUTION', 'PROPERTY_WATER_POLLUTION',
                                'PROPERTY_CRIME', 'PROPERTY_EDUCATION', 'PROPERTY_TOURISM')
SPACE_CRAFT = 'UNITCOMBAT_SPACE_WORKER'   # work crews, construction ships, shuttles, probes (no settlers: those are
                                          # UNITCOMBAT_SETTLER with an Early / Solar Sail / Nuclear Spaceship sub-combat)
EARLY_SHIP = 'UNITCOMBAT_EARLY_SPACESHIP'      # Cislunar Invader; sub-combat of the cislunar / lunar / planetary
                                               # settlers and the cargo tug (review, DECISIONS 21)
NUCLEAR_SHIP = 'UNITCOMBAT_NUCLEAR_SPACESHIP'  # the round-8 fusion warships, carriers, tenders, Attack Ship, Patrol
                                               # Corvette; sub-combat of worldships, seed ships, colony ark, torch freighter


# ---------------------------------------------------------------------------------------------- value helpers
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def ucprod(pairs):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', u), ('iUnitCombatProdModifier', n)])
                    for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


# ================================================================================================ THE TABLE
# A line: (word, display word, advisor). Each building: B(line, step, key, name, tech, eff, flav, summary, does,
# pedia, icon). key = Type without BUILDING_HZ_; step 0 = the charter (Type fixed by the guide).
# eff: list of (tag, value) in XML order; per-citizen tags (YieldPerPopChanges, CommercePerPopChanges,
# iHappinessPercentPerPopulation, iHealthPercentPerPopulation) only on step 0 and step 4 (guide 6.6).
LINES = [('ACADEMY', 'Academy', 'ADVISOR_SCIENCE'), ('SHIPYARD', 'Shipyard', 'ADVISOR_MILITARY'),
         ('GRANARY', 'Granary', 'ADVISOR_GROWTH'), ('FREE_PORT', 'Free Port', 'ADVISOR_ECONOMY'),
         ('RETREAT', 'Retreat', 'ADVISOR_CULTURE'), ('BASTION', 'Bastion', 'ADVISOR_MILITARY'),
         ('FOUNDRY', 'Foundry', 'ADVISOR_ECONOMY'), ('FORUM', 'Forum', 'ADVISOR_ECONOMY')]
LINE_ADV = dict((w, a) for w, _, a in LINES)
LINE_NAME = dict((w, n) for w, n, _ in LINES)
SPEC = []


def B(line, step, key, name, tech, eff, flav, summary, does, pedia, icon):
    SPEC.append(dict(line=line, step=step, key=key, name=name, tech=tech, eff=eff, flav=flav, summary=summary,
                     does=does, pedia=pedia, icon=icon))


# ------------------------------------------------------------------------------------------------ ACADEMY (research)
B('ACADEMY', 0, 'CHARTER_ACADEMY', 'Academy Charter', 'TECH_ACOUSTOPHORESIS',
  [('CommerceChanges', commerce(0, 15)), ('CommercePerPopChanges', commerce(0, 20)),
   ('SpecialistCounts', specialists([(SCI, 1)])), ('PropertyManipulators', props([(EDU, 10)]))],
  [('SCIENCE', 8), ('GROWTH', 2)],
  '+15 research, +0.2 research per citizen, 1 Scientist slot, education +10',
  'Research from every citizen and a little more besides, room for a Scientist and a steady gain in education',
  "The first charter most habitats grant goes to the people who teach. It is usually asked for by the hull's own "
  "technicians, who need apprentices faster than families can raise them, and it sets apart a sector of the ring for "
  "schooling and inquiry: classrooms, a library that doubles as the city's operating manual, and laboratories where "
  "sound waves hold samples in mid-air so that nothing touches the walls of a container. Acoustic levitation was a "
  "curiosity of physics benches on Earth; in a habitat it is the cheapest clean room there is. Once chartered, the "
  "academy answers to its students, not to the works.",
  'A sealed charter scroll with a wax seal, laid over an open book; above the book a small glowing droplet floats in '
  'mid-air between two disc-shaped emitters. Parchment, deep blue and white light.')

B('ACADEMY', 1, 'BIOMIMETICS_ATELIER', 'Biomimetics Atelier', 'TECH_BIONICS',
  [('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 20)),
   ('SpecialistCounts', specialists([(SCI, 2)])), ('PropertyManipulators', props([(EDU, 8)]))],
  [('SCIENCE', 6), ('PRODUCTION', 2)],
  '+20 research, +3 production, 2 Scientist slots, education +8',
  'Research, a little production and two Scientist slots',
  "The word bionics was coined by Jack E. Steele, a physician of the United States Air Force, and spread by a "
  "symposium on bionics in September 1960. Its habit of mind is older: in 1941 George de Mestral "
  "noticed burrs clinging to his dog's coat, and the hook-and-loop fastener he modelled on them was patented in 1955. "
  "The academy's atelier teaches that way of looking. Students take a leaf, a gecko's foot or a bird's lung apart "
  "under the microscope and rebuild what they find as valves, grips and radiators for the hull. Half the work is "
  "drawing; the other half is patience.",
  'A drawing table with a large botanical sketch of a leaf whose veins turn into a mechanical radiator diagram; a '
  'magnifying lens and a small gecko on the edge of the table. Warm paper tones, ink black, a touch of green.')

B('ACADEMY', 2, 'HELIX_SEMINARY', 'Helix Seminary', 'TECH_QUADRUPLE_HELIX',
  [('iHealth', 1), ('CommerceChanges', commerce(0, 30)),
   ('SpecialistCounts', specialists([(SCI, 1), (DOC, 1)])), ('PropertyManipulators', props([(EDU, 12)]))],
  [('SCIENCE', 6), ('GROWTH', 2)],
  '+30 research, +1 health, 1 Scientist and 1 Doctor slot, education +12',
  'Research, a little health, a Scientist and a Doctor slot',
  "DNA is usually drawn as two strands, but stretches rich in guanine can fold into four-stranded knots called "
  "G-quadruplexes, and in 2013 researchers at the University of Cambridge reported seeing them in human "
  "cells. A habitat that rewrites its crops and its own medicines needs people who can read such structures at a "
  "glance. The seminary is where the city's geneticists are trained: small classes, long apprenticeships at the "
  "sequencers, and a rule that every student serves a season in the city clinic before working on anything "
  "inherited. Its graduates are few, and the habitat's health rests on them.",
  'A small vaulted seminar room with a long table; above it floats a large glowing model of a twisted four-stranded '
  'helix. Two students lean over notebooks. Soft violet light, dark wood.')

# Review 2026-11-15: was "Hall of Emulated Tutors" - the same subject as the live Emulated Faculty Hall (FB6) on
# this technology; new subject, same effects.
B('ACADEMY', 3, 'LEARNING_SCIENCE_INSTITUTE', 'Learning Science Institute', 'TECH_WHOLE_BRAIN_EMULATION',
  [('CommerceChanges', commerce(0, 40)), ('SpecialistCounts', specialists([(SCI, 2)])),
   ('PropertyManipulators', props([(EDU, 15)]))],
  [('SCIENCE', 8)],
  '+40 research, 2 Scientist slots, education +15',
  'Research, two Scientist slots and a larger gain in education',
  "In 1885 Hermann Ebbinghaus published a study of memory in which he was his own only subject: he learned lists of "
  "nonsense syllables and timed how fast he forgot them. He found the forgetting curve and the spacing effect - what "
  "is reviewed at widening intervals is kept far longer than what is crammed. Whole brain emulation finished what he "
  "began, because a mind cannot be copied until the way it learns is understood down to the synapse. The academy's "
  "institute turns that knowledge back into teaching. It studies how the habitat's people learn at every age, tests "
  "each new method before the schools adopt it, and plans every pupil's lessons around the moments when memory is "
  "about to fade.",
  'An open notebook showing a single falling curve that is caught and lifted again by a row of small upward ticks; '
  'behind it the faint outline of a brain drawn as a network of points. Ink blue on cream paper, a touch of gold.')

# Review 2026-11-15: moved from Kardashev Ascension (the last technology: research after it buys nothing, and the
# step would have come only then) to Stellar Husbandry, BG's slot one column before; the Foundry's last step took
# Kardashev Ascension, where production still counts (the Dyson Swarm Coordinator, 160,000 hammers, needs it).
B('ACADEMY', 4, 'STELLAR_LYCEUM', 'Stellar Lyceum', 'TECH_HZ_STELLAR_HUSBANDRY',
  [('CommerceChanges', commerce(0, 60)), ('CommerceModifiers', commerce(0, 5)),
   ('CommercePerPopChanges', commerce(0, 25)), ('SpecialistCounts', specialists([(SCI, 2)])),
   ('PropertyManipulators', props([(EDU, 20)]))],
  [('SCIENCE', 8), ('CULTURE', 2)],
  '+60 research, +5 percent research, +0.25 research per citizen, 2 Scientist slots, education +20',
  'Research from every citizen again, a large fixed sum, five percent more research and two Scientist slots',
  "Husbanding a star - lifting mass from it, steering its wind, watching its moods - is work for centuries, and "
  "nobody who begins it will see it finished. A civilization that takes it on must teach as steadily as it builds. "
  "The lyceum is the last step of the academy's line: a university of hundreds of thousands, its seminars spread "
  "over a dozen hulls, its long courses planned so that each generation of students takes up the work where the "
  "last one left it. Every citizen of the habitat holds a reader's card for life.",
  'A classical colonnaded lyceum floating in space, its portico open toward a Sun half veiled by a ring of tiny '
  'collectors; thin lines of light run from the building to distant habitats. Marble white, gold and black.')

# ------------------------------------------------------------------------------------------------ SHIPYARD (ships)
B('SHIPYARD', 0, 'CHARTER_SHIPYARD', 'Shipyard Charter', 'TECH_PLANETARY_COLONIZATION',
  # Review follow-up (DECISIONS 21): iMilitaryProductionModifier 5 -> UnitCombatProdModifiers EARLY_SPACESHIP 5
  # (no space warship carries bMilitaryProduction; CvCity::getProductionModifier, CvCity.cpp 3903-3918)
  [('YieldChanges', yields(0, 5)), ('YieldPerPopChanges', yields(0, 10)),
   ('UnitCombatProdModifiers', ucprod([(EARLY_SHIP, 5)])), ('SpecialistCounts', specialists([(ENG, 1)]))],
  [('PRODUCTION', 5), ('MILITARY', 5)],
  '+5 production, +0.1 production per citizen, +5 percent production of Early Spaceships (Cislunar Invaders, the '
  'first settler ships, cargo tugs), 1 Engineer slot',
  'Production from every citizen, a little more besides, Early Spaceships (Cislunar Invaders, the cislunar, lunar and '
  'planetary settler ships, cargo tugs) built five percent faster, and an Engineer slot',
  "The Arsenal of Venice, founded in the twelfth century, was a city within the city: walled, with its own workforce "
  "and its own rules, so large that Dante compared a pit of hell to its vats of boiling pitch. The shipyard charter "
  "makes the same kind of district inside a habitat. It is asked for by the yard crews and the colony societies "
  "together, when the first colony fleets leave for the planets and the city's docks can no longer serve both trade "
  "and building. The charter sets apart the hub's "
  "slipways and their crews, and gives the yard first claim on metal whenever the settler ships, tugs and first "
  "armed cutters fall behind schedule.",
  'A sealed charter scroll in front of a ship hull half built inside an open framework of girders, a small tug '
  'pushing a plate into place. Steel grey, warm welding sparks, deep space black.')

B('SHIPYARD', 1, 'MAGLEV_HULL_CRADLES', 'Maglev Hull Cradles', 'TECH_LEVITATION',
  [('YieldChanges', yields(0, 8)), ('UnitCombatProdModifiers', ucprod([(SPACE_CRAFT, 3)])),
   ('SpecialistCounts', specialists([(ENG, 1)]))],
  [('PRODUCTION', 4), ('MILITARY', 4)],
  '+8 production, +3 percent production of space work craft (work crews, construction ships, probes), 1 Engineer '
  'slot',
  'Production, space work craft (work crews, construction ships, shuttles and probes) built three percent faster, '
  'and an Engineer slot',
  "In 1934 Hermann Kemper applied for a German patent on a train carried by magnetic fields, and maglev lines in "
  "Shanghai and in Japan have since carried passengers with no wheel touching a rail. The shipyard uses the same "
  "principle to hold ships. A hull under construction floats in a cradle of superconducting coils that can turn it, "
  "shift it or hold it still against the habitat's spin without a single clamp to scratch the plating. Riggers like "
  "the cradles because a misjudged push no longer bends a frame; the yard likes them because two crews can work one "
  "hull from both sides.",
  'A sleek ship hull hovering a hand-breadth above a row of glowing ring-shaped coils, with no contact; two small '
  'figures in work suits on either side. Cool blue coil glow, white hull.')

B('SHIPYARD', 2, 'EVOLVED_HULL_DESIGN_BUREAU', 'Evolved Hull Design Bureau', 'TECH_EVOLVED_CONSTRUCTION',
  # Review follow-up (DECISIONS 21): iMilitaryProductionModifier 3 -> UnitCombatProdModifiers NUCLEAR_SPACESHIP 3
  [('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 20)),
   ('UnitCombatProdModifiers', ucprod([(NUCLEAR_SHIP, 3)])), ('SpecialistCounts', specialists([(ENG, 1), (SCI, 1)]))],
  [('PRODUCTION', 4), ('MILITARY', 2), ('SCIENCE', 2)],
  '+10 production, +20 research, +3 percent production of Nuclear Spaceships (fusion warships, carriers, tenders, '
  'worldships), 1 Engineer and 1 Scientist slot',
  'Production, research, Nuclear Spaceships (the fusion-driven frigates, interceptors, monitors, carriers and '
  'tenders, and the worldships and colony arks) built three percent faster, an Engineer and a Scientist slot',
  "In 1975 John Holland of the University of Michigan published Adaptation in Natural and Artificial Systems, the "
  "founding book of genetic algorithms: programs that breed designs, generation by generation, from random ones "
  "scored against a goal. The design bureau applies that method to whole ships. Its engineers state what a hull must do, "
  "and the city's computers evolve the frames, tanks and radiators of its fusion-driven warships and carriers, many of them stranger than anything "
  "drawn by hand. The engineers' remaining work is to ask the right question and to make sure the answer cannot "
  "fail in some way the program never tested.",
  'A drafting screen showing a family tree of ship outlines that grow stranger and more organic from top to bottom; '
  'at the bottom one finished, oddly branched hull glows. Green lines on dark slate.')

B('SHIPYARD', 3, 'LIGHT_SAIL_LOFT', 'Light Sail Loft', 'TECH_HZ_STATITES',
  [('YieldChanges', yields(0, 15)), ('CommerceChanges', commerce(15)),
   ('UnitCombatProdModifiers', ucprod([(SPACE_CRAFT, 3)])), ('SpecialistCounts', specialists([(ENG, 2)]))],
  [('PRODUCTION', 5), ('MILITARY', 3)],
  '+15 production, +15 gold, +3 percent production of space work craft, 2 Engineer slots',
  'Production, some gold, space work craft (work crews, construction ships, shuttles and probes) built three percent '
  'faster, and two Engineer slots',
  "A statite hangs still above the Sun with nothing to hold it up but sunlight pressing on its sail, and the push is "
  "so faint - less than ten millionths of a newton on each square metre - that the sail must be enormous and "
  "thinner than any film made on Earth. Every port of the age of sail had its sail loft, where canvas was cut and "
  "seamed. The shipyard's loft is the same kind of room: a long hall where film is cut, seamed and folded, and where torn sails come back to be patched. Its "
  "sailmakers serve statites, tugs and the habitat's own mirrors, and they are seldom short of work.",
  'A long hall with an enormous sheet of shimmering silver film spread across the floor; small figures kneel along '
  'its seams. Through a far window a statite sail hangs bright against the Sun. Silver, gold and grey.')

# Review 2026-11-15: was "Great Drydock Ring" - the same subject as the live Cislunar Shipwright Assembly (FB6) on
# this technology (hulls laid down in free fall in a lattice kilometres across); new subject, same effects.
B('SHIPYARD', 4, 'SERIES_HULL_LINE', 'Series Hull Line', 'TECH_ORBITAL_ENGINEERING',
  # Review follow-up (DECISIONS 21): iMilitaryProductionModifier 5 -> UnitCombatProdModifiers NUCLEAR_SPACESHIP 5
  [('YieldChanges', yields(0, 20)), ('YieldPerPopChanges', yields(0, 15)),
   ('UnitCombatProdModifiers', ucprod([(NUCLEAR_SHIP, 5)])), ('SpecialistCounts', specialists([(ENG, 2)]))],
  [('PRODUCTION', 5), ('MILITARY', 5)],
  '+20 production, +0.15 production per citizen, +5 percent production of Nuclear Spaceships, 2 Engineer slots',
  'Production from every citizen again, a larger fixed sum, Nuclear Spaceships (the fusion-driven warships, carriers '
  'and tenders, and the worldships and colony arks) built five percent faster, and two Engineer slots',
  "Between 1941 and 1945 eighteen American shipyards built 2,710 Liberty ships to a single design, assembled from "
  "prefabricated sections on lines that worked like factories; one of them, the Robert E. Peary, went from keel to "
  "launch in about four and a half days. Orbital engineering lets a habitat's yard work the same way. A hull built "
  "in orbit never has to survive a launch, so it can be designed once and repeated without change. The series line "
  "is the last step of the shipyard's line: a chain of cradles along the hub where frames enter at one end and "
  "finished fusion warships, tenders and colony arks leave at the other, one every few days, each the same as the "
  "last.",
  'A long straight row of identical open cradles in space, each holding the same ship at a later stage of '
  'completion, from bare frame on the left to a finished ship departing on the right. Steel grey, warm work lights.')

# ------------------------------------------------------------------------------------------------ GRANARY (food, health)
B('GRANARY', 0, 'CHARTER_GRANARY', 'Granary Charter', 'TECH_GENE_ENHANCEMENT',
  [('iHealth', 2), ('iHappiness', 1), ('YieldChanges', yields(15, 3)), ('SpecialistCounts', specialists([(DOC, 1)])),
   ('PropertyManipulators', props([(DIS, -10)]))],
  [('GROWTH', 10)],
  '+15 food, +3 production, +2 health, +1 happiness, 1 Doctor slot, disease -10',
  'Food, a little production from its mills, health, a little happiness, a Doctor slot and a brake on disease',
  "In 2000 Ingo Potrykus and Peter Beyer reported in Science a rice engineered to make provitamin A in its grain, an "
  "early step toward crops designed for a purpose rather than bred by trial. A habitat lives a few harvests from "
  "famine, and its granary charter is often the first one its founders write. Asked for by the farm crews and the "
  "medical officers together, it sets apart a sector for seed stores, test plots and reserve stocks under the "
  "city's own seal. Its keepers answer to the whole habitat, and they may refuse any council that orders the "
  "reserve opened early.",
  'A sealed charter scroll leaning against a heavy vault door; through the open door, rows of seed drawers and a '
  'shelf of golden rice sheaves. Gold, warm brown, pale green.')

B('GRANARY', 1, 'GROWN_ROOT_TERRACES', 'Grown Root Terraces', 'TECH_HZ_GROWN_ARCHITECTURE',
  [('iHealth', 2), ('YieldChanges', yields(15)), ('PropertyManipulators', props([(AIR, -10)]))],
  [('GROWTH', 8)],
  '+15 food, +2 health, air pollution -10',
  'Food, health and cleaner air',
  "For generations the Khasi and Jaintia people of Meghalaya in India have trained the aerial roots of rubber fig "
  "trees across streams until they become bridges that grow stronger with age. Grown architecture applies the same "
  "patience to designed organisms. In the granary's terraces, root and fungus are guided into shelves, retaining "
  "walls and channels that hold soil on the curving floor of the habitat and mend their own cracks. Terraces grown "
  "this way become stronger each season instead of weaker, and the crops they carry need no other frame.",
  'Green stepped terraces climbing the curved floor of a habitat, their walls made of thick interwoven living roots; '
  'water trickles down channels between them. Rich greens and root browns.')

B('GRANARY', 2, 'PHYTOCHEMICAL_ORCHARDS', 'Phytochemical Orchards', 'TECH_BOTANICAL_ALCHEMY',
  [('iHealth', 2), ('YieldChanges', yields(20, 5)), ('CommerceChanges', commerce(15)),
   ('SpecialistCounts', specialists([(DOC, 1)])), ('PropertyManipulators', props([(DIS, -15)]))],
  [('GROWTH', 6), ('GOLD', 2)],
  '+20 food, +5 production, +2 health, +15 gold, 1 Doctor slot, disease -15',
  'Food, a little production from its presses and stills, health, some gold, a Doctor slot and a brake on disease',
  "In the early 1970s the chemist Tu Youyou and her team, searching old Chinese medical texts, isolated artemisinin "
  "from sweet wormwood; it became a mainstay against malaria and earned her a share of the Nobel Prize in Physiology "
  "or Medicine in 2015. Botanical alchemy makes such plants to order. The granary's orchards grow trees and shrubs "
  "that yield medicines, dyes and fine chemicals along with their fruit, and are tended by pharmacists as much as by "
  "gardeners. What the city does not need is sold, and the orchards pay their way in the lean years when the "
  "harvest is thin.",
  'An orchard of small trees under a habitat sky; some branches bear fruit, others glass vials of coloured liquid '
  'hanging like fruit. A gardener with a basket. Leaf green, amber and violet.')

B('GRANARY', 3, 'LIVING_LARDER', 'Living Larder', 'TECH_ORGANIC_CITIES',
  [('iHealth', 2), ('iHappiness', 1), ('YieldChanges', yields(30, 5)), ('PropertyManipulators', props([(DIS, -15)]))],
  [('GROWTH', 8)],
  '+30 food, +5 production, +2 health, +1 happiness, disease -15',
  'More food, a little production from its preserving works, health, a little happiness and a brake on disease',
  "A store of food is a fight against decay, and a living city can fight it with life. The living larder keeps its "
  "reserves not as sacks and tins but as standing crops, fish stocks and cultures held in suspended growth, ready to "
  "be brought to harvest within weeks. Its walls are organisms too, keeping temperature and moisture steady without "
  "machinery. The keepers rotate everything on a strict calendar, so that the reserve is always fresh and never "
  "older than a season. A habitat with a full larder can lose its farms for a year and still eat.",
  'A cool cavern-like store whose walls are covered in living green tissue; tanks with fish, racks of dormant '
  'seedlings under soft light, and baskets of fresh produce at the front. Teal, green and warm orange.')

B('GRANARY', 4, 'CLOSED_LOOP_GRANARY', 'Closed-Loop Granary', 'TECH_COLONY_ARCOLOGY',
  [('iHealth', 3), ('iHealthPercentPerPopulation', 4), ('YieldChanges', yields(40, 8)),
   ('SpecialistCounts', specialists([(DOC, 1)])), ('PropertyManipulators', props([(WAT, -20), (AIR, -10)]))],
  [('GROWTH', 10)],
  '+40 food, +8 production, +3 health, health +4 percent of population, 1 Doctor slot, water pollution -20, air '
  'pollution -10',
  'The most food of the line, some production from its mills, health that grows with the city, a Doctor slot, and '
  'cleaner water and air',
  "In 1969 the architect Paolo Soleri published Arcology: The City in the Image of Man, imagining dense cities that "
  "would close their own cycles of food, water and waste. The closed-loop granary is the last step of the habitat's "
  "food line and that idea carried through: a sector where every scrap returns to the soil, every litre of water is "
  "recovered and the mills turn straw and husk into fibre and feedstock for the works. Its keepers measure the cycle "
  "every hour, hold reserves back so that a failing loop can be restarted, and publish the state of the loop every "
  "day for anyone to read.",
  'A great glass-walled cylinder of stacked farm terraces, with pipes looping from its base back to its top in a '
  'closed circle; a small arrow-like stream of water follows the loop. Green, glass blue and steel.')

# ------------------------------------------------------------------------------------------------ FREE PORT (gold, trade)
B('FREE_PORT', 0, 'CHARTER_FREE_PORT', 'Free Port Charter', 'TECH_LUNAR_COLONIZATION',
  [('iTradeRoutes', 1), ('CommerceChanges', commerce(15)), ('CommercePerPopChanges', commerce(20)),
   ('SpecialistCounts', specialists([(MER, 1)]))],
  [('GOLD', 10)],
  '+15 gold, +0.2 gold per citizen, +1 trade route, 1 Merchant slot',
  'Gold from every citizen and a little more besides, one more trade route and a Merchant slot',
  "Between 1591 and 1593 Grand Duke Ferdinando I de' Medici issued the laws known as the Livornine, which opened the "
  "port of Livorno to merchants of every nation and faith and turned a small town into one of the great ports of "
  "the Mediterranean. A habitat's free port charter is written in the same spirit. Merchants ask for it when the "
  "lunar colonies begin to trade, and it sets apart a ring of docks where goods pass without tariff and newcomers "
  "may settle and do business on equal terms. The city gains more from the traffic than it would from the dues.",
  'A sealed charter scroll in front of a busy docking ring where small cargo craft come and go, the grey Moon in the '
  'background. Gold, harbour blue and grey.')

B('FREE_PORT', 1, 'VACUUM_FREIGHT_TUBE', 'Vacuum Freight Tube', 'TECH_SUPERSONIC_RAILS',
  [('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(25)), ('SpecialistCounts', specialists([(MER, 1)]))],
  [('GOLD', 6), ('PRODUCTION', 2)],
  '+25 gold, +3 production, 1 Merchant slot',
  'Gold, a little production and a Merchant slot',
  "Paris sent letters through pneumatic tubes beneath its streets from 1866 until 1984, and engineers have long "
  "proposed moving whole cargoes through evacuated tubes, where nothing slows a capsule but its own brakes. A "
  "habitat has a vacuum for nothing just outside its hull. The free port's freight tube runs from the docks through "
  "the shielding to the city's warehouses, carrying sealed containers at the speed of sound. Goods unloaded at the "
  "hub are on a shop's back shelf within minutes, and customs is cleared while they travel.",
  'A long transparent tube curving along the outside of a habitat hull, with a sleek cargo capsule shooting through '
  'it leaving a faint streak. Steel, glass and a warm gold capsule.')

# Review 2026-11-15: was "Outbound Bonded Warehouse" - the same subject as BE's Automated Bonded Store (bonded
# storage is BE's theme, DECISIONS 12); new subject, same effects.
B('FREE_PORT', 2, 'COLONISTS_OUTFITTERS', "Colonists' Outfitters", 'TECH_DEEP_SPACE_COLONIES',
  [('CommerceChanges', commerce(35)), ('SpecialistCounts', specialists([(MER, 1)])),
   ('PropertyManipulators', props([(CRI, -10)]))],
  [('GOLD', 8)],
  '+35 gold, 1 Merchant slot, crime -10',
  'Gold, a Merchant slot and a brake on cheating and crime',
  "In the Klondike gold rush that began in 1897, the Canadian authorities required everyone entering the Yukon to "
  "bring a year's supply of food, and with tools and camping gear a traveller often hauled about a ton of goods. "
  "Seattle won the larger share of that trade. Deep-space colonies make the same demand of their settlers: whoever "
  "leaves for the outer system must take what a year beyond help requires. The free port's outfitters sell it, under "
  "charter rules that fix honest weights, publish every price and forbid selling a colonist anything that the "
  "colony's own list does not name.",
  'A long shop counter piled with neatly strapped bundles of supplies, tools and a folded pressure suit; a settler '
  'checks items off a long list while a clerk weighs a crate on a scale. Warm brown, canvas khaki and brass.')

# Review 2026-11-15: was "Swarm Pilotage Office" - the same subject (and the same Trinity House charter of 1514) as
# BE's Guild of Harbour Pilots, and close to the live Swarm Orbit Directorate on this technology; new subject, same
# effects.
B('FREE_PORT', 3, 'SWARM_ROTATION_FAIR', 'Swarm Rotation Fair', 'TECH_HZ_SWARM_ORCHESTRATION',
  [('iHappiness', 1), ('CommerceChanges', commerce(50)), ('SpecialistCounts', specialists([(MER, 2)]))],
  [('GOLD', 8)],
  '+50 gold, +1 happiness, 2 Merchant slots',
  'Gold, a little happiness and two Merchant slots',
  "In the twelfth and thirteenth centuries the County of Champagne held six fairs a year in four towns, one after "
  "another, so that cloth merchants of the Low Countries and traders from Italy always knew where the market would "
  "be. Swarm orchestration gives a free port the same kind of calendar. The machines of the swarm are tended by crews "
  "who rotate on a fixed schedule, and when a rotation brings thousands of them in from the collectors at once, the "
  "free port holds its fair: stalls of goods from every hull, contracts signed for the next tour, and a week of noise "
  "after months of quiet. Merchants plan their year around the rotations.",
  'A crowded market hall of colourful stalls and banners inside a habitat, with workers in tending suits arriving '
  'through a large hatch; through a window the glittering swarm of collectors. Bright reds, gold and deep blue.')

B('FREE_PORT', 4, 'COMMONS_FREE_EXCHANGE', 'Commons Free Exchange', 'TECH_HZ_STELLAR_COMMONS',
  [('CommerceChanges', commerce(60)), ('CommerceModifiers', commerce(5)), ('CommercePerPopChanges', commerce(25)),
   ('SpecialistCounts', specialists([(MER, 2)]))],
  [('GOLD', 8), ('GROWTH', 2)],
  '+60 gold, +5 percent gold, +0.25 gold per citizen, 2 Merchant slots',
  'Gold from every citizen again, a large fixed sum, five percent more gold and two Merchant slots',
  "Shares of the Dutch East India Company, founded in 1602, were soon bought and sold in Amsterdam, and the market "
  "that grew up there is often called the first modern stock exchange. Stellar commons treats the Sun's output as an "
  "estate shared by all the habitats of the swarm, and a shared estate needs a market. The free exchange is the last "
  "step of the free port's line: a floor where habitats trade shares of sunlight with one another under rules they "
  "wrote and enforce themselves, so that a hull short of light this year can buy from one with light to spare.",
  'An open circular trading floor under a glass dome, traders around a central disc showing the Sun divided into '
  'bright shares; habitats visible through the dome. Gold, white and deep blue.')

# ------------------------------------------------------------------------------------------------ RETREAT (culture, happiness)
B('RETREAT', 0, 'CHARTER_RETREAT', 'Retreat Charter', 'TECH_AUTOMATED_URBANIZATION',
  [('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 10)), ('CommercePerPopChanges', commerce(0, 0, 20)),
   ('SpecialistCounts', specialists([(ART, 1)])), ('PropertyManipulators', props([(TOU, 5)]))],
  [('CULTURE', 7), ('GROWTH', 3)],
  '+10 culture, +0.2 culture per citizen, +2 happiness, 1 Artist slot, tourism +5',
  'Culture from every citizen and a little more besides, happiness and an Artist slot',
  "In 1817 the Welsh mill owner and reformer Robert Owen gave the labour movement its slogan: eight hours' labour, "
  "eight hours' recreation, eight hours' rest. A habitat whose streets, pumps and farms largely run themselves can "
  "take the middle third seriously, and must decide what its people's free time is for. The retreat charter is "
  "usually asked for by the habitat's physicians and artists together. It sets apart a quiet sector, "
  "with no works and no traffic, for rest, music and conversation, and makes time spent there a citizen's right.",
  'A sealed charter scroll resting on a garden bench under trees, a lute leaning beside it; a quiet lawn curves up '
  'into the habitat sky behind. Soft green, ivory and lilac.')

# Review 2026-11-15: was "Low-Spin Bathhouse" - the same subject as BH's Spin Bathhouse (baths are BH's theme, daily
# life; DECISIONS 12); new subject, same effects.
B('RETREAT', 1, 'HUB_HERMITAGE', 'Hub Hermitage', 'TECH_HZ_SPIN_GRAVITY',
  [('iHealth', 1), ('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 15)),
   ('PropertyManipulators', props([(TOU, 5)]))],
  [('CULTURE', 5), ('GROWTH', 3)],
  '+15 culture, +2 happiness, +1 health, tourism +5',
  'Culture, happiness and a little health',
  "In a spinning habitat weight grows with the distance from the axis, so the hub is the lightest and quietest place "
  "in the city: no traffic, no machinery and almost no weight. The retreat charter claims a share of it for people "
  "who want to be left alone. The hermitage is a ring of small cells around the axis, each with a window on the "
  "stars, a bed held by a single strap and a door that locks from the inside. Writers come for a season. Nobody may be called out of a cell except in an emergency, and much of "
  "the habitat's poetry is dated from there.",
  'A ring of small round cells around a glowing axis, one cell open: inside, a person floats at a tiny desk writing '
  'by lamplight before a round window full of stars. Deep indigo, warm lamplight, pale silver.')

B('RETREAT', 2, 'CYLINDER_VALLEY_PRESERVE', 'Cylinder Valley Preserve', 'TECH_ORBITAL_MEGASTRUCTURES',
  [('iHealth', 2), ('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 25)),
   ('PropertyManipulators', props([(TOU, 10), (AIR, -10)]))],
  [('CULTURE', 5), ('GROWTH', 3)],
  '+25 culture, +2 happiness, +2 health, tourism +10, air pollution -10',
  'Culture, happiness, health and cleaner air',
  "In 1974 Gerard K. O'Neill described in Physics Today cylinders many kilometres long, each with three land valleys "
  "running its length between three great windows. With so much room, a retreat charter can claim a whole valley. "
  "The preserve is kept as countryside: woods, meadows and a stream, footpaths but no roads, and a rule that nothing "
  "in it may stand higher than a tree. Citizens walk there on rest days, children camp under its curved sky, and the "
  "habitat's ecologists count it among the healthiest parts of the city's air supply.",
  'Inside a cylinder habitat: a long green valley with woods, a winding stream and a footpath, the land curving up '
  'on both sides, a long window strip of light overhead. Fresh greens, sky blue.')

B('RETREAT', 3, 'SHIFTING_PAVILIONS', 'Shifting Pavilions', 'TECH_ADAPTIVE_ARCHITECTURE',
  [('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 45)), ('SpecialistCounts', specialists([(ART, 2)])),
   ('PropertyManipulators', props([(TOU, 15)]))],
  [('CULTURE', 8)],
  '+45 culture, +3 happiness, 2 Artist slots, tourism +15',
  'Culture, happiness and two Artist slots',
  "In the early 1960s the architect Cedric Price and the theatre director Joan Littlewood designed the Fun Palace "
  "for London: a frame of cranes and movable walls that could be rearranged every day for whatever its visitors "
  "wanted to do. It was never built. The retreat's pavilions carry the idea out with architecture that changes its "
  "own shape. Overnight a concert hall becomes a garden, or a gallery a swimming pool, according to what the city "
  "asked for the day before. Nothing in the pavilions is permanent except the rule that anyone may propose the next "
  "arrangement.",
  'A light open framework of white trusses holding colourful floating panels and platforms that are visibly '
  'rearranging themselves; small groups of people dance, paint and swim on different levels. Bright primary colours.')

B('RETREAT', 4, 'PLANETOID_PLEASANCE', 'Planetoid Pleasance', 'TECH_ARTIFICIAL_PLANETS',
  # Review: the decision-13 culture trim (5 -> 2) was undone by DECISIONS 23 - back to the author's 5
  [('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 60)), ('CommerceModifiers', commerce(0, 0, 5)),
   ('CommercePerPopChanges', commerce(0, 0, 25)), ('SpecialistCounts', specialists([(ART, 2)])),
   ('PropertyManipulators', props([(TOU, 20)]))],
  [('CULTURE', 8), ('GROWTH', 2)],
  '+60 culture, +5 percent culture, +0.25 culture per citizen, +3 happiness, 2 Artist slots, tourism +20',
  'Culture from every citizen again, a large fixed sum, five percent more culture, happiness and two Artist slots',
  "A pleasance was the walled pleasure garden of a medieval castle. The retreat's last step is one the size of a "
  "small world: a planetoid built for the purpose and given air, with hills, lakes and a sea no larger than a "
  "county. It belongs to no factory and holds no farms; it exists so that the habitat's citizens may walk under an "
  "open sky that curves the other way. Visits are allotted by lottery and are never sold. Artists keep studios on "
  "its shores, and much of the city's best work begins there.",
  'A small round world floating beside a cylinder habitat, wrapped in a thin blue atmosphere, with green hills, a '
  'lake and a tiny sea; a ferry approaches it. Blue, green and cream.')

# ------------------------------------------------------------------------------------------------ BASTION (defence, experience)
B('BASTION', 0, 'CHARTER_BASTION', 'Bastion Charter', 'TECH_HZ_CIVILIZATIONAL_REFUGES',
  # Review 2026-11-15: +10 espionage and a Warden slot (the line was the weakest after the Granary's)
  # Review follow-up (DECISIONS 15 applied to BG): defence 25 -> 15, experience 2 -> 3
  [('iDefense', 15), ('iExperience', 3), ('iHappiness', 1), ('YieldChanges', yields(0, 3)),
   ('CommerceChanges', commerce(0, 0, 0, 10)), ('CommercePerPopChanges', commerce(0, 0, 0, 20)),
   ('SpecialistCounts', specialists([('SPECIALIST_HZ_WARDEN', 1)]))],
  [('MILITARY', 8), ('ESPIONAGE', 2)],
  '+15 percent defence, units trained here +3 experience, +10 espionage, +0.2 espionage per citizen, +3 production, '
  '+1 happiness, 1 Warden slot',
  'Espionage from every citizen and a little more besides, defence, experienced units, a little production and '
  'happiness, and a Warden slot',
  "A habitat is fragile in ways no walled town ever was: one breach can empty a district, and one stolen key can "
  "open the armoury. Its bastion charter is asked for by the wardens and the council together, usually after the "
  "first scare. It sets apart the outer shield, the armoury and the watch as one district under a single rule: the "
  "bastion defends the city and answers to it, its officers may not sit on the council, and its gates open to any "
  "citizen who asks to see what is kept behind them.",
  'A sealed charter scroll in front of a thick armoured bulkhead door set into a massive grey shield wall; a single '
  'warm light above the door. Gunmetal grey, amber light.')

# Review 2026-11-15: was "Pulse-Hardened Keep" - the same subject (and the same Starfish Prime account) as BM's
# Hardened Command Post (defence is BM's theme); new subject, same effects.
B('BASTION', 1, 'COIL_INTERCEPTOR_BATTERY', 'Coil Interceptor Battery', 'TECH_ELECTROMAGNETIC_VOLTAGE',
  # Review follow-up: bombard defence 15 -> 5, espionage 15 -> 20
  [('iBombardDefense', 5), ('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 0, 0, 20)),
   ('SpecialistCounts', specialists([(INV, 1)]))],
  [('MILITARY', 6), ('PRODUCTION', 2)],
  '+5 percent defence against bombardment, +5 production, +20 espionage, 1 Investigator slot',
  'Defence against bombardment, a little production, espionage from its tracking logs and an Investigator slot',
  "In 1904 the Norwegian physicist Kristian Birkeland patented an electromagnetic gun: a row of coils, switched on "
  "one after another, pulled an iron projectile along a barrel without any powder. It never reached the speeds he "
  "had promised, and he turned instead to making fertiliser with an electric arc. In a habitat the idea finds a "
  "defensive use. The bastion's battery fires small slugs at anything that approaches on a collision course, from a "
  "stray rock to a hostile missile, with no propellant to store. Its tracking radars log every craft that comes "
  "near, and the bastion's watch reads the logs.",
  'A row of long slender barrels wound with glowing copper coils, mounted on the outer hull and aimed into space; a '
  'tiny bright slug streaks from one toward a distant tumbling rock. Copper, steel and electric blue.')

B('BASTION', 2, 'PRESSURE_CITADEL', 'Pressure Citadel', 'TECH_ABYSS_COLONIZATION',
  # Review follow-up: defence 20 -> 10, experience 2 -> 3
  [('iDefense', 10), ('iExperience', 3), ('iHealth', 2), ('iHappiness', 1),
   ('CommerceChanges', commerce(0, 0, 0, 20)), ('SpecialistCounts', specialists([('SPECIALIST_HZ_WARDEN', 1)]))],
  [('MILITARY', 8)],
  '+10 percent defence, units trained here +3 experience, +2 health, +1 happiness, +20 espionage, 1 Warden slot',
  'Defence, experienced units, health, a little happiness, espionage and a Warden slot',
  "In 1963 Jacques-Yves Cousteau's Conshelf II station let a small crew live for a month on the floor of the Red "
  "Sea, and the undersea stations that followed taught engineers to build rooms that hold their own pressure. The "
  "bastion's citadel turns that knowledge inward. It is a set of thick, separately pressurised vaults deep in the "
  "habitat's structure, each able to hold its air even if every compartment around it is opened to space. The "
  "bastion keeps its garrison, its stores and its surgeons inside them, so that the defence can go on when the hull "
  "around it has been holed.",
  'A cluster of thick round vaults like a bunch of heavy steel bubbles, joined by short hatches, nested deep inside '
  'the frame of a habitat; small lit portholes. Dark steel, sea-green light.')

B('BASTION', 3, 'REGOLITH_CASEMATES', 'Regolith Casemates', 'TECH_LUNAR_MEGASTRUCTURES',
  # Review follow-up: defence 25 -> 10, espionage 25 -> 30
  [('iDefense', 10), ('iExperience', 2), ('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 0, 0, 30)),
   ('SpecialistCounts', specialists([(INV, 1)]))],
  [('MILITARY', 8)],
  '+10 percent defence, units trained here +2 experience, +10 production, +30 espionage, 1 Investigator slot',
  'Defence, experienced units from its barracks, production, espionage and an Investigator slot',
  "A casemate is a vaulted chamber built inside a fortress wall, from which defenders could work under cover. The "
  "bastion's casemates are cut into the habitat's shield of compacted lunar regolith, the mass that already stands "
  "between the citizens and cosmic rays. Thickened and pierced with galleries, the shield becomes a fortification: "
  "sensor posts, lasers that clear away debris and drifting wreckage, stores and barracks, all behind metres of "
  "rock. The lunar works deliver that rock by the million tonnes, and the casemates make the city's slowest defence "
  "also its strongest.",
  'A thick wall of grey compacted rock seen in cross-section, with arched galleries and lit slit windows cut into '
  'it; a small laser turret on the outer face. Moon grey, warm interior light.')

# Review 2026-11-15: was "Flare Bulwark" - the same subject (and the same Carrington account) as BZ's Sunward Storm
# Bulwark; new subject, same effects plus +20 espionage and an Investigator slot (Bastion uplift).
B('BASTION', 4, 'BASTION_STAFF_COLLEGE', 'Bastion Staff College', 'TECH_ASTROENGINEERING',
  # Review follow-up: defence 25 -> 15, espionage 20 -> 30
  [('iDefense', 15), ('iExperience', 3), ('iHealth', 3), ('iHappiness', 1),
   ('CommerceChanges', commerce(0, 0, 0, 30)), ('CommercePerPopChanges', commerce(0, 0, 0, 25)),
   ('SpecialistCounts', specialists([(INV, 1)]))],
  [('MILITARY', 8), ('ESPIONAGE', 2)],
  '+15 percent defence, units trained here +3 experience, +30 espionage, +0.25 espionage per citizen, +3 health, '
  '+1 happiness, 1 Investigator slot',
  'Espionage from every citizen again and a fixed sum, defence, well-trained units, health, a little happiness and '
  'an Investigator slot',
  "On 15 October 1810 Gerhard von Scharnhorst re-founded the Prussian war academy in Berlin to train officers for "
  "the general staff, the planners who think a campaign through before it begins. Astroengineering sets planners a "
  "harder task than any war on Earth: the works of the swarm spread over the whole inner system, and much of what a "
  "habitat must guard lies light-minutes from home. The staff college is the bastion's last step. It trains the "
  "wardens' commanders and the analysts who read what the watch reports, and its exercises play out a crisis "
  "across the swarm long before one comes.",
  'A large dark map table glowing with a diagram of the Sun ringed by a swarm of tiny points, with officers in plain '
  'uniforms leaning over it moving markers. Deep navy, amber light, silver insignia.')

# ------------------------------------------------------------------------------------------------ FOUNDRY (production)
B('FOUNDRY', 0, 'CHARTER_FOUNDRY', 'Foundry Charter', 'TECH_NANO_ARCHITECTURE',
  [('YieldChanges', yields(0, 5)), ('YieldPerPopChanges', yields(0, 20)), ('SpecialistCounts', specialists([(ENG, 1)])),
   ('PropertyManipulators', props([(AIR, 10)]))],
  [('PRODUCTION', 10)],
  '+5 production, +0.2 production per citizen, 1 Engineer slot, air pollution +10',
  'Production from every citizen and a little more besides, and an Engineer slot, at the cost of some air pollution',
  "Nano-architecture builds structures atom by atom, and once it is practical a habitat can make nearly anything it "
  "can describe. The foundry charter claims room for that power and puts rules around it. Asked for by the engineers "
  "who keep the habitat's hull and machines in repair, it sets apart a sector for fabrication of every kind, from "
  "structural members to medical implants, and gives it first call on the city's power - on condition that it makes "
  "first whatever the city needs to stay alive. Most of what the habitat makes begins there.",
  'A sealed charter scroll in front of a glowing workbench where a lattice-like metal part grows layer by layer out '
  'of a shimmering haze. Hot orange glow, steel grey, dark background.')

B('FOUNDRY', 1, 'HELIUM3_FUSION_FORGE', 'Helium-3 Fusion Forge', 'TECH_HZ_HELIUM3_MINING',
  [('YieldChanges', yields(0, 8)), ('SpecialistCounts', specialists([(ENG, 1)])),
   ('PropertyManipulators', props([(AIR, 8)]))],
  [('PRODUCTION', 8)],
  '+8 production, 1 Engineer slot, air pollution +8',
  'Production and an Engineer slot, at the cost of a little air pollution',
  "In 1986 L. J. Wittenberg, J. F. Santarius and G. L. Kulcinski of the University of Wisconsin pointed out that the "
  "lunar soil sampled by the Apollo crews holds helium-3, a fuel that fuses with deuterium while releasing few "
  "neutrons, and that the giant planets hold far more of it. Once helium-3 is mined in quantity, the foundry can heat "
  "its work with fusion itself. The forge's reactors feed plasma and beams of charged particles straight into the "
  "furnaces, so that metal is melted, welded and cut by energy that never passes through a boiler. Its walls stay "
  "almost free of the radioactivity that other fusion fuels leave behind, and its crews work close to the fire.",
  'A compact ring-shaped fusion reactor whose bright violet plasma jet plays directly into a crucible of glowing molten '
  'metal; a small canister marked only by a stylised atom stands beside it. Violet glow, molten orange, steel.')

# Review 2026-11-15: was "Girder Rolling Mill" - the same subject as the live Truss Spar Assembly Swarm (FB9) on this
# technology (structural spar made from feedstock by the kilometre); new subject, same effects.
B('FOUNDRY', 2, 'SPACE_FRAME_NODE_FORGE', 'Space Frame Node Forge', 'TECH_MEGASTRUCTURE_ENGINEERING',
  [('YieldChanges', yields(0, 12)), ('SpecialistCounts', specialists([(ENG, 2)])),
   ('PropertyManipulators', props([(AIR, 12)]))],
  [('PRODUCTION', 8)],
  '+12 production, 2 Engineer slots, air pollution +12',
  'Production and two Engineer slots, at the cost of some air pollution',
  "In 1943 the German engineer Max Mengeringhausen developed the MERO system, a space frame of tubes joined at "
  "ball-shaped nodes, and grids of that kind still roof stadiums and exhibition halls. In such a frame the members "
  "are simple; the nodes carry the difficulty, since each must meet a dozen members at exact angles and pass on "
  "their loads. A megastructure has millions of them. The foundry's node forge makes them: forged and machined hubs "
  "of every size, each stamped with its place in the plan and sent out by the thousand to the crews who assemble "
  "the city's frames.",
  'A glowing hot metal sphere drilled with many threaded sockets, held in a forge press; around it finished nodes '
  'with short tubes attached form the corner of a lattice. Molten orange, steel grey.')

B('FOUNDRY', 3, 'MEGACASTING_FLOOR', 'Megacasting Floor', 'TECH_PLANETARY_MEGASTRUCTURES',
  [('YieldChanges', yields(0, 15)), ('YieldModifiers', yields(0, 3)), ('SpecialistCounts', specialists([(ENG, 1)])),
   ('PropertyManipulators', props([(AIR, 15)]))],
  [('PRODUCTION', 8)],
  '+15 production, +3 percent production, 1 Engineer slot, air pollution +15',
  'Production, three percent more production and an Engineer slot, at the cost of some air pollution',
  "Some parts of a planet-scale structure are too large to assemble from girders: bearing rings, anchor blocks and "
  "pressure bulkheads a kilometre across. The foundry's casting floor makes them whole. In free fall, molten metal "
  "can be shaped by magnetic fields and cooled slowly in moulds the size of stadiums without sagging under its own "
  "weight. The floor is the hottest place in the habitat and is kept at the far end of the spindle behind its own "
  "radiators, and the citizens see its work as a red glow at the axis.",
  'A gigantic ring of glowing molten metal floating inside a vast dark hall, held by faint magnetic field lines; '
  'tiny figures watch from a gallery. Molten orange-red, deep shadow.')

# Review 2026-11-15: was "Lifted-Metal Refinery" on Stellar Husbandry - the same subject as the live Lifted Hydrogen
# Depot there (lifted solar matter separated into feedstock). New subject, same effects (air pollution became
# education: a school, not a smelter), and moved to Kardashev Ascension in exchange with the Stellar Lyceum.
B('FOUNDRY', 4, 'MAKERS_CONSERVATORY', "Makers' Conservatory", 'TECH_KARDASHEV_ASCENSION',
  [('YieldChanges', yields(0, 25)), ('YieldModifiers', yields(0, 5)), ('YieldPerPopChanges', yields(0, 25)),
   ('SpecialistCounts', specialists([(ENG, 2)])), ('PropertyManipulators', props([(EDU, 15)]))],
  [('PRODUCTION', 10)],
  '+25 production, +5 percent production, +0.25 production per citizen, 2 Engineer slots, education +15',
  'Production from every citizen again, a large fixed sum, five percent more production and two Engineer slots, '
  'just when the last great works are being built',
  "In 1964 the Soviet astronomer Nikolai Kardashev ranked civilizations by the energy they command, and placed at "
  "his second type those that use the whole output of their star. A habitat of that age has power for any process "
  "it can name; what limits its works is the number of people who know how to make things well. The foundry's last "
  "step answers with a school. Like the Bauhaus, founded at Weimar in 1919 by Walter Gropius as a new guild of "
  "craftsmen and artists, the conservatory teaches in workshops rather than lecture halls, and any citizen may take "
  "a bench there for a season. Much of what the city makes is first made there by hand.",
  'A bright workshop hall with long benches where people of all ages shape metal, glass and wood by hand; through a '
  'great window the Sun is ringed by a dense glittering swarm. Warm wood, white light, gold.')

# ------------------------------------------------------------------------------------------------ FORUM (maintenance, espionage defence, stability)
B('FORUM', 0, 'CHARTER_FORUM', 'Forum Charter', 'TECH_ONTOLOGICAL_ENGINEERING',
  [('iHappinessPercentPerPopulation', 3), ('iMaintenanceModifier', -5), ('CommerceChanges', commerce(10)),
   ('SpecialistCounts', specialists([(LAW, 1)]))],
  [('GOLD', 5), ('GROWTH', 5)],
  'happiness +3 percent of population, -5 percent maintenance, +10 gold, 1 Lawyer slot',
  'Happiness that grows with the city, lower maintenance, a little gold and a Lawyer slot',
  "A law is only as clear as its words. Ontological engineering, the craft of defining exactly what a term means "
  "and how it relates to others, began in computer science as a way to let machines share knowledge; in a habitat, "
  "where machines carry out most decisions, it became a civic art. The forum charter is asked for by the citizens "
  "themselves, usually after the first dispute that no one could settle. It sets apart a public square, open at "
  "every hour, where any rule the city's machines follow must be explained in plain words to whoever asks, and can "
  "be questioned and changed there.",
  'A sealed charter scroll on the steps of a small open square with a ring of stone benches; a few citizens talk '
  'beside a tall slab covered in lines of glowing writing. Warm stone, soft blue light.')

# Review 2026-11-15: was "Hall of Standing" (the legal standing of artificial persons) - the subject of BC's
# Guardians' Chamber and Equal Standing Commission (law is BC's theme); new subject, same effects.
B('FORUM', 1, 'HALL_OF_ATTESTATION', 'Hall of Attestation', 'TECH_ANDROIDS',
  [('iHappiness', 2), ('iEspionageDefense', 10), ('CommerceChanges', commerce(10)),
   ('SpecialistCounts', specialists([(LAW, 1)])), ('PropertyManipulators', props([(CRI, -10)]))],
  [('GOLD', 4), ('GROWTH', 4)],
  '+2 happiness, +10 percent espionage defence, +10 gold, 1 Lawyer slot, crime -10',
  'Happiness, espionage defence against impostors, a little gold, a Lawyer slot and a brake on crime',
  "Once androids can be made in any likeness, a face proves nothing. The forum's hall of attestation is where "
  "identity is made certain again. Citizens and androids alike are registered there, and any contract, vote or "
  "testimony of weight is sworn before its notaries, who check the speaker against the record before they seal the "
  "paper. An impostor who wants to pass for a councillor must first pass the hall, and few try. Most of its work is "
  "dull - wills, leases, the sale of a workshop - but the city trusts a sealed paper from the hall more than any "
  "signature.",
  'A notary at a high desk pressing a large seal onto a document; before the desk stand two identical-looking '
  'figures, one human and one android, while a soft scanning light falls on them. Pale wood, wax red, cool grey.')

B('FORUM', 2, 'GEODESIC_MOOT', 'Geodesic Moot', 'TECH_SYNERGETICS',
  [('iHappiness', 2), ('iMaintenanceModifier', -5), ('CommerceChanges', commerce(25, 0, 10)),
   ('SpecialistCounts', specialists([(LAW, 1)]))],
  [('GOLD', 6), ('CULTURE', 2)],
  '+2 happiness, -5 percent maintenance, +25 gold, +10 culture, 1 Lawyer slot',
  'Happiness, lower maintenance, gold, a little culture and a Lawyer slot',
  "R. Buckminster Fuller patented the geodesic dome in 1954 and set out the geometry behind it in Synergetics, "
  "published in 1975. His domes enclose the largest space with the least material, which suits a habitat, where "
  "every tonne of structure was lifted or mined at great cost. A moot is an old English word for an assembly of "
  "free people. The forum's moot is a great dome open to every citizen, where meetings too large for any council "
  "chamber can gather, and where any citizen may put a question to the council face to face.",
  'A large geodesic dome of triangular panels, seen from inside, filled with tiers of people facing a small round '
  'speaker\'s platform in the centre. White frame, warm crowd colours.')

# Review 2026-11-15: was "Sortition Chamber" - the subject (and the kleroterion and Irish Citizens' Assembly) of BC's
# Chamber of Lots and Citizens' Jury Hall (self-government is BC's theme); new subject, same effects.
B('FORUM', 3, 'CHARTER_REVIEW_COMMISSION', 'Charter Review Commission', 'TECH_COLONY_GOVERNANCE',
  [('iHappiness', 2), ('iRevIdxLocal', -3), ('iEspionageDefense', 15), ('SpecialistCounts', specialists([(LAW, 2)])),
   ('PropertyManipulators', props([(CRI, -20)]))],
  [('GOLD', 4), ('GROWTH', 4)],
  '+2 happiness, +15 percent espionage defence, 2 Lawyer slots, crime -20, steadier loyalty (Revolutions option)',
  'Happiness, espionage defence, two Lawyer slots, a firm brake on crime and, with the Revolutions option, '
  'steadier loyalty',
  "On 6 September 1789 Thomas Jefferson wrote to James Madison from Paris that the earth belongs to the living, and "
  "that every constitution and every law naturally expires at the end of nineteen years, the span of a generation. "
  "Madison disagreed. Colony governance takes up half of the idea. A habitat that has granted charters for "
  "generations must ask whether they still serve the people now living, and the forum's review commission does so: "
  "once in every generation each charter is read aloud, argued over and renewed, amended or allowed to lapse, and no "
  "faction may hold the commission's seats twice running.",
  'A long table on which several sealed charter scrolls lie open side by side, one being amended with a pen; '
  'around it a mixed group of citizens, young and old, in discussion. Parchment, wax red, warm stone.')

B('FORUM', 4, 'HALL_OF_OPEN_COUNSEL', 'Hall of Open Counsel', 'TECH_PRECISION_SOCIAL_ENGINEERING',
  [('iHappiness', 3), ('iMaintenanceModifier', -5), ('CommerceChanges', commerce(30)), ('CommercePerPopChanges', commerce(10)),
   ('SpecialistCounts', specialists([(LAW, 2)]))],
  [('GOLD', 6), ('GROWTH', 4)],
  '+3 happiness, -5 percent maintenance, +30 gold, +0.1 gold per citizen, 2 Lawyer slots',
  'Gold from every citizen and a fixed sum, happiness, lower maintenance and two Lawyer slots',
  "When a government can predict and steer what its people will believe, the danger is no longer only that it "
  "governs badly but that nobody can tell. The hall of open counsel is the forum's answer and the last step of its "
  "line. Every campaign that seeks to shape the citizens' opinion, from the council's own to a merchant's, must be "
  "registered here with its methods and its models, open to anyone who asks. Citizen auditors test the city's "
  "persuasion engines every year, and a measure carried by undisclosed influence can be struck down.",
  'A bright hall with transparent walls through which the inner workings of large machines are visible; citizens '
  'with lamps examine them and write in ledgers. White, glass and warm amber.')


# ================================================================================================ derived data
def tname(t):
    return SLOTS[t]['name'] if t in SLOTS else t


def btype(e):
    return 'BUILDING_HZ_' + e['key']


def by_line():
    out = {}
    for e in SPEC:
        out.setdefault(e['line'], {})[e['step']] = e
    return out


LINE = by_line()


def prereqs(e):
    if e['step'] == 0:
        return [FIRST_HULL]
    out = [btype(LINE[e['line']][0])]
    if e['step'] > 1:
        out.append(btype(LINE[e['line']][e['step'] - 1]))
    return out


def era(e):
    return SLOTS[e['tech']]['era']


def cost(e):
    return COSTS[SLOTS[e['tech']]['cost_col']]['REG']


def strategy(e):
    gate = GATES[e['step']]
    ln = LINE_NAME[e['line']]
    if e['step'] == 0:
        tail = ("Needs a Bernal Sphere in the city and more than %d citizens while it is being built; it opens the "
                "%s line of four buildings, and a city may hold every charter." % (gate, ln))
    else:
        req = [LINE[e['line']][0]['name']] + ([LINE[e['line']][e['step'] - 1]['name']] if e['step'] > 1 else [])
        tail = "Step %d of the %s line: needs the %s in the city and more than %d citizens while it is being built." % (
            e['step'], ln, ' and the '.join(req), gate)
    return '%s. %s' % (e['does'], tail)


def per_pop_tags():
    return ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
            'iHealthPercentPerPopulation')


# ================================================================================================ emit
def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        out.append('%s<%s>' % (t, tag))
        for x in v[2]:
            out.append('%s\t<%s>%s</%s>' % (t, v[1], x, v[1]))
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


def building_xml(e):
    t = btype(e)
    L_ = [('Type', t), ('MapCategoryTypes', [('MapCategoryType', c) for c in ORBITAL]),
          ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', LINE_ADV[e['line']]),
          ('ArtDefineTag', 'ART_DEF_' + t), ('fVisibilityPriority', 1), ('PrereqTech', e['tech']),
          ('PrereqInCityBuildings', [('BuildingType', b) for b in prereqs(e)]),
          ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'),
                                               ('Constant', GATES[e['step']])])]),
          ('iCost', cost(e)), ('iCostSizeModifier', 1), ('iCostCountModifier', 1), ('iCostMaterialsModifier', 1),
          ('iCostComplexityModifier', 1), ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    L_ += [('iAsset', 4), ('Flavors', flavors(e['flav'])), ('iConquestProb', 66)]
    out = ['\t\t<BuildingInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def check_text(s, where):
    try:
        s.encode('ascii')
    except UnicodeEncodeError as ex:
        sys.exit('non-ASCII in %s: %r' % (where, s[max(0, ex.start - 20):ex.start + 20]))
    for ch in '%<>&':
        if ch in s:
            sys.exit('forbidden character %r in %s' % (ch, where))


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    keys = [e['key'] for e in SPEC]
    assert len(keys) == len(set(keys)), 'duplicate key'
    for w, _, _ in LINES:
        assert sorted(LINE[w]) == [0, 1, 2, 3, 4], w
        assert LINE[w][0]['key'] == 'CHARTER_' + w, w
    for e in SPEC:
        assert e['tech'] in SLOTS, e['tech']
        for f in ('name', 'pedia', 'does', 'icon', 'summary'):
            check_text(e[f], '%s %s' % (e['key'], f))
        check_text(strategy(e), e['key'] + ' strategy')
    gen = 'Generated by HorizonsDev/staging/BG/_work/gen_bg.py - do not edit by hand.'
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BG (round 9 "Firmament", Charters): eight habitat charters for orbital cities, '
           'each with a line of four buildings - %d ordinary buildings. Charters are not exclusive; one-time population '
           'gates (more than 30 / 40 / 90 / 160 / 240 citizens) pace them. %s -->' % (len(SPEC), gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BG, 'Modules', 'Horizons', 'Horizons_BG_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        k = 'TXT_KEY_' + btype(e)
        for suf, v in (('', e['name']), ('_PEDIA', e['pedia']), ('_STRATEGY', strategy(e))):
            txt += ['\t<TEXT>', '\t\t<Tag>%s%s</Tag>' % (k, suf), '\t\t<English>%s</English>' % v, '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BG_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        art.append('\t'.join(('hz_' + e['key'].lower(), 'icon', e['name'],
                              e['icon'] + ' Button icon: one bold subject, readable at 64 px; no text.')))
    write(os.path.join(BG, 'art_BG.tsv'), '\n'.join(art) + '\n')

    # ---- notes: hand-written head + generated table + balance sums
    head = io.open(os.path.join(HERE, 'notes_head.md'), encoding='ascii').read() \
        if os.path.exists(os.path.join(HERE, 'notes_head.md')) else '# Batch BG\n'
    tab = ['## What the batch holds (generated by gen_bg.py)', '',
           '| Type | name | line / step | technology (era, cost column) | gate | cost | effect |',
           '|---|---|---|---|---|---|---|']
    for w, _, _ in LINES:
        for s in range(5):
            e = LINE[w][s]
            tab.append('| %s | %s | %s %s | %s (%s, %d) | more than %d | %d | %s |' % (
                btype(e), e['name'], LINE_NAME[w], 'charter' if s == 0 else 'step %d' % s, tname(e['tech']),
                era(e), SLOTS[e['tech']]['cost_col'], GATES[s], cost(e), e['summary']))
    # balance at 340 citizens: everything built
    pop = 340
    tot = dict(food=0, prod=0, gold=0, res=0, cul=0, esp=0, happy=0.0, health=0.0)
    for e in SPEC:
        for tag, v in e['eff']:
            if tag == 'YieldChanges':
                vals = list(v[2]) + [0, 0, 0]
                tot['food'] += vals[0]
                tot['prod'] += vals[1]
            elif tag == 'YieldPerPopChanges':
                vals = list(v[2]) + [0, 0, 0]
                tot['food'] += vals[0] * pop / 100.0
                tot['prod'] += vals[1] * pop / 100.0
            elif tag in ('CommerceChanges', 'CommercePerPopChanges'):
                vals = list(v[2]) + [0, 0, 0, 0]
                m = pop / 100.0 if tag == 'CommercePerPopChanges' else 1
                for k, x in zip(('gold', 'res', 'cul', 'esp'), vals):
                    tot[k] += x * m
            elif tag == 'iHappiness':
                tot['happy'] += v
            elif tag == 'iHealth':
                tot['health'] += v
            elif tag == 'iHappinessPercentPerPopulation':
                tot['happy'] += v * pop / 100.0
            elif tag == 'iHealthPercentPerPopulation':
                tot['health'] += v * pop / 100.0
    bal = ['', '## All 40 built in a city of %d citizens (generated; before percent modifiers)' % pop, '',
           '| food | production | gold | research | culture | espionage | happiness | health |',
           '|---|---|---|---|---|---|---|---|',
           '| %+d | %+d | %+d | %+d | %+d | %+d | %+d | %+d |' % (
               tot['food'], tot['prod'], tot['gold'], tot['res'], tot['cul'], tot['esp'], tot['happy'],
               tot['health'])]
    write(os.path.join(BG, 'notes_BG.md'), head.rstrip('\n') + '\n\n' + '\n'.join(tab + bal) + '\n')

    n = {}
    for e in SPEC:
        n[era(e)] = n.get(era(e), 0) + 1
    print('written: %d buildings (%s), %d text entries, %d art rows' % (
        len(SPEC), ', '.join('%s %d' % (k, n[k]) for k in ('Nanotech', 'Transhuman', 'Stellar')), 3 * len(SPEC),
        len(art) - 1))
    for e in SPEC:
        print('  %-9s %d %-28s %-36s %6d  >%-3d %s' % (e['line'], e['step'], e['key'], e['tech'], cost(e),
                                                    GATES[e['step']], e['summary'][:70]))
    print(bal[-1])


if __name__ == '__main__':
    main()
