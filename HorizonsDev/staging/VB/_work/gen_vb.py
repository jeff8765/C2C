# -*- coding: ascii -*-
"""Horizons round 8 "Crescendo", batch VB: 20 civics, two in each of ten live categories (Economy, Welfare, Currency,
Workforce, Education, Language, Immigration, Agriculture, Garbage, Foreign Affairs).

ONE table (CIVICS, plus ATTITUDE_TEXTS) holds every name, number and text. Running this file writes

    staging\\VB\\Modules\\Horizons\\Horizons_VB_CIV4CivicInfos.xml
    staging\\VB\\XML\\GameText\\Modules\\Horizons\\Horizons_VB_CIV4GameText.xml
    staging\\VB\\art_VB.tsv                      (one icon row per civic)
    staging\\VB\\_work\\civics_VB.tsv            (the table in short form, for notes and reports)

    python gen_vb.py      then      python verify_vb.py      (and python compare_vb.py for the AI estimate)

No new category: batch VB writes no CivicOptionInfos file. Shapes of the effect values (positional lists in full):
    scalar tags                                                         int
    YieldModifiers / CapitalYieldModifiers / TradeYieldModifiers        (food, production, commerce)
    CommerceModifiers / CapitalCommerceModifiers                        (gold, research, culture, espionage)
    Hurrys / SpecialistValids                                           [type, ...]
    BuildingHappinessChanges / BuildingHealthChanges / BuildingProductionModifiers      [(type, n), ...]
    ImprovementYieldChanges                                             [(improvement, (food, production, commerce)), ...]
    PropertyManipulators                                                [(property, amount per turn in every city), ...]
    CivicAttitudeChanges                                                [(civic the OTHER player runs, n, reason key), ...]
    Flavors                                                             [(flavor, n), ...]
Engine rules behind every tag: content\\r7\\ENGINE_FACTS_R7_CIVIC.md. Design reasons and sources: notes_VB.md.
"""
import os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = os.path.abspath(os.path.join(HERE, ".."))
BATCH = "VB"
BUTTON = "Art/Interface/Buttons/Horizons/%s.dds"

