# -*- coding: ascii -*-
"""Exploration: per era (new grid) the live civic lines that Family uses. python scan_ia.py > scan_ia.txt"""
import live_ia

LINES = ['iPopulationgrowthratepercentage', 'iExtraHealth', 'iCivicHappiness', 'iGreatPeopleRateModifier',
         'iCivicPercentAnger', 'CommerceModifiers', 'BuildingHappinessChanges']
print('era starts', live_ia.era_starts())
print('grid has MILITARY_TREATISES:', live_ia.col('TECH_HZ_MILITARY_TREATISES'))
cv = live_ia.civics()
print('civics', len(cv))
for era, _ in live_ia.ERAS:
    rows = [c for c in cv if c['era'] == era]
    print('\n== %s (%d civics)' % (era, len(rows)))
    for tag in LINES:
        vals = [(c['fx'][tag], c['type'].replace('CIVIC_', '')) for c in rows if tag in c['fx']]
        if tag == 'BuildingHappinessChanges':
            vals = [(sum(v for _, v in x), n) for x, n in vals]
        print('  %-32s %s' % (tag, ', '.join('%s %s' % (n, v) for v, n in sorted(vals, key=lambda z: str(z[0])))))
    ups = {}
    for c in rows:
        ups[c['upkeep']] = ups.get(c['upkeep'], 0) + 1
    print('  upkeep', ups)
