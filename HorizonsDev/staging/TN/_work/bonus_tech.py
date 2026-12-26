# -*- coding: ascii -*-
"""Print TechCityTrade / TechReveal of bonuses (live XML, comments stripped) plus the tech's grid column.

    python bonus_tech.py BONUS_X [BONUS_Y ...]      (or a regex with --re)
"""
import glob, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml'))
files += glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True)


def ln(e):
    return etree.QName(e).localname if isinstance(e.tag, str) else ''


out = {}
for f in files:
    try:
        root = etree.parse(f, etree.XMLParser(remove_comments=True)).getroot()
    except Exception:
        continue
    for e in root.iter():
        if ln(e) != 'BonusInfo':
            continue
        d = dict((ln(c), (c.text or '').strip()) for c in e)
        t = d.get('Type')
        if t:
            out[t] = (d.get('TechCityTrade', ''), d.get('TechReveal', ''), os.path.basename(f))
args = [a for a in sys.argv[1:] if a != '--re']
for a in args:
    keys = [k for k in sorted(out) if re.search(a, k)] if '--re' in sys.argv else [a]
    for k in keys:
        v = out.get(k)
        if not v:
            print('%-34s NOT FOUND' % k)
            continue
        t = R['techs'].get(v[0], {})
        print('%-34s trade %-30s x%-4s %-22s %s' % (k, v[0], t.get('x', '?'), t.get('era', '?'), v[2]))
