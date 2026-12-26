# -*- coding: ascii -*-
"""Reviewer r17-rev2: show snippets of a regex in a fetched source.  python -B rev_grep.py PAGE REGEX [REGEX ...]"""
import io, os, re, sys
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
t = re.sub(r'\s+', ' ', io.open(os.path.join(SRC, sys.argv[1] + '.txt'), encoding='utf-8', errors='replace').read())
for rx in sys.argv[2:]:
    ms = list(re.finditer(rx, t, re.I))
    print('==', rx, len(ms))
    for m in ms[:3]:
        print('   ...' + t[max(0, m.start() - 160):m.end() + 160].encode('ascii', 'replace').decode() + '...')
