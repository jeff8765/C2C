# -*- coding: utf-8 -*-
"""Read-only: tag-by-tag comparison of each staged UA unit / art define with the live entry it was cloned from."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lxml import etree
import gen_ua as G

UA = G.UA


def flat(el):
    if len([c for c in el if G.ln(c)]) == 0:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (G.ln(c), flat(c)) for c in el if G.ln(c)) + '}'


def load(path, kind):
    root = etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()
    out = {}
    for e in root.iter():
        if G.ln(e) == kind:
            out[[c for c in e if G.ln(c) == 'Type'][0].text.strip()] = e
    return out


def short(s, n=170):
    for a in ('UNITCOMBAT_', 'SubCombatType=', 'BuildingType=BUILDING_', 'UnitType=', 'BonusType=BONUS_'):
        s = s.replace(a, '')
    return s if len(s) <= n else s[:n] + '...'


def diff(mine, src):
    m = [(G.ln(c), flat(c)) for c in mine if G.ln(c)]
    s = dict((G.ln(c), flat(c)) for c in src if G.ln(c))
    md = dict(m)
    same = [k for k, v in m if k in s and s[k] == v]
    print('   identical (%d): %s' % (len(same), ' '.join(same)))
    for k, v in m:
        if k in s and s[k] != v:
            print('   CHANGED %-22s %s  ->  %s' % (k, short(s[k], 80), short(v, 110)))
    for k, v in m:
        if k not in s:
            print('   ADDED   %-22s %s' % (k, short(v)))
    for k in s:
        if k not in md:
            print('   DROPPED %-22s %s' % (k, short(s[k])))


units = load(os.path.join(UA, 'Modules', 'Horizons', 'Horizons_UA_CIV4UnitInfos.xml'), 'UnitInfo')
arts = load(os.path.join(UA, 'Modules', 'Horizons', 'Horizons_UA_CIV4ArtDefines_Unit.xml'), 'UnitArtInfo')
for t, src, comment, u, artl in G.SPECS:
    print('=' * 100)
    print('%s  vs  %s' % (t, src))
    diff(units[t], G.UNITS[src])
    for at, asrc in artl:
        print('  art %s vs %s' % (at, asrc))
        diff(arts[at], G.ARTS[asrc])
