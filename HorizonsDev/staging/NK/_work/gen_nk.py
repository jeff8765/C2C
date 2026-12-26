# -*- coding: ascii -*-
"""Generator for round-14 batch NK, the thread "the Clockwork Ark" (things built to last) - r14-th8, 2026-12-05.

    python gen_nk.py

ONE table (below) holds every name, number and text of the batch; emit_r14t.py (identical copy in NF NH NK) writes
the XML, the texts, techs_NK.tsv and _work\\art_NK.tsv and runs the batch's own checks. Prices come from
content\\r14\\tools\\cost_r14.py at every run. Edit here and re-run; never hand-edit the generated files. Notes and
sources: _work\\notes_NK.md.
"""
import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, domain_prod, EARTH, EVERYWHERE  # noqa: E402

BATCH = 'NK'
TITLE = 'the Clockwork Ark'
REL, PDM, SHM, DTE = ('TECH_HZ_RELIABILITY_ENGINEERING', 'TECH_HZ_PREDICTIVE_MAINTENANCE',
                      'TECH_HZ_SELF_HEALING_MATERIALS', 'TECH_HZ_DEEP_TIME_ENGINEERING')
ORDER = [REL, PDM, SHM, DTE]
ABSENT = {}
SCI, ENGR, ART = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST'
ENGS = 'SPECIALIST_ENGINEER'

# ====================================================================================== technologies
TECHS = {}
TECHS[REL] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3', eff='',
    qsrc='Richard P. Feynman, "Personal Observations on Reliability of Shuttle", Appendix F of the Report of the '
         'Presidential Commission on the Space Shuttle Challenger Accident (6 June 1986), closing sentence; verbatim '
         'from the report text at nasa.gov/history/rogersrep/v2appf.htm (checked by the reviewer 2026-12-06)',
    pedia="The electronics of the Second World War failed constantly. Radar sets and radios were full of vacuum "
          "tubes, and a large share of the equipment sent to the field was broken before it could be used. In 1950 "
          "the United States Department of Defense formed the Advisory Group on the Reliability of Electronic "
          "Equipment, AGREE, whose report of June 1957 recommended three ways of working: improve the reliability "
          "of components, set quality and reliability requirements for suppliers, and collect data from the field "
          "and find the root causes of failures. Reliability became a branch of engineering with its own "
          "mathematics. Engineers learned that failures follow a bathtub curve, many early, few in the middle of "
          "life and more again as parts wear out, and that a part run below its rated limits lasts far longer. In "
          "the 1960s testing of components and whole systems became routine, and military standards made "
          "reliability a figure written into contracts. Reliability Engineering here teaches a civilization to "
          "build machines that do not need a mechanic.",
    quote='"For a successful technology, reality must take precedence over public relations, for nature cannot be '
          'fooled." - Richard Feynman, 1986',
    strat="Reliability Engineering brings the Life Test Laboratory, the Failure Analysis Laboratory, the "
          "Environmental Test Chamber, the Standards and Derating Office and the Oxford Electric Bell.",
    icon='A bathtub-shaped curve drawn on graph paper over a single glowing vacuum tube. Graph-paper blue, amber and '
         'black.')
