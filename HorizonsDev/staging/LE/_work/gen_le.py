# -*- coding: ascii -*-
"""Generator for Horizons batch LE (round 11 "Grandeur"): the thread "the Ledger" - economics as a science and the
tools by which economies were measured and thought about.

    python gen_le.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LE_CIV4BuildingInfos.xml        ordinary buildings (2 orbital), World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_LE_CIV4GameText.xml   buildings and the four texts of the 7 technologies
  techs_LE.tsv, art_LE.tsv, rehome_LE.tsv, gp_names_LE.tsv, hints_LE.json
No units (notes_LE.md section 2 says why). Prices come from content\\r11\\TECH_PLAN_R11.tsv (cost_col) at every run
(ROUND11_GUIDE 4.2); a technology that is not in the plan yet gets a PROVISIONAL cost_col = the median cost_col of
the live technologies of its draft era, and a line "PROVISIONAL: <type>" is printed. Edit here and re-run; never
hand-edit the generated files. notes_LE.md is by hand. Pattern: round 11 batch RZ (gen_rz.py), round 8 CL.
"""
import io, json, os, re, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LE = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LE))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND3_GUIDE, ROUND9_GUIDE 2)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'LE'

USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_LEDGER)
TRADITION = 'PROMOTION_HZ_TRADITION_LEDGER'


def tradition_known():
    """the block is written only once the promotion exists (live, or staged by batch NA)"""
    if TRADITION in set(R['types']):
        return True
    na = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(na):
        for f in os.listdir(na):
            if f.endswith('PromotionInfos.xml') and ('<Type>%s</Type>' % TRADITION) in io.open(
                    os.path.join(na, f), encoding='utf-8', errors='replace').read():
                return True
    return False


TRADITION_ON = USE_TRADITION and tradition_known()


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
PLAN_LE = dict((d['type'], d) for d in PLAN_ROWS if d.get('round') == '11' and d.get('thread') == THREAD)
PLAN_ALL = dict((d['type'], d) for d in PLAN_ROWS)
DRAFT_LE = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD and d.get('priority') == 'must')
DRAFT_ALL = dict((d['type'], d) for d in read_tsv(DRAFT))

LIVE_COLS = {}
for _d in read_tsv(COLS):
    if _d.get('cost_col', '').strip():
        LIVE_COLS[_d['type']] = float(_d['cost_col'])

LEVEL = {}
for _d in read_tsv(LEVELS):
    if not _d.get('cost_col', '').strip() or not _d.get('rule_REG', '').strip():
        continue
    c = int(float(_d['cost_col']))
    cur = LEVEL.setdefault(c, dict(_d))
    if not cur.get('median_unit') and _d.get('median_unit'):
        cur['median_unit'] = _d['median_unit']

ERA_MAP = {'STELLAR': 'C2C_ERA_GALACTIC'}


def era_type(name):
    name = name.strip().upper()
    if name.startswith('C2C_ERA_'):
        return name
    return ERA_MAP.get(name, 'C2C_ERA_' + name)


def era_median_cost_col(era):
    vals = []
    for t, i in R['techs'].items():
        if not i.get('enabled') or i.get('era') != era:
            continue
        if t in PLAN_ALL and PLAN_ALL[t].get('cost_col', '').strip():
            vals.append(float(PLAN_ALL[t]['cost_col']))
        elif t in LIVE_COLS:
            vals.append(LIVE_COLS[t])
    return int(round(statistics.median(vals)))


PROVISIONAL = []


def cost_col(tech):
    if tech in PLAN_ALL and PLAN_ALL[tech].get('cost_col', '').strip():
        return int(float(PLAN_ALL[tech]['cost_col']))
    if tech in LIVE_COLS:
        return int(LIVE_COLS[tech])
    if tech in DRAFT_ALL:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_median_cost_col(era_type(DRAFT_ALL[tech]['era']))
    raise KeyError('no cost column for %s' % tech)


def cost(e):
    """House rule at the most advanced cost column of PrereqTech: rule_REG / rule_NW / rule_WW."""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def tech_era(tech):
    if tech in PLAN_LE:
        return era_type(PLAN_LE[tech]['era'])
    return era_type(DRAFT_LE[tech]['era'])


def tech_name(t):
    if t in PLAN_ALL and PLAN_ALL[t].get('name'):
        return PLAN_ALL[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


# ------------------------------------------------------------------ XML value helpers (CL / RZ pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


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


MER, SCI = 'SPECIALIST_MERCHANT', 'SPECIALIST_SCIENTIST'
PT, PA, MAR, NAC, GT, MD, NCA = (
    'TECH_HZ_PRICE_THEORY', 'TECH_HZ_POLITICAL_ARITHMETIC', 'TECH_HZ_MARGINALISM', 'TECH_HZ_NATIONAL_ACCOUNTS',
    'TECH_HZ_GAME_THEORY', 'TECH_HZ_MECHANISM_DESIGN', 'TECH_HZ_NATURAL_CAPITAL_ACCOUNTS')
ORDER = [PT, PA, MAR, NAC, GT, MD, NCA]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_SCIENCE:3', '',
    'Martin de Azpilcueta, Comentario resolutorio de cambios (Salamanca, 1556): the closing sentence of the passage on '
    'the value of money, "La causa de lo cual es que el dinero vale mas donde y cuando hay falta de el, que donde y '
    'cuando hay abundancia", as printed in es.wikipedia "Martin de Azpilcueta" (citing M. Artola, Textos fundamentales '
    'para la Historia, 1982, p. 230); English: a literal translation by review r11-rev-t6 (the Grice-Hutchinson wording '
    'of 1952 could not be seen on any fetched page)',
    "Price theory asks why things cost what they cost, and why prices as a whole rise and fall. The scholastic "
    "teachers of the medieval universities debated the just price and came to accept the common price of an open "
    "market as just. About 1360 the French scholar Nicole Oresme argued in his treatise on money that the coinage "
    "belongs to the whole community and that a prince who debases it levies a hidden tax. In a memorandum on coinage "
    "of 1526 Nicolaus Copernicus observed that bad coin drives good coin out of circulation, a rule later named after "
    "the English financier Thomas Gresham. When the silver of the Americas reached Europe, prices rose for a century. "
    "Martin de Azpilcueta of Salamanca in 1556 and Jean Bodin in 1568 explained the rise by the plenty of money: where "
    "money is abundant, goods are dear. This quantity theory of money became the ground on which mercantilists and, "
    "later, classical economists argued.",
    '"Money is worth more where and when there is a lack of it than where and when there is abundance." - Martin de '
    'Azpilcueta',
    "Price Theory brings the Price Current Office and the School of Salamanca.",
    'A pair of brass balance scales with a small heap of silver coins in one pan and a sheaf of wheat in the other. '
    'Brass gold, silver and straw yellow.')
