# -*- coding: ascii -*-
"""Generator for Horizons batch TP (round 7 "Tapestry"), the thread "the Purse": money and trade.

    python gen_tp.py

ONE table (TECHS + SPEC below, with every name, number, text and art brief) -> techs_TP.tsv, the building XML,
the game text XML (technologies and buildings), art_TP.tsv, rehome_TP.tsv, gp_names_TP.tsv, hints_TP.json.
Edit here, then re-run; do not hand-edit the generated files. Costs come from the mod's cost table
(survey\\house_cost_rule.txt) at the technology's cost_col of content\\r7\\TECH_PLAN_R7.tsv.
"""
import csv, io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TP))
R7 = os.path.join(HZ, 'content', 'r7')
B = 'TP'


def read_tsv(path):
    with io.open(path, encoding='utf-8') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = rows[0]
    return [dict(zip(head, r)) for r in rows[1:] if r]


PLAN = dict((r['type'], r) for r in read_tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')))
COST = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 6 and p[0].isdigit():
        COST[int(p[0])] = (int(p[2]), int(p[3]), int(p[5]))      # regular, National Wonder, World Wonder
COST_COLS = dict((r['type'], int(r['cost_col'])) for r in read_tsv(os.path.join(R7, 'cost_columns.tsv'))
                 if r.get('cost_col', '').isdigit())


def cost_col(tech):
    return int(PLAN[tech]['cost_col']) if tech in PLAN else COST_COLS[tech]


def cost(tech, kind, extra=()):
    """House rule: the most advanced technology needed (PrereqTech and any TechTypes AND tech) sets the column."""
    col = max([cost_col(tech)] + [cost_col(t) for t in extra])
    return COST[col][{'ORD': 0, 'NW': 1, 'WW': 2}[kind]]


def extra_techs(e):
    return [t for tag, v in e['gates'] if tag == 'TechTypes' for _, t in v[1]]


# ====================================================================== the technologies
# type, advisor, flavors, effects, quote_source, pedia, quote, strategy, icon brief
TECHS = []


def T(**k):
    TECHS.append(k)


T(type='TECH_HZ_CARAVAN_TRADE', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:8;FLAVOR_GROWTH:3;FLAVOR_PRODUCTION:2',
  effects='iTradeRoutes:1',
  quote_source='The Bible, Genesis 37:25, King James Version (1611)',
  pedia="Long before roads were paved, goods crossed deserts and steppes on the backs of animals travelling together "
        "for safety: the caravan. Around 1900 BC donkey caravans carried tin and woollen cloth from Assur to the "
        "Assyrian merchants' quarter at Kanesh in Anatolia, and the merchants' letters survive by the thousand. Once the "
        "dromedary was tamed in Arabia, late in the second millennium BC, caravans could cross true desert, and the "
        "Incense Route carried frankincense and myrrh from South Arabia to Gaza and the Mediterranean and made the "
        "Nabataeans of Petra rich. In the Andes trains of llamas did the same work. A caravan needed more than animals: "
        "wells and halting places a day's march apart, guides who knew the way, guards, tolls agreed with every tribe and "
        "city on the road, and walled inns where people and beasts could rest. The Persian kings kept stations along "
        "their Royal Road, and later rulers built caravanserais from Anatolia to India. Caravan trade grew out of trade, "
        "the taming of camels and the salt routes; it opened the long-distance spice trade, and it fed the raiders who "
        "lived by plundering it.",
  quote='"Behold, a company of Ishmeelites came from Gilead with their camels bearing spicery and balm and myrrh, '
        'going to carry it down to Egypt." - Genesis 37:25',
  strategy="Every city gains a trade route. Opens the Caravanserai, which needs a pack animal, and the great caravanserai "
           "of Sultan Han; on the way to the Spice Trade.",
  icon="A single loaded camel seen from the side, walking left, with two bulging striped saddle bags and a small bell "
       "under its neck. Sand gold and dark brown on a deep blue night sky with one bright star.")

T(type='TECH_HZ_BILLS_OF_EXCHANGE', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:9;FLAVOR_SCIENCE:2;FLAVOR_GROWTH:2',
  effects='iGlobalForeignTradeModifier:5',
  quote_source='Montesquieu, The Spirit of the Laws (1748), Book 21 chapter 20, tr. Thomas Nugent (1750)',
  pedia="A bill of exchange is a written order in which one person tells another, in a distant city, to pay a sum to a "
        "third. It lets money travel without coin. Merchants of the Islamic world used such paper by the tenth century: "
        "the suftaja, a letter of credit payable in another town, and the hawala, a transfer through a network of agents "
        "who trusted one another. The geographer Ibn Hawqal saw at Awdaghust, south of the Sahara, a "
        "written bill of debt for 42,000 dinars between two merchants of Sijilmasa, one living there. In Italy the bill took its classic form in the "
        "thirteenth and fourteenth centuries, when the merchants of Genoa, Florence and Siena stopped travelling to the "
        "fairs of Champagne themselves and sent paper instead. A bill paid in another city and another currency carried "
        "an exchange rate and, hidden inside it, a charge for time, which let bankers lend at a profit while the Church "
        "condemned usury. Endorsed from hand to hand, bills circulated like money. A paper instrument born of "
        "usury and long-distance trade, the bill of exchange led straight to banking: the great Italian houses were "
        "networks of correspondents paying each other's bills.",
  quote='"The richest merchant having none but invisible effects, which he could convey imperceptibly wherever he '
        'pleased." - Montesquieu, The Spirit of the Laws',
  strategy="Trade with foreign cities pays a little more, and the Money Changer, the Hawala Office and the Medici Bank "
           "open; leads to Banking.",
  icon="A folded sheet of old paper with a red wax seal and a few lines of brown handwriting, a goose quill lying "
       "across it. Cream, brown ink and sealing-wax red on a dark green ground.")

T(type='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING', advisor='ADVISOR_ECONOMY',
  flavors='FLAVOR_GOLD:8;FLAVOR_SCIENCE:3;FLAVOR_PRODUCTION:2', effects='',
  quote_source="Goethe, Wilhelm Meister's Apprenticeship (1795-96), Book 1 chapter 10, tr. Thomas Carlyle (1824)",
  pedia="In double-entry bookkeeping every transaction is written twice, once as a debit in one account and once as a "
        "credit in another, so that the two sides of the books must always balance and an error betrays itself. The "
        "method grew up among Italian merchants in the thirteenth and fourteenth centuries; among the earliest books "
        "to show it whole are a Florentine firm's ledger of 1299-1300 and the accounts of the stewards of the commune "
        "of Genoa for 1340. In 1494 the "
        "Franciscan friar and mathematician Luca Pacioli put a treatise on bookkeeping in the Venetian manner into his "
        "Summa de arithmetica, printed at Venice, and the book carried the method across Europe: memorandum, journal "
        "and ledger, the trial balance and the closing of the books. With it a merchant could know at any moment what "
        "he owned and what he owed, and partners could run branches far away through the accounts their agents sent "
        "home. Historians still argue how much the method made capitalism and how much capitalism made the method. It "
        "came with banking and the Renaissance, and it led to the chartered company and the corporation, whose owners "
        "would never see the goods they owned.",
  quote='"It is among the finest inventions of the human mind: every prudent master of a house should introduce it '
        'into his economy." - Goethe, Wilhelm Meister\'s Apprenticeship',
  strategy="Opens the Counting House, the Palazzo San Giorgio and the Royal Exchange, the crown of the Purse; on the "
           "way to the Corporation.",
  icon="An open ledger book seen from above, two columns of figures on facing pages joined by a gold balance line, a "
       "small pair of scales above it. Cream pages, black and red ink, gold, on dark blue.")

T(type='TECH_HZ_CENTRAL_BANKING', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:10;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:2',
  effects='',
  quote_source='Walter Bagehot, Lombard Street: A Description of the Money Market (1873), chapter 1',
  pedia="A central bank is the bank of the state and of the other banks: it keeps the government's accounts, issues the "
        "nation's notes and, in a panic, lends when nobody else will. The idea grew in steps. The Bank of Amsterdam, "
        "founded in 1609, gave merchants a sound money of account. Sweden's Riksbank, set up in 1668 after the failure "
        "of Stockholms Banco, which had issued Europe's first banknotes, is the oldest central bank still working. The "
        "Bank of England began in 1694 as a private company that lent 1.2 million pounds to King William III for his "
        "war with France, and over the next century and a half it became the keeper of Britain's gold reserve; the Bank "
        "Charter Act of 1844 began to make it the only issuer of notes in England and Wales. In 1873 Walter Bagehot, in "
        "Lombard Street, set down the rule for a crisis: lend freely, at a high rate, against good security. Central "
        "banking followed the stock exchange, gave governments steady and cheaper credit, and made money itself a "
        "matter of policy, the ground on which economics grew.",
  quote='"Money will not manage itself, and Lombard street has a great deal of money to manage." - Walter Bagehot, '
        'Lombard Street',
  strategy="Opens the Clearing House and the Bank of England, which makes every bank in your empire pay more; leads to "
           "Economics.",
  icon="A massive classical bank facade with six columns and a triangular pediment, a stack of gold bars in front of "
       "its steps. Pale stone, gold and deep crimson on a navy ground.")

T(type='TECH_HZ_ADVERTISING', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:7;FLAVOR_CULTURE:3;FLAVOR_ESPIONAGE:2',
  effects='',
  quote_source='Samuel Johnson, The Idler No. 40, 20 January 1759',
  pedia="People have always cried their wares, painted shop signs and posted notices, but advertising as an industry "
        "belongs to the age of the steam press. Cheap newspapers lived on it: in 1833 the New York Sun sold for a "
        "penny and paid its way with advertisements, and soon editors were selling news to readers so that they could "
        "sell readers to advertisers. Manufacturers who had sold anonymous goods in bulk began to sell named, packaged "
        "products under a trade mark, and the law followed: France passed a trade mark law in 1857, and the British "
        "register opened on the first day of 1876. Volney Palmer, who began buying newspaper space for clients in "
        "Philadelphia in the early 1840s, is often called the first American advertising agent. Lithography covered the "
        "walls of Paris with the colour posters of Jules Cheret, and electricity soon lit the signs above Piccadilly "
        "Circus. Advertising grew out of journalism, and its money helped pay for the telegraph wires that carried the "
        "news; it led in time to mass media, consumerism and propaganda, all of them in the business of changing minds.",
  quote='"Promise, large promise, is the soul of an advertisement." - Samuel Johnson, The Idler',
  strategy="Opens the Trade Mark Registry and Display Windows, and the lights of Piccadilly once Electricity is known; "
           "leads to the Telegraph.",
  icon="A tall round advertising column with a domed cap, covered in bright overlapping posters in red, yellow and "
       "blue, no readable text. Strong colours on a dark evening-blue ground.")

T(type='TECH_HZ_DISTRIBUTED_LEDGERS', advisor='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:8;FLAVOR_SCIENCE:3;FLAVOR_ESPIONAGE:2',
  effects='',
  quote_source='Russian proverb "Doveryai, no proveryai" (trust, but verify)',
  pedia="A distributed ledger is a record of who owns what that is kept not by one bank or registry but by many "
        "computers at once, which agree among themselves which entries are valid. Its parts are older than the name: "
        "public-key signatures from the 1970s, and a 1991 paper by two researchers that chained documents together with "
        "cryptographic hashes, so that nobody could quietly change the past. In 2008 a paper published under the name "
        "Satoshi Nakamoto described Bitcoin, a currency whose ledger, the blockchain, is extended block by block by "
        "anyone willing to spend computing power on it; its first block was made on 3 January 2009. Later systems added "
        "smart contracts, small programs that move value by themselves when their conditions are met. Ledgers of this "
        "kind have been tried for payments, land registries, supply chains and the settlement of securities; they have "
        "also served fraud, wild speculation and an enormous appetite for electricity. Built on public-key cryptography "
        "and the derivatives markets' hunger for new instruments, distributed ledgers became one of the foundations of "
        "the megacorporations that followed.",
  quote='"Trust, but verify." - Russian proverb',
  strategy="Opens the Provenance Ledger, which traces goods along every trade route and keeps fraud out of the city; "
           "on the way to Megacorporations.",
  icon="A chain of three square blocks linked by short bars, each block with a tiny keyhole, glowing cyan lines "
       "between them. Cyan and white on a dark slate ground.")


# ====================================================================== buildings and wonders
EARTH = ['MAPCATEGORY_EARTH']


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def bonus_or(items):                          # PrereqBonuses: an OR list, CONTINUOUS requirement
    return ('raw', [('Bonus', b) for b in items])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def specs(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def bonus_commerce100(pairs):                 # flat commerce in hundredths per bonus the city has
    return ('raw', [('BonusCommercePercentChange', [('BonusType', b), ('CommercePercents', ('list', 'iCommercePercent', trim(c)))])
                    for b, c in pairs])


def techs(items):
    return ('raw', [('PrereqTech', t) for t in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture(n):                               # culture that doubles after 1000 years, as core Earth wonders do
    return [('CommerceChanges', commerce(0, 0, n)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))]


PACK_ANIMALS = ['BONUS_CAMEL', 'BONUS_DONKEY', 'BONUS_HORSE', 'BONUS_LLAMA']
MARKETS = ['BUILDING_MARKET', 'BUILDING_SUPERMARKET', 'BUILDING_HYPERMARKET']
OFFICES = ['BUILDING_TRADING_POST', 'BUILDING_SHOPPING_DISTRICT', 'BUILDING_MODERN_OFFICES']
BRAND_GOODS = ['BONUS_ALCOHOL', 'BONUS_CLOTHING', 'BONUS_PERFUME', 'BONUS_SOAP', 'BONUS_TOBACCO']

# key = Type without BUILDING_; kind ORD / NW / WW; sizes = iCost Size/Count/Materials/Complexity ratings;
# gates / eff = ordered (tag, value) lists; gp = (great person unit, points) or None; props = property sources.
SPEC = []


def W(**k):
    SPEC.append(k)


# ---------------------------------------------------------------- Caravan Trade (Ancient, cost column 25)
W(key='HZ_CARAVANSERAI', kind='ORD', name='Caravanserai', tech='TECH_HZ_CARAVAN_TRADE', adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 1), obsolete='TECH_RAILROAD',
  gates=[('PrereqBonuses', bonus_or(PACK_ANIMALS))],
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10)],
  gp=None, props=[('CRIME', -2)], flav=[('GOLD', 6), ('GROWTH', 2)],
  pedia="A caravanserai, from the Persian words for caravan and for an enclosed house, was an inn for merchants and "
        "their animals on the long overland roads. Its plan was much the same from Anatolia to India: a high blank wall "
        "with one great gate that was shut at night, a courtyard with a well, stalls and storerooms, and plain rooms "
        "for the travellers around it or above it. Rulers and pious donors built them about a day's march apart, "
        "because safe stages made trade possible and trade could be taxed. Herodotus describes the royal stations "
        "along the Persian road from Sardis to Susa, a journey of about ninety days; under the Seljuks, the Safavids "
        "and the Mughals hundreds more were built. Many still stand, some of them as hotels.",
  strategy="Caravans rest safely behind its walls, so trade routes from this city pay more and crime falls. The city "
           "needs a camel, donkey, horse or llama; the railway makes it obsolete.",
  icon="A square fortified inn of tan mud brick with one tall arched gateway, a camel resting beside the gate. Tan, "
       "terracotta and sky blue; the big arched gate is the recognisable feature.")

