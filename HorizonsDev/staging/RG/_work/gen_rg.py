# -*- coding: ascii -*-
"""Generator for Horizons batch RG (round 11 "Grandeur"): the thread "the Guild" - crafts and the organisation of work.

    python gen_rg.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RG_CIV4BuildingInfos.xml       8 ordinary buildings (2 for space cities), 4 World Wonders,
                                                             1 National Wonder (the capstone)
  Modules\\Horizons\\Horizons_RG_CIV4UnitInfos.xml           2 units (clones of live units with short edit lists)
  Modules\\Horizons\\Horizons_RG_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RG_CIV4GameText.xml   buildings, units and the four texts of the 7 techs
  techs_RG.tsv, art_RG.tsv, rehome_RG.tsv, gp_names_RG.tsv, hints_RG.json, _work\\items_RG.tsv, _work\\diff_RG.txt
Edit here and re-run; never hand-edit the generated files. notes_RG.md is written by hand.
Pattern: round 11 batches RY / RW (themselves from round 8's CL and MB).

Prices (ROUND11_GUIDE 4.2): read at EVERY run from content\\r11\\TECH_PLAN_R11.tsv (rows thread RG, round 11:
`cost_col`), else weave\\plan_by_thread_r11.tsv; a technology not yet in the plan gets a PROVISIONAL cost_col = the
middle cost_col of the live technologies of its draft era, and one line `PROVISIONAL: <type>` is printed. House rule
at cost_col (content\\r8\\cost_levels_r8.tsv rule_REG / rule_NW / rule_WW).
"""
import collections, copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RG))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_BY_THREAD = os.path.join(R11, 'weave', 'plan_by_thread_r11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RG'
TRADITION = 'PROMOTION_HZ_TRADITION_GUILD'   # the capstone's free promotion; batch NA writes it (ROUND11_GUIDE 3.1)


def tradition_known():
    """True once the promotion exists (installed game or a staged batch's PromotionInfos). Until then the
    FreePromoTypes block is left out (DECISIONS_R11 9: the tag stays behind this switch; the reviewer turns it on
    by re-running this generator after NA is staged)."""
    if TRADITION in set(R.get('types') or []):
        return True
    stg = os.path.dirname(RG)
    for b in os.listdir(stg):
        d = os.path.join(stg, b, 'Modules', 'Horizons')
        if not os.path.isdir(d):
            continue
        for f in os.listdir(d):
            if f.endswith('PromotionInfos.xml'):
                if ('<Type>%s</Type>' % TRADITION) in io.open(os.path.join(d, f), encoding='utf-8', errors='replace').read():
                    return True
    return False


USE_TRADITION = tradition_known()


# ====================================================================================== plan / draft / prices
def read_tsv(path):
    if not os.path.isfile(path):
        return []
    lines = io.open(path, encoding='utf-8').read().splitlines()
    if not lines:
        return []
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def plan_rows():
    """round-11 rows of this thread from the plan (TECH_PLAN_R11.tsv, else weave\\plan_by_thread_r11.tsv)"""
    for path in (PLAN, PLAN_BY_THREAD):
        rows = [r for r in read_tsv(path) if r.get('thread') == THREAD and r.get('round', '11') == '11'
                and r.get('type', '').startswith('TECH_')]
        if rows:
            return dict((r['type'], r) for r in rows), path
    return {}, None


PLAN_RG, PLAN_SRC = plan_rows()
PLAN_FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
DRAFT_RG = collections.OrderedDict((r['type'], r) for r in read_tsv(DRAFT)
                                   if r.get('batch') == THREAD and r.get('priority') == 'must')
DRAFT_ALL = dict((r['type'], r) for r in read_tsv(DRAFT))
ALL_PLAN = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('type'))


