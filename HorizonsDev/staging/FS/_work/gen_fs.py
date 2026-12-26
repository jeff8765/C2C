# -*- coding: ascii -*-
"""Generator for Horizons batch FS (round 17 "Mosaic"; Nanotech, Transhuman and Stellar eras): 38 buildings on the 29
plan technologies of batch FS (content/r17/research/thin_techs_r17.tsv).

    python -B gen_fs.py

ONE table (below) holds every name, number and text. It writes (under content/r17/staging/FS)
  Modules/Horizons/Horizons_FS_CIV4BuildingInfos.xml
  Modules/Horizons/Horizons_FS_CIV4ArtDefines_Building.xml
  XML/GameText/Modules/Horizons/Horizons_FS_CIV4GameText.xml
  _work/art_FS.tsv
Prices: content/r17/tools/cost_r17.py price(kind, tech) at every run (house rule at the technology's cost_col).
Shape: ordinary entries as HZ/staging/ZL (gen_zl.py / emit_zl.py), wonders as content/r14/staging/ZP (wlib_r14w.py),
space-only entries as the live round-9 / round-14 buildings (Lunar Cell Vault, Torpor Ward, Jezero Succession
Reserve, Venus Shade Directorate). Tags are sorted in the schema's order (wonder_rebalance.schema_order()).
Sources of every fact: notes_FS.md. Edit here and re-run; never hand-edit the generated files.
"""
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BATCH = 'FS'
R17 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R17, 'tools'))
import cost_r17 as C  # noqa: E402
import wonder_rebalance as WR  # noqa: E402   (on the path through cost_r17 / hz_r17)

EARTH = ['MAPCATEGORY_EARTH']
ORBIT = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
LUNAR = ['MAPCATEGORY_LUNAR']
MARS = ['MAPCATEGORY_MARTIAN']
VENUS = ['MAPCATEGORY_VENUSIAN']
CORE = {'MAPCATEGORY_LUNAR': 'BUILDING_SPACE_COLONY_LUNAR_BASE', 'MAPCATEGORY_MARTIAN': 'BUILDING_SPACE_COLONY_MARTIAN',
        'MAPCATEGORY_VENUSIAN': 'BUILDING_SPACE_COLONY_VENUS'}

SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('props', [])
    k.setdefault('gp', None)
    k.setdefault('specs', [])
    k.setdefault('splash', None)
    SPEC.append(k)


def c(g=0, r=0, cu=0, e=0):     # gold, research, culture, espionage
    return (g, r, cu, e)


def y(f=0, p=0, cm=0):          # food, production, commerce
    return (f, p, cm)


T = lambda s: s if s.startswith('TECH_') else 'TECH_' + s  # noqa: E731

# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Nanotech Lifestyle (col 145)
B(key='HZ_NANOFILTRATION_WATER_WORKS', name='Nanofiltration Water Works', tech='TECH_NANOTECH_LIFESTYLE', kind='REG',
  cats=EARTH, adv='ADVISOR_GROWTH',
  eff=dict(yields=y(0, 6), commerce=c(5), health=2),
  props=[('WATER_POLLUTION', -4)],
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='+2 health, +6 production, +5 gold, water pollution -4',
  pedia="Nanofiltration pushes water through membranes whose pores are only about one to ten nanometres wide, "
        "slightly wider than those used for reverse osmosis and far narrower than the filters of microfiltration "
        "and ultrafiltration. Its first uses were in water treatment, and above all in softening water. The "
        "membrane holds back the calcium and magnesium ions that leave scale in pipes, kettles and boilers while "
        "letting smaller ions pass, and unlike the older softeners it does so without adding sodium to the water. "
        "A nanofiltration works draws hard water from wells, lakes or rivers, drives it at pressure through banks "
        "of membrane modules and cleans them in turn as a film builds up on their surface, sending out soft water "
        "to the homes and factories of the city.",
  strategy="Softening the city's water with nanometre membranes adds health, production and a little gold.",
  icon='A long hall of white pressure tubes in rows, a clear stream of water pouring from the last one. White, steel '
       'grey and clear blue.')

# ------------------------------------------------------------------ Nanopunk (col 148)
B(key='HZ_NANOTOXICOLOGY_LABORATORY', name='Nanotoxicology Laboratory', tech='TECH_NANOPUNK', kind='REG',
  cats=EARTH, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(0, 10), health=2),
  props=[('EDUCATION', 4)],
  flav=[('SCIENCE', 4), ('GROWTH', 2)],
  summary='+10 research, +2 health, education 4',
  pedia="Particles a few nanometres across can behave very differently from the same substance in bulk, and "
        "nanotoxicology is the study of the harm they might do. Nanoparticles can be breathed in, swallowed, "
        "absorbed through the skin, or injected by accident or on purpose during medical treatment. Of these "
        "routes, breathing them in appears to be the greatest concern: in animal studies some nanomaterials have "
        "caused inflammation, scarring and cancer in the lungs, and some particles seem able to travel from where "
        "they settle to distant parts of the body such as the blood and the brain. A nanotoxicology laboratory "
        "exposes cells and test animals to new materials under controlled conditions before they reach factories "
        "and shops, follows where the particles go, and advises on the masks, filters and exposure limits that "
        "keep workers and the public safe.",
  strategy="Testing new nanomaterials for harm adds research, health and education.",
  icon='A sealed glove box with two black rubber gloves reaching in towards a tiny glowing particle cloud. Steel '
       'grey, black and warning yellow.')

B(key='HZ_NANOTECHNOLOGY_INITIATIVE_OFFICE', name='Nanotechnology Initiative Office', tech='TECH_NANOPUNK',
  kind='NW', cats=EARTH, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(15, 30), cmod=c(0, 10)),
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)],
  flav=[('SCIENCE', 8), ('GOLD', 2)],
  summary='+30 research, +15 gold, +10 percent research, Great Scientist 2, education 10; one per nation',
  pedia="On 21 January 2000, in a speech at the California Institute of Technology, President Bill Clinton said "
        "that some goals of nanotechnology research might take twenty years or more to reach, and that this was "
        "precisely why the federal government had a part to play. The National Nanotechnology Initiative was "
        "launched that year and received its first funding in 2001. It is a framework rather than a laboratory: it "
        "coordinates the nanoscale research of many federal agencies and departments of the United States, and on "
        "3 December 2003 it was given a footing in law by the 21st Century Nanotechnology Research and Development "
        "Act. A national initiative office of this kind keeps the common research plan, follows the money spent "
        "across the agencies, and brings scientists from separate ministries, universities and companies together "
        "around shared goals.",
  strategy="A national office coordinating nanotechnology research adds research, gold, education and Great "
           "Scientist points.",
  icon='A government office building with a giant hexagonal carbon lattice sculpture rising from its forecourt. Pale '
       'stone, graphite black and blue.')

# ------------------------------------------------------------------ Biopunk (col 149)
B(key='HZ_COMMUNITY_BIOLOGY_LAB', name='Community Biology Lab', tech='TECH_BIOPUNK', kind='REG',
  cats=EARTH, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(0, 8, 4), happy=1),
  props=[('EDUCATION', 5)],
  flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+8 research, +4 culture, +1 happiness, education 5',
  pedia="Biology needs benches, incubators, centrifuges and a safe place to use them, which most people find only "
        "at a university or a company. A community biology lab opens them to anyone. Genspace in Brooklyn, New "
        "York, grew out of the hacking, biohacking and do-it-yourself biology movements and has worked since 2009 "
        "for citizen science and public access to biotechnology. In 2010 it opened the first community biology "
        "laboratory, and in December of that year a laboratory at Biosafety Level One, the lowest level of "
        "containment for work with living organisms. Labs of this kind run evening courses, host school classes and "
        "let amateurs carry out their own projects alongside working scientists, under the same rules of safe "
        "practice that govern any professional laboratory.",
  strategy="Opening a biology lab to the public adds research, culture, education and a little happiness.",
  icon='A shop-front laboratory with a big window, people at a bench with pipettes and petri dishes inside. Warm '
       'yellow light, white and green.')

