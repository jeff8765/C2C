# -*- coding: utf-8 -*-
"""probe_refs2.py - peek at the shape of hz_refs.json entries (buildings, techs, eras, cost_base)."""
import json, os, itertools

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
for key in ('buildings', 'techs'):
    d = R[key]
    print(key, len(d))
    for k, v in itertools.islice(d.items(), 3):
        print('  ', k, v)
print('eras', R['eras'] if not isinstance(R['eras'], dict) else list(R['eras'].items())[:20])
print('cost_base sample', list(R['cost_base'].items())[:10])
print('module_leaves sample', list(R['module_leaves'])[:10] if isinstance(R['module_leaves'], (list, dict)) else R['module_leaves'])
for t in ('BUILDING_LIBRARY', 'BUILDING_UNIVERSITY', 'BUILDING_OBSERVATORY', 'TECH_WRITING', 'TECH_KARDASHEV_ASCENSION'):
    print(t, R['buildings'].get(t) or R['techs'].get(t))
