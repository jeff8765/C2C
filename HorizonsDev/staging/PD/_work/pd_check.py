# -*- coding: utf-8 -*-
"""Horizons batch PD: re-verifies the guide against the LIVE mod XML (read-only on the mod).

    python pd_check.py

1. every [LINK=...] target exists, is of a kind the Civilopedia can jump to, and is live (enabled tech)
2. markup is balanced, text is ASCII, word counts are 150-350, titles sort in reading order after the existing C2C concepts
3. ~200 fact assertions: every number and requirement quoted in the pages and hints is re-read from the XML / map script
Exit code 1 if anything fails.
"""
import os, re, sys, collections
from pd_lib import *          # merged building model (rows, BYT, techs, m, T) - see pd_lib.py
import pd_build as PB

FAILS = []
NOTES = []
N_OK = [0]


def chk(cond, label):
    if cond:
        N_OK[0] += 1
    else:
        FAILS.append(label)


def eq(a, b, label):
    chk(a == b, '%s: got %r, expected %r' % (label, a, b))


# ------------------------------------------------------------------ extra loaders
P2K = os.path.join(M.MODULES, 'Pepper2000')


def load(files, tag):
    merged, log = M.load_infos([f for f in files if os.path.isfile(f)], tag)
    return merged


unit_files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
for d in m.leaves:
    unit_files += M.files_matching(d, '_CIV4UnitInfos.xml')
UNITS = load(unit_files, 'UnitInfo')
imp_files = M.files_matching(os.path.join(M.XML, 'Terrain'), 'CIV4ImprovementInfos.xml', recursive=False)
for d in m.leaves:
    imp_files += M.files_matching(d, '_CIV4ImprovementInfos.xml')
IMPS = load(imp_files, 'ImprovementInfo')
TERR = load([os.path.join(M.XML, 'Terrain', 'CIV4TerrainInfos.xml'), os.path.join(P2K, 'P2K_CIV4TerrainInfos.xml')], 'TerrainInfo')
CIVICS = load([os.path.join(M.XML, 'Civilizations', 'CIV4CivicInfos.xml')], 'CivicInfo')
VICT = load([os.path.join(M.XML, 'GameInfo', 'CIV4VictoryInfo.xml')], 'VictoryInfo')
WORLD = load([os.path.join(M.XML, 'GameInfo', 'CIV4WorldInfo.xml')], 'WorldInfo')
ROUTES = load([os.path.join(M.XML, 'Misc', 'CIV4RouteInfos.xml'), os.path.join(P2K, 'P2K_CIV4RouteInfos.xml')], 'RouteInfo')
NEWC = load([os.path.join(M.XML, 'BasicInfos', 'CIV4NewConceptInfos.xml')], 'NewConceptInfo')
DEFINES = {}
for fn in ('GlobalDefines.xml', 'A_New_Dawn_GlobalDefines.xml'):
    root = M.parse_xml(os.path.join(M.XML, fn))
    for d in M.descend(root, 'Define'):
        DEFINES[M.kidtxt(d, 'DefineName')] = M.kidtxt(d, 'iDefineIntVal')
# the map page describes the script that SHIPS: the one staged for installation if there is one, else the rebuilt script
# still in the map workshop, else the live file
SOL_CANDIDATES = [os.path.join(S, 'final', 'PrivateMaps', 'C2C_Sol.py'), os.path.join(S, 'mapfix', 'v2', 'C2C_Sol.py'),
                  os.path.join(M.MOD, 'PrivateMaps', 'C2C_Sol.py')]
SOL_PATH = [p for p in SOL_CANDIDATES if os.path.isfile(p)][0]
SOL_SCRIPT = open(SOL_PATH, encoding='utf-8', errors='replace').read()
PROJ = load([os.path.join(M.XML, 'GameInfo', 'CIV4ProjectInfo.xml')], 'ProjectInfo')
CULT = load([os.path.join(M.XML, 'GameInfo', 'CIV4CultureLevelInfo.xml')], 'CultureLevelInfo')
MISS = load([os.path.join(P2K, 'P2K_CIV4MissionInfos.xml')], 'MissionInfo')
FEAT = load([os.path.join(M.XML, 'Terrain', 'CIV4FeatureInfos.xml'), os.path.join(P2K, 'P2K_CIV4FeatureInfos.xml')], 'FeatureInfo')


def bld(t):
    r = BYT.get('BUILDING_' + t)
    chk(r is not None and r['live'], 'building %s exists and is live' % t)
    return r['e'] if r else None


def lst(e, tag, child=None):
    return e.list(tag, child) if e is not None else []


def amount(e):
    el = e.el('PrereqAmountBuildings')
    out = {}
    if el is not None:
        for c in M.kids(el):
            out[M.kidtxt(c, 'BuildingType')] = int(M.kidtxt(c, 'iNumBuildingNeeded'))
    return out


def terr_gate(e, tag='PrereqOrTerrain'):
    el = e.el(tag)
    return [M.kidtxt(c, 'TerrainType') for c in M.kids(el)] if el is not None else []


def free_bonuses(e):
    el = e.el('ExtraFreeBonuses')
    return [M.kidtxt(c, 'FreeBonus') for c in M.kids(el)] if el is not None else []


def cats(e):
    return [c.replace('MAPCATEGORY_', '') for c in lst(e, 'MapCategoryTypes')]


def cls_of(e):
    return 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')


def ladder(e, tag, val):
    el = e.el(tag)
    out = collections.OrderedDict()
    if el is not None:
        for c in M.kids(el):
            out[M.kidtxt(c, 'PrereqTech')] = int(M.kidtxt(c, val))
    return out


def food_ladder(e):
    return dict((t, v) for (t, x, v) in techlad(e).get(0, []))


def imp_ladder(e):
    el = e.el('TechYieldChanges')
    out = collections.OrderedDict()
    if el is not None:
        for c in M.kids(el):
            ys = M.kid(c, 'TechYields')
            v = [int(M.txt(k) or 0) for k in M.kids(ys)] if ys is not None else []
            out[M.kidtxt(c, 'PrereqTech')] = (v + [0, 0, 0])[:3]
    return out


def imp_terrains(e):
    el = e.el('TerrainMakesValids')
    return [M.kidtxt(c, 'TerrainType') for c in M.kids(el)] if el is not None else []


def era(t):
    return techs[t]['era'].replace('C2C_ERA_', '')


# ================================================================== 1. links, markup, layout
kinds_seen = collections.Counter()
link_report = []
own_concepts = set('CONCEPT_HZ_' + n for n, _, _ in PB.PAGES)
for name, title, body in PB.PAGES:
    for mm in re.finditer(r'\[LINK=([A-Za-z0-9_]+)\](.*?)\[\\LINK\]', body):
        tgt, txt_ = mm.group(1), mm.group(2)
        pre = tgt.split('_')[0]
        kinds_seen[pre] += 1
        en = None
        if pre == 'BUILDING':
            r = BYT.get(tgt)
            chk(r is not None, '%s: link target %s exists' % (name, tgt))
            if r is not None:
                chk(r['live'], '%s: building %s is live' % (name, tgt))
                chk(r['e'].get('iCost') not in (None, '', '0', '-1') or r['e'].get('bAutoBuild') == '1',
                    '%s: building %s is buildable or auto-built' % (name, tgt))
                en = eng(r['e'].get('Description'))
        elif pre == 'TECH':
            chk(tgt in techs and techs[tgt]['enabled'], '%s: tech %s exists and is enabled' % (name, tgt))
            en = techs.get(tgt, {}).get('en')
        elif pre == 'UNIT':
            e = UNITS.get(tgt)
            chk(e is not None, '%s: unit %s exists' % (name, tgt))
            if e is not None:
                pt = e.get('PrereqTech')
                chk(pt is None or techs[pt]['enabled'], '%s: unit %s is live' % (name, tgt))
                en = eng(e.get('Description'))
        elif pre == 'IMPROVEMENT':
            e = IMPS.get(tgt)
            chk(e is not None, '%s: improvement %s exists' % (name, tgt))
            if e is not None:
                pt = e.get('PrereqTech')
                chk(pt in (None, '', 'NONE') or techs[pt]['enabled'], '%s: improvement %s is live' % (name, tgt))
                en = eng(e.get('Description'))
        elif pre == 'CIVIC':
            e = CIVICS.get(tgt)
            chk(e is not None, '%s: civic %s exists' % (name, tgt))
            if e is not None:
                pt = e.get('TechPrereq')
                chk(pt in techs and techs[pt]['enabled'], '%s: civic %s has an enabled tech' % (name, tgt))
                en = eng(e.get('Description'))
        elif pre == 'CONCEPT':
            chk(tgt in own_concepts or tgt in NEWC, '%s: concept %s exists' % (name, tgt))
            en = dict(('CONCEPT_HZ_' + n, t) for n, t, _ in PB.PAGES).get(tgt)
        else:
            chk(False, '%s: link prefix %s is not one the pedia link handler is known to accept (%s)' % (name, pre, tgt))
        link_report.append((name, tgt, txt_, en))
    # markup balance
    for a, b in (('[BOLD]', '[\\BOLD]'), ('[LINK=', '[\\LINK]'), ('[COLOR_HIGHLIGHT_TEXT]', '[COLOR_REVERT]')):
        eq(body.count(a), body.count(b), '%s: balanced %s' % (name, a))
    chk(not re.search(r'\[BOLD\][^\[]*\[BOLD\]', body), '%s: no nested BOLD' % name)
    for tok in re.findall(r'\[[^\]]*\]', body):
        chk(re.match(r'\[(ICON_(FOOD|PRODUCTION|RESEARCH|GOLD|CULTURE|HAPPY|HEALTHY|UNHEALTHY|BULLET)|COLOR_HIGHLIGHT_TEXT|COLOR_REVERT|NEWLINE|'
                     r'PARAGRAPH:[12]|BOLD|\\BOLD|LINK=[A-Z0-9_]+|\\LINK)\]$', tok), '%s: markup token %s is on the approved list' % (name, tok))
    words = len(re.sub(r'\[[^\]]*\]', ' ', body).split())
    chk(150 <= words <= 350, '%s: %d words (150-350)' % (name, words))
    chk('STRATEGY' not in name and 'SHORTCUTS' not in name, '%s: Type avoids STRATEGY/SHORTCUTS' % name)
    chk('CONCEPT_HZ_' + name not in NEWC, '%s: Type is new' % name)
    for s in (title, body):
        chk(all(ord(ch) < 128 for ch in s) and not any(ch in s for ch in '%<>&'), '%s: ASCII, no percent/angle/ampersand' % name)
    chk('  ' not in body, '%s: no double spaces' % name)

# titles: reading order == code-point sort order, and all after the existing C2C-tab titles
titles = [t for _, t, _ in PB.PAGES]
eq(sorted(titles), titles, 'page titles sort in reading order')
exist_titles = [M.english(m, e.get('Description')) or '' for t, e in NEWC.items() if 'STRATEGY' not in t and 'SHORTCUTS' not in t]
chk(all(x < titles[0] for x in exist_titles), 'all existing C2C concept titles sort before "%s"' % titles[0])
chk(all(re.match(r'Sol \d\d - ', t) for t in titles), 'titles are "Sol NN - ..."')
for i, h in enumerate(PB.HINTS):
    chk(all(ord(ch) < 128 for ch in h) and not any(ch in h for ch in '%<>&[]'), 'hint %d plain ASCII' % (i + 1))
    chk(60 <= len(h) <= 200, 'hint %d length %d' % (i + 1, len(h)))
    chk(h.endswith('.') and h.count('. ') == 0, 'hint %d is one sentence' % (i + 1))
eq(len(set(PB.HINTS)), 30, '30 distinct hints')

# ================================================================== 2. facts
# ---- eras / tech tree
for e_ in ('COSMIC', 'TRANSCENDENT', 'FUTURE'):
    eq(sum(1 for t, d in techs.items() if d['era'] == 'C2C_ERA_' + e_ and d['enabled']), 0, 'no enabled tech in era %s' % e_)
