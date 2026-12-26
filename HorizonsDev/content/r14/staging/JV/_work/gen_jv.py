# -*- coding: ascii -*-
"""Generator for Horizons batch JV (round 14 "Cavalcade").

    python gen_jd.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JV_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone NW
  XML\\GameText\\Modules\\Horizons\\Horizons_JV_CIV4GameText.xml   buildings and the four texts of the thread's technologies
  techs_JV.tsv, _work\\art_JV.tsv
Prices: content\\r14\\plan\\techs_r14.tsv cost_col -> content\\r8\\cost_levels_r8.tsv (the house rule, as
content\\r14\\tools\\cost_r14.py). Edit here and re-run; never hand-edit the generated files. notes_JV.md is by hand.
Pattern: HZ\\staging\\RK\\_work\\gen_rk.py (round 11), writer emit_jv.py.
"""
import io, os, sys
sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(ROOT))
HZ = os.path.dirname(os.path.dirname(R14))
PLAN = os.path.join(R14, 'plan', 'techs_r14.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
EARTH = ['MAPCATEGORY_EARTH']
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'JV'
FREE_HANDOVER = False   # DECISIONS_R14 26: chains by obsolescence and replacement only
TITLE = 'the Ballot'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ALL = dict((d['type'], d) for d in read_tsv(PLAN))
PLAN_MINE = dict((t, d) for t, d in PLAN_ALL.items() if d['thread'] == THREAD)
LIVE_COLS = dict((d['type'], float(d['cost_col'])) for d in read_tsv(COLS) if d.get('cost_col', '').strip())
LEVEL = {}
for _d in read_tsv(LEVELS):
    if _d.get('cost_col', '').strip() and _d.get('rule_REG', '').strip():
        LEVEL.setdefault(int(float(_d['cost_col'])), _d)


def cost_col(tech):
    if tech in PLAN_ALL:
        return int(float(PLAN_ALL[tech]['cost_col']))
    return int(LIVE_COLS[tech])


def cost(e):
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def tech_name(t):
    return PLAN_ALL[t]['name']


def successor_tech(key):
    return [e for e in SPEC if e['key'] == key][0]['tech']


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SOR, BTA, ELC, SEB, PRP, EOB = (
    'TECH_HZ_SORTITION', 'TECH_HZ_BALLOT_TABLETS', 'TECH_HZ_ELECTORAL_COLLEGES', 'TECH_HZ_SECRET_BALLOT',
    'TECH_HZ_PROPORTIONAL_REPRESENTATION', 'TECH_HZ_ELECTION_OBSERVATION')
ORDER = [SOR, BTA, ELC, SEB, PRP, EOB]
KJV = 'King James Version (1611), Project Gutenberg ebook 10 (fetched 2026-12-05)'
UDHR = 'Universal Declaration of Human Rights (1948), un.org English text (fetched 2026-12-05)'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[SOR] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:2', '',
    'Proverbs 16:33, ' + KJV,
    "In the democracy of Athens most offices were filled not by election but by lot. Greek writers who discuss "
    "democracy, Aristotle and Herodotus among them, treat selection by lot as its mark and elections as a habit of "
    "oligarchy, since a rich man could buy votes but not luck. Citizens who wished to serve put themselves forward, "
    "the lot chose among them, and those chosen were examined on their citizenship and their life before they took "
    "office, usually for a single year. From 370 BC the Athenians drew their jurors with purpose-built allotment "
    "machines, the kleroteria. Athens also had a vote of rejection: each year the assembly was asked whether to hold "
    "an ostracism, and if at least 6,000 votes were cast, scratched on pottery sherds, the man named most often was "
    "sent away from the city for ten years, returning afterwards without stigma. The first victim was banished in "
    "487 BC and the last known, Hyperbolus, around 417 BC. Lot, rotation and the citizen's duty to serve stand at the "
    "beginning of popular government.",
    '"The lot is cast into the lap; but the whole disposing thereof is of the LORD." - Proverbs 16:33',
    "Sortition brings the Allotment Court, the Ostraka Pit and the Kleroterion of the Athenian Agora.",
    'A hand dropping a small bronze token into a slot in a stone slab carved with rows of slots. Marble white, bronze '
    'and olive green.')
