# -*- coding: ascii -*-
"""Round 21 (performance), items B0 - B5.  Format: engine/r21patch.py.  Paper: perf21/notes_B.md.

Switch bits (GC.getHZ_PERF21_OFF(), item A0): B1 = 2, B2 = 32, B3 = 64, B4 = 256, B5 = 512.  B0 has no bit (a counter
that nothing in the game reads).

B0  CvPlot.cpp: g_iHzPlotEpoch21, a global int bumped after every change of a plot's owner, plot type or player city
    radius counts and on every plot reset / uninit / read.  Needed by B3 and B5 (apply B0 with either of them).
B1  CvPlayerAI: CvPlayer::canFound memoised for the length of one found-value pass (calculateCitySites,
    AI_updateFoundValues), used by AI_foundValue and AI_countDeadlockedBonuses.
B2  CvPlayer.cpp CvUpgradeCache: the cache is built with one visited-set walk per unit type instead of enumerating
    every upgrade path (same set of pairs).
B3  CvPlayerAI::AI_calculateStolenCityRadiusPlots: one map walk counts every owner; reused while B0's epoch, the map,
    and the game turn are unchanged.  Needs B0.
B4  CvPlayer::initTriggeredData: the full-map plot pick tests CvPlot::canTrigger's first two conditions (own plot,
    plot type) inline before calling it.
B5  CvTeamAI::AI_calculateAdjacentLandPlots: one map walk counts every team; reused while B0's epoch, the map, the
    game turn and every player's team are unchanged.  Needs B0.
"""

