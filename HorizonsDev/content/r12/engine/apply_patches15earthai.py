# -*- coding: ascii -*-
"""Engine rebuilt15, part 3: the AI side of the map works (round 12 "Worldwright", 2026-12-01).

From content\\r12\\research\\ENGINE_MAP_EARTHAI.md ("What I would build" B1-B3) with DECISIONS_R12 section 8 ("the AI
digs channels, empolders and floods reservoirs through the valuation hook with its vetoes; it never builds canals and
never levels hills"; "the new works are OFF by default for the player's automated workers" - the Python half of that is
the content's, see ENGINE_BUILD_R15.md).

REQUIRES apply_patches15earth.py items E1, E4 and E5 (the build tags PlotTypeChange / iRiverChannel and
CvPlot::hzFindChannelEdge); --check says so when they are missing.  The deferred land / water flip of EARTHAI B2 is in
the earth script (E4): without it the earth script alone would delete a sea worker inside its own build call.

  A1  (B1) map-work valuation hook in CvCityAI::AI_findBestImprovementForPlot: a map work (TerrainChange, FeatureChange,
      PlotTypeChange or iRiverChannel build) is no longer valued as its placeholder improvement; it is valued by a
      forecast of its result (target terrain / feature yields, river and irrigation gains of this city's plots, a city
      term for river / fresh water / coast), behind vetoes (landmark features, resources, foreign border within 2,
      the last water beside a city, improvements the target would invalidate, the AI never changes hills) and the
      potential rule (a terrain or feature work only if the target's base-yield sum is higher: no AI terraform cycle),
      divided by the build time (1 + time / 500), and must beat a quarter of the plot's present value.  For a human
      owner (automated workers) only the NEW works (PlotTypeChange, iRiverChannel) take this path; the live terraform
      and planting builds keep today's valuation for the human.  Canal improvements (bCanMoveSeaUnits) are never chosen
      by the city AI nor by AI_fortTerritory.  BuildsAnyImprovement also keeps a half-done map work; AI_betterPlotBuild
      neither replaces a map work nor offers one as a feature remover; map works do not raise a city's workers needed.
  A2  (B2) AI_improveLocalPlot for SEA workers reads the plot's WORKING city (it read getPlotCity(), so the routine never
      found a plot): AI work boats can carry out the city's best build of a water plot (also the polder of A1).
  A3  (B3, C++ part) under "leave old improvements" (PLAYEROPTION_SAFE_AUTOMATION) an automated group never runs a
      PlotTypeChange build on a plot with an improvement (whatever its pillage link).
  A4  (rc3) the map works actually win: scored on the improvement loop's footing, a 1-food minimum gain, a milder
      build-time discount, the AI's purpose rules (channel / reservoir / polder) and the HZ_MAPWORK_AI_LOG debug log
  A5  (rc4, decision 23.2) the works slot: a map work the city AI chose is a project of the city - before the ordinary
      ranking of CvUnitAI::AI_bestCityBuild (land workers) and of the sea call of AI_improveLocalPlot (work boats) a
      worker is sent to it if no other group works on a map work of that city, the city keeps another worker (or the
      ordinary ranking has nothing for this unit) and the plot is reachable and safe; one work per city, one group on it
  A6  (rc5, decision 24.1) outside the valuation hook (A1 / A4) and the works slot (A5) no worker-AI routine takes a map
      work (hzIsMapWork) or a canal (improvement with bCanMoveSeaUnits): the round-10 build lists of AI_irrigateTerritory /
      AI_improveBonus, AI_betterPlotBuild, CvWorkerService::ImproveBonus, AI_fortTerritory / AI_findBestFort (both
      unused), and a canal forced into a city's best-build cache is not joined by the cached-build rankings

    python apply_patches15earthai.py --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]
"""
import io, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r15patch import apply_items, marker

M = dict((k, marker(k)) for k in ('A1', 'A2', 'A3', 'A4', 'A5', 'A6'))
TOP = 'see HorizonsDev\\content\\r12\\engine\\apply_patches15earthai.py'
ITEMS = []