TECHS[BTA] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:3;FLAVOR_GOLD:2', '',
    'Aristotle, Politics IV.9, translated by William Ellis, Project Gutenberg ebook 6762 (fetched 2026-12-05)',
    "In the early Roman Republic each voter told his choice aloud to an official, who noted it on a tablet, and the "
    "powerful could see how their clients voted. Four laws, all brought in by tribunes of the people, changed this: "
    "the lex Gabinia of 139 BC for the election of magistrates, the lex Cassia of 137 BC for juries, the lex Papiria "
    "of 131 BC for the passing of laws, and a law of Gaius Coelius Caldus in 107 BC that extended the secret vote to trials for treason. Together they are called "
    "the leges tabellariae, the ballot laws. The voter now marked a wax-covered wooden tablet with a stylus and "
    "dropped it into an urn; jurors received tablets marked A for acquittal on one side and D for condemnation on "
    "the other and erased one letter. The laws were meant to free the people and to curb the bribery of voters, and they were bitterly "
    "opposed: Cicero called the first tribune an unknown and sordid agitator. A further law of Marius even made the "
    "gangways to the voting place narrow, all to limit corruption.",
    '"... as it seems correspondent to the nature of a democracy, that the magistrates should be chosen by lot, but an '
    'aristocracy by vote ..." - Aristotle, Politics',
    "Ballot Tablets brings the Voting Enclosure and the Ballot Urn Maker.",
    'A small wax-covered wooden tablet with a scratched letter, held above the mouth of a bronze urn. Honey brown, '
    'bronze and red.')
TECHS[ELC] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GOLD:2;FLAVOR_RELIGION:1', '',
    'Golden Bull of 1356, chapter 2, translation of E. F. Henderson in the Avalon Project, Yale Law School, '
    'avalon.law.yale.edu/medieval/golden.asp (fetched 2026-12-05)',
    "Medieval Europe chose some of its highest rulers through small sworn colleges of electors. In 1268 Venice adopted "
    "rules for electing its doge that lasted until the end of the republic in 1797: ten alternating rounds of lot and "
    "nomination, starting from thirty members of the Great Council drawn by lot and ending with forty-one electors, "
    "of whom at least twenty-five had to agree. In the same years the cardinals at Viterbo took almost three years "
    "to choose a pope, until the town fed them only bread and water and took the roof off their palace; in 1274 "
    "Gregory X decreed that future electors be locked in cum clave, with a key, and their food reduced as the days "
    "passed. In 1356 the Golden Bull of the emperor Charles IV fixed the seven prince-electors of the Holy Roman "
    "Empire, the city of Frankfurt for the election and, for the first time in the Empire, the rule that a majority, "
    "four votes of seven, sufficed. Such rules made a choice binding even on those who had voted against it.",
    '"... when those thirty days are over, from that time on they shall live on bread and water, and by no means leave '
    'the aforesaid city ..." - Golden Bull of 1356',
    "Electoral Colleges brings the Electors' Chamber, the Conclave Hall and the Doge's Palace.",
    'Seven seals hanging on cords from a parchment, a key laid across it. Parchment cream, red wax and gold.')
TECHS[SEB] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:2', '',
    'Universal Declaration of Human Rights, article 21 (3), ' + UDHR,
    "For centuries most voting was open. Voters spoke their choice aloud, or handed in ballots printed and filled out "
    "by the parties, so that landlords, employers and agents could see who voted how and reward or punish them. The "
    "Australian colonies changed this in 1856: Tasmania held secret ballots from 7 February 1856, and Victoria, where "
    "the former mayor of Melbourne William Nicholson championed the reform, enacted its law on 19 March of that year, "
    "as did South Australia. Under the Australian ballot the state printed the paper with every candidate's name, and "
    "the voter marked it alone and dropped it into a sealed box. Britain followed with the Ballot Act of 1872, first "
    "used at Pontefract on 15 August of that year, which also cut the cost of campaigning, since treating voters no "
    "longer paid; Belgium passed its own act in 1877, and Massachusetts adopted a state-wide Australian ballot in "
    "1888. In 1948 the Universal Declaration of Human Rights named the secret vote as a condition of the will of the "
    "people.",
    '"The will of the people shall be the basis of the authority of government; this will shall be expressed in '
    'periodic and genuine elections ... held by secret vote ..." - Universal Declaration of Human Rights',
    "Secret Ballot brings the Polling Station, the Electoral Office and the Hall of the Secret Ballot, the crowning "
    "institution of the Ballot.",
    'A wooden voting booth with a half-drawn curtain, a sealed black ballot box beside it. Dark wood, black and '
    'red wax.')
