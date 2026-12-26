# -*- coding: ascii -*-
"""Independent cross-checks of the staged HN files (things hz_validate.py does not look at)."""
import csv, json, os, re, sys, statistics
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
S = os.path.dirname(os.path.dirname(OUT))
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
B = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_HN_CIV4BuildingInfos.xml')
T = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_HN_CIV4GameText.xml')
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
C = json.load(open(os.path.join(HERE, 'cache.json'), encoding='utf-8'))
TX = R['techs']


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def kids(e):
    return [c for c in e if ln(c)]


def txt(e):
    return (e.text or '').strip()


problems = []
root = etree.parse(B).getroot()
entries = [e for e in root.iter() if ln(e) == 'BuildingInfo']
troot = etree.parse(T).getroot()
text = {}
for t in troot.iter():
    if ln(t) == 'TEXT':
        k = kids(t)
        assert [ln(x) for x in k] == ['Tag', 'English'], [ln(x) for x in k]
        text[txt(k[0])] = txt(k[1])

# raw byte checks
for p in (B, T):
    raw = open(p, 'rb').read()
    raw.decode('ascii')
    assert b'\t' in raw and b'    <' not in raw, 'indentation must be tabs'
    assert raw.count(b'\r\n') == raw.count(b'\n'), 'mixed line ends in ' + p

# 1. assignment rows
rows = [r for r in csv.reader(open(os.path.join(S, 'content', 'assignments_costed.tsv'), encoding='utf-8'), delimiter='\t') if r and r[0] == 'HN']
assert len(rows) == 18 == len(entries), (len(rows), len(entries))
mine = {}
for e in entries:
    d = dict((ln(c), c) for c in kids(e))
    mine[txt(d['Type'])] = d
for r in rows:
    batch, cls, typ, name, tech, gx, era, cost = r[:8]
    d = mine.get(typ)
    if d is None:
        problems.append('assignment %s missing' % typ)
        continue
    got = (txt(d['PrereqTech']), txt(d['iCost']), text.get('TXT_KEY_' + typ))
    if got != (tech, cost, name):
        problems.append('%s differs from assignment: %r vs %r' % (typ, got, (tech, cost, name)))
    ww = 'iMaxGlobalInstances' in d
    if ww != (cls == 'WW'):
        problems.append('%s class mismatch' % typ)
    if TX[tech]['x'] != int(gx):
        problems.append('%s gridX mismatch' % typ)
    for suffix in ('', '_PEDIA', '_STRATEGY'):
        if ('TXT_KEY_' + typ + suffix) not in text:
            problems.append('%s text %s missing' % (typ, suffix))
if len(text) != 54:
    problems.append('expected 54 text keys, got %d' % len(text))

# 2. prerequisites reachable by column; OR lists need one reachable option
def bx(b):
    if b in mine:
        return TX[txt(mine[b]['PrereqTech'])]['x']
    info = R['buildings'].get(b)
    if info is None:
        return None
    t = info.get('tech')
    return TX[t]['x'] if t in TX else -1          # -1: no tech (effect buildings etc.)