A1_CPP = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['A1'] + ''' (EARTHAI B1): map works valued by their result - ''' + TOP + '''
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    bool hzCityAIRiverOnSides(const CvPlot& kPlot)
    {
        if (kPlot.isNOfRiver() || kPlot.isWOfRiver())
        {
            return true;
        }
        const CvPlot* pNorth = GC.getMap().plot(kPlot.getX(), kPlot.getY() + 1);
        const CvPlot* pWest = GC.getMap().plot(kPlot.getX() - 1, kPlot.getY());
        return pNorth != NULL && pNorth->isNOfRiver() || pWest != NULL && pWest->isWOfRiver();
    }

    // natural wonders (round 6: "_PLATY_" in the Type) are never changed by the AI
    bool hzIsLandmarkFeature(FeatureTypes eFeature)
    {
        static std::vector<char> s_aLandmark;
        if ((int)s_aLandmark.size() != GC.getNumFeatureInfos())
        {
            s_aLandmark.assign(GC.getNumFeatureInfos(), 0);
            for (int iI = 0; iI < GC.getNumFeatureInfos(); iI++)
            {
                const char* szType = GC.getFeatureInfo((FeatureTypes)iI).getType();
                s_aLandmark[iI] = (szType != NULL && strstr(szType, "_PLATY_") != NULL) ? 1 : 0;
            }
        }
        return eFeature >= 0 && eFeature < (int)s_aLandmark.size() && s_aLandmark[eFeature] != 0;
    }

    // the potential: base-yield sums (no XML needed); an AI terrain / feature work must raise it, so no AI cycle exists
    int hzPhiTerrain(TerrainTypes eTerrain)
    {
        int iSum = 0;
        for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
        {
            iSum += GC.getTerrainInfo(eTerrain).getYield((YieldTypes)iY);
        }
        return iSum;
    }

    int hzPhiFeature(FeatureTypes eFeature)
    {
        if (eFeature == NO_FEATURE)
        {
            return 0;
        }
        int iSum = 0;
        for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
        {
            iSum += GC.getFeatureInfo(eFeature).getYieldChange(iY);
        }
        return iSum;
    }
}

// value (city plot value units) of eBuild's result on pPlot for this city; 0 = vetoed or no gain
int CvCityAI::hzMapWorkValue(const CvPlot* pPlot, BuildTypes eBuild, OutputRatios& ratios, const short* aiYieldsNow) const
{
    PROFILE_FUNC();
    const CvBuildInfo& kBuild = GC.getBuildInfo(eBuild);
    const bool bAI = !GET_PLAYER(getOwner()).isHumanPlayer(true); // decision 18.6: a human seat under AI autoplay is not an AI
    const TeamTypes eTeam = getTeam();
    const PlotTypes ePlotTo = kBuild.getPlotTypeChange();
    const TerrainTypes eTerrainTo = (TerrainTypes)kBuild.getTerrainChange();
    const FeatureTypes eFeatureTo = (FeatureTypes)kBuild.getFeatureChange();
    const FeatureTypes eFeatureNow = pPlot->getFeatureType();
    const ImprovementTypes eImprovementNow = pPlot->getImprovementType();

    if (eFeatureNow != NO_FEATURE && hzIsLandmarkFeature(eFeatureNow))
    {
        return 0;
    }
    short aiNow[NUM_YIELD_TYPES];
    short aiAfter[NUM_YIELD_TYPES];
    for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
    {
        aiNow[iY] = aiYieldsNow[iY];
        aiAfter[iY] = aiYieldsNow[iY];
    }
    short aiTwoFood[NUM_YIELD_TYPES] = {};
    aiTwoFood[YIELD_FOOD] = 2;
    const int iCityTerm = CvValueService::CalculateCityPlotValue(ratios, aiTwoFood, false, false); // river / fresh water / coast for the city
    int iExtra = 0;

    if (ePlotTo != NO_PLOT)
    {
        // ---- plot-type works: reclaim (water -> land), reservoir (land -> fresh lake); the AI never changes hills
        if (pPlot->getBonusType() != NO_BONUS)
        {
            return 0;
        }
        if (!pPlot->isWater() && ePlotTo != PLOT_OCEAN)
        {
            if (bAI)
            {
                return 0;
            }
        }
        if (bAI)
        {
            foreach_(const CvPlot* plotX, pPlot->rect(2, 2))
            {
                if (plotX->isOwned() && plotX->getTeam() != eTeam)
                {
                    return 0;   // never within 2 plots of a foreign border
                }
            }
        }
        if (pPlot->isWater())
        {
            // reclaim: never the last water beside one of our cities
            foreach_(const CvPlot* plotX, pPlot->adjacent())
            {
                const CvCity* pCity = plotX->getPlotCity();
                if (pCity != NULL && pCity->getOwner() == getOwner())
                {
                    bool bOtherWater = false;
                    foreach_(const CvPlot* plotY, plotX->adjacent())
                    {
                        if (plotY != pPlot && plotY->isWater())
                        {
                            bOtherWater = true;
                            break;
                        }
                    }
                    if (!bOtherWater)
                    {
                        return 0;
                    }
                }
            }
            // after: the land terrain plus the best land improvement the team can build on it
            const TerrainTypes eLand = eTerrainTo != NO_TERRAIN ? eTerrainTo : (TerrainTypes)GC.getDefineINT("LAND_TERRAIN");
            if (eLand == NO_TERRAIN)
            {
                return 0;
            }
            short aiLand[NUM_YIELD_TYPES];
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                aiLand[iY] = (short)GC.getTerrainInfo(eLand).getYield((YieldTypes)iY);
                aiAfter[iY] = aiLand[iY];
            }
            int iBest = CvValueService::CalculateCityPlotValue(ratios, aiLand, false, false);
            for (int iI = 0; iI < GC.getNumImprovementInfos(); iI++)
            {
                const CvImprovementInfo& kImp = GC.getImprovementInfo((ImprovementTypes)iI);
                if (kImp.isWaterImprovement() || kImp.isCanMoveSeaUnits() || kImp.isMilitaryStructure() || !kImp.getTerrainMakesValid(eLand)
                || !pPlot->canBuildImprovement((ImprovementTypes)iI, eTeam))
                {
                    continue;
                }
                short aiWith[NUM_YIELD_TYPES];
                for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                {
                    aiWith[iY] = (short)(aiLand[iY] + kImp.getYieldChange(iY));
                }
                const int iWith = CvValueService::CalculateCityPlotValue(ratios, aiWith, false, false);
                if (iWith > iBest)
                {
                    iBest = iWith;
                    for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                    {
                        aiAfter[iY] = aiWith[iY];
                    }
                }
            }
        }
        else
        {
            // reservoir: the plot becomes the lake terrain (all on it is erased); fresh water reaches the neighbours
            if (eTerrainTo == NO_TERRAIN)
            {
                return 0;
            }
            if (bAI && (eImprovementNow != NO_IMPROVEMENT || pPlot->hasComplementaryImprovement()) && pPlot->isBeingWorked())
            {
                return 0;   // keep worked, improved land
            }
            if (bAI && hzCityAIRiverOnSides(*pPlot))
            {
                return 0;   // never on top of river works
            }
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                aiAfter[iY] = (short)GC.getTerrainInfo(eTerrainTo).getYield((YieldTypes)iY);
            }
            foreach_(const CvPlot* plotX, pPlot->adjacent())
            {
                if (plotX->isWater() || plotX->isFreshWater())
                {
                    continue;
                }
                if (plotX->getOwner() == getOwner() && plotX->getWorkingCity() == this && !plotX->isIrrigated()
                && plotX->getImprovementType() != NO_IMPROVEMENT)
                {
                    short aiIrr[NUM_YIELD_TYPES];
                    for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                    {
                        aiIrr[iY] = (short)GC.getImprovementInfo(plotX->getImprovementType()).getIrrigatedYieldChange(iY);
                    }
                    iExtra += CvValueService::CalculateCityPlotValue(ratios, aiIrr, false, false);
                }
                if (plotX->getPlotCity() == this)
                {
                    if (!hasFreshWater())
                    {
                        iExtra += iCityTerm;
                    }
                    bool bCoast = false;
                    foreach_(const CvPlot* plotY, plotX->adjacent())
                    {
                        if (plotY->isWater())
                        {
                            bCoast = true;
                            break;
                        }
                    }
                    if (!bCoast)
                    {
                        iExtra += iCityTerm;
                    }
                }
            }
        }
    }
    else if (kBuild.getRiverChannel() > 0)
    {
        // ---- river channel: the same edge the completion will dig
        CardinalDirectionTypes eSide, eFlow;
        if (!pPlot->hzFindChannelEdge(eSide, eFlow))
        {
            return 0;
        }
        const int iX = pPlot->getX();
        const int iY0 = pPlot->getY();
        const CvPlot* pOther = NULL;
        int aiCornerX[2], aiCornerY[2];
        switch (eSide)
        {
            case CARDINALDIRECTION_NORTH: pOther = GC.getMap().plot(iX, iY0 + 1); aiCornerX[0] = iX - 1; aiCornerY[0] = iY0 + 1; aiCornerX[1] = iX; aiCornerY[1] = iY0 + 1; break;
            case CARDINALDIRECTION_EAST: pOther = GC.getMap().plot(iX + 1, iY0); aiCornerX[0] = iX; aiCornerY[0] = iY0; aiCornerX[1] = iX; aiCornerY[1] = iY0 + 1; break;
            case CARDINALDIRECTION_SOUTH: pOther = GC.getMap().plot(iX, iY0 - 1); aiCornerX[0] = iX - 1; aiCornerY[0] = iY0; aiCornerX[1] = iX; aiCornerY[1] = iY0; break;
            default: pOther = GC.getMap().plot(iX - 1, iY0); aiCornerX[0] = iX - 1; aiCornerY[0] = iY0; aiCornerX[1] = iX - 1; aiCornerY[1] = iY0 + 1; break;
        }
        if (pOther == NULL)
        {
            return 0;
        }
        // the plots touching either end corner become river plots (corner (x, y) = south-east corner of plot (x, y))
        std::vector<const CvPlot*> aRiverPlots;
        for (int iC = 0; iC < 2; iC++)
        {
            const CvPlot* aCorner[4] = {
                GC.getMap().plot(aiCornerX[iC], aiCornerY[iC]), GC.getMap().plot(aiCornerX[iC] + 1, aiCornerY[iC]),
                GC.getMap().plot(aiCornerX[iC], aiCornerY[iC] - 1), GC.getMap().plot(aiCornerX[iC] + 1, aiCornerY[iC] - 1) };
            for (int iK = 0; iK < 4; iK++)
            {
                if (aCorner[iK] != NULL && !aCorner[iK]->isWater() && std::find(aRiverPlots.begin(), aRiverPlots.end(), aCorner[iK]) == aRiverPlots.end())
                {
                    aRiverPlots.push_back(aCorner[iK]);
                }
            }
        }
        foreach_(const CvPlot* plotX, aRiverPlots)
        {
            const bool bNewRiver = !plotX->isRiver();
            const bool bNewSide = (plotX == pPlot || plotX == pOther) && !plotX->isRiverSide();
            short aiGain[NUM_YIELD_TYPES];
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                int iGain = 0;
                if (bNewRiver)
                {
                    iGain += GC.getYieldInfo((YieldTypes)iY).getRiverChange();
                    if (plotX->getFeatureType() != NO_FEATURE)
                    {
                        iGain += GC.getFeatureInfo(plotX->getFeatureType()).getRiverYieldChange(iY);
                    }
                }
                if (bNewSide && plotX->getImprovementType() != NO_IMPROVEMENT)
                {
                    iGain += GC.getImprovementInfo(plotX->getImprovementType()).getRiverSideYieldChange(iY);
                }
                aiGain[iY] = (short)iGain;
            }
            if (plotX == pPlot)
            {
                for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                {
                    aiAfter[iY] = (short)(aiAfter[iY] + aiGain[iY]);
                }
            }
            else if (plotX->getOwner() == getOwner() && plotX->getWorkingCity() == this)
            {
                iExtra += CvValueService::CalculateCityPlotValue(ratios, aiGain, false, false);
            }
            if (plotX->getPlotCity() == this)
            {
                if (bNewRiver)
                {
                    iExtra += iCityTerm;   // river buildings
                }
                if (!hasFreshWater())
                {
                    iExtra += iCityTerm;   // fresh-water health
                }
            }
        }
        // irrigation reaches the improved plots of this city around the edge that have no fresh water yet
        const CvPlot* aEdge[2] = { pPlot, pOther };
        std::vector<const CvPlot*> aSeen;
        for (int iE = 0; iE < 2; iE++)
        {
            foreach_(const CvPlot* plotX, aEdge[iE]->rect(1, 1))
            {
                if (std::find(aSeen.begin(), aSeen.end(), plotX) != aSeen.end())
                {
                    continue;
                }
                aSeen.push_back(plotX);
                if (plotX->isWater() || plotX->isFreshWater() || plotX->isIrrigated() || plotX->getImprovementType() == NO_IMPROVEMENT
                || plotX->getOwner() != getOwner() || plotX->getWorkingCity() != this)
                {
                    continue;
                }
                short aiIrr[NUM_YIELD_TYPES];
                for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                {
                    aiIrr[iY] = (short)GC.getImprovementInfo(plotX->getImprovementType()).getIrrigatedYieldChange(iY);
                }
                if (plotX == pPlot)
                {
                    for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
                    {
                        aiAfter[iY] = (short)(aiAfter[iY] + aiIrr[iY]);
                    }
                }
                else
                {
                    iExtra += CvValueService::CalculateCityPlotValue(ratios, aiIrr, false, false);
                }
            }
        }
    }
    else
    {
        // ---- the live terrain / feature works: the potential rule and the vetoes, yields of the target
        if (eTerrainTo != NO_TERRAIN)
        {
            const TerrainTypes eTerrainNow = pPlot->getTerrainType();
            if (pPlot->getBonusType() != NO_BONUS || hzPhiTerrain(eTerrainTo) <= hzPhiTerrain(eTerrainNow))
            {
                return 0;
            }
            if (eImprovementNow != NO_IMPROVEMENT && !GC.getImprovementInfo(eImprovementNow).getTerrainMakesValid(eTerrainTo))
            {
                return 0;   // the improvement would stand on a terrain it is not valid on
            }
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                aiAfter[iY] = (short)(aiAfter[iY] + GC.getTerrainInfo(eTerrainTo).getYield((YieldTypes)iY) - GC.getTerrainInfo(eTerrainNow).getYield((YieldTypes)iY));
            }
        }
        if (eFeatureTo != NO_FEATURE)
        {
            if (hzPhiFeature(eFeatureTo) <= hzPhiFeature(eFeatureNow))
            {
                return 0;
            }
            if (eImprovementNow != NO_IMPROVEMENT && GC.getFeatureInfo(eFeatureTo).isNoImprovement() && !GC.getImprovementInfo(eImprovementNow).getFeatureMakesValid(eFeatureTo))
            {
                return 0;
            }
        }
        if (eFeatureNow != NO_FEATURE && (eFeatureTo != NO_FEATURE || kBuild.isFeatureRemove(eFeatureNow)))
        {
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                aiAfter[iY] = (short)(aiAfter[iY] - GC.getFeatureInfo(eFeatureNow).getYieldChange(iY) - (pPlot->isRiver() ? GC.getFeatureInfo(eFeatureNow).getRiverYieldChange(iY) : 0));
            }
        }
        if (eFeatureTo != NO_FEATURE)
        {
            for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
            {
                aiAfter[iY] = (short)(aiAfter[iY] + GC.getFeatureInfo(eFeatureTo).getYieldChange(iY) + (pPlot->isRiver() ? GC.getFeatureInfo(eFeatureTo).getRiverYieldChange(iY) : 0));
            }
        }
    }
    for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)
    {
        aiAfter[iY] = std::max<short>(0, aiAfter[iY]);
    }
    return CvValueService::CalculateCityPlotValue(ratios, aiAfter, false, false) - CvValueService::CalculateCityPlotValue(ratios, aiNow, false, false) + iExtra;
}

// the second candidate pass of AI_findBestImprovementForPlot: every map work legal on the plot competes with the winner
void CvCityAI::hzConsiderMapWorks(const CvPlot* pPlot, plotInfo* pInfo, OutputRatios& ratios) const
{
    PROFILE_FUNC();
    if (pPlot->isCity())
    {
        return;
    }
    const CvPlayerAI& kPlayer = GET_PLAYER(getOwner());
    // decision 18.6: a human seat counts as human also under AI autoplay; while autoplay runs (no human at the seat) no map work at all is planned on its land
    const bool bHuman = kPlayer.isHumanPlayer(true);
    if (bHuman && !kPlayer.isHuman())
    {
        return;
    }
    const int iValueNow = CvValueService::CalculateCityPlotValue(ratios, pInfo->yields, false, false);
    for (int iBuild = 0; iBuild < GC.getNumBuildInfos(); iBuild++)
    {
        const BuildTypes eBuild = (BuildTypes)iBuild;
        const CvBuildInfo& kBuild = GC.getBuildInfo(eBuild);
        if (bHuman ? !kBuild.hzIsNewMapWork() : !kBuild.hzIsMapWork())
        {
            continue;
        }
        if (!kPlayer.canHaveBuilder(eBuild) || !kPlayer.canBuild(pPlot, eBuild))
        {
            continue;
        }
        int iValue = hzMapWorkValue(pPlot, eBuild, ratios, pInfo->yields);
        if (iValue <= std::max(1, iValueNow / 4))
        {
            continue;   // not worth a permanent change
        }
        iValue /= 1 + pPlot->getBuildTime(eBuild) / 500;
        if (iValue > pInfo->newValue)
        {
            pInfo->newValue = iValue;
            pInfo->newBuild = eBuild;
            pInfo->newImprovement = NO_IMPROVEMENT;
        }
    }
}

'''

