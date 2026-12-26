# -*- coding: utf-8 -*-
"""Round 8 "Crescendo": the tables every round-8 tool reads (names_r8.py, validate_r8.py).

    python hz_r8.py status        what the plan files hold right now

Sources (HorizonsDev\\content\\r8, override with environment HZ_R8_DIR for proofs):
  TECH_PLAN_R8.tsv     authoritative plan (rows with round 8); while it has no round-8 row, TECH_DRAFT_R8.tsv is used
  TECH_DRAFT_R8.tsv    the coordinator's picks: thread type name era from also to note
  CIVICS_PLAN_R8.tsv   batch category type name era tech idea (when it exists)
  cost_levels_r8.tsv   per live grid column: cost_col and the median costs
  names_existing_r8.tsv every Type and display name of the game today (kind type name source hz_batch tech_era state
                       tech bclass dead)
Fixed Types: ROUND8_GUIDE.md sections 1.3 and 5.2 (FIXED below).
"""
import collections
import csv
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))     # HZ\content\r8\tools_wip
if not os.path.isdir(os.path.join(HZ, 'staging')):           # after the merge this file lives in HZ\tools
    HZ = os.path.dirname(HERE)
R8 = os.environ.get('HZ_R8_DIR') or os.path.join(HZ, 'content', 'r8')
MOD = os.path.dirname(HZ)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
CIVICS = os.path.join(R8, 'CIVICS_PLAN_R8.tsv')
NAMES = os.path.join(R8, 'names_existing_r8.tsv')
COST_LEVELS = os.path.join(R8, 'cost_levels_r8.tsv')
TECH_COLUMNS = os.path.join(R8, 'tech_columns_r8.tsv')
R7_COSTCOLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')

# ------------------------------------------------------------------ batch registry (guide 1.1)
THREADS = collections.OrderedDict([
    ('CA', ('ARENA', 'the Arena')), ('CB', ('BRUSH', 'the Brush')), ('CS', ('STAGE', 'the Stage')),
    ('CT', ('TALE', 'the Tale')), ('CI', ('INN', 'the Inn')), ('CL', ('LENS', 'the Lens')),
    ('CF', ('FLASK', 'the Flask')), ('CM', ('MINE', 'the Mine')), ('CW', ('WHEEL', 'the Wheel')),
    ('CV', ('WING', 'the Wing')), ('CD', ('SEAL', 'the Seal')), ('CH', ('SHADOW', 'the Shadow')),
    ('CR', ('WALL', 'the Wall')), ('CU', ('BELL', 'the Bell')), ('CP', ('ALTAR', 'the Altar')),
    ('CZ', ('BEAST', 'the Beast')), ('CG', ('GROVE', 'the Grove')), ('CC', ('CLOUD', 'the Cloud')),
    ('CO', ('HOME', 'the Home')), ('CN', ('MIND', 'the Mind')),
])
THREAD_WORDS = [w for w, _ in THREADS.values()]
DESTINIES = collections.OrderedDict([
    ('DS', 'the Swarm'), ('DV', 'the Voyage'), ('DG', 'the Garden'), ('DC', 'the Concord'), ('DK', 'the Chronicle'),
    ('DF', 'the Great Filters'),
])
BATCHES = collections.OrderedDict()
for _b, (_w, _n) in THREADS.items():
    BATCHES[_b] = ('thread', _n)
for _b, _n in DESTINIES.items():
    BATCHES[_b] = ('destiny', _n)
BATCHES['DA'] = ('core', 'destiny core: victories, Python, catch-up event, re-homes')
for _b, _n in (('VP', 'civics: the Purpose category'), ('VA', 'civics in live categories'),
               ('VB', 'civics in live categories')):
    BATCHES[_b] = ('civics', _n)
STORY_BATCHES = collections.OrderedDict([
    ('ZD', ('CA', 'CB', 'CS', 'CT', 'CI')), ('ZE', ('CL', 'CF', 'CM', 'CW', 'CV')),
    ('ZF', ('CD', 'CH', 'CR', 'CU', 'CP')), ('ZG', ('CZ', 'CG', 'CC', 'CO', 'CN')),
])
for _b, _t in STORY_BATCHES.items():
    BATCHES[_b] = ('stories', 'stories of threads ' + ' '.join(_t))
