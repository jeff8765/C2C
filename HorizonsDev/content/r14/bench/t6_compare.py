"""T6 comparison (r14-bench, 2026-12-06): AI uptake of round 14 (stage run) beside the uptake of the installed buildings of
the same eras (no-stage run, list ref_base), and the turn-time cost with the scan turns left out.  Offline, read only.

    python -I t6_compare.py <stage run> <base run>     -> R14/bench/runs/t6_compare.txt
NEW = first seen after the start turn (buildings standing at the load are left out).
"""
import collections
import os
import re
import statistics
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R14 = os.path.join(HZ, 'content', 'r14')
ERAS = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information']


def tsv(p):
    rows = [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8', errors='replace') if l.strip()]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


tech = {r['type']: int(r['era']) for r in tsv(os.path.join(HZ, 'bench', 'out', 'r14_T2b', 'tech_dump.tsv'))}
out = []
w = out.append


def uptake(run, ref):
    D = os.path.join(HZ, 'bench', 'out', run)
    log = open(os.path.join(D, 'bench.log'), encoding='utf-8', errors='replace').read()
    t0 = int(re.search(r'R14A START turn (\d+)', log).group(1))
    era = {}
    for r in tsv(ref):
        e = r.get('era')
        era[r['type']] = int(e) if e else tech.get(r['prereq_tech'], -1)
    built = [r for r in tsv(os.path.join(D, 'soak_built.tsv'))]
    could = tsv(os.path.join(D, 'soak_could.tsv'))
    pre = set((r['player'], r['building']) for r in built if int(r['first_turn']) <= t0)
    new = [r for r in built if int(r['first_turn']) > t0]
    c = collections.Counter()
    b = collections.Counter()
    seen = set()
    for r in could + new:
        k = (r['player'], r['building'])
        if k in pre or k in seen:
            continue
        seen.add(k)
        c[era.get(r['building'], -1)] += 1
    for r in new:
        b[era.get(r['building'], -1)] += 1
    return t0, pre, c, b, len(era)


for run, ref, label in ((sys.argv[1], os.path.join(R14, 'bench', 'ref', 'r14_buildings.tsv'), 'round 14 (stage run)'),
                        (sys.argv[2], os.path.join(R14, 'bench', 'ref_base', 'r14_buildings.tsv'), 'installed buildings of eras 2-7 (no-stage run)')):
    t0, pre, c, b, n = uptake(run, ref)
    w('## %s, run %s: %d buildings listed; (civilization, building) pairs standing at the start %d' % (label, run, n, len(pre)))
    w('era\tbuildable (new pairs, ever)\tbuilt (new pairs)\tshare built')
    for e in range(2, 8):
        w('%s\t%d\t%d\t%.1f %%' % (ERAS[e], c[e], b[e], 100.0 * b[e] / c[e] if c[e] else 0))
    tc = sum(c[e] for e in range(2, 8))
    tb = sum(b[e] for e in range(2, 8))
    w('eras 2-7\t%d\t%d\t%.1f %%' % (tc, tb, 100.0 * tb / tc if tc else 0))
    w('')


def turns(run):
    log = open(os.path.join(HZ, 'bench', 'out', run, 'bench.log'), encoding='utf-8', errors='replace').read()
    t0 = int(re.search(r'R14A START turn (\d+)', log).group(1))
    # "P <n> begin (turn T) @<s>" lines: a turn's time = first begin of turn T+1 - first begin of turn T
    first = {}
    for m in re.finditer(r'P \d+ begin \(turn (\d+)\) @([\d.]+)', log):
        t = int(m.group(1))
        if t not in first:
            first[t] = float(m.group(2))
    ts = sorted(first)
    d = {}
    for a, b2 in zip(ts, ts[1:]):
        if b2 == a + 1:
            d[a] = first[b2] - first[a]
    return t0, d


ta, da = turns(sys.argv[1])
tb, db = turns(sys.argv[2])
common = sorted(set(da) & set(db))
# leave out the first turn after the load and the scan turns (k % 5 == 0: the scan runs at BeginGameTurn of those turns)
keep = [t for t in common if t > ta and (t - ta) % 5 not in (0, 4)]
A = [da[t] for t in keep]
B = [db[t] for t in keep]
w('## turn time (from the "P n begin (turn T)" stamps; first turn and scan turns left out: %d turns compared)' % len(keep))
w('stage run %s: mean %.2f s, median %.2f s' % (sys.argv[1], statistics.mean(A), statistics.median(A)))
w('no stage  %s: mean %.2f s, median %.2f s' % (sys.argv[2], statistics.mean(B), statistics.median(B)))
w('difference (stage - no stage): mean %+.2f s (%+.1f %%), median of per-turn differences %+.2f s' % (
    statistics.mean(A) - statistics.mean(B), 100.0 * (statistics.mean(A) / statistics.mean(B) - 1), statistics.median([x - y for x, y in zip(A, B)])))
for lo, hi in ((ta, ta + 70), (ta + 70, ta + 140), (ta + 140, ta + 210)):
    k2 = [t for t in keep if lo < t <= hi]
    if k2:
        w('  turns %d-%d: stage %.2f s, no stage %.2f s (%+.2f s)' % (lo + 1, hi, statistics.mean(da[t] for t in k2), statistics.mean(db[t] for t in k2),
                                                                   statistics.mean(da[t] for t in k2) - statistics.mean(db[t] for t in k2)))
open(os.path.join(R14, 'bench', 'runs', 't6_compare.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
