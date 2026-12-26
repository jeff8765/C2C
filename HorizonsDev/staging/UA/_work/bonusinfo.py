# -*- coding: utf-8 -*-
"""python bonusinfo.py BONUS_X ... -> TechReveal / TechCityTrade (with grid x) of each bonus."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
want = set(sys.argv[1:])
for rel in R['kinds']['BonusInfo']['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>.*?</BonusInfo>', s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b).group(1)
        if t in want:
            out = [t]
            for tag in ('TechReveal', 'TechCityTrade', 'TechObsolete'):
                v = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b)
                v = v.group(1) if v else '-'
                out.append('%s=%s(%s)' % (tag, v, T.get(v, {}).get('x', '')))
            print(' '.join(out), os.path.basename(rel))