TECHS[PDM] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_GOLD:2;FLAVOR_SCIENCE:2', eff='',
    qsrc='Richard P. Feynman, "Personal Observations on Reliability of Shuttle", Appendix F of the Report of the '
         'Presidential Commission on the Space Shuttle Challenger Accident (6 June 1986); verbatim from the report '
         'text at nasa.gov/history/rogersrep/v2appf.htm (checked by the reviewer 2026-12-06)',
    pedia="For most of the twentieth century machines were serviced by the calendar: a bearing was changed after so "
          "many hours whether it was worn or not, and a machine that failed early simply broke. Predictive "
          "maintenance measures instead. Sensors listen to the vibration of bearings, warm patches are found with "
          "infrared cameras, oil is analysed for metal from wearing parts, and the readings are compared with how "
          "the machine behaved when it was new. From the measurements engineers estimate the remaining useful life "
          "of a part and change it at the cheapest moment before it fails. The discipline that links the study of "
          "failure mechanisms to the life of a whole system is called prognostics and health management, and "
          "machine learning is now used to forecast the future state of equipment from its data. The same skills "
          "matter most where no mechanic can go, in probes that must run for decades far from Earth. Predictive "
          "Maintenance here makes every machine report on its own health.",
    quote='"But erosion and blow-by are not what the design expected. They are warnings that something is wrong." - '
          'Richard Feynman, 1986',
    strat="Predictive Maintenance brings the Prognostics Centre, the Sensor Retrofit Works and the Future Library.",
    icon='A gear wheel with a small sensor clipped to it, a jagged vibration trace rising above. Steel, green trace '
         'and black.')
TECHS[SHM] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:3', eff='',
    qsrc='S. R. White, N. R. Sottos, P. H. Geubelle, J. S. Moore, M. R. Kessler, S. R. Sriram, E. N. Brown, S. '
         'Viswanathan, "Autonomic healing of polymer composites", Nature 409 (February 2001), 794-797 - abstract '
         '(Europe PMC, PMID 11236987, doi 10.1038/35057232, fetched 2026-12-05)',
    pedia="Cracks that form deep inside a plastic part are hard to find and almost impossible to repair. In February "
          "2001 a team at the University of Illinois described in Nature a composite that heals itself: tiny "
          "capsules of a liquid healing agent were mixed into the plastic together with a catalyst, so that a "
          "spreading crack broke the capsules, the liquid flowed into the gap and hardened on meeting the catalyst, "
          "bonding the faces of the crack. In their tests the material recovered as much as seventy-five percent of "
          "its toughness. Later work fed the healing agent through networks of fine channels, like blood vessels, "
          "so that the same place could heal more than once. Engineers have also put dormant bacterial spores and "
          "their food into concrete, so that water seeping into a crack wakes them and they seal it with limestone, "
          "and found that Roman concrete owes part of its long life to a slow chemistry of its own. Self-Healing "
          "Materials here makes such mending routine in bridges, hulls and machines.",
    quote='"Here we report a structural polymeric material with the ability to autonomically heal cracks." - '
          'Nature, 2001',
    strat="Self-Healing Materials brings the Self-Healing Materials Works, the Bridge Hospital and the Institute of "
          "Reliability, the thread's crowning institution.",
    icon='A magnified slice of plastic in which a row of tiny round capsules has burst along a hairline crack, amber '
         'liquid flowing out. Amber, white and grey.')
TECHS[DTE] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:4;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:2', eff='',
    qsrc='Jimmy Carter, "Voyager Spacecraft Statement by the President", 29 July 1977, the message carried on the '
         'Voyager records; verbatim from The American Presidency Project, presidency.ucsb.edu (checked by the reviewer '
         '2026-12-06; replaces a second-hand quote of a living person, DECISIONS_R14 19 and 20)',
    pedia="Few machines are designed to work for more than a human lifetime. In 1989 an American computer scientist "
          "proposed a mechanical clock that would keep time for ten thousand years, a span he chose as just "
          "within the limits of plausibility, and its first prototype began to run on the last day of 1999. The "
          "principles written for it describe how to build for deep time: the clock must stay accurate for ten "
          "thousand years and hold no precious parts worth looting; later generations must be able to keep it "
          "working with nothing more advanced than Bronze Age tools; it must be understandable without being taken "
          "apart; it must be possible to improve it; and small prototypes must be tested before the large one is "
          "built. Space engineers face the same problem: a probe to the edge of the solar system studied for NASA "
          "was designed to work for more than fifty years. Deep-Time Engineering here is a sober extrapolation of "
          "both: machines, archives and habitats built to outlast the empires that made them.",
    quote='"We are attempting to survive our time so we may live into yours." - Jimmy Carter, message carried by the '
          'Voyager spacecraft, 1977',
    strat="Deep-Time Engineering brings the Millennial Workshop and the Long-Life Foundry.",
    icon='A small long-lived space probe with a wide dish antenna drifting far beyond a faint Sun, a gold disc fixed '
         'to its side. Gold, white and deep black.')