for typ, d in mine.items():
    myx = TX[txt(d['PrereqTech'])]['x']
    for blk in ('PrereqInCityBuildings', 'PrereqAmountBuildings'):
        if blk in d:
            for c in d[blk].iter():
                if ln(c) == 'BuildingType':
                    x = bx(txt(c))
                    info = R['buildings'].get(txt(c), {})
                    if x is None or x > myx:
                        problems.append('%s: %s %s is at x%s, after x%d' % (typ, blk, txt(c), x, myx))
                    if txt(c) not in mine and not info.get('live'):
                        problems.append('%s: %s is not live' % (typ, txt(c)))
                    if txt(c) not in mine and 'MAPCATEGORY_EARTH' not in (info.get('cats') or []):
                        problems.append('%s: %s is not an Earth building' % (typ, txt(c)))
    if 'PrereqOrBuildings' in d:
        xs = [bx(txt(c)) for c in kids(d['PrereqOrBuildings'])]
        if not any(x is not None and x <= myx for x in xs):
            problems.append('%s: no PrereqOrBuildings option by x%d (%s)' % (typ, myx, xs))
    for tag in ('GlobalBuildingExtraCommerces', 'GlobalBuildingProductionModifiers', 'FreeBuilding'):
        if tag in d:
            for c in ([d[tag]] if not len(d[tag]) else d[tag].iter()):
                if ln(c) in ('BuildingType', 'FreeBuilding'):
                    info = R['buildings'].get(txt(c))
                    if not info or not info.get('live') or 'MAPCATEGORY_EARTH' not in (info.get('cats') or []):
                        problems.append('%s: %s target %s not a live Earth building' % (typ, tag, txt(c)))
                    cost = (C.get(txt(c)) or {}).get('tags', {}).get('iCost')
                    print('   %-34s %-34s -> %-38s x%s %s' % (typ.replace('BUILDING_HZ_', ''), tag, txt(c).replace('BUILDING_', ''), bx(txt(c)), cost))
    if 'ObsoleteTech' in d:
        ox = TX[txt(d['ObsoleteTech'])]
        print('   %-34s obsolete %s x%d (own x%d) enabled=%s' % (typ.replace('BUILDING_HZ_', ''), txt(d['ObsoleteTech']), ox['x'], myx, ox['enabled']))
    # positional lists
    for tag, mx in (('CommerceChanges', 4), ('GlobalCommerceModifiers', 4), ('YieldChanges', 3)):
        if tag in d and len(kids(d[tag])) > mx:
            problems.append('%s: %s has too many entries' % (typ, tag))
        if tag in d and txt(kids(d[tag])[-1]) == '0':
            problems.append('%s: %s ends with a zero' % (typ, tag))
    # wonder conventions
    if 'iMaxGlobalInstances' in d:
        for need in ('MovieDefineTag', 'iConquestProb', 'fVisibilityPriority', 'iAsset'):
            if need not in d:
                problems.append('%s: wonder without %s' % (typ, need))
    else:
        for bad in ('MovieDefineTag', 'iMaxPlayerInstances', 'iConquestProb'):
            if bad in d:
                problems.append('%s: ordinary building with %s' % (typ, bad))
    for need in ('Strategy', 'Advisor', 'Flavors', 'iHurryCostModifier', 'iCostSizeModifier', 'iCostCountModifier',
                 'iCostMaterialsModifier', 'iCostComplexityModifier', 'MapCategoryTypes'):
        if need not in d:
            problems.append('%s: missing %s' % (typ, need))
    for bad in ('Help', 'ReligionType', 'PrereqReligion', 'StateReligion', 'bNeedStateReligionInCity', 'EnabledCivilizationTypes',
                'PrereqAndCivics', 'PrereqOrCivics'):
        if bad in d:
            problems.append('%s: forbidden tag %s' % (typ, bad))

# 3. every tag I use: how often do live WW / REG of x80..104 use it (era precedent), and all-time use
print()
used = {}
for typ, d in mine.items():
    cls = 'WW' if 'iMaxGlobalInstances' in d else 'REG'
    for k in d:
        used.setdefault((k, cls), []).append(typ)
for (k, cls), who in sorted(used.items()):
    if k in ('Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'MapCategoryTypes', 'PrereqTech',
             'iCost', 'iMaxGlobalInstances', 'iConquestProb'):
        continue
    era = sum(1 for t, b in C.items() if b['live'] and b['cls'] == cls and 80 <= b['x'] <= 104 and k in b['tags'])
    allc = sum(1 for t, b in C.items() if b['live'] and b['cls'] == cls and k in b['tags'])
    flag = '' if era >= 2 else '   <-- thin era precedent'
    print('   %-3s %-34s mine %2d | live same class x80-104: %3d | all eras: %4d%s' % (cls, k, len(who), era, allc, flag))

# 4. schema: every element name I use must be declared in the buildings schema
schema = open(MOD + '/Assets/XML/Schema/C2C_CIV4BuildingsSchema.xml', encoding='utf-8', errors='replace').read()
declared = set(re.findall(r'<ElementType name="([^"]+)"', schema))
names = set(ln(e) for e in root.iter() if ln(e))
missing = sorted(n for n in names if n not in declared)
print('\nelement names used: %d ; not declared in C2C_CIV4BuildingsSchema.xml: %s' % (len(names), missing))

print('\nPROBLEMS: %d' % len(problems))
for p in problems:
    print('  ' + p)
sys.exit(1 if problems else 0)