# ---------------------------------------------------------------------------------------------------------------
# Attitude lines. A line sits on the civic of the AI that FEELS and names the civic of the player who is JUDGED
# (CvPlayerAI.cpp:26923-26947). Reason texts in the live form  %D1_AttitudeChange: "..."  (as batch TI).
# Keys carry VB_ so that they cannot meet another round-8 batch's keys.
# ---------------------------------------------------------------------------------------------------------------
A = "TXT_KEY_CIVIC_ATTITUDE_HZ_VB_"
ATTITUDE_TEXTS = collections.OrderedDict([
    (A + "COMMON_POOL", '%D1_AttitudeChange: "You would hand our claims to a common pool"'),
    (A + "CLAIMS", '%D1_AttitudeChange: "You carve up the common heritage of all"'),
    (A + "SHELTER", '%D1_AttitudeChange: "You too take in those whom the climate drove from home"'),
    (A + "DUMPING", '%D1_AttitudeChange: "You throw your refuse into the sky we all share"'),
    (A + "SKY", '%D1_AttitudeChange: "You share the watch over the sky"'),
    (A + "ALONE", '%D1_AttitudeChange: "You leave the sky to others"'),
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
# what every live Workforce civic of the industrial age carries (Capitalist, Collectivist, Centralized; batch TI's
# Eight-Hour Day and Remote Work too): unlimited scientists / engineers / merchants / doctors and the slavery lines
MODERN_WORK_SPECIALISTS = ["SPECIALIST_SCIENTIST", "SPECIALIST_ENGINEER", "SPECIALIST_MERCHANT", "SPECIALIST_DOCTOR"]
FREE_LABOUR = [("BUILDING_WORLDVIEW_SLAVERY_ACTIVE", -3), ("BUILDING_EFFECT_EMANCIPATION_PROCLAMATION", 1)]

ECO, WEL, CUR, WRK = "CIVICOPTION_ECONOMY", "CIVICOPTION_WELFARE", "CIVICOPTION_CURRENCY", "CIVICOPTION_WORKFORCE"
EDU, LAN, IMM, AGR = "CIVICOPTION_EDUCATION", "CIVICOPTION_LANGUAGE", "CIVICOPTION_IMMIGRATION", "CIVICOPTION_AGRICULTURE"
GAR, FOR = "CIVICOPTION_GARBAGE", "CIVICOPTION_HZ_FOREIGN"

# ANARCHY (coordinator's rule since 2026-11-14, ENGINE_FACTS_R7 / round-7 memory): a new civic takes the weight of the
# live civics of its own category - 1 in Economy, Currency, Workforce, Agriculture and Foreign Affairs (every non-default
# civic of round 7's category has 1), 0 in Welfare, Education, Language, Immigration and Garbage.
ANARCHY = {ECO: 1, CUR: 1, WRK: 1, AGR: 1, FOR: 1, WEL: 0, EDU: 0, LAN: 0, IMM: 0, GAR: 0}

# The CHARTER civic: a passed ForceCivics resolution of the Sol Assembly forces it on EVERY player, NPCs included, before
# the technology test (CvGame.cpp:7687-7690 processVote; CvPlayer.cpp:8553-8556 canDoCivics; verifyCivics 4207-4231
# switches without anarchy). So it has no Upkeep, no effect that needs a technology, no line a civilization without
# space cities pays for (its only negatives sit on space-mining buildings and on players who run Asteroid Homesteading).
CHARTER = "CIVIC_HZ_SOL_COMMONS"

CIVICS = []


def civic(type_, name, option, tech, era, upkeep, eff, flavors, strategy, pedia, art, between, why):
    """One row of THE table.  between = the live civics it was placed between (for the notes);  why = the design."""
    CIVICS.append(collections.OrderedDict([
        ("type", type_), ("name", name), ("option", option), ("tech", tech), ("era", era), ("upkeep", upkeep),
        ("anarchy", ANARCHY[option]), ("eff", collections.OrderedDict(eff)), ("flavors", flavors),
        ("strategy", " ".join(strategy.split())), ("pedia", " ".join(pedia.split())), ("art", " ".join(art.split())),
        ("between", between), ("why", why)]))


# =================================================================================================================
# ECONOMY
# =================================================================================================================
civic("CIVIC_HZ_PEER_PRODUCTION", "Peer Production", ECO, "TECH_HZ_COMMONS_GOVERNANCE", "NANOTECH", "UPKEEP_MEDIUM",
      [("YieldModifiers", (0, 0, 3)),
       ("CommerceModifiers", (-5, 8, 6, 0)),
       ("iGreatPeopleRateModifier", 15),
       ("iCorporationMaintenanceModifier", 20)],
      [("FLAVOR_SCIENCE", 4), ("FLAVOR_CULTURE", 3)],
      """Volunteers who share their work freely raise commerce, research and culture in every city and bring more great
      people.
      Little of it is sold: gold income falls, and corporations cost more to run.""",
      """In 2002 the legal scholar Yochai Benkler named something new: commons-based peer production. His paper
      in the Yale Law Journal, "Coase's Penguin, or, Linux and the Nature of the Firm", asked how thousands of
      volunteers could build an operating system kernel, begun by a Finnish student in 1991, or the Apache web server,
      with no firm to direct them and no market to pay them. Wikipedia, founded in January 2001, became the best-known
      example: an encyclopedia written and corrected by its readers. Peer production works where a task can be cut
      into small pieces, each contribution is cheap to check and the result is shared with all. Elinor Ostrom, awarded
      the Nobel memorial prize in economics in 2009, had shown how communities govern a commons by rules of their own.
      Such work yields knowledge in abundance and little money, and firms that sell the same goods lose their
      market.""",
      """Many small hands placing hexagonal tiles into one shared honeycomb, the last tile glowing. Warm gold tiles and
      pale hands on a deep blue ground.""",
      "Platform Economy (r7, Information) / Post-Scarcity (Transhuman), Habitat Autarky (Stellar)",
      "the open-knowledge economy: research, culture and great people instead of Platform Economy's gold and trade routes")

civic("CIVIC_HZ_ASTEROID_HOMESTEADING", "Asteroid Homesteading", ECO, "TECH_ASTEROID_EXTRACTION", "TRANSHUMAN", "UPKEEP_HIGH",
      [("YieldModifiers", (0, 6, 0)),
       ("ImprovementYieldChanges", [("IMPROVEMENT_ASTEROID_MINE", (0, 1, 1)), ("IMPROVEMENT_LUNAR_MINE", (0, 1, 1)),
                                    ("IMPROVEMENT_MARTIAN_MINE", (0, 1, 1))]),
       ("Hurrys", ["HURRY_GOLD"]),
       ("iAttitudeShareMod", -1),
       ("CivicAttitudeChanges", [("CIVIC_HZ_SOL_COMMONS", -1, A + "COMMON_POOL")])],
      [("FLAVOR_PRODUCTION", 4), ("FLAVOR_GOLD", 3)],
      """What prospectors dig out of an asteroid is theirs to keep: production rises everywhere, every asteroid, lunar
      and Martian mine yields more production and commerce, and gold can buy production. Rivals who stake claims too
      are rivals for the same rocks, and the friends of a common heritage resent it.""",
      """Article II of the Outer Space Treaty of 1967 forbids any nation to appropriate the Moon or other celestial
      bodies. Whether it also forbids owning what is dug out of them was left open until the United States
      answered. Title IV of the Commercial Space Launch Competitiveness Act, signed on 25 November 2015, entitles a
      United States citizen who obtains a resource from an asteroid or from space to possess, own, transport, use and
      sell it. Luxembourg followed with a law of 20 July 2017, the United Arab Emirates in 2019 and Japan in 2021. The
      name recalls the Homestead Act of 1862, which gave American settlers 160 acres of public land for five years of
      work on it. Critics answer that the treaty makes space the province of all mankind, and that letting the first
      to arrive keep the richest rocks breaks its spirit if not its letter.""",
      """A miner's claim stake with a small pennant driven into a grey cratered asteroid, a thin orbit line behind it.
      Rust-red pennant and grey rock on a black ground with a few stars.""",
      "Post-Scarcity (Transhuman) / Habitat Autarky, Swarm Economics (Stellar)",
      "space-mining economy: production and richer space mines; rivalry with other homesteaders and with Sol Commons")

# =================================================================================================================
# WELFARE  (the live civics of this category mostly switch without anarchy: so do these)
# =================================================================================================================
civic("CIVIC_HZ_NATIONAL_INSURANCE", "National Insurance", WEL, "TECH_MODERN_HEALTH_CARE", "ATOMIC", "UPKEEP_HIGH",
      [("iExtraHealth", 2),
       ("iCivicHappiness", 1),
       ("PropertyManipulators", [("PROPERTY_DISEASE", -3)]),
       ("CommerceModifiers", (-4, 0, 0, 0)),
       ("iAIWeight", 3)],
      [("FLAVOR_GROWTH", 4)],
      """Every worker pays in and everyone is covered: every city is healthier and happier and disease recedes. The
      contributions never cover the whole bill, so gold income falls and the upkeep is high.""",
      """In 1942 the economist William Beveridge laid before the British government a report on Social Insurance and
      Allied Services. It named five giants that stood in the way of reconstruction: Want, Disease, Ignorance, Squalor
      and Idleness. Every worker would pay a weekly contribution, and in return everyone would be covered against
      sickness, unemployment, old age and the cost of a funeral, with family allowances and a national health service
      besides. After the war the government enacted it in the National Insurance Act of 1946, and the National Health
      Service began work on 5 July 1948, free at the point of use. Germany had led the way with Bismarck's health
      insurance of 1883, and Britain had taken a first step in 1911. The health service came to be paid for mostly
      from general taxation, and its cost has grown in every decade since.""",
      """A cradle and a walking stick crossed beneath a sheltering arch, one continuous line of cover from the beginning
      of life to its end. White arch and pale wood on a dark green ground.""",
      "Privatized, Socialized (Industrial) / Universal Basic Income (r7, Information)",
      "health and contentment everywhere as flat lines (Socialized gives them per building); gold and a high upkeep")

civic("CIVIC_HZ_LONGEVITY_DIVIDEND", "Longevity Dividend", WEL, "TECH_ANTI_AGING_MEDICINE", "NANOTECH", "UPKEEP_HIGH",
      [("iExtraHealth", 2),
       ("iGreatPeopleRateModifier", 15),
       ("YieldModifiers", (0, 4, 0)),
       ("iPopulationgrowthratepercentage", 5),
       ("iAIWeight", 3)],
      [("FLAVOR_SCIENCE", 3), ("FLAVOR_PRODUCTION", 2)],
      """Public money slows ageing itself: every city is healthier, longer working lives raise production, and great
      people appear more often. The upkeep is high, and an older population grows more slowly.""",
      """In March 2006 four scientists of ageing, S. Jay Olshansky, Daniel Perry, Richard A. Miller and Robert N.
      Butler, argued in The Scientist that medicine was reaching the limits of fighting one disease at a time: cancer,
      heart disease and dementia all rise with age itself. If research could slow the rate of ageing by about seven
      years, they wrote, it would delay all of these diseases together, and the gains in health, savings and
      productive working life would be a longevity dividend for current and future generations. In September of that
      year they took the case to a symposium in Washington, where scientists from many countries signed a statement
      that slowing ageing in humans is scientifically plausible. A society that pays for longer and healthier lives
      keeps the skill and judgement of its elders at work; it also pays pensions for longer, and its population
      grows more slowly.""",
      """An hourglass whose lower bulb is sprouting a green branch with new leaves instead of filling with sand. Pale
      glass, gold sand and fresh green on a deep violet ground.""",
      "Universal Basic Income (r7, Information) / Eco-Friendly (Nanotech), Superhuman (Transhuman)",
      "health, great people and longer working lives; extreme upkeep and slower growth")

# =================================================================================================================
# CURRENCY
# =================================================================================================================
civic("CIVIC_HZ_CLEARING_UNION", "Clearing Union", CUR, "TECH_LUNAR_TRADE", "NANOTECH", "UPKEEP_MEDIUM",
      [("iTradeRoutes", 1),
       ("TradeYieldModifiers", (0, 0, 5)),
       ("CommerceModifiers", (4, 0, 0, 0)),
       ("iForeignTradeRouteModifier", -10),
       ("Hurrys", ["HURRY_GOLD"]),
       ("BuildingProductionModifiers", [("BUILDING_FB4_CISLUNAR_CLEARING_HOUSE", 20)])],
      [("FLAVOR_GOLD", 4), ("FLAVOR_GROWTH", 1)],
      """Trade between Earth and Moon is settled through one clearing house in a common unit: one more trade route in
      every city, more commerce from every route, steady gold income, gold can buy production, and Cislunar Clearing
      Houses are built faster. Foreign routes yield less, because surpluses may not be hoarded.""",
      """From 1941 John Maynard Keynes drafted a plan for the money of the postwar world, published by the British
      government in 1943. Every country would keep an account with an International Clearing Union in a new unit, the
      bancor, and settle its trade through it. Keynes wanted both sides of an imbalance to adjust: a country running
      large deficits would pay charges and might have to devalue, but a country that piled up large surpluses would
      pay charges on them too, so that hoarding could not drain the rest. At Bretton Woods in July 1944 the American
      plan of Harry Dexter White prevailed and the International Monetary Fund was built instead. Keynes's idea lived
      on in Europe: the European Payments Union, from 1950 to 1958, cleared the trade of its members every month and
      settled the balances partly in credit and partly in gold until their currencies became convertible.""",
      """A balance beam whose two pans hold a small blue Earth and a small grey Moon, level with each other, a single
      coin marked with a B at the pivot. Silver and blue on a dark navy ground.""",
      "Credit (Atomic), Digital (Information), Cryptocurrency (r7) / Post-Currency (Transhuman)",
      "domestic and Earth-Moon trade instead of Cryptocurrency's foreign trade; foreign routes weaker")

civic("CIVIC_HZ_WATER_STANDARD", "Water Standard", CUR, "TECH_HZ_COMET_HARVESTING", "TRANSHUMAN", "UPKEEP_HIGH",
      [("CommerceModifiers", (7, 0, 0, 0)),
       ("iPopulationgrowthratepercentage", -10),
       ("BuildingHealthChanges", [("BUILDING_HZ_COMET_CISTERN", 1), ("BUILDING_HZ_ICE_HYDROPONICS_RESERVOIR", 1),
                                  ("BUILDING_FB5_KUIPER_ICE_TERMINAL", 1)]),
       ("Hurrys", ["HURRY_GOLD"])],
      [("FLAVOR_GOLD", 4), ("FLAVOR_GROWTH", 3)],
      """Money is redeemable in stored water: gold income is steady and strong, cities grow faster, and every Comet
      Cistern, Ice-Fed Hydroponics Reservoir and Kuiper Ice Terminal makes its city healthier; gold can buy production.
      The reserve tanks are costly: the upkeep is high.""",
      """In 1937 the investor and economist Benjamin Graham proposed in Storage and Stability that money be backed not
      by gold but by a stored bundle of useful commodities, a modern version of the ever-normal granary of ancient
      China: the state would issue currency when it bought the bundle in a glut and withdraw it when it sold in a
      shortage. Graham carried the plan to the world economy in 1944. In space the most useful commodity is water. It is drink, air and radiation shield for a habitat,
      and split into hydrogen and oxygen it is rocket fuel. Ice lies in the shadowed craters of the Moon's poles, as
      the LCROSS impact confirmed in 2009, and in comets and outer moons. A currency redeemable in stored water, a
      proposal by analogy with Graham's, would keep every habitat supplied, at the price of full tanks that cannot be
      spent.""",
      """A single large water drop with a coin's milled edge around it, a small ice crystal at its centre. Clear blue
      and white on a dark teal ground.""",
      "Post-Currency (Transhuman) / Energy, Knowledge (Stellar)",
      "steady gold and growth, health on the water stores of space cities; extreme upkeep (the reserve)")

# =================================================================================================================
# WORKFORCE
# =================================================================================================================
civic("CIVIC_HZ_COLLECTIVE_BARGAINING", "Collective Bargaining", WRK, "TECH_CONGLOMERATES", "ATOMIC", "UPKEEP_HIGH",
      [("iCivicHappiness", 1),
       ("YieldModifiers", (0, 5, 0)),
       ("iCorporationMaintenanceModifier", 20),
       ("SpecialistValids", MODERN_WORK_SPECIALISTS),
       ("BuildingHappinessChanges", [("BUILDING_LABOR_UNION", 2)] + FREE_LABOUR)],
      [("FLAVOR_PRODUCTION", 3), ("FLAVOR_GROWTH", 2)],
      """Unions and employers settle wages by contract: fewer strikes raise production, every city is happier and a
      Labor Union makes its city happier still. Wages cost more, so corporations are dearer to run.""",
      """The term collective bargaining was first used in 1891 by Beatrice Potter, later Beatrice Webb, for what trade
      unions did when they settled wages and hours for all their members at once instead of each worker alone. In the
      United States the National Labor Relations Act of 1935, the Wagner Act, obliged employers to bargain with a
      union chosen by a majority of their workers and set up a board to enforce it. Sweden's unions and employers
      agreed at Saltsjobaden in 1938 to settle their disputes by negotiation, with as little interference from the
      state as possible. In 1952 the economist John Kenneth Galbraith described organised labour as a countervailing
      power that balanced the strength of the great corporations. Contracts brought predictable wages and fewer
      strikes; they also raised costs and made firms slower to change.""",
      """Two hands, one in a work glove and one in a shirt cuff, both holding the same pen over a single signed
      contract. Dark blue and red on a cream ground.""",
      "Collectivist, Centralized, Eight-Hour Day (r7, Industrial) / Remote Work (r7, Information)",
      "labour peace: production and contentment, the Labor Union; dearer corporations")

civic("CIVIC_HZ_RIGHT_TO_DISCONNECT", "Right to Disconnect", WRK, "TECH_TERRA_COMPUTER", "TRANSHUMAN", "UPKEEP_MEDIUM",
      [("iExtraHealth", 2),
       ("iCivicHappiness", 3),
       ("iCivicPercentAnger", -5),
       ("YieldModifiers", (0, -2, 0)),
       ("CommerceModifiers", (0, -2, 0, 0)),
       ("iAIWeight", 3),
       ("SpecialistValids", MODERN_WORK_SPECIALISTS),
       ("BuildingHappinessChanges", FREE_LABOUR)],
      [("FLAVOR_GROWTH", 3), ("FLAVOR_CULTURE", 2)],
      """No worker, and no mind linked to the network, may be reached outside working hours: every city is healthier
      and happier, and a share of the unrest in every city disappears. The always-connected produce less, so production and research fall a little.""",
      """When the smartphone put the office in every pocket, work began to follow people home. France answered first:
      a law of August 2016 obliged larger employers to agree with their staff on a right to disconnect, from 1
      January 2017. Portugal went further in 2021 and forbade employers to contact workers during their rest period
      except in cases of force majeure. Australia gave employees the right to refuse to monitor, read or answer work
      messages outside their hours unless refusing was unreasonable, in larger firms from 26 August 2024 and in small
      ones a year later. All rest on an older principle, the limited working day. For minds linked to the
      network by implant or upload, the same claim becomes a right to be unreachable: a time in which no employer can
      follow. Societies that honour it are healthier and calmer, and get less out of their always-connected
      workers.""",
      """A glowing network cable with its plug pulled out and resting beside the socket, a small crescent moon above.
      Soft white and silver on a dark indigo ground.""",
      "Automated (Nanotech) / Engineered (Transhuman), Hyperintelligent, Emulated Labor (Stellar)",
      "the humane late-workforce civic: health and happiness, a little less production and research")

# =================================================================================================================
# EDUCATION  (the live civics of this category switch without anarchy: so do these)
# =================================================================================================================
civic("CIVIC_HZ_MASS_HIGHER_EDUCATION", "Mass Higher Education", EDU, "TECH_HZ_BIG_SCIENCE", "ATOMIC", "UPKEEP_HIGH",
      [("CommerceModifiers", (0, 6, 3, 0)),
       ("iGreatPeopleRateModifier", 10),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 10)]),
       ("BuildingProductionModifiers", [("BUILDING_UNIVERSITY", 20)]),
       ("iAIWeight", 3)],
      [("FLAVOR_SCIENCE", 5), ("FLAVOR_CULTURE", 1)],
      """University for the many: research and culture rise in every city, education spreads, great people appear more
      often and universities are built faster. Paying for it all makes the upkeep high.""",
      """Before the Second World War university was for a small minority almost everywhere. The Servicemen's
      Readjustment Act, signed by Franklin Roosevelt on 22 June 1944 and known as the GI Bill, paid tuition and a
      living allowance to returning soldiers; about 2.2 million of them went to college before the programme ended in
      1956. In Britain the Robbins Report of 1963 held that places should be available to all who were qualified by
      ability and attainment and wished to study, and new universities followed. In 1973 the sociologist Martin Trow
      described the passage from elite to mass higher education, when more than fifteen percent of the age group
      enrol, and on to universal access beyond half. Mass universities multiplied research and skilled workers, at a
      cost that states have struggled to carry ever since.""",
      """A mortarboard cap seen from above, multiplied into a long receding row of identical caps. Black caps with gold
      tassels on a crimson ground.""",
      "Compulsory (Industrial), Academic Freedom (r7) / Propaganda (Atomic), Online, Open Learning (r7, Information)",
      "research, culture and education everywhere with no war penalty (Academic Freedom has one); extreme upkeep")

