# Mean turn time (bench.log "T <turn> <seconds>" lines) per run, over all turns and over turns >= a start turn.
#   python -I turn_times.py <bench out> <from turn> <run> ...
import os, sys, re
base, t0 = sys.argv[1], int(sys.argv[2])
for run in sys.argv[3:]:
    ts = []
    for line in open(os.path.join(base, run, 'bench.log'), encoding='latin-1'):
        m = re.match(r'T (\d+) ([\d.]+) ', line)
        if m:
            ts.append((int(m.group(1)), float(m.group(2))))
    a = [s for t, s in ts]
    b = [s for t, s in ts if t >= t0]
    print('%-12s turns %3d  mean %.2f s  (from turn %d: %d turns, mean %.2f s, total %.0f s)' % (run, len(a), sum(a) / max(1, len(a)), t0, len(b), sum(b) / max(1, len(b)), sum(b)))
