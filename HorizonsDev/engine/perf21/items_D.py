# -*- coding: ascii -*-
"""Round 21 (performance), items D1 + D2: automated workers looking for a city to improve.  Format: engine/r21patch.py.
Paper: engine/perf21/notes_D.md.  Both items are in CvUnitAI.cpp only (no header, no data member, no save change).

D1  (HZ_PERF21_OFF & 8)  CvUnitAI::AI_nextCityToImprove called AI_bestCityBuild (one to three path searches, flags 0)
    for EVERY city with a worker need, and only afterwards compared the city's value with the best so far.  The city's
    value (workers needed / have, x 1000, x 2 for the capital) does not depend on AI_bestCityBuild and the path can only
    divide it (value / (turns + 1)).  The cities are now taken best value first (ties: the walk's order) and the walk
    stops at the first city whose undivided value cannot beat - or tie-win against - the best divided value: the same
    winner (same plot, build, works-slot flag), found with AI_bestCityBuild and the second path search run only for
    cities that can still win.
D2  (HZ_PERF21_OFF & 2048)  CvUnitAI::AI_bestCityBuild: both passes take a plot only while fewer units than iMaxWorkers
    hold a build mission on it, and iMaxWorkers <= AI_calculatePlotWorkersNeeded + (10 if the unit stands in a city)
    whatever the path says.  When every possible candidate plot of the city is held that often, the passes (and their
    path searches) are skipped; in pass 2 such a candidate is skipped before its path search.  Same answer.

Neither item calls a random number; both only skip path searches whose result could not change the decision.  Strictly
they are not result-neutral (the path generator re-uses its search tree between searches with the same flags, and the
per-plot danger caches are filled as a side effect), see notes_D.md.
"""

D1 = ('D1', 'AI_nextCityToImprove: best city value first, AI_bestCityBuild only for cities that can still win', [
    dict(file='CvUnitAI.cpp', what='candidate record and order',
         anchor=['// Returns true if a mission was pushed...',
                 'bool CvUnitAI::AI_nextCityToImprove(CvCity* pCity)'],
         mode='before',
         text='''\
// Horizons r21 D1 (2026-12, performance): a city AI_nextCityToImprove may send the worker to - its value before the
// path (iValue), its position in the walk over the owner's cities (iIndex: the tie-break of the original walk).
namespace
{
    struct HzPerf21CityCandidate
    {
        int iValue;
        int iIndex;
        const CvCity* pCity;
    };

    bool hzPerf21CityCandidateBefore(const HzPerf21CityCandidate& a, const HzPerf21CityCandidate& b)
    {
        if (a.iValue != b.iValue)
        {
            return a.iValue > b.iValue;
        }
        return a.iIndex < b.iIndex;
    }
}
'''),
    dict(file='CvUnitAI.cpp', what='the pruned walk', func='bool CvUnitAI::AI_nextCityToImprove(',
         anchor=['foreach_(const CvCity * pLoopCity, GET_PLAYER(getOwner()).cities())'],
         mode='before',
         text='''\
    // Horizons r21 D1 (2026-12, performance): the walk below ran AI_bestCityBuild (one to three path searches) for every
    // city with a worker need and compared the city's value with the best one only afterwards.  That value (workers
    // needed / have, x 1000, x 2 for the capital) does not depend on AI_bestCityBuild, and the path can only divide it
    // (iValue / (iPathTurns + 1) <= iValue).  So the cities are taken best value first, and the walk stops at the first
    // city whose undivided value cannot beat the best divided value found so far (nor tie-win against it: in the walk
    // below the earlier city wins a tie, here the lower walk index does).  Same plot, build and works-slot flag as the
    // walk below; AI_bestCityBuild and the second path search run only for cities that can still win.
    // HZ_PERF21_OFF & 8: the walk below, unchanged.
    if (!(GC.getHZ_PERF21_OFF() & 8))
    {
        std::vector<HzPerf21CityCandidate> aHzCandidates;
        aHzCandidates.reserve(GET_PLAYER(getOwner()).getNumCities());
        int iHzIndex = 0;

        foreach_(const CvCity* pLoopCity, GET_PLAYER(getOwner()).cities())
        {
            iHzIndex++;

            if (pLoopCity != pCity)
            {
                const int iWorkersNeeded = pLoopCity->AI_getWorkersNeeded();
                const int iWorkersHave = pLoopCity->getNumWorkers();

                int iValue = 100 * std::max(0, iWorkersNeeded - iWorkersHave) + 10 * iWorkersNeeded;

                iValue *= (iWorkersNeeded + 1);
                iValue /= (iWorkersHave + 1);

                if (iValue > 0)
                {
                    iValue *= 1000;

                    if (pLoopCity->isCapital())
                    {
                        iValue *= 2;
                    }
                    // (a value that overflowed to <= 0 never wins below either: it needs iValue > iBestValue >= 0)
                    if (iValue > 0)
                    {
                        HzPerf21CityCandidate kCandidate;
                        kCandidate.iValue = iValue;
                        kCandidate.iIndex = iHzIndex;
                        kCandidate.pCity = pLoopCity;
                        aHzCandidates.push_back(kCandidate);
                    }
                }
            }
        }
        std::sort(aHzCandidates.begin(), aHzCandidates.end(), hzPerf21CityCandidateBefore);

        int iHzBestIndex = MAX_INT;

        for (int iHzI = 0; iHzI < (int)aHzCandidates.size(); iHzI++)
        {
            const HzPerf21CityCandidate& kCandidate = aHzCandidates[iHzI];

            // sorted (value down, index up): neither this city nor any later one can beat or tie-win against the best
            if (kCandidate.iValue < iBestValue || (kCandidate.iValue == iBestValue && kCandidate.iIndex > iHzBestIndex))
            {
                break;
            }
            CvPlot* pPlot;
            BuildTypes eBuild;
            if (AI_bestCityBuild(kCandidate.pCity, &pPlot, &eBuild, NULL, this))
            {
                FAssert(pPlot != NULL);
                FAssert(eBuild != NO_BUILD);
                const bool bHzSlot = s_pHzSlotPlot != NULL && s_pHzSlotPlot == pPlot; // Horizons r15 A5

                if (AI_plotValid(pPlot))
                {
                    PROFILE("CvUnitAI::AI_nextCityToImprove.Pathing");
                    int iPathTurns;
                    if (generatePath(pPlot, iBasePathFlags, true, &iPathTurns))
                    {
                        const int iValue = kCandidate.iValue / (iPathTurns + 1);

                        if (iValue > iBestValue || (iValue == iBestValue && iValue > 0 && kCandidate.iIndex < iHzBestIndex))
                        {
                            iBestValue = iValue;
                            eBestBuild = eBuild;
                            pBestPlot = pPlot;
                            bHzBestSlot = bHzSlot; // Horizons r15 A5
                            iHzBestIndex = kCandidate.iIndex;
                            FAssert(!atPlot(pBestPlot) || NULL == pCity || pCity->AI_getWorkersNeeded() == 0 || pCity->getNumWorkers() > pCity->AI_getWorkersNeeded() + 1);
                        }
                    }
                }
            }
        }
    }
    else // Horizons r21 D1: switched off - the original walk
    {'''),
    dict(file='CvUnitAI.cpp', what='end of the switched-off walk', func='bool CvUnitAI::AI_nextCityToImprove(',
         anchor=['if (pBestPlot != NULL)',
                 '{',
                 'FASSERT_BOUNDS(0, GC.getNumBuildInfos(), eBestBuild);'],
         mode='before',
         text='''\
    } // Horizons r21 D1: end of the switched-off walk
'''),
])