W(key='HZ_SULTAN_HAN', kind='WW', name='Sultan Han', tech='TECH_HZ_CARAVAN_TRADE', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 1), obsolete='TECH_RAILROAD',
  gates=[('iPrereqPopulation', 3), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CARAVANSERAI']))],
  eff=culture(2) + [('iTradeRoutes', 1), ('iTradeRouteModifier', 25),
                    ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 1)]))],
  gp=('UNIT_MERCHANT', 1), props=[('TOURISM', 3)], flav=[('GOLD', 8), ('CULTURE', 2)], nuke=True,
  pedia="Sultan Han stands beside the old road from Konya to Aksaray in central Anatolia and is one of the largest "
        "caravanserais the Seljuk Turks ever built. Sultan Alaeddin Kayqubad I had it raised in 1229, when the Seljuk "
        "state in Anatolia was at its height and the sultans built a chain of such inns to bring the trade between "
        "Persia, the Black Sea and the Mediterranean onto their roads. After a fire it was restored and enlarged in "
        "1278. Behind a towering gateway of carved stone lies an open courtyard ringed by arcades and rooms, with a "
        "small mosque standing on arches in its centre; beyond it a great vaulted hall, built like the nave and aisles "
        "of a church, sheltered the caravans in winter. Caravanserais of this kind were run by pious foundations that "
        "gave travellers food and a place to sleep.",
  strategy="The greatest of the Seljuk inns gives this city an extra trade route, makes its routes far more valuable "
           "and adds a merchant. It needs a Caravanserai and becomes obsolete with the Railroad.",
  icon="A huge carved stone gateway, taller than the walls beside it, with a pointed arch framed by bands of intricate "
       "geometric carving. Warm honey-coloured stone on a pale sky.",
  splash="Central Anatolia in the thirteenth century, late afternoon: the long blank stone walls of a vast fortified "
         "caravanserai on a dry golden plain, with buttress towers along its sides. In the middle of the front wall "
         "rises a towering gateway of honey-coloured stone, its pointed arch framed by deep bands of geometric and "
         "stalactite carving. A camel caravan with bales, merchants in turbans and kaftans and a few armed guards files "
         "in through the gate; through it one glimpses a courtyard with a small mosque on arches. Snow-capped volcanic "
         "mountains on the horizon.",
  notes="Honey stone, dusty gold plain, blue sky; the carved gateway is what makes it Sultan Han.")