for _b, _n in (('MA', 'units Prehistoric-Classical'), ('MB', 'units Medieval-Renaissance'),
               ('MC', 'units Industrial-Atomic'), ('MD', 'units Information-Stellar on Earth'),
               ('MS', 'the Fleet of Sol'), ('MU', 'culture units')):
    BATCHES[_b] = ('units', _n)
for _b, _n in (('NS', 'space promotions'), ('NT', 'tradition promotions'), ('NV', 'role promotions')):
    BATCHES[_b] = ('promotions', _n)
BATCHES['FA'] = ('faith', 'religions 1-3')
BATCHES['FB'] = ('faith', 'religions 4-6')
BATCHES['FC'] = ('firms', 'corporations')
BATCHES['YP'] = ('property', 'Preparedness')
BATCHES['YS'] = ('specialists', 'three specialists')
BATCHES['YE'] = ('espionage', 'espionage missions')
for _b, _n in (('WA', 'animals'), ('WC', 'native cultures'), ('WI', 'improvements and routes'),
               ('WT', 'living worlds')):
    BATCHES[_b] = ('world', _n)
BATCHES['JA'] = ('projects', 'projects of all ages')
BATCHES['XA'] = ('almanac', 'buildings and wonders on live technologies')
BATCHES['KY'] = ('guide', 'generated guide pages')
R8_BATCHES = list(BATCHES)

# ------------------------------------------------------------------ fixed Types (guide 1.3, 5.2)
# Type -> (kind, display name or '' when the author chooses it, batch that defines it)
FIXED = collections.OrderedDict()
for _b, (_w, _n) in THREADS.items():
    FIXED['BUILDING_HZ_CAPSTONE_' + _w] = ('building', '', _b)
for _b, (_w, _n) in THREADS.items():
    FIXED['PROMOTION_HZ_TRADITION_' + _w] = ('promotion', '', 'NT')
for _t in ('ENVOY', 'ATHLETE', 'WARDEN'):
    FIXED['SPECIALIST_HZ_' + _t] = ('specialist', '', 'YS')     # guide 1.3 fixes the Types only
FIXED['SPECIALIST_HZ_WARDEN'] = ('specialist', 'Civil Warden', 'YS')  # coordinator 2026-11-15 (a live unit is "Warden")
FIXED['PROPERTY_HZ_PREPAREDNESS'] = ('property', 'Preparedness', 'YP')
for _t in ('VOYAGE', 'GARDEN', 'CONCORD', 'CHRONICLE'):
    FIXED['VICTORY_HZ_' + _t] = ('victory', '', 'DA')
