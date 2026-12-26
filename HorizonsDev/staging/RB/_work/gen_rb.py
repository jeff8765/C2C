# -*- coding: ascii -*-
"""Generator for Horizons batch RB (round 11 "Grandeur"): the thread "the Bazaar" - shops and consumption.

    python gen_rb.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RB_CIV4BuildingInfos.xml        ordinary buildings (Earth and orbital), World Wonders, capstone
  Modules\\Horizons\\Horizons_RB_CIV4UnitInfos.xml            two units (deep copies of live units + edit list)
  Modules\\Horizons\\Horizons_RB_CIV4ArtDefines_Unit.xml      their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_RB_CIV4GameText.xml   buildings, units, the four texts of each technology
  techs_RB.tsv, art_RB.tsv, rehome_RB.tsv, gp_names_RB.tsv, hints_RB.json
Edit here and re-run; never hand-edit the generated files. notes_RB.md is written by hand.

Pattern: staging\\RD\\_work\\gen_rd.py (round 11, the Cradle) - helpers and file shapes copied, content our own.

Prices (ROUND11_GUIDE 4.2): read from content\\r11\\TECH_PLAN_R11.tsv (rows of round 11, thread RB) every run; a
technology not yet in the plan gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft
era, and one line "PROVISIONAL: <type>" is printed for it.

Switch: USE_TRADITION - the capstone's free promotion PROMOTION_HZ_TRADITION_BAZAAR (batch NA writes the promotion).
"""
import copy, io, json, os, re, statistics, sys

from lxml import etree

USE_TRADITION = True     # wanted; switched off automatically below while no staged / installed file defines the promotion

HERE = os.path.dirname(os.path.abspath(__file__))
RB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RB))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']    # "orbital building" of ROUND9_GUIDE 2
MULT = {'REG': 1, 'NW': 2, 'WW': 6}
THREAD = 'BAZAAR'
BATCH = 'RB'


def read_tsv(p):
    if not os.path.isfile(p):
        return []
    lines = io.open(p, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


def era_key(e):
    e = (e or '').strip().upper()
    return 'C2C_ERA_GALACTIC' if e == 'STELLAR' else (e if e.startswith('C2C_ERA_') else 'C2C_ERA_' + e)


def provisional_cols():
    """era -> middle cost_col of the era's live enabled technologies (cost_columns.tsv for core / r7, the r8 plan)."""
    cc = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')))
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')):
        cc.setdefault(r['type'], int(r['cost_col']))
    by = {}
    for r in read_tsv(os.path.join(R11, 'research', 'save_techs.tsv')):
        if r.get('enabled') == '1' and r['Type'] in cc:
            by.setdefault(r['era'], []).append(cc[r['Type']])
    return dict((e, int(statistics.median_low(sorted(v)))) for e, v in by.items())


def plan_rows():
    """Type -> {name, era, cost_col, x, state, or, and, required_by} for the thread's `must` technologies.

    A technology with a round-11 row of thread RB in TECH_PLAN_R11.tsv (or in weave\\plan_by_thread_r11.tsv) takes the
    plan's values (state 'plan'); one without keeps the draft row with a PROVISIONAL cost_col (state 'draft'). A placed
    `spare` row of the thread joins the list and must then get texts and a building (main() stops until it has)."""
    plan = {}
    for p in (PLAN, os.path.join(R11, 'weave', 'plan_by_thread_r11.tsv')):
        for r in read_tsv(p):
            if r.get('round', '11') == '11' and r.get('thread') == BATCH and r.get('type', '').startswith('TECH_HZ_'):
                plan.setdefault(r['type'], r)
    rows, provisional = {}, []
    prov = provisional_cols()
    for r in read_tsv(DRAFT):
        if r.get('batch') != BATCH:
            continue
        t = r['type']
        if t in plan:
            q = plan[t]
            rows[t] = dict(name=q['name'], era=era_key(q['era']), cost_col=int(q['cost_col']), x=float(q['x_new']),
                           state='plan', orp=q.get('or', ''), andp=q.get('and', ''), req=q.get('required_by', ''))
        elif r.get('priority') == 'must':
            e = era_key(r['era'])
            rows[t] = dict(name=r['name'], era=e, cost_col=prov[e], x=float(prov[e]), state='draft',
                           orp=r.get('from', ''), andp=r.get('also', ''), req=r.get('to', ''))
            provisional.append(t)
    src = 'plan' if not provisional else ('draft' if len(provisional) == len(rows) else 'plan + draft')
    return rows, provisional, src


PLAN_RB, PROVISIONAL, PLAN_SOURCE = plan_rows()


def tradition_known():
    """PROMOTION_HZ_TRADITION_BAZAAR is written by batch NA (guide 3.1); emit the block only once a file defines it."""
    want = '<Type>PROMOTION_HZ_TRADITION_%s</Type>' % THREAD
    for root in (os.path.join(HZ, 'staging', 'NA'), os.path.join(MOD, 'Assets', 'Modules', 'Horizons')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.endswith('PromotionInfos.xml') and want in io.open(os.path.join(d, f), encoding='utf-8',
                                                                         errors='replace').read():
                    return True
    return False


TRADITION_KNOWN = tradition_known()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col, x1 / x2 / x6 (house rule)."""
    return COST_BASE[PLAN_RB[tech]['cost_col']] * MULT[kind]


def unit_cost(tech):
    """units: the live unit cost at the technology's cost_col (cost_levels_r8.tsv) - the lower median of the column
    medians within +-3 cost columns, because a single column's median is skewed by a few heroes / world units (cost_col
    40 alone says 1,120 for one unit, while Patrols cost 210 and the Guard 330)."""
    rows = read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'))
    c = PLAN_RB[tech]['cost_col']
    vals = sorted(int(float(r['median_unit'])) for r in rows if r.get('median_unit') and abs(int(r['cost_col']) - c) <= 3)
    return int(round(statistics.median_low(vals) / 5.0)) * 5


# ------------------------------------------------------------------ XML value helpers (CO / RD pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                   # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def pop_gate(n):
    """the ONE-TIME big-city gate: population greater than n (PRIMER 4.1)"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def culture_doubling():
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


MW, TF, DS, MO, CP, EC, PF = ('TECH_HZ_MARKET_WARDENS', 'TECH_HZ_TRADE_FAIRS', 'TECH_HZ_DEPARTMENT_STORES',
                              'TECH_HZ_MAIL_ORDER', 'TECH_HZ_CONSUMER_PROTECTION', 'TECH_HZ_ELECTRONIC_COMMERCE',
                              'TECH_HZ_PERSONAL_FABRICATION')

# live replacement chains (a PrereqOrBuildings gate needs an ACTIVE building: list the chain - PRIMER 4.1)
MARKET_CHAIN = ['BUILDING_MARKET', 'BUILDING_SUPERMARKET', 'BUILDING_HYPERMARKET']   # Market -> Supermarket (Plastic El.)
TRADING_CHAIN = ['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT']              # as the live Department Store
POST_CHAIN = ['BUILDING_POST_OFFICE', 'BUILDING_HYPERMARKET']                        # Post Office -> Hypermarket (Smart Dust)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[MW] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:2;FLAVOR_CULTURE:1', '',
    '[Aristotle], The Constitution of the Athenians (Athenaion Politeia) 51.1, tr. H. Rackham, Aristotle in 23 Volumes '
    'vol. 20 (Loeb, 1952) - text read on Perseus 2026-11-28 (Perseus:text:1999.01.0046:chapter=51)',
    "Wherever buyers and sellers met in numbers, a city soon needed officers to keep the market honest. In Athens ten "
    "market wardens, the agoranomoi, were chosen by lot each year, five for the city and five for the harbour of "
    "Piraeus, to stop the sale of adulterated and spurious goods; ten controllers of measures checked weights and "
    "scales, and corn wardens watched the price of grain and bread. In Rome the aediles kept the streets and markets, "
    "and their edict on sales let a buyer return a slave or a beast with a hidden defect. In Constantinople the eparch, "
    "the prefect of the city, ruled the guilds of the capital by a book of regulations traditionally dated to the reign "
    "of Leo VI the Wise. In the cities of Islam the muhtasib, first mentioned in the early Abbasid period, walked the "
    "bazaar checking weights, prices and the quality of goods. The rules these wardens laid down for each trade "
    "were later written into the charters of the guilds.",
    '"To these the laws assign the superintendence of all merchandise, to prevent the sale of adulterated and '
    'spurious articles." - Aristotle, The Constitution of the Athenians',
    "Market Wardens bring the Agoranomion, which keeps a market honest, Trajan's Market and the Market Inspectors.",
    'A bronze balance scale with two pans and a small official seal stamped on its beam, set on a stone market table. '
    'Bronze, marble white and olive green.')
