# -*- coding: utf-8 -*-
"""explore_colcount.py - AUTHORING helper: for each era end and 1..6 round-11 columns there (none elsewhere), the
existing arrows that newly pass through a cell or newly tangle, and the longest arrow crossing the gap."""
from __future__ import print_function
import techweave as tw
from r11_base import Base

ENDS = [(31, 'ANCIENT'), (40, 'CLASSICAL'), (49, 'MEDIEVAL'), (60, 'RENAISSANCE'), (70, 'INDUSTRIAL'), (85, 'ATOMIC'),
        (98, 'INFORMATION'), (109, 'NANOTECH'), (122, 'TRANSHUMAN')]


def main():
    b0 = Base([])
    p0 = tw.Picture(b0.after)
    base_x = set(p0.crossings())
    base_t = set(frozenset(p) for p in p0.tangles())
    for a, era in ENDS:
        for k in range(1, 7):
            b = Base([(a, '')] * k)
            p = tw.Picture(b.after)
            nx = [c for c in p.crossings() if c not in base_x]
            nt = [t for t in p.tangles() if frozenset(t) not in base_t]
            xs = [x for aa, kk, m, x in b.cols.ins if aa == a and b.cols.round_of(aa, kk) == 11]
            lo = min(xs)
            longest = 0
            for s, d in p.arrows:
                if b.after[s].x < lo <= b.after[d].x:
                    longest = max(longest, b.after[d].x - b.after[s].x)
            print('%-12s +%d  new crossings %d  new tangles %d  longest arrow over the gap %d  %s' % (
                era, k, len(nx), len(nt), longest, '; '.join('%s>%s x %s' % (s[5:], d[5:], c[5:]) for s, d, c in nx[:2])))


if __name__ == '__main__':
    main()
