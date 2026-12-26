"""Round 10 design helper (read only): PropertyManipulators of every live improvement, one line per source.
python propmanip.py <mod root>"""
import sys, os, glob
import xml.etree.ElementTree as ET
root = sys.argv[1]


def strip(t):
    return t.split('}')[-1]


def text(e, n, d=''):
    for c in e:
        if strip(c.tag) == n:
            if len(c):
                return 'EXPR(' + ' '.join((x.text or '').strip() or strip(x.tag) for x in c.iter() if x is not c) + ')'
            return (c.text or '').strip()
    return d


fs = [os.path.join(root, 'Assets/XML/Terrain/CIV4ImprovementInfos.xml')] + sorted(glob.glob(os.path.join(root, 'Assets/Modules/**/*CIV4ImprovementInfos.xml'), recursive=True))
for f in fs:
    if '/zWIP/' in f.replace('\\', '/'):
        continue
    for imp in ET.parse(f).iter():
        if strip(imp.tag) != 'ImprovementInfo':
            continue
        for c in imp:
            if strip(c.tag) == 'PropertyManipulators':
                for s in c:
                    print('%-34s %-16s %-26s %-24s obj %-16s rel %-14s dist %-2s amount %s' % (
                        text(imp, 'Type').replace('IMPROVEMENT_', ''), strip(s.tag), text(s, 'PropertySourceType') or text(s, 'PropertyInteractionType') or text(s, 'PropertyPropagatorType'),
                        text(s, 'PropertyType') or text(s, 'SourcePropertyType'), text(s, 'GameObjectType'), text(s, 'RelationType'), text(s, 'iDistance'),
                        text(s, 'iAmountPerTurn') or text(s, 'iPercent')))