# ---------------------------------------------------------------- Bills of Exchange (Medieval, cost column 47)
W(key='HZ_MONEY_CHANGER', kind='ORD', name='Money Changer', tech='TECH_HZ_BILLS_OF_EXCHANGE', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(MARKETS))],
  eff=[('CommerceChanges', commerce(2)), ('iForeignTradeRouteModifier', 10),
       ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 1)]))],
  gp=None, props=[], flav=[('GOLD', 7)],
  pedia="Where the coins of many princes met, somebody had to know what each one was worth. At the markets and fairs "
        "of medieval Europe the money changers sat behind a bench or table covered with a cloth, with scales and a "
        "touchstone to test the metal; the Italian word for that bench, banco, gave the world the word bank. They "
        "weighed and exchanged coins, kept deposits for merchants and moved sums from one client's account to another "
        "in their books, which is the beginning of bank money. In Florence they formed the Arte del Cambio, one of the "
        "city's seven major guilds, and in 1401 Barcelona founded a public exchange bank, the Taula de Canvi. The "
        "changers also sold bills of exchange payable abroad, and so became the first international bankers.",
  strategy="Changing foreign coin makes trade with other civilizations pay more, and the bench seats a merchant. The "
           "city needs a market.",
  icon="A small wooden bench covered with a green cloth, a balance scale and little stacks of gold, silver and copper "
       "coins on it. Warm wood, green cloth and three metal colours.")

