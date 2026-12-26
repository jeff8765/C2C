# Round 8 bench owner: Stage 2 item 7 - AI_civicValue of every round-8 civic against its category (civic_values.tsv of
# tapestry_civics.py).  Per round-8 civic: in how many of the 27 cells (3 leaders x 3 sizes x 3 eras) it is
# available, how often it is the category's best, its rank, and its value against the category's best live civic.
import csv, os, sys, collections
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = list(csv.DictReader(open(os.path.join(B, 'out', sys.argv[1], 'civic_values.tsv')), delimiter='\t'))
r8 = set(r['type'] for r in csv.DictReader(open(os.path.join(B, 'out', 'r8p1_ref', 'r8_types.tsv')), delimiter='\t') if r['kind'] == 'CivicInfo')
cells = collections.defaultdict(list)
for r in rows:
    cells[(r['leader'], r['cities'], r['era'], r['option'])].append((int(r['value']), r['civic']))
st = collections.defaultdict(lambda: [0, 0, [], []])
for key, vs in cells.items():
    vs.sort(reverse=True)
    live = [v for v, c in vs if c not in r8]
    for i, (v, c) in enumerate(vs):
        if c in r8:
            s = st[c]
            s[0] += 1
            if i == 0:
                s[1] += 1
            s[2].append(i + 1)
            s[3].append(v - (live[0] if live else 0))
never = []
top = []
print('%-40s %5s %5s %8s %12s' % ('civic', 'cells', 'best', 'med.rank', 'med.vs.live'))
for c in sorted(st):
    n, b, ranks, d = st[c]
    ranks.sort(); d.sort()
    print('%-40s %5d %5d %8d %12d' % (c.replace('CIVIC_HZ_', ''), n, b, ranks[len(ranks) // 2], d[len(d) // 2]))
    if b == 0:
        never.append(c)
    if b == n:
        top.append(c)
print('round-8 civics measured %d of %d; never the best anywhere: %d; the best in every cell: %d %s' % (len(st), len(r8), len(never), len(top), [t.replace('CIVIC_HZ_', '') for t in top]))
print('not available in any test empire: %s' % sorted(x.replace('CIVIC_HZ_', '') for x in r8 - set(st)))
