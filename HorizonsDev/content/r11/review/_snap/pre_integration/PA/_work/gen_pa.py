# -*- coding: ascii -*-
"""Generator for Horizons batch PA (round 11 "Grandeur"): World and National Wonders of Africa and the Near East
(ROUND11_GUIDE 5; PRIMER 4.2 / 4.3).

    python gen_pa.py

ONE table (ITEMS, T, A below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_PA_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_PA_CIV4GameText.xml
  art_PA.tsv                      (icon + splash per wonder)
  _work\\table_pa.md               (the table of what was made, for notes_PA.md)
Edit here and re-run; never hand-edit the generated files. notes_PA.md is written by hand.

Technology: every item names a LIVE technology (`tech`, column 25 or later). An item may also name a round-11 `must`
technology of TECH_DRAFT_R11.tsv as its true home (`home`); the home is used only once TECH_PLAN_R11.tsv carries it
as a round-11 row, else the live `tech` is used and a line `FALLBACK: home -> tech` is printed.

Cost (guide 4.2, read at every run): the house rule at the technology's cost_col (content\\r8\\cost_levels_r8.tsv,
rule_WW for World Wonders, rule_NW for National Wonders); cost_col from content\\r7\\cost_columns.tsv for live
technologies, from TECH_PLAN_R11.tsv for round-11 ones.

Value (PRIMER 4.3): every World Wonder is priced against the core median value per 1,000 hammers of its era
(content\\balance\\era_targets.tsv) with the model of tools\\wonder_rebalance.py (imported read-only); the run prints
the ratio and verify_pa.py refuses a World Wonder below it.
"""
import csv
import io
import json
import os
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r11  # noqa: E402  (read-only: plan / draft loader)
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order)

BATCH = 'PA'
EARTH = ['MAPCATEGORY_EARTH']
DESERT = ['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB']
HILLS = ['TERRAIN_HILL']
ISLAM = ('RELIGION_ISLAM', 'BUILDING_ISLAMIC_MOSQUE')
CHRIST = ('RELIGION_CHRISTIANITY', 'BUILDING_CHRISTIAN_TEMPLE')