def era_key(s):
    s = (s or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if s == 'STELLAR' else ('C2C_ERA_' + s)


def era_middle_cols():
    d = collections.defaultdict(list)
    for t, v in R['techs'].items():
        if v.get('enabled') and v.get('era'):
            d[v['era']].append(v['x'])
    out = {}
    for e, l in d.items():
        l.sort()
        out[e] = l[(len(l) - 1) // 2] if len(l) % 2 else (l[len(l) // 2 - 1] + l[len(l) // 2]) // 2
    return out


ERA_MID = era_middle_cols()
PROVISIONAL = []
ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
             'NANOTECH', 'TRANSHUMAN', 'STELLAR']


def our_techs():
    """the thread's technologies: the draft's must rows plus any plan row of the thread (a placed spare), in era
    order, then plan column. Before TECH_PLAN_R11.final exists a must row missing from the plan is not taken as
    dropped (DECISIONS_R11 9); after it, a must row the plan lacks is dropped (main() stops: move its content)."""
    order = list(DRAFT_RG) + [t for t in PLAN_RG if t not in DRAFT_RG]
    if PLAN_FINAL:
        order = [t for t in order if t in PLAN_RG]

    def key(t):
        row = PLAN_RG.get(t) or DRAFT_ALL[t]
        era = ERA_ORDER.index((row.get('era') or '').upper())
        x = float(PLAN_RG[t]['x_new']) if t in PLAN_RG and PLAN_RG[t].get('x_new') else None
        return (era, order.index(t) if x is None else -1, x or 0)
    return sorted(order, key=key)


def tech_cost_col(t):
    if t in PLAN_RG and PLAN_RG[t].get('cost_col'):
        return int(float(PLAN_RG[t]['cost_col']))
    if t in DRAFT_ALL:
        c = ERA_MID[era_key(DRAFT_ALL[t]['era'])]
        if t not in PROVISIONAL:
            PROVISIONAL.append(t)
        return c
    return int(R['techs'][t]['x'])             # a live technology: its frozen cost column


def levels():
    out = {}
    for r in read_tsv(LEVELS):
        if not r.get('cost_col', '').strip():
            continue
        c = int(float(r['cost_col']))
        if c not in out:
            out[c] = r
    return out


LEVELS_BY_COL = levels()


def cost(e):
    """the house rule at the most advanced cost column of PrereqTech + TechTypes"""
    col = max([tech_cost_col(e['tech'])] + [tech_cost_col(t) for t in e.get('and_techs', [])])
    return int(LEVELS_BY_COL[col][RULE[e['kind']]])


def tech_name(t):
    if t in PLAN_RG:
        return PLAN_RG[t]['name']
    if t in ALL_PLAN:
        return ALL_PLAN[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    """display names of the technologies that require t: the plan's required_by, else the draft's `to`"""
    if t in PLAN_RG:
        return [tech_name(x.split(':')[0]) for x in PLAN_RG[t].get('required_by', '').split() if x]
    names = []
    for part in DRAFT_ALL[t].get('to', '').split(';'):
        part = part.strip()
        if part:
            names.append(re.sub(r'\s*\(TECH_[A-Z0-9_]+\)\s*$', '', part))
    return names


def strategy_text(t):
    return TECHS[t][6] + '.'      # review: no "it leads to <technology>" (layout arrows, DECISIONS_R11 18)


# ====================================================================================== XML value helpers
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


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def once(pairs):
    """the ONE-TIME Properties form (flammability: PRIMER 4.1)"""
    return ('Properties', ('raw', [('Property', [('PropertyType', 'PROPERTY_' + p), ('iPropertyValue', a)]) for p, a in pairs]))


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


CO, AP, PO, FS, SM, OS, TR = ('TECH_HZ_COLLEGIA', 'TECH_HZ_ARSENAL_PRODUCTION', 'TECH_HZ_PUTTING_OUT_SYSTEM',
                              'TECH_HZ_FACTORY_SYSTEM', 'TECH_HZ_SCIENTIFIC_MANAGEMENT', 'TECH_HZ_OCCUPATIONAL_SAFETY',
                              'TECH_HZ_TELEROBOTICS')
SHIPYARDS = ['BUILDING_SHIPYARD', 'BUILDING_DRYDOCK', 'BUILDING_NAVAL_YARD']   # the live chain the Venetian Arsenal names

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[CO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3;FLAVOR_CULTURE:2', '',
    'Plutarch, Life of Numa 17.2, trans. Bernadotte Perrin (Loeb Classical Library, 1914); text checked at '
    'penelope.uchicago.edu (Thayer) 2026-11-28',
    "Rome remembered its craft associations as older than the Republic. Plutarch, writing around 100 AD, tells that "
    "King Numa divided the people by their trades into musicians, goldsmiths, carpenters, dyers, leather-workers, "
    "curriers, braziers and potters, each body with its own gatherings and rites. Under the empire every town had its "
    "collegia of smiths, builders, bakers, shippers and porters, who met in their own halls, buried their members, "
    "feasted on the days of their patron gods and spoke for their trade. The state watched them warily: under Julius "
    "Caesar, confirmed by Augustus, all but the oldest were dissolved and every new collegium needed the approval of "
    "the Senate or the emperor. In India the shreni, the guild of a trade, appears in the Jataka tales and the "
    "Arthashastra; shrenis fixed prices and wages, took deposits and paid for temples and gateways, as the ivory "
    "carvers of Vidisha did at the great stupa of Sanchi. The medieval Guilds took up the same idea: the sworn "
    "association of a craft.",
    '"He distributed them, accordingly, by arts and trades, into musicians, goldsmiths, carpenters, dyers, '
    'leather-workers, curriers, braziers, and potters." - Plutarch',
    "Collegia bring the Collegium Schola, the Fabri who build for it and the Piazzale delle Corporazioni of Ostia",
    'A small bronze plaque with a hammer, a saw and a set square in relief, hung on a red-plastered wall. Bronze, '
    'Roman red and stone grey.')
TECHS[AP] = (
    'ADVISOR_MILITARY', 'FLAVOR_PRODUCTION:5;FLAVOR_MILITARY:3;FLAVOR_GOLD:2', '',
    'Dante Alighieri, Inferno XXI 7-15, trans. Henry Wadsworth Longfellow (1867), lines 12-13 joined as one sentence; '
    'text checked at en.wikisource.org "Divine Comedy (Longfellow 1867)/Volume 1/Canto 21" 2026-11-28',
    "An arsenal, a word that came into Italian from the Arabic dar al-sina'a, the house of making, was a state works "
    "where a ruler's ships and weapons were built, stored and repaired by craftsmen in the ruler's pay. The greatest "
    "was the Arsenal of Venice, begun by tradition in 1104 and much enlarged from 1320 with the New Arsenal. Its "
    "workers, the arsenalotti, built galleys in stages from parts made and stored in advance, so that hulls could "
    "be kept ready and fitted out in haste; at its peak in the sixteenth century the Arsenal employed some sixteen "
    "thousand people. Dante, early in the fourteenth century, had already watched them in winter, boiling pitch, "
    "caulking hulls, making oars and twisting cordage. Barcelona built its royal shipyards in the thirteenth and "
    "fourteenth centuries, and the Ottoman sultans their Imperial Arsenal on the Golden Horn. The arsenals cast "
    "guns for the first gun-armed galleys, which led to Naval Cannon, and their stores of standard parts point "
    "ahead to Replaceable Parts.",
    '"One hammers at the prow, one at the stern, this one makes oars, and that one cordage twists." - Dante '
    'Alighieri',
    "Arsenal Production brings the State Arsenal, and the Venetian Arsenal belongs here",
    'A long brick shipyard shed by a canal with a half-built galley hull on a slip in front of it. Brick red, '
    'timber brown and lagoon green.')
TECHS[PO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:1', '',
    'Adam Smith, An Inquiry into the Nature and Causes of the Wealth of Nations (1776), Book I, chapter 8 "Of the '
    'Wages of Labour"; text checked at en.wikisource.org 2026-11-28',
    "Long before the factory, much of Europe's cloth was made in cottages. A merchant, called a clothier in England "
    "and a Verleger in the German lands, bought the wool, silk or flax, put it out to spinners and weavers who worked "
    "at home with their own wheels and looms, collected the yarn and the cloth, paid by the piece and sold the "
    "finished goods in distant markets. In fourteenth-century Florence the merchants of the wool guild organised a "
    "great part of the city's workers in this way; in England the clothiers of East Anglia and the West Country ran "
    "whole valleys of spinners and weavers, and in the Swiss and German lands the Verlag system spread from the "
    "sixteenth century. Families could farm and weave at once, and the countryside filled with part-time industry, "
    "which historians since the 1970s have called proto-industrialisation. The merchant's capital, not the guild, "
    "now organised the work. The silk merchants of Lyon ran such a system, in which the Jacquard Loom was invented, "
    "and the cottage weavers became the first workers of the Industrial Lifestyle.",
    '"In all arts and manufactures the greater part of the workmen stand in need of a master to advance them the '
    'materials of their work." - Adam Smith',
    "The Putting-Out System brings the Weavers' Cottages and the Guildhall of Lavenham, and Cottage Industry "
    "belongs here",
    'A bundle of raw wool and a spindle of yarn on a wooden table in front of a small cottage loom by a window. '
    'Wool cream, oak brown and window blue.')
TECHS[FS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_GOLD:2;FLAVOR_GROWTH:1', '',
    'Andrew Ure, The Philosophy of Manufactures (London, 1835), on the factory; quoted in Karl Marx, Capital vol. I '
    'ch. 15 section 4 (English trans. Moore and Aveling, 1887); text checked at marxists.org 2026-11-28',
    "The factory gathered workers under one roof, around machines driven by one source of power and kept to one "
    "timetable. John Lombe's silk mill at Derby was working by 1721, and Matthew Boulton's Soho Manufactory near "
    "Birmingham brought many metal trades into one great building from 1766. The decisive step came in 1771, when "
    "Richard Arkwright built at Cromford in Derbyshire a cotton-spinning mill driven by a water wheel, ran it day "
    "and night in two twelve-hour shifts and built houses for the workers he had to bring from outside. Mills on his "
    "model spread along the rivers of Britain, among them New Lanark in Scotland, founded in 1786. Work now began and "
    "ended by the bell and the clock, fines punished lateness, and many of the first hands were women and children. "
    "In 1835 Andrew Ure described the factory as a vast automaton of mechanical and intellectual organs. The factory "
    "made the Assembly Line possible, and its wage-workers organised the Labor Unions.",
    '"A vast automaton, composed of various mechanical and intellectual organs, acting in uninterrupted concert for '
    'the production of a common object." - Andrew Ure',
    "The Factory System brings the Mill Village and Cromford Mill",
    'A tall stone mill of many windows beside a river with a large wooden water wheel turning at its side. Gritstone '
    'grey, water blue and lamplight gold.')
TECHS[SM] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:6;FLAVOR_SCIENCE:3;FLAVOR_GOLD:2', '',
    'Frederick Winslow Taylor, The Principles of Scientific Management (1911), Introduction; text checked at '
    'en.wikisource.org (1913 printing) 2026-11-28',
    "Frederick Winslow Taylor began as a labourer in the machine shop of the Midvale Steel Works in Philadelphia in "
    "1878 and rose to its chief engineer. Convinced that nobody knew how long a task should take, he timed each "
    "motion with a stopwatch, studied tools and cutting speeds, and set a standard task and a bonus for meeting it. "
    "At Bethlehem Steel, between 1898 and 1900, he and Maunsel White found that tool steel alloyed with tungsten "
    "and heat-treated in their way could cut metal several times faster. He set out his methods in Shop Management "
    "(1903) and The Principles of Scientific Management (1911). Frank and Lillian Gilbreth broke work into its "
    "elementary motions, and in Moscow Aleksei Gastev founded the Central Institute of Labour in 1920. The system "
    "was resented as well as copied: a strike at the Watertown Arsenal led to an inquiry by Congress in 1912. From "
    "the time study grew Management as a profession and the planned production of Industrialism.",
    '"In the past the man has been first; in the future the system must be first." - Frederick Winslow Taylor',
    "Scientific Management brings the Time-Study Office and the Central Institute of Labour, the capstone of the "
    "Guild",
    'A brass stopwatch lying on a printed time-study sheet with columns of figures and a pencil. Brass, paper white '
    'and ink blue.')
TECHS[OS] = (
    'ADVISOR_GROWTH', 'FLAVOR_GROWTH:5;FLAVOR_PRODUCTION:3;FLAVOR_SCIENCE:2', '',
    'Treaty of Versailles (28 June 1919), Part XIII "Labour", Section I, preamble; text checked at the Avalon '
    'Project, avalon.law.yale.edu/imt/partxiii.asp, 2026-11-28',
    "In 1700 Bernardino Ramazzini, a physician of Modena, published On the Diseases of Workers, which described the "
    "hazards of more than fifty trades, and advised doctors to add one question to those that Hippocrates had "
    "taught: what is your occupation? Two centuries later industry had multiplied the dangers. In 1919 the peace "
    "treaty founded the International Labour Organization to set common standards of work, among them the "
    "protection of workers against sickness, disease and injury from their employment. In the United States Alice "
    "Hamilton surveyed lead and other poisons in the trades, became in 1919 the first woman on the faculty of "
    "Harvard, and published Industrial Poisons in the United States in 1925. The young women who painted luminous "
    "watch dials with radium in New Jersey and Illinois, pointing their brushes with their lips, fell ill and went "
    "to court in the 1920s, and their cases set the first limits for radium in the body. Inspectors, hard hats and "
    "exposure limits followed, and the safe handling of radiation in Nuclear Power and the occupational medicine of "
    "Modern Health Care rest on them.",
    '"An improvement of those conditions is urgently required: as, for example, by the protection of the worker '
    'against sickness, disease and injury arising out of his employment." - Treaty of Versailles',
    "Occupational Safety brings the Safety Inspectorate and the International Labour Office",
    'A yellow hard hat resting on a folded pair of work gloves in front of a green first-aid cross. Safety yellow, '
    'leather brown and green.')
TECHS[TR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:4;FLAVOR_GROWTH:1', '',
    'Norbert Wiener, "Some Moral and Technical Consequences of Automation", Science 131 (1960); the sentence as quoted '
    'in "Revolt of the Machines", Time 75 no. 2 (11 January 1960) (en.wikiquote.org "Norbert Wiener", checked '
    '2026-11-28; the Science page not seen)',
    "Telerobotics is work done by a machine that a person directs from a distance. It began in the late 1940s with "
    "master-slave manipulators that let laboratory workers handle radioactive material behind thick shielding. "
    "Space made distance itself the problem. On 17 November 1970 the Soviet rover Lunokhod 1 rolled onto the Mare "
    "Imbrium and was driven from a control centre near Simferopol in the Crimea by a crew who saw its television "
    "pictures a few seconds late; in eleven lunar days it covered about ten and a half kilometres. The arms of the "
    "International Space Station, Canadarm2 and the two-armed Dextre, are worked by astronauts on board and by "
    "controllers on the ground. "
    "Because light needs seconds to reach the Moon and minutes to reach Mars, distant machines are given goals and "
    "carry them out alone while people supervise them. Lunar Manufacturing and In-Space Assembly are planned on "
    "this basis.",
    '"By the very slowness of our human activities, our effective control of our machines may be nullified." - '
    'Norbert Wiener',
    "Telerobotics brings the Teleoperation Deck and the Supervisory Control Room for space cities and the "
    "Telerobotic Rover for the Moon",
    'A white robotic arm with a gripper reaching over a grey cratered lunar surface, a blue Earth small in the black '
    'sky. White, regolith grey and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity modifiers
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Collegia (Classical)
B(key='HZ_COLLEGIUM_SCHOLA', kind='REG', name='Collegium Schola', tech=CO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1, 0, 1)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('CRIME', -3)], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+2 production, +1 gold, +1 culture, 1 Engineer slot, crime -3; trains the Fabri',
  pedia="A Roman craft association met in a house of its own, the schola. The remains at Ostia and Pompeii show what "
        "such a house held: a hall with couches where the members dined together on the feast days of their patron "
        "god, a shrine with statues of the emperors and patrons who protected them, rooms for business, and lists of "
        "members cut in stone, ranked from patrons and masters down to the ordinary members of the trade. Members "
        "paid an entrance fee and monthly dues, which bought them a funeral and a place in the association's tomb, "
        "as the rules of a burial society at Lanuvium, inscribed in 136 AD, set out. In the schola the craft kept "
        "its customs and its standing, looked after its own and taught the young the ways of the trade.",
  strategy="The meeting house of a craft association adds production, gold and culture and a place for an engineer. "
           "Only a city with one can train the Fabri, and the Piazzale delle Corporazioni needs one.",
  icon='A small Roman hall with a pillared porch and a bronze plaque over the door, couches visible inside. Roman '
       'red plaster, white marble and bronze.',
  splash=None)