ITEMS.append(('A1', 'map-work valuation hook (EARTHAI B1)', [
    dict(file='CvInfos.h', what='map-work tests', mode='after', anchor=['void copyNonDefaults(const CvBuildInfo* pClassInfo);'],
         text='''    // ''' + M['A1'] + ''': a map work changes terrain / feature / plot type / river; "new" = the round-12 tags
    bool hzIsMapWork() const { return m_iTerrainChange != NO_TERRAIN || m_iFeatureChange != NO_FEATURE || m_eHzPlotTypeChange != NO_PLOT || m_iHzRiverChannel != 0; }
    bool hzIsNewMapWork() const { return m_eHzPlotTypeChange != NO_PLOT || m_iHzRiverChannel != 0; }'''),
    dict(file='CvCityAI.h', what='declarations', mode='after',
         anchor=['void AI_findBestImprovementForPlot(const CvPlot* pPlot, plotInfo* plotInfo, OutputRatios& ratios) const;'],
         text='''    // ''' + M['A1'] + ''': map works
    void hzConsiderMapWorks(const CvPlot* pPlot, plotInfo* pInfo, OutputRatios& ratios) const;
    int hzMapWorkValue(const CvPlot* pPlot, BuildTypes eBuild, OutputRatios& ratios, const short* aiYieldsNow) const;'''),
    dict(file='CvCityAI.cpp', what='functions', mode='before', anchor=['int CvCityAI::AI_getHappyFromHurry(HurryTypes eHurry) const'], text=A1_CPP),
    dict(file='CvCityAI.cpp', what='improvement loop: map works and canals out', mode='after',
         func='void CvCityAI::AI_findBestImprovementForPlot(const CvPlot* pPlot, plotInfo* plotInfo, OutputRatios& ratios) const',
         anchor=['// if we cannot build any of the valid builds for the improvement, skip to next improvement',
                 'if (eBestBuild == NO_BUILD) continue;'],
         text='''        // ''' + M['A1'] + ''': a map work is valued by its result (hzConsiderMapWorks), not as its placeholder; a canal never
        if (potentialImprovementInfo.isCanMoveSeaUnits() || (GET_PLAYER(getOwner()).isHumanPlayer(true) ? GC.getBuildInfo(eBestBuild).hzIsNewMapWork() : GC.getBuildInfo(eBestBuild).hzIsMapWork())) continue; // decision 18.6: isHumanPlayer(true)'''),
    dict(file='CvCityAI.cpp', what='the hook', mode='before',
         func='void CvCityAI::AI_findBestImprovementForPlot(const CvPlot* pPlot, plotInfo* plotInfo, OutputRatios& ratios) const',
         anchor=['if (plotInfo->newImprovement == plotInfo->currentImprovement'],
         text='''    // ''' + M['A1'] + ''': the map works compete with the winner (strictly better only); run before the "same improvement" reset,
    // which would otherwise drop a map-work winner on an unimproved plot (both improvements NO_IMPROVEMENT)
    const BuildTypes eHzImprovementBuild = plotInfo->newBuild;
    hzConsiderMapWorks(pPlot, plotInfo, ratios);
    if (plotInfo->newBuild != eHzImprovementBuild)
    {
        return;     // a map work won (its placeholder, if any, is never placed)
    }'''),
    dict(file='CvCityAI.cpp', what='BuildsAnyImprovement keeps a half-done map work', mode='replace',
         anchor=['const struct BuildsAnyImprovement',
                 '{',
                 'bool operator()(const BuildTypes buildType) const',
                 '{',
                 'if (buildType == NO_BUILD) return false;',
                 'return GC.getBuildInfo(buildType).getImprovement() != NO_IMPROVEMENT;'],
         text='''    const struct BuildsAnyImprovement
    {
        bool operator()(const BuildTypes buildType) const
        {
            if (buildType == NO_BUILD) return false;
            return GC.getBuildInfo(buildType).getImprovement() != NO_IMPROVEMENT || GC.getBuildInfo(buildType).hzIsMapWork(); // ''' + M['A1']),
    dict(file='CvCityAI.cpp', what='workers needed: map works do not count', mode='replace', func='void CvCityAI::AI_updateWorkersNeededHere()',
         anchor=['&& plotX->getArea() == getArea()', '&& AI_getBestBuild(iI) != NO_BUILD)'],
         text='''            && plotX->getArea() == getArea()
            && AI_getBestBuild(iI) != NO_BUILD && !GC.getBuildInfo(AI_getBestBuild(iI)).hzIsMapWork()) // ''' + M['A1'] + ''': optional work trains no workers'''),
    dict(file='CvUnitAI.cpp', what='AI_betterPlotBuild: keep a map work', mode='before', func='BuildTypes CvUnitAI::AI_betterPlotBuild(const CvPlot* pPlot, BuildTypes eBuild) const',
         anchor=['if (kOriginalBuildInfo.getRoute() != NO_ROUTE)'],
         text='''    if (kOriginalBuildInfo.hzIsMapWork()) // ''' + M['A1'] + ''': a map work clears its own feature; never swapped for a plain clearing
    {
        return eBuild;
    }
'''),
    dict(file='CvUnitAI.cpp', what='AI_betterPlotBuild: no map work as a remover', mode='after', func='BuildTypes CvUnitAI::AI_betterPlotBuild(const CvPlot* pPlot, BuildTypes eBuild) const',
         anchor=['const CvBuildInfo& kBuildInfo = GC.getBuildInfo(eBuild);', '', 'const RouteTypes eRoute = (RouteTypes)kBuildInfo.getRoute();'],
         text='''            if (kBuildInfo.hzIsMapWork()) // ''' + M['A1'] + ''': planting / terraforming is never a "feature clearing"
            {
                continue;
            }'''),
    dict(file='CvUnitAI.cpp', what='AI_fortTerritory: no canals', mode='replace',
         anchor=['if ((bCanal && kImprovement.isCanMoveSeaUnits() || kImprovement.isActsAsCity() && kImprovement.getDefenseModifier() > 0)'],
         text='                        if ((kImprovement.isActsAsCity() && kImprovement.getDefenseModifier() > 0 && !kImprovement.isCanMoveSeaUnits()) // ' + M['A1'] + ': the AI never builds canals (decision 8)'),
]))

