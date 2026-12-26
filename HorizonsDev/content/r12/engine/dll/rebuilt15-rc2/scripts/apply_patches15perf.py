# -*- coding: ascii -*-
"""Engine rebuilt15, part 1: turn-time work and two AI fixes (round 12 "Worldwright", 2026-12-01).

From content\\r12\\research\\ENGINE_MAP_AIPERF.md ("What I would build" items 1-8) and UI_MAP_CHRONICLE.md F6 (the
read-only Python calls for the History screen).  Ruling: DECISIONS_R12 section 8 ("items 1-8 go in; 7 and 8 change AI
behaviour on purpose").  Every item is separately switchable; the paper ENGINE_BUILD_R15.md section 2 explains each one.

  P1  dependents lists: the AI's "this building enables others" bonus walks only the buildings that name it  EXACT
  P2  doDelayedDeath: no copy of the unit list when no unit of the group waits for deletion                  EXACT
  P3  property solver: propagator contexts whose only target is their own source are not built                EXACT
  P4  AI_outcomeMission: leave before the whole-area plot flood when the unit has no outcome mission           EXACT*
  P5  cheap-first per-city scans (isActiveBuilding, growth sum, doPromotion over the city's own buildings,
      the player's global growth sum over the buildings that have one)                                       EXACT
  P6  spawn plots: a spawn rule with terrain / feature / bonus / peak lists tests only the plots in those
      buckets, in the same plot order                                                                      EXACT
  P7  AI production boost of a building capped at "trebled", computed in 64 bits                         AI CHANGE
  P8  AI election proposals: the "already passed" test reads the option's vote type, not its list position AI CHANGE
  PY  Python: CyPlayer.getEventOccuredTurn, CyPlayer.isTriggerFired, CyCity.getBuildingLedger             READ ONLY
  (* P4: same answer; a later reachable-plot walk of the same unit update may meet equal-valued plots in another
     order, because the walk's hash map is filled with fewer entries - see ENGINE_BUILD_R15.md 2.P4)

No item changes the save format; no item reads XML.

    python apply_patches15perf.py --src=<copy>\\Sources [--check] [--only=P1,P2 | --skip=P7] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r15patch import apply_items, marker

M = dict((k, marker(k)) for k in ('P0', 'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7', 'P8', 'P9', 'PY'))

ITEMS = []

# ---------------------------------------------------------------------------------------------------------------------
# P0 - "computed: none" for the best route (decision 12; BENCH_PROBES 1(c) finding 1: ~27 percent of the turn)
# NewPathHeuristicFunc (CvGameCoreUtils.cpp ~2444) calls getBestRoute() - no plot, bConnect, no builder - on every A*
# node of a land group.  getBestRoute caches its answer in m_eBestRoute, but NO_ROUTE means both "not computed" and
# "none possible": for a player whose team can build no route (the animal players) every call runs
# getBestRouteInternal (a loop over every build info) - twice.  For exactly that plain call the answer depends only on
# the team's technologies (isRouteValid with no plot / builder: tech prerequisite and obsolete tech of the route builds)
# and the build infos; a "none" answer is now remembered per player with an epoch that moves whenever a team's
# technology changes (CvTeam::setHasTech), the info replacements are re-resolved, or a player is reset (new game / load),
# and with the player's team at the time (a team change voids it).  The original steps are kept in order: the cached
# m_eBestRoute (which plot-bound calls may have filled) is still tried first.  Same answer in every case, and
# m_eBestRoute / m_eBestRouteBuild take the same values (a "none" result never wrote them).
# Neighbouring caches checked: m_canHaveBuilder (std::map, a real "computed" entry), the plot-bound getBestRoute(pPlot)
# calls (answer depends on the plot - not cacheable this way), CvPlot::getBestRouteForYields (plot-bound): none has the
# same flaw.
# ---------------------------------------------------------------------------------------------------------------------
P0_CPP = '''// ''' + M['P0'] + ''': "computed: none" for the plain getBestRoute() - see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
namespace
{
    int g_iHzRouteEpoch = 0;
    int g_aiHzNoRouteEpoch[MAX_PLAYERS];
    TeamTypes g_aeHzNoRouteTeam[MAX_PLAYERS];
    bool g_bHzNoRouteInit = false;

    bool hzKnownNoRoute(PlayerTypes ePlayer, TeamTypes eTeam)
    {
        return g_bHzNoRouteInit && g_aiHzNoRouteEpoch[ePlayer] == g_iHzRouteEpoch && g_aeHzNoRouteTeam[ePlayer] == eTeam;
    }

    void hzSetNoRoute(PlayerTypes ePlayer, TeamTypes eTeam)
    {
        if (!g_bHzNoRouteInit)
        {
            for (int iI = 0; iI < MAX_PLAYERS; iI++)
            {
                g_aiHzNoRouteEpoch[iI] = -1;
                g_aeHzNoRouteTeam[iI] = NO_TEAM;
            }
            g_bHzNoRouteInit = true;
        }
        g_aiHzNoRouteEpoch[ePlayer] = g_iHzRouteEpoch;
        g_aeHzNoRouteTeam[ePlayer] = eTeam;
    }
}

void CvPlayer::hzRouteInputsChanged()
{
    g_iHzRouteEpoch++;
}

'''

ITEMS.append(('P0', 'best route: "computed, none" remembered', [
    dict(file='CvPlayer.h', what='declaration', mode='after',
         anchor=['RouteTypes getBestRoute(const CvPlot* pPlot = NULL, bool bConnect = true, const CvUnit* pBuilder = NULL) const;'],
         text='    static void hzRouteInputsChanged(); // ' + M['P0'] + ': technologies / infos / players changed'),
    dict(file='CvPlayer.cpp', what='statics', mode='before',
         anchor=['// bConnect = true when looking in general regardless of plot; finding best available route in theory, on city center, etc'],
         text=P0_CPP),
    dict(file='CvPlayer.cpp', what='getBestRoute: first step', mode='replace',
         func='RouteTypes CvPlayer::getBestRoute(const CvPlot* pPlot, bool bConnect, const CvUnit* pBuilder) const',
         anchor=['if (m_eBestRoute == NO_ROUTE)',
                 '{',
                 '// Set cache to the best route by tech level ignoring unit capability/map behavior',
                 'm_eBestRoute = getBestRouteInternal(pPlot, bConnect, NULL, &m_eBestRouteBuild);',
                 '}'],
         text='''    // ''' + M['P0'] + ''': the plain call (no plot, bConnect, no builder) remembers a "none" answer
    const bool bHzPlain = pPlot == NULL && bConnect && pBuilder == NULL;
    if (m_eBestRoute == NO_ROUTE && !(bHzPlain && hzKnownNoRoute(getID(), getTeam())))
    {
        // Set cache to the best route by tech level ignoring unit capability/map behavior
        m_eBestRoute = getBestRouteInternal(pPlot, bConnect, NULL, &m_eBestRouteBuild);
        if (bHzPlain && m_eBestRoute == NO_ROUTE)
        {
            hzSetNoRoute(getID(), getTeam());
        }
    }'''),
    dict(file='CvPlayer.cpp', what='getBestRoute: last step', mode='replace',
         func='RouteTypes CvPlayer::getBestRoute(const CvPlot* pPlot, bool bConnect, const CvUnit* pBuilder) const',
         anchor=['return getBestRouteInternal(pPlot, bConnect, pBuilder);'],
         text='''    if (bHzPlain) // ''' + M['P0'] + '''
    {
        if (hzKnownNoRoute(getID(), getTeam()))
        {
            return NO_ROUTE;
        }
        const RouteTypes eHzRoute = getBestRouteInternal(pPlot, bConnect, pBuilder);
        if (eHzRoute == NO_ROUTE)
        {
            hzSetNoRoute(getID(), getTeam());
        }
        return eHzRoute;
    }
    return getBestRouteInternal(pPlot, bConnect, pBuilder);'''),
    dict(file='CvPlayer.cpp', what='reset', mode='after', func='void CvPlayer::reset(PlayerTypes eID, bool bConstructorCall)',
         anchor=['m_eBestRoute = NO_ROUTE;'],
         text='    hzRouteInputsChanged(); // ' + M['P0'] + ': a new game or a load'),
    dict(file='CvTeam.cpp', what='setHasTech', mode='after',
         func='void CvTeam::setHasTech(TechTypes eTech, bool bNewValue, PlayerTypes ePlayer, bool bFirst, bool bAnnounce)',
         anchor=['m_pabHasTech[eTech] = bNewValue;'],
         text='    CvPlayer::hzRouteInputsChanged(); // ' + M['P0'] + ': the technologies of a team changed'),
    dict(file='CvGlobals.cpp', what='replacements', mode='after',
         anchor=['m_BuildInfoReplacements.updateReplacements(m_paBuildInfo);'],
         text='    CvPlayer::hzRouteInputsChanged(); // ' + M['P0']),
    dict(file='CvGame.cpp', what='after a load / new game', mode='before', func='void CvGame::onFinalInitialized(const bool bNewGame)',
         anchor=['ensureChokePointsEvaluated();'],
         text='    CvPlayer::hzRouteInputsChanged(); // ' + M['P0'] + ': the technologies read from a save never pass setHasTech'),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P1 - dependents lists
# The two loops (CvCityAI::AI_scoreBuildingsFromListThreshold "EnablesOthers" and CalculateAllBuildingValues "PreLoop")
# test, for an enabling building X, EVERY building Y: hasBuilding(Y), then Y.isPrereqInCityBuilding(X) ||
# Y.isPrereqOrBuilding(X) || Y's ConstructCondition->evaluateChange(city, {has X, has X's free bonuses}) ==
# BECOMES_TRUE.  evaluateChange can only answer BECOMES_TRUE through a BoolExprHas leaf whose (GOM, id) matches one of
# the overrides (BoolExpr.cpp: Has 446-462; Constant / Is / Comp answer REMAINS_*; Not, And, Or, BEqual, If and
# IntegrateOr turn REMAINS_* inputs into REMAINS_* outputs), and getInvolvesGOM is true for every expression that
# holds such a leaf (Has 464-475, the composites delegate).  So the Ys that can ever pass are exactly
#   { Y : X in Y.PrereqInCityBuildings  or  X in Y.PrereqOrBuildings  or  Y.cond->getInvolvesGOM(X + X's free bonuses) }
# - computed once (lazily, after load / after the info replacements change) and walked in ascending order, with the
# loop body unchanged.  Same Ys, same order, same sums.
# ---------------------------------------------------------------------------------------------------------------------
P1_DECL = '''    // ''' + M['P1'] + ''': buildings Y that name this building X as PrereqInCity / PrereqOr or in their
    // ConstructCondition (with X's free bonuses), ascending; see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
    static const std::vector<int>& hzGetDependents(BuildingTypes eBuilding);
    static void hzInvalidateDependents();'''

P1_IMPL = '''// ''' + M['P1'] + ''': dependents lists (see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py).  Built on first use
// from the building infos in force; dropped after load and whenever the info replacements are re-resolved.
namespace
{
    std::vector<std::vector<int> > g_hzBuildingDependents;
    bool g_bHzBuildingDependentsValid = false;
}

void CvBuildingInfo::hzInvalidateDependents()
{
    g_bHzBuildingDependentsValid = false;
    g_hzBuildingDependents.clear();
}

const std::vector<int>& CvBuildingInfo::hzGetDependents(BuildingTypes eBuilding)
{
    if (!g_bHzBuildingDependentsValid)
    {
        PROFILE("CvBuildingInfo::hzGetDependents.build");
        const int iNum = GC.getNumBuildingInfos();
        g_hzBuildingDependents.clear();
        g_hzBuildingDependents.resize(iNum);
        std::vector<int> aConditioned;
        for (int iY = 0; iY < iNum; iY++)
        {
            const CvBuildingInfo& kY = GC.getBuildingInfo((BuildingTypes)iY);
            for (int iK = 0; iK < kY.getNumPrereqInCityBuildings(); iK++)
            {
                const int iX = kY.getPrereqInCityBuilding(iK);
                if (iX >= 0 && iX < iNum)
                {
                    g_hzBuildingDependents[iX].push_back(iY);
                }
            }
            for (int iK = 0; iK < kY.getNumPrereqOrBuilding(); iK++)
            {
                const int iX = kY.getPrereqOrBuilding(iK);
                if (iX >= 0 && iX < iNum)
                {
                    g_hzBuildingDependents[iX].push_back(iY);
                }
            }
            if (kY.getConstructCondition() != NULL)
            {
                aConditioned.push_back(iY);
            }
        }
        if (!aConditioned.empty())
        {
            std::vector<GOMQuery> queries;
            for (int iX = 0; iX < iNum; iX++)
            {
                // the same query set as the overrides of the two AI loops: the building and its free bonuses
                queries.clear();
                GOMQuery query;
                query.GOM = GOM_BUILDING;
                query.id = iX;
                queries.push_back(query);
                query.GOM = GOM_BONUS;
                foreach_(const BonusModifier& kFreeBonus, GC.getBuildingInfo((BuildingTypes)iX).getFreeBonuses())
                {
                    query.id = kFreeBonus.first;
                    queries.push_back(query);
                }
                for (size_t iC = 0; iC < aConditioned.size(); iC++)
                {
                    if (GC.getBuildingInfo((BuildingTypes)aConditioned[iC]).getConstructCondition()->getInvolvesGOM(queries))
                    {
                        g_hzBuildingDependents[iX].push_back(aConditioned[iC]);
                    }
                }
            }
        }
        for (int iX = 0; iX < iNum; iX++)
        {
            std::vector<int>& aList = g_hzBuildingDependents[iX];
            std::sort(aList.begin(), aList.end());
            aList.erase(std::unique(aList.begin(), aList.end()), aList.end());
        }
        g_bHzBuildingDependentsValid = true;
    }
    FASSERT_BOUNDS(0, (int)g_hzBuildingDependents.size(), eBuilding);
    return g_hzBuildingDependents[eBuilding];
}
'''

ITEMS.append(('P1', 'dependents lists for the AI enabler bonus', [
    dict(file='CvBuildingInfo.h', what='declarations', mode='after',
         anchor=['bool EnablesUnits() const { return m_bEnablesUnits; }'], text=P1_DECL),
    dict(file='CvBuildingInfo.cpp', what='implementation', mode='before',
         anchor=['void CvBuildingInfo::doPostLoadCaching(uint32_t iThis)'], text=P1_IMPL),
    dict(file='CvGlobals.cpp', what='invalidate on replacement update', mode='after',
         anchor=['m_BuildingInfoReplacements.updateReplacements(m_paBuildingInfo);'],
         text='    CvBuildingInfo::hzInvalidateDependents(); // ' + M['P1']),
    dict(file='CvGlobals.cpp', what='invalidate after load', mode='after',
         anchor=['CvImprovementInfo::setupLayers();'],
         text='    CvBuildingInfo::hzInvalidateDependents(); // ' + M['P1']),
    dict(file='CvCityAI.cpp', what='AI_scoreBuildingsFromListThreshold loop', mode='replace',
         anchor=['// TODO OPT: convert the masks to vectors so this look is faster',
                 'for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)',
                 '{',
                 'if (hasBuilding((BuildingTypes)iI)) continue;'],
         text='''                // ''' + M['P1'] + ''': only the buildings that name this one can pass the test below (ascending)
                foreach_(const int iI, CvBuildingInfo::hzGetDependents(eBuilding))
                {
                    if (hasBuilding((BuildingTypes)iI)) continue;'''),
    dict(file='CvCityAI.cpp', what='CalculateAllBuildingValues PreLoop', mode='replace',
         anchor=['for (int iJ = 0; iJ < iNumBuildings; iJ++)',
                 '{',
                 'const BuildingTypes eType = static_cast<BuildingTypes>(iJ);',
                 '// Horizons performance patch (2026-11): the same test, with the cheap array lookup first and the'],
         text='''                // ''' + M['P1'] + ''': only the buildings that name this one can pass the test below (ascending)
                foreach_(const int iJ, CvBuildingInfo::hzGetDependents(eBuilding))
                {
                    const BuildingTypes eType = static_cast<BuildingTypes>(iJ);
                    // Horizons performance patch (2026-11): the same test, with the cheap array lookup first and the'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P2 - doDelayedDeath
# CvSelectionGroup::updateTimers ends with doDelayedDeath() for every group every frame; it copies the group's unit
# list (units_safe) and filters it by canDelete.  When no unit of a non-empty group is in delayed death, the original
# deletes nothing and returns false (getNumUnits() stays > 0).  Same result without the copy; an empty group still
# reaches kill().
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('P2', 'doDelayedDeath without the copy', [
    dict(file='CvSelectionGroup.cpp', what='early leave', mode='before', func='bool CvSelectionGroup::doDelayedDeath()',
         anchor=['// Get list of the units to delete *first* then delete them. Iterators would be invalidated'],
         text='''    // ''' + M['P2'] + ''': nothing to delete in a non-empty group -> the code below would delete nothing and
    // return false; leave without copying the unit list (this runs for every group every frame)
    if (getNumUnits() > 0)
    {
        bool bHzAnyToDelete = false;
        const CvPlayer& kHzOwner = GET_PLAYER(getOwner());
        foreach_(CvUnit* pHzUnit, units())
        {
            if (canDelete(kHzOwner, pHzUnit))
            {
                bHzAnyToDelete = true;
                break;
            }
        }
        if (!bHzAnyToDelete)
        {
            return false;
        }
    }
'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P3 - property solver
# Every plot instantiates, per property, a "plot -> city on the same plot" propagator (no Active condition); on the
# ~40,000 plots without a city its target list (CvPropertyPropagator::getTargetObjects pushes the source first) holds
# only the source.  Spread, Gather and Diffuse produce 0 for such a context in both passes (their loops start at
# target 1; Diffuse's self term is 0 for a single target), and a 0 change does not touch an object
# (CvProperties::changeValueByProperty returns at once).  Such contexts are not built any more.
#
# One trap the paper did not see: PropertyPropagatorContext::doCorrect PUSHES the predicted values of its targets onto
# the solver's cache1 without clearing it first, and getCorrect then reads aiPredictedAmount[0 .. N-1] - i.e. the
# FRONT of a vector that holds the leftover of the predict pass followed by every earlier context's pushes (a C2C bug:
# after the first few contexts every context reads the same stale values).  Dropping contexts would change that front
# and so the crime / pollution / disease numbers.  The new correct pass therefore rebuilds the same front exactly: the
# predict leftover (the last context's predictions: [0] when the last context in the original order was a dropped one),
# then, in the original order, every context's pushes up to the length any kept context reads (the largest target
# count).  A dropped context would have pushed the predicted value of its source: the source's solver entry if one
# exists, else its current value (the entry its own zero change would have created).  So the values read are the
# values the old code read; the bug is kept on purpose (exact parity), see ENGINE_BUILD_R15.md 2.P3.
# ---------------------------------------------------------------------------------------------------------------------
P3_H_MAP = '''    // ''' + M['P3'] + ''': the predicted value without inserting an entry (an object without an entry: its value now)
    int hzGetPredictValueNoInsert(const CvGameObject* pObject, PropertyTypes eProperty) const;'''

P3_H_CTX = '''    // ''' + M['P3'] + ''': a context from targets already gathered; the correct pass on an explicit prediction front
    PropertyPropagatorContext(CvPropertyPropagator* pPropagator, const CvGameObject* pObject, const std::vector<const CvGameObject*>& apTargets);
    void hzDoCorrect(CvPropertySolver* pSolver, std::vector<int>& aiFront, int iCap);'''

P3_CPP_CTX = '''// ''' + M['P3'] + ''': see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
PropertyPropagatorContext::PropertyPropagatorContext(CvPropertyPropagator* pPropagator, const CvGameObject* pObject, const std::vector<const CvGameObject*>& apTargets) : m_pPropagator(pPropagator), m_pObject(pObject), m_apTargetObjects(apTargets)
{
    PROFILE_EXTRA_FUNC();
    const PropertyTypes eProperty = pPropagator->getProperty();
    m_aiCurrentAmount.reserve(m_apTargetObjects.size());
    foreach_(const CvGameObject* object, m_apTargetObjects)
    {
        m_aiCurrentAmount.push_back(object->getPropertiesConst()->getValueByProperty(eProperty));
    }
}

void PropertyPropagatorContext::hzDoCorrect(CvPropertySolver* pSolver, std::vector<int>& aiFront, int iCap)
{
    PROFILE_EXTRA_FUNC();
    const PropertyTypes eProperty = m_pPropagator->getProperty();
    // the old doCorrect pushed every target's prediction onto cache1 and read its front; only the first iCap values of
    // that vector are ever read, so only those are kept
    for (int i = 0; i < (int)m_apTargetObjects.size() && (int)aiFront.size() < iCap; i++)
    {
        aiFront.push_back(pSolver->getPredictValue(m_apTargetObjects[i], eProperty));
    }
    std::vector<int> aiCorrect = pSolver->getCache2();
    aiCorrect.resize(m_aiCurrentAmount.size());
    m_pPropagator->getCorrect(m_aiCurrentAmount, aiFront, aiCorrect);
    for (int i = 0; i < (int)aiCorrect.size(); i++)
    {
        pSolver->addChange(m_apTargetObjects[i], eProperty, aiCorrect[i]);
    }
}

int PropertySolverMap::hzGetPredictValueNoInsert(const CvGameObject* pObject, PropertyTypes eProperty) const
{
    const PropertySolverMapType::const_iterator it = m_mapProperties.find(pObject);
    if (it != m_mapProperties.end())
    {
        return it->second.getValueByProperty(eProperty);
    }
    return pObject->getPropertiesConst()->getValueByProperty(eProperty);
}

namespace
{
    // a dropped context: where it stood in the original order (before kept context iBefore), its source and propagator
    struct HzDroppedPropagator
    {
        int iBefore;
        const CvGameObject* pObject;
        CvPropertyPropagator* pPropagator;
    };
    std::vector<HzDroppedPropagator> g_hzDroppedPropagators;
    std::vector<const CvGameObject*> g_hzPropagatorTargets;
    std::vector<int> g_hzPredictFront;
    bool g_bHzLastPropagatorDropped = false;
    int g_iHzPropagatorCap = 1;
}
'''

ITEMS.append(('P3', 'property solver without zero-effect propagator contexts', [
    dict(file='CvPropertySolver.h', what='solver map lookup', mode='after',
         anchor=['void addChange(const CvGameObject* pObject, PropertyTypes eProperty, int iChange);',
                 '',
                 'void computePredictValues();'], text=P3_H_MAP),
    dict(file='CvPropertySolver.h', what='context constructor + correct', mode='after',
         anchor=['PropertyPropagatorContext(CvPropertyPropagator* pPropagator, const CvGameObject* pObject);'], text=P3_H_CTX),
    dict(file='CvPropertySolver.cpp', what='new functions', mode='before',
         anchor=['CvPropertyPropagator* PropertyPropagatorContext::getPropagator() const'], text=P3_CPP_CTX),
    dict(file='CvPropertySolver.cpp', what='instantiatePropagator', mode='replace',
         func='void CvPropertySolver::instantiatePropagator(const CvGameObject* pObject, CvPropertyPropagator* pPropagator)',
         anchor=['m_aPropagatorContexts.push_back(PropertyPropagatorContext(pPropagator, pObject));'],
         text='''        // ''' + M['P3'] + ''': gather the targets first; a context whose only target is its source changes
        // nothing - remember only where it stood (for the prediction front of the correct pass)
        g_hzPropagatorTargets.clear();
        pPropagator->getTargetObjects(pObject, g_hzPropagatorTargets);
        if (g_hzPropagatorTargets.size() > 1)
        {
            m_aPropagatorContexts.push_back(PropertyPropagatorContext(pPropagator, pObject, g_hzPropagatorTargets));
            if ((int)g_hzPropagatorTargets.size() > g_iHzPropagatorCap)
            {
                g_iHzPropagatorCap = (int)g_hzPropagatorTargets.size();
            }
            g_bHzLastPropagatorDropped = false;
        }
        else
        {
            HzDroppedPropagator kDropped;
            kDropped.iBefore = (int)m_aPropagatorContexts.size();
            kDropped.pObject = pObject;
            kDropped.pPropagator = pPropagator;
            g_hzDroppedPropagators.push_back(kDropped);
            g_bHzLastPropagatorDropped = true;
        }'''),
    dict(file='CvPropertySolver.cpp', what='correctPropagators', mode='replace',
         func='void CvPropertySolver::correctPropagators()',
         anchor=['foreach_(PropertyPropagatorContext& context, m_aPropagatorContexts)',
                 '{',
                 'context.doCorrect(this);',
                 '}'],
         text='''    // ''' + M['P3'] + ''': the old pass read the front of cache1 = the predict leftover, then every context's
    // pushes in order (dropped contexts included); rebuild exactly that front, up to the longest read
    std::vector<int>& aiFront = g_hzPredictFront;
    aiFront.clear();
    if (g_bHzLastPropagatorDropped)
    {
        aiFront.push_back(0);   // a single-target context predicts [0]
    }
    else
    {
        aiFront = m_aiCache1;   // the predictions of the last context
    }
    const int iCap = g_iHzPropagatorCap;
    size_t iDropped = 0;
    for (int iK = 0; iK < (int)m_aPropagatorContexts.size(); iK++)
    {
        while (iDropped < g_hzDroppedPropagators.size() && g_hzDroppedPropagators[iDropped].iBefore == iK)
        {
            if ((int)aiFront.size() < iCap)
            {
                const HzDroppedPropagator& kDropped = g_hzDroppedPropagators[iDropped];
                aiFront.push_back(m_mapProperties.hzGetPredictValueNoInsert(kDropped.pObject, kDropped.pPropagator->getProperty()));
            }
            iDropped++;
        }
        m_aPropagatorContexts[iK].hzDoCorrect(this, aiFront, iCap);
    }'''),
    dict(file='CvPropertySolver.cpp', what='reset per solve', mode='before', func='void CvPropertySolver::gatherAndSolve()',
         anchor=['gatherActiveManipulators();'],
         text='''    // ''' + M['P3'] + ''': the record of dropped contexts is per solve
    g_hzDroppedPropagators.clear();
    g_bHzLastPropagatorDropped = false;
    g_iHzPropagatorCap = 1;'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P4 - AI_outcomeMission
# The function collects the unit's action outcomes and THEN floods the whole reachable area (CvReachablePlotSet with
# range MAX_INT).  With no outcome the loop below does nothing and the function returns false.  It is called for every
# AI worker that gets that far in AI_workerMove and every subdued animal; of the live units only UNIT_FREED_SLAVE among
# the workers has an action outcome.
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('P4', 'AI_outcomeMission leaves early without outcomes', [
    dict(file='CvUnitAI.cpp', what='early return', mode='before', func='bool CvUnitAI::AI_outcomeMission()',
         anchor=['CvReachablePlotSet plotSet(getGroup(), MOVE_NO_ENEMY_TERRITORY, MAX_INT);'],
         text='''    // ''' + M['P4'] + ''': no outcome mission -> nothing below can choose one; skip the whole-area flood
    if (aMissions.empty())
    {
        return false;
    }
'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P5 - cheap-first per-city scans
# (a) CvCity::isActiveBuilding tested the disabled list (a linear scan) before the has-building array; both are pure
#     tests, the order of an && of pure tests does not change the answer.
# (b) CvCity::recalculatePopulationgrowthratepercentage and (c) CvCity::doPromotion walked all 7,829 buildings for the
#     ones the city has; the city's ledger (std::map ordered by BuildingTypes, kept in step with the has-building array
#     by alterBuildingLedger and the save reader) holds exactly those, in the same ascending order - so the float sum
#     of logarithms is the same sum in the same order.  doPromotion walks a copy of the keys (the body touches units).
# (d) CvPlayer::recalculatePopulationgrowthratepercentage walked all buildings from the top index down for the few
#     with a global growth rate; it now walks a precomputed list of those, in the same descending order.
# ---------------------------------------------------------------------------------------------------------------------
P5_DECL = '''    // ''' + M['P5'] + ''': the buildings with a non-zero GlobalPopulationgrowthratepercentage, highest index first
    static const std::vector<BuildingTypes>& hzGetGlobalGrowthBuildings();
    static void hzInvalidateGlobalGrowthBuildings();'''

P5_IMPL = '''// ''' + M['P5'] + ''': see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
namespace
{
    std::vector<BuildingTypes> g_hzGlobalGrowthBuildings;
    bool g_bHzGlobalGrowthBuildingsValid = false;
}

void CvBuildingInfo::hzInvalidateGlobalGrowthBuildings()
{
    g_bHzGlobalGrowthBuildingsValid = false;
    g_hzGlobalGrowthBuildings.clear();
}

const std::vector<BuildingTypes>& CvBuildingInfo::hzGetGlobalGrowthBuildings()
{
    if (!g_bHzGlobalGrowthBuildingsValid)
    {
        g_hzGlobalGrowthBuildings.clear();
        for (int iI = GC.getNumBuildingInfos() - 1; iI > -1; iI--)
        {
            if (GC.getBuildingInfo((BuildingTypes)iI).getGlobalPopulationgrowthratepercentage() != 0)
            {
                g_hzGlobalGrowthBuildings.push_back((BuildingTypes)iI);
            }
        }
        g_bHzGlobalGrowthBuildingsValid = true;
    }
    return g_hzGlobalGrowthBuildings;
}
'''

ITEMS.append(('P5', 'cheap-first per-city scans', [
    dict(file='CvCity.cpp', what='isActiveBuilding', mode='replace', func='bool CvCity::isActiveBuilding(BuildingTypes eIndex) const',
         anchor=['return !isDisabledBuilding(eIndex) && hasBuilding(eIndex);'],
         text='    return hasBuilding(eIndex) && !isDisabledBuilding(eIndex); // ' + M['P5'] + ': the array lookup first'),
    dict(file='CvCity.cpp', what='city growth sum over the ledger', mode='replace', func='void CvCity::recalculatePopulationgrowthratepercentage()',
         anchor=['for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)',
                 '{',
                 'const BuildingTypes eLoopBuilding = static_cast<BuildingTypes>(iI);'],
         text='''    // ''' + M['P5'] + ''': the ledger holds exactly the buildings the city has, in ascending type order
    for (std::map<BuildingTypes, BuiltBuildingData>::const_iterator itHz = m_buildingLedger.begin(); itHz != m_buildingLedger.end(); ++itHz)
    {
        const BuildingTypes eLoopBuilding = itHz->first;'''),
    dict(file='CvCity.cpp', what='doPromotion over the ledger', mode='replace', func='void CvCity::doPromotion()',
         anchor=['for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)',
                 '{',
                 'const BuildingTypes eBuilding = static_cast<BuildingTypes>(iI);'],
         text='''    // ''' + M['P5'] + ''': the city's own buildings in ascending type order (a copy: the body changes units)
    std::vector<BuildingTypes> aHzBuildings;
    aHzBuildings.reserve(m_buildingLedger.size());
    for (std::map<BuildingTypes, BuiltBuildingData>::const_iterator itHz = m_buildingLedger.begin(); itHz != m_buildingLedger.end(); ++itHz)
    {
        aHzBuildings.push_back(itHz->first);
    }
    foreach_(const BuildingTypes eBuilding, aHzBuildings)
    {'''),
    dict(file='CvBuildingInfo.h', what='declarations', mode='after',
         anchor=['bool EnablesUnits() const { return m_bEnablesUnits; }'], text=P5_DECL),
    dict(file='CvBuildingInfo.cpp', what='implementation', mode='before',
         anchor=['void CvBuildingInfo::doPostLoadCaching(uint32_t iThis)'], text=P5_IMPL),
    dict(file='CvGlobals.cpp', what='invalidate on replacement update', mode='after',
         anchor=['m_BuildingInfoReplacements.updateReplacements(m_paBuildingInfo);'],
         text='    CvBuildingInfo::hzInvalidateGlobalGrowthBuildings(); // ' + M['P5']),
    dict(file='CvGlobals.cpp', what='invalidate after load', mode='after',
         anchor=['CvImprovementInfo::setupLayers();'],
         text='    CvBuildingInfo::hzInvalidateGlobalGrowthBuildings(); // ' + M['P5']),
    dict(file='CvPlayer.cpp', what='player growth sum over the list', mode='replace',
         func='void CvPlayer::recalculatePopulationgrowthratepercentage()',
         anchor=['for (int iI = GC.getNumBuildingInfos() - 1; iI > -1; iI--)',
                 '{',
                 'const BuildingTypes eType = static_cast<BuildingTypes>(iI);'],
         text='''    // ''' + M['P5'] + ''': only the buildings with a global growth rate, in the same (descending) order
    const std::vector<BuildingTypes>& aHzGrowth = CvBuildingInfo::hzGetGlobalGrowthBuildings();
    for (size_t iHz = 0; iHz < aHzGrowth.size(); iHz++)
    {
        const BuildingTypes eType = aHzGrowth[iHz];'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P6 - spawn plot buckets
# enumSpawnPlots walks all plots for every spawn rule of the NPC player whose tech / date gate is open.  A rule with
# terrain / feature / bonus lists or the peak flag only accepts (a) a peak plot when getPeaks(), (b) a plot whose bonus
# is listed, (c) a featureless plot whose terrain is listed, (d) a plot whose feature is listed.  Once per doSpawns
# call (lazily, at the first rule that needs it) every plot index is filed under its terrain, feature, bonus and
# "peak"; such a rule then runs the UNCHANGED per-plot tests on the union of its buckets, sorted ascending - the plots
# that pass and their order are those of the full walk, so validPlots, the shuffle and every random number are the
# same.  Spawning units between rules changes no terrain, feature, bonus or plot type.  A rule whose lists hold a
# negative entry (NO_BONUS would match every plot without a bonus) keeps the full walk; so do rules without lists.
# ---------------------------------------------------------------------------------------------------------------------
P6_STRUCT = '''// ''' + M['P6'] + ''': plot indices filed by terrain / feature / bonus / peak, built once per doSpawns call
// (see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py)
struct HzSpawnBuckets
{
    bool bBuilt;
    std::vector<std::vector<int> > aTerrain;
    std::vector<std::vector<int> > aFeature;
    std::vector<std::vector<int> > aBonus;
    std::vector<int> aPeaks;
    std::vector<int> aCandidates;

    HzSpawnBuckets() : bBuilt(false) {}

    void build()
    {
        PROFILE("HzSpawnBuckets::build");
        aTerrain.assign(GC.getNumTerrainInfos(), std::vector<int>());
        aFeature.assign(GC.getNumFeatureInfos(), std::vector<int>());
        aBonus.assign(GC.getNumBonusInfos(), std::vector<int>());
        aPeaks.clear();
        const int iNumPlots = GC.getMap().numPlots();
        for (int i = 0; i < iNumPlots; ++i)
        {
            const CvPlot* pPlot = GC.getMap().plotByIndex(i);
            const int iTerrain = pPlot->getTerrainType();
            if (iTerrain >= 0 && iTerrain < (int)aTerrain.size())
            {
                aTerrain[iTerrain].push_back(i);
            }
            const int iFeature = pPlot->getFeatureType();
            if (iFeature >= 0 && iFeature < (int)aFeature.size())
            {
                aFeature[iFeature].push_back(i);
            }
            const int iBonus = pPlot->getBonusType();
            if (iBonus >= 0 && iBonus < (int)aBonus.size())
            {
                aBonus[iBonus].push_back(i);
            }
            if (pPlot->isAsPeak())
            {
                aPeaks.push_back(i);
            }
        }
        bBuilt = true;
    }

    static void append(std::vector<int>& aOut, const std::vector<std::vector<int> >& aBuckets, int iIndex, bool& bFullWalk)
    {
        if (iIndex < 0 || iIndex >= (int)aBuckets.size())
        {
            bFullWalk = true;
            return;
        }
        aOut.insert(aOut.end(), aBuckets[iIndex].begin(), aBuckets[iIndex].end());
    }

    // NULL = walk every plot
    const std::vector<int>* candidates(const CvSpawnInfo& spawnInfo)
    {
        if (!bBuilt)
        {
            build();
        }
        bool bFullWalk = false;
        aCandidates.clear();
        foreach_(const TerrainTypes eTerrain, spawnInfo.getTerrain())
        {
            append(aCandidates, aTerrain, eTerrain, bFullWalk);
        }
        foreach_(const FeatureTypes eFeature, spawnInfo.getFeatures())
        {
            append(aCandidates, aFeature, eFeature, bFullWalk);
        }
        foreach_(const BonusTypes eBonus, spawnInfo.getBonuses())
        {
            append(aCandidates, aBonus, eBonus, bFullWalk);
        }
        if (bFullWalk)
        {
            return NULL;
        }
        if (spawnInfo.getPeaks())
        {
            aCandidates.insert(aCandidates.end(), aPeaks.begin(), aPeaks.end());
        }
        std::sort(aCandidates.begin(), aCandidates.end());
        aCandidates.erase(std::unique(aCandidates.begin(), aCandidates.end()), aCandidates.end());
        return &aCandidates;
    }
};

'''

ITEMS.append(('P6', 'spawn plot buckets', [
    dict(file='CvGame.cpp', what='bucket struct', mode='before',
         anchor=['//Enumerates all currently possible spawn plots for a spawning rule, for use in a thread, local density is not checked'],
         text=P6_STRUCT),
    dict(file='CvGame.cpp', what='enumSpawnPlots signature', mode='replace',
         anchor=['void enumSpawnPlots(const CvSpawnInfo& spawnInfo, std::vector<CvPlot*>* plots)'],
         text='void enumSpawnPlots(const CvSpawnInfo& spawnInfo, std::vector<CvPlot*>* plots, HzSpawnBuckets* pHzBuckets = NULL) // ' + M['P6']),
    dict(file='CvGame.cpp', what='enumSpawnPlots candidate walk', mode='replace',
         func='void enumSpawnPlots(const CvSpawnInfo& spawnInfo',
         anchor=['for (int i = 0; i < GC.getMap().numPlots(); ++i)',
                 '{',
                 'CvPlot* pPlot = GC.getMap().plotByIndex(i);'],
         text='''    // ''' + M['P6'] + ''': a rule with lists only tests the plots of its buckets (ascending = the full walk's order)
    const std::vector<int>* pHzCandidates = (!bNoTerrainFeatureBonus && pHzBuckets != NULL) ? pHzBuckets->candidates(spawnInfo) : NULL;
    const int iHzCount = pHzCandidates != NULL ? (int)pHzCandidates->size() : GC.getMap().numPlots();

    for (int iHz = 0; iHz < iHzCount; ++iHz)
    {
        const int i = pHzCandidates != NULL ? (*pHzCandidates)[iHz] : iHz;
        CvPlot* pPlot = GC.getMap().plotByIndex(i);'''),
    dict(file='CvGame.cpp', what='doSpawns: buckets per call', mode='replace', func='void CvGame::doSpawns(PlayerTypes ePlayer)',
         anchor=['const bool bSizeMatters = isOption(GAMEOPTION_COMBAT_SIZE_MATTERS);'],
         text='''    const bool bSizeMatters = isOption(GAMEOPTION_COMBAT_SIZE_MATTERS);
    HzSpawnBuckets kHzBuckets; // ''' + M['P6'] + ''': filled at the first rule with lists'''),
    dict(file='CvGame.cpp', what='doSpawns: pass the buckets', mode='replace', func='void CvGame::doSpawns(PlayerTypes ePlayer)',
         anchor=['enumSpawnPlots(spawnInfo, &validPlots);'],
         text='        enumSpawnPlots(spawnInfo, &validPlots, &kHzBuckets); // ' + M['P6']),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P7 - production boost cap (AI behaviour change, accepted in DECISIONS_R12 8)
# CvCityAI::AI_getBuildingProductionValue adds directYieldValue * iBoost / 50 with iBoost = directYieldValue * 12 -
# production * 4: quadratic in the gain, so in a big city a +100 percent production building is worth hundreds of
# times its direct value (FIRMAMENT stage 5: 177,068-502,305 against 1,745-5,974 for everything else), and the
# product overflows int32 from directYieldValue ~13,400.  The comment's own examples (a 1-hammer city: "almost
# trebled", iBoost 92; a 10-hammer city: "roughly doubled", iBoost 56) stay as they are; above that the boost stops at
# 100 = trebled.  Computed in 64 bits.
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('P7', 'production boost capped at trebled, 64-bit product', [
    dict(file='CvCityAI.cpp', what='boost', mode='replace', func='int CvCityAI::AI_getBuildingProductionValue',
         anchor=['int iBoost = directYieldValue * 12 - getYieldRate(YIELD_PRODUCTION) * 4;'],
         text='''        // ''' + M['P7'] + ''': at most "trebled" (100), in 64 bits (the old quadratic boost reached ~280x and overflowed)
        const int64_t iBoost = std::min<int64_t>(100, (int64_t)directYieldValue * 12 - (int64_t)getYieldRate(YIELD_PRODUCTION) * 4);'''),
    dict(file='CvCityAI.cpp', what='product', mode='replace', func='int CvCityAI::AI_getBuildingProductionValue',
         anchor=['directYieldValue += (directYieldValue * iBoost) / 50;'],
         text='        directYieldValue += static_cast<int>(((int64_t)directYieldValue * iBoost) / 50); // ' + M['P7']),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P8 - election index bug (AI behaviour change, accepted)
# CvTeamAI::AI_chooseElection: "do not propose what already passed" read getVoteOutcome((VoteTypes)iI) with iI = the
# option's POSITION in the list (BtS heritage), and the inner PlayerVoteTypes local shadowed the outer VoteTypes eVote.
# Now the option's vote type; a passed resolution (outcome YES) is no longer proposed again by an AI Speaker.
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('P8', 'AI election: passed test reads the vote type', [
    dict(file='CvTeamAI.cpp', what='index', mode='replace', func='int CvTeamAI::AI_chooseElection(const VoteSelectionData& kVoteSelectionData) const',
         anchor=['const PlayerVoteTypes eVote = GET_PLAYER((PlayerTypes)iJ).AI_diploVote(kVoteSelectionData.aVoteOptions[iI], eVoteSource, true);',
                 '',
                 'if (eVote != PLAYER_VOTE_YES || eVote == GC.getGame().getVoteOutcome((VoteTypes)iI))'],
         text='''                    // ''' + M['P8'] + ''': the outcome of THIS option's vote type (was: of vote type number iI)
                    const PlayerVoteTypes ePlayerVote = GET_PLAYER((PlayerTypes)iJ).AI_diploVote(kVoteSelectionData.aVoteOptions[iI], eVoteSource, true);

                    if (ePlayerVote != PLAYER_VOTE_YES || ePlayerVote == GC.getGame().getVoteOutcome(eVote))'''),
]))

# ---------------------------------------------------------------------------------------------------------------------
# P9 - the research choice: AI_techBuildingValue walks only the buildings a technology can touch (decision 12)
# CvPlayerAI::AI_techBuildingValue(eTech) is called for every technology the AI values (AI_bestTech, path length 3) and
# walks all 7,829 buildings: canEverConstruct, then either "the tech is required" (the valuation) or "canConstruct and
# some city has it" (the value of the tech's TechCommerceChanges / TechYieldChanges / TechCommerceModifiers /
# TechYieldModifiers / TechSpecialistChanges on buildings we have).  For a building with none of these for eTech the
# second branch adds nothing (iTempValue stays 0; the culture-building counter it bumps is never read), so the walk now
# covers only the buildings listed for eTech: required by it (isTechRequiredForBuilding: PrereqAndTech, PrereqAndTechs,
# the special building's tech) or carrying one of those five tech-keyed tags for it - ascending, the body unchanged.
# Same value, same bEnablesWonder.  The only difference: fewer canConstruct calls fill the player's can-construct memo
# (a cache; the answers do not change).  Lists built lazily, dropped after load / info replacement.
# ---------------------------------------------------------------------------------------------------------------------
P9_CPP = '''// ''' + M['P9'] + ''': per technology, the buildings AI_techBuildingValue can find a value in - see
// HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
namespace
{
    std::vector<std::vector<int> > g_hzTechBuildingCandidates;
    bool g_bHzTechBuildingCandidatesValid = false;

    void hzAddTechCandidate(int iTech, int iBuilding)
    {
        if (iTech >= 0 && iTech < (int)g_hzTechBuildingCandidates.size())
        {
            g_hzTechBuildingCandidates[iTech].push_back(iBuilding);
        }
    }
}

void CvPlayerAI::hzInvalidateTechBuildingCandidates()
{
    g_bHzTechBuildingCandidatesValid = false;
    g_hzTechBuildingCandidates.clear();
}

const std::vector<int>& CvPlayerAI::hzTechBuildingCandidates(TechTypes eTech)
{
    if (!g_bHzTechBuildingCandidatesValid)
    {
        PROFILE("CvPlayerAI::hzTechBuildingCandidates.build");
        const int iNumTechs = GC.getNumTechInfos();
        g_hzTechBuildingCandidates.clear();
        g_hzTechBuildingCandidates.resize(iNumTechs);
        for (int iB = 0; iB < GC.getNumBuildingInfos(); iB++)
        {
            const CvBuildingInfo& kB = GC.getBuildingInfo((BuildingTypes)iB);
            // isTechRequiredForBuilding (CvGameCoreUtils.cpp)
            hzAddTechCandidate(kB.getPrereqAndTech(), iB);
            foreach_(const TechTypes eT, kB.getPrereqAndTechs())
            {
                hzAddTechCandidate(eT, iB);
            }
            if (kB.getSpecialBuilding() != NO_SPECIALBUILDING)
            {
                hzAddTechCandidate(GC.getSpecialBuildingInfo(kB.getSpecialBuilding()).getTechPrereq(), iB);
            }
            // the tech-keyed tags of the second branch
            foreach_(const TechCommerceArray& pair, kB.getTechCommerceChanges100())
            {
                hzAddTechCandidate(pair.first, iB);
            }
            foreach_(const TechArray& pair, kB.getTechYieldChanges100())
            {
                hzAddTechCandidate(pair.first, iB);
            }
            foreach_(const TechCommerceArray& pair, kB.getTechCommerceModifiers())
            {
                hzAddTechCandidate(pair.first, iB);
            }
            foreach_(const TechArray& pair, kB.getTechYieldModifiers())
            {
                hzAddTechCandidate(pair.first, iB);
            }
            if (kB.isAnyTechSpecialistChanges())
            {
                for (int iT = 0; iT < iNumTechs; iT++)
                {
                    if (kB.getTechSpecialistChangeArray(iT) != NULL)
                    {
                        hzAddTechCandidate(iT, iB);
                    }
                }
            }
        }
        for (int iT = 0; iT < iNumTechs; iT++)
        {
            std::vector<int>& aList = g_hzTechBuildingCandidates[iT];
            std::sort(aList.begin(), aList.end());
            aList.erase(std::unique(aList.begin(), aList.end()), aList.end());
        }
        g_bHzTechBuildingCandidatesValid = true;
    }
    FASSERT_BOUNDS(0, (int)g_hzTechBuildingCandidates.size(), eTech);
    return g_hzTechBuildingCandidates[eTech];
}

'''

ITEMS.append(('P9', 'research choice: per-technology building lists', [
    dict(file='CvPlayerAI.h', what='declarations', mode='after',
         anchor=['int AI_techBuildingValue( TechTypes eTech, int iPathLength, bool &bEnablesWonder);'],
         text='''    // ''' + M['P9'] + ''': the buildings AI_techBuildingValue can value for a technology (ascending)
    static const std::vector<int>& hzTechBuildingCandidates(TechTypes eTech);
    static void hzInvalidateTechBuildingCandidates();'''),
    dict(file='CvPlayerAI.cpp', what='lists', mode='before',
         anchor=['int CvPlayerAI::AI_techBuildingValue(TechTypes eTech, int iPathLength, bool& bEnablesWonder)'], text=P9_CPP),
    dict(file='CvPlayerAI.cpp', what='the loop', mode='replace',
         func='int CvPlayerAI::AI_techBuildingValue(TechTypes eTech, int iPathLength, bool& bEnablesWonder)',
         anchor=['for (int iJ = 0; iJ < GC.getNumBuildingInfos(); iJ++)',
                 '{',
                 'const BuildingTypes eLoopBuilding = static_cast<BuildingTypes>(iJ);'],
         text='''    // ''' + M['P9'] + ''': only the buildings this technology requires or modifies can add a value (ascending, body unchanged)
    foreach_(const int iHzBuilding, hzTechBuildingCandidates(eTech))
    {
        const BuildingTypes eLoopBuilding = static_cast<BuildingTypes>(iHzBuilding);'''),
    dict(file='CvGlobals.cpp', what='invalidate on replacement update', mode='after',
         anchor=['m_BuildingInfoReplacements.updateReplacements(m_paBuildingInfo);'],
         text='    CvPlayerAI::hzInvalidateTechBuildingCandidates(); // ' + M['P9']),
    dict(file='CvGlobals.cpp', what='invalidate after load', mode='after',
         anchor=['CvImprovementInfo::setupLayers();'],
         text='    CvPlayerAI::hzInvalidateTechBuildingCandidates(); // ' + M['P9']),
]))

# ---------------------------------------------------------------------------------------------------------------------
# PY - read-only Python calls for the History screen (UI_MAP_CHRONICLE F6, DECISIONS_R12 4)
#   CyPlayer.getEventOccuredTurn(iEvent) -> int: the turn of the player's latest occurrence of the event INCLUDING
#       expired entries (CvPlayer::getEventOccured(e, true)), -1 if never (or an index out of range)
#   CyPlayer.isTriggerFired(iTrigger) -> bool: CvPlayer::isTriggerFired (False for an index out of range)
#   CyCity.getBuildingLedger() -> list of (iBuilding, iBuiltBy, iYearBuilt) for every building the city has, ascending
#       by building type (the city's m_buildingLedger; the year is the game year, as getBuildingOriginalTime)
# ---------------------------------------------------------------------------------------------------------------------
ITEMS.append(('PY', 'Python calls for the History screen', [
    dict(file='CyPlayer.h', what='declarations', mode='after',
         anchor=['const EventTriggeredData* getEventOccured(int /*EventTypes*/ eEvent) const;'],
         text='''    int getEventOccuredTurn(int /*EventTypes*/ eEvent) const; // ''' + M['PY'] + '''
    bool isTriggerFired(int /*EventTriggerTypes*/ eTrigger) const; // ''' + M['PY']),
    dict(file='CyPlayer.cpp', what='definitions', mode='before',
         anchor=['void CyPlayer::resetEventOccured(int /*EventTypes*/ eEvent)'],
         text='''// ''' + M['PY'] + ''': see HorizonsDev\\content\\r12\\engine\\apply_patches15perf.py
int CyPlayer::getEventOccuredTurn(int /*EventTypes*/ eEvent) const
{
    if (eEvent < 0 || eEvent >= GC.getNumEventInfos())
    {
        return -1;
    }
    const EventTriggeredData* pData = m_pPlayer->getEventOccured((EventTypes)eEvent, true);
    return pData != NULL ? pData->m_iTurn : -1;
}

bool CyPlayer::isTriggerFired(int /*EventTriggerTypes*/ eTrigger) const
{
    if (eTrigger < 0 || eTrigger >= GC.getNumEventTriggerInfos())
    {
        return false;
    }
    return m_pPlayer->isTriggerFired((EventTriggerTypes)eTrigger);
}
'''),
    dict(file='CvPythonPlayerLoader.cpp', what='python names', mode='after',
         anchor=['.def("resetEventOccured", &CyPlayer::resetEventOccured, "void (int /*EventTypes*/ eEvent)")'],
         text='''        .def("getEventOccuredTurn", &CyPlayer::getEventOccuredTurn, "int (int /*EventTypes*/ eEvent) - turn of the latest occurrence incl. expired ones, -1 if none; ''' + M['PY'] + '''")
        .def("isTriggerFired", &CyPlayer::isTriggerFired, "bool (int /*EventTriggerTypes*/ eTrigger) - ''' + M['PY'] + '''")'''),
    dict(file='CyCity.h', what='declaration', mode='after',
         anchor=['int getBuildingOriginalTime(int /*BuildingTypes*/ iIndex) const;'],
         text='    python::list getBuildingLedger() const; // ' + M['PY'] + ': [(iBuilding, iBuiltBy, iYearBuilt), ...]'),
    dict(file='CyCity.cpp', what='definition', mode='before',
         anchor=['int CyCity::getProgressOnUnit(int iIndex) const'],
         text='''// ''' + M['PY'] + ''': every building of the city with who built it and the game year, ascending by type
python::list CyCity::getBuildingLedger() const
{
    python::list aList = python::list();
    const std::map<BuildingTypes, BuiltBuildingData> ledger = m_pCity->getBuildingLedger();
    for (std::map<BuildingTypes, BuiltBuildingData>::const_iterator it = ledger.begin(); it != ledger.end(); ++it)
    {
        aList.append(python::make_tuple((int)it->first, (int)it->second.eBuiltBy, it->second.iTimeBuilt));
    }
    return aList;
}
'''),
    dict(file='CvPythonCityLoader.cpp', what='python name', mode='after',
         anchor=['.def("getBuildingOriginalTime", &CyCity::getBuildingOriginalTime, "int (int BuildingType) - original build date")'],
         text='        .def("getBuildingLedger", &CyCity::getBuildingLedger, "list of (iBuilding, iBuiltBy, iYearBuilt) - ' + M['PY'] + '")'),
]))


if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches15perf.py'))