# ------------------------------------------------------------------ tables read at run time
def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
COSTCOL = dict((r['type'], int(float(r['cost_col'])))
               for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')) if r.get('cost_col'))
for _r in read_tsv(os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')):
    if _r.get('cost_col') and _r.get('round') != '11':
        COSTCOL[_r['type']] = int(float(_r['cost_col']))
RULES = {}
for _r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if _r.get('rule_WW') and _r.get('rule_NW'):
        RULES[int(_r['cost_col'])] = {'WW': int(_r['rule_WW']), 'NW': int(_r['rule_NW'])}
TARGETS = dict((r['era'], float(r['core_median']))
               for r in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))
PLAN, PLAN_SRC = hz_r11.load_tech_plan()


def resolve(item):
    """(tech, live column, era, cost_col, note) of an item"""
    home = item.get('home')
    if home and PLAN_SRC == 'plan' and home in PLAN and PLAN[home].get('cost_col'):
        p = PLAN[home]
        return home, p['x'], hz_r11.era_type(p['era']), p['cost_col'], 'home'
    t = item['tech']
    info = REFS['techs'][t]
    note = ('FALLBACK: %s -> %s' % (home, t)) if home else ''
    return t, info['gx'], info['era'], COSTCOL[t], note


# ------------------------------------------------------------------ THE TABLE
# key (Type without BUILDING_), name, cls WW | NW, tech (live), home (optional round-11 draft tech), adv, flav,
# effects:  commerce (gold, research, culture, espionage)  yields (food, production, commerce)  ymod / cmod: percent
#           ints: plain integer tags  specs: specialist slots  gp: (unit, points)  props: PropertySource per turn
#           river / water: gates  terrain: PrereqOrTerrain list  religion: (religion, building needed in the city)
#           relonly: PrereqReligion only (no temple)  pop: one-time gate "more than N citizens"
#           bonusprod: BonusProductionModifiers  domprod / domxp: per domain  riverplot: river plot yields
#           power: bPower   effect: the one-line effect for the notes
ITEMS = [
    # ---------------------------------------------------------- Classical
    dict(key='HZ_PYRAMIDS_OF_MEROE', name='Pyramids of Meroe', cls='WW',
         tech='TECH_CLASSICAL_LIFESTYLE', home='TECH_HZ_MAUSOLEA', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_RELIGION', 3)], terrain=DESERT,
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2)], gp=('UNIT_ARTIST', 3),
         bonusprod=[('BONUS_STONE', 50)], props=[('PROPERTY_TOURISM', 6)],
         effect='royal necropolis of Kush: culture 8, +2 happy, Great Artist 3, tourism; desert vicinity'),
    dict(key='HZ_STELAE_OF_AKSUM', name='Stelae of Aksum', cls='WW',
         tech='TECH_GEOMETRY', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_GOLD', 5)],
         commerce=(4, 0, 5, 0), ints=[('iTradeRoutes', 1)], gp=('UNIT_MERCHANT', 2),
         bonusprod=[('BONUS_STONE', 50)], props=[('PROPERTY_TOURISM', 5)],
         effect='monuments of a trading kingdom: culture 5, gold 4, +1 trade route, Great Merchant 2, tourism'),
    dict(key='HZ_WATERWORKS_OF_SHUSHTAR', name='Waterworks of Shushtar', cls='WW',
         tech='TECH_WATERWHEELS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_GROWTH', 5)], river=True,
         yields=(2, 6, 0), ymod=(0, 10, 0), riverplot=(0, 1, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='dam, canals and mills: production 6 +10 percent, food 2, +1 production on river tiles; river'),
    # ---------------------------------------------------------- Medieval
    dict(key='HZ_UMAYYAD_MOSQUE', name='Umayyad Mosque', cls='WW',
         tech='TECH_MEDIEVAL_LIFESTYLE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 5)], religion=ISLAM,
         commerce=(0, 0, 6, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1)], gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_TOURISM', 6)],
         effect='great mosque of Damascus: culture 6, +2 happy (+1 with Islam as state religion), Great Prophet 2'),
    dict(key='HZ_LALIBELA_CHURCHES', name='Rock-Hewn Churches of Lalibela', cls='WW',
         tech='TECH_HZ_PILGRIMAGE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_CULTURE', 4)], religion=CHRIST, terrain=HILLS,
         commerce=(0, 0, 6, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1)], gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_TOURISM', 8)],
         effect='a New Jerusalem: culture 6, +2 happy, Great Prophet 2, pilgrims (tourism); Christianity, hills'),
    dict(key='HZ_HUSUNI_KUBWA', name='Husuni Kubwa', cls='WW',
         tech='TECH_HZ_LATEEN_SAIL', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 9)], water=True,
         commerce=(4, 0, 2, 0), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25)],
         specs=[('SPECIALIST_MERCHANT', 2)], gp=('UNIT_MERCHANT', 2),
         effect="Kilwa's palace and emporium: +1 trade route, +25 percent trade yield, gold 4, 2 Merchants; coast"),
    dict(key='HZ_WALLS_OF_BENIN', name='Walls of Benin', cls='WW',
         tech='TECH_ENGINEERING', adv='ADVISOR_MILITARY',
         flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_PRODUCTION', 3)],
         commerce=(0, 0, 2, 0), ints=[('iDefense', 50), ('iAllCityDefense', 15)], gp=('UNIT_GREAT_GENERAL', 2),
         effect='earthworks: +50 percent defence here, +15 percent in every city, Great General 2'),
    # ---------------------------------------------------------- Renaissance
    dict(key='HZ_SELIMIYE_MOSQUE', name='Selimiye Mosque', cls='WW',
         tech='TECH_RENAISSANCE_LIFESTYLE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)], religion=ISLAM,
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 1), ('iStateReligionHappiness', 1)],
         gp=('UNIT_GREAT_ENGINEER', 2), bonusprod=[('BONUS_MARBLE', 50)], props=[('PROPERTY_TOURISM', 8)],
         effect="Sinan's masterpiece: culture 8, +1 happy (+1 with Islam as state religion), Great Engineer 2"),
    dict(key='HZ_NAQSH_E_JAHAN', name='Naqsh-e Jahan Square', cls='WW',
         tech='TECH_MERCANTILISM', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 9), ('FLAVOR_CULTURE', 4)],
         # review r11-rev-w1: gold 6 -> 4 (value 1.72 x the Renaissance median, over the ~1.6 x ceiling)
         commerce=(4, 0, 3, 0), cmod=(10, 0, 0, 0), ints=[('iHappiness', 1)],
         specs=[('SPECIALIST_MERCHANT', 2)], gp=('UNIT_MERCHANT', 2), props=[('PROPERTY_TOURISM', 6)],
         effect='royal square and bazaar: gold 4 +10 percent, culture 3, +1 happy, 2 Merchants, Great Merchant 2'),
    dict(key='HZ_FASIL_GHEBBI', name='Royal Enclosure of Gondar', cls='WW',
         tech='TECH_DIVINE_RIGHT', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_GOLD', 4)], terrain=HILLS,
         commerce=(3, 0, 6, 0), ints=[('iHappiness', 1), ('iMaintenanceModifier', -10)],
         gp=('UNIT_GREAT_STATESMAN', 2), props=[('PROPERTY_TOURISM', 5)],
         effect="the emperors' enclosure: culture 6, gold 3, -10 percent maintenance, Great Statesman 2; hills"),
    # ---------------------------------------------------------- Industrial
    dict(key='HZ_MUHAMMAD_ALI_MOSQUE', name='Mosque of Muhammad Ali', cls='WW',
         tech='TECH_INDUSTRIAL_LIFESTYLE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 5)], religion=ISLAM,
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1)], gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_TOURISM', 8)],
         effect='the alabaster mosque: culture 8, +2 happy (+1 with Islam as state religion), Great Prophet 2'),
    dict(key='HZ_HEJAZ_RAILWAY', name='Hejaz Railway', cls='WW',
         tech='TECH_RAILROAD', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 7), ('FLAVOR_GOLD', 6)], relonly='RELIGION_ISLAM',
         # review r11-rev-w1: the empire-wide +1 trade route (iGlobalTradeRoutes) trimmed to local routes - no live
         # Industrial World Wonder gives a trade route in every city (DECISIONS_R11 10, PA)
         ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 50), ('iHappiness', 2)], gp=('UNIT_MERCHANT', 2),
         effect="the pilgrims' railway: +2 trade routes, +50 percent trade yield, +2 happy, Great Merchant 2; "
                "Islam in the city"),
    dict(key='HZ_ASWAN_LOW_DAM', name='Aswan Low Dam', cls='WW',
         tech='TECH_AGRICULTURAL_ENGINEERING', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9)], river=True,
         yields=(7, 0, 0), ymod=(15, 0, 0), ints=[('iHealth', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='flood stored for the dry season: food 7 +15 percent, +2 health, Great Engineer 2; river'),
    # ---------------------------------------------------------- Atomic
    dict(key='HZ_GREAT_MOSQUE_OF_TOUBA', name='Great Mosque of Touba', cls='WW',
         tech='TECH_ATOMIC_LIFESTYLE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_PRODUCTION', 3)], religion=ISLAM,
         commerce=(0, 0, 12, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1)], gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_TOURISM', 10)],
         effect='the pilgrimage mosque of the Mourides: culture 12, +2 happy, Great Prophet 2, pilgrims (tourism)'),
    dict(key='HZ_AKOSOMBO_DAM', name='Akosombo Dam', cls='WW',
         tech='TECH_ADVANCED_METALLURGY', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 10)], river=True, power=True,
         yields=(0, 12, 0), ymod=(0, 15, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='power for a smelter: the city has power, production 12 +15 percent, Great Engineer 2; river'),
    dict(key='HZ_BOSPHORUS_BRIDGE', name='Bosphorus Bridge', cls='WW',
         tech='TECH_HIGHWAY_SYSTEMS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 9)], water=True,
         commerce=(15, 0, 0, 0), cmod=(5, 0, 0, 0),
         ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25), ('iForeignTradeRouteModifier', 25),
               ('iHappiness', 1)], gp=('UNIT_MERCHANT', 2),
         effect='Europe to Asia: +1 trade route, +25 percent trade and foreign trade, gold 15 +5 percent; coast'),
    # ---------------------------------------------------------- Information
    dict(key='HZ_HASSAN_II_MOSQUE', name='Hassan II Mosque', cls='WW',
         tech='TECH_INFORMATION_LIFESTYLE', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 9), ('FLAVOR_CULTURE', 5)], religion=ISLAM, water=True,
         commerce=(0, 0, 15, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1)], gp=('UNIT_PROPHET', 3),
         props=[('PROPERTY_TOURISM', 15)],
         effect='the mosque over the sea: culture 15, +2 happy, Great Prophet 3, tourism; Islam, coast'),
    dict(key='HZ_BIBLIOTHECA_ALEXANDRINA', name='Bibliotheca Alexandrina', cls='WW',
         tech='TECH_DIGITIZATION', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 6)],
         commerce=(0, 20, 15, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 15), ('PROPERTY_TOURISM', 8)],
         effect='the new library of Alexandria: research 20 +10 percent, culture 15, 2 Scientists, education'),
    dict(key='HZ_NOOR_OUARZAZATE', name='Noor Ouarzazate', cls='WW',
         tech='TECH_HZ_GRID_STORAGE', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 9), ('FLAVOR_GROWTH', 3)], terrain=DESERT, power=True,
         yields=(0, 20, 0), ymod=(0, 10, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         props=[('PROPERTY_AIR_POLLUTION', -20)],
         effect='sun stored in salt: the city has power, production 20 +10 percent, cleaner air; desert vicinity'),
    dict(key='HZ_GREAT_MAN_MADE_RIVER', name='Great Man-Made River', cls='WW',
         tech='TECH_HZ_PRECISION_AGRICULTURE', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 10)], terrain=DESERT,
         yields=(10, 0, 0), ymod=(10, 0, 0), ints=[('iHealth', 3)], gp=('UNIT_GREAT_ENGINEER', 2),
         props=[('PROPERTY_DISEASE', -10)],
         effect='desert water piped to the coast: food 10 +10 percent, +3 health, less disease; desert vicinity'),
    # ---------------------------------------------------------- National Wonders
    dict(key='HZ_NIZAMIYYA', name='The Nizamiyya', cls='NW',
         tech='TECH_CIVIL_SERVICE', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_RELIGION', 3)],
         commerce=(0, 4, 2, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)],
         gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 10)],
         effect='endowed colleges: research 4 +10 percent, culture 2, 1 Scientist, Great Scientist 2, education'),
    dict(key='HZ_BENIN_BRONZE_CASTERS', name='Guild of Benin Bronze Casters', cls='NW',
         tech='TECH_GUILDS', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 8)],
         commerce=(0, 0, 5, 0), cmod=(0, 0, 10, 0), specs=[('SPECIALIST_ARTIST', 1)], gp=('UNIT_ARTIST', 2),
         bonusprod=[('BONUS_COPPER_ORE', 50)],
         effect='the royal casters: culture 5 +10 percent, 1 Artist, Great Artist 2'),
    dict(key='HZ_TERSANE_I_AMIRE', name='Tersane-i Amire', cls='NW',
         tech='TECH_NAVAL_CANNON', home='TECH_HZ_ARSENAL_PRODUCTION', adv='ADVISOR_MILITARY',
         flav=[('FLAVOR_MILITARY', 7), ('FLAVOR_PRODUCTION', 5)], water=True,
         yields=(0, 3, 0), domprod=[('DOMAIN_SEA', 25)], domxp=[('DOMAIN_SEA', 3)],
         gp=('UNIT_GREAT_ADMIRAL', 1),
         effect='the Imperial Arsenal: ships +25 percent production and +3 experience, production 3; coast'),
    dict(key='HZ_DAR_AL_FUNUN', name='Dar al-Funun', cls='NW',
         tech='TECH_HZ_RESEARCH_UNIVERSITIES', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_MILITARY', 2)],
         commerce=(0, 6, 0, 0), cmod=(0, 10, 0, 0),
         specs=[('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_ENGINEER', 1)], gp=('UNIT_SCIENTIST', 2),
         props=[('PROPERTY_EDUCATION', 10)],
         effect="Iran's first polytechnic: research 6 +10 percent, 1 Scientist 1 Engineer, education"),
]

