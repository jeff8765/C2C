# -*- coding: ascii -*-
"""Round 10 "Strata", step E1: core patch steps 1-4 of ENGINE_MAP_CORE.md section F (2026-11-16, agent r10-eng-core1).
Built as variant rebuilt8-e1.

Apply AFTER the rebuilt7g state (rounds 1-7 in engine\\c2c\\Sources + apply_patches7g.py G1; apply_patches7m.py M1 is
NOT part of it).  Independent of apply_patches8probe.py: no before-text of this script is changed by the probe script
and no before-text of the probe script is changed by this one, so the two apply in either order (step E3 joins them).

    python apply_patches8core1.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches8core1.py --check --src=<copy>\\Sources    report only
    python apply_patches8core1.py --check                          report against engine\\c2c\\Sources (read only)
    python apply_patches8core1.py                                  apply to engine\\c2c\\Sources (coordinator only)

Content (reasons, deviations from the paper and the anchor list: HorizonsDev\\content\\r10\\ENGINE_CORE1_BUILD.md)
  1  constants MAX_COMPLEMENTARY_IMPROVEMENTS (2) / NUM_IMPROVEMENT_LAYERS (3); GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS at
     the END of the option enum (both Python enum loaders); LandUseMarkTypes = the 16 marks of decision 14, their names
     registered as info types in SetGlobalTypes; CvInitCore::read switches the new option OFF before the saved option
     array is read, so a save made before the option existed loads with it off (decision 11 Q7) - without this line it
     would load with the XML default (setDefaults() runs first, CvInitCore.cpp read).
  2  CvImprovementInfo: bSecondaryLayer, LandUseMarks, RefusedLandUseMarks (optional tags, read by hand so that an
     untagged XML gives the SAME asset checksum as rebuilt7g); masks, layer family (union-find over upgrade /
     alternative-upgrade / pillage edges between complementary types) and the load checks (acts-as-city, ZOC source,
     goody and pseudo improvements are primary only: the flag is cleared and logged) in CvImprovementInfo::setupLayers,
     called at the end of cvInternalGlobals::doPostLoadCaching; Python getters.
  3  CvPlot: two complementary places (type, upgrade timer / cache / flag) and the per-team memory of both, appended
     in one marked block after m_pagingHandle; ctor / uninit / reset; setRevealed per layer; CvTeam reset; save block
     at the END of read / write, written only by a plot that has or remembers a complementary improvement (an older
     DLL skips it, an older save lacks it = empty).
  4  the one mutator changeImprovementInLayer (the body of setImprovementType, which now calls it for layer 0),
     placeImprovement / removeImprovement / clearImprovements, read accessors, Python.
     Nothing in the game calls the new writers yet (steps 5-9): with no complementary improvement on the map every
     code path computes what rebuilt7g computes.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# HZ\content\r10\engine -> HZ\engine\c2c\Sources
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'engine', 'c2c', 'Sources'))
CHECK = '--check' in sys.argv

TAG = 'Horizons round 10 "Strata" (rebuilt8, core E1)'

# ---------------------------------------------------------------------------------------------------------------
# Step 1: constants, option, marks
# ---------------------------------------------------------------------------------------------------------------
STEP1 = [
    ('1a constants: complementary places per tile', 'CvDefines.h',
     '''#define MAX_TEAMS										(51)
''', '''#define MAX_TEAMS										(51)

// ''' + TAG + ''': a tile holds one primary improvement (layer 0, CvPlot::m_eImprovementType) and up to
// MAX_COMPLEMENTARY_IMPROVEMENTS complementary ones (layers 1 .. MAX_COMPLEMENTARY_IMPROVEMENTS).
#define MAX_COMPLEMENTARY_IMPROVEMENTS					(2)
#define NUM_IMPROVEMENT_LAYERS							(1 + MAX_COMPLEMENTARY_IMPROVEMENTS)
'''),
    ('1b game option at the END of the enum + the land-use marks', 'CvEnums.h',
     '''	GAMEOPTION_UNSUPPORTED_REVOLUTION
};
''', '''	GAMEOPTION_UNSUPPORTED_REVOLUTION,
	GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS // ''' + TAG + ''': must stay the LAST entry, after the last GameOptionInfo of CIV4GameOptionInfos.xml
};

// ''' + TAG + ''': land-use marks of the improvements (tags LandUseMarks / RefusedLandUseMarks).  Fixed list
// (decision 14); the names (CvImprovementInfo::getLandUseMarkName) are registered as info types in SetGlobalTypes.
// At most 32 (bits of an unsigned int mask).  Append only: a mark's index is its bit.
enum LandUseMarkTypes
{
	NO_LANDUSE = -1,

	LANDUSE_CROPLAND,
	LANDUSE_PASTURE,
	LANDUSE_WOODLAND,
	LANDUSE_PRESERVE,
	LANDUSE_SOLAR,
	LANDUSE_WIND,
	LANDUSE_WIND_SEA,
	LANDUSE_WATERWORKS,
	LANDUSE_MINING,
	LANDUSE_INDUSTRY,
	LANDUSE_SETTLEMENT,
	LANDUSE_MILITARY,
	LANDUSE_WATER_SURFACE,
	LANDUSE_SEABED,
	LANDUSE_AIRSPACE,
	LANDUSE_SPACE_COLLECTOR,

	NUM_LANDUSE_MARKS
};
'''),
    ('1c Python enum (CvPythonEnumLoader, the one CvDLLPython calls)', 'CvPythonEnumLoader.cpp',
     '''		.value("GAMEOPTION_UNSUPPORTED_REVOLUTION", GAMEOPTION_UNSUPPORTED_REVOLUTION)
''', '''		.value("GAMEOPTION_UNSUPPORTED_REVOLUTION", GAMEOPTION_UNSUPPORTED_REVOLUTION)
		.value("GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS", GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS) // ''' + TAG + '''
'''),
    ('1d Python enum (CyEnumsInterface, kept in step with the loader as in round 6)', 'CyEnumsInterface.cpp',
     '''		.value("GAMEOPTION_UNSUPPORTED_REVOLUTION", GAMEOPTION_UNSUPPORTED_REVOLUTION)
''', '''		.value("GAMEOPTION_UNSUPPORTED_REVOLUTION", GAMEOPTION_UNSUPPORTED_REVOLUTION)
		.value("GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS", GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS) // ''' + TAG + '''
'''),
    ('1e land-use mark names registered as info types (pattern of round 6 AUTOMATE_PERFORM)', 'CvXMLLoadUtilitySet.cpp',
     '''			GC.getAutomateTypes()[AUTOMATE_PERFORM] = "AUTOMATE_PERFORM";
		}
''', '''			GC.getAutomateTypes()[AUTOMATE_PERFORM] = "AUTOMATE_PERFORM";
		}
		// ''' + TAG + ''': the fixed land-use mark names, so that the improvement tags LandUseMarks /
		// RefusedLandUseMarks resolve them like any other type name (SetOptionalVector -> GetInfoClass).
		for (int iMark = 0; iMark < NUM_LANDUSE_MARKS; iMark++)
		{
			const char* szMark = CvImprovementInfo::getLandUseMarkName(iMark);
			if (GC.getInfoTypeForString(szMark, true) < 0)
			{
				GC.setInfoTypeFromString(szMark, iMark);
			}
			else
			{
				logging::logMsg("xml.log", "Horizons Strata: land-use mark name %s is already a type name - not registered\\n", szMark);
			}
		}
'''),
    ('1f a save made before the option existed loads with it OFF (decision 11 Q7)', 'CvInitCore.cpp',
     '''	setDefaults();

	WRAPPER_READ_CLASS_ARRAY_ALLOW_MISSING(wrapper, "CvInitCore", REMAPPED_CLASS_TYPE_GAMEOPTIONS, GC.getNumGameOptionInfos(), m_abOptions);
''', '''	setDefaults();
	// ''' + TAG + ''': setDefaults() gave every option its XML default, and an option that the save
	// does not hold keeps it (ALLOW_MISSING).  Multiple improvements is default ON for new games, but a save made
	// before the option existed must load with it OFF (decision 11 Q7); a save that holds it overwrites this below.
	if (GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS < GC.getNumGameOptionInfos())
	{
		m_abOptions[GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS] = false;
	}

	WRAPPER_READ_CLASS_ARRAY_ALLOW_MISSING(wrapper, "CvInitCore", REMAPPED_CLASS_TYPE_GAMEOPTIONS, GC.getNumGameOptionInfos(), m_abOptions);
'''),
]

# ---------------------------------------------------------------------------------------------------------------
# Step 2: CvImprovementInfo
# ---------------------------------------------------------------------------------------------------------------
INFO_H_AFTER = '''	CvPropertyManipulators m_PropertyManipulators;

	//Post Load Functions
	//int m_iHighestCost;

	// ''' + TAG + ''': layers.  Appended at the end of the class; no virtual function added.
public:
	bool isSecondaryLayer() const { return m_bSecondaryLayer; }				// complementary improvement
	unsigned int getLandUseMarks() const { return m_uiLandUseMarks; }			// bit (1 << LandUseMarkTypes)
	unsigned int getRefusedLandUseMarks() const { return m_uiRefusedLandUseMarks; }
	int getLayerFamily() const { return m_iLayerFamily; }						// -1 for a primary improvement
	int getNumLandUseMarks() const { return (int)m_aiLandUseMarks.size(); }
	int getLandUseMark(int i) const;
	int getNumRefusedLandUseMarks() const { return (int)m_aiRefusedLandUseMarks.size(); }
	int getRefusedLandUseMark(int i) const;
	static const char* getLandUseMarkName(int eMark);
	static void setupLayers();	// after loading: masks, families, load checks (cvInternalGlobals::doPostLoadCaching)
private:
	bool m_bSecondaryLayer;
	int m_iLayerFamily;
	unsigned int m_uiLandUseMarks;
	unsigned int m_uiRefusedLandUseMarks;
	std::vector<int> m_aiLandUseMarks;
	std::vector<int> m_aiRefusedLandUseMarks;
};
#endif'''

INFO_FUNCS = r'''

// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': layers.  HorizonsDev\content\r10\ENGINE_CORE1_BUILD.md
// ---------------------------------------------------------------------------------------------------------------
namespace
{
	const char* const s_aszLandUseMarkNames[NUM_LANDUSE_MARKS] =
	{
		"LANDUSE_CROPLAND",
		"LANDUSE_PASTURE",
		"LANDUSE_WOODLAND",
		"LANDUSE_PRESERVE",
		"LANDUSE_SOLAR",
		"LANDUSE_WIND",
		"LANDUSE_WIND_SEA",
		"LANDUSE_WATERWORKS",
		"LANDUSE_MINING",
		"LANDUSE_INDUSTRY",
		"LANDUSE_SETTLEMENT",
		"LANDUSE_MILITARY",
		"LANDUSE_WATER_SURFACE",
		"LANDUSE_SEABED",
		"LANDUSE_AIRSPACE",
		"LANDUSE_SPACE_COLLECTOR"
	};
	const char* const HZ_STRATA_LOG = "HorizonsStrata.log";

	unsigned int landUseMask(const std::vector<int>& aiMarks, const char* szType, const char* szTag)
	{
		unsigned int uiMask = 0;
		for (int i = 0, num = (int)aiMarks.size(); i < num; i++)
		{
			if (aiMarks[i] >= 0 && aiMarks[i] < NUM_LANDUSE_MARKS)
			{
				uiMask |= (1u << aiMarks[i]);
			}
			else
			{
				logging::logMsg(HZ_STRATA_LOG, "LOAD ERROR %s: %s entry %d is not a land-use mark - ignored", szType, szTag, aiMarks[i]);
				FErrorMsg("land-use mark out of range");
			}
		}
		return uiMask;
	}

	int layerFamilyRoot(std::vector<int>& aiRoot, int i)
	{
		while (aiRoot[i] != i)
		{
			aiRoot[i] = aiRoot[aiRoot[i]];
			i = aiRoot[i];
		}
		return i;
	}
}

const char* CvImprovementInfo::getLandUseMarkName(int eMark)
{
	return (eMark >= 0 && eMark < NUM_LANDUSE_MARKS) ? s_aszLandUseMarkNames[eMark] : "NONE";
}

int CvImprovementInfo::getLandUseMark(int i) const
{
	FASSERT_BOUNDS(0, getNumLandUseMarks(), i);
	return (i >= 0 && i < getNumLandUseMarks()) ? m_aiLandUseMarks[i] : -1;
}

int CvImprovementInfo::getRefusedLandUseMark(int i) const
{
	FASSERT_BOUNDS(0, getNumRefusedLandUseMarks(), i);
	return (i >= 0 && i < getNumRefusedLandUseMarks()) ? m_aiRefusedLandUseMarks[i] : -1;
}

void CvImprovementInfo::setupLayers()
{
	PROFILE_EXTRA_FUNC();
	const int iNum = GC.getNumImprovementInfos();
	std::vector<int> aiRoot(iNum);
	int iSecondary = 0;

	// Masks and the load checks of ENGINE_MAP_CORE C.3 / C.4 / decision 13 G3: acts-as-city, zone-of-control, goody and
	// pseudo improvements (they place a feature / terrain / bonus or exist only as graphics) are primary only.
	for (int i = 0; i < iNum; i++)
	{
		CvImprovementInfo& kInfo = GC.getImprovementInfo((ImprovementTypes)i);
		aiRoot[i] = i;
		kInfo.m_iLayerFamily = -1;
		kInfo.m_uiLandUseMarks = landUseMask(kInfo.m_aiLandUseMarks, kInfo.getType(), "LandUseMarks");
		kInfo.m_uiRefusedLandUseMarks = landUseMask(kInfo.m_aiRefusedLandUseMarks, kInfo.getType(), "RefusedLandUseMarks");
		if (kInfo.m_bSecondaryLayer)
		{
			const char* szWhy = NULL;
			if (kInfo.isActsAsCity()) szWhy = "bActsAsCity";
			else if (kInfo.isZOCSource()) szWhy = "bIsZOCSource";
			else if (kInfo.isGoody()) szWhy = "bGoody";
			else if (kInfo.isPlacesFeature()) szWhy = "bPlacesFeature";
			else if (kInfo.isPlacesTerrain()) szWhy = "bPlacesTerrain";
			else if (kInfo.isPlacesBonus()) szWhy = "bPlacesBonus";
			else if (kInfo.isGraphicalOnly()) szWhy = "bGraphicalOnly";
			if (szWhy != NULL)
			{
				logging::logMsg(HZ_STRATA_LOG, "LOAD ERROR %s: bSecondaryLayer refused (%s improvements are primary only) - treated as primary", kInfo.getType(), szWhy);
				FErrorMsg("bSecondaryLayer on a primary-only improvement");
				kInfo.m_bSecondaryLayer = false;
			}
			else
			{
				iSecondary++;
			}
		}
	}

	// Families: connected components of the upgrade, alternative-upgrade and pillage edges between complementary types;
	// family id = the smallest member index.  An edge to a primary type is reported, not followed.
	for (int i = 0; i < iNum; i++)
	{
		const CvImprovementInfo& kInfo = GC.getImprovementInfo((ImprovementTypes)i);
		if (!kInfo.m_bSecondaryLayer)
		{
			continue;
		}
		const int iNumAlt = kInfo.getNumAlternativeImprovementUpgradeTypes();
		for (int iEdge = -2; iEdge < iNumAlt; iEdge++)
		{
			const int iTarget = iEdge == -2 ? (int)kInfo.getImprovementUpgrade() : (iEdge == -1 ? (int)kInfo.getImprovementPillage() : kInfo.getAlternativeImprovementUpgradeType(iEdge));
			if (iTarget < 0 || iTarget >= iNum || iTarget == i)
			{
				continue;
			}
			if (GC.getImprovementInfo((ImprovementTypes)iTarget).m_bSecondaryLayer)
			{
				const int iA = layerFamilyRoot(aiRoot, i);
				const int iB = layerFamilyRoot(aiRoot, iTarget);
				if (iA < iB) aiRoot[iB] = iA;
				else if (iB < iA) aiRoot[iA] = iB;
			}
			else
			{
				logging::logMsg(HZ_STRATA_LOG, "LOAD NOTE %s: %s edge to the primary improvement %s (cross-layer)", kInfo.getType(),
					iEdge == -2 ? "ImprovementUpgrade" : (iEdge == -1 ? "ImprovementPillage" : "AlternativeImprovementUpgradeTypes"),
					GC.getImprovementInfo((ImprovementTypes)iTarget).getType());
			}
		}
	}
	int iFamilies = 0;
	for (int i = 0; i < iNum; i++)
	{
		CvImprovementInfo& kInfo = GC.getImprovementInfo((ImprovementTypes)i);
		if (kInfo.m_bSecondaryLayer)
		{
			kInfo.m_iLayerFamily = layerFamilyRoot(aiRoot, i);
			if (kInfo.m_iLayerFamily == i)
			{
				iFamilies++;
			}
		}
	}
	logging::logMsg(HZ_STRATA_LOG, "layers: %d improvement types, %d complementary in %d families, %d land-use marks", iNum, iSecondary, iFamilies, (int)NUM_LANDUSE_MARKS);
	for (int i = 0; i < iNum; i++)
	{
		const CvImprovementInfo& kInfo = GC.getImprovementInfo((ImprovementTypes)i);
		if (kInfo.m_bSecondaryLayer || kInfo.m_uiLandUseMarks != 0 || kInfo.m_uiRefusedLandUseMarks != 0)
		{
			logging::logMsg(HZ_STRATA_LOG, "  %s %s family %s marks 0x%04x refuses 0x%04x", kInfo.getType(), kInfo.m_bSecondaryLayer ? "complementary" : "primary",
				kInfo.m_iLayerFamily >= 0 ? GC.getImprovementInfo((ImprovementTypes)kInfo.m_iLayerFamily).getType() : "-", kInfo.m_uiLandUseMarks, kInfo.m_uiRefusedLandUseMarks);
		}
	}
}
'''

STEP2 = [
    ('2a CvImprovementInfo members and accessors appended', 'CvImprovementInfo.h',
     '''	CvPropertyManipulators m_PropertyManipulators;

	//Post Load Functions
	//int m_iHighestCost;
};
#endif''', INFO_H_AFTER),
    ('2b CvImprovementInfo ctor: new members', 'CvImprovementInfo.cpp',
     '''	, m_iBonusChange(NO_BONUS)
{
	CvInfoUtil(this).initDataMembers();
''', '''	, m_iBonusChange(NO_BONUS)
	// ''' + TAG + '''
	, m_bSecondaryLayer(false)
	, m_iLayerFamily(-1)
	, m_uiLandUseMarks(0)
	, m_uiRefusedLandUseMarks(0)
{
	CvInfoUtil(this).initDataMembers();
'''),
    ('2c checksum: the new tags count only when used (an untagged XML keeps the rebuilt7g asset checksum)', 'CvImprovementInfo.cpp',
     '''	CheckSumC(iSum, m_aiFeatureChangeTypes);
	CheckSumC(iSum, m_aiCategories);
}
''', '''	CheckSumC(iSum, m_aiFeatureChangeTypes);
	CheckSumC(iSum, m_aiCategories);
	// ''' + TAG + ''': CheckSum(false) would still rotate the sum, so the flag is added only when set;
	// empty vectors add nothing.  An XML without the new tags gives the same asset checksum as with rebuilt7g.
	if (m_bSecondaryLayer)
	{
		CheckSum(iSum, m_bSecondaryLayer);
	}
	CheckSumC(iSum, m_aiLandUseMarks);
	CheckSumC(iSum, m_aiRefusedLandUseMarks);
}
'''),
    ('2d read: the three optional tags', 'CvImprovementInfo.cpp',
     '''	pXML->SetOptionalVector(&m_aiCategories, L"Categories");

	return true;
}
''', '''	pXML->SetOptionalVector(&m_aiCategories, L"Categories");

	// ''' + TAG + ''': optional, at the end of the ImprovementInfo schema
	pXML->GetOptionalChildXmlValByName(&m_bSecondaryLayer, L"bSecondaryLayer");
	pXML->SetOptionalVector(&m_aiLandUseMarks, L"LandUseMarks");
	pXML->SetOptionalVector(&m_aiRefusedLandUseMarks, L"RefusedLandUseMarks");

	return true;
}
'''),
    ('2e module merge: flag copied when left at the default, mark lists united', 'CvImprovementInfo.cpp',
     '''	CvXMLLoadUtility::CopyNonDefaultsFromVector(m_aeMapCategoryTypes, pClassInfo->getMapCategories());
}
''', '''	CvXMLLoadUtility::CopyNonDefaultsFromVector(m_aeMapCategoryTypes, pClassInfo->getMapCategories());

	// ''' + TAG + '''
	if (!m_bSecondaryLayer) m_bSecondaryLayer = pClassInfo->m_bSecondaryLayer;
	CvXMLLoadUtility::CopyNonDefaultsFromVector(m_aiLandUseMarks, pClassInfo->m_aiLandUseMarks);
	CvXMLLoadUtility::CopyNonDefaultsFromVector(m_aiRefusedLandUseMarks, pClassInfo->m_aiRefusedLandUseMarks);
}
'''),
    ('2f layer functions (mark names, masks, families, load checks)', 'CvImprovementInfo.cpp',
     '''void CvImprovementInfo::doPostLoadCaching(uint32_t iThis)
{''', INFO_FUNCS.lstrip('\n') + '''
void CvImprovementInfo::doPostLoadCaching(uint32_t iThis)
{'''),
    ('2g post-load: CvImprovementInfo::setupLayers after every info is cached', 'CvGlobals.cpp',
     '''			(*infoVector)[i]->doPostLoadCaching(i);
		}
	}

	CityOutputHistory::setCityOutputHistorySize''', '''			(*infoVector)[i]->doPostLoadCaching(i);
		}
	}

	// ''' + TAG + ''': land-use masks, layer families, load checks (needs every improvement and its
	// resolved upgrade / pillage references).
	CvImprovementInfo::setupLayers();

	CityOutputHistory::setCityOutputHistorySize'''),
    ('2h Python: CvImprovementInfo getters', 'CyInfoInterface2.cpp',
     '''		.def("getTilesPerGoody", &CvImprovementInfo::getTilesPerGoody, "int ()")
''', '''		.def("getTilesPerGoody", &CvImprovementInfo::getTilesPerGoody, "int ()")
		// ''' + TAG + '''
		.def("isSecondaryLayer", &CvImprovementInfo::isSecondaryLayer, "bool () - complementary: shares a tile with a primary improvement")
		.def("getLandUseMarks", &CvImprovementInfo::getLandUseMarks, "int () - bit mask of the land-use marks carried (bit i = mark i, gc.getInfoTypeForString('LANDUSE_...'))")
		.def("getRefusedLandUseMarks", &CvImprovementInfo::getRefusedLandUseMarks, "int () - bit mask of the land-use marks it cannot share a tile with")
		.def("getLayerFamily", &CvImprovementInfo::getLayerFamily, "int () - family id (smallest improvement index of the family), -1 for a primary improvement")
		.def("getNumLandUseMarks", &CvImprovementInfo::getNumLandUseMarks, "int ()")
		.def("getLandUseMark", &CvImprovementInfo::getLandUseMark, "int (int i)")
		.def("getNumRefusedLandUseMarks", &CvImprovementInfo::getNumRefusedLandUseMarks, "int ()")
		.def("getRefusedLandUseMark", &CvImprovementInfo::getRefusedLandUseMark, "int (int i)")
'''),
]

# ---------------------------------------------------------------------------------------------------------------
# Steps 3 + 4: CvPlot
# ---------------------------------------------------------------------------------------------------------------
PLOT_H_AFTER = '''	CvPlotPaging::paging_handle m_pagingHandle;

	// ''' + TAG + ''': the complementary places of a tile.  ONE block, appended after the
	// last data member of the original layout (no existing member moves, no virtual function).  Layer 0 is the primary
	// improvement (m_eImprovementType and its upgrade members above); layer k (1 .. MAX_COMPLEMENTARY_IMPROVEMENTS) is
	// slot k - 1 here.  Slots are packed, slot 0 the oldest (pillage order, guide rule 7); an upgrade keeps its slot.
public:
	ImprovementTypes getImprovementInLayer(int iLayer) const;
	ImprovementTypes getRevealedImprovementInLayer(TeamTypes eTeam, int iLayer, bool bDebug = false) const;
	void setRevealedImprovementInLayer(TeamTypes eTeam, int iLayer, ImprovementTypes eNewValue);
	void clearRevealedComplementaryImprovements(TeamTypes eTeam);
	void updateRevealedComplementaryImprovements(TeamTypes eTeam);	// the team sees the truth
	int getNumComplementaryImprovements() const;
	bool hasImprovement(ImprovementTypes eImprovement) const;	// any layer
	bool hasAnyImprovement() const;								// primary or a complementary place occupied
	int getLayerOf(ImprovementTypes eImprovement) const;		// -1 if absent
	int getLayerUpgradeProgress(int iLayer) const;
	void setLayerUpgradeProgress(int iLayer, int iNewValue);
	void changeLayerUpgradeProgress(int iLayer, int iChange);
	bool isLayerUpgradable(int iLayer) const;
	unsigned int getLayerMarks() const { return m_uiLayerMarks; }		// OR of the land-use marks of all layers
	unsigned int getLayerRefusals() const { return m_uiLayerRefusals; }	// OR of the refused marks of all layers

	// THE mutator of a tile's improvements: every change of any layer goes through it (setImprovementType = layer 0).
	void changeImprovementInLayer(int iLayer, ImprovementTypes eNewValue);
	bool placeImprovement(ImprovementTypes eImprovement);	// layer by type: same family in place, else a free slot
	bool removeImprovement(ImprovementTypes eImprovement);	// empties the layer holding it
	void clearImprovements();								// all layers, newest first

protected:
	void startLayerUpgradeTimer(int iLayer);
	void stopLayerUpgradeTimer(int iLayer);
	void repackComplementaryImprovements();
	void updateLayerMarks();

	short /*ImprovementTypes*/ m_aeCompImprovement[MAX_COMPLEMENTARY_IMPROVEMENTS];	// NO_IMPROVEMENT = empty
	short m_aiCompUpgradeProgress[MAX_COMPLEMENTARY_IMPROVEMENTS];
	mutable int m_aiCompUpgradeHash[MAX_COMPLEMENTARY_IMPROVEMENTS];
	mutable int m_aiCompUpgradeCacheRound[MAX_COMPLEMENTARY_IMPROVEMENTS];
	bool m_abCompUpgradable[MAX_COMPLEMENTARY_IMPROVEMENTS];
	short* /*ImprovementTypes*/ m_aeRevealedCompImprovement;	// [MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS], NULL until needed
	unsigned int m_uiLayerMarks;	// cache, not saved (updateLayerMarks)
	unsigned int m_uiLayerRefusals;	// cache, not saved
	// ''' + TAG + ''': end of block

public:
	//
	// Algorithm/range helpers'''

PLOT_FUNCS = r'''

// ---------------------------------------------------------------------------------------------------------------
// ''' + TAG + r''': layers of a tile.  HorizonsDev\content\r10\ENGINE_CORE1_BUILD.md
// ---------------------------------------------------------------------------------------------------------------
ImprovementTypes CvPlot::getImprovementInLayer(int iLayer) const
{
	if (iLayer == 0)
	{
		return (ImprovementTypes)m_eImprovementType;
	}
	FASSERT_BOUNDS(0, NUM_IMPROVEMENT_LAYERS, iLayer);
	return (iLayer > 0 && iLayer < NUM_IMPROVEMENT_LAYERS) ? (ImprovementTypes)m_aeCompImprovement[iLayer - 1] : NO_IMPROVEMENT;
}

ImprovementTypes CvPlot::getRevealedImprovementInLayer(TeamTypes eTeam, int iLayer, bool bDebug) const
{
	if (iLayer == 0)
	{
		return getRevealedImprovementType(eTeam, bDebug);
	}
	if (bDebug && GC.getGame().isDebugMode())
	{
		return getImprovementInLayer(iLayer);
	}
	FASSERT_BOUNDS(0, MAX_TEAMS, eTeam);
	FASSERT_BOUNDS(1, NUM_IMPROVEMENT_LAYERS, iLayer);
	if (m_aeRevealedCompImprovement == NULL || iLayer < 1 || iLayer >= NUM_IMPROVEMENT_LAYERS)
	{
		return NO_IMPROVEMENT;
	}
	return (ImprovementTypes)m_aeRevealedCompImprovement[eTeam * MAX_COMPLEMENTARY_IMPROVEMENTS + iLayer - 1];
}

void CvPlot::setRevealedImprovementInLayer(TeamTypes eTeam, int iLayer, ImprovementTypes eNewValue)
{
	if (iLayer == 0)
	{
		setRevealedImprovementType(eTeam, eNewValue);
		return;
	}
	FASSERT_BOUNDS(0, MAX_TEAMS, eTeam);
	FASSERT_BOUNDS(1, NUM_IMPROVEMENT_LAYERS, iLayer);
	if (iLayer < 1 || iLayer >= NUM_IMPROVEMENT_LAYERS || getRevealedImprovementInLayer(eTeam, iLayer) == eNewValue)
	{
		return;
	}
	if (m_aeRevealedCompImprovement == NULL)
	{
		m_aeRevealedCompImprovement = new short[MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS];
		for (int iI = 0; iI < MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS; ++iI)
		{
			m_aeRevealedCompImprovement[iI] = NO_IMPROVEMENT;
		}
	}
	m_aeRevealedCompImprovement[eTeam * MAX_COMPLEMENTARY_IMPROVEMENTS + iLayer - 1] = (short)eNewValue;

	if (eTeam == GC.getGame().getActiveTeam())
	{
		updateSymbols();
		setLayoutDirty(true);
	}
}

void CvPlot::clearRevealedComplementaryImprovements(TeamTypes eTeam)
{
	if (m_aeRevealedCompImprovement != NULL)
	{
		for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
		{
			setRevealedImprovementInLayer(eTeam, iLayer, NO_IMPROVEMENT);
		}
	}
}

void CvPlot::updateRevealedComplementaryImprovements(TeamTypes eTeam)
{
	if (m_aeRevealedCompImprovement != NULL || m_aeCompImprovement[0] != NO_IMPROVEMENT)
	{
		for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
		{
			setRevealedImprovementInLayer(eTeam, iLayer, getImprovementInLayer(iLayer));
		}
	}
}

int CvPlot::getNumComplementaryImprovements() const
{
	int iCount = 0;
	while (iCount < MAX_COMPLEMENTARY_IMPROVEMENTS && m_aeCompImprovement[iCount] != NO_IMPROVEMENT)
	{
		iCount++;
	}
	return iCount;
}

bool CvPlot::hasImprovement(ImprovementTypes eImprovement) const
{
	return getLayerOf(eImprovement) >= 0;
}

bool CvPlot::hasAnyImprovement() const
{
	return m_eImprovementType != NO_IMPROVEMENT || m_aeCompImprovement[0] != NO_IMPROVEMENT;
}

int CvPlot::getLayerOf(ImprovementTypes eImprovement) const
{
	if (eImprovement == NO_IMPROVEMENT)
	{
		return -1;
	}
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		if (getImprovementInLayer(iLayer) == eImprovement)
		{
			return iLayer;
		}
	}
	return -1;
}

int CvPlot::getLayerUpgradeProgress(int iLayer) const
{
	if (iLayer == 0)
	{
		return getImprovementUpgradeProgress();
	}
	return (iLayer > 0 && iLayer < NUM_IMPROVEMENT_LAYERS) ? m_aiCompUpgradeProgress[iLayer - 1] : 0;
}

void CvPlot::setLayerUpgradeProgress(int iLayer, int iNewValue)
{
	if (iLayer == 0)
	{
		setImprovementUpgradeProgress(iNewValue);
	}
	else if (iLayer > 0 && iLayer < NUM_IMPROVEMENT_LAYERS)
	{
		m_aiCompUpgradeProgress[iLayer - 1] = (short)iNewValue;
		FASSERT_NOT_NEGATIVE(m_aiCompUpgradeProgress[iLayer - 1]);
	}
}

void CvPlot::changeLayerUpgradeProgress(int iLayer, int iChange)
{
	setLayerUpgradeProgress(iLayer, getLayerUpgradeProgress(iLayer) + iChange);
}

bool CvPlot::isLayerUpgradable(int iLayer) const
{
	if (iLayer == 0)
	{
		return m_bImprovementUpgradable;
	}
	return (iLayer > 0 && iLayer < NUM_IMPROVEMENT_LAYERS) ? m_abCompUpgradable[iLayer - 1] : false;
}

void CvPlot::startLayerUpgradeTimer(int iLayer)
{
	if (iLayer == 0)
	{
		// exactly the rebuilt7g lines of setImprovementType
		m_bImprovementUpgradable = true;
		setImprovementUpgradeProgress(0);
		setImprovementUpgradeCache(-1);
	}
	else
	{
		m_abCompUpgradable[iLayer - 1] = true;
		m_aiCompUpgradeProgress[iLayer - 1] = 0;
		m_aiCompUpgradeCacheRound[iLayer - 1] = -1;
		m_aiCompUpgradeHash[iLayer - 1] = 0;
	}
}

void CvPlot::stopLayerUpgradeTimer(int iLayer)
{
	if (iLayer == 0)
	{
		m_bImprovementUpgradable = false;
	}
	else
	{
		m_abCompUpgradable[iLayer - 1] = false;
	}
}

// An emptied slot below an occupied one: move the occupied slots down (type, timer, cache) so that slot 0 stays the
// oldest.  Pure data move: no counter, sight, plot group or event sees it (the change itself went through the
// mutator).  The teams' memories are lists of what each team saw; the mutator refreshes those of the teams that see.
void CvPlot::repackComplementaryImprovements()
{
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS - 1; iSlot++)
	{
		if (m_aeCompImprovement[iSlot] != NO_IMPROVEMENT)
		{
			continue;
		}
		for (int iNext = iSlot + 1; iNext < MAX_COMPLEMENTARY_IMPROVEMENTS; iNext++)
		{
			if (m_aeCompImprovement[iNext] != NO_IMPROVEMENT)
			{
				m_aeCompImprovement[iSlot] = m_aeCompImprovement[iNext];
				m_aiCompUpgradeProgress[iSlot] = m_aiCompUpgradeProgress[iNext];
				m_aiCompUpgradeHash[iSlot] = m_aiCompUpgradeHash[iNext];
				m_aiCompUpgradeCacheRound[iSlot] = m_aiCompUpgradeCacheRound[iNext];
				m_abCompUpgradable[iSlot] = m_abCompUpgradable[iNext];
				m_aeCompImprovement[iNext] = NO_IMPROVEMENT;
				m_aiCompUpgradeProgress[iNext] = 0;
				m_aiCompUpgradeHash[iNext] = 0;
				m_aiCompUpgradeCacheRound[iNext] = -1;
				m_abCompUpgradable[iNext] = false;
				break;
			}
		}
	}
}

void CvPlot::updateLayerMarks()
{
	m_uiLayerMarks = 0;
	m_uiLayerRefusals = 0;
	for (int iLayer = 0; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT)
		{
			m_uiLayerMarks |= GC.getImprovementInfo(eLayer).getLandUseMarks();
			m_uiLayerRefusals |= GC.getImprovementInfo(eLayer).getRefusedLandUseMarks();
		}
	}
}

// Step 4 semantics, no rules yet (step 5 adds canPlaceInLayer and the land-use test): a primary type replaces the
// primary; a complementary type replaces a member of its family in place, else takes the first free slot.
bool CvPlot::placeImprovement(ImprovementTypes eImprovement)
{
	if (eImprovement <= NO_IMPROVEMENT || eImprovement >= GC.getNumImprovementInfos())
	{
		return false;
	}
	const CvImprovementInfo& kInfo = GC.getImprovementInfo(eImprovement);
	if (!kInfo.isSecondaryLayer())
	{
		changeImprovementInLayer(0, eImprovement);
		return true;
	}
	if (hasImprovement(eImprovement))
	{
		return false;
	}
	for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
	{
		const ImprovementTypes eLayer = getImprovementInLayer(iLayer);
		if (eLayer != NO_IMPROVEMENT && GC.getImprovementInfo(eLayer).getLayerFamily() == kInfo.getLayerFamily())
		{
			changeImprovementInLayer(iLayer, eImprovement);
			return true;
		}
	}
	const int iNum = getNumComplementaryImprovements();
	if (iNum < MAX_COMPLEMENTARY_IMPROVEMENTS)
	{
		changeImprovementInLayer(1 + iNum, eImprovement);
		return true;
	}
	return false;
}

bool CvPlot::removeImprovement(ImprovementTypes eImprovement)
{
	const int iLayer = getLayerOf(eImprovement);
	if (iLayer < 0)
	{
		return false;
	}
	changeImprovementInLayer(iLayer, NO_IMPROVEMENT);
	return true;
}

void CvPlot::clearImprovements()
{
	for (int iLayer = NUM_IMPROVEMENT_LAYERS - 1; iLayer > 0; iLayer--)
	{
		if (getImprovementInLayer(iLayer) != NO_IMPROVEMENT)
		{
			changeImprovementInLayer(iLayer, NO_IMPROVEMENT);
		}
	}
	changeImprovementInLayer(0, NO_IMPROVEMENT);
}
// ''' + TAG + r''': end of the layer functions
'''

MUT_HEAD_BEFORE = '''void CvPlot::setImprovementType(ImprovementTypes eNewImprovement)
{
	PROFILE_EXTRA_FUNC();
	const ImprovementTypes eOldImprovement = getImprovementType();

	if (eOldImprovement != eNewImprovement)
	{
'''
MUT_HEAD_AFTER = '''void CvPlot::setImprovementType(ImprovementTypes eNewImprovement)
{
	changeImprovementInLayer(0, eNewImprovement); // ''' + TAG + ''': the primary place
}

// ''' + TAG + ''': the body of rebuilt7g's setImprovementType, for any layer.  Layer 0 runs exactly the
// rebuilt7g statements (the layer branches below pick them).  Every bracket (sight, plot-group bonus) and counter
// (area, player) sees one layer change at a time.  The zobrist toggle stays on the PRIMARY until step 6 moves all
// seven sites of that predicate to "any layer" at once.
void CvPlot::changeImprovementInLayer(int iLayer, ImprovementTypes eNewImprovement)
{
	PROFILE_EXTRA_FUNC();
	FASSERT_BOUNDS(0, NUM_IMPROVEMENT_LAYERS, iLayer);
	if (iLayer < 0 || iLayer >= NUM_IMPROVEMENT_LAYERS)
	{
		return;
	}
	if (iLayer > 0 && eNewImprovement != NO_IMPROVEMENT && getImprovementInLayer(iLayer) == NO_IMPROVEMENT)
	{
		iLayer = 1 + getNumComplementaryImprovements(); // keep the slots packed: a new one goes to the first free slot
		if (iLayer >= NUM_IMPROVEMENT_LAYERS)
		{
			return;
		}
	}
	const ImprovementTypes eOldImprovement = getImprovementInLayer(iLayer);

	if (eOldImprovement != eNewImprovement)
	{
'''

STEP34 = [
    ('3a CvPlot.h: the layer block appended after m_pagingHandle', 'CvPlot.h',
     '''	CvPlotPaging::paging_handle m_pagingHandle;

public:
	//
	// Algorithm/range helpers''', PLOT_H_AFTER),
    ('3b ctor: the memory pointer before reset() (whose uninit() frees it)', 'CvPlot.cpp',
     '''	m_aeRevealedImprovementType = NULL;
	m_aeRevealedRouteType = NULL;
''', '''	m_aeRevealedImprovementType = NULL;
	m_aeRevealedRouteType = NULL;
	m_aeRevealedCompImprovement = NULL; // ''' + TAG + '''
'''),
    ('3c uninit: free the memory of the complementary places', 'CvPlot.cpp',
     '''	SAFE_DELETE_ARRAY(m_aeRevealedImprovementType);
	SAFE_DELETE_ARRAY(m_aeRevealedRouteType);
''', '''	SAFE_DELETE_ARRAY(m_aeRevealedImprovementType);
	SAFE_DELETE_ARRAY(m_aeRevealedRouteType);
	SAFE_DELETE_ARRAY(m_aeRevealedCompImprovement); // ''' + TAG + '''
'''),
    ('3d reset: empty complementary places', 'CvPlot.cpp',
     '''	m_eImprovementType = NO_IMPROVEMENT;
	m_eRouteType = NO_ROUTE;
''', '''	m_eImprovementType = NO_IMPROVEMENT;
	// ''' + TAG + ''': the complementary places (their memory was freed by uninit() above)
	for (int iSlot = 0; iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS; iSlot++)
	{
		m_aeCompImprovement[iSlot] = NO_IMPROVEMENT;
		m_aiCompUpgradeProgress[iSlot] = 0;
		m_aiCompUpgradeHash[iSlot] = 0;
		m_aiCompUpgradeCacheRound[iSlot] = -1;
		m_abCompUpgradable[iSlot] = false;
	}
	m_uiLayerMarks = 0;
	m_uiLayerRefusals = 0;
	m_eRouteType = NO_ROUTE;
'''),
    ('3e setRevealed: un-reveal clears the memory of the complementary places', 'CvPlot.cpp',
     '''
			if (pCity != NULL)
			{
				pCity->setRevealed(eTeam, false);
			}
''', '''
			clearRevealedComplementaryImprovements(eTeam); // ''' + TAG + '''

			if (pCity != NULL)
			{
				pCity->setRevealed(eTeam, false);
			}
'''),
    ('3f setRevealed: seeing the plot copies the complementary places', 'CvPlot.cpp',
     '''
			if (pCity != NULL)
			{
				pCity->setRevealed(eTeam, true);
			}
		}
		else // Map trade
''', '''
			updateRevealedComplementaryImprovements(eTeam); // ''' + TAG + '''

			if (pCity != NULL)
			{
				pCity->setRevealed(eTeam, true);
			}
		}
		else // Map trade
'''),
    ('3g setRevealed: map trade copies each complementary place the giver remembers correctly', 'CvPlot.cpp',
     '''			if (getRevealedRouteType(eFromTeam, false) == getRouteType())
''', '''			// ''' + TAG + ''': per complementary place, as for the primary above
			if (m_aeRevealedCompImprovement != NULL || m_aeCompImprovement[0] != NO_IMPROVEMENT)
			{
				for (int iLayer = 1; iLayer < NUM_IMPROVEMENT_LAYERS; iLayer++)
				{
					if (getRevealedImprovementInLayer(eFromTeam, iLayer) == getImprovementInLayer(iLayer))
					{
						setRevealedImprovementInLayer(eTeam, iLayer, getImprovementInLayer(iLayer));
					}
				}
			}

			if (getRevealedRouteType(eFromTeam, false) == getRouteType())
'''),
    ('3h read: the save block at the END (absent = empty)', 'CvPlot.cpp',
     '''	//Example of how to Skip Element
	//WRAPPER_SKIP_ELEMENT(wrapper, "CvPlot", m_bPeaks, SAVE_VALUE_ANY);
	WRAPPER_READ_OBJECT_END(wrapper);
''', '''	// ''' + TAG + ''': the complementary places.  Written only by a plot that has or remembers one
	// (see write()); absent in saves of older DLLs and of plots without layers - an absent element is not consumed
	// (CvTaggedSaveFormatWrapper::Expect) and the members keep the empty state of reset().
	{
		short iHzCompCount = 0;
		WRAPPER_READ_DECORATED(wrapper, "CvPlot", &iHzCompCount, "iHzCompCount");
		if (iHzCompCount == MAX_COMPLEMENTARY_IMPROVEMENTS)
		{
			WRAPPER_READ_CLASS_ENUM_ARRAY_ALLOW_MISSING(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeCompImprovement);
			WRAPPER_READ_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeProgress);
			WRAPPER_READ_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeHash);
			WRAPPER_READ_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeCacheRound);
			WRAPPER_READ_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_abCompUpgradable);
			short iHzRevealedCompCount = 0;
			WRAPPER_READ_DECORATED(wrapper, "CvPlot", &iHzRevealedCompCount, "iHzRevealedCompCount");
			if (iHzRevealedCompCount == MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS)
			{
				m_aeRevealedCompImprovement = new short[MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS];
				WRAPPER_READ_CLASS_ENUM_ARRAY_ALLOW_MISSING(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeRevealedCompImprovement);
			}
			else if (iHzRevealedCompCount != 0)
			{
				logging::logMsg("HorizonsStrata.log", "LOAD plot (%d,%d): %d remembered complementary places in the save, this DLL keeps %d - memory dropped", m_iX, m_iY, (int)iHzRevealedCompCount, MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS);
			}
			repackComplementaryImprovements(); // an improvement no longer in the XML reads as NO_IMPROVEMENT
		}
		else if (iHzCompCount != 0)
		{
			// another layer count than this DLL's: the rest of the block is skipped by WRAPPER_READ_OBJECT_END
			logging::logMsg("HorizonsStrata.log", "LOAD plot (%d,%d): %d complementary places in the save, this DLL has %d - dropped", m_iX, m_iY, (int)iHzCompCount, MAX_COMPLEMENTARY_IMPROVEMENTS);
		}
		updateLayerMarks();
	}

	//Example of how to Skip Element
	//WRAPPER_SKIP_ELEMENT(wrapper, "CvPlot", m_bPeaks, SAVE_VALUE_ANY);
	WRAPPER_READ_OBJECT_END(wrapper);
'''),
    ('3i write: the save block at the END, only for a plot that has or remembers a complementary place', 'CvPlot.cpp',
     '''	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", NUM_YIELD_TYPES, m_aExtraYield.c_array());

	WRAPPER_WRITE_OBJECT_END(wrapper);
''', '''	WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", NUM_YIELD_TYPES, m_aExtraYield.c_array());

	// ''' + TAG + ''': see read().  Nothing is written for a plot without layers, so a save of a game
	// without complementary improvements has the plot format of rebuilt7g.
	if (m_aeCompImprovement[0] != NO_IMPROVEMENT || m_aeRevealedCompImprovement != NULL)
	{
		WRAPPER_WRITE_DECORATED(wrapper, "CvPlot", (short)MAX_COMPLEMENTARY_IMPROVEMENTS, "iHzCompCount");
		WRAPPER_WRITE_CLASS_ENUM_ARRAY(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeCompImprovement);
		WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeProgress);
		WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeHash);
		WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_aiCompUpgradeCacheRound);
		WRAPPER_WRITE_ARRAY(wrapper, "CvPlot", MAX_COMPLEMENTARY_IMPROVEMENTS, m_abCompUpgradable);
		if (m_aeRevealedCompImprovement == NULL)
		{
			WRAPPER_WRITE_DECORATED(wrapper, "CvPlot", (short)0, "iHzRevealedCompCount");
		}
		else
		{
			WRAPPER_WRITE_DECORATED(wrapper, "CvPlot", (short)(MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS), "iHzRevealedCompCount");
			WRAPPER_WRITE_CLASS_ENUM_ARRAY(wrapper, "CvPlot", REMAPPED_CLASS_TYPE_IMPROVEMENTS, MAX_TEAMS * MAX_COMPLEMENTARY_IMPROVEMENTS, m_aeRevealedCompImprovement);
		}
	}

	WRAPPER_WRITE_OBJECT_END(wrapper);
'''),
    ('3j CvTeam::resetPlotAndCityData clears the team\'s memory of the complementary places', 'CvTeam.cpp',
     '''		pLoopPlot->setRevealedImprovementType(getID(), NO_IMPROVEMENT);
''', '''		pLoopPlot->setRevealedImprovementType(getID(), NO_IMPROVEMENT);
		pLoopPlot->clearRevealedComplementaryImprovements(getID()); // ''' + TAG + '''
'''),
    ('4a mutator: setImprovementType = layer 0 of changeImprovementInLayer', 'CvPlot.cpp', MUT_HEAD_BEFORE, MUT_HEAD_AFTER),
    ('4b mutator: upgrade timer of the changed layer', 'CvPlot.cpp',
     '''			if (GC.getImprovementInfo(eNewImprovement).getImprovementUpgrade() != NO_IMPROVEMENT && GC.getGame().getImprovementUpgradeTime(eNewImprovement) > 0)
			{
				m_bImprovementUpgradable = true;
				setImprovementUpgradeProgress(0);
				setImprovementUpgradeCache(-1);
			}
			else m_bImprovementUpgradable = false;
		}
		else m_bImprovementUpgradable = false;
''', '''			if (GC.getImprovementInfo(eNewImprovement).getImprovementUpgrade() != NO_IMPROVEMENT && GC.getGame().getImprovementUpgradeTime(eNewImprovement) > 0)
			{
				startLayerUpgradeTimer(iLayer);
			}
			else stopLayerUpgradeTimer(iLayer);
		}
		else stopLayerUpgradeTimer(iLayer);
'''),
    ('4c mutator: the member write of the changed layer + mark caches', 'CvPlot.cpp',
     '''		m_eImprovementType = eNewImprovement;
''', '''		if (iLayer == 0)
		{
			m_eImprovementType = eNewImprovement;
		}
		else
		{
			m_aeCompImprovement[iLayer - 1] = (short)eNewImprovement;
			if (eNewImprovement == NO_IMPROVEMENT)
			{
				repackComplementaryImprovements();
			}
		}
		updateLayerMarks();
'''),
    ('4d mutator: the teams that see the plot learn the changed layer', 'CvPlot.cpp',
     '''				setRevealedImprovementType((TeamTypes)iI, eNewImprovement);
''', '''				if (iLayer == 0)
				{
					setRevealedImprovementType((TeamTypes)iI, eNewImprovement);
				}
				else updateRevealedComplementaryImprovements((TeamTypes)iI);
'''),
    ('4e mutator: zobrist toggle stays on the primary until step 6', 'CvPlot.cpp',
     '''			if ((eNewImprovement == NO_IMPROVEMENT) != (eOldImprovement == NO_IMPROVEMENT))
''', '''			if (iLayer == 0 && ((eNewImprovement == NO_IMPROVEMENT) != (eOldImprovement == NO_IMPROVEMENT)))
'''),
    ('4f layer functions', 'CvPlot.cpp',
     '''

RouteTypes CvPlot::getRouteType() const
{''', PLOT_FUNCS + '''

RouteTypes CvPlot::getRouteType() const
{'''),
]

# ---------------------------------------------------------------------------------------------------------------
# Step 4: Python (CyPlot)
# ---------------------------------------------------------------------------------------------------------------
CYPLOT_FUNCS = '''
// ''' + TAG + ''': layers of a tile.  Readers; the writers are for tests and the WorldBuilder until
// the rules (step 5) exist - they do not check land use.
int CyPlot::getMaxAdditionalImprovements() const
{
	return MAX_COMPLEMENTARY_IMPROVEMENTS;
}

int CyPlot::getNumAdditionalImprovements() const
{
	return m_pPlot ? m_pPlot->getNumComplementaryImprovements() : 0;
}

int /*ImprovementTypes*/ CyPlot::getAdditionalImprovementType(int iSlot) const
{
	return (m_pPlot && iSlot >= 0 && iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS) ? m_pPlot->getImprovementInLayer(1 + iSlot) : -1;
}

int /*ImprovementTypes*/ CyPlot::getImprovementInLayer(int iLayer) const
{
	return (m_pPlot && iLayer >= 0 && iLayer < NUM_IMPROVEMENT_LAYERS) ? m_pPlot->getImprovementInLayer(iLayer) : -1;
}

int CyPlot::getLayerOfImprovement(int /*ImprovementTypes*/ eImprovement) const
{
	return m_pPlot ? m_pPlot->getLayerOf((ImprovementTypes)eImprovement) : -1;
}

bool CyPlot::hasImprovement(int /*ImprovementTypes*/ eImprovement) const
{
	return m_pPlot ? m_pPlot->hasImprovement((ImprovementTypes)eImprovement) : false;
}

bool CyPlot::hasAnyImprovement() const
{
	return m_pPlot ? m_pPlot->hasAnyImprovement() : false;
}

int /*ImprovementTypes*/ CyPlot::getRevealedPrimaryImprovementType(int /*TeamTypes*/ iTeam) const
{
	return (m_pPlot && iTeam >= 0 && iTeam < MAX_TEAMS) ? m_pPlot->getRevealedImprovementType((TeamTypes)iTeam, true) : -1;
}

int /*ImprovementTypes*/ CyPlot::getRevealedAdditionalImprovementType(int iSlot, int /*TeamTypes*/ iTeam) const
{
	return (m_pPlot && iTeam >= 0 && iTeam < MAX_TEAMS && iSlot >= 0 && iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS) ? m_pPlot->getRevealedImprovementInLayer((TeamTypes)iTeam, 1 + iSlot, true) : -1;
}

int CyPlot::getAdditionalImprovementUpgradeProgress(int iSlot) const
{
	return (m_pPlot && iSlot >= 0 && iSlot < MAX_COMPLEMENTARY_IMPROVEMENTS) ? m_pPlot->getLayerUpgradeProgress(1 + iSlot) : 0;
}

int CyPlot::getLandUseMarks() const
{
	return m_pPlot ? (int)m_pPlot->getLayerMarks() : 0;
}

int CyPlot::getLandUseRefusals() const
{
	return m_pPlot ? (int)m_pPlot->getLayerRefusals() : 0;
}

bool CyPlot::setAdditionalImprovementType(int /*ImprovementTypes*/ eImprovement)
{
	if (m_pPlot == NULL || eImprovement < 0 || eImprovement >= GC.getNumImprovementInfos() || !GC.getImprovementInfo((ImprovementTypes)eImprovement).isSecondaryLayer())
	{
		return false;
	}
	return m_pPlot->placeImprovement((ImprovementTypes)eImprovement);
}

bool CyPlot::removeAdditionalImprovementType(int /*ImprovementTypes*/ eImprovement)
{
	if (m_pPlot == NULL || m_pPlot->getLayerOf((ImprovementTypes)eImprovement) < 1)
	{
		return false;
	}
	return m_pPlot->removeImprovement((ImprovementTypes)eImprovement);
}

void CyPlot::clearImprovements()
{
	if (m_pPlot) m_pPlot->clearImprovements();
}

bool CyPlot::changeImprovementInLayer(int iLayer, int /*ImprovementTypes*/ eImprovement)
{
	if (m_pPlot == NULL || iLayer < 0 || iLayer >= NUM_IMPROVEMENT_LAYERS || eImprovement < -1 || eImprovement >= GC.getNumImprovementInfos())
	{
		return false;
	}
	const int iHeld = m_pPlot->getLayerOf((ImprovementTypes)eImprovement);
	if (eImprovement != -1 && iHeld >= 0 && iHeld != iLayer)
	{
		return false; // a type is at most once on a tile
	}
	m_pPlot->changeImprovementInLayer(iLayer, (ImprovementTypes)eImprovement);
	return true;
}
'''

STEP4PY = [
    ('4g CyPlot.h: layer functions', 'CyPlot.h',
     '''	int /*ImprovementTypes*/ getImprovementType() const;
''', '''	int /*ImprovementTypes*/ getImprovementType() const;
	// ''' + TAG + ''': layers of a tile
	int getMaxAdditionalImprovements() const;
	int getNumAdditionalImprovements() const;
	int /*ImprovementTypes*/ getAdditionalImprovementType(int iSlot) const;
	int /*ImprovementTypes*/ getImprovementInLayer(int iLayer) const;
	int getLayerOfImprovement(int /*ImprovementTypes*/ eImprovement) const;
	bool hasImprovement(int /*ImprovementTypes*/ eImprovement) const;
	bool hasAnyImprovement() const;
	int /*ImprovementTypes*/ getRevealedPrimaryImprovementType(int /*TeamTypes*/ iTeam) const;
	int /*ImprovementTypes*/ getRevealedAdditionalImprovementType(int iSlot, int /*TeamTypes*/ iTeam) const;
	int getAdditionalImprovementUpgradeProgress(int iSlot) const;
	int getLandUseMarks() const;
	int getLandUseRefusals() const;
	bool setAdditionalImprovementType(int /*ImprovementTypes*/ eImprovement);
	bool removeAdditionalImprovementType(int /*ImprovementTypes*/ eImprovement);
	void clearImprovements();
	bool changeImprovementInLayer(int iLayer, int /*ImprovementTypes*/ eImprovement);
'''),
    ('4h0 CyPlot.cpp: CvImprovementInfo for isSecondaryLayer', 'CyPlot.cpp',
     '''#include "CvPlot.h"
#include "CyArea.h"
''', '''#include "CvPlot.h"
#include "CvImprovementInfo.h" // ''' + TAG + '''
#include "CyArea.h"
'''),
    ('4h CyPlot.cpp: layer functions', 'CyPlot.cpp',
     '''int /*ImprovementTypes*/ CyPlot::getImprovementType() const
{
	return m_pPlot ? m_pPlot->getImprovementType() : -1;
}
''', '''int /*ImprovementTypes*/ CyPlot::getImprovementType() const
{
	return m_pPlot ? m_pPlot->getImprovementType() : -1;
}
''' + CYPLOT_FUNCS),
    ('4i Python bindings of the layer functions', 'CvPythonPlotLoader.cpp',
     '''		.def("getImprovementType", &CyPlot::getImprovementType, "int ()")
''', '''		.def("getImprovementType", &CyPlot::getImprovementType, "int ()")
		// ''' + TAG + ''': layers of a tile (slot = complementary place 0 .. getMaxAdditionalImprovements() - 1)
		.def("getMaxAdditionalImprovements", &CyPlot::getMaxAdditionalImprovements, "int () - complementary places per tile")
		.def("getNumAdditionalImprovements", &CyPlot::getNumAdditionalImprovements, "int () - occupied complementary places")
		.def("getAdditionalImprovementType", &CyPlot::getAdditionalImprovementType, "int (int iSlot) - improvement in a complementary place, -1 if empty")
		.def("getImprovementInLayer", &CyPlot::getImprovementInLayer, "int (int iLayer) - 0 = primary (getImprovementType), 1.. = complementary places")
		.def("getLayerOfImprovement", &CyPlot::getLayerOfImprovement, "int (int eImprovement) - its layer on this tile, -1 if absent")
		.def("hasImprovement", &CyPlot::hasImprovement, "bool (int eImprovement) - on any layer")
		.def("hasAnyImprovement", &CyPlot::hasAnyImprovement, "bool () - primary or a complementary place occupied")
		.def("getRevealedPrimaryImprovementType", &CyPlot::getRevealedPrimaryImprovementType, "int (int iTeam) - the primary as the team remembers it (debug mode: the truth)")
		.def("getRevealedAdditionalImprovementType", &CyPlot::getRevealedAdditionalImprovementType, "int (int iSlot, int iTeam) - a complementary place as the team remembers it (debug mode: the truth)")
		.def("getAdditionalImprovementUpgradeProgress", &CyPlot::getAdditionalImprovementUpgradeProgress, "int (int iSlot)")
		.def("getLandUseMarks", &CyPlot::getLandUseMarks, "int () - OR of the land-use marks of all layers")
		.def("getLandUseRefusals", &CyPlot::getLandUseRefusals, "int () - OR of the refused land-use marks of all layers")
		.def("setAdditionalImprovementType", &CyPlot::setAdditionalImprovementType, "bool (int eImprovement) - a complementary type: replaces its family member in place, else the first free place (no land-use test yet)")
		.def("removeAdditionalImprovementType", &CyPlot::removeAdditionalImprovementType, "bool (int eImprovement) - empties the complementary place holding it")
		.def("clearImprovements", &CyPlot::clearImprovements, "void () - every layer, newest first")
		.def("changeImprovementInLayer", &CyPlot::changeImprovementInLayer, "bool (int iLayer, int eImprovement) - TEST / DEBUG: any type into a layer, no rules")
'''),
]

PATCHES = STEP1 + STEP2 + STEP34 + STEP4PY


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
