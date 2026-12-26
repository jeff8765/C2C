import sys, os
sys.argv = ['tt11.py', 'noop']
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'tt11.py'), encoding='utf-8').read()
src = src[:src.index("cmd = sys.argv[1]")]
exec(src)
cols = {}
for t, d in techs.items():
    if d.get('enabled') and 'x' in d:
        cols.setdefault(d['x'], []).append(d['name'])
with open(os.path.join(here, 'all_by_col.txt'), 'w', encoding='utf-8') as f:
    for x in sorted(cols):
        f.write('%d: %s\n' % (x, ' | '.join(sorted(cols[x]))))
print(sum(len(v) for v in cols.values()))