civic("CIVIC_HZ_LIFELONG_LEARNING", "Lifelong Learning", EDU, "TECH_GERONTOCRACY", "GALACTIC", "UPKEEP_HIGH",
      [("iGreatPeopleRateModifier", 25),
       ("CommerceModifiers", (0, 8, 3, 0)),
       ("PropertyManipulators", [("PROPERTY_EDUCATION", 20)]),
       ("iPopulationgrowthratepercentage", 5),
       ("iAIWeight", 3)],
      [("FLAVOR_SCIENCE", 4), ("FLAVOR_CULTURE", 2)],
      """Schooling never ends for citizens who live for centuries: great people appear far more often, research,
      culture and education rise. Places and money go to the old, so the young are fewer and cities grow more
      slowly.""",
      """In 1844 followers of the Danish pastor and poet N. F. S. Grundtvig opened the first folk high school at
      Rodding: a school without examinations where adults came to learn history, poetry, their mother tongue and
      citizenship. Grundtvig held that education was for life, not for a certificate, and folk high schools spread
      to Norway, Sweden and Finland. In 1972 a UNESCO commission chaired by the former French prime minister Edgar
      Faure published Learning to Be, which made lifelong education the master concept of educational policy: every
      person should be able to go on learning throughout life. When citizens live for centuries, as the medicine of
      the far future may allow, schooling that ends in youth leaves most of a life untaught. A state that keeps its
      elders learning gains their accumulated judgement and its greatest minds; it spends less on the young, who
      have fewer places to fill.""",
      """An open book whose pages turn into a spiral staircase climbing upward, a lamp at the top. Old gold and parchment
      on a deep blue ground.""",
      "Instant (Transhuman) / Total Archive, Omniscience (Stellar)",
      "great people from the old: GP +25, research, culture, education; slower growth")

