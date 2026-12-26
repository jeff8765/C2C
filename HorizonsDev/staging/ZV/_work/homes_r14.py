# -*- coding: ascii -*-
"""Print the live state of every technology the civic plan names (or the ones given on the command line)."""
import os, sys, csv
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_r14

T = live_r14.techs()
if len(sys.argv) > 1:
    rows = [{'batch': '-', 'type': '-', 'tech': t} for t in sys.argv[1:]]
else:
    with open(os.path.join(live_r14.R14, 'plan', 'civics_r14.tsv'), encoding='utf-8') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
for r in rows:
    t = T.get(r['tech'])
    if not t:
        print('%-3s %-40s %-36s NOT LIVE' % (r['batch'], r['type'], r['tech']))
        continue
    bad = []
    if t['col'] < 40:
        bad.append('COL<40')
    if t['glob']:
        bad.append('GLOBAL')
    if t['dis']:
        bad.append('DISABLED')
    print('%-3s %-40s %-36s %3d %-12s %-30s %s' % (r['batch'], r['type'], r['tech'], t['col'], t['era'][:12], t['name'][:30],
                                                ' '.join(bad) or 'ok'))