B(key='HZ_PIAZZALE_CORPORAZIONI', kind='WW', name='Piazzale delle Corporazioni', tech=CO, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('bWater', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COLLEGIUM_SCHOLA']))],
  eff=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25), ('CommerceChanges', commerce(5, 0, 4)),
       ('YieldChanges', yields(0, 2)), ('iHappiness', 1)],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+1 trade route, +25 percent trade route yield, +5 gold, +4 culture, +2 production, +1 happy, Great '
          'Merchant points, tourism 3; coastal, needs pop 6 and a Collegium Schola',
  pedia="Behind the theatre of Ostia, the port of Rome at the mouth of the Tiber, a long colonnade enclosed a square "
        "with a temple in its middle. Along it ran some sixty small rooms, the offices of the associations of "
        "shippers and merchants who brought grain, oil and other goods to the capital. In front of each office a "
        "black-and-white mosaic in the pavement announced who worked there, with ships, sea creatures and the "
        "names of the associations. The square was rebuilt in the second century AD, when Rome lived on the grain "
        "fleets, and housed the offices of some forty guilds. Officials of the grain supply, "
        "shipowners and traders met here, and theatre-goers passed through before and after the plays. The square "
        "is open today, and its pavement can still be read like a directory of the trading companies of the empire.",
  strategy="The guild square of Rome's port brings an extra trade route, richer trade, gold and Great Merchants. It "
           "must be built on the coast in a city with a Collegium Schola.",
  icon='A black-and-white Roman floor mosaic of a sailing ship between two dolphins, framed by a strip of colonnade. '
       'Black, white and warm stone.',
  splash='Ostia in the second century AD: a sunlit square enclosed by a long brick colonnade, small offices opening onto it, a '
         'temple with columns in the middle and the back of a theatre beyond; merchants in tunics talk over wax '
         'tablets above black-and-white mosaics of ships in the pavement. Brick red, white marble and blue sky.')

