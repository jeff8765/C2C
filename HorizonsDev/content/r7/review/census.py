# -*- coding: utf-8 -*-
# Tag census over the staged round-7 building files (read-only).
import os, collections
from lxml import etree
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
BATCHES = "TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TR".split()
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
cnt = collections.Counter()
for b in BATCHES:
    p = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % b)
    root = etree.parse(p, etree.XMLParser(remove_comments=True)).getroot()
    for bi in root.iter():
        if ln(bi) != 'BuildingInfo':
            continue
        for c in bi:
            n = ln(c)
            if n:
                cnt[n] += 1
for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
    print(v, k)
