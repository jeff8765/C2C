# Read-only survey of Civ4CityLSystem.xml: nodes, building ArtRefs per node, productions.
# usage: python -I city_lsys_survey.py > city_lsys_survey_out.txt
import re, sys, collections
from xml.etree import ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
p = MOD + r"\Assets\XML\Buildings\Civ4CityLSystem.xml"
txt = open(p, encoding='utf-8', errors='replace').read()
txt = re.sub(r'xmlns="[^"]*"', '', txt)
root = ET.fromstring(txt.encode('utf-8'))
nodes = root.findall('LNode')
print("LNodes:", len(nodes), " LProductions:", len(root.findall('LProduction')))
bynode = collections.OrderedDict()
for n in nodes:
    name = n.get('Name'); w = n.findtext('Width'); h = n.findtext('Height')
    refs = n.findall('ArtRef')
    kinds = collections.Counter(r.get('Name').split(':')[0] for r in refs)
    bld = []
    for r in refs:
        nm = r.get('Name')
        if nm.startswith('building:'):
            attrs = {}
            for a in r.findall('Attribute'):
                attrs.setdefault(a.get('Class'), []).append(a.text)
            bld.append((nm[9:], attrs, r.findtext('Scale')))
    bynode[name] = (w, h, kinds, bld)
    print("NODE %-28s %sx%s  %s  building-refs %d" % (name, w, h, dict(kinds), len(bld)))
print()
# which building LSYSTEM names land in which leaf
where = collections.defaultdict(set)
for name, (w, h, kinds, bld) in bynode.items():
    for b, attrs, sc in bld:
        where[b].add(name)
print("distinct building LSYSTEM names in ArtRefs:", len(where))
for b in sorted(where):
    print("  %-40s %s" % (b, ",".join(sorted(where[b]))))
print()
# all attribute classes/values of building refs
cls = collections.Counter()
for name, (w, h, kinds, bld) in bynode.items():
    for b, attrs, sc in bld:
        for k, v in attrs.items():
            for x in v:
                cls[(k, x.split(':')[0] if k.startswith('Scalar') else '')] += 1
print("attribute classes on building refs:", cls.most_common(40))
print()
print("CITY_ROOT and productions mentioning Leaf_/wonder:")
for pr in root.findall('LProduction'):
    if pr.get('From') in ('CITY_ROOT', 'Node_16x16', 'Node_12x12', 'Node_10x10'):
        tos = [(t.get('Name'), t.findtext('Translate'), t.findtext('Rotate')) for t in pr.findall('To')]
        at = [(a.get('Class'), a.text) for a in pr.findall('Attribute')]
        print(" ", pr.get('From'), pr.get('Name'), at, tos)
