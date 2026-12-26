# compact dump of live building entries by Type
import sys, os, re
from lxml import etree
MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
FILES = {
 'GW': MOD + '/Assets/XML/Buildings/GreatWonders_CIV4BuildingInfos.xml',
 'NW': MOD + '/Assets/XML/Buildings/NationalWonders_CIV4BuildingInfos.xml',
 'REG': MOD + '/Assets/XML/Buildings/Regular_CIV4BuildingInfos.xml',
 'P2K': MOD + '/Assets/Modules/Pepper2000/P2K_CIV4BuildingInfos.xml',
 'SP': MOD + '/Assets/XML/Buildings/SpecialBuildings_CIV4BuildingInfos.xml',
}
_cache = {}
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def load(key):
    if key not in _cache:
        root = etree.parse(FILES[key], etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        d = {}
        for el in root.iter():
            if ln(el) == 'BuildingInfo':
                t = None
                for c in el:
                    if ln(c) == 'Type':
                        t = (c.text or '').strip()
                        break
                if t:
                    d[t] = el
        _cache[key] = d
    return _cache[key]
def comp(e):
    ch = [c for c in e if ln(c)]
    if not ch:
        return '%s=%s' % (ln(e), (e.text or '').strip())
    return '%s{%s}' % (ln(e), '; '.join(comp(c) for c in ch))
SKIP = set()
def dump(key, t, skip=()):
    d = load(key)
    el = d.get(t)
    if el is None:
        print('!! not found', t, 'in', key)
        return
    print('### %s [%s]' % (t, key))
    for c in el:
        if not ln(c) or ln(c) == 'Type' or ln(c) in skip:
            continue
        print('  ' + comp(c))
if __name__ == '__main__':
    key = sys.argv[1]
    skip = set(['Description', 'Civilopedia', 'Strategy', 'Help', 'MapCategoryTypes', 'iConquestProb', 'iMaxGlobalInstances']) if '--full' not in sys.argv else set()
    for t in sys.argv[2:]:
        if t.startswith('--'):
            continue
        dump(key, t, skip)
