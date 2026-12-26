# -*- coding: ascii -*-
"""Batch RN: is the BuildingInfo child order of a file monotonic in the schema's sequence? (read-only)"""
import re, sys
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
raw = open(MOD + r'\Assets\XML\Schema\C2C_CIV4BuildingsSchema.xml', encoding='utf-8', errors='replace').read()
m = re.search(r'<ElementType name="BuildingInfo"[^>]*>(.*?)</ElementType>', raw, re.S)
ORDER = re.findall(r'<element type="([^"]+)"', m.group(1))
POS = dict((t, i) for i, t in enumerate(ORDER))
for p in sys.argv[1:]:
    root = etree.parse(p).getroot()
    bad = 0
    n = 0
    for b in root.iter():
        if not isinstance(b.tag, str) or not b.tag.endswith('BuildingInfo'):
            continue
        n += 1
        last = -1
        for c in b:
            if not isinstance(c.tag, str):
                continue
            t = c.tag.split('}')[-1]
            i = POS.get(t, -99)
            if i < last:
                bad += 1
                if bad < 4:
                    print('  out of order:', t, 'after index', last, 'in', p[-45:])
            last = max(last, i)
    print(p[-50:], 'entries', n, 'out-of-order tags', bad)