TECHS[TF] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:1;FLAVOR_CULTURE:1', 'iTradeMissionModifier:25',
    'William Blackstone, Commentaries on the Laws of England, book 3 (1768), chapter 4 "Of Public Courts of Common '
    'Law and Equity", section I (text: Avalon Project, Yale Law School, blackstone_bk3ch4, read 2026-11-28; long s '
    'modernised)',
    "In the twelfth and thirteenth centuries the counts of Champagne turned the markets of four towns into a cycle of "
    "six great fairs that ran through the year, at Lagny, Bar-sur-Aube, Provins and Troyes. Each fair lasted for "
    "weeks: first the cloth was sold, then leather, then spices and goods sold by weight, and in the last days the "
    "accounts were settled at the tables of Italian money-changers. Woollens from Flanders met silk and pepper brought "
    "over the Alps from Genoa, and the counts protected the merchants on the roads and kept order at the fairs. In "
    "England fairs were granted by royal charter, and a court of piepowder judged the quarrels of travelling traders "
    "before they moved on. Later fairs at Geneva, Lyon and Frankfurt took the same part. Because "
    "bills of exchange were written to fall due at a fair, the fairs became the clearing houses of European credit, "
    "and their payment days were a step towards the exchanges of later centuries.",
    '"The lowest, and at the same time the most expeditious, court of justice known to the law of England is the '
    'court of piepoudre..." - William Blackstone, 1768',
    "Trade Fairs bring the Court of Piepowder, which earns more from trade routes, and the Fair Convoy.",
    'Striped canvas market booths in a ring around a church spire, bales of cloth and a pack mule in front. Faded red, '
    'cream canvas and warm stone.')
TECHS[DS] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_GROWTH:2;FLAVOR_CULTURE:1', '',
    'Thorstein Veblen, The Theory of the Leisure Class (1899), chapter 4 "Conspicuous Consumption", p. 57 of the first '
    'edition - as quoted in Wikiquote "Thorstein Veblen" (read 2026-11-28)',
    "In 1852 Aristide Boucicaut became a partner in a Paris draper's shop, Au Bon Marche, and changed the way people "
    "bought things. Every article carried a fixed price, so there was no haggling; goods could be exchanged or the "
    "money refunded; and the profit came from selling much at a small margin. In 1869 a much larger "
    "building with ironwork by Louis-Auguste Boileau was designed for the store on the rue de Sevres. Others followed across the world: in Philadelphia "
    "John Wanamaker opened his Grand Depot in 1876, Moscow built its Upper Trading Rows between 1890 and 1893, and Tokyo "
    "had department stores of its own early in the next century. These houses were among the largest advertisers in the newspapers, and "
    "their reading rooms, restaurants and seasonal sales made shopping a pastime. In 1899 the economist Thorstein "
    "Veblen named the display of wealth through spending conspicuous consumption, and the department store was its "
    "stage.",
    '"Conspicuous consumption of valuable goods is a means of reputability to the gentleman of leisure." - Thorstein '
    'Veblen, The Theory of the Leisure Class',
    "Department Stores bring the Bargain Basement, Wanamaker's Grand Depot and the Ladies' Mile, the National Wonder of "
    "the Bazaar.",
    'A grand iron-and-glass atrium with balconies on several floors, a wide staircase and shoppers carrying parcels. '
    'Gilt, glass blue and warm cream.')
TECHS[MO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_GROWTH:3', '',
    'Motto printed in the first catalogue of a British mail-order house (Littlewoods, Liverpool, May 1932), as quoted '
    'in Wikipedia "Mail order" (read 2026-11-28); the em dash written as a hyphen, the closing ellipsis left out. '
    'Review: replaces the Defoe line on Stourbridge Fair (only thematically linked)',
    "Buying from a list at a distance needed cheap postage, a railway and printed pictures of the goods. In 1861 "
    "Pryce Pryce-Jones, a draper of Newtown in mid Wales, began sending lists of his Welsh flannel to customers who "
    "could not come to town, and dispatched their orders by post and train; Queen Victoria and Florence Nightingale "
    "were among his customers. In 1872 Aaron Montgomery Ward of Chicago mailed the farmers of the Midwest a single "
    "price sheet, which within two decades had become an illustrated book of more than five hundred pages, and in 1888 "
    "Richard Sears began selling watches by mail. Britain's parcel post opened in 1883; in the United States free "
    "rural delivery was general by 1902, and the domestic parcel post of 1913 brought the goods to the farm gate. The "
    "catalogue put the city's shops in every farmhouse and taught millions to choose from a picture and to buy "
    "from a seller they would never meet.",
    '"We hoist our Flag in the Port of Supply, and right away we sail to the Ports of Demand - the Homes of the '
    'People. This Catalogue is our Ship." - mail-order catalogue, 1932',
    "Mail Order brings the Catalogue Warehouse and the Royal Welsh Warehouse.",
    'A thick illustrated catalogue lying open on a farmhouse table beside a brown paper parcel tied with string. '
    'Paper cream, string brown and printer black.')
