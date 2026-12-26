# -*- coding: utf-8 -*-
# READ-ONLY model of the LIVE game for round 9: which city kind can build which building (engine rules of
# CvCity::isValidBuildingLocation / isMapCategory / in-city prerequisites). Import it; it builds on import (~15 s).
import sys, os, collections, json, io
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
OUT = os.path.dirname(os.path.abspath(__file__))  # module folder
sys.path.insert(0, os.path.join(HZ, 'survey'))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import c2c_model as M, build_names_r7 as BN

text, _s, _c, _tf, _n = M.load_gametext()
leaves, disabled = M.module_leaf_dirs('listed')
recs = collections.OrderedDict()
BN.scan(BN.core_files(), lambda p: 'core', recs, True)
for d in leaves:
    BN.scan(BN.module_files(d), lambda p: 'module:' + BN.top_module(p), recs, True)


def T(r, tag, d=''):
    e = r.tags.get(tag)
    return (M.txt(e) or d) if e is not None else d


def leafs(r, tag, name=None):
    """texts of all leaf descendants (optionally only those with a given local name)"""
    e = r.tags.get(tag)
    out = []
    if e is None:
        return out
    for c in e.iter():
        if c is e or len(c):
            continue
        if name and M.ln(c) != name:
            continue
        v = (c.text or '').strip()
        if v:
            out.append(v)
    return out


def flagged(r, tag, typetag, flagtag):
    """[Type] of sub-entries whose flag is 1"""
    e = r.tags.get(tag)
    out = []
    if e is None:
        return out
    for sub in e:
        if not isinstance(sub.tag, str):
            continue
        ty = fl = None
        for c in sub:
            n = M.ln(c)
            if n == typetag:
                ty = (c.text or '').strip()
            elif n == flagtag:
                fl = (c.text or '').strip()
        if ty and fl == '1':
            out.append(ty)
    return out


def name_of(r):
    v = text.get(T(r, 'Description'))
    return M.clean_name(v) if v else r.type


def by(kind):
    return collections.OrderedDict((t, r) for (k, t), r in recs.items() if k == kind)


eras = list(by('era'))
ERA_NAME = {'C2C_ERA_PREHISTORIC': 'Prehistoric', 'C2C_ERA_ANCIENT': 'Ancient', 'C2C_ERA_CLASSICAL': 'Classical',
            'C2C_ERA_MEDIEVAL': 'Medieval', 'C2C_ERA_RENAISSANCE': 'Renaissance', 'C2C_ERA_INDUSTRIAL': 'Industrial',
            'C2C_ERA_ATOMIC': 'Atomic', 'C2C_ERA_INFORMATION': 'Information', 'C2C_ERA_NANOTECH': 'Nanotech',
            'C2C_ERA_TRANSHUMAN': 'Transhuman', 'C2C_ERA_GALACTIC': 'Stellar'}
techs = {}
for t, r in by('tech').items():
    techs[t] = dict(era=T(r, 'Era'), dead=(T(r, 'bDisable') == '1' or t == 'TECH_DUMMY'), x=int(T(r, 'iGridX', '0') or 0),
                    origin=r.origin)

terr_cats = {}
for t, r in by('terrain').items():
    terr_cats[t] = set(leafs(r, 'MapCategoryTypes'))

# ---- city types: (plot categories, terrains that can be in the city's reach)
EARTH_T = set(t for t, c in terr_cats.items() if 'MAPCATEGORY_EARTH' in c) | {'TERRAIN_PEAK', 'TERRAIN_HILL'}
CIS_T = {'TERRAIN_ORBIT', 'TERRAIN_CISLUNAR_SPACE'}
OPEN_T = {'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE'}
SOL_T = set(t for t, c in terr_cats.items() if 'MAPCATEGORY_SOLAR_SYSTEM' in c)
LUNAR_T = set(t for t, c in terr_cats.items() if 'MAPCATEGORY_LUNAR' in c)
MARS_T = set(t for t, c in terr_cats.items() if 'MAPCATEGORY_MARTIAN' in c)
CITY = collections.OrderedDict([
    ('earth', dict(cats={'MAPCATEGORY_EARTH'}, terr=EARTH_T, water=True)),
    ('cislunar', dict(cats={'MAPCATEGORY_CISLUNAR'}, terr=CIS_T, water=False)),
    ('deep_open', dict(cats={'MAPCATEGORY_SOLAR_SYSTEM'}, terr=OPEN_T, water=False)),
    ('deep_any', dict(cats={'MAPCATEGORY_SOLAR_SYSTEM'}, terr=SOL_T, water=False)),   # some body in reach (upper bound)
    ('lunar', dict(cats={'MAPCATEGORY_LUNAR'}, terr=LUNAR_T, water=False)),
    ('mars', dict(cats={'MAPCATEGORY_MARTIAN'}, terr=MARS_T, water=False)),
])

bonus_terr = {}
for t, r in by('bonus').items():
    bonus_terr[t] = set(flagged(r, 'TerrainBooleans', 'TerrainType', 'bTerrain')) | \
        set(flagged(r, 'FeatureTerrainBooleans', 'TerrainType', 'bTerrain'))
bonus_cats = dict((t, set(leafs(r, 'MapCategoryTypes'))) for t, r in by('bonus').items())
feat_terr = dict((t, set(flagged(r, 'TerrainBooleans', 'TerrainType', 'bTerrain'))) for t, r in by('feature').items())
imp_terr = dict((t, set(flagged(r, 'TerrainMakesValids', 'TerrainType', 'bMakesValid'))) for t, r in by('improvement').items())

