from lib import *
import sys, re
pat = re.compile(sys.argv[1])
only_earth = '--earth' in sys.argv
skip = ('Description','Civilopedia','Strategy','ArtDefineTag','Type','fVisibilityPriority')
n = 0
for t, b in B.items():
    if not pat.search(t): continue
    if only_earth and cats(b) != ['MAPCATEGORY_EARTH']: continue
    n += 1
    print('=== %s  [%s]  x%s' % (t, NAMES.get(t), x_of(b)))
    print('\n'.join(show([(k, v) for k, v in b.items() if not k.startswith('_') and k not in skip])))
print('--', n)