# ------------------------------------------------------------------ texts: (pedia, strategy)
T = {}
T['HZ_PYRAMIDS_OF_MEROE'] = (
    "From the third century BC the kings and queens of Kush were buried at Meroe, their capital on the east bank of "
    "the Nile in what is now Sudan, and the custom lasted until the kingdom faded in the fourth century AD. Their "
    "tombs were pyramids of sandstone, smaller and much steeper than those of Egypt, each with a little offering "
    "chapel at its foot carved with scenes of the ruler before the gods. Several of the rulers laid there were "
    "ruling queens, the kandakes. The royal cemeteries hold dozens of pyramids among hundreds of other graves. In "
    "1834 the Italian treasure hunter Giuseppe Ferlini pulled down the pyramid of Queen Amanishakheto and several "
    "others in search of gold, which is why so many stand without their tops. The Island of Meroe became a World "
    "Heritage Site in 2011.",
    "A royal necropolis of the desert: culture, happiness, Great Artist points and visitors. The city must have "
    "desert or scrub nearby.")
T['HZ_STELAE_OF_AKSUM'] = (
    "Aksum, in the highlands of northern Ethiopia, was the seat of a kingdom that traded through the Red Sea port "
    "of Adulis with Rome, Arabia and India, and from the late third century AD it struck its own coins of gold, "
    "silver and bronze. Its rulers raised giant stelae, each a single block of granite, over the royal tombs, carved "
    "to look like towers of many storeys with false doors and windows. The largest, more than thirty metres long, "
    "lies broken on the ground. Another, about 24 metres high, was taken to Rome by Italian troops in 1937; Italy "
    "agreed to return it in 2005, and it was raised again at Aksum and unveiled on 4 September 2008. King Ezana, "
    "who ruled in the fourth century, made Christianity the faith of his court, and his inscriptions still stand in "
    "the town.",
    "The monuments of a trading kingdom: culture, gold, an extra trade route, Great Merchant points and visitors. "
    "Stone speeds its construction.")
T['HZ_WATERWORKS_OF_SHUSHTAR'] = (
    "At Shushtar in Khuzestan, in south-western Iran, the river Karun was divided and raised so that one city could "
    "drink, grind its grain and water its fields. The key work is the Band-e Kaisar, Caesar's Dam, a weir and bridge "
    "of stone about 500 metres long; Persian tradition names it after the Roman emperor Valerian, whom the Sasanian "
    "king Shapur I took prisoner in AD 260, and says that Roman captives built it. The Gargar canal carried water "
    "past a cliff where its fall drove a whole row of mills, and tunnels led water into the houses of the town. The "
    "system served Shushtar for more than a thousand years and became a World Heritage Site in 2009 as the "
    "Shushtar Historical Hydraulic System.",
    "Dams, canals and mills: production, food, Great Engineer points and more production from the city's river "
    "tiles. The city must stand on a river.")
T['HZ_UMAYYAD_MOSQUE'] = (
    "Soon after he came to the throne in 705, the Umayyad caliph al-Walid I began a great mosque in Damascus, his "
    "capital, on a site that had held a Roman temple of Jupiter and then a Christian cathedral; a shrine inside the "
    "prayer hall is still honoured as the resting place of the head of John the Baptist, revered in Islam as the "
    "prophet Yahya. The work was finished within ten years. Craftsmen covered the walls of the courtyard with glass "
    "mosaics on a ground of gold, showing trees, landscapes and buildings without any human figure, and much of "
    "that decoration survives. With its "
    "three minarets, its wide courtyard and its long prayer hall, the mosque became a model for later mosques "
    "across the Islamic world, and it is one of the oldest great mosques still in daily use.",
    "A great mosque of the early caliphs: culture, happiness, Great Prophet points and visitors, and more happiness "
    "where Islam is the state religion. Needs Islam and a Mosque in the city.")
T['HZ_LALIBELA_CHURCHES'] = (
    "Eleven churches at Lalibela, in the highlands of northern Ethiopia, were not built but carved downward out of "
    "the living rock: their makers cut deep trenches around great blocks of stone and then hollowed out naves, "
    "pillars and windows. Ethiopian tradition gives them to King Lalibela of the Zagwe dynasty, who reigned around "
    "the end of the twelfth century and the start of the thirteenth, and tells that he wished to make a new "
    "Jerusalem; a stream in the town is called the Jordan. The best known, Bete Giyorgis, the church of Saint "
    "George, stands in a pit of its own in the shape of a cross. Priests of the Ethiopian Orthodox Tewahedo Church "
    "still serve the churches, and many thousands of pilgrims come for Genna, the Ethiopian Christmas. They became a "
    "World Heritage Site in 1978.",
    "A place of pilgrimage: culture, happiness, Great Prophet points and many visitors. Needs Christianity and a "
    "Christian Temple in the city, and hills nearby.")
