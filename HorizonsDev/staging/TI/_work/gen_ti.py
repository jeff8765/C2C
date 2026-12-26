# -*- coding: ascii -*-
"""Horizons round 7 "Tapestry", batch TI: civics of economy and daily life + the new category Foreign Affairs.

ONE table (CIVICS, plus OPTION and ATTITUDE_TEXTS) holds every name, number and text. Running this file writes

    staging\\TI\\Modules\\Horizons\\Horizons_TI_CIV4CivicOptionInfos.xml
    staging\\TI\\Modules\\Horizons\\Horizons_TI_CIV4CivicInfos.xml
    staging\\TI\\XML\\GameText\\Modules\\Horizons\\Horizons_TI_CIV4GameText.xml
    staging\\TI\\art_TI.tsv                      (one icon row per civic)
    staging\\TI\\_work\\civics_TI.tsv            (the table in short form, for notes and reports)

    python gen_ti.py            then        python verify_ti.py

Shapes of the effect values (all positional lists are written in full):
    scalar tags                       int
    YieldModifiers / CapitalYieldModifiers / TradeYieldModifiers        (food, production, commerce)
    CommerceModifiers / CapitalCommerceModifiers                        (gold, research, culture, espionage)
    Hurrys / SpecialistValids                                           [type, ...]
    BuildingHappinessChanges / BuildingHealthChanges / BuildingProductionModifiers / UnitCombatProductionModifiers
                                                                        [(type, n), ...]
    ImprovementYieldChanges                                             [(improvement, (food, production, commerce)), ...]
    SpecialistCommercePercentChanges                                    [(specialist, (gold, research, culture, espionage)), ...]
    PropertyManipulators                                                [(property, amount per turn in every city), ...]
    CivicAttitudeChanges                                                [(civic the OTHER player runs, n, reason text key), ...]
    Flavors                                                             [(flavor, n), ...]
Engine rules behind every tag: content\\r7\\ENGINE_FACTS_R7_CIVIC.md. Design reasons: notes_TI.md.
"""
import os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
BATCH = "TI"
BUTTON = "Art/Interface/Buttons/Horizons/%s.dds"

# The category is called "Foreign Affairs" (coordinator's decision of 2026-11-14). Its first name, "Foreign Policy", is
# also the display name of the live technology TECH_FOREIGN_POLICY. The Type and the column title are unchanged.
OPTION = {
    "type": "CIVICOPTION_HZ_FOREIGN",
    "name": "Foreign Affairs",
    "abbr": "Frgn.",
}

# ---------------------------------------------------------------------------------------------------------------
# Attitude lines. A line sits on the civic of the AI that FEELS and names the civic of the player who is JUDGED
# (CvPlayerAI.cpp:26923-26947). Reason texts follow the live form  %D1_AttitudeChange: "..."  (Civics_CIV4GameText.xml:1218).
# ---------------------------------------------------------------------------------------------------------------
A = "TXT_KEY_CIVIC_ATTITUDE_HZ_"
ATTITUDE_TEXTS = collections.OrderedDict([
    (A + "MARRIAGE", '%D1_AttitudeChange: "Our houses are joined by marriage"'),
    (A + "TREATY", '%D1_AttitudeChange: "You keep your treaties as we keep ours"'),
    (A + "TRIBUTE", '%D1_AttitudeChange: "You live on tribute taken from the weak"'),
    (A + "GUNBOAT", '%D1_AttitudeChange: "You let warships do your talking"'),
    (A + "HEGEMON", '%D1_AttitudeChange: "You reach for mastery over the rest"'),
    (A + "CLOSED", '%D1_AttitudeChange: "You shut your ports against the world"'),
    (A + "RIVAL", '%D1_AttitudeChange: "Our squadrons crowd the same harbours"'),
    (A + "PACT", '%D1_AttitudeChange: "An attack on you is an attack on us"'),
    (A + "NONALIGNED", '%D1_AttitudeChange: "We both stand outside the blocs"'),
    (A + "SOFT", '%D1_AttitudeChange: "Your way of life is admired among us"'),
    (A + "COMPACT", '%D1_AttitudeChange: "We hold the worlds beyond Earth in common"'),
])

# the block every live Language civic carries (CIV4CivicInfos.xml, CIVIC_NATIVE_LANGUAGE ... CIVIC_XENOSEMIOTIC), verbatim
NO, YES = "TXT_KEY_CIVIC_NO_SPEAK_SAME", "TXT_KEY_CIVIC_SPEAK_SAME"
LANGUAGE_BLOCK = [
    ("CIVIC_NONVERBAL", -3, NO), ("CIVIC_NATIVE_LANGUAGE", -2, NO), ("CIVIC_TRADE_LANGUAGE", -1, NO),
    ("CIVIC_CODIFIED", 1, YES), ("CIVIC_WORLD_LANGUAGE", 2, YES), ("CIVIC_UNIVERSAL_TRANSLATOR", 3, YES),
    ("CIVIC_TELEPATHIC", 4, YES), ("CIVIC_XENOSEMIOTIC", 5, YES),
]
# the block every live Garbage civic carries, verbatim
GARBAGE_BLOCK = [
    ("CIVIC_WASTE_TO_SEA", -1, "TXT_KEY_CIVIC_ATTITUDE_SEA_TRASH_TO_EVERYONE"),
    ("CIVIC_WASTE_EXPORTATION", -1, "TXT_KEY_CIVIC_ATTITUDE_EXPORT_TRASH_TO_EVERYONE"),
]
# what Capitalist, Collectivist and Centralized (the live Workforce civics of the industrial age) all carry:
# unlimited scientists / engineers / merchants / doctors (the player's megacities depend on it) and the slavery lines
MODERN_WORK_SPECIALISTS = ["SPECIALIST_SCIENTIST", "SPECIALIST_ENGINEER", "SPECIALIST_MERCHANT", "SPECIALIST_DOCTOR"]
FREE_LABOUR = [("BUILDING_WORLDVIEW_SLAVERY_ACTIVE", -3), ("BUILDING_EFFECT_EMANCIPATION_PROCLAMATION", 1)]

ECO, WEL, CUR, WRK = "CIVICOPTION_ECONOMY", "CIVICOPTION_WELFARE", "CIVICOPTION_CURRENCY", "CIVICOPTION_WORKFORCE"
EDU, LAN, IMM, AGR = "CIVICOPTION_EDUCATION", "CIVICOPTION_LANGUAGE", "CIVICOPTION_IMMIGRATION", "CIVICOPTION_AGRICULTURE"
GAR, FOR = "CIVICOPTION_GARBAGE", "CIVICOPTION_HZ_FOREIGN"

CIVICS = []

# ---------------------------------------------------------------------------------------------------------------
# First pass after stage 1 in the real game (coordinator, 2026-11-14; bench findings F4 and F5, notes_TI.md 3.7).
#
# ANARCHY. A new civic costs what the live civics of its own category cost: the most common weight of the live
# non-default civics (live counts: Economy 0:2 1:7 2:4, Welfare 0:6 1:2 2:1 3:2, Currency 0:1 1:8 2:1 4:1,
# Workforce 0:1 1:6 2:1 3:2, Education 0:12 1:1, Language 0:8, Immigration 0:7, Agriculture 0:1 1:9, Garbage 0:10 1:1).
# So 1 in Economy, Currency, Workforce and Agriculture, and 0 in Welfare, Education, Language, Immigration and Garbage,
# where the live civics switch free: a new civic must not cost a 161-city empire a revolution of its own where its
# live neighbours cost none. In the new category the effect-free default has 0 and every other civic 1. One civic
# keeps the weight it was handed in with: Universal Basic Income 1 (its live neighbours Privatized 1, Socialized 2).
# Against the batch as handed in this changed two civics: Pastoralism 0 -> 1, Cryptocurrency 2 -> 1.
#
# AI WEIGHTS. iAIWeight adds weight x cities to the AI's value of a civic and shows nowhere in the game. Negative on
# early civics whose flat or unseen lines made the AI rate them above their live neighbours in small empires, positive
# on late ones that the AI rated under half their category's median in the bench's two-city test:
#   Palace Economy -4, Rag-and-Bone Trade -4, Grain Dole -3, Tribute -3, Balance of Power -2, Resident Aliens -1,
#   Remote Work +7, Open Learning +6 (was +3), Solar Compact +2;   unchanged: Poor Laws +3, Universal Basic Income +6.
# verify_ti.py holds the same table (AI_WEIGHT) and the anarchy rule; a different value there is an ERROR.
# ---------------------------------------------------------------------------------------------------------------


def civic(type_, name, option, tech, era, upkeep, anarchy, eff, flavors, strategy, pedia, art, between, why):
    """One row of THE table.  between = the live civics it was placed between (for the notes);  why = the design in one line."""
    CIVICS.append(collections.OrderedDict([
        ("type", type_), ("name", name), ("option", option), ("tech", tech), ("era", era), ("upkeep", upkeep),
        ("anarchy", anarchy), ("eff", collections.OrderedDict(eff)), ("flavors", flavors), ("strategy", strategy),
        ("pedia", " ".join(pedia.split())), ("art", " ".join(art.split())), ("between", between), ("why", why)]))


# =================================================================================================================
# ECONOMY
# =================================================================================================================
civic("CIVIC_HZ_PALACE_ECONOMY", "Palace Economy", ECO, "TECH_HZ_TOKENS_AND_SEALS", "ANCIENT", "UPKEEP_MEDIUM", 1,
      [("iAIWeight", -4),
       ("YieldModifiers", (2, 4, 0)),
       ("CapitalYieldModifiers", (5, 5, 0)),
       ("CapitalCommerceModifiers", (3, 0, 3, 0)),
       ("iMilitaryProductionModifier", 10),
       ("BuildingProductionModifiers", [("BUILDING_GRANARY", 20)]),
       ("iDistanceMaintenanceModifier", 15),
       ("iNumCitiesMaintenanceModifier", 5)],
      [("FLAVOR_PRODUCTION", 5), ("FLAVOR_MILITARY", 2)],
      "Everything passes through the royal stores: food and production rise in every city and most of all in the "
      "capital, which also gains gold and culture; the army is equipped faster and granaries go up quickly. Trade "
      "gains nothing and distant cities cost more to hold, so it suits a compact kingdom.",
      """In a palace economy the harvest, the flocks and the output of the workshops are delivered to a central store
      and handed out again as rations, raw materials and gifts. The temple estates of Sumer worked this way, and the
      Third Dynasty of Ur, around 2100 BC, tracked barley, oil and wool for many thousands of dependants on clay
      tablets. At Knossos and Pylos the Linear B tablets, deciphered in 1952, count sheep by the tens of thousands,
      issue bronze to smiths by weight and list the women who spun and wove for the palace. Such a system can feed
      specialists, raise great buildings and equip chariot forces without markets or coin. Its weakness is the centre:
      when the Mycenaean palaces burned around 1200 BC, the scribes, the records and the long-distance exchange
      vanished with them.""",
      """A tall clay storage jar (a Minoan pithos) seen from the front, with raised rope bands and small lug handles,
      and a heap of pale grain at its foot. Warm terracotta jar and cream grain on a deep red ground.""",
      "Barter (Prehistoric), Trade (Ancient) / Guilds (Medieval)",
      "production, arms and a strong capital instead of Trade's commerce and trade route; dear to hold when spread out")

civic("CIVIC_HZ_COOPERATIVES", "Cooperatives", ECO, "TECH_HZ_JACQUARD_LOOM", "INDUSTRIAL", "UPKEEP_MEDIUM", 1,
      [("YieldModifiers", (4, 3, 2)),
       ("TradeYieldModifiers", (2, 2, 2)),
       ("iCivicHappiness", 1),
       ("iExtraHealth", 1),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 2)]),
       ("iCorporationMaintenanceModifier", 25),
       ("iDistanceMaintenanceModifier", 5),
       ("iNumCitiesMaintenanceModifier", 5),
       ("Hurrys", ["HURRY_GOLD"]),
       ("iRevIdxNational", -1),
       ("iRevIdxSwitchTo", -10)],
      [("FLAVOR_GROWTH", 4), ("FLAVOR_PRODUCTION", 2)],
      "Member-owned shops, dairies and mills raise food and production, draw a little of everything from trade and "
      "make every city happier, healthier and better schooled. They bring no extra trade route and no gold, and they "
      "are bad for corporations.",
      """On 21 December 1844 a society of working men of Rochdale in Lancashire, twenty-eight by tradition and many of
      them weavers, opened a shop in Toad Lane selling butter, sugar, flour and oatmeal. Their rules became the pattern of the cooperative
      movement: open membership, one member one vote, honest weight and unadulterated goods, cash trading, a share of
      the surplus set aside for education, and the rest returned to members in proportion to what they bought.
      Societies on the Rochdale model spread across Britain and founded their own wholesale society in 1863. In
      Germany Hermann Schulze-Delitzsch and Friedrich Wilhelm Raiffeisen built credit cooperatives for craftsmen and
      farmers, Danish farmers opened their first cooperative dairy in 1882, and the Mondragon cooperatives of the
      Basque Country date from 1956. A cooperative economy shares its gains widely and accumulates capital slowly.""",
      """A golden wheatsheaf bound round the middle with a red band, standing upright (the emblem of the cooperative
      movement: one stalk cannot stand alone). Gold and red on a dark green ground.""",
      "Mercantilism, Free Market (Renaissance) / Corporatism, Planned, Regulated (Atomic)",
      "the first Industrial economy civic: happiness, health and schooling instead of Free Market's commerce and trade route")

