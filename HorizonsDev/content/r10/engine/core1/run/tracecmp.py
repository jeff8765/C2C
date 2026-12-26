# tracecmp.py <trace a> <trace b> <last turn> [window out a] [window out b]: compares two RNG traces (apply_patches8trace)
# line by line over the draws of game turns <= <last turn> (the game goes on after the hook's turn limit until it is
# closed, so the tails differ in length).  Prints the first differing line and what differs; writes the 20 lines before
# and after it from both traces (header kept, for tracenames.ps1).  (r10-bench, 2026-11-17)
import sys
FIELDS = ['n', 'gen', 'range', 'result', 'seed_after', 'turn', 'player', 'caller_rva', 'label']


def load(p, last):
    head, rows = [], []
    for l in open(p, encoding='latin-1'):
        l = l.rstrip('\r\n')
        if l.startswith('#'):
            if not rows:
                head.append(l)
            continue
        f = l.split('\t')
        if len(f) < 9:
            continue
        if int(f[5]) > last:
            break
        rows.append(f)
    return head, rows


a, b, last = sys.argv[1], sys.argv[2], int(sys.argv[3])
ha, ra = load(a, last)
hb, rb = load(b, last)
print('draws up to turn %d: %d / %d' % (last, len(ra), len(rb)))
i = next((k for k, (x, y) in enumerate(zip(ra, rb)) if x[1:] != y[1:]), None)
if i is None:
    print('IDENTICAL over the common length' + ('' if len(ra) == len(rb) else ' (one trace is longer: %d vs %d)' % (len(ra), len(rb))))
    sys.exit(0)
x, y = ra[i], rb[i]
diff = [FIELDS[k] for k in range(1, 9) if x[k] != y[k]]
print('first difference at draw %s (line %d): fields %s' % (x[0], i + 1, ','.join(diff)))
print('  a: ' + '\t'.join(x))
print('  b: ' + '\t'.join(y))
if len(sys.argv) > 5:
    for path, h, r in ((sys.argv[4], ha, ra), (sys.argv[5], hb, rb)):
        with open(path, 'w', encoding='latin-1', newline='\r\n') as f:
            f.write('\n'.join(h + ['\t'.join(z) for z in r[max(0, i - 20): i + 21]]) + '\n')
