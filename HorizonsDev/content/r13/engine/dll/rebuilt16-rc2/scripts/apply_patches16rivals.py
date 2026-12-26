# -*- coding: ascii -*-
"""Engine rebuilt16, the rivals patch (round 13 "Deep Time", DECISIONS_R13 24, 2026-12-05) - version rc2.

Built on the rebuilt15b source (= c2cbuild15 = round 12's rc5).  Every item acts only for an AI SEAT in the early game:
    not a human seat, not a seat a human left to autoplay (isHumanPlayer(true)), not an NPC (animals / barbarians),
    fewer than 4 cities, current era <= 2 (C2C_ERA_PREHISTORIC / ANCIENT / CLASSICAL).
Outside that gate the engine behaves exactly as rebuilt15b.  No save-format change (no new member, no new stream field).
(rc1's version of this script: content\\r13\\engine\\dll\\rebuilt16-rc1\\scripts\\.)

  R1  (decision 24 a) CvCityAI::AI_chooseProduction: while the seat has no settler-kind unit alive, in production or
      tendered, can train one, and a city site above its minimum found value is REACHABLE from this city for that
      settler (same land area and a path with MOVE_SAFE_TERRITORY, as AI_settleMove walks; rc2), its best producing
      city(ies) choose the settler BEFORE the "really easy production" building, the hunter, the worker and the other
      building branches - with the escort it needs first, by the game's own "extra quick defender" rule.  Unit
      choices go through the core's tendering (AI_chooseUnit); the log says whether a tender was posted (rc2).
  R2  (decision 24 b) CvUnitAI::AI_settleMove: a settler-kind unit older than max(10, 10 * speed% / 100) turns (60 at
      Snail) whose group is below the escort strength no longer waits: unescorted it goes to the best reachable city
      site inside or next to its own borders; with a defender in its group it goes to the best reachable site - but
      never with a city's last defender (rc2); a settler outside its cities with no site left retreats to a city
      (the core's AI_retreatToCity, rc2).  Log once per unit and state (rc2).
  R3  (decision 24 c) CvUnitAI::AI_settleMove: a seat without a UNITAI_ESCORT unit in the area asks the contract
      broker for a UNITAI_CITY_DEFENSE unit instead of a UNITAI_ESCORT one (CvContractBroker::findBestUnit matches
      only the asked AI type).  rc2: CvContractBroker::findBestUnit lends a unit to such a settler request only if its
      city is not in danger, keeps another defender on the city plot and stays defended by the city AI's own test
      (CvCityAI::AI_isDefended / AI_isAdequateHappinessMilitary as in CvUnitAI::AI_guardCity), counting the units
      already promised away in the same matching round.  Log once per unit and asked type (rc2).

    python apply_patches16rivals.py --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r16patch import apply_items, marker

M = dict((k, marker(k)) for k in ('R1', 'R2', 'R3'))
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
        // best reachable site inside or next to its own borders; with a defender in its group it goes to the best
        // reachable site, but never with the last defender of the city it stands in.  Outside its cities with no site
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
                const bool bHzInOwnCity = plot()->isCity() && plot()->getOwner() == getOwner();
                bool bHzLastDefender = false;
                if (bHzEscorted && bHzInOwnCity)
                {
                    // the core's rule (AI_guardCity): never remove the last unit that can defend the city
                    int iHzOtherDefenders = 0;
                    foreach_(const CvUnit* pHzUnit, plot()->units())
                    {
                        if (pHzUnit->getOwner() == getOwner() && pHzUnit->getGroup() != getGroup() && pHzUnit->canDefend())
                        {
                            iHzOtherDefenders++;
                        }
                    }
                    bHzLastDefender = (iHzOtherDefenders == 0);
                }
                CvPlot* pHzBestPlot = NULL;
                int iHzBestValue = 0;
                if (!bHzLastDefender)
                {
                    for (int iHzI = 0; iHzI < kHzOwner.AI_getNumCitySites(); iHzI++)
                    {
                        CvPlot* pHzSite = kHzOwner.AI_getCitySite(iHzI);
                        int iHzPathTurns = 0;
                        if (pHzSite != NULL && pHzSite->getArea() == getArea() && canFound(pHzSite)
                        && (bHzEscorted || pHzSite->getOwner() == getOwner() || pHzSite->isAdjacentPlayer(getOwner(), true))
                        && !pHzSite->isVisibleEnemyUnit(this)
                        && kHzOwner.AI_plotTargetMissionAIs(pHzSite, MISSIONAI_FOUND, getGroup()) == 0
                        && generatePath(pHzSite, MOVE_SAFE_TERRITORY, false, &iHzPathTurns))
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
                const int iHzState = (pHzBestPlot != NULL ? 1 : 0) + (bHzEscorted ? 2 : 0) + (bHzLastDefender ? 4 : 0) + (bHzRetreat ? 8 : 0);
                if (gUnitLogLevel >= 2 && hzR16R2LogOnce(getOwner(), getID(), iHzState))
                {
                    logBBAI("	Settler (%d) of player %d at (%d,%d) (Horizons r16 R2): waited %d turns (limit %d), %s, group strength %d of %d, target %d,%d%s",
                        getID(), getOwner(), getX(), getY(), iHzWaited, iHzLimit, bHzEscorted ? "escorted" : "unescorted",
                        getGroup()->getStrength(), AI_minSettlerDefense(),
                        pHzBestPlot ? pHzBestPlot->getX() : -1, pHzBestPlot ? pHzBestPlot->getY() : -1,
                        bHzLastDefender ? ", stays: its escort is the city's last defender" : (bHzRetreat ? ", no site: retreats to a city" : ""));
                }
                if (pHzBestPlot != NULL)
                {
                    if (atPlot(pHzBestPlot))
                    {
                        getGroup()->pushMission(MISSION_FOUND, -1, -1, 0, false, false, MISSIONAI_FOUND, pHzBestPlot);
                        return;
                    }
                    if (generatePath(pHzBestPlot, MOVE_SAFE_TERRITORY, false))
                    {
                        const CvPlot* pHzEndTurnPlot = getPathEndTurnPlot();
                        if (pHzEndTurnPlot != NULL)
                        {
                            getGroup()->pushMission(MISSION_MOVE_TO, pHzEndTurnPlot->getX(), pHzEndTurnPlot->getY(), MOVE_SAFE_TERRITORY, false, false, MISSIONAI_FOUND, pHzBestPlot);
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
                    // (the R3 rule in CvContractBroker::findBestUnit).
                    const UnitAITypes eHzEscortAI =
                    (
                        hzR16R3Seat(GET_PLAYER(getOwner()))
                        && GET_PLAYER(getOwner()).AI_totalAreaUnitAIs(area(), UNITAI_ESCORT) == 0
                        ? UNITAI_CITY_DEFENSE : UNITAI_ESCORT
                    );
                    if (gUnitLogLevel >= 2 && hzR16R3Seat(GET_PLAYER(getOwner())) && hzR16R3LogOnce(getOwner(), getID(), (int)eHzEscortAI))
                    {
                        logBBAI("	Settler (%d) of player %d at (%d,%d) (Horizons r16 R3): requests an escort of AI type %s, group strength %d, needs more than %d, age %d turns (logged once per unit and type)",
                            getID(), getOwner(), getX(), getY(), eHzEscortAI == UNITAI_ESCORT ? "UNITAI_ESCORT" : "UNITAI_CITY_DEFENSE",
                            getGroup()->getStrength(), AI_minSettlerDefense(), GC.getGame().getGameTurn() - getGameTurnCreated());
                    }
                    GET_PLAYER(getOwner()).getContractBroker().advertiseWork(

                        HIGHEST_PRIORITY_ESCORT_PRIORITY,
                        OFFENSIVE_UNITCAPABILITIES,
                        getX(), getY(), this,
                        eHzEscortAI,
                        AI_minSettlerDefense()
                    );'''

R3_BROKER = '''            // ''' + M['R3'] + ''' (DECISIONS_R13 24 c, rc2): a city defender is lent to a settler's escort request (only R3 posts
            // UNITAI_CITY_DEFENSE requests that join a settler) only if its city can spare it: the city is not in danger,
            // another defender stays on the city plot, and the city stays defended by its own AI's test - the rules of
            // CvUnitAI::AI_guardCity (AI_isDefended, AI_isAdequateHappinessMilitary) - counting the units already
            // promised away from that city in this matching round.  ''' + TOP + '''
            if (request.eAIType == UNITAI_CITY_DEFENSE && request.iUnitId != -1 && !GET_PLAYER(m_eOwner).isHumanPlayer(true))
            {
                const CvUnit* pHzJoin = findUnit(request.iUnitId);
                if (pHzJoin != NULL && pHzJoin->AI_getUnitAIType() == UNITAI_SETTLE)
                {
                    const char* szHzRefusal = NULL;
                    foreach_(CvCity* pHzCity, GET_PLAYER(m_eOwner).cities())
                    {
                        const bool bHzAt = unitX->plot() == pHzCity->plot();
                        const bool bHzGarrison = unitX->AI_isCityGarrison(pHzCity);
                        if (!bHzAt && !bHzGarrison)
                        {
                            continue;
                        }
                        if (pHzCity->AI_isDanger())
                        {
                            szHzRefusal = "its city is in danger";
                            break;
                        }
                        int iHzPromisedStrength = 0;
                        int iHzPromisedHere = 0;
                        for (int iHzK = 0; iHzK < (int)m_advertisingUnits.size(); iHzK++)
                        {
                            if (m_advertisingUnits[iHzK].iContractedWorkRequest == -1 || m_advertisingUnits[iHzK].iUnitId == unitInfo.iUnitId)
                            {
                                continue;
                            }
                            const CvUnit* pHzPromised = findUnit(m_advertisingUnits[iHzK].iUnitId);
                            if (pHzPromised != NULL && pHzPromised->canDefend()
                            && (pHzPromised->plot() == pHzCity->plot() || pHzPromised->AI_isCityGarrison(pHzCity)))
                            {
                                iHzPromisedStrength += pHzPromised->AI_genericUnitValueTimes100(UNITVALUE_FLAGS_DEFENSIVE) / 100;
                                if (pHzPromised->plot() == pHzCity->plot())
                                {
                                    iHzPromisedHere++;
                                }
                            }
                        }
                        if (bHzAt && unitX->canDefend())
                        {
                            int iHzStaying = 0;
                            foreach_(const CvUnit* pHzUnit, pHzCity->plot()->units())
                            {
                                if (pHzUnit != unitX && pHzUnit->getOwner() == m_eOwner && pHzUnit->canDefend()
                                && pHzUnit->getGroup() != pHzJoin->getGroup())
                                {
                                    iHzStaying++;
                                }
                            }
                            if (iHzStaying - iHzPromisedHere < 1)
                            {
                                szHzRefusal = "it is the city's last defender";
                                break;
                            }
                        }
                        const int iHzOwnStrength = (unitX->canDefend() && bHzGarrison) ? unitX->AI_genericUnitValueTimes100(UNITVALUE_FLAGS_DEFENSIVE) / 100 : 0;
                        if (!pHzCity->AI_isDefended(-iHzOwnStrength - iHzPromisedStrength))
                        {
                            szHzRefusal = "its city would be below the defence its AI wants";
                            break;
                        }
                        if (bHzAt && unitX->isMilitaryHappiness() && !pHzCity->AI_isAdequateHappinessMilitary(-1 - iHzPromisedHere))
                        {
                            szHzRefusal = "its city needs it for military happiness";
                            break;
                        }
                    }
                    if (szHzRefusal != NULL)
                    {
                        logContractBroker(1, "     <%S> Horizons r16 R3: unit %d not lent to settler %d: %s", m_ownerName, unitInfo.iUnitId, request.iUnitId, szHzRefusal);
                        continue;
                    }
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
    dict(file='CvContractBroker.cpp', what='findBestUnit: lend only what the city can spare', mode='after',
         func='advertisingUnit* CvContractBroker::findBestUnit(',
         anchor=['const CvUnit* unitX = findUnit(unitInfo.iUnitId);',
                 'if (unitX == NULL || request.eAIType != NO_UNITAI && unitX->AI_getUnitAIType() != request.eAIType)',
                 '{',
                 'continue;',
                 '}'],
         text=R3_BROKER),
]))


if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches16rivals.py'))