# ------------------------------------------------------------------ Arsenal Production (Medieval)
B(key='HZ_STATE_ARSENAL', kind='REG', name='State Arsenal', tech=AP, adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 1),
  gates=[('bWater', 1), ('PrereqOrBuildings', blist(SHIPYARDS))],
  eff=[('YieldChanges', yields(0, 2)), ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 20)])),
       ('iMilitaryProductionModifier', 10)],
  once=[('FLAMMABILITY', 5)], flav=[('MILITARY', 4), ('PRODUCTION', 4)], power=3,
  summary='+2 production, +20 percent production of ships, +10 percent military production, flammability +5 (once); '
          'coastal, needs a Shipyard, Drydock or Naval Yard',
  pedia="Wherever a state kept a fleet it needed a place where ships, guns and stores could be made and kept under "
        "its own control. A state arsenal gathered shipwrights, caulkers, oar makers, rope makers, smiths and gun "
        "founders behind one wall, paid them from the treasury and kept stocks of seasoned timber, cordage, sails and "
        "fittings, so that a fleet could be built or repaired at short notice. Barcelona's royal shipyards, the "
        "Drassanes, were built in the thirteenth and fourteenth centuries; the Ottoman sultans enlarged their arsenal "
        "on the Golden Horn, and later states built the great naval dockyards of Toulon, Portsmouth and Kronstadt. "
        "In such places the work was divided among many crafts and timed to the needs of the state long before the "
        "first factory.",
  strategy="A state works for the fleet builds ships and soldiers faster. It needs a coast and a shipyard, and its "
           "stores of pitch and timber burn easily.",
  icon='A walled waterside works with a tall gate, a crane and a ship hull on a slip inside. Brick red, timber brown '
       'and harbour blue.',
  splash=None)

# ------------------------------------------------------------------ Putting-Out System (Renaissance)
B(key='HZ_WEAVERS_COTTAGES', kind='REG', name="Weavers' Cottages", tech=PO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqBonuses', bonuses(['BONUS_WOOL', 'BONUS_COTTON', 'BONUS_SILK', 'BONUS_FLAX']))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(3, 0, 1))],
  flav=[('GOLD', 4), ('PRODUCTION', 3)],
  summary='+2 production, +3 gold, +1 culture; needs wool, cotton, silk or flax',
  pedia="Under the putting-out system the loom stood in the home. In the wool and silk districts of Europe whole "
        "villages lived from spinning and weaving: the women and children carded and spun, the men wove, and the "
        "household divided its time between the fields and the loom as the seasons allowed. In the Pennine valleys "
        "of Yorkshire and Lancashire the handloom weavers of the eighteenth and early nineteenth centuries built "
        "stone cottages with long rows of windows in the top storey, to give the loom as much light as possible, and "
        "many still stand. Every week or two the weaver carried the finished pieces to the clothier or his agent, was "
        "paid by the piece and took home new yarn. The cottages made the merchant rich and freed the weaver from the "
        "guild, but also from any protection when trade was bad.",
  strategy="Spinning and weaving at home earns gold and some production wherever wool, cotton, silk or flax is at "
           "hand. The Guildhall of Lavenham needs it in the city.",
  icon='A row of two-storey stone cottages with long bands of small windows on the upper floor, a loom glimpsed '
       'inside. Gritstone grey, slate and warm window light.',
  splash=None)

B(key='HZ_LAVENHAM_GUILDHALL', kind='WW', name='Lavenham Guildhall', tech=PO, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_WEAVERS_COTTAGES']))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(6, 0, 6))] + culture_doubling(1) +
      [('YieldModifiers', yields(0, 10))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 4)], flav=[('GOLD', 5), ('CULTURE', 4)], nuke=True,
  summary='+2 happy, +6 gold, +6 culture (doubles), +10 percent production, Great Merchant points, tourism 4; needs '
          "pop 6 and Weavers' Cottages",
  pedia="Lavenham in Suffolk grew rich in the fifteenth and early sixteenth centuries from its blue broadcloth, spun "
        "and woven in the cottages around it for clothiers such as the Spring family and sold across Europe. By the "
        "late fifteenth century the small town paid more tax than much larger places such as York and Lincoln. In "
        "1529 the religious guild of Corpus Christi, the most important of four guilds formed by its merchant families, built a timber-framed guildhall "
        "overlooking the market place, its oak frame richly carved. Fortune soon turned: the Reformation swept away "
        "the religious guilds, and the lighter, cheaper cloth woven by Dutch refugees in Colchester took Lavenham's "
        "markets, so that by 1600 its trade was gone. Because nobody could afford to rebuild, the medieval town "
        "survived, and its guildhall, a prison by 1689 and a workhouse from 1787, has belonged to the National "
        "Trust since 1951.",
  strategy="The guildhall of a cloth town brings lasting culture, gold, contentment and Great Merchants. It needs "
           "Weavers' Cottages in the city.",
  icon='A white timber-framed medieval hall with dark oak beams and a carved corner post on a market square. White '
       'lime, dark oak and red tile.',
  splash="Lavenham in the 1530s: a timber-framed guildhall of dark oak beams and white plaster stands over a sloping "
         "market square, where a clothier in a fur-trimmed gown inspects bolts of blue cloth carried in by weavers, "
         "and a church tower rises behind the crooked houses. Oak brown, white plaster and woad blue.")

# ------------------------------------------------------------------ Factory System (Renaissance)
B(key='HZ_MILL_VILLAGE', kind='REG', name='Mill Village', tech=FS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 3)), ('iHappiness', 1)],
  props=[('CRIME', -5)], flav=[('PRODUCTION', 5), ('GROWTH', 2)],
  summary='+3 production, +1 happy, crime -5',
  pedia="A water-powered mill had to stand where a river fell fast, often far from any town, and its owner had to "
        "bring his workers to it. From the 1770s Richard Arkwright built North Street and other rows of stone "
        "houses at Cromford, among the first housing ever built for industrial workers; David Dale and later "
        "Robert Owen ran New Lanark as a village with a school, a store and rules of its own. A mill village gave a "
        "family a house, work and often a chapel, school and shop, but all of it belonged to the employer, who could "
        "take it away with the job. These were the first company towns, a pattern repeated in the model villages "
        "and mill towns of the next century, from Yorkshire to New England.",
  strategy="Houses beside the mill keep workers close and content and add production. Two of them are needed for "
           "the Central Institute of Labour, and Cromford Mill needs one in its city.",
  icon='A row of three-storey stone terrace houses with a mill chimney and roof behind them. Gritstone grey, slate '
       'blue and green.',
  splash=None)