TECHS[CP] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:3;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:2', 'iHappiness:1',
    'John F. Kennedy, Special Message to the Congress on Protecting the Consumer Interest, 15 March 1962, first '
    'sentence (text: The American Presidency Project, UC Santa Barbara, read 2026-11-28)',
    "When goods came from far away in sealed packets, a buyer could no longer judge them by eye. In 1906 Upton "
    "Sinclair's novel The Jungle described the meat-packing houses of Chicago, and the same year the United States "
    "passed the Pure Food and Drug Act and the Meat Inspection Act. A book of 1927, Your Money's Worth, called for "
    "testing goods on the buyer's behalf, and in 1936 Consumers Union began to publish test reports, refusing all "
    "advertising. On 15 March 1962 President John F. Kennedy asked Congress to protect four rights of the consumer: "
    "the right to safety, to be informed, to choose and to be heard. A book of 1965 on dangerous car design, Unsafe at "
    "Any Speed, helped bring federal car safety standards, and the Fair Credit Reporting Act of 1970 let people see "
    "what credit bureaus recorded about them. In 1985 the United Nations adopted guidelines for consumer protection. "
    "Newspapers, radio and television carried the warnings, and the same body of law later shielded buyers online.",
    '"Consumers, by definition, include us all." - John F. Kennedy, message to Congress, 1962',
    "Consumer Protection brings the Product Testing Laboratory, which makes a city healthier and happier.",
    'A shield with a check mark in front of a shopping basket holding a tin, a bottle and a small appliance. Clean '
    'white, signal green and steel grey.')
TECHS[EC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_SCIENCE:2', '',
    'A Framework for Global Electronic Commerce, The White House, 1 July 1997, "Principles", 1 (text: '
    'clintonwhitehouse4.archives.gov, read 2026-11-28) - an epigraph from a primary document',
    "In 1979 the English engineer Michael Aldrich connected a domestic television set through the telephone line to a "
    "transaction-processing computer, so that orders could be placed from home; in May 1984 a seventy-two-year-old "
    "woman in Gateshead became the first recorded home shopper on such a system. France went further: from 1982 the "
    "state telephone service gave away Minitel terminals, and within a few years millions of homes used them to look "
    "up numbers, book train tickets, bank and order from mail-order houses. When the World Wide Web opened to "
    "commerce, the missing piece was safe payment. Public-key encryption, built into web browsers from 1994, let a "
    "stranger send a card number across the network, and online shops, auctions and marketplaces multiplied in the "
    "late 1990s, with great warehouses behind them, and the largest online marketplaces became some of the "
    "biggest firms in the world.",
    '"The private sector should lead." - A Framework for Global Electronic Commerce, 1997',
    "Electronic Commerce brings the Fulfilment Centre and Minitel.",
    'A glowing shopping cart made of light lines above a small padlock and a parcel. Electric blue, white and warm '
    'orange.')
TECHS[PF] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:3;FLAVOR_PRODUCTION:4;FLAVOR_SCIENCE:2', '',
    'Richard P. Feynman, "There\'s Plenty of Room at the Bottom", talk at the American Physical Society meeting, '
    'Caltech, 29 December 1959 (transcript: zyvex.com/nanotech/feynman.html, read 2026-11-28)',
    "Personal fabrication means making a thing where it is needed, from a design sent as a file. In 1998 a course at "
    "the Massachusetts Institute of Technology called How To Make (Almost) Anything taught students to use "
    "computer-driven cutters, mills and printers, and from 2001 small fab labs with the same machines were set up in "
    "towns far from any factory, the first outside the institute at a rural training centre in India in 2002. In 2005 the "
    "RepRap project began at the University of Bath to build a printer that could make most of its own parts, and in "
    "September 2006 a prototype printed a part of itself. In space the case is stronger, because every kilogram must "
    "be launched: in 2014 a printer on the International Space Station made the first objects printed in orbit, and "
    "from 2018 the Refabricator experiment tested turning plastic waste into new feedstock there. Printing goods and spare parts "
    "on site is part of every serious plan for living on the Moon and beyond.",
    '"The principles of physics, as far as I can see, do not speak against the possibility of maneuvering things atom '
    'by atom." - Richard Feynman, 1959',
    "Personal Fabrication brings the Habitat Print Shop and the Feedstock Reclamation Plant for orbital cities.",
    'A small desktop 3D printer printing a gear, a coil of filament beside it and a faint planet in the window behind. '
    'Matte black, filament orange and deep blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Market Wardens (Classical)
B(key='HZ_AGORANOMION', kind='REG', name='Agoranomion', tech=MW, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MARKET_CHAIN))],
  eff=[('CommerceChanges', commerce(2))], props=[('CRIME', -5)],
  flav=[('GOLD', 4)],
  summary='+2 gold, -5 crime per turn; needs a Market or its successor',
  pedia="The agoranomion was the office of a Greek city's market wardens, the agoranomoi, on or beside its agora. "
        "From there the wardens kept order among the stalls: they certified goods, weights and scales, controlled the "
        "changing of money, fixed the price of some goods and saw to the city's supply of grain. A cheat who was not "
        "free could be beaten, and the wardens were often shown walking the agora with a whip; a citizen paid a fine. "
        "Cities elected several wardens each year, Athens ten. Wealthy wardens sometimes paid for public works out of "
        "their own pockets, and in time agoranomos became an honorary title for a benefactor. A market with a "
        "warden's office was one where a stranger could buy without fear of being cheated.",
  strategy="An office of market wardens earns a little gold and keeps crime down. Several are needed for the Ladies' "
           "Mile, and Trajan's Market and the Market Inspectors need one.",
  icon='A small stone office with a columned porch on a market square, a bronze balance hanging at its door. Marble '
       'white, bronze and olive green.',
  splash=None)

B(key='HZ_TRAJANS_MARKET', kind='WW', name="Trajan's Market", tech=MW, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[pop_gate(5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_AGORANOMION']))],
  eff=[('CommerceChanges', commerce(7, 0, 4))] + culture_doubling() +
      [('iTradeRoutes', 1), ('SpecialistCounts', specialists([('SPECIALIST_MERCHANT', 2)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 5), ('CULTURE', 3)], nuke=True,
  summary='+7 gold, +4 culture (doubles), +1 trade route, 2 Merchant slots, Great Merchant points; needs pop 6 and '
          'an Agoranomion',
  pedia="Trajan's Market rises in a great half-circle of brick against the cut-away flank of the Quirinal Hill in "
        "Rome, beside the forum of the emperor Trajan. It was probably designed by Apollodorus of Damascus, Trajan's "
        "architect, and built between about 100 and 110 AD as part of the forum, which was inaugurated in 113. Its "
        "several levels of rooms open onto terraces and onto a street later called the Via Biberatica, and a great "
        "hall is roofed by a concrete vault on piers that lets in air and light. Long called the oldest shopping mall "
        "in the world, its rooms may have served the imperial administration as well as shopkeepers. In the Middle "
        "Ages it was fortified with the Torre delle Milizie; since 2007 it has housed the Museum of the Imperial Fora.",
  strategy="Rome's great market hall brings gold, a trade route, Merchant slots, lasting culture and Great Merchants. "
           "It needs an Agoranomion in the city.",
  icon='A tall half-circle of red brick arcades on several levels against a hillside, a medieval tower behind it. '
       'Roman brick red, travertine and sky blue.',
  splash='Rome about 115 AD: the curved brick facade of Trajan\'s Market rises in tiers of arched shop fronts against '
         'the Quirinal Hill above the paved forum; shopkeepers set out amphorae, bolts of cloth and baskets of fruit '
         'under the arches, citizens in togas climb the stairs, and a vaulted hall glows above. Warm brick red, '
         'travertine cream, deep blue sky and bright cloth.')

# ------------------------------------------------------------------ Trade Fairs (Medieval)
B(key='HZ_COURT_OF_PIEPOWDER', kind='REG', name='Court of Piepowder', tech=TF, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(MARKET_CHAIN))],
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)], props=[('CRIME', -4)],
  flav=[('GOLD', 4)],
  summary='+10 percent trade route yield, +1 gold, -4 crime per turn; needs a Market or its successor',
  pedia="A court of piepowder, from the French for dusty feet, was set up by an English borough or lord whenever a "
        "fair or market was held, to judge the travelling traders who came to it. It heard quarrels over sales and "
        "debts, thefts and brawls on the spot, before the mayor and bailiffs or the lord's steward, and in the twelfth "
        "century a case had to be decided within a day and a half, before the parties could leave. Its punishments "
        "were fines, the pillory or the tumbrel; a loser who could not pay had his goods seized and sold. Hundreds of "
        "such courts sat in the Middle Ages, and most of their work passed to the ordinary courts by the seventeenth "
        "century. Bristol's was abolished only in 1971, and the last of them lost their powers in 1977.",
  strategy="Quick justice for travelling merchants makes this city's trade routes pay more and keeps crime down. "
           "Several are needed for the Ladies' Mile.",
  icon='A trestle table under an awning at a fair, a judge with a staff and two merchants arguing over a bale of cloth. '
       'Dusty brown, red awning and parchment cream.',
  splash=None)

