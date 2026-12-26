# -*- coding: ascii -*-
"""Generator for Horizons batch RR (round 11 "Grandeur"): the thread "the Gear" - mechanisms and automation.

    python gen_rr.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RR_CIV4BuildingInfos.xml       9 ordinary buildings, 4 World Wonders, 1 National Wonder
  Modules\\Horizons\\Horizons_RR_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RR_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RR_CIV4GameText.xml   buildings, units + the four texts of the 8 technologies
  techs_RR.tsv, art_RR.tsv, rehome_RR.tsv, gp_names_RR.tsv, hints_RR.json, _work\\summary_RR.tsv (read by verify_rr.py)
Edit here and re-run; never hand-edit the generated files. notes_RR.md is written by hand.
Pattern: round 8 batch CL (gen_cl.py) for buildings and texts, round 8 batch MC (gen_mc.py) for units.

Prices (ROUND11_GUIDE 4.2): every item is priced from its technology's cost_col in content\\r11\\TECH_PLAN_R11.tsv,
read at every run. A technology that the plan does not hold yet gets a PROVISIONAL cost_col = the middle cost_col of
the live technologies of its draft era, and one line "PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RR))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}

USE_TRADITION = True          # review 2026-11-28: batch NA has staged PROMOTION_HZ_TRADITION_GEAR

# review 2026-11-28 (r11-rev-t5): the final plan (DECISIONS_R11 18) DROPPED TECH_HZ_SWARM_ROBOTICS. Its Earth content
# (Swarm Robotics Laboratory, Kilobot Swarm) moved to the next earlier thread technology, Microelectromechanical
# Systems (Information); its space content (Construction Swarm Yard, Orbital Assembly Swarm) to the thread's latest
# technology, Self-Repairing Machines; its four texts and its techs_RR.tsv row are gone.
AUT, ING, PRA, FBC, NUC, MEM, SRM = (
    'TECH_HZ_AUTOMATA', 'TECH_HZ_INGENIOUS_DEVICES', 'TECH_HZ_PROGRAMMABLE_AUTOMATA', 'TECH_HZ_FEEDBACK_CONTROL',
    'TECH_HZ_NUMERICAL_CONTROL', 'TECH_HZ_MICROELECTROMECHANICAL_SYSTEMS', 'TECH_HZ_SELF_REPAIRING_MACHINES')
MY_TECHS = [AUT, ING, PRA, FBC, NUC, MEM, SRM]


# ====================================================================================== plan / draft / prices
def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
DRAFT_ROWS = read_tsv(DRAFT)
PLAN_R11 = [d for d in PLAN_ROWS if d.get('round') == '11']
PLAN_MINE = dict((d['type'], d) for d in PLAN_R11 if d['type'] in MY_TECHS)
DRAFT_RR = dict((d['type'], d) for d in DRAFT_ROWS if d.get('batch') == 'RR')
NAMES = {}
for d in DRAFT_ROWS:
    NAMES[d['type']] = d['name']
for d in PLAN_ROWS:
    NAMES[d['type']] = d['name']

ERA_REFS = {'PREHISTORIC': 'C2C_ERA_PREHISTORIC', 'ANCIENT': 'C2C_ERA_ANCIENT', 'CLASSICAL': 'C2C_ERA_CLASSICAL',
            'MEDIEVAL': 'C2C_ERA_MEDIEVAL', 'RENAISSANCE': 'C2C_ERA_RENAISSANCE', 'INDUSTRIAL': 'C2C_ERA_INDUSTRIAL',
            'ATOMIC': 'C2C_ERA_ATOMIC', 'INFORMATION': 'C2C_ERA_INFORMATION', 'NANOTECH': 'C2C_ERA_NANOTECH',
            'TRANSHUMAN': 'C2C_ERA_TRANSHUMAN', 'STELLAR': 'C2C_ERA_GALACTIC', 'GALACTIC': 'C2C_ERA_GALACTIC'}


def live_cost_cols():
    out = {}
    for ln in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    for d in PLAN_ROWS:                       # rounds 7 / 8 (and 11) pack technologies
        if d.get('cost_col'):
            out[d['type']] = int(d['cost_col'])
    return out


LIVE_COLS = live_cost_cols()


def era_middle():
    by = {}
    for t, d in R['techs'].items():
        if d.get('enabled') and t in LIVE_COLS:
            by.setdefault(d['era'], []).append(LIVE_COLS[t])
    return dict((e, statistics.median_low(sorted(v))) for e, v in by.items())


ERA_MID = era_middle()
LEVEL = dict((ln.split('\t')[2], dict(zip(io.open(LEVELS, encoding='utf-8').readline().rstrip('\n').split('\t'),
                                           ln.split('\t'))))
             for ln in io.open(LEVELS, encoding='utf-8').read().splitlines()[1:])

PROVISIONAL = []
DROPPED = []


def tech_info(t):
    """(era key in refs form, cost_col, source) for one of my technologies"""
    if t in PLAN_MINE:
        d = PLAN_MINE[t]
        return ERA_REFS[d['era'].upper()], int(d['cost_col']), 'plan'
    era = ERA_REFS[DRAFT_RR[t]['era'].upper()]
    PROVISIONAL.append(t)
    if PLAN_R11:
        DROPPED.append(t)          # the plan has round-11 rows but not this one: not placed yet, or dropped
    return era, ERA_MID[era], 'provisional'


TECH_INFO = dict((t, tech_info(t)) for t in MY_TECHS)


def cost_col(t):
    if t in TECH_INFO:
        return TECH_INFO[t][1]
    return LIVE_COLS[t]


def cost(e):
    """the house rule at the most advanced cost column of PrereqTech + TechTypes, x1 / x2 / x6 (rule_* columns)"""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(LEVEL[str(c)][MULT[e['kind']]])


def unit_cost(tech):
    """the median unit cost of the cost column (nearest column that has units)"""
    c = cost_col(tech)
    for k in range(0, 30):
        for cc in (c - k, c + k):
            v = LEVEL.get(str(cc), {}).get('median_unit', '')
            if v:
                return int(float(v))
    raise SystemExit('no unit median near cost column %d' % c)


def tech_name(t):
    return NAMES.get(t) or R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_MINE:
        toks = [x.split(':')[0] for x in PLAN_MINE[t].get('required_by', '').split()]
    else:
        toks = re.findall(r'TECH_[A-Z0-9_]+', DRAFT_RR[t]['to'])
    return [SAY.get(tech_name(x), tech_name(x)) for x in toks]


SAY = {'3D Printing': 'three-dimensional printing'}     # Strategy texts carry no digits (R11-WORDS)


def strategy_text(t):
    # review: no text may end on "leads to <technology>" (REVIEW_BRIEF_R11 5; half the plan's arrows are layout arrows)
    return TECHS[t][6] + '.'


# ------------------------------------------------------------------ XML value helpers (CL pattern)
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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def free_specialists(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[AUT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:4;FLAVOR_CULTURE:2', 'bGoodyTech:1',
    'Aristotle, Politics I.4 (1253b), trans. Benjamin Jowett (Oxford, 1885), as printed by Wikisource (Politics (Jowett)/Book I); '
    'shortened with marked omission; checked 2026-11-28',
    "An automaton, from the Greek for a thing that acts of itself, was a machine that moved without a hand to guide "
    "it. In Ptolemaic Alexandria, where the kings paid engineers to astonish the court and the temples, Ctesibius "
    "built water clocks with moving figures and whistling birds in the third century BC. Philo of Byzantium described "
    "a servant figure that poured wine and then water into a cup held out to it, worked by hidden pipes and air "
    "pressure. In the first century AD Hero of Alexandria wrote a whole book, On Automaton-Making, about puppet "
    "theatres that rolled forward by themselves and played a short drama: a weight sinking slowly as grain ran out "
    "beneath it pulled cords wound round axles and pegged drums, and the pattern of the pegs decided what moved, and "
    "when. Few of these devices did useful work, but their cams, siphons, valves and gear trains, worked out with the "
    "Gears of the craftsmen before them, became the vocabulary of the later Clockworks.",
    '"If every instrument could accomplish its own work... the shuttle would weave and the plectrum touch the lyre '
    'without a hand to guide them, chief workmen would not want servants, nor masters slaves." - Aristotle',
    "Automata brings the Automaton Workshop, where engineers first make motion work by itself",
    'A small bronze figure of a bird on a branch above a water vessel, with a thin jet of water and a toothed wheel '
    'visible beneath it. Bronze gold, water blue, dark stone ground.')
TECHS[ING] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:4', '',
    'Donald R. Hill, Studies in Medieval Islamic Technology (Variorum, 1998), II pp. 231-232, as quoted by the '
    'Foundation for Science, Technology and Civilisation (muslimheritage.com, "800 Years Later: In Memory of '
    'Al-Jazari")',
    "Around 850 in Baghdad the three sons of Musa ibn Shakir, scholars of the House of Wisdom, wrote the Book of "
    "Ingenious Devices, describing about a hundred machines: trick vessels, fountains that changed their shape and "
    "lamps that trimmed themselves; their work also describes a flute player worked by a pinned cylinder, one of "
    "the oldest machines programmed by a pattern of pins. In 1206, at the court of the Artuqid ruler Nasir "
    "al-Din Mahmud in Amid, now Diyarbakir in Turkey, Ismail al-Jazari finished his Book of Knowledge of Ingenious "
    "Mechanical Devices for the dynasty he served. Its fifty machines include "
    "water-raising pumps driven through cranks and slotted rods, segmental gears, camshafts, valves that opened and "
    "closed by themselves, and clocks with drummers and moving figures, each drawn and explained so that a craftsman "
    "could build it. Grown from the machinery and waterwheels of the ancient world, this repertoire of controlled "
    "motion, described exactly enough to be copied, is older than the weight-driven clocks of Europe.",
    '"It is impossible to over-emphasize the importance of al-Jazari\'s work in the history of engineering." '
    '- Donald Hill',
    "Ingenious Devices brings the Device Maker's Workshop and al-Jazari's Elephant Clock",
    'A golden water-raising wheel turned by a crank and a slotted rod, two pump cylinders beside it. Brass gold, '
    'deep turquoise and white.')
TECHS[PRA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:2', '',
    'Julien Offray de La Mettrie, Man a Machine (L\'Homme machine, Leiden, 1747, dated 1748), trans. Gertrude C. '
    'Bussey (Open Court, 1912), as printed by Wikiquote; checked 2026-11-28',
    "Clockwork could make a figure perform a sequence, and in the eighteenth century inventors learned to change the "
    "sequence without rebuilding the machine. In Paris in 1738 Jacques de Vaucanson showed a life-size Flute Player "
    "that breathed through its lips and fingered real notes, and soon afterwards a duck that seemed to eat and digest "
    "its food. Made inspector of the French silk manufactures, he built in 1745 an automatic loom whose pattern was "
    "set by punched cards. In the Swiss Jura Pierre Jaquet-Droz, his son Henri-Louis and Jean-Frederic Leschot built "
    "between 1768 and 1774 a Writer whose text, up to forty letters, is chosen by setting pieces on a wheel. In Japan "
    "karakuri dolls served tea to guests and performed in the theatres of Osaka, and in 1796 Hosokawa Hanzo Yorinao "
    "published a book of their mechanisms. Joseph-Marie Jacquard later perfected the punched pattern of Vaucanson's "
    "loom in the Jacquard Loom.",
    '"The human body is a machine which winds its own springs." - Julien Offray de La Mettrie',
    "Programmable Automata brings the Karakuri Workshop and the Jaquet-Droz Automata",
    'A brass pinned cylinder like the drum of a music box, a row of small levers resting on its pins. Polished brass, '
    'dark walnut and ivory.')
TECHS[FBC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:4', '',
    'James Clerk Maxwell, "On Governors", Proceedings of the Royal Society, No. 100 (1868), opening sentence, as printed '
    'by Wikisource (On Governors); checked 2026-11-28',
    "A machine with feedback measures what it is doing and corrects itself. Millers already used spinning weights to "
    "keep their millstones at the right gap, and in 1788 James Watt fitted a centrifugal governor to the steam engines "
    "of Boulton and Watt: as the engine sped up, two heavy balls flew outward and closed the steam valve. Some "
    "governors hunted, surging and slowing in turn, and in 1868 James Clerk Maxwell published On Governors, the first "
    "mathematical study of when such a system is stable. In 1914 Lawrence Sperry demonstrated a gyroscopic autopilot in "
    "France; in 1922 Nicolas Minorsky worked out a three-term controller for steering ships; "
    "in 1927 Harold Black invented the negative-feedback amplifier that made long-distance telephone lines possible, "
    "and in 1932 Harry Nyquist gave a test of its stability. Grown out of steam power and the calculus, control "
    "theory is the hidden half of Robotics and the ground on which Cybernetics was built.",
    '"A Governor is a part of a machine by means of which the velocity of the machine is kept nearly uniform, '
    'notwithstanding variations in the driving-power or the resistance." - James Clerk Maxwell',
    "Feedback Control brings the Governor Works and the Institution of Mechanical Engineers, the capstone of the Gear",
    'A centrifugal flyball governor: two heavy iron balls on hinged arms spinning above a brass spindle. Iron black, '
    'brass gold and steam white.')
TECHS[NUC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:7;FLAVOR_SCIENCE:3;FLAVOR_MILITARY:2', '',
    'Norbert Wiener, The Human Use of Human Beings: Cybernetics and Society (Houghton Mifflin, 1950; revised 1954), p. 162, '
    'as printed by Wikiquote; checked 2026-11-28 (the earlier "precise economic equivalent" wording was not found)',
    "Numerical control gives a machine tool its path as a list of numbers instead of a skilled hand on the wheels. In "
    "the late 1940s John T. Parsons, who made helicopter rotor blades in Traverse City, Michigan, worked with Frank "
    "Stulen to compute the coordinates of a blade's curve on punched-card machines and to cut templates point by "
    "point. In 1949 the United States Air Force paid for a machine that would do it by itself, and the "
    "Servomechanisms Laboratory of the Massachusetts Institute of Technology showed a milling machine steered by "
    "punched paper tape and servomotors in 1952. Writing the tapes by hand was slow, so from 1956 Douglas T. Ross led "
    "the work on APT, a language that described parts by their geometry. In 1961 the first Unimate, a programmable "
    "robot arm devised by George Devol and Joseph Engelberger, began lifting hot die-cast parts at a General Motors "
    "plant in New Jersey. Grown from machine tools and early computers, numbers soon steered industrial robots and, "
    "later, three-dimensional printers.",
    '"Any labor which competes with slave labor must accept the economic conditions of slave labor." '
    '- Norbert Wiener',
    "Numerical Control brings the CNC Machine Shop, the Servomechanisms Laboratory and the Mobile Machine Shop",
    'A loop of punched paper tape feeding into a milling head whose cutter traces a curved line on a metal block. '
    'Steel grey, tape cream and cutting-oil amber.')
TECHS[MEM] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:5', '',
    'Kurt E. Petersen, "Silicon as a Mechanical Material", Proceedings of the IEEE 70 (5), May 1982, pp. 420-457, '
    'first sentence of the abstract (IEEE Xplore, DOI 10.1109/PROC.1982.12331)',
    "Microelectromechanical systems are machines too small to see, carved from silicon with the tools that make "
    "chips. In the mid-1960s Harvey Nathanson at Westinghouse built a resonant-gate transistor, with a tiny metal beam "
    "vibrating above the gate. In 1982 Kurt Petersen's review Silicon as a Mechanical Material showed engineers that "
    "a wafer could be etched into springs, membranes and cantilevers, the parts of machines far smaller than a grain "
    "of sand. In 1987 Larry Hornbeck at Texas Instruments invented the digital "
    "micromirror device, a chip of hundreds of thousands of tilting mirrors that later lit cinema screens. From the "
    "1990s silicon accelerometers decided when car airbags should fire, and gyroscopes, pressure sensors and "
    "microphones of the same kind went into phones and game controllers. Built with the tools of semiconductor "
    "photolithography, MEMS gave machines cheap senses, and cheap senses made swarm robotics practical: in 2014 a "
    "Harvard team made a thousand small robots arrange themselves into shapes by local rules alone.",
    '"Single-crystal silicon is being increasingly employed... not because of its well-established electronic '
    'properties, but rather because of its excellent mechanical properties." - Kurt Petersen',
    "Microelectromechanical Systems brings the MEMS Foundry and the Swarm Robotics Laboratory, which add "
    "production and research to powered cities, and the Kilobot Swarm",
    'A tiny silicon comb drive seen as if under a microscope: two interlocking combs of grey teeth with a spring beam. '
    'Silicon grey, gold contacts and violet light.')
TECHS[SRM] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:4;FLAVOR_GOLD:2', '',
    'English proverb (traditional; no printed source is claimed - the Fuller 1732 attribution could not be confirmed and was dropped)',
    "A machine that finds and mends its own damage needs no mechanic, which matters most where no mechanic can go. In "
    "2001 engineers at the University of Illinois made a plastic that heals: tiny capsules of liquid healing agent "
    "broke open when a crack ran through them and filled it, and a catalyst in the plastic set the liquid hard. "
    "Modular robots built from the 1990s could rearrange their own parts and leave a broken module behind. In space, "
    "repair began with people: five shuttle crews serviced the Hubble Space Telescope between 1993 and 2009, "
    "replacing gyroscopes, cameras and computers on spacewalks. In 2020 the first robotic life-extension craft docked "
    "with an ageing communications satellite and took over its steering. Grown from In-Space Assembly and "
    "from nanorobotics, spacecraft that inspect and repair one another, hulls that seal their own punctures and factories "
    "that replace their own worn parts are the step before machines that build copies of themselves, the "
    "Self-Replicating Machines.",
    '"A stitch in time saves nine." - English proverb',
    "Self-Repairing Machines brings two buildings for space cities, the Servicing Depot, which lowers their upkeep "
    "and mends their machines, and the Construction Swarm Yard, and the Orbital Assembly Swarm, a space worker",
    'A robot arm with a small glowing tool sealing a crack in a curved metal hull; the crack closes behind it. Steel '
    'white, repair-light cyan and black space.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCostSize/Count/Materials/Complexity modifiers
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Automata (Classical)
B(key='HZ_AUTOMATON_WORKSHOP', kind='REG', name='Automaton Workshop', tech=AUT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_BRONZE_WARES', 'BONUS_BRASS_WARES']))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 1, 1))],
  props=[('EDUCATION', 2)], flav=[('PRODUCTION', 3), ('SCIENCE', 2), ('CULTURE', 1)],
  summary='+1 production, +1 research, +1 culture, education 2; needs Bronze Wares or Brass Wares',
  pedia="In the workshops of Hellenistic Alexandria, bronze-smiths and engineers built the figures that astonished "
        "temple visitors and banquet guests: birds that sang when water flowed through them, figures that poured "
        "offerings, and temple doors that swung open when a fire was lit on the altar. Their tools were the siphon, "
        "the pulley, the toothed wheel and the cord wound round an axle, and the books in which Philo and Hero "
        "described them were copied by Byzantine and Arab scholars for more than a thousand years. Such a workshop "
        "taught apprentices to treat motion as something that could be stored, timed and released, and its makers "
        "built water clocks, organs and lifting gear as well as marvels. The Antikythera mechanism, a geared model "
        "of the heavens recovered from a shipwreck, shows how fine Greek gearwork could be.",
  strategy="A workshop of bronze birds and moving figures adds a little production, research and culture. Two of them "
           "are needed for the Institution of Mechanical Engineers, and it never grows obsolete.",
  icon='A bronze singing bird on a small pedestal with a water pipe and a toothed wheel behind it. Bronze gold, '
       'water blue and warm stone.',
  splash=None)

# ------------------------------------------------------------------ Ingenious Devices (Medieval)
B(key='HZ_DEVICE_MAKERS_WORKSHOP', kind='REG', name="Device Maker's Workshop", tech=ING, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(['BONUS_BRONZE_WARES', 'BONUS_BRASS_WARES', 'BONUS_IRON_WARES']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 1)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[], flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  summary='+2 production, +1 research, 1 Engineer slot; needs Bronze, Brass or Iron Wares',
  pedia="The engineers of the medieval Islamic world built machines for rulers and for cities: water-raising wheels "
        "and pumps for gardens and baths, fountains, locks, water clocks and vessels that measured and poured. "
        "Al-Jazari wrote that he had built his machines himself, and he described each part so that a craftsman "
        "could make it: brass cast in closed moulds of sand, gear teeth cut and filed, wheels balanced and valves "
        "ground to fit their seats. His double-acting pump, worked by a water wheel through a slotted rod, lifted "
        "water from a river into a garden. Workshops of this kind joined metal casting, carpentry and calculation, "
        "and they kept alive the art of making machines that worked to a pattern.",
  strategy="Brass-casters and gear-cutters add production, research and a place for an engineer. Two of them are "
           "needed for the Institution of Mechanical Engineers, and one is needed for the Elephant Clock.",
  icon='A brass gear wheel and a pump cylinder on a workbench with files and a casting mould. Brass gold, turquoise '
       'tile and dark wood.',
  splash=None)

B(key='HZ_ELEPHANT_CLOCK', kind='WW', name='Elephant Clock', tech=ING, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_DEVICE_MAKERS_WORKSHOP']))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 4, 4))] + culture_doubling(1) +
      [('iHappiness', 1)],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('CULTURE', 4), ('PRODUCTION', 4), ('SCIENCE', 2)],
  nuke=True,
  summary='+3 production, +4 research, +4 culture (doubles), +1 happy, Great Engineer points, tourism 4; needs pop 6 '
          "and a Device Maker's Workshop",
  pedia="Of the fifty machines in al-Jazari's book of 1206, the Elephant Clock is the best known. A bowl with a small "
        "hole in its base floated in a tank of water hidden in the elephant's body and took half an hour to fill "
        "and sink; as it sank it pulled cords that set the machinery above in motion. At every half hour a ball fell "
        "from the castle on the elephant's back, a bird sang, a figure in the tower raised a hand, a serpent bent "
        "forward and the mahout struck a drum, while a scribe's pen marked the passing minutes. The elephant came "
        "from India and the serpents recall the dragons of China, and the clock is often read as a picture of the "
        "whole known world. Working copies have been built in modern times from the drawings in his book.",
  strategy="Al-Jazari's water clock brings production, research, lasting culture, a little happiness and Great "
           "Engineers. It needs a Device Maker's Workshop in the city.",
  icon='A white elephant carrying a tall ornate tower with a domed top and a small bird on it. Ivory white, gold and '
       'turquoise.',
  splash='A sunlit courtyard of a twelfth-century palace in Diyarbakir: a tall water clock in the shape of an elephant '
         'carrying a painted castle with a golden dome, a mahout figure on its neck with a drumstick raised, while '
         'courtiers in turbans watch a small ball drop from the castle into a serpent\'s mouth. Ivory, gold, '
         'turquoise and warm stone.')

# ------------------------------------------------------------------ Programmable Automata (Renaissance)
B(key='HZ_KARAKURI_WORKSHOP', kind='REG', name='Karakuri Workshop', tech=PRA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_AUTOMATON_WORKSHOP']))],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1, 0, 2)), ('iHappiness', 1)],
  props=[('TOURISM', 2)], flav=[('CULTURE', 4), ('PRODUCTION', 2), ('GOLD', 2)],
  summary='+1 production, +1 gold, +2 culture, +1 happy, tourism 2; needs an Automaton Workshop in the city',
  pedia="Karakuri ningyo, mechanical dolls, were the automata of Edo Japan. Their makers worked in wood, with springs "
        "of whale baleen and gears and cams of wood or brass, and they made three kinds: dolls for festival floats, "
        "dolls for the stage and small dolls for the parlour. The best known parlour doll carries a cup of tea to a "
        "guest when the cup is placed on its tray and stops when the guest lifts it. The Takeda family's theatre "
        "in Osaka showed mechanical puppets from 1662. In 1796 Hosokawa Hanzo Yorinao published the Karakuri Zui, "
        "an illustrated manual of clocks and dolls with plans that craftsmen could follow, and in the nineteenth "
        "century Tanaka Hisashige built an archer doll and a writing doll before he turned to clocks and engines.",
  strategy="Tea-serving dolls and stage puppets add culture, gold and happiness, and a little production. The "
           "workshop needs an Automaton Workshop in the city, and the Jaquet-Droz Automata make every one of them "
           "more famous.",
  icon='A small wooden doll in a red kimono carrying a teacup on a tray, a spring and gear visible under its robe. '
       'Lacquer red, pale wood and black.',
  splash=None)

B(key='HZ_JAQUET_DROZ_AUTOMATA', kind='WW', name='Jaquet-Droz Automata', tech=PRA, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_AUTOMATON_WORKSHOP']))],
  eff=[('CommerceChanges', commerce(2, 0, 5))] + culture_doubling(1) +
      [('iHappiness', 2), ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_KARAKURI_WORKSHOP', (0, 0, 1))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 6), ('GOLD', 2), ('PRODUCTION', 2)],
  nuke=True,
  summary='+2 gold, +5 culture (doubles), +2 happy, every Karakuri Workshop +1 culture, Great Engineer points, '
          'tourism 6; needs pop 8 and an Automaton Workshop',
  pedia="Three automata built between 1768 and 1774 by the watchmaker Pierre Jaquet-Droz, his son Henri-Louis and "
        "Jean-Frederic Leschot still work. The Writer, a boy at a desk, dips a goose quill in ink and writes a text "
        "of up to forty characters chosen on a wheel inside his back; the Draughtsman draws a handful of pictures, "
        "among them a dog; the Musician, a young woman at a small organ, plays real notes with her fingers, moves "
        "her eyes and seems to breathe. The family showed them at the courts and fairs of Europe, and the fame they "
        "won sold watches. In 1906 the History and Archaeology Society of Neuchatel bought them for the town, and "
        "they are shown at regular demonstrations in its Museum of Art and History.",
  strategy="The most famous automata of the eighteenth century bring gold, lasting culture, happiness and Great "
           "Engineers, and every Karakuri Workshop you own draws more admirers. They need an Automaton Workshop.",
  icon='A small boy automaton in an eighteenth-century coat at a writing desk, quill raised. Powder white, blue velvet '
       'and gold.',
  splash='A candle-lit salon of the 1770s: an automaton boy in a blue velvet coat sits at a small mahogany desk '
         'writing with a goose quill, beside him a young woman automaton at a little organ, while ladies and gentlemen '
         'in powdered wigs lean in to watch. Gold, deep blue, mahogany and candlelight.')

# ------------------------------------------------------------------ Feedback Control (Industrial)
B(key='HZ_GOVERNOR_WORKS', kind='REG', name='Governor Works', tech=FBC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_BRASS_WARES'),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_DEVICE_MAKERS_WORKSHOP', 'BUILDING_FACTORY']))],
  eff=[('YieldModifiers', yields(0, 10)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 6)],
  summary="+10 percent production, 1 Engineer slot, air pollution 2; needs Brass Wares and a Device Maker's Workshop "
          "or a Factory",
  pedia="The centrifugal governor was a pair of heavy balls on hinged arms, spun by the engine it controlled; when the "
        "engine ran too fast the balls flew outward and closed the throttle, and when it slowed they dropped and "
        "opened it again. After Boulton and Watt fitted governors to their rotative engines from 1788, millwrights "
        "and engine builders made them by the thousand, with flyballs of cast iron and spindles and sleeves of "
        "brass. Later works made governors for water turbines, ships' engines and electric generators, and an engine "
        "that kept a steady speed let a cotton mill spin fine thread without breaking it. Governor makers were among "
        "the first engineers who had to understand why a good regulator could still make an engine surge, and their "
        "troubles called forth the mathematics of stability.",
  strategy="Steady engines make every workshop in the city more productive and give an engineer work. The works need "
           "Brass Wares and a Device Maker's Workshop or a Factory, and they lead to the CNC Machine Shop.",
  icon='A brass flyball governor with two iron balls spinning above a steam valve. Iron black, brass and steam white.',
  splash=None)

B(key='HZ_CAPSTONE_GEAR', kind='NW', name='Institution of Mechanical Engineers', tech=FBC, adv='ADVISOR_ECONOMY',
  capstone='GEAR', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_AUTOMATON_WORKSHOP', 2),
                                           ('BUILDING_HZ_DEVICE_MAKERS_WORKSHOP', 2)])),
         ('bForceNoPrereqScaling', 1)],     # review: the stated 2 + 2 also on the player's Giant map (DECISIONS_R11 13)
  # review: trimmed to the capstone rule EXACTLY - tools/capstone_plan.py's model: 1.5 x (own iCost + the iCost
  # of prerequisite WONDERS; this capstone's prerequisites are ordinary buildings) x Industrial 5.63 / 1000
  # = 1.5 x 1740 x 5.63 / 1000 = 14.69
  #   (was 37.3)
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 280 + 2 x 380 = 3060; target 1.5 x 3060 x 5.63 /
  # 1000 = 25.8; both strengthening lines +1 -> +2 research: value 27.0
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_AUTOMATON_WORKSHOP', (0, 2)),
                                               ('BUILDING_HZ_DEVICE_MAKERS_WORKSHOP', (0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 1), props=[], flav=[('PRODUCTION', 6), ('SCIENCE', 3)], nuke=False,
  summary="capstone: every Automaton Workshop and every Device Maker's Workshop +2 research; Great Engineer "
          "points, "
          "Tradition of the Gear for units trained here; needs 2 Automaton Workshops and 2 Device Maker's Workshops",
  pedia="On 27 January 1847, at the Queen's Hotel in Birmingham, a group of railway and mill engineers founded the "
        "Institution of Mechanical Engineers, and the railway pioneer George Stephenson became its first president. "
        "It gave the men who designed engines, machine tools and mill machinery a place to read papers, argue and "
        "publish, and its proceedings recorded the progress of the locomotive, the steam hammer and the machine tool. "
        "In 1877 it moved to London, and in 1899 it moved into a building of its own on Birdcage Walk in Westminster. Engineering "
        "institutions of the same kind followed in many countries, and through them the knowledge of the "
        "governor-makers and the toolmakers became a profession with examinations, standards and a library of its "
        "own.",
  strategy="The institution that crowns the Gear: every Automaton Workshop and Device Maker's Workshop in your realm "
           "works better, and units trained here carry the Tradition of the Gear. A National Wonder that never grows "
           "obsolete.",
  icon='A heraldic emblem of a toothed gear wheel crossed by a pair of dividers inside a laurel wreath. Gold, '
       'engineering blue and white.',
  splash='A Victorian lecture theatre lit by gas: engineers in frock coats sit on curved benches while a speaker '
         'stands beside a polished model of a steam engine with a spinning governor, drawings of locomotives pinned '
         'on the wall behind him. Brown oak, brass, gaslight gold and deep green.')

# ------------------------------------------------------------------ Numerical Control (Atomic)
B(key='HZ_CNC_MACHINE_SHOP', kind='REG', name='CNC Machine Shop', tech=NUC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_PARTS'),
         ('PrereqOrBuildings', blist(['BUILDING_HZ_GOVERNOR_WORKS', 'BUILDING_FACTORY']))],
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('AIR_POLLUTION', 2)], flav=[('PRODUCTION', 7), ('MILITARY', 1)],
  summary='+3 production, +10 percent production, 1 Engineer slot, air pollution 2; needs power, Parts and a '
          'Governor Works or a Factory',
  pedia="A CNC machine shop cuts metal from numbers. Its machining centres change their own tools from a carousel, "
        "its lathes turn and mill a part in one setting, and its machinists write or check the programs, set up the "
        "fixtures and measure the finished parts against the drawing. Computer numerical control spread from the "
        "aircraft factories of the late 1960s to small workshops everywhere as microprocessors became cheap in the "
        "1970s and 1980s. A shape drawn in computer-aided design becomes a toolpath that is sent to the machine and "
        "repeated as often as needed to within a few hundredths of a millimetre, so that one shop can make spare "
        "parts for a tractor in the morning and a surgical implant in the afternoon.",
  strategy="Machines steered by numbers add production and a place for an engineer in powered cities. The shop needs "
           "Parts and a Governor Works or a Factory, and one is needed for the Servomechanisms Laboratory.",
  icon='A boxy machining centre with a glass door, a spinning cutter inside and a small screen of green numbers. '
       'Machine grey, safety yellow and green.',
  splash=None)

B(key='HZ_SERVOMECHANISMS_LABORATORY', kind='WW', name='Servomechanisms Laboratory', tech=NUC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 12), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_CNC_MACHINE_SHOP']))],
  eff=[('YieldModifiers', yields(0, 15)), ('CommerceChanges', commerce(0, 8)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CNC_MACHINE_SHOP', (0, 2))])),
       ('FreeSpecialistCounts', free_specialists([('SPECIALIST_ENGINEER', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('EDUCATION', 8)], flav=[('PRODUCTION', 7), ('SCIENCE', 4)], nuke=True,
  summary='+15 percent production, +8 research, every CNC Machine Shop +2 research, 1 free Engineer, Great Engineer '
          'points, education 8; needs pop 12, power and a CNC Machine Shop',
  pedia="The Servomechanisms Laboratory of the Massachusetts Institute of Technology was founded in 1940 under Gordon "
        "S. Brown to build fire-control and gun-aiming systems for the Second World War. In 1949 it joined John "
        "Parsons's project for a milling machine steered by numbers, and from 1950 it worked on it under a contract "
        "of its own with the United States Air Force. Its engineers fitted a Cincinnati Hydro-Tel vertical mill with "
        "servomotors on three axes and a control cabinet of vacuum tubes and relays that read punched paper tape, and "
        "in 1952 they showed it cutting complex shapes with no hand on the wheels. The laboratory went on to write "
        "the APT language for such machines; the Whirlwind computer had begun in its rooms, and in 1959 it was "
        "renamed the Electronic Systems Laboratory.",
  strategy="The birthplace of the numerically controlled machine tool makes its city a great workshop, trains Great "
           "Engineers and adds research to every CNC Machine Shop you own. It needs a CNC Machine Shop.",
  icon='A large milling machine with a tall cabinet of glowing vacuum tubes beside it and a strip of punched tape. '
       'Grey steel, tube orange and tape cream.',
  splash='A laboratory hall in 1952: engineers in white shirts and ties stand by a heavy grey milling machine while a '
         'wall-high cabinet of vacuum tubes and relays glows beside it and a loop of punched paper tape runs through a '
         'reader; the cutter traces a curved aircraft part in aluminium. Grey, cream, warm tube orange.')

# ------------------------------------------------------------------ Microelectromechanical Systems (Information)
B(key='HZ_MEMS_FOUNDRY', kind='REG', name='MEMS Foundry', tech=MEM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_MICROCHIPS')],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('WATER_POLLUTION', 2)], flav=[('PRODUCTION', 5), ('SCIENCE', 4)],
  summary='+4 production, +4 research, 1 Engineer slot, water pollution 2; needs power and Microchips',
  pedia="A MEMS foundry uses the clean rooms, masks and etching tools of a chip factory to make moving parts. Thin "
        "films are laid down on a silicon wafer, patterned with light and etched, and then a sacrificial layer "
        "beneath them is dissolved so that beams, springs, combs and membranes are left free to move. Deep "
        "reactive-ion etching, patented in the 1990s, cut steep walls hundreds of micrometres deep. One wafer "
        "carries thousands of accelerometers, gyroscopes, pressure sensors, microphones or inkjet nozzles, each "
        "tested and sealed in its package before it is cut free, and such foundries ship billions of devices a year "
        "to the makers of cars, phones, printers and medical instruments.",
  strategy="Machines carved into silicon add production, research and a place for an engineer in a powered city with "
           "Microchips.",
  icon='A round silicon wafer covered in a grid of tiny square devices, one enlarged to show a spring and a moving '
       'comb. Silicon grey, gold and violet.',
  splash=None)

# ------------------------------------------------------------------ was Swarm Robotics (dropped): Earth items on MEMS
B(key='HZ_SWARM_ROBOTICS_LABORATORY', kind='REG', name='Swarm Robotics Laboratory', tech=MEM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 3),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(['BUILDING_ROBOTICS_LAB', 'BUILDING_LABORATORY']))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(0, 5)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('PRODUCTION', 5)],
  summary='+4 production, +5 research, 1 Engineer slot, education 4; needs power and a Robotics Lab or Laboratory',
  pedia="A swarm robotics laboratory needs floor space more than anything else: a wide arena, cameras overhead that "
        "track hundreds of robots at once, and chargers and light signals that switch a whole swarm on, load a new "
        "program into every member and call it back together. Its researchers write the simple rules that each "
        "robot follows, simulate them for millions of robots and then test them on real machines, where noise, "
        "collisions and flat batteries show which rules are robust. Work of this kind has produced flocks of flying "
        "robots, underwater swarms that keep watch over the waters of a lagoon, and construction robots that build "
        "like termites.",
  strategy="Researchers who teach many robots to work as one add production, research and an engineer. One is needed "
           "for the Kilobot Swarm.",
  icon='A wide white floor scattered with dozens of small round robots, a camera on a boom above them. White, black '
       'and signal green.',
  splash=None)

B(key='HZ_CONSTRUCTION_SWARM_YARD', kind='REG', name='Construction Swarm Yard', tech=SRM, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_DEEP_SPACE_DOCKING_BAY']))],
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(0, 8)), ('YieldModifiers', yields(0, 3))],
  props=[], flav=[('PRODUCTION', 6), ('SCIENCE', 2)],
  summary='space: +12 production, +8 research, +3 percent production; needs a Cislunar or Deep Space Docking Bay',
  pedia="A construction swarm yard keeps and services the small robots that build in orbit: crawling assemblers that "
        "clip lattice struts together, free-flying welders and tugs that carry panels. NASA's ARMADAS project has "
        "shown robots building a structure of 256 identical lattice blocks that they carried and bolted in place "
        "themselves. A habitat that can call on such a swarm grows its trusses, radiators and solar wings far faster "
        "than crews in spacesuits ever could, and mends them the same way.",
  strategy="A yard of building robots adds production and research to a space city. It needs a Cislunar or Deep "
           "Space Docking Bay.",
  icon='A lattice truss in space with several small spider-like robots crawling along it carrying struts. Steel '
       'white, gold foil and black.',
  splash=None)

B(key='HZ_KILOBOT_SWARM', kind='WW', name='Kilobot Swarm', tech=MEM, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_SWARM_ROBOTICS_LABORATORY']))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(0, 20)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_SWARM_ROBOTICS_LABORATORY', (0, 4))]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('EDUCATION', 10)], flav=[('SCIENCE', 6), ('PRODUCTION', 5)], nuke=True,
  summary='+10 production, +20 research, every Swarm Robotics Laboratory +4 research, Great Engineer points, '
          'education 10; needs pop 12, power and a Swarm Robotics Laboratory',
  pedia="In 2014 a team at the School of Engineering and Applied Sciences of Harvard University reported in the "
        "journal Science that 1,024 small robots, each about the size of a coin and standing on three stiff wire "
        "legs, had arranged themselves into a starfish, a wrench and the letter K with no central control. Each "
        "Kilobot cost less than fifteen dollars in parts, moved by vibrating two small motors, talked to its "
        "neighbours by infrared light reflected from the table and knew only how far away they were. A few seed "
        "robots marked the origin, and the rest edged round the growing group until they reached their places in "
        "the shape. The design was published openly, and Kilobots have since been used in swarm laboratories around "
        "the world.",
  strategy="The thousand-robot swarm brings production, research and Great Engineers, and every Swarm Robotics "
           "Laboratory you own learns from it. It needs a Swarm Robotics Laboratory.",
  icon='Hundreds of tiny round robots on a white table arranged in the shape of a five-armed starfish. Pale yellow, '
       'black and white.',
  splash='Seen from above, a white laboratory table is covered with a thousand small round robots on thin legs, '
         'gathered into the shape of a starfish, each with a tiny coloured light; researchers stand at the edge of '
         'the table looking down. White, black and many points of green, red and blue light.')

# ------------------------------------------------------------------ Self-Repairing Machines (Transhuman)
B(key='HZ_SERVICING_DEPOT', kind='REG', name='Servicing Depot', tech=SRM, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_DEEP_SPACE_DOCKING_BAY']))],
  eff=[('YieldChanges', yields(0, 12)), ('CommerceChanges', commerce(10)), ('iMaintenanceModifier', -5),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_MECHANICAL', 15)]))],
  props=[], flav=[('PRODUCTION', 5), ('GOLD', 3)],
  summary='space: +12 production, +10 gold, -5 percent maintenance, mechanical units heal 15 more here; needs a '
          'Cislunar or Deep Space Docking Bay',
  pedia="A servicing depot is a hangar and workshop in orbit where spacecraft come to be refuelled, repaired and "
        "upgraded instead of being thrown away. Its robot arms open access panels, swap modules built to be "
        "replaced, top up propellant tanks and change worn reaction wheels and batteries, while inspection drones and "
        "self-healing hull materials deal with the small punctures that micrometeoroids make. The idea goes back to "
        "the Hubble servicing missions and to the robotic refuelling tests flown on the International Space Station "
        "from 2011.",
  strategy="Machines that mend machines lower the upkeep of a space city, add production and gold, and repair your "
           "ships and robots. It needs a Cislunar or Deep Space Docking Bay.",
  icon='A ring-shaped hangar in orbit with a robot arm holding a small satellite inside it. Steel white, cyan light '
       'and black space.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals (manual verdicts; the tool does
# not know round-11 technologies: rehome_check.py answers "cannot be answered (unknown technology)")
def x_of(t):
    return PLAN_MINE[t]['x_new'] if t in PLAN_MINE else None


def where(t, guess):
    x = x_of(t)
    return ('plan column %s' % x) if x else ('not in the plan yet, draft guess %s' % guess)


REHOME = [
    ('BUILDING_HZ_HEROS_AUTOMATON_THEATRE', 'building', 'TECH_ANCIENT_MACHINERY', AUT,
     "Hero's Automaton Theatre (round 4, batch QC) IS the moving puppet theatre of Hero's On Automaton-Making, the "
     "subject of Automata. VERDICT on the FINAL plan (review 2026-11-28): tools/rehome_check_r11.py says SAFE-LATER "
     "(nothing stranded); new grid: Ancient Machinery column 37 -> Automata column %s, %s columns later (inside the "
     "World Wonder limit of 9, DECISIONS_R11 10). Dependants: none (no building, unit, civic or Python names it; only "
     "the KY guide text and PA's wonder index mention it). Not religious, palace, TECH_DUMMY or disabled; its "
     "PrereqOrBuildings (Puppet Theater, Theatre) and ObsoleteTech Motion Pictures stay; iCost 1350 stays. Owner QC "
     "(round 4): applied in place in staging/QC with the round-11 marker by the re-home tool. Nothing of round 11 is "
     "built on it." % (x_of(AUT), int(x_of(AUT)) - 37)),
    # review: the Repair Tender re-home (Nanomorphics -> Self-Repairing Machines) is WITHDRAWN - the final plan puts
    # Self-Repairing Machines at new-grid column 162, after 155 (DECISIONS_R11 10, RR ruling).
]

# ---------------------------------------------------------------- great people names (real, dead, not in the game)
GP = [
    ('UNIT_GREAT_ENGINEER', 'Philo of Byzantium', 'Greek engineer, about 280-220 BC; Pneumatica with the automatic wine-pouring servant'),
    ('UNIT_GREAT_ENGINEER', 'Ahmad ibn Musa ibn Shakir', 'one of the three Banu Musa brothers of Baghdad, 9th century; Book of Ingenious Devices (about 850)'),
    ('UNIT_GREAT_ENGINEER', 'Pierre Jaquet-Droz', 'Swiss watchmaker, 1721-1790; the Writer, the Draughtsman and the Musician (1768-1774)'),
    ('UNIT_GREAT_ENGINEER', 'Hosokawa Hanzo Yorinao', 'Japanese mechanician of the 18th century; Karakuri Zui (1796)'),
    ('UNIT_GREAT_ENGINEER', 'Elmer Sperry', 'American inventor, 1860-1930; gyrocompass and gyroscopic stabilisers'),
    ('UNIT_SCIENTIST', 'Nicolas Minorsky', 'Russian-American engineer, 1885-1970; three-term (PID) ship-steering control (1922)'),
    ('UNIT_GREAT_ENGINEER', 'Harold Stephen Black', 'American electrical engineer, 1898-1983; negative-feedback amplifier (1927)'),
    ('UNIT_SCIENTIST', 'Harry Nyquist', 'Swedish-American engineer, 1889-1976; Nyquist stability criterion (1932)'),
    ('UNIT_GREAT_ENGINEER', 'John T. Parsons', 'American engineer, 1913-2007; numerical control of machine tools'),
    ('UNIT_SCIENTIST', 'Douglas T. Ross', 'American computer scientist, 1929-2007; the APT language for numerical control'),
    ('UNIT_GREAT_ENGINEER', 'George Devol', 'American inventor, 1912-2011; patented the programmable robot arm (Unimate)'),
    ('UNIT_GREAT_ENGINEER', 'Joseph Engelberger', 'American engineer, 1925-2015; built and sold the first industrial robots'),
]

HINTS = [
    "The Institution of Mechanical Engineers, the capstone of the Gear, needs two Automaton Workshops and two Device "
    "Maker's Workshops in your empire and makes every one of them earn more research.",
    "Self-Repairing Machines brings the Orbital Assembly Swarm, a space worker that builds open-space improvements "
    "faster than the work crews of its age.",
]

# ====================================================================================== units (MC pattern)
NSX = 'x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml'


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    """Type -> (first FULL definition, [later partial merge entries]) over the installed game's files"""
    out = {}
    for rel in R['kinds'][kind]['files']:
        if 'P2K_Multimaps_Test' in rel:
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        zdep = os.path.basename(rel).lower().startswith('zdepend')
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if not (t and t[0].text):
                    continue
                t = t[0].text.strip()
                if zdep or t in out:
                    if t in out:
                        out[t][1].append(e)
                    continue
                out[t] = (e, [])
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def X(s):
    return etree.fromstring(s.strip())


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop(el, *tags):
    for tag in tags:
        c = child(el, tag)
        if c is None:
            raise KeyError('cannot drop <%s>: not present' % tag)
        el.remove(c)


