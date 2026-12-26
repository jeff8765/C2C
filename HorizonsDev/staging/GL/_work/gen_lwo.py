# -*- coding: utf-8 -*-
"""Round 10 "Strata", batches GL (land, 13), GW (water, 5), GO (space, 2).

    python gen_lwo.py [--check]          (--check: build everything in memory, verify, write nothing)

The numbers come from ONE table: HorizonsDev\\content\\r10\\CONTENT_R10.tsv (rows of batch GL / GW / GO), parsed
here. Live facts (who carries a build, the FeatureStructs to copy, the sea resources of Fishing Boats, which Types
exist) come from _work\\live_lwo.json, written by lwo_live.py from the installed game. Texts beyond the table's
name and first pedia line: lwo_texts.py. The art fallbacks (no new model exists yet) are the ART table below.

Writes, for B in GL GW GO, under HorizonsDev\\staging\\<B>\\:
    Modules\\Horizons\\Horizons_<B>_CIV4ImprovementInfos.xml        new complementary Types (bSecondaryLayer 1 + marks)
    Modules\\Horizons\\Horizons_<B>_CIV4ArtDefines_Improvement.xml  art defines (fallback live models)
    Modules\\Horizons\\Horizons_<B>_CIV4BuildInfos.xml              one build per Type
    Modules\\Horizons\\zDepend_Horizons_<B>_CIV4UnitInfos.xml       the builds given to live workers (merge entries)
    XML\\GameText\\Modules\\Horizons\\Horizons_<B>_CIV4GameText.xml
    art_<B>.tsv                                                     models and buttons still to make
Needs the DLL rebuilt8 and the schema lines of R10\\engine\\core1\\xml\\C2C_CIV4TerrainSchema.xml (three layer tags).
"""
import csv
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lwo_texts as TX  # noqa: E402

HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
TSV = os.path.join(HZ, 'content', 'r10', 'CONTENT_R10.tsv')
LIVE = json.load(io.open(os.path.join(HERE, 'live_lwo.json'), encoding='utf-8'))
BATCHES = ('GL', 'GW', 'GO')
NL = '\n'
I3 = '\t\t\t'
MARKS = ('CROPLAND', 'PASTURE', 'WOODLAND', 'PRESERVE', 'SOLAR', 'WIND', 'WIND_SEA', 'WATERWORKS', 'MINING',
         'INDUSTRY', 'SETTLEMENT', 'MILITARY', 'WATER_SURFACE', 'SEABED', 'AIRSPACE', 'SPACE_COLLECTOR')  # decision 14
YIELD_NAMES = {'food': 0, 'production': 1, 'commerce': 2}

