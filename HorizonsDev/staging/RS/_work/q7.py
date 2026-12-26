from lib import *
import sys, re
for t in sys.argv[1:]:
    for suf in ('_PEDIA', '_STRATEGY', '_QUOTE'):
        k = 'TXT_KEY_' + t + suf
        v = TEXT.get(k)
        if v:
            v = re.sub(r'\s+', ' ', v)
            print('%s%s: %s' % (t, suf, v[:700]))
    print()
