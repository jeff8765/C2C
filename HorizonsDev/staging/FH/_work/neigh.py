# -*- coding: ascii -*-
"""python -B neigh.py FQ|FH : markdown table - each staged item with its value (value_<B>.tsv) and a live CORE neighbour
of the same class on the same live column (else the nearest column), from the balance audit's building_values.tsv."""
import csv, io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
HZ = os.path.dirname(os.path.dirname(R17))
B = sys.argv[1]
V = list(csv.DictReader(io.open(os.path.join(R17, 'staging', B, '_work', 'value_%s.tsv' % B), encoding='utf-8'), delimiter='\t'))
A = list(csv.DictReader(io.open(os.path.join(HZ, 'content', 'audit', 'balance', 'building_values.tsv'), encoding='utf-8'),
                        delimiter='\t'))
CL = {'REG': 'ordinary', 'NW': 'national wonder', 'WW': 'world wonder'}
print('| item | kind | col | iCost | v/turn | per 1,000 | pct | live core neighbour (col, iCost, per 1,000, main parts) |')
print('|---|---|---|---|---|---|---|---|')
for r in V:
    cls = CL.get(r['class'], r['class'])
    col = int(r['col'])
    cands = [a for a in A if a['origin'] == 'core' and a['class'] == cls and a['tech_col'] and 'Culture (' not in a['name']
             and a['value_per_1000h'] not in ('',) and 'FOR-SHOW' not in a['flags'] and 'UNMODELLED' not in a['flags']]
    cands.sort(key=lambda a: (abs(int(a['tech_col']) - col), abs(float(a['value_per_1000h']) - float(r['value_per_1000']))))
    n = cands[0] if cands else None
    nb = '%s (%s, %s, %.1f, %s)' % (n['name'], n['tech_col'], n['icost'], float(n['value_per_1000h']),
                                   n['main_tags'][:60]) if n else '-'
    print('| %s | %s | %s | %s | %.2f | %.1f | %s | %s |' % (r['type'][len('BUILDING_HZ_'):], r['class'], col, r['icost'],
                                                            float(r['value_per_turn']), float(r['value_per_1000']), r['pct'], nb))
