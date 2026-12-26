# -*- coding: ascii -*-
"""Excerpt helper: python -I ex.py SRC_DIR  file1:regex:N  file2:regex:N ...  (sentences matching regex, ASCII-folded)"""
import re, sys, os, unicodedata


def fold(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'replace').decode('ascii')


d = sys.argv[1]
for spec in sys.argv[2:]:
    f, pat, n = spec.rsplit(':', 2)
    p = os.path.join(d, f if f.endswith('.txt') else f + '.txt')
    if not os.path.exists(p):
        print('## %s MISSING' % f)
        continue
    t = open(p, encoding='utf-8').read()
    sents = re.split(r'(?<=[.!?])\s+', t)
    rx = re.compile(pat, re.I)
    print('## %s  /%s/' % (f, pat))
    k = 0
    for x in sents:
        if rx.search(x):
            print('-', fold(' '.join(x.split()))[:340])
            k += 1
            if k >= int(n):
                break