FIXED['DIPLOVOTE_HZ_SOL_ASSEMBLY'] = ('votesource', '', 'DC')
FIXED['BUILDING_HZ_SOL_ASSEMBLY'] = ('building', '', 'DC')
FIXED['CIVICOPTION_HZ_PURPOSE'] = ('civicoption', 'Purpose', 'VP')
# stations: Type -> (destiny batch, number, display name, kind: nw | marker | finale)
STATIONS = collections.OrderedDict([
    ('BUILDING_HZ_VOYAGE_CARTOGRAPHY', ('DV', 1, 'Institute of Stellar Cartography', 'nw')),
    ('BUILDING_HZ_VOYAGE_PRECURSORS', ('DV', 2, 'Precursor Probe Program', 'nw')),
    ('BUILDING_HZ_VOYAGE_FLEET_AWAY', ('DV', 3, 'The Fleet Is Away', 'marker')),
    ('BUILDING_HZ_VOYAGE_LANDFALL', ('DV', 4, 'Word of Landfall', 'marker')),
    ('BUILDING_HZ_VOYAGE_FINALE', ('DV', 5, 'Beacon of the Daughter Worlds', 'finale')),
    ('BUILDING_HZ_GARDEN_INSTITUTE', ('DG', 1, 'Institute of Planetary Ecology', 'nw')),
    ('BUILDING_HZ_GARDEN_RESTORATION', ('DG', 2, 'The Great Restoration', 'nw')),
    ('BUILDING_HZ_GARDEN_GREEN_MARS', ('DG', 3, 'The Greening of Mars', 'marker')),
    ('BUILDING_HZ_GARDEN_LIVING_WORLDS', ('DG', 4, 'Three Living Worlds', 'marker')),
    ('BUILDING_HZ_GARDEN_FINALE', ('DG', 5, 'The Garden of Worlds', 'finale')),
    ('BUILDING_HZ_CONCORD_ENVOYS', ('DC', 1, 'School of Interplanetary Envoys', 'nw')),
    ('BUILDING_HZ_CONCORD_SPEAKER', ('DC', 2, 'First Speaker of Sol', 'marker')),
    ('BUILDING_HZ_CONCORD_CHARTER', ('DC', 3, 'The Charter of Sol', 'marker')),
    ('BUILDING_HZ_CONCORD_OPEN_SKIES', ('DC', 4, 'Open Skies', 'marker')),
    ('BUILDING_HZ_CONCORD_FINALE', ('DC', 5, 'The Concord of Sol', 'finale')),
    ('BUILDING_HZ_CHRONICLE_HALL', ('DK', 1, 'Hall of the Ages', 'nw')),
    ('BUILDING_HZ_CHRONICLE_CRAFTS', ('DK', 2, 'The Crafts Remembered', 'marker')),
    ('BUILDING_HZ_CHRONICLE_WONDERS', ('DK', 3, 'The Wonders Kept', 'marker')),
    ('BUILDING_HZ_CHRONICLE_FINALE', ('DK', 4, 'The Long Chronicle', 'finale')),
])
for _t, (_b, _i, _n, _k) in STATIONS.items():
    FIXED[_t] = ('building', _n, _b)
FIXED['BUILDING_HZ_SWARM_FOUNDRY'] = ('building', 'Foundry of the Swarm', 'DS')
FIXED['BUILDING_HZ_FILTERS_VIGIL'] = ('building', 'The Long Vigil', 'DF')
FIXED['BUILDING_HZ_FILTERS_ACCEPTED'] = ('building', '', 'DF')
FIXED['BUILDING_HZ_FILTERS_DECLINED'] = ('building', '', 'DF')
MARKERS = set(t for t, v in STATIONS.items() if v[3] == 'marker') | set(['BUILDING_HZ_FILTERS_ACCEPTED',
                                                                           'BUILDING_HZ_FILTERS_DECLINED'])
VICTORY_TYPES = ['VICTORY_HZ_' + t for t in ('VOYAGE', 'GARDEN', 'CONCORD', 'CHRONICLE')]

# Thread capstone pairs a destiny's first station (or helper) needs (guide 5.2)
STATION_CAPSTONES = {
    'BUILDING_HZ_VOYAGE_CARTOGRAPHY': ('LENS', 'WING'), 'BUILDING_HZ_GARDEN_INSTITUTE': ('GROVE', 'CLOUD'),
    'BUILDING_HZ_CONCORD_ENVOYS': ('SEAL', 'ALTAR'), 'BUILDING_HZ_CHRONICLE_HALL': ('TALE', 'BRUSH'),
    'BUILDING_HZ_SWARM_FOUNDRY': ('FLASK', 'MINE'), 'BUILDING_HZ_FILTERS_VIGIL': ('WALL', 'BELL'),
}
# the technology named for station 1 (guide 5.2), by display name in the plan
STATION_TECH = {'BUILDING_HZ_VOYAGE_CARTOGRAPHY': 'Exo-Earth Imaging', 'BUILDING_HZ_GARDEN_INSTITUTE': 'Ecopoiesis',
                'BUILDING_HZ_CONCORD_ENVOYS': 'Commons Governance', 'BUILDING_HZ_CHRONICLE_HALL': 'Deep-Time Archives'}
DESTINY_VICTORY = {'DV': 'VICTORY_HZ_VOYAGE', 'DG': 'VICTORY_HZ_GARDEN', 'DC': 'VICTORY_HZ_CONCORD',
                   'DK': 'VICTORY_HZ_CHRONICLE'}
