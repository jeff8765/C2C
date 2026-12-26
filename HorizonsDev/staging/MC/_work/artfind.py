# -*- coding: utf-8 -*-
"""READ-ONLY: python artfind.py word ... -> unit art defines whose Type or NIF contains any word (case-insensitive),
with NIF, fScale and the live units that use them in a mesh group."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
words = [w.lower() for w in sys.argv[1:]]
users = {}
for rel in R['kinds']['UnitInfo']['files']:
    s = re.sub(r'<!--.*?-->', '', open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read(), flags=re.S)
    for m in re.finditer(r'<UnitInfo>.*?</UnitInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        for a in re.findall(r'ArtDefineTag>(.*?)<', b):
            users.setdefault(a, []).append(t)
for rel in R['kinds']['UnitArtInfo']['files']:
    s = re.sub(r'<!--.*?-->', '', open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read(), flags=re.S)
    for m in re.finditer(r'<UnitArtInfo>.*?</UnitArtInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        nif = (re.search(r'<NIF>(.*?)</NIF>', b) or [None, ''])[1] if re.search(r'<NIF>(.*?)</NIF>', b) else ''
        sc = re.search(r'<fScale>(.*?)</fScale>', b)
        hay = (t + ' ' + nif).lower()
        if any(w in hay for w in words):
            print('%-48s %-70s %-5s %s' % (t, nif, sc.group(1) if sc else '', ','.join(users.get(t, [])[:3])))
