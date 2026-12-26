# Engine `rebuilt16` - the rivals patch (round 13 "Deep Time", engineer `r13-rivals`, 2026-12-05)

Brief: DECISIONS_R13 24 (and 18). **Current candidate: rc3 - read section 10 first** (section 9 = rc2, sections 2-8
describe rc1; section 2 has an erratum on unit tendering; the review of rc2 and its status are at the end). Paths: `HZ` = `<mod>\HorizonsDev`, `R13E` = `HZ\content\r13\engine`,
`T15` = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15` (read only, = rebuilt15b), `T16` = `...\c2cbuild16` (my tree).
Line numbers marked T15 are of the unpatched source, T16 of the patched one.

## 0. The source tree

- `T15\Build\FinalRelease\CvGameCoreDLL.dll` sha1 `6e189f3f0a7f...` = round 12's rc5 = the installed `rebuilt15b`, so
  `T15\Sources` is the rebuilt15b source.
- C: had 184 GB free. `T15` copied to `T16` with robocopy (13,706 files, 1.537 GB). `T15` was not touched.
- **Trap found (new):** `Build\unity\Unity*.cpp` of the copy hold ABSOLUTE `#include "C:\...\c2cbuild15\Sources\..."`
  lines. A build that reused them would compile the UNPATCHED `T15` sources into the `T16` DLL. I deleted them in `T16`
  before the build; FBuild regenerated them (checked: `#include "C:\...\c2cbuild16\Sources\_precompile.cpp"`). Do the same
  after every future tree copy.
- Proof: a fresh copy of `T15\Sources` + `apply_patches16rivals.py` = `T16\Sources`, 857 files, 0 differing.
  Against `T15`: 2 files changed (`CvCityAI.cpp`, `CvUnitAI.cpp`), +168 / -1 lines. No header changed.

## 1. The scripts

All in `R13E`. `r16patch.py` = round 12's `r15patch.py` with the marker `Horizons r16 <id>` (nothing else differs);
anchored edits, all-or-nothing per item, "applied already" on a second run.

    python apply_patches16rivals.py --src=<copy>\Sources [--check] [--only=R1,R3 | --skip=R2] [--list]
    bash build16.sh <tag>      (builds T16 FinalRelease, log T16\build<tag>_FinalRelease.log, last line exit=<n>)

Items R1, R2, R3 are independent (each carries its own gate helper); the release candidate has all three.

## 2. The cause of Carthage's idle Tribe (decision 24 c) - found

Carthage (player 17, leader Dido, 3 cities) has one Tribe at (96,37), its capital, made at turn 1607. In test A
(`HZ\bench\out\r13_A1a\logs`):
- `BBAI.log` 3820-3856: "begin Update City Sites (min. value: 0)", 4 sites (best (89,40), 30,536) - asked for by the
  Tribe's `AI_settleMove`; right after it `ContractBroker.log` 632: "Adding new work request, index 1 with priority 600"
  (600 = HIGHEST_PRIORITY_ESCORT_PRIORITY, `CvContractBroker.h` 67; the only priority-600 request with this owner and
  turn is the settler's escort request).
- From then on "<Dido>Current Work requests: 1" at every turn start (lines 1466, 2255, 3097, 3897, 4797): the request
  is never fulfilled.
- Carthage's city defenders at (96,37) ARE looking for work (Slinger 8212, Stone Axemen 8195 / 24576, Stone Spearman
  24584: "is asking for work" / "already exists in worklist"), yet there is not one "<Dido> Assessed unit" line in the 5
  turns (441 such lines for other owners).
- No "requesting defensive escort" line in BBAI.log because that line is logged only at unit log level 3
  (T15 `CvUnitAI.cpp` 2134); the bench ran at level 2. That is the "no logged reason".

The engine path (T15):
1. `CvUnitAI::AI_settleMove` 2124-2160: the Tribe (iCombat 0, cannot defend) sits in its own city with group strength
   0 <= `AI_minSettlerDefense()` (2209-2221: combat of the best buildable UNITAI_CITY_DEFENSE unit, x2 while the team is at
   war with a non-NPC team) -> once per turn `advertiseWork(600, OFFENSIVE_UNITCAPABILITIES, x, y, this, UNITAI_ESCORT,
   AI_minSettlerDefense())` (2147-2155) and `return`. It never reaches `AI_found`.
2. `CvContractBroker::findBestUnit` 786: `if (unitX == NULL || request.eAIType != NO_UNITAI &&
   unitX->AI_getUnitAIType() != request.eAIType) continue;` - every advertiser that is not a UNITAI_ESCORT unit is skipped
   (before the "Assessed" log line).