# key -> (model id of plan section 7 or 'LIVE', art define whose NIF / KFM is the fallback, fScale or None = the
#         donor's, art define whose button is reused, what still needs painting)
ART = {
    'APIARY':            ('D1', 'ART_DEF_IMPROVEMENT_HUNTING_CAMP', 0.5, 'ART_DEF_IMPROVEMENT_PASTURE'),
    'WAYSIDE_SHRINE':    ('E3', 'ART_DEF_IMPROVEMENT_ANCIENT_TEMPLE', 0.3, 'ART_DEF_IMPROVEMENT_ANCIENT_TEMPLE'),
    'TERRACES':          ('D2', 'ART_DEF_IMPROVEMENT_FARM', None, 'ART_DEF_IMPROVEMENT_FARM'),
    'QANAT':             ('D6', 'ART_DEF_IMPROVEMENT_WINDTRAP', 0.6, 'ART_DEF_IMPROVEMENT_GROUNDWATER_WELL'),
    'HEDGEROWS':         ('D3', 'ART_DEF_IMPROVEMENT_YOUNG_FOREST', 0.5, 'ART_DEF_IMPROVEMENT_TREEFARM'),
    'SHELTERBELT':       ('D4', 'ART_DEF_IMPROVEMENT_TREEFARM', 0.6, 'ART_DEF_IMPROVEMENT_HYBRID_FOREST'),
    'WAYSIDE_INN':       ('E4', 'ART_DEF_IMPROVEMENT_COTTAGE', 0.7, 'ART_DEF_IMPROVEMENT_COTTAGE'),
    'PUMPJACK':          ('E5', 'ART_DEF_IMPROVEMENT_HYDROCARBON_WELL', 0.7, 'ART_DEF_IMPROVEMENT_HYDROCARBON_WELL'),
    'BROADCAST_MAST':    ('LIVE', 'ART_DEF_IMPROVEMENT_RADIO_TOWER', 1.8, 'ART_DEF_IMPROVEMENT_RADIO_TOWER'),
    'CENTRE_PIVOT':      ('D5', 'ART_DEF_IMPROVEMENT_GREENHOUSE', 0.6, 'ART_DEF_IMPROVEMENT_FARM'),
    'SEISMIC_SURVEY':    ('E6', 'ART_DEF_IMPROVEMENT_WORKSHOP', 0.6, 'ART_DEF_IMPROVEMENT_WORKSHOP'),
    'RECTENNA_FIELD':    ('A5', 'ART_DEF_IMPROVEMENT_SOLAR_PANELS', None, 'ART_DEF_IMPROVEMENT_SPACE_SOLAR_PANELS'),
    'CARBON_CAPTURE':    ('E7', 'ART_DEF_IMPROVEMENT_VERTICAL_FARM', 0.6, 'ART_DEF_IMPROVEMENT_GEOTHERMAL_FACTORY'),
    'NAVIGATION_BUOY':   ('C4', 'ART_DEF_IMPROVEMENT_LIGHTHOUSE', 0.3, 'ART_DEF_IMPROVEMENT_LIGHTHOUSE'),
    'ARTIFICIAL_REEF':   ('LIVE', None, 0.25, 'ART_DEF_IMPROVEMENT_HZ_KELP_FARM'),
    'OFFSHORE_WIND_FARM': ('LIVE', 'ART_DEF_IMPROVEMENT_SEA_MILL', 1.0, 'ART_DEF_IMPROVEMENT_MODERN_WINDMILL'),
    'FLOATING_SOLAR':    ('C5', 'ART_DEF_IMPROVEMENT_SOLAR_PANELS', 0.8, 'ART_DEF_IMPROVEMENT_SOLAR_PANELS'),
    'WAVE_CONVERTER':    ('C6', 'ART_DEF_IMPROVEMENT_TIDAL_HARNESS', 0.6, 'ART_DEF_IMPROVEMENT_TIDAL_HARNESS'),
    'PROPELLANT_DEPOT':  ('B4', 'ART_DEF_IMPROVEMENT_HZ_LAGRANGE_DEPOT', None, 'ART_DEF_IMPROVEMENT_HZ_LAGRANGE_DEPOT'),
    'LASER_RELAY':       ('B5', 'ART_DEF_IMPROVEMENT_RADAR_TOWER', 0.45, 'ART_DEF_IMPROVEMENT_LISTENING_NODE'),
}
# Delivered models (plan section 7), as round 9's BR: the maker's files in HZ\art3d\out\r10\<stem>\ are copied into
# staging\<B>\Assets\art\Terrain\Horizons\<stem>\ and the art define points at the COMBINED nif (fScale 1.0, no KFM).
# A BAND model (home BAND) ships its three band pieces (_sw / _s / _se) too: the plot-art file names them; a compact
# model (group E) is one NIF and its one texture. Never the png master / previews / report / stand-in button.
# key -> stem (art-a hand-back: A5; art-e hand-back section 3: E3-E7, the Pumpjack without its stand-in KFM)
MODELS = {'RECTENNA_FIELD': 'hz_impr_rectenna_field',
          'WAYSIDE_SHRINE': 'hz_impr_wayside_shrine', 'WAYSIDE_INN': 'hz_impr_wayside_inn',
          'PUMPJACK': 'hz_impr_pumpjack', 'SEISMIC_SURVEY': 'hz_impr_seismic_survey',
          'CARBON_CAPTURE': 'hz_impr_carbon_capture',
          # decision 37, art-a hand-back 0.2-0.4: the monopile turbine, static (the live stand-in's turning KFM goes)
          'OFFSHORE_WIND_FARM': 'hz_impr_offshore_turbine'}
BAND_FILES = ('%s.nif', '%s_sw.nif', '%s_s.nif', '%s_se.nif', '%s.dds')
ONE_FILES = ('%s.nif', '%s.dds')


def model_files(d):
    return BAND_FILES if d['home'] == 'BAND' else ONE_FILES
MODEL_SRC = os.path.join(HZ, 'art3d', 'out', 'r10')
# True once the painter has delivered Art\Interface\Buttons\Horizons\hz_impr_<key>.dds for all 20 (art_<B>.tsv rows
# "button"); until then each Type shows the live button of the art define named in ART.
PAINTED_BUTTONS = False
REEF_NIF = 'Art/terrain/features/coral/coral.nif'   # the Coral Reef feature's model (CIV4ArtDefines_Feature.xml)
# Plan 5.3 gave GO the Listening Node's builders (decision 24 item 9); batch GX (r10-wr-xs) writes that merge
# (staging\GX\Modules\Horizons\zDepend_Horizons_GX_CIV4UnitInfos.xml), so GO does not repeat it. Put
# 'BUILD_LISTENING_NODE' back here only if GX drops it.
GO_EXTRA_BUILDS = []


def esc(s):
    assert all(ord(ch) < 128 for ch in s), s
    for bad in ('&', '<', '>', '%'):
        assert bad not in s, (bad, s)
    return s


def problem(msg):
    raise SystemExit('gen_lwo: ' + msg)


# ------------------------------------------------------------------------------------------------ the table
def ytriple(s):
    p = s.strip().split('/')
    if len(p) != 3:
        problem('bad yield triple %r' % s)
    return [int(x) for x in p]


def names(s):
    s = re.sub(r'\(.*?\)', ' ', s or '')
    return [w for w in s.replace('+', ' ').split() if re.match(r'^[A-Z][A-Z0-9_]+$', w)]


