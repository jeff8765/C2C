# -*- coding: ascii -*-
"""Round 21 (performance), item C1.  Format: engine/r21patch.py.  Paper: perf21/notes_C.md.

C1  CvUnitAI::AI_safety of an animal (isAnimal(): owner is an animal player) searched a path (CvPathGenerator,
    iMaxTurns = iRange) to every plot of its reachable set - up to (2 * AI_searchRange(iRange) + 1)^2 plots, i.e. 81
    for a 1-move animal, 169 for 2 moves, 289 for 3 - although with iRange = 1 a path may cross only one turn end, so
    a plain-terrain animal can reach a radius of 2 x its moves; the rest of the window is searched only to fail, and a
    failing search floods every node it can reach.  A cheap flood over the same window (each step at the least cost
    CvPlot::movementCost can give it, no validity test) gives every plot the best (turn, moves left) state any path of
    the generator can have there; a plot the flood cannot reach within iRange turns cannot be the end of a path, so
    AI_safetyEval would return at its generatePath without any other effect - such plots are skipped.  When the proof
    does not hold (a path could leave the window, e.g. along a route; a small wrapping map; less than one full move)
    every plot is searched as before.  Logically result-identical: same plots evaluated, same values, same number of
    random numbers.  Only the path generator's cache differs (fewer failed searches feed its tree), which can in rare
    tie cases change a later path - see notes_C.md.  Switch: HZ_PERF21_OFF bit 4.
"""

SAFETY = 'bool CvUnitAI::AI_safety(int iRange)'