B(key='HZ_BIOLOGICAL_PARTS_REGISTRY', name='Biological Parts Registry', tech='TECH_BIOPUNK', kind='NW',
  cats=EARTH, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(10, 25, 15), cmod=c(0, 10), health=1),
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6)],
  flav=[('SCIENCE', 8), ('CULTURE', 2)],
  summary='+25 research, +15 culture, +10 gold, +10 percent research, +1 health, Great Scientist 2, education 6; one per nation',
  pedia="Engineers build from standard parts, and synthetic biologists set out to do the same with DNA. BioBrick "
        "parts, described and introduced at the Massachusetts Institute of Technology in 2003, are DNA sequences "
        "that follow one assembly standard, so that pieces of genetic code can be joined in any order like "
        "interchangeable components. In the same year the iGEM competition at MIT founded the Registry of Standard "
        "Biological Parts to collect them, and by 2026 it held more than 84,000. Its parts go to university "
        "laboratories, established scientists and the student teams of the yearly iGEM Competition. A national "
        "parts registry keeps such a collection: it checks and documents every sequence, stores the samples deep "
        "frozen and ships them to any laboratory in the country that asks.",
  strategy="A national library of standard DNA parts adds research, culture, gold, education, a little health "
           "and Great Scientist points.",
  icon='A tall wall of small numbered freezer drawers, one pulled out to show rows of coloured sample tubes. Frost '
       'white, steel and bright primary colours.')

# ------------------------------------------------------------------ Care Robotics (col 149)
B(key='HZ_REHABILITATION_ROBOTICS_CENTRE', name='Rehabilitation Robotics Centre', tech='HZ_CARE_ROBOTICS',
  kind='REG', cats=EARTH, adv='ADVISOR_GROWTH',
  eff=dict(health=3, happy=1, commerce=c(0, 4)),
  specs=[('SPECIALIST_DOCTOR', 1)], gp=('UNIT_DOCTOR', 1),
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+3 health, +1 happiness, +4 research, 1 Doctor slot, Great Doctor 1',
  pedia="After a stroke the brain can relearn how to move a weak arm or leg, but only through long hours of "
        "repeated movement, and rehabilitation robots supply those hours. The first powered exoskeletons of the "
        "1960s, such as the Hardiman project, were meant mainly for military work, but by the 1980s research had "
        "turned to medicine, with robotic aids for stroke patients and people with spinal cord injuries. One of "
        "the best known early systems was MIT-Manus, built at the Massachusetts Institute of Technology, which "
        "gave robot-assisted therapy to stroke patients. Patients generally tolerate such therapy well, and it has "
        "proved an effective addition to the work of therapists. A rehabilitation robotics centre gathers arm "
        "trainers, walking frames and exoskeletons under one roof, where a few therapists can supervise many "
        "patients at once.",
  strategy="Robot-assisted therapy after strokes and injuries adds health, happiness, a little research and Great "
           "Doctor points.",
  icon='A robotic arm brace on a table guiding a patient\'s forearm along a curved track on a screen. White, '
       'soft blue and chrome.')

# ------------------------------------------------------------------ Structural Colour (col 153)
B(key='HZ_SYNTHETIC_OPAL_WORKS', name='Synthetic Opal Works', tech='HZ_STRUCTURAL_COLOUR', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 10), commerce=c(12, 0, 6)),
  flav=[('GOLD', 3), ('PRODUCTION', 2), ('CULTURE', 1)],
  summary='+10 production, +12 gold, +6 culture',
  pedia="Precious opal flashes with every colour, yet it holds no pigment. Opal is a hydrated form of silica, and "
        "in the mid-1960s it was shown that precious opal is built of tiny silica spheres, some 150 to 300 "
        "nanometres across, packed in an ordered lattice. Light passing through the lattice is diffracted and "
        "interferes with itself, so that the colour comes from the spacing of the spheres alone. Once the "
        "structure was understood it could be copied, and in 1974 Pierre Gilson made precious opal in the "
        "laboratory; the stones it makes are told from natural opal by the very regularity of their colour "
        "patches. A synthetic opal works builds the same ordered lattice of spheres under control, hardens it and "
        "cuts it for jewellery, inlays and decorative panels, colour made by shape instead of dye.",
  strategy="Growing precious opal from silica spheres adds production, gold and culture.",
  icon='A large cut oval opal gem flashing green, blue and red, set on a workbench beside a beaker of milky liquid. '
       'Rainbow sparks on dark wood.')

# ------------------------------------------------------------------ Virtual Coupling (col 153)
B(key='HZ_PLATOON_FREIGHT_DEPOT', name='Platoon Freight Depot', tech='HZ_VIRTUAL_COUPLING', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 8), commerce=c(18)),
  props=[('AIR_POLLUTION', -3)],
  flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+8 production, +18 gold, air pollution -3',
  pedia="Lorries driving close behind one another push less air, so the vehicles behind burn less fuel. "
        "Platooning puts this to work: a lead vehicle with a professional driver heads a line of vehicles that "
        "follow it automatically, braking and accelerating together. The European SARTRE project, begun in "
        "September 2009 to study platoons on ordinary motorways, made its first demonstration in January 2011 at a "
        "proving ground near Gothenburg in Sweden, where a lead truck was followed by a car. A year later, in "
        "Barcelona, three cars followed a truck entirely on their own at up to 90 kilometres an hour, never more "
        "than six metres apart. A platoon freight depot makes up such convoys for the long-distance roads, matches "
        "loads and routes and checks the electronic links between the vehicles before they set out.",
  strategy="Sending freight out in close automated convoys adds production and gold and cuts air pollution.",
  icon='Three box lorries driving nose to tail on a motorway, thin blue signal lines linking them. Asphalt grey, '
       'white trailers and blue.')

# ------------------------------------------------------------------ Crystalpunk (col 162)
B(key='HZ_HYDROTHERMAL_CRYSTAL_WORKS', name='Hydrothermal Crystal Works', tech='TECH_CRYSTALPUNK', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 14), commerce=c(10, 6)),
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+14 production, +10 gold, +6 research',
  pedia="Many crystals grow in nature from hot water deep in the Earth, and hydrothermal synthesis copies the "
        "process in steel. The raw material, called the nutrient, is sealed with water inside a pressure vessel, "
        "an autoclave, kept hotter at one end than at the other. At the hot end the nutrient dissolves; at the "
        "cooler end it is laid down again on a seed crystal, which grows slowly into a large one. The German "
        "geologist Karl Emil von Schafhaeutl reported the first such growth in 1845, when he grew microscopic "
        "quartz crystals in a pressure cooker, and in 1848 Robert Bunsen grew crystals at 200 degrees and 15 "
        "atmospheres in sealed glass tubes. A hydrothermal crystal works runs rows of autoclaves for weeks at a "
        "time; one drawback of the method is that nobody can watch a crystal grow inside the steel.",
  strategy="Growing large crystals in autoclaves adds production, gold and research.",
  icon='A row of squat steel pressure vessels, one opened to show a cluster of clear quartz crystals on a rack. '
       'Steel grey, clear crystal and orange heat.')

B(key='HZ_ALPINE_ARCHITECTURE', name="Taut's Alpine Architecture", tech='TECH_CRYSTALPUNK', kind='WW',
  cats=EARTH, adv='ADVISOR_CULTURE',
  eff=dict(commerce=c(20, 0, 40), happy=4),
  gp=('UNIT_ARTIST', 3),
  flav=[('CULTURE', 8), ('GOLD', 2)],
  summary='+40 culture, +20 gold, +4 happiness, Great Artist 3',
  # reviewer r17-rev4: renamed after the live form "Glaser's Powersat" / "Oberth's Mirror" and re-worded by decision
  # 12 - named as what it was (a utopian portfolio of drawings, Hagen 1919), not as an engineering study.
  pedia="Bruno Taut, born in Koenigsberg in 1880, was a German architect and planner of the Expressionist "
        "movement. In 1914 he built the Glass Pavilion in Cologne, a prismatic dome of coloured glass bearing "
        "sayings by the poet Paul Scheerbart, who dedicated his book Glass Architecture to Taut that year. In the First World War Taut, a pacifist, turned from building "
        "to writing and drawing, and set a utopia of his own against the war. Alpine Architecture, sketched from "
        "1917 and published at Hagen in 1919, is a portfolio of drawings, never an engineering study: its theme "
        "was the union of architecture and nature as a work of peace, with the high peaks of the Alps as the "
        "setting for an architecture of glass and light. It remained on paper. Built at last with the crystal of a far later age, it would be a monument to peace "
        "that a whole continent could see.",
  strategy="Building Bruno Taut's dream of glass in the mountains adds much culture, gold, happiness and Great "
           "Artist points.",
  icon='A mountain peak crowned with a faceted spire of coloured glass catching the sun. Ice white, glass blue and '
       'rose.',
  splash='Snowy alpine peaks at dawn, their summits crowned with great faceted structures of coloured glass and '
         'crystal arches spanning between them, light breaking through them in rainbows across the valleys below.',
  palette='Ice white, pale blue, rose and gold.')