# =================================================================================================================
# LANGUAGE  (the live civics of this category switch without anarchy: so do these; each carries the live block)
# =================================================================================================================
civic("CIVIC_HZ_LANGUAGE_ACADEMIES", "Language Academies", LAN, "TECH_HZ_ENCYCLOPEDISM", "RENAISSANCE", "UPKEEP_MEDIUM",
      [("CommerceModifiers", (31, 32, 6, 0)),     # round 11 language ladder (content\r11\DECISIONS_R11.md 6.4; 1: 26/28): was 0/2/6/0
       ("iDistanceMaintenanceModifier", -10),
       ("CivicAttitudeChanges", LANGUAGE_BLOCK)],  # round 11 language ladder: iCivicHappiness -1 removed
      [("FLAVOR_CULTURE", 5)],
      """A learned academy fixes the standard tongue and its dictionary: gold, research and culture rise, and distant
      cities are cheaper to govern in one language. Speakers of dialects and minority tongues are left behind, but
      the realm reads, writes and counts as one.""",
      """In 1583 a circle of Florentine scholars founded the Accademia della Crusca, the academy of the bran, to sift
      good language from bad, and in 1612 it published the first great dictionary of Italian, built on the Tuscan of
      Dante, Petrarch and Boccaccio. Cardinal Richelieu gave France its Academie francaise in 1635 to make the
      language pure and eloquent; its dictionary first appeared in 1694. The Real Academia Espanola, founded in 1713,
      took the motto "it cleans, fixes and gives splendour" and published its first dictionary between 1726 and 1739.
      A standard tongue let a kingdom be governed, taught and printed alike. It also made every other speech a
      dialect: in 1794 the Abbe Gregoire told the French Convention that the patois must be done away with, and
      Bretons, Basques and Occitans paid for the unity of the realm.""",
      """A heavy closed dictionary standing upright with a laurel sprig across its cover and a quill beside it. Dark green
      leather and gold on a cream ground.""",
      "Vernacular Literature (r7, Medieval) / Codified (Industrial)",
      "gold, research, culture and a united realm (distance maintenance)")

