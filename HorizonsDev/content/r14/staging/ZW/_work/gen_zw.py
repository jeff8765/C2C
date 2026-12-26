# -*- coding: ascii -*-
"""Generator for batch ZW (round 14 "Cavalcade", civics V2): 21 SIDEGRADES below column 120 in live categories - the V2 rows
of content\\r14\\plan\\civics_r14.tsv less the two Military rows (decision 11: Military is full) and less Deposit Return
(decision 10: Garbage would reach 22 with ZW + ZX; Deposit Return is the weakest new Garbage row, see notes_ZW.md).

    python gen_zw.py        writes Modules\\Horizons\\Horizons_ZW_CIV4CivicInfos.xml, the GameText file, _work\\art_ZW.tsv,
                            _work\\table_ZW.txt (writer: ..\\..\\ZV\\_work\\civwriter_r14.py)
    then python ..\\..\\ZV\\_work\\side_r14.py ZW   (sidegrade test against both live neighbours, 16 and 160 cities)

ONE table (CIVICS, filled by C(...)) holds every name, number and text. Rules of the numbers (notes_ZW.md):
  * a sidegrade trades something real for something real against BOTH live neighbours in its category (the nearest live civic
    at or below its column and the nearest above): 2-4 lines + upkeep, none simply better or simply worse;
  * upkeep / anarchy as the category has them (anarchy 0 in Welfare, Education, Immigration, Garbage; 1 elsewhere);
    category conventions kept: Garbage = the live attitude block, Workforce = modern specialists + free-labour happiness,
    Currency = gold hurry; iAIWeight 2-4 only where a main line is invisible to the AI (properties, attitude);
  * no iInflation, no new tag kinds except ImprovementYieldChanges (live in Agriculture: Open-Field System, Improving Landlords).
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'ZV', '_work'))
import civwriter_r14 as W

BATCH = 'ZW'
CIVICS = []


def C(**k):
    CIVICS.append(k)


# category conventions, verbatim from the live civics (core CIV4CivicInfos.xml; Horizons IE / TI)
GARBAGE_BLOCK = [('CIVIC_WASTE_TO_SEA', -1, 'TXT_KEY_CIVIC_ATTITUDE_SEA_TRASH_TO_EVERYONE'),
                 ('CIVIC_WASTE_EXPORTATION', -1, 'TXT_KEY_CIVIC_ATTITUDE_EXPORT_TRASH_TO_EVERYONE')]
MODERN_WORK = [('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_ENGINEER', 1), ('SPECIALIST_MERCHANT', 1), ('SPECIALIST_DOCTOR', 1)]
FREE_LABOUR = [('BUILDING_WORLDVIEW_SLAVERY_ACTIVE', -3), ('BUILDING_EFFECT_EMANCIPATION_PROCLAMATION', 1)]
GOLD_HURRY = [('HURRY_GOLD', 1)]
EXTRA_TEXT = [('TXT_KEY_CIVIC_ATTITUDE_HZ_ZW_AID', '%D1_AttitudeChange: "Our aid helps you go your own way"')]

# ========================================================================================================== RELIGION
# live: Civil Religion 92 | Interfaith Dialogue 103 | (here 112) | Liberation Theology 137
C(key='MEGACHURCHES', option='RELIGION', optname='Religion', kind='sidegrade', name='Megachurches',
  tech='TECH_URBAN_CULTURE', upkeep='LOW', anarchy=1,
  eff=[('bStateReligion', 1), ('iStateReligionHappiness', 1), ('iLargestCityHappiness', 1),
       ('iStateReligionBuildingProductionModifier', 15), ('CommerceModifiers', (3, -1, 0, 0))],
  flav=[('RELIGION', 3), ('GOLD', 2)],
  pedia="A megachurch is usually defined, after the Hartford Institute for Religion Research, as a Protestant congregation "
        "that draws at least two thousand worshippers on an average weekend. The first in the United States is often "
        "counted as the Angelus Temple, founded in Los Angeles in 1923 with an auditorium of 5,300 seats. Between 1955 and "
        "1992 more than 350 were founded in the United States, and they spread fastest in the 1980s and 1990s. Great "
        "congregations also rose in South Korea, where the Yoido Full Gospel Church counted more than 830,000 members in "
        "2007. A study of 2020 found that most American megachurches ran several sites and held about seven services each "
        "weekend. They gather the faithful of a big city into one hall and build from the giving of the congregation.",
  strategy="Faith gathers in great halls: followers of the state religion and the largest cities grow more content, "
           "religious buildings rise faster and offerings add gold, at the cost of research and of the tolerance of "
           "Interfaith Dialogue.",
  icon=("A wide modern church auditorium with a simple cross",
        "A broad low-domed modern church auditorium seen from outside at dusk, a tall plain cross above the entrance and "
        "crowds streaming in. White and gold on deep blue."))

# =========================================================================================================== WELFARE
# live: Socialized 84 | (here 95) | National Insurance 105 | (here 116) | Universal Basic Income 126
C(key='MOTHERS_PENSIONS', option='WELFARE', optname='Welfare', kind='sidegrade', name="Mothers' Pensions",
  tech='TECH_HZ_CHILD_PROTECTION', upkeep='MEDIUM', anarchy=0, ai=2,
  eff=[('iExtraHealth', 1), ('CommerceModifiers', (-3, 0, 0, 0)), ('BuildingHappinessChanges', [('BUILDING_ORPHANAGE', 1)]),
       ('iPopulationgrowthratepercentage', -10)],
  flav=[('GROWTH', 4)],
  pedia="Mothers' pensions were cash allowances paid by American states and counties to mothers, most of them widows, who "
        "raised children alone. They grew out of the Progressive Era: women's clubs and women's magazines campaigned for "
        "them, and the vote won by women in 1919 made politicians listen. Illinois introduced the first successful "
        "statewide programme in 1911, and other states followed. The sums were small; nearly every state set a monthly "
        "maximum of a few dollars for the first child and less for each further child, and juvenile courts or county "
        "welfare boards decided who qualified. The pensions let poor mothers keep their children at home instead of "
        "giving them up to institutions, and they were the forerunner of Aid to Dependent Children in the Social Security "
        "Act of 1935.",
  strategy="Mothers raising children alone receive a small allowance: families grow faster, cities are a little "
           "healthier and orphanages bring content, for a moderate upkeep and some gold.",
  icon=("A mother holding two children's hands under a coin",
        "A mother in a plain early twentieth century dress holding the hands of two small children, a large silver coin "
        "shining above them. Sepia and soft blue, homely and dignified."))

C(key='NEGATIVE_INCOME_TAX', option='WELFARE', optname='Welfare', kind='sidegrade', name='Negative Income Tax',
  tech='TECH_HZ_NATIONAL_ACCOUNTS', upkeep='HIGH', anarchy=0, ai=2,
  eff=[('iCivicHappiness', 1), ('YieldModifiers', (0, 0, 1)), ('CommerceModifiers', (-3, 0, 0, 0)),
       ('PropertyManipulators', [('PROPERTY_CRIME', -3)])],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  pedia="A negative income tax pays money to people whose income falls below a threshold, instead of taxing them, and "
        "withdraws the payment step by step as their earnings rise. Juliet Rhys-Williams proposed such a scheme in Britain "
        "while the Beveridge Report was being prepared in the early 1940s, and Milton and Rose Friedman made it famous "
        "with a concrete proposal in Capitalism and Freedom in 1962; in their plan most other benefits would end. The "
        "United States government sponsored experiments from 1968 to 1982 to measure its effect on work. In Canada the "
        "Mincome project in Manitoba, closed in 1979, let any household of the town of Dauphin apply; a later study found "
        "that hospital visits there fell by 8.5 percent. A single cheque replaces a maze of separate programmes.",
  strategy="One payment to the poor replaces many programmes: cities spend more freely, grow a little more content and "
           "suffer less crime, at a high upkeep and some gold.",
  icon=("A tax form whose minus sign turns into a coin",
        "A printed tax form with a large bold minus sign that curls into a falling gold coin. Pale paper, black ink, one "
        "gold accent on slate grey."))

# ========================================================================================================== CURRENCY
# live: Gold Standard / Fiat Money 72 | (here 88) | Credit / Bretton Woods Order 100
C(key='MONETARY_UNION', option='CURRENCY', optname='Currency', kind='sidegrade', name='Monetary Union',
  tech='TECH_HZ_INTERNATIONAL_ORGANIZATIONS', upkeep='MEDIUM', anarchy=1,
  eff=[('iTradeRoutes', 1), ('YieldModifiers', (0, 0, 2)), ('TradeYieldModifiers', (0, 0, 5)), ('CommerceModifiers', (3, 0, 0, 0)), ('iAttitudeShareMod', 1),
       ('iForeignTradeRouteModifier', 20)],
  conv=[('Hurrys', GOLD_HURRY)],
  flav=[('GOLD', 4)],
  pedia="By the Monetary Convention of 23 December 1865 Belgium, France, Italy and Switzerland agreed to strike their coins "
        "to the specifications of the French franc, so that the coins of each passed freely in the others. Greece joined "
        "on 10 April 1867, and Finland, Serbia and Bulgaria adopted the system later. This Latin Monetary Union covered "
        "coins only and never paper money; it slowly lost its purpose and was quietly disbanded in 1926. Denmark and Sweden "
        "formed the Scandinavian Monetary Union on 5 May 1873, and Norway joined in 1875. Its members kept separate "
        "currencies at a fixed gold parity, yet in practice each krone was accepted as good as local money throughout the "
        "region. A union smooths trade among its members, but no member controls its money alone.",
  strategy="Coins pass freely among partners: you gain a trade route, commerce, trade and foreign routes pay more and "
           "members of the union like each other, but your own gold rate is lower than under the Gold Standard.",
  icon=("Three different coins fused into one",
        "Three gold coins of different designs overlapping and fusing into one bright coin in the middle, thin chains "
        "linking them. Gold on dark blue."))

# ========================================================================================================= WORKFORCE
# live: Collective Bargaining 104 | (here 111, 117) | Remote Work 122 | Teleoperated Labor 134
C(key='FLEXITIME', option='WORKFORCE', optname='Workforce', kind='sidegrade', name='Flexitime',
  tech='TECH_HZ_TRAFFIC_CONTROL', upkeep='MEDIUM', anarchy=1,
  eff=[('iCivicHappiness', 1), ('iLargestCityHappiness', 1), ('YieldModifiers', (0, -2, 3))],
  conv=[('SpecialistValids', MODERN_WORK), ('BuildingHappinessChanges', FREE_LABOUR)],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  pedia="Flexitime lets employees choose when they begin and end their working day, within limits. Most schemes set a core "
        "period in which everyone must be at work and flexible time around it, and count the hours over a day, a week or "
        "a month, provided the necessary work is done. The idea is credited in part to Christel Kammerer, and in 1971 "
        "Flextime was registered as a trademark in Britain. Its advantages were plain in "
        "crowded cities: workers could match their hours to the timetables of public transport and to the schedules of "
        "their children, and avoid the rush hour. German writers note that gliding hours relieve commuter traffic in "
        "congested regions. The price is fewer hours in which the whole team works side by side.",
  strategy="Workers choose their own hours: cities, the largest above all, grow more content and commerce rises, at the "
           "cost of a little production.",
  icon=("A clock face with a sliding band of hours",
        "A large office clock face with a coloured band across the dial that slides between morning and evening hours, "
        "a small commuter train passing below. Teal and white on charcoal."))

C(key='CODETERMINATION', option='WORKFORCE', optname='Workforce', kind='sidegrade', name='Codetermination',
  tech='TECH_HZ_OCCUPATIONAL_SAFETY', upkeep='HIGH', anarchy=1,
  eff=[('iCivicPercentAnger', -5), ('YieldModifiers', (0, 4, 0)), ('CommerceModifiers', (-1, 0, 0, 0))],
  conv=[('SpecialistValids', MODERN_WORK), ('BuildingHappinessChanges', FREE_LABOUR)],
  flav=[('PRODUCTION', 3), ('GROWTH', 1)],
  pedia="Codetermination, in German Mitbestimmung, gives the workers of large firms seats on the supervisory board that "
        "appoints and controls the management. It began in coal mining and in iron and steel: a federal law passed in "
        "April 1951 and in force from June of that year gave the workers of such firms with more than 1,000 employees full "
        "parity with the shareholders on the board. The Codetermination Act of 1976 widened the principle: in any company "
        "with more than 2,000 employees the workers elect half of the supervisory board, while the chairman is a "
        "shareholder appointee. Companies with more than 500 employees give a third of the seats to the workforce, and "
        "elected works councils represent the staff in daily matters. Labour shares in decisions it once could only "
        "resist.",
  strategy="Workers sit on the boards of large firms: anger in growing cities falls and production rises, while gold "
           "comes in more slowly than under Remote Work.",
  icon=("A boardroom table shared by a hard hat and a briefcase",
        "A long boardroom table seen from above, a worker's hard hat and a manager's briefcase facing each other across it "
        "with equal chairs. Steel grey and safety yellow."))

# ========================================================================================================= EDUCATION
# live: Mass Higher Education 100 | (here 115) | Open Learning 126
C(key='COMPREHENSIVE_SCHOOLS', option='EDUCATION', optname='Education', kind='sidegrade', name='Comprehensive Schools',
  tech='TECH_HZ_COGNITIVE_SCIENCE', upkeep='MEDIUM', anarchy=0, ai=3,
  eff=[('iGreatPeopleRateModifier', -10), ('CommerceModifiers', (0, 5, 0, 0)),
       ('PropertyManipulators', [('PROPERTY_EDUCATION', 15)]), ('BuildingProductionModifiers', [('BUILDING_HIGH_SCHOOL', 20)])],
  flav=[('SCIENCE', 4)],
  pedia="A comprehensive school takes all the children of its area, whatever their ability, instead of selecting them for "
        "separate schools. In England and Wales comprehensives began as experiments in the 1940s; the first in Wales was "
        "Holyhead County School on Anglesey in 1949. The great expansion followed a decision of 1965 by Anthony Crosland, "
        "Secretary of State for Education, carried out through Circular 10/65, which asked the local education "
        "authorities to plan the conversion of their secondary schools from the tripartite system. In Finland and Sweden "
        "the grundskola likewise replaced the older folk school with one common school that aims to give every pupil an "
        "equal chance of further education; Finland introduced it in the 1970s. A whole generation is educated together, "
        "and fewer prodigies are singled out.",
  strategy="Every child shares one school: research and education rise everywhere and high schools are built faster, but "
           "fewer great people emerge than under Mass Higher Education.",
  icon=("A single school door with many children entering",
        "A wide modern school entrance with one open door, many children of different heights walking in together under "
        "a plain clock. Brick red and sky blue."))

# ======================================================================================================= IMMIGRATION
# live: Right of Asylum 104 | Points-Based Immigration 109 | (here 113, 116) | Climate Passport 139
C(key='FAMILY_REUNIFICATION', option='IMMIGRATION', optname='Immigration', kind='sidegrade', name='Family Reunification',
  tech='TECH_HZ_AIRLINES', upkeep='MEDIUM', anarchy=0,
  eff=[('iCivicHappiness', 1), ('CommerceModifiers', (-2, 0, 0, 0)), ('iPopulationgrowthratepercentage', -15)],
  flav=[('GROWTH', 4)],
  pedia="Family reunification lets residents bring their close relatives to live with them. The Immigration and "
        "Nationality Act of 1965, the Hart-Celler Act, abolished the national origins formula that since the 1920s had "
        "favoured immigrants from northern and western Europe, and created a seven-category preference system that gave "
        "priority to relatives of people already in the United States. President Lyndon Johnson signed it at the foot of "
        "the Statue of Liberty. In the compromise that passed, reunion with family weighed more than labour or skills, and "
        "chains of relatives came to dominate later immigration. In Europe a large part of immigrants also arrive through "
        "family reunification rules, which many countries have lately tightened, while the free movement rules of the "
        "European Union give citizens of member states the same right at little cost.",
  strategy="Migrants bring their families: cities grow faster and are more content, but gold is lower and great people "
           "rarer than under Points-Based Immigration.",
  icon=("An arrivals gate with a family embracing",
        "An airport arrivals gate where a grandmother, parents and a child embrace beside a suitcase, an aeroplane shape "
        "above. Warm orange and white on navy."))

C(key='DIASPORA_BONDS', option='IMMIGRATION', optname='Immigration', kind='sidegrade', name='Diaspora Bonds',
  tech='TECH_HZ_GUEST_WORK', upkeep='MEDIUM', anarchy=0,
  eff=[('CommerceModifiers', (5, 0, 0, 0)), ('iForeignTradeRouteModifier', 15), ('iPopulationgrowthratepercentage', 10)],
  flav=[('GOLD', 4)],
  pedia="Diaspora bonds are government loans sold to a country's emigrants and their descendants, who lend out of loyalty "
        "as much as for the interest. The model is Israel Bonds. David Ben-Gurion, Israel's first prime minister, "
        "conceived them after the war of 1948, when the young state was critically short of economic resources, and the "
        "first Independence Issue was offered in 1951. Sales have grown steadily since then, and total sales worldwide "
        "exceed fifty-four billion dollars; American state and municipal pension and treasury funds alone have invested "
        "more than three billion. A state that courts its diaspora turns emigration from a loss into a source of capital "
        "and keeps its ties with the people who left, though their children grow up and raise families abroad.",
  strategy="Emigrants lend to the homeland: gold and foreign trade routes rise, but cities grow more slowly than under "
           "Points-Based Immigration.",
  icon=("A bond certificate carried across the sea by a paper plane",
        "An ornate bond certificate folded into a paper plane flying over a stylised sea toward a small homeland coast. "
        "Cream paper, green guilloche and blue sea."))

# ======================================================================================================= AGRICULTURE
# live: Agricultural Guilds 51 | (here 60) | Private Owned 71 | Improving Landlords 72
C(key='SHARECROPPING', option='AGRICULTURE', optname='Agriculture', kind='sidegrade', name='Sharecropping',
  tech='TECH_HZ_PUTTING_OUT_SYSTEM', upkeep='LOW', anarchy=1,
  eff=[('iImprovementUpgradeRateModifier', -10), ('iCivicHappiness', -1),
       ('ImprovementYieldChanges', [('IMPROVEMENT_FARM', (0, 0, 1))])],  # r14-rev-c: was (1, 0, 1)
  flav=[('GOLD', 3), ('GROWTH', 1)],  # r14-rev-c: was GROWTH 3, GOLD 2
  pedia="Under sharecropping a landowner provides the land and often seed, stock or tools, and the cropper pays him a share "
        "of the harvest, typically one half to two thirds. Italian law called it mezzadria and French law metayage, both "
        "meaning halving. In northern Italy and southeastern France the crowded countryside after the Black Death made the "
        "system attractive to owners and farmers alike, since free land was scarce. "
        "Contracts varied: sometimes the landlord supplied all the stock, sometimes only half of the seed and cattle. "
        "Sharecropping spread widely in the American South after the Civil War, and a French form survived in Reunion "
        "until it was abolished in 2006. The cropper gains a farm, but neither party has much reason to improve it.",
  strategy="Croppers pay the landlord half the harvest: every farm yields more commerce, but the countryside is "
           "less content and improvements mature more slowly.",
  icon=("A sheaf of wheat split in two halves",
        "A golden sheaf of wheat cut cleanly down the middle, one half beside a peasant's sickle and the other beside a "
        "landlord's ledger. Ochre and brown on cream."))

# =========================================================================================================== GARBAGE
# live: Waste Importation / Waste Exportation 71 | (here 83) | Waste to Energy 97 | Recycled 109 | (here 117) | Debris Mitigation 127
C(key='MUNICIPAL_REFUSE_COLLECTION', option='GARBAGE', optname='Garbage', kind='sidegrade', name='Municipal Refuse Collection',
  tech='TECH_MODERN_SANITATION', upkeep='MEDIUM', anarchy=0, ai=2,
  eff=[('iExtraHealth', 3), ('CommerceModifiers', (-2, 0, 0, 0)), ('PropertyManipulators', [('PROPERTY_DISEASE', -4)]),
       ('BuildingProductionModifiers', [('BUILDING_WASTE_COMPACTOR', 20)])],
  conv=[('CivicAttitudeChanges', GARBAGE_BLOCK)],
  flav=[('GROWTH', 3)],
  pedia="Victorian cities were choked with filth until cholera forced reform. Edwin Chadwick's report of 1842 on the "
        "sanitary condition of the labouring population argued that proper removal of waste was vital to health. The "
        "Public Health Act of 1875, drafted by the Home Secretary Richard Cross for Disraeli's government, codified "
        "earlier measures against filthy urban conditions and made it compulsory for every household to put its weekly "
        "waste in a moveable receptacle for disposal, the first idea of the dustbin. The growing volume of rubbish had "
        "already led to the first incinerators, then called destructors; the first was built in Nottingham in 1874. "
        "Regular collection keeps disease out of the streets, but the carts, crews and depots are paid for by the "
        "ratepayers.",
  strategy="The council empties every bin: cities are healthier, disease falls and waste compactors are built faster, at "
           "the cost of some gold.",
  icon=("A Victorian dustcart beside a metal bin",
        "A horse-drawn Victorian dustcart with a dustman tipping a round metal dustbin into it, a gas lamp behind. "
        "Dark green and brass on soot grey."))

C(key='PAY_AS_YOU_THROW', option='GARBAGE', optname='Garbage', kind='sidegrade', name='Pay-as-You-Throw',
  tech='TECH_HZ_GAME_THEORY', upkeep='MEDIUM', anarchy=0, ai=2,
  eff=[('CommerceModifiers', (10, 0, 0, 0)),  # r14-rev-c: was iCivicHappiness -1, gold +8
       ('PropertyManipulators', [('PROPERTY_AIR_POLLUTION', -5), ('PROPERTY_WATER_POLLUTION', -10)]),
       ('BuildingProductionModifiers', [('BUILDING_RECYCLING_CENTER', 20)])],
  conv=[('CivicAttitudeChanges', GARBAGE_BLOCK)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  pedia="Pay-as-you-throw, also called unit pricing or trash metering, charges households for the rubbish they put out, "
        "measured by weight or volume or counted in special bags, tags or containers, instead of a flat fee. Under a flat "
        "rate nobody has a reason to throw away less. San Francisco practised a kind of the scheme from 1932, programmes "
        "ran in California, Michigan, New York and Washington by the 1970s, and by 2000 about six thousand American "
        "communities used one. Full-unit pricing sells every bag in advance, partial pricing charges only beyond a set "
        "allowance, and variable rates rent bins of several sizes. The results are less rubbish to haul, more material "
        "recovered for recycling and less pollution from landfills and incinerators, although few households enjoy paying "
        "for every bag.",
  strategy="Households pay for each bag they throw away: the fees bring gold, pollution falls and recycling centres are "
           "built faster, but Recycled keeps the better yields, health and cleaner air.",
  icon=("A rubbish bag with a price tag",
        "A tied black rubbish bag with a large paper price tag on a string, a small coin slot on the bin lid beside it. "
        "Black, white and a green recycling accent."))

# =================================================================================================== FOREIGN AFFAIRS
# live: Treaty Diplomacy 32 | Proxeny 34 | (here 42, 60) | Porto Franco 64 | Balance of Power 68 ...
#       Non-Alignment / Soft Power 103 | (here 104, 118) | Solar Compact 131
C(key='CLIENT_KINGDOMS', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Client Kingdoms',
  tech='TECH_HZ_PROVINCIAL_ADMINISTRATION', upkeep='MEDIUM', anarchy=1,
  eff=[('iDistanceMaintenanceModifier', -10), ('iWarWearinessModifier', -10), ('CommerceModifiers', (0, 0, -2, 0)),
       ('CapitalCommerceModifiers', (5, 0, 0, 0))],
  flav=[('GOLD', 3), ('MILITARY', 1)],
  pedia="Persia, Parthia, the Greek cities, China and Rome all ruled at times through client states, whose rulers kept "
        "their thrones as long as they paid tribute and supplied soldiers. Rome made the most of the method. Herod the "
        "Great, who had earlier farmed taxes for the Roman Senate, ruled Judea as a Roman client king and rebuilt the "
        "Second Temple in Jerusalem. Juba II, son of a defeated Numidian king, was made client king of Numidia and then of "
        "Mauretania, which he ruled from 25 BC to AD 23. Such kings spared Rome the cost of governing and garrisoning "
        "distant provinces, kept the frontiers quiet and sent revenue to the capital, but they kept their own courts and "
        "customs, and Roman ways spread more slowly where they reigned.",
  strategy="Distant lands stay under native kings: tribute fills the capital, distance costs less and wars weigh lighter, "
           "but your culture spreads more slowly.",
  icon=("A small crown kneeling before a laurel wreath",
        "A small golden crown set on a cushion and bowed before a large Roman laurel wreath, a pile of tribute coins "
        "between them. Gold and imperial purple on stone."))

C(key='CAPITULATIONS', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Capitulations',
  tech='TECH_HZ_DIASPORAS', upkeep='LOW', anarchy=1,
  eff=[('iTradeRoutes', 1), ('CommerceModifiers', (-1, 0, 0, 0)), ('iForeignTradeRouteModifier', 20)],
  flav=[('GOLD', 4)],
  pedia="The capitulations were contracts by which the Ottoman sultans granted privileges to the merchants of Christian "
        "powers. The first well documented one was concluded in 1569 between Charles IX of France and Selim II; "
        "historians question the references to earlier agreements of 1500 and of the 1530s. Foreign traders were exempt "
        "from local prosecution, taxation and conscription and from searches of their homes, and the French consul "
        "judged disputes among them. The treaty of 1740 marked the height of French influence, and Britain, Holland, "
        "Naples, Denmark and Prussia won similar terms. The capitulations opened Ottoman markets to European goods, but "
        "the state lost revenue and jurisdiction. It abrogated them unilaterally on 8 September 1914, and they ended in "
        "1923.",
  strategy="Foreign merchants trade under their own law: you gain a trade route and foreign routes pay far more, but "
           "your own gold rate suffers.",
  icon=("A sultan's seal on a treaty beside a merchant ship",
        "An ornate Ottoman tughra seal stamped on a treaty scroll, a small European merchant ship with full sails "
        "behind. Red, gold and deep teal."))

C(key='DEVELOPMENT_ASSISTANCE', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Development Assistance',
  tech='TECH_HZ_GREEN_REVOLUTION', upkeep='MEDIUM', anarchy=1, ai=2,
  eff=[('iTradeRoutes', 1), ('CommerceModifiers', (2, 0, 6, 0)), ('iAttitudeShareMod', 1),  # r14-rev-c: was 0/0/4/0
       ('CivicAttitudeChanges', [('CIVIC_HZ_NON_ALIGNMENT', 1, 'TXT_KEY_CIVIC_ATTITUDE_HZ_ZW_AID')])],
  flav=[('CULTURE', 3), ('GOLD', 1)],
  pedia="Development assistance is aid given by richer states to help poorer ones build schools, roads and industries. "
        "The Colombo Plan was conceived at a Commonwealth conference on foreign affairs held in Colombo, Ceylon, in "
        "January 1950, and began operations on 1 July 1951 as a regional organisation; aid to education under it came to "
        "seventy-two billion dollars between 1950 and 1983. The Development Assistance Committee of the OECD adopted the "
        "concept of official development assistance in 1969, and in 1970 the United Nations General Assembly set the "
        "target that economically advanced countries should devote 0.7 percent of their national income to aid; it "
        "remains the best known aid target. Aid buys goodwill and influence abroad, and it is paid from the treasury.",
  strategy="Your aid wins friends abroad: an extra trade route, more culture and a little gold; donor states think "
           "better of one another and of non-aligned states, for a moderate upkeep.",
  icon=("Two hands passing a seedling and a brick",
        "One hand passing a green seedling and a red brick to another hand over a simple globe. Green, brick red and "
        "white on sky blue."))

C(key='DETENTE', option='HZ_FOREIGN', optname='Foreign Affairs', kind='sidegrade', name='Detente',
  tech='TECH_HZ_OVERVIEW_IMAGERY', upkeep='MEDIUM', anarchy=1,
  eff=[('iMilitaryProductionModifier', -5), ('iWarWearinessModifier', -20), ('iAttitudeShareMod', 1),
       ('iFreeUnitUpkeepMilitaryPopPercent', 20),
       ('CivicAttitudeChanges', [('CIVIC_HZ_GUNBOAT_DIPLOMACY', -1, 'TXT_KEY_CIVIC_ATTITUDE_HZ_GUNBOAT')])],
  flav=[('GOLD', 2), ('GROWTH', 2)],
  pedia="Detente, the easing of tension between the superpowers, began in 1969 as a core element of the foreign policy of "
        "President Richard Nixon. After the Cuban Missile Crisis of 1962 the two powers had already installed a direct "
        "hotline between Washington and Moscow. Detente brought the Strategic Arms Limitation Talks: on 26 May 1972 Nixon "
        "and Brezhnev signed in Moscow the Anti-Ballistic Missile Treaty and SALT I, an interim agreement capping "
        "strategic arms. In 1975 the Conference on Security and Cooperation in Europe produced the Helsinki Accords, and in "
        "July of that year American astronauts and Soviet cosmonauts docked their spacecraft in orbit. Detente unravelled "
        "in the late 1970s over proxy conflicts and human rights and ended with the Soviet invasion of Afghanistan in "
        "December 1979.",
  strategy="Ease tensions with rivals: war weighs lighter, armies cost less to keep and partners in detente like each "
           "other, but military production falls.",
  icon=("Two telephone handsets joined by one cord",
        "A red and a black telephone handset joined by a single coiled cord, a small olive branch over the cord. Red, "
        "black and olive on cream."))

# =========================================================================================================== JUSTICE
# live: Habeas Corpus 71 | Penitentiaries 85 | (here 87) | Rehabilitative Justice 104 | (here 107, 119) | Restorative Justice 131
C(key='PROBATION', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Probation',
  tech='TECH_PSYCHOLOGY', upkeep='MEDIUM', anarchy=1, ai=4,
  eff=[('iNumCitiesMaintenanceModifier', -10), ('iCivicHappiness', -1), ('PropertyManipulators', [('PROPERTY_CRIME', -6)])],
  flav=[('GROWTH', 2), ('GOLD', 2)],
  pedia="Probation lets a court supervise an offender in the community instead of sending him to prison, on conditions "
        "that he must keep, often under the eye of a probation officer. In the United States judges in Boston suspended "
        "sentences as early as 1830, and in 1841 John Augustus, a Boston cobbler, persuaded a judge of the police court to "
        "give him custody of a convicted drunkard for a brief period and helped the man to show that he had reformed. In "
        "Britain the Probation of Offenders Act, passed on 21 August 1907, allowed courts to discharge a defendant "
        "conditionally or to release him on probation. It was replaced by the Criminal Justice Act 1948. Probation spares "
        "the cost of prison cells, but a public that sees offenders at liberty is not always reassured.",
  strategy="Offenders serve their sentences under supervision at home: crime falls, though less than with Penitentiaries, "
           "and cities cost less to run, but people are a little less content.",
  icon=("An open cell door with a guiding hand",
        "An open barred cell door, a hand on a shoulder guiding a man out toward a street lamp, a folded court order in "
        "the other hand. Muted blue and warm lamplight."))

C(key='PROBLEM_SOLVING_COURTS', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Problem-Solving Courts',
  tech='TECH_COUNTERCULTURE', upkeep='HIGH', anarchy=1, ai=4,
  eff=[('iExtraHealth', 2), ('CommerceModifiers', (-2, 0, 0, 0)),  # r14-rev-c: health was 1
       ('PropertyManipulators', [('PROPERTY_CRIME', -5), ('PROPERTY_DISEASE', -2)])],
  flav=[('GROWTH', 3)],
  pedia="Problem-solving courts treat the cause of an offence as well as the offence. The first drug treatment court opened "
        "in Miami in 1989, in answer to the crack cocaine epidemic and overcrowded prisons: eligible non-violent offenders "
        "were sent into treatment in the community under the supervision of the judge instead of to jail, with frequent "
        "drug tests and regular hearings. In 1997 the national association of drug court professionals published the key "
        "components of the model. Judith Kaye, Chief Judge of New York from 1993 to 2008, spread the approach across her "
        "state, and similar courts followed for mental health, domestic violence, veterans, drunk driving and re-entry "
        "from prison. These courts bring judges, prosecutors, defence, probation and treatment services together, and "
        "they cost more than a simple sentence.",
  strategy="Courts order treatment as well as punishment: cities are healthier and suffer less crime and disease, for a "
           "high upkeep and some gold.",
  icon=("A judge's gavel resting on a medical cross",
        "A wooden judge's gavel lying across a green medical cross on a court bench. Walnut brown and green on ivory."))

C(key='RIGHT_TO_COUNSEL', option='HZ_JUSTICE', optname='Justice', kind='sidegrade', name='Right to Counsel',
  tech='TECH_HZ_WELFARE_STATE', upkeep='HIGH', anarchy=1, ai=3,
  eff=[('iCivicHappiness', 1), ('CommerceModifiers', (-3, 0, 0, 0)), ('SpecialistValids', [('SPECIALIST_LAWYER', 1)]),
       ('BuildingHappinessChanges', [('BUILDING_HZ_LEGAL_AID_OFFICE', 1)]), ('PropertyManipulators', [('PROPERTY_CRIME', -6)])],  # r14-rev-c: crime was -3
  flav=[('CULTURE', 2), ('GROWTH', 2)],
  pedia="The right to counsel means that a person accused of crime is defended by a lawyer even when he cannot pay one. In "
        "Britain the Legal Aid and Advice Act 1949 extended the welfare state so that people unable to pay a solicitor "
        "could get free legal help; it built on the Poor Prisoners' Defence Act 1930 and has been called one of the great "
        "pillars of the post-war welfare state. In the United States Clarence Earl Gideon, accused of a burglary at a "
        "poolroom in Panama City, Florida, in 1961, had no lawyer at his trial, because Florida appointed counsel only in "
        "capital cases. In Gideon v. Wainwright, 1963, the Supreme Court held that the Sixth Amendment requires the states "
        "to provide attorneys for defendants who cannot afford their own.",
  strategy="Every accused has a lawyer: cities are more content, legal aid offices calm their quarters, lawyers may be "
           "employed and crime falls, for a high upkeep and some gold.",
  icon=("A lawyer's open briefcase beside a poor man's cap",
        "A lawyer's open leather briefcase with papers beside a worn cloth cap on a courtroom table, the scales of justice "
        "faint behind. Brown, cream and muted gold."))

# =========================================================================================================== PURPOSE
# live: Workshop of the World 81 | Great-Power Rivalry 100 | (here 109, 116) | Spirit of Adventure 123 | The High Frontier 130
C(key='SPACE_RACE', option='HZ_PURPOSE', optname='Purpose', kind='sidegrade', name='Race to the Moon',
  tech='TECH_ASTRONAUTICS', upkeep='LOW', anarchy=1,
  eff=[('iCivicHappiness', -1), ('CommerceModifiers', (0, 4, 0, 0)),
       ('BuildingProductionModifiers', [('BUILDING_NATIONAL_AEROSPACE_AGENCY', 20), ('BUILDING_ROCKET_FUEL_REFINERY', 20),
                                        ('BUILDING_HZ_SATELLITE_EARTH_STATION', 20), ('BUILDING_SPACE_STATION', 20)])],
  flav=[('SCIENCE', 4)],
  pedia="The race to the Moon, the Space Race, was the competition between the United States and the Soviet Union for the firsts of spaceflight. "
        "It seized the attention of the West on 4 October 1957, when a Soviet R-7 rocket put Sputnik 1, the first "
        "artificial satellite, into orbit. On 12 April 1961 Yuri Gagarin became the first human in space aboard Vostok 1, "
        "and his flight led President Kennedy to set the goal of landing a man on the Moon. Both powers built super heavy "
        "launchers, and the American Saturn V carried the crew of Apollo 11 to the Moon in July 1969. The rivalry eased "
        "into the agreement of April 1972 on the Apollo-Soyuz Test Project, which joined the two crews in orbit in July "
        "1975. A nation in a race pours its talent into rockets and laboratories.",
  strategy="The nation races for space: rocket and space buildings rise faster and research grows, but people tire of the "
           "effort and are less content.",
  icon=("A rocket climbing past a stopwatch",
        "A white rocket climbing steeply on a bright flame past a large stopwatch, a small satellite with antennae above. "
        "White, flame orange and silver on night blue."))

C(key='DEVELOPMENTAL_STATE', option='HZ_PURPOSE', optname='Purpose', kind='sidegrade', name='Developmental State',
  tech='TECH_HZ_NUMERICAL_CONTROL', upkeep='LOW', anarchy=1,
  eff=[('iCorporationMaintenanceModifier', -10), ('YieldModifiers', (0, 5, 0)), ('CommerceModifiers', (-4, 2, 0, 0))],
  flav=[('PRODUCTION', 4), ('SCIENCE', 1)],
  pedia="A developmental state takes economic development as its first goal and directs the economy toward it through "
        "strong intervention, regulation and planning. The political scientist Chalmers Johnson first conceptualised the "
        "idea in his book MITI and the Japanese Miracle, arguing that Japan's economic development owed much to the "
        "far-sighted intervention of bureaucrats, above all in the Ministry of International Trade and Industry. In states "
        "that were late to industrialise, he wrote, the state itself led the drive to industry. Scholars later applied the "
        "term to the state-led planning of other East Asian economies in the late twentieth century. Johnson set it "
        "against the regulatory state of the United States, which writes the rules of the market but leaves its goals to "
        "private firms.",
  strategy="Ministries steer industry toward growth: production and research rise and corporations cost less to run, but "
           "the treasury collects less gold.",
  icon=("A ministry building guiding a factory with an arrow",
        "A plain ministry building with a large upward arrow sweeping over a row of factory chimneys and machine tools. "
        "Red and white on steel grey."))


if __name__ == '__main__':
    W.write(BATCH, os.path.dirname(HERE), CIVICS, EXTRA_TEXT, title='Religion, Welfare, Currency, Workforce, Education, '
            'Immigration, Agriculture, Garbage, Foreign Affairs, Justice, Purpose - sidegrades')
