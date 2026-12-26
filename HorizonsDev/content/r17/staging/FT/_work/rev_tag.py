# reviewer r17-rev3: live buildings carrying a tag (read only): python -B rev_tag.py TAG [lo hi]
import json, pickle, sys
tag = sys.argv[1]
lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 999)
R = json.load(open('C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/r17/tools/hz_refs_r17.json'))
T = R['techs']
G = pickle.load(open('C:/Users/jeffr/Downloads/Caveman2Cosmos/HorizonsDev/content/audit/balance/_work/cache/game.pickle', 'rb'))
n = 0
for k, v in G['recs'].items():
    if k[0] != 'building':
        continue
    r = v['tags']
    if tag not in r:
        continue
    pt = r.get('PrereqTech')
    if pt not in T or not T[pt]['enabled']:
        continue
    x = T[pt]['x']
    if not lo <= x <= hi:
        continue
    kind = 'WW' if r.get('iMaxGlobalInstances') == '1' else 'NW' if r.get('iMaxPlayerInstances') == '1' else 'ORD'
    n += 1
    print('%-3s %3d %-45s %s' % (kind, x, k[1][9:], str(r[tag])[:80]))
print(n, 'with', tag)
