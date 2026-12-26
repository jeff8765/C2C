# -*- coding: utf-8 -*-
"""Summary of the plan's clone units (live values). python clones.py [TYPE ...]"""
import os, re, sys, csv
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

types = sys.argv[1:]
if not types:
    types = [r['clone'] for r in C.plan_rows()]
seen = set()
for t in types:
    if t in seen:
        continue
    seen.add(t)
    u = C.LIVE[t]
    def g(tag):
        c = C.child(u, tag)
        if c is None:
            return '-'
        if len(c):
            return ','.join((e.text or '').strip() for e in c.iter() if C.ln(e) in ('UnitType', 'BonusType', 'BuildingType', 'PromotionType') )
        return (c.text or '').strip()
    print('%-28s %-24s %-26s c%-5s s%-4s air%-4s mv%s obs=%s upg=%s bonus=%s pbon=%s and=%s or=%s fp=%s tc=%s' % (
        t, g('Combat'), g('PrereqTech'), g('iCost'), g('iCombat'), g('iAirCombat'), g('iMoves'), g('ObsoleteTech'),
        g('UnitUpgrades'), g('BonusType'), g('PrereqBonuses'), g('PrereqAndBuildings'), g('PrereqOrBuildings'),
        g('FreePromotions'), 'Y' if C.child(u, 'TrainCondition') is not None else '-'))
