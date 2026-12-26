# -*- coding: utf-8 -*-
"""probe_paths.py - print the live tag-path counts the validator whitelists for EventInfo / EventTriggerInfo."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
for kind in sys.argv[1:] or ['EventInfo', 'EventTriggerInfo']:
    k = R['kinds'][kind]
    print('==', kind, sorted(k.keys()))
    for p, n in sorted(k['paths'].items()):
        print('%6d  %s' % (n, p))