# ====================================================================================== buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


LTL, FAL, ETC, SDO, PGC, SRW, SHW, BRH, MWS, LLF = (
    'BUILDING_HZ_LIFE_TEST_LABORATORY', 'BUILDING_HZ_FAILURE_ANALYSIS_LABORATORY',
    'BUILDING_HZ_ENVIRONMENTAL_TEST_CHAMBER', 'BUILDING_HZ_STANDARDS_AND_DERATING_OFFICE',
    'BUILDING_HZ_PROGNOSTICS_CENTRE', 'BUILDING_HZ_SENSOR_RETROFIT_WORKS', 'BUILDING_HZ_SELF_HEALING_MATERIALS_WORKS',
    'BUILDING_HZ_BRIDGE_HOSPITAL', 'BUILDING_HZ_MILLENNIAL_WORKSHOP', 'BUILDING_HZ_LONG_LIFE_FOUNDRY')

# ------------------------------------------------------------------ Reliability Engineering (Atomic)
B(key='HZ_LIFE_TEST_LABORATORY', kind='REG', name='Life Test Laboratory', tech=REL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), replaced_by=PGC, gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 2)), ('iMaintenanceModifier', -5)],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+2 production, -5 percent maintenance; needs power; replaced by the Prognostics Centre',
  pedia="A life test laboratory runs things until they fail. Racks of identical parts, resistors, relays, valves or "
        "lamps, are switched on and left running, often hotter or harder than in normal service, and every failure "
        "is logged with the hour at which it happened. From hundreds of such records engineers draw the curve of "
        "failures over time, early failures from faulty manufacture, a long quiet middle and a rising tail as parts "
        "wear out, and estimate how long a part will last in the field. The results decide which supplier is "
        "chosen, how often a part must be replaced and how much spare stock a city must keep, and they show "
        "designers which parts to change first.",
  strategy="Racks of parts run until they fail add production and cut maintenance in a powered city. The "
           "Prognostics Centre replaces it.",
  icon='Long racks of small glowing lamps and relays, a few dark ones marked with red tags. Grey, amber and red.',
  splash=None)

B(key='HZ_FAILURE_ANALYSIS_LABORATORY', kind='REG', name='Failure Analysis Laboratory', tech=REL,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 3)), ('iHealth', 1)],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4), ('PRODUCTION', 1)],
  summary='+3 research, +1 health, education 2',
  pedia="A failure analysis laboratory explains every broken part. Investigators gather the pieces, photograph them, "
        "examine the fracture surfaces under microscopes and test the material, and work back from the evidence to "
        "the root cause: a flaw in the metal, a mistake in the design, a careless repair or a load nobody "
        "foresaw. The work saves lives. When the Silver Bridge over the Ohio River collapsed in rush-hour traffic "
        "on 15 December 1967, killing forty-six people, investigators traced the disaster to the failure of a "
        "single eyebar in one of its suspension chains, and noted that with three or more bars to a link the "
        "failure of one would not have brought down the bridge. Each report ends in a rule, and the rules make the "
        "next machine safer.",
  strategy="A laboratory that explains every broken part adds research and a little health. Two of them are needed "
           "for the Institute of Reliability, and the Oxford Electric Bell needs one in its city.",
  icon='A magnifying glass over a snapped steel bar, its jagged fracture face catching the light. Steel, black and '
       'white.',
  splash=None)