ITEMS.append(('A2', 'sea workers read the working city (EARTHAI B2)', [
    dict(file='CvUnitAI.h', what='declaration', mode='replace', anchor=['bool AI_improveLocalPlot(int iRange, const CvCity* pIgnoreCity);'],
         text='    bool AI_improveLocalPlot(int iRange, const CvCity* pIgnoreCity, bool bHzWorkingCity = false); // ' + M['A2']),
    dict(file='CvUnitAI.cpp', what='head', mode='replace', anchor=['bool CvUnitAI::AI_improveLocalPlot(int iRange, const CvCity* pIgnoreCity)'],
         text='bool CvUnitAI::AI_improveLocalPlot(int iRange, const CvCity* pIgnoreCity, bool bHzWorkingCity) // ' + M['A2']),
    dict(file='CvUnitAI.cpp', what='working city', mode='replace', func='bool CvUnitAI::AI_improveLocalPlot(int iRange, const CvCity* pIgnoreCity, bool bHzWorkingCity)',
         anchor=['CvCity* pCity = pLoopPlot->getPlotCity();'],
         text='            CvCity* pCity = bHzWorkingCity ? pLoopPlot->getWorkingCity() : pLoopPlot->getPlotCity(); // ' + M['A2'] + ': the sea call reads the working city (getPlotCity never matched a work plot)'),
    dict(file='CvUnitAI.cpp', what='sea call', mode='replace', func='void CvUnitAI::AI_workerSeaMove()',
         anchor=['if (AI_improveLocalPlot(2, NULL))'],
         text='    if (AI_improveLocalPlot(2, NULL, true)) // ' + M['A2']),
]))

ITEMS.append(('A3', 'safe automation never reshapes improved plots (EARTHAI B3)', [
    dict(file='CvSelectionGroup.cpp', what='groupBuild', mode='before', func='bool CvSelectionGroup::groupBuild(BuildTypes eBuild)',
         anchor=['bool bContinue = false;'],
         text='''    // ''' + M['A3'] + ''': "leave old improvements" - an automated group never runs a plot-type change over an improvement
    if (AI_isControlled() && GET_PLAYER(getOwner()).isOption(PLAYEROPTION_SAFE_AUTOMATION) && kBuildInfo.getPlotTypeChange() != NO_PLOT
    && (pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getImprovementType() != GC.getIMPROVEMENT_CITY_RUINS() || pPlot->hasComplementaryImprovement()))
    {
        return false;
    }
'''),
]))


# ---------------------------------------------------------------------------------------------------------------------
# A4 (rc3, coordinator 2026-12-02 after Stage D: "the AI never chooses a map work") - why A1 never won, and the fix:
# 1. Wrong footing.  AI_findBestImprovementForPlot values an improvement on an UNIMPROVED plot with its FULL plot value
#    (currentPlotValue is 0 there, CvCityAI.cpp ~10205 / ~10331); A1 gave a map work only its GAIN (after - now), so on
#    every unimproved plot any farm / mine / sea mill beat it.  Now a map work is scored like a candidate improvement:
#    V(now) + gain - currentPlotValue (= V(after) + side gains on an unimproved plot, = the gain on an improved one).
# 2. Threshold.  "gain > a quarter of the plot's value" killed the small but real gains (a river: +1 commerce, an
#    irrigated farm: +1 food) on every developed plot.  Now: gain >= the value of 1 food.
# 3. Divisor.  "/ (1 + time / 500)" divided a 1,200-time channel by 3; now x 3 / (3 + time / 500) (channel x 0.55).
# 4. Purpose (the coordinator's rules for rc3): the AI digs a channel only where it irrigates an improved plot of the city
#    or brings the river to a riverless city; floods a reservoir only where the city gains fresh water it lacks (a first
#    coast now counts 4 food instead of 2: 431 of 503 coastal buildings, decision 6); empolders only where land is short
#    (fewer land than water plots in the city's radius) - besides A1's vetoes (last water beside a city, human land,
#    foreign border, never on hills).  Nothing loops (all three are one-way).
# 5. Debug: global define HZ_MAPWORK_AI_LOG > 0 writes one line per considered map work to Logs\HzMapWorkAI.log
#    (turn, player, city, plot, build, gain, score, the improvement it competes with and its value, CHOSEN / no).
# ---------------------------------------------------------------------------------------------------------------------
A4_FUNC = 'int CvCityAI::hzMapWorkValue(const CvPlot* pPlot, BuildTypes eBuild, OutputRatios& ratios, const short* aiYieldsNow) const'
A4_CONS = 'void CvCityAI::hzConsiderMapWorks(const CvPlot* pPlot, plotInfo* pInfo, OutputRatios& ratios) const'

