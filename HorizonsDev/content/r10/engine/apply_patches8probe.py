# -*- coding: ascii -*-
"""Round 10 "Strata", step E0: the drawing probe rebuilt8-gfxprobe (2026-11-16, agent r10-eng-probe).

Apply AFTER the rebuilt7g state (rounds 1-7 in engine\\c2c\\Sources + apply_patches7g.py G1; apply_patches7m.py M1 is
NOT part of the probe).  Content = only the drawing part of ENGINE_MAP_GFX.md B1 + D: visual proxy plots and a
debug-only Python setter.  No game rule reads anything this patch adds; a game in which the setter is never called
runs exactly the rebuilt7g code paths (every new branch tests a member that is NULL / NO_IMPROVEMENT there).

    python apply_patches8probe.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8probe.py --check --src=<copy>\\Sources    report only
    python apply_patches8probe.py --check                          report against engine\\c2c\\Sources (read only)
    python apply_patches8probe.py                                  apply to engine\\c2c\\Sources (coordinator only)

What it adds (details and reasons: HorizonsDev\\content\\r10\\ENGINE_PROBE_BUILD.md):
  P-A  CvPlot.h: new members APPENDED at the end of class CvPlot (no existing member moves): two proxy slots per
       plot, the debug layer state, the second (debug) feature entity for check (g).
  P-B  CvPlot.cpp: proxies are plain CvPlot objects created with new by their host, never entered in CvMap, the
       paging table, plot groups, areas, Python or the save; the host keeps them for its own life (pool) and frees
       them in ~CvPlot, i.e. when CvMap::uninit deletes the plot array.  A proxy's builder is created / destroyed by
       the host (setLayoutDirty / hideGraphics), the proxy answers the exe from mirrored host fields, its own
       improvement Type, no bonus, the host's worked state, and (check P8) the host point + a per-slot offset.
  P-C  visualHost() normalisation at the exported entry points that take a CvPlot* from the exe (list of
       ENGINE_MAP_GFX B1, checked against the DllExport declarations of our headers), with a log line
       (HorizonsVisualProxies.log) and a counter whenever a proxy pointer arrives (check P7: must stay 0).
  P-D  CyPlot / Python: setDebugVisualLayer(iSlot, iImprovement), getDebugVisualLayer(iSlot),
       setDebugVisualPointOffset(iSlot, iDX, iDY), setDebugVisualFeature(iFeature), getDebugVisualInfo(iWhat).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# HZ\content\r10\engine -> HZ\engine\c2c\Sources
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 probe (rebuilt8-gfxprobe)'

# ---------------------------------------------------------------------------------------------------------------
# P-A  CvPlot.h
# ---------------------------------------------------------------------------------------------------------------
H_END_BEFORE = '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};
};
'''
H_END_AFTER = '''		DECLARE_MAP_FUNCTOR_CONST_2(CvPlot, bool, isPlotGroupConnectedBonus, PlayerTypes, BonusTypes);
	};

	// ''' + TAG + ''': visual proxy plots (drawing only, no game rules).
	// Appended at the END of the class on purpose: no existing member moves (ENGINE_MAP_GFX E8).
	// A proxy is a CvPlot owned by its host plot, never part of CvMap, never saved; the exe only reaches it through
	// the plot builder the host gave it.  Host: m_pVisualHost == NULL.  Proxy: m_pVisualHost == its host.
public:
	enum { NUM_VISUAL_LAYER_SLOTS = 2 };
	bool isVisualProxy() const { return m_pVisualHost != NULL; }
	CvPlot* visualHost() { return m_pVisualHost != NULL ? m_pVisualHost : this; }
	const CvPlot* visualHost() const { return m_pVisualHost != NULL ? m_pVisualHost : this; }
	// Normalisation at the exported entry points: a proxy pointer from the exe becomes its host (logged, counted).
	static CvPlot* toVisualHost(CvPlot* pPlot, const char* szWhere)
	{
		return (pPlot != NULL && pPlot->m_pVisualHost != NULL) ? normaliseVisualProxy(pPlot, szWhere) : pPlot;
	}
	static const CvPlot* toVisualHost(const CvPlot* pPlot, const char* szWhere)
	{
		return (pPlot != NULL && pPlot->m_pVisualHost != NULL) ? normaliseVisualProxy(pPlot, szWhere) : pPlot;
	}
	// Debug-only setters (Python): no game-rule effect.
	void setDebugVisualLayer(int iSlot, ImprovementTypes eImprovement);
	ImprovementTypes getDebugVisualLayer(int iSlot) const;
	void setDebugVisualPointOffset(int iSlot, int iDX, int iDY);
	void setDebugVisualFeature(FeatureTypes eFeature);
	static int getDebugVisualInfo(int iWhat);

protected:
	static CvPlot* normaliseVisualProxy(const CvPlot* pProxy, const char* szWhere);
	bool hasVisualLayerState() const;
	bool hasShownVisualLayer() const;
	ImprovementTypes getShownVisualLayer(int iSlot) const;
	void refreshDebugVisualSeen(bool bRevealed);
	void updateVisualProxies();
	void hideVisualProxies();
	void syncVisualProxyMirrors();
	void copyVisualHostState();
	void destroyVisualBuilder();
	void updateDebugVisualFeature();

	CvPlot* m_pVisualHost;
	CvPlot* m_apVisualProxy[NUM_VISUAL_LAYER_SLOTS];
	CvFeature* m_pDebugVisualFeature;
	short m_aeDebugVisualLayer[NUM_VISUAL_LAYER_SLOTS];	// host: the debug layer per slot (ImprovementTypes)
	short m_aeDebugVisualSeen[NUM_VISUAL_LAYER_SLOTS];	// host: what the active team last saw (fog memory)
	short m_aiDebugVisualOffset[2 * NUM_VISUAL_LAYER_SLOTS];	// host: point offset per slot, world units (P8)
	short m_eDebugVisualFeature;	// host: FeatureTypes of the second feature entity (check g)
	short m_iVisualSlot;	// proxy: its slot
};
'''

# ---------------------------------------------------------------------------------------------------------------
# P-B  CvPlot.cpp
# ---------------------------------------------------------------------------------------------------------------
NEW_FUNCS = r'''

// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': visual proxy plots.  HorizonsDev\content\r10\ENGINE_PROBE_BUILD.md
// (the counters are at the top of this file, beside the other file statics)
// ---------------------------------------------------------------------------------------------------------------
CvPlot* CvPlot::normaliseVisualProxy(const CvPlot* pProxy, const char* szWhere)
{
	CvPlot* pHost = pProxy->m_pVisualHost;
	++g_iHzVisualProxyHits;
	logging::logMsg(HZ_VISUAL_LOG, "PROXY POINTER at %s: proxy %p slot %d -> host %p (%d,%d), hits %d", szWhere, (const void*)pProxy, (int)pProxy->m_iVisualSlot, (const void*)pHost, (int)pHost->getX(), (int)pHost->getY(), g_iHzVisualProxyHits);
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
	case 5: return g_iHzVisualFeaturesCreated;
	default: return -1;
	}
}

bool CvPlot::hasVisualLayerState() const
{
	return m_apVisualProxy[0] != NULL || m_apVisualProxy[1] != NULL
		|| m_aeDebugVisualLayer[0] != NO_IMPROVEMENT || m_aeDebugVisualLayer[1] != NO_IMPROVEMENT;
}

ImprovementTypes CvPlot::getShownVisualLayer(int iSlot) const
{
	if (GC.getGame().getActiveTeam() == NO_TEAM)
	{
		return NO_IMPROVEMENT;
	}
	// Debug mode shows the true state, as getRevealedImprovementType(eTeam, true) does for the primary.
	if (GC.getGame().isDebugMode())
	{
		return (ImprovementTypes)m_aeDebugVisualLayer[iSlot];
	}
	return (ImprovementTypes)m_aeDebugVisualSeen[iSlot];
}

bool CvPlot::hasShownVisualLayer() const
{
	return getShownVisualLayer(0) != NO_IMPROVEMENT || getShownVisualLayer(1) != NO_IMPROVEMENT;
}

ImprovementTypes CvPlot::getDebugVisualLayer(int iSlot) const
{
	if (iSlot < 0 || iSlot >= NUM_VISUAL_LAYER_SLOTS)
	{
		return NO_IMPROVEMENT;
	}
	return (ImprovementTypes)visualHost()->m_aeDebugVisualLayer[iSlot];
}

void CvPlot::setDebugVisualLayer(int iSlot, ImprovementTypes eImprovement)
{
	if (m_pVisualHost != NULL || iSlot < 0 || iSlot >= NUM_VISUAL_LAYER_SLOTS)
	{
		return;
	}
	if (eImprovement < 0 || eImprovement >= GC.getNumImprovementInfos())
	{
		eImprovement = NO_IMPROVEMENT;
	}
	m_aeDebugVisualLayer[iSlot] = (short)eImprovement;

	// Fog memory: the active team sees the change only while it sees the plot (setRevealed refreshes it later).
	const TeamTypes eActiveTeam = GC.getGame().getActiveTeam();
	if (eActiveTeam != NO_TEAM && isVisible(eActiveTeam, false))
	{
		m_aeDebugVisualSeen[iSlot] = (short)eImprovement;
	}
	logging::logMsg(HZ_VISUAL_LOG, "setDebugVisualLayer host %p (%d,%d) slot %d = %s (seen %s)", (const void*)this, (int)getX(), (int)getY(), iSlot, hzImprovementName(eImprovement), hzImprovementName(m_aeDebugVisualSeen[iSlot]));
	setLayoutDirty(true);
}

void CvPlot::setDebugVisualPointOffset(int iSlot, int iDX, int iDY)
{
	if (m_pVisualHost != NULL || iSlot < 0 || iSlot >= NUM_VISUAL_LAYER_SLOTS)
	{
		return;
	}
	m_aiDebugVisualOffset[2 * iSlot] = (short)range(iDX, -1000, 1000);
	m_aiDebugVisualOffset[2 * iSlot + 1] = (short)range(iDY, -1000, 1000);
	logging::logMsg(HZ_VISUAL_LOG, "setDebugVisualPointOffset host %p (%d,%d) slot %d = (%d, %d)", (const void*)this, (int)getX(), (int)getY(), iSlot, (int)m_aiDebugVisualOffset[2 * iSlot], (int)m_aiDebugVisualOffset[2 * iSlot + 1]);
	// A new builder, so that the exe asks for the point again when it initialises it (the proxy object stays).
	if (m_apVisualProxy[iSlot] != NULL && m_apVisualProxy[iSlot]->m_pPlotBuilder != NULL)
	{
		m_apVisualProxy[iSlot]->destroyVisualBuilder();
	}
	setLayoutDirty(true);
}

void CvPlot::refreshDebugVisualSeen(bool bRevealed)
{
	bool bChanged = false;
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
	{
		const short eNew = bRevealed ? m_aeDebugVisualLayer[iSlot] : (short)NO_IMPROVEMENT;
		if (m_aeDebugVisualSeen[iSlot] != eNew)
		{
			m_aeDebugVisualSeen[iSlot] = eNew;
			bChanged = true;
		}
	}
	if (bChanged)
	{
		setLayoutDirty(true);
	}
}

// Host: create, dirty or drop the proxies' builders.  Called from the host's setLayoutDirty(true) before the host's
// own builder logic, so a plot that has only visual layers (no primary, no bonus, no builder) still draws them.
void CvPlot::updateVisualProxies()
{
	const bool bGraphics = isGraphicsVisible(ECvPlotGraphics::FEATURE);

	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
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
			logging::logMsg(HZ_VISUAL_LOG, "proxy allocated: host %p (%d,%d) slot %d proxy %p (alive %d)", (const void*)this, (int)getX(), (int)getY(), iSlot, (const void*)pProxy, g_iHzVisualProxiesAlive);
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
			logging::logMsg(HZ_VISUAL_LOG, "builder created: host %p (%d,%d) slot %d proxy %p shows %s (alive %d, created %d)", (const void*)this, (int)getX(), (int)getY(), iSlot, (const void*)pProxy, hzImprovementName(eShow), g_iHzVisualBuildersAlive, g_iHzVisualBuildersCreated);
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
		logging::logMsg(HZ_VISUAL_LOG, "builder destroyed: proxy %p slot %d (alive %d, destroyed %d)", (const void*)this, (int)m_iVisualSlot, g_iHzVisualBuildersAlive, g_iHzVisualBuildersDestroyed);
	}
	m_bPlotLayoutDirty = false;
}

// Host: hideGraphics(FEATURE) - drop the proxies' builders and the debug feature entity with the host's own.
void CvPlot::hideVisualProxies()
{
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
	{
		if (m_apVisualProxy[iSlot] != NULL)
		{
			m_apVisualProxy[iSlot]->destroyVisualBuilder();
		}
	}
	if (m_pDebugVisualFeature != NULL)
	{
		gDLL->getFeatureIFace()->destroy(m_pDebugVisualFeature);
		m_pDebugVisualFeature = NULL;
	}
}

// Host: refresh the mirrored fields of the proxies that are drawn (visibility changed).
void CvPlot::syncVisualProxyMirrors()
{
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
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

// Check (g), the fall-back probe: a second feature entity of a graphical-only dummy feature at this REAL plot.
void CvPlot::setDebugVisualFeature(FeatureTypes eFeature)
{
	if (m_pVisualHost != NULL)
	{
		return;
	}
	if (eFeature < 0 || eFeature >= GC.getNumFeatureInfos())
	{
		eFeature = NO_FEATURE;
	}
	m_eDebugVisualFeature = (short)eFeature;
	logging::logMsg(HZ_VISUAL_LOG, "setDebugVisualFeature host %p (%d,%d) = %s", (const void*)this, (int)getX(), (int)getY(), eFeature != NO_FEATURE ? GC.getFeatureInfo(eFeature).getType() : "NONE");
	updateDebugVisualFeature();
}

void CvPlot::updateDebugVisualFeature()
{
	if (m_pDebugVisualFeature != NULL)
	{
		gDLL->getFeatureIFace()->destroy(m_pDebugVisualFeature);
		m_pDebugVisualFeature = NULL;
	}
	if (m_eDebugVisualFeature == NO_FEATURE || !isGraphicsVisible(ECvPlotGraphics::FEATURE))
	{
		return;
	}
	m_pDebugVisualFeature = gDLL->getFeatureIFace()->createFeature();
	if (m_pDebugVisualFeature != NULL)
	{
		gDLL->getFeatureIFace()->init(m_pDebugVisualFeature, 0, 0, (FeatureTypes)m_eDebugVisualFeature, this);
		if (!isRevealed(GC.getGame().getActiveTeam(), true))
		{
			gDLL->getFeatureIFace()->Hide(m_pDebugVisualFeature, true);
		}
		++g_iHzVisualFeaturesCreated;
		logging::logMsg(HZ_VISUAL_LOG, "debug feature entity created: host %p (%d,%d) %s (created %d)", (const void*)this, (int)getX(), (int)getY(), GC.getFeatureInfo((FeatureTypes)m_eDebugVisualFeature).getType(), g_iHzVisualFeaturesCreated);
	}
}
'''

CVPLOT = [
    ('P-B0 file statics: proxy counters and the log name', 'CvPlot.cpp',
     '''static DefenderScoreCache* g_bestDefenderCache = NULL;
''', '''static DefenderScoreCache* g_bestDefenderCache = NULL;

// ''' + TAG + ''': counters of the visual proxy plots (CyPlot.getDebugVisualInfo) and their log
namespace
{
	int g_iHzVisualProxyHits = 0;			// proxy pointers that arrived at an exported entry point (P7: stays 0)
	int g_iHzVisualProxiesAlive = 0;		// proxy CvPlot objects alive
	int g_iHzVisualBuildersAlive = 0;		// proxy plot builders alive
	int g_iHzVisualBuildersCreated = 0;
	int g_iHzVisualBuildersDestroyed = 0;
	int g_iHzVisualFeaturesCreated = 0;		// second feature entities created (check g)
	const char* const HZ_VISUAL_LOG = "HorizonsVisualProxies.log";

	const char* hzImprovementName(int eImprovement)
	{
		return (eImprovement >= 0 && eImprovement < GC.getNumImprovementInfos()) ? GC.getImprovementInfo((ImprovementTypes)eImprovement).getType() : "NONE";
	}
}
'''),
    ('P-B1 constructor: proxy members initialised before reset() runs', 'CvPlot.cpp',
     '''	m_pFeatureSymbol = NULL;
	m_pPlotBuilder = NULL;
	m_pRouteSymbol = NULL;
''', '''	m_pFeatureSymbol = NULL;
	m_pPlotBuilder = NULL;
	m_pRouteSymbol = NULL;
	// ''' + TAG + ''': before reset(), whose uninit() -> hideGraphics() reads them
	m_pVisualHost = NULL;
	m_apVisualProxy[0] = NULL;
	m_apVisualProxy[1] = NULL;
	m_pDebugVisualFeature = NULL;
	m_iVisualSlot = 0;
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
	{
		m_aeDebugVisualLayer[iSlot] = NO_IMPROVEMENT;
		m_aeDebugVisualSeen[iSlot] = NO_IMPROVEMENT;
		m_aiDebugVisualOffset[2 * iSlot] = 0;
		m_aiDebugVisualOffset[2 * iSlot + 1] = 0;
	}
	m_eDebugVisualFeature = NO_FEATURE;
'''),
    ('P-B2 destructor: the host frees its pooled proxies with itself (CvMap::uninit deletes the plot array)', 'CvPlot.cpp',
     '''	pageGraphicsOut();

	uninit();

	SAFE_DELETE_ARRAY(m_baseYields);
''', '''	pageGraphicsOut();

	uninit();

	// ''' + TAG + ''': uninit() -> hideGraphics(ALL) destroyed the proxies' builders above; only now the objects go.
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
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
    ('P-B3 reset(): the debug layer state is cleared with the plot (the pooled proxy objects stay)', 'CvPlot.cpp',
     '''	m_bPlotLayoutDirty = false;
	m_bLayoutStateWorked = false;

	m_movementCharacteristicsHash = 0;
''', '''	m_bPlotLayoutDirty = false;
	m_bLayoutStateWorked = false;

	// ''' + TAG + ''': not saved; uninit() above already dropped the proxies' builders
	for (int iSlot = 0; iSlot < NUM_VISUAL_LAYER_SLOTS; ++iSlot)
	{
		m_aeDebugVisualLayer[iSlot] = NO_IMPROVEMENT;
		m_aeDebugVisualSeen[iSlot] = NO_IMPROVEMENT;
		m_aiDebugVisualOffset[2 * iSlot] = 0;
		m_aiDebugVisualOffset[2 * iSlot + 1] = 0;
	}
	m_eDebugVisualFeature = NO_FEATURE;

	m_movementCharacteristicsHash = 0;
'''),
    ('P-B4 updateGraphics(FEATURE): re-create the debug feature entity when the host pages in', 'CvPlot.cpp',
     '''	if (toShow & ECvPlotGraphics::FEATURE)
	{
		updateFeatureSymbol();
	}
''', '''	if (toShow & ECvPlotGraphics::FEATURE)
	{
		updateFeatureSymbol();
		if (m_eDebugVisualFeature != NO_FEATURE) // ''' + TAG + '''
		{
			updateDebugVisualFeature();
		}
	}
'''),
    ('P-B5 hideGraphics: proxy branch; host drops its proxies\' builders with its own builder', 'CvPlot.cpp',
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
    ('P-B6 hideGraphics(FEATURE) of a host', 'CvPlot.cpp',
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
		if (hasVisualLayerState() || m_pDebugVisualFeature != NULL) // ''' + TAG + '''
		{
			hideVisualProxies();
		}
	}
'''),
    ('P-B7 getPointX: host point + slot offset for a proxy (check P8)', 'CvPlot.cpp',
     '''	return pCurrentViewport->plotXToPointX(pCurrentViewport->getViewportXFromMapX(getX()));
}
''', '''	const float fX = pCurrentViewport->plotXToPointX(pCurrentViewport->getViewportXFromMapX(getX()));
	// ''' + TAG + ''': a proxy may be offset from its host (check P8)
	return m_pVisualHost != NULL ? fX + m_pVisualHost->m_aiDebugVisualOffset[2 * m_iVisualSlot] : fX;
}
'''),
    ('P-B8 getPointY: host point + slot offset for a proxy (check P8)', 'CvPlot.cpp',
     '''	return pCurrentViewport->plotYToPointY(pCurrentViewport->getViewportYFromMapY(getY()));
}
''', '''	const float fY = pCurrentViewport->plotYToPointY(pCurrentViewport->getViewportYFromMapY(getY()));
	// ''' + TAG + ''': a proxy may be offset from its host (check P8)
	return m_pVisualHost != NULL ? fY + m_pVisualHost->m_aiDebugVisualOffset[2 * m_iVisualSlot + 1] : fY;
}
'''),
    ('P-B9 getPoint: host point + slot offset for a proxy, height at the offset point (check P8)', 'CvPlot.cpp',
     '''		pt3Point.y = pCurrentViewport->plotYToPointY(pCurrentViewport->getViewportYFromMapY(getY()));
		pt3Point.z = 0.0f;
''', '''		pt3Point.y = pCurrentViewport->plotYToPointY(pCurrentViewport->getViewportYFromMapY(getY()));
		if (m_pVisualHost != NULL) // ''' + TAG + ''' (check P8)
		{
			pt3Point.x += m_pVisualHost->m_aiDebugVisualOffset[2 * m_iVisualSlot];
			pt3Point.y += m_pVisualHost->m_aiDebugVisualOffset[2 * m_iVisualSlot + 1];
		}
		pt3Point.z = 0.0f;
'''),
    ('P-B10 updateFog: refresh the proxies\' mirrored visibility', 'CvPlot.cpp',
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
    ('P-B11 setRevealed: un-reveal clears the debug layers\' fog memory', 'CvPlot.cpp',
     '''			setRevealedOwner(eTeam, NO_PLAYER);
			setRevealedImprovementType(eTeam, NO_IMPROVEMENT);
			setRevealedRouteType(eTeam, NO_ROUTE);
''', '''			setRevealedOwner(eTeam, NO_PLAYER);
			setRevealedImprovementType(eTeam, NO_IMPROVEMENT);
			setRevealedRouteType(eTeam, NO_ROUTE);
			if (eTeam == GC.getGame().getActiveTeam() && hasVisualLayerState()) // ''' + TAG + '''
			{
				refreshDebugVisualSeen(false);
			}
'''),
    ('P-B12 setRevealed: seeing the plot refreshes the debug layers\' fog memory', 'CvPlot.cpp',
     '''			setRevealedOwner(eTeam, getOwner());
			setRevealedImprovementType(eTeam, getImprovementType());
			setRevealedRouteType(eTeam, getRouteType());
''', '''			setRevealedOwner(eTeam, getOwner());
			setRevealedImprovementType(eTeam, getImprovementType());
			setRevealedRouteType(eTeam, getRouteType());
			if (eTeam == GC.getGame().getActiveTeam() && hasVisualLayerState()) // ''' + TAG + '''
			{
				refreshDebugVisualSeen(true);
			}
'''),
    ('P-B13 setLayoutDirty: proxy keeps its own flag; host drives its proxies first', 'CvPlot.cpp',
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
    ('P-B14 layout state of a proxy = its host\'s worked state', 'CvPlot.cpp',
     '''	bSame &= m_bLayoutStateWorked == isBeingWorked();
''', '''	bSame &= m_bLayoutStateWorked == visualHost()->isBeingWorked(); // ''' + TAG + ''': visualHost() == this for a map plot
'''),
    ('P-B15 layout state of a proxy = its host\'s worked state (setter)', 'CvPlot.cpp',
     '''void CvPlot::setLayoutStateToCurrent()
{
	m_bLayoutStateWorked = isBeingWorked();
}
''', '''void CvPlot::setLayoutStateToCurrent()
{
	m_bLayoutStateWorked = visualHost()->isBeingWorked(); // ''' + TAG + ''': visualHost() == this for a map plot
}
'''),
    ('P-B16 getVisibleImprovementState: a proxy draws its own Type with the host\'s worked state', 'CvPlot.cpp',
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
    ('P-B17 getVisibleImprovementState: no worked-land art under a plot that shows visual layers', 'CvPlot.cpp',
     '''	if (eType == NO_IMPROVEMENT && isActiveVisible(true) && isBeingWorked() && !isCity())
''', '''	if (eType == NO_IMPROVEMENT && isActiveVisible(true) && isBeingWorked() && !isCity() && !hasShownVisualLayer()) // ''' + TAG + ''': last term
'''),
    ('P-B18 getVisibleBonusState: a proxy draws no bonus (the host does)', 'CvPlot.cpp',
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
    ('P-C1 shouldDisplayBridge: answered by the host; the other plot normalised', 'CvPlot.cpp',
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
    ('P-B19 the new CvPlot functions', 'CvPlot.cpp',
     '''bool CvPlot::isNull() const
{
	return m_bNull;
}
''', '''bool CvPlot::isNull() const
{
	return m_bNull;
}
''' + NEW_FUNCS),
]


# P-C  normalisation at the exported entry points: (file, exact signature line, list of (variable, text label))
def norm(sig, cfile, pairs):
    lines = ''.join('\t%s = CvPlot::toVisualHost(%s, "%s"); // %s\n' % (v, v, lab, TAG) for v, lab in pairs)
    return ('P-C entry %s' % pairs[0][1], cfile, sig + '\n{\n', sig + '\n{\n' + lines)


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
# P-D  CyPlot + Python
# ---------------------------------------------------------------------------------------------------------------
CYPLOT = [
    ('P-C CyPlot(CvPlot*, bool) normalises', 'CyPlot.cpp',
     '''CyPlot::CyPlot(CvPlot* pPlot, bool bInViewportSpace) : m_pPlot(pPlot), m_bIsInViewportSpace(bInViewportSpace) {}
''', '''CyPlot::CyPlot(CvPlot* pPlot, bool bInViewportSpace) : m_pPlot(CvPlot::toVisualHost(pPlot, "CyPlot")), m_bIsInViewportSpace(bInViewportSpace) {} // ''' + TAG + '''
'''),
    ('P-C CyPlot(CvPlot*) (exported) normalises', 'CyPlot.cpp',
     '''CyPlot::CyPlot(CvPlot* pPlot) : m_pPlot(pPlot), m_bIsInViewportSpace(false) {}
''', '''CyPlot::CyPlot(CvPlot* pPlot) : m_pPlot(CvPlot::toVisualHost(pPlot, "CyPlot")), m_bIsInViewportSpace(false) {} // ''' + TAG + '''
'''),
    ('P-D1 CyPlot debug visual functions (bodies)', 'CyPlot.cpp',
     '''void CyPlot::setImprovementType(int /*ImprovementTypes*/ eNewValue)
{
	if (m_pPlot) m_pPlot->setImprovementType((ImprovementTypes)eNewValue);
}
''', '''void CyPlot::setImprovementType(int /*ImprovementTypes*/ eNewValue)
{
	if (m_pPlot) m_pPlot->setImprovementType((ImprovementTypes)eNewValue);
}

// ''' + TAG + ''': debug-only drawing setters, no game-rule effect
void CyPlot::setDebugVisualLayer(int iSlot, int /*ImprovementTypes*/ eImprovement)
{
	if (m_pPlot) m_pPlot->setDebugVisualLayer(iSlot, (ImprovementTypes)eImprovement);
}

int /*ImprovementTypes*/ CyPlot::getDebugVisualLayer(int iSlot) const
{
	return m_pPlot ? m_pPlot->getDebugVisualLayer(iSlot) : -1;
}

void CyPlot::setDebugVisualPointOffset(int iSlot, int iDX, int iDY)
{
	if (m_pPlot) m_pPlot->setDebugVisualPointOffset(iSlot, iDX, iDY);
}

void CyPlot::setDebugVisualFeature(int /*FeatureTypes*/ eFeature)
{
	if (m_pPlot) m_pPlot->setDebugVisualFeature((FeatureTypes)eFeature);
}

int CyPlot::getDebugVisualInfo(int iWhat) const
{
	return CvPlot::getDebugVisualInfo(iWhat);
}
'''),
    ('P-D2 CyPlot debug visual functions (declarations)', 'CyPlot.h',
     '''	void setImprovementType(int /*ImprovementTypes*/ eNewValue);
''', '''	void setImprovementType(int /*ImprovementTypes*/ eNewValue);
	// ''' + TAG + ''': debug-only drawing setters
	void setDebugVisualLayer(int iSlot, int /*ImprovementTypes*/ eImprovement);
	int /*ImprovementTypes*/ getDebugVisualLayer(int iSlot) const;
	void setDebugVisualPointOffset(int iSlot, int iDX, int iDY);
	void setDebugVisualFeature(int /*FeatureTypes*/ eFeature);
	int getDebugVisualInfo(int iWhat) const;
'''),
    ('P-D3 Python bindings', 'CvPythonPlotLoader.cpp',
     '''		.def("setImprovementType", &CyPlot::setImprovementType, "void (int eNewValue)")
''', '''		.def("setImprovementType", &CyPlot::setImprovementType, "void (int eNewValue)")
		// ''' + TAG + ''': debug-only drawing setters, no game-rule effect
		.def("setDebugVisualLayer", &CyPlot::setDebugVisualLayer, "void (int iSlot, int eImprovement) - probe: slot iSlot (0/1) draws eImprovement through a proxy plot (-1 = none)")
		.def("getDebugVisualLayer", &CyPlot::getDebugVisualLayer, "int (int iSlot) - probe")
		.def("setDebugVisualPointOffset", &CyPlot::setDebugVisualPointOffset, "void (int iSlot, int iDX, int iDY) - probe P8: the slot's proxy reports host point + (iDX, iDY) world units")
		.def("setDebugVisualFeature", &CyPlot::setDebugVisualFeature, "void (int eFeature) - probe (g): a second feature entity of eFeature at this plot (-1 = none)")
		.def("getDebugVisualInfo", &CyPlot::getDebugVisualInfo, "int (int iWhat) - probe counters: 0 proxy pointers normalised, 1 proxies alive, 2 builders alive, 3 created, 4 destroyed, 5 debug features created")
'''),
]

PATCHES = [('P-A1 CvPlot members appended at the end of the class', 'CvPlot.h', H_END_BEFORE, H_END_AFTER)] \
    + CVPLOT + ENTRIES + CYPLOT


def run(patches, src, check):
    """Same semantics as engine\\apply_patches7.run: every before-text must occur exactly once, else nothing is
    written; an after-text already present counts as applied."""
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