B(key='HZ_ENVIRONMENTAL_TEST_CHAMBER', kind='REG', name='Environmental Test Chamber', tech=REL,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 2)), ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 10)]))],
  props=[], flav=[('PRODUCTION', 3), ('MILITARY', 2), ('SCIENCE', 2)],
  summary='+2 research, +10 percent production of air units; needs power',
  pedia="An environmental test chamber puts a machine through the worst it will meet before it meets it. Chambers "
        "heat and freeze, wet and dry, shake on vibration tables and pound with noise, and the largest pump out "
        "their air and shine artificial sunlight on a spacecraft to imitate the cold and glare of space. A thermal "
        "vacuum chamber of this kind tests whole satellites and their parts under a simulated space environment, "
        "and NASA's chambers at the Johnson Space Center are among the best known. Aircraft radios, engine "
        "controls and satellite instruments are tested in chambers long before flight, and a fault found in the "
        "chamber costs a fraction of one found in the air. A city with such chambers builds its aircraft faster "
        "and with fewer surprises.",
  strategy="Heat, cold, vibration and vacuum on demand add research and speed the building of aircraft in a "
           "powered city.",
  icon='A round steel chamber with its heavy door open, a small satellite on a stand inside. Steel, white frost and '
       'gold foil.',
  splash=None)

B(key='HZ_STANDARDS_AND_DERATING_OFFICE', kind='REG', name='Standards and Derating Office', tech=REL,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(1)), ('iMaintenanceModifier', -10)],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+1 gold, -10 percent maintenance',
  pedia="Derating means running a part below its rated limits to make it last. A transistor rated for a certain "
        "power at room temperature is given less as it grows warmer, a capacitor is used at a fraction of its "
        "voltage, a bearing at a fraction of its load, and every step below the limit buys years of life. A "
        "standards and derating office writes these margins into rules: tables that tell every designer how hard "
        "each kind of part may be used, lists of approved parts and suppliers, and checks of every drawing "
        "before it goes to the workshop. The rules matter most in products that are expensive to repair, such as "
        "buildings and aircraft. The office is dull work, and its reward is the failure that never happens.",
  strategy="Rules that keep every part well inside its limits cut maintenance and add a little gold. Two of them "
           "are needed for the Institute of Reliability.",
  icon='A thick binder of rules with a graph of a downward sloping line on its cover. Navy, white and red.',
  splash=None)

B(key='HZ_OXFORD_ELECTRIC_BELL', kind='WW', name='Oxford Electric Bell', tech=REL, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([FAL]))],
  eff=[('CommerceChanges', commerce(0, 8, 4)), ('CommerceModifiers', commerce(0, 5)), ('iHappiness', 2),
       ('iMaintenanceModifier', -10),
       ('GlobalBuildingExtraCommerces', gbec([(LTL, (0, 1)), (FAL, (0, 1))]))],
  gp=(SCI, 2), props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('CULTURE', 2)], nuke=False,
  summary='+8 research, +4 culture, +5 percent research, +2 happiness, -10 percent maintenance, every Life Test '
          'Laboratory and Failure Analysis Laboratory +1 research, Great Scientist points, education 6; needs pop 8 '
          'and a Failure Analysis Laboratory',
  pedia="In a display case near the entrance of the Clarendon Laboratory in Oxford two brass bells hang beneath two "
        "dry piles, early batteries coated in sulphur, and a small metal sphere about four millimetres across "
        "swings between them, carrying charge from one bell to the other. Robert Walker, professor of physics, "
        "bought the apparatus and labelled it in his own hand: set up in 1840. It may be fifteen years older. The "
        "sphere moves about twice a second and has rung the bells of the order of ten billion times, though the "
        "case muffles the sound, and the Guinness Book of Records has listed it as the world's most durable "
        "battery. Nobody knows exactly what the piles contain, and nobody will open them to find out. The bell "
        "will stop when the piles run down or the clapper wears out.",
  strategy="The bell that has rung for nearly two centuries brings research, culture, happiness and Great Scientists, cuts "
           "maintenance, and every Life Test and Failure Analysis Laboratory you own learns more. It needs a "
           "Failure Analysis Laboratory in the city.",
  icon='Two small brass bells beneath two tall dark cylinders, a tiny sphere hanging between them. Brass, black and '
       'glass blue.',
  splash='A quiet glass display case in the entrance hall of an Oxford physics laboratory: two small brass bells '
         'under two tall sulphur-coated columns, a tiny metal ball caught mid-swing between them, a faded '
         'handwritten label reading set up in 1840, and students passing in the background. Brass, dark wood, '
         'soft daylight and glass reflections.')

