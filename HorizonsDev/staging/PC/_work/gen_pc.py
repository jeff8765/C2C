# -*- coding: ascii -*-
"""Generator for Horizons batch PC (round 11 "Grandeur"): wonders of East and Central Asia, 20 World Wonders and
4 National Wonders (ROUND11_GUIDE 5).

    python gen_pc.py

ONE table (B, T, A below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_PC_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_PC_CIV4GameText.xml
  art_PC.tsv                      (icon + splash per wonder)
  _work\\table_pc.md               (the table of what was made, for notes_PC.md)
Edit here and re-run; never hand-edit the generated files. notes_PC.md is written by hand.

Prices (guide 4.2): read at run time. A technology of content\\r11\\TECH_PLAN_R11.tsv (round 11 rows) is priced by
the plan's cost_col; a live technology by content\\r7\\cost_columns.tsv; the price is rule_WW / rule_NW of
content\\r8\\cost_levels_r8.tsv at that cost_col. An item whose true home is a round-11 technology ('home') uses it
only once the plan holds it; until then the live fallback ('tech') is used and a line FALLBACK is printed.
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
R11 = os.path.join(HZ, 'content', 'r11')

EARTH = ['MAPCATEGORY_EARTH']


def read_tsv(p):
    if not os.path.isfile(p):
        return []
    with io.open(p, encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def _int(s):
    try:
        return int(str(s).strip())
    except (TypeError, ValueError):
        return None


def load_prices():
    """(cost_col of every tech, round-11 plan techs, cost levels by cost_col)"""
    cc = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')):
        if _int(r.get('cost_col')) is not None:
            cc[r['type']] = _int(r['cost_col'])
    plan11 = {}
    plan = read_tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv'))
    for r in plan:
        t = r.get('type', '')
        if not t.startswith('TECH_'):
            continue
        c = _int(r.get('cost_col'))
        if c is not None:
            cc.setdefault(t, c)
        if r.get('round') == '11':
            plan11[t] = c
    levels = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
        c = _int(r.get('cost_col'))
        if c is None or c in levels:
            continue
        levels[c] = {'WW': _int(r.get('rule_WW')), 'NW': _int(r.get('rule_NW'))}
    return cc, plan11, levels


CC, PLAN11, LEVELS = load_prices()


def home_of(b):
    """the technology the item stands on now"""
    h = b.get('home')
    if h and h in PLAN11 and PLAN11[h] is not None:
        return h
    return b['tech']


def cost_of(b):
    t = home_of(b)
    c = PLAN11.get(t) if t in PLAN11 else CC.get(t)
    if c is None:
        raise SystemExit('no cost_col for %s (%s)' % (t, b['key']))
    return LEVELS[c]['NW' if b['nw'] else 'WW'], c


# Each entry: key (Type without BUILDING_), name, nw (True = National Wonder), era (of its technology, for the
# verifier), tech (live technology; the fallback when 'home' is given), home (a round-11 technology that is the true
# home), adv, sound, flav, gates: river / water (coast) / pop (one-time "more than N citizens"), then effects:
#   commerce (gold, research, culture, espionage)   yields (food, production, commerce)   cmod / ymod: percent
#   ints: plain integer tags   specs: specialist slots   gp: (great-people unit, points)   props: PropertySource/turn
B = [
    # ------------------------------------------------------------------ Classical
    dict(key='HZ_MOGAO_CAVES', name='Mogao Caves', nw=False, era='CLASSICAL', tech='TECH_MEDITATION',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_RELIGION', 4)],
         commerce=(0, 2, 6, 0), ints=[('iHappiness', 1)], gp=('UNIT_ARTIST', 2), props=[('PROPERTY_TOURISM', 5)],
         effect='culture 6, research 2, +1 happy, Great Artist 2, visitors'),
    dict(key='HZ_LINGQU_CANAL', name='Lingqu Canal', nw=False, era='CLASSICAL', tech='TECH_CANAL_SYSTEMS',
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT', flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_GROWTH', 6)],
         river=True, yields=(3, 3, 0), commerce=(3, 0, 0, 0), specs=[('SPECIALIST_ENGINEER', 1)],
         gp=('UNIT_GREAT_ENGINEER', 2),
         effect='food 3, production 3, gold 3, 1 Engineer, Great Engineer 2; river city'),
    dict(key='HZ_ZHANG_HENG_SEISMOSCOPE', name="Zhang Heng's Seismoscope", nw=False, era='CLASSICAL',
         tech='TECH_ANCIENT_MACHINERY', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_ESPIONAGE', 4)],
         commerce=(0, 5, 0, 4), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 2),
         effect='research 5 +10 percent, espionage 4, 1 Scientist, Great Scientist 2'),
    # ------------------------------------------------------------------ Medieval
    dict(key='HZ_ZHAOZHOU_BRIDGE', name='Zhaozhou Bridge', nw=False, era='MEDIEVAL', tech='TECH_ENGINEERING',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE', flav=[('FLAVOR_GOLD', 6), ('FLAVOR_PRODUCTION', 5)],
         river=True, yields=(0, 3, 3), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 20)],
         specs=[('SPECIALIST_ENGINEER', 1)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='+1 trade route, +20 percent trade route yield, production 3, commerce 3, Great Engineer 2; river'),
    dict(key='HZ_YINGXIAN_PAGODA', name='Yingxian Wooden Pagoda', nw=False, era='MEDIEVAL', tech='TECH_ARCHITECTURE',
         adv='ADVISOR_CULTURE', sound='AS2D_BUILD_BUDDHIST', flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_RELIGION', 3)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2)], gp=('UNIT_ARTIST', 2), props=[('PROPERTY_TOURISM', 8)],
         effect='culture 8, +2 happy, Great Artist 2, visitors'),
    dict(key='HZ_SILVER_TREE_KARAKORUM', name='Silver Tree of Karakorum', nw=False, era='MEDIEVAL',
         tech='TECH_CLOCKWORKS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_MARKETPLACE',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_GROWTH', 4)],
         commerce=(6, 0, 2, 0), ints=[('iHappiness', 3), ('iForeignTradeRouteModifier', 25)], gp=('UNIT_MERCHANT', 2),
         effect='+3 happy, gold 6, culture 2, +25 percent foreign trade routes, Great Merchant 2'),
    dict(key='HZ_YASAWI_MAUSOLEUM', name='Mausoleum of Khoja Ahmed Yasawi', nw=False, era='MEDIEVAL',
         tech='TECH_HZ_PILGRIMAGE', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_COURTHOUSE',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 5)],
         commerce=(2, 0, 6, 0), ints=[('iHappiness', 2)], gp=('UNIT_PROPHET', 2), props=[('PROPERTY_TOURISM', 10)],
         effect='pilgrims: +2 happy, culture 6, gold 2, Great Prophet 2, visitors'),
    # ------------------------------------------------------------------ Renaissance
    dict(key='HZ_JIKJI', name='Jikji', nw=False, era='RENAISSANCE', tech='TECH_PRINTING_PRESS',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 5, 3, 0), gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 10)],
         effect='research 5, culture 3, Great Scientist 2, education'),
    dict(key='HZ_REGISTAN', name='Registan of Samarkand', nw=False, era='RENAISSANCE', tech='TECH_HUMANISM',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_CULTURE', 6)],
         commerce=(0, 3, 4, 0), cmod=(0, 10, 0, 0), ints=[('iHappiness', 1)], specs=[('SPECIALIST_SCIENTIST', 2)],
         effect='research 3 +10 percent, culture 4, +1 happy, 2 Scientists'),
    dict(key='HZ_HWASEONG_FORTRESS', name='Hwaseong Fortress', nw=False, era='RENAISSANCE',
         tech='TECH_HZ_BASTION_FORTIFICATION', adv='ADVISOR_MILITARY', sound='AS2D_BUILD_WALLS',
         flav=[('FLAVOR_MILITARY', 3), ('FLAVOR_PRODUCTION', 5), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 3, 0), ints=[('iHappiness', 1), ('iDefense', 50), ('iBombardDefense', 25)],
         gp=('UNIT_GREAT_ENGINEER', 2),
         effect='+50 percent city defence, +25 percent against bombardment, culture 3, +1 happy, Great Engineer 2'),
    # ------------------------------------------------------------------ Industrial
    dict(key='HZ_TOMIOKA_SILK_MILL', name='Tomioka Silk Mill', nw=False, era='INDUSTRIAL',
         tech='TECH_INDUSTRIAL_LIFESTYLE', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_GOLD', 5)],
         yields=(0, 4, 0), ymod=(0, 10, 0), commerce=(6, 0, 2, 0), gp=('UNIT_GREAT_ENGINEER', 2),
         effect='production 4 +10 percent, gold 6, culture 2, Great Engineer 2'),
    dict(key='HZ_TRANS_SIBERIAN_RAILWAY', name='Trans-Siberian Railway', nw=False, era='INDUSTRIAL',
         tech='TECH_CIVIL_ENGINEERING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 5)],
         # review r11-rev-w1: the empire-wide +1 trade route (iGlobalTradeRoutes) made local - no live Industrial World
         # Wonder gives a trade route in every city (same ruling as PA's Hejaz Railway, DECISIONS_R11 10)
         yields=(0, 6, 0), commerce=(6, 0, 0, 0), ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 50)],
         gp=('UNIT_MERCHANT', 2),
         effect='+2 trade routes, +50 percent trade route yield, production 6, gold 6, Great Merchant 2'),
    dict(key='HZ_MEIJI_JINGU', name='Meiji Jingu', nw=False, era='INDUSTRIAL', tech='TECH_HZ_PUBLIC_PARKS',
         adv='ADVISOR_RELIGION', sound='AS2D_BUILD_ARBORETUM',
         flav=[('FLAVOR_RELIGION', 6), ('FLAVOR_GROWTH', 6), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 0, 5, 0), ints=[('iHappiness', 3), ('iHealth', 3)],
         props=[('PROPERTY_TOURISM', 15), ('PROPERTY_AIR_POLLUTION', -10)],
         effect='the planted forest: +3 happy, +3 health, culture 5, visitors, cleaner air'),
    # ------------------------------------------------------------------ Atomic
    dict(key='HZ_TANEGASHIMA_SPACE_CENTER', name='Tanegashima Space Center', nw=False, era='ATOMIC',
         tech='TECH_SATELLITES', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_PRODUCTION', 6)], water=True,
         yields=(0, 10, 0), commerce=(4, 15, 0, 0), ints=[('iSpaceProductionModifier', 25)],
         specs=[('SPECIALIST_ENGINEER', 2), ('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 3),
         effect='research 15, production 10, gold 4, space projects +25 percent, 2 Engineers 1 Scientist, '
                'Great Scientist 3; coast'),
    dict(key='HZ_AKASHI_KAIKYO_BRIDGE', name='Akashi Kaikyo Bridge', nw=False, era='ATOMIC',
         tech='TECH_HZ_EARTHQUAKE_ENGINEERING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_GROWTH', 4)], water=True,
         yields=(0, 0, 4), commerce=(12, 0, 0, 0), ints=[('iHappiness', 2), ('iTradeRoutes', 2),
                                                          ('iTradeRouteModifier', 25)],
         gp=('UNIT_GREAT_ENGINEER', 3),
         effect='+2 trade routes, +25 percent trade route yield, gold 12, commerce 4, +2 happy, Great Engineer 3; '
                'coast'),
    # ------------------------------------------------------------------ Information
    dict(key='HZ_FAST_TELESCOPE', name='FAST Radio Telescope', nw=False, era='INFORMATION',
         tech='TECH_EXOPLANET_DISCOVERY', home='TECH_HZ_MULTI_MESSENGER_ASTRONOMY',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY', flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 25, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         props=[('PROPERTY_EDUCATION', 15)],
         effect='research 25 +10 percent, 2 Scientists, Great Scientist 3, education'),
    dict(key='HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE', name='Hong Kong-Zhuhai-Macao Bridge', nw=False, era='INFORMATION',
         tech='TECH_MARINE_ARCHITECTURE', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 10), ('FLAVOR_PRODUCTION', 3)], water=True,
         yields=(0, 0, 10), commerce=(25, 0, 0, 0),
         ints=[('iHappiness', 1), ('iTradeRoutes', 2), ('iForeignTradeRouteModifier', 50)], gp=('UNIT_MERCHANT', 3),
         effect='+2 trade routes, +50 percent foreign trade routes, gold 25, commerce 10, +1 happy, Great Merchant 3; '
                'coast'),
    dict(key='HZ_SOUTH_NORTH_WATER_TRANSFER', name='South-North Water Transfer', nw=False, era='INFORMATION',
         tech='TECH_ECOLOGICAL_ENGINEERING', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_AQUEDUCT',
         flav=[('FLAVOR_GROWTH', 10)], river=True,
         yields=(10, 0, 0), ints=[('iHealth', 2), ('iGlobalHealth', 1)],
         effect='+1 health in every city, +2 health and food 10 here; river city'),
    dict(key='HZ_SHANGHAI_TOWER', name='Shanghai Tower', nw=False, era='INFORMATION', tech='TECH_MEGACITIES',
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BANK', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 6)], pop=20,
         commerce=(20, 0, 20, 0), ints=[('iHappiness', 3)], gp=('UNIT_MERCHANT', 2), props=[('PROPERTY_TOURISM', 15)],
         effect='gold 20, culture 20, +3 happy, Great Merchant 2, visitors; city of 21+ while built'),
    dict(key='HZ_SPRING_TEMPLE_BUDDHA', name='Spring Temple Buddha', nw=False, era='INFORMATION',
         tech='TECH_INFORMATION_LIFESTYLE', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_BUDDHIST',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)],
         commerce=(0, 0, 10, 0), ints=[('iHappiness', 3)], gp=('UNIT_PROPHET', 3), props=[('PROPERTY_TOURISM', 20)],
         effect='+3 happy, culture 10, Great Prophet 3, visitors'),
    # ------------------------------------------------------------------ National Wonders
    dict(key='HZ_HANLIN_ACADEMY', name='Hanlin Academy', nw=True, era='MEDIEVAL', tech='TECH_HZ_CHANCERY',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 4, 2, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)],
         gp=('UNIT_GREAT_STATESMAN', 2), props=[('PROPERTY_EDUCATION', 6)],
         effect='research 4 +10 percent, culture 2, 1 Scientist, Great Statesman 2, education'),
    dict(key='HZ_KYUJANGGAK', name='Kyujanggak', nw=True, era='RENAISSANCE', tech='TECH_HZ_ENCYCLOPEDISM',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY', flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 5, 3, 0), specs=[('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 2),
         props=[('PROPERTY_EDUCATION', 10)],
         effect='research 5, culture 3, 1 Scientist, Great Scientist 2, education'),
    dict(key='HZ_IWAKURA_MISSION', name='Iwakura Mission', nw=True, era='INDUSTRIAL', tech='TECH_FOREIGN_POLICY',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_COURTHOUSE', flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_GOLD', 4)],
         commerce=(0, 4, 2, 0), cmod=(0, 10, 0, 0), ints=[('iForeignTradeRouteModifier', 25)],
         gp=('UNIT_GREAT_STATESMAN', 2),
         effect='research 4 +10 percent, culture 2, +25 percent foreign trade routes, Great Statesman 2'),
    dict(key='HZ_AKADEMGORODOK', name='Akademgorodok', nw=True, era='ATOMIC', tech='TECH_HZ_BIG_SCIENCE',
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY', flav=[('FLAVOR_SCIENCE', 8)],
         commerce=(0, 10, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 3)], gp=('UNIT_SCIENTIST', 2),
         props=[('PROPERTY_EDUCATION', 15)],
         effect='research 10 +10 percent, 3 Scientists, Great Scientist 2, education'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy); sources in notes_PC.md
T = {}
T['HZ_MOGAO_CAVES'] = (
    "South-east of Dunhuang, where the Silk Road leaves the Hexi Corridor for the deserts of the west, Buddhist monks "
    "began in 366 to cut cells for meditation into a cliff above the Daquan river. For a thousand years pilgrims, "
    "merchants, governors and pious families paid for new caves, and the cliff came to hold 492 decorated caves with "
    "about 45,000 square metres of murals and more than 2,000 painted clay figures, made between the fourth century and "
    "the fourteenth. In 1900 the Daoist caretaker Wang Yuanlu found a walled-up chamber, the Library Cave, packed with "
    "some 50,000 manuscripts and prints in many languages. Among them was a copy of the Diamond Sutra dated 868, the "
    "oldest printed book that bears a date. The caves became a World Heritage Site in 1987.",
    "A shrine of Buddhist art on the Silk Road: culture, some research, happiness, Great Artist points and visitors. "
    "Build it where culture will widen your borders.")
T['HZ_LINGQU_CANAL'] = (
    "In 214 BC the First Emperor of Qin, whose armies were stalled in the mountains on their way to conquer the south, "
    "had the engineer Shi Lu join two rivers that flow in opposite directions: the Xiang, which runs north to the "
    "Yangtze, and the Li, which runs south towards the Pearl River. The canal, about 36 kilometres long, follows the "
    "contour of the hills around a low watershed near today's Xing'an in Guangxi; a stone spur shaped like a "
    "ploughshare splits the Xiang and sends part of its water into the new channel. Grain boats could now sail from "
    "the Yangtze basin to the far south, and the conquest of Lingnan followed. The Lingqu is the oldest contour canal "
    "in the world and has been in use for more than two thousand years.",
    "A canal that fed an army: food, production, gold, an Engineer slot and Great Engineer points. It needs a city on "
    "a river.")
T['HZ_ZHANG_HENG_SEISMOSCOPE'] = (
    "In 132 Zhang Heng, chief astronomer of the Eastern Han court at Luoyang, presented an instrument he called "
    "houfeng didong yi, for watching the winds of the seasons and the movements of the earth. It was a bronze vessel "
    "shaped like a wine jar, with eight dragons around its shoulders, each holding a ball in its mouth above an "
    "open-mouthed toad. A tremor made one dragon drop its ball, and the toad that caught it showed the direction of "
    "the shock. The Book of the Later Han tells that in 138 a ball fell although no one in the capital had felt "
    "anything, and that some days later a messenger arrived to report an earthquake in Longxi, far to the west. No "
    "part of the instrument survives; every modern reconstruction rests on that text.",
    "News before the messenger: research and a research bonus, espionage, a Scientist slot and Great Scientist "
    "points.")
T['HZ_ZHAOZHOU_BRIDGE'] = (
    "The Zhaozhou Bridge, also called the Anji or Great Stone Bridge, crosses the Xiao River in Zhao County, Hebei. It "
    "was built between about 595 and 605 under the Sui dynasty to the design of a craftsman named Li Chun. Instead of "
    "a half circle its single stone arch is a shallow segment spanning about 37 metres, so that carts could cross on "
    "an easy slope, and its shoulders are pierced by four small open arches that save stone and weight and let flood "
    "water pass through. It is the oldest standing open-spandrel stone arch bridge in the world. It has outlasted "
    "floods, wars and earthquakes for fourteen centuries and still stands over the river, a landmark of Chinese "
    "engineering.",
    "A bridge for carts and caravans: an extra trade route, richer routes, production, commerce and Great Engineer "
    "points. It needs a city on a river.")
T['HZ_YINGXIAN_PAGODA'] = (
    "The Sakyamuni Pagoda of the Fogong Temple in Ying County, Shanxi, was completed in 1056 under the Liao dynasty, "
    "by tradition at the order of Emperor Daozong on the site of his grandmother's family home. It is built entirely "
    "of timber: an octagonal tower 67.31 metres high on a stone base, with five storeys outside and four hidden "
    "mezzanine floors within. Its builders used fifty-four different kinds of bracket arms, more than in any other "
    "building of the Liao, to carry the deep eaves and to let the frame give a little under wind and earthquake, and "
    "Buddhist statues fill its halls. It is the oldest and tallest fully wooden pagoda standing in China, and it has "
    "survived nearly a thousand years of storms, earthquakes and war.",
    "A masterpiece of timber framing: culture, happiness, Great Artist points and visitors. Build it in a city that "
    "needs contentment.")
T['HZ_SILVER_TREE_KARAKORUM'] = (
    "In 1254 the Flemish friar William of Rubruck, sent east by King Louis IX of France, reached Karakorum, the "
    "Mongol capital founded by Ogedei Khan. At the palace of Mongke Khan he met a Parisian goldsmith, Guillaume "
    "Boucher, taken captive in Hungary, who had made a great silver tree for the hall. Four silver lions at its foot "
    "poured out mare's milk, and four pipes in its branches fed grape wine, clarified mare's milk, rice wine and "
    "honey mead into silver basins; at the top stood an angel with a trumpet. When drink was called for, a man "
    "hidden beneath blew into a pipe, the angel raised the trumpet, and the servants sent the drinks running. The "
    "tree stood at the heart of the court where the khan received envoys from all over Asia and Europe.",
    "A court that dazzled its guests: happiness, gold, culture, richer foreign trade and Great Merchant points.")
T['HZ_YASAWI_MAUSOLEUM'] = (
    "Khoja Ahmed Yasawi, a Sufi master and poet of the twelfth century who taught in the Turkic language, was buried "
    "at Yasi, today's Turkistan in southern Kazakhstan, and his small tomb became a place of pilgrimage. In 1389 "
    "Timur ordered a far greater shrine in its place. The new building, 46 by 63 metres, gathered under one roof a "
    "great hall under one of the largest domes in Central Asia, the tomb chamber, a mosque, a library and rooms for "
    "pilgrims, and its tiled domes became a model for later Timurid buildings. Work stopped at Timur's death in 1405, "
    "and the great portal still stands without its facing. A regional tradition holds that three pilgrimages to "
    "Turkistan equal the pilgrimage to Mecca, and pilgrims come to the shrine to this day. It became a World "
    "Heritage Site in 2003.",
    "A great shrine of pilgrimage: happiness, culture, gold, Great Prophet points and visitors.")
T['HZ_JIKJI'] = (
    "In 1377 two disciples of the Seon master Baegun, who had died three years before, printed his anthology of the "
    "teachings of the Buddhas and patriarchs at Heungdeoksa, a temple outside Cheongju in the Goryeo kingdom, with "
    "the support of the nun Myodeok. They set the text in movable type cast in metal, a craft Goryeo printers had "
    "practised for some time. Its short name, Jikji, comes from words in its title about pointing straight to the "
    "mind. Of its two volumes only the second survives, in the National Library of France in Paris. It is the "
    "oldest extant book printed with movable metal type, 78 years older than the Gutenberg Bible, and it was entered "
    "in UNESCO's Memory of the World register in 2001.",
    "The oldest book from metal type: research, culture, Great Scientist points and education.")
T['HZ_REGISTAN'] = (
    "The Registan, the sandy place, was the great public square of Samarkand, capital of Timur and his heirs, and "
    "three madrasas face it on three sides. The first was built in 1417-1420 by Ulugh Beg, Timur's grandson, ruler of "
    "Samarkand and an astronomer, who is said to have lectured there himself; mathematics and astronomy were taught "
    "beside theology. Two centuries later the governor Yalangtush Bahadur raised the Sher-Dor madrasa opposite it "
    "(1619-1636), its portal showing two striped lions chasing deer with radiant suns on their backs, and then the "
    "Tilya-Kori (1646-1660) between the two, whose gilded hall served as the city's main mosque. The square, framed "
    "by their tiled portals and domes, is one of the great ensembles of Islamic architecture.",
    "Three colleges on one square: a research bonus, research, culture, happiness and Scientist slots. Pair it with "
    "a city that already makes much research.")
T['HZ_HWASEONG_FORTRESS'] = (
    "King Jeongjo of Joseon had Hwaseong, the brilliant fortress, built at Suwon in 1794-1796 around a new town "
    "beside the tomb of his father, Crown Prince Sado. Its wall runs for about 5.7 kilometres over hills and across a "
    "stream, with four great gates, watchtowers, firing platforms, a beacon tower and sluice gates. The young scholar "
    "Jeong Yak-yong, of the school of practical learning, drew up the plans and designed a crane, the geojunggi, and "
    "pulleys that lifted the stones with far less labour. In 1801 the court printed the Hwaseong Seongyeok Uigwe, a "
    "full record of the work with drawings, tools and accounts, and from it the parts destroyed in the twentieth "
    "century were rebuilt. It became a World Heritage Site in 1997.",
    "A fortress of the scholars: strong city defence against attack and bombardment, culture, happiness and Great "
    "Engineer points. Build it in a frontier city.")
T['HZ_TOMIOKA_SILK_MILL'] = (
    "In 1872 the Meiji government opened a model silk-reeling mill at Tomioka in Gunma, to show Japanese farmers and "
    "investors how raw silk, the country's chief export, could be reeled by machine to the quality that buyers abroad "
    "demanded. The French silk inspector Paul Brunat chose the site, brought French machines and engineers and ran "
    "the mill for its first years; its great timber-framed brick reeling hall held 300 reels. Its first workers were "
    "young women recruited from many provinces, beginning with Odaka Yu, the fourteen-year-old daughter of the "
    "manager, and many of them later taught the method in mills at home. Sold to private owners in 1893, the mill "
    "reeled silk until 1987 and became a World Heritage Site in 2014.",
    "The mill that taught a nation to reel by machine: production and a production bonus, gold, culture and Great "
    "Engineer points.")
T['HZ_TRANS_SIBERIAN_RAILWAY'] = (
    "In May 1891, at Vladivostok, the heir to the Russian throne, the future Nicholas II, turned the first earth for a "
    "railway across Siberia. Pushed on by the finance minister Sergei Witte and built from both ends and the middle at "
    "once, the line crossed the taiga, the great rivers and the permafrost. For a time trains crossed Lake Baikal on "
    "ferries, until the line round its southern shore, with dozens of tunnels, was finished in 1904-1905. A shortcut "
    "through Manchuria opened first, and the last section, along the Amur and entirely on Russian soil, was completed "
    "in 1916 with the bridge at Khabarovsk. At about 9,289 kilometres from Moscow to Vladivostok it is the longest "
    "railway line in the world, and it opened Siberia to settlement and trade.",
    "A railway across a continent: two extra and richer trade routes, production, gold and Great Merchant points.")
T['HZ_MEIJI_JINGU'] = (
    "Meiji Jingu in Tokyo is a Shinto shrine dedicated to the spirits of Emperor Meiji, who died in 1912, and of "
    "Empress Shoken. It was dedicated on 1 November 1920 on open land at Yoyogi. Around it the forestry scholar Honda "
    "Seiroku and his students Hongo Takanori and Uehara Keiji planned a forest that would one day renew itself "
    "without planting: about 100,000 trees of some 365 kinds were given from all over Japan, and young volunteers "
    "from across the country helped to plant them. The shrine buildings burned in 1945 and were rebuilt in 1958. A "
    "century on, the planted forest has grown into a dense woodland in the middle of the city, and Meiji Jingu "
    "receives more worshippers at the New Year than any other shrine in Japan.",
    "A shrine in a forest planted by a nation: happiness, health, culture, visitors and cleaner air. Build it in a "
    "crowded industrial city.")
T['HZ_TANEGASHIMA_SPACE_CENTER'] = (
    "Tanegashima Space Center, on the south-eastern tip of Tanegashima island south of Kyushu, was founded with "
    "Japan's National Space Development Agency in October 1969 and is the country's largest launch site. Its first "
    "launch, in September 1975, put the engineering test satellite Kiku 1 into orbit on an N-I rocket. In 1994 the "
    "first H-II, the first large Japanese launcher developed entirely at home, rose from the new Yoshinobu launch "
    "complex, and its successors have since carried weather, navigation and Earth-observation satellites, probes to "
    "Venus and to the asteroids, and cargo ships to the International Space Station. Its pads stand among white "
    "beaches and sea cliffs, and it is often called the most beautiful launch site in the world.",
    "A launch site by the sea: research, production, faster space projects, Engineer and Scientist slots and Great "
    "Scientist points. It needs a coastal city.")
T['HZ_AKASHI_KAIKYO_BRIDGE'] = (
    "The Akashi Kaikyo Bridge carries a motorway across the Akashi Strait between Kobe on Honshu and Awaji Island, a "
    "busy seaway of strong currents and typhoon winds. When it opened on 5 April 1998 its central span of 1,991 "
    "metres was the longest of any suspension bridge in the world, a record it held until 2022. On 17 January 1995, "
    "while it was being built, the Great Hanshin earthquake struck with its epicentre close by and moved the two "
    "towers about a metre farther apart; the engineers lengthened the span to suit, and the bridge itself was not "
    "seriously damaged. With the Ohnaruto Bridge on the far side of Awaji it links Honshu with the island of Shikoku "
    "by road.",
    "A bridge over a stormy strait: two trade routes, richer routes, gold, commerce, happiness and Great Engineer "
    "points. It needs a coastal city.")
T['HZ_FAST_TELESCOPE'] = (
    "FAST, the Five-hundred-metre Aperture Spherical radio Telescope, fills a natural karst hollow, the Dawodang "
    "depression in Pingtang County, Guizhou. It was the life's work of the astronomer Nan Rendong, who searched the "
    "limestone hills of southern China for a site from 1994; the telescope saw first light on 25 September "
    "2016, a year before his death. Its dish of 4,450 panels hangs on a cable net that pulls part of the surface into "
    "a parabola wherever the telescope looks, while a receiver cabin hung from six towers moves above it. Known in "
    "China as Tianyan, the Sky Eye, it has found more than a thousand new pulsars, and in 2023 Chinese astronomers reported, "
    "from timing pulsars with it, evidence of gravitational waves of very low frequency.",
    "The largest single radio dish: much research, a research bonus, Scientist slots, Great Scientist points and "
    "education.")
T['HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE'] = (
    "The Hong Kong-Zhuhai-Macao Bridge crosses the mouth of the Pearl River estuary, one of the busiest seaways on "
    "Earth, and links Hong Kong with Zhuhai and Macao. It was inaugurated on 23 October 2018 after nine years of work, and "
    "the whole crossing is about 55 kilometres long, the longest sea crossing of its kind in the world. Three "
    "cable-stayed bridges carry the road over the shallows; where the big ships pass, the road dives from an "
    "artificial island into an undersea tunnel about 6.7 kilometres long, made of sections sunk into a trench in the "
    "sea bed, and climbs out again on a second island. It is built to last 120 years against typhoons and "
    "earthquakes, and it turned a journey of hours by road and ferry into a drive of under an hour.",
    "A road across an estuary: two trade routes, much richer foreign trade, gold, commerce, happiness and Great "
    "Merchant points. It needs a coastal city.")
T['HZ_SOUTH_NORTH_WATER_TRANSFER'] = (
    "The South-North Water Transfer answers an old imbalance: the Yangtze basin has water to spare, while the North "
    "China Plain, with Beijing and Tianjin, has far more people than rain. A master plan of 2002 set out the routes. "
    "The eastern route lifts Yangtze water northward by pumping stations along the course of the Grand Canal and "
    "began to deliver water in 2013. The central route leaves the raised Danjiangkou Reservoir on the Han River and "
    "runs about 1,432 kilometres north, by gravity alone and under the Yellow River through tunnels, to Beijing, "
    "which it reached on 12 December 2014. Hundreds of thousands of people were moved from their homes to make way "
    "for the works, and the routes now supply tens of millions.",
    "Water for a thirsty north: every city you own is a little healthier, and this city gains food and health. It "
    "needs a city on a river.")
T['HZ_SHANGHAI_TOWER'] = (
    "The Shanghai Tower rises 632 metres in Lujiazui, the financial district on the east bank of the Huangpu River, "
    "beside the Jin Mao Tower and the Shanghai World Financial Center. Completed in 2015 and opened in 2016, it is "
    "the tallest building in China. Its glass outer skin twists 120 degrees as it climbs, a shape that cuts the wind "
    "load on the tower by about a quarter. Between that skin and the inner wall the building is divided into nine "
    "zones of 12 to 15 floors, each with its own atrium of gardens, shops and cafes, a street in the sky for the "
    "people who work and stay above, and wind turbines near the crown light its exterior. It is a vertical city "
    "within a city of about twenty-five million.",
    "A vertical city: gold, culture, happiness, Great Merchant points and visitors. The city must be large while the "
    "tower is built.")
T['HZ_SPRING_TEMPLE_BUDDHA'] = (
    "On Fodu Mountain near Zhaocun in Lushan County, Henan, stands a great copper statue of Vairocana, the Buddha who "
    "in Mahayana teaching embodies the light of wisdom that fills the universe. It takes its name from the Tianrui "
    "hot spring nearby. Completed in 2008 from more than a thousand cast copper pieces, the figure itself is 128 "
    "metres tall and stands on a lotus throne, and with the pedestals cut into the reshaped hill below it the whole "
    "monument reaches 208 metres. For ten years it was the tallest statue in the world. Pilgrims and visitors climb "
    "the long flights of steps from the temple at its foot to bow and make offerings before it, and the hill has "
    "become a place of devotion.",
    "A great Buddha of the modern age: happiness, culture, Great Prophet points and many visitors.")
T['HZ_HANLIN_ACADEMY'] = (
    "The Hanlin Academy, the forest of brushes, was founded at Chang'an under Emperor Xuanzong of the Tang early in "
    "the eighth century as a body of scholars who waited on the emperor. Its members came to draft the most "
    "confidential imperial edicts, and under the Song it was where the empire's finest writers composed state "
    "papers. From the Ming dynasty on, the men who stood at the top of the palace examination joined it; Hanlin "
    "scholars edited the official histories and the great compilations, taught the princes and supplied ministers "
    "and grand secretaries. The Academy lasted until the fall of the Qing dynasty in 1911, nearly twelve centuries. "
    "In 1900, during the siege of the legations in Beijing, its library burned, and with it much of the last surviving "
    "copy of the Yongle Encyclopedia.",
    "The emperor's scholars: research and a research bonus, culture, a Scientist slot, education and Great Statesman "
    "points.")
T['HZ_KYUJANGGAK'] = (
    "Kyujanggak was founded in 1776, the year King Jeongjo came to the throne of Joseon, in the grounds of Changdeok "
    "Palace in Seoul. At first a hall to keep the writings and seals of earlier kings, it grew into the royal library "
    "and research institute of his reign. Jeongjo chose young scholars of talent to serve there as his "
    "advisers, and with them he collected books from China and Korea, printed "
    "new editions and debated policy. In 1782 an outer branch on Ganghwa Island received "
    "royal books and the court records of ceremonies. The collection outlived the kingdom and is kept today by the "
    "Kyujanggak Institute for Korean Studies of Seoul National University.",
    "The king's library: research, culture, a Scientist slot, education and Great Scientist points.")
T['HZ_IWAKURA_MISSION'] = (
    "On 23 December 1871 a Japanese embassy led by Iwakura Tomomi sailed from Yokohama for San Francisco, with Kido "
    "Takayoshi, Okubo Toshimichi and Ito Hirobumi among its leaders and more than a hundred people in all, with "
    "attendants and students. It was meant to open talks on revising the unequal treaties, which failed, and to "
    "learn how the Western states worked, which succeeded beyond expectation. In almost two years it visited the "
    "United States, Britain, France, Belgium, the Netherlands, Germany, Russia and other countries, touring "
    "parliaments, schools, shipyards, mills and prisons. Five girls stayed in America to study, among them the "
    "six-year-old Tsuda Umeko, later a pioneer of higher education for women in Japan. The mission's secretary Kume "
    "Kunitake published its record in five volumes in 1878.",
    "Learning from the world: research and a research bonus, culture, richer foreign trade and Great Statesman "
    "points.")
T['HZ_AKADEMGORODOK'] = (
    "In 1957 the Soviet government approved a plan by the mathematician Mikhail Lavrentyev and his colleagues to "
    "found a Siberian Branch of the Academy of Sciences, with a new town of science in the birch and pine woods by "
    "the Ob reservoir south of Novosibirsk. Akademgorodok, the little academic town, was built from 1958: institutes "
    "of mathematics, nuclear physics, hydrodynamics, cytology and genetics, economics and more, homes for the "
    "scientists among the trees, and Novosibirsk State University, which took its first students in 1959 and taught "
    "them in the institutes' own laboratories. Lavrentyev was the branch's first chairman. Far from Moscow, the town "
    "was known in its early years for a freer intellectual life, and its institutes made Siberia a centre of world "
    "science.",
    "A town built for science: much research, a research bonus, Scientist slots, Great Scientist points and "
    "education.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_MOGAO_CAVES'] = (
    "A tall sandstone cliff face honeycombed with small cave doorways and a red many-eaved wooden gate tower.",
    "A long desert cliff of ochre stone above a thin line of poplars, its face pierced by rows of cave openings on "
    "several levels joined by walkways; a red nine-storey wooden tower set against the cliff; inside one open cave a "
    "glimpse of painted Buddhas and flying apsaras; a camel caravan passing below.",
    "Ochre, desert gold, cinnabar red and mineral blue; serene.")
A['HZ_LINGQU_CANAL'] = (
    "A narrow stone-lined canal curving along green hills, a sharp ploughshare-shaped stone spur splitting a river.",
    "A narrow canal curving along the contour of green karst hills, a wedge-shaped stone spur splitting a river so "
    "that part flows into the channel; flat-bottomed grain boats poled along it; Qin soldiers and labourers on the "
    "stone banks.",
    "Jade green, grey stone and earth brown; calm water.")
A['HZ_ZHANG_HENG_SEISMOSCOPE'] = (
    "A round bronze jar with eight dragon heads around its rim, each over a small open-mouthed bronze toad.",
    "A Han dynasty hall in lamplight: a large bronze vessel with eight dragons around its shoulders and eight toads "
    "below; one ball is falling from a dragon's mouth into a toad's; a court astronomer in dark robes leans in, "
    "astonished courtiers behind him.",
    "Bronze green, warm lamplight and lacquer red; a moment of surprise.")
A['HZ_ZHAOZHOU_BRIDGE'] = (
    "A single shallow stone arch bridge with two small open arches on each shoulder.",
    "A long shallow single-arch stone bridge over a quiet river, two small arches piercing each shoulder; carts and "
    "travellers crossing on its gentle slope; willows on the banks and its reflection completing the arch.",
    "Pale grey stone, willow green and soft sky blue; graceful.")
A['HZ_YINGXIAN_PAGODA'] = (
    "A tall octagonal wooden pagoda with five deep-eaved storeys on a stone base.",
    "A tall dark-timber octagonal pagoda with five tiers of deep eaves on heavy bracket sets, rising from a stone "
    "platform over a flat northern plain; a small temple courtyard and pilgrims at its foot; swallows around the "
    "eaves.",
    "Weathered brown timber, grey tiles, pale dusty sky; solid and ancient.")
A['HZ_SILVER_TREE_KARAKORUM'] = (
    "A shining silver tree with silver lions at its base and a small trumpeting angel at its top.",
    "Inside a great felt-and-timber palace hall of the Mongol khans: a tall silver tree whose branches end in "
    "spouts pouring drinks into silver basins, four silver lions at its foot, a trumpeting angel on top; envoys in "
    "many costumes stand before the khan's dais.",
    "Bright silver, felt cream, deep red and gold; splendid.")
A['HZ_YASAWI_MAUSOLEUM'] = (
    "A massive unfinished brick portal beside a great ribbed turquoise dome.",
    "A huge Timurid shrine on the steppe: a towering bare brick portal flanked by round towers, behind it a great "
    "ribbed turquoise dome and smaller domes; tiled walls with blue patterns; pilgrims in long coats crossing the "
    "courtyard at dusk.",
    "Turquoise, sand brick and evening gold; reverent.")
A['HZ_JIKJI'] = (
    "An open old book with a small block of metal type pieces lying beside it.",
    "A Goryeo temple workshop: monks setting small cast-metal characters into a frame, a printed page lifted fresh "
    "from the inked forme, stacks of pages drying; a mountain temple roof outside the window.",
    "Ink black, bronze and rice-paper cream with temple red; quiet concentration.")
A['HZ_REGISTAN'] = (
    "Three tall tiled madrasa portals facing each other around a square.",
    "The great square of Samarkand: three monumental madrasa portals covered in blue and gold tilework, one showing "
    "striped lions chasing deer, turquoise ribbed domes behind; scholars and townsfolk crossing the paved square.",
    "Cobalt, turquoise, gold and sand; majestic.")
A['HZ_HWASEONG_FORTRESS'] = (
    "A stone fortress gate with a two-storey wooden pavilion roof, walls running off over a hill.",
    "A stone fortress wall winding over green hills with a grand two-roofed gate pavilion, watchtowers and a "
    "beacon tower; labourers below raise stones with a wooden crane and pulleys; banners on the wall.",
    "Grey stone, dancheong green and red, autumn hills; proud.")
A['HZ_TOMIOKA_SILK_MILL'] = (
    "A long red-brick factory hall with a tiled roof and rows of arched windows.",
    "A long timber-framed red-brick reeling hall with a Japanese tiled roof; inside, under skylights, rows of young "
    "women in kimono and aprons tend reeling machines drawing fine silk threads; cocoons in baskets.",
    "Brick red, silk white and soft daylight; industrious.")
A['HZ_TRANS_SIBERIAN_RAILWAY'] = (
    "A steam locomotive on a railway line running through snowy birch forest.",
    "A steam train with a long line of carriages crossing an iron bridge over a wide Siberian river, snowy taiga "
    "and birch woods stretching to the horizon; smoke trailing; a small wooden station with settlers waiting.",
    "Snow white, birch black, iron grey and steam; vast.")
A['HZ_MEIJI_JINGU'] = (
    "A great plain wooden torii gate standing in a deep green forest.",
    "A broad gravel path through a tall dense green forest leading to a huge plain cypress torii gate; beyond it "
    "the copper-green roof of the shrine; worshippers walking quietly; sunlight in shafts through the trees.",
    "Deep green, natural cypress wood, copper green; tranquil.")
A['HZ_TANEGASHIMA_SPACE_CENTER'] = (
    "A white rocket on a seaside launch pad beside a tall service tower.",
    "A white rocket lifting off on a pillar of flame from a launch pad on a green cape above a white beach and blue "
    "sea; a tall service tower beside it; spectators watching from a distant beach.",
    "White, ocean blue, green and flame orange; exhilarating.")
A['HZ_AKASHI_KAIKYO_BRIDGE'] = (
    "A very long suspension bridge with two tall towers over a strait.",
    "A giant suspension bridge with two tall white towers and sweeping cables spanning a wide strait at sunset; "
    "ships passing beneath; city lights on one shore and a green island on the other.",
    "Steel white, sunset orange and sea blue; soaring.")
A['HZ_FAST_TELESCOPE'] = (
    "A huge round dish set in a bowl of green karst hills, a small cabin hanging above it.",
    "A vast silver dish filling a round valley among steep green karst hills, made of thousands of triangular "
    "panels; six tall towers around the rim hold cables suspending a small receiver cabin over the centre; mist in "
    "the valleys at dawn.",
    "Silver, karst green and dawn mist; immense, scientific.")
A['HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE'] = (
    "A long sea bridge that dives into a small artificial island.",
    "An endless bridge striding low across a wide grey-green estuary, cable-stayed towers rising in the middle; the "
    "road descends into a small artificial island and vanishes under the sea where large container ships pass; "
    "city skylines far off.",
    "Sea green, concrete white and hazy blue; enormous scale.")
A['HZ_SOUTH_NORTH_WATER_TRANSFER'] = (
    "A wide straight concrete-lined channel of blue water running across a dry plain.",
    "A broad concrete-lined canal of clear blue water running straight across a dry northern plain towards a "
    "distant city, an aqueduct carrying it over a river; green fields along its banks and a pumping station.",
    "Clear blue, dry ochre plain, fresh green; purposeful.")
A['HZ_SHANGHAI_TOWER'] = (
    "A twisting glass skyscraper tapering to a slanted top.",
    "A soaring glass skyscraper twisting gently as it rises above a dense riverside skyline, its outer skin "
    "showing glimpses of green sky gardens inside; a river with boats in the foreground; dusk lights coming on.",
    "Glass blue-grey, city gold lights, evening violet; modern elegance.")
A['HZ_SPRING_TEMPLE_BUDDHA'] = (
    "A colossal golden standing Buddha on a lotus throne atop a hill.",
    "A colossal gilded standing Buddha on a lotus throne crowning a terraced hill, long flights of steps climbing "
    "to it; tiny pilgrims on the stairs; a temple roof at the foot; morning haze over the hills.",
    "Gold, warm stone and soft blue haze; peaceful grandeur.")
A['HZ_HANLIN_ACADEMY'] = (
    "A writing brush resting on an inkstone before a scroll.",
    "A quiet hall of scholars in Tang robes writing with brushes at low desks, scrolls hung and stacked on shelves; "
    "one scholar presents a finished edict on yellow silk; a courtyard with pines outside.",
    "Ink black, imperial yellow, lacquer red; scholarly.")
A['HZ_KYUJANGGAK'] = (
    "A two-storey Korean pavilion beside a square lotus pond.",
    "A two-storey royal library pavilion with painted eaves above a square lotus pond in a palace garden; scholars "
    "carrying books along a path; a young king in red robes looking on.",
    "Dancheong green and red, pond blue, books cream; learned.")
A['HZ_IWAKURA_MISSION'] = (
    "A paddle steamer ship with a small Japanese delegation in formal dress on its deck.",
    "A Japanese delegation in a mix of kimono and Western frock coats stands on the deck of a paddle steamer "
    "arriving at a busy foreign harbour; one man holds a notebook; factory chimneys and domes on the shore.",
    "Navy, black silk, harbour grey and sunlit sea; curious.")
A['HZ_AKADEMGORODOK'] = (
    "A modern institute building among tall birch trees.",
    "Plain modern institute buildings among tall birches and pines by a wide lake; scientists walking and talking "
    "on a path in the snow; a lit laboratory window.",
    "Birch white, pine green, snow and warm window light; thoughtful.")


# ------------------------------------------------------------------ writers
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
    t = 'BUILDING_' + b['key']
    b['cost'], b['cost_col'] = cost_of(b)
    b['tech_now'] = home_of(b)
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    L.append(tagline(3, 'iMaxPlayerInstances' if b['nw'] else 'iMaxGlobalInstances', 1))
    L.append('\t\t\t<MapCategoryTypes>')
    for c in EARTH:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'fVisibilityPriority', 1), tagline(3, 'PrereqTech', b['tech_now'])]
    if b.get('water'):
        L.append(tagline(3, 'bWater', 1))
    if b.get('river'):
        L.append(tagline(3, 'bRiver', 1))
    if b.get('pop'):
        # ONE-TIME gate (round-3 guide): the city needs more than N citizens while it is being built
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['pop']),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    L.append(tagline(3, 'iCost', b['cost']))
    mods = (1, 0, 0, 2) if b['nw'] else (2, 0, 1, 3)
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     mods):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 100))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', b['ymod'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    L.append(tagline(3, 'iAsset', 6 if b['nw'] else 10))
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b['nw']:
        L.append(tagline(3, 'bNeverCapture', 1))
    else:
        L.append(tagline(3, 'iConquestProb', 100))
        L.append(tagline(3, 'bNukeImmune', 1))
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


# ------------------------------------------------------------------ art: place of each item (review r11-rev-w1:
# ART_BRIEF_R11 4 - every brief starts with "era; place;"; the era is the item's `era`, checked by verify_pc.py)
PLACE = {
    'HZ_MOGAO_CAVES': 'Dunhuang, Gansu, China', 'HZ_LINGQU_CANAL': "Xing'an, Guangxi, China",
    'HZ_ZHANG_HENG_SEISMOSCOPE': 'Luoyang, China', 'HZ_ZHAOZHOU_BRIDGE': 'Zhao County, Hebei, China',
    'HZ_YINGXIAN_PAGODA': 'Ying County, Shanxi, China', 'HZ_SILVER_TREE_KARAKORUM': 'Karakorum, Mongolia',
    'HZ_YASAWI_MAUSOLEUM': 'Turkistan, Kazakhstan', 'HZ_JIKJI': 'Cheongju, Korea',
    'HZ_REGISTAN': 'Samarkand, Uzbekistan', 'HZ_HWASEONG_FORTRESS': 'Suwon, Korea',
    'HZ_TOMIOKA_SILK_MILL': 'Tomioka, Gunma, Japan', 'HZ_TRANS_SIBERIAN_RAILWAY': 'Siberia, Russia',
    'HZ_MEIJI_JINGU': 'Tokyo, Japan', 'HZ_TANEGASHIMA_SPACE_CENTER': 'Tanegashima island, Japan',
    'HZ_AKASHI_KAIKYO_BRIDGE': 'Akashi Strait, Kobe, Japan', 'HZ_FAST_TELESCOPE': 'Pingtang, Guizhou, China',
    'HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE': 'Pearl River estuary, China',
    'HZ_SOUTH_NORTH_WATER_TRANSFER': 'North China Plain, China', 'HZ_SHANGHAI_TOWER': 'Shanghai, China',
    'HZ_SPRING_TEMPLE_BUDDHA': 'Lushan County, Henan, China', 'HZ_HANLIN_ACADEMY': "Chang'an and Beijing, China",
    'HZ_KYUJANGGAK': 'Seoul, Korea', 'HZ_IWAKURA_MISSION': 'Yokohama, Japan, and the ports of the West',
    'HZ_AKADEMGORODOK': 'Novosibirsk, Siberia, Russia',
}


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in B]
    assert len(keys) == len(set(keys))
    techs = [b['tech'] for b in B]
    assert len(techs) == len(set(techs)), 'one wonder per technology'
    for b in B:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)

    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch PC (round 11 "Grandeur"): wonders of East and Central Asia, %d World Wonders '
          'and %d National Wonders. Generated by _work/gen_pc.py - do not edit by hand. -->'
          % (len([b for b in B if not b['nw']]), len([b for b in B if b['nw']])),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PC_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch PC (round 11). Generated by _work/gen_pc.py - do not edit by hand. -->',
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PC_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        pre = '%s; %s; ' % (b['era'].title(), PLACE[b['key']])
        icon, splash = pre + icon, pre + splash
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                               ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + (
            ' National Wonder splash; no readable text.' if b['nw'] else ' World Wonder splash; no readable text.'))))
    write(os.path.join(OUT, 'art_PC.tsv'), rows + [''])

    md = ['| name | Type | class | era | technology (cost col) | gate | cost | effect |',
          '|---|---|---|---|---|---|---|---|']
    for b in B:
        gate = ', '.join(x for x in (b.get('river') and 'river', b.get('water') and 'coast',
                                     b.get('pop') and 'pop > %d' % b['pop']) if x) or '-'
        md.append('| %s | BUILDING_%s | %s | %s | %s (%d) | %s | %d | %s |' % (
            b['name'], b['key'], 'NW' if b['nw'] else 'WW', b['era'].title(), b['tech_now'], b['cost_col'], gate,
            b['cost'], b['effect']))
    write(os.path.join(HERE, 'table_pc.md'), md + [''])

    print('PC: %d World Wonders, %d National Wonders written' % (
        len([b for b in B if not b['nw']]), len([b for b in B if b['nw']])))
    for b in B:
        if b.get('home') and b['tech_now'] != b['home']:
            print('FALLBACK: %s stands on %s until the plan holds %s' % (b['key'], b['tech'], b['home']))
    for b in B:
        print('%-36s %-34s cc%-4s cost %6d  pedia %3d words  strat %2d words' % (
            b['key'], b['tech_now'], b['cost_col'], b['cost'], len(T[b['key']][0].split()),
            len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