3. Escort-AI units are rare: `CvCityAI.cpp` has no land UNITAI_ESCORT choice of its own (only UNITAI_ESCORT_SEA). The
   only maker is unit tendering - **ERRATUM (rc2): tendering IS compiled in** (`#define USE_UNIT_TENDERING`,
   `CvContractBroker.h` 12; rc1's paper said the opposite, wrongly): `CvContractBroker::finalizeTenderContracts` can have
   a city build a unit for an open request, but a city bids only with its own build priority
   (`advertiseTender(this, AI_getBuildPriority())`, CvCity.cpp 1353; request 600 needs a bid <= 600) - so it happens
   seldom: on rebuilt15b Carthage's request was answered after 45 turns in r13_R1b, in the player's game not in 280.
   `AI_EscortMove` itself carries the note "TBTask: These need to be inspired to go join workers and settlers that need
   escorting".
4. Carthage owns no UNITAI_ESCORT unit (its units: city defense 17, hunter 2, see-invisible 1, merchant 13, subdued
   animal 3). Celts, Egypt, France and Siam DO own some (3 / 2 / 1 / 3) - the Celts' Settler did move in test A. How
   units come to have UNITAI_ESCORT is UNVERIFIED (no city choice; probably a unit-AI pick at creation).
5. The other land units that would join a settler without a contract (`AI_group(... UNITAI_SETTLE ...)` in
   AI_attackMove / AI_reserveMove / AI_counterMove / AI_cityDefenseMove) do it only for attack / reserve / counter units
   (Carthage has none) or, for city defenders, only when regrouping or outside own territory (T15 4803-4820).

So the request names a unit AI type the seat does not have and almost never gets; the Tribe waits (for ever in practice). Not money
(Carthage "no" financial trouble), not danger (the danger branch would have returned before the sites were computed),
not paths (the site loop counted the sites, otherwise the unit would have been scrapped at 2091-2105).

## 3. The items (all in T16; gate = AI seat, see section 4)

**R1 - early settler first** (decision 24 a). `CvCityAI.cpp`: gate helper `hzR16R1Seat` above
`CvCityAI::AI_chooseProduction` (T16 783); block T16 1520-1566, directly before "Really easy production trumps
everything" (T16 1568, T15 1506), i.e. before that building, emergency happiness, property control, "no hunters at
all" (T16 1616), "no workers" (T16 1628) and all later branches; the old settler block ("settler needed", T16 1875) is
unchanged. Fires when: gate, `!bInhibitUnits`, `iMaxSettlers > 0` (not in financial trouble, the seat can train a
settler-kind unit, a site exists), `iNumSettlers == 0` (no UNITAI_SETTLE unit alive or in production, no request
outstanding), `iNumAreaCitySites > 0`, production rank <= (cities + 1) / 2, not losing a defensive war (same rule as the
old block), and the area's best site value > `AI_getMinFoundValue()` (x1.5 when plot danger > 3, as the old block).
Then: the escort first by the game's own "extra quick defender" rule of the old block (T15 1776-1779 with 0
settlers: military units <= 1 + cities, or <= 3 own cities in the area and <= 1 city-AI defender on the city plot):
UNITAI_CITY_DEFENSE, else any unit as UNITAI_CITY_DEFENSE; otherwise the settler (UNITAI_SETTLE). If no settler-kind
unit can be chosen the city goes on with the normal branches.

**R2 - a settler that waited too long goes** (decision 24 b). `CvUnitAI.cpp`: gate helper `hzR16R2Seat` above
`AI_settleMove` (T16 1960); block T16 2152-2210, inside `AI_settleMove` after the in-place / best-adjacent founding and
before the escort request. Fires when: gate, not cargo, group below the escort strength (cannot defend or strength <=
AI_minSettlerDefense), and the unit is older than max(10, 10 x speed% / 100) turns (`CvGameSpeedInfo::getSpeedPercent`,
Snail 600 -> 60 turns; age = game turn - `getGameTurnCreated()`, so no new saved field). Target: the best of the seat's
city sites by found value / (path turns + 1) that is in the same area, `canFound`, free of visible enemies, not targeted
by another group, reachable with MOVE_SAFE_TERRITORY, and - if the group cannot defend - owned by the seat or adjacent
(land) to a plot it owns. At the target: MISSION_FOUND; else MISSION_MOVE_TO the path's end-of-turn plot with
MISSIONAI_FOUND. No target: the old code follows (escort request). The danger branch at the top of AI_settleMove still
runs first (an unescorted settler with danger near its own plot still retreats).

**R3 - the escort request can be answered** (decision 24 c, the root cause). `CvUnitAI.cpp`: gate helper `hzR16R3Seat`
(T16 1974); in the escort request (T16 2236-2259, was T15 2147-2155) the AI type asked for is UNITAI_CITY_DEFENSE
instead of UNITAI_ESCORT when the seat has no UNITAI_ESCORT unit in the settler's area
(`AI_totalAreaUnitAIs(area(), UNITAI_ESCORT) == 0`). City defenders advertise for work only after
`AI_guardCityMinDefender(false)` and `AI_guardCity(true)` have declined them (T15 `AI_cityDefenseMove` 4876 / 4881 /
4887), so only a city's spare defenders answer. A defender on the settler's plot merges into the settler's group at
once (`processContracts`, "already at target plot - merging"); the settler leads the group (`AI_groupFirstVal`: SETTLE 21,
CITY_DEFENSE 3), and after founding the defender stays as the new city's defender (its AI type is still
UNITAI_CITY_DEFENSE). Strength rule, request priority and capability flags are unchanged. Seats WITH an escort-AI unit
ask as before. Note: the broker counts a request fulfilled at `>=` the strength (CvContractBroker.cpp 665), the settler
leaves only at `>` (T15 2124): one defender of exactly the required strength leaves the settler one short; R2 lets it go
with that defender after the wait. (Pre-existing; not changed.)

## 4. Why it cannot touch a human seat

Every item starts with its gate: `!isHumanPlayer(true) && !isNPC() && 0 < getNumCities() < 4 && getCurrentEra() <= 2`.
`isHumanPlayer(true)` (CvPlayer.h 154) is `m_bHuman || m_bDisableHuman`: a human seat is excluded also while it is on
AI autoplay (the bench's way of running a human seat, decision 18.6 of round 12 used the same test). So:
- R1 never runs for a human city, also not under production automation (that path calls `AI_chooseProduction` too).
- R2 / R3 never run for a human's settler (human settlers are not AI-moved anyway unless automated).
- Animals, barbarians and the other NPC seats are excluded.
- No save-format change (no member, no stream field), no header change, no XML tag, no Python API change: saves move
  freely between rebuilt15b and rebuilt16. The human sees the patch only through the AIs: more AI cities on free land.

## 5. What could change for AIs, and in later eras

- Outside the gate nothing changes: an AI with 4+ cities or in era 3 (Medieval) or later runs rebuilt15b's code (the
  gate test is the only extra work). The fault of R3 (a settler of a seat without escort-AI units waits forever) exists
  beyond the gate too; it is left there on purpose (decision 24: early eras, few cities) - a later decision can widen
  the gate.
