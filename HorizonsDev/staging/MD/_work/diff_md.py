# -*- coding: utf-8 -*-
"""READ-ONLY: every top-level tag in which a batch MD unit differs from its clone source (the source is named in the
comment above each entry).  python diff_md.py > diff_out.txt"""
import os, re
from lxml import etree
from live import load, ln

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = load('UnitInfo')
path = os.path.join(HERE, '..', 'Modules', 'Horizons', 'Horizons_MD_CIV4UnitInfos.xml')
s = open(path, encoding='ascii').read()
srcs = re.findall(r'<!-- ([^:]+): clone of (UNIT_[A-Z0-9_]+);', s)
root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
units = [u for u in root.iter() if ln(u) == 'UnitInfo']


def flat(e):
    return re.sub(r'\s+', '', etree.tostring(e, encoding='unicode')).replace(' xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"', '')


def tags(e):
    out = {}
    for c in e:
        if ln(c):
            x = re.sub(r'xmlns="[^"]*"', '', flat(c))
            out[ln(c)] = x
    return out


for (name, src), u in zip(srcs, units):
    a, b = tags(LIVE[src]), tags(u)
    print('== %s (clone of %s)' % (name, src))
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            va = re.sub(r'<[^>]+>', ' ', a.get(k, '-')).split()
            vb = re.sub(r'<[^>]+>', ' ', b.get(k, '-')).split()
            print('   %-28s %s  ->  %s' % (k, ' '.join(va)[:110], ' '.join(vb)[:110]))
