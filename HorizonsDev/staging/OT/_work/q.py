# -*- coding: utf-8 -*-
"""Small lookups in the validator refs.  usage: q.py tech NAME... | type NAME... | bld NAME... | art SUBSTR..."""
import json, os, io, sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
mode = sys.argv[1]
args = sys.argv[2:]
if mode == 'tech':
    for a in args:
        a = a if a.startswith('TECH_') else 'TECH_' + a
        print(a, R['techs'].get(a))
elif mode == 'type':
    T = set(R['types'])
    for a in args:
        print(a, a in T)
elif mode == 'bld':
    for a in args:
        print(a, R['buildings'].get(a))
elif mode == 'art':
    A = json.load(io.open(os.path.join(HZ, 'tools', 'art_catalog.json'), encoding='utf-8'))
    for a in args:
        hits = [k for k in A if a.lower() in k]
        print(a, len(hits), hits[:12])
elif mode == 'val':
    kind = args[0]
    V = set(R['kinds'][kind]['values'])
    for a in args[1:]:
        print(kind, a, a in V)
elif mode == 'text':
    K = set(R['text_keys'])
    for a in args:
        print(a, a in K)
