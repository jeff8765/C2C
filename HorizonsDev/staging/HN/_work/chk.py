import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
types = set(R['types']); vals = set(R['kinds']['BuildingInfo']['values'])
for a in sys.argv[1:]:
    if a.startswith('@'):
        rx = re.compile(a[1:])
        hits = sorted(v for v in (types | vals) if rx.search(v))
        print(a, len(hits), ' '.join(hits[:150]))
    else:
        print(a, 'types' if a in types else '-', 'bvals' if a in vals else '-', R['techs'].get(a, ''), (R['buildings'].get(a) or {}).get('tech', ''))
