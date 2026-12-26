# -*- coding: utf-8 -*-
"""Print the effect tags of live building entries (raw XML from the defining file, boilerplate dropped).
usage: python bxml.py TYPE [TYPE ...]"""
import os, sys, json, re
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
B = json.load(open(os.path.join(HERE, 'bcache.json'), encoding='utf-8'))['buildings']
SKIP = {'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'Help', 'Flavors',
        'ConstructSound', 'HotKey', 'iOrderPriority', 'Button', 'fVisibilityPriority', 'AIWeights', 'Type',
        'MapCategoryTypes', 'iCostSizeModifier', 'CostSizeModifier', 'CostCountModifier', 'CostMaterialsModifier',
        'CostComplexityModifier'}
cache = {}


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


for t in sys.argv[1:]:
    b = B.get(t)
    if not b:
        print('!! unknown', t)
        continue
    path = os.path.join(MOD, b['src'])
    if path not in cache:
        cache[path] = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    root = cache[path]
    for el in root.iter():
        if ln(el) == 'BuildingInfo' and any(ln(c) == 'Type' and (c.text or '').strip() == t for c in el):
            print('==== %s  %s  (%s)' % (t, b['name'], b['src']))
            for c in el:
                if ln(c) is None or ln(c) in SKIP:
                    continue
                s = etree.tostring(c, encoding='unicode')
                s = re.sub(r'xmlns="[^"]*"', '', s)
                s = re.sub(r'\s+', ' ', s).strip()
                print('   ' + s[:400])
            break