# ------------------------------------------------------------------ Cyberpunk (col 162)
B(key='HZ_BUG_BOUNTY_OFFICE', name='Bug Bounty Office', tech='TECH_CYBERPUNK', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(commerce=c(10, 15, 0, 10)),
  props=[('CRIME', -2)],
  flav=[('ESPIONAGE', 3), ('GOLD', 2)],
  summary='+10 gold, +15 research, +10 espionage, crime -2',
  pedia="A bug bounty pays outsiders to find the flaws in a system before criminals do. Anyone may test the "
        "software within agreed rules, and whoever first reports a genuine weakness is rewarded, so that the "
        "programme works as a security test shared among thousands of hunters, from ethical hackers to the merely "
        "curious. The idea is older than the web: in 1983 the firm Hunter and Ready offered a car to anyone who "
        "found a bug in its VRTX operating system, under the slogan Get a bug if you find a bug. Governments "
        "followed the companies, and in March 2016 the United States announced its first federal bug bounty "
        "programme, Hack the Pentagon. A bug bounty office sets the rules and the rewards, sorts the flood of "
        "reports, confirms the real ones and makes sure they are fixed.",
  strategy="Paying outsiders to find flaws adds gold, research and espionage and cuts crime a little.",
  icon='A large stylised beetle made of circuit lines pinned under a magnifying glass, a gold coin beside it. Green '
       'circuit lines, black and gold.')

B(key='HZ_COMPUTER_EMERGENCY_RESPONSE_TEAM', name='Computer Emergency Response Team', tech='TECH_CYBERPUNK',
  kind='NW', cats=EARTH, adv='ADVISOR_MILITARY',
  eff=dict(commerce=c(10, 25, 0, 10)),
  props=[('CRIME', -3)],
  gp=('UNIT_GREAT_SPY', 2),
  flav=[('ESPIONAGE', 6), ('SCIENCE', 3)],
  summary='+25 research, +10 gold, +10 espionage, crime -3, Great Spy 2; one per nation',
  pedia="In early November 1988 a self-copying program, the Morris worm, spread through the young Internet and "
        "paralysed a good part of it. That same month, at the direction of the Defense Advanced Research Projects "
        "Agency, a Computer Emergency Response Team was set up in Pittsburgh at Carnegie Mellon University, the "
        "first organisation of its kind. It gave its name to a new kind of public service: a team that receives "
        "reports of attacks and weaknesses, warns those at risk, coordinates the repairs and studies the tools of "
        "the attackers. Under its first director, who led it until 2016, it grew from a small incident response "
        "team into a research organisation of more than 200 professionals, and today most nations and large "
        "organisations keep such teams of their own.",
  strategy="A national team that answers computer attacks adds research, gold, espionage and Great Spy points and "
           "cuts crime a little.",
  icon='A dark operations room with a wall of screens showing a red spreading network map, one figure at a desk. '
       'Dark blue, screen red and white.')

# ------------------------------------------------------------------ Super-Greenhouse Gases (col 166)
B(key='HZ_GREENHOUSE_GAS_DESIGN_LAB', name='Greenhouse Gas Design Lab', tech='HZ_SUPER_GREENHOUSE_GASES',
  kind='REG', cats=MARS, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(15, 35, 8)),
  flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+35 research, +15 gold, +8 culture; Mars, needs a Martian colony',
  pedia="One plan to warm Mars is to make its air trap more heat with factory-made gases. Fluorine compounds such "
        "as sulphur hexafluoride and perfluorocarbons are preferred to the chlorine-based ones, which destroy "
        "ozone. One estimate holds that about 170 kilotons a year of the best compounds would keep up a greenhouse "
        "warming of 70 kelvin once the planet had air of Earth-like pressure. Surveys suggest that the fluorine "
        "could be mined on Mars itself. A design laboratory there tests which molecules last longest and warm "
        "most for every tonne released.",
  strategy="Designing the gases that warm Mars adds research, gold and culture to a Martian colony.",
  icon='A glass laboratory dome on red Martian ground with a tall rack of gas bottles and a molecule model above it. '
       'Rust red, glass and pale green.')

# ------------------------------------------------------------------ Solid-State Greenhouse (col 169)
B(key='HZ_SILICA_AEROGEL_WORKS', name='Silica Aerogel Works', tech='HZ_SOLID_STATE_GREENHOUSE', kind='REG',
  cats=MARS, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 15), commerce=c(25, 20), health=1),
  flav=[('PRODUCTION', 4), ('GROWTH', 2)],
  summary='+15 production, +25 gold, +20 research, +1 health; Mars, needs a Martian colony',
  pedia="Aerogel is a solid made almost entirely of gas. Samuel Kistler made the first in 1931, after a bet with "
        "Charles Learned over who could replace the liquid in a jelly with gas without making it shrink. Because "
        "it is mostly trapped gas it hardly conducts heat and stops the air inside it from moving, which makes it "
        "one of the best insulators known. On Mars a layer of silica aerogel two or three centimetres thick could "
        "keep the ground beneath it above the melting point of ice, and an aerogel works would make the tiles by "
        "the hectare from local silica.",
  strategy="Making aerogel tiles from Martian silica adds production, gold, research and a little health.",
  icon='A pale blue translucent block of aerogel held up by tongs above a red Martian kiln, lit from behind. Smoky '
       'blue, rust red and steel.')

B(key='HZ_MARTIAN_EXTENSION_SERVICE', name='Martian Extension Service', tech='HZ_SOLID_STATE_GREENHOUSE',
  kind='NW', cats=MARS, adv='ADVISOR_GROWTH',
  eff=dict(commerce=c(30, 40, 20), yields=y(0, 15), happy=2),
  flav=[('GROWTH', 6), ('SCIENCE', 3)],
  summary='+40 research, +30 gold, +20 culture, +15 production, +2 happiness; Mars, one per nation',
  pedia="In 1914 the Smith-Lever Act set up the cooperative extension services of the United States, tied to "
        "the land-grant universities and meant to carry new knowledge of farming, home economics and public "
        "affairs to the people who could use it. It helped farmers learn new methods through instruction at "
        "home. The first farmers of Mars will need the same link between laboratory and field. A Martian "
        "extension service sends advisers from the research stations to every settlement that grows food, to "
        "teach the care of covered fields, of ground that has never held life and of crops under a strange sun.",
  strategy="Advisers carrying research to Martian growers add research, gold, culture, production and happiness.",
  icon='A small rover with a canopy of green seedlings parked at a Martian greenhouse door, a figure with a tablet '
       'beside it. Rust red, leaf green and white.')