# ------------------------------------------------------------------ Predictive Maintenance (Information)
B(key='HZ_PROGNOSTICS_CENTRE', kind='REG', name='Prognostics Centre', tech=PDM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 2)), ('iMaintenanceModifier', -10)],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+4 production, +2 research, -10 percent maintenance; needs power; replaces the Life Test Laboratory',
  pedia="A prognostics centre watches the machines of a city and says when each part will fail. Readings stream in "
        "from sensors on pumps, turbines, trains and lifts: vibration, temperature, oil quality, the current a "
        "motor draws. Analysts and their programs compare each reading with how the machine behaved when it was "
        "new and estimate its remaining useful life, by modelling the damage that builds up in it or by learning "
        "from the records of many machines like it. Crews are sent to change a part at the cheapest moment, "
        "before it fails and after it has given most of its service. The centre is the factory form of the life "
        "test laboratory: the same curves of failure, drawn for machines still at work.",
  strategy="A centre that changes parts just before they fail adds production and research and cuts maintenance in "
           "a powered city. It replaces the Life Test Laboratory.",
  icon='A wall of screens showing gauges and a falling health line, a small turbine icon on each. Dark blue, green '
       'and amber.',
  splash=None)

B(key='HZ_SENSOR_RETROFIT_WORKS', kind='REG', name='Sensor Retrofit Works', tech=PDM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 5))],
  props=[], flav=[('PRODUCTION', 5)],
  summary='+5 production; needs power',
  pedia="Most machines in a city are older than the sensors that could watch them. A sensor retrofit works teaches "
        "old machines to report on themselves: its crews clip vibration sensors to bearings, fit temperature "
        "probes and current meters to motors, add small radios that send the readings to a centre, and seal it "
        "all against dust and water. The work is cheap compared with new machinery, and it lets a city keep its "
        "pumps, presses and lifts running for years longer, because their wear can now be seen before it becomes "
        "a breakdown. The idea is that of predictive maintenance, which uses the measured condition of equipment "
        "rather than average lives to decide when to service it.",
  strategy="Crews that fit old machines with sensors add production to a powered city.",
  icon='A worn electric motor with a small new sensor box and antenna strapped to it. Rusty green, white and '
       'blue.',
  splash=None)

B(key='HZ_FUTURE_LIBRARY', kind='WW', name='Future Library', tech=PDM, adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_LIBRARY']))],
  eff=[('CommerceChanges', commerce(0, 5, 25)), ('CommerceModifiers', commerce(0, 0, 10)), ('iHappiness', 3)],
  gp=(ART, 3), props=[('EDUCATION', 4)], flav=[('CULTURE', 6), ('SCIENCE', 2)], nuke=False,
  summary='+25 culture, +5 research, +10 percent culture, +3 happiness, Great Artist points, education 4; needs pop 10 '
          'and a Library',
  pedia="Future Library, in Norwegian Framtidsbiblioteket, is a public artwork by a Scottish artist "
        "that collects one original work by a writer every year from 2014 to 2114. In 2014 one thousand trees were "
        "planted in the Nordmarka forest north of Oslo; in 2114 they will be cut to make the paper on which the "
        "hundred manuscripts are printed as an anthology. Until then the texts stay sealed and unread. Each writer "
        "is announced in the autumn and hands over the manuscript the next summer at a ceremony in the forest. "
        "The first was a Canadian novelist, whose manuscript was handed over in May 2015. The manuscripts are kept in a "
        "wood-lined room in Oslo's main public library, and the project is managed by the Future Library Trust "
        "with the support of the City of Oslo.",
  strategy="A forest planted for books to be printed a century later brings much culture, happiness and Great "
           "Artists. It needs a Library in the city.",
  icon='A young spruce forest with a single sealed manuscript box resting on a stump. Spruce green, pale wood and '
       'white.',
  splash='A clearing in a Norwegian spruce forest in early summer: rows of young trees planted for paper, a small '
         'crowd in rain jackets gathered around a writer who hands a tied manuscript box to a librarian, mist '
         'between the trunks and the distant hills of Oslo beyond. Deep green, pale wood, soft grey light.')

