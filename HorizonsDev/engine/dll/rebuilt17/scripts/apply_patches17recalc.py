# -*- coding: ascii -*-
"""Engine rebuilt17, the recalculation fix (round 14, engineer r14-engine, 2026-12-06).

Built on the rebuilt16 source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild16 = rebuilt16-rc3, DLL sha1 dfdc436ff5e3).
One item, one file (CvCity.cpp), no header, no new member, no save-format change.  Proof and bench test:
HorizonsDev/content/r14/ENGINE_R17.md.

  D1  CvCity::recalculateModifiers (only ever called by CvGame::recalculateModifiers -> CvTeam -> CvPlayer): before the
      city re-processes a building of its ledger, it drops what it holds as per-building commerce change for that
      building.  Since CvCity::clearModifierTotals() that value can only be the OWNER's per-building commerce change
      (CvPlayer::changeBuildingCommerceChange, i.e. GlobalBuildingExtraCommerces of the player's buildings) pushed in
      while the building looked fully active; processBuilding() then adds the owner's whole change once.  Without D1
      every city that re-processes a target building after a source building was re-processed (in an earlier city or
      earlier in its own ledger) holds that source's share twice.

    python apply_patches17recalc.py --src=<copy>/Sources [--check] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r17patch import apply_items, marker

ITEMS = [
    ('D1', 'recalculation no longer doubles the owner\'s per-building commerce change (GlobalBuildingExtraCommerces)', [
        dict(file='CvCity.cpp', what='recalc building loop', func='void CvCity::recalculateModifiers()', mode='after',
             anchor=['foreach_(const BuildingTypes eTypeX, getHasBuildings())', '{'],
             text='''            // ''' + marker('D1') + ''' (see HorizonsDev\\content\\r14\\ENGINE_R17.md): CvPlayer::changeBuildingCommerceChange
            // pushes the owner's per-building commerce change into every city where the building is fully active, and
            // clearModifierTotals() leaves every ledger building fully active until its city re-processes it here.  So
            // what this city holds for eTypeX now is exactly the owner's change pushed in since the clear (city events,
            // player events and vote sources are replayed after this loop), and processBuilding() below adds the owner's
            // whole change again - the doubling.  Drop the pushed part first; afterwards the city holds the owner's change
            // once while the building is fully active, as in a game that was never recalculated.
            for (int iHzC = 0; iHzC < NUM_COMMERCE_TYPES; iHzC++)
            {
                if (getBuildingCommerceChange(eTypeX, (CommerceTypes)iHzC) != 0)
                {
                    setBuildingCommerceChange(eTypeX, (CommerceTypes)iHzC, 0);
                }
            }'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches17recalc.py'))
