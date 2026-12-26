# -*- coding: ascii -*-
"""Neighbour printer for the infill batches ZI ZJ ZK ZN (helper, holds no batch data).

    python nb.py TECH_A TECH_B ...        live ordinary buildings on each tech (and, if fewer than 3, on the
                                          other techs of the same live column), compact stats like content\\r3\\showb.py
    python nb.py --type BUILDING_X ...    stats of named live buildings
Read only (sys.dont_write_bytecode)."""
import sys
sys.dont_write_bytecode = True
import os, io, pickle
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M

SKIP = set('Type Description Civilopedia Strategy Advisor ArtDefineTag MovieDefineTag Flavors fVisibilityPriority iAsset '
           'ConstructSound iCostSizeModifier iCostCountModifier iCostMaterialsModifier iCostComplexityModifier Help '
           'bGraphicalOnly iAIWeight MapCategoryTypes iHurryCostModifier iConquestProb'.split())
LEAF = ('iYield', 'iCommerce', 'BuildingType', 'MapCategoryType', 'TerrainType', 'BonusType')


def comp(el):
    ks = [c for c in el if isinstance(c.tag, str)]
    if not ks:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (M.ln(c), comp(c)) if len([k for k in c if isinstance(k.tag, str)]) or
                          M.ln(c) not in LEAF else comp(c) for c in ks) + '}'


def show(m, t, e):
    name = M.english(m, e.get('Description')) or ''
    out = []
    for k, v in e.tags.items():
        if k in SKIP:
            continue
        s = comp(v)
        for p in ('BUILDING_', 'TECH_', 'SPECIALIST_', 'TERRAIN_', 'BONUS_', 'PROPERTY_', 'PROPERTYSOURCE_'):
            s = s.replace(p, '')
        out.append('%s=%s' % (k, s))
    return '## %s | %s\n   %s' % (t, name, '; '.join(out))


def is_ordinary(e):
    for k in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'iMaxTeamInstances'):
        v = e.get(k)
        if v not in (None, '', '-1', '0'):
            return False
    return True


def main(args):
    m = M.build()
    if args and args[0] == '--type':
        for t in args[1:]:
            if t in m.buildings:
                print(show(m, t, m.buildings[t]))
            else:
                print('?? %s' % t)
        return
    techs = m.techs
    if args and args[0] == '--tag':           # --tag TAG [N]: ordinary buildings using TAG, with their tech column
        n = int(args[2]) if len(args) > 2 else 12
        hits = [(t, e) for t, e in m.buildings.items() if e.el(args[1]) is not None and is_ordinary(e)]
        print('%d ordinary buildings use %s' % (len(hits), args[1]))
        for t, e in hits[:n]:
            te = techs.get(e.get('PrereqTech'))
            print('%s  [%s col %s]  %s=%s' % (t, e.get('PrereqTech'), te.get('iGridX') if te is not None else '?',
                                            args[1], comp(e.el(args[1]))))
        return
    for tech in args:
        te = techs.get(tech)
        gx = te.get('iGridX') if te is not None else '?'
        on = [(t, e) for t, e in m.buildings.items() if e.get('PrereqTech') == tech and is_ordinary(e)]
        print('==== %s  live column %s : %d ordinary' % (tech, gx, len(on)))
        for t, e in on:
            print(show(m, t, e))
        if len(on) < 3 and te is not None:
            same = [x for x, xe in techs.items() if xe.get('iGridX') == gx and x != tech]
            more = [(t, e) for t, e in m.buildings.items() if e.get('PrereqTech') in same and is_ordinary(e)]
            print('   -- same column (%s): %d ordinary' % (gx, len(more)))
            for t, e in more[:6]:
                print('   ' + show(m, t, e).replace('\n', '\n   ') + '   [%s]' % e.get('PrereqTech'))
        print()


if __name__ == '__main__':
    main(sys.argv[1:])