TECHS[PRP] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_SCIENCE:2', '',
    'John Stuart Mill, Considerations on Representative Government (1861), chapter VII, Project Gutenberg ebook 5669 '
    '(fetched 2026-12-05)',
    "When one candidate wins each district, a party with a third of the votes everywhere may win no seat at all. "
    "Proportional representation gives parties or opinions seats in proportion to their votes. An English "
    "schoolmaster, Thomas Wright Hill, devised a transferable vote in 1819 for a society in Birmingham, but the first "
    "public use came in Denmark, where the mathematician Carl Andrae's single transferable vote was used from 1855. "
    "Thomas Hare, a London barrister, invented the same system independently in 1857, and John Stuart Mill took it "
    "up and proposed it to the House of Commons in 1867. Tasmania elected the first legislators by the transferable "
    "vote in 1896. For party lists, the Belgian mathematician Victor D'Hondt devised his method of dividing seats in "
    "1878, and the Swiss canton of Ticino began to use such a method in 1890; many European countries adopted list "
    "systems during or after the First World War, and Ireland introduced the transferable vote in 1921. Today party "
    "lists are used in some 85 countries.",
    '"In a really equal democracy, every or any section would be represented, not disproportionately, but '
    'proportionately." - John Stuart Mill',
    "Proportional Representation brings the Counting Hall.",
    'A semicircle of parliament seats in several colours, filled in proportion like a pie chart. Blue, red, green and '
    'gold.')
TECHS[EOB] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_GROWTH:1', '',
    'Universal Declaration of Human Rights, article 21 (1), ' + UDHR,
    "An election is only worth what its count is worth, and a losing side will accept defeat more readily if "
    "outsiders it trusts have watched. Election observers, from other countries or from independent organisations, "
    "do not run the vote; they record and report how it was conducted against the law of the land and international "
    "standards, and their presence can deter fraud and violence. The first monitored election was a plebiscite of "
    "1857 in Moldavia and Wallachia, watched by most of the great powers of Europe, but observation remained rare "
    "until after the Second World War, and in the 1960s fewer than one election in ten was monitored. The United "
    "Nations Transition Assistance Group, deployed in Namibia from April 1989 to March 1990, supervised the elections "
    "of November 1989 for the constituent assembly, which were peaceful and declared free and fair, and Namibia's "
    "independence followed. After the Cold War observation spread widely, with long missions that follow the whole "
    "process, and domestic observer groups joined the international ones.",
    '"Everyone has the right to take part in the government of his country, directly or through freely chosen '
    'representatives." - Universal Declaration of Human Rights',
    "Election Observation brings the Election Observers' Mission.",
    'A pair of binoculars and a clipboard with a checklist resting on a sealed transparent ballot box. Light blue, '
    'white and grey.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('into', None)
    SPEC.append(k)


ALLOT, OSTR, ENCL, URN, ELECT, CONC, POLL, EOFF, COUNT, OBS = (
    'BUILDING_HZ_ALLOTMENT_COURT', 'BUILDING_HZ_OSTRAKA_PIT', 'BUILDING_HZ_VOTING_ENCLOSURE',
    'BUILDING_HZ_BALLOT_URN_MAKER', 'BUILDING_HZ_ELECTORS_CHAMBER', 'BUILDING_HZ_CONCLAVE_HALL',
    'BUILDING_HZ_POLLING_STATION', 'BUILDING_HZ_ELECTORAL_OFFICE', 'BUILDING_HZ_COUNTING_HALL',
    'BUILDING_HZ_ELECTION_OBSERVERS_MISSION')