# ------------------------------------------------------------------ Automated Mathematics (col 170)
B(key='HZ_VERIFIED_SOFTWARE_LAB', name='Verified Software Lab', tech='HZ_AUTOMATED_MATHEMATICS', kind='REG',
  cats=EARTH, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(15, 25, 0, 12)),
  flav=[('SCIENCE', 4), ('ESPIONAGE', 2)],
  summary='+25 research, +15 gold, +12 espionage',
  pedia="Testing can show that a program has errors, but never that it has none; a mathematical proof can. In "
        "2006 a group at NICTA in Australia began to design a new microkernel, the small core of an operating "
        "system, called seL4, as the base for highly secure and reliable systems. A formal proof that its code "
        "does exactly what its specification says was completed in 2009, and seL4 is claimed to be the first "
        "general-purpose operating system kernel ever to be verified. A verified software laboratory writes the "
        "most critical programs, those that steer aircraft, run medical devices or keep secret data apart, "
        "together with machine-checked proofs that they behave as intended, and it checks the proofs that others "
        "submit. Its work is slow and expensive, and it is chosen where failure would cost far more.",
  strategy="Writing programs with machine-checked proofs adds research, gold and espionage.",
  icon='A computer chip under a large green tick mark made of lines of formal logic symbols. Black chip, bright '
       'green and white.')

# ------------------------------------------------------------------ Emergency Preservation (col 170)
B(key='HZ_RESUSCITATION_RESEARCH_CENTRE', name='Resuscitation Research Centre', tech='HZ_EMERGENCY_PRESERVATION',
  kind='NW', cats=EARTH, adv='ADVISOR_GROWTH',
  eff=dict(health=4, commerce=c(0, 30), cmod=c(0, 10)),
  gp=('UNIT_DOCTOR', 3),
  flav=[('GROWTH', 5), ('SCIENCE', 4)],
  summary='+4 health, +30 research, +10 percent research, Great Doctor 3; one per nation',
  pedia="Peter Safar, born in Vienna in 1924, did as much as anyone to teach the world to bring back the dying. "
        "His book ABC of Resuscitation of 1957 laid the basis for training people in large numbers in "
        "cardiopulmonary resuscitation. In 1958 he set up the first intensive care unit in the United States, at "
        "Baltimore City Hospital, and from 1961 at the University of Pittsburgh he built the world's first training "
        "programme in intensive care medicine. In 1979 he stepped down as chairman of anaesthesiology to found the "
        "International Resuscitation Research Center, devoted to reviving heart, lungs and brain together, and in "
        "1994 the university renamed it after him. He died in 2003. A national resuscitation research centre "
        "carries such work forward, from better ways to restart the heart to cold that holds the dying until "
        "surgeons can save them.",
  strategy="A national centre for resuscitation research adds health, research and Great Doctor points.",
  icon='A heart outline with a lightning-bolt pulse line running through it, over a pair of hands pressing on a '
       'chest. Red, white and blue.')

# ------------------------------------------------------------------ Soil Genesis (col 170)
B(key='HZ_LICHEN_CRUST_NURSERY', name='Lichen Crust Nursery', tech='HZ_SOIL_GENESIS', kind='REG',
  cats=MARS, adv='ADVISOR_GROWTH',
  eff=dict(yields=y(0, 8), commerce=c(10, 20, 10), health=2),
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+8 production, +20 research, +10 gold, +10 culture, +2 health; Mars, needs a Martian colony',
  pedia="In deserts on Earth the bare ground is held together by a living skin: biological soil crusts of "
        "cyanobacteria, lichens, mosses, algae and fungi. They fix carbon and nitrogen and bind the soil against "
        "the wind, but once broken they can take a long time to recover. Some lichens are hardy enough for space: "
        "Xanthoria elegans survived 18 months outside the International Space Station in an experiment of the "
        "European Space Agency. A lichen crust nursery on Mars raises crusts under cover and spreads them over "
        "prepared ground, the first step from dust to soil.",
  strategy="Raising living crusts for Martian ground adds production, research, gold, culture and health.",
  icon='A shallow tray of orange and grey-green lichen crust under a lamp, set on red Martian dust. Orange, grey-green '
       'and rust red.')

B(key='HZ_MARTIAN_SOIL_SURVEY', name='Martian Soil Survey', tech='HZ_SOIL_GENESIS', kind='NW',
  cats=MARS, adv='ADVISOR_GROWTH',
  eff=dict(commerce=c(30, 50, 20), yields=y(0, 15)),
  gp=('UNIT_SCIENTIST', 2),
  flav=[('SCIENCE', 5), ('GROWTH', 4)],
  summary='+50 research, +30 gold, +20 culture, +15 production, Great Scientist 2; Mars, one per nation',
  pedia="Vasily Dokuchaev, who died in 1903, is called the father of soil science. After field studies of Russian "
        "soils in 1883 he argued that soil is shaped not only by the rock beneath it but also by climate, relief "
        "and the time it has had to form, and he described five factors of soil formation. Soil survey, the "
        "mapping of soil types and their properties across a whole country, grew from such work. A Martian soil "
        "survey maps the ground of a new world the same way, so that settlers know which plains can be turned "
        "into living soil first.",
  strategy="Mapping the soils of Mars adds research, gold, culture, production and Great Scientist points.",
  icon='A Martian plain divided into coloured map patches, a surveyor with a soil auger in the foreground. Rust red, '
       'ochre and blue.')

# ------------------------------------------------------------------ Microbial Electrosynthesis (col 171)
B(key='HZ_ELECTROMETHANOGENESIS_PLANT', name='Electromethanogenesis Plant', tech='HZ_MICROBIAL_ELECTROSYNTHESIS',
  kind='REG', cats=EARTH, adv='ADVISOR_ECONOMY',
  gates=[('bPrereqPower', 1)],
  eff=dict(yields=y(0, 16), commerce=c(15, 8)),
  props=[('AIR_POLLUTION', -5)],
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+16 production, +15 gold, +8 research, air pollution -5; needs power',
  pedia="Electromethanogenesis makes methane, the main part of natural gas, out of electric current and carbon "
        "dioxide, by the direct work of living microbes. Methane-making technologies interested scientists before "
        "2000, but this one became a significant field of research only from 2008, and publications on "
        "methanation rose from 44 to more than 130 between 2008 and 2017. Its promise lies in "
        "storage. Power from sun and wind comes and goes with the weather, and turning it into a gas that is easy "
        "to keep in tanks and pipelines lets it be used when it is needed. An electromethanogenesis plant fills "
        "long halls with reactor tanks fed by the power grid and by the waste carbon dioxide of nearby industry, "
        "and sends its methane into the gas network.",
  strategy="Turning surplus power and carbon dioxide into methane adds production and gold and cleans the air; "
           "needs power.",
  icon='Two round gas storage tanks behind a row of reactor tanks with a lightning symbol, a flame on a burner in '
       'front. Steel grey, blue flame and green.')

# ------------------------------------------------------------------ Relativistic Geodesy (col 171)
B(key='HZ_HEIGHT_DATUM_OFFICE', name='Height Datum Office', tech='HZ_RELATIVISTIC_GEODESY', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(commerce=c(20, 20), health=2),
  props=[('EDUCATION', 4)],
  flav=[('GOLD', 3), ('SCIENCE', 2)],
  summary='+20 gold, +20 research, +2 health, education 4',
  pedia="Every height on a map is measured from an agreed zero. After a flood in 1675, Johannes Hudde, mayor of "
        "Amsterdam, had the water of the IJ measured at high tide every day in 1683 and 1684 and took the average "
        "as the Amsterdam level, setting the sea dikes 9 feet 5 inches, or 2.67 metres, above it. An error in the "
        "level was corrected between 1885 and 1894, giving the Normaal Amsterdams Peil. Prussia used its height in "
        "1879 to define its own zero, other European countries followed in 1955, and today it is marked by a brass "
        "benchmark on a 22-metre pile under the Dam square. A height datum office keeps a nation's zero and its "
        "network of benchmarks, and with clocks precise enough to feel the pull of gravity it can tie distant "
        "coasts and islands to the same level.",
  strategy="Keeping the nation's height zero adds gold, research, education and the health of safe dikes and "
           "drains.",
  icon='A brass benchmark disc set in stone with a water level gauge pole and an atomic clock symbol beside it. '
       'Brass, stone grey and blue.')

