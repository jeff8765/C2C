# -*- coding: ascii -*-
"""Generator for Horizons batch KB (round 12 "Worldwright", Act I): the great works of the land - 24 World Wonders,
6 National Wonders and the 17 hidden marker buildings they require (CONTENT_PLAN_R12 C; plan\\wonders.tsv,
markers.tsv, feeds.tsv). Model: staging\\PA\\_work\\gen_pa.py (round 11); markers: round 8's marker pattern
(content\\r8\\ENGINE_FACTS_R8_ENDGAME.md 8b; staging\\DF).

    python gen_kb.py           write everything (below)
    python gen_kb.py --check   write nothing; check Types, text keys, ASCII, costs, values, texts (exit 1 on a fault)

ONE data block (ITEMS, MARKERS, T, H, A, PLACE below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_KB_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_KB_CIV4GameText.xml
  art_KB.tsv and _work\\art_KB.tsv         (the same picture requests: icon + splash per wonder, marker icons)
  _work\\table_KB.tsv                      (the final table, one row per item: what was made)
  _work\\markers_for_KP.tsv                (marker Type, scope, counter, threshold, feeds - for batch KP)
Never hand-edit the generated files. notes_KB.md, factcheck_KB.md and model_flags_KB.tsv are written by hand.

Technology, column and cost column: content\\r12\\TECH_PLAN_R12.tsv (the weave's plan, every pack technology of rounds
7-12) and content\\r7\\cost_columns.tsv (live technologies); the era of a live technology from the installed refs.
Cost: house rule at the cost column (content\\r8\\cost_levels_r8.tsv: rule_WW x6, rule_NW x2).
Value: tools\\wonder_rebalance.py's model (imported read-only) against content\\balance\\era_targets.tsv.
"""
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order)

BATCH = 'KB'
EARTH = ['MAPCATEGORY_EARTH']
ALL_MAPS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
            'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC']
DESERT = ['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB']
COASTS = ['TERRAIN_COAST', 'TERRAIN_COAST_TROPICAL', 'TERRAIN_COAST_POLAR']


def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
LIVE_TYPES = set(REFS['types'])
LIVE_KEYS = set(REFS['text_keys'])
PLAN12 = dict((r['type'], r) for r in read_tsv(os.path.join(HZ, 'content', 'r12', 'TECH_PLAN_R12.tsv')))
COSTCOL = dict((r['type'], int(float(r['cost_col'])))
               for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')) if r.get('cost_col'))
RULES = {}
for _r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if _r.get('rule_WW') and _r.get('rule_NW'):
        RULES[int(_r['cost_col'])] = {'WW': int(_r['rule_WW']), 'NW': int(_r['rule_NW'])}
TARGETS = dict((r['era'], float(r['core_median']))
               for r in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))
PLANW = dict((r['type'], r) for r in read_tsv(os.path.join(HZ, 'content', 'r12', 'plan', 'wonders.tsv')))
PLANM = read_tsv(os.path.join(HZ, 'content', 'r12', 'plan', 'markers.tsv'))
FEEDS = read_tsv(os.path.join(HZ, 'content', 'r12', 'plan', 'feeds.tsv'))
KT_TYPES = set(r['type'] for r in read_tsv(os.path.join(HZ, 'content', 'r12', 'plan', 'tech_types_KT.tsv')))


def resolve(tech):
    """(live column, era, cost column, source) of a technology"""
    p = PLAN12.get(tech)
    if p and p.get('cost_col'):
        return int(p['x_new']), 'C2C_ERA_' + p['era'].upper(), int(float(p['cost_col'])), 'plan r%s' % p.get('round', '')
    info = REFS['techs'][tech]
    return info['gx'], info['era'], COSTCOL[tech], 'live'


# ------------------------------------------------------------------ THE MARKERS (plan\markers.tsv; Types fixed by the plan)
# code, Type, scope, counter, threshold, play-term name (what the engine prints after "Requires ")
MARKERS = [
    ('CH3', 'BUILDING_HZ_MARK_CHANNELS_3', 'city', 'CH', 3, "3 channel segments in this city's radius"),
    ('CH6', 'BUILDING_HZ_MARK_CHANNELS_6', 'city', 'CH', 6, "6 channel segments in this city's radius"),
    ('CN2', 'BUILDING_HZ_MARK_CANAL_2', 'city', 'CN', 2, "2 canal tiles in this city's radius"),
    ('CN4', 'BUILDING_HZ_MARK_CANAL_4', 'city', 'CN', 4, "4 canal tiles in this city's radius"),
    ('RC3', 'BUILDING_HZ_MARK_RECLAIMED_3', 'city', 'RC', 3, "3 reclaimed plots in this city's radius"),
    ('RC6', 'BUILDING_HZ_MARK_RECLAIMED_6', 'city', 'RC', 6, "6 reclaimed plots in this city's radius"),
    ('RS1', 'BUILDING_HZ_MARK_RESERVOIR_1', 'city', 'RS', 1, "1 reservoir plot in this city's radius"),
    ('RS2', 'BUILDING_HZ_MARK_RESERVOIR_2', 'city', 'RS', 2, "2 reservoir plots in this city's radius"),
    ('LV2', 'BUILDING_HZ_MARK_LEVELLED_2', 'city', 'LV', 2, "2 levelled hills in this city's radius"),
    ('EM_CH12', 'BUILDING_HZ_MARK_EMPIRE_CHANNELS_12', 'empire', 'CH', 12, '12 channel segments in your empire'),
    ('EM_CH30', 'BUILDING_HZ_MARK_EMPIRE_CHANNELS_30', 'empire', 'CH', 30, '30 channel segments in your empire'),
    ('EM_CN4', 'BUILDING_HZ_MARK_EMPIRE_CANAL_4', 'empire', 'CN', 4, '4 canal tiles in your empire'),
    ('EM_CN10', 'BUILDING_HZ_MARK_EMPIRE_CANAL_10', 'empire', 'CN', 10, '10 canal tiles in your empire'),
    ('EM_RC8', 'BUILDING_HZ_MARK_EMPIRE_RECLAIMED_8', 'empire', 'RC', 8, '8 reclaimed plots in your empire'),
    ('EM_RC20', 'BUILDING_HZ_MARK_EMPIRE_RECLAIMED_20', 'empire', 'RC', 20, '20 reclaimed plots in your empire'),
    ('EM_RS3', 'BUILDING_HZ_MARK_EMPIRE_RESERVOIR_3', 'empire', 'RS', 3, '3 reservoir plots in your empire'),
    ('EM_RS8', 'BUILDING_HZ_MARK_EMPIRE_RESERVOIR_8', 'empire', 'RS', 8, '8 reservoir plots in your empire'),
]
MK = dict((m[0], m) for m in MARKERS)
# what makes each counter (the work, the counting rule) - for the marker texts and the wonders' help lines
COUNTER = {
    'CH': ('channel segments', 'Dig Channel',
           'Every river edge dug with Dig Channel counts once, in the city whose radius holds it'),
    'CN': ('canal tiles', 'Cut Barge Canal or Cut Ship Canal',
           'Every plot holding a Barge Canal or a Ship Canal counts once'),
    'RC': ('reclaimed plots', 'Empolder or Land Fill',
           'Every water plot turned into land by Empolder or Land Fill counts once'),
    'RS': ('reservoir plots', 'Flood Reservoir',
           'Every plot flooded by Flood Reservoir counts once'),
    'LV': ('levelled hills', 'Cut and Fill', 'Every hill made flat by Cut and Fill counts once'),
}

