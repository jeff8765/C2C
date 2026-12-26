# Round 12 "Worldwright" - design guide, VERSION 1 (2026-12-01 evening, coordinator)

**AS INSTALLED (2026-12-03, coordinator): this guide is the DESIGN of 2026-12-01 and is kept as written.** What the
round became is recorded in `content\r12\DECISIONS_R12.md` (25 decisions), `content\r12\CONTENT_PLAN_R12.md` (final
names and numbers), `content\r12\INSTALL_R12.md` (what is installed, the remove commands) and
`content\r12\BENCH_R12.md` (what was seen in the game). Differences from this design worth knowing: the engine in
use is `rebuilt15b` (= rc5: the three scripts below plus AI items A4-A6, `engine\ENGINE_BUILD_R15.md` 6d-6f);
the AI builds the map works rarely and never canals; Act II has 18 models (not 40-60); Act III is called "History".

Version 1 is written from the six Stage 1 papers in `content\r12\research\` (ENGINE_MAP_EARTH, ENGINE_MAP_EARTHAI,
ENGINE_MAP_SKYLINE, ENGINE_MAP_AIPERF, UI_MAP_CHRONICLE, CENSUS_R12 + SAVE_FRONTIER_R12). Where this guide and a
paper differ, the guide and `content\r12\DECISIONS_R12.md` rule. Nothing here has been run in the game yet: every
act starts with a probe.

## The request and the shape

The player, 2026-12-01: "Let's do round 12, even more ambitious than previous rounds!" The round is ambitious in
kind, not in count: new things to DO and SEE at the level of the map and the empire. **No new ordinary per-city
building unless a system needs it.** Three acts, installable one by one, plus pay-back work in the same engine
build.

## Engine `rebuilt15` (one build line; source tree see section "Places")

Patch scripts in `content\r12\engine\`, each composable on the `rebuilt14` source, each with `--check`:

| script | content | size | from paper |
|---|---|---|---|
| `apply_patches15perf.py` | AIPERF items 1-6 (exact: enabler dependents list, `doDelayedDeath` without the copy, property solver without zero-effect contexts, `AI_outcomeMission` early return, cheap-first per-city scans, spawn plot buckets), items 7-8 (intended AI changes: production boost cap + 64 bits, election index bug), and the read-only Python binding `getEventOccuredTurn` for Act III | ~190 lines | AIPERF 3, UI F |
| `apply_patches15earth.py` | EARTH E1-E8: safe reshape (units are moved, never deleted under a running build), area guard + repair, lake fidelity, build tag `PlotTypeChange`, build tag `iRiverChannel`, canal chains on `bCanMoveSeaUnits`, local canal / choke refresh, Python bindings | ~500 lines | EARTH |
| `apply_patches15earthai.py` | EARTHAI B1-B3: map-work valuation hook with the potential rule (a terrain work only if the terrain's base-yield sum rises), vetoes, deferred land / water flip for sea workers, `AI_improveLocalPlot` sea fix, "leave old improvements" guard | ~280 lines | EARTHAI |

AIPERF items 9-10 (resource values, `AI_safety`) only if the profile shows them. Not in round 12: AI training of
action units, AI space settlement (its own round), the softer Speaker rule. No save-format change anywhere; older
saves load.

## Act I - Earthworks

**The works (worker / sea-worker builds; names are working names, the designer fixes them against the census):**

| work | what changes on the map | carrier | first technology (column) | AI |
|---|---|---|---|---|
| Dig Channel | one real river edge, chosen by the engine (extends existing fresh water; flow away from the source) | `iRiverChannel` build, placeholder improvement | Irrigation (27) | yes, where it irrigates farms / reaches a city |
| Cut Canal | canal tile: primary improvement, ships pass, chains allowed | improvement with `bCanMoveSeaUnits` | Canal Systems (41) | no (never built by the AI; AI ships may use the player's if open borders) |
| Empolder | shallow coast water -> land (`TERRAIN_MARSH`; the live `IMPROVEMENT_HZ_POLDER` is the natural next step) | `PlotTypeChange` build by a sea worker | a medieval drainage technology | yes, guarded |
| Land Fill | shallow coast water -> land (plains), faster, later | `PlotTypeChange` build | an industrial technology | yes, guarded |
| Flood Reservoir | flat land beside a river -> fresh-water lake (a lake beside a city counts as coast for 431 live buildings) | `PlotTypeChange` build | a dam technology | yes, guarded, never beside its own river works |
| Cut and Fill | hills -> flat land (late) | `PlotTypeChange` build | an industrial technology | no |

Rules (decisions 7-9): a reshape is refused on a city plot, where it would force a whole-map area rebuild (joining
land masses, closing a strait), and where it would take the river side from a neighbouring city or river-needing
improvement; the new works are OFF for the player's automated workers by default (switch in the BUG Automations
tab); terraces, qanats, hydro dams and polders already exist as improvements and are NOT redone.

**Great works of the land.** Python (`HzWorldwright.py`) counts what a civilization has done to the map - channels
dug, canal tiles, plots reclaimed, reservoirs - per player and per city, and places hidden marker buildings at
thresholds. New World Wonders and a few National Wonders require a marker in the city ("requires 6 reclaimed
plots in this city's radius"). About 24 World Wonders + 6 National Wonders, none of them on the no-duplicates list
(`research\earthworks_buildings.tsv`, 146 live works): free are e.g. Kiel Canal, Aswan High Dam, the Zuiderzee
polders, Thames Barrier, Grand Coulee. Existing pack wonders (Suez, Panama, Grand Canal, Erie, Corinth, Hoover,
Itaipu ...) get a tie the other way round where it is cheap: a line in the marker logic that counts them as works,
never a change of their own XML.

**The Earthworks thread: about 24 new technologies woven into the main tree at column 27 or later** (the player's
standing preference: new technologies stand IN the tree and existing ones come to depend on them). About 12 for
Earth (drainage, pound locks, dredging, river regulation, ship canals, large dams, land reclamation, storm-surge
barriers, desert greening ...) and about 12 for the Sol bodies (the real terraforming proposals). The EARLY works
attach to existing technologies (Irrigation 27, Plumbing 30, Canal Systems 41), so Act I's first builds do not
wait for the weave.

**New worlds: staged terraforming of Mars and the Moon** (and a Venus line without a terrain change). A paced
Python process, started and advanced by world projects named after real proposals (orbital mirrors, imported
volatiles, the L1 magnetic shield, paraterraforming, the Venus sunshade), spreads 2-3 stage features plot by plot
over many turns; the last stage switches the plot to the live `TERRAIN_GREEN_MARS` / `TERRAIN_GREEN_MOON`, which
round 8's living-world improvements, 11 buildings and the Garden victory already read. No new terrain type (the
round-8 save trap). Budget about 20 terrain + 50 feature changes per turn until measured. The live P2K
"Terraformed <body>" wonders keep their effects and become milestones of the process.

**Also in the Act I Python:** a one-time repair after load that refreshes irrigation, river trade connection and
fresh-water health (the river edit of 2026-11-18 left them stale in the player's game); the automation default;
30 true stories of earthworks (events, paced by the round-11 story pacer); guide pages and hints.

**Units:** the works belong to the live worker and sea-worker lines. At most 8 new units, only where a work needs
one (e.g. a dredger in the work-boat line, a terraforming rig for the Sol projects).

## Act II - Skylines

Method (decision 5): art define + model only. Probe: Step Pyramid of Djoser (4x4 lot), Stelae of Aksum (2x2),
Pantheon (3x3). Then 40-60 models from `research\skyline_candidates.tsv` in waves of about 15, earliest wonders
first, each accepted on real game pictures. Models also for Act I's canal tile and the reshaped-land works that
need one.

## Act III - History

Decision 4: the screen "A History of <civilization>" with the Book (narrative by era, from the replay record,
city and building dates, the pack's own records and - with the new binding - the event history) and the Ledger
(threads and capstones, races, sagas, destinies, ladders, works of the land). Module `HzHistory`, hot key
Alt+Ctrl+H and a main-interface button. About 2,000 lines of Python 2.4 + tests under the game's own python24.dll.

## Batches (codes from the census)

| code | content | act |
|---|---|---|
| KA | the builds, placeholder improvements, the canal improvement, schema tags, automation default | I |
| KB | great works of the land: wonders + markers | I |
| KT | the Earthworks thread: technologies, texts, quotations, the weave (generation r12) | I |
| KS | Sol terraforming: stage features, world projects, the paced process | I |
| KE | stories | I |
| KU | units | I |
| KP | `HzWorldwright.py` (counters, markers, repair, process) | I |
| KX | guide pages and hints | I |
| VK, VL, VM | wonder models, waves 1-3 | II |
| JK | `HzHistory` | III |

## Probes before volume (Stage 3)

- On the installed game, Python only, on a copy of the save (EARTH P1-P4, P6): a river edge set at run time, a
  coast plot turned to land, a plot turned to lake, the cost of a whole-map area rebuild, ships through two forts.
  Values without pictures first; the pictures in ONE declared picture session together with:
- three wonder models on a test stage (also on a copy of the player's save: do they show on wonders already built?);
- the History screen opened at 1366 / 1600 / 1920;
- one profile of a turn of the player's game with and without autoplay of the player's cities (decides how the
  perf items are ranked).

## Places

- Engine source of the installed `rebuilt14`: the durable copy `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14`
  (copied 2026-12-01 from the only complete tree; READ ONLY, never edited, never built in). Work in a copy,
  `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15`. `HZ\engine\c2c\Sources` holds rounds 1-7 only.
- The player's save, copies for tests: `content\r12\research\save_copy\`.

## Constraints

Cut-off column 26 (decision 6). The running game must keep loading. Memory: about 800 MB of room; every act
states its cost. Usage: at most about 8 agents at once; research and graphics on Opus; reports by turn end.
