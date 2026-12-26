# -*- coding: ascii -*-
"""Generator for Horizons batch IE (round 11 "Grandeur"): 13 new civics in live categories (part 2 of the civics plan) and
the 5 new rungs of the Language ladder.

    python gen_ie.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_IE_CIV4CivicInfos.xml
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_IE_CIV4GameText.xml
    ..\\art_IE.tsv                     one icon request per civic
    table_IE.txt, ladder_IE.txt (here) the short table and the language ladder as generated
Edit here, re-run, then run verify_ie.py. Never hand-edit the generated files. Writer and tag order: round 8's
staging\\VA\\_work\\gen_va.py; the Language block and the Workforce / Garbage conventions: staging\\VB\\_work\\gen_vb.py.

Technologies (computed at generation time from content\\r11\\TECH_PLAN_R11.tsv and weave\\grid_after.tsv, the NEW grid):
  every civic names its plan technology `tech`, a `fallback` (live) or None, and a window = the live civics of its
  category it must sit between (`after`, `before`; None = open end). The plan technology is used if the plan places it
  inside the window (after < col <= before; language: strictly between), or - while the plan is partial (no
  TECH_PLAN_R11.final) - if it is still an unplaced draft `must` technology (PROVISIONAL, printed). Otherwise the
  fallback; a civic without a fallback is DROPPED (the three late Language rungs, as the brief says).

Language rungs: gold / research come from DECISIONS_R11 6.4 by POSITION on the ladder (ie_live.LADDER_TABLE). The ladder is
ordered by technology column on the new grid; an unplaced rung is assumed in the middle of its window. If the order of
the civics differs from decision 6.4's reading, values follow the positions (the neighbours SWAP) and the run says so
loudly. Culture / espionage and the other lines are written here; every one is at least as good as the rung before.
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ie_live as L

HERE = L.HERE
IE = L.IE
BATCH = 'IE'
CIVICS = []


def C(**k):
    CIVICS.append(k)


A = 'TXT_KEY_CIVIC_ATTITUDE_HZ_IE_'
EXTRA_TEXT = [(A + 'PROXENY', '%D1_AttitudeChange: "Your proxenos looks after our citizens"')]

NO, YES = 'TXT_KEY_CIVIC_NO_SPEAK_SAME', 'TXT_KEY_CIVIC_SPEAK_SAME'
# the block every live Language civic carries (core CIV4CivicInfos.xml and the pack's five), verbatim
LANGUAGE_BLOCK = [('CIVIC_NONVERBAL', -3, NO), ('CIVIC_NATIVE_LANGUAGE', -2, NO), ('CIVIC_TRADE_LANGUAGE', -1, NO),
                  ('CIVIC_CODIFIED', 1, YES), ('CIVIC_WORLD_LANGUAGE', 2, YES), ('CIVIC_UNIVERSAL_TRANSLATOR', 3, YES),
                  ('CIVIC_TELEPATHIC', 4, YES), ('CIVIC_XENOSEMIOTIC', 5, YES)]
# the block every live Garbage civic carries, verbatim
GARBAGE_BLOCK = [('CIVIC_WASTE_TO_SEA', -1, 'TXT_KEY_CIVIC_ATTITUDE_SEA_TRASH_TO_EVERYONE'),
                 ('CIVIC_WASTE_EXPORTATION', -1, 'TXT_KEY_CIVIC_ATTITUDE_EXPORT_TRASH_TO_EVERYONE')]
# what the live Workforce civics from the industrial age carry (TI's Remote Work, VB's convention)
MODERN_WORK = [('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_ENGINEER', 1), ('SPECIALIST_MERCHANT', 1), ('SPECIALIST_DOCTOR', 1)]
FREE_LABOUR = [('BUILDING_WORLDVIEW_SLAVERY_ACTIVE', -3), ('BUILDING_EFFECT_EMANCIPATION_PROCLAMATION', 1)]
GOLD_HURRY = [('HURRY_GOLD', 1)]       # every live Currency civic but the default allows it
# tags that carry a category convention, not a design line (not counted among the 2-4 effect lines)
CONVENTION = {'CIVICOPTION_LANGUAGE': ('CivicAttitudeChanges',), 'CIVICOPTION_GARBAGE': ('CivicAttitudeChanges',),
              'CIVICOPTION_WORKFORCE': ('SpecialistValids', 'BuildingHappinessChanges'), 'CIVICOPTION_CURRENCY': ('Hurrys',)}

# ======================================================================================================== WELFARE
C(key='HABITAT_GUARANTEE', option='WELFARE', name='Habitat Guarantee', tech='TECH_HZ_LIFE_SUPPORT_RIGHTS',
  fallback='TECH_HZ_HABITAT_BIOSECURITY', after='CIVIC_SUPERHUMAN', before='CIVIC_CORNUCOPIA', upkeep='HIGH',
  eff=[('iCivicHappiness', 2), ('iExtraHealth', 2), ('iCivicPercentAnger', -10), ('iLargestCityHappiness', 1)],
  flav=[('GROWTH', 4)],
  pedia="On Earth no city runs out of air; in a sealed habitat it is the first thing that can fail. Biosphere 2 in "
        "Arizona showed how quietly it happens. Eight people were sealed inside on 26 September 1991 for two years, and as "
        "soil microbes and fresh concrete took up oxygen, its share of the air fell from about 21 to about 14.5 percent "
        "before fresh oxygen was pumped in early in 1993. In a sealed habitat whoever runs the life-support plant could "
        "rule everyone who breathes from it. A habitat guarantee answers by law: air, "
        "water, pressure and warmth are owed to every resident, may never be cut off as a punishment or a price, and are "
        "inspected in public. People who know they will keep breathing are calmer, and the crowded habitats stay at peace.",
  strategy="Air, water and warmth are rights no one can withdraw: every city is happier and healthier, and anger in the "
           "crowded megacities falls sharply. The inspectors and reserves cost a high upkeep.",
  icon=('A breathing mask inside a protecting hand',
        'An open, cupped hand seen from above holding a simple clear breathing mask with a short hose, a few small bubbles '
        'of air rising from it. Warm skin tone, clear glass and pale blue on a deep navy ground.'))

# ======================================================================================================== CURRENCY
C(key='BRETTON_WOODS_ORDER', option='CURRENCY', name='Bretton Woods Order', tech='TECH_HZ_NATIONAL_ACCOUNTS',
  fallback='TECH_APPLIED_ECONOMICS', after='CIVIC_FIAT_MONEY', before='CIVIC_CREDIT', upkeep='HIGH',
  eff=[('CommerceModifiers', (5, 0, 0, 0)), ('TradeYieldModifiers', (2, 0, 2)), ('iTradeRoutes', 1),
       ('iForeignTradeRouteModifier', 15), ('Hurrys', GOLD_HURRY)],
  flav=[('GOLD', 4)],
  pedia="In July 1944, with the war still being fought, delegates of forty-four Allied nations met at the Mount Washington "
        "Hotel in Bretton Woods, New Hampshire, to rebuild the money of the world. Remembering the devaluations and trade "
        "wars of the 1930s, they tied each currency to the United States dollar at a fixed rate and the dollar to gold at "
        "thirty-five dollars an ounce. Two new bodies would keep the system working: the International Monetary Fund, to "
        "lend to countries short of reserves, and the International Bank for Reconstruction and Development. Stable "
        "exchange rates let trade across borders grow quickly through the 1950s and 1960s. The order ended when President "
        "Nixon stopped exchanging dollars for gold on 15 August 1971.",
  strategy="Pegged money and open trade: gold rises in every city, each city opens another trade route and routes to "
           "foreign cities pay much more. Keeping the peg costs a high upkeep.",
  icon=('A gold bar balanced on a dollar sign',
        'A single gleaming gold ingot resting level on top of a tall, simple dollar sign, like a weight on a scale pillar. '
        'Gold and deep green on a parchment cream ground.'))

# ======================================================================================================== WORKFORCE
C(key='CRAFT_COLLEGIA', option='WORKFORCE', name='Craft Collegia', tech='TECH_HZ_COLLEGIA', fallback='TECH_CODE_OF_LAWS',
  after='CIVIC_SPECIALIZED', before='CIVIC_SERFDOM', upkeep='LOW',
  eff=[('YieldModifiers', (0, 2, 1)), ('iCivicHappiness', 1), ('iGreatPeopleRateModifier', 5)],
  flav=[('PRODUCTION', 3), ('GROWTH', 1)],
  pedia="The craftsmen of Rome and its towns joined in collegia: associations of men who shared a trade, such as smiths, "
        "bakers, builders or boatmen, or simply a neighbourhood or a cult. A college had its own officers and funds, met "
        "in its own hall under a wealthy patron, held common dinners on feast days and paid for the funerals of its "
        "members. The by-laws of one such society at Lanuvium near Rome, carved in AD 136, fix the entrance fee, the "
        "monthly dues and the burial money. The state watched these clubs warily. A law of Julius Caesar dissolved all "
        "but the most ancient colleges, and new ones needed the approval of the Senate or, later, of the emperor. Within "
        "those limits the colleges kept skills alive and gave working men a place of honour in their city.",
  strategy="Craftsmen in their colleges: production and commerce rise, members are content and skilled masters emerge "
           "a little more often. The colleges are cheap to keep.",
  icon=('A hammer and a loaf crossed under a laurel',
        'A smith\'s hammer and a round Roman loaf crossed beneath a small laurel wreath, carved as a relief on a reddish '
        'stone plaque. Terracotta red, bronze and green on warm sand.'))

C(key='TELEOPERATED_LABOR', option='WORKFORCE', name='Teleoperated Labor', tech='TECH_HZ_TELEROBOTICS',
  fallback='TECH_MILITARY_ROBOTICS', after='CIVIC_HZ_REMOTE_WORK', before='CIVIC_AUTOMATED', upkeep='MEDIUM',
  eff=[('YieldModifiers', (0, 4, 0)), ('iWorkerSpeedModifier', 15), ('iOtherAreaMaintenanceModifier', -5),
       ('SpecialistValids', MODERN_WORK), ('BuildingHappinessChanges', FREE_LABOUR)],
  flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  pedia="At Argonne National Laboratory in the late 1940s Raymond Goertz built master-slave manipulators: an operator moved "
        "one pair of tongs and a second pair copied every motion behind a thick shielding wall, so that radioactive "
        "material could be handled safely. In November 1970 the Soviet rover Lunokhod 1 landed on the Moon and was driven "
        "by remote control from Earth for about ten months, more than ten kilometres in all. On 7 September 2001 "
        "surgeons in New York removed the gall bladder of a patient in Strasbourg through a robot. Telerobotics lets the "
        "skilled stay at home while their hands work far away, in reactors, mines, orbit and on the Moon. Factories need "
        "fewer people on site, and outposts on other lands cost less to run.",
  strategy="Operators at home work machines far away: production rises, workers finish improvements faster and cities on "
           "other landmasses cost less to run.",
  icon=('A glove linked by a signal arc to a robot hand',
        'On the left a human hand in a sensor glove, on the right a jointed metal robot hand making the same gesture, a '
        'dotted arc of signal pulses linking the two over a small crescent Moon. Warm and steel tones on black.'))

# ======================================================================================================== IMMIGRATION
C(key='ASSISTED_PASSAGE', option='IMMIGRATION', name='Assisted Passage', tech='TECH_HZ_MASS_EMIGRATION',
  fallback='TECH_RAILROAD', after='CIVIC_HZ_SETTLER_CHARTERS', before='CIVIC_SECURED_BORDERS', upkeep='MEDIUM',
  eff=[('iPopulationgrowthratepercentage', -10), ('iOtherAreaMaintenanceModifier', -10), ('CommerceModifiers', (-3, 0, 0, 0))],
  flav=[('GROWTH', 5)],
  pedia="Distant colonies needed people, and few emigrants could pay the fare. In 1829 Edward Gibbon Wakefield, writing "
        "from Newgate prison, proposed systematic colonisation: colonial land would be sold at a fixed price and the money "
        "would become a fund to pay the passages of young workers and their families. Later governments simply paid. From "
        "1945 Australia offered British migrants a passage for ten pounds; more than a million came between 1945 and "
        "1972, and the newcomers were nicknamed Ten Pound Poms. Whole families crossed the world on a single fare. A state that pays the "
        "fare fills its towns faster and binds far territories to the homeland, at a cost to its treasury.",
  strategy="The state pays the fare: cities grow faster and cities overseas cost less to run. The passages are paid from "
           "the treasury, so gold falls a little.",
  icon=('A ship ticket with a sailing ship on it',
        'A single old paper ship ticket with a torn edge and a round stamp, a small steamship printed on it, lying on a '
        'map of blue sea. Cream paper, black ink, a red stamp, sea blue.'))

C(key='POINTS_BASED_IMMIGRATION', option='IMMIGRATION', name='Points-Based Immigration', tech='TECH_MINORITY_RIGHTS',
  fallback=None, after='CIVIC_HZ_RIGHT_OF_ASYLUM', before='CIVIC_HZ_CLIMATE_PASSPORT', upkeep='HIGH',
  eff=[('iGreatPeopleRateModifier', 10), ('YieldModifiers', (0, 2, 0)), ('CommerceModifiers', (0, 3, 0, 0)),
       ('iPopulationgrowthratepercentage', 5)],
  flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  pedia="For much of the twentieth century the great immigration countries chose newcomers by origin. The United States "
        "admitted immigrants under a national-origins formula until the Immigration and Nationality Act, signed on 3 "
        "October 1965 at the foot of the Statue of Liberty, abolished it. Canada went further in 1967: officials would "
        "award points for education, work experience, knowledge of English or French and youth, and anyone who reached "
        "the pass mark could come, whatever their birthplace. Other countries, Australia among them, later "
        "adopted points tests of their own. Skilled newcomers bring research, invention and enterprise. Because most of "
        "those admitted are adults with careers to build, families grow more slowly.",
  strategy="Newcomers are chosen for their skills: great people appear sooner and production and research rise. Cities "
           "grow a little more slowly.",
  icon=('A passport with a rising score bar',
        'An open passport seen from above; on its right page a short bar chart of four columns climbing to a bright star. '
        'Dark red cover, cream pages, a gold star, on a slate blue ground.'))

# ======================================================================================================== AGRICULTURE
C(key='CATCH_QUOTAS', option='AGRICULTURE', name='Catch Quotas', tech='TECH_HZ_FISHERIES_MANAGEMENT',
  fallback='TECH_AQUACULTURE', after='CIVIC_ORGANIC_FARMING', before='CIVIC_HZ_PRECISION_FARMING', upkeep='MEDIUM',
  eff=[('YieldModifiers', (2, 0, 1)), ('iExtraHealth', 1),
       ('ImprovementYieldChanges', [('IMPROVEMENT_FISHING_BOATS', (1, 0, 0)), ('IMPROVEMENT_HARVEST_KELP', (1, 0, 0))])],
  flav=[('GROWTH', 4)],
  pedia="Fish seemed inexhaustible until industrial trawlers proved otherwise. Fisheries scientists worked out the "
        "maximum sustainable yield, the largest catch a stock can bear year after year, and in the 1970s coastal states "
        "began to claim exclusive zones of two hundred nautical miles to enforce it, a limit the Law of the Sea Convention "
        "confirmed in 1982. Limits came too late for some stocks: in 1992 Canada closed the cod fishery off "
        "Newfoundland after the stock collapsed, and tens of thousands of people lost their work. New Zealand had already "
        "turned to individual transferable quotas in 1986, giving each fisher a share of the allowed catch, and Iceland "
        "extended quota shares to its whole fleet in 1990. A fishery kept within the yield of the sea feeds coastal "
        "cities for good.",
  strategy="Fish are taken only as fast as the sea replaces them: more food, a little commerce and better health, and "
           "every fishing boat and kelp harvest yields more food.",
  icon=('A fish inside a measuring ring',
        'One silver fish swimming through the middle of a bold circular ring marked with ticks like a gauge, small waves '
        'below. Silver, sea green and white on a deep ocean blue.'))

# ======================================================================================================== GARBAGE
C(key='PRODUCER_RESPONSIBILITY', option='GARBAGE', name='Producer Responsibility', tech='TECH_INDUSTRIAL_ECOLOGY',
  fallback=None, after='CIVIC_HZ_DEBRIS_MITIGATION', before='CIVIC_OFF_PLANET_DUMPING', upkeep='HIGH', ai=3,
  eff=[('YieldModifiers', (0, -2, 0)), ('iExtraHealth', 2), ('iCivicHappiness', 1),
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -10), ('PROPERTY_WATER_POLLUTION', -10)]),
       ('CivicAttitudeChanges', GARBAGE_BLOCK)],
  flav=[('GROWTH', 3)],
  pedia="Who should pay for a product once it is thrown away? In 1990 the Swedish researcher Thomas Lindhqvist, in a "
        "report for his country's Ministry of the Environment, gave the answer a name: extended producer responsibility. "
        "The maker answers for the whole life of what it sells, including its collection and recycling, instead of leaving "
        "the cost to the town that empties the bins. Laws built on the idea oblige manufacturers and importers to take "
        "back packaging, batteries, cars or electronics, or to pay into a system that collects them; the European Union "
        "applied it to electrical and electronic waste in 2002. Makers redesign their goods to use less "
        "material and to come apart, cities grow cleaner and healthier, and the extra work costs a little production.",
  strategy="Makers take back what they sell: air and water in every city grow cleaner, people are healthier and "
           "happier. Take-back and redesign cost a little production.",
  icon=('A product box with a return arrow',
        'A plain cardboard box with an arrow that leaves its side, loops around and points back into it, a small green '
        'leaf at the turn. Cardboard brown, green and white on a pale grey ground.'))

# ======================================================================================================== FOREIGN POLICY
C(key='PROXENY', option='HZ_FOREIGN', name='Proxeny', tech='TECH_HZ_DAUGHTER_COLONIES', fallback='TECH_ARISTOCRACY',
  after='CIVIC_HZ_TREATY_DIPLOMACY', before='CIVIC_HZ_BALANCE_OF_POWER', upkeep='LOW',
  eff=[('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 10), ('CommerceModifiers', (0, 0, 2, 0)),
       ('CivicAttitudeChanges', [('CIVIC_HZ_PROXENY', 1, A + 'PROXENY')])],
  flav=[('GOLD', 3), ('CULTURE', 2)],
  pedia="A Greek city kept no embassies abroad. Instead it chose a citizen of another city to look after its people "
        "there: a proxenos, who received its envoys, often at his own expense, helped its merchants and spoke for it "
        "before his own assembly. In return the city honoured him with privileges, and the title often passed from "
        "father to son. The post could carry weight in great affairs: the Athenian general Kimon was proxenos of Sparta "
        "at Athens and argued for friendship between the two cities. Many decrees granting proxeny were carved on stone "
        "and set up in temples and market places. The proxenos was a kind of honorary consul, and honorary consuls still "
        "serve the citizens of their friends abroad in much the same way. Cities that trust one another trade more and "
        "quarrel less.",
  strategy="Citizens who host and speak for foreign cities: each city opens another trade route, routes to foreign "
           "cities pay more and culture rises. Leaders who keep proxenoi of their own think well of you.",
  icon=('Two hands clasped over a small Greek temple',
        'Two forearms meeting in a firm handshake above the pediment of a small white Greek temple, an olive sprig '
        'beside them. White marble, olive green and terracotta on Aegean blue.'))

C(key='PORTO_FRANCO', option='HZ_FOREIGN', name='Porto Franco', tech='TECH_HZ_FREE_PORTS', fallback='TECH_COLONIALISM',
  after='CIVIC_HZ_TREATY_DIPLOMACY', before='CIVIC_HZ_BALANCE_OF_POWER', upkeep='MEDIUM',
  eff=[('iForeignTradeRouteModifier', 20), ('TradeYieldModifiers', (0, 0, 3)), ('CommerceModifiers', (3, 0, 0, 0)),
       ('iWarWearinessModifier', 5)],
  flav=[('GOLD', 5)],
  pedia="Livorno was declared a free port in the late 1580s, and in 1593 the Grand Duke Ferdinando I de' Medici issued "
        "the Livornine laws, inviting merchants of every nation to settle there with safety for their goods and the free "
        "exercise of their faith. Jews, Greeks, Armenians and many others came, and Livorno grew into one of the busiest "
        "ports of the Mediterranean, a porto franco where goods passed without customs duty. Other trading cities copied "
        "the idea. When Stamford Raffles founded a British trading post at Singapore in 1819, he made freedom of trade the "
        "right of the port, and Hong Kong, taken by Britain in 1841, grew into another great free port. Ships of every "
        "flag crowd a harbour that charges them nothing. A port open to everyone, however, has to live with the quarrels "
        "of everyone.",
  strategy="A free port open to every flag: routes to foreign cities pay much more, trade brings commerce and gold "
           "rises. Wars disturb the open harbours, so war weariness grows a little faster.",
  icon=('An anchor with an open padlock',
        'A dark iron ship anchor with an unlocked, open padlock hanging from its ring, gentle harbour waves at its foot. '
        'Iron grey, brass and sea blue on a warm sunset orange.'))

# ======================================================================================================== JUSTICE
C(key='HABEAS_CORPUS', option='HZ_JUSTICE', name='Habeas Corpus', tech='TECH_CONSTITUTION', fallback=None,
  after='CIVIC_HZ_PENAL_COLONIES', before='CIVIC_HZ_PENITENTIARIES', upkeep='MEDIUM', ai=2,
  eff=[('iCivicHappiness', 1), ('iGreatPeopleRateModifier', 5), ('CommerceModifiers', (0, 0, 2, -3)),
       ('PropertyManipulators', [('PROPERTY_CRIME', -2)])],
  flav=[('CULTURE', 3), ('GROWTH', 1)],
  pedia="Habeas corpus, Latin for 'you shall have the body', is a court order that commands a jailer to bring a prisoner "
        "before a judge and show by what right he is held. Its root is the promise of Magna Carta in 1215 that no free man "
        "shall be taken or imprisoned except by the lawful judgement of his peers or by the law of the land. In 1679 the "
        "English Parliament passed the Habeas Corpus Act to stop the crown from evading the writ. The Constitution of the "
        "United States forbids suspending it except in rebellion or invasion; when Abraham Lincoln suspended it in 1861, "
        "Chief Justice Taney protested in Ex parte Merryman. A people that cannot be held without trial is bolder and "
        "more content, and its secret police must work in the open.",
  strategy="No one is held without a judge: citizens are more content, talent and culture flourish and crime falls a "
           "little. Spies and secret police lose their free hand.",
  icon=('A key turning in a cell door under a scale',
        'A heavy wooden cell door with a large key turning in its lock, a small balance scale shining above the door. '
        'Dark wood, iron and gold on a deep red ground.'))

C(key='INTERGENERATIONAL_JUSTICE', option='HZ_JUSTICE', name='Intergenerational Justice', tech='TECH_HZ_MILLENNIAL_INSTITUTIONS',
  fallback=None, after='CIVIC_HZ_COGNITIVE_LIBERTY', before=None, upkeep='HIGH', ai=2,
  eff=[('iExtraHealth', 2), ('iCivicHappiness', 1), ('CommerceModifiers', (0, 3, 3, 0)),
       ('PropertyManipulators', [('PROPERTY_CRIME', -5), ('PROPERTY_AIR_POLLUTION', -15)])],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  pedia="Courts have begun to hear people who are not yet born. In 1993 the Supreme Court of the Philippines accepted a "
        "suit brought by children, through their parents, for themselves and for generations yet unborn, against the "
        "timber licences that were stripping the country of its forests: the case of Oposa v. Factoran. The court agreed "
        "that the children could speak for those yet unborn. On 24 March 2021 the German Federal Constitutional Court "
        "found the national climate law of 2019 partly unconstitutional because it did not protect young people against "
        "the burden of cuts it pushed into the future, a ruling made for the generations to come. A state whose judges "
        "guard the far future keeps its air clean, its people healthy and its learning alive.",
  strategy="Courts that hear the unborn: cities are healthier and happier, research and culture rise, the air grows "
           "cleaner and crime falls.",
  icon=('A judge\'s gavel resting on a seedling',
        'A wooden gavel lying gently beside a young two-leaf seedling growing from a small mound of soil, a faint ring '
        'of tree growth lines behind them. Wood brown, fresh green and gold on a pale dawn ground.'))

# ======================================================================================================== PURPOSE
C(key='SPIRIT_OF_ADVENTURE', option='HZ_PURPOSE', name='Spirit of Adventure', tech='TECH_HZ_ANALOG_MISSIONS',
  fallback='TECH_EXOPLANET_DISCOVERY', after='CIVIC_HZ_GREAT_POWER_RIVALRY', before='CIVIC_HZ_HIGH_FRONTIER', upkeep='LOW',
  eff=[('iGreatPeopleRateModifier', 10), ('CommerceModifiers', (0, 2, 4, 0)), ('iWarWearinessModifier', -10)],
  flav=[('SCIENCE', 3), ('CULTURE', 2)],
  pedia="Some ages live for the first ascent and the farthest station. From 1 July 1957 to the end of 1958 scientists of "
        "sixty-seven countries joined in the International Geophysical Year, which filled Antarctica with research "
        "stations, sent the first satellites into orbit and led to the Antarctic Treaty, signed on 1 December 1959, which "
        "set the whole continent aside for peace and science. Later explorers rehearsed for other worlds: from 2000 crews "
        "lived in a Mars analogue station on Devon Island in the Canadian Arctic, and in the Mars-500 experiment of 2010 "
        "and 2011 six men spent 520 days sealed in a mock spacecraft in Moscow. A nation in love with the frontier breeds "
        "heroes and scientists, and bears the hardships of its expeditions without complaint.",
  strategy="The nation lives for the first ascent and the far station: great people appear sooner, research and culture "
           "rise and the people bear the hardships of war more calmly.",
  icon=('A flag on a snowy summit under a crescent planet',
        'A small bright flag planted on a sharp snowy mountain peak, a thin crescent of a red planet rising in the dark '
        'sky behind it. White snow, red and orange, on deep indigo.'))

# ======================================================================================================== LANGUAGE (new rungs)
# G / R are NOT written here: the generator takes them from DECISIONS_R11 6.4 by the rung's position (ie_live).
# ce = culture / espionage; every other line is at least as good as the rung before (brief: "a new one should be a win").
C(key='STANDARD_TONGUE', option='LANGUAGE', name='Standard Tongue', tech='TECH_HZ_STANDARD_LANGUAGES', fallback='TECH_HUMANISM',
  after='CIVIC_HZ_VERNACULAR', before='CIVIC_HZ_LANGUAGE_ACADEMIES', upkeep='MEDIUM', ce=(5, 0),   # review: upkeep = the NEXT rung's
  pair=[('BUILDING_HZ_LANGUAGE_ACADEMY', 1)],   # review: Hall of Glosses (Classical, widespread by now) dropped - AI trap over Academies
  eff=[('iNumCitiesMaintenanceModifier', -5), ('CivicAttitudeChanges', LANGUAGE_BLOCK)],   # review: no +1 happy (AI trap over Academies)
  flav=[('CULTURE', 4)],
  pedia="A realm speaks many dialects, but its laws and schools need one written standard. In 1446 King Sejong of Joseon "
        "promulgated the Hunminjeongeum, a new alphabet of twenty-eight letters meant for all his people. In 1492 Antonio "
        "de Nebrija gave Castilian its first grammar, in 1539 the Ordinance of Villers-Cotterets ordered that French alone "
        "be used in the legal acts of the kingdom, and in 1612 the Accademia della Crusca published its dictionary of "
        "Italian. Samuel Johnson's Dictionary of 1755 did the same work for English through one man's labour. A standard "
        "tongue lets officials, merchants and scholars across a whole country understand one another; the dialects live "
        "on at home, while the standard carries trade and learning.",
  strategy="One written standard for the whole realm: gold and research rise well above Vernacular Literature, its "
           "academies keep their cities content and every extra city costs a little less to govern.",
  icon=('An open dictionary with a single bold letter',
        'A thick open dictionary seen from the front, a single large ornate capital letter standing upright on its pages '
        'like a monument. Cream pages, deep red binding, gold letter on a dark blue ground.'))

C(key='AUXILIARY_LANGUAGE', option='LANGUAGE', name='Auxiliary Language', tech='TECH_HZ_CONSTRUCTED_LANGUAGES',
  fallback='TECH_TELEGRAPH', after='CIVIC_HZ_LANGUAGE_ACADEMIES', before='CIVIC_CODIFIED', upkeep='HIGH', ce=(6, 0),   # review: = the next rung's (Codified / World Language)
  pair=[('BUILDING_HZ_ESPERANTO_SOCIETY', 1)],
  eff=[('iForeignTradeRouteModifier', 10), ('iAttitudeShareMod', 1), ('iDistanceMaintenanceModifier', -10),
       ('CivicAttitudeChanges', LANGUAGE_BLOCK)],
  flav=[('CULTURE', 3), ('GOLD', 2)],
  pedia="Why should any nation have to learn its rival's tongue? Johann Martin Schleyer, a Catholic priest, offered "
        "Volapuk in 1879. In 1887 Ludwik Zamenhof, an eye doctor in Warsaw, published a slim book on a simpler language "
        "under the pen name Doktoro Esperanto, and in August 1905 its speakers held their first world congress at "
        "Boulogne-sur-Mer. In 1922 a report of the League of Nations Secretariat praised Esperanto as an auxiliary "
        "language, but France blocked any recommendation. In 1930 Charles Kay Ogden proposed Basic English, a core of 850 "
        "words. A neutral second language spoken beside the mother tongue opens markets and smooths diplomacy, and those "
        "who share it trust each other more.",
  strategy="A neutral second tongue for trade and diplomacy: gold and research climb a step above the language before it, routes to "
           "foreign cities pay more, distant cities cost less and nations that share it like each other.",
  icon=('A green star between two speech bubbles',
        'Two speech bubbles facing each other, one white and one pale blue, with a bright green five-pointed star in the '
        'space where they meet. Green, white and pale blue on a dark slate ground.'))

C(key='MACHINE_AIDED_TRANSLATION', option='LANGUAGE', name='Machine-Aided Translation', tech='TECH_HZ_MACHINE_TRANSLATION',
  fallback=None, after='CIVIC_HZ_MULTILINGUALISM', before='CIVIC_HZ_PLAIN_LANGUAGE', upkeep='MEDIUM', ce=(8, 0),
  pair=[('BUILDING_HZ_TRANSLATION_BUREAU', 1)],
  eff=[('iCivicHappiness', 1), ('iForeignTradeRouteModifier', 15), ('CivicAttitudeChanges', LANGUAGE_BLOCK)],   # review: +1 (Plain Language's), not +2
  flav=[('GOLD', 2), ('SCIENCE', 2)],
  pedia="In July 1949 Warren Weaver of the Rockefeller Foundation circulated a memorandum suggesting that computers might "
        "translate, treating a foreign text as a message in code. On 7 January 1954 Georgetown University and IBM showed "
        "a computer turning more than sixty Russian sentences into English, and hopes ran high until the ALPAC report of "
        "1966 judged the results poor and funding was cut. Narrow systems proved their worth: from 1977 METEO translated "
        "Canadian weather bulletins between English and French. Statistical methods learned from parallel texts in the "
        "1990s, and the Transformer network, described in 2017, was first built and tested for translation. When every "
        "document can be read in every tongue, trade and research cross borders as easily as they move at home.",
  strategy="Every document in every tongue: gold and research rise above Multilingualism, culture stays, cities stay "
           "content and routes to foreign cities pay much more.",
  icon=('A speech bubble split into two scripts by a circuit',
        'One speech bubble divided down the middle by a thin glowing circuit line, Latin letters on the left half and '
        'Cyrillic letters on the right. White, electric blue and amber on charcoal.'))

C(key='INTERSPECIES_ACCORD', option='LANGUAGE', name='Interspecies Accord', tech='TECH_HZ_INTERSPECIES_COMMUNICATION',
  fallback=None,   # review (decision 18): Interspecies Communication was dropped and no remaining technology of the
                   # Tongue (RL) lies between Plain Language (127) and Universal Translator (148): the rung is DROPPED and
                   # the ladder closes up (decision 6.4's positions)
  after='CIVIC_HZ_PLAIN_LANGUAGE', before='CIVIC_UNIVERSAL_TRANSLATOR', upkeep='EXTREME', ce=(4, 0),   # review: = Universal Translator's
  pair=[('BUILDING_HZ_CETACEAN_LISTENING_STATION', 1)],
  eff=[('iCivicHappiness', 1), ('iNumCitiesMaintenanceModifier', -10), ('CivicAttitudeChanges', LANGUAGE_BLOCK)],
  flav=[('CULTURE', 3), ('SCIENCE', 2)],
  pedia="Karl von Frisch showed that honeybees tell each other the direction and distance of food with a dance, work "
        "that earned him a share of the Nobel prize in 1973. In 1971 Roger Payne and Scott McVay described the long, "
        "repeated songs of humpback whales, and in 1980 Robert Seyfarth, Dorothy Cheney and Peter Marler showed that "
        "vervet monkeys give different alarm calls for leopards, eagles and snakes, and that listeners answer each one "
        "correctly. In 2024 researchers using machine learning reported that the clicking codas of sperm whales vary in "
        "rhythm and tempo in ways that may form a combinatorial system. A society that listens to other minds learns "
        "from them, treats the living world with respect, and finds its own people calmer and prouder for it.",
  strategy="The empire listens to bees, whales and monkeys: gold and research rise above Plain Language, culture grows, cities "
           "stay content and every extra city costs less to govern.",
  icon=('A whale tail and a sound wave forming one curve',
        'The raised tail fluke of a whale whose outline flows into a smooth sound-wave line that runs across to a small '
        'human ear. Deep ocean blue, white and soft gold.'))

C(key='HABITAT_CREOLES', option='LANGUAGE', name='Habitat Creoles', tech='TECH_HZ_COLONY_DIALECTS', fallback=None,
  after='CIVIC_TELEPATHIC', before='CIVIC_XENOSEMIOTIC', upkeep='EXTREME', ce=(16, -5),
  pair=[('BUILDING_HZ_HABITAT_CREOLE_SOCIETY', 1), ('BUILDING_HZ_LINGUA_FRANCA_SCHOOL', 1)],
  eff=[('iCivicHappiness', 1), ('iOtherAreaMaintenanceModifier', -10), ('CivicAttitudeChanges', LANGUAGE_BLOCK)],   # review: +1 (Pansemiotics'), not +2
  flav=[('CULTURE', 4), ('SCIENCE', 2)],
  pedia="Small communities cut off from the wider world soon speak in their own way. The mutineers of the Bounty, who "
        "seized their ship in 1789, settled Pitcairn with the Polynesians who came with them, and their descendants speak "
        "Pitkern, a blend of eighteenth-century English and Tahitian. The islanders of Tristan da Cunha, descended from a "
        "few settlers who stayed when a British garrison left in 1817, developed an English of their own. Even one "
        "Antarctic winter is enough: in 2019 phoneticians reported that the accents of a "
        "small wintering crew had begun to converge into something new. Between habitats spread across the Solar System, "
        "where a radio message from Mars takes between three and twenty-two minutes to reach Earth, every settlement will "
        "grow a speech of its own. Translation machines bridge them, and each habitat's tongue becomes a source of pride.",
  strategy="Each habitat's own speech, bridged by machines: gold and research rise above Telepathic, culture grows, "
           "espionage suffers less, cities stay content and settlements on other lands cost less.",
  icon=('Three small habitats linked by speech bubbles',
        'Three small round space habitats floating in a row, each with a tiny speech bubble of a different colour, the '
        'bubbles joined by a thin bright line. Silver, orange, teal and violet on a black starfield.'))


# ---------------------------------------------------------------------------------------------------------------- technologies
def window_cols(e, live_cols):
    lo = live_cols.get(e['after']) if e.get('after') else None
    hi = live_cols.get(e['before']) if e.get('before') else None
    return lo, hi


def inside(col, lo, hi, strict):
    if col is None:
        return False
    if lo is not None and not col > lo:
        return False
    if hi is not None and not (col < hi if strict else col <= hi):
        return False
    return True


def resolve(live_cols):
    """sets e['use'] (tech or None = dropped), e['col'] (column or None), e['how'] for every civic; returns log lines"""
    T = L.techs()
    log = []
    for e in CIVICS:
        lang = e['option'] == 'LANGUAGE'
        lo, hi = window_cols(e, live_cols)
        e['window'] = (lo, hi)
        rec = T.get(e['tech'])
        # review r11-rev-c: a Language rung stays on its thread technology wherever the plan puts it (decision 6.4: a rung
        # that lands on the other side of a neighbour SWAPS values with it - ladder() does that); only a column that
        # equals another language rung's column is refused (the order would be undefined)
        lang_cols = set(v for k, v in live_cols.items() if k in L.LADDER_NAMES and v is not None) if lang else set()
        if (lang and rec and rec['src'] in ('live', 'plan') and rec['col'] is not None and rec['col'] >= 25
                and rec['col'] not in lang_cols):
            e['use'], e['col'], e['how'] = e['tech'], rec['col'], 'plan' if rec['src'] == 'plan' else 'live'
            if not inside(rec['col'], lo, hi, lang):
                log.append('LOUD: %s at column %s is outside its planned neighbours %s-%s: it keeps its technology and '
                           'takes the value of its position (decision 6.4 swap)' % (e['key'], rec['col'], lo, hi))
        elif rec and rec['src'] in ('live', 'plan') and inside(rec['col'], lo, hi, lang):
            e['use'], e['col'], e['how'] = e['tech'], rec['col'], 'plan' if rec['src'] == 'plan' else 'live'
        elif rec and rec['src'] == 'draft':
            e['use'], e['col'], e['how'] = e['tech'], None, 'PROVISIONAL (draft tech not yet placed)'
        else:
            why = 'not in the plan' if not rec else 'column %s outside the window %s-%s' % (rec['col'], lo, hi)
            if e['fallback']:
                f = T.get(e['fallback'])
                if not f or not inside(f['col'], lo, hi, lang):
                    raise SystemExit('%s: fallback %s is not inside its window %s-%s' % (e['key'], e['fallback'], lo, hi))
                e['use'], e['col'], e['how'] = e['fallback'], f['col'], 'FALLBACK (%s %s)' % (e['tech'], why)
                log.append('LOUD: %s uses its fallback %s - %s %s' % (e['key'], e['fallback'], e['tech'], why))
            else:
                e['use'], e['col'], e['how'] = None, None, 'DROPPED (%s %s)' % (e['tech'], why)
                log.append('LOUD: %s DROPPED - %s %s, no live fallback' % (e['key'], e['tech'], why))
        # decision 14: the Language rungs name RL's buildings (+1 happy) - only those that are there when the civic is:
        # same technology, or a placed technology at an earlier or equal column
        rl = L.staged_buildings('RL')
        e['pairs_ok'] = []
        for b, n in e.get('pair', []):
            bt = rl.get(b)
            if not bt or not e['use']:
                if not bt:
                    log.append('LOUD: %s pairing %s not staged by RL - left out' % (e['key'], b))
                continue
            bc, cc = T.get(bt, {}).get('col'), e['col']
            if bt == e['use'] or (bc is not None and cc is not None and bc <= cc):
                e['pairs_ok'].append((b, n))
            else:
                log.append('LOUD: %s pairing %s left out (its technology %s is not there by %s)' % (e['key'], b, bt, e['use']))
        u = T.get(e['use']) if e['use'] else None
        e['era'] = (u or {}).get('era') or (rec or {}).get('era')
    return log


def ladder(live_lang):
    """live_lang: Type -> (col, upkeep, happy, maint dict) of the live Language civics. Returns (rows, log): rows =
    [(position, Type, col, assumed, G, R, C, E)] in ladder order after the install; new rungs get e['gr']."""
    log = []
    rungs = []
    for t, v in live_lang.items():
        rungs.append((v[0], 0, t, False))
    for e in CIVICS:
        if e['option'] != 'LANGUAGE' or not e['use']:
            continue
        col, assumed = e['col'], False
        if col is None:
            lo, hi = e['window']
            col, assumed = (lo + hi) / 2.0, True
        rungs.append((col, 1, 'CIVIC_HZ_' + e['key'], assumed))
    rungs.sort()
    order = [r[2] for r in rungs]
    named = [t for t in L.LADDER_NAMES if t in order]
    unknown = [t for t in order if t not in L.LADDER_NAMES]
    if unknown:
        raise SystemExit('language civics outside decision 6.4: %s' % unknown)
    vals = sorted(L.LADDER_TABLE[L.LADDER_NAMES.index(t)] for t in named)
    gr = dict(zip(order, vals))
    if order != named:
        log.append('LOUD: the ladder order on the new grid differs from decision 6.4 - values follow POSITIONS (swap):')
        for t in order:
            want = L.LADDER_TABLE[L.LADDER_NAMES.index(t)]
            if gr[t] != want:
                log.append('LOUD:   %s takes %d/%d instead of 6.4\'s %d/%d%s' % (t, gr[t][0], gr[t][1], want[0], want[1],
                           '  <- an EXISTING civic: the install engineer must apply this value' if t in live_lang else ''))
    dropped = [t for t in L.LADDER_NAMES if t not in order]
    for t in dropped:
        log.append('LOUD: rung %s is not on the ladder (dropped)' % t)
    cemap = dict((('CIVIC_HZ_' + e['key']), e['ce']) for e in CIVICS if e['option'] == 'LANGUAGE')
    rows = []
    for i, (col, _n, t, assumed) in enumerate(rungs):
        c, es = cemap.get(t) or L.LADDER_CE[t]
        rows.append((i, t, col, assumed, gr[t][0], gr[t][1], c, es))
    for e in CIVICS:
        if e['option'] == 'LANGUAGE' and e['use']:
            e['gr'] = gr['CIVIC_HZ_' + e['key']]
    return rows, log


def live_facts():
    T = L.techs()
    cols, lang = {}, {}
    for src, el in L.live_civics():
        t = el.findtext('Type')
        tech = el.findtext('TechPrereq') or 'NONE'
        col = -1 if tech == 'NONE' else T.get(tech, {}).get('col')
        cols[t] = col
        if el.findtext('CivicOptionType') == 'CIVICOPTION_LANGUAGE':
            lang[t] = (col,)
    return cols, lang


# ---------------------------------------------------------------------------------------------------------------- writer
ORDER = ['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq', 'iAnarchyLength', 'Upkeep',
         'iAIWeight', 'iGreatPeopleRateModifier', 'iGreatGeneralRateModifier', 'iStateReligionGreatPeopleRateModifier',
         'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iHomeAreaMaintenanceModifier',
         'iOtherAreaMaintenanceModifier', 'iCorporationMaintenanceModifier', 'iExtraHealth', 'iFreeExperience',
         'iWorkerSpeedModifier', 'iImprovementUpgradeRateModifier', 'iMilitaryProductionModifier',
         'iFreeUnitUpkeepMilitaryPopPercent', 'iHappyPerMilitaryUnit', 'iMaxConscript', 'iExpInBorderModifier',
         'iLargestCityHappiness', 'iCivicHappiness', 'iWarWearinessModifier', 'iFreeSpecialist', 'iTradeRoutes', 'bNoForeignTrade',
         'bNoCorporations', 'bNoForeignCorporations', 'iCivicPercentAnger', 'bStateReligion', 'bNoNonStateReligionSpread',
         'iStateReligionHappiness', 'iNonStateReligionHappiness', 'iStateReligionUnitProductionModifier',
         'iStateReligionBuildingProductionModifier', 'iStateReligionFreeExperience', 'YieldModifiers', 'CapitalYieldModifiers',
         'TradeYieldModifiers', 'CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces',
         'SpecialistCommercePercentChanges', 'Hurrys', 'SpecialistValids', 'BuildingHappinessChanges', 'BuildingHealthChanges',
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iNationalCaptureProbabilityModifier',
         'iNationalCaptureResistanceModifier', 'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers',
         'BuildingProductionModifiers', 'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges',
         'iPopulationgrowthratepercentage', 'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
         'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
         'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
         'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
         'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
         'Flavors': ('Flavor', 'FlavorType', 'iFlavor')}
ANARCHY = {'WELFARE': 0, 'IMMIGRATION': 0, 'GARBAGE': 0, 'LANGUAGE': 0, 'EDUCATION': 0}   # free-switching categories


def xml_value(tag, v):
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'CivicAttitudeChanges':
        return [('CivicAttitudeChange', [('CivicType', c), ('iAttitudeChange', n), ('Description', k)]) for c, n, k in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
    if tag == 'ImprovementYieldChanges':      # live shape: Horizons_TI CIVIC_HZ_OPEN_FIELDS
        return [('ImprovementYieldChange', [('ImprovementType', i), ('ImprovementYields', [('iYield', x) for x in y])])
                for i, y in v]
    assert isinstance(v, (int, str)), (tag, v)
    return v


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def effects(e):
    eff = list(e['eff'])
    if e.get('pairs_ok'):
        eff.append(('BuildingHappinessChanges', e['pairs_ok']))
    if e['option'] == 'LANGUAGE':
        g, r = e['gr']
        c, es = e['ce']
        eff.insert(0, ('CommerceModifiers', (g, r, c, es)))
    return eff


def civic_tags(e):
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', 'CIVICOPTION_' + e['option']), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['use']), ('iAnarchyLength', ANARCHY.get(e['option'], 1)), ('Upkeep', 'UPKEEP_' + e['upkeep'])]
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += effects(e)
    d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maintenance %+d', 'iNumCitiesMaintenanceModifier': 'city-count maintenance %+d',
         'iOtherAreaMaintenanceModifier': 'other-area maintenance %+d', 'iWarWearinessModifier': 'war weariness %+d',
         'iGreatPeopleRateModifier': 'great people %+d', 'iCivicPercentAnger': 'anger %+d percent of citizens',
         'iWorkerSpeedModifier': 'workers %+d', 'iExtraHealth': '%+d health', 'iAttitudeShareMod': 'AI attitude %+d between players of this civic',
         'iPopulationgrowthratepercentage': 'food to grow %+d percent', 'iForeignTradeRouteModifier': 'foreign routes %+d percent'}
    if tag in s:
        return s[tag] % v
    if tag == 'iTradeRoutes':
        return '%+d trade route' % v
    if tag in YIELD3:
        return {'YieldModifiers': 'yields', 'CapitalYieldModifiers': 'capital yields', 'TradeYieldModifiers': 'trade yields'}[tag] + \
            ' %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return 'commerce %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower().replace('_', ' '), n) for p, n in v)
    if tag == 'CivicAttitudeChanges':
        if v in (LANGUAGE_BLOCK, GARBAGE_BLOCK):
            return 'the category attitude block'
        return '; '.join('AI attitude %+d toward %s' % (n, c.replace('CIVIC_', '').replace('_', ' ').title()) for c, n, k in v)
    if tag == 'ImprovementYieldChanges':
        return ', '.join('%s %s' % (i.replace('IMPROVEMENT_', '').replace('_', ' ').title(), '/'.join(map(str, y))) for i, y in v)
    if tag == 'SpecialistValids':
        return 'unlimited ' + ', '.join(t.replace('SPECIALIST_', '').title() + 's' for t, n in v)
    if tag == 'Hurrys':
        return 'gold hurry'
    if tag in PAIRS:
        return '; '.join('%s %+d' % (t.split('_', 1)[1].replace('_', ' ').title(), n) for t, n in v)
    return '%s %s' % (tag, v)


def summary(e):
    parts = [short(k, v) for k, v in effects(e)]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    live_cols, live_lang = live_facts()
    log = resolve(live_cols)
    rows, llog = ladder(live_lang)
    log += llog
    problems = []
    for e in CIVICS:
        k = e['key']
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
            if '--' in s:
                problems.append('%s %s: double hyphen' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 2:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    live = [e for e in CIVICS if e['use']]
    mod = os.path.join(IE, 'Modules', 'Horizons')
    txt = os.path.join(IE, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch IE (round 11 "Grandeur"): %d civics - new civics in live categories (part 2) and new '
           'rungs of the Language ladder. Generated by _work\\gen_ie.py - do not edit by hand. -->' % len(live),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in live:
        xml.append('\t\t<CivicInfo>')
        for tag, v in civic_tags(e):
            emit(xml, 3, tag, xml_value(tag, v))
        xml.append('\t\t</CivicInfo>')
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_IE_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    used_extra = set()
    for e in live:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
        for tag, v in e['eff']:
            if tag == 'CivicAttitudeChanges':
                used_extra.update(r[2] for r in v)
    for k, v in EXTRA_TEXT:
        if k in used_extra:
            text(k, v)
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_IE_CIV4GameText.xml'), t)

    cat = {'HZ_FOREIGN': 'Foreign Policy', 'HZ_JUSTICE': 'Justice', 'HZ_PURPOSE': 'Purpose'}
    rows_art = ['id\tkind\tsubject\tbrief']
    for e in live:
        rows_art.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                                   'Civic button for "%s" (category %s). %s One bold symbol, no text, readable at 48 pixels.'
                                   % (e['name'], cat.get(e['option'], e['option'].title()), e['icon'][1]))))
    write(os.path.join(IE, 'art_IE.tsv'), rows_art)

    T = L.techs()
    tab = ['category\tname\ttype\tera\ttech\tcol\thow\tupkeep\tanarchy\teffects']
    for e in CIVICS:
        tab.append('\t'.join((cat.get(e['option'], e['option'].title()), e['name'], 'CIVIC_HZ_' + e['key'],
                              (e['era'] or '-').replace('C2C_ERA_', '').title(), e['use'] or '-', str(e['col']), e['how'],
                              e['upkeep'], str(ANARCHY.get(e['option'], 1)), summary(e) if e['use'] else '-')))
    write(os.path.join(HERE, 'table_IE.txt'), tab)

    lad = ['pos\tcivic\tcol\tG/R/C/E']
    for i, ty, col, assumed, g, r, c, es in rows:
        lad.append('%d\t%s\t%s%s\t%d/%d/%d/%d' % (i, ty, col, ' (assumed: unplaced draft tech)' if assumed else '', g, r, c, es))
    write(os.path.join(HERE, 'ladder_IE.txt'), lad)

    print('civics %d written (%d dropped); plan %s' % (len(live), len(CIVICS) - len(live), 'FINAL' if L.plan_final() else 'partial'))
    for e in CIVICS:
        print('  %-12s %-26s %-36s col %-5s %-9s %s' % (e['option'].replace('HZ_', ''), e['name'], e['use'] or '-', e['col'],
                                                    e['upkeep'], e['how'] if e['how'] not in ('live', 'plan') else ''))
        print('               pedia %d w, strategy %d w | %s' % (words(e['pedia']), words(e['strategy']),
                                                              summary(e) if e['use'] else '-'))
    print('ladder: ' + ' < '.join('%s %d/%d%s' % (ty.replace('CIVIC_HZ_', '').replace('CIVIC_', '').title(), g, r,
                                                   '*' if ty.startswith('CIVIC_HZ_') and ty[9:] in [x['key'] for x in CIVICS] else '')
                                  for i, ty, col, assumed, g, r, c, es in rows))
    for l in log:
        print(l)
    print('written: Horizons_IE_CIV4CivicInfos.xml, Horizons_IE_CIV4GameText.xml, art_IE.tsv, _work\\table_IE.txt, _work\\ladder_IE.txt')


if __name__ == '__main__':
    main()
