"""T11 (r14-bench, 2026-12-06): compare two r14_T11_save.py dumps and explain every difference.

    python -I t11_dumps.py <runA> <tagA> <runB> <tagB> [explain]     (HZ/bench/out/<run>/dump_<tag>.tsv)

Prints: rows only in one dump, differing P / C / B rows. With 'explain' (A = rebuilt16, B = rebuilt17, both after a
recalculation): every differing B row must be diff = A - B > 0 in each commerce, at most the owner's per-building total
O(T, c) = sum over the owner's cities where a source S is ACTIVE (dump B rows, B's active flag) of S's
GlobalBuildingExtraCommerces for (T, c) (gbec.tsv), and a sum of some of those per-source-city shares (a doubled share);
every differing C row: base commerce difference = the sum of that city's B differences, yields / happy / health equal.
"""
import collections
import itertools
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"


def load(run, tag):
    P, C, Bm = {}, {}, {}
    for line in open(os.path.join(HZ, 'bench', 'out', run, 'dump_%s.tsv' % tag), encoding='latin-1'):
        x = line.rstrip('\n').split('\t')
        if x[0] == 'P':
            P[x[1]] = x[2:]
        elif x[0] == 'C':
            C[tuple(x[1:4])] = x[4:]
        elif x[0] == 'B':
            Bm[tuple(x[1:5])] = (list(map(int, x[5].split())), list(map(int, x[6].split())), int(x[7]))
    return P, C, Bm


def nums(field):
    return list(map(int, field.split(' ', 1)[1].split()))


def main():
    ra, ta, rb, tb = sys.argv[1:5]
    explain = len(sys.argv) > 5
    Pa, Ca, Ba = load(ra, ta)
    Pb, Cb, Bb = load(rb, tb)
    out = []
    w = out.append
    w('# %s/%s vs %s/%s: players %d/%d, cities %d/%d, city-buildings %d/%d' % (ra, ta, rb, tb, len(Pa), len(Pb), len(Ca), len(Cb), len(Ba), len(Bb)))
    w('cities only in A %d, only in B %d; buildings only in A %d, only in B %d' % (len(set(Ca) - set(Cb)), len(set(Cb) - set(Ca)), len(set(Ba) - set(Bb)), len(set(Bb) - set(Ba))))
    dP = [k for k in Pa if k in Pb and Pa[k] != Pb[k]]
    dC = [k for k in Ca if k in Cb and Ca[k] != Cb[k]]
    dB = [k for k in Ba if k in Bb and Ba[k] != Bb[k]]
    w('differing: players %d, cities %d, city-buildings %d' % (len(dP), len(dC), len(dB)))
    for k in dP:
        w('  P %s: %s | %s' % (k, Pa[k], Pb[k]))
    if not explain:
        for k in dC[:40]:
            w('  C %s: %s | %s' % (k, Ca[k], Cb[k]))
        for k in dB[:60]:
            w('  B %s: %s | %s' % (k, Ba[k], Bb[k]))
    else:
        g = collections.defaultdict(list)
        for line in open(os.path.join(HZ, 'bench', 'out', rb, 'gbec.tsv'), encoding='latin-1'):
            s, t, c, v = line.rstrip('\n').split('\t')
            g[(t, int(c))].append((s, int(v)))
        # per player: active sources (count of cities) in B's dump
        act = collections.Counter()
        for k, v in Bb.items():
            if v[2]:
                act[(k[0], k[3])] += 1
        ok = 0
        bad = []
        bydiff = collections.Counter()
        for k in dB:
            p, x, y, t = k
            ca, sa, aa = Ba[k]
            cb, sb, ab = Bb[k]
            why = []
            good = aa == ab
            for c in range(4):
                d = ca[c] - cb[c]
                if d == 0:
                    continue
                shares = []
                for s, v in g.get((t, c), []):
                    shares += [v] * act[(p, s)]
                O = sum(shares)
                sub = d > 0 and d <= O and any(sum(cmb) == d for r in range(1, len(shares) + 1) for cmb in itertools.combinations(shares, r)) if len(shares) <= 12 else (0 < d <= O)
                if not sub:
                    good = False
                stored = sa[c] - sb[c]
                why.append('c%d diff %+d (stored %+d) O=%d shares %s' % (c, d, stored, O, shares))
                bydiff[(t, c, d)] += 1
            if good:
                ok += 1
            else:
                bad.append('  B %s %s: A %s/%s/%d B %s/%s/%d %s' % (k[0], '%s,%s' % (x, y), ca, sa, aa, cb, sb, ab, '; '.join(why)))
        w('B rows explained as doubled shares removed (0 < A - B <= O, a sum of per-source shares, same active flag): %d of %d' % (ok, len(dB)))
        for b in bad[:40]:
            w(b)
        w('differences by (building, commerce, A - B): %s' % sorted(bydiff.items(), key=lambda kv: -kv[1])[:40])
        # city rows
        cok = 0
        cbad = []
        for k in dC:
            fa, fb = Ca[k], Cb[k]
            same_rest = fa[3:] == fb[3:] and fa[2] == fb[2]
            base_a, base_b = nums(fa[1]), nums(fb[1])
            sumd = [0, 0, 0, 0]
            for kb in dB:
                if kb[:3] == k:
                    for c in range(4):
                        sumd[c] += Ba[kb][0][c] - Bb[kb][0][c]
            okc = same_rest and [base_a[c] - base_b[c] for c in range(4)] == sumd
            if okc:
                cok += 1
            else:
                cbad.append('  C %s: A %s | B %s; sum of B-row diffs %s' % (k, fa, fb, sumd))
        w('C rows whose base commerce difference = the sum of their B-row differences and whose modifiers / yields / happy / health are equal: %d of %d' % (cok, len(dC)))
        for b in cbad[:30]:
            w(b)
        w('players differing (commerce rates follow the cities): %d' % len(dP))
    txt = '\n'.join(out)
    print(txt)
    open(os.path.join(HZ, 'content', 'r14', 'bench', 'runs', 't11_cmp_%s_%s_%s_%s.txt' % (ra, ta, rb, tb)), 'w', encoding='utf-8').write(txt + '\n')


main()
