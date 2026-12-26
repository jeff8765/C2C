# f10_table.py: the F10 A/B table from bench.log files: mean / median turn time for T 740-769 and 770-799,
# complementaries on AI land at 770 / 800 (EAI USE lines), cities / units / pop and the game fingerprint at the last
# T line (799 = the state entering turn 800), the hook's per-player totals (PL lines) and the turn time not spent in
# any player's turn.   python f10_table.py <bench.log> ...   (r10-bench, 2026-11-17)
import re, sys


def med(v):
    v = sorted(v)
    n = len(v)
    return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0) if n else float('nan')


for path in sys.argv[1:]:
    T = {}
    use = {}
    pl = {}
    for line in open(path, encoding='latin-1'):
        m = re.match(r'T (\d+) ([\d.]+) .*?cities=(\d+) units=(\d+) pop=(\d+).*?fp=(\w+)', line)
        if m:
            T[int(m.group(1))] = (float(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5)), m.group(6))
        m = re.match(r'EAI USE T (\d+): (\d+) complementary', line)
        if m:
            use[int(m.group(1))] = int(m.group(2))
        m = re.match(r'PL +(\d+) (.{24}) +(\d+) +([\d.]+)', line)
        if m:
            pl[int(m.group(1))] = (m.group(2).strip(), float(m.group(4)))
    ts = sorted(T)
    if not ts:
        print('%s: no T lines' % path)
        continue
    a = [T[t][0] for t in ts if 740 <= t <= 769]
    b = [T[t][0] for t in ts if 770 <= t <= 799]
    last = ts[-1]
    tot = sum(T[t][0] for t in ts)
    ptot = sum(v[1] for v in pl.values())
    print('%s: T %d-%d; 740-769 mean %.2f median %.2f (%d); 770-799 mean %.2f median %.2f (%d); comps 770 %s, 800 %s; '
          'T %d cities %d units %d pop %d fp %s; total %.0f s, in player turns %.0f s (player 0 %.0f, AI %.0f), outside %.0f s'
          % (path, ts[0], last, sum(a) / max(1, len(a)), med(a), len(a), sum(b) / max(1, len(b)), med(b), len(b),
             use.get(770, '-'), use.get(800, '-'), last, T[last][1], T[last][2], T[last][3], T[last][4], tot, ptot,
             pl.get(0, ('', 0))[1], ptot - pl.get(0, ('', 0))[1], tot - ptot))
    print('   players: ' + ', '.join('%d %.1f' % (k, pl[k][1]) for k in sorted(pl, key=lambda k: -pl[k][1]) if pl[k][1] >= 1))
