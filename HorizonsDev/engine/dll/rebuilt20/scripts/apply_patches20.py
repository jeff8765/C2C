# -*- coding: ascii -*-
"""Engine rebuilt20: the city AI's building valuation (AI audit 2026-12-12/13, user decision 2026-12-13
"let's try to fix the AI engine too").

Built on the rebuilt19b source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild19b = rebuilt19b, DLL sha1 66080eb1552a,
the engine in use).  One file (CvCityAI.cpp), no header, no new data member of any class the game saves, no
save-format change, no new virtual function: everything is inside CvCityAI's building choice.  Paper:
HorizonsDev/engine/NOTES_REBUILT20.md; the findings behind each item: HorizonsDev/content/audit/ai/AI_AUDIT.md.
Line numbers below are those of the rebuilt19b CvCityAI.cpp.

rebuilt20 (installed) = ITEMS: P2 P3 P4 W1 P6 P7 Y1 Y2 Y3.  P1 and W2 were built and benched (rc1, rc2, rc3a, rc3e)
and REJECTED - each cost the AIs 40-50 % of their production in the bench's uptake runs; they stay in REJECTED below,
described here as they were tried.  rc3b = this script's ITEMS = the installed rebuilt20 (source identical, checked).

  P1  The first building call of AI_chooseProduction ("really easy production trumps everything", 1649) asked for
      BUILDINGFOCUS_PRODUCTION only.  The cached GetValue counts a building only when its value in the asked buckets is
      above the threshold, so a building with commerce, happiness, health or upkeep effects but no production scored 0
      in the call that decides almost every build (bench T10/T12 of round 14: 97 % of the value lines, every choice).
      For computer players (never a human's governor) the call now asks for PRODUCTION | the city's economy flags
      (the same iEconomyFlags the later economy calls use: gold, research, maintenance, happy, healthy, espionage),
      still limited to buildings of at most 2 turns (x game speed).  Humans: unchanged.  (rc1 also added WONDEROK; the
      bench saw the AIs pour production into national wonders - rc2 leaves limited wonders out of this call.)
  P2  The PROPERTY (1 << 18) and INVESTIGATION (1 << 19) focus calls (AI_choosePropertyControlUnit 15154,
      AI_establishInvestigatorCoverage 15575) went through the value cache, whose GetValue loops only bits 0-17
      (NUM_REAL_BUILDINGFOCUS_FLAGS 18): both calls scored every building 0 and never chose one.  The property value
      and the investigation value now have their own cache indices (20, 21; NUM_ALL 20 -> 22) - x10 / x5 in the
      threshold set as the old flag-dependent code meant, x1 in the ANY set as before - and GetValue adds them when the
      call carries the flag.  They no longer inflate the EXPERIENCE bucket.  buildingMayHaveAnyValue lets buildings
      with investigation through an INVESTIGATION call.
  P3  getPropertySourceValue normalised a property change over the property's whole operational range.  Education
      spans -2,000,000 .. 2,000,000, so any education source was worth 1.  For a property with an era target level
      (only PROPERTY_EDUCATION has one) the window is now 8 x the target of the owner's era (at least 2,000) centred on
      the target, clipped to the operational range.  Properties without a target (crime, disease, pollution,
      flammability, tourism, preparedness) are unchanged.
  P4  Maintenance modifiers had no value (the MAINTENANCE bucket was never filled; only a building's own upkeep was
      counted).  The cache now adds the gold a building saves per turn - its city modifier in this city, its global,
      area, connected-city, distance, coastal-distance and number-of-cities modifiers in every city of the owner they
      reach - at the scale of the existing upkeep cost (gold x 100 x AI_goldValueAssessmentModifier / 500), into
      GOLDANDMAINTENANCE (read by GOLD and MAINTENANCE calls).
  W1  The WORLDWONDER bucket (+10 in a city of production rank <= 3) was given to world wonders only, so national
      wonders (capstones, destiny stations) had no focus value of their own.  rc2: a national wonder gets the same +10
      in the WONDEROK index, so the calls that carry WONDEROK (economy | WONDEROK 2683, culture 2476 / 2491) consider
      it; WORLDWONDER calls stay world wonders only.  (rc1 gave national wonders the WORLDWONDER bucket itself: every
      wonder roll then went to national wonders and the bench saw the AIs' production fall.)
  W2  Wonder calls (2365, 2596, 3378) are reached only when every earlier call fails, which the round-14 bench never
      saw.  A wonder roll for computer players now also runs right before the first building call, with the rules
      of the existing "opportunistic wonder build 3" (production rank <= 2-3, population > 3, the leader's
      WonderConstructRand, at most -25 war success), and only without danger (iDangerValue < 3).
  P6  AI_getBuildingYieldValue summed GlobalYieldModifiers / AreaYieldModifiers over GET_PLAYER((PlayerTypes)iI) with
      iI the YIELD index (players 0, 1, 2) instead of the owner's cities.
  P7  Building / global building production modifiers: iOriginalCost * (100 / (100 + iModifier)) is integer division
      (0 for any positive modifier: "the building becomes free"); now iOriginalCost * 100 / (100 + iModifier).  Both
      value paths (cached and uncached).
  Y1  A building's PowerYieldModifiers were not valued in a powered city (CvCity::getAdditionalYieldRateModifierByBuilding
      counts them, 11081-11084); now added to the yield modifier in AI_buildingYieldValue when the city has power.
  Y2  BonusYieldChanges were valued for commerce only (getBuildingCommerceValue 14557); food and production parts are
      now valued in AI_buildingYieldValue (x8 like the flat yield, for resources the city has).
  Y3  LocalSpecialistYieldChanges / LocalSpecialistCommerceChanges (extra yield per specialist of a type in this city)
      were not read; now valued per specialist of that type the city has, next to the global SpecialistYieldChanges.

    python apply_patches20.py --src=<copy>/Sources [--check] [--list] [--only=..|--skip=..]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r20patch import apply_items, marker

CHOOSE = 'void CvCityAI::AI_chooseProduction('
CALC = 'void CvCityAI::CalculateAllBuildingValues('
UNCACHED = 'int CvCityAI::AI_buildingValueThresholdOriginalUncached('

ITEMS = [
    ('P2', 'PROPERTY and INVESTIGATION get their own value-cache indices', [
        dict(file='CvCityAI.cpp', what='focus index defines', mode='replace',
             anchor=['#define NUM_ALL_BUILDINGFOCUS_FLAGS				20'],
             text='''// ''' + marker('P2') + ''' (NOTES_REBUILT20.md): the PROPERTY (1 << 18) and INVESTIGATION (1 << 19) flags lie
// outside the 18 real indices; their values get indices of their own.
#define BUILDINGFOCUSINDEX_PROPERTY			20
#define BUILDINGFOCUSINDEX_INVESTIGATION	21

#define NUM_ALL_BUILDINGFOCUS_FLAGS				22'''),
        dict(file='CvCityAI.cpp', what='GetValue adds the two indices', mode='after',
             anchor=['if ((iFocusFlags & (BUILDINGFOCUS_GOLD | BUILDINGFOCUS_MAINTENANCE)) != 0)',
                     '{',
                     'iValueThreshold += valueCache->m_thresholdSet.m_focusValues[BUILDINGFOCUSINDEX_GOLDANDMAINTENANCE];',
                     'iValueNoThreshold += valueCache->m_noThresholdSet.m_focusValues[BUILDINGFOCUSINDEX_GOLDANDMAINTENANCE];',
                     '}'],
             text='''        // ''' + marker('P2') + ''': the loop above stops at bit 17, so these two flags counted nothing
        if ((iFocusFlags & BUILDINGFOCUS_PROPERTY) != 0)
        {
            iValueThreshold += valueCache->m_thresholdSet.m_focusValues[BUILDINGFOCUSINDEX_PROPERTY];
            iValueNoThreshold += valueCache->m_noThresholdSet.m_focusValues[BUILDINGFOCUSINDEX_PROPERTY];
        }
        if ((iFocusFlags & BUILDINGFOCUS_INVESTIGATION) != 0)
        {
            iValueThreshold += valueCache->m_thresholdSet.m_focusValues[BUILDINGFOCUSINDEX_INVESTIGATION];
            iValueNoThreshold += valueCache->m_noThresholdSet.m_focusValues[BUILDINGFOCUSINDEX_INVESTIGATION];
        }'''),
        dict(file='CvCityAI.cpp', what='cache: investigation and property values', func=CALC, mode='replace',
             anchor=['if (iFocusFlags & BUILDINGFOCUS_INVESTIGATION)',
                     '{',
                     'iValue += kBuilding.getInvestigation() * 5;',
                     '}',
                     'else iValue += kBuilding.getInvestigation();',
                     '',
                     'if (iFocusFlags & BUILDINGFOCUS_PROPERTY)',
                     '{',
                     'iValue += buildingPropertiesValue(kBuilding) * 10;',
                     '}',
                     'else',
                     '{',
                     'iValue += buildingPropertiesValue(kBuilding);',
                     '}'],
             text='''                // ''' + marker('P2') + ''': the cache is filled once for all flags, so the old "x5 / x10 when the
                // call that happens to fill the cache carries the flag" gave values that depended on call order and
                // put them into EXPERIENCE.  Now: x5 / x10 in the flag's own threshold index, x1 in ANY (as before).
                {
                    const int iHzInvestigation = kBuilding.getInvestigation();
                    if (iHzInvestigation != 0)
                    {
                        valuesCache->AccumulateTo(BUILDINGFOCUSINDEX_INVESTIGATION, iHzInvestigation * 5, true);
                        valuesCache->AccumulateToAny(iHzInvestigation, false);
                    }
                    const int iHzPropertyValue = buildingPropertiesValue(kBuilding);
                    if (iHzPropertyValue != 0)
                    {
                        valuesCache->AccumulateTo(BUILDINGFOCUSINDEX_PROPERTY, iHzPropertyValue * 10, true);
                        valuesCache->AccumulateToAny(iHzPropertyValue, false);
                    }
                }'''),
        dict(file='CvCityAI.cpp', what='filter: investigation buildings in an INVESTIGATION call', func='bool CvCityAI::buildingMayHaveAnyValue(', mode='before',
             anchor=['if (kBuilding.isPower() || (kBuilding.getPowerBonus() != NO_BONUS && hasBonus((BonusTypes)(kBuilding.getPowerBonus()))))'],
             text='''    // ''' + marker('P2') + ''': a building whose only effect is investigation was never computed for the call that wants it
    if ((iFocusFlags & BUILDINGFOCUS_INVESTIGATION) != 0 && kBuilding.getInvestigation() > 0)
    {
        return true;
    }'''),
    ]),
    ('P3', 'education is valued over its era target window, not over +-2,000,000', [
        dict(file='CvCityAI.cpp', what='getPropertySourceValue window', func='int CvCityAI::getPropertySourceValue(', mode='replace',
             anchor=['const int iOperationalLow = kProperty.getOperationalRangeMin();',
                     'const int iOperationalHigh = kProperty.getOperationalRangeMax();',
                     'const int iOperationalRange = (iOperationalHigh - iOperationalLow);',
                     'if (iOperationalRange == 0) return 0;',
                     '',
                     'const CvProperties* cityProperties = getPropertiesConst();',
                     'const int iCurrentValue = cityProperties->getValueByProperty(eProperty);'],
             text='''    const CvProperties* cityProperties = getPropertiesConst();
    const int iCurrentValue = cityProperties->getValueByProperty(eProperty);

    int iOperationalLow = kProperty.getOperationalRangeMin();
    int iOperationalHigh = kProperty.getOperationalRangeMax();
    // ''' + marker('P3') + ''' (NOTES_REBUILT20.md): a property with an era target level (PROPERTY_EDUCATION, operational range
    // +-2,000,000) is normalised over a window of 8 x the target of the owner's era (at least 2,000) centred on the
    // target, clipped to the operational range - over the whole range every education source was worth 1.
    {
        const int iHzEra = (int)GET_PLAYER(getOwner()).getCurrentEra();
        const int iHzTarget = kProperty.isTargetLevelbyEraType(iHzEra) ? kProperty.getTargetLevelbyEraType(iHzEra) : kProperty.getTargetLevel();
        if (iHzTarget > 0)
        {
            const int iHzWindow = std::max(2000, 8 * iHzTarget);
            if (iHzWindow < iOperationalHigh - iOperationalLow)
            {
                iOperationalLow = std::max(iOperationalLow, iHzTarget - iHzWindow / 2);
                iOperationalHigh = std::min(iOperationalHigh, iOperationalLow + iHzWindow);
            }
        }
    }
    const int iOperationalRange = (iOperationalHigh - iOperationalLow);
    if (iOperationalRange == 0) return 0;'''),
    ]),
    ('P4', 'maintenance modifiers are valued as the gold they save', [
        dict(file='CvCityAI.cpp', what='cache: saved maintenance', func=CALC, mode='after',
             anchor=['valuesCache->Accumulate(BUILDINGFOCUSINDEX_GOLDANDMAINTENANCE, iTempValue);', '}'],
             text='''            // ''' + marker('P4') + ''' (NOTES_REBUILT20.md): maintenance modifiers were worth nothing (the MAINTENANCE
            // bucket was never filled).  Value = the gold x 100 saved per turn, at the scale of the upkeep cost above;
            // the city modifier of a building with its own upkeep is already in that cost.
            {
                const int iHzLocalMod = (kBuilding.getCommerceChange(COMMERCE_GOLD) < 0 && GC.getTREAT_NEGATIVE_GOLD_AS_MAINTENANCE()) ? 0 : kBuilding.getMaintenanceModifier();
                const int iHzGlobalMod = kBuilding.getGlobalMaintenanceModifier();
                const int iHzAreaMod = kBuilding.getAreaMaintenanceModifier();
                const int iHzConnectedMod = kBuilding.getConnectedCityMaintenanceModifier();
                const int iHzDistanceMod = kBuilding.getDistanceMaintenanceModifier();
                const int iHzCoastalMod = kBuilding.getCoastalDistanceMaintenanceModifier();
                const int iHzNumCitiesMod = kBuilding.getNumCitiesMaintenanceModifier();
                int iHzSaved = 0;

                if (iHzLocalMod != 0 && !isDisorder() && !isWeLoveTheKingDay())
                {
                    const int iHzBase = calculateBaseMaintenanceTimes100();
                    const int iHzMod = getEffectiveMaintenanceModifier();
                    iHzSaved += getModifiedIntValue(iHzBase, iHzMod) - getModifiedIntValue(iHzBase, iHzMod + iHzLocalMod);
                }
                if (iHzGlobalMod != 0 || iHzAreaMod != 0 || iHzConnectedMod != 0 || iHzDistanceMod != 0 || iHzCoastalMod != 0 || iHzNumCitiesMod != 0)
                {
                    foreach_(const CvCity * pHzCity, kOwner.cities())
                    {
                        if (pHzCity->isDisorder() || pHzCity->isWeLoveTheKingDay() || pHzCity->getPopulation() <= 0)
                        {
                            continue;
                        }
                        int iHzExtraMod = iHzGlobalMod;
                        if (pHzCity->area() == pArea)
                        {
                            iHzExtraMod += iHzAreaMod;
                        }
                        if (pHzCity->isConnectedToCapital() && !pHzCity->isCapital())
                        {
                            iHzExtraMod += iHzConnectedMod;
                        }
                        const int iHzMod = pHzCity->getEffectiveMaintenanceModifier();
                        const int iHzBase = pHzCity->calculateBaseMaintenanceTimes100();
                        int iHzNewBase = iHzBase;
                        if (iHzDistanceMod != 0 || iHzCoastalMod != 0)
                        {
                            iHzNewBase += pHzCity->calculateDistanceMaintenanceTimes100(iHzDistanceMod, iHzCoastalMod) - pHzCity->calculateDistanceMaintenanceTimes100();
                        }
                        if (iHzNumCitiesMod != 0)
                        {
                            iHzNewBase += pHzCity->calculateNumCitiesMaintenanceTimes100(iHzNumCitiesMod) - pHzCity->calculateNumCitiesMaintenanceTimes100();
                        }
                        iHzSaved += getModifiedIntValue(iHzBase, iHzMod) - getModifiedIntValue(iHzNewBase, iHzMod + iHzExtraMod);
                    }
                }
                if (iHzSaved != 0)
                {
                    int iHzValue = iHzSaved * iGoldValueAssessmentModifier / 500;
                    if (bFinancialTrouble)
                    {
                        iHzValue *= 2;
                    }
                    valuesCache->Accumulate(BUILDINGFOCUSINDEX_GOLDANDMAINTENANCE, iHzValue);
                }
            }'''),
    ]),
    ('W1', 'national wonders get +10 in the WONDEROK bucket (top production cities)', [
        dict(file='CvCityAI.cpp', what='cache: WONDEROK bucket for national wonders', func=CALC, mode='after',
             anchor=['if (isWorldWonder(eBuilding) && aiYieldRank[YIELD_PRODUCTION] <= 3)', '{',
                     'valuesCache->Accumulate(BUILDINGFOCUSINDEX_WORLDWONDER, 10);', '}'],
             text='''            // ''' + marker('W1') + ''' (NOTES_REBUILT20.md): a national wonder (limited, not a world wonder: capstones,
            // destiny stations, regional institutions) had no focus value of its own, so it scored 0 wherever the
            // economy buckets of its effects were empty.  It now gets the world wonder's +10 in the WONDEROK index, so
            // the calls that carry WONDEROK (economy | WONDEROK 2683, culture | WONDEROK 2476 / 2491) consider it in
            // the top production cities.  (rc1 put it into WORLDWONDER, which made every wonder roll a national wonder.)
            else if (bIsLimitedWonder && aiYieldRank[YIELD_PRODUCTION] <= 3)
            {
                valuesCache->Accumulate(BUILDINGFOCUSINDEX_WONDEROK, 10);
            }'''),
    ]),
    ('P6', 'GlobalYieldModifiers / AreaYieldModifiers summed over the owner\'s cities', [
        dict(file='CvCityAI.cpp', what='AI_getBuildingYieldValue city loop', func='int CvCityAI::AI_getBuildingYieldValue', mode='replace',
             anchor=['foreach_(const CvCity * pLoopCity, GET_PLAYER((PlayerTypes)iI).cities())'],
             text='''                // ''' + marker('P6') + ''': was GET_PLAYER((PlayerTypes)iI) with iI the yield index
                foreach_(const CvCity * pLoopCity, kOwner.cities())'''),
    ]),
    ('P7', 'production modifiers: 100 / (100 + mod) was integer division', [
        dict(file='CvCityAI.cpp', what='cached BuildingProductionModifiers', func=CALC, mode='replace',
             anchor=['const int iNewCost = (iOriginalCost * (100 / (100 + iModifier)));', 'iValue += (iOriginalCost - iNewCost) / 10;'],
             text='''                        const int iNewCost = iOriginalCost * 100 / (100 + iModifier); // ''' + marker('P7') + ''': was iOriginalCost * (100 / (100 + iModifier))
                        iValue += (iOriginalCost - iNewCost) / 10;'''),
        dict(file='CvCityAI.cpp', what='cached GlobalBuildingProductionModifiers', func=CALC, mode='replace',
             anchor=['const int iNewCost = (iOriginalCost * (100 / (100 + iModifier)));', 'iValue += ((iOriginalCost - iNewCost) * iCount) / 10;'],
             text='''                        const int iNewCost = iOriginalCost * 100 / (100 + iModifier); // ''' + marker('P7') + ''': was iOriginalCost * (100 / (100 + iModifier))
                        iValue += ((iOriginalCost - iNewCost) * iCount) / 10;'''),
        dict(file='CvCityAI.cpp', what='uncached BuildingProductionModifiers', func=UNCACHED, mode='replace',
             anchor=['const int iNewCost = (iOriginalCost * (100 / (100 + iModifier)));', 'iValue += (iOriginalCost - iNewCost) / 10;'],
             text='''                        const int iNewCost = iOriginalCost * 100 / (100 + iModifier); // ''' + marker('P7') + ''': was iOriginalCost * (100 / (100 + iModifier))
                        iValue += (iOriginalCost - iNewCost) / 10;'''),
        dict(file='CvCityAI.cpp', what='uncached GlobalBuildingProductionModifiers', func=UNCACHED, mode='replace',
             anchor=['const int iNewCost = (iOriginalCost * (100 / (100 + iModifier)));', 'iValue += ((iOriginalCost - iNewCost) * iCount) / 10;'],
             text='''                        const int iNewCost = iOriginalCost * 100 / (100 + iModifier); // ''' + marker('P7') + ''': was iOriginalCost * (100 / (100 + iModifier))
                        iValue += ((iOriginalCost - iNewCost) * iCount) / 10;'''),
    ]),
    ('Y1', 'a building\'s PowerYieldModifiers count in a powered city', [
        dict(file='CvCityAI.cpp', what='AI_buildingYieldValue power modifier', func='int CvCityAI::AI_buildingYieldValue(', mode='after',
             anchor=['if (!isPower() && (kBuilding.isPower() || kBuilding.getPowerBonus() != NO_BONUS && hasBonus((BonusTypes)kBuilding.getPowerBonus())))',
                     '{',
                     'iMod += getPowerYieldRateModifier(eYield);',
                     '}'],
             text='''        // ''' + marker('Y1') + ''' (as CvCity::getAdditionalYieldRateModifierByBuilding): the building's own powered bonus
        if (isPower())
        {
            iMod += kBuilding.getPowerYieldModifier(eYield);
        }'''),
    ]),
    ('Y2', 'BonusYieldChanges: food and production are valued too', [
        dict(file='CvCityAI.cpp', what='AI_buildingYieldValue bonus yield change', func='int CvCityAI::AI_buildingYieldValue(', mode='after',
             anchor=['if (kBuilding.getVicinityBonusYieldChanges(iI, eYield) != 0 && (hasVicinityBonus((BonusTypes)iI) || hasRawVicinityBonus((BonusTypes)iI)))',
                     '{',
                     'iValue += kBuilding.getVicinityBonusYieldChanges(iI, eYield) * 8;',
                     '}'],
             text='''                // ''' + marker('Y2') + ''': flat yield of a resource the city has, x8 as any flat yield; commerce is
                // already counted in getBuildingCommerceValue
                if (eYield != YIELD_COMMERCE)
                {
                    iValue += kBuilding.getBonusYieldChanges(iI, eYield) * 8;
                }'''),
    ]),
    ('Y3', 'LocalSpecialistYieldChanges / LocalSpecialistCommerceChanges are valued', [
        dict(file='CvCityAI.cpp', what='AI_getBuildingYieldValue local specialists', func='int CvCityAI::AI_getBuildingYieldValue', mode='replace',
             anchor=['iYieldValue += kBuilding.getSpecialistYieldChange(iJ, iI) * iTotalPopulation / 5;'],
             text='''            iYieldValue += kBuilding.getSpecialistYieldChange(iJ, iI) * iTotalPopulation / 5;
            // ''' + marker('Y3') + ''': extra yield per specialist of that type in this city, x4 per specialist it has
            iYieldValue += kBuilding.getLocalSpecialistYieldChange(iJ, iI) * (getSpecialistCount((SpecialistTypes)iJ) + getFreeSpecialistCount((SpecialistTypes)iJ)) * 4;'''),
        dict(file='CvCityAI.cpp', what='AI_getBuildingCommerceValue local specialists', func='int CvCityAI::AI_getBuildingCommerceValue', mode='replace',
             anchor=['directCommerceValue += kBuilding.getSpecialistCommerceChange(iJ, iI) * iTotalPopulation / 6;'],
             text='''            directCommerceValue += kBuilding.getSpecialistCommerceChange(iJ, iI) * iTotalPopulation / 6;
            // ''' + marker('Y3') + ''': extra commerce per specialist of that type in this city, x4 per specialist it has
            directCommerceValue += kBuilding.getLocalSpecialistCommerceChange(iJ, iI) * (getSpecialistCount((SpecialistTypes)iJ) + getFreeSpecialistCount((SpecialistTypes)iJ)) * 4;'''),
    ]),
]

# Built and benched on 2026-12-13 (NOTES_REBUILT20.md, section Bench) and REJECTED: each cost the computer players
# about 40-50 % of their production in the uptake runs (P1: the first, two-turn call then picked commerce and
# happiness buildings over the production buildings the AI's economy grows on; W2: the roll started wonders in the
# best cities again and again).  Kept here, not applied: apply_items(REJECTED + ITEMS, ...) would rebuild rc3e / rc2.
REJECTED = [
    ('P1', 'the first building call also sees economy value (computer players)', [
        dict(file='CvCityAI.cpp', what='AI_chooseProduction really easy call', func=CHOOSE, mode='replace',
             anchor=['if (AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2))'],
             text='''    // ''' + marker('P1') + ''' (HorizonsDev\\engine\\NOTES_REBUILT20.md): for a computer player this call - the one that
    // decides nearly every build - also counts the economy buckets, still only
    // for buildings of at most 2 turns; a human's governor keeps the production-only call.  (rc2: limited wonders stay
    // out of this call - rc1 let them in with WONDEROK and the AIs spent their production on national wonders.)
    if (AI_chooseBuilding(isHuman() ? BUILDINGFOCUS_PRODUCTION : (BUILDINGFOCUS_PRODUCTION | iEconomyFlags), 2))'''),
    ]),
    ('W2', 'a wonder roll for computer players before the first building call', [
        dict(file='CvCityAI.cpp', what='AI_chooseProduction wonder roll', func=CHOOSE, mode='before',
             anchor=['//	Really easy production trumps everything'],
             text='''    // ''' + marker('W2') + ''' (NOTES_REBUILT20.md): the wonder calls further down are reached only when every call
    // before them fails, which the round-14 bench never saw; the rules of "opportunistic wonder build 3" below.
    if (!isHuman() && iDangerValue < 3 && (!bLandWar || iWarSuccessRatio > -25)
    && iProductionRank <= (player.getNumCities() > 8 ? 3 : 2) && getPopulation() > 3)
    {
        int iHzWonderRand = 8 + GC.getGame().getSorenRandNum(player.getWonderConstructRand(), "Horizons r20 wonder rand");
        iHzWonderRand = iHzWonderRand * (iNumCitiesInArea >= 3 ? 30 : 25) / 100;
        if (bAggressiveAI)
        {
            iHzWonderRand = iHzWonderRand * 2 / 3;
        }
        int iHzWonderRoll = GC.getGame().getSorenRandNum(100, "Horizons r20 wonder roll");
        if (iProductionRank == 1)
        {
            iHzWonderRoll /= 2;
        }
        if (iHzWonderRoll < iHzWonderRand)
        {
            int iHzWonderMaxTurns = 20 + (iHzWonderRand - iHzWonderRoll) * 2;
            if (bLandWar)
            {
                iHzWonderMaxTurns /= 2;
            }
            if (AI_chooseBuilding(BUILDINGFOCUS_WORLDWONDER, iHzWonderMaxTurns))
            {
                if (gCityLogLevel >= 2) logBBAI("      City %S uses Horizons r20 wonder roll", getName().GetCString());
                return;
            }
        }
    }
'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches20.py'))
