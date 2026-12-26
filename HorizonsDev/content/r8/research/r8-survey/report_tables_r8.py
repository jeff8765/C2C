# -*- coding: utf-8 -*-
"""Markdown tables for SURVEY_R8.md from the TSVs that survey_r8.py writes (run survey_r8.py first).

    python report_tables_r8.py      prints (and writes report_tables_r8.md beside this script)
"""
import collections
import io
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(os.path.dirname(HERE))


def tsv(name):
    with io.open(os.path.join(R8, name), encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        return [dict(zip(hdr, l.rstrip('\n').split('\t'))) for l in f if l.strip()]


def main():
    out = []
    cbe = tsv('content_by_era_r8.tsv')
    eras = []
    for r in cbe:
        if r['era'] not in eras:
            eras.append(r['era'])
    kinds = ['tech', 'building_REG', 'building_NW', 'building_WW', 'unit', 'civic', 'project', 'eventtrigger', 'event',
             'bonus']
    lab = {'tech': 'techs', 'building_REG': 'ordinary bldg', 'building_NW': 'NW', 'building_WW': 'WW', 'unit': 'units',
           'civic': 'civics', 'project': 'projects', 'eventtrigger': 'triggers', 'event': 'events', 'bonus': 'resources'}
    d = dict(((r['era'], r['kind']), r) for r in cbe)
    out.append('Cells: core / other modules / Horizons pack (live content only).')
    out.append('')
    out.append('| era | ' + ' | '.join(lab[k] for k in kinds) + ' |')
    out.append('|---|' + '---|' * len(kinds))
    tot = collections.defaultdict(lambda: [0, 0, 0])
    for e in eras:
        cells = []
        for k in kinds:
            r = d.get((e, k))
            if not r:
                cells.append('-')
                continue
            v = [int(r['core']), int(r['modules']), int(r['pack'])]
            for i in range(3):
                tot[k][i] += v[i]
            cells.append('%d / %d / **%d**' % tuple(v))
        out.append('| %s | %s |' % (e, ' | '.join(cells)))
    out.append('| **all** | %s |' % ' | '.join('%d / %d / **%d**' % tuple(tot[k]) for k in kinds))
    out.append('')
    # pack share per era for the main kinds
    out.append('Pack share of live content per era (pack / all, %):')
    out.append('')
    main_k = ['tech', 'building_REG', 'building_NW', 'building_WW', 'unit', 'civic', 'project', 'eventtrigger']
    out.append('| era | ' + ' | '.join(lab[k] for k in main_k) + ' |')
    out.append('|---|' + '---|' * len(main_k))
    for e in eras:
        if e == '(no tech)':
            continue
        cells = []
        for k in main_k:
            r = d.get((e, k))
            if not r or not int(r['total']):
                cells.append('-')
            else:
                cells.append('%d%%' % round(100.0 * int(r['pack']) / int(r['total'])))
        out.append('| %s | %s |' % (e, ' | '.join(cells)))
    out.append('')
    # tree density per era
    cols = tsv('tech_columns_r8.tsv')
    out.append('Tech tree per era (live grid; 10 rows per column):')
    out.append('')
    out.append('| era | columns (iGridX) | enabled techs | cells | free cells | free cells outside the gateway column | full columns (10/10) | columns with >= 5 free | median arrows crossing a column edge |')
    out.append('|---|---|---|---|---|---|---|---|---|')
    by = collections.OrderedDict()
    for c in cols:
        by.setdefault(c['era'] or '(empty)', []).append(c)
    for e, cs in by.items():
        xs = [int(c['iGridX']) for c in cs]
        n = sum(int(c['n_enabled']) for c in cs)
        free = sum(int(c['free_rows']) for c in cs)
        gate = [c for c in cs if int(c['n_enabled']) == 1]
        free_ng = free - (int(gate[0]['free_rows']) if gate and int(gate[0]['iGridX']) == min(xs) else 0)
        full = sum(1 for c in cs if int(c['n_enabled']) == 10)
        roomy = sum(1 for c in cs if int(c['free_rows']) >= 5)
        cross = statistics.median([int(c['arrows_crossing_right_edge']) for c in cs])
        out.append('| %s | %d-%d (%d) | %d | %d | %d | %d | %d | %d | %g |' % (
            e, min(xs), max(xs), len(xs), n, 10 * len(xs), free, free_ng, full, roomy, cross))
    out.append('')
    # tight couplings
    out.append('Most tightly coupled column pairs (prerequisite links from column x straight into x+1):')
    out.append('')
    top = sorted(cols, key=lambda c: -int(c['links_to_next']))[:15]
    out.append('| x -> x+1 | era | links x->x+1 | arrows crossing the edge |')
    out.append('|---|---|---|---|')
    for c in top:
        out.append('| %s -> %d | %s | %s | %s |' % (c['iGridX'], int(c['iGridX']) + 1, c['era'], c['links_to_next'],
                                                  c['arrows_crossing_right_edge']))
    text = '\n'.join(out)
    with io.open(os.path.join(HERE, 'report_tables_r8.md'), 'w', encoding='utf-8') as f:
        f.write(text + '\n')
    print(text)


if __name__ == '__main__':
    main()