C1 = ('C1', 'AI_safety (animals): skip the path search to plots a floor-cost flood proves out of reach', [
    dict(file='CvUnitAI.cpp', what='flood helpers',
         anchor=['void CvUnitAI::AI_safetyEval(const CvPlot* plotX, const int iPass, const int iRange, const bool bAnimalDanger, int& iBestValue, const CvPlot** pBestPlot)'],
         mode='before',
         text='''\
// ---------------------------------------------------------------------------------------------------------------------
// Horizons r21 C1 (perf21, notes_C.md): AI_safety of an animal searched a path to every plot of its reachable set, most
// of them farther than the path search's turn limit lets the unit go, where the search fails only after flooding all it
// can reach.  A cheap flood with the least cost any step can have proves those plots out of reach; for them
// AI_safetyEval would have returned at its generatePath without any other effect, so AI_safety skips them.
// The arrays below are filled by every hzR21C1Flood call and read only right after it (no game state, nothing to clear).
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    int s_iHzC1X = 0;               // the window: (2 * s_iHzC1Range + 1)^2 cells around (s_iHzC1X, s_iHzC1Y)
    int s_iHzC1Y = 0;
    int s_iHzC1Range = 0;
    std::vector<int> s_aiHzC1Turn;  // best turn a path can have on the cell; MAX_INT = out of reach
    std::vector<int> s_aiHzC1Left;  // most moves a path can have left on the cell in that turn
    std::vector<int> s_aiHzC1Floor; // least cost of a step into the cell; -1 = not yet known, 0 = off the map
    std::vector<int> s_aiHzC1Queue;

    // Horizons r21 C1: the least that the move of pUnit INTO pPlot can cost (CvPlot::movementCost - keep in step with
    // it): a plot with a route as little as 1; every other move at least MOVE_DENOMINATOR (flat movement, a domain
    // change, a terrain cost of 1 or more) or 90 where the unit has a double move for the plot's feature, hills or terrain.
    int hzR21C1MoveFloor(const CvUnit* pUnit, const CvPlot* pPlot, int iDenominator)
    {
        const TerrainTypes eTerrain = pPlot->getTerrainType();

        if (pPlot->isRoute() || eTerrain == NO_TERRAIN)
        {
            return 1;
        }
        const FeatureTypes eFeature = pPlot->getFeatureType();

        if (eFeature != NO_FEATURE && pUnit->isFeatureDoubleMove(eFeature)
        || pPlot->isHills() && pUnit->isHillsDoubleMove()
        || pUnit->isTerrainDoubleMove(eTerrain))
        {
            return std::min(90, iDenominator);
        }
        return iDenominator;
    }

    // Horizons r21 C1: fills the window around pGroup for a path search with iMaxTurns.  The path generator's turns
    // (CvPathGenerator::generatePath): the start node is turn 0 with the group's moves left; a step from a node with moves
    // left stays in its turn and leaves max(0, left - cost); a step from a node with none is in the next turn and leaves
    // max(0, full moves - cost); a node of a turn above iMaxTurns is neither expanded nor accepted as a path's end.  The
    // flood makes every step at its floor cost (the least over the group's units), starts with at least a full turn of
    // moves and the largest full moves of any unit, and tests no validity - so every state a real path can have on a plot
    // is matched or beaten by the flood's, and a plot the flood does not reach is no path's end.
    // Returns false (no proof: search every plot as before) when the window could wrap onto itself, a unit has less than
    // one full move, or a path could step on from the window's edge (it might come back cheaper than the flood knows).
    bool hzR21C1Flood(const CvSelectionGroup* pGroup, int iX, int iY, int iMaxTurns, int iWindow)
    {
        const CvMap& kMap = GC.getMap();
        const int iWidth = 2 * iWindow + 1;
        const int iDenominator = GC.getMOVE_DENOMINATOR();

        if (iWindow < 1 || iMaxTurns < 0 || iDenominator < 1
        || kMap.isWrapX() && kMap.getGridWidth() <= iWidth + 1
        || kMap.isWrapY() && kMap.getGridHeight() <= iWidth + 1)
        {
            return false;
        }
        int iFullMoves = 0;
        int iLeastFullMoves = MAX_INT;
        int iNumUnits = 0;

        foreach_(const CvUnit* pLoopUnit, pGroup->units())
        {
            iFullMoves = std::max(iFullMoves, pLoopUnit->maxMoves());
            iLeastFullMoves = std::min(iLeastFullMoves, pLoopUnit->maxMoves());
            iNumUnits++;
        }
        if (iNumUnits == 0 || iLeastFullMoves < iDenominator)
        {
            return false;
        }
        // a path the generator kept from earlier in this turn was costed from the moves the group had then
        const int iStartMoves = std::max(pGroup->movesLeft(), iFullMoves);
        const int iCells = iWidth * iWidth;

        s_iHzC1X = iX;
        s_iHzC1Y = iY;
        s_iHzC1Range = iWindow;
        s_aiHzC1Turn.assign(iCells, MAX_INT);
        s_aiHzC1Left.assign(iCells, 0);
        s_aiHzC1Floor.assign(iCells, -1);
        s_aiHzC1Queue.clear();

        const int iStart = iWindow * iWidth + iWindow;
        s_aiHzC1Turn[iStart] = 0;
        s_aiHzC1Left[iStart] = iStartMoves;
        s_aiHzC1Queue.push_back(iStart);

        for (unsigned int iHead = 0; iHead < s_aiHzC1Queue.size(); iHead++)
        {
            const int iCell = s_aiHzC1Queue[iHead];
            const int iTurn = s_aiHzC1Turn[iCell];
            const int iLeft = s_aiHzC1Left[iCell];
            const int iCellDX = iCell % iWidth - iWindow;
            const int iCellDY = iCell / iWidth - iWindow;

            for (int iDY = -1; iDY <= 1; iDY++)
            {
                for (int iDX = -1; iDX <= 1; iDX++)
                {
                    const int iNextDX = iCellDX + iDX;
                    const int iNextDY = iCellDY + iDY;

                    if (iDX == 0 && iDY == 0
                    || iNextDX < -iWindow || iNextDX > iWindow || iNextDY < -iWindow || iNextDY > iWindow)
                    {
                        continue;
                    }
                    const int iNext = (iNextDY + iWindow) * iWidth + iNextDX + iWindow;

                    if (s_aiHzC1Floor[iNext] < 0)
                    {
                        const CvPlot* pNext = plotXY(iX, iY, iNextDX, iNextDY);
                        int iNewFloor = 0;

                        if (pNext != NULL)
                        {
                            iNewFloor = MAX_INT;
                            foreach_(const CvUnit* pLoopUnit, pGroup->units())
                            {
                                iNewFloor = std::min(iNewFloor, hzR21C1MoveFloor(pLoopUnit, pNext, iDenominator));
                            }
                        }
                        s_aiHzC1Floor[iNext] = iNewFloor;
                    }
                    const int iFloor = s_aiHzC1Floor[iNext];

                    if (iFloor == 0)
                    {
                        continue; // off the map
                    }
                    const int iNextTurn = (iLeft > 0) ? iTurn : iTurn + 1;
                    const int iNextLeft = std::max(0, ((iLeft > 0) ? iLeft : iFullMoves) - iFloor);

                    if (iNextTurn <= iMaxTurns
                    && (iNextTurn < s_aiHzC1Turn[iNext] || iNextTurn == s_aiHzC1Turn[iNext] && iNextLeft > s_aiHzC1Left[iNext]))
                    {
                        s_aiHzC1Turn[iNext] = iNextTurn;
                        s_aiHzC1Left[iNext] = iNextLeft;
                        s_aiHzC1Queue.push_back(iNext);
                    }
                }
            }
        }
        // a path that can still step on from a cell on the window's edge might leave the window: no proof
        for (int iCell = 0; iCell < iCells; iCell++)
        {
            const int iCellDX = iCell % iWidth - iWindow;
            const int iCellDY = iCell / iWidth - iWindow;

            if ((iCellDX == -iWindow || iCellDX == iWindow || iCellDY == -iWindow || iCellDY == iWindow)
            && s_aiHzC1Turn[iCell] != MAX_INT
            && (s_aiHzC1Turn[iCell] < iMaxTurns || s_aiHzC1Left[iCell] > 0))
            {
                return false;
            }
        }
        return true;
    }

    // Horizons r21 C1: false only for a plot the last successful hzR21C1Flood proved out of reach
    bool hzR21C1MayReach(const CvPlot* pPlot)
    {
        const int iWindow = s_iHzC1Range;
        const int iDX = dxWrap(pPlot->getX() - s_iHzC1X);
        const int iDY = dyWrap(pPlot->getY() - s_iHzC1Y);

        if (iDX < -iWindow || iDX > iWindow || iDY < -iWindow || iDY > iWindow)
        {
            return true;
        }
        return s_aiHzC1Turn[(iDY + iWindow) * (2 * iWindow + 1) + iDX + iWindow] != MAX_INT;
    }
}
'''),
    dict(file='CvUnitAI.cpp', what='AI_safety: run the flood (animals only)', func=SAFETY,
         anchor=['const CvPlot* pBestPlot = NULL;',
                 'int iBestValue = 0;',
                 'int iPass = 0;'],
         mode='after',
         text='''\
    // Horizons r21 C1 (perf21, notes_C.md): an animal skips the plots a floor-cost flood proves out of reach of a path of
    // at most iRange turns - their search in AI_safetyEval could only fail, with no other effect
    const bool bHzC1 = !(GC.getHZ_PERF21_OFF() & 4) && isAnimal()
        && hzR21C1Flood(getGroup(), getX(), getY(), iRange, iSearchRange);'''),
    dict(file='CvUnitAI.cpp', what='AI_safety: skip in the reachable-set loop', func=SAFETY,
         anchor=['const CvPlot* plotX = itr.plot();'],
         mode='after',
         text='''\
                if (bHzC1 && !hzR21C1MayReach(plotX)) // Horizons r21 C1
                {
                    continue;
                }'''),
    dict(file='CvUnitAI.cpp', what='AI_safety: skip in the simultaneous-turns loop', func=SAFETY,
         anchor=['if (!AI_plotValid(plotX))',
                 '{',
                 'continue;',
                 '}'],
         mode='after',
         text='''\
                if (bHzC1 && !hzR21C1MayReach(plotX)) // Horizons r21 C1
                {
                    continue;
                }'''),
])

ITEMS = [C1]
