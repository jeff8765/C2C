# -*- coding: utf-8 -*-
"""Applies the Horizons performance patches to the engine source in engine\\c2c\\Sources (v44.BETA.8419).

    python apply_perf_patches.py            apply (each patch is applied only if its 'before' text is found once)
    python apply_perf_patches.py --check    report which patches are applied / applicable

The source tree is a git checkout, so `git -C c2c diff` shows exactly what changed and `git -C c2c checkout Sources`
undoes everything.  Nothing here touches the installed game; building and installing the DLL is a separate step.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = []


def P(name, path, before, after):
    PATCHES.append((name, path, before, after))


# ---------------------------------------------------------------------------------------------------------------------
# 1. Vicinity bonuses: per bonus, look only at the buildings that can provide it (was: every building info).
P('providers table', 'CvCity.cpp', '''static bool bonusAvailableFromBuildings(BonusTypes eBonus)
{
	PROFILE_EXTRA_FUNC();
	static bool* bBonusAvailability = NULL;

	FASSERT_BOUNDS(0, GC.getNumBonusInfos(), eBonus);

	if (bBonusAvailability == NULL)
	{
		CvXMLLoadUtility::InitList<bool>(&bBonusAvailability, GC.getNumBonusInfos(), false);

		for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)
		{
			foreach_(const CvBuildingInfo* pBuilding, GC.getBuildingInfos())
			{
				if (pBuilding->getFreeBonuses().hasValue((BonusTypes)iI))
				{
					bBonusAvailability[iI] = true;
					break;
				}
			}
		}
	}

	return bBonusAvailability[eBonus];
}
''', '''// Horizons performance patch (2026-11): for every bonus, the buildings that can provide it as a free bonus.
// Built once on first use (the same lifetime as the availability table it replaces).  The old code scanned ALL
// building infos for every bonus, in every city, every turn; on a 160-city empire that scan was the largest single
// cost of the turn.  Checking only the few providers gives exactly the same answer.
static const std::vector<BuildingTypes>& buildingsProvidingBonus(BonusTypes eBonus)
{
	PROFILE_EXTRA_FUNC();
	static std::vector< std::vector<BuildingTypes> >* pProviders = NULL;

	FASSERT_BOUNDS(0, GC.getNumBonusInfos(), eBonus);

	if (pProviders == NULL)
	{
		pProviders = new std::vector< std::vector<BuildingTypes> >(GC.getNumBonusInfos());

		for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)
		{
			const IDValueMap<BonusTypes, int>& freeBonuses = GC.getBuildingInfo((BuildingTypes)iI).getFreeBonuses();

			for (IDValueMap<BonusTypes, int>::const_iterator it = freeBonuses.begin(); it != freeBonuses.end(); ++it)
			{
				if (it->first >= 0 && it->first < GC.getNumBonusInfos())
				{
					(*pProviders)[it->first].push_back((BuildingTypes)iI);
				}
			}
		}
	}

	return (*pProviders)[eBonus];
}
''')

P('hasVicinityBonus loop', 'CvCity.cpp', '''		if (!bResult && bonusAvailableFromBuildings(eBonus))
		{
			for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)
			{
				if (GC.getBuildingInfo((BuildingTypes)iI).getFreeBonuses().hasValue(eBonus) && isActiveBuilding((BuildingTypes)iI))
				{
					bResult = true;
					break;
				}
			}
		}
''', '''		if (!bResult)
		{
			const std::vector<BuildingTypes>& providers = buildingsProvidingBonus(eBonus);

			for (size_t iI = 0; iI < providers.size(); iI++)
			{
				if (isActiveBuilding(providers[iI]))
				{
					bResult = true;
					break;
				}
			}
		}
''')

P('hasRawVicinityBonus loop + one-pass cache', 'CvCity.cpp', '''	if (!bResult && bonusAvailableFromBuildings(eBonus))
	{
		for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)
		{
			if (GC.getBuildingInfo((BuildingTypes)iI).getFreeBonuses().hasValue(eBonus) && isActiveBuilding((BuildingTypes)iI))
			{
				bResult = true;
				break;
			}
		}
	}

	if (!GC.getGame().isMPOption(MPOPTION_SIMULTANEOUS_TURNS))
	{
		m_pabHasRawVicinityBonus[eBonus] = bResult;
		m_pabHasRawVicinityBonusCached[eBonus] = true;
	}

	return bResult;
}
''', '''	if (!bResult)
	{
		const std::vector<BuildingTypes>& providers = buildingsProvidingBonus(eBonus);

		for (size_t iI = 0; iI < providers.size(); iI++)
		{
			if (isActiveBuilding(providers[iI]))
			{
				bResult = true;
				break;
			}
		}
	}

	if (!GC.getGame().isMPOption(MPOPTION_SIMULTANEOUS_TURNS))
	{
		m_pabHasRawVicinityBonus[eBonus] = bResult;
		m_pabHasRawVicinityBonusCached[eBonus] = true;
	}

	return bResult;
}

// Horizons performance patch (2026-11): fill the raw-vicinity cache for EVERY bonus with one pass over the plots of
// the city, instead of one pass per bonus (about 900 bonuses, every city, every turn).  Entries that are already
// cached are left alone; the others get exactly the value hasRawVicinityBonus() would compute.
void CvCity::cacheAllRawVicinityBonuses() const
{
	PROFILE_FUNC();

	if (GC.getGame().isMPOption(MPOPTION_SIMULTANEOUS_TURNS))
	{
		return; // hasRawVicinityBonus() does not cache in that mode
	}
	const int iNumBonuses = GC.getNumBonusInfos();

	if (m_pabHasRawVicinityBonusCached == NULL)
	{
		m_pabHasRawVicinityBonusCached = new bool[iNumBonuses];
		SAFE_DELETE_ARRAY(m_pabHasRawVicinityBonus);
		m_pabHasRawVicinityBonus = new bool[iNumBonuses];

		for (int iI = 0; iI < iNumBonuses; iI++)
		{
			m_pabHasRawVicinityBonusCached[iI] = false;
		}
	}
	std::vector<char> found(iNumBonuses, 0);

	const BonusTypes eCityBonus = plot()->getBonusType();
	if (eCityBonus > NO_BONUS && eCityBonus < iNumBonuses)
	{
		found[eCityBonus] = 1;
	}
	for (int iI = 0; iI < getNumCityPlots(); iI++)
	{
		const CvPlot* pLoopPlot = plotCity(getX(), getY(), iI);

		if (pLoopPlot != NULL && pLoopPlot->getOwner() == getOwner())
		{
			const BonusTypes eLoopBonus = pLoopPlot->getBonusType();

			if (eLoopBonus > NO_BONUS && eLoopBonus < iNumBonuses)
			{
				found[eLoopBonus] = 1;
			}
		}
	}
	for (int iI = 0; iI < iNumBonuses; iI++)
	{
		if (m_pabHasRawVicinityBonusCached[iI])
		{
			continue;
		}
		bool bResult = (found[iI] != 0);

		if (!bResult)
		{
			const std::vector<BuildingTypes>& providers = buildingsProvidingBonus((BonusTypes)iI);

			for (size_t iJ = 0; iJ < providers.size(); iJ++)
			{
				if (isActiveBuilding(providers[iJ]))
				{
					bResult = true;
					break;
				}
			}
		}
		m_pabHasRawVicinityBonus[iI] = bResult;
		m_pabHasRawVicinityBonusCached[iI] = true;
	}
}
''')

P('doTurn uses the one-pass cache', 'CvCity.cpp', '''	for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)
	{
		m_pabHadVicinityBonus[iI] = hasVicinityBonus((BonusTypes)iI);
		m_pabHadRawVicinityBonus[iI] = hasRawVicinityBonus((BonusTypes)iI);
	}
''', '''	cacheAllRawVicinityBonuses(); // Horizons performance patch: one pass over the plots for all bonuses

	for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)
	{
		m_pabHadVicinityBonus[iI] = hasVicinityBonus((BonusTypes)iI);
		m_pabHadRawVicinityBonus[iI] = hasRawVicinityBonus((BonusTypes)iI);
	}
''')

P('declaration', 'CvCity.h', '''	void clearRawVicinityBonusCache(BonusTypes eBonus);
''', '''	void clearRawVicinityBonusCache(BonusTypes eBonus);
	void cacheAllRawVicinityBonuses() const; // Horizons performance patch
''')

# ---------------------------------------------------------------------------------------------------------------------
# 2. Resource consumption is only read by the Resource Depletion option: do not recompute it without that option.
P('resource consumption gate', 'CvPlayer.cpp', '''	//Clear the cache each turn.
	recalculateAllResourceConsumption();
''', '''	// Horizons performance patch (2026-11): the consumption figures are read in exactly one place, the bonus depletion
	// roll (CvPlot::doBonusDepletion), which only runs with the Resource Depletion option.  Without that option this
	// recalculation (every bonus x every city x every building, every turn) was pure overhead - about a fifth of the
	// turn time of a 160-city empire.
	if (GC.getGame().isModderGameOption(MODDERGAMEOPTION_RESOURCE_DEPLETION))
	{
		recalculateAllResourceConsumption();
	}
''')

# ---------------------------------------------------------------------------------------------------------------------
# 3. Global defines that were looked up by name (a string hash) inside hot loops: use the engine's cached form.
P('cached defines list', 'GlobalDefines.h', '''	DO(int, HISTORICAL_ACCURATE_ERA_RANGE_FUTURE_END) \\
	DO_FOR_EACH_EXPOSED_INT_GLOBAL_DEFINE(DO)
''', '''	DO(int, HISTORICAL_ACCURATE_ERA_RANGE_FUTURE_END) \\
	DO(int, UPKEEP_POPULATION_OFFSET) /* Horizons performance patch: these three were string lookups in hot loops */ \\
	DO(int, UPKEEP_CITY_OFFSET) \\
	DO(int, ROUTES_UPGRADE) \\
	DO_FOR_EACH_EXPOSED_INT_GLOBAL_DEFINE(DO)
''')

P('civic upkeep: cached population offset', 'CvPlayer.cpp', 'GC.getDefineINT("UPKEEP_POPULATION_OFFSET")', 'GC.getUPKEEP_POPULATION_OFFSET()')
P('civic upkeep: cached city offset', 'CvPlayer.cpp', 'GC.getDefineINT("UPKEEP_CITY_OFFSET")', 'GC.getUPKEEP_CITY_OFFSET()')
P('build cost: cached ROUTES_UPGRADE', 'CvPlayer.cpp', 'GC.getDefineINT("ROUTES_UPGRADE")', 'GC.getROUTES_UPGRADE()')
P('plot: cached ROUTES_UPGRADE', 'CvPlot.cpp', 'GC.getDefineINT("ROUTES_UPGRADE")', 'GC.getROUTES_UPGRADE()')

# ---------------------------------------------------------------------------------------------------------------------
# 4. Specialist happiness / health from techs: skip specialist types the city does not employ (0 x anything = 0).
#    These two loops (39 specialist types x 944 techs) run on every single citizen reassignment.
P('specialist tech happiness: skip unused types', 'CvCity.cpp', '''		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);;
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
''', '''		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);;
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
''')
P('specialist tech health: skip unused types', 'CvCity.cpp', '''		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
''', '''		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
''')

for name, path, before, after in PATCHES:
    full = os.path.join(SRC, path)
    t = io.open(full, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in t else '\n'
    b = before.replace('\n', nl)
    a = after.replace('\n', nl)
    if a in t:
        print('applied already : %s (%s)' % (name, path))
        continue
    n = t.count(b)
    if n != 1:
        print('NOT APPLICABLE  : %s (%s) - "before" text found %d times' % (name, path, n))
        continue
    if CHECK:
        print('applicable      : %s (%s)' % (name, path))
        continue
    io.open(full, 'w', encoding='latin-1', newline='').write(t.replace(b, a))
    print('applied         : %s (%s)' % (name, path))