# ------------------------------------------------------------------ Department Stores (Industrial)
B(key='HZ_BARGAIN_BASEMENT', kind='REG', name='Bargain Basement', tech=DS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(TRADING_CHAIN))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(3))], props=[],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+1 happiness, +3 gold; needs a Trading Post or a Shopping District',
  pedia="In 1909 the Boston merchant Edward Filene opened an Automatic Bargain Basement under his family's department "
        "store, to sell surplus stock and goods bought cheaply from other shops. Every article was tagged with its "
        "price and the date it went on sale. If it was still unsold after twelve days it was marked down by a quarter, "
        "then by a half and by three quarters at intervals of six selling days, and whatever remained after thirty "
        "days was given to charity. Shoppers came early and watched the dates, and most goods sold within the first "
        "twelve days. Basements of cut-price goods became part of many department stores, where people of small "
        "means could buy what the floors above sold to the well-off.",
  strategy="Cheap goods under the big store make this city happier and earn a little gold. Several are needed for the "
           "Ladies' Mile, and Wanamaker's Grand Depot needs one.",
  icon='A crowded basement sales floor with price-tagged racks of coats and a big markdown sign without letters. '
       'Brick red, bright yellow and dark blue.',
  splash=None)

B(key='HZ_WANAMAKERS_GRAND_DEPOT', kind='WW', name="Wanamaker's Grand Depot", tech=DS, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[pop_gate(8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_BARGAIN_BASEMENT']))],
  eff=[('CommerceChanges', commerce(12, 0, 4))] + culture_doubling() +
      [('iHappiness', 2), ('CommerceModifiers', commerce(10))],
  gp=('UNIT_MERCHANT', 3), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+12 gold, +4 culture (doubles), +2 happiness, +10 percent gold, Great Merchant points; needs pop 9 and a '
          'Bargain Basement',
  pedia="In 1876 the Philadelphia clothier John Wanamaker bought an abandoned station of the Pennsylvania Railroad "
        "and opened it as the Grand Depot, in time for the visitors to the Centennial Exposition; with its Moorish "
        "front it looked like one of the fair's pavilions. In 1877 he filled the hall with women's clothing and dry "
        "goods as well as men's, around a circular counter with a hundred and twenty-nine counters in rings about it, "
        "and Philadelphia had its first department store. Wanamaker printed guarantees in his advertisements, refunded "
        "the money for returned goods and is credited with the price tag. The store is named as the first with "
        "electric light, in 1878, with a telephone, in 1879, and with pneumatic tubes for cash, in 1880. In 1911 the "
        "depot gave way on the same site to a twelve-storey store designed by Daniel Burnham.",
  strategy="America's great store of the Centennial brings much gold, happiness, lasting culture and Great Merchants. "
           "It needs a Bargain Basement in the city.",
  icon='A long hall with a Moorish-style front of striped arches and small domes, flags flying from its roof. Brick '
       'red, cream and gold.',
  splash='Philadelphia in 1877: inside the vast Grand Depot under a timber roof, rings of counters spread round a '
         'circular centre counter, gas and early electric lamps shine on bolts of cloth, gloves and hats, clerks in '
         'aprons serve ladies in bustles and gentlemen in top hats, and the Moorish arches of the front glow beyond. '
         'Warm wood brown, gilt, cream and deep red.')

# the capstone's Type is fixed by the guide (3.1): BUILDING_HZ_CAPSTONE_BAZAAR; the display name is ours
B(key='HZ_CAPSTONE_BAZAAR', kind='NW', name="Ladies' Mile", tech=DS, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_AGORANOMION', 3), ('BUILDING_HZ_COURT_OF_PIEPOWDER', 2),
                                           ('BUILDING_HZ_BARGAIN_BASEMENT', 2)]))],
  # review: trimmed to the capstone rule exactly (1.5 x own iCost 1740 x Industrial median 5.63 = 14.7; was 56.6): 15.0
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 3 x 280 + 2 x 380 + 2 x 870 = 5080; target 1.5 x
  # 5080 x 5.63 / 1000 = 42.9; both strengthening lines +1 -> +4 gold: value 43.8
  eff=[('CommerceChanges', commerce(1, 0, 1)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_AGORANOMION', (4,)),
                                               ('BUILDING_HZ_COURT_OF_PIEPOWDER', (4,))]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 4)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=False,
  tradition=True,
  summary='capstone: every Agoranomion +4 gold, every Court of Piepowder +4 gold; '
          '+1 gold, +1 culture, Great Merchant points, the Bazaar\'s tradition for units trained here; '
          'needs 3 Agoranomia, 2 Courts of Piepowder and 2 Bargain Basements',
  pedia="The Ladies' Mile was the great shopping district of New York in the decades after the Civil War. From 1868, "
        "when the dry goods house of Arnold Constable moved there, rows of brownstone houses were replaced by store "
        "palaces of cast iron and stone: the department stores of B. Altman, Lord and Taylor and many others, with "
        "jewellers, booksellers, piano showrooms and theatres between them. Its name came from the women who shopped "
        "there, for the district was safe enough to walk without a male escort, and the Sixth Avenue elevated railway "
        "of 1878 brought shoppers of every class. When fashion moved uptown the buildings became lofts and "
        "warehouses, and in 1989 the city protected four hundred and forty of them as a historic district.",
  strategy="The National Wonder of the Bazaar: every Agoranomion and Court of Piepowder you own earns more, and "
           "units trained here carry the Bazaar's tradition. It needs "
           "several Agoranomia, Courts of Piepowder and Bargain Basements.",
  icon='A street corner of cast-iron store palaces with tall arched windows and striped awnings. Cast-iron white, '
       'stone grey and awning green.',
  splash='New York in 1885: Broadway on the Ladies\' Mile, a street of cast-iron and stone department stores with tall '
         'arched windows, awnings and flags; carriages and horse cars pass, women in long dresses and hats stroll '
         'with parcels, and the elevated railway crosses at the end of the street. Cast-iron white, soot grey, green '
         'awnings and a hazy afternoon sky.')

