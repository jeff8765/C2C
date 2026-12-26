# -*- coding: ascii -*-
"""Read-only probe for batch LA: live buildings carrying a tag, with their technology's era and live column.
   python probe_la.py <Tag> [era-substring]"""
import json, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


tag = sys.argv[1]
eraf = sys.argv[2].upper() if len(sys.argv) > 2 else ''
for rel in R['kinds']['BuildingInfo']['files']:
    p = os.path.join(MOD, rel)
    if not os.path.isfile(p):
        continue
    root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for e in root.iter():
        if ln(e) != 'BuildingInfo':
            continue
        d = dict((ln(c), c) for c in e if ln(c))
        if tag not in d or 'Type' not in d:
            continue
        tech = (d['PrereqTech'].text or '').strip() if 'PrereqTech' in d else ''
        ti = R['techs'].get(tech, {})
        era = ti.get('era', '')
        if eraf and eraf not in era:
            continue
        v = d[tag]
        val = ' '.join((x.text or '').strip() for x in v.iter() if ln(x) and not [y for y in x if ln(y)]) if len(v) else (v.text or '').strip()
        kind = 'WW' if 'iMaxGlobalInstances' in d else ('NW' if 'iMaxPlayerInstances' in d else 'REG')
        print('%-3s %-45s %-32s %-20s x%-4s %s' % (kind, d['Type'].text, tech, era[8:], ti.get('gx', ''), val[:80]))
