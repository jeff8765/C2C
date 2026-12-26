# -*- coding: ascii -*-
"""Generator for Horizons batch RU (round 11 "Grandeur"): the thread "the Courier" - post and logistics.

    python gen_ru.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RU_CIV4BuildingInfos.xml       8 ordinary buildings (2 orbital), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_RU_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_RU_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RU_CIV4GameText.xml   buildings, units, the four texts of the 7 technologies
  techs_RU.tsv, art_RU.tsv, rehome_RU.tsv, gp_names_RU.tsv, hints_RU.json, _work\\items_RU.tsv (summary for verify_ru.py),
  _work\\diff_RU.txt (every tag a unit changes against its clone)
Edit here and re-run; never hand-edit the generated files. notes_RU.md is written by hand.
Pattern: round 11 batch RC (gen_rc.py; buildings, texts and units code taken over, units extended by nested edits).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread RU) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RU))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']     # "orbital building" (ROUND9_GUIDE 2)
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA has staged PROMOTION_HZ_TRADITION_COURIER)


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == 'RU')
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == 'RU')
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
if FINAL:      # review 2026-11-28: after the marker only the plan counts (Materials Handling was dropped)
    MUST = sorted(PLAN_ROWS)
GRID_X = dict((d['type'], float(d['x_new'])) for d in read_tsv(GRID) if d.get('x_new', '').strip())
LEVEL = {}
UNIT_MEDIAN = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    cc = int(d['cost_col'])
    LEVEL.setdefault(cc, d)
    if d.get('median_unit'):
        UNIT_MEDIAN.setdefault(cc, []).append(int(float(d['median_unit'])))


def live_cost_cols():
    out = {}
    for ln_ in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln_.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_col(tech):
    """column on the NEW grid (plan x_new; live technologies from weave\\grid_after.tsv; a draft-only tech: None)"""
    if tech in PLAN_ROWS:
        return float(PLAN_ROWS[tech]['x_new'])
    if tech in GRID_X:
        return GRID_X[tech]
    return None


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def leads_to(t):
    if t in PLAN_ROWS:
        return [tech_name(x.split(':')[0]) for x in PLAN_ROWS[t]['required_by'].split()]
    return [tech_name(x) for x in re.findall(r'TECH_[A-Z0-9_]+', DRAFT_ROWS[t]['to'])]


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', 'UNITCOMBAT_' + c), ('iHeal', n)]) for c, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


MC, PP, PR, MH, OR, SC, OF = ('TECH_HZ_MERCHANT_COURIERS', 'TECH_HZ_PUBLIC_POST', 'TECH_HZ_POSTAL_REFORM',
                              'TECH_HZ_MATERIALS_HANDLING', 'TECH_HZ_OPERATIONS_RESEARCH', 'TECH_HZ_SUPPLY_CHAINS',
                              'TECH_HZ_ORBITAL_REFUELING')
ORDER = (MC, PP, PR, OR, SC, OF)      # review: Materials Handling dropped by the final plan

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_ESPIONAGE:2;FLAVOR_SCIENCE:1', 'iTradeMissionModifier:25',
    'Proverbs 25:25, King James Version (1611); text read at en.wikisource "Bible (King James)/Proverbs". Review: '
    'replaces the Datini saying, which it.wikipedia gives only as attributed',
    "When the great merchant companies of fourteenth-century Italy opened branches across Europe, their business ran on "
    "letters. A merchant in Florence or Genoa needed regular news of prices, cargoes and debts from Avignon, Barcelona, "
    "Bruges and London, and the companies paid couriers to carry their letters along the main routes. "
    "Francesco di Marco Datini of Prato, who traded in Avignon from 1358 and came home "
    "to Prato in 1382, directed companies in several cities by post and kept almost everything he received: in 1870 "
    "about 500 account books and 150,000 papers were found in a stairwell of his house. Among them are many bills of "
    "exchange, written orders to pay a sum in another city, which travelled as letters and were only as good as the "
    "couriers who carried them. Where letters arrived on time, a merchant could stay at home and direct trade across a "
    "continent.",
    '"As cold waters to a thirsty soul, so is good news from a far country." - Proverbs 25:25',
    "Merchant Couriers brings the Courier House, Palazzo Datini and the Company Courier, and makes trade missions pay "
    "more",
    'A sealed letter with a red wax seal tucked into a leather courier pouch on a strap. Brown leather, cream paper and '
    'red wax.')
TECHS[PP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:2', '',
    'Thomas Witherings, proposal to the Privy Council of Charles I (1635), as quoted in Wikipedia "Thomas Witherings"',
    "A public post turned the couriers of princes into a service that anyone could pay for. From 1490 the Taxis family, "
    "postmasters to the Habsburgs, ran relays of riders between the emperor's lands at Innsbruck and the Netherlands, "
    "and their network grew into the Imperial post of the Holy Roman Empire, whose office of postmaster general became "
    "hereditary in the family in 1615. In England Henry VIII appointed a Master of the Posts in 1516, and on 31 July 1635 "
    "a proclamation of Charles I opened the royal posts to private letters, with postage paid by the receiver; the "
    "postmasters along the roads had to keep horses ready for the mail. After the Restoration the Post Office Act of "
    "1660 set up the General Post Office. The post carried more than trade. Henry Oldenburg, the first secretary of the "
    "Royal Society, kept up a network of correspondents across Europe and founded and edited its Philosophical "
    "Transactions, and newspapers travelled the same roads.",
    '"... to settle a pacquet post between London and all parts of His Majesty\'s dominions, for the carrying and '
    'recarrying of his subjects letters." - Thomas Witherings',
    "Public Post brings the Letter Office and a trade route in every city that builds one",
    'A post horn of curled brass hanging from a wooden signpost at a crossroads. Brass, dark wood and green.')
TECHS[PR] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:3;FLAVOR_CULTURE:2', 'iGlobalTradeModifier:5',
    'W. H. Auden, "Night Mail", verse commentary for the GPO Film Unit film Night Mail (1936); text on Wikiquote "W. H. '
    'Auden"',
    "Until 1840 a letter in Britain was paid for by its receiver, by the number of sheets and the distance travelled, and "
    "many people could not afford to send one. In 1837 Rowland Hill, a reforming schoolmaster, proposed in his pamphlet "
    "Post Office Reform: its Importance and Practicability a single low rate paid in advance, with pre-paid envelopes and "
    "adhesive stamps. The penny rate began on 10 January 1840, and the Penny Black, the first adhesive postage stamp of a "
    "public post, was issued on 1 May and valid from 6 May 1840: half an ounce went anywhere in the kingdom for one "
    "penny, and in the first year the number of letters more than doubled. The railways had carried mail since 1830, and "
    "from 1838 clerks sorted it on the move in travelling post offices. In 1874 the Treaty of Bern founded the General "
    "Postal Union, renamed the Universal Postal Union in 1878, so that one rate and one stamp carried a letter across "
    "borders.",
    '"This is the Night Mail crossing the Border, / Bringing the cheque and the postal order, / Letters for the rich, '
    'letters for the poor" - W. H. Auden',
    "Postal Reform brings the Sorting Office, the General Post Office and the Universal Postal Union Monument, and makes "
    "all trade routes earn a little more",
    'A small black postage stamp with a white profile head, its edges perforated, lying on an envelope. Black, cream and '
    'red.')
TECHS[OR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GOLD:2;FLAVOR_MILITARY:2', '',
    'C. West Churchman, "Operations research as a profession" (1970), as cited in A. A. Assad and S. I. Gass, Profiles '
    'in Operations Research (2011), p. 181 (Wikiquote "Operations research")',
    "Operational research began at Bawdsey on the Suffolk coast, where the Air Ministry's radar scientists worked from "
    "1936. In 1937 the station's superintendent, A. P. Rowe, set scientists to study not the radar sets but the way they "
    "were used: how the stations, the telephone lines and the people at the screens worked together. In the war such "
    "teams spread through the services. A mixed group under the physicist Patrick Blackett, nicknamed the Circus, helped "
    "cut the anti-aircraft shells needed to bring down one aircraft from over 20,000 at the start of the Battle of "
    "Britain to 4,000 in 1941, and his section at Coastal Command changed the depth settings of depth charges and the "
    "colour of patrol aircraft. In the Soviet Union Leonid Kantorovich had found the mathematics of the best use of "
    "limited resources, linear programming, in 1939, and in 1947 George Dantzig published the simplex method for "
    "solving such problems. Supply, routing and stock became things that could be calculated.",
    '"OR is the securing of improvement in social systems by means of scientific method." - C. West Churchman',
    "Operations Research brings the Operational Research Section and Bawdsey Manor, which cut the cost of running "
    "cities",
    'A radar mast beside a chalkboard with a plotted graph and a straight optimal line. Grey, white and teal.')
TECHS[SC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:4;FLAVOR_GOLD:4;FLAVOR_GROWTH:1', '',
    'George Herbert, Outlandish Proverbs (Jacula Prudentum), 1640, as quoted in Wikipedia "For Want of a Nail"; modern '
    'spelling',
    "In Japan the industrial engineer Taiichi Ohno ran car factories on a principle opposite to the warehouse: parts "
    "were made and brought only when the next step of production asked for them, and cards called kanban passed the "
    "request back along the line; the system was used in the main machine shop of his firm from 1953. Computers let "
    "companies do the same with one another. Electronic data interchange, whose roots lie in the Berlin airlift of "
    "1948, sent orders and invoices from one firm's machines to another's, and the standards ANSI X12 and the United "
    "Nations' EDIFACT appeared in the 1980s. In 1982 a consultant gave the name supply chain management to the whole "
    "flow from raw material to customer, managed as one system, and by the 1990s firms ran such chains around the world. "
    "The system was efficient and fragile: when a giant container ship ran aground in the Suez Canal on 23 March 2021, "
    "the canal was closed for six days and hundreds of ships waited at its ends.",
    '"For want of a nail the shoe is lost, for want of a shoe the horse is lost, for want of a horse the rider is '
    'lost." - George Herbert',
    "Supply Chains brings the Distribution Centre",
    'A chain of three linked rings, each holding a small box, crate and barrel. Steel grey, orange and blue.')
TECHS[OF] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Wernher von Braun, as quoted in Time, 17 February 1958 (Wikiquote "Wernher von Braun")',
    "A rocket spends most of its propellant climbing out of Earth's gravity, so a ship that can be filled up again in "
    "orbit can go much further. Refuelling in space began as routine Soviet practice. Salyut 6, launched in September "
    "1977, had plumbing in its rear docking port, and from January 1978 uncrewed Progress freighters brought it "
    "propellant along with food and equipment, so that its crews could keep working. In 2007 the Orbital Express "
    "mission transferred hydrazine between two uncrewed satellites without human help, and from 2011 NASA's Robotic "
    "Refueling Mission tested on the International Space Station the tools a robot would need to refuel a satellite "
    "never designed for it. In 2020 a servicing vehicle docked with an ageing communications satellite in geostationary "
    "orbit and kept it working for years past its planned life. Propellant depots, filled from Earth or with water from "
    "the Moon, are part of most plans to send people beyond it.",
    '"Everything in space obeys the laws of physics. If you know these laws, and obey them, space will treat you '
    'kindly." - Wernher von Braun',
    "Orbital Refueling brings the Propellant Transfer Bay, the Orbital Transfer Vehicle Hangar and the Propellant Tender "
    "for space cities",
    'Two small spacecraft docked nose to nose with a thin hose between them, Earth curving below. White, gold foil and '
    'blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Merchant Couriers (Medieval)
B(key='HZ_COURIER_HOUSE', kind='REG', name='Courier House', tech=MC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(3, 0, 0, 1)), ('iTradeRouteModifier', 10)],
  props=[], flav=[('GOLD', 4), ('ESPIONAGE', 1)],
  summary='+3 gold, +1 espionage, +10 percent trade route yield',
  pedia="In the merchant cities of late medieval Europe the courier house was where letters were collected, packed "
        "into pouches and handed to the riders and runners who carried them. Merchant companies of the Italian cities "
        "shared couriers on the main routes, and a merchant learned roughly how long a letter took. Letters were often "
        "lost, so a careful house kept copies of what it sent and sent important news more than once. The letters carried prices, rates of exchange and news "
        "of ships, wars and plagues as well as orders, and the merchant who heard first could buy or sell before his "
        "rivals.",
  strategy="Regular couriers bring gold, news and better trade routes. Palazzo Datini needs a Courier House in its "
           "city, and two are needed for the General Post Office.",
  icon='A stone doorway with an iron lantern, a leather courier pouch and a bundle of sealed letters on a bench beside '
       'it. Warm stone, brown leather and red seals.',
  splash=None)

B(key='HZ_PALAZZO_DATINI', kind='WW', name='Palazzo Datini', tech=MC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COURIER_HOUSE']))],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(6, 2, 4))] + culture_doubling(1),
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 3)], nuke=True,
  summary='+1 trade route, +6 gold, +2 research, +4 culture (doubles), Great Merchant points, tourism 4; needs pop 6 '
          'and a Courier House',
  pedia="Francesco di Marco Datini made his fortune as a merchant in Avignon, where he traded from 1358, and came home "
        "to Prato in 1382. The next year he began a great house in the town, which painters such as Agnolo Gaddi and "
        "Niccolo di Pietro Gerini decorated inside and out; in 1409 Pope Alexander V and Louis II of Anjou, king of "
        "Naples, were his guests there. From Prato and later from Florence Datini ran his companies by letter, and he "
        "wrote to his wife Margherita in Prato for more than twenty years. After his death in 1410 his papers were "
        "walled up in the house. Found again in the nineteenth century, some 150,000 letters and documents and 500 "
        "account books form the richest merchant archive of the Middle Ages, and the palace now houses the State "
        "Archive of Prato.",
  strategy="The house of the merchant of Prato brings gold, culture, a trade route and Great Merchants. It needs a "
           "Courier House.",
  icon='A Tuscan town house of pale stone with faded painted figures on its facade and arched ground-floor doors. '
       'Ochre, faded red and sky blue.',
  splash='Prato, about 1400: in a painted upper room of a Tuscan palace a grey-haired merchant in a red hood dictates to '
         'a clerk at a desk heaped with letters, while a dusty courier waits at the door with a leather pouch and '
         'shelves of ledgers line the walls. Warm daylight; ochre, red and parchment.')

# ------------------------------------------------------------------ Public Post (Medieval)
B(key='HZ_LETTER_OFFICE', kind='REG', name='Letter Office', tech=PP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(1, 1, 1))],
  props=[], flav=[('GOLD', 3), ('SCIENCE', 2), ('CULTURE', 1)],
  summary='+1 trade route, +1 gold, +1 research, +1 culture',
  pedia="When the royal posts were opened to private letters, every post town needed a place where people could hand in "
        "a letter and ask for one. The English proclamation of 1635 spoke of settling the Letter Office of England and "
        "Scotland, and London's General Letter Office became the centre of the network. In the post towns the "
        "postmaster, who also kept the post horses, entered the letters, collected the postage from those who "
        "received them and sent the bags on with the next post boy to the next post house. Letter offices made news "
        "travel: printed newsletters and gazettes went out with the mail, and scholars used the post to exchange "
        "observations, papers and books across a whole continent.",
  strategy="The town's letter office links it to the post roads, adding a trade route and a little gold, research and "
           "culture. Two are needed for the General Post Office.",
  icon='A small wooden counter window with a brass grille and a sloping letter slot, a post horn painted above it. '
       'Dark green, brass and cream.',
  splash=None)

# ------------------------------------------------------------------ Postal Reform (Industrial)
B(key='HZ_SORTING_OFFICE', kind='REG', name='Sorting Office', tech=PR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_POST_OFFICE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(4, 1))],
  props=[], flav=[('GOLD', 4), ('GROWTH', 2)],
  summary='+1 happy, +4 gold, +1 research; needs a Post Office',
  pedia="Cheap postage paid in advance multiplied the mail: in 1840, the first year of the penny post, the number of "
        "letters sent in the United Kingdom more than doubled, and the post offices needed large halls in which letters "
        "could be sorted quickly by town and street. In a sorting office clerks stood at wooden frames of pigeonholes, "
        "one for each destination, and threw each letter into its place; the bags were sealed for the night mail "
        "trains, on which other clerks went on sorting in travelling post offices. The stamp made the work simpler, "
        "since no charge had to be worked out and collected at the door. The postman's daily round, which brought "
        "letters to every house, began from the sorting office.",
  strategy="The sorting office brings the cheap letter to every door: gold, a little research and a happier city. It "
           "needs a Post Office, and the Universal Postal Union Monument needs a Sorting Office.",
  icon='A wooden sorting frame of many small pigeonholes stuffed with white letters, a canvas mail sack below. Oak '
       'brown, white and red.',
  splash=None)

B(key='HZ_CAPSTONE_COURIER', kind='NW', name='General Post Office', tech=PR, adv='ADVISOR_ECONOMY', capstone='COURIER',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_COURIER_HOUSE', 2), ('BUILDING_HZ_LETTER_OFFICE', 2)]))],
  # review: trimmed to the capstone rule exactly (1.5 x own iCost 1740 x Industrial median 5.63 = 14.7; was 25.3): 14.7
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 380 + 2 x 380 = 3260; target 1.5 x 3260 x 5.63 /
  # 1000 = 27.5; both strengthening lines +1 -> +2 gold, own gold 1 -> 4: value 26.7
  eff=[('CommerceChanges', commerce(4, 0, 1)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_COURIER_HOUSE', (2, 0, 0)),
                                               ('BUILDING_HZ_LETTER_OFFICE', (2, 0, 0))]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 3)], flav=[('GOLD', 6), ('SCIENCE', 2)], nuke=False,
  summary='capstone: every Courier House and every Letter Office +2 gold; '
          '+4 gold, +1 culture, Great Merchant points, tourism 3, Tradition of the Courier for units '
          'trained here; needs 2 Courier Houses and 2 Letter Offices',
  pedia="As the post grew into a national service its headquarters became one of the great buildings of the capital. "
        "London's General Post Office in St Martin's Le Grand, built from 1825 to 1829 to the design of Sir Robert "
        "Smirke with Greek Ionic porticoes, was the country's first building made for the mail; the mail coaches left "
        "from it every evening until the last one departed in January 1846. The General Post Office of Dublin, begun in "
        "1814 to the design of Francis Johnston, became the headquarters of the Easter Rising, and on 24 April 1916 the "
        "proclamation of the Irish Republic was read outside it. A general post office kept the accounts of every post "
        "office in the land, the routes and timetables, the stamps and the letters that could not be delivered: the "
        "place where a state proved each day that it could reach every citizen.",
  strategy="The capstone of the Courier strengthens every Courier House and Letter Office you own and gives units "
           "trained in its city the Tradition of the Courier. It needs two of each in your empire.",
  icon='A long neoclassical building with a columned portico and a flight of steps, a red mail coach at its foot. '
       'Portland stone white, red and gold.',
  splash='London in the 1830s, evening: before the long columned portico of the General Post Office, lit by gas lamps, a '
         'row of maroon mail coaches with four horses each waits while guards in scarlet coats load sacks of letters '
         'and a crowd watches from the pavement. Lamplight; white stone, maroon, scarlet and gold.')

B(key='HZ_UPU_MONUMENT', kind='WW', name='Universal Postal Union Monument', tech=PR, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SORTING_OFFICE']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(6, 0, 10))] + culture_doubling(1) +
      [('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 25)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 6)], flav=[('CULTURE', 5), ('GOLD', 4)], nuke=True,
  summary='+3 happy, +6 gold, +10 culture (doubles), +1 trade route, +25 percent foreign trade route yield, Great '
          'Statesman points, tourism 6; needs pop 10 and a Sorting Office',
  pedia="The Universal Postal Union was founded at Bern in 1874, and at the congress for its twenty-fifth anniversary in "
        "1900 the German postal secretary Victor von Podbielski proposed a monument to it. The Swiss government held "
        "an international competition, the jury judged 120 models in September 1903, and the commission went to the "
        "French sculptor Rene de Saint-Marceaux. His bronze, called Around the World, was unveiled on 4 October 1909 on "
        "the Kleine Schanze, a park on the old ramparts of Bern. Above a fountain and an artificial rock rises a column "
        "of clouds carrying a globe, around which five women, the continents, pass letters from hand to hand, while "
        "Berna, the figure of the city, sits beside them. The five messengers became the emblem of the union's flag in "
        "1967 and have appeared on hundreds of stamps.",
  strategy="The monument to the world's post brings culture, contentment, foreign trade and Great Statesmen. It needs a "
           "Sorting Office.",
  icon='A bronze globe on a tall rocky column with five small female figures circling it, passing letters. Bronze '
       'green, grey granite and white.',
  splash='Bern, 4 October 1909: on a green terrace above the old town, crowds in boaters and long dresses gather before '
         'a new bronze monument, a globe on a column of clouds with five women passing letters around it, as flags of '
         'many nations hang from poles and the Alps glow in the distance. Autumn light; bronze green, white and red.')

# ------------------------------------------------------------------ (review) the Pallet Depot of the dropped Materials
# Handling moved to Operations Research, the same era; the Speicherstadt World Wonder was removed: with T = 6 the quota
# is three World Wonders, one per technology, and Operations Research already holds Bawdsey Manor
B(key='HZ_PALLET_DEPOT', kind='REG', name='Pallet Depot', tech=OR, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_MODERN_WAREHOUSE']))],
  eff=[('YieldChanges', yields(0, 3)), ('YieldModifiers', yields(0, 5))],
  props=[], flav=[('PRODUCTION', 5)],
  summary='+3 production, +5 percent production; needs a Modern Warehouse',
  pedia="A pallet depot is a warehouse built around the fork-lift truck. Goods arrive stacked and strapped on standard "
        "wooden pallets, a truck lifts a whole load at a time into steel racks several storeys high, and stock that "
        "once needed gangs of porters is moved by a few drivers. In the Second World War the armed forces shipped "
        "supplies on pallets on a vast scale, and after the war factories and shops followed. Sizes were standardised "
        "so that loads fitted lorries, railway wagons and later containers, and empty pallets went back to be loaded "
        "again. The depot also mended and stored the pallets themselves, which wore out and went missing by the "
        "million.",
  strategy="Fork-lifts and pallets speed every job in the city's yards and stores. It needs a Modern Warehouse.",
  icon='Tall steel racks stacked with wrapped pallets, a small fork-lift truck in the aisle. Orange racks, yellow truck '
       'and grey concrete.',
  splash=None)

# ------------------------------------------------------------------ Operations Research (Atomic)
B(key='HZ_OPERATIONAL_RESEARCH_SECTION', kind='REG', name='Operational Research Section', tech=OR,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 4)), ('iMaintenanceModifier', -5)],
  props=[], flav=[('SCIENCE', 4), ('GOLD', 3)],
  summary='+4 research, -5 percent maintenance',
  pedia="An operational research section was a small team of scientists, often from fields far from war, attached to "
        "a command to study its operations with numbers. The first worked with the radar stations before the war; by "
        "1941 Coastal Command, and later Bomber Command and the Admiralty, had sections of their own. They collected "
        "reports of every patrol, convoy and attack and asked what actually worked. Coastal Command's section showed "
        "that depth charges set to explode at 25 feet instead of 100 did far more damage to submarines, and that "
        "patrol aircraft painted white were seen later against the sky. After the war such teams moved into "
        "industry, planning stocks, shifts and delivery rounds.",
  strategy="Analysts who measure what works add research and make the city cheaper to run. Bawdsey Manor needs an "
           "Operational Research Section in its city.",
  icon='A desk lamp over a sheet of graph paper with plotted points and a slide rule, a convoy map pinned behind. '
       'Khaki, white and teal.',
  splash=None)

B(key='HZ_BAWDSEY_MANOR', kind='WW', name='Bawdsey Manor', tech=OR, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OPERATIONAL_RESEARCH_SECTION']))],
  eff=[('CommerceChanges', commerce(0, 38, 5, 6)), ('iMaintenanceModifier', -10)] + culture_doubling(1),      # review: 24 -> 38 research (its final price, cc85, put it under the Atomic median)
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6), ('TOURISM', 3)], flav=[('SCIENCE', 6), ('ESPIONAGE', 2)],
  nuke=True,
  summary='+38 research, +5 culture (doubles), +6 espionage, -10 percent maintenance, Great Scientist points, education '
          '6, tourism 3; needs pop 10 and an Operational Research Section',
  pedia="Bawdsey Manor stands where the River Deben meets the North Sea in Suffolk. Built in 1886 for William Cuthbert "
        "Quilter and enlarged in 1895, it was bought by the Air Ministry in 1936, and that February the radar scientists "
        "of Robert Watson-Watt moved in, turned the stables into workshops and raised wooden and steel towers on the "
        "cliffs. From 1937 Bawdsey was the first working station of Chain Home, the radar chain that warned of aircraft "
        "approaching Britain, and most of the first radar scientists and operators were trained there. There too, in "
        "1937, the superintendent A. P. Rowe began to study how the whole system was used rather than how its sets were "
        "built, and modern operational research began. The station remained a radar and missile base until it closed "
        "in 1991.",
  strategy="The manor where operational research began brings research, espionage, culture and Great Scientists, and "
           "makes its city cheaper to run. It needs an Operational Research Section.",
  icon='A turreted red-brick manor house on a low cliff above the sea, tall radio towers behind it. Brick red, grey '
       'steel and sea blue.',
  splash='Suffolk, 1937: on the lawn of a turreted red-brick manor above the sea, young scientists in tweed jackets and '
         'an RAF officer bend over a cathode-ray screen in a wooden hut, while tall steel and timber masts rise behind '
         'the house against a pale sky. Clear daylight; brick red, green lawn, grey steel and blue sea.')

# ------------------------------------------------------------------ Supply Chains (Information)
B(key='HZ_DISTRIBUTION_CENTRE', kind='REG', name='Distribution Centre', tech=SC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('bPrereqPower', 1)],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(6)), ('iTradeRouteModifier', 15)],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 3)],
  summary='+4 production, +6 gold, +15 percent trade route yield; needs power',
  pedia="A distribution centre is a warehouse whose stock is meant to leave again within days or hours. Lorries from "
        "many suppliers unload on one side; the goods are scanned, broken down from pallets and either put away in high "
        "racks or carried straight across the floor to the lorries for shops and customers on the other side, which is "
        "called cross-docking. Computers tell the centre what each shop has sold, so that only what is needed is "
        "ordered again, and long conveyors, sorting machines and later robots move the goods. One centre at a motorway "
        "junction can serve a whole region, and a great city depends on a ring of them for its daily food, medicine "
        "and parcels.",
  strategy="A regional hub of the supply chain adds production, gold and richer trade routes. It needs power.",
  icon='A vast flat-roofed warehouse with a long row of loading docks and lorries backed up to them. White, grey and '
       'blue.',
  splash=None)

# ------------------------------------------------------------------ Orbital Refueling (Nanotech; orbital)
B(key='HZ_PROPELLANT_TRANSFER_BAY', kind='REG', name='Propellant Transfer Bay', tech=OF, adv='ADVISOR_ECONOMY',
  cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(14, 6)),
       ('HealUnitCombatTypes', heal([('HEALS_AS_SPACECRAFT', 10)]))],
  props=[], flav=[('GOLD', 4), ('PRODUCTION', 3)],
  summary='space: +6 production, +14 gold, +6 research, spacecraft heal 10 more in the city',
  pedia="A propellant transfer bay is where a habitat sells fuel. Tankers and depot modules berth at its arms, and "
        "pumps, cooled lines and robotic couplings move liquid oxygen, hydrogen, methane or water between them and the "
        "ships that call, as Progress freighters once topped up Salyut 6 through its rear port. Keeping cryogenic "
        "propellant from boiling away and opening valves never meant to be opened in space were the problems that "
        "NASA's Robotic Refueling Mission began to test in 2011. A habitat with such a bay becomes a filling station "
        "for every route that passes it, and its crews repair the ships while they wait.",
  strategy="Selling propellant to passing ships brings gold, production and repairs for spacecraft. The Orbital "
           "Transfer Vehicle Hangar needs it in the city.",
  icon='A ring-shaped station module with three docking arms, frost-covered hoses running to a tanker docked at one. '
       'White, frost blue and gold foil on black.',
  splash=None)

B(key='HZ_ORBITAL_TRANSFER_VEHICLE_HANGAR', kind='REG', name='Orbital Transfer Vehicle Hangar', tech=OF,
  adv='ADVISOR_ECONOMY', cats=SPACE, sizes=(1, 1, 1, 1),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PROPELLANT_TRANSFER_BAY']))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10, 8)), ('iMaintenanceModifier', -5)],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='space: +8 production, +10 gold, +8 research, -5 percent maintenance; needs a Propellant Transfer Bay',
  pedia="A rocket that reaches low orbit has spent most of its propellant; moving its cargo on to a higher orbit, the "
        "Moon or a far habitat is the work of a tug that never lands. NASA's plans of the 1970s for the Space "
        "Transportation System included a reusable space tug for this, and in 1984 design studies began for an "
        "Orbital Maneuvering Vehicle. In 2020 a servicing vehicle docked with an ageing satellite in geostationary orbit "
        "and kept it working. A hangar for such tugs refuels, repairs and dispatches them, so that freight moves "
        "between orbits like barges between docks.",
  strategy="Reusable tugs move freight between orbits, adding production and gold and lowering upkeep. It needs a "
           "Propellant Transfer Bay.",
  icon='An open-truss hangar in orbit holding a squat tug with a large engine bell and four propellant tanks. Grey '
       'truss, white tanks and orange engine glow on black.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours.
# 'nested' edits: ('action_constant', n) sets every <Constant> of the clone's Actions; ('heal', [(combat, heal, adj)])
# rebuilds HealUnitCombatTypes.
UNIT_SPEC = [
    dict(type='UNIT_HZ_COMPANY_COURIER', name='Company Courier', clone='UNIT_HZ_MULE_TRAIN', tech=MC, and_techs=[],
         art='ART_DEF_UNIT_HORSEMAN', upgrades=['UNIT_FREIGHT'], obsolete='TECH_MOTORIZED_TRANSPORTATION',
         set=dict(iCost=300, iMoves=3, iCombat=2, iBaseTrade=100),
         nested=[('action_constant', 200)],
         cats=EARTH,
         neighbours='Supply Train x48 (240 hammers, str 3, moves 2) -> Mule Train x64 (330, 3, 2) -> Supply Freight '
                    'x87 (660, 5, 2); a sidegrade of the Mule Train: faster, better trade missions, smaller production '
                    'hurry (200 instead of 330)',
         pedia="The merchant companies of medieval Italy could not depend on the messengers of princes, so they paid "
               "their own. Couriers on foot and on horseback travelled the routes between the Tuscan cities and "
               "Genoa, Avignon, Barcelona and Bruges, each with a leather pouch, the scarsella, full of the letters of "
               "several firms. The letters told of prices, cargoes and debts, and bills of exchange "
               "travelled with them, so that a courier's speed could decide profit and loss. The papers kept at Prato by "
               "Francesco Datini, some 150,000 of them, are still read for how news travelled between the cities of "
               "Europe.",
         help="A fast merchant courier: a trade unit that moves three tiles a turn, earns more from a trade mission and "
              "adds less production than a Mule Train when it joins a city's work. It needs a Trading Post or Shopping "
              "District and upgrades to Supply Freight.",
         brief='A rider in a short travelling cloak and felt hat on a quick horse, a leather pouch slung across his '
               'chest. Brown, dark red and leather tan.'),
    dict(type='UNIT_HZ_PROPELLANT_TENDER', name='Propellant Tender', clone='UNIT_HZ_REPAIR_TENDER', tech=OF,
         and_techs=[], art='ART_DEF_UNIT_HZ_REPAIR_TENDER', upgrades=['UNIT_HZ_REPAIR_TENDER'],
         obsolete='TECH_NANOMORPHICS',
         set=dict(iCost=3800, iCombat=40, iBaseUpkeep=4, iNumHealSupport=6),
         nested=[('heal', [('HEALS_AS_SPACECRAFT', 15, 5)])],
         cats=None,
         neighbours='none before it; -> Repair Tender x160 (5000 hammers, str 60, heals spacecraft 25 / 10 and '
                    'machines 15 / 5); the tender heals spacecraft only, 15 in its tile and 5 next to it',
         pedia="A propellant tender is a small tanker that sails with a fleet. It carries propellant, water and spare "
               "parts in tanks and racks around a docking spine, and a robot arm couples its hoses to ships that have no "
               "time to return to a depot. The idea goes back to the Soviet Progress freighters, which from 1978 "
               "brought fuel to the Salyut 6 station and pumped it into its tanks, and to the Orbital Express mission "
               "of 2007, in which one uncrewed satellite refuelled another. Tenders let warships and freighters stay "
               "on station far from home, and their crews make the first repairs after an accident or a fight.",
         help="A space support ship that refuels and repairs spacecraft in its tile and next to it. It is built in a "
              "city with a Cislunar Drydock or Deep Space Docking Bay and upgrades to the Repair Tender.",
         brief='A stubby spacecraft built around a long spine with four round propellant tanks and a folded robot arm. '
               'White, gold foil and blue on black.'),
]

# ---------------------------------------------------------------- re-home proposals (judged when the plan places OF)
# review 2026-11-28: the Orbital Propellant Depot re-home is NOT made: rehome_check_r11.py says SAFE-LATER but the move
# is +11 columns by the tool and +14 on the new grid (Reusable Launchers x136 -> Orbital Refueling x150), over the +9 limit
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_MERCHANT', 'Thomas Witherings', 'English merchant and postmaster, died 1651; opened the royal post to the '
                                           'public (1635)'),
    ('UNIT_MERCHANT', 'Francesco de Tassis', 'Italian postmaster of the Habsburgs, died 1517; captain of the post of '
                                             'Philip of Burgundy from 1502'),
    ('UNIT_GREAT_STATESMAN', 'Montgomery Blair', 'US Postmaster General, 1813-1883; called the international postal '
                                                 'conference of Paris (1863)'),
    ('UNIT_GREAT_ENGINEER', 'Nathaniel Worsdell', 'English carriage and wagon superintendent at Crewe Works; patented '
                                                  'the apparatus for exchanging mail bags with moving trains (1838)'),
    ('UNIT_ARTIST', 'Rene de Saint-Marceaux', 'French sculptor, 1845-1915; the Universal Postal Union Monument in Bern '
                                              '(1909)'),
    ('UNIT_SCIENTIST', 'A. P. Rowe', 'British radar scientist, 1898-1976; began operational research at Bawdsey (1937)'),
    ('UNIT_SCIENTIST', 'Patrick Blackett', 'British physicist, 1897-1974; led operational research teams in the Second '
                                           'World War'),
    ('UNIT_SCIENTIST', 'Leonid Kantorovich', 'Soviet mathematician and economist, 1912-1986; linear programming (1939)'),
    ('UNIT_SCIENTIST', 'George Dantzig', 'American mathematician, 1914-2005; the simplex method (1947)'),
    ('UNIT_GREAT_ENGINEER', 'Taiichi Ohno', 'Japanese industrial engineer, 1912-1990; kanban and just-in-time '
                                            'production'),
]

HINTS = [
    "The General Post Office, the capstone of the Courier, needs two Courier Houses and two Letter Offices in your "
    "empire and then makes every one of them earn more.",
    "Each World Wonder of the Courier needs one of its ordinary buildings in the city: Palazzo Datini a Courier House, "
    "the Universal Postal Union Monument a Sorting Office and Bawdsey Manor an Operational Research Section.",
]


# ====================================================================================== EMIT: buildings and texts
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
    if e.get('capstone') and USE_TRADITION:      # schema: immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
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
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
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


def tech_order():
    return list(ORDER)


def strategy_text(t):
    return TECHS[t][6] + '.'      # review: no "it leads to <technology>" (layout arrows, DECISIONS_R11 18)


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for u in UNIT_SPEC:
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


# ====================================================================================== EMIT: units (MC pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, wanted):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        path = os.path.join(MOD, rel)
        if not os.path.isfile(path):
            continue
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in wanted and tt[0].text.strip() not in out:
                    out[tt[0].text.strip()] = (e, rel)
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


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


def lst(outer, inner, items):
    return etree.fromstring('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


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


def nested_edit(el, edit):
    kind, val = edit
    if kind == 'action_constant':
        acts = child(el, 'Actions')
        n = 0
        for c in acts.iter():
            if ln(c) == 'Constant':
                c.text = str(val)
                n += 1
        if not n:
            raise KeyError('no <Constant> in the clone\'s Actions')
    elif kind == 'heal':
        h = etree.fromstring('<HealUnitCombatTypes>%s</HealUnitCombatTypes>' % ''.join(
            '<HealUnitCombatType><UnitCombatType>UNITCOMBAT_%s</UnitCombatType><iHeal>%d</iHeal>'
            '<iAdjacentHeal>%d</iAdjacentHeal></HealUnitCombatType>' % x for x in val))
        if child(el, 'HealUnitCombatTypes') is None:
            raise KeyError('clone has no HealUnitCombatTypes')
        put(el, 'HealUnitCombatTypes', h)
    else:
        raise KeyError(kind)


def build_units():
    live_u = load_live('UnitInfo', set(u['clone'] for u in UNIT_SPEC))
    live_a = load_live('UnitArtInfo', set(u['art'] for u in UNIT_SPEC))
    units, arts, diffs = [], [], []
    for u in UNIT_SPEC:
        src, rel = live_u[u['clone']]
        el = strip_ns(copy.deepcopy(src))
        put(el, 'Type', u['type'])
        put(el, 'Description', 'TXT_KEY_%s' % u['type'])
        put(el, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % u['type'])
        put(el, 'Help', 'TXT_KEY_%s_HELP' % u['type'], after='Civilopedia')
        if child(el, 'Strategy') is not None:
            el.remove(child(el, 'Strategy'))
        put(el, 'PrereqTech', u['tech'])
        if u['and_techs']:
            put(el, 'TechTypes', lst('TechTypes', 'PrereqTech', u['and_techs']), after='PrereqTech')
        put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        for ed in u.get('nested', []):
            nested_edit(el, ed)
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
        for g in [c for c in mg if ln(c) == 'UnitMeshGroup'][1:]:
            if child(g, 'EarlyArtDefineTag') is not None:
                put(g, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
            for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
                if child(g, tg) is not None:
                    g.remove(child(g, tg))
        for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
            if child(g0, tg) is not None:
                g0.remove(child(g0, tg))
        units.append((u, el, rel))
        a, arel = live_a[u['art']]
        a = strip_ns(copy.deepcopy(a))
        put(a, 'Type', 'ART_DEF_' + u['type'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower())
        arts.append((u, a))
        diffs.append(unit_diff(strip_ns(copy.deepcopy(src)), el))
    return units, arts, diffs


def flat(el, prefix=''):
    out = {}
    for c in el:
        if not ln(c):
            continue
        k = prefix + ln(c)
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[k] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                     for x in kids_))
        else:
            out[k] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    lines = []
    for k in sorted(set(fa) | set(fb)):
        if fa.get(k) != fb.get(k):
            va, vb = fa.get(k, '-'), fb.get(k, '-')
            lines.append('  %-22s %s  ->  %s' % (k, va[:110], vb[:110]))
    return lines


def unit_cats(u, el):
    mc = child(el, 'MapCategoryTypes')
    return [(c.text or '').strip() for c in mc if ln(c)] if mc is not None else []


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    dropped = [t for t in TECHS if PLAN_ROWS and t not in PLAN_ROWS]
    if dropped:
        print('NOTE: the round-11 plan holds RU rows but not yet these (placing in progress, or dropped - then move '
              'their content): %s' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RU (round 11 "Grandeur", thread "the Courier"): post and logistics - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_ru.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RU, 'Modules', 'Horizons', 'Horizons_RU_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch RU: two units of the Courier. Every unit is a copy of a live unit of the '
           'same role with a short list of edits (staging/RU/notes_RU.md) and reuses a live model; generated by '
           '_work/gen_ru.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RU, 'Modules', 'Horizons', 'Horizons_RU_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch RU: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], u['art'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RU, 'Modules', 'Horizons', 'Horizons_RU_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_RU.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RU_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RU, 'techs_RU.tsv'), '\n'.join(rows) + '\n')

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
    for u in UNIT_SPEC:
        art.append('\t'.join((u['type'][len('UNIT_'):].lower(), 'icon', u['name'] + ' (unit)',
                              u['brief'] + ' Unit button; one figure or vehicle, readable at 64 px; no text.')))
    write(os.path.join(RU, 'art_RU.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RU, 'rehome_RU.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RU, 'gp_names_RU.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RU, 'hints_RU.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for (u, el, rel) in units:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), ','.join(unit_cats(u, el)), u['neighbours'])))
    write(os.path.join(HERE, 'items_RU.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-34s %-30s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-28s %-30s %6d  cc%d (column median unit cost %s)' % (u['type'], u['tech'], u['set']['iCost'], cc,
                                                                            med[len(med) // 2]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