ENVOY = 'SPECIALIST_HZ_ENVOY'

# ------------------------------------------------------------------ Sortition (Classical, column 46)
B(key='HZ_ALLOTMENT_COURT', kind='REG', name='Allotment Court', tech=SOR, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), into='HZ_ELECTORAL_OFFICE', gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 1))],
  props=[('CRIME', -3)], flav=[('CULTURE', 2), ('GOLD', 2)],
  summary='+1 gold, +1 culture, crime -3; obsoletes into the Electoral Office at Secret Ballot',
  pedia="Athenian juries were drawn by lot each morning. Citizens who wished to sit as jurors that day brought their "
        "identification tokens to the court; each section's tokens went into a chest, the presiding magistrate "
        "shook it and drew them out, and the first man drawn became the token inserter and a juror at once. Before "
        "403 BC jurors had simply queued at the court and served first come, first served; from 370 BC the "
        "allotment machine decided. Because no one knew in advance who would judge a case, a litigant could not "
        "bribe the jury, and the huge panels of citizens made the courts the people's own. An allotment court "
        "carries that rule into a city: offices and juries filled by chance from those willing to serve.",
  strategy="Juries and offices filled by lot add a little gold and culture and keep crime down. It goes out of use with "
           "Secret Ballot, when the Electoral Office takes over its work.",
  icon='Rows of small bronze name tokens slotted into a stone slab beside a wooden chest. Bronze, marble and dark '
       'wood.',
  splash=None)

B(key='HZ_OSTRAKA_PIT', kind='REG', name='Ostraka Pit', tech=SOR, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 1))],
  props=[('CRIME', -3)], flav=[('CULTURE', 2)],
  summary='+1 culture, crime -3',
  pedia="Ostracism took its name from the ostraka, the broken pottery that served the Athenians as scrap paper, "
        "while papyrus had to be imported from Egypt and was too costly to throw away. Each year, in the sixth "
        "month of the official year, the assembly was asked whether it wished to hold an ostracism. If it did, "
        "citizens later scratched a name on a sherd and handed it in; when at least 6,000 votes were cast, the man "
        "named most often had to leave the city for ten years. He could return without stigma. Around 12,000 "
        "political ostraka have been excavated in the agora and the Kerameikos, 4,647 of them naming Megacles, a "
        "nephew of Cleisthenes, and the known ostracisms cluster in the 480s BC, in 461 to 443 BC and in 417 to 415 BC.",
  strategy="The yearly vote of banishment adds culture and lowers crime: the ambitious know the city can send them "
           "away.",
  icon='A heap of broken pottery sherds, one in front scratched with a name in Greek letters. Terracotta orange, '
       'black and sand.',
  splash=None)

