# Stage R (r13-bench, 2026-12-05): summarise one bench run for the rivals patch.
#   python r16_summary.py <bench out dir of the run>
# bench.log lines "R13R" (census / CITY / BUILT), BBAI.log (r16 R1 / R2 / R3 lines, settler choices, escort requests),
# ContractBroker.log (Dido's requests).
import os
import re
import sys
from collections import Counter, defaultdict

d = sys.argv[1]
bl = open(os.path.join(d, 'bench.log'), encoding='latin-1').read().splitlines()
lg = os.path.join(d, 'logs')
cen = {}
cities = defaultdict(list)
built = Counter()
human0 = None
for l in bl:
    m = re.search(r'R13R census T(\d+) P(\d+) (.{12}) human (\d) cities (\d+) pop (\d+) found-units alive (\d+)', l)
    if m:
        t, p = int(m.group(1)), int(m.group(2))
        cen[(t, p)] = (m.group(3).strip(), int(m.group(4)), int(m.group(5)), int(m.group(6)), int(m.group(7)))
    m = re.search(r'R13R CITY T(\d+) P(\d+) ', l)
    if m:
        cities[int(m.group(2))].append(int(m.group(1)))
    m = re.search(r'R13R BUILT T(\d+) P(\d+) ', l)
    if m:
        built[int(m.group(2))] += 1
turns = sorted(set(k[0] for k in cen))
players = sorted(set(k[1] for k in cen))
print('census turns', turns)
for p in players:
    row = [cen.get((t, p)) for t in turns]
    nm = [r for r in row if r][0][0]
    print('P%-2d %-12s human %d cities %s found-alive %s built %d new-city turns %s' % (p, nm, [r for r in row if r][0][1],
          '/'.join(str(r[2]) if r else '-' for r in row), '/'.join(str(r[4]) if r else '-' for r in row), built[p], cities[p]))
T = {}
for l in bl:
    m = re.match(r'T (\d+) ([\d.]+)', l)
    if m:
        T[int(m.group(1))] = float(m.group(2))
v = sorted(T.values())
if v:
    print('turns %d, seconds per turn mean %.2f median %.2f max %.2f' % (len(v), sum(v) / len(v), v[len(v) // 2], v[-1]))
bb = os.path.join(lg, 'BBAI.log')
c = Counter()
r16p = Counter()
ex = defaultdict(list)
first = {}
cur = [None, None]
if os.path.isfile(bb):
    for l in open(bb, encoding='latin-1'):
        m = re.search(r'Player (\d+) \(.*\) setTurnActive for turn (\d+)', l)
        if m:
            cur = [int(m.group(1)), int(m.group(2))]
            continue
        if 'Horizons r16' in l:
            k = re.search(r'Horizons r16 (R\d|early settler|early escort)', l).group(1)
            c[k] += 1
            m = re.search(r'of player (\d+)', l)
            p = int(m.group(1)) if m else cur[0]     # R1 lines name a city: the player whose turn is active
            r16p[(k, p)] += 1
            first.setdefault(k, (cur[1], p))
            if len(ex[k]) < 4:
                ex[k].append(l.strip()[:230])
        elif 'requesting defensive escort' in l:
            c['requesting defensive escort'] += 1
            if len(ex['esc']) < 3:
                ex['esc'].append(l.strip()[:200])
        elif 'reason: settler needed' in l or 'UNITAI_SETTLE' in l and 'builds unit' in l:
            c['settler chosen (any reason)'] += 1
print('BBAI counts', dict(c))
print('r16 lines per (item, player)', sorted(r16p.items()))
print('first r16 line per item (turn, player)', first)
for k, L in ex.items():
    for s in L:
        print('  ex %s: %s' % (k, s))
cb = os.path.join(lg, 'ContractBroker.log')
if os.path.isfile(cb):
    cc = Counter()
    for l in open(cb, encoding='latin-1'):
        if '<Dido>' in l:
            if 'Assessed' in l:
                cc['Dido Assessed'] += 1
            elif 'satisfied' in l:
                cc['Dido satisfied'] += 1
            elif 'Current Work requests' in l:
                cc['Dido current-requests lines'] += 1
        if 'satisfied by unit' in l:
            cc['any satisfied'] += 1
    print('ContractBroker', dict(cc))
