"""What can be founded / improved / featured on the Sun-ring terrains today. Read only. Output out/terrain.txt"""
import os
import sys
from collections import OrderedDict, defaultdict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
W = os.path.join(HZ, r"content\r16\research\_work_census")
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

leaves, _ = cm.module_leaf_dirs('listed')
TEXT = cm.load_gametext()[0]


def eng(k):
    v = TEXT.get(k) if k else None
    return cm.clean_name(v) if v else ''


def files_for(suffix):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


def load(suf, tag):
    return cm.load_infos(files_for(suf), tag)[0]


TERR = load('CIV4TerrainInfos.xml', 'TerrainInfo')
IMP = load('CIV4ImprovementInfos.xml', 'ImprovementInfo')
FEAT = load('CIV4FeatureInfos.xml', 'FeatureInfo')
BUILD = load('CIV4BuildInfos.xml', 'BuildInfo')
UNIT = load('CIV4UnitInfos.xml', 'UnitInfo')
TECH = load('CIV4TechInfos.xml', 'TechInfo')
BONUS = load('CIV4BonusInfos.xml', 'BonusInfo')
DIS = set(t for t, e in TECH.items() if e.get('bDisable') == '1' or t == 'TECH_DUMMY')


def col(t):
    e = TECH.get(t)
    return e.get('iGridX') if e is not None else '?'


def kids(e, tag):
    el = e.el(tag)
    return [] if el is None else [c for c in cm.kids(el)]


def kt(c, name):
    return cm.kidtxt(c, name)


WANT = ['TERRAIN_SUN', 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_CISLUNAR_SPACE',
        'TERRAIN_VENUS', 'TERRAIN_OUTER_SOLAR_SYSTEM']
out = []
for t in WANT:
    e = TERR[t]
    ys = [cm.txt(c) for c in kids(e, 'Yields')]
    cats = [cm.txt(c) for c in kids(e, 'MapCategoryTypes')]
    out.append('%s: bFound=%s bImpassable=%s bWater=%s iMovement=%s yields=%s cats=%s culturedist=%s file=%s' % (
        t, e.get('bFound'), e.get('bImpassable'), e.get('bWater'), e.get('iMovement'), ys, cats, e.get('iCultureDistance'),
        os.path.basename(e.defined_in)))

# improvements valid by terrain
imp_by_terr = defaultdict(list)
imp_by_feat = defaultdict(list)
for i, e in IMP.items():
    for c in kids(e, 'TerrainMakesValids'):
        if kt(c, 'bMakesValid') == '1':
            imp_by_terr[kt(c, 'TerrainType')].append(i)
    for c in kids(e, 'FeatureMakesValids'):
        if kt(c, 'bMakesValid') == '1':
            imp_by_feat[kt(c, 'FeatureType')].append(i)
builds_for = defaultdict(list)
for b, e in BUILD.items():
    if e.get('ImprovementType'):
        builds_for[e.get('ImprovementType')].append(b)
units_for = defaultdict(list)
for u, e in UNIT.items():
    for c in kids(e, 'Builds'):
        units_for[cm.txt(c) if not list(cm.kids(c)) else kt(c, 'BuildType')].append(u)
for c_ in []:
    pass


def imp_line(i):
    e = IMP[i]
    ys = [cm.txt(c) for c in kids(e, 'YieldChanges')]
    bl = []
    for b in builds_for.get(i, []):
        be = BUILD[b]
        pt = be.get('PrereqTech')
        us = units_for.get(b, [])
        uinfo = []
        for u in us:
            ue = UNIT[u]
            ut = ue.get('PrereqTech')
            uinfo.append('%s(%s c%s%s)' % (u, ut, col(ut), ' DEAD' if ut in DIS else ''))
        bl.append('%s [tech %s c%s%s, iTime %s] units: %s' % (b, pt, col(pt), ' DEAD' if pt in DIS else '', be.get('iTime'), ', '.join(uinfo) or 'NONE'))
    return '    %s "%s" yields=%s tech=%s bOutsideBorders=%s bExtraterr=%s upgrade=%s file=%s\n        builds: %s' % (
        i, eng(e.get('Description')), ys, e.get('PrereqTech'), e.get('bOutsideBorders'), e.get('bExtraterresial'),
        e.get('ImprovementUpgrade'), os.path.basename(e.defined_in), ' | '.join(bl) or 'none')


for t in WANT:
    out.append('\nIMPROVEMENTS valid on %s (TerrainMakesValids):' % t)
    for i in imp_by_terr.get(t, []):
        out.append(imp_line(i))
out.append('\nIMPROVEMENTS valid via FEATURE_ASTEROIDS:')
for i in imp_by_feat.get('FEATURE_ASTEROIDS', []):
    out.append(imp_line(i))

# features allowed on these terrains
for t in WANT:
    fl = []
    for f, e in FEAT.items():
        for c in kids(e, 'TerrainBooleans'):
            if kt(c, 'TerrainType') == t and kt(c, 'bTerrain') == '1':
                fl.append('%s(app %s)' % (f, e.get('iAppearance')))
    out.append('\nFEATURES with TerrainBoolean %s: %s' % (t, ', '.join(fl) or 'none'))

# bonuses on these terrains
for t in WANT:
    bl = []
    for b, e in BONUS.items():
        terr = [cm.txt(c) if not list(cm.kids(c)) else kt(c, 'TerrainType') for c in kids(e, 'TerrainBooleans')]
        if t in terr:
            bl.append(b)
    out.append('BONUSES on %s: %s' % (t, ', '.join(bl) or 'none'))

open(os.path.join(W, 'out', 'terrain.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print('ok')
