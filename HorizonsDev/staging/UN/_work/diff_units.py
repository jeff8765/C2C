# -*- coding: utf-8 -*-
"""Read-only: tag-by-tag comparison of each staged UN unit / art define with the live entry it was cloned from; plus text word counts."""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
UN = os.path.abspath(os.path.join(HERE, '..'))
S = os.path.abspath(os.path.join(UN, '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
ART = json.load(open(os.path.join(S, 'tools', 'art_catalog.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()


def flat(el):
    if len(el) == 0:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (ln(c), flat(c)) for c in el if ln(c)) + '}'


def load(files, kind):
    d = collections.OrderedDict()
    for p in files:
        root = parse(p)
        for e in root.iter():
            if ln(e) == kind:
                t = None
                for c in e:
                    if ln(c) == 'Type':
                        t = (c.text or '').strip()
                if t not in d:
                    d[t] = collections.OrderedDict((ln(c), flat(c)) for c in e if ln(c))
    return d


live_units = load([os.path.join(MOD, f) for f in R['kinds']['UnitInfo']['files']], 'UnitInfo')
live_arts = load([os.path.join(MOD, f) for f in R['kinds']['UnitArtInfo']['files']], 'UnitArtInfo')
my_units = load([os.path.join(UN, 'Modules', 'Horizons', 'Horizons_UN_CIV4UnitInfos.xml')], 'UnitInfo')
my_arts = load([os.path.join(UN, 'Modules', 'Horizons', 'Horizons_UN_CIV4ArtDefines_Unit.xml')], 'UnitArtInfo')


def short(s, n=150):
    s = s.replace('UNITCOMBAT_', '').replace('MAPCATEGORY_', '').replace('SubCombatType=', '').replace('MapCategoryType=', '').replace('BuildingType=BUILDING_', '')
    return s if len(s) <= n else s[:n] + '...'


def diff(mine, src, label):
    print('  vs %s:' % label)
    same = [k for k in mine if k in src and mine[k] == src[k]]
    print('     identical tags (%d): %s' % (len(same), ' '.join(same)))
    for k in mine:
        if k in src and mine[k] != src[k]:
            print('     CHANGED %-22s %s  ->  %s' % (k, short(src[k]), short(mine[k])))
    for k in mine:
        if k not in src:
            print('     ADDED   %-22s %s' % (k, short(mine[k])))
    for k in src:
        if k not in mine:
            print('     DROPPED %-22s %s' % (k, short(src[k])))


PAIRS = [
    ('UNIT_HZ_CARGO_TUG', ['UNIT_FREIGHT', 'UNIT_CONSTRUCTION_SHIP', 'UNIT_NANOWORKER']),
    ('UNIT_HZ_BULK_FREIGHTER', ['UNIT_FREIGHT', 'UNIT_ONEILLSETTLER']),
    ('UNIT_HZ_TORCH_FREIGHTER', ['UNIT_HZ_BULK_FREIGHTER']),
    ('UNIT_HZ_VOLATILES_TANKER', ['UNIT_FOOD_FREIGHT', 'UNIT_HZ_BULK_FREIGHTER']),
    ('UNIT_HZ_TITAN_INFANTRY', ['UNIT_MARTIAN_INFANTRY']),
    ('UNIT_HZ_SWARM_GUARDIAN', ['UNIT_DEEPSPACE_INFANTRY']),
    ('UNIT_HZ_ASSAULT_LANDER', ['UNIT_ATTACKSHIP', 'UNIT_CISLUNAR_INVADER']),
    ('UNIT_HZ_PATROL_CORVETTE', ['UNIT_ATTACKSHIP']),
]
allu = dict(live_units)
allu.update(my_units)
for mine, srcs in PAIRS:
    print('\n== %s' % mine)
    for s in srcs:
        diff(my_units[mine], allu[s], s)

APAIRS = [
    ('ART_DEF_UNIT_HZ_CARGO_TUG', 'ART_DEF_UNIT_CISLUNAR_WORKER'),
    ('ART_DEF_UNIT_HZ_BULK_FREIGHTER', 'ART_DEF_UNIT_SEEDSHIP'),
    ('ART_DEF_UNIT_HZ_TORCH_FREIGHTER', 'ART_DEF_UNIT_SEEDSHIP'),
    ('ART_DEF_UNIT_HZ_VOLATILES_TANKER', 'ART_DEF_UNIT_CISLUNAR_WORKER'),
    ('ART_DEF_UNIT_HZ_TITAN_INFANTRY', 'ART_DEF_UNIT_AUTOM_INFANTRY'),
    ('ART_DEF_UNIT_HZ_SWARM_GUARDIAN', 'ART_DEF_UNIT_SENTROID_INFANTRY'),
    ('ART_DEF_UNIT_HZ_ASSAULT_LANDER', 'ART_DEF_UNIT_FUSION_TRANSPORT'),
    ('ART_DEF_UNIT_HZ_PATROL_CORVETTE', 'ART_DEF_UNIT_CISLUNAR_WORKER'),
]
print('\n\n######## art defines')
for mine, s in APAIRS:
    print('\n== %s' % mine)
    diff(my_arts[mine], live_arts[s], s)
    print('     element order mine: %s' % ' '.join(my_arts[mine].keys()))
    print('     element order src : %s' % ' '.join(live_arts[s].keys()))
    for k, v in my_arts[mine].items():
        for m in re.findall(r'Art/[A-Za-z0-9_/\.]+', v):
            key = m.lower()
            if not key.startswith('art/interface/buttons/horizons/'):
                print('     file %-62s %s' % (m, ART.get(key, '** MISSING **')))

# every unit references an art define that exists; every art define is referenced
refs = set(re.findall(r'ArtDefineTag=(ART_DEF_[A-Z_0-9]+)', ' '.join(' '.join(u.values()) for u in my_units.values())))
print('\nart defines referenced by units but not defined:', sorted(refs - set(my_arts)))
print('art defines defined but not referenced:', sorted(set(my_arts) - refs))

# live usage of a few values
cnt = collections.Counter()
for t, u in live_units.items():
    if u.get('iAdvancedStartCost') == '-1':
        cnt['iAdvancedStartCost=-1'] += 1
    if u.get('Combat') == 'UNITCOMBAT_TRADE' and 'iCombat' not in u:
        cnt['TRADE without iCombat'] += 1
    if 'iCombat' not in u and 'Capture' in u:
        cnt['Capture without iCombat'] += 1
    if u.get('DefaultUnitAI') == 'UNITAI_MERCHANT' and u.get('iCost', '-1') != '-1':
        cnt['buildable UNITAI_MERCHANT'] += 1
    if 'PrereqOrBuildings' in u and u['PrereqOrBuildings'].count('BuildingType=') >= 6:
        cnt['PrereqOrBuildings with >=6 entries'] += 1
    if 'Help' in u and 'Actions' in u:
        cnt['Help + Actions'] += 1
    if u.get('Domain') == 'DOMAIN_IMMOBILE' and u.get('bOnlyDefensive') == '1':
        cnt['IMMOBILE + bOnlyDefensive'] += 1
    if 'bNoNonTypeProdMods' in u and 'iHurryCostModifier' in u:
        cnt['bNoNonTypeProdMods + iHurryCostModifier'] += 1
print('\nlive precedent counts:', dict(cnt))

# techs
print('\ntechs used:')
for t, u in my_units.items():
    tk = R['techs'][u['PrereqTech']]
    print('  %-26s %-34s %-18s x%-4d %s  cost=%s str=%s moves=%s' % (t, u['PrereqTech'], tk['era'], tk['x'], 'ON' if tk['enabled'] else 'DISABLED', u.get('iCost'), u.get('iCombat'), u.get('iMoves')))

# text
print('\ntext:')
root = parse(os.path.join(UN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UN_CIV4GameText.xml'))
for t in root.iter():
    if ln(t) == 'TEXT':
        tag = en = None
        for c in t:
            if ln(c) == 'Tag':
                tag = c.text
            if ln(c) == 'English':
                en = c.text
        words = len(en.split())
        flag = ''
        if tag.endswith('_PEDIA') and not (60 <= words <= 120):
            flag = '  ** OUT OF RANGE **'
        bad = [ch for ch in en if ord(ch) > 126 or ch in '%<>&']
        print('  %-44s %4d words %s%s' % (tag, words, flag, ('  BAD CHARS %r' % bad) if bad else ''))