B(key='HZ_KLEROTERION_OF_THE_ATHENIAN_AGORA', kind='WW', name='Kleroterion of the Athenian Agora', tech=SOR,
  adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqOrBuildings', blist([ALLOT, EOFF]))],   # the court's line (reviewer)
  eff=[('CommerceChanges', commerce(2, 0, 3)), ('iHappiness', 1),
       ('GlobalBuildingExtraCommerces', gbec([(ALLOT, (1, 0, 0)), (OSTR, (0, 0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -5), ('TOURISM', 1)],
  flav=[('CULTURE', 5), ('GOLD', 1)], nuke=False,
  summary='+2 gold, +3 culture, +1 happiness, every Allotment Court +1 gold and every Ostraka Pit +1 culture, Great '
          'Statesman points, crime -5, tourism 1; needs pop 5 and an Allotment Court (or its successor)',
  pedia="The kleroterion was the allotment machine of Athenian democracy, used to choose the council, most "
        "magistrates, the lawgivers and the juries. It was a stone slab cut with rows of slots, one column for "
        "each tribe, into which the citizens' tokens were slotted, with a tube fixed at its side. Dice of two "
        "colours were poured into the tube and released one at a time; a die of one colour chose a whole row of "
        "tokens, one man from every tribe, and the other colour sent the row away, until enough had been chosen. "
        "Aristotle describes the procedure in the Constitution of the Athenians, a text found only in 1879. "
        "Archaeologists first found kleroteria in the Athenian Agora in the 1930s, dated to the second century BC, "
        "and Sterling Dow showed in 1939 that they matched Aristotle's account of two centuries earlier.",
  strategy="The machine that chose the juries of Athens brings gold, culture, contentment and Great Statesmen, and "
           "strengthens every Allotment Court and Ostraka Pit you own. It needs an Allotment Court or an "
           "Electoral Office in the city.",
  icon='A tall marble slab with columns of narrow slots, a bronze tube on its side and black and white dice at its '
       'foot. White marble, bronze and black.',
  splash='Early morning in the agora of Athens: citizens in himations crowd before a tall marble slab cut with rows '
         'of slots full of small bronze tokens; a magistrate releases a black die from the bronze tube at its side '
         'while a herald calls the names of the chosen jurors, and the colonnade of a stoa glows behind them. White '
         'marble, ochre, bronze and blue sky.')

# ------------------------------------------------------------------ Ballot Tablets (Classical, column 47)
B(key='HZ_VOTING_ENCLOSURE', kind='REG', name='Voting Enclosure', tech=BTA, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), into='HZ_POLLING_STATION', gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1)],
  props=[], flav=[('CULTURE', 3)],
  summary='+2 culture, +1 happiness; obsoletes into the Polling Station at Secret Ballot',
  pedia="Roman citizens voted by groups, each tribe or century passing in turn into a fenced enclosure, the saepta, "
        "and across narrow gangways to drop their tablets into the urns. On the Campus Martius the old enclosure, "
        "called the Ovile, was replaced by a great colonnaded square conceived by Julius Caesar and "
        "completed after his death; Marcus Agrippa dedicated this Saepta Julia in 26 BC and decorated it with "
        "marble tablets and Greek paintings. The building appears on the marble plan of Rome of the early third "
        "century AD, and a part of its wall can still be seen beside the Pantheon. A voting enclosure gives the "
        "citizens of a town an ordered place to cast their votes.",
  strategy="An ordered place to vote adds culture and contentment. It goes out of use with Secret "
           "Ballot, when the Polling Station takes over.",
  icon='A long colonnaded court with wooden fences dividing it into lanes, citizens filing through. Cream stone, '
       'wood brown and red roofs.',
  splash=None)

B(key='HZ_BALLOT_URN_MAKER', kind='REG', name='Ballot Urn Maker', tech=BTA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +1 gold',
  pedia="Every Roman vote needed its tools. Under the ballot laws the voter received a small tablet of boxwood "
        "covered with wax, wrote his choice on it with a stylus and dropped it into an urn, called the sitella, "
        "urna or cista; jurors were handed tablets already marked with letters for acquittal and condemnation and "
        "rubbed out one letter. Tablets, styluses, urns and the counters of the tellers had to be made in large "
        "numbers for every assembly and court. In ancient Greece voters dropped small balls or tokens into boxes, "
        "and the white and black balls of later clubs gave English the word blackball. A ballot urn maker turns "
        "wood, wax and bronze into the furniture of a vote.",
  strategy="Making tablets, urns and counters adds production and a little gold.",
  icon='A workshop table with a stack of small wax tablets, styluses and a half-finished bronze urn. Honey wax, '
       'bronze and wood brown.',
  splash=None)

# ------------------------------------------------------------------ Electoral Colleges (Medieval, column 62)
B(key='HZ_ELECTORS_CHAMBER', kind='REG', name="Electors' Chamber", tech=ELC, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), into='HZ_ELECTORAL_OFFICE', gates=[],
  eff=[('CommerceChanges', commerce(1, 0, 2))],
  gp=('UNIT_GREAT_STATESMAN', 1), props=[('CRIME', -3)], flav=[('CULTURE', 3), ('GOLD', 1)],
  summary='+1 gold, +2 culture, Great Statesman points, crime -3; obsoletes into the Electoral Office at Secret Ballot',
  pedia="A college of electors is a small body sworn to choose for many. The Golden Bull of 1356 set out the "
        "procedure for the seven prince-electors of the Holy Roman Empire in detail: where and when they met, how "
        "they swore their oath, what the people of Frankfurt had to do while they deliberated, and that after "
        "thirty days without a choice they should live on bread and water until they had chosen. It declared that "
        "a choice made by the majority should count as if it had been made unanimously, so that three electors "
        "could no longer block an election. An electors' chamber gives a city's choosers a room, an oath and a rule "
        "of decision.",
  strategy="A sworn college of electors adds culture, a little gold and Great Statesmen and keeps crime down. It "
           "goes out of use with Secret Ballot, when the Electoral Office takes over its work.",
  icon='A panelled chamber with seven high-backed chairs around a table, a sealed charter in the middle. Dark oak, '
       'crimson and gold.',
  splash=None)

