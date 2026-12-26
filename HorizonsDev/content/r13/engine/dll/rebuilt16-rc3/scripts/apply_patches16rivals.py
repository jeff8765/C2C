# -*- coding: ascii -*-
"""Engine rebuilt16, the rivals patch (round 13 "Deep Time", DECISIONS_R13 24, 2026-12-05) - version rc3.

Built on the rebuilt15b source (= c2cbuild15 = round 12's rc5).  Every item acts only for an AI SEAT in the early game:
    not a human seat, not a seat a human left to autoplay (isHumanPlayer(true)), not an NPC (animals / barbarians),
    fewer than 4 cities, current era <= 2 (C2C_ERA_PREHISTORIC / ANCIENT / CLASSICAL; the era limit is deliberate).
Outside that gate the engine behaves exactly as rebuilt15b.  No save-format change (no new member, no new stream field).
(rc1's / rc2's versions of this script: content\\r13\\engine\\dll\\rebuilt16-rc1\\scripts\\ and ...\\rebuilt16-rc2\\scripts\\.)

  R1  (decision 24 a) CvCityAI::AI_chooseProduction: while the seat has no settler-kind unit alive, in production or
      tendered, can train one, and a city site above its minimum found value is REACHABLE from this city for that
      settler (same land area and a path with MOVE_SAFE_TERRITORY, as AI_settleMove walks; rc2), its best producing
      city(ies) choose the settler BEFORE the "really easy production" building, the hunter, the worker and the other
      building branches - with the escort it needs first, by the game's own "extra quick defender" rule.  Unit
      choices go through the core's tendering (AI_chooseUnit); the log says whether a tender was posted (rc2).
  R2  (decision 24 b) CvUnitAI::AI_settleMove: a settler-kind unit older than max(10, 10 * speed% / 100) turns (60 at
      Snail) whose group is below the escort strength no longer waits: unescorted it goes to the best reachable city
      site inside or next to its own borders, by the core's danger-avoiding path (MOVE_WITH_CAUTION) and never to a
      site with danger around it (rc3, review S3); with a defender in its group it goes to the best reachable site -
      but never with a city's last defender, counted by the R3 staying rule (rc3, review M1), and never out of a
      city in danger (rc3, review S2); a settler outside its cities with no site left retreats to a city (the core's
      AI_retreatToCity, rc2).  Log once per unit and state (rc2).
  R3  (decision 24 c) CvUnitAI::AI_settleMove: a seat without a UNITAI_ESCORT unit in the area asks the contract
      broker for a UNITAI_CITY_DEFENSE unit instead of a UNITAI_ESCORT one (CvContractBroker::findBestUnit matches
      only the asked AI type), measured as the settler measures itself (defensive + offensive value, rc3).
      CvContractBroker::findBestUnit lends a unit to such a settler request only if its city is not in danger, a unit
      the city KEEPS stays on the city plot (garrison or city AI type, not walking out on a contract, not in a settler's
      group, not promised; rc3, review M1) and the city stays defended by its own AI's test (CvCityAI::AI_isDefended /
      AI_isAdequateHappinessMilitary as in CvUnitAI::AI_guardCity) after the units promised away in this matching
      round AND the garrison units already walking out on a contract are taken off (rc3, review M1).  A refused unit
      is assessed again on the next turn (CvContractBroker::cleanup, rc3, review S1).  A human seat's units are never
      sent into such a request (one left over from before a seat switch; rc3, review note 3).  Logs once per unit and
      state (rc2 / rc3).
  R4  (rc3, review S4, the coordinator's decision) CvCityAI::AI_chooseProduction: when a settler of the seat waits on
      the city plot for an escort, its request stayed open over a whole matching round (noted by the broker when the
      settler asks again, CvContractBroker::advertiseWork), no unit is on its way to it and no contracted defender is
      queued there, the city's next build is the defender its own AI picks (AI_bestUnitAI(UNITAI_CITY_DEFENSE), as the
      broker's tenders do), contracted to the settler - once per waiting settler (broker memory, cleared with the
      broker in CvContractBroker::reset).

    python apply_patches16rivals.py --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r16patch import apply_items, marker

M = dict((k, marker(k)) for k in ('R1', 'R2', 'R3', 'R4'))
TOP = 'see HorizonsDev\\content\\r13\\engine\\apply_patches16rivals.py'
GATE = 'AI seat (not human, not autoplayed human, not NPC), fewer than 4 cities, era <= 2 (Classical)'
ITEMS = []


def seat_helper(item, name, comment, extra=''):
    return '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M[item] + ''' (DECISIONS_R13 24): ''' + comment + ''' - ''' + TOP + '''
// gate: ''' + GATE + '''
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    bool ''' + name + '''(const CvPlayerAI& kPlayer)
    {
        return !kPlayer.isHumanPlayer(true) && !kPlayer.isNPC()
            && kPlayer.getNumCities() > 0 && kPlayer.getNumCities() < 4
            && (int)kPlayer.getCurrentEra() <= 2;
    }
''' + extra + '''}
'''


def log_once_helper(name):
    return '''
    // log lines only when a unit's state changes (not every turn); logging only, no game state
    bool ''' + name + '''(int iOwner, int iUnitId, int iState)
    {
        static std::map<std::pair<int, int>, int> s_aiState;
        const std::pair<int, int> key(iOwner, iUnitId);
        std::map<std::pair<int, int>, int>::iterator it = s_aiState.find(key);
        if (it != s_aiState.end() && it->second == iState)
        {
            return false;
        }
        s_aiState[key] = iState;
        return true;
    }
'''


# ---------------------------------------------------------------------------------------------------------------------
# R1: early settler first
# ---------------------------------------------------------------------------------------------------------------------
R1_BLOCK = '''    // ''' + M['R1'] + ''' (DECISIONS_R13 24 a): early settler first, with the escort it needs - ''' + TOP + '''
    // An AI seat of the early game with no settler-kind unit alive, in production or tendered, that can train one and
    // has a city site above its minimum found value REACHABLE from this city for that unit (same area, a path with
    // MOVE_SAFE_TERRITORY as AI_settleMove uses), chooses the settler here, before the building / hunter / worker
    // branches below (in its best producing city: rank <= (cities + 1) / 2).  The escort rule is the game's own
    // "extra quick defender" condition of the settler block further down, with 0 settlers.
    if (hzR16R1Seat(player) && !bInhibitUnits && iMaxSettlers > 0 && iNumSettlers == 0 && iNumAreaCitySites > 0
    && iProductionRank <= (player.getNumCities() + 1) / 2 && !(bDefenseWar && iWarSuccessRatio < -50))
    {
        int iHzMinFoundValue = player.AI_getMinFoundValue();
        if (iDangerValue > 3)
        {
            iHzMinFoundValue *= 3;
            iHzMinFoundValue /= 2;
        }
        CvUnitSelectionCriteria hzSettlerCriteria;
        hzSettlerCriteria.m_bIgnoreGrowth = true;
        const UnitTypes eHzSettler = player.bestBuildableUnitForAIType(NO_DOMAIN, UNITAI_SETTLE, &hzSettlerCriteria);
        CvPlot* pHzReachable = NULL;
        int iHzReachableValue = 0;
        if (eHzSettler != NO_UNIT && iAreaBestFoundValue > iHzMinFoundValue)
        {
            for (int iHzI = 0; iHzI < player.AI_getNumCitySites(); iHzI++)
            {
                CvPlot* pHzSite = player.AI_getCitySite(iHzI);
                if (pHzSite == NULL || pHzSite->getArea() != getArea())
                {
                    continue;
                }
                const int iHzValue = pHzSite->getFoundValue(eOwner);
                if (iHzValue > iHzMinFoundValue && iHzValue > iHzReachableValue
                && CvSelectionGroup::getPathGenerator()->generatePathForHypotheticalUnit(plot(), pHzSite, eOwner, eHzSettler, MOVE_SAFE_TERRITORY, 30))
                {
                    iHzReachableValue = iHzValue;
                    pHzReachable = pHzSite;
                }
            }
        }
        if (pHzReachable != NULL)
        {
            if (gCityLogLevel >= 2)
            {
                logBBAI("      City %S (Horizons r16 R1) early settler first: cities %d, area sites %d, reachable site %d,%d value %d > min %d, military %d, city defenders %d",
                    getName().GetCString(), player.getNumCities(), iNumAreaCitySites, pHzReachable->getX(), pHzReachable->getY(),
                    iHzReachableValue, iHzMinFoundValue, player.getNumMilitaryUnits(),
                    plot()->plotCount(PUF_canDefendGroupHead, -1, -1, NULL, eOwner, NO_TEAM, PUF_isCityAIType));
            }
            if (player.getNumMilitaryUnits() <= 1 + player.getNumCities()
            || iNumCitiesInArea <= 3 && plot()->plotCount(PUF_canDefendGroupHead, -1, -1, NULL, eOwner, NO_TEAM, PUF_isCityAIType) <= 1)
            {
                if (AI_chooseUnit("Horizons r16 early escort", UNITAI_CITY_DEFENSE))
                {
                    return;
                }
                if (!m_bRequestedUnit)
                {
                    CvUnitSelectionCriteria hzCriteria;
                    hzCriteria.m_bIgnoreNotUnitAIs = true;
                    if (AI_chooseUnit("Horizons r16 early escort (any unit)", UNITAI_CITY_DEFENSE, -1, -1, -1, &hzCriteria))
                    {
                        return;
                    }
                }
            }
            if (!m_bRequestedUnit && AI_chooseUnit("Horizons r16 early settler", UNITAI_SETTLE))
            {
                return;
            }
            if (gCityLogLevel >= 2)
            {
                logBBAI(m_bRequestedUnit
                    ? "      City %S (Horizons r16 R1) unit tender posted (the contract broker assigns the build)"
                    : "      City %S (Horizons r16 R1) found no settler-kind unit to train", getName().GetCString());
            }
        }
        else if (gCityLogLevel >= 2)
        {
            logBBAI("      City %S (Horizons r16 R1) no city site reachable from here for a settler (area sites %d, best area value %d, min %d)",
                getName().GetCString(), iNumAreaCitySites, iAreaBestFoundValue, iHzMinFoundValue);
        }
    }
'''

ITEMS.append(('R1', 'early settler first (decision 24 a)', [
    dict(file='CvCityAI.cpp', what='seat gate', mode='before',
         anchor=['void CvCityAI::AI_chooseProduction()'],
         text='#include "CvPathGenerator.h" // ' + M['R1'] + ': reachable-site test\n'
              + seat_helper('R1', 'hzR16R1Seat', 'early settler first')),
    dict(file='CvCityAI.cpp', what='AI_chooseProduction: settler before the building / hunter / worker branches',
         mode='before', func='void CvCityAI::AI_chooseProduction()',
         anchor=['// Really easy production trumps everything', 'if (AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2))'],
         text=R1_BLOCK),
]))


# ---------------------------------------------------------------------------------------------------------------------
# R2: a settler that waited too long goes
# ---------------------------------------------------------------------------------------------------------------------
R2_BLOCK = '''        // ''' + M['R2'] + ''' (DECISIONS_R13 24 b): a settler that has waited too long goes - ''' + TOP + '''
        // Older than max(10, 10 * speed% / 100) turns and still below the escort strength: unescorted it founds on the
        // best site inside or next to its own borders that has no danger around it, by the core's danger-avoiding path
        // (MOVE_WITH_CAUTION, as AI_found walks an unescorted settler), and waits if there is none (rc3); with a
        // defender in its group it goes to the best reachable site, but never with the last defender the city it stands
        // in keeps (the R3 staying rule, rc3) and never out of a city in danger (rc3).  Outside its cities with no site
        // left it retreats to a city (the core's AI_retreatToCity).  Otherwise the old code follows (escort request).
        if (hzR16R2Seat(GET_PLAYER(getOwner())) && !isCargo()
        && (!getGroup()->canDefend() || getGroup()->getStrength() <= AI_minSettlerDefense()))
        {
            const int iHzWaited = GC.getGame().getGameTurn() - getGameTurnCreated();
            const int iHzLimit = std::max(10, 10 * GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent() / 100);
            if (iHzWaited > iHzLimit)
            {
                const CvPlayerAI& kHzOwner = GET_PLAYER(getOwner());
                const bool bHzEscorted = getGroup()->canDefend();
                CvCity* pHzCity = plot()->getPlotCity();
                const bool bHzInOwnCity = pHzCity != NULL && plot()->getOwner() == getOwner();
                bool bHzLastDefender = false;
                bool bHzCityDanger = false;
                if (bHzEscorted && bHzInOwnCity)
                {
                    // never out of a city in danger (the R3 lending rule)
                    bHzCityDanger = pHzCity->AI_isDanger();
                    // the core's rule (AI_guardCity): never remove the last unit that can defend the city - counting only
                    // units the city keeps: its garrison or city AI types, not walking out on a contract, not with a settler
                    int iHzOtherDefenders = 0;
                    foreach_(const CvUnit* pHzUnit, plot()->units())
                    {
                        if (pHzUnit->getOwner() == getOwner() && pHzUnit->getGroup() != getGroup() && pHzUnit->canDefend()
                        && !pHzUnit->isCargo() && pHzUnit->getGroup()->getHeadUnitAI() != UNITAI_SETTLE
                        && pHzUnit->getGroup()->AI_getMissionAIType() != MISSIONAI_CONTRACT
                        && pHzUnit->getGroup()->AI_getMissionAIType() != MISSIONAI_CONTRACT_UNIT
                        && (pHzUnit->getGroup()->AI_isCityGarrison(pHzCity) || pHzUnit->AI_isCityAIType()))
                        {
                            iHzOtherDefenders++;
                        }
                    }
                    bHzLastDefender = (iHzOtherDefenders == 0);
                }
                const bool bHzStays = bHzLastDefender || bHzCityDanger;
                // unescorted: the core's danger-avoiding path for a vulnerable unit (generateSafePathforVulnerable)
                const int iHzFlags = MOVE_SAFE_TERRITORY | (bHzEscorted ? 0 : MOVE_WITH_CAUTION);
                CvPlot* pHzBestPlot = NULL;
                int iHzBestValue = 0;
                if (!bHzStays)
                {
                    for (int iHzI = 0; iHzI < kHzOwner.AI_getNumCitySites(); iHzI++)
                    {
                        CvPlot* pHzSite = kHzOwner.AI_getCitySite(iHzI);
                        int iHzPathTurns = 0;
                        if (pHzSite != NULL && pHzSite->getArea() == getArea()
                        && 1000 * pHzSite->getFoundValue(getOwner()) > iHzBestValue
                        && canFound(pHzSite)
                        && (bHzEscorted || pHzSite->getOwner() == getOwner() || pHzSite->isAdjacentPlayer(getOwner(), true))
                        && (bHzEscorted || !kHzOwner.AI_getAnyPlotDanger(pHzSite, 2, false))
                        && !pHzSite->isVisibleEnemyUnit(this)
                        && kHzOwner.AI_plotTargetMissionAIs(pHzSite, MISSIONAI_FOUND, getGroup()) == 0
                        && generatePath(pHzSite, iHzFlags, false, &iHzPathTurns))
                        {
                            const int iHzValue = 1000 * pHzSite->getFoundValue(getOwner()) / (iHzPathTurns + 1);
                            if (iHzValue > iHzBestValue)
                            {
                                iHzBestValue = iHzValue;
                                pHzBestPlot = pHzSite;
                            }
                        }
                    }
                }
                const bool bHzRetreat = (pHzBestPlot == NULL && !bHzInOwnCity);
                const int iHzState = (pHzBestPlot != NULL ? 1 : 0) + (bHzEscorted ? 2 : 0) + (bHzLastDefender ? 4 : 0) + (bHzRetreat ? 8 : 0) + (bHzCityDanger ? 16 : 0);
                if (gUnitLogLevel >= 2 && hzR16R2LogOnce(getOwner(), getID(), iHzState))
                {
                    logBBAI("\\tSettler (%d) of player %d at (%d,%d) (Horizons r16 R2): waited %d turns (limit %d), %s, group strength %d of %d, target %d,%d%s",
                        getID(), getOwner(), getX(), getY(), iHzWaited, iHzLimit, bHzEscorted ? "escorted" : "unescorted",
                        getGroup()->getStrength(), AI_minSettlerDefense(),
                        pHzBestPlot ? pHzBestPlot->getX() : -1, pHzBestPlot ? pHzBestPlot->getY() : -1,
                        bHzCityDanger ? ", stays: its city is in danger"
                        : bHzLastDefender ? ", stays: its escort is the city's last defender"
                        : bHzRetreat ? ", no site: retreats to a city"
                        : pHzBestPlot == NULL ? ", no site with a safe way: waits" : "");
                }
                if (pHzBestPlot != NULL)
                {
                    if (atPlot(pHzBestPlot))
                    {
                        getGroup()->pushMission(MISSION_FOUND, -1, -1, 0, false, false, MISSIONAI_FOUND, pHzBestPlot);
                        return;
                    }
                    if (generatePath(pHzBestPlot, iHzFlags, false))
                    {
                        const CvPlot* pHzEndTurnPlot = getPathEndTurnPlot();
                        if (pHzEndTurnPlot != NULL)
                        {
                            getGroup()->pushMission(MISSION_MOVE_TO, pHzEndTurnPlot->getX(), pHzEndTurnPlot->getY(), iHzFlags, false, false, MISSIONAI_FOUND, pHzBestPlot);
                            return;
                        }
                    }
                }
                else if (bHzRetreat && AI_retreatToCity())
                {
                    return;
                }
            }
        }

'''

ITEMS.append(('R2', 'a settler that waited too long goes (decision 24 b)', [
    dict(file='CvUnitAI.cpp', what='seat gate', mode='before',
         anchor=['void CvUnitAI::AI_settleMove()'],
         text=seat_helper('R2', 'hzR16R2Seat', 'a settler that waited too long goes', log_once_helper('hzR16R2LogOnce'))),
    dict(file='CvUnitAI.cpp', what='AI_settleMove: waited settler goes', mode='before', func='void CvUnitAI::AI_settleMove()',
         anchor=['if (!getGroup()->canDefend() || getGroup()->getStrength() <= AI_minSettlerDefense())',
                 '{',
                 "// If we're already in a city advertise for an escort"],
         text=R2_BLOCK),
]))


# ---------------------------------------------------------------------------------------------------------------------
# R3: the escort request can be answered - by a unit its city can spare
# ---------------------------------------------------------------------------------------------------------------------
R3_BLOCK = '''                    // ''' + M['R3'] + ''' (DECISIONS_R13 24 c): the escort request can be answered - ''' + TOP + '''
                    // findBestUnit (CvContractBroker.cpp) matches only advertisers of the asked AI type; a seat without a
                    // UNITAI_ESCORT unit in the area asks for a city defender instead - lent only if its city can spare it
                    // (the R3 rule in CvContractBroker::findBestUnit) - measured as this settler measures its group
                    // (CvSelectionGroup::getStrength: defensive + offensive value, rc3).
                    const UnitAITypes eHzEscortAI =
                    (
                        hzR16R3Seat(GET_PLAYER(getOwner()))
                        && GET_PLAYER(getOwner()).AI_totalAreaUnitAIs(area(), UNITAI_ESCORT) == 0
                        ? UNITAI_CITY_DEFENSE : UNITAI_ESCORT
                    );
                    if (gUnitLogLevel >= 2 && hzR16R3Seat(GET_PLAYER(getOwner())) && hzR16R3LogOnce(getOwner(), getID(), (int)eHzEscortAI))
                    {
                        logBBAI("\\tSettler (%d) of player %d at (%d,%d) (Horizons r16 R3): requests an escort of AI type %s, group strength %d, needs more than %d, age %d turns (logged once per unit and type)",
                            getID(), getOwner(), getX(), getY(), eHzEscortAI == UNITAI_ESCORT ? "UNITAI_ESCORT" : "UNITAI_CITY_DEFENSE",
                            getGroup()->getStrength(), AI_minSettlerDefense(), GC.getGame().getGameTurn() - getGameTurnCreated());
                    }
                    GET_PLAYER(getOwner()).getContractBroker().advertiseWork(

                        HIGHEST_PRIORITY_ESCORT_PRIORITY,
                        eHzEscortAI == UNITAI_CITY_DEFENSE ? (unitCapabilities)(DEFENSIVE_UNITCAPABILITIES | OFFENSIVE_UNITCAPABILITIES) : OFFENSIVE_UNITCAPABILITIES,
                        getX(), getY(), this,
                        eHzEscortAI,
                        AI_minSettlerDefense()
                    );'''

R3_BROKER_HELPERS = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['R3'] + ''' (DECISIONS_R13 24 c, rc3) - ''' + TOP + '''
// Memory of the lending rule in CvContractBroker::findBestUnit.  Nothing here is saved; it lives as long as the broker's
// own lists (cleared in CvContractBroker::reset), and stays empty for every seat that never posts an R3 request.
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    // units refused this turn: assessed again on the next turn (CvContractBroker::cleanup), not never (review S1)
    std::map<std::pair<int, int>, int>& hzR16R3Refused()
    {
        static std::map<std::pair<int, int>, int> s_aiRefused;
        return s_aiRefused;
    }

    // refusal log lines once per unit and state (settler, reason); logging only
    std::map<std::pair<int, int>, int>& hzR16R3RefusalLog()
    {
        static std::map<std::pair<int, int>, int> s_aiLogged;
        return s_aiLogged;
    }

    void hzR16R3Forget(int iOwner)
    {
        std::map<std::pair<int, int>, int>* apMaps[2] = { &hzR16R3Refused(), &hzR16R3RefusalLog() };
        for (int iMap = 0; iMap < 2; iMap++)
        {
            std::map<std::pair<int, int>, int>& aiMap = *apMaps[iMap];
            for (std::map<std::pair<int, int>, int>::iterator it = aiMap.begin(); it != aiMap.end(); )
            {
                if (it->first.first == iOwner)
                {
                    aiMap.erase(it++);
                }
                else
                {
                    ++it;
                }
            }
        }
    }

    bool hzR16R3IsContractMission(const CvSelectionGroup* pGroup)
    {
        const MissionAITypes eMissionAI = pGroup->AI_getMissionAIType();
        return eMissionAI == MISSIONAI_CONTRACT || eMissionAI == MISSIONAI_CONTRACT_UNIT;
    }
}

'''

R3_BROKER = '''            // ''' + M['R3'] + ''' (DECISIONS_R13 24 c, rc2 / rc3): a city defender is lent to a settler's escort request (only
            // R3 posts UNITAI_CITY_DEFENSE requests that join a settler) only if its city can spare it - the rules of
            // CvUnitAI::AI_guardCity: the city is not in danger, a unit the city KEEPS stays on the city plot, and the
            // city stays defended by its own AI's test (AI_isDefended, AI_isAdequateHappinessMilitary) after the units
            // promised away in this matching round and its garrison units already walking out on a contract are taken
            // off (their garrison flag clears only in their own AI_update; rc3).  A human seat's units are never sent
            // into such a request (one left over from a seat switch; rc3).  ''' + TOP + '''
            if (request.eAIType == UNITAI_CITY_DEFENSE && request.iUnitId != -1)
            {
                const CvUnit* pHzJoin = findUnit(request.iUnitId);
                if (pHzJoin != NULL && pHzJoin->AI_getUnitAIType() == UNITAI_SETTLE)
                {
                    if (GET_PLAYER(m_eOwner).isHumanPlayer(true))
                    {
                        continue;
                    }
                    // units already promised in this matching round (still listed, contracted)
                    std::vector<int> aiHzPromised;
                    for (int iHzK = 0; iHzK < (int)m_advertisingUnits.size(); iHzK++)
                    {
                        if (m_advertisingUnits[iHzK].iContractedWorkRequest != -1 && m_advertisingUnits[iHzK].iUnitId != unitInfo.iUnitId)
                        {
                            aiHzPromised.push_back(m_advertisingUnits[iHzK].iUnitId);
                        }
                    }
                    int iHzReason = 0;
                    foreach_(CvCity* pHzCity, GET_PLAYER(m_eOwner).cities())
                    {
                        const bool bHzAt = unitX->plot() == pHzCity->plot();
                        const bool bHzGarrison = unitX->AI_isCityGarrison(pHzCity) || unitX->getGroup()->AI_isCityGarrison(pHzCity);
                        if (!bHzAt && !bHzGarrison)
                        {
                            continue;
                        }
                        if (pHzCity->AI_isDanger())
                        {
                            iHzReason = 1;
                            break;
                        }
                        int iHzPromised100 = 0;
                        int iHzPromisedHere = 0;
                        for (int iHzK = 0; iHzK < (int)aiHzPromised.size(); iHzK++)
                        {
                            const CvUnit* pHzPromised = findUnit(aiHzPromised[iHzK]);
                            if (pHzPromised != NULL && pHzPromised->canDefend()
                            && (pHzPromised->plot() == pHzCity->plot() || pHzPromised->AI_isCityGarrison(pHzCity) || pHzPromised->getGroup()->AI_isCityGarrison(pHzCity)))
                            {
                                iHzPromised100 += pHzPromised->AI_genericUnitValueTimes100(UNITVALUE_FLAGS_DEFENSIVE);
                                if (pHzPromised->plot() == pHzCity->plot())
                                {
                                    iHzPromisedHere++;
                                }
                            }
                        }
                        // the city's garrison units already walking out on a contract: CvCityAI::getGarrisonStrength still
                        // counts them (group head garrison-flagged, within 2 plots) until their own AI_update runs
                        int iHzLeaving100 = 0;
                        foreach_(const CvPlot* pHzPlot, pHzCity->plot()->rect(2, 2))
                        {
                            foreach_(const CvUnit* pHzUnit, pHzPlot->units())
                            {
                                if (pHzUnit != unitX && pHzUnit->getOwner() == m_eOwner && pHzUnit->canDefend()
                                && pHzUnit->getGroup()->AI_isCityGarrison(pHzCity)
                                && hzR16R3IsContractMission(pHzUnit->getGroup())
                                && pHzUnit->getGroup()->AI_getMissionAIPlot() != pHzCity->plot()
                                && std::find(aiHzPromised.begin(), aiHzPromised.end(), pHzUnit->getID()) == aiHzPromised.end())
                                {
                                    iHzLeaving100 += pHzUnit->AI_genericUnitValueTimes100(UNITVALUE_FLAGS_DEFENSIVE);
                                }
                            }
                        }
                        if (bHzAt && unitX->canDefend())
                        {
                            // a unit the city keeps stays: its garrison or a city AI type, not carried, not in a settler's
                            // group, not walking out on a contract, not promised away
                            int iHzStaying = 0;
                            foreach_(const CvUnit* pHzUnit, pHzCity->plot()->units())
                            {
                                if (pHzUnit != unitX && pHzUnit->getOwner() == m_eOwner && pHzUnit->canDefend() && !pHzUnit->isCargo()
                                && pHzUnit->getGroup() != pHzJoin->getGroup()
                                && pHzUnit->getGroup()->getHeadUnitAI() != UNITAI_SETTLE
                                && !hzR16R3IsContractMission(pHzUnit->getGroup())
                                && (pHzUnit->getGroup()->AI_isCityGarrison(pHzCity) || pHzUnit->AI_isCityAIType())
                                && std::find(aiHzPromised.begin(), aiHzPromised.end(), pHzUnit->getID()) == aiHzPromised.end())
                                {
                                    iHzStaying++;
                                }
                            }
                            if (iHzStaying < 1)
                            {
                                iHzReason = 2;
                                break;
                            }
                        }
                        const int iHzOwn100 = (unitX->canDefend() && bHzGarrison) ? unitX->AI_genericUnitValueTimes100(UNITVALUE_FLAGS_DEFENSIVE) : 0;
                        if (!pHzCity->AI_isDefended(-((iHzOwn100 + iHzPromised100 + iHzLeaving100 + 99) / 100)))
                        {
                            iHzReason = 3;
                            break;
                        }
                        if (bHzAt && unitX->isMilitaryHappiness() && !pHzCity->AI_isAdequateHappinessMilitary(-1 - iHzPromisedHere))
                        {
                            iHzReason = 4;
                            break;
                        }
                    }
                    if (iHzReason != 0)
                    {
                        static const char* aszHzReasons[5] = { "", "its city is in danger", "it is the city's last defender",
                            "its city would be below the defence its AI wants", "its city needs it for military happiness" };
                        // assessed again on the next turn (cleanup), not never
                        hzR16R3Refused()[std::make_pair((int)m_eOwner, unitInfo.iUnitId)] = request.iUnitId;
                        const std::pair<int, int> hzKey((int)m_eOwner, unitInfo.iUnitId);
                        const int iHzLogState = request.iUnitId * 8 + iHzReason;
                        std::map<std::pair<int, int>, int>::iterator itHz = hzR16R3RefusalLog().find(hzKey);
                        if (itHz == hzR16R3RefusalLog().end() || itHz->second != iHzLogState)
                        {
                            hzR16R3RefusalLog()[hzKey] = iHzLogState;
                            logContractBroker(1, "     <%S> Horizons r16 R3: unit %d not lent to settler %d: %s (logged once per unit, settler and reason)",
                                m_ownerName, unitInfo.iUnitId, request.iUnitId, aszHzReasons[iHzReason]);
                        }
                        continue;
                    }
                }
            }'''

R3_CLEANUP = '''
    // ''' + M['R3'] + ''' (rc3, review S1): units the lending rule refused are assessed again this turn - every advertiser
    // is marked as matched up to the newest request after each matching round (makeContract), which would make one
    // refusal final for the unit and request.  ''' + TOP + '''
    if (!hzR16R3Refused().empty())
    {
        int iHzAgain = 0;
        for (int iHzI = 0; iHzI < (int)m_advertisingUnits.size(); iHzI++)
        {
            if (hzR16R3Refused().find(std::make_pair((int)m_eOwner, m_advertisingUnits[iHzI].iUnitId)) != hzR16R3Refused().end())
            {
                m_advertisingUnits[iHzI].iMatchedToRequestSeqThisPlot = -1;
                m_advertisingUnits[iHzI].iMatchedToRequestSeqAnyPlot = -1;
                iHzAgain++;
            }
        }
        for (std::map<std::pair<int, int>, int>::iterator itHz = hzR16R3Refused().begin(); itHz != hzR16R3Refused().end(); )
        {
            if (itHz->first.first == (int)m_eOwner)
            {
                hzR16R3Refused().erase(itHz++);
            }
            else
            {
                ++itHz;
            }
        }
        if (iHzAgain > 0)
        {
            logContractBroker(1, "     <%S> Horizons r16 R3: %d refused unit(s) assessed again this turn", m_ownerName, iHzAgain);
        }
    }'''

ITEMS.append(('R3', 'the escort request can be answered by a unit its city can spare (decision 24 c)', [
    dict(file='CvUnitAI.cpp', what='seat gate', mode='before',
         anchor=['void CvUnitAI::AI_settleMove()'],
         text=seat_helper('R3', 'hzR16R3Seat', 'the escort request can be answered', log_once_helper('hzR16R3LogOnce'))),
    dict(file='CvUnitAI.cpp', what='AI_settleMove: escort request AI type', mode='replace', func='void CvUnitAI::AI_settleMove()',
         anchor=['GET_PLAYER(getOwner()).getContractBroker().advertiseWork(',
                 '',
                 'HIGHEST_PRIORITY_ESCORT_PRIORITY,',
                 'OFFENSIVE_UNITCAPABILITIES,',
                 'getX(), getY(), this,',
                 'UNITAI_ESCORT,',
                 'AI_minSettlerDefense()',
                 ');'],
         text=R3_BLOCK),
    dict(file='CvContractBroker.cpp', what='lending-rule memory', mode='before',
         anchor=['CvContractBroker::CvContractBroker() : m_eOwner(NO_PLAYER)'],
         text=R3_BROKER_HELPERS),
    dict(file='CvContractBroker.cpp', what='reset: forget the lending-rule memory', mode='after',
         func='void CvContractBroker::reset()', anchor=['m_iEmployedUnits = 0;'],
         text='    hzR16R3Forget((int)m_eOwner); // ' + M['R3'] + ': the lending-rule memory lives as long as the broker lists'),
    dict(file='CvContractBroker.cpp', what='cleanup: refused units are assessed again', mode='after',
         func='void CvContractBroker::cleanup()',
         anchor=['logContractBroker(1, "     <%S>Fulfilled Contracts last turn: %d", m_ownerName, fulfilledContracts);'],
         text=R3_CLEANUP),
    dict(file='CvContractBroker.cpp', what='findBestUnit: lend only what the city can spare', mode='after',
         func='advertisingUnit* CvContractBroker::findBestUnit(',
         anchor=['const CvUnit* unitX = findUnit(unitInfo.iUnitId);',
                 'if (unitX == NULL || request.eAIType != NO_UNITAI && unitX->AI_getUnitAIType() != request.eAIType)',
                 '{',
                 'continue;',
                 '}'],
         text=R3_BROKER),
]))


# ---------------------------------------------------------------------------------------------------------------------
# R4: the escort comes from production (rc3, review S4)
# ---------------------------------------------------------------------------------------------------------------------
R4_BROKER_HELPERS = '''// ---------------------------------------------------------------------------------------------------------------------
// ''' + M['R4'] + ''' (rc3, review S4): settlers whose escort request stayed open over a whole matching round, for the
// city AI (CvCityAI::AI_chooseProduction), once per settler.  Broker memory: nothing saved, cleared in
// CvContractBroker::reset; empty for every seat that never posts an R3 request.  ''' + TOP + '''
// ---------------------------------------------------------------------------------------------------------------------
namespace
{
    struct HzR16R4Wait
    {
        HzR16R4Wait() : iLastSeenTurn(-1), bClaimed(false) {}
        int iLastSeenTurn;
        bool bClaimed;
    };

    std::map<std::pair<int, int>, HzR16R4Wait>& hzR16R4Waits()
    {
        static std::map<std::pair<int, int>, HzR16R4Wait> s_waits;
        return s_waits;
    }
}

// the settler asked again while its request is still open (CvContractBroker::advertiseWork)
void hzR16R4NoteWaiting(int iOwner, int iSettlerId, int iTurn)
{
    hzR16R4Waits()[std::make_pair(iOwner, iSettlerId)].iLastSeenTurn = iTurn;
}

// true once per settler: it waits (seen this turn or the last) and no city has trained its escort yet
bool hzR16R4Claim(int iOwner, int iSettlerId, int iTurn)
{
    std::map<std::pair<int, int>, HzR16R4Wait>::iterator it = hzR16R4Waits().find(std::make_pair(iOwner, iSettlerId));
    if (it == hzR16R4Waits().end() || it->second.bClaimed || it->second.iLastSeenTurn < iTurn - 1)
    {
        return false;
    }
    it->second.bClaimed = true;
    return true;
}

void hzR16R4Forget(int iOwner)
{
    for (std::map<std::pair<int, int>, HzR16R4Wait>::iterator it = hzR16R4Waits().begin(); it != hzR16R4Waits().end(); )
    {
        if (it->first.first == iOwner)
        {
            hzR16R4Waits().erase(it++);
        }
        else
        {
            ++it;
        }
    }
}

'''

R4_NOTE = '''        // ''' + M['R4'] + ''' (rc3): a settler that asks again while its own escort request is still open has waited a whole
        // matching round without a unit lent to it; the city AI may then train its escort (CvCityAI::AI_chooseProduction)
        if (wr != NULL && !wr->bFulfilled && wr->eAIType == UNITAI_CITY_DEFENSE
        && pJoinUnit->AI_getUnitAIType() == UNITAI_SETTLE && !GET_PLAYER(m_eOwner).isHumanPlayer(true))
        {
            hzR16R4NoteWaiting((int)m_eOwner, pJoinUnit->getID(), GC.getGame().getGameTurn());
        }'''

R4_CITY_DECL = '''// ''' + M['R4'] + ''' (rc3): defined in CvContractBroker.cpp - ''' + TOP + '''
bool hzR16R4Claim(int iOwner, int iSettlerId, int iTurn);

'''

R4_BLOCK = '''    // ''' + M['R4'] + ''' (rc3, review S4, the coordinator's decision): the escort comes from production - ''' + TOP + '''
    // A settler of this seat waits on this city's plot for an escort, its request stayed open over a whole matching
    // round (no city could lend a defender under the R3 rule), no unit is on its way to it and no contracted defender is
    // queued here: the city trains the defender its own AI picks (AI_bestUnitAI(UNITAI_CITY_DEFENSE), as the broker's
    // tenders do), contracted to the settler (it joins it when built) - once per waiting settler.
    if (hzR16R1Seat(player) && !bInhibitUnits && iNumSettlers > 0
    && numQueuedUnits(UNITAI_CITY_DEFENSE, NULL) == 0
    && player.AI_plotTargetMissionAIs(plot(), MISSIONAI_CONTRACT_UNIT) == 0)
    {
        foreach_(const CvUnit* pHzSettler, plot()->units())
        {
            if (pHzSettler->getOwner() != eOwner || pHzSettler->AI_getUnitAIType() != UNITAI_SETTLE || pHzSettler->isCargo()
            || pHzSettler->getGroup()->getHeadUnit() != pHzSettler
            || !hzR16R4Claim(eOwner, pHzSettler->getID(), GC.getGame().getGameTurn()))
            {
                continue;
            }
            int iHzValue = 0;
            UnitTypes eHzDefender = AI_bestUnitAI(UNITAI_CITY_DEFENSE, iHzValue);
            if (eHzDefender == NO_UNIT)
            {
                CvUnitSelectionCriteria hzCriteria;
                hzCriteria.m_bIgnoreNotUnitAIs = true;
                eHzDefender = AI_bestUnitAI(UNITAI_CITY_DEFENSE, iHzValue, false, false, &hzCriteria);
            }
            if (gCityLogLevel >= 2)
            {
                logBBAI("      City %S (Horizons r16 R4) settler %d waits for an escort no city can lend: %s%S (AI type UNITAI_CITY_DEFENSE, contracted to the settler, once per settler)",
                    getName().GetCString(), pHzSettler->getID(), eHzDefender != NO_UNIT ? "trains " : "found no defender to train",
                    eHzDefender != NO_UNIT ? GC.getUnitInfo(eHzDefender).getDescription() : L"");
            }
            if (eHzDefender != NO_UNIT)
            {
                pushOrder(ORDER_TRAIN, eHzDefender, UNITAI_CITY_DEFENSE, false, false, false, false, plot(), UNITAI_CITY_DEFENSE, AUX_CONTRACT_FLAG_IS_UNIT_CONTRACT);
                return;
            }
            break;
        }
    }

'''

ITEMS.append(('R4', 'the escort comes from production (rc3, review S4)', [
    dict(file='CvContractBroker.cpp', what='waiting-settler memory', mode='before',
         anchor=['CvContractBroker::CvContractBroker() : m_eOwner(NO_PLAYER)'],
         text=R4_BROKER_HELPERS),
    dict(file='CvContractBroker.cpp', what='reset: forget the waiting settlers', mode='after',
         func='void CvContractBroker::reset()', anchor=['m_iEmployedUnits = 0;'],
         text='    hzR16R4Forget((int)m_eOwner); // ' + M['R4'] + ': waiting-settler memory lives as long as the broker lists'),
    dict(file='CvContractBroker.cpp', what='advertiseWork: note a settler that asks again', mode='after',
         func='void CvContractBroker::advertiseWork(',
         anchor=['workRequest* wr = findWorkRequestByUnitId(pJoinUnit->getID());'],
         text=R4_NOTE),
    dict(file='CvCityAI.cpp', what='declaration', mode='before',
         anchor=['void CvCityAI::AI_chooseProduction()'],
         text=R4_CITY_DECL),
    dict(file='CvCityAI.cpp', what='AI_chooseProduction: train the waiting settler\'s escort', mode='before',
         func='void CvCityAI::AI_chooseProduction()',
         anchor=['// Really easy production trumps everything', 'if (AI_chooseBuilding(BUILDINGFOCUS_PRODUCTION, 2))'],
         text=R4_BLOCK),
]))


if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches16rivals.py'))
