# -*- coding: utf-8 -*-
"""Compact dump of building entries from module / core XML files.
usage: python dump.py <file-key-or-path> <regex on Type> [--full]
file keys: p2k, fb4, fb5, fb6, fb7..fb12, fb, fb2, fb3, reg, nw, ww, special, zdep
"""
import sys, re, os
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
KEYS = {
 'p2k': MOD + r'\Modules\Pepper2000\P2K_CIV4BuildingInfos.xml',
 'fb': MOD + r'\Modules\FutureBuildings\FutureBuildings_CIV4BuildingInfos.xml',
 'zdep': MOD + r'\Modules\FutureBuildings\zDepend_FutureBuildings_CIV4BuildingInfos.xml',
 'reg': MOD + r'\XML\Buildings\Regular_CIV4BuildingInfos.xml',
 'nw': MOD + r'\XML\Buildings\NationalWonders_CIV4BuildingInfos.xml',
 'zearth': MOD + r'\XML\Buildings\zEarthBuildings_CIV4BuildingInfos.xml',
 'special': MOD + r'\XML\Buildings\SpecialBuildings_CIV4BuildingInfos.xml',
 'ww': MOD + r'\XML\Buildings\GreatWonders_CIV4BuildingInfos.xml',
}
for i in range(2, 13):
    KEYS['fb%d' % i] = MOD + r'\Modules\FutureBuildings\FutureBuildings%d_CIV4BuildingInfos.xml' % i

def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None

SKIP_BIG = ('TechYieldChanges', 'TechHappinessChanges', 'TechHealthChanges', 'TechCommerceChanges', 'TechSpecialistChanges', 'TechCommerceModifiers', 'TechYieldModifiers')

def render(e, depth=0, full=False):
    out = []
    for c in e:
        n = ln(c)
        if n is None:
            continue
        if len(c):
            if not full and n in SKIP_BIG:
                out.append('  ' * depth + '%s: <%d children skipped>' % (n, len(c)))
                continue
            # flatten simple lists
            leafs = [g for g in c.iter() if isinstance(g.tag, str) and len(g) == 0]
            flat = ' '.join('%s=%s' % (ln(g), (g.text or '').strip()) for g in leafs)
            if len(flat) < 230:
                out.append('  ' * depth + '%s: %s' % (n, flat))
            else:
                out.append('  ' * depth + n + ':')
                out.extend(render(c, depth + 1, full))
        else:
            out.append('  ' * depth + '%s = %s' % (n, (c.text or '').strip()))
    return out

def main():
    key, pat = sys.argv[1], sys.argv[2]
    full = '--full' in sys.argv
    path = KEYS.get(key, key)
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    rx = re.compile(pat)
    n = 0
    for e in root.iter():
        if ln(e) != 'BuildingInfo':
            continue
        t = None
        for c in e:
            if ln(c) == 'Type':
                t = (c.text or '').strip()
        if t and rx.search(t):
            n += 1
            print('=== ' + t)
            print('\n'.join(render(e, 1, full)))
    print('-- %d entries' % n)

main()