B(key='HZ_CONCLAVE_HALL', kind='REG', name='Conclave Hall', tech=ELC, adv='ADVISOR_RELIGION',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1)],
  gp=('UNIT_PROPHET', 1), props=[], flav=[('RELIGION', 3), ('CULTURE', 2)],
  summary='+2 culture, +1 happiness, Great Prophet points',
  pedia="In 1268 the cardinals met at Viterbo and could not agree. When locking them in did not help, the town "
        "allowed in nothing but bread and water, and at last took the roof off the "
        "papal palace to hurry them; the vacancy lasted until 1271. At the Second Council of Lyon in 1274 Gregory X "
        "decreed in Ubi periculum that the cardinals be shut in cum clave, with a key, until they chose, each with "
        "no more than two servants, and that their food be rationed once the conclave reached its fourth day and "
        "again at its ninth. After a period of lapse, Celestine V restored the rules in 1294. A conclave hall is "
        "a place where a body must reach a decision before it may leave.",
  strategy="Electors locked in until they choose add culture, contentment and Great Prophets.",
  icon='A heavy iron key in the lock of a great arched wooden door, red cardinals\' hats glimpsed inside. Iron '
       'grey, dark wood and scarlet.',
  splash=None)

B(key='HZ_DOGES_PALACE', kind='WW', name="Doge's Palace", tech=ELC, adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist([ELECT, EOFF]))],   # the chamber's line (reviewer)
  eff=[('CommerceChanges', commerce(3, 0, 4)), ('iHappiness', 1), ('iAnarchyModifier', -25),
       ('GlobalBuildingExtraCommerces', gbec([(ELECT, (1, 0, 1)), (CONC, (0, 0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 2)],
  flav=[('CULTURE', 5), ('GOLD', 2)], nuke=False,
  summary='+3 gold, +4 culture, +1 happiness, anarchy -25 percent, every Electors\' Chamber +1 gold +1 culture and '
          'every Conclave Hall +1 culture, Great Statesman points, tourism 2; needs pop 6 and an Electors\' Chamber (or its successor)',
  pedia="The palace of the doges of Venice was first built in 810 and rebuilt from 1340, when the growth of the "
        "Great Council required a new hall; its Gothic front on the lagoon dates from those years. Here the "
        "Republic elected its doge by the rules of 1268, which lasted until its fall in 1797: thirty councillors "
        "drawn by lot were cut by lot to nine, who named forty, and so on through ten rounds of lot and nomination "
        "until forty-one electors chose the doge by at least twenty-five votes. The doge himself lived under watch "
        "and could not even open dispatches from foreign powers alone. In 1532 it was decided that the counting of "
        "the Republic's elections should also be held in a room of the palace. The palace became a museum in 1923.",
  strategy="The seat of a republic that elected its head for five centuries brings gold, culture, Great Statesmen "
           "and shorter anarchy, and strengthens every Electors' Chamber and Conclave Hall you own. It needs an "
           "Electors' Chamber or an Electoral Office in the city.",
  icon='A pink and white Gothic palace front with a long arcade and a row of pointed loggia arches. Pale pink, '
       'white stone and blue water.',
  splash='Venice in the fourteenth century: the long Gothic front of the Doge\'s Palace, pink and white above two '
         'tiers of arcades, rises over the quay of the lagoon; gondolas and a gilded state barge lie at the shore '
         'while patricians in red robes climb to the hall of the Great Council for an election. Pink marble, white '
         'stone, gold and lagoon blue.')

# ------------------------------------------------------------------ Secret Ballot (Industrial, column 99)
B(key='HZ_POLLING_STATION', kind='REG', name='Polling Station', tech=SEB, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 2)],
  props=[('CRIME', -5)], flav=[('CULTURE', 3), ('GROWTH', 1)],
  summary='+2 culture, +2 happiness, crime -5',
  pedia="A polling place is the building where voters cast their ballots, and a polling station the room or part of "
        "a room where they do it. Because elections come only every year or so, polling places are usually set up in "
        "buildings that serve other purposes, such as schools, churches, fire stations, libraries and community "
        "centres, or in temporary cabins removed afterwards. They open between fixed hours, and campaigning is "
        "usually forbidden inside and around them. The voter marks a ballot alone in a booth and drops it into a "
        "sealed ballot box in front of witnesses who cannot see the choice. The first British secret ballot was "
        "held at Pontefract on 15 August 1872, and its original box, sealed in wax with a liquorice stamp, is still "
        "kept in the town.",
  strategy="The booth and the sealed box add culture and contentment and keep bribery and crime down. Two of them "
           "are needed for the Hall of the Secret Ballot.",
  icon='A school hall with a row of curtained voting booths and a sealed ballot box on a table. Wood brown, white '
       'and red.',
  splash=None)

B(key='HZ_ELECTORAL_OFFICE', kind='REG', name='Electoral Office', tech=SEB, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 2)), ('iMaintenanceModifier', -10)],
  gp=('UNIT_GREAT_STATESMAN', 1), props=[('CRIME', -5)], flav=[('GOLD', 3), ('CULTURE', 2)],
  summary='+2 gold, +2 culture, -10 percent building maintenance, Great Statesman points, crime -5',
  pedia="An electoral office keeps the register of voters, the list of who may vote and where, and runs the "
        "election: it fixes the polling places, prints the ballots, trains the staff and counts and publishes the "
        "results. Under the Australian ballot the state itself printed the ballot paper with every candidate's "
        "name, ending the custom by which party newspapers printed ballots already filled out and party workers "
        "handed them to voters on election day. A good register keeps the dead, the absent and the invented off "
        "the rolls and every lawful voter on them, and an office independent of the parties makes the result "
        "harder to dispute.",
  strategy="The register of voters adds gold, culture and Great Statesmen, lowers building upkeep in the city and "
           "keeps crime down. Two of them are needed for the Hall of the Secret Ballot.",
  icon='Long shelves of bound voter registers with a clerk\'s desk and a stamped ballot paper. Paper cream, green '
       'leather and black ink.',
  splash=None)