T['HZ_HUSUNI_KUBWA'] = (
    "On a cliff above the sea at Kilwa Kisiwani, an island town off the coast of what is now Tanzania, Sultan "
    "al-Hasan ibn Sulaiman built in the early fourteenth century the largest building of the Swahili coast: a palace "
    "of coral stone with a sunken court for audiences, an octagonal bathing pool and a great walled courtyard that "
    "was probably a store and market for goods that came by sea. Kilwa grew rich on the gold that came up the coast "
    "from Sofala, from the lands of Great Zimbabwe, and traded it to Arabia, Persia and India; it struck its own "
    "coins. The traveller Ibn Battuta visited in 1331 and called Kilwa one of the most beautiful and "
    "well-constructed towns in the world. The palace seems never to have been finished; Neville Chittick excavated "
    "its ruins in the 1960s.",
    "A trading palace of the Indian Ocean: an extra and richer trade route, gold, culture, Merchant slots and Great "
    "Merchant points. The city must be on the coast.")
T['HZ_WALLS_OF_BENIN'] = (
    "The Edo kingdom of Benin, in the forest of what is now southern Nigeria, was enclosed by earthworks: deep "
    "ditches with the dug earth thrown up as banks beside them. An inner ring of ditch and rampart surrounded the "
    "royal city, and beyond it a web of further walls marked off the lands of villages and communities, raised over "
    "many centuries, from about AD 800 to the fifteenth century. Added together they ran for thousands of "
    "kilometres, and in 1974 the Guinness Book of Records ranked the walls of Benin City second only to the Great "
    "Wall of China in length among works made by people. Much of the inner wall was destroyed after British forces "
    "captured Benin City in 1897, and more has since been lost to new building.",
    "Ditches and ramparts for the whole realm: strong defences in this city, better defences in every city and "
    "Great General points.")
T['HZ_SELIMIYE_MOSQUE'] = (
    "The Selimiye Mosque in Edirne, the old Ottoman capital in Thrace, was built from 1568 to 1575 for Sultan Selim "
    "II by the court architect Mimar Sinan, already an old man with a lifetime of buildings behind him. Its dome, "
    "about 31 metres across, rests on eight great piers, so that the whole prayer hall opens beneath it as one "
    "space, and four slender minarets about 70 metres tall stand at its corners. Of all the works of Sinan, the "
    "Selimiye is counted as his masterpiece, while the Suleymaniye in Istanbul is his most famous. With its schools "
    "and its covered market the mosque became a World Heritage Site in 2011.",
    "The masterpiece of an imperial architect: culture, happiness, Great Engineer points and visitors, more "
    "happiness where Islam is the state religion. Needs Islam and a Mosque in the city; marble speeds it.")
T['HZ_NAQSH_E_JAHAN'] = (
    "In 1598 Shah Abbas I of the Safavid dynasty made Isfahan his capital and laid out at its heart a vast open "
    "square, more than 500 metres long and about 160 metres wide, the Naqsh-e Jahan, the Image of the World. Around it rose "
    "the great Shah Mosque on the south side, the domed Sheikh Lotfollah Mosque on the east, the palace gate of Ali "
    "Qapu on the west, from whose high porch the shah watched polo and parades, and on the north the gateway of the "
    "royal bazaar, where merchants from India to Europe traded silk, carpets and spices. Arcades of shops lined "
    "the whole square. Its splendour gave rise to the Persian saying that Isfahan is half the world. The square "
    "became a World Heritage Site in 1979.",
    "A royal square and its bazaar: gold and a gold bonus, culture, happiness, Merchant slots, Great Merchant points "
    "and visitors. Build it in a rich trading city.")
T['HZ_FASIL_GHEBBI'] = (
    "In the seventeenth century the Ethiopian emperor Fasilides, called Fasil, made Gondar, north of Lake Tana, his "
    "permanent capital, after generations in which the court had moved from camp to camp. He built a castle of stone with round corner "
    "towers, and his successors added palaces, a library, a chancellery, banqueting halls, churches and baths. The "
    "whole royal enclosure, the Fasil Ghebbi, is surrounded by a wall about 900 metres long pierced by twelve gates. "
    "For generations Gondar remained the home of the Ethiopian emperors and the centre of their court. Fasil Ghebbi "
    "became a World Heritage Site in 1979.",
    "The fixed seat of a court: culture, gold, happiness, lower maintenance, Great Statesman points and visitors. "
    "The city must have hills nearby.")
T['HZ_MUHAMMAD_ALI_MOSQUE'] = (
    "Muhammad Ali Pasha, the Ottoman governor who made himself master of Egypt from 1805 and built its first modern "
    "army, schools and factories, raised a new great mosque on the summit of the Citadel of Cairo. Work began around "
    "1830, and the building was finished only after his death. Its builders "
    "gave Cairo a mosque in the style of the Ottoman imperial mosques of Istanbul, a great central dome among half-domes with "
    "two pencil-thin minarets, its walls cased in alabaster, so that it is often called the Alabaster Mosque. In the "
    "courtyard stands a clock tower, the gift of King Louis-Philippe of France in the 1840s. Muhammad Ali, who died in "
    "1849, is buried inside, and his mosque still crowns the skyline of Cairo.",
    "The landmark of a modernising ruler: culture, happiness, Great Prophet points and visitors, more happiness where "
    "Islam is the state religion. Needs Islam and a Mosque in the city.")
T['HZ_HEJAZ_RAILWAY'] = (
    "In 1900 the Ottoman sultan Abdulhamid II, as caliph, called on Muslims everywhere to help pay for a railway from "
    "Damascus to the holy cities of the Hejaz; he gave a large sum himself, and gifts came from Muslims "
    "of many lands. The line was built across the desert in eight years and reached Medina in 1908, some 1,300 "
    "kilometres from Damascus. The journey of the pilgrims, which had taken about forty days by camel "
    "caravan, now took a few days. The railway never reached Mecca. During the First World War, Arab forces in revolt "
    "against the Ottomans, with British officers among them T. E. Lawrence, blew up its tracks and ambushed its trains "
    "again and again.",
    "The pilgrims' railway: two extra and richer trade routes, happiness and Great Merchant points. Needs Islam in "
    "the city.")
T['HZ_ASWAN_LOW_DAM'] = (
    "Each year the Nile flooded and then fell, and Egypt's farmers could grow summer crops only where water could "
    "be lifted onto the fields. To store part of the flood, British engineers in Egypt built a dam of granite masonry "
    "across the river at Aswan from 1898 to 1902, designed by Sir William Willcocks, and it was opened on 10 December "
    "1902. Rows of sluice gates let the silt-laden flood pass and were closed as it ebbed, holding back a lake for "
    "the dry season. The dam was raised twice, in 1907 to 1912 and in 1929 to 1933, and is about 1,950 metres long; "
    "its lake drowned the temples of Philae for much of each year. It was one of the largest dams in the world in its "
    "day, and it still stands a few kilometres below the High Dam.",
    "The flood stored for the dry season: food and a food bonus, health and Great Engineer points. The city must "
    "stand on a river.")
