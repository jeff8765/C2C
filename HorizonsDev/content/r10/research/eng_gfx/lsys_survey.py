"""Read-only survey of CIV4PlotLSystem.xml (round 10, ENGINE_MAP_GFX).

Prints: attribute classes and their frequency, the PLOT_ROOT productions and
which improvements they cover, the leaf nodes per improvement (with their
grid size and the ArtRef count / NIF overrides), and every improvement named in
an ArtRef so we can see how many models one improvement places.

Usage: python -I lsys_survey.py <path to CIV4PlotLSystem.xml> [improvement ...]
"""
import sys, re, collections
import xml.etree.ElementTree as ET


def main():
    path = sys.argv[1]
    want = set(sys.argv[2:])
    raw = open(path, 'rb').read().decode('latin-1')
    raw = re.sub(r'\sxmlns="[^"]*"', '', raw, count=1)  # drop the default namespace
    root = ET.fromstring(raw)
    classes = collections.Counter()
    for a in root.iter('Attribute'):
        classes[a.get('Class')] += 1
    print('attribute classes:', dict(classes))
    nodes = {}
    for n in root.findall('LNode'):
        nodes[n.get('Name')] = n
    prods = root.findall('LProduction')
    print('LNodes', len(nodes), 'LProductions', len(prods))
    # Scalar attribute keys
    sc = collections.Counter()
    for a in root.iter('Attribute'):
        if a.get('Class') == 'Scalar' and a.text:
            sc[a.text.split(':')[0]] += 1
    print('Scalar keys:', dict(sc))
    # productions from PLOT_ROOT
    print('\n--- productions ---')
    for p in prods:
        frm = p.get('From')
        imps = [a.text for a in p.findall('Attribute') if a.get('Class') == 'Improvement']
        bons = [a.text for a in p.findall('Attribute') if a.get('Class') == 'Bonus']
        tos = [(t.get('Name'), (t.findtext('Translate') or ''), (t.findtext('Rotate') or ''), (t.findtext('Scale') or '')) for t in p.findall('To')]
        txt = ' | '.join(imps)[:300]
        print('PROD from=%s name=%s imp=%s bonus=%s to=%s' % (frm, p.get('Name'), txt, ' | '.join(bons)[:120], tos[:6]))
    # Leaf nodes: improvements and ArtRef counts
    print('\n--- leaf nodes with improvement artrefs ---')
    impnodes = collections.defaultdict(list)
    for name, n in nodes.items():
        w = n.findtext('Width'); h = n.findtext('Height')
        for ar in n.findall('ArtRef'):
            for a in ar.findall('Attribute'):
                if a.get('Class') == 'Improvement':
                    for imp in (a.text or '').split(','):
                        impnodes[imp.strip()].append((name, w, h, ar.get('Name')))
    for imp in sorted(impnodes):
        if want and imp not in want:
            continue
        lst = impnodes[imp]
        print(imp, len(lst), sorted(set((x[0], x[1], x[2]) for x in lst))[:8])


if __name__ == '__main__':
    main()
