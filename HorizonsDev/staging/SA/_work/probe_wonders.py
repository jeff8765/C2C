# -*- coding: utf-8 -*-
"""probe_wonders.py - compact effect summary of live wonders (and selected buildings) for strength calibration.
    python probe_wonders.py NW <x0> <x1>         National Wonders whose tech column is in [x0, x1]
    python probe_wonders.py WW <x0> <x1>         World Wonders
    python probe_wonders.py TYPE <BUILDING_X> .. full child tag list of the named buildings
Writes the result to stdout (ASCII)."""
import os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

SKIP = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'MovieDefineTag', 'ConstructSound',
        'fVisibilityPriority', 'MapCategoryTypes', 'iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
        'iCostComplexityModifier', 'Flavors', 'iAsset', 'iHurryCostModifier', 'iMaxPlayerInstances', 'iMaxGlobalInstances',
        'bNeverCapture', 'iConquestProb', 'bNukeImmune', 'HotKey', 'iOrderPriority', 'Button', 'iAIWeight',
        'iDCMAirbombMission', 'NotGameOptions', 'PrereqGameOptions'}


def flat(el, depth=0):
    """compact text of an element subtree"""
    kids = [c for c in el if M.ln(c)]
    if not kids:
        return (el.text or '').strip()
    parts = []
    for c in kids:
        v = flat(c, depth + 1)
        parts.append('%s=%s' % (M.ln(c), v) if len([x for x in c if M.ln(x)]) == 0 else '%s{%s}' % (M.ln(c), v))
    s = ' '.join(parts)
    return s


def main():
    m = M.build()
    mode = sys.argv[1]
    T = m.techs

    def tx(t):
        e = T.get(t)
        return int(e.get('iGridX') or 0) if e is not None else -1

    if mode == 'TYPE':
        for t in sys.argv[2:]:
            e = m.buildings.get(t)
            if e is None:
                print(t, 'NOT FOUND')
                continue
            print('==', t, M.english(m, e.get('Description')), M.rel(e.defined_in))
            for k, el in e.tags.items():
                print('   %s: %s' % (k, flat(el)[:400]))
        return
    x0, x1 = int(sys.argv[2]), int(sys.argv[3])
    rows = []
    for t, e in m.buildings.items():
        cls = 'WW' if e.get('iMaxGlobalInstances') == '1' else ('NW' if e.get('iMaxPlayerInstances') == '1' else 'REG')
        if cls != mode:
            continue
        pt = e.get('PrereqTech')
        if pt is None or pt not in T or T[pt].get('bDisable') == '1':
            continue
        x = tx(pt)
        if not (x0 <= x <= x1):
            continue
        cats = ','.join(c.replace('MAPCATEGORY_', '')[:5] for c in e.list('MapCategoryTypes'))
        eff = []
        for k, el in e.tags.items():
            if k in SKIP or k.startswith('Prereq') or k in ('PrereqTech', 'ObsoleteTech', 'iCost', 'Bonus', 'TechTypes'):
                continue
            eff.append('%s:%s' % (k, flat(el)[:160]))
        rows.append((x, t, M.english(m, e.get('Description')), e.get('iCost'), cats, ' | '.join(eff)))
    for x, t, nm, c, cats, eff in sorted(rows):
        print('x%-3d %-42s %-34s cost=%-7s %s\n      %s' % (x, t[9:], (nm or '')[:34], c, cats, eff[:1500]))


if __name__ == '__main__':
    main()
