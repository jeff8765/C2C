# python vals.py TAG [TAG...]  -> distribution of the (compact) values of a top-level tag over live core buildings
#   option --cls WW  --xlo N --xhi N  --re REGEX (extract regex group 0 matches instead of whole value)
import sys, os, csv, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import show
d = show.load()
S = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
rows = {r['Type']: r for r in csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t')}
args = sys.argv[1:]
cls = None
xlo, xhi = -99, 9999
rx = None
tags = []
i = 0
while i < len(args):
    a = args[i]
    if a == '--cls':
        cls = args[i + 1]; i += 2; continue
    if a == '--xlo':
        xlo = int(args[i + 1]); i += 2; continue
    if a == '--xhi':
        xhi = int(args[i + 1]); i += 2; continue
    if a == '--re':
        rx = re.compile(args[i + 1]); i += 2; continue
    tags.append(a); i += 1
for tag in tags:
    c = collections.Counter()
    for t, (f, line, lines) in d.items():
        r = rows.get(t)
        if r is None:
            continue
        x = int(r['EffGridX']) if r['EffGridX'] else -1
        if cls and r['Class'] != cls:
            continue
        if not (xlo <= x <= xhi):
            continue
        for l in lines:
            if l.startswith(tag + ': '):
                v = l[len(tag) + 2:]
                if rx:
                    for m in rx.findall(v):
                        c[m] += 1
                else:
                    c[v] += 1
    print('=== %s (%d distinct)' % (tag, len(c)))
    print('   ' + ', '.join('%s x%d' % (k, n) for k, n in c.most_common(70)))
