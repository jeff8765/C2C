# -*- coding: utf-8 -*-
"""Extract all non-Earth buildings from the survey table into space_buildings.tsv (work file)."""
import csv, collections, os
HERE = os.path.dirname(os.path.abspath(__file__))
SURVEY = os.path.join(HERE, '..', '..', '..', 'survey', 'buildings_all.tsv')
rows = list(csv.DictReader(open(SURVEY, encoding='utf-8'), delimiter='\t'))
print(len(rows))
print(collections.Counter(r['MapScope'] for r in rows))
print(collections.Counter(r['MapCategories'] for r in rows).most_common(60))
sp = [r for r in rows if r['MapScope'] not in ('EARTH',)]


def x(r):
    try:
        return int(r['EffGridX'] or r['TechGridX'] or 0)
    except ValueError:
        return 0


out = open(os.path.join(HERE, 'space_buildings.tsv'), 'w', encoding='utf-8')
cols = ['Type', 'Name', 'Class', 'Tech', 'Era', 'X', 'iCost', 'Cats', 'Scope', 'Auto', 'Buildable', 'CostFlag', 'Src', 'Stranded']
out.write('\t'.join(cols) + '\n')
for r in sorted(sp, key=lambda r: (x(r), r['Type'])):
    src = os.path.basename(r['SourceFile'].replace('\\', '/'))
    out.write('\t'.join([r['Type'], r['EnglishName'], r['Class'], r['EffTech'] or r['PrereqTech'], r['EffEra'] or r['TechEra'],
                         r['EffGridX'] or r['TechGridX'], r['iCost'], r['MapCategories'], r['MapScope'], r['bAutoBuild'],
                         r['Buildable'], r['CostFlag'], src, r['StrandedBy(needs dead building)']]) + '\n')
out.close()
print('space rows', len(sp))