# Display names that differ from CONTENT_R10.tsv's "name" column (decision 27: the table's "Apiary" and "Artificial
# Reef" are names of live buildings). Types stay. Both names checked against every live and staged game text
# (no building, improvement, unit or resource carries them; HANDBACK section 5d).
NAME = {'APIARY': 'Bee Yard',            # the beekeepers' own word for an out-apiary site
        'ARTIFICIAL_REEF': 'Fish Haven'}  # what nautical charts print over an artificial reef (NOAA chart symbol)


def parse_row(r):
    key = r['type'][len('IMPROVEMENT_HZ_'):]
    d = {'key': key, 'type': r['type'], 'batch': r['batch'], 'name': NAME.get(key, r['name']), 'home': r['home'],
         'family': r['family'], 'tech': 'TECH_' + r['tech'], 'tech_col': int(r['tech_col']), 'era': r['era'],
         'pedia': r['pedia'].strip(), 'row': r}
    d['base'] = ytriple(r['yields_built'])
    d['rungs'] = []
    if r['tech_yields'].strip() not in ('', '-'):
        for part in r['tech_yields'].split(';'):
            m = re.match(r'^\s*([A-Z0-9_]+)\((\d+)\)\s+(-?\d+/-?\d+/-?\d+)\s*$', part)
            if not m:
                problem('%s: tech_yields part %r' % (key, part))
            d['rungs'].append(('TECH_' + m.group(1), int(m.group(2)), ytriple(m.group(3))))
    d['all'] = ytriple(r['yields_all_tech'])
    tot = [d['base'][i] + sum(y[i] for _t, _c, y in d['rungs']) for i in range(3)]
    if tot != d['all']:
        problem('%s: built %s + tech lines = %s, table says %s' % (key, d['base'], tot, d['all']))
    # other yields
    d['irrigated'] = None
    d['routes'] = []
    oy = r['other_yields'].strip()
    if oy.startswith('IrrigatedYieldChange'):
        d['irrigated'] = ytriple(oy.split()[1])
    elif oy.startswith('RouteYieldChanges'):
        for part in oy.split(':', 1)[1].split(';'):
            toks = part.split()
            y = ytriple(toks[-1])
            for rt in toks[:-1]:
                d['routes'].append(('ROUTE_' + rt, y))
    elif oy not in ('', '-'):
        problem('%s: other_yields %r' % (key, oy))
    # bonus structs
    d['bonus'] = []     # (BONUS_X, makes_valid, trade, discover, depletion, yields)
    bs = r['bonus_structs'].strip()
    if bs.startswith('OIL, NATURAL_GAS'):
        m = re.search(r'yields (\S+), iDepletionRand (\d+)', bs)
        for b in ('BONUS_OIL', 'BONUS_NATURAL_GAS'):
            d['bonus'].append((b, 1, 1, 0, int(m.group(2)), ytriple(m.group(1))))
    elif bs.startswith('iDiscoverRand only'):
        for b, n in re.findall(r'([A-Z_]+) (\d+)', bs.split(':', 1)[1]):
            d['bonus'].append(('BONUS_' + b, 0, 0, int(n), 0, None))
    elif bs.startswith('iDiscoverRand') and 'Fishing Boats' in bs:
        n = int(re.match(r'iDiscoverRand (\d+)', bs).group(1))
        if len(LIVE['fishing_bonuses']) != 10:
            problem('Fishing Boats trade %d bonuses, the table says ten' % len(LIVE['fishing_bonuses']))
        for b in LIVE['fishing_bonuses']:
            d['bonus'].append((b, 0, 0, n, 0, None))
    elif bs not in ('', '-'):
        problem('%s: bonus_structs %r' % (key, bs))
    # where
    d['terrains'] = ['TERRAIN_' + t for t in names(r['terrains'])] if not r['terrains'].startswith('-') else []
    d['features'] = ['FEATURE_' + t for t in names(r['features'])] if not r['features'].startswith('-') else []
    vf = r['validity_flags']
    d['flags'] = re.findall(r'\b(b[A-Za-z]+) 1\b', vf)
    d['nature'] = None
    m = re.search(r'PrereqNatureYields (\w+) (\d+)', vf)
    if m:
        d['nature'] = [0, 0, 0]
        d['nature'][YIELD_NAMES[m.group(1)]] = int(m.group(2))
    d['carries'] = ['LANDUSE_' + x for x in names(r['carries'])] if r['carries'].strip() != '-' else []
    d['refuses'] = ['LANDUSE_' + x for x in names(r['refuses'])] if r['refuses'].strip() != '-' else []
    # effects
    eff = r['effects']
    d['ints'] = dict((k, int(v)) for k, v in re.findall(r'\b(i[A-Z][A-Za-z]+) (-?\d+)', eff))
    d['props'] = [(p, int(v)) for p, v in re.findall(r'PropertyManipulators (PROPERTY_[A-Z_]+) ([+-]?\d+)', eff)]
    d['unique'] = int(r['unique_range']) if r['unique_range'].strip() not in ('', '-') else 0
    d['upgrade'] = r['upgrade_to'] if r['upgrade_to'].strip() != '-' else None
    d['upgrade_time'] = int(r['upgrade_time']) if r['upgrade_time'].strip() != '-' else 0
    d['pillage'] = r['pillage_to'] if r['pillage_to'].strip() != '-' else None
    # build
    d['build'] = r['build']
    d['time'] = int(r['build_time'])
    d['cost'] = int(r['build_cost'])
    be = r['build_extra']
    d['prereq_bonus'] = re.findall(r'PrereqBonusTypes (BONUS_[A-Z0-9_]+)', be)
    if 'BUILD_FARM removes' in be:
        d['features_from'] = 'BUILD_FARM'
    elif 'as the solar build' in be:
        d['features_from'] = 'BUILD_SOLAR_PANELS'
    elif be.strip() in ('-', 'removes no feature'):
        d['features_from'] = None
    else:
        problem('%s: build_extra %r' % (key, be))
    d['builder_builds'] = re.findall(r'carry (BUILD_[A-Z0-9_]+)', r['builders'])
    if not d['builder_builds']:
        problem('%s: builders %r' % (key, r['builders']))
    d['units'] = []
    for b in d['builder_builds']:
        for u in LIVE['builders'][b]:
            if u not in d['units']:
                d['units'].append(u)
    d['table_units'] = sum(int(n) for n in re.findall(r'the (\d+) units', r['builders']))
    return d


