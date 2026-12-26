# -*- coding: utf-8 -*-
"""Checks 3: improvements/builds, civics, earth-building categories, core prereq counts, features, uranus/neptune, science, compat, ladders."""
import io, sys, os, re, collections
from rv_lib import *

out = io.open(os.path.join(HERE, 'o3_checks.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(u' '.join(str(x) for x in a) + u'\n')


SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
SPACESET = set(SPACE)
texts = guide_texts()
linked = collections.OrderedDict()
for tag, en in texts.items():
    for mm in LINK_RE.finditer(en or ''):
        linked.setdefault(mm.group(1), []).append(tag)


def cats(e):
    return e.list('MapCategoryTypes')


def sc(e):
    return ','.join(c.replace('MAPCATEGORY_', '')[:5] for c in cats(e)) or 'ANY'


def ints(e, tag):
    el = e.el(tag)
    if el is None:
        return []
    r = []
    for c in M.kids(el):
        try:
            r.append(int(M.txt(c)))
        except Exception:
            r.append(0)
    return r


def terr_list(e, tag):
    el = e.el(tag)
    r = []
    if el is None:
        return r
    for c in M.kids(el):
        ks = list(M.kids(c))
        if ks:
            r.append(M.txt(ks[0]))
    return r


def techs_in(e, tag):
    el = e.el(tag)
    r = []
    if el is None:
        return r
    for c in el.iter():
        if M.ln(c) in ('PrereqTech', 'TechType'):
            r.append(M.txt(c))
    return r


# ---------------------------------------------------------------- G improvements & builds
P('=== G. linked improvements: builds, build tech, units ===')
build_of = collections.defaultdict(list)
for b, e in builds.items():
    imp = e.get('ImprovementType')
    if imp and imp != 'NONE':
        build_of[imp].append(b)
units_with = collections.defaultdict(list)
for u, e in units.items():
    for b in e.list('Builds'):
        units_with[b].append(u)


def unit_live(u):
    e = units[u]
    pt = e.get('PrereqTech')
    if pt and pt != 'NONE' and not tech_enabled(pt):
        return False
    for x in e.list('TechTypes'):
        if x and x != 'NONE' and not tech_enabled(x):
            return False
    return True


for t in linked:
    if not t.startswith('IMPROVEMENT_'):
        continue
    e = improvements[t]
    P('%s "%s" impTech=%s yields=%s' % (t, name_of(e), tech_info(e.get('PrereqTech')) if e.get('PrereqTech') else None, flat(e.el('YieldChanges')) if e.el('YieldChanges') is not None else None))
    lad = techs_in(e, 'TechYieldChanges')
    P('     techYield techs: %s' % ['%s%s' % (tech_name(x), '' if tech_enabled(x) else '(DISABLED)') for x in lad])
    for tg in ('FeatureMakesValids', 'bRequiresFeature', 'ImprovementUpgrade', 'iUpgradeTime', 'bOutsideBorders', 'MapCategoryTypes', 'PrereqNatureYields', 'bRequiresFlatlands'):
        el = e.el(tg)
        if el is not None and flat(el) not in (None, '', '0', 'NONE'):
            P('     %s: %s' % (tg, flat(el)))
    for b in build_of.get(t, []):
        be = builds[b]
        us = units_with.get(b, [])
        P('     build %s tech=%s time=%s cats=%s | units: %s' % (b, tech_info(be.get('PrereqTech')) if be.get('PrereqTech') else None, be.get('iTime'), sc(be), ', '.join('%s%s' % (u.replace('UNIT_', ''), '' if unit_live(u) else '(DEAD)') for u in us)))
        for tg in ('TerrainStructs', 'FeatureStructs', 'PrereqBonusTypes', 'ObsoleteTech'):
            el = be.el(tg)
            if el is not None and flat(el) not in (None, '', '0', 'NONE'):
                P('         %s: %s' % (tg, flat(el)[:400]))
    if not build_of.get(t):
        P('     !! NO BUILD creates this improvement; upgrades-from: %s' % [i for i, ie in improvements.items() if ie.get('ImprovementUpgrade') == t])

# ---------------------------------------------------------------- I civics
P('\n=== I. civics: per option, civics with TechPrereq in Stellar(GALACTIC) era (enabled) ===')
by_opt = collections.defaultdict(list)
for c, e in civics.items():
    pt = e.get('TechPrereq')
    te = techs.get(pt) if pt else None
    by_opt[e.get('CivicOptionType')].append((c, name_of(e), pt, te.get('Era') if te is not None else None, tech_enabled(pt) if pt and pt != 'NONE' else True, e.get('Upkeep'), int(te.get('iGridX') or 0) if te is not None else -1))
for o in civicopts:
    lst = by_opt.get(o, [])
    st = [x for x in lst if x[3] == 'C2C_ERA_GALACTIC' and x[4]]
    dead = [x for x in lst if not x[4]]
    P('%s "%s": %d civics; Stellar-era enabled: %s ; DISABLED-tech civics: %s' % (o, name_of(civicopts[o]), len(lst), [(x[1], tech_name(x[2]), x[5].replace('UPKEEP_', '') if x[5] else None) for x in st], [(x[1], x[2]) for x in dead]))
P('specialist ANDROID_WORKER:', name_of(specialists['SPECIALIST_ANDROID_WORKER']) if 'SPECIALIST_ANDROID_WORKER' in specialists else 'MISSING')

# ---------------------------------------------------------------- J earth building categories
P('\n=== J. map categories of buildings that can be built on Earth ===')
cnt = collections.Counter()
ex = collections.defaultdict(list)
for t, e in buildings.items():
    if not bld_live(e):
        continue
    c = cats(e)
    if not c:
        key = 'ANY(empty)'
    elif 'MAPCATEGORY_EARTH' in c and not any(x in SPACESET for x in c):
        key = 'EARTH (no space cat)'
    elif 'MAPCATEGORY_EARTH' in c:
        key = 'EARTH + some space'
    elif all(x in SPACESET for x in c):
        key = 'space only'
    else:
        key = 'other: ' + sc(e)
    cnt[key] += 1
    if len(ex[key]) < 40:
        ex[key].append(t.replace('BUILDING_', ''))
for k, v in cnt.most_common():
    P('  %-28s %5d   e.g. %s' % (k, v, ', '.join(ex[k][:40]) if k != 'EARTH (no space cat)' and k != 'space only' else ''))
P('per space category: number of live buildings whose cats include it:')
for s in SPACE:
    n = sum(1 for t, e in buildings.items() if bld_live(e) and s in cats(e))
    n_only = sum(1 for t, e in buildings.items() if bld_live(e) and cats(e) == [s])
    P('   %s: %d (exclusive to it: %d)' % (s, n, n_only))

# ---------------------------------------------------------------- K cores as prereq
P('\n=== K. live buildings requiring each core (PrereqInCity / PrereqOr) ===')
for core in ['BUILDING_SPACE_COLONY_CISLUNAR', 'BUILDING_SPACE_COLONY_LUNAR_BASE', 'BUILDING_SPACE_COLONY_MARTIAN', 'BUILDING_SPACE_COLONY_VENUS', 'BUILDING_SPACE_COLONY_TITAN_BASE', 'BUILDING_SPACE_COLONY_DEEP_SPACE']:
    n = [t for t, e in buildings.items() if bld_live(e) and (core in e.list('PrereqInCityBuildings') or core in e.list('PrereqOrBuildings'))]
    e = buildings[core]
    P('   %s: %d ; gold/research=%s yields=%s health=%s cost=%s autobuild=%s' % (core, len(n), ints(e, 'CommerceChanges'), ints(e, 'YieldChanges'), e.get('iHealth'), e.get('iCost'), e.get('bAutoBuild')))
P('other bAutoBuild live buildings with space categories:')
for t, e in buildings.items():
    if e.get('bAutoBuild') == '1' and bld_live(e) and any(x in SPACESET for x in cats(e)):
        P('   ', t, sc(e), e.get('PrereqTech'))

# ---------------------------------------------------------------- L features
P('\n=== L. space features & what needs them ===')
for f, e in features.items():
    if os.path.basename(e.defined_in).startswith('P2K'):
        P('  %s "%s" cats=%s noCity=%s noImp=%s' % (f, name_of(e), sc(e), e.get('bNoCity'), e.get('bNoImprovement')))
P('live space buildings with PrereqOrFeature:')
for t, e in buildings.items():
    fl = terr_list(e, 'PrereqOrFeature')
    if fl and bld_live(e) and any(x in SPACESET for x in cats(e)):
        P('   %s "%s" cats=%s feat=%s orTerr=%s' % (t, name_of(e), sc(e), fl, terr_list(e, 'PrereqOrTerrain')))
P('improvements valid ONLY via features (no terrain) among P2K:')
for i, e in improvements.items():
    if not os.path.basename(e.defined_in).startswith('P2K'):
        continue
    tv = terr_list(e, 'TerrainMakesValids')
    fv = terr_list(e, 'FeatureMakesValids')
    if fv:
        P('   %s "%s" terr=%s feat=%s reqFeature=%s tech=%s' % (i, name_of(e), [x.replace('TERRAIN_', '') for x in tv], fv, e.get('bRequiresFeature'), tech_info(e.get('PrereqTech')) if e.get('PrereqTech') else None))

# ---------------------------------------------------------------- M uranus/neptune buildings
P('\n=== M. live buildings whose PrereqOrTerrain is satisfied ONLY by terrains absent from the Sol map ===')
SOLMAP = set('TERRAIN_CISLUNAR_SPACE TERRAIN_INNER_SOLAR_SYSTEM TERRAIN_OUTER_SOLAR_SYSTEM TERRAIN_TRANSNEPTUNIAN_SPACE TERRAIN_ASTEROID_SURFACE TERRAIN_KUIPER_BELT_OBJECT TERRAIN_SUN TERRAIN_LUNAR_REGOLITH TERRAIN_LUNAR_MARE TERRAIN_LUNAR_HIGHLAND TERRAIN_LUNAR_RILLE TERRAIN_LUNAR_DOME TERRAIN_MARTIAN_BARREN TERRAIN_MARTIAN_PLAINS TERRAIN_MARTIAN_ROCKY TERRAIN_MARTIAN_DESERT TERRAIN_MARTIAN_DUNES TERRAIN_MARTIAN_PERMAFROST TERRAIN_MARTIAN_ICE TERRAIN_VENUS TERRAIN_VENUS_LOWLANDS TERRAIN_VENUS_HIGHLANDS TERRAIN_MERCURY TERRAIN_JUPITER TERRAIN_IO TERRAIN_EUROPA TERRAIN_GANYMEDE TERRAIN_CALLISTO TERRAIN_SATURN TERRAIN_TITAN TERRAIN_ENCELADUS'.split())
for t, e in buildings.items():
    ot = terr_list(e, 'PrereqOrTerrain')
    if ot and bld_live(e) and any(x in SPACESET for x in cats(e)):
        core_t = [x for x in ot if x in terrains and not os.path.basename(terrains[x].defined_in).startswith('P2K')]
        if not any(x in SOLMAP for x in ot) and not core_t:
            P('   %s "%s" cats=%s orTerr=%s%s' % (t, name_of(e), sc(e), [x.replace('TERRAIN_', '') for x in ot], '  <<LINKED IN GUIDE' if t in linked else ''))
P('linked buildings with PrereqOrTerrain (all):')
for t in linked:
    if t.startswith('BUILDING_'):
        e = buildings[t]
        ot = terr_list(e, 'PrereqOrTerrain')
        if ot:
            P('   %s cats=%s orTerr=%s' % (t.replace('BUILDING_', ''), sc(e), [x.replace('TERRAIN_', '') for x in ot]))

# ---------------------------------------------------------------- N science buildings
P('\n=== N. live space buildings: flat research (CommerceChanges[1]) distribution ===')
rs = []
for t, e in buildings.items():
    if bld_live(e) and cats(e) and all(x in SPACESET for x in cats(e)):
        cc = ints(e, 'CommerceChanges')
        if len(cc) > 1 and cc[1] > 0:
            rs.append((cc[1], t, name_of(e), sc(e), 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')))
rs.sort(reverse=True)
P('count with research>0: %d; >=1000: %d; 100..999: %d; <100: %d' % (len(rs), sum(1 for r in rs if r[0] >= 1000), sum(1 for r in rs if 100 <= r[0] < 1000), sum(1 for r in rs if r[0] < 100)))
for r in rs[:60]:
    P('   %6d %s "%s" %s %s' % r)

# ---------------------------------------------------------------- O compat of linked buildings
P('\n=== O. linked buildings: in-city prereq category compatibility & dead prereqs ===')


def possible_city_cats(e):
    c = set(cats(e))
    return c


def city_kinds():
    # kinds of city plot -> set of categories
    return {'EARTH': {'MAPCATEGORY_EARTH'}, 'CISLUNAR': {'MAPCATEGORY_CISLUNAR'}, 'LUNAR': {'MAPCATEGORY_LUNAR'}, 'MARTIAN': {'MAPCATEGORY_MARTIAN'}, 'VENUSIAN': {'MAPCATEGORY_VENUSIAN'}, 'TITANIC': {'MAPCATEGORY_TITANIC'},
            'OPEN_SPACE': {'MAPCATEGORY_SOLAR_SYSTEM'}, 'BODY(J+S)': {'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN'}}


def kinds_ok(e):
    c = set(cats(e))
    r = set()
    for k, s in city_kinds().items():
        if not c or (c & s):
            r.add(k)
    return r


memo = {}


def kinds_full(t, stack=()):
    """city kinds where building t and all its in-city prereqs can coexist (recursive, AND for inCity, OR for PrereqOr)."""
    if t in memo:
        return memo[t]
    if t in stack:
        return set(city_kinds())
    e = buildings.get(t)
    if e is None:
        return set()
    if not bld_live(e):
        memo[t] = set()
        return memo[t]
    r = kinds_ok(e)
    for x in e.list('PrereqInCityBuildings'):
        xe = buildings.get(x)
        r &= kinds_full(x, stack + (t,))
    ors = e.list('PrereqOrBuildings')
    if ors:
        u = set()
        for x in ors:
            u |= kinds_full(x, stack + (t,))
        r &= u
    memo[t] = r
    return r


for t in linked:
    if not t.startswith('BUILDING_'):
        continue
    e = buildings[t]
    k = kinds_full(t)
    own = kinds_ok(e)
    deadp = []
    el = e.el('PrereqAmountBuildings')
    if el is not None:
        for c in M.kids(el):
            x = M.kidtxt(c, 'BuildingType')
            if x not in buildings or not bld_live(buildings[x]) or not kinds_full(x):
                deadp.append(x)
    flag = ''
    if not k:
        flag = '  <<< NOT BUILDABLE IN ANY CITY KIND'
    elif k != own:
        flag = '  (narrowed by prereqs)'
    if flag or deadp:
        P('   %s own=%s effective=%s deadAmountPrereqs=%s%s' % (t.replace('BUILDING_', ''), sorted(own), sorted(k), deadp, flag))
P('(only anomalies listed)')

# ---------------------------------------------------------------- Q tech ladders enabled
P('\n=== Q. disabled techs referenced in Tech*Changes of linked entries ===')
for t in linked:
    e = lookup(t)
    if e is None:
        continue
    for tg in ('TechYieldChanges', 'TechCommerceChanges', 'TechHappinessChanges', 'TechHealthChanges', 'TechYieldModifiers', 'TechCommerceModifiers', 'TechSpecialistChanges'):
        for x in techs_in(e, tg):
            if not tech_enabled(x):
                P('   %s %s -> %s DISABLED' % (t, tg, x))
P('(end Q)')

# ---------------------------------------------------------------- R obsolete / replacement of linked buildings
P('\n=== R. linked buildings with ObsoleteTech / ReplacementBuildings / bNoLimit / special tags ===')
for t in linked:
    if not t.startswith('BUILDING_'):
        continue
    e = buildings[t]
    bits = []
    for tg in ('ObsoleteTech', 'ReplacementBuildings', 'bNoLimit', 'SpecialBuildingType', 'PrereqCultureLevel', 'iNumCitiesPrereq', 'iNumTeamsPrereq', 'iUnitLevelPrereq', 'PrereqOrCivics', 'PrereqAndCivics', 'MaxStartEra', 'bForceNoPrereqScaling', 'iConquestProb', 'bNeverCapture', 'iPrereqPopulation', 'iNumPopulationEmployed', 'ExtendsBuilding'):
        el = e.el(tg)
        if el is not None and flat(el) not in (None, '', '0', 'NONE'):
            bits.append('%s=%s' % (tg, flat(el)[:120]))
    cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
    P('   %-44s %s %s' % (t.replace('BUILDING_', ''), cls, ' '.join(bits)))
out.close()
print('ok')
