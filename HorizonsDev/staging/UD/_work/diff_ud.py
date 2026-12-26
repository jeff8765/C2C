# -*- coding: utf-8 -*-
"""READ-ONLY: every top-level tag in which a batch UD unit differs from its clone source as the game merges it (the
source is named in the comment above each entry).  python diff_ud.py > diff_out.txt"""
import os, re
from lxml import etree
from live_ud import load, ln

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = load('UnitInfo')
path = os.path.join(HERE, '..', 'Modules', 'Horizons', 'Horizons_UD_CIV4UnitInfos.xml')
s = open(path, encoding='ascii').read()
srcs = re.findall(r'<!-- ([^:]+): clone of (UNIT_[A-Z0-9_]+);', s)
root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
units = [u for u in root.iter() if ln(u) == 'UnitInfo']


def tags(e):
    out = {}
    for c in e:
        if ln(c):
            x = etree.tostring(c, encoding='unicode', with_tail=False)
            x = re.sub(r'\s+xmlns(:\w+)?="[^"]*"', '', x)
            out[ln(c)] = re.sub(r'>\s+<', '><', x).strip()
    return out


for (name, src), u in zip(srcs, units):
    a, b = tags(LIVE[src]), tags(u)
    print('== %s (clone of %s)' % (name, src))
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            va = re.sub(r'<[^>]+>', ' ', a.get(k, '-')).split()
            vb = re.sub(r'<[^>]+>', ' ', b.get(k, '-')).split()
            print('   %-28s %s  ->  %s' % (k, ' '.join(va)[:110], ' '.join(vb)[:110]))
