from lib import *
import re, sys
pat = re.compile(sys.argv[1])
for t, b in sorted(BO.items()):
    nm = b.get('_name') or ''
    if pat.search(t) or pat.search(nm.upper()):
        tr = b.get('TechReveal')
        print('%-40s %-34s %-26s reveal=%-34s %s h=%s hp=%s' % (t, nm, b.get('BonusClassType'), tr, ('x%d %s' % (T[tr]['x'], 'DISABLED' if T[tr]['disabled'] else '')) if tr in T else '', b.get('iHealth'), b.get('iHappiness')))
