"""Round 9 Stage 5: per-civilization table and turn times from bench\\out\\<run>\\bench.log (firmament_ai.py marks).

python s5report.py r9s5_r9 [r9s5_base]
"""
import ast
import collections
import os
import re
import statistics
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def marks(run):
    rows = collections.OrderedDict()
    built = []
    times = []
    for line in open(os.path.join(B, 'out', run, 'bench.log'), encoding='latin-1', errors='replace'):
        m = re.match(r'R9 AI (t\+\d+)[^:]*: (charters=.*|cities=.*)$', line.rstrip())
        if m:
            d = dict(kv.split('=', 1) for kv in m.group(2).split('; ') if '=' in kv)
            rows.setdefault(m.group(1), {})[int(d['player'])] = d
            continue
        m = re.match(r'R9 AI round-9 buildings completed in the game: (\d+) (.*)$', line.rstrip())
        if m:
            built = ast.literal_eval(m.group(2))
            continue
        m = re.match(r'T (\d+) ([\d.]+) players=\d+ cities=(\d+) units=(\d+) pop=(\d+)', line)
        if m:
            times.append((int(m.group(1)), float(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5))))
    return rows, built, times


def tt(times, label):
    if not times:
        return
    x = [t[1] for t in times[1:]]
    print('%s: %d turns %d-%d, turn time mean %.1f s, median %.1f s, max %.1f s, total %.0f s; last: cities %d units %d pop %d'
          % (label, len(times), times[0][0], times[-1][0], statistics.mean(x), statistics.median(x), max(x), sum(x),
             times[-1][2], times[-1][3], times[-1][4]))
    for a, b in ((0, 25), (25, 50), (50, 75), (75, 101)):
        y = [t[1] for t in times[1:] if a <= t[0] - times[0][0] < b]
        if y:
            print('   t+%d..%d mean %.1f s' % (a, b - 1, statistics.mean(y)))


def main(run, base=None):
    rows, built, times = marks(run)
    last = list(rows.keys())[-1]
    print('run %s, marks %s, last %s' % (run, list(rows.keys()), last))
    per = collections.defaultdict(list)
    for t, p, era, b, batch, orb in built:
        per[p].append((t, era, b, batch, orb))
    print('round-9 buildings completed: %d, by %d of %d civilizations; by batch %s; by era %s; in orbital cities %d'
          % (len(built), len(per), len(rows[last]), dict(collections.Counter(x[4] for x in built)),
             dict(collections.Counter(x[2] for x in built)), sum(1 for x in built if x[5])))
    print('player civ | r9 done | first turn | charters | late non-r9 bldgs in orbit | r9 buildable | orbpop | orbprod | cheapest r9')
    for p, d in sorted(rows[last].items()):
        done = per.get(p, [])
        print('%d %s | %d | %s | %s | %s | %s | %s | %s | %s' % (p, d['civ'], len(done), done and 't+%d' % (done[0][0] - times[0][0]) or '-',
              d.get('charters'), d.get('late_live_in_orbital'), d.get('r9_buildable'), d.get('orbpop'), d.get('orbprod'), d.get('cheapest')))
    print('by mark: r9 built (sum), late non-r9 in orbit (sum), orbpop (mean), orbprod (mean)')
    for t, r in rows.items():
        v = list(r.values())
        print('  %s: r9 %s, late %d, orbpop %.0f, orbprod %.0f, era %s' % (t, sum(int(x.get('r9_built', 0)) for x in v),
              sum(int(x['late_live_in_orbital']) for x in v), statistics.mean(int(x['orbpop']) for x in v),
              statistics.mean(int(x['orbprod']) for x in v), sorted(set(x['era'] for x in v))))
    tt(times, run)
    if base:
        rb, _, tb = marks(base)
        tt(tb, base)
        lb = list(rb.keys())[-1]
        for t in rb:
            if t in rows:
                v = list(rb[t].values())
                w = list(rows[t].values())
                print('  %s: late non-r9 in orbit base %d / r9 %d; orbpop base %.0f / r9 %.0f; orbprod base %.0f / r9 %.0f; cities base %d / r9 %d'
                      % (t, sum(int(x['late_live_in_orbital']) for x in v), sum(int(x['late_live_in_orbital']) for x in w),
                         statistics.mean(int(x['orbpop']) for x in v), statistics.mean(int(x['orbpop']) for x in w),
                         statistics.mean(int(x['orbprod']) for x in v), statistics.mean(int(x['orbprod']) for x in w),
                         sum(int(x['cities']) for x in v), sum(int(x['cities']) for x in w)))


if __name__ == '__main__':
    main(*sys.argv[1:3])
