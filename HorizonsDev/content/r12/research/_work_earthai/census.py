# READ-ONLY census of map-changing builds (round 12, r12-eng-earthai). Writes only into this folder and ../terraform_builds.tsv
import os, re, sys, json
from collections import OrderedDict, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\survey")
import c2c_model as M

leaves, disabled = M.module_leaf_dirs('listed')

def files(core_rel_dir, core_name, suffix, core_glob_suffix=True):
    out = [os.path.join(M.XML, core_rel_dir, core_name)]
    if core_glob_suffix:
        out += [f for f in M.files_matching(os.path.join(M.XML, core_rel_dir), suffix, recursive=False) if f not in out]
    for d in leaves:
        out += M.files_matching(d, suffix)
    return out

techs, _ = M.load_infos(files("Technologies", "CIV4TechInfos.xml", "_CIV4TechInfos.xml"), 'TechInfo')
builds, blog = M.load_infos(files("Units", "CIV4BuildInfos.xml", "_CIV4BuildInfos.xml"), 'BuildInfo')
imps, _ = M.load_infos(files("Terrain", "CIV4ImprovementInfos.xml", "_CIV4ImprovementInfos.xml"), 'ImprovementInfo')
units, _ = M.load_infos(files("Units", "CIV4UnitInfos.xml", "_CIV4UnitInfos.xml"), 'UnitInfo')
terrs, _ = M.load_infos(files("Terrain", "CIV4TerrainInfos.xml", "_CIV4TerrainInfos.xml"), 'TerrainInfo')
feats, _ = M.load_infos(files("Terrain", "CIV4FeatureInfos.xml", "_CIV4FeatureInfos.xml"), 'FeatureInfo')
text, *_ = M.load_gametext()

# unit file list check (core UnitInfos are split in many files?)
unit_files = files("Units", "CIV4UnitInfos.xml", "_CIV4UnitInfos.xml")

def tech_desc(t):
    if not t or t == 'NONE':
        return ('', '', '', '')
    e = techs.get(t)
    if e is None:
        return (t, '?', '?', 'MISSING')
    dis = e.get('bDisable') == '1'
    dead = 'DEAD(bDisable)' if dis else ''
    if t == 'TECH_DUMMY':
        dead = 'DEAD(TECH_DUMMY)'
    return (t, e.get('iGridX', '?'), (e.get('Era') or '').replace('C2C_ERA_', ''), dead)

def yields(el):
    if el is None:
        return ''
    v = [M.txt(c) for c in M.kids(el)]
    return '/'.join(v)

def makes_valid(e, tag, child, key):
    out = []
    el = e.el(tag)
    if el is None:
        return out
    for c in M.kids(el, child):
        t = M.kidtxt(c, key)
        b = M.kidtxt(c, 'bMakesValid', '1')
        if b == '1':
            out.append(t)
    return out

# units -> builds
unit_builds = defaultdict(list)
# Builds is a vector merged as a UNION across module entries (CvUnitInfo.cpp:5334 CopyNonDefaultsFromVector)
for uf in unit_files:
    root = M.parse_xml(uf)
    for info in M.descend(root, 'UnitInfo'):
        u = M.kidtxt(info, 'Type')
        if u not in units:
            continue
        bl = M.kid(info, 'Builds')
        if bl is None:
            continue
        for b in M.descend(bl, 'BuildType'):
            if u not in unit_builds[M.txt(b)]:
                unit_builds[M.txt(b)].append(u)

def unit_dead(u):
    e = units[u]
    t = e.get('PrereqTech')
    td = tech_desc(t)
    if td[3]:
        return True
    if e.get('iCost') == '-1':
        return True
    return False

def feature_structs(e):
    out = []
    el = e.el('FeatureStructs')
    if el is None:
        return out
    for fs in M.kids(el, 'FeatureStruct'):
        out.append(dict(f=M.kidtxt(fs, 'FeatureType'), tech=M.kidtxt(fs, 'PrereqTech') or '', time=M.kidtxt(fs, 'iTime', '0'),
                        prod=M.kidtxt(fs, 'iProduction', '0'), remove=M.kidtxt(fs, 'bRemove', '0') == '1'))
    return out