# ------------------------------------------------------------------ THE WONDERS
# key (Type without BUILDING_), name, cls WW | NW, tech, adv, flav, req: (op, [marker codes]) op 'and' | 'or',
# effects: commerce (gold, research, culture, espionage), yields (food, production, commerce), ymod / cmod percent,
#   ints: plain integer tags, gp: (unit, points), river / water: gates, terrain: PrereqOrTerrain list,
#   riverplot: RiverPlotYieldChanges, tyc: [(terrains, (f, p, c))] TerrainYieldChanges, gbec: [(building, gold)],
#   domprod: [(domain, percent)], fresh: bProvidesFreshWater; effect: the one-line effect for the table
GP_ENG, GP_MER, GP_SCI = 'UNIT_GREAT_ENGINEER', 'UNIT_MERCHANT', 'UNIT_SCIENTIST'
ITEMS = [
    # ---------------------------------------------------------- Ancient
    dict(key='HZ_BAHR_YUSSEF', name='Bahr Yussef', cls='WW', tech='TECH_IRRIGATION', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_PRODUCTION', 2)], req=('and', ['CH3']),
         yields=(4, 0, 0), riverplot=(1, 0, 0), ints=[('iHealth', 2), ('iFoodKept', 10)], gp=(GP_ENG, 3),
         effect='food 4, river plots +1 food, +2 health, 10 percent food kept, Great Engineer 3'),
    dict(key='HZ_SENNACHERIBS_CANAL', name="Sennacherib's Canal", cls='WW', tech='TECH_PLUMBING', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_CULTURE', 4)], req=('and', ['CH6']), fresh=True,
         yields=(0, 6, 0), riverplot=(0, 0, 2), commerce=(0, 0, 5, 0), ints=[('iHealth', 3)],
         effect='provides fresh water, production 6, river plots +2 commerce, +3 health, culture 5'),
    dict(key='HZ_MARIB_DAM', name='Marib Dam', cls='WW', tech='TECH_HZ_EARTHEN_DAMS', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_GOLD', 3)], req=('and', ['RS1']),
         tyc=[(['TERRAIN_LAKE_SHORE'], (2, 0, 0)), (['TERRAIN_LAKE'], (1, 0, 0))], ymod=(25, 0, 0),
         yields=(4, 0, 0), ints=[('iHealth', 2), ('iTradeRoutes', 1)],
         effect='food 4, Lake Shore +2 food, Lake +1 food, +25 percent food, +2 health, +1 trade route'),
    # ---------------------------------------------------------- Classical
    dict(key='HZ_ZHENGGUO_CANAL', name='Zhengguo Canal', cls='WW', tech='TECH_HZ_DIVERSION_WEIRS',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_PRODUCTION', 5)], req=('and', ['EM_CH12']),
         river=True, riverplot=(2, 0, 0), ymod=(0, 20, 0), commerce=(6, 0, 0, 0), gp=(GP_ENG, 3),
         effect='river plots +2 food, +20 percent production, gold 6, Great Engineer 3; river'),
    dict(key='HZ_CANAL_OF_THE_PHARAOHS', name='Canal of the Pharaohs', cls='WW', tech='TECH_HZ_ARTIFICIAL_HARBORS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 9)], req=('and', ['CN2']), water=True,
         commerce=(8, 0, 3, 0), ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 50)],
         effect='+2 trade routes, +50 percent trade route yield, gold 8, culture 3; coast'),
    # ---------------------------------------------------------- Medieval
    dict(key='HZ_HOHOKAM_CANALS', name='Hohokam Canals', cls='WW', tech='TECH_CROP_ROTATION', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9)], req=('and', ['CH6']), terrain=DESERT,
         tyc=[(DESERT, (1, 0, 0))], riverplot=(1, 0, 0), ints=[('iHealth', 3)],
         effect='Desert, Dunes and Scrub +1 food, river plots +1 food, +3 health; desert vicinity'),
    dict(key='HZ_DIKE_OF_NEZAHUALCOYOTL', name='Dike of Nezahualcoyotl', cls='WW', tech='TECH_HZ_DIKES_AND_SLUICES',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_CULTURE', 5)], req=('or', ['RC3', 'RS1']),
         tyc=[(['TERRAIN_MARSH', 'TERRAIN_LAKE_SHORE'], (1, 0, 0))], commerce=(0, 0, 6, 0), ints=[('iHealth', 2)],
         yields=(3, 0, 0),
         effect='food 3, Marsh and Lake Shore +1 food, +2 health, culture 6'),
    dict(key='HZ_NAVIGLIO_GRANDE', name='Naviglio Grande', cls='WW', tech='TECH_HZ_FLASH_LOCKS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 6), ('FLAVOR_PRODUCTION', 6)], req=('and', ['CN2']),
         yields=(0, 6, 0), ymod=(0, 15, 0), riverplot=(0, 0, 1), ints=[('iTradeRoutes', 2)],
         effect='+2 trade routes, production 6 +15 percent, river plots +1 commerce'),
    dict(key='HZ_WESTFRIESE_OMRINGDIJK', name='Westfriese Omringdijk', cls='WW', tech='TECH_HZ_FRONTIER_SETTLEMENT',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_PRODUCTION', 3)], req=('and', ['RC6']),
         tyc=[(['TERRAIN_MARSH'], (1, 1, 1))], ints=[('iHealth', 3), ('iMaintenanceModifier', -20)], gp=(GP_ENG, 2),
         effect='Marsh +1 food +1 production +1 commerce, +3 health, -20 percent maintenance, Great Engineer 2'),
    dict(key='HZ_BEEMSTER_POLDER', name='Beemster Polder', cls='WW', tech='TECH_HZ_WINDMILL_DRAINAGE',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_GOLD', 6)], req=('and', ['RC3', 'EM_RC8']),
         tyc=[(['TERRAIN_MARSH'], (2, 0, 1))], commerce=(6, 0, 0, 0), cmod=(10, 0, 0, 0), gp=(GP_MER, 2),
         effect='Marsh +2 food +1 commerce, gold 6 +10 percent, Great Merchant 2'),
    # ---------------------------------------------------------- Renaissance
    dict(key='HZ_BEDFORD_LEVEL', name='Bedford Level', cls='WW', tech='TECH_HZ_RIVER_HYDRAULICS', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9)], req=('and', ['CH6', 'RC3']),
         riverplot=(1, 0, 0), tyc=[(['TERRAIN_MARSH'], (2, 0, 0))], ymod=(15, 0, 0),
         effect='river plots +1 food, Marsh +2 food, +15 percent food'),
    dict(key='HZ_UPPER_RHINE_CORRECTION', name='The Upper Rhine Correction', cls='WW', tech='TECH_HZ_RIVER_REGULATION',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 6), ('FLAVOR_GROWTH', 5)], req=('and', ['CH6', 'EM_CH12']),
         river=True, riverplot=(0, 0, 2), ints=[('iHealth', 2), ('iTradeRoutes', 2)],
         effect='river plots +2 commerce, +2 health, +2 trade routes; river'),
    # ---------------------------------------------------------- Industrial
    dict(key='HZ_MANCHESTER_SHIP_CANAL', name='Manchester Ship Canal', cls='WW', tech='TECH_HZ_STEAM_DREDGING',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 5)], req=('and', ['CN2']),
         ymod=(0, 20, 0), ints=[('iTradeRoutes', 3), ('iTradeRouteModifier', 50)],
         effect='+3 trade routes, +50 percent trade route yield, +20 percent production'),
    dict(key='HZ_KIEL_CANAL', name='Kiel Canal', cls='WW', tech='TECH_HZ_SHIP_CANALS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 7), ('FLAVOR_MILITARY', 3)], req=('and', ['CN4']), water=True,
         commerce=(22, 0, 0, 0), ints=[('iTradeRoutes', 3)], domprod=[('DOMAIN_SEA', 25)],
         effect='+3 trade routes, gold 22, ships built 25 percent faster; coast'),
    dict(key='HZ_GEZIRA_SCHEME', name='Gezira Scheme', cls='WW', tech='TECH_HZ_PERENNIAL_IRRIGATION',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_GOLD', 4)], req=('and', ['CH6', 'RS1']),
         river=True, riverplot=(2, 0, 0), ymod=(25, 0, 0), commerce=(18, 0, 0, 0), gp=(GP_ENG, 2),
         effect='river plots +2 food, +25 percent food, gold 18, Great Engineer 2; river'),
    # ---------------------------------------------------------- Atomic
    dict(key='HZ_ASWAN_HIGH_DAM', name='Aswan High Dam', cls='WW', tech='TECH_HZ_SOIL_MECHANICS', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 9), ('FLAVOR_PRODUCTION', 3)], req=('and', ['RS2']), river=True,
         yields=(12, 0, 0), ymod=(20, 0, 0), tyc=[(['TERRAIN_LAKE_SHORE'], (2, 0, 1))], gp=(GP_ENG, 2),
         effect='food 12 +20 percent, Lake Shore +2 food +1 commerce, Great Engineer 2; river'),
    dict(key='HZ_GRAND_COULEE_DAM', name='Grand Coulee Dam', cls='WW', tech='TECH_HZ_RIVER_BASIN_PLANNING',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_PRODUCTION', 9), ('FLAVOR_GROWTH', 4)], req=('and', ['RS2', 'CH3']),
         river=True, yields=(0, 20, 0), ymod=(0, 15, 0), riverplot=(2, 0, 0), gp=(GP_ENG, 2),
         effect='production 20 +15 percent, river plots +2 food, Great Engineer 2; river'),
    dict(key='HZ_ALL_AMERICAN_CANAL', name='All-American Canal', cls='WW', tech='TECH_HZ_DESERT_RECLAMATION',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 9)], req=('and', ['CH6']), terrain=DESERT,
         tyc=[(DESERT, (2, 1, 1))], riverplot=(2, 0, 0), gp=(GP_ENG, 2),
         effect='Desert, Dunes and Scrub +2 food +1 production +1 commerce, river plots +2 food, Great Engineer 2'),
    dict(key='HZ_THAMES_BARRIER', name='Thames Barrier', cls='WW', tech='TECH_HZ_CIVIL_DEFENSE', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_GOLD', 5)], req=('or', ['RC3', 'CH6']),
         commerce=(20, 0, 0, 0), ints=[('iHealth', 4), ('iHappiness', 3), ('iMaintenanceModifier', -20)],
         effect='+4 health, +3 happiness, gold 20, -20 percent maintenance'),
    dict(key='HZ_FLEVOLAND_POLDERS', name='Flevoland Polders', cls='WW', tech='TECH_HZ_NEW_TOWNS',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 10)], req=('and', ['RC6', 'EM_RC20']),
         yields=(18, 0, 0), ymod=(25, 0, 0), tyc=[(['TERRAIN_MARSH'], (2, 1, 1))], gp=(GP_ENG, 2),
         effect='food 18 +25 percent, Marsh +2 food +1 production +1 commerce, Great Engineer 2'),
    dict(key='HZ_SAND_MOTOR', name='The Sand Motor', cls='WW', tech='TECH_HZ_BUILDING_WITH_NATURE',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_GOLD', 3)], req=('and', ['RC3']), water=True,
         tyc=[(COASTS, (2, 0, 1))], ints=[('iHealth', 4), ('iMaintenanceModifier', -20)], gp=(GP_ENG, 2),
         effect='Coast +2 food +1 commerce, +4 health, -20 percent maintenance, Great Engineer 2; coast'),
    # ---------------------------------------------------------- Information
    dict(key='HZ_MOSE', name='MOSE', cls='WW', tech='TECH_ECOLOGICAL_ENGINEERING', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GOLD', 4)], req=('or', ['CN2', 'RC3']), water=True,
         commerce=(12, 0, 15, 0), cmod=(0, 0, 25, 0), ints=[('iHappiness', 2)],
         effect='culture 15 +25 percent, gold 12, +2 happiness; coast'),
    dict(key='HZ_CHEK_LAP_KOK', name='Chek Lap Kok', cls='WW', tech='TECH_MARINE_ARCHITECTURE', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 10)], req=('and', ['RC6', 'LV2']), water=True,
         commerce=(30, 0, 0, 0), ints=[('iTradeRoutes', 4), ('iTradeRouteModifier', 50)], gp=(GP_MER, 2),
         effect='+4 trade routes, +50 percent trade route yield, gold 30, Great Merchant 2; coast'),
    dict(key='HZ_RHINE_MAIN_DANUBE_CANAL', name='Rhine-Main-Danube Canal', cls='WW', tech='TECH_HZ_SUPPLY_CHAINS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 9), ('FLAVOR_PRODUCTION', 3)], req=('and', ['CN4', 'CH6']),
         river=True, riverplot=(0, 0, 4), commerce=(20, 0, 0, 0),
         ints=[('iTradeRoutes', 4), ('iTradeRouteModifier', 50)], gp=(GP_MER, 2),
         effect='+4 trade routes, +50 percent trade route yield, river plots +4 commerce, gold 20, Great Merchant 2; river'),
    # ---------------------------------------------------------- National Wonders
    dict(key='HZ_CANAL_INSPECTORATE', name='Canal Inspectorate', cls='NW', tech='TECH_WRITING', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_PRODUCTION', 4)], req=('and', ['EM_CH12']),
         riverplot=(1, 0, 0), commerce=(4, 0, 0, 0), ints=[('iWorkerSpeedModifier', 15)], gp=(GP_ENG, 2),
         effect='workers 15 percent faster (all cities), river plots +1 food, gold 4, Great Engineer 2'),
    dict(key='HZ_TRIBUNAL_OF_WATERS', name='Tribunal of Waters', cls='NW', tech='TECH_HZ_COMMON_LAW',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 5), ('FLAVOR_GOLD', 5)], req=('and', ['EM_CH30']),
         commerce=(0, 0, 2, 0), ints=[('iHappiness', 1)],
         gbec=[('BUILDING_IRRIGATION_CANALS', 1), ('BUILDING_RIVER_ADMINISTRATION', 1)],
         effect='+1 gold on every Irrigation Canals (and its successor River Administration) of the empire, '
                '+1 happiness, culture 2'),
    dict(key='HZ_WATER_BOARD', name='Water Board', cls='NW', tech='TECH_HZ_DIKES_AND_SLUICES', adv='ADVISOR_GROWTH',
         flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_GOLD', 4)], req=('and', ['EM_RC8']),
         tyc=[(['TERRAIN_MARSH'], (1, 0, 0))], commerce=(3, 0, 0, 0),
         ints=[('iWorkerSpeedModifier', 10), ('iMaintenanceModifier', -20)], gp=(GP_ENG, 1),
         effect='workers 10 percent faster (all cities), Marsh +1 food, -20 percent maintenance, gold 3, '
                'Great Engineer 1'),
    dict(key='HZ_CANAL_COMMISSION', name='Canal Commission', cls='NW', tech='TECH_HZ_CANAL_LOCKS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 8)], req=('and', ['EM_CN4']), ints=[('iTradeRoutes', 1)],
         gbec=[('BUILDING_HZ_CANAL_BASIN', 1), ('BUILDING_RIVER_ADMINISTRATION', 1)],
         effect='+1 gold on every Canal Basin (and its successor River Administration) of the empire, +1 trade route'),
    dict(key='HZ_HYDRAULICS_LABORATORY', name='Hydraulics Laboratory', cls='NW', tech='TECH_HZ_SOIL_MECHANICS',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 3)],
         req=('and', ['EM_CH12', 'EM_RC8', 'EM_RS3']), commerce=(0, 15, 0, 0), cmod=(0, 15, 0, 0),
         ints=[('iWorkerSpeedModifier', 10)],
         effect='research 15 +15 percent, workers 10 percent faster (all cities)'),
    dict(key='HZ_RIVER_BASIN_AUTHORITY', name='River Basin Authority', cls='NW', tech='TECH_HZ_RIVER_BASIN_PLANNING',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_PRODUCTION', 6), ('FLAVOR_GOLD', 5)], req=('and', ['EM_RS3']),
         ymod=(0, 10, 0), ints=[('iHealth', 2)],
         gbec=[('BUILDING_HYDRO_PLANT', 2), ('BUILDING_RENEWABLE_MEGACOMPLEX', 2)],
         effect='+2 gold on every Hydro Plant (and its successor Renewable Megacomplex) of the empire, +2 health, '
                '+10 percent production'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy); museum labels, sources in
