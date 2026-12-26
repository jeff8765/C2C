# -*- coding: ascii -*-
"""python -B g.py <src file stem> "<regex>" [head chars]  : print the sentences of a fetched page that match"""
import re, sys, os, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='ascii', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
f = sys.argv[1]
for d in (os.path.join(HERE, 'src'), os.path.join(HERE, '..', '..', 'FH', '_work', 'src')):
    p = os.path.join(d, f if f.endswith('.txt') else f + '.txt')
    if os.path.exists(p):
        break
t = open(p, encoding='utf-8').read()
if len(sys.argv) > 3:
    print(t[:int(sys.argv[3])])
for s in re.split(r'(?<=[.!?])\s+', t):
    if re.search(sys.argv[2], s, re.I):
        print('- ' + s.strip()[:350])
