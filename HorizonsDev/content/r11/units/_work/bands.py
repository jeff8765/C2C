# -*- coding: utf-8 -*-
"""Per-era cost / strength bands of live generic combat units (land Earth, sea, air, space) -> bands.txt"""
import collections, io, os, statistics
from common import U, num, generic, strength, HERE
from roles import era_of, is_space, ERAS
B = collections.defaultdict(list)
for t, r in U.items():
    if not generic(r) or r['_col'] is None or r['_col'] < 19:
        continue
    s = strength(r)
    if s <= 1 or r.get('DefaultUnitAI') in ('UNITAI_WORKER', 'UNITAI_MERCHANT', 'UNITAI_SPY'):
        continue
    d = (r.get('Domain') or '').replace('DOMAIN_', '')
    k = 'space' if is_space(r) else ('sea' if d == 'SEA' else ('air' if d == 'AIR' else 'land'))
    B[(era_of(r['_col']), k)].append((num(r.get('iCost')), s))
with io.open(os.path.join(HERE, 'bands.txt'), 'w', encoding='utf-8') as f:
    f.write('era kind n cost_p25 cost_median cost_p75 str_p25 str_median str_p75\n')
    for n, a, b in ERAS:
        for k in ('land', 'sea', 'air', 'space'):
            v = B.get((n, k))
            if not v:
                continue
            c = sorted(x[0] for x in v)
            s = sorted(x[1] for x in v)
            q = lambda l, p: l[min(len(l) - 1, int(p * (len(l) - 1) + 0.5))]
            f.write('%s %s %d %d %d %d %d %d %d\n' % (n, k, len(v), q(c, .25), statistics.median(c), q(c, .75), q(s, .25), statistics.median(s), q(s, .75)))
print(open(os.path.join(HERE, 'bands.txt')).read())