TECHS[PA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:4', '',
    'William Petty, A Treatise of Ireland (1687), dedication "To the Kings Most Excellent Majestie", in The Economic '
    'Writings of Sir William Petty, ed. C. H. Hull (Cambridge, 1899), vol. 2 - wording as printed there (archive.org '
    'economicwriting01pettgoog; review r11-rev-t6 replaced the Political Arithmetick preface line, which could not be '
    'seen on any fetched page)',
    "Political arithmetic was the art of reasoning about a state by counting it. William Petty, physician to the "
    "English army in Ireland, had directed the Down Survey of Irish land in 1655 and 1656; in his Political "
    "Arithmetick, written in the 1670s and printed in 1690, he set out to argue only in terms of number, weight and "
    "measure. His friend John Graunt had already estimated the population of London from the weekly bills of burials "
    "in 1662. Gregory King drew up a table of the incomes of every rank of English society for the year 1688, and in "
    "France Marshal Vauban founded his proposal for a single royal tax of one tenth (1707) on estimates of the people "
    "and produce of the kingdom. Governments learned to want such numbers: from 1749 Sweden ordered every parish to "
    "report its births, deaths and living each year, the oldest national population statistics that still continue. "
    "Counting became the habit from which statistics and economics grew.",
    '"When I find out puzling and preplext Matters, that may be brought to Terms of Number, Weight and Measure, and '
    'consequently be made demonstrable ..." - William Petty',
    "Political Arithmetic brings the Statistical Table Office and the Down Survey.",
    'An open ledger with columns of figures and a small inked map of fields beside a surveyor\'s chain. Cream paper, '
    'black ink and brown leather.')
TECHS[MAR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GOLD:4', '',
    'W. Stanley Jevons, The Theory of Political Economy (London: Macmillan, 1871), chapter I, Introduction (wording and source as Wikiquote prints them, which cites p. 37 of the 2nd edition, 1879; '
    'Online Library of Liberty)',
    "Classical economists had explained value by the labour and cost that go into a thing, yet water, without which "
    "no one can live, is cheap, while diamonds are dear. Between 1871 and 1874 three men answered the puzzle "
    "independently: William Stanley Jevons in England with The Theory of Political Economy (1871), Carl Menger in "
    "Vienna with his Principles of Economics (1871) and Leon Walras in Lausanne with his Elements of Pure Economics "
    "(1874). Value, they said, depends on the usefulness of the last unit, the margin, and that usefulness falls as one "
    "has more of a thing. The idea let economists use the calculus, and Walras wrote down a whole economy as a system "
    "of equations in which all markets clear together, the first model of general equilibrium. Alfred Marshall's "
    "Principles of Economics (1890) joined the margin to supply, demand and cost in diagrams that are still taught, "
    "and economics became a university subject of its own.",
    '"Repeated reflection and inquiry have led me to the somewhat novel opinion, that value depends entirely upon '
    'utility." - William Stanley Jevons',
    "Marginalism brings the Faculty of Economics, the teaching house of the new science.",
    'A smooth curve falling from left to right on squared paper, a few small dots marking the last step of a staircase '
    'beneath it. Graph green, white and black.')
TECHS[NAC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_SCIENCE:3', '',
    'Simon Kuznets, National Income, 1929-1932, Letter from the Acting Secretary of Commerce, 73rd Congress, 2nd '
    'Session, Senate Document No. 124 (Washington, 1934), p. 7 (FRASER, Federal Reserve Bank of St. Louis); en.wikipedia "Gross domestic product" prints the wording (with "therefore,") '
    'but places it once in the 1934 report and once in a 1937 report - the quotation line names no year',
    "National accounts add up everything a country produces, earns and spends in one consistent set of books. Writers "
    "since Petty and King had guessed at the national income, but the Great Depression made governments want to know "
    "how far it had fallen. In 1932 the United States Senate asked the Department of Commerce for estimates, and Simon "
    "Kuznets led the work; his report, National Income, 1929-1932, went to the Senate in January 1934. In Britain James "
    "Meade and Richard Stone, working in the War Cabinet Offices, built a full set of income and expenditure accounts "
    "that was published with the budget of 1941 to plan the war economy. After the war the United Nations published a "
    "standard System of National Accounts (1953), and gross national product, later gross domestic product, became "
    "the number by which governments steered demand and by which the world compared, lent and planned. Kuznets warned "
    "from the start that such a number does not measure welfare. Kuznets received the Nobel prize in 1971, Stone in "
    "1984.",
    '"The welfare of a nation can, therefore, scarcely be inferred from a measurement of national income as defined '
    'above." - Simon Kuznets',
    "National Accounts brings the National Accounts Bureau, the Phillips Machine and the Cowles Commission, the "
    "capstone of the Ledger.",
    'A round pie chart split into coloured slices beside a bar chart of rising columns, printed on a government report '
    'cover. Navy blue, red and white.')
