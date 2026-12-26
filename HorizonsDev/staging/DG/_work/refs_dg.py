# -*- coding: ascii -*-
"""Read-only: which live building / unit / project entries name the given Types (comment-blanked parser), and the
techs of given buildings. python refs_dg.py TYPE ..."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'content', 'r8', 'research', 'r8-res-endgame'))
import inv
T = set(sys.argv[1:])
for suffix, tag in (('CIV4BuildingInfos.xml', 'BuildingInfo'), ('CIV4UnitInfos.xml', 'UnitInfo'),
                    ('CIV4ProjectInfo.xml', 'ProjectInfo')):
    for ty, e, f in inv.entries(suffix, tag):
        if ty in T:
            print('DEF %s tech=%s obs=%s file=%s' % (ty, inv.txt(e, 'PrereqTech'), inv.txt(e, 'ObsoleteTech'), os.path.basename(f)))
            for p in e.iter():
                if p.tag in ('BuildingType',) and p.text:
                    print('     needs %s (%s)' % (p.text.strip(), 'in-city/amount/or'))
            continue
        for el in e.iter():
            if el.text and el.text.strip() in T and el.tag != 'Type':
                print('REF %s <%s> %s in %s (%s)' % (ty, el.tag, el.text.strip(), os.path.basename(f), tag))
