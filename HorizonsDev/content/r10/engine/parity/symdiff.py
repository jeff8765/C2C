# -*- coding: ascii -*-
"""Compare two symsizes.ps1 tables (agent r10-eng-core1, 2026-11-17).
    python symdiff.py A.tsv B.tsv [--list N]
Prints how many functions are equal in size, differ, or exist on one side only, and the differing ones by class."""
import sys
from collections import Counter


def load(p):
    d = {}
    for line in open(p):
        line = line.rstrip('\n')
        if not line:
            continue
        name, size = line.rsplit('\t', 1)
        d[name] = int(size)
    return d


def cls(name):
    head = name.split('(')[0]
    return head.rsplit('::', 1)[0] if '::' in head else '(free)'


def main():
    a, b = load(sys.argv[1]), load(sys.argv[2])
    n = 40
    if '--list' in sys.argv:
        n = int(sys.argv[sys.argv.index('--list') + 1])
    both = [k for k in a if k in b]
    same = [k for k in both if a[k] == b[k]]
    diff = [k for k in both if a[k] != b[k]]
    onlya = [k for k in a if k not in b]
    onlyb = [k for k in b if k not in a]
    print('functions: A %d, B %d; in both %d: equal size %d, other size %d; only A %d, only B %d'
          % (len(a), len(b), len(both), len(same), len(diff), len(onlya), len(onlyb)))
    print('bytes in both: A %d, B %d' % (sum(a[k] for k in both), sum(b[k] for k in both)))
    for title, keys in (('other size', diff), ('only A', onlya), ('only B', onlyb)):
        c = Counter(cls(k) for k in keys)
        print('-- %s, by class: %s' % (title, ', '.join('%s %d' % kv for kv in c.most_common(25))))
        for k in sorted(keys)[:n]:
            print('   %s\t%s\t%s' % (k, a.get(k, '-'), b.get(k, '-')))


if __name__ == '__main__':
    main()