B(key='HZ_CROMFORD_MILL', kind='WW', name='Cromford Mill', tech=FS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('bRiver', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MILL_VILLAGE']))],
  eff=[('YieldModifiers', yields(0, 25)), ('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(4, 2))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 2)], flav=[('PRODUCTION', 6), ('GOLD', 2)], nuke=True,
  summary='+25 percent production, +4 production, +4 gold, +2 research, Great Engineer points, tourism 2; needs a '
          'river, pop 7 and a Mill Village',
  pedia="In 1769 Richard Arkwright, a barber and wig maker from Preston, patented a spinning machine driven by "
        "power, later called the water frame. In 1771 he built at Cromford in Derbyshire, where a drainage channel "
        "from the lead mines and the Bonsall Brook gave water all year round, a cotton mill turned by a water wheel. "
        "From 1772 it ran day and night in two twelve-hour shifts. He began with about two hundred workers, more than "
        "the district could supply, and built houses for the families he brought in; most of the hands were women "
        "and children, the youngest seven years old. Arkwright licensed his system and built further mills, and his "
        "methods spread across Britain and to the United States. The mills of the Derwent valley became a World "
        "Heritage Site in 2001.",
  strategy="The first successful cotton-spinning factory makes its city a powerhouse of production and Great "
           "Engineers. It needs a river and a Mill Village.",
  icon='A tall plain stone mill five storeys high with rows of windows, a water wheel and a stream at its foot. '
       'Gritstone grey, water blue and green.',
  splash="Derbyshire in the 1770s: at dusk in a steep green valley a long stone mill of many storeys glows from every "
         "window as the night shift begins, water pours over a great wheel at its side, and women and children with "
         "shawls walk up from a row of new stone cottages. Stone grey, lamplight gold and evening blue.")

# ------------------------------------------------------------------ Scientific Management (Industrial)
B(key='HZ_TIME_STUDY_OFFICE', kind='REG', name='Time-Study Office', tech=SM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 3)], flav=[('PRODUCTION', 5), ('SCIENCE', 2)],
  summary='+10 percent production, +3 research, education 3',
  pedia="The time-study office was where Taylor's system was run. Engineers and clerks with stopwatches and printed "
        "forms broke each job into its elements, timed good workers at each of them, added allowances for rest and "
        "delay, and set the standard time for every task. A planning room worked out the order of jobs and sent "
        "written instruction cards to the shop floor, where specialised foremen saw to speed, quality and repairs, "
        "and pay was tied to output through piece rates and bonuses. The method raised output in many works, and it "
        "also met strikes and protests from workers who saw their skill taken from them and their pace set by "
        "others. Its charts and forms lived on in the planning and personnel departments of the twentieth century.",
  strategy="Measuring every task raises the city's production and adds research. Two of them are needed for the "
           "Central Institute of Labour.",
  icon='A desk with a stopwatch, a clipboard of ruled time sheets and an adding machine under a green-shaded lamp. '
       'Brass, paper white and lamp green.',
  splash=None)

B(key='HZ_CAPSTONE_GUILD', kind='NW', name='Central Institute of Labour', tech=SM, adv='ADVISOR_ECONOMY',
  capstone='GUILD', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_MILL_VILLAGE', 2), ('BUILDING_HZ_TIME_STUDY_OFFICE', 2)]))],
  # review: trimmed to the capstone rule exactly (1.5 x own iCost 1740 x Industrial median 5.63 = 14.7; was 50.0): 14.8
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 580 + 2 x 870 = 4640; target 1.5 x 4640 x 5.63 /
  # 1000 = 39.2; Mill Village +1 -> +3 gold, Time-Study Office +1 -> +3 research, education 4 -> 14: value 38.8
  eff=[('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_MILL_VILLAGE', (3, 0, 0)),
                                               ('BUILDING_HZ_TIME_STUDY_OFFICE', (0, 3, 0))]))],
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('EDUCATION', 14)], flav=[('PRODUCTION', 6), ('SCIENCE', 3)], nuke=False,
  summary='capstone: every Mill Village +3 gold, every Time-Study Office +3 research; '
          'Great Engineer points, education 14, Tradition of the Guild for '
          'units trained here; needs 2 Mill Villages and 2 Time-Study Offices',
  pedia="In 1920 Aleksei Gastev, a metalworker, revolutionary and poet, founded the Central Institute of Labour in "
        "Moscow with the encouragement of Lenin. It set out to study work scientifically and to teach the millions "
        "of new industrial workers the right movements for their tasks: in its workshops trainees practised striking "
        "with a hammer or cutting with a chisel under recording instruments until each motion was exact and "
        "economical. The institute trained instructors, wrote standard methods for many trades, and from 1928 "
        "audited factories and advised them on the organisation of their work through an enterprise of its own. "
        "Gastev called it his last work of art. Like the time-study offices of the West it was meant as a national "
        "school of work. Gastev himself was arrested during the purges and shot in 1939.",
  strategy="The capstone of the Guild makes every Mill Village and Time-Study Office you own earn more and gives "
           "units trained in its city the Tradition of the Guild. It needs two of each in your empire.",
  icon='A plain constructivist building with large windows and a giant hammer and chisel emblem on its front. '
       'Concrete grey, red and black.',
  splash="Moscow in the 1920s: in a bright workshop with tall factory windows, rows of young workers in overalls "
         "strike chisels with hammers at long benches in the same rhythm, while an instructor watches a recording "
         "drum and a stopwatch and a red banner hangs on the wall. Concrete grey, overall blue and red.")

# ------------------------------------------------------------------ Occupational Safety (Atomic)
B(key='HZ_SAFETY_INSPECTORATE', kind='REG', name='Safety Inspectorate', tech=OS, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iHealth', 2), ('iHappiness', 1), ('YieldChanges', yields(0, 1))],
  once=[('FLAMMABILITY', -10)], props=[('DISEASE', -5)], flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  summary='+2 health, +1 happy, +1 production, disease -5, flammability -10 (once)',
  pedia="The first factory inspectors were four men appointed in Britain under the Factory Act of 1833 to watch over "
        "thousands of mills. In the twentieth century inspection grew into a profession with a science behind it. "
        "Inspectors visited works, mines and building sites, checked the guards on machines, ventilation, dust, "
        "noise and chemicals, investigated accidents and could order dangerous work to stop. Industrial hygienists "
        "measured what workers breathed and absorbed and set limits for each substance; safety engineers designed "
        "guards, harnesses, helmets and safe procedures, and accident statistics showed where they were most "
        "needed. Where inspection was strong, deaths and injuries at work fell steeply over the century even as "
        "industry grew.",
  strategy="Inspectors and their rules make work safer, so the city is healthier, calmer and less prone to fire. The "
           "International Labour Office needs one in its city.",
  icon='A clipboard checklist with ticks, a yellow hard hat and a pair of safety goggles on top. Safety yellow, '
       'paper white and steel grey.',
  splash=None)

