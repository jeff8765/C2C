# usage: python units.py OUTFILE UNIT [UNIT...]   -> key facts for units (live, comments removed)
import os, io, sys, glob, json
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
W = os.path.join(S, "staging", "HT", "work")
CACHE = os.path.join(W, "units.json")
KEEP = ['Combat', 'SubCombatTypes', 'Domain', 'PrereqTech', 'TechTypes', 'BonusType', 'PrereqBonuses', 'PrereqAndBuildings', 'PrereqOrBuildings', 'iCost', 'iCombat', 'iAirCombat', 'iAirRange', 'Special', 'DefaultUnitAI',
        'UnitClassUpgrades', 'UnitUpgrades', 'ObsoleteTech', 'bRequireStateReligion', 'MapCategoryTypes', 'iMoves', 'Description', 'ForceObsoleteTech']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def flat(el):
    ch = [c for c in el if ln(c)]
    if not ch:
        return (el.text or '').strip()
    return '(' + ' '.join(flat(c) for c in ch) + ')'


def build():
    U = {}
    files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml'))
    for base, dirs, fs in os.walk(os.path.join(MOD, 'Assets', 'Modules')):
        for f in fs:
            if f.lower().endswith('civ4unitinfos.xml'):
                files.append(os.path.join(base, f))
    for p in files:
        try:
            root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        except Exception as e:
            print('fail', p, e)
            continue
        for el in root.iter():
            if ln(el) != 'UnitInfo':
                continue
            d = {}
            t = None
            for c in el:
                n = ln(c)
                if n == 'Type':
                    t = (c.text or '').strip()
                elif n in KEEP:
                    d[n] = flat(c)
            if t:
                d['_file'] = os.path.relpath(p, MOD)
                U.setdefault(t, []).append(d)
    json.dump(U, io.open(CACHE, 'w', encoding='utf-8'))
    return U


U = json.load(io.open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else build()
argv = sys.argv[1:]
out = io.open(os.path.join(W, argv[0]), 'w', encoding='utf-8')
names = argv[1:]
if names and names[0] == '--combat':
    # list all units having a given combat / subcombat
    want = names[1]
    for t, lst in sorted(U.items()):
        d = lst[-1]
        if d.get('Combat') == want or want in d.get('SubCombatTypes', ''):
            out.write('%s  tech=%s combat=%s domain=%s bonus=%s file=%s\n' % (t, d.get('PrereqTech'), d.get('Combat'), d.get('Domain'), d.get('BonusType'), d.get('_file')))
else:
    for n in names:
        if not n.startswith('UNIT_'):
            n = 'UNIT_' + n
        for d in U.get(n, [{'_file': 'NOT FOUND'}]):
            out.write('\n# %s\n' % n)
            for k in KEEP + ['_file']:
                if k in d:
                    out.write('   %s = %s\n' % (k, d[k]))
out.close()
print('ok', len(U))
