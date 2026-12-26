# -*- coding: ascii -*-
"""Engine spike19 - the map grows EAST when a save is read (round 16 "Sun Room", engineer r16-eng, 2026-12-08;
R16/GROW_PLAN_R16.md part E, DECISIONS_R16 26-27, study R16/research/MAP_GROW_R16.md).  THROWAWAY BUILD for one
bench load test; never installed for play.

Built on the rebuilt18 source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild18 = rebuilt18, read only; a copy is
patched).  One item, five files.  No new virtual function, no new data member (two file statics in CvMap.cpp), no
save-format change (a grown map is written by the unchanged CvMap::write / CvPlot::write: W x H plots in index order).

  S1  SAFETY RULE 2: nothing happens unless ALL of
        - the map read is the Earth map (MAP_EARTH) and its saved grid is 164 plots wide,
        - the marker file C:/Users/jeffr/HorizonsStore/bench/grow_spike.on exists and its text is a whole number
          k = 1..36 (anything else: logged, no growth).
      Without the marker the only extra work of a load is one fopen() that fails, and only for a 164-wide map; every
      other path is rebuilt18's code.
      CvMap::read: the grid becomes (164 + k) x H BEFORE the viewport is sized; the 164 x H saved plots are read in
      their save order into the slot of their own (x, y) (index y * (164 + k) + x), so every old plot keeps its
      (x, y); each new plot (x >= 164) is CvPlot::init(x, y) plus, as RAW fields only (teams and players are not read
      yet at this point of the stream: CvGame, CvMap, teams, players), the plot type and terrain of the old east-edge
      plot of its row, no feature / bonus / improvement / route / river / owner / culture / visibility; its movement
      hash and base yield computed the way CvPlot::read and recalculateBaseYield do.  setup() then sizes the path
      finders from the new grid (unchanged code).
      CvGame::onFinalInitialized (load only, everything read): CvMap::hzSpikeGrowFinish gives every new plot the area
      of its row's edge plot through CvPlot::setArea (CvArea tile counts, irrigation, yield), adds the new land plots
      to CvMap's land count, resets path distances.  The visibility / unit corrections loop that follows in
      onFinalInitialized (unchanged) runs over all plots, the new ones included.
      Log: two lines appended to C:/Users/jeffr/HorizonsStore/bench/grow_spike.log (the read: old and new size, plots
      created; the finish: land plots, areas used, plots without an area) - plus one line if a marker is unreadable.

    python apply_patches19spike.py --src=<copy>/Sources [--check] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r19spikepatch import apply_items, marker

M = marker('S1')

ITEMS = [
    ('S1', 'the map grows east on load while the bench marker file exists (spike, safety rule 2)', [
        dict(file='CvMap.cpp', what='helpers', mode='after',
             anchor=['#include "CvViewport.h"'],
             text=r'''
// ''' + M + r''' (round 16 spike, HorizonsDev\content\r16\grow\ENGINE_SPIKE.md): the map grows EAST on load ONLY
// while the bench's marker file exists (GROW_PLAN_R16 safety rule 2). Throwaway build for one load test.
#include <stdio.h>
#include <time.h>
#include <set>
namespace
{
    int s_iHzSpikeOldWidth = 0;   // width of the grid in the save, when this session's map read grew it
    int s_iHzSpikeGrown = 0;      // columns added by that read (0 = nothing to finish)

    void hzSpikeLog(const char* szLine)
    {
        FILE* f = fopen("C:/Users/jeffr/HorizonsStore/bench/grow_spike.log", "a");
        if (f != NULL)
        {
            char szTime[32] = "";
            const time_t t = time(NULL);
            const struct tm* pTm = localtime(&t);
            if (pTm != NULL)
            {
                strftime(szTime, sizeof(szTime), "%Y-%m-%d %H:%M:%S", pTm);
            }
            fprintf(f, "%s spike19 %s\n", szTime, szLine);
            fclose(f);
        }
    }

    // the number of columns to add: the marker's whole number 1..36, else 0 (no marker = 0, nothing logged)
    int hzSpikeGrowColumns()
    {
        FILE* f = fopen("C:/Users/jeffr/HorizonsStore/bench/grow_spike.on", "r");
        if (f == NULL)
        {
            return 0;
        }
        int iColumns = 0;
        if (fscanf(f, "%d", &iColumns) != 1)
        {
            iColumns = 0;
        }
        fclose(f);
        if (iColumns < 1 || iColumns > 36)
        {
            hzSpikeLog("marker grow_spike.on present but its text is not a number 1..36 - the map is NOT grown");
            return 0;
        }
        return iColumns;
    }
}'''),
        dict(file='CvMap.cpp', what='read: grid size', func='void CvMap::read(', mode='after',
             anchor=['WRAPPER_READ(wrapper, "CvMap", &m_iGridHeight);'],
             text=r'''
    // ''' + M + r''': grow only an Earth map saved 164 wide, and only while the marker exists
    const int iHzSavedWidth = m_iGridWidth;
    int iHzGrow = 0;
    if (m_eType == MAP_EARTH)
    {
        if (m_iGridWidth == 164 && m_iGridHeight > 0)
        {
            iHzGrow = hzSpikeGrowColumns();
        }
        s_iHzSpikeOldWidth = iHzGrow > 0 ? iHzSavedWidth : 0;
        s_iHzSpikeGrown = iHzGrow;
        m_iGridWidth += iHzGrow;
    }'''),
        dict(file='CvMap.cpp', what='read: plots', func='void CvMap::read(', mode='replace',
             anchor=['m_pMapPlots = new CvPlot[numPlots()];', '',
                     'for (int iI = 0; iI < numPlots(); iI++)', '{', 'm_pMapPlots[iI].read(pStream);', '}'],
             text=r'''        m_pMapPlots = new CvPlot[numPlots()];

        if (iHzGrow == 0)
        {
            for (int iI = 0; iI < numPlots(); iI++)
            {
                m_pMapPlots[iI].read(pStream);
            }
        }
        else
        {
            // ''' + M + r''': the saved plots in save order (y, then x of the OLD width) into their own (x, y)
            for (int iY = 0; iY < m_iGridHeight; iY++)
            {
                for (int iX = 0; iX < iHzSavedWidth; iX++)
                {
                    m_pMapPlots[plotNum(iX, iY)].read(pStream);
                }
            }
            int iHzCreated = 0;
            for (int iY = 0; iY < m_iGridHeight; iY++)
            {
                const CvPlot& kEdge = m_pMapPlots[plotNum(iHzSavedWidth - 1, iY)];
                for (int iX = iHzSavedWidth; iX < m_iGridWidth; iX++)
                {
                    m_pMapPlots[plotNum(iX, iY)].hzSpikeGrowInit(iX, iY, kEdge);
                    iHzCreated++;
                }
            }
            char szLine[256];
            sprintf(szLine, "read: game turn %d, grid %d x %d -> %d x %d, %d saved plots read, %d plots created (east, x %d..%d)",
                GC.getGame().getGameTurn(), iHzSavedWidth, m_iGridHeight, m_iGridWidth, m_iGridHeight,
                iHzSavedWidth * m_iGridHeight, iHzCreated, iHzSavedWidth, m_iGridWidth - 1);
            hzSpikeLog(szLine);
        }'''),
        dict(file='CvMap.cpp', what='hzSpikeGrowFinish', func='void CvMap::read(', mode='after',
             anchor=['OutputDebugString("Reading Map: End\\n");', '}'],
             text=r'''
// ''' + M + r''': after the whole save is read (CvGame::onFinalInitialized, load only): areas and counters of the
// plots the map read created. Does nothing unless this session's map read grew the map.
void CvMap::hzSpikeGrowFinish()
{
    if (s_iHzSpikeGrown <= 0 || s_iHzSpikeOldWidth <= 0)
    {
        return;
    }
    const int iOldWidth = s_iHzSpikeOldWidth;
    s_iHzSpikeGrown = 0;
    s_iHzSpikeOldWidth = 0;

    int iLand = 0;
    int iNoArea = 0;
    std::set<int> areasUsed;
    for (int iY = 0; iY < getGridHeight(); iY++)
    {
        const int iEdgeArea = plotSorenINLINE(iOldWidth - 1, iY)->getArea();
        for (int iX = iOldWidth; iX < getGridWidth(); iX++)
        {
            CvPlot* pPlot = plotSorenINLINE(iX, iY);
            if (!pPlot->isWater())
            {
                iLand++;
            }
            if (iEdgeArea != FFreeList::INVALID_INDEX && getArea(iEdgeArea) != NULL)
            {
                pPlot->setArea(iEdgeArea);
                areasUsed.insert(iEdgeArea);
            }
            else
            {
                iNoArea++;
            }
        }
    }
    changeLandPlots(iLand);
    resetPathDistance();

    char szLine[512];
    int iLen = sprintf(szLine, "finish: %d new land plots (map land plots now %d), %d new plots without an area, areas used:",
        iLand, getLandPlots(), iNoArea);
    for (std::set<int>::const_iterator it = areasUsed.begin(); it != areasUsed.end() && iLen < 440; ++it)
    {
        const CvArea* pArea = getArea(*it);
        iLen += sprintf(szLine + iLen, " %d (%d tiles%s)", *it, pArea != NULL ? pArea->getNumTiles() : -1,
            pArea != NULL && pArea->isWater() ? ", water" : "");
    }
    hzSpikeLog(szLine);
}'''),
        dict(file='CvMap.h', what='declaration', mode='after',
             anchor=['void resetPathDistance();'],
             text='''    void hzSpikeGrowFinish(); // ''' + M + ''' (round 16 spike): areas / counters of the plots a grown map read created'''),
        dict(file='CvPlot.h', what='declaration', mode='after',
             anchor=['void recalculateBaseYield();'],
             text='''    void hzSpikeGrowInit(int iX, int iY, const CvPlot& kTemplate); // ''' + M + ''' (round 16 spike): a plot a grown map read created'''),
        dict(file='CvPlot.cpp', what='hzSpikeGrowInit', mode='before',
             anchor=['void CvPlot::recalculateBaseYield()'],
             text=r'''// ''' + M + r''' (round 16 spike, HorizonsDev\content\r16\grow\ENGINE_SPIKE.md): a plot CvMap::read created when the map
// grew. Called while the map is read, before teams and players exist: raw fields only, no setter with side effects.
// Plot type and terrain of the old edge plot of the row; everything else as CvPlot::init leaves it (unowned, no feature,
// no river, unrevealed). Movement hash as at the end of CvPlot::read; base yield as recalculateBaseYield.
// Area, CvArea counters and the map's land count follow in CvMap::hzSpikeGrowFinish once the game is read.
void CvPlot::hzSpikeGrowInit(int iX, int iY, const CvPlot& kTemplate)
{
    init(iX, iY);
    m_ePlotType = kTemplate.m_ePlotType;
    m_eTerrainType = kTemplate.m_eTerrainType;
    if (getPlotType() != NO_PLOT)
    {
        m_movementCharacteristicsHash ^= g_plotTypeZobristHashes[getPlotType()];
    }
    if (getTerrainType() != NO_TERRAIN)
    {
        m_movementCharacteristicsHash ^= GC.getTerrainInfo(getTerrainType()).getZobristValue();
    }
    recalculateBaseYield();
}
'''),
        dict(file='CvGame.cpp', what='onFinalInitialized', func='void CvGame::onFinalInitialized(', mode='after',
             anchor=['averageHandicaps();'],
             text='''
        GC.getMap().hzSpikeGrowFinish(); // ''' + M + ''' (round 16 spike): nothing unless this load grew the map'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches19spike.py'))
