"""Round 15 bench U4 (r14-bench, 2026-12-06): checks a time-lapse run against plan/ships_r15.tsv and plan section B.

    python -I t4_check.py <run> <SPEED> <speed percent>     e.g. r15_U4a ULTRAFAST 25
Reads HZ\\bench\\out\\<run>\\ (bench.log lines R15L, news.tsv, ledger.tsv, markers.tsv).
"""
import math
import os
import re
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
run, SP, pct = sys.argv[1], sys.argv[2], int(sys.argv[3])
OUT = os.path.join(HZ, 'bench', 'out', run)
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(HZ, 'content', 'r15', 'plan', 'ships_r15.tsv'), encoding='utf-8')]
H = rows[0]
SH = {r[0]: dict(zip(H, r)) for r in rows[1:]}


def ceil_div(a, b):
    return -((-a) // b)


S = [0]
for y in (80, 200, 350):
    n = max(1, ceil_div(y * pct, 1000))
    n = max(n, S[-1] + 2)
    S.append(n)
print('stage offsets at %s (%d%%): %s' % (SP, pct, S))

# ledger rows at the last turn
led = [l.rstrip('\n').split('\t', 1) for l in open(os.path.join(OUT, 'ledger.tsv'), encoding='latin-1')]
last = led[-1][1]
L = {}
for part in last.split(' | '):
    m = re.match(r'(\w+):o(\d+) L(-?\d+) T(\d+) D(\d+) st(\d+) next (\S+) news \[(.*)\]', part)
    if m:
        L[m.group(1)] = dict(o=int(m.group(2)), L=int(m.group(3)), T=int(m.group(4)), D=int(m.group(5)), st=int(m.group(6)),
                             news=[int(x) for x in m.group(8).split(',')])
news = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'news.tsv'), encoding='latin-1')] if os.path.exists(os.path.join(OUT, 'news.tsv')) else []
bad = 0
for k, e in sorted(L.items()):
    s = SH[k]
    T = int(s['T_' + SP])
    D = int(s['delay_' + SP])
    exp = [e['L'] + T + S[i] + D for i in range(4)]
    got = {}
    for n in news:
        if n[2] == k:
            got[int(n[3])] = (int(n[0]), n[4], int(n[1]))
    ok = e['T'] == T and e['D'] == D and e['news'] == exp
    seen = [got.get(i + 1, (None,))[0] for i in range(4)]
    okseen = all(seen[i] is None or seen[i] == exp[i] for i in range(4))
    if not (ok and okseen):
        bad += 1
    print('%-16s owner %d L %d  T %d (tsv %d)  D %d (tsv %d)  news by ledger %s  expected %s  handled on %s  kinds %s  %s' % (
        k, e['o'], e['L'], e['T'], T, e['D'], D, e['news'], exp, seen, [got.get(i + 1, (0, '-'))[1] for i in range(4)],
        (ok and okseen) and 'OK' or 'FAIL'))
print('news check: %d of %d ships failed' % (bad, len(L)))

# marker values against plan B (cumulative values per stage)
PLAN = {'worldship': [(60, 40, 0, 0, 0, 1), (120, 80, 1, 0, 0, 1), (240, 160, 2, 1, 1, 1), (400, 250, 3, 2, 1, 4)],
        'seedship': [(40, 60, 0, 0, 0, 1), (80, 120, 0, 1, 0, 1), (160, 240, 1, 2, 1, 1), (250, 400, 2, 3, 1, 4)]}
mk = [l.rstrip('\n').split('\t') for l in open(os.path.join(OUT, 'markers.tsv'), encoding='latin-1')]
mh = mk[0]
nb = 0
for r in mk[1:]:
    d = dict(zip(mh, r))
    key = d['type'][len('BUILDING_HZ_LV_'):-3]
    st = int(d['type'][-1])
    kind = SH[key]['kind']
    want = PLAN[kind][st - 1]
    have = (int(d['culture']), int(d['research']), int(d['global_culture_pct']), int(d['global_research_pct']), int(d['global_happy']), int(d['gp_points']))
    unit = d['gp_unit']
    wunit = kind == 'worldship' and 'UNIT_ARTIST' or 'UNIT_SCIENTIST'
    if have != want or unit != wunit or d['cost'] != '-1':
        nb += 1
        print('MARKER %s %s: engine %s %s cost %s; plan %s %s' % (d['type'], kind, have, unit, d['cost'], want, wunit))
print('markers against plan B: %d of %d differ' % (nb, len(mk) - 1))