ITEMS.append(('A4', 'the map-work AI chooses map works (rc3)', [
    dict(file='CvCityAI.cpp', what='purpose flag', mode='after', func=A4_FUNC, anchor=['int iExtra = 0;'],
         text='    bool bHzPurpose = false; // ' + M['A4'] + ': the reason the AI does a plot-type / channel work at all'),
    dict(file='CvCityAI.cpp', what='polder: land is short', mode='before', func=A4_FUNC,
         anchor=['// after: the land terrain plus the best land improvement the team can build on it'],
         text='''            // ''' + M['A4'] + ''': the AI reclaims only where land is short (fewer land than water plots in the radius)
            if (bAI)
            {
                int iHzLand = 0;
                int iHzWater = 0;
                for (int iI = 0; iI < getNumCityPlots(); iI++)
                {
                    const CvPlot* plotC = getCityIndexPlot(iI);
                    if (plotC != NULL)
                    {
                        if (plotC->isWater())
                        {
                            iHzWater++;
                        }
                        else
                        {
                            iHzLand++;
                        }
                    }
                }
                if (iHzWater <= iHzLand)
                {
                    return 0;
                }
                bHzPurpose = true;
            }'''),
    dict(file='CvCityAI.cpp', what='reservoir: fresh water is the purpose', mode='replace', func=A4_FUNC,
         anchor=['if (!hasFreshWater())', '{', 'iExtra += iCityTerm;', '}', 'bool bCoast = false;'],
         text='''                    if (!hasFreshWater())
                    {
                        iExtra += iCityTerm;
                        bHzPurpose = true; // ''' + M['A4'] + ''': the city gains fresh water it lacks
                    }
                    bool bCoast = false;'''),
    dict(file='CvCityAI.cpp', what='reservoir: a first coast is worth more', mode='replace', func=A4_FUNC,
         anchor=['if (!bCoast)', '{', 'iExtra += iCityTerm;', '}'],
         text='''                    if (!bCoast)
                    {
                        iExtra += 2 * iCityTerm; // ''' + M['A4'] + ''': a first coast opens most coastal buildings (decision 6)
                    }'''),
    dict(file='CvCityAI.cpp', what='channel: a riverless city reached', mode='replace', func=A4_FUNC,
         anchor=['iExtra += iCityTerm;   // river buildings'],
         text='''                    iExtra += iCityTerm;   // river buildings
                    bHzPurpose = true;     // ''' + M['A4'] + ''': the river reaches a riverless city'''),
    dict(file='CvCityAI.cpp', what='channel: an improved plot irrigated', mode='before', func=A4_FUNC,
         anchor=['if (plotX == pPlot)', '{', 'for (int iY = 0; iY < NUM_YIELD_TYPES; iY++)', '{',
                 'aiAfter[iY] = (short)(aiAfter[iY] + aiIrr[iY]);'],
         text='''                if (aiIrr[YIELD_FOOD] + aiIrr[YIELD_PRODUCTION] + aiIrr[YIELD_COMMERCE] > 0)
                {
                    bHzPurpose = true; // ''' + M['A4'] + ''': the channel irrigates an improved plot of the city
                }'''),
    dict(file='CvCityAI.cpp', what='purpose required', mode='before', func=A4_FUNC,
         anchor=['return CvValueService::CalculateCityPlotValue(ratios, aiAfter, false, false) - CvValueService::CalculateCityPlotValue(ratios, aiNow, false, false) + iExtra;'],
         text='''    if (bAI && (ePlotTo != NO_PLOT || kBuild.getRiverChannel() > 0) && !bHzPurpose) // ''' + M['A4'] + '''
    {
        return 0;
    }'''),
    dict(file='CvCityAI.cpp', what='scoring and the debug log', mode='replace', func=A4_CONS,
         anchor=['int iValue = hzMapWorkValue(pPlot, eBuild, ratios, pInfo->yields);',
                 'if (iValue <= std::max(1, iValueNow / 4))',
                 '{',
                 'continue; // not worth a permanent change',
                 '}',
                 'iValue /= 1 + pPlot->getBuildTime(eBuild) / 500;',
                 'if (iValue > pInfo->newValue)',
                 '{',
                 'pInfo->newValue = iValue;'],
         text='''        // ''' + M['A4'] + ''': scored like a candidate improvement of AI_findBestImprovementForPlot (full value on an unimproved
        // plot, the gain on an improved one); at least one food's worth of gain; a mild build-time discount
        const int iGain = hzMapWorkValue(pPlot, eBuild, ratios, pInfo->yields);
        int iValue = 0;
        if (iGain >= iHzMinGain)
        {
            iValue = (iValueNow + iGain - iHzCurrentPlotValue) * 3 / (3 + pPlot->getBuildTime(eBuild) / 500);
        }
        const bool bHzWins = iValue > pInfo->newValue;
        if (bHzLog)
        {
            logging::logMsg("HzMapWorkAI.log", "turn %d player %d city %S plot (%d,%d) %s gain %d score %d vs %s %d -> %s\\n",
                GC.getGame().getGameTurn(), (int)getOwner(), getName().GetCString(), pPlot->getX(), pPlot->getY(), kBuild.getType(),
                iGain, iValue, pInfo->newBuild != NO_BUILD ? GC.getBuildInfo(pInfo->newBuild).getType() : "none", pInfo->newValue,
                bHzWins ? "CHOSEN" : "no");
        }
        if (bHzWins)
        {
            pInfo->newValue = iValue;'''),
    dict(file='CvCityAI.cpp', what='footing and log switch', mode='after', func=A4_CONS,
         anchor=['const int iValueNow = CvValueService::CalculateCityPlotValue(ratios, pInfo->yields, false, false);'],
         text='''    // ''' + M['A4'] + ''': the improvement loop's footing (CvCityAI.cpp ~10205: 0 on an unimproved plot), the minimum gain, the log
    const int iHzCurrentPlotValue = (pPlot->getImprovementType() != NO_IMPROVEMENT || pPlot->hasComplementaryImprovement()) ? iValueNow : 0;
    short aiHzOneFood[NUM_YIELD_TYPES] = {};
    aiHzOneFood[YIELD_FOOD] = 1;
    const int iHzMinGain = std::max(1, CvValueService::CalculateCityPlotValue(ratios, aiHzOneFood, false, false));
    const bool bHzLog = GC.getDefineINT("HZ_MAPWORK_AI_LOG", 0) > 0;'''),
]))


