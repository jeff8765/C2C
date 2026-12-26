# lsyscheck.py <generated plot-art xml> <live plot-art xml>: structural comparison of two CIV4PlotLSystem.xml files
# (read only): node / production names, references from productions to nodes, attribute classes and value shapes,
# duplicate names, and every element / attribute that occurs only in the generated file.  (r10-bench, 2026-11-17)
import re, sys
import xml.etree.ElementTree as ET
from collections import Counter


def scan(path):
    root = ET.parse(path).getroot()
    for e in root.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    nodes = [n.get('Name') for n in root.iter('LNode')]
    prods = root.findall('.//LProduction')
    tos = []
    for p in prods:
        for t in p.iter('To'):
            tos.append((p.get('Name'), t.get('Name')))
    attrs = Counter()
    shapes = {}
    for a in root.iter('Attribute'):
        c = a.get('Class')
        v = (a.text or '').strip()
        key = c if c != 'Scalar' else 'Scalar:' + v.split(':')[0]
        attrs[key] += 1
        shape = re.sub(r'[A-Z_0-9]+', 'X', re.sub(r'-?\d+(\.\d+)?', 'N', v))[:60]
        shapes.setdefault(key, set()).add(shape)
    tags = Counter(e.tag for e in root.iter())
    return root, nodes, prods, tos, attrs, shapes, tags


g = scan(sys.argv[1])
l = scan(sys.argv[2])
rg, ng, pg, tg, ag, sg, eg = g
rl, nl, pl, tl, al, sl, el = l
print('nodes %d / %d, productions %d / %d' % (len(ng), len(nl), len(pg), len(pl)))
dup = [n for n, c in Counter(ng).items() if c > 1]
print('duplicate node names in generated:', dup[:20])
dupp = [n for n, c in Counter(p.get('Name') for p in pg).items() if c > 1]
print('duplicate production names in generated:', dupp[:20])
nodeset = set(ng)
missing = sorted(set(t for _, t in tg if t not in nodeset))
print('production targets that are not nodes:', missing[:30])
froms = sorted(set(p.get('From') for p in pg if p.get('From') not in nodeset and p.get('From') != 'PLOT_ROOT'))
print('production sources that are not nodes:', froms[:30])
print('element tags only in generated:', sorted(set(eg) - set(el)))
for k in sorted(set(ag) | set(al)):
    if ag[k] != al[k] or sg.get(k, set()) - sl.get(k, set()):
        print('attr %-40s %5d / %5d  new shapes: %s' % (k, ag[k], al[k], sorted(sg.get(k, set()) - sl.get(k, set()))[:6]))
newn = [n for n in ng if n not in set(nl)]
print('new nodes (%d):' % len(newn), newn[:60])
# every new node: its ArtRefs with NIF scalars
for n in rg.iter('LNode'):
    if n.get('Name') in newn[:3]:
        print(ET.tostring(n, encoding='unicode')[:1500])