# Reviewer r14-rev-t2, DECISIONS_R14 17 / 26: the Venetian Chamber of the Great Council (14th c., redecorated 1577-82)
# sat two eras before Secret Ballot and is a room of this batch's own Doge's Palace wonder; the capstone is re-told as
# a kind of institution of its technology's era (the fight for the secret ballot, 1842-1913). Type and effects kept.
B(key='HZ_CAPSTONE_BALLOT', kind='NW', name='Hall of the Secret Ballot', tech=SEB, adv='ADVISOR_CULTURE',
  capstone='BALLOT', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(POLL, 2), (EOFF, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(2, 0, 4)), ('iHappiness', 2),
       ('GlobalBuildingExtraCommerces', gbec([(POLL, (1, 0, 1)), (EOFF, (2, 0, 0)), (COUNT, (1, 0, 1))]))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 2)], flav=[('CULTURE', 5), ('GOLD', 3)],
  summary='capstone: every Polling Station and Counting Hall +1 gold +1 culture, every Electoral Office +2 gold; '
          '+2 gold, +4 culture, +2 happiness, Great Statesman points, '
          'tourism 2; needs 2 Polling Stations and 2 Electoral Offices (not scaled by map size)',
  pedia="The secret ballot was won against long resistance. In Britain it was one of the six points of the "
        "Chartists, whose demands Parliament refused even to consider; in 1842 Lord Macaulay, rejecting the Charter "
        "as a whole, admitted that the ballot was one of the two points he could support, and several attempts led "
        "by George Grote failed. The London School Board election of 1870 was the country's first large election by "
        "secret ballot, and the Ballot Act of 1872 made it general; the ballot box of its first use, at Pontefract, "
        "sealed in wax with a liquorice stamp, is kept in the town's museum. Belgium's act of 1877 brought in the "
        "printed ballot and the voting booth together, France adopted the booth for good only in 1913, and in the "
        "United States, where the parties had printed the ballots, the last state gave up voting aloud in 1891.",
  strategy="The hall that guards the secret vote strengthens every polling station, electoral office "
           "and counting hall you own, and adds culture, contentment and Great Statesmen. It "
           "needs two Polling Stations and two Electoral Offices in your empire.",
  icon='A tall red-brick civic hall with a clock tower and a great arched door, a wax-sealed ballot box carved in '
       'stone above the door. Red brick, sandstone and red wax.',
  splash='A town hall in the 1870s: voters wait in line before a row of curtained wooden booths, a presiding '
         'officer in a frock coat presses a wax seal onto a black ballot box, and clerks at a long table tick names '
         'in a register. Dark wood, red wax, cream paper and gaslight gold.')

