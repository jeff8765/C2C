# -*- coding: utf-8 -*-
"""READ-ONLY: condensed view of live unit entries (first full definition), one line per leaf / list.
python brief.py TYPE ..."""
import json, os, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
kind = 'UnitInfo'
args = sys.argv[1:]
if args and args[0] == '--art':
    kind = 'UnitArtInfo'; args = args[1:]
want = set(args)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def flat(e):
    kids = [c for c in e if ln(c)]
    if not kids:
        return (e.text or '').strip()
    leaves = [c for c in e.iter() if ln(c) and not [k for k in c if ln(k)]]
    return ' '.join('%s=%s' % (ln(c), (c.text or '').strip()) for c in leaves)


seen = set()
for rel in R['kinds'][kind]['files']:
    root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for e in root.iter():
        if ln(e) != kind:
            continue
        t = [c for c in e if ln(c) == 'Type']
        if not t or (t[0].text or '').strip() not in want or t[0].text.strip() in seen:
            continue
        name = t[0].text.strip()
        if os.path.basename(rel).lower().startswith('zdepend'):
            print('### (merge entry) %s in %s' % (name, rel))
        else:
            seen.add(name)
            print('### %s  (%s)' % (name, rel))
        for c in e:
            if not ln(c):
                continue
            v = flat(c)
            if ln(c) == 'SubCombatTypes':
                v = ' '.join(x.text.replace('UNITCOMBAT_', '') for x in c if ln(x))
            print('  %-26s %s' % (ln(c), v[:400]))
