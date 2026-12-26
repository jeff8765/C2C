# -*- coding: utf-8 -*-
"""READ-ONLY: python promo.py PROMOTION_X ... -> live promotion entries, flattened (first 1200 chars)."""
import glob, os, re, sys
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
files = glob.glob(os.path.join(A, 'XML', '**', '*PromotionInfos.xml'), recursive=True) + \
    glob.glob(os.path.join(A, 'Modules', '**', '*PromotionInfos.xml'), recursive=True)
for f in files:
    s = re.sub(r'<!--.*?-->', '', open(f, encoding='utf-8', errors='replace').read(), flags=re.S)
    for t in sys.argv[1:]:
        i = s.find('<Type>%s</Type>' % t)
        if i < 0:
            continue
        a = s.rfind('<PromotionInfo>', 0, i)
        b = s.find('</PromotionInfo>', i)
        print(os.path.basename(f), t, re.sub(r'\s+', ' ', s[a:b])[:1200])
        print()