# ------------------------------------------------------------------ Synthetic Torpor (col 171)
B(key='HZ_HIBERNATION_RESEARCH_INSTITUTE', name='Hibernation Research Institute', tech='HZ_SYNTHETIC_TORPOR',
  kind='NW', cats=ORBIT, adv='ADVISOR_GROWTH',
  eff=dict(health=4, happy=1, commerce=c(25, 40)),
  gp=('UNIT_DOCTOR', 2),
  flav=[('GROWTH', 5), ('SCIENCE', 4)],
  summary='+4 health, +1 happiness, +40 research, +25 gold, Great Doctor 2; space, one per nation',
  pedia="No primate was known to hibernate until the fat-tailed dwarf lemur of Madagascar was found to sleep "
        "away seven months of the year in tree holes. The word was long kept for deep sleepers such as ground "
        "squirrels; it now takes in bears as well, and is used for any active lowering of the metabolism, "
        "however warm the body stays. A hibernation research institute in space studies such animals and their "
        "chemistry, to learn how a crew might be held in torpor through a long voyage and woken unharmed.",
  strategy="Studying hibernation for long voyages adds health, research, gold, happiness and Great Doctor points.",
  icon='A small furry lemur curled asleep in a round capsule window aboard a space station. Soft brown, white and '
       'night blue.')

# ------------------------------------------------------------------ Waste Transmutation (col 173)
B(key='HZ_ACTINIDE_PARTITIONING_PLANT', name='Actinide Partitioning Plant', tech='HZ_WASTE_TRANSMUTATION',
  kind='REG', cats=EARTH, adv='ADVISOR_ECONOMY',
  gates=[('bPrereqPower', 1)],
  eff=dict(yields=y(0, 15), commerce=c(15, 15)),
  flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  summary='+15 production, +15 gold, +15 research; needs power',
  pedia="Spent nuclear fuel is a mixture: uranium and plutonium that can be used again, fission products, and a "
        "few heavier elements such as americium and curium that stay radioactive for a very long time. "
        "Reprocessing began with PUREX, the first successful solvent extraction of uranium and plutonium, "
        "developed at Oak Ridge National Laboratory in 1949 and still the standard method. Advanced processes go "
        "further. TRUEX, invented at Argonne National Laboratory, adds a second extracting agent to PUREX to take "
        "americium and curium out of the waste, and DIAMEX uses extractants made only of carbon, hydrogen, "
        "nitrogen and oxygen. An actinide partitioning plant does this work by remote control behind thick "
        "shielding, sorting the long-lived elements from the rest so that a transmutation reactor can break them "
        "down.",
  strategy="Separating the long-lived elements of spent fuel adds production, gold and research; needs power.",
  icon='A wall of thick lead-glass windows with remote manipulator arms behind them handling a glowing green vial. '
       'Grey concrete, yellow and green glow.')

# ------------------------------------------------------------------ Spacepunk (col 176)
B(key='HZ_FUSION_PELLET_FACTORY', name='Fusion Pellet Factory', tech='TECH_SPACEPUNK', kind='REG',
  cats=ORBIT, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 25), commerce=c(40, 30), happy=1),
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+25 production, +40 gold, +30 research, +1 happiness; space',
  pedia="From 1973 to 1978 a team of the British Interplanetary Society led by Alan Bond designed Project "
        "Daedalus, an uncrewed probe to Barnard's Star, 5.9 light years away. Its fusion rocket was to fire 250 "
        "pellets of deuterium and helium-3 a second, each ignited by electron beams, reach about 12 percent of the "
        "speed of light and arrive in about 50 years. Helium-3 is scarce on Earth, and the study proposed mining "
        "it from the air of Jupiter with balloon-borne factories over twenty years. A fusion pellet factory makes "
        "such fuel by the billion.",
  strategy="Making fusion fuel pellets in space adds production, gold, research and a little happiness.",
  icon='A conveyor of tiny shining spheres feeding into a ring-shaped chamber, a spark of fusion at its centre. '
       'Silver, violet and white.')

B(key='HZ_PROJECT_DRAGONFLY', name='Project Dragonfly (study)', tech='TECH_SPACEPUNK', kind='WW',
  cats=ORBIT, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(40, 165, 60), happy=3),
  gp=('UNIT_SCIENTIST', 4),
  flav=[('SCIENCE', 8), ('CULTURE', 3)],
  summary='+165 research, +60 culture, +40 gold, +3 happiness, Great Scientist 4; space',
  # reviewer r17-rev4 (decision 12): kept as a World Wonder - the study's winning design became the baseline
  # architecture of Breakthrough Starshot (i4is page), which carries the anchor; the text now says so.
  pedia="Project Dragonfly was a study begun in 2013 by the Initiative for Interstellar Studies, a small British "
        "non-profit body, into tiny interstellar probes driven by a laser sail, a thin film pushed by a beam of "
        "light sent from home. In 2014 and 2015 four student teams designed such missions in a competition, and "
        "the design of the team from the University of California, Santa Barbara, was later chosen as the "
        "baseline system architecture of Breakthrough Starshot, announced in 2016. Building the laser arrays, the "
        "sails and the probes at full scale would be the work of a whole spacefaring civilisation.",
  strategy="Building the first laser-sail starprobes adds much research, culture, gold, happiness and Great "
           "Scientist points.",
  icon='A tiny probe on a vast square silver sail, pushed by a bright beam of light from behind. Silver, white and '
       'deep violet.',
  splash='A great square sail of silver film, kilometres wide, glowing in a beam of laser light that stretches back '
         'to a ring of emitters around a distant blue Earth; a tiny probe hangs at the centre of the sail against the '
         'stars.',
  palette='Silver, white, violet and deep black.')

# ------------------------------------------------------------------ Artificial Lunar Atmosphere (col 177)
B(key='HZ_EXOSPHERE_WATCH_STATION', name='Exosphere Watch Station', tech='HZ_ARTIFICIAL_LUNAR_ATMOSPHERE',
  kind='REG', cats=LUNAR, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(20, 70), yields=y(0, 10)),
  flav=[('SCIENCE', 5)],
  summary='+70 research, +20 gold, +10 production; Moon, needs a lunar base',
  pedia="The Moon has an air too thin to notice: less than ten tonnes of gas around the whole body, at a pressure "
        "of about 0.3 nanopascal. Some of it, such as radon and helium, seeps out of the rock from radioactive "
        "decay; much of the helium, and the neon reported in 2015 from NASA's LADEE probe, comes from the solar "
        "wind. LADEE circled the Moon near its equator from October 2013 to April 2014, studying this thin air "
        "and its dust. An exosphere watch station measures the same air as settlement, every landing and every vent add "
        "to it.",
  strategy="Measuring the Moon's thin air adds research, gold and a little production to a lunar base.",
  icon='A small domed instrument hut on grey lunar ground with a sniffer mast and a faint glowing haze above it. '
       'Grey, white and pale orange.')

B(key='HZ_LUNAR_AIR_COMMISSION', name='Lunar Air Commission', tech='HZ_ARTIFICIAL_LUNAR_ATMOSPHERE', kind='NW',
  cats=LUNAR, adv='ADVISOR_GROWTH',
  eff=dict(commerce=c(30, 40, 20), happy=2),
  flav=[('GROWTH', 4), ('GOLD', 3)],
  summary='+40 research, +30 gold, +20 culture, +2 happiness; Moon, one per nation',
  pedia="In 1974 Richard Vondrak argued in Nature that if far more gas were released on the Moon than nature "
        "supplies, its losses would grow so slow that an atmosphere could last for hundreds of years and more. "
        "The idea has a corollary: every landing, mine and settlement that vents gas adds to the sky of the whole "
        "Moon. A lunar air commission keeps that account, deciding how much each settlement may release, where "
        "the gas should come from and how much must be added to make up for what leaks away to space.",
  strategy="A national body that manages the Moon's new air adds research, gold, culture and happiness.",
  icon='A round council table on the Moon under a dome, a blue haze layer drawn over a lunar globe on the wall. '
       'Grey, soft blue and gold.')

