# -*- coding: utf-8 -*-
"""Tag census of every loaded building: how many core / FutureBuildings / Horizons buildings carry each top-level tag
(non-default).  Writes _work/cache/tag_census.tsv; with a Type argument prints that building's merged entry."""
import collections
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import load as L  # noqa: E402


def grp(src):
    if src.startswith('Horizons'):
        return 'hz'
    if src == 'module:FutureBuildings':
        return 'fb'
    return 'core'


def main():
    d = L.load()
    if len(sys.argv) > 1:
        for t in sys.argv[1:]:
            r = d['recs'].get(('building', t))
            if r is None:
                print('no', t)
                continue
            print('==', t, r['src'], r['file'])
            print('   merges', [(m[0], m[2]) for m in r['merges']], 'force', [(f[0]) for f in r['force']])
            for k, v in r['tags'].items():
                print('  ', k, v)
        return
    cnt = collections.defaultdict(collections.Counter)
    for (kind, t), r in d['recs'].items():
        if kind != 'building':
            continue
        g = grp(r['src'])
        cnt['_n'][g] += 1
        for k, v in r['tags'].items():
            if not L.is_default(k, v):
                cnt[k][g] += 1
    rows = sorted(cnt.items(), key=lambda kv: -sum(kv[1].values()))
    with io.open(os.path.join(HERE, 'cache', 'tag_census.tsv'), 'w', encoding='utf-8') as f:
        f.write('tag\tcore\tfb\thz\n')
        for k, c in rows:
            f.write('%s\t%d\t%d\t%d\n' % (k, c['core'], c['fb'], c['hz']))
    print(len(rows), 'tags')


if __name__ == '__main__':
    main()
