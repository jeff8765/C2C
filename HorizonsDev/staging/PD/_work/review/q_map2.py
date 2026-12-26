import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pd_lib import *
P2K = os.path.join(M.ASSETS if hasattr(M, 'ASSETS') else os.path.join(M.MOD, 'Assets'), 'Modules', 'Pepper2000')
def load(files, tag):
    merged, log = M.load_infos([f for f in files if os.path.isfile(f)], tag)
    return merged
TERR = load([os.path.join(M.XML, 'Terrain', 'CIV4TerrainInfos.xml'), os.path.join(P2K, 'P2K_CIV4TerrainInfos.xml')], 'TerrainInfo')
FEAT = load([os.path.join(M.XML, 'Terrain', 'CIV4FeatureInfos.xml'), os.path.join(P2K, 'P2K_CIV4FeatureInfos.xml')], 'FeatureInfo')
WORLD = load([os.path.join(M.XML, 'GameInfo', 'CIV4WorldInfo.xml')], 'WorldInfo')
def xml(e, tag):
    el = e.el(tag)
    return re.sub(r'\s+', ' ', etree.tostring(el, encoding='unicode')) if el is not None else None
print('--- terrains')
for t in ('TERRAIN_ORBIT', 'TERRAIN_MARTIAN_ICE', 'TERRAIN_METHANE_OCEAN', 'TERRAIN_TITAN', 'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_MARTIAN_DESERT', 'TERRAIN_MARTIAN_DUNES',
          'TERRAIN_LUNAR_REGOLITH', 'TERRAIN_VENUS', 'TERRAIN_VENUS_LOWLANDS', 'TERRAIN_VENUS_HIGHLANDS', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_INNER_SOLAR_SYSTEM'):
    e = TERR.get(t)
    if e is None:
        print(t, 'MISSING'); continue
    print(t, '"%s"' % eng(e.get('Description')), 'bWater', e.get('bWater'), 'bImpassable', e.get('bImpassable'), 'bFound', e.get('bFound'), 'bFoundCoast', e.get('bFoundCoast'),
          'bFoundFreshWater', e.get('bFoundFreshWater'), 'yields', nums(e, 'Yields'), 'cats', xml(e, 'MapCategoryTypes'), 'src', os.path.basename(e.defined_in))
print('--- features')
for f in ('FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_SMALL_MOON', 'FEATURE_OORT_CLOUD', 'FEATURE_SEDNOID', 'FEATURE_CRATER_SMALL', 'FEATURE_CRATER_MEDIUM', 'FEATURE_CRATER_LARGE'):
    e = FEAT.get(f)
    if e is None:
        print(f, 'MISSING'); continue
    flags = dict((k, e.get(k)) for k in ('bNoCoast', 'bNoRiver', 'bNoAdjacent', 'bRequiresFlatlands', 'bRequiresRiver', 'bImpassable', 'bNoCity', 'bNoImprovement', 'iAppearance', 'iDisappearance', 'bAddsFreshWater') if e.get(k) not in (None, '0'))
    print(f, '"%s"' % eng(e.get('Description')), flags, 'terr', xml(e, 'TerrainBooleans'), 'cats', xml(e, 'MapCategoryTypes'), 'yields', nums(e, 'YieldChanges'))
print('--- world sizes: normal plots vs Sol plots')
sol = open(os.path.join(S, 'mapfix', 'v2', 'C2C_Sol.py'), encoding='utf-8').read()
G = re.findall(r'(?:WORLDSIZE_([A-Z]+)|\b([67])):\s*\((\d+), (\d+)\)', sol)
for ws, num, a, b in G:
    key = 'WORLDSIZE_' + ws if ws else {'6': 'WORLDSIZE_GIANT', '7': 'WORLDSIZE_GIGANTIC'}[num]
    w = WORLD[key]
    normal = 16 * int(w.get('iGridWidth')) * int(w.get('iGridHeight'))
    solp = 16 * int(a) * int(b)
    print(key, 'normal %dx%d = %d' % (4 * int(w.get('iGridWidth')), 4 * int(w.get('iGridHeight')), normal), 'sol %dx%d = %d' % (4 * int(a), 4 * int(b), solp), 'ratio %.2f' % (solp / normal))
print('--- Titanic buildings with water / terrain / feature gates')
for r in rows:
    if not r['live']:
        continue
    e = r['e']
    c = cat_s(r)
    if 'TITA' not in c:
        continue
    bits = []
    for tag in ('bWater', 'bRiver', 'bFreshWater', 'iMinAreaSize'):
        v = e.get(tag)
        if v not in (None, '0', '-1'):
            bits.append('%s=%s' % (tag, v))
    for tag in ('PrereqOrTerrain', 'PrereqAndTerrain', 'PrereqOrFeature', 'PrereqOrImprovement'):
        x = xml(e, tag)
        if x:
            bits.append(re.sub(r'</?[A-Za-z]+>', ' ', x).strip())
    if bits:
        print('  ', r['t'], '|', eng(e.get('Description')), '|', c, '|', '; '.join(re.sub(r'\s+', ' ', b) for b in bits))
