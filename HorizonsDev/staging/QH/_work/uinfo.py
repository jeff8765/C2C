# -*- coding: utf-8 -*-
"""uinfo.py REGEX - live core units (Assets/XML/Units/*_CIV4UnitInfos.xml) matching REGEX: tech(x), cost, combat, upgrades,
plus every live event that hands the unit out as FreeUnit."""
import os, re, sys, json
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def val(el, name):
    for c in el:
        if ln(c) == name:
            return (c.text or '').strip()
    return ''


pat = re.compile(sys.argv[1])
udir = os.path.join(MOD, 'Assets', 'XML', 'Units')
for f in sorted(os.listdir(udir)):
    if not f.endswith('_CIV4UnitInfos.xml'):
        continue
    root = etree.parse(os.path.join(udir, f), etree.XMLParser(remove_comments=True)).getroot()
    for el in root.iter():
        if ln(el) != 'UnitInfo':
            continue
        t = val(el, 'Type')
        if not pat.search(t):
            continue
        pt = val(el, 'PrereqTech')
        ups = [ (c.text or '').strip() for c in el.iter() if ln(c) == 'UnitType' and ln(c.getparent()) == 'UnitUpgrade']
        andt = [(c.text or '').strip() for c in el.iter() if ln(c) == 'PrereqTech' and ln(c.getparent()) == 'TechTypes']
        print('%-28s %-12s tech=%s(x%s) and=%s cost=%s combat=%s str=%s moves=%s obs=%s upg=%s' % (
            t, f[:10], pt, T.get(pt, {}).get('x', '?'), ','.join(andt), val(el, 'iCost'), val(el, 'Combat'), val(el, 'iCombat'),
            val(el, 'iMoves'), val(el, 'ObsoleteTech'), ','.join(ups)))