civic("CIVIC_HZ_PLATFORM_ECONOMY", "Platform Economy", ECO, "TECH_HZ_STREAMING_MEDIA", "INFORMATION", "UPKEEP_MEDIUM", 1,
      [("iTradeRoutes", 2),
       ("YieldModifiers", (0, 0, 3)),
       ("CommerceModifiers", (7, 2, 0, 4)),
       ("iCorporationMaintenanceModifier", -25),
       ("iCivicHappiness", -1),
       ("Hurrys", ["HURRY_GOLD"])],
      [("FLAVOR_GOLD", 6), ("FLAVOR_ESPIONAGE", 2)],
      "Whoever owns the marketplace collects from every sale: two extra trade routes, more commerce, strong gold, some "
      "research and espionage, and cheaper corporations. Nothing more is grown or built, and insecure work costs a "
      "little happiness in every city.",
      """A platform makes little itself. It owns the place where buyers and sellers, drivers and riders, hosts and
      guests find each other, and takes a share of every exchange. Charging both sides of a market is old: medieval
      lords took tolls from fairs, and the payment card networks of the 1950s and 1960s linked shoppers and shops.
      What changed after 1995 was scale. Online marketplaces, then application stores from 2008 and services for
      rides, rooms and odd jobs, grew by network effects: each new user makes the meeting place more useful to all the
      others, so one or two platforms tend to take a whole market. Commissions of up to thirty percent, work without
      the protections of employment and the power of the gatekeeper over its sellers brought new rules, among them the
      European Union's Digital Markets Act of 2022.""",
      """A hub and spokes: one bright disc in the centre joined by straight lines to a ring of eight small dots.
      White and teal on a dark blue ground.""",
      "Regulated, Green (Atomic) / Post-Scarcity (Transhuman)",
      "fills the empty Information step: gold, trade and data; nothing grown or built, unhappy gig work")

# =================================================================================================================
# WELFARE  (most live civics of this category switch without anarchy: so do these; Universal Basic Income has 1 like its neighbours)
# =================================================================================================================
civic("CIVIC_HZ_GRAIN_DOLE", "Grain Dole", WEL, "TECH_HZ_CITIZENSHIP", "CLASSICAL", "UPKEEP_MEDIUM", 0,
      [("iAIWeight", -3),
       ("iLargestCityHappiness", 2),
       ("iPopulationgrowthratepercentage", -15),
       ("CommerceModifiers", (-3, 0, 0, 0)),
       ("iRevIdxLocal", -1),
       ("iRevIdxSwitchTo", -10)],
      [("FLAVOR_GROWTH", 5)],
      "Free grain keeps the largest cities content and makes every city grow faster. The treasury pays for it in "
      "upkeep and in a share of all gold income.",
      """In 123 BC the tribune Gaius Gracchus had the Roman state sell a monthly ration of grain to citizens in the
      capital at a fixed low price. In 58 BC Publius Clodius made it free. Julius Caesar cut the list of recipients
      from 320,000 to 150,000, and Augustus settled it at about 200,000 men, each entitled to five modii a month,
      roughly thirty-three kilograms. To supply them the emperors appointed a prefect of the grain supply and drew
      fleets of grain from Sicily, Africa and Egypt. Septimius Severus added olive oil, and Aurelian replaced the
      grain with baked bread and added pork. The dole kept the largest city of the ancient world fed and quiet at a
      heavy cost to the treasury. Constantinople received its own from 332 until 618, when the Persian invasion of
      Egypt cut off its grain.""",
      """A Roman grain measure (modius): a squat bronze bucket on three small feet with a cross-bar over the top,
      heaped with golden grain. Bronze and gold on a dark wine-red ground.""",
      "Charity (Ancient), Church, Public Works (Classical) / Philanthropic (Medieval)",
      "the guide's own example: feeds and calms the largest cities, costs gold")

civic("CIVIC_HZ_POOR_LAWS", "Poor Laws", WEL, "TECH_HZ_REFORMATION", "RENAISSANCE", "UPKEEP_LOW", 0,
      [("YieldModifiers", (0, 2, 0)),
       ("PropertyManipulators", [("PROPERTY_CRIME", -3)]),
       ("iNumCitiesMaintenanceModifier", 10),
       ("iAIWeight", 3),
       ("iRevIdxLocal", -1)],
      [("FLAVOR_PRODUCTION", 3)],
      "Each parish keeps and employs its own poor: crime falls and production rises a little, at almost no cost to the "
      "crown. The burden falls on the cities, whose maintenance grows with their number.",
      """In the sixteenth century towns of both confessions took the care of the poor into their own hands. Leisnig in
      Saxony set up a common chest on Luther's advice in 1523, Ypres reorganised its relief in 1525, and Juan Luis
      Vives argued in 1526 that the poor were the business of the city. In England, where the monasteries and the
      alms given at their gates were gone, it became law. The Act of 1601 charged every parish to appoint overseers,
      levy a rate on property, relieve the old and the sick, apprentice pauper children and set the able-bodied to work. The Settlement Act of
      1662 let a parish send strangers back where they came from. Workhouses spread after 1723, and the Poor Law of
      1834 made the workhouse the test of need. Relief was local, grudging and effective enough to last three
      centuries.""",
      """A parish poor box: a small iron-bound oak chest with a coin slot in the lid and three padlocks across the
      front. Brown wood and black iron on a grey-blue ground.""",
      "Philanthropic (Medieval) / Subsidized (Renaissance), Privatized (Industrial)",
      "order and labour cheaply for the crown; every city pays (number-of-cities maintenance)")

civic("CIVIC_HZ_FRIENDLY_SOCIETIES", "Friendly Societies", WEL, "TECH_HZ_PROBABILITY", "RENAISSANCE", "UPKEEP_LOW", 0,
      [("iExtraHealth", 1),
       ("CommerceModifiers", (3, 0, 0, 0)),
       ("BuildingHappinessChanges", [("BUILDING_TAVERN", 1), ("BUILDING_PUB", 1)]),
       ("iLargestCityHappiness", -1),
       ("iRevIdxLocal", -1)],
      [("FLAVOR_GOLD", 3), ("FLAVOR_GROWTH", 2)],
      "Mutual clubs insure their members against sickness: better health everywhere, a little more gold, and "
      "contented taverns and pubs. The poorest cannot pay the dues, so the largest cities are less happy.",
      """A friendly society is a club whose members pay a small sum each week into a common box and draw from it when
      they are sick, and whose fellows bury them decently when they die. Such clubs multiplied in eighteenth-century
      Britain, often meeting in a public house, and Rose's Act of 1793 gave them the protection of the law. Returns of
      1803 counted 9,672 societies with 704,350 members in England and Wales. Many early clubs failed because their
      dues were guesswork. Tables of sickness and mortality, in the line that runs from Halley's life table of 1693
      to the actuaries of the great affiliated orders such as the Oddfellows and the Foresters, made the promises
      sound. By the 1870s about four million people belonged, and the National Insurance Act of 1911 paid its
      benefits through the societies.""",
      """Three interlinked chain links in a row (the old sign of the friendly orders). Polished gold links on a dark
      blue ground.""",
      "Philanthropic (Medieval), Subsidized (Renaissance) / Privatized, Socialized (Industrial)",
      "self-funded insurance: health and thrift without state cost; leaves out the poorest (largest cities)")

civic("CIVIC_HZ_BASIC_INCOME", "Universal Basic Income", WEL, "TECH_HZ_DISTRIBUTED_LEDGERS", "INFORMATION", "UPKEEP_HIGH", 1,
      [("iCivicHappiness", 2),
       ("PropertyManipulators", [("PROPERTY_CRIME", -5)]),
       ("CommerceModifiers", (-5, 0, 3, 0)),
       ("iAIWeight", 6),
       ("iRevIdxLocal", -2),
       ("iRevIdxNational", -2),
       ("iRevIdxSwitchTo", -20)],
      [("FLAVOR_CULTURE", 3), ("FLAVOR_GROWTH", 3)],
      "A payment to everyone makes all cities happier, cuts crime and leaves people free for the arts. It is paid for "
      "with high upkeep and a share of all gold income.",
      """A basic income is a regular payment to every member of a society, with no test of means and no duty to work.
      In Agrarian Justice of 1797 Thomas Paine proposed fifteen pounds for everyone reaching twenty-one and ten pounds
      a year from the age of fifty, paid from a tax on inheritances. The idea returned in the twentieth century as
      the negative income tax. Since 1982 the Alaska Permanent Fund has paid each resident a yearly dividend from oil
      revenue. Experiments followed: Mincome in Manitoba from 1974 to 1979, and a Finnish trial that gave 2,000
      unemployed people 560 euros a month in 2017 and 2018. The trials found better health and little fall in work.
      The open question is the cost of paying everyone, which no state has yet met in full.""",
      """An open upturned hand with a single large coin hovering just above the palm. Warm skin tone and a gold coin
      on a teal ground.""",
      "Privatized, Socialized (Industrial) / Eco-Friendly (Nanotech)",
      "fills the Atomic-Information gap: happiness, order and culture bought with gold")

# =================================================================================================================
# CURRENCY
# =================================================================================================================
civic("CIVIC_HZ_COMMODITY_MONEY", "Commodity Money", CUR, "TECH_HZ_CARAVAN_TRADE", "ANCIENT", "UPKEEP_LOW", 1,
      [("YieldModifiers", (2, 0, 1)),
       ("TradeYieldModifiers", (2, 0, 2)),
       ("ImprovementYieldChanges", [("IMPROVEMENT_PASTURE", (0, 0, 1)), ("IMPROVEMENT_NOMADIC_HERD", (0, 0, 1))]),
       ("iDistanceMaintenanceModifier", 10),
       ("iNumCitiesMaintenanceModifier", 15)],
      [("FLAVOR_GROWTH", 3), ("FLAVOR_GOLD", 2)],
      "Grain and cattle serve as money: more food, a little commerce, wealth from every pasture and herd, and food "
      "from trade routes. Without coin a large or far-flung realm is costly to hold together.",
      """Before coins, and long beside them, people paid with goods that everyone would accept. In Mesopotamia prices
      were reckoned in barley and in weighed silver; the Laws of Eshnunna, from about 1800 BC, value one shekel of
      silver at one kor of barley. Homer counts wealth in oxen, and the Latin word for money, pecunia, comes from
      pecus, cattle. Shang China used cowrie shells, and cowries from the Maldives passed as small change in Bengal
      and West Africa into the nineteenth century. The Aztecs paid in cacao beans and lengths of cotton cloth, and
      bars of salt circulated in Ethiopia into the twentieth century. Commodity money needs no mint and cannot be
      debased by a king, but it is bulky, uneven in quality and can be eaten, worn out or spoiled.""",
      """One large cowrie shell seen from below, showing the long toothed slit. Glossy cream and pale brown shell on a
      dark brown ground.""",
      "Metals (Ancient) / Coinage (Classical)",
      "a herders' and farmers' money beside Metals' miners' money: food and pasture wealth, dearer to administer")

civic("CIVIC_HZ_LETTERS_OF_CREDIT", "Letters of Credit", CUR, "TECH_HZ_BILLS_OF_EXCHANGE", "MEDIEVAL", "UPKEEP_LOW", 1,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 15),
       ("TradeYieldModifiers", (0, 0, 5)),
       ("CommerceModifiers", (4, 0, 0, 0)),
       ("iWarWearinessModifier", 10),
       ("Hurrys", ["HURRY_GOLD"])],
      [("FLAVOR_GOLD", 6)],
      "Paper between merchant houses moves money without coin: an extra trade route in every city, richer trade, "
      "above all with foreigners, and more gold. It does nothing for farms or workshops, and a people living on credit "
      "wearies quickly of war.",
      """A letter of credit lets money travel without coin. A merchant pays in at one city and receives a paper
      ordering the writer's partner in another city to pay the same value there. Abbasid traders used such an order,
      the suftaja, by the ninth century, and the Cairo Geniza papers show Jewish merchants sending them across the
      Mediterranean in the eleventh. Italian houses of the thirteenth century made the bill of exchange their chief
      instrument. Because a bill named two currencies, the lender's gain could hide in the rate of exchange and escape
      the ban on usury. The Medici bank, founded in 1397, moved funds this way between Florence, Bruges, London and
      Avignon. Credit rests on trust and peace: the Bardi and Peruzzi of Florence, who had lent heavily to Edward III
      of England for his wars, failed in the 1340s.""",
      """A folded letter of cream paper closed with a round red wax seal, a few lines of script showing on the flap.
      Cream and red on a dark green ground.""",
      "Coinage (Classical), Certified (Medieval) / Paper Money (Renaissance)",
      "the trader's medieval money: Certified gives yields and hurts foreign trade, this gives routes and foreign trade and fears war")

