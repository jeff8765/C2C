# -*- coding: utf-8 -*-
"""probe_paths.py - use counts of BuildingInfo tag paths in the validator corpus (hz_refs.json) for a list of paths.
    python probe_paths.py <regex>"""
import json, os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
kind = 'BuildingInfo'
rx = re.compile(sys.argv[1])
if len(sys.argv) > 2:
    kind = sys.argv[2]
for p, n in sorted(R['kinds'][kind]['paths'].items()):
    if rx.search(p):
        print('%6d  %s' % (n, p))