# ---------------------------------------------------------------------------------------------------------------------
# A5 (rc4, DECISIONS_R12 23.2, after Stage F: "the city AI chooses a map work, no worker ever builds it").
# CvUnitAI::AI_bestCityBuild sends a worker to the city plot of highest cached best-build value; a map work on an improved
# plot is valued by its gain (12-45), every unimproved plot by its full value (214-1,010), so the work never came up.
# The works slot, before the ordinary ranking (only for a worker's own decision: pUnit set; the interface's recommendation
# circles call with pUnit NULL and are unchanged):
#   among the city's plots whose cached best build is a map work (value > 0, the ordinary loop's validity tests, canBuild)
#   take the one of highest value IF
#   (a) no group other than this unit's has a build mission on ANY map-work plot of this city (one work per city at a
#       time, one group on it) - the ordinary ranking then also skips map-work plots of this city, so (a) holds for
#       both paths;
#   (b) the city has another worker of this unit's domain (CvCity::getWorkers = units whose group's mission plot, or
#       position, lies in the city's work area - CvSelectionGroupAI::AI_setMissionAI), else only when the ordinary
#       ranking has nothing for this unit;
#   (c) the plot is reachable (generatePath, the ordinary loop's flags) and holds no visible enemy.
# Decision 18.6: the best-build cache is refreshed only when marked stale (tech, building, civic, culture level, an
# improvement change), NOT when autoplay starts, so a map work cached while the player was at the seat can survive the
# switch; the slot is off and the ordinary ranking skips map works while a human seat is under autoplay.
# Work boats (AI_workerSeaMove -> AI_improveLocalPlot(2, NULL, true), A2) rank the plots within 2 by cached value: the
# same footing problem for a polder chosen on an improved water plot, so the sea call gets the same slot over its window.
# HZ_MAPWORK_AI_LOG > 0: one line per unit the slot sends (after the mission was pushed) in Logs\HzMapWorkAI.log.
# ---------------------------------------------------------------------------------------------------------------------
A5_BEST = 'bool CvUnitAI::AI_bestCityBuild('
A5_IMPROVE = 'bool CvUnitAI::AI_improveCity(CvCity* pCity)'
A5_NEXT = 'bool CvUnitAI::AI_nextCityToImprove(CvCity* pCity)'
A5_LOCAL = 'bool CvUnitAI::AI_improveLocalPlot('
A5_PUSH = 'getGroup()->pushMission(MISSION_BUILD, eBestBuild, -1, 0, (getGroup()->getLengthMissionQueue() > 0), false, MISSIONAI_BUILD, pBestPlot);'

A5_HELPERS = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['A5'] + ''' (rc4, decision 23.2): the works slot - ''' + TOP + '''
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    // the plot the works slot returned from the last AI_bestCityBuild call (NULL: the ordinary ranking answered)
    const CvPlot* s_pHzSlotPlot = NULL;

    // (a) a group other than pSkipGroup holds a build mission on a plot of pCity whose cached best build is a map work
    bool hzCityWorkHeld(const CvCity* pCity, const CvSelectionGroup* pSkipGroup)
    {
        const CvPlayerAI& kOwner = GET_PLAYER(pCity->getOwner());
        for (int iI = 0; iI < pCity->getNumCityPlots(); iI++)
        {
            const BuildTypes eBuild = pCity->AI_getBestBuild(iI);
            if (eBuild != NO_BUILD && GC.getBuildInfo(eBuild).hzIsMapWork())
            {
                const CvPlot* pPlot = pCity->getCityIndexPlot(iI);
                if (pPlot != NULL && pPlot->getWorkingCity() == pCity && kOwner.AI_plotTargetMissionAIs(pPlot, MISSIONAI_BUILD, pSkipGroup) > 0)
                {
                    return true;
                }
            }
        }
        return false;
    }

    // (b) pCity has a worker of eDomain outside pSkipGroup (getWorkers: the units attached to the city by their mission plot)
    bool hzCityHasOtherWorker(const CvCity* pCity, const CvSelectionGroup* pSkipGroup, DomainTypes eDomain)
    {
        const CvPlayer& kOwner = GET_PLAYER(pCity->getOwner());
        const std::vector<int> aiWorkers = pCity->getWorkers();
        foreach_(const int iUnitID, aiWorkers)
        {
            const CvUnit* pWorker = kOwner.getUnit(iUnitID);
            if (pWorker != NULL && pWorker->getGroup() != pSkipGroup && pWorker->getDomainType() == eDomain)
            {
                return true;
            }
        }
        return false;
    }

    void hzLogSlotSend(const CvUnit* pUnit, const CvPlot* pPlot, BuildTypes eBuild)
    {
        if (GC.getDefineINT("HZ_MAPWORK_AI_LOG", 0) > 0)
        {
            const CvCity* pCity = pPlot->getWorkingCity();
            logging::logMsg("HzMapWorkAI.log", "turn %d player %d city %S plot (%d,%d) %s SLOT unit %d\\n",
                GC.getGame().getGameTurn(), (int)pUnit->getOwner(), pCity != NULL ? pCity->getName().GetCString() : L"none",
                pPlot->getX(), pPlot->getY(), GC.getBuildInfo(eBuild).getType(), pUnit->getID());
        }
    }
}
'''

A5_SLOT = '''    // ''' + M['A5'] + ''': the works slot (decision 23.2) - a map work the city AI chose is a project of the city, not one more
    // plot improvement: before the ordinary ranking this unit goes to the city's best map work if (a) no other group works on
    // a map work of this city, (b) the city keeps another worker (else only when the ordinary ranking has nothing for this
    // unit, below) and (c) the plot is reachable and safe. Only a worker's own decision (pUnit set): the interface's
    // recommendation circles (pUnit NULL) are unchanged.
    s_pHzSlotPlot = NULL;
    const bool bHzSlotOn = pUnit != NULL;
    const bool bHzWorksOff = kOwner.isHumanPlayer(true) && !kOwner.isHuman(); // decision 18.6: a human seat under autoplay - not even a stale cached work
    const bool bHzWorkHeld = bHzSlotOn && !bHzWorksOff && hzCityWorkHeld(pCity, getGroup());
    CvPlot* pHzSlotPlot = NULL;
    BuildTypes eHzSlotBuild = NO_BUILD;
    if (bHzSlotOn && !bHzWorksOff && !bHzWorkHeld)
    {
        int iHzSlotValue = 0;
        for (int iI = 0; iI < pCity->getNumCityPlots(); iI++)
        {
            const BuildTypes eBuild = pCity->AI_getBestBuild(iI);
            const int iValue = pCity->AI_getBestBuildValue(iI);
            if (eBuild == NO_BUILD || iValue <= iHzSlotValue || !GC.getBuildInfo(eBuild).hzIsMapWork())
            {
                continue;
            }
            CvPlot* pLoopPlot = plotCity(pCity->getX(), pCity->getY(), iI);
            if (pLoopPlot != NULL && pLoopPlot->getWorkingCity() == pCity && AI_plotValid(pLoopPlot) && pLoopPlot != pIgnorePlot
            && (!bSafeAutomation || pLoopPlot->getImprovementType() == NO_IMPROVEMENT || pLoopPlot->getImprovementType() == eRuins
            || pLoopPlot->isBuildAdditive(eBuild))
            && canBuild(pLoopPlot, eBuild))
            {
                iHzSlotValue = iValue;
                pHzSlotPlot = pLoopPlot;
                eHzSlotBuild = eBuild;
            }
        }
        int iHzPathTurns;
        if (pHzSlotPlot != NULL && (pHzSlotPlot->isVisibleEnemyUnit(this) || !generatePath(pHzSlotPlot, 0, true, &iHzPathTurns)))
        {
            pHzSlotPlot = NULL; // (c)
            eHzSlotBuild = NO_BUILD;
        }
        if (pHzSlotPlot != NULL && hzCityHasOtherWorker(pCity, getGroup(), getDomainType()))
        {
            s_pHzSlotPlot = pHzSlotPlot; // (b) another worker keeps the city's ordinary labour: the work goes first
            if (ppBestPlot != NULL)
            {
                *ppBestPlot = pHzSlotPlot;
            }
            if (peBestBuild != NULL)
            {
                *peBestBuild = eHzSlotBuild;
            }
            return true;
        }
    }
'''

