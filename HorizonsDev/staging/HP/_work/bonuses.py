import sys, os, glob, json
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brief
db = brief.load()
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
# who provides each bonus (ExtraFreeBonuses) among live buildings, earliest tech x
prov = {}
for t, (f, kids) in db.items():
    b = R['buildings'].get(t)
    if not b or not b.get('live'):
        continue
    tech = b.get('tech')
    x = R['techs'].get(tech, {}).get('x', 999) if tech else 999
    for k in kids:
        if k[0] == 'ExtraFreeBonuses':
            for efb in k[1]:
                bn = [v[1] for v in efb[1] if v[0] == 'FreeBonus']
                if bn:
                    prov.setdefault(bn[0], []).append((x, t.replace('BUILDING_', '')))
maxx = int(sys.argv[1]) if len(sys.argv) > 1 else 20
rows = []
for f in sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*CIV4BonusInfos.xml'))):
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for el in root.iter():
        if ln(el) != 'BonusInfo':
            continue
        d = {}
        for c in el:
            n = ln(c)
            if n and not len(c):
                d[n] = (c.text or '').strip()
        tr, tt = d.get('TechReveal', ''), d.get('TechCityTrade', '')
        xr = R['techs'].get(tr, {}).get('x', 0) if tr else 0
        xt = R['techs'].get(tt, {}).get('x', 0) if tt else 0
        x = max(xr, xt)
        p = sorted(prov.get(d.get('Type'), []))
        px = p[0][0] if p else None
        mapres = d.get('iPlacementOrder', '-1') not in ('-1', '') or d.get('iConstAppearance', '0') not in ('0', '')
        if x <= maxx or (px is not None and px <= maxx):
            rows.append((x, d.get('Type', '').replace('BONUS_', ''), d.get('BonusClassType', '').replace('BONUSCLASS_', ''), 'rev:' + tr.replace('TECH_', ''), 'trade:' + tt.replace('TECH_', ''), 'MAP' if mapres else 'made', 'prov: ' + ', '.join('x%s %s' % q for q in p[:4])))
rows.sort()
for r in rows:
    print('\t'.join(str(v) for v in r))
