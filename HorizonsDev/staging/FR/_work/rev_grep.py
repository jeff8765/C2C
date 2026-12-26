# -*- coding: ascii -*-
"""Reviewer r17-rev2: first snippet of each regex in a fetched source.  python -B rev_grep.py PAGE REGEX [REGEX ...]"""
import io, os, re, sys
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
t = re.sub(r'\s+', ' ', io.open(os.path.join(SRC, sys.argv[1] + '.txt'), encoding='utf-8', errors='replace').read())
for rx in sys.argv[2:]:
    ms = list(re.finditer(rx, t, re.I))
    if not ms:
        print('MISSING  %-20s' % rx)
        continue
    m = ms[0]
    print('ok %-18s ...%s...' % (rx[:18], t[max(0, m.start() - 90):m.end() + 90].encode('ascii', 'replace').decode()))
