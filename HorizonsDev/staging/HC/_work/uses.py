# python uses.py TAG [TAG ...] [--max N] [--cls WW|NW|REG] [--xlo N] [--xhi N]
# lists live core buildings that carry a top-level tag, with class / tech column and the compact value
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import show
d = show.load()
S = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
rows = {r['Type']: r for r in csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t')}
args = sys.argv[1:]
mx = 60
cls = None
xlo, xhi = -1, 9999
tags = []
i = 0
while i < len(args):
    a = args[i]
    if a == '--max':
        mx = int(args[i + 1]); i += 2; continue
    if a == '--cls':
        cls = args[i + 1]; i += 2; continue
    if a == '--xlo':
        xlo = int(args[i + 1]); i += 2; continue
    if a == '--xhi':
        xhi = int(args[i + 1]); i += 2; continue
    tags.append(a); i += 1
for tag in tags:
    hits = []
    for t, (f, line, lines) in d.items():
        r = rows.get(t)
        if r is None:
            continue
        for l in lines:
            if l.startswith(tag + ': '):
                x = int(r['EffGridX']) if r['EffGridX'] else -1
                if cls and r['Class'] != cls:
                    continue
                if not (xlo <= x <= xhi) :
                    continue
                hits.append((x, r['Class'], t, l[len(tag) + 2:]))
    hits.sort()
    print('=== %s : %d live core users%s' % (tag, len(hits), '' if len(hits) <= mx else ' (showing %d)' % mx))
    step = max(1, len(hits) // mx) if len(hits) > mx else 1
    for h in hits[::step][:mx]:
        v = h[3]
        if len(v) > 400:
            v = v[:400] + ' ...'
        print('  x%-3d %-3s %-45s %s' % (h[0], h[1], h[2], v.encode('ascii', 'replace').decode()))