civic("CIVIC_HZ_MANAGED_CURRENCY", "Managed Currency", CUR, "TECH_HZ_CENTRAL_BANKING", "RENAISSANCE", "UPKEEP_MEDIUM", 1,
      [("iDistanceMaintenanceModifier", -10),
       ("iNumCitiesMaintenanceModifier", -10),
       ("iWarWearinessModifier", -10),
       ("CommerceModifiers", (3, 0, 0, 0)),
       ("BuildingProductionModifiers", [("BUILDING_BANK", 20)]),
       ("iLargestCityHappiness", -1),
       ("Hurrys", ["HURRY_GOLD"])],
      [("FLAVOR_GOLD", 4), ("FLAVOR_MILITARY", 2)],
      "A bank of issue lets the state borrow cheaply: maintenance from distance and from the number of cities falls, "
      "wars weary the people less, and banks are built faster. It adds no trade routes and no yields, and financial "
      "panics trouble the largest cities.",
      """A managed currency rests on a bank that stands behind the money and answers to the state. The Bank of
      Amsterdam, founded by the city in 1609, took in the mixed coin of Europe and gave merchants credit in bank money
      of fixed value, which traded at a premium. Stockholms Banco issued the first banknotes in Europe in 1661 and
      failed within a few years; the Swedish Riksdag replaced it in 1668 with the bank that is now the Riksbank. The
      Bank of England began in 1694 with a loan of 1.2 million pounds to a government at war, and the debt it managed
      let Britain borrow more cheaply than its rivals for a century. In 1873 Walter Bagehot set down the rule for
      crises: lend freely, at a high rate, on good security.""",
      """The front of a small classical bank: four columns under a triangular pediment on three steps, seen straight
      on. Pale stone on a dark navy ground.""",
      "Paper Money (Renaissance) / Gold Standard, Fiat Money (Renaissance), Credit (Atomic)",
      "public credit: cheaper empire and lighter wars instead of the trade route and yields of Gold Standard and Fiat Money; panics in the big cities")

civic("CIVIC_HZ_CRYPTOCURRENCY", "Cryptocurrency", CUR, "TECH_HZ_DISTRIBUTED_LEDGERS", "INFORMATION", "UPKEEP_LOW", 1,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 30),
       ("YieldModifiers", (0, 0, 3)),
       ("CommerceModifiers", (-3, 0, 0, 0)),
       ("PropertyManipulators", [("PROPERTY_CRIME", 5)]),
       ("BuildingProductionModifiers", [("BUILDING_BLOCKCHAIN_FINANCIAL_SERVICES", 20)])],
      [("FLAVOR_GOLD", 4), ("FLAVOR_SCIENCE", 1)],
      "Money without an issuer costs almost nothing to run and crosses borders freely: an extra trade route, much "
      "richer foreign trade, more commerce and quickly built blockchain financial services. The treasury loses "
      "income, crime rises, and this currency does not let the state hurry production with gold.",
      """On 31 October 2008 a paper signed Satoshi Nakamoto described a way to keep a ledger of payments without a
      bank: every participant holds a copy, and new pages are added by whoever first solves a costly computational
      puzzle. The first block of Bitcoin was produced on 3 January 2009. No more than twenty-one million coins can
      ever exist, and no authority can issue more or reverse a payment. Later networks added programs that run on the
      ledger itself. Supporters saw money beyond the reach of inflation and censorship. Critics pointed to wild
      swings in price, to fraud and ransom payments, and to an appetite for electricity that for some years matched
      that of a middle-sized country. In 2021 El Salvador became the first state to declare a cryptocurrency legal
      tender, and scaled the measure back in 2025.""",
      """A short chain of three square blocks joined corner to corner by thick links, running diagonally. Bright
      orange blocks on a charcoal ground.""",
      "Credit (Atomic), Digital (Information) / Post-Currency (Transhuman)",
      "the mirror of Digital: cheap and borderless, but crime up (Digital: crime down), treasury down, no gold hurry")

# =================================================================================================================
# WORKFORCE
# =================================================================================================================
civic("CIVIC_HZ_CORVEE", "Corvee Labor", WRK, "TECH_HZ_BRICKMAKING", "ANCIENT", "UPKEEP_LOW", 1,
      [("iWorkerSpeedModifier", 15),
       ("YieldModifiers", (0, 2, 0)),
       ("BuildingProductionModifiers", [("BUILDING_EARTH_WALL", 20), ("BUILDING_WALLS", 20), ("BUILDING_HIGH_WALLS", 20),
                                        ("BUILDING_IRRIGATION_CANALS", 20), ("BUILDING_AQUEDUCT", 20)]),
       ("iCivicHappiness", -1),
       ("iRevIdxLocal", 1),
       ("iRevLaborFreedom", -3)],
      [("FLAVOR_PRODUCTION", 5), ("FLAVOR_MILITARY", 1)],
      "Every household owes a season of work: workers are faster, production rises a little, and walls, canals and "
      "aqueducts are built quickly. The people resent it in every city.",
      """Corvee is unpaid labour owed to the state for a set time each year. Egypt raised its pyramids with it: the
      papyri of Merer, found at Wadi al-Jarf in 2013, are the logbook of a gang that ferried limestone to Giza for
      Khufu and was fed from the royal stores. Mesopotamian cities called out their men to dredge the canals. Under
      the Qin and Han every adult man owed about a month's labour a year, and the Sui dynasty drove more than a
      million conscripts to dig the Grand Canal from 605. The Inca built roads, terraces and storehouses by the turn
      of service called mit'a. In France the royal corvee kept the highways from 1738 until it was commuted to a tax
      in 1787. It builds much with little coin, and it is hated everywhere.""",
      """A wicker carrying basket with a head strap, loaded with rectangular mud bricks. Sand-coloured basket and
      brown bricks on an ochre ground.""",
      "Communal (Prehistoric) / Specialized (Ancient), Serfdom (Medieval)",
      "the guide's own example: cheap public works and fast workers, unhappy people; no commerce, no free specialist")

civic("CIVIC_HZ_EIGHT_HOUR_DAY", "Eight-Hour Day", WRK, "TECH_HZ_STANDARD_TIME", "INDUSTRIAL", "UPKEEP_MEDIUM", 1,
      [("iCivicHappiness", 1),
       ("iExtraHealth", 1),
       ("YieldModifiers", (0, 3, 0)),
       ("CommerceModifiers", (0, 0, 2, 0)),
       ("iWorkerSpeedModifier", -5),
       ("SpecialistValids", MODERN_WORK_SPECIALISTS),
       ("BuildingHappinessChanges", [("BUILDING_THEATRE", 1), ("BUILDING_CITY_PARK", 1), ("BUILDING_MOVIE_THEATRE", 1)]
        + FREE_LABOUR),
       ("iRevIdxNational", -1),
       ("iRevLaborFreedom", 3)],
      [("FLAVOR_GROWTH", 3), ("FLAVOR_CULTURE", 3)],
      "Rested workers are healthier and happier, enjoy their theatres, parks and cinemas, and add a little production "
      "and culture. It offers none of the extra output of harsher regimes, and work gangs in the field get less done "
      "in a day.",
      """Eight hours labour, eight hours recreation, eight hours rest: Robert Owen coined the demand in 1817, when mill
      hands commonly worked twelve hours or more. On 21 April 1856 the stonemasons of Melbourne downed tools, marched
      on Parliament House and won the eight-hour day without loss of pay. The cause became the centre of the first
      May Day in 1890. In January 1914 Henry Ford cut the shift at his plant to eight hours and more than doubled the
      wage to five dollars, and found that output rose. Uruguay made the day law in 1915, Soviet Russia in 1917,
      Germany in 1918 and France in 1919, the year the first convention of the International Labour Organization set
      eight hours a day and forty-eight a week as the standard for industry.""",
      """A round clock face without numerals divided into three equal sectors like a pie, coloured red, blue and gold
      (work, rest, recreation), with a plain black rim. On a cream ground.""",
      "Capitalist (Renaissance), Collectivist (Industrial) / Centralized (Industrial)",
      "health, happiness and leisure instead of Collectivist's yields or Centralized's output; same unlimited specialists")

civic("CIVIC_HZ_REMOTE_WORK", "Remote Work", WRK, "TECH_HZ_HYPERTEXT", "INFORMATION", "UPKEEP_MEDIUM", 1,
      [("iAIWeight", 7),
       ("iDistanceMaintenanceModifier", -10),
       ("YieldModifiers", (0, 0, 3)),
       ("CommerceModifiers", (2, 4, -2, 0)),
       ("PropertyManipulators", [("PROPERTY_AIR_POLLUTION", -5)]),
       ("SpecialistValids", MODERN_WORK_SPECIALISTS),
       ("BuildingHappinessChanges", FREE_LABOUR),
       ("iRevLaborFreedom", 2)],
      [("FLAVOR_SCIENCE", 4), ("FLAVOR_GOLD", 2)],
      "Work travels instead of workers: distance maintenance falls, commerce, gold and research rise and the air is "
      "cleaner. Emptier city centres cost some culture, and nothing more is built or grown.",
      """The word telecommuting was coined in 1973, during an oil crisis, in a study of how telephone lines might
      replace the daily drive to the office. In 1979 a computer maker put terminals in the homes of five employees as
      an experiment; four years later it had about two thousand home workers. Portable computers, electronic mail and
      fast home connections widened the practice slowly until 2020, when the coronavirus pandemic sent office staff
      home almost overnight; in May of that year about a third of employed Americans were working from home because
      of it. Many did not go back full time. Firms could hire from any town, and workers could live where housing was
      cheaper, while city centres built around the office lost custom and managers worried about what is lost when
      colleagues never meet.""",
      """A simple house outline with a pitched roof; inside it, filling the lower half, a glowing rectangular screen.
      White outline and pale blue screen on a dark slate ground.""",
      "Collectivist, Centralized (Industrial) / Automated (Nanotech)",
      "fills the Atomic-Information gap: distance matters less, research and clean air; no production, weaker city culture")

# =================================================================================================================
# EDUCATION  (live civics of this category switch without anarchy: so do these)
# =================================================================================================================
civic("CIVIC_HZ_TABLET_HOUSES", "Tablet Houses", EDU, "TECH_HZ_SCRIBAL_SCHOOLS", "ANCIENT", "UPKEEP_LOW", 0,
      [("CommerceModifiers", (5, 2, 0, 2)),
       ("iNumCitiesMaintenanceModifier", -10),
       ("iDistanceMaintenanceModifier", -5),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 2)]),
       ("BuildingProductionModifiers", [("BUILDING_SCHOOL_OF_SCRIBES", 20)]),
       ("iGreatPeopleRateModifier", -5)],
      [("FLAVOR_GOLD", 4), ("FLAVOR_SCIENCE", 2)],
      "A small class of trained scribes keeps the accounts: more gold, some research and espionage, quickly built "
      "scribal schools and far lower maintenance for a large or far-flung realm. It teaches few: great people are "
      "rarer, and culture and production gain nothing.",
      """The Sumerians called the school the edubba, the tablet house. There boys, mostly the sons of scribes,
      officials and priests, spent years copying signs onto clay: first wedges and syllables, then long lists of
      words, proverbs, model contracts and multiplication tables, and at last the Sumerian classics. A house at Nippur
      used as a school in the 1740s BC held some 1,400 fragments of such exercises. One school text has a pupil caned in a single
      day for poor writing, for talking and for leaving without permission. Egypt trained its scribes in the same
      spirit; the Satire of the Trades tells a boy that every other calling is misery and the scribe alone is his own
      master. Perhaps one person in a hundred could read. That small class kept the accounts, the laws, the letters
      and the memory of the state.""",
      """A pillow-shaped clay tablet covered with neat rows of wedge-shaped cuneiform marks, with a cut reed stylus
      lying across one corner. Tan clay on a dark brown ground.""",
      "Oral Tradition (Prehistoric), Written Tradition (Ancient) / Martial (Classical)",
      "the administrator's schooling: gold and cheap government for many cities; Written Tradition keeps learning, culture and yields")

civic("CIVIC_HZ_LIBERAL_ARTS", "Liberal Arts", EDU, "TECH_HZ_ACADEMIES", "CLASSICAL", "UPKEEP_MEDIUM", 0,
      [("iGreatPeopleRateModifier", 20),
       ("CommerceModifiers", (0, 5, 5, 0)),
       ("SpecialistValids", ["SPECIALIST_ARTIST", "SPECIALIST_SCIENTIST"]),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 5)]),
       ("iMilitaryProductionModifier", -5)],
      [("FLAVOR_CULTURE", 5), ("FLAVOR_SCIENCE", 3)],
      "An education for free citizens rather than for a trade: many more great people, research and culture, room for "
      "any number of artists and scientists, and good general schooling. It gives no food, production or gold, and it "
      "trains speakers, not soldiers: military production falls.",
      """The liberal arts were the studies thought fit for a free man, as against the trades by which others earned a
      living. Greek cities of the fourth century BC schooled their young in letters, music and gymnastics and sent the
      ambitious on to teachers of rhetoric such as Isocrates or to Plato's Academy. Roman writers made a list; Varro
      counted nine arts, and in the fifth century Martianus Capella fixed seven: grammar, rhetoric and logic, later
      called the trivium, and arithmetic, geometry, music and astronomy, which Boethius named the quadrivium.
      Cassiodorus and Alcuin carried the scheme into the monastery and cathedral schools, and in the medieval
      university the arts course was the gate to law, medicine and theology. It trained speakers, judges and
      officials rather than craftsmen, and it took years that only the comfortable could spare.""",
      """A classical lyre with a tortoise-shell sound box, two curved arms and seven strings (one for each art).
      Gold and ivory on a dark wine-red ground.""",
      "Written Tradition (Ancient), Martial (Classical) / Religious, Apprenticeship (Medieval)",
      "the peaceful answer to Martial: great people, research and culture, none of Martial's yields and soldiers")

