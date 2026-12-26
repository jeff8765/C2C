# -*- coding: utf-8 -*-
"""Round 6 of the Horizons engine patches for engine\\c2c\\Sources (v44.BETA.8419): an "Automate Tour" order for the
travelling players of the Horizons pack (round 4, batch QP).  Apply after rounds 1-5.  Not performance work.

    python apply_patches6.py            apply
    python apply_patches6.py --check    report

The user asked (2026-11-12): "could you add an automate function to the touring groups?"

1. A new automation type AUTOMATE_PERFORM (appended after AUTOMATE_SHADOW, so every saved automation keeps its number).
   Its button comes from the module file Modules\\Horizons\\Horizons_QP_CIV4AutomateInfos.xml (appended after the 19
   core AutomateInfos, so its index equals the enum value, as CvDLLWidgetData requires).  The type name is not in the
   core GlobalTypes.xml; the DLL registers the name itself right after it reads that list, so no core XML is edited.
2. CvUnit::canAutomate: offered to a unit whose UnitInfo has an <Action> with MISSION_HZ_PERFORM (the nine troupes).
   Without the Horizons pack the mission does not exist and the button never shows.
3. CvUnitAI::AI_performAutomated: each turn the group looks for the city where the troupe's show is worth most and
   possible now (the show's own Python isPossible decides: one show per city at a time, no disorder / occupation, no
   NPC city, no city of a civilization at war), travels there and performs; when nothing is possible it waits in a
   city.  Own cities first (more for cities without resident players, unhappy cities and young cities); a foreign
   city counts when its ruler can still be won over (+1 attitude), and for its ticket money only at a low value.
   Units of the group without the action (an escort) travel along.  Human automation only: the AI never automates a
   unit, so AI play and existing saves without automated troupes are unchanged.
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'c2c', 'Sources')
CHECK = '--check' in sys.argv

AI_FUNCTION = r'''
// Horizons round 6 (2026-11): "Automate Tour" for the travelling players of the Horizons pack (AUTOMATE_PERFORM).
namespace
{
	struct HzTourCandidate
	{
		int iEstimate;			// value / (1 + plot distance in turns of straight movement): order of examination
		int iValue;				// worth of a show there
		int iOrder;				// order of discovery: a deterministic tie-break
		const CvCity* pCity;
	};

	bool hzTourBefore(const HzTourCandidate& a, const HzTourCandidate& b)
	{
		if (a.iEstimate != b.iEstimate)
		{
			return a.iEstimate > b.iEstimate;
		}
		return a.iOrder < b.iOrder;
	}

	bool hzTourScoreBefore(const std::pair<int, CvPlot*>& a, const std::pair<int, CvPlot*>& b)
	{
		return a.first < b.first;	// stable sort: equal scores keep the order in which the cities were examined
	}

	// Perform when the group stands on the target, otherwise set off for it (the whole way in one order; the order is
	// dropped by the engine when danger blocks the way, and the group then chooses again).
	bool hzTourGo(CvSelectionGroup* pGroup, CvPlot* pHere, CvPlot* pTarget, MissionTypes eMission, int iFlags)
	{
		if (pHere == pTarget)
		{
			return pGroup->pushMissionInternal(eMission);
		}
		if (!pGroup->generatePath(pHere, pTarget, iFlags, false, NULL, 40))
		{
			return false;
		}
		return pGroup->pushMissionInternal(MISSION_MOVE_TO, pTarget->getX(), pTarget->getY(), iFlags, false, false, MISSIONAI_GREAT_WORK, pTarget);
	}
}

// The group looks for the city where its troupe's Perform action (MISSION_HZ_PERFORM) is worth most, travels there and
// performs.  Whether a show is possible in a city is decided by the action's own rules (its Python isPossible: one show
// per city at a time, no city in disorder or under occupation, no NPC city, no city of a civilization at war with us).
// Own cities come first; a foreign city counts when its ruler can still be won over (the attitude bonus of a show
// abroad), and for its ticket money only at a low value.  A target, once chosen, is kept while a show there is still
// possible; no two automated troupe groups head for the same city.  A group of several troupes stays together and
// stages one show per city; units without the action (an escort) travel along.  When no city can host a show the group
// waits in a city.  Every decision is written to HorizonsTour.log (only when the game's logging is switched on).
void CvUnitAI::AI_performAutomated()
{
	PROFILE_FUNC();

	const MissionTypes eMission = (MissionTypes)GC.getInfoTypeForString("MISSION_HZ_PERFORM", true);
	CvUnit* pTroupe = NULL;
	const CvOutcomeList* pOutcomes = NULL;
	if (eMission > NO_MISSION)
	{
		foreach_(CvUnit* pLoopUnit, getGroup()->units())
		{
			pOutcomes = pLoopUnit->getUnitInfo().getActionOutcomeListByMission(eMission);
			if (pOutcomes != NULL)
			{
				pTroupe = pLoopUnit;
				break;
			}
		}
	}
	if (pTroupe == NULL)
	{
		// no troupe left in the group (or the Horizons pack was removed): hand the group back to the player
		getGroup()->setAutomateType(NO_AUTOMATE);
		return;
	}

	const PlayerTypes eOwner = getOwner();
	const CvPlayerAI& kOwner = GET_PLAYER(eOwner);
	const TeamTypes eTeam = getTeam();
	const CvTeam& kTeam = GET_TEAM(eTeam);
	CvSelectionGroup* pGroup = getGroup();
	CvPlot* pHere = plot();
	const int iTurn = GC.getGame().getGameTurn();
	const int iFlags = MOVE_NO_ENEMY_TERRITORY | MOVE_WITH_CAUTION | MOVE_AVOID_ENEMY_UNITS;

	// 0. a target chosen on an earlier turn is kept while a show there is still possible and the way is open
	CvPlot* pKept = (pGroup->AI_getMissionAIType() == MISSIONAI_GREAT_WORK) ? pGroup->AI_getMissionAIPlot() : NULL;
	pGroup->AI_setMissionAI(NO_MISSIONAI, NULL, NULL);
	if (pKept != NULL && pKept->getPlotCity() != NULL && pOutcomes->isPossibleInPlot(*pTroupe, *pKept))
	{
		if (hzTourGo(pGroup, pHere, pKept, eMission, iFlags))
		{
			logging::logMsg("HorizonsTour.log", "turn %d, unit %d at (%d,%d): keeps its target (%d,%d) - %s",
				iTurn, getID(), getX(), getY(), pKept->getX(), pKept->getY(), pHere == pKept ? "performs" : "travels on");
			return;
		}
		logging::logMsg("HorizonsTour.log", "turn %d, unit %d at (%d,%d): no way to its target (%d,%d) - chooses again",
			iTurn, getID(), getX(), getY(), pKept->getX(), pKept->getY());
	}

	// cities other automated troupe groups of ours are heading for
	std::vector<const CvPlot*> aTaken;
	foreach_(const CvSelectionGroup* pLoopGroup, kOwner.groups())
	{
		if (pLoopGroup != pGroup && pLoopGroup->getAutomateType() == AUTOMATE_PERFORM
		&& pLoopGroup->AI_getMissionAIType() == MISSIONAI_GREAT_WORK && pLoopGroup->AI_getMissionAIPlot() != NULL)
		{
			aTaken.push_back(pLoopGroup->AI_getMissionAIPlot());
		}
	}

	const int iMoves = std::max(1, pTroupe->maxMoves() / GC.getMOVE_DENOMINATOR());
	const SpecialistTypes eArtist = (SpecialistTypes)GC.getInfoTypeForString("SPECIALIST_ARTIST", true);
	const SpecialistTypes eCelebrity = (SpecialistTypes)GC.getInfoTypeForString("SPECIALIST_CELEBRITY", true);

	// 1. candidate cities with a first guess of their worth (cheap tests only; the show's own rules come in step 2)
	std::vector<HzTourCandidate> aCandidates;
	for (int iPlayer = 0; iPlayer < MAX_PC_PLAYERS; iPlayer++)
	{
		const CvPlayerAI& kHost = GET_PLAYER((PlayerTypes)iPlayer);
		if (!kHost.isAlive() || kHost.isNPC())
		{
			continue;
		}
		const bool bHome = (iPlayer == eOwner);
		int iForeignValue = 0;
		if (!bHome)
		{
			if (!kTeam.isHasMet(kHost.getTeam()) || kTeam.isAtWar(kHost.getTeam()))
			{
				continue;
			}
			// a show abroad wins the host's goodwill up to +1 (the troupes' own cap) and always brings ticket money
			iForeignValue = (kHost.AI_getAttitudeExtra(eOwner) < 1) ? 140 : 40;
		}
		foreach_(const CvCity* pCity, kHost.cities())
		{
			if (pCity->getHappinessTimer() > 0 || pCity->isDisorder())
			{
				continue; // already celebrating, or cannot host a show
			}
			if (!bHome && !pCity->isRevealed(eTeam, false))
			{
				continue;
			}
			const CvPlot* pCityPlot = pCity->plot();
			if (std::find(aTaken.begin(), aTaken.end(), pCityPlot) != aTaken.end())
			{
				continue; // another of our troupes is already on its way there
			}
			int iValue = iForeignValue;
			if (bHome)
			{
				int iResidents = 0;
				if (eArtist > NO_SPECIALIST)
				{
					iResidents += pCity->getAddedFreeSpecialistCount(eArtist);
				}
				if (eCelebrity > NO_SPECIALIST)
				{
					iResidents += pCity->getAddedFreeSpecialistCount(eCelebrity);
				}
				iValue = 100;
				iValue += 20 * std::max(0, 3 - iResidents);							// spread the resident players
				if (pCity->angryPopulation() > 0)
				{
					iValue += 50;													// the festival helps an unhappy city most
				}
				iValue += 10 * std::max(0, 4 - (int)pCity->getCultureLevel());		// a young city lights up
			}
			HzTourCandidate kCandidate;
			kCandidate.iValue = iValue;
			kCandidate.iEstimate = iValue * 100 / (1 + plotDistance(pHere->getX(), pHere->getY(), pCity->getX(), pCity->getY()) / iMoves);
			kCandidate.iOrder = (int)aCandidates.size();
			kCandidate.pCity = pCity;
			aCandidates.push_back(kCandidate);
		}
	}
	std::sort(aCandidates.begin(), aCandidates.end(), hzTourBefore);

	// 2. the most promising cities: is a show possible there (the action's own rules), and how many turns away is it?
	std::vector<std::pair<int, CvPlot*> > aReached;	// (-score, plot): sorted, the best first
	int iAsked = 0;
	int iPossible = 0;
	for (std::vector<HzTourCandidate>::const_iterator it = aCandidates.begin(); it != aCandidates.end() && iAsked < 24 && (int)aReached.size() < 8; ++it)
	{
		CvPlot* pCityPlot = it->pCity->plot();
		iAsked++;
		if (!pOutcomes->isPossibleInPlot(*pTroupe, *pCityPlot))
		{
			continue;
		}
		iPossible++;
		int iTurns = 0;
		if (pCityPlot != pHere && !pGroup->generatePath(pHere, pCityPlot, iFlags, false, &iTurns, 40))
		{
			logging::logMsg("HorizonsTour.log", "turn %d, unit %d at (%d,%d):   no way to (%d,%d) [worth %d]",
				iTurn, getID(), getX(), getY(), pCityPlot->getX(), pCityPlot->getY(), it->iValue);
			continue;
		}
		aReached.push_back(std::make_pair(-(it->iValue * 100 / (1 + iTurns)), pCityPlot));
	}
	std::stable_sort(aReached.begin(), aReached.end(), hzTourScoreBefore);

	// 3. perform here or set off for the best city that can still be reached
	for (std::vector<std::pair<int, CvPlot*> >::const_iterator it = aReached.begin(); it != aReached.end(); ++it)
	{
		if (hzTourGo(pGroup, pHere, it->second, eMission, iFlags))
		{
			logging::logMsg("HorizonsTour.log", "turn %d, unit %d at (%d,%d): %d candidates, %d asked, %d possible, %d reachable; %s (%d,%d), score %d",
				iTurn, getID(), getX(), getY(), (int)aCandidates.size(), iAsked, iPossible, (int)aReached.size(),
				pHere == it->second ? "performs at" : "sets off for", it->second->getX(), it->second->getY(), -it->first);
			return;
		}
	}

	// 4. nothing to do now: wait in one of our cities until a show becomes possible again
	logging::logMsg("HorizonsTour.log", "turn %d, unit %d at (%d,%d): %d candidates, %d asked, %d possible, %d reachable; waits",
		iTurn, getID(), getX(), getY(), (int)aCandidates.size(), iAsked, iPossible, (int)aReached.size());
	if (pHere->getPlotCity() == NULL || pHere->getOwner() != eOwner)
	{
		if (AI_retreatToCity())
		{
			return;
		}
	}
	pGroup->pushMission(MISSION_SKIP);
}

'''

PATCHES = [
    ('enum: AUTOMATE_PERFORM after AUTOMATE_SHADOW', 'CvEnums.h',
     '''	AUTOMATE_SHADOW,
''', '''	AUTOMATE_SHADOW,
	AUTOMATE_PERFORM, // Horizons round 6 (2026-11): travelling players tour by themselves (Horizons_QP_CIV4AutomateInfos.xml)
'''),
    ('Python enum (CvPythonEnumLoader)', 'CvPythonEnumLoader.cpp',
     '''		.value("AUTOMATE_SHADOW", AUTOMATE_SHADOW)
''', '''		.value("AUTOMATE_SHADOW", AUTOMATE_SHADOW)
		.value("AUTOMATE_PERFORM", AUTOMATE_PERFORM) // Horizons round 6
'''),
    ('Python enum (CyEnumsInterface)', 'CyEnumsInterface.cpp',
     '''		.value("AUTOMATE_SHADOW", AUTOMATE_SHADOW)
''', '''		.value("AUTOMATE_SHADOW", AUTOMATE_SHADOW)
		.value("AUTOMATE_PERFORM", AUTOMATE_PERFORM) // Horizons round 6
'''),
    ('type name AUTOMATE_PERFORM registered by the DLL (core GlobalTypes.xml untouched)', 'CvXMLLoadUtilitySet.cpp',
     '''		SetGlobalStringArray(&GC.getAutomateTypes(), L"/Civ4Types/AutomateTypes/AutomateType", &iEnumVal, true);
''', '''		SetGlobalStringArray(&GC.getAutomateTypes(), L"/Civ4Types/AutomateTypes/AutomateType", &iEnumVal, true);
		// Horizons round 6 (2026-11): the last automation type is not listed in the core GlobalTypes.xml; register its
		// name here so that the module AutomateInfo (Modules\\Horizons) can refer to it.
		if (GC.getInfoTypeForString("AUTOMATE_PERFORM", true) < 0)
		{
			GC.setInfoTypeFromString("AUTOMATE_PERFORM", AUTOMATE_PERFORM);
			GC.getAutomateTypes()[AUTOMATE_PERFORM] = "AUTOMATE_PERFORM";
		}
'''),
    ('canAutomate: troupes with MISSION_HZ_PERFORM', 'CvUnit.cpp',
     '''	case AUTOMATE_SHADOW:
		if (!canShadow())
		{
			return false;
		}
		if (GET_PLAYER(getOwner()).isModderOption(MODDEROPTION_HIDE_AUTO_PROTECT))
		{
			return false;
		}
		break;
''', '''	case AUTOMATE_SHADOW:
		if (!canShadow())
		{
			return false;
		}
		if (GET_PLAYER(getOwner()).isModderOption(MODDEROPTION_HIDE_AUTO_PROTECT))
		{
			return false;
		}
		break;
	case AUTOMATE_PERFORM:
	{
		// Horizons round 6 (2026-11): the travelling players of the Horizons pack (an <Action> with MISSION_HZ_PERFORM)
		const int iPerform = GC.getInfoTypeForString("MISSION_HZ_PERFORM", true);
		if (iPerform < 0 || m_pUnitInfo->getActionOutcomeListByMission((MissionTypes)iPerform) == NULL)
		{
			return false;
		}
		break;
	}
'''),
    ('AI_update: the automation runs AI_performAutomated', 'CvUnitAI.cpp',
     '''				AI_shadowMove();
			}
			break;
		}
		default: FErrorMsg("error");
		}
		// if no longer automated, then we want to bail
''', '''				AI_shadowMove();
			}
			break;
		}
		case AUTOMATE_PERFORM:
		{
			AI_performAutomated(); // Horizons round 6
			break;
		}
		default: FErrorMsg("error");
		}
		// if no longer automated, then we want to bail
'''),
    ('AI_performAutomated (definition)', 'CvUnitAI.cpp',
     '''// Returns true if a mission was pushed...
bool CvUnitAI::AI_switchHurry()
''', AI_FUNCTION.lstrip('\n') + '''// Returns true if a mission was pushed...
bool CvUnitAI::AI_switchHurry()
'''),
    ('AI_performAutomated (declaration)', 'CvUnitAI.h',
     '''	void AI_shadowMove();
''', '''	void AI_shadowMove();
	void AI_performAutomated(); // Horizons round 6: AUTOMATE_PERFORM
'''),
]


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
        if a in t:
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


if __name__ == '__main__':
    main()
