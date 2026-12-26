# -*- coding: utf-8 -*-
"""explore_sources.py [ERA ...] - AUTHORING helper: for every draft row of the given eras (draft era, or OVR 'eras'),
the existing techs an arrow could come from on the tree WITHOUT round-11 techs (cell free and clean, arrow crosses
no cell and tangles with no existing arrow, source mandatory, no later gateway).  Per source: name, its column, the
cells (x:y) it reaches.  Output _src_<ERA>.txt.  Round-11 sources (chains inside the new columns) are not listed."""
from __future__ import print_function
import collections
import os
import sys
import place_r11 as P
import place_r11_ovr as OV
import techweave as tw
import weave_conf as conf
from r11_base import draft_rows, split_names, RELIGIONS


def main(argv):
    pl = P.Placer()
    rows = draft_rows()
    pl.draft_by_type = dict((r['type'], r) for r in rows)
    pl.name_r11 = {}
    want = set(argv[1:])
    by_era = collections.defaultdict(list)
    for r in rows:
        if r['priority'] != 'must' and r['type'] not in OV.SPARES:
            continue
        o = OV.OVR.get(r['type'], {})
        eras = o.get('eras') or [r['era']]
        if want and r['era'] not in want:
            continue
        by_era[r['era']].append((r, [tw.PLAN_ERA.get(e, e) for e in eras]))
    # candidate sources per cell (shared by all rows)
    cache = {}

    def cell_sources(x, y, era):
        k = (x, y, era)
        if k in cache:
            return cache[k]
        out = []
        for dx in range(1, conf.MAX_ARROW_R11 + 1):
            for b in pl.colx.get(x - dx, []):
                if b not in pl.mand or b in tw.GATEWAY_TYPES and dx > 1 or b in RELIGIONS:
                    continue
                if pl.later_gateway(b, era):
                    continue
                if pl.arrow_bad(b, 'X', pl.after[b].x, pl.after[b].y, x, y):
                    continue
                out.append(b)
        cache[k] = out
        return out
    for era_l, items in by_era.items():
        L = []
        for r, eras in items:
            dts = [pl.res(n) for n in split_names(r['to'])]
            src = collections.OrderedDict()
            for x in range(conf.CUTOFF_COL + 1, pl.maxx + 1):
                era = pl.cols.era_of(x)
                if era not in eras or x in pl.gw_cols or x == pl.cap_x:
                    continue
                for y in tw.ROWS:
                    if (x, y) in pl.occ or (x, y) in pl.hit:
                        continue
                    for b in cell_sources(x, y, era):
                        src.setdefault(b, []).append('%d:%d' % (x, y))
            dl = ', '.join('%s@%s%s' % (pl.after[s].name if s in pl.after else s, pl.after[s].x if s in pl.after else '?',
                                         '(r%d)' % pl.prior[s]['round'] if s in pl.prior else '') for s in dts)
            L.append('== %s [%s %s] from %s | also %s | to %s' % (r['type'][8:], r['batch'], r['scout_rank'],
                                                                 r['from'].split(' (')[0], r['also'].split(' (')[0] if r['also'] else '-', dl))
            for b, cells in src.items():
                L.append('     %-30s x%-3d %s' % (pl.after[b].name[:30], pl.after[b].x, ' '.join(cells[:8]) + (' ...' if len(cells) > 8 else '')))
        with open(os.path.join(P.HERE, '_src_%s.txt' % era_l), 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
        print(era_l, len(L))


if __name__ == '__main__':
    main(sys.argv)