A5_LOCAL_SLOT = '''    // ''' + M['A5'] + ''': the works slot of the sea call (work boats; as in AI_bestCityBuild, over this routine's window): the
    // best map work within reach whose city has no other group on a map work (a); first if that city keeps another sea
    // worker (b), else only when the ordinary ranking below finds nothing; reachable and safe (c)
    const bool bHzWorksOff = kOwner.isHumanPlayer(true) && !kOwner.isHuman(); // decision 18.6
    const CvPlot* pHzSlotPlot = NULL;
    BuildTypes eHzSlotBuild = NO_BUILD;
    bool bHzSlot = false;
    if (bHzWorkingCity && !bHzWorksOff)
    {
        int iHzSlotValue = 0;
        foreach_(const CvPlot* pHzLoopPlot, plot()->rect(iRange, iRange))
        {
            if (!pHzLoopPlot->isCityRadius()
            || bSafeAutomation && pHzLoopPlot->getImprovementType() != NO_IMPROVEMENT && pHzLoopPlot->getImprovementType() != eRuins)
            {
                continue;
            }
            const CvCity* pHzCity = pHzLoopPlot->getWorkingCity();
            if (pHzCity == NULL || pHzCity->getOwner() != getOwner() || !AI_plotValid(pHzLoopPlot))
            {
                continue;
            }
            const int iHzIndex = pHzCity->getCityPlotIndex(pHzLoopPlot);
            if (iHzIndex == CITY_HOME_PLOT)
            {
                continue;
            }
            const BuildTypes eHzBuild = pHzCity->AI_getBestBuild(iHzIndex);
            const int iHzValue = pHzCity->AI_getBestBuildValue(iHzIndex);
            if (eHzBuild == NO_BUILD || iHzValue <= iHzSlotValue || !GC.getBuildInfo(eHzBuild).hzIsMapWork()
            || !canBuild(pHzLoopPlot, eHzBuild) || hzCityWorkHeld(pHzCity, getGroup()))
            {
                continue;
            }
            iHzSlotValue = iHzValue;
            pHzSlotPlot = pHzLoopPlot;
            eHzSlotBuild = eHzBuild;
        }
        if (pHzSlotPlot != NULL && (pHzSlotPlot->isVisibleEnemyUnit(this) || !generatePath(pHzSlotPlot, isHuman() ? 0 : MOVE_IGNORE_DANGER, true, &iPathTurns)))
        {
            pHzSlotPlot = NULL; // (c)
            eHzSlotBuild = NO_BUILD;
        }
        if (pHzSlotPlot != NULL && hzCityHasOtherWorker(pHzSlotPlot->getWorkingCity(), getGroup(), getDomainType()))
        {
            bHzSlot = true; // (b): the work goes first, the ordinary ranking is skipped
            pBestPlot = pHzSlotPlot;
            eBestBuild = eHzSlotBuild;
            plotIsInCity = true;
        }
    }
'''

ITEMS.append(('A5', 'the works slot: a chosen map work is built (rc4)', [
    dict(file='CvUnitAI.cpp', what='helpers', mode='before',
         anchor=['bool CvUnitAI::AI_bestCityBuild(const CvCity* pCity, CvPlot** ppBestPlot, BuildTypes* peBestBuild, const CvPlot* pIgnorePlot, const CvUnit* pUnit)'],
         text=A5_HELPERS),
    dict(file='CvUnitAI.cpp', what='AI_bestCityBuild: the slot', mode='after', func=A5_BEST,
         anchor=['BuildTypes eBestBuild = NO_BUILD;', 'CvPlot* pBestPlot = NULL;', 'int iBestValue = 0;'],
         text=A5_SLOT),
    dict(file='CvUnitAI.cpp', what='AI_bestCityBuild: ordinary ranking keeps (a) and 18.6', mode='after', func=A5_BEST,
         anchor=['if (eBuild == NO_BUILD || !canBuild(pLoopPlot, eBuild))', '{', 'continue;', '}'],
         text='''                    if (bHzSlotOn && (bHzWorksOff || bHzWorkHeld) && GC.getBuildInfo(eBuild).hzIsMapWork()) // ''' + M['A5'] + ''': one work per city, one group on it
                    {
                        continue;
                    }'''),
    dict(file='CvUnitAI.cpp', what='AI_bestCityBuild: the slot when nothing else', mode='before', func=A5_BEST,
         anchor=['if (NO_BUILD != eBestBuild)', '{', 'FAssert(NULL != pBestPlot);'],
         text='''    if (eBestBuild == NO_BUILD && pHzSlotPlot != NULL) // ''' + M['A5'] + ''' (b): the ordinary ranking has nothing for this unit
    {
        s_pHzSlotPlot = pHzSlotPlot;
        pBestPlot = pHzSlotPlot;
        eBestBuild = eHzSlotBuild;
    }'''),
    dict(file='CvUnitAI.cpp', what='AI_improveCity: slot flag', mode='after', func=A5_IMPROVE,
         anchor=['if (AI_bestCityBuild(pCity, &pBestPlot, &eBestBuild, NULL, this))', '{'],
         text='        const bool bHzSlot = s_pHzSlotPlot != NULL && s_pHzSlotPlot == pBestPlot; // ' + M['A5']),
    dict(file='CvUnitAI.cpp', what='AI_improveCity: log (1)', mode='replace', func=A5_IMPROVE,
         anchor=[A5_PUSH, '', 'return true;', '}', '}', '', 'eBestBuild = AI_betterPlotBuild(pBestPlot, eBestBuild);'],
         text='''                ''' + A5_PUSH + '''
                if (bHzSlot)
                {
                    hzLogSlotSend(this, pBestPlot, eBestBuild); // ''' + M['A5'] + '''
                }
                return true;
            }
        }

        eBestBuild = AI_betterPlotBuild(pBestPlot, eBestBuild);'''),
    dict(file='CvUnitAI.cpp', what='AI_improveCity: log (2)', mode='replace', func=A5_IMPROVE,
         anchor=[A5_PUSH, '', 'return true;', '}', '}', '', 'return false;'],
         text='''            ''' + A5_PUSH + '''
            if (bHzSlot)
            {
                hzLogSlotSend(this, pBestPlot, eBestBuild); // ''' + M['A5'] + '''
            }
            return true;
        }
    }

    return false;'''),
    dict(file='CvUnitAI.cpp', what='AI_nextCityToImprove: flag', mode='after', func=A5_NEXT,
         anchor=['const CvPlot* pBestPlot = NULL;'],
         text='    bool bHzBestSlot = false; // ' + M['A5']),
    dict(file='CvUnitAI.cpp', what='AI_nextCityToImprove: slot of the city', mode='after', func=A5_NEXT,
         anchor=['FAssert(eBuild != NO_BUILD);'],
         text='                    const bool bHzSlot = s_pHzSlotPlot != NULL && s_pHzSlotPlot == pPlot; // ' + M['A5']),
    dict(file='CvUnitAI.cpp', what='AI_nextCityToImprove: best', mode='after', func=A5_NEXT,
         anchor=['eBestBuild = eBuild;', 'pBestPlot = pPlot;'],
         text='                                    bHzBestSlot = bHzSlot; // ' + M['A5']),
    dict(file='CvUnitAI.cpp', what='AI_nextCityToImprove: log', mode='replace', func=A5_NEXT,
         anchor=[A5_PUSH, 'return true;'],
         text='''            ''' + A5_PUSH + '''
            if (bHzBestSlot)
            {
                hzLogSlotSend(this, pBestPlot, eBestBuild); // ''' + M['A5'] + '''
            }
            return true;'''),
    # sea call (A2): the loop guard first (its anchor is the routine's own loop head), then the slot above the loop
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: slot skips the ranking', mode='after', func=A5_LOCAL,
         anchor=['foreach_(const CvPlot * pLoopPlot, plot()->rect(iRange, iRange))', '{'],
         text='''        if (bHzSlot) // ''' + M['A5'] + '''
        {
            break;
        }'''),
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: ranking keeps (a) and 18.6', mode='after', func=A5_LOCAL,
         anchor=['const BuildTypes bestBuildForCurrentCity = pCity->AI_getBestBuild(iIndex);'],
         text='''                if (bHzWorkingCity && bestBuildForCurrentCity != NO_BUILD && GC.getBuildInfo(bestBuildForCurrentCity).hzIsMapWork()
                && (bHzWorksOff || hzCityWorkHeld(pCity, getGroup()))) // ''' + M['A5'] + ''': one work per city, one group on it
                {
                    continue;
                }'''),
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: the slot', mode='before', func=A5_LOCAL,
         anchor=['foreach_(const CvPlot * pLoopPlot, plot()->rect(iRange, iRange))'],
         text=A5_LOCAL_SLOT),
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: the slot when nothing else', mode='before', func=A5_LOCAL,
         anchor=['if (pBestPlot != NULL)', '{', 'FASSERT_BOUNDS(0, GC.getNumBuildInfos(), eBestBuild);'],
         text='''    if (pBestPlot == NULL && pHzSlotPlot != NULL) // ''' + M['A5'] + ''' (b): the ordinary ranking found nothing
    {
        bHzSlot = true;
        pBestPlot = pHzSlotPlot;
        eBestBuild = eHzSlotBuild;
        plotIsInCity = true;
    }'''),
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: log', mode='replace', func=A5_LOCAL,
         anchor=[A5_PUSH, 'return true;'],
         text='''            ''' + A5_PUSH + '''
            if (bHzSlot)
            {
                hzLogSlotSend(this, pBestPlot, eBestBuild); // ''' + M['A5'] + '''
            }
            return true;'''),
]))


