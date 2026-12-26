# -*- coding: ascii -*-
"""Helper for batch PA (read-only): list live technologies of column 25+ with era, live column, cost_col and how many
World Wonders sit on each.  python techlist_pa.py [out.tsv]"""
import collections
import csv
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))


def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


def cost_cols():
    cc = {}
    for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')):
        cc[r['type']] = int(float(r['cost_col']))
    for r in read_tsv(os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')):
        if r.get('cost_col'):
            cc[r['type']] = int(float(r['cost_col']))
    return cc


def main():
    cc = cost_cols()
    ww = collections.Counter()
    for b, v in R['buildings'].items():
        if v.get('cls') == 'WW' and v.get('live'):
            ww[v.get('tech')] += 1
    out = ['type\tdesc\tera\tx\tcost_col\tww']
    for t, v in sorted(R['techs'].items(), key=lambda kv: (kv[1].get('gx') or 0, kv[0])):
        if not v.get('enabled') or (v.get('gx') or 0) < 25:
            continue
        out.append('%s\t%s\t%s\t%s\t%s\t%d' % (t, v.get('desc'), v.get('era', '').replace('C2C_ERA_', ''), v.get('gx'),
                                              cc.get(t, ''), ww[t]))
    p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'techs_live.tsv')
    io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print(len(out) - 1, 'techs ->', p)


if __name__ == '__main__':
    main()
