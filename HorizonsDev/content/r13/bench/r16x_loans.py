# Stage R2 (r13-bench, 2026-12-05): the rc3 lending rule in one bench run, read from its logs.
#   python r16x_loans.py <bench out dir> <citypos log (bench.log of a run with R13R3 CITYPOS lines)>
# Turn of a log line = the last BBAI "setTurnActive for turn N" before its timestamp (one process clock for all logs).
# A loan = a ContractBroker "found work at (x,y) [to join S]" line whose S is a settler of an R2 / R3 line.
# The lending city = the lender's city nearest the unit's plot at the loan (within 2 plots), cities from CITYPOS (load)
# and the run's own "R13R CITY ... founded <name> at (x,y)" lines. Check: that city's "City <name> requests <n> floating
# defender strength" BBAI lines on turns t+1 and t+2.
import bisect
import os
import re
import sys
from collections import defaultdict

d = sys.argv[1]
lg = os.path.join(d, 'logs')
TS = re.compile(r'^\[(\d+\.\d+)\]')


def lines(name):
    return open(os.path.join(lg, name), encoding='latin-1').read().splitlines()


bb = lines('BBAI.log')
cb = lines('ContractBroker.log')
marks = []
for l in bb:
    m = TS.match(l)
    t = re.search(r'setTurnActive for turn (\d+)', l)
    if m and t:
        marks.append((float(m.group(1)), int(t.group(1))))
marks.sort()
mt = [x[0] for x in marks]


def turnOf(l):
    m = TS.match(l)
    if not m:
        return None
    k = bisect.bisect_right(mt, float(m.group(1))) - 1
    return marks[k][1] if k >= 0 else None


cities = {}   # (x,y) -> (owner, name)
for l in open(sys.argv[2], encoding='latin-1'):
    m = re.search(r'R13R3 CITYPOS P(\d+) (\d+) (\d+) (.*)$', l)
    if m:
        cities[(int(m.group(2)), int(m.group(3)))] = (int(m.group(1)), m.group(4).strip())
for l in open(os.path.join(d, 'bench.log'), encoding='latin-1'):
    m = re.search(r'R13R CITY T\d+ P(\d+) \S+ founded (.*) at \((\d+),(\d+)\)', l)
    if m:
        cities[(int(m.group(3)), int(m.group(4)))] = (int(m.group(1)), m.group(2).strip())

settlers = set()
for l in bb:
    m = re.search(r'Settler \((\d+)\) of player \d+ .*\(Horizons r16 R[23]\)', l)
    if m:
        settlers.add(m.group(1))

floating = defaultdict(set)   # city name -> turns
for l in bb:
    m = re.search(r'City (.+?) requests (\d+) floating defender strength', l)
    if m:
        floating[m.group(1).strip()].add(turnOf(l))

loans = []
for l in cb:
    m = re.search(r'Unit (.+?) \((\d+)\) for player (\d+) \(.*\) at \((\d+),(\d+)\) found work at \((\d+),(\d+)\) \[to join (\d+)\]', l)
    if m and m.group(8) in settlers:
        loans.append((turnOf(l), int(m.group(3)), m.group(1), m.group(2), (int(m.group(4)), int(m.group(5))), (int(m.group(6)), int(m.group(7))), m.group(8)))


def cityOf(owner, xy):
    best = None
    for (x, y), (o, n) in cities.items():
        if o != owner:
            continue
        dd = max(abs(x - xy[0]), abs(y - xy[1]))
        if dd <= 2 and (best is None or dd < best[0]):
            best = (dd, n)
    return best


bad = 0
print('loans to settlers (found work ... to join a settler of an R2 / R3 line): %d' % len(loans))
for t, p, nm, uid, xy, to, s in loans:
    c = cityOf(p, xy)
    if c is None:
        print('  T%s P%d %s %s at %s -> settler %s: no city of P%d within 2 plots (a field unit)' % (t, p, nm, uid, xy, s, p))
        continue
    hit = sorted(x for x in floating.get(c[1], ()) if x is not None and t is not None and t + 1 <= x <= t + 2)
    if hit:
        bad += 1
    print('  T%s P%d %s %s at %s (city %s, %d plot(s)) -> settler %s at %s: floating-defender requests of %s on t+1 / t+2: %s' % (
        t, p, nm, uid, xy, c[1], c[0], s, to, c[1], hit or 'none'))
