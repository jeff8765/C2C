# WI audit: rule_wi.check() repeated on plots that carry a feature with a yield. A live improvement whose every build
# removes the feature is valued WITHOUT it (bIgnoreFeature), one that keeps it WITH it; the WI candidate keeps it
# (its builds remove nothing). A live improvement can only STAND on such a plot if it keeps the feature.
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wi_features as F   # noqa: E402  (sets up paths, parses builds; prints its own table first)
C, N, D = F.C, F.N, F.D
import rule_wi as RW      # noqa: E402
from techclosure import closure  # noqa: E402


def removes_always(L, f):
    lb = F.live_b.get(L, [])
    return bool(lb) and all(f in r for _, r in lb)


problems = []
for m in N.IMPS:
    imp = 'IMPROVEMENT_HZ_' + m['key']
    shapes = ["flat"] if (m["water"] or m.get("flat")) else ["flat", "hills"]
    for ter in m['terrains']:
        feats = [(f, v['yields']) for f, v in D['feature'].items() if ter in v['terrains'] and v.get('noimp') != '1'
                 and any(int(x or 0) for x in (v['yields'] or []))]
        for f, fy in feats:
            for shape in shapes:
                lives = RW.live_valid(ter, shape)
                rung_sets = []
                for n in range(len(m["rungs"]) + 1):
                    rung_sets += list(itertools.combinations([t for t, _ in m["rungs"]], n))
                for S in rung_sets:
                    K0 = closure([m["tech"]] + list(S))
                    states = [K0]
                    for L in lives:
                        need = RW.live_needs(L, ter)
                        if need:
                            states.append(K0 | closure(need))
                    for K in states:
                        mv, my = RW.val(ter, C.add(m["yields"], fy), m["rungs"], K)
                        standing, buildable = [], []
                        for L in lives:
                            v = D["imp"][L]
                            if v["tech"] and v["tech"] not in K:
                                continue
                            bl = [b for b in RW.builds_of(L, ter) if all(t in K for t in b[0])]
                            if not bl:
                                continue
                            rem = removes_always(L, f)
                            lv, ly = RW.val(ter, v["yields"] if rem else C.add(v["yields"], fy), v["techyields"], K)
                            if not rem:
                                standing.append((lv, L))
                            sure = [b for b in bl if not b[1]]
                            if sure:
                                buildable.append((lv, L, min(b[2] for b in sure)))
                        if not standing:
                            continue
                        lo = min(standing)
                        better = [b for b in buildable if b[0] > mv]
                        if mv > lo[0] and not better:
                            problems.append('%s on %s/%s with %s: worth %d, beats standing %s (%d); best live %d; '
                                            'rungs %s' % (m['key'], ter, shape, f, mv, lo[1], lo[0],
                                                          max([b[0] for b in buildable] or [0]), S))
                        elif mv > lo[0] and m["build"]["cost"] < min(b[2] for b in better):
                            problems.append('%s on %s/%s with %s: gold rule' % (m['key'], ter, shape, f))
for p in sorted(set(problems)):
    print('FEATURE RULE', p)
print('FEATURE RULE PROBLEMS %d' % len(set(problems)))