# factcheck_KB.md
T = {}
T['HZ_BAHR_YUSSEF'] = (
    "The Bahr Yussef, the waterway of Joseph, carries water from the Nile into the Faiyum, a great depression west of "
    "the river in Egypt. In prehistoric times it was a natural branch of the Nile that spilled into a lake in high "
    "floods. The kings of the Twelfth Dynasty made it a work of the state: Senusret II, who died around 1878 BC, built "
    "a dike at El-Lahun and dug drainage canals to win farmland from the marshy shore of the lake, and his grandson "
    "Amenemhat III enlarged the canal so much that the Greeks remembered him as King Moeris. The Faiyum became a great "
    "farming region, and the canal still feeds it today.",
    "The first great work of channels: food, health and Great Engineer points, more food from every river plot of "
    "the city, and part of the harvest kept when the city grows.")
T['HZ_SENNACHERIBS_CANAL'] = (
    "Sennacherib of Assyria made Nineveh his capital and gave it great walls, a palace he called the Palace without "
    "Rival, and gardens filled with plants from across his empire. Between 703 and 690 BC his engineers led mountain "
    "water to the city by canals. One of them, fed from the gorge of the Khenis some 50 kilometres to the north, "
    "crossed a valley at Jerwan on an aqueduct of more than two million dressed stones, with stone arches and a "
    "waterproof lining. Its inscription says: \"Over steep-sided valleys I spanned an aqueduct of white limestone "
    "blocks, I made those waters flow over it.\" Some count it the oldest aqueduct known.",
    "Mountain water for a capital: the city has fresh water, more health and production, culture, and more commerce "
    "from every river plot.")
T['HZ_MARIB_DAM'] = (
    "The Sabaeans of southern Arabia grew rich on the incense trade, and their capital Marib lived on the seasonal "
    "floods of the Wadi Adhanah. By the eighth century BC they had closed the wadi with a dam of packed earth about "
    "580 metres long, with sluices that let the stored water out to the fields on both sides. Later rulers raised it "
    "again and again; the Himyarites made it 14 metres high and with it watered about 100 square kilometres. It held "
    "the floods for more than a thousand years. The Qur'an "
    "tells of the people of Saba, whose two gardens were lost to the flood of the dam.",
    "Stored floodwater for an oasis: food, more food from the city's lake plots and from its harvest, health and an "
    "extra trade route.")
T['HZ_ZHENGGUO_CANAL'] = (
    "North of the Wei River lies the Guanzhong plain, where much of the ground was salty. In the third century BC "
    "the state of Qin dug a canal from the Jing River west of Mount Zhong, east along the foot of "
    "the northern hills to the Luo, more than 300 li, and named it after its engineer, Zheng Guo. Its water "
    "was led over more than 40,000 qing of salty land, and the harvest rose to one zhong for every mou. The Jing "
    "carries much silt, and the canal kept filling up: under the Han a new canal was cut in 95 BC, and for two "
    "thousand years the head of the system had to be rebuilt again and again.",
    "A canal that fed a rising empire: more food from every river plot, production, gold and Great Engineer points. "
    "The city must stand on a river.")
T['HZ_CANAL_OF_THE_PHARAOHS'] = (
    "Long before Suez, a canal joined the Nile to the Red Sea through the valley of the Wadi Tumilat. It was "
    "probably begun by Necho II, who reigned from 610 to 595 BC, and Darius I of Persia set up stelae along its "
    "course to record its completion, although several ancient authors say that he failed. Ptolemy II is said to have finished it with a lock that kept the salt sea out "
    "of the river water. The emperor Trajan moved its mouth to the site of Old Cairo, and after the Arab conquest it "
    "was cleared again, until it was closed in 767 to cut off supplies to a rebellion in Arabia.",
    "A waterway from river to sea: extra and richer trade routes, gold and culture. The city must be on the coast.")
T['HZ_HOHOKAM_CANALS'] = (
    "In the Sonoran Desert of what is now Arizona, the Hohokam people farmed with water led from the Salt and Gila "
    "rivers. Between about 800 and 1400 they built the most complex canal network of the Americas before European "
    "contact: hundreds of miles of earthen ditches dug with simple tools and laid out to fall only a few feet in a "
    "mile, so that the water neither scoured the banks nor dropped its silt. Floods in the fourteenth century deepened the bed of the Salt River and cut off the canal heads, "
    "and the system was abandoned. Later settlers cleared some of the old lines, and a portion of them now carries "
    "water for Phoenix.",
    "Water for the desert: more food from the city's desert, dunes and scrub and from its river plots, and better "
    "health. The city must have desert, dunes or scrub nearby.")
T['HZ_DIKE_OF_NEZAHUALCOYOTL'] = (
    "Tenochtitlan, the Mexica capital, stood on islands in Lake Texcoco. When a great flood struck the city in the "
    "1440s, its ruler Moctezuma I asked for the help of his ally Nezahualcoyotl, the poet-king of Texcoco. Workers "
    "from all over the Valley of Mexico drove thousands of wooden piles into the lake bed and filled the space between "
    "them with stones and sand, making a dike about 16 kilometres long from Atzacoalco to Iztapalapa. It kept the "
    "brackish water of the eastern lake away from the fresh, spring-fed water around the city, and the record says "
    "it never failed in about seventy years. Hernan Cortes had it broken in 1521 to let his ships through.",
    "A dike that kept a lake city fresh and dry: food, more food from the city's marsh and lake shore, health and "
    "culture.")
T['HZ_NAVIGLIO_GRANDE'] = (
    "The Naviglio Grande carries water from the Ticino river to Milan, falling 34 metres over about 50 kilometres. "
    "Work began in 1177; two years later a dam turned river water into the first stretch, which was dug by hand with "
    "pick and shovel over more than fifty years. The canal reached Milan in 1258 and was navigable along its whole "
    "length from 1272. Built mainly to water the fields of Lombardy, where its outlets still irrigate some 500 square "
    "kilometres, it soon carried salt, grain, wine and timber as well, and when Milan's cathedral was begun in 1386 "
    "its marble came to the city by water. The last cargo, a load of sand, was unloaded at its dock in 1979.",
    "Irrigation canal and waterway in one: extra trade routes, production and more commerce from every river plot.")
T['HZ_WESTFRIESE_OMRINGDIJK'] = (
    "West Friesland, in the north of Holland, was a land of peat bogs and moors, and as its people drained and "
    "farmed them the ground sank lower and lower. Village by village they built dikes against the water, and over "
    "time these were joined into one continuous ring. By about 1250 the Westfriese Omringdijk, the West Frisian "
    "circular dike, ran for some 126 kilometres through Enkhuizen, Hoorn, Alkmaar, Schagen and Medemblik and back to "
    "Enkhuizen, guarding about 800 square kilometres of land. It was finished just in time: the St. Lucia's flood of "
    "1287 spared the land behind it.",
    "A ring of dikes round a whole region: the city's marshes yield more food, production and commerce, and the city "
    "gains health and pays less maintenance.")
T['HZ_BEEMSTER_POLDER'] = (
    "North of Amsterdam, peat digging and storm floods had turned the river Bamestra into a lake joined to the "
    "Zuiderzee. Early in the seventeenth century private investors had it pumped dry by windmills, with the millwright "
    "Jan Leeghwater supervising the milling. In 1610 the work was nearly done when a breach in the Zuiderzee dikes "
    "filled the lake again; the ring dike was raised, and in 1612 the polder lay dry and was shared among the "
    "investors. It was laid out as a grid of fields, roads, canals and dikes in the spirit of the Renaissance, "
    "and its farms grew provisions for the long voyages of the East India Company. The Beemster became a World "
    "Heritage Site in 1999.",
    "A lake turned into a rich polder: more food and commerce from the city's marshes, gold and Great Merchant "
    "points.")