civic("CIVIC_HZ_PLAIN_LANGUAGE", "Plain Language", LAN, "TECH_DIGITIZATION", "INFORMATION", "UPKEEP_MEDIUM",
      [("iNumCitiesMaintenanceModifier", -10),
       ("iCivicHappiness", 1),
       ("CommerceModifiers", (53, 53, 0, 0)),     # round 11 language ladder (decision 6.4; decision 1: 45/45): was 3/3/-3/0 (culture -3 removed)
       ("CivicAttitudeChanges", LANGUAGE_BLOCK)],
      [("FLAVOR_GOLD", 2), ("FLAVOR_GROWTH", 2)],
      """The state must write so that anyone can understand: cities cost less to administer, trust makes every city a
      little happier, and gold and research rise. Learned jargon loses its mystique.""",
      """Official writing tends to grow long, passive and obscure, and those who must obey it pay the price. Sweden
      began to fight this in 1976, when its Ministry of Justice set language experts to work beside its lawyers on
      every new law; a Plain Swedish Group followed in 1993, and the Language Act of 2009 requires the language of the
      public sector to be cultivated, simple and comprehensible. In Britain the Plain English Campaign began in 1979.
      The United States Plain Writing Act, signed on 13 October 2010, obliges federal agencies to write the documents
      they issue to the public clearly and to train their staff to do so. Plain language saves time and money for the
      state and its citizens, prevents errors and builds trust; it also strips away the mystique that jargon once
      lent to those who had mastered it.""",
      """A sheet of paper with three short, clean lines of text and a large tick beside them, a tangle of scribbled lines
      crossed out above. Black and white with one green tick on a light grey ground.""",
      "World Language (Atomic), Multilingualism (r7) / Universal Translator (Nanotech)",
      "cheap administration and trust; much gold and research")

# =================================================================================================================
# IMMIGRATION  (the live civics of this category switch without anarchy: so do these)
# =================================================================================================================
civic("CIVIC_HZ_CLIMATE_PASSPORT", "Climate Passport", IMM, "TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS", "NANOTECH", "UPKEEP_HIGH",
      [("iPopulationgrowthratepercentage", -15),
       ("YieldModifiers", (0, 4, 0)),
       ("PropertyManipulators", [("PROPERTY_DISEASE", 3)]),
       ("iLargestCityHappiness", -1),
       ("CivicAttitudeChanges", [("CIVIC_HZ_CLIMATE_PASSPORT", 1, A + "SHELTER"),
                                 ("CIVIC_HZ_RIGHT_OF_ASYLUM", 1, A + "SHELTER")])],
      [("FLAVOR_GROWTH", 5)],
      """People whose homes the climate destroyed may settle here: cities grow faster, the newcomers' work raises
      production, and AIs that shelter refugees themselves think better of you. The largest cities become crowded and less happy, and disease spreads.""",
      """After the First World War hundreds of thousands of Russians abroad were left stateless when the Soviet
      government revoked their citizenship. In 1922 Fridtjof Nansen, the League of Nations' High Commissioner for
      Refugees, introduced an identity certificate that let them travel and settle, and in the same year he received
      the Nobel Peace Prize; by 1942 governments of 52 countries honoured the Nansen passport. In 2018 the German
      Advisory Council on Global Change proposed a climate passport on the same model. It would first give the people
      of low-lying island states threatened by rising seas rights comparable to those of citizens in safe countries,
      and later be offered to others displaced by climate change, with the countries most responsible for emissions
      as their hosts. Open doors bring workers and gratitude; they also crowd cities and strain their health
      services.""",
      """A small passport booklet with a wave and a rising sun stamped on its cover, held open by a hand. Navy booklet,
      white wave and orange sun on a sand-coloured ground.""",
      "Guest Workers, Right of Asylum (r7, Atomic) / Virtual Citizenship (Nanotech)",
      "growth, the newcomers' production and goodwill among sheltering civilizations; crowded largest cities and disease")

civic("CIVIC_HZ_UPLOAD_CITIZENSHIP", "Upload Citizenship", IMM, "TECH_MIND_UPLOADING", "TRANSHUMAN", "UPKEEP_HIGH",
      [("CommerceModifiers", (0, 7, 0, 0)),
       ("iGreatPeopleRateModifier", 10),
       ("iPopulationgrowthratepercentage", -10),
       ("iNumCitiesMaintenanceModifier", 10)],
      [("FLAVOR_SCIENCE", 5)],
      """An emulated mind keeps the citizenship of the person it was: research rises, great people appear more often and
      cities grow faster, since new citizens need no bodies. The servers that hold them are costly: high upkeep
      and dearer cities.""",
      """Whole brain emulation is the idea of copying a human brain in such detail that a computer can run the mind it
      held. In 2008 Anders Sandberg and Nick Bostrom of the Future of Humanity Institute at Oxford set out a roadmap:
      the scanning, the models and the computing power such a copy would need, and how far each lay in the future.
      If it is achieved, law must decide whether the emulation is the person it was. In 2020 Carl
      Shulman and Bostrom considered how a society might share the world with digital minds, which could be copied,
      run faster than humans and outnumber them. Upload citizenship is the answer that the emulated mind keeps
      the rights and citizenship of the person, wherever its servers stand. A state that grants it gains tireless
      researchers and citizens who eat no food, and pays for the machines that hold them.""",
      """A human profile outlined in glowing dots that stream into a small server rack, a citizenship seal on the rack.
      Cyan dots and grey metal on a black ground.""",
      "Virtual Citizenship (Nanotech) / Post-Borders, Open Habitats (Stellar)",
      "research, great people and growth; extreme upkeep and per-city maintenance (the servers)")

