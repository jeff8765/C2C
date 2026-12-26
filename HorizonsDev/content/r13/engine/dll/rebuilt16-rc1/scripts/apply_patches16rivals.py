# -*- coding: ascii -*-
"""Engine rebuilt16, the rivals patch (round 13 "Deep Time", DECISIONS_R13 24, 2026-12-05).

Built on the rebuilt15b source (= c2cbuild15 = round 12's rc5).  Every item acts only for an AI SEAT in the early game:
    not a human seat, not a seat a human left to autoplay (isHumanPlayer(true)), not an NPC (animals / barbarians),
    fewer than 4 cities, current era <= 2 (C2C_ERA_PREHISTORIC / ANCIENT / CLASSICAL).
Outside that gate the engine behaves exactly as rebuilt15b.  No save-format change (no new member, no new stream field).

  R1  (decision 24 a) CvCityAI::AI_chooseProduction: while the seat has no settler-kind unit alive or in production,
      can train one, and its area holds a city site above the AI's minimum found value, its best producing city(ies)
      choose the settler BEFORE the "really easy production" building, the hunter, the worker and the other building
      branches - with the escort it needs first, by the game's own "extra quick defender" rule (Fuyu's condition,
      reduced to 0 settlers).  Log (city level 2): "(Horizons r16 R1) early settler first", and the unit-choice lines
      with the reasons "Horizons r16 early escort" / "Horizons r16 early settler".
  R2  (decision 24 b) CvUnitAI::AI_settleMove: a settler-kind unit older than max(10, 10 * speed% / 100) turns (60 at
      Snail) whose group is below the escort strength no longer waits: unescorted it goes to the best reachable city
      site that is inside or next to its own borders; with any defender in its group (e.g. one spare defender R3
      brought) it goes to the best reachable site.  Log (unit level 2): "(Horizons r16 R2)".
  R3  (decision 24 c, the root cause of Carthage's idle Tribe) CvUnitAI::AI_settleMove: the settler's escort request
      asked the contract broker for a unit of AI type UNITAI_ESCORT only; no city AI ever trains a UNITAI_ESCORT unit
      (unit tendering is compiled out) and CvContractBroker::findBestUnit skips every advertiser of another AI type, so
      a seat without an escort-AI unit in the area can never be answered and the settler returns at the request every
      turn, forever.  Now such a seat asks for a UNITAI_CITY_DEFENSE unit (only the city's spare defenders advertise:
      AI_cityDefenseMove calls processContracts after AI_guardCityMinDefender / AI_guardCity).  Seats that have an
      escort-AI unit in the area ask as before.  Log (unit level 2): "(Horizons r16 R3)" once per turn per waiting settler.

    python apply_patches16rivals.py --src=<copy>\\Sources [--check] [--only=..|--skip=..] [--list]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r16patch import apply_items, marker

M = dict((k, marker(k)) for k in ('R1', 'R2', 'R3'))
TOP = 'see HorizonsDev\\content\\r13\\engine\\apply_patches16rivals.py'
GATE = 'AI seat (not human, not autoplayed human, not NPC), fewer than 4 cities, era <= 2 (Classical)'
ITEMS = []


def seat_helper(item, name, comment):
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
}
'''


# ---------------------------------------------------------------------------------------------------------------------
# R1: early settler first
# ---------------------------------------------------------------------------------------------------------------------
R1_BLOCK = '''    // ''' + M['R1'] + ''' (DECISIONS_R13 24 a): early settler first, with the escort it needs - ''' + TOP + '''
    // An AI seat of the early game with no settler-kind unit alive or in production, that can train one and has a city
    // site in this area above its minimum found value, chooses the settler here, before the building / hunter / worker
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
        if (iAreaBestFoundValue > iHzMinFoundValue)
        {
            if (gCityLogLevel >= 2)
            {
                logBBAI("      City %S (Horizons r16 R1) early settler first: cities %d, area sites %d, best value %d > min %d, military %d, city defenders %d",
                    getName().GetCString(), player.getNumCities(), iNumAreaCitySites, iAreaBestFoundValue, iHzMinFoundValue,
                    player.getNumMilitaryUnits(),
                    plot()->plotCount(PUF_canDefendGroupHead, -1, -1, NULL, eOwner, NO_TEAM, PUF_isCityAIType));
            }
            if (player.getNumMilitaryUnits() <= 1 + player.getNumCities()
            || iNumCitiesInArea <= 3 && plot()->plotCount(PUF_canDefendGroupHead, -1, -1, NULL, eOwner, NO_TEAM, PUF_isCityAIType) <= 1)
            {
                if (AI_chooseUnit("Horizons r16 early escort", UNITAI_CITY_DEFENSE))
                {
                    return;
                }
                CvUnitSelectionCriteria hzCriteria;
                hzCriteria.m_bIgnoreNotUnitAIs = true;
                if (AI_chooseUnit("Horizons r16 early escort (any unit)", UNITAI_CITY_DEFENSE, -1, -1, -1, &hzCriteria))
                {
                    return;
                }
            }
            if (AI_chooseUnit("Horizons r16 early settler", UNITAI_SETTLE))
            {
                return;
            }
            if (gCityLogLevel >= 2)
            {
                logBBAI("      City %S (Horizons r16 R1) found no settler-kind unit to train", getName().GetCString());
            }
        }
    }
'''

ITEMS.append(('R1', 'early settler first (decision 24 a)', [
    dict(file='CvCityAI.cpp', what='seat gate', mode='before',
         anchor=['void CvCityAI::AI_chooseProduction()'],
         text=seat_helper('R1', 'hzR16R1Seat', 'early settler first')),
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
        // best reachable site inside or next to its own borders; with any defender in its group it goes to the best
        // reachable site.  Otherwise (nothing in reach) the escort request below follows as before.
        if (hzR16R2Seat(GET_PLAYER(getOwner())) && !isCargo()
        && (!getGroup()->canDefend() || getGroup()->getStrength() <= AI_minSettlerDefense()))
        {
            const int iHzWaited = GC.getGame().getGameTurn() - getGameTurnCreated();
            const int iHzLimit = std::max(10, 10 * GC.getGameSpeedInfo(GC.getGame().getGameSpeedType()).getSpeedPercent() / 100);
            if (iHzWaited > iHzLimit)
            {
                const CvPlayerAI& kHzOwner = GET_PLAYER(getOwner());
                const bool bHzEscorted = getGroup()->canDefend();
                CvPlot* pHzBestPlot = NULL;
                int iHzBestValue = 0;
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
                if (gUnitLogLevel >= 2)
                {
                    logBBAI("	Settler (%d) of player %d at (%d,%d) (Horizons r16 R2): waited %d turns (limit %d), %s, group strength %d of %d, target %d,%d",
                        getID(), getOwner(), getX(), getY(), iHzWaited, iHzLimit, bHzEscorted ? "escorted" : "unescorted",
                        getGroup()->getStrength(), AI_minSettlerDefense(),
                        pHzBestPlot ? pHzBestPlot->getX() : -1, pHzBestPlot ? pHzBestPlot->getY() : -1);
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
            }
        }

'''

ITEMS.append(('R2', 'a settler that waited too long goes (decision 24 b)', [
    dict(file='CvUnitAI.cpp', what='seat gate', mode='before',
         anchor=['void CvUnitAI::AI_settleMove()'],
         text=seat_helper('R2', 'hzR16R2Seat', 'a settler that waited too long goes')),
    dict(file='CvUnitAI.cpp', what='AI_settleMove: waited settler goes', mode='before', func='void CvUnitAI::AI_settleMove()',
         anchor=['if (!getGroup()->canDefend() || getGroup()->getStrength() <= AI_minSettlerDefense())',
                 '{',
                 "// If we're already in a city advertise for an escort"],
         text=R2_BLOCK),
]))


# ---------------------------------------------------------------------------------------------------------------------
# R3: the escort request can be answered
# ---------------------------------------------------------------------------------------------------------------------
R3_BLOCK = '''                    // ''' + M['R3'] + ''' (DECISIONS_R13 24 c): the escort request can be answered - ''' + TOP + '''
                    // findBestUnit (CvContractBroker.cpp) skips every advertiser whose AI type is not the request's, and
                    // no city AI trains UNITAI_ESCORT units (unit tendering is compiled out): a seat without one in the
                    // area asks for a spare city defender instead (AI_cityDefenseMove advertises only spare defenders).
                    const UnitAITypes eHzEscortAI =
                    (
                        hzR16R3Seat(GET_PLAYER(getOwner()))
                        && GET_PLAYER(getOwner()).AI_totalAreaUnitAIs(area(), UNITAI_ESCORT) == 0
                        ? UNITAI_CITY_DEFENSE : UNITAI_ESCORT
                    );
                    if (gUnitLogLevel >= 2 && hzR16R3Seat(GET_PLAYER(getOwner())))
                    {
                        logBBAI("	Settler (%d) of player %d at (%d,%d) (Horizons r16 R3): requests an escort of AI type %s, group strength %d, needs more than %d, age %d turns",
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

ITEMS.append(('R3', 'the escort request can be answered (decision 24 c, Carthage root cause)', [
    dict(file='CvUnitAI.cpp', what='seat gate', mode='before',
         anchor=['void CvUnitAI::AI_settleMove()'],
         text=seat_helper('R3', 'hzR16R3Seat', 'the escort request can be answered')),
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
]))


if __name__ == '__main__':
    sys.exit(apply_items(ITEMS, sys.argv, 'apply_patches16rivals.py'))