# ------------------------------------------------------------------ Atmospheric Freeze-Out (col 178)
B(key='HZ_DRY_ICE_QUARRY', name='Dry Ice Quarry', tech='HZ_ATMOSPHERIC_FREEZE_OUT', kind='REG',
  cats=VENUS, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 25), commerce=c(45, 20), maint=-5),
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='+25 production, +45 gold, +20 research, -5 percent maintenance; Venus, needs a Venus colony',
  pedia="In 1991 Paul Birch proposed to cool Venus with a great shade between the planet and the Sun until its "
        "carbon dioxide, about ninety times the mass of Earth's air, first condensed and then froze to fall as dry "
        "ice. Every such plan leaves the frozen gas to be removed or stored. A dry ice quarry would cut the frozen "
        "carbon dioxide from the plains of a darkened Venus in blocks, to be buried under insulation or loaded "
        "for export, and the cold plains it opens up become the first building ground of the new world.",
  strategy="Cutting frozen carbon dioxide on a darkened Venus adds production, gold and research and cuts upkeep.",
  icon='Giant white blocks of dry ice cut from a frozen plain by a large saw machine, cold vapour curling off. '
       'White, pale violet and dark grey.')

B(key='HZ_CARBON_ICE_BURIAL_AUTHORITY', name='Carbon Ice Burial Authority', tech='HZ_ATMOSPHERIC_FREEZE_OUT',
  kind='NW', cats=VENUS, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 30), commerce=c(40, 20)),
  flav=[('PRODUCTION', 5), ('GROWTH', 3)],
  summary='+30 production, +40 gold, +20 research; Venus, one per nation',
  pedia="Freezing the air of Venus would leave plains of dry ice that must never thaw again. Paul Birch proposed "
        "burying the frozen gas under insulation to keep it there. Others look to the rock itself: models by Mark "
        "Bullock and David Grinspoon suggest that calcium and magnesium oxides at the surface could take up "
        "carbon dioxide and lock it into minerals. A carbon ice burial authority plans where the frozen gas is "
        "laid, sealed and watched for centuries, the largest store ever kept by a people.",
  strategy="Burying the frozen air of Venus for good adds production, gold and research.",
  icon='A vast white plain being covered by a dark insulating blanket rolled out by machines, survey flags in rows. '
       'White, charcoal and orange flags.')

# ------------------------------------------------------------------ Off-World Heritage (col 178)
B(key='HZ_SPACECRAFT_CONSERVATION_WORKSHOP', name='Spacecraft Conservation Workshop',
  tech='HZ_OFF_WORLD_HERITAGE', kind='REG', cats=ORBIT, adv='ADVISOR_CULTURE',
  eff=dict(commerce=c(20, 20, 50), yields=y(0, 5), happy=2),
  flav=[('CULTURE', 5), ('SCIENCE', 1)],
  summary='+50 culture, +20 gold, +20 research, +5 production, +2 happiness; space',
  pedia="The Smithsonian keeps its largest aircraft and spacecraft at the Steven F. Udvar-Hazy Center by Dulles "
        "Airport in Virginia, opened in 2003, where the Space Shuttle Discovery stands. In 2010 the museum's "
        "restoration and conservation shops moved there into a new wing, with windows through which visitors can "
        "watch the work. A spacecraft conservation workshop in orbit would do the same for the craft of the first "
        "space age, cleaning, stabilising and recording old satellites and rocket stages brought in from their "
        "orbits, and showing them where they once flew.",
  strategy="Restoring the old spacecraft of the first space age adds culture, gold, research and happiness.",
  icon='An old box-shaped satellite with folded solar panels held in a ring of soft-lit work arms inside a hangar. '
       'Gold foil, white and warm light.')

# ------------------------------------------------------------------ Low-Energy Transfers (col 179)
B(key='HZ_SLOW_CARGO_TERMINAL', name='Slow Cargo Terminal', tech='HZ_LOW_ENERGY_TRANSFERS', kind='REG',
  cats=ORBIT, adv='ADVISOR_ECONOMY',
  eff=dict(yields=y(0, 22), commerce=c(70, 10)),
  flav=[('GOLD', 5), ('PRODUCTION', 2)],
  summary='+22 production, +70 gold, +10 research; space',
  pedia="The fastest way between two orbits is rarely the cheapest. After the radio of its small lunar orbiter "
        "failed, the Japanese probe Hiten was sent on a route worked out by Edward Belbruno and James Miller of "
        "the Jet Propulsion Laboratory, and on 2 October 1991 it was captured into lunar orbit with almost no "
        "braking, after five months instead of three days. In 2022 the CAPSTONE satellite took about "
        "four months to reach the Moon on such a path, carrying 10 to 15 percent more mass. A slow cargo "
        "terminal ships bulk freight the patient way.",
  strategy="Shipping bulk freight on slow, cheap orbits adds much gold and production.",
  icon='A long train of plain cargo pods drifting away from a docking ring along a curved dotted path. Grey, '
       'orange and dark blue.')

# ------------------------------------------------------------------ Rolling Stewardship (col 179)
B(key='HZ_NUCLEAR_WASTE_FUND_OFFICE', name='Nuclear Waste Fund Office', tech='HZ_ROLLING_STEWARDSHIP', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(commerce=c(50, 20), health=2, maint=-10),
  flav=[('GOLD', 5), ('GROWTH', 1)],
  summary='+50 gold, +20 research, +2 health, -10 percent maintenance',
  pedia="Some nuclear waste stays radioactive for more than a million years, far longer than any government has "
        "lasted. The Nuclear Waste Policy Act passed in the United States in 1982 tried to make the present pay "
        "for that future. It created a Nuclear Waste Fund, filled by a fee on the electric utilities of one mill, a "
        "tenth of a cent, for every kilowatt-hour of nuclear electricity they generated, to pay for building and "
        "running a permanent repository; for years the fund took in about 750 million dollars a year. In late "
        "2013 a federal court ordered the collection stopped until there was a place to take the waste. A nuclear "
        "waste fund office collects such fees, invests them and pays for the care of the waste, generation after "
        "generation.",
  strategy="Saving today for the care of nuclear waste far into the future adds gold, research and health and "
           "cuts upkeep.",
  icon='A heavy steel strongbox with a radiation trefoil on the lid, a stack of coins beside it. Steel grey, yellow '
       'and gold.')

# ------------------------------------------------------------------ Lunar Biorepository (col 181)
B(key='HZ_COLD_TRAP_STATION', name='Cold Trap Station', tech='HZ_LUNAR_BIOREPOSITORY', kind='REG',
  cats=LUNAR, adv='ADVISOR_SCIENCE',
  eff=dict(yields=y(0, 25), commerce=c(30, 50)),
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+25 production, +50 research, +30 gold; Moon, needs a lunar base',
  pedia="Near the lunar poles there are crater floors the Sun never reaches. In 2009 NASA's Lunar Reconnaissance "
        "Orbiter found that Hermite crater, near the north pole, was the coldest place yet measured in the solar "
        "system, at 26 kelvin. A study of 2016 suggested that about two thirds of the shadowed floor of its "
        "neighbour Hermite A holds some ice, though a study of 2018 doubted the method. A cold trap station maps and guards such places, keeps them in "
        "shadow, cuts their ice and supplies the cold that a lunar store of seeds and cells needs, at no cost in "
        "power.",
  strategy="Working the Moon's coldest craters adds production, research and gold to a lunar base.",
  icon='A dark crater rim with a lit station on its edge, a cable running down into black shadow sparkling with '
       'frost. Black, frost white and orange lights.')

# ------------------------------------------------------------------ Engineered Radioresistance (col 183)
B(key='HZ_RADIOPROTECTANT_PHARMACY', name='Radioprotectant Pharmacy', tech='HZ_ENGINEERED_RADIORESISTANCE',
  kind='REG', cats=ORBIT, adv='ADVISOR_GROWTH',
  # reviewer r17-rev4: was health 4, happiness 1, Doctor slot + commerce = the live Radioresistance Clinic of the
  # same technology with more commerce; now a drug works (it "stocks and makes the drugs"), production for 4.5.
  eff=dict(health=3, yields=y(0, 14), commerce=c(30, 30)),
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='+3 health, +14 production, +30 gold, +30 research; space',
  pedia="Amifostine is a drug that helps shield healthy tissue from radiation and from some cancer drugs. It is given with "
        "radiotherapy and some chemotherapy: it protects the kidneys from the cancer drug cisplatin, and it spares "
        "the salivary glands of patients treated for cancers of the head and neck. No drug yet protects a person "
        "from the long dose of a voyage between the planets. A radioprotectant pharmacy in space stocks and makes "
        "the drugs that may one day do so, for crews about to cross the radiation belts or caught in a solar "
        "storm.",
  strategy="Making and stocking drugs against radiation adds health, production, gold and research.",
  icon='A small pill press stamping white tablets marked with a shield, a radiation trefoil on its hopper, behind a '
       'round station window. White, yellow and blue.')

