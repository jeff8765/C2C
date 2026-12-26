import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
a = sys.argv[1:]
if a and a[0] == 'range':
    lo, hi = int(a[1]), int(a[2])
    for t, d in sorted(R['techs'].items(), key=lambda kv: (kv[1]['x'], kv[1]['y'])):
        if lo <= d['x'] <= hi:
            print(d['x'], d['y'], t, '|', d['desc'], '|', d['era'].replace('C2C_ERA_', ''), '' if d['enabled'] else 'DISABLED')
else:
    for t in a:
        print(t, R['techs'].get(t))
