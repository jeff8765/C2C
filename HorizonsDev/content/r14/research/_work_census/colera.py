import csv
import sys
from collections import Counter, defaultdict

rows = list(csv.DictReader(open(sys.argv[1]), delimiter='\t'))
bycol = defaultdict(list)
for r in rows:
    if r['disabled'] == '0' and r['type'] != 'TECH_DUMMY':
        bycol[int(r['col'])].append(r)
eras = defaultdict(list)
for c in sorted(bycol):
    era = Counter(r['era'] for r in bycol[c]).most_common(1)[0][0]
    eras[era].append(c)
    if len(sys.argv) > 2 and int(sys.argv[2]) <= c <= int(sys.argv[3]):
        print(c, era, len(bycol[c]), sum(int(r['hz']) for r in bycol[c]), ' '.join(r['type'] for r in bycol[c] if r['era'] != era))
order = sorted(eras, key=lambda e: min(eras[e]))
for e in order:
    cs = eras[e]
    print('ERA', e, min(cs), max(cs), len(cs), sum(len(bycol[c]) for c in cs))
dis = [r for r in rows if r['disabled'] == '1']
print('disabled', len(dis), Counter(r['era'] for r in dis))
print('enabled', sum(len(v) for v in bycol.values()), 'hz', sum(int(r['hz']) for v in bycol.values() for r in v), 'cols', len(bycol), max(bycol))
