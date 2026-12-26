# -*- coding: utf-8 -*-
"""probe_refs.py - print the validator corpus (hz_refs.json) tag paths of event triggers and events with their use
counts, so the SA generator only uses tag paths the validator accepts (>= 2 live uses)."""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
print('top-level keys:', sorted(R.keys()))
for k in sys.argv[1:] or ['EventTriggerInfo', 'EventInfo']:
    c = R['kinds'].get(k)
    if not c:
        print('no corpus for', k)
        continue
    print('==', k, 'paths:', len(c['paths']))
    for p, n in sorted(c['paths'].items()):
        print('  %5d  %s' % (n, p))