# ------------------------------------------------------------------ Mail Order (Industrial)
B(key='HZ_CATALOGUE_WAREHOUSE', kind='REG', name='Catalogue Warehouse', tech=MO, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(POST_CHAIN))],
  eff=[('CommerceChanges', commerce(4)), ('YieldChanges', yields(0, 2))], props=[],
  flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='+4 gold, +2 production; needs a Post Office (or its successor)',
  pedia="A mail-order house needed a building unlike any shop: one where thousands of letters were opened every "
        "day, each order was split among the departments that held the goods, and the parts met again in a shipping "
        "room in time for the mail train. In Newtown, Pryce-Jones put a warehouse with its own post office beside the "
        "railway line. In Chicago Sears, Roebuck opened a catalogue plant in 1906, and in 1908 Montgomery Ward "
        "finished a catalog house stretching nearly a quarter of a mile along the Chicago River, with more than a "
        "million square feet of floor. Chutes, conveyors and timetables for every order made such warehouses models "
        "of the factory method applied to selling, and of the stores that sell from a screen today.",
  strategy="A mail-order warehouse earns gold and keeps many hands busy. The Royal Welsh Warehouse needs one in its "
           "city.",
  icon='A long brick warehouse beside a railway siding, parcels sliding down a chute into a waiting mail van. Brick '
       'red, rail grey and parcel brown.',
  splash=None)

B(key='HZ_ROYAL_WELSH_WAREHOUSE', kind='WW', name='Royal Welsh Warehouse', tech=MO, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[pop_gate(6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CATALOGUE_WAREHOUSE']))],
  eff=[('CommerceChanges', commerce(10, 0, 3))] + culture_doubling() +
      [('iTradeRoutes', 1), ('BuildingHappinessChanges', bhappy([('BUILDING_HZ_CATALOGUE_WAREHOUSE', 1)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 2)], flav=[('GOLD', 6), ('CULTURE', 2)], nuke=True,
  summary='+10 gold, +3 culture (doubles), +1 trade route, every Catalogue Warehouse +1 happiness (player-wide), '
          'Great Merchant points; needs pop 7 and a Catalogue Warehouse',
  pedia="Pryce Pryce-Jones, apprenticed to a Newtown draper at twelve, took over his master's business in 1856 and "
        "named his shop the Royal Welsh Warehouse in 1859, the year the railway reached Newtown. From 1861 he sent "
        "lists of Welsh flannel to distant customers and dispatched their orders by post and train, the first "
        "mail-order business on a large scale. His customers included Queen Victoria and Florence Nightingale, he "
        "sold across Europe, to America and to Australia, and he supplied the Russian army with a blanket he had "
        "patented, an early sleeping bag. In 1879 he built a tall red-brick Royal Welsh Warehouse in the centre of the "
        "town, and by 1880 he had more than a hundred thousand customers. He was knighted in 1887. The building still "
        "stands and housed a mail-order firm until 2011.",
  strategy="The first great mail-order house brings gold, a trade route, lasting culture and Great Merchants, and makes "
           "every Catalogue Warehouse you own a source of happiness. It needs a Catalogue Warehouse in the city.",
  icon='A tall red-brick Victorian warehouse with rows of arched windows and a clock in its gable. Red brick, slate '
       'grey and Welsh green hills.',
  splash='Newtown, mid Wales, in 1880: the tall red-brick Royal Welsh Warehouse rises above slate roofs with green '
         'hills behind; porters wheel hand carts of brown paper parcels to a steam train waiting at the station, '
         'clerks with ledgers lean from the windows, and bales of flannel are stacked by the door. Red brick, slate '
         'blue, hill green and white steam.')

# ------------------------------------------------------------------ Consumer Protection (Atomic)
B(key='HZ_PRODUCT_TESTING_LABORATORY', kind='REG', name='Product Testing Laboratory', tech=CP, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(TRADING_CHAIN))],
  eff=[('iHealth', 1), ('iHappiness', 1), ('CommerceChanges', commerce(0, 2))], props=[('CRIME', -3), ('DISEASE', -3)],
  flav=[('GOLD', 2), ('GROWTH', 3), ('SCIENCE', 1)],
  summary='+1 health, +1 happiness, +2 research, -3 crime and -3 disease per turn; needs a Trading Post or a '
          'Shopping District',
  pedia="A product testing laboratory buys goods in ordinary shops, as any customer would, and tests them against one "
        "another: it runs washing machines until they fail, measures what is really in a tin, and checks whether a "
        "heater can start a fire. The idea came from the American book Your Money's Worth of 1927, which led to the "
        "testing body Consumers' Research; a quarrel in 1936 produced Consumers Union, whose reports, paid for by "
        "readers and free of advertising, became a model for testing bodies in many countries. Their ratings changed "
        "the goods as well as the purchases, because makers began to design for the tests, and their findings of "
        "danger fed the laws that made recalls and safety standards compulsory.",
  strategy="Independent tests of what the shops sell keep this city healthier, happier and safer and add a little "
           "research.",
  icon='A laboratory bench with a washing machine under test, gauges and a clipboard with a tick mark. White, steel '
       'grey and signal green.',
  splash=None)

# ------------------------------------------------------------------ Electronic Commerce (Information)
B(key='HZ_FULFILMENT_CENTRE', kind='REG', name='Fulfilment Centre', tech=EC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(TRADING_CHAIN))],
  eff=[('CommerceChanges', commerce(7)), ('YieldChanges', yields(0, 2))], props=[],
  flav=[('GOLD', 5), ('PRODUCTION', 2)],
  summary='+7 gold, +2 production; needs power and a Trading Post or a Shopping District',
  pedia="A fulfilment centre is the warehouse of a shop that has no counter. Orders arrive as data; the stock, shelved "
        "wherever there is room and tracked by computer, is picked, packed and handed to parcel carriers within "
        "hours. The mail-order houses had begun the method with chutes and conveyors; the online retailers of the "
        "1990s and 2000s built warehouses of hundreds of thousands of square metres beside motorways and airports, "
        "and in the 2010s fleets of small mobile robots began to carry the shelves to the pickers. Such centres made "
        "next-day and same-day delivery common in many countries and changed the work of millions of warehouse "
        "staff and drivers.",
  strategy="The warehouse behind online shopping earns gold and adds production. Minitel needs one in its city.",
  icon='A vast warehouse interior with tall shelving racks, small orange robots moving shelves and parcels on a '
       'conveyor. Concrete grey, orange and cardboard brown.',
  splash=None)

