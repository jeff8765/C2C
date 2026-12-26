# -*- coding: utf-8 -*-
"""Read-only dump of everything batch UN needs to know about live space units, terrains and gate buildings."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, 'Assets')
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
out = open(os.path.join(HERE, 'dump1.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(' '.join(str(x) for x in a) + '\n')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


def kid(el, name):
    for c in el:
        if ln(c) == name:
            return c
    return None


def kt(el, name, d=None):
    c = kid(el, name)
    return (c.text or '').strip() if c is not None else d


def lst(el, name):
    c = kid(el, name)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c if ln(x)]


P('== top-level keys of hz_refs:', sorted(R.keys()))
P('== kinds:', dict((k, v['n']) for k, v in R['kinds'].items()))
P('== module leaves:', R.get('module_leaves'))
P('== eras:', R.get('eras'))

# ---------------------------------------------------------------- terrains
P('\n==== TERRAINS (non-Earth categories) ====')
tfiles = R['kinds']['TerrainInfo']['files']
P('terrain files:', tfiles)
terr = {}
for rel in tfiles:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'TerrainInfo':
            t = kt(e, 'Type')
            cats = lst(e, 'MapCategoryTypes')
            terr[t] = cats
            if cats != ['MAPCATEGORY_EARTH']:
                P('%-40s %s  water=%s impass=%s found=%s' % (t, ','.join(c.replace('MAPCATEGORY_', '') for c in cats) or '(none)',
                                                           kt(e, 'bWater'), kt(e, 'bImpassable'), kt(e, 'bFound')))
P('earth-only terrains:', sum(1 for v in terr.values() if v == ['MAPCATEGORY_EARTH']))

# ---------------------------------------------------------------- units
SPACE = ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'TITANIC', 'SOLAR_SYSTEM')
ufiles = R['kinds']['UnitInfo']['files']
P('\n==== unit files ====')
for f in ufiles:
    P('  ', f)
units = collections.OrderedDict()
for rel in ufiles:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'UnitInfo':
            t = kt(e, 'Type')
            if t in units:
                # sparse patch: merge
                for c in e:
                    if ln(c) and ln(c) != 'Type':
                        units[t][1][ln(c)] = c
                continue
            units[t] = (rel, collections.OrderedDict((ln(c), c) for c in e if ln(c)))


def ut(u, name, d=None):
    c = u[1].get(name)
    return (c.text or '').strip() if c is not None else d


def ul(u, name):
    c = u[1].get(name)
    if c is None:
        return []
    return [(x.text or '').strip() for x in c if ln(x)]


def techinfo(t):
    k = R['techs'].get(t)
    if not k:
        return '?'
    return '%s x%d %s%s' % ((k['era'] or '').replace('C2C_ERA_', '').replace('ERA_', ''), k['x'], 'ON' if k['enabled'] else 'DISABLED', '')


P('\n==== LIVE-or-dead units with any space category ====')
P('type\tfile\tcombat\tdomain\tcats\tAI\ttech\ttechinfo\tcost\tcombatStr\tmoves\tandB\torB\tbonus\tart\tflags')
gate_buildings = collections.Counter()
space_units = []
for t, u in units.items():
    cats = [c.replace('MAPCATEGORY_', '') for c in ul(u, 'MapCategoryTypes')]
    if not any(c in SPACE for c in cats):
        continue
    space_units.append(t)
    andb = ul(u, 'PrereqAndBuildings')
    orb = ul(u, 'PrereqOrBuildings')
    for b in andb + orb:
        gate_buildings[b] += 1
    art = []
    umg = u[1].get('UnitMeshGroups')
    if umg is not None:
        for x in umg.iter():
            if ln(x) in ('EarlyArtDefineTag', 'LateArtDefineTag', 'MiddleArtDefineTag'):
                art.append((x.text or '').strip())
    flags = [n for n in ('bCanMoveAllTerrain', 'bCanMoveImpassable', 'bIgnoreTerrainCost', 'bOnlyDefensive', 'bNoCapture', 'bRivalTerritory',
                         'bMilitarySupport', 'bMilitaryHappiness', 'bMilitaryProduction', 'bFood', 'bFound', 'bPillage', 'bIgnoreBuildingDefense',
                         'bMilitaryTrade', 'bNoNonTypeProdMods', 'bNoDefensiveBonus', 'bFirstStrikeImmune') if ut(u, n) == '1']
    pt = ut(u, 'PrereqTech')
    P('\t'.join(str(x) for x in (t, os.path.basename(u[0]), (ut(u, 'Combat') or '').replace('UNITCOMBAT_', ''), (ut(u, 'Domain') or '').replace('DOMAIN_', ''),
                                 ','.join(cats), (ut(u, 'DefaultUnitAI') or '').replace('UNITAI_', ''), pt, techinfo(pt), ut(u, 'iCost'), ut(u, 'iCombat'),
                                 ut(u, 'iMoves'), ','.join(andb), ','.join(orb), ut(u, 'BonusType'), ','.join(sorted(set(art))), ' '.join(flags))))

P('\n==== gate buildings used by space units ====')
for b, n in gate_buildings.most_common():
    k = R['buildings'].get(b)
    if k is None:
        P('%-50s x%d  UNKNOWN' % (b, n))
        continue
    P('%-50s x%d  %-32s tech=%s [%s] live=%s cls=%s cost=%s cats=%s' % (b, n, k['name'], k['tech'], techinfo(k['tech']) if k['tech'] else '-', k['live'], k['cls'], k['cost'],
                                                                 ','.join(c.replace('MAPCATEGORY_', '') for c in k['cats'])))

P('\n==== space buildings that look like ports / yards / factories / colony cores ====')
pat = re.compile(r'PORT|DOCK|YARD|FACTORY|LAUNCH|MAGLEV|MANUFACT|SPACE_COLONY|COLONY_CORE|HANGAR|DEPOT|TERMINAL|FREIGHT|CARGO|TRADE|BARRACK|GARRISON|DEFENS|MILITARY|ARMORY|ARSENAL|BASE|FORT')
rows = []
for b, k in R['buildings'].items():
    cats = [c.replace('MAPCATEGORY_', '') for c in k['cats']]
    if not any(c in SPACE for c in cats):
        continue
    if not pat.search(b):
        continue
    rows.append((','.join(cats), b, k))
rows.sort(key=lambda r: (r[0], r[1]))
for cats, b, k in rows:
    P('%-46s %-36s tech=%-34s [%s] live=%s cls=%s cost=%s | %s' % (b, (k['name'] or '')[:36], k['tech'], techinfo(k['tech']) if k['tech'] else '-', k['live'], k['cls'], k['cost'], cats))

# ---------------------------------------------------------------- unit path usage
P('\n==== UnitInfo paths (count) ====')
for p, n in sorted(R['kinds']['UnitInfo']['paths'].items()):
    P('%6d  %s' % (n, p))

P('\n==== UnitArtInfo paths (count) ====')
for p, n in sorted(R['kinds']['UnitArtInfo']['paths'].items()):
    P('%6d  %s' % (n, p))
out.close()
print('ok', len(units), 'units;', len(space_units), 'space units')
