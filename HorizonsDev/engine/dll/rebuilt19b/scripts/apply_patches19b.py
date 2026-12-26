# -*- coding: ascii -*-
"""Engine rebuilt19b - fixes after bench P1-P3 (round 16 patch 16.1, engineer r16-eng, 2026-12-08;
DECISIONS_R16 36 items 1-4, paper R16/grow/eng/ENGINE_R19.md section "rebuilt19b").

Applied ON TOP of apply_patches19sunroom.py (G1 + V1) on a fresh copy of the rebuilt18 source:
    python apply_patches19sunroom.py --src=<copy>/Sources
    python apply_patches19b.py       --src=<copy>/Sources
No new virtual function, no new data member, no save-format change (as rebuilt19).

  L1  HorizonsGrow.log is written by the DLL itself, one fopen / fclose per line (so every line is on disk at once),
      to <Documents>\\My Games\\Beyond the Sword\\Logs\\HorizonsGrow.log (Documents from SHGetFolderPathA, looked up at run
      time - no new import), only when the game's logging is on (GC.getLogging(), LoggingEnabled = 1); appended, never
      truncated.  If that folder cannot be found: the game's own logger as before.
  G2  the grow finish establishes the derived values a normal map creation / load gives and the raw new plots lack:
      - potential-city-work flag (CvPlot::updatePotentialCityWork) on every new plot and every plot within city range
        of one (plotCity, so the map's wrap setting is honoured) - THE BLOCKER: without it canHaveBonus refuses and
        calculateYield returns 0 on the whole strip;
      - river crossings (updateRiverCrossing) on every new plot and its neighbours;
      - city radius counts of new plots inside an existing city's radius (none in the player's game);
      - minimum distance to the original starting plots (CvMap::updateMinOriginalStartDist) for every area the new
        plots joined;
      - the contract delivery plot of queued unit orders (OrderData::unit.plotIndex, a map index saved with every
        city's queue) remapped from the old width to the new one.
      One log line "GROW derived: ...".

    python apply_patches19b.py --src=<copy>/Sources [--check] [--list]
"""
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r19patch import apply_items, marker

ML = marker('L1')
MG = marker('G2')


def requires(src):
    p = os.path.join(src, 'CvMap.cpp')
    text = io.open(p, encoding='latin-1').read()
    out = []
    for m in ('Horizons r19 G1', 'Horizons r19 V1'):
        if m not in text:
            out.append('%s not in CvMap.cpp - run apply_patches19sunroom.py first' % m)
    return out


