# -*- coding: utf-8 -*-
"""techs_compact.py ERA[,ERA] - compact list 'x: TYPE(short)' per grid column, enabled techs only (bDisable from live XML)."""
import os, re, csv, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
src = open(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml'), encoding='utf-8', errors='replace').read()
src = re.sub(r'<!--.*?-->', '', src, flags=re.S)
disabled = set()
for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', src, re.S):
    body = m.group(1)
    t = re.search(r'<Type>(\w+)</Type>', body).group(1)
    if re.search(r'<bDisable>1</bDisable>', body):
        disabled.add(t)
rows = list(csv.DictReader(open(os.path.join(HZ, 'survey', 'tech_coverage.tsv'), encoding='utf-8', errors='replace'), delimiter='\t'))
eras = sys.argv[1].upper().split(',')
cols = {}
for r in rows:
    if r['Era'] in eras and r['Type'] not in disabled:
        cols.setdefault(int(r['iGridX']), []).append(r['Type'][5:])
for x in sorted(cols):
    print('%d: %s' % (x, ', '.join(cols[x])))
print('disabled techs total:', len(disabled))