B(key='HZ_INTERNATIONAL_LABOUR_OFFICE', kind='WW', name='International Labour Office', tech=OS,
  adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SAFETY_INSPECTORATE']))],
  eff=[('iGlobalHealth', 1), ('iGlobalHappiness', 1), ('CommerceChanges', commerce(0, 4, 6))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 3)], flav=[('GROWTH', 5), ('CULTURE', 3)], nuke=True,
  summary='+1 health and +1 happy in every city, +4 research, +6 culture, Great Statesman points, tourism 3; needs pop '
          '10 and a Safety Inspectorate',
  pedia="The International Labour Organization was created in 1919 by the peace treaty that ended the First World "
        "War, on the principle that a lasting peace needs social justice, and it was the first international body in "
        "which governments, employers and workers each had a voice. Its secretariat, the International Labour "
        "Office, worked at first in London and moved to Geneva in 1920. In 1926, under its first director, the "
        "French socialist Albert Thomas, it moved into a headquarters built for it on the shore of Lake Geneva to "
        "the design of Georges Epitaux. From there it prepared the conventions on hours of work, the minimum age of "
        "workers, night work and safety that member states adopted and reported on. The building served the Office "
        "until the 1970s and now houses the World Trade Organization; in 1969 the ILO received the Nobel Peace Prize.",
  strategy="The world's labour office makes every one of your cities healthier and more content and brings Great "
           "Statesmen. It needs a Safety Inspectorate.",
  icon='A long pale stone palace-like office building with a hipped roof beside a lake with trees. Pale stone, slate '
       'and lake blue.',
  splash="Geneva in 1926: a long, pale stone office building with a steep slate roof stands among trees on the shore "
         "of a calm blue lake, delegates in dark suits climb its front steps, and snow-capped mountains rise beyond "
         "the water. Pale stone, slate grey and lake blue.")

# ------------------------------------------------------------------ Telerobotics (Nanotech): space cities
B(key='HZ_TELEOPERATION_DECK', kind='REG', name='Teleoperation Deck', tech=TR, adv='ADVISOR_ECONOMY', cats=SPACE,
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(4, 6)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  flav=[('PRODUCTION', 6), ('SCIENCE', 2)],
  cap='R9 ordinary Nanotech: production 8 of 10, commerce 10 of 40, happy+health 0 of 4, 1 of 2 slots, no percent '
      'modifier, no food, no per-citizen effect',
  summary='space: +8 production, +4 gold, +6 research, 1 Engineer slot',
  pedia="From a deck inside the habitat, operators wearing displays and force-feedback gloves run machines that work "
        "outside: mining rigs on a nearby moon, cutters and welders on the truss yards, tugs that bring in raw "
        "material. Close to home the light delay is short enough for direct control; for farther sites the machines "
        "are told what to do and do it alone, with people watching and stepping in. One operator can keep several "
        "machines busy without ever wearing a pressure suit, and the habitat's industry grows without the risk and "
        "cost of crews outside.",
  strategy="Operators who run machines outside the habitat add production, gold and research and a place for an "
           "engineer. The Supervisory Control Room needs it in the city.",
  icon='A row of operator seats facing curved screens that show a robot arm cutting rock, a dark window onto space '
       'above. Console blue, white and black.',
  splash=None)

B(key='HZ_SUPERVISORY_CONTROL_ROOM', kind='REG', name='Supervisory Control Room', tech=TR, adv='ADVISOR_SCIENCE',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_TELEOPERATION_DECK']))],
  eff=[('YieldChanges', yields(0, 4)), ('YieldModifiers', yields(0, 3)), ('CommerceChanges', commerce(0, 12)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 4)],
  cap='R9 ordinary Nanotech: production 4 of 10, one percent modifier (production 3 of 3), commerce 12 of 40, 1 of 2 '
      'slots, no food, no per-citizen effect',
  summary='space: +4 production, +3 percent production, +12 research, 1 Scientist slot; needs a Teleoperation Deck',
  pedia="In supervisory control, a way of working that the engineer Thomas Sheridan made central to telerobotics, a "
        "person sets goals for machines that carry them out with their own sensors and programs, stepping in only "
        "when something goes wrong. In a large habitat a control room of this kind watches hundreds of telerobots "
        "across the nearby worlds at once, hands out tasks, schedules repairs and learns from every failure. Its "
        "staff are planners rather than drivers, and its records are the best guide to what the machines can be "
        "trusted to do alone.",
  strategy="Supervising many machines at once adds research and a little production and a place for a scientist. "
           "It needs a Teleoperation Deck.",
  icon='A dim control room with a wall map of a moon dotted with glowing robot markers and two people at a desk. '
       'Navy, amber and white.',
  splash=None)

# ---------------------------------------------------------------- units (deep copy of a live unit + edits)
# Clones take the UNION of every live entry's Builds (round-10 batches add builds to the live workers by merge
# entries; a clone of the core entry alone would lack them).
UNITS = [
    dict(t='UNIT_HZ_FABRI', name='Fabri', src='UNIT_WORKER', tech=CO, cats=EARTH, cost=200, upkeep=2,
         edits=dict(iWorkRate=225), upg=['UNIT_WORKER_INDUSTRIAL'], gate=['BUILDING_HZ_COLLEGIUM_SCHOLA'],
         # review (DECISIONS_R11 15): batch WN's LAND builds whose technology the Fabri's window (x45 to Nitroglycerin
         # x83) reaches - Summer Pasture x34, Village Tank (Irrigation x27), Tuntian x58, Saltpetre Beds (Gunpowder
         # x62); Cattle Ranch (Ranching x94) and Polder (Coastal Engineering x116) lie beyond it
         wn_builds=['BUILD_HZ_SUMMER_PASTURE', 'BUILD_HZ_VILLAGE_TANK', 'BUILD_HZ_TUNTIAN', 'BUILD_HZ_SALTPETRE_BEDS'],
         art_src='ART_DEF_UNIT_WORKER', scale=1.0,
         neighbours='Worker x19 (90 hammers, work rate 150); Dog Worker x25 (120, 225); Road Builders x36 (170, 200); '
                    'Assarters x48 (210, 240) -> Industrial Era Worker x75 (600, 300)',
         pedia="The fabri were the craftsmen of Rome who worked in wood, stone and metal, and the collegium fabrum, "
               "the association of builders and carpenters, was one of the largest in every Roman town. Its members "
               "built houses, roofs, bridges, ships and siege works, and inscriptions from Ostia, Rome and the towns "
               "of Italy and the provinces record their officers, patrons and dinners. In many provincial towns the "
               "builders' collegium, often together with the rag-dealers, also served as the fire brigade, since its "
               "members had the tools and the skill to pull down burning buildings. When Pliny the Younger, governor "
               "of Bithynia, asked the emperor Trajan to allow a collegium of builders of no more than one hundred "
               "and fifty men as a fire brigade for Nicomedia after a great fire, Trajan refused, fearing that any "
               "such association would soon become a political club.",
         help="Builders of a Roman craft association: a worker that works faster than the Worker. It can only be "
              "trained in a city with a Collegium Schola, and it upgrades to the Industrial Era Worker.",
         brief='Two Roman builders in short tunics, one carrying a timber beam on his shoulder, the other an adze and '
               'a set square. Tunic brown, timber and stone grey.'),
    dict(t='UNIT_HZ_TELEROBOTIC_ROVER', name='Telerobotic Rover', src='UNIT_LUNAR_WORKER', tech=TR,
         cats=['MAPCATEGORY_LUNAR'], cost=1600, upkeep=1, edits=dict(iWorkRate=400, iMoves=2), gate=None,
         # review: Telerobotics landed at x151, after the Lunar Worker (x132): the edge would hide the rover at once
         # (CvCity.cpp 2301); it is a sidegrade without upgrade now, like the live Lunar Bulldozer (no upgrade)
         upg=[], art_src='ART_DEF_UNIT_LUNAR_ROVER', scale=1.0, single=True,
         neighbours='Lunar Bulldozer x125 (1700 hammers, work rate 400, no upgrade); Lunar Worker x132 (2000, 500, '
                    'needs a Lunar Droid Factory)',
         pedia="Lunokhod 1, landed by Luna 17 on the Mare Imbrium on 17 November 1970, was the first robot driven "
               "across another world. A crew at a control centre near Simferopol in the Crimea steered it from "
               "television pictures that reached them seconds late, judging each move before the rover made it. "
               "Built for three months, it worked for eleven lunar days and covered about ten and a half "
               "kilometres, and Lunokhod 2 followed in 1973. A telerobotic rover of a lunar colony works in the "
               "same way: it grades roads, digs and heaps regolith and sets up equipment while its operators stay "
               "safe indoors, in the colony or on Earth. It needs neither air nor food, and when it breaks down "
               "nobody is hurt.",
         help="A tele-operated machine for the Moon: it builds lunar improvements as the Lunar Worker does, a little "
              "more slowly, but needs no Lunar Droid Factory. It does not upgrade.",
         brief='A low eight-wheeled lunar rover with a tub-shaped body, a hinged lid of solar cells and camera eyes on '
               'the front, on grey regolith. Silver, regolith grey and black.'),
]