B(key='HZ_MINITEL', kind='WW', name='Minitel', tech=EC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[pop_gate(9), ('bPrereqPower', 1),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_FULFILMENT_CENTRE']))],
  eff=[('CommerceChanges', commerce(18, 14, 5))] + culture_doubling() +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_FULFILMENT_CENTRE', (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('EDUCATION', 5)], flav=[('GOLD', 5), ('SCIENCE', 3)], nuke=True,
  summary='+18 gold, +14 research, +5 culture (doubles), every Fulfilment Centre +2 gold (player-wide), Great Engineer '
          'points; needs pop 10, power and a Fulfilment Centre',
  pedia="Minitel, officially Teletel, was the French national videotex service and the first mass-market online "
        "service in the world. In 1978 the state telephone administration began to design an electronic telephone "
        "directory to replace the printed books, and to make people use it the state gave the terminals away free. "
        "A trial began at Saint-Malo in July 1980, and the service opened across France in 1982. By 1988 three "
        "million terminals were installed, at the peak about nine million, and thousands of services had appeared: "
        "train and airline tickets, banking, news, messaging and mail-order shopping, all billed with the telephone "
        "account. The service closed on 30 June 2012.",
  strategy="France's national online network brings gold, research, lasting culture and Great Engineers, and makes "
           "every Fulfilment Centre you own earn more. It needs a Fulfilment Centre in the city.",
  icon='A small beige terminal with a fold-down keyboard and a glowing screen of coloured block graphics. Beige, '
       'screen blue and teletext colours.',
  splash='France in 1985: a family kitchen at evening, a small beige Minitel terminal on the table glowing with block '
         'graphics of a train timetable while a girl types and her parents watch; through the window the lights of '
         'a telephone exchange and a train crossing a viaduct. Warm lamplight, beige, screen blue and night purple.')

# ------------------------------------------------------------------ Personal Fabrication (Nanotech, orbital)
B(key='HZ_HABITAT_PRINT_SHOP', kind='REG', name='Habitat Print Shop', tech=PF, adv='ADVISOR_ECONOMY', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(8, 0, 4))], props=[],
  flav=[('GOLD', 3), ('GROWTH', 3)],
  summary='orbital cities: +3 happiness, +8 gold, +4 culture',
  pedia="In November 2014 a 3D printer aboard the International Space Station made the first objects printed in "
        "orbit, and soon after it printed a ratchet wrench whose design had been sent up from the ground as a file. "
        "A habitat print shop takes the idea to a settlement: instead of waiting months for a cargo ship, residents "
        "choose fasteners, kitchenware, toys and spare parts from a library of designs and collect them the same "
        "day. It is an extrapolation of printers already flown; which goods such a shop could really make is still "
        "being tested.",
  strategy="Printing everyday goods on the spot makes an orbital city happier and earns gold and culture. Like every "
           "space building it cannot be bought with gold.",
  icon='A bright shop counter in a curved habitat corridor, a row of printers making cups and toys behind glass. '
       'Warm white, soft orange and deep blue.',
  splash=None)

B(key='HZ_FEEDSTOCK_RECLAMATION_PLANT', kind='REG', name='Feedstock Reclamation Plant', tech=PF,
  adv='ADVISOR_ECONOMY', cats=ORBITAL,
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 6)), ('iHealth', 1), ('CommerceChanges', commerce(4))], props=[],
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='orbital cities: +6 production, +1 health, +4 gold',
  pedia="Every scrap of plastic in a habitat was launched at great cost, and throwing it away wastes it. From 2018 "
        "the Refabricator experiment on the International Space Station tested a closed loop: it melted plastic items into "
        "new filament and printed fresh parts from it. A feedstock reclamation plant would do the same at the scale "
        "of a city, grinding worn goods, packaging and broken parts into stock for the habitat's printers and "
        "workshops. It is an extrapolation of that experiment; its output stays small beside imports, but it keeps "
        "the workshops supplied between cargo flights.",
  strategy="Recycling waste into printer stock gives an orbital city production, a little gold and better health. Like "
           "every space building it cannot be bought with gold.",
  icon='A compact machine grinding plastic scraps into a spool of filament beside a curved habitat wall. Steel grey, '
       'recycled-plastic colours and soft green.',
  splash=None)

# ---------------------------------------------------------------- units (MB / RD pattern: deep copy of a live unit + edits)
# edits: list of (tag, value); value 'TYPE' = the unit's own Type; ('amounts', [...]) sets the PropertySource amounts in
# order; ('hurry', fraction) sets the hurry outcome's Constant to fraction x iCost.
UNITS = [
    dict(t='UNIT_HZ_MARKET_INSPECTORS', name='Market Inspectors', src='UNIT_PATROLS', tech=MW,
         edits=[('PrereqOrBuildings', ['BUILDING_HZ_AGORANOMION']), ('amounts', [-10, -4])],
         upg=['UNIT_GUARD'], art_src='ART_DEF_UNIT_PATROLS',
         diff='UNIT_PATROLS (Patrols, Law Enforcement, live x38) -> Type, texts (+ Help), PrereqTech Market Wardens, '
              'iCost by the column median; PrereqOrBuildings town patrol / guardhouse chain -> Agoranomion (inspectors '
              'of the market, not a watch); city crime -8 -> -10 (plot -4 unchanged); everything else as Patrols '
              '(iCombat 8, UnitAIs, UnitUpgrades Guard)',
         pedia="In the cities of Islam the muhtasib, the inspector of the markets, and his assistants walked the "
               "bazaar checking weights and measures, the quality of bread and cloth and the honesty of prices. "
               "Handbooks of hisba, such as the Nihayat al-rutba of al-Shayzari, who died in 1193, told them how each "
               "trade could cheat and how to catch it. In Mamluk Cairo the muhtasib watched the market from a raised "
               "stand and could have cheats whipped or paraded through the streets. Like the agoranomoi of the Greek "
               "cities and the aediles of Rome, they were police of the market rather than of the streets, and their "
               "rounds kept trade honest and quarrels few.",
         help="Classical inspectors of the market: keep them in a city to cut its crime. They need an Agoranomion and "
              "upgrade to the Guard.",
         brief='A turbaned market inspector with a staff and a small balance, checking loaves on a baker\'s stall '
               'while an assistant holds a ledger. Sand, indigo and bread brown.'),
    dict(t='UNIT_HZ_FAIR_CONVOY', name='Fair Convoy', src='UNIT_SUPPLY_TRAIN', tech=TF,
         edits=[('Capture', 'TYPE'), ('iBaseTrade', 80), ('iCombat', 4), ('hurry', 0.85)],
         upg=['UNIT_FREIGHT'], art_src='ART_DEF_UNIT_SUPPLY_TRAIN',
         diff='UNIT_SUPPLY_TRAIN (Supply Train, Engineering, live x48) -> Type, Capture (itself), texts (+ Help), '
              'PrereqTech Trade Fairs, iCost by the column median; iBaseTrade 60 -> 80 (goods for a great fair); '
              'iCombat 3 -> 4 (armed guards of the convoy); hurry Constant 204 -> 0.85 x iCost (the Supply Train\'s '
              'ratio); UnitUpgrades Supply Freight and ObsoleteTech Motorized Transportation unchanged; no edge INTO it '
              '(Supply Train keeps its targets)',
         pedia="Merchants bound for the fairs of Champagne travelled together, with pack mules or wagons, for safety "
               "on the long roads from Italy and Flanders, and the counts of Champagne took the fair merchants under "
               "their protection. From Genoa the caravans crossed the Alps by the Mont Cenis pass, a journey of more "
               "than a month, and professional carriers sometimes made the trip under contract to merchants who stayed "
               "at home and sent agents in their place. A convoy that arrived safely sold its cloth and spices, settled "
               "its debts on the payment days and carried home bills of exchange instead of coin.",
         help="A Medieval merchant convoy: send it to a foreign city on a trade mission for gold, or use it to hurry "
              "production in one of your cities. It upgrades to the Supply Freight.",
         brief='A file of loaded pack mules and a covered wagon with armed riders on a mountain road, bales of cloth '
               'roped on the packs. Earth brown, cloth red and Alpine grey.'),
]

