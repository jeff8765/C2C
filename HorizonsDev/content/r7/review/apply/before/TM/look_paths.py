# -*- coding: utf-8 -*-
"""Survey helper for batch TM: how often live BuildingInfo tag paths occur (the validator's whitelist).
    python look_paths.py <regex>
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
p = re.compile(sys.argv[1], re.I)
kind = sys.argv[2] if len(sys.argv) > 2 else 'BuildingInfo'
for path, n in sorted(R['kinds'][kind]['paths'].items()):
    if p.search(path):
        print('%6d  %s' % (n, path))
