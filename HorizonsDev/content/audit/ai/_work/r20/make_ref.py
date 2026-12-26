# Reference list for the r20 soak scenario: one row per building Type with origin, kind (regular / limited / world),
# the best bucket it can reach (prod_visibility.py) and whether it carries PropertyManipulators.
# Input: ..\building_visibility.tsv, ..\buildings_tags.tsv. Output: r20\ref_buildings.tsv
import os, csv
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H)
tags = {}
with open(os.path.join(W, 'buildings_tags.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        tags.setdefault(r['Type'], set()).update(r['tags'].split())
rows = {}
with open(os.path.join(W, 'building_visibility.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        o = r['origin'] if r['origin'] != 'Horizons' else 'Horizons'
        if r['Type'] in rows and rows[r['Type']]['origin'] != 'core':
            continue
        rows[r['Type']] = dict(type=r['Type'], origin=o, batch=r['batch'], kind=r['kind'], bucket=r['best_bucket'],
                               prop='1' if 'PropertyManipulators' in tags.get(r['Type'], ()) else '0')
with open(os.path.join(H, 'ref_buildings.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    w = csv.DictWriter(f, ['type', 'origin', 'batch', 'kind', 'bucket', 'prop'], delimiter='\t', lineterminator='\n')
    w.writeheader()
    for k in sorted(rows):
        w.writerow(rows[k])
print(len(rows))
