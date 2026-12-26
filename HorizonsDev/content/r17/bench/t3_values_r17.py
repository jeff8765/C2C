"""T3 offline: round-17 buildings in the engine's city-AI values of a logged run (r17-bench, 2026-12-19; read only).

    python -B t3_values_r17.py <run>   -> R17/bench/runs/t3_values_<run>.txt
Every "City X base value for Y (flags F)=v" + "final value w" line of logs/BBAI.log (CvCityAI.cpp 4267); round-17 items
are known by their name (help_dump_r17.tsv). Per item: cities that valued it, flags, median / max final value, and its
best rank inside a city's call (rank among all buildings that city valued in the same call, by final value).
"""
import collections
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
run = sys.argv[1]
names = {}
for l in list(open(os.path.join(HERE, 'help_dump_r17.tsv'), encoding='utf-8'))[1:]:
    p = l.split('\t')
    names[p[2]] = p[1]
kind = {}
for l in list(open(os.path.join(HERE, 'ref', 'r17_buildings.tsv')))[1:]:
    p = l.split('\t')
    kind[p[0]] = (p[1], p[2])
log = open(os.path.join(HZ, 'bench', 'out', run, 'logs', 'BBAI.log'), encoding='latin-1', errors='replace').read().splitlines()
rx = re.compile(r'City (.+?) base value for (.+?) \(flags ([0-9a-f]+)\)=(-?\d+)')
rf = re.compile(r'\s+final value (-?\d+)')
calls = collections.defaultdict(dict)
cur = None
for line in log:
    line = re.sub(r'^\[[\d.]+\]', '', line)
    m = rx.search(line)
    if m:
        cur = (m.group(1), m.group(3), m.group(2))
        calls[(cur[0], cur[1])][cur[2]] = int(m.group(4))
        continue
    m = rf.match(line)
    if m and cur:
        calls[(cur[0], cur[1])][cur[2]] = int(m.group(1))
        cur = None
per = collections.defaultdict(list)
for (city, fl), v in calls.items():
    order = sorted(v.items(), key=lambda x: -x[1])
    for i, (d, val) in enumerate(order):
        if d in names:
            per[names[d]].append((val, i + 1, len(order), city, fl))
out = ['# %s: %d logged calls in %d cities; round-17 items valued: %d' % (run, len(calls), len(set(c for c, f in calls)), len(per))]
fl = collections.Counter(f for c, f in calls)
out.append('calls by flags: %s' % dict(fl))
rows = []
for t, v in per.items():
    pos = [x for x in v if x[0] > 0]
    rows.append((max(x[0] for x in v), t, len(v), len(pos), statistics.median(x[0] for x in v), min(x[1] for x in v)))
rows.sort(key=lambda r: -r[0])
out.append('type | batch kind | (city, call) pairs | > 0 | median final | max final | best rank in a call')
for r in rows:
    out.append('%s | %s %s | %d | %d | %s | %d | %d' % (r[1][12:], kind[r[1]][0], kind[r[1]][1], r[2], r[3], r[4], r[0], r[5]))
txt = '\n'.join(out) + '\n'
open(os.path.join(HERE, 'runs', 't3_values_%s.txt' % run), 'w', encoding='utf-8').write(txt)
print('\n'.join(out[:3] + out[3:15] + ['...'] + out[-10:]))
