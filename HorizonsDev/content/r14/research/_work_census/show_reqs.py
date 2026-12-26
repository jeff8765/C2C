import json
import sys

d = json.load(open(sys.argv[1]))
for k, (n, kinds, hz, items) in d.items():
    print('==', k, n, kinds, 'hz', hz)
    cols = [c for _, _, c in items if c != '']
    if cols:
        print('   col range', min(cols), max(cols), 'at col<=34:', sum(1 for c in cols if c <= 34), 'col 35-77:', sum(1 for c in cols if 35 <= c <= 77), 'col 78+:', sum(1 for c in cols if c >= 78))
    step = max(1, len(items) // 14)
    print('   ', '; '.join('%s (%s)' % (nm, c) for t, nm, c in items[::step]))
i = json.load(open(sys.argv[2]))
for k, (n, items) in i.items():
    print('IMP', k, n, items[:14])