# section 3 item 3: who may give the new specialists slots
SPECIALIST_OWNERS = {'SPECIALIST_HZ_ENVOY': ('CD', 'CP', 'CT', 'DC'), 'SPECIALIST_HZ_ATHLETE': ('CA', 'CS', 'CI'),
                     'SPECIALIST_HZ_WARDEN': ('CU', 'CR', 'CH')}
# section 3 item 4 / 9.1: who puts Preparedness sources on buildings, and the three sizes
PREPAREDNESS = 'PROPERTY_HZ_PREPAREDNESS'
PREPAREDNESS_OWNERS = ('CU', 'CR', 'CH', 'CC', 'CO', 'YP', 'DF', 'YS')
PREPAREDNESS_SIZES = (2, 5, 10)
# section 8.1: religion -> TGA index (by words of the display name)
RELIGION_TGA = [('dreaming', 29), ('bon', 30), ('mithra', 31), ('mani', 32), ('spiritis', 33), ('gaia', 34)]

# ------------------------------------------------------------------ the loader's literal paths (DLL)
# kind -> (file root the loader matches after the LAST "_civ4", root element, list element, Type prefix of the pack)
# source: HZ\engine\c2c\Sources\CvXMLLoadUtilitySet.cpp, the LoadGlobalClassInfo calls 593-1051
KINDS8 = collections.OrderedDict([
    ('VictoryInfo', ('civ4victoryinfo', 'Civ4VictoryInfo', 'VictoryInfos', 'VICTORY_HZ_')),             # 793
    ('PropertyInfo', ('civ4propertyinfos', 'Civ4PropertyInfos', 'PropertyInfos', 'PROPERTY_HZ_')),      # 796
    ('SpecialistInfo', ('civ4specialistinfos', 'Civ4SpecialistInfos', 'SpecialistInfos', 'SPECIALIST_HZ_')),  # 797
    ('VoteSourceInfo', ('civ4votesourceinfos', 'Civ4VoteSourceInfos', 'VoteSourceInfos', 'DIPLOVOTE_HZ_')),  # 798
    ('ReligionInfo', ('civ4religioninfo', 'Civ4ReligionInfo', 'ReligionInfos', 'RELIGION_HZ_')),        # 801
    ('RouteInfo', ('civ4routeinfos', 'Civ4RouteInfos', 'RouteInfos', 'ROUTE_HZ_')),                     # 814
    ('UnitCombatInfo', ('civ4unitcombatinfos', 'Civ4UnitCombatInfos', 'UnitCombatInfos', 'UNITCOMBAT_HZ_')),  # 817
    ('PromotionLineInfo', ('civ4promotionlineinfos', 'Civ4PromotionLineInfos', 'PromotionLineInfos',
                           'PROMOTIONLINE_HZ_')),                                                        # 819
    ('CorporationInfo', ('civ4corporationinfo', 'Civ4CorporationInfo', 'CorporationInfos', 'CORPORATION_HZ_')),  # 823
    ('EspionageMissionInfo', ('civ4espionagemissioninfo', 'Civ4EspionageMissionInfo', 'EspionageMissionInfos',
                              'ESPIONAGEMISSION_HZ_')),                                                  # 1048
    ('SpawnInfo', ('civ4spawninfos', 'Civ4SpawnInfos', 'SpawnInfos', 'SPAWN_HZ_')),                     # 1051
    ('GameOptionInfo', ('civ4gameoptioninfos', 'Civ4GameOptionInfos', 'GameOptionInfos', 'GAMEOPTION_HZ_')),  # 773
    ('TerrainInfo', ('civ4terraininfos', 'Civ4TerrainInfos', 'TerrainInfos', 'TERRAIN_HZ_')),           # 782
    # kinds the live validator knows already; their loader paths for the root check
    ('PromotionInfo', ('civ4promotioninfos', 'Civ4PromotionInfos', 'PromotionInfos', 'PROMOTION_HZ_')),  # 821
    ('ProjectInfo', ('civ4projectinfo', 'Civ4ProjectInfo', 'ProjectInfos', 'PROJECT_HZ_')),             # 857
    ('VoteInfo', ('civ4voteinfo', 'Civ4VoteInfo', 'VoteInfos', 'VOTE_HZ_')),                            # 1031
    ('ImprovementInfo', ('civ4improvementinfos', 'Civ4ImprovementInfos', 'ImprovementInfos', 'IMPROVEMENT_HZ_')),  # 816
    ('BuildInfo', ('civ4buildinfos', 'Civ4BuildInfos', 'BuildInfos', 'BUILD_HZ_')),                     # 836
    ('FeatureInfo', ('civ4featureinfos', 'Civ4FeatureInfos', 'FeatureInfos', 'FEATURE_')),              # 800
    ('BuildingInfo', ('civ4buildinginfos', 'Civ4BuildingInfos', 'BuildingInfos', 'BUILDING_HZ_')),      # 833
    ('UnitInfo', ('civ4unitinfos', 'Civ4UnitInfos', 'UnitInfos', 'UNIT_HZ_')),                          # 842
    ('EventInfo', ('civ4eventinfos', 'Civ4EventInfos', 'EventInfos', 'EVENT_HZ_')),                     # 882
    ('EventTriggerInfo', ('civ4eventtriggerinfos', 'Civ4EventTriggerInfos', 'EventTriggerInfos', 'EVENTTRIGGER_HZ_')),  # 883
    ('BonusInfo', ('civ4bonusinfos', 'Civ4BonusInfos', 'BonusInfos', 'BONUS_HZ_')),                     # 811
    ('CivicInfo', ('civ4civicinfos', 'Civ4CivicInfos', 'CivicInfos', 'CIVIC_HZ_')),                     # 834
    ('CivicOptionInfo', ('civ4civicoptioninfos', 'Civ4CivicOptionInfos', 'CivicOptionInfos', 'CIVICOPTION_HZ_')),  # 789
    ('OutcomeInfo', ('civ4outcomeinfos', 'Civ4OutcomeInfos', 'OutcomeInfos', 'OUTCOME_HZ_')),           # 837
    ('MissionInfo', ('civ4missioninfos', 'Civ4MissionInfos', 'MissionInfos', 'MISSION_HZ_')),           # 841
    # 810: the root has no "CIV4": a module file is loaded only when called exactly HeritageInfos.xml
    ('HeritageInfo', ('heritageinfos', 'C2C_HeritageInfos', 'HeritageInfos', 'HERITAGE_HZ_')),
    ('RouteModelInfo', ('civ4routemodelinfos', 'Civ4RouteModelInfos', 'RouteModelInfos', '')),          # 1002
])
# kinds that are NEW to the validator (no live kind, no tag corpus in hz_refs.json)
NEW_KINDS = ('VictoryInfo', 'PropertyInfo', 'VoteSourceInfo', 'ReligionInfo', 'RouteInfo', 'UnitCombatInfo',
             'PromotionLineInfo', 'CorporationInfo', 'EspionageMissionInfo', 'SpawnInfo', 'GameOptionInfo',
             'HeritageInfo', 'RouteModelInfo')