D2 = ('D2', 'AI_bestCityBuild: no path search when no path result could let a plot through the worker count', [
    dict(file='CvUnitAI.cpp', what='skip both passes when every candidate is held', func='bool CvUnitAI::AI_bestCityBuild(',
         anchor=['for (int iPass = 0; iPass < 2; iPass++)'],
         mode='replace',
         text='''\
    // Horizons r21 D2 (2026-12, performance): both passes below take a plot only while fewer units than iMaxWorkers
    // hold a build mission on it (AI_plotTargetMissionAIs), and whatever the path search says, iMaxWorkers is 1 or
    // AI_calculatePlotWorkersNeeded (>= 1), plus 10 only when pUnit stands in a city.  If every plot that could be a
    // candidate of either pass (a best build of value > 0, worked by this city, not pIgnorePlot - the passes filter
    // further, never less) is held by at least that many units, neither pass can take anything: they and their path
    // searches are skipped (the works-slot fallback after them still applies).  Same answer.  Pass 2 skips such a plot
    // before its path search, below.  HZ_PERF21_OFF & 2048: bHzAnyOpen stays true, the passes run as before.
    const bool bHzPerf21D2 = !(GC.getHZ_PERF21_OFF() & 2048);
    const int iHzInCityWorkers = (pUnit != NULL && pUnit->plot()->isCity()) ? 10 : 0;
    bool bHzAnyOpen = true;

    if (bHzPerf21D2)
    {
        bHzAnyOpen = false;

        for (int iI = 0; iI < pCity->getNumCityPlots() && !bHzAnyOpen; iI++)
        {
            const BuildTypes eHzBuild = pCity->AI_getBestBuild(iI);

            if (eHzBuild == NO_BUILD || pCity->AI_getBestBuildValue(iI) <= 0)
            {
                continue;
            }
            const CvPlot* pHzPlot = plotCity(pCity->getX(), pCity->getY(), iI);

            if (pHzPlot == NULL || pHzPlot->getWorkingCity() != pCity || pHzPlot == pIgnorePlot)
            {
                continue;
            }
            const int iHzHeld = kOwner.AI_plotTargetMissionAIs(pHzPlot, MISSIONAI_BUILD, getGroup());
            bHzAnyOpen = iHzHeld == 0 || iHzHeld < AI_calculatePlotWorkersNeeded(pHzPlot, eHzBuild) + iHzInCityWorkers;
        }
    }

    for (int iPass = 0; bHzAnyOpen && iPass < 2; iPass++) // Horizons r21 D2'''),
    dict(file='CvUnitAI.cpp', what='pass 2: held plot before its path search', func='bool CvUnitAI::AI_bestCityBuild(',
         anchor=['// Second pass'],
         mode='after',
         text='''\
                    // Horizons r21 D2: held by so many units that no path result lets this plot through (see above)
                    if (bHzPerf21D2)
                    {
                        const int iHzHeld = kOwner.AI_plotTargetMissionAIs(pLoopPlot, MISSIONAI_BUILD, getGroup());

                        if (iHzHeld > 0 && iHzHeld >= AI_calculatePlotWorkersNeeded(pLoopPlot, eBuild) + iHzInCityWorkers)
                        {
                            continue;
                        }
                    }'''),
])

ITEMS = [D1, D2]
