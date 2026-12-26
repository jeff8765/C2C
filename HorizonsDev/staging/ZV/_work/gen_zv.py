# -*- coding: ascii -*-
"""Generator for batch ZV (round 14 "Cavalcade", civics V1): 13 new LADDER rungs in the live categories Family (4),
Urbanism (4), Doctrine (4) and Language (1) - the V1 rows of content\\r14\\plan\\civics_r14.tsv.

    python gen_zv.py        writes Modules\\Horizons\\Horizons_ZV_CIV4CivicInfos.xml, the GameText file, _work\\art_ZV.tsv,
                            _work\\table_ZV.txt (writer: civwriter_r14.py; shape = round 11's staging\\IA..IE)
    then python ladder_r14.py (the 16 / 160-city ladder test) and python verify_zv.py

ONE table (CIVICS, filled by C(...)) holds every name, number and text. Rules of the numbers (notes_ZV.md):
  * a new rung sits BETWEEN two live rungs: never worse than the rung below, better by a visible step, and the live rung
    above must still beat it (ladder_r14.py proves both for a 16-city and a 160-city empire);
  * lines move toward the rung above, never past it; upkeep / anarchy / iAIWeight as the neighbours have them
    (Family and Doctrine LOW all along, anarchy 0 in Family from the Classical rungs on, Urbanism and Doctrine 1;
    Language anarchy 0, upkeep of the NEXT rung (round 11 IE review), the live attitude block);
  * Language: gold / research between Plain Language 53/53 and Universal Translator 61/61 = 56/57, the value the
    dropped Interspecies Accord held in DECISIONS_R11 22.
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import civwriter_r14 as W

BATCH = 'ZV'
CIVICS = []


def C(**k):
    CIVICS.append(k)


NO, YES = 'TXT_KEY_CIVIC_NO_SPEAK_SAME', 'TXT_KEY_CIVIC_SPEAK_SAME'
# the block every live Language civic carries (core CIV4CivicInfos.xml, TI, VB, IE), verbatim
LANGUAGE_BLOCK = [('CIVIC_NONVERBAL', -3, NO), ('CIVIC_NATIVE_LANGUAGE', -2, NO), ('CIVIC_TRADE_LANGUAGE', -1, NO),
                  ('CIVIC_CODIFIED', 1, YES), ('CIVIC_WORLD_LANGUAGE', 2, YES), ('CIVIC_UNIVERSAL_TRANSLATOR', 3, YES),
                  ('CIVIC_TELEPATHIC', 4, YES), ('CIVIC_XENOSEMIOTIC', 5, YES)]

# ============================================================================================================ FAMILY
# live: Companionate Marriage 69 | Protected Childhood 95 | Planned Families 119 | Beanpole Families 137 | Habitat Natalism 166
C(key='MARRIED_WOMENS_PROPERTY', option='HZ_FAMILY', optname='Family', kind='ladder', name="Married Women's Property",
  tech='TECH_EMANCIPATION', upkeep='LOW', anarchy=0, ai=4,
  eff=[('iGreatPeopleRateModifier', 10), ('iExtraHealth', 1), ('iCivicHappiness', 2), ('CommerceModifiers', (2, 1, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_BIRTHING_HOUSE', 1), ('BUILDING_HZ_FOUNDLING_WHEEL', 1), ('BUILDING_ORPHANAGE', 1)]),
       ('iPopulationgrowthratepercentage', -9)],
  flav=[('GROWTH', 2), ('GOLD', 2), ('CULTURE', 2)],
  pedia="Under the English common law of coverture a married woman had no separate standing in law: whatever she owned "
        "when she married, and any wage, gift or inheritance that came to her afterwards, passed under her husband's "
        "control. Wealthy fathers worked around the rule with marriage settlements and pin money. The court case of "
        "Caroline Norton in 1836 made the injustice widely known. The Married Women's Property Act of 1870 let wives keep "
        "the money they earned and inherit property in their own name, and the act of 1882 let a married woman own, buy "
        "and sell her separate property and sue and be sued in her own name. In the United States Mississippi led in 1839 "
        "and the New York law of 1848 became the model for other states. A wife who keeps her wages spends them on her "
        "household and her children.",
  strategy="Wives keep their own earnings and estate: gold and research rise a little over Companionate Marriage and "
           "families grow a little faster, while great people and contentment stay as before.",
  icon=("A purse and a house key in a woman's hand",
        "A woman's hand in a dark Victorian cuff holding a small leather purse and an iron house key, resting on a folded "
        "deed tied with red ribbon. Warm leather, brass and paper tones on a dark green ground."))

C(key='FAMILY_ALLOWANCES', option='HZ_FAMILY', optname='Family', kind='ladder', name='Family Allowances',
  tech='TECH_HZ_HUMAN_RIGHTS', upkeep='LOW', anarchy=0, ai=5,  # r14-rev-c: 4 -> 5 (AI climb, review_ZV.md)
  eff=[('iGreatPeopleRateModifier', 12), ('iExtraHealth', 2), ('iCivicHappiness', 2), ('CommerceModifiers', (1, 2, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_HZ_KINDERGARTEN', 1), ('BUILDING_ORPHANAGE', 1), ('BUILDING_DAY_CARE_CENTER', 1)]),
       ('iPopulationgrowthratepercentage', -10)],
  flav=[('GROWTH', 3), ('SCIENCE', 2)],
  pedia="In 1916 the engineer Emile Romanet began to pay the workers of the Joya works at Grenoble an allowance for their "
        "children. In 1918 employers in the Morbihan founded France's first fund to share the cost, so that no firm would "
        "shun the fathers of large families. The French law of 11 March 1932, the loi Landry, made membership of such "
        "funds compulsory for every employer in industry and commerce. In Britain Eleanor Rathbone campaigned from 1918 "
        "for allowances paid directly to mothers, and argued in The Disinherited Family in 1924 that wages paid to men "
        "whatever the size of their families kept mothers dependent. The Beveridge Report of 1942 proposed family "
        "allowances, and the Family Allowances Act of 1945 paid five shillings a week for every child but the eldest from "
        "August 1946. Children with a little money behind them grow up healthier.",
  strategy="An allowance for every child: families grow faster, great people arise more often and kindergartens, "
           "orphanages and day care centres please their cities.",
  icon=("Coins falling into a small child's hand",
        "A child's small open hand seen from below, three bright coins falling into it from an adult's hand above, a "
        "woollen sleeve on each arm. Warm amber light on a soft blue ground."))

C(key='PARENTAL_LEAVE', option='HZ_FAMILY', optname='Family', kind='ladder', name='Parental Leave',
  tech='TECH_HZ_MEDICAL_IMAGING', upkeep='LOW', anarchy=0, ai=5,
  eff=[('iGreatPeopleRateModifier', 15), ('iExtraHealth', 2), ('iCivicHappiness', 3), ('CommerceModifiers', (2, 4, 3, 0)),
       ('BuildingHappinessChanges', [('BUILDING_DAY_CARE_CENTER', 1), ('BUILDING_HZ_KINDERGARTEN', 1),
                                     ('BUILDING_HZ_FAMILY_PLANNING_CLINIC', 1)]),
       ('iPopulationgrowthratepercentage', -11)],
  flav=[('GROWTH', 3), ('SCIENCE', 2), ('GOLD', 1)],
  pedia="Until 1974 Swedish mothers could draw a maternity benefit for one hundred and eighty days after a birth, and "
        "fathers could draw nothing. That year Sweden replaced it with a parental insurance open to mothers and fathers "
        "alike, so that parents could share the paid days between them, and Iceland, Denmark, Norway and Finland soon "
        "followed. Few fathers took the days at first, and at the end of the 1970s a public campaign starring a famous "
        "weightlifter urged men to take a larger share. Later reforms reserved days for each parent that cannot be handed "
        "to the other. Today the benefit can be paid for up to four hundred and eighty days for a child, ninety of them "
        "kept for each parent. Where both parents can keep their work and their place at home, more mothers stay in work "
        "and children know both parents.",
  strategy="Mothers and fathers share paid leave: cities are happier, research rises and great people arise as often as "
           "under Planned Families, while day care centres, kindergartens and family planning clinics please their cities.",
  icon=("Two adult hands cradling a sleeping baby",
        "A sleeping baby wrapped in a pale yellow blanket, held from either side by two adult hands, one in a dark sleeve "
        "and one in a light sleeve. Soft cream and green on a dusky blue ground."))

C(key='MULTIGENERATIONAL_HOMES', option='HZ_FAMILY', optname='Family', kind='ladder', name='Multigenerational Homes',
  tech='TECH_ANTI_AGING_MEDICINE', upkeep='LOW', anarchy=0, ai=5,
  eff=[('iGreatPeopleRateModifier', 17), ('iExtraHealth', 3), ('iCivicHappiness', 3), ('CommerceModifiers', (2, 5, 4, 0)),
       ('BuildingHappinessChanges', [('BUILDING_RETIREMENT_HOME', 2), ('BUILDING_HZ_GERIATRIC_WARD', 1),
                                     ('BUILDING_DAY_CARE_CENTER', 1)]),
       ('iPopulationgrowthratepercentage', -13)],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  pedia="The large household of several generations is the old model that the German word Mehrgenerationenhaus calls "
        "back, and it names two answers to the small modern household. One is a house that people of different ages "
        "share by choice for the long term, each with a flat of their own and a kitchen, guest rooms and garden in "
        "common. The other, since 2003, is an open day centre where children, parents and old people meet and help one "
        "another, with child care, advice and company under one roof. The idea began in Lower Saxony, and from 2006 a "
        "federal action programme spread such houses across Germany, followed by further programmes to the present day. "
        "When lives grow long, the old who care for the young and the young who care for the old both live better.",
  strategy="Young and old live and help each other under one roof: great people arise more often, research rises, families "
           "grow faster and retirement homes please their cities greatly.",
  icon=("A narrow house with figures of four ages at its windows",
        "A narrow three-storey house front with four lit windows; in them a grandmother, a father, a teenager and a "
        "toddler as simple silhouettes. Warm window light on a deep purple evening ground."))

# ============================================================================================================ URBANISM
# live: Grand Manner 64 | Great Renovation 90 | Town and Country Planning 117 | Compact City 132 |
#       Habitat Zoning 144 / Arcological Planning 148 (pair) | Orbital Megalopolis 168
C(key='IMPROVEMENT_COMMISSIONS', option='HZ_CITIES', optname='Urbanism', kind='ladder', name='Improvement Commissions',
  tech='TECH_HZ_STREET_LIGHTING', upkeep='MEDIUM', anarchy=1,
  eff=[('iNumCitiesMaintenanceModifier', -10), ('iExtraHealth', 2), ('YieldModifiers', (2, 3, 3)),
       ('CommerceModifiers', (2, 1, 3, 0)), ('CapitalCommerceModifiers', (0, 0, 5, 0))],
  flav=[('GROWTH', 2), ('GOLD', 1)],
  pedia="Old borough corporations and parish vestries were ill equipped for the growing towns of the eighteenth century, "
        "and many new industrial towns had no borough charter at all. Parliament answered town by town. The London and "
        "Westminster Streets Act of 1662 set up commissioners for sewers and street cleaning in the City and in "
        "Westminster; the Manchester Improvement Act of 1765 and the Birmingham Improvement Act of 1769 created boards "
        "of their own. About three hundred boards of improvement commissioners were set up in all, each by a local act. "
        "Their powers varied, but most paved and cleansed the streets, lit them and paid watchmen, and some were known "
        "simply as lighting or paving commissioners. From 1835 reformed borough councils and from 1848 boards of health "
        "took over their work. Paved, lit and swept streets keep a town healthier and its trade busier.",
  strategy="Local boards pave, light and clean the streets: cities are healthier than under Grand Manner and research "
           "rises a little, at the same moderate cost.",
  icon=("An oil street lamp above fresh cobbles and a broom",
        "A black iron oil lamp on a wall bracket glowing above a strip of fresh cobbles, a stiff broom leaning against "
        "the wall below it. Warm yellow light on a dark blue night ground."))

C(key='FUNCTIONAL_CITY', option='HZ_CITIES', optname='Urbanism', kind='ladder', name='Functional City',
  tech='TECH_HIGHWAY_SYSTEMS', upkeep='HIGH', anarchy=1, ai=1,  # r14-rev-c: ai 2 -> 1, research 1 -> 2 (AI climb)
  eff=[('iDistanceMaintenanceModifier', -5), ('iNumCitiesMaintenanceModifier', -10), ('iExtraHealth', 2), ('iCivicHappiness', 1),
       ('YieldModifiers', (2, 5, 3)), ('CommerceModifiers', (2, 2, 3, 0)), ('CapitalCommerceModifiers', (0, 0, 5, 0))],
  flav=[('PRODUCTION', 3), ('GROWTH', 1)],
  pedia="At their congress in Brussels in 1930 the architects of CIAM, the International Congresses of Modern "
        "Architecture, took up the Functional City: a city planned in zones, each serving one function. For their fourth "
        "congress in 1933 they sailed from Marseille to Athens aboard the steamer Patris and compared studies of many "
        "cities drawn to common scales, showing land use and density, transport networks and the region around each "
        "city. They named four functions of the city, dwelling, work, recreation and transport. Le Corbusier edited "
        "their conclusions into the Athens Charter, published during the Second World War, and after the war the Charter "
        "had a huge impact on planning: high housing blocks in open green space, work kept apart, roads for free "
        "movement between them. In the 1950s CIAM itself sought to replace it with a charter of habitat.",
  strategy="Cities zoned for dwelling, work, recreation and transport: production and research rise over Great Renovation "
           "and distance costs less to bear.",
  icon=("A city plan in four coloured zones",
        "A square city plan seen from above, divided into flat blocks of colour, red for housing, grey for industry, "
        "green for parkland, crossed by a white band of roads. Clean graphic style on pale paper."))

C(key='TRANSIT_ORIENTED_DEVELOPMENT', option='HZ_CITIES', optname='Urbanism', kind='ladder', name='Transit-Oriented Development',
  tech='TECH_MAGNETIC_LEVITATION', upkeep='HIGH', anarchy=1,
  eff=[('iDistanceMaintenanceModifier', -5), ('iNumCitiesMaintenanceModifier', -15), ('iExtraHealth', 2),
       ('iLargestCityHappiness', 1), ('iCivicHappiness', 1), ('YieldModifiers', (3, 4, 4)), ('CommerceModifiers', (3, 2, 3, 0)),
       ('CapitalCommerceModifiers', (0, 0, 5, 0))],
  flav=[('GOLD', 2), ('GROWTH', 2), ('PRODUCTION', 1)],
  pedia="Transit-oriented development gathers homes, offices and shops within walking distance of a station. Planners "
        "usually draw the circle at half a mile, about eight hundred metres, the distance most people will walk in ten "
        "minutes to catch a train. Copenhagen's Finger Plan of 1947 laid the city's growth along railway "
        "lines reaching out like the fingers of a hand, and it still guides the city. Curitiba in Brazil, unable to pay "
        "for its first grand plan, organised itself along transport corridors served by buses with limited access and "
        "speeds close to a subway's, and Mexico City followed its example. Arlington County in Virginia has for more "
        "than thirty years concentrated new building around the stations of the Washington Metro, and in 2002 it "
        "received the first national award for smart growth from the Environmental Protection Agency.",
  strategy="Homes, jobs and shops gather around the stations: gold rises, the largest cities are happier and each new city "
           "costs less to run than under Town and Country Planning.",
  icon=("Buildings clustered around a station platform",
        "A small rail station platform at the centre with a sleek train, ringed by a tight cluster of mid-rise buildings "
        "that thin out to green fields at the edge. Clear morning light, steel, glass and green."))

C(key='TORUS_PLANNING', option='HZ_CITIES', optname='Urbanism', kind='ladder', name='Torus Planning',
  tech='TECH_HZ_SPACE_SETTLEMENT_DESIGN', upkeep='EXTREME', anarchy=1, ai=7,  # r14-rev-c: 3 -> 7 (AIs skipped it)
  eff=[('iDistanceMaintenanceModifier', -10), ('iNumCitiesMaintenanceModifier', -15), ('iOtherAreaMaintenanceModifier', -10),
       ('iExtraHealth', 3), ('iLargestCityHappiness', 2), ('iCivicHappiness', 2), ('iCivicPercentAnger', -5),
       ('YieldModifiers', (3, 6, 5)), ('CommerceModifiers', (4, 3, 3, 0)), ('CapitalCommerceModifiers', (0, 0, 5, 0)),
       ('SpecialistExtraCommerces', (1, 1, 0, 0))],
  flav=[('GROWTH', 3), ('PRODUCTION', 2), ('GOLD', 2)],
  pedia="In the summer of 1975 NASA held a summer study at Stanford University to design a permanent home in space for ten "
        "thousand people. The answer, published by NASA in 1977 as Space Settlements, A Design Study, was a "
        "wheel: a torus about 1.8 kilometres across that turns once a minute, so that the "
        "inside of its outer rim feels between nine tenths and all of Earth's gravity. A large mirror that does not turn "
        "sends sunlight into the ring through further mirrors. Gerard O'Neill later proposed a sphere instead, but the "
        "torus remains the best known plan of a space city. A city laid out on such a ring cannot sprawl: every "
        "neighbourhood, workshop and garden must share one closed street that curves up out of sight in both directions.",
  strategy="Settlements planned as rotating rings: specialists earn gold and research, unrest falls, the largest cities are "
           "happier and cities on other land masses or in space cost less to run.",
  icon=("A great spoked wheel habitat with a tilted mirror",
        "A huge spoked ring habitat floating in black space, its rim lined with green and lit windows, a large flat mirror "
        "hanging above it at an angle and catching the sun. Silver, green and gold on black."))

# ============================================================================================================ DOCTRINE
# live: Drill and Volley 68 | Mission Command 91 | Deep Operations 100 | Networked Forces 135 | Space Control 144 |
#       Deterrence by Denial 161
C(key='CORPS_SYSTEM', option='HZ_DOCTRINE', optname='Doctrine', kind='ladder', name='Corps System',
  tech='TECH_MILITARY_SCIENCE', upkeep='LOW', anarchy=1,
  eff=[('iGreatGeneralRateModifier', 20), ('iExpInBorderModifier', 15), ('iWarWearinessModifier', -5),
       ('iNationalCaptureResistanceModifier', 15),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_GUN', 15), ('UNITCOMBAT_SIEGE', 15), ('UNITCOMBAT_MOUNTED', 10)]),
       ('BuildingProductionModifiers', [('BUILDING_HZ_DRILL_GROUND', 20), ('BUILDING_MILITARY_ACADEMY', 10)])],  # r14-rev-c: 20 -> 10
  flav=[('MILITARY', 5)],
  pedia="On 1 March 1800 Napoleon Bonaparte, then First Consul, ordered General Jean Moreau to divide his command into four "
        "corps, and gave a passing arrangement of the revolutionary armies a lasting form. In 1805 the army gathered at "
        "Boulogne to invade Britain marched east instead as the Grande Armee, in six corps led by marshals and senior "
        "generals. Each corps d'armee was a smaller army of combined arms with its own infantry, cavalry, artillery and "
        "services, able to act alone and defend itself until help came, while the corps marched within a day of one "
        "another. That autumn they closed around the Austrian army at Ulm, and on 2 December they won at Austerlitz. In "
        "1806 the corps crossed into Prussia in a battalion square, each ready to become vanguard, flank or rearguard, "
        "and Davout's Third Corps won the day at Auerstedt.",
  strategy="Self-contained corps of all arms: artillery is raised faster than under Drill and Volley, cities resist capture "
           "better, and drill grounds and military academies go up quickly.",
  icon=("A marshal's baton across a map of converging arrows",
        "A dark blue marshal's baton with small gold stars laid across a parchment campaign map marked with several "
        "parallel arrows converging on one point. Blue, gold and parchment on a dark red ground."))

C(key='FLEXIBLE_RESPONSE', option='HZ_DOCTRINE', optname='Doctrine', kind='ladder', name='Flexible Response',
  tech='TECH_GUIDED_WEAPONS', upkeep='LOW', anarchy=1, ai=1,  # r14-rev-c: 2 -> 1 (AI climb)
  eff=[('iGreatGeneralRateModifier', 25), ('iExpInBorderModifier', 20), ('iWarWearinessModifier', -12),
       ('iNationalCaptureResistanceModifier', 20),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_TRACKED', 15), ('UNITCOMBAT_WHEELED', 15), ('UNITCOMBAT_GUN', 15),
                                          ('UNITCOMBAT_SIEGE', 15)]),
       ('BuildingProductionModifiers', [('BUILDING_MILITARY_ACADEMY', 20), ('BUILDING_HZ_ARMY_GROUP_HQ', 20)])],
  flav=[('MILITARY', 7)],
  pedia="Under President Eisenhower the United States relied on massive retaliation: a serious Soviet attack might be "
        "answered with nuclear weapons. John F. Kennedy took office in 1961 doubting that threat, and cited to Congress "
        "General Maxwell Taylor's book The Uncertain Trumpet, which argued that it left the country no answer short of "
        "all-out war. With his Secretary of Defense Robert McNamara he adopted flexible response: the means to meet "
        "aggression at every level, conventional, tactical and strategic. NATO followed at the end of 1967 with its "
        "strategic concept MC 14/3, which foresaw three steps: direct defence with conventional forces, deliberate "
        "escalation if they were failing, and a general nuclear response only as the last. Soldiers who need not fear "
        "that every clash ends the world can hold their ground longer.",
  strategy="An answer for every level of threat: war weighs less on the people than under Deep Operations and cities "
           "resist capture better.",
  icon=("Three rising steps carrying a rifle, a tank and a missile",
        "Three steps rising from left to right, a rifle on the lowest, a tank on the middle and a slim upright missile on "
        "the highest, all simple dark silhouettes. Olive and steel on a cold grey ground."))

C(key='AIRLAND_BATTLE', option='HZ_DOCTRINE', optname='Doctrine', kind='ladder', name='AirLand Battle',
  tech='TECH_WAR_SIMULATIONS', upkeep='LOW', anarchy=1, ai=2,
  eff=[('iGreatGeneralRateModifier', 25), ('iExpInBorderModifier', 25), ('iWarWearinessModifier', -15),  # r14-rev-c: -14 -> -15
       ('iNationalCaptureResistanceModifier', 20),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_TRACKED', 15), ('UNITCOMBAT_HELICOPTER', 15), ('UNITCOMBAT_GUN', 15),
                                          ('UNITCOMBAT_SIEGE', 15)]),
       ('BuildingProductionModifiers', [('BUILDING_MILITARY_ACADEMY', 20), ('BUILDING_HZ_ARMY_GROUP_HQ', 18)])],  # r14-rev-c: 20 -> 18
  flav=[('MILITARY', 7)],
  pedia="In 1976 the United States Army adopted Active Defense, a doctrine for holding a Soviet attack in Central Europe. "
        "War games showed its weakness: the enemy's reserves, waiting in the rear, would arrive after the first battle, "
        "and the games concluded that you would lose every time. General Donn Starry, who took over the Army's Training "
        "and Doctrine Command in 1977, extended the battlefield in time as well as space: a brigade had perhaps twelve "
        "hours to act, a division twenty-four and a corps seventy-two. Studies showed that strikes deep in the enemy's "
        "rear could delay the second echelon and open windows of advantage. From 1982 AirLand Battle joined a "
        "manoeuvring defence on the ground with air forces attacking the forces feeding the front, and NATO adopted it in "
        "1984. Full Spectrum Operations replaced it in 2001.",
  strategy="Air and ground forces fight one battle in depth: units gain more experience defending your own lands, war "
           "weighs a little less on the people and helicopters are raised faster.",
  icon=("A helicopter and a tank beneath a strike jet",
        "A low-flying attack helicopter and a tank moving forward together across a flat plain, a strike jet passing "
        "above them, all heading for the horizon. Olive drab, sand and pale sky."))

C(key='MULTI_DOMAIN_OPERATIONS', option='HZ_DOCTRINE', optname='Doctrine', kind='ladder', name='Multi-Domain Operations',
  tech='TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', upkeep='LOW', anarchy=1, ai=2,
  eff=[('iGreatGeneralRateModifier', 32), ('iExpInBorderModifier', 32), ('iWarWearinessModifier', -17),
       ('CommerceModifiers', (0, 0, 0, 5)), ('iNationalCaptureResistanceModifier', 22),
       ('UnitCombatProductionModifiers', [('UNITCOMBAT_ORBITAL_AIRCRAFT', 15), ('UNITCOMBAT_ROBOT', 15), ('UNITCOMBAT_HITECH', 15),
                                          ('UNITCOMBAT_ASSAULT_MECH', 15)]),
       ('BuildingProductionModifiers', [('BUILDING_MILITARY_ACADEMY', 20), ('BUILDING_HZ_JOINT_OPERATIONS_CENTRE', 20)])],
  flav=[('MILITARY', 8), ('ESPIONAGE', 2)],
  pedia="Multi-Domain Operations is the United States Army's concept for war against great powers, written to answer the "
        "National Defense Strategy of 2018, which turned the country's attention from fighting violent extremists to "
        "confronting rival states. It asks commanders to combine the capabilities of every domain, land, sea, air, space "
        "and cyberspace, with the electromagnetic spectrum, to create advantages and exploit them, and to reach beyond "
        "the armed services to other means of national power. The Army raised multi-domain task forces to break "
        "anti-access and area-denial defences with electronic jamming, cyber attack and psychological operations. The "
        "Army's field manual on operations of October 2022 made the concept doctrine, and allies took it up under other "
        "names, such as Multi-Domain Integration in Britain. Commanders who think across every domain see further and "
        "strike where an enemy is blind.",
  strategy="Every domain from cyberspace to orbit joined in one campaign: great generals arise sooner, units learn more at "
           "home, espionage rises and war weighs less on the people than under Space Control.",
  icon=("A star ringed by six domain symbols",
        "A central five-pointed star ringed by six small symbols in a hexagon, a wave, a mountain, an aircraft, a "
        "satellite, a circuit trace and a radio wave. Cool cyan lines on a deep navy ground."))

# ============================================================================================================ LANGUAGE
# live: Plain Language 127 (53/53, MEDIUM) | Universal Translator 148 (61/61, EXTREME)
C(key='LANGUAGE_REVITALIZATION', option='LANGUAGE', optname='Language', kind='ladder', name='Language Revitalization',
  tech='TECH_HZ_LANGUAGE_MODELS', upkeep='EXTREME', anarchy=0,
  eff=[('iCivicHappiness', 1), ('CommerceModifiers', (56, 57, 8, 0))],
  conv=[('CivicAttitudeChanges', LANGUAGE_BLOCK)],
  flav=[('GOLD', 2), ('SCIENCE', 2), ('CULTURE', 2)],
  pedia="Until the Second World War most Maori spoke Maori as their first language. Schooling in English and the move to "
        "the cities, away from the grandparents who had passed the language on, broke the chain. In 1982 Maori leaders "
        "began the kohanga reo, the language nests, which immerse infants in Maori from birth to school age; the first "
        "opened at Wainuiomata that year and the movement spread across New Zealand. In Hawaii teaching in Hawaiian had "
        "been outlawed in 1896. A group of Hawaiian language teachers founded the Aha Punana Leo in 1983 and opened its "
        "first preschool at Kekaha on Kauai in 1984, at first against the law. Its first pupils finished high school in "
        "1999, and in 2002 the University of Hawaii at Hilo awarded a master's degree written entirely in Hawaiian. A "
        "language that lives again carries its people's knowledge into every school and trade.",
  strategy="A language brought back from the edge: gold and research rise above Plain Language and culture flourishes "
           "again, at the full cost of a living tongue.",
  icon=("A woven nest holding a glowing open book",
        "A bird's nest woven of grass and twigs holding a small open book whose pages glow softly, a fern frond curling "
        "beside it. Warm brown, gold light and fern green on a dark teal ground."))


def main():
    W.write(BATCH, os.path.dirname(HERE), CIVICS, title='Family, Urbanism, Doctrine, Language - ladder rungs')


if __name__ == '__main__':
    main()
