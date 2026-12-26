# -*- coding: ascii -*-
"""Round 21 (performance), items A0 + A1.  Format: engine/r21patch.py.

A0  The round's switch: a cached global define HZ_PERF21_OFF (bit mask, 0 = every item on; a missing XML entry reads
    as 0).  Python can flip it in a running game: GC.setDefineINT("HZ_PERF21_OFF", n) re-caches the globals.
      1 = A1   2 = B1   4 = C1   8 = D1   16 = E1   32 = B2   64 = B3   128 = E2   256 = B4   512 = B5   1024 = C2
      2048 = D2
A1  CvPlayerAI::AI_baseBonusVal (the value of a resource to an AI) walked all unit types (2,418) and all building types
    (8,449) for every resource, although a type that does not mention the resource adds exactly 0.  A per-resource list
    of the types that mention it (file-static, built on first use from the same getters the loops read, dropped whenever
    the info replacements are recalculated = every new game / load) replaces the two loops' ranges.  Result-identical:
    same types in the same order, the skipped ones contributed 0 and have no side effect (no random numbers).
"""

A0 = ('A0', 'cached global define HZ_PERF21_OFF (bit mask that switches the round-21 items off)', [
    dict(file='GlobalDefines.h', what='the define',
         anchor=['DO(int, MAX_TRADE_ROUTES) \\'],
         mode='after',
         text='''\
    DO(int, HZ_PERF21_OFF) /* Horizons r21 A0: bit mask, 0 = all round-21 performance items on */ \\'''),
])