W(key='HZ_HAWALA_OFFICE', kind='ORD', name='Hawala Office', tech='TECH_HZ_BILLS_OF_EXCHANGE', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_HZ_CARAVANSERAI', 'BUILDING_HZ_MONEY_CHANGER']))],
  eff=[('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 5)],
  gp=None, props=[], flav=[('GOLD', 6)],
  pedia="Hawala, an Arabic word for transfer, is a way of sending money without moving it. A customer pays "
        "a sum to a broker, the hawaladar, in one town; the broker sends word to a partner in a distant town, who pays "
        "the same sum, less a small fee, to the person named. The two brokers settle between themselves later, with "
        "goods, with other transfers or on trust alone, for no paper passes between them. Islamic law treated it as the "
        "transfer of a debt, and together with the suftaja, a written letter of credit, and the Indian hundi it served "
        "merchants from the Mediterranean to India. Hawala still moves large sums from migrant workers to their families, above all to "
        "places where banks are few, which makes it a lifeline and, for governments, a worry.",
  strategy="Money sent home by word of mouth earns this city gold and makes its trade routes pay a little more. It "
           "needs a Caravanserai or a Money Changer.",
  icon="Two hands, one giving and one receiving a small folded note, above a low shop counter with a brass bell. "
       "Brass, warm brown and white on a deep teal ground.")

W(key='HZ_MEDICI_BANK', kind='WW', name='Medici Bank', tech='TECH_HZ_BILLS_OF_EXCHANGE', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('PrereqInCityBuildings', blist(['BUILDING_HZ_MONEY_CHANGER']))],
  eff=culture(3) + [('iForeignTradeRouteModifier', 50), ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 2)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 9), ('CULTURE', 3)], nuke=True,
  pedia="The Medici Bank was founded in Florence in 1397 by Giovanni di Bicci de' Medici and became, under his son "
        "Cosimo, the greatest bank in Europe. It was a partnership of partnerships: the Florentine house held the "
        "controlling share in branches at Rome, Venice, Geneva, Bruges, London, Avignon, Pisa and Milan, each managed "
        "by a junior partner who kept his own books. Its best customer was the papacy, whose revenues it collected and "
        "moved across Europe by bills of exchange, which also let it earn interest without openly breaking the "
        "Church's ban on usury. Medici profits paid for Brunelleschi and Donatello and bought the family the rule of "
        "Florence. Under Lorenzo the Magnificent careless managers and bad loans to princes, among them Edward IV of "
        "England, drained the branches one by one, and the bank fell with the Medici when they were driven from "
        "Florence in 1494.",
  strategy="Branches in every great city make trade with foreign civilizations pay far more, and the bank seats "
           "merchants and trains Great Merchants. It needs a Money Changer.",
  icon="A gold coin stamped with six balls arranged in a shield, the Medici arms, resting on a folded bill with a red "
       "seal. Gold, red and cream on deep blue.",
  splash="Florence in the fifteenth century: inside a vaulted banking hall with a long table covered in green cloth, "
         "a Florentine banker in a red cap and a dark red gown examines a letter of exchange while clerks write in "
         "large ledgers and count gold florins onto scales; a cardinal's agent in black waits with a sealed papal "
         "letter, and a Flemish merchant in a fur-trimmed coat stands by. Through a tall arched window the cathedral "
         "dome of Florence rises over the red roofs. A carved shield with six balls hangs above the table.",
  notes="Rich reds, gold, green cloth, Tuscan light; dignified, no readable text.")

# ---------------------------------------------------------------- Double-Entry Bookkeeping (Renaissance, cost column 51)
W(key='HZ_COUNTING_HOUSE', kind='ORD', name='Counting House', tech='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonus_or(['BONUS_PAPER'])), ('PrereqOrBuildings', blist(OFFICES))],
  eff=[('CommerceChanges', commerce(2)), ('iMaintenanceModifier', -5)],
  gp=None, props=[('CRIME', -3)], flav=[('GOLD', 7), ('GROWTH', 2)],
  pedia="The counting house was the office of a merchant firm: a room above or behind the warehouse, with high desks, "
        "iron-bound chests and shelves of books, where clerks copied letters, reckoned exchanges and kept the "
        "accounts. From the fourteenth century Italian firms kept those accounts more and more in the new double-entry "
        "form. The house of Francesco Datini of Prato, who died in 1410, left some 500 account books and about "
        "150,000 letters and papers, and with them the daily work of such an office. The "
        "counting houses of Antwerp, Amsterdam and London followed the same pattern for centuries. Boys learned the "
        "trade there by copying letters and entries; a careful clerk could rise to partner, and a careless one could "
        "ruin the firm with a single unbalanced page.",
  strategy="Books that balance mean less waste and less theft: upkeep falls, crime falls and the city earns some "
           "gold. It needs paper and a trading post or offices.",
  icon="A tall clerk's writing desk with a sloping top, an open ledger and an inkwell with a quill, a small iron "
       "strongbox beneath. Dark wood, cream paper and iron grey on a warm ochre ground.")