# ------------------------------------------------------------------ Proportional Representation (Atomic, column 122)
B(key='HZ_COUNTING_HALL', kind='REG', name='Counting Hall', tech=PRP, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 3)), ('iHappiness', 2)],
  props=[('CRIME', -3)], flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='+2 gold, +3 culture, +2 happiness, crime -3',
  pedia="Counting a proportional election takes more than adding marks. Under the single transferable vote each "
        "voter ranks the candidates; a quota of votes is fixed, any candidate who reaches it is elected, the "
        "surplus votes are passed on according to the next preferences, and when no one reaches the quota the "
        "weakest candidate is eliminated and those votes are transferred, round after round until every seat is "
        "filled. List systems share seats among parties in proportion to their votes by methods such as that of "
        "D'Hondt. In Ireland, where seats are filled by transferable vote in districts of three to five members, "
        "the results are still highly proportional. A counting hall gives the tellers the room, the tables and the "
        "time to do it in public view.",
  strategy="Seats shared out by quota add culture, gold and contentment: more of the city sees its voice counted.",
  icon='Long tables piled with sorted ballot papers in labelled trays under bright lights, tellers bending over '
       'them. White, pale wood and blue.',
  splash=None)

# ------------------------------------------------------------------ Election Observation (Atomic, column 126)
B(key='HZ_ELECTION_OBSERVERS_MISSION', kind='REG', name="Election Observers' Mission", tech=EOB,
  adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2), gates=[],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iHappiness', 1), ('SpecialistCounts', specialists([(ENVOY, 1)]))],
  props=[('CRIME', -10)], flav=[('CULTURE', 3), ('GROWTH', 1)],
  summary='+3 culture, +1 happiness, one free Envoy, crime -10',
  pedia="An election observers' mission is a team of invited witnesses. International organisations such as the "
        "Organization of American States, the OSCE, the European Union, the Commonwealth and the African Union send "
        "such teams, and domestic observer groups often work alongside them. Observers judge the conduct of the "
        "vote against the law of the land and international standards, and modern missions follow the whole process "
        "over a long period, postal voting included, not only election day. The mission then publishes its findings. It does not stop fraud itself, but the record it keeps "
        "makes fraud harder to hide and an honest result easier to accept. Observers can also be lax: studies "
        "have found that some missions endorse plainly flawed elections.",
  strategy="Invited witnesses keep crime down and add culture and contentment, and an Envoy works from the mission.",
  icon='Observers in light blue vests with clipboards watching a ballot box being opened. Light blue, white and '
       'grey.',
  splash=None)


def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jv as X
    want = set(PLAN_MINE)
    if want != set(TECHS):
        sys.exit('techs not matching the plan: %s' % sorted(want ^ set(TECHS)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-40s %-36s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jv', sys.modules[__name__])
    main()
