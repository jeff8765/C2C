# -*- coding: ascii -*-
"""Engine rebuilt19 - "Sun Room" (round 16 patch 16.1, engineer r16-eng, 2026-12-08; R16/GROW_PLAN_R16.md part F,
DECISIONS_R16 26-30, contract R16/grow/INTERFACE_GROW.md sections 1 and 2, paper R16/grow/eng/ENGINE_R19.md).

Built on the rebuilt18 source (C:/Users/jeffr/HorizonsStore/engine/c2cbuild18 = rebuilt18, read only; a fresh copy
is patched).  No new virtual function, no new data member (file statics only), no save-format change.

  G1  THE GROW RULE (the spike's S1 ported, the marker file replaced by the final rule of INTERFACE_GROW 1):
      while the Earth map of a save is read, it grows EAST by k columns iff the saved grid is 164 x 164, the global
      define HZ_SUNROOM_COLUMNS = k is 1..36, the save's map script (CvInitCore, read from the save's head before the
      map) is C2C_Sol (extension ignored, case-insensitive) and the save stores fewer than 3 custom map options.
      Old plots keep (x, y); each new plot = init(x, y) + plot type / terrain of its row's old edge plot (raw, the
      spike's hzGrowInit); after the whole save is read (CvGame::onFinalInitialized) the new plots get their row's
      edge area through setArea, the map's land count and path distances are updated (the spike's finish).
      Log HorizonsGrow.log through gDLL->logMsg (game Logs folder, needs LoggingEnabled = 1): GROW read / GROW finish,
      or NOT GROWN with the reason once the define is set.
  V1  THE FOG EXPORT (INTERFACE_GROW 2):
      A  CyPlot.changeVisibilityCount(iTeam, iChange, iSeeInvisible, bUpdatePlotGroups) = CvPlot::changeVisibilityCount
         (range-checked; the engine wipes such counts at every turn end, load and recalculation).
      B  persistent extra sight: CyPlot.hzSetExtraSight(iTeam, bOn) -> bool, CyPlot.hzHasExtraSight(iTeam) -> bool,
         CyMap.hzClearExtraSight() -> int, CyMap.hzNumExtraSight() -> int.  One flag per (plot index, team) in a file
         static set of CvPlot.cpp; CvMap::updateSight(bIncrement) - the function every sight rebuild and every
         symmetric remove / re-add goes through - adds or removes one count per flag; CvMap::reset (load, new map)
         forgets the flags (not saved: Python sets them again after a load).

    python apply_patches19sunroom.py --src=<copy>/Sources [--check] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r19patch import apply_items, marker

MG = marker('G1')
MV = marker('V1')

ITEMS = [
    ('G1', 'the Earth map of an old 164 x 164 C2C_Sol save grows east on load (HZ_SUNROOM_COLUMNS)', [
        dict(file='CvMap.cpp', what='helpers', mode='after',
             anchor=['#include "CvViewport.h"'],
             text=r'''
// ''' + MG + r''' (round 16 "Sun Room", HorizonsDev\content\r16\grow\eng\ENGINE_R19.md, INTERFACE_GROW 1):
// the Earth map of an old C2C_Sol save (164 x 164, fewer than 3 custom map options) grows EAST while it is read,
// by the global define HZ_SUNROOM_COLUMNS (absent / 0 = never). A grown map is 188 wide and never grows again.
#include <set>
namespace
{
    int s_iHzGrowOldWidth = 0;    // saved width when this session's map read grew the map
    int s_iHzGrown = 0;           // columns added by that read (0 = nothing to finish)

    // the columns to add to a 164 x 164 Earth map being read: the define's value when every test passes, else 0
    int hzSunroomColumns()
    {
        const int iColumns = GC.getDefineINT("HZ_SUNROOM_COLUMNS", 0);
        if (iColumns == 0)
        {
            return 0;                     // the patch is not installed: no log
        }
        const CvInitCore& kInit = GC.getInitCore();
        CvWString szScript = kInit.getMapScriptName();
        const CvWString::size_type iDot = szScript.find(L'.');
        if (iDot != CvWString::npos)
        {
            szScript = szScript.substr(0, iDot);
        }
        const int iOptions = kInit.getNumCustomMapOptions();
        const char* szWhy = NULL;
        if (iColumns < 1 || iColumns > 36)
        {
            szWhy = "the define HZ_SUNROOM_COLUMNS is not 1..36";
        }
        else if (_wcsicmp(szScript.c_str(), L"C2C_Sol") != 0)
        {
            szWhy = "the map script is not C2C_Sol";
        }
        else if (iOptions >= 3)
        {
            szWhy = "3 or more custom map options (a game made with the Sun room option)";
        }
        if (szWhy != NULL)
        {
            logging::logMsg("HorizonsGrow.log", "NOT GROWN (164 x 164): %s (script %s, %d custom map options, define %d)",
                szWhy, CvString(szScript).GetCString(), iOptions, iColumns);
            return 0;
        }
        return iColumns;
    }
}'''),
        dict(file='CvMap.cpp', what='read: grid size', func='void CvMap::read(', mode='after',
             anchor=['WRAPPER_READ(wrapper, "CvMap", &m_iGridHeight);'],
             text=r'''
    // ''' + MG + r''': the grow rule (INTERFACE_GROW 1), for the Earth map only
    const int iHzSavedWidth = m_iGridWidth;
    int iHzGrow = 0;
    if (m_eType == MAP_EARTH)
    {
        if (m_iGridWidth == 164 && m_iGridHeight == 164)
        {
            iHzGrow = hzSunroomColumns();
        }
        s_iHzGrowOldWidth = iHzGrow > 0 ? iHzSavedWidth : 0;
        s_iHzGrown = iHzGrow;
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
            // ''' + MG + r''': the saved plots in save order (y, then x of the OLD width) into their own (x, y)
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
                    m_pMapPlots[plotNum(iX, iY)].hzGrowInit(iX, iY, kEdge);
                    iHzCreated++;
                }
            }
            logging::logMsg("HorizonsGrow.log", "GROW read: game turn %d, grid %d x %d -> %d x %d, script %s, %d custom map options, %d saved plots read, %d plots created (east, x %d..%d)",
                GC.getGame().getGameTurn(), iHzSavedWidth, m_iGridHeight, m_iGridWidth, m_iGridHeight,
                CvString(GC.getInitCore().getMapScriptName()).GetCString(), GC.getInitCore().getNumCustomMapOptions(),
                iHzSavedWidth * m_iGridHeight, iHzCreated, iHzSavedWidth, m_iGridWidth - 1);
        }'''),
        dict(file='CvMap.cpp', what='hzGrowFinish', func='void CvMap::read(', mode='after',
             anchor=['OutputDebugString("Reading Map: End\\n");', '}'],
             text=r'''
// ''' + MG + r''': after the whole save is read (CvGame::onFinalInitialized, load only): areas and counters of the
// plots the map read created. Does nothing unless this session's map read grew the map.
void CvMap::hzGrowFinish()
{
    if (s_iHzGrown <= 0 || s_iHzGrowOldWidth <= 0)
    {
        return;
    }
    const int iOldWidth = s_iHzGrowOldWidth;
    s_iHzGrown = 0;
    s_iHzGrowOldWidth = 0;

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

    char szAreas[400];
    int iLen = 0;
    szAreas[0] = '\0';
    for (std::set<int>::const_iterator it = areasUsed.begin(); it != areasUsed.end() && iLen < 340; ++it)
    {
        const CvArea* pArea = getArea(*it);
        iLen += sprintf(szAreas + iLen, " %d (%d tiles%s)", *it, pArea != NULL ? pArea->getNumTiles() : -1,
            pArea != NULL && pArea->isWater() ? ", water" : "");
    }
    logging::logMsg("HorizonsGrow.log", "GROW finish: %d new land plots (map land plots now %d), %d new plots without an area, areas used:%s",
        iLand, getLandPlots(), iNoArea, szAreas);
}'''),
        dict(file='CvMap.h', what='declaration', mode='after',
             anchor=['void resetPathDistance();'],
             text='''    void hzGrowFinish(); // ''' + MG + ''' (round 16 Sun Room): areas / counters of the plots a grown map read created'''),
        dict(file='CvPlot.h', what='declaration', mode='after',
             anchor=['void recalculateBaseYield();'],
             text='''    void hzGrowInit(int iX, int iY, const CvPlot& kTemplate); // ''' + MG + ''' (round 16 Sun Room): a plot a grown map read created'''),
        dict(file='CvPlot.cpp', what='hzGrowInit', mode='before',
             anchor=['void CvPlot::recalculateBaseYield()'],
             text=r'''// ''' + MG + r''' (round 16 Sun Room, HorizonsDev\content\r16\grow\eng\ENGINE_R19.md): a plot CvMap::read created when
// the map grew. Called while the map is read, before teams and players exist: raw fields only, no setter with side
// effects. Plot type and terrain of the old edge plot of the row; everything else as CvPlot::init leaves it (unowned,
// no feature, no river, unrevealed). Movement hash as at the end of CvPlot::read; base yield as recalculateBaseYield.
// Area, CvArea counters and the map's land count follow in CvMap::hzGrowFinish once the game is read.
void CvPlot::hzGrowInit(int iX, int iY, const CvPlot& kTemplate)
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
        GC.getMap().hzGrowFinish(); // ''' + MG + ''' (round 16 Sun Room): nothing unless this load grew the map'''),
    ]),
    ('V1', 'the fog export: CyPlot.changeVisibilityCount and the persistent extra sight', [
        dict(file='CvPlot.h', what='declarations', mode='after',
             anchor=['void changeVisibilityCount(TeamTypes eTeam, int iChange, InvisibleTypes eSeeInvisible, bool bUpdatePlotGroups, int iIntensity = 0, int iUnitID = 0);'],
             text='''    // ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2): persistent extra sight - one flag per (plot, team), re-applied by
    // CvMap::updateSight with the units' sight, forgotten by CvMap::reset; not saved
    bool hzSetExtraSight(TeamTypes eTeam, bool bOn);
    bool hzHasExtraSight(TeamTypes eTeam) const;
    static void hzApplyExtraSight(int iChange);
    static int hzClearExtraSight();
    static int hzNumExtraSight();
    static void hzForgetExtraSight();'''),
        dict(file='CvPlot.cpp', what='extra sight', mode='before',
             anchor=['int CvPlot::getStolenVisibilityCount(TeamTypes eTeam) const'],
             text=r'''// ''' + MV + r''' (round 16 Sun Room, HorizonsDev\content\r16\grow\eng\ENGINE_R19.md, INTERFACE_GROW 2): persistent extra
// sight. Every sight rebuild (turn end, load, recalculation: clearVisibilityCounts + CvMap::updateSight(true)) and every
// symmetric remove / re-add (CvMap::updateSight(false) ... (true)) passes CvMap::updateSight, which adds or removes one
// count per flag - so a flag is counted exactly when the units' sight is. Keyed by the Earth map's plot index.
#include <set>
namespace
{
    std::set<std::pair<int, int> > s_hzExtraSight;     // (plot index, team)
}

bool CvPlot::hzSetExtraSight(TeamTypes eTeam, bool bOn)
{
    if (eTeam < 0 || eTeam >= MAX_TEAMS)
    {
        return false;
    }
    const std::pair<int, int> key(GC.getMap().plotNum(getX(), getY()), (int)eTeam);
    if (bOn)
    {
        if (!s_hzExtraSight.insert(key).second)
        {
            return false;
        }
        changeVisibilityCount(eTeam, 1, NO_INVISIBLE, true);
        return true;
    }
    if (s_hzExtraSight.erase(key) == 0)
    {
        return false;
    }
    changeVisibilityCount(eTeam, -1, NO_INVISIBLE, true);
    return true;
}

bool CvPlot::hzHasExtraSight(TeamTypes eTeam) const
{
    if (eTeam < 0 || eTeam >= MAX_TEAMS)
    {
        return false;
    }
    return s_hzExtraSight.find(std::pair<int, int>(GC.getMap().plotNum(getX(), getY()), (int)eTeam)) != s_hzExtraSight.end();
}

void CvPlot::hzApplyExtraSight(int iChange)
{
    const CvMap& kMap = GC.getMap();
    for (std::set<std::pair<int, int> >::const_iterator it = s_hzExtraSight.begin(); it != s_hzExtraSight.end(); ++it)
    {
        CvPlot* pPlot = kMap.plotByIndex(it->first);
        if (pPlot != NULL)
        {
            pPlot->changeVisibilityCount((TeamTypes)it->second, iChange, NO_INVISIBLE, false);
        }
    }
}

int CvPlot::hzClearExtraSight()
{
    std::set<std::pair<int, int> > old;
    old.swap(s_hzExtraSight);
    const CvMap& kMap = GC.getMap();
    for (std::set<std::pair<int, int> >::const_iterator it = old.begin(); it != old.end(); ++it)
    {
        CvPlot* pPlot = kMap.plotByIndex(it->first);
        if (pPlot != NULL)
        {
            pPlot->changeVisibilityCount((TeamTypes)it->second, -1, NO_INVISIBLE, true);
        }
    }
    return (int)old.size();
}

int CvPlot::hzNumExtraSight()
{
    return (int)s_hzExtraSight.size();
}

void CvPlot::hzForgetExtraSight()
{
    s_hzExtraSight.clear();
}

'''),
        dict(file='CvMap.cpp', what='updateSight', func='void CvMap::updateSight(', mode='before',
             anchor=['if ( bUpdatePlotGroups )'],
             text='''    // ''' + MV + ''' (round 16 Sun Room): the persistent extra sight goes and comes with the units' sight
    if (m_eType == MAP_EARTH)
    {
        CvPlot::hzApplyExtraSight(bIncrement ? 1 : -1);
    }
'''),
        dict(file='CvMap.cpp', what='reset', func='void CvMap::reset(', mode='after',
             anchor=['uninit();'],
             text='''
    // ''' + MV + ''' (round 16 Sun Room): a map read or a new map forgets the extra-sight flags (they are not saved)
    if (m_eType == MAP_EARTH)
    {
        CvPlot::hzForgetExtraSight();
    }'''),
        dict(file='CyPlot.h', what='declarations', mode='after',
             anchor=['void changeInvisibleVisibilityCount(int iTeam, int iInvisible, int iChange);'],
             text='''    // ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2)
    void changeVisibilityCount(int iTeam, int iChange, int iSeeInvisible, bool bUpdatePlotGroups);
    bool hzSetExtraSight(int iTeam, bool bOn);
    bool hzHasExtraSight(int iTeam) const;'''),
        dict(file='CyPlot.cpp', what='definitions', mode='after',
             anchor=['void CyPlot::changeInvisibleVisibilityCount(int iTeam, int iInvisible, int iChange)', '{',
                     'if (m_pPlot) m_pPlot->changeInvisibleVisibilityCount((TeamTypes) iTeam, (InvisibleTypes) iInvisible, iChange);', '}'],
             text='''
// ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2): A = the raw count (wiped at turn end / load / recalculation),
// B = the persistent extra sight. Out-of-range arguments do nothing.
void CyPlot::changeVisibilityCount(int iTeam, int iChange, int iSeeInvisible, bool bUpdatePlotGroups)
{
    if (m_pPlot && iTeam >= 0 && iTeam < MAX_TEAMS && iSeeInvisible >= -1 && iSeeInvisible < GC.getNumInvisibleInfos())
    {
        m_pPlot->changeVisibilityCount((TeamTypes) iTeam, iChange, (InvisibleTypes) iSeeInvisible, bUpdatePlotGroups);
    }
}

bool CyPlot::hzSetExtraSight(int iTeam, bool bOn)
{
    return m_pPlot ? m_pPlot->hzSetExtraSight((TeamTypes) iTeam, bOn) : false;
}

bool CyPlot::hzHasExtraSight(int iTeam) const
{
    return m_pPlot ? m_pPlot->hzHasExtraSight((TeamTypes) iTeam) : false;
}'''),
        dict(file='CvPythonPlotLoader.cpp', what='python defs', mode='after',
             anchor=['.def("changeInvisibleVisibilityCount", &CyPlot::changeInvisibleVisibilityCount, "int (int iTeam, int iInvisible, int iChange)")'],
             text='''        // ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2)
        .def("changeVisibilityCount", &CyPlot::changeVisibilityCount, "None (int iTeam, int iChange, int iSeeInvisible, bool bUpdatePlotGroups) - raw count; the engine rebuilds counts at turn end / load / recalculation")
        .def("hzSetExtraSight", &CyPlot::hzSetExtraSight, "bool (int iTeam, bool bOn) - persistent extra sight for the team on this plot (not saved); True if changed")
        .def("hzHasExtraSight", &CyPlot::hzHasExtraSight, "bool (int iTeam)")'''),
        dict(file='CyMap.h', what='declarations', mode='after',
             anchor=['void setClimateZone(const int y, const ClimateZoneTypes eClimate);'],
             text='''    // ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2)
    int hzClearExtraSight();
    int hzNumExtraSight();'''),
        dict(file='CyMap.cpp', what='definitions', mode='before',
             anchor=['int CyMap::getGridWidth()'],
             text='''// ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2): the persistent extra sight of the Earth map
#include "CvPlot.h"
int CyMap::hzClearExtraSight()
{
    return CvPlot::hzClearExtraSight();
}

int CyMap::hzNumExtraSight()
{
    return CvPlot::hzNumExtraSight();
}
'''),
        dict(file='CyMapInterface.cpp', what='python defs', mode='after',
             anchor=['.def("getGridHeight", &CyMap::getGridHeight, "int () - the height of the map, in plots")'],
             text='''        // ''' + MV + ''' (round 16 Sun Room, INTERFACE_GROW 2)
        .def("hzClearExtraSight", &CyMap::hzClearExtraSight, "int () - removes every persistent extra-sight flag; returns how many")
        .def("hzNumExtraSight", &CyMap::hzNumExtraSight, "int () - the number of persistent extra-sight flags (plot, team)")'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches19sunroom.py'))