TECHS[GT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_MILITARY:2;FLAVOR_GOLD:2', '',
    'John von Neumann and Oskar Morgenstern, Theory of Games and Economic Behavior (Princeton University Press, 1944) - '
    'the title of the book, an honest epigraph (review r11-rev-t6: the section 1.1.2 sentence could not be seen on any '
    'fetched page - en.wikiquote and the archive.org text failed)',
    "Game theory is the mathematics of decisions that depend on what others decide. In 1928 John von Neumann proved the "
    "minimax theorem: in a game of two players in which one wins what the other loses, each has a best mixed strategy, "
    "and the game has a value that both can be sure of. With the economist Oskar Morgenstern he wrote Theory of Games "
    "and Economic Behavior (Princeton, 1944), which treated markets and bargaining as games of strategy. In 1950 John "
    "Nash, a graduate student at Princeton, defined the equilibrium that bears his name, a set of choices from which no "
    "player gains by changing alone, and in the same year Merrill Flood and Melvin Dresher at the RAND Corporation ran "
    "the experiment that Albert Tucker named the prisoner's dilemma. Cold War strategists used the theory to reason "
    "about deterrence, and economists to model firms that watch each other's prices. Nash shared the Nobel prize in "
    "economics in 1994.",
    '"Theory of Games and Economic Behavior." - John von Neumann and Oskar Morgenstern, title of their book, 1944',
    "Game Theory brings the Experimental Games Laboratory and Fine Hall.",
    'A two-by-two grid of four boxes, two small chess pawns of different colours facing each other across it. Black, '
    'white and steel blue.')
TECHS[MD] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:1', '',
    'United States Code, Title 47, section 309(j)(3)(B), added by the Omnibus Budget Reconciliation Act of 1993, Pub. '
    'L. 103-66, section 6002 (an honest epigraph from the statute; Cornell LII text)',
    "Most of economics studies the markets that exist; mechanism design asks how to build the rules of a market so that "
    "it does what its makers want even when everyone pursues their own ends. Leonid Hurwicz framed the question between "
    "1960 and 1973: good rules must make it worthwhile for people to tell the truth about what they know. In 1961 "
    "William Vickrey showed that in a sealed auction in which the highest bidder pays the second-highest bid, the best "
    "strategy is to bid one's true value. David Gale and Lloyd Shapley described in 1962 a way to match students to "
    "colleges so that no student and college would both rather be matched to each other. In the 1990s the ideas left "
    "the blackboard: from 1994 governments sold radio licences in auctions designed by economists, the American match "
    "of young doctors to hospitals was redesigned in 1998, and in the 2000s kidney exchanges began to pair donors and patients. "
    "Hurwicz shared the Nobel prize in 2007, Shapley in 2012.",
    '"...promoting economic opportunity and competition and ensuring that new and innovative technologies are readily '
    'accessible to the American people..." - United States Code, Title 47',
    "Mechanism Design brings the Spectrum Auction Office and the Kidney Exchange Clearinghouse.",
    'A wooden auction gavel resting across a branching diagram of lines that connect dots on the left to dots on the '
    'right. Walnut brown, white and teal.')
TECHS[NCA] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:4;FLAVOR_SCIENCE:2', '',
    'Kenneth E. Boulding, "The Economics of the Coming Spaceship Earth", in H. Jarrett (ed.), Environmental Quality in '
    'a Growing Economy (Baltimore: Johns Hopkins / Resources for the Future, 1966), pp. 3-14, at p. 8 (Wikiquote)',
    "National accounts count what a country produces but not what it uses up: a forest cut down appears as income, and "
    "nothing is written off for the forest. From the 1970s economists and statisticians tried to correct the books. "
    "The United Nations published a first handbook of integrated environmental and economic accounting in 1993, and in "
    "2012 its Statistical Commission adopted the System of Environmental-Economic Accounting as an international "
    "standard, with accounts for ecosystems following in 2021. A commission set up by the French government reported in "
    "2009 that measures of output should be joined by measures of wealth, nature included, and a review for the British "
    "Treasury in 2021 set out the economics of biodiversity. A sealed space habitat makes the idea literal: its air, "
    "water, soil and living cultures are its capital, every kilogram is tracked, and a city that spends them as income "
    "does not survive for long. Closed economies are run on such accounts.",
    '"...the earth has become a single spaceship, without unlimited reservoirs of anything, either for extraction or '
    'for pollution..." - Kenneth Boulding',
    "Natural Capital Accounts brings the Habitat Ledger Office and the Natural Capital Registry for space cities.",
    'A green leaf and a blue water drop set side by side on the two pans of a balance, a small ring habitat behind them. '
    'Leaf green, water blue and silver.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space = the ROUND9_GUIDE 5 cap the building sits under (notes section 4)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


PRICE, TABLE, FACULTY, BUREAU, GAMES, LEDGER = (
    'BUILDING_HZ_PRICE_CURRENT_OFFICE', 'BUILDING_HZ_STATISTICAL_TABLE_OFFICE', 'BUILDING_HZ_FACULTY_OF_ECONOMICS',
    'BUILDING_HZ_NATIONAL_ACCOUNTS_BUREAU', 'BUILDING_HZ_EXPERIMENTAL_GAMES_LABORATORY', 'BUILDING_HZ_HABITAT_LEDGER_OFFICE')

