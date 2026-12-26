# Round 9 bench (r9-bench, 2026-11-16): Stage 3 offline - new Sol maps with round 9 against the same seeds without it.
#   python map_report.py
# r9s3_<d|s><seed> = the stage runs, r9b3_<d|s><seed> = the round-8 game, same seeds (firmament_map.py scn_base=1).
# Lines "R9 OK" / "R9 FAIL" / "R9".
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'out')
res = {'ok': 0, 'fail': 0}


def check(test, cond, msg):
    res['ok' if cond else 'fail'] += 1
    print('R9 %s %s %s' % ('OK' if cond else 'FAIL', test, msg))


def bonuses(run):
    p = os.path.join(OUT, run, 'map_bonuses.tsv')
    if not os.path.isfile(p):
        return None
    out = {}
    for l in io.open(p, encoding='latin-1').read().splitlines()[1:]:
        v = l.split('\t')
        out[v[0]] = (int(v[1]), int(v[3]) if len(v) > 3 else 0)
    return out


def widths(run):
    p = os.path.join(OUT, run, 'glyph_widths.tsv')
    out = {}
    for l in io.open(p, encoding='latin-1').read().splitlines()[1:]:
        v = l.split('\t')
        out[int(v[0])] = [int(x) for x in v[1:]]
    return out


def main():
    for size, seeds in (('d', (1, 2, 3)), ('s', (1, 2, 3))):
        new = dict([(k, bonuses('r9s3_%s%d%s' % (size, k, (size, k) == ('d', 1) and 'c' or ''))) for k in seeds])   # seed 1 Duel: the final run r9s3_d1c
        old = dict([(k, bonuses('r9b3_%s%d' % (size, k))) for k in seeds])
        if [k for k in seeds if not new[k] or not old[k]]:
            print('R9 MAP %s: runs missing' % size)
            continue
        # live resources that stand in open space on any baseline map (P2K's space resources and the pack's own)
        space = sorted(set(b for k in seeds for b, (n, sp) in old[k].items() if sp > 0))
        rows = []
        out = []
        for b in space:
            on = [old[k].get(b, (0, 0))[1] for k in seeds]
            nn = [new[k].get(b, (0, 0))[1] for k in seeds]
            rows.append('%s %s -> %s' % (b.replace('BONUS_', ''), on, nn))
            if min(nn) < min(on) - 1 or max(nn) > max(on) + 1:
                out.append(b)
        name = size == 'd' and 'Duel' or 'Standard'
        print('R9 G3 %s, three seeds, copies in open space of each live resource, without round 9 -> with it: %s' % (name, '; '.join(rows)))
        check('G3', not out, '%s: every live resource of open space keeps its range over the three seeds (one copy of slack) - outside: %s' % (name, out or 'none'))
        tot_o = [sum(n for b, (n, sp) in old[k].items() if not b.startswith('BONUS_HZ_') or b in old[k]) for k in seeds]
        tot_n = [sum(n for b, (n, sp) in new[k].items() if b in old[k]) for k in seeds]
        print('R9 G3 %s: live map resources in all (the same Types), per seed: %s -> %s' % (name, tot_o, tot_n))
    w0, w1 = widths('r9b3_d1'), widths('r9s3_d1c')
    diff = [c for c in sorted(w0) if w0[c] != w1.get(c)]
    check('G2', diff == list(range(575, 589)), 'glyph widths 240-1100 at font sizes 1-4, the round-8 game (r9b3_d1) against round 9 (r9s3_d1c): changed exactly '
          'the codes %s (%s -> %s)' % (diff[:20], w0.get(575), w1.get(575)))
    print('R9 MAPREPORT ok=%d fail=%d' % (res['ok'], res['fail']))


if __name__ == '__main__':
    main()
