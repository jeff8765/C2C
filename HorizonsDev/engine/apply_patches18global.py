# -*- coding: ascii -*-
"""Engine rebuilt18, the AI values GlobalBuildingExtraCommerces (round 14, engineer r14-engine, 2026-12-06;
DECISIONS_R14 40.3).

Built on the rebuilt17 source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild17 = rebuilt17, DLL sha1 0c6e281e9dce,
which is rebuilt16 + apply_patches17recalc.py D1).  One item, one file (CvCityAI.cpp), no header, no new member, no
save-format change.  Paper: HorizonsDev/content/r14/ENGINE_R18.md.

  A1  CvCityAI::getBuildingCommerceValue (the per-commerce value of a building's OWN commerce, called by both building
      value paths - AI_buildingValueThresholdOriginalUncached and the cached CalculateAllBuildingValues - for every focus
      flag and, through AI_getBuildingCommerceValue, for the general pass): the building's GlobalBuildingExtraCommerces
      (N commerce of type c on every copy of building X the owner has) is added to the building's own base commerce
      change as N x the owner's copies of X (+1 when X is the building itself and this city has not got it yet), the way
      CvCity::getBaseCommerceRateFromBuilding100 folds GlobalReligionCommerce / GlobalCorporationCommerce in (commerce
      per holder x number of holders).  Everything after that (x4, culture weighting, the city's commerce modifier,
      focus flags, AI_commerceWeight, limited-wonder rank rule) is the function's own, unchanged.  Buildings without the
      tag skip an empty loop.
  A2  (decision 41) same function: a building the city does not have yet also counts what its owner already pays on
      every copy of it (CvPlayer::getBuildingCommerceChange = GlobalBuildingExtraCommerces of the owner's buildings +
      civic BuildingCommerceChanges); the city's own per-building change holds none of that until it has the building.

    python apply_patches18global.py --src=<copy>/Sources [--check] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r18patch import apply_items, marker

ITEMS = [
    ('A1', 'the AI values GlobalBuildingExtraCommerces as the building\'s own commerce x the owner\'s copies of the target', [
        dict(file='CvCityAI.cpp', what='getBuildingCommerceValue base change', func='int CvCityAI::getBuildingCommerceValue(', mode='after',
             anchor=['int iBaseCommerceChange = getBaseCommerceRateFromBuilding100((CommerceTypes)iI, eBuilding);'],
             text='''    // ''' + marker('A1') + ''' (see HorizonsDev\\content\\r14\\ENGINE_R18.md): GlobalBuildingExtraCommerces - this building
    // gives pair.second[iI] to every copy of building pair.first its owner has (CvCity::processBuilding ->
    // CvPlayer::changeBuildingCommerceChange); the AI read none of it.  Counted here as part of the building's own
    // commerce, the way CvCity::getBaseCommerceRateFromBuilding100 folds in GlobalReligionCommerce and
    // GlobalCorporationCommerce (commerce per holder x number of holders): amount x the owner's copies of the target,
    // plus the copy this city gains when the target is this building itself.  The weights below are unchanged.
    // A building without the tag only tests an empty list.
    foreach_(const BuildingCommerce& pair, kBuilding.getGlobalBuildingCommerceChanges())
    {
        const int iHzChange = pair.second[iI];
        if (iHzChange != 0)
        {
            const int iHzCopies = kOwner.getBuildingCount(pair.first) + (pair.first == eBuilding && !hasBuilding(eBuilding) ? 1 : 0);
            iBaseCommerceChange += 100 * iHzChange * iHzCopies;
        }
    }'''),
    ]),
    ('A2', 'a building the city lacks also counts what its owner already pays on every copy of it (decision 41)', [
        dict(file='CvCityAI.cpp', what='getBuildingCommerceValue owner change', func='int CvCityAI::getBuildingCommerceValue(', mode='before',
             anchor=['int iResult = 4 * (iBaseCommerceChange + 100 * aiFreeSpecialistCommerce[iI]); // iResult is scaled by 100 at this point'],
             text='''    // ''' + marker('A2') + ''' (see HorizonsDev\\content\\r14\\ENGINE_R18.md, DECISIONS_R14 41): the owner's per-building
    // commerce change (CvPlayer::m_ppiBuildingCommerceChange: GlobalBuildingExtraCommerces of the owner's buildings and
    // the civics' BuildingCommerceChanges, nothing else) reaches a copy only once the city holds it (pushed into fully
    // active copies, added by processBuilding); until then getBaseCommerceRateFromBuilding100 above holds none of it.
    if (!hasBuilding(eBuilding))
    {
        iBaseCommerceChange += 100 * kOwner.getBuildingCommerceChange(eBuilding, (CommerceTypes)iI);
    }
'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches18global.py'))
