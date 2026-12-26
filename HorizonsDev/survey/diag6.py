# -*- coding: utf-8 -*-
"""What is EnabledCivilizationTypes used for? List its users."""
import os
from collections import Counter
import c2c_model as M

m = M.build('listed')
B = m.buildings
T = m.techs
rows = []
for t, e in B.items():
    el = e.el('EnabledCivilizationTypes')
    if el is None:
        continue
    pt = e.get('PrereqTech') or ''
    era = T[pt].get('Era').replace('C2C_ERA_', '') if pt in T else ''
    rows.append((era, pt, t, M.english(m, e.get('Description')), e.get('iCost') or '-', e.get('ObsoleteTech') or ''))
print(len(rows))
print(Counter(r[0] for r in rows))
for r in sorted(rows, key=lambda r: (m.era_index.get('C2C_ERA_' + r[0], -1), r[1], r[2])):
    print("%-12s %-32s %-44s %-34s cost=%-5s obs=%s" % r)

# how many regular Earth buildable prehistoric buildings exist in total vs with this tag
tot = Counter()
tag = Counter()
for t, e in B.items():
    pt = e.get('PrereqTech') or ''
    if pt not in T:
        continue
    era = T[pt].get('Era')
    if e.get('iCost') and e.get('iMaxGlobalInstances') != '1' and e.get('iMaxPlayerInstances') != '1':
        tot[era] += 1
        if e.el('EnabledCivilizationTypes') is not None:
            tag[era] += 1
for era in m.eras:
    if tot[era]:
        print("%-22s regular buildable=%4d  with EnabledCivilizationTypes=%4d" % (era, tot[era], tag[era]))