T['HZ_GREAT_MOSQUE_OF_TOUBA'] = (
    "Touba, in the interior of Senegal, was founded in 1887 by Sheikh Ahmadou Bamba, a Sufi scholar and founder of "
    "the Mouride brotherhood, which teaches that honest work is a form of devotion. The French colonial authorities, "
    "wary of his following, exiled him to Gabon in 1895 and later to Mauritania; he preached patience and "
    "nonviolence, and he died in 1927. His followers built the Great Mosque of Touba over his tomb: work began in the "
    "early 1930s, paused during the Second World War, and the mosque was inaugurated in June 1963. Its central "
    "minaret, named Lamp Fall after Bamba's disciple Sheikh Ibrahima Fall, rises about 87 metres. Every year the "
    "Grand Magal, which remembers the day of Bamba's exile, brings millions of pilgrims to the city.",
    "A great mosque of pilgrimage: culture, happiness, Great Prophet points and many visitors, more happiness where "
    "Islam is the state religion. Needs Islam and a Mosque in the city.")
T['HZ_AKOSOMBO_DAM'] = (
    "Ghana became independent in 1957, and its first president, Kwame Nkrumah, made the Volta River Project the "
    "heart of his plans: a dam to power an aluminium smelter, new towns, a harbour at Tema and an electricity grid "
    "for the whole country. The Akosombo Dam was built between 1961 and 1965 by an Italian consortium, a rock-fill "
    "dam across a gorge of the Volta with a great power station at its foot; "
    "the smelter at Tema took a large share of its power. Behind the dam rose Lake Volta, about 8,500 square kilometres, "
    "the largest artificial lake in the world by surface area. About 80,000 people had to leave the flooded "
    "valley for new towns built for them, a cost that is still debated.",
    "Power for industry: the city has power, with production and a production bonus and Great Engineer points. "
    "The city must stand on a river.")
T['HZ_BOSPHORUS_BRIDGE'] = (
    "The Bosphorus, the narrow strait at Istanbul, divides Europe from Asia, and for centuries people crossed it only "
    "by boat. On 30 October 1973, a day after the fiftieth anniversary of the Turkish Republic, the first bridge "
    "across the strait was opened: a suspension bridge with a main span of 1,074 metres, its deck hung from steel "
    "cables between two towers, designed by the British engineers Gilbert Roberts and William Brown. It carried a "
    "motorway that joined the two halves of the city, which until then had depended on ferries for every car and "
    "lorry. At its opening it had the fourth-longest span in the world and the longest outside the United States. "
    "Since 2016 it has been named the 15 July Martyrs Bridge.",
    "A bridge between continents: an extra and richer trade route, more from foreign trade, gold and a gold bonus, "
    "happiness and Great Merchant points. The city must be on the coast.")
T['HZ_HASSAN_II_MOSQUE'] = (
    "The Hassan II Mosque in Casablanca was built from 1986 to 1993 for King Hassan II of Morocco, to designs by the "
    "French architect Michel Pinseau, and paid for in large part by a public subscription. Part of it stands on a "
    "platform over the Atlantic, so that the faithful pray above the sea; the site is said to recall the verse of "
    "the Quran that the throne of God was upon the water. Moroccan craftsmen shaped its marble, cedar wood, carved plaster and "
    "tilework by hand. The prayer hall holds about 25,000 people and its courtyards tens of thousands more, and part "
    "of its roof can slide open to the sky. Its minaret, about 210 metres high, is among the tallest in the "
    "world, and at night a laser at its top points the way to Mecca.",
    "A great mosque by the ocean: much culture, happiness, Great Prophet points and many visitors, more happiness "
    "where Islam is the state religion. Needs Islam, a Mosque and the coast.")
T['HZ_BIBLIOTHECA_ALEXANDRINA'] = (
    "The great library of the Ptolemies at Alexandria vanished in antiquity. In 1974 Alexandria University proposed "
    "to found a new one; the plan was taken up with the support of UNESCO, an international competition chose its "
    "design, and the Bibliotheca Alexandrina was built on the eastern harbour from 1995 and inaugurated on 16 October "
    "2002. Its main reading room lies under a round roof about 160 metres across, tilted towards the sea, and steps "
    "down in terraces with shelves for eight million books. The curved outer wall of grey Aswan granite is carved "
    "with letters and signs from scripts of the whole world. Besides the library it holds museums, a planetarium, "
    "manuscript collections and a copy of a great archive of the early World Wide Web.",
    "A library for the whole world: research and a research bonus, culture, Scientist slots, Great Scientist points, "
    "education and visitors.")
T['HZ_NOOR_OUARZAZATE'] = (
    "Near Ouarzazate, on the edge of the Sahara in southern Morocco, the Noor solar complex was built in four stages, "
    "the last finished in 2018, on some 3,000 hectares of stony desert. Noor I, opened in 2016, is a field of curved mirrors "
    "that focus sunlight on pipes of hot oil, and Noor II follows the same design; Noor III is a tower about 250 "
    "metres high on which thousands of flat mirrors focus the sun; Noor IV is a field of solar panels. The first "
    "three store their heat in tanks of molten salt, so that they can go on making electricity for hours after "
    "sunset. With more than 500 megawatts it became one of the largest solar power stations in the world, built so that "
    "Morocco would depend less on imported oil and coal.",
    "Sunlight kept for the night: the city has power, with production, a production bonus, cleaner air and Great "
    "Engineer points. The city must have desert or scrub nearby.")
T['HZ_GREAT_MAN_MADE_RIVER'] = (
    "In 1953 prospectors drilling for oil in the Libyan desert found water instead: the Nubian Sandstone Aquifer, "
    "water that had soaked into the rock thousands of years ago, when the Sahara was green. Libya decided to bring it "
    "to the coast, where most Libyans live. Work began in 1984; the first phase, carrying water from the well fields "
    "of Sarir and Tazirbu to Benghazi and Sirte, was celebrated at Benghazi in 1991, and later phases brought water "
    "to Tripoli. Buried pipes of prestressed concrete, taller than a person, run for thousands of kilometres, fed by "
    "wells sunk deep into the desert. The water serves cities and irrigated farms, but it is not "
    "renewed: like oil, it will one day run out.",
    "Water for a dry land: food and a food bonus, health, less disease and Great Engineer points. The city must "
    "have desert or scrub nearby.")
T['HZ_NIZAMIYYA'] = (
    "Nizam al-Mulk, Order of the Realm, was the title of Abu Ali Hasan of Tus (1018-1092), vizier to the Seljuq "
    "sultans Alp Arslan and Malik-Shah for nearly thirty years. Among his foundations were madrasas in the great "
    "cities of the empire, Baghdad, Nishapur, Isfahan, Balkh, Herat, Mosul, Amol and others, all called the "
    "Nizamiyya after him. The Nizamiyya of Baghdad was founded in 1065 and opened in 1067; endowed with lands and "
    "shops, it paid its professors and gave its students lodging and a stipend, and it trained the judges, scholars "
    "and officials of the realm. In 1091 Nizam al-Mulk appointed the young al-Ghazali to teach there. The vizier was "
    "murdered in 1092, but his schools set the pattern of the endowed college across the Islamic world.",
    "A network of endowed colleges: research and a research bonus, culture, a Scientist slot, Great Scientist points "
    "and education.")