civic("CIVIC_HZ_ACADEMIC_FREEDOM", "Academic Freedom", EDU, "TECH_HZ_RESEARCH_UNIVERSITIES", "INDUSTRIAL", "UPKEEP_MEDIUM", 0,
      [("CommerceModifiers", (0, 7, 2, -3)),
       ("iGreatPeopleRateModifier", 10),
       ("SpecialistExtraCommerces", (0, 1, 0, 0)),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 5)]),
       ("iWarWearinessModifier", 10)],
      [("FLAVOR_SCIENCE", 7)],
      "Universities free to follow their inquiries give the strongest research of their age, more great people and "
      "some research from every specialist. They keep secrets badly and are quick to oppose a war, and they add no "
      "food, production or gold.",
      """In 1810 Prussia opened a university in Berlin on principles drawn up by Wilhelm von Humboldt: professors
      should be free to teach what their inquiries led them to, students free to choose what to study, and teaching
      should grow out of research. Seminars and laboratories, such as the chemical laboratory Justus Liebig ran at
      Giessen from the 1820s, trained students by making them discover something. The freedom had limits; in 1837 the
      king of Hanover dismissed seven Goettingen professors, the brothers Grimm among them, for protesting when he
      set aside the constitution. The model crossed the Atlantic with Johns Hopkins University in 1876. In 1915
      American professors founded an association to defend the principle, and its statement of 1940 tied academic
      freedom to tenure. Free universities proved the most productive in science, and the hardest for governments to
      steer.""",
      """A lit torch held upright: a plain tapering handle and a tall flame. Orange and yellow flame, bronze handle,
      on a dark teal ground.""",
      "Corporate (Renaissance) / Compulsory (Industrial), Propaganda (Atomic)",
      "research at the top instead of Compulsory's broad yields; pays for it in secrecy and war support")

civic("CIVIC_HZ_OPEN_LEARNING", "Open Learning", EDU, "TECH_HZ_OPEN_KNOWLEDGE", "INFORMATION", "UPKEEP_LOW", 0,
      [("PropertyManipulators", [("PROPERTY_EDUCATION", 10)]),
       ("CommerceModifiers", (-2, 4, 2, 0)),
       ("iGreatPeopleRateModifier", 5),
       ("iAIWeight", 6)],
      [("FLAVOR_SCIENCE", 5), ("FLAVOR_CULTURE", 2)],
      "Courses free to anyone raise education faster than any school system of the age, with good research, some "
      "culture and great people, at low upkeep. Free teaching earns no fees, so gold income falls a little.",
      """Britain's Open University received its charter in 1969 and took in its first students, some 24,000 of them,
      in 1971. It asked for no entrance qualifications and taught by post, radio and television. In 2001 the Massachusetts
      Institute of Technology announced that it would publish the materials of its courses on the internet, free to
      all, and in 2002 a UNESCO meeting gave such material the name open educational resources. In the autumn of 2011
      a Stanford course on artificial intelligence offered online drew 160,000 enrolments from 190 countries, and
      about 23,000 people finished it. The massive open online courses that followed reached millions at almost no
      cost for each additional learner. Typically fewer than one in ten who start such a course complete it, and a
      certificate earned alone at a screen still counts for less than a degree.""",
      """A square academic cap (mortarboard) with its tassel, and three curved signal arcs rising from its top.
      Black cap, gold tassel and white arcs on a bright green ground.""",
      "Propaganda (Atomic), Online (Information) / Fast (Nanotech)",
      "wide and cheap beside Online's deep and dear: most education per coin, less research, no gold")

# =================================================================================================================
# LANGUAGE  (live civics switch without anarchy, and so do these; all carry the same attitude block, copied here)
# =================================================================================================================
civic("CIVIC_HZ_SACRED_LANGUAGE", "Sacred Language", LAN, "TECH_HZ_THE_CODEX", "CLASSICAL", "UPKEEP_LOW", 0,
      [("CommerceModifiers", (22, 23, 5, 0)),     # round 11 language ladder (content\r11\DECISIONS_R11.md 1): was 0/3/5/0
       ("iStateReligionHappiness", 1),
       ("iStateReligionGreatPeopleRateModifier", 10),
       ("iAttitudeShareMod", 1),
       ("CivicAttitudeChanges", LANGUAGE_BLOCK)],
      [("FLAVOR_RELIGION", 5), ("FLAVOR_CULTURE", 3)],
      "One learned tongue for worship, law and scholarship brings much gold and research, culture and, with a state "
      "religion, contentment and more great people; rulers who share it think well of each other.",
      """A sacred language is a tongue that nobody learns at a mother's knee but every educated person must master.
      Sanskrit, fixed by the grammar of Panini around the fourth century BC, served courts, priests and poets from
      Afghanistan to Java. Latin outlived Rome by more than a thousand years as the language of the Western Church,
      the law and the lecture hall; Newton still published in it in 1687. The Arabic of the Quran bound scholars from
      Cordoba to Samarkand, and envoys of China, Korea, Japan and Vietnam who shared no speech could converse by
      writing in Classical Chinese. Such a language lets the learned of many peoples and many centuries read one
      another. It also shuts out everyone without years of schooling, so that scripture, statute and science stay in
      the keeping of a few.""",
      """A closed book with a jewelled cover: a gold cross-shaped frame set with five round stones and a metal clasp
      at the side. Gold and deep red book on a dark blue ground.""",
      "Trade Language, Interpreters (Ancient) / Codified (Industrial)",
      "fills the long gap after Interpreters: a step up in gold, research and culture, plus state religion")

civic("CIVIC_HZ_VERNACULAR", "Vernacular Literature", LAN, "TECH_HZ_WOODBLOCK_PRINTING", "MEDIEVAL", "UPKEEP_LOW", 0,
      [("iAIWeight", -7),    # coordinator 2026-11-15, bench r7s6v: 1.8-1.9 x the best live Language civic (10 / 30 cities) -> about 1.25 x
       ("CommerceModifiers", (25, 26, 5, 0)),     # round 11 language ladder (decision 6.4; decision 1: 24/26): was 1/2/5/0
       ("iCivicHappiness", 1),
       ("iGreatPeopleRateModifier", 5),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 3)]),
       ("CivicAttitudeChanges", LANGUAGE_BLOCK)],
      [("FLAVOR_CULTURE", 6), ("FLAVOR_GROWTH", 1)],
      "Books in the language people speak bring much culture, happier cities, wider schooling and more great people. "
      "Gold and research gain more than under a sacred language.",
      """For centuries serious writing meant a learned tongue: Latin in the West, Classical Chinese in the East,
      Sanskrit in India. Writers who chose the speech of the street and the nursery changed who could read. Around
      1010 Murasaki Shikibu wrote the Tale of Genji in Japanese script. Dante defended the common tongue about 1304
      and finished his Comedy in Tuscan by 1321; Chaucer did the same for English. In 1446 King Sejong of Korea
      published an alphabet designed so that ordinary people could learn it in days. Printers found their largest
      market in the vernacular: the plays and novels of Yuan and Ming China, and Luther's German New Testament of
      1522, which sold out within three months. Shared books made dialects into national languages, and readers into publics
      that rulers and churches had to reckon with.""",
      """A white goose-quill pen standing in a squat black inkpot, the tip of the feather curling. White and black on
      a warm yellow ground.""",
      "Interpreters (Ancient) / Codified (Industrial)",
      "the popular answer to Sacred Language: culture, happiness and schooling for the many, and a little more for scholars and traders")

civic("CIVIC_HZ_MULTILINGUALISM", "Multilingualism", LAN, "TECH_MINORITY_RIGHTS", "ATOMIC", "UPKEEP_MEDIUM", 0,
      [("iAIWeight", -17),   # coordinator 2026-11-15, bench r7s6v: 2.4-2.5 x the best live Language civic in the Information era -> about 1.2 x
       ("CommerceModifiers", (47, 47, 8, 0)),     # round 11 language ladder (decision 6.4; decision 1: 41/41): was 4/4/8/0
       ("iCivicHappiness", 2),
       ("iForeignTradeRouteModifier", 15),
       ("iNumCitiesMaintenanceModifier", 5),
       ("CivicAttitudeChanges", LANGUAGE_BLOCK)],
      [("FLAVOR_CULTURE", 5), ("FLAVOR_GROWTH", 2)],
      "Several official languages keep every community content and bring much culture and richer foreign trade. "
      "Gold and research gain more than under a world language, but working in many languages raises the maintenance "
      "of every city.",
      """Most states have pressed one language on all their people. A few have given several equal standing. The Swiss
      federal constitution of 1848 named German, French and Italian national languages, and Romansh joined them in
      1938. Canada's Official Languages Act of 1969 obliged the federal government to serve citizens in English or
      French. India redrew its states along language lines in 1956 and lists twenty-two languages in its
      constitution, and South Africa's constitution of 1996 recognised eleven. The European Union began in 1958 with
      four official languages and now works in twenty-four, at a cost in translation and interpreting of about a
      billion euros a year. The price is paid in money and in slower business. What it buys is the loyalty of people
      who are not asked to give up their own speech to be full citizens.""",
      """Three overlapping speech bubbles of the same size, one red, one blue, one yellow, their tails pointing
      different ways. On a white ground.""",
      "Codified (Industrial), World Language (Atomic) / Universal Translator (Nanotech)",
      "the next step after World Language: content minorities, culture and foreign trade on top of more commerce")

# =================================================================================================================
# IMMIGRATION  (live civics switch without anarchy: so do these)
# =================================================================================================================
civic("CIVIC_HZ_RESIDENT_ALIENS", "Resident Aliens", IMM, "TECH_HZ_CITIZENSHIP", "CLASSICAL", "UPKEEP_LOW", 0,
      [("iAIWeight", -1),
       ("CommerceModifiers", (4, 0, 0, 0)),
       ("YieldModifiers", (0, 3, 0)),
       ("SpecialistValids", ["SPECIALIST_MERCHANT"]),
       ("PropertyManipulators", [("PROPERTY_CRIME", 2), ("PROPERTY_DISEASE", 2)])],
      [("FLAVOR_GOLD", 4), ("FLAVOR_PRODUCTION", 2)],
      "Foreigners may settle, work and pay tax without becoming citizens: more gold and production and room for any "
      "number of merchants. With them come some crime and disease, though less than under open borders.",
      """Athens let foreigners settle but not join the citizen body. A metic, one who had changed his home, had to
      register in a district, name a citizen as his sponsor and pay a poll tax of twelve drachmas a year, six for a
      woman on her own. He served in the army or rowed in the fleet, paid the special war levies and could be sold
      into slavery for posing as a citizen. He could not vote, hold office or, without a special grant, own land or a
      house. Metics ran much of the city's trade, banking and manufacture: the shield workshop of the family of
      Cephalus, whose son was the orator Lysias, was the largest known in Athens. A census taken under Demetrius of
      Phalerum, about 317 BC, counted ten thousand of them beside twenty-one thousand citizens. Xenophon urged the
      city to attract more, for the revenue.""",
      """An Athenian silver coin seen flat on: a standing owl with large round eyes facing the viewer and a small
      olive sprig beside it. Silver on a dark olive-green ground.""",
      "Open Borders, Closed Borders (Classical) / Secured Borders (Industrial)",
      "the middle road between Open and Closed Borders: taxes and craftsmen, half the crime and disease, no trade routes")

civic("CIVIC_HZ_SETTLER_CHARTERS", "Settler Charters", IMM, "TECH_HZ_FULL_RIGGED_SHIPS", "RENAISSANCE", "UPKEEP_MEDIUM", 0,
      [("UnitCombatProductionModifiers", [("UNITCOMBAT_SETTLER", 20)]),
       ("iDistanceMaintenanceModifier", -10),
       ("iPopulationgrowthratepercentage", -10),
       ("CommerceModifiers", (-2, 0, 0, 0))],
      [("FLAVOR_GROWTH", 6)],
      "Companies and proprietors people new lands at their own cost: settlers are trained faster, distant cities cost "
      "less and all cities grow faster. The profits go to the charter holders, so the treasury earns a little less.",
      """Crowns that claimed more land overseas than they could people handed the task to others. Portugal granted
      Madeira from 1440, and Brazil in 1534, as hereditary captaincies whose holders had to bring settlers and
      defend them at their own cost. England chartered companies and proprietors: the Virginia Company in 1606,
      Massachusetts Bay in 1629, Maryland for Lord Baltimore in 1632, Pennsylvania for William Penn in 1681. From 1618
      Virginia gave fifty acres for every person a planter carried over, and the Dutch West India Company offered
      great estates to any patroon who settled fifty colonists. Many who came were indentured servants, bound for some
      years to repay their passage. The system cost the treasury little and filled a coast with towns; it also left
      colonies in the habit of governing themselves.""",
      """A rolled parchment charter, partly unrolled, with a large red wax seal hanging from it on a ribbon. Parchment
      and red on a navy ground.""",
      "Open Borders, Closed Borders (Classical) / Secured Borders (Industrial)",
      "fills the Medieval-Renaissance gap: the coloniser's choice (settlers, distance, growth); gold goes to the proprietors")

