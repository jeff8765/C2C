# -*- coding: utf-8 -*-
"""bfind.py REGEX [field=REGEX ...] - search the cached core building dump (EL/_work/core_buildings.json, read-only) and
the GreatWonders file; print Type, name, tech(x), obsolete, religion prereqs, replaced-by."""
import os, re, sys, json
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
T = R['techs']
cache = os.path.join(HERE, 'core_buildings_all.json')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def flat(el):
    kids = [c for c in el if ln(c)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (ln(c), flat(c)) for c in kids) + '}'


if not os.path.exists(cache):
    D = {}
    bdir = os.path.join(MOD, 'Assets', 'XML', 'Buildings')
    for f in os.listdir(bdir):
        if not f.endswith('_CIV4BuildingInfos.xml'):
            continue
        root = etree.parse(os.path.join(bdir, f), etree.XMLParser(remove_comments=True)).getroot()
        for el in root.iter():
            if ln(el) != 'BuildingInfo':
                continue
            d = {'_file': f}
            for c in el:
                if ln(c):
                    d[ln(c)] = flat(c)
            if 'Type' in d:
                D[d['Type']] = d
    json.dump(D, open(cache, 'w'), indent=0)
D = json.load(open(cache))
pat = re.compile(sys.argv[1])
conds = [a.split('=', 1) for a in sys.argv[2:]]


def tx(t):
    return '%s(x%s)' % (t, T[t]['x'] if t in T else '?')


for b, d in sorted(D.items()):
    if not pat.search(b):
        continue
    if any(not re.search(v, d.get(k, '')) for k, v in conds):
        continue
    name = R['buildings'].get(b, {}).get('name')
    rel = ' '.join('%s=%s' % (k, d[k]) for k in ('PrereqReligion', 'ReligionType', 'PrereqCorporation', 'StateReligion', 'PrereqOrReligions') if d.get(k))
    print('%-46s %-30s %-10s tech=%s obs=%s cost=%s %s repl=%s %s' % (
        b, name, d['_file'][:10], tx(d.get('PrereqTech', '')), tx(d.get('ObsoleteTech', '')), d.get('iCost'), rel,
        ','.join(re.findall(r'(BUILDING_\w+)', d.get('ReplacementBuildings', ''))), d.get('iMaxGlobalInstances', '')))
