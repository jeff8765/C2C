# -*- coding: ascii -*-
"""Round 10 "Strata", step 10: the AI part (ENGINE_MAP_AI.md B.0-B.7 and the result-identical savings 1-3 of C.4),
2026-11-16, agent r10-eng-core1.  Built as variant rebuilt8-e2ai.

Apply AFTER rebuilt7g + apply_patches8core1.py + apply_patches8core2.py.  Composes with apply_patches8probe.py and
apply_patches8gfx.py: it changes no CvPlot graphics function, and its CvPlot / CyPlot / plot-loader anchors are lines
written by core2 itself (block end markers and core2's own functions).

    python apply_patches8ai.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8ai.py --check --src=<copy>\\Sources    report only

Same two patch kinds as apply_patches8core2.py (anchored pair; REGION with exact old-text counts).

What it does (details, rulings, the list of non-literal old paths: HorizonsDev\\content\\r10\\ENGINE_AI_BUILD.md)
  B.1.1 AI_findBestImprovementForPlot: a candidate is valued with the layers it does not replace (decision 11 Q1:
        primary and complementary candidates compete by the value they ADD); a primary candidate that would destroy
        a complementary is never chosen (Q2); the "already there" stabiliser and GetFastestBuildForImprovementType's
        "current improvement" cover every layer.
  B.1.3 ShouldImproveCity, B.1.5 AI_updateWorkersNeededHere, AI_totalBestBuildValue: a worked plot whose best build
        is ADDITIVE (goes to an empty complementary place) counts like an unimproved one.
  B.1.6 CvWorkerService::ImproveBonus: an improved plot whose resource is not provided may get an additive provider.
  B.3   Q2 at execution: CvSelectionGroup::groupBuild refuses an AI-controlled build that would destroy a
        complementary (G1 path); also in the sea bonus routine.
  B.4   "Leave old improvements": a build is safe if it is additive (Q3: over a family member = replacing = refused) -
        AI_bestCityBuild, AI_irrigateTerritory, AI_totalBestBuildValue, groupBuild.
  B.5   the three inline forecasts of CvCityAI (AI_getGoodTileCount, AI_countWorkedPoorTiles, AI_getYieldMultipliers)
        keep the layers that stay (CvPlot::getKeptLayerYieldChange; getYieldWithBuild got the same rule in core2);
        AI_plotValue's upgrade blend, discovery and upgrade terms count the complementary layers too.
  B.6   AI_getImprovementValue: the bonus rule sees the other layers.
  B.7   AI_pillageValue: the next revealed target layer, plus a third of the layers behind it.
  C.4   1 the best route of a plot is asked once per plot in the candidate loop (lazily, at the point where the old
          code asked it first), 2 AI_irrigateTerritory / AI_improveBonus loop over precomputed build lists (same
          ascending order), 3 the layer yields of a plot are computed once.
  Python (tests): CyPlot.isBuildAdditive, isBuildDestroyingComplementary; CyCity.AI_getBestBuild,
        AI_getBestBuildValue, AI_getWorkersNeeded.
  NOT here: the sea-worker local-plot routine (Q5), the AI's bonus view (Q6), AI watchtowers (Q8), human-side button
  recommendations and coloured plots (screens).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 "Strata" (rebuilt8, AI)'
TAG2 = 'Horizons round 10 "Strata" (rebuilt8, core E2)'

# =================================================================================================================
# CvPlot helpers (core-side, used by the AI)
# =================================================================================================================
PLOT_FUNCS = r'''
// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': helpers for the AI.  HorizonsDev\content\r10\ENGINE_AI_BUILD.md
// ---------------------------------------------------------------------------------------------------------------
// ENGINE_MAP_AI B.4: the build fills an EMPTY complementary place and replaces nothing.  A build over a member of
// its family replaces it (decision 11 Q3); a full tile or a build that removes a feature a staying layer needs is not
// additive.  False for every untagged type and with the option off (one flag read).
bool CvPlot::isBuildAdditive(BuildTypes eBuild) const
{
	if (eBuild <= NO_BUILD)
	{
		return false;
	}
	const ImprovementTypes eBuilt = GC.getBuildInfo(eBuild).getImprovement();
	if (eBuilt == NO_IMPROVEMENT || !isComplementaryPlacement(eBuilt) || hasImprovement(eBuilt))
	{
		return false;
	}
	const int iFamily = GC.getImprovementInfo(eBuilt).getLayerFamily();
	for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).getLayerFamily() == iFamily)
		{
			return false;
		}
	}
	return getNumComplementaryImprovements() < MAX_COMPLEMENTARY_IMPROVEMENTS && !isLayerRequiredFeatureRemoved(eBuild);
}

// Rule G1 seen from the AI (decision 11 Q2): a primary build that would destroy a complementary improvement.
bool CvPlot::isBuildDestroyingComplementary(BuildTypes eBuild) const
{
	if (eBuild <= NO_BUILD || !hasComplementaryImprovement())
	{
		return false;
	}
	const ImprovementTypes eBuilt = GC.getBuildInfo(eBuild).getImprovement();
	if (eBuilt == NO_IMPROVEMENT || isComplementaryPlacement(eBuilt))
	{
		return false;
	}
	for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		if (isLandUseConflict(eBuilt, getImprovementInLayer(iLayer)))
		{
			return true;
		}
	}
	return false;
}

// Yield of the layers that stay when eBuild's improvement is placed (the same rule as getYieldWithBuild); 0 for a
// tile without complementary layers and an untagged build.
int CvPlot::getKeptLayerYieldChange(BuildTypes eBuild, YieldTypes eYield, PlayerTypes ePlayer, bool bBestRoute) const
{
	const ImprovementTypes eBuilt = eBuild <= NO_BUILD ? NO_IMPROVEMENT : GC.getBuildInfo(eBuild).getImprovement();
	if (eBuilt == NO_IMPROVEMENT || !hasComplementaryImprovement() && !isComplementaryPlacement(eBuilt))
	{
		return 0;
	}
	int iLayerOfBuild = 0;
	canPlaceInLayer(eBuilt, true, &iLayerOfBuild);
	int iYield = 0;
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer == NO_IMPROVEMENT || iLayer == iLayerOfBuild || iLayerOfBuild == 0 && isLandUseConflict(eBuilt, eLayer))
		{
			continue;
		}
		iYield += calculateImprovementYieldChange(eLayer, eYield, ePlayer, false, bBestRoute);
	}
	return iYield;
}

// calculateImprovementYieldChange(e, y, p, false, true) with the route given (ENGINE_MAP_AI C.4 saving 1): the same
// statements as the bOptimal == false branch of that function, the route being the caller's getBestRouteForYields().
int CvPlot::calculateImprovementYieldChangeForRoute(ImprovementTypes eImprovement, YieldTypes eYield, PlayerTypes ePlayer, RouteTypes eRoute) const
{
	const CvImprovementInfo& kInfo = GC.getImprovementInfo(eImprovement);
	int iYield = kInfo.getYieldChange(eYield);

	if (isRiverSide())
	{
		iYield += kInfo.getRiverSideYieldChange(eYield);
	}
	if (isIrrigationAvailable())
	{
		iYield += kInfo.getIrrigatedYieldChange(eYield);
	}
	if (eRoute != NO_ROUTE)
	{
		iYield += kInfo.getRouteYieldChanges(eRoute, eYield);
	}
	if (ePlayer == NO_PLAYER)
	{
		for (int iI = 0; iI < GC.getNumTechInfos(); ++iI)
		{
			iYield += kInfo.getTechYieldChanges(iI, eYield);
		}
		for (int iI = 0; iI < GC.getNumCivicInfos(); ++iI)
		{
			iYield += GC.getCivicInfo((CivicTypes) iI).getImprovementYieldChanges(eImprovement, eYield);
		}
	}
	else
	{
		iYield += GET_PLAYER(ePlayer).getImprovementYieldChange(eImprovement, eYield);
		iYield += GET_TEAM(GET_PLAYER(ePlayer).getTeam()).getImprovementYieldChange(eImprovement, eYield);

		const BonusTypes eBonus = getBonusType(GET_PLAYER(ePlayer).getTeam());
		if (eBonus != NO_BONUS)
		{
			iYield += kInfo.getImprovementBonusYield(eBonus, eYield);
		}
	}
	const int iCurrYield = calculateNatureYield(eYield, (ePlayer == NO_PLAYER) ? NO_TEAM : GET_PLAYER(ePlayer).getTeam(), false);
	return std::max(-iCurrYield, iYield);
}

// The route calculateImprovementYieldChange(..., bBestRoute = true) uses.
RouteTypes CvPlot::getBestRouteForYields(PlayerTypes ePlayer) const
{
	return ePlayer != NO_PLAYER ? GET_PLAYER(ePlayer).getBestRoute(GC.getMap().plotSorenINLINE(getX(), getY())) : getRouteType();
}

// What the team believes a pillage would hit first: its newest remembered complementary, else the remembered primary.
int CvPlot::getRevealedPillageTargetLayer(TeamTypes eTeam) const
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer > 0; iLayer--)
	{
		if (getRevealedImprovementInLayer(eTeam, iLayer) != NO_IMPROVEMENT)
		{
			return iLayer;
		}
	}
	return getRevealedImprovementType(eTeam) != NO_IMPROVEMENT ? 0 : -1;
}
// ''' + TAG + r''': end of the AI helpers
'''

PLOT = [
    ('A1 CvPlot.h: AI helper declarations after the core2 block', 'CvPlot.h',
     '''	// ''' + TAG2 + ''': end of block
''', '''	// ''' + TAG2 + ''': end of block

	// ''' + TAG + ''': helpers for the AI (functions only)
public:
	bool isBuildAdditive(BuildTypes eBuild) const;
	bool isBuildDestroyingComplementary(BuildTypes eBuild) const;
	int getKeptLayerYieldChange(BuildTypes eBuild, YieldTypes eYield, PlayerTypes ePlayer, bool bBestRoute) const;
	int calculateImprovementYieldChangeForRoute(ImprovementTypes eImprovement, YieldTypes eYield, PlayerTypes ePlayer, RouteTypes eRoute) const;
	RouteTypes getBestRouteForYields(PlayerTypes ePlayer) const;
	int getRevealedPillageTargetLayer(TeamTypes eTeam) const;
	// ''' + TAG + ''': end of block
'''),
    ('A2 CvPlot.cpp: AI helpers after the core2 functions', 'CvPlot.cpp',
     '''// ''' + TAG2 + ''': end of the core2 functions
''', '''// ''' + TAG2 + ''': end of the core2 functions
''' + PLOT_FUNCS),
]

# =================================================================================================================
# CvCityAI
# =================================================================================================================
CITY = [
    ('B1a findBestImprovement: a tile with any layer has a current value', 'CvCityAI.cpp',
     '''	const int currentPlotValue = plotInfo->currentImprovement != NO_IMPROVEMENT ? CvValueService::CalculateCityPlotValue(ratios, plotInfo->yields, plotHasBonus, bonusIsImproved) : 0;
''', '''	const int currentPlotValue = (plotInfo->currentImprovement != NO_IMPROVEMENT || pPlot->hasComplementaryImprovement()) ? CvValueService::CalculateCityPlotValue(ratios, plotInfo->yields, plotHasBonus, bonusIsImproved) : 0; // ''' + TAG + '''
'''),
    ('B1b findBestImprovement: per-plot state for the layers (savings 1 and 3)', 'CvCityAI.cpp',
     '''	//AI_clearfeaturevalue needs to be rewritten to work with new priorities
	// int iClearFeatureValue = currentFeature ? AI_clearFeatureValue(getCityPlotIndex(pPlot)) : 0;

	for (int iI = GC.getNumImprovementInfos() - 1; iI > -1; iI--)
''', '''	//AI_clearfeaturevalue needs to be rewritten to work with new priorities
	// int iClearFeatureValue = currentFeature ? AI_clearFeatureValue(getCityPlotIndex(pPlot)) : 0;

	// ''' + TAG + ''': the best route of this plot, asked once, at the place the old code asked it first (C.4
	// saving 1); the yields of the standing layers, computed once per plot (saving 3).
	const bool bHzLayers = pPlot->hasComplementaryImprovement();
	RouteTypes eHzRoute = NO_ROUTE;
	bool bHzRouteKnown = false;
	bool bHzLayerYieldsKnown = false;
	int aiHzLayerYield[NUM_IMPROVEMENT_LAYERS][NUM_YIELD_TYPES];

	for (int iI = GC.getNumImprovementInfos() - 1; iI > -1; iI--)
'''),
    ('B1c findBestImprovement: never plan a primary that destroys a complementary (Q2)', 'CvCityAI.cpp',
     '''		// if we cannot build any of the valid builds for the improvement, skip to next improvement
		if (eBestBuild == NO_BUILD) continue;
''', '''		// if we cannot build any of the valid builds for the improvement, skip to next improvement
		if (eBestBuild == NO_BUILD) continue;

		if (bHzLayers && pPlot->isBuildDestroyingComplementary(eBestBuild)) continue; // ''' + TAG + ''': decision 11 Q2
'''),
    ('B1d findBestImprovement: candidate yields + the layers that stay; connection by any kept layer', 'CvCityAI.cpp',
     '''		for (int yieldCounter = 0; yieldCounter < NUM_YIELD_TYPES; yieldCounter++)
		{
			plotInfo->newYields[yieldCounter] = 0;
			plotInfo->newYields[yieldCounter] = pPlot->calculateNatureYield((YieldTypes)yieldCounter, getTeam(), bIgnoreFeature);
			plotInfo->newYields[yieldCounter] += pPlot->calculateImprovementYieldChange(ePotentialImprovement, (YieldTypes)yieldCounter, getOwner(), false, true);
		}

		// subtract existing plot value
		int plotValue = std::max(0, CvValueService::CalculateCityPlotValue(ratios, plotInfo->newYields, plotHasBonus, plotHasBonus && potentialImprovementInfo.isImprovementBonusTrade(eNonObsoleteBonus)) - currentPlotValue);
''', '''		if (!bHzRouteKnown) // ''' + TAG + ''': saving 1
		{
			eHzRoute = pPlot->getBestRouteForYields(getOwner());
			bHzRouteKnown = true;
		}
		for (int yieldCounter = 0; yieldCounter < NUM_YIELD_TYPES; yieldCounter++)
		{
			plotInfo->newYields[yieldCounter] = 0;
			plotInfo->newYields[yieldCounter] = pPlot->calculateNatureYield((YieldTypes)yieldCounter, getTeam(), bIgnoreFeature);
			plotInfo->newYields[yieldCounter] += pPlot->calculateImprovementYieldChangeForRoute(ePotentialImprovement, (YieldTypes)yieldCounter, getOwner(), eHzRoute);
		}

		// ''' + TAG + ''': decision 11 Q1 - the layers the candidate does not replace stay and count
		bool bHzKeptConnects = false;
		if (bHzLayers || CvPlot::isComplementaryPlacement(ePotentialImprovement))
		{
			if (!bHzLayerYieldsKnown)
			{
				for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
				{
					const ImprovementTypes eHzLayer = pPlot->getImprovementInLayer(iHzLayer);
					for (int yieldCounter = 0; yieldCounter < NUM_YIELD_TYPES; yieldCounter++)
					{
						aiHzLayerYield[iHzLayer][yieldCounter] = eHzLayer == NO_IMPROVEMENT ? 0 : pPlot->calculateImprovementYieldChangeForRoute(eHzLayer, (YieldTypes)yieldCounter, getOwner(), eHzRoute);
					}
				}
				bHzLayerYieldsKnown = true;
			}
			int iHzLayerOfBuild = 0;
			pPlot->canPlaceInLayer(ePotentialImprovement, true, &iHzLayerOfBuild);
			for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
			{
				const ImprovementTypes eHzLayer = pPlot->getImprovementInLayer(iHzLayer);
				if (eHzLayer == NO_IMPROVEMENT || iHzLayer == iHzLayerOfBuild)
				{
					continue;
				}
				for (int yieldCounter = 0; yieldCounter < NUM_YIELD_TYPES; yieldCounter++)
				{
					plotInfo->newYields[yieldCounter] += aiHzLayerYield[iHzLayer][yieldCounter];
				}
				if (plotHasBonus && GC.getImprovementInfo(eHzLayer).isImprovementBonusTrade(eNonObsoleteBonus))
				{
					bHzKeptConnects = true;
				}
			}
		}

		// subtract existing plot value
		int plotValue = std::max(0, CvValueService::CalculateCityPlotValue(ratios, plotInfo->newYields, plotHasBonus, plotHasBonus && (potentialImprovementInfo.isImprovementBonusTrade(eNonObsoleteBonus) || bHzKeptConnects)) - currentPlotValue);
'''),
    ('B1e findBestImprovement: the stabiliser over every layer', 'CvCityAI.cpp',
     '''	if (plotInfo->newImprovement == plotInfo->currentImprovement) {
''', '''	if (plotInfo->newImprovement == plotInfo->currentImprovement
	|| pPlot->hasComplementaryImprovement() && pPlot->hasImprovement(plotInfo->newImprovement)) { // ''' + TAG + '''
'''),
    ('B2 AI_totalBestBuildValue: an additive best build is safe', 'CvCityAI.cpp',
     '''				||
				pLoopPlot->getImprovementType() == GC.getIMPROVEMENT_CITY_RUINS()
				)
			) iTotalValue += AI_getBestBuildValue(iI);''', '''				||
				pLoopPlot->getImprovementType() == GC.getIMPROVEMENT_CITY_RUINS()
				||
				pLoopPlot->isBuildAdditive(AI_getBestBuild(iI)) // ''' + TAG + '''
				)
			) iTotalValue += AI_getBestBuildValue(iI);'''),
    ('B3 AI_getGoodTileCount: the forecast keeps the layers that stay', 'CvCityAI.cpp',
     ('REGION', 'int CvCityAI::AI_getGoodTileCount() const', 'int CvCityAI::AI_countWorkedPoorTiles() const', [
         ('''aiFinalYields[iJ] = (pLoopPlot->calculateNatureYield(((YieldTypes)iJ), getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, ((YieldTypes)iJ), getOwner(), false));''',
          '''aiFinalYields[iJ] = (pLoopPlot->calculateNatureYield(((YieldTypes)iJ), getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, ((YieldTypes)iJ), getOwner(), false))
								+ pLoopPlot->getKeptLayerYieldChange(eBuild, (YieldTypes)iJ, getOwner(), false); // ''' + TAG, 1),
     ])),
    ('B4 AI_countWorkedPoorTiles: the forecast keeps the layers that stay', 'CvCityAI.cpp',
     ('REGION', 'int CvCityAI::AI_countWorkedPoorTiles() const', 'int CvCityAI::AI_getTargetSize() const', [
         ('''aiFinalYields[iJ] = (pLoopPlot->calculateNatureYield(((YieldTypes)iJ), getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, ((YieldTypes)iJ), getOwner(), false));''',
          '''aiFinalYields[iJ] = (pLoopPlot->calculateNatureYield(((YieldTypes)iJ), getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, ((YieldTypes)iJ), getOwner(), false))
								+ pLoopPlot->getKeptLayerYieldChange(eBuild, (YieldTypes)iJ, getOwner(), false); // ''' + TAG, 1),
     ])),
    ('B5 AI_getYieldMultipliers: the forecast keeps the layers that stay', 'CvCityAI.cpp',
     '''							aiFinalYields[iJ] = pLoopPlot->calculateNatureYield((YieldTypes)iJ, getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, (YieldTypes)iJ, getOwner(), false);
''', '''							aiFinalYields[iJ] = pLoopPlot->calculateNatureYield((YieldTypes)iJ, getTeam(), bIgnoreFeature) + pLoopPlot->calculateImprovementYieldChange(eImprovement, (YieldTypes)iJ, getOwner(), false)
								+ pLoopPlot->getKeptLayerYieldChange(eBuild, (YieldTypes)iJ, getOwner(), false); // ''' + TAG + '''
'''),
    ('B6 AI_getImprovementValue: the bonus rule sees the other layers', 'CvCityAI.cpp',
     '''		if (improvement.isImprovementBonusTrade(eBonus))
		{
			iValue *= 50;
		}
		else if (pPlot->getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(pPlot->getImprovementType()).isImprovementBonusTrade(eBonus))
		{
			return 0; //Always prefer improvements which connect bonuses.
		}
''', '''		// ''' + TAG + ''': a complementary layer that keeps the bonus makes both terms moot
		const bool bHzOtherLayerTrades = pPlot->hasComplementaryImprovement() && pPlot->isComplementaryBonusTrade(eBonus);
		if (improvement.isImprovementBonusTrade(eBonus) && !bHzOtherLayerTrades)
		{
			iValue *= 50;
		}
		else if (pPlot->getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(pPlot->getImprovementType()).isImprovementBonusTrade(eBonus) && !bHzOtherLayerTrades)
		{
			return 0; //Always prefer improvements which connect bonuses.
		}
'''),
    ('B7 AI_plotValue: upgrade blend of the complementary layers', 'CvCityAI.cpp',
     '''	// If we are not emphasizing food or use food for production)
	if ((!AI_isEmphasizeYield(YIELD_FOOD) || isFoodProduction())''', '''	// ''' + TAG + ''': the complementary layers' final upgrades, blended the same way on top
	if (pPlot->hasComplementaryImprovement())
	{
		short aiHzYields[NUM_YIELD_TYPES];
		bool bHzAny = false;
		for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
		{
			aiHzYields[iI] = aiYields[iI];
		}
		for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++)
		{
			const ImprovementTypes eHzLayer = pPlot->getImprovementInLayer(iHzLayer);
			const ImprovementTypes eHzFinal = GET_TEAM(getTeam()).finalImprovementUpgrade(eHzLayer);
			if (eHzFinal != NO_IMPROVEMENT && eHzFinal != eHzLayer)
			{
				for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
				{
					aiHzYields[iI] += pPlot->calculateImprovementYieldChange(eHzFinal, (YieldTypes)iI, getOwner()) - pPlot->calculateImprovementYieldChange(eHzLayer, (YieldTypes)iI, getOwner());
				}
				bHzAny = true;
			}
		}
		if (bHzAny)
		{
			const int iHzFinalValue = AI_yieldValue(aiHzYields, NULL, bAvoidGrowth, bRemove, bIgnoreFood, bIgnoreGrowth, bIgnoreStarvation) * 100;
			iValue = iHzFinalValue > iValue ? (40 * iValue + 60 * iHzFinalValue) / 100 : (60 * iValue + 40 * iHzFinalValue) / 100;
		}
	}

	// If we are not emphasizing food or use food for production)
	if ((!AI_isEmphasizeYield(YIELD_FOOD) || isFoodProduction())'''),
    ('B8 AI_plotValue: discovery and upgrade terms of the complementary layers', 'CvCityAI.cpp',
     '''		if (GC.getImprovementInfo(pPlot->getImprovementType()).getImprovementUpgrade() != NO_IMPROVEMENT)
		{
			iValue += 200;
			iValue -= pPlot->getUpgradeTimeLeft(eCurrentImprovement, NO_PLAYER);
		}
	}
	return iValue;
}
''', '''		if (GC.getImprovementInfo(pPlot->getImprovementType()).getImprovementUpgrade() != NO_IMPROVEMENT)
		{
			iValue += 200;
			iValue -= pPlot->getUpgradeTimeLeft(eCurrentImprovement, NO_PLAYER);
		}
	}
	// ''' + TAG + ''': the same terms per complementary layer
	for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++)
	{
		const ImprovementTypes eHzLayer = pPlot->getImprovementInLayer(iHzLayer);
		const CvImprovementInfo& kHzLayer = GC.getImprovementInfo(eHzLayer);
		if (pPlot->getBonusType(getTeam()) == NO_BONUS)
		{
			for (int iI = GC.getNumMapBonuses() - 1; iI > -1; iI--)
			{
				if (kHzLayer.getImprovementBonusDiscoverRand(GC.getMapBonus(iI)) > 0
				&& GET_TEAM(getTeam()).isHasTech((TechTypes)GC.getBonusInfo(GC.getMapBonus(iI)).getTechReveal()))
				{
					iValue += 35;
				}
			}
		}
		if (kHzLayer.getImprovementUpgrade() != NO_IMPROVEMENT)
		{
			iValue += 200;
			iValue -= pPlot->getUpgradeTimeLeft(eHzLayer, NO_PLAYER);
		}
	}
	return iValue;
}
'''),
    ('B9 AI_updateWorkersNeededHere: a worked plot whose best build is additive needs a worker', 'CvCityAI.cpp',
     '''				else if (AI_getBestBuild(iI) != NO_BUILD)
				{
					iUnimprovedUnworkedPlotCount++;
				}
			}
			else if (!plotX->isBeingWorked())
''', '''				else if (AI_getBestBuild(iI) != NO_BUILD)
				{
					iUnimprovedUnworkedPlotCount++;
				}
			}
			else if (plotX->isBeingWorked() && plotX->isBuildAdditive(AI_getBestBuild(iI))) // ''' + TAG + ''': B.1.5
			{
				iUnimprovedWorkedPlotCount++;
			}
			else if (!plotX->isBeingWorked())
'''),
]

# =================================================================================================================
# CvWorkerService, CvSelectionGroup
# =================================================================================================================
SERVICE = [
    ('S1 ShouldImproveCity: a worked plot with an additive best build', 'CvWorkerService.cpp',
     '''		&& pLoopPlot->getImprovementType() == NO_IMPROVEMENT
		&& targetCity->AI_getBestBuildValue(plotIndex) > 0)''', '''		&& (pLoopPlot->getImprovementType() == NO_IMPROVEMENT || pLoopPlot->isBuildAdditive((BuildTypes)targetCity->AI_getBestBuild(plotIndex))) // ''' + TAG + '''
		&& targetCity->AI_getBestBuildValue(plotIndex) > 0)'''),
    ('S2 ImproveBonus: an improved plot whose resource no layer provides may get an additive provider (B.1.6)', 'CvWorkerService.cpp',
     '''		if (currentImprovementOnPlot != NO_IMPROVEMENT) continue;
''', '''		if (currentImprovementOnPlot != NO_IMPROVEMENT && !hzAdditiveProviderPossible(loopedPlot, unit->getTeam())) continue; // ''' + TAG + '''
'''),
    ('S3 ImproveBonus: on an improved plot only additive providers', 'CvWorkerService.cpp',
     '''			if (tempPlotBuild != NO_BUILD) {
''', '''			if (tempPlotBuild != NO_BUILD && (currentImprovementOnPlot == NO_IMPROVEMENT || loopedPlot->isBuildAdditive(tempPlotBuild))) { // ''' + TAG + '''
'''),
    ('S4 ImproveBonus helper', 'CvWorkerService.cpp',
     '''bool CvWorkerService::ShouldImproveCity(CvCity* targetCity)
{''', '''// ''' + TAG + ''': an improved plot whose resource no layer provides, and a provider that would go to a
// complementary place in this game (false for untagged XML or the option off: flag reads only).
static bool hzAdditiveProviderPossible(const CvPlot* pPlot, TeamTypes eTeam)
{
	const BonusTypes eBonus = pPlot->getNonObsoleteBonusType(eTeam);
	if (eBonus == NO_BONUS
	|| pPlot->getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(pPlot->getImprovementType()).isImprovementBonusTrade(eBonus)
	|| pPlot->hasComplementaryImprovement() && pPlot->isComplementaryBonusTrade(eBonus))
	{
		return false;
	}
	foreach_(const ImprovementTypes eProvider, GC.getBonusInfo(eBonus).getProvidedByImprovementTypes())
	{
		if (CvPlot::isComplementaryPlacement(eProvider))
		{
			return true;
		}
	}
	return false;
}

bool CvWorkerService::ShouldImproveCity(CvCity* targetCity)
{'''),
    ('S5 GetFastestBuildForImprovementType: "current improvement" on any layer', 'CvWorkerService.cpp',
     '''		if (player.canBuild(plot, eBuildType, false, false) || (includeCurrentImprovement && improvementType == currentImprovementOnPlot))
''', '''		if (player.canBuild(plot, eBuildType, false, false) || (includeCurrentImprovement && (improvementType == currentImprovementOnPlot || plot->hasComplementaryImprovement() && plot->hasImprovement(improvementType)))) // ''' + TAG + '''
'''),
    ('S6 groupBuild: safe automation lets an additive build pass; an AI group never destroys a complementary', 'CvSelectionGroup.cpp',
     '''			if (GET_PLAYER(getOwner()).isOption(PLAYEROPTION_SAFE_AUTOMATION))
			{
				if ((pPlot->getImprovementType() != NO_IMPROVEMENT) && (pPlot->getImprovementType() != GC.getIMPROVEMENT_CITY_RUINS()))
				{''', '''			if (pPlot->hasComplementaryImprovement() && pPlot->isBuildDestroyingComplementary(eBuild)) // ''' + TAG + ''': decision 11 Q2
			{
				return false;
			}
			if (GET_PLAYER(getOwner()).isOption(PLAYEROPTION_SAFE_AUTOMATION))
			{
				if ((pPlot->getImprovementType() != NO_IMPROVEMENT) && (pPlot->getImprovementType() != GC.getIMPROVEMENT_CITY_RUINS())
				&& !pPlot->isBuildAdditive(eBuild)) // ''' + TAG + ''': B.4
				{'''),
]

# =================================================================================================================
# CvUnitAI
# =================================================================================================================
UNIT = [
    ('U0 CvUnitAI.cpp: precomputed build lists (saving 2)', 'CvUnitAI.cpp',
     '''bool CvUnitAI::AI_bestCityBuild(const CvCity* pCity, CvPlot** ppBestPlot, BuildTypes* peBestBuild, const CvPlot* pIgnorePlot, const CvUnit* pUnit)
{''', '''// ''' + TAG + ''': ENGINE_MAP_AI C.4 saving 2 - the builds the two whole-map loops below look at, in ascending
// order (infos do not change after loading).
namespace
{
	const std::vector<BuildTypes>& hzBuildsWithImprovement(bool bIrrigationOnly)
	{
		static std::vector<BuildTypes> aeAll;
		static std::vector<BuildTypes> aeIrrigation;
		static bool bDone = false;
		if (!bDone)
		{
			for (int iJ = 0; iJ < GC.getNumBuildInfos(); iJ++)
			{
				const ImprovementTypes eImp = GC.getBuildInfo((BuildTypes)iJ).getImprovement();
				if (eImp != NO_IMPROVEMENT)
				{
					aeAll.push_back((BuildTypes)iJ);
					if (GC.getImprovementInfo(eImp).isCarriesIrrigation())
					{
						aeIrrigation.push_back((BuildTypes)iJ);
					}
				}
			}
			bDone = true;
		}
		return bIrrigationOnly ? aeIrrigation : aeAll;
	}
}

bool CvUnitAI::AI_bestCityBuild(const CvCity* pCity, CvPlot** ppBestPlot, BuildTypes* peBestBuild, const CvPlot* pIgnorePlot, const CvUnit* pUnit)
{'''),
    ('U1 AI_bestCityBuild: safe automation lets an additive best build pass (B.4)', 'CvUnitAI.cpp',
     '''				&& (!bSafeAutomation || pLoopPlot->getImprovementType() == NO_IMPROVEMENT || pLoopPlot->getImprovementType() == eRuins))
''', '''				&& (!bSafeAutomation || pLoopPlot->getImprovementType() == NO_IMPROVEMENT || pLoopPlot->getImprovementType() == eRuins
				|| pLoopPlot->isBuildAdditive(pCity->AI_getBestBuild(iI)))) // ''' + TAG + '''
'''),
    ('U2 AI_irrigateTerritory: additive irrigation beside a primary under safe automation; precomputed list', 'CvUnitAI.cpp',
     ('REGION', 'bool CvUnitAI::AI_irrigateTerritory()', 'bool CvUnitAI::AI_fortTerritory(bool bCanal, bool bAirbase)', [
         ('''	BuildTypes eBestBuild = NO_BUILD;
	CvPlot* pBestPlot = NULL;
	int iBestValue = 0;
''', '''	BuildTypes eBestBuild = NO_BUILD;
	CvPlot* pBestPlot = NULL;
	int iBestValue = 0;

	// ''' + TAG + ''': under safe automation a complementary irrigation build may go beside a primary (B.4)
	bool bHzAdditiveWells = false;
	if (bSafeAutomation)
	{
		foreach_(const BuildTypes eHzBuild, hzBuildsWithImprovement(true))
		{
			if (CvPlot::isComplementaryPlacement(GC.getBuildInfo(eHzBuild).getImprovement()))
			{
				bHzAdditiveWells = true;
				break;
			}
		}
	}
''', 1),
         ('''			if (eImprovement == NO_IMPROVEMENT
			|| (!bSafeAutomation || eImprovement == eRuins) && !GC.getImprovementInfo(eImprovement).isCarriesIrrigation())
			{''', '''			const bool bHzAdditiveOnly = bHzAdditiveWells && eImprovement != NO_IMPROVEMENT && eImprovement != eRuins
				&& !GC.getImprovementInfo(eImprovement).isCarriesIrrigation(); // ''' + TAG + '''
			if (eImprovement == NO_IMPROVEMENT
			|| (!bSafeAutomation || eImprovement == eRuins) && !GC.getImprovementInfo(eImprovement).isCarriesIrrigation()
			|| bHzAdditiveOnly)
			{''', 1),
         ('''					for (int iJ = 0; iJ < GC.getNumBuildInfos(); iJ++)
					{
						const BuildTypes eBuild = (BuildTypes)iJ;

						if (GC.getBuildInfo(eBuild).getImprovement() != NO_IMPROVEMENT
						&& GC.getImprovementInfo(GC.getBuildInfo(eBuild).getImprovement()).isCarriesIrrigation()
						&& canBuild(pLoopPlot, eBuild))''', '''					foreach_(const BuildTypes eBuild, hzBuildsWithImprovement(true)) // ''' + TAG + ''': saving 2, same order
					{
						if ((!bHzAdditiveOnly || pLoopPlot->isBuildAdditive(eBuild))
						&& canBuild(pLoopPlot, eBuild))''', 1),
     ])),
    ('U3 AI_improveBonus (sea): precomputed list; never a build that destroys a complementary (Q2)', 'CvUnitAI.cpp',
     '''						for (int iJ = 0; iJ < GC.getNumBuildInfos(); iJ++)
						{
							const BuildTypes eBuild = (BuildTypes)iJ;

							if (GC.getBuildInfo(eBuild).getImprovement() != NO_IMPROVEMENT)
							{
								const CvImprovementInfo& kImprovementX = GC.getImprovementInfo(GC.getBuildInfo(eBuild).getImprovement());
''', '''						foreach_(const BuildTypes eBuild, hzBuildsWithImprovement(false)) // ''' + TAG + ''': saving 2, same order
						{
							if (!pLoopPlot->hasComplementaryImprovement() || !pLoopPlot->isBuildDestroyingComplementary(eBuild)) // decision 11 Q2
							{
								const CvImprovementInfo& kImprovementX = GC.getImprovementInfo(GC.getBuildInfo(eBuild).getImprovement());
'''),
    ('U4 AI_pillageValue: the next revealed target layer plus a third of the layers behind it (B.7)', 'CvUnitAI.cpp',
     '''	const ImprovementTypes eImprovement = pPlot->getRevealedImprovementType(getTeam());

	if (eImprovement != NO_IMPROVEMENT)
	{
		if (pPlot->getWorkingCity() != NULL)''', '''	// ''' + TAG + ''': with remembered complementary layers, value the layer a pillage hits first
	const int iHzTargetLayer = pPlot->getRevealedPillageTargetLayer(getTeam());
	if (iHzTargetLayer > 0)
	{
		int iHzBehind = 0;
		for (int iHzLayer = iHzTargetLayer; iHzLayer >= 0; iHzLayer--)
		{
			const ImprovementTypes eHzLayer = pPlot->getRevealedImprovementInLayer(getTeam(), iHzLayer);
			if (eHzLayer == NO_IMPROVEMENT)
			{
				continue;
			}
			int iHzValue = 0;
			if (pPlot->getWorkingCity() != NULL)
			{
				iHzValue += 5 * pPlot->calculateImprovementYieldChange(eHzLayer, YIELD_FOOD, pPlot->getOwner());
				iHzValue += 4 * pPlot->calculateImprovementYieldChange(eHzLayer, YIELD_PRODUCTION, pPlot->getOwner());
				iHzValue += 3 * pPlot->calculateImprovementYieldChange(eHzLayer, YIELD_COMMERCE, pPlot->getOwner());
			}
			if (iHzLayer == iHzTargetLayer)
			{
				iHzValue += GC.getImprovementInfo(eHzLayer).getPillageGold();
				if (eNonObsoleteBonus != NO_BONUS && GC.getImprovementInfo(eHzLayer).isImprovementBonusTrade(eNonObsoleteBonus))
				{
					bool bHzOtherConnects = false;
					for (int iHzOther = 0; iHzOther < NUM_IMPROVEMENT_LAYERS; iHzOther++)
					{
						const ImprovementTypes eHzOther = pPlot->getRevealedImprovementInLayer(getTeam(), iHzOther);
						if (iHzOther != iHzLayer && eHzOther != NO_IMPROVEMENT && GC.getImprovementInfo(eHzOther).isImprovementBonusTrade(eNonObsoleteBonus))
						{
							bHzOtherConnects = true;
						}
					}
					if (!bHzOtherConnects)
					{
						iHzValue += pPlot->isConnectedToCapital() && pPlot->getPlotGroupConnectedBonus(pPlot->getOwner(), eNonObsoleteBonus) == 1 ? iBonusValue * 8 : iBonusValue * 4;
					}
				}
				iValue += iHzValue;
			}
			else
			{
				iHzBehind += iHzValue;
			}
		}
		return iValue + iHzBehind / 3;
	}
	const ImprovementTypes eImprovement = pPlot->getRevealedImprovementType(getTeam());

	if (eImprovement != NO_IMPROVEMENT)
	{
		if (pPlot->getWorkingCity() != NULL)'''),
]

# =================================================================================================================
# Python test API (CyPlot after core2's lines, CyCity)
# =================================================================================================================
PYTHON = [
    ('Y1 CyPlot.cpp: AI helpers for tests', 'CyPlot.cpp',
     '''int /*ImprovementTypes*/ CyPlot::pillageImprovement()
{
	return m_pPlot ? m_pPlot->pillageImprovement() : -1;
}
''', '''int /*ImprovementTypes*/ CyPlot::pillageImprovement()
{
	return m_pPlot ? m_pPlot->pillageImprovement() : -1;
}

// ''' + TAG + '''
bool CyPlot::isBuildAdditive(int /*BuildTypes*/ eBuild) const
{
	return m_pPlot && eBuild >= 0 && eBuild < GC.getNumBuildInfos() && m_pPlot->isBuildAdditive((BuildTypes)eBuild);
}

bool CyPlot::isBuildDestroyingComplementary(int /*BuildTypes*/ eBuild) const
{
	return m_pPlot && eBuild >= 0 && eBuild < GC.getNumBuildInfos() && m_pPlot->isBuildDestroyingComplementary((BuildTypes)eBuild);
}
'''),
    ('Y2 CyPlot.h', 'CyPlot.h',
     '''	int /*ImprovementTypes*/ pillageImprovement();
''', '''	int /*ImprovementTypes*/ pillageImprovement();
	bool isBuildAdditive(int /*BuildTypes*/ eBuild) const; // ''' + TAG + '''
	bool isBuildDestroyingComplementary(int /*BuildTypes*/ eBuild) const;
'''),
    ('Y3 plot loader', 'CvPythonPlotLoader.cpp',
     '''		.def("pillageImprovement", &CyPlot::pillageImprovement, "int () - TEST: downgrade the pillage target one step (CvPlot::pillageImprovement, no unit, no gold); returns the type hit, -1 = none")
''', '''		.def("pillageImprovement", &CyPlot::pillageImprovement, "int () - TEST: downgrade the pillage target one step (CvPlot::pillageImprovement, no unit, no gold); returns the type hit, -1 = none")
		.def("isBuildAdditive", &CyPlot::isBuildAdditive, "bool (int eBuild) - the build fills an empty complementary place and replaces nothing") // ''' + TAG + '''
		.def("isBuildDestroyingComplementary", &CyPlot::isBuildDestroyingComplementary, "bool (int eBuild) - a primary build that would remove a complementary improvement (rule G1)")
'''),
    ('Y4 CyCity.h', 'CyCity.h',
     '''	int AI_countBestBuilds(const CyArea& kArea) const;
''', '''	int AI_countBestBuilds(const CyArea& kArea) const;
	int AI_getBestBuild(int iIndex) const; // ''' + TAG + '''
	int AI_getBestBuildValue(int iIndex) const;
	int AI_getWorkersNeeded() const;
'''),
    ('Y5 CyCity.cpp', 'CyCity.cpp',
     '''int CyCity::AI_countBestBuilds(const CyArea& kArea) const
{''', '''// ''' + TAG + ''': the city's best build per city plot index (0 .. NUM_CITY_PLOTS - 1), for tests
int CyCity::AI_getBestBuild(int iIndex) const
{
	return m_pCity && iIndex >= 0 && iIndex < NUM_CITY_PLOTS ? (int)m_pCity->AI_getBestBuild(iIndex) : -1;
}

int CyCity::AI_getBestBuildValue(int iIndex) const
{
	return m_pCity && iIndex >= 0 && iIndex < NUM_CITY_PLOTS ? m_pCity->AI_getBestBuildValue(iIndex) : 0;
}

int CyCity::AI_getWorkersNeeded() const
{
	return m_pCity ? m_pCity->AI_getWorkersNeeded() : 0;
}

int CyCity::AI_countBestBuilds(const CyArea& kArea) const
{'''),
    ('Y6 city loader', 'CvPythonCityLoader.cpp',
     '''		.def("AI_countBestBuilds", &CyCity::AI_countBestBuilds, "int (CyArea* pArea)")
''', '''		.def("AI_countBestBuilds", &CyCity::AI_countBestBuilds, "int (CyArea* pArea)")
		.def("AI_getBestBuild", &CyCity::AI_getBestBuild, "int (int iCityPlotIndex) - TEST: the cached best build of that city plot, -1 none") // ''' + TAG + '''
		.def("AI_getBestBuildValue", &CyCity::AI_getBestBuildValue, "int (int iCityPlotIndex) - TEST: its value")
		.def("AI_getWorkersNeeded", &CyCity::AI_getWorkersNeeded, "int () - TEST: workers the city AI wants")
'''),
]

PATCHES = PLOT + CITY + SERVICE + UNIT + PYTHON


def apply_region(t, nl, spec):
    _, start, end, reps = spec
    start = start.replace('\n', nl)
    end = end.replace('\n', nl)
    n = t.count(start)
    if n != 1:
        return None, 'start marker found %d times' % n
    s = t.index(start)
    e = t.find(end, s + len(start))
    if e < 0:
        return None, 'end marker not found after the start'
    new = t[s:e]
    done = 0
    for old, rep, count in reps:
        o = old.replace('\n', nl)
        r = rep.replace('\n', nl)
        if r in new and (o not in r and new.count(o) == 0 or o in r and new.count(r) >= count):
            done += 1
            continue
        c = new.count(o)
        if c != count:
            return None, 'old-text %r found %d times in the region, expected %d' % (old[:60], c, count)
        new = new.replace(o, r)
    if done == len(reps):
        return t, 'already'
    if done:
        return None, 'partly applied'
    return t[:s] + new + t[e:], 'ok'


def run(patches, src, check):
    bad = 0
    texts = {}
    for p in patches:
        name, path, before = p[0], p[1], p[2]
        after = p[3] if len(p) > 3 else None
        if path not in texts:
            raw = io.open(os.path.join(src, path), encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        if isinstance(before, tuple):
            res, how = apply_region(t, nl, before)
            if res is None:
                print('!!! NOT APPLICABLE: %s (%s): %s' % (name, path, how))
                bad += 1
            elif how == 'already':
                print('applied already : %s (%s)' % (name, path))
            else:
                texts[path][0] = res
                texts[path][2] = True
                print('%s: %s (%s)' % ('applicable      ' if check else 'applied         ', name, path))
            continue
        b = before.replace('\n', nl)
        a = after.replace('\n', nl)
        if a in t:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        texts[path][0] = t.replace(b, a)
        texts[path][2] = True
        print('%s: %s (%s)' % ('applicable      ' if check else 'applied         ', name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not check:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(t)


def main():
    src = SRC
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    print('Sources: %s%s' % (src, '  (check only)' if CHECK else ''))
    run(PATCHES, src, CHECK)


if __name__ == '__main__':
    main()
