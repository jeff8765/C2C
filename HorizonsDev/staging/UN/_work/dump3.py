# -*- coding: utf-8 -*-
"""Read-only dump #3 for batch UN: unit combat classes, robot art defines, art file checks, live text samples, misc."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
ART = json.load(open(os.path.join(S, 'tools', 'art_catalog.json'), encoding='utf-8'))
out = open(os.path.join(HERE, 'dump3.txt'), 'w', encoding='utf-8')


def P(*a):
    out.write(' '.join(str(x) for x in a) + '\n')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


def kt(el, name, d=None):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return d


def flat(el):
    s = etree.tostring(el, encoding='unicode')
    s = re.sub(r' xmlns(:\w+)?="[^"]*"', '', s)
    return re.sub(r'\s+', ' ', s).strip()


# ---------------------------------------------------------------- unit combat infos
P('==== unit combat infos of interest ====')
WANT = ['UNITCOMBAT_TRADE', 'UNITCOMBAT_SPACE_WORKER', 'UNITCOMBAT_PACIFIST', 'UNITCOMBAT_CIVILIAN', 'UNITCOMBAT_EARLY_SPACESHIP', 'UNITCOMBAT_SOLAR_SAIL_SPACESHIP',
        'UNITCOMBAT_NUCLEAR_SPACESHIP', 'UNITCOMBAT_ANTIMATTER_SPACESHIP', 'UNITCOMBAT_HEALS_AS_SPACECRAFT', 'UNITCOMBAT_SETTLER', 'UNITCOMBAT_ROBOT',
        'UNITCOMBAT_MOTILITY_PILOTING', 'UNITCOMBAT_SPECIES_AI', 'UNITCOMBAT_GROUP_SOLO', 'UNITCOMBAT_SIZE_HUGE', 'UNITCOMBAT_SIZE_GARGANTUAN', 'UNITCOMBAT_QUALITY_MEDIOCRE',
        'UNITCOMBAT_ORBITAL_AIRCRAFT', 'UNITCOMBAT_COMBATANT']
ucdir = os.path.join(MOD, 'Assets', 'XML', 'Units')
uc = {}
for fn in ('CIV4UnitCombatInfos.xml', 'Subdue_Animals_CIV4UnitCombatInfos.xml'):
    root = parse(os.path.join(ucdir, fn))
    for e in root.iter():
        if ln(e) == 'UnitCombatInfo':
            uc[kt(e, 'Type')] = e
for t in WANT:
    if t in uc:
        s = flat(uc[t])
        P('--', t, '(%d chars)' % len(s))
        P('   ', s[:1500])
    else:
        P('--', t, 'NOT FOUND')

# usage counts of spaceship unit combats among live units
P('\n==== who uses the spaceship combat classes (Combat or SubCombat) ====')
ufiles = R['kinds']['UnitInfo']['files']
units = collections.OrderedDict()
for rel in ufiles:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'UnitInfo':
            t = kt(e, 'Type')
            if t not in units:
                units[t] = e
for cls in ('UNITCOMBAT_EARLY_SPACESHIP', 'UNITCOMBAT_SOLAR_SAIL_SPACESHIP', 'UNITCOMBAT_NUCLEAR_SPACESHIP', 'UNITCOMBAT_ANTIMATTER_SPACESHIP', 'UNITCOMBAT_HEALS_AS_SPACECRAFT',
            'UNITCOMBAT_TRADE', 'UNITCOMBAT_PACIFIST'):
    us = []
    for t, e in units.items():
        vals = [kt(e, 'Combat')]
        for c in e:
            if ln(c) == 'SubCombatTypes':
                vals += [(x.text or '').strip() for x in c if ln(x)]
        if cls in vals:
            us.append(t.replace('UNIT_', '') + ('*' if vals[0] == cls else ''))
    P('%-34s x%-4d %s' % (cls, len(us), ', '.join(us[:45])))

# ---------------------------------------------------------------- DOMAIN_IMMOBILE units
P('\n==== DOMAIN_IMMOBILE units ====')
for t, e in units.items():
    if kt(e, 'Domain') == 'DOMAIN_IMMOBILE':
        cats = []
        for c in e:
            if ln(c) == 'MapCategoryTypes':
                cats = [(x.text or '').strip().replace('MAPCATEGORY_', '') for x in c if ln(x)]
        P('  %-34s %-28s cats=%s tech=%s cost=%s str=%s' % (t, kt(e, 'DefaultUnitAI'), ','.join(cats), kt(e, 'PrereqTech'), kt(e, 'iCost'), kt(e, 'iCombat')))

# ---------------------------------------------------------------- robot unit art
P('\n==== robot / late infantry units and their art defines ====')
arts = {}
for rel in R['kinds']['UnitArtInfo']['files']:
    root = parse(os.path.join(MOD, rel))
    for e in root.iter():
        if ln(e) == 'UnitArtInfo':
            arts[kt(e, 'Type')] = e
for t in ('UNIT_SENTROID_INFANTRY', 'UNIT_ANTHROID_INFANTRY', 'UNIT_HITECH_ROBOT', 'UNIT_ROBOT_IMP_GUARD', 'UNIT_ANDROID_INFANTRY', 'UNIT_DROID_INFANTRY', 'UNIT_WARBOT_INFANTRY',
          'UNIT_SENTINEL', 'UNIT_CYBORG', 'UNIT_ASSAULT_DROID', 'UNIT_SIEGE_DROID', 'UNIT_AUTOM_INFANTRY', 'UNIT_DEEPSPACE_INFANTRY', 'UNIT_ASSAULT_MECH', 'UNIT_DROPSHIP',
          'UNIT_MEDEVAC_DROPSHIP', 'UNIT_ORBITAL_FIGHTER'):
    e = units.get(t)
    if e is None:
        P('--', t, 'NOT FOUND')
        continue
    tags = []
    grp = None
    for c in e:
        if ln(c) == 'UnitMeshGroups':
            grp = flat(c)
            for x in c.iter():
                if ln(x) in ('EarlyArtDefineTag', 'LateArtDefineTag', 'MiddleArtDefineTag'):
                    tags.append((x.text or '').strip())
    P('--', t, 'tech', kt(e, 'PrereqTech'), 'str', kt(e, 'iCombat'), 'form', kt(e, 'FormationType'))
    P('    mesh:', grp)
    for a in sorted(set(tags)):
        if a in arts:
            P('    art:', flat(arts[a]))
        else:
            P('    art:', a, 'NOT FOUND')

# ---------------------------------------------------------------- art file existence
P('\n==== art file existence checks ====')
CHECK = '''Art/Units/FinalFrontier_Scout/Scout.nif
Art/Units/FinalFrontier_Scout/Scout.kfm
Art/Units/FinalFrontier_Scout/Scout_FX.nif
Art/Units/FinalFrontier_ColonyShip/ColonyShip.nif
Art/Units/FinalFrontier_ColonyShip/ColonyShip.kfm
Art/Units/FinalFrontier_ColonyShip/ColonyShip_FX.nif
Art/Units/FinalFrontier_StealthShip/StealthShip.nif
Art/Units/FinalFrontier_StealthShip/StealthShip.kfm
Art/Units/FinalFrontier_StealthShip/StealthShip_FX.nif
Art/Units/FinalFrontier_PlanetaryDefense/PlanetaryDefense.nif
Art/Units/FinalFrontier_PlanetaryDefense/PlanetaryDefense.kfm
Art/Units/FinalFrontier_PlanetaryDefense/PlanetaryDefense_FX.nif
Art/Units/FinalFrontier_InvasionShip/InvasionShip.nif
Art/Units/FinalFrontier_InvasionShip/InvasionShip.kfm
Art/Units/FinalFrontier_InvasionShip/InvasionShip_FX.nif
Art/Units/FinalFrontier_Carrier/Carrier.nif
Art/Units/FinalFrontier_Carrier/Carrier.kfm
Art/Units/FinalFrontier_Carrier/Carrier_FX.nif
Art/Units/FinalFrontier_Fighter/Fighter.nif
Art/Units/FinalFrontier_Fighter/Fighter.kfm
Art/Units/FinalFrontier_Fighter/Fighter_FX.nif
Art/Units/Seedship/ColonyShip.nif
Art/Units/Seedship/ColonyShip.kfm
Art/Units/AutomInfantry/protectron.nif
Art/Units/AutomInfantry/commando.kfm
Art/Units/01_UnitShadows/UnitShadow.nif
Art/Units/01_UnitShadows/FighterShadow.nif
Art/Units/01_UnitShadows/TransportShadow.nif
Art/Units/01_UnitShadows/BattleshipShadow.nif
Art/Units/01_UnitShadows/IroncladShadow.nif
Art/Units/01_UnitShadows/GunshipShadow.nif
Art/Units/01_UnitShadows/WorkboatShadow.nif
Art/Units/01_UnitShadows/CarrierShadow.nif
Art/Units/scifi/medevacdropship/gunship_fx.nif
Art/Units/Gunship/GunShip.kfm'''.split('\n')
for c in CHECK:
    k = c.strip().lower()
    P('  %-66s %s' % (c, ART.get(k, 'MISSING')))
P('\n-- non-animation files in candidate model dirs (textures etc.) --')
for d in ('art/units/finalfrontier_scout/', 'art/units/finalfrontier_colonyship/', 'art/units/finalfrontier_stealthship/', 'art/units/finalfrontier_planetarydefense/',
          'art/units/finalfrontier_invasionship/', 'art/units/finalfrontier_carrier/', 'art/units/seedship/', 'art/units/autominfantry/'):
    ks = sorted(k for k in ART if k.startswith(d) and k.count('/') == d.count('/'))
    kf = [k for k in ks if k.endswith('.kf')]
    other = [k[len(d):] + '(' + ART[k] + ')' for k in ks if not k.endswith('.kf')]
    P('  ', d, ' kf files:', len(kf))
    P('       ', ', '.join(other))

# ---------------------------------------------------------------- audio / misc identifiers
P('\n==== identifier checks in refs types ====')
T = set(R['types'])
for v in ('AS3D_UN_SPACESHIP_FORTIFY', 'AS3D_UN_FF_FIGHTER_PATROL', 'AS2D_UNIT_BUILD_UNIT', 'AS2D_UNIT_BUILD_UNIQUE_UNIT', 'MISSION_HURRY_PRODUCTION_CARAVAN',
          'OUTCOME_HURRY_PRODUCTION_CARAVAN', 'ADAPT_BUILDING_AND_UNIT_COSTS', 'UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_EXPLORE', 'FLAVOR_GOLD', 'FLAVOR_PRODUCTION',
          'FLAVOR_GROWTH', 'PROMOTION_BLITZ', 'FORMATION_TYPE_DEFAULT', 'FORMATION_TYPE_RANGED', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_JOVIAN', 'ADVISOR_GROWTH',
          'UNITAI_ATTACK_CITY', 'UNITAI_CITY_DEFENSE', 'UNITAI_ATTACK', 'UNITAI_COUNTER', 'UNITAI_RESERVE', 'UNITAI_PILLAGE', 'UNITAI_CITY_COUNTER', 'DOMAIN_IMMOBILE'):
    uv = R['kinds']['UnitInfo']['values']
    P('  %-40s types=%s unitvalues=%s' % (v, v in T, v in uv))

# ---------------------------------------------------------------- text samples
P('\n==== live text samples ====')
tfile = os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Pepper2000', 'P2K_CIV4GameText.xml')
P('P2K text file exists:', os.path.exists(tfile))
texts = {}
gt = os.path.join(MOD, 'Assets', 'XML', 'GameText')
for base, dirs, files in os.walk(gt):
    for f in files:
        if not f.lower().endswith('.xml'):
            continue
        try:
            root = parse(os.path.join(base, f))
        except Exception as ex:
            continue
        for t in root.iter():
            if ln(t) == 'TEXT':
                tag = kt(t, 'Tag')
                if tag and (tag.startswith('TXT_KEY_UNIT_') or tag.startswith('TXT_KEY_CONCEPT_FREIGHT') or tag.startswith('TXT_KEY_MISSION_HURRY') or tag.startswith('TXT_KEY_OUTCOME_HURRY')):
                    en = None
                    for c in t:
                        if ln(c) == 'English':
                            en = (c.text or '').strip()
                            for cc in c:
                                if ln(cc) == 'Text':
                                    en = (cc.text or '').strip()
                    texts[tag] = (en, os.path.relpath(os.path.join(base, f), gt))
for k in ('TXT_KEY_UNIT_ATTACKSHIP', 'TXT_KEY_UNIT_ATTACKSHIP_PEDIA', 'TXT_KEY_UNIT_CISLUNAR_INVADER', 'TXT_KEY_UNIT_CISLUNAR_INVADER_PEDIA', 'TXT_KEY_UNIT_MARTIAN_INFANTRY',
          'TXT_KEY_UNIT_MARTIAN_INFANTRY_PEDIA', 'TXT_KEY_UNIT_DEEPSPACE_INFANTRY', 'TXT_KEY_UNIT_DEEPSPACE_INFANTRY_PEDIA', 'TXT_KEY_UNIT_NANOWORKER', 'TXT_KEY_UNIT_NANOWORKER_PEDIA',
          'TXT_KEY_UNIT_SPACEUNIT_HELP', 'TXT_KEY_UNIT_FREIGHT', 'TXT_KEY_UNIT_FOOD_FREIGHT', 'TXT_KEY_CONCEPT_FREIGHT_PEDIA', 'TXT_KEY_MISSION_HURRY_PRODUCTION',
          'TXT_KEY_MISSION_HURRY_PRODUCTION_HELP', 'TXT_KEY_OUTCOME_HURRY_PRODUCTION_CARAVAN', 'TXT_KEY_OUTCOME_HURRY_PRODUCTION_CARAVAN_MESSAGE', 'TXT_KEY_UNIT_PLANETARY_INFANTRY_PEDIA',
          'TXT_KEY_UNIT_TRANSHUMAN_WORK_CREW_PEDIA', 'TXT_KEY_UNIT_ONEILLSETTLER_HELP', 'TXT_KEY_UNIT_MAGSAIL_WORKER_PEDIA'):
    v = texts.get(k)
    P('--', k, '=>', (v[1] if v else None))
    P('    ', (v[0][:700] if v and v[0] else v))
# name collisions
P('\n==== name collision check (existing unit names) ====')
names = collections.defaultdict(list)
for k, (en, f) in texts.items():
    if en and not k.endswith(('_PEDIA', '_STRATEGY', '_HELP')):
        names[re.sub(r'\[[^\]]*\]', '', en).strip().lower()].append(k)
for nm in ('cargo tug', 'bulk freighter', 'torch freighter', 'volatiles tanker', 'titan infantry', 'swarm guardian', 'assault lander', 'patrol corvette'):
    P('  %-20s %s' % (nm, names.get(nm)))
P('units using <Strategy>:', R['kinds']['UnitInfo']['paths'].get('Strategy', 0), ' <Help>:', R['kinds']['UnitInfo']['paths'].get('Help', 0))
out.close()
print('ok')