T['HZ_BEDFORD_LEVEL'] = (
    "The Great Level of the Fens, a wide marsh in eastern England, was drained only by neglected rivers. In 1630 "
    "the Earl of Bedford and a company of investors, the Adventurers, contracted to drain its "
    "southern part for 95,000 acres of the land won. Between 1630 and 1636 they cut the Bedford River, "
    "about 34 kilometres long and straight from Earith to Salters Lode, to give the Great Ouse a shorter and steeper "
    "course. After the Civil War the Dutch engineer Cornelius Vermuyden directed a second campaign and cut the New "
    "Bedford River beside the old one; the work was declared complete in 1652. The strip between the two rivers "
    "still holds the floodwater when the channels are full.",
    "Straight rivers that drained a great marsh: more food from the city's river plots and marshes, and more food "
    "overall.")
T['HZ_UPPER_RHINE_CORRECTION'] = (
    "Between Basel and Worms the Rhine once wandered through a wide plain in a main stream and many smaller arms. "
    "Johann Gottfried Tulla of Baden, director of water and road building from 1817, set out to give it one fixed "
    "course: new channels were cut through the bends, islands were removed and the river was held between embankments "
    "about 200 to 250 metres apart. The work went on long after his death in 1828 and was finished in the 1870s. The "
    "river between Basel and Worms became some 80 kilometres shorter, falling from 355 to 275 kilometres. But the "
    "water table sank, and floods from the Alps now reach the Middle Rhine faster than before.",
    "A river given one course: more commerce from every river plot, health and extra trade routes. The city must "
    "stand on a river.")
T['HZ_MANCHESTER_SHIP_CANAL'] = (
    "In the 1880s the merchants of Manchester, tired of the charges of Liverpool's docks and the railways, resolved "
    "to bring the sea to their city. After a long fight in Parliament the Manchester Ship Canal Act passed in 1885, "
    "and the first sod was cut in November 1887. An average of 12,000 men, at the peak 17,000, worked on the "
    "58-kilometre cut from the Mersey estuary at Eastham, helped by 97 steam excavators and 180 locomotives. The canal "
    "opened on 1 January 1894, and Manchester, about 60 kilometres inland, became Britain's third-busiest port. At "
    "Barton the old aqueduct of the Bridgewater Canal gave way to an iron trough that swings aside for ships.",
    "The sea brought to an inland city: extra and richer trade routes and more production.")
T['HZ_KIEL_CANAL'] = (
    "For centuries ships sailing between the North Sea and the Baltic had to go round the peninsula of Jutland. After "
    "Schleswig-Holstein passed to Prussia, merchants and the German navy wanted a canal across it. Construction began "
    "at Holtenau near Kiel in June 1887, and more than 9,000 workers took eight years to dig the 98 kilometres from "
    "Brunsbuettel at the mouth of the Elbe to the Kiel Fjord. Kaiser Wilhelm II opened it on 20 June 1895, and "
    "between 1907 and 1914 it was widened so that dreadnought battleships could pass. The canal saves about 460 "
    "kilometres of sea, and with some 32,000 ships a year it is one of the busiest artificial waterways in the world.",
    "A short cut between two seas: extra trade routes, gold, and ships built faster. The city must be on the "
    "coast.")
T['HZ_GEZIRA_SCHEME'] = (
    "Gezira means island: the clay plain between the Blue and the White Nile south-east of Khartoum, which slopes "
    "gently away from the Blue Nile so that water can cross it by gravity alone. The British administration of the "
    "Sudan found that long-staple cotton grew well there, and after trials a first block was irrigated in 1914. The "
    "Sennar Dam on the Blue Nile, about three kilometres long, was finished in 1925 and fed canals and ditches that "
    "grew to 4,300 kilometres, serving tenant farms. From 1950 the Sudan Gezira Board ran the scheme. With the "
    "Managil extension of the early 1960s it covered some 8,800 square kilometres, about half of all the irrigated "
    "land of Sudan.",
    "Gravity irrigation on a vast scale: more food from every river plot and from the harvest, gold and Great "
    "Engineer points. The city must stand on a river.")
T['HZ_ASWAN_HIGH_DAM'] = (
    "The Nile flood fed Egypt for thousands of years, but a high flood could destroy a whole crop and a low one could "
    "bring famine. The High Dam, built from 1960 to 1970 a few kilometres above the old Aswan dam with the help of the "
    "Soviet Union, ended that uncertainty. It is a great embankment 3,830 metres long and 111 metres high, and its "
    "reservoir, Lake Nasser, stretches for some 480 kilometres into Sudan. Water is stored over many years for "
    "irrigation, and turbines at the dam make electricity. The price was high: between 100,000 and 120,000 Nubians "
    "were resettled, and the temples of Abu Simbel and many other monuments had to be moved.",
    "The end of the flood and the famine: much more food, more food and commerce from the city's lake shore, and "
    "Great Engineer points. The city must stand on a river.")
T['HZ_GRAND_COULEE_DAM'] = (
    "The Grand Coulee is a dry canyon in the plateau of eastern Washington. For years people argued whether to "
    "water the land around it by a long gravity canal or by a high dam on the Columbia River with pumps to lift the "
    "water into the coulee. The pumpers won: work began in 1933, President Franklin D. Roosevelt backed the high "
    "dam after visiting the site in 1934, and the concrete gravity dam, 168 metres high, was completed in 1942. Its "
    "power fed the wartime industries of the Northwest, and its reservoir now irrigates some 2,700 square kilometres. "
    "More than 3,000 people, Native Americans among them, had to leave the land the lake flooded, and salmon can no "
    "longer pass.",
    "Power and water from a great river: much more production and more food from every river plot. The city must "
    "stand on a river.")
T['HZ_ALL_AMERICAN_CANAL'] = (
    "The Imperial Valley of southern California, once one of the driest places on Earth, first drew its water from "
    "the Colorado River through the Alamo Canal, which ran mostly through Mexico. The Boulder Canyon Project Act of "
    "1928, which also authorised the Hoover Dam, provided for a new canal on the American side of the border. Built "
    "in the 1930s for the Bureau of Reclamation under its chief designing engineer John L. Savage and completed in "
    "1942, it runs 132 kilometres from the Imperial Dam on the Colorado and carries up to 740 cubic metres of water a "
    "second. It is the largest irrigation canal in the world and the valley's only source of water.",
    "Desert turned to farmland: the city's desert, dunes and scrub yield food, production and commerce, and river "
    "plots more food. The city must have desert, dunes or scrub nearby.")
T['HZ_THAMES_BARRIER'] = (
    "London has known floods since Roman times, and the North Sea flood of 1953, which struck the Thames estuary, "
    "made the danger plain. A committee set up after it urged a study of a structure that could close the Thames in "
    "a surge, and after many designs the Greater London Council placed the "
    "contracts in 1974. Across a 520-metre stretch of the river between Silvertown and Charlton, steel gates that "
    "rest in sills on the river bed between nine piers can be turned up to shut out the sea. The barrier first "
    "worked in 1982 and was opened by Queen Elizabeth II on 8 May 1984. By 2026 it had been closed against floods "
    "more than two hundred times.",
    "A city made safe from the sea: health, happiness, gold and lower maintenance.")
T['HZ_FLEVOLAND_POLDERS'] = (
    "The Zuiderzee Works began with the Afsluitdijk, which in 1932 turned the salt Zuiderzee into the freshwater "
    "IJsselmeer, and went on to win new land from the lake. Flevoland, the last of the great polders, was enclosed "
    "by dikes and pumped dry in two parts, the eastern in 1957 and the southern in 1968. Unlike the earlier polders it was left surrounded by water, to keep the old mainland "
    "from sinking, and so by some definitions it is the largest artificial island in the world. Its land was planned "
    "from nothing, with farms, woods and new towns: Lelystad, named after the engineer Cornelis Lely, and Almere, now "
    "one of the largest cities of the Netherlands.",
    "A new province won from a lake: much more food, rich marshes and Great Engineer points.")
T['HZ_SAND_MOTOR'] = (
    "The sandy coast of Holland was long kept in place by small nourishments of a million or two cubic metres of "
    "sand, repeated every three to five years. In 2011, off the coast between Ter Heijde and Kijkduin in South "
    "Holland, engineers tried the opposite: they dredged 21.5 million cubic metres of sand from 5 to 10 kilometres "
    "offshore and laid it down at once as a hook-shaped peninsula of 128 hectares, reaching up to a kilometre into "
    "the sea. Since then wind, waves and tides have spread the sand along the shore, adding beach, while plants and "
    "animals have settled on it. It was designed to last up to twenty years; studies in 2016 found it would last "
    "longer.",
    "Building with nature on the coast: more food and commerce from the city's coast, health and lower "
    "maintenance. The city must be on the coast.")
T['HZ_MOSE'] = (
    "Venice lives with the acqua alta, the high water that floods its squares when tide and wind drive the "
    "Adriatic into its lagoon. MOSE, named from the Italian for Experimental Electromechanical Module and in echo "
    "of Moses, who parted the sea, is a system of 78 steel gates in four rows on the sea bed of the lagoon's three "
    "inlets, at the Lido, Malamocco and Chioggia. Before a high tide, compressed air drives the water out of the "
    "gates and they swing up until they stand above the surface and hold back the sea. Work began in 2003; after "
    "long delays the gates were first raised against a real high tide on 3 October 2020, and St Mark's Square "
    "stayed dry.",
    "A lagoon city saved from the sea: culture, gold and happiness. The city must be on the coast.")
T['HZ_CHEK_LAP_KOK'] = (
    "Hong Kong's new airport, which replaced the old one at Kai Tak, was built on Chek Lap Kok, a hilly island of "
    "about 4 square kilometres in the western waters of Hong Kong. Between 1992 and 1996 the island and its small "
    "neighbour Lam Chau were cut down and flattened and joined by fill into a platform of 12.48 square kilometres, two "
    "thirds of it land that had been sea. The new Hong Kong International Airport was opened in July 1998; in 2010 it "
    "became the busiest cargo airport in the world, and it is one of the busiest for passengers.",
    "An island levelled and enlarged for an airport: many extra and richer trade routes, gold and Great Merchant "
    "points. The city must be on the coast.")
T['HZ_RHINE_MAIN_DANUBE_CANAL'] = (
    "In 793 Charlemagne ordered a ditch dug between the Swabian Rezat and the Altmuehl to join the river basins of "
    "the Rhine and the Danube; whether his Fossa Carolina ever carried a boat is still argued. King Ludwig I of "
    "Bavaria built a narrow canal with many locks between 1836 and 1846, but the railways soon beat it. The modern "
    "Rhine-Main-Danube Canal, built from 1960 and completed on 25 September 1992, runs 171 kilometres from Bamberg "
    "by way of Nuremberg to Kelheim on the Danube. Sixteen locks, each lifting ships up to 25 metres, climb to a "
    "summit 406 metres above sea level on the European watershed, and a ship can sail from the North Sea to the "
    "Black Sea.",
    "A waterway across a continent: many extra and richer trade routes, more commerce from every river plot, gold "
    "and Great Merchant points. The city must stand on a river.")
