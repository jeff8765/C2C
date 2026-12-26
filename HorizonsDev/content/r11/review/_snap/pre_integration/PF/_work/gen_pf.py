# -*- coding: ascii -*-
"""Generator for Horizons batch PF (round 11 "Grandeur", wonders of Europe): 20 World Wonders + 4 National Wonders.

    python gen_pf.py

ONE table (B, T, A below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_PF_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_PF_CIV4GameText.xml
  art_PF.tsv                      (icon + splash per wonder)
  _work\\table_pf.md               (the table of what was made, for notes_PF.md)
Edit here and re-run; never hand-edit the generated files. notes_PF.md is written by hand.

Prices (ROUND11_GUIDE 4.2) are read at RUN time: the technology's cost_col from content\\r11\\TECH_PLAN_R11.tsv (any
round; pack technologies), else content\\r7\\cost_columns.tsv (live core technologies); the house rule of
content\\r8\\cost_levels_r8.tsv at that cost_col (rule_WW for World Wonders, rule_NW for National Wonders).
A wonder whose true home is a round-11 DRAFT technology (key 'home') uses it only when TECH_PLAN_R11.tsv has a row of
round 11 for it; otherwise the live fallback 'tech' is used and one line 'FALLBACK: <home> -> <tech>' is printed.
"""
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
PLAN = os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')
COSTCOLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')


def read_tsv(path):
    if not os.path.exists(path):
        return []
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k)
                for r in csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE)]


PLAN_ROWS = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('type', '').startswith('TECH_'))
COST_COLS = dict((r['type'], r) for r in read_tsv(COSTCOLS) if r.get('type'))
LEVEL = {}
for _r in read_tsv(LEVELS):
    if _r.get('cost_col') and int(_r['cost_col']) not in LEVEL:
        LEVEL[int(_r['cost_col'])] = _r


def tech_of(b):
    """the technology the wonder is placed on: its draft home if the plan holds it (round 11), else the live tech"""
    h = b.get('home')
    if h:
        r = PLAN_ROWS.get(h)
        if r and r.get('round', '11') == '11' and r.get('cost_col'):
            return h
        print('FALLBACK: %s -> %s' % (h, b['tech']))
    return b['tech']


def cost_col_of(tech):
    r = PLAN_ROWS.get(tech)
    if r and r.get('cost_col'):
        return int(r['cost_col'])
    r = COST_COLS.get(tech)
    if r and r.get('cost_col'):
        return int(r['cost_col'])
    raise SystemExit('no cost_col for %s' % tech)


def cost_of(b):
    c = cost_col_of(b['ptech'])
    return int(LEVEL[c]['rule_NW' if b['nw'] else 'rule_WW']), c


EARTH = ['MAPCATEGORY_EARTH']

