# perf21 items B0 - B5 (AI-civ turn: city sites, upgrades, close borders, events, land targets)

Source read: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild21\Sources` (line numbers below are of that tree).
Profile: `HorizonsDev\bench\perf14\runs\prof_p14_w2932_aiciv.txt` (6 AI-civ phases, 41,628 samples in 129.6 s,
~3.1 ms per sample, ~21.6 s of AI-civ phase per turn).  Script: `items_B.py` (r21patch format).
Self-test: applied to copies of CvPlot.cpp, CvPlayerAI.cpp, CvPlayer.cpp, CvTeamAI.cpp in
`C:\Users\jeffr\HorizonsStore\engine\perf21_scratch_B\Sources` - `--check` "applicable" for all six, real run "applied",
second `--check` "applied already"; the diff was read line by line (C++03, braces, declarations, const).
Compiler check (2026-12-14): on a complete copy of the sources with items_A.py applied first and then all of
items_B.py (A0, A1, B0-B5 all "applied"), `perf21/syntaxcheck.sh` (VC++ 2003, /Zs) reports OK for CvPlayerAI.cpp
(0 warnings), CvPlot.cpp (0), CvTeamAI.cpp (0) and CvPlayer.cpp (1 warning - the unpatched CvPlayer.cpp gives the
same single warning, so it is pre-existing).  Syntax-only: no code was generated, linked or run.

| item | bit | files | neutral | expected saving (AI-civ phase) |
|---|---|---|---|---|
| B0 | - | CvPlot.cpp | yes (a counter nothing reads but B3/B5) | 0 (enabler) |
| B1 | 2 | CvPlayerAI.cpp | yes | ~3-3.5 % (canFound is 3.9 % inclusive) |
| B2 | 32 | CvPlayer.cpp | yes | ~2.9 % of this bench, but one-off: ~3-4 s on the first AI turn after each load, ~0 later |
| B3 | 64 | CvPlayerAI.cpp (+B0) | yes | ~2 % (2.3 % inclusive) |
| B4 | 256 | CvPlayer.cpp | yes | ~1.5 % (canTrigger 2.2 % self) |
| B5 | 512 | CvTeamAI.cpp (+B0) | yes | ~2-2.5 % (3.0 % inclusive) |

Dependencies: B3 and B5 use `g_iHzPlotEpoch21` from B0 - applying B3 or B5 without B0 fails at link time
(unresolved external).  B1, B2, B4 are independent.

---

## B0 - plot epoch (CvPlot.cpp)

`int g_iHzPlotEpoch21` (global, file CvPlot.cpp, external linkage) is incremented:
- after `m_eOwner = eNewValue` in `CvPlot::setOwner` (7275) - the only run-time writer of a plot's owner;
- after `m_ePlotType = eNewValue` in `CvPlot::setPlotType` (7459) and after `m_ePlotType = kTemplate.m_ePlotType` in
  `hzGrowInit` (10126);
- after `m_aiPlayerCityRadiusCount[eIndex] += iChange` in `changePlayerCityRadiusCount` (10831) - the only run-time
  writer of the radius counts (CvMap.cpp 1659 and CvPlot.cpp 9815/9866 go through it);
- in `uninit` (after the radius array is freed), in `reset` (after `m_eOwner = NO_PLAYER; m_ePlotType = PLOT_OCEAN;`),
  and in `read` after the radius array is read (owner and plot type are read before it).  The constructor, `init`,
  `hzGrowInit`, `new CvPlot[]` in CvMap (216, 1515) and every load go through reset / uninit.

Writers I checked and why they are covered: `grep m_eOwner|m_ePlotType|m_aiPlayerCityRadiusCount` over all sources -
CvPlot.cpp only (the fields are protected; the friends CvPathPlotInfoStore / CvGameTextMgr do not write them).
`copyVisualHostState` (15974/15975) writes them on visual proxy plots, which are "never part of CvMap" (CvPlot.h 1334)
and so never seen by `plotByIndex`; left without a bump.  No memcpy of plots in CvMap.cpp.
Bumps are placed AFTER the write, so a cache filled before the write carries the old epoch and is refused after it.
Neutral: nothing in the game reads the counter.

## B1 - canFound memoised during one found-value pass (bit 2)

Slow: `calculateCitySites` (CvPlayerAI.cpp 25014) is 15.3 % inclusive.  It runs `AI_updateFoundValues(false, NULL)`
(1175) = `AI_foundValue` for every revealed plot, then `AI_updateCitySites` (24960) which re-values the ring around
each of up to 4 chosen sites (`AI_recalculateFoundValues`, 24894).  Apart from `AI_bonusVal` (item A1, not mine) the
biggest piece is `AI_foundValue -> AI_countDeadlockedBonuses (23409) -> CvPlayer::canFound (6330)`: 3.9 % inclusive.
For each candidate site, countDeadlocked visits every resource plot 4..2*MIN_CITY_DISTANCE away and asks canFound of
all 37 plots in that resource's city radius; canFound ends with a rect scan for cities (`any_of(rect(iRange))`).
Neighbouring candidate sites ask about the same plots, so each plot is asked dozens of times per pass.

Patch: a file-static memo (one `signed char` per plot index: unknown / false / true) owned by an RAII scope
`HzFoundMemoScope` that is opened in `calculateCitySites` (inside its re-entrancy guard) and in the non-clearing path
of `AI_updateFoundValues`.  `hzCanFoundMemo(player, x, y)` answers `canFound(x, y, false)` from the memo while a scope
of that player is open on the current map, and calls canFound itself otherwise.  It replaces the canFound calls in
`AI_foundValue` (2220, `canFound(iX, iY)` = bTestVisible false) and `AI_countDeadlockedBonuses` (23439).

Neutral, because: canFound is a pure function of the player (team, city count, city limit, one-city challenge, canFoundOnPeaks),
the plot (impassable, peak, claiming owner, feature, owner, terrain, coast, fresh water) and the cities in the rect.
Inside a pass nothing writes any of those: the pass writes only plot found values (`setFoundValue`) and area best
values, calls `AI_bonusVal` (no plot / city / team writes; A1's notes: no side effect) and has no random numbers and
no Python.  The memo is keyed by plot index of the wrapped plot (canFound reads only `GC.getMap().plot(iX, iY)` and
what hangs off it), sized at the outermost scope's start (`numPlots`), checked against the map pointer (multi-map), and
dropped when the outermost scope closes - it never lives into game play, so no new game / load / turn / city
invalidation is needed.  A scope of another player opened inside one (possible via `CvArea::getBestFoundValue`)
is not memoised.  With the bit set the scope never opens and `hzCanFoundMemo` is exactly `canFound(x, y, false)`.

Expected: canFound calls drop to at most one per plot per pass; ~3-3.5 % of the phase.
Risks: a future change making canFound depend on something the pass writes (found values) - none today.

Why `m_bCitySitesNotCalculated` comes back within a turn (asked): only `AI_updateFoundValues(true)` sets it (1183);
during play its only caller is `AI_doTurnUnitsPre` (541; the others are game start / starting plots / advanced start /
`CvPlayer::recalculateModifiers` at 28895 / Python).  Per player turn the order is
`doTurn` (cities: `AI_chooseProduction -> AI_getNumAreaCitySites`) then `doTurnUnits` (clear) then unit moves
(`AI_settleMove -> AI_getNumCitySites`).  So a player computes at most twice per turn: once in the city phase if no
unit asked after last turn's clear, and once in the unit phase after this turn's clear.  Not a bug, and not neutral to
skip: culture, borders, events and city growth change between the two.

## B2 - CvUpgradeCache built without enumerating paths (bit 32)

Slow: `CvUpgradeCache::init` (CvPlayer.cpp 85) - for each of 2,418 unit types, `populateUpgradeChain` (111) recurses
along every upgrade PATH, scanning the whole direct-upgrade vector at every step and with no visited set.  The number
of paths grows exponentially with the depth of the upgrade tree.  2.9 % inclusive (1,201 samples ~ 3.7 s).

Why "again and again": it is not per turn.  `m_upgradeCache` (CvPlayer.h 2360, mutable scoped_ptr) is created on the
first `upgradeAvailable` call and reset only in `CvPlayer::uninit` (652), i.e. once per player per new game / load.
The bench loads a save and profiles the next 6 turns, so the first `AI_goldToUpgradeAllUnits` of each of ~17 players
builds it once (~0.2 s each).  Real game: a few seconds on the first AI turn after every load; nothing later.

Patch: `initClosure()`: adjacency lists of direct upgrades, then per base unit an explicit-stack walk that expands
each unit type at most once (`aiExpandedFor[type] == base`), inserting `(base, target)` for every out-edge of every
expanded type.  `upgradeAvailable` calls `initClosure()` unless bit 32 is set (then the old `init()`).

Neutral: the old set is { (base, to(e)) : e an out-edge of a type reachable from base over >= 0 edges }; the new walk
expands exactly the types reachable from base (base itself first) and inserts the targets of all their out-edges -
the same set.  Targets outside 0..numUnits-1 are inserted but not expanded; the old code recursed into them and found
no edges (every edge's `eFrom` is a valid index), so the same.  (A cycle would make the old code overflow the stack;
the new one terminates.)  The set is a private hash_set read only by `find()`, so insertion order is irrelevant.
Lookup cost unchanged.

## B3 - stolen city radius plots counted once for all owners (bit 64, needs B0)

Slow: `AI_getCloseBordersAttitude` (CvPlayerAI.cpp 7015) caches per other player in `m_aiCloseBordersAttitudeCache`,
which `AI_invalidateCloseBordersAttitudeCache` sets to MAX_INT in `AI_doTurnPre` (449) - every turn of every player.
Each re-fill calls `AI_calculateStolenCityRadiusPlots` (6993), a walk over all 30,832 plots, once per other player
asked (attitude is asked about every met player).  2.3 % inclusive, 1.8 % self.

Patch: file-static per counting player: `aiCount[owner]` = plots of that owner with `isPlayerCityRadius(me)`, filled
by one walk, plus the key it was filled under: `g_iHzPlotEpoch21`, game turn, `numPlots`, `&GC.getMap()`.  The
function returns `aiCount[ePlayer]` if the key still matches, else re-walks.  Bit 64 or ePlayer out of 0..MAX_PLAYERS-1:
old loop.

Neutral: the old result is #{plots : owner == ePlayer && radiusCount[me] > 0}; the table holds the same number for
every owner, filled by the same predicate.  It reads only plot owners and radius counts (plus the plot set), and any
change of either bumps the epoch after the write (B0); new game / load reset every plot (bump); map growth changes
numPlots and resets plots; a map switch changes the pointer.  The attitude cache itself is untouched (still dropped
every turn, as before).
Expected: one walk per player per "burst" of attitude questions instead of one per other player: ~2 %.
Risk: a writer of plot owner / radius counts outside CvPlot.cpp in the future (today there is none).

## B4 - event plot pick: cheap rejections inline (bit 256)

Slow: `CvPlayer::doEvents` (22798) calls `initTriggeredData` (21093) for every trigger with weight > 0 when the
per-turn event roll passes; for a non-city trigger that needs plots it walks all plots calling `CvPlot::canTrigger`
(14489) (2.2 % self, 3.9 % inclusive for initTriggeredData).  XML (all 49 EventTriggerInfos files, 1,207 triggers): 203
do this full-map walk (iNumPlotsRequired > 0, not bPickCity); 179 of them are `bOwnPlot`, none of the other 24 sets a
PlotType, so for those 24 the patch saves nothing.

Patch: in the full-map loop only (21264), test `isOwnPlot() && owner != me` and `getPlotType() != NO_PLOT && plot type
differs` inline (the first two tests of canTrigger, the same expressions) and skip the call when either fails.  The
37-plot pick-city loop is unchanged.  Bit 256: the old loop.

Neutral: canTrigger is const with no side effects and no random numbers; the skipped plots are exactly those for which
it returns false at its first two tests, so apPlots gets the same plots in the same order and the following
`getSorenRandNum(apPlots.size(), "Event pick plot")` draws the same number.  No check was moved across a random call.
Expected: most of canTrigger's self time for the 179 own-plot triggers: ~1.5 %.

## B5 - adjacent land plots counted once for all teams (bit 512, needs B0)

Slow: `CvTeamAI::AI_calculateAdjacentLandPlots` (CvTeamAI.cpp 551), via `AI_isLandTarget` (727) from the close-borders
attitude (CvPlayerAI 7034), AI_doWar (4331-4440), vassal / peace logic: a walk over all plots per (team, other team)
question.  3.0 % inclusive, 1.7 % self.

Patch: file-static per counting team: `aiCount[team]` = land plots owned by `team` (team != me) with
`isAdjacentTeam(me, true)` - the original per-plot test - filled by one walk, plus its key: epoch (B0), game turn,
numPlots, map pointer, and every player's team (`aiPlayerTeam[51]`, compared exactly at each call).  Bit 512, eTeam
outside 0..MAX_TEAMS-1 or eTeam == me: old loop.

Neutral: for valid eTeam != me the old count is #{plots : !water && getTeam() == eTeam && isAdjacentTeam(me, true)};
the table applies the same test to every owned land plot and files it under its team (unowned plots have NO_TEAM and
never count for a valid eTeam).  The test reads plot owners and plot types of the plot and its neighbours (epoch),
each owner's team (compared), and map geometry (fixed per map; new map = plots reset = bump).
Expected: ~2-2.5 %.  Worst case (one question per epoch) a walk costs somewhat more than one old call, because the
adjacency test runs for all owned land plots instead of one team's; the profile's call pattern (many teams asked in a
row in AI_doWar / attitude) favours the table.
Risk: as B3 (writers outside CvPlot.cpp), plus a player's team changing - covered by the exact team comparison.

---

## Looked at and rejected

- Skipping the city-phase `calculateCitySites` when the unit phase will recompute anyway: not neutral (the two see
  different states - culture, borders, events, new units in between).
- Making `AI_updateFoundValues` keep values across turns: not neutral (values depend on many inputs).
- Moving cheap, random-free rejections of `initTriggeredData` (population, units global, buildings global...) before
  the plot walk: would skip the "Event pick plot" draw in cases where the old code drew it and then rejected - changes
  the synchronised random sequence.  Rejected.
- `AI_foundValue` hoisting greed / easy-culture loops (traits, processes, specialists, 8,449 buildings) per pass, the
  per-call 895-int `paiBonusCount` vector and its final 895-loop (incremental counting would be identical): neutral but
  AI_foundValue's whole self time is 0.6 %; below the 1 % bar, left for later.
- `AI_countDeadlockedBonuses` early exit when the value is already below the final divisor: identical but rarely hit.
- `AI_updateFoundValues` linear `any_of_equal(aUncalculatedAreas, area)` per plot: 0.37 % self; skipped.
- `CvUpgradeCache` hash (`from ^ to`, at most 4,096 distinct values for 2,418 types) and sharing one cache between
  players: lookups are 0.15 %; sharing needs its own invalidation and B2 makes the per-player build cheap.
- B5 as a reverse walk (from our land plots to their neighbours, cheaper still): relies on adjacency being symmetric
  (true for wrap maps of width/height >= 2), chose the forward per-plot test, which is the original predicate verbatim.
- `CvPlayer::canTrigger` (player-level) `getOtherPlayerShareBorders` full-map walk: 0.36 % self; skipped.
- `AI_getCloseBordersAttitude` team / vassal early return is not cached: trivial cost.
