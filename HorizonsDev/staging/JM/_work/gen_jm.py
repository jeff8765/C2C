# -*- coding: ascii -*-
"""Generator for Horizons batch JM (round 14 "Cavalcade").

    python gen_jd.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JM_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone NW
  XML\\GameText\\Modules\\Horizons\\Horizons_JM_CIV4GameText.xml   buildings and the four texts of the thread's technologies
  techs_JM.tsv, _work\\art_JM.tsv
Prices: content\\r14\\plan\\techs_r14.tsv cost_col -> content\\r8\\cost_levels_r8.tsv (the house rule, as
content\\r14\\tools\\cost_r14.py). Edit here and re-run; never hand-edit the generated files. notes_JM.md is by hand.
Pattern: HZ\\staging\\RK\\_work\\gen_rk.py (round 11), writer emit_jm.py.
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
THREAD = 'JM'
FREE_HANDOVER = False   # DECISIONS_R14 26: chains by obsolescence and replacement only
TITLE = 'the Measure'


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


SMS, STY, ASM, QST, RGE, PTS = (
    'TECH_HZ_STANDARD_MEASURES', 'TECH_HZ_STEELYARD_BALANCE', 'TECH_HZ_ASSIZE_OF_MEASURES', 'TECH_HZ_QUANTUM_STANDARDS',
    'TECH_HZ_RELATIVISTIC_GEODESY', 'TECH_HZ_PULSAR_TIMESCALE')
ORDER = [SMS, STY, ASM, QST, RGE, PTS]
KJV = 'King James Version (1611), Project Gutenberg ebook 10 (fetched 2026-12-05)'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[SMS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:2', '',
    'Leviticus 19:35, ' + KJV,
    "Trade between strangers needs measures that both can trust. The earliest known uniform systems of measurement "
    "appear in the fourth and third millennia BC in Mesopotamia, Egypt and the Indus Valley, built at first on the "
    "body: the cubit of the forearm, the foot, the hand and the pace. As states grew they fixed official standards "
    "and kept them in public places near the markets, so that any merchant's weights could be tested against them. "
    "After the state of Qin unified China in 221 BC, its ruler and his minister Li Si standardised weights and "
    "measures, the coinage, the width of cart axles and the script across the whole empire, and the historian Sima "
    "Qian counted the unification of law, weights and measures among the First Emperor's great achievements. In the "
    "Roman world a town kept a table of its official measures in the forum to protect citizens against fraudulent "
    "shopkeepers. Honest markets, fair taxes and the quality marks of the guilds all rest on such standards.",
    '"Ye shall do no unrighteousness in judgment, in meteyard, in weight, or in measure." - Leviticus 19:35',
    "Standard Measures brings the Standard Measures Shrine and the Mensa Ponderaria of Pompeii.",
    'A set of three nested bronze measuring vessels with a stamped seal on each, standing on a stone step. Bronze, '
    'grey stone and green patina.')
TECHS[STY] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_PRODUCTION:3', '',
    'Proverbs 11:1, ' + KJV,
    "The steelyard is a balance with arms of unequal length. The load hangs from a hook close to the pivot, and a "
    "single counterweight slides along the long, graduated arm until the beam hangs level; by the law of the lever, "
    "the position of the weight gives the load. A simple lever balance of this kind may have appeared in the Near "
    "East more than five thousand years ago, Greek craftsmen used steelyards in the fifth and fourth centuries BC, "
    "even before Archimedes proved the law of the lever, and Roman and Chinese steelyards were invented independently "
    "around 200 BC. The Latin name statera comes from the Greek stater. One beam and one poise could weigh anything "
    "from a basket of fruit to a sack of grain, so the steelyard became the everyday scale of markets from China to "
    "Britain, where steelyards of AD 100 to 400 have been dug up. Its honesty depended on the true marking of the beam "
    "and the true weight of the poise, and so markets needed someone to check both.",
    '"A false balance is abomination to the LORD: but a just weight is his delight." - Proverbs 11:1',
    "Steelyard Balance brings the Steelyard Maker and the Public Weigher's Post.",
    'A bronze Roman steelyard: a long marked beam hanging from a hook, a pan of grain at the short end and an acorn-'
    'shaped weight on the long arm. Bronze, brown and gold.')
TECHS[ASM] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_SCIENCE:2;FLAVOR_GROWTH:1', '',
    'Magna Carta (1215), clause 35, translation of the Avalon Project, Yale Law School, '
    'avalon.law.yale.edu/medieval/magna.asp (fetched 2026-12-05)',
    "Medieval kings and towns tried again and again to make measures one and true. Magna Carta in 1215 demanded one "
    "measure of wine, of ale and of corn throughout England, the London quarter, and one width of cloth, and added "
    "that weights should be as measures. The Assize of Bread and Ale, a thirteenth-century English law, set the "
    "weight of a farthing loaf according to the price of wheat and fixed the price of ale; it was enforced by "
    "licences and fines and in the courts of manorial lords, it was the first law in British history to regulate "
    "the production and sale of food, and it was repealed only in 1863. Towns ran public scales, weighing goods and "
    "taxing them by weight, and silver and gold were tested and marked: in 1300 Edward I of England required all "
    "silver articles to meet the sterling standard and to be marked with a leopard's head. Measurement one could "
    "trust had become a public duty of towns, guilds and the crown.",
    '"Let there be one measure of wine throughout our whole realm; and one measure of ale; and one measure of corn ... '
    'of weights also let it be as of measures." - Magna Carta, clause 35',
    "Assize of Measures brings the Weigh House, the Hallmarking Hall, the Weights and Measures Office, the Scale Works "
    "and the National Standards Laboratory, the crowning institution of the Measure.",
    'A large brass-bound wooden bushel measure with a royal stamp burnt into its rim, a strike-stick laid across it. '
    'Oak brown, brass and red.')
TECHS[QST] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:2', '',
    # reviewer r14-rev-t2, DECISIONS_R14 24: five King James verses were too many - this and the next two replaced
    'William Thomson (Lord Kelvin), lecture "Electrical Units of Measurement", 3 May 1883, printed in Popular Lectures '
    'and Addresses vol. I (1889) p. 73; wording from en.wikiquote.org William Thomson (fetched 2026-12-06)',
    "For a century the kilogram was a thing: a cylinder of platinum and iridium about 39 millimetres high, made in "
    "London in 1879 and kept with six sister copies in a vault near Paris, which defined the unit from 1889. Checks "
    "against it showed national copies drifting by tens of micrograms, and no one could tell whether the prototype "
    "itself was changing. Quantum physics offered better references. In 1962 a graduate student at Cambridge "
    "predicted the effect that lets a superconducting junction give a voltage fixed only by a frequency "
    "and fundamental constants, and in 1980 a physicist working at Grenoble found that the Hall resistance of a thin "
    "conductor in a strong magnetic field is exactly quantised. From 1990 laboratories everywhere calibrated volts "
    "and ohms with agreed values of these two effects. On 16 November 2018 the General Conference on Weights and "
    "Measures voted unanimously to define the kilogram and other units by fixed values of the constants of nature, "
    "with effect from 20 May 2019, World Metrology Day.",
    '"When you can measure what you are speaking about, and express it in numbers, you know something about it." '
    '- Lord Kelvin, Electrical Units of Measurement, 1883',
    "Quantum Standards brings the Electrical Standards Laboratory and the Kibble Balance.",
    'A small golden superconducting chip glowing faintly blue inside a frosted cryostat window. Gold, ice blue and '
    'steel.')
TECHS[RGE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:1', '',
    'Albert Einstein, Relativity - The Special and General Theory (December 1916), part II ch. 23, tr. Robert W. '
    'Lawson (1920), Project Gutenberg ebook 30155 (fetched 2026-12-06)',
    "Einstein's theory of gravity says that a clock lower in a gravitational field runs slower than one higher up. At "
    "the surface of the Earth the difference is tiny, about one part in ten thousand million million for each metre "
    "of height, and it was first measured on Earth with gamma rays by Pound and Rebka in 1959 and confirmed by "
    "experiments up to 1965. Optical clocks, which count the oscillations of light tuned to trapped atoms, have since "
    "become precise enough to feel a change of height of a few centimetres: in 2015 a strontium lattice clock at "
    "JILA in Colorado reached an uncertainty of about two parts in a billion billion, which its builders called close "
    "to useful for relativistic geodesy. Clocks compared over optical fibre could then measure heights and the shape "
    "of the gravity field directly, tying the levels of distant coasts and islands together without the long chains "
    "of surveying that geodesy has always needed. Today such clocks are still laboratory instruments.",
    '"An atom absorbs or emits light of a frequency which is dependent on the potential of the gravitational field in '
    'which it is situated." - Albert Einstein, Relativity, 1916, tr. Robert W. Lawson',
    "Relativistic Geodesy brings the Optical Clock Network, a strong source of research.",
    'Two small glowing atomic clocks, one on a mountain and one at the sea, joined by a thin bright line of light. '
    'Deep blue, white and violet.')
TECHS[PTS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:1', '',
    'Plato, Timaeus (c. 360 BC), tr. Benjamin Jowett, Project Gutenberg ebook 1572 (fetched 2026-12-06)',
    "A pulsar is a spinning neutron star whose beam sweeps past the Earth like the light of a lighthouse. The first "
    "millisecond pulsar, PSR B1937+21, found by Backer and colleagues in 1982, turns about 641 times a second, and "
    "such pulsars are so steady that, averaged over decades, they rival the best atomic time standards. In 1990 "
    "astronomers proposed timing an array of them, and pulsar timing arrays in Australia and North America from "
    "2005 and in Europe from 2009 now watch dozens of pulsars for the faint ripple of gravitational waves. In 2011 a "
    "clock driven by pulsar signals was installed in St Catherine's Church in Gdansk, with the stated aim of a "
    "pulsar-based timescale. A civilisation spread through the Solar System cannot keep one time by radio signals "
    "from Earth alone, delayed by minutes or hours; a timescale built on many pulsars, visible from everywhere and "
    "owned by no one, could serve every station and craft alike.",
    '"The sun and moon and five other stars, which are called the planets, were created by him in order to '
    'distinguish and preserve the numbers of time." - Plato, Timaeus, tr. Benjamin Jowett',
    "Pulsar Timescale brings the Pulsar Timing Array, a great source of research.",
    'A spinning star throwing two thin beams of light like a lighthouse, with a clock dial faintly drawn around it. '
    'Black, electric blue and white.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('into', None)
    SPEC.append(k)


SHRINE, STMK, PWP, WEIGH, HALL, WMO, SCALE, ESL, OCN, PTA = (
    'BUILDING_HZ_STANDARD_MEASURES_SHRINE', 'BUILDING_HZ_STEELYARD_MAKER', 'BUILDING_HZ_PUBLIC_WEIGHERS_POST',
    'BUILDING_HZ_WEIGH_HOUSE', 'BUILDING_HZ_HALLMARKING_HALL', 'BUILDING_HZ_WEIGHTS_AND_MEASURES_OFFICE',
    'BUILDING_HZ_SCALE_WORKS', 'BUILDING_HZ_ELECTRICAL_STANDARDS_LABORATORY', 'BUILDING_HZ_OPTICAL_CLOCK_NETWORK',
    'BUILDING_HZ_PULSAR_TIMING_ARRAY')

# ------------------------------------------------------------------ Standard Measures (Classical, column 46)
B(key='HZ_STANDARD_MEASURES_SHRINE', kind='REG', name='Standard Measures Shrine', tech=SMS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), into='HZ_WEIGHTS_AND_MEASURES_OFFICE', gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 1))],
  props=[], flav=[('GOLD', 3), ('CULTURE', 1)],
  summary='+2 gold, +1 culture; obsoletes into the Weights and Measures Office at Assize of Measures',
  pedia="In the ancient world a city's official weights and measures were too important to leave in a shop. They were "
        "kept in public places near the markets, often within the walls of a temple, where an oath could be sworn "
        "on them and few would dare to tamper with them: measures for grain, for salt and for liquids, and sets of "
        "weights. A buyer who doubted a seller's scale could have his weights tried against the city's own, and "
        "magistrates saw to it that the copies used in the market agreed with the originals. Such standards carried "
        "the authority of the state that issued them. When Qin unified China in 221 BC it imposed one system of "
        "weights and measures on the whole empire, and Rome's towns set tables of official measures in their forums.",
  strategy="Keeping the city's sealed standards adds gold and a little culture. It goes out of use with Assize "
           "of Measures, when the Weights and Measures Office takes over its work.",
  icon='A small stone shrine with columns sheltering a row of bronze weights and a measuring jar. Cream stone, bronze '
       'and green patina.',
  splash=None)

B(key='HZ_MENSA_PONDERARIA_OF_POMPEII', kind='WW', name='Mensa Ponderaria of Pompeii', tech=SMS,
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqOrBuildings', blist([SHRINE, WMO]))],   # the shrine's line (reviewer)
  eff=[('CommerceChanges', commerce(4, 0, 2)), ('iTradeRoutes', 1), ('iHappiness', 1),
       ('GlobalBuildingExtraCommerces', gbec([(SHRINE, (1,)), (WMO, (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 1)],
  flav=[('GOLD', 5), ('CULTURE', 1)], nuke=False,
  summary='+4 gold, +2 culture, +1 trade route, +1 happiness, every Standard Measures Shrine and Weights and Measures '
          'Office +1 gold, Great Merchant points, tourism 1; needs pop 5 and a Standard Measures Shrine (or its successor)',
  pedia="On the forum of Pompeii, in a niche cut into the outer wall of the sanctuary of Apollo, stood the town's "
        "mensa ponderaria: a stone table holding the town's official measures, against which the grain, salt and "
        "liquids sold in the market could be checked, to protect citizens against fraudulent shopkeepers and "
        "short measure. Such a place of reference weights and measures was usually set near the markets, where any "
        "buyer could appeal to it in front of witnesses. The sanctuary itself, rebuilt in the second century BC, was the "
        "town's most important religious building; excavation of the temple began in 1817. Such tables stood in "
        "many Roman towns, and those of Assos and Tivoli can still be seen; another was found in 2008 at "
        "Murviel-les-Montpellier in southern France.",
  strategy="The public measuring table of the forum brings gold, culture, a trade route and Great Merchants, and "
           "every Standard Measures Shrine and Weights and Measures Office you own earns more. It needs a Standard "
           "Measures Shrine or a Weights and Measures Office in the city.",
  icon='A long stone table with round and square cavities of different sizes cut into its top. Pale grey stone and '
       'warm shadows.',
  splash='The forum of a Roman town in Campania on a bright morning: against the columned wall of a temple, a long '
         'stone table with deep round cavities; a market official pours grain from a merchant\'s measure into one of '
         'them while buyers with baskets watch, and Mount Vesuvius rises beyond the colonnades. Sunlit limestone, '
         'terracotta and blue sky.')

# ------------------------------------------------------------------ Steelyard Balance (Classical, column 47)
B(key='HZ_STEELYARD_MAKER', kind='REG', name='Steelyard Maker', tech=STY, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), into='HZ_SCALE_WORKS', gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +1 gold; obsoletes into the Scale Works at Assize of Measures',
  pedia="A steelyard maker forged and filed the long beam of the balance, fitted the hook and the hanging pivot close "
        "to one end, and cast the poise, the single weight that slides along the long arm. The hard part was the "
        "scale on the beam: the maker hung known weights on the hook, moved the poise until the beam lay level, and "
        "cut a mark at each point, so that the steelyard obeyed the law of the lever exactly. Because the beam and the "
        "poise together decide every reading, a careless or dishonest maker could cheat a whole market, and a good "
        "one could sell balances to every stall in it.",
  strategy="Making balances for the market adds production and a little gold. It goes out of use with Assize "
           "of Measures, when the Scale Works takes over its work.",
  icon='A smith\'s bench with a long bronze beam being marked with a chisel, a row of cast weights beside it. Bronze, '
       'dark wood and orange fire glow.',
  splash=None)

B(key='HZ_PUBLIC_WEIGHERS_POST', kind='REG', name="Public Weigher's Post", tech=STY, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), into='HZ_WEIGH_HOUSE', gates=[],
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 3)],
  summary='+1 gold, +10 percent trade route yield; obsoletes into the Weigh House at Assize of Measures',
  pedia="Public scales most likely existed already in ancient Egypt. At a public weigher's post a sworn official "
        "weighed the goods that came through the city gate or were sold in the market, wrote down the weight and "
        "charged a small fee, so that buyer and seller did not have to trust each other's scales. Because goods were "
        "taxed by weight, the right to keep the public scale was valuable: in medieval Europe it belonged to the "
        "sovereign, who could grant it to a city or sell it for ever, and it was often tied to the market dues and "
        "to the staple right that made passing merchants offer their goods for sale in the town.",
  strategy="Sworn weighing at the gate adds a little gold and makes trade routes pay more. It goes out of use with "
           "Assize of Measures, when the Weigh House takes over its work.",
  icon='A heavy wooden beam scale hanging under a little roof beside a city gate, a sack on one pan. Wood brown, '
       'iron and grey stone.',
  splash=None)

# ------------------------------------------------------------------ Assize of Measures (Medieval, column 62)
B(key='HZ_WEIGH_HOUSE', kind='REG', name='Weigh House', tech=ASM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(2)), ('CommerceModifiers', commerce(5)), ('iTradeRouteModifier', 15)],
  props=[], flav=[('GOLD', 4)],
  summary='+2 gold, +5 percent gold, +15 percent trade route yield',
  pedia="A weigh house was a public building where goods were weighed and taxed by weight, run by the town and "
        "usually set near the market square and the town hall. In most of Europe the public scales shared a "
        "multipurpose trade hall with cloth, meat or stores, but in seventeenth-century Holland a building devoted "
        "to weighing alone appeared: its ground floor held nothing but the scales, which were pushed out under a "
        "canopy by day on moveable beams and trolleys and rolled back in at night. Dutch weigh houses are grouped "
        "by form, from the passage type of Leeuwarden, Workum and Franeker to the towers of Haarlem and the "
        "combined forms of Amsterdam, Leiden and Gouda. Their importance faded once uniform national weights and "
        "the taxation of goods by value came in.",
  strategy="The town's great scale adds gold, a gold bonus and much richer trade routes. Two of them are needed for "
           "the National Standards Laboratory.",
  icon='A Dutch brick weigh house with a stepped gable and a big beam scale hanging under its arched front. Red '
       'brick, white stone and dark green.',
  splash=None)

B(key='HZ_HALLMARKING_HALL', kind='REG', name='Hallmarking Hall', tech=ASM, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(3, 0, 1))],
  gp=('UNIT_MERCHANT', 1), props=[('CRIME', -2)], flav=[('GOLD', 4), ('CULTURE', 1)],
  summary='+3 gold, +1 culture, Great Merchant points, crime -2',
  pedia="Hallmarking is Europe's oldest form of consumer protection. Silver bars were already marked under the "
        "authority of the emperor Constans around AD 350; in Paris the Goldsmiths Statute of 1260 under Etienne "
        "Boileau set a standard for silver, and in 1300 Edward I of England required all silver articles to meet "
        "the sterling standard of 92.5 parts in a hundred and to be marked with a leopard's head by the guardians "
        "of the craft. Edward III gave the London goldsmiths their charter in 1327, and in 1478 an assay office "
        "opened in Goldsmiths' Hall, and the letter of its assay master, sworn in each May, was struck beside the "
        "marks and came to be read as a date letter. A hallmarking hall tests the precious metal brought to it and stamps a guarantee that any buyer "
        "can read.",
  strategy="Testing and marking gold and silver adds gold, a little culture and Great Merchants, and keeps fraud "
           "down.",
  icon='A silver goblet on an anvil with a small steel punch striking a leopard\'s-head mark into its base. Silver, '
       'steel and dark red.',
  splash=None)

B(key='HZ_WEIGHTS_AND_MEASURES_OFFICE', kind='REG', name='Weights and Measures Office', tech=ASM,
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(2, 0, 1)), ('iHappiness', 1)],
  props=[('CRIME', -5)], flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+2 gold, +1 culture, +1 happiness, crime -5',
  pedia="Laws on measures mean nothing without inspectors. A weights and measures office keeps the town's copies of "
        "the official standards and sends its officers round the market, the bakers and the alehouses to test the "
        "weights, measures and balances in use, to stamp those that are true and to refuse those that are "
        "false. In England the Assize of Bread and Ale was enforced in this way for centuries, with licences, fines "
        "and the courts of manorial lords, until the Bread Acts of 1822 and 1836 ordered loaves to be sold by the "
        "pound and the old assize was repealed in 1863. The inspectors' stamp on a pint pot or a shop scale told "
        "every customer that the measure had been checked.",
  strategy="Inspectors and stamped measures keep crime down and add gold, culture and contentment.",
  icon='A pewter pint pot with a small stamped verification mark on its rim beside an inspector\'s brass test weights in a box. '
       'Pewter grey, brass and dark blue.',
  splash=None)

B(key='HZ_SCALE_WORKS', kind='REG', name='Scale Works', tech=ASM, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1, 2))],
  props=[('EDUCATION', 1)], flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+2 production, +1 gold, +2 research, education 1',
  pedia="A scale works makes balances for every purpose: great beam scales for the weigh house, counter scales for "
        "shops, small hand balances for money changers and apothecaries, and fine assay balances, kept in glass "
        "cases out of every draught, for the testing of gold and silver. Each needs a beam that is straight, light "
        "and stiff, pivots that turn with as little friction as possible, and sets of weights adjusted against the "
        "town's standards. The makers' skill in knife-edges and fine adjustment later served laboratories, where "
        "chemists weighed reagents and the products of their reactions, and found in the balance one of the most "
        "exact instruments they had.",
  strategy="Precision balances for trade and the laboratory add production, research and a little gold. Two of them "
           "are needed for the National Standards Laboratory.",
  icon='A brass precision balance in a small glass-fronted wooden case, its two pans level. Brass, mahogany and '
       'glass.',
  splash=None)

B(key='HZ_CAPSTONE_MEASURE', kind='NW', name='National Standards Laboratory', tech=ASM, adv='ADVISOR_SCIENCE',
  capstone='MEASURE', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(WEIGH, 2), (SCALE, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([(WEIGH, (1,)), (SCALE, (0, 1)), (WMO, (1,)), (HALL, (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('EDUCATION', 3)], flav=[('SCIENCE', 4), ('GOLD', 4)],
  summary='capstone: every Weigh House, Weights and Measures Office and Hallmarking Hall +1 gold, every Scale Works +1 '
          'research; +3 research, Great Engineer points, education 3; needs 2 Weigh Houses and 2 Scale Works (not '
          'scaled by map size)',
  pedia="National standards laboratories were founded as industry outgrew the market scale. In Germany Werner von "
        "Siemens and Hermann von Helmholtz championed an imperial institute that would join science, technology and "
        "industry, and on 28 March 1887 the Reichstag approved the first budget of the Physikalisch-Technische "
        "Reichsanstalt. Britain set up its National Physical Laboratory at Bushy House in Teddington in 1900 "
        "for standardising and verifying instruments, for testing materials, and for the determination of physical "
        "constants, and in 1901 the United States replaced its small Office of Standard Weights and Measures with "
        "a Bureau of Standards. Such laboratories keep the primary standards of a nation, so that every "
        "instrument in the land can be traced back to them.",
  strategy="The house of the primary standards strengthens every weigh house, hallmarking hall, measures office and "
           "scale works you own. It needs two Weigh Houses and two Scale Works in your empire.",
  icon='A stately laboratory building with a small dome, a gilded standard metre bar and a kilogram weight under a '
       'glass bell in front. Cream, gold and slate grey.',
  splash='A wood-panelled laboratory around 1900: scientists in frock coats and spectacles bend over brass balances '
         'in glass cases and a long comparator for metre bars, while a kilogram weight sits under a double glass '
         'bell on a stone pier. Mahogany, brass, glass and lamp gold.')

# ------------------------------------------------------------------ Quantum Standards (Information, column 141)
B(key='HZ_ELECTRICAL_STANDARDS_LABORATORY', kind='REG', name='Electrical Standards Laboratory', tech=QST,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 8)), ('CommerceModifiers', commerce(0, 10))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='+8 research, +10 percent research, +5 percent production, education 6; needs power',
  pedia="An electrical standards laboratory keeps the volt and the ohm. Its voltage standard is a superconducting "
        "chip cooled to about four degrees above absolute zero, on which many Josephson junctions, driven by "
        "microwaves of a known frequency, produce voltages that depend only on that frequency and the constants of "
        "nature. Its resistance standard is a quantum Hall device, whose resistance in a strong magnetic field at "
        "low temperature falls into exact steps; from 1990 the world calibrated against an agreed value of 25,812.807 "
        "ohms, and since 2019 the value follows exactly from the defined constants. Instruments from industry are "
        "calibrated against these standards, so that a voltmeter in any factory agrees with every other.",
  strategy="The quantum volt and ohm add research, a research bonus and a production bonus in a powered city. The "
           "Kibble Balance makes every one of them stronger.",
  icon='A laboratory bench lined with tall instrument racks, a glowing voltmeter display and coiled cables running '
       'to a steel dewar flask. Steel grey, green display light and copper.',
  splash=None)

B(key='HZ_KIBBLE_BALANCE', kind='WW', name='Kibble Balance', tech=QST, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist([ESL]))],
  eff=[('CommerceChanges', commerce(0, 30)), ('CommerceModifiers', commerce(0, 15)),
       ('GlobalBuildingExtraCommerces', gbec([(ESL, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10)], flav=[('SCIENCE', 7)], nuke=False,
  summary='+30 research, +15 percent research, every Electrical Standards Laboratory +2 research, Great Scientist '
          'points, education 10; needs power, pop 12 and an Electrical Standards Laboratory',
  pedia="In 1975 Bryan Kibble of the National Physical Laboratory in Britain proposed a balance that weighs a mass "
        "against the force of an electric current in a coil, and then measures the same coil moving through the "
        "same magnetic field, so that the troublesome geometry cancels out. The first such watt balance was built at "
        "the laboratory in 1978 and ran until 1988. Calibrated by the Josephson and quantum Hall effects, it ties "
        "mass to the Planck constant. The British instrument went to the National Research Council of Canada in "
        "2009, and in 2017 its team measured the Planck constant to 9.1 parts per billion. With such balances the "
        "General Conference on Weights and Measures could vote in 2018 to retire the platinum kilogram of 1889 and "
        "define the unit by the Planck constant from 20 May 2019. Two months after Kibble's death in 2016 the "
        "instrument was renamed in his honour.",
  strategy="The balance that ended the last artefact of the units brings much research, a research bonus and Great "
           "Scientists, and every Electrical Standards Laboratory you own gains. It needs power and an Electrical "
           "Standards Laboratory in the city.",
  icon='A tall cylindrical metrology instrument with a coil and a small polished weight inside a vacuum bell jar. '
       'Steel, copper and white light.',
  splash='Inside a quiet, spotless metrology laboratory: a tall instrument of polished steel and copper coils stands '
         'under a large glass vacuum bell, a small shining mass on its pan, while a scientist in a white coat checks '
         'readings on a screen beside racks of electronics. Steel, copper, white and soft blue.')

# ------------------------------------------------------------------ Relativistic Geodesy (Transhuman, column 171)
B(key='HZ_OPTICAL_CLOCK_NETWORK', kind='REG', name='Optical Clock Network', tech=RGE, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 20)), ('CommerceModifiers', commerce(0, 10))],
  props=[('EDUCATION', 8)], flav=[('SCIENCE', 6)],
  summary='+20 research, +10 percent research, education 8; needs power',
  pedia="An optical clock network links clocks that count the oscillations of light tuned to trapped atoms, far "
        "faster than the microwave ticks of the caesium clocks that defined the second through the twentieth "
        "century. Compared over optical fibre, two such clocks reveal the difference in gravity between their "
        "sites: one a metre higher runs fast by about one part in ten thousand million million, and the best "
        "clocks resolve a few centimetres. A city that keeps such a network can level its whole territory by time "
        "alone, watch the ground rise and sink, and offer every laboratory a frequency far finer than radio time "
        "signals can carry. Optical clocks are expected to become the standard of time in the coming years.",
  strategy="Clocks that weigh height add much research and a research bonus in a powered city.",
  icon='A glowing cloud of atoms trapped in crossed laser beams inside a small glass cell, a fibre optic cable '
       'leading away. Violet, blue and white.',
  splash=None)

# ------------------------------------------------------------------ Pulsar Timescale (Stellar, column 183)
B(key='HZ_PULSAR_TIMING_ARRAY', kind='REG', name='Pulsar Timing Array', tech=PTS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('bPrereqPower', 1)],
  eff=[('CommerceChanges', commerce(0, 30)), ('CommerceModifiers', commerce(0, 10))],
  props=[('EDUCATION', 10)], flav=[('SCIENCE', 6)],
  summary='+30 research, +10 percent research, education 10; needs power',
  pedia="A pulsar timing array is a set of radio telescopes that time the pulses of dozens of millisecond pulsars "
        "for years on end. In 1983 Hellings and Downs showed that a background of gravitational waves would make "
        "the arrival times of pairs of pulsars wander together in a pattern that depends only on the angle between "
        "them, and arrays in Australia, North America and Europe now look for that signature. The same steadiness "
        "makes the pulsars clocks: averaged over decades, a millisecond pulsar keeps time as well as the best "
        "atomic standards. An array kept by a spacefaring society would combine many pulsars into one timescale "
        "against which every station, ship and probe could set its clock and find its place.",
  strategy="A clock kept by the stars adds a great deal of research and a research bonus in a powered city.",
  icon='A ring of radio dishes pointing at the night sky, thin pulsing beams of light coming down from a bright '
       'star. Black, silver and electric blue.',
  splash=None)


def is_space(e):
    return False


# ====================================================================================== WRITE
def main():
    import emit_jm as X
    want = set(PLAN_MINE)
    if want != set(TECHS):
        sys.exit('techs not matching the plan: %s' % sorted(want ^ set(TECHS)))
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-40s %-32s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    sys.modules.setdefault('gen_jm', sys.modules[__name__])
    main()
