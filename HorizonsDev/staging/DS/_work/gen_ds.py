# -*- coding: ascii -*-
"""Generator for Horizons batch DS (round 8 "Crescendo"): the Swarm's road - stellar industry on the way to the
live Dyson Swarm victory (whose Coordinator and victory are NOT changed).

    python gen_ds.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_DS_CIV4BuildingInfos.xml        8 ordinary buildings, 3 World Wonders, the helper
                                                             National Wonder "Foundry of the Swarm", 1 event-only
                                                             building (the Epilogue's reward)
  Modules\\Horizons\\Horizons_DS_CIV4ProjectInfo.xml          the megaproject chain (3 team projects)
  Modules\\Horizons\\Horizons_DS_CIV4EventTriggerInfos.xml    6 chronicle triggers (the last is the EPILOGUE)
  Modules\\Horizons\\Horizons_DS_CIV4EventInfos.xml           their 18 choices
  Modules\\Horizons\\Horizons_DS_CIV4UnitInfos.xml            2 industrial craft
  Modules\\Horizons\\Horizons_DS_CIV4ArtDefines_Unit.xml      their art defines (live models, new buttons)
  Modules\\Horizons\\Horizons_DS_CIV4NewConceptInfos.xml      2 concept pages
  XML\\GameText\\Modules\\Horizons\\Horizons_DS_CIV4GameText.xml every text, the four technologies included
  techs_DS.tsv, art_DS.tsv, hints_DS.json, _work\\table_ds.md
Edit here and re-run; never hand-edit the generated files. notes_DS.md is written by hand.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DS))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6, 'PROJ': 8}

ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
OUTER = ['MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'DS':
            rows[d['type']] = d
    return rows


PLAN_DS = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv): x1 / x2 / x6, projects x8."""
    return COST_BASE[int(PLAN_DS[tech]['cost_col'])] * MULT[kind]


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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def prodmods(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', n)]) for b, n in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def freebonus(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])


def bonusyield(pairs):
    return ('raw', [('BonusYieldModifier', [('BonusType', b), ('YieldModifiers', yields(*y))]) for b, y in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def heals(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


GO, PB, SO, SH = ('TECH_HZ_GOSSAMER_STRUCTURES', 'TECH_HZ_INTERPLANETARY_POWER_BEAMING',
                  'TECH_HZ_SWARM_ORCHESTRATION', 'TECH_HZ_STELLAR_HUSBANDRY')

# the live swarm ladder (ENGINE_FACTS_R8_ENDGAME 5b; Types read in the live P2K XML) - never changed by this batch
LADDER = ['BUILDING_SWARM_COLLECTOR', 'BUILDING_SWARM_RELAY', 'BUILDING_DEEP_SPACE_BISHOP_RING',
          'BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER', 'BUILDING_SOLAR_DYSON_SPHERE', 'BUILDING_SOLAR_MATRIOSHKA_BRAIN',
          'BUILDING_DYSON_SWARM_COORDINATOR']
COORDINATOR = 'BUILDING_DYSON_SWARM_COORDINATOR'
INNER_TERRAINS = ['TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_INNER_SOLAR_SYSTEM']
OUTER_TERRAINS = ['TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT',
                  'TERRAIN_JUPITER', 'TERRAIN_SATURN', 'TERRAIN_URANUS', 'TERRAIN_NEPTUNE', 'TERRAIN_IO',
                  'TERRAIN_EUROPA', 'TERRAIN_GANYMEDE', 'TERRAIN_CALLISTO', 'TERRAIN_TITAN', 'TERRAIN_ENCELADUS',
                  'TERRAIN_UMBRIEL', 'TERRAIN_TRITON']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[GO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:5', '',
    'K. Eric Drexler, US patent 4,614,319 "Solar sail" (filed 5 May 1980, granted 30 September 1986), description '
    '(patents.google.com/patent/US4614319A)',
    "A gossamer structure is a membrane, an inflatable or a boom so thin and light that it could never carry its own "
    "weight on Earth or survive the shaking of a launch. In orbit there is no wind and no weight to carry. Echo 1, "
    "launched on 12 August 1960, was a balloon of Mylar film 12.7 micrometres thick that swelled in orbit into a sphere "
    "about 30 metres across and reflected radio signals across the United States. In 1979 K. Eric Drexler, a student at "
    "MIT, designed solar sails of aluminium film far thinner than anything that could be launched, to be made in space "
    "itself, and applied for a patent on it in 1980. In 2010 the Japanese probe IKAROS unfurled a polyimide sail 7.5 "
    "micrometres thick and 14 metres on a side and sailed on sunlight past Venus. The light sails of Beamed Propulsion "
    "are films of this kind; made by the square kilometre they become statites, sunshades and mirrors, and they lead on "
    "to Star Lifting, which needs collectors on the scale of the Sun itself.",
    '"Even in the visible wave length, aluminum\'s reflectivity remains near its bulk value down to a thickness of 30 '
    'nm." - K. Eric Drexler',
    "Gossamer Structures brings the Thin-Film Deposition Mill and the Gossamer Radiator Array to space cities, the "
    "Foundry of the Swarm and the Swarm Pathfinder Flight; it leads to Star Lifting.",
    'A huge, impossibly thin silver film billowing in black space, catching a bright sunburst at one corner, a tiny '
    'spacecraft hanging below it. Silver, black and gold.')
TECHS[PB] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:4', '',
    'Ali Hajimiri, quoted in the Caltech news release "In a First, Caltech\'s Space Solar Power Demonstrator Wirelessly '
    'Transmits Power in Space", 1 June 2023 (caltech.edu)',
    "Power beaming sends energy instead of fuel. In 1964 William C. Brown flew a model helicopter on nothing but a "
    "microwave beam, and in 1968 Peter Glaser proposed satellites that would collect sunlight in orbit and send it down "
    "to the ground. In 1975, at Goldstone in California, a microwave beam carried tens of kilowatts across more than a "
    "kilometre to a field of receiving antennas. The SELENE project of 1991 studied lasers that would power a base on the "
    "Moon, and David Criswell proposed arrays on the Moon that would beam power to Earth. On 3 March 2023 MAPLE, a small "
    "experiment built at Caltech, steered a microwave beam onto receivers in space - by its builders' account the "
    "first wireless power transfer ever made there - and in 2022 ESA had proposed its SOLARIS programme of solar power "
    "satellites. Between the planets the distances grow a thousandfold, so transmitters become kilometre-wide "
    "phased arrays and relay mirrors. It shares its lasers and phased arrays with Beamed Propulsion; it is what a swarm "
    "needs before its energy is of any use, and Star Lifting, which drives matter off the Sun with the Sun's own "
    "collected power, depends on it.",
    '"To the best of our knowledge, no one has ever demonstrated wireless energy transfer in space even with expensive '
    'rigid structures." - Ali Hajimiri',
    "Interplanetary Power Beaming builds the Sunward Beam Station near the Sun, the Far-Orbit Beam Terminal in the outer "
    "system and the Heliocentric Power Grid that joins them; it leads to Star Lifting.",
    'A thin golden beam crossing black space from a bright Sun-side transmitter dish to a small receiving disc beside a '
    'pale distant planet. Gold, black and cool blue.')
TECHS[SO] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:4', '',
    'Freeman J. Dyson, reply to letters on "Search for Artificial Stellar Sources of Infra-Red Radiation", Science 132 '
    '(3421), 250-253 (1960); wording as quoted in Wikipedia "Dyson sphere"',
    "In 1960 Freeman Dyson argued in Science that an advanced civilization would surround its star with collectors to "
    "use all of its light, and when readers objected that a solid shell would tear itself apart he answered that he had "
    "meant a loose swarm of objects on independent orbits. Such a swarm is a traffic problem before it is a power plant: "
    "billions of collectors must never strike or shade one another. The danger is known from Earth orbit. In 1978 Donald "
    "Kessler and Burton Cour-Palais warned that collisions between satellites could feed on their own debris, and in "
    "February 2009 two satellites, Iridium 33 and Kosmos 2251, destroyed each other above Siberia. Large constellations "
    "now survive by computing every close approach and moving aside: one operator reported about 50,000 automatic "
    "avoidance manoeuvres in the six months to May 2024. Orchestrating a swarm means doing that for every element, "
    "everywhere, with no human in the loop; without it Astroengineering could not assemble a swarm at all.",
    '"The form of \'biosphere\' which I envisaged consists of a loose collection or swarm of objects traveling on '
    'independent orbits around the star." - Freeman Dyson',
    "Swarm Orchestration opens the Conjunction Assessment Center, the Collector Tending Yard, the Swarm Orbit "
    "Directorate, the Swarm Rigger, the Collector Kit Freighter and The Inner Swarm; it leads to Astroengineering.",
    'Dozens of small bright collector discs on crossing elliptical orbits around a glowing Sun, every orbit drawn as a '
    'thin line that never touches another. White, orange and deep blue.')
TECHS[SH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:4;FLAVOR_PRODUCTION:3', '',
    'J. D. Bernal, The World, the Flesh and the Devil (1929), chapter II "The World" (text at marxists.org, '
    'archive/bernal/works/1920s/soul/ch02.htm)',
    "Every second the Sun turns about four million tonnes of its mass into light, and it grows slowly brighter, by "
    "about ten percent every billion years, until within about a billion years it will make the Earth too hot for "
    "oceans. In a chapter of Interstellar Migration and the Human Experience (1985, edited by Ben Finney and Eric Jones), "
    "David Criswell described star lifting: energy collected from the Sun is turned back on it to drive matter off its "
    "surface, and magnetic fields gather the outflow. A star that loses mass burns more slowly, so lifting can lengthen "
    "the Sun's life while it supplies hydrogen and helium for industry; the practice is sometimes called stellar "
    "husbandry. Viorel Badescu and Richard Cathcart classified the stellar engines that might follow in the Journal of "
    "the British Interplanetary Society in 2000, and in 2019 Matthew Caplan described in Acta Astronautica a thruster "
    "that would push the Sun with matter lifted from it. So Stellar Engine needs husbandry, and a civilization that "
    "lives on its star's whole output must first take that star into its keeping.",
    '"Man will not ultimately be content to be parasitic on the stars but will invade them and organize them for his '
    'own purposes." - J. D. Bernal',
    "Stellar Husbandry opens the Lifted Hydrogen Depot, the Helioseismology Station, the Great Star Lift and The Long "
    "Sun; it leads to Stellar Engine.",
    'A golden Sun with two pale curved jets of gas rising from its poles into a ring of tiny stations around it. Gold, '
    'orange and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW / EVT (event-only, iCost -1); cats = MapCategoryTypes
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Gossamer Structures (Transhuman, cost column 120)
B(key='HZ_FILM_DEPOSITION_MILL', kind='REG', name='Thin-Film Deposition Mill', tech=GO, adv='ADVISOR_ECONOMY',
  cats=ORBITAL, gates=[],
  eff=[('YieldChanges', yields(0, 40)), ('BuildingProductionModifiers', prodmods([(b, 25) for b in LADDER]))],
  flav=[('PRODUCTION', 6)],
  summary='+40 production; the swarm ladder (7 live buildings) +25 percent production in this city',
  pedia="Mirrors on Earth have been coated with aluminium by evaporating the metal in a vacuum since the 1930s. In "
        "space the vacuum costs nothing, and Drexler's sail designs of 1979 and 1980 showed that a reflecting film needs to be only a "
        "few tens of nanometres thick if it never has to be launched. A deposition mill evaporates aluminium onto a "
        "moving belt or a backing that is later dissolved away, and rolls out film by the square kilometre, together "
        "with the thin booms and tethers that will hold it open. Its output is the raw material of sails, sunshades, "
        "statites and, above all, the collectors of the swarm.",
  strategy="Makes production, and lets this city raise the swarm's great parts - collector stations, computation "
           "relays, the great cylinders and rings, the Dyson Sphere, the Matrioshka Brain and the Coordinator - a "
           "quarter faster. The Foundry of the Swarm grows from one.",
  icon='A long roll of shining silver film unwinding from a drum inside an open space workshop frame. Silver, steel grey '
       'and black.',
  splash=None)

B(key='HZ_GOSSAMER_RADIATOR_ARRAY', kind='REG', name='Gossamer Radiator Array', tech=GO, adv='ADVISOR_SCIENCE',
  cats=ORBITAL, gates=[],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceModifiers', commerce(0, 10))],
  flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+10 percent research, +5 percent production',
  pedia="Every machine in space must throw its waste heat away as infrared light, and the only way to do that is with "
        "radiating surface: the International Space Station carries large radiator panels apart from its solar wings. "
        "Freeman Dyson pointed out in 1960 that a civilization using all of its star's light would glow in the "
        "infrared for exactly this reason, and later searches looked for that glow among the stars (Richard Carrigan's "
        "survey of 2009, the G-HAT project, Project Hephaistos in 2024). A gossamer radiator is a thin, dark film "
        "unrolled beside a habitat, so that its works and computers can run harder without cooking the people inside.",
  strategy="Lets the city's laboratories and works shed their heat: a tenth more research and a little more "
           "production.",
  icon='Wide dark panels of thin film fanned out from a habitat ring, glowing faintly red at the edges. Charcoal, dull '
       'red and steel.',
  splash=None)

B(key='HZ_SWARM_FOUNDRY', kind='NW', name='Foundry of the Swarm', tech=GO, adv='ADVISOR_ECONOMY',
  cats=ORBITAL,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_FILM_DEPOSITION_MILL'])), ('bForceNoPrereqScaling', 1),
         ('PrereqAmountBuildings', amount([('BUILDING_HZ_CAPSTONE_FLASK', 1), ('BUILDING_HZ_CAPSTONE_MINE', 1)]))],
  eff=[('YieldChanges', yields(0, 60)),
       ('GlobalBuildingProductionModifiers', prodmods([(b, 25) for b in LADDER] +
                                                      [('BUILDING_HZ_HELIOCENTRIC_POWER_GRID', 25),
                                                       ('BUILDING_HZ_SWARM_ORBIT_DIRECTORATE', 25),
                                                       ('BUILDING_HZ_GREAT_STAR_LIFT', 25)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('PRODUCTION', 8), ('SCIENCE', 3)], nuke=True,
  summary='helper of the Swarm: the 7 live swarm-ladder buildings and the 3 DS wonders +25 percent production in every '
          'city; +60 production, Great Engineer points; needs the capstones of the Flask and the Mine and a '
          'Thin-Film Deposition Mill',
  pedia="No single factory could make a swarm: its collectors number in the billions, and their film would cover more "
        "area than all the planets together. The Foundry of the Swarm is the institution that bends the industry of a "
        "whole system to that one purpose. It takes the chemistry of the Flask - films, coatings, the long-lived cells "
        "that turn light into power - and the metals of the Mine, sets the standards that every habitat's mills "
        "follow, and plans the order in which the collectors, the great cylinders and at last the coordinator of the "
        "swarm are raised.",
  strategy="The swarm's great parts - Swarm Collector Stations, Swarm Computation Relays, Bishop Rings and McKendree "
           "Cylinders, the Solar Dyson Sphere, the Solar Matrioshka Brain, the Dyson Swarm Coordinator and the three "
           "new wonders of the road - are built a quarter faster in every city. Needs the capstones of the Flask and "
           "the Mine in your empire and a Thin-Film Deposition Mill here. A National Wonder.",
  icon='A heraldic emblem: a stylised Sun ringed by small hexagonal collectors, an anvil below it. Gold, steel and '
       'black.',
  splash='Inside a vast cylindrical factory hall in orbit, rows of machines roll out kilometre-wide sheets of shining '
         'film that drift toward an open end where the Sun blazes, already dotted with thousands of tiny collectors. '
         'Engineers in light suits watch from a gallery under the emblem of the Foundry. Silver, gold and deep '
         'shadow.')

# ------------------------------------------------------------------ Interplanetary Power Beaming (Stellar, cost column 125)
B(key='HZ_SUNWARD_BEAM_STATION', kind='REG', name='Sunward Beam Station', tech=PB, adv='ADVISOR_ECONOMY',
  cats=DEEP, gates=[('PrereqOrTerrain', terrains(INNER_TERRAINS))],
  eff=[('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(40)),
       ('ExtraFreeBonuses', freebonus([('BONUS_HZ_BEAMED_POWER', 1)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FAR_ORBIT_BEAM_TERMINAL', (5, 5))]))],
  flav=[('PRODUCTION', 4), ('GOLD', 4)],
  summary='+40 production, +40 gold, 1 Beamed Power; every Far-Orbit Beam Terminal you own +5 gold +5 research; needs '
          'the Sun, Mercury or the inner system in reach',
  pedia="Close to the Sun, sunlight is strong: at the distance of Mercury it is on average more than six times as "
        "intense as at the Earth. A sunward beam station gathers it with collectors and turns it into tight beams of "
        "microwaves or laser light, aimed by phased arrays that steer electronically, as the small MAPLE experiment did "
        "in 2023. Relay mirrors farther out refocus the beams, so that power rather than fuel flows outward to the "
        "colonies of the cold outer system. The station is a power plant without a furnace.",
  strategy="Production, gold and Beamed Power near the Sun, and every station adds gold and research to each Far-Orbit "
           "Beam Terminal you own. Needs the Sun, Mercury or the inner system within the city's reach.",
  icon='A large flat phased-array dish facing away from a blazing Sun, a narrow golden beam leaving it. Gold, white and '
       'black.',
  splash=None)

B(key='HZ_FAR_ORBIT_BEAM_TERMINAL', kind='REG', name='Far-Orbit Beam Terminal', tech=PB, adv='ADVISOR_ECONOMY',
  cats=OUTER, gates=[('PrereqOrTerrain', terrains(OUTER_TERRAINS))],
  eff=[('YieldPerPopChanges', yields(0, 100)), ('YieldModifiers', yields(0, 10))],
  flav=[('PRODUCTION', 6)],
  summary='+1 production per citizen, +10 percent production; needs outer space, a giant planet or an outer moon in reach',
  pedia="Sunlight fades with the square of distance: at Jupiter it is about a twenty-seventh of its strength at the "
        "Earth, at Neptune about a nine-hundredth. Solar panels that serve the inner system are of little use out "
        "there, and most probes to the outer planets have carried nuclear power sources instead. A far-orbit terminal "
        "is a wide receiving antenna in space that catches power beamed from the sunward stations and feeds it to the "
        "habitats and works of an outer colony, so that the cold edge of the system can grow as fast as its warm "
        "centre.",
  strategy="One more production for every citizen of an outer colony, and a tenth more on top; every Sunward Beam "
           "Station you own adds gold and research to it. Needs outer space, a giant planet or an outer moon within "
           "the city's reach.",
  icon='A wide mesh receiving antenna in space beside a ringed planet, a thin golden beam arriving from far off. '
       'Copper, gold and dark blue.',
  splash=None)

B(key='HZ_HELIOCENTRIC_POWER_GRID', kind='WW', name='The Heliocentric Power Grid', tech=PB, adv='ADVISOR_ECONOMY',
  cats=DEEP, gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_SUNWARD_BEAM_STATION']))],
  eff=[('YieldPerPopChanges', yields(0, 100)), ('CommerceChanges', commerce(0, 0, 40)),
       ('ExtraFreeBonuses', freebonus([('BONUS_HZ_BEAMED_POWER', 4)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FAR_ORBIT_BEAM_TERMINAL', (20, 20)),
                                               ('BUILDING_HZ_SUNWARD_BEAM_STATION', (20,)),
                                               ('BUILDING_HZ_PHASED_ARRAY_TRANSMITTER', (0, 10))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('PRODUCTION', 6), ('GOLD', 5)], nuke=True,
  summary='+1 production per citizen, +40 culture, 4 Beamed Power; every Far-Orbit Beam Terminal +20 gold +20 research, '
          'every Sunward Beam Station +20 gold, every Phased-Array Power Transmitter +10 research; Great Engineer '
          'points; needs a Sunward Beam Station',
  pedia="Glaser's satellites of 1968 were meant to light one planet. The Heliocentric Power Grid lights all of them: a "
        "web of sunward transmitters, relay mirrors and receiving terminals spread through the system and scheduled "
        "like a continental electricity grid, so that power made near the Sun is delivered wherever it is wanted. Its "
        "control centre keeps the beams on target across hundreds of millions of kilometres and switches them as the "
        "planets move. With it, a colony's energy no longer depends on its distance from the Sun.",
  strategy="Production for every citizen here and four Beamed Power, and every Far-Orbit Beam Terminal, Sunward Beam "
           "Station and Phased-Array Power Transmitter you own earns more gold or research. Needs a Sunward Beam "
           "Station in the city.",
  icon='A ring of bright nodes around a small Sun joined by thin golden beams to points of light far out. Gold, white '
       'and black.',
  splash='A control gallery hanging in space near the Sun, its windows tinted dark; through them, dozens of golden '
         'beams fan out from great transmitter dishes to relay mirrors and on toward faint planets at the edge of the '
         'picture. Operators at curved consoles track each beam. Gold, amber and midnight blue.')

# ------------------------------------------------------------------ Swarm Orchestration (Stellar, cost column 126)
B(key='HZ_CONJUNCTION_ASSESSMENT_CENTER', kind='REG', name='Conjunction Assessment Center', tech=SO,
  adv='ADVISOR_SCIENCE', cats=ORBITAL, gates=[],
  eff=[('iMaintenanceModifier', -10), ('CommerceChanges', commerce(0, 50))],
  flav=[('SCIENCE', 4), ('GOLD', 3)],
  summary='-10 percent maintenance, +50 research',
  pedia="A conjunction is a close approach between two objects in orbit, and conjunction assessment is the work of "
        "predicting them early enough to move out of the way. Since the collision of Iridium 33 and Kosmos 2251 in "
        "2009, working satellites are screened against a catalogue of tens of thousands of tracked objects, and their "
        "operators move them when a close approach is too likely. In a swarm the catalogue grows to billions and the "
        "warnings to millions a day, "
        "so the screening is done by machines that also choose the evasive manoeuvre. Each habitat keeps such a "
        "centre for the collectors and craft of its own neighbourhood.",
  strategy="Fewer collisions mean fewer repairs: the city's maintenance falls by a tenth, and its tracking data adds "
           "research. The Swarm Orbit Directorate is raised beside one.",
  icon='A dark screen showing two crossing orbit lines with a small red warning ring where they meet. Black, white and '
       'red.',
  splash=None)

B(key='HZ_COLLECTOR_TENDING_YARD', kind='REG', name='Collector Tending Yard', tech=SO, adv='ADVISOR_ECONOMY',
  cats=ORBITAL, gates=[],
  eff=[('YieldChanges', yields(0, 50)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 2)])),
       ('HealUnitCombatTypes', heals([('UNITCOMBAT_HEALS_AS_SPACECRAFT', 10)]))],
  flav=[('PRODUCTION', 5)],
  summary='+50 production, 2 Engineer slots, damaged spacecraft heal faster here',
  pedia="Satellites have been repaired in orbit since astronauts of the shuttle Challenger caught and mended the Solar "
        "Maximum Mission in April 1984, and five servicing missions kept the Hubble Space Telescope working from 1993 "
        "to 2009. A swarm cannot be served by astronauts: its collectors fail by the thousand every day. A tending yard "
        "is a dock for robot tenders that patch torn film, replace burnt-out cells and bring home collectors beyond "
        "repair to be melted down and made anew.",
  strategy="Production, two Engineer slots and quicker repair for damaged spacecraft in the city.",
  icon='A small robot tender with two arms holding a torn hexagonal collector against an open dock frame. Steel, '
       'orange and black.',
  splash=None)

B(key='HZ_SWARM_ORBIT_DIRECTORATE', kind='WW', name='Swarm Orbit Directorate', tech=SO, adv='ADVISOR_SCIENCE',
  cats=ORBITAL, gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_CONJUNCTION_ASSESSMENT_CENTER']))],
  eff=[('CommerceChanges', commerce(0, 200, 40)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_SWARM_COLLECTOR', (0, 250)),
                                               ('BUILDING_SWARM_RELAY', (0, 250)),
                                               ('BUILDING_HZ_CONJUNCTION_ASSESSMENT_CENTER', (0, 25))]))],
  gp=('UNIT_SCIENTIST', 2), flav=[('SCIENCE', 7)], nuke=True,
  summary='+200 research, +40 culture; every Swarm Collector Station and Swarm Computation Relay +250 research, every '
          'Conjunction Assessment Center +25 research; Great Scientist points; needs a Conjunction Assessment Center',
  pedia="Somebody has to keep the books of the sky. The Directorate holds the orbit of every collector, habitat and "
        "craft in the swarm, gathers the warnings of every conjunction centre and settles which element moves when two "
        "must. Its rules descend from the traffic code of Earth orbit - the space debris mitigation guidelines that "
        "the United Nations General Assembly endorsed in 2007, and the practice of the great constellations - but its "
        "catalogue is a million times larger, and its decisions are made by machines in fractions of a second.",
  strategy="Every Swarm Collector Station and Swarm Computation Relay you own adds research, and so does every "
           "Conjunction Assessment Center; research, culture and Great Scientists here. Needs a Conjunction "
           "Assessment Center in the city.",
  icon='A great ledger page made of orbit lines, every line ending in a tiny collector, under a small Sun. Ivory, gold '
       'and blue.',
  splash='A quiet hall in an orbital habitat whose whole ceiling is a live map of the swarm: countless thin orbits '
         'around the Sun, each a moving point of light. A handful of staff stand below it while machine voices '
         'murmur warnings and the map adjusts itself. Deep blue, white and soft gold.')

# ------------------------------------------------------------------ Stellar Husbandry (Stellar, cost column 134)
B(key='HZ_LIFTED_HYDROGEN_DEPOT', kind='REG', name='Lifted Hydrogen Depot', tech=SH, adv='ADVISOR_ECONOMY',
  cats=ORBITAL, gates=[],
  eff=[('YieldPerPopChanges', yields(0, 150)), ('CommerceChanges', commerce(60)),
       ('BonusYieldModifiers', bonusyield([('BONUS_HZ_SOLAR_PLASMA', (0, 10))]))],
  flav=[('PRODUCTION', 6), ('GOLD', 2)],
  summary='+1.5 production per citizen, +60 gold, +10 percent production while the city has Lifted Solar Plasma',
  pedia="Matter lifted off the Sun is mostly hydrogen and helium, with a little of every heavier element. Star lifting "
        "would deliver it in quantities no planet could supply, as fuel for fusion and as feedstock for industry: the "
        "Sun holds more than 99 percent of all the mass of the Solar System. A depot receives the lifted plasma, cools "
        "and separates it, and stores the gases until the habitats and foundries call for them.",
  strategy="Production for every citizen and gold, and more production while the city has Lifted Solar Plasma. The "
           "Great Star Lift is raised in a city that has one.",
  icon='Three huge spherical tanks clamped to a space truss, frost on their sides and a faint orange glow behind. '
       'White, orange and steel.',
  splash=None)

B(key='HZ_HELIOSEISMOLOGY_STATION', kind='REG', name='Helioseismology Station', tech=SH, adv='ADVISOR_SCIENCE',
  cats=ORBITAL, gates=[],
  eff=[('CommerceChanges', commerce(0, 120)), ('CommerceModifiers', commerce(0, 10))],
  gp=('UNIT_SCIENTIST', 1), flav=[('SCIENCE', 6)],
  summary='+120 research, +10 percent research, Great Scientist points',
  pedia="The Sun rings like a bell. In 1962 Robert Leighton, Robert Noyes and George Simon found that its surface rises "
        "and falls with periods of about five minutes, and in the 1970s these oscillations were understood as sound "
        "waves trapped inside the star. By reading them, helioseismologists measure the Sun's interior as "
        "seismologists measure the Earth's: the six stations of the GONG network have watched since 1995, and "
        "instruments on SOHO (launched 1995) and the Solar Dynamics Observatory (2010) map the waves from space. "
        "Whoever lifts mass from the Sun must watch its heartbeat.",
  strategy="Research, a tenth more research and Great Scientists: the study of the Sun's interior that stellar "
           "husbandry relies on.",
  icon='A Sun drawn as a disc of concentric rippling rings, like the surface of a struck bell. Orange, gold and black.',
  splash=None)

B(key='HZ_GREAT_STAR_LIFT', kind='WW', name='The Great Star Lift', tech=SH, adv='ADVISOR_ECONOMY',
  cats=DEEP, gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LIFTED_HYDROGEN_DEPOT'])),
                    ('PrereqOrTerrain', terrains(['TERRAIN_SUN']))],
  eff=[('YieldPerPopChanges', yields(0, 300)), ('CommerceChanges', commerce(0, 0, 60)), ('iGlobalHappiness', 2),
       ('ExtraFreeBonuses', freebonus([('BONUS_HZ_SOLAR_PLASMA', 4)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), flav=[('PRODUCTION', 7), ('GROWTH', 3)], nuke=True,
  summary='+3 production per citizen, +60 culture, +2 happiness in every city, 4 Lifted Solar Plasma, Great Engineer '
          'points; needs a Lifted Hydrogen Depot and the Sun in reach',
  pedia="The Great Star Lift is star lifting at full scale, as David Criswell sketched it in 1985: a ring of stations "
        "close around the Sun turns part of the swarm's collected energy back on the star, so that far more of its outer "
        "layers stream away than the solar wind carries off, and magnetic fields gather the outflow and lead it to "
        "collectors. "
        "Using a tenth of the Sun's power, such a lift could take from the star each year about four times the mass "
        "of all the Earth's oceans. The Sun, a little lighter, burns a little more slowly. It is the first work of a "
        "civilization that means to keep its star.",
  strategy="A great deal of production for every citizen here, four Lifted Solar Plasma and happiness in every city - "
           "a Sun that will outlast the Earth is good news everywhere. Needs a Lifted Hydrogen Depot in the city and "
           "the Sun within its reach.",
  icon='Two bright plasma jets curving up from the poles of a huge Sun into a ring of stations. Orange, gold and '
       'black.',
  splash='Seen from a station close above the Sun: the vast curved surface of the star filling the lower half of the '
         'picture, and from its pole a pale, braided column of glowing gas rising through a ring of magnetic coils to '
         'collector ships waiting in the dark. Tiny human figures stand at a window in the foreground. Orange, gold '
         'and violet-black.')

# ------------------------------------------------------------------ the Epilogue's reward (event-only)
# r8-rev-destiny: every Sol category (batch DA gives a lost reward back to the CURRENT capital, which may be on Earth)
B(key='HZ_KEPT_SUN', kind='EVT', name='The Kept Sun', tech=None, adv='ADVISOR_CULTURE',
  cats=['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
        'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC'], gates=[],
  eff=[('iGlobalHappiness', 3), ('CommerceChanges', commerce(0, 0, 200)),
       ('GlobalYieldModifiers', yields(0, 10)), ('GlobalCommerceModifiers', commerce(10, 10, 10))],
  flav=[('CULTURE', 5), ('PRODUCTION', 5)], nuke=True,
  summary='event-only (Epilogue of the Swarm): +3 happiness in every city, +10 percent production, gold, research and '
          'culture in every city, +200 culture here',
  pedia="The swarm is whole and the Sun is kept: its light is gathered, its mass is husbanded, and its life, which "
        "would have ended some five billion years from now when it swelled into a red giant, can be drawn out far "
        "longer. This is less a building than a trust. It records that a civilization took the whole output of its "
        "star and promised to manage it for every generation that will ever live by its light.",
  strategy="Granted by the Epilogue of the Swarm, some years after the Dyson Swarm Coordinator is completed: "
           "happiness in every city, and a tenth more production, gold, research and culture across the empire.",
  icon='A golden Sun held inside a ring of tiny collectors like a jewel in its setting. Gold, white and deep blue.',
  splash=None)

# ---------------------------------------------------------------- the megaproject chain (team projects, template ENDGAME 8d)
# key = Type without PROJECT_; prereq = the stage before (PrereqProjects, iNeeded 1)
PROJECT_CATS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
PROJECTS = [
    dict(key='HZ_DS_PATHFINDER_FLIGHT', name='Swarm Pathfinder Flight', tech=GO, prereq=None,
         eff=[('BonusProductionModifiers', ('raw', [('BonusProductionModifier', [('BonusType', 'BONUS_HZ_LIGHTSAIL_FILM'),
                                                                                  ('iProductonModifier', 50)])])),
              ('CommerceModifiers', commerce(0, 10))],
         summary='+10 percent research in every city; Lightsail Film +50 percent build speed',
         pedia="Before a swarm there are pathfinders: a few thousand collectors sent into orbits around the Sun to prove "
               "that film made in space survives years of sunlight, that their power can be beamed to where it is "
               "wanted, and that they can be kept from striking one another. The flight follows a long line of first "
               "flights - the balloon Echo of 1960, the sail IKAROS of 2010 - in which a new kind of machine was flown "
               "in numbers small enough to watch one by one, before anyone trusted it by the billion.",
         strategy="A team project: a tenth more research in every city, and Lightsail Film speeds its construction. It "
                  "opens the way to The Inner Swarm.",
         icon='A small cluster of shining hexagonal collectors drifting away from a spacecraft toward a bright Sun. '
              'Silver, gold and black.',
         splash='A launch platform in high orbit releasing a stream of folded collectors that open one after another '
                'like flowers as they drift toward the Sun; controllers watch from a lit window. Silver, gold and '
                'midnight blue.'),
    dict(key='HZ_DS_INNER_SWARM', name='The Inner Swarm', tech=SO, prereq='PROJECT_HZ_DS_PATHFINDER_FLIGHT',
         eff=[('iGlobalMaintenanceModifier', -10), ('CommerceModifiers', commerce(10, 10))],
         summary='+10 percent gold and research, -10 percent maintenance in every city; needs the Swarm Pathfinder '
                 'Flight',
         pedia="The first complete swarm is a ring of collectors inside the orbit of Mercury, where sunlight is "
               "strongest. It catches only a small share of the Sun's output - but the Earth itself intercepts less "
               "than one part in two billion, so even a thin swarm gathers far more power than all the sunlight that "
               "falls on the Earth. Keeping it in order is the test of everything the art of swarm orchestration has "
               "learned.",
         strategy="A team project after the Swarm Pathfinder Flight: a tenth more gold and research and a tenth less "
                  "maintenance in every city. It opens the way to The Long Sun.",
         icon='A thin glittering ring of collectors close around a blazing Sun. Gold, white and black.',
         splash='The Sun seen from far off, encircled by a fine glittering band of countless collectors close around '
                'it, with Mercury a small dark dot outside the band. Gold, amber and black.'),
    dict(key='HZ_DS_LONG_SUN', name='The Long Sun', tech=SH, prereq='PROJECT_HZ_DS_INNER_SWARM',
         eff=[('iGlobalHappiness', 2), ('iWorldHappiness', 1)],
         summary='+2 happiness in every city of the empire, +1 happiness in every city of the world; needs The Inner '
                 'Swarm',
         pedia="The Long Sun is stellar husbandry made into policy: a plan, kept over thousands of years, to lift mass "
               "from the Sun so steadily that it brightens no further, and so to give the Earth more than the billion "
               "years the Sun would otherwise leave it. It turns the swarm from a machine for taking into a machine "
               "for keeping, and it is why the swarm's makers can promise that their star will still shine when every "
               "work of theirs has long turned to dust.",
         strategy="A team project after The Inner Swarm: happiness in every one of your cities, and a little happiness "
                  "in every city of the world, since every people shares the Sun.",
         icon='An hourglass whose upper bulb holds a small bright Sun, its sand running very slowly. Gold, white and '
              'deep blue.',
         splash='The Earth seen from space at dawn, oceans bright and blue, with the Sun beyond it wrapped in a faint '
                'web of collectors and two thin jets rising from its poles. Calm and hopeful. Blue, gold and white.'),
]

# ---------------------------------------------------------------- industrial craft (units; clones listed per unit)
UNIT_CATS = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
             'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC']


def unitais(items):
    return ('raw', [('UnitAI', [('UnitAIType', u), ('bUnitAI', 1)]) for u in items])


def subcombats(items):
    return ('raw', [('SubCombatType', u) for u in items])


def meshgroup(size, required, art):
    return [('iGroupSize', size), ('fMaxSpeed', '1.75'), ('fPadTime', 1), ('iMeleeWaveSize', size),
            ('iRangedWaveSize', 0),
            ('UnitMeshGroup', [('iRequired', required), ('EarlyArtDefineTag', art), ('LateArtDefineTag', art)])]


UNITS = [
    # clone of UNIT_NANOWORKER (P2K): same combat class, sub-combats, AI, movement; Builds cut to the solar /
    # swarm improvements, work rate 700 -> 1000, its asteroid-capture Action (embedded Python) left out
    dict(key='HZ_SWARM_RIGGER', name='Swarm Rigger', tech=SO, clone='UNIT_NANOWORKER',
         tags=[('Capture', 'UNIT_HZ_SWARM_RIGGER'), ('Combat', 'UNITCOMBAT_SPACE_WORKER'),
               ('SubCombatTypes', subcombats(['UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_CIVILIAN',
                                              'UNITCOMBAT_PACIFIST', 'UNITCOMBAT_SPECIES_AI',
                                              'UNITCOMBAT_MOTILITY_FOOT', 'UNITCOMBAT_QUALITY_SUPERIOR',
                                              'UNITCOMBAT_GROUP_COMPANY', 'UNITCOMBAT_SIZE_MEDIUM',
                                              'UNITCOMBAT_HEALS_AS_TECH', 'UNITCOMBAT_HEALS_AS_MECHANICAL'])),
               ('Domain', 'DOMAIN_LAND'), ('MapCategoryTypes', [('MapCategoryType', c) for c in UNIT_CATS]),
               ('bCanMoveAllTerrain', 1), ('bCanMoveImpassable', 1), ('DefaultUnitAI', 'UNITAI_WORKER'),
               '@TEXTS', ('Advisor', 'ADVISOR_ECONOMY'), ('bIgnoreTerrainCost', 1),
               ('UnitAIs', unitais(['UNITAI_WORKER'])),
               ('Builds', ('raw', [('BuildType', b) for b in ['BUILD_SPACE_SOLAR_ARRAY', 'BUILD_SOLAR_CONCENTRATOR',
                                                              'BUILD_MERCURY_SOLAR_ARRAY', 'BUILD_SUN_SCOOP',
                                                              'BUILD_HZ_MIRROR_SWARM']])),
               ('PrereqOrBuildings', blist(['BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_CISLUNAR_DOCKING_BAY'])),
               ('PrereqTech', SO), ('iCost', 7500), ('iHurryCostModifier', 10000), ('iAdvancedStartCost', 100),
               ('iBaseUpkeep', 1), ('iMoves', 24), ('iWorkRate', 1000), ('iAsset', 1),
               ('UnitMeshGroups', meshgroup(3, 2, 'ART_DEF_UNIT_HZ_SWARM_RIGGER')),
               ('FormationType', 'FORMATION_TYPE_DEFAULT')],
         art=('ART_DEF_UNIT_HZ_CARGO_TUG', [('fScale', '0.4'), ('fInterfaceScale', '1.0'),
                                            ('NIF', 'Art/Units/FinalFrontier_Scout/Scout.nif'),
                                            ('KFM', 'Art/Units/FinalFrontier_Scout/Scout.kfm'),
                                            ('SHADERNIF', 'Art/Units/FinalFrontier_Scout/Scout_FX.nif'),
                                            ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/FighterShadow.nif'),
                                                           ('ShadowAttachNode', 'BIP Pelvis'), ('fShadowScale', 0)]),
                                            ('fBattleDistance', '0.35'), ('fRangedDeathTime', '0.31'),
                                            ('bSmoothMove', 1), ('fAngleInterpRate', '720.0'), ('fBankRate', '0.2'),
                                            ('bActAsRanged', 1), ('TrainSound', 'AS2D_UNIT_BUILD_UNIT'),
                                            ('SelectionSound', 'AS3D_UN_SPACESHIP_FORTIFY'),
                                            ('ActionSound', 'AS3D_UN_SPACESHIP_FORTIFY')]),
         summary='space worker: builds space solar arrays, solar concentrators, Mercury solar arrays, sun scoops and '
                 'Statite Mirror Swarms at work rate 1000 (live Nanoworker 700); needs a docking bay',
         pedia="Riggers once set up the masts, yards and ropes of sailing ships. The swarm's riggers do the same for "
               "collectors: small robot craft that unfold film, tension the booms, align the mirrors and string the "
               "power links of the arrays that gather around a colony. They work in teams, as the old riggers did, and "
               "a team raises in days what the space crews before them needed weeks to build.",
         help="A fast space worker for the swarm. It builds only the solar improvements - space solar arrays, solar "
              "concentrators, Mercury solar arrays, sun scoops and Statite Mirror Swarms - but at a higher work rate "
              "than any earlier space worker. Trained in a city with a docking bay.",
         icon='Three small nimble spacecraft with folding arms unrolling a shining hexagonal mirror between them. '
              'Silver, orange and black.'),
    # clone of UNIT_HZ_VOLATILES_TANKER (Horizons UN): same freighter body, sub-combats, gates, AI and limits; its
    # food delivery (iBaseFoodChange) replaced by Buildings = the Swarm Collector Station (MISSION_CONSTRUCT)
    dict(key='HZ_COLLECTOR_KIT_FREIGHTER', name='Collector Kit Freighter', tech=SO, clone='UNIT_HZ_VOLATILES_TANKER',
         tags=[('iInstanceCostModifier', 15), ('Capture', 'UNIT_HZ_COLLECTOR_KIT_FREIGHTER'),
               ('Combat', 'UNITCOMBAT_TRADE'),
               ('SubCombatTypes', subcombats(['UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_CIVILIAN',
                                              'UNITCOMBAT_PACIFIST', 'UNITCOMBAT_SPECIES_HUMAN',
                                              'UNITCOMBAT_MOTILITY_PILOTING', 'UNITCOMBAT_QUALITY_INFERIOR',
                                              'UNITCOMBAT_GROUP_SOLO', 'UNITCOMBAT_SIZE_HUGE',
                                              'UNITCOMBAT_HEALS_AS_PEOPLE', 'UNITCOMBAT_HEALS_AS_SPACECRAFT'])),
               ('Domain', 'DOMAIN_LAND'), ('MapCategoryTypes', [('MapCategoryType', c) for c in UNIT_CATS]),
               ('bCanMoveAllTerrain', 1), ('bCanMoveImpassable', 1), ('DefaultUnitAI', 'UNITAI_MERCHANT'),
               '@TEXTS', ('Advisor', 'ADVISOR_ECONOMY'), ('bIgnoreTerrainCost', 1), ('bNoNonTypeProdMods', 1),
               ('bNoCapture', 1), ('bRivalTerritory', 1),
               ('UnitAIs', unitais(['UNITAI_MERCHANT', 'UNITAI_ENGINEER'])),
               ('NotUnitAIs', unitais(['UNITAI_EXPLORE'])),
               ('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_LUNAR_LAUNCH_SITE',
                                            'BUILDING_MARTIAN_FACTORY', 'BUILDING_VENUS_CARBONWORKS',
                                            'BUILDING_DEEP_SPACE_DOCKING_BAY', 'BUILDING_TITAN_AIRPORT'])),
               ('PrereqTech', SO), ('TechTypes', ('raw', [('PrereqTech', 'TECH_ASTROENGINEERING')])),
               ('Buildings', blist(['BUILDING_SWARM_COLLECTOR'])),
               ('Flavors', flavors([('PRODUCTION', 6)])),
               ('iCost', 16000), ('iHurryCostModifier', 10000), ('iAdvancedStartCost', -1), ('iBaseUpkeep', 1),
               ('iMoves', 24), ('iAsset', 1),
               ('UnitMeshGroups', [('iGroupSize', 1), ('fMaxSpeed', '1.75'), ('fPadTime', 1), ('iMeleeWaveSize', 1),
                                   ('iRangedWaveSize', 0),
                                   ('UnitMeshGroup', [('iRequired', 1),
                                                      ('EarlyArtDefineTag', 'ART_DEF_UNIT_HZ_COLLECTOR_KIT_FREIGHTER')])]),
               ('FormationType', 'FORMATION_TYPE_DEFAULT')],
         art=('ART_DEF_UNIT_HZ_VOLATILES_TANKER', [('fScale', '0.24'), ('fInterfaceScale', '0.48'),
                                                   ('NIF', 'Art/Units/FinalFrontier_Carrier/Carrier.nif'),
                                                   ('KFM', 'Art/Units/FinalFrontier_Carrier/Carrier.kfm'),
                                                   ('SHADERNIF', 'Art/Units/FinalFrontier_Carrier/Carrier_FX.nif'),
                                                   ('ShadowDef', [('ShadowNIF', 'Art/Units/01_UnitShadows/CarrierShadow.nif'),
                                                                  ('ShadowAttachNode', 'BIP Pelvis'),
                                                                  ('fShadowScale', 0)]),
                                                   ('fBattleDistance', '1.30'), ('fRangedDeathTime', '0.31'),
                                                   ('bSmoothMove', 1), ('fAngleInterpRate', '720.0'),
                                                   ('fBankRate', '0.2'), ('bActAsRanged', 1),
                                                   ('TrainSound', 'AS2D_UNIT_BUILD_UNIT'),
                                                   ('SelectionSound', 'AS3D_UN_SPACESHIP_FORTIFY'),
                                                   ('ActionSound', 'AS3D_UN_SPACESHIP_FORTIFY')]),
         summary='carries one Swarm Collector Station: Construct in an own space city that could build it - the '
                 'station stands at once, the freighter is used up; needs Astroengineering too; human-only',
         pedia="A Swarm Collector Station need not be built where it is to stand. Mills and yards in the great "
               "industrial habitats make its parts in quantity, and a kit freighter carries one complete station, "
               "folded and numbered, to a young colony, where it is unfolded and switched on within days. Building in "
               "large prefabricated blocks is already how most big ships are built on Earth; in space the blocks can "
               "be as large as the freighter can hold.",
         help="Carries one complete Swarm Collector Station. Bring it to one of your space cities that could build the "
              "station and choose Construct: the station is finished at once and the freighter is used up. Needs "
              "Astroengineering as well as Swarm Orchestration. Computer players do not train it.",
         icon='A broad freighter carrying a large folded hexagonal panel stack strapped to its spine, a small Sun '
              'behind. Steel grey, gold and black.'),
]

# ---------------------------------------------------------------- chronicle events (EV pattern: iWeight -1, once per
# player, bPickCity + BuildingsRequired; every trigger has a choice that can always be applied)
def ev_gold(n):
    return [('iGold', n), ('iRandomGold', n // 2), ('bGameSpeedScale', 1)]


def ev_culture(n, happy):
    return [('iCulture', n), ('iHappyTurns', happy)]


def ev_yield(building, n):
    return [('BuildingExtraYields', ('raw', [('BuildingExtraYield', [('Building', building),
                                                                      ('YieldType', 'YIELD_PRODUCTION'),
                                                                      ('iExtraYield', n)])]))]


def ev_commerce(building, ctype, n):
    return [('BuildingExtraCommerces', ('raw', [('BuildingExtraCommerce', [('Building', building),
                                                                            ('CommerceType', ctype),
                                                                            ('iExtraCommerce', n)])]))]


def ev_specialists(spec, n):
    return [('FreeSpecialistCounts', ('raw', [('FreeSpecialistCount', [('SpecialistType', spec),
                                                                        ('iFreeSpecialistCount', n)])]))]


def ev_grant(building):
    return [('Building', building), ('iBuildingChange', 1)]


EVENTS = [
    dict(key='FOUNDRY', building='BUILDING_HZ_SWARM_FOUNDRY',
         news="The %s1_civ_adjective people have founded the Foundry of the Swarm, to raise a mantle of collectors "
              "around the Sun.",
         body="The charter of the Foundry of the Swarm was sealed today in %s2_city. Its first order is modest - film "
              "for ten thousand collectors - but the plan it adopted runs for centuries and ends with the Sun inside a "
              "swarm. Chemists from the old laboratories and miners from the far belts sat at one table, and for once "
              "nobody argued about who would get the credit.",
         choices=[("Run the mills day and night.", ev_yield('BUILDING_HZ_SWARM_FOUNDRY', 200)),
                  ("Found a guild of swarm engineers.", ev_specialists('SPECIALIST_GREAT_ENGINEER', 2)),
                  ("Sell shares in the swarm.", ev_gold(40000))],
         art='The signing of a charter in an orbital hall: engineers and chemists around a long table under the emblem '
             'of a Sun ringed by collectors, a window behind them showing rolls of shining film drifting in space. '
             'Warm light, quiet ceremony.'),
    dict(key='FIRST_FILM', building='BUILDING_HZ_FILM_DEPOSITION_MILL',
         news="The %s1_civ_adjective people have begun making mirror film in space by the square kilometre.",
         body="The mill at %s2_city ran its first full roll today: a ribbon of aluminium a few hundred atoms thick and "
              "wider than a city street, wound onto a drum the size of a cathedral. Seen against the Sun it is dark on "
              "one side and blinding on the other. The engineers say it would not survive a single breath of wind, "
              "and that it will never meet one.",
         choices=[("Show the film to every world.", ev_culture(20000, 10)),
                  ("Put it straight to work.", ev_yield('BUILDING_HZ_FILM_DEPOSITION_MILL', 100)),
                  ("Sell the first rolls.", ev_gold(20000))],
         art='A gigantic drum in an open space workshop winding up a ribbon of mirror film that blazes with reflected '
             'sunlight on one side and is dark on the other; tiny suited workers along the edge for scale.'),
    dict(key='POWER_GRID', building='BUILDING_HZ_HELIOCENTRIC_POWER_GRID',
         news="The %s1_civ_adjective people have closed the Heliocentric Power Grid: the Sun's power now reaches every "
              "world they hold.",
         body="At midnight by the clocks of %s2_city the last relay mirror swung into line, and power that had left the "
              "sunward stations some forty minutes earlier arrived at the moons of Jupiter. For the first time the "
              "colonies of the dark outer system have as much energy as the cities of the Earth, and the market for it "
              "never closes. The engineers have asked for an evening off. The beams have not.",
         choices=[("Sell power to all comers.", ev_commerce('BUILDING_HZ_HELIOCENTRIC_POWER_GRID', 'COMMERCE_GOLD', 1000)),
                  ("Light up the outer moons.", ev_culture(60000, 20)),
                  ("Train a corps of beam engineers.", ev_specialists('SPECIALIST_GREAT_ENGINEER', 3))],
         art='An icy moon of Jupiter at night, its domes suddenly lit as a thin golden beam arrives from the distant '
             'Sun-side of the sky; the banded planet looms behind. Cold blues lit by warm gold.'),
    dict(key='ORBIT_DIRECTORATE', building='BUILDING_HZ_SWARM_ORBIT_DIRECTORATE',
         news="The %s1_civ_adjective people have opened the Swarm Orbit Directorate, the keeper of a billion orbits.",
         body="The Directorate at %s2_city entered its billionth orbit in the register today. In its first hour it sent "
              "out four million warnings and ordered sixty thousand small corrections, and nothing in the swarm "
              "touched anything else. The few people on duty marked the occasion quietly; the machines did not notice "
              "it at all.",
         choices=[("Open the register to every scientist.",
                   ev_commerce('BUILDING_HZ_SWARM_ORBIT_DIRECTORATE', 'COMMERCE_RESEARCH', 1500)),
                  ("Publish the first map of the swarm.", ev_culture(60000, 20)),
                  ("Endow a chair of orbital mechanics.", ev_specialists('SPECIALIST_GREAT_SCIENTIST', 3))],
         art='A handful of people in a dim hall looking up at a ceiling-sized live map of countless thin orbits around '
             'the Sun, one tiny counter in the corner reading a one followed by nine zeros. Blue, white and gold.'),
    dict(key='STAR_LIFT', building='BUILDING_HZ_GREAT_STAR_LIFT',
         news="The %s1_civ_adjective people have begun to lift matter from the Sun itself.",
         body="Above the poles of the Sun two pale jets now rise where none rose before, and today the first cargo of "
              "lifted hydrogen reached %s2_city. The astronomers who have weighed the Sun for centuries checked their "
              "figures twice: it is lighter by a sliver too small to measure, and it will shine the longer for it. The "
              "Sun has not noticed. In a few million years it will.",
         choices=[("Feed the foundries first.", ev_yield('BUILDING_HZ_GREAT_STAR_LIFT', 1000)),
                  ("Hold the festival of the Long Sun.", ev_culture(80000, 30)),
                  ("Sell the first lifted hydrogen.", ev_gold(120000))],
         art='The limb of the Sun filling the bottom of the picture, a pale braided jet of gas rising from its pole '
             'toward a ring of stations; a tanker ship in the foreground glowing orange. Orange, gold and violet-black.'),
    dict(key='EPILOGUE', building=COORDINATOR,
         news="The %s1_civ_adjective people have completed the Swarm. Their Sun is kept.",
         body="For some years now the Coordinator at %s2_city has kept the swarm in order, and today the last "
              "collectors took their places: the swarm is whole.[PARAGRAPH:1]Around the Sun, where once there was only light streaming away into the dark, a "
              "billion collectors turn in their appointed orbits, and no two of them have ever met. Between them the "
              "light of the star is caught, turned into power and sent wherever there are people: to the cities of the "
              "old Earth, to the domes of Mars, to habitats beyond Neptune that have never seen a sunrise worth the "
              "name. For the first time a people lives not on a sliver of its star's light but on all of it."
              "[PARAGRAPH:1]And at the poles of the Sun the lifting goes on. The star is lighter now by a little, and "
              "burns a little more slowly. Left alone it would have grown hotter until the seas of the Earth boiled "
              "away, and swelled at last into a red giant. It is no longer alone. The keepers of the swarm mean to hold "
              "it steady for longer than the Earth has existed.[PARAGRAPH:1]There is no one left to defeat here. There "
              "is a trust to be kept. In the archives a clerk has entered one line in a ledger that will be read for a "
              "billion years: on this day the Sun passed into our keeping. Whatever we do next, we will do by its "
              "light.",
         choices=[("Declare the Sun kept for all generations.", ev_grant('BUILDING_HZ_KEPT_SUN') + [('bGoldenAge', 1)]),
                  ("Write the trust into the founding law.", ev_grant('BUILDING_HZ_KEPT_SUN') + [('iHappyTurns', 40)]),
                  ("Teach every child to read the swarm.",
                   ev_grant('BUILDING_HZ_KEPT_SUN') + ev_specialists('SPECIALIST_GREAT_SCIENTIST', 3))],
         art='The whole Solar System seen from far above the plane: a calm golden Sun wrapped in a fine shimmering '
             'veil of collectors, faint beams reaching out to small bright worlds, two slender jets at its poles. '
             'Serene and vast, gold on deep blue-black.'),
]

# ---------------------------------------------------------------- concept pages (round 1's "Sol" pages, batch PD)
L = lambda t, n: '[LINK=%s]%s[\\LINK]' % (t, n)
CONCEPTS = [
    ('CONCEPT_HZ_DS_SWARM', 'The Swarm Destiny',
     "[BOLD]What the Swarm is[\\BOLD][NEWLINE]The Earth catches less than one part in two billion of the Sun's light; "
     "the rest streams away into space. In 1960 Freeman Dyson argued that a civilization that keeps growing will in the "
     "end gather that light with a loose swarm of collectors on independent orbits around its star. The Swarm is the "
     "oldest of the destinies in this game: the " + L('CONCEPT_HZ_SOL_VICTORY', 'Dyson Swarm victory') + ", won by "
     "completing the " + L(COORDINATOR, 'Dyson Swarm Coordinator') + " after the last technology, " +
     L('TECH_KARDASHEV_ASCENSION', 'Kardashev Ascension') + ".[PARAGRAPH:2][BOLD]What its road adds[\\BOLD][NEWLINE]"
     "The victory itself is unchanged. Four technologies build the road to it - the swarm's material (" +
     L(GO, 'Gossamer Structures') + "), its power (" + L(PB, 'Interplanetary Power Beaming') + "), its traffic (" +
     L(SO, 'Swarm Orchestration') + ") and the keeping of the Sun (" + L(SH, 'Stellar Husbandry') + "). Each lies on "
     "the way to Kardashev Ascension. With them come the " + L('BUILDING_HZ_SWARM_FOUNDRY', 'Foundry of the Swarm') +
     ", eight buildings, three World Wonders, three great undertakings, two craft and a chronicle of the road's "
     "milestones. " + L('CONCEPT_HZ_DS_SWARM_ROAD', 'The Road to the Swarm') + " walks it step by step."
     "[PARAGRAPH:2][BOLD]The ending[\\BOLD][NEWLINE]Where the Dyson Swarm victory is switched on and Mastery is not, "
     "completing the Coordinator wins the game at the end of that turn. In a Mastery game no other victory can end "
     "the game, and the game goes on: some years after the Coordinator is completed the Epilogue of the Swarm is "
     "told, and it grants " + L('BUILDING_HZ_KEPT_SUN', 'The Kept Sun') + ": happiness in every city and a tenth "
     "more production, gold, research and culture across the empire. The Coordinator can be built only while the "
     "Dyson Swarm victory is switched on for the game."),
    ('CONCEPT_HZ_DS_SWARM_ROAD', 'The Road to the Swarm',
     "[BOLD]1. Material[\\BOLD][NEWLINE]" + L(GO, 'Gossamer Structures') + " brings the " +
     L('BUILDING_HZ_FILM_DEPOSITION_MILL', 'Thin-Film Deposition Mill') + ", which raises the swarm's great parts a "
     "quarter faster in its own city, and the " + L('BUILDING_HZ_GOSSAMER_RADIATOR_ARRAY', 'Gossamer Radiator Array') +
     ". The " + L('BUILDING_HZ_SWARM_FOUNDRY', 'Foundry of the Swarm') + " needs a Mill in its city and two thread "
     "capstones in your empire, the " + L('BUILDING_HZ_CAPSTONE_FLASK', 'capstone of the Flask') + " (chemistry) and "
     "the " + L('BUILDING_HZ_CAPSTONE_MINE', 'capstone of the Mine') + " (mining); it makes every great part of the "
     "swarm a quarter faster in every city. The first undertaking is the " +
     L('PROJECT_HZ_DS_PATHFINDER_FLIGHT', 'Swarm Pathfinder Flight') + ".[PARAGRAPH:2][BOLD]2. Power[\\BOLD]"
     "[NEWLINE]" + L(PB, 'Interplanetary Power Beaming') + ": the " +
     L('BUILDING_HZ_SUNWARD_BEAM_STATION', 'Sunward Beam Station') + " near the Sun, the " +
     L('BUILDING_HZ_FAR_ORBIT_BEAM_TERMINAL', 'Far-Orbit Beam Terminal') + " in the outer system, and the " +
     L('BUILDING_HZ_HELIOCENTRIC_POWER_GRID', 'Heliocentric Power Grid') + " that pays for both."
     "[PARAGRAPH:2][BOLD]3. Traffic[\\BOLD][NEWLINE]" + L(SO, 'Swarm Orchestration') + ": the " +
     L('BUILDING_HZ_CONJUNCTION_ASSESSMENT_CENTER', 'Conjunction Assessment Center') + ", the " +
     L('BUILDING_HZ_COLLECTOR_TENDING_YARD', 'Collector Tending Yard') + " and the " +
     L('BUILDING_HZ_SWARM_ORBIT_DIRECTORATE', 'Swarm Orbit Directorate') + ", which makes every " +
     L('BUILDING_SWARM_COLLECTOR', 'Swarm Collector Station') + " and " +
     L('BUILDING_SWARM_RELAY', 'Swarm Computation Relay') + " you own worth more research; the " +
     L('UNIT_HZ_SWARM_RIGGER', 'Swarm Rigger') + ", a fast worker for solar improvements; the " +
     L('UNIT_HZ_COLLECTOR_KIT_FREIGHTER', 'Collector Kit Freighter') + ", which carries a whole Collector Station to a "
     "young colony once " + L('TECH_ASTROENGINEERING', 'Astroengineering') + " is known; and the undertaking " +
     L('PROJECT_HZ_DS_INNER_SWARM', 'The Inner Swarm') + ".[PARAGRAPH:2][BOLD]4. The keeping of the Sun[\\BOLD]"
     "[NEWLINE]" + L(SH, 'Stellar Husbandry') + ": the " +
     L('BUILDING_HZ_LIFTED_HYDROGEN_DEPOT', 'Lifted Hydrogen Depot') + ", the " +
     L('BUILDING_HZ_HELIOSEISMOLOGY_STATION', 'Helioseismology Station') + ", the " +
     L('BUILDING_HZ_GREAT_STAR_LIFT', 'Great Star Lift') + " in a city that reaches the Sun, and the last undertaking, " +
     L('PROJECT_HZ_DS_LONG_SUN', 'The Long Sun') + ".[PARAGRAPH:2][BOLD]5. The Coordinator[\\BOLD][NEWLINE]After " +
     L('TECH_KARDASHEV_ASCENSION', 'Kardashev Ascension') + " the " + L(COORDINATOR, 'Dyson Swarm Coordinator') +
     " is raised in the city of the " + L('BUILDING_SOLAR_DYSON_SPHERE', 'Solar Dyson Sphere') + ", with at least 100 "
     "citizens there and the " + L('BUILDING_SOLAR_MATRIOSHKA_BRAIN', 'Solar Matrioshka Brain') + " and five " +
     L('BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER', 'McKendree Cylinders') + " in your empire (see " +
     L('CONCEPT_HZ_SOL_VICTORY', 'Sol 02') + "). Its 160,000 production cannot be bought with gold; the Foundry's "
     "quarter and a Thin-Film Deposition Mill's quarter in that city are the help this road gives.[PARAGRAPH:2]"
     "[BOLD]Advice[\\BOLD][NEWLINE][ICON_BULLET]Build the Foundry as soon as the two capstones stand: it speeds every "
     "later step.[NEWLINE][ICON_BULLET]Put a Thin-Film Deposition Mill in the city meant for the Sphere and the "
     "Coordinator.[NEWLINE][ICON_BULLET]Outer colonies grow on beamed power: a Far-Orbit Beam Terminal is worth one "
     "production for each of their citizens."),
]

HINTS = [
    "The Foundry of the Swarm needs the capstones of the Flask and the Mine; once it stands, every great part of the "
    "Dyson Swarm - collectors, cylinders, the Sphere, the Brain and the Coordinator - is built a quarter faster in all "
    "your cities.",
    "In a Mastery game the Dyson Swarm Coordinator cannot end the game, but some years after it is completed the "
    "Epilogue of the Swarm is told and grants The Kept Sun, a lasting reward for the whole empire.",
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


def building_cost(e):
    return -1 if e['kind'] == 'EVT' else cost(e['tech'], e['kind'])


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L_ = [('Type', t)]
    if e['kind'] == 'WW':
        L_.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    L_.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L_ += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
           ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] in ('WW', 'NW'):
        L_.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L_.append(('fVisibilityPriority', 1))
    if e['tech']:
        L_.append(('PrereqTech', e['tech']))
    L_ += e['gates']
    if e['kind'] == 'EVT':
        L_.append(('iCost', -1))
    else:
        sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 3)}[e['kind']]
        L_ += [('iCost', building_cost(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
               ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]),
               ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e.get('gp'):
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L_.append(('iAsset', {'WW': 20, 'NW': 10, 'REG': 4, 'EVT': 20}[e['kind']]))
    L_.append(('Flavors', flavors(e['flav'])))
    # r8-rev-destiny: the Epilogue's reward is bNeverCapture like the other four rewards - batch DA gives a lost
    # reward back to its owner's capital, so a capturable copy would exist twice (conqueror + owner)
    if e['kind'] == 'WW':
        L_.append(('iConquestProb', 100))
    elif e['kind'] in ('NW', 'EVT'):
        L_.append(('bNeverCapture', 1))
    else:
        L_.append(('iConquestProb', 66))
    if e.get('nuke'):
        L_.append(('bNukeImmune', 1))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def project_xml(p):
    t = 'PROJECT_' + p['key']
    L_ = [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('MapCategoryTypes', [('MapCategoryType', c) for c in PROJECT_CATS]), ('TechPrereq', p['tech']),
          ('iMaxTeamInstances', 1), ('iCost', cost(p['tech'], 'PROJ'))]
    if p['prereq']:
        L_.append(('PrereqProjects', [('PrereqProject', [('ProjectType', p['prereq']), ('iNeeded', 1)])]))
    L_ += p['eff']
    pid = p['key'][len('HZ_'):].lower()
    L_ += [('MovieDefineTag', 'ART_DEF_MOVIE_' + p['key']),
           ('Button', 'Art/Interface/Buttons/Horizons/hz_proj_%s.dds' % pid)]
    out = ['\t\t<ProjectInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</ProjectInfo>')
    return out


def unit_xml(u):
    t = 'UNIT_' + u['key']
    out = ['\t\t<UnitInfo>']
    emit_value(out, 3, 'Type', t)
    for item in u['tags']:
        if item == '@TEXTS':
            for tag, key in (('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
                             ('Help', 'TXT_KEY_' + t + '_HELP')):
                emit_value(out, 3, tag, key)
            continue
        emit_value(out, 3, item[0], item[1])
    out.append('\t\t</UnitInfo>')
    return out


def unit_art_xml(u):
    t = 'ART_DEF_UNIT_' + u['key']
    src, items = u['art']
    out = ['\t\t<!-- element set of %s (live); model reused, only the button is new -->' % src, '\t\t<UnitArtInfo>']
    emit_value(out, 3, 'Type', t)
    emit_value(out, 3, 'Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % u['key'][len('HZ_'):].lower())
    for tag, v in items:
        emit_value(out, 3, tag, v)
    out.append('\t\t</UnitArtInfo>')
    return out


BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'


def trigger_xml(ev):
    t = 'EVENTTRIGGER_HZ_DS_' + ev['key']
    L_ = [('Type', t), ('WorldNewsTexts', [('Text', 'TXT_KEY_' + t)]),
          ('TriggerTexts', [('TriggerText', [('Text', 'TXT_KEY_EVENT_TRIGGER_HZ_DS_%s_1' % ev['key']),
                                              ('Era', 'NONE')])]),
          ('EventArt', 'Art/Event_Images/Horizons/hz_ds_%s.dds' % ev['key'].lower()),
          ('iPercentGamesActive', 100), ('iWeight', -1),
          ('BuildingsRequired', [('Building', ev['building'])]), ('iNumBuildings', 1),
          ('Events', [('Event', 'EVENT_HZ_DS_%s_%d' % (ev['key'], i + 1)) for i in range(len(ev['choices']))]),
          ('bPickCity', 1), ('bShowPlot', 0)]
    if ev['key'] == 'EPILOGUE':
        # r8-rev-destiny (coordinator, DA_STAGE2_NOTES 6): round 1's EV event owns the Coordinator's turn; batch DA's
        # hook makes the Epilogue possible 5 x speed turns after its pulse first sees the Coordinator
        L_.append(('PythonCanDo', 'hzSwarmEpilogue'))
    out = ['\t\t<EventTriggerInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</EventTriggerInfo>')
    return out


def event_xml(ev, i):
    t = 'EVENT_HZ_DS_%s_%d' % (ev['key'], i + 1)
    L_ = [('Type', t), ('Description', 'TXT_KEY_' + t), ('bPickCity', 1)] + ev['choices'][i][1] + \
         [('Button', BUTTON), ('iAIValue', 1)]
    out = ['\t\t<EventInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</EventInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def by_x(t):
    return float(PLAN_DS[t]['x_new'])


def text_entries():
    out = []
    for t in sorted(PLAN_DS, key=by_x):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_DS[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strat)]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for p in PROJECTS:
        k = 'TXT_KEY_PROJECT_' + p['key']
        out += [(k, p['name']), (k + '_PEDIA', p['pedia']), (k + '_STRATEGY', p['strategy'])]
    for u in UNITS:
        k = 'TXT_KEY_UNIT_' + u['key']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    for ev in EVENTS:
        out.append(('TXT_KEY_EVENTTRIGGER_HZ_DS_' + ev['key'], ev['news']))
        out.append(('TXT_KEY_EVENT_TRIGGER_HZ_DS_%s_1' % ev['key'], ev['body']))
        for i, (label, _) in enumerate(ev['choices']):
            out.append(('TXT_KEY_EVENT_HZ_DS_%s_%d' % (ev['key'], i + 1), label))
    for ctype, name, page in CONCEPTS:
        out += [('TXT_KEY_' + ctype, name), ('TXT_KEY_' + ctype + '_PEDIA', page)]
    return out


def header(kind_root, schema, comment):
    return ["<?xml version='1.0' encoding='UTF-8'?>", '<!-- %s -->' % comment,
            '<%s xmlns="x-schema:../../XML/Schema/%s">' % (kind_root, schema)]


def main():
    missing = [t for t in PLAN_DS if t not in TECHS] + [t for t in TECHS if t not in PLAN_DS]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    gen = 'Generated by HorizonsDev/staging/DS/_work/gen_ds.py - do not edit by hand.'
    MOD = os.path.join(DS, 'Modules', 'Horizons')

    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW', 'EVT'))
    xml = header('Civ4BuildingInfos', 'C2C_CIV4BuildingsSchema.xml',
                 'Horizons module, batch DS (round 8 "Crescendo", destiny "the Swarm"): the road to the live Dyson Swarm '
                 'victory - %d ordinary buildings, %d World Wonders, the National Wonder Foundry of the Swarm and %d '
                 'event-only building (the Epilogue\'s reward). %s' % (n['REG'], n['WW'], n['EVT'], gen))
    xml.append('\t<BuildingInfos>')
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4BuildingInfos.xml'), '\n'.join(xml))

    xml = header('Civ4ProjectInfo', 'C2C_CIV4GameInfoSchema.xml',
                 'Horizons module, batch DS: the Swarm\'s megaproject chain - three team projects, each requiring the '
                 'one before. %s' % gen)
    xml.append('\t<ProjectInfos>')
    for p in PROJECTS:
        xml += project_xml(p)
    xml += ['\t</ProjectInfos>', '</Civ4ProjectInfo>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4ProjectInfo.xml'), '\n'.join(xml))

    xml = header('Civ4EventTriggerInfos', 'C2C_CIV4EventSchema.xml',
                 'Horizons module, batch DS: six chronicle milestones of the Swarm\'s road (iWeight -1, once per '
                 'player, not paced); the last is the EPILOGUE, which fires some years after the live Dyson Swarm '
                 'Coordinator is completed (PythonCanDo hzSwarmEpilogue of batch DA: 5 turns x game speed after its '
                 'pulse first sees the Coordinator). %s' % gen)
    xml.append('\t<EventTriggerInfos>')
    for ev in EVENTS:
        xml += trigger_xml(ev)
    xml += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4EventTriggerInfos.xml'), '\n'.join(xml))

    xml = header('Civ4EventInfos', 'C2C_CIV4EventSchema.xml',
                 'Horizons module, batch DS: the choices of the six chronicle triggers. %s' % gen)
    xml.append('\t<EventInfos>')
    for ev in EVENTS:
        for i in range(len(ev['choices'])):
            xml += event_xml(ev, i)
    xml += ['\t</EventInfos>', '</Civ4EventInfos>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4EventInfos.xml'), '\n'.join(xml))

    xml = header('Civ4UnitInfos', 'C2C_CIV4UnitSchema.xml',
                 'Horizons module, batch DS: two industrial craft of the swarm (clones of live units, see notes_DS.md). '
                 '%s' % gen)
    xml.append('\t<UnitInfos>')
    for u in UNITS:
        xml += unit_xml(u)
    xml += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4UnitInfos.xml'), '\n'.join(xml))

    xml = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch DS: unit art defines. Every model is a live one; only the buttons are new. '
           '%s -->' % gen,
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u in UNITS:
        xml += unit_art_xml(u)
    xml += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4ArtDefines_Unit.xml'), '\n'.join(xml))

    xml = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch DS: concept pages of the Swarm destiny (Civilopedia, Concepts). %s -->' % gen,
           '<Civ4NewConceptInfos xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<NewConceptInfos>']
    for ctype, name, page in CONCEPTS:
        xml += ['\t\t<NewConceptInfo>', '\t\t\t<Type>%s</Type>' % ctype,
                '\t\t\t<Description>TXT_KEY_%s</Description>' % ctype,
                '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % ctype, '\t\t</NewConceptInfo>']
    xml += ['\t</NewConceptInfos>', '</Civ4NewConceptInfos>', '']
    write(os.path.join(MOD, 'Horizons_DS_CIV4NewConceptInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(DS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DS_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_DS, key=by_x):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(DS, 'techs_DS.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_DS, key=by_x):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_DS[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        if e['kind'] in ('WW', 'NW'):
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for p in PROJECTS:
        i = 'hz_proj_' + p['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', p['name'] + ' (project)', p['icon'] + ' Button icon; no text.')))
        art.append('\t'.join((i, 'splash', p['name'] + ' (project)', p['splash'] + ' Project splash; no readable '
                                                                                   'text.')))
    for u in UNITS:
        i = 'hz_' + u['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', u['name'] + ' (unit)', u['icon'] + ' Unit button: one bold silhouette, '
                                                                            'readable at 64 px; no text.')))
    for ev in EVENTS:
        art.append('\t'.join(('hz_ds_' + ev['key'].lower(), 'event', 'EVENTTRIGGER_HZ_DS_' + ev['key'],
                              ev['art'] + ' Event picture; no readable text.')))
    write(os.path.join(DS, 'art_DS.tsv'), '\n'.join(art) + '\n')
    write(os.path.join(DS, 'hints_DS.json'), json.dumps(HINTS, indent=2) + '\n')

    tab = ['# Batch DS - what the generator wrote (table)', '',
           '| Type | name | class | technology | cost | effect |', '|---|---|---|---|---|---|']
    for e in SPEC:
        tab.append('| BUILDING_%s | %s | %s | %s | %d | %s |' % (e['key'], e['name'], e['kind'], e['tech'] or '-',
                                                              building_cost(e), e['summary']))
    for p in PROJECTS:
        tab.append('| PROJECT_%s | %s | team project | %s | %d | %s |' % (p['key'], p['name'], p['tech'],
                                                                       cost(p['tech'], 'PROJ'), p['summary']))
    for u in UNITS:
        cst = [v for k, v in [x for x in u['tags'] if x != '@TEXTS'] if k == 'iCost'][0]
        tab.append('| UNIT_%s | %s | unit (clone of %s) | %s | %d | %s |' % (u['key'], u['name'], u['clone'], u['tech'],
                                                                           cst, u['summary']))
    for ev in EVENTS:
        tab.append('| EVENTTRIGGER_HZ_DS_%s | - | chronicle event | (needs %s) | - | %s |' % (
            ev['key'], ev['building'], ' / '.join(c[0] for c in ev['choices'])))
    write(os.path.join(HERE, 'table_ds.md'), '\n'.join(tab) + '\n')

    print('written: %d buildings (%d REG, %d WW, %d NW, %d event-only), %d projects, %d units, %d triggers / %d events, '
          '%d concepts, %d text entries, %d art rows' % (len(SPEC), n['REG'], n['WW'], n['NW'], n['EVT'], len(PROJECTS),
                                                         len(UNITS), len(EVENTS),
                                                         sum(len(e['choices']) for e in EVENTS), len(CONCEPTS),
                                                         len(text_entries()), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-36s %-38s %7d  %s' % (e['kind'], e['key'], e['tech'] or '-', building_cost(e), e['summary'][:90]))


if __name__ == '__main__':
    main()