# =================================================================================================================
# AGRICULTURE
# =================================================================================================================
civic("CIVIC_HZ_LATIFUNDIA", "Latifundia", AGR, "TECH_ARISTOCRACY", "CLASSICAL", "UPKEEP_LOW",
      [("YieldModifiers", (3, 0, 0)),
       ("CapitalCommerceModifiers", (5, 0, 0, 0)),
       ("iCivicHappiness", -1),
       ("iPopulationgrowthratepercentage", 10)],
      [("FLAVOR_GOLD", 3)],
      """Great estates of absent landlords, worked by the enslaved, raise food in every city and gold in the capital,
      where the owners live. The free peasantry shrinks: every city is less happy and grows more slowly.""",
      """As Rome conquered the Mediterranean in the second century BC, wealthy senators bought or occupied the public
      land of Italy and joined it into great estates, the latifundia. They were worked by slaves taken in the wars
      and raised olives, vines and herds that paid better than grain, while the small farmers who had filled the
      legions drifted to the city. In 133 BC the tribune Tiberius Gracchus carried a law to limit how much public land
      one man could hold and to give the rest to poor citizens; he was killed by a band of senators the same year.
      Two centuries later Pliny the Elder concluded that the great estates had ruined Italy and were now ruining the
      provinces too: six owners had held half of Roman Africa until the emperor Nero put them to death (Natural
      History 18.35).""",
      """A Roman villa on a low hill seen from afar, surrounded by straight rows of olive trees and vines running to the
      horizon. Ochre, olive green and terracotta on a pale sky.""",
      "Smallholding, Pastoralism (r7, Ancient) / Open-Field System (r7), Agricultural Guilds (Medieval)",
      "cheap food and a rich capital; unrest and slower growth")

civic("CIVIC_HZ_BIOREGENERATIVE_FARMING", "Bioregenerative Farming", AGR, "TECH_HZ_CLOSED_ECOSYSTEMS", "TRANSHUMAN", "UPKEEP_HIGH",
      [("YieldModifiers", (5, 0, 0)),
       ("iExtraHealth", 2),
       ("ImprovementYieldChanges", [("IMPROVEMENT_COLONY_HYDROPONICS", (1, 0, 0))]),
       ("CommerceModifiers", (-3, 0, 0, 0)),
       ("BuildingHealthChanges", [("BUILDING_FB12_CLOSED_BIOSPHERE_DECK", 1), ("BUILDING_FB8_BIOSPHERE_TORUS", 1)])],
      [("FLAVOR_GROWTH", 4), ("FLAVOR_SCIENCE", 1)],
      """Crops that also make the air and clean the water of sealed habitats: food rises in every city, every city is
      healthier, Colony Hydroponics yield more food and closed biospheres more health. Sealed farms are a costly
      detour: gold income falls.""",
      """A settlement far from Earth cannot ship in all its air, water and food; it must grow them. In 1972 the
      Institute of Biophysics at Krasnoyarsk completed BIOS-3, an underground steel habitat in which algae, wheat and
      vegetables renewed the air and much of the food for a crew of three; the longest test lasted 180 days. From 26
      September 1991 eight people lived for two years inside Biosphere 2 in the Arizona desert, while its oxygen fell
      from 20.9 to 14.5 percent and had to be topped up. The European Space Agency began its MELiSSA loop of microbes
      and plants in 1989, and in 2014 three volunteers spent 105 days in Lunar Palace 1 at Beihang University in
      Beijing. Farms of this kind feed and heal a sealed habitat; where crops can simply be grown in open fields, they
      are a costly detour.""",
      """A glass dome holding a small green plant whose leaves give off a thin stream of bubbles, a water droplet at its
      roots. Bright green and clear blue under glass on a black ground.""",
      "Lab-Grown Food (Nanotech), Precision Farming (r7) / Nutrient Replication, Ecosynthetic Farming (Stellar)",
      "food and health for space cities; sealed farms cost gold (the reviewer's fix for the Farm line)")

# =================================================================================================================
# GARBAGE  (the live civics of this category switch without anarchy: so do these; each carries the live block)
# =================================================================================================================
civic("CIVIC_HZ_DEBRIS_MITIGATION", "Debris Mitigation", GAR, "TECH_HZ_SPACE_DOMAIN_AWARENESS", "INFORMATION", "UPKEEP_HIGH",
      [("CommerceModifiers", (-3, 6, 0, 0)),
       ("BuildingHappinessChanges", [("BUILDING_COMMUNICATIONS_SATELLITE", 2)]),
       ("BuildingHealthChanges", [("BUILDING_CLIMATE_SATELLITE", 2)]),
       ("BuildingProductionModifiers", [("BUILDING_FB8_DEBRIS_SENTINEL", 20)]),
       ("PropertyManipulators", [("PROPERTY_AIR_POLLUTION", -5)]),
       ("CivicAttitudeChanges", GARBAGE_BLOCK + [("CIVIC_OFF_PLANET_DUMPING", -1, A + "DUMPING")]),
       ("iAIWeight", 3)],
      [("FLAVOR_SCIENCE", 3)],
      """Every launch must leave orbit clean: the satellites of science, weather and communication survive, so research
      rises, Communications Satellites make their cities happier, Climate Satellites healthier, and Orbital Debris
      Sentinel Nets are built faster; launches pollute less. Clean launches cost gold.""",
      """Every launch leaves something in orbit: spent stages, covers, fragments of explosions. In 1978 the NASA
      scientists Donald Kessler and Burton Cour-Palais warned that once enough objects circle the Earth, collisions
      will create debris faster than the atmosphere removes it, a cascade that could close whole bands of orbit for
      generations. The space agencies of the Inter-Agency Space Debris Coordination Committee agreed guidelines in
      2002: release as little as possible, empty tanks and batteries so that old stages do not explode, avoid
      deliberate break-ups and remove spacecraft from crowded orbits at the end of their lives. The United Nations
      General Assembly endorsed similar guidelines in December 2007. They are voluntary, and following them costs
      fuel, mass and money; ignoring them risks the satellites on which weather forecasts, navigation and
      communications depend.""",
      """A satellite with its solar wings folded, gently descending along a curved arrow toward the rim of the Earth,
      the orbit behind it clear. Silver and orange on a deep blue ground.""",
      "Waste to Energy, Recycled (Atomic) / Off-Planet Dumping (Nanotech)",
      "keeps orbits usable: research and satellites, a little cleaner air; costs gold; dislikes Off-Planet Dumping")

