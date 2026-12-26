import sys, os, glob, json
from lxml import etree
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
want = set(sys.argv[1:])
files = glob.glob(MOD + '/Assets/XML/Terrain/*BonusInfos.xml') + glob.glob(MOD + '/Assets/Modules/**/*BonusInfos.xml', recursive=True)
for f in files:
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for b in root.iter():
        if ln(b) != 'BonusInfo':
            continue
        d = {}
        for c in b:
            n = ln(c)
            if n in ('Type', 'TechReveal', 'TechCityTrade', 'TechObsolete', 'BonusClassType', 'iHealth', 'iHappiness', 'bPeaks'):
                d[n] = (c.text or '').strip()
        if d.get('Type') in want:
            def x(t):
                return R['techs'].get(t, {}).get('x')
            print(os.path.basename(f), d, 'revealX', x(d.get('TechReveal')), 'tradeX', x(d.get('TechCityTrade')), 'obsX', x(d.get('TechObsolete')))
