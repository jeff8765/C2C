"""Read-only helper: find technologies by word; print live column (x_old), new column (x_new), era, name.
python techfind.py word [word ...]      (word matches Type or display name, case-insensitive)"""
import csv, os, sys
HZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
grid = {r['type']: r for r in csv.DictReader(open(os.path.join(R11, 'weave', 'grid_after.tsv'), encoding='utf-8'), delimiter='\t')}
names = {}
eras = {}
for r in csv.DictReader(open(os.path.join(R11, 'names_existing_r11.tsv'), encoding='utf-8'), delimiter='\t'):
    if r['kind'] == 'tech':
        names[r['type']] = r['name']
        eras[r['type']] = (r['tech_era'], r['dead'])
plan = {r['type']: r for r in csv.DictReader(open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t')}
for w in sys.argv[1:]:
    w = w.lower()
    for t, g in sorted(grid.items(), key=lambda kv: int(kv[1]['x_old'] or 0)):
        n = names.get(t, plan.get(t, {}).get('name', ''))
        if w in t.lower() or w in n.lower():
            print('%-40s old %4s new %4s  %-14s %s %s' % (t, g['x_old'], g['x_new'], eras.get(t, ('', ''))[0], n, 'DEAD' if eras.get(t, ('', ''))[1] else ''))
    for t, p in plan.items():
        if t not in grid and (w in t.lower() or w in p['name'].lower()):
            print('%-40s PLAN new %4s cost_col %s %s %s' % (t, p['x_new'], p['cost_col'], p['era'], p['name']))
