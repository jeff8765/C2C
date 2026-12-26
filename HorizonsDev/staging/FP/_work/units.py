# -*- coding: ascii -*-
"""Print combat classes of some live early units (read only)."""
import glob, sys
import xml.etree.ElementTree as ET
MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos/Assets'
want = set(sys.argv[1:])
for f in glob.glob(MOD + '/**/*UnitInfos*.xml', recursive=True):
    try:
        r = ET.parse(f).getroot()
    except Exception:
        continue
    for u in r.iter():
        if not u.tag.endswith('UnitInfo'):
            continue
        d = {}
        subs = []
        for c in u:
            n = c.tag.split('}')[-1]
            if n == 'Type':
                d['t'] = c.text
            elif n in ('Combat', 'PrereqTech', 'Domain', 'Special'):
                d[n] = c.text
            elif n == 'SubCombatTypes':
                subs = [x.text for x in c.iter() if x.tag.split('}')[-1] == 'UnitCombatType']
        if d.get('t') in want:
            print(d.get('t'), d.get('Combat'), d.get('PrereqTech'), subs, f.split('Assets')[-1])
