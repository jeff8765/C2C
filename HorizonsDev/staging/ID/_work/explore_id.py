# -*- coding: ascii -*-
"""Exploration helper for batch ID (read-only): civic tags of named live civics, buildings with tech / obsolete
columns on the new grid, live values of a tag across all civics.

    python explore_id.py civic CIVIC_DEMOCRACY ...
    python explore_id.py building BUILDING_LABOR_UNION ...
    python explore_id.py tag iOtherAreaMaintenanceModifier
    python explore_id.py find <regex on building Type>
"""
import os, re, sys, csv

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'staging', 'VA', '_work'))
import live_va as L                                  # read-only index of the live game XML (round 8's, unchanged)

GRID = os.path.join(HZ, 'content', 'r11', 'weave', 'grid_after.tsv')
XNEW = {r['type']: int(r['x_new']) for r in csv.DictReader(open(GRID, encoding='utf-8'), delimiter='\t')}


def dump(e, ind=''):
    out = []
    for c in e:
        n = L.ln(c)
        if n is None:
            continue
        if len(c):
            out.append('%s%s:' % (ind, n))
            out += dump(c, ind + '  ')
        else:
            out.append('%s%s = %s' % (ind, n, (c.text or '').strip()))
    return out


def main(a):
    live = L.Live()
    techs = live.techs()
    if a[0] == 'civic':
        civ = live.infos('civic')
        for t in a[1:]:
            e, f = civ[t]
            print('== %s (%s)' % (t, os.path.basename(f)))
            print('\n'.join(x for x in dump(e) if not x.strip().startswith(('Civilopedia', 'Strategy', 'Button'))))
    elif a[0] in ('building', 'find'):
        b = live.infos('building')
        names = a[1:] if a[0] == 'building' else sorted(t for t in b if re.search(a[1], t))
        for t in names:
            if t not in b:
                print('%s: NOT LIVE' % t)
                continue
            e, f = b[t]
            pt = L.kidtxt(e, 'PrereqTech', '-')
            ot = L.kidtxt(e, 'ObsoleteTech', '-')
            rep = [L.kidtxt(x, 'BuildingType') or (x.text or '').strip() for x in e.iter() if L.ln(x) == 'ReplacementBuilding']
            print('%-44s prereq %s (%s, x%s) obsolete %s (x%s) repl %s  [%s]' % (
                t, pt, techs.get(pt, {}).get('era', '?'), XNEW.get(pt, '?'), ot, XNEW.get(ot, '-'), ','.join(rep) or '-',
                os.path.basename(f)))
    elif a[0] == 'tag':
        civ = live.infos('civic')
        for t, (e, f) in sorted(civ.items()):
            for c in e:
                if L.ln(c) == a[1]:
                    print('%-36s %s' % (t, (c.text or '').strip() if not len(c) else ' '.join((x.text or '').strip() for x in c.iter() if x.text and x.text.strip())))


if __name__ == '__main__':
    main(sys.argv[1:])
