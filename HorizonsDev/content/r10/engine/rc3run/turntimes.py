# turntimes.py: mean turn time over turn ranges and the game size at given turns, from bench.log "T <turn> <sec> ...
# cities=N units=N pop=N" lines.  python turntimes.py <bench.log> [<bench.log> ...]   (r10-bench, 2026-11-17, F9b-2)
import re, sys
for path in sys.argv[1:]:
    rows = {}
    for line in open(path, encoding='latin-1'):
        m = re.match(r'T (\d+) ([\d.]+) .*?cities=(\d+) units=(\d+) pop=(\d+)', line)
        if m:
            rows[int(m.group(1))] = (float(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)))
    if not rows:
        print('%s: no T lines' % path)
        continue
    ts = sorted(rows)
    last = ts[-1]

    def mean(a, b):
        v = [rows[t][0] for t in ts if a <= t <= b]
        return (sum(v) / len(v), len(v)) if v else (float('nan'), 0)
    print('== %s: turns %d-%d (%d T lines)' % (path, ts[0], last, len(ts)))
    for a, b in ((740, 789), (890, 939), (last - 49, last)):
        m, n = mean(a, b)
        print('  mean turn time T %d-%d: %.2f s (%d turns)' % (a, b, m, n))
    for t in (790, 890, 940, last):
        if t in rows:
            s, c, u, p = rows[t]
            print('  T %d: cities %d, units %d, pop %d (turn %.1f s)' % (t, c, u, p, s))
    print('  total turn time: %.0f s' % sum(rows[t][0] for t in ts))
