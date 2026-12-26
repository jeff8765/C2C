# python info.py bonus REGEX...      -> bonuses (Type, TechReveal, TechCityTrade, class) + which live buildings give them free
# python info.py types FILEKEY       -> list all Types in a given info file (unitcombat, specialist, terrain, feature, property)
# python info.py producers BONUS_X   -> live buildings with ExtraFreeBonuses of that bonus
import sys, os, re, glob, csv
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
X = os.path.join(MOD, 'Assets', 'XML')
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
def child(e, name):
    for c in e:
        if ln(c) == name:
            return (c.text or '').strip()
    return ''
cmd = sys.argv[1]
args = sys.argv[2:]
if cmd == 'bonus':
    import json, pickle
    R = pickle.load(open(os.path.join(HERE, 'refs.pkl'), 'rb'))
    techs = R['techs']
    bon = {}
    for f in glob.glob(os.path.join(X, 'Terrain', '*BonusInfos.xml')):
        for b in parse(f).iter():
            if ln(b) == 'BonusInfo':
                t = child(b, 'Type')
                bon[t] = (child(b, 'TechReveal'), child(b, 'TechCityTrade'), child(b, 'BonusClassType'), os.path.basename(f).replace('_CIV4BonusInfos.xml', '').replace('CIV4BonusInfos.xml', 'core'), child(b, 'iConstAppearance'))
    import show
    d = show.load()
    rows = {r['Type']: r for r in csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t')}
    prod = {}
    for t, (f, line, lines) in d.items():
        if t not in rows:
            continue
        for l in lines:
            if l.startswith('ExtraFreeBonuses: '):
                for m in re.finditer(r'FreeBonus=(BONUS_[A-Z0-9_]+)', l):
                    prod.setdefault(m.group(1), []).append((int(rows[t]['EffGridX'] or -1), t))
    for a in args:
        rx = re.compile(a)
        for t in sorted(bon):
            if rx.search(t):
                tr, tc, cls, f, app = bon[t]
                xr = techs.get(tr, {}).get('x', '-')
                xc = techs.get(tc, {}).get('x', '-')
                p = sorted(prod.get(t, []))
                ps = ', '.join('%s(x%d)' % (b.replace('BUILDING_', ''), x) for x, b in p[:4]) + (' ... +%d' % (len(p) - 4) if len(p) > 4 else '')
                print('%-28s reveal=%s(x%s) trade=%s(x%s) %s [%s] map=%s | made by: %s' % (t, tr.replace('TECH_', ''), xr, tc.replace('TECH_', ''), xc, cls.replace('BONUSCLASS_', ''), f, 'yes' if app not in ('', '0') else 'no', ps))
elif cmd == 'types':
    key = args[0]
    files = {
        'unitcombat': [os.path.join(X, 'Units', 'CIV4UnitCombatInfos.xml')],
        'specialist': [os.path.join(X, 'GameInfo', 'CIV4SpecialistInfos.xml')],
        'terrain': [os.path.join(X, 'Terrain', 'CIV4TerrainInfos.xml')],
        'feature': [os.path.join(X, 'Terrain', 'CIV4FeatureInfos.xml')],
        'property': [os.path.join(X, 'GameInfo', 'CIV4PropertyInfos.xml')],
    }[key]
    for f in files:
        out = []
        for e in parse(f).iter():
            if ln(e) and ln(e).endswith('Info') and child(e, 'Type'):
                out.append(child(e, 'Type'))
        print(key, len(out))
        print(', '.join(out))