# ---------------------------------------------------------------- re-home proposals (verdicts: notes_RG.md 5)
REHOME = [
    ('BUILDING_VENETIAN_ARSENAL', 'building', 'TECH_GUNPOWDER', AP,
     'REVIEW (final plan): tools/rehome_check_r11.py VERDICT SAFE-EARLIER, column 51 -> 49.5, nothing stranded; '
     'accepted (DECISIONS_R11 10). The Venetian Arsenal (core World Wonder) IS the subject of Arsenal Production. rehome_check.py does not know '
     'round-11 technologies (exit: unknown technology TECH_HZ_ARSENAL_PRODUCTION); run against TECH_COMPASS, the '
     'plan\'s OR prerequisite of Arsenal Production (cost column 49 = the plan\'s cost_col): VERDICT: SAFE-EARLIER '
     '(51 -> 49, EARLIER by 2, nothing stranded; GreatPeopleUnitType restated by the tool; other references '
     'BUILDING_CULTURE_ROMAN BuildingProductionModifiers and CIVIC_PACIFISM BuildingHappinessChanges, not stranded). '
     'Plan cell x57 = the live column of Gunpowder (57): the wonder arrives at the same column. iCost 2460 stays.'),
    ('BUILDING_COTTAGE_INDUSTRY', 'building', 'TECH_REPLACEABLE_PARTS', PO,
     'REVIEW (final plan): tools/rehome_check_r11.py VERDICT SAFE-EARLIER, column 59 -> 49.5, nothing stranded; '
     'accepted (DECISIONS_R11 10). Cottage Industry (core building) IS the putting-out system. Run against TECH_BANKING (the plan\'s AND '
     'prerequisite of Putting-Out System, cost column 48): VERDICT: SAFE-EARLIER (59 -> 48, nothing stranded; it '
     'waits for its Foundry, cost column 52). VERDICT (manual): the plan of 2026-11-28 05:23 puts Putting-Out System '
     'at x60, cost column 49: EARLIER by 10, inside the -15 limit. Its ObsoleteTech '
     '(Nanotechnology -> Manufacturing Plant) stays; iCost 555 stays.'),
]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_GREAT_ENGINEER', 'John Lombe', 'English silk throwster, 1693-1722; the water-powered silk mill at Derby (working by 1721)'),
    ('UNIT_GREAT_ENGINEER', 'Matthew Boulton', 'English manufacturer, 1728-1809; the Soho Manufactory near Birmingham (1766)'),
    ('UNIT_MERCHANT', 'David Dale', 'Scottish merchant and mill owner, 1739-1806; founded New Lanark with Arkwright (1786)'),
    ('UNIT_GREAT_STATESMAN', 'Robert Owen', 'Welsh manufacturer and reformer, 1771-1858; ran New Lanark from 1800, factory reform'),
    ('UNIT_GREAT_ENGINEER', 'Frederick Winslow Taylor', 'American engineer, 1856-1915; The Principles of Scientific Management (1911)'),
    ('UNIT_GREAT_ENGINEER', 'Frank Bunker Gilbreth', 'American engineer, 1868-1924; motion study'),
    ('UNIT_GREAT_ENGINEER', 'Aleksei Gastev', 'Russian engineer and poet, 1882-1939; founded the Central Institute of Labour (1920)'),
    ('UNIT_DOCTOR', 'Bernardino Ramazzini', 'Italian physician, 1633-1714; De Morbis Artificum Diatriba (1700)'),
    ('UNIT_DOCTOR', 'Alice Hamilton', 'American physician, 1869-1970; industrial toxicology, first woman on the Harvard faculty (1919)'),
    ('UNIT_GREAT_STATESMAN', 'Albert Thomas', 'French socialist, 1878-1932; first Director of the International Labour Office (1919-1932)'),
]