W(key='HZ_PALAZZO_SAN_GIORGIO', kind='WW', name='Palazzo San Giorgio', tech='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING',
  adv='ADVISOR_ECONOMY', sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 5), ('bWater', 1), ('PrereqInCityBuildings', blist(['BUILDING_HZ_COUNTING_HOUSE']))],
  eff=culture(3) + [('iGlobalMaintenanceModifier', -10)],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 8), ('CULTURE', 2)], nuke=True,
  pedia="The Palazzo San Giorgio stands on the old harbour of Genoa. It was built around 1260 for Guglielmo "
        "Boccanegra, the city's captain of the people, as the seat of its government. From "
        "1451 it was the home of the Casa di San Giorgio, founded in 1407, a corporation of the republic's creditors that took over "
        "the public debt together with the taxes pledged to pay it, ran a public bank, and in time governed Corsica and "
        "Genoa's colonies on the Black Sea. Niccolo Machiavelli thought it better governed than the republic itself, "
        "a state within the state. Genoa had long kept careful books: the accounts of the commune's stewards, the "
        "massari, for 1340 are among the earliest to show double entry complete. Restored, the palace "
        "now houses the authority of the port.",
  strategy="The public bank that kept a republic's books cuts upkeep by a tenth in every one of your cities. It must be "
           "built on the coast, in a city with a Counting House.",
  icon="A Genoese harbour palace with a painted facade, arched ground-floor arcade and battlements, seen from the "
       "water. Brick red, painted ochre and sea blue.",
  splash="The harbour of Genoa around 1500: the Palazzo San Giorgio rises at the water's edge, its older brick half "
         "with an arcade and battlements, its harbour front painted with frescoed figures. Galleys and round merchant "
         "ships lie at the quay; porters carry bales and barrels; officials in black robes with ledgers under their "
         "arms climb the steps of the palace while a merchant pays duty at a table under the arcade. The steep city "
         "with its towers climbs the hills behind.",
  notes="Brick red, ochre fresco colours, Mediterranean blue; bustling and bright.")

W(key='HZ_ROYAL_EXCHANGE', kind='NW', name='The Royal Exchange', tech='TECH_HZ_DOUBLE_ENTRY_BOOKKEEPING',
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 2),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_COUNTING_HOUSE', 3), ('BUILDING_HZ_MONEY_CHANGER', 3)])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_COUNTING_HOUSE']))],
  eff=[('CommerceChanges', commerce(3)), ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 2)])),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CARAVANSERAI', (1,)), ('BUILDING_HZ_MONEY_CHANGER', (1,)),
                                              ('BUILDING_HZ_HAWALA_OFFICE', (1,)), ('BUILDING_HZ_COUNTING_HOUSE', (1,)),
                                              ('BUILDING_HZ_CLEARING_HOUSE', (1,)),
                                              ('BUILDING_HZ_TRADE_MARK_REGISTRY', (1,)),
                                              ('BUILDING_HZ_PROVENANCE_LEDGER', (1,))]))],
  gp=('UNIT_MERCHANT', 2), props=[], flav=[('GOLD', 9)], nuke=False,
  pedia="Sir Thomas Gresham, merchant and royal agent in Antwerp, had seen how that city's bourse brought merchants "
        "together under one roof, and he offered London the same. The City gave a site between Cornhill and "
        "Threadneedle Street and Gresham paid for the building, a courtyard ringed by arcades with shops above, on the "
        "Flemish model. On 23 January 1571 Queen Elizabeth I opened it and gave it the name of the Royal "
        "Exchange. Merchants of every nation met there daily to trade, settle bills and hear the "
        "news; the stockbrokers, too unruly for it, moved to the coffeehouses of Exchange Alley. The Exchange burned "
        "in the Great Fire of 1666 and again in 1838, and the present building by William Tite opened in 1844. Lloyd's, "
        "the insurance market, had its rooms there for about a century and a half.",
  strategy="The meeting place of the City makes every building of the Purse in your empire pay more gold and seats "
           "merchants. It needs Counting Houses and Money Changers across your empire.",
  icon="A classical temple front with eight tall columns and a carved pediment above broad steps, a gilded "
       "grasshopper weathervane on the roof. Pale stone and gold on a slate-blue ground.",
  splash="London in 1571: the inner courtyard of the first Royal Exchange, ringed by an arcade of columns with a "
         "gallery of small shops above and a tall bell tower topped by a gilded grasshopper. Merchants in Tudor dress "
         "from many nations, English, Flemish, Italian, Hanseatic, stand in groups bargaining and reading letters, "
         "while Queen Elizabeth I in a white and gold gown, with courtiers and heralds, enters under the arch to "
         "proclaim the building Royal.",
  notes="Tudor black, white and gold, pale stone, grey London sky; ceremonial and busy. National Wonder.")

# ---------------------------------------------------------------- Central Banking (Renaissance, cost column 55)
W(key='HZ_CLEARING_HOUSE', kind='ORD', name='Clearing House', tech='TECH_HZ_CENTRAL_BANKING', adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_BANK']))],
  eff=[('CommerceChanges', commerce(5)), ('CommerceModifiers', commerce(1))],
  gp=None, props=[('CRIME', -2)], flav=[('GOLD', 8)],
  pedia="When every bank in a city holds cheques and bills drawn on every other, settling them one by one means clerks "
        "hurrying through the streets all day with bags of coin. In London, around 1770, the bank clerks began to "
        "meet in a tavern room to swap their paper and pay only the differences, and the Bankers' Clearing House of Lombard "
        "Street grew out of it; New York followed in 1853, and most commercial cities after. A clearing house turns "
        "thousands of payments into a few balances settled at the end of the day, in time through accounts at the "
        "central bank. It saves coin, time and risk, and in panics the clearing houses have stood together behind "
        "their members and issued their own certificates in place of scarce cash.",
  strategy="Settling the banks' paper in one room makes this city richer. It needs a Bank.",
  icon="Two bundles of cheques crossing each other in an X over a small set of balance scales. Cream paper, dark "
       "green and gold on a pale grey ground.")