civic("CIVIC_HZ_PLANETARY_PROTECTION", "Planetary Protection", GAR, "TECH_HZ_OCEAN_WORLDS", "TRANSHUMAN", "UPKEEP_HIGH",
      [("iExtraHealth", 3),
       ("PropertyManipulators", [("PROPERTY_DISEASE", -4), ("PROPERTY_WATER_POLLUTION", -15)]),
       ("iDistanceMaintenanceModifier", 10),
       ("iOtherAreaMaintenanceModifier", 10),
       ("CivicAttitudeChanges", GARBAGE_BLOCK + [("CIVIC_OFF_PLANET_DUMPING", -1, A + "DUMPING")]),
       ("iAIWeight", 3)],
      [("FLAVOR_GROWTH", 3)],
      """Nothing from one world may contaminate another: every city is healthier, disease and water pollution fall.
      Sterilised ships and quarantines make settling dearer: distant cities and cities on other
      landmasses and worlds cost more to maintain.""",
      """Article IX of the Outer Space Treaty of 1967 obliges its parties to explore the Moon and other celestial
      bodies so as to avoid their harmful contamination and adverse changes in the environment of the Earth from
      extraterrestrial matter. The Committee on Space Research took up the danger in 1959 and still sets the rules by
      which landers are cleaned and sterilised. The crews of Apollo 11, 12 and 14 spent three weeks in quarantine
      after leaving the Moon, until no sign of lunar life was found. To protect Europa and Enceladus, whose hidden
      oceans might harbour life, the Galileo probe was steered into Jupiter in 2003 and Cassini into Saturn in 2017
      when their fuel ran low. Care of this kind keeps worlds and settlements clean, and makes every mission slower
      and dearer.""",
      """A small blue planet inside a transparent protective sphere, a gloved hand holding a sterile swab outside it.
      Blue, white and pale green on a black ground.""",
      "Off-Planet Dumping (Nanotech) / Closed Loop, Atomized (Stellar)",
      "health and clean cities; dearer distant and off-world cities; dislikes Off-Planet Dumping")

# =================================================================================================================
# FOREIGN AFFAIRS  (round 7's category; every non-default civic there has anarchy 1)
# =================================================================================================================
civic("CIVIC_HZ_PLANETARY_DEFENSE_COALITION", "Planetary Defense Coalition", FOR, "TECH_PLANETARY_DEFENSES", "TRANSHUMAN", "UPKEEP_LOW",
      [("iAttitudeShareMod", 1),
       ("CivicAttitudeChanges", [("CIVIC_HZ_SOL_COMMONS", 1, A + "SKY"), ("CIVIC_HZ_SOLAR_COMPACT", 1, A + "SKY"),
                                 ("CIVIC_HZ_ISOLATION", -1, A + "ALONE")]),
       ("iCivicHappiness", 1),
       ("CommerceModifiers", (-2, 5, 0, 0)),
       ("BuildingProductionModifiers", [("BUILDING_PLANETARY_DEFENSE_COMMAND", 20)]),
       ("iAIWeight", 2)],
      [("FLAVOR_SCIENCE", 3), ("FLAVOR_MILITARY", 2)],
      """All spacefaring powers watch the sky together and share the work of turning an asteroid aside: every city
      feels safer, shared surveys raise research, Planetary Defense Commands are built faster, and members think
      better of one another. Each member pays its share in gold.""",
      """On 15 February 2013 a rock about twenty metres across exploded over Chelyabinsk in Russia; its shock wave broke
      windows across the city and injured about 1,500 people. In the same year the United Nations' space committee
      recommended two bodies, which first met in 2014: the International Asteroid Warning Network, in which
      observatories share their sightings and warn of threatening objects, and the Space Mission Planning Advisory
      Group, in which space agencies plan together how an asteroid might be turned aside. On 26 September 2022 NASA's
      DART spacecraft struck the small moonlet Dimorphos and shortened its orbit around its companion by 32 minutes,
      the first proof that a spacecraft can move a celestial body. No nation can defend the Earth alone, and each
      member of such a coalition pays its share.""",
      """A ring of five small shields joined edge to edge around the Earth, a deflected asteroid veering away above them.
      Steel blue shields, a blue Earth and an orange asteroid on a black ground.""",
      "Solar Compact (r7, Information) / (none yet in Stellar)",
      "goodwill among members, safety and shared surveys; a gold share")

civic(CHARTER, "Sol Commons", FOR, "TECH_HZ_STELLAR_COMMONS", "GALACTIC", None,
      [("iTradeRoutes", 1),
       ("iForeignTradeRouteModifier", 15),
       ("iAttitudeShareMod", 1),
       ("CivicAttitudeChanges", [("CIVIC_HZ_ASTEROID_HOMESTEADING", -1, A + "CLAIMS")]),
       ("BuildingHappinessChanges", [("BUILDING_ASTEROID_MINE", -1), ("BUILDING_ASTEROID_MINE_RARE_MINERALS", -1),
                                     ("BUILDING_CISLUNAR_ASTEROID_MINE", -1), ("BUILDING_MARTIAN_ASTEROID_MINE", -1)])],
      [("FLAVOR_GOLD", 2), ("FLAVOR_GROWTH", 2)],
      """One more trade route in every city, richer foreign trade and goodwill among all who share the commons; private
      asteroid mines, whose profit is shared, make their cities a little unhappy. The Sol Assembly can make it the law
      of the whole Solar System.""",
      """On 1 November 1967 Arvid Pardo, ambassador of Malta to the United Nations, asked the General Assembly to declare
      the deep seabed and its resources the common heritage of mankind, to be used for peaceful purposes and for the
      benefit of all peoples, with special regard for the needs of the poor. The Law of the Sea Convention of 1982 made
      it law, and the International Seabed Authority, set up in 1994, licenses mining there and is to share the
      benefits. The Moon Agreement of 1979 applied the same principle to the Moon and its natural resources and
      promised an international regime to govern their exploitation, but none of the great spacefaring powers
      ratified it. Sol Commons is that regime extended to the whole Solar System: the Sun's light and the bodies around
      it held in trust for every people, and the profit of private claims shared with all.""",
      """An open hand holding a small golden Sun with three tiny planets on thin orbit rings, the rings forming a circle
      of linked hands. Gold and pale blue on a dark navy ground.""",
      "Solar Compact (r7, Information), Planetary Defense Coalition / (the last Foreign Affairs civic)",
      "the charter civic: trade and goodwill for anyone forced into it; no upkeep; only space mines and homesteaders pay")