# ----------------------------------------------------------------------------------------------------------------------
B0 = ('B0', 'plot epoch: a counter bumped on every change of plot owner / plot type / player city radius', [
    dict(file='CvPlot.cpp', what='the counter',
         anchor=['static int g_plotTypeZobristHashes[NUM_PLOT_TYPES];'],
         mode='before',
         text='''\
// Horizons r21 B0 (2026-12, engine/perf21/notes_B.md): bumped after every change of a plot's owner (setOwner), plot
// type (setPlotType, hzGrowInit) or player city radius counts (changePlayerCityRadiusCount), and on every plot
// uninit / reset / read.  File-static caches in CvPlayerAI.cpp (B3) and CvTeamAI.cpp (B5) keep a value only while it
// is unchanged.  Not saved, not read by any game rule.
int g_iHzPlotEpoch21 = 0;
'''),
    dict(file='CvPlot.cpp', what='uninit', func='void CvPlot::uninit()',
         anchor=['SAFE_DELETE_ARRAY(m_aiPlayerCityRadiusCount);'],
         mode='after',
         text='''\
    ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='reset', func='void CvPlot::reset(',
         anchor=['m_eOwner = NO_PLAYER;', 'm_ePlotType = PLOT_OCEAN;'],
         mode='after',
         text='''\
    ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='setOwner', func='void CvPlot::setOwner(',
         anchor=['m_eOwner = eNewValue;'],
         mode='after',
         text='''\
            ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='setPlotType', func='void CvPlot::setPlotType(',
         anchor=['m_ePlotType = eNewValue;'],
         mode='after',
         text='''\
    ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='hzGrowInit', func='void CvPlot::hzGrowInit(',
         anchor=['m_ePlotType = kTemplate.m_ePlotType;'],
         mode='after',
         text='''\
    ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='changePlayerCityRadiusCount', func='void CvPlot::changePlayerCityRadiusCount(',
         anchor=['m_aiPlayerCityRadiusCount[eIndex] += iChange;'],
         mode='after',
         text='''\
        ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
    dict(file='CvPlot.cpp', what='read (owner, plot type and radius counts are read by now)',
         func='void CvPlot::read(FDataStreamBase* pStream)',
         anchor=['m_aiPlayerCityRadiusCount = new char[cCount];',
                 'WRAPPER_READ_ARRAY(wrapper, "CvPlot", cCount, m_aiPlayerCityRadiusCount);',
                 '}'],
         mode='after',
         text='''\
    ++g_iHzPlotEpoch21; // Horizons r21 B0'''),
])

# ----------------------------------------------------------------------------------------------------------------------
B1 = ('B1', 'canFound memoised for the length of one found-value pass', [
    dict(file='CvPlayerAI.cpp', what='the memo',
         anchor=['void CvPlayerAI::AI_updateFoundValues(bool bClear, const CvArea* area) const'],
         mode='before',
         text='''\
// Horizons r21 B1 (2026-12, engine/perf21/notes_B.md): CvPlayer::canFound memoised for the length of one found-value
// pass.  calculateCitySites -> AI_updateFoundValues / AI_recalculateFoundValues -> AI_foundValue ->
// AI_countDeadlockedBonuses asked canFound of the same plots again and again (every plot within a city radius of every
// resource around every candidate site), each answer a rect scan for nearby cities.  Inside a pass nothing canFound
// reads changes (the pass writes only found values and area best found values, and has no random numbers), so the
// first answer per plot is kept until the outermost pass of that player ends; then the memo is dead.  A pass of
// another player opened inside one (possible through CvArea::getBestFoundValue) runs without the memo.
namespace
{
    int s_iHzFoundMemoDepth = 0;
    PlayerTypes s_eHzFoundMemoPlayer = NO_PLAYER;
    const CvMap* s_pHzFoundMemoMap = NULL;
    std::vector<signed char> s_aiHzFoundMemo; // per plot index: -1 = not asked yet, 0 / 1 = canFound's answer

    class HzFoundMemoScope
    {
    public:
        explicit HzFoundMemoScope(const PlayerTypes ePlayer) : m_bCounted(false)
        {
            if (GC.getHZ_PERF21_OFF() & 2)
            {
                return;
            }
            if (s_iHzFoundMemoDepth == 0)
            {
                s_eHzFoundMemoPlayer = ePlayer;
                s_pHzFoundMemoMap = &GC.getMap();
                s_aiHzFoundMemo.assign((size_t)GC.getMap().numPlots(), (signed char)-1);
            }
            else if (s_eHzFoundMemoPlayer != ePlayer)
            {
                return;
            }
            s_iHzFoundMemoDepth++;
            m_bCounted = true;
        }

        ~HzFoundMemoScope()
        {
            if (m_bCounted)
            {
                s_iHzFoundMemoDepth--;
                if (s_iHzFoundMemoDepth == 0)
                {
                    s_eHzFoundMemoPlayer = NO_PLAYER;
                    s_pHzFoundMemoMap = NULL;
                }
            }
        }

    private:
        bool m_bCounted;
    };

    // = kPlayer.canFound(iX, iY, false); from the memo while a pass of kPlayer is open on the current map
    bool hzCanFoundMemo(const CvPlayer& kPlayer, const int iX, const int iY)
    {
        if (s_iHzFoundMemoDepth > 0 && s_eHzFoundMemoPlayer == kPlayer.getID() && s_pHzFoundMemoMap == &GC.getMap())
        {
            const CvPlot* pPlot = GC.getMap().plot(iX, iY);

            if (pPlot != NULL)
            {
                const int iIndex = GC.getMap().plotNum(pPlot->getX(), pPlot->getY());

                if (iIndex >= 0 && iIndex < (int)s_aiHzFoundMemo.size())
                {
                    signed char& cMemo = s_aiHzFoundMemo[iIndex];

                    if (cMemo < 0)
                    {
                        cMemo = kPlayer.canFound(iX, iY, false) ? 1 : 0;
                    }
                    return cMemo != 0;
                }
            }
        }
        return kPlayer.canFound(iX, iY, false);
    }
}
'''),
    dict(file='CvPlayerAI.cpp', what='AI_updateFoundValues opens a pass',
         func='void CvPlayerAI::AI_updateFoundValues(bool bClear, const CvArea* area) const',
         anchor=['std::vector<CvArea*> aUncalculatedAreas;'],
         mode='before',
         text='''\
    HzFoundMemoScope hzFoundMemo(getID()); // Horizons r21 B1: canFound memoised while this pass runs
'''),
    dict(file='CvPlayerAI.cpp', what='calculateCitySites opens a pass',
         func='void CvPlayerAI::calculateCitySites() const',
         anchor=['isCalulatingCitySites = true;'],
         mode='after',
         text='''\
        HzFoundMemoScope hzFoundMemo(getID()); // Horizons r21 B1: canFound memoised while the city sites are found'''),
    dict(file='CvPlayerAI.cpp', what='AI_foundValue asks the memo',
         func='int CvPlayerAI::AI_foundValue(int iX, int iY, int iMinRivalRange, bool bStartingLoc) const',
         anchor=['if (!canFound(iX, iY))'],
         mode='replace',
         text='''\
    if (!hzCanFoundMemo(*this, iX, iY)) // Horizons r21 B1 (= canFound(iX, iY) outside a found-value pass)'''),
    dict(file='CvPlayerAI.cpp', what='AI_countDeadlockedBonuses asks the memo',
         func='int CvPlayerAI::AI_countDeadlockedBonuses(const CvPlot* plot0) const',
         anchor=['if (canFound(plotY->getX(), plotY->getY(), false))'],
         mode='replace',
         text='''\
                            if (hzCanFoundMemo(*this, plotY->getX(), plotY->getY())) // Horizons r21 B1 (= canFound(.., false))'''),
])

# ----------------------------------------------------------------------------------------------------------------------
B2 = ('B2', 'CvUpgradeCache built with one visited-set walk per unit type', [
    dict(file='CvPlayer.cpp', what='the closure builder',
         anchor=['template < class DirectUpgradeCont_, class ValidUpgradeCont_ >'],
         mode='before',
         text='''\
    // Horizons r21 B2 (2026-12, engine/perf21/notes_B.md): init() enumerates every upgrade PATH from every unit type
    // (a depth-first walk with no visited set that scans the whole direct-upgrade list at every step), exponential in
    // the depth of the upgrade tree; with 2,418 unit types it cost about 0.2 s per player at the first upgrade check
    // after every load.  This builds the same set - (base, t) for every unit type t reached from base over one or more
    // direct upgrades - with one walk per base that expands each unit type at most once.  Only find() reads the set.
    void initClosure()
    {
        PROFILE_FUNC();

        const int iNumUnits = GC.getNumUnitInfos();
        std::vector< std::vector<UnitTypes> > aDirect(iNumUnits);

        for (int iUnit = 0; iUnit < iNumUnits; iUnit++)
        {
            const CvUnitInfo& unitInfo = GC.getUnitInfo(static_cast<UnitTypes>(iUnit));
            for (int i = 0; i < unitInfo.getNumUnitUpgrades(); i++)
            {
                aDirect[iUnit].push_back(static_cast<UnitTypes>(unitInfo.getUnitUpgrade(i)));
            }
        }
        std::vector<int> aiExpandedFor(iNumUnits, -1); // the last base unit for which the type was put on the stack
        std::vector<int> aiStack;

        for (int iBase = 0; iBase < iNumUnits; iBase++)
        {
            aiStack.clear();
            aiStack.push_back(iBase);

            while (!aiStack.empty())
            {
                const int iType = aiStack.back();
                aiStack.pop_back();

                const std::vector<UnitTypes>& aNext = aDirect[iType];

                for (int j = 0; j < (int)aNext.size(); j++)
                {
                    const int iTo = aNext[j];

                    m_validUpgrades.insert(UpgradePair(static_cast<UnitTypes>(iBase), aNext[j]));

                    // a target outside the unit list has no upgrades of its own (init() found none for it either)
                    if (iTo >= 0 && iTo < iNumUnits && aiExpandedFor[iTo] != iBase)
                    {
                        aiExpandedFor[iTo] = iBase;
                        aiStack.push_back(iTo);
                    }
                }
            }
        }
        m_init = true;
    }
'''),
    dict(file='CvPlayer.cpp', what='upgradeAvailable builds with initClosure',
         anchor=['if (!m_init)', '{', 'init();', '}'],
         mode='replace',
         text='''\
        if (!m_init)
        {
            if (!(GC.getHZ_PERF21_OFF() & 32)) // Horizons r21 B2
            {
                initClosure();
            }
            else init();
        }'''),
])

# ----------------------------------------------------------------------------------------------------------------------
B3 = ('B3', 'stolen city radius plots: one map walk counts every owner, reused while no plot changed', [
    dict(file='CvPlayerAI.cpp', what='the counts',
         anchor=['int CvPlayerAI::AI_calculateStolenCityRadiusPlots(PlayerTypes ePlayer) const'],
         mode='before',
         text='''\
// Horizons r21 B3 (2026-12, engine/perf21/notes_B.md): AI_getCloseBordersAttitude asks this once per other player each
// time its cache is dropped (AI_doTurnPre, every turn of this player), and each call walked the whole map.  One walk
// now counts the plots of every owner that lie in one of our city radii; the counts are reused while nothing they
// read can have changed: same map, same game turn, and no change of any plot's owner or player city radius counts
// since (g_iHzPlotEpoch21, item B0 in CvPlot.cpp, bumped after every such change and on every plot reset / read).
extern int g_iHzPlotEpoch21;
namespace
{
    struct HzStolenRadiusCounts
    {
        bool bValid;
        int iEpoch;
        int iTurn;
        int iNumPlots;
        const CvMap* pMap;
        int aiCount[MAX_PLAYERS]; // per owner: its plots inside a city radius of the counting player
    };
    HzStolenRadiusCounts s_aHzStolenRadius[MAX_PLAYERS]; // per counting player; static storage starts all zero = invalid

    int hzStolenCityRadiusPlots(const PlayerTypes eMe, const PlayerTypes ePlayer)
    {
        HzStolenRadiusCounts& kCounts = s_aHzStolenRadius[eMe];
        const CvMap& kMap = GC.getMap();
        const int iNumPlots = kMap.numPlots();
        const int iTurn = GC.getGame().getGameTurn();

        if (!kCounts.bValid || kCounts.iEpoch != g_iHzPlotEpoch21 || kCounts.iTurn != iTurn
        || kCounts.iNumPlots != iNumPlots || kCounts.pMap != &kMap)
        {
            for (int iP = 0; iP < MAX_PLAYERS; iP++)
            {
                kCounts.aiCount[iP] = 0;
            }
            for (int iI = 0; iI < iNumPlots; iI++)
            {
                const CvPlot* pLoopPlot = kMap.plotByIndex(iI);
                const PlayerTypes eOwner = pLoopPlot->getOwner();

                if (eOwner >= 0 && eOwner < MAX_PLAYERS && pLoopPlot->isPlayerCityRadius(eMe))
                {
                    kCounts.aiCount[eOwner]++;
                }
            }
            kCounts.bValid = true;
            kCounts.iEpoch = g_iHzPlotEpoch21;
            kCounts.iTurn = iTurn;
            kCounts.iNumPlots = iNumPlots;
            kCounts.pMap = &kMap;
        }
        return kCounts.aiCount[ePlayer];
    }
}

'''),
    dict(file='CvPlayerAI.cpp', what='AI_calculateStolenCityRadiusPlots reads the counts',
         func='int CvPlayerAI::AI_calculateStolenCityRadiusPlots(PlayerTypes ePlayer) const',
         anchor=['FAssert(ePlayer != getID());'],
         mode='after',
         text='''\

    if (!(GC.getHZ_PERF21_OFF() & 64) && ePlayer >= 0 && ePlayer < MAX_PLAYERS) // Horizons r21 B3
    {
        return hzStolenCityRadiusPlots(getID(), ePlayer);
    }'''),
])

# ----------------------------------------------------------------------------------------------------------------------
B4 = ('B4', 'event plot pick: canTrigger\'s own-plot and plot-type tests made inline first', [
    dict(file='CvPlayer.cpp', what='full-map plot pick',
         func='EventTriggeredData* CvPlayer::initTriggeredData(',
         anchor=['if (bPickPlot)',
                 '{',
                 'for (int iPlot = 0; iPlot < GC.getMap().numPlots(); ++iPlot)'],
         mode='replace',
         text='''\
        if (bPickPlot && !(GC.getHZ_PERF21_OFF() & 256))
        {
            // Horizons r21 B4 (2026-12, engine/perf21/notes_B.md): the first two tests of CvPlot::canTrigger (own plot,
            // plot type) made here, so most plots are passed over without the call (179 of the 203 triggers that scan
            // the whole map are own-plot triggers).  canTrigger has no side effect: the same plots in the same order
            // reach apPlots, so the "Event pick plot" draw below is unchanged.
            const PlayerTypes eHzMe = getID();
            const bool bHzOwnPlot = kTrigger.isOwnPlot();
            const int iHzPlotType = kTrigger.getPlotType();
            const CvMap& kHzMap = GC.getMap();
            const int iHzNumPlots = kHzMap.numPlots();

            for (int iPlot = 0; iPlot < iHzNumPlots; ++iPlot)
            {
                CvPlot* pLoopPlot = kHzMap.plotByIndex(iPlot);

                if (bHzOwnPlot && pLoopPlot->getOwner() != eHzMe)
                {
                    continue;
                }
                if (iHzPlotType != NO_PLOT && pLoopPlot->getPlotType() != iHzPlotType)
                {
                    continue;
                }
                if (pLoopPlot->canTrigger(eEventTrigger, eHzMe))
                {
                    apPlots.push_back(pLoopPlot);
                }
            }
        }
        else if (bPickPlot)
        {
            for (int iPlot = 0; iPlot < GC.getMap().numPlots(); ++iPlot)'''),
])

# ----------------------------------------------------------------------------------------------------------------------
B5 = ('B5', 'adjacent land plots: one map walk counts every team, reused while nothing it reads changed', [
    dict(file='CvTeamAI.cpp', what='the counts',
         anchor=['int CvTeamAI::AI_calculateAdjacentLandPlots(const TeamTypes eTeam) const'],
         mode='before',
         text='''\
// Horizons r21 B5 (2026-12, engine/perf21/notes_B.md): AI_isLandTarget (close-borders attitude, war planning, vassal
// and peace checks) asks this for one team after another, and each call walked the whole map.  One walk now counts,
// for every other team, its land plots next to a land plot of ours - the same test per plot as below; the counts are
// reused while nothing they read can have changed: same map and game turn, every player still in the same team, and
// no change of any plot's owner or plot type since (g_iHzPlotEpoch21, item B0 in CvPlot.cpp).
extern int g_iHzPlotEpoch21;
namespace
{
    struct HzAdjacentLandCounts
    {
        bool bValid;
        int iEpoch;
        int iTurn;
        int iNumPlots;
        const CvMap* pMap;
        int aiPlayerTeam[MAX_PLAYERS]; // every player's team when counted (CvPlot::getTeam goes through it)
        int aiCount[MAX_TEAMS]; // per other team: its land plots adjacent to a land plot of the counting team
    };
    HzAdjacentLandCounts s_aHzAdjacentLand[MAX_TEAMS]; // per counting team; static storage starts all zero = invalid

    int hzAdjacentLandPlots(const TeamTypes eMe, const TeamTypes eTeam)
    {
        HzAdjacentLandCounts& kCounts = s_aHzAdjacentLand[eMe];
        const CvMap& kMap = GC.getMap();
        const int iNumPlots = kMap.numPlots();
        const int iTurn = GC.getGame().getGameTurn();

        bool bFresh = kCounts.bValid && kCounts.iEpoch == g_iHzPlotEpoch21 && kCounts.iTurn == iTurn
            && kCounts.iNumPlots == iNumPlots && kCounts.pMap == &kMap;

        for (int iP = 0; bFresh && iP < MAX_PLAYERS; iP++)
        {
            if (kCounts.aiPlayerTeam[iP] != (int)GET_PLAYER((PlayerTypes)iP).getTeam())
            {
                bFresh = false;
            }
        }
        if (!bFresh)
        {
            for (int iT = 0; iT < MAX_TEAMS; iT++)
            {
                kCounts.aiCount[iT] = 0;
            }
            for (int iI = 0; iI < iNumPlots; iI++)
            {
                const CvPlot* pLoopPlot = kMap.plotByIndex(iI);

                // unowned plots have team NO_TEAM, which this table never answers for
                if (pLoopPlot->getOwner() == NO_PLAYER || pLoopPlot->isWater())
                {
                    continue;
                }
                const TeamTypes eTeamX = pLoopPlot->getTeam();

                if (eTeamX >= 0 && eTeamX < MAX_TEAMS && eTeamX != eMe && pLoopPlot->isAdjacentTeam(eMe, true))
                {
                    kCounts.aiCount[eTeamX]++;
                }
            }
            for (int iP = 0; iP < MAX_PLAYERS; iP++)
            {
                kCounts.aiPlayerTeam[iP] = (int)GET_PLAYER((PlayerTypes)iP).getTeam();
            }
            kCounts.bValid = true;
            kCounts.iEpoch = g_iHzPlotEpoch21;
            kCounts.iTurn = iTurn;
            kCounts.iNumPlots = iNumPlots;
            kCounts.pMap = &kMap;
        }
        return kCounts.aiCount[eTeam];
    }
}

'''),
    dict(file='CvTeamAI.cpp', what='AI_calculateAdjacentLandPlots reads the counts',
         func='int CvTeamAI::AI_calculateAdjacentLandPlots(const TeamTypes eTeam) const',
         anchor=['FAssertMsg(eTeam != getID(), "shouldn\'t call this function on ourselves");'],
         mode='after',
         text='''\

    if (!(GC.getHZ_PERF21_OFF() & 512) && eTeam >= 0 && eTeam < MAX_TEAMS && eTeam != getID()) // Horizons r21 B5
    {
        return hzAdjacentLandPlots(getID(), eTeam);
    }'''),
])

ITEMS = [B0, B1, B2, B3, B4, B5]

if __name__ == '__main__':
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import r21patch
    sys.exit(r21patch.apply_items(ITEMS, sys.argv, 'items_B.py'))