W(key='HZ_BANK_OF_ENGLAND', kind='WW', name='Bank of England', tech='TECH_HZ_CENTRAL_BANKING', adv='ADVISOR_ECONOMY',
  sizes=(3, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('PrereqAmountBuildings', amount([('BUILDING_BANK', 3)])),
         ('PrereqInCityBuildings', blist(['BUILDING_BANK']))],
  eff=culture(2) + [('GlobalBuildingExtraCommerces', gbec([('BUILDING_BANK', (2,)), ('BUILDING_HZ_CLEARING_HOUSE', (2,))])),
                    ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 2)]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 3)], flav=[('GOLD', 10)], nuke=True,
  pedia="The Bank of England was founded in 1694, when a group of London merchants lent King William III 1.2 million "
        "pounds for his war with France and in return were made a corporation with the right to act as a bank. A "
        "Scot, William Paterson, proposed it, and Charles Montagu carried it through Parliament. The Bank issued notes, "
        "kept the government's accounts and managed its debt, which let Britain borrow more cheaply than its rivals "
        "through a century of wars. It moved to Threadneedle Street in 1734, and a cartoon by James Gillray in 1797, "
        "the year the Bank stopped paying gold for its notes, made it the Old Lady of Threadneedle Street. From the "
        "crises of the nineteenth century it learned to act as lender of last resort. It was nationalised in 1946 and "
        "given the setting of interest rates in 1997.",
  strategy="The bankers' bank makes every Bank and Clearing House in your empire pay more gold and trains Great "
           "Merchants. It needs several Banks in your empire and one in the city.",
  icon="A windowless classical stone wall with a corner rotunda of columns, a small gold sovereign coin in front. "
       "Pale Portland stone, gold, dark blue.",
  splash="Threadneedle Street in the City of London around 1830: the long windowless stone wall of the Bank of England "
         "with its rounded columned corner, under a pale sky. Before it a black coach, clerks in top hats carrying "
         "ledgers and a messenger with a strapped bag of gold hurry by; in a lower corner a stout old lady in a dress "
         "of banknotes sits on a strongbox, as in the old cartoon. Smoke from chimneys, St Paul's dome far off.",
  notes="Pale stone, black, gold, soft London light; solid and a little humorous.")

# ---------------------------------------------------------------- Advertising (Industrial, cost column 64)
W(key='HZ_TRADE_MARK_REGISTRY', kind='ORD', name='Trade Mark Registry', tech='TECH_HZ_ADVERTISING',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(['BUILDING_OFFICIUM', 'BUILDING_MODERN_OFFICES']))],
  eff=[('BonusCommercePercentChanges', bonus_commerce100([(b, (100,)) for b in BRAND_GOODS]))],
  gp=None, props=[('CRIME', -4)], flav=[('GOLD', 7)],
  pedia="A trade mark promises that a product comes from a particular maker, which matters most when buyer and maker "
        "never meet. Marks are old: potters stamped their jars and guilds required marks on cloth and silver. But a "
        "registered mark, protected by law, came with mass production and advertising. France passed a trade mark law "
        "in 1857, and Britain's Trade Marks Registration Act of 1875 opened a register in London; the first mark "
        "entered, on 1 January 1876, was the red triangle of a Burton brewer's pale ale, which can be seen on the "
        "bottles in Manet's painting A Bar at the Folies-Bergere. Registration let a maker take counterfeiters to "
        "court and gave a name a value of its own, which advertising could then build up.",
  strategy="Branded goods sell for more: every kind of drink, clothing, perfume, soap or tobacco this city can obtain "
           "earns gold, and counterfeiting crime falls. It needs offices.",
  icon="A large red triangle stamped on a cream label, with a small round official seal beside it. Bright red, cream "
       "and black on a dark green ground.")

W(key='HZ_DISPLAY_WINDOWS', kind='ORD', name='Display Windows', tech='TECH_HZ_ADVERTISING', adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=[('Bonus', 'BONUS_GLASSWARE'), ('PrereqOrBuildings', blist(MARKETS))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2)), ('CommerceModifiers', commerce(1))],
  gp=None, props=[], flav=[('GOLD', 5), ('GROWTH', 3)],
  pedia="Shops once showed their goods through small panes of glass or on open counters. In the nineteenth century "
        "larger and cheaper sheets of plate glass changed the street: after Britain abolished its excise duty on glass "
        "in 1845 shopkeepers filled whole fronts with it, and gas and then electric light made the windows glow after "
        "dark. Window dressing became a craft and a trade. In 1897 L. Frank Baum, three years before he wrote The "
        "Wonderful Wizard of Oz, founded a magazine for window dressers, and department stores in Paris, London and "
        "New York competed with ever more theatrical displays, above all at Christmas. Window shopping, looking without "
        "buying, entered the language: the window was an advertisement that the passer-by did not even have to read.",
  strategy="Lit windows full of goods make people a little happier and the city's merchants richer. It needs glassware "
           "and a market.",
  icon="A shop window seen from the street, lit warm yellow from inside, with a hat, a dress and a pyramid of boxes on "
       "display under a striped awning. Warm yellow light, red and white awning, dark blue night.")

W(key='HZ_PICCADILLY_LIGHTS', kind='WW', name='Piccadilly Lights', tech='TECH_HZ_ADVERTISING', adv='ADVISOR_CULTURE',
  sizes=(2, 0, 1, 2),
  gates=[('TechTypes', techs(['TECH_ELECTRICITY'])), ('iPrereqPopulation', 10),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_DISPLAY_WINDOWS']))],
  eff=culture(6) + [('iHappiness', 2), ('SpecialistCounts', specs([('SPECIALIST_ARTIST', 1), ('SPECIALIST_MERCHANT', 1)]))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 8)], flav=[('CULTURE', 6), ('GOLD', 4)], nuke=True,
  pedia="Piccadilly Circus, where six busy streets meet in the West End of London, has carried electric advertising "
        "since 1908, when the first illuminated sign, for a French mineral water, went up on the buildings around it. "
        "The lights became one of the sights of London, the glowing backdrop of countless photographs and films, and "
        "they have gone dark only on rare occasions, among them the deaths of Winston Churchill in 1965 and of Diana, "
        "Princess of Wales in 1997. Over the years incandescent bulbs gave way to neon and moving signs, then to video "
        "screens, until only one building still carried them; in 2017 they were joined into a single great curved "
        "screen. The lights stand for an idea that every city now takes for granted: the street itself "
        "as a medium.",
  strategy="A crossroads of light draws crowds and tourists, makes the city happier and trains Great Artists. It needs "
           "Electricity, a large city and Display Windows.",
  icon="A corner building covered in glowing coloured signs, red, yellow and electric blue, with a small statue on a "
       "fountain in front. Bright lights on a dark night.",
  splash="Piccadilly Circus on a rainy evening in the 1950s: the curved corner of a building is covered from street to "
         "roof in glowing neon and lightbulb advertisements in red, yellow, green and blue (shapes and colours only, "
         "no readable words), their colours reflected in the wet road. Red double-decker buses, black taxis and crowds "
         "with umbrellas swirl around the fountain with its winged archer statue; a flower seller stands by the steps.",
  notes="Neon colours on wet night streets; lively and romantic. No readable lettering or real brands.")