# Each entry: key (Type without BUILDING_), name, nw (True = National Wonder), tech (live), home (draft, optional),
# adv, sound, flav, gates and effects:
#   pop: iPrereqPopulation        water / river / power: bWater (+ iMinAreaSize 10) / bRiver / bPrereqPower
#   orb: PrereqOrBuildings        incity: PrereqInCityBuildings      bonusprod: BonusProductionModifiers (bonus, pct)
#   commerce (gold, research, culture, espionage)  yields (food, production, commerce)  cmod / ymod: percent modifiers
#   ints: plain integer tags (schema names)        specs: SpecialistCounts            gp: (great-people unit, points)
#   gbec: GlobalBuildingExtraCommerces             src: StateReligionCommerces (every state-religion building)
#   free: ExtraFreeBonuses (bonus, n)              props: PropertySource per turn     power: bPower 1 (provides power)
B = [
    # ------------------------------------------------------------------ Classical
    dict(key='HZ_TOWER_OF_HERCULES', name='Tower of Hercules', nw=False, era='Classical',
         tech='TECH_HZ_WIND_ROSE', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 3)], pop=3, water=True,
         orb=['BUILDING_LIGHTHOUSE', 'BUILDING_OCEAN_ADMINISTRATION'],
         commerce=(6, 0, 3, 0), ints=[('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 50)],
         gp=('UNIT_MERCHANT', 2), props=[('PROPERTY_TOURISM', 4)],
         # r11-rev-w2: iCoastalTradeRoutes was the core Great Lighthouse's own line (same gates too) - trimmed to a
         # local trade route + foreign trade (the Atlantic route to Gaul and Britain), DECISIONS_R11 10 (PF)
         effect='+1 trade route here, +50 percent foreign trade route yield here, gold 6 culture 3, Great Merchant 2; '
                'coastal, needs a Lighthouse'),
    dict(key='HZ_TRAJANS_BRIDGE', name="Trajan's Bridge", nw=False, era='Classical',
         tech='TECH_CONSTRUCTION', adv='ADVISOR_MILITARY', sound='AS2D_BUILD_AQUEDUCT',
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_MILITARY', 3)], pop=5, river=True,
         yields=(0, 5, 0), commerce=(0, 0, 3, 0), ints=[('iTradeRoutes', 1), ('iMilitaryProductionModifier', 20)],
         gp=('UNIT_GREAT_ENGINEER', 2), props=[('PROPERTY_TOURISM', 4)],
         effect='production 5, +20 percent military production, +1 trade route, culture 3, Great Engineer 2; river city'),
    # ------------------------------------------------------------------ Medieval
    dict(key='HZ_SAINT_SOPHIA_KYIV', name='Saint Sophia Cathedral of Kyiv', nw=False, era='Medieval',
         tech='TECH_ARCHITECTURE', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)], pop=5, bonusprod=[('BONUS_MARBLE', 100)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2)], src=(0, 0, 1, 0), gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 8)],
         effect='every building of the state religion +1 culture; culture 8, +2 happy, Great Prophet 2, education'),
    dict(key='HZ_WIELICZKA_SALT_MINE', name='Wieliczka Salt Mine', nw=False, era='Medieval',
         tech='TECH_HZ_MINE_DRAINAGE', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 4)], pop=5,
         commerce=(8, 0, 2, 0), free=[('BONUS_SALT', 2)], gp=('UNIT_MERCHANT', 2), props=[('PROPERTY_TOURISM', 6)],
         effect='two free Salt, gold 8, culture 2, Great Merchant 2'),
    dict(key='HZ_MALBORK_CASTLE', name='Malbork Castle', nw=False, era='Medieval',
         tech='TECH_HZ_CASTLE_BUILDING', adv='ADVISOR_MILITARY', sound='AS2D_BUILD_CASTLE',
         flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_GOLD', 3)], pop=5,
         orb=['BUILDING_CASTLE', 'BUILDING_STAR_FORT', 'BUILDING_IMPERIAL_FORTRESS'],
         commerce=(4, 0, 4, 0),
         ints=[('iHappiness', 1), ('iMilitaryProductionModifier', 25), ('iExperience', 3), ('iDefense', 50)],
         gp=('UNIT_GREAT_GENERAL', 2), props=[('PROPERTY_TOURISM', 6)],
         effect='+50 percent defence, units built here +3 experience, +25 percent military production, gold 4 culture 4'),
    # ------------------------------------------------------------------ Renaissance
    dict(key='HZ_SAINT_BASILS_CATHEDRAL', name="Saint Basil's Cathedral", nw=False, era='Renaissance',
         tech='TECH_DIVINE_RIGHT', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)], pop=7,
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 1)], gp=('UNIT_PROPHET', 2), props=[('PROPERTY_TOURISM', 10)],
         effect='culture 8, +1 happy, Great Prophet 2, many visitors'),
    dict(key='HZ_OFFICINA_PLANTINIANA', name='Officina Plantiniana', nw=False, era='Renaissance',
         tech='TECH_PRINTING_PRESS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 4)], pop=5,
         commerce=(0, 1, 3, 0), gbec=[('BUILDING_PRINTERS_WORKSHOP', (0, 1, 0, 0))], gp=('UNIT_SCIENTIST', 2),
         props=[('PROPERTY_EDUCATION', 10), ('PROPERTY_TOURISM', 2)],
         effect="every Printer's Workshop +1 research; research 1 culture 3, Great Scientist 2, education"),
    # ------------------------------------------------------------------ Industrial
    dict(key='HZ_SAGRADA_FAMILIA', name='Sagrada Familia', nw=False, era='Industrial',
         tech='TECH_ROMANTICISM', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 7)], pop=8, bonusprod=[('BONUS_STONE', 100)],
         commerce=(0, 0, 12, 0), ints=[('iHappiness', 3)], src=(0, 0, 1, 0), gp=('UNIT_ARTIST', 2),
         props=[('PROPERTY_TOURISM', 15)],
         effect='every building of the state religion +1 culture; culture 12, +3 happy, Great Artist 2, many visitors'),
    dict(key='HZ_KAISERSWERTH_DEACONESS_INSTITUTE', name='Kaiserswerth Deaconess Institute', nw=False,
         era='Industrial', tech='TECH_MODERN_SANITATION', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_RELIGION', 3)], pop=7,
         commerce=(0, 0, 2, 0), ints=[('iHealth', 1), ('iGlobalHealth', 1)], specs=[('SPECIALIST_DOCTOR', 1)],
         gp=('UNIT_DOCTOR', 2), props=[('PROPERTY_DISEASE', -20), ('PROPERTY_EDUCATION', 5)],
         effect='+1 health in every city, +1 health here, 1 Doctor, Great Doctor 2, less disease'),
    dict(key='HZ_CORINTH_CANAL', name='Corinth Canal', nw=False, era='Industrial',
         tech='TECH_CIVIL_ENGINEERING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
         flav=[('FLAVOR_GOLD', 9), ('FLAVOR_PRODUCTION', 3)], pop=7, water=True,
         commerce=(18, 0, 3, 0), ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25),
                                       ('iForeignTradeRouteModifier', 25)],
         gp=('UNIT_GREAT_ENGINEER', 2), props=[('PROPERTY_TOURISM', 6)],
         effect='+2 trade routes, +25 percent trade route yield (+25 foreign), gold 18, culture 3; coastal'),
    dict(key='HZ_MOSCOW_METRO', name='Moscow Metro', nw=False, era='Industrial',
         tech='TECH_MASS_TRANSIT', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_MUSEUM',
         flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_CULTURE', 6)], pop=13, power=False, prereqpower=True,
         incity=['BUILDING_SUBWAY_STATION'],
         ymod=(0, 0, 10), commerce=(0, 0, 10, 0), ints=[('iHappiness', 3)], gp=('UNIT_ARTIST', 2),
         props=[('PROPERTY_AIR_POLLUTION', -20), ('PROPERTY_TOURISM', 8)],
         effect='+3 happy, culture 10, +10 percent commerce, Great Artist 2, cleaner air; needs a Subway Station'),
    # ------------------------------------------------------------------ Atomic
    dict(key='HZ_COVENTRY_CATHEDRAL', name='Coventry Cathedral', nw=False, era='Atomic',
         tech='TECH_HZ_HUMAN_RIGHTS', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)], pop=8,
         commerce=(0, 0, 20, 0), ints=[('iGlobalWarWearinessModifier', -10), ('iHappiness', 3)],
         gp=('UNIT_ARTIST', 2), props=[('PROPERTY_TOURISM', 10)],
         effect='-10 percent war weariness in every city, culture 20, +3 happy, Great Artist 2'),
    dict(key='HZ_OBNINSK_NUCLEAR_POWER_PLANT', name='Obninsk Nuclear Power Plant', nw=False, era='Atomic',
         tech='TECH_NUCLEAR_POWER', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_PRODUCTION', 8), ('FLAVOR_SCIENCE', 5)], pop=7, river=True, power=True,
         yields=(0, 20, 0), ymod=(0, 5, 0), commerce=(0, 10, 0, 0), specs=[('SPECIALIST_ENGINEER', 2)],
         gp=('UNIT_GREAT_ENGINEER', 2),
         effect='provides power, production 20 +5 percent, research 10, 2 Engineers, Great Engineer 2; river city'),
    dict(key='HZ_STOKE_MANDEVILLE_GAMES', name='Stoke Mandeville Games', nw=False, era='Atomic',
         tech='TECH_MODERN_HEALTH_CARE', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 3)], pop=8,
         commerce=(0, 0, 5, 0), ints=[('iHealth', 3), ('iHappiness', 3)], specs=[('SPECIALIST_HZ_ATHLETE', 2)],
         gp=('UNIT_DOCTOR', 2), props=[('PROPERTY_TOURISM', 10)],
         effect='+3 health +3 happy, 2 Athletes, culture 5, Great Doctor 2'),
    dict(key='HZ_TALLINN_SONG_FESTIVAL_GROUNDS', name='Tallinn Song Festival Grounds', nw=False, era='Atomic',
         tech='TECH_MINORITY_RIGHTS', home='TECH_HZ_SELF_DETERMINATION', adv='ADVISOR_CULTURE',
         sound='AS2D_BUILD_THEATRE', flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_GROWTH', 4)], pop=10,
         commerce=(0, 0, 25, 0), cmod=(0, 0, 10, 0), ints=[('iHappiness', 3)], specs=[('SPECIALIST_ARTIST', 2)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 15)],
         effect='culture 25 +10 percent, +3 happy, 2 Artists, Great Artist 3'),
    dict(key='HZ_CHANNEL_TUNNEL', name='Channel Tunnel', nw=False, era='Atomic',
         tech='TECH_HZ_HIGH_SPEED_RAIL', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_GOLD', 9), ('FLAVOR_PRODUCTION', 4)], pop=12, water=True,
         yields=(0, 0, 15), commerce=(25, 0, 0, 0),
         ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25), ('iForeignTradeRouteModifier', 50)],
         gp=('UNIT_GREAT_ENGINEER', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='+2 trade routes, +25 percent trade route yield (+50 foreign), gold 25, commerce 15; coastal'),
    # ------------------------------------------------------------------ Information
    dict(key='HZ_DRESDEN_FRAUENKIRCHE', name='Dresden Frauenkirche', nw=False, era='Information',
         tech='TECH_DIGITIZATION', adv='ADVISOR_RELIGION', sound='AS2D_BUILD_CHRISTIAN',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)], pop=10, bonusprod=[('BONUS_STONE', 100)],
         commerce=(0, 0, 25, 0), ints=[('iHappiness', 3)], src=(1, 0, 0, 0), gp=('UNIT_PROPHET', 2),
         props=[('PROPERTY_TOURISM', 20)],
         effect='every building of the state religion +1 gold; culture 25, +3 happy, Great Prophet 2, many visitors'),
    dict(key='HZ_JOINT_EUROPEAN_TORUS', name='Joint European Torus', nw=False, era='Information',
         tech='TECH_CONTROLLED_PLASMA', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_ACCELERATOR',
         flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_PRODUCTION', 3)], pop=10, prereqpower=True,
         commerce=(0, 30, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         props=[('PROPERTY_EDUCATION', 15)],
         effect='research 30 +10 percent, 2 Scientists, Great Scientist 3, education; needs power'),
    dict(key='HZ_STASI_RECORDS_AGENCY', name='Stasi Records Agency', nw=False, era='Information',
         tech='TECH_HZ_DIGITAL_RIGHTS', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_LIBRARY',
         flav=[('FLAVOR_ESPIONAGE', 8), ('FLAVOR_CULTURE', 4)], pop=10,
         commerce=(0, 0, 10, 20), cmod=(0, 0, 0, 25), ints=[('iHappiness', 2), ('iEspionageDefense', 50)],
         gp=('UNIT_GREAT_SPY', 2), props=[('PROPERTY_CRIME', -20)],
         effect='+50 percent espionage defence, espionage 20 +25 percent, culture 10, +2 happy, less crime'),
    dict(key='HZ_VINDEBY_OFFSHORE_WIND_FARM', name='Vindeby Offshore Wind Farm', nw=False, era='Information',
         tech='TECH_RENEWABLE_ENERGY', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 9), ('FLAVOR_GROWTH', 3)], pop=7, water=True, power=True,
         yields=(0, 20, 0), gp=('UNIT_GREAT_ENGINEER', 2), specs=[('SPECIALIST_ENGINEER', 1)],
         props=[('PROPERTY_AIR_POLLUTION', -30)],
         effect='provides power, production 20, 1 Engineer, Great Engineer 2, much cleaner air; coastal'),
    # ------------------------------------------------------------------ National Wonders
    dict(key='HZ_GELATI_ACADEMY', name='Gelati Academy', nw=True, era='Medieval',
         tech='TECH_HZ_TRANSLATION_MOVEMENT', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY',
         flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_RELIGION', 3)], pop=5,
         commerce=(0, 3, 3, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 2),
         props=[('PROPERTY_EDUCATION', 15)],
         effect='research 3 +10 percent, culture 3, 1 Scientist, Great Scientist 2, education'),
    dict(key='HZ_SACRA_INFERMERIA', name='Sacra Infermeria', nw=True, era='Renaissance',
         tech='TECH_BATTLEFIELD_MEDICINE', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_MILITARY', 3)], pop=5, water=True,
         ints=[('iHealRateChange', 15), ('iHealth', 2)], specs=[('SPECIALIST_DOCTOR', 2)], gp=('UNIT_DOCTOR', 2),
         props=[('PROPERTY_DISEASE', -30)],
         effect='+2 health, units heal 15 percent faster here, 2 Doctors, Great Doctor 2, less disease; coastal'),
    dict(key='HZ_STOCKHOLMS_BANCO', name='Stockholms Banco', nw=True, era='Renaissance',
         tech='TECH_HZ_CENTRAL_BANKING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BANK',
         flav=[('FLAVOR_GOLD', 8)], pop=7, incity=['BUILDING_BANK'],
         commerce=(4, 0, 0, 0), cmod=(15, 0, 0, 0), specs=[('SPECIALIST_MERCHANT', 1)], gp=('UNIT_MERCHANT', 2),
         effect='gold 4 +15 percent, 1 Merchant, Great Merchant 2; needs a Bank'),
    dict(key='HZ_COPENHAGEN_INSTITUTE_FOR_THEORETICAL_PHYSICS',
         name='Copenhagen Institute for Theoretical Physics', nw=True, era='Atomic',
         tech='TECH_QUANTUM_PHYSICS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
         flav=[('FLAVOR_SCIENCE', 8)], pop=8,
         commerce=(0, 8, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         props=[('PROPERTY_EDUCATION', 15)],
         effect='research 8 +10 percent, 2 Scientists, Great Scientist 3, education'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy); sources in notes_PF.md
T = {}
T['HZ_TOWER_OF_HERCULES'] = (
    "On a rocky headland above the harbour of A Coruna in Galicia stands the oldest Roman lighthouse that still "
    "works. The Romans called the place Brigantium and raised the tower at the end of the first or the beginning of "
    "the second century AD, to guide ships along the Atlantic route between Iberia, Gaul and Britain. A dedication "
    "carved at its foot names the architect, Gaius Sevius Lupus of Aeminium, the modern Coimbra. Medieval legend made "
    "it the work of Hercules, who was said to have buried a slain giant beneath it. In the 1780s and 1790s the "
    "military engineer Eustaquio Giannini wrapped the Roman core in a new stone casing and gave it a lantern, and the "
    "tower, about 55 metres high, has lit the coast ever since. It became a World Heritage Site in 2009.",
    "The light of the Atlantic route: this city gains a trade route, richer trade with foreign partners, gold, "
    "culture and Great Merchant points. Build it in a harbour city that already has a Lighthouse.")
T['HZ_TRAJANS_BRIDGE'] = (
    "Between 103 and 105 AD the Roman army bridged the lower Danube below the Iron Gates, at Drobeta in what is now "
    "Romania, opposite Kladovo in Serbia. The emperor Trajan needed a permanent road into Dacia for his second war "
    "against King Decebalus, and his architect Apollodorus of Damascus built one: twenty masonry piers raised inside "
    "wooden caissons in a river some 800 metres wide, carrying a timber deck on great flat arches. For about a "
    "thousand years no longer arch bridge was built anywhere in the world. A relief on Trajan's Column in Rome shows "
    "it. After Trajan's death the deck was taken down, it is said for fear that raiders "
    "from the north would use it, but the stumps of a few piers still rise from the river at low water, and the "
    "remains of its bridgeheads stand on both banks.",
    "A bridge that carries armies and trade: production, faster training of military units, a trade route and Great "
    "Engineer points. It must stand in a city on a river.")
T['HZ_SAINT_SOPHIA_KYIV'] = (
    "Saint Sophia Cathedral was raised in Kyiv in the first half of the eleventh century as the mother church of Rus; "
    "the Primary Chronicle records its founding under Grand Prince Yaroslav the Wise in 1037, while other sources "
    "point to an earlier date. Built in brick and stone on the model of the churches of Constantinople, it was crowned by "
    "thirteen domes, and its interior holds one of the largest surviving ensembles of eleventh-century mosaics and "
    "frescoes, with Christ Pantocrator in the central dome. The cathedral was the seat of the metropolitans of Kyiv, "
    "the burial place of Yaroslav, and the home of the first known library of Rus, where chronicles were copied and "
    "kept. Its walls still bear thousands of medieval inscriptions and drawings left by priests and visitors. The cathedral, with the Kyiv Pechersk "
    "Lavra, became a World Heritage Site in 1990.",
    "A mother church for a whole land: every building of your state religion gives culture, and the city gains "
    "happiness, culture and Great Prophet points. Build it early in a city with marble to build it faster.")
T['HZ_WIELICZKA_SALT_MINE'] = (
    "Rock salt was mined at Wieliczka, south-east of Krakow, from the thirteenth century until commercial mining "
    "ended in 1996. Over seven centuries the miners cut a maze of shafts, galleries and chambers that runs for "
    "more than 280 kilometres and reaches a depth of 327 metres, and the salt they raised filled the treasury of the "
    "Polish kings. The miners also carved in the salt itself: statues, altars, chandeliers made from salt crystals, "
    "and underground chapels, the greatest dedicated to Saint Kinga, the thirteenth-century Hungarian princess whom "
    "the miners took as their patron. Visitors have toured the mine for centuries. In 1978 it was placed on the "
    "first UNESCO list of World Heritage Sites.",
    "A great salt mine: two free Salt for your empire, gold and Great Merchant points. Any city can build it.")
T['HZ_MALBORK_CASTLE'] = (
    "The knights of the Teutonic Order began their castle on the river Nogat in Prussia in the 1270s and called it "
    "Marienburg, the castle of Mary. In 1309 the Grand Master moved the seat of the Order there, and the fortress grew "
    "into the largest brick castle in the world: a high castle, a middle castle with the Grand Master's palace, and an "
    "outer ward, ringed by walls and moats. From Malbork the Order ruled a state that traded across the Baltic. After "
    "the Order's defeat at Grunwald in 1410 the castle held out against a Polish and Lithuanian siege, but in 1457 "
    "unpaid mercenaries handed it over to the King of Poland. Restored in the nineteenth century and again after "
    "heavy damage in 1945, it became a World Heritage Site in 1997.",
    "A great fortress: strong defence, experienced and quickly trained units, and Great General points. The city "
    "needs a Castle or a later fortress.")
T['HZ_SAINT_BASILS_CATHEDRAL'] = (
    "Ivan IV, the first Russian ruler crowned Tsar, took the Tatar city of Kazan in 1552 and gave thanks with a "
    "church on the square below the Kremlin in Moscow. Built between 1555 and 1561, it is officially the Cathedral of "
    "the Intercession of the Most Holy Mother of God: nine churches on one base, eight chapels around a central "
    "tower, each crowned by its own dome. The architect is remembered as Postnik Yakovlev, also called Barma; the "
    "story that the Tsar had him blinded so that he could never build anything as beautiful is a legend. Later in the "
    "century a chapel was added over the grave of the holy fool Vasily the Blessed, and the people of Moscow came to "
    "call the whole cathedral after him. Its domes received their bright colours in the following centuries.",
    "A thanksgiving church in many colours: culture, happiness, Great Prophet points and many visitors. Build it in "
    "a capital or another large city.")
T['HZ_OFFICINA_PLANTINIANA'] = (
    "Christophe Plantin, a French bookbinder, opened a printing house in Antwerp in 1555 and called it the Golden "
    "Compasses. It grew into the largest printing and publishing business of its age, with more than a dozen presses "
    "running at once. Its masterpiece was the Biblia Polyglotta of 1568 to 1573, eight volumes in Hebrew, Greek, "
    "Latin, Aramaic and Syriac, paid for by King Philip II of Spain and therefore also called the Biblia Regia. Plantin "
    "printed atlases, herbals and scholarly books for all of Europe, and after his death his son-in-law Jan Moretus "
    "and his descendants kept the house running for nearly three centuries. Their home and workshop on the "
    "Vrijdagmarkt, with its presses, type and archive, is now a museum and was the first museum placed on the World "
    "Heritage List, in 2005.",
    "A printing house that served a continent: every Printer's Workshop of your empire gives research, and the city "
    "gains culture, education and Great Scientist points.")
T['HZ_SAGRADA_FAMILIA'] = (
    "The Expiatory Temple of the Holy Family in Barcelona was begun on 19 March 1882 by a society of devotees of "
    "Saint Joseph, to a Gothic Revival design by Francisco de Paula del Villar. In 1883 the young Antoni Gaudi took "
    "over and turned it into something new: a forest of branching stone columns, towers shaped like spires of "
    "honeycomb, and facades that tell the Gospel in sculpture. Gaudi worked on it for the rest of his life and, in his "
    "last years, on nothing else; when he died in 1926 only the crypt, the apse and part of the Nativity facade "
    "stood. As an expiatory temple it has been built only from gifts and, later, visitors' tickets. Its Gaudi parts "
    "became a World Heritage Site in 2005, and in November 2010 the church was consecrated as a basilica.",
    "A temple built over generations: every building of your state religion gives culture, and the city gains "
    "happiness, culture, Great Artist points and many visitors. Stone speeds its construction.")
T['HZ_KAISERSWERTH_DEACONESS_INSTITUTE'] = (
    "On 13 October 1836 the Lutheran pastor Theodor Fliedner and his wife Friederike opened a small hospital and "
    "training house at Kaiserswerth on the Rhine, near Dusseldorf, and revived the old office of deaconess for "
    "unmarried Protestant women who wanted to nurse the sick. The first deaconess was Gertrud Reichardt, a "
    "physician's daughter. The young women learned nursing in the wards, teaching in an infant school and care of "
    "the poor, and were then sent wherever they were asked for. Florence Nightingale stayed at Kaiserswerth in 1850 "
    "and trained there in 1851, before she went to the Crimea. Deaconess houses on the Kaiserswerth model soon "
    "opened in Paris, Strasbourg, Utrecht and many other cities, and trained nurses became a profession across "
    "Europe.",
    "A school of nursing for every land: all your cities become healthier, and this city gains a Doctor slot, Great "
    "Doctor points and less disease.")
T['HZ_CORINTH_CANAL'] = (
    "The Isthmus of Corinth joins the Peloponnese to the Greek mainland, and for most of history ships either sailed "
    "the long and stormy way round the peninsula or were dragged across the neck of land on the Diolkos, a paved "
    "trackway of the sixth century BC whose remains lie beside the canal. The emperor Nero began a canal in AD 67 and "
    "broke the first ground himself, but the work stopped at his death. A modern company began again in "
    "1881 with the Hungarian engineers Istvan Turr and Bela Gerster; after it ran out of money a Greek company "
    "finished the work, and the canal opened in the summer of 1893. It is a straight cut of about 6.3 kilometres "
    "through solid rock, with sheer walls, and only 25 metres wide at the water.",
    "A shortcut between two seas: more and richer trade routes and much gold. The city must be on the coast.")
T['HZ_MOSCOW_METRO'] = (
    "The first line of the Moscow Metro opened on 15 May 1935: about eleven kilometres of track and thirteen "
    "stations between Sokolniki and Park Kultury, with a branch to Smolenskaya. Its planners meant the stations to be "
    "palaces for the people, and the halls were built with marble, granite, mosaics, bronze statues and chandeliers; "
    "stations such as Komsomolskaya and Mayakovskaya are counted among the most splendid public interiors of the "
    "century. During the Second World War the deep stations served as air-raid shelters for the city, and on 6 "
    "November 1941, with the front a short distance away, the anniversary meeting of the Revolution was held on the "
    "platform of Mayakovskaya. The network kept growing after the war and became one of the busiest in the world.",
    "Underground palaces for a great city: happiness, culture, more commerce, Great Artist points and cleaner air. "
    "The city needs power, a Subway Station and a large population.")
T['HZ_COVENTRY_CATHEDRAL'] = (
    "On the night of 14 November 1940 German bombers set the centre of Coventry on fire, and the medieval cathedral "
    "of Saint Michael burned with it. In the days that followed, its provost, Richard Howard, chose the words "
    "Father Forgive rather than revenge, and the ruins became a place of reconciliation; the words were later "
    "inscribed on the wall of the ruined chancel. A new cathedral, designed by Basil Spence, was built beside the "
    "shell between 1956 and 1962 and consecrated on 25 May 1962, with great works of modern art inside, among them a "
    "huge tapestry of Christ in glory. Benjamin Britten's War Requiem had its first performance there five days later. "
    "From the ruins grew a ministry of reconciliation that now links partner churches and centres in many "
    "countries.",
    "A cathedral of reconciliation: war weariness falls in all your cities, and the city gains culture, happiness and "
    "Great Artist points.")
T['HZ_OBNINSK_NUCLEAR_POWER_PLANT'] = (
    "At Obninsk, a research town south-west of Moscow, Soviet physicists and engineers built a small reactor called "
    "AM-1, for Atom Mirny, the peaceful atom. It went critical in May 1954 and on 27 June 1954 sent its first "
    "electricity into the grid, about five megawatts from a graphite-moderated, water-cooled core: the first nuclear "
    "power station in the world to supply a public grid. Its designers used it for decades as a test bed for later "
    "reactors and for making isotopes. The reactor was shut down on 29 April 2002 after nearly 48 years, and the "
    "station became a memorial and museum of nuclear power.",
    "The first atomic power station: it provides power, much production, research, Engineer slots and Great Engineer "
    "points. Build it in a city on a river.")
T['HZ_STOKE_MANDEVILLE_GAMES'] = (
    "In 1944 the neurosurgeon Ludwig Guttmann, a refugee from Nazi Germany, opened a spinal injuries unit at Stoke "
    "Mandeville Hospital in England, where patients with spinal cord injuries had usually been expected to die "
    "within a few years. Guttmann got them out of bed, into wheelchairs and into sport. On 29 July 1948, the opening "
    "day of the London Olympic Games, he held an archery contest on the hospital lawn for sixteen wheelchair "
    "athletes, fourteen men and two women, against a team from another home for the war-disabled. The Stoke "
    "Mandeville Games were held every year after that and became international in 1952. In 1960 they were held in "
    "Rome after the Olympics with about 400 athletes from 23 countries, the games now counted as the first "
    "Paralympics.",
    "Sport as medicine: health, happiness, Athlete slots, culture and Great Doctor points. Build it in a city with "
    "good hospitals.")
T['HZ_TALLINN_SONG_FESTIVAL_GROUNDS'] = (
    "Estonians held their first national song festival at Tartu in 1869, while the country was still ruled by the "
    "Russian Empire, and choral singing became the heart of the nation's culture. Since 1928 the festivals have met "
    "on a wide field below the hills of Tallinn. A great curved shell of a stage, built there in 1959 and first used "
    "by the festival of 1960, holds more than 15,000 singers and faces a slope that holds up to 100,000 listeners. In "
    "1988, under Soviet rule, Estonians gathered on the grounds night after night to sing patriotic songs; this "
    "Singing Revolution led, without war, to the restoration of Estonian independence in 1991. The "
    "song and dance celebration is on the UNESCO list of the intangible heritage of humanity.",
    "A field where a nation sings: much culture, happiness, Artist slots and Great Artist points. Build it in a large "
    "city with a rich culture.")
T['HZ_CHANNEL_TUNNEL'] = (
    "A French mining engineer, Albert Mathieu-Favier, proposed a tunnel under the Strait of Dover in 1802, and "
    "digging began and stopped more than once before the modern project. The tunnel was finally bored from both "
    "coasts from 1988, and the British and French crews broke through under the sea on 1 December 1990. Queen Elizabeth II and President Francois "
    "Mitterrand opened it on 6 May 1994. Two rail tunnels and a service tunnel run 50 kilometres from Folkestone to "
    "Coquelles near Calais, almost 38 of them under the sea bed, the longest undersea stretch of any tunnel in the "
    "world. Shuttle trains carry cars and lorries through it, and high-speed passenger trains link London with "
    "Paris and Brussels in a few hours.",
    "A railway under the sea: two trade routes, richer and more foreign trade, gold, commerce and Great Engineer "
    "points. The city must be on the coast.")
T['HZ_DRESDEN_FRAUENKIRCHE'] = (
    "The Lutheran Church of Our Lady in Dresden was built between 1726 and 1743 to the design of the city carpenter "
    "George Baehr, who died before it was finished. Its great stone dome, called the stone bell, crowned the "
    "skyline of the Saxon capital for two centuries. The church survived the firestorm of 13 and 14 February 1945 but "
    "collapsed on the morning of 15 February, and the heap of blackened stones was left as a memorial throughout the "
    "years of East Germany. After reunification the church was rebuilt from 1994 to 2005, largely from gifts; "
    "thousands of the original stones were measured, numbered and set back in their old places, and British donors "
    "gave the new golden orb and cross. It was consecrated again on 30 October 2005, with the Bishop of Coventry "
    "among the clergy.",
    "A church raised again from its own stones: every building of your state religion gives gold, and the city gains "
    "culture, happiness, Great Prophet points and many visitors.")
T['HZ_JOINT_EUROPEAN_TORUS'] = (
    "The Joint European Torus at Culham, near Oxford, was the largest and most powerful tokamak of its time, a "
    "doughnut-shaped vessel in which magnetic fields hold a plasma hotter than the centre of the Sun. Built by the "
    "nations of the European Atomic Energy Community, it made its first plasma in June 1983. In 1991 it became the "
    "first machine to release fusion energy from a mixture of deuterium and tritium, the fuel of a future power "
    "station; in 1997 it reached a record fusion power of 16 megawatts, and in 2021 it released 59 megajoules of "
    "fusion energy in a single five-second pulse. Its results guided the design of ITER, the international reactor "
    "in France. After forty years and more than 100,000 pulses, JET made its last plasma in December 2023.",
    "A great fusion laboratory: much research, Scientist slots, Great Scientist points and education. The city needs "
    "power and a large population.")
T['HZ_STASI_RECORDS_AGENCY'] = (
    "The Ministry for State Security of East Germany, the Stasi, kept files on millions of people. As the regime "
    "fell in December 1989 and January 1990, citizens occupied its offices, in Berlin on 15 January 1990, to stop the "
    "files from being destroyed. Reunited Germany then did something new: the Stasi Records Act, in force on 29 "
    "December 1991, gave every person the right to read the file kept on them, and an agency was set up to guard "
    "the archive and to open it. From 2 January 1992 people could see their files, and about seven million requests "
    "followed. The agency held some 111 kilometres of files and worked to piece together documents torn up in the "
    "last days. In June 2021 the archive passed to the German Federal Archives.",
    "An archive opened to the people: much stronger espionage defence, espionage, culture, happiness and less crime. "
    "Build it in a large city.")
T['HZ_VINDEBY_OFFSHORE_WIND_FARM'] = (
    "In 1991 Danish engineers set up eleven wind turbines of 450 kilowatts each in shallow water off Vindeby, on the "
    "coast of the island of Lolland. It was the first offshore wind farm in the world. The sea wind is stronger and "
    "steadier than the wind on land, and Vindeby showed that turbines could stand in salt water for decades and "
    "feed the grid. Over more than 25 years the farm produced about 243 gigawatt hours of electricity. It was taken "
    "down in 2017, when its turbines were small beside the giants that had followed it into the North Sea and the "
    "Baltic; most of its parts were recycled, and one turbine went to the Danish museum of energy.",
    "The first wind farm at sea: it provides power, much production, an Engineer slot, Great Engineer points and much "
    "cleaner air. The city must be on the coast.")
T['HZ_GELATI_ACADEMY'] = (
    "King David IV of Georgia, called the Builder, founded the monastery of Gelati near his capital Kutaisi in 1106, "
    "and his son Demetre I completed its church of the Nativity of the Virgin in 1130. David was buried in its gate. "
    "Beside the monastery he set up an academy and gathered there the best scholars of his kingdom, among them the "
    "philosopher Ioane Petritsi, who translated the Neoplatonist Proclus into Georgian and wrote commentaries on "
    "him. Gelati taught theology and philosophy together with the sciences of the age, and its scholars copied and "
    "translated Greek learning for a Georgian audience. Its mosaic of the Virgin and Child in the apse is one of the "
    "finest of its age. Gelati became a World Heritage Site in 1994.",
    "A royal academy: research, culture, a Scientist slot, Great Scientist points and education for one of your "
    "cities.")
T['HZ_SACRA_INFERMERIA'] = (
    "The Knights of Saint John were a nursing order before they were a military one, and when they built their new "
    "capital, Valletta, after the Great Siege of Malta, a hospital was among the first great buildings. The Sacra "
    "Infermeria was begun in 1574 near the harbour. Its Long Ward, more than 155 metres long, was one of the longest "
    "halls in Europe, and in an emergency the hospital could take in more than nine hundred patients. Knights took "
    "their turn in the wards, and the hospital became famous for its "
    "physicians and its school of anatomy and surgery. It served as a hospital until 1918 and is now the "
    "Mediterranean Conference Centre.",
    "A great hospital of the Order: health, faster healing of units in the city, Doctor slots, Great Doctor points "
    "and less disease. The city must be on the coast.")
T['HZ_STOCKHOLMS_BANCO'] = (
    "Stockholms Banco was a private bank chartered by the Swedish crown and opened in 1657 under its founder, the "
    "Riga-born merchant Johan Palmstruch. Swedish money was then made of copper, and a large payment in copper plate "
    "coins weighed many kilograms. In 1661 the bank began to issue credit notes, paper that could be exchanged for "
    "coin at the bank: the first banknotes in Europe. They proved so convenient that the bank printed far more of "
    "them than it could redeem, and when the holders came for their coins it failed and was wound up. Palmstruch was "
    "convicted of mismanagement. From its ruins the Swedish Parliament founded the Bank of the Estates of the Realm "
    "in 1668, today's Riksbank, the oldest central bank in the world.",
    "The bank of the first banknotes: gold and a gold bonus, a Merchant slot and Great Merchant points. The city "
    "needs a Bank.")
T['HZ_COPENHAGEN_INSTITUTE_FOR_THEORETICAL_PHYSICS'] = (
    "The University of Copenhagen's Institute for Theoretical Physics opened on 3 March 1921 in a new building on "
    "Blegdamsvej, with Niels Bohr as its first director and money from the Carlsberg Foundation. In the 1920s it "
    "became the meeting place of the young physicists who created quantum mechanics: Werner Heisenberg, Bohr's "
    "assistant in Copenhagen, developed his uncertainty principle in February 1927, and the way Bohr and his circle "
    "read the new theory is still called the Copenhagen interpretation. Between 1921 and 1961 more than 400 "
    "researchers from 35 countries spent a month or more at the institute. After 1933 Bohr gave refugee scientists "
    "driven out of Germany temporary posts and support there. On what "
    "would have been his 80th birthday, in 1965, it was renamed the Niels Bohr Institute.",
    "A house of the new physics: research and a research bonus, Scientist slots, Great Scientist points and "
    "education.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_TOWER_OF_HERCULES'] = (
    "A tall square stone tower with a lantern on top standing on a rocky headland, a beam of light over the sea.",
    "A tall square grey stone lighthouse on a wind-swept green headland above the Atlantic at dusk, its lantern lit "
    "and a beam sweeping over rough waves; a Roman merchant ship with a square sail heads for the harbour below.",
    "Granite grey, sea green, warm lantern gold; strong, old.")
A['HZ_TRAJANS_BRIDGE'] = (
    "A long bridge of timber arches on tall stone piers over a wide river.",
    "A very long bridge across a broad river in a gorge: twenty tall stone piers carry flat wooden arches and a "
    "timber deck; Roman legionaries with standards march across; a stone gateway stands at the near bank.",
    "River blue, warm stone, timber brown; ambitious, Roman.")
A['HZ_SAINT_SOPHIA_KYIV'] = (
    "A white church with many green and gold domes of different sizes.",
    "A white Byzantine-style cathedral crowned by a cluster of green domes with gold tops, seen from a tree-lined "
    "square; inside glimpse through an open door a golden mosaic of Christ in the dome.",
    "White, pale green, gold mosaic; serene, sacred.")
A['HZ_WIELICZKA_SALT_MINE'] = (
    "An underground chapel carved from grey salt with a crystal chandelier.",
    "A vast underground chapel carved entirely from grey-green rock salt: salt reliefs on the walls, a salt altar, "
    "chandeliers made of salt crystals glowing; a few miners with lamps stand at the far end.",
    "Salt grey-green, warm lamp light; quiet, subterranean.")
A['HZ_MALBORK_CASTLE'] = (
    "A huge red brick castle with tall towers reflected in a river.",
    "A vast red brick Gothic castle of the Teutonic knights beside a slow river: high walls, steep roofs, a tall "
    "square tower and a moat; knights in white cloaks with black crosses ride over the bridge.",
    "Brick red, slate grey, white cloaks; stern, mighty.")
A['HZ_SAINT_BASILS_CATHEDRAL'] = (
    "A cluster of onion domes, each striped and patterned in a different bright colour.",
    "A church of nine towers on a snowy square, its onion domes swirled and striped in red, green, gold and blue "
    "around a tall central tent roof; a crowd in fur hats under a winter sky.",
    "Red brick, bright stripes, snow white; festive, unique.")
A['HZ_OFFICINA_PLANTINIANA'] = (
    "A wooden printing press with a sheet of printed paper, a golden pair of compasses above it.",
    "A Renaissance printing workshop with dark wooden presses in a row, printers pulling the bar, sheets hanging "
    "to dry, a golden compasses sign above the door; a courtyard with ivy beyond the windows.",
    "Dark oak, paper cream, gold; busy, learned.")
A['HZ_SAGRADA_FAMILIA'] = (
    "A cluster of tall, slender, honeycomb-like stone spires.",
    "A huge church of tall slender spires like stone honeycombs with coloured tops, cranes still standing beside "
    "them; a richly sculpted facade full of figures, a bright Mediterranean sky.",
    "Sand stone, sky blue, mosaic colours; organic, soaring.")
A['HZ_KAISERSWERTH_DEACONESS_INSTITUTE'] = (
    "A nurse's white cap and a blue apron folded beside a small cross.",
    "A plain nineteenth-century hospital house on the bank of the Rhine; young women in blue dresses and white caps "
    "carry linen and lead children through the garden; a riverboat passes.",
    "Blue, white, green garden; kind, orderly.")
A['HZ_CORINTH_CANAL'] = (
    "A very narrow straight canal between two sheer cliffs, a ship far below.",
    "A view down a straight, narrow canal cut through sheer tawny rock walls, a steamer far below on blue-green "
    "water, a high bridge spanning the cut; the sea opens at the far end.",
    "Ochre rock, turquoise water; dramatic, precise.")
A['HZ_MOSCOW_METRO'] = (
    "A vaulted underground station hall with chandeliers and an arriving train.",
    "A grand underground station hall: marble arches, mosaics on the ceiling, glittering chandeliers, a train "
    "pulling in along the platform and crowds of passengers in 1930s coats.",
    "Marble white, bronze, mosaic gold; palatial.")
A['HZ_COVENTRY_CATHEDRAL'] = (
    "A simple cross of charred timber standing in a roofless ruined church.",
    "The red sandstone shell of a bombed Gothic church open to the sky, a cross of two charred beams at its east "
    "end; beside it a modern cathedral with a tall glass screen engraved with angels.",
    "Red sandstone, charcoal, pale glass; solemn, hopeful.")
A['HZ_OBNINSK_NUCLEAR_POWER_PLANT'] = (
    "A modest brick building with a single tall chimney and a glowing atom symbol.",
    "A modest 1950s power station building of brick and glass among birch trees, a tall chimney, power lines "
    "running away across the fields; engineers in white coats on the steps.",
    "Brick, birch white, electric blue; quiet pioneering.")
A['HZ_STOKE_MANDEVILLE_GAMES'] = (
    "An archer in a wheelchair drawing a bow.",
    "A sunny hospital lawn in 1948: archers in wheelchairs draw their bows at round targets, nurses and doctors "
    "watch, bunting on a pavilion; a brick hospital behind.",
    "Lawn green, white, target red and gold; determined, joyful.")
A['HZ_TALLINN_SONG_FESTIVAL_GROUNDS'] = (
    "A great curved stage shell full of singers.",
    "A huge curved concrete stage shell at the foot of a grassy slope packed with tens of thousands of people; a "
    "choir of thousands in folk costume sings under a summer evening sky.",
    "Grass green, folk-costume colours, evening blue; uplifting.")
A['HZ_CHANNEL_TUNNEL'] = (
    "A round tunnel mouth with a sleek high-speed train coming out.",
    "A sleek high-speed train racing out of a round concrete tunnel portal beneath chalk cliffs; a cutaway below "
    "the sea surface shows the twin tunnels running under the strait.",
    "Concrete grey, chalk white, sea blue; modern, swift.")
A['HZ_DRESDEN_FRAUENKIRCHE'] = (
    "A tall bell-shaped stone dome with a golden cross on top.",
    "A pale sandstone baroque church with a tall bell-shaped dome topped by a golden orb and cross, darker old "
    "stones mixed with light new ones in its walls; the river and city behind at evening.",
    "Pale sandstone with dark patches, gold, evening sky; renewal.")
A['HZ_JOINT_EUROPEAN_TORUS'] = (
    "A large doughnut-shaped machine with a pink glowing ring of plasma inside.",
    "Inside the vacuum vessel of a giant doughnut-shaped fusion machine: curved metal walls lined with tiles and a "
    "faint pink-violet ring of plasma glowing round the torus.",
    "Steel, pink-violet glow; technical, wondrous.")
A['HZ_STASI_RECORDS_AGENCY'] = (
    "An open file folder in front of long rows of archive shelves.",
    "An endless archive of grey metal shelves full of brown files under fluorescent light; at a reading table an "
    "ordinary person opens a thick file about themselves.",
    "Grey, file brown, cold light; sober, honest.")
A['HZ_VINDEBY_OFFSHORE_WIND_FARM'] = (
    "Three white wind turbines standing in the sea.",
    "Eleven white wind turbines in two rows standing in a calm shallow sea off a flat green island coast, their "
    "rotors turning in a steady breeze; a small service boat beside one tower.",
    "White, sea blue, pale green; clean, calm.")
A['HZ_GELATI_ACADEMY'] = (
    "A stone church with a cone-shaped dome beside an open book.",
    "A medieval Georgian monastery of golden stone on a wooded hillside, a cone-roofed church and a long academy "
    "hall; scholars in robes read in an arcade.",
    "Golden stone, forest green; contemplative.")
A['HZ_SACRA_INFERMERIA'] = (
    "A white eight-pointed cross over a long hospital hall.",
    "A very long vaulted hospital ward of honey-coloured limestone with rows of curtained beds; knights in black "
    "robes with white eight-pointed crosses tend the sick; a harbour through a window.",
    "Honey limestone, black and white; caring, grand.")
A['HZ_STOCKHOLMS_BANCO'] = (
    "A sheet of old paper money beside a heavy square copper plate coin.",
    "A seventeenth-century bank counter: a clerk hands a printed and sealed paper note across the table while "
    "porters carry heavy square copper plates away; the customer looks delighted.",
    "Copper, parchment cream, dark wood; clever.")
A['HZ_COPENHAGEN_INSTITUTE_FOR_THEORETICAL_PHYSICS'] = (
    "A blackboard covered with equations beside a simple atom of rings.",
    "A plain lecture room in the 1920s with a blackboard full of equations; young physicists argue around a table "
    "under a tall window; a red brick institute building seen outside.",
    "Chalk white, blackboard green, brick; lively thought.")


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
    b['ptech'] = tech_of(b)
    b['cost'], b['cost_col'] = cost_of(b)
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    L.append(tagline(3, 'iMaxPlayerInstances' if b['nw'] else 'iMaxGlobalInstances', 1))
    L.append('\t\t\t<MapCategoryTypes>')
    for c in EARTH:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'fVisibilityPriority', 1), tagline(3, 'PrereqTech', b['ptech'])]
    if b.get('pop'):
        L.append(tagline(3, 'iPrereqPopulation', b['pop']))
    if b.get('water'):
        L += [tagline(3, 'bWater', 1), tagline(3, 'iMinAreaSize', 10)]
    if b.get('river'):
        L.append(tagline(3, 'bRiver', 1))
    if b.get('prereqpower'):
        L.append(tagline(3, 'bPrereqPower', 1))
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        for x in b['incity']:
            L.append(tagline(4, 'BuildingType', x))
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('orb'):
        L.append('\t\t\t<PrereqOrBuildings>')
        for x in b['orb']:
            L.append(tagline(4, 'BuildingType', x))
        L.append('\t\t\t</PrereqOrBuildings>')
    L.append(tagline(3, 'iCost', b['cost']))
    rat = (1, 0, 0, 2) if b['nw'] else (2, 0, 1, 3)
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     rat):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 100))
    if b.get('bonusprod'):
        L.append('\t\t\t<BonusProductionModifiers>')
        for bn, n in b['bonusprod']:
            L += ['\t\t\t\t<BonusProductionModifier>', tagline(5, 'BonusType', bn),
                  tagline(5, 'iProductonModifier', n), '\t\t\t\t</BonusProductionModifier>']
        L.append('\t\t\t</BonusProductionModifiers>')
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    if b.get('power'):
        L.append(tagline(3, 'bPower', 1))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', b['ymod'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
        if not b['nw'] and b['commerce'][2] > 0:
            L += vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000, 0))
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('src'):
        L += vec('StateReligionCommerces', 'iCommerce', b['src'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            for c in trim(cs):
                L.append(tagline(6, 'iCommerce', c))
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    if b.get('free'):
        L.append('\t\t\t<ExtraFreeBonuses>')
        for bn, n in b['free']:
            L += ['\t\t\t\t<ExtraFreeBonus>', tagline(5, 'FreeBonus', bn), tagline(5, 'iNumFreeBonuses', n),
                  '\t\t\t\t</ExtraFreeBonus>']
        L.append('\t\t\t</ExtraFreeBonuses>')
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    L.append(tagline(3, 'iAsset', 4 if b['nw'] else 10))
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


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in B]
    assert len(keys) == len(set(keys))
    for b in B:
        assert b['key'] in T and b['key'] in A, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)

    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch PF (round 11 "Grandeur"): wonders of Europe, %d World Wonders and %d National '
          'Wonders. Generated by _work/gen_pf.py - do not edit by hand. -->'
          % (sum(1 for b in B if not b['nw']), sum(1 for b in B if b['nw'])),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_PF_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PF_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        kind = 'National Wonder' if b['nw'] else 'World Wonder'
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                               ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + ' %s splash; no readable text.' % kind)))
    write(os.path.join(OUT, 'art_PF.tsv'), rows + [''])

    md = ['| name | Type | class | era | technology (cost col) | cost | effect |', '|---|---|---|---|---|---|---|']
    for b in B:
        md.append('| %s | BUILDING_%s | %s | %s | %s (%d) | %d | %s |' % (
            b['name'], b['key'], 'NW' if b['nw'] else 'WW', b['era'], b['ptech'], b['cost_col'], b['cost'],
            b['effect']))
    write(os.path.join(HERE, 'table_pf.md'), md + [''])

    print('PF: %d wonders written' % len(B))
    for b in B:
        print('%-50s %-30s col %3d cost %6d  pedia %3d words  strat %2d words' % (
            b['key'], b['ptech'], b['cost_col'], b['cost'], len(T[b['key']][0].split()),
            len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