# ------------------------------------------------------------------ Price Theory (Medieval)
B(key='HZ_PRICE_CURRENT_OFFICE', kind='REG', name='Price Current Office', tech=PT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_MARKET', 'BUILDING_SUPERMARKET', 'BUILDING_HYPERMARKET']))],
  eff=[('CommerceChanges', commerce(3, 1)), ('SpecialistCounts', specialists([(MER, 1)]))],
  props=[], flav=[('GOLD', 4), ('SCIENCE', 1)],
  summary='+3 gold, +1 research, 1 Merchant slot; needs a Market',
  pedia="A merchant could trade at a distance only if he knew what goods fetched in other markets. The merchants of "
        "the Italian cities sent lists of current prices with their letters, and the archive of Francesco di Marco "
        "Datini of Prato, who died in 1410, holds some 150,000 papers of his business, full of the prices of distant "
        "markets. In the great exchanges of the late sixteenth century the lists became public: in Amsterdam sworn "
        "brokers printed a weekly price current, a sheet of the going prices of the goods traded on the exchange, and "
        "similar sheets followed in London, Hamburg and other ports. They let traders compare markets, settle contracts and judge "
        "when to buy, and centuries later historians used them to trace the great price rise.",
  strategy="Lists of market prices help merchants and add gold, a little research and a place for a merchant where a "
           "Market stands. Two of them help the Cowles Commission grow stronger.",
  icon='A printed sheet of paper with two neat columns of goods and figures, pinned to a wooden board beside a quill. '
       'Cream paper, black print and oak brown.',
  splash=None)

B(key='HZ_SCHOOL_OF_SALAMANCA', kind='WW', name='School of Salamanca', tech=PT, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  # review r11-rev-t6: the player-wide "+1 gold +1 research on every Price Current Office" removed (12.7 per 1,000 =
  # 1.89 x the Medieval median; now about 1.2 x)
  eff=[('CommerceChanges', commerce(5, 5, 3))] + culture_doubling(1) + [('CommerceModifiers', commerce(10))],
  gp=('UNIT_MERCHANT', 3), props=[('EDUCATION', 8)], flav=[('GOLD', 5), ('SCIENCE', 4), ('CULTURE', 2)], nuke=True,
  summary='+5 gold, +5 research, +3 culture (doubles), +10 percent gold, Great Merchant points, education 8; needs pop 6 and a University',
  pedia="In the sixteenth century the theologians of the University of Salamanca turned the "
        "questions that merchants brought to their confessors into a science of the market. Francisco de Vitoria, who "
        "held the chief chair of theology from 1526, taught a generation of Dominicans to reason about trade, conquest "
        "and contracts from natural law. Domingo de Soto and Martin de Azpilcueta wrote on exchange and money, Tomas de "
        "Mercado on the merchants of Seville, and the Jesuit Luis de Molina on just prices. They held that a just "
        "price was the common price of the market, that money is worth more where it is scarce, and that the treasure "
        "of the Indies had raised the prices of Spain. Their lectures filled the halls of the Escuelas Mayores behind "
        "its carved plateresque facade. Historians of economics rediscovered the school in the twentieth century.",
  strategy="The theologians who explained the market bring gold, research, lasting culture and Great Merchants. It "
           "needs a University in the city.",
  icon='A richly carved sandstone university facade with a round medallion in its centre. Golden sandstone and deep '
       'shadow.',
  splash='The courtyard of the University of Salamanca about 1560: a golden sandstone facade carved like lace rises '
         'behind arcades, while black-robed Dominican friars and students in gowns argue in pairs, one holding up a '
         'silver coin, another an open book. Golden sandstone, black and white robes, blue Castilian sky.')

# ------------------------------------------------------------------ Political Arithmetic (Renaissance)
B(key='HZ_STATISTICAL_TABLE_OFFICE', kind='REG', name='Statistical Table Office', tech=PA, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_COURTHOUSE', 'BUILDING_TAX_OFFICE']))],
  eff=[('CommerceChanges', commerce(2, 2)), ('iMaintenanceModifier', -5)],
  props=[('EDUCATION', 2)], flav=[('GOLD', 3), ('SCIENCE', 2)],
  summary='+2 gold, +2 research, -5 percent maintenance, education 2; needs a Courthouse or a Tax Office',
  pedia="Political arithmetic needed numbers, and states began to collect them as a duty of their officials. In 1749 "
        "Sweden, which then included Finland, set up its Tabellverk, the office for tabulation: every parish priest "
        "filled in printed tables of the births, marriages and deaths of the year and, every few years, of the living "
        "by age, sex and calling, and sent them through the deans and the provincial governors to Stockholm. The "
        "astronomer Pehr Wargentin, secretary of the Academy of Sciences, led the work and in 1766 published a study "
        "of mortality in Sweden drawn from the tables. Other states copied the scheme, and such table offices grew into the statistical "
        "bureaus of the nineteenth century, the ancestors of every national statistics office.",
  strategy="A clerk's office that counts the city lowers its upkeep and adds gold and research. Two of them are needed "
           "for the Cowles Commission.",
  icon='A tall wooden cabinet of pigeonholes stuffed with rolled printed tables, an inkwell on its ledge. Oak brown, '
       'cream paper and black.',
  splash=None)

