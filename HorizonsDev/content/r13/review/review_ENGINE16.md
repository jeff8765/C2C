# Review: rivals engine patch `rebuilt16-rc2` (decision 24), C++ only, read only

Reviewer: r13-rev, 2026-12-05. Read: `engine\ENGINE_BUILD_R16.md` sections 1-9, decision 24 of `DECISIONS_R13.md`,
`BENCH_R13.md` "Stage R", `engine\apply_patches16rivals.py` (header and items). Diffed
`C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (T15) against `...\c2cbuild16\Sources` (T16): exactly three files
differ (`CvCityAI.cpp`, `CvUnitAI.cpp`, `CvContractBroker.cpp`); no header changed. Then I traced every callee the new
code uses in T16 (broker life cycle, garrison flags, group update, path generator, temp unit, human flags). Line numbers
are T16 unless marked T15. Nothing was built or run, and nothing under review was changed.

## Verdict

Human seats, NPC seats, save format, determinism and the path outside the gate are sound (section 4). **One must-fix:**
the rc2 lending rule does not keep the promise of section 9.2 ("the city stays defended by its own AI's test").
A unit already lent still counts as part of its city's garrison while it walks to the settler, and "another defender
stays" accepts any unit that can defend. Together they can strip a city of its garrison across two turns: the rc1
Inca pattern again, only slower (M1). The remaining findings affect how well the patch works, not safety.

## 1. Must fix

**M1. A lent defender still counts as garrison while it walks; "another defender stays" counts any unit**
(`CvContractBroker.cpp` 805-862; the same counting rule in `CvUnitAI.cpp` 2196-2207).
- *Garrison flag.* A unit drops its garrison flag only at the end of its own `AI_update` (`CvUnitAI.cpp` 447-452). A group
  that has a mission queued is not `readyToMove` (`CvSelectionGroup.cpp` 4341), so `AI_update` does not run for it.
  A defender lent across plots gets `MISSION_MOVE_TO` / `MISSIONAI_CONTRACT_UNIT` (`CvUnitAI.cpp` 22239). It keeps
  `m_iGarrisonCity` for the whole walk. `getGarrisonStrength` counts garrison-flagged groups within 2 plots
  (`CvCityAI.cpp` 6843-6850, through `PUF_isCityGarrison` on the group head). So the unit is still counted 1-2 turns
  after it has left. Units lent from `postProcessUnitsLookingForWork` (`CvGame.cpp` 7261) never run an `AI_update`
  that turn either.
- *Who counts as staying.* The count `iHzStaying` (836-842) accepts any own unit on the plot that can defend: a hunter
  or explorer resting there, units carried on a ship, members of ANOTHER settler's group (they leave too), or a unit
  already sent away this round once it has left the advertiser list. `iHzPromisedHere` only sees units that are still
  listed.
- *Scenario.* City X needs 1 defender (or 2 if it is the capital). Its garrison is L and B; a hunter H sits on the plot.
  Settler S waits in city Y, 2-3 plots away. Its R3 request needs more strength than L has.
  - Turn t: L is lent. This is correct, because B stays. L walks with its flag still set and stays within 2 plots.
  - Turn t+1: B's own `AI_guardCity(true)` also counts L and finds B spare, so B advertises.
  - In findBestUnit for S's still open request: no danger; staying = H, which passes; `AI_isDefended(-B)` = L (stale) +
    B - B, which passes. B is lent.
  - X is left with no garrison and only the hunter, which leaves on its next hunt.
  - The guard "never with the city's last defender" is therefore false in practice. The bench's 9.4 item 1 check (no
    "requests floating defender strength" right after a loan) would show the hole only by chance.
- *Smallest fix, inside the R3 block only (the core is untouched, so the result outside the gate stays identical):*
  1. Count as staying only units the city keeps. That means `pHzUnit->getGroup()->AI_isCityGarrison(pHzCity)` (or
     `pHzUnit->AI_isCityAIType()`). The group head must not be a `UNITAI_SETTLE` unit. The group's
     `AI_getMissionAIType()` must not be `MISSIONAI_CONTRACT` or `MISSIONAI_CONTRACT_UNIT`.
  2. Add `iHzLeaving` to the defence test. It is the defensive value of own units within 2 plots of the city whose
     group head is garrison-flagged for it and whose group mission AI is `MISSIONAI_CONTRACT` or
     `MISSIONAI_CONTRACT_UNIT`. The test then reads `AI_isDefended(-iHzOwnStrength - iHzPromisedStrength - iHzLeaving)`.
  3. Use the same staying rule in R2's last-defender count (2199-2206).

  Bench check after the fix: in a run where a settler is escorted from another city, the city the escort came from
  must not log "requests <n> floating defender strength" on the next two turns. A "not lent ... below the defence its
  AI wants" line should appear for the second unit.

## 2. Should fix

**S1. One refusal is final for that unit and that request** (`CvContractBroker.cpp` 776-783 with 699-709, 51-84,
222-225). Entries in `m_advertisingUnits` persist across turns: `cleanup()` does not clear them, and a unit leaves the
list only when it takes a contract or dies. After every `makeContract` round, every listed unit is marked as assessed
up to the newest request id, so a unit and a request are assessed together once per mode (this plot / any plot) and
never again. The R3 request also persists: `advertiseWork` returns early when a request for the same join unit exists,
and the request is erased only once fulfilled.
- *Scenario:* a barbarian passes within 2 plots of X on the turn settler S first asks. Every X defender is refused with
  "its city is in danger" and is never assessed for S again. S can be served only by a defender that advertises for the
  first time later. While S lives, R1 is off (`iNumSettlers == 0`, `CvCityAI.cpp` 1527). So S may wait until R2 lets it
  go alone, or for ever if it has no site in or next to its borders. That is the Maya outcome, now with one quiet log
  line.
- *Smallest fix, memory only:* on an R3 refusal, record (owner, unit id) in a file-static set in `CvContractBroker.cpp`.
  In `cleanup()`, set `iMatchedToRequestSeqThisPlot` and `iMatchedToRequestSeqAnyPlot` back to -1 for those entries and
  clear the set. A refused unit is then assessed again next turn. No header change, nothing saved, and the set stays
  empty outside the gate.
- *Reading the bench logs until then:* expect at most one or two "not lent" lines per unit and request, not one per
  turn.

**S2. An R2 settler with an escort leaves a city in danger** (`CvUnitAI.cpp` 2186-2208).
- R3 refuses to lend from a city in danger. R2's "last defender" test only counts other units on the plot (see M1 for
  who counts).
- The danger block at the top of `AI_settleMove` (2032-2043) pushes `MISSION_SKIP` without returning when the
  70-percent visible-danger test fails. R2 then replaces that mission with its `MOVE_TO`.
- Smallest fix: `bHzLastDefender = (iHzOtherDefenders == 0) || plot()->getPlotCity()->AI_isDanger();` together with
  M1's staying rule.

**S3. R2's settler without an escort walks with no danger avoidance** (`CvUnitAI.cpp` 2217-2221, 2249-2254).
- `MOVE_SAFE_TERRITORY` only forbids plots owned by others (`CvGameCoreUtils.cpp` 3315-3322).
- The core moves settlers with `MOVE_WITH_CAUTION` (`generateSafePathforVulnerable`, `CvUnitAI.cpp` 30346-30349), and
  only when escorted (`AI_found` 19403-19446).
- Paper section 5 accepts the risk, but nothing limits it.
- Smallest fix: when `!bHzEscorted`, skip sites with `kHzOwner.AI_getAnyPlotDanger(pHzSite, 2, false)` and add
  `MOVE_WITH_CAUTION` to both `generatePath` calls and to the `MOVE_TO`.

**S4. Nothing builds the escort a waiting settler needs** (a design point for the coordinator).
- R1 is off while any settler exists (1527).
- Defenders advertise only when the core already finds them spare (`AI_cityDefenseMove` 5030-5046).
- The core block that builds the "extra quick defender" is the one decision 24 found AI cities never reach.
- So R3 succeeds only where a city happens to be over-defended, and the paper's "waits in its city while no escort can
  be spared" will stay common.
- Smallest fix: run R1's escort branch (not the settler choice) also when the city plot holds an own `UNITAI_SETTLE`
  unit with an open request, i.e. `numRequestsOutstanding(UNITAI_CITY_DEFENSE, false, plot()) > 0`. One defender per
  production choice.

## 3. Notes

1. **Gate wider in the decision than in the code.** Decision 24 says "fewer than 4 cities" and nothing about the era.
   The patch also requires era <= 2 (`C2C_ERA_CLASSICAL` is index 2 in `CIV4EraInfos.xml`; no module adds eras). That
   is narrower and safe. Record it in the decision or the paper.
2. **Leftover R3 requests.** After a seat leaves the gate (4th city, Medieval), its open R3 requests keep the type
   `UNITAI_CITY_DEFENSE`. No re-post happens, because advertiseWork deduplicates by join unit. The lending rule still
   applies to them, which is good, but an escort-type unit that appears later cannot serve them.
3. **AI seat taken by a human** (debug "change player" or a multiplayer takeover). `updateHuman` runs at once
   (`CvInitCore.cpp` 1516-1527), but the seat's broker still holds the R3 requests, and the lending rule is OFF for a
   human seat (`!isHumanPlayer(true)`, `CvContractBroker.cpp` 795). A human's automated unit of AI type `UNITAI_CITY_DEFENSE` that calls
   `processContracts` (for example "Automate Hunt") could be sent to merge into that, now human, settler. Only after a
   seat switch, never in the player's normal game. Fix if wanted: for a human owner, skip candidates for a
   `UNITAI_SETTLE` join request.
4. **R1 ignores a hard city limit.** `iMaxSettlers` allows the limit + 2 (`CvCityAI.cpp` 981), while `AI_settleMove`'s
   `bInhibitFounding` stops founding at the limit. R2 and the core's scrap rule both sit inside `!bInhibitFounding`.
   So one idle settler can result, and it blocks R1. The core does the same, only less eagerly.
5. **R2 skips the core's hold** "skipping due to not enough units" (`getMaxCityElimination() > 0`, 2321-2329). This
   matters only with that game option.
6. **R2 measures the unit's age, not its waiting time.** A settler older than the limit that was ferried, or that lost
   its escort, acts at once. That fits the decision's wording.
7. **Escort strength measure.** The R3 request is posted with `OFFENSIVE_UNITCAPABILITIES`, so the broker measures
   offensive value. The settler's own test `getStrength()` uses defensive and offensive value together
   (`CvSelectionGroup.cpp` 5892-5903). This is inherited from the core. Passing
   `DEFENSIVE_UNITCAPABILITIES | OFFENSIVE_UNITCAPABILITIES` when the asked type is `UNITAI_CITY_DEFENSE` would make the
   broker stop when the settler is satisfied, and so lend fewer units.
8. **The refusal check runs before `meetsUnitSelectionCriteria` and the priority test** (`CvContractBroker.cpp` 795 against 870). It costs a
   little and can log a refusal for a unit that would not have matched anyway.
9. **Danger means a visible enemy within 2 plots** (`AI_getAnyPlotDanger(plot, 2, false)`, `CvCityAI.cpp` 7007-7010). A
   besieging stack 3 plots away, or invisible units, do not count. This is the same as the core's `AI_guardCity`;
   `AI_neededDefenders` rises with area threat through floating defenders.
10. **Log-once maps** (`CvUnitAI.cpp` 1973-1984, 2001-2012) are process-wide and never cleared. They grow slightly, and
    after another save is loaded a first line may be suppressed for a reused (owner, id). This affects logging only.
11. **Minor civs** (`isMinorCiv`) are inside the gate, since they are not NPC. C2C games normally have none. Say so if
    that is intended.
12. **Cost.**
    - R1: at most one path search per area site whose value beats the best so far, per production choice of a
      top-ranked city of a gated seat. Each search is bounded at 30 turns and nothing is cached. It is the same call the
      broker's `finalizeTenderContracts` makes (`CvContractBroker.cpp` 515).
    - R2: one full path search (`bReuse` false) per eligible site per waiting settler per turn. A cheap pre-filter would
      skip a site when `1000 * getFoundValue() <= iHzBestValue`.
    - R3: (cities x advertisers) per candidate.
    - Stage R measured a mean of 9.74 s per turn against 13.44 s for rebuilt15b on the same save, so the cost is not
      measurable.

## 4. Checked and sound

- **(a) Human seats**, every path I could find. The paper's table in 9.3 holds.
  - The flag: `isHumanPlayer(true)` = `m_bHuman || m_bDisableHuman` (`CvPlayer.h` 154).
  - AI autoplay sets `m_bDisableHuman` (`CvGame.cpp` 3913-3916), and `updateHuman` then clears `m_bHuman`
    (`CvPlayer.cpp` 3271-3274). A human seat stays excluded either way.
  - A seat switch (`changeHumanPlayer`, `CvGame.cpp` 9010/9024) runs `setSlotStatus`, which calls `updateHuman` at once.
  - Hot seat: every human seat has `m_bHuman`.
  - Automated human groups run the automation switch and return before `doUnitAIMove` (`CvUnitAI.cpp` up to 428).
    `AI_settleMove` has one caller (492).
  - Every caller of `AI_chooseProduction` passes through R1's seat test: `CvCity.cpp` 10511 (`setProductionAutomated`,
    used by the Python governor's AUTO mode), 16004, 16382 and 16425, and `CvCityAI.cpp` 7248 (MODDER_3 governor).
  - Each player has its own broker, and no human seat's broker ever receives an R3 request (only the leftover case in
    note 3).
- **(b) NPC seats.** `isNPC()` = id >= `MAX_PC_PLAYERS` (`CvPlayer.cpp` 3285): animals, barbarians and hominids are out.
  A seat with no city (the game-start settler) is out through `getNumCities() > 0`.
- **(c) Crashes and undefined behaviour.**
  - Null checks are present on every new path:
    - city sites (`CvCityAI.cpp` 1546, `CvUnitAI.cpp` 2217);
    - `findUnit` results for the join unit and the promised units (`CvContractBroker.cpp` 798, 823);
    - `getPathEndTurnPlot` (`CvUnitAI.cpp` 2252);
    - `pHzReachable` and `pHzBestPlot` in the logs.
  - No loop modifies the list it walks: there is no kill, joinGroup, split or pushMission inside any new loop.
  - Every `pushMission` and `AI_retreatToCity` is followed by `return`, which matters because the settler is gone after
    `MISSION_FOUND`.
  - Nothing inside the new broker block posts or erases a request. `AI_isDefended`, `AI_neededDefenders` and
    `AI_isDanger` only read state and fill caches, and `AI_doContractFloatingDefenders` runs only from the city's turn
    (`CvCityAI.cpp` 269). So the `const workRequest& request` and `makeContract`'s walk over `m_workRequests` stay
    valid.
  - The broker stores unit ids, not pointers. Dead units resolve to NULL and are skipped. The patch stores nothing new
    across turns except the log maps.
  - Path generator: R1 uses the player's temp unit, which it takes and releases inside
    `generatePathForHypotheticalUnit` (`CvPathGenerator.cpp` 1780-1805). `AI_chooseProduction` runs only from city
    contexts, never in the middle of a group move. R2's site loop overwrites the group's last path, but the chosen site
    is path-searched again before `getPathEndTurnPlot`.
  - The temp unit's first creation is not new: the broker and the city AI already create it every turn.
  - Overflow: the R2 limit is at most 100 turns (the largest speed percent is 1000). `1000 * getFoundValue / (turns + 1)`
    is the core's own formula (`AI_found`, 19422).
  - Every format string's argument count and types match.
- **(d) Determinism and saves.**
  - No header changed, so there is no new member and no stream field. Stage R confirmed that saves cross-load.
  - R2 waits on the unit's age (`m_iGameTurnCreated`, which is saved). After a save and load, R2 fires on the same turn
    it would have fired without the load: not at once, not never, not twice.
  - The broker is memory-only by the core's design. After a load its requests and tenders are gone, the settler posts
    again, and R1 sees `iNumSettlers` without the lost tender. That is one request again, not two, and the same as
    rebuilt15b does with its `UNITAI_ESCORT` requests.
  - Nothing uses rand.
  - Every walk is in index order: city sites, `cities()`, the `m_advertisingUnits` vector, the plot's unit list.
  - Branches that depend on logging change only the log, so log levels cannot desync a multiplayer game.
- **(e) Lending, the parts that hold.**
  - Two requests in ONE matching round cannot both take a city's last defender. The first match is still listed as
    contracted, so it counts in `iHzPromisedHere` (and in its staying count) for the second.
  - Several units for ONE settler in one round (the rc1 Inca case) are counted the same way.
  - A defender that has merged into a settler's group no longer counts as garrison, because the settler leads the group
    (leader priority 21 against 3, `CvUnitAI.cpp` 915 and 940) and `PUF_isCityGarrison` tests the group head.
  - A city in danger is refused (`CvContractBroker.cpp` 809).
  - The holes are listed in M1, S1 and note 9.
- **(f) Outside the gate (4+ cities, Medieval or later, human, NPC) the code is the rebuilt15b path byte for byte.**
  - Each insertion starts with the seat test, which has no side effects.
  - The R3 posting expression reduces to `UNITAI_ESCORT` without evaluating `AI_totalAreaUnitAIs`, and its log is
    gated.
  - The broker block fires only for requests of type `UNITAI_CITY_DEFENSE` with a join unit. None of the 13 core
    `advertiseWork` calls posts one: the city calls pass NULL, and the unit calls ask for `UNITAI_ATTACK_CITY`, `HEALER`,
    `GENERAL`, `HUNTER`, `HUNTER_ESCORT`, `INFILTRATOR`, `SEE_INVISIBLE(_SEA)` or `NO_UNITAI`. Only leftover R3 requests
    reach the block (note 2).
  - R1 also leaves the seat untouched while it is in financial trouble, because `iMaxSettlers` is 0 then.
  - `m_bRequestedUnit` is reset on each call (802), and a posted tender counts in `iNumSettlers` (947). So R1 asks for
    one settler at a time.
- **Patch script.** The header states the gate and each item as built. The paper's 9.5 shows that a fresh copy of T15
  plus the script reproduces T16 (857 files, 0 differing). I did not re-run it, because this review is read only.

## 5. What the bench should know before rc2 (section 9.4)

- Item 1: until M1 is fixed, read the lending city's defence on the TWO turns after each loan, not just the turn of the
  loan. "Not lent" lines are rare by design (S1).
- Item 4: the save's seat 0 has 26 cities, so only the new-game run (R2) tests the `isHumanPlayer(true)` half of the
  gate. That run stays required.

## 6. Second look (rc3), read only

Read: paper sections 10.1-10.5 and its "Review" section. In the rc3 tree (`c2cbuild16\Sources`) I read:
- `CvContractBroker.cpp` 20-120 (the memory), 154 (reset), 189-219 (cleanup), 355-370 (advertiseWork note) and 935-1058
  (the lending rule);
- `CvCityAI.cpp` 1607-1645 (R4);
- `CvUnitAI.cpp` 2196-2280 (R2).

I also traced the callees again: `CvPlayer::read` -> `reset`, `CvCity.cpp` 15700-15725 (the contracted build),
`CvSelectionGroupAI::AI_update` 136-212, `processContracts` and `AI_genericUnitValueTimes100`.

**Verdict: no must-fix open for rc3.**

**M1: CLOSED for my scenario.**
- L is lent on turn t and walks out: its group head is still garrison-flagged for X and runs a `MISSIONAI_CONTRACT_UNIT`
  mission to another plot. It is counted as leaving (989-1005) and is taken off the defence test (1030).
- On turn t+1, B finds no unit that stays (1006-1027), because the hunter is neither garrison nor a city AI type. B is
  refused as "the city's last defender".
- With a third garrison unit C, B is lent only if C alone meets the city's want. That is correct.
- R2 uses the same rule (2204-2218).

**A city whose only staying unit is wounded or immobile.**
- An immobile unit of a city AI type, or one in the garrison, really does stay, so counting it is right.
- A wounded unit also counts as staying. The defence test values it at full strength, because
  `AI_genericUnitValueTimes100` ignores damage. That is the core's own measure (`getGarrisonStrength`,
  `AI_guardCity`), so it is a note, not a fault of the patch. The city still keeps that unit on its plot.
- If wanted later: add `!pHzUnit->isHurt()` to the staying test (one term).

**S1: closed. The cost is bounded and nothing grows without bound.**
- *Per-turn work.* Only units the R3 rule refused are assessed again. That is one turn's refusals, cleared each
  `cleanup` (199-212). Each one is assessed once against every open request of its seat. The path search in
  `findBestUnit` runs only when the candidate's value beats the best so far. This applies only to `UNITAI_CITY_DEFENSE`
  units of gated seats that have an R3 request open. It is small.
- *Log.* "not lent" is written once per unit, settler and reason. "<n> refused unit(s) assessed again this turn" is one
  line per seat per turn while a settler waits. That grows with the turns waited, but stays bounded per turn.
- *Maps.* `hzR16R3Refused` is emptied for the seat every turn. `hzR16R3RefusalLog` and the R4 wait map gain one entry
  per refused unit or waiting settler, and are emptied in `CvContractBroker::reset`. Loading a save runs
  `CvPlayer::read` -> `reset()` -> the broker's `reset`, so they are emptied then, as on a new game.
- One consequence the paper already lists: a refused unit is assessed again against the seat's other open requests too.
  Gated seats only.

**R4 cannot loop.**
- `hzR16R4Claim` sets `bClaimed` for (owner, settler id) before the build (99-104), so each waiting settler can be
  claimed only once. A claim also needs the wait to have been noted this turn or the last.
- It is "once per settler per session": after a load the memory is empty, and a settler still waiting can get one more
  defender. That is at most one per waiting settler per load, so no build-every-turn loop.
- If no defender can be built, the claim is still used up (log "found no defender to train"). That is harmless.
- *Starving the AI.* R4 needs a settler to exist already (`iNumSettlers > 0`, a settler heading its group on the plot),
  so it never stands in the way of the settler build. It costs one defender of production per settler, which delays a
  worker by that much. In a one-city AI the capital usually keeps the R4 unit, because it needs 2 defenders after the
  first turns. The settler then waits for a re-assessment (S1) or for R2. Nothing more is built for it.
- *A refused R4 unit does not sit idle.* It starts with mission AI `MISSIONAI_CONTRACT_UNIT` on its own plot (`CvCity.cpp`
  15724). The first `processContracts(0)` of a turn returns true, and the group breaks out until the next slice
  (`CvSelectionGroupAI.cpp` 206-210). After `postProcessUnitsLookingForWork` the call returns false, so in a later
  slice `doUnitAIMove` falls through to `AI_cityDefenseMove`. That pushes a guard mission and so replaces the contract
  mission type. From then on the unit is an ordinary garrison unit.
- Until that first update, the R4 unit is not counted as staying, which errs on the safe side.
- *Same gate.* The build is behind `hzR16R1Seat(player)` (1612). The wait note in `advertiseWork` requires a
  non-human owner, an open `UNITAI_CITY_DEFENSE` request and a `UNITAI_SETTLE` join unit (365). Only gated seats post
  such requests.

**Crashes: none found.**
- The R4 claim and the wait memory are keyed by ids. R4 walks only live units on the city's plot, and the plot's unit
  list is not modified inside the loop: `pushOrder` comes before the `return`.
- *A dead settler* leaves a stale map entry, which is never followed as a pointer. Its request is erased (the target is
  NULL in `makeContract`). An R4 unit built afterwards finds no work and turns into a garrison unit as described above.
- *A captured city:* the new owner's queue does not keep the order (core). The old seat's broker entries are ids only.
- The new `%s%S` log arguments match (char* and wchar_t*).
- The R2 changes use NULL-checked `pHzCity` (`bHzInOwnCity` requires it), and the flags only add `MOVE_WITH_CAUTION`.
- No header changed. Nothing new is saved.