# ---------------------------------------------------------------- re-home proposals
# tools\rehome_check.py does not know round-11 technologies ("unknown technology"): verdicts by hand (DECISIONS_R11 3;
# R8 acceptance -15 <= d <= +9, d >= 10 only for a World Wonder; columns on the NEW grid, weave\grid_after.tsv).
REHOME = [
    ('BUILDING_TROYES_TRADE_FAIR', 'building', 'TECH_CHARTERS', TF,
     'The Champagne fairs (Troyes held two of the six) are the subject of Trade Fairs. Core World Wonder: merge entry '
     '(Type + PrereqTech; no loss-prone tag set on it). VERDICT (manual): SAFE-LATER - Charters x_new 54, Trade Fairs '
     'x_new 59 (plan), d = +5 (cost_col 47 -> 49). Dependants: Scarborough Fair names it in PrereqNotInCityBuildings '
     '(moves with it), Cultures module building production bonuses (no gates). ObsoleteTech Railroad (x80) stays '
     'after the new technology. Player and AIs own neither technology (columns 54 / 59 > 24).'),
    ('BUILDING_SCARBOROUGH_FAIR', 'building', 'TECH_CHARTERS', TF,
     'A chartered medieval fair (Scarborough, 1253): the subject of Trade Fairs. Core World Wonder: merge entry. '
     'VERDICT (manual): SAFE-LATER - d = +5 as Troyes; dependants Troyes (PrereqNotInCityBuildings) and Cultures '
     'production bonuses only.'),
    ('BUILDING_DEPARTMENT_STORE', 'building', 'TECH_CONSUMERISM', DS,
     'The department store is the subject of Department Stores itself. Core building: merge entry (Type + PrereqTech; '
     'it has no GreatPeopleUnitType / PropertySpawnUnit / bFreshWater / iDCMAirbombMission to restate). VERDICT '
     '(manual): SAFE-EARLIER - Consumerism x_new 99; Department Stores lies between Advertising (81) and Consumerism '
     '(99), so d = -1 to -17 (cost_col 74 -> provisional 67: -7); reject if the plan puts it 16 or more columns before '
     'Consumerism. Dependants: a core World Wonder lists it in PrereqOrBuildings with Hypermarket (gets easier, not '
     'harder), Thunderbrd trait production modifiers (no gates); its obsolete link to Hypermarket (XR target) stays.'),
    ('BUILDING_MAIL_ORDER_CATALOGUE', 'building', 'TECH_TELEGRAPH', MO,
     'Selling from a catalogue is the subject of Mail Order. Core building: merge entry. VERDICT (manual): SAFE - '
     'Telegraph x_new 82; Mail Order lies after Railroad (80) and before Consumerism (99): d = -1 to +16; accept only '
     'if the plan puts Mail Order at x_new 91 or earlier (d <= +9). Its gates (Post Office in the city, Telegraph '
     'Station or Telephone Network) keep it behind Telegraph anyway. No dependants in Assets XML / Python.'),
    ('BUILDING_HZ_REPRAP_PROJECT', 'building', 'TECH_3D_PRINTING', PF,
     'The self-copying RepRap printer is named in the subject of Personal Fabrication. Pack World Wonder (batch HN): '
     'staged line changed in place. VERDICT (manual): SAFE-LATER - 3D Printing x_new 127, Personal Fabrication after '
     'Rapid Prototyping (130) and before Lunar Manufacturing (141): d = +4 to +13 (a World Wonder may move 10+). It '
     'needs three Makerspaces (3D Printing) - unchanged. No dependants (art define and its own entry only).'),
]
# integration r11 (item 8, the final re-home table, `tools\rehome_check_r11.py --all` on the final plan): withdrawn -
# the Mail Order Catalogue moves d = +12 (not a World Wonder: refused by round 8's +9 limit) and the RepRap Project, a
# live World Wonder, d = +20 (DECISIONS_R11 10: no re-home moves a live wonder more than 9 columns later). Both stay
# on their live technologies (Telegraph, 3D Printing).
REHOME = [r for r in REHOME if r[0] not in ('BUILDING_MAIL_ORDER_CATALOGUE', 'BUILDING_HZ_REPRAP_PROJECT')]

# ---------------------------------------------------------------- great people names (all dead; none in the game)
GP = [
    ('UNIT_MERCHANT', 'Francesco Balducci Pegolotti', 'Florentine merchant of the Bardi company, fl. 1310-1347; his Pratica della mercatura describes the fairs of Champagne'),
    ('UNIT_MERCHANT', 'Aristide Boucicaut', 'French merchant, 1810-1877; made Au Bon Marche in Paris the model department store from 1852'),
    ('UNIT_MERCHANT', 'Marguerite Boucicaut', 'French merchant and philanthropist, 1816-1887; ran Au Bon Marche after her husband\'s death'),
    ('UNIT_MERCHANT', 'John Wanamaker', 'American merchant, 1838-1922; Grand Depot of Philadelphia (1876), Postmaster General'),
    ('UNIT_MERCHANT', 'Pryce Pryce-Jones', 'Welsh draper, 1834-1920; first large mail-order business, Newtown (1861)'),
    ('UNIT_MERCHANT', 'Aaron Montgomery Ward', 'American merchant, 1843-1913; Chicago mail-order catalogue (1872)'),
    ('UNIT_MERCHANT', 'Richard Warren Sears', 'American merchant, 1863-1914; watches by mail (1888), the Sears catalogue'),
    ('UNIT_MERCHANT', 'Edward Filene', 'American merchant, 1860-1937; Automatic Bargain Basement, Boston (1909)'),
    ('UNIT_SCIENTIST', 'Harvey Washington Wiley', 'American chemist, 1844-1930; food testing at the Bureau of Chemistry, father of the 1906 food law'),
    ('UNIT_GREAT_STATESMAN', 'Esther Peterson', 'American consumer advocate, 1906-1997; first presidential adviser for consumer affairs (1964)'),
    ('UNIT_SCIENTIST', 'Colston Warne', 'American economist, 1900-1987; first president of Consumers Union (1936)'),
    ('UNIT_GREAT_ENGINEER', 'Michael Aldrich', 'English engineer, 1941-2014; online shopping by television and telephone line (1979)'),
]

