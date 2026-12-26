# -*- coding: utf-8 -*-
"""Dump enabled techs: Type, era, gridX, English name, prereqs.  Output to techs_enabled.tsv next to this file."""
import os, re, glob
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
X = os.path.join(MOD, 'Assets', 'XML')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return None


def leaves(el, block, leaf):
    for c in el:
        if ln(c) == block:
            return [(x.text or '').strip() for x in c.iter() if ln(x) == leaf]
    return []


# english text
txt = {}
for f in glob.glob(os.path.join(X, 'GameText', '**', '*.xml'), recursive=True):
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True, recover=True)).getroot()
    except Exception:
        continue
    for t in root.iter():
        if ln(t) == 'TEXT':
            k = val(t, 'Tag')
            e = None
            for c in t:
                if ln(c) == 'English':
                    e = (c.text or '').strip() if len(c) == 0 else ((c.findtext('.//{*}Text') or c.findtext('.//Text') or '').strip())
            if k and e is not None:
                txt[k] = e
root = etree.parse(os.path.join(X, 'Technologies', 'CIV4TechInfos.xml'), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
rows = []
for t in root.iter():
    if ln(t) != 'TechInfo':
        continue
    ty = val(t, 'Type')
    dis = val(t, 'bDisable') == '1'
    rows.append((int(val(t, 'iGridX') or 0), int(val(t, 'iGridY') or 0), ty, val(t, 'Era'), dis, txt.get(val(t, 'Description'), '?'),
                 val(t, 'iCost'), ','.join(leaves(t, 'AndPreReqs', 'PrereqTech')), ','.join(leaves(t, 'OrPreReqs', 'PrereqTech'))))
rows.sort()
with open(os.path.join(HERE, 'techs_enabled.tsv'), 'w', encoding='utf-8') as f:
    for r in rows:
        if r[4]:
            continue
        f.write('%d\t%d\t%s\t%s\t%s\t%s\tand=%s\tor=%s\n' % (r[0], r[1], r[2], r[3], r[5], r[6], r[7], r[8]))
print('enabled', sum(1 for r in rows if not r[4]), 'disabled', sum(1 for r in rows if r[4]))
