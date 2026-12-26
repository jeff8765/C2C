# -*- coding: utf-8 -*-
"""binfo.py TYPE[,TYPE...] | -k word[,word]  - one line per building from the survey table (class, tech, era, x, cost, obsolete, file)."""
import os, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
rows = list(csv.DictReader(open(os.path.join(HZ, 'survey', 'buildings_all.tsv'), encoding='utf-8', errors='replace'), delimiter='\t'))
if sys.argv[1] == '-k':
    keys = [k.lower() for k in sys.argv[2].split(',')]
    sel = [r for r in rows if any(k in (r['Type'] + ' ' + r['EnglishName']).lower() for k in keys)]
else:
    want = set(sys.argv[1].split(','))
    sel = [r for r in rows if r['Type'] in want]
for r in sel:
    print('%-48s %-40s %-4s %-30s %-11s x%-4s cost %-6s obs %-28s %s' % (r['Type'], r['EnglishName'][:40], r['Class'], r['PrereqTech'], r['EffEra'], r['EffGridX'], r['iCost'], r['ObsoleteTech'], r['SourceFile'].split('\\')[-1]))