civic("CIVIC_HZ_GUEST_WORKERS", "Guest Workers", IMM, "TECH_HZ_CONTAINERIZATION", "ATOMIC", "UPKEEP_MEDIUM", 0,
      [("YieldModifiers", (0, 6, 0)),
       ("iWorkerSpeedModifier", 15),
       ("iPopulationgrowthratepercentage", -10),
       ("iCivicHappiness", -1),
       ("PropertyManipulators", [("PROPERTY_CRIME", 3)])],
      [("FLAVOR_PRODUCTION", 6), ("FLAVOR_GROWTH", 2)],
      "Labour invited for a term gives much production, faster workers and faster growth. People without rights or "
      "roots make cities less happy and more lawless.",
      """A guest worker is invited for a job and a term, not for good. The United States brought in Mexican farm hands
      under the Bracero agreements from 1942 to 1964, some 4.6 million contracts in all. West Germany signed its first
      recruitment treaty with Italy in 1955 and others with Spain, Greece and Turkey by 1961; in 1964 the millionth
      arrival was welcomed at Cologne with a gift of a moped. Workers were meant to rotate home after a year or two.
      Employers preferred to keep trained hands, and families followed. When recruitment stopped in November 1973
      about 2.6 million foreign workers were in the country, and most stayed. The Swiss writer Max Frisch had seen it
      in 1965: the country called for labour, he wrote, and people came.""",
      """A worn cardboard suitcase with two leather straps and a string-tied handle, standing upright. Brown suitcase
      on a pale grey ground.""",
      "Secured Borders (Industrial) / Skilled Workers (Atomic)",
      "raw production and growth now, unrest later; Skilled Workers gives all-round yields, order and slower growth")

civic("CIVIC_HZ_RIGHT_OF_ASYLUM", "Right of Asylum", IMM, "TECH_HZ_HUMAN_RIGHTS", "ATOMIC", "UPKEEP_HIGH", 0,
      [("iGreatPeopleRateModifier", 15),
       ("CommerceModifiers", (-2, 3, 6, 0)),
       ("iPopulationgrowthratepercentage", -15)],
      [("FLAVOR_CULTURE", 4), ("FLAVOR_SCIENCE", 2), ("FLAVOR_GROWTH", 2)],
      "The persecuted are taken in: cities grow faster and the newcomers bring great people, culture and research. "
      "Receiving them costs gold and high upkeep.",
      """The fugitive who reached a Greek altar or a medieval church could not lawfully be dragged away. States later
      offered refuge as policy: when Louis XIV outlawed Protestant worship in 1685, the Elector of Brandenburg
      answered within weeks with the Edict of Potsdam, and some twenty thousand Huguenots brought their trades to his
      lands. After the First World War the League of Nations issued identity papers, the Nansen passports, to people
      who had lost their state. The Universal Declaration of 1948 named the right to seek asylum from persecution, and
      the Refugee Convention signed at Geneva on 28 July 1951 made its core binding: no one may be returned to a
      country where life or freedom is threatened for reasons of race, religion, nationality, social group or
      political opinion. A Protocol of 1967 extended it to the whole world.""",
      """An open doorway in a dark wall with warm yellow light spilling out across a stone doorstep. Yellow light on
      a deep indigo ground.""",
      "Secured Borders (Industrial), Skilled Workers (Atomic) / Virtual Citizenship (Nanotech)",
      "people, talent and culture instead of Skilled Workers' yields; costs gold and high upkeep")

# =================================================================================================================
# AGRICULTURE
# =================================================================================================================
civic("CIVIC_HZ_PASTORALISM", "Pastoralism", AGR, "TECH_HZ_DAIRYING", "ANCIENT", "UPKEEP_LOW", 1,
      [("iAIWeight", -15),   # coordinator 2026-11-15, bench r7s6v: 2.8-3.6 x the best live Agriculture civic in the Classical era -> about 1.2-1.3 x
       ("ImprovementYieldChanges", [("IMPROVEMENT_PASTURE", (1, 0, 1)), ("IMPROVEMENT_NOMADIC_HERD", (1, 0, 1))]),
       ("iExtraHealth", 1),
       ("UnitCombatProductionModifiers", [("UNITCOMBAT_MOUNTED", 20)]),
       ("iPopulationgrowthratepercentage", 30)],
      [("FLAVOR_MILITARY", 3), ("FLAVOR_GROWTH", 2)],
      "Herds come before fields: every pasture and nomadic herd yields more food and commerce, people are healthier "
      "and mounted units are trained faster. Grass feeds fewer people than grain, so cities grow slowly.",
      """Pastoral peoples live from herds rather than fields and move with the seasons to find grass and water. Sheep,
      goats and cattle were tamed in the Near East some ten thousand years ago; the larger change came when people
      learned to take milk, wool and pulling power from living animals rather than meat from dead ones. Pottery
      strainers from Poland about 7,000 years old still carry traces of milk fat from cheese making. Around 3300 BC
      the Yamnaya herders of the steppe north of the Black Sea took to wagons and spread across Europe and Asia.
      Herding uses land too dry, cold or steep for the plough, and a herd is wealth that walks. It feeds far fewer
      people on the same ground than farming does, and herders and farmers have quarrelled over pasture and water ever
      since.""",
      """The head of a long-horned ox seen from the front, with wide lyre-shaped horns. White and red-brown hide on a
      grass-green ground.""",
      "Smallholding (Ancient) / Agricultural Guilds (Medieval)",
      "the herders' alternative to Smallholding: rich pastures, health and horsemen, even slower growth")

civic("CIVIC_HZ_OPEN_FIELDS", "Open-Field System", AGR, "TECH_HZ_HORSE_COLLAR", "MEDIEVAL", "UPKEEP_LOW", 1,
      [("ImprovementYieldChanges", [("IMPROVEMENT_FARM", (1, 0, 0))]),
       ("YieldModifiers", (2, 0, 0)),
       ("CommerceModifiers", (0, -2, 0, 0)),
       ("iImprovementUpgradeRateModifier", -5)],
      [("FLAVOR_GROWTH", 6)],
      "Villages plough in common and rotate their crops: every farm yields more food and food rises everywhere. "
      "Nothing changes without the whole village's consent, so research and the growth of improvements slow down.",
      """Across the plains of northern Europe from the early Middle Ages, villages farmed their arable as two or
      three great unfenced fields. Each household held narrow strips scattered through all of them, so that everyone
      shared the good soil and the bad. In the three-field form one field carried wheat or rye sown in autumn, the
      second barley, oats or peas sown in spring, and the third lay fallow, in a rotation that cropped two-thirds of
      the land each year instead of half. The heavy plough and its team of up to eight oxen were more than one family
      could keep, so neighbours ploughed together, and the village court fixed the days for sowing, harvest and
      turning the animals onto the stubble. The system spread risk and bound everyone to the common timetable. Laxton
      in Nottinghamshire still farms this way.""",
      """A field seen from above, divided into three broad bands of narrow parallel strips: one green, one golden,
      one bare brown fallow. No fences. Green, gold and brown.""",
      "Smallholding (Ancient), Agricultural Guilds (Medieval) / Private Owned (Renaissance)",
      "food from every farm instead of Agricultural Guilds' commerce and trade; slow to change")

civic("CIVIC_HZ_IMPROVING_LANDLORDS", "Improving Landlords", AGR, "TECH_HZ_SELECTIVE_BREEDING", "RENAISSANCE", "UPKEEP_MEDIUM", 1,
      [("YieldModifiers", (5, 3, 2)),
       ("ImprovementYieldChanges", [("IMPROVEMENT_PASTURE", (1, 0, 1))]),
       ("iImprovementUpgradeRateModifier", 15),
       ("iPopulationgrowthratepercentage", -10),
       ("iCivicHappiness", -1)],
      [("FLAVOR_GROWTH", 4), ("FLAVOR_GOLD", 2), ("FLAVOR_PRODUCTION", 1)],
      "Enclosed farms, new rotations and pedigree stock raise food, production and commerce, make pastures richer, "
      "speed growth and let improvements mature faster. The dispossessed are unhappy in every city.",
      """In eighteenth-century Britain landowners began to treat farming as a business to be improved. Jethro Tull
      built a seed drill in 1701. Viscount Townshend spread the Norfolk rotation of wheat, turnips, barley and clover,
      which fed the soil and the stock at once and did away with the fallow year. Robert Bakewell of Dishley bred
      sheep and cattle to a plan and hired out his rams for high fees, and Thomas Coke drew crowds to his sheep
      shearings at Holkham. Improvement needed compact, fenced farms. Between 1604 and 1914 more than 5,200 Acts of
      Parliament enclosed some 6.8 million acres of open field and common. Yields and rents rose and the country fed
      its growing towns. Cottagers who lost their grazing and gathering rights became hired labourers or left for the
      factories.""",
      """A fat prize sheep in profile on short legs, in the manner of an eighteenth-century livestock portrait, with
      a clipped hedge line behind it. Cream fleece on a green ground.""",
      "Agricultural Guilds (Medieval) / Private Owned, Incentivized (Renaissance)",
      "stock, enclosure and faster improvements with unhappy commoners; Private Owned is the contented, commercial version")

civic("CIVIC_HZ_PRECISION_FARMING", "Precision Farming", AGR, "TECH_HZ_PRECISION_AGRICULTURE", "INFORMATION", "UPKEEP_HIGH", 1,
      [("YieldModifiers", (4, 0, 2)),
       ("ImprovementYieldChanges", [("IMPROVEMENT_FARM", (1, 0, 0)), ("IMPROVEMENT_VERTICAL_FARM", (1, 0, 0))]),
       ("PropertyManipulators", [("PROPERTY_WATER_POLLUTION", -8)]),
       ("BuildingProductionModifiers", [("BUILDING_PRECISION_FARM", 20)]),
       ("iNumCitiesMaintenanceModifier", 5)],
      [("FLAVOR_GROWTH", 5), ("FLAVOR_SCIENCE", 2)],
      "Every patch of soil is farmed by its own data: more food and commerce, richer farms, cleaner water and "
      "quickly built precision farms. The machinery is costly: upkeep is high and every city costs a little more to "
      "maintain.",
      """A field is not uniform; soil, slope and moisture change every few metres. Precision farming treats each patch
      according to its own needs. Its tools arrived in the 1990s: yield monitors on combine harvesters from 1992, and
      satellite positioning that let a machine know where it stood. After the Global Positioning System's civilian
      signal was freed of deliberate error in May 2000 a receiver could fix its position to within a few metres, and
      with ground correction signals tractors could steer themselves to within a few centimetres. Maps of yield, soil
      samples and images from satellites and drones tell a sprayer to change its rate as it travels, putting
      seed, fertiliser and water only where they pay. Farms save fuel and chemicals and spill less into streams. The
      machines and the data are costly, which favours the largest farms, and one operator can work land that once
      employed many.""",
      """A map pin (teardrop marker with a round hole) standing on a field of straight green and yellow crop rows
      seen from above. White pin on green and yellow.""",
      "State Owned, Organic Farming (Atomic) / Lab Grown Food (Nanotech)",
      "fills the Information step: output and clean water from data; none of Organic Farming's health and happiness")

# =================================================================================================================
# GARBAGE  (live civics switch without anarchy, and so do these; all carry the same attitude block, copied here)
# =================================================================================================================
civic("CIVIC_HZ_NIGHT_SOIL", "Night Soil Collection", GAR, "TECH_HZ_TERRACE_FARMING", "ANCIENT", "UPKEEP_LOW", 0,
      [("YieldModifiers", (2, 0, 0)),
       ("PropertyManipulators", [("PROPERTY_WATER_POLLUTION", -2), ("PROPERTY_DISEASE", 2)]),
       ("CivicAttitudeChanges", GARBAGE_BLOCK)],
      [("FLAVOR_GROWTH", 4)],
      "The city's waste goes to the fields: more food and cleaner water at low upkeep. The parasites go round with "
      "it, so disease rises in every city.",
      """In the cities of China and Japan human waste was not a nuisance but a commodity. Collectors carried it out
      each morning in buckets and boats and sold it to farmers, who composted it and fed it to their fields. In Edo
      the landlord of a tenement owned the contents of its privy, and farmers paid for the right to empty it in cash
      or vegetables. The American agronomist F. H. King recorded in 1911 that a contractor had paid Shanghai's foreign
      settlement 31,000 dollars in gold for one year's right to collect 78,000 tons. Canoes did the same service on the
      canals of Aztec Tenochtitlan. The practice kept streets and rivers cleaner than those of Europe and kept land
      fertile for forty centuries. It also passed worms and other parasites from gut to field and back.""",
      """Two lidded wooden buckets hanging from the ends of a bamboo shoulder pole, seen from the side. Brown wood
      and yellow bamboo on a pale green ground.""",
      "Burn Garbage (Prehistoric), Waste to Sea (Ancient) / Landfills (Classical)",
      "the only early disposal that gives something back (food, clean water); its price is disease")

