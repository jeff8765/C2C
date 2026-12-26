# -*- coding: utf-8 -*-
"""paths.py KIND [substring ...] - live tag-path usage counts from tools/hz_refs.json (the validator's corpus)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
kind = sys.argv[1]
subs = sys.argv[2:]
paths = R['kinds'][kind]['paths']
for p in sorted(paths):
    if not subs or any(s.lower() in p.lower() for s in subs):
        print('%5d  %s' % (paths[p], p))
