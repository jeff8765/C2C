# reviewer r17-rev3: live ordinary buildings of columns lo..hi - how many obsolete, and into what (read only)
import json, pickle, sys, collections
lo, hi = int(sys.argv[1]), int(sys.argv[2])
kw = sys.argv[3].lower() if len(sys.argv) > 3 else ''
R = json.load(open('C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/r17/tools/hz_refs_r17.json'))
T = R['techs']
G = pickle.load(open('C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/audit/balance/_work/cache/game.pickle', 'rb'))
if isinstance(G, dict):
    keys = list(G.keys())
else:
    keys = []
B = {k[1]: v['tags'] for k, v in G['recs'].items() if k[0] == 'building'}
cnt = collections.Counter()
for t, b in B.items():
    rec = b
    pt = rec.get('PrereqTech')
    if not pt or pt not in T or not T[pt]['enabled']:
        continue
    x = T[pt]['gx']
    if not (lo <= x <= hi):
        continue
    if rec.get('iMaxGlobalInstances') not in (None, '', '-1', -1, 0, '0') or rec.get('iMaxPlayerInstances') not in (None, '', '-1', -1, 0, '0'):
        continue
    ob = rec.get('ObsoleteTech')
    otb = rec.get('ObsoletesToBuilding')
    ox = T[ob]['gx'] if ob in T else None
    hz = 'HZ' if '_HZ_' in t else 'core'
    cnt[(hz, bool(ob))] += 1
    if kw and kw not in t.lower():
        continue
    print('%-4s %3d %-45s obs %-30s %4s -> %s' % (hz, x, t[9:], ob, ox, otb))
print(dict(cnt))
