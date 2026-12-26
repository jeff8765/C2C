"""r12-design: read-only lookups for the content plan.  python -I dump.py
Writes into this folder: names_all.tsv, units_workers.tsv, tech_grid.tsv, tech_free_cells.tsv, ww_by_col.tsv, projects.tsv
"""
import os
import re
import sys
from collections import defaultdict, OrderedDict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
leaves, _ = cm.module_leaf_dirs('listed')
TEXT = cm.load_gametext()[0]


def eng(key):
    v = TEXT.get(key) if key else None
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


def gi(e, tag, d=0):
    try:
        return int(e.get(tag))
    except (TypeError, ValueError):
        return d


def w(name, head, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join('' if x is None else str(x) for x in r) + '\n')
    print(name, len(rows))


# ---- every short English text (name clash check)
rows = []
for k, v in TEXT.items():
    if not v:
        continue
    c = cm.clean_name(v)
    if c and len(c) <= 70 and not k.endswith(('_PEDIA', '_STRATEGY', '_QUOTE', '_HELP')):
        rows.append((k, c))
w('names_all.tsv', ['tag', 'english'], rows)

# ---- techs
T = load('CIV4TechInfos.xml', 'TechInfo')
tcol = {}
rows = []
cells = defaultdict(dict)
for t, e in T.items():
    dis = gi(e, 'bDisable')
    x, y = gi(e, 'iGridX'), gi(e, 'iGridY')
    tcol[t] = (x, dis)
    ors = e.list('OrPreReqs')
    ands = e.list('AndPreReqs')
    rows.append((t, eng(e.get('Description')), x, y, e.get('Era'), gi(e, 'iCost'), dis, ','.join(ors), ','.join(ands),
                 'HZ' if '\\modules\\horizons\\' in (e.defined_in or '').lower() else ''))
    if not dis and t != 'TECH_DUMMY':
        cells[x][y] = t
rows.sort(key=lambda r: (r[2], r[3]))
w('tech_grid.tsv', ['type', 'name', 'col', 'row', 'era', 'iCost', 'disabled', 'or', 'and', 'pack'], rows)
rows = []
for x in sorted(cells):
    free = [y for y in range(1, 20, 2) if y not in cells[x]]
    rows.append((x, len(cells[x]), ','.join(map(str, free))))
w('tech_free_cells.tsv', ['col', 'n_techs', 'free_rows'], rows)


def col_of(t):
    return tcol.get(t, (-1, 1))


# ---- units with builds
U = load('CIV4UnitInfos.xml', 'UnitInfo')
B = load('CIV4BuildInfos.xml', 'BuildInfo')
rows = []
for t, e in U.items():
    builds = e.list('Builds')
    if not builds:
        continue
    tech = e.get('PrereqTech') or ''
    x, dis = col_of(tech)
    ups = e.list('UnitUpgrades')
    mc = e.list('MapCategoryTypes')
    rows.append((t, eng(e.get('Description')), e.get('Domain'), e.get('Combat'), tech, x, dis, gi(e, 'iCost'), gi(e, 'iWorkRate'),
                 gi(e, 'iMoves'), ','.join(ups), ','.join(mc), len(builds), e.get('DefaultUnitAI'),
                 ','.join(e.list('PrereqAndBuildings')), e.get('ObsoleteTech') or '',
                 'HZ' if '\\modules\\horizons\\' in (e.defined_in or '').lower() else ''))
rows.sort(key=lambda r: (r[2] or '', r[5]))
w('units_workers.tsv', ['type', 'name', 'domain', 'combat', 'tech', 'col', 'tech_disabled', 'iCost', 'iWorkRate', 'moves', 'upgrades',
                        'mapcat', 'n_builds', 'ai', 'prereq_buildings', 'obsolete', 'pack'], rows)

# ---- world wonders: cost by column
BL = load('CIV4BuildingInfos.xml', 'BuildingInfo')
bycol = defaultdict(list)
natcol = defaultdict(list)
for t, e in BL.items():
    tech = e.get('PrereqTech') or ''
    x, dis = col_of(tech)
    for tt in e.list('TechTypes'):
        xx, dd = col_of(tt)
        if dd:
            dis = 1
        x = max(x, xx)
    cost = gi(e, 'iCost', -1)
    if dis or cost <= 0 or x <= 0:
        continue
    if gi(e, 'iMaxGlobalInstances', -1) != -1:
        bycol[x].append((cost, t))
    elif gi(e, 'iMaxPlayerInstances', -1) != -1 or gi(e, 'iMaxTeamInstances', -1) != -1:
        natcol[x].append((cost, t))
rows = []
for x in range(1, 182):
    ww = sorted(bycol.get(x, []))
    nw = sorted(natcol.get(x, []))
    med = ww[len(ww) // 2][0] if ww else ''
    medn = nw[len(nw) // 2][0] if nw else ''
    ex = '; '.join('%s %d' % (t.replace('BUILDING_', ''), c) for c, t in ww[:4])
    rows.append((x, len(ww), med, ww[0][0] if ww else '', ww[-1][0] if ww else '', len(nw), medn, ex))
w('ww_by_col.tsv', ['col', 'n_ww', 'median_ww_cost', 'min', 'max', 'n_nw', 'median_nw_cost', 'examples'], rows)

# ---- projects
P = load('CIV4ProjectInfo.xml', 'ProjectInfo')
rows = []
for t, e in P.items():
    tech = e.get('TechPrereq') or ''
    rows.append((t, eng(e.get('Description')), tech, col_of(tech)[0], gi(e, 'iCost'), gi(e, 'iMaxGlobalInstances', -1),
                 gi(e, 'iMaxTeamInstances', -1), ','.join(e.list('MapCategoryTypes')),
                 ' '.join('%s=%s' % (k, e.get(k)) for k in e.tags if k not in ('Type', 'Description', 'Civilopedia', 'Strategy', 'Button',
                                                                             'TechPrereq', 'iCost', 'MapCategoryTypes', 'iMaxGlobalInstances',
                                                                             'iMaxTeamInstances', 'CreateSound', 'MovieDefineTag', 'Help')
                          and e.get(k) not in (None, '', '0', 'NONE', '-1'))[:300],
                 'HZ' if '\\modules\\horizons\\' in (e.defined_in or '').lower() else ''))
rows.sort(key=lambda r: r[3])
w('projects.tsv', ['type', 'name', 'tech', 'col', 'iCost', 'maxGlobal', 'maxTeam', 'mapcat', 'tags', 'pack'], rows)