# ---------------------------------------------------------------------------------------------------------------
# writers (the tag order and shapes of batch TI, which loaded cleanly in the real game: TAPESTRY_TESTS.md)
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
    "YieldModifiers", "CapitalYieldModifiers", "TradeYieldModifiers", "CommerceModifiers", "CapitalCommerceModifiers",
    "SpecialistExtraCommerces",
    "Hurrys", "SpecialistValids", "BuildingHappinessChanges", "BuildingHealthChanges",
    "ImprovementYieldChanges",
    "PropertyManipulators",
    "iPopulationgrowthratepercentage", "iAttitudeShareMod", "BuildingProductionModifiers",
    "CivicAttitudeChanges", "iForeignTradeRouteModifier", "Flavors",
]
PAIR = {   # list tag -> (child, type tag, value tag)
    "Hurrys": ("Hurry", "HurryType", "bHurry"),
    "SpecialistValids": ("SpecialistValid", "SpecialistType", "bValid"),
    "BuildingHappinessChanges": ("BuildingHappinessChange", "BuildingType", "iHappinessChange"),
    "BuildingHealthChanges": ("BuildingHealthChange", "BuildingType", "iHealthChange"),
    "BuildingProductionModifiers": ("BuildingProductionModifier", "BuildingType", "iProductionModifier"),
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


def nm(t):
    for p in ("BUILDING_", "IMPROVEMENT_", "SPECIALIST_", "PROPERTY_", "CIVIC_HZ_", "CIVIC_"):
        if t.startswith(p):
            t = t[len(p):]
            break
    return t.lower().replace("_", " ")


def short(c):
    """The effects of a civic on one line (for tables)."""
    names = {"iGreatPeopleRateModifier": "great people %+d%%", "iDistanceMaintenanceModifier": "distance maint %+d",
             "iNumCitiesMaintenanceModifier": "cities maint %+d", "iOtherAreaMaintenanceModifier": "other-area maint %+d",
             "iCorporationMaintenanceModifier": "corporation maint %+d", "iExtraHealth": "health %+d",
             "iLargestCityHappiness": "largest cities happy %+d", "iCivicHappiness": "happy %+d",
             "iTradeRoutes": "trade routes %+d", "iPopulationgrowthratepercentage": "food to grow %+d%%",
             "iAttitudeShareMod": "same-civic attitude %+d", "iForeignTradeRouteModifier": "foreign trade %+d%%",
             "iAIWeight": "AI weight %+d", "iCivicPercentAnger": "anger %+d%% of pop"}
    o = []
    for tag, v in c["eff"].items():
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
            o.append("unlimited " + "/".join(nm(s) for s in v))
        elif tag in ("BuildingHappinessChanges", "BuildingHealthChanges", "BuildingProductionModifiers"):
            lab = {"BuildingHappinessChanges": "happy", "BuildingHealthChanges": "health", "BuildingProductionModifiers": "build"}[tag]
            pct = "%" if tag == "BuildingProductionModifiers" else ""
            o.append("; ".join("%s %+d%s %s" % (lab, n, pct, nm(b)) for b, n in v))
        elif tag == "ImprovementYieldChanges":
            o.append("; ".join("%s %s" % (nm(i), "/".join("%+d" % y for y in ys)) for i, ys in v))
        elif tag == "PropertyManipulators":
            o.append("; ".join("%s %+d" % (nm(p), n) for p, n in v))
        elif tag == "CivicAttitudeChanges":
            if v is LANGUAGE_BLOCK:
                o.append("attitudes: the live Language block")
            else:
                rest = v
                if v[:len(GARBAGE_BLOCK)] == GARBAGE_BLOCK:
                    o.append("attitudes: the live Garbage block")
                    rest = v[len(GARBAGE_BLOCK):]
                if rest:
                    o.append("attitude " + ", ".join("%+d %s" % (n, nm(cv)) for cv, n, k in rest))
        else:
            raise ValueError(tag)
    return "; ".join(o)


def esc(s):
    assert "&" not in s and "<" not in s and ">" not in s and "%" not in s.replace("%D1_AttitudeChange", ""), s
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

    # rules the table itself must keep (verify_vb.py checks the delivered files again, independently)
    assert len(CIVICS) == 20 and len(set(c["type"] for c in CIVICS)) == 20
    for c in CIVICS:
        assert c["tech"] and c["tech"] != "NONE", c["type"]               # never a tech-less civic in an old category
        assert c["anarchy"] == ANARCHY[c["option"]], c["type"]
        assert "iInflation" not in c["eff"], c["type"]
    ch = [c for c in CIVICS if c["type"] == CHARTER][0]
    assert ch["upkeep"] is None and "PropertyManipulators" not in ch["eff"] and "iCivicPercentAnger" not in ch["eff"]

    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Horizons module, batch VB (round 8 \"Crescendo\"): 20 civics in ten live categories, two each. -->",
         "<!-- Generated by gen_vb.py: change the table there, never this file. -->",
         "<Civ4CivicInfos %s>" % ns, "\t<CivicInfos>"]
    for c in CIVICS:
        o += civic_xml(c)
    o += ["\t</CivicInfos>", "</Civ4CivicInfos>"]
    f1 = write(os.path.join(mod, "Horizons_VB_CIV4CivicInfos.xml"), o)

    texts = collections.OrderedDict()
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
    f2 = write(os.path.join(txt, "Horizons_VB_CIV4GameText.xml"), o)

    o = ["id\tkind\tsubject\tbrief"]
    for c in CIVICS:
        o.append("\t".join([art_id(c), "icon", "%s (civic, %s)" % (c["name"], c["option"].replace("CIVICOPTION_HZ_FOREIGN", "Foreign Affairs")
                                                                 .replace("CIVICOPTION_", "").title()),
                            "Civic icon, one bold symbol that reads at 48 pixels. " + c["art"]]))
    f3 = write(os.path.join(STAGE, "art_VB.tsv"), o)

    o = ["type\tname\toption\tera\ttech\tupkeep\tanarchy\teffects\tflavors\tbetween\twhy"]
    for c in CIVICS:
        o.append("\t".join([c["type"], c["name"], c["option"], c["era"], c["tech"], (c["upkeep"] or "-").replace("UPKEEP_", ""),
                            str(c["anarchy"]), short(c), " ".join("%s %d" % (f.replace("FLAVOR_", ""), n) for f, n in c["flavors"]),
                            c["between"], c["why"]]))
    f4 = write(os.path.join(HERE, "civics_VB.tsv"), o)

    for f in (f1, f2, f3, f4):
        print("wrote", os.path.relpath(f, STAGE))
    print("civics: %d (%s); texts: %d" % (len(CIVICS), ", ".join("%s %d" % (k.replace("CIVICOPTION_", ""), n) for k, n in
          collections.Counter(c["option"] for c in CIVICS).items()), len(texts)))


if __name__ == "__main__":
    main()
