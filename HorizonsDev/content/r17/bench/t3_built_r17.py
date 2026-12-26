"""T3: round-17 buildings standing in player 0's cities in a run's state_end.tsv (read only).

    python -B t3_built_r17.py <run>
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ref = {}
for l in open(os.path.join(HERE, 'ref', 'r17_buildings.tsv')):
    p = l.split('\t')
    if p[0].startswith('BUILDING'):
        ref[p[0]] = (p[1], p[2])
for l in open(os.path.join(HZ, 'bench', 'out', sys.argv[1], 'state_end.tsv'), encoding='latin-1'):
    p = l.rstrip('\n').split('\t')
    if p[0] == 'CITY':
        h = ['%s (%s %s)' % (x[12:], ref[x][0], ref[x][1]) for x in p[-1].split() if x in ref]
        if h:
            print('%s: %s' % (p[1], ', '.join(h)))
