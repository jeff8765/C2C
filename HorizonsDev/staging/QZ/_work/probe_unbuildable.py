# -*- coding: utf-8 -*-
"""probe_unbuildable.py - which live buildings cannot be built normally (iCost missing / -1, or Buildable=0 in the survey)?"""
import os, csv, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
f = os.path.join(HZ, 'survey', 'buildings_all.tsv')
rows = list(csv.DictReader(open(f, encoding='utf-8', errors='replace'), delimiter='\t'))
print(len(rows), 'rows; columns:', list(rows[0].keys())[:12])
c = collections.Counter((r['Buildable'], r['CostFlag']) for r in rows)
print('Buildable/CostFlag counts:', c.most_common(20))
neg = [r for r in rows if r['iCost'] in ('', '-1') or r['Buildable'] != '1']
print('non-buildable or no cost:', len(neg))
by_file = collections.Counter(r['SourceFile'] for r in neg)
for k, v in by_file.most_common(40):
    print('  %4d  %s' % (v, k))
for r in neg[:400]:
    print('\t'.join([r['Type'], r['EnglishName'], r['Class'], r['iCost'], r['Buildable'], r['CostFlag'], r['PrereqTech'], r['bAutoBuild'], r['SourceFile'].split('\\')[-1]]))
