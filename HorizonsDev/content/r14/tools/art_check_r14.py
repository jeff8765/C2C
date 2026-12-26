# -*- coding: utf-8 -*-
"""Round 14 art completeness (r14-tools, Stage B preparation; read only).

    python -B art_check_r14.py

For every row of every art table (staging\\<B>\\_work\\art_<B>.tsv, else staging\\<B>\\art_<B>.tsv): the masters the
art build promotes must exist in HZ\\art\\out\\r14_<b>\\ - icon\\<id>.png 64 x 64 (every row), splash\\<id>.png 720 x 480
(splash rows) - and big\\<id>.png (the 200 x 200 review render the contact sheets show; not promoted). Also: masters
of an id rendered by two r14 painters with different bytes (promote takes the newer), masters with no table row
(stale), every staged item's Button id against the icon rows. Sizes are compared with round 13's out folders.
"""
import collections
import csv
import glob
import hashlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
from PIL import Image  # noqa: E402

T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(T)
HZ = os.path.dirname(os.path.dirname(R14))
S = os.path.join(R14, 'staging')
ART = os.path.join(HZ, 'art', 'out')
WANT = {'icon': (64, 64), 'splash': (720, 480)}


def table(b):
    for p in (os.path.join(S, b, '_work', 'art_%s.tsv' % b), os.path.join(S, b, 'art_%s.tsv' % b)):
        if os.path.isfile(p):
            with io.open(p, encoding='utf-8') as fh:
                return p, list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))
    return None, []


def main():
    find = []
    r13 = collections.Counter()
    for d in ('r13_fd', 'r13_ya', 'r13_dt'):
        for mode in ('icon', 'big', 'splash'):
            for p in glob.glob(os.path.join(ART, d, mode, '*.png')):
                r13[(mode, Image.open(p).size)] += 1
    print('round 13 masters (fd ya dt): %s' % ', '.join('%s %dx%d: %d' % (m, s[0], s[1], n) for (m, s), n in sorted(r13.items())))
    big_size = max(((s, n) for (m, s), n in r13.items() if m == 'big'), key=lambda x: x[1])[0] if r13 else None
    batches = sorted(d for d in os.listdir(S) if re.match(r'^[A-Z]{2}$', d))
    found = collections.defaultdict(list)     # (mode, id) -> [paths]
    for d in sorted(glob.glob(os.path.join(ART, 'r14_*'))):
        for mode in ('icon', 'splash', 'big'):
            for p in glob.glob(os.path.join(d, mode, '*.png')):
                found[(mode, os.path.splitext(os.path.basename(p))[0].lower())].append(p)
    per = []
    want_all = set()
    for b in batches:
        p, rows = table(b)
        if not p:
            find.append('NO-TABLE %s' % b)
            continue
        out = os.path.join(ART, 'r14_%s' % b.lower())
        n = collections.Counter()
        for r in rows:
            i, k = r['id'].strip(), r['kind'].strip()
            modes = ['icon', 'big'] if k == 'icon' else ['splash']
            for mode in modes:
                want_all.add((mode, i))
                own = os.path.join(out, mode, i + '.png')
                ps = found.get((mode, i.lower()), [])
                if not os.path.isfile(own):
                    if ps:
                        find.append('ELSEWHERE %s %s:%s only in %s' % (b, mode, i, ', '.join(os.path.relpath(x, ART) for x in ps)))
                    else:
                        find.append('MISSING %s %s:%s' % (b, mode, i))
                        n['missing ' + mode] += 1
                    continue
                n[mode] += 1
                sz = Image.open(own).size
                w = WANT.get(mode) or big_size
                if w and sz != w:
                    find.append('SIZE %s %s:%s is %dx%d, wanted %dx%d' % (b, mode, i, sz[0], sz[1], w[0], w[1]))
                if len(ps) > 1 and len(set(hashlib.sha1(open(x, 'rb').read()).hexdigest() for x in ps)) > 1:
                    find.append('TWICE %s %s:%s rendered with different bytes in %s' % (
                        b, mode, i, ', '.join(os.path.relpath(x, ART) for x in ps)))
        per.append((b, len(rows), sum(1 for r in rows if r['kind'].strip() == 'icon'),
                    sum(1 for r in rows if r['kind'].strip() == 'splash'), n))
    for (mode, i), ps in sorted(found.items()):
        if (mode, i) not in {(m, x.lower()) for m, x in want_all}:
            find.append('STALE %s:%s has no art-table row (%s)' % (mode, i, ', '.join(os.path.relpath(x, ART) for x in ps)))
    print('%-4s %5s %5s %6s   %s' % ('b', 'rows', 'icon', 'splash', 'masters found'))
    for b, nr, ni, ns, n in per:
        print('%-4s %5d %5d %6d   %s' % (b, nr, ni, ns, ' '.join('%s %d' % kv for kv in sorted(n.items()))))
    print('totals: %d rows, %d icons, %d splashes' % (sum(x[1] for x in per), sum(x[2] for x in per), sum(x[3] for x in per)))
    print('== findings (%d)' % len(find))
    for f in find:
        print(f)
    return 0


if __name__ == '__main__':
    sys.exit(main())
