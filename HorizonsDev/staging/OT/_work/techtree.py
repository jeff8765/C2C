# -*- coding: utf-8 -*-
"""Prerequisite closure in the live tech tree: for each tech given, which of the other named techs it implies.
usage: techtree.py TECH_A TECH_B ...   (prints direct prereqs and, pairwise, whether A requires B transitively:
AND prereqs always; OR prereqs only when there is a single one)"""
import os, sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
root = etree.parse(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


T = {}
for e in root.iter():
    if ln(e) != 'TechInfo':
        continue
    d = dict((ln(c), c) for c in e if ln(c))
    name = d['Type'].text.strip()
    ors = [c.text.strip() for c in d['OrPreReqs']] if 'OrPreReqs' in d else []
    ands = [c.text.strip() for c in d['AndPreReqs']] if 'AndPreReqs' in d else []
    T[name] = (ors, ands, int(d['iGridX'].text) if 'iGridX' in d else -1)


def sure(tech, seen=None):
    """techs that are certainly known when `tech` is known"""
    seen = seen if seen is not None else set()
    if tech in seen or tech not in T:
        return seen
    seen.add(tech)
    ors, ands, _ = T[tech]
    for a in ands:
        sure(a, seen)
    if len(ors) == 1:
        sure(ors[0], seen)
    elif len(ors) > 1:
        # common ancestors of all OR branches are certain too
        common = None
        for o in ors:
            s = sure(o, set())
            common = s if common is None else (common & s)
        seen |= (common or set())
    return seen


names = [a if a.startswith('TECH_') else 'TECH_' + a for a in sys.argv[1:]]
for n in names:
    ors, ands, x = T[n]
    print('%s (x%d)  OR: %s  AND: %s' % (n[5:], x, ' '.join(o[5:] for o in ors) or '-', ' '.join(a[5:] for a in ands) or '-'))
print()
for a in names:
    s = sure(a)
    print('%-28s implies: %s' % (a[5:], ' '.join(b[5:] for b in names if b != a and b in s) or '-'))
