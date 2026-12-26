# -*- coding: utf-8 -*-
"""Survey helper for batch TM: every live bonus matching a regex with TechReveal / TechCityTrade and the trade tech's column.
    python look_bonus.py <regex>
"""
import glob, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
    glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True)
p = re.compile(sys.argv[1], re.I)
for f in files:
    try:
        root = ET.parse(f).getroot()
    except ET.ParseError as e:
        continue
    for e in root.iter():
        if not e.tag.endswith('BonusInfo'):
            continue
        d = {}
        for c in e:
            d[c.tag.split('}')[-1]] = (c.text or '').strip()
        t = d.get('Type', '')
        if not p.search(t):
            continue
        tr = d.get('TechCityTrade', '')
        x = R['techs'].get(tr, {}).get('x', '?')
        print('%-34s trade=%-30s x=%-4s class=%s  %s' % (t, tr, x, d.get('BonusClassType', ''), os.path.basename(f)))