T['HZ_BENIN_BRONZE_CASTERS'] = (
    "In the kingdom of Benin, in what is now southern Nigeria, the casting of brass and bronze belonged to a guild, "
    "the Igun Eronmwon, whose families lived in their own quarter within the royal precinct of Benin City and worked "
    "for the Oba, the king. Using the lost-wax method they made heads of royal ancestors for the palace altars, "
    "figures, bells and ornaments and, from about the sixteenth century, hundreds of plaques that covered the "
    "wooden pillars of the palace with scenes of the court. When British forces captured Benin City in 1897 they "
    "carried off thousands of these works, which were sold to museums and collectors around the world; some have "
    "been returned since 2022. The guild survives, and its hereditary families still cast on Igun Street.",
    "The king's own casters: culture and a culture bonus, an Artist slot and Great Artist points. Copper speeds "
    "it.")
T['HZ_TERSANE_I_AMIRE'] = (
    "The Tersane-i Amire, the Imperial Arsenal, lay along the northern shore of the Golden Horn in Istanbul. Founded "
    "soon after the Ottoman conquest of the city in 1453, it was greatly enlarged under Sultan Selim I in the early "
    "sixteenth century, with long rows of covered slipways where about a hundred ships could be under construction "
    "at once, and workshops for ropes, sails, oars, anchors and guns. Its galleys carried Ottoman power across the "
    "eastern Mediterranean. After the Holy League destroyed almost the whole Ottoman fleet at Lepanto on 7 October "
    "1571, the arsenal and the yards around it built a new fleet over the following winter, and in 1572 more than "
    "150 new galleys put to sea. The yards remained a naval shipyard into the twentieth century.",
    "A state arsenal: ships are built faster and start with more experience, and the city gains production and "
    "Great Admiral points. The city must be on the coast.")
T['HZ_DAR_AL_FUNUN'] = (
    "Mirza Taqi Khan Farahani, called Amir Kabir, chief minister of the young Qajar shah Naser al-Din from 1848, "
    "wanted Iran to learn the sciences that had made Europe strong. In 1851 he founded in Tehran the Dar al-Funun, "
    "the House of Sciences, the first modern institution of higher learning in the country, and sent to Vienna for "
    "teachers; the first seven were Austrians. Its pupils studied infantry, cavalry and artillery, engineering, "
    "medicine and pharmacy and mineralogy, with translators turning the lessons into Persian, and its graduates "
    "became the officers, physicians and engineers of the following decades. The school opened at the end of "
    "December 1851, when Amir Kabir had already fallen from power; he was put to death in January 1852. Its building "
    "still stands in Tehran.",
    "A polytechnic on the European model: research and a research bonus, Scientist and Engineer slots, Great "
    "Scientist points and education.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_PYRAMIDS_OF_MEROE'] = (
    "A cluster of small, very steep dark sandstone pyramids with tiny temple porches, on golden sand.",
    "Dozens of small steep-sided pyramids of reddish-brown sandstone in rows on low dunes at sunset, several with "
    "their tops missing, each fronted by a small pylon-shaped chapel; acacia trees and the green line of the Nile in "
    "the distance.",
    "Ochre, rust red and dusty gold under a pale sky; quiet, ancient.")
A['HZ_STELAE_OF_AKSUM'] = (
    "A tall slender granite stele carved like a many-storeyed tower with small false windows, a rounded top.",
    "A field of tall granite stelae on a green highland plateau, the tallest carved with rows of false windows and "
    "a door at its foot like a tower; one enormous stele lies broken on the ground; a few figures in white shawls "
    "walk among them; hills behind.",
    "Grey granite, highland green and white cloth under a blue sky; dignified.")
A['HZ_WATERWORKS_OF_SHUSHTAR'] = (
    "A stone weir with arches across a river and a waterfall pouring past small mill houses on a cliff.",
    "A sandstone cliff with water spilling through channels and arches in white cascades beside small domed mill "
    "houses; above, a long low stone weir-bridge spans a broad brown river; palm trees and a mud-brick town on top.",
    "Sandstone buff, white water and palm green; busy, practical.")
A['HZ_UMAYYAD_MOSQUE'] = (
    "A courtyard facade with arches covered in gold-ground mosaic of trees and a square minaret beside it.",
    "The vast marble-paved courtyard of an early great mosque, its arcades and facade glittering with green and gold "
    "mosaics of rivers, trees and palaces; a small domed treasury on columns in the courtyard; square stone minarets "
    "against an evening sky; worshippers crossing the court.",
    "Gold, deep green and white marble; serene, radiant.")
A['HZ_LALIBELA_CHURCHES'] = (
    "A cross-shaped church roof carved into reddish rock, seen from above at the bottom of a deep square pit.",
    "Looking down into a deep pit cut in red volcanic rock where a church shaped as a cross rises from the floor, its "
    "roof level with the ground, carved with nested crosses; pilgrims in white shawls descend a trench path; priests "
    "with umbrellas and processional crosses.",
    "Rose red rock, white cloth and soft gold light; devout, awe.")
A['HZ_HUSUNI_KUBWA'] = (
    "A palace of pale coral stone on a cliff above a turquoise sea, an octagonal pool in its court.",
    "A great palace of pale grey coral stone on a cliff above a turquoise bay, with courtyards, arches and an "
    "octagonal stepped pool; lateen-sailed dhows at anchor below, porters carrying bundles of ivory and cloth up the "
    "path; a domed mosque in the town beyond.",
    "Coral grey, turquoise and warm sand; prosperous, airy.")
A['HZ_WALLS_OF_BENIN'] = (
    "A deep ditch and a high bank of red earth curving away through green forest.",
    "A tremendous ditch cut into red laterite earth with a steep high rampart beside it, curving away into tropical "
    "forest; warriors with shields stand on the bank; a gateway with a guard house; the roofs of a large city behind "
    "the wall.",
    "Red earth, deep forest green and grey sky; massive, protective.")
A['HZ_SELIMIYE_MOSQUE'] = (
    "A single great dome with four very slender, pencil-thin minarets at its corners.",
    "A great Ottoman mosque on a hill above a town: one vast lead-covered dome supported by buttresses, four "
    "extremely slender fluted minarets at the corners, a courtyard with arcades and a fountain; dusk sky with the "
    "first lamps lit.",
    "Pale stone, lead grey and rose dusk; harmonious, majestic.")
A['HZ_NAQSH_E_JAHAN'] = (
    "A long rectangular square framed by two storeys of arches with a turquoise dome at one end.",
    "A vast rectangular square with a long pool and gardens, lined on all sides by two storeys of arched shops; a "
    "great turquoise-tiled dome and portal at the far end, a cream-domed mosque to one side and a tall palace porch "
    "with columns opposite; polo riders and merchants in the square.",
    "Turquoise, cobalt, sand and gold; splendid, lively.")
A['HZ_FASIL_GHEBBI'] = (
    "A stone castle with round domed corner towers behind a battlemented wall.",
    "A walled royal enclosure on a green highland hill: a brown stone castle with round domed corner towers and "
    "arched balconies, other castles and halls behind, a long wall with gates; courtiers in white with umbrellas; "
    "lake and mountains in the distance.",
    "Brown stone, highland green and white; regal, sturdy.")
A['HZ_MUHAMMAD_ALI_MOSQUE'] = (
    "A large silver-grey dome among half-domes with two very slender minarets, on a fortress hill.",
    "An Ottoman-style mosque of pale alabaster crowning a fortress on a hill above a great city: a big central dome "
    "cascading into half-domes, two needle-thin minarets; a courtyard with a small ornate clock tower; minarets of "
    "the city below in a warm haze.",
    "Alabaster white, silver grey and golden haze; stately.")
