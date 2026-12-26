# -*- coding: utf-8 -*-
"""find_ke.py - print the sentences of fetched source texts that match a pattern.
Usage: python -I find_ke.py <file-name-substring> <regex> [width]"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
sub, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
w = int(sys.argv[3]) if len(sys.argv) > 3 else 220
for fn in sorted(os.listdir(SRC)):
    if sub.lower() not in fn.lower():
        continue
    t = re.sub(r'\s+', ' ', open(os.path.join(SRC, fn), encoding='utf-8').read())
    n = 0
    for m in pat.finditer(t):
        s = max(0, m.start() - w)
        print('[%s] ...%s...' % (fn[:30], t[s:m.end() + w].encode('ascii', 'replace').decode()))
        n += 1
        if n >= 8:
            break