civic("CIVIC_HZ_RAG_AND_BONE", "Rag-and-Bone Trade", GAR, "TECH_HZ_SPINNING_WHEEL", "MEDIEVAL", "UPKEEP_LOW", 0,
      [("iAIWeight", -4),
       ("YieldModifiers", (0, 2, 0)),
       ("CommerceModifiers", (2, 0, 0, 0)),
       ("BuildingProductionModifiers", [("BUILDING_PAPER_MAKER", 20), ("BUILDING_SOAP_MAKER", 20)]),
       ("PropertyManipulators", [("PROPERTY_DISEASE", 1)]),
       ("CivicAttitudeChanges", GARBAGE_BLOCK)],
      [("FLAVOR_PRODUCTION", 3), ("FLAVOR_GOLD", 2)],
      "Scavengers sell what the city throws away: a little more production and gold, and paper makers and soap makers "
      "are built faster. The trade is filthy, and disease rises a little.",
      """Until wood pulp took over in the mid nineteenth century, paper was made from worn-out linen and cotton, and
      every mill depended on people who went from door to door for rags. The same collectors took bones for the glue
      boilers, button makers and fertiliser works, old iron for the founders, and ash and cinders for brickmakers.
      Paris had thousands of licensed chiffonniers, who fought the prefect Eugene Poubelle when he ordered rubbish
      into closed bins in 1883 and 1884. In London Henry Mayhew described the bone-grubbers, rag-gatherers and dustmen
      in 1851 and reckoned how little each earned. Rags were so short that several governments forbade their export. Almost nothing a
      city threw away was wasted, and the people who lived by sorting it worked in filth and counted among the
      poorest of all.""",
      """A patched hessian sack, bulging, with coloured rags spilling from its mouth and one long bone sticking out.
      Dull brown sack, faded red and blue rags, white bone, on a grey ground.""",
      "Landfills (Classical) / Waste Exportation, Waste Importation (Renaissance)",
      "fills the Medieval gap: waste as raw material (production, gold, paper and soap); a little disease")

# =================================================================================================================
# FOREIGN AFFAIRS  (the new category; the default comes FIRST and carries no effect, no upkeep, no anarchy weight)
# =================================================================================================================
civic("CIVIC_HZ_ISOLATION", "Isolation", FOR, "NONE", "PREHISTORIC", None, 0,
      [],
      [],
      "Strangers are kept at a distance: isolation costs nothing and brings nothing, while every other stance in foreign "
      "affairs asks a price for what it gives. States that send gunboats or win hearts abroad resent a closed door.",
      """The simplest foreign policy is to have as little as possible to do with foreigners. Sparta expelled strangers
      from time to time so that they should not corrupt its customs. The first Ming emperor forbade private voyages
      overseas in 1371. Japan's Tokugawa shoguns, between 1633 and 1641, barred their subjects from leaving, expelled
      the Portuguese and confined the Dutch to an island in Nagasaki harbour, an arrangement that held until American
      warships arrived in 1853. Korea was known as the hermit kingdom, and Dr Francia sealed Paraguay from 1814 to
      1840. Isolation spares a people foreign wars, foreign debts and foreign ideas. It also forgoes trade and allies,
      and it lasts only as long as the outside world lacks the will or the ships to force the door.""",
      """A heavy wooden double gate, shut, with iron studs and a thick crossbar, set in a plain stone wall. Dark wood
      and grey stone.""",
      "(default of the new category)",
      "the default: no tag at all, as the engine rules for a new category demand")

# Technology: Slavery, not the plan's Chiefdom (coordinator's decision of 2026-11-14). The game shows one new-civic prompt
# per technology and a new category takes it (CvTeam.cpp:5573-5601), so on Chiefdom the Chiefdom civic would have lost its
# prompt. Slavery (Prehistoric, column 15 beside Chiefdom's 14) carries no live or staged civic and is the technology of
# captives, which this civic takes.
civic("CIVIC_HZ_TRIBUTE", "Tribute", FOR, "TECH_SLAVERY", "PREHISTORIC", "UPKEEP_LOW", 1,
      [("iAIWeight", -3),
       ("iGreatGeneralRateModifier", 5),
       ("iMilitaryProductionModifier", 5),
       ("CommerceModifiers", (1, 0, 0, 0)),
       ("CapitalCommerceModifiers", (3, 0, 0, 0)),
       ("iNationalCaptureProbabilityModifier", 10),
       ("iForeignTradeRouteModifier", -15),
       ("iAttitudeShareMod", -1)],
      [("FLAVOR_MILITARY", 6), ("FLAVOR_GOLD", 2)],
      "The weak pay the strong: more great generals, faster military production, gold above all in the capital, and "
      "more captives. Foreign trade suffers, rival overlords distrust each other, and the peaceful policies resent "
      "takers of tribute.",
      """Tribute is what the weak pay the strong to be left alone. The kings of Assyria listed it in their annals city
      by city, and the Black Obelisk of Shalmaneser III, carved about 825 BC, shows Jehu of Israel, or his envoy, on
      his knees while porters bring silver and gold. Athens turned the dues of its allies, first assessed, Thucydides
      says, at 460 talents, into the revenue of an empire. The English bought off the Danes with ten thousand pounds of silver in 991 and with ever
      larger sums afterwards. The Aztec Triple Alliance left conquered towns their own rulers so long as the loads of
      cloth, cacao and feathers recorded in the Codex Mendoza arrived on time. Tribute fills a treasury without the
      cost of governing. It holds only while the payer is afraid, and each demand has to be backed by the threat of a
      new campaign.""",
      """A shallow tray piled with silver ring ingots and bars, seen slightly from above. Silver on a dark crimson
      ground.""",
      "(none; first step above the default)",
      "the early conqueror's stance: generals, arms, captives and capital gold; poor foreign trade")

civic("CIVIC_HZ_MARRIAGE_ALLIANCES", "Marriage Alliances", FOR, "TECH_MONARCHY", "ANCIENT", "UPKEEP_LOW", 1,
      [("iWarWearinessModifier", -20),
       ("CommerceModifiers", (-1, 0, 3, 1)),
       ("BuildingHappinessChanges", [("BUILDING_PALACE", 1)]),
       ("CivicAttitudeChanges", [("CIVIC_HZ_MARRIAGE_ALLIANCES", 2, A + "MARRIAGE")])],
      [("FLAVOR_CULTURE", 5), ("FLAVOR_RELIGION", 2)],
      "Peace sealed by weddings lowers war weariness, adds culture and a little espionage and gladdens the palace "
      "city, and rulers so allied think well of each other. Dowries and gifts cost a little gold.",
      """Rulers have always sealed their bargains with weddings. The Amarna letters, from about 1350 BC, show the
      kings of Mitanni and Babylon sending daughters to the pharaoh and haggling over the gold that came back.
      Ramesses II married a Hittite princess thirteen years after his treaty with her father. From 198 BC the Han
      emperors bought quiet on the northern frontier by sending brides and silk to the rulers of the Xiongnu. The
      house of Habsburg gained Burgundy by a marriage in 1477, Spain by another in 1496 and the crowns of Bohemia and
      Hungary through a double betrothal in 1515, so that it was said: let others make war; you, happy Austria,
      marry. A marriage binds only while the kin agree, and every wedding plants a claim that grandchildren may go to
      war to collect.""",
      """Two interlocked gold rings side by side with a small open crown above them. Gold on a deep purple ground.""",
      "(none; with Treaty Diplomacy the Ancient pair)",
      "the dynast's peace: low war weariness, court culture, kin among rulers; dowries cost gold")

civic("CIVIC_HZ_TREATY_DIPLOMACY", "Treaty Diplomacy", FOR, "TECH_HZ_TREATIES", "ANCIENT", "UPKEEP_MEDIUM", 1,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 10),
       ("BuildingProductionModifiers", [("BUILDING_AMBASSADORS_HOUSE", 20)]),
       ("iWarWearinessModifier", 10),
       ("CivicAttitudeChanges", [("CIVIC_HZ_TREATY_DIPLOMACY", 1, A + "TREATY"), ("CIVIC_HZ_SOFT_POWER", 1, A + "SOFT"),
                                 ("CIVIC_HZ_TRIBUTE", -1, A + "TRIBUTE"), ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -1, A + "GUNBOAT")])],
      [("FLAVOR_GOLD", 5), ("FLAVOR_GROWTH", 2)],
      "Sworn and archived treaties give safe passage: an extra trade route, richer foreign trade and quickly built "
      "ambassador's houses, and treaty keepers trust each other while distrusting takers of tribute and senders of "
      "gunboats. A people used to peace wearies quickly of war.",
      """A treaty is a promise between rulers set down in words, sworn before the gods and kept where it can be
      consulted. Clay tablets from Ebla in Syria preserve one made with a neighbouring city about 2350 BC. The best
      known is the peace that Ramesses II of Egypt and Hattusili III of the Hittites concluded in 1259 BC, some
      fifteen years after their armies met at Kadesh. It survives in both versions: carved in Egyptian on temple
      walls at Karnak, and written in Akkadian, the diplomatic language of the age, on tablets found in the Hittite
      capital. The kings promise not to attack each other, to send help against a third enemy and to return each
      other's fugitives, and a thousand gods of each land are called to witness. A copy hangs today at the
      headquarters of the United Nations.""",
      """An upright rectangular silver tablet engraved with fine horizontal lines of text, with two round seal
      impressions side by side at its foot (the Egyptian-Hittite treaty was sent on a silver tablet). Silver on a dark
      blue ground.""",
      "(none; with Marriage Alliances the Ancient pair)",
      "the early trader's stance: a trade route and foreign trade; a peace-minded people (war weariness up)")

civic("CIVIC_HZ_BALANCE_OF_POWER", "Balance of Power", FOR, "TECH_HZ_LAW_OF_NATIONS", "RENAISSANCE", "UPKEEP_HIGH", 1,
      [("iAIWeight", -2),
       ("CommerceModifiers", (0, 0, 0, 5)),
       ("iGreatGeneralRateModifier", 10),
       ("iMilitaryProductionModifier", 5),
       ("iWarWearinessModifier", -10),
       ("iForeignTradeRouteModifier", -10),
       ("CivicAttitudeChanges", [("CIVIC_HZ_TRIBUTE", -1, A + "HEGEMON"), ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -1, A + "HEGEMON")])],
      [("FLAVOR_ESPIONAGE", 6), ("FLAVOR_MILITARY", 3)],
      "Watchful diplomacy keeps any rival from mastering the rest: strong espionage, more great generals, faster "
      "military production and less war weariness. Embassies and standing forces make the upkeep high, and constant "
      "rivalry hurts foreign trade.",
      """After the Peace of Lodi in 1454 the five chief states of Italy, Milan, Venice, Florence, Naples and the
      Papacy, kept one another in check for forty years, each ready to join the others against whichever grew too
      strong. To watch their rivals they began to keep ambassadors permanently at foreign courts, a habit that spread
      across Europe. The principle was written into the peace made at Utrecht in 1713, which speaks of securing the
      peace of Christendom by an equal balance of power. Britain made it a rule to side against the strongest state on
      the Continent, against Louis XIV and then Napoleon, and the Congress of Vienna rebuilt Europe on it in 1815. The
      system prevented any one empire from mastering the rest. It did so by constant vigilance, shifting alliances,
      tariff walls and frequent limited wars.""",
      """A brass balance scale with a central pillar and two hanging pans exactly level, a small crown in each pan.
      Brass and gold on a dark green ground.""",
      "(none; the only Renaissance stance)",
      "the small state among big ones: spies, generals and steady nerves; dear, and bad for foreign trade")

civic("CIVIC_HZ_GUNBOAT_DIPLOMACY", "Gunboat Diplomacy", FOR, "TECH_IMPERIALISM", "INDUSTRIAL", "UPKEEP_HIGH", 1,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 20),
       ("UnitCombatProductionModifiers", [("UNITCOMBAT_STEAM_SHIPS", 20), ("UNITCOMBAT_DIESEL_SHIPS", 20)]),
       ("iMilitaryProductionModifier", 10),
       ("iWarWearinessModifier", 10),
       ("CivicAttitudeChanges", [("CIVIC_HZ_ISOLATION", -1, A + "CLOSED"), ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -1, A + "RIVAL")])],
      [("FLAVOR_MILITARY", 7), ("FLAVOR_GOLD", 3)],
      "A warship in the harbour makes the argument: an extra trade route, much richer foreign trade, faster steam and "
      "diesel warships and faster military production. War weariness rises, upkeep is high, and most other policies "
      "resent it.",
      """In July 1853 Commodore Matthew Perry anchored four American warships, two of them steamers, in Edo Bay and
      delivered a letter asking Japan to open its ports. He returned the next year with a larger squadron, and the
      Convention of Kanagawa followed in March 1854. Britain had already shown the method: the Treaty of Nanjing,
      signed aboard a warship in 1842, opened five Chinese ports, and in 1850 Lord Palmerston blockaded Greece
      chiefly over the claims of one British subject. In 1896 a bombardment of thirty-eight minutes settled the succession
      in Zanzibar. A gunboat sent to Agadir in 1911 nearly started a European war. The method is cheap when it works,
      since a threat costs less than a campaign. It teaches the weak to arm, and it makes enemies of every state that
      fears to be next.""",
      """The black silhouette of a nineteenth-century paddle-wheel steam frigate in profile: three masts, one tall
      funnel with a plume of smoke, a paddle box amidships. Black ship and grey smoke on a pale yellow sky over a
      strip of blue water.""",
      "(none; with Collective Security the Industrial pair)",
      "the naval empire's stance: forced trade and fleets; war weariness, and five other stances resent it")