T['HZ_CANAL_INSPECTORATE'] = (
    "In Babylonia the fields lived on canals, and keeping them was the farmer's duty and the king's care. Rulers "
    "named years after the canals they dug: the thirty-third year of Hammurabi, who reigned in the eighteenth century "
    "BC, was named after a canal called Hammurabi is the abundance of the people. His laws held every farmer "
    "answerable for the banks and ditches of his own land. Law 55 reads, in L. W. King's translation: \"If any one "
    "open his ditches to water his crop, but is careless, and the water flood the field of his neighbor, then he "
    "shall pay his neighbor corn for his loss.\"",
    "Royal care for the canals: workers in every city work faster, and this city gains food from its river plots, "
    "gold and Great Engineer points.")
T['HZ_TRIBUNAL_OF_WATERS'] = (
    "The huerta of Valencia, the irrigated plain around the city, is watered by canals drawn from the river Turia, "
    "and its farmers have always had to share the water. The Tribunal of Waters settles their quarrels. Its judges "
    "are the syndics, farmers elected by the irrigation communities of nine canals, and when a case concerns one "
    "canal, its own syndic takes no part in the verdict. The court's roots go back to the Islamic period, and a "
    "traditional date places its founding in 960, under the caliphs of Cordoba. In the thirteenth century King "
    "James I of Aragon formalised it, and in 1978 it was written into Spanish law. It is one of the oldest courts in "
    "Europe still sitting.",
    "Water justice for the whole realm: every irrigation canal of the empire yields more gold, and the city gains "
    "happiness and culture.")
T['HZ_WATER_BOARD'] = (
    "In the low peat lands of Holland no village could hold back the water alone. Around Leiden villages joined to "
    "dig and keep drains, dikes and sluices, and in 1255 Count William II of Holland charged "
    "their council of heemraden with the common defence against water: the beginning of the Hoogheemraadschap van "
    "Rijnland, the oldest water authority of the Netherlands. Its head came to be called the dijkgraaf, the dike "
    "count or dike reeve. The water boards that followed it raised their own taxes and could punish offenders, and "
    "they still do. The Netherlands has 21 of them, which hold their own elections, stand apart from other "
    "government bodies and are among the oldest democratic institutions of the country.",
    "Common defence against the water: workers in every city work faster, and this city gains food from its marshes, "
    "gold, Great Engineer points and lower maintenance.")
T['HZ_CANAL_COMMISSION'] = (
    "In March 1810 the legislature of New York created a commission to explore a route for a canal from the Hudson "
    "to Lake Erie. Its seven members were chosen to balance the two parties of the day; among them were Gouverneur "
    "Morris, Stephen Van Rensselaer and DeWitt Clinton. They travelled the routes, reported to the legislature and "
    "kept the idea alive until construction was approved in 1817 and begun on 4 July of that year at Rome, New York. "
    "The Erie Canal, 584 kilometres long, opened on 26 October 1825, and its tolls repaid the state's debt for it "
    "within the first year. Canal commissioners went on to look after the state's canals until the office was "
    "abolished in 1876.",
    "A public body for the canals: every canal basin of the empire yields more gold, and the city gains a trade "
    "route.")
T['HZ_HYDRAULICS_LABORATORY'] = (
    "In 1927 Rijkswaterstaat, the Dutch state's water authority, founded a laboratory in Delft to study water with "
    "scale models: the Waterloopkundig Laboratorium, the Hydraulic Research Laboratory, directed by Professor Jo "
    "Thijsse. It began in the basement of the civil engineering building of the technical university, and in 1933 it "
    "built a flume for wind-driven waves, unmatched at the time. Its engineers studied how rivers, estuaries and "
    "coasts change their courses and how dikes, dams and dredging would change them, and its advice helped to shape "
    "the Zuiderzee Works and the Delta Works. As Delft Hydraulics it worked on projects around the world, and in 2008 "
    "it became part of the Deltares institute.",
    "Rivers and seas studied in models: research, and workers in every city work faster.")
T['HZ_RIVER_BASIN_AUTHORITY'] = (
    "In 1933 the United States Congress created the Tennessee Valley Authority, one public body for a whole river "
    "basin. It was to provide navigation, flood control, electricity, fertilizer, regional planning and economic "
    "development for a valley that the Great Depression had left among the poorest in the country. It helped to "
    "modernise the region, though more than 125,000 residents were displaced to build its works, and under David "
    "Lilienthal it became a model for river development far beyond America. India set up the Damodar Valley "
    "Corporation in 1948 after a committee recommended a body similar to the Tennessee Valley Authority, and a senior "
    "TVA engineer was brought in to study the river.",
    "One body for a whole river: every hydro plant of the empire yields more gold, and the city gains health and "
    "production.")

# play-term help line of each wonder: the requirement first (the hidden marker is never named)
FEED_NOTE = {
    'CH': 'great irrigation works already in the city, such as Dujiangyan, count as several',
    'CN': 'a canal wonder already in the city, such as the Grand Canal or the Suez Canal, counts as two',
    'RC': 'works of the sea already in the city, such as the Afsluitdijk, count as several',
    'RS': 'a great dam already in the city, such as the Aswan Low Dam, counts as one',
    'LV': '',
}

# art: (icon brief, splash brief, palette)
A = {}
A['HZ_BAHR_YUSSEF'] = (
    "A broad canal leading out of a river into a green basin, a mud-brick sluice dam across its mouth.",
    "A wide canal branching from the Nile through palms into a vast green basin with a shining lake beyond; a long "
    "earthen dike with a mud-brick sluice; farmers with hoes and baskets, a small pyramid of mud brick far off.",
    "Nile blue, palm green and mud-brick ochre; fertile, calm.")
A['HZ_SENNACHERIBS_CANAL'] = (
    "A massive stone aqueduct of pale blocks with low corbelled arches carrying a channel across a stream.",
    "A massive aqueduct of pale limestone blocks crossing a rocky valley on five low corbelled arches, water flowing "
    "along its top; a cuneiform inscription panel on its side (no readable text); Assyrian workers with ropes; "
    "green gardens and city walls in the far distance.",
    "Pale limestone, sky blue and garden green; monumental.")
A['HZ_MARIB_DAM'] = (
    "Two stone sluice towers joined by a long earth wall across a dry valley.",
    "A long earthen dam faced with stones closing a wadi between bare mountains, with two tall dressed-stone sluice "
    "structures at its ends sending water into channels; green fields and palms on both sides; incense caravans of "
    "camels on the road.",
    "Sandstone gold, field green and pale sky; ancient, prosperous.")
A['HZ_ZHENGGUO_CANAL'] = (
    "A long straight canal along the foot of brown hills with green fields below it.",
    "A long canal running along the foot of loess hills, fed by a stone-and-bamboo weir from a muddy river; "
    "terraced green fields spreading below; workers in Qin dress carrying earth in baskets on poles.",
    "Loess yellow, field green and river brown; vast, orderly.")
A['HZ_CANAL_OF_THE_PHARAOHS'] = (
    "A straight canal through desert linking a river with a blue sea, a sailing ship on it.",
    "A straight canal crossing a desert valley from the green Nile towards the blue Red Sea; a long Egyptian sailing "
    "ship with a square sail on the water; a tall stone stele beside the bank; palms along the way.",
    "Desert sand, Nile green and sea blue; purposeful.")
A['HZ_HOHOKAM_CANALS'] = (
    "Earthen irrigation ditches across a desert with a saguaro cactus and green fields.",
    "A Sonoran desert plain with saguaro cacti and mountains, crossed by long earthen canals carrying river water to "
    "fields of maize, beans and cotton; people with digging sticks and baskets clearing a ditch; a village of low "
    "earth houses.",
    "Desert red, cactus green and water blue; patient, ingenious.")
A['HZ_DIKE_OF_NEZAHUALCOYOTL'] = (
    "A long wall of wooden piles and stone across a lake, a pyramid temple on an island behind it.",
    "A long dike of timber piles filled with stones running across a wide blue lake; on one side calm clear water, on "
    "the other darker brackish water; canoes beside it; an island city with stepped temple pyramids and volcanoes "
    "on the horizon.",
    "Lake blue, timber brown and volcanic grey; grand, protective.")
A['HZ_NAVIGLIO_GRANDE'] = (
    "A canal with a flat barge loaded with white marble blocks.",
    "A broad canal entering a city basin, a long flat barge loaded with white marble blocks poled by boatmen; brick "
    "houses with balconies along the banks; the white spires of a great Gothic cathedral rising beyond the roofs.",
    "Brick red, marble white and canal green; busy, proud.")
A['HZ_WESTFRIESE_OMRINGDIJK'] = (
    "A green grass dike curving round flat fields, with a village church tower behind it.",
    "A high green grass dike curving away across a flat land of meadows and ditches, the grey sea on one side; a "
    "church tower and red roofs of a village sheltering behind it; cows grazing; storm clouds over the water.",
    "Grass green, sea grey and roof red; steadfast.")
A['HZ_BEEMSTER_POLDER'] = (
    "A row of three windmills on a ring dike above a square grid of fields.",
    "A ring dike with a rank of three tall polder windmills turning in the wind, lifting water into a canal above; "
    "below, a perfect square grid of green fields, straight roads and tree-lined ditches stretching to the horizon; "
    "a farmhouse with a pyramid roof.",
    "Meadow green, windmill brown and sky blue; ordered, prosperous.")
A['HZ_BEDFORD_LEVEL'] = (
    "Two parallel straight dug rivers with wide banks across flat fenland.",
    "Two long, perfectly straight man-made rivers running side by side across a flat fen to the horizon, high banks "
    "between them and a flooded washland; labourers with spades and barrows; reeds and a distant cathedral on a "
    "low hill.",
    "Fen green, water silver and peat brown; vast, flat.")
A['HZ_UPPER_RHINE_CORRECTION'] = (
    "A straight river channel cut through a wide plain of old winding river arms.",
    "A wide river plain seen from above, an old braided river with islands and winding side arms being cut through "
    "by one straight new channel between stone-faced embankments; surveyors with poles; vineyards on the hills "
    "beyond.",
    "River blue, gravel grey and vine green; bold, modern.")
