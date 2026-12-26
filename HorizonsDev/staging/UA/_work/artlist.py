# -*- coding: utf-8 -*-
"""Write artlist.tsv: every live unit art define (Type, NIF, KFM, users) where users = live units whose mesh groups use it."""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
users = collections.defaultdict(list)
for rel in R['kinds']['UnitInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<UnitInfo>.*?</UnitInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        for a in re.findall(r'<(?:Early|Middle|Late)ArtDefineTag>(.*?)</', b):
            if t not in users[a]:
                users[a].append(t)
out = open(os.path.join(HERE, 'artlist.tsv'), 'w', encoding='utf-8')
for rel in R['kinds']['UnitArtInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<UnitArtInfo>.*?</UnitArtInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        nif = re.search(r'<NIF>(.*?)</NIF>', b)
        kfm = re.search(r'<KFM>(.*?)</KFM>', b)
        out.write('\t'.join([t, nif.group(1) if nif else '', kfm.group(1) if kfm else '', ','.join(users.get(t, [])), os.path.basename(rel)]) + '\n')
