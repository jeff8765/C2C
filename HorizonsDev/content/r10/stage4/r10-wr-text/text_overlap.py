# -*- coding: utf-8 -*-
"""r10-wr-text: which installed text tags are defined twice (core GameText vs modules / Horizons), and in which files.
Read-only.   python -I text_overlap.py C:/.../Caveman2Cosmos [TAG ...]"""
import os, re, sys, collections
MOD = sys.argv[1]
WANT = sys.argv[2:]
A = os.path.join(MOD, 'Assets')
files = []
for base, dirs, fs in os.walk(A):
    for f in fs:
        fl = f.lower()
        if fl.endswith('.xml') and 'gametext' in fl:
            files.append(os.path.join(base, f))
TAG = re.compile(r'<Tag>\s*([^<\s]+)\s*</Tag>')
where = collections.defaultdict(list)
for p in sorted(files):
    try:
        s = open(p, 'rb').read().decode('utf-8', 'replace')
    except Exception:
        continue
    for t in TAG.findall(s):
        where[t].append(os.path.relpath(p, A))
if WANT:
    for t in WANT:
        print(t, where.get(t))
    sys.exit()
d = [(t, ps) for t, ps in where.items() if len(set(ps)) > 1]
print('tags defined in more than one file:', len(d))
c = collections.Counter(tuple(sorted(set(ps)))[:3] for t, ps in d)
for k, v in c.most_common(12):
    print(v, k)
hz = [(t, ps) for t, ps in where.items() if len(ps) > 1 and any('Horizons' in p for p in ps)]
print('tags defined more than once with a Horizons file among them:', len(hz))
for t, ps in sorted(hz)[:60]:
    print(t, ps)
