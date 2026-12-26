"""Markdown tables for SAVE_FRONTIER_R12.md from out/save_techs_r12.tsv."""
import csv
import sys
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1]), delimiter='\t'))
known = [r for r in rows if r['has'] == '1']
known.sort(key=lambda r: (int(r['col']), int(r['row'])))
out = []
out.append('| col | row | Type | era | name | pack | first discovered (game turn) |')
out.append('|---|---|---|---|---|---|---|')
for r in known:
    out.append('| %s | %s | %s | %s | %s | %s | %s |' % (r['col'], r['row'], r['type'], r['era'], r['name'], 'HZ' if r['hz'] == '1' else '', r['first_discovered_turn']))
out.append('')
bycol = defaultdict(list)
for r in rows:
    if r['disabled'] == '0' and r['type'] != 'TECH_DUMMY':
        bycol[int(r['col'])].append(r)
out.append('| column | era | enabled techs | known | missing (* = researchable now) |')
out.append('|---|---|---|---|---|')
for c in range(14, 37):
    rs = sorted(bycol[c], key=lambda r: int(r['row']))
    miss = [r for r in rs if r['has'] == '0']
    era = rs[0]['era'] if rs else ''
    m = ', '.join('%s%s' % (r['type'], '*' if r['one_step'] == '1' else '') for r in miss)
    if len(miss) > 6:
        m = '%d techs: %s' % (len(miss), m)
    out.append('| %d | %s | %d | %d | %s |' % (c, era, len(rs), len(rs) - len(miss), m or '-'))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