A['HZ_HEJAZ_RAILWAY'] = (
    "A small steam locomotive on a single track across empty desert, a stone station with arches.",
    "An early twentieth-century steam train crossing a desert of black rock and sand, carriages crowded with "
    "pilgrims in white; a small basalt station with arched windows beside the line; camels resting nearby; distant "
    "mountains.",
    "Sand gold, basalt black, white robes and blue sky; journey, devotion.")
A['HZ_ASWAN_LOW_DAM'] = (
    "A long low granite dam with many arched sluice openings across a river.",
    "A very long, low dam of pink granite blocks with a row of many arched sluice gates releasing brown flood water "
    "across a wide river among rocky islands; feluccas with white sails below; a small island temple half in the "
    "water upstream.",
    "Pink granite, brown water and palm green; solid, useful.")
A['HZ_GREAT_MOSQUE_OF_TOUBA'] = (
    "A tall slender minaret beside green domes, in a sandy town.",
    "A great pale mosque with green domes and several minarets, the central one very tall and slender, rising over a "
    "flat sandy town; vast crowds of pilgrims in bright robes around it; a hot hazy sky.",
    "Cream stone, green domes, bright robes and sand; joyous, devout.")
A['HZ_AKOSOMBO_DAM'] = (
    "A rock-fill dam in a green gorge with a power station and high-voltage pylons.",
    "A great rock-fill dam closing a forested river gorge, a vast lake behind it stretching to the horizon; a power "
    "station at its foot with water rushing from the turbines; transmission pylons marching away over the hills.",
    "Rock grey, forest green and lake blue; powerful, hopeful.")
A['HZ_BOSPHORUS_BRIDGE'] = (
    "A long suspension bridge with two tall towers over a strait, a mosque silhouette on the shore.",
    "A long white suspension bridge with two tall towers spanning a busy strait at sunset; ferries and ships below; "
    "domes and minarets of an old city on one shore, wooded hills and waterside houses on the other.",
    "Steel white, sunset orange and sea blue; connection.")
A['HZ_HASSAN_II_MOSQUE'] = (
    "A very tall square minaret with green tile panels beside a mosque standing over ocean waves.",
    "A huge mosque of pale stone and green-tiled roofs standing partly over the Atlantic on a platform, waves "
    "breaking against its sea wall; a square minaret of enormous height decorated with green and gold tilework; a "
    "thin green laser beam from its top into the dusk.",
    "Ivory stone, emerald tiles, ocean blue and dusk; grand.")
A['HZ_BIBLIOTHECA_ALEXANDRINA'] = (
    "A huge tilted disc-shaped roof with a grey granite wall carved with letters of many scripts.",
    "A modern library on a seafront: a vast round roof of glass and aluminium panels tilted towards the sea like a "
    "rising sun disc, a curved grey granite wall carved with letters and signs from many scripts; a terraced reading "
    "hall seen inside; the Mediterranean beyond.",
    "Granite grey, sea blue and warm daylight; learned, modern.")
A['HZ_NOOR_OUARZAZATE'] = (
    "A tall slender solar tower glowing white at its top, surrounded by rings of mirrors in the desert.",
    "A desert plain at the foot of brown mountains covered by rows of curved trough mirrors and a vast circle of flat "
    "mirrors around a tall tower whose top glows white-hot; storage tanks beside it; a kasbah of mud brick in the "
    "foreground.",
    "Desert ochre, mirror silver and white glow; bright, clean.")
A['HZ_GREAT_MAN_MADE_RIVER'] = (
    "A giant concrete water pipe, big enough to walk through, laid across desert sand.",
    "Enormous concrete pipe sections, each taller than a person, lying in a trench across an empty desert towards "
    "the horizon; a large reservoir and green circular irrigated fields in the distance; heavy transport vehicles.",
    "Sand gold, concrete grey and vivid green circles; vast, ambitious.")
A['HZ_NIZAMIYYA'] = (
    "An arched courtyard college with a great iwan and students sitting with books.",
    "The courtyard of a medieval college with tall arched iwans on four sides, students in turbans seated in "
    "circles around teachers with books, a pool in the middle; brick and turquoise tile decoration; a city skyline "
    "beyond.",
    "Brick buff, turquoise and shade blue; studious.")
A['HZ_BENIN_BRONZE_CASTERS'] = (
    "A bronze commemorative head with a tall beaded collar and crown, glowing as if fresh from the mould.",
    "A casting workshop: craftsmen pouring glowing molten brass from a crucible into clay moulds beside a furnace; "
    "finished bronze heads with high beaded collars and rectangular relief plaques of court figures on shelves; red "
    "earth walls.",
    "Bronze gold, fire orange and red earth; skilled, proud.")
A['HZ_TERSANE_I_AMIRE'] = (
    "A row of covered slipways on a harbour shore with a galley under construction.",
    "A great arsenal along a harbour: a long row of vaulted, covered slipways, several galleys on the stocks, "
    "workers with timber, ropes and oars, finished galleys moored on the water; domes and minarets of a city on the "
    "far shore.",
    "Timber brown, stone grey and water blue; industrious.")
A['HZ_DAR_AL_FUNUN'] = (
    "A courtyard school building with arched windows and a small observatory dome.",
    "A nineteenth-century Persian school building around a courtyard with a pool, arched windows and tiled panels; "
    "students in long coats with instruments, a telescope and a globe; teachers in European dress beside Persian "
    "masters; the mountains behind the city.",
    "Brick, tile blue and soft afternoon light; hopeful, studious.")


# ------------------------------------------------------------------ art: place of each item (ART_BRIEF_R11 4: every
# brief starts with "era; place;" - the era comes from the item's technology at generation time)
PLACE = {
    'HZ_PYRAMIDS_OF_MEROE': 'Meroe, Sudan', 'HZ_STELAE_OF_AKSUM': 'Aksum, Ethiopia',
    'HZ_WATERWORKS_OF_SHUSHTAR': 'Shushtar, Iran', 'HZ_UMAYYAD_MOSQUE': 'Damascus, Syria',
    'HZ_LALIBELA_CHURCHES': 'Lalibela, Ethiopia', 'HZ_HUSUNI_KUBWA': 'Kilwa Kisiwani, Tanzania',
    'HZ_WALLS_OF_BENIN': 'Benin City, Nigeria', 'HZ_SELIMIYE_MOSQUE': 'Edirne, Turkey',
    'HZ_NAQSH_E_JAHAN': 'Isfahan, Iran', 'HZ_FASIL_GHEBBI': 'Gondar, Ethiopia',
    'HZ_MUHAMMAD_ALI_MOSQUE': 'Cairo, Egypt', 'HZ_HEJAZ_RAILWAY': 'Hejaz desert, Arabia',
    'HZ_ASWAN_LOW_DAM': 'Aswan, Egypt', 'HZ_GREAT_MOSQUE_OF_TOUBA': 'Touba, Senegal',
    'HZ_AKOSOMBO_DAM': 'Akosombo, Ghana', 'HZ_BOSPHORUS_BRIDGE': 'Istanbul, Turkey',
    'HZ_HASSAN_II_MOSQUE': 'Casablanca, Morocco', 'HZ_BIBLIOTHECA_ALEXANDRINA': 'Alexandria, Egypt',
    'HZ_NOOR_OUARZAZATE': 'Ouarzazate, Morocco', 'HZ_GREAT_MAN_MADE_RIVER': 'Libyan desert',
    'HZ_NIZAMIYYA': 'Baghdad, Iraq', 'HZ_BENIN_BRONZE_CASTERS': 'Benin City, Nigeria',
    'HZ_TERSANE_I_AMIRE': 'Golden Horn, Istanbul', 'HZ_DAR_AL_FUNUN': 'Tehran, Iran',
}