ERA_ORDER = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC',
             'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'STELLAR']


def era_type(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        return s
    if s == 'STELLAR':
        return 'C2C_ERA_GALACTIC'
    return 'C2C_ERA_' + s if s else ''


def read_tsv(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8-sig', newline='') as f:
        return [dict((k.strip(), (v or '').strip()) for k, v in r.items() if k) for r in csv.DictReader(f, delimiter='\t')]


def _int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def load_tech_plan():
    """(techs, source) - Type -> {thread, name, era, cost_col, cost, state} for every round-8 technology.

    The plan's round-8 rows when it has any ('final'); else the draft's rows ('draft': no cost column yet)."""
    out = collections.OrderedDict()
    plan = read_tsv(PLAN) or []
    rows8 = [r for r in plan if r.get('round') == '8']
    if rows8:
        for r in rows8:
            out[r['type']] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                              'cost_col': _int(r.get('cost_col')), 'cost': _int(r.get('cost')),
                              'x': _int(r.get('x_new')), 'y': _int(r.get('y')), 'state': 'final',
                              'or': r.get('or', ''), 'and': r.get('and', ''), 'leaf_under': r.get('leaf_under', '')}
        return out, 'plan'
    for r in read_tsv(DRAFT) or []:
        if not r.get('type'):
            continue
        out[r['type']] = {'thread': r.get('thread', ''), 'name': r.get('name', ''), 'era': r.get('era', ''),
                          'cost_col': None, 'cost': None, 'x': None, 'y': None, 'state': 'draft',
                          'or': '', 'and': '', 'leaf_under': ''}
    return out, 'draft'


def load_proposed_techs(plan=None):
    """Type -> {thread, name, era, state 'proposed', source} of the technologies round-8 batches PROPOSE in their own
    techs_<B>.tsv (the religions' founding technologies of FA / FB: guide 8.1 - the architect places them) and that
    the plan does not hold yet"""
    plan = plan if plan is not None else load_tech_plan()[0]
    out = collections.OrderedDict()
    for b in R8_BATCHES:
        p = os.path.join(STAGING, b, 'techs_%s.tsv' % b)
        for r in read_tsv(p) or []:
            t = r.get('type') or ''
            if not t.startswith('TECH_HZ_') or t in plan or t in out:
                continue
            out[t] = {'thread': b, 'name': r.get('name', ''), 'era': r.get('era', ''), 'cost_col': None, 'cost': None,
                      'x': None, 'y': None, 'state': 'proposed', 'or': '', 'and': '',
                      'leaf_under': r.get('leaf_under', ''), 'source': 'techs_%s.tsv' % b}
    return out


def thread_techs(batch, plan=None):
    plan = plan if plan is not None else load_tech_plan()[0]
    return [t for t, p in plan.items() if p['thread'] == batch]


def load_civics_plan():
    """Type -> {batch, option, name, era, tech} of CIVICS_PLAN_R8.tsv (empty while the file does not exist)."""
    out = collections.OrderedDict()
    for r in read_tsv(CIVICS) or []:
        low = dict((k.lower(), v) for k, v in r.items())
        t = low.get('type') or ''
        if not t:
            continue
        out[t] = {'batch': low.get('batch', ''), 'option': low.get('category') or low.get('option') or '',
                  'name': low.get('name') or low.get('display name') or low.get('display_name') or '',
                  'era': low.get('era', ''),
                  # the plan may annotate a technology ("TECH_X (scouted)"): the Type is the first word
                  'tech': ((low.get('tech') or low.get('technology') or '').split() or [''])[0]}
    return out


def load_cost_levels():
    """cost_col -> {'REG': n, 'NW': n, 'WW': n, 'unit': median} from cost_levels_r8.tsv (rule_* columns)."""
    out = {}
    for r in read_tsv(COST_LEVELS) or []:
        cc = _int(r.get('cost_col'))
        if cc is None:
            continue
        old = out.get(cc)
        rec = {'REG': _int(r.get('rule_REG')), 'NW': _int(r.get('rule_NW')), 'WW': _int(r.get('rule_WW')),
               'unit': _int(r.get('median_unit')), 'min_unit': _int(r.get('min_unit')),
               'max_unit': _int(r.get('max_unit')), 'era': r.get('era', '')}
        if old:     # two grid columns of one cost column: the widest unit range
            for k, f in (('min_unit', min), ('max_unit', max)):
                vals = [v for v in (old.get(k), rec.get(k)) if v is not None]
                rec[k] = f(vals) if vals else None
        out[cc] = rec
    return out


def status():
    plan, src = load_tech_plan()
    print('technologies of round 8: %d (from the %s)' % (len(plan), src))
    per = collections.Counter(p['thread'] for p in plan.values())
    print('  ' + ', '.join('%s %d' % (k, v) for k, v in sorted(per.items())))
    civ = load_civics_plan()
    print('civics plan: %s' % ('%d civics' % len(civ) if civ else 'not there yet (%s)' % CIVICS))
    print('fixed Types: %d (%d stations, %d markers)' % (len(FIXED), len(STATIONS), len(MARKERS)))
    present = [b for b in R8_BATCHES if os.path.isdir(os.path.join(STAGING, b))]
    print('round-8 batch folders staged: %s' % (' '.join(present) or 'none'))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        status()
    else:
        print(__doc__)