HINTS = [
    "The Ladies' Mile, the Bazaar's capstone, needs Agoranomia, Courts of Piepowder and Bargain Basements in your "
    "realm and makes every one of them pay more; units trained in its city carry the Bazaar's tradition.",
    "Build an Agoranomion in your market cities early: it keeps crime down, lets you train Market Inspectors and opens "
    "the way to Trajan's Market.",
]


# ====================================================================================== EMIT
def esc(s):
    assert not re.search(r'[<>%]', s), s
    s.encode('ascii')
    return s.replace('&', 'and')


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
    return e.get('cats', EARTH) != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    space = is_space(e)
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if USE_TRADITION and TRADITION_KNOWN and e.get('tradition'):
        # schema order: FreePromoTypes immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + THREAD)])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e['key'] == 'HZ_CAPSTONE_BAZAAR':      # review: as the installed round-8 capstone BUILDING_HZ_CAPSTONE_BELL
        L.append(('bForceNoPrereqScaling', 1))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if space else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if space else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


# ---------------------------------------------------------------- units (gen_mb.py / gen_rd.py helpers)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for el in root.iter():
            if ln(el) == kind:
                ty = [c for c in el if ln(c) == 'Type']
                if ty and ty[0].text and ty[0].text.strip() not in out:
                    out[ty[0].text.strip()] = el
    return out


def strip_ns(el):
    for x in el.iter():
        if isinstance(x.tag, str) and '}' in x.tag:
            x.tag = x.tag.split('}', 1)[1]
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
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def X(s):
    return etree.fromstring(s.strip())


def unit_art_type(r):
    return 'ART_DEF_UNIT_HZ_' + r['t'][len('UNIT_HZ_'):]


def build_unit(r, live):
    u = strip_ns(copy.deepcopy(live[r['src']]))
    t = r['t']
    c = unit_cost(r['tech'])
    put(u, 'Type', t)
    put(u, 'Description', 'TXT_KEY_%s' % t)
    put(u, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t)
    put(u, 'Help', 'TXT_KEY_%s_HELP' % t, after='Civilopedia')
    put(u, 'PrereqTech', r['tech'])
    put(u, 'iCost', c)
    put(u, 'UnitUpgrades', X('<UnitUpgrades>%s</UnitUpgrades>' % ''.join('<UnitType>%s</UnitType>' % x for x in r['upg'])))
    for tag, v in r['edits']:
        if tag == 'amounts':
            amts = [x for x in child(u, 'PropertyManipulators').iter() if ln(x) == 'iAmountPerTurn']
            assert len(amts) == len(v), amts
            for x, n in zip(amts, v):
                x.text = str(n)
        elif tag == 'hurry':
            consts = [x for x in child(u, 'Actions').iter() if ln(x) == 'Constant']
            assert len(consts) == 1, consts
            consts[0].text = str(int(round(c * v / 5.0)) * 5)
        elif tag == 'PrereqOrBuildings':
            put(u, tag, X('<PrereqOrBuildings>%s</PrereqOrBuildings>' % ''.join(
                '<BuildingType>%s</BuildingType>' % b for b in v)))
        else:
            assert child(u, tag) is not None, (r['t'], tag)
            put(u, tag, t if v == 'TYPE' else v)
    for x in child(u, 'UnitMeshGroups').iter():
        if ln(x) == 'EarlyArtDefineTag':
            x.text = unit_art_type(r)
    return u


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
    return sorted(PLAN_RB, key=lambda x: (PLAN_RB[x]['x'], list(TECHS).index(x) if x in TECHS else 99))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_RB[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        out += [('TXT_KEY_' + r['t'], r['name']), ('TXT_KEY_%s_PEDIA' % r['t'], r['pedia']),
                ('TXT_KEY_%s_HELP' % r['t'], r['help'])]
    return out


def main():
    missing = [t for t in PLAN_RB if t not in TECHS] + [t for t in TECHS if t not in PLAN_RB]
    if missing:
        sys.exit('techs not matching the plan (%s): %s - move the content of a dropped technology to its neighbour, '
                 'give a placed spare texts and a building' % (PLAN_SOURCE, missing))
    if USE_TRADITION and not TRADITION_KNOWN:
        print('TRADITION PENDING: PROMOTION_HZ_TRADITION_%s is not defined yet (batch NA); the capstone carries no '
              'FreePromoTypes block until it is - re-run this generator after NA is staged' % THREAD)
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, PLAN_RB[t]['cost_col'],
                                                                                    PLAN_RB[t]['era']))
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'WW', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RB (round 11 "Grandeur", thread "the Bazaar"): shops and consumption - '
           '%d ordinary buildings (%d of them for orbital cities), %d World Wonders, %d National Wonder. Generated by '
           'HorizonsDev/staging/RB/_work/gen_rb.py -->' % (n['REG'], sum(1 for e in SPEC if is_space(e)), n['WW'], n['NW']),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RB, 'Modules', 'Horizons', 'Horizons_RB_CIV4BuildingInfos.xml'), '\n'.join(xml))

    live_units, live_arts = load_live('UnitInfo'), load_live('UnitArtInfo')
    built = [(r, build_unit(r, live_units)) for r in UNITS]
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RB (round 11, the Bazaar): two units of the market. Each is a clone of a '
           'live unit with a short list of edits; generated by HorizonsDev/staging/RB/_work/gen_rb.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r, u in built:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(u, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RB, 'Modules', 'Horizons', 'Horizons_RB_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch RB: unit art defines. Every model, animation and shadow is an existing one; only '
           'Type and Button are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r, u in built:
        a = strip_ns(copy.deepcopy(live_arts[r['art_src']]))
        put(a, 'Type', unit_art_type(r))
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower())
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RB, 'Modules', 'Horizons', 'Horizons_RB_CIV4ArtDefines_Unit.xml'), '\n'.join(out))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RB_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RB, 'techs_RB.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_RB[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'] + ' (unit)',
                              r['brief'] + ' Unit button, readable at 64 pixels; no text.')))
    write(os.path.join(RB, 'art_RB.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RB, 'rehome_RB.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RB, 'gp_names_RB.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RB, 'hints_RB.json'), json.dumps(HINTS, indent=2) + '\n')

    print('plan source: %s; written: %d buildings (%s), %d units, %d text entries, %d art rows, %d re-homes, %d great-'
          'people names, %d hints; USE_TRADITION=%s (promotion known: %s)'
          % (PLAN_SOURCE, len(SPEC), ', '.join('%s %d' % kv for kv in sorted(n.items())), len(UNITS), len(text_entries()),
             len(art) - 1, len(REHOME), len(GP), len(HINTS), USE_TRADITION, TRADITION_KNOWN))
    for e in SPEC:
        print('  %-3s %-36s %-30s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))
    for r in UNITS:
        print('  UNI %-36s %-30s %6d  clone of %s' % (r['t'], r['tech'], unit_cost(r['tech']), r['src']))


if __name__ == '__main__':
    main()