eq(M.english(m, 'TXT_KEY_ERA_GALACTIC'), 'Stellar', 'era name Stellar')
eq(M.english(m, 'TXT_KEY_ERA_NANOTECH'), 'Nanotech', 'era name Nanotech')
eq(M.english(m, 'TXT_KEY_ERA_TRANSHUMAN'), 'Transhuman', 'era name Transhuman')
for t, er in (('ADVANCED_ENVIRONMENTAL_SYSTEMS', 'NANOTECH'), ('LUNAR_COLONIZATION', 'NANOTECH'), ('PLANETARY_COLONIZATION', 'NANOTECH'),
              ('VERTICAL_FARMING', 'NANOTECH'), ('ACCELERATED_GERMINATION', 'NANOTECH'), ('DEEP_SPACE_COLONIES', 'TRANSHUMAN'),
              ('ABYSS_COLONIZATION', 'TRANSHUMAN'), ('ORBITAL_MEGASTRUCTURES', 'TRANSHUMAN'), ('ARTIFICIAL_PHOTOSYNTHESIS', 'TRANSHUMAN'),
              ('EXTRATERRESTRIAL_AGRICULTURE', 'TRANSHUMAN'), ('SOLAR_ORDNANCE', 'TRANSHUMAN'), ('COLONY_ARCOLOGY', 'GALACTIC'),
              ('ECOSYNTHESIS', 'GALACTIC'), ('STAR_LIFTING', 'GALACTIC'), ('STELLAR_ENGINE', 'GALACTIC'), ('KARDASHEV_ASCENSION', 'GALACTIC'),
              ('PLANET_ENGINEERING', 'GALACTIC'), ('ASTROENGINEERING', 'GALACTIC'), ('STELLAR_COMPUTING', 'GALACTIC')):
    eq(era('TECH_' + t), er, 'era of TECH_' + t)
K = techs['TECH_KARDASHEV_ASCENSION']
eq(K['cost'], '6000000', 'Kardashev base cost')
chk(K['enabled'] and K['x'] == max(d['x'] for d in techs.values() if d['enabled']), 'Kardashev is the last enabled tech column')
others = [int(d['cost']) for t, d in techs.items() if d['enabled'] and d['era'] == 'C2C_ERA_GALACTIC' and t != 'TECH_KARDASHEV_ASCENSION']
chk(6000000 > 30 * max(others), 'Kardashev costs more than 30x the dearest other Stellar tech (%d)' % max(others))
troot = M.parse_xml(os.path.join(M.XML, 'Technologies', 'CIV4TechInfos.xml'))
for e_ in M.descend(troot, 'TechInfo'):
    if M.kidtxt(e_, 'Type') == 'TECH_KARDASHEV_ASCENSION':
        eq(M.kidtxt(e_, 'bTrade'), '0', 'Kardashev cannot be traded')

# ---- victory
chk('VICTORY_DYSON_SWARM' in VICT, 'VICTORY_DYSON_SWARM exists')
eq(VICT['VICTORY_TOTAL'].get('bTotalVictory'), '1', 'VICTORY_TOTAL is the Mastery (total) victory')
eq(M.english(m, 'TXT_KEY_VICTORY_TOTAL'), 'Mastery', 'Mastery name')
co = bld('DYSON_SWARM_COORDINATOR')
eq(co.get('PrereqTech'), 'TECH_KARDASHEV_ASCENSION', 'Coordinator tech')
eq(co.get('iCost'), '160000', 'Coordinator cost')
eq(co.get('iHurryCostModifier'), '10000', 'Coordinator hurry modifier')
eq(co.get('iPrereqPopulation'), '100', 'Coordinator population')
eq(co.get('iMaxGlobalInstances'), '1', 'Coordinator unique')
eq(co.get('VictoryPrereq'), 'VICTORY_DYSON_SWARM', 'Coordinator VictoryPrereq')
eq(re.sub(r'\s+', '', etree.tostring(co.el('VictoryThresholds'), encoding='unicode')).count('VICTORY_DYSON_SWARM</VictoryType><iThreshold>1<'), 1, 'Coordinator victory threshold 1')
eq(lst(co, 'PrereqInCityBuildings'), ['BUILDING_SOLAR_DYSON_SPHERE'], 'Coordinator in-city prereq')
eq(amount(co), {'BUILDING_SOLAR_MATRIOSHKA_BRAIN': 1, 'BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER': 5}, 'Coordinator empire prereqs')
eq(cats(co), ['SOLAR_SYSTEM'], 'Coordinator category')


def scaled(n, mod):
    return n * (100 + mod) // 100 if mod > 0 else (n * 100 // (100 - mod) if mod < 0 else n)


mods = dict((t.replace('WORLDSIZE_', ''), int(e.get('iBuildingPrereqModifier') or 0)) for t, e in WORLD.items())
unpatched = [max(1, scaled(5, mods[w])) for w in ('DUEL', 'TINY', 'SMALL', 'STANDARD', 'LARGE', 'HUGE', 'GIANT', 'GIGANTIC')]
_integ = os.path.join(S, 'tools', 'integrate.py')
_integ_src = open(_integ, encoding='utf-8').read() if os.path.isfile(_integ) else ''
for bt in ('BUILDING_DYSON_SWARM_COORDINATOR', 'BUILDING_SOLAR_DYSON_SPHERE'):
    done = BYT[bt]['e'].get('bForceNoPrereqScaling') == '1'
    planned = ("('%s'," % bt) in _integ_src and '<bForceNoPrereqScaling>1</bForceNoPrereqScaling>' in _integ_src
    chk(done or planned, '%s: cylinder count is the same at every world size (installed: %s; planned by tools/integrate.py: %s)' % (bt, done, planned))
    NOTES.append('%s bForceNoPrereqScaling in the live XML: %s; applied by the Horizons installer: %s. Without it the Coordinator would need %s cylinders (Duel..Gigantic).'
                 % (bt, done, planned, unpatched))