A1 = ('A1', 'AI_baseBonusVal: per-bonus index of the unit and building types that mention the bonus', [
    dict(file='CvGlobals.cpp', what='drop the index when the info replacements change',
         anchor=['void cvInternalGlobals::updateReplacements()', '{'],
         mode='replace',
         text='''\
// Horizons r21 A1: CvPlayerAI.cpp keeps a per-bonus index of unit / building infos; it must not outlive the infos.
void hzPerf21InvalidateBonusIndex();

void cvInternalGlobals::updateReplacements()
{
    hzPerf21InvalidateBonusIndex(); // Horizons r21 A1'''),
    dict(file='CvPlayerAI.cpp', what='the index',
         anchor=['//Value sans corporation',
                 'int CvPlayerAI::AI_baseBonusVal(BonusTypes eBonus, bool bForTrade) const'],
         mode='before',
         text='''\
// Horizons r21 A1 (2026-12): AI_baseBonusVal walked every unit type and every building type for every bonus, though
// a type that does not mention the bonus contributes exactly 0 (and the walk has no side effect).  These lists hold,
// per bonus, the types that mention it - found with the very getters the two loops read - in ascending order, so the
// loops visit the same contributing types in the same order.  Built on first use per bonus; dropped by
// cvInternalGlobals::updateReplacements (every new game and every load), so they never outlive the infos.
namespace
{
    std::vector< std::vector<int> > s_aHzPerf21BonusUnits;
    std::vector< std::vector<int> > s_aHzPerf21BonusBuildings;
    std::vector<char> s_abHzPerf21BonusIndexed;

    void hzPerf21IndexBonus(const BonusTypes eBonus)
    {
        const int iNumBonuses = GC.getNumBonusInfos();

        if ((int)s_abHzPerf21BonusIndexed.size() != iNumBonuses)
        {
            s_aHzPerf21BonusUnits.clear();
            s_aHzPerf21BonusUnits.resize(iNumBonuses);
            s_aHzPerf21BonusBuildings.clear();
            s_aHzPerf21BonusBuildings.resize(iNumBonuses);
            s_abHzPerf21BonusIndexed.assign(iNumBonuses, 0);
        }
        std::vector<int>& aUnits = s_aHzPerf21BonusUnits[eBonus];
        aUnits.clear();

        for (int iI = 0; iI < GC.getNumUnitInfos(); iI++)
        {
            const CvUnitInfo& kUnit = GC.getUnitInfo((UnitTypes)iI);

            if (kUnit.getPrereqAndBonus() == eBonus
            || kUnit.getBonusProductionModifier(eBonus) != 0
            || algo::any_of_equal(kUnit.getPrereqOrBonuses(), eBonus))
            {
                aUnits.push_back(iI);
            }
        }
        std::vector<int>& aBuildings = s_aHzPerf21BonusBuildings[eBonus];
        aBuildings.clear();

        for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)
        {
            const CvBuildingInfo& kBuilding = GC.getBuildingInfo((BuildingTypes)iI);

            bool bMentions =
            (
                kBuilding.getPrereqAndBonus() == eBonus
                || kBuilding.getPowerBonus() == eBonus
                || kBuilding.getBonusProductionModifier(eBonus) != 0
                || kBuilding.getBonusDefenseChanges(eBonus) != 0
                || kBuilding.getBonusHappinessChanges().getValue(eBonus) != 0
                || kBuilding.getBonusHealthChanges().getValue(eBonus) != 0
                || algo::any_of_equal(kBuilding.getPrereqOrBonuses(), eBonus)
            );
            for (int iJ = 0; !bMentions && iJ < NUM_YIELD_TYPES; iJ++)
            {
                bMentions = kBuilding.getBonusYieldModifier(eBonus, iJ) != 0 || kBuilding.getBonusYieldChanges(eBonus, iJ) != 0;
            }
            for (int iJ = 0; !bMentions && iJ < NUM_COMMERCE_TYPES; iJ++)
            {
                bMentions = kBuilding.getBonusCommercePercentChanges(eBonus, iJ) != 0 || kBuilding.getBonusCommerceModifier(eBonus, iJ) != 0;
            }
            if (bMentions)
            {
                aBuildings.push_back(iI);
            }
        }
        s_abHzPerf21BonusIndexed[eBonus] = 1;
    }

    // NULL = the item is switched off (HZ_PERF21_OFF & 1): the caller walks every type as before.
    const std::vector<int>* hzPerf21BonusList(const BonusTypes eBonus, const bool bBuildings)
    {
        if ((GC.getHZ_PERF21_OFF() & 1) || eBonus < 0 || eBonus >= GC.getNumBonusInfos())
        {
            return NULL;
        }
        if ((int)s_abHzPerf21BonusIndexed.size() != GC.getNumBonusInfos() || !s_abHzPerf21BonusIndexed[eBonus])
        {
            hzPerf21IndexBonus(eBonus);
        }
        return bBuildings ? &s_aHzPerf21BonusBuildings[eBonus] : &s_aHzPerf21BonusUnits[eBonus];
    }
}

void hzPerf21InvalidateBonusIndex()
{
    s_abHzPerf21BonusIndexed.clear();
}
'''),
    dict(file='CvPlayerAI.cpp', what='unit loop over the index', func='int CvPlayerAI::AI_baseBonusVal(',
         anchor=['for (int iI = 0; iI < GC.getNumUnitInfos(); iI++)',
                 '{',
                 'const CvUnitInfo& kLoopUnit = GC.getUnitInfo((UnitTypes)iI);'],
         mode='replace',
         text='''\
                    // Horizons r21 A1: only the unit types that mention eBonus (the others add 0); NULL = switched off.
                    const std::vector<int>* pHzUnitList = hzPerf21BonusList(eBonus, false);
                    const int iHzNumUnits = pHzUnitList ? (int)pHzUnitList->size() : GC.getNumUnitInfos();

                    for (int iHzUnit = 0; iHzUnit < iHzNumUnits; iHzUnit++)
                    {
                        const int iI = pHzUnitList ? (*pHzUnitList)[iHzUnit] : iHzUnit;
                        const CvUnitInfo& kLoopUnit = GC.getUnitInfo((UnitTypes)iI);'''),
    dict(file='CvPlayerAI.cpp', what='building loop over the index', func='int CvPlayerAI::AI_baseBonusVal(',
         anchor=['for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)',
                 '{',
                 'const BuildingTypes eBuildingX = static_cast<BuildingTypes>(iI);'],
         mode='replace',
         text='''\
                // Horizons r21 A1: only the building types that mention eBonus (the others add 0); NULL = switched off.
                const std::vector<int>* pHzBuildingList = hzPerf21BonusList(eBonus, true);
                const int iHzNumBuildings = pHzBuildingList ? (int)pHzBuildingList->size() : GC.getNumBuildingInfos();

                for (int iHzBuilding = 0; iHzBuilding < iHzNumBuildings; iHzBuilding++)
                {
                    const int iI = pHzBuildingList ? (*pHzBuildingList)[iHzBuilding] : iHzBuilding;
                    const BuildingTypes eBuildingX = static_cast<BuildingTypes>(iI);'''),
])

ITEMS = [A0, A1]
