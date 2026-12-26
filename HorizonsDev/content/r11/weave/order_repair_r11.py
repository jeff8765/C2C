# -*- coding: utf-8 -*-
"""order_repair_r11.py - the coordinator's ONE order-repair pass (2026-11-28): within a thread, two technologies in the
wrong historical order exchange their CELLS.  Input: weave_src_r11_placed.py (the placer's output, frozen copy);
output: weave_src_r11.py.  Identity swap: Type, name, era and the technology's own AND prerequisites go with the
technology; the cell, its arrow (OR) and its core dependents stay with the cell.  An arrow names the occupant of its
source cell, so a reference to a swapped technology in an OR is exchanged as well; AND icons keep their identity.
The technology's former arrow source becomes an AND icon when it was the draft's own prerequisite (from / also)."""
from __future__ import print_function
import importlib.util
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TYPE_RE = re.compile(r'\((TECH_[A-Z0-9_]+)\)\s*$')

# (earlier technology, later technology): the earlier one takes the LEFT cell.  Applied in this order.
SWAPS = [
    ('TECH_HZ_OFFSHORE_ENGINEERING', 'TECH_HZ_UNDERWATER_HABITATS', 'offshore platforms (1947) before the sea-floor '
     'habitats (Conshelf 1962, Sealab 1964)'),
    ('TECH_HZ_GAS_DISCHARGE_LAMPS', 'TECH_HZ_LASER_MACHINING', 'neon and sodium lamps (1910s-1930s) before laser '
     'machining (1960s)'),
    ('TECH_HZ_NATIONAL_ACCOUNTS', 'TECH_HZ_GAME_THEORY', 'national accounts (Kuznets 1934, Stone 1941) before game '
     'theory (1944)'),
    ('TECH_HZ_GAME_THEORY', 'TECH_HZ_MECHANISM_DESIGN', 'game theory (1944) before mechanism design (Hurwicz, 1960s-70s)'),
    ('TECH_HZ_ICE_TRADE', 'TECH_HZ_GAS_LIQUEFACTION', 'the ice trade (Tudor, 1806) before the liquefaction of the gases '
     '(Faraday 1823, Cailletet 1877)'),
    ('TECH_HZ_RIDING_ACADEMIES', 'TECH_HZ_VETERINARY_SCHOOLS', 'the riding academies (Naples 1530s) before the veterinary '
     'schools (Lyon 1761)'),
    ('TECH_HZ_FISH_HATCHERIES', 'TECH_HZ_FISHERIES_SCIENCE', 'fish hatcheries (1842-1852) before fisheries science '
     '(ICES 1902)'),
    ('TECH_HZ_CANNON_FOUNDING', 'TECH_HZ_GUNNERY', 'cannon founding (14th-15th centuries) before the science of gunnery '
     '(Tartaglia 1537, Robins 1742)'),
    ('TECH_HZ_STRATOSPHERIC_BALLOONING', 'TECH_HZ_BATHYSCAPHES', 'Piccard\'s stratosphere balloon (1931) before his '
     'bathyscaphe (1948)'),
    ('TECH_HZ_VIDEOTAPE', 'TECH_HZ_OVERVIEW_IMAGERY', 'videotape (1956) before the overview photographs from space '
     '(Earthrise 1968)'),
    ('TECH_HZ_NATURAL_SELECTION', 'TECH_HZ_MENDELIAN_INHERITANCE', 'natural selection (1859) before Mendel (1866)'),
    ('TECH_HZ_BOULEVARD_PLANNING', 'TECH_HZ_GARDEN_CITIES', 'Haussmann\'s boulevards (1853) before the garden city '
     '(Howard 1898)'),
]


