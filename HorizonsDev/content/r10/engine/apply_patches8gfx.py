# -*- coding: ascii -*-
"""Round 10 "Strata", step E3: the DRAWING part of rebuilt8 (2026-11-16, agent r10-eng-probe).

Apply on top of rebuilt7g + apply_patches8core1.py + apply_patches8core2.py.  It REPLACES apply_patches8probe.py in
the final DLL (never apply both: they insert the same members).  It needs core1 (MAX_COMPLEMENTARY_IMPROVEMENTS,
m_aeCompImprovement, m_aeRevealedCompImprovement, getRevealedImprovementInLayer) and fails loudly without it.

    python apply_patches8gfx.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8gfx.py --check --src=<copy>\\Sources    report only
    python apply_patches8gfx.py                                  apply to engine\\c2c\\Sources (coordinator only)

What it adds (details: HorizonsDev\\content\\r10\\ENGINE_GFX_BUILD.md):
  G-A  CvPlot.h: proxy members APPENDED at the end of class CvPlot (after core1's block and the fn struct).
  G-B  CvPlot.cpp: proxy plots as proven by the probe (ENGINE_PROBE_RUN.md): slot i's proxy draws what the ACTIVE team
       remembers in complementary place i (core1's per-team memory, getRevealedImprovementInLayer(team, i + 1, true):
       the true state in debug mode).  It is dirtied by core1's setRevealedImprovementInLayer (which calls
       setLayoutDirty(true) for the active team) and so by core1's mutator and setRevealed hooks; it keeps no state of
       its own.  A plot that never had a complementary improvement and whose memory array was never created (core1
       creates it lazily) has no proxy: the rebuilt7g + core1 + core2 code runs.
       Drawing joins that core2 left to this step (core2 paper D6): the host's bonus counts as improved when ANY
       remembered layer trades it; an era change of the owner redraws tiles that show only complementaries.
       Decision 13 G15: a tile with complementaries and no primary draws through its proxies only (no worked-land
       fallback art under them).
  G-C  visualHost() normalisation at the exported entry points that take a CvPlot* from the exe, a counter and a log
       line (Logs\\HorizonsVisualProxies.log, written only while logging is on: GC.getLogging()).
  G-D  CyPlot.getDebugVisualInfo(iWhat): the counters (0 proxy pointers normalised - must stay 0, 1 proxies alive,
       2 builders alive, 3 created, 4 destroyed).  No setter: the probe's debug layers, point offset (P8 failed) and
       dummy feature (check g, not needed) are gone.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 "Strata" (rebuilt8, drawing E3)'

# ---------------------------------------------------------------------------------------------------------------
# G-A  CvPlot.h
# ---------------------------------------------------------------------------------------------------------------
H_END_BEFORE = '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};
};
'''
H_END_AFTER = '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};

	// ''' + TAG + ''': visual proxy plots (drawing only, no game rules).
	// Appended at the END of the class: no existing member moves.  A proxy is a CvPlot owned by its host plot, never
	// part of CvMap, never saved; the exe reaches it only through the plot builder the host gave it.
	// Host: m_pVisualHost == NULL.  Proxy: m_pVisualHost == its host, m_iVisualSlot = the complementary place it draws.
public:
	bool isVisualProxy() const { return m_pVisualHost != NULL; }
	CvPlot* visualHost() { return m_pVisualHost != NULL ? m_pVisualHost : this; }
	const CvPlot* visualHost() const { return m_pVisualHost != NULL ? m_pVisualHost : this; }
	// Normalisation at the exported entry points: a proxy pointer from the exe becomes its host (counted, logged).
	static CvPlot* toVisualHost(CvPlot* pPlot, const char* szWhere)
	{
		return (pPlot != NULL && pPlot->m_pVisualHost != NULL) ? normaliseVisualProxy(pPlot, szWhere) : pPlot;
	}
	static const CvPlot* toVisualHost(const CvPlot* pPlot, const char* szWhere)
	{
		return (pPlot != NULL && pPlot->m_pVisualHost != NULL) ? normaliseVisualProxy(pPlot, szWhere) : pPlot;
	}
	static int getDebugVisualInfo(int iWhat);

protected:
	static CvPlot* normaliseVisualProxy(const CvPlot* pProxy, const char* szWhere);
	bool hasVisualLayerState() const;
	bool hasShownVisualLayer() const;
	ImprovementTypes getShownVisualLayer(int iSlot) const;
	void updateVisualProxies();
	void hideVisualProxies();
	void syncVisualProxyMirrors();
	void copyVisualHostState();
	void destroyVisualBuilder();

	CvPlot* m_pVisualHost;
	CvPlot* m_apVisualProxy[MAX_COMPLEMENTARY_IMPROVEMENTS];
	short m_iVisualSlot;	// proxy: its complementary place (layer m_iVisualSlot + 1)
};
'''

# ---------------------------------------------------------------------------------------------------------------
# G-B  CvPlot.cpp
# ---------------------------------------------------------------------------------------------------------------
NEW_FUNCS = r'''

// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': visual proxy plots.  HorizonsDev\content\r10\ENGINE_GFX_BUILD.md
// (the counters are at the top of this file, beside the other file statics)
// ---------------------------------------------------------------------------------------------------------------
CvPlot* CvPlot::normaliseVisualProxy(const CvPlot* pProxy, const char* szWhere)
{
	CvPlot* pHost = pProxy->m_pVisualHost;
	++g_iHzVisualProxyHits;
	if (GC.getLogging())
	{
		logging::logMsg(HZ_VISUAL_LOG, "PROXY POINTER at %s: proxy %p slot %d -> host %p (%d,%d), hits %d", szWhere, (const void*)pProxy, (int)pProxy->m_iVisualSlot, (const void*)pHost, (int)pHost->getX(), (int)pHost->getY(), g_iHzVisualProxyHits);
	}
	FAssertMsg(false, "visual proxy pointer reached game code");
	return pHost;
}

int CvPlot::getDebugVisualInfo(int iWhat)
{
	switch (iWhat)
	{
	case 0: return g_iHzVisualProxyHits;
	case 1: return g_iHzVisualProxiesAlive;
	case 2: return g_iHzVisualBuildersAlive;
	case 3: return g_iHzVisualBuildersCreated;
	case 4: return g_iHzVisualBuildersDestroyed;
	default: return -1;
	}
}

// Anything to draw or to drop?  False on every plot that never had a complementary improvement and whose team memory
// of the complementary places was never created (core1 creates it only for a non-empty value).
bool CvPlot::hasVisualLayerState() const
{
	return m_aeRevealedCompImprovement != NULL || m_aeCompImprovement[0] != NO_IMPROVEMENT
		|| m_apVisualProxy[0] != NULL || m_apVisualProxy[1] != NULL;
}

// What the active team remembers in complementary place iSlot (the truth in debug mode, as for the primary).
ImprovementTypes CvPlot::getShownVisualLayer(int iSlot) const
{
	const TeamTypes eActiveTeam = GC.getGame().getActiveTeam();
	if (eActiveTeam == NO_TEAM)
	{
		return NO_IMPROVEMENT;
	}
	return getRevealedImprovementInLayer(eActiveTeam, iSlot + 1, true);
}

bool CvPlot::hasShownVisualLayer() const
{
	if (!hasVisualLayerState())
	{
		return false;
	}
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		if (getShownVisualLayer(iSlot) != NO_IMPROVEMENT)
		{
			return true;
		}
	}
	return false;
}

// Host: create, dirty or drop the proxies' builders.  Called from the host's setLayoutDirty(true) before the host's
// own builder logic, so a tile that shows only complementaries (no primary, no bonus, no builder) still draws them.
void CvPlot::updateVisualProxies()
{
	const bool bGraphics = isGraphicsVisible(ECvPlotGraphics::FEATURE);

	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		const ImprovementTypes eShow = bGraphics ? getShownVisualLayer(iSlot) : NO_IMPROVEMENT;
		CvPlot* pProxy = m_apVisualProxy[iSlot];

		if (eShow == NO_IMPROVEMENT)
		{
			if (pProxy != NULL && pProxy->m_pPlotBuilder != NULL)
			{
				pProxy->destroyVisualBuilder();
			}
			continue;
		}
		if (pProxy == NULL)
		{
			pProxy = new CvPlot();
			pProxy->m_pVisualHost = this;
			pProxy->m_iVisualSlot = (short)iSlot;
			m_apVisualProxy[iSlot] = pProxy;
			++g_iHzVisualProxiesAlive;
			if (GC.getLogging())
			{
				logging::logMsg(HZ_VISUAL_LOG, "proxy allocated: host %p (%d,%d) slot %d proxy %p (alive %d)", (const void*)this, (int)getX(), (int)getY(), iSlot, (const void*)pProxy, g_iHzVisualProxiesAlive);
			}
		}
		pProxy->copyVisualHostState();
		pProxy->m_eImprovementType = (short)eShow;
		// Same order as the host (setLayoutDirty, then updatePlotBuilder): dirty first, then create + init.
		pProxy->m_bPlotLayoutDirty = true;
		if (pProxy->m_pPlotBuilder == NULL)
		{
			pProxy->m_pPlotBuilder = gDLL->getPlotBuilderIFace()->create();
			gDLL->getPlotBuilderIFace()->init(pProxy->m_pPlotBuilder, pProxy);
			++g_iHzVisualBuildersAlive;
			++g_iHzVisualBuildersCreated;
			if (GC.getLogging())
			{
				logging::logMsg(HZ_VISUAL_LOG, "builder created: host %p (%d,%d) slot %d proxy %p shows %s (alive %d, created %d)", (const void*)this, (int)getX(), (int)getY(), iSlot, (const void*)pProxy, GC.getImprovementInfo(eShow).getType(), g_iHzVisualBuildersAlive, g_iHzVisualBuildersCreated);
			}
		}
	}
}

// Proxy: drop its builder; the proxy object itself stays in its host's pool (ENGINE_MAP_GFX E2).
void CvPlot::destroyVisualBuilder()
{
	if (m_pPlotBuilder != NULL)
	{
		gDLL->getPlotBuilderIFace()->destroy(m_pPlotBuilder);
		m_pPlotBuilder = NULL;
		--g_iHzVisualBuildersAlive;
		++g_iHzVisualBuildersDestroyed;
		if (GC.getLogging())
		{
			logging::logMsg(HZ_VISUAL_LOG, "builder destroyed: proxy %p slot %d (alive %d, destroyed %d)", (const void*)this, (int)m_iVisualSlot, g_iHzVisualBuildersAlive, g_iHzVisualBuildersDestroyed);
		}
	}
	m_bPlotLayoutDirty = false;
}

// Host: hideGraphics(FEATURE) - drop the proxies' builders with the host's own.
void CvPlot::hideVisualProxies()
{
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		if (m_apVisualProxy[iSlot] != NULL)
		{
			m_apVisualProxy[iSlot]->destroyVisualBuilder();
		}
	}
}

// Host: refresh the mirrored fields of the proxies that are drawn (visibility changed).
void CvPlot::syncVisualProxyMirrors()
{
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		if (m_apVisualProxy[iSlot] != NULL && m_apVisualProxy[iSlot]->m_pPlotBuilder != NULL)
		{
			m_apVisualProxy[iSlot]->copyVisualHostState();
		}
	}
}

// Proxy: mirror what the exported getters read, so that none of those (hot) getters needs a proxy branch.
// Arrays are filled through the host's getters, never copied by size (a loaded plot's arrays have the saved size).
void CvPlot::copyVisualHostState()
{
	const CvPlot* pHost = m_pVisualHost;
	if (pHost == NULL)
	{
		return;
	}
	m_iX = pHost->m_iX;
	m_iY = pHost->m_iY;
	m_iArea = pHost->m_iArea;
	m_pPlotArea = NULL;
	m_iFeatureVariety = pHost->m_iFeatureVariety;
	m_iRiverID = pHost->m_iRiverID;
	m_bHills = pHost->m_bHills;
	m_bNOfRiver = pHost->m_bNOfRiver;
	m_bWOfRiver = pHost->m_bWOfRiver;
	m_bIrrigated = pHost->m_bIrrigated;
	m_eOwner = pHost->m_eOwner;
	m_ePlotType = pHost->m_ePlotType;
	m_eTerrainType = pHost->m_eTerrainType;
	m_eFeatureType = pHost->m_eFeatureType;
	m_eRouteType = pHost->m_eRouteType;
	m_eRiverNSDirection = pHost->m_eRiverNSDirection;
	m_eRiverWEDirection = pHost->m_eRiverWEDirection;

	if (m_abRevealed == NULL)
	{
		m_abRevealed = new bool[MAX_TEAMS];
	}
	if (m_aiRevealedOwner == NULL)
	{
		m_aiRevealedOwner = new char[MAX_TEAMS];
	}
	if (m_aeRevealedRouteType == NULL)
	{
		m_aeRevealedRouteType = new short[MAX_TEAMS];
	}
	if (m_aiVisibilityCount == NULL)
	{
		m_aiVisibilityCount = new short[MAX_TEAMS];
	}
	for (int iI = 0; iI < MAX_TEAMS; ++iI)
	{
		m_abRevealed[iI] = pHost->isRevealed((TeamTypes)iI, false);
		m_aiRevealedOwner[iI] = (char)pHost->getRevealedOwner((TeamTypes)iI, false);
		m_aeRevealedRouteType[iI] = (short)pHost->getRevealedRouteType((TeamTypes)iI, false);
		m_aiVisibilityCount[iI] = pHost->isVisible((TeamTypes)iI, false) ? 1 : 0;
	}
	if (m_abRiverCrossing == NULL)
	{
		m_abRiverCrossing = new bool[NUM_DIRECTION_TYPES];
	}
	for (int iI = 0; iI < NUM_DIRECTION_TYPES; ++iI)
	{
		m_abRiverCrossing[iI] = pHost->isRiverCrossing((DirectionTypes)iI);
	}
}
'''

CVPLOT = [
    ('G-B0 file statics: proxy counters and the log name', 'CvPlot.cpp',
     '''static DefenderScoreCache* g_bestDefenderCache = NULL;
''', '''static DefenderScoreCache* g_bestDefenderCache = NULL;

// ''' + TAG + ''': counters of the visual proxy plots (CyPlot.getDebugVisualInfo) and their log
namespace
{
	int g_iHzVisualProxyHits = 0;			// proxy pointers that arrived at an exported entry point (must stay 0)
	int g_iHzVisualProxiesAlive = 0;		// proxy CvPlot objects alive
	int g_iHzVisualBuildersAlive = 0;		// proxy plot builders alive
	int g_iHzVisualBuildersCreated = 0;
	int g_iHzVisualBuildersDestroyed = 0;
	const char* const HZ_VISUAL_LOG = "HorizonsVisualProxies.log";
}
'''),
    ('G-B1 constructor: proxy members initialised before reset() runs', 'CvPlot.cpp',
     '''	m_pFeatureSymbol = NULL;
	m_pPlotBuilder = NULL;
	m_pRouteSymbol = NULL;
''', '''	m_pFeatureSymbol = NULL;
	m_pPlotBuilder = NULL;
	m_pRouteSymbol = NULL;
	// ''' + TAG + ''': before reset(), whose uninit() -> hideGraphics() reads them
	m_pVisualHost = NULL;
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		m_apVisualProxy[iSlot] = NULL;
	}
	m_iVisualSlot = 0;
'''),
    ('G-B2 destructor: the host frees its pooled proxies with itself (CvMap::uninit deletes the plot array)', 'CvPlot.cpp',
     '''	pageGraphicsOut();

	uninit();

	SAFE_DELETE_ARRAY(m_baseYields);
''', '''	pageGraphicsOut();

	uninit();

	// ''' + TAG + ''': uninit() -> hideGraphics(ALL) destroyed the proxies' builders above; only now the objects go.
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
	{
		if (m_apVisualProxy[iSlot] != NULL)
		{
			delete m_apVisualProxy[iSlot];
			m_apVisualProxy[iSlot] = NULL;
			--g_iHzVisualProxiesAlive;
		}
	}

	SAFE_DELETE_ARRAY(m_baseYields);
'''),
    ('G-B3 hideGraphics: proxy branch', 'CvPlot.cpp',
     '''void CvPlot::hideGraphics(ECvPlotGraphics::type toHide /*= ECvPlotGraphics::ALL*/)
{
	m_visibleGraphics = m_visibleGraphics & ~toHide;
''', '''void CvPlot::hideGraphics(ECvPlotGraphics::type toHide /*= ECvPlotGraphics::ALL*/)
{
	if (m_pVisualHost != NULL) // ''' + TAG + ''': a proxy owns nothing but its builder
	{
		m_visibleGraphics = ECvPlotGraphics::NONE;
		if (toHide & ECvPlotGraphics::FEATURE)
		{
			destroyVisualBuilder();
		}
		return;
	}
	m_visibleGraphics = m_visibleGraphics & ~toHide;
'''),
    ('G-B4 hideGraphics(FEATURE) of a host drops its proxies\' builders with its own', 'CvPlot.cpp',
     '''		if (m_pPlotBuilder)
		{
			gDLL->getPlotBuilderIFace()->destroy(m_pPlotBuilder);
			m_pPlotBuilder = NULL;
		}
	}
''', '''		if (m_pPlotBuilder)
		{
			gDLL->getPlotBuilderIFace()->destroy(m_pPlotBuilder);
			m_pPlotBuilder = NULL;
		}
		if (m_apVisualProxy[0] != NULL || m_apVisualProxy[1] != NULL) // ''' + TAG + '''
		{
			hideVisualProxies();
		}
	}
'''),
    ('G-B5 updateFog: refresh the proxies\' mirrored visibility', 'CvPlot.cpp',
     '''void CvPlot::updateFog()
{
	PROFILE_FUNC();

	if (!shouldHaveGraphics())
	{
		return;
	}
''', '''void CvPlot::updateFog()
{
	PROFILE_FUNC();

	if (!shouldHaveGraphics())
	{
		return;
	}
	if (m_apVisualProxy[0] != NULL || m_apVisualProxy[1] != NULL) // ''' + TAG + '''
	{
		syncVisualProxyMirrors();
	}
'''),
    ('G-B6 setLayoutDirty: proxy keeps its own flag; host drives its proxies first', 'CvPlot.cpp',
     '''void CvPlot::setLayoutDirty(bool bDirty)
{
	if (!GC.IsGraphicsInitialized() || !isInViewport())
	{
		return;
	}
''', '''void CvPlot::setLayoutDirty(bool bDirty)
{
	// ''' + TAG + ''': a proxy only keeps its own flag (the exe clears it after rebuilding the proxy's builder);
	// it never creates a builder itself - its host does (updateVisualProxies).
	if (m_pVisualHost != NULL)
	{
		m_bPlotLayoutDirty = bDirty;
		return;
	}

	if (!GC.IsGraphicsInitialized() || !isInViewport())
	{
		return;
	}

	// ''' + TAG + ''': before the host's own builder logic, which returns early without a primary or a bonus.
	if (bDirty && hasVisualLayerState())
	{
		updateVisualProxies();
	}
'''),
    ('G-B7 layout state of a proxy = its host\'s worked state', 'CvPlot.cpp',
     '''	bSame &= m_bLayoutStateWorked == isBeingWorked();
''', '''	bSame &= m_bLayoutStateWorked == visualHost()->isBeingWorked(); // ''' + TAG + ''': visualHost() == this for a map plot
'''),
    ('G-B8 layout state of a proxy = its host\'s worked state (setter)', 'CvPlot.cpp',
     '''void CvPlot::setLayoutStateToCurrent()
{
	m_bLayoutStateWorked = isBeingWorked();
}
''', '''void CvPlot::setLayoutStateToCurrent()
{
	m_bLayoutStateWorked = visualHost()->isBeingWorked(); // ''' + TAG + ''': visualHost() == this for a map plot
}
'''),
    ('G-B9 getVisibleImprovementState: a proxy draws its own Type with the host\'s worked state', 'CvPlot.cpp',
     '''void CvPlot::getVisibleImprovementState(ImprovementTypes& eType, bool& bWorked) const
{
	eType = NO_IMPROVEMENT;
	bWorked = false;
''', '''void CvPlot::getVisibleImprovementState(ImprovementTypes& eType, bool& bWorked) const
{
	eType = NO_IMPROVEMENT;
	bWorked = false;

	if (m_pVisualHost != NULL) // ''' + TAG + '''
	{
		if (GC.getGame().getActiveTeam() != NO_TEAM)
		{
			eType = (ImprovementTypes)m_eImprovementType;
			bWorked = m_pVisualHost->isActiveVisible(false) && m_pVisualHost->isBeingWorked();
		}
		return;
	}
'''),
    ('G-B10 getVisibleImprovementState: G15, no worked-land art under a tile that shows complementaries', 'CvPlot.cpp',
     '''	if (eType == NO_IMPROVEMENT && isActiveVisible(true) && isBeingWorked() && !isCity())
''', '''	if (eType == NO_IMPROVEMENT && isActiveVisible(true) && isBeingWorked() && !isCity() && !hasShownVisualLayer()) // ''' + TAG + ''': last term
'''),
    ('G-B11 getVisibleBonusState: a proxy draws no bonus (the host does)', 'CvPlot.cpp',
     '''void CvPlot::getVisibleBonusState(BonusTypes& eType, bool& bImproved, bool& bWorked) const
{
	eType = NO_BONUS;
	bImproved = false;
	bWorked = false;
''', '''void CvPlot::getVisibleBonusState(BonusTypes& eType, bool& bImproved, bool& bWorked) const
{
	eType = NO_BONUS;
	bImproved = false;
	bWorked = false;

	if (m_pVisualHost != NULL) // ''' + TAG + '''
	{
		return;
	}
'''),
    ('G-B12 getVisibleBonusState: the host\'s bonus is improved when any remembered layer trades it', 'CvPlot.cpp',
     '''		if (eRevealedImprovement != NO_IMPROVEMENT && GC.getImprovementInfo(eRevealedImprovement).isImprovementBonusTrade(eType))
		{
			bImproved = true;
			bWorked = isBeingWorked();
		}
''', '''		if (eRevealedImprovement != NO_IMPROVEMENT && GC.getImprovementInfo(eRevealedImprovement).isImprovementBonusTrade(eType))
		{
			bImproved = true;
			bWorked = isBeingWorked();
		}
		else if (hasVisualLayerState()) // ''' + TAG + ''': a complementary that trades the bonus (core2 D6)
		{
			for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; ++iSlot)
			{
				const ImprovementTypes eLayer = getShownVisualLayer(iSlot);
				if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).isImprovementBonusTrade(eType))
				{
					bImproved = true;
					bWorked = isBeingWorked();
					break;
				}
			}
		}
'''),
    ('G-C1 shouldDisplayBridge: answered by the host; the other plot normalised', 'CvPlot.cpp',
     '''bool CvPlot::shouldDisplayBridge(CvPlot* pToPlot, PlayerTypes ePlayer) const
{
''', '''bool CvPlot::shouldDisplayBridge(CvPlot* pToPlot, PlayerTypes ePlayer) const
{
	pToPlot = toVisualHost(pToPlot, "CvPlot::shouldDisplayBridge"); // ''' + TAG + '''
	if (m_pVisualHost != NULL)
	{
		return m_pVisualHost->shouldDisplayBridge(pToPlot, ePlayer);
	}
'''),
    ('G-B13 the new CvPlot functions', 'CvPlot.cpp',
     '''bool CvPlot::isNull() const
{
	return m_bNull;
}
''', '''bool CvPlot::isNull() const
{
	return m_bNull;
}
''' + NEW_FUNCS),
    ('G-B14 era change of the owner also redraws tiles that show only complementaries', 'CvPlayer.cpp',
     '''				if (plotX->getRevealedImprovementType(GC.getGame().getActiveTeam(), true) != NO_IMPROVEMENT
				&& (plotX->getOwner() == getID()''', '''				if ((plotX->getRevealedImprovementType(GC.getGame().getActiveTeam(), true) != NO_IMPROVEMENT
					// ''' + TAG + ''': the first complementary place (places are packed)
					|| plotX->getRevealedImprovementInLayer(GC.getGame().getActiveTeam(), 1, true) != NO_IMPROVEMENT)
				&& (plotX->getOwner() == getID()'''),
]


# G-C  normalisation at the exported entry points: (exact signature line, file, list of (variable, label))
def norm(sig, cfile, pairs):
    lines = ''.join('\t%s = CvPlot::toVisualHost(%s, "%s"); // %s\n' % (v, v, lab, TAG) for v, lab in pairs)
    return ('G-C entry %s' % pairs[0][1], cfile, sig + '\n{\n', sig + '\n{\n' + lines)


ENTRIES = [
    norm('void CvEventReporter::plotPicked(CvPlot *pPlot)', 'CvEventReporter.cpp', [('pPlot', 'CvEventReporter::plotPicked')]),
    norm('void CvEventReporter::gotoPlotSet(CvPlot *pPlot, PlayerTypes ePlayer)', 'CvEventReporter.cpp', [('pPlot', 'CvEventReporter::gotoPlotSet')]),
    norm('void CvGame::selectAll(CvPlot* pPlot) const', 'CvGame.cpp', [('pPlot', 'CvGame::selectAll')]),
    norm('DirectionTypes estimateDirection(const CvPlot* pFromPlot, const CvPlot* pToPlot)', 'CvGameCoreUtils.cpp',
         [('pFromPlot', 'estimateDirection.from'), ('pToPlot', 'estimateDirection.to')]),
    norm('CvUnit* CvGame::getPlotUnit(const CvPlot* pPlot, int iIndex) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::getPlotUnit')]),
    norm('void CvGame::getPlotUnits(const CvPlot* pPlot, std::vector<CvUnit*>& plotUnits) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::getPlotUnits')]),
    norm('/*DllExport*/ bool CvGame::cyclePlotUnits(const CvPlot* pPlot, bool bForward, bool bAuto, int iCount) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::cyclePlotUnits')]),
    norm('void CvGame::selectionListMove(CvPlot* pPlot, bool bAlt, bool bShift, bool bCtrl) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::selectionListMove')]),
    norm('bool CvGame::canHandleAction(int iAction, CvPlot* pPlot, bool bTestVisible, bool bUseCache) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::canHandleAction')]),
    norm('void CvGame::startFlyoutMenu(const CvPlot* pPlot, std::vector<CvFlyoutMenuData>& aFlyoutItems) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::startFlyoutMenu')]),
    norm('ColorTypes CvGame::getPlotHighlightColor(CvPlot* pPlot) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::getPlotHighlightColor')]),
    norm('bool CvGame::canDoPing(CvPlot* pPlot, PlayerTypes ePlayer) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::canDoPing')]),
    norm('void CvGame::handleCityScreenPlotPicked(CvCity* pCity, CvPlot* pPlot, bool bAlt, bool bShift, bool bCtrl) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::handleCityScreenPlotPicked')]),
    norm('void CvGame::handleCityScreenPlotDoublePicked(CvCity* pCity, CvPlot* pPlot, bool bAlt, bool bShift, bool bCtrl) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::handleCityScreenPlotDoublePicked')]),
    norm('void CvGame::handleCityScreenPlotRightPicked(CvCity* pCity, CvPlot* pPlot, bool bAlt, bool bShift, bool bCtrl) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::handleCityScreenPlotRightPicked')]),
    norm('void CvGame::handleCityPlotRightPicked(CvCity* pCity, CvPlot* pPlot, bool bAlt, bool bShift, bool bCtrl) const', 'CvGameInterface.cpp', [('pPlot', 'CvGame::handleCityPlotRightPicked')]),
    norm('void CvGameTextMgr::getPlotHelp(CvPlot* mousePlot, CvCity* city, CvPlot* flagPlot, bool bAlt, CvWStringBuffer& strHelp)', 'CvGameTextMgr.cpp',
         [('mousePlot', 'CvGameTextMgr::getPlotHelp.mouse'), ('flagPlot', 'CvGameTextMgr::getPlotHelp.flag')]),
    norm('bool CvSelectionGroup::canDoInterfaceModeAt(InterfaceModeTypes eInterfaceMode, CvPlot* pPlot)', 'CvSelectionGroup.cpp', [('pPlot', 'CvSelectionGroup::canDoInterfaceModeAt')]),
    norm('/*DllExport*/ bool CvSelectionGroup::canMoveInto(CvPlot* pPlot, bool bAttack)', 'CvSelectionGroup.cpp', [('pPlot', 'CvSelectionGroup::canMoveInto')]),
    norm('/*DllExport*/ bool CvSelectionGroup::canMoveOrAttackInto(CvPlot* pPlot, bool bDeclareWar)', 'CvSelectionGroup.cpp', [('pPlot', 'CvSelectionGroup::canMoveOrAttackInto')]),
    norm('float CvUnit::maxCombatStrFloat(const CvPlot* pPlot, const CvUnit* pAttacker) const', 'CvUnit.cpp', [('pPlot', 'CvUnit::maxCombatStrFloat')]),
    norm('float CvUnit::currCombatStrFloat(const CvPlot* pPlot, const CvUnit* pAttacker) const', 'CvUnit.cpp', [('pPlot', 'CvUnit::currCombatStrFloat')]),
    norm('bool CvUnit::atPlot(const CvPlot* pPlot) const', 'CvUnit.cpp', [('pPlot', 'CvUnit::atPlot')]),
]

# ---------------------------------------------------------------------------------------------------------------
# G-D  CyPlot + Python
# ---------------------------------------------------------------------------------------------------------------
CYPLOT = [
    ('G-C CyPlot(CvPlot*, bool) normalises', 'CyPlot.cpp',
     '''CyPlot::CyPlot(CvPlot* pPlot, bool bInViewportSpace) : m_pPlot(pPlot), m_bIsInViewportSpace(bInViewportSpace) {}
''', '''CyPlot::CyPlot(CvPlot* pPlot, bool bInViewportSpace) : m_pPlot(CvPlot::toVisualHost(pPlot, "CyPlot")), m_bIsInViewportSpace(bInViewportSpace) {} // ''' + TAG + '''
'''),
    ('G-C CyPlot(CvPlot*) (exported) normalises', 'CyPlot.cpp',
     '''CyPlot::CyPlot(CvPlot* pPlot) : m_pPlot(pPlot), m_bIsInViewportSpace(false) {}
''', '''CyPlot::CyPlot(CvPlot* pPlot) : m_pPlot(CvPlot::toVisualHost(pPlot, "CyPlot")), m_bIsInViewportSpace(false) {} // ''' + TAG + '''
'''),
    ('G-D1 CyPlot.getDebugVisualInfo (body)', 'CyPlot.cpp',
     '''void CyPlot::setImprovementType(int /*ImprovementTypes*/ eNewValue)
{
	if (m_pPlot) m_pPlot->setImprovementType((ImprovementTypes)eNewValue);
}
''', '''void CyPlot::setImprovementType(int /*ImprovementTypes*/ eNewValue)
{
	if (m_pPlot) m_pPlot->setImprovementType((ImprovementTypes)eNewValue);
}

// ''' + TAG + ''': the visual proxy counters (bench checks)
int CyPlot::getDebugVisualInfo(int iWhat) const
{
	return CvPlot::getDebugVisualInfo(iWhat);
}
'''),
    ('G-D2 CyPlot.getDebugVisualInfo (declaration)', 'CyPlot.h',
     '''	void setImprovementType(int /*ImprovementTypes*/ eNewValue);
''', '''	void setImprovementType(int /*ImprovementTypes*/ eNewValue);
	int getDebugVisualInfo(int iWhat) const;	// ''' + TAG + '''
'''),
    ('G-D3 Python binding', 'CvPythonPlotLoader.cpp',
     '''		.def("setImprovementType", &CyPlot::setImprovementType, "void (int eNewValue)")
''', '''		.def("setImprovementType", &CyPlot::setImprovementType, "void (int eNewValue)")
		.def("getDebugVisualInfo", &CyPlot::getDebugVisualInfo, "int (int iWhat) - visual proxy counters: 0 proxy pointers normalised (must stay 0), 1 proxies alive, 2 builders alive, 3 created, 4 destroyed") // ''' + TAG + '''
'''),
]

PATCHES = [('G-A1 CvPlot members appended at the end of the class', 'CvPlot.h', H_END_BEFORE, H_END_AFTER)] \
    + CVPLOT + ENTRIES + CYPLOT

NEEDS = [('CvDefines.h', 'MAX_COMPLEMENTARY_IMPROVEMENTS'), ('CvPlot.h', 'm_aeRevealedCompImprovement'),
         ('CvPlot.cpp', 'ImprovementTypes CvPlot::getRevealedImprovementInLayer(')]
CLASH = [('CvPlot.h', 'm_aeDebugVisualLayer', 'apply_patches8probe.py is applied to this tree - start from a clean tree')]


def run(patches, src, check):
    """Same semantics as engine\\apply_patches7.run: every before-text must occur exactly once, else nothing is
    written; an after-text already present counts as applied."""
    for path, needle in NEEDS:
        if needle not in io.open(os.path.join(src, path), encoding='latin-1').read():
            raise SystemExit('core1 is not applied to this tree (%s lacks %s) - apply apply_patches8core1.py and apply_patches8core2.py first' % (path, needle))
    for path, needle, why in CLASH:
        if needle in io.open(os.path.join(src, path), encoding='latin-1').read():
            raise SystemExit(why)
    bad = 0
    texts = {}
    for name, path, before, after in patches:
        full = os.path.join(src, path)
        if path not in texts:
            raw = io.open(full, encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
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
        if check:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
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