# ------------------------------------------------------------------ Pulsar Timescale (col 183)
B(key='HZ_PULSAR_CLOCK_TOWER', name='Pulsar Clock Tower', tech='HZ_PULSAR_TIMESCALE', kind='REG',
  cats=EARTH, adv='ADVISOR_CULTURE',
  eff=dict(commerce=c(20, 40, 30), happy=2),
  props=[('EDUCATION', 6)],
  flav=[('CULTURE', 4), ('SCIENCE', 3)],
  summary='+40 research, +30 culture, +20 gold, +2 happiness, education 6',
  pedia="Pulsars, the spinning remains of dead stars, send out radio pulses steadier than many clocks. In 2011 a "
        "pulsar clock was built in St. Catherine's Church in Gdansk, Poland, by a team brought together by the "
        "Gdansk Museum, with a radio antenna on the bell tower beside a radio telescope. It began to count on the "
        "400th birthday of the astronomer Johannes Hevelius, who had worked in the city, and on 5 October 2011 a "
        "repeater of it was installed in the European Parliament in Brussels. Its first goal is to test and if "
        "possible surpass the accuracy of atomic clocks; another is a timescale built on pulsars. A pulsar clock "
        "tower puts the time of the stars on a city's oldest tower for everyone to read.",
  strategy="Showing pulsar time on a city tower adds research, culture, gold, happiness and education.",
  icon='A brick church tower with a large clock face and a small radio dish on its top, star pulses drawn as rings. '
       'Red brick, gold and night blue.')

# ------------------------------------------------------------------ Deep-Space Parallax (col 184)
B(key='HZ_ASTROMETRIC_CATALOGUE_OFFICE', name='Astrometric Catalogue Office', tech='HZ_DEEP_SPACE_PARALLAX',
  kind='REG', cats=ORBIT, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(10, 70, 10)),
  gp=('UNIT_SCIENTIST', 2),
  flav=[('SCIENCE', 5)],
  summary='+70 research, +10 gold, +10 culture, Great Scientist 2; space',
  pedia="Hipparcos, which flew from 1989 to 1993, was the first space mission devoted to astrometry, the "
        "measuring of the positions and distances of stars; its catalogue of more than 118,200 stars, published "
        "in 1997, gave their places to about a thousandth of a second of arc. Its successor Gaia, launched on 19 "
        "December 2013 and switched off on 27 March 2025, gathered the data for a three-dimensional map of about a billion "
        "objects. An astrometric catalogue office keeps and extends such catalogues, the reference by which "
        "ships and probes find their way.",
  strategy="Keeping the star catalogues adds much research, gold, culture and Great Scientist points.",
  icon='A star chart with fine crosshairs over a few stars and parallax arcs, a thick bound catalogue below. Navy '
       'blue, white and gold.')

# ------------------------------------------------------------------ Red Dwarf Habitability (col 184)
B(key='HZ_STELLAR_FLARE_WATCH', name='Stellar Flare Watch', tech='HZ_RED_DWARF_HABITABILITY', kind='REG',
  cats=ORBIT, adv='ADVISOR_SCIENCE',
  eff=dict(commerce=c(20, 60), health=2, happy=1),
  gp=('UNIT_SCIENTIST', 1),
  flav=[('SCIENCE', 5)],
  summary='+60 research, +20 gold, +2 health, +1 happiness, Great Scientist 1; space',
  pedia="Proxima Centauri, the nearest star to the Sun, is a red dwarf and a flare star. Magnetic outbursts raise "
        "its brightness, sometimes for as little as ten seconds, and the flares can reach 27 million kelvin; on "
        "6 May 2019 it gave off the brightest flare yet detected from it. Its planet Proxima b, confirmed in "
        "2016, lies where water could be liquid, but such flares could wear away its air. Wide-field camera "
        "arrays such as Evryscope, set up in Chile in 2015, watch the whole sky at once. A stellar flare watch "
        "keeps guard over red dwarfs to judge which of their worlds could be lived on.",
  strategy="Watching red dwarf flares adds research, gold, health, happiness and Great Scientist points.",
  icon='A small red star throwing out a bright white flare arc, a lone planet nearby with a thin glowing rim. Deep '
       'red, white and black.')

# ------------------------------------------------------------------ Wait Calculation (col 184)
B(key='HZ_LONG_TERM_TRUST_OFFICE', name='Long-Term Trust Office', tech='HZ_WAIT_CALCULATION', kind='REG',
  cats=EARTH, adv='ADVISOR_ECONOMY',
  eff=dict(commerce=c(70, 25, 25), maint=-5, happy=1),
  flav=[('GOLD', 6)],
  summary='+70 gold, +25 research, +25 culture, +1 happiness, -5 percent maintenance',
  pedia="In a codicil to his will dated 1789, Benjamin Franklin left 1,000 pounds to Boston, the city of his "
        "birth, under a plan that was to run for two hundred years. For the first hundred years the money was to "
        "be lent to young workmen; then about three quarters of it would go to public works and the rest would be "
        "lent out again. When the first century had passed, Boston used its share to found a technical school, "
        "opened in 1908 and teaching still as the Benjamin Franklin Cummings Institute of Technology. A long-term "
        "trust office manages funds of this kind, set up to serve people who will be born long after their "
        "founders have died, and it is the patient investor of a people that plans its journeys over "
        "centuries.",
  strategy="Managing funds meant to last for centuries adds much gold, research, culture and a little happiness and "
           "cuts upkeep.",
  icon='A rolled parchment will with a red wax seal, a young oak sapling growing out of a small heap of gold coins '
       'beside it. Parchment cream, oak green and gold.')


# ------------------------------------------------------------------ National Wonder splashes (decision 16, reviewer r17-rev4)
# Every wonder of round 17 carries a MovieDefineTag and a splash row; one line each, what the place looks like.
NW_SPLASH = {
    'HZ_NANOTECHNOLOGY_INITIATIVE_OFFICE': (
        'A pale stone government building in a capital city at dusk, a towering hexagonal carbon lattice sculpture in '
        'its forecourt; through tall lit windows, officials around a table spread with plans and microscope images of '
        'atoms.', 'Pale stone, graphite black, dusk blue and warm window gold.'),
    'HZ_BIOLOGICAL_PARTS_REGISTRY': (
        'A long white laboratory hall lined floor to ceiling with numbered freezer drawers, a student in a lab coat '
        'drawing out a rack of brightly coloured sample tubes in a cloud of frost, benches of pipettes behind.',
        'Frost white, steel grey and bright primary colours.'),
    'HZ_COMPUTER_EMERGENCY_RESPONSE_TEAM': (
        'A dim operations room at night, a curved wall of screens showing a network map with red spreading alerts, '
        'analysts at rows of desks lit by their monitors, a campus tower visible through the dark window.',
        'Dark blue, screen red, white and amber.'),
    'HZ_MARTIAN_EXTENSION_SERVICE': (
        'A rover with a canopy of green seedlings crossing a rust-red plain towards a cluster of half-buried '
        'greenhouse domes glowing green, an adviser in a pressure suit walking beside it with a tablet.',
        'Rust red, butterscotch sky, leaf green and white.'),
    'HZ_RESUSCITATION_RESEARCH_CENTRE': (
        'A bright research hospital ward with an intensive care bed ringed by monitors and a mechanical chest '
        'compression device, doctors in scrubs studying a flat green trace turning into a beating pulse.',
        'Clinical white, pulse green, red and steel.'),
    'HZ_MARTIAN_SOIL_SURVEY': (
        'A wide Martian plain under a pale sky, marked out in rows of survey flags, surveyors in pressure suits '
        'drilling soil cores beside a rover, a colour-banded soil map glowing on a portable screen.',
        'Rust red, ochre, flag orange and pale blue.'),
    'HZ_HIBERNATION_RESEARCH_INSTITUTE': (
        'A quiet curved module of a space station, rows of round warm-lit capsules where small furry animals sleep '
        'curled up, a scientist floating beside them reading their slow heartbeats, the night side of Earth in the '
        'window.', 'Soft brown, warm amber, white and night blue.'),
    'HZ_LUNAR_AIR_COMMISSION': (
        'A domed council chamber on the Moon, delegates around a round table, a great wall display of the lunar globe '
        'wrapped in a thin blue haze; through the dome the grey surface with distant settlements venting faint '
        'plumes.', 'Lunar grey, soft blue, gold and black sky.'),
    'HZ_CARBON_ICE_BURIAL_AUTHORITY': (
        'A vast white plain of frozen carbon dioxide under a dark sky, huge machines unrolling a charcoal insulating '
        'blanket across it in long strips, rows of orange survey flags marking the sealed fields to the horizon.',
        'Frost white, charcoal, orange flags and dark violet sky.'),
}
for _e in SPEC:
    if _e['kind'] == 'NW':
        _e['splash'], _e['palette'] = NW_SPLASH[_e['key']]
