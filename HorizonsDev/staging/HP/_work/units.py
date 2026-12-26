# list units whose PrereqTech (or And techs) is an early tech: type, combat, subcombats, domain, cost, tech
import sys, os, glob, json
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
maxx = int(sys.argv[1]) if len(sys.argv) > 1 else 20
rows = []
for f in sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Units', '*CIV4UnitInfos.xml'))):
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for el in root.iter():
        if ln(el) != 'UnitInfo':
            continue
        d = {}
        for c in el:
            n = ln(c)
            if n is None:
                continue
            if len(c):
                d[n] = [(g.text or '').strip() for g in c.iter() if ln(g) and not len(g)]
            else:
                d[n] = (c.text or '').strip()
        tech = d.get('PrereqTech', '')
        if not tech or tech not in R['techs']:
            continue
        x = R['techs'][tech]['x']
        if x > maxx:
            continue
        if d.get('iCost', '-1') in ('-1', ''):
            continue
        rows.append((x, tech.replace('TECH_', ''), d.get('Type', ''), d.get('Combat', '').replace('UNITCOMBAT_', ''), ','.join(v.replace('UNITCOMBAT_', '') for v in d.get('SubCombatTypes', [])), d.get('Domain', '').replace('DOMAIN_', ''), d.get('iCost', ''), d.get('iCombat', ''), d.get('iMoves', ''), d.get('DefaultUnitAI', '').replace('UNITAI_', ''), os.path.basename(f).replace('_CIV4UnitInfos.xml', '')))
rows.sort()
for r in rows:
    print('\t'.join(str(v) for v in r))
