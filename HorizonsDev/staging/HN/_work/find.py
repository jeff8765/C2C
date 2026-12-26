# find.py <regex> [maxx] [minx]  : live buildings whose Type or name matches
import json, os, sys, re
S = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
def run(pat, maxx=999, minx=-1, earth_only=False):
    rx = re.compile(pat, re.I)
    out = []
    for b, d in R['buildings'].items():
        if not (rx.search(b) or rx.search(d.get('name') or '')):
            continue
        t = d.get('tech')
        x = T[t]['x'] if t in T else -1
        if x > maxx or x < minx:
            continue
        cats = ','.join(c.replace('MAPCATEGORY_', '') for c in (d.get('cats') or []))
        if earth_only and 'EARTH' not in cats:
            continue
        out.append((x, b, d.get('name'), d.get('cls'), t, d.get('cost'), 'LIVE' if d.get('live') else 'DEAD', cats))
    out.sort()
    for o in out:
        print('%3d %-45s | %-38s | %-3s | %-34s | %6s | %s | %s' % o)
if __name__ == '__main__':
    pat = sys.argv[1]
    maxx = int(sys.argv[2]) if len(sys.argv) > 2 else 999
    minx = int(sys.argv[3]) if len(sys.argv) > 3 else -1
    for p in pat.split('@@'):
        print('=== ' + p)
        run(p, maxx, minx)