def load_rows():
    with io.open(TSV, encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    out = [parse_row(r) for r in rows if r['batch'] in BATCHES]
    if len(out) != 20:
        problem('expected 20 rows of GL / GW / GO, found %d' % len(out))
    return out


# ------------------------------------------------------------------------------------------------ checks
def verify(T):
    types = LIVE['types']
    new = set(d['type'] for d in T)
    known = {'TechInfo': set(types['TechInfo']), 'TerrainInfo': set(types['TerrainInfo']),
             'FeatureInfo': set(types['FeatureInfo']), 'BonusInfo': set(types['BonusInfo']),
             'RouteInfo': set(types['RouteInfo']), 'PropertyInfo': set(types['PropertyInfo']),
             'ImprovementInfo': set(types['ImprovementInfo']) | new, 'BuildInfo': set(types['BuildInfo']),
             'UnitInfo': set(types['UnitInfo'])}
    bad = []

    def need(kind, t, who):
        if t not in known[kind]:
            bad.append('%s: %s %s does not exist' % (who, kind, t))
    for d in T:
        k = d['key']
        if d['type'] in types['ImprovementInfo']:
            bad.append('%s: Type exists already' % k)
        if d['build'] in types['BuildInfo']:
            bad.append('%s: build %s exists already' % (k, d['build']))
        need('TechInfo', d['tech'], k)
        for t, _c, _y in d['rungs']:
            need('TechInfo', t, k)
        for t in d['terrains']:
            need('TerrainInfo', t, k)
        for t in d['features']:
            need('FeatureInfo', t, k)
        for b in d['bonus']:
            need('BonusInfo', b[0], k)
        for b in d['prereq_bonus']:
            need('BonusInfo', b, k)
        for rt, _y in d['routes']:
            need('RouteInfo', rt, k)
        for p, _v in d['props']:
            need('PropertyInfo', p, k)
        for x in (d['upgrade'], d['pillage']):
            if x:
                need('ImprovementInfo', x, k)
        for u in d['units']:
            need('UnitInfo', u, k)
        for m in d['carries'] + d['refuses']:
            if m[len('LANDUSE_'):] not in MARKS:
                bad.append('%s: %s is not one of the 16 marks' % (k, m))
        if not (d['terrains'] or d['features'] or d['bonus'] and any(b[1] for b in d['bonus'])
                or 'bHillsMakesValid' in d['flags']):
            bad.append('%s: nothing makes it valid anywhere' % k)
        a = ART[k]
        if a[1] and a[1] not in LIVE['imp_art']:
            bad.append('%s: fallback art define %s does not exist' % (k, a[1]))
        if a[3] not in LIVE['imp_art']:
            bad.append('%s: button donor %s does not exist' % (k, a[3]))
        if k not in TX.USE:
            bad.append('%s: no USE text' % k)
        if d['time'] >= 10000:
            bad.append('%s: iTime %d >= 10000 (the worker AI never offers it)' % (k, d['time']))
    # complementary edges stay inside the new or GX-tagged complementary Types
    comp_live = ('IMPROVEMENT_SEA_MILL',)
    for d in T:
        for x in (d['upgrade'], d['pillage']):
            if x and x not in new and x not in comp_live:
                bad.append('%s: edge to %s, which is not complementary' % (d['key'], x))
    if REEF_NIF not in (LIVE.get('feature_art') or {}).get('coral', []):
        bad.append('reef fallback model %s is not a live feature model' % REEF_NIF)
    for b in GO_EXTRA_BUILDS:
        need('BuildInfo', b, 'GO')
    if bad:
        problem('verification failed:\n  ' + '\n  '.join(bad))


# ------------------------------------------------------------------------------------------------ XML
def yblock(tag, child, vals, ind):
    vals = list(vals)
    while len(vals) > 1 and vals[-1] == 0:
        vals.pop()
    return ['%s<%s>' % (ind, tag)] + ['%s\t<%s>%d</%s>' % (ind, child, v, child) for v in vals] + ['%s</%s>' % (ind, tag)]


def indent(text, ind):
    return [ind + ln for ln in text.split('\n')]


def prop_block(props, ind):
    L = [ind + '<PropertyManipulators>']
    for p, v in props:
        L += [ind + '\t<PropertySource>',
              ind + '\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
              ind + '\t\t<PropertyType>%s</PropertyType>' % p,
              ind + '\t\t<GameObjectType>GAMEOBJECT_PLOT</GameObjectType>',
              ind + '\t\t<RelationType>RELATION_NEAR</RelationType>',
              ind + '\t\t<iDistance>1</iDistance>',
              ind + '\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % v,
              ind + '\t</PropertySource>']
    L.append(ind + '</PropertyManipulators>')
    return L


def improvement_entry(d):
    k = d['key']
    L = ['\t\t<!-- %s: %s (column %d, %s); home %s, family %s; carries %s, refuses %s -->'
         % (d['name'], d['tech'][5:], d['tech_col'], d['era'], d['home'], d['family'],
            ' '.join(m[8:] for m in d['carries']) or '-', ' '.join(m[8:] for m in d['refuses']) or '-'),
         '\t\t<ImprovementInfo>',
         I3 + '<Type>%s</Type>' % d['type'],
         I3 + '<Description>TXT_KEY_IMPROVEMENT_HZ_%s</Description>' % k,
         I3 + '<Civilopedia>TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA</Civilopedia>' % k,
         I3 + '<ArtDefineTag>ART_DEF_IMPROVEMENT_HZ_%s</ArtDefineTag>' % k]
    if d['nature']:
        L += yblock('PrereqNatureYields', 'iYield', d['nature'], I3)
    L += yblock('YieldChanges', 'iYieldChange', d['base'], I3)
    if d['irrigated']:
        L += yblock('IrrigatedYieldChange', 'iYield', d['irrigated'], I3)
    fl = d['flags']
    if 'bHillsMakesValid' in fl:
        L.append(I3 + '<bHillsMakesValid>1</bHillsMakesValid>')
    L.append(I3 + '<PrereqTech>%s</PrereqTech>' % d['tech'])
    if d['ints'].get('iHealthPercent'):
        L.append(I3 + '<iHealthPercent>%d</iHealthPercent>' % d['ints']['iHealthPercent'])
    for f in ('bNoFreshWater', 'bRequiresFlatlands', 'bRequiresIrrigation', 'bCarriesIrrigation', 'bWaterImprovement'):
        if f in fl:
            L.append(I3 + '<%s>1</%s>' % (f, f))
    L.append(I3 + '<iAdvancedStartCost>-1</iAdvancedStartCost>')
    if d['upgrade']:
        L.append(I3 + '<iUpgradeTime>%d</iUpgradeTime>' % d['upgrade_time'])
    for t in ('iAirBombDefense', 'iDefenseModifier', 'iPillageGold'):
        if d['ints'].get(t):
            L.append(I3 + '<%s>%d</%s>' % (t, d['ints'][t], t))
    if 'bExtraterresial' in fl:
        L.append(I3 + '<bExtraterresial>1</bExtraterresial>')
    if d['terrains']:
        L.append(I3 + '<TerrainMakesValids>')
        for t in d['terrains']:
            L += [I3 + '\t<TerrainMakesValid>', I3 + '\t\t<TerrainType>%s</TerrainType>' % t,
                  I3 + '\t\t<bMakesValid>1</bMakesValid>', I3 + '\t</TerrainMakesValid>']
        L.append(I3 + '</TerrainMakesValids>')
    if d['features']:
        L.append(I3 + '<FeatureMakesValids>')
        for t in d['features']:
            L += [I3 + '\t<FeatureMakesValid>', I3 + '\t\t<FeatureType>%s</FeatureType>' % t,
                  I3 + '\t\t<bMakesValid>1</bMakesValid>', I3 + '\t</FeatureMakesValid>']
        L.append(I3 + '</FeatureMakesValids>')
    if d['bonus']:
        L.append(I3 + '<BonusTypeStructs>')
        for b, mv, tr, disc, depl, y in d['bonus']:
            L += [I3 + '\t<BonusTypeStruct>', I3 + '\t\t<BonusType>%s</BonusType>' % b]
            if mv:
                L.append(I3 + '\t\t<bBonusMakesValid>1</bBonusMakesValid>')
            if tr:
                L.append(I3 + '\t\t<bBonusTrade>1</bBonusTrade>')
            if disc:
                L.append(I3 + '\t\t<iDiscoverRand>%d</iDiscoverRand>' % disc)
            if depl:
                L.append(I3 + '\t\t<iDepletionRand>%d</iDepletionRand>' % depl)
            if y:
                L += yblock('YieldChanges', 'iYieldChange', y, I3 + '\t\t')
            L.append(I3 + '\t</BonusTypeStruct>')
        L.append(I3 + '</BonusTypeStructs>')
    if d['pillage']:
        L.append(I3 + '<ImprovementPillage>%s</ImprovementPillage>' % d['pillage'])
    if d['upgrade']:
        L.append(I3 + '<ImprovementUpgrade>%s</ImprovementUpgrade>' % d['upgrade'])
    if d['rungs']:
        L.append(I3 + '<TechYieldChanges>')
        for t, col, y in d['rungs']:
            L += [I3 + '\t<TechYieldChange>', I3 + '\t\t<PrereqTech>%s</PrereqTech>' % t]
            L += yblock('TechYields', 'iYield', y, I3 + '\t\t')
            L.append(I3 + '\t</TechYieldChange>')
        L.append(I3 + '</TechYieldChanges>')
    if d['routes']:
        L.append(I3 + '<RouteYieldChanges>')
        for rt, y in d['routes']:
            L += [I3 + '\t<RouteYieldChange>', I3 + '\t\t<RouteType>%s</RouteType>' % rt]
            L += yblock('RouteYields', 'iYield', y, I3 + '\t\t')
            L.append(I3 + '\t</RouteYieldChange>')
        L.append(I3 + '</RouteYieldChanges>')
    if d['props']:
        L += prop_block(d['props'], I3)
    for t in ('iCulture', 'iCultureRange', 'iVisibilityChange'):
        if d['ints'].get(t):
            L.append(I3 + '<%s>%d</%s>' % (t, d['ints'][t], t))
    if d['unique']:
        L.append(I3 + '<iUniqueRange>%d</iUniqueRange>' % d['unique'])
    L.append(I3 + '<bSecondaryLayer>1</bSecondaryLayer>')
    for tag, ms in (('LandUseMarks', d['carries']), ('RefusedLandUseMarks', d['refuses'])):
        if ms:
            L += [I3 + '<%s>' % tag] + [I3 + '\t<LandUseMark>%s</LandUseMark>' % m for m in ms] + [I3 + '</%s>' % tag]
    L.append('\t\t</ImprovementInfo>')
    return L


def improvement_xml(B, rows):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch %s (round 10 "Strata"): new COMPLEMENTARY improvements (bSecondaryLayer 1): each' % B,
         '     stands beside the tile\'s primary improvement in one of two complementary places (CONTENT_PLAN_R10.md',
         '     section 5). Needs the DLL rebuilt8 and the three layer tags in C2C_CIV4TerrainSchema.xml',
         '     (R10\\engine\\core1\\xml). Written by staging\\GL\\_work\\gen_lwo.py from CONTENT_R10.tsv. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<ImprovementInfos>']
    for d in rows:
        L += improvement_entry(d)
    L += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>']
    return NL.join(L) + NL