ce = bld('CISLUNAR_ECONOMY')
eq(cls_of(ce), 'NW', 'Cislunar Economy is a National Wonder')
eq(cats(ce), ['EARTH'], 'Cislunar Economy is built on Earth')
eq(ce.get('FreeBuilding'), 'BUILDING_EFFECT_CISLUNAR_ECONOMY', 'Cislunar Economy free building')
chk(amount(ce).get('BUILDING_SPACE_COLONY_CISLUNAR', 0) >= 2 and amount(ce).get('BUILDING_SPACE_COLONY_LUNAR_BASE', 0) >= 2, 'Cislunar Economy needs several cislunar and lunar cores')
on = bld('DEEP_SPACE_ONEILL_CYLINDER')
eq(on.get('PrereqTech'), 'TECH_ORBITAL_MEGASTRUCTURES', "O'Neill tech")
chk(set(lst(on, 'PrereqInCityBuildings')) == set(['BUILDING_EFFECT_CISLUNAR_ECONOMY', 'BUILDING_SPACE_COLONY_DEEP_SPACE']), "O'Neill in-city prereqs")
br = bld('DEEP_SPACE_BISHOP_RING')
eq(br.get('PrereqTech'), 'TECH_COLONY_ARCOLOGY', 'Bishop Ring tech')
eq(lst(br, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_ONEILL_CYLINDER'], 'Bishop Ring in-city prereq')
eq(br.get('Bonus'), 'BONUS_NANOTUBES', 'Bishop Ring needs Nanotubes')
chk(br.el('ConstructCondition') is not None, 'Bishop Ring needs further manufactured resources')
mk = bld('DEEP_SPACE_MCKENDREE_CYLINDER')
eq(mk.get('PrereqTech'), 'TECH_PLANET_ENGINEERING', 'McKendree tech')
eq(lst(mk, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_BISHOP_RING'], 'McKendree in-city prereq')
chk(mk.get('Bonus') is not None, 'McKendree needs a manufactured resource')
ds = bld('SOLAR_DYSON_SPHERE')
eq(ds.get('PrereqTech'), 'TECH_ASTROENGINEERING', 'Dyson Sphere tech')
eq(cls_of(ds), 'WW', 'Dyson Sphere is a World Wonder')
eq(lst(ds, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_BISHOP_RING'], 'Dyson Sphere in-city prereq')
eq(amount(ds), {'BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER': 3}, 'Dyson Sphere needs three McKendree')
eq(nums(ds, 'CommerceChanges'), [1000, 25000], 'Dyson Sphere gold / research')
eq(ds.get('iConquestProb'), '100', 'Dyson Sphere survives conquest')
eq(ds.get('FreeBuilding'), 'BUILDING_EFFECT_SOLAR_DYSON_SPHERE', 'Dyson Sphere free building')
ef = BYT['BUILDING_EFFECT_SOLAR_DYSON_SPHERE']['e']
eq(nums(ef, 'YieldChanges'), [0, 100], 'Effect - Solar Dyson Sphere gives 100 production')
chk('EARTH' in cats(ef) and 'SOLAR_SYSTEM' in cats(ef) and 'CISLUNAR' in cats(ef), 'the effect exists on Earth and in space')
mb = bld('SOLAR_MATRIOSHKA_BRAIN')
eq(mb.get('PrereqTech'), 'TECH_STELLAR_COMPUTING', 'Matrioshka tech')
eq(cls_of(mb), 'WW', 'Matrioshka is a World Wonder')
eq(lst(mb, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER'], 'Matrioshka in-city prereq')
eq(amount(mb), {'BUILDING_SOLAR_DYSON_SPHERE': 1}, 'Matrioshka needs the Dyson Sphere')
eq(nums(mb, 'CommerceChanges')[:2], [0, 50000], 'Matrioshka research')
eq(mb.get('iFreeTechs'), '1', 'Matrioshka free tech')
for t in ('DEEP_SPACE_ONEILL_CYLINDER', 'DEEP_SPACE_BISHOP_RING', 'DEEP_SPACE_MCKENDREE_CYLINDER', 'SOLAR_DYSON_SPHERE', 'SOLAR_MATRIOSHKA_BRAIN'):
    eq(cats(BYT['BUILDING_' + t]['e']), ['SOLAR_SYSTEM'], '%s is Solar System only' % t)

# ---- terrain
SCRIPT_TERR = sorted(t for t in set(re.findall(r'"(TERRAIN_[A-Z_]+)"', SOL_SCRIPT))
                     if t in TERR and os.path.basename(TERR[t].defined_in) == 'P2K_CIV4TerrainInfos.xml')
chk(len(SCRIPT_TERR) >= 30, 'map script names its space terrains (%d)' % len(SCRIPT_TERR))
for t in SCRIPT_TERR:
    e_ = TERR.get(t)
    chk(e_ is not None, 'terrain %s exists' % t)
    if e_ is not None:
        ys = [int(M.txt(c) or 0) for c in M.kids(e_.el('Yields'))]
        chk(ys[0] == 0 and ys[1] == 0, '%s yields no food and no production (%s)' % (t, ys))
JS = ['MERCURY', 'ASTEROID_SURFACE', 'JUPITER', 'IO', 'EUROPA', 'GANYMEDE', 'CALLISTO', 'SATURN', 'ENCELADUS', 'KUIPER_BELT_OBJECT', 'URANUS', 'NEPTUNE', 'UMBRIEL', 'TRITON']
for t in JS:
    eq(sorted(c.replace('MAPCATEGORY_', '') for c in TERR['TERRAIN_' + t].list('MapCategoryTypes')), ['JOVIAN', 'SOLAR_SYSTEM'], 'categories of TERRAIN_' + t)
for t in ('INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM', 'TRANSNEPTUNIAN_SPACE'):
    eq(TERR['TERRAIN_' + t].list('MapCategoryTypes'), ['MAPCATEGORY_SOLAR_SYSTEM'], 'open space is Solar System only: ' + t)
eq(TERR['TERRAIN_TITAN'].list('MapCategoryTypes'), ['MAPCATEGORY_TITANIC'], 'Titan is Titanic only')
eq(TERR['TERRAIN_CISLUNAR_SPACE'].list('MapCategoryTypes'), ['MAPCATEGORY_CISLUNAR'], 'cislunar space category')
for t, f in (('MARTIAN_BARREN', '1'), ('MARTIAN_PLAINS', '1'), ('MARTIAN_ROCKY', '1'), ('MARTIAN_PERMAFROST', '1'), ('MARTIAN_ICE', None), ('MARTIAN_DESERT', None), ('MARTIAN_DUNES', None)):
    eq(TERR['TERRAIN_' + t].get('bFound'), f, 'bFound of TERRAIN_' + t)
eq(TERR['TERRAIN_SUN'].get('bImpassable'), '1', 'the Sun is impassable')
for c in ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'TITANIC', 'SOLAR_SYSTEM'):
    chk(M.english(m, 'TXT_KEY_MAPCATEGORY_' + c) is not None, 'map category text ' + c)
eq(M.english(m, 'TXT_KEY_MAPCATEGORY_TITANIC'), 'Titanic Plot', 'plot kind name Titanic')

# ---- settlers / workers
S_ = UNITS
eq(S_['UNIT_CISLUNARSETTLER'].get('PrereqTech'), 'TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', 'Cislunar Settler tech')
eq(set(S_['UNIT_CISLUNARSETTLER'].list('PrereqOrBuildings')), set(['BUILDING_CISLUNAR_FACTORY', 'BUILDING_SPACE_STATION']), 'Cislunar Settler buildings')
chk(S_['UNIT_CISLUNARSETTLER'].get('BonusType') in (None, 'NONE'), 'Cislunar Settler needs no bonus')
for u, tch in (('UNIT_LUNARSETTLER', 'TECH_LUNAR_COLONIZATION'), ('UNIT_PLANETARYSETTLER', 'TECH_PLANETARY_COLONIZATION')):
    eq(S_[u].get('PrereqTech'), tch, u + ' tech')
    eq(set(S_[u].list('PrereqOrBuildings')), set(['BUILDING_CISLUNAR_FACTORY', 'BUILDING_SPACE_STATION']), u + ' buildings')
    eq(S_[u].get('BonusType'), 'BONUS_ROCKET_FUEL', u + ' needs Rocket Fuel')
ose = S_['UNIT_ONEILLSETTLER']
eq(ose.get('PrereqTech'), 'TECH_DEEP_SPACE_COLONIES', 'Deep Space Settler tech')
eq(set(ose.list('PrereqOrBuildings')), set(['BUILDING_CISLUNAR_SPACEPORT', 'BUILDING_DEEP_SPACE_DOCKING_BAY']), 'Deep Space Settler buildings')
raw = re.sub(r'\s+', '', etree.tostring(ose.el('TerrainPassableTechs'), encoding='unicode'))
chk('TERRAIN_TITAN</TerrainType><PassableTech>TECH_ABYSS_COLONIZATION' in raw or ('TERRAIN_TITAN' in raw and 'TECH_ABYSS_COLONIZATION' in raw), 'Titan passable with Abyss Colonization')
chk('TERRAIN_TRANSNEPTUNIAN_SPACE' in raw and 'TECH_SOLAR_ORDNANCE' in raw, 'transneptunian space passable with Solar Ordnance')
chk(set(['TERRAIN_TITAN', 'TERRAIN_TRANSNEPTUNIAN_SPACE']) <= set(c for c in re.findall(r'TERRAIN_[A-Z_]+', etree.tostring(ose.el('TerrainImpassableTypes'), encoding='unicode'))), 'Deep Space Settler impassables')
chk('canFound' in etree.tostring(ose.el('Actions'), encoding='unicode') and 'valid_terrain' not in etree.tostring(ose.el('Actions'), encoding='unicode'), 'Deep Space Settler founds wherever canFound allows')
for u in ('UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_ONEILLSETTLER'):
    chk('Build a city on this plot.' in etree.tostring(S_[u].el('Actions'), encoding='unicode'), u + ' founds through the action button')
    eq(S_[u].get('iHurryCostModifier'), '10000', u + ' hurry modifier')
eq(S_['UNIT_MARSSETTLER'].list('PrereqAndBuildings'), ['BUILDING_MARTIAN_FACTORY'], 'Martian Settler building')
eq(S_['UNIT_VENUS_SETTLER'].list('PrereqAndBuildings'), ['BUILDING_VENUS_CARBONWORKS'], 'Venus Settler building')
eq(S_['UNIT_MARTIAN_WORKER'].list('PrereqAndBuildings'), ['BUILDING_MARTIAN_FACTORY'], 'Martian Worker building')
eq(S_['UNIT_VENUS_WORKER'].list('PrereqAndBuildings'), ['BUILDING_VENUS_CARBONWORKS'], 'Venus Worker building')
for u in ('UNIT_MARSSETTLER', 'UNIT_VENUS_SETTLER'):
    eq(S_[u].get('iHurryCostModifier'), '10000', u + ' hurry modifier')
eq(cats(BYT['BUILDING_SPACE_STATION']['e']), ['EARTH'], 'Space Station is an Earth building')
eq(cats(BYT['BUILDING_CISLUNAR_FACTORY']['e']), ['CISLUNAR'], 'Cislunar Factory is a cislunar building')
eq(cats(BYT['BUILDING_CISLUNAR_SPACEPORT']['e']), ['CISLUNAR'], 'Cislunar Spaceport is a cislunar building')
eq(S_['UNIT_CONSTRUCTION_SHIP'].list('PrereqAndBuildings'), ['BUILDING_SPACE_COLONY_CISLUNAR'], 'Construction Ship is trained in a cislunar city')
cb = S_['UNIT_CONSTRUCTION_SHIP'].list('Builds')
chk(set(['BUILD_COLONY_MANUFACTORY', 'BUILD_COLONY_SOLAR_ARRAY', 'BUILD_COLONY_HYDROPONICS', 'BUILD_MARTIAN_MINE']) <= set(cb), 'Construction Ship builds')
chk('BUILD_LUNAR_MINE' in S_['UNIT_LUNAR_WORKER'].list('Builds') and 'BUILD_MARTIAN_MINE' in S_['UNIT_MARTIAN_WORKER'].list('Builds'), 'local workers build the mines')
for u in ('UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER'):
    chk(set(['BUILD_SPACE_SOLAR_ARRAY', 'BUILD_SOLAR_CONCENTRATOR', 'BUILD_ARCOLOGY_MOON', 'BUILD_MERCURY_SOLAR_ARRAY', 'BUILD_JOVIAN_SCOOP', 'BUILD_JOVIAN_FLOATING_CITY',
                 'BUILD_JOVIAN_LUNAR_BASE', 'BUILD_PARATERRAFORMED_ASTEROID', 'BUILD_SUN_SCOOP']) <= set(S_[u].list('Builds')), u + ' builds')
    eq(S_[u].get('bCanMoveImpassable'), '1', u + ' can enter impassable terrain (the Sun)')
others_sun = [u for u, e_ in UNITS.items() if 'BUILD_SUN_SCOOP' in e_.list('Builds') and u not in ('UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER')]
NOTES.append('other units with BUILD_SUN_SCOOP: %s' % others_sun)

# ---- colony cores
CORES = collections.OrderedDict([('CISLUNAR', ('TECH_ADVANCED_ENVIRONMENTAL_SYSTEMS', 'CISLUNAR')), ('LUNAR_BASE', ('TECH_LUNAR_COLONIZATION', 'LUNAR')),
                                 ('MARTIAN', ('TECH_PLANETARY_COLONIZATION', 'MARTIAN')), ('VENUS', ('TECH_PLANETARY_COLONIZATION', 'VENUSIAN')),
                                 ('TITAN_BASE', ('TECH_ABYSS_COLONIZATION', 'TITANIC')), ('DEEP_SPACE', ('TECH_DEEP_SPACE_COLONIES', 'SOLAR_SYSTEM'))])
STELLAR = {'TECH_COLONY_ARCOLOGY': 375, 'TECH_ECOSYNTHESIS': 625, 'TECH_STAR_LIFTING': 1500, 'TECH_STELLAR_ENGINE': 3000, 'TECH_KARDASHEV_ASCENSION': 7500}
for c, (tch, cat) in CORES.items():
    e_ = bld('SPACE_COLONY_' + c)
    eq(e_.get('bAutoBuild'), '1', 'core %s is auto-built' % c)
    eq(e_.get('PrereqTech'), tch, 'core %s tech' % c)
    eq(cats(e_), [cat], 'core %s category' % c)
    fl = food_ladder(e_)
    for t, v in STELLAR.items():
        eq(fl.get(t), v, 'core %s food at %s' % (c, t))
    tot = sum(fl.values())
    chk(15700 <= tot <= 15850, 'core %s food ladder total about 15,800 (%s)' % (c, tot))
    st = sum(v for t, v in fl.items() if era(t) == 'GALACTIC')
    eq(st, 13000, 'core %s Stellar food' % c)
    chk(st / tot > 0.8, 'core %s: more than four fifths of the food is Stellar' % c)
    nano = sum(v for t, v in fl.items() if era(t) == 'NANOTECH')
    trans = sum(v for t, v in fl.items() if era(t) == 'TRANSHUMAN')
    ntr = sum(1 for t in fl if era(t) == 'TRANSHUMAN')
    if c in ('LUNAR_BASE', 'MARTIAN', 'VENUS'):
        eq(nano, 600, 'core %s Nanotech food' % c)
        eq((fl.get('TECH_VERTICAL_FARMING'), fl.get('TECH_ACCELERATED_GERMINATION')), (250, 350), 'core %s Nanotech rungs' % c)
    elif c == 'CISLUNAR':
        eq(nano, 609, 'cislunar core Nanotech food (600 + 9 at Augmented Consumables)')
    else:
        eq(nano, 0, 'core %s has no Nanotech food' % c)
    chk(2170 <= trans <= 2800 and ntr in (4, 5), 'core %s Transhuman food %s from %d techs' % (c, trans, ntr))
    hp = ladder(e_, 'TechHappinessChanges', 'iHappiness')
    hl = ladder(e_, 'TechHealthChanges', 'iHealth')
    eq((sum(hp.values()), sum(hl.values())), (315, 360), 'core %s happiness / health ladder totals' % c)
    chk(set(STELLAR) <= set(hp) and set(STELLAR) <= set(hl), 'core %s: the Stellar food techs also raise happiness and health' % c)
    ntech = len(set(fl) | set(hp) | set(hl))
    chk(10 <= ntech <= 14, 'core %s grows at about a dozen techs (%d)' % (c, ntech))
    if c in ('CISLUNAR', 'MARTIAN', 'VENUS', 'DEEP_SPACE', 'TITAN_BASE'):
        chk(nums(e_, 'YieldChanges')[1] >= 150, 'core %s gives base production' % c)
gold = dict((c, (nums(BYT['BUILDING_SPACE_COLONY_' + c]['e'], 'CommerceChanges') + [0])[0]) for c in CORES)
eq(gold['LUNAR_BASE'], -1000, 'Lunar Base gold')
chk(all(gold[c] > -100 for c in CORES if c != 'LUNAR_BASE') and all(gold[c] <= 0 for c in CORES), 'other cores cost far less gold (%s)' % gold)
eq(DEFINES.get('TREAT_NEGATIVE_GOLD_AS_MAINTENANCE'), '1', 'negative building gold counts as maintenance')
eq(BYT['BUILDING_SPACE_COLONY_MARTIAN']['e'].get('iHealth'), '-30', 'Martian core health')
eq(BYT['BUILDING_SPACE_COLONY_TITAN_BASE']['e'].get('bPower'), '1', 'Titan core provides power')
lb = BYT['BUILDING_SPACE_COLONY_LUNAR_BASE']['e']
eq(free_bonuses(lb), ['BONUS_MOON_ROCKS'], 'Lunar Base free bonus')
chk('SPECIALIST_SCIENTIST' in etree.tostring(lb.el('SpecialistCounts'), encoding='unicode'), 'Lunar Base scientist slot')
eq(M.english(m, 'TXT_KEY_BONUS_MOON_ROCKS'), 'Moon Rocks', 'bonus name')
need_core = sum(1 for r in rows if r['live'] and any(x.startswith('BUILDING_SPACE_COLONY_') for x in lst(r['e'], 'PrereqInCityBuildings')))
chk(need_core >= 40, 'many space buildings require a colony core (%d)' % need_core)
earth_only = sum(1 for r in rows if r['live'] and r['cats'] == ['MAPCATEGORY_EARTH'])
earth_any = sum(1 for r in rows if r['live'] and (not r['cats'] or 'MAPCATEGORY_EARTH' in r['cats']))
chk(earth_only / earth_any > 0.99, 'almost every Earth building is Earth-only (%d of %d)' % (earth_only, earth_any))

# ---- food
eq((DEFINES.get('FOOD_CONSUMPTION_PER_POPULATION'), DEFINES.get('FOOD_CONSUMPTION_PER_POPULATION_PERCENT')), ('4', '20'), 'food consumption defines')


def eats(p):   # CvCity::getFoodConsumedByPopulation, no growth progress
    p100 = 100 * p
    return p100 * (400 + (p100 - 200) * 20 // 100) // 10000


chk(3.5 < eats(200) / eats(100) < 4.0, 'twice the population eats nearly four times as much (%d vs %d)' % (eats(200), eats(100)))
for t, f in (('CISLUNAR_ENHANCED_ALGAE_FARM', 10), ('LUNAR_GREENHOUSE_COMPLEX', 36), ('VENUS_AGRODOME', 25), ('TITAN_BIOFACTORY', 10), ('DEEP_SPACE_FARM', 30),
             ('FB6_STACKED_HYDROPONIC_TIERS', 12)):
    e_ = bld(t)
    eq(nums(e_, 'YieldChanges')[0], f, t + ' flat food')
n_lad = sum(1 for t in ('CISLUNAR_ENHANCED_ALGAE_FARM', 'LUNAR_GREENHOUSE_COMPLEX', 'VENUS_AGRODOME', 'TITAN_BIOFACTORY', 'DEEP_SPACE_FARM', 'FB6_STACKED_HYDROPONIC_TIERS')
            if food_ladder(BYT['BUILDING_' + t]['e']))
eq(n_lad, 5, 'five of the six named food buildings have tech steps')
eq(len(cats(BYT['BUILDING_FB6_STACKED_HYDROPONIC_TIERS']['e'])), 7, 'Stacked Hydroponic Tiers: all seven space categories')
ch = IMPS['IMPROVEMENT_COLONY_HYDROPONICS']
eq(len(imp_ladder(ch)), 12, 'Colony Hydroponics tech steps')
chk('TECH_AUGMENTED_CONSUMABLES' in imp_ladder(ch) and 'TECH_KARDASHEV_ASCENSION' in imp_ladder(ch), 'Colony Hydroponics first / last step')
chk(all(v[0] > 0 for v in imp_ladder(ch).values()), 'every Colony Hydroponics step adds food')
chk(any(t.startswith('TERRAIN_LUNAR') for t in imp_terrains(ch)) and any(t.startswith('TERRAIN_MARTIAN') for t in imp_terrains(ch))
    and not any('VENUS' in t for t in imp_terrains(ch)), 'Colony Hydroponics: Moon and Mars')
chk('BUILD_COLONY_HYDROPONICS' in cb, 'Construction Ship builds Colony Hydroponics')
for i_ in ('MARTIAN_FARM', 'VENUS_AERIAL_FARM', 'PARATERRAFORMED_ASTEROID'):
    chk(any(v[0] > 0 for v in imp_ladder(IMPS['IMPROVEMENT_' + i_]).values()), i_ + ' gains food with techs')
best_food_tile = max(int((IMPS[i].list('YieldChanges') + ['0'])[0] or 0) + sum(v[0] for v in imp_ladder(IMPS[i]).values() if True)
                     for i in IMPS if (IMPS[i].get('PrereqTech') in techs and techs[IMPS[i].get('PrereqTech')]['enabled']) and
                     any(t in SCRIPT_TERR for t in imp_terrains(IMPS[i])))
NOTES.append('best fully-teched food improvement on Sol-map terrain: %d food; a citizen of a size-100 city eats %.1f' % (best_food_tile, eats(100) / 100.0))
chk(best_food_tile < 3 * eats(100) / 100.0, 'no improvement feeds more than a few citizens of a large city')

# ---- industry
sol_only = [r for r in rows if r['live'] and r['cats'] and all(c.replace('MAPCATEGORY_', '') in ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'TITANIC', 'SOLAR_SYSTEM') for c in r['cats'])
            and r['e'].get('iCost') not in (None, '', '0', '-1')]
locked = sum(1 for r in sol_only if int(r['e'].get('iHurryCostModifier') or 0) >= 10000)
chk(locked / len(sol_only) > 0.95, 'almost every space building has hurry modifier 10000 (%d of %d)' % (locked, len(sol_only)))
earth_mods = collections.Counter(r['e'].get('iHurryCostModifier') for r in rows if r['live'] and r['cats'] == ['MAPCATEGORY_EARTH'] and r['e'].get('iCost') not in (None, '', '0', '-1'))
chk(earth_mods.most_common(2)[0][0] in (None, '100') and earth_mods.most_common(2)[1][0] in (None, '100'), 'ordinary Earth buildings use hurry modifier 0 or 100: ratio 101x or 50.5x')
CHAINS = {'cislunar': ('FB7_CISLUNAR_MELT_FOUNDRY', 'FB7_CISLUNAR_HULL_YARDS', 'FB7_CISLUNAR_ALLOY_MEGAWORKS', 'CISLUNAR'),
          'Mars': ('FB7_MARTIAN_ELECTROWINNING', 'FB7_MARTIAN_FABRICATION_COMPLEX', 'FB7_MARTIAN_CRUSTAL_MEGAWORKS', 'MARTIAN'),
          'Venus': ('FB7_VENUS_SOLAR_CRACKING', 'FB7_VENUS_ACID_REACTOR_HALLS', 'FB7_VENUS_DEEP_ATMOSPHERE_REFINERY', 'VENUSIAN'),
          'Titan': ('FB7_TITAN_FEEDSTOCK_REFINERY', 'FB7_TITAN_POLYMER_COMBINE', 'FB7_TITAN_CARBON_MEGAWORKS', 'TITANIC'),
          'body': ('FB7_JOVIAN_HELIUM_SEPARATION', 'FB7_JOVIAN_NUCLEOSYNTHETIC_REFINERY', 'FB7_JOVIAN_PRESSURE_FORGE', 'JOVIAN'),
          'open space': ('FB7_DEEP_FABRICATOR_SWARM', 'FB7_DEEP_REPLICATOR_GRID', 'FB7_DEEP_HABITAT_MEGAWORKS', 'SOLAR_SYSTEM')}
for nm, (a, b, c, cat) in CHAINS.items():
    ea, eb, ec = bld(a), bld(b), bld(c)
    eq([nums(x, 'YieldModifiers')[1] for x in (ea, eb, ec)], [100, 200, 300], '%s chain production percent' % nm)
    eq((lst(eb, 'PrereqInCityBuildings'), lst(ec, 'PrereqInCityBuildings')), (['BUILDING_' + a], ['BUILDING_' + b]), '%s chain order' % nm)
    eq(ec.get('bPrereqPower'), '1', '%s chain: third step needs power' % nm)
    eq([cats(x) for x in (ea, eb, ec)], [[cat]] * 3, '%s chain category' % nm)
eq(lst(BYT['BUILDING_FB7_JOVIAN_HELIUM_SEPARATION']['e'], 'PrereqNotInCityBuildings'), ['BUILDING_FB7_DEEP_FABRICATOR_SWARM'], 'helium chain excludes the fabricator chain')
eq(lst(BYT['BUILDING_FB7_DEEP_FABRICATOR_SWARM']['e'], 'PrereqNotInCityBuildings'), ['BUILDING_FB7_JOVIAN_HELIUM_SEPARATION'], 'fabricator chain excludes the helium chain')
eq(set(terr_gate(BYT['BUILDING_FB7_DEEP_FABRICATOR_SWARM']['e'])), set(['TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE']), 'fabricator chain needs open space')
eq(terr_gate(BYT['BUILDING_FB7_JOVIAN_HELIUM_SEPARATION']['e']), [], 'helium chain has no terrain gate (category only)')
q, cm = bld('LUNAR_ROCK_QUARRY'), bld('LUNAR_CONCRETE_MILL')
eq((nums(q, 'YieldModifiers')[1], nums(cm, 'YieldModifiers')[1]), (200, 300), 'Lunar quarry / mill production percent')
eq((q.get('iMilitaryProductionModifier'), cm.get('iMilitaryProductionModifier')), ('-200', '-300'), 'Lunar quarry / mill military production')
chk(int(q.get('iCost')) <= 100 and int(cm.get('iCost')) <= 100, 'Lunar quarry / mill are cheap')
eq([nums(bld(x), 'YieldModifiers')[1] for x in ('FB7_LUNAR_CRATER_MEGAFOUNDRY', 'FB7_LUNAR_CASTING_HALLS')], [40, 60], 'lunar top-ups')
for i_, terr_ in (('COLONY_MANUFACTORY', ['TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS']), ('COLONY_SOLAR_ARRAY', ['TERRAIN_LUNAR_MARE', 'TERRAIN_MARTIAN_PLAINS']),
                  ('LUNAR_MINE', ['TERRAIN_LUNAR_HIGHLAND']), ('MARTIAN_MINE', ['TERRAIN_MARTIAN_ROCKY']), ('SPACE_SOLAR_ARRAY', ['TERRAIN_CISLUNAR_SPACE']),
                  ('SOLAR_CONCENTRATOR', ['TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM']), ('ARCOLOGY_MOON', ['TERRAIN_INNER_SOLAR_SYSTEM']),
                  ('MERCURY_SOLAR_ARRAY', ['TERRAIN_MERCURY']), ('JOVIAN_SCOOP', ['TERRAIN_JUPITER', 'TERRAIN_SATURN']), ('SUN_SCOOP', ['TERRAIN_SUN']),
                  ('JOVIAN_FLOATING_CITY', ['TERRAIN_JUPITER', 'TERRAIN_SATURN']), ('JOVIAN_LUNAR_BASE', ['TERRAIN_IO', 'TERRAIN_EUROPA', 'TERRAIN_GANYMEDE', 'TERRAIN_CALLISTO']),
                  ('PARATERRAFORMED_ASTEROID', ['TERRAIN_ASTEROID_SURFACE']), ('MARTIAN_FARM', ['TERRAIN_MARTIAN_PLAINS']), ('VENUS_AERIAL_FARM', ['TERRAIN_VENUS'])):
    chk(set(terr_) <= set(imp_terrains(IMPS['IMPROVEMENT_' + i_])), 'improvement %s valid on %s' % (i_, terr_))
eq(imp_terrains(IMPS['IMPROVEMENT_SUN_SCOOP']), ['TERRAIN_SUN'], 'Sun Scoop only on the Sun')
eq(IMPS['IMPROVEMENT_SUN_SCOOP'].get('PrereqTech'), 'TECH_STAR_LIFTING', 'Sun Scoop tech')
n_grow = sum(1 for i_ in ('COLONY_MANUFACTORY', 'COLONY_SOLAR_ARRAY', 'LUNAR_MINE', 'MARTIAN_MINE', 'SPACE_SOLAR_ARRAY', 'SOLAR_CONCENTRATOR', 'ARCOLOGY_MOON',
                          'MERCURY_SOLAR_ARRAY', 'JOVIAN_SCOOP', 'SUN_SCOOP') if imp_ladder(IMPS['IMPROVEMENT_' + i_]))
eq(n_grow, 10, 'the ten named production improvements all gain yields with techs')

# ---- cislunar / Luna
eq([nums(bld(x), 'CommerceChanges')[1] for x in ('CISLUNAR_LABS', 'CISLUNAR_TELESCOPE', 'CISLUNAR_BIG_BANG_OBSERVATORY', 'CISLUNAR_PARTICLE_ACCELERATOR')],
   [400, 600, 1000, 1600], 'cislunar science buildings research')
sc = bld('SWARM_COLLECTOR')
orb = lst(sc, 'PrereqOrBuildings')
chk('BUILDING_CISLUNAR_SOLAR_ARRAY' in orb, 'Cislunar Solar Array qualifies for the Collector')
eq(BYT['BUILDING_CISLUNAR_SOLAR_ARRAY']['e'].get('bPower'), '1', 'Cislunar Solar Array provides power')
eq(BYT['BUILDING_CISLUNAR_ONEILL_CYLINDER']['e'].get('iWorkableRadius'), '3', "Cislunar O'Neill workable radius")
for t, c_, k in (('FB10_SKYHOOK_TERMINUS', ['CISLUNAR'], 'WW'), ('FB10_CLARKE_ORBITAL_RING', ['CISLUNAR'], 'WW'), ('L5_COLONY', ['CISLUNAR'], 'WW'),
                 ('FB10_HALO_ORBIT_OBSERVATORY', ['CISLUNAR'], 'NW'), ('FB10_VAN_ALLEN_SANCTUARY', ['CISLUNAR'], 'NW'), ('LUNAR_SOLAR_ARRAY', ['LUNAR'], 'WW'),
                 ('LUNA_RING', ['LUNAR'], 'WW'), ('TERRAFORMED_LUNA', ['LUNAR'], 'WW'), ('FB6_LUNAR_MASS_DRIVER_GRID', ['LUNAR'], 'NW'),
                 ('PHOBOS_INDUSTRIAL_COMPLEX', ['MARTIAN'], 'WW'), ('RING_OF_MARS', ['MARTIAN'], 'WW'), ('TERRAFORMED_MARS', ['MARTIAN'], 'WW'),
                 ('FB6_MARTIAN_ECOPOIESIS_BUREAU', ['MARTIAN'], 'NW'), ('TERRAFORMED_VENUS', ['VENUSIAN'], 'WW'), ('ARTIFICIAL_VENUS_ROTATION', ['VENUSIAN'], 'WW'),
                 ('FB6_VENUSIAN_AEROSTAT_CAPITOL', ['VENUSIAN'], 'NW'), ('MERCURY_ANTIMATTER_FACTORY', ['SOLAR_SYSTEM'], 'WW'), ('FB6_BELT_LOGISTICS_DIRECTORATE', ['SOLAR_SYSTEM'], 'NW'),
                 ('JOVIAN_MAGNETOSPHERE_POWER_PLANT', ['SOLAR_SYSTEM'], 'WW'), ('JOVIAN_CORE_PROBE', ['SOLAR_SYSTEM'], 'WW'), ('FB6_JOVIAN_VOLATILES_CONSORTIUM', ['JOVIAN'], 'NW'),
                 ('TERRAFORMED_TITAN', ['TITANIC'], 'WW'), ('COMPUTRONIUM_TITAN', ['TITANIC'], 'WW'), ('FB6_TITAN_CRYOCHEMICAL_CONSERVATORY', ['TITANIC'], 'NW'),
                 ('TERRAFORMED_SATURN', ['SOLAR_SYSTEM'], 'WW'), ('PLUTO_RESEARCH_BASE', ['SOLAR_SYSTEM'], 'NW'), ('ERIS_COLONY', ['SOLAR_SYSTEM'], 'WW'),
                 ('HAUMEA_COLONY', ['SOLAR_SYSTEM'], 'WW'), ('MAKEMAKE_COLONY', ['SOLAR_SYSTEM'], 'WW'), ('FB6_CISLUNAR_SHIPWRIGHT_ASSEMBLY', ['CISLUNAR'], 'NW'),
                 ('GRAND_UNIFIED_ACCELERATOR', ['SOLAR_SYSTEM'], 'WW')):
    e_ = bld(t)
    eq((cats(e_), cls_of(e_)), (c_, k), '%s category and class' % t)
lunar_arrays = [b for b in orb if cats(BYT[b]['e']) == ['LUNAR']]
eq(lunar_arrays, ['BUILDING_LUNAR_SOLAR_ARRAY'], 'the only lunar building the Collector accepts')
eq(BYT['BUILDING_FB6_LUNAR_MASS_DRIVER_GRID']['e'].get('iGlobalTradeRoutes'), '1', 'Lunar Mass Driver Grid trade route')
eq(lst(BYT['BUILDING_LUNAR_GREENHOUSE_COMPLEX']['e'], 'PrereqInCityBuildings'), ['BUILDING_LUNAR_HYDROPONICS_FARM'], 'greenhouse needs the hydroponics farm')

# ---- Mars / Venus
for a, b in (('MARTIAN_METROPOLIS', 'MARTIAN_CITY'), ('MARTIAN_MEGACITY', 'MARTIAN_METROPOLIS'), ('MARTIAN_ARCOLOGY', 'MARTIAN_MEGACITY')):
    chk('BUILDING_' + b in lst(bld(a), 'PrereqInCityBuildings'), '%s needs %s' % (a, b))
for a in ('MARTIAN_CITY', 'MARTIAN_METROPOLIS', 'MARTIAN_MEGACITY', 'MARTIAN_ARCOLOGY'):
    cc = nums(bld(a), 'CommerceChanges')
    chk(cc[1] > 0 and cc[2] > 0, '%s adds research and culture' % a)
chk('BONUS_NANOTUBES' in free_bonuses(bld('VENUS_CARBONWORKS')), 'Venus Carbonworks supplies Nanotubes')
eq(BYT['BUILDING_FB6_MARTIAN_ECOPOIESIS_BUREAU']['e'].get('iGlobalHealth'), '2', 'Ecopoiesis Bureau global health')
eq(BYT['BUILDING_FB6_VENUSIAN_AEROSTAT_CAPITOL']['e'].get('iGlobalHappiness'), '2', 'Aerostat Capitol global happiness')
for t in ('VENUS_VERTICAL_WIND_FARM', 'FB4_SUPERROTATION_WIND_FARM', 'VENUS_FUSION_PLANT'):
    eq(bld(t).get('bPower'), '1', t + ' provides power')
for t in ('FB4_CHRYSE_AQUIFER_BORE', 'FB4_MARTIAN_AEROPONIC_TERRACE', 'FB4_PERCHLORATE_REMEDIATION_WORKS', 'FB4_MARTIAN_MICROBIOME_VATS'):
    chk(nums(bld(t), 'YieldChanges')[0] >= 10 and cats(BYT['BUILDING_' + t]['e']) == ['MARTIAN'], t + ' is a Martian food building')
chk(nums(bld('VENUS_SURFACE_PROBE'), 'CommerceChanges')[1] >= 1000, 'Venus Surface Probe research')
early_venus = [r for r in rows if r['live'] and r['cats'] == ['MAPCATEGORY_VENUSIAN'] and 'SURFACE' in r['t'] and r['x'] < 110]
NOTES.append('Venus buildings with SURFACE in the Type before x110: %s' % [r['t'] for r in early_venus])

# ---- deep space
eq(set(terr_gate(bld('FB4_MERCURY_PHOTOVOLTAIC_BARRENS'))), set(['TERRAIN_MERCURY']), 'Photovoltaic Barrens need Mercury')
chk('TERRAIN_MERCURY' in terr_gate(bld('MERCURY_COLONY')) and 'TERRAIN_MERCURY' in terr_gate(bld('MERCURY_ANTIMATTER_FACTORY')), 'Mercury buildings need Mercury')
for t in ('FB4_RUBBLE_PILE_SWARM_MINERS', 'ASTEROID_EPITAXY_FACTORY'):
    eq(terr_gate(bld(t)), ['TERRAIN_ASTEROID_SURFACE'], t + ' needs an asteroid')
for t, need in (('FB5_AEROSTAT_ANCHORAGE', 'TERRAIN_JUPITER'), ('FB5_HELIUM_THREE_SCOOP', 'TERRAIN_JUPITER'), ('FB5_GREAT_RED_SPOT_OBSERVATORY', 'TERRAIN_JUPITER'),
                ('FB5_IO_SULFUR_WORKS', 'TERRAIN_IO'), ('FB5_EUROPA_OCEAN_DRILL', 'TERRAIN_EUROPA'), ('JOVIAN_MAGNETOSPHERE_POWER_PLANT', 'TERRAIN_JUPITER'),
                ('JOVIAN_CORE_PROBE', 'TERRAIN_JUPITER')):
    chk(need in terr_gate(bld(t)), '%s needs %s' % (t, need))
for t in ('FB5_AEROSTAT_ANCHORAGE', 'FB5_HELIUM_THREE_SCOOP', 'FB5_GREAT_RED_SPOT_OBSERVATORY', 'FB5_IO_SULFUR_WORKS', 'FB5_EUROPA_OCEAN_DRILL'):
    eq(cats(BYT['BUILDING_' + t]['e']), ['JOVIAN'], t + ' is on the Jovian list')
chk('TERRAIN_SATURN' in terr_gate(BYT['BUILDING_FB5_AEROSTAT_ANCHORAGE']['e']) and 'TERRAIN_SATURN' in terr_gate(BYT['BUILDING_FB5_HELIUM_THREE_SCOOP']['e']), 'gas-giant buildings also accept Saturn')
jm = BYT['BUILDING_JOVIAN_MAGNETOSPHERE_POWER_PLANT']['e']
eq((nums(jm, 'YieldChanges')[1], jm.get('bPower'), lst(jm, 'PrereqInCityBuildings')), (500, '1', ['BUILDING_DEEP_SPACE_BISHOP_RING']), 'Jovian Magnetosphere Power Plant')

# ---- Titan / outer system
titan_ok = [b for b in orb if 'TITANIC' in cats(BYT[b]['e'])]
eq(titan_ok, [], 'no building the Collector accepts can exist on Titan')
chk('TITANIC' in cats(sc), 'although the Collector itself lists Titanic plots')
chk(lst(bld('TITAN_ARCOLOGY'), 'PrereqInCityBuildings').count('BUILDING_TITAN_AIRPORT') == 1, 'Titan Arcology needs the Titan Airport')
eq(bld('FB5_TITAN_CRYOVOLCANIC_TAP').get('bPower'), '1', 'Cryovolcanic Heat Tap power')
eq(cats(bld('FB5_CRYOGENIC_CHEMISTRY_INSTITUTE')), ['TITANIC'], 'Cryogenic Chemistry Institute is Titanic')
chk('TERRAIN_SATURN' in terr_gate(bld('SATURN_CLOUD_CITY')) and 'BUILDING_SATURN_CLOUD_CITY' in lst(bld('TERRAFORMED_SATURN'), 'PrereqInCityBuildings'), 'Saturn Cloud City leads to Terraformed Saturn')
for t in ('FB5_KUIPER_ICE_TERMINAL', 'KUIPER_BELT_OUTPOST'):
    chk('BONUS_ROCKET_FUEL' in free_bonuses(bld(t)) and 'TERRAIN_KUIPER_BELT_OBJECT' in terr_gate(BYT['BUILDING_' + t]['e']), t + ' supplies Rocket Fuel on a Kuiper belt object')
lba = bld('FB5_LONG_BASELINE_ARRAY')
chk(nums(lba, 'CommerceChanges')[1] >= 100 and nums(lba, 'CommerceModifiers')[1] >= 20, 'Long-Baseline Array is a strong research building')
four = ['PLUTO_RESEARCH_BASE', 'ERIS_COLONY', 'HAUMEA_COLONY', 'MAKEMAKE_COLONY']
for t in four:
    eq(set(lst(BYT['BUILDING_' + t]['e'], 'PrereqNotInCityBuildings')), set('BUILDING_' + x for x in four if x != t), t + ' excludes the other three')
    chk('TERRAIN_KUIPER_BELT_OBJECT' in terr_gate(BYT['BUILDING_' + t]['e']), t + ' needs a Kuiper belt object')
ice = [r['t'] for r in rows if r['live'] and set(terr_gate(r['e'])) & set(['TERRAIN_URANUS', 'TERRAIN_NEPTUNE', 'TERRAIN_UMBRIEL', 'TERRAIN_TRITON'])]
chk(len(ice) >= 20, 'buildings exist for Uranus, Neptune and their moons (%d)' % len(ice))

# ---- research / swarm
eq(sc.get('PrereqTech'), 'TECH_ASTROENGINEERING', 'Collector tech')
eq((nums(sc, 'CommerceChanges'), sc.get('bPower')), ([0, 2000], '1'), 'Collector research and power')
eq(set(orb), set('BUILDING_' + x for x in ('CISLUNAR_SOLAR_ARRAY', 'LUNAR_SOLAR_ARRAY', 'MARTIAN_SOLAR_ARRAY', 'VENUS_SOLAR_ARRAY', 'VENUS_ORBITAL_SOLAR_ARRAY',
                                              'DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM', 'DEEP_SPACE_SOLAR_ARRAY_OUTER_SOLAR_SYSTEM',
                                              'DEEP_SPACE_SOLAR_ARRAY_TRANSNEPTUNIAN', 'OORT_CLOUD_SOLAR_ARRAY')), 'Collector solar arrays')
eq(len(cats(sc)), 7, 'Collector: all seven space categories')
sr = bld('SWARM_RELAY')
eq(sr.get('PrereqTech'), 'TECH_STELLAR_COMPUTING', 'Relay tech')
eq((nums(sr, 'CommerceChanges'), nums(sr, 'CommerceModifiers'), lst(sr, 'PrereqInCityBuildings')), ([0, 3000], [0, 50], ['BUILDING_SWARM_COLLECTOR']), 'Relay research, percent and prereq')
eq([nums(bld(x), 'CommerceModifiers')[1] for x in ('FB6_EMULATED_FACULTY_HALL', 'FB6_ORBITAL_LYCEUM', 'FB6_HABITAT_QUANTUM_ANNEX')], [15, 10, 10], 'research multipliers')
for x in ('FB6_EMULATED_FACULTY_HALL', 'FB6_ORBITAL_LYCEUM', 'FB6_HABITAT_QUANTUM_ANNEX'):
    eq(len(cats(BYT['BUILDING_' + x]['e'])), 7, x + ' can be built in any space city')
for arr in ('MARTIAN_SOLAR_ARRAY', 'VENUS_SOLAR_ARRAY', 'DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM', 'DEEP_SPACE_SOLAR_ARRAY_OUTER_SOLAR_SYSTEM', 'DEEP_SPACE_SOLAR_ARRAY_TRANSNEPTUNIAN'):
    e_ = bld(arr)
    chk(cls_of(e_) == 'REG' and lst(e_, 'PrereqInCityBuildings')[0].startswith('BUILDING_SPACE_COLONY_'), arr + ' is an ordinary building needing only the core')
eq(cls_of(BYT['BUILDING_CISLUNAR_SOLAR_ARRAY']['e']), 'REG', 'Cislunar Solar Array is an ordinary building')
allt = set()
for arr in ('DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM', 'DEEP_SPACE_SOLAR_ARRAY_OUTER_SOLAR_SYSTEM', 'DEEP_SPACE_SOLAR_ARRAY_TRANSNEPTUNIAN'):
    allt |= set(terr_gate(BYT['BUILDING_' + arr]['e']))
chk(set(['TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE']) <= allt, 'every band of open space qualifies for a Deep Space Solar Array')
gua = bld('GRAND_UNIFIED_ACCELERATOR')
eq((nums(gua, 'CommerceChanges')[1], lst(gua, 'PrereqInCityBuildings')), (1000, ['BUILDING_DEEP_SPACE_MCKENDREE_CYLINDER']), 'Grand Unified Accelerator')

# ---- wonders / civics
cr = bld('FB10_CLARKE_ORBITAL_RING')
eq((cr.get('iGlobalTradeRoutes'), cr.get('iGlobalHappiness'), cr.get('iGlobalMaintenanceModifier')), ('2', '3', '-15'), 'Clarke Ring')
lc = bld('FB10_LAGRANGE_CONCORD')
eq((lc.get('iGlobalHappiness'), lc.get('iGlobalMaintenanceModifier'), lc.get('iGlobalWarWearinessModifier'), sorted(cats(lc))), ('3', '-15', '-15', ['CISLUNAR', 'SOLAR_SYSTEM']), 'Lagrange Concord')
ich = bld('FB10_INTERPLANETARY_CLEARING_HOUSE')
eq((ich.get('iGlobalTradeRoutes'), ich.get('iGlobalMaintenanceModifier'), len(cats(ich))), ('2', '-10', 7), 'Interplanetary Clearing House')
ffo = bld('FB10_FREE_FALL_OLYMPIAD')
eq((ffo.get('iGlobalHappiness'), ffo.get('iGlobalGreatPeopleRateModifier'), len(cats(ffo))), ('3', '10', 7), 'Free-Fall Olympiad')
kr = bld('FB10_KESSLER_RECLAMATION')
eq((kr.get('iGlobalHealth'), sorted(cats(kr))), ('3', ['CISLUNAR', 'SOLAR_SYSTEM']), 'Kessler Reclamation')
CV = {'GALACTIC_FEDERATION': 'GOVERNMENT', 'UNIVERSAL_EMPIRE': 'GOVERNMENT', 'AUTARKY': 'ECONOMY', 'PANDIMENSIONAL': 'ECONOMY', 'EMULATED_LABOR': 'WORKFORCE',
      'ECOSYNTHETIC': 'AGRICULTURE', 'ASCENDANCY': 'POWER', 'CLOSED_LOOP': 'GARBAGE', 'TOTAL_ARCHIVE': 'EDUCATION', 'ADAPTED_LINEAGES': 'SOCIETY', 'AUTONOMOUS_SWARMS': 'MILITARY'}
for c_, opt in CV.items():
    e_ = CIVICS['CIVIC_' + c_]
    eq(e_.get('CivicOptionType'), 'CIVICOPTION_' + opt, 'civic %s category' % c_)
    eq(era(e_.get('TechPrereq')), 'GALACTIC', 'civic %s is a Stellar-era civic' % c_)
    chk(e_.get('Upkeep') in ('UPKEEP_HIGH', 'UPKEEP_EXTREME'), 'civic %s upkeep %s' % (c_, e_.get('Upkeep')))
eq(M.english(m, CIVICS['CIVIC_GALACTIC_FEDERATION'].get('Description')), 'Sol Federation', 'civic name Sol Federation')
eq(M.english(m, CIVICS['CIVIC_UNIVERSAL_EMPIRE'].get('Description')), 'Sol Imperium', 'civic name Sol Imperium')
eq(M.english(m, CIVICS['CIVIC_PANDIMENSIONAL'].get('Description')), 'Swarm Economics', 'civic name Swarm Economics')
eq(M.english(m, CIVICS['CIVIC_AUTARKY'].get('Description')), 'Habitat Autarky', 'civic name Habitat Autarky')
opts = collections.Counter(e_.get('CivicOptionType') for t, e_ in CIVICS.items() if e_.get('TechPrereq') in techs and techs[e_.get('TechPrereq')]['enabled'] and era(e_.get('TechPrereq')) == 'GALACTIC')
all_opts = set(e_.get('CivicOptionType') for e_ in CIVICS.values())
eq(set(opts), all_opts, 'every civic category has at least one Stellar-era civic')


def cnums(e_, tag):
    el = e_.el(tag)
    return [int(M.txt(c) or 0) for c in M.kids(el)] if el is not None else []


fed, imp_ = CIVICS['CIVIC_GALACTIC_FEDERATION'], CIVICS['CIVIC_UNIVERSAL_EMPIRE']
chk(int(fed.get('iCivicHappiness')) > 0 and int(fed.get('iTradeRoutes')) > 0 and cnums(fed, 'CommerceModifiers')[1] > 0 and cnums(fed, 'CommerceModifiers')[2] > 0, 'Sol Federation effects')
chk(cnums(imp_, 'YieldModifiers')[1] > 0 and cnums(imp_, 'CommerceModifiers')[3] > 0 and int(imp_.get('iWarWearinessModifier')) < 0 and int(imp_.get('iCivicHappiness')) < 0, 'Sol Imperium effects')
au, sw = CIVICS['CIVIC_AUTARKY'], CIVICS['CIVIC_PANDIMENSIONAL']
chk(au.get('bNoForeignTrade') == '1' and int(au.get('iDistanceMaintenanceModifier')) < 0 and int(au.get('iNumCitiesMaintenanceModifier')) < 0 and int(au.get('iExtraHealth')) > 0, 'Habitat Autarky effects')
chk(int(sw.get('iTradeRoutes')) > 0 and all(v > 0 for v in cnums(sw, 'YieldModifiers')), 'Swarm Economics effects')
el_ = CIVICS['CIVIC_EMULATED_LABOR']
chk('SPECIALIST_ANDROID_WORKER' in etree.tostring(el_.el('FreeSpecialistCounts'), encoding='unicode') and int(el_.get('iWorkerSpeedModifier')) > 0, 'Emulated Labor effects')
eco = CIVICS['CIVIC_ECOSYNTHETIC']
chk(cnums(eco, 'YieldModifiers')[0] > 0 and int(eco.get('iExtraHealth')) > 0, 'Ecosynthetic Farming effects')
eq(CIVICS['CIVIC_ASCENDANCY'].get('TechPrereq'), 'TECH_KARDASHEV_ASCENSION', 'Ascendancy tech')

# ---- the map script (the one that ships, see SOL_PATH)
NOTES.append('map page checked against %s' % SOL_PATH)
import math
chk(re.search(r'def isAdvancedMap\(\):\s*return 1', SOL_SCRIPT), 'Sol is an advanced map script')
chk(re.search(r'def getWrapX\(\):\s*return False', SOL_SCRIPT) and re.search(r'def getWrapY\(\):\s*return False', SOL_SCRIPT), 'Sol map does not wrap')
chk(re.search(r'def isClimateMap\(\):\s*return 1', SOL_SCRIPT) and re.search(r'def isSeaLevelMap\(\):\s*return 1', SOL_SCRIPT), 'climate and sea level apply')
chk('"Earth size (space gets the rest)"' in SOL_SCRIPT and all(x in SOL_SCRIPT for x in ('"Standard Earth"', '"Large Earth"', '"Small Earth"')), 'custom option names')
GRIDS = re.findall(r'(?:WORLDSIZE_([A-Z]+)|\b([67])):\s*\((\d+), (\d+)\)', SOL_SCRIPT)
chk(len(GRIDS) == 8 and all(a == b for _, _, a, b in GRIDS), 'eight square grids (%d found)' % len(GRIDS))


def const(name):
    mm = re.search(r'^%s = ([-\d.]+)' % name, SOL_SCRIPT, re.M)
    chk(mm is not None, 'map script constant %s' % name)
    return float(mm.group(1)) if mm else 0.0


def compass8(a):
    return ['E', 'NE', 'N', 'NW', 'W', 'SW', 'S', 'SE'][int(((a % 360.0) + 22.5) // 45) % 8]


ANG = {'MOON': const('MOON_ANGLE'), 'SUN': const('SUN_ANGLE')}
for nm, a in re.findall(r'\("(MERCURY|VENUS|MARS)",\s*([\d.]+),', SOL_SCRIPT):
    ANG[nm] = float(a)
RINGED = {}
for nm, a, ring in re.findall(r'\("(JUPITER|SATURN|URANUS|NEPTUNE)",\s*([\d.]+),\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*(True|False),', SOL_SCRIPT):
    ANG[nm] = float(a)
    RINGED[nm] = ring == 'True'
eq(dict((k, compass8(v)) for k, v in ANG.items()),
   {'MOON': 'NE', 'SUN': 'W', 'MERCURY': 'W', 'VENUS': 'S', 'MARS': 'E', 'JUPITER': 'NW', 'SATURN': 'SE', 'URANUS': 'SW', 'NEPTUNE': 'NE'},
   'compass bearings of the bodies')
chk(all(abs((ANG.get(g, 0.0) % 90.0) - 45.0) < 0.01 for g in ('JUPITER', 'SATURN', 'URANUS', 'NEPTUNE')), 'the four giants sit on the diagonals (corners)')
eq(RINGED, {'JUPITER': False, 'SATURN': True, 'URANUS': True, 'NEPTUNE': False}, 'which giants have a ring')
MOONS = collections.defaultdict(set)
for mn, pl in re.findall(r'\("([A-Z]+)",\s*"(JUPITER|SATURN|URANUS|NEPTUNE)",', SOL_SCRIPT):
    MOONS[pl].add(mn)
eq(dict(MOONS), {'JUPITER': set(['IO', 'EUROPA', 'GANYMEDE', 'CALLISTO']), 'SATURN': set(['TITAN', 'ENCELADUS']), 'URANUS': set(['UMBRIEL']),
                 'NEPTUNE': set(['TRITON'])}, 'moons of each giant')
chk('K_ORBIT: "TERRAIN_ORBIT"' in SOL_SCRIPT, 'a ring of orbit terrain')
chk('MOON_ANGLE * pi / 180.0' in SOL_SCRIPT and 'fMid = (self.rOrbit + self.rCis) / 2.0' in SOL_SCRIPT, 'the Moon rides in the cislunar ring')
for ft in ('FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_SMALL_MOON', 'FEATURE_OORT_CLOUD', 'FEATURE_SEDNOID', 'FEATURE_CRATER_SMALL',
           'FEATURE_CRATER_MEDIUM', 'FEATURE_CRATER_LARGE'):
    chk('"%s"' % ft in SOL_SCRIPT, 'the script places %s' % ft)
chk('geo.kindPlots[K_NEA]' in SOL_SCRIPT and 'geo.kindPlots[K_BELT]' in SOL_SCRIPT, 'near-Earth asteroids and an asteroid belt')
chk('"TERRAIN_ASTEROID_SURFACE"' in SOL_SCRIPT and 'MIN_ASTEROID_SURFACE' in SOL_SCRIPT, 'asteroid plots a city can stand on')
eq(TERR['TERRAIN_ASTEROID_SURFACE'].get('bFound'), '1', 'a city can be founded on asteroid surface')
chk('"TERRAIN_KUIPER_BELT_OBJECT"' in SOL_SCRIPT and 'MIN_KBO_PAIRS' in SOL_SCRIPT, 'Kuiper belt objects')
chk('def addLakes' in SOL_SCRIPT and 'if geo.kind[i] == K_EARTH:' in SOL_SCRIPT and 'for i in geo.earthPlots:' in SOL_SCRIPT, 'rivers and lakes on Earth only')
chk('for i in geo.startPlots:' in SOL_SCRIPT and 'def findStartingPlot' in SOL_SCRIPT, 'all starts on Earth')
chk('MOON_MIX' in SOL_SCRIPT and 'VENUS_MIX' in SOL_SCRIPT and 'MARS_MIX' in SOL_SCRIPT and 'pickSome(lPlots, len(lPlots), self.mapRand' in SOL_SCRIPT,
    'the terrain mix of the Moon, Venus and Mars is shuffled by the map RNG')
chk('self.mapRand.get(100, "Sol moon")' not in SOL_SCRIPT, 'moons are no longer dice rolls')
# Earth disc of a Standard-Earth map against an ordinary map of the same world size
ratios = []
for ws, num, a, b in GRIDS:
    key = 'WORLDSIZE_' + ws if ws else {'6': 'WORLDSIZE_GIANT', '7': 'WORLDSIZE_GIGANTIC'}[num]
    W = 4 * int(a)
    rx = W / 2.0
    fSun = max(const('SUN_RADIUS'), const('SUN_MIN_PLOTS') / rx)
    fMoon = max(const('MOON_RADIUS'), const('MOON_MIN_PLOTS') / rx)
    fOrbit = max(const('ORBIT_SHARE'), const('ORBIT_PLOTS') / rx)
    fCis = 2.0 * fMoon + 2.0 * const('CIS_PAD_PLOTS') / rx
    fEdge = (W / 2.0 - 0.5 - const('EDGE_PAD_PLOTS')) / rx
    rEarth = fEdge - 2.0 * fSun - const('BODY_PAD_PLOTS') / rx - fCis - fOrbit
    disc = math.pi * (rEarth * rx) ** 2
    normal = 16 * int(WORLD[key].get('iGridWidth')) * int(WORLD[key].get('iGridHeight'))
    ratios.append(round(disc / normal, 3))
# 2026-11-17 (r10-tools): the rescaled Sol ladder - Duel keeps an Earth as big as an ordinary map, from Tiny on it has about 0.6 (was 0.9-1.1 everywhere)
chk(len(ratios) == 8 and 0.9 <= ratios[0] <= 1.1 and all(0.55 <= r <= 0.7 for r in ratios[1:]), 'Standard Earth disc: Duel about as big as an ordinary map, the other sizes about 0.6 (ratios %s)' % ratios)
scripts = [f for f in os.listdir(os.path.join(M.MOD, 'PrivateMaps')) if f.endswith('.py')]
with_space = [f for f in scripts if 'TERRAIN_CISLUNAR_SPACE' in open(os.path.join(M.MOD, 'PrivateMaps', f), encoding='utf-8', errors='replace').read()]
eq(with_space, ['C2C_Sol.py'], 'only the Sol script generates space terrain (%d scripts checked)' % len(scripts))
feat_users = [r['t'] for r in rows if r['live'] and r['e'].el('PrereqOrFeature') is not None and
              re.search(r'FEATURE_(ASTEROIDS|PLANETARY_RING|CRATER|OORT_CLOUD|SEDNOID|SMALL_MOON)', etree.tostring(r['e'].el('PrereqOrFeature'), encoding='unicode'))]
chk(len(feat_users) >= 5, 'buildings that require a space feature exist (%d)' % len(feat_users))
chk(IMPS['IMPROVEMENT_ASTEROID_MINE'].el('TerrainMakesValids') is None, 'the Asteroid Mine improvement needs the asteroid feature')

# ---- revision 2 additions
# Space Race is still a live victory, an era earlier
ss = [(t, e) for t, e in PROJ.items() if e.get('VictoryPrereq') == 'VICTORY_SPACE_RACE' and e.get('bSpaceship') == '1']
chk(len(ss) >= 5, 'spaceship parts exist (%d)' % len(ss))
for t, e in ss:
    tp = e.get('TechPrereq')
    chk(tp in techs and techs[tp]['enabled'] and era(tp) == 'TRANSHUMAN', '%s is live on a Transhuman tech (%s)' % (t, tp))
chk('VICTORY_SPACE_RACE' in VICT, 'Space Race victory exists')
eq(M.english(m, 'TXT_KEY_VICTORY_SPACE_RACE'), 'Space Race', 'Space Race name')
# wonder slots
eq([CULT[c].get('iMaxWorldWonders') for c in ('CULTURELEVEL_NONE', 'CULTURELEVEL_POOR', 'CULTURELEVEL_FLEDGLING', 'CULTURELEVEL_DEVELOPING', 'CULTURELEVEL_REFINED')],
   ['1', '1', '2', '2', '4'], 'World Wonder slots by culture level')
eq((M.english(m, CULT['CULTURELEVEL_FLEDGLING'].get('Description')), M.english(m, CULT['CULTURELEVEL_REFINED'].get('Description'))), ('Fledgling', 'Refined'), 'culture level names')
chk(all(int(CULT[c].get('iMaxNationalWonders')) >= 2 for c in CULT) and int(CULT['CULTURELEVEL_NONE'].get('iMaxNationalWonders')) < int(CULT['CULTURELEVEL_REFINED'].get('iMaxNationalWonders')),
    'National Wonder slots also grow with culture level')
eq(M.english(m, 'TXT_KEY_GAMEOPTION_NO_WONDER_LIMIT'), 'Disable - Wonder Limits', 'game option name')
for t in ('SOLAR_DYSON_SPHERE', 'SOLAR_MATRIOSHKA_BRAIN', 'DYSON_SWARM_COORDINATOR'):
    e_ = BYT['BUILDING_' + t]['e']
    chk(cls_of(e_) == 'WW' and e_.get('bNoLimit') in (None, '0'), '%s is a World Wonder that counts against the city limit' % t)
# founding
eq(M.english(m, MISS['MISSION_PLANET_LAND'].get('Description')), 'Land', 'name of the founding mission button')
for u in ('UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_ONEILLSETTLER'):
    chk('MISSION_PLANET_LAND' in etree.tostring(S_[u].el('Actions'), encoding='unicode') and S_[u].get('bFound') in (None, '0'), u + ' founds through the Land mission only')
for u in ('UNIT_MARSSETTLER', 'UNIT_VENUS_SETTLER'):
    chk(S_[u].get('bFound') == '1' and S_[u].el('Actions') is None, u + ' uses the ordinary found command')
# Cislunar Economy asks for more than colonies
chk(len(amount(ce)) >= 6 and any(cats(BYT[b]['e']) == ['EARTH'] for b in amount(ce)) and any(cats(BYT[b]['e']) == ['LUNAR'] for b in amount(ce)), 'Cislunar Economy also needs Earth and lunar buildings')
# deep space: two kinds of building
for t in ('FB4_MERCURY_PHOTOVOLTAIC_BARRENS', 'MERCURY_COLONY', 'MERCURY_ANTIMATTER_FACTORY', 'FB4_RUBBLE_PILE_SWARM_MINERS', 'ASTEROID_EPITAXY_FACTORY',
          'JOVIAN_MAGNETOSPHERE_POWER_PLANT', 'JOVIAN_CORE_PROBE', 'FB6_BELT_LOGISTICS_DIRECTORATE'):
    eq(cats(BYT['BUILDING_' + t]['e']), ['SOLAR_SYSTEM'], t + ' is a Solar System building')
jov = [r for r in rows if r['live'] and r['cats'] == ['MAPCATEGORY_JOVIAN']]
gated = sum(1 for r in jov if terr_gate(r['e']))
chk(len(jov) >= 15 and gated * 2 > len(jov), 'most Jovian-list buildings also ask for a terrain (%d of %d)' % (gated, len(jov)))
eq(terr_gate(BYT['BUILDING_FB6_JOVIAN_VOLATILES_CONSORTIUM']['e']), [], 'Jovian Volatiles Consortium has no terrain gate')
# outer system
chk('BUILDING_FB5_SUNWARD_RELAY_MAST' in lst(BYT['BUILDING_FB5_LONG_BASELINE_ARRAY']['e'], 'PrereqInCityBuildings'), 'Long-Baseline Array needs a Sunward Relay Mast')
chk(set(['TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= set(imp_terrains(IMPS['IMPROVEMENT_JOVIAN_SCOOP'])) and
    set(['TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= set(terr_gate(BYT['BUILDING_FB5_AEROSTAT_ANCHORAGE']['e'])), 'Uranus and Neptune count as gas giants')
for t, need in (('URANUS_HELIUM_3_MINE', 'TERRAIN_URANUS'), ('NEPTUNE_WIND_TURBINE', 'TERRAIN_NEPTUNE'), ('TRITON_COLONY', 'TERRAIN_TRITON')):
    chk(need in terr_gate(bld(t)), '%s needs %s' % (t, need))
# swarm: what a Deep Space Solar Array accepts
chk(set(['TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE', 'TERRAIN_JUPITER', 'TERRAIN_SATURN', 'TERRAIN_URANUS', 'TERRAIN_NEPTUNE']) <= allt,
    'a Deep Space Solar Array accepts planets and asteroids as well as open space')

# ---- revision 3 additions
BODY = dict((n_, b_) for n_, t_, b_ in PB.PAGES)
# megastructure ladder: who needs resources, and where they come from
on = bld('DEEP_SPACE_ONEILL_CYLINDER')
eq(lst(on, 'PrereqInCityBuildings'), ['BUILDING_EFFECT_CISLUNAR_ECONOMY', 'BUILDING_SPACE_COLONY_DEEP_SPACE'], "O'Neill in-city prereqs")
chk(on.get('Bonus') in (None, 'NONE') and on.el('ConstructCondition') is None and on.el('PrereqBonuses') is None, "the O'Neill Cylinder needs no resource")
eq(lst(mk, 'PrereqInCityBuildings'), ['BUILDING_DEEP_SPACE_BISHOP_RING'], 'McKendree in-city prereq')
PROV = collections.defaultdict(list)
for r_ in rows:
    if r_['live']:
        for b_ in free_bonuses(r_['e']) + ([r_['e'].get('FreeBonus')] if r_['e'].get('FreeBonus') not in (None, 'NONE') else []):
            PROV[b_].append(r_)
ladder_bonuses = set([br.get('Bonus'), mk.get('Bonus')]) | set(re.findall(r'BONUS_[A-Z0-9_]+', etree.tostring(br.el('ConstructCondition'), encoding='unicode')))
ladder_bonuses |= set(lst(mk, 'PrereqBonuses'))
ladder_bonuses.discard(None)
chk(len(ladder_bonuses) >= 5, 'ladder resources found (%s)' % sorted(ladder_bonuses))
solar_only = [b_ for b_ in ladder_bonuses if PROV[b_] and all(r_['cats'] == ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV[b_])]
chk(all(any(r_['cats'] == ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV[b_]) for b_ in ladder_bonuses) and len(solar_only) * 2 > len(ladder_bonuses),
    'every ladder resource has a deep-space maker and most have no other (%d of %d)' % (len(solar_only), len(ladder_bonuses)))
chk(any(r_['cats'] != ['MAPCATEGORY_SOLAR_SYSTEM'] for r_ in PROV['BONUS_NANOTUBES']), 'Nanotubes are also made outside deep space ("mostly")')
# leaving Earth: the orbit ring and who can cross it
eq(TERR['TERRAIN_ORBIT'].get('bImpassable'), '1', 'Orbit terrain is impassable')
chk('K_ORBIT' in SOL_SCRIPT and 'elif d <= self.rOrbit:' in SOL_SCRIPT, 'the orbit ring lies between the ocean rim and cislunar space')
for u in ('UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER', 'UNIT_ONEILLSETTLER', 'UNIT_SOLARSAIL_WORKER', 'UNIT_MAGSAIL_WORKER', 'UNIT_NANOWORKER',
          'UNIT_CONSTRUCTION_SHIP'):
    e_ = S_[u]
    chk(e_.get('bCanMoveAllTerrain') == '1' and e_.get('bCanMoveImpassable') == '1' and e_.get('Domain') == 'DOMAIN_LAND',
        u + ' crosses water and impassable terrain')
    chk(set(['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR']) <= set(e_.list('MapCategoryTypes')), u + ' may enter Earth and cislunar plots')
chk('BUILDING_SPACE_STATION' in S_['UNIT_CISLUNARSETTLER'].list('PrereqOrBuildings') and cats(BYT['BUILDING_SPACE_STATION']['e']) == ['EARTH'],
    'settlers can be trained on Earth (Space Station)')
chk('BUILDING_EFFECT_LAUNCH_SITE' in S_['UNIT_MAGSAIL_WORKER'].list('PrereqOrBuildings') and cats(BYT['BUILDING_EFFECT_LAUNCH_SITE']['e']) == ['EARTH'],
    'worker ships can be trained on Earth (launch site)')
DLL_UNIT = os.path.join(S, 'mapfix', 'c2c_src', 'at_2024_09', 'CvUnit.cpp')
if os.path.isfile(DLL_UNIT):
    du = open(DLL_UNIT, encoding='utf-8', errors='replace').read()
    chk('if (!bValid && !canMoveImpassable())' in du and 'pPlot->isWater() && !canMoveAllTerrain()' in du, 'DLL: impassable plots and water stop units without those flags')
# Titan shore buildings
kp = bld('FB5_KRAKEN_MARE_PORT')
sp = bld('FB5_TITAN_SHORELINE_PROMENADE')
eq(terr_gate(kp), ['TERRAIN_METHANE_OCEAN'], 'Kraken Mare Port needs a methane sea')
eq(terr_gate(sp), ['TERRAIN_METHANE_OCEAN'], 'Shoreline Promenade needs a methane sea')
eq(lst(sp, 'PrereqInCityBuildings'), ['BUILDING_FB5_KRAKEN_MARE_PORT'], 'Shoreline Promenade needs the Port')
eq(kp.get('iTradeRoutes'), '2', 'Kraken Mare Port trade routes')
eq(cats(kp) + cats(sp), ['TITANIC', 'TITANIC'], 'both are Titan buildings')
chk('"TERRAIN_METHANE_OCEAN"' in SOL_SCRIPT and 'METHANE_SEAS' in SOL_SCRIPT and re.search(r'^MAX_METHANE = [23]$', SOL_SCRIPT, re.M), 'the map gives Titan a few small methane seas')
# setup advice: Time and Scientific
eq(VICT['VICTORY_TIME'].get('bEndScore'), '1', 'Time victory ends the game by score')
DLL_GAME = os.path.join(S, 'mapfix', 'c2c_src', 'at_2024_09', 'CvGame.cpp')
if os.path.isfile(DLL_GAME):
    dg = open(DLL_GAME, encoding='utf-8', errors='replace').read()
    chk('isEndScore() || GC.getVictoryInfo((VictoryTypes)iI).isTotalVictory()))' in dg and 'setMaxTurns(getEstimateEndTurn() - getGameTurn());' in dg,
        'DLL: a turn limit is set only when Time or Mastery is enabled')
ag = bld('ASCENSION_GATE')
eq(ag.get('VictoryPrereq'), 'VICTORY_SCIENTIFIC', 'Ascension Gate belongs to the Scientific victory')
sci = [r_['t'] for r_ in rows if r_['e'].el('VictoryThresholds') is not None and 'VICTORY_SCIENTIFIC' in etree.tostring(r_['e'].el('VictoryThresholds'), encoding='unicode')]
eq(sci, ['BUILDING_ASCENSION_GATE'], 'the Scientific victory is decided by the Ascension Gate alone')
sv = VICT['VICTORY_SCIENTIFIC']
chk(all(sv.get(k) in (None, '0', 'NONE') for k in ('bTargetScore', 'bEndScore', 'bConquest', 'bDiploVote', 'iPopulationPercentLead', 'iLandPercent', 'iReligionPercent',
                                                   'CityCulture', 'iNumCultureCities', 'iTotalCultureRatio')), 'Scientific victory has no other condition')
dead_need = [b_ for b_ in amount(ag) if not BYT[b_]['live']]
chk(len(dead_need) >= 1, 'the Ascension Gate needs buildings that cannot be built (%s)' % dead_need)
for b_ in dead_need:
    td_ = techs.get(BYT[b_]['pt'], {})
    chk(not td_.get('enabled'), '%s sits on a disabled technology (%s)' % (b_, BYT[b_]['pt']))
    chk(not any(b_ in lst(r_['e'], 'FreeBuilding') or r_['e'].get('FreeBuilding') == b_ for r_ in rows if r_['live']), '%s is not handed out free by a live building' % b_)
if dead_need:
    NOTES.append('Scientific victory is unwinnable in the live XML: BUILDING_ASCENSION_GATE needs %s (reported to the coordinator)' % ', '.join(dead_need))
# map size and the coordinator's staleness test for the Sol 12 page (tools/apply_sol12.py --if-stale)
std = [(int(a_), int(b_)) for ws_, num_, a_, b_ in GRIDS if ws_ == 'STANDARD'][0]
ratio_std = 16.0 * std[0] * std[1] / (16 * int(WORLD['WORLDSIZE_STANDARD'].get('iGridWidth')) * int(WORLD['WORLDSIZE_STANDARD'].get('iGridHeight')))
# 2026-11-17 (r10-tools): the Sol ladder was rescaled (Gigantic 176 x 176 plots; mapfix/v2/CHANGES.md) - was 3.5 ... 4.0
chk(2.3 <= ratio_std < 2.7, 'a Standard Sol map has about two and a half times the plots of an ordinary Standard map (%.2f)' % ratio_std)
b12 = BODY['SOL_MAP']
chk(all(w_ in b12 for w_ in ('Uranus', 'Neptune', 'Triton', 'Umbriel')) and 'dice' not in b12 and 'no space features' not in b12,
    'Sol 12 passes the staleness test of tools/apply_sol12.py --if-stale (the coordinator leaves the page alone)')
chk('"Sol body terrain"' in SOL_SCRIPT and 'quota(mix, len(lPlots))' in SOL_SCRIPT, 'body terrain: fixed shares, random pattern')
for ft_, terr_ in (('FEATURE_ASTEROIDS', 'TERRAIN_INNER_SOLAR_SYSTEM'), ('FEATURE_PLANETARY_RING', 'TERRAIN_OUTER_SOLAR_SYSTEM'), ('FEATURE_SMALL_MOON', 'TERRAIN_OUTER_SOLAR_SYSTEM'),
                   ('FEATURE_OORT_CLOUD', 'TERRAIN_TRANSNEPTUNIAN_SPACE'), ('FEATURE_SEDNOID', 'TERRAIN_TRANSNEPTUNIAN_SPACE'), ('FEATURE_CRATER_SMALL', 'TERRAIN_LUNAR_REGOLITH')):
    fe_ = FEAT.get(ft_)
    chk(fe_ is not None and terr_ in etree.tostring(fe_.el('TerrainBooleans'), encoding='unicode'), '%s may stand on %s, where the script puts it' % (ft_, terr_))
# Mars: the terrains no city can stand on never become foundable on this map (no water, no rivers off Earth)
for t_ in ('MARTIAN_ICE', 'MARTIAN_DESERT', 'MARTIAN_DUNES'):
    chk(TERR['TERRAIN_' + t_].get('bFoundCoast') == '1' or TERR['TERRAIN_' + t_].get('bFoundFreshWater') == '1', 'TERRAIN_%s is foundable only beside water' % t_)
chk('setNOfRiver(False' in SOL_SCRIPT and 'for i in geo.earthPlots:' in SOL_SCRIPT, 'no rivers or lakes outside Earth, so those Martian terrains stay closed')
# every body and every kind of open space can hold a city (Sol 03, Sol 08, hint 7); the Sun cannot
for t_ in JS + ['TITAN', 'INNER_SOLAR_SYSTEM', 'OUTER_SOLAR_SYSTEM', 'TRANSNEPTUNIAN_SPACE', 'CISLUNAR_SPACE', 'LUNAR_REGOLITH', 'LUNAR_MARE', 'LUNAR_HIGHLAND',
                'VENUS', 'VENUS_LOWLANDS', 'VENUS_HIGHLANDS']:
    eq(TERR['TERRAIN_' + t_].get('bFound'), '1', 'a city can be founded on TERRAIN_' + t_)
chk(TERR['TERRAIN_SUN'].get('bFound') in (None, '0'), 'no city on the Sun')
# Venus: "colonies begin in the clouds; surface cities and factories come later"
core_x = techs[bld('SPACE_COLONY_VENUS').get('PrereqTech')]['x']
for t_ in ('VENUS_SURFACE_CITY', 'VENUS_SURFACE_FACTORY'):
    x_ = techs[bld(t_).get('PrereqTech')]['x']
    chk(cats(BYT['BUILDING_' + t_]['e']) == ['VENUSIAN'] and x_ >= core_x + 10 and era(bld(t_).get('PrereqTech')) == 'TRANSHUMAN',
        '%s comes an era after the Venus core (x%d against x%d)' % (t_, x_, core_x))
for t_ in ('FB4_AEROSTAT_ENVELOPE_WORKS', 'FB4_VENUS_AEROSOL_SEPARATOR', 'FB4_CLOUDPORT_FERRY_TERMINUS'):
    chk(techs[bld(t_).get('PrereqTech')]['x'] < techs[bld('VENUS_SURFACE_CITY').get('PrereqTech')]['x'], '%s (cloud-level building) comes before the surface city' % t_)

# ================================================================== report
print('assertions passed: %d   FAILED: %d' % (N_OK[0], len(FAILS)))
for f in FAILS:
    print('  FAIL  ' + f)
print('link kinds:', dict(kinds_seen), ' total links:', sum(kinds_seen.values()))
odd = [(n, t, x, en) for (n, t, x, en) in link_report if en and x.lower().replace("'", '') not in (en.lower().replace("'", ''),)]
print('links whose text differs from the target\'s English name (review by eye): %d' % len(odd))
for n, t, x, en in odd:
    print('   %-18s %-45s "%s"  ->  %s' % (n, t, x, en))
for n in NOTES:
    print('note:', n)
sys.exit(1 if FAILS else 0)
