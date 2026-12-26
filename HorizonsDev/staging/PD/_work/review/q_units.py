import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pd_lib import *
def load(files, tag):
    merged, log = M.load_infos([f for f in files if os.path.isfile(f)], tag)
    return merged
unit_files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
for d in m.leaves:
    unit_files += M.files_matching(d, '_CIV4UnitInfos.xml')
UNITS = load(unit_files, 'UnitInfo')
def xml(e, tag):
    el = e.el(tag)
    return re.sub(r'\s+', ' ', re.sub(r'</?[A-Za-z]+[^>]*>', ' ', etree.tostring(el, encoding='unicode'))).strip() if el is not None else None
space = []
for t, e in sorted(UNITS.items()):
    cats = xml(e, 'MapCategoryTypes') or ''
    if not re.search(r'CISLUNAR|LUNAR|MARTIAN|VENUSIAN|JOVIAN|TITANIC|SOLAR_SYSTEM', cats):
        continue
    space.append(t)
    pt = e.get('PrereqTech')
    td = techs.get(pt, {})
    if len(sys.argv) > 1 and not re.search(sys.argv[1], t):
        continue
    print('%s "%s" dom=%s cats=[%s] allTerr=%s imp=%s moves=%s tech=%s(x%s %s) combat=%s ai=%s' % (
        t, eng(e.get('Description')), (e.get('Domain') or '').replace('DOMAIN_', ''), cats.replace('MAPCATEGORY_', ''), e.get('bCanMoveAllTerrain'), e.get('bCanMoveImpassable'),
        e.get('iMoves'), pt, td.get('x'), 'ok' if td.get('enabled') else 'DISABLED', e.get('Combat'), e.get('DefaultUnitAI')))
    for tag in ('TerrainImpassables', 'TerrainPassableTechs', 'FeatureImpassables', 'FeaturePassableTechs', 'TerrainNatives'):
        x = xml(e, tag)
        if x:
            print('      %s: %s' % (tag, x[:400]))
print(len(space), 'space-category units')