- R1 takes the best city's production from hunters / workers / a production building for one settler (and maybe one
  defender) at a time, at most until the seat has 4 cities. Early growth and exploration slow a little in that city.
- R2: an unescorted settler may walk 1-3 plots outside its borders and be killed or captured by animals / barbarians.
- R3: a spare defender leaves its city with the settler (the city keeps what `AI_guardCity*` wants).
- The research gap (RIVALS_ONE_CITY section 3) is not touched; and an AI without Tribalism has no settler-kind unit
  (Band: iMaxPlayerInstances 0), so R1-R3 do nothing in the A1 baseline's first 300 turns (decision 18's two balance
  options remain the player's).
- Turn time: one more city-site scan per waiting settler per turn (R2) - negligible.

## 6. Bench tests (logging: BBAI player / city / unit level 2, as test A; ContractBroker.log is always on)

**T-cause (optional, on rebuilt15b):** test A again with `Autolog__LogLevelUnitBBAI` = 3: BBAI.log shows every turn
`Settler (<id>) for player 17 (Carthaginian ...) at (96,37) requesting defensive escort, current group strength (0)`,
and ContractBroker.log never a `<Dido> Assessed unit` line while `<Dido>Current Work requests: 1` stays.

**T-rc (the decision's test) with rebuilt16-rc1:**
1. Save copy, test A setup (5 turns) first - quick proof of R3 + R2 on Carthage:
   - turn 1: `Settler (<id>) of player 17 at (96,37) (Horizons r16 R2): waited 280 turns (limit 60), unescorted, group
     strength 0 of <n>, target -1,-1` (no site next to Carthage's 26 plots) and then
     `Settler (<id>) of player 17 at (96,37) (Horizons r16 R3): requests an escort of AI type UNITAI_CITY_DEFENSE, ...`;
     ContractBroker.log `Adding new work request, index <k> with priority 600`.
   - turn 2: ContractBroker.log `<Dido> Assessed unit ...` and `<Dido>work request <k> satisfied by unit <m>` or
     `... partially satisfied by unit <m>`; BBAI `(Horizons r16 R2): ... escorted, group strength <s> of <n>, target x,y`
     (expected (89,40) or another of its 4 sites); or the old `Settler (<id>) heading for best found plot` if strength
     suffices. Then the Tribe moves; a 4th Carthaginian city within roughly 5-15 turns. FAIL: R3 lines every turn and no
     "Assessed" for Dido.
2. Save copy, 150 turns of full autoplay, rebuilt15b against rc1 (decision 24): per AI cities at T+0 / 50 / 100 / 150,
   settler-kind units built, turn time. R1 evidence in BBAI.log: `City <name> (Horizons r16 R1) early settler first:
   cities <c>, area sites <s>, best value <v> > min <m>, ...` followed by `City <name> pop <p> builds unit of AIType:
   UNITAI_SETTLE at priority <q> (reason: Horizons r16 early settler)` (or `... UNITAI_CITY_DEFENSE ... (reason: Horizons
   r16 early escort)` first). At Snail R1 shows only when a city's build ends, so expect it over tens of turns. Count
   per AI: R1 lines, "Horizons r16 early settler" choices, new cities. Expect more cities for AIs with Tribalism / Sedentary
   Lifestyle and sites; none for Tibet (0 sites) and none for AIs without a settler-kind unit; nothing for any human seat
   (grep the human's player number in R2 / R3 lines and its cities in R1 lines: must be 0).
3. 50 turns of a new game (sanity): no crash, no Python error; R1-R3 lines absent until an AI learns Tribalism (none
   did in 300 turns in A1, so expect none), turn time as rebuilt15b.

## 7. Build record

**rebuilt16-rc1** (`R13E\dll\rebuilt16-rc1\`: DLL, PDB, `build16rc1_FinalRelease.log`, RECIPE.txt, sha1.txt, `scripts\` =
`apply_patches16rivals.py` + `r16patch.py` + `build16.sh` as built): `T15` + R1 + R2 + R3. Build `bash build16.sh 16rc1`
11:15:51 - 11:58:17 (full build: "Database has been moved ... clean build will occur"), `exit=0`, warnings as rebuilt15b
(C4244 `CvPlayer.cpp` 7229, LNK4089). The DLL holds the new log strings ("Horizons r16 R1) early settler first", "R2):
waited", "R3): requests an escort") - i.e. the patched `T16` sources were compiled, not `T15`'s. DLL 10,444,800 bytes,
sha1 `f77dcc507c445f12750b3cd190028405b8e20b7d`; PDB sha1 `8df187df2d4b6817e8b04fd9f0147514ef94007c`.
`engine\pecompare.py` vs rebuilt15b: exports 1302 = 1302, imports equal, "compatible at the interface level".
NOT installed: `dllswap.py status` says "in use: rebuilt15b". The bench swaps it in for a test run only.

## 8. UNVERIFIED / open

- How units get UNITAI_ESCORT (Celts, Egypt, France, Siam own some) - not traced.
- R2's MOVE_SAFE_TERRITORY path to a site outside the borders: same flag as the old site loop (T15 2039), which accepted
  Carthage's sites; not checked in the game.
- Whether a contracted defender from ANOTHER city (not on the settler's plot) is matched: the broker matches other-plot
  units only on a unit's second `processContracts` call in a turn (`bThisPlotOnly` on the first, CvUnitAI.cpp
  `processContracts`); same-plot defenders (Carthage's case) are matched on the next turn. R2 bounds the wait either way.

## 9. rc2 (2026-12-05 afternoon): after the bench's Stage R (`content\r13\BENCH_R13.md`)

rc1 on the save copy, 150 turns: 24 new AI cities against 6, Carthage's Tribe left at once, not slower, cross-loads
fine. Three things fixed in rc2 (the script `apply_patches16rivals.py` now builds rc2 from `T15`; rc1's copy stays in
`dll\rebuilt16-rc1\scripts\`). T16 line numbers below are rc2's.

### 9.1 The Inca capital (Qosqo, (103,101), lost at about T2008 in r13_R1c) - what the logs show

From `HZ\bench\out\r13_R1c\logs` (BBAI.log 78 MB, ContractBroker.log 17 MB):
- R1 fired twice in Qosqo (T1888, T1911; "military 30, city defenders 6"), each time a settler TENDER (the broker
  had a city build it). R2 NEVER acted for the Inca (0 R2 lines for player 2). R3: two settlers, 409637 (T1904-1906)
  and 434197 (T1925-1930), asked for UNITAI_CITY_DEFENSE escorts.
- ContractBroker.log, Huayna Capac's priority-600 requests with a strength: 12 lines, T1904-T1930 - requests 19, 23
  (settler 409637: units 237585, 253961, 253973, 253975) and 67, 74, 78, 81 (settler 434197: units 335901 twice,
  253978, 319515, 319508 twice, 253977, 335903). So R3 lent about ten units, several to one settler in ONE matching
  round ("partially satisfied ... satisfied"), the cause of the hole: each unit had passed `AI_guardCity(true)` alone
  when it advertised, but the broker took several at once.
- The Inca went 1 -> 2 cities at T1911 and 3 at T1936; their capital's population then fell 8 -> 3 (T1956-1968, a
  siege) while Qosqo built Obsidian Axemen every 2-3 turns and logged "adequately defended" up to T2007; it was lost
  at T2008, 78 turns after the last R3 loan. Answer: R3 DID take several defenders out of Qosqo with the settler parties
  (T1904-1930); it did not strip the city at the time of the loss; whether the loans made the later siege fatal is
  UNVERIFIED (no capture line in the logs). R2 took nothing.

### 9.2 The changes since rc1

**R3 lending rule (new, `CvContractBroker.cpp`, `CvContractBroker::findBestUnit`, T16 790-869).** For a request of AI
type UNITAI_CITY_DEFENSE that joins a UNITAI_SETTLE unit (only R3 posts those) of a non-human seat, a candidate unit
that stands in or garrisons one of the seat's cities is NOT lent when (in this order): the city is in danger
(`CvCity::AI_isDanger`, i.e. `AI_getAnyPlotDanger(plot, 2)`); it is on the city plot and fewer than one other own
defender would stay (units already merged into the settler's group and units already promised in this matching round
do not count); the city would fail its own AI's defence test `CvCity::AI_isDefended(-own strength - strength already
promised)` (garrison strength against `AI_neededDefenseStrength`); or it is needed for military happiness
(`AI_isAdequateHappinessMilitary`). These are the tests of the core's own leave-city rule, `CvUnitAI::AI_guardCity`
(`CvUnitAI::AI_guardCity`, T15 11881; danger term 11936, "Never remove the last unit" 11957, `AI_isDefended(-group
strength + danger term)` and happiness 11964-11965), plus "never
from a city in danger" and the units already promised. A refusal is written to ContractBroker.log:
`<Leader> Horizons r16 R3: unit <id> not lent to settler <id>: <reason>`.

**R2 (T16 2180-2268).** (a) An escorted settler standing in its own city does not leave when no other own defender
would stay on the city plot (state "stays: its escort is the city's last defender"); the old code then follows. (b) A
settler OUTSIDE its cities that finds no site retreats to a city (`AI_retreatToCity`, the core's own fall-back); a
settler with no site at all is still scrapped by the core's own rule (T15 2091-2105). (c) Its log line is written once
per unit and state (`hzR16R2LogOnce`, a process-local map of (owner, unit id) -> state; logging only, no game state):
the Maya settler 253958 of r13_R1c would write 1 line instead of 94.

**R3 log (T16 2300).** Once per unit and asked type (`hzR16R3LogOnce`) instead of every turn (rc1: 395 lines).

**R1 (T16 1521-1602).** (a) Fires only when a city site above the minimum found value is REACHABLE from this city for
the settler-kind unit it would train: same area and `CvPathGenerator::generatePathForHypotheticalUnit(city plot, site,
owner, unit, MOVE_SAFE_TERRITORY, 30)` (the flags `AI_settleMove` walks with; the call the broker's
`finalizeTenderContracts` uses). Otherwise one line `(Horizons r16 R1) no city site reachable from here for a settler`.
(b) The R1 log says what happened: AI_chooseUnit posts a TENDER (unit tendering is on) and returns false, so rc1's
"found no settler-kind unit to train" (25 lines) was wrong - those were tenders. rc2 writes "unit tender posted (the
contract broker assigns the build)" then, and does not try a second unit choice once a tender is posted
(`m_bRequestedUnit`).

Why the Maya settler waited: it had a path to sites (else the core scraps it), it was unescorted (R2 takes only sites
inside / next to its borders then: none) and no spare city defender came. With rc2 it still waits in its city while no
escort can be spared (that is the rule asked for), but quietly (one line), and R1 no longer starts a settler whose
city reaches no site.

### 9.3 Human seat: every entry point (T16)

Gate of all three items: `!isHumanPlayer(true)` = not `m_bHuman` and not `m_bDisableHuman` (CvPlayer.h 154) - a SEAT
test, independent of what is automated. Entry points:

| item | entry | how a human seat gets there | why it stops |
|---|---|---|---|
| R1 | `CvCityAI::AI_chooseProduction` (797); callers CvCity.cpp 10511 (`setProductionAutomated(true)`), 16004 (`popOrder`: `isHuman() && !isProductionAutomated()` skips, so automated human cities call it), 16382 (`doProduction`: `!isHuman() \|\| isProductionAutomated()`), 16425 (human: `break`), CvCityAI.cpp 7248 (`AI_setEmphasize`, human + automated + MODDER_3) | automated city production (C2C's governor): at CvCityAI.cpp 864-871 a human city WITHOUT player option MODDER_3 runs `AI_buildGovernorChooseProduction` and returns before R1; WITH MODDER_3 it goes on into the AI code | R1 block starts with `hzR16R1Seat(player)` (CvCityAI.cpp 1527) - false for any human seat, also under autoplay |
| R2, R3 (unit) | `CvUnitAI::AI_settleMove` (T16 2015), only caller `doUnitAIMove` (CvUnitAI.cpp 492) | `CvSelectionGroupAI::AI_update` runs only if `AI_isControlled()` = `!isHuman() \|\| isAutomated()` (CvSelectionGroupAI.cpp 861, `isHuman` = `isHumanPlayer()`, CvSelectionGroup.cpp 2743). An AUTOMATED human group (workers, hunters "Automate Hunt", explore, city defence, ...) is handled in the automation switch of `CvUnitAI::AI_update` (254-429) and returns there - no automation calls `AI_settleMove`. A human seat under AI autoplay (`m_bDisableHuman`) is not `isHuman()`: its settlers DO reach `AI_settleMove` | R2 block: `hzR16R2Seat` (2185); R3 type choice: `hzR16R3Seat` (2296) - both false for `m_bDisableHuman` |
| R3 (broker) | `CvContractBroker::findBestUnit` (each player's own broker) | a human's automated units (e.g. "Automate Hunt" -> `AI_SearchAndDestroyMove` -> `processContracts`) advertise in the HUMAN's broker, which never holds an R3 request (only AI settlers post them) | the rule also tests `!GET_PLAYER(m_eOwner).isHumanPlayer(true)` (T16 795) |

So no entry point reaches a change for a human seat, automated or not; nothing more to gate. The pack's own Python
city governor (`Assets\Python\Contrib\CityGovernor.py` 640-665, its AUTO mode) hands a city to the engine with
`city.setProductionAutomated(True)` -> CvCity.cpp 10511 -> `AI_chooseProduction`: the first row of the table, stopped
by the seat gate like every automated human city.

### 9.4 Bench re-test (rc2), with the lines to read

Logging as Stage R (BBAI city 2 / player 2 / unit 3).
1. **Inca / lending**: the save copy, 150 turns as r13_R1c. ContractBroker.log: `Horizons r16 R3: unit <id> not lent to
   settler <id>: <reason>` lines should appear (reasons: "its city is in danger", "it is the city's last defender",
   "its city would be below the defence its AI wants", "... military happiness"); for every R3 settler the cities it
   was lent from should not start logging "City <name> requests <n> floating defender strength" right after a loan.
   Per AI: cities at T+50/100/150 against r13_R1c (fewer new cities than rc1 is
   possible and acceptable); Qosqo / any capital lost: compare with r13_R1b (15b).
2. **Maya / quiet waiting**: BBAI.log `(Horizons r16 R2)` and `(Horizons r16 R3)` lines: at most a few per unit
   (state changes only; rc1: 94 + 108 for unit 253958). `(Horizons r16 R1) no city site reachable from here` where a
   city reaches no site; `(Horizons r16 R1) unit tender posted` instead of rc1's "found no settler-kind unit".
3. **Last defender**: any `stays: its escort is the city's last defender` line - the settler must still be in that city
   the next turn (and the escort with it).
4. **Human seat**: the same counts as Stage R: 0 lines naming player 0 (R1 in seat 0's cities, R2 / R3 "of player 0",
   R3 refusals in the human leader's broker).
5. New game 60 turns and the cross-load test as Stage R (R2a / R3a / R3b), unchanged expectations.

### 9.5 Build record rc2

**rebuilt16-rc2** (`R13E\dll\rebuilt16-rc2\`: DLL, PDB, `build16rc2_FinalRelease.log`, RECIPE.txt, sha1.txt, `scripts\`).
Tree: rc1's two patched files put back from `T15` (`cp -p`, so `T16` = `T15` again: `diff -rq` empty), then the rc2
script. Proof: a fresh copy of `T15\Sources` + `apply_patches16rivals.py` = `T16\Sources`, 857 files, 0 differing; 3
files changed against `T15` (`CvCityAI.cpp`, `CvUnitAI.cpp`, `CvContractBroker.cpp`), +336 / -1 lines. Build
`bash build16.sh 16rc2` 15:31:27 - 16:04:36 (incremental: `Unity3.obj` = CvCityAI + CvContractBroker, `Unity15.obj` =
CvUnitAI), `exit=0`, no compiler warning, LNK4089 as rebuilt15b. The DLL holds the rc2 strings ("not lent", "unit
tender posted", "no city site reachable", "stays: its escort"). DLL 10,448,896 bytes, sha1
`b270c1f0f49e433ae4d60ce8060c2e808f28c366` (rc1: f77dcc507c44 - different bytes); PDB sha1
`d33b7ed87f3edc2bfdf014cfea3c57e583ddf573`. pecompare vs rebuilt15b: exports 1302 = 1302, "compatible at the interface
level". NOT installed: `dllswap.py status` "in use: rebuilt15b". For the bench: copy the folder to
`HZ\engine\dll\rebuilt16-rc2\` as for rc1 (Stage R did that by hand).

## 10. rc3 (2026-12-05 evening): after the review of rc2 (`content\r13\review\review_ENGINE16.md`)

The script `apply_patches16rivals.py` now builds rc3 from `T15` (rc2's copy: `dll\rebuilt16-rc2\scripts\`). Four
items: R1-R3 as in rc2 with the changes below, and a new R4. T16 line numbers below are rc3's. Nothing new is saved
(no header changed, no stream field); all new memory is the broker's kind (memory only, cleared with the broker).

### 10.1 The gate (unchanged, all four items)

`!isHumanPlayer(true) && !isNPC() && 0 < getNumCities() < 4 && getCurrentEra() <= 2` (the seat helpers
`hzR16R1Seat` CvCityAI.cpp 789-794, `hzR16R2Seat` / `hzR16R3Seat` CvUnitAI.cpp 1960 ff. / 1988 ff.; T16 = rc3). **The era limit
is deliberate and stays**: era index 2 = `C2C_ERA_CLASSICAL` (`CIV4EraInfos.xml`; no module adds eras), so from the
Medieval era on a seat is outside the gate even with 1-3 cities (review note 1; decision 24 says only "fewer than 4
cities" - the coordinator records the era limit in the decision). Minor civs (`isMinorCiv`) are AI seats and are
inside the gate (review note 11); C2C games normally have none - intended.

### 10.2 The changes since rc2

**M1 - the lending rule counts only what the city keeps (`CvContractBroker::findBestUnit`, CvContractBroker.cpp
935-1058).**
- The units promised in this matching round (still listed, contracted) are collected once (`aiHzPromised`).
- *Leaving* (989-1005): the defensive value of the city's units within 2 plots whose group head is garrison-flagged for
  the city (exactly what `CvCityAI::getGarrisonStrength` counts, CvCityAI.cpp T15 6746-6753) and whose group runs a
  `MISSIONAI_CONTRACT` / `MISSIONAI_CONTRACT_UNIT` mission to another plot - a defender lent on an earlier turn that is
  still walking out with its stale garrison flag (the flag clears only in its own `AI_update`, CvUnitAI.cpp T15
  447-452). Promised units are not counted twice.
- *Staying* (1006-1027): another unit stays only if it is the city's own: on the plot, can defend, not carried, not in
  the settler's group nor in any group headed by a settler, not on a contract mission, garrison of the city
  (`CvSelectionGroup::AI_isCityGarrison`) or of a city AI type (`CvUnitAI::AI_isCityAIType`: city defence / counter /
  special, reserve, pillage counter, property control), and not promised away. A hunter, explorer or another settler's
  escort no longer counts.
- *Defence test* (1030): `AI_isDefended(-(own + promised + leaving))`, strengths summed x100 and rounded up. The
  candidate's own strength is taken off if it is garrison-flagged by unit or by group.
- The review's scenario (L lent on turn t, B and a hunter left): on t+1 B is refused - staying = 0 (the hunter is no
  city unit) and the defence test sees L as leaving.
- R2 uses the same staying rule for its "last defender" (CvUnitAI.cpp 2204-2218).

**S1 - a refusal is not final.** Each refusal is recorded (CvContractBroker.cpp 1046, map in the anonymous namespace at
24-65). At the start of the seat's next turn `CvContractBroker::cleanup` (189-219) sets those units' "matched up to
request" marks back to -1 so `findBestUnit` assesses them again (against every open request), then forgets them. The
"not lent" line is written once per unit, settler and reason (1047-1054); a line `Horizons r16 R3: <n> refused unit(s)
assessed again this turn` says when the re-assessment happens. Both maps are cleared with the broker
(`CvContractBroker::reset`, 154).

**S2 - an escorted R2 settler never leaves a city in danger** (CvUnitAI.cpp 2203, 2220): `CvCity::AI_isDanger()` in
its own city -> it stays (log state "stays: its city is in danger") and the old code (escort request) follows.

**S3 - an unescorted R2 settler walks the core's danger-avoiding way or waits** (CvUnitAI.cpp 2222, 2235, 2238, 2269,
2274): path and move use `MOVE_SAFE_TERRITORY | MOVE_WITH_CAUTION` - the flag of the core's
`generateSafePathforVulnerable` (CvUnitAI.cpp T15 30187-30190) that `AI_found` uses for settlers. For a group that
cannot defend, `moveToValid` (CvGameCoreUtils.cpp 3313; used by the path generator, CvPathGenerator.cpp 880) then
refuses plots with a danger count above 20 and, outside own territory, plots with visible danger within 2. Sites with
danger within 2 plots (`AI_getAnyPlotDanger(site, 2, false)`) are skipped. No such site: in a city it waits (log ",
no site with a safe way: waits", then the escort request); outside its cities it retreats (`AI_retreatToCity`).
Also (review note 12) the site loop skips a site whose best possible value cannot beat the best found before running a
path search (2232).

**S4 -> new item R4: the escort comes from production** (the coordinator's decision).
- *Noting the wait* (CvContractBroker.cpp 362-368, `CvContractBroker::advertiseWork`): a settler re-posts its escort
  request every turn it waits; the broker returns early because the request exists. If that request is the settler's
  own open UNITAI_CITY_DEFENSE request of a non-human seat, the broker notes (owner, settler id, turn) - the request has
  stayed open over a whole matching round, so no city could lend a defender under the rule.
- *The build* (CvCityAI.cpp 1607-1645, `AI_chooseProduction`, after R1, before "Really easy production"): inside the
  gate, not `bInhibitUnits`, a settler exists, no contracted defender is already queued in this city
  (`numQueuedUnits(UNITAI_CITY_DEFENSE, NULL)`), no unit of the seat is already on a `MISSIONAI_CONTRACT_UNIT` mission
  to this plot, and a settler heading its group on this plot was noted this turn or the last and not yet served
  (`hzR16R4Claim`, CvContractBroker.cpp 96-105): the city trains the defender its own AI picks,
  `AI_bestUnitAI(UNITAI_CITY_DEFENSE)` (with `m_bIgnoreNotUnitAIs` if none - the early warrior case, as R1 and the
  core's "any unit" branches) - the same pick the broker's tenders make (`finalizeTenderContracts`). The order is
  contracted to the settler exactly as a tender build (`pushOrder(..., plot(), UNITAI_CITY_DEFENSE,
  AUX_CONTRACT_FLAG_IS_UNIT_CONTRACT)`, as CvContractBroker.cpp T15 594-600): when built it gets
  `MISSIONAI_CONTRACT_UNIT` (CvCity.cpp 15710-15725) and `doUnitAIMove` force-processes its contract
  (CvUnitAI.cpp 469), so it joins the settler.
- *Once per settler*: the claim is kept in the broker-kind memory (CvContractBroker.cpp 73-120, cleared in `reset`,
  153). After a save is loaded the memory is empty, like the broker's own requests: a settler still waiting then can
  get one more R4 defender. Nothing new is saved.
- The new unit still passes the R3 rule when it joins: a city with no other unit it keeps, or below its own defence
  test, keeps the new unit as garrison (it is then the city's, and the settler waits for R2). So the escort comes from
  production and never thins the garrison.
- Log (BBAI, city level 2): `City <name> (Horizons r16 R4) settler <id> waits for an escort no city can lend: trains
  <unit> (AI type UNITAI_CITY_DEFENSE, contracted to the settler, once per settler)`, or `... found no defender to
  train`.

**Review notes also closed.**
- Note 3 (a human seat that took over an AI seat): `findBestUnit` skips any candidate of a human seat for a
  UNITAI_CITY_DEFENSE request that joins a settler (CvContractBroker.cpp 947-950). Only R3 posts such requests, so the
  core path is unchanged.
- Note 7: the R3 request is measured as the settler measures its group (defensive + offensive value,
  `CvSelectionGroup::getStrength`, CvSelectionGroup.cpp 5892-5903): `DEFENSIVE_UNITCAPABILITIES |
  OFFENSIVE_UNITCAPABILITIES` when the asked type is UNITAI_CITY_DEFENSE (CvUnitAI.cpp 2330). The broker stops lending
  once the settler would be satisfied - fewer loans.

**Unchanged (review notes 2, 4, 5, 6, 8, 9, 10).** Leftover R3 requests after a seat leaves the gate keep their type
(the lending rule still applies to them); R1 may leave one idle settler at a hard city limit, as the core does; R2
skips the core's `getMaxCityElimination` hold; R2 measures age, not waiting time; the refusal check runs before the
selection criteria; danger means a visible enemy within 2 plots (as `AI_guardCity`); the log-once maps are
process-wide (logging only).

**Known limits of rc3.**
- R4 acts at the city's NEXT production choice: the build chosen when the settler appeared finishes first.
- Another city that tenders at priority <= 600 may still win the settler's open request through the core's own
  `finalizeTenderContracts` while R4's unit is in production (R4's city tenders at its own build priority). The second
  unit then finds the request filled and stays an ordinary city defender - the core's behaviour for any open request.
- A re-assessed refused unit is assessed against every open request of its seat, not only the settler's (gated seats
  only; refusals happen only for R3 requests).

### 10.3 Human seat (rc3 additions)

R4's two entry points: the build is in `CvCityAI::AI_chooseProduction` behind `hzR16R1Seat(player)` (CvCityAI.cpp
1612) - the same callers and the same stop as R1 in the table of 9.3; the note in `CvContractBroker::advertiseWork`
tests `!GET_PLAYER(m_eOwner).isHumanPlayer(true)` (CvContractBroker.cpp 365) and only R3 settler requests reach it.
The S1 re-assessment touches only units refused by the R3 rule, which never runs for a human seat (947-950). Every
item stays inside the gate of 10.1.

### 10.4 Bench re-test (rc3), with the lines to read

Logging as Stage R (BBAI city 2 / player 2 / unit 3; ContractBroker.log always on).
1. **M1, lending**: for every loan (ContractBroker.log `work request <n> satisfied` / `partially satisfied by unit
   <id>` for a settler's priority-600 request), the city the unit came from must NOT log `City <name> requests <n>
   floating defender strength` on the next TWO turns. Expected instead, for a second candidate of that city:
   `Horizons r16 R3: unit <id> not lent to settler <id>: its city would be below the defence its AI wants` or `... it
   is the city's last defender`.
2. **S1**: `Horizons r16 R3: <n> refused unit(s) assessed again this turn` lines at turn starts while settlers wait;
   `not lent` lines at most once per unit, settler and reason (not per turn); a refused unit may be lent on a later
   turn (a `satisfied by unit <id>` line for an id that was refused before).
3. **S2**: BBAI `(Horizons r16 R2): ... stays: its city is in danger` - the settler and its escort must still be in
   that city the next turn.
4. **S3**: BBAI `(Horizons r16 R2): ... unescorted ...` lines: a target, `no site with a safe way: waits` (stays in
   its city) or `no site: retreats to a city`. Count settlers of gated AIs killed on the way (rc2 against rc3).
5. **R4**: BBAI `City <name> (Horizons r16 R4) settler <id> waits for an escort no city can lend: trains <unit>` - at
   most ONCE per settler id in a session; then in ContractBroker.log that settler's request `satisfied by unit <id>`
   (the new unit) or a `not lent` line for the new unit (the city keeps it). Expect the R2 timeout to fire less often
   than in rc2 (fewer `waited <n> turns` lines with `unescorted`).
6. **Human seat**: 0 lines naming player 0 for R1-R4 (also no R4 line for a seat-0 city) - the new-game run is
   required for this (seat 0 of the save has 26 cities).
7. As before: new AI cities per AI at T+50/100/150 against rc1 / rc2, capitals lost (against r13_R1b), turn time,
   cross-load.

### 10.5 Build record rc3

**rebuilt16-rc3** (`R13E\dll\rebuilt16-rc3\`: DLL, PDB, `build16rc3_FinalRelease.log`, RECIPE.txt, sha1.txt, `scripts\`).
Tree: rc2's three patched files put back from `T15` (`cp -p`; `diff -rq` empty), then `--check` (R1-R4 applicable),
the rc3 script, and `--check` again (all "applied already"). Proof: a fresh copy of `T15\Sources` + the script =
`T16\Sources`, 857 files, 0 differing; 3 files changed against `T15` (`CvCityAI.cpp`, `CvUnitAI.cpp`,
`CvContractBroker.cpp`), +594 / -2 lines; no header changed. Build `bash build16.sh 16rc3` 16:35:35 - 17:02:47
(incremental: `Unity3.obj`, `Unity15.obj`), `exit=0`, no compiler warning, LNK4089 as rebuilt15b. The DLL holds the rc3
strings ("Horizons r16 R4", "refused unit(s) assessed again", "no site with a safe way", "stays: its city is in danger",
"logged once per unit, settler and reason"). DLL 10,457,088 bytes, sha1 `dfdc436ff5e372fdca7fe9a10c89612f682de121`
(rc1 f77dcc507c44, rc2 b270c1f0f49e - different bytes); PDB sha1 `7aa14157d554aebf85985a63f5a6d8b761fa617a`.
pecompare vs rebuilt15b: exports 1302 = 1302, ordinals equal, "compatible at the interface level". NOT installed:
`dllswap.py status` "in use: rebuilt15b". For the bench: copy the folder to `HZ\engine\dll\rebuilt16-rc3\` as for rc1 /
rc2. Nothing was run in the game.

## Review (r13-rev, 2026-12-05, of rc2; full text `content\r13\review\review_ENGINE16.md`)

The review was read only and covered the three changed files against T15. Human seats, NPC seats, the save format,
determinism and the path outside the gate are all sound (review section 4).

**Status in rc3 (section 10; T16 line numbers of rc3):**
- **M1 CLOSED** - `CvContractBroker.cpp` `findBestUnit` 935-1058: leaving units 989-1005, staying rule 1006-1027,
  defence test 1030; R2's staying rule `CvUnitAI.cpp` 2204-2218.
- **S1 CLOSED** - refusal recorded `CvContractBroker.cpp` 1046; re-assessed in `cleanup` 189-219; memory cleared in
  `reset` 154; log once per unit, settler and reason 1047-1054.
- **S2 CLOSED** - `CvUnitAI.cpp` 2203 (city danger) and 2220 (stays).
- **S3 CLOSED** - `CvUnitAI.cpp` 2222 (`MOVE_WITH_CAUTION` when unescorted), 2235 (sites with danger skipped), 2238 /
  2269 / 2274 (path and move with those flags), 2260 (waits).
- **S4 CLOSED** as new item R4 - `CvCityAI.cpp` 1607-1645 (the build), `CvContractBroker.cpp` 362-368 (wait noted),
  73-120 (once-per-settler memory), 153 (cleared in `reset`).
- Note 1 recorded (era limit deliberate, 10.1); note 3 CLOSED (`CvContractBroker.cpp` 947-950); note 7 CLOSED
  (`CvUnitAI.cpp` 2330); note 12 partly (R2 pre-filter `CvUnitAI.cpp` 2232); notes 2, 4, 5, 6, 8, 9, 10, 11 unchanged
  by choice (10.2).

**Must fix (rc2), as reviewed:**
- **M1. The lending rule can strip a city of its garrison over two turns.** In `CvContractBroker.cpp`
  `findBestUnit` (805-862), and the same counting rule in R2 (`CvUnitAI.cpp` 2196-2207).
  - A lent defender walking to the settler has a mission queued, so its `AI_update` does not run. Its garrison flag is
    cleared only there (`CvUnitAI.cpp` 447-452), so for 1-2 turns it still counts in `getGarrisonStrength`, which looks
    2 plots out.
  - "Another defender stays" counts any own unit on the plot that can defend: a hunter, an explorer, a unit carried on a
    ship, or another settler's escort.
  - Scenario: city X has garrison L and B plus a hunter. L is lent to a settler in another city. On the next turn, B
    passes both the `AI_isDefended` test (because of L's stale flag) and the staying test (because of the hunter). B is
    lent and X has no garrison left.
  - Smallest fix, inside the R3 block only:
    1. Count as staying only units whose group is a garrison of the city (or a city AI type), is not headed by a
       settler, and is not on a `MISSIONAI_CONTRACT` / `MISSIONAI_CONTRACT_UNIT` mission.
    2. Subtract from `AI_isDefended` the strength of the city's garrison-flagged units within 2 plots that are on such a
       contract mission.
    3. Use the same staying rule in R2.

**Should fix (recommended before the player's DLL, not blocking the bench):**
- **S1.** A refusal is final for that unit and request: the broker assesses each pair once, and its lists persist
  across turns. Fix: re-assess refused units each turn.
- **S2.** An R2 settler with an escort can leave a city that is in danger.
- **S3.** An R2 settler without an escort walks with no danger avoidance.
- **S4.** Nothing builds the defender that a waiting settler asks for (a design point).

**For the bench (9.4):**
- Item 1: check the lending city on the TWO turns after each loan.
- Expect few "not lent" lines; that is S1.
- Item 4 needs the new-game run, because seat 0 of the save has 26 cities.

**Second look (r13-rev, rc3, 2026-12-05): no must-fix open for rc3.** M1 is closed for the review's two-turn
scenario. S1's re-assessment has a bounded per-turn cost, its maps are emptied each turn and on reset or load, and it
writes one "assessed again" line per seat per turn while a settler waits. R4 cannot loop: it acts once per settler
(once more after a load), uses the same seat gate, and its unit becomes an ordinary garrison unit if it is not lent.
No new crash path was found. One note: a wounded unit counts as staying at full strength, which is the core's own
measure (`review_ENGINE16.md` section 6).