# ------------------------------------------------------------------ Self-Healing Materials (Nanotech)
B(key='HZ_SELF_HEALING_MATERIALS_WORKS', kind='REG', name='Self-Healing Materials Works', tech=SHM,
  adv='ADVISOR_ECONOMY', cats=EVERYWHERE, sizes=(1, 1, 1, 2), replaced_by=LLF, gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('iMaintenanceModifier', -5), ('iBombardDefense', 10)],
  props=[], flav=[('PRODUCTION', 5), ('MILITARY', 1)],
  summary='+6 production, -5 percent maintenance, +10 bombard defense; replaced by the Long-Life Foundry',
  pedia="A self-healing materials works makes plastics, coatings and concrete that close their own cracks. Into "
        "the plastics go tiny capsules of healing liquid and a catalyst, or networks of fine channels that carry "
        "the liquid like blood vessels, so that a crack breaks them open and is glued shut from inside. Into "
        "concrete go dormant bacteria and their food, which wake when water seeps into a crack and seal it with "
        "limestone. Paints and coatings heal scratches before rust can start. The first such plastic, described "
        "in 2001, recovered as much as three quarters of its toughness after cracking; the works here makes such "
        "materials by the trainload for pipes, hulls, roofs and walls that mend themselves.",
  strategy="Materials that close their own cracks add production, cut maintenance and make walls harder to batter "
           "down. The Long-Life Foundry replaces it.",
  icon='A grey concrete beam with a crack being filled from inside by a glowing white seam. Grey, white and pale '
       'green.',
  splash=None)

B(key='HZ_BRIDGE_HOSPITAL', kind='REG', name='Bridge Hospital', tech=SHM, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(4)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 1)],
  summary='+4 gold, +10 percent trade route yield',
  pedia="A bridge hospital treats the roads, bridges and tunnels of a city as patients. Its inspectors climb and "
        "fly drones along every span, read the sensors built into the steel and concrete, and keep a record of "
        "each crack and rusting cable. Small damage is mended in place, often with self-healing materials, before "
        "it grows; a structure in danger is closed and repaired before it fails. The lesson behind it is old: the "
        "Silver Bridge over the Ohio River, which fell in 1967, failed through a single cracked eyebar that no "
        "inspection of the time could see. With roads and bridges that seldom close, goods and travellers move "
        "freely, and the trade of the city grows.",
  strategy="Inspectors who mend roads and bridges in place add gold and raise the yield of trade routes.",
  icon='A steel truss bridge with one span wrapped in a broad white bandage, a small drone hovering beside it. Steel '
       'grey, white and sky blue.',
  splash=None)

