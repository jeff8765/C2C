# query helper for hz_refs.json
#   python refs.py keys
#   python refs.py tech TECH_A TECH_B ...
#   python refs.py path <substring> [<substring> ...]      (tag paths containing substring, with live use counts)
#   python refs.py val <substring> ...                      (identifier values known for BuildingInfo, containing substring)
#   python refs.py type <substring> ...                     (known Types containing substring)
#   python refs.py bld BUILDING_X ...                       (building record)
#   python refs.py techx <lo> <hi>                          (enabled techs with gridX in range)
import json, os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
P = os.path.join(S, 'tools', 'hz_refs.json')
C = os.path.join(HERE, 'refs.pkl')
if os.path.exists(C):
    R = pickle.load(open(C, 'rb'))
else:
    R = json.load(open(P, encoding='utf-8'))
    pickle.dump(R, open(C, 'wb'))
cmd = sys.argv[1]
args = sys.argv[2:]
if cmd == 'keys':
    for k, v in R.items():
        print(k, type(v).__name__, len(v) if hasattr(v, '__len__') else v)
    print('kinds:', list(R['kinds'].keys()))
    b = R['kinds']['BuildingInfo']
    print('BuildingInfo keys:', list(b.keys()), len(b['paths']), len(b['values']))
    t = list(R['techs'].items())[:3]
    print(t)
    print(list(R['buildings'].items())[:3])
elif cmd == 'tech':
    for a in args:
        print(a, R['techs'].get(a))
elif cmd == 'techx':
    lo, hi = int(args[0]), int(args[1])
    sel = [(v['x'], k, v) for k, v in R['techs'].items() if lo <= v['x'] <= hi]
    sel.sort()
    for x, k, v in sel:
        print(x, k, v)
elif cmd == 'path':
    paths = R['kinds']['BuildingInfo']['paths']
    for a in args:
        hits = sorted((p, c) for p, c in paths.items() if a.lower() in p.lower())
        for p, c in hits:
            print('%6d  %s' % (c, p))
elif cmd == 'val':
    vals = R['kinds']['BuildingInfo']['values']
    for a in args:
        for v in sorted(vals):
            if a in v:
                print(v)
elif cmd == 'type':
    for a in args:
        for v in sorted(R['types']):
            if a in v:
                print(v)
elif cmd == 'bld':
    for a in args:
        print(a, R['buildings'].get(a))
