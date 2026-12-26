# -*- coding: utf-8 -*-
"""Peek into tools/hz_refs.json: is a Type known, building info, etc.
usage: python refs_peek.py TYPE [TYPE ...]"""
import json, os, sys
HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
types = set(R['types'])
print('n types', len(types), 'n buildings', len(R['buildings']), 'n techs', len(R['techs']))
print('HZ types in refs:', sum(1 for t in types if '_HZ_' in t))
for a in sys.argv[1:]:
    print(a, 'type' if a in types else '-', R['buildings'].get(a), R['techs'].get(a))
for k in ('EventInfo', 'EventTriggerInfo'):
    vals = R['kinds'][k]['values']
    print(k, 'values sample', sorted(vals)[:5], len(vals))