A['HZ_MANCHESTER_SHIP_CANAL'] = (
    "An iron trough of water turning on a central pier over a canal, a steamer below.",
    "A broad ship canal with an ocean steamer passing an iron swing aqueduct that has turned on its central pier, "
    "its trough of water still full; brick warehouses and mill chimneys of an industrial city beyond; smoke and "
    "grey sky.",
    "Iron grey, brick red and smoky sky; industrious.")
A['HZ_KIEL_CANAL'] = (
    "A tall steel railway bridge high over a straight canal with a steamer below.",
    "A long straight canal through green flat country, a tall steel railway bridge arching high over it while a "
    "steamship passes underneath; lock gates in the distance; sailing ships waiting at the entrance.",
    "Steel grey, grass green and water blue; strong.")
A['HZ_GEZIRA_SCHEME'] = (
    "A canal with a sluice gate feeding rows of green cotton fields on a flat plain.",
    "A vast flat clay plain crossed by straight irrigation canals with small sluice gates, endless rows of green "
    "cotton plants with white bolls; tenant farmers in white working the field; a long dam across a river far "
    "away.",
    "Cotton white, field green and clay brown; abundant.")
A['HZ_ASWAN_HIGH_DAM'] = (
    "A huge broad embankment dam across a river, a tall lotus-shaped monument beside it.",
    "A huge broad embankment dam across a great river among desert hills, a vast blue lake behind it; intake towers "
    "and a power station below; a tall monument shaped like an opened lotus flower standing on the bank.",
    "Desert ochre, lake blue and concrete white; colossal.")
A['HZ_GRAND_COULEE_DAM'] = (
    "A long straight concrete dam with water pouring down its spillway face.",
    "A very long straight concrete gravity dam across a canyon river, water cascading down its central spillway face; "
    "a pumping plant and large pipes climbing the cliff to a canal above; dry plateau country around.",
    "Concrete grey, white water and dry tan; mighty.")
A['HZ_ALL_AMERICAN_CANAL'] = (
    "A wide concrete-lined canal running straight through sand dunes.",
    "A wide canal carrying blue river water straight through golden sand dunes towards a green irrigated valley; a "
    "diversion dam on a river behind; heavy 1930s excavators on the bank.",
    "Dune gold, water blue and field green; determined.")
A['HZ_THAMES_BARRIER'] = (
    "A row of river piers with shining steel shell-shaped roofs across a river.",
    "A row of tall concrete piers across a broad city river, each capped with a gleaming curved steel shell roof; "
    "between them huge round gates rising from the water to hold back a storm tide; a city skyline under heavy "
    "clouds.",
    "Steel silver, river grey and storm blue; protective.")
A['HZ_FLEVOLAND_POLDERS'] = (
    "A pumping station on a dike above flat new fields and a straight road.",
    "Flat new land below the water level of a lake: a dike with a brick pumping station, straight roads and canals, "
    "young woods and large farm fields, a new town of modern houses in the distance; the lake on the other side.",
    "Field green, lake blue and brick; new, spacious.")
A['HZ_SAND_MOTOR'] = (
    "A hook-shaped sand peninsula curving out from a straight beach into the sea.",
    "An aerial view of a long straight sandy coast with dunes, and a great hook-shaped peninsula of pale sand curving "
    "out into the grey-green North Sea; a shallow lagoon inside the hook; walkers and kites on the beach.",
    "Sand beige, sea green and dune grass; light, natural.")
A['HZ_MOSE'] = (
    "A row of bright yellow flap gates rising out of the sea at a lagoon inlet.",
    "A row of bright yellow steel flap gates rising from the water across a lagoon inlet, holding back a high tide; "
    "behind them the calm lagoon and the domes and bell towers of a city on the water at dusk.",
    "Signal yellow, lagoon teal and dusk rose; resolute.")
A['HZ_CHEK_LAP_KOK'] = (
    "A flat island platform with a long runway and a wide wing-shaped terminal roof.",
    "A large flat artificial island in a green sea beside steep green mountains, with long runways and a vast "
    "terminal building under a wave-shaped roof; airliners on the apron; a long bridge to the mainland.",
    "Sea green, runway grey and mountain green; modern, busy.")
A['HZ_RHINE_MAIN_DANUBE_CANAL'] = (
    "A tall lock chamber with a barge rising inside it.",
    "A deep modern lock chamber in green hills, its upper gates open and a long river barge rising to the summit "
    "reach of a canal; side ponds beside the lock; a medieval town with spires in the valley.",
    "Concrete grey, forest green and water blue; connecting.")
A['HZ_CANAL_INSPECTORATE'] = (
    "A clay tablet with a wedge-shaped mark above a straight irrigation canal.",
    "An official with a staff and a scribe holding a clay tablet inspecting a long irrigation canal and its earthen "
    "banks; farmers clearing silt with baskets; a ziggurat on the horizon of a flat green land.",
    "Clay brown, canal blue and barley green; orderly.")
A['HZ_TRIBUNAL_OF_WATERS'] = (
    "A row of wooden chairs in a semicircle before a Gothic church doorway.",
    "Eight farmers in black smocks seated on wooden chairs in a semicircle before an ornate Gothic cathedral doorway, "
    "hearing a farmer speak; a small crowd watching; orange trees and an irrigation channel in the background.",
    "Stone gold, smock black and orange-tree green; just, plain.")
A['HZ_WATER_BOARD'] = (
    "A seal-like emblem of a dike and a sluice above water, a meeting table.",
    "Board members in seventeenth-century dress around a table with a map of dikes and drains, a tall window looking "
    "out on a sluice, a dike and windmills; ledgers and a staff of office on the table.",
    "Dark wood, map parchment and polder green; responsible.")
A['HZ_CANAL_COMMISSION'] = (
    "A surveyor's level on a tripod beside a canal lock.",
    "Gentlemen of the early nineteenth century with surveyors, a level on a tripod and rolled maps standing on a "
    "wooded riverbank beside a planned canal line marked with stakes; a horse and wagon; hills and forest.",
    "Forest green, coat blue and parchment; visionary.")
A['HZ_HYDRAULICS_LABORATORY'] = (
    "A scale model of a river delta in a laboratory hall with water flowing through it.",
    "A large laboratory hall with a detailed scale model of an estuary and its dikes on the floor, water flowing "
    "through it, engineers in white coats measuring with gauges; a wave flume along one wall.",
    "Concrete grey, model green and water blue; precise.")
A['HZ_RIVER_BASIN_AUTHORITY'] = (
    "A dam with power lines and a map of a river basin.",
    "A modern concrete dam with a power station and transmission lines spreading over a green river valley, "
    "terraced farms and a small new town; planners studying a large map of the whole river basin.",
    "Concrete white, valley green and sky blue; planned, hopeful.")

PLACE = {
    'HZ_BAHR_YUSSEF': 'Faiyum, Egypt', 'HZ_SENNACHERIBS_CANAL': 'Jerwan near Nineveh, Iraq',
    'HZ_MARIB_DAM': 'Marib, Yemen', 'HZ_ZHENGGUO_CANAL': 'Guanzhong plain, Shaanxi, China',
    'HZ_CANAL_OF_THE_PHARAOHS': 'Wadi Tumilat, Egypt', 'HZ_HOHOKAM_CANALS': 'Salt River valley, Arizona',
    'HZ_DIKE_OF_NEZAHUALCOYOTL': 'Lake Texcoco, Mexico', 'HZ_NAVIGLIO_GRANDE': 'Milan, Italy',
    'HZ_WESTFRIESE_OMRINGDIJK': 'West Friesland, Netherlands', 'HZ_BEEMSTER_POLDER': 'Beemster, Netherlands',
    'HZ_BEDFORD_LEVEL': 'the Fens, England', 'HZ_UPPER_RHINE_CORRECTION': 'Upper Rhine, Baden',
    'HZ_MANCHESTER_SHIP_CANAL': 'Barton, Manchester, England', 'HZ_KIEL_CANAL': 'Schleswig-Holstein, Germany',
    'HZ_GEZIRA_SCHEME': 'Gezira, Sudan', 'HZ_ASWAN_HIGH_DAM': 'Aswan, Egypt',
    'HZ_GRAND_COULEE_DAM': 'Columbia River, Washington', 'HZ_ALL_AMERICAN_CANAL': 'Imperial Valley, California',
    'HZ_THAMES_BARRIER': 'London, England', 'HZ_FLEVOLAND_POLDERS': 'Flevoland, Netherlands',
    'HZ_SAND_MOTOR': 'South Holland coast, Netherlands', 'HZ_MOSE': 'Venetian lagoon, Italy',
    'HZ_CHEK_LAP_KOK': 'Hong Kong', 'HZ_RHINE_MAIN_DANUBE_CANAL': 'Bavaria, Germany',
    'HZ_CANAL_INSPECTORATE': 'Babylonia, Iraq', 'HZ_TRIBUNAL_OF_WATERS': 'Valencia, Spain',
    'HZ_WATER_BOARD': 'Rijnland, Netherlands', 'HZ_CANAL_COMMISSION': 'New York, United States',
    'HZ_HYDRAULICS_LABORATORY': 'Delft, Netherlands', 'HZ_RIVER_BASIN_AUTHORITY': 'Tennessee Valley, United States',
}

# marker icons: the emblem of each counter; every marker has its own picture (emblem + threshold sign, art_rows)
MARKER_ICON = {
    'CH': ('hz_mark_channels_3', "A short new river channel cut through grass, a spade stuck in its bank, water "
                                 "flowing in from a river at one end."),
    'CN': ('hz_mark_canal_2', "Two canal sections joined end to end across land with a small boat passing between "
                              "stone banks."),
    'RC': ('hz_mark_reclaimed_3', "A wedge of new green land with a low dike pushing out into blue sea water."),
    'RS': ('hz_mark_reservoir_1', "A small round lake held by an earth bank beside a winding river."),
    'LV': ('hz_mark_levelled_2', "A hill cut flat on top, its earth heaped into a low plain beside it, a "
                                 "bulldozer blade outline."),
}


