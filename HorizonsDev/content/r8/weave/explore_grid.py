# -*- coding: utf-8 -*-
"""Exploration helper: prints the live tech grid (before the weave) as text.

Usage: python explore_grid.py X_FROM X_TO [width]
"""
import csv, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R7 = os.path.join(HERE, 'r7_frozen')        # round 8: round 7's inputs, copied
INPUTS = os.path.join(HERE, 'inputs')
rows = list(csv.DictReader(open(os.path.join(INPUTS, 'tech_graph.tsv'), encoding='utf-8'), delimiter='\t'))
T = {r['type']: r for r in rows}

def lst(s):
    return [t for t in s.replace(';', ' ').split() if t.strip()] if s else []

x0, x1 = int(sys.argv[1]), int(sys.argv[2])
w = int(sys.argv[3]) if len(sys.argv) > 3 else 16
grid = {}
for r in rows:
    if r['disabled'] != '0':
        continue
    grid[(int(r['x']), int(r['y']))] = r
print('     ' + ''.join(('%d' % x).ljust(w + 1) for x in range(x0, x1 + 1)))
for y in range(1, 20, 2):
    line = '%2d | ' % y
    for x in range(x0, x1 + 1):
        r = grid.get((x, y))
        line += (r['name'][:w] if r else '.').ljust(w + 1)
    print(line)
print()
# edges
for x in range(x0, x1 + 1):
    for y in range(1, 20, 2):
        r = grid.get((x, y))
        if not r:
            continue
        ors = ['%s(%s,%s)' % (T[t]['name'], T[t]['x'], T[t]['y']) for t in lst(r['or'])]
        ands = ['%s(%s,%s)' % (T[t]['name'], T[t]['x'], T[t]['y']) for t in lst(r['and'])]
        print('(%d,%2d) %-28s <- %s%s' % (x, y, r['name'], ' | '.join(ors), ('   & ' + '; '.join(ands)) if ands else ''))
