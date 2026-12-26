# -*- coding: utf-8 -*-
"""namecheck.py - every planned name (techs, capstones, wonders, buildings) against research/_work_census/out/names_live_r14.tsv.
Prints exact matches (must be 0) and near matches (same significant words) for a human look. Reads only."""
import csv, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
R14 = os.path.dirname(os.path.dirname(HERE))
import r14_rows, threads_a, threads_b, threads_c
live = list(csv.DictReader(open(os.path.join(R14, 'research', '_work_census', 'out', 'names_live_r14.tsv'), encoding='utf-8'), delimiter='\t'))
STOP = set('the of and a an at in on for to de la le du des s house office works centre center hall station school room shop plant laboratory institute national royal'.split())
def norm(s): return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
def sig(s): return frozenset(w for w in norm(s).split() if w not in STOP)
by_norm = collections.defaultdict(list); by_type = {}
for r in live:
    by_norm[norm(r['name'])].append(r); by_type[r['type']] = r
sigs = [(sig(r['name']), r) for r in live]
items = []
for r in r14_rows.rows(): items.append(('tech', r['name'], r['type']))
for t in threads_a.THREADS:
    items.append(('capstone', t['cap'], 'BUILDING_HZ_CAPSTONE_' + t['key']))
    for w in t['wonders']: items.append(('wonder', w[0], None))
    for b in t['buildings']: items.append(('building', b[0], None))
exact = near = 0
seen = collections.Counter(norm(n) for k, n, ty in items)
for k, n, ty in items:
    if seen[norm(n)] > 1: print('DUPLICATE IN PLAN', k, n)
    if ty and ty in by_type: print('TYPE TAKEN', ty); exact += 1
    if norm(n) in by_norm:
        exact += 1; print('EXACT %-9s %-40s = %s' % (k, n, ', '.join('%s/%s' % (r['cls'], r['type']) for r in by_norm[norm(n)][:3])))
        continue
    s = sig(n)
    if not s: continue
    hits = [r for g, r in sigs if g and (s <= g or g <= s) ]
    if hits:
        near += 1; print('near  %-9s %-40s ~ %s' % (k, n, '; '.join('%s (%s)' % (r['name'], r['cls']) for r in hits[:4])))
print('items %d, exact %d, near %d; live names %d, classes %s' % (len(items), exact, near, len(live), dict(collections.Counter(r['cls'] for r in live))))