B(key='HZ_DOWN_SURVEY', kind='WW', name='Down Survey', tech=PA, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist([TABLE]))],
  # review r11-rev-t6: the player-wide "+1 gold +1 research on every Statistical Table Office" removed (9.1 per 1,000
  # = 2.24 x the Renaissance median; now about 1.3 x)
  eff=[('CommerceChanges', commerce(5, 5, 2)), ('iMaintenanceModifier', -10)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6)], flav=[('GOLD', 4), ('SCIENCE', 4)], nuke=True,
  summary='+5 gold, +5 research, +2 culture, -10 percent maintenance, Great Scientist points, education 6; needs pop 6 and a Statistical Table Office',
  pedia="After the conquest of Ireland by the army of the English Commonwealth, the lands of those judged to be rebels "
        "were confiscated to pay the soldiers and the investors who had financed the war. William Petty, "
        "physician-general of the army, contracted in December 1654 to map them, and in about thirteen months of 1655 "
        "and 1656 his surveyors, many of them discharged soldiers trained to carry the chain, measured the forfeited "
        "land barony by barony and parish by parish. It was the first detailed survey of a whole conquered country, called "
        "the Down Survey because its measurements were set down on maps. The originals burned in Dublin in 1711 and the "
        "official copies in 1922, but Petty's own set, captured at sea by a French ship in 1707, survives in Paris. The survey "
        "decided who owned the land of Ireland for generations.",
  strategy="The first survey of a whole country brings gold, research and Great Scientists and cuts the city's "
           "upkeep. It needs a Statistical Table Office in the city.",
  icon='A large hand-drawn map of fields and parish boundaries on parchment, a surveyor\'s chain coiled across it. '
       'Parchment, sepia ink and iron grey.',
  splash='Green Irish hills in 1655: a party of surveyors in buff coats stretch a long iron chain between wooden poles '
         'across a field, one kneeling to read a compass on a tripod, another writing figures in a book, low stone '
         'walls and a ruined tower behind them under a grey sky. Green, buff, iron grey and pale sky.')

# ------------------------------------------------------------------ Marginalism (Industrial)
B(key='HZ_FACULTY_OF_ECONOMICS', kind='REG', name='Faculty of Economics', tech=MAR, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(2, 4)), ('SpecialistCounts', specialists([(MER, 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 4), ('GOLD', 3)],
  summary='+2 gold, +4 research, 1 Merchant slot, education 4; needs a University',
  pedia="Economics entered the universities as a part of moral philosophy, of law or of the training of officials, and "
        "the marginal revolution made it a subject of its own. Leon Walras taught political economy at the Academy of "
        "Lausanne from 1870 and Carl Menger at the University of Vienna from 1873, each founding a school of followers. "
        "In Cambridge Alfred Marshall persuaded the university in 1903 to create a separate examination in economics, "
        "the Economics Tripos, with its own teachers and students. Societies and journals followed, the American "
        "Economic Association from 1885 and the Economic Journal from 1891. Faculties of economics trained the civil "
        "servants, bankers and statisticians whom states and businesses now needed.",
  strategy="A faculty of the new science adds research, some gold and a place for a merchant where a University "
           "stands. Two of them are needed for the Cowles Commission.",
  icon='A red-brick lecture hall front with a blackboard visible through a tall window, a supply and demand cross '
       'chalked on it. Red brick, slate black and chalk white.',
  splash=None)

# ------------------------------------------------------------------ National Accounts (Atomic)
B(key='HZ_NATIONAL_ACCOUNTS_BUREAU', kind='REG', name='National Accounts Bureau', tech=NAC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist([TABLE, 'BUILDING_TAX_OFFICE']))],
  eff=[('CommerceChanges', commerce(5, 3)), ('iMaintenanceModifier', -5)],
  props=[('EDUCATION', 3)], flav=[('GOLD', 5), ('SCIENCE', 2)],
  summary='+5 gold, +3 research, -5 percent maintenance, education 3; needs a Statistical Table Office or a Tax Office',
  pedia="A national accounts office gathers the returns of tax offices, firms, banks, farms and households and fits "
        "them into one set of books for the whole economy, in which what is produced must equal what is earned and what "
        "is spent. The United States Department of Commerce made national income estimates a regular task after "
        "Kuznets' report of 1934, and Britain set up a Central Statistical Office in 1941 to prepare the accounts for "
        "the war budget. Such bureaus publish their figures every quarter; ministries, markets and central banks wait "
        "for them, and a revision can change policy. Their methods follow the international standard first agreed at "
        "the United Nations in 1953.",
  strategy="An office that keeps the nation's books adds gold and research and trims the city's upkeep. The Phillips "
           "Machine makes every bureau stronger.",
  icon='A grey office block front with rows of windows and a large bound book of accounts on a desk in front. Concrete '
       'grey, navy and white.',
  splash=None)

B(key='HZ_PHILLIPS_MACHINE', kind='WW', name='Phillips Machine', tech=NAC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist([FACULTY]))],
  eff=[('CommerceChanges', commerce(10, 10, 3)), ('CommerceModifiers', commerce(10, 10)),
       ('GlobalBuildingExtraCommerces', gbec([(BUREAU, (2, 1))]))],
  gp=('UNIT_MERCHANT', 3), props=[('EDUCATION', 8), ('TOURISM', 2)], flav=[('GOLD', 5), ('SCIENCE', 4)], nuke=True,
  summary='+10 gold, +10 research, +3 culture, +10 percent gold and research, every National Accounts Bureau +2 gold '
          '+1 research, Great Merchant points, education 8, tourism 2; needs pop 8 and a Faculty of Economics',
  pedia="In 1949 Bill Phillips, a New Zealand engineer studying economics at the London School of Economics, built a "
        "model of the British economy that ran on water. With his fellow student Walter Newlyn he made it in a garage "
        "in Croydon from tanks, pipes and valves, partly from war surplus: coloured water stood for money and flowed "
        "from income into spending, taxes, savings, investment and imports, and the levels in the tanks showed what a "
        "change in taxes or interest would do to the national income. Shown at the school in 1949, it was named MONIAC, "
        "the Monetary National Income Analogue Computer, and about a dozen were built for universities, a central bank "
        "and a company. Phillips later gave his name to the Phillips curve (1958). Machines survive in the Science "
        "Museum in London, at Cambridge and in New Zealand.",
  strategy="The water computer of the economy brings gold, research and Great Merchants, and every National Accounts "
           "Bureau you own works better. It needs a Faculty of Economics in the city.",
  icon='A tall wooden board holding clear plastic tanks and tubes filled with red water, small valves and floats on '
       'strings. Wood brown, clear plastic and red.',
  splash='A lecture room at the London School of Economics in 1949: a two-metre wooden frame of transparent tanks and '
         'tubes of red water stands against the wall, while a young man in shirtsleeves turns a valve and a group of '
         'professors in tweed jackets watch the water levels shift. Warm wood, red water, grey tweed and window light.')