# ------------------------------------------------------------------ writers
ORDER = WR.schema_order()


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    out = ['\t\t\t<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(4, child, v))
    out.append('\t\t\t</%s>' % tag)
    return out


def building_xml(b):
    """the entry's top-level tags in schema order"""
    t = 'BUILDING_' + b['key']
    tech, x, era, cc, note = resolve(b)
    b['_tech'], b['_x'], b['_era'], b['_cc'], b['_note'] = tech, x, era, cc, note
    ww = b['cls'] == 'WW'
    b['cost'] = RULES[cc]['WW' if ww else 'NW']
    S = []          # (tag, lines)

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    if ww:
        one('iMaxGlobalInstances', 1)
    else:
        one('iMaxPlayerInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in EARTH]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', tech)
    if b.get('religion'):
        rel, bld = b['religion']
        one('ReligionType', rel)
        one('PrereqReligion', rel)
        S.append(('PrereqInCityBuildings', ['\t\t\t<PrereqInCityBuildings>', tagline(4, 'BuildingType', bld),
                                            '\t\t\t</PrereqInCityBuildings>']))
    if b.get('relonly'):
        one('PrereqReligion', b['relonly'])
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    if b.get('pop'):
        S.append(('ConstructCondition', ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
                                         tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'),
                                         tagline(5, 'Constant', b['pop']), '\t\t\t\t</Greater>',
                                         '\t\t\t</ConstructCondition>']))
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 2) if ww else (1, 0, 0, 1)):
        one(nm, v)
    one('iHurryCostModifier', 100)
    if b.get('power'):
        one('bPower', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('riverplot'):
        S.append(('RiverPlotYieldChanges', vec('RiverPlotYieldChanges', 'iYield', b['riverplot'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if ww and b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('specs'):
        L = ['\t\t\t<SpecialistCounts>']
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        S.append(('SpecialistCounts', L + ['\t\t\t</SpecialistCounts>']))
    if b.get('bonusprod'):
        L = ['\t\t\t<BonusProductionModifiers>']
        for bo, n in b['bonusprod']:
            L += ['\t\t\t\t<BonusProductionModifier>', tagline(5, 'BonusType', bo),
                  tagline(5, 'iProductonModifier', n), '\t\t\t\t</BonusProductionModifier>']
        S.append(('BonusProductionModifiers', L + ['\t\t\t</BonusProductionModifiers>']))
    if b.get('domprod'):
        L = ['\t\t\t<DomainProductionModifiers>']
        for d, n in b['domprod']:
            L += ['\t\t\t\t<DomainProductionModifier>', tagline(5, 'DomainType', d),
                  tagline(5, 'iProductionModifier', n), '\t\t\t\t</DomainProductionModifier>']
        S.append(('DomainProductionModifiers', L + ['\t\t\t</DomainProductionModifiers>']))
    if b.get('domxp'):
        L = ['\t\t\t<DomainFreeExperiences>']
        for d, n in b['domxp']:
            L += ['\t\t\t\t<DomainFreeExperience>', tagline(5, 'DomainType', d), tagline(5, 'iExperience', n),
                  '\t\t\t\t</DomainFreeExperience>']
        S.append(('DomainFreeExperiences', L + ['\t\t\t</DomainFreeExperiences>']))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', 10 if ww else 6)
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    if ww:
        one('iConquestProb', 100)
        one('bNukeImmune', 1)
    else:
        one('bNeverCapture', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    tags = [s[0] for s in S]
    # PrereqOrTerrain is read by the engine but missing from the schema's BuildingInfo list (live core files use it
    # 104 times): it keeps its place right after the tag emitted before it
    missing = [g for g in tags if g not in ORDER and g not in ('PrereqOrTerrain',)]
    assert not missing, (b['key'], missing)
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    """(value, target per 1,000, ratio) with the rebalance model at the item's era"""
    el = ET.fromstring('\n'.join(lines))
    k = WR.kids(el)
    e = WR.era_index(b['_era'])
    v = WR.value(k, e)[0]
    tgt = TARGETS.get(b['_era'], 0.0)
    per = 1000.0 * v / b['cost']
    return v, tgt, per


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in ITEMS]
    assert len(keys) == len(set(keys))
    for b in ITEMS:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)

    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch PA (round 11 "Grandeur"): %d World and %d National Wonders of Africa and '
            'the Near East. Generated by _work/gen_pa.py - do not edit by hand. -->'
            % (sum(1 for b in ITEMS if b['cls'] == 'WW'), sum(1 for b in ITEMS if b['cls'] == 'NW')),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    rows = []
    for b in ITEMS:
        lines = building_xml(b)
        body += lines
        v, tgt, per = value_of(b, lines)
        b['_value'], b['_target'], b['_per'] = v, tgt, per
        rows.append(b)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PA_CIV4BuildingInfos.xml'),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in ITEMS:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PA_CIV4GameText.xml'), tx)

    art = ['id\tkind\tsubject\tbrief']
    for b in ITEMS:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        icon, splash = pre + icon, pre + splash
        art.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + ' %s splash; no readable text.' % kind)))
    write(os.path.join(OUT, 'art_PA.tsv'), art + [''])

    md = ['| name | Type | class | technology (live col / cost col) | era | cost | value / 1000 (target) | effect |',
          '|---|---|---|---|---|---|---|---|']
    for b in rows:
        md.append('| %s | BUILDING_%s | %s | %s (%s / %s) | %s | %d | %.1f (%s) | %s |' % (
            b['name'], b['key'], b['cls'], b['_tech'], b['_x'], b['_cc'], b['_era'].replace('C2C_ERA_', '').title(),
            b['cost'], b['_per'], ('%.1f' % b['_target']) if b['cls'] == 'WW' else '-', b['effect']))
    write(os.path.join(HERE, 'table_pa.md'), md + [''])

    print('PA: %d buildings written (plan source: %s)' % (len(ITEMS), PLAN_SRC))
    for b in rows:
        flag = ''
        if b['cls'] == 'WW' and b['_per'] < b['_target']:
            flag = '  BELOW TARGET'
        print('%-2s %-32s %-34s x%-4s cc%-3s cost %6d  v/1000 %5.1f (t %4.1f)%s  pedia %3d strat %2d %s' % (
            b['cls'], b['key'], b['_tech'], b['_x'], b['_cc'], b['cost'], b['_per'], b['_target'], flag,
            len(T[b['key']][0].split()), len(T[b['key']][1].split()), b['_note']))


if __name__ == '__main__':
    main()
