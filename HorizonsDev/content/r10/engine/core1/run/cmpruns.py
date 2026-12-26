# cmpruns.py <run a> <run b>: compares two det runs of the bench (bench\out\<run>): the T lines (without the time
# column) and every *.tsv dump file of e1_detdump.py; prints the first difference of each.  (r10-bench, 2026-11-17)
import os, re, sys, io
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..', 'bench', 'out')


def tlines(run):
    p = os.path.join(OUT, run, 'bench.log')
    return [re.sub(r'^T (\d+) [\d.]+ ', r'T \1 ', l) for l in io.open(p, encoding='latin-1').read().splitlines() if l.startswith('T ')]


a, b = sys.argv[1], sys.argv[2]
ta, tb = tlines(a), tlines(b)
print('T lines: %d / %d, %s' % (len(ta), len(tb), 'identical' if ta == tb else 'DIFFERENT'))
for x, y in zip(ta, tb):
    if x != y:
        print('  first: %s | %s' % (x, y))
        break
fa = sorted(f for f in os.listdir(os.path.join(OUT, a)) if f.endswith('.tsv') and not f.startswith('bench'))
fb = sorted(f for f in os.listdir(os.path.join(OUT, b)) if f.endswith('.tsv') and not f.startswith('bench'))
same = 0
for f in fa:
    if f not in fb:
        print('  %s only in %s' % (f, a))
        continue
    la = io.open(os.path.join(OUT, a, f), encoding='latin-1').read().splitlines()
    lb = io.open(os.path.join(OUT, b, f), encoding='latin-1').read().splitlines()
    if la == lb:
        same += 1
        continue
    n = sum(1 for x, y in zip(la, lb) if x != y) + abs(len(la) - len(lb))
    first = next(((i, x, y) for i, (x, y) in enumerate(zip(la, lb)) if x != y), None)
    print('  %s: %d lines differ; first line %s: %s | %s' % (f, n, first and first[0] + 1, first and first[1], first and first[2]))
for f in fb:
    if f not in fa:
        print('  %s only in %s' % (f, b))
print('dump files identical: %d of %d' % (same, len(fa)))