B(key='HZ_CAPSTONE_LEDGER', kind='NW', name='Cowles Commission', tech=NAC, adv='ADVISOR_ECONOMY',
  capstone='LEDGER', sizes=(1, 0, 0, 2),
  # review r11-rev-t6: bForceNoPrereqScaling as round 8's CAPSTONE_BELL (CU) - the count stays 2 + 2 on the Giant map;
  # trimmed to the capstone rule EXACTLY (tools/capstone_plan.py: 1.5 x own iCost 3370 x Atomic median 5.24 / 1000 =
  # 26.5; it was 53.7): three GlobalBuildingExtraCommerces lines = 27.6; the Price Current Office and Games Laboratory
  # lines, own commerce, Great Merchant points and education went
  gates=[('PrereqAmountBuildings', amount([(TABLE, 2), (FACULTY, 2)])), ('bForceNoPrereqScaling', 1)],
  # integration r11 (DECISIONS_R11 23): investment = own 3370 + 2 x 495 + 2 x 870 = 6100; target 1.5 x 6100 x 5.24 /
  # 1000 = 47.9; Table Office and Bureau +1/+1 -> +2/+2 gold and research: value 49.2
  eff=[('GlobalBuildingExtraCommerces', gbec([(TABLE, (2, 2)), (FACULTY, (0, 1)), (BUREAU, (2, 2))]))],
  props=[], flav=[('GOLD', 5), ('SCIENCE', 4)],
  summary='capstone: every Statistical Table Office +2 gold +2 research, Faculty of Economics +1 research, National '
          'Accounts Bureau +2 gold +2 research; Tradition of the Ledger for '
          'units trained here; needs 2 Statistical Table Offices and 2 Faculties of Economics',
  pedia="The Cowles Commission for Research in Economics was founded in 1932 in Colorado Springs by Alfred Cowles, an "
        "investment adviser who wanted to know whether the forecasters of the stock market could forecast at all, and "
        "who began by comparing the advice of investment newsletters with the market itself. Its later motto, Theory and Measurement, said what it stood for. The commission paid "
        "for the new journal of the Econometric Society and moved to the University of Chicago in 1939. Under Jacob "
        "Marschak and Tjalling Koopmans in the 1940s it gave economics its statistical methods for systems of "
        "equations, the activity analysis that grew into linear programming, Kenneth Arrow's theory of social choice "
        "and, with Gerard Debreu, the proof that a general equilibrium can exist. It moved to Yale University in 1955 "
        "as the Cowles Foundation, and many of its members later received the Nobel prize.",
  strategy="The institute of theory and measurement strengthens every table office, faculty of economics and "
           "accounts bureau you own and gives units trained here the Tradition of the Ledger. It needs two "
           "Statistical Table Offices and two Faculties of Economics in your empire.",
  icon='A brass laboratory balance standing on a stack of bound volumes of statistics. Brass, dark green cloth and '
       'cream.',
  splash='A wood-panelled seminar room at the University of Chicago in the 1940s: men in suits and a woman in a tweed '
         'jacket sit around a long table covered with papers full of equations, one man writing a system of equations on '
         'a blackboard, a mechanical calculating machine at the end of the table. Dark wood, chalk white, grey suits.')

# ------------------------------------------------------------------ Game Theory (Atomic)
B(key='HZ_EXPERIMENTAL_GAMES_LABORATORY', kind='REG', name='Experimental Games Laboratory', tech=GT,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 5, 0, 2)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('ESPIONAGE', 1)],
  summary='+5 research, +2 espionage, 1 Scientist slot, education 4; needs a University',
  pedia="Game theory said how rational players ought to choose; experiments asked how real people do. In January 1950 "
        "Merrill Flood and Melvin Dresher of the RAND Corporation in Santa Monica had two colleagues play a hundred "
        "rounds of a game in which each did better by betraying the other, though both did better if neither did, and "
        "found that the players cooperated more often than the theory expected. Albert Tucker told the game that spring "
        "as a story of two prisoners, and the prisoner's dilemma became the most studied game of all. Edward Chamberlin "
        "had already run a market among his students at Harvard in 1948. Laboratories of experimental economics, with "
        "paid volunteers at networked terminals, grew from such trials, and their results changed the theory.",
  strategy="Volunteers playing games for real money add research, a little espionage and a place for a scientist where "
           "a University stands. Fine Hall makes every laboratory stronger.",
  icon='Two small desks facing each other across a low partition, a card with two choices on each. Pale wood, white '
       'and steel blue.',
  splash=None)

