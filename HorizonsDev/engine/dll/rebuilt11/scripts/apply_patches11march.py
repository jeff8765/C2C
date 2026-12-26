# -*- coding: ascii -*-
"""Engine rebuilt11: cheaper marches of barbarian-type units toward their target city (2026-11-19).

Measured on the player's Giant Sol game, turn 906 (bench\\out\\tp_n1, sampler window on the Neanderthal and barbarian
phases, 92 % of the stacks rebuilt): CvUnitAI::AI_barbAttackMove takes about 0.9 s per turn for 76 Neanderthals and
107 barbarians, nearly all of it in AI_goToTargetCity -> CvPathGenerator::generatePath: every unit searches a path
across the map to each of the up to eight plots next to its area's target city, every turn, only to walk one turn
of the best one.  A further 0.3 s is AI_pickTargetCity filling a 25-plot reachable set for groups that cannot pick
a city anyway.

The user (2026-11-19): "Let's take on the Neanderthal and barbarian pathing.  It's okay if the exact paths change as
long as the spirit is the same."

1. AI_pickTargetCity: a barbarian-type (NPC) group of fewer than three units is refused every candidate city by the
   function's own stack rule (getNumUnits() < 3 + iPathTurns / 5), after the path to each has been searched.  Such a
   group now leaves right after the look at the cities other groups already picked this turn (which has no stack
   rule).  Same answer as before, without the reachable-set flood and the searches.
2. AI_goToTargetCity, NPC land units, target more than a few turns away: the full evaluation (a path to every plot
   next to the city, choice by defence / river / path length) still decides - but it also remembers where its best
   path stands two to four turns on (by unit id, so that the units do not all re-plan in the same turn).  On the
   following turns the unit only searches the short path to that waypoint and walks one turn of it, with the same
   danger test for the plot where the turn ends.  At the waypoint, after the time is up, when the target city
   changes, or when the short path fails or ends in danger, the full evaluation runs again.  Near the city (a path
   of fewer than waypoint turns + 3) nothing is remembered: the approach is evaluated in full every turn as before.
   Everything else of the unit's turn (attacks, pillaging, merging, healing ...) runs every turn as before.
   The memory is not saved; it is emptied with the other unit AI caches when a game starts or loads.

    python apply_patches11march.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches11march.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv
TAG = 'Horizons march memory (rebuilt11)'


def tabs(text):
    out = []
    for line in text.split('\n'):
        n = 0
        while line.startswith('    ', n * 4):
            n += 1
        out.append('\t' * n + line[n * 4:])
    return out


GLOBALS = tabs('''
// ''' + TAG + ''': see HorizonsDev\\engine\\apply_patches11march.py.  Where the best path of a barbarian-type
// unit toward its target city stands a few turns on; until then AI_goToTargetCity only searches the way to there.
struct HzMarch
{
    int iTargetX;   // the city the full evaluation was made for
    int iTargetY;
    int iWayX;      // the waypoint
    int iWayY;
    int iExpires;   // last game turn on which the waypoint may be used
};
static std::map<std::pair<int, int>, HzMarch> g_hzMarch;    // (owner, unit id) -> waypoint''')

EARLY_OUT = tabs('''    // ''' + TAG + ''': every candidate below is refused to a barbarian-type group of fewer than three
    // units (the stack rule "getNumUnits() < 3 + iPathTurns / 5"), after the path to it has been searched - so leave now
    if (pBestCity == NULL && isNPC() && getGroup()->getNumUnits() < 3)
    {
        return NULL;
    }''')

USE_WAY = tabs('''        // ''' + TAG + ''': a barbarian-type land unit on a long march walks toward the waypoint its last full
        // evaluation left, and only evaluates in full again there, when the time is up or when the way is shut or dangerous
        const bool bHzMarch = isNPC() && 0 == (iFlags & MOVE_THROUGH_ENEMY) && getDomainType() == DOMAIN_LAND;
        bool bHzStore = bHzMarch;
        const int iHzTurns = 2 + (getID() % 3);
        const std::pair<int, int> hzKey((int)getOwner(), getID());
        const CvPlot* pHzWay = NULL;
        if (bHzMarch)
        {
            std::map<std::pair<int, int>, HzMarch>::iterator itMarch = g_hzMarch.find(hzKey);
            if (itMarch != g_hzMarch.end())
            {
                const HzMarch kMarch = itMarch->second;
                g_hzMarch.erase(itMarch);
                const CvPlot* pWay = GC.getMap().plot(kMarch.iWayX, kMarch.iWayY);
                int iWayTurns = 0;
                if (kMarch.iTargetX == pTargetCity->getX() && kMarch.iTargetY == pTargetCity->getY()
                && GC.getGame().getGameTurn() <= kMarch.iExpires
                && pWay != NULL && !atPlot(pWay) && AI_plotValid(pWay) && !pWay->isVisibleEnemyUnit(this)
                && generatePath(pWay, iFlags, true, &iWayTurns, iHzTurns + 2))
                {
                    const CvPlot* pWayTurnPlot = getPathEndTurnPlot();
                    if (pWayTurnPlot != NULL && !atPlot(pWayTurnPlot))
                    {
                        bool bWayAcceptable;
                        if (getGroup()->getNumUnits() < 3)
                        {
                            bWayAcceptable = !exposedToDanger(pWayTurnPlot, 60);
                        }
                        else
                        {
                            const int iTotalEnemyStrength = pWayTurnPlot->getVisibleEnemyStrength(getOwner(), 1);
                            const int iOurStrength = plot()->plotStrength((UnitValueFlags)(UNITVALUE_FLAGS_OFFENSIVE | UNITVALUE_FLAGS_DEFENSIVE), NULL, -1, -1, getOwner());
                            bWayAcceptable = (iOurStrength > 2 * iTotalEnemyStrength);
                        }
                        if (bWayAcceptable)
                        {
                            if (pWayTurnPlot != pWay)
                            {
                                g_hzMarch[hzKey] = kMarch;  // not there yet: keep it for the next turn
                            }
                            return getGroup()->pushMissionInternal(MISSION_MOVE_TO, pWayTurnPlot->getX(), pWayTurnPlot->getY(), iFlags);
                        }
                    }
                }
            }
        }''')

CAPTURE = tabs('''                            // ''' + TAG + ''': where this path stands iHzTurns turns on
                            const CvPlot* pHzCandidate = NULL;
                            if (bHzStore && iPathTurns >= iHzTurns + 3)
                            {
                                const CvPath& kHzPath = getGroup()->getPath();
                                for (CvPath::const_iterator itHz = kHzPath.begin(); itHz != kHzPath.end(); ++itHz)
                                {
                                    if (itHz.turn() > iHzTurns)
                                    {
                                        break;
                                    }
                                    pHzCandidate = itHz.plot();
                                }
                            }''')

STORE = tabs('''                // ''' + TAG + ''': remember the waypoint of the chosen path
                if (bHzStore && pHzWay != NULL && pHzWay != pBestPlot && !pTargetCity->at(pHzWay))
                {
                    if (g_hzMarch.size() > 4096)
                    {
                        g_hzMarch.clear();
                    }
                    HzMarch kNewMarch;
                    kNewMarch.iTargetX = pTargetCity->getX();
                    kNewMarch.iTargetY = pTargetCity->getY();
                    kNewMarch.iWayX = pHzWay->getX();
                    kNewMarch.iWayY = pHzWay->getY();
                    kNewMarch.iExpires = GC.getGame().getGameTurn() + iHzTurns;
                    g_hzMarch[hzKey] = kNewMarch;
                }''')


def find_one(lines, start, end, text, what):
    hits = [k for k in range(start, end) if lines[k].strip() == text]
    if len(hits) != 1:
        raise ValueError('%s: %r found %d times' % (what, text, len(hits)))
    return hits[0]


def func_range(lines, head):
    hits = [k for k, l in enumerate(lines) if l.startswith(head)]
    if len(hits) != 1:
        raise ValueError('function head %r found %d times' % (head, len(hits)))
    end = hits[0]
    while not lines[end].startswith('}'):
        end += 1
    return hits[0], end


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    path = os.path.join(src, 'CvUnitAI.cpp')
    raw = io.open(path, encoding='latin-1', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.split(nl)
    if any(TAG in l for l in lines):
        print('applied already : CvUnitAI.cpp')
        return
    try:
        # work from the bottom of the file upward so that earlier line numbers stay valid
        # --- AI_goToTargetCity
        s, e = func_range(lines, 'bool CvUnitAI::AI_goToTargetCity(int iFlags, int iMaxPathTurns, const CvCity* pTargetCity)')
        k_push = find_one(lines, s, e, 'return getGroup()->pushMissionInternal(MISSION_MOVE_TO, pBestPlot->getX(), pBestPlot->getY(), iFlags);', 'mission push')
        k_set = find_one(lines, s, e, 'pBestPlot = endTurnPlot;', 'best plot')
        k_end = find_one(lines, s, e, 'const CvPlot* endTurnPlot = getPathEndTurnPlot();', 'end turn plot')
        k_flag = find_one(lines, s, e, 'bNeedToPathThroughEnemy = true;', 'through enemy')
        k_prof = find_one(lines, s, e, 'PROFILE("CvUnitAI::AI_targetCity plot attack");', 'profile line')
        ind = lambda k: lines[k][:len(lines[k]) - len(lines[k].lstrip())]
        lines[k_push:k_push] = STORE
        lines[k_set + 1:k_set + 1] = [ind(k_set) + 'pHzWay = pHzCandidate; // ' + TAG]
        lines[k_end + 1:k_end + 1] = CAPTURE
        lines[k_flag + 1:k_flag + 1] = [ind(k_flag) + 'bHzStore = false; // ' + TAG + ': a way through the enemy is not remembered']
        lines[k_prof:k_prof] = USE_WAY
        # --- AI_pickTargetCity
        s, e = func_range(lines, 'CvCity* CvUnitAI::AI_pickTargetCity(int iFlags, int iMaxPathTurns, bool bHuntBarbs)')
        k_set2 = find_one(lines, s, e, 'CvReachablePlotSet plotSet(getGroup(), iFlags);', 'plot set')
        lines[k_set2:k_set2] = EARLY_OUT
        # --- the cache and its clearing
        s, e = func_range(lines, 'void CvUnitAI::AI_clearCaches()')
        k_clr = find_one(lines, s, e, 'eCachedAttackOddsPlayer = NO_PLAYER;', 'clear caches')
        lines[k_clr + 1:k_clr + 1] = ['\tg_hzMarch.clear(); // ' + TAG]
        k_glob = find_one(lines, 0, 200, 'static PlayerTypes eCachedAttackOddsPlayer = NO_PLAYER;', 'statics')
        lines[k_glob + 1:k_glob + 1] = GLOBALS
    except ValueError as err:
        raise SystemExit('!!! NOT APPLICABLE: %s - nothing written' % err)
    if CHECK:
        print('applicable      : CvUnitAI.cpp (cache, AI_clearCaches, AI_pickTargetCity, AI_goToTargetCity x5)')
        return
    io.open(path, 'w', encoding='latin-1', newline='').write(nl.join(lines))
    print('applied         : CvUnitAI.cpp (cache, AI_clearCaches, AI_pickTargetCity, AI_goToTargetCity x5)')


if __name__ == '__main__':
    main()
