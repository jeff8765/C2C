"""Average time per player phase over the turns of a bench.log (after START LOAD), for comparing two engines.

    python -I phase_avg.py <bench.log> [<bench.log> ...]
A phase = from one player's turn start to the next player's turn start (its turn processing + its unit moves).
The first turn after the load is left out (caches are cold).
"""
import re
import sys


def phases(path):
    txt = open(path, encoding='latin-1').read().split('START LOAD', 1)[1]
    begins = [(float(m.group(3)), int(m.group(1)), int(m.group(2))) for m in
              re.finditer(r'^P (\d+) begin \(turn (\d+)\) @([\d.]+)', txt, re.M)]
    turns = sorted(set(b[2] for b in begins))
    out = {}
    tsum = {}
    for i, (t, pl, turn) in enumerate(begins[:-1]):
        if turn == turns[0]:
            continue
        nxt = begins[i + 1]
        key = 'AI civs' if 0 < pl < 40 else ('own turn start to End Turn' if pl == 0 else 'player %d' % pl)
        out.setdefault(key, {}).setdefault(turn, 0.0)
        out[key][turn] += nxt[0] - t
    tl = [float(m.group(2)) for m in re.finditer(r'^T (\d+) ([\d.]+) ', txt, re.M)]
    return out, tl


def main(paths):
    res = [phases(p) for p in paths]
    keys = ['AI civs', 'player 40', 'player 41', 'player 42', 'player 49', 'player 50']
    names = {'player 40': 'beasts', 'player 41': 'predators', 'player 42': 'prey', 'player 49': 'Neanderthals',
             'player 50': 'barbarians + new turn'}
    print('%-34s' % 'phase (mean seconds per turn)' + ''.join('%14s' % p.replace('\\', '/').split('/')[-1][:13] for p in paths))
    tot = [0.0] * len(paths)
    for k in keys:
        row = []
        for i, (ph, _) in enumerate(res):
            d = ph.get(k, {})
            # the last turn of a run may be cut off: use the turns all runs have
            common = set(d)
            for ph2, _ in res:
                common &= set(ph2.get(k, {}))
            vals = [d[t] for t in sorted(common)]
            m = sum(vals) / max(1, len(vals))
            tot[i] += m
            row.append((m, len(vals)))
        print('%-34s' % ('%s (%s)' % (names.get(k, k), k) if k in names else k) + ''.join('%10.2f (%d)' % r for r in row))
    print('%-34s' % 'AI phase in all' + ''.join('%14.2f' % t for t in tot))
    print('%-34s' % 'whole turn (hook T lines, mean)' + ''.join('%14.2f' % (sum(tl[1:]) / max(1, len(tl[1:]))) for _, tl in res))


if __name__ == '__main__':
    main(sys.argv[1:])