B(key='HZ_FINE_HALL', kind='WW', name='Fine Hall', tech=GT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  # review r11-rev-t6: research 15 -> 17 (5.20 per 1,000 was under the Atomic median 5.24 at the final price)
  eff=[('CommerceChanges', commerce(0, 17, 4)), ('CommerceModifiers', commerce(0, 15)),
       ('GlobalBuildingExtraCommerces', gbec([(GAMES, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 10), ('TOURISM', 2)], flav=[('SCIENCE', 6), ('CULTURE', 2)],
  nuke=True,
  summary='+17 research, +4 culture, +15 percent research, every Experimental Games Laboratory +2 research, Great '
          'Scientist points, education 10, tourism 2; needs pop 8 and a University',
  pedia="Fine Hall, the mathematics building of Princeton University, was finished in 1931, paid for by the "
        "university trustee Thomas D. Jones in memory of his friend Henry Burchard Fine, the dean who had made "
        "Princeton a centre of mathematics; when the costs rose, Jones answered that nothing was too good for Harry "
        "Fine. From 1933 until 1939 it also housed the new Institute for Advanced Study, with Albert Einstein and John "
        "von Neumann among its first professors, and in 1944 von Neumann and Oskar Morgenstern published their Theory "
        "of Games and Economic Behavior at Princeton. In 1948 or 1949 the graduate student John Nash rediscovered a "
        "game of linking hexagons that the Danish designer Piet Hein had invented in 1942; his fellow players called "
        "it Nash, and it is known today as Hex. In 1950 Nash wrote his short thesis on non-cooperative games, the work "
        "for which he shared the Nobel prize in economics in 1994.",
  strategy="The home of the game theorists brings much research, a research bonus and Great Scientists, and every "
           "Experimental Games Laboratory you own learns faster. It needs a University in the city.",
  icon='A collegiate Gothic stone building with tall leaded windows and a slate roof. Grey stone, slate and warm window '
       'light.',
  splash='Afternoon tea in the common room of Fine Hall, Princeton, about 1950: a panelled room with a stone fireplace '
         'and tall leaded windows, young men in sweaters bent over a Go board and a chessboard, an older man in a suit '
         'with a teacup watching, a blackboard of formulas behind. Dark oak, warm lamplight, grey stone.')

# ------------------------------------------------------------------ Mechanism Design (Information)
B(key='HZ_SPECTRUM_AUCTION_OFFICE', kind='REG', name='Spectrum Auction Office', tech=MD, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_BROADCAST_TOWER', 'BUILDING_LOCAL_RADIO_STATION']))],
  eff=[('CommerceChanges', commerce(9, 2))],
  props=[], flav=[('GOLD', 5)],
  summary='+9 gold, +2 research; needs a Broadcast Tower or a Local Radio Station',
  pedia="Radio frequencies were long handed out by officials to whoever made the best case for them, or by lottery. In "
        "1959 the economist Ronald Coase argued that they should be sold to the highest bidder like any other scarce "
        "resource. New Zealand was among the first to auction spectrum, and in July 1994 the United States Federal "
        "Communications Commission ran its first auction under a design worked out by economists: many licences were "
        "offered at once over many rounds, so that bidders could put together the regions and bands that fitted "
        "together. The method raised large sums and spread to many countries, and auctions designed in the same way "
        "now also sell emission permits and contracts for electricity.",
  strategy="Selling the airwaves by well-designed auctions adds gold and a little research where broadcasting has "
           "begun.",
  icon='A radio mast with curved signal waves, a small auction gavel at its foot. Steel grey, signal orange and white.',
  splash=None)

B(key='HZ_KIDNEY_EXCHANGE_CLEARINGHOUSE', kind='REG', name='Kidney Exchange Clearinghouse', tech=MD,
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HOSPITAL']))],
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 3))],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, +3 research; needs a Hospital',
  pedia="A patient who needs a kidney often has a willing relative or friend whose kidney does not match. In a paired "
        "exchange two such pairs swap donors, so that each patient receives a kidney from a stranger; the first were "
        "carried out in South Korea in 1991 and in the United States in 2000. Finding swaps among hundreds of pairs, in "
        "cycles and in chains begun by a generous stranger, is a matching problem of the kind David Gale and Lloyd "
        "Shapley had studied in 1962. From 2004 a national programme in the Netherlands and clearinghouses in New England and elsewhere matched "
        "donors and patients with algorithms written by economists and computer scientists, and thousands of patients "
        "received a kidney who would otherwise have waited years.",
  strategy="Matching donors and patients across many hospitals adds health and some research where a Hospital "
           "stands.",
  icon='Two pairs of linked circles joined by crossing curved arrows, a small medical cross above. Teal, white and '
       'soft red.',
  splash=None)

# ------------------------------------------------------------------ Natural Capital Accounts (Transhuman) - space
B(key='HZ_HABITAT_LEDGER_OFFICE', kind='REG', name='Habitat Ledger Office', tech=NCA, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 30 of 60, maintenance -5 (its one percent '
  'modifier), health 1 of 5',
  gates=[],
  eff=[('CommerceChanges', commerce(15, 15)), ('iHealth', 1), ('iMaintenanceModifier', -5)],
  props=[], flav=[('GOLD', 5), ('GROWTH', 2)],
  summary='space: +15 gold, +15 research, +1 health, -5 percent maintenance',
  pedia="A space city lives on its stocks: tonnes of water, oxygen and nitrogen, the carbon in its gardens, the "
        "reserve in its batteries. The Habitat Ledger Office keeps them as a balance sheet in the manner of the "
        "environmental-economic accounts the United Nations adopted in 2012: every flow into the recyclers and out "
        "through leaks and vents is booked, every loss must be made good by imports or by growth, and the council sees "
        "each month whether the habitat lives on its income or on its capital. Small leaks found early are the "
        "cheapest savings a habitat ever makes.",
  strategy="Keeping the habitat's air, water and power as a balance sheet adds gold, research and a little health and "
           "trims upkeep in a space city.",
  icon='A ring-shaped space habitat seen edge-on above a page of balanced columns, small tank symbols beside the '
       'figures. Silver, ledger green and black.',
  splash=None)

B(key='HZ_NATURAL_CAPITAL_REGISTRY', kind='REG', name='Natural Capital Registry', tech=NCA, adv='ADVISOR_GROWTH',
  cats=SPACE, sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 35 of 60, one percent modifier of 3, '
  'happiness + health 3 of 5',
  gates=[('PrereqInCityBuildings', blist([LEDGER]))],
  eff=[('CommerceChanges', commerce(10, 20, 5)), ('CommerceModifiers', commerce(0, 3)), ('iHappiness', 1),
       ('iHealth', 2)],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 3)],
  summary='space: +10 gold, +20 research, +5 culture, +3 percent research, +1 happiness, +2 health; needs a Habitat '
          'Ledger Office',
  pedia="Where the Ledger Office counts tonnes, the Natural Capital Registry counts living things: the soil of the farm "
        "decks, the microbial cultures of the recyclers, the seed stock and the trees, each valued by what it does for "
        "the city in air, water and food. The idea follows the ecosystem accounts the United Nations adopted in 2021 "
        "and the review of the economics of biodiversity made for the British Treasury the same year. A habitat that "
        "knows what its living systems are worth does not trade them away for one season's gain.",
  strategy="A register of the habitat's living capital adds research, gold, culture, health and happiness to a space "
           "city that already keeps a Habitat Ledger Office.",
  icon='A green leaf sealed inside a clear glass sphere with a small index card tag tied to it, floating in black '
       'space. Leaf green, glass blue and white.',
  splash=None)

