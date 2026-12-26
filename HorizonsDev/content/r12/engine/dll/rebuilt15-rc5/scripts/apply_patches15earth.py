# -*- coding: ascii -*-
"""Engine rebuilt15, part 2: map works (round 12 "Worldwright" Act I "Earthworks", 2026-12-01).

From content\\r12\\research\\ENGINE_MAP_EARTH.md ("What I would build" E1-E8) with the rulings of DECISIONS_R12
section 8 and the guide's section "Engine rebuilt15".  ENGINE_BUILD_R15.md section 2 has the details and every
deviation from the paper.

  E1  safe reshape: setPlotType can keep the units (erase(bKillUnits)); CvPlot::hzReshape refuses a city plot and any
      change that would rebuild the whole map's areas, then moves the units off (a unit that finds no plot dies with
      delay, never deleted under a running call) and refreshes irrigation, trade groups and the nearby cities' fresh
      water; a land <-> hills change drops improvements that can no longer stand there
  E2  after ANY whole-map area rebuild in a running game (volcano events, WorldBuilder, Python): home areas set again
      from the capitals and the buildings' Area / OtherArea maintenance modifiers put back (decision 8)
  E3  lake fidelity during a reshape: a fresh-water plot whose distance to land changes keeps a fresh-water terrain
  E4  build tag <PlotTypeChange> PLOT_LAND | PLOT_HILLS | PLOT_OCEAN (reclaim shallow water, level / raise hills, flood
      a fresh-water reservoir); legality rules of decision 8; the change is applied after CvUnit::build is done with the
      builder (the old path deleted the builder inside its own build call)
  E5  build tag <iRiverChannel>1</iRiverChannel>: the engine chooses one river edge beside the worker's plot (extends a
      river or fresh water, prefers the owner's city plot), sets it and refreshes what the river setters leave stale
  E6  canal chains on the existing improvement tag bCanMoveSeaUnits: allowed beside another canal tile; ships enter a
      canal tile only when unowned / own team / open borders / vassal; ships leave a removed canal; canal tiles join
      the owner's trade network
  E7  canal and choke values (Super Forts) recomputed within 2 plots after a reshape or a canal change
  E8  Python: CyPlot.reshape, canReshape, wouldRecalculateAreas, findRiverChannelEdge, digRiverChannel, updateIrrigated,
      updatePlotGroup; CyCity.updateFreshWaterHealth

Absent-safe: the two new tags are read by hand (the asset checksum of XML without them is unchanged), every new path
is entered only through a new tag, a canal improvement (no live improvement has bCanMoveSeaUnits) or a new Python
call - except E2, which repairs the old whole-map rebuild path on purpose (decision 8).  No save-format change.

Items depend on each other (E3 E4 E5 E7 E8 need E1; E4 needs E3; E7 needs E6; E8 needs E4 and E5); a selection that
leaves out a needed item is refused.

    python apply_patches15earth.py --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r15patch import apply_items, marker
import io, re

M = dict((k, marker(k)) for k in ('E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8'))
DEPENDS = {'E3': ['E1'], 'E4': ['E1', 'E3'], 'E5': ['E1'], 'E7': ['E1', 'E6'], 'E8': ['E1', 'E4', 'E5']}
TOP = 'see HorizonsDev\\content\\r12\\engine\\apply_patches15earth.py'

ITEMS = []

# =====================================================================================================================
# E1 - safe reshape
# =====================================================================================================================
E1_H = '''    // ''' + M['E1'] + ''' (rebuilt15 "earth"): ''' + TOP + '''
    bool hzWouldRecalculateAreas(PlotTypes eNewPlotType) const;
    bool hzReshape(PlotTypes eNewPlotType, TerrainTypes eNewTerrain);
    void hzMoveUnitsOff();
    void hzRefreshWaterAround();
    void hzRefreshAfterMapChange(PlotTypes eOldPlotType);
    static int s_iHzFreshWaterFidelity;
    static int s_iHzKeepUnits;   // setPlotType keeps the units while > 0 (a 4th parameter would break boost::bind users, CvGame.cpp 1510)'''

E1_CPP = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['E1'] + ''' (rebuilt15 "earth"): safe reshape - ''' + TOP + '''
// The old water <-> land path of setPlotType deleted every unit on the plot (erase -> CvUnit::kill(false)), also a unit
// whose CvUnit::build was still running.  hzReshape keeps the units and moves them once the plot is changed.
// ---------------------------------------------------------------------------------------------------------------------
int CvPlot::s_iHzFreshWaterFidelity = 0;
int CvPlot::s_iHzKeepUnits = 0;

namespace
{
    // the fresh-water terrain of the infos for a water plot iDistance from land (the largest distance not above it);
    // NO_TERRAIN when the infos have none (then the old salt terrains are used)
    TerrainTypes hzFreshWaterTerrainFor(int iDistance)
    {
        TerrainTypes eBest = NO_TERRAIN;
        int iBestDistance = 0;
        for (int iI = 0; iI < GC.getNumTerrainInfos(); iI++)
        {
            const CvTerrainInfo& kTerrain = GC.getTerrainInfo((TerrainTypes)iI);
            if (kTerrain.isWaterTerrain() && kTerrain.isFreshWaterTerrain()
            && kTerrain.getDistanceToLand() <= iDistance && kTerrain.getDistanceToLand() > iBestDistance)
            {
                eBest = (TerrainTypes)iI;
                iBestDistance = kTerrain.getDistanceToLand();
            }
        }
        return eBest;
    }
}

// the decision block of setPlotType (bRecalculate): would this water <-> land change rebuild the areas of the whole map?
bool CvPlot::hzWouldRecalculateAreas(PlotTypes eNewPlotType) const
{
    if (eNewPlotType == NO_PLOT || isWater() == (eNewPlotType == PLOT_OCEAN))
    {
        return false;   // land <-> hills / peak: no area work
    }
    const CvArea* pNewArea = NULL;
    if (eNewPlotType == PLOT_OCEAN)
    {
        foreach_(const CvPlot* plotX, cardinalDirectionAdjacent())
        {
            if (plotX->area()->isWater())
            {
                if (!pNewArea)
                {
                    pNewArea = plotX->area();
                }
                else if (pNewArea != plotX->area())
                {
                    return true;
                }
            }
        }
    }
    else
    {
        foreach_(const CvPlot* plotX, adjacent())
        {
            if (!plotX->area()->isWater())
            {
                if (!pNewArea)
                {
                    pNewArea = plotX->area();
                }
                else if (pNewArea != plotX->area())
                {
                    return true;
                }
            }
        }
    }
    const CvPlot* plotX = plotDirection(getX(), getY(), (DirectionTypes)(NUM_DIRECTION_TYPES - 1));
    const CvArea* pLastArea = plotX ? plotX->area() : NULL;
    int iAreaCount = 0;
    for (int iI = 0; iI < NUM_DIRECTION_TYPES; ++iI)
    {
        plotX = plotDirection(getX(), getY(), (DirectionTypes)iI);
        const CvArea* pCurrArea = plotX ? plotX->area() : NULL;
        if (pCurrArea != pLastArea)
        {
            iAreaCount++;
        }
        pLastArea = pCurrArea;
    }
    return iAreaCount > 2;
}

// verifyUnitValidPlot, except that a unit finding no plot dies WITH DELAY (it may be the unit whose build is running)
void CvPlot::hzMoveUnitsOff()
{
    PROFILE_FUNC();
    std::vector<CvUnit*> aUnits(beginUnits(), endUnits());
    bool bAnyMoved = false;
    foreach_(CvUnit* unitX, aUnits)
    {
        if (unitX->isDelayedDeath() || !unitX->atPlot(this) || unitX->isCargo() || unitX->isCombat())
        {
            continue;
        }
        if (!isValidDomainForLocation(*unitX) || !unitX->canEnterArea(getTeam(), area()))
        {
            bAnyMoved = true;
            if (!unitX->jumpToNearestValidPlot(false))
            {
                unitX->kill(true, NO_PLAYER, true);
            }
        }
    }
    if (bAnyMoved)
    {
        // as verifyUnitValidPlot: groups are not left split over two plots
        foreach_(CvUnit* unitX, aUnits)
        {
            if (unitX->isDelayedDeath())
            {
                continue;
            }
            const CvSelectionGroup* pGroup = unitX->getGroup();
            if (pGroup && !pGroup->isMidMove())
            {
                const CvUnit* pHeadUnit = pGroup->getHeadUnit();
                if (pHeadUnit && pHeadUnit->plot() != unitX->plot())
                {
                    unitX->joinGroup(NULL);
                }
            }
        }
    }
}

// what the river / plot-type setters leave stale (ENGINE_MAP_EARTH A.2 items 1-4): irrigation chains, trade groups,
// the fresh-water health and the can-construct cache of the cities in reach
void CvPlot::hzRefreshWaterAround()
{
    PROFILE_FUNC();
    foreach_(CvPlot* plotX, rect(1, 1))
    {
        plotX->updateIrrigated();
        plotX->updatePlotGroup();
        CvCity* pCity = plotX->getPlotCity();
        if (pCity != NULL)
        {
            pCity->updateFreshWaterHealth();   // decision 12: stale even over a reload otherwise (probe P1)
        }
    }
    // decision 12: the can-construct cache and the build list of every city in reach see the new map at once (probes
    // P2 / P3 saw them stale until the city's next turn); 3 plots = any city whose work radius can hold this plot
    foreach_(CvPlot* plotX, rect(3, 3))
    {
        CvCity* pCity = plotX->getPlotCity();
        if (pCity != NULL)
        {
            pCity->FlushCanConstructCache();
            pCity->setBuildingListInvalid();
        }
    }
}

void CvPlot::hzRefreshAfterMapChange(PlotTypes eOldPlotType)
{
    PROFILE_FUNC();
    // land <-> hills keeps the improvements: those that cannot stand on the new plot go (the r10 layer rule)
    if (!isWater() && eOldPlotType != PLOT_OCEAN && eOldPlotType != getPlotType())
    {
        if (getImprovementType() != NO_IMPROVEMENT && !canHaveImprovement(getImprovementType(), getTeam(), true))
        {
            setImprovementType(NO_IMPROVEMENT);
        }
        if (hasComplementaryImprovement())
        {
            removeInvalidComplementaries(false);
        }
    }
    hzRefreshWaterAround();
    // ''' + M['E1'] + ''': (E7 hook) canal and choke values
}

// a plot-type and / or terrain change that never kills a unit, never touches a city plot and never rebuilds the
// areas of the whole map (decision 8); returns false (and changes nothing) when refused
bool CvPlot::hzReshape(PlotTypes eNewPlotType, TerrainTypes eNewTerrain)
{
    PROFILE_FUNC();
    if (isCity())
    {
        return false;
    }
    const bool bTypeChange = eNewPlotType != NO_PLOT && eNewPlotType != getPlotType();
    if (bTypeChange && hzWouldRecalculateAreas(eNewPlotType))
    {
        return false;
    }
    const bool bWillBeWater = bTypeChange ? (eNewPlotType == PLOT_OCEAN) : isWater();
    if (eNewTerrain != NO_TERRAIN && GC.getTerrainInfo(eNewTerrain).isWaterTerrain() != bWillBeWater)
    {
        return false;   // setTerrainType would flip the plot again through the old (killing) path
    }
    if (bTypeChange && bWillBeWater && eNewTerrain == NO_TERRAIN)
    {
        // a new water plot is a fresh lake unless it joins salt water (setPlotType alone makes salt coast: probe P3)
        bool bSalt = false;
        foreach_(const CvPlot* plotX, cardinalDirectionAdjacent())
        {
            if (plotX->isWater() && !plotX->isWaterAndIsFresh())
            {
                bSalt = true;
                break;
            }
        }
        if (!bSalt)
        {
            eNewTerrain = hzFreshWaterTerrainFor(1);
        }
    }
    const PlotTypes eOldPlotType = getPlotType();
    s_iHzFreshWaterFidelity++;
    if (bTypeChange)
    {
        s_iHzKeepUnits++;
        setPlotType(eNewPlotType, true, true);
        s_iHzKeepUnits--;
    }
    if (eNewTerrain != NO_TERRAIN)
    {
        setTerrainType(eNewTerrain, true, true);
    }
    s_iHzFreshWaterFidelity--;
    hzMoveUnitsOff();
    hzRefreshAfterMapChange(eOldPlotType);
    return true;
}

'''

ITEMS.append(('E1', 'safe reshape', [
    dict(file='CvPlot.h', what='erase(bKillUnits)', mode='replace', anchor=['void erase();'],
         text='    void erase(bool bKillUnits = true); // ' + M['E1'] + ': false = keep the units (the caller moves them)'),
    dict(file='CvPlot.h', what='declarations', mode='after', anchor=['void verifyUnitValidPlot();'], text=E1_H),
    dict(file='CvPlot.cpp', what='erase head', mode='replace', anchor=['void CvPlot::erase()'],
         text='void CvPlot::erase(bool bKillUnits) // ' + M['E1']),
    dict(file='CvPlot.cpp', what='erase: units', mode='replace', func='void CvPlot::erase(',
         anchor=['algo::for_each(units_safe(), bind(CvUnit::kill, _1, false, NO_PLAYER, true));'],
         text='''    if (bKillUnits) // ''' + M['E1'] + '''
    {
        algo::for_each(units_safe(), bind(CvUnit::kill, _1, false, NO_PLAYER, true));
    }'''),
    dict(file='CvPlot.cpp', what='setPlotType: erase', mode='replace', func='void CvPlot::setPlotType(',
         anchor=['erase();'], text='        erase(s_iHzKeepUnits == 0); // ' + M['E1'] + ': hzReshape keeps the units'),
    dict(file='CvPlot.cpp', what='new functions', mode='before', anchor=['void CvPlot::nukeExplosion(int iRange, CvUnit* pNukeUnit)'],
         text=E1_CPP),
    # the Python event of a finished map work (decision 12 / the coordinator's point 4): "mapWorkCompleted"
    dict(file='CvEventReporter.h', what='declaration', mode='after',
         anchor=['void unitBuildImprovement(CvUnit* pUnit, BuildTypes eBuild, bool bFinished);'],
         text='    void hzMapWork(BuildTypes eBuild, PlayerTypes ePlayer, int iX, int iY); // ' + M['E1'] + ': Python event "mapWorkCompleted"'),
    dict(file='CvEventReporter.cpp', what='definition', mode='before',
         anchor=['void CvEventReporter::unitBuildImprovement(CvUnit* pUnit, BuildTypes eBuild, bool bFinished)'],
         text='''// ''' + M['E1'] + ''': a finished map work (PlotTypeChange / iRiverChannel build), after the map is changed
void CvEventReporter::hzMapWork(BuildTypes eBuild, PlayerTypes ePlayer, int iX, int iY)
{
    m_kPythonEventMgr.reportHzMapWork(eBuild, ePlayer, iX, iY);
}
'''),
    dict(file='CvDllPythonEvents.h', what='declaration', mode='after',
         anchor=['void reportUnitBuildImprovement(CvUnit* pUnit, BuildTypes eBuild, bool bFinished);'],
         text='    void reportHzMapWork(BuildTypes eBuild, PlayerTypes ePlayer, int iX, int iY); // ' + M['E1']),
    dict(file='CvDllPythonEvents.cpp', what='definition', mode='before',
         anchor=['void CvDllPythonEvents::reportGoodyReceived(PlayerTypes ePlayer, CvPlot *pGoodyPlot, CvUnit *pGoodyUnit, GoodyTypes eGoodyType)'],
         text='''// ''' + M['E1'] + ''': Python event "mapWorkCompleted" (iBuild, iPlayer, iX, iY); BUG's event manager ignores it unless a
// handler is registered (BugEventManager._handleDefaultEvent)
void CvDllPythonEvents::reportHzMapWork(BuildTypes eBuild, PlayerTypes ePlayer, int iX, int iY)
{
    EventArgs eventData;
    eventData
        .arg("event", "mapWorkCompleted")
        .arg("eBuild", eBuild)
        .arg("ePlayer", ePlayer)
        .arg("iX", iX)
        .arg("iY", iY);
    postEvent(eventData, "mapWorkCompleted");
}
'''),
]))

# =====================================================================================================================
# E2 - repair after a whole-map area rebuild
# CvMap::recalculateAreas deletes every CvArea.  processArea moves tiles, units, cities and their buildings' area
# health / happiness / specialists / yield modifiers / power into the new areas, but NOT the home-area flags (set only
# when a capital moves, CvPlayer.cpp ~11509) and NOT the buildings' AreaMaintenanceModifier / OtherAreaMaintenance-
# Modifier (CvPlayer::processBuilding ~7567-7578).  Both are put back here, with the same players and conditions as
# CvCity::processBuilding -> CvPlayer::processBuilding (owner, or team members for bTeamShare; active, not religiously
# limited).  Python's CyArea.changeCleanPowerCount totals (one random event) cannot be rebuilt and stay lost.
# =====================================================================================================================
E2_CPP = '''// ''' + M['E2'] + ''' (rebuilt15 "earth"): ''' + TOP + '''
// After a whole-map area rebuild in a running game: home areas from the capitals, and the buildings' area maintenance
// modifiers, which processArea does not carry into the new areas.
void CvMap::hzRepairAreasAfterRecalculation()
{
    PROFILE_FUNC();
    if (!GC.getGame().isFinalInitialized())
    {
        return; // map building or loading: nothing has been put into the areas yet
    }
    for (int iI = 0; iI < MAX_PLAYERS; iI++)
    {
        CvPlayer& kPlayer = GET_PLAYER((PlayerTypes)iI);
        if (kPlayer.isAlive())
        {
            CvCity* pCapital = kPlayer.getCapitalCity();
            if (pCapital != NULL && pCapital->area() != NULL)
            {
                pCapital->area()->setHomeArea((PlayerTypes)iI, NULL);
            }
        }
    }
    for (int iOwner = 0; iOwner < MAX_PLAYERS; iOwner++)
    {
        CvPlayer& kOwner = GET_PLAYER((PlayerTypes)iOwner);
        if (!kOwner.isAlive())
        {
            continue;
        }
        foreach_(const CvCity* pCity, kOwner.cities())
        {
            CvArea* pCityArea = pCity->area();
            if (pCityArea == NULL)
            {
                continue;
            }
            foreach_(const BuildingTypes eBuilding, pCity->getHasBuildings())
            {
                if (pCity->isDisabledBuilding(eBuilding) || pCity->isReligiouslyLimitedBuilding(eBuilding))
                {
                    continue;
                }
                const CvBuildingInfo& kBuilding = GC.getBuildingInfo(eBuilding);
                const int iArea = kBuilding.getAreaMaintenanceModifier();
                const int iOther = kBuilding.getOtherAreaMaintenanceModifier();
                if (iArea == 0 && iOther == 0)
                {
                    continue;
                }
                for (int iP = 0; iP < MAX_PLAYERS; iP++)
                {
                    if (!GET_PLAYER((PlayerTypes)iP).isAliveAndTeam(pCity->getTeam()) || (iP != iOwner && !kBuilding.isTeamShare()))
                    {
                        continue;
                    }
                    pCityArea->changeMaintenanceModifier((PlayerTypes)iP, iArea);
                    if (iOther != 0)
                    {
                        foreach_(CvArea* pLoopArea, areas())
                        {
                            if (pLoopArea != pCityArea)
                            {
                                pLoopArea->changeMaintenanceModifier((PlayerTypes)iP, iOther);
                            }
                        }
                    }
                }
            }
        }
    }
}

'''

ITEMS.append(('E2', 'repair after a whole-map area rebuild', [
    dict(file='CvMap.h', what='declaration', mode='after', anchor=['void recalculateAreas();'],
         text='    void hzRepairAreasAfterRecalculation(); // ' + M['E2']),
    dict(file='CvMap.cpp', what='call', mode='after', func='void CvMap::recalculateAreas()', anchor=['calculateAreas();'],
         text='    hzRepairAreasAfterRecalculation(); // ' + M['E2'] + ': home areas and area maintenance of a running game'),
    dict(file='CvMap.cpp', what='function', mode='before', anchor=['void CvMap::resetPathDistance()'], text=E2_CPP),
]))

# =====================================================================================================================
# E3 - lake fidelity (only while a reshape runs: the old Python / event paths keep their old behaviour)
# setPlotType re-terrains the water neighbours of a changed plot through setClimateAppropriateWaterTerrain, which only
# knows salt coast / sea / ocean: a TERRAIN_LAKE next to a new polder became salt TERRAIN_COAST.
# =====================================================================================================================
ITEMS.append(('E3', 'lake fidelity during a reshape', [
    dict(file='CvPlot.cpp', what='fresh terrains stay fresh', mode='before',
         func='int CvPlot::setClimateAppropriateWaterTerrain(const int iDistance, ClimateZoneTypes eClimate)',
         anchor=['// Coast'],
         text='''    // ''' + M['E3'] + ''': during a reshape (hzReshape) a fresh-water plot keeps a fresh-water terrain for its new distance
    if (s_iHzFreshWaterFidelity > 0 && getTerrainType() != NO_TERRAIN && GC.getTerrainInfo(getTerrainType()).isFreshWaterTerrain())
    {
        const TerrainTypes eHzFresh = hzFreshWaterTerrainFor(iDistance);
        if (eHzFresh != NO_TERRAIN)
        {
            if (eHzFresh != getTerrainType())
            {
                setTerrainType(eHzFresh);
            }
            return iDistance;
        }
    }
'''),
]))

# =====================================================================================================================
# E4 - build tag PlotTypeChange
# =====================================================================================================================
E4_CANRESHAPE = '''// ''' + M['E4'] + ''': may a build of team eTeam change this plot to eNewPlotType (with eNewTerrain, NO_TERRAIN = none)?
// The rules of ENGINE_MAP_EARTH B.4 and DECISIONS_R12 8.
namespace
{
    // a city plot or an improvement (any layer) that needs a river side
    bool hzNeedsRiverSide(const CvPlot& kPlot)
    {
        if (kPlot.isCity())
        {
            return true;
        }
        for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
        {
            const ImprovementTypes eLayer = kPlot.getImprovementInLayer(iLayer);
            if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).isRequiresRiverSide())
            {
                return true;
            }
        }
        return false;
    }

    // the river sides of kPlot (its four edges carrying a river with LAND on the other side) other than the edge towards
    // pExcept; bEdgeToExcept = that edge carries a river.  Edges: south = own NOfRiver, east = own WOfRiver, north = the
    // northern plot's NOfRiver, west = the western plot's WOfRiver.
    int hzRiverSidesExcept(const CvPlot& kPlot, const CvPlot* pExcept, bool& bEdgeToExcept)
    {
        bEdgeToExcept = false;
        const int iX = kPlot.getX();
        const int iY = kPlot.getY();
        const CvPlot* pNorth = GC.getMap().plot(iX, iY + 1);
        const CvPlot* pSouth = GC.getMap().plot(iX, iY - 1);
        const CvPlot* pEast = GC.getMap().plot(iX + 1, iY);
        const CvPlot* pWest = GC.getMap().plot(iX - 1, iY);
        const bool abFlag[4] = { kPlot.isNOfRiver(), kPlot.isWOfRiver(), pNorth != NULL && pNorth->isNOfRiver(), pWest != NULL && pWest->isWOfRiver() };
        const CvPlot* apOther[4] = { pSouth, pEast, pNorth, pWest };
        int iCount = 0;
        for (int iI = 0; iI < 4; iI++)
        {
            if (!abFlag[iI] || apOther[iI] == NULL)
            {
                continue;
            }
            if (apOther[iI] == pExcept)
            {
                bEdgeToExcept = true;
            }
            else if (!apOther[iI]->isWater())
            {
                iCount++;
            }
        }
        return iCount;
    }
}

bool CvPlot::hzCanReshape(PlotTypes eNewPlotType, TerrainTypes eNewTerrain, TeamTypes eTeam) const
{
    if (eNewPlotType == NO_PLOT || eNewPlotType == PLOT_PEAK || eNewPlotType == getPlotType() || getPlotType() == PLOT_PEAK)
    {
        return false;
    }
    // never a city plot, never a resource (it would be erased or invalid), only in the builder's own territory, no
    // foreign units on the plot, never a whole-map area rebuild (decision 8)
    if (isCity() || getBonusType() != NO_BONUS || eTeam == NO_TEAM || getTeam() != eTeam)
    {
        return false;
    }
    foreach_(const CvUnit* pLoopUnit, units())
    {
        if (pLoopUnit->getTeam() != eTeam)
        {
            return false;
        }
    }
    if (hzWouldRecalculateAreas(eNewPlotType))
    {
        return false;
    }
    if (isWater())
    {
        // reclaim: shallow water beside land becomes flat land of a land terrain; a water plot stays for the sea workers
        if (eNewPlotType != PLOT_LAND || GC.getTerrainInfo(getTerrainType()).getDistanceToLand() != 1 || !isAdjacentToLand())
        {
            return false;
        }
        if (eNewTerrain != NO_TERRAIN && GC.getTerrainInfo(eNewTerrain).isWaterTerrain())
        {
            return false;
        }
        foreach_(const CvPlot* plotX, adjacent())
        {
            if (plotX->isWater())
            {
                return true;
            }
        }
        return false;
    }
    if (eNewPlotType == PLOT_OCEAN)
    {
        // reservoir: flat land becomes a FRESH-water terrain (decision 8), joins only fresh water, keeps a land plot for
        // the workers, and never takes a river from a neighbouring city or river-side improvement (decision 8)
        if (getPlotType() != PLOT_LAND || eNewTerrain == NO_TERRAIN
        || !GC.getTerrainInfo(eNewTerrain).isWaterTerrain() || !GC.getTerrainInfo(eNewTerrain).isFreshWaterTerrain())
        {
            return false;
        }
        const CvArea* pJoinedLake = NULL;
        foreach_(const CvPlot* plotX, cardinalDirectionAdjacent())
        {
            if (plotX->isWater())
            {
                if (!plotX->isWaterAndIsFresh())
                {
                    return false;
                }
                pJoinedLake = plotX->area();   // one water area only (no whole-map rebuild, tested above)
            }
        }
        // decision 11.2: the lake a reservoir makes or enlarges has at most HZ_RESERVOIR_MAX_LAKE plots (no define = no cap)
        const int iHzMaxLake = GC.getDefineINT("HZ_RESERVOIR_MAX_LAKE", -1);
        if (iHzMaxLake >= 0 && 1 + (pJoinedLake != NULL ? pJoinedLake->getNumTiles() : 0) > iHzMaxLake)
        {
            return false;
        }
        // decision 18.1 (replaces the stricter rule of rc1): refused only if a CARDINAL neighbour that needs a river side
        // (a city plot, or an improvement in any layer with bRequiresRiverSide) has a river on its side towards this plot and
        // no other river side left - every side of a flooded plot stops counting (erase / setPlotType 6802-6814 drop the
        // flags, updateRiverCrossing ignores an edge with water on one side). River side is cardinal: diagonal neighbours keep it.
        foreach_(const CvPlot* plotX, cardinalDirectionAdjacent())
        {
            bool bHzEdgeToThis = false;
            if (hzNeedsRiverSide(*plotX) && hzRiverSidesExcept(*plotX, this, bHzEdgeToThis) == 0 && bHzEdgeToThis)
            {
                return false;
            }
        }
        foreach_(const CvPlot* plotX, adjacent())
        {
            if (!plotX->isWater())
            {
                return true;
            }
        }
        return false;
    }
    // level hills / raise hills: a land terrain or none
    return eNewTerrain == NO_TERRAIN || !GC.getTerrainInfo(eNewTerrain).isWaterTerrain();
}

// ''' + M['E4'] + ''': a finished PlotTypeChange build.  Inside CvUnit::build it waits (s_iHzUnitBuildDepth) until the
// builder is done with the plot; any other caller of changeBuildProgress applies it at once.
int CvPlot::s_iHzUnitBuildDepth = 0;

namespace
{
    CvPlot* g_pHzPendingReshapePlot = NULL;
    BuildTypes g_eHzPendingReshapeBuild = NO_BUILD;
}

void CvPlot::hzApplyReshapeBuild(BuildTypes eBuild)
{
    PROFILE_FUNC();
    const CvBuildInfo& kBuild = GC.getBuildInfo(eBuild);
    if (!hzReshape(kBuild.getPlotTypeChange(), (TerrainTypes)kBuild.getTerrainChange()))
    {
        return; // refused at the last moment (canBuild allowed it at the start of the same call, so this should not happen)
    }
    if (kBuild.getFeatureChange() != NO_FEATURE)
    {
        setFeatureType((FeatureTypes)kBuild.getFeatureChange());
    }
    CvEventReporter::getInstance().hzMapWork(eBuild, getOwner(), getX(), getY());
}

void CvPlot::hzDeferReshapeBuild(BuildTypes eBuild)
{
    if (g_pHzPendingReshapePlot != NULL)
    {
        hzApplyPendingReshape();
    }
    g_pHzPendingReshapePlot = this;
    g_eHzPendingReshapeBuild = eBuild;
}

void CvPlot::hzApplyPendingReshape()
{
    if (g_pHzPendingReshapePlot != NULL)
    {
        CvPlot* pPlot = g_pHzPendingReshapePlot;
        const BuildTypes eBuild = g_eHzPendingReshapeBuild;
        g_pHzPendingReshapePlot = NULL;
        g_eHzPendingReshapeBuild = NO_BUILD;
        pPlot->hzApplyReshapeBuild(eBuild);
    }
}

'''

E4_H = '''    // ''' + M['E4'] + ''': the PlotTypeChange build
    bool hzCanReshape(PlotTypes eNewPlotType, TerrainTypes eNewTerrain, TeamTypes eTeam) const;
    void hzApplyReshapeBuild(BuildTypes eBuild);
    void hzDeferReshapeBuild(BuildTypes eBuild);
    static void hzApplyPendingReshape();
    static int s_iHzUnitBuildDepth;'''

ITEMS.append(('E4', 'build tag PlotTypeChange', [
    dict(file='CvInfos.h', what='accessor', mode='after', anchor=['void copyNonDefaults(const CvBuildInfo* pClassInfo);'],
         text='    PlotTypes getPlotTypeChange() const { return m_eHzPlotTypeChange; } // ' + M['E4'] + ': <PlotTypeChange>, read by hand'),
    dict(file='CvInfos.h', what='member', mode='after', anchor=['std::vector<PlaceBonusTypes> m_aPlaceBonusTypes;'],
         text='    PlotTypes m_eHzPlotTypeChange; // ' + M['E4']),
    dict(file='CvInfos.cpp', what='constructor', mode='after', func='CvBuildInfo::CvBuildInfo() :', anchor=[',m_bDisabled(false)'],
         text=',m_eHzPlotTypeChange(NO_PLOT) // ' + M['E4']),
    dict(file='CvInfos.cpp', what='read', mode='after', func='bool CvBuildInfo::read(CvXMLLoadUtility* pXML)',
         anchor=['m_iFeatureChange = pXML->GetInfoClass(szTextVal);'],
         text='''    // ''' + M['E4'] + ''': read by hand (through CvInfoUtil the asset checksum of XML without the tag would change)
    szTextVal = "";
    pXML->GetOptionalChildXmlValByName(szTextVal, L"PlotTypeChange");
    m_eHzPlotTypeChange = szTextVal == "PLOT_LAND" ? PLOT_LAND : szTextVal == "PLOT_HILLS" ? PLOT_HILLS : szTextVal == "PLOT_OCEAN" ? PLOT_OCEAN : NO_PLOT;
    if (m_eHzPlotTypeChange == NO_PLOT && !szTextVal.empty() && szTextVal != "NONE")
    {
        FErrorMsg(CvString::format("%s: PlotTypeChange %s unknown (PLOT_LAND, PLOT_HILLS or PLOT_OCEAN)", getType(), szTextVal.c_str()).c_str());
    }'''),
    dict(file='CvInfos.cpp', what='copyNonDefaults', mode='after', func='void CvBuildInfo::copyNonDefaults(const CvBuildInfo* pClassInfo)',
         anchor=['if (getFeatureChange() == iTextDefault) m_iFeatureChange = pClassInfo->getFeatureChange();'],
         text='    if (m_eHzPlotTypeChange == NO_PLOT) m_eHzPlotTypeChange = pClassInfo->getPlotTypeChange(); // ' + M['E4']),
    dict(file='CvInfos.cpp', what='checksum', mode='after', func='void CvBuildInfo::getCheckSum(uint32_t &iSum) const',
         anchor=['CheckSum(iSum, m_iFeatureChange);'],
         text='''    if (m_eHzPlotTypeChange != NO_PLOT) // ''' + M['E4'] + ''': only when used - XML without the tag keeps its checksum
    {
        CheckSum(iSum, (int)m_eHzPlotTypeChange);
    }'''),
    dict(file='CvPlot.h', what='declarations', mode='after', anchor=['void verifyUnitValidPlot();'], text=E4_H),
    dict(file='CvPlot.cpp', what='functions', mode='before', anchor=['void CvPlot::nukeExplosion(int iRange, CvUnit* pNukeUnit)'],
         text=E4_CANRESHAPE),
    dict(file='CvPlot.cpp', what='canBuild', mode='before',
         func='bool CvPlot::canBuild(BuildTypes eBuild, PlayerTypes ePlayer, bool bTestVisible, bool bIncludePythonOverrides) const',
         anchor=['return bValid;'],
         text='''    // ''' + M['E4'] + ''': a plot-type change (reclaim shallow water, flood a reservoir, level / raise hills)
    if (info.getPlotTypeChange() != NO_PLOT)
    {
        if (!hzCanReshape(info.getPlotTypeChange(), (TerrainTypes)info.getTerrainChange(), GET_PLAYER(ePlayer).getTeam()))
        {
            return false;
        }
        bValid = true;
    }
'''),
    dict(file='CvPlot.cpp', what='completion: no placeholder improvement', mode='after',
         func='bool CvPlot::changeBuildProgress(BuildTypes eBuild, int iChange, TeamTypes eTeam)',
         anchor=['&& GC.getBuildInfo(eBuild).getFeatureChange() == NO_FEATURE'],
         text='            &&  GC.getBuildInfo(eBuild).getPlotTypeChange() == NO_PLOT // ' + M['E4']),
    dict(file='CvPlot.cpp', what='completion: the reshape', mode='before',
         func='bool CvPlot::changeBuildProgress(BuildTypes eBuild, int iChange, TeamTypes eTeam)',
         anchor=['// Set feature/terrain after removal of existing feature if necessary'],
         text='''            // ''' + M['E4'] + ''': the plot-type change brings its own terrain / feature; inside CvUnit::build it waits
            // until the builder is done with the plot (the units are moved, never deleted)
            if (GC.getBuildInfo(eBuild).getPlotTypeChange() != NO_PLOT)
            {
                if (s_iHzUnitBuildDepth > 0)
                {
                    hzDeferReshapeBuild(eBuild);
                }
                else
                {
                    hzApplyReshapeBuild(eBuild);
                }
                return true;
            }
'''),
    dict(file='CvUnit.cpp', what='build: depth', mode='replace', func='bool CvUnit::build(BuildTypes eBuild)',
         anchor=['bool bFinished = plot()->changeBuildProgress(eBuild, workRate(false), getOwner());'],
         text='''    CvPlot::s_iHzUnitBuildDepth++; // ''' + M['E4'] + ''': a finished plot-type change waits for the end of this call
    bool bFinished = plot()->changeBuildProgress(eBuild, workRate(false), getOwner());
    CvPlot::s_iHzUnitBuildDepth--;'''),
    dict(file='CvUnit.cpp', what='build: apply', mode='before', func='bool CvUnit::build(BuildTypes eBuild)',
         anchor=['CvEventReporter::getInstance().unitBuildImprovement(this, eBuild, bFinished);'],
         text='''    // ''' + M['E4'] + ''': the plot-type change of a finished build (this unit may be moved off the plot by it)
    CvPlot::hzApplyPendingReshape();
'''),
]))

# =====================================================================================================================
# E5 - build tag iRiverChannel
# =====================================================================================================================
E5_H = '''    // ''' + M['E5'] + ''': the river channel build (sides / flows are CardinalDirectionTypes)
    bool hzFindChannelEdge(CardinalDirectionTypes& eSide, CardinalDirectionTypes& eFlow) const;
    bool hzDigRiverChannel();
    bool hzChannelCapReached(PlayerTypes ePlayer) const;'''

E5_CPP = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['E5'] + ''': the river channel - ''' + TOP + '''
// A corner is named by the plot whose SOUTH-EAST corner it is (the corner walk of CvMapGenerator::doRiver).  Edges at
// corner (x, y): up = east edge of plot (x, y) (its WOfRiver; NORTH flows away from the corner), down = east edge of
// plot (x, y-1) (SOUTH flows away), left = south edge of plot (x, y) (its NOfRiver; WEST flows away), right = south edge
// of plot (x+1, y) (EAST flows away).
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    struct HzRiverCorner
    {
        int iEdges;         // river edges meeting at the corner
        int iIn;            // ... flowing into it
        bool bFreshWater;   // a fresh-water plot touches the corner
    };

    HzRiverCorner hzRiverCornerAt(int iX, int iY)
    {
        HzRiverCorner k;
        k.iEdges = 0;
        k.iIn = 0;
        k.bFreshWater = false;
        const CvPlot* pNW = GC.getMap().plot(iX, iY);
        const CvPlot* pNE = GC.getMap().plot(iX + 1, iY);
        const CvPlot* pSW = GC.getMap().plot(iX, iY - 1);
        const CvPlot* pSE = GC.getMap().plot(iX + 1, iY - 1);
        if (pNW != NULL && pNW->isWOfRiver())
        {
            k.iEdges++;
            k.iIn += pNW->getRiverNSDirection() == CARDINALDIRECTION_SOUTH ? 1 : 0;
        }
        if (pSW != NULL && pSW->isWOfRiver())
        {
            k.iEdges++;
            k.iIn += pSW->getRiverNSDirection() == CARDINALDIRECTION_NORTH ? 1 : 0;
        }
        if (pNW != NULL && pNW->isNOfRiver())
        {
            k.iEdges++;
            k.iIn += pNW->getRiverWEDirection() == CARDINALDIRECTION_EAST ? 1 : 0;
        }
        if (pNE != NULL && pNE->isNOfRiver())
        {
            k.iEdges++;
            k.iIn += pNE->getRiverWEDirection() == CARDINALDIRECTION_WEST ? 1 : 0;
        }
        k.bFreshWater = pNW != NULL && pNW->isWaterAndIsFresh() || pNE != NULL && pNE->isWaterAndIsFresh()
                     || pSW != NULL && pSW->isWaterAndIsFresh() || pSE != NULL && pSE->isWaterAndIsFresh();
        return k;
    }
}

// The edge a channel build on this plot digs (the same answer for canBuild, the completion and the AI forecast):
// - this plot: land, not a peak, not a city plot, none of its four sides a river yet (one channel per plot);
// - a side whose other plot is land and one of whose two end corners touches a river or a fresh-water plot;
// - best: the other plot is a city of this plot's owner (8), the side extends a river (4), the other plot is not on a
//   river yet (2); ties: north, east, south, west.  No random number is drawn.
// - flow: into the fresh water / away from a corner a river flows into (downstream) / into a river's source corner.
bool CvPlot::hzFindChannelEdge(CardinalDirectionTypes& eSide, CardinalDirectionTypes& eFlow) const
{
    eSide = NO_CARDINALDIRECTION;
    eFlow = NO_CARDINALDIRECTION;
    if (isWater() || getPlotType() == PLOT_PEAK || isCity())
    {
        return false;
    }
    const int iX = getX();
    const int iY = getY();
    const CvPlot* pNorth = GC.getMap().plot(iX, iY + 1);
    const CvPlot* pWest = GC.getMap().plot(iX - 1, iY);
    if (isNOfRiver() || isWOfRiver() || pNorth != NULL && pNorth->isNOfRiver() || pWest != NULL && pWest->isWOfRiver())
    {
        return false;
    }
    int iBestScore = 0;
    for (int iSide = 0; iSide < NUM_CARDINALDIRECTION_TYPES; iSide++)
    {
        // the other plot, corner A (where a flow EAST / NORTH starts) and corner B (where it ends)
        const CvPlot* pOther = NULL;
        int iAX = 0, iAY = 0, iBX = 0, iBY = 0;
        switch (iSide)
        {
            case CARDINALDIRECTION_NORTH:
                pOther = pNorth;
                iAX = iX - 1; iAY = iY + 1; iBX = iX; iBY = iY + 1;
                break;
            case CARDINALDIRECTION_EAST:
                pOther = GC.getMap().plot(iX + 1, iY);
                iAX = iX; iAY = iY; iBX = iX; iBY = iY + 1;
                break;
            case CARDINALDIRECTION_SOUTH:
                pOther = GC.getMap().plot(iX, iY - 1);
                iAX = iX - 1; iAY = iY; iBX = iX; iBY = iY;
                break;
            default:
                pOther = pWest;
                iAX = iX - 1; iAY = iY; iBX = iX - 1; iBY = iY + 1;
                break;
        }
        if (pOther == NULL || pOther->isWater())
        {
            continue;
        }
        const HzRiverCorner kA = hzRiverCornerAt(iAX, iAY);
        const HzRiverCorner kB = hzRiverCornerAt(iBX, iBY);
        const bool bA = kA.iEdges > 0 || kA.bFreshWater;
        const bool bB = kB.iEdges > 0 || kB.bFreshWater;
        if (!bA && !bB)
        {
            continue;
        }
        int iScore = 1;
        if (pOther->getPlotCity() != NULL && pOther->getOwner() == getOwner())
        {
            iScore += 8;
        }
        if (kA.iEdges > 0 || kB.iEdges > 0)
        {
            iScore += 4;
        }
        if (!pOther->isRiver())
        {
            iScore += 2;
        }
        if (iScore > iBestScore)
        {
            iBestScore = iScore;
            eSide = (CardinalDirectionTypes)iSide;
            bool bIntoA;
            if (bA && !bB)
            {
                bIntoA = !(kA.iEdges > 0 && kA.iIn > 0);    // continue downstream away from A, else feed A
            }
            else if (bB && !bA)
            {
                bIntoA = kB.iEdges > 0 && kB.iIn > 0;       // continue downstream away from B, else feed B
            }
            else
            {
                bIntoA = kA.bFreshWater && !kB.bFreshWater; // two waters joined: into the lake, else towards B
            }
            const bool bVertical = iSide == CARDINALDIRECTION_EAST || iSide == CARDINALDIRECTION_WEST;
            eFlow = bVertical ? (bIntoA ? CARDINALDIRECTION_SOUTH : CARDINALDIRECTION_NORTH)
                              : (bIntoA ? CARDINALDIRECTION_WEST : CARDINALDIRECTION_EAST);
        }
    }
    return eSide != NO_CARDINALDIRECTION;
}

bool CvPlot::hzDigRiverChannel()
{
    PROFILE_FUNC();
    CardinalDirectionTypes eSide, eFlow;
    if (!hzFindChannelEdge(eSide, eFlow))
    {
        return false;
    }
    const int iX = getX();
    const int iY = getY();
    CvPlot* pOwner = NULL;  // the plot whose flag holds the edge
    CvPlot* pOther = NULL;  // the plot across the edge
    bool bNorthFlag = false;
    switch (eSide)
    {
        case CARDINALDIRECTION_NORTH: pOwner = GC.getMap().plot(iX, iY + 1); pOther = pOwner; bNorthFlag = true; break;
        case CARDINALDIRECTION_EAST: pOwner = this; pOther = GC.getMap().plot(iX + 1, iY); bNorthFlag = false; break;
        case CARDINALDIRECTION_SOUTH: pOwner = this; pOther = GC.getMap().plot(iX, iY - 1); bNorthFlag = true; break;
        default: pOwner = GC.getMap().plot(iX - 1, iY); pOther = pOwner; bNorthFlag = false; break;
    }
    if (pOwner == NULL || pOther == NULL)
    {
        return false;
    }
    // river id: only the map generator reads it; take a neighbouring river's, else a new one
    if (pOwner->getRiverID() == -1)
    {
        int iRiverID = -1;
        foreach_(const CvPlot* plotX, rect(1, 1))
        {
            if (plotX->getRiverID() != -1)
            {
                iRiverID = plotX->getRiverID();
                break;
            }
        }
        if (iRiverID == -1)
        {
            iRiverID = GC.getMap().getNextRiverID();
            GC.getMap().incrementNextRiverID();
        }
        pOwner->setRiverID(iRiverID);
    }
    if (bNorthFlag)
    {
        pOwner->setNOfRiver(true, eFlow);
    }
    else
    {
        pOwner->setWOfRiver(true, eFlow);
    }
    hzRefreshWaterAround();
    pOther->hzRefreshWaterAround();
    return true;
}

// decision 11.2: Dig Channel is refused when the 5 x 5 square round the builder's nearest own city (same land area) already
// holds HZ_CHANNEL_EDGES_PER_CITY river edges, natural or dug (each edge is one flag of one plot of the square). No define
// (or a negative value) = no cap; no own city on this land = no cap.
bool CvPlot::hzChannelCapReached(PlayerTypes ePlayer) const
{
    const int iCap = GC.getDefineINT("HZ_CHANNEL_EDGES_PER_CITY", -1);
    if (iCap < 0 || ePlayer == NO_PLAYER)
    {
        return false;
    }
    const CvCity* pCity = GC.getMap().findCity(getX(), getY(), ePlayer, NO_TEAM, true);
    if (pCity == NULL)
    {
        return false;
    }
    int iEdges = 0;
    foreach_(const CvPlot* plotX, pCity->plot()->rect(2, 2))
    {
        iEdges += (plotX->isNOfRiver() ? 1 : 0) + (plotX->isWOfRiver() ? 1 : 0);
    }
    return iEdges >= iCap;
}

'''

ITEMS.append(('E5', 'build tag iRiverChannel', [
    dict(file='CvInfos.h', what='accessor', mode='after', anchor=['void copyNonDefaults(const CvBuildInfo* pClassInfo);'],
         text='    int getRiverChannel() const { return m_iHzRiverChannel; } // ' + M['E5'] + ': <iRiverChannel>, read by hand'),
    dict(file='CvInfos.h', what='member', mode='after', anchor=['std::vector<PlaceBonusTypes> m_aPlaceBonusTypes;'],
         text='    int m_iHzRiverChannel; // ' + M['E5']),
    dict(file='CvInfos.cpp', what='constructor', mode='after', func='CvBuildInfo::CvBuildInfo() :', anchor=[',m_bDisabled(false)'],
         text=',m_iHzRiverChannel(0) // ' + M['E5']),
    dict(file='CvInfos.cpp', what='read', mode='after', func='bool CvBuildInfo::read(CvXMLLoadUtility* pXML)',
         anchor=['m_iFeatureChange = pXML->GetInfoClass(szTextVal);'],
         text='    pXML->GetOptionalChildXmlValByName(&m_iHzRiverChannel, L"iRiverChannel"); // ' + M['E5'] + ': read by hand (checksum)'),
    dict(file='CvInfos.cpp', what='copyNonDefaults', mode='after', func='void CvBuildInfo::copyNonDefaults(const CvBuildInfo* pClassInfo)',
         anchor=['if (getFeatureChange() == iTextDefault) m_iFeatureChange = pClassInfo->getFeatureChange();'],
         text='    if (m_iHzRiverChannel == 0) m_iHzRiverChannel = pClassInfo->getRiverChannel(); // ' + M['E5']),
    dict(file='CvInfos.cpp', what='checksum', mode='after', func='void CvBuildInfo::getCheckSum(uint32_t &iSum) const',
         anchor=['CheckSum(iSum, m_iFeatureChange);'],
         text='''    if (m_iHzRiverChannel != 0) // ''' + M['E5'] + ''': only when used
    {
        CheckSum(iSum, m_iHzRiverChannel);
    }'''),
    dict(file='CvPlot.h', what='declarations', mode='after', anchor=['void verifyUnitValidPlot();'], text=E5_H),
    dict(file='CvPlot.cpp', what='functions', mode='before', anchor=['void CvPlot::nukeExplosion(int iRange, CvUnit* pNukeUnit)'],
         text=E5_CPP),
    dict(file='CvPlot.cpp', what='canBuild', mode='before',
         func='bool CvPlot::canBuild(BuildTypes eBuild, PlayerTypes ePlayer, bool bTestVisible, bool bIncludePythonOverrides) const',
         anchor=['return bValid;'],
         text='''    // ''' + M['E5'] + ''': a river channel - legal in own territory where the engine finds an edge to dig
    if (info.getRiverChannel() > 0)
    {
        CardinalDirectionTypes eHzSide, eHzFlow;
        if (getTeam() != GET_PLAYER(ePlayer).getTeam() || !hzFindChannelEdge(eHzSide, eHzFlow) || hzChannelCapReached(ePlayer))
        {
            return false;
        }
        bValid = true;
    }
'''),
    dict(file='CvPlot.cpp', what='completion: no placeholder improvement', mode='after',
         func='bool CvPlot::changeBuildProgress(BuildTypes eBuild, int iChange, TeamTypes eTeam)',
         anchor=['&& GC.getBuildInfo(eBuild).getFeatureChange() == NO_FEATURE'],
         text='            &&  GC.getBuildInfo(eBuild).getRiverChannel() == 0 // ' + M['E5']),
    dict(file='CvPlot.cpp', what='completion: dig', mode='before',
         func='bool CvPlot::changeBuildProgress(BuildTypes eBuild, int iChange, TeamTypes eTeam)',
         anchor=['// Set feature/terrain after removal of existing feature if necessary'],
         text='''            // ''' + M['E5'] + ''': the river edge the engine chose (the same function canBuild asked)
            if (GC.getBuildInfo(eBuild).getRiverChannel() > 0 && hzDigRiverChannel())
            {
                CvEventReporter::getInstance().hzMapWork(eBuild, getOwner(), getX(), getY());
            }
'''),
]))

# =====================================================================================================================
# E6 - canal chains on bCanMoveSeaUnits (no live improvement carries the tag: nothing changes until content uses it)
# =====================================================================================================================
E6_CPP = '''// ''' + M['E6'] + ''': canal tiles - ''' + TOP + '''
bool CvPlot::hzHasCanalNeighbour() const
{
    foreach_(const CvPlot* plotX, cardinalDirectionAdjacent())
    {
        if (!plotX->isWater() && plotX->isCanMoveSeaUnits())
        {
            return true;
        }
    }
    return false;
}

// a ship may use a canal tile that is unowned, its own team's, open to it by open borders, or of a vassal / master
bool CvPlot::hzIsCanalOpenTo(TeamTypes eTeam) const
{
    const TeamTypes eOwner = getTeam();
    if (eOwner == NO_TEAM || eOwner == eTeam || eTeam == NO_TEAM)
    {
        return true;
    }
    return GET_TEAM(eTeam).isOpenBorders(eOwner) || GET_TEAM(eOwner).isVassal(eTeam) || GET_TEAM(eTeam).isVassal(eOwner);
}

'''

ITEMS.append(('E6', 'canal chains', [
    dict(file='CvPlot.h', what='declarations', mode='after', anchor=['void verifyUnitValidPlot();'],
         text='''    // ''' + M['E6'] + ''': canal tiles (improvements with bCanMoveSeaUnits)
    bool hzHasCanalNeighbour() const;
    bool hzIsCanalOpenTo(TeamTypes eTeam) const;'''),
    dict(file='CvPlot.cpp', what='functions', mode='before', anchor=['void CvPlot::nukeExplosion(int iRange, CvUnit* pNukeUnit)'],
         text=E6_CPP),
    dict(file='CvPlot.cpp', what='canHaveImprovement: chain', mode='replace',
         func='bool CvPlot::canHaveImprovement(ImprovementTypes eImprovement, TeamTypes eTeam, bool bPotential, bool bUpgradeCheck) const',
         anchor=['|| pInfo.isCanMoveSeaUnits() && !isCoastalLand())'],
         text='    || pInfo.isCanMoveSeaUnits() && !isCoastalLand() && !hzHasCanalNeighbour()) // ' + M['E6'] + ': or beside a canal tile'),
    dict(file='CvPlot.cpp', what='setImprovementType: ships leave, trade group', mode='replace',
         func='void CvPlot::changeImprovementInLayer(int iLayer, ImprovementTypes eNewImprovement)',
         anchor=['if (NO_IMPROVEMENT != eOldImprovement && GC.getImprovementInfo(eOldImprovement).isActsAsCity())',
                 '{',
                 'verifyUnitValidPlot();',
                 '}'],
         text='''        if (NO_IMPROVEMENT != eOldImprovement && (GC.getImprovementInfo(eOldImprovement).isActsAsCity() || GC.getImprovementInfo(eOldImprovement).isCanMoveSeaUnits())) // ''' + M['E6'] + '''
        {
            verifyUnitValidPlot();
        }
        // ''' + M['E6'] + ''': a canal tile joins / leaves the owner's trade network (isNetworkTerrain)
        if (NO_IMPROVEMENT != eOldImprovement && GC.getImprovementInfo(eOldImprovement).isCanMoveSeaUnits()
        ||  NO_IMPROVEMENT != eNewImprovement && GC.getImprovementInfo(eNewImprovement).isCanMoveSeaUnits())
        {
            updatePlotGroup();
        }'''),
    dict(file='CvPlot.cpp', what='isNetworkTerrain', mode='replace', func='bool CvPlot::isNetworkTerrain(TeamTypes eTeam) const',
         anchor=['|| (isWater() && getTeam() == eTeam);'],
         text='''        || (isWater() && getTeam() == eTeam)
        || (getTeam() == eTeam && isCanMoveSeaUnits()); // ''' + M['E6'] + ''': a canal tile carries the owner's sea trade'''),
    dict(file='CvUnit.cpp', what='canEnterPlot: canal open to the team', mode='replace',
         func='bool CvUnit::canEnterPlot(const CvPlot* pPlot, MoveCheck::flags flags /*= MoveCheck::None*/, CvUnit** ppDefender /*= NULL*/) const',
         anchor=['if (!pPlot->isWater() && !canMoveAllTerrain() && !pPlot->isCanMoveSeaUnits()'],
         text='            if (!pPlot->isWater() && !canMoveAllTerrain() && !(pPlot->isCanMoveSeaUnits() && pPlot->hzIsCanalOpenTo(getTeam())) // ' + M['E6']),
]))

# =====================================================================================================================
# E7 - canal / choke values within 2 plots after a reshape or a canal change
# CvGame::ensureChokePointsEvaluated computes them once per game; the C2C authors' own comment (CvGame.cpp ~536) names
# terraforming as the reason they would need recomputing.  The plots whose neighbourhood changed are within 1; 2 gives
# a margin.  Most plots leave both functions at their first test; the rest run a few path searches.
# =====================================================================================================================
ITEMS.append(('E7', 'canal / choke values refreshed locally', [
    dict(file='CvPlot.h', what='declaration', mode='after', anchor=['void verifyUnitValidPlot();'],
         text='    void hzRefreshCanalValues(int iRange); // ' + M['E7']),
    dict(file='CvPlot.cpp', what='function', mode='before', anchor=['void CvPlot::nukeExplosion(int iRange, CvUnit* pNukeUnit)'],
         text='''// ''' + M['E7'] + ''': Super Forts canal and choke values around a changed plot - ''' + TOP + '''
void CvPlot::hzRefreshCanalValues(int iRange)
{
    PROFILE_FUNC();
    foreach_(CvPlot* plotX, rect(iRange, iRange))
    {
        plotX->calculateCanalValue();
        plotX->calculateChokeValue();
    }
}
'''),
    dict(file='CvPlot.cpp', what='after a reshape', mode='replace', func='void CvPlot::hzRefreshAfterMapChange(PlotTypes eOldPlotType)',
         anchor=['// ' + M['E1'] + ': (E7 hook) canal and choke values'],
         text='    hzRefreshCanalValues(2); // ' + M['E7']),
    dict(file='CvPlot.cpp', what='after a canal change', mode='after', func='void CvPlot::changeImprovementInLayer(int iLayer, ImprovementTypes eNewImprovement)',
         anchor=['||  NO_IMPROVEMENT != eNewImprovement && GC.getImprovementInfo(eNewImprovement).isCanMoveSeaUnits())',
                 '{',
                 'updatePlotGroup();'],
         text='            hzRefreshCanalValues(2); // ' + M['E7']),
]))

# =====================================================================================================================
# E8 - Python
# =====================================================================================================================
E8_CYH = '''    // ''' + M['E8'] + ''': map works (see HorizonsDev\\content\\r12\\engine\\ENGINE_BUILD_R15.md section 4)
    bool reshape(int /*PlotTypes*/ iPlotType, int /*TerrainTypes*/ iTerrain);
    bool canReshape(int /*PlotTypes*/ iPlotType, int /*TerrainTypes*/ iTerrain, int /*TeamTypes*/ iTeam) const;
    bool wouldRecalculateAreas(int /*PlotTypes*/ iPlotType) const;
    python::tuple findRiverChannelEdge() const;
    bool digRiverChannel();
    void updateIrrigated();
    void updatePlotGroup();'''

E8_CYCPP = '''// ''' + M['E8'] + ''': map works - ''' + TOP + '''
bool CyPlot::reshape(int /*PlotTypes*/ iPlotType, int /*TerrainTypes*/ iTerrain)
{
    if (m_pPlot == NULL || iPlotType < NO_PLOT || iPlotType >= NUM_PLOT_TYPES || iTerrain < NO_TERRAIN || iTerrain >= GC.getNumTerrainInfos())
    {
        return false;
    }
    return m_pPlot->hzReshape((PlotTypes)iPlotType, (TerrainTypes)iTerrain);
}

bool CyPlot::canReshape(int /*PlotTypes*/ iPlotType, int /*TerrainTypes*/ iTerrain, int /*TeamTypes*/ iTeam) const
{
    if (m_pPlot == NULL || iPlotType < NO_PLOT || iPlotType >= NUM_PLOT_TYPES || iTerrain < NO_TERRAIN || iTerrain >= GC.getNumTerrainInfos()
    || iTeam < 0 || iTeam >= MAX_TEAMS)
    {
        return false;
    }
    return m_pPlot->hzCanReshape((PlotTypes)iPlotType, (TerrainTypes)iTerrain, (TeamTypes)iTeam);
}

bool CyPlot::wouldRecalculateAreas(int /*PlotTypes*/ iPlotType) const
{
    if (m_pPlot == NULL || iPlotType < NO_PLOT || iPlotType >= NUM_PLOT_TYPES)
    {
        return false;
    }
    return m_pPlot->hzWouldRecalculateAreas((PlotTypes)iPlotType);
}

python::tuple CyPlot::findRiverChannelEdge() const
{
    CardinalDirectionTypes eSide = NO_CARDINALDIRECTION;
    CardinalDirectionTypes eFlow = NO_CARDINALDIRECTION;
    if (m_pPlot != NULL)
    {
        m_pPlot->hzFindChannelEdge(eSide, eFlow);
    }
    return python::make_tuple((int)eSide, (int)eFlow);
}

bool CyPlot::digRiverChannel()
{
    return m_pPlot ? m_pPlot->hzDigRiverChannel() : false;
}

void CyPlot::updateIrrigated()
{
    if (m_pPlot)
    {
        m_pPlot->updateIrrigated();
    }
}

void CyPlot::updatePlotGroup()
{
    if (m_pPlot)
    {
        m_pPlot->updatePlotGroup();
    }
}

'''

ITEMS.append(('E8', 'Python calls for map works', [
    dict(file='CyPlot.h', what='declarations', mode='after', anchor=['bool isRiverCrossing(DirectionTypes eIndex) const;'], text=E8_CYH),
    dict(file='CyPlot.cpp', what='definitions', mode='before', anchor=['bool CyPlot::isRiverCrossing(DirectionTypes eIndex) const'], text=E8_CYCPP),
    dict(file='CvPythonPlotLoader.cpp', what='python names', mode='after',
         anchor=['.def("setPlotType", &CyPlot::setPlotType, "void (PlotTypes eNewValue, bool bRecalculate, bool bRebuildGraphics)")'],
         text='''        .def("reshape", &CyPlot::reshape, "bool (int iPlotType, int iTerrain) - safe plot type / terrain change (units moved, no city plot, no whole-map area rebuild); ''' + M['E8'] + '''")
        .def("canReshape", &CyPlot::canReshape, "bool (int iPlotType, int iTerrain, int iTeam) - the PlotTypeChange build rules")
        .def("wouldRecalculateAreas", &CyPlot::wouldRecalculateAreas, "bool (int iPlotType) - would setPlotType rebuild the whole map's areas")
        .def("findRiverChannelEdge", &CyPlot::findRiverChannelEdge, "(iSide, iFlow) - CardinalDirectionTypes of the edge a channel dug here takes, (-1, -1) if none")
        .def("digRiverChannel", &CyPlot::digRiverChannel, "bool () - dig that edge now")
        .def("updateIrrigated", &CyPlot::updateIrrigated, "void ()")
        .def("updatePlotGroup", &CyPlot::updatePlotGroup, "void ()")'''),
    dict(file='CyCity.h', what='declaration', mode='after', anchor=['int getBuildingOriginalOwner(int /*BuildingTypes*/ iIndex) const;'],
         text='    void updateFreshWaterHealth(); // ' + M['E8']),
    dict(file='CyCity.cpp', what='definition', mode='before', anchor=['int CyCity::getBuildingOriginalTime(int /*BuildingTypes*/ iType) const'],
         text='''// ''' + M['E8'] + ''': the city's fresh-water health after a map change
void CyCity::updateFreshWaterHealth()
{
    if (m_pCity)
    {
        m_pCity->updateFreshWaterHealth();
    }
}
'''),
    dict(file='CvPythonCityLoader.cpp', what='python name', mode='after',
         anchor=['.def("getBuildingOriginalOwner", &CyCity::getBuildingOriginalOwner, "int (BuildingType) - index of original building owner")'],
         text='        .def("updateFreshWaterHealth", &CyCity::updateFreshWaterHealth, "void () - ' + M['E8'] + '")'),
]))


def check_depends(argv):
    ids = [i[0] for i in ITEMS]
    only = skip = None
    src = None
    for a in argv[1:]:
        if a.startswith('--only='):
            only = set(x.strip() for x in a[7:].split(',') if x.strip())
        elif a.startswith('--skip='):
            skip = set(x.strip() for x in a[7:].split(',') if x.strip())
        elif a.startswith('--src='):
            src = a[6:]
    sel = [i for i in ids if (only is None or i in only) and (skip is None or i not in skip)]
    present = set()
    if src:
        # items already in the tree count as present
        for name in ('CvPlot.cpp', 'CvMap.cpp'):
            try:
                raw = io.open(os.path.join(src, name), encoding='latin-1').read()
            except IOError:
                continue
            for i in ids:
                if re.search(re.escape(marker(i)) + r'(?!\d)', raw):
                    present.add(i)
    bad = []
    for i in sel:
        for d in DEPENDS.get(i, []):
            if d not in sel and d not in present:
                bad.append('%s needs %s' % (i, d))
    return bad


if __name__ == '__main__':
    if '--list' not in sys.argv:
        problems = check_depends(sys.argv)
        if problems:
            raise SystemExit('!!! NOT APPLICABLE: ' + '; '.join(problems) + ' - nothing written')
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches15earth.py'))