# ---------------------------------------------------------------------------------------------------------------------
# A6 (rc5, DECISIONS_R12 24.1, after Stage G2: "an AI built two Ship Canals outside any city's work area").
# AI_irrigateTerritory irrigates owned plots no city works with the LONGEST build whose improvement carries irrigation
# (round 10's static list hzBuildsWithImprovement(true)); KA's six canal improvements carry irrigation, so the 3,000-time
# ship canal won.  A1's "the AI never builds canals" covered only the city AI and AI_fortTerritory.  Every worker-AI
# routine that takes a build from a generic list or by an improvement property was read (ENGINE_BUILD_R15.md 6f):
#   - the static lists themselves (feed AI_irrigateTerritory incl. its additive-wells test, and AI_improveBonus - land
#     workers and work boats): map works and canals are left out of both lists;
#   - AI_betterPlotBuild (swaps a build for the fastest feature remover / a route): canals skipped (map works since A1);
#   - CvWorkerService::ImproveBonus (bonus providers): map works and canals skipped;
#   - AI_fortTerritory, AI_findBestFort (no caller; kept safe): map works and canals skipped;
#   - the cached-build rankings (AI_bestCityBuild, AI_improveLocalPlot): a canal can be a city's cached best build only
#     through the forced path (a unit already building it on the plot, e.g. the player's own order); no AI worker joins it.
# Routes (AI_connectPlot / AI_routeTerritory / AI_routeCity / AI_connectBonus / AI_connectCity) build only builds with a
# route (CvSelectionGroup::getBestBuildRoute); no map work or canal build has one.
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('A6', 'no map work or canal outside the hook and the slot (rc5)', [
    dict(file='CvUnitAI.cpp', what='helpers', mode='before', anchor=['const std::vector<BuildTypes>& hzBuildsWithImprovement(bool bIrrigationOnly)'],
         text='''    // ''' + M['A6'] + ''' (decision 24.1): outside the valuation hook (A1 / A4) and the works slot (A5) no worker-AI routine takes a
    // map work or a canal - ''' + TOP + '''
    bool hzIsCanalBuild(BuildTypes eBuild)
    {
        const ImprovementTypes eImp = GC.getBuildInfo(eBuild).getImprovement();
        return eImp != NO_IMPROVEMENT && GC.getImprovementInfo(eImp).isCanMoveSeaUnits();
    }

    bool hzAIBuildBarred(BuildTypes eBuild)
    {
        return GC.getBuildInfo(eBuild).hzIsMapWork() || hzIsCanalBuild(eBuild);
    }
'''),
    dict(file='CvUnitAI.cpp', what='static build lists', mode='replace',
         anchor=['const ImprovementTypes eImp = GC.getBuildInfo((BuildTypes)iJ).getImprovement();', 'if (eImp != NO_IMPROVEMENT)'],
         text='''                const ImprovementTypes eImp = GC.getBuildInfo((BuildTypes)iJ).getImprovement();
                if (eImp != NO_IMPROVEMENT && !hzAIBuildBarred((BuildTypes)iJ)) // ''' + M['A6'] + ''': AI_irrigateTerritory / AI_improveBonus never take a map work or a canal'''),
    dict(file='CvUnitAI.cpp', what='AI_bestCityBuild: no joining a forced canal', mode='after', func='bool CvUnitAI::AI_bestCityBuild(',
         anchor=['if (eBuild == NO_BUILD || !canBuild(pLoopPlot, eBuild))', '{', 'continue;', '}'],
         text='''                    if (pUnit != NULL && hzIsCanalBuild(eBuild)) // ''' + M['A6'] + ''': a canal is cached only when a unit already builds it there
                    {
                        continue;
                    }'''),
    dict(file='CvUnitAI.cpp', what='AI_improveLocalPlot: no joining a forced canal', mode='after', func='bool CvUnitAI::AI_improveLocalPlot(',
         anchor=['const BuildTypes bestBuildForCurrentCity = pCity->AI_getBestBuild(iIndex);'],
         text='''                if (bestBuildForCurrentCity != NO_BUILD && hzIsCanalBuild(bestBuildForCurrentCity)) // ''' + M['A6'] + '''
                {
                    continue;
                }'''),
    dict(file='CvUnitAI.cpp', what='AI_fortTerritory (no caller)', mode='after', func='bool CvUnitAI::AI_fortTerritory(',
         anchor=['const CvImprovementInfo& kImprovement = GC.getImprovementInfo(GC.getBuildInfo(eBuild).getImprovement());'],
         text='''                        if (hzAIBuildBarred(eBuild)) // ''' + M['A6'] + '''
                        {
                            continue;
                        }'''),
    dict(file='CvUnitAI.cpp', what='AI_betterPlotBuild: no canal as a remover', mode='after', func='BuildTypes CvUnitAI::AI_betterPlotBuild(',
         anchor=['if (kBuildInfo.hzIsMapWork()) // ' + M['A1'] + ': planting / terraforming is never a "feature clearing"', '{', 'continue;', '}'],
         text='''            if (hzIsCanalBuild(eBuild)) // ''' + M['A6'] + ''': nor is a canal
            {
                continue;
            }'''),
    dict(file='CvUnitAI.cpp', what='AI_findBestFort (no caller)', mode='after', func='BuildTypes CvUnitAI::AI_findBestFort(',
         anchor=['const CvImprovementInfo& kImprovement = GC.getImprovementInfo(GC.getBuildInfo(eBuild).getImprovement());'],
         text='''            if (hzAIBuildBarred(eBuild)) // ''' + M['A6'] + '''
            {
                continue;
            }'''),
    dict(file='CvWorkerService.cpp', what='ImproveBonus', mode='after', func='bool CvWorkerService::ImproveBonus(',
         anchor=['const BuildTypes tempPlotBuild = GetFastestBuildForImprovementType(ownerReference, potentialImprovementType, loopedPlot, unit, false);'],
         text='''            if (tempPlotBuild != NO_BUILD && (GC.getBuildInfo(tempPlotBuild).hzIsMapWork() || GC.getImprovementInfo(potentialImprovementType).isCanMoveSeaUnits())) // ''' + M['A6'] + '''
            {
                continue;
            }'''),
]))


def requires(src):
    """earth E1 / E4 / E5 must be in the tree (their functions and build tags are used here)."""
    probs = []
    try:
        plot = io.open(os.path.join(src, 'CvPlot.cpp'), encoding='latin-1').read()
        infos = io.open(os.path.join(src, 'CvInfos.h'), encoding='latin-1').read()
    except IOError as e:
        return ['cannot read the tree: %s' % e]
    for item, text in (('E1', plot), ('E4', infos), ('E5', infos)):
        if not re.search(re.escape(marker(item)) + r'(?!\d)', text):
            probs.append('apply_patches15earth.py item %s is not applied' % item)
    return probs


if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches15earthai.py', requires=None if '--list' in sys.argv else requires))
