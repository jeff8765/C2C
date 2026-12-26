# -*- coding: utf-8 -*-
"""Building tag paths that mention improvements, terrain, plots, specialists (with live counts); name collision probe."""
import json, os, io, re, sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
k = R['kinds']['BuildingInfo']
pat = re.compile(r'Improvement|Terrain|Plot|Vicinity|FreeSpecialist|SpecialistCount|PerPop|Worker|Feature', re.I)
for p, c in sorted(k['paths'].items()):
    if pat.search(p):
        print('%6d  %s' % (c, p))

names = json.load(io.open(os.path.join(HZ, 'tools', 'hz_names.json'), encoding='utf-8'))


def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


print('\n-- name probe')
for cand in sys.argv[1:]:
    n = norm(cand)
    hits = names.get(n, [])
    near = [key for key in names if n in key or (len(key) > 6 and key in n)][:8]
    print('%-34s exact=%s near=%s' % (cand, hits[:3], near))