# ------------------------------------------------------------------ writers
ORDER = WR.schema_order()
# bGraphicalOnly on the markers would keep them out of the Pedia's building lists (read for every info by
# CvInfoBase::read, CvInfos.cpp 174, through CvBuildingInfo::read 2010 -> CvHotkeyInfo::read 291; filtered by
# Python Screens/Pedia/Pedia.py 961). OFF: no live BuildingInfo uses the tag, so the round's validator refuses it
# (R11 "tag path not used by any live BuildingInfo") and round 8's 148 markers show in the Pedia the same way.
# The coordinator may switch it on together with an ENGINE_OK line in the validator (notes_KB.md, decision wanted).
HIDE_IN_PEDIA = False


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals, ind=3):
    out = ['\t' * ind + '<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(ind + 1, child, v))
    out.append('\t' * ind + '</%s>' % tag)
    return out


SCHEMA_ALIAS = {'TerrainYieldChanges': 'TerrainYieldChange'}   # the schema's BuildingInfo list names the singular
# (C2C_CIV4BuildingsSchema.xml 932) while every live file writes the plural list (30 buildings, e.g.
# GreatWonders_CIV4BuildingInfos.xml 5959): the plural takes the singular's slot


def sort_schema(key, S):
    tags = [s[0] for s in S]
    # PrereqOrTerrain is read by the engine but missing from the schema's BuildingInfo list (live core files use it
    # 104 times; staging\PA does the same): it keeps its place right after the tag emitted before it
    missing = [g for g in tags if SCHEMA_ALIAS.get(g, g) not in ORDER and g not in ('PrereqOrTerrain',)]
    assert not missing, (key, missing)
    assert len(tags) == len(set(tags)), (key, tags)
    keys, last = {}, 0.0
    for g in tags:
        gg = SCHEMA_ALIAS.get(g, g)
        last = float(ORDER.index(gg)) if gg in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    return S


def building_xml(b):
    """the wonder's top-level tags in schema order"""
    t = 'BUILDING_' + b['key']
    x, era, cc, src = resolve(b['tech'])
    b['_x'], b['_era'], b['_cc'], b['_src'] = x, era, cc, src
    ww = b['cls'] == 'WW'
    b['cost'] = RULES[cc]['WW' if ww else 'NW']
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    def blist(tag, child, vals):
        S.append((tag, ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]))

    if ww:
        one('iMaxGlobalInstances', 1)
    else:
        one('iMaxPlayerInstances', 1)
    blist('MapCategoryTypes', 'MapCategoryType', EARTH)
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Help', 'TXT_KEY_' + t + '_HELP')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', b['tech'])
    op, codes = b['req']
    types = [MK[c][1] for c in codes]
    if op == 'and':
        blist('PrereqInCityBuildings', 'BuildingType', types)
    else:
        blist('PrereqOrBuildings', 'BuildingType', types)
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
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 2) if ww else (1, 0, 0, 1)):
        one(nm, v)
    one('iHurryCostModifier', 100)
    if b.get('fresh'):
        one('bProvidesFreshWater', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('riverplot'):
        S.append(('RiverPlotYieldChanges', vec('RiverPlotYieldChanges', 'iYield', b['riverplot'])))
    if b.get('tyc'):
        L = ['\t\t\t<TerrainYieldChanges>']
        for terrains, ys in b['tyc']:
            for tr in terrains:
                L += ['\t\t\t\t<TerrainYieldChange>', tagline(5, 'TerrainType', tr)]
                L += vec('YieldChanges', 'iYield', ys, 5)
                L += ['\t\t\t\t</TerrainYieldChange>']
        S.append(('TerrainYieldChanges', L + ['\t\t\t</TerrainYieldChanges>']))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if ww and b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('gbec'):
        L = ['\t\t\t<GlobalBuildingExtraCommerces>']
        for bt, g in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', bt)]
            L += vec('CommerceChanges', 'iCommerce', (g,), 5)
            L += ['\t\t\t\t</BuildingExtraCommerce>']
        S.append(('GlobalBuildingExtraCommerces', L + ['\t\t\t</GlobalBuildingExtraCommerces>']))
    if b.get('domprod'):
        L = ['\t\t\t<DomainProductionModifiers>']
        for d, n in b['domprod']:
            L += ['\t\t\t\t<DomainProductionModifier>', tagline(5, 'DomainType', d),
                  tagline(5, 'iProductionModifier', n), '\t\t\t\t</DomainProductionModifier>']
        S.append(('DomainProductionModifiers', L + ['\t\t\t</DomainProductionModifiers>']))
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
    sort_schema(b['key'], S)
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def marker_xml(m):
    """a hidden marker: round 8's marker pattern (iCost -1: canConstruct refuses it, CvPlayer.cpp 6812; bNeverCapture:
    dropped on capture / trade, CvPlayer.cpp 2534; bNukeImmune; iAsset 0) + bGraphicalOnly (out of the pedia lists)"""
    code, t = m[0], m[1]
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Help', 'TXT_KEY_' + t + '_HELP')
    one('Advisor', 'ADVISOR_GROWTH')
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('bNeverCapture', 1)
    one('bNukeImmune', 1)
    one('iCost', -1)
    one('iAsset', 0)
    one('fVisibilityPriority', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in ALL_MAPS]
              + ['\t\t\t</MapCategoryTypes>']))
    if HIDE_IN_PEDIA:
        one('bGraphicalOnly', 1)
    sort_schema(code, S)
    L = ['\t\t<!-- MARKER (batch KB): %s - granted and withdrawn by HzWorldwright.py (batch KP), never built -->' % code,
         '\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(lines))
    k = WR.kids(el)
    e = WR.era_index(b['_era'])
    v, parts = WR.value(k, e)
    tgt = TARGETS.get(b['_era'], 0.0)
    per = 1000.0 * v / b['cost']
    return v, tgt, per, parts


# ------------------------------------------------------------------ texts of the markers and the help lines
def feeds_of(counter, scope):
    """[(live Type, name, counts_as)] of feeds.tsv for a counter; city markers do not count empire-only feeds"""
    out = []
    for r in FEEDS:
        if r['counter'] != counter:
            continue
        empire_only = 'empire counter only' in (r.get('reason') or '')
        if scope == 'city' and empire_only:
            continue
        b = REFS['buildings'].get(r['live_building']) or {}
        out.append((r['live_building'], b.get('name') or r['live_building'], int(r['counts_as'])))
    return out


NO_ARTICLE = ('MOSE', 'Chek Lap Kok')


def the(name):
    """a name in running English text: 'the Kiel Canal', 'the Upper Rhine Correction', 'Sennacherib's Canal'"""
    if name.startswith('The '):
        return 'the ' + name[4:]
    if "'s " in name or name in NO_ARTICLE:
        return name
    return 'the ' + name


def andlist(names):
    names = [the(n) for n in names]
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]


def wonders_of(code):
    return [b['name'] for b in ITEMS if code in b['req'][1]]


def marker_texts(m):
    code, t, scope, ctr, thr, name = m
    what, work, rule = COUNTER[ctr]
    if thr == 1:
        what = what.replace('plots', 'plot')
    fd = feeds_of(ctr, scope)
    big = [n for _, n, c in fd if c >= 2][:3] or [n for _, n, c in fd][:3]
    ws = wonders_of(code)
    where = ("in this city's radius" if scope == 'city' else 'in your whole empire')
    pedia = ("Not a building but a count the game keeps of works of the land. It stands %s while there are at "
             "least %d %s %s, and it is withdrawn when the count falls below that: when a work is lost or undone, or "
             "the city changes hands. %s. %s %s" % (
                 'in a city' if scope == 'city' else 'in every city of the empire', thr, what, where, rule,
                 ('Great works already standing, such as %s, count as well.' % andlist(big)) if big else '',
                 ('It is required by %s.' % andlist(ws)) if ws else
                 'No great work asks for it yet: it is kept in reserve for later works.'))
    if not big:
        pedia = pedia.replace('  It is required by', ' No great work of the past counts toward it. It is required by')
    pedia = pedia.replace('  ', ' ')
    strategy ='A record of works of the land: it has no effect of its own.'
    helpt = ('Granted automatically while there are at least %d %s %s (%s). It has no effect of its own.'
             % (thr, what, where, work))
    return name, pedia, strategy, helpt


def wonder_help(b):
    op, codes = b['req']
    parts = []
    for c in codes:
        ctr = MK[c][3]
        parts.append('%s (%s%s)' % (MK[c][5], COUNTER[ctr][1],
                                    ('; ' + FEED_NOTE[ctr]) if (FEED_NOTE[ctr] and MK[c][2] == 'city') else ''))
    if op == 'and':
        req = ' and '.join(parts)
    else:
        req = 'either ' + ' or '.join(parts)
    s = 'Requires %s.' % req
    if any(MK[c][2] == 'empire' for c in codes):
        s += ' Works anywhere in your empire count toward the empire totals.'
    return s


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


# ------------------------------------------------------------------ build everything (in memory)
def build():
    keys = [b['key'] for b in ITEMS]
    assert len(keys) == len(set(keys))
    texts = []           # (key, english)
    xml = []
    rows = []
    for b in ITEMS:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        lines = building_xml(b)
        xml += lines
        v, tgt, per, parts = value_of(b, lines)
        b['_value'], b['_target'], b['_per'], b['_parts'] = v, tgt, per, parts
        t = 'TXT_KEY_BUILDING_' + b['key']
        b['_help'] = wonder_help(b)
        texts += [(t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1]),
                  (t + '_HELP', b['_help'])]
        rows.append(b)
    mrows = []
    for m in MARKERS:
        xml += marker_xml(m)
        name, pedia, strategy, helpt = marker_texts(m)
        t = 'TXT_KEY_' + m[1]
        texts += [(t, name), (t + '_PEDIA', pedia), (t + '_STRATEGY', strategy), (t + '_HELP', helpt)]
        mrows.append((m, pedia))
    return xml, texts, rows, mrows