print('loans from a city that asked for floating defenders on the two turns after: %d' % bad)
nl = defaultdict(int)
for l in cb:
    m = re.search(r'Horizons r16 R3: unit (\d+) not lent to settler (\d+): (.*?) \(logged', l)
    if m:
        nl[(m.group(1), m.group(2), m.group(3))] += 1
print('"not lent" lines %d, distinct (unit, settler, reason) %d, max per key %d; reasons %s' % (sum(nl.values()), len(nl), max(nl.values() or [0]),
      sorted(set(k[2] for k in nl))))
refused = set(k[0] for k in nl)
later = [l for l in loans if l[3] in refused]
print('loans of a unit refused before: %d %s' % (len(later), [(x[0], x[3], x[6]) for x in later[:8]]))
r4 = defaultdict(int)
for l in bb:
    m = re.search(r'\(Horizons r16 R4\) settler (\d+)', l)
    if m:
        r4[m.group(1)] += 1
print('R4 lines per settler %s' % dict(r4))
for s in r4:
    got = [x for x in loans if x[6] == s]
    print('  settler %s escorts lent / joined: %s' % (s, [(x[0], x[2], x[3]) for x in got]))
# summary: per lending city, how often it asks for floating defenders at all (the base rate) vs after its loans
T0 = min(m[1] for m in marks)
T1 = max(m[1] for m in marks)
span = T1 - T0 + 1
by = defaultdict(list)
for t, p, nm, uid, xy, to, s in loans:
    c = cityOf(p, xy)
    if c is not None and t is not None:
        by[c[1]].append((t, c[0], uid))
print('per city: loans (on the city plot / 1-2 plots out), turns with a floating request after a loan (t+1..t+2) / turns watched, base rate over the run')
for n, L in sorted(by.items(), key=lambda kv: -len(kv[1])):
    watch = set()
    for t, dd, uid in L:
        watch.update([t + 1, t + 2])
    fl = floating.get(n, set())
    hit = len([x for x in watch if x in fl])
    print('  %-14s loans %3d (%d / %d) | after-loan turns with a request %d / %d | base %d / %d turns' % (n, len(L), len([x for x in L if x[1] == 0]), len([x for x in L if x[1] > 0]),
          hit, len(watch), len([x for x in fl if x is not None]), span))
same = defaultdict(int)
for x in loans:
    same[(x[3], x[6])] += 1
print('the same unit lent to the same settler more than once: %d pairs, max %d times' % (len([k for k in same if same[k] > 1]), max(same.values() or [0])))
per = defaultdict(int)
for x in loans:
    per[x[6]] += 1
print('loans per settler: %s' % sorted(per.items(), key=lambda kv: -kv[1])[:10])
# garrison (r13_R2Xa2 on: "R13R GARRISON T<turn> name=n ..." at each turn start, gated-size AI majors only)
gar = {}
for l in open(os.path.join(d, 'bench.log'), encoding='latin-1'):
    m = re.search(r'R13R GARRISON T(\d+) (.*)$', l)
    if m:
        t = int(m.group(1))
        for kv in m.group(2).split():
            if '=' in kv:
                k, v = kv.rsplit('=', 1)
                gar[(k.replace('_', ' '), t)] = int(v)
if gar:
    zero = []
    seen = 0
    for t, p, nm, uid, xy, to, s in loans:
        c = cityOf(p, xy)
        if c is None or t is None:
            continue
        g = [gar.get((c[1], t + k)) for k in (0, 1, 2)]
        if g[1] is None and g[2] is None:
            continue
        seen += 1
        if 0 in g[1:]:
            zero.append((t, c[1], c[0], uid, g))
    print('GARRISON: loans with the lending city watched at t+1 / t+2: %d; city garrison 0 on t+1 or t+2 after a loan: %d %s' % (seen, len(zero), zero[:12]))
    ze = sorted(set((k[0], k[1]) for k in gar if gar[k] == 0))
    print('GARRISON: (city, turn) with 0 own defenders on the plot at a turn start, any cause: %d; cities %s' % (len(ze), sorted(set(x[0] for x in ze))))
    q = [(t, gar[('Qosqo', t)]) for t in range(T0, T1 + 1) if ('Qosqo', t) in gar]
    if q:
        print('QOSQO garrison per turn (min %d, max %d): %s' % (min(x[1] for x in q), max(x[1] for x in q), ' '.join('%d:%d' % x for x in q if x[0] % 5 == 0)))
