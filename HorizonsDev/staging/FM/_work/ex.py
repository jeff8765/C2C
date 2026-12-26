# -*- coding: ascii -*-
"""Excerpt helper: python -B ex.py FILE N [regex]  -> first N chars, then sentences matching regex (ASCII-folded)."""
import re, sys, unicodedata

p, n = sys.argv[1], int(sys.argv[2])
t = open(p, encoding='utf-8').read()
t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
body = t.split('\n', 2)[-1]
print(t.split('\n', 1)[0])
print(re.sub(r'\s+', ' ', body[:n]))
if len(sys.argv) > 3:
    rx = re.compile(sys.argv[3], re.I)
    seen = 0
    for s in re.split(r'(?<=[.!?])\s+', body):
        if rx.search(s):
            print(' *', re.sub(r'\s+', ' ', s)[:400])
            seen += 1
            if seen > 14:
                break