def lst(outer, inner, items):
    return X('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def effective_list(full, merges, outer):
    """a list tag of a live unit after its module merge entries (lists are united, CopyNonDefaultsFromVector)"""
    items = []
    for e in [full] + merges:
        c = child(e, outer)
        if c is not None:
            for x in c:
                if ln(x) and (x.text or '').strip() and x.text.strip() not in items:
                    items.append(x.text.strip())
    return items


UNIT_SPECS = []


def unit(t, src, tech, comment, merged_lists=()):
    full, merges = UNITS[src]
    u = strip_ns(copy.deepcopy(full))
    for outer, inner in merged_lists:          # restate what the live unit gets from module merge entries
        put(u, outer, lst(outer, inner, effective_list(full, merges, outer)))
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', tech)
    put(u, 'iCost', unit_cost(tech))
    d = dict(type=t, src=src, comment=comment, el=u, arts=[], tech=tech)
    UNIT_SPECS.append(d)
    return u


def remesh(u, art_type, late=False):
    """mesh group 0 points to the batch's own art define (its button is the unit's button)"""
    g = child(child(u, 'UnitMeshGroups'), 'UnitMeshGroup')
    put(g, 'EarlyArtDefineTag', art_type)
    if late or child(g, 'LateArtDefineTag') is not None:
        put(g, 'LateArtDefineTag', art_type)


UNITS = load_live('UnitInfo')
ARTS = load_live('UnitArtInfo')

# 1 Atomic - Mobile Machine Shop (mechanic line: Auto Electrician x94 -> Replication Mechanic x112, gap 18)
u = unit('UNIT_HZ_MOBILE_MACHINE_SHOP', 'UNIT_AUTO_ELECTRICIAN', NUC, 'clone of UNIT_AUTO_ELECTRICIAN')
put(u, 'PrereqOrBuildings', lst('PrereqOrBuildings', 'BuildingType',
                                ['BUILDING_HZ_CNC_MACHINE_SHOP', 'BUILDING_AUTO_REPAIR_SHOP']))
put(u, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', ['UNIT_REPLICATION_MECHANIC']))
put(u, 'iCombat', 34)
put(u, 'iNumHealSupport', 10)
put(u, 'HealUnitCombatTypes', X(
    '<HealUnitCombatTypes>'
    '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_MECHANICAL</UnitCombatType><iHeal>31</iHeal>'
    '<iAdjacentHeal>14</iAdjacentHeal></HealUnitCombatType>'
    '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_AIRCRAFT</UnitCombatType><iHeal>16</iHeal>'
    '<iAdjacentHeal>0</iAdjacentHeal></HealUnitCombatType>'
    '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_HEALS_AS_TECH</UnitCombatType><iHeal>11</iHeal>'
    '<iAdjacentHeal>0</iAdjacentHeal></HealUnitCombatType>'
    '</HealUnitCombatTypes>'))
UNIT_SPECS[-1]['arts'].append(('ART_DEF_UNIT_HZ_MOBILE_MACHINE_SHOP', 'ART_DEF_UNIT_AUTO_ELECTRICIAN', None))
remesh(u, 'ART_DEF_UNIT_HZ_MOBILE_MACHINE_SHOP')

# 2 Transhuman - Orbital Assembly Swarm (space worker; clone of the Magsail Worker, new grid x 143, with its merged builds)
u = unit('UNIT_HZ_ORBITAL_ASSEMBLY_SWARM', 'UNIT_MAGSAIL_WORKER', SRM,
         'clone of UNIT_MAGSAIL_WORKER (Builds and SubCombatTypes as after its module merge entries)',
         merged_lists=(('Builds', 'BuildType'), ('SubCombatTypes', 'SubCombatType')))
put(u, 'Capture', 'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM')
drop(u, 'Actions')                                  # the Magsail's asteroid capture stays the Magsail's own
put(u, 'iWorkRate', 800)       # review: on Self-Repairing Machines (x 162) it must beat the Transhuman Work Crew (700, x 158); Swarm Rigger 1000 at x 170
UNIT_SPECS[-1]['arts'].append(('ART_DEF_UNIT_HZ_ORBITAL_ASSEMBLY_SWARM', 'ART_DEF_UNIT_MAGSAIL_SHIP', None))
remesh(u, 'ART_DEF_UNIT_HZ_ORBITAL_ASSEMBLY_SWARM')

UNIT_TEXT = {
    'UNIT_HZ_MOBILE_MACHINE_SHOP': (
        'Mobile Machine Shop',
        "Armies have carried workshops with them since the age of steam. In the Second World War trucks fitted with "
        "lathes, drills, grinders and welding sets followed armoured divisions to remake broken parts near the front. "
        "Numerical control made such a shop far more capable: from October 2003 the United States Army ran Mobile "
        "Parts Hospitals in Kuwait, Iraq and Afghanistan, self-contained workshops of computer-controlled machine "
        "tools that made a replacement part from a digital drawing close to the units that needed it, and by 2008 "
        "they had made more than 77,000 parts. The Mobile Machine Shop follows an army's vehicles and keeps them "
        "running in the field.",
        "Repairs mechanical units and aircraft on its plot and next to it. Needs a CNC Machine Shop or an Auto Repair "
        "Shop in the city and the same goods as the Auto Electrician. Upgrades to the Replication Mechanic."),
    'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM': (
        'Orbital Assembly Swarm',
        "Hundreds of small robots that travel and work as one: crawlers that walk along trusses, free-flyers that "
        "carry parts and a carrier craft that recharges them. Each robot knows only its neighbours and its task, and "
        "the swarm as a whole builds solar arrays, mining stations and habitat extensions in open space faster than "
        "any crewed work ship. It goes on working when a few of its members fail, which is why engineers planning "
        "construction in orbit, from NASA's lattice-building robots onward, have turned to many small machines "
        "rather than one large one.",
        "Space worker: builds the same open-space improvements as the Magsail Worker, faster. Needs a launch site or "
        "a docking bay in the city."),
}
UNIT_ART = {
    'UNIT_HZ_MOBILE_MACHINE_SHOP': "A 1940s-style army truck with an open box body, a lathe and a milling machine "
                                   "visible inside under a canvas roof, a mechanic at work. Olive drab, steel grey "
                                   "and a warm work lamp.",
    'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM': "A cloud of dozens of small silver robots with thin legs and gold-foil bodies "
                                      "spreading out from a carrier craft around a half-built truss in space. Silver, "
                                      "gold foil and black.",
}


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema order: immediately before MapCategoryTypes
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    if is_space(e) and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return list(MY_TECHS)


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for d in UNIT_SPECS:
        name, pedia, helpt = UNIT_TEXT[d['type']]
        t = 'TXT_KEY_' + d['type']
        out += [(t, name), (t + '_PEDIA', pedia), (t + '_HELP', helpt)]
    return out


def main():
    missing = [t for t in MY_TECHS if t not in TECHS or t not in DRAFT_RR]
    if missing:
        sys.exit('techs missing from the table or the draft: %s' % missing)
    hm = os.path.join(RR, 'Modules', 'Horizons')
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    nww = sum(1 for e in SPEC if e['kind'] == 'WW')
    nnw = sum(1 for e in SPEC if e['kind'] == 'NW')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RR (round 11 "Grandeur", thread "the Gear"): mechanisms and automation - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_rr.py -->' % (nreg, nww, nnw),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(hm, 'Horizons_RR_CIV4BuildingInfos.xml'), '\n'.join(xml))

    ux = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, round 11, batch RR: two units of the Gear. Every unit is a copy of a live unit of the '
          'same role with a short list of edits (staging/RR/notes_RR.md) and reuses a live model; generated by '
          '_work/gen_rr.py -->',
          '<Civ4UnitInfos xmlns="%s">' % NSX, '\t<UnitInfos>']
    for d in UNIT_SPECS:
        ux.append('\t\t<!-- %s: %s -->' % (UNIT_TEXT[d['type']][0], d['comment']))
        ser(d['el'], 2, ux)
    ux += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(hm, 'Horizons_RR_CIV4UnitInfos.xml'), '\n'.join(ux))

    ax = ['<?xml version="1.0" encoding="utf-8"?>',
          '<!-- Horizons module, round 11, batch RR: unit art defines. Every model, animation and shadow is a live one; '
          'new are the Type and the Button -->',
          '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for d in UNIT_SPECS:
        for at, asrc, scale in d['arts']:
            a = strip_ns(copy.deepcopy(ARTS[asrc][0]))
            put(a, 'Type', at)
            put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % d['type'][len('UNIT_'):].lower())
            if scale:
                put(a, 'fScale', scale)
            ax.append('\t\t<!-- %s: clone of %s (model %s) -->' % (UNIT_TEXT[d['type']][0], asrc,
                                                                   (child(a, 'NIF').text or '').strip()))
            ser(a, 2, ax)
    ax += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(hm, 'Horizons_RR_CIV4ArtDefines_Unit.xml'), '\n'.join(ax))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RR_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RR, 'techs_RR.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for d in UNIT_SPECS:
        t = d['type']
        art.append('\t'.join((t[len('UNIT_'):].lower(), 'icon', '%s (unit)' % UNIT_TEXT[t][0],
                              UNIT_ART[t] + ' Unit button: one bold silhouette, readable at 64 px; no text.')))
    write(os.path.join(RR, 'art_RR.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RR, 'rehome_RR.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RR, 'gp_names_RR.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RR, 'hints_RR.json'), json.dumps(HINTS, indent=2) + '\n')

    summ = ['type\tkind\tname\ttech\tera\tcost_col\tsource\tcost\tcats']
    for e in SPEC:
        era, cc, src = TECH_INFO[e['tech']]
        summ.append('\t'.join(('BUILDING_' + e['key'], e['kind'], e['name'], e['tech'], era, str(cc), src,
                               str(cost(e)), ' '.join(e['cats']))))
    for d in UNIT_SPECS:
        era, cc, src = TECH_INFO[d['tech']]
        summ.append('\t'.join((d['type'], 'UNIT', UNIT_TEXT[d['type']][0], d['tech'], era, str(cc), src,
                               child(d['el'], 'iCost').text, ' '.join(x.text for x in child(d['el'], 'MapCategoryTypes')))))
    write(os.path.join(HERE, 'summary_RR.tsv'), '\n'.join(summ) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPECS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of %s)' % (t, TECH_INFO[t][1], TECH_INFO[t][0]))
    for t in DROPPED:
        print('NOT IN PLAN YET: %s (the plan holds %d round-11 rows; if it is final, the technology was dropped: '
              'move its content to a thread neighbour)' % (t, len(PLAN_R11)))
    spare = [d['type'] for d in PLAN_R11 if d['type'] in DRAFT_RR and d['type'] not in MY_TECHS]
    for t in spare:
        print('PLACED SPARE: %s - give it texts and one building' % t)
    for e in SPEC:
        print('  %-3s %-36s %-40s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for d in UNIT_SPECS:
        print('  UNT %-36s %-40s %6s' % (d['type'], d['tech'], child(d['el'], 'iCost').text))


if __name__ == '__main__':
    main()
