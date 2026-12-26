"""Check assigned English names against EVERY English text value in the mod (projects, units, techs, bonuses ...)."""
import os, sys, csv, re, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'survey'))
import c2c_model as M
text, src, conflicts, files, n = M.load_gametext()
byval = collections.defaultdict(list)
def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
for k, v in text.items():
    if v and len(v) < 60:
        byval[norm(v.split(':')[0])].append(k)
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8'), delimiter='\t'))
hits = 0
for r in rows:
    n_ = norm(r['name'])
    ks = byval.get(n_, [])
    if ks:
        hits += 1
        print('%-34s %-40s -> %s' % (r['type'][12:], r['name'], ', '.join(ks[:6])))
print('checked', len(rows), 'collisions', hits)
# also loose containment for short distinctive names
print('--- existing keys whose text CONTAINS an assigned name (possible near-duplicates) ---')
for r in rows:
    n_ = norm(r['name'])
    if len(n_) < 7: continue
    near = [k for v, ks in byval.items() if n_ in v and v != n_ for k in ks][:4]
    if near:
        print('%-40s ~ %s' % (r['name'], ', '.join(near)))