ART_HEAD = ('<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">')


def art_of(d):
    model, donor, scale, bdonor = ART[d['key']]
    stem = MODELS.get(d['key'])
    if stem:
        nif, kfm, sc = 'Art/Terrain/Horizons/%s/%s.nif' % (stem, stem), '', 1.0
        donor = None
    elif donor:
        a = LIVE['imp_art'][donor]
        nif, kfm = a['nif'], a['kfm']
        sc = scale if scale is not None else float(a['scale'] or 1.0)
    else:
        nif, kfm, sc = REEF_NIF, '', scale
    button = ('Art/Interface/Buttons/Horizons/hz_impr_%s.dds' % d['key'].lower()) if PAINTED_BUTTONS \
        else LIVE['imp_art'][bdonor]['button']
    return {'model': model, 'donor': ('NEW MODEL ' + stem) if stem else (donor or 'FEATURE_CORAL (coral.nif)'),
            'nif': nif, 'kfm': kfm, 'scale': sc, 'button': button, 'bdonor': bdonor, 'stem': stem}


def art_xml(B, rows):
    L = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch %s: improvement art defines. FALLBACK models: every NIF here is a LIVE model until' % B,
         '     the model makers deliver the ids of CONTENT_PLAN_R10.md section 7 (art_%s.tsv); buttons are live buttons' % B,
         '     to be repainted. The plot-art file (R10\\engine\\gfx\\make_layer_lsystem.py) takes the NIF / KFM from here. -->',
         ART_HEAD,
         '\t<ImprovementArtInfos>']
    for d in rows:
        a = art_of(d)
        if a['stem']:
            note = ('delivered model (combined band; pieces _sw / _s / _se beside it)' if d['home'] == 'BAND'
                    else 'delivered model (one NIF, its texture beside it)')
        else:
            note = 'fallback = %s' % a['donor']
        L += ['\t\t<!-- %s: model %s; %s -->' % (d['name'], a['model'], note),
              '\t\t<ImprovementArtInfo>',
              '\t\t\t<Type>ART_DEF_IMPROVEMENT_HZ_%s</Type>' % d['key'],
              '\t\t\t<bExtraAnimations>0</bExtraAnimations>',
              '\t\t\t<fScale>%s</fScale>' % (('%.1f' if a['scale'] == int(a['scale']) else '%g') % a['scale']),
              '\t\t\t<fInterfaceScale>0.5</fInterfaceScale>',
              '\t\t\t<NIF>%s</NIF>' % a['nif'],
              ('\t\t\t<KFM>%s</KFM>' % a['kfm']) if a['kfm'] else '\t\t\t<KFM/>',
              '\t\t\t<Button>%s</Button>' % a['button'],
              '\t\t</ImprovementArtInfo>']
    L += ['\t</ImprovementArtInfos>', '</Civ4ArtDefines>']
    return NL.join(L) + NL