# ---------------------------------------------------------------- units: none (notes_LE.md section 2)
UNITS = []

# ---------------------------------------------------------------- re-home proposals (manual verdicts; notes section 2)
# review r11-rev-t6: the BUILDING_GAME_THEORY_RESEARCH_CENTER re-home is WITHDRAWN - Decryption Machines stands at new
# column 99, Game Theory at new 117 (18 columns; rehome_check_r11.py: SAFE-LATER, 11.5 cost columns later), outside the
# author's own condition (-15..+9) and round 8's d <= +9 for a building that is not a wonder.
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Nicole Oresme', 'French scholar and bishop, about 1320-1382; treatise on money (about 1360)'),
    ('UNIT_MERCHANT', 'Martin de Azpilcueta', 'Navarrese canonist of the School of Salamanca, 1492-1586; quantity theory of money (1556)'),
    ('UNIT_MERCHANT', 'Tomas de Mercado', 'Spanish Dominican, about 1525-1575; Suma de tratos y contratos (1569) on the merchants of Seville'),
    ('UNIT_MERCHANT', 'Jean Bodin', 'French jurist, 1530-1596; reply to Malestroit on the price rise (1568)'),
    ('UNIT_SCIENTIST', 'William Petty', 'English economist and surveyor, 1623-1687; Down Survey, Political Arithmetick'),
    ('UNIT_MERCHANT', 'Gregory King', 'English herald and statistician, 1648-1712; table of the incomes of England for 1688'),
    ('UNIT_SCIENTIST', 'Pehr Wargentin', 'Swedish astronomer and statistician, 1717-1783; mortality tables from the Tabellverk'),
    ('UNIT_SCIENTIST', 'Leon Walras', 'French economist at Lausanne, 1834-1910; general equilibrium (1874)'),
    ('UNIT_MERCHANT', 'Alfred Marshall', 'English economist, 1842-1924; Principles of Economics (1890), the Economics Tripos (1903)'),
    ('UNIT_MERCHANT', 'Simon Kuznets', 'American economist, 1901-1985; national income accounts (1934), Nobel prize 1971'),
    ('UNIT_GREAT_ENGINEER', 'Bill Phillips', 'New Zealand economist and engineer, 1914-1975; the MONIAC hydraulic computer (1949)'),
    ('UNIT_SCIENTIST', 'Leonid Hurwicz', 'American economist, 1917-2008; mechanism design, Nobel prize 2007'),
]

HINTS = [
    "The Cowles Commission, the capstone of the Ledger, needs two Statistical Table Offices and two Faculties of "
    "Economics in your empire, and it strengthens every price office, table office, faculty, accounts bureau and games "
    "laboratory you own.",
    "Space cities can open a Habitat Ledger Office once Natural Capital Accounts is known, and the ledger office opens "
    "the way to the Natural Capital Registry.",
]


# ====================================================================================== EMIT: buildings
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


# the effect tags are written in the order of C2C_CIV4BuildingsSchema.xml (BuildingInfo element list)
EFFECT_ORDER = ['iMaintenanceModifier', 'iHealth', 'iHappiness', 'CommerceChanges', 'CommerceChangeDoubleTimes',
                'CommerceModifiers', 'SpecialistCounts', 'GlobalBuildingExtraCommerces']


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and TRADITION_ON:        # schema order: immediately before MapCategoryTypes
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
    L += sorted(e['eff'], key=lambda x: EFFECT_ORDER.index(x[0]))
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (is_space(e) and e['kind'] == 'WW') else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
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


# ====================================================================================== WRITE
def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for t in ORDER:
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    want = set(DRAFT_LE) | set(PLAN_LE)
    missing = sorted(want - set(TECHS)) + sorted(set(TECHS) - want)
    if missing:
        sys.exit('techs not matching the draft / plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LE (round 11 "Grandeur", thread "the Ledger"): economics as a science - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder; generated by staging/LE/_work/gen_le.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LE, 'Modules', 'Horizons', 'Horizons_LE_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LE, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LE_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ORDER:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LE, 'techs_LE.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              esc(TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    write(os.path.join(LE, 'art_LE.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LE, 'rehome_LE.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LE, 'gp_names_LE.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LE, 'hints_LE.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNITS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-34s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    if USE_TRADITION and not TRADITION_ON:
        print('TRADITION PENDING: %s is not staged yet (batch NA) - the capstone block is left out; re-run after NA' % TRADITION)
    for t in ORDER:
        if t in PROVISIONAL:
            print('PROVISIONAL: %s (cost_col %d = median of the live %s technologies)' % (t, cost_col(t), tech_era(t)))


if __name__ == '__main__':
    main()
