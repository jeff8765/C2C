# usage: python brief.py TYPE [TYPE ...]   -> one compact paragraph per live building (boilerplate tags dropped)
import sys, os, glob, pickle
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, 'entries.pickle')
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def conv(e):
    ch = [c for c in e if ln(c)]
    if not ch:
        return (ln(e), (e.text or '').strip())
    return (ln(e), [conv(c) for c in ch])
def load():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    db = {}
    files = sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*CIV4BuildingInfos.xml')))
    files += sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*CIV4BuildingInfos.xml'), recursive=True))
    for f in files:
        try:
            root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        except Exception as ex:
            continue
        for el in root.iter():
            if ln(el) != 'BuildingInfo':
                continue
            t = None
            for c in el:
                if ln(c) == 'Type':
                    t = (c.text or '').strip()
                    break
            if t and t not in db:
                db[t] = (os.path.relpath(f, MOD), conv(el)[1])
    pickle.dump(db, open(CACHE, 'wb'))
    return db
DROP = set(['Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'ArtDefineTag', 'MovieDefineTag', 'MapCategoryTypes', 'fVisibilityPriority', 'bCenterInCity', 'Flavors', 'iAsset', 'iPower', 'bNukeImmune', 'iConquestProb', 'ConstructSound', 'Advisor', 'iAIWeight', 'iAdvancedStartCost'])
def flat(node):
    name, val = node
    if isinstance(val, str):
        return '%s=%s' % (name, val)
    if all(isinstance(v[1], str) for v in val):
        names = set(v[0] for v in val)
        if len(names) == 1:
            return '%s[%s]' % (name, ','.join(v[1] for v in val))
        return '%s{%s}' % (name, ' '.join('%s' % v[1] for v in val))
    return '%s{%s}' % (name, '; '.join(flat(v) for v in val))
def brief(t, db, keep_all=False):
    if t not in db:
        return '### %s NOT FOUND' % t
    f, kids = db[t]
    parts = []
    for k in kids:
        if k[0] in DROP and not keep_all:
            continue
        parts.append(flat(k))
    s = ' | '.join(parts)
    for a, b in (('BUILDING_', 'B_'), ('PROPERTYSOURCE_CONSTANT', 'CONST'), ('PropertySourceType', 'pst'), ('PropertyType', 'pt'), ('iAmountPerTurn', 'amt'), ('PropertySource', 'PS'), ('PropertyManipulators', 'PM'), ('SPECIALIST_', 'SP_'), ('UNITCOMBAT_', 'UC_')):
        s = s.replace(a, b)
    return '### %s\n%s' % (t.replace('BUILDING_', ''), s)
if __name__ == '__main__':
    db = load()
    for t in sys.argv[1:]:
        if t.startswith('--'):
            continue
        if not t.startswith('BUILDING_'):
            t = 'BUILDING_' + t
        print(brief(t, db, '--all' in sys.argv))
        print()