civic("CIVIC_HZ_COLLECTIVE_SECURITY", "Collective Security", FOR, "TECH_HZ_HUMANITARIAN_LAW", "INDUSTRIAL", "UPKEEP_MEDIUM", 1,
      [("iFreeUnitUpkeepMilitaryPopPercent", 30),
       ("iExpInBorderModifier", 25),
       ("iWarWearinessModifier", -20),
       ("iNationalCaptureResistanceModifier", 15),
       ("iNationalCaptureProbabilityModifier", -15),
       ("CivicAttitudeChanges", [("CIVIC_HZ_COLLECTIVE_SECURITY", 2, A + "PACT"), ("CIVIC_HZ_SOFT_POWER", 1, A + "SOFT"),
                                 ("CIVIC_HZ_TRIBUTE", -2, A + "TRIBUTE"), ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -2, A + "GUNBOAT")])],
      [("FLAVOR_GROWTH", 4), ("FLAVOR_PRODUCTION", 2)],
      "An attack on one is answered by all: more military units kept free of upkeep, more experience for units "
      "fighting at home, far less war weariness, troops that are hard to capture and trust among pact members. "
      "Prisoners are protected, so your own units take fewer captives.",
      """Collective security is the promise that an attack on any member of a league will be treated as an attack on
      all. The Covenant of the League of Nations, in force from 1920, bound its members to defend one another and to
      cut off trade with an aggressor. When Japan seized Manchuria in 1931 and Italy invaded Abyssinia in 1935, the
      great powers would not pay the price, and the League failed. The United Nations Charter of 1945 gave the task to
      a Security Council whose five permanent members can each forbid action. Regional pacts proved firmer. Article 5
      of the North Atlantic Treaty of 1949 declares that an armed attack against one member shall be considered an
      attack against them all; it has been invoked once, on 12 September 2001. The pledge deters only if everyone
      believes it will be kept.""",
      """Three round shields overlapping in a ring so that each covers part of the next, one blue, one white, one
      green, with plain bosses. On a dark grey ground.""",
      "(none; with Gunboat Diplomacy the Industrial pair)",
      "the defender's stance: cheap standing forces, good home defence, steady morale; no captives, nothing for an attacker")

civic("CIVIC_HZ_NON_ALIGNMENT", "Non-Alignment", FOR, "TECH_GLOBALIZATION", "ATOMIC", "UPKEEP_LOW", 1,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 15),
       ("CommerceModifiers", (4, 0, 0, 0)),
       ("iWarWearinessModifier", 15),
       ("iMilitaryProductionModifier", -5),
       ("CivicAttitudeChanges", [("CIVIC_HZ_NON_ALIGNMENT", 1, A + "NONALIGNED"), ("CIVIC_HZ_SOFT_POWER", 1, A + "SOFT"),
                                 ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -1, A + "GUNBOAT")])],
      [("FLAVOR_GOLD", 5), ("FLAVOR_GROWTH", 2)],
      "A friend to all blocs and a member of none: an extra trade route, richer foreign trade and more gold at low "
      "upkeep. With no allies and no taste for war, military production is slower and war weariness high.",
      """In April 1955 delegates of twenty-nine Asian and African states, most of them newly independent, met at
      Bandung in Indonesia and adopted ten principles of peaceful coexistence, a first step toward standing apart from
      Washington and Moscow. In September 1961 Tito of Yugoslavia, Nehru of India, Nasser of Egypt, Nkrumah of Ghana
      and Sukarno of Indonesia gathered twenty-five governments at Belgrade and founded the Non-Aligned Movement,
      which now counts about 120 members. Its principles were respect for sovereignty, non-interference and refusal
      of military blocs.
      Standing between the camps had its uses: India built steel works with Soviet, German and British help at once,
      and Egypt had its high dam at Aswan financed by Moscow after Washington withdrew. A non-aligned state keeps its
      freedom of action and its trade with both sides. It has no ally bound to come when it is attacked.""",
      """A white road running straight up the middle between two solid blocks, a red one on the left and a blue one
      on the right, ending in an arrowhead. White, red and blue.""",
      "(none; with Soft Power the Atomic pair)",
      "the trader's modern stance: route, foreign trade and gold for little upkeep; no arms, no stomach for war")

civic("CIVIC_HZ_SOFT_POWER", "Soft Power", FOR, "TECH_MASS_MEDIA", "ATOMIC", "UPKEEP_MEDIUM", 1,
      [("CommerceModifiers", (3, 3, 8, -5)),
       ("iGreatPeopleRateModifier", 15),
       ("iForeignTradeRouteModifier", 10),
       ("iMilitaryProductionModifier", -5),
       ("CivicAttitudeChanges", [("CIVIC_HZ_SOFT_POWER", 1, A + "SOFT"), ("CIVIC_HZ_ISOLATION", -1, A + "CLOSED")])],
      [("FLAVOR_CULTURE", 8), ("FLAVOR_GOLD", 1)],
      "Others want what you have: much culture, more great people, richer foreign trade, some gold and research, and "
      "the goodwill of every state that follows one of the peaceful policies. An open society keeps few secrets and "
      "arms slowly: espionage and military production fall.",
      """Soft power is the ability to get what one wants by attraction rather than by force or payment. The American
      scholar Joseph Nye gave it the name in 1990, but governments had long worked at it. France founded the Alliance
      Francaise in 1883 to teach its language abroad. Britain began broadcasting to the world in 1932 and set up the
      British Council in 1934. The United States launched the Voice of America in 1942 and the Fulbright exchanges in
      1946, and its films and music travelled further than either. Germany's Goethe-Institut dates from 1951 and
      China's Confucius Institutes from 2004. A country whose universities, songs and way of life are admired finds
      partners more easily and pays less for its aims. Admiration cannot be commanded, however, and it is lost
      quickly when deeds contradict the image.""",
      """An old-fashioned ribbon microphone on a short stand, with three thin sound rings spreading from it. Silver
      microphone and white rings on a magenta ground.""",
      "(none; with Non-Alignment the Atomic pair)",
      "the culture power's stance: culture, great people and admirers; few secrets, slow arms")

civic("CIVIC_HZ_SOLAR_COMPACT", "Solar Compact", FOR, "TECH_HZ_SPACE_LAW", "INFORMATION", "UPKEEP_MEDIUM", 1,
      [("iAIWeight", 2),
       ("iDistanceMaintenanceModifier", -15),
       ("iNumCitiesMaintenanceModifier", -15),
       ("iTradeRoutes", 1),
       ("CommerceModifiers", (0, 5, 0, 0)),
       ("iMilitaryProductionModifier", -10),
       ("CivicAttitudeChanges", [("CIVIC_HZ_SOLAR_COMPACT", 2, A + "COMPACT"), ("CIVIC_HZ_SOFT_POWER", 1, A + "SOFT"),
                                 ("CIVIC_HZ_TRIBUTE", -1, A + "TRIBUTE"), ("CIVIC_HZ_GUNBOAT_DIPLOMACY", -1, A + "GUNBOAT")])],
      [("FLAVOR_SCIENCE", 6), ("FLAVOR_GROWTH", 3)],
      "One treaty for all the worlds: far lower maintenance from distance and from the number of cities, an extra "
      "trade route, more research and trust among the members. Settlements may not arm against each other, so "
      "military production is slower.",
      """The Outer Space Treaty of 1967, modelled on the Antarctic Treaty of 1959, declares space the province of all
      mankind. No state may claim the Moon or any other body, none may station weapons of mass destruction there, and
      all are liable for what they launch. The Moon Agreement of 1979 went further and called the Moon's resources the
      common heritage of mankind, but the states able to reach them declined to ratify it. A Solar Compact is the
      settlement that such law points toward once people live and work beyond Earth: one treaty for all the worlds,
      with open passage, shared rescue and registry, and resources mined under licence rather than conquest. Members
      give up the right to arm their settlements against one another. In return a colony far from home is protected
      by the law rather than by a fleet.""",
      """A small golden sun in the centre with three thin concentric orbit rings, each carrying one small dot, the
      whole enclosed by an open olive wreath. Gold and pale green on a black ground.""",
      "(none; the last stance)",
      "the space power's stance: cheap far-flung empire, trade and science; settlements disarmed")

# ---------------------------------------------------------------------------------------------------------------
# writers
# ---------------------------------------------------------------------------------------------------------------
ORDER = [
    "iAnarchyLength", "Upkeep", "iAIWeight",
    "iGreatPeopleRateModifier", "iGreatGeneralRateModifier", "iStateReligionGreatPeopleRateModifier",
    "iDistanceMaintenanceModifier", "iNumCitiesMaintenanceModifier", "iHomeAreaMaintenanceModifier",
    "iOtherAreaMaintenanceModifier", "iCorporationMaintenanceModifier",
    "iExtraHealth", "iFreeExperience", "iWorkerSpeedModifier", "iImprovementUpgradeRateModifier",
    "iMilitaryProductionModifier", "iFreeUnitUpkeepCivilianPopPercent", "iFreeUnitUpkeepMilitaryPopPercent",
    "iHappyPerMilitaryUnit", "iMaxConscript", "iExpInBorderModifier",
    "iLargestCityHappiness", "iCivicHappiness", "iWarWearinessModifier", "iFreeSpecialist", "iTradeRoutes",
    "bNoForeignTrade", "bNoCorporations", "bNoForeignCorporations", "iCivicPercentAnger",
    "bStateReligion", "bNoNonStateReligionSpread", "iStateReligionHappiness", "iNonStateReligionHappiness",
    "iStateReligionUnitProductionModifier", "iStateReligionBuildingProductionModifier", "iStateReligionFreeExperience",
    "YieldModifiers", "CapitalYieldModifiers", "TradeYieldModifiers", "CommerceModifiers", "CapitalCommerceModifiers",
    "SpecialistExtraCommerces", "SpecialistCommercePercentChanges",
    "Hurrys", "SpecialistValids", "BuildingHappinessChanges", "BuildingHealthChanges", "bUpgradeAnywhere",
    "ImprovementYieldChanges",
    "iRevIdxLocal", "iRevIdxNational", "iRevIdxSwitchTo", "iRevReligiousFreedom", "iRevLaborFreedom",
    "iRevEnvironmentalProtection", "iRevDemocracyLevel", "bCommunism", "bCanDoElection",
    "iNationalCaptureProbabilityModifier", "iNationalCaptureResistanceModifier",
    "FreeSpecialistCounts", "PropertyManipulators", "UnitCombatProductionModifiers",
    "iPopulationgrowthratepercentage", "iAttitudeShareMod", "BuildingProductionModifiers", "UnitProductionModifiers",
    "CivicAttitudeChanges", "iForeignTradeRouteModifier", "Flavors",
]
PAIR = {   # list tag -> (child, type tag, value tag)
    "Hurrys": ("Hurry", "HurryType", "bHurry"),
    "SpecialistValids": ("SpecialistValid", "SpecialistType", "bValid"),
    "BuildingHappinessChanges": ("BuildingHappinessChange", "BuildingType", "iHappinessChange"),
    "BuildingHealthChanges": ("BuildingHealthChange", "BuildingType", "iHealthChange"),
    "BuildingProductionModifiers": ("BuildingProductionModifier", "BuildingType", "iProductionModifier"),
    "UnitProductionModifiers": ("UnitProductionModifier", "UnitType", "iProductionModifier"),
    "UnitCombatProductionModifiers": ("UnitCombatProductionModifier", "UnitCombatType", "iProductionModifier"),
    "FreeSpecialistCounts": ("FreeSpecialistCount", "SpecialistType", "iFreeSpecialistCount"),
    "Flavors": ("Flavor", "FlavorType", "iFlavor"),
}
YIELDS = ("YieldModifiers", "CapitalYieldModifiers", "TradeYieldModifiers")
COMMERCES = ("CommerceModifiers", "CapitalCommerceModifiers", "SpecialistExtraCommerces")
T3, T4, T5, T6 = "\t" * 3, "\t" * 4, "\t" * 5, "\t" * 6


def art_id(c):
    return "hz_civic_" + c["type"][len("CIVIC_HZ_"):].lower()


