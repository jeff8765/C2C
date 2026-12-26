# -*- coding: ascii -*-
"""Live civics of batch ID's seven categories with OLD and NEW-grid columns (read-only).

    python live_id.py [out.txt]

Source: content\\r11\\civics\\_work\\live_civics.tsv (the civics planner's dump of core + Horizons module civics,
installed game) and content\\r11\\weave\\grid_after.tsv (x_old -> x_new). Prints per category the civics sorted by
new column with their effect lines.
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
LIVE = os.path.join(R11, 'civics', '_work', 'live_civics.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
OPTS = ['CIVICOPTION_GOVERNMENT', 'CIVICOPTION_RULE', 'CIVICOPTION_POWER', 'CIVICOPTION_MILITARY', 'CIVICOPTION_RELIGION',
        'CIVICOPTION_SOCIETY', 'CIVICOPTION_ECONOMY']


def grid():
    g = {}
    for r in csv.DictReader(open(GRID, encoding='utf-8'), delimiter='\t'):
        g[r['type']] = (int(r['x_old']) if r['x_old'] not in ('', '-') else None, int(r['x_new']))
    return g


def live():
    g = grid()
    out = []
    for r in csv.DictReader(open(LIVE, encoding='utf-8'), delimiter='\t'):
        r['x_new'] = g[r['tech']][1] if r['tech'] in g else None
        out.append(r)
    return out


def main(argv):
    rows = live()
    lines = []
    for o in OPTS:
        rs = [r for r in rows if r['option'] == o]
        rs.sort(key=lambda r: (r['x_new'] if r['x_new'] is not None else -1))
        lines.append('== %s (%d)' % (o, len(rs)))
        for r in rs:
            lines.append('  %4s %4s %-11s %-4s %-32s %-26s %-8s an%s ai%s {%s}' % (
                r['col'], r['x_new'] if r['x_new'] is not None else '-', r['era'], r['src'], r['type'], r['name'], r['upkeep'],
                r['anarchy'], r['aiw'], r['flav']))
            lines.append('        ' + r['fx'])
    s = '\n'.join(lines) + '\n'
    if len(argv) > 1:
        open(argv[1], 'w', encoding='ascii', errors='replace').write(s)
    else:
        sys.stdout.write(s)


if __name__ == '__main__':
    main(sys.argv)