rows = []
cats = defaultdict(list)
for b, e in builds.items():
    tc = e.get('TerrainChange') or ''
    fc = e.get('FeatureChange') or ''
    imp = e.get('ImprovementType') or ''
    route = e.get('RouteType') or ''
    if route == 'NONE':
        route = ''
    if imp == 'NONE':
        imp = ''
    fss = feature_structs(e)
    removes = [f['f'] for f in fss if f['remove']]
    pyhandled = 'GROW_FOREST' in b
    terraformish = re.search('TERRAFORM|GROW_FOREST|PLANT|PLACE_|DRAIN|IRRIGAT|RECLAIM|CANAL|POLDER|DAM\\b|FLOOD', b) is not None
    kind = None
    if tc:
        kind = 'terrain'
    elif fc:
        kind = 'feature'
    elif pyhandled:
        kind = 'python-feature'
    elif not imp and not route and removes:
        kind = 'remove-only'
    if kind is None and imp and re.search('TERRAFORM|POLDER|_DAM|CANAL|LEVEE|TERRACE|QANAT|DIKE|DYKE|RESERVOIR|IRRIGATION_CHANNEL', b):
        kind = 'improvement(named)'
    if kind is None:
        if terraformish:
            cats['other_named'].append((b, imp, route))
        continue
    t = tech_desc(e.get('PrereqTech'))
    ot = e.get('ObsoleteTech') or ''
    ie = imps.get(imp) if imp else None
    if ie is not None:
        it = ie.get('PrereqTech') or ''
        tmv = makes_valid(ie, 'TerrainMakesValids', 'TerrainMakesValid', 'TerrainType')
        fmv = makes_valid(ie, 'FeatureMakesValids', 'FeatureMakesValid', 'FeatureType')
        flags = [k for k in ('bHillsMakesValid', 'bFreshWaterMakesValid', 'bRiverSideMakesValid', 'bNoFreshWater', 'bRequiresFlatlands',
                             'bRequiresRiverSide', 'bRequiresIrrigation', 'bRequiresFeature', 'bPeakImprovement', 'bWaterImprovement',
                             'bOutsideBorders', 'bExtraterresial', 'bNotOnAnyBonus', 'bPlacesTerrain', 'bPlacesFeature', 'bGraphicalOnly')
                 if ie.get(k) == '1']
        mc = ','.join(ie.list('MapCategoryTypes'))
        iy = yields(ie.el('YieldChanges'))
        idesc = ''
    else:
        it = ''; tmv = []; fmv = []; flags = []; mc = ''; iy = ''
    us = unit_builds.get(b, [])
    live_units = [u for u in us if not unit_dead(u)]
    dead_units = [u for u in us if unit_dead(u)]
    src = M.rel(e.defined_in)
    dead = t[3]
    if e.get('iTime') and e.get('iTime').startswith('-'):
        dead = (dead + ' iTime<0').strip()
    if not live_units:
        dead = (dead + ' NO_LIVE_UNIT').strip()
    rows.append(OrderedDict(
        build=b, kind=kind, to=(tc or fc or ('(python)' if pyhandled else '-')), removes=','.join(removes),
        tech=t[0], gridx=t[1], era=t[2], obsolete=ot, iTime=e.get('iTime', ''), iCost=e.get('iCost', ''), bKill=e.get('bKill', '0'),
        placeholder=imp, imp_tech=it, imp_yields=iy, valid_terrain=','.join(tmv), valid_feature=','.join(fmv), imp_flags=','.join(flags),
        mapcat=mc, units=','.join(live_units), dead_units=','.join(dead_units), dead=dead, file=src,
        name=M.clean_name(text.get(e.get('Description') or '', '') or '')))

cols = list(rows[0].keys())
out = os.path.join(os.path.dirname(HERE), 'terraform_builds.tsv')
with open(out, 'w', encoding='ascii', errors='replace', newline='\n') as f:
    f.write('\t'.join(cols) + '\n')
    for r in rows:
        f.write('\t'.join(str(r[c]) for c in cols) + '\n')
print('rows', len(rows), 'by kind', {k: sum(1 for r in rows if r['kind'] == k) for k in set(r['kind'] for r in rows)})
print('other named builds (not map-changing):', len(cats['other_named']))
with open(os.path.join(HERE, 'other_named.txt'), 'w') as f:
    for x in cats['other_named']:
        f.write('%s\t%s\t%s\n' % x)
print('leaves', [M.rel(d) for d in leaves])
print('build files', [x[0] for x in blog['file_counts']])
# dump terrain + feature summaries
with open(os.path.join(HERE, 'terrains.tsv'), 'w', encoding='ascii', errors='replace') as f:
    for t, e in terrs.items():
        f.write('\t'.join([t, yields(e.el('Yields')), e.get('bWater', '0'), e.get('bFound', ''), e.get('bFoundCoast', ''), ','.join(e.list('MapCategoryTypes')), e.get('bGraphicalOnly', '0'), M.rel(e.defined_in), M.clean_name(text.get(e.get('Description') or '', '') or '')]) + '\n')
with open(os.path.join(HERE, 'features.tsv'), 'w', encoding='ascii', errors='replace') as f:
    for t, e in feats.items():
        f.write('\t'.join([t, yields(e.el('YieldChanges')), 'grow=' + (e.get('iGrowth') or '0'), 'app=' + (e.get('iAppearance') or '0'),
                           'noImp=' + (e.get('bNoImprovement') or '0'), 'terr=' + ','.join(makes_valid(e, 'TerrainBooleans', 'TerrainBoolean', 'TerrainType')),
                           ','.join(e.list('MapCategoryTypes')), M.rel(e.defined_in)]) + '\n')