def load(path):
    spec = importlib.util.spec_from_file_location('placed', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tid(n):
    m = TYPE_RE.search(n)
    return m.group(1) if m else n


def main():
    src = load(os.path.join(HERE, 'weave_src_r11_placed.py'))
    import csv
    draft = dict((r['type'], r) for r in csv.DictReader(open(os.path.join(HERE, '..', 'TECH_DRAFT_R11.tsv'),
                                                             encoding='utf-8'), delimiter='\t'))
    names = dict((t, r['name']) for t, r in draft.items())
    E = dict((e['type'], e) for e in src.NEW)
    order = [e['type'] for e in src.NEW]
    era_of_cell = {}
    for t, e in E.items():
        era_of_cell[t] = e['era'] or draft[t]['era']
    log = []
    for early, late, why in SWAPS:
        a, b = E[early], E[late]          # early must take the LEFT cell; today `late` holds it
        # cells: late's cell is left (c1), early's cell is right (c2)
        c1 = dict(slot=b['slot'], y=b['y'], or_=b['or'][0], to=b['to'], dev=b['dev'], era=era_of_cell[late])
        c2 = dict(slot=a['slot'], y=a['y'], or_=a['or'][0], to=a['to'], dev=a['dev'], era=era_of_cell[early])

        def own_ands(t, e):
            d = draft[t]
            pre = [tid(x.strip()) for x in (d['from'] + ';' + d['also']).split(';') if x.strip()]
            ands = [tid(x) for x in e['and']]
            o = tid(e['or'][0])
            if o in pre and o not in ands:
                ands.append(o)
            return ands

        ea, eb = own_ands(early, a), own_ands(late, b)
        sw = {early: late, late: early}
        for cell, ident, ands, other in ((c1, early, ea, late), (c2, late, eb, early)):
            o = tid(cell['or_'])
            o = sw.get(o, o)
            if o == ident:              # the cell's arrow came from the other swapped tech's cell
                o = other
            cell['or_'] = o
            cell['and'] = [x for x in ands if x != o]
        newa = dict(a, slot=c1['slot'], y=c1['y'], **{'or': [c1['or_']], 'and': c1['and'], 'to': c1['to']})
        newb = dict(b, slot=c2['slot'], y=c2['y'], **{'or': [c2['or_']], 'and': c2['and'], 'to': c2['to']})
        newa['era'] = c1['era']
        newb['era'] = c2['era']
        for e_new, other, celldev in ((newa, late, c1['dev']), (newb, early, c2['dev'])):
            e_new['dev'] = ('ORDER REPAIR: exchanged cells with %s so that the thread reads in historical order (%s); '
                            'the arrow and the dependents are the cell\'s, chosen for %s%s'
                            % (names[other], why, names[other], (': ' + celldev) if celldev else ''))
        E[early], E[late] = newa, newb
        # arrows of the other entries name the occupant of the source cell
        for t, e in E.items():
            if t in (early, late):
                continue
            o = tid(e['or'][0])
            if o in sw:
                e['or'] = [sw[o]]
        log.append('%s <-> %s' % (names[early], names[late]))
    head = open(os.path.join(HERE, 'weave_src_r11_placed.py'), encoding='utf-8').read().split('\n# GENERATED')[0]
    L = [head.rstrip('\n'), '', '# GENERATED by place_r11.py, then order_repair_r11.py (the order-repair pass) - edit '
         'place_r11_ovr.py / order_repair_r11.py, then re-run both', '']
    q = repr
    for t in order:
        e = E[t]
        L.append('N(%s, %s, %d, %s, %s, [%s]%s%s)' % (
            q(t), q(str(e['slot'])), e['y'], q(e['or'][0]), '[' + ', '.join(q(x) for x in e['and']) + ']',
            ', '.join('(%s, %s)' % (q(x[0]), q(x[1])) for x in e['to']),
            (',\n  dev=' + q(e['dev'])) if e['dev'] else '', (', era=%s' % q(e['era'])) if e.get('era') else ''))
    with open(os.path.join(HERE, 'weave_src_r11.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(L) + '\n')
    print('order repair: %d swaps' % len(log))
    for l in log:
        print('  ' + l)


if __name__ == '__main__':
    main()
