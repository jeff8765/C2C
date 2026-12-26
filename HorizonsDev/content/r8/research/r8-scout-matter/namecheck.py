"""Check candidate display names / types against names_existing_r8.tsv and r7 plan.
usage: python namecheck.py "Name1" "Name2" ...   (exact, case-insensitive; also prints substring hits)"""
import sys, os, re, csv
HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.normpath(os.path.join(HERE, '..', '..'))
R7 = os.path.normpath(os.path.join(R8, '..', 'r7'))
names = []
for line in open(os.path.join(R8, 'names_existing_r8.tsv'), encoding='utf-8'):
    f = line.rstrip('\n').split('\t')
    if len(f) > 2:
        names.append((f[0], f[1], f[2]))
for r in csv.DictReader(open(os.path.join(R7, 'TECH_PLAN_R7.tsv'), encoding='utf-8'), delimiter='\t'):
    names.append(('r7plan', r['type'], r['name']))
types = set(n[1] for n in names)
for a in sys.argv[1:]:
    if a.startswith('TECH_'):
        print('%-40s %s' % (a, 'EXISTS' if a in types else 'free'))
        continue
    exact = [n for n in names if n[2].lower() == a.lower()]
    sub = [n for n in names if a.lower() in n[2].lower() and n not in exact]
    print('%-28s exact=%s  sub=%s' % (a, [(k, t) for k, t, _ in exact][:4], ['%s:%s' % (k, nm) for k, t, nm in sub][:8]))
