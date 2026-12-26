"""Compact dump of the live enabled tree: one line per column (names; * = pack tech)."""
import sys, os
sys.argv = ['tt.py', 'noop']
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'tt.py'), encoding='utf-8').read().split("cmd, args = sys.argv[1], sys.argv[2:]")[0])
cols = {}
for d in techs.values():
    if not d['dis'] and d['type'] != 'TECH_DUMMY':
        cols.setdefault(d['x'], []).append(d)
with open(os.path.join(HERE, 'cols.txt'), 'w', encoding='utf-8') as f:
    for x in sorted(cols):
        ds = sorted(cols[x], key=lambda d: d['y'])
        f.write('%d %s: %s\n' % (x, ds[0]['era'][:4], ' | '.join(('*' if d['type'].startswith('TECH_HZ_') else '') + d['name'] for d in ds)))
print(sum(len(v) for v in cols.values()))