# ---------------------------------------------------------------- Distributed Ledgers (Information, cost column 90)
W(key='HZ_PROVENANCE_LEDGER', kind='ORD', name='Provenance Ledger', tech='TECH_HZ_DISTRIBUTED_LEDGERS',
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(5)), ('iTradeRouteModifier', 10)],
  gp=None, props=[('CRIME', -5)], flav=[('GOLD', 7)],
  pedia="A provenance ledger follows goods from their source to the shop. Each handover, from farm, mine or factory to "
        "shipper, warehouse and seller, is recorded as an entry that the parties sign and that nobody can later change "
        "unnoticed. Companies began to test distributed ledgers for this around 2016, tracing food, minerals, medicines "
        "and diamonds. The aim is old: hallmarks on silver and seals on bales did the same work. The new tool makes a "
        "recall faster, since a bad batch can be traced back to its farm or factory at once, and makes it harder to pass off "
        "counterfeit medicines or minerals from war zones. Its weakness is old too: a ledger is only as honest as its "
        "first entry, and a false label at the start stays false however securely it is stored.",
  strategy="Goods that can be traced are worth more: trade routes from this city pay more, the city earns gold and "
           "fraud falls. It needs power and computers.",
  icon="A shipping crate with a glowing cyan chain of linked blocks running from it to a small leaf and a gemstone. "
       "Wood brown, cyan and white on charcoal.")


# ====================================================================== re-home proposals (verdicts of tools\rehome_check.py)
REHOME = [
    ('BUILDING_CARAVAN_POST', 'building', 'TECH_TRADE', 'TECH_HZ_CARAVAN_TRADE',
     'A caravan post is the subject of Caravan Trade. rehome_check.py: SAFE-SAME, column 25 -> 25.5; ten caravan '
     'and merchant units that need the post in the city (Supply Caravan, Food Caravan ...) wait half a column more.'),
    ('BUILDING_CENTRAL_BANK', 'building', 'TECH_MERCANTILISM', 'TECH_HZ_CENTRAL_BANKING',
     'The Central Bank National Wonder is exactly the subject of Central Banking. rehome_check.py: SAFE-LATER, column '
     '54 -> 55.5, nothing stranded.'),
    ('BUILDING_ADVERTISING_AGENCY', 'building', 'TECH_PROPAGANDA', 'TECH_HZ_ADVERTISING',
     'An advertising agency is the subject of Advertising (the first agents worked in the 1840s). rehome_check.py: '
     'SAFE-EARLIER, column 72 -> 64.'),
    ('BUILDING_BLOCKCHAIN_AUTHENTICATION', 'building', 'TECH_DIRECT_MERCHANDISING', 'TECH_HZ_DISTRIBUTED_LEDGERS',
     'Blockchain authentication is a distributed ledger. rehome_check.py: SAFE-EARLIER, column 93 -> 90.5.'),
    ('BUILDING_BLOCKCHAIN_FINANCIAL_SERVICES', 'building', 'TECH_DIRECT_MERCHANDISING', 'TECH_HZ_DISTRIBUTED_LEDGERS',
     'Blockchain financial services are distributed-ledger finance. rehome_check.py: SAFE-EARLIER, column 93 -> 90.5 '
     '(it needs Blockchain Authentication in the city: move both together).'),
    ('BUILDING_SMART_CONTRACTS', 'building', 'TECH_DIRECT_MERCHANDISING', 'TECH_HZ_DISTRIBUTED_LEDGERS',
     'Smart contracts run on distributed ledgers. rehome_check.py: SAFE-EARLIER, column 93 -> 90.5 (it needs '
     'Blockchain Authentication in the city: move together).'),
]

# ====================================================================== great people names
GP = [
    ('UNIT_MERCHANT', 'Pushu-ken', 'Old Assyrian merchant of Assur trading tin and cloth by donkey caravan to Kanesh, '
     'about 1900 BC; known from the Kultepe tablets'),
    ('UNIT_MERCHANT', 'Francesco Datini', 'c. 1335-1410, merchant of Prato; his archive of letters and account books is '
     'the fullest record of a medieval firm'),
    ('UNIT_MERCHANT', 'Benedetto Cotrugli', '1416-1469, merchant of Ragusa (Dubrovnik); his book on trade (1458) is the '
     'first known description of double-entry bookkeeping'),
    ('UNIT_SCIENTIST', 'Luca Pacioli', 'c. 1447-1517, Franciscan mathematician; his Summa (Venice, 1494) printed the '
     'first treatise on double-entry bookkeeping'),
    ('UNIT_MERCHANT', 'Cosimo de Medici', '1389-1464, head of the Medici Bank at its height and ruler of Florence'),
    ('UNIT_MERCHANT', 'Thomas Gresham', 'c. 1519-1579, royal agent in Antwerp, founder of the Royal Exchange in London'),
    ('UNIT_MERCHANT', 'Johan Palmstruch', '1611-1671, founder of Stockholms Banco, which issued the first European '
     'banknotes in 1661'),
    ('UNIT_MERCHANT', 'William Paterson', '1658-1719, Scottish merchant who proposed the Bank of England (1694)'),
    ('UNIT_GREAT_STATESMAN', 'Walter Bagehot', '1826-1877, editor of The Economist; his Lombard Street (1873) set out '
     'the duties of a central bank in a crisis'),
    ('UNIT_MERCHANT', 'Volney Palmer', '1799-1864, newspaper advertising agent in Philadelphia, often called the first '
     'American advertising agent'),
    ('UNIT_ARTIST', 'Jules Cheret', '1836-1932, French lithographer, father of the modern colour advertising poster'),
]

