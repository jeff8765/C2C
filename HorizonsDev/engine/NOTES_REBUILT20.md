# Engine rebuilt20: the city AI's building valuation (2026-12-13)

User decision, 2026-12-13: "let's try to fix the AI engine too, they should be able to win the Swarm keystone as
well." The findings behind every item are in `HorizonsDev\content\audit\ai\AI_AUDIT.md` (the AI audit of 2026-12-12/13).
The Keystone change is Python (round 16's batch SW, section "Python" below).

## What it is

- `rebuilt20` = `rebuilt19b` (the engine in use since 2026-12-09: rebuilt18 + Sun Room grow G1 V1 L1 G2) + the items of
  `engine\apply_patches20.py` that the bench accepted (section "Which items went in"). The tree that was patched was
  confirmed as the live one: `dllswap.py status` named rebuilt19b with DLL sha1 66080eb1552a, the sha1 of
  `C:\Users\jeffr\HorizonsStore\engine\c2cbuild19b\Build\FinalRelease\CvGameCoreDLL.dll`.
- Each candidate was built in its own copy of that tree (robocopy of `c2cbuild19b`, `*.log` excluded,
  `Build\unity\Unity*.cpp` deleted, the copied DLL / PDB renamed `*.old`), then
  `python engine\apply_patches20.py --src=<tree>/Sources [--skip=...]` and `bash engine\build20<x>.sh`
  (= build18.sh with the tree's name). Each build took 2.5-3.5 hours (the 32-bit link alone 60-90 CPU minutes).
- ONE file changes (`CvCityAI.cpp`, marker lines "Horizons r20"); `engine\dll\<variant>\rebuilt20.patch` is the diff
  against rebuilt19b. No header, no data member of a saved class, no virtual function, no save-format change: saves
  move freely between rebuilt19b and rebuilt20. `engine\pecompare.py` against rebuilt19b: "compatible at the interface
  level" for every variant. It is a grow engine like rebuilt19b (same Sun Room code), so the tools' engine guards name
  it with the grow engines (`tools\hz_p161.py` GROW_PREFIX, `tools\hz_r12.py` ENGINE_PREFIX, `tools\strata_unit.py`
  DLL_PREFIX: `rebuilt20` added on 2026-12-13).
- Shared machinery `engine\r20patch.py` = `r18patch.py` with the marker "Horizons r20".

## The items (line numbers of the rebuilt19b CvCityAI.cpp)

| item | audit fix | what changes | why |
|---|---|---|---|
| P1 | 1 | For computer players the first building call of `AI_chooseProduction` ("really easy production trumps everything", 1649) asks for PRODUCTION + the city's `iEconomyFlags` (gold, research, maintenance, happy, healthy, espionage); still only buildings of at most 2 turns (x game speed). A human's governor keeps the production-only call. (rc1 also added WONDEROK.) | The cached `GetValue` (4553-4618) counts a building only if its value in the asked buckets is above the threshold, so a building without production scored 0 in the call that decided every choice of the round-14 bench (T10 / T12: 97 % of value lines). |
| W2 | 5 | A wonder roll for computer players right before that call, with the rules of the existing "opportunistic wonder build 3" (3336-3378). | The wonder calls (2365, 2596, 3378) are reached only when every earlier call fails. **Rejected by the bench** (below). |
| W1 | 5 | A national wonder (limited, not a world wonder) gets +10 in the WONDEROK index in a city of production rank <= 3, so the calls that carry WONDEROK (economy 2683, culture 2476 / 2491) consider it. (rc1 put it into the WORLDWONDER bucket itself.) | National wonders (capstones, destiny stations, regional institutions) had no focus value of their own. |
| P2 | 2 | PROPERTY and INVESTIGATION values get their own cache indices (20, 21; NUM_ALL 20 -> 22) - x10 / x5 - and GetValue adds them when the call carries the flag; the filter lets investigation buildings into an INVESTIGATION call. x1 in ANY as before; the value no longer goes into the EXPERIENCE bucket (an "additive" form that kept it there was built only inside rc3e). | GetValue loops bits 0-17 only (4567), so the property-control building call (15154) and the investigator call (15575) scored every building 0 and never chose one. |
| P3 | 3 | `getPropertySourceValue`: a property with an era target level (only PROPERTY_EDUCATION) is normalised over 8 x the target of the owner's era (at least 2,000), centred on the target, clipped to the operational range. | Education's range is +-2,000,000: every education source was worth 1. Other properties unchanged. |
| P4 | 4 | Maintenance modifiers are valued as the gold they save per turn (city modifier in this city; global / area / connected-city / distance / coastal-distance / number-of-cities modifiers in every city of the owner they reach), at the scale of the existing upkeep cost, into GOLDANDMAINTENANCE. | The MAINTENANCE bucket was never filled. |
| P6 | 6 | `AI_getBuildingYieldValue`: Global / AreaYieldModifiers summed over the owner's cities. | It looped `GET_PLAYER((PlayerTypes)iI)` with iI the yield index. |
| P7 | 7 | Building / global building production modifiers: `iOriginalCost * 100 / (100 + iModifier)` in both value paths. | Integer division made any positive modifier "the building becomes free". |
| Y1 | 8 | A building's PowerYieldModifiers count in a powered city. | Not valued. |
| Y2 | 8 | BonusYieldChanges: food and production parts valued (x8, resources the city has). | Only commerce was read. |
| Y3 | 8 | LocalSpecialistYield / CommerceChanges valued per specialist of that type the city has (x4). | Not read. |

Not taken (audit fixes 9-11): capstone progress, the flavour term in the cache path, the civic property value (each
needs its own design; see AI_AUDIT.md). `TechYieldChanges` / `TechCommerceModifiers` needed nothing: they ARE read
through the CvTeam helpers (the audit was corrected).

## Python (round 16, batch SW; through the pack's pipeline)

Source tree `content\r16\staging` (SW, MF, DY), synced to `staging\` by `content\r16\tools\sync_staging_r16.py`;
texts generated by `gen_sw.py` / `gen_mf.py` (16.1 copy in `content\r16\grow\staging\MF`) / `gen_dy.py`; the plan
constants `content\r16\plan\constants_r16.tsv`. Before-copies: `content\audit\ai\_work\r20\before_r20_staging\`.

- The Keystone goes to the leading builder of ANY kind (it was the leading human).
- Rivals: one AI at most 50 % of the places (was 15); no total cap (was 45 %: the Swarm Entire needs 90 %, so a lower
  total cap would stop a swarm the AIs build alone); a purchase turn every 3 turns (was 6), up to 2 x max(1, places /
  104) fields; each field costs the AI one field's mass AND 25 % of the Cohort's 6,000 in gold (was 10 %, no mass).
- The mass stand-in: an AI that knows Mercury Disassembly opens a virtual quarry every 8 turns (x speed), up to 8,
  paying the quarry's 1,000 gold (x speed); virtual quarries age and yield as real ones into the same capped stock.
- The Coordinator stand-in: an AI that holds the Keystone and knows the Coordinator's technology, while nobody has a
  Coordinator, the Dyson victory is on and none of its own cities could build one, pays 300 % of the Coordinator's
  iCost in gold (240,000 at Normal, at most 20 % of its treasury a turn) and raises it in its capital; everybody is told.
- Tests: `staging\SW\_work\py_check\test_sw.py` in the game's own Python 2.4.1: 159 checks, 0 failed
  (`out_py24_r20.txt`; the round-16 sections run with the installed rules, section R20 with the new ones).
- Installed 2026-12-13 15:15 (`assemble.py --no-pack-models --dll rebuilt19b --r13-acts=I,II --keep-going`, then
  `integrate.py install --dll rebuilt19b`: 6 files - HzSunward.py, HzSunwardData.py, SW / MF / DY GameText, and TY's
  guide pages regenerated from the building raise of the same day). The assembly's step "balance plan on final/
  (wonder_rebalance.py apply)" fails since the building raise (7 raised World Wonders no longer carry the wonder plan's
  values); `building_raise.py check final` confirmed every raised value in final/ before the install. Fixed
  2026-12-14: wonder_rebalance.py accepts values superseded by the raise plan, and assemble.py runs building_raise.py.

## Bench (2026-12-13; scenarios and scripts in `content\audit\ai\_work\r20\`)

Difficulty **Monarch** (the user: on Chieftain the AI makes little progress; C2C's Chieftain makes the AI pay 112-116 %
of costs, Monarch 84-94 %, Emperor adds an era penalty - Monarch is the first level where the AI is favoured without
its bonuses swamping the valuation). Quickstart ignores QuickHandicap, so the scenarios set the game's handicap through
seat 0 (`setAIAutoPlay` + `setHandicap(.., True)`: CvGame::averageHandicaps counts a disabled human seat).

**Uptake runs (U):** C2C_Pangaea, Standard, Normal speed, 8 civilizations, all AI; every civilization granted every
technology of era <= 4 (Renaissance) at turn 30, then played to turn 130 (`r20_soak.py`, `run_soaks.ps1`, seeds A-D).
**Progress runs (P):** the same map from turn 0 to 200 with no grant. Measured: cities, population, score and
production of all AIs at the end; (civ, building) pairs built after the start by origin and kind; property buildings;
mean crime and disease per city; uptake = built / ever buildable (`analyse_soak.py`, `summarize_ab.py`).

Means over the seeds (`summarize_ab.py`):

| | rebuilt19b (ABCD) | rc1 (AB) | rc2 (AB) | rc3a (AB) | rc3b (ABCD) |
|---|---:|---:|---:|---:|---:|
| items | - | all, P1 + WONDEROK, W1 in WORLDWONDER | all | all but P1 | all but P1 and W2 |
| cities (all AIs) | 14.0 | 14.0 | 13.5 | 13.5 | 15.0 |
| population | 121.5 | 112.5 | 101.0 | 109.0 | 126.2 |
| score | 4143 | 4172 | 3827 | 3909 | 4205 |
| production (hammers) | 2014 | 1179 | 951 | 1178 | 2090 |
| ordinary buildings built | 438.8 | 257.5 | 251.5 | 263.5 | 446.2 |
| - of them ours | 151.0 | 49.0 | 54.5 | 58.0 | 147.8 |
| national wonders built | 5.8 | 39.5 | 6.0 | 4.5 | 7.8 |
| world wonders built | 3.8 | 7.0 | 11.5 | 22.0 | 4.5 |
| property buildings built | 220.8 | 173.5 | 153.0 | 171.0 | 232.0 |
| crime (mean per city) | 55.7 | 83.7 | 75.8 | 91.2 | 51.5 |
| disease | 52.5 | 69.9 | 83.5 | 75.0 | 47.4 |
| uptake (all) | 6.62 % | 5.15 % | 4.15 % | 4.40 % | 6.77 % |

rc3e (P1 without W2, P2 additive; seed A only, the series was stopped): cities 12, population 112, score 3958,
**production 1188**, ordinary buildings 356 (ours 88), crime 93, uptake 4.6 % - P1 alone already costs about 40 % of
the production.

What it showed:
- **W2 (the wonder roll before the first call) cost the AIs about half their production.** With it the AIs started
  wonders in their best cities over and over (rc3a: 22 world wonders against 4) and built 40 % fewer ordinary
  buildings; population and score fell. rc1 also poured production into national wonders (W1 then fed the WORLDWONDER
  bucket). W2 is out; W1 now feeds WONDEROK.
- Without P1 and W2 (rc3b) every progress figure is equal or better than rebuilt19b's (4 seeds), crime and disease a
  little lower, uptake equal.
- **P1 (economy flags in the first call) also cost the AIs about 40 % of their production** (rc3e, which has P1 but
  not W2): with the economy buckets in the two-turn call the AIs filled their queues with cheap commerce, happiness
  and health buildings and built far fewer of the production buildings their economy grows on. The production-first
  cascade the audit criticised turns out to be what keeps the C2C AI's economy growing; the audit's fix 1 is withdrawn
  (AI_AUDIT.md). The other way to reach the pack's buildings - pricing them to their value - is the balance agent's.

Progress runs (P, seeds A B, rebuilt19b against rc1): the AIs stay at one city each until about turn 160 (Tribalism)
on both engines; at turn 200 17 / 15 cities against 13 / 16 - no difference beyond the seeds. Technologies per AI 69 /
74 against 73 / 70.

**The Keystone and the Dyson victory (`r20_swarm.py`):** C2C_Sol, Standard, every technology granted, 3,000,000 gold
each, the swarm's pace constants shortened in memory for the bench only (AI_LAG 2, AI_QUARRY_EVERY 1, AI_PERIOD 1,
AI_BUY_MULT 4; prices, caps and the floor as installed), engine rebuilt19b (the Python is engine-independent).
- r20W1 (Mastery on, as in the player's game): 184 places seeded by turn 19; every AI opened its 8 virtual quarries
  (1,000 gold each) and bought fields with mass + 1,500 gold each; stage 5 on turn 45; all 184 places full on turn 47;
  the Keystone went to the leader (24 fields, tie broken by player id) on turn 48, which paid 240,000 gold and raised
  the Coordinator the same turn. No victory ends a Mastery game (CvGame::testVictory clears the winners while
  VICTORY_TOTAL is valid) - as for a human.
- r20W2 (Mastery off, player 0 without Mercury Disassembly so that a pure AI leads): Scandinavia (player 1, an AI)
  got the Keystone on turn 51 with 28 of 184 fields, raised the Coordinator (240,000 gold) and **won the Dyson Swarm
  victory** (game state over, winner 1).
- r20W3 = r20W2 on the INSTALLED state (engine rebuilt20 + the installed Python): Scandinavia again got the Keystone,
  raised the Coordinator and won the Dyson Swarm victory on turn 52.
- All three runs: no Python error (PythonErr.log empty, no HOOKERROR), no scenario error.

Not seen: a real-pace swarm (the bench shortened the waits), an AI that competes with a human for the Keystone,
Snail speed.

## Which items went in

**rebuilt20 = rc3b = P2 P3 P4 W1 P6 P7 Y1 Y2 Y3** (the script's ITEMS; P1 and W2 are its REJECTED list). Installed
2026-12-13 ~21:40 with `python tools\integrate.py engine use rebuilt20` (the engine records of rounds 10 and 12 now
name rebuilt20); `integrate.py check --deep --dll rebuilt20`: exit 0, 7,828 of 7,828 files byte for byte.

What it does for the AI, in short: property-control and investigator buildings can now be chosen by the calls meant
for them; education is valued; maintenance modifiers are worth the gold they save; national wonders compete in the
economy and culture calls of the best cities; global yield modifiers, building production modifiers, powered yield
modifiers, resource yields and local specialist yields are valued correctly. What it does not do: it does not change
the order of the AI's build calls (production first), so the share of our buildings the AI builds stays about what it
was (uptake 6.8 % against 6.6 %).

Turn time (uptake runs, turns 35-130, PC busy with builds in all of them): rebuilt19b 4.2-9.6 s, rebuilt20 3.7-10.4 s
- no difference visible. Python errors: none of ours (one core `triggerNewWorldCities` line in seed D on both
engines).

## Way back

- Engine: `python tools\integrate.py engine use rebuilt19b` (game closed). Saves load both ways (no format change).
- Python: put the files of `content\audit\ai\_work\r20\before_r20_staging\` back into `content\r16\staging` (SW, MF,
  DY), restore `content\r16\plan\constants_r16.tsv` from the same folder's copy if wanted, `python -B
  content\r16\tools\sync_staging_r16.py sync`, assemble and `integrate.py install`. Or keep the Python: it does not
  depend on the engine.
- The candidate engines stay in `engine\dll\` (rebuilt20-rc1, -rc2, -rc3a, -rc3b (= rebuilt20), -rc3e) for later
  comparisons; their trees are `C:\Users\jeffr\HorizonsStore\engine\c2cbuild20`, `20b`, `20c`, `20d`, `20g` (`20e`, `20f`
  were stopped unfinished).