assert len(NW_SPLASH) == sum(1 for _e in SPEC if _e['kind'] == 'NW')


# ====================================================================================== WRITE
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def price(e):
    p = C.price(e['kind'], e['tech'])
    if p is None:
        raise KeyError('no price for %s' % e['tech'])
    return int(p)


def tl(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def vec(tag, child, vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return ['\t\t\t<%s>' % tag] + [tl(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]


def building_xml(e):
    t = 'BUILDING_' + e['key']
    kind, cats = e['kind'], e['cats']
    space = 'MAPCATEGORY_EARTH' not in cats
    S = []

    def one(tag, val):
        S.append((tag, [tl(3, tag, val)]))

    if kind == 'WW':
        one('iMaxGlobalInstances', 1)
    if kind == 'NW':
        one('iMaxPlayerInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tl(4, 'MapCategoryType', x) for x in cats]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', e['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    if kind in ('WW', 'NW'):  # decision 16: every wonder
        one('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', e['tech'])
    for tag, v in e['gates']:
        one(tag, v)
    core = [CORE[x] for x in cats if x in CORE]
    if core:
        S.append(('PrereqInCityBuildings', ['\t\t\t<PrereqInCityBuildings>'] + [tl(4, 'BuildingType', b) for b in core]
                  + ['\t\t\t</PrereqInCityBuildings>']))
    one('iCost', price(e))
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1), 'WW': (2, 0, 1, 2)}[kind]
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     sizes):
        one(nm, v)
    one('iHurryCostModifier', 10000 if space else 100)
    f = e['eff']
    if e['gp']:
        one('GreatPeopleUnitType', e['gp'][0])
        one('iGreatPeopleRateChange', e['gp'][1])
    if f.get('yields'):
        assert not (space and f['yields'][0]), e['key'] + ': food in space'
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', f['yields'])))
    if f.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', f['commerce'])))
        if kind == 'WW' and f['commerce'][2] > 0 and not space:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if f.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', f['cmod'])))
    if f.get('health'):
        one('iHealth', f['health'])
    if f.get('happy'):
        one('iHappiness', f['happy'])
    if f.get('maint'):
        one('iMaintenanceModifier', f['maint'])
    if e['specs']:
        L = ['\t\t\t<SpecialistCounts>']
        for s, n in e['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tl(5, 'SpecialistType', s), tl(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        S.append(('SpecialistCounts', L + ['\t\t\t</SpecialistCounts>']))
    one('iAsset', {'REG': 4, 'NW': 10, 'WW': 20 if space else 10}[kind])
    L = ['\t\t\t<Flavors>']
    for fl, n in e['flav']:
        L += ['\t\t\t\t<Flavor>', tl(5, 'FlavorType', 'FLAVOR_' + fl), tl(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    if kind == 'WW':
        one('iConquestProb', 100)
        one('bNukeImmune', 1)
    elif kind == 'NW':
        one('bNeverCapture', 1)
        one('iConquestProb', 0)
    else:
        one('iConquestProb', 66 if space else 75)
    if e['props']:
        assert not space, e['key'] + ': property in space does nothing'
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in e['props']:
            L += ['\t\t\t\t<PropertySource>', tl(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tl(5, 'PropertyType', 'PROPERTY_' + p), tl(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    ORDER = WR.schema_order()
    tags = [s[0] for s in S]
    missing = [g for g in tags if g not in ORDER]
    assert not missing, (e['key'], missing)
    assert len(tags) == len(set(tags)), (e['key'], tags)
    S.sort(key=lambda s: ORDER.index(s[0]))
    L = ['\t\t<BuildingInfo>', tl(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def words(s):
    return len(s.split())


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')


def main():
    bad = []
    keys = set()
    for e in SPEC:
        assert e['key'] not in keys, e['key']
        keys.add(e['key'])
        assert ':' not in e['name'], e['name']
        e['tech'] = T(e['tech'])
        space = 'MAPCATEGORY_EARTH' not in e['cats']
        lo, hi = (60, 110) if space else (90, 160)
        n = words(e['pedia'])
        if not lo <= n <= hi:
            bad.append('%s pedia %d words (window %d-%d)' % (e['key'], n, lo, hi))
        for s in (e['name'], e['pedia'], e['strategy'], e['icon'], e.get('splash') or '', e.get('palette') or ''):
            esc(s)
        if e['kind'] in ('WW', 'NW'):
            assert e['splash'] and e.get('palette'), e['key']
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch FS (round 17 "Mosaic"; Nanotech, Transhuman and Stellar eras): %d buildings; '
           'generated by content/r17/staging/FS/_work/gen_fs.py -->' % len(SPEC),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    write(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_FS_CIV4BuildingInfos.xml'), xml)

    art = ['<?xml version="1.0"?>',
           '<!-- Horizons module, batch FS (round 17): buttons of the %d buildings (request table _work/art_FS.tsv). '
           'Generated by _work/gen_fs.py. -->' % len(SPEC),
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<BuildingArtInfos>']
    for e in SPEC:
        t = 'BUILDING_' + e['key']
        art += ['\t\t<BuildingArtInfo>', tl(3, 'Type', 'ART_DEF_' + t), '\t\t\t<LSystem/>', tl(3, 'bAnimated', 0),
                tl(3, 'fScale', 0), tl(3, 'fInterfaceScale', 0), '\t\t\t<NIF/>', '\t\t\t<KFM/>',
                tl(3, 'Button', 'Art/Interface/Buttons/Horizons/hz_%s.dds' % e['key'][3:].lower()),
                '\t\t</BuildingArtInfo>']
    art += ['\t</BuildingArtInfos>', '</Civ4ArtDefines>']
    write(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_FS_CIV4ArtDefines_Building.xml'), art)

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        for tag, v in ((k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])):
            txt += ['\t<TEXT>', tl(2, 'Tag', tag), tl(2, 'English', esc(v)), '\t</TEXT>']
    txt += ['</Civ4GameText>']
    write(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FS_CIV4GameText.xml'), txt)

    rows = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][3:].lower()
        rows.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 '
                               'px; no text.')))
        if e['kind'] in ('WW', 'NW'):
            rows.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' ' + e['palette'] + ' ' +
                                   {'WW': 'World', 'NW': 'National'}[e['kind']] +
                                   ' Wonder splash; no readable text.')))
    write(os.path.join(HERE, 'art_FS.tsv'), rows)

    kinds = {}
    for e in SPEC:
        kinds[e['kind']] = kinds.get(e['kind'], 0) + 1
    print('written: %d buildings %s, %d art rows' % (len(SPEC), kinds, len(rows) - 1))
    for e in SPEC:
        print('  %-38s %-3s %-30s %6d  %s' % (e['key'], e['kind'], e['tech'][5:], price(e), e['summary']))
    for b in bad:
        print('TEXT:', b)


if __name__ == '__main__':
    main()
