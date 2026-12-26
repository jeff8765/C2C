"""T3 turn time (r17-bench, 2026-12-19; read only): per run the phase split of every turn (perf14 table.py's method:
"P <n> begin" lines of bench.log; the first turn after the load and the cut-off last turn left out), the player's wait =
every phase but player 0's own (under autoplay the own phase holds the contract-broker work a human seat does not do -
memory note turn-growth-survey), memory (memwatch11) and the PC's other load (loadwatch11).

    python -B t3_time_r17.py <run> [<run> ...]  -> R17/bench/runs/t3_time.txt
"""
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(HZ, 'bench', 'out')
R11 = os.path.join(HZ, 'bench', 'r11tools', 'runs')


def grp(p):
    if p == 0:
        return 'own'
    if p < 40:
        return 'aiciv'
    if p <= 42:
        return 'animals'
    if p <= 49:
        return 'npc'
    return 'barbnew'


def one(run):
    txt = open(os.path.join(OUT, run, 'bench.log'), encoding='latin-1').read().split('START LOAD', 1)[1]
    ev = [(float(m.group(3)), int(m.group(1)), int(m.group(2))) for m in re.finditer(r'^P (\d+) begin \(turn (\d+)\) @([\d.]+)', txt, re.M)]
    turns = sorted(set(e[2] for e in ev))
    ph = {}
    for i, (t, p, turn) in enumerate(ev[:-1]):
        ph.setdefault(turn, {}).setdefault(grp(p), 0.0)
        ph[turn][grp(p)] += ev[i + 1][0] - t
    use = [t for t in turns if t != turns[0] and t != turns[-1]]
    per = {}
    for t in use:
        d = ph[t]
        per[t] = (sum(d.values()), sum(v for k, v in d.items() if k != 'own'), d.get('aiciv', 0), d.get('animals', 0), d.get('barbnew', 0), d.get('own', 0))
    mem = open(os.path.join(R11, 'mem_%s.txt' % run), encoding='latin-1').read()
    pk = re.search(r'peak virtual (\d+) MB', mem)
    ws = [int(x) for x in re.findall(r'ws (\d+) private', mem)]
    ld = open(os.path.join(R11, 'load_%s.txt' % run), encoding='latin-1').read()
    oth = [float(x) for x in re.findall(r' others ([\d.]+)', ld)]
    return per, (int(pk.group(1)) if pk else -1), (max(ws) if ws else -1), (statistics.mean(oth) if oth else -1)


out = ['run | turns | whole turn | WAIT (all but own) | AI civs | animals | barb + new turn | own (autoplay artefact) | peak virtual MB | peak ws MB | others % of PC']
res = {}
for r in sys.argv[1:]:
    per, pk, ws, oth = one(r)
    res[r] = per
    m = [statistics.mean(v[k] for v in per.values()) for k in range(6)]
    out.append('%s | %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %d | %d | %.1f' % (r, len(per), m[0], m[1], m[2], m[3], m[4], m[5], pk, ws, oth))
out.append('')
out.append('per turn WAIT (s): ' + ' ; '.join('%s: %s' % (r, ' '.join('%d=%.2f' % (t, v[1]) for t, v in sorted(res[r].items()))) for r in res))
txt = '\n'.join(out) + '\n'
open(os.path.join(HERE, 'runs', 't3_time.txt'), 'w', encoding='utf-8').write(txt)
print(txt)
