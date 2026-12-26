# tag.py <tagregex> [minx] [maxx] [cls]  -> live buildings carrying a tag matching regex (compact)
import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, 'cache.json'), encoding='utf-8'))
def run(pat, minx=-1, maxx=999, cls=None, valpat=None, limit=60):
    rx = re.compile('^(' + pat + ')$')
    vx = re.compile(valpat) if valpat else None
    rows = []
    for t, d in C.items():
        if not d['live']:
            continue
        if d['x'] < minx or d['x'] > maxx:
            continue
        if cls and d['cls'] != cls:
            continue
        for k, v in d['tags'].items():
            if rx.match(k) and (vx is None or vx.search(v)):
                rows.append((d['x'], t, d['cls'], v))
    rows.sort()
    print('--- %s : %d hits (x %d..%d, cls %s)' % (pat, len(rows), minx, maxx, cls))
    for r in rows[:limit]:
        print('%3d %-42s %-3s %s' % (r[0], r[1].replace('BUILDING_', ''), r[2], r[3][:400]))
if __name__ == '__main__':
    a = sys.argv[1:]
    pat = a[0]
    minx = int(a[1]) if len(a) > 1 else -1
    maxx = int(a[2]) if len(a) > 2 else 999
    cls = a[3] if len(a) > 3 and a[3] != '-' else None
    valpat = a[4] if len(a) > 4 and a[4] != '-' else None
    limit = int(a[5]) if len(a) > 5 else 60
    run(pat, minx, maxx, cls, valpat, limit)
