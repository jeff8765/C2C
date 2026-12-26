# usage: python refs.py keys | paths [regex] | values PREFIX | tech NAME | bld NAME | type NAME
import json, sys, os, re
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
cmd = sys.argv[1]
if cmd == 'keys':
    for k, v in R.items():
        print(k, type(v).__name__, len(v) if hasattr(v, '__len__') else v)
    print('kinds:', list(R['kinds'].keys()))
    b = R['kinds']['BuildingInfo']
    print('BuildingInfo keys:', list(b.keys()), len(b['paths']), len(b['values']))
    import itertools
    print('sample building:', list(itertools.islice(R['buildings'].items(), 2)))
    print('sample tech:', list(itertools.islice(R['techs'].items(), 2)))
elif cmd == 'paths':
    rx = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
    for p, c in sorted(R['kinds']['BuildingInfo']['paths'].items()):
        if rx is None or rx.search(p):
            print(c, p)
elif cmd == 'values':
    for pref in sys.argv[2:]:
        vals = sorted(v for v in R['kinds']['BuildingInfo']['values'] if v.startswith(pref))
        print(pref, len(vals))
        print(' '.join(vals))
elif cmd == 'types':
    for pref in sys.argv[2:]:
        vals = sorted(v for v in R['types'] if v.startswith(pref))
        print(pref, len(vals))
        print(' '.join(vals))
elif cmd == 'tech':
    for n in sys.argv[2:]:
        print(n, R['techs'].get(n))
elif cmd == 'bld':
    for n in sys.argv[2:]:
        print(n, R['buildings'].get(n))