def art_rows(rows):
    art = ['id\tkind\tsubject\tbrief']
    for b in rows:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        art.append('\t'.join((i, 'icon', b['name'], pre + icon + ' ' + pal +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], pre + splash + ' ' + pal +
                              ' %s splash 720 x 480; no readable text, no portrait of a real person.' % kind)))
    # every marker has its own picture (art review, decision 17; painter module art\icons_r12_kb4.py): one emblem per
    # counter; a city threshold as that many pips; an empire threshold inside a gold ring, a diamond = five, a pip = one
    for code, t, scope, ctr, thr, name in MARKERS:
        i = t[len('BUILDING_'):].lower()
        brief = MARKER_ICON[ctr][1]
        if scope == 'city':
            count = '%d small pips below the emblem (the threshold %d)' % (thr, thr)
        else:
            count = ('a gold ring round the emblem and %s below it (the threshold %d: a diamond is five, a pip is one)'
                     % (' and '.join(x for x in ('%d diamond%s' % (thr // 5, 's' if thr // 5 > 1 else '')
                                                 if thr // 5 else '', '%d pip%s' % (thr % 5, 's' if thr % 5 > 1 else '')
                                                 if thr % 5 else '') if x), thr))
        art.append('\t'.join((i, 'icon', 'marker: ' + name,
                              'Any era; a symbol, no place; ' + brief + ' With ' + count + '. Flat, simple symbol on a '
                              'dark round ground, earth brown and water blue. Button icon: readable at 64 px; no text, '
                              'no numerals.')))
    return art + ['']


def painter_ids():
    """the marker ids of the painter's module art\\icons_r12_kb4.py (its MARKERS list)"""
    p = os.path.join(HZ, 'art', 'icons_r12_kb4.py')
    if not os.path.isfile(p):
        return None
    return set(re.findall(r"'(hz_mark_[a-z0-9_]+)'", io.open(p, encoding='utf-8', errors='replace').read()))


def markers_for_kp():
    L = ['marker_type\tcode\tscope\tcounter\tthreshold\tplay_name\tcount_rule\tfeeds (live Type:counts_as)\t'
         'feeds_verified\trequired_by']
    for code, t, scope, ctr, thr, name in MARKERS:
        fd = feeds_of(ctr, scope)
        ok = all(ft in LIVE_TYPES and ft in REFS['buildings'] for ft, _, _ in fd)
        rule = COUNTER[ctr][2] + (' (city: plots of the city radius; cumulative - a city at or above a higher '
                                  'threshold also holds every lower marker of the counter)' if scope == 'city' else
                                  ' (empire: the sum over all cities of the player + the empire-only feeds; the '
                                  'marker stands in EVERY city of the player while the total holds)')
        L.append('\t'.join((t, code, scope, ctr, str(thr), name, rule,
                            ' '.join('%s:%d' % (ft, c) for ft, _, c in fd),
                            'all live' if ok else 'MISSING', ', '.join(wonders_of(code)) or '(reserve)')))
    return L + ['']


def table(rows):
    L = ['type\tclass\tname\ttech\tcol\tcost_col\tera\tiCost\tplan_iCost\tgates\tvalue\tper1000\tera_median\tratio\t'
         'effect']
    for b in rows:
        pw = PLANW.get('BUILDING_' + b['key'], {})
        gates = '%s %s' % (b['req'][0].upper(), '+'.join(b['req'][1]))
        if b.get('river'):
            gates += '; river'
        if b.get('water'):
            gates += '; coast (area 10+)'
        if b.get('terrain'):
            gates += '; desert / dunes / scrub nearby'
        L.append('\t'.join(str(x) for x in (
            'BUILDING_' + b['key'], b['cls'], b['name'], b['tech'], b['_x'], b['_cc'],
            b['_era'].replace('C2C_ERA_', '').title(), b['cost'], pw.get('iCost (house rule)', '?'), gates,
            '%.1f' % b['_value'], '%.2f' % b['_per'], '%.2f' % b['_target'],
            '%.2f' % (b['_per'] / b['_target'] if b['_target'] else 0), b['effect'])))
    for code, t, scope, ctr, thr, name in MARKERS:
        L.append('\t'.join((t, 'MARKER', name, '-', '-', '-', '-', '-1', '-', '%s %s >= %d' % (scope, ctr, thr),
                            '-', '-', '-', '-', 'hidden marker (no effect)')))
    return L + ['']


# ------------------------------------------------------------------ checks
def run_checks(xml, texts, rows):
    errs, warns = [], []
    mine = set('BUILDING_' + b['key'] for b in ITEMS) | set(m[1] for m in MARKERS)
    plan_techs = set(t for t, r in PLAN12.items() if r.get('round') == '12')
    # 1. every Type named exists live, in the plan or in this batch
    doc = '\n'.join(xml)
    for t in sorted(set(re.findall(r'>([A-Z][A-Z0-9_]+)<', doc))):
        if t.startswith(('TXT_KEY_', 'ART_DEF_')):
            continue
        if t in mine or t in LIVE_TYPES or t in plan_techs:
            continue
        errs.append('unknown Type %s' % t)
    for b in ITEMS:
        if b['tech'].startswith('TECH_HZ_') and b['tech'] not in LIVE_TYPES and b['tech'] not in KT_TYPES:
            errs.append('%s: technology %s is neither live nor in tech_types_KT.tsv' % (b['key'], b['tech']))
        if b['_x'] <= 26:
            errs.append('%s: technology %s at column %d (cut-off 26)' % (b['key'], b['tech'], b['_x']))
    # 2. my Types and keys are new
    for t in sorted(mine):
        if t in LIVE_TYPES:
            errs.append('Type %s exists live' % t)
        for d in ('ART_DEF_' + t, 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]):
            if d in LIVE_TYPES:
                errs.append('art define %s exists live' % d)
    seen = set()
    for k, v in texts:
        if k in seen:
            errs.append('text key %s twice' % k)
        seen.add(k)
        if k in LIVE_KEYS:
            errs.append('text key %s exists live' % k)
        try:
            check_text(k, v)
        except AssertionError as e:
            errs.append('text %s: %s' % (k, e))
    # 3. costs (house rule) and values
    for b in rows:
        if b['cls'] == 'WW' and b['_per'] < b['_target']:
            errs.append('%s: value %.2f per 1000 below the era median %.2f' % (b['key'], b['_per'], b['_target']))
        if b['cls'] == 'NW' and b['_per'] < 1.5 * b['_target']:
            warns.append('%s: NW value %.2f per 1000 below 1.5 x the era median' % (b['key'], b['_per']))
        if b['cls'] == 'WW' and b['_per'] > 1.6 * b['_target']:
            warns.append('%s: value %.2f per 1000 above 1.6 x the era median' % (b['key'], b['_per']))
    # 4. text lengths
    for b in rows:
        n = len(T[b['key']][0].split())
        if not 80 <= n <= 140:
            errs.append('%s: pedia %d words (80-140)' % (b['key'], n))
        elif n > 120:
            warns.append('%s: pedia %d words (author brief: 60-120; KB brief: 80-140)' % (b['key'], n))
        if re.search(r'\d', T[b['key']][1]):
            errs.append('%s: strategy text holds a number' % b['key'])
    for k, v in texts:
        if k.endswith('_PEDIA') and '_MARK_' in k:
            n = len(v.split())
            if not 60 <= n <= 120:
                errs.append('%s: marker pedia %d words (60-120)' % (k, n))
    # 5. markers: never replaced, never obsolete, no tech; plan Types
    planm = set(r['type'] for r in PLANM)
    for code, t, scope, ctr, thr, name in MARKERS:
        if t not in planm:
            errs.append('marker %s not in plan\\markers.tsv' % t)
    for r in PLANM:
        if r['type'] not in mine:
            errs.append('plan marker %s not made' % r['type'])
    for blk in re.findall(r'<BuildingInfo>.*?</BuildingInfo>', doc, re.S):
        t = re.search(r'<Type>([^<]+)</Type>', blk).group(1)
        if '_MARK_' in t:
            for bad in ('PrereqTech', 'ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding', 'TechTypes'):
                if '<%s>' % bad in blk:
                    errs.append('marker %s carries %s' % (t, bad))
        else:
            for bad in ('ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding'):
                if '<%s>' % bad in blk:
                    errs.append('wonder %s carries %s (round 11 wonders never obsolete)' % (t, bad))
    # 6. feeds are live
    for r in FEEDS:
        if r['live_building'] not in REFS['buildings']:
            errs.append('feed %s is not a live building' % r['live_building'])
    # 7. every plan wonder made, nothing extra
    for t in PLANW:
        if t not in mine:
            errs.append('plan wonder %s not made' % t)
    # 8. global-bonus targets are live buildings
    for b in ITEMS:
        for bt, _ in b.get('gbec', []):
            if bt not in REFS['buildings']:
                errs.append('%s: GlobalBuildingExtraCommerces names %s (not live)' % (b['key'], bt))
    # 8b. every marker icon id has a scene in the painter's module, and nothing is left over there; no alias rows
    pids = painter_ids()
    mids = set(m[1][len('BUILDING_'):].lower() for m in MARKERS)
    if pids is None:
        warns.append('art\\icons_r12_kb4.py not found: marker icon ids not checked against the painter')
    else:
        for i in sorted(mids - pids):
            errs.append('marker icon %s has no scene in art\\icons_r12_kb4.py' % i)
        for i in sorted(pids - mids):
            errs.append('art\\icons_r12_kb4.py paints %s, which is no marker of this batch' % i)
    for row in art_rows(rows)[1:]:
        if row and row.split('\t')[3].startswith('='):
            errs.append('art row %s is an alias (every marker has its own picture)' % row.split('\t')[0])
    # 9. well-formed XML
    try:
        ET.fromstring('<r>' + doc + '</r>')
    except ET.ParseError as e:
        errs.append('XML not well formed: %s' % e)
    return errs, warns


def main(argv):
    check = '--check' in argv
    xml, texts, rows, mrows = build()
    errs, warns = run_checks(xml, texts, rows)
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch KB (round 12 "Worldwright", Act I): the great works of the land - %d World '
            'Wonders, %d National Wonders and %d hidden marker buildings. Generated by _work/gen_kb.py - do not '
            'edit by hand. -->' % (sum(1 for b in ITEMS if b['cls'] == 'WW'), sum(1 for b in ITEMS if b['cls'] == 'NW'),
                                   len(MARKERS)),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons batch KB (round 12): texts of the great works of the land. Generated by _work/gen_kb.py. -->',
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    if not check:
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_KB_CIV4BuildingInfos.xml'),
              head + xml + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])
        write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_KB_CIV4GameText.xml'), tx)
        art = art_rows(rows)
        write(os.path.join(OUT, 'art_KB.tsv'), art)
        write(os.path.join(HERE, 'art_KB.tsv'), art)
        write(os.path.join(HERE, 'table_KB.tsv'), table(rows))
        write(os.path.join(HERE, 'markers_for_KP.tsv'), markers_for_kp())
    print('KB: %d wonders + %d markers %s' % (len(ITEMS), len(MARKERS), 'checked' if check else 'written'))
    for b in rows:
        pw = PLANW.get('BUILDING_' + b['key'], {})
        pc = pw.get('iCost (house rule)', '?')
        mult = 2.0 if b['cls'] == 'NW' else 1.0
        print('%-2s %-28s x%-4s cc%-3s %-11s cost %6d (plan %6s) v %6.1f /1000 %5.2f  x%.2f of %s median%s' % (
            b['cls'], b['key'][3:][:28], b['_x'], b['_cc'], b['_era'].replace('C2C_ERA_', '')[:11], b['cost'], pc,
            b['_value'], b['_per'], b['_per'] / b['_target'], 'era' if mult == 1 else 'era (NW aim 2.0)',
            '' if b['cls'] == 'NW' or b['_per'] >= 0.97 * b['_target'] else '  <- rebalance would raise'))
    for w in warns:
        print('WARN', w)
    for e in errs:
        print('ERROR', e)
    print('ERRORS: %d  WARNINGS: %d' % (len(errs), len(warns)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
