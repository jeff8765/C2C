# -*- coding: utf-8 -*-
"""Round 2 of the Horizons performance patches for the engine source in engine\\c2c\\Sources (v44.BETA.8419).
Apply after apply_perf_patches.py.

    python apply_perf_patches2.py            apply (each patch only if its 'before' text is found exactly once)
    python apply_perf_patches2.py --check    report which patches are applied / applicable

Every patch only skips work that cannot change the result (the reasoning is in the comment each one adds to the
source).  They come from a profile of the round-1 DLL on a 161-city late game (bench\\out\\prof_rebuilt\\profile.txt).
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

PATCHES = []


def P(name, path, before, after):
    PATCHES.append((name, path, before, after))


# ---------------------------------------------------------------------------------------------------------------------
# 1. Building commerce of a city: sum over the buildings the city has (was: every building info, for each of the four
#    commerce types, on every change of a resource count).
P('building commerce over own buildings', 'CvCity.cpp', '''			for (int iJ = 0; iJ < GC.getNumBuildingInfos(); iJ++)
			{
				iNewBuildingCommerce += getBuildingCommerceByBuilding(eType, (BuildingTypes)iJ);
			}

			if (getBuildingCommerce(eType) != iNewBuildingCommerce)
''', '''			// Horizons performance patch (2026-11): getBuildingCommerceByBuilding() returns 0 for a building that is
			// not active, and only a building the city has can be active - so summing over the city's own buildings
			// gives the same total as summing over every building info (which this did, four times per call).
			for (std::vector<BuildingTypes>::const_iterator it = m_hasBuildings.begin(); it != m_hasBuildings.end(); ++it)
			{
				iNewBuildingCommerce += getBuildingCommerceByBuilding(eType, *it);
			}

			if (getBuildingCommerce(eType) != iNewBuildingCommerce)
''')

# ---------------------------------------------------------------------------------------------------------------------
# 2. Specialist happiness / health from technologies: visit the entries a specialist lists (was: every technology,
#    each looked up with a linear search, for every specialist type in use, on every specialist change).
P('specialist tech happiness', 'CvCity.cpp', '''void CvCity::updateExtraTechSpecialistHappiness()
{
	PROFILE_EXTRA_FUNC();
	int iRunningTotal = 0;

	for (int iI = GC.getNumSpecialistInfos() - 1; iI > -1; iI--)
	{
		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);;
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
		{
			if (GET_TEAM(getTeam()).isHasTech(static_cast<TechTypes>(iJ)))
			{
				iRunningTotal += iSpecificSpecialistCount * GC.getSpecialistInfo(eSpecialist).getTechHappiness(static_cast<TechTypes>(iJ));
			}
		}
	}
	m_iExtraTechSpecialistHappiness = iRunningTotal;
}
''', '''// Horizons performance patch (2026-11): the sum, over the technologies a team knows, of a specialist's per-technology
// values.  It visits only the entries the specialist lists (most list none) instead of asking for the value of every
// technology, each of which was a linear search of that list.  getValue() answers with the FIRST entry for a key, so
// a later duplicate of a key is skipped here as well; keys outside the technology range were never asked for.
static int sumValuesOfKnownTechs(const CvTeam& kTeam, const IDValueMap<TechTypes, int>& values)
{
	int iTotal = 0;
	const int iNumTechs = GC.getNumTechInfos();

	for (IDValueMap<TechTypes, int>::const_iterator it = values.begin(); it != values.end(); ++it)
	{
		if (it->first < 0 || it->first >= iNumTechs || !kTeam.isHasTech(it->first))
		{
			continue;
		}
		bool bFirstEntry = true;

		for (IDValueMap<TechTypes, int>::const_iterator it2 = values.begin(); it2 != it; ++it2)
		{
			if (it2->first == it->first)
			{
				bFirstEntry = false;
				break;
			}
		}
		if (bFirstEntry)
		{
			iTotal += it->second;
		}
	}
	return iTotal;
}

void CvCity::updateExtraTechSpecialistHappiness()
{
	PROFILE_EXTRA_FUNC();
	int iRunningTotal = 0;

	for (int iI = GC.getNumSpecialistInfos() - 1; iI > -1; iI--)
	{
		const SpecialistTypes eSpecialist = static_cast<SpecialistTypes>(iI);;
		const int iSpecificSpecialistCount = specialistCount(eSpecialist);

		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		iRunningTotal += iSpecificSpecialistCount * sumValuesOfKnownTechs(GET_TEAM(getTeam()), GC.getSpecialistInfo(eSpecialist).getTechHappinessTypes());
	}
	m_iExtraTechSpecialistHappiness = iRunningTotal;
}
''')

P('specialist tech health', 'CvCity.cpp', '''		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		for (int iJ = GC.getNumTechInfos() - 1; iJ > -1; iJ--)
		{
			if (GET_TEAM(getTeam()).isHasTech(static_cast<TechTypes>(iJ)))
			{
				iRunningTotal += iSpecificSpecialistCount * GC.getSpecialistInfo(eSpecialist).getTechHealth(static_cast<TechTypes>(iJ));
			}
		}
	}
	m_iExtraTechSpecialistHealth = iRunningTotal;
''', '''		if (iSpecificSpecialistCount == 0)
		{
			continue; // Horizons performance patch: nothing to add for a specialist type the city does not employ
		}
		iRunningTotal += iSpecificSpecialistCount * sumValuesOfKnownTechs(GET_TEAM(getTeam()), GC.getSpecialistInfo(eSpecialist).getTechHealthTypes());
	}
	m_iExtraTechSpecialistHealth = iRunningTotal;
''')

# ---------------------------------------------------------------------------------------------------------------------
# 3. Minted commerce: ask for the minted percent first.
P('minted commerce', 'CvCity.cpp', '''	for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)
	{
		int iBonusCount = getNumBonuses((BonusTypes)iI);
		if (iBonusCount != 0)
		{
			iCommerceTimes100 += iBonusCount * GET_PLAYER(getOwner()).getBonusMintedPercent((BonusTypes)iI);
		}
	}
	return iCommerceTimes100;
''', '''	const CvPlayer& kOwner = GET_PLAYER(getOwner());

	for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)
	{
		// Horizons performance patch (2026-11): the minted percent is 0 for nearly every bonus, and then the product
		// is 0 whatever the bonus count is - so ask for the percent first and count the bonus only when it matters.
		const int iMintedPercent = kOwner.getBonusMintedPercent((BonusTypes)iI);

		if (iMintedPercent != 0)
		{
			const int iBonusCount = getNumBonuses((BonusTypes)iI);
			if (iBonusCount != 0)
			{
				iCommerceTimes100 += iBonusCount * iMintedPercent;
			}
		}
	}
	return iCommerceTimes100;
''')

# ---------------------------------------------------------------------------------------------------------------------
# 4. Civic anger in unhappyLevel(): visit the civic the owner runs in each civic option (was: every civic info).
P('civic anger', 'CvCity.cpp', '''	for (int iI = 0; iI < GC.getNumCivicInfos(); iI++)
	{
		iAngerPercent += GET_PLAYER(getOwner()).getCivicPercentAnger((CivicTypes)iI);
	}

	iUnhappiness = ((iAngerPercent * (getPopulation() + iExtra)) / GC.getPERCENT_ANGER_DIVISOR());
''', '''	// Horizons performance patch (2026-11): getCivicPercentAnger() is 0 unless the civic is the one the owner runs in
	// its own civic option, so only those civics are visited (was: every civic info, on every call).
	for (int iI = 0; iI < GC.getNumCivicOptionInfos(); iI++)
	{
		const CivicTypes eCivic = GET_PLAYER(getOwner()).getCivics((CivicOptionTypes)iI);

		if (eCivic != NO_CIVIC && GC.getCivicInfo(eCivic).getCivicOptionType() == iI)
		{
			iAngerPercent += GET_PLAYER(getOwner()).getCivicPercentAnger(eCivic);
		}
	}

	iUnhappiness = ((iAngerPercent * (getPopulation() + iExtra)) / GC.getPERCENT_ANGER_DIVISOR());
''')

# ---------------------------------------------------------------------------------------------------------------------
# 5. Choosing what to build: membership test of a std::set with find() (was: a linear scan of the set for every
#    building info, for every building that enables others).
P('set lookup in CalculateAllBuildingValues', 'CvCityAI.cpp',
  '''					if (algo::none_of_equal(buildingsToCalculate, eType) && !hasBuilding(eType))
''', '''					// Horizons performance patch (2026-11): the same test, with the cheap array lookup first and the
					// set searched with find() instead of being scanned from end to end.
					if (!hasBuilding(eType) && buildingsToCalculate.find(eType) == buildingsToCalculate.end())
''')

# ---------------------------------------------------------------------------------------------------------------------
# 6. Global defines that were looked up by name (string hash) in hot paths now use the cached copy, which
#    cvInternalGlobals::cacheGlobals() refreshes on every change of a define.
P('cached defines list 2', 'GlobalDefines.h', '''	DO(int, ROUTES_UPGRADE) \\
''', '''	DO(int, ROUTES_UPGRADE) \\
	DO(int, BASE_CITY_GROWTH_THRESHOLD) /* Horizons performance patch, round 2: more string lookups in hot paths */ \\
	DO(int, CITY_GROWTH_MULTIPLIER) \\
	DO(int, GOlDEN_AGE_PERCENT_LESS_FOOD_FOR_GROWTH) \\
	DO(int, SAFE_PROFIT_MARGIN_BASE_PERCENT) \\
	DO(int, INITIAL_FREE_OUTSIDE_UNITS) \\
	DO(int, INITIAL_OUTSIDE_UNIT_GOLD_PERCENT) \\
	DO(int, EXTRA_YIELD) \\
	DO(int, PEAK_BUILD_TIME_MODIFIER) \\
	DO(int, BASE_RESEARCH_RATE) \\
''')

P('growth threshold 1', 'CvPlayer.cpp', '''	int iThreshold = GC.getDefineINT("BASE_CITY_GROWTH_THRESHOLD");
''', '''	int iThreshold = GC.getBASE_CITY_GROWTH_THRESHOLD();
''')
P('growth threshold 2', 'CvPlayer.cpp', '''		iThreshold += (iPopulation - 1) * GC.getDefineINT("CITY_GROWTH_MULTIPLIER");
''', '''		iThreshold += (iPopulation - 1) * GC.getCITY_GROWTH_MULTIPLIER();
''')
P('growth threshold 3', 'CvPlayer.cpp', '''		iThreshold = getModifiedIntValue(iThreshold, GC.getDefineINT("GOlDEN_AGE_PERCENT_LESS_FOOD_FOR_GROWTH"));
''', '''		iThreshold = getModifiedIntValue(iThreshold, GC.getGOlDEN_AGE_PERCENT_LESS_FOOD_FOR_GROWTH());
''')
P('unit supply 1', 'CvPlayer.cpp', '''	iPaidUnits = std::max(0, getNumOutsideUnits() - GC.getDefineINT("INITIAL_FREE_OUTSIDE_UNITS"));
''', '''	iPaidUnits = std::max(0, getNumOutsideUnits() - GC.getINITIAL_FREE_OUTSIDE_UNITS());
''')
P('unit supply 2', 'CvPlayer.cpp', '''	iBaseSupplyCost = iPaidUnits * GC.getDefineINT("INITIAL_OUTSIDE_UNIT_GOLD_PERCENT");
''', '''	iBaseSupplyCost = iPaidUnits * GC.getINITIAL_OUTSIDE_UNIT_GOLD_PERCENT();
''')
P('base research rate 1', 'CvPlayer.cpp', '''			return GC.getDefineINT("BASE_RESEARCH_RATE") + getCommerceRate(COMMERCE_RESEARCH);
''', '''			return GC.getBASE_RESEARCH_RATE() + getCommerceRate(COMMERCE_RESEARCH);
''')
P('base research rate 2', 'CvPlayer.cpp', '''		GC.getDefineINT("BASE_RESEARCH_RATE")
		+
''', '''		GC.getBASE_RESEARCH_RATE()
		+
''')
P('building production percent', 'CvPlayer.cpp', '''	iModifier = GC.getDefineINT("BUILDING_PRODUCTION_PERCENT");
''', '''	iModifier = GC.getBUILDING_PRODUCTION_PERCENT();
''')
P('safe funding', 'CvPlayerAI.cpp', '''	short iSafePercent = GC.getDefineINT("SAFE_PROFIT_MARGIN_BASE_PERCENT");
''', '''	short iSafePercent = GC.getSAFE_PROFIT_MARGIN_BASE_PERCENT();
''')
P('extra yield 1', 'CvPlot.cpp', '''			iYield += GC.getDefineINT("EXTRA_YIELD");
''', '''			iYield += GC.getEXTRA_YIELD();
''')
P('extra yield 2', 'CvPlot.cpp', '''			iYield -= GC.getDefineINT("EXTRA_YIELD");
''', '''			iYield -= GC.getEXTRA_YIELD();
''')
P('extra yield 3', 'CvPlot.cpp', '''		iMaxYield += GC.getDefineINT("EXTRA_YIELD");
''', '''		iMaxYield += GC.getEXTRA_YIELD();
''')
P('peak build time', 'CvPlot.cpp', '''		iTime *= std::max(0, (GC.getDefineINT("PEAK_BUILD_TIME_MODIFIER") + 100));
''', '''		iTime *= std::max(0, (GC.getPEAK_BUILD_TIME_MODIFIER() + 100));
''')
P('fortify turns 1', 'CvUnit.cpp', '''	return range(getFortifyTurns(), 0, GC.getDefineINT("MAX_FORTIFY_TURNS")) * GC.getFORTIFY_MODIFIER_PER_TURN();
''', '''	return range(getFortifyTurns(), 0, GC.getMAX_FORTIFY_TURNS()) * GC.getFORTIFY_MODIFIER_PER_TURN();
''')
P('fortify turns 2', 'CvUnit.cpp', '''	const int iMaxFortify = GC.getDefineINT("MAX_FORTIFY_TURNS");
''', '''	const int iMaxFortify = GC.getMAX_FORTIFY_TURNS();
''')
P('combat damage', 'CvUnit.cpp', '''	iOurDamage = std::max(1, ((GC.getDefineINT("COMBAT_DAMAGE") * (iTheirFirepower + iStrengthFactor)) / (iOurFirepower + iStrengthFactor)));
	iTheirDamage = std::max(1, ((GC.getDefineINT("COMBAT_DAMAGE") * (iOurFirepower + iStrengthFactor)) / (iTheirFirepower + iStrengthFactor)));
''', '''	iOurDamage = std::max(1, ((GC.getCOMBAT_DAMAGE() * (iTheirFirepower + iStrengthFactor)) / (iOurFirepower + iStrengthFactor)));
	iTheirDamage = std::max(1, ((GC.getCOMBAT_DAMAGE() * (iOurFirepower + iStrengthFactor)) / (iTheirFirepower + iStrengthFactor)));
''')
P('combat die sides', 'CvGameCoreUtils.cpp', '''	const float P_A = ((float)iAttackerOdds) / GC.getDefineINT("COMBAT_DIE_SIDES");
	const float P_D = ((float)iDefenderOdds) / GC.getDefineINT("COMBAT_DIE_SIDES");
''', '''	const float P_A = ((float)iAttackerOdds) / GC.getCOMBAT_DIE_SIDES();
	const float P_D = ((float)iDefenderOdds) / GC.getCOMBAT_DIE_SIDES();
''')
P('xp to level', 'CvGameCoreUtils.cpp', '''		iThreshold *= GC.getDefineINT("MORE_XP_TO_LEVEL_MODIFIER");
''', '''		iThreshold *= GC.getMORE_XP_TO_LEVEL_MODIFIER();
''')


def main():
    bad = 0
    texts = {}
    for name, path, before, after in PATCHES:
        full = os.path.join(SRC, path)
        if path not in texts:
            raw = io.open(full, encoding='latin-1', newline='').read()
            texts[path] = [raw, '\r\n' if '\r\n' in raw else '\n', False]
        t, nl, _ = texts[path]
        b = before.replace('\n', nl)
        a = after.replace('\n', nl)
        if t.count(a) == 1 and t.count(b) == 0:
            print('applied already : %s (%s)' % (name, path))
            continue
        # a patch whose 'after' text contains its 'before' text (an insertion) is "applied" when 'after' is present
        if a in t and b in a:
            print('applied already : %s (%s)' % (name, path))
            continue
        n = t.count(b)
        if n != 1:
            print('!!! NOT APPLICABLE: %s (%s): before-text found %d times' % (name, path, n))
            bad += 1
            continue
        if CHECK:
            print('applicable      : %s (%s)' % (name, path))
        else:
            texts[path][0] = t.replace(b, a)
            texts[path][2] = True
            print('applied         : %s (%s)' % (name, path))
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not CHECK:
        for path, (t, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(SRC, path), 'w', encoding='latin-1', newline='').write(t)
                print('wrote %s' % path)


if __name__ == '__main__':
    main()
