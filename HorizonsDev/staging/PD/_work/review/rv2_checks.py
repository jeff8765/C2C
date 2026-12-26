# -*- coding: utf-8 -*-
"""Checks 2: terrains, hurry stats, arrays, effects, chains, feasibility, improvements/builds, civics, features."""
import io, sys, os, re, collections
from rv_lib import *

out = io.open(os.path.join(HERE, 'o2_checks.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(u' '.join(str(x) for x in a) + u'\n')


SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
SPACESET = set(SPACE)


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


def is_space_bld(e):
    c = cats(e)
    return bool(c) and all(x in SPACESET for x in c)


# ---------------------------------------------------------------- A terrains
P('=== A. TERRAINS (P2K + all with space categories) ===')
for t, e in terrains.items():
    c = cats(e)
    if os.path.basename(e.defined_in).startswith('P2K') or any(x in SPACESET for x in c):
        P('%-34s "%s" cats=%s yields=%s found=%s foundCoast=%s imp=%s water=%s build=%s' % (t, name_of(e), sc(e), ints(e, 'Yields'), e.get('bFound'), e.get('bFoundCoast'), e.get('bImpassable'), e.get('bWater'), e.get('iBuildModifier')))
P('--- core terrains (cats):')
for t, e in terrains.items():
    if not os.path.basename(e.defined_in).startswith('P2K'):
        P('   %-30s cats=%s found=%s' % (t, sc(e), e.get('bFound')))

# ---------------------------------------------------------------- B hurry
P('\n=== B. HURRY MODIFIER among live space-only buildings ===')
cnt = collections.Counter()
nohurry = []
for t, e in buildings.items():
    if not is_space_bld(e) or not bld_live(e):
        continue
    if e.get('iCost') in (None, '-1', '0') and e.get('bAutoBuild') == '1':
        cnt['(autobuild/nocost)'] += 1
        continue
    if e.get('iCost') in (None, '-1'):
        cnt['(no cost: not constructible)'] += 1
        continue
    h = e.get('iHurryCostModifier') or '0'
    cnt[h] += 1
    if int(h) < 4900:
        nohurry.append('%s(%s cost %s h=%s)' % (t.replace('BUILDING_', ''), sc(e), e.get('iCost'), h))
P('distribution:', sorted(cnt.items(), key=lambda x: -x[1]))
P('space buildings with hurry modifier < 4900 (%d):' % len(nohurry))
for x in nohurry:
    P('   ', x)
P('--- space units (units whose MapCategoryTypes lack EARTH or that are settlers/workers):')
for t, e in units.items():
    c = cats(e)
    if not c:
        continue
    if e.get('bFound') == '1' or 'SETTLER' in t or e.get('DefaultUnitAI') == 'UNITAI_SETTLE':
        if any(x in SPACESET for x in c):
            pt = e.get('PrereqTech')
            P('   SETTLER %s "%s" cats=%s hurry=%s tech=%s and=%s or=%s bonus=%s found=%s' % (t, name_of(e), sc(e), e.get('iHurryCostModifier'), tech_info(pt) if pt else None, e.list('PrereqAndBuildings'), e.list('PrereqOrBuildings'), e.get('BonusType'), e.get('bFound')))
P('--- units requiring MARTIAN_FACTORY / VENUS_CARBONWORKS / worker units in space:')
for t, e in units.items():
    pre = e.list('PrereqAndBuildings') + e.list('PrereqOrBuildings')
    if 'BUILDING_MARTIAN_FACTORY' in pre or 'BUILDING_VENUS_CARBONWORKS' in pre or (e.get('DefaultUnitAI') == 'UNITAI_WORKER' and any(x in SPACESET for x in cats(e))):
        pt = e.get('PrereqTech')
        P('   %s "%s" ai=%s cats=%s tech=%s and=%s or=%s hurry=%s builds=%s' % (t, name_of(e), e.get('DefaultUnitAI'), sc(e), tech_info(pt) if pt else None, e.list('PrereqAndBuildings'), e.list('PrereqOrBuildings'), e.get('iHurryCostModifier'), [b.replace('BUILD_', '') for b in e.list('Builds')]))

# ---------------------------------------------------------------- C arrays, D effects
P('\n=== C/D. selected buildings full dump ===')
want = ['BUILDING_CISLUNAR_SOLAR_ARRAY', 'BUILDING_LUNAR_SOLAR_ARRAY', 'BUILDING_MARTIAN_SOLAR_ARRAY', 'BUILDING_VENUS_SOLAR_ARRAY', 'BUILDING_VENUS_ORBITAL_SOLAR_ARRAY', 'BUILDING_DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM',
        'BUILDING_DEEP_SPACE_SOLAR_ARRAY_OUTER_SOLAR_SYSTEM', 'BUILDING_DEEP_SPACE_SOLAR_ARRAY_TRANSNEPTUNIAN', 'BUILDING_OORT_CLOUD_SOLAR_ARRAY', 'BUILDING_LUNAR_SOLAR_PANELS',
        'BUILDING_EFFECT_CISLUNAR_ECONOMY', 'BUILDING_EFFECT_SOLAR_DYSON_SPHERE', 'BUILDING_EFFECT_SOLAR_ECONOMY', 'BUILDING_SOLAR_ECONOMY', 'BUILDING_DEEP_SPACE_ORBITAL_BASE', 'BUILDING_DEEP_SPACE_ECOSYSTEM', 'BUILDING_DEEP_SPACE_FACTORY',
        'BUILDING_VENUS_SURFACE_CITY', 'BUILDING_VENUS_SURFACE_FACTORY', 'BUILDING_FB4_AEROSTAT_ENVELOPE_WORKS', 'BUILDING_FB5_SUNWARD_RELAY_MAST', 'BUILDING_LUNAR_WATER_EXTRACTION_FACILITY', 'BUILDING_LUNAR_DROID_FACTORY',
        'BUILDING_CISLUNAR_DOCKING_BAY', 'BUILDING_EFFECT_LAUNCH_SITE', 'BUILDING_COMMERCIAL_SPACEPORT', 'BUILDING_MAGLEV_LAUNCHER', 'BUILDING_SOLAR_POWER_SATELLITE', 'BUILDING_ASTEROID_MINE', 'BUILDING_LUNAR_SPACE_PORT',
        'BUILDING_LUNAR_ASSEMBLY_PLANT', 'BUILDING_LUNAR_SILICON_PROCESSING_FACILITY', 'BUILDING_TITAN_SUPERCOMPUTER', 'BUILDING_TITAN_SF6_GENERATOR', 'BUILDING_TITAN_ECOSYSTEM', 'BUILDING_LUNAR_ARCOLOGY',
        'BUILDING_CISLUNAR_COOLING_SYSTEM', 'BUILDING_CISLUNAR_GOVERNANCE', 'BUILDING_CISLUNAR_BIOFACTORY', 'BUILDING_CISLUNAR_SATELLITE_FACTORY', 'BUILDING_CISLUNAR_SANITATION_SYSTEM', 'BUILDING_CISLUNAR_AGRICULTURAL_LAB']
for t in want:
    e = buildings.get(t)
    if e is None:
        P('MISSING', t)
        continue
    P('===== %s "%s" live=%s src=%s patched=%s tech=%s' % (t, name_of(e), bld_live(e), os.path.basename(e.defined_in), [os.path.basename(p) for p in e.patched_by], tech_info(e.get('PrereqTech')) if e.get('PrereqTech') else None))
    P(dump(e, skip=('Type', 'Description')))

P('\n--- all buildings with ONEILL / BISHOP / MCKENDREE in Type:')
for t, e in buildings.items():
    if re.search('ONEILL|BISHOP|MCKENDREE', t):
        P('   %s "%s" live=%s cats=%s tech=%s inCity=%s' % (t, name_of(e), bld_live(e), sc(e), e.get('PrereqTech'), e.list('PrereqInCityBuildings')))
P('--- all buildings with SOLAR_ARRAY / SOLAR_PANEL in Type:')
for t, e in buildings.items():
    if re.search('SOLAR_ARRAY|SOLAR_PANEL', t):
        P('   %s "%s" live=%s cats=%s tech=%s cls=%s inCity=%s orTerr=%s' % (t, name_of(e), bld_live(e), sc(e), e.get('PrereqTech'), 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG'), e.list('PrereqInCityBuildings'), terr_list(e, 'PrereqOrTerrain')))
P('--- buildings that list BUILDING_SWARM_COLLECTOR / RELAY as prereq, and buildings granting FreeBuilding = an array:')
for t, e in buildings.items():
    pre = e.list('PrereqInCityBuildings') + e.list('PrereqOrBuildings')
    if 'BUILDING_SWARM_COLLECTOR' in pre or 'BUILDING_SWARM_RELAY' in pre:
        P('   requires swarm:', t, bld_live(e))
    fb = e.get('FreeBuilding')
    if fb and re.search('SOLAR_ARRAY', fb):
        P('   grants free array:', t, '->', fb)
    fa = e.get('FreeAreaBuilding')
    if fa and re.search('SOLAR_ARRAY', fa):
        P('   grants free AREA array:', t, '->', fa)

# ---------------------------------------------------------------- E FB7 chains
P('\n=== E. FB7 buildings ===')
for t, e in buildings.items():
    if t.startswith('BUILDING_FB7_'):
        P('   %-46s "%s" cats=%s tech=%s ymod=%s y=%s power=%s inCity=%s notIn=%s orTerr=%s live=%s' % (t, name_of(e), sc(e), tech_info(e.get('PrereqTech')), ints(e, 'YieldModifiers'), ints(e, 'YieldChanges'), e.get('bPrereqPower'), [x.replace('BUILDING_', '') for x in e.list('PrereqInCityBuildings')], [x.replace('BUILDING_', '') for x in e.list('PrereqNotInCityBuildings')], terr_list(e, 'PrereqOrTerrain'), bld_live(e)))

# ---------------------------------------------------------------- bonus providers
prov = collections.defaultdict(list)
for t, e in buildings.items():
    el = e.el('ExtraFreeBonuses')
    if el is not None:
        for c in M.kids(el):
            b = M.kidtxt(c, 'FreeBonus')
            prov[b].append(t)
    b = e.get('FreeBonus')
    if b and b != 'NONE':
        prov[b].append(t)


def bonus_info(b):
    ps = prov.get(b, [])
    live = [p for p in ps if bld_live(buildings[p])]
    be = bonuses.get(b)
    nm = name_of(be) if be is not None else '??'
    return '%s "%s" providers(live %d/%d): %s' % (b, nm, len(live), len(ps), ', '.join('%s[%s%s]' % (p.replace('BUILDING_', ''), sc(buildings[p]), '' if bld_live(buildings[p]) else ' DEAD') for p in ps[:12]))


def cond_bonuses(e):
    el = e.el('ConstructCondition')
    r = []
    if el is None:
        return r
    for c in el.iter():
        if M.ln(c) == 'ID':
            r.append(M.txt(c))
    return r


# ---------------------------------------------------------------- F feasibility closure
P('\n=== F. requirement closure (recursive) ===')
seenF = set()


def closure(t, depth=0, why=''):
    ind = '   ' * depth
    e = buildings.get(t)
    if e is None:
        P(ind + '!! MISSING building %s (%s)' % (t, why))
        return
    tag = ''
    if t in seenF:
        P(ind + '%s (%s) ... see above' % (t.replace('BUILDING_', ''), why))
        return
    seenF.add(t)
    pt = e.get('PrereqTech')
    P(ind + '%s "%s" [%s] cats=%s tech=%s cost=%s %s%s%s (%s)' % (t.replace('BUILDING_', ''), name_of(e), 'LIVE' if bld_live(e) else 'DEAD', sc(e), tech_info(pt) if pt else None, e.get('iCost'), 'AUTOBUILD ' if e.get('bAutoBuild') == '1' else '',
                                                             'needsPower ' if e.get('bPrereqPower') == '1' else '', ('obsolete=' + e.get('ObsoleteTech')) if e.get('ObsoleteTech') else '', why))
    ot = terr_list(e, 'PrereqOrTerrain')
    if ot:
        P(ind + '   orTerrain: %s' % ot)
    for tg in ('PrereqOrFeature', 'PrereqAndTerrain', 'PrereqOrImprovement', 'PrereqOrBonuses', 'PrereqVicinityBonus', 'PrereqRawVicinityBonus', 'PrereqOrVicinityBonuses', 'PrereqOrRawVicinityBonuses', 'PrereqOrCivics', 'PrereqAndCivics', 'bRiver', 'bWater', 'bFreshWater', 'iMinAreaSize', 'PrereqCultureLevel', 'NotBuildingClassNeededs', 'PrereqNotInCityBuildings'):
        el = e.el(tg)
        if el is not None:
            s = flat(el)
            if s not in (None, '', '0', 'NONE'):
                P(ind + '   %s: %s' % (tg, s))
    b = e.get('Bonus')
    if b and b != 'NONE':
        P(ind + '   needs AND bonus: ' + bonus_info(b))
    ob = e.list('PrereqBonuses')
    if ob:
        for x in ob:
            P(ind + '   needs OR bonus: ' + bonus_info(x))
    for x in cond_bonuses(e):
        P(ind + '   needs COND: ' + (bonus_info(x) if x.startswith('BONUS_') else x))
    for x in e.list('PrereqInCityBuildings'):
        closure(x, depth + 1, 'inCity')
    for x in e.list('PrereqOrBuildings'):
        closure(x, depth + 1, 'OR')
    el = e.el('PrereqAmountBuildings')
    if el is not None:
        for c in M.kids(el):
            closure(M.kidtxt(c, 'BuildingType'), depth + 1, 'amount x%s' % M.kidtxt(c, 'iNumBuildingNeeded'))


for root in ['BUILDING_DYSON_SWARM_COORDINATOR', 'BUILDING_CISLUNAR_ECONOMY', 'BUILDING_SWARM_COLLECTOR', 'BUILDING_SWARM_RELAY']:
    P('--- closure of', root)
    closure(root)

# bonus sources for providers needed in ladder: second level (what do providers need)
P('\n--- key bonus providers detail:')
for b in ['BONUS_NANOTUBES', 'BONUS_SUPERINTELLIGENT_COMPUTERS', 'BONUS_DEEP_SPACE_NANOBOTS', 'BONUS_DEEP_SPACE_LIFEFORMS', 'BONUS_NANOMORPHIC_HABITATS', 'BONUS_ADVANCED_REPLICATORS', 'BONUS_ROCKET_FUEL', 'BONUS_ORGANIC_PHOTONIC_CELLS', 'BONUS_METAMATERIALS', 'BONUS_EXOSKELETONS', 'BONUS_MOON_ROCKS', 'BONUS_MARTIAN_ROCKS', 'BONUS_NOVUS_CHEMICALS', 'BONUS_GLASSWARE', 'BONUS_ANTIMATTER', 'BONUS_COMPUTRONIUM', 'BONUS_HELIUM_3']:
    P('   ' + bonus_info(b))
    be = bonuses.get(b)
    if be is not None:
        P('       bonus tags: ' + flat(be.el('TechReveal') if be.el('TechReveal') is not None else be.tags['Type']) + ' | class=%s | cats=%s | constAppearance=%s | placementOrder=%s' % (be.get('BonusClassType'), sc(be), be.get('iConstAppearance'), be.get('iPlacementOrder')))
P('\n--- closures of providers of ladder bonuses:')
for b in ['BONUS_NANOTUBES', 'BONUS_SUPERINTELLIGENT_COMPUTERS', 'BONUS_DEEP_SPACE_NANOBOTS', 'BONUS_DEEP_SPACE_LIFEFORMS', 'BONUS_NANOMORPHIC_HABITATS', 'BONUS_ADVANCED_REPLICATORS']:
    for p in prov.get(b, []):
        P('  provider of %s:' % b)
        closure(p, 2, 'provider')

out.close()
print('ok')
