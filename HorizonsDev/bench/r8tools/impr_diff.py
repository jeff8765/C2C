# Round 8 bench owner: what the automated workers changed on player 0's plots in a crescendo_save.py "impr" run.
#   python impr_diff.py <folder with plots_load.tsv and plots_end.tsv> [<out file>]
# Prints (and writes) the improvement and route transitions plot by plot (same x, y in both files).  Stage 2 (WI):
# compare with the baseline in bench\out\r8base - a live improvement type that loses plots to a NEW round-8
# improvement is a content fault of the batch that added it.
import csv, os, sys


def load(p):
    return dict(((r['x'], r['y']), r) for r in csv.DictReader(open(p), delimiter='\t'))


def main():
    d = sys.argv[1]
    a, b = load(os.path.join(d, 'plots_load.tsv')), load(os.path.join(d, 'plots_end.tsv'))
    both = set(a) & set(b)
    lines = ['plots of player 0: %d at load, %d at the end (%d in both, %d new, %d lost)' % (len(a), len(b), len(both), len(set(b) - set(a)), len(set(a) - set(b)))]
    for key, label in (('improvement', 'improvement'), ('route', 'route')):
        tr = {}
        for k in both:
            if a[k][key] != b[k][key]:
                t = (a[k][key], b[k][key])
                tr[t] = tr.get(t, 0) + 1
        lines.append('%s changes on the same plots: %d' % (label, sum(tr.values())))
        for t, n in sorted(tr.items(), key=lambda x: (-x[1], x[0])):
            lines.append('  %4d  %s -> %s' % (n, t[0], t[1]))
    txt = '\n'.join(lines)
    print(txt)
    if len(sys.argv) > 2:
        open(sys.argv[2], 'w').write(txt + '\n')


if __name__ == '__main__':
    main()
