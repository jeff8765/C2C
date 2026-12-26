# lsysnames.py <plot-art xml>: every type name an Attribute of class Improvement / Bonus / Era / ArtStyle names, checked
# against the Types defined in the mod's XML (Assets\XML + Assets\Modules, i.e. with the test stage in place).  Also
# lists the RegionTest values and Scalar keys.  Read only.  (r10-bench, 2026-11-17)
import glob, os, re, sys
from collections import Counter
MOD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
types = set()
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', '**', '*.xml'), recursive=True) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*.xml'), recursive=True):
    try:
        t = open(f, encoding='utf-8', errors='replace').read()
    except OSError:
        continue
    types.update(re.findall(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', t))
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
unknown = Counter()
cls = Counter()
for c, v in re.findall(r'<Attribute Class="([^"]+)">([^<]*)</Attribute>', t):
    cls[c] += 1
    if c in ('Improvement', 'Bonus', 'Era', 'ArtStyle', 'Feature', 'Terrain'):
        for name in v.split(','):
            name = name.strip().lstrip('!')
            if name and name not in ('IMPROVEMENT_ALL', 'BONUS_ALL', 'NO_IMPROVEMENT', 'NO_BONUS') and name not in types:
                unknown[(c, name)] += 1
print('attribute classes:', dict(cls))
print('unknown names (%d):' % len(unknown))
for (c, n), k in sorted(unknown.items()):
    print('  %-12s %-50s x%d' % (c, n, k))
print('RegionTest values:', Counter(re.findall(r'<Attribute Class="RegionTest">([^<]*)<', t)))
print('Scalar keys:', Counter(v.split(':')[0] for v in re.findall(r'<Attribute Class="Scalar">([^<]*)<', t)))