B(key='HZ_CAPSTONE_CLOCKWORK_ARK', kind='NW', name='Institute of Reliability', tech=SHM, adv='ADVISOR_ECONOMY',
  capstone='CLOCKWORK_ARK', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(FAL, 2), (SDO, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 7)), ('iMaintenanceModifier', -10),
       ('GlobalBuildingExtraCommerces', gbec([(FAL, (0, 2)), (SDO, (1,))]))],
  gp=(ENGR, 1), props=[('EDUCATION', 6)], flav=[('PRODUCTION', 4), ('SCIENCE', 3)],
  summary='capstone: every Failure Analysis Laboratory +2 research, every Standards and Derating Office +1 gold; +7 '
          'research, -10 percent maintenance, Great Engineer points, education 6; needs 2 Failure Analysis '
          'Laboratories and 2 Standards and Derating Offices (not scaled by map size)',
  pedia="An institute of reliability is the test house of a whole nation: the place where things are run until they "
        "fail, and the failure is written down. Its idea goes back to the AGREE report of 1957, which asked for "
        "three things that every later reliability programme repeated: better components, firm requirements for "
        "suppliers, and data from the field traced back to the root causes of failure. The institute keeps the "
        "national records of failures, from bearings and bridges to rockets, writes the derating rules and "
        "standards that designers must follow, runs the largest test chambers and trains the engineers who "
        "investigate accidents. Its reports are dull reading, and they are the reason most machines work.",
  strategy="The national test house of failure strengthens every Failure Analysis Laboratory and Standards and "
           "Derating Office you own and cuts maintenance. It needs two of each in your empire.",
  icon='A round seal with a cracked gear made whole by a golden seam, on a deep blue field. Blue, gold and steel.',
  splash='A vast test hall: rows of machines, engines and bridge girders run under hydraulic rams and heat lamps, '
         'a broken turbine blade lies on an inspection table under bright light, and engineers in white coats '
         'write on clipboards beneath a wall chart of failure curves. Steel, white light and deep blue.')

# ------------------------------------------------------------------ Deep-Time Engineering (Stellar)
B(key='HZ_MILLENNIAL_WORKSHOP', kind='REG', name='Millennial Workshop', tech=DTE, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 0, 6)),
       ('SpecialistCounts', specialists([(ENGS, 1)]))],
  props=[], flav=[('CULTURE', 4), ('PRODUCTION', 3)],
  summary='+5 production, +6 culture, 1 Engineer slot',
  pedia="A millennial workshop builds machines meant to run for a thousand years and more. Its rules come from "
        "the principles written for the Clock of the Long Now: no precious parts that might tempt a looter, "
        "nothing that later generations could not repair with simple tools, every working part visible and "
        "understandable without taking the machine apart, and small prototypes run for years before the large "
        "machine is built. Its craftsmen favour slow gears, thick sections and metals that do not corrode against "
        "each other, and they write down every drawing in several forms so that the knowledge outlasts any "
        "single language or archive. The pieces they make, clocks, pumps, gates and archive vaults, are as much "
        "monuments as machines.",
  strategy="Craftsmen who build machines for a thousand years add production, culture and a place for an engineer.",
  icon='A large bronze gear and a hand file on a stone workbench, a slow pendulum behind. Bronze, grey stone and '
       'warm light.',
  splash=None)

B(key='HZ_LONG_LIFE_FOUNDRY', kind='REG', name='Long-Life Foundry', tech=DTE, adv='ADVISOR_ECONOMY',
  cats=EVERYWHERE, sizes=(1, 1, 1, 2), gates=[],
  eff=[('YieldChanges', yields(0, 10)), ('iMaintenanceModifier', -15)],
  props=[], flav=[('PRODUCTION', 6)],
  summary='+10 production, -15 percent maintenance; replaces the Self-Healing Materials Works',
  pedia="A long-life foundry makes components rated in centuries. Its alloys are chosen for slow corrosion and "
        "slow fatigue, its castings are scanned for the smallest flaw, and its plastics and ceramics carry "
        "healing agents that close cracks for generations. Each part leaves the foundry with a record of its "
        "making and a prediction of its remaining life, so that the engineers who meet it a century later know "
        "what they hold. The foundry serves habitats and stations above all, where every replacement must be "
        "shipped at great cost: a probe to the edge of the solar system studied for NASA was designed to work "
        "for more than fifty years, and the foundry makes such lifetimes ordinary. It is a sober extrapolation of "
        "the reliability work of the twentieth and twenty-first centuries.",
  strategy="Components built to last for centuries add production and cut maintenance on Earth and in space. It "
           "replaces the Self-Healing Materials Works.",
  icon='A glowing ingot being poured into a thick mould, a small number plate stamped with a long date beside it. '
       'Orange, steel and black.',
  splash=None)


if __name__ == '__main__':
    sys.exit(X.run(sys.modules[__name__]))