def tag_xml(tag, v):
    """XML lines (indented for a CivicInfo child) of one effect."""
    o = []
    if tag in YIELDS:
        assert len(v) == 3, tag
        o.append(T3 + "<%s>" % tag)
        o += [T4 + "<iYield>%d</iYield>" % x for x in v]
        o.append(T3 + "</%s>" % tag)
    elif tag in COMMERCES:
        assert len(v) == 4, tag
        o.append(T3 + "<%s>" % tag)
        o += [T4 + "<iCommerce>%d</iCommerce>" % x for x in v]
        o.append(T3 + "</%s>" % tag)
    elif tag in PAIR:
        child, tt, vt = PAIR[tag]
        o.append(T3 + "<%s>" % tag)
        for item in v:
            t, n = (item, 1) if isinstance(item, str) else item
            o += [T4 + "<%s>" % child, T5 + "<%s>%s</%s>" % (tt, t, tt), T5 + "<%s>%d</%s>" % (vt, n, vt), T4 + "</%s>" % child]
        o.append(T3 + "</%s>" % tag)
    elif tag == "ImprovementYieldChanges":
        o.append(T3 + "<ImprovementYieldChanges>")
        for imp, ys in v:
            assert len(ys) == 3
            o += [T4 + "<ImprovementYieldChange>", T5 + "<ImprovementType>%s</ImprovementType>" % imp, T5 + "<ImprovementYields>"]
            o += [T6 + "<iYield>%d</iYield>" % y for y in ys]
            o += [T5 + "</ImprovementYields>", T4 + "</ImprovementYieldChange>"]
        o.append(T3 + "</ImprovementYieldChanges>")
    elif tag == "SpecialistCommercePercentChanges":
        o.append(T3 + "<SpecialistCommercePercentChanges>")
        for sp, cs in v:
            assert len(cs) == 4
            o += [T4 + "<SpecialistCommercePercentChange>", T5 + "<SpecialistType>%s</SpecialistType>" % sp,
                  T5 + "<SpecialistCommercePercents>"]
            o += [T6 + "<iCommercePercent>%d</iCommercePercent>" % x for x in cs]
            o += [T5 + "</SpecialistCommercePercents>", T4 + "</SpecialistCommercePercentChange>"]
        o.append(T3 + "</SpecialistCommercePercentChanges>")
    elif tag == "PropertyManipulators":
        o.append(T3 + "<PropertyManipulators>")
        for prop, n in v:
            o += [T4 + "<PropertySource>",
                  T5 + "<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>",
                  T5 + "<PropertyType>%s</PropertyType>" % prop,
                  T5 + "<GameObjectType>GAMEOBJECT_CITY</GameObjectType>",
                  T5 + "<RelationType>RELATION_ASSOCIATED</RelationType>",
                  T5 + "<iAmountPerTurn>%d</iAmountPerTurn>" % n,
                  T4 + "</PropertySource>"]
        o.append(T3 + "</PropertyManipulators>")
    elif tag == "CivicAttitudeChanges":
        o.append(T3 + "<CivicAttitudeChanges>")
        for cv, n, key in v:
            o += [T4 + "<CivicAttitudeChange>", T5 + "<CivicType>%s</CivicType>" % cv,
                  T5 + "<iAttitudeChange>%d</iAttitudeChange>" % n, T5 + "<Description>%s</Description>" % key,
                  T4 + "</CivicAttitudeChange>"]
        o.append(T3 + "</CivicAttitudeChanges>")
    else:
        assert isinstance(v, int), (tag, v)
        o.append(T3 + "<%s>%d</%s>" % (tag, v, tag))
    return o


def civic_xml(c):
    key = "TXT_KEY_" + c["type"]
    o = ["\t\t<CivicInfo>",
         T3 + "<CivicOptionType>%s</CivicOptionType>" % c["option"],
         T3 + "<Type>%s</Type>" % c["type"],
         T3 + "<Description>%s</Description>" % key,
         T3 + "<Civilopedia>%s_PEDIA</Civilopedia>" % key,
         T3 + "<Strategy>%s_STRATEGY</Strategy>" % key,
         T3 + "<Button>%s</Button>" % (BUTTON % art_id(c)),
         T3 + "<TechPrereq>%s</TechPrereq>" % c["tech"]]
    eff = collections.OrderedDict()
    eff["iAnarchyLength"] = c["anarchy"]
    if c["upkeep"]:
        eff["Upkeep"] = c["upkeep"]
    eff.update(c["eff"])
    if c["flavors"]:
        eff["Flavors"] = c["flavors"]
    unknown = [t for t in eff if t not in ORDER]
    assert not unknown, (c["type"], unknown)
    for tag in ORDER:
        if tag not in eff:
            continue
        v = eff[tag]
        if tag == "Upkeep":
            o.append(T3 + "<Upkeep>%s</Upkeep>" % v)
        elif tag == "iAnarchyLength":
            o.append(T3 + "<iAnarchyLength>%d</iAnarchyLength>" % v)      # written even when 0, as the live file does
        else:
            o += tag_xml(tag, v)
    o.append("\t\t</CivicInfo>")
    return o


def short(c):
    """The effects of a civic on one line (for tables)."""
    names = {"iGreatPeopleRateModifier": "great people %+d%%", "iGreatGeneralRateModifier": "great generals %+d%%",
             "iStateReligionGreatPeopleRateModifier": "state-religion great people %+d%%",
             "iDistanceMaintenanceModifier": "distance maint %+d", "iNumCitiesMaintenanceModifier": "cities maint %+d",
             "iCorporationMaintenanceModifier": "corporation maint %+d", "iExtraHealth": "health %+d",
             "iWorkerSpeedModifier": "workers %+d%%", "iImprovementUpgradeRateModifier": "improvement growth %+d%%",
             "iMilitaryProductionModifier": "military production %+d%%",
             "iFreeUnitUpkeepMilitaryPopPercent": "free military upkeep %+d per 100 pop",
             "iExpInBorderModifier": "XP in own borders %+d%%", "iLargestCityHappiness": "largest cities happy %+d",
             "iCivicHappiness": "happy %+d", "iWarWearinessModifier": "war weariness %+d%%", "iTradeRoutes": "trade routes %+d",
             "iStateReligionHappiness": "state-religion happy %+d",
             "iNationalCaptureProbabilityModifier": "capture chance %+d%%",
             "iNationalCaptureResistanceModifier": "capture resistance %+d%%",
             "iPopulationgrowthratepercentage": "food to grow %+d%%", "iAttitudeShareMod": "same-civic attitude %+d",
             "iForeignTradeRouteModifier": "foreign trade %+d%%", "iAIWeight": "AI weight %+d"}
    o = []
    for tag, v in c["eff"].items():
        if tag.startswith("iRev"):
            continue
        if tag in names:
            o.append(names[tag] % v)
        elif tag in YIELDS:
            o.append({"YieldModifiers": "Y", "CapitalYieldModifiers": "capital Y", "TradeYieldModifiers": "trade Y"}[tag]
                     + " " + "/".join("%d" % x for x in v))
        elif tag in COMMERCES:
            o.append({"CommerceModifiers": "C", "CapitalCommerceModifiers": "capital C",
                      "SpecialistExtraCommerces": "per specialist C"}[tag] + " " + "/".join("%d" % x for x in v))
        elif tag == "Hurrys":
            o.append("gold hurry")
        elif tag == "SpecialistValids":
            o.append("unlimited " + "/".join(s.replace("SPECIALIST_", "").lower() for s in v))
        elif tag in ("BuildingHappinessChanges", "BuildingHealthChanges", "BuildingProductionModifiers"):
            lab = {"BuildingHappinessChanges": "happy", "BuildingHealthChanges": "health", "BuildingProductionModifiers": "build"}[tag]
            pct = "%" if tag == "BuildingProductionModifiers" else ""
            o.append("; ".join("%s %+d%s %s" % (lab, n, pct, b.replace("BUILDING_", "").title().replace("_", " ")) for b, n in v))
        elif tag == "UnitCombatProductionModifiers":
            o.append("; ".join("train %+d%% %s" % (n, u.replace("UNITCOMBAT_", "").lower().replace("_", " ")) for u, n in v))
        elif tag == "ImprovementYieldChanges":
            o.append("; ".join("%s %s" % (i.replace("IMPROVEMENT_", "").lower().replace("_", " "), "/".join("%+d" % y for y in ys))
                               for i, ys in v))
        elif tag == "SpecialistCommercePercentChanges":
            o.append("; ".join("%s commerce %s%%" % (s.replace("SPECIALIST_", "").lower(), "/".join("%d" % x for x in cs)) for s, cs in v))
        elif tag == "PropertyManipulators":
            o.append("; ".join("%s %+d" % (p.replace("PROPERTY_", "").lower().replace("_", " "), n) for p, n in v))
        elif tag == "CivicAttitudeChanges":
            if v is LANGUAGE_BLOCK:
                o.append("attitudes: the live Language block")
            elif v is GARBAGE_BLOCK:
                o.append("attitudes: the live Garbage block")
            else:
                o.append("attitude " + ", ".join("%+d %s" % (n, cv.replace("CIVIC_HZ_", "").title().replace("_", " ")) for cv, n, k in v))
        else:
            raise ValueError(tag)
    return "; ".join(o)


def esc(s):
    assert "&" not in s and "<" not in s and ">" not in s, s
    return s


def write(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    text = "\n".join(lines) + "\n"
    text.encode("ascii")                      # the game font has no other glyphs: fail loudly here
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    return path


def main():
    mod = os.path.join(STAGE, "Modules", "Horizons")
    txt = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons")
    ns = 'xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml"'

    # the Foreign Affairs civics stay together and in table order: the default must be the FIRST entry of its category
    forn = [c for c in CIVICS if c["option"] == FOR]
    assert forn[0]["tech"] == "NONE" and not forn[0]["eff"] and not forn[0]["upkeep"] and forn[0]["anarchy"] == 0
    # the anarchy rule of 2026-11-14 (see the head of the table): like the live civics of the civic's own category
    free = (WEL, EDU, LAN, IMM, GAR)
    for c in CIVICS:
        want = 0 if c is forn[0] or (c["option"] in free and c["type"] != "CIVIC_HZ_BASIC_INCOME") else 1
        assert c["anarchy"] == want, (c["type"], c["anarchy"], want)
    assert all(c["tech"] != "NONE" for c in CIVICS if c is not forn[0])

    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Horizons module, batch TI (round 7 \"Tapestry\"): the new civic category Foreign Affairs. Generated by gen_ti.py. -->",
         "<Civ4CivicOptionInfos %s>" % ns, "\t<CivicOptionInfos>", "\t\t<CivicOptionInfo>",
         "\t\t\t<Type>%s</Type>" % OPTION["type"],
         "\t\t\t<Description>TXT_KEY_%s</Description>" % OPTION["type"],
         "\t\t</CivicOptionInfo>", "\t</CivicOptionInfos>", "</Civ4CivicOptionInfos>"]
    f1 = write(os.path.join(mod, "Horizons_TI_CIV4CivicOptionInfos.xml"), o)

    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Horizons module, batch TI (round 7 \"Tapestry\"): 31 civics in nine existing categories and the ten civics of Foreign Affairs. -->",
         "<!-- Generated by gen_ti.py: change the table there, never this file. The first Foreign Affairs entry (Isolation) is the category's default. -->",
         "<Civ4CivicInfos %s>" % ns, "\t<CivicInfos>"]
    for c in CIVICS:
        o += civic_xml(c)
    o += ["\t</CivicInfos>", "</Civ4CivicInfos>"]
    f2 = write(os.path.join(mod, "Horizons_TI_CIV4CivicInfos.xml"), o)

    texts = collections.OrderedDict()
    texts["TXT_KEY_" + OPTION["type"]] = OPTION["name"]
    texts["TXT_KEY_CIVICOPTION_ABBR_" + OPTION["type"][len("CIVICOPTION_"):]] = OPTION["abbr"]
    for c in CIVICS:
        k = "TXT_KEY_" + c["type"]
        texts[k] = c["name"]
        texts[k + "_PEDIA"] = c["pedia"]
        texts[k + "_STRATEGY"] = c["strategy"]
    for k, v in ATTITUDE_TEXTS.items():
        texts[k] = v
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts.items():
        o += ["\t<TEXT>", "\t\t<Tag>%s</Tag>" % k, "\t\t<English>%s</English>" % esc(v), "\t</TEXT>"]
    o.append("</Civ4GameText>")
    f3 = write(os.path.join(txt, "Horizons_TI_CIV4GameText.xml"), o)

    # The subject label of the ten rows of the new category keeps its first name, "Foreign Policy": the painter started
    # from the file of 2026-11-14 12:23 and the rows stay byte-identical while that work runs. The category was renamed
    # "Foreign Affairs" the same day; the label is a working note for the painter, not game text.
    o = ["id\tkind\tsubject\tbrief"]
    for c in CIVICS:
        o.append("\t".join([art_id(c), "icon", "%s (civic, %s)" % (c["name"], c["option"].replace("CIVICOPTION_HZ_FOREIGN", "Foreign Policy")
                                                                 .replace("CIVICOPTION_", "").title()),
                            "Civic icon, one bold symbol that reads at 48 pixels. " + c["art"]]))
    f4 = write(os.path.join(STAGE, "art_TI.tsv"), o)

    o = ["type\tname\toption\tera\ttech\tupkeep\tanarchy\teffects\tflavors\tbetween\twhy"]
    for c in CIVICS:
        o.append("\t".join([c["type"], c["name"], c["option"], c["era"], c["tech"], (c["upkeep"] or "-").replace("UPKEEP_", ""),
                            str(c["anarchy"]), short(c), " ".join("%s %d" % (f.replace("FLAVOR_", ""), n) for f, n in c["flavors"]),
                            c["between"], c["why"]]))
    f5 = write(os.path.join(HERE, "civics_TI.tsv"), o)

    for f in (f1, f2, f3, f4, f5):
        print("wrote", os.path.relpath(f, STAGE))
    print("civics: %d (%s); texts: %d" % (len(CIVICS), ", ".join("%s %d" % (k.replace("CIVICOPTION_", ""), n) for k, n in
          collections.Counter(c["option"] for c in CIVICS).items()), len(texts)))


if __name__ == "__main__":
    main()