HINTS = [
    "The Central Institute of Labour, the capstone of the Guild, needs two Mill Villages and two Time-Study Offices in "
    "your empire, and then makes every one of them earn more.",
    "The Fabri, the fastest workers of the Classical age, can only be trained in a city with a Collegium Schola.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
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
    if e.get('capstone') and USE_TRADITION:      # schema order: FreePromoTypes immediately before MapCategoryTypes
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('capstone'):      # review: as the installed round-8 capstone BUILDING_HZ_CAPSTONE_BELL
        L.append(('bForceNoPrereqScaling', 1))
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    if is_space(e) and e['kind'] == 'REG':
        s = (1, 1, 1, 1)
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 20 if is_space(e) else 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['once']:
        L.append(once(e['once']))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


# ====================================================================================== EMIT: units (lxml)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, want):
    """Type -> [(file, element)] for the wanted Types: every entry (full ones and zDepend merge entries) in load order"""
    out = collections.defaultdict(list)
    for rel in R['kinds'][kind]['files']:
        p = os.path.join(MOD, rel)
        if not os.path.isfile(p):
            continue
        root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in want:
                    out[tt[0].text.strip()].append((rel, e))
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
        raise KeyError('<%s> not in clone and no anchor given' % tag)
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def full_entry(entries):
    for rel, e in entries:
        if not os.path.basename(rel).lower().startswith('zdepend') and child(e, 'Domain') is not None:
            return e
    raise KeyError('no full entry')


def union_builds(entries):
    seen = []
    for rel, e in entries:
        b = child(e, 'Builds')
        if b is None:
            continue
        for c in b:
            if ln(c) == 'BuildType' and c.text and c.text.strip() not in seen:
                seen.append(c.text.strip())
    return seen


def art_type(r):
    return 'ART_DEF_' + r['t']


def build_unit(r, live):
    entries = live[r['src']]
    src = strip_ns(copy.deepcopy(full_entry(entries)))
    u = copy.deepcopy(src)
    t = r['t']
    put(u, 'Type', t)
    if child(u, 'Capture') is not None:
        put(u, 'Capture', t)
    put(u, 'MapCategoryTypes', X('<MapCategoryTypes>%s</MapCategoryTypes>'
                                 % ''.join('<MapCategoryType>%s</MapCategoryType>' % c for c in r['cats'])))
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    if child(u, 'Strategy') is not None:
        u.remove(child(u, 'Strategy'))
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    upg = X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg']))
    if r['upg']:
        put(u, 'UnitUpgrades', upg, after='Advisor')
    elif child(u, 'UnitUpgrades') is not None:      # review: a unit without upgrade targets (the rover)
        u.remove(child(u, 'UnitUpgrades'))
    b = union_builds(entries) + [x for x in r.get('wn_builds', []) if x not in union_builds(entries)]
    if b:
        put(u, 'Builds', X('<Builds>%s</Builds>' % ''.join('<BuildType>%s</BuildType>' % x for x in b)))
    if r['gate']:
        put(u, 'PrereqAndBuildings', X('<PrereqAndBuildings>%s</PrereqAndBuildings>'
                                       % ''.join('<BuildingType>%s</BuildingType>' % x for x in r['gate'])),
            after='Builds')
    elif child(u, 'PrereqAndBuildings') is not None:
        u.remove(child(u, 'PrereqAndBuildings'))
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iCost', r['cost'])
    put(u, 'iBaseUpkeep', r['upkeep'])
    for k, v in r['edits'].items():
        put(u, k, v)
    mg = child(u, 'UnitMeshGroups')
    if r.get('single'):           # one vehicle on screen, not a crew of three
        for tg in ('iGroupSize', 'iMeleeWaveSize'):
            put(mg, tg, 1)
    groups = [g for g in mg if ln(g) == 'UnitMeshGroup']
    for g in groups:
        if r.get('single'):
            put(g, 'iRequired', 1)
        for tg in ('EarlyArtDefineTag', 'MiddleArtDefineTag', 'LateArtDefineTag'):
            if child(g, tg) is not None:
                if tg == 'EarlyArtDefineTag':
                    child(g, tg).text = art_type(r)
                else:
                    g.remove(child(g, tg))
    return u, src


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


def flat(el):
    out = {}
    for c in el:
        if not ln(c):
            continue
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[ln(c)] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                         for x in kids_))
        else:
            out[ln(c)] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    return ['  %-22s %s  ->  %s' % (k, fa.get(k, '-')[:90], fb.get(k, '-')[:90])
            for k in sorted(set(fa) | set(fb)) if fa.get(k) != fb.get(k)]


def write_units():
    live = load_live('UnitInfo', set(r['src'] for r in UNITS))
    arts = load_live('UnitArtInfo', set(r['art_src'] for r in UNITS))
    built, diffs = [], []
    for r in UNITS:
        u, src = build_unit(r, live)
        built.append((r, u))
        diffs.append('%s (clone %s):' % (r['t'], r['src']))
        diffs += unit_diff(src, u)
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11 batch RG (thread "the Guild"): two units, clones of live units with short '
           'edit lists (staging/RG/_work/diff_RG.txt); generated by HorizonsDev/staging/RG/_work/gen_rg.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RG, 'Modules', 'Horizons', 'Horizons_RG_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11 batch RG: unit art defines. Every model, animation and shadow is an existing '
           'one; only Type and Button are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(arts[r['art_src']][0][1]))
        for k in list(a.attrib):
            del a.attrib[k]
        put(a, 'Type', art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        if r['scale'] != 1.0:
            sc = child(a, 'fScale')
            sc.text = '%.3g' % (float(sc.text) * r['scale'])
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RG, 'Modules', 'Horizons', 'Horizons_RG_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    write(os.path.join(HERE, 'diff_RG.txt'), '\n'.join(diffs) + '\n')
    return built


# ====================================================================================== main
def text_entries():
    out = []
    for t in our_techs():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        k = 'TXT_KEY_' + r['t']
        out += [(k, r['name']), (k + '_PEDIA', r['pedia']), (k + '_HELP', r['help'])]
    return out


def main():
    techs = our_techs()
    missing = [t for t in techs if t not in TECHS] + [t for t in TECHS if t not in techs]
    if missing:
        # a technology the plan dropped or placed: move its content (ROUND11_GUIDE 4.2) - stop until the table follows
        sys.exit('technologies not matching the plan / draft: %s' % missing)
    for e in SPEC:
        if e['tech'] not in techs:
            sys.exit('building %s on a technology outside the thread: %s' % (e['key'], e['tech']))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RG (round 11 "Grandeur", thread "the Guild"): crafts and the organisation of '
           'work - %d ordinary buildings (%d for space cities), %d World Wonders, %d National Wonder; generated by '
           'HorizonsDev/staging/RG/_work/gen_rg.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'REG' and is_space(e)),
               sum(1 for e in SPEC if e['kind'] == 'WW'), sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RG, 'Modules', 'Horizons', 'Horizons_RG_CIV4BuildingInfos.xml'), '\n'.join(xml))

    built = write_units()

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RG, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RG_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in techs:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RG, 'techs_RG.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in techs:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'] + ' (unit)',
                              r['brief'] + ' Unit button; one figure or vehicle, readable at 64 px; no text.')))
    write(os.path.join(RG, 'art_RG.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RG, 'rehome_RG.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RG, 'gp_names_RG.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RG, 'hints_RG.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], str(cost(e)),
                                str(tech_cost_col(e['tech'])), ','.join(e['cats']), e['summary'])))
    for r in UNITS:
        items.append('\t'.join(('UNIT', r['t'], r['name'], r['tech'], str(r['cost']), str(tech_cost_col(r['tech'])),
                                ','.join(r['cats']), r['neighbours'])))
    write(os.path.join(HERE, 'items_RG.tsv'), '\n'.join(items) + '\n')

    print('plan source: %s%s' % (PLAN_SRC or 'none (draft rows)', ' (FINAL)' if PLAN_FINAL else ''))
    if not USE_TRADITION:
        print('TRADITION: %s is not staged yet (batch NA): the capstone carries no FreePromoTypes block - re-run '
              'gen_rg.py once NA is staged' % TRADITION)
    for t in techs:
        tech_cost_col(t)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)'
              % (t, tech_cost_col(t), DRAFT_ALL[t]['era']))
    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d names, %d hints'
          % (len(SPEC), len(built), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary'][:70]))
    for r, u in built:
        print('  UNIT %-26s %-32s cost %s' % (r['t'], r['tech'], child(u, 'iCost').text))


if __name__ == '__main__':
    main()
