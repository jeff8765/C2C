# -*- coding: utf-8 -*-
"""Batch TR checker: everything ENGINE_FACTS_R7_BONUS.md says can go wrong with a new map resource, its art define,
its improvement merge entries and the buildings that use it, checked against the LIVE game files (read-only) and
against the batch table (tr_table.py).

    python verify_tr.py            -> prints every finding, ends with "verify_tr: ERRORS n  WARNINGS m"
"""
import csv
import os
import re
import sys

from lxml import etree

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tr_table as T  # noqa: E402
import gen_tr as G  # noqa: E402

TR = G.TR
HZ = G.HZ
ASSETS = G.ASSETS
F_BON = os.path.join(TR, 'Modules', 'Horizons', 'Horizons_TR_CIV4BonusInfos.xml')
F_ART = os.path.join(TR, 'Modules', 'Horizons', 'Horizons_TR_CIV4ArtDefines_Bonus.xml')
F_IMP = os.path.join(TR, 'Modules', 'Horizons', 'Horizons_TR_CIV4ImprovementInfos.xml')
F_BLD = os.path.join(TR, 'Modules', 'Horizons', 'Horizons_TR_CIV4BuildingInfos.xml')
F_TXT = os.path.join(TR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TR_CIV4GameText.xml')
F_ARTTSV = os.path.join(TR, 'art_TR.tsv')
F_GLY = os.path.join(TR, 'glyphs_TR.tsv')
XSD = os.path.join(ASSETS, 'XML', 'Schema', 'Caveman2Cosmos.xsd')

ERR, WARN = [], []


def err(where, msg):
    ERR.append('ERROR %s: %s' % (where, msg))


def warn(where, msg):
    WARN.append('WARN  %s: %s' % (where, msg))


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def txt(e):
    return (e.text or '').strip() if e is not None else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def infos(root, name):
    return [e for e in root.iter() if ln(e) == name]


def child(e, name):
    for c in kids(e):
        if ln(c) == name:
            return c
    return None


def paths(e, pre=''):
    out = set()
    for c in kids(e):
        p = pre + '/' + ln(c) if pre else ln(c)
        out.add(p)
        out |= paths(c, p)
    return out


# ------------------------------------------------------------------------------------------------ live data
def live_types(files, info):
    """Type -> the FIRST (core) entry; a module merge entry for the same Type is kept in s[t].merges"""
    s = {}
    for p in files:
        if not os.path.exists(p):
            continue
        for e in infos(parse(p), info):
            t = txt(child(e, 'Type'))
            if t and t not in s:
                s[t] = e
                MERGES[t] = [e]
            elif t:
                MERGES[t].append(e)
    return s


MERGES = {}


def cats_of(t):
    """map categories of a Type over the core entry and all module merge entries (merges unite the lists)"""
    out = set()
    for e in MERGES.get(t, []):
        out |= set(txt(c) for c in e.iter() if ln(c) == 'MapCategoryType')
    return out


def mod_files(pattern):
    out = []
    for d, _, fs in os.walk(os.path.join(ASSETS, 'Modules')):
        if os.sep + 'zWIP' in d:          # disabled work-in-progress modules are not loaded
            continue
        for f in fs:
            if re.search(pattern, f, re.I) and 'Horizons_TR_' not in f:
                out.append(os.path.join(d, f))
    return out


def load_live():
    L = {}
    L['terrain'] = live_types([os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4TerrainInfos.xml')] + mod_files(r'_CIV4TerrainInfos\.xml$'), 'TerrainInfo')
    L['feature'] = live_types([os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4FeatureInfos.xml')] + mod_files(r'_CIV4FeatureInfos\.xml$'), 'FeatureInfo')
    bfiles = [os.path.join(ASSETS, 'XML', 'Terrain', f) for f in os.listdir(os.path.join(ASSETS, 'XML', 'Terrain')) if f.lower().endswith('civ4bonusinfos.xml')]
    L['bonus'] = live_types(bfiles + mod_files(r'_CIV4BonusInfos\.xml$'), 'BonusInfo')
    L['bonus_paths'] = set()
    for f in bfiles:
        for e in infos(parse(f), 'BonusInfo'):
            if txt(child(e, 'iPlacementOrder')) not in (None, '-1'):
                L['bonus_paths'] |= paths(e)
    names = {}
    with open(os.path.join(HZ, 'content', 'r7', 'names_existing_r7.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            names.setdefault(r['name'].strip().lower(), []).append((r['kind'], r['type']))
            if r['kind'] == 'tech':
                L.setdefault('tech_state', {})[r['type']] = r['state']
    L['names'] = names
    base, col = G.cost_tables()
    L['base'], L['col'] = base, col
    # building tag paths used by live buildings (count of buildings)
    cnt = {}
    btypes = set()
    bdir = os.path.join(ASSETS, 'XML', 'Buildings')
    for f in [os.path.join(bdir, x) for x in os.listdir(bdir) if x.lower().endswith('_civ4buildinginfos.xml')] + mod_files(r'_CIV4BuildingInfos\.xml$'):
        for e in infos(parse(f), 'BuildingInfo'):
            t = txt(child(e, 'Type'))
            if t:
                btypes.add(t)
            for p in paths(e):
                cnt[p] = cnt.get(p, 0) + 1
    L['bpaths'], L['btypes'] = cnt, btypes
    L['units'] = set(live_types([os.path.join(ASSETS, 'XML', 'Units', f) for f in os.listdir(os.path.join(ASSETS, 'XML', 'Units')) if f.lower().endswith('civ4unitinfos.xml')], 'UnitInfo'))
    return L


# ------------------------------------------------------------------------------------------------ checks
RECIPE_TAGS = ['Type', 'Description', 'Civilopedia', 'BonusClassType', 'ArtDefineTag', 'TechReveal', 'TechCityTrade', 'YieldChanges',
               'MapCategoryTypes', 'iHealth', 'iHappiness', 'iPlacementOrder', 'iConstAppearance', 'iMinAreaSize', 'Rands', 'iTilesPer',
               'iUniqueRange', 'bHills', 'bFlatlands', 'bPeaks', 'bBonusCoastalOnly', 'bNoRiverSide', 'iMinLatitude', 'iMaxLatitude',
               'TerrainBooleans', 'FeatureBooleans', 'FeatureTerrainBooleans']
WATER_FAMILIES = [['TERRAIN_COAST', 'TERRAIN_COAST_POLAR', 'TERRAIN_COAST_TROPICAL'],
                  ['TERRAIN_SEA', 'TERRAIN_SEA_POLAR', 'TERRAIN_SEA_TROPICAL'],
                  ['TERRAIN_OCEAN', 'TERRAIN_OCEAN_POLAR', 'TERRAIN_OCEAN_TROPICAL']]


def tech_ok(t, L, where):
    st = L.get('tech_state', {}).get(t)
    if t not in L['col']:
        err(where, 'technology %s unknown (not in cost_columns.tsv / TECH_PLAN_R7.tsv)' % t)
    elif st and 'disabled' in st:
        err(where, 'technology %s is disabled (%s)' % (t, st))


def check_bonuses(L):
    root = parse(F_BON)
    ents = infos(root, 'BonusInfo')
    by = dict((txt(child(e, 'Type')), e) for e in ents)
    want = ['BONUS_HZ_' + r['key'] for r in T.R]
    if sorted(by) != sorted(want) or len(ents) != len(want):
        err('bonus file', 'entries %s differ from the table %s' % (sorted(by), sorted(want)))
    nhh = 0
    for r in T.R:
        t = 'BONUS_HZ_' + r['key']
        e = by.get(t)
        if e is None:
            continue
        if t in L['bonus']:
            err(t, 'Type already exists in the live game')
        tags = [ln(c) for c in kids(e)]
        for x in tags:
            if x not in RECIPE_TAGS:
                err(t, '<%s> is not a tag of the recipe set' % x)
        if len(set(tags)) != len(tags):
            err(t, 'a tag appears twice')
        for p in paths(e):
            if p.split('/')[0] != 'MapCategoryTypes' and p not in L['bonus_paths']:
                err(t, 'tag path %s is not used by any live map resource' % p)
        g = lambda n: txt(child(e, n))  # noqa: E731
        for n, v in (('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('ArtDefineTag', 'ART_DEF_' + t)):
            if g(n) != v:
                err(t, '<%s> %s, expected %s' % (n, g(n), v))
        sea = r['kind'] == 'sea'
        if g('BonusClassType') != ('BONUSCLASS_SEAFOOD' if sea else 'BONUSCLASS_MISC'):
            err(t, 'class %s (T1: MISC on land, SEAFOOD at sea)' % g('BonusClassType'))
        if g('iPlacementOrder') != '9':
            err(t, 'iPlacementOrder %s, must be 9 (T7 / recipe)' % g('iPlacementOrder'))
        if not g('iConstAppearance') or int(g('iConstAppearance')) <= 0:
            err(t, 'iConstAppearance must be > 0')
        if child(e, 'bNormalize') is not None:
            err(t, 'bNormalize present (T3)')
        cats = [txt(c) for c in kids(child(e, 'MapCategoryTypes'))] if child(e, 'MapCategoryTypes') is not None else []
        if cats != ['MAPCATEGORY_EARTH']:
            err(t, 'MapCategoryTypes %s, must be exactly MAPCATEGORY_EARTH' % cats)
        rands = [txt(c) for c in kids(child(e, 'Rands'))] if child(e, 'Rands') is not None else []
        if [ln(c) for c in kids(child(e, 'Rands'))] != ['iRandApp1', 'iRandApp2', 'iRandApp3', 'iRandApp4'] or not all(x.isdigit() for x in rands):
            err(t, 'Rands not iRandApp1..4')
        ys = [txt(c) for c in kids(child(e, 'YieldChanges'))]
        if len(ys) != 3 or tuple(int(x) for x in ys) != tuple(r['yields']):
            err(t, 'YieldChanges %s, table %s' % (ys, r['yields']))
        for n in ('iHealth', 'iHappiness'):
            v = int(g(n) or 0)
            if abs(v) > 1:
                err(t, '%s %d (T11: at most 1)' % (n, v))
        if int(g('iHealth') or 0) or int(g('iHappiness') or 0):
            nhh += 1
        tech_ok(g('TechReveal'), L, t)
        tech_ok(g('TechCityTrade'), L, t)
        if L['col'].get(g('TechCityTrade'), 0) < L['col'].get(g('TechReveal'), 0):
            warn(t, 'trade technology %s comes before the reveal technology %s' % (g('TechCityTrade'), g('TechReveal')))
        # terrain rule
        terr = []
        if child(e, 'TerrainBooleans') is not None:
            for c in kids(child(e, 'TerrainBooleans')):
                if txt(child(c, 'bTerrain')) != '1':
                    err(t, 'TerrainBoolean without bTerrain 1')
                terr.append(txt(child(c, 'TerrainType')))
        feats, fters = [], []
        if child(e, 'FeatureBooleans') is not None:
            for c in kids(child(e, 'FeatureBooleans')):
                if txt(child(c, 'bFeature')) != '1':
                    err(t, 'FeatureBoolean without bFeature 1')
                feats.append(txt(child(c, 'FeatureType')))
        if child(e, 'FeatureTerrainBooleans') is not None:
            for c in kids(child(e, 'FeatureTerrainBooleans')):
                if txt(child(c, 'bFeatureTerrain')) != '1':
                    err(t, 'FeatureTerrainBoolean without bFeatureTerrain 1')
                fters.append(txt(child(c, 'TerrainType')))
        if bool(feats) != bool(fters):
            err(t, 'FeatureBooleans and FeatureTerrainBooleans must come together')
        if not terr and not feats:
            err(t, 'no terrain rule')
        water = land = 0
        for x in terr + fters:
            te = L['terrain'].get(x)
            if te is None:
                err(t, 'unknown terrain %s' % x)
                continue
            tc = cats_of(x)
            if 'MAPCATEGORY_EARTH' not in tc:
                err(t, '%s is not an Earth terrain' % x)
            if 'MAPCATEGORY_AQUATIC' in tc:
                water += 1
            else:
                land += 1
        for x in feats:
            fe = L['feature'].get(x)
            if fe is None:
                err(t, 'unknown feature %s' % x)
            elif txt(child(fe, 'bNoBonus')) == '1':
                err(t, 'feature %s has bNoBonus: nothing can stand on it' % x)
        if sea:
            if land:
                err(t, 'sea resource with land terrains')
            for fam in WATER_FAMILIES:
                if set(fam) & set(terr) and not set(fam) <= set(terr):
                    err(t, 'T8: lists part of the water family %s - list all variants' % fam[0])
            if not set(terr) & {'TERRAIN_COAST', 'TERRAIN_OCEAN'}:
                err(t, 'T8: no plain TERRAIN_COAST / TERRAIN_OCEAN - never placed')
            if 'TERRAIN_LAKE' in terr and 'TERRAIN_LAKE_SHORE' not in terr:
                warn(t, 'TERRAIN_LAKE without TERRAIN_LAKE_SHORE')
            for n in ('bHills', 'bFlatlands', 'bPeaks'):
                if child(e, n) is not None:
                    err(t, '%s on a sea resource' % n)
        else:
            if water:
                err(t, 'land resource with water terrains')
            if not any(g(n) == '1' for n in ('bHills', 'bFlatlands', 'bPeaks')):
                err(t, 'land resource without relief flag')
            if g('bPeaks') == '1':
                err(t, 'bPeaks set but the batch hooks no mountain-mine chain')
            if g('iMaxLatitude') not in (None, '90'):
                err(t, 'iMaxLatitude on a land resource (T2)')
        for n in ('iMinLatitude', 'iMaxLatitude'):
            if g(n) is not None and not 0 <= int(g(n)) <= 14:
                err(t, '%s %s outside the 0..14 scale (T2)' % (n, g(n)))
        # the generator must have written what the table says
        if int(g('iTilesPer')) != r['tiles'] or int(g('iUniqueRange')) != r['uniq']:
            err(t, 'iTilesPer / iUniqueRange differ from the table')
    if nhh * 2 > len(T.R):
        err('bonus file', '%d of %d resources carry health or happiness (brief: at most half)' % (nhh, len(T.R)))
    return by


def check_art(L, bonus_by):
    root = parse(F_ART)
    # XSD: the game validates this file; any warning aborts the load
    try:
        sch = etree.XMLSchema(etree.parse(XSD))
        doc = etree.parse(F_ART)
        if not sch.validate(doc):
            for e in sch.error_log:
                err('art XSD', 'line %d: %s' % (e.line, e.message))
    except Exception as ex:  # noqa: BLE001
        err('art XSD', 'could not validate: %s' % ex)
    arts = infos(root, 'BonusArtInfo')
    seq = ['Type', 'fScale', 'fInterfaceScale', 'NIF', 'KFM', 'Button', 'FontButtonIndex']
    idx = {}
    by = {}
    for a in arts:
        t = txt(child(a, 'Type'))
        by[t] = a
        if [ln(c) for c in kids(a)] != seq:
            err(t, 'tags %s, the recipe sequence is %s' % ([ln(c) for c in kids(a)], seq))
        n = t[len('ART_DEF_BONUS_HZ_'):].lower()
        if txt(child(a, 'NIF')) != 'Art/Terrain/Horizons/hz_bn_%s/hz_bn_%s.nif' % (n, n):
            err(t, 'NIF path %s' % txt(child(a, 'NIF')))
        if txt(child(a, 'Button')) != 'Art/Interface/Buttons/Horizons/hz_bonus_%s.dds' % n:
            err(t, 'Button path %s' % txt(child(a, 'Button')))
        if txt(child(a, 'KFM')):
            err(t, 'KFM not empty')
        if float(txt(child(a, 'fScale'))) != 1.0:
            err(t, 'fScale not 1.0')
        i = int(txt(child(a, 'FontButtonIndex')))
        if not 233 <= i <= 249:
            err(t, 'FontButtonIndex %d outside 233..249' % i)
        if i in idx:
            err(t, 'FontButtonIndex %d also used by %s' % (i, idx[i]))
        idx[i] = t
    if sorted(idx) != list(range(233, 250)):
        warn('art', 'glyph cells used: %s (17 free cells 233..249)' % sorted(idx))
    for t, e in bonus_by.items():                 # T4: a missing art define crashes the game at start
        a = txt(child(e, 'ArtDefineTag'))
        if a not in by:
            err(t, 'T4: art define %s missing' % a)
    for a in by:
        if a[len('ART_DEF_'):] not in bonus_by:
            err(a, 'art define without a bonus')
    # glyph table
    with open(F_GLY, encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            a = 'ART_DEF_' + row['bonus']
            if a not in by or txt(child(by[a], 'FontButtonIndex')) != row['font_index'] or int(row['char']) != 8900 + int(row['font_index']):
                err('glyphs_TR.tsv', 'row %s does not match the art define' % row['bonus'])


def check_improvements(L, bonus_by):
    live = G.live_imp_blocks()
    raw = open(F_IMP, encoding='utf-8').read()
    root = parse(F_IMP)
    ents = infos(root, 'ImprovementInfo')
    got = {}
    for e in ents:
        t = txt(child(e, 'Type'))
        if t in got:
            err(t, 'two merge entries')
        if t not in live:
            err(t, 'not a live improvement')
            continue
        tags = [ln(c) for c in kids(e)]
        for x in tags:
            if x not in ('Type', 'BonusTypeStructs', 'PropertyManipulators'):
                err(t, '<%s> in a merge entry REPLACES the live value' % x)
        pmt, up = live[t]
        has = child(e, 'PropertyManipulators') is not None
        if pmt is None and has:
            err(t, 'restates PropertyManipulators that the live entry does not have')
        if pmt is not None:
            if not has:
                err(t, 'T5: the live entry has PropertyManipulators; the merge would remove them')
            else:
                # byte-identical: find this entry's text in the staged file
                m = re.search(r'<Type>%s</Type>.*?</ImprovementInfo>' % t, raw, flags=re.S)
                if not m or pmt not in m.group(0):
                    err(t, 'T5: PropertyManipulators not byte-identical to the live block')
        bs = {}
        for st in kids(child(e, 'BonusTypeStructs')):
            b = txt(child(st, 'BonusType'))
            if b in bs:
                err(t, '%s listed twice' % b)
            if b not in bonus_by:
                err(t, '%s is not a TR resource (a restated live resource would change its values)' % b)
            if txt(child(st, 'bBonusTrade')) != '1' or txt(child(st, 'bBonusMakesValid')) != '1':
                err(t, '%s needs bBonusTrade 1 and bBonusMakesValid 1' % b)
            for c in kids(st):
                if ln(c) not in ('BonusType', 'bBonusMakesValid', 'bBonusTrade', 'YieldChanges'):
                    err(t, '%s: <%s> in the struct (none of iDiscoverRand / iDepletionRand is chosen)' % (b, ln(c)))
            ys = [txt(c) for c in kids(child(st, 'YieldChanges'))] if child(st, 'YieldChanges') is not None else []
            if len(ys) != 3:
                err(t, '%s: YieldChanges must have 3 values' % b)
            bs[b] = tuple(int(x) for x in ys) if len(ys) == 3 else None
        got[t] = (bs, up)
    # every stage of every chain present, with the table's yields
    for r in T.R:
        b = 'BONUS_HZ_' + r['key']
        for imp, y in zip(T.CHAINS[r['chain']], r['chain_y']):
            if imp not in got or b not in got[imp][0]:
                err(b, 'chain stage %s missing' % imp)
            elif got[imp][0][b] != tuple(y):
                err(b, '%s yields %s, table %s' % (imp, got[imp][0][b], y))
    # an improvement that trades X grows only into a stage that also trades X
    for imp, (bs, up) in got.items():
        hops = 0
        while up and hops < 12:
            hops += 1
            miss = [b for b in bs if up not in got or b not in got[up][0]]
            if miss:
                err(imp, 'grows into %s, which does not trade %s' % (up, ', '.join(miss)))
                break
            up = live.get(up, (None, None))[1]


def check_buildings(L, bonus_by):
    root = parse(F_BLD)
    ents = infos(root, 'BuildingInfo')
    by = dict((txt(child(e, 'Type')), e) for e in ents)
    for b in T.B:
        t = 'BUILDING_HZ_' + b['key']
        e = by.get(t)
        if e is None:
            err(t, 'missing in the building file')
            continue
        if t in L['btypes']:
            err(t, 'Type already exists in the live game')
        g = lambda n: txt(child(e, n))  # noqa: E731
        for n, v in (('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Strategy', 'TXT_KEY_%s_STRATEGY' % t),
                     ('ArtDefineTag', 'ART_DEF_' + t)):
            if g(n) != v:
                err(t, '<%s> %s, expected %s' % (n, g(n), v))
        tech_ok(g('PrereqTech'), L, t)
        cost, c = G.building_cost(b, L['base'], L['col'])
        if int(g('iCost')) != cost:
            err(t, 'iCost %s, the house table at cost column %d gives %d' % (g('iCost'), c, cost))
        if g('RawVicinityBonus') not in bonus_by:
            err(t, 'RawVicinityBonus %s is not a TR resource' % g('RawVicinityBonus'))
        cats = [txt(x) for x in kids(child(e, 'MapCategoryTypes'))]
        if cats != ['MAPCATEGORY_EARTH']:
            err(t, 'MapCategoryTypes %s' % cats)
        if g('ObsoleteTech'):
            tech_ok(g('ObsoleteTech'), L, t)
            if L['col'].get(g('ObsoleteTech'), 0) <= c + 5:
                err(t, 'ObsoleteTech %s is not well after the prerequisite' % g('ObsoleteTech'))
        ww = b['kind'] == 'ww'
        for n in ('iMaxGlobalInstances', 'MovieDefineTag', 'iConquestProb'):
            if ww and g(n) is None:
                err(t, 'World Wonder without <%s>' % n)
            if not ww and n == 'iMaxGlobalInstances' and g(n) is not None:
                err(t, 'ordinary building with iMaxGlobalInstances')
        if ww and g('MovieDefineTag') != 'ART_DEF_MOVIE_HZ_' + b['key']:
            err(t, 'MovieDefineTag %s' % g('MovieDefineTag'))
        for p in paths(e):
            if L['bpaths'].get(p, 0) < 2:
                err(t, 'tag path %s is used by fewer than two live buildings' % p)
        for x in e.iter():
            v = txt(x)
            if not v or not re.match(r'^[A-Z][A-Z0-9_]+$', v) or ln(x) in ('Type', 'Description', 'Civilopedia', 'Strategy', 'ArtDefineTag', 'MovieDefineTag'):
                continue
            if v.startswith('BONUS_') and v not in L['bonus'] and v not in bonus_by:
                err(t, 'unknown bonus %s' % v)
            if v.startswith('UNIT_') and v not in L['units']:
                err(t, 'unknown unit %s' % v)
            if v.startswith('BONUS_') and v in L['bonus'] and not v.startswith('BONUS_HZ_'):
                tr = txt(child(L['bonus'][v], 'TechCityTrade'))
                if tr and L['col'].get(tr, 0) > c:
                    warn(t, '%s is traded only from %s (column %d), later than the building (column %d)' % (v, tr, L['col'].get(tr, 0), c))
        # the building's tech should not come before the resource can be seen
        r = [x for x in T.R if x['key'] == b['res']][0]
        if L['col'].get(r['reveal'], 0) > c:
            err(t, 'building tech column %d is before the reveal of %s (column %d)' % (c, r['key'], L['col'][r['reveal']]))
    for t in by:
        if t[len('BUILDING_HZ_'):] not in [b['key'] for b in T.B]:
            err(t, 'building not in the table')
    return by


def words(s):
    s = re.sub(r'\[[^\]]*\]', '', s)
    return len(s.split())


def check_text(L, bonus_by, bld_by):
    root = parse(F_TXT)
    keys = {}
    for e in kids(root):
        k = txt(child(e, 'Tag'))
        if k in keys:
            err(k, 'text key twice')
        keys[k] = txt(child(e, 'English'))
        if [ln(c) for c in kids(e)] != ['Tag', 'English']:
            err(k, 'TEXT holds %s' % [ln(c) for c in kids(e)])
    try:
        sch = etree.XMLSchema(etree.parse(os.path.join(ASSETS, 'XML', 'Schema', 'Civ4GameText.xsd')))
        if not sch.validate(etree.parse(F_TXT)):
            for e in sch.error_log:
                err('text XSD', 'line %d: %s' % (e.line, e.message))
    except Exception as ex:  # noqa: BLE001
        warn('text XSD', 'not validated: %s' % ex)
    need = []
    for t, e in list(bonus_by.items()) + list(bld_by.items()):
        for n in ('Description', 'Civilopedia', 'Strategy'):
            if child(e, n) is not None:
                need.append(txt(child(e, n)))
    for k in need:
        if k not in keys:
            err(k, 'text key missing')
    for k in keys:
        if k not in need:
            warn(k, 'text key not used')
    allnames = {}
    for r in T.R:
        nm = keys.get('TXT_KEY_BONUS_HZ_%s' % r['key'])
        w = words(keys.get('TXT_KEY_BONUS_HZ_%s_PEDIA' % r['key'], ''))
        if not 80 <= w <= 140:
            err('TXT_KEY_BONUS_HZ_%s_PEDIA' % r['key'], '%d words (brief: 80-140)' % w)
        allnames.setdefault(nm.lower(), []).append(r['key'])
    for b in T.B:
        nm = keys.get('TXT_KEY_BUILDING_HZ_%s' % b['key'])
        w = words(keys.get('TXT_KEY_BUILDING_HZ_%s_PEDIA' % b['key'], ''))
        if not 90 <= w <= 160:
            err('TXT_KEY_BUILDING_HZ_%s_PEDIA' % b['key'], '%d words (AUTHOR_GUIDE: 90-160)' % w)
        s = keys.get('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b['key'], '')
        if re.search(r'\d', s):
            err('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b['key'], 'numbers in a strategy text')
        allnames.setdefault(nm.lower(), []).append(b['key'])
    for nm, ks in allnames.items():
        if len(ks) > 1:
            err(nm, 'display name used twice in the batch: %s' % ks)
        if nm in L['names']:
            err(nm, 'display name already in the game: %s' % L['names'][nm][:3])
    for k, v in keys.items():
        if v is None:
            err(k, 'empty text')
            continue
        if re.search(r'[%<>&]', v) or any(ord(ch) > 127 for ch in v):
            err(k, 'forbidden character')
        if '--' in v:
            warn(k, 'double hyphen')


def check_files():
    for p in (F_BON, F_ART, F_IMP, F_BLD, F_TXT, F_ARTTSV, F_GLY, os.path.join(TR, 'notes_TR.md')):
        if not os.path.exists(p):
            err(os.path.basename(p), 'missing')
            continue
        b = open(p, 'rb').read()
        if any(x > 127 for x in b):
            err(os.path.basename(p), 'non-ASCII bytes')
        if b'\xe2\x80' in b:
            err(os.path.basename(p), 'typographic dash or quote')


def check_art_tsv():
    rows = list(csv.DictReader(open(F_ARTTSV, encoding='utf-8'), delimiter='\t'))
    have = set((r['id'], r['kind']) for r in rows)
    for r in T.R:
        n = r['key'].lower()
        for i, k in (('hz_bonus_' + n, 'icon'), ('hz_bn_' + n, 'model'), ('hz_glyph_' + n, 'glyph')):
            if (i, k) not in have:
                err('art_TR.tsv', 'missing %s %s' % (k, i))
    for b in T.B:
        n = 'hz_' + b['key'].lower()
        if (n, 'icon') not in have:
            err('art_TR.tsv', 'missing icon %s' % n)
        if b['kind'] == 'ww' and (n, 'splash') not in have:
            err('art_TR.tsv', 'missing splash %s' % n)
    for r in rows:
        if len(r['brief'].split()) < 12:
            warn('art_TR.tsv', 'short brief for %s' % r['id'])


def check_sim():
    d = os.path.join(HERE, 'sim')
    for tag in ('duel12', 'std12', 'huge6'):
        p = os.path.join(d, 'sim_%s_check.txt' % tag)
        if not os.path.exists(p):
            warn('sim', '%s not run' % tag)
            continue
        s = open(p, encoding='utf-8').read()
        m = re.search(r'changed cells: (\d+)', s)
        if not m or m.group(1) != '0':
            err('sim ' + tag, 'live resources changed: %s' % (m.group(1) if m else '?'))
        for r in T.R:
            if 'BONUS_HZ_%s ' % r['key'] not in s:
                warn('sim ' + tag, 'BONUS_HZ_%s not in the last run (re-run run_sim.py)' % r['key'])
            elif tag == 'std12':
                mm = re.search(r'BONUS_HZ_%s +min (\d+) +median ([\d.]+)' % r['key'], s)
                if mm and not 3 <= float(mm.group(2)) <= 4.5:
                    warn('sim std12', 'BONUS_HZ_%s median %s copies (target 3-4)' % (r['key'], mm.group(2)))


def main():
    L = load_live()
    check_files()
    bon = check_bonuses(L)
    check_art(L, bon)
    check_improvements(L, bon)
    bld = check_buildings(L, bon)
    check_text(L, bon, bld)
    check_art_tsv()
    check_sim()
    for x in ERR + WARN:
        print(x)
    print('checked: %d resources, %d art defines, %d improvement merge entries, %d buildings' % (
        len(bon), len(T.R), len(G.improvement_order()), len(bld)))
    print('verify_tr: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
