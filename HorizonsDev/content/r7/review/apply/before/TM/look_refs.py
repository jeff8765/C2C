# -*- coding: utf-8 -*-
"""Survey helper for batch TM: print entries of tools\\hz_refs.json.
    python look_refs.py keys
    python look_refs.py bonus <regex>      bonuses with their trade tech and its column
    python look_refs.py tech <regex>       techs with x / era
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
what = sys.argv[1]
if what == 'keys':
    for k, v in R.items():
        print(k, type(v).__name__, (len(v) if hasattr(v, '__len__') else v))
        if isinstance(v, dict) and v:
            k0 = next(iter(v))
            print('   e.g.', k0, str(v[k0])[:300])
elif what == 'bonus':
    p = re.compile(sys.argv[2], re.I)
    for b, info in sorted(R['bonuses'].items()):
        if p.search(b):
            t = info.get('trade') if isinstance(info, dict) else info
            print(b, info)
elif what == 'tech':
    p = re.compile(sys.argv[2], re.I)
    for t, info in sorted(R['techs'].items(), key=lambda kv: kv[1].get('x', 0)):
        if p.search(t):
            print(t, info)