ITEMS = [
    ('L1', 'HorizonsGrow.log written and flushed line by line by the DLL', [
        dict(file='CvMap.cpp', what='hzGrowLog', mode='before',
             anchor=['// the columns to add to a 164 x 164 Earth map being read: the define\'s value when every test passes, else 0'],
             text=r'''    // ''' + ML + r''' (rebuilt19b, DECISIONS_R16 36.4): one line of HorizonsGrow.log, on disk at once (fopen / fclose per
    // line) in <Documents>\My Games\Beyond the Sword\Logs, only with the game's logging on; appended, never truncated.
    // Documents comes from SHGetFolderPathA looked up at run time (no new import). Without that folder: the game's logger.
    void hzGrowLog(const char* szFormat, ...)
    {
        if (!GC.getLogging())
        {
            return;
        }
        char szLine[2048];
        va_list args;
        va_start(args, szFormat);
        _vsnprintf(szLine, sizeof(szLine) - 1, szFormat, args);
        va_end(args);
        szLine[sizeof(szLine) - 1] = '\0';

        static int s_iPathState = 0;          // 0 = not looked up, 1 = s_szPath valid, -1 = use the game's logger
        static char s_szPath[MAX_PATH + 64];
        if (s_iPathState == 0)
        {
            s_iPathState = -1;
            typedef HRESULT (WINAPI *HzGetFolderPath)(HWND, int, HANDLE, DWORD, LPSTR);
            HMODULE hShell = LoadLibraryA("shell32.dll");
            if (hShell != NULL)
            {
                HzGetFolderPath pfn = (HzGetFolderPath)GetProcAddress(hShell, "SHGetFolderPathA");
                char szDocs[MAX_PATH];
                if (pfn != NULL && SUCCEEDED(pfn(NULL, 0x0005 /* CSIDL_PERSONAL */, NULL, 0, szDocs)))
                {
                    _snprintf(s_szPath, MAX_PATH + 40, "%s\\My Games\\Beyond the Sword\\Logs", szDocs);
                    s_szPath[MAX_PATH + 40] = '\0';
                    const DWORD dwAttr = GetFileAttributesA(s_szPath);
                    if (dwAttr != (DWORD)-1 && (dwAttr & FILE_ATTRIBUTE_DIRECTORY) != 0)
                    {
                        strcat(s_szPath, "\\HorizonsGrow.log");
                        s_iPathState = 1;
                    }
                }
                FreeLibrary(hShell);
            }
        }
        if (s_iPathState == 1)
        {
            FILE* pFile = fopen(s_szPath, "a");
            if (pFile != NULL)
            {
                fputs(szLine, pFile);
                fputs("\n", pFile);
                fclose(pFile);
                return;
            }
        }
        logging::logMsg("HorizonsGrow.log", "%s", szLine);
    }
'''),
        dict(file='CvMap.cpp', what='NOT GROWN line', mode='replace',
             anchor=['logging::logMsg("HorizonsGrow.log", "NOT GROWN (164 x 164): %s (script %s, %d custom map options, define %d)",'],
             text='''            hzGrowLog("NOT GROWN (164 x 164): %s (script %s, %d custom map options, define %d)", // ''' + ML),
        dict(file='CvMap.cpp', what='GROW read line', func='void CvMap::read(', mode='replace',
             anchor=['logging::logMsg("HorizonsGrow.log", "GROW read: game turn %d, grid %d x %d -> %d x %d, script %s, %d custom map options, %d saved plots read, %d plots created (east, x %d..%d)",'],
             text='''            hzGrowLog("GROW read: game turn %d, grid %d x %d -> %d x %d, script %s, %d custom map options, %d saved plots read, %d plots created (east, x %d..%d)", // ''' + ML),
        dict(file='CvMap.cpp', what='GROW finish line', func='void CvMap::hzGrowFinish()', mode='replace',
             anchor=['logging::logMsg("HorizonsGrow.log", "GROW finish: %d new land plots (map land plots now %d), %d new plots without an area, areas used:%s",'],
             text='''    hzGrowLog("GROW finish: %d new land plots (map land plots now %d), %d new plots without an area, areas used:%s", // ''' + ML),
        dict(file='CvMap.cpp', what='stdarg', mode='after',
             anchor=['#include <set>'],
             text='''#include <stdarg.h> // ''' + ML + ''' (hzGrowLog)'''),
    ]),
    ('G2', 'the grow finish establishes the derived values of the new plots (potential city work, ...)', [
        dict(file='CvMap.cpp', what='hzGrowDerive', mode='before',
             anchor=['// Horizons r19 G1: after the whole save is read (CvGame::onFinalInitialized, load only): areas and counters of the'],
             text=r'''// ''' + MG + r''' (rebuilt19b, DECISIONS_R16 36.1-2, HorizonsDev\content\r16\grow\eng\ENGINE_R19.md "rebuilt19b"): the
// derived values a normal map creation (CvMapGenerator::setPlotTypes -> CvPlot::setPlotType from PLOT_OCEAN) or a normal
// load gives and the raw plots of a grown map lack. Called once by hzGrowFinish, after the new plots have their area.
namespace
{
    void hzGrowDerive(CvMap& kMap, const int iOldWidth, const std::set<int>& areasUsed)
    {
        const int iW = kMap.getGridWidth();
        const int iH = kMap.getGridHeight();

        // 1 = within city range of a new plot (plotCity: the wrap setting is honoured), 2 = a new plot or a neighbour of one
        std::vector<char> mark(kMap.numPlots(), 0);
        for (int iY = 0; iY < iH; iY++)
        {
            for (int iX = iOldWidth; iX < iW; iX++)
            {
                for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
                {
                    const CvPlot* pLoop = plotCity(iX, iY, iI);
                    if (pLoop != NULL)
                    {
                        const int iIndex = kMap.plotNum(pLoop->getX(), pLoop->getY());
                        if (mark[iIndex] == 0)
                        {
                            mark[iIndex] = 1;
                        }
                    }
                }
                for (int iD = 0; iD < NUM_DIRECTION_TYPES; iD++)
                {
                    const CvPlot* pAdj = plotDirection(iX, iY, (DirectionTypes)iD);
                    if (pAdj != NULL)
                    {
                        mark[kMap.plotNum(pAdj->getX(), pAdj->getY())] = 2;
                    }
                }
                mark[kMap.plotNum(iX, iY)] = 2;
            }
        }

        int iNewWork = 0;
        int iOldWorkChanged = 0;
        int iMarked = 0;
        int iCrossBefore = 0;
        int iCrossAfter = 0;
        int iRadius = 0;
        for (int iIndex = 0; iIndex < kMap.numPlots(); iIndex++)
        {
            if (mark[iIndex] == 0)
            {
                continue;
            }
            iMarked++;
            CvPlot* pPlot = kMap.plotByIndex(iIndex);
            const bool bNew = pPlot->getX() >= iOldWidth;

            // the potential-city-work flag (setPlotType keeps it for every land / water change; the raw plots never had one)
            const bool bWorkBefore = pPlot->isPotentialCityWork();
            pPlot->updatePotentialCityWork();     // calls updateYield when the flag changes
            if (pPlot->isPotentialCityWork() != bWorkBefore)
            {
                if (bNew)
                {
                    iNewWork++;
                }
                else
                {
                    iOldWorkChanged++;
                }
            }

            // river crossings toward the new neighbours
            if (mark[iIndex] == 2)
            {
                iCrossBefore += pPlot->getRiverCrossingCount();
                pPlot->updateRiverCrossing();
                iCrossAfter += pPlot->getRiverCrossingCount();
            }

            // the radius of an existing city that reaches into the new columns (the city plot pattern is symmetric)
            if (bNew)
            {
                for (int iI = 0; iI < NUM_CITY_PLOTS; iI++)
                {
                    const CvPlot* pLoop = plotCity(pPlot->getX(), pPlot->getY(), iI);
                    if (pLoop != NULL && pLoop->isCity() && pLoop->getPlotCity() != NULL)
                    {
                        pPlot->changeCityRadiusCount(1);
                        pPlot->changePlayerCityRadiusCount(pLoop->getPlotCity()->getOwner(), 1);
                        iRadius++;
                    }
                }
            }
        }

        // distances to the original starting plots in every area the new plots joined (AI site values read them)
        int iAreas = 0;
        for (std::set<int>::const_iterator it = areasUsed.begin(); it != areasUsed.end(); ++it)
        {
            const CvArea* pArea = kMap.getArea(*it);
            if (pArea != NULL)
            {
                kMap.updateMinOriginalStartDist(pArea);
                iAreas++;
            }
        }

        // the contract delivery plot of queued unit orders is a map index of the old width
        int iOrders = 0;
        int iOrdersCleared = 0;
        for (int iP = 0; iP < MAX_PLAYERS; iP++)
        {
            foreach_(CvCity* pCity, GET_PLAYER((PlayerTypes)iP).cities())
            {
                pCity->hzRemapOrderPlots(iOldWidth, iW, iH, iOrders, iOrdersCleared);
            }
        }

        hzGrowLog("GROW derived: %d plots checked; potential city work set on %d new plots, changed on %d old plots; river crossings %d -> %d; city radius links %d; start distances recomputed in %d area(s); contract delivery orders remapped %d, cleared %d",
            iMarked, iNewWork, iOldWorkChanged, iCrossBefore, iCrossAfter, iRadius, iAreas, iOrders, iOrdersCleared);
    }
}

'''),
        dict(file='CvMap.cpp', what='call in hzGrowFinish', func='void CvMap::hzGrowFinish()', mode='after',
             anchor=['changeLandPlots(iLand);', 'resetPathDistance();'],
             text='''    hzGrowDerive(*this, iOldWidth, areasUsed); // ''' + MG + ''' (rebuilt19b): potential city work, crossings, radius, start distances, orders'''),
        dict(file='CvCity.h', what='declaration', mode='after',
             anchor=['DllExport int getNumOrdersQueued() const { return m_orderQueue.size(); };'],
             text='''    void hzRemapOrderPlots(int iOldWidth, int iNewWidth, int iHeight, int& iRemapped, int& iCleared); // ''' + MG + ''' (round 16 Sun Room)'''),
        dict(file='CvCity.cpp', what='hzRemapOrderPlots', mode='before',
             anchor=['void CvCity::read(FDataStreamBase* pStream)'],
             text=r'''// ''' + MG + r''' (rebuilt19b, round 16 Sun Room, HorizonsDev\content\r16\grow\eng\ENGINE_R19.md): a queued unit order keeps
// its contract delivery plot as a map index (OrderData::unit.plotIndex, saved with the queue). After the map read grew
// the map from iOldWidth to iNewWidth columns, the index is converted to the same (x, y); an index outside the old
// grid is cleared to "none" (0xFFFF).
void CvCity::hzRemapOrderPlots(int iOldWidth, int iNewWidth, int iHeight, int& iRemapped, int& iCleared)
{
    for (OrderQueue::iterator it = m_orderQueue.begin(); it != m_orderQueue.end(); ++it)
    {
        if (it->eOrderType == ORDER_TRAIN && it->unit.plotIndex != 0xFFFF)
        {
            const int iOld = it->unit.plotIndex;
            if (iOldWidth > 0 && iOld < iOldWidth * iHeight)
            {
                it->unit.plotIndex = (uint16_t)((iOld / iOldWidth) * iNewWidth + iOld % iOldWidth);
                iRemapped++;
            }
            else
            {
                it->unit.plotIndex = 0xFFFF;
                iCleared++;
            }
        }
    }
}

'''),
    ]),
]

if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches19b.py', requires))
