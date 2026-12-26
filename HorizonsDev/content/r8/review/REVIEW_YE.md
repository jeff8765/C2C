ACCEPTED (2026-11-15 00:45)

# Review of batch YE - eight espionage missions (reviewer `r8-rev-society`)

Read: `staging\YE\` (mission XML, game text, `gen_ye.py`, `verify_ye.py`, `notes_YE.md`), facts
`ENGINE_FACTS_R8_SOCIETY.md` 5 and 9.5, DLL `CvPlayer.cpp` 15815-16914 (`canDoEspionageMission`,
`getEspionageMissionCost`, `getEspionageMissionBaseCost`, `doEspionageMission`), `CvCity.cpp` (counters and timers),
the live `CIV4EspionageMissionInfo.xml`.

Runs (00:40): `verify_ye.py` -> `0 errors, 0 warnings`; `hz_validate.py` -> `ERRORS: 0 WARNINGS: 9` (mission kind
unknown to the tool + 8 "text key not referenced"); `names_r8.py --batch YE` -> 0 clashes. All seven `TECH_HZ_*`
prerequisites are in `TECH_PLAN_R8.tsv` (thread CH); `TECH_CYBERWARFARE` is live and enabled.

## The engine finding - confirmed, and every mission is on the safe side

I re-read the code. The author is right on all three points:
* `doEspionageMission` (16450-16914) applies every non-zero effect field independently;
* `getEspionageMissionBaseCost` (15931-16315) is one `else if` chain: only the first non-zero field in the order
  treasury, steal tech, civic, religion, unit, project, production, bribe, building, buy city, culture, improvement,
  poison, unhappiness, revolt, counterespionage, anarchy, sabotage research, remove religion / corporation prices the
  mission and supplies its only repeat guard;
* the sabotage-research effect (16647-16655) calls `setResearchProgress(getCurrentResearch(), ...)` and
  `GC.getTechInfo(getCurrentResearch())` without the `NO_TECH` test its own branch makes (16226) - outside that branch
  it can index -1.

Per mission (XML as staged 23:38):

| mission | fields | priced / guarded by | other effects bounded? |
|---|---|---|---|
| Sow Dissension | unhappiness 4, revolt 1 | unhappiness: cast only while `getEspionageHappinessCounter() <= 0` (16193; the counter falls by 1 a turn, CvCity.cpp 1442-1445) | disorder 1 < unhappiness 4 (both x speed percent) - cannot be recast while in disorder |
| Agents Provocateurs | unhappiness 3, revolt 2 | unhappiness | 2 < 3 - same |
| Black Propaganda | unhappiness 6, war weariness 100; Advanced Espionage | unhappiness; target at war (15902) | the weariness timer is a percent that falls by 20 a turn (`doWarWeariness`, CvCity.cpp 21620-21625): 100 is gone after 5 turns, the guard lasts 6 - no stacking |
| Raid the Design Bureau | steal tech (factor 75), destroy production (500); two-phase | steal tech: 250 + 175 percent of the chosen technology; `canStealTech` | production wipe rides on a price of at least 175 percent of a technology; the popup's choice is the technology (the only choice field) |
| Cyberattack | destroy production (400), `bDisablePower`; Advanced Espionage | destroy production: 1000 + 500 percent of production in hand | power guard: `canDoEspionageMission` needs `isPower()` (15886-15901), false while `getDisabledPowerTimer() >= 1` (CvCity.cpp 10120-10123) - no repeat for 6 turns x speed |
| Read Their Dispatches, Blind Their Satellites, Harden Our Ciphers | counterespionage only | counterespionage: not while turns are left against that team (16211) - one guard shared with the live mission, so none of the four stacks the added modifier | - |

No mission carries sabotage research, treasury theft, culture insertion, anarchy or a choice field it does not use.
Costs sit inside the live range and near the live equivalents (Support City Revolt 650 for 1 turn of disorder,
Foment Unhappiness 120, Steal Technology 150 percent, Disable Power 750, Perform Counterespionage 100 for 10 turns at
200 percent).

## Findings

1. NOTE - one theoretical margin: unhappiness turns are multiplied by the spy's `getExtraEnemyHeal()`, disorder turns
   by `getExtraNeutralHeal()` (16582, 16594). A spy with much more neutral than enemy heal bonus could make Agents
   Provocateurs' 2 turns of disorder outlast its 3 turns of unhappiness. I found no promotion with heal changes that
   any spy unit can take (UNITCOMBAT_SPY and the spies' sub-combats: 0 hits), so it cannot happen today. If a later
   batch gives spies heal promotions, set the disorder to 1 or the unhappiness to 4.
2. NOTE - AI: offensive missions are scored by their fields and used at war (Sow Dissension, Agents Provocateurs,
   Black Propaganda, Cyberattack, Raid the Design Bureau). The three defensive missions tie with the live
   counterespionage in `AI_espionageVal` and lose on index, so only humans use them. That is the coordinator's
   accepted decision. The target of a mission gets a message, not a popup (16910).
3. NOTE - the mission name is the only text the game shows (no Pedia, Help or button per mission - read and agreed);
   names are plain and not instructional. Old saves: module missions are appended after the core 29, so no live
   index moves.