def build_xml(B, rows):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch %s: one build per improvement (the AI weighs only improvements that have a build;' % B,
         '     iTime below 10000). No ObsoleteTech: a pillaged complementary can always be rebuilt (plan section 10).',
         '     FeatureStructs only where CONTENT_R10.tsv says the build clears features (copied verbatim from the live',
         '     build it names); every other build leaves the feature standing. Builders:',
         '     zDepend_Horizons_%s_CIV4UnitInfos.xml. -->' % B,
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<BuildInfos>']
    for d in rows:
        a = art_of(d)
        L += ['\t\t<!-- %s: %d / %d; %s -->' % (d['name'], d['time'], d['cost'],
                                               ('features as ' + d['features_from']) if d['features_from'] else 'removes no feature'),
              '\t\t<BuildInfo>',
              I3 + '<Type>%s</Type>' % d['build'],
              I3 + '<Description>TXT_KEY_%s</Description>' % d['build'],
              I3 + '<PrereqTech>%s</PrereqTech>' % d['tech'],
              I3 + '<iTime>%d</iTime>' % d['time'],
              I3 + '<iCost>%d</iCost>' % d['cost'],
              I3 + '<bKill>0</bKill>',
              I3 + '<ImprovementType>%s</ImprovementType>' % d['type'],
              I3 + '<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>']
        if d['prereq_bonus']:
            L += [I3 + '<PrereqBonusTypes>'] + [I3 + '\t<PrereqBonusType>%s</PrereqBonusType>' % b for b in d['prereq_bonus']] \
                + [I3 + '</PrereqBonusTypes>']
        if d['features_from']:
            L += indent(LIVE['feature_structs'][d['features_from']], I3)
        L += [I3 + '<iHotKeyPriority>0</iHotKeyPriority>',
              I3 + '<Button>%s</Button>' % a['button'],
              '\t\t</BuildInfo>']
    L += ['\t</BuildInfos>', '</Civ4BuildInfos>']
    return NL.join(L) + NL


def unit_builds(B, rows):
    per = {}
    order = []
    for d in rows:
        for u in d['units']:
            if u not in per:
                per[u] = []
                order.append(u)
            per[u].append(d['build'])
    if B == 'GO':
        for b in GO_EXTRA_BUILDS:
            for u in LIVE['builders']['BUILD_HZ_HABITAT_OUTPOST']:
                if u not in per:
                    per[u] = []
                    order.append(u)
                if b not in per[u]:
                    per[u].append(b)
    return order, per


def unit_xml(B, rows):
    order, per = unit_builds(B, rows)
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch %s: gives the batch\'s builds to LIVE workers (round 3\'s proven shape, as BR / WI).' % B,
         '     Each entry re-declares a live unit with Type, Builds and FormationType only; the modular loader merges it',
         '     and CvUnitInfo unites the Builds lists. FormationType FORMATION_TYPE_DEFAULT makes copyNonDefaults keep the',
         '     live value (memory c2c-merge-entry-losses); none of these units carries the other tags a merge loses',
         '     (CivilizationNames, ExtraHoverText, iAttack / iDefenseCombatModifier: lwo_live.py checks every one).',
         '     Units of modules that do not load (UNIT_STEAMPUNK_WORKER: Steampunk bLoad 0) are left out on purpose:',
         '     a merge entry for a missing Type would create a broken unit. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<UnitInfos>']
    for u in order:
        lost = [x for x in LIVE['unit_restate'].get(u, {}) if x != 'FormationType']
        if lost:
            problem('%s carries %s: restate them before giving it a merge entry' % (u, lost))
        L += ['\t\t<UnitInfo>', I3 + '<Type>%s</Type>' % u, I3 + '<Builds>']
        L += [I3 + '\t<BuildType>%s</BuildType>' % b for b in per[u]]
        L += [I3 + '</Builds>', I3 + '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    L += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    return NL.join(L) + NL


def article(name):
    return ('an ' if name[0].upper() in 'AEIOU' else 'a ') + name


def build_name(d):
    """'Build a/an [LINK=...]name[\\LINK]' - the round-9 form (BR, installed) that GS uses too; no article for the
    plural and mass names."""
    n = d['name']
    link = '[LINK=%s]%s[\\LINK]' % (d['type'], n)
    if n in ('Terraces', 'Hedgerows', 'Centre-Pivot Irrigation', 'Floating Solar'):
        return 'Build ' + link
    return 'Build %s%s' % ('an ' if n[0].upper() in 'AEIOU' else 'a ', link)


def text_xml(B, rows):
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def t(tag, eng):
        L.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>'])
    for d in rows:
        k = d['key']
        fact = TX.FACT.get(k) or d['pedia']
        t('TXT_KEY_IMPROVEMENT_HZ_%s' % k, d['name'])
        t('TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA' % k, fact + '[NEWLINE][NEWLINE]' + TX.USE[k])
        t('TXT_KEY_%s' % d['build'], build_name(d))
    L.append('</Civ4GameText>')
    return NL.join(L) + NL


def art_tsv(B, rows):
    out = ['id\tkind\tsubject\tfallback_now\tbrief']
    for d in rows:
        a = art_of(d)
        plan = d['row']
        if a['stem']:
            out.append('%s\tmodel\t%s (complementary improvement, home %s, group %s)\tDELIVERED: %s (%s) from '
                       'art3d\\out\\r10\\%s\t%s'
                       % (a['model'], d['name'], d['home'], plan['model_group'], a['nif'],
                          '+ _sw / _s / _se pieces, .dds' if d['home'] == 'BAND' else '+ .dds', a['stem'],
                          esc(plan['model'].replace('\t', ' '))))
        elif a['model'] != 'LIVE':
            out.append('%s\tmodel\t%s (complementary improvement, home %s, group %s; %s)\t%s at %g\t%s'
                       % (a['model'], d['name'], d['home'], plan['model_group'], plan['footprint'], a['nif'], a['scale'],
                          esc(plan['model'].replace('\t', ' '))))
        else:
            out.append('-\tmodel\t%s (live model kept, plan section 7)\t%s at %g\t%s'
                       % (d['name'], a['nif'], a['scale'], esc(plan['model'].replace('\t', ' '))))
        out.append('hz_impr_%s\tbutton\t%s (improvement and build button)\t%s\tpaint: %s'
                   % (k_lower(d), d['name'], a['button'], esc(d['name'])))
    return NL.join(out) + NL


def k_lower(d):
    return d['key'].lower()


# ------------------------------------------------------------------------------------------------ main
def outputs():
    T = load_rows()
    verify(T)
    files = {}
    for B in BATCHES:
        rows = [d for d in T if d['batch'] == B]
        base = os.path.join(HZ, 'staging', B)
        files[os.path.join(base, 'Modules', 'Horizons', 'Horizons_%s_CIV4ImprovementInfos.xml' % B)] = improvement_xml(B, rows)
        files[os.path.join(base, 'Modules', 'Horizons', 'Horizons_%s_CIV4ArtDefines_Improvement.xml' % B)] = art_xml(B, rows)
        files[os.path.join(base, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildInfos.xml' % B)] = build_xml(B, rows)
        files[os.path.join(base, 'Modules', 'Horizons', 'zDepend_Horizons_%s_CIV4UnitInfos.xml' % B)] = unit_xml(B, rows)
        files[os.path.join(base, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)] = text_xml(B, rows)
        files[os.path.join(base, 'art_%s.tsv' % B)] = art_tsv(B, rows)
    copies = {}
    for d in T:
        stem = MODELS.get(d['key'])
        if not stem:
            continue
        for pat in model_files(d):
            src = os.path.join(MODEL_SRC, stem, pat % stem)
            if not os.path.isfile(src):
                problem('%s: delivered model file missing: %s' % (d['key'], src))
            copies[os.path.join(HZ, 'staging', d['batch'], 'Assets', 'art', 'Terrain', 'Horizons', stem, pat % stem)] = src
    return T, files, copies


def copy_models(copies, check):
    """Byte copies of the delivered model files; verified afterwards with the kit's own readers."""
    for dst, src in sorted(copies.items()):
        with open(src, 'rb') as f:
            data = f.read()
        old = None
        if os.path.isfile(dst):
            with open(dst, 'rb') as f:
                old = f.read()
        if old == data:
            print('same ', os.path.relpath(dst, HZ))
        elif check:
            print('would copy', os.path.relpath(dst, HZ))
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, 'wb') as f:
                f.write(data)
            print('copied', os.path.relpath(dst, HZ), len(data))
    if check:
        return
    sys.path.insert(0, os.path.join(HZ, 'art3d'))
    import nifkit   # noqa: E402  (the art3d kit: re-reads a NIF and checks counts, ranges, normals, texture beside it)
    import texkit   # noqa: E402
    for dst in sorted(copies):
        if dst.endswith('.nif'):
            r = nifkit.verify(dst)
        else:
            r = texkit.verify_dds(dst)
        print('verify', os.path.basename(dst), r)


def main():
    T, files, copies = outputs()
    for d in T:
        if len(d['units']) != d['table_units']:
            print('note: %s builders %d live (table %d): %s' % (d['key'], len(d['units']), d['table_units'],
                                                                 'Steampunk module not loaded' if True else ''))
    if '--check' in sys.argv:
        copy_models(copies, True)
        print('check ok: %d Types, %d files + %d model files (nothing written)' % (len(T), len(files), len(copies)))
        return
    copy_models(copies, False)
    for p, text in sorted(files.items()):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        old = None
        if os.path.isfile(p):
            with io.open(p, encoding='utf-8', newline='') as f:
                old = f.read()
        if old != text:
            with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
            print('wrote', os.path.relpath(p, HZ), len(text))
        else:
            print('same ', os.path.relpath(p, HZ))


if __name__ == '__main__':
    main()
