# -*- coding: utf-8 -*-
"""For each given building tag, list live buildings that use it: value, class, tech column.
usage: python tagvals.py TAG [TAG ...]"""
import os, sys, json, glob, re
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
d = json.load(open(os.path.join(HERE, 'bcache.json'), encoding='utf-8'))
B, T = d['buildings'], d['techs']
files = sorted(set(os.path.join(MOD, b['src']) for b in B.values() if b['src']))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


tags = sys.argv[1:]
rows = {t: [] for t in tags}
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    except Exception:
        continue
    for el in root.iter():
        if ln(el) != 'BuildingInfo':
            continue
        ty = None
        for c in el:
            if ln(c) == 'Type':
                ty = (c.text or '').strip()
        if not ty or ty not in B:
            continue
        b = B[ty]
        for c in el:
            if ln(c) in rows:
                v = re.sub(r'\s+', ' ', etree.tostring(c, encoding='unicode'))
                v = re.sub(r'xmlns="[^"]*"', '', v)
                v = re.sub(r'<[^>]+>', ' ', v)
                v = re.sub(r'\s+', ' ', v).strip()
                cls = 'WW' if b['wg'] == '1' else ('NW' if b['wp'] == '1' else 'REG')
                x = T.get(b['tech'] or '', (0,))[0]
                rows[ln(c)].append((x, cls, ty, b['name'][:30], v[:90]))
for t in tags:
    print('== %s (%d)' % (t, len(rows[t])))
    for r in sorted(rows[t]):
        print('  x%-4s %-3s %-44s %-30s %s' % r)
