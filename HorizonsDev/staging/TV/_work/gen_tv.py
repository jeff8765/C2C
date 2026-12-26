# -*- coding: ascii -*-
"""Generator for Horizons batch TV (round 7 "Tapestry"): civics of state and society and the new category Justice.

    python gen_tv.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. From it this script writes
    ..\\Modules\\Horizons\\Horizons_TV_CIV4CivicOptionInfos.xml     the option CIVICOPTION_HZ_JUSTICE
    ..\\Modules\\Horizons\\Horizons_TV_CIV4CivicInfos.xml           29 civics
    ..\\XML\\GameText\\Modules\\Horizons\\Horizons_TV_CIV4GameText.xml
    ..\\art_TV.tsv                                                 29 icon requests
    table_TV.txt (here)                                           the short table for the notes and the hand-back
Edit here, re-run, then run verify_tv.py. Do not hand-edit the generated files.

How an entry is written
    key       <NAME> of CIVIC_HZ_<NAME> (fixed by content\\r7\\CIVICS_PLAN_R7.tsv)
    option    category without CIVICOPTION_ (HZ_JUSTICE = the new one)
    era, tech as in the plan; tech None = the default of the new category (no upkeep, no anarchy, NO effect tag)
    upkeep    LOW / MEDIUM / HIGH / EXTREME (None = no Upkeep tag)
    eff       ordered (tag, value) list, the civic's effect lines. Value forms:
                int                                 scalar tags
                (f, p, c)                           YieldModifiers, CapitalYieldModifiers, TradeYieldModifiers: food / production / commerce
                (g, r, c, e)                        CommerceModifiers, CapitalCommerceModifiers, SpecialistExtraCommerces: gold / research / culture / espionage
                [(TYPE, n), ...]                    the pair lists (buildings, units, unit combats, specialists)
                [(PROPERTY, n), ...]                PropertyManipulators: per turn in every city (the live constant form)
    ai        iAIWeight: the AI adds this number x its number of cities to its rating of the civic (CvPlayerAI.cpp:13150).
              2 to 10 on every civic with a property line (the AI cannot see properties); a weight on any other civic,
              and any other value, only where the bench measured the AI's rating and it had to be set right - those
              are listed with their reason in BENCH_WEIGHTS of verify_tv.py, which holds them to the number
    rev       tags that only act with the Revolution option (inert in the player's game), copied from a similar live civic
    flav      AI flavours (FLAVOR_ omitted)
    wltk      text key of the celebration message (Government civics only, as in the live file)
    pedia, strategy, icon=(subject, brief)
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TV = os.path.dirname(HERE)
BATCH = 'TV'
OPTION_NEW = 'CIVICOPTION_HZ_JUSTICE'
OPTION_NAME = 'Justice'
OPTION_ABBR = 'Just.'

CIVICS = []


def C(**k):
    CIVICS.append(k)


# our own celebration messages (shown as "<city> celebrates <text>!!!", like the live "We love the Monarch.")
EXTRA_TEXT = [
    ('TXT_KEY_CIVIC_HZ_WE_LOVE_COUNCIL', 'We love the Council.'),
    ('TXT_KEY_CIVIC_HZ_WE_LOVE_DOGE', 'We love the Doge.'),
    ('TXT_KEY_CIVIC_HZ_WE_LOVE_ASSEMBLY', 'We love the Assembly.'),
]

# building chains (a replaced building is switched off in the city, so a chain gives its bonus once)
HALLS = ['BUILDING_VILLAGE_HALL', 'BUILDING_TOWN_HALL', 'BUILDING_CITY_COUNCIL', 'BUILDING_METROPOLITAN_ADMINISTRATION']

# ====================================================================================================== GOVERNMENT
C(key='OLIGARCHY', option='GOVERNMENT', name='Oligarchy', era='CLASSICAL', tech='TECH_HZ_CITIZENSHIP', upkeep='LOW', anarchy=1,
  eff=[('FreeSpecialistCounts', [('SPECIALIST_MERCHANT', 1)]),
       ('TradeYieldModifiers', (0, 0, 4)),
       ('iCivicHappiness', -1),
       ('iNumCitiesMaintenanceModifier', 20)],
  rev=[('iRevIdxNational', 1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', -10)],
  flav=[('GOLD', 5)], wltk='TXT_KEY_CIVIC_HZ_WE_LOVE_COUNCIL',
  pedia="Oligarchy is rule by a few, in practice by the richest families. Aristotle, writing in the fourth century BC, counted it "
        "among the common constitutions of the Greek cities and praised Carthage, where wealth counted for office and a court of "
        "one hundred and four judges kept watch over the generals. Venice went furthest. In 1297 its Great Council "
        "was closed to all but the families already sitting in it, their names were later entered in a Golden Book, and for five "
        "centuries a small circle of clans supplied every senator, admiral and doge. Such states were thrifty, steady and good at "
        "business, since the men who governed were the men who traded. They were also closed: talent born outside the list had no "
        "road to office, and the many paid for wars and taxes in which they had no voice.",
  strategy="A cheap government for a trading state: every city gains a free Merchant and trade routes pay more. The people are "
           "less content and each extra city adds to maintenance.",
  icon=('A closed golden book with a lock',
        'One thick closed book bound in gold leaf with a heavy locked clasp and a small coat of arms on the cover: the Golden Book '
        'in which the ruling families are listed. Gold and dark red on a deep blue ground; the lock must read at 48 pixels.'))

C(key='MERCHANT_REPUBLIC', option='GOVERNMENT', name='Merchant Republic', era='MEDIEVAL', tech='TECH_HZ_BILLS_OF_EXCHANGE',
  upkeep='MEDIUM', anarchy=1,
  eff=[('FreeSpecialistCounts', [('SPECIALIST_MERCHANT', 1)]),
       ('iTradeRoutes', 1),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_WOODEN_SHIPS', 20), ('UNITCOMBAT_TRADE', 20)]),
       ('iMilitaryProductionModifier', -10),
       ('iNumCitiesMaintenanceModifier', 20)],
  rev=[('iRevIdxNational', -1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 5), ('bCanDoElection', 1)],
  flav=[('GOLD', 6), ('GROWTH', 2)], wltk='TXT_KEY_CIVIC_HZ_WE_LOVE_DOGE',
  pedia="In a merchant republic the state is a company of traders. Venice, Genoa and Pisa in Italy, Novgorod in Russia, and "
        "Lubeck, Hamburg and the other towns of the Hanseatic League were governed by councils of merchants, who elected a doge, "
        "a podesta or a mayor and kept him on a short leash. Their wealth lay at sea. Venice built and armed its galleys in the "
        "Arsenal, a state shipyard that turned out hulls in series from standard parts, sent yearly convoys to Alexandria, "
        "Beirut and Flanders, and lived on grain brought in by ship. On land such states were weak. They ruled few fields and few subjects "
        "and hired their soldiers from mercenary captains, and Novgorod, for all its furs, could not stand against Moscow in 1478.",
  strategy="For a seafaring trader: a free Merchant and an extra trade route in every city, and cheap wooden ships and trade "
           "units. Other military units cost more to build and every extra city weighs on the treasury.",
  icon=('A round-hulled merchant ship under sail',
        'One broad medieval trading ship seen from the side, a single square sail striped red and white, bales of cargo on deck, '
        'a gold coin shining in the sky like a sun. Warm wood, red and white on sea green; the striped sail is the recognisable feature.'))

C(key='CONSTITUTIONAL_MONARCHY', option='GOVERNMENT', name='Constitutional Monarchy', era='RENAISSANCE', tech='TECH_CONSTITUTION',
  upkeep='MEDIUM', anarchy=1,
  eff=[('YieldModifiers', (3, 4, 3)),
       ('CommerceModifiers', (3, 3, 4, 0)),
       ('iCivicHappiness', 2),
       ('iWarWearinessModifier', -10),
       ('iDistanceMaintenanceModifier', 15)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 5)],
  flav=[('GROWTH', 3), ('CULTURE', 3), ('GOLD', 2)], wltk='TXT_KEY_CIVIC_WE_LOVE_MONARCH',
  pedia="A constitutional monarchy keeps the crown and takes away its free hand. England reached it by stages: Parliament tried "
        "and beheaded Charles I in 1649, saw James II driven out in 1688, and offered the throne to William and Mary on the terms of "
        "the Bill of Rights of 1689, which forbade the king to suspend laws, levy money or keep an army in peacetime without "
        "the consent of Parliament. Sweden in its Age of Liberty from 1719, Poland with its constitution of 3 May 1791, Belgium "
        "in 1831 and Japan in 1889 came to similar settlements by their own roads. The French statesman Adolphe Thiers gave the "
        "formula in 1830: the king reigns and does not govern. The crown remains as a symbol above party, while policy passes "
        "to ministers who answer to an elected chamber.",
  strategy="A calm middle way between Monarchy and Democracy: steady yields and commerce, contented cities and less war "
           "weariness for a medium upkeep. It brings no great people and no extra trade route, and distant cities cost more.",
  icon=('A crown resting on a rolled charter',
        'A golden royal crown sitting on top of a large rolled parchment tied with a red ribbon and hung with a wax seal, so that '
        'the crown clearly rests on the document. Gold, cream parchment, red seal on a dark green ground.'))

C(key='LIQUID_DEMOCRACY', option='GOVERNMENT', name='Liquid Democracy', era='INFORMATION', tech='TECH_HZ_DIGITAL_RIGHTS',
  upkeep='HIGH', anarchy=1,
  ai=10,          # bench r7a: the AI rated it 25 against a Government median of 109 in a two-city empire; the median
                  # would need (109 - 25) / 2 = 42 a city - the coordinator set a cautious 10 (2026-11-14)
  eff=[('iCivicPercentAnger', -10),
       ('iGreatPeopleRateModifier', 20),
       ('CommerceModifiers', (0, 5, 7, -5)),
       ('iWarWearinessModifier', 30),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -2), ('iRevIdxNational', -2), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 20), ('bCanDoElection', 1)],
  flav=[('CULTURE', 5), ('SCIENCE', 4), ('GROWTH', 2)], wltk='TXT_KEY_CIVIC_HZ_WE_LOVE_ASSEMBLY',
  pedia="Liquid democracy lets every citizen either vote on a question in person or hand that vote to someone trusted, who may "
        "pass it on again, and take it back at any moment. The idea is older than the machines that make it practical. In 1884 "
        "Charles Dodgson, better known as Lewis Carroll, proposed that candidates might transfer the votes given to them. In "
        "1967 the economist Gordon Tullock suggested that voters could follow debates by wire and choose representatives who "
        "each cast as many votes as they had backers, and in 1969 James Miller described a legislature in which anyone could "
        "vote directly or by proxy on each bill. From 2010 the Pirate Party of Germany used software of this kind to settle its "
        "programme. Delegations flow to those who know a subject, and they flow away again as fast.",
  strategy="The government for very large cities and a peaceful empire: a share of every city's unhappiness disappears and great "
           "people, research and culture rise. War weariness climbs steeply, secrets are hard to keep and each extra city adds "
           "maintenance.",
  icon=('A ballot slip turning into a forking stream',
        'A white ballot slip marked with a tick, its lower edge dissolving into a stream of bright blue water that forks into '
        'three branches, each branch ending in a small glowing dot. White and clear blue on a dark ground; the fork is the '
        'recognisable shape.'))

# ====================================================================================================== RULE
C(key='SATRAPIES', option='RULE', name='Satrapies', era='CLASSICAL', tech='TECH_HZ_GEOGRAPHY', upkeep='MEDIUM', anarchy=1,
  eff=[('iDistanceMaintenanceModifier', -10),
       ('CommerceModifiers', (4, 0, -3, 0)),
       ('FreeSpecialistCounts', [('SPECIALIST_NOBLE', 1)]),
       ('iLargestCityHappiness', -1)],
  rev=[('iRevIdxNational', 1), ('iRevIdxSwitchTo', 35)],
  flav=[('GOLD', 4), ('GROWTH', 1)],
  pedia="The Persian king Darius I, who reigned from 522 to 486 BC, divided an empire that ran from the Aegean to the Indus into "
        "about twenty provinces. Each was held by a satrap, a governor who raised a fixed tribute in silver, kept order and led "
        "the levy of his province in war; Herodotus lists the districts and what each paid. To keep the satraps loyal the king "
        "named the garrison commanders himself and sent out inspectors whom the Greeks called the King's Eyes, while relays of "
        "mounted couriers on the Royal Road carried a message from Sardis to Susa, more than 2,500 kilometres, in days, where a "
        "traveller on foot needed three months. The system let one court rule many peoples who kept their own laws and gods. Its weakness was the satrap who grew "
        "too strong: several rose together against Artaxerxes II in the 360s BC.",
  strategy="For a far-flung empire: distant cities cost less to keep, tribute brings gold and a free Noble holds court in "
           "every city. Culture suffers and the largest cities are restless.",
  icon=("The King's Eye above a road",
        'A single stylised open eye, outlined in gold in the Persian manner, set above a straight pale road that runs away to the '
        'horizon between low hills. Gold and lapis blue on sand; the eye is the bold shape.'))

C(key='SUBSIDIARITY', option='RULE', name='Subsidiarity', era='ATOMIC', tech='TECH_HZ_HUMAN_RIGHTS', upkeep='MEDIUM', anarchy=1,
  eff=[('iNumCitiesMaintenanceModifier', -15),
       ('iDistanceMaintenanceModifier', -5),
       ('BuildingHappinessChanges', [(b, 1) for b in HALLS]),
       ('YieldModifiers', (4, 4, 4)),
       ('iMilitaryProductionModifier', -15)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -2), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', 2)],
  flav=[('GROWTH', 4), ('GOLD', 2)],
  pedia="Subsidiarity is the rule that a larger body should not take over what a smaller one can do for itself. Johannes "
        "Althusius, later the syndic of the city of Emden, built a whole theory of politics on self-governing communities in "
        "1603. The modern wording comes from Pope Pius XI, whose letter Quadragesimo Anno of 1931 called it an injustice to "
        "assign to a greater and higher association what lesser and subordinate organizations can do. After 1945 the idea "
        "shaped the federal constitution of West Germany, and Switzerland had long practised it through its cantons and "
        "communes. The Council of Europe's Charter of Local Self-Government of 1985 and the Maastricht Treaty of 1992 wrote it into "
        "European law: the Community acts only where the member states cannot reach an aim well enough alone. Schools, roads and "
        "police are decided near the people who use them.",
  strategy="Cheap to run across many and distant cities; every town hall or council makes its city more content, and all "
           "yields rise. The price is a state slow to arm: military units take longer to build.",
  icon=('A small town hall in front of a large ministry',
        'A small bright town hall with a clock tower and an open door in the foreground, warmly lit, and behind it a much larger '
        'plain grey government block in shadow. Warm yellow and red against cool grey; the small building is the subject.'))

# ====================================================================================================== POWER
C(key='COUNCIL_OF_ELDERS', option='POWER', name='Council of Elders', era='PREHISTORIC', tech='TECH_CONDUCT', upkeep='LOW', anarchy=1,
  eff=[('iCivicHappiness', 1),
       ('CommerceModifiers', (0, 2, 2, 0)),
       ('iGreatPeopleRateModifier', 5),
       ('iMilitaryProductionModifier', -5),
       ('iDistanceMaintenanceModifier', 5)],
  rev=[],
  flav=[('CULTURE', 2), ('SCIENCE', 1)],
  pedia="Before there were kings there were old men and women who remembered. In a society without writing the elders hold the "
        "genealogies, the boundaries, the debts and the precedents, and a dispute is settled when they have talked until they "
        "agree. The institution is found almost everywhere. The chiefs in Homer take counsel with the elders, the elders of "
        "Israel sit at the town gate in the books of Deuteronomy and Ruth, the Roman senate takes its name from senex, an old "
        "man, and Sparta kept a council of twenty-eight men over sixty beside its two kings. Councils of the same kind still "
        "judge village quarrels in the Pashtun jirga and the Somali guurti. Elders are slow to decide and slow to go to war, "
        "but what they decide is usually obeyed.",
  strategy="The first step beyond rule by the strongest: happier cities, more great people and a little more research and "
           "culture for a low upkeep. Armies take longer to raise and distant cities cost more.",
  icon=('An old hand holding a carved speaking staff',
        'A wrinkled brown hand gripping an upright wooden staff carved with rings and tipped with a tuft of white feathers, the '
        'staff that gives the right to speak. Wood browns, white feathers, a low orange fire glow behind.'))

C(key='MANDATE_OF_HEAVEN', option='POWER', name='Mandate of Heaven', era='CLASSICAL', tech='TECH_CALENDAR', upkeep='MEDIUM', anarchy=1,
  ai=-6,          # coordinator 2026-11-15, bench r7s6v (grown test empires, 3 leaders x 2/10/30 cities x 3 eras): first in Power in
                  # the Classical era at 1.6 x the best live civic (30 cities) and still top three two eras later; -6 per city -> about 1.2 x
  eff=[('iCivicHappiness', 2),
       ('YieldModifiers', (3, 0, 0)),
       ('CommerceModifiers', (0, 3, 0, 0)),
       ('iWarWearinessModifier', 20),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxNational', 1), ('iRevIdxSwitchTo', 25), ('iRevDemocracyLevel', -20)],
  flav=[('GROWTH', 3), ('SCIENCE', 2), ('RELIGION', 2)],
  pedia="When the Zhou overthrew the Shang dynasty of China about 1046 BC they explained their victory by a new doctrine: Heaven "
        "gives the right to rule to a virtuous house and takes it away from a wicked one. The Book of Documents warns that the "
        "Mandate is not constant. Floods, famines, eclipses and rebellions were read as signs that it was passing, and the "
        "philosopher Mencius argued in the fourth century BC that a tyrant might rightly be removed. The doctrine tied the throne "
        "to its results. A good emperor kept the dikes and granaries in order and issued the calendar, which a bureau of court "
        "astronomers calculated and which subject peoples accepted as the mark of his rule. Every later dynasty down to the Qing, "
        "which fell in 1912, claimed the Mandate, and so did rulers in Korea and Vietnam.",
  strategy="A ruler who feeds the people is loved: cities are happier, and food and research rise. The Mandate is lost in a long "
           "war, so war weariness bites much harder, and each new city costs more to hold.",
  icon=('A jade disc with a ray of light',
        'A flat round disc of pale green jade with a round hole in its centre (a Chinese bi disc), upright, a shaft of golden '
        'light falling from above through the hole. Jade green and gold on deep red.'))

C(key='RULE_OF_LAW', option='POWER', name='Rule of Law', era='MEDIEVAL', tech='TECH_HZ_COMMON_LAW', upkeep='MEDIUM', anarchy=1,
  eff=[('YieldModifiers', (0, 0, 4)),
       ('iImprovementUpgradeRateModifier', 10),
       ('iCivicHappiness', 1),
       ('iMilitaryProductionModifier', -10),
       ('iNumCitiesMaintenanceModifier', 8)],
  rev=[('iRevIdxNational', -2), ('iRevIdxSwitchTo', -10), ('iRevDemocracyLevel', 10)],
  flav=[('GOLD', 4), ('CULTURE', 2)],
  pedia="The rule of law means that those who govern are bound by the same law as those they govern. Aristotle held that law "
        "should rule rather than any one citizen. In England the barons forced King John in 1215 to seal Magna Carta, which "
        "promised that no free man would be imprisoned or dispossessed except by the lawful judgment of his peers or by the law "
        "of the land, and which limited what the crown could take without consent. A generation later the judge Henry de Bracton "
        "wrote that the king must be under God and under the law, because the law makes the king. Royal courts that followed "
        "precedent gave property and contracts a protection that did not depend on favour. The phrase itself was made current by "
        "the jurist A. V. Dicey in 1885.",
  strategy="Secure property makes every city richer in commerce and more content, and improvements grow faster. A ruler who "
           "cannot seize men and goods at will builds military units more slowly, and each extra city adds maintenance.",
  icon=('A wide charter with a row of hanging wax seals',
        'A broad sheet of parchment covered in close lines of writing, laid flat and seen from the front, with a row of five '
        'round wax seals in red and green hanging from its lower edge on ribbons, as on Magna Carta. Cream parchment, red and '
        'green seals on a stone-grey ground; no crown.'))

# ====================================================================================================== MILITARY
C(key='WARRIOR_CASTE', option='MILITARY', name='Warrior Caste', era='ANCIENT', tech='TECH_CASTE_SYSTEM', upkeep='MEDIUM', anarchy=1,
  eff=[('iFreeExperience', 2),
       ('iGreatGeneralRateModifier', 15),
       ('iMilitaryProductionModifier', -10)],
  rev=[('iRevIdxNational', 1)],
  flav=[('MILITARY', 5)],
  pedia="In many early societies bearing arms was a birthright and a full-time calling. The Vedic hymns of India name the rajanya, "
        "later called the kshatriya, as the order born to rule and fight. Herodotus describes the warrior families of Egypt, who "
        "were forbidden any trade but war and were each granted a plot of land free of tax. The citizens of Sparta were barred "
        "from farming and commerce, trained in common from the age of seven and fed by the labour of the helots. The samurai of "
        "Japan were closed off as a hereditary class about 1590, when Toyotomi Hideyoshi disarmed the peasants and forbade "
        "warriors to return to the land. Such castes produced superb soldiers and never enough of them: Sparta could field about "
        "eight thousand citizens in 480 BC and fewer than a thousand a century and a half later.",
  strategy="Quality over numbers: new units start with more experience and great generals appear faster. Military units cost more "
           "to build and the caste has to be kept at medium upkeep.",
  icon=('A crested bronze helmet',
        'One bronze helmet with cheek guards and a tall crest of red horsehair, seen in three-quarter view, alone. Bronze and red '
        'on a dark ground; the crest is the recognisable shape.'))

C(key='STANDING_ARMY', option='MILITARY', name='Standing Army', era='RENAISSANCE', tech='TECH_FLINTLOCK', upkeep='HIGH', anarchy=1,
  eff=[('iFreeExperience', 5),
       ('iMilitaryProductionModifier', 15),
       ('iWarWearinessModifier', -20),
       ('CommerceModifiers', (-4, 0, 0, 0))],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', -10)],
  flav=[('MILITARY', 6)],
  pedia="A standing army is paid and kept under arms in peace as well as war. Rome had one, and the Ottoman sultans kept the "
        "janissaries from the fourteenth century. In western Europe the first was created by Charles VII of France, who in 1445 "
        "formed companies of regular cavalry paid from a permanent tax. Maurice of Nassau taught Dutch regiments in the 1590s to "
        "load and fire by drilled movements, and his methods were printed and copied across the continent. Under Louis XIV the "
        "French army grew to about four hundred thousand men on paper, with uniforms, barracks, magazines and inspectors. Such "
        "forces obeyed, kept their skill between wars and let most subjects stay at their work. They were also the largest item "
        "in every budget: Prussia in the eighteenth century spent the greater part of its revenue on its regiments.",
  strategy="Drilled regulars: new units start with experience and are built faster, and long wars weigh less on the cities. The "
           "price is paid in gold, through high upkeep and a smaller income.",
  icon=('A regimental drum with crossed drumsticks',
        'A military side drum with a blue shell, red hoops and white cords, two drumsticks crossed on its skin. Blue, red and '
        'white on a parade-ground buff; bold and symmetrical.'))

C(key='MASS_MOBILIZATION', option='MILITARY', name='Mass Mobilization', era='RENAISSANCE', tech='TECH_GRAND_WAR', upkeep='MEDIUM',
  anarchy=1,
  ai=-8,          # bench r7late: the AI books the +20 great generals at 100 points or more, whatever the size of the empire
  eff=[('iMilitaryProductionModifier', 20),
       ('iMaxConscript', 5),
       ('iGreatGeneralRateModifier', 20),
       ('YieldModifiers', (-3, 3, -3))],
  rev=[('iRevIdxNational', 2)],
  flav=[('MILITARY', 8), ('PRODUCTION', 2)],
  pedia="On 23 August 1793 the French National Convention, at war with most of Europe, decreed the levee en masse. From that "
        "moment, it declared, all the French were in permanent requisition for the armies: young men would go to battle, married "
        "men forge arms and haul supplies, women make tents and clothing and serve in the hospitals, children turn old linen "
        "into lint, and old men preach hatred of kings in the public squares. Within a year the Republic had about three "
        "quarters of a million men under arms, more than any state in Europe had raised before, and it promoted officers for "
        "talent rather than birth. Workshops in Paris turned out muskets by the hundred each day. The price was paid in fields "
        "left untended, in requisitions and in revolt at home, and the example of a whole nation at war was not forgotten.",
  strategy="A nation in arms: much faster military production, the right to draft citizens and a stream of great generals. Farms "
           "and shops are stripped of hands, so food and commerce fall while production rises.",
  icon=('A red cap of liberty on a bayonet',
        'A soft red Phrygian cap with a small round cockade hung on the point of an upright bayonet, more bayonet points in a row '
        'behind it. Red cap, steel grey, a pale dawn sky.'))

# ====================================================================================================== RELIGION
C(key='MYSTERY_CULTS', option='RELIGION', name='Mystery Cults', era='CLASSICAL', tech='TECH_MEDITATION', upkeep='LOW', anarchy=1,
  eff=[('iCivicHappiness', 1),
       ('CommerceModifiers', (0, 0, 4, -3)),
       ('TradeYieldModifiers', (0, 0, 3))],
  rev=[('iRevIdxSwitchTo', -10), ('iRevReligiousFreedom', 5)],
  flav=[('CULTURE', 4), ('RELIGION', 3)],
  pedia="Beside the public worship of the gods of the city, the ancient Mediterranean knew cults that a person chose to join. The "
        "oldest and most honoured were the Mysteries of Demeter and Kore at Eleusis near Athens, celebrated every autumn for "
        "more than a thousand years until the sanctuary was closed and sacked in the 390s AD. Initiates fasted, walked in procession "
        "from Athens and were shown things in the great hall that they swore never to reveal; Cicero wrote that the rites taught "
        "men to live with joy and to die with a better hope. Later cults travelled. The worship of Isis spread from Egypt to "
        "every port of the Roman Empire, and Mithras was honoured by soldiers and officials from Syria to Hadrian's Wall. The "
        "harsh suppression of the Bacchic rites by the Senate in 186 BC shows how uneasily magistrates watched such private "
        "brotherhoods.",
  strategy="For an empire without a state religion: the cults content the people of every city, and culture and trade route "
           "income rise. Spies have a harder time, and whatever depends on a state religion is lost.",
  icon=('A burning torch crossed with an ear of wheat',
        'A lit torch with a long handle crossed over a single golden ear of wheat, the signs of the Eleusinian rites, against '
        'darkness as if seen at night. Orange flame, gold wheat, deep violet ground.'))

C(key='MONASTIC_ORDERS', option='RELIGION', name='Monastic Orders', era='MEDIEVAL', tech='TECH_HZ_MONASTICISM', upkeep='LOW', anarchy=1,
  ai=3,
  eff=[('bStateReligion', 1),
       ('CommerceModifiers', (-3, 4, 2, 0)),
       ('iWorkerSpeedModifier', 10),
       ('iStateReligionBuildingProductionModifier', 10),
       ('PropertyManipulators', [('PROPERTY_EDUCATION', 3)])],
  rev=[('iRevIdxSwitchTo', -10), ('iRevReligiousFreedom', 2)],
  flav=[('RELIGION', 5), ('SCIENCE', 4)],
  pedia="A monastic order is a community that lives apart under a written rule. Buddhist monks and nuns have followed the Vinaya "
        "since the time of the Buddha, and monasteries such as Nalanda in India became great schools. In the Christian West the "
        "Rule that Benedict of Nursia wrote for Monte Cassino about 530 divided the day between prayer, reading and manual work. "
        "Monasteries copied the books of antiquity in their writing rooms, taught boys their letters and brought waste land "
        "under the plough; the Cistercians, founded at Citeaux in 1098, drained marshes and ran sheep on a grand scale. Gifts of "
        "land made the houses rich, and land given to the church never came back onto the market or paid the dues owed at a "
        "death, so that Edward I of England forbade such grants without his licence in 1279.",
  strategy="A learned, hard-working state church: research, culture, education and worker speed rise and its buildings go up "
           "faster. Monastery lands pay little tax, so gold income falls.",
  icon=('An open illuminated book inside a cloister arch',
        'A round stone cloister arch framing an open book with one large red and gold initial letter, a goose quill lying across '
        'the page. Stone grey, parchment cream, red and gold; calm and symmetrical.'))

C(key='RELIGIOUS_TOLERATION', option='RELIGION', name='Religious Toleration', era='RENAISSANCE', tech='TECH_HZ_REFORMATION',
  upkeep='HIGH', anarchy=1,
  eff=[('bStateReligion', 1),
       ('iNonStateReligionHappiness', 1),
       ('iGreatPeopleRateModifier', 10),
       ('CommerceModifiers', (4, 2, 0, 0)),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', -15), ('iRevReligiousFreedom', 6)],
  flav=[('GOLD', 3), ('SCIENCE', 2), ('RELIGION', 2)],
  pedia="Toleration began as a truce. In January 1568 the diet of Transylvania, meeting at Torda, ruled that preachers might "
        "teach the Gospel as they understood it and that no one should be persecuted for his religion. The Confederation of "
        "Warsaw promised the same peace to the nobles of Poland-Lithuania in 1573. The Union of Utrecht of 1579 laid down for "
        "the Dutch provinces that nobody should be investigated or persecuted for his faith, and in 1598 Henry IV of France "
        "granted the Edict of Nantes, which left the Huguenots their worship and a number of fortified towns garrisoned at the "
        "cost of the king. None of these laws made the churches equal; one remained established. They kept the peace and drew in "
        "skilled refugees, as France learned when Louis XIV revoked the edict in 1685 and some 200,000 Huguenots left.",
  strategy="Keeps the state religion and makes every other faith in a city a source of contentment, while refugees bring great "
           "people, gold and research. It is costly: high upkeep and more maintenance for each city.",
  icon=('Three candles of different colours on one candlestick',
        'One brass candlestick with three branches carrying three lit candles, one white, one red and one blue, with equal '
        'flames. Warm candle light and brass on a dark brown ground; the three colours must stay distinct at 48 pixels.'))

# ====================================================================================================== SOCIETY
C(key='CITIZEN_BODY', option='SOCIETY', name='Citizen Body', era='CLASSICAL', tech='TECH_HZ_CITIZENSHIP', upkeep='MEDIUM', anarchy=1,
  eff=[('FreeSpecialistCounts', [('SPECIALIST_ARTIST', 1)]),
       ('iGreatPeopleRateModifier', 10),
       ('iCivicHappiness', 1),
       ('iPopulationgrowthratepercentage', 10),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxSwitchTo', -15)],
  flav=[('CULTURE', 4), ('GROWTH', 1)],
  pedia="A citizen was a member, not merely an inhabitant. In the Greek city he could speak and vote in the assembly, sit on "
        "juries and hold office, and in return he fought in the phalanx or rowed in the fleet and, if rich, paid for a warship "
        "or a chorus. The roll was guarded jealously: a law proposed by Pericles in 451 BC restricted Athenian citizenship to "
        "those whose parents were both Athenians, shutting out the children of Athenian fathers and foreign mothers."
        "Rome was more generous, granting its citizenship to allies and whole provinces, until the emperor Caracalla extended it "
        "in AD 212 to nearly every free person in the empire. A citizen could not be flogged or executed without trial, as the "
        "apostle Paul reminded the officer who had bound him.",
  strategy="A proud, closed community: a free Artist in every city, more great people and more contentment. Because the roll "
           "is guarded, cities grow more slowly and each extra city adds maintenance.",
  icon=('A hand dropping a pebble into a voting urn',
        'A bare right hand letting a white pebble fall into the mouth of a bronze urn, the Greek way of voting. White pebble, '
        'bronze urn, terracotta-red ground with a simple Greek key border.'))

C(key='ESTATES', option='SOCIETY', name='Estates of the Realm', era='MEDIEVAL', tech='TECH_PARLIAMENTS', upkeep='MEDIUM', anarchy=1,
  eff=[('FreeSpecialistCounts', [('SPECIALIST_PRIEST', 1)]),
       ('iStateReligionHappiness', 1),
       ('iGreatPeopleRateModifier', -10),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', 2), ('iRevIdxSwitchTo', 10), ('iRevLaborFreedom', -3)],
  flav=[('RELIGION', 4)],
  pedia="About 1025 Bishop Adalbero of Laon told the king of France that the house of God, which men think one, is divided in "
        "three: some pray, others fight and others work. The picture became the frame of medieval society. Clergy, nobles and "
        "commoners each had their own law, courts, dress and dues, and when kings needed money they summoned them separately. "
        "Town representatives sat in the Cortes of Leon in 1188; Philip IV called the first Estates General of France in 1302; "
        "the Riksdag of Sweden had four estates, the fourth being the free peasants, until 1866. The orders gave everyone a "
        "recognised place and gave the realm a way to consent to taxes. They also fixed rank at birth: the clergy and nobility "
        "of France were largely exempt from the land tax that the third estate paid.",
  strategy="A realm ordered by prayer and rank: each city gains a free Priest, and the state religion adds contentment. Rank "
           "fixed at birth means fewer great people, and each extra city adds maintenance.",
  icon=('A shield divided in three: mitre, sword and plough',
        'A heraldic shield split into three fields, a white bishop\'s mitre on purple at the top left, an upright sword on red at '
        'the top right, and a brown plough on green across the bottom. Flat heraldic colours with a gold rim.'))

C(key='OPEN_SOCIETY', option='SOCIETY', name='Open Society', era='ATOMIC', tech='TECH_HZ_HUMAN_RIGHTS', upkeep='HIGH', anarchy=1,
  eff=[('CommerceModifiers', (0, 7, 3, -5)),
       ('FreeSpecialistCounts', [('SPECIALIST_SCIENTIST', 1)]),
       ('iPopulationgrowthratepercentage', -10),
       ('iWarWearinessModifier', 25),
       ('iNumCitiesMaintenanceModifier', 10)],
  rev=[('iRevIdxLocal', -1), ('iRevIdxNational', -1), ('iRevIdxSwitchTo', -50)],
  flav=[('SCIENCE', 6), ('CULTURE', 3), ('GROWTH', 2)],
  pedia="The French philosopher Henri Bergson coined the phrase in 1932, and Karl Popper made it famous in The Open Society and "
        "Its Enemies, written in exile in New Zealand and published in 1945. An open society, Popper argued, is one that can "
        "correct its mistakes: rulers can be dismissed without bloodshed, any policy may be criticised, and reform proceeds step "
        "by step rather than by a grand design. Its legal skeleton is the Universal Declaration of Human Rights adopted by the "
        "United Nations in December 1948, which names among others the right to leave any country and to return to one's own, "
        "and the right to seek and impart information through any media regardless of frontiers. People, books and arguments "
        "cross the borders of such a society freely. So do rumours, spies and doubts about every war.",
  strategy="Ideas and people move freely: a free Scientist settles in every city, research and culture climb and cities grow "
           "faster. Foreign spies find it easy, war weariness rises sharply and each extra city adds maintenance.",
  icon=('An open door in a wall with a road running through',
        'A tall dark wall with one door standing wide open, bright daylight and a pale road visible through it, a single bird '
        'flying out through the doorway. Dark slate wall, sky blue and warm light.'))

C(key='NETWORK_SOCIETY', option='SOCIETY', name='Network Society', era='INFORMATION', tech='TECH_HZ_HYPERTEXT', upkeep='HIGH', anarchy=1,
  ai=8,           # bench r7a: the AI rated it 22 against a Society median of 56 in a two-city empire; the median would
                  # need (56 - 22) / 2 = 17 a city - the coordinator set a cautious 8 (2026-11-14)
  eff=[('iDistanceMaintenanceModifier', -15),
       ('iTradeRoutes', 2),
       ('CommerceModifiers', (0, 5, -8, 3)),
       ('SpecialistExtraCommerces', (0, 1, 0, 0))],
  rev=[('iRevIdxLocal', -1), ('iRevIdxSwitchTo', -15)],
  flav=[('SCIENCE', 5), ('GOLD', 3)],
  pedia="In 1963 the American planner Melvin Webber described communities without propinquity: groups held together by shared "
        "interest rather than by living on the same street. A generation later the Dutch sociologist Jan van Dijk gave the "
        "coming order its name in De Netwerkmaatschappij of 1991, and Manuel Castells described it at length in The Rise of the "
        "Network Society of 1996. When messages cost nothing and arrive at once, work, trade, friendship and politics organise "
        "themselves around links instead of places. A firm can be spread over five countries; the closest colleagues of a "
        "scholar may live on other continents; Mark Granovetter had shown in 1973 that loose acquaintances carry more news than "
        "close friends. Distance stops being the main cost of holding things together. What weakens is the tie to the "
        "neighbourhood, the town and its customs.",
  strategy="Distance matters less: far cities are cheaper to keep, every city gains two trade routes, research rises and each "
           "specialist adds research. Local culture thins out badly and upkeep is high.",
  icon=('A web of linked points with no centre',
        'About nine glowing points of different sizes joined by thin bright lines into an irregular web, no point in the middle, '
        'over a faint curve of the globe. Cyan and white lines on midnight blue.'))

# ====================================================================================================== JUSTICE (new category)
# The first entry is the default of the category: no tech, no upkeep, no anarchy weight and NO effect tag at all
# (an old save receives it without its effects being applied, ENGINE_FACTS_R7_CIVIC.md section 6c).
C(key='BLOOD_FEUD', option='HZ_JUSTICE', name='Blood Feud', era='PREHISTORIC', tech=None, upkeep=None, anarchy=0,
  eff=[], rev=[], flav=[],
  pedia="Where there is no court, a killing is answered by the kin of the dead. The duty to avenge, and the fear of it, is the "
        "oldest form of justice, and it has rules: who may strike, at whom, and what payment will end the matter. The laws of "
        "King Ethelbert of Kent, written about AD 600, are mostly a list of such payments, from the death of a nobleman down to "
        "the loss of a fingernail. The Icelandic sagas tell of feuds that ran for generations, and the mountain law of northern "
        "Albania, the Kanun, regulated them into the twentieth century. Aeschylus made the passage from vengeance to trial the "
        "subject of his Oresteia in 458 BC, in which the goddess Athena founds a court to end the killing in the house of Atreus.",
  strategy="The starting point of justice: it costs nothing and does nothing. Leave it as soon as any court is known.",
  icon=('A dagger driven into the ground, tied with a red cord',
        'One bronze dagger stuck upright in bare earth, a blood-red cord knotted round its hilt and trailing on the ground. '
        'Bronze, red and earth brown under a grey sky; stark and simple.'))

C(key='TRIAL_BY_ORDEAL', option='HZ_JUSTICE', name='Trial by Ordeal', era='ANCIENT', tech='TECH_DIVINATION', upkeep='LOW', anarchy=1,
  ai=3,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -2)]),
       ('iStateReligionHappiness', 1),
       ('CommerceModifiers', (0, -2, 0, 0))],
  rev=[],
  flav=[('RELIGION', 3)],
  pedia="When witnesses fail, let the gods judge. The laws of Ur-Nammu and of Hammurabi send a person accused of sorcery to the "
        "river; under Hammurabi, if it overwhelms him he was guilty, and if he comes out safe his accuser dies. Indian law books "
        "describe ordeals by fire, water, poison and the balance. In early medieval Europe the accused carried a hot iron nine feet or "
        "was lowered into blessed water, and the wound or the floating told the verdict; others cleared themselves by an oath "
        "sworn with a set number of oath-helpers. The procedure needed a priest and a shared belief, and where both were present "
        "many of the guilty confessed rather than face it. The church withdrew its clergy from ordeals at the Fourth Lateran "
        "Council of 1215, and within a lifetime they were gone from the courts of western Europe.",
  strategy="Cheap justice in the hands of priests: a little less crime, and contentment in every city that holds the state "
           "religion. Trusting omens over evidence slows research.",
  icon=('A bare hand holding a red-hot iron bar',
        'An open bare hand, palm up, carrying a short iron bar that glows orange-white with heat, thin smoke rising. Glowing '
        'orange against a dark stone-blue ground; the glow is the subject.'))

C(key='WRITTEN_CODES', option='HZ_JUSTICE', name='Written Codes', era='CLASSICAL', tech='TECH_CODE_OF_LAWS', upkeep='MEDIUM', anarchy=1,
  ai=3,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -3)]),
       ('TradeYieldModifiers', (0, 0, 3)),
       ('iNumCitiesMaintenanceModifier', -5),
       ('BuildingProductionModifiers', [('BUILDING_COURTHOUSE', 20)])],
  rev=[],
  flav=[('GOLD', 3)],
  pedia="A law that is written down can be read back to the judge. The oldest surviving code was issued by Ur-Nammu of Ur about "
        "2100 BC. Hammurabi of Babylon had 282 rulings cut into a stone pillar about 1754 BC so that, as its closing words say, "
        "a wronged man might have the inscription read out and understand his case. The penalties named there differ for "
        "nobles, commoners and slaves, but each could know what applied to him. In Athens the code of Draco in 621 BC brought "
        "homicide before a court instead of leaving it to private vengeance. In Rome the commoners forced the patricians to publish the Twelve Tables in "
        "451 and 450 BC, and schoolboys learned them by heart for centuries. Written law curbed the whim of magistrates and made "
        "contracts safer between strangers. It was often severe; the name of Draco became a byword.",
  strategy="Published law makes trade safer and the realm cheaper to administer: trade routes pay more, each extra city costs "
           "less, Courthouses are built faster and crime falls a little. The clerks and judges need a medium upkeep.",
  icon=('A black stone pillar covered in script',
        'One tall rounded pillar of polished black stone, its face covered with fine horizontal lines of wedge-shaped writing, '
        'standing alone on a low base. Black stone with pale engraved lines on a warm sand ground.'))

C(key='JURY_TRIAL', option='HZ_JUSTICE', name='Jury Trial', era='MEDIEVAL', tech='TECH_HZ_COMMON_LAW', upkeep='MEDIUM', anarchy=1,
  ai=3,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -3)]),
       ('BuildingHappinessChanges', [('BUILDING_COURTHOUSE', 1), ('BUILDING_LOCAL_COURTHOUSE', 1)]),
       ('SpecialistValids', [('SPECIALIST_LAWYER', 1)]),
       ('iNumCitiesMaintenanceModifier', 5)],
  rev=[],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  pedia="To be judged by one's neighbours is an old idea; the courts of Athens sat with hundreds of citizen jurors chosen by lot. "
        "The jury of the common law grew from an administrative device of Henry II of England. By the Assize of Clarendon in "
        "1166 twelve lawful men of every hundred had to report on oath who was suspected of robbery or murder, and after the "
        "church abandoned the ordeal in 1215 such panels were asked to decide guilt as well. The royal judges who rode circuit "
        "applied the same rules everywhere and followed earlier decisions, which is how a common law arose. In 1670, after "
        "jurors had been fined for acquitting the Quaker William Penn, the judges ruled in Bushel's Case that a jury cannot be "
        "punished for its verdict. The system is slow and takes people from their work, but its verdicts are trusted.",
  strategy="Justice that people trust: every Courthouse adds contentment, a city may employ any number of Lawyers, and crime "
           "falls a little. Sessions in every town make each extra city more costly to run.",
  icon=('Twelve seated jurors behind a wooden rail',
        'Two short rows of six plain seated figures, shown as simple dark silhouettes of heads and shoulders, behind a low '
        'wooden rail. Brown wood and muted green; the twelve heads in two rows are the recognisable pattern.'))

C(key='INQUISITORIAL_COURTS', option='HZ_JUSTICE', name='Inquisitorial Courts', era='RENAISSANCE', tech='TECH_JURISPRUDENCE',
  upkeep='HIGH', anarchy=1, ai=2,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -4)]),
       ('FreeSpecialistCounts', [('SPECIALIST_INVESTIGATOR', 1)]),
       ('iDistanceMaintenanceModifier', -10),
       ('iCivicHappiness', -1)],
  rev=[],
  flav=[('ESPIONAGE', 4), ('GOLD', 1)],
  pedia="In the inquisitorial procedure the judge does not wait for an accuser. He opens the inquiry himself, questions "
        "witnesses, gathers the evidence in a written file and decides the case on it. Pope Innocent III introduced the method "
        "in the church courts around 1200, and the universities that taught Roman law at Bologna and elsewhere trained the "
        "jurists who carried it into the royal courts of the continent. The criminal code of the emperor Charles V, the Carolina "
        "of 1532, and the French ordinance of 1670 gave it lasting form. Because a conviction required a confession or two "
        "eyewitnesses, judges were allowed to order torture under set conditions until the reforms of the eighteenth century. "
        "The system gave rulers salaried judges who applied one law in every province. The investigating magistrate of modern "
        "France descends from it.",
  strategy="Professional judges tie the provinces to the centre: a free Investigator works in every city, crime falls and distant "
           "cities cost less. Secret files and harsh questioning cost contentment, and the upkeep is high.",
  icon=('A magnifying lens over a page of handwriting',
        'A round brass-rimmed magnifying lens held by a hand in a black judicial sleeve over a page of dense handwriting, the '
        'few letters under the glass enlarged and sharp. Brass, cream paper and black on a dark red ground; the lens is the '
        'bold shape, and there is no seal (two other civics show sealed documents).'))

C(key='PENAL_COLONIES', option='HZ_JUSTICE', name='Penal Colonies', era='RENAISSANCE', tech='TECH_COLONIALISM', upkeep='MEDIUM',
  anarchy=1, ai=6,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -6)]),
       ('UnitProductionModifiers', [('UNIT_SETTLER', 20), ('UNIT_COLONIST', 20), ('UNIT_PIONEER', 20)]),
       ('iWorkerSpeedModifier', 10),
       ('iPopulationgrowthratepercentage', 10)],
  rev=[],
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  pedia="Transportation rid the home country of its convicts and gave new lands their first labourers. Portugal sent condemned "
        "men, the degredados, to its African and Brazilian outposts from the fifteenth century. Britain shipped some fifty "
        "thousand convicts to its American colonies between 1718 and 1775, and when that door closed it founded a settlement at "
        "Sydney Cove in 1788; about 162,000 men and women were carried to Australia before the last ship arrived in 1868. France "
        "used Guiana, where the last prisoners left in 1953, and New Caledonia; Russia used Siberia and the island of Sakhalin, "
        "which Anton Chekhov visited in 1890 and described. Convicts cleared ground, cut roads and built harbours, and many "
        "stayed as settlers when their terms ended. The system was cheap for the courts and hard on those sent, and free "
        "colonists came to resent it.",
  strategy="Convicts become colonists: crime falls at home, settlers are built faster and workers work harder. The cities that "
           "send them grow more slowly.",
  icon=('A ball and chain on a beach, a ship on the horizon',
        'An iron ball and chain with an open leg shackle lying on pale sand in the foreground, and far out on a blue sea a small '
        'three-masted sailing ship. Iron black, sand yellow, sea blue.'))

C(key='PENITENTIARIES', option='HZ_JUSTICE', name='Penitentiaries', era='INDUSTRIAL', tech='TECH_CRIMINOLOGY', upkeep='HIGH', anarchy=1,
  ai=8,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -10)]),
       ('YieldModifiers', (0, 2, 0)),
       ('BuildingProductionModifiers', [('BUILDING_JAIL', 20)]),
       ('BuildingHealthChanges', [('BUILDING_JAIL', -1)])],
  rev=[],
  flav=[('PRODUCTION', 4)],
  pedia="Until the late eighteenth century a gaol was a place to wait for trial, the gallows or a ship. The reformer John Howard, "
        "who toured the prisons of Britain and Europe and published what he found in 1777, proposed clean cells, paid gaolers "
        "and work. Philadelphia opened a penitentiary house at its Walnut Street Jail in 1790, and two rival American models "
        "followed: Auburn in New York, where convicts worked together in enforced silence, and the Eastern State Penitentiary of "
        "1829, where each lived and worked alone in a cell. Visitors came from all over Europe to study them; the journey of "
        "Alexis de Tocqueville in 1831 began as such an inspection. Imprisonment replaced the lash and the scaffold as the usual "
        "sentence, and prison workshops earned part of their keep. The buildings were costly, soon overcrowded and seldom healthy.",
  strategy="The strongest check on crime before the far future, with prison workshops adding production and Jails built faster. "
           "Every Jail harms the health of its city and the upkeep is high.",
  icon=('An iron-barred cell door',
        'A heavy riveted iron cell door seen straight on, with a small barred grille at eye height and a large keyhole, set in a '
        'wall of grey stone blocks. Iron grey and cold blue, a thin line of yellow light under the door.'))

C(key='REHABILITATIVE_JUSTICE', option='HZ_JUSTICE', name='Rehabilitative Justice', era='ATOMIC', tech='TECH_HZ_HUMAN_RIGHTS',
  upkeep='HIGH', anarchy=1, ai=6,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -6), ('PROPERTY_EDUCATION', 3)]),
       ('iCivicHappiness', 2),
       ('CommerceModifiers', (-3, 0, 0, 0))],
  rev=[],
  flav=[('GROWTH', 3), ('CULTURE', 3)],
  pedia="The reformatory at Elmira in New York, opened in 1876 under Zebulon Brockway, held young offenders for no fixed term: "
        "schooling, a trade and good conduct earned release on parole. Probation began in Boston in 1841, when the bootmaker "
        "John Augustus persuaded a court to release a drunkard into his care, and separate courts for children followed in "
        "Chicago in 1899. After 1945 the aim entered international law. The United Nations adopted rules for the treatment of "
        "prisoners in 1955, and its Covenant on Civil and Political Rights of 1966 states that the essential aim of a prison "
        "system is the reformation and social rehabilitation of those it holds. The Nordic countries built small open prisons on this "
        "principle, with work, study and leave. It costs more for each prisoner than a cell block does and asks the public to "
        "be patient.",
  strategy="Sentences meant to return a citizen: happier cities, less crime and more education. Teachers and probation officers "
           "cost gold on top of a high upkeep.",
  icon=('An open barred gate with a sapling growing in it',
        'A gate of iron bars swung wide open, and in the open gateway a young green tree with a few leaves growing from the '
        'ground in sunlight. Iron grey gate, fresh green, warm morning light.'))

C(key='PREDICTIVE_POLICING', option='HZ_JUSTICE', name='Predictive Policing', era='NANOTECH', tech='TECH_MASS_SURVEILLANCE',
  upkeep='HIGH', anarchy=2, ai=4,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -12)]),
       ('FreeSpecialistCounts', [('SPECIALIST_INVESTIGATOR', 2)]),
       ('CommerceModifiers', (0, 0, -5, 10)),
       ('iCivicPercentAnger', 5)],
  rev=[],
  flav=[('ESPIONAGE', 6)],
  pedia="Police have long put pins in maps. In 1994 New York began weekly reviews of mapped crime figures, and studies showed "
        "that a few street corners produce much of the crime of a city. In 2011 mathematicians led by George Mohler published a "
        "model, borrowed from the study of earthquake aftershocks, that forecast where burglaries were likely next, and forces "
        "in Los Angeles and Kent tested patrols guided by such forecasts. Other programmes scored individuals; Chicago kept a "
        "list of people judged likely to shoot or be shot from 2013 until 2019. Reviewers found that forecasts fed by past "
        "arrests send officers back to the same districts, and the European Union restricted the profiling of individuals in "
        "its Artificial Intelligence Act of 2024. A state with sensors everywhere could make the forecasts far sharper. Whether "
        "it should is the question.",
  strategy="Crime is crushed, espionage soars and two free Investigators work in every city. A share of the people in every "
           "city resent being watched, which is felt most in the largest cities, and culture withers.",
  icon=('A street map with one block glowing red',
        'A dark city street grid seen from above in thin blue lines, one block lit bright red, a thin blue circle with cross '
        'hairs closing on it. Red on dark navy with electric blue lines.'))

C(key='SYNTHETIC_JURISTS', option='HZ_JUSTICE', name='Synthetic Jurists', era='NANOTECH', tech='TECH_HZ_SYNTHETIC_PERSONHOOD',
  upkeep='HIGH', anarchy=2, ai=10,
  eff=[('PropertyManipulators', [('PROPERTY_CRIME', -12)]),
       ('iNumCitiesMaintenanceModifier', -10),
       ('iDistanceMaintenanceModifier', -10),
       ('CommerceModifiers', (5, 0, 0, 0)),
       ('iGreatPeopleRateModifier', -10)],
  rev=[],
  flav=[('GOLD', 4), ('SCIENCE', 3)],
  pedia="Lawyers have tried to mechanise their reasoning for as long as there have been computers. In 1977 the TAXMAN program of "
        "Thorne McCarty reasoned about corporate tax law, and in 1986 a team at Imperial College London wrote the British "
        "Nationality Act as a logic program that could answer who was a citizen. By the 2010s courts in several countries used "
        "statistical scores to help set bail, and China opened internet courts in which routine disputes were filed, heard and "
        "decided online. Critics showed that a program can inherit the bias of the cases it learned from and cannot easily "
        "explain itself. Once built minds are persons before the law, with duties of their own, the bench is open to them. Such "
        "judges would hear every case at once, never tire and take no bribe. They would also have no use for mercy unless it "
        "was written down.",
  strategy="Tireless courts that cannot be bribed: crime falls, distant and numerous cities are cheaper to run and gold income "
           "rises. With no human bench or bar fewer great people appear, and the machines need a high upkeep.",
  icon=('Steel scales with a glowing core',
        'A pair of balance scales made of bright polished steel, perfectly level, with a small glowing blue sphere at the pivot '
        'instead of a human hand holding them. Steel silver and cool blue glow on a white-grey ground.'))


# ---------------------------------------------------------------------------------------------------------------- writer
# live tag order of CIV4CivicInfos.xml (order.py), so that diffs against the core file stay readable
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
         'ImprovementYieldChanges', 'PropertyManipulators', 'bUpgradeAnywhere', 'iRevIdxLocal', 'iRevIdxNational',
         'iRevIdxSwitchTo', 'iRevReligiousFreedom', 'iRevLaborFreedom', 'iRevEnvironmentalProtection', 'iRevDemocracyLevel',
         'bCommunism', 'bCanDoElection', 'iNationalCaptureProbabilityModifier', 'iNationalCaptureResistanceModifier',
         'WeLoveTheKing', 'iAttitudeShareMod', 'UnitCombatProductionModifiers', 'BuildingProductionModifiers',
         'iForeignTradeRouteModifier', 'UnitProductionModifiers', 'CivicAttitudeChanges', 'iPopulationgrowthratepercentage',
         'iFreeUnitUpkeepCivilianPopPercent', 'Flavors', 'FreeSpecialistCounts']

YIELD3 = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers')
COMM4 = ('CommerceModifiers', 'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
PAIRS = {  # tag -> (entry element, type element, value element)
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'iHappinessChange'),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'iHealthChange'),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'iProductionModifier'),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'iProductionModifier'),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'iProductionModifier'),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'bValid'),
    'FreeSpecialistCounts': ('FreeSpecialistCount', 'SpecialistType', 'iFreeSpecialistCount'),
    'Hurrys': ('Hurry', 'HurryType', 'bHurry'),
    'Flavors': ('Flavor', 'FlavorType', 'iFlavor'),
}


def xml_value(tag, v):
    """table value -> nested (tag, value) structure for emit()"""
    if tag in YIELD3:
        assert len(v) == 3, tag
        return [('iYield', x) for x in v]
    if tag in COMM4:
        assert len(v) == 4, tag
        return [('iCommerce', x) for x in v]
    if tag in PAIRS:
        ent, a, b = PAIRS[tag]
        return [(ent, [(a, t), (b, n)]) for t, n in v]
    if tag == 'PropertyManipulators':
        return [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                    ('GameObjectType', 'GAMEOBJECT_CITY'), ('RelationType', 'RELATION_ASSOCIATED'),
                                    ('iAmountPerTurn', n)]) for p, n in v]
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


def civic_tags(e):
    """All tags of one civic as an ordered list of (tag, table value)."""
    t = 'CIVIC_HZ_' + e['key']
    d = [('CivicOptionType', 'CIVICOPTION_' + e['option']), ('Type', t), ('Description', 'TXT_KEY_' + t),
         ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
         ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % e['key'].lower()),
         ('TechPrereq', e['tech'] or 'NONE')]
    if e['tech'] is None:
        # the default of the new category: nothing else at all
        assert not e['eff'] and not e['rev'] and not e['flav'] and e['upkeep'] is None and not e['anarchy'] and not e.get('ai')
        return d
    d.append(('iAnarchyLength', e['anarchy']))
    if e['upkeep']:
        d.append(('Upkeep', 'UPKEEP_' + e['upkeep']))
    if e.get('ai'):
        d.append(('iAIWeight', e['ai']))
    d += list(e['eff']) + list(e['rev'])
    if e.get('wltk'):
        d.append(('WeLoveTheKing', e['wltk']))
    if e['flav']:
        d.append(('Flavors', [('FLAVOR_' + f, n) for f, n in e['flav']]))
    names = [k for k, _ in d]
    assert len(names) == len(set(names)), '%s: a tag twice' % t
    for k in names:
        assert k in ORDER, '%s: tag %s has no place in ORDER' % (t, k)
    d.sort(key=lambda kv: ORDER.index(kv[0]))
    return d


def civic_xml(e):
    out = ['\t\t<CivicInfo>']
    for tag, v in civic_tags(e):
        emit(out, 3, tag, xml_value(tag, v))
    out.append('\t\t</CivicInfo>')
    return out


# ---------------------------------------------------------------------------------------------------------------- short forms
def short(tag, v):
    s = {'iCivicHappiness': '%+d happy', 'iLargestCityHappiness': '%+d happy in the largest cities',
         'iDistanceMaintenanceModifier': 'distance maintenance %+d', 'iNumCitiesMaintenanceModifier': 'city-count maintenance %+d',
         'iWarWearinessModifier': 'war weariness %+d', 'iMilitaryProductionModifier': 'military production %+d',
         'iGreatPeopleRateModifier': 'great people %+d', 'iGreatGeneralRateModifier': 'great generals %+d',
         'iFreeExperience': '%+d XP', 'iCivicPercentAnger': 'anger %+d percent of citizens',
         'iWorkerSpeedModifier': 'workers %+d', 'iImprovementUpgradeRateModifier': 'improvement growth %+d',
         'iFreeUnitUpkeepMilitaryPopPercent': 'free military upkeep %d per 100 citizens', 'iMaxConscript': 'draft %d',
         'iStateReligionHappiness': '%+d happy with the state religion', 'iNonStateReligionHappiness': '%+d happy per other religion',
         'iStateReligionBuildingProductionModifier': 'state religion buildings %+d',
         'iPopulationgrowthratepercentage': 'food to grow %+d percent'}
    if tag in s:
        return s[tag] % v
    if tag == 'bStateReligion':
        return 'state religion'
    if tag == 'iTradeRoutes':
        return '%+d trade route%s' % (v, '' if abs(v) == 1 else 's')
    if tag in YIELD3:
        return {'YieldModifiers': 'yields', 'CapitalYieldModifiers': 'capital yields', 'TradeYieldModifiers': 'trade yields'}[tag] + \
            ' %s (F/P/C)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag in COMM4:
        return {'CommerceModifiers': 'commerce', 'CapitalCommerceModifiers': 'capital commerce',
                'SpecialistExtraCommerces': 'per specialist'}[tag] + ' %s (G/R/C/E)' % '/'.join('%+d' % x if x else '0' for x in v)
    if tag == 'PropertyManipulators':
        return ', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower(), n) for p, n in v)
    if tag == 'FreeSpecialistCounts':
        return ', '.join('%d free %s%s' % (n, t.replace('SPECIALIST_', '').title(), '' if n == 1 else 's') for t, n in v)
    if tag == 'SpecialistValids':
        return ', '.join('unlimited %ss' % t.replace('SPECIALIST_', '').title() for t, n in v)
    if tag in PAIRS:
        word = {'BuildingHappinessChanges': 'happy', 'BuildingHealthChanges': 'health', 'BuildingProductionModifiers': 'production',
                'UnitProductionModifiers': 'production', 'UnitCombatProductionModifiers': 'production'}[tag]
        names = [t.split('_', 1)[1].replace('_', ' ').title() for t, n in v]
        vals = set(n for t, n in v)
        if len(vals) == 1:
            return '%s: %+d %s' % (' / '.join(names), list(vals)[0], word)
        return '; '.join('%s %+d %s' % (nm, n, word) for nm, (t, n) in zip(names, v))
    return '%s %s' % (tag, v)


def summary(e):
    if e['tech'] is None:
        return '(default: no effect, no upkeep)'
    parts = [short(k, v) for k, v in e['eff']]
    if e.get('ai'):
        parts.append('AI weight %d' % e['ai'])
    return '; '.join(parts)


# ---------------------------------------------------------------------------------------------------------------- checks + main
def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


def main():
    problems = []
    seen = set()
    for e in CIVICS:
        k = e['key']
        if k in seen:
            problems.append('duplicate key ' + k)
        seen.add(k)
        for label, s in (('name', e['name']), ('pedia', e['pedia']), ('strategy', e['strategy']), ('icon subject', e['icon'][0]),
                         ('icon brief', e['icon'][1])):
            if any(ord(ch) > 126 or ord(ch) < 32 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (k, label))
        if not 90 <= words(e['pedia']) <= 150:
            problems.append('%s pedia has %d words (90-150)' % (k, words(e['pedia'])))
        if re.search(r'\d', e['strategy']):
            problems.append('%s strategy has a digit' % k)
        if not 1 <= sentences(e['strategy']) <= 3:
            problems.append('%s strategy has %d sentences' % (k, sentences(e['strategy'])))
    first_justice = [e for e in CIVICS if e['option'] == 'HZ_JUSTICE'][0]
    if first_justice['tech'] is not None:
        problems.append('the first Justice civic must be the tech-less default')
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)
        sys.exit(1)

    mod = os.path.join(TV, 'Modules', 'Horizons')
    txt = os.path.join(TV, 'XML', 'GameText', 'Modules', 'Horizons')
    for p in (mod, txt):
        if not os.path.isdir(p):
            os.makedirs(p)

    def write(path, lines):
        open(path, 'w', encoding='ascii', newline='\n').write('\n'.join(lines) + '\n')

    write(os.path.join(mod, 'Horizons_TV_CIV4CivicOptionInfos.xml'), [
        "<?xml version='1.0' encoding='UTF-8'?>",
        '<!-- Horizons module, batch TV (round 7 "Tapestry"): the new civic category Justice -->',
        '<Civ4CivicOptionInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
        '\t<CivicOptionInfos>', '\t\t<CivicOptionInfo>', '\t\t\t<Type>%s</Type>' % OPTION_NEW,
        '\t\t\t<Description>TXT_KEY_%s</Description>' % OPTION_NEW, '\t\t</CivicOptionInfo>', '\t</CivicOptionInfos>',
        '</Civ4CivicOptionInfos>'])

    n_old = sum(1 for e in CIVICS if e['option'] != 'HZ_JUSTICE')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TV (round 7 "Tapestry"): %d civics of state and society in six live categories and the '
           '%d civics of the new category Justice (its default, Blood Feud, first) -->' % (n_old, len(CIVICS) - n_old),
           '<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">', '\t<CivicInfos>']
    for e in CIVICS:
        xml += civic_xml(e)
    xml += ['\t</CivicInfos>', '</Civ4CivicInfos>']
    write(os.path.join(mod, 'Horizons_TV_CIV4CivicInfos.xml'), xml)

    t = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(k, v):
        t.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>'])
    text('TXT_KEY_' + OPTION_NEW, OPTION_NAME)
    text('TXT_KEY_CIVICOPTION_ABBR_' + OPTION_NEW[len('CIVICOPTION_'):], OPTION_ABBR)
    for e in CIVICS:
        k = 'TXT_KEY_CIVIC_HZ_' + e['key']
        text(k, e['name'])
        text(k + '_PEDIA', e['pedia'])
        text(k + '_STRATEGY', e['strategy'])
    for k, v in EXTRA_TEXT:
        text(k, v)
    t.append('</Civ4GameText>')
    write(os.path.join(txt, 'Horizons_TV_CIV4GameText.xml'), t)

    rows = ['id\tkind\tsubject\tbrief']
    for e in CIVICS:
        cat = OPTION_NAME if e['option'] == 'HZ_JUSTICE' else e['option'].title()
        rows.append('\t'.join(('hz_civic_' + e['key'].lower(), 'icon', e['icon'][0],
                               'Civic button for "%s" (category %s). %s One bold symbol, no text, readable at 48 pixels.'
                               % (e['name'], cat, e['icon'][1]))))
    write(os.path.join(TV, 'art_TV.tsv'), rows)

    tab = ['category\tname\ttype\tera\ttech\tupkeep\tanarchy\teffects']
    for e in CIVICS:
        tab.append('\t'.join((OPTION_NAME if e['option'] == 'HZ_JUSTICE' else e['option'].title(), e['name'], 'CIVIC_HZ_' + e['key'],
                              e['era'].title(), e['tech'] or 'NONE', e['upkeep'] or '-', str(e['anarchy']), summary(e))))
    write(os.path.join(HERE, 'table_TV.txt'), tab)

    print('civics %d (old categories %d, Justice %d); text keys %d; art rows %d'
          % (len(CIVICS), n_old, len(CIVICS) - n_old, 2 + 3 * len(CIVICS) + len(EXTRA_TEXT), len(rows) - 1))
    for e in CIVICS:
        print('  %-10s %-24s %-11s %-30s %-7s pedia %3d w  strategy %2d w / %d s  | %s' % (
            e['option'].replace('HZ_', ''), e['name'], e['era'].title(), e['tech'] or 'NONE', e['upkeep'] or '-',
            words(e['pedia']), words(e['strategy']), sentences(e['strategy']), summary(e)))
    print('written: Horizons_TV_CIV4CivicOptionInfos.xml, Horizons_TV_CIV4CivicInfos.xml, Horizons_TV_CIV4GameText.xml, '
          'art_TV.tsv, _work\\table_TV.txt')


if __name__ == '__main__':
    main()
