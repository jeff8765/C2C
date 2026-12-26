# -*- coding: ascii -*-
"""For each plan row of a batch print the LIVE civics of its category around its column (two below, two above) with lines.

    python neighbours_r14.py V2 [TYPE-substring]
"""
import os, sys, csv
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_r14

OPT = {'Military': 'MILITARY', 'Religion': 'RELIGION', 'Welfare': 'WELFARE', 'Currency': 'CURRENCY', 'Workforce': 'WORKFORCE',
       'Education': 'EDUCATION', 'Immigration': 'IMMIGRATION', 'Agriculture': 'AGRICULTURE', 'Garbage': 'GARBAGE',
       'Foreign Affairs': 'HZ_FOREIGN', 'Justice': 'HZ_JUSTICE', 'Purpose': 'HZ_PURPOSE', 'Family': 'HZ_FAMILY',
       'Urbanism': 'HZ_CITIES', 'Doctrine': 'HZ_DOCTRINE', 'Language': 'LANGUAGE'}
by = live_r14.by_category()
T = live_r14.techs()
with open(os.path.join(live_r14.R14, 'plan', 'civics_r14.tsv'), encoding='utf-8') as f:
    rows = [r for r in csv.DictReader(f, delimiter='\t') if r['batch'] == sys.argv[1]]
flt = sys.argv[2] if len(sys.argv) > 2 else ''
for r in rows:
    if flt and flt not in r['type']:
        continue
    col = T[r['tech']]['col']
    lst = by['CIVICOPTION_' + OPT[r['category']]]
    below = [d for d in lst if d['_col'] is not None and d['_col'] <= col][-2:]
    above = [d for d in lst if d['_col'] is not None and d['_col'] > col][:2]
    print('#### %s %s @%d (%s)  -- %s' % (r['category'], r['type'], col, r['tech'], r['character']))
    for d in below + [None] + above:
        if d is None:
            print('   ---- here ----')
            continue
        fl = ','.join('%s%s' % (a.replace('FLAVOR_', '')[:4], b) for a, b in (d.get('Flavors') or []))
        print('   %3s %-32s %-26s %-7s an%s ai%s {%s}\n         %s' % (
            d['_col'], d['Type'], d['_name'][:26], (d.get('Upkeep') or '-').replace('UPKEEP_', ''), d.get('iAnarchyLength', 0),
            d.get('iAIWeight', 0), fl, live_r14.lines(d)[:700]))