HINTS = [
    "A Caravanserai only works while its city has a camel, donkey, horse or llama, and the Railroad retires it - "
    "build it early and on the busiest trade routes.",
    "The Royal Exchange needs Counting Houses and Money Changers across your empire, and then makes every building of "
    "the Purse, from the Caravanserai to the Provenance Ledger, pay extra gold.",
]


# ====================================================================== emit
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    k = e['kind']
    L = [('Type', t)]
    if k == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif k == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e.get('cats', EARTH)]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if k != 'ORD':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], k, extra_techs(e))), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'ORD': 3, 'NW': 6, 'WW': 10}[k]))
    L.append(('Flavors', flavors(e['flav'])))
    if k == 'WW':
        L.append(('iConquestProb', 100))
    elif k == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def words(s):
    return len(s.split())


def bad_chars(s):
    return any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&\t\n')


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write(text)


def main():
    problems = []
    plan_tp = [t for t, r in PLAN.items() if r['thread'] == B]
    if sorted(plan_tp) != sorted(x['type'] for x in TECHS):
        problems.append('technologies differ from the plan: %s' % plan_tp)
    for x in TECHS:
        for lbl in ('pedia', 'quote', 'strategy', 'icon', 'quote_source'):
            if bad_chars(x[lbl]):
                problems.append('%s %s: bad character' % (x['type'], lbl))
        if not 120 <= words(x['pedia']) <= 200:
            problems.append('%s pedia %d words' % (x['type'], words(x['pedia'])))
        if len(x['quote']) > 220 or '" - ' not in x['quote']:
            problems.append('%s quote shape/length %d' % (x['type'], len(x['quote'])))
    keys = set()
    for e in SPEC:
        if e['key'] in keys:
            problems.append('duplicate ' + e['key'])
        keys.add(e['key'])
        for lbl in ('name', 'pedia', 'strategy', 'icon', 'splash', 'notes'):
            if lbl in e and bad_chars(e[lbl]):
                problems.append('%s %s: bad character' % (e['key'], lbl))
        if not 90 <= words(e['pedia']) <= 160:
            problems.append('%s pedia %d words' % (e['key'], words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % e['key'])
        if e['kind'] != 'ORD' and 'splash' not in e:
            problems.append('%s: wonder without splash brief' % e['key'])
    for x in TECHS:
        if re.search(r'\d', x['strategy']):
            problems.append('%s strategy has a digit' % x['type'])
    print('technologies %d, entries %d (ORD %d, WW %d, NW %d)' % (
        len(TECHS), len(SPEC), sum(e['kind'] == 'ORD' for e in SPEC), sum(e['kind'] == 'WW' for e in SPEC),
        sum(e['kind'] == 'NW' for e in SPEC)))
    for x in TECHS:
        print('  %-34s col %-3s pedia %3d w  quote %3d ch' % (x['type'], PLAN[x['type']]['cost_col'], words(x['pedia']),
                                                             len(x['quote'])))
    for e in SPEC:
        print('  %-3s %-26s %-34s %6d  pedia %3d w' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind'], extra_techs(e)),
                                                    words(e['pedia'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    # techs_TP.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for x in TECHS:
        rows.append('\t'.join((x['type'], x['advisor'], x['flavors'], x['effects'], x['quote_source'])))
    write(os.path.join(TP, 'techs_TP.tsv'), '\n'.join(rows) + '\n')

    # buildings
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TP (round 7 "Tapestry", thread the Purse: money and trade): %d buildings, '
           '%d World Wonders, %d National Wonder -->' % (sum(e['kind'] == 'ORD' for e in SPEC),
                                                          sum(e['kind'] == 'WW' for e in SPEC),
                                                          sum(e['kind'] == 'NW' for e in SPEC)),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TP, 'Modules', 'Horizons', 'Horizons_TP_CIV4BuildingInfos.xml'), '\n'.join(xml))

    # game text
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def add(k, v):
        txt.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>'])
    for x in TECHS:
        base = 'TXT_KEY_' + x['type']
        add(base, PLAN[x['type']]['name'])
        add(base + '_PEDIA', x['pedia'])
        add(base + '_QUOTE', x['quote'])
        add(base + '_STRATEGY', x['strategy'])
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        add(t, e['name'])
        add(t + '_PEDIA', e['pedia'])
        add(t + '_STRATEGY', e['strategy'])
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TP_CIV4GameText.xml'), '\n'.join(txt))

    # art requests
    rows = ['id\tkind\tsubject\tbrief']
    for x in TECHS:
        rows.append('\t'.join(('hz_tech_' + x['type'][len('TECH_HZ_'):].lower(), 'icon',
                               'Technology: ' + PLAN[x['type']]['name'],
                               x['icon'] + ' One bold emblem, no text, readable at 48 pixels.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        label = {'ORD': 'Building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[e['kind']]
        rows.append('\t'.join((i, 'icon', '%s: %s' % (label, e['name']),
                               e['icon'] + ' One bold object, no text, readable at 48 pixels.')))
        if e['kind'] != 'ORD':
            rows.append('\t'.join((i, 'splash', '%s: %s' % (label, e['name']),
                                   e['splash'] + ' ' + e['notes'] + ' Splash painting, no text.')))
    write(os.path.join(TP, 'art_TP.tsv'), '\n'.join(rows) + '\n')

    # re-homes, great people, hints
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TP, 'rehome_TP.tsv'), '\n'.join(rows) + '\n')
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TP, 'gp_names_TP.tsv'), '\n'.join(rows) + '\n')
    write(os.path.join(TP, 'hints_TP.json'), json.dumps(HINTS, indent=2) + '\n')
    print('written: techs_TP.tsv, building XML, game text, art_TP.tsv (%d rows), rehome, gp names, hints'
          % (len(TECHS) + sum(2 if e['kind'] != 'ORD' else 1 for e in SPEC)))


if __name__ == '__main__':
    main()
