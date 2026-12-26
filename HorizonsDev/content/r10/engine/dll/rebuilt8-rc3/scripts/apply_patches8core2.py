# -*- coding: ascii -*-
"""Round 10 "Strata", step E2: core patch steps 5-9 of ENGINE_MAP_CORE.md section F (2026-11-16, agent r10-eng-core1).
Built as variant rebuilt8-e2.

Apply AFTER rebuilt7g (rounds 1-7 + apply_patches7g.py) + apply_patches8core1.py.  Composes with
apply_patches8probe.py in either order (no anchor of either script is changed by the other).

    python apply_patches8core2.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8core2.py --check --src=<copy>\\Sources    report only
    python apply_patches8core2.py --check                          report against engine\\c2c\\Sources (needs core1)

Two kinds of patch: (name, file, before, after) - the before-text must occur exactly once - and
(name, file, ('REGION', start, end, [(old, new, count), ...])) - inside the text from the unique start marker to the
first end marker after it, each old-text must occur exactly `count` times and is replaced (in order).  Either
kind fails loudly; nothing is written unless every patch applies.

Content (reasons, invariant list, deviations: HorizonsDev\\content\\r10\\ENGINE_CORE2_BUILD.md)
  5  rules: CvPlot::canPlaceInLayer / getPlacementRefusal (layer by type, family in place only upward, a free
     place, land use; G1 primary builds destroy conflicting complementaries); canBuild (layer test, unique range on
     every layer of the neighbours, decision 11 Q4: a build may not remove a feature a staying complementary needs);
     canHaveImprovement (upgrade keeps a bonus while ANY layer trades it; river side on every layer); upgrades per
     layer (canUpgradeImprovementInLayer, doComplementaryUpgrade, the popup); events; setImprovementType redirect.
  6  effects: yields (calculateYield, getYieldWithBuild, route deltas), bonus extraction, the zobrist predicate at all
     seven sites, plot-group update on an ANY-layer trade flip, irrigation, sight / see-from / detection MAX, defence
     SUM with bombard and the damage clamp, culture, health, happiness, property manipulators, GOM conditions,
     counters in setOwner / processArea, event triggers, discovery / depletion, features, animals, promotions,
     terrain damage, canals, vicinity bonus, worked-plot counts, culture distance, building prereqs, advanced start
     (G10), clearing of every layer where a tile is wiped (city founding, erase, nuke, global warming).
  7  pillage / sabotage / espionage / air bomb / ranged bomb / event destruction take the newest complementary
     first (guide rule 7).  NOT here: the marauder double downgrade and the global-improvement count (decision 13
     G12, separate labelled patches after parity) - the marauder branch keeps its second downgrade, on the same layer.
  8  texts: plot hover lists the known layers, Civilopedia / hover of an improvement names its layer and marks,
     build help says what a build keeps, replaces, destroys or why it is refused, pillage / event / espionage
     help name the real target; route help per layer.
  9  Python: CyPlot getPillageImprovementType, canPlaceImprovement, getPlacementRefusal, isComplementaryPlacement,
     validateLayers (one plot) and validateMapLayers (the risk-1 recount: plot-group bonus counts and zobrist hashes,
     area / player improvement counts, plot yield caches, defence clamp, layer packing and mark caches; with
     bSight also the sight counts by removing and re-adding every sight source).
rc2 (decision 24 item 2): the Q4 guard also protects the PRIMARY against a COMPLEMENTARY build that would remove the
feature the primary requires (isLayerRequiredFeatureRemoved, canBuild, build help); the hover names a primary upgrade
that waits because it would remove a complementary (decision 22 D2, TXT_KEY_STRATA_UPGRADE_WAITS).
Without a complementary improvement on the map every changed function computes what rebuilt7g computes; the few
places where the option-off code path is not literally the old text are listed in ENGINE_CORE2_BUILD.md section 3.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 "Strata" (rebuilt8, core E2)'
TAG1 = 'Horizons round 10 "Strata" (rebuilt8, core E1)'

# =================================================================================================================
# CvPlot.h - second block, after core1's block
# =================================================================================================================
PLOT_H = [
    ('H1 CvPlot.h: core2 declarations after the core1 block', 'CvPlot.h',
     '''	// ''' + TAG1 + ''': end of block
''', '''	// ''' + TAG1 + ''': end of block

	// ''' + TAG + ''': rules, effects, pillage, validator.  Functions only, no data member.
public:
	bool hasComplementaryImprovement() const { return m_aeCompImprovement[0] != NO_IMPROVEMENT; }
	static bool isComplementaryPlacement(ImprovementTypes eImprovement);	// tagged bSecondaryLayer and the option on
	static bool isLandUseConflict(ImprovementTypes eA, ImprovementTypes eB);
	static bool isImprovementUpgradeReachable(ImprovementTypes eFrom, ImprovementTypes eTo);
	// Layer a type would go to (0 primary, 1.. complementary; NUM_IMPROVEMENT_LAYERS = no free place) and the type it
	// replaces; false if the tile rules refuse it (capacity and land use only when !bTestVisible).
	bool canPlaceInLayer(ImprovementTypes eNew, bool bTestVisible, int* piLayer = NULL, ImprovementTypes* peReplaced = NULL, bool bUpgrade = false) const;
	int getPlacementRefusal(ImprovementTypes eNew, ImprovementTypes* peBlocker = NULL) const;	// 0 ok, 1 duplicate, 2 downgrade, 3 no free place, 4 land use
	bool canUpgradeImprovementInLayer(int iLayer, ImprovementTypes eTarget, TeamTypes eTeam) const;
	void removeConflictingComplementaries(ImprovementTypes ePrimary);
	void removeInvalidComplementaries(bool bFeatureOnly);
	bool isComplementaryBonusTrade(BonusTypes eBonus) const;
	int getLayerSeeFrom() const;
	bool getLayerDefense(bool bRevealed, int& iDefense) const;	// false if no layer (as known) stands there
	int getLayerDefenseModifier() const;
	int getBombardableLayer() const;
	int getPillageTargetLayer() const;
	ImprovementTypes getPillageTarget() const;
	ImprovementTypes pillageImprovement();
	void pillageImprovementInLayer(int iLayer);
	int getAirBombTargetLayer() const;
	int getDestructibleTargetLayer() const;
	ImprovementTypes getEventRemovalTarget(EventTypes eEvent) const;
	bool isLayerRequiredFeatureRemoved(BuildTypes eBuild, ImprovementTypes* peNeeds = NULL) const;	// decision 11 Q4
	CvString validateLayers() const;
	static CvString validateMapLayers(bool bSight);
protected:
	int placementCheck(ImprovementTypes eNew, bool bTestVisible, bool bUpgrade, int* piLayer, ImprovementTypes* peReplaced, ImprovementTypes* peBlocker) const;
	void doComplementaryUpgrade(int iLayer);
	int getLayerBonusDiscoverRand(BonusTypes eBonus) const;
	ImprovementTypes getDepletingLayerImprovement(BonusTypes eBonus) const;
	// ''' + TAG + ''': end of block
'''),
]

# =================================================================================================================
# CvPlot.cpp - new functions (after core1's functions)
# =================================================================================================================
PLOT_FUNCS = r'''
// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': rules, effects, pillage, validator.  HorizonsDev\content\r10\ENGINE_CORE2_BUILD.md
// ---------------------------------------------------------------------------------------------------------------
namespace
{
	enum { HZ_PLACE_OK = 0, HZ_PLACE_DUPLICATE = 1, HZ_PLACE_DOWNGRADE = 2, HZ_PLACE_NO_ROOM = 3, HZ_PLACE_LAND_USE = 4 };
}

bool CvPlot::isComplementaryPlacement(ImprovementTypes eImprovement)
{
	return eImprovement > NO_IMPROVEMENT && GC.getImprovementInfo(eImprovement).isSecondaryLayer()
		&& GC.getGame().isOption(GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS);
}

bool CvPlot::isLandUseConflict(ImprovementTypes eA, ImprovementTypes eB)
{
	if (eA <= NO_IMPROVEMENT || eB <= NO_IMPROVEMENT)
	{
		return false;
	}
	const CvImprovementInfo& kA = GC.getImprovementInfo(eA);
	const CvImprovementInfo& kB = GC.getImprovementInfo(eB);
	return (kA.getLandUseMarks() & kB.getRefusedLandUseMarks()) != 0 || (kB.getLandUseMarks() & kA.getRefusedLandUseMarks()) != 0;
}

// eTo is reached from eFrom by upgrade edges (ImprovementUpgrade, AlternativeImprovementUpgradeTypes): "no downgrade by building"
bool CvPlot::isImprovementUpgradeReachable(ImprovementTypes eFrom, ImprovementTypes eTo)
{
	if (eFrom <= NO_IMPROVEMENT || eTo <= NO_IMPROVEMENT)
	{
		return false;
	}
	std::vector<int> aiFrontier(1, (int)eFrom);
	std::vector<int> aiSeen(1, (int)eFrom);
	for (int iStep = 0; iStep < 16 && !aiFrontier.empty(); iStep++)
	{
		std::vector<int> aiNext;
		for (int i = 0, num = (int)aiFrontier.size(); i < num; i++)
		{
			const CvImprovementInfo& kInfo = GC.getImprovementInfo((ImprovementTypes)aiFrontier[i]);
			for (int iEdge = -1; iEdge < kInfo.getNumAlternativeImprovementUpgradeTypes(); iEdge++)
			{
				const int iTarget = iEdge < 0 ? (int)kInfo.getImprovementUpgrade() : kInfo.getAlternativeImprovementUpgradeType(iEdge);
				if (iTarget == eTo)
				{
					return true;
				}
				if (iTarget > NO_IMPROVEMENT && algo::none_of_equal(aiSeen, iTarget))
				{
					aiSeen.push_back(iTarget);
					aiNext.push_back(iTarget);
				}
			}
		}
		aiFrontier.swap(aiNext);
	}
	return false;
}

int CvPlot::placementCheck(ImprovementTypes eNew, bool bTestVisible, bool bUpgrade, int* piLayer, ImprovementTypes* peReplaced, ImprovementTypes* peBlocker) const
{
	if (piLayer) *piLayer = 0;
	if (peReplaced) *peReplaced = getImprovementType();
	if (peBlocker) *peBlocker = NO_IMPROVEMENT;
	if (eNew <= NO_IMPROVEMENT)
	{
		return HZ_PLACE_OK;
	}
	if (!isComplementaryPlacement(eNew))
	{
		// The primary place, exactly as rebuilt7g: only the same improvement again is refused.  Rule G1: a primary
		// build destroys the complementaries it conflicts with; an automatic UPGRADE that would do so waits.
		if (getImprovementType() == eNew)
		{
			return HZ_PLACE_DUPLICATE;
		}
		if (bUpgrade && hasComplementaryImprovement())
		{
			for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
			{
				if (isLandUseConflict(eNew, getImprovementInLayer(iLayer)))
				{
					if (peBlocker) *peBlocker = getImprovementInLayer(iLayer);
					return HZ_PLACE_LAND_USE;
				}
			}
		}
		return HZ_PLACE_OK;
	}
	if (peReplaced) *peReplaced = NO_IMPROVEMENT;
	if (hasImprovement(eNew))
	{
		return HZ_PLACE_DUPLICATE;
	}
	const int iFamily = GC.getImprovementInfo(eNew).getLayerFamily();
	int iLayer = -1;
	for (int iSlotLayer = 1; iSlotLayer < NUM_IMPROVEMENT_LAYERS; iSlotLayer++)
	{
		const ImprovementTypes eSlot = getImprovementInLayer(iSlotLayer);
		if (eSlot != NO_IMPROVEMENT && GC.getImprovementInfo(eSlot).getLayerFamily() == iFamily)
		{
			iLayer = iSlotLayer;
			break;
		}
	}
	if (iLayer > 0)
	{
		if (peReplaced) *peReplaced = getImprovementInLayer(iLayer);
		if (!bUpgrade && !isImprovementUpgradeReachable(getImprovementInLayer(iLayer), eNew))
		{
			if (piLayer) *piLayer = iLayer;
			if (peBlocker) *peBlocker = getImprovementInLayer(iLayer);
			return HZ_PLACE_DOWNGRADE;
		}
	}
	else
	{
		iLayer = 1 + getNumComplementaryImprovements();
		if (iLayer >= NUM_IMPROVEMENT_LAYERS)
		{
			if (piLayer) *piLayer = NUM_IMPROVEMENT_LAYERS;
			if (!bTestVisible)
			{
				return HZ_PLACE_NO_ROOM;
			}
		}
	}
	if (piLayer) *piLayer = iLayer;
	if (!bTestVisible)
	{
		for (int iOther = 0; iOther < NUM_IMPROVEMENT_LAYERS; iOther++)
		{
			if (iOther != iLayer && isLandUseConflict(eNew, getImprovementInLayer(iOther)))
			{
				if (peBlocker) *peBlocker = getImprovementInLayer(iOther);
				return HZ_PLACE_LAND_USE;
			}
		}
	}
	return HZ_PLACE_OK;
}

bool CvPlot::canPlaceInLayer(ImprovementTypes eNew, bool bTestVisible, int* piLayer, ImprovementTypes* peReplaced, bool bUpgrade) const
{
	return placementCheck(eNew, bTestVisible, bUpgrade, piLayer, peReplaced, NULL) == HZ_PLACE_OK;
}

int CvPlot::getPlacementRefusal(ImprovementTypes eNew, ImprovementTypes* peBlocker) const
{
	return placementCheck(eNew, false, false, NULL, NULL, peBlocker);
}

// The upgrade test of a layer: the target's own rules (canHaveImprovement with the upgrade check), the target's
// layer, family and land use; for a complementary layer also "the upgrade keeps the bonus while no other layer has it".
bool CvPlot::canUpgradeImprovementInLayer(int iLayer, ImprovementTypes eTarget, TeamTypes eTeam) const
{
	if (!canHaveImprovement(eTarget, eTeam, false, true))
	{
		return false;
	}
	if (iLayer <= 0)
	{
		if (eTarget <= NO_IMPROVEMENT || !hasComplementaryImprovement() && !GC.getImprovementInfo(eTarget).isSecondaryLayer())
		{
			return true; // rebuilt7g
		}
		if (isComplementaryPlacement(eTarget))
		{
			return false; // cross-layer upgrade of a primary: ignored with the option on
		}
		for (int iOther = 1; iOther < NUM_IMPROVEMENT_LAYERS; iOther++)
		{
			if (isLandUseConflict(eTarget, getImprovementInLayer(iOther)))
			{
				return false;
			}
		}
		return true;
	}
	const ImprovementTypes eCurrent = getImprovementInLayer(iLayer);
	if (eTarget <= NO_IMPROVEMENT || eCurrent == NO_IMPROVEMENT || !isComplementaryPlacement(eTarget) || hasImprovement(eTarget))
	{
		return false;
	}
	for (int iOther = 0; iOther < NUM_IMPROVEMENT_LAYERS; iOther++)
	{
		if (iOther != iLayer && isLandUseConflict(eTarget, getImprovementInLayer(iOther)))
		{
			return false;
		}
	}
	const BonusTypes eBonus = getBonusType(eTeam);
	if (eBonus != NO_BONUS && GC.getImprovementInfo(eCurrent).isImprovementBonusTrade(eBonus) && !GC.getImprovementInfo(eTarget).isImprovementBonusTrade(eBonus))
	{
		for (int iOther = 0; iOther < NUM_IMPROVEMENT_LAYERS; iOther++)
		{
			const ImprovementTypes eOther = getImprovementInLayer(iOther);
			if (iOther != iLayer && eOther != NO_IMPROVEMENT && GC.getImprovementInfo(eOther).isImprovementBonusTrade(eBonus))
			{
				return true;
			}
		}
		return false;
	}
	return true;
}

void CvPlot::removeConflictingComplementaries(ImprovementTypes ePrimary)
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer > 0; iLayer--)
	{
		if (isLandUseConflict(ePrimary, getImprovementInLayer(iLayer)))
		{
			changeImprovementInLayer(iLayer, NO_IMPROVEMENT);
		}
	}
}

// After a feature, bonus or terrain change: complementary layers that may no longer stand go (newest first).
void CvPlot::removeInvalidComplementaries(bool bFeatureOnly)
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer > 0; iLayer--)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer == NO_IMPROVEMENT)
		{
			continue;
		}
		if (bFeatureOnly ? (getFeatureType() == NO_FEATURE && GC.getImprovementInfo(eLayer).isRequiresFeature()) : !canHaveImprovement(eLayer, getTeam()))
		{
			changeImprovementInLayer(iLayer, NO_IMPROVEMENT);
		}
	}
}

bool CvPlot::isComplementaryBonusTrade(BonusTypes eBonus) const
{
	for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer == NO_IMPROVEMENT)
		{
			break;
		}
		if (GC.getImprovementInfo(eLayer).isImprovementBonusTrade(eBonus))
		{
			return true;
		}
	}
	return false;
}

// Best see-from of the layers (G2); with the primary alone its own value, as rebuilt7g.
int CvPlot::getLayerSeeFrom() const
{
	int iBest = 0;
	bool bAny = false;
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT)
		{
			const int iValue = GC.getImprovementInfo(eLayer).getSeeFrom();
			if (!bAny || iValue > iBest)
			{
				iBest = iValue;
			}
			bAny = true;
		}
	}
	return iBest;
}

// Sum of the layers' defence modifiers (G2); bRevealed: as the active team knows the tile (help texts).
bool CvPlot::getLayerDefense(bool bRevealed, int& iDefense) const
{
	iDefense = 0;
	bool bAny = false;
	const TeamTypes eActive = GC.getGame().getActiveTeam();
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = bRevealed ? getRevealedImprovementInLayer(eActive, iLayer) : getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT)
		{
			iDefense += GC.getImprovementInfo(eLayer).getDefenseModifier();
			bAny = true;
		}
	}
	return bAny;
}

int CvPlot::getLayerDefenseModifier() const
{
	int iDefense = 0;
	getLayerDefense(false, iDefense);
	return iDefense;
}

int CvPlot::getBombardableLayer() const
{
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).isBombardable())
		{
			return iLayer;
		}
	}
	return 0;
}

// Guide rule 7: the newest complementary (highest occupied slot), then the other, then the primary; -1 = none.
int CvPlot::getPillageTargetLayer() const
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer >= 0; iLayer--)
	{
		if (getImprovementInLayer(iLayer) != NO_IMPROVEMENT)
		{
			return iLayer;
		}
	}
	return -1;
}

ImprovementTypes CvPlot::getPillageTarget() const
{
	const int iLayer = getPillageTargetLayer();
	return iLayer < 0 ? NO_IMPROVEMENT : getImprovementInLayer(iLayer);
}

ImprovementTypes CvPlot::pillageImprovement()
{
	const int iLayer = getPillageTargetLayer();
	if (iLayer < 0)
	{
		return NO_IMPROVEMENT;
	}
	const ImprovementTypes eTarget = getImprovementInLayer(iLayer);
	pillageImprovementInLayer(iLayer);
	return eTarget;
}

// Downgrade one layer along its pillage chain.  Layer 0: the rebuilt7g statement (a cross-layer pillage target, a
// complementary type, empties the primary instead of filling a complementary place).  A complementary layer whose
// pillage target is not a complementary type, or already stands on the tile, is emptied.
void CvPlot::pillageImprovementInLayer(int iLayer)
{
	if (iLayer == 0)
	{
		ImprovementTypes eTo = GC.getImprovementInfo(getImprovementType()).getImprovementPillage();
		if (eTo != NO_IMPROVEMENT && isComplementaryPlacement(eTo))
		{
			eTo = NO_IMPROVEMENT;
		}
		setImprovementType(eTo);
		return;
	}
	const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
	if (eLayer == NO_IMPROVEMENT)
	{
		return;
	}
	ImprovementTypes eTo = GC.getImprovementInfo(eLayer).getImprovementPillage();
	if (eTo != NO_IMPROVEMENT && (!GC.getImprovementInfo(eTo).isSecondaryLayer() || hasImprovement(eTo)))
	{
		eTo = NO_IMPROVEMENT;
	}
	changeImprovementInLayer(iLayer, eTo);
}

// Air bombs and ranged bombs: the newest complementary that can be destroyed (AirBombDefense > -1), else the primary.
int CvPlot::getAirBombTargetLayer() const
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer > 0; iLayer--)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).getAirBombDefense() > -1)
		{
			return iLayer;
		}
	}
	return 0;
}

// Event destruction: as getAirBombTargetLayer, but -1 when nothing on the tile can be destroyed.
int CvPlot::getDestructibleTargetLayer() const
{
	const int iLayer = getAirBombTargetLayer();
	if (iLayer > 0)
	{
		return iLayer;
	}
	return m_eImprovementType > -1 && GC.getImprovementInfo(getImprovementType()).getAirBombDefense() > -1 ? 0 : -1;
}

// G7: an event that removes an improvement takes its own improvement if it stands here, else the pillage target.
ImprovementTypes CvPlot::getEventRemovalTarget(EventTypes eEvent) const
{
	const ImprovementTypes eOwn = (ImprovementTypes)GC.getEventInfo(eEvent).getImprovement();
	if (eOwn != NO_IMPROVEMENT && hasImprovement(eOwn))
	{
		return eOwn;
	}
	return getPillageTarget();
}

// Decision 11 Q4: a build that removes the feature a STAYING complementary improvement requires is illegal.
// Decision 24 item 2 (rc2): a build of a COMPLEMENTARY Type may not remove the feature the PRIMARY requires either
// (a Windmill on a Lumberjack's forest hill); a primary build that replaces the primary is as before.  The primary
// test exists only for a type placed as complementary, so not with the option off nor without tagged Types.
bool CvPlot::isLayerRequiredFeatureRemoved(BuildTypes eBuild, ImprovementTypes* peNeeds) const
{
	if (getFeatureType() == NO_FEATURE || !GC.getBuildInfo(eBuild).isFeatureRemove(getFeatureType()))
	{
		return false;
	}
	const ImprovementTypes eBuilt = GC.getBuildInfo(eBuild).getImprovement();
	const bool bComplementaryBuild = eBuilt != NO_IMPROVEMENT && isComplementaryPlacement(eBuilt);
	if (!hasComplementaryImprovement() && !bComplementaryBuild)
	{
		return false;
	}
	if (bComplementaryBuild && getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementType()).isRequiresFeature())
	{
		if (peNeeds) *peNeeds = getImprovementType();
		return true;
	}
	int iReplacedLayer = -1;
	if (eBuilt != NO_IMPROVEMENT)
	{
		canPlaceInLayer(eBuilt, true, &iReplacedLayer);
	}
	for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer == NO_IMPROVEMENT || iLayer == iReplacedLayer
		|| iReplacedLayer == 0 && isLandUseConflict(eBuilt, eLayer)) // destroyed by the build anyway (G1)
		{
			continue;
		}
		if (GC.getImprovementInfo(eLayer).isRequiresFeature())
		{
			if (peNeeds) *peNeeds = eLayer;
			return true;
		}
	}
	return false;
}

int CvPlot::getLayerBonusDiscoverRand(BonusTypes eBonus) const
{
	int iBest = 0;
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT)
		{
			const int iOdds = GC.getImprovementInfo(eLayer).getImprovementBonusDiscoverRand(eBonus);
			if (iOdds > 0 && (iBest <= 0 || iOdds < iBest))
			{
				iBest = iOdds; // smallest 1-in-N = best chance
			}
		}
	}
	return iBest;
}

// The trading layer whose depletion odds come first (smallest positive 1-in-N); NO_IMPROVEMENT if no layer trades.
ImprovementTypes CvPlot::getDepletingLayerImprovement(BonusTypes eBonus) const
{
	ImprovementTypes eBest = NO_IMPROVEMENT;
	int iBest = 0;
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).isImprovementBonusTrade(eBonus))
		{
			const int iOdds = GC.getImprovementInfo(eLayer).getImprovementBonusDepletionRand(eBonus);
			if (eBest == NO_IMPROVEMENT || iOdds > 0 && (iBest < 1 || iOdds < iBest))
			{
				eBest = eLayer;
				iBest = iOdds;
			}
		}
	}
	return eBest;
}

// Upgrade timer of a complementary layer (doImprovementUpgrade for the primary is unchanged).  The AI takes the main
// upgrade when it is valid, else the first valid alternative (the AI paper may refine this); a human with several
// choices gets the popup, whose answer comes back through upgradePlot -> setImprovementType -> placeImprovement.
void CvPlot::doComplementaryUpgrade(int iLayer)
{
	const ImprovementTypes eType = getImprovementInLayer(iLayer);
	if (iLayer < 1 || eType == NO_IMPROVEMENT)
	{
		return;
	}
	const int iSlot = iLayer - 1;
	const TeamTypes eTeam = GET_PLAYER(getOwner()).getTeam();
	const int iRound = GET_TEAM(eTeam).getLastRoundOfValidImprovementCacheUpdate();
	if (iRound == m_aiCompUpgradeCacheRound[iSlot])
	{
		return;
	}
	const CvImprovementInfo& kInfo = GC.getImprovementInfo(eType);
	ImprovementTypes eUpgrade = NO_IMPROVEMENT;
	int iHash = 512;
	int iChoices = 0;
	for (int iEdge = -1; iEdge < kInfo.getNumAlternativeImprovementUpgradeTypes(); iEdge++)
	{
		const ImprovementTypes eX = iEdge < 0 ? kInfo.getImprovementUpgrade() : (ImprovementTypes)kInfo.getAlternativeImprovementUpgradeType(iEdge);
		if (eX != NO_IMPROVEMENT && canUpgradeImprovementInLayer(iLayer, eX, eTeam))
		{
			if (eUpgrade == NO_IMPROVEMENT)
			{
				eUpgrade = eX;
			}
			iHash *= -2;
			iHash += eX;
			iChoices++;
		}
	}
	if (iChoices == 0)
	{
		m_aiCompUpgradeCacheRound[iSlot] = iRound;
		return;
	}
	const int iTime = 100 * GC.getGame().getImprovementUpgradeTime(eType);
	if (getLayerUpgradeProgress(iLayer) < iTime
	&& (
			!kInfo.isUpgradeRequiresFortify()
		||
			algo::any_of(units(), CvUnit::fn::getFortifyTurns() > 0 && CvUnit::fn::getTeam() == eTeam && CvUnit::fn::canDefend())
		)
	) changeLayerUpgradeProgress(iLayer, GET_PLAYER(getOwner()).getImprovementUpgradeProgressRate(eType));

	if (getLayerUpgradeProgress(iLayer) >= iTime)
	{
		m_aiCompUpgradeCacheRound[iSlot] = iRound;
		if (iHash == m_aiCompUpgradeHash[iSlot])
		{
			return;
		}
		m_aiCompUpgradeHash[iSlot] = iHash;
		if (iChoices > 1 && GET_PLAYER(getOwner()).isHumanPlayer())
		{
			GET_PLAYER(getOwner()).upgradePlotPopup(eType, getX(), getY());
		}
		else
		{
			changeImprovementInLayer(iLayer, eUpgrade);
		}
	}
}

// ---------------------------------------------------------------------------------------------------------------
// Validator (risk 1 of ENGINE_MAP_CORE F): recounts what the game keeps by difference and lists every mismatch.
// For the bench; nothing in the game calls it.
// ---------------------------------------------------------------------------------------------------------------
CvString CvPlot::validateLayers() const
{
	CvString szOut;
	for (int iSlot = 0; iSlot + 1 < MAX_COMPLEMENTARY_IMPROVEMENTS; iSlot++)
	{
		if (m_aeCompImprovement[iSlot] == NO_IMPROVEMENT && m_aeCompImprovement[iSlot + 1] != NO_IMPROVEMENT)
		{
			szOut += CvString::format("MISMATCH plot %d,%d packing: slot %d empty below an occupied slot\n", getX(), getY(), iSlot);
		}
	}
	for (int iA = 0; iA < NUM_IMPROVEMENT_LAYERS; iA++)
	{
		const ImprovementTypes eA = getImprovementInLayer(iA);
		if (eA == NO_IMPROVEMENT)
		{
			continue;
		}
		if (iA > 0 && !GC.getImprovementInfo(eA).isSecondaryLayer())
		{
			szOut += CvString::format("NOTE plot %d,%d layer %d holds the primary type %s (debug writer)\n", getX(), getY(), iA, GC.getImprovementInfo(eA).getType());
		}
		for (int iB = iA + 1; iB < NUM_IMPROVEMENT_LAYERS; iB++)
		{
			if (getImprovementInLayer(iB) == eA)
			{
				szOut += CvString::format("MISMATCH plot %d,%d duplicate %s in layers %d and %d\n", getX(), getY(), GC.getImprovementInfo(eA).getType(), iA, iB);
			}
		}
	}
	{
		unsigned int uiMarks = 0;
		unsigned int uiRefusals = 0;
		for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
		{
			const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
			if (eLayer != NO_IMPROVEMENT)
			{
				uiMarks |= GC.getImprovementInfo(eLayer).getLandUseMarks();
				uiRefusals |= GC.getImprovementInfo(eLayer).getRefusedLandUseMarks();
			}
		}
		if (uiMarks != m_uiLayerMarks || uiRefusals != m_uiLayerRefusals)
		{
			szOut += CvString::format("MISMATCH plot %d,%d mark cache 0x%x/0x%x, recount 0x%x/0x%x\n", getX(), getY(), m_uiLayerMarks, m_uiLayerRefusals, uiMarks, uiRefusals);
		}
	}
	for (int iYield = 0; iYield < NUM_YIELD_TYPES; iYield++)
	{
		const int iFresh = calculateYield((YieldTypes)iYield, false);
		if (getYield((YieldTypes)iYield) != iFresh)
		{
			szOut += CvString::format("MISMATCH plot %d,%d yield %d cached %d, recount %d\n", getX(), getY(), iYield, getYield((YieldTypes)iYield), iFresh);
		}
	}
	if (hasComplementaryImprovement())
	{
		const int iCap = std::max(0, getLayerDefenseModifier());
		if (getDefenseDamage() > iCap)
		{
			szOut += CvString::format("MISMATCH plot %d,%d defence damage %d above the summed cap %d\n", getX(), getY(), getDefenseDamage(), iCap);
		}
	}
	return szOut;
}

CvString CvPlot::validateMapLayers(bool bSight)
{
	PROFILE_EXTRA_FUNC();
	CvString szOut;
	int iMismatches = 0;
	const int iNumImp = GC.getNumImprovementInfos();
	const int iNumBonus = GC.getNumBonusInfos();
	CvMap& kMap = GC.getMap();

	std::map<const CvArea*, std::vector<int> > areaCounts;
	std::vector<std::vector<int> > playerCounts(MAX_PLAYERS, std::vector<int>(iNumImp, 0));
	std::map<const CvPlotGroup*, std::vector<int> > groupBonuses;
	std::map<const CvPlotGroup*, std::pair<int, int> > groupHashes; // (resourceNodesHash, allNodesHash)
	int iWithLayers = 0;

	for (int iI = 0; iI < kMap.numPlots(); iI++)
	{
		const CvPlot* pPlot = kMap.plotByIndex(iI);
		if (pPlot->hasComplementaryImprovement())
		{
			iWithLayers++;
		}
		const CvString szPlot = pPlot->validateLayers();
		if (!szPlot.empty())
		{
			szOut += szPlot;
			iMismatches++;
		}
		for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
		{
			const ImprovementTypes eLayer = pPlot->getImprovementInLayer(iLayer);
			if (eLayer == NO_IMPROVEMENT)
			{
				continue;
			}
			if (pPlot->area() != NULL)
			{
				std::vector<int>& v = areaCounts[pPlot->area()];
				if (v.empty()) v.resize(iNumImp, 0);
				v[eLayer]++;
			}
			if (pPlot->isOwned())
			{
				playerCounts[pPlot->getOwner()][eLayer]++;
			}
		}
		for (int iP = 0; iP < MAX_PLAYERS; iP++)
		{
			const CvPlotGroup* pGroup = GET_PLAYER((PlayerTypes)iP).isAlive() ? pPlot->getPlotGroup((PlayerTypes)iP) : NULL;
			if (pGroup == NULL)
			{
				continue;
			}
			std::pair<int, int>& hash = groupHashes[pGroup];
			hash.second ^= pPlot->getZobristContribution();
			if (pPlot->isCity() || pPlot->hasAnyImprovement() && pPlot->getBonusType() != NO_BONUS)
			{
				hash.first ^= pPlot->getZobristContribution();
			}
			std::vector<int>& v = groupBonuses[pGroup];
			if (v.empty()) v.resize(iNumBonus, 0);
			if (pPlot->getOwner() != iP)
			{
				continue;
			}
			// the contributions of CvPlot::updatePlotGroupBonus(true)
			const CvCity* pCity = pPlot->getPlotCity();
			if (pCity != NULL)
			{
				for (int iB = 0; iB < iNumBonus; iB++)
				{
					if (!GET_TEAM(pPlot->getTeam()).isBonusObsolete((BonusTypes)iB))
					{
						v[iB] += pCity->getFreeBonus((BonusTypes)iB);
					}
				}
				if (pCity->isCapital())
				{
					for (int iB = 0; iB < iNumBonus; iB++)
					{
						v[iB] += GET_PLAYER((PlayerTypes)iP).getBonusImport((BonusTypes)iB) - GET_PLAYER((PlayerTypes)iP).getBonusExport((BonusTypes)iB);
					}
				}
			}
			if (pPlot->isBonusExtracted())
			{
				v[pPlot->getBonusType()]++;
			}
		}
	}
	foreach_(const CvArea* pArea, kMap.areas())
	{
		std::map<const CvArea*, std::vector<int> >::const_iterator it = areaCounts.find(pArea);
		for (int iE = 0; iE < iNumImp; iE++)
		{
			const int iCount = it == areaCounts.end() ? 0 : it->second[iE];
			if (pArea->getNumImprovements((ImprovementTypes)iE) != iCount)
			{
				szOut += CvString::format("MISMATCH area %d %s count %d, recount %d\n", pArea->getID(), GC.getImprovementInfo((ImprovementTypes)iE).getType(), pArea->getNumImprovements((ImprovementTypes)iE), iCount);
				iMismatches++;
			}
		}
	}
	for (int iP = 0; iP < MAX_PLAYERS; iP++)
	{
		if (!GET_PLAYER((PlayerTypes)iP).isAlive())
		{
			continue;
		}
		for (int iE = 0; iE < iNumImp; iE++)
		{
			if (GET_PLAYER((PlayerTypes)iP).getImprovementCount((ImprovementTypes)iE) != playerCounts[iP][iE])
			{
				szOut += CvString::format("MISMATCH player %d %s count %d, recount %d\n", iP, GC.getImprovementInfo((ImprovementTypes)iE).getType(), GET_PLAYER((PlayerTypes)iP).getImprovementCount((ImprovementTypes)iE), playerCounts[iP][iE]);
				iMismatches++;
			}
		}
	}
	for (std::map<const CvPlotGroup*, std::vector<int> >::const_iterator it = groupBonuses.begin(); it != groupBonuses.end(); ++it)
	{
		const CvPlotGroup* pGroup = it->first;
		for (int iB = 0; iB < iNumBonus; iB++)
		{
			if (pGroup->getNumBonuses((BonusTypes)iB) != it->second[iB])
			{
				szOut += CvString::format("MISMATCH plot group %d of player %d %s count %d, recount %d\n", pGroup->getID(), (int)pGroup->getOwner(), GC.getBonusInfo((BonusTypes)iB).getType(), pGroup->getNumBonuses((BonusTypes)iB), it->second[iB]);
				iMismatches++;
			}
		}
		const std::pair<int, int>& hash = groupHashes[pGroup];
		if (pGroup->m_zobristHashes.resourceNodesHash != hash.first || pGroup->m_zobristHashes.allNodesHash != hash.second)
		{
			szOut += CvString::format("MISMATCH plot group %d of player %d zobrist %d/%d, recount %d/%d\n", pGroup->getID(), (int)pGroup->getOwner(), pGroup->m_zobristHashes.resourceNodesHash, pGroup->m_zobristHashes.allNodesHash, hash.first, hash.second);
			iMismatches++;
		}
	}
	if (bSight)
	{
		// Remove every sight source; a consistent map is then blind everywhere.  Then add them back: the counts must be
		// the ones before.  (Changes the state only where it was already inconsistent.)
		std::vector<short> aiBefore(kMap.numPlots() * MAX_TEAMS);
		for (int iI = 0; iI < kMap.numPlots(); iI++)
		{
			for (int iT = 0; iT < MAX_TEAMS; iT++)
			{
				aiBefore[iI * MAX_TEAMS + iT] = (short)kMap.plotByIndex(iI)->getVisibilityCount((TeamTypes)iT);
			}
		}
		kMap.updateSight(false, false);
		int iLeft = 0;
		for (int iI = 0; iI < kMap.numPlots(); iI++)
		{
			for (int iT = 0; iT < MAX_TEAMS; iT++)
			{
				if (kMap.plotByIndex(iI)->getVisibilityCount((TeamTypes)iT) != 0 && iLeft++ < 20)
				{
					szOut += CvString::format("MISMATCH sight plot %d,%d team %d: %d left after removing every source\n", kMap.plotByIndex(iI)->getX(), kMap.plotByIndex(iI)->getY(), iT, kMap.plotByIndex(iI)->getVisibilityCount((TeamTypes)iT));
				}
			}
		}
		kMap.updateSight(true, false);
		int iChanged = 0;
		for (int iI = 0; iI < kMap.numPlots(); iI++)
		{
			for (int iT = 0; iT < MAX_TEAMS; iT++)
			{
				if (kMap.plotByIndex(iI)->getVisibilityCount((TeamTypes)iT) != aiBefore[iI * MAX_TEAMS + iT])
				{
					iChanged++;
				}
			}
		}
		if (iLeft > 0 || iChanged > 0)
		{
			szOut += CvString::format("MISMATCH sight: %d counts left after removal, %d differ after re-adding\n", iLeft, iChanged);
			iMismatches++;
		}
	}
	szOut += CvString::format("SUMMARY %d plots, %d with complementary improvements, %d mismatch entries%s\n", kMap.numPlots(), iWithLayers, iMismatches, bSight ? ", sight checked" : "");
	return szOut;
}
// ''' + TAG + r''': end of the core2 functions
'''

PLOT_CPP = [
    ('P1 new CvPlot functions after core1\'s', 'CvPlot.cpp',
     '''// ''' + TAG1 + ''': end of the layer functions
''', '''// ''' + TAG1 + ''': end of the layer functions
''' + PLOT_FUNCS),

    # ---- step 5: placement through setImprovementType / placeImprovement ----
    ('P2 setImprovementType: complementary types to their place, primary builds destroy conflicting ones (G1)', 'CvPlot.cpp',
     '''void CvPlot::setImprovementType(ImprovementTypes eNewImprovement)
{
	changeImprovementInLayer(0, eNewImprovement); // ''' + TAG1 + ''': the primary place
}
''', '''void CvPlot::setImprovementType(ImprovementTypes eNewImprovement)
{
	// ''' + TAG + ''': NO_IMPROVEMENT and every untagged type mean "the primary", as before.  With the
	// option on a tagged type goes to its complementary place (family member in place, else a free place).
	if (eNewImprovement != NO_IMPROVEMENT && eNewImprovement != getImprovementType() && isComplementaryPlacement(eNewImprovement))
	{
		placeImprovement(eNewImprovement);
		return;
	}
	if (eNewImprovement != NO_IMPROVEMENT && hasComplementaryImprovement())
	{
		removeConflictingComplementaries(eNewImprovement); // rule G1
	}
	changeImprovementInLayer(0, eNewImprovement); // ''' + TAG1 + ''': the primary place
}
'''),
    ('P3 placeImprovement: a type that is not placed as complementary goes through setImprovementType (G1)', 'CvPlot.cpp',
     '''	const CvImprovementInfo& kInfo = GC.getImprovementInfo(eImprovement);
	if (!kInfo.isSecondaryLayer())
	{
		changeImprovementInLayer(0, eImprovement);
		return true;
	}
''', '''	const CvImprovementInfo& kInfo = GC.getImprovementInfo(eImprovement);
	if (!isComplementaryPlacement(eImprovement)) // ''' + TAG + ''': untagged, or the option off
	{
		setImprovementType(eImprovement);
		return true;
	}
'''),

    # ---- step 6: the mutator (core1 text) ----
    ('P4 mutator: "any improvement present" before the change (zobrist predicate)', 'CvPlot.cpp',
     '''	const ImprovementTypes eOldImprovement = getImprovementInLayer(iLayer);

	if (eOldImprovement != eNewImprovement)
	{
''', '''	const ImprovementTypes eOldImprovement = getImprovementInLayer(iLayer);

	if (eOldImprovement != eNewImprovement)
	{
		const bool bHzHadAnyImprovement = hasAnyImprovement(); // ''' + TAG + '''
'''),
    ('P5 mutator: zobrist toggle when "any improvement present" flips (all seven sites now agree)', 'CvPlot.cpp',
     '''			if (iLayer == 0 && ((eNewImprovement == NO_IMPROVEMENT) != (eOldImprovement == NO_IMPROVEMENT)))
''', '''			if (bHzHadAnyImprovement != hasAnyImprovement()) // ''' + TAG + '''
'''),
    ('P6 mutator: plot-group update when "any layer trades the bonus" flips', 'CvPlot.cpp',
     '''			if (
				(NO_IMPROVEMENT != eNewImprovement && GC.getImprovementInfo(eNewImprovement).isImprovementBonusTrade(getBonusType()))
				!=
				(NO_IMPROVEMENT != eOldImprovement && GC.getImprovementInfo(eOldImprovement).isImprovementBonusTrade(getBonusType())))
			{
				updatePlotGroup();
			}
''', '''			// ''' + TAG + ''': the other layers count too (with the primary alone: the rebuilt7g test)
			bool bHzOthersTrade = false;
			{
				bool bHzSkipNew = eNewImprovement != NO_IMPROVEMENT;
				for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
				{
					const ImprovementTypes eHzLayer = getImprovementInLayer(iHzLayer);
					if (eHzLayer == NO_IMPROVEMENT)
					{
						continue;
					}
					if (bHzSkipNew && eHzLayer == eNewImprovement)
					{
						bHzSkipNew = false;
						continue;
					}
					if (GC.getImprovementInfo(eHzLayer).isImprovementBonusTrade(getBonusType()))
					{
						bHzOthersTrade = true;
					}
				}
			}
			if (
				(bHzOthersTrade || NO_IMPROVEMENT != eNewImprovement && GC.getImprovementInfo(eNewImprovement).isImprovementBonusTrade(getBonusType()))
				!=
				(bHzOthersTrade || NO_IMPROVEMENT != eOldImprovement && GC.getImprovementInfo(eOldImprovement).isImprovementBonusTrade(getBonusType())))
			{
				updatePlotGroup();
			}
'''),
    ('P7 mutator: defence damage clamped to the summed cap when a tile has or had a complementary', 'CvPlot.cpp',
     '''		updateSight(true, true);

		if (getBonusType() != NO_BONUS)
		{
			if (bHzHadAnyImprovement != hasAnyImprovement()) // ''' + TAG + '''
''', '''		updateSight(true, true);

		// ''' + TAG + ''': rebuilt7g never clamps here; a tile with complementary layers does (D.6)
		if ((iLayer > 0 || hasComplementaryImprovement()) && m_iDefenseDamage > std::max(0, getLayerDefenseModifier()))
		{
			m_iDefenseDamage = std::max(0, getLayerDefenseModifier());
		}

		if (getBonusType() != NO_BONUS)
		{
			if (bHzHadAnyImprovement != hasAnyImprovement()) // ''' + TAG + '''
'''),

    # ---- step 6: doTurn, discovery, depletion, upgrades ----
    ('P8 doTurn: depletion on a tile with complementaries only; complementary upgrade timers', 'CvPlot.cpp',
     '''			if (isImprovementUpgradable() && (isBeingWorked() || GC.getImprovementInfo(getImprovementType()).isUpgradeRequiresFortify()))
			{
				doImprovementUpgrade(getImprovementType());
			}
		}
''', '''			if (isImprovementUpgradable() && (isBeingWorked() || GC.getImprovementInfo(getImprovementType()).isUpgradeRequiresFortify()))
			{
				doImprovementUpgrade(getImprovementType());
			}
		}
		else if (hasComplementaryImprovement() && !bBonusDiscovery) // ''' + TAG + '''
		{
			doBonusDepletion();
		}
		if (hasComplementaryImprovement()) // ''' + TAG + ''': each complementary place has its own timer
		{
			for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
			{
				const ImprovementTypes eHzLayer = getImprovementInLayer(iHzLayer);
				if (eHzLayer != NO_IMPROVEMENT && isLayerUpgradable(iHzLayer)
				&& (isBeingWorked() || GC.getImprovementInfo(eHzLayer).isUpgradeRequiresFortify()))
				{
					doComplementaryUpgrade(iHzLayer);
				}
			}
		}
'''),
    ('P9 doBonusDiscovery: a tile with layers only; best odds of the layers', 'CvPlot.cpp',
     ('REGION', 'bool CvPlot::doBonusDiscovery()', 'void CvPlot::doBonusDepletion()', [
         ('''	if (getImprovementType() == NO_IMPROVEMENT && !bWorked)
''', '''	if (!hasAnyImprovement() && !bWorked) // ''' + TAG + '''
''', 1),
         ('''		int iOdds = improvement ? improvement->getImprovementBonusDiscoverRand(eBonus) : 0;
''', '''		int iOdds = !hasComplementaryImprovement() ? (improvement ? improvement->getImprovementBonusDiscoverRand(eBonus) : 0) : getLayerBonusDiscoverRand(eBonus); // ''' + TAG + '''
''', 1),
     ])),
    ('P10 doBonusDepletion: the depleting layer; afterwards every layer re-validated', 'CvPlot.cpp',
     ('REGION', 'void CvPlot::doBonusDepletion()', 'void CvPlot::doImprovementUpgrade(const ImprovementTypes eType)', [
         ('''	const BonusTypes eBonus = getNonObsoleteBonusType(getTeam());
''', '''	const BonusTypes eBonus = getNonObsoleteBonusType(getTeam());
	// ''' + TAG + ''': the primary as before; with complementary layers the trading layer with the first odds
	const ImprovementTypes eHzDepleter = !hasComplementaryImprovement() || eBonus == NO_BONUS ? getImprovementType() : getDepletingLayerImprovement(eBonus);
''', 1),
         ('''	if (eBonus == NO_BONUS
	|| !GC.getImprovementInfo(getImprovementType()).isImprovementBonusTrade(eBonus)''',
          '''	if (eBonus == NO_BONUS
	|| eHzDepleter == NO_IMPROVEMENT
	|| !GC.getImprovementInfo(eHzDepleter).isImprovementBonusTrade(eBonus)''', 1),
         ('GC.getImprovementInfo(getImprovementType())', 'GC.getImprovementInfo(eHzDepleter)', 2),
         ('''		if (!canHaveImprovement(getImprovementType(), getTeam()))
		{
			setImprovementType(NO_IMPROVEMENT);
		}
''', '''		if (!canHaveImprovement(getImprovementType(), getTeam()))
		{
			setImprovementType(NO_IMPROVEMENT);
		}
		if (hasComplementaryImprovement()) // ''' + TAG + '''
		{
			removeInvalidComplementaries(false);
		}
''', 1),
     ])),
    ('P11 doImprovementUpgrade (primary): the layer test for every candidate', 'CvPlot.cpp',
     ('REGION', 'void CvPlot::doImprovementUpgrade(const ImprovementTypes eType)', 'void CvPlot::updateCulture(bool bBumpUnits, bool bUpdatePlotGroups)', [
         ('canHaveImprovement(eMainUpgrade, eTeam, false, true)', 'canUpgradeImprovementInLayer(0, eMainUpgrade, eTeam)', 2),
         ('canHaveImprovement(eUpgradeX, eTeam, false, true)', 'canUpgradeImprovementInLayer(0, eUpgradeX, eTeam)', 2),
     ])),

    # ---- erase / nuke ----
    ('P12 erase: every layer', 'CvPlot.cpp',
     '''	setBonusType(NO_BONUS);
	setImprovementType(NO_IMPROVEMENT);
	setRouteType(NO_ROUTE, false);
''', '''	setBonusType(NO_BONUS);
	clearImprovements(); // ''' + TAG + '''
	setRouteType(NO_ROUTE, false);
'''),
    ('P13 nuke fallout: every layer', 'CvPlot.cpp',
     '''			plotX->setImprovementType(NO_IMPROVEMENT);
			plotX->setFeatureType((FeatureTypes)GC.getDefineINT("NUKE_FEATURE"));
''', '''			plotX->clearImprovements(); // ''' + TAG + '''
			plotX->setFeatureType((FeatureTypes)GC.getDefineINT("NUKE_FEATURE"));
'''),

    # ---- bonus extraction, irrigation, sight ----
    ('P14 isBonusExtracted: any layer trades', 'CvPlot.cpp',
     '''	if (!isCity(false, eOwnerTeam) && (getImprovementType() == NO_IMPROVEMENT || !GC.getImprovementInfo(getImprovementType()).isImprovementBonusTrade(eRelevantBonus)))
''', '''	if (!isCity(false, eOwnerTeam) && (getImprovementType() == NO_IMPROVEMENT || !GC.getImprovementInfo(getImprovementType()).isImprovementBonusTrade(eRelevantBonus))
	&& (!hasComplementaryImprovement() || !isComplementaryBonusTrade(eRelevantBonus))) // ''' + TAG + '''
'''),
    ('P15 isPotentialIrrigation: any layer carries irrigation', 'CvPlot.cpp',
     '''	if (isCity() || getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementType()).isCarriesIrrigation())
''', '''	if (isCity() || getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementType()).isCarriesIrrigation()
	|| hasComplementaryImprovement() && (GC.getImprovementInfo(getImprovementInLayer(1)).isCarriesIrrigation() || getImprovementInLayer(2) != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementInLayer(2)).isCarriesIrrigation())) // ''' + TAG + '''
'''),
    ('P16 seeFromLevel: best of the layers', 'CvPlot.cpp',
     '''	int iLevel = 0;

	if (getImprovementType() != NO_IMPROVEMENT)
	{
		iLevel += GC.getImprovementInfo(getImprovementType()).getSeeFrom();
	}
''', '''	int iLevel = 0;

	if (getImprovementType() != NO_IMPROVEMENT || hasComplementaryImprovement())
	{
		iLevel += getLayerSeeFrom(); // ''' + TAG + ''': best of the layers (primary alone = its value)
	}
'''),
    ('P17 getElevationLevel: best of the layers', 'CvPlot.cpp',
     '''	if (bExtra && getImprovementType() != NO_IMPROVEMENT)
	{
		iLevel += GC.getImprovementInfo(getImprovementType()).getSeeFrom();
	}
''', '''	if (bExtra && (getImprovementType() != NO_IMPROVEMENT || hasComplementaryImprovement()))
	{
		iLevel += getLayerSeeFrom(); // ''' + TAG + '''
	}
'''),

    # ---- step 5: canHaveImprovement / canBuild ----
    ('P18 canHaveImprovement: an upgrade loses the bonus only if no other layer keeps it', 'CvPlot.cpp',
     '''	if (bUpgradeCheck && getImprovementType() != NO_IMPROVEMENT && eBonus != NO_BONUS
	&& GC.getImprovementInfo(getImprovementType()).isImprovementBonusTrade(eBonus)
	&& !pInfo.isImprovementBonusTrade(eBonus))
''', '''	if (bUpgradeCheck && getImprovementType() != NO_IMPROVEMENT && eBonus != NO_BONUS
	&& GC.getImprovementInfo(getImprovementType()).isImprovementBonusTrade(eBonus)
	&& !pInfo.isImprovementBonusTrade(eBonus)
	// ''' + TAG + ''': a complementary target is judged per layer (canUpgradeImprovementInLayer); another layer keeps the bonus
	&& !isComplementaryPlacement(eImprovement) && (!hasComplementaryImprovement() || !isComplementaryBonusTrade(eBonus)))
'''),
    ('P19 canHaveImprovement: river-side uniqueness against every layer of the neighbour', 'CvPlot.cpp',
     '''				if (pLoopPlot->getImprovementType() == eImprovement)
				{
					return false;
''', '''				if (pLoopPlot->getImprovementType() == eImprovement || pLoopPlot->hasComplementaryImprovement() && pLoopPlot->hasImprovement(eImprovement)) // ''' + TAG + '''
				{
					return false;
'''),
    ('P20 canBuild: unique range against every layer of the neighbours', 'CvPlot.cpp',
     '''				if (pLoopPlot->getImprovementType() != NO_IMPROVEMENT
				&& finalImprovementUpgrade(pLoopPlot->getImprovementType()) == finalImprovementUpgrade(eImprovement))
				{
					return false;
				}
''', '''				if (pLoopPlot->getImprovementType() != NO_IMPROVEMENT
				&& finalImprovementUpgrade(pLoopPlot->getImprovementType()) == finalImprovementUpgrade(eImprovement))
				{
					return false;
				}
				if (pLoopPlot->hasComplementaryImprovement()) // ''' + TAG + '''
				{
					for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
					{
						const ImprovementTypes eHzLayer = pLoopPlot->getImprovementInLayer(iHzLayer);
						if (eHzLayer != NO_IMPROVEMENT && finalImprovementUpgrade(eHzLayer) == finalImprovementUpgrade(eImprovement))
						{
							return false;
						}
					}
				}
'''),
    ('P21 canBuild: the layer test replaces "not the same improvement again"', 'CvPlot.cpp',
     '''		if (getImprovementType() != NO_IMPROVEMENT)
		{
			if (getImprovementType() == eImprovement)
			{
				return false;
			}
		}

		if (!bTestVisible)
		{
			// Anywhere builds only fail in non-team/neutral territory''', '''		// ''' + TAG + ''': the layer test (primary types: "not the same improvement again", as before;
		// complementary types: duplicate, family upward only; free place and land use when !bTestVisible)
		if (!canPlaceInLayer(eImprovement, bTestVisible))
		{
			return false;
		}

		if (!bTestVisible)
		{
			// Anywhere builds only fail in non-team/neutral territory'''),
    ('P22 canBuild: decision 11 Q4 - no feature removal under a complementary that needs it', 'CvPlot.cpp',
     '''	if (getFeatureType() != NO_FEATURE && info.isFeatureRemove(getFeatureType()))
	{
		if (isOwned() && GET_PLAYER(ePlayer).getTeam() != getTeam() && !atWar(GET_PLAYER(ePlayer).getTeam(), getTeam()))
		{
			return false;
		}
''', '''	if (getFeatureType() != NO_FEATURE && info.isFeatureRemove(getFeatureType()))
	{
		if (isOwned() && GET_PLAYER(ePlayer).getTeam() != getTeam() && !atWar(GET_PLAYER(ePlayer).getTeam(), getTeam()))
		{
			return false;
		}
		if ((hasComplementaryImprovement() || isComplementaryPlacement(info.getImprovement())) && isLayerRequiredFeatureRemoved(eBuild)) // ''' + TAG + ''' (rc2: decision 24 item 2)
		{
			return false;
		}
'''),

    # ---- defence ----
    ('P23 isBombardable: any bombardable layer, damage below the summed defence', 'CvPlot.cpp',
     '''	if (NULL != pUnit && !pUnit->isEnemy(getTeam()))
	{
		return false;
	}

	const ImprovementTypes eImprovement = getImprovementType();
''', '''	if (NULL != pUnit && !pUnit->isEnemy(getTeam()))
	{
		return false;
	}

	if (hasComplementaryImprovement()) // ''' + TAG + '''
	{
		const ImprovementTypes eHzLayer = getImprovementInLayer(getBombardableLayer());
		return eHzLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eHzLayer).isBombardable() && getDefenseDamage() < getLayerDefenseModifier();
	}

	const ImprovementTypes eImprovement = getImprovementType();
'''),
    ('P24 changeDefenseDamage: the cap is the summed defence', 'CvPlot.cpp',
     '''void CvPlot::changeDefenseDamage(int iChange)
{
''', '''void CvPlot::changeDefenseDamage(int iChange)
{
	if (hasComplementaryImprovement()) // ''' + TAG + '''
	{
		if (iChange != 0)
		{
			m_iDefenseDamage = range((m_iDefenseDamage + iChange), 0, std::max(0, getLayerDefenseModifier()));
			if (iChange > 0)
			{
				setBombarded(true);
			}
		}
		return;
	}
'''),
    ('P25 defenseModifier: sum of the layers (help: as the active team knows them)', 'CvPlot.cpp',
     '''		if (eImprovement != NO_IMPROVEMENT && eDefender != NO_TEAM
		&& (getTeam() == NO_TEAM || GET_TEAM(eDefender).isFriendlyTerritory(getTeam())))
		{
			// Super Forts begin *bombard*
			iModifier += GC.getImprovementInfo(eImprovement).getDefenseModifier() - getDefenseDamage();
		}
''', '''		int iHzDefense = 0; // ''' + TAG + ''': sum of the layers; the primary alone = its value
		const bool bHzAny = (hasComplementaryImprovement() || bHelp && m_aeRevealedCompImprovement != NULL) ? getLayerDefense(bHelp, iHzDefense) : eImprovement != NO_IMPROVEMENT;
		if (bHzAny && !hasComplementaryImprovement() && !(bHelp && m_aeRevealedCompImprovement != NULL))
		{
			iHzDefense = GC.getImprovementInfo(eImprovement).getDefenseModifier();
		}
		if (bHzAny && eDefender != NO_TEAM
		&& (getTeam() == NO_TEAM || GET_TEAM(eDefender).isFriendlyTerritory(getTeam())))
		{
			// Super Forts begin *bombard*
			iModifier += iHzDefense - getDefenseDamage();
		}
'''),

    # ---- other predicates ----
    ('P26 isHasValidBonus: any layer provides', 'CvPlot.cpp',
     '''	if (getBonusType() == NO_BONUS
	|| getImprovementType() == NO_IMPROVEMENT
	|| !isBonusNetwork(getTeam())''', '''	if (getBonusType() == NO_BONUS
	|| !hasAnyImprovement() // ''' + TAG + '''
	|| !isBonusNetwork(getTeam())'''),
    ('P27 isHasValidBonus: provided by any layer', 'CvPlot.cpp',
     '''				bonus.isProvidedByImprovementType(getImprovementType())
			||	GET_TEAM(getTeam()).isHasTech((TechTypes)bonus.getTechObsolete())''', '''				getImprovementType() != NO_IMPROVEMENT && bonus.isProvidedByImprovementType(getImprovementType())
			||	hasComplementaryImprovement() && isComplementaryBonusTrade(getBonusType()) // ''' + TAG + '''
			||	GET_TEAM(getTeam()).isHasTech((TechTypes)bonus.getTechObsolete())'''),
    ('P28 canHaveFeature: every layer must accept the feature', 'CvPlot.cpp',
     '''	|| getImprovementType() != NO_IMPROVEMENT
	&& !GC.getImprovementInfo(getImprovementType()).getFeatureMakesValid(eFeature)
	|| isPeak())''', '''	|| getImprovementType() != NO_IMPROVEMENT
	&& !GC.getImprovementInfo(getImprovementType()).getFeatureMakesValid(eFeature)
	|| hasComplementaryImprovement() // ''' + TAG + '''
	&& (!GC.getImprovementInfo(getImprovementInLayer(1)).getFeatureMakesValid(eFeature)
		|| getImprovementInLayer(2) != NO_IMPROVEMENT && !GC.getImprovementInfo(getImprovementInLayer(2)).getFeatureMakesValid(eFeature))
	|| isPeak())'''),
    ('P29 isCanMoveSeaUnits: any layer (canals)', 'CvPlot.cpp',
     '''	return isWater() || getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementType()).isCanMoveSeaUnits();
''', '''	return isWater() || getImprovementType() != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementType()).isCanMoveSeaUnits()
		|| hasComplementaryImprovement() && (GC.getImprovementInfo(getImprovementInLayer(1)).isCanMoveSeaUnits()
			|| getImprovementInLayer(2) != NO_IMPROVEMENT && GC.getImprovementInfo(getImprovementInLayer(2)).isCanMoveSeaUnits()); // ''' + TAG + '''
'''),
    ('P30 getUpgradeTimeLeft: the progress of the layer that holds the type', 'CvPlot.cpp',
     '''		((getImprovementType() == eImprovement) ? getImprovementUpgradeProgress() : 0)
''', '''		((getImprovementType() == eImprovement) ? getImprovementUpgradeProgress() : (hasComplementaryImprovement() && getLayerOf(eImprovement) > 0 ? getLayerUpgradeProgress(getLayerOf(eImprovement)) : 0)) // ''' + TAG + '''
'''),

    # ---- counters by difference: setOwner, processArea ----
    ('P31 setOwner (old owner): player counts of every layer', 'CvPlot.cpp',
     '''				if (getImprovementType() != NO_IMPROVEMENT)
				{
					GET_PLAYER(getOwner()).changeImprovementCount(getImprovementType(), -1);
				}
''', '''				if (getImprovementType() != NO_IMPROVEMENT)
				{
					GET_PLAYER(getOwner()).changeImprovementCount(getImprovementType(), -1);
				}
				for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
				{
					GET_PLAYER(getOwner()).changeImprovementCount(getImprovementInLayer(iHzLayer), -1);
				}
'''),
    ('P32 setOwner (new owner): player counts and culture push of every layer', 'CvPlot.cpp',
     '''				if (getImprovementType() != NO_IMPROVEMENT)
				{
					GET_PLAYER(getOwner()).changeImprovementCount(getImprovementType(), 1);
					if (GC.getImprovementInfo(getImprovementType()).getCulture() > 0)
					{
						pushCultureFromImprovement(getOwner(), 1, GC.getImprovementInfo(getImprovementType()).getCultureRange(), true);
					}
				}
''', '''				if (getImprovementType() != NO_IMPROVEMENT)
				{
					GET_PLAYER(getOwner()).changeImprovementCount(getImprovementType(), 1);
					if (GC.getImprovementInfo(getImprovementType()).getCulture() > 0)
					{
						pushCultureFromImprovement(getOwner(), 1, GC.getImprovementInfo(getImprovementType()).getCultureRange(), true);
					}
				}
				for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
				{
					const ImprovementTypes eHzLayer = getImprovementInLayer(iHzLayer);
					GET_PLAYER(getOwner()).changeImprovementCount(eHzLayer, 1);
					if (GC.getImprovementInfo(eHzLayer).getCulture() > 0)
					{
						pushCultureFromImprovement(getOwner(), 1, GC.getImprovementInfo(eHzLayer).getCultureRange(), true);
					}
				}
'''),
    ('P33 processArea: area counts of every layer', 'CvPlot.cpp',
     '''	if (getImprovementType() != NO_IMPROVEMENT)
	{
		pArea->changeNumImprovements(getImprovementType(), iChange);
	}
''', '''	if (getImprovementType() != NO_IMPROVEMENT)
	{
		pArea->changeNumImprovements(getImprovementType(), iChange);
	}
	for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
	{
		pArea->changeNumImprovements(getImprovementInLayer(iHzLayer), iChange);
	}
'''),
    ('P34 setFeatureType: a complementary that requires the feature goes with it', 'CvPlot.cpp',
     '''			if (getImprovementType() != NO_IMPROVEMENT && !bImprovementSet
			&& GC.getImprovementInfo(getImprovementType()).isRequiresFeature())
			{
				setImprovementType(NO_IMPROVEMENT);
			}
''', '''			if (getImprovementType() != NO_IMPROVEMENT && !bImprovementSet
			&& GC.getImprovementInfo(getImprovementType()).isRequiresFeature())
			{
				setImprovementType(NO_IMPROVEMENT);
			}
			if (hasComplementaryImprovement() && !bImprovementSet) // ''' + TAG + '''
			{
				removeInvalidComplementaries(true);
			}
'''),
    ('P35 setBonusType: zobrist predicate "any improvement" (removal)', 'CvPlot.cpp',
     '''			if ( eNewValue == NO_BONUS && getImprovementType() != NO_IMPROVEMENT )
''', '''			if ( eNewValue == NO_BONUS && hasAnyImprovement() ) // ''' + TAG + '''
'''),
    ('P36 setBonusType: zobrist predicate "any improvement" (addition)', 'CvPlot.cpp',
     '''		else if (getImprovementType() == NO_IMPROVEMENT)
		{
			//	Bonus added and this was not previously a Zobrist contributor - add it''', '''		else if (!hasAnyImprovement()) // ''' + TAG + '''
		{
			//	Bonus added and this was not previously a Zobrist contributor - add it'''),

    # ---- yields ----
    ('P37 calculateYield: the complementary layers add up (display: as the active team knows them)', 'CvPlot.cpp',
     '''		if (eImprovement != NO_IMPROVEMENT)
		{
			iYield += calculateImprovementYieldChange(eImprovement, eYield, ePlayer);
		}

		if (eRoute != NO_ROUTE)
		{
			iYield += GC.getRouteInfo(eRoute).getYieldChange(eYield);
		}
''', '''		if (eImprovement != NO_IMPROVEMENT)
		{
			iYield += calculateImprovementYieldChange(eImprovement, eYield, ePlayer);
		}
		if (bDisplay ? m_aeRevealedCompImprovement != NULL : m_aeCompImprovement[0] != NO_IMPROVEMENT) // ''' + TAG + '''
		{
			for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
			{
				const ImprovementTypes eHzLayer = bDisplay ? getRevealedImprovementInLayer(GC.getGame().getActiveTeam(), iHzLayer) : getImprovementInLayer(iHzLayer);
				if (eHzLayer != NO_IMPROVEMENT)
				{
					iYield += calculateImprovementYieldChange(eHzLayer, eYield, ePlayer);
				}
			}
		}

		if (eRoute != NO_ROUTE)
		{
			iYield += GC.getRouteInfo(eRoute).getYieldChange(eYield);
		}
'''),
    ('P38 getYieldWithBuild: the layers that stay add up', 'CvPlot.cpp',
     '''		iYield += calculateImprovementYieldChange(eImprovement, eYield, getOwner(), false);
	}

	RouteTypes eRoute = (RouteTypes)GC.getBuildInfo(eBuild).getRoute();
''', '''		iYield += calculateImprovementYieldChange(eImprovement, eYield, getOwner(), false);

		// ''' + TAG + ''': every layer the build does not replace or destroy stays
		const ImprovementTypes eHzBuilt = GC.getBuildInfo(eBuild).getImprovement();
		if (hasComplementaryImprovement() || isComplementaryPlacement(eHzBuilt))
		{
			int iHzLayerOfBuild = 0;
			canPlaceInLayer(eHzBuilt, true, &iHzLayerOfBuild);
			for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
			{
				const ImprovementTypes eHzLayer = getImprovementInLayer(iHzLayer);
				if (eHzLayer == NO_IMPROVEMENT || iHzLayer == iHzLayerOfBuild || iHzLayerOfBuild == 0 && isLandUseConflict(eHzBuilt, eHzLayer))
				{
					continue;
				}
				iYield += calculateImprovementYieldChange(eHzLayer, eYield, getOwner(), false);
			}
		}
	}

	RouteTypes eRoute = (RouteTypes)GC.getBuildInfo(eBuild).getRoute();
'''),
    ('P39 getYieldWithBuild: route deltas of the complementary layers', 'CvPlot.cpp',
     '''				iYield += GC.getImprovementInfo(eImprovement).getRouteYieldChanges(eRoute, iI);
				if (getRouteType() != NO_ROUTE)
				{
					iYield -= GC.getImprovementInfo(eImprovement).getRouteYieldChanges(getRouteType(), iI);
				}
			}
		}
''', '''				iYield += GC.getImprovementInfo(eImprovement).getRouteYieldChanges(eRoute, iI);
				if (getRouteType() != NO_ROUTE)
				{
					iYield -= GC.getImprovementInfo(eImprovement).getRouteYieldChanges(getRouteType(), iI);
				}
			}
		}
		for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
		{
			for (int iI = 0; iI < NUM_YIELD_TYPES; iI++)
			{
				iYield += GC.getImprovementInfo(getImprovementInLayer(iHzLayer)).getRouteYieldChanges(eRoute, iI);
				if (getRouteType() != NO_ROUTE)
				{
					iYield -= GC.getImprovementInfo(getImprovementInLayer(iHzLayer)).getRouteYieldChanges(getRouteType(), iI);
				}
			}
		}
'''),

    # ---- features, culture, events, terrain damage ----
    ('P40 doFeature: no growth on a tile with any layer', 'CvPlot.cpp',
     '''		&& (getImprovementType() == NO_IMPROVEMENT || kFeature.isCanGrowAnywhere() && !isBeingWorked() && !isWater())
''', '''		&& (!hasAnyImprovement() || kFeature.isCanGrowAnywhere() && !isBeingWorked() && !isWater()) // ''' + TAG + '''
'''),
    ('P41 doCulture: culture of every layer', 'CvPlot.cpp',
     '''	if (getOwner() != NO_PLAYER && getImprovementType() != NO_IMPROVEMENT)
	{
		doImprovementCulture(getOwner(), GC.getImprovementInfo(getImprovementType()));
	}
''', '''	if (getOwner() != NO_PLAYER && getImprovementType() != NO_IMPROVEMENT)
	{
		doImprovementCulture(getOwner(), GC.getImprovementInfo(getImprovementType()));
	}
	if (getOwner() != NO_PLAYER && hasComplementaryImprovement()) // ''' + TAG + '''
	{
		for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++)
		{
			doImprovementCulture(getOwner(), GC.getImprovementInfo(getImprovementInLayer(iHzLayer)));
		}
	}
'''),
    ('P42 canTrigger: ImprovementsRequired on any layer', 'CvPlot.cpp',
     '''			if (kTrigger.getImprovementRequired(i) == getImprovementType())
''', '''			if (kTrigger.getImprovementRequired(i) == getImprovementType() || hasComplementaryImprovement() && hasImprovement((ImprovementTypes)kTrigger.getImprovementRequired(i))) // ''' + TAG + '''
'''),
    ('P43 canApplyEvent: feature needs a bare tile; placement through the layer test; removal needs any layer', 'CvPlot.cpp',
     ('REGION', 'bool CvPlot::canApplyEvent(EventTypes eEvent) const', 'void CvPlot::applyEvent(EventTypes eEvent)', [
         ('''		&& (NO_IMPROVEMENT != getImprovementType() || !canHaveFeature((FeatureTypes)kEvent.getFeature())))''',
          '''		&& (hasAnyImprovement() || !canHaveFeature((FeatureTypes)kEvent.getFeature()))) // ''' + TAG, 1),
         ('''		if (getImprovementType() == kEvent.getImprovement()
		|| !canHaveImprovement(kEvent.getImprovement(), getTeam(), false))''',
          '''		if (getImprovementType() == kEvent.getImprovement()
		|| !canPlaceInLayer((ImprovementTypes)kEvent.getImprovement(), false) // ''' + TAG + '''
		|| !canHaveImprovement(kEvent.getImprovement(), getTeam(), false))''', 1),
         ('''	else if (kEvent.getImprovementChange() < 0 && NO_IMPROVEMENT == getImprovementType())''',
          '''	else if (kEvent.getImprovementChange() < 0 && !hasAnyImprovement()) // ''' + TAG, 1),
     ])),
    ('P44 applyEvent: removal takes the event\'s own improvement, else the pillage target (G7)', 'CvPlot.cpp',
     '''	else if (kEvent.getImprovementChange() < 0)
	{
		setImprovementType(NO_IMPROVEMENT);
	}
''', '''	else if (kEvent.getImprovementChange() < 0)
	{
		// ''' + TAG + ''': with the primary alone this is setImprovementType(NO_IMPROVEMENT), as before
		if (hasComplementaryImprovement())
		{
			removeImprovement(getEventRemovalTarget(eEvent));
		}
		else setImprovementType(NO_IMPROVEMENT);
	}
'''),
    ('P45 getTerrainTurnDamage: any layer halves the damage', 'CvPlot.cpp',
     '''	if (getImprovementType() != NO_IMPROVEMENT)
	{
		iDamagePercent /= 2;
	}
''', '''	if (hasAnyImprovement()) // ''' + TAG + '''
	{
		iDamagePercent /= 2;
	}
'''),
    ('P46 isImprovementDestructible: any destructible layer', 'CvPlot.cpp',
     '''	return (
		m_eImprovementType > -1
		&&
		GC.getImprovementInfo(getImprovementType()).getAirBombDefense() > -1
	);
''', '''	return getDestructibleTargetLayer() >= 0; // ''' + TAG + ''': the primary alone = the rebuilt7g test
'''),
]

# =================================================================================================================
# Other files
# =================================================================================================================
OTHERS = [
    # ---- zobrist predicate: CvPlotGroup x3, CvGameCoreUtils ----
    ('Z1 CvPlotGroup::addPlot zobrist predicate', 'CvPlotGroup.cpp',
     '''	m_zobristHashes.allNodesHash ^= pPlot->getZobristContribution();
	if ( pPlot->isCity() ||
		 (pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getBonusType() != NO_BONUS) )
''', '''	m_zobristHashes.allNodesHash ^= pPlot->getZobristContribution();
	if ( pPlot->isCity() ||
		 (pPlot->hasAnyImprovement() && pPlot->getBonusType() != NO_BONUS) ) // ''' + TAG + '''
'''),
    ('Z2 CvPlotGroup::removePlot zobrist predicate', 'CvPlotGroup.cpp',
     '''			if ( pPlot->isCity() ||
				 (pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getBonusType() != NO_BONUS) )
''', '''			if ( pPlot->isCity() ||
				 (pPlot->hasAnyImprovement() && pPlot->getBonusType() != NO_BONUS) ) // ''' + TAG + '''
'''),
    ('Z3 CvPlotGroup zobristHashSetter predicate', 'CvPlotGroup.cpp',
     '''	if ( pLoopPlot->isCity() ||
		 (pLoopPlot->getImprovementType() != NO_IMPROVEMENT && pLoopPlot->getBonusType() != NO_BONUS) )
''', '''	if ( pLoopPlot->isCity() ||
		 (pLoopPlot->hasAnyImprovement() && pLoopPlot->getBonusType() != NO_BONUS) ) // ''' + TAG + '''
'''),
    ('Z4 countPlotGroup zobrist predicate', 'CvGameCoreUtils.cpp',
     '''		if (pPlot->isCity() || pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getBonusType() != NO_BONUS)
''', '''		if (pPlot->isCity() || pPlot->hasAnyImprovement() && pPlot->getBonusType() != NO_BONUS) // ''' + TAG + '''
'''),

    # ---- game objects: property manipulators, GOM ----
    ('G1 CvGameObjectPlot::foreachManipulator: every layer', 'CvGameObject.cpp',
     '''	if (m_pPlot->getImprovementType() != NO_IMPROVEMENT)
	{
		func(GC.getImprovementInfo(m_pPlot->getImprovementType()).getPropertyManipulators());
	}
''', '''	if (m_pPlot->getImprovementType() != NO_IMPROVEMENT)
	{
		func(GC.getImprovementInfo(m_pPlot->getImprovementType()).getPropertyManipulators());
	}
	for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && m_pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
	{
		func(GC.getImprovementInfo(m_pPlot->getImprovementInLayer(iHzLayer)).getPropertyManipulators());
	}
'''),
    ('G2 unit GOM_IMPROVEMENT: any layer of its plot', 'CvGameObject.cpp',
     '''			return m_pUnit->plot()->getImprovementType() == iID;
''', '''			return m_pUnit->plot()->getImprovementType() == iID || m_pUnit->plot()->hasComplementaryImprovement() && m_pUnit->plot()->hasImprovement((ImprovementTypes)iID); // ''' + TAG + '''
'''),
    ('G3 plot GOM_IMPROVEMENT: any layer', 'CvGameObject.cpp',
     '''			return m_pPlot->getImprovementType() == iID;
''', '''			return m_pPlot->getImprovementType() == iID || m_pPlot->hasComplementaryImprovement() && m_pPlot->hasImprovement((ImprovementTypes)iID); // ''' + TAG + '''
'''),

    # ---- CvCity ----
    ('C1 CvCity::init: the founding clears every layer', 'CvCity.cpp',
     '''	pPlot->setImprovementType(NO_IMPROVEMENT);
	pPlot->setOwner(getOwner(), bBumpUnits, false);
''', '''	pPlot->clearImprovements(); // ''' + TAG + '''
	pPlot->setOwner(getOwner(), bBumpUnits, false);
'''),
    ('C2 countNumImprovedPlots: a tile counts once, any layer', 'CvCity.cpp',
     '''				if (pLoopPlot->getImprovementType() == eImprovement ||
					(bPotential && pLoopPlot->canHaveImprovement(eImprovement, getTeam())))
				{
					++iCount;
				}
			}
			else if (pLoopPlot->getImprovementType() != NO_IMPROVEMENT)
''', '''				if (pLoopPlot->getImprovementType() == eImprovement || pLoopPlot->hasComplementaryImprovement() && pLoopPlot->hasImprovement(eImprovement) // ''' + TAG + '''
				|| (bPotential && pLoopPlot->canHaveImprovement(eImprovement, getTeam())))
				{
					++iCount;
				}
			}
			else if (pLoopPlot->hasAnyImprovement()) // ''' + TAG + '''
'''),
    ('C3 calculateCultureDistance: an unimproved feature = no layer at all', 'CvCity.cpp',
     '''		else if (mainPlot->getImprovementType() == NO_IMPROVEMENT)
		{
			terrainDistance += 1;
''', '''		else if (!mainPlot->hasAnyImprovement()) // ''' + TAG + '''
		{
			terrainDistance += 1;
'''),
    ('C4 updateFeatureHappiness: every layer', 'CvCity.cpp',
     '''		const ImprovementTypes eImprovement = pLoopPlot->getImprovementType();

		if (NO_IMPROVEMENT != eImprovement)
		{
			int iHappy = GC.getImprovementInfo(eImprovement).getHappiness();
''', '''		for (int iHzLayer = 0; iHzLayer < (pLoopPlot->hasComplementaryImprovement() ? NUM_IMPROVEMENT_LAYERS : 1); iHzLayer++) // ''' + TAG + '''
		{
		const ImprovementTypes eImprovement = pLoopPlot->getImprovementInLayer(iHzLayer);

		if (NO_IMPROVEMENT != eImprovement)
		{
			int iHappy = GC.getImprovementInfo(eImprovement).getHappiness();
'''),
    ('C5 updateFeatureHappiness: end of the layer loop', 'CvCity.cpp',
     '''					iHappy += GC.getCivicInfo(kPlayer.getCivics((CivicOptionTypes)iJ)).getImprovementHappinessChanges(eImprovement);
				}
			}

			if (iHappy > 0)
			{
				iNewFeatureGoodHappiness += iHappy;
			}
			else
			{
				iNewFeatureBadHappiness += iHappy;
			}
		}
''', '''					iHappy += GC.getCivicInfo(kPlayer.getCivics((CivicOptionTypes)iJ)).getImprovementHappinessChanges(eImprovement);
				}
			}

			if (iHappy > 0)
			{
				iNewFeatureGoodHappiness += iHappy;
			}
			else
			{
				iNewFeatureBadHappiness += iHappy;
			}
		}
		} // ''' + TAG + ''': end of the layer loop
'''),
    ('C6 updateImprovementHealth: every layer', 'CvCity.cpp',
     '''			const ImprovementTypes eImprovement = pLoopPlot->getImprovementType();

			if (eImprovement != NO_IMPROVEMENT)
			{
				int iHealthPercent = GC.getImprovementInfo(eImprovement).getHealthPercent();
''', '''			for (int iHzLayer = 0; iHzLayer < (pLoopPlot->hasComplementaryImprovement() ? NUM_IMPROVEMENT_LAYERS : 1); iHzLayer++) // ''' + TAG + '''
			{
			const ImprovementTypes eImprovement = pLoopPlot->getImprovementInLayer(iHzLayer);

			if (eImprovement != NO_IMPROVEMENT)
			{
				int iHealthPercent = GC.getImprovementInfo(eImprovement).getHealthPercent();
'''),
    ('C7 updateImprovementHealth: end of the layer loop', 'CvCity.cpp',
     '''				if (iHealthPercent > 0)
				{
					iNewGoodHealthPercent += iHealthPercent;
				}
				else if (iHealthPercent < 0)
				{
					iNewBadHealthPercent += iHealthPercent;
				}
			}
''', '''				if (iHealthPercent > 0)
				{
					iNewGoodHealthPercent += iHealthPercent;
				}
				else if (iHealthPercent < 0)
				{
					iNewBadHealthPercent += iHealthPercent;
				}
			}
			} // ''' + TAG + ''': end of the layer loop
'''),
    ('C8 isValidTerrainForBuildings: PrereqOrImprovements on any layer', 'CvCity.cpp',
     '''			if (algo::any_of(plots(), bind(CvPlot::getImprovementType, _1) == prereqOrImprovement && bind(CvPlot::getTeam, _1) == getTeam()))
''', '''			if (algo::any_of(plots(), bind(&CvPlot::hasImprovement, _1, prereqOrImprovement) && bind(CvPlot::getTeam, _1) == getTeam())) // ''' + TAG + '''
'''),
    ('C9 CvCity::applyEvent: destruction takes the newest destructible layer', 'CvCity.cpp',
     '''						if (NULL != pPlot && pPlot->getOwner() == getOwner() && pPlot->isImprovementDestructible())
						{
							AddDLLMessage(
								getOwner(), false, GC.getEVENT_MESSAGE_TIME(),
								gDLL->getText("TXT_KEY_EVENT_CITY_IMPROVEMENT_DESTROYED", GC.getImprovementInfo(pPlot->getImprovementType()).getTextKeyWide()),
								"AS2D_PILLAGED", MESSAGE_TYPE_INFO, GC.getImprovementInfo(pPlot->getImprovementType()).getButton(), GC.getCOLOR_RED(), pPlot->getX(), pPlot->getY(), true, true
							);
							pPlot->setImprovementType(NO_IMPROVEMENT);
''', '''						if (NULL != pPlot && pPlot->getOwner() == getOwner() && pPlot->isImprovementDestructible())
						{
							const ImprovementTypes eHzTarget = pPlot->getImprovementInLayer(pPlot->getDestructibleTargetLayer()); // ''' + TAG + '''
							AddDLLMessage(
								getOwner(), false, GC.getEVENT_MESSAGE_TIME(),
								gDLL->getText("TXT_KEY_EVENT_CITY_IMPROVEMENT_DESTROYED", GC.getImprovementInfo(eHzTarget).getTextKeyWide()),
								"AS2D_PILLAGED", MESSAGE_TYPE_INFO, GC.getImprovementInfo(eHzTarget).getButton(), GC.getCOLOR_RED(), pPlot->getX(), pPlot->getY(), true, true
							);
							if (pPlot->hasComplementaryImprovement()) pPlot->removeImprovement(eHzTarget);
							else pPlot->setImprovementType(NO_IMPROVEMENT);
'''),

    # ---- CvGame: global warming ----
    ('W1 doGlobalWarming (1): every layer (G11)', 'CvGame.cpp',
     ('REGION', 'void CvGame::doGlobalWarming()', '\n}\n', [
         ('''				pPlot->setImprovementType(NO_IMPROVEMENT);
''', '''				pPlot->clearImprovements(); // ''' + TAG + '''
''', 2),
     ])),

    # ---- CvPlayer ----
    ('Y1 doTurnUnits guardable resources: any layer trades', 'CvPlayer.cpp',
     '''				const ImprovementTypes eImprovement = pLoopPlot->getImprovementType();

				if ((eImprovement != NO_IMPROVEMENT) && GC.getImprovementInfo(eImprovement).isImprovementBonusTrade(eNonObsoleteBonus))
''', '''				const ImprovementTypes eImprovement = pLoopPlot->getImprovementType();

				if ((eImprovement != NO_IMPROVEMENT) && GC.getImprovementInfo(eImprovement).isImprovementBonusTrade(eNonObsoleteBonus)
				|| pLoopPlot->hasComplementaryImprovement() && pLoopPlot->isComplementaryBonusTrade(eNonObsoleteBonus)) // ''' + TAG + '''
'''),
    ('Y2 countUnimprovedBonuses: improved correctly on any layer', 'CvPlayer.cpp',
     '''			eImprovement != NO_IMPROVEMENT
			&&
			GC.getImprovementInfo(eImprovement).isImprovementBonusTrade(eNonObsoleteBonus)
		|| // Unreachable?''', '''			eImprovement != NO_IMPROVEMENT
			&&
			GC.getImprovementInfo(eImprovement).isImprovementBonusTrade(eNonObsoleteBonus)
		|| pLoopPlot->hasComplementaryImprovement() && pLoopPlot->isComplementaryBonusTrade(eNonObsoleteBonus) // ''' + TAG + '''
		|| // Unreachable?'''),
    ('Y3 calculatePlotRouteYieldDifference: route deltas of the complementary layers', 'CvPlayer.cpp',
     '''	else if (bIsImprovement)
	{
		iYield += GC.getImprovementInfo(pPlot->getImprovementType()).getRouteYieldChanges(eRoute, eYield);
	}
	return iYield;
''', '''	else if (bIsImprovement)
	{
		iYield += GC.getImprovementInfo(pPlot->getImprovementType()).getRouteYieldChanges(eRoute, eYield);
	}
	for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS && pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT; iHzLayer++) // ''' + TAG + '''
	{
		iYield += GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getRouteYieldChanges(eRoute, eYield);
		if (bIsRoute)
		{
			iYield -= GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getRouteYieldChanges(pPlot->getRouteType(), eYield);
		}
	}
	return iYield;
'''),
    ('Y4 espionage cost: destroy-improvement mission on any layer', 'CvPlayer.cpp',
     '''		&& (pPlot->getImprovementType() != NO_IMPROVEMENT || pPlot->getRouteType() != NO_ROUTE))
''', '''		&& (pPlot->hasAnyImprovement() || pPlot->getRouteType() != NO_ROUTE)) // ''' + TAG + '''
'''),
    ('Y5 doEspionageMission: destroy the pillage target (newest complementary first)', 'CvPlayer.cpp',
     ('REGION', '		// Destroy Improvement\n		if (kMission.isDestroyImprovement())', '			if (pSpyUnit && pSpyUnit->isAmphib())', [
         ('pPlot->getImprovementType() != NO_IMPROVEMENT', 'pPlot->getPillageTarget() != NO_IMPROVEMENT', 2),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementType()).getImprovementPillage());', 'pPlot->pillageImprovement(); // ' + TAG, 2),
         ('GC.getImprovementInfo(pPlot->getImprovementType())', 'GC.getImprovementInfo(pPlot->getPillageTarget())', 2),
     ])),
    ('Y6 advanced start: removing a city clears every layer', 'CvPlayer.cpp',
     '''				pPlot->getPlotCity()->kill(true);
				pPlot->setImprovementType(NO_IMPROVEMENT);
''', '''				pPlot->getPlotCity()->kill(true);
				pPlot->clearImprovements(); // ''' + TAG + '''
'''),
    ('Y7 advanced start: complementary types cannot be bought (G10)', 'CvPlayer.cpp',
     '''	int iCost = GC.getImprovementInfo(eImprovement).getAdvancedStartCost();
	if (iCost < 0)
	{
		return -1;
	}
''', '''	int iCost = GC.getImprovementInfo(eImprovement).getAdvancedStartCost();
	if (iCost < 0)
	{
		return -1;
	}
	if (CvPlot::isComplementaryPlacement(eImprovement)) // ''' + TAG + ''': G10
	{
		return -1;
	}
'''),
    ('Y8 CvPlayer::applyEvent: destruction takes the newest destructible layer', 'CvPlayer.cpp',
     '''						if (pPlot && pPlot->getOwner() == getID() && pPlot->isCity() && pPlot->isImprovementDestructible())
						{
							AddDLLMessage(
								getID(), false, GC.getEVENT_MESSAGE_TIME(),
								gDLL->getText("TXT_KEY_EVENT_CITY_IMPROVEMENT_DESTROYED", GC.getImprovementInfo(pPlot->getImprovementType()).getTextKeyWide()),
								"AS2D_PILLAGED", MESSAGE_TYPE_INFO, GC.getImprovementInfo(pPlot->getImprovementType()).getButton(), GC.getCOLOR_RED(), pPlot->getX(), pPlot->getY(), true, true
							);
							pPlot->setImprovementType(NO_IMPROVEMENT);
''', '''						if (pPlot && pPlot->getOwner() == getID() && pPlot->isCity() && pPlot->isImprovementDestructible())
						{
							const ImprovementTypes eHzTarget = pPlot->getImprovementInLayer(pPlot->getDestructibleTargetLayer()); // ''' + TAG + '''
							AddDLLMessage(
								getID(), false, GC.getEVENT_MESSAGE_TIME(),
								gDLL->getText("TXT_KEY_EVENT_CITY_IMPROVEMENT_DESTROYED", GC.getImprovementInfo(eHzTarget).getTextKeyWide()),
								"AS2D_PILLAGED", MESSAGE_TYPE_INFO, GC.getImprovementInfo(eHzTarget).getButton(), GC.getCOLOR_RED(), pPlot->getX(), pPlot->getY(), true, true
							);
							if (pPlot->hasComplementaryImprovement()) pPlot->removeImprovement(eHzTarget);
							else pPlot->setImprovementType(NO_IMPROVEMENT);
'''),

    # ---- CvDLLButtonPopup: the upgrade popup of any layer ----
    ('B1 upgrade popup: the layer test of the layer holding the current type', 'CvDLLButtonPopup.cpp',
     ('REGION', 'bool CvDLLButtonPopup::launchImprovementUpgradeOptionsPopup(CvPopup* pPopup, CvPopupInfo &info)', 'popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_IMPROVEMENTHELP_UPGRADE_NO")', [
         ('pPlot->canHaveImprovement(eImprovement, eTeam, false, true)',
          'pPlot->canUpgradeImprovementInLayer(std::max(0, pPlot->getLayerOf((ImprovementTypes)iCurrentImprovement)), eImprovement, eTeam)', 2),
     ])),
]

# =================================================================================================================
# CvUnit: sight, detection, animals, promotions, pillage, bombs, sabotage
# =================================================================================================================
UNIT = [
    ('U1 canEnterPlot (animals): any layer', 'CvUnit.cpp',
     '''		if (pPlot->getImprovementType() != NO_IMPROVEMENT
		&& !canAnimalIgnoresImprovements())
''', '''		if (pPlot->hasAnyImprovement() // ''' + TAG + '''
		&& !canAnimalIgnoresImprovements())
'''),
    ('U2 bombard messages: the bombardable layer, the summed defence', 'CvUnit.cpp',
     '''			CvWString szBuffer = gDLL->getText("TXT_KEY_MISC_DEFENSES_IN_CITY_REDUCED_TO", GC.getImprovementInfo(pTargetPlot->getImprovementType()).getText(),
				(GC.getImprovementInfo(pTargetPlot->getImprovementType()).getDefenseModifier()-pTargetPlot->getDefenseDamage()), GET_PLAYER(getOwner()).getNameKey());''',
     '''			// ''' + TAG + ''': the bombardable layer, the summed defence (the primary alone: as before)
			const ImprovementTypes eHzBombarded = pTargetPlot->getImprovementInLayer(pTargetPlot->getBombardableLayer());
			const int iHzDefense = pTargetPlot->hasComplementaryImprovement() ? pTargetPlot->getLayerDefenseModifier() : GC.getImprovementInfo(eHzBombarded).getDefenseModifier();
			CvWString szBuffer = gDLL->getText("TXT_KEY_MISC_DEFENSES_IN_CITY_REDUCED_TO", GC.getImprovementInfo(eHzBombarded).getText(),
				(iHzDefense-pTargetPlot->getDefenseDamage()), GET_PLAYER(getOwner()).getNameKey());'''),
    ('U3 bombard messages (own): the bombardable layer, the summed defence', 'CvUnit.cpp',
     '''			szBuffer = gDLL->getText("TXT_KEY_MISC_YOU_REDUCE_CITY_DEFENSES", getNameKey(), GC.getImprovementInfo(pTargetPlot->getImprovementType()).getText(),
				(GC.getImprovementInfo(pTargetPlot->getImprovementType()).getDefenseModifier()-pTargetPlot->getDefenseDamage()));''',
     '''			szBuffer = gDLL->getText("TXT_KEY_MISC_YOU_REDUCE_CITY_DEFENSES", getNameKey(), GC.getImprovementInfo(eHzBombarded).getText(),
				(iHzDefense-pTargetPlot->getDefenseDamage())); // ''' + TAG),
    ('U4 canPillage: any layer', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::canPillage(const CvPlot* pPlot) const', 'bool CvUnit::pillage(const bool bAutoPillage)', [
         ('pPlot->getImprovementType() == NO_IMPROVEMENT', '!pPlot->hasAnyImprovement()', 2),
     ])),
    ('U5 pillage: the newest complementary first, one layer per pillage (the marauder second downgrade stays, same layer)', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::pillage(const bool bAutoPillage)', '	else if (pPlot->isRoute() && !bAutoPillage)', [
         ('''	&& (pPlot->getImprovementType() == NO_IMPROVEMENT || ePlayerPillaged != getOwner()))''',
          '''	&& (!pPlot->hasAnyImprovement() || ePlayerPillaged != getOwner())) // ''' + TAG, 1),
         ('''	if (pPlot->getImprovementType() != NO_IMPROVEMENT)
	{
		eTempImprovement = pPlot->getImprovementType();''', '''	const int iHzLayer = pPlot->getPillageTargetLayer(); // ''' + TAG + ''': guide rule 7
	if (iHzLayer >= 0)
	{
		eTempImprovement = pPlot->getImprovementInLayer(iHzLayer);''', 1),
         ('GC.getImprovementInfo(pPlot->getImprovementType())', 'GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer))', 8),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getImprovementPillage());', 'pPlot->pillageImprovementInLayer(iHzLayer);', 2),
     ])),
    ('U6 sabotage: the pillage target', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::canSabotage(const CvPlot* pPlot, bool bTestVisible) const', '		finishMoves();', [
         ('''	if (pPlot->getImprovementType() == NO_IMPROVEMENT)
	{
		return false;
	}''', '''	if (!pPlot->hasAnyImprovement()) // ''' + TAG + '''
	{
		return false;
	}''', 1),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementType()).getImprovementPillage());', 'pPlot->pillageImprovement(); // ' + TAG, 1),
     ])),
    ('U7 airBomb: the newest destructible complementary first (DCM: the primary, as before)', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::airBomb(int iX, int iY)', 'airBomb4(iX, iY);', [
         ('''	if (pPlot->getImprovementType() != NO_IMPROVEMENT)
	{
		if (!GC.isDCM_AIR_BOMBING())''', '''	const int iHzLayer = GC.isDCM_AIR_BOMBING() ? 0 : pPlot->getAirBombTargetLayer(); // ''' + TAG + '''
	if (pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT)
	{
		if (!GC.isDCM_AIR_BOMBING())''', 1),
         ('GC.getImprovementInfo(pPlot->getImprovementType())', 'GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer))', 7),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getImprovementPillage());', 'pPlot->pillageImprovementInLayer(iHzLayer);', 1),
     ])),
    ('U8 sight range: best of the layers', 'CvUnit.cpp',
     '''	if (pPlot->getImprovementType() != NO_IMPROVEMENT)
	{
		iRange += GC.getImprovementInfo(pPlot->getImprovementType()).getVisibilityChange();
	}
	return std::min(GC.getMAX_UNIT_VISIBILITY_RANGE(), iRange);''', '''	if (pPlot->getImprovementType() != NO_IMPROVEMENT && !pPlot->hasComplementaryImprovement())
	{
		iRange += GC.getImprovementInfo(pPlot->getImprovementType()).getVisibilityChange();
	}
	else if (pPlot->hasComplementaryImprovement()) // ''' + TAG + ''': best of the layers (G2)
	{
		int iHzBest = 0;
		bool bHzAny = false;
		for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
		{
			const ImprovementTypes eHzLayer = pPlot->getImprovementInLayer(iHzLayer);
			if (eHzLayer != NO_IMPROVEMENT)
			{
				const int iHzValue = GC.getImprovementInfo(eHzLayer).getVisibilityChange();
				if (!bHzAny || iHzValue > iHzBest) iHzBest = iHzValue;
				bHzAny = true;
			}
		}
		iRange += iHzBest;
	}
	return std::min(GC.getMAX_UNIT_VISIBILITY_RANGE(), iRange);'''),
    ('U9 pillage on move: any layer', 'CvUnit.cpp',
     '''		if (isPillageOnMove() && pNewPlot->getImprovementType() != NO_IMPROVEMENT)
''', '''		if (isPillageOnMove() && pNewPlot->hasAnyImprovement()) // ''' + TAG + '''
'''),
    ('U10 canAcquirePromotion: PrereqImprovement on any layer', 'CvUnit.cpp',
     '''				if (plot()->getImprovementType() == ePrereqImprovement)
				{
					bValid = true;
					break;''', '''				if (plot()->getImprovementType() == ePrereqImprovement || plot()->hasComplementaryImprovement() && plot()->hasImprovement(ePrereqImprovement)) // ''' + TAG + '''
				{
					bValid = true;
					break;'''),
    ('U11 canKeepPromotion: PrereqImprovement on any layer', 'CvUnit.cpp',
     '''					if (eImprovement == ePrereqImprovement)
					{
						bValid = true;
						break;
					}
				}
			}''', '''					if (eImprovement == ePrereqImprovement || plot()->hasComplementaryImprovement() && plot()->hasImprovement(ePrereqImprovement)) // ''' + TAG + '''
					{
						bValid = true;
						break;
					}
				}
			}'''),
    ('U12 airBomb1: the newest destructible complementary first', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::airBomb1(int iX, int iY)', '\n}\n', [
         ('''		if (pPlot->getImprovementType() != NO_IMPROVEMENT)
		{''', '''		const int iHzLayer = pPlot->getAirBombTargetLayer(); // ''' + TAG + '''
		if (pPlot->getImprovementInLayer(iHzLayer) != NO_IMPROVEMENT)
		{''', 1),
         ('GC.getImprovementInfo(pPlot->getImprovementType())', 'GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer))', 5),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getImprovementPillage());', 'pPlot->pillageImprovementInLayer(iHzLayer);', 1),
     ])),
    ('U13 bombardRanged: the newest destructible complementary first', 'CvUnit.cpp',
     ('REGION', 'bool CvUnit::bombardRanged(int iX, int iY, bool sAttack)', '\n}\n', [
         ('''		else if (pPlot->getImprovementType() != NO_IMPROVEMENT)
		{''', '''		else if (pPlot->getImprovementInLayer(pPlot->getAirBombTargetLayer()) != NO_IMPROVEMENT) // ''' + TAG + '''
		{
			const int iHzLayer = pPlot->getAirBombTargetLayer();''', 1),
         ('GC.getImprovementInfo(pPlot->getImprovementType())', 'GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer))', 5),
         ('pPlot->setImprovementType(GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getImprovementPillage());', 'pPlot->pillageImprovementInLayer(iHzLayer);', 1),
     ])),
]

VIS_FUNCS = [('extraVisibleImprovement(eInvisibleType, eImprovement)', 'U14 visibility intensity: best of the layers'),
             ('extraInvisibleImprovement(eType, eImprovement)', 'U15 invisibility intensity: best of the layers'),
             ('extraVisibleImprovementRange(eInvisibleType, eImprovement)', 'U16 visibility range intensity: best of the layers')]
for call, name in VIS_FUNCS:
    UNIT.append((name, 'CvUnit.cpp',
                 '''	const ImprovementTypes eImprovement = plot()->getImprovementType();
	if (eImprovement != NO_IMPROVEMENT)
	{
		iAmount += ''' + call + ''';
	}
''', '''	const ImprovementTypes eImprovement = plot()->getImprovementType();
	if (eImprovement != NO_IMPROVEMENT && !plot()->hasComplementaryImprovement())
	{
		iAmount += ''' + call + ''';
	}
	else if (plot()->hasComplementaryImprovement()) // ''' + TAG + ''': best of the layers (G2)
	{
		int iHzBest = 0;
		bool bHzAny = false;
		for (int iHzLayer = 0; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
		{
			const ImprovementTypes eHzLayer = plot()->getImprovementInLayer(iHzLayer);
			if (eHzLayer != NO_IMPROVEMENT)
			{
				const int iHzValue = ''' + call.replace(', eImprovement)', ', eHzLayer)') + ''';
				if (!bHzAny || iHzValue > iHzBest) iHzBest = iHzValue;
				bHzAny = true;
			}
		}
		iAmount += iHzBest;
	}
'''))

# =================================================================================================================
# Step 8: texts
# =================================================================================================================
TEXTS = [
    ('T1 plot hover: bonus "not provided" only when no layer provides it', 'CvGameTextMgr.cpp',
     '''				&& (pPlot->getImprovementType() == NO_IMPROVEMENT || !bonus.isProvidedByImprovementType(pPlot->getImprovementType())))
''', '''				&& (pPlot->getImprovementType() == NO_IMPROVEMENT || !bonus.isProvidedByImprovementType(pPlot->getImprovementType()))
				&& (!pPlot->hasComplementaryImprovement() || !pPlot->isComplementaryBonusTrade(eBonus))) // ''' + TAG + '''
'''),
    ('T2 plot hover: the complementary places the active team knows', 'CvGameTextMgr.cpp',
     '''					if (bImpUpgList)
					{
						szString.append(szTempBuffer.append(L")"));
						if (bOpenParenthesis) szString.append(L")");
					}
				}
			}
		}
''', '''					if (bImpUpgList)
					{
						szString.append(szTempBuffer.append(L")"));
						if (bOpenParenthesis) szString.append(L")");
					}
				}
			}
			// ''' + TAG + ''' (rc2, decision 22 D2): a primary upgrade that waits because it would remove a
			// complementary improvement says so
			if (eImprovement != NO_IMPROVEMENT && eImprovement == pPlot->getImprovementType() && pPlot->hasComplementaryImprovement()
			&& pPlot->isImprovementUpgradable() && (ePlotTeam == eActiveTeam || bDebug && ePlotTeam != NO_TEAM))
			{
				const CvImprovementInfo& kHzPrimary = GC.getImprovementInfo(eImprovement);
				for (int iHzUp = -1; iHzUp < kHzPrimary.getNumAlternativeImprovementUpgradeTypes(); iHzUp++)
				{
					const ImprovementTypes eHzUp = iHzUp == -1 ? kHzPrimary.getImprovementUpgrade() : (ImprovementTypes)kHzPrimary.getAlternativeImprovementUpgradeType(iHzUp);
					if (eHzUp == NO_IMPROVEMENT || !pPlot->canHaveImprovement(eHzUp, ePlotTeam, false, true) || pPlot->canUpgradeImprovementInLayer(0, eHzUp, ePlotTeam))
					{
						continue;
					}
					for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
					{
						if (CvPlot::isLandUseConflict(eHzUp, pPlot->getImprovementInLayer(iHzLayer)))
						{
							szString.append(NEWLINE);
							szString.append(gDLL->getText("TXT_KEY_STRATA_UPGRADE_WAITS", GC.getImprovementInfo(eHzUp).getTextKeyWide(), GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzLayer)).getTextKeyWide()));
							break;
						}
					}
				}
			}
			// ''' + TAG + ''': every complementary place the active team knows (guide section 7)
			for (int iHzLayer = 1; iHzLayer < NUM_IMPROVEMENT_LAYERS; iHzLayer++)
			{
				const ImprovementTypes eHzLayer = pPlot->getRevealedImprovementInLayer(eActiveTeam, iHzLayer, true);
				if (eHzLayer == NO_IMPROVEMENT)
				{
					continue;
				}
				szString.append(NEWLINE);
				szString.append(gDLL->getText("TXT_KEY_STRATA_PLOT_COMPLEMENTARY", GC.getImprovementInfo(eHzLayer).getTextKeyWide()));
				if (pPlot->getImprovementInLayer(iHzLayer) == eHzLayer && pPlot->isLayerUpgradable(iHzLayer)
				&& (ePlotTeam == eActiveTeam || bDebug && ePlotTeam != NO_TEAM)
				&& pPlot->getLayerUpgradeProgress(iHzLayer) < 100 * GC.getGame().getImprovementUpgradeTime(eHzLayer))
				{
					szString.append(gDLL->getText("TXT_KEY_IMPROVEMENTHELP_UPGRADE_TURNS", pPlot->getUpgradeTimeLeft(eHzLayer, eRevealOwner)));
					szString.append(L")");
				}
				// rc3 (decision 25): a complementary upgrade that waits because it cannot share the tile says so
				if (pPlot->getImprovementInLayer(iHzLayer) == eHzLayer && pPlot->isLayerUpgradable(iHzLayer)
				&& (ePlotTeam == eActiveTeam || bDebug && ePlotTeam != NO_TEAM))
				{
					const CvImprovementInfo& kHzComp = GC.getImprovementInfo(eHzLayer);
					for (int iHzUp = -1; iHzUp < kHzComp.getNumAlternativeImprovementUpgradeTypes(); iHzUp++)
					{
						const ImprovementTypes eHzUp = iHzUp == -1 ? kHzComp.getImprovementUpgrade() : (ImprovementTypes)kHzComp.getAlternativeImprovementUpgradeType(iHzUp);
						if (eHzUp == NO_IMPROVEMENT || !pPlot->canHaveImprovement(eHzUp, ePlotTeam, false, true) || pPlot->canUpgradeImprovementInLayer(iHzLayer, eHzUp, ePlotTeam))
						{
							continue;
						}
						for (int iHzOther = 0; iHzOther < NUM_IMPROVEMENT_LAYERS; iHzOther++)
						{
							if (iHzOther != iHzLayer && CvPlot::isLandUseConflict(eHzUp, pPlot->getImprovementInLayer(iHzOther)))
							{
								szString.append(NEWLINE);
								szString.append(gDLL->getText("TXT_KEY_STRATA_UPGRADE_WAITS", GC.getImprovementInfo(eHzUp).getTextKeyWide(), GC.getImprovementInfo(pPlot->getImprovementInLayer(iHzOther)).getTextKeyWide()));
								break;
							}
						}
					}
				}
			}
		}
'''),
    ('T15 plot hover (rc2): the upgrade list of the primary uses the layer test (an upgrade that would remove a complementary waits)', 'CvGameTextMgr.cpp',
     '''						if (pPlot->canHaveImprovement(eUpgradeX, ePlotTeam, false, true))
						{
							if (!bImpUpgList)''', '''						if (pPlot->canUpgradeImprovementInLayer(0, eUpgradeX, ePlotTeam)) // ''' + TAG + ''' (rc2)
						{
							if (!bImpUpgList)'''),
    ('T3 plot hover: the best build is hidden when it stands on any layer', 'CvGameTextMgr.cpp',
     '''					if (pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getImprovementType() == kBestBuild.getImprovement())
''', '''					if (pPlot->getImprovementType() != NO_IMPROVEMENT && pPlot->getImprovementType() == kBestBuild.getImprovement()
					|| pPlot->hasComplementaryImprovement() && pPlot->hasImprovement(kBestBuild.getImprovement())) // ''' + TAG + '''
'''),
    ('T4 bad health help: plots with the type on any layer', 'CvGameTextMgr.cpp',
     '''					if (pLoopPlot->getImprovementType() == iI)
					{
						iTotalHealth -= GC.getImprovementInfo((ImprovementTypes)iI).getHealthPercent();''', '''					if (pLoopPlot->getImprovementType() == iI || pLoopPlot->hasComplementaryImprovement() && pLoopPlot->hasImprovement((ImprovementTypes)iI)) // ''' + TAG + '''
					{
						iTotalHealth -= GC.getImprovementInfo((ImprovementTypes)iI).getHealthPercent();'''),
    ('T5 good health help: plots with the type on any layer', 'CvGameTextMgr.cpp',
     '''					if (pLoopPlot->getImprovementType() == iI)
					{
						iTotalHealth += GC.getImprovementInfo((ImprovementTypes)iI).getHealthPercent();''', '''					if (pLoopPlot->getImprovementType() == iI || pLoopPlot->hasComplementaryImprovement() && pLoopPlot->hasImprovement((ImprovementTypes)iI)) // ''' + TAG + '''
					{
						iTotalHealth += GC.getImprovementInfo((ImprovementTypes)iI).getHealthPercent();'''),
    ('T6 event help: the improvement the event would remove', 'CvGameTextMgr.cpp',
     '''		if (pPlot && NO_IMPROVEMENT != pPlot->getImprovementType())
		{
			szBuffer.append(NEWLINE);
			szBuffer.append(gDLL->getText("TXT_KEY_EVENT_IMPROVEMENT_REMOVE", GC.getImprovementInfo(pPlot->getImprovementType()).getTextKeyWide()));
		}''', '''		if (pPlot && NO_IMPROVEMENT != (pPlot->hasComplementaryImprovement() ? pPlot->getEventRemovalTarget(eEvent) : pPlot->getImprovementType())) // ''' + TAG + '''
		{
			szBuffer.append(NEWLINE);
			szBuffer.append(gDLL->getText("TXT_KEY_EVENT_IMPROVEMENT_REMOVE", GC.getImprovementInfo(pPlot->hasComplementaryImprovement() ? pPlot->getEventRemovalTarget(eEvent) : pPlot->getImprovementType()).getTextKeyWide()));
		}'''),
    ('T7 espionage help: the improvement the mission would destroy', 'CvGameTextMgr.cpp',
     '''			if (NO_IMPROVEMENT != pPlot->getImprovementType())
			{
				szBuffer.append(gDLL->getText("TXT_KEY_ESPIONAGE_HELP_DESTROY_IMPROVEMENT", GC.getImprovementInfo(pPlot->getImprovementType()).getTextKeyWide()));''', '''			if (NO_IMPROVEMENT != pPlot->getPillageTarget()) // ''' + TAG + '''
			{
				szBuffer.append(gDLL->getText("TXT_KEY_ESPIONAGE_HELP_DESTROY_IMPROVEMENT", GC.getImprovementInfo(pPlot->getPillageTarget()).getTextKeyWide()));'''),
    ('T8 improvement help (pedia + hover): layer, land use, refusals', 'CvGameTextMgr.cpp',
     '''	info.getPropertyManipulators()->buildDisplayString(szBuffer);

	if (bCivilopediaText)
	{
		foreach_(const MapCategoryTypes eMapCategory, info.getMapCategories())''', '''	// ''' + TAG + ''': layer and land use (nothing for an untagged improvement without marks)
	if (info.isSecondaryLayer())
	{
		szBuffer.append(NEWLINE);
		szBuffer.append(gDLL->getText(GC.getGame().isOption(GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS) ? "TXT_KEY_STRATA_HELP_COMPLEMENTARY" : "TXT_KEY_STRATA_HELP_COMPLEMENTARY_OPTION_OFF"));
	}
	for (int iHzList = 0; iHzList < 2; iHzList++)
	{
		const unsigned int uiMarks = iHzList == 0 ? info.getLandUseMarks() : info.getRefusedLandUseMarks();
		if (uiMarks == 0)
		{
			continue;
		}
		CvWString szMarks;
		for (int iMark = 0; iMark < NUM_LANDUSE_MARKS; iMark++)
		{
			if (uiMarks & (1u << iMark))
			{
				if (!szMarks.empty()) szMarks += L", ";
				szMarks += gDLL->getText(CvWString(CvString::format("TXT_KEY_%s", CvImprovementInfo::getLandUseMarkName(iMark)).c_str()));
			}
		}
		szBuffer.append(NEWLINE);
		szBuffer.append(gDLL->getText(iHzList == 0 ? "TXT_KEY_STRATA_HELP_LAND_USE" : "TXT_KEY_STRATA_HELP_REFUSES", szMarks.GetCString()));
	}

	info.getPropertyManipulators()->buildDisplayString(szBuffer);

	if (bCivilopediaText)
	{
		foreach_(const MapCategoryTypes eMapCategory, info.getMapCategories())'''),

    # ---- CvDLLWidgetData ----
    ('T9 pillage action help: the pillage target', 'CvDLLWidgetData.cpp',
     '''				if (pMissionPlot->getImprovementType() != NO_IMPROVEMENT)
				{
					szBuffer.append(NEWLINE);
					szBuffer.append(gDLL->getText("TXT_KEY_ACTION_DESTROY_IMP", GC.getImprovementInfo(pMissionPlot->getImprovementType()).getTextKeyWide()));
				}''', '''				if (pMissionPlot->getPillageTarget() != NO_IMPROVEMENT) // ''' + TAG + '''
				{
					szBuffer.append(NEWLINE);
					szBuffer.append(gDLL->getText("TXT_KEY_ACTION_DESTROY_IMP", GC.getImprovementInfo(pMissionPlot->getPillageTarget()).getTextKeyWide()));
				}'''),
    ('T10 build help: where the build goes', 'CvDLLWidgetData.cpp',
     '''				CvTeam& team = GET_TEAM(pHeadSelectedUnit->getTeam());
				RouteTypes eRoute = ((RouteTypes)(GC.getBuildInfo(eBuild).getRoute()));
''', '''				CvTeam& team = GET_TEAM(pHeadSelectedUnit->getTeam());
				RouteTypes eRoute = ((RouteTypes)(GC.getBuildInfo(eBuild).getRoute()));
				// ''' + TAG + ''': the layer the build goes to, what it replaces, why it would be refused
				int iHzLayer = 0;
				ImprovementTypes eHzReplaced = NO_IMPROVEMENT;
				ImprovementTypes eHzBlocker = NO_IMPROVEMENT;
				int iHzRefusal = 0;
				if (eImprovement != NO_IMPROVEMENT)
				{
					pMissionPlot->canPlaceInLayer(eImprovement, true, &iHzLayer, &eHzReplaced);
					iHzRefusal = pMissionPlot->getPlacementRefusal(eImprovement, &eHzBlocker);
				}
'''),
    ('T11 build help: the yield change subtracts only what the build replaces or destroys', 'CvDLLWidgetData.cpp',
     '''					if (pMissionPlot->getImprovementType() != NO_IMPROVEMENT
					&&  eRoute == NO_ROUTE
					&&  !bIsFeatureChange && !bIsTerrainChange)
					{
						iYield -= pMissionPlot->calculateImprovementYieldChange(pMissionPlot->getImprovementType(), ((YieldTypes)iI), pHeadSelectedUnit->getOwner());
					}
''', '''					if (iHzLayer == 0 // ''' + TAG + '''
					&&  pMissionPlot->getImprovementType() != NO_IMPROVEMENT
					&&  eRoute == NO_ROUTE
					&&  !bIsFeatureChange && !bIsTerrainChange)
					{
						iYield -= pMissionPlot->calculateImprovementYieldChange(pMissionPlot->getImprovementType(), ((YieldTypes)iI), pHeadSelectedUnit->getOwner());
					}
					if (eImprovement != NO_IMPROVEMENT && pMissionPlot->hasComplementaryImprovement() && !bIsFeatureChange && !bIsTerrainChange) // ''' + TAG + '''
					{
						for (int iHzOther = 1; iHzOther < NUM_IMPROVEMENT_LAYERS; iHzOther++)
						{
							const ImprovementTypes eHzOther = pMissionPlot->getImprovementInLayer(iHzOther);
							if (eHzOther != NO_IMPROVEMENT && (iHzLayer == 0 ? CvPlot::isLandUseConflict(eImprovement, eHzOther) : eHzOther == eHzReplaced))
							{
								iYield -= pMissionPlot->calculateImprovementYieldChange(eHzOther, ((YieldTypes)iI), pHeadSelectedUnit->getOwner());
							}
						}
					}
'''),
    ('T12 build help: will destroy / keeps / replaces / refused because', 'CvDLLWidgetData.cpp',
     '''				if (eImprovement != NO_IMPROVEMENT && pMissionPlot->getImprovementType() != NO_IMPROVEMENT)
				{
					// Assuming FeatureChange and TerrainChange won't remove improvement (though they may remove prereqs...)
					if (!bIsFeatureChange && !bIsTerrainChange)
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_ACTION_WILL_DESTROY_IMP", GC.getImprovementInfo(pMissionPlot->getImprovementType()).getTextKeyWide()));
					}
				}
''', '''				if (iHzLayer == 0 && eImprovement != NO_IMPROVEMENT && pMissionPlot->getImprovementType() != NO_IMPROVEMENT) // ''' + TAG + ''': first term
				{
					// Assuming FeatureChange and TerrainChange won't remove improvement (though they may remove prereqs...)
					if (!bIsFeatureChange && !bIsTerrainChange)
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_ACTION_WILL_DESTROY_IMP", GC.getImprovementInfo(pMissionPlot->getImprovementType()).getTextKeyWide()));
					}
				}
				// ''' + TAG + ''': the layers (nothing new for a tile and a build without them)
				if (eImprovement != NO_IMPROVEMENT && !bIsFeatureChange && !bIsTerrainChange)
				{
					for (int iHzOther = 0; iHzOther < NUM_IMPROVEMENT_LAYERS; iHzOther++)
					{
						const ImprovementTypes eHzOther = pMissionPlot->getImprovementInLayer(iHzOther);
						if (eHzOther == NO_IMPROVEMENT || iHzOther == 0 && iHzLayer == 0)
						{
							continue;
						}
						if (iHzLayer == 0 && CvPlot::isLandUseConflict(eImprovement, eHzOther))
						{
							szBuffer.append(NEWLINE);
							szBuffer.append(gDLL->getText("TXT_KEY_ACTION_WILL_DESTROY_IMP", GC.getImprovementInfo(eHzOther).getTextKeyWide()));
						}
						else if (iHzLayer > 0 && eHzOther == eHzReplaced)
						{
							szBuffer.append(NEWLINE);
							szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_REPLACES", GC.getImprovementInfo(eHzOther).getTextKeyWide()));
						}
						else
						{
							szBuffer.append(NEWLINE);
							szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_KEEPS", GC.getImprovementInfo(eHzOther).getTextKeyWide()));
						}
					}
					if (iHzRefusal == 2 && eHzBlocker != NO_IMPROVEMENT)
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_DOWNGRADE", GC.getImprovementInfo(eHzBlocker).getTextKeyWide()));
					}
					else if (iHzRefusal == 3)
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_NO_ROOM"));
					}
					else if (iHzRefusal == 4 && eHzBlocker != NO_IMPROVEMENT)
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_LAND_USE", GC.getImprovementInfo(eHzBlocker).getTextKeyWide()));
					}
				}
				{
					ImprovementTypes eHzNeeds = NO_IMPROVEMENT;
					if ((pMissionPlot->hasComplementaryImprovement() || CvPlot::isComplementaryPlacement(eImprovement)) && pMissionPlot->isLayerRequiredFeatureRemoved(eBuild, &eHzNeeds))
					{
						szBuffer.append(NEWLINE);
						szBuffer.append(gDLL->getText("TXT_KEY_STRATA_ACTION_FEATURE_NEEDED", GC.getImprovementInfo(eHzNeeds).getTextKeyWide(), GC.getFeatureInfo(pMissionPlot->getFeatureType()).getTextKeyWide()));
					}
				}
'''),
    ('T13 route build help: route yield deltas of the complementary layers', 'CvDLLWidgetData.cpp',
     '''						GAMETEXT.setYieldChangeHelp(szBuffer, GC.getImprovementInfo(eFinalImprovement).getDescription(), L": ", L"", aiYields);
					}
''', '''						GAMETEXT.setYieldChangeHelp(szBuffer, GC.getImprovementInfo(eFinalImprovement).getDescription(), L": ", L"", aiYields);
					}
					for (int iHzOther = 1; eImprovement == NO_IMPROVEMENT && iHzOther < NUM_IMPROVEMENT_LAYERS && pMissionPlot->getImprovementInLayer(iHzOther) != NO_IMPROVEMENT; iHzOther++) // ''' + TAG + '''
					{
						const CvImprovementInfo& kHzOther = GC.getImprovementInfo(pMissionPlot->getImprovementInLayer(iHzOther));
						const int* piHzNew = kHzOther.getRouteYieldChangesArray(eRoute);
						const int* piHzOld = pMissionPlot->getRouteType() == NO_ROUTE ? NULL : kHzOther.getRouteYieldChangesArray(pMissionPlot->getRouteType());
						int aiHzYields[NUM_YIELD_TYPES];
						for (int iI = 0; iI < NUM_YIELD_TYPES; ++iI)
						{
							aiHzYields[iI] = (piHzNew == NULL ? 0 : piHzNew[iI]) - (piHzOld == NULL ? 0 : piHzOld[iI]);
						}
						GAMETEXT.setYieldChangeHelp(szBuffer, kHzOther.getDescription(), L": ", L"", aiHzYields);
					}
'''),
]

# =================================================================================================================
# Step 9: Python
# =================================================================================================================
CY_FUNCS = '''
// ''' + TAG + ''': pillage target, placement test, validator
int /*ImprovementTypes*/ CyPlot::getPillageImprovementType() const
{
	return m_pPlot ? m_pPlot->getPillageTarget() : -1;
}

bool CyPlot::isComplementaryPlacement(int /*ImprovementTypes*/ eImprovement) const
{
	return eImprovement >= 0 && eImprovement < GC.getNumImprovementInfos() && CvPlot::isComplementaryPlacement((ImprovementTypes)eImprovement);
}

bool CyPlot::canPlaceImprovement(int /*ImprovementTypes*/ eImprovement, int /*TeamTypes*/ iTeam) const
{
	if (m_pPlot == NULL || eImprovement < 0 || eImprovement >= GC.getNumImprovementInfos())
	{
		return false;
	}
	return m_pPlot->canHaveImprovement((ImprovementTypes)eImprovement, iTeam >= 0 && iTeam < MAX_TEAMS ? (TeamTypes)iTeam : NO_TEAM)
		&& m_pPlot->canPlaceInLayer((ImprovementTypes)eImprovement, false);
}

int CyPlot::getPlacementRefusal(int /*ImprovementTypes*/ eImprovement) const
{
	if (m_pPlot == NULL || eImprovement < 0 || eImprovement >= GC.getNumImprovementInfos())
	{
		return -1;
	}
	return m_pPlot->getPlacementRefusal((ImprovementTypes)eImprovement);
}

int CyPlot::getPlacementLayer(int /*ImprovementTypes*/ eImprovement) const
{
	if (m_pPlot == NULL || eImprovement < 0 || eImprovement >= GC.getNumImprovementInfos())
	{
		return -1;
	}
	int iLayer = 0;
	m_pPlot->canPlaceInLayer((ImprovementTypes)eImprovement, true, &iLayer);
	return iLayer;
}

std::string CyPlot::validateLayers() const
{
	return m_pPlot ? std::string(m_pPlot->validateLayers().c_str()) : std::string();
}

std::string CyPlot::validateMapLayers(bool bSight) const
{
	return std::string(CvPlot::validateMapLayers(bSight).c_str());
}
'''

PYTHON = [
    ('Y9 CyPlot.setAdditionalImprovementType: only where the type is placed as complementary (option on)', 'CyPlot.cpp',
     '''	return m_pPlot->placeImprovement((ImprovementTypes)eImprovement);
''', '''	if (!CvPlot::isComplementaryPlacement((ImprovementTypes)eImprovement)) // ''' + TAG + '''
	{
		return false;
	}
	return m_pPlot->placeImprovement((ImprovementTypes)eImprovement);
'''),
    ('Y10 CyPlot.cpp: core2 functions after core1\'s', 'CyPlot.cpp',
     '''	m_pPlot->changeImprovementInLayer(iLayer, (ImprovementTypes)eImprovement);
	return true;
}
''', '''	m_pPlot->changeImprovementInLayer(iLayer, (ImprovementTypes)eImprovement);
	return true;
}
''' + CY_FUNCS),
    ('Y11 CyPlot.h: core2 declarations', 'CyPlot.h',
     '''	bool changeImprovementInLayer(int iLayer, int /*ImprovementTypes*/ eImprovement);
''', '''	bool changeImprovementInLayer(int iLayer, int /*ImprovementTypes*/ eImprovement);
	// ''' + TAG + '''
	int /*ImprovementTypes*/ getPillageImprovementType() const;
	bool isComplementaryPlacement(int /*ImprovementTypes*/ eImprovement) const;
	bool canPlaceImprovement(int /*ImprovementTypes*/ eImprovement, int /*TeamTypes*/ iTeam) const;
	int getPlacementRefusal(int /*ImprovementTypes*/ eImprovement) const;
	int getPlacementLayer(int /*ImprovementTypes*/ eImprovement) const;
	std::string validateLayers() const;
	std::string validateMapLayers(bool bSight) const;
'''),
    ('Y12 Python bindings of the core2 functions', 'CvPythonPlotLoader.cpp',
     '''		.def("changeImprovementInLayer", &CyPlot::changeImprovementInLayer, "bool (int iLayer, int eImprovement) - TEST / DEBUG: any type into a layer, no rules")
''', '''		.def("changeImprovementInLayer", &CyPlot::changeImprovementInLayer, "bool (int iLayer, int eImprovement) - TEST / DEBUG: any type into a layer, no rules")
		// ''' + TAG + '''
		.def("getPillageImprovementType", &CyPlot::getPillageImprovementType, "int () - what a pillage would hit: newest complementary, other complementary, primary; -1 = none (then the route)")
		.def("isComplementaryPlacement", &CyPlot::isComplementaryPlacement, "bool (int eImprovement) - the type goes to a complementary place in this game (tagged and the option on)")
		.def("canPlaceImprovement", &CyPlot::canPlaceImprovement, "bool (int eImprovement, int iTeam) - its own terrain rules and the tile's layer rules (no tech, gold or worker test)")
		.def("getPlacementRefusal", &CyPlot::getPlacementRefusal, "int (int eImprovement) - 0 allowed, 1 already here, 2 would downgrade its family member, 3 no free place, 4 land use")
		.def("getPlacementLayer", &CyPlot::getPlacementLayer, "int (int eImprovement) - the layer it would go to (0 primary, 1.. complementary, 3 = none free)")
		.def("validateLayers", &CyPlot::validateLayers, "str () - TEST: mismatch lines of this plot (empty = clean)")
		.def("validateMapLayers", &CyPlot::validateMapLayers, "str (bool bSight) - TEST: recount of the whole map (plot-group bonuses and hashes, area / player counts, yield caches, defence; bSight: sight counts too); ends with a SUMMARY line")
'''),
]

PYTHON += [
    ('Y13 CyPlot.pillageImprovement (TEST): one pillage of the tile as a unit would do it, without the unit', 'CyPlot.cpp',
     '''std::string CyPlot::validateMapLayers(bool bSight) const
{
	return std::string(CvPlot::validateMapLayers(bSight).c_str());
}
''', '''std::string CyPlot::validateMapLayers(bool bSight) const
{
	return std::string(CvPlot::validateMapLayers(bSight).c_str());
}

int /*ImprovementTypes*/ CyPlot::pillageImprovement()
{
	return m_pPlot ? m_pPlot->pillageImprovement() : -1;
}
'''),
    ('Y14 CyPlot.h: pillageImprovement', 'CyPlot.h',
     '''	std::string validateMapLayers(bool bSight) const;
''', '''	std::string validateMapLayers(bool bSight) const;
	int /*ImprovementTypes*/ pillageImprovement();
'''),
    ('Y15 Python binding: pillageImprovement', 'CvPythonPlotLoader.cpp',
     '''bSight: sight counts too); ends with a SUMMARY line")
''', '''bSight: sight counts too); ends with a SUMMARY line")
		.def("pillageImprovement", &CyPlot::pillageImprovement, "int () - TEST: downgrade the pillage target one step (CvPlot::pillageImprovement, no unit, no gold); returns the type hit, -1 = none")
'''),
]

PATCHES = PLOT_H + PLOT_CPP + OTHERS + UNIT + TEXTS + PYTHON


def apply_region(t, nl, spec, name):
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
    region = t[s:e]
    new = region
    done = 0
    for old, rep, count in reps:
        o = old.replace('\n', nl)
        r = rep.replace('\n', nl)
        if r in new and (o not in r and new.count(o) == 0 or o in r and new.count(r) >= count):
            done += 1   # this replacement is already there (an after-text may contain its before-text)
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
    for name, path, before, after in [(p[0], p[1], p[2], p[3] if len(p) > 3 else None) for p in patches]:
        full = os.path.join(src, path)
        if path not in texts:
            raw = io.open(full, encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        if isinstance(before, tuple):
            res, how = apply_region(t, nl, before, name)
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
        texts[path][0] = t.replace(b, a)  # in memory also with --check: later patches may build on it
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