R3 = set('OH OW OP OT OU OE OG'.split())
R4 = set('QF QC QP QA QH QZ QG'.split())
R5 = set('SR SA SB SG'.split())
R7 = set('TX TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TV TI TR ZA ZB ZC TY'.split())
R8 = set(('CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB '
          'MC MD MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA KY').split())
R6_GUESS = set()


def source_of(r):
    if r.origin == 'core':
        return 'core'
    if r.origin == 'module:Horizons':
        b = r.batch
        if b in R3:
            return 'HZ r3 Orbitals'
        if b in R4:
            return 'HZ r4'
        if b in R5:
            return 'HZ r5'
        if b in R7:
            return 'HZ r7 Tapestry'
        if b in R8:
            return 'HZ r8 Crescendo'
        R6_GUESS.add(b)
        return 'HZ r1-2/6'
    if 'FutureBuildings' in r.origin:
        return 'FutureBuildings'
    return 'other modules'


B = by('building')
info = {}
for t, r in B.items():
    pt = T(r, 'PrereqTech')
    if pt in ('NONE', ''):
        pt = ''
    ands = leafs(r, 'TechTypes')
    alltech = [x for x in [pt] + ands if x]
    dead = any((x not in techs) or techs[x]['dead'] for x in alltech)
    ei = max([eras.index(techs[x]['era']) for x in alltech if x in techs and techs[x]['era'] in eras] or [-1])
    try:
        cost = int(T(r, 'iCost', '0') or 0)
    except ValueError:
        cost = 0
    cls = 'WW' if T(r, 'iMaxGlobalInstances') == '1' else ('NW' if T(r, 'iMaxPlayerInstances') == '1' else 'REG')
    ob = T(r, 'ObsoleteTech')
    vic = []
    v1 = T(r, 'VicinityBonus')
    if v1 and v1 != 'NONE':
        vic.append([v1])
    v2 = T(r, 'RawVicinityBonus')
    if v2 and v2 != 'NONE':
        vic.append([v2])
    for tg in ('PrereqVicinityBonuses', 'PrereqRawVicinityBonuses'):
        l = leafs(r, tg)
        if l:
            vic.append(l)
    info[t] = dict(
        r=r, tech=pt, era=ei, dead=dead, cost=cost, cls=cls, auto=T(r, 'bAutoBuild') == '1',
        cats=set(leafs(r, 'MapCategoryTypes')),
        or_terr=flagged(r, 'PrereqOrTerrain', 'TerrainType', 'bPrereqTerrain'),
        and_terr=flagged(r, 'PrereqAndTerrain', 'TerrainType', 'bPrereqTerrain'),
        or_feat=flagged(r, 'PrereqOrFeature', 'FeatureType', 'bPrereqFeature'),
        or_imp=leafs(r, 'PrereqOrImprovement'),
        water=T(r, 'bWater') == '1', river=T(r, 'bRiver') == '1', fresh=T(r, 'bFreshWater') == '1',
        and_b=leafs(r, 'PrereqInCityBuildings'), or_b=leafs(r, 'PrereqOrBuildings'), vic=vic,
        obsolete=ob if ob and ob != 'NONE' else '', src=source_of(r),
        religion=bool(T(r, 'PrereqReligion') not in ('', 'NONE') or T(r, 'ReligionType') not in ('', 'NONE')),
        corp=bool(T(r, 'PrereqCorporation') not in ('', 'NONE')),
    )


def local_ok(i, c):
    """everything except in-city building prerequisites"""
    if i['cats'] and not (i['cats'] & c['cats']):
        return False
    if i['or_terr'] and not (set(i['or_terr']) & c['terr']):
        return False
    if i['and_terr'] and not set(i['and_terr']) <= c['terr']:
        return False
    if (i['water'] or i['river'] or i['fresh']) and not c['water']:
        return False
    if i['or_feat'] and not any(feat_terr.get(f, set()) & c['terr'] for f in i['or_feat']):
        return False
    if i['or_imp'] and not any((imp_terr.get(m, set()) & c['terr']) for m in i['or_imp']):
        return False
    for group in i['vic']:
        if not any((bonus_terr.get(b, set()) & c['terr']) and
                   (not bonus_cats.get(b) or (bonus_cats[b] & c['cats'])) for b in group):
            return False
    return True


def city_set(cname):
    """buildings that can stand in such a city: fixed point over in-city prerequisites (granted buildings count)"""
    c = CITY[cname]
    cand = set(t for t, i in info.items() if not i['dead'] and local_ok(i, c))
    changed = True
    while changed:
        changed = False
        for t in list(cand):
            i = info[t]
            if any(b not in cand for b in i['and_b'] if b in info) or \
               (i['or_b'] and not any(b in cand for b in i['or_b'] if b in info) and any(b in info for b in i['or_b'])):
                cand.discard(t)
                changed = True
    return cand


can = dict((c, city_set(c)) for c in CITY)


def buildable(t):
    """player-built: has a cost, is not an auto building, its technologies are live"""
    return info[t]['cost'] > 0 and not info[t]['auto'] and not info[t]['dead']


live = [t for t in info if buildable(t)]
cols = list(CITY)
