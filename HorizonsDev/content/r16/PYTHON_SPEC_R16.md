# Round 16 "Sunward" - Python specification (design, nothing installed)

Written by `r16-design`, 2026-12-07. `<mod>`, `HZ`, `R16` as in `AGENT_RULES_R16.md`. `SRC` = the engine source of the
installed `rebuilt18`, `C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources` (read only). Line numbers of
`HzVoyages.py`, `HzWorldwright.py`, `HzWorldwrightData.py`, `HzCrescendo.py`, `HzCrescendoData.py`, `HzHistory.py`
are those of the files installed under `<mod>\Assets\Python\Contrib` on 2026-12-07. Game Python is 2.4: no `with`,
no conditional expression, no `any` / `all`. A fact without file and line is marked UNVERIFIED. Every number below is
a constant of `HzSunwardData.py`, copied from `plan\constants_r16.tsv`.

## 1. Files (all new; no file of an older round is edited by hand)

| File | What |
|---|---|
| `Assets\Python\Contrib\HzSunward.py` | record, pulse, finding the Sun, berths, the two ledgers, stages and looks, mass, beam and markers, rivals, Keystone, the three hooks, story rules, Book facts |
| `Assets\Python\Contrib\HzSunwardData.py` | constants, Type names, the story rule table, text keys |
| `Assets\Python\Contrib\HzSunwardScreen.py` | the Swarm tab (batch SU); imported lazily by `HzSunward` when the tab is first drawn |
| `Assets\Modules\Horizons\Horizons_SW_CIV4EventTriggerInfos.xml` + `..._EventInfos.xml` | ONE pulse trigger `EVENTTRIGGER_HZ_SW_PULSE` + its never-fired event (model: round 15's `Horizons_LV_...`) |
| block `# horizons-sunward begin / end` in `Assets\Python\EntryPoints\CvRandomEventInterface.py` | wrappers `hzSunwardPulse`, `hzSunwardStory` (model: the block `# horizons-voyages`, lines 7384-7416) |
| block `<!-- horizons-sunward begin / end -->` in `Assets\Config\init.xml` | `<events module="HzSunward"/>` (model: lines 119-121) |

`tools\integrate.py` learns the round name `sunward` (two fenced blocks, as for `voyages`): the tools agent's work.
Removal deletes the two blocks and the new files.

## 2. Data model

One record in the save: `SdToolKit.sdGetGlobal("Horizons", "sunward")` (as `HzVoyages._load` / `_store`,
HzVoyages.py 370-383). Plain ints, lists and dicts only.

```
{"v": 1,
 "t0": turn of the first pulse in this game (activation),
 "old": [teams that owned the Coordinator at t0],                       # section 9c
 "scan": next plot index of the search for the Sun, -1 = done,
 "sun": [plot indices of the Sun's plots], "c": [centre x, centre y],
 "ring": [plot indices at distance 1..RING_DEPTH with the ring terrain],   # candidates, fixed once found
 "seed": 0 not yet / 1 berths asked for (first player knows Swarm Orchestration),
 "n": number of places at the last audit (berths + fields),
 "f": {plot index: [player or -1, turn]},                                # the field ledger - the truth
 "q": {plot index: [player, turn opened]},                               # quarries; the feature is the truth
 "st": world stage 0-5, "stT": [turn each stage was reached], "lk": stage whose looks are complete,
 "wt": game turn of the last world step, "key": player who holds the Keystone or -1,
 "p": {iPlayer: {"civ": civilization Type,                               # slot reuse check, as HzVoyages
                 "m": mass, "d": [research, industry, sails, mirrors] in eighths (sum 8),
                 "mk": [R, I, M] the values the capital's markers encode now, "cap": id of the city that holds them,
                 "tk": turn Swarm Orchestration was first seen, "ff": turn of the first own field,
                 "ai": turn of the AI's last purchase, "chg": dial changes, "off": turns taken off flights}}}
```

Computed, never stored: a player's field count (one pass over `f`, at most about 120 entries), quarry stages (from
the turn opened), mass income, beam points, shares, the forecast. Speed percent:
`GC.getGameSpeedInfo(GAME.getGameSpeedType()).getSpeedPercent()` (HzCrescendo.py 182); `sp(x) = max(1, x * percent // 100)`.

## 3. The pulse

`EVENTTRIGGER_HZ_SW_PULSE`: `iWeight -1`, recurring, `PrereqOrTechs TECH_HZ_MERCURY_DISASSEMBLY,
TECH_HZ_SWARM_ORCHESTRATION`, `PythonCanDo hzSunwardPulse`, which always returns False. The facts are round 15's
(`PYTHON_SPEC_R15` 3, read there in c2cbuild16: tested once per turn per player at the start of that player's turn;
the technology gate is tested in C++ before Python; nothing runs under GAMEOPTION_NO_EVENTS). So a player who knows
neither technology costs nothing, and a game in which nobody does never calls the module.

`HzSunward.pulse(argsList)` = `_pulse(iPlayer)` in try / except, timed into `STATS["pulse"]`, returns False:

1. ids resolved once per session (`_ids()`); any required Type missing -> the module is dormant (one log line).
2. record loaded; none -> created with `t0`, `old`, `scan` 0.
3. **world step**, if `rec["wt"] != game turn` (section 4): at most once per game turn, by whoever's pulse is first.
4. player part (`civ` check as round 15; a reused slot starts a fresh part, its fields in `f` become owner -1).
5. human only: `m = min(cap, m + income)`; income = sum of `QUARRY_RATE[stage - 1]` over own entries of `q`.
6. `tk` set when the team knows Swarm Orchestration; nothing below runs before it.
7. `_beam(iPlayer)` (section 6) if the points, the dial or the capital changed; `_feed(iPlayer)` (section 5).
8. `_sails(iPlayer)` (section 9a). 9. AI: `_rival(iPlayer)` (section 8).
10. record stored if anything changed.

## 4. The world step (once per game turn), in this order

| step | what | budget |
|---|---|---|
| find the Sun | while `scan >= 0`: read `SCAN_PER_TURN` 6,000 plots (`CyMap.plotByIndex`, `getTerrainType`), collect `TERRAIN_SUN`; at the end keep the plots 8-connected to the first one, compute the centre (mean of the offsets from the first Sun plot), build `ring` (distance 1..2, terrain `TERRAIN_INNER_SOLAR_SYSTEM`). Fewer than `MIN_PLACES` 8: `scan = -2`, dormant for this game | 7 turns on a 200 x 200 map, once per game; starts at Mercury Disassembly (column 171), so the ring is known long before column 177 |
| seed | when `seed == 1` and berths are still owed: for ring plots with no feature, no improvement, `_free(p)` (below): `_setLook(p, BERTH, 0)` | from the shared look budget |
| stage | `st` = highest s with `fields * 100 >= STAGE_PCT[s] * n` (stage 1: one field); never lowered; on a rise: `stT`, the stage marker to every living player whose team knows Swarm Orchestration, one message, all beams dirty | a few integer operations |
| looks | if `lk != st` or the audit asked: walk fields, then (stage 4+) Sun plots, from a cursor kept in memory; where the plot's feature is not the stage's, `_setLook`; a full pass without a change sets `lk = st` | `FEATURES_PER_TURN` 12 changes per game turn (40 until bench W9, 16 until patch 16.1) in all: seed + looks + quarries + the rivals' new fields, ONE budget (decisions 25, 28.4) |
| quarries | every 4th turn: for entries of `q` whose stage by age is above the feature shown: `_setLook(p, CUT_B or CUT_C, variety kept)` | same budget |
| audit | every `AUDIT_EVERY` 10th turn (section 10) | about 120 + 60 plot reads |
| Keystone | at stage 5, while `key == -1` (section 9c) | one pass over `f` |

**The one choke point for rule 11.** `_free(p)`: `not p.isCity()` and no city on the eight plots around it
(`plotXY`, wrap-aware). `_setLook(p, iFeature, iVariety)` returns False without touching the plot unless `_free(p)`;
EVERY `setFeatureType` call of the module goes through it (grep-able: the review checks that there is exactly one
`setFeatureType` in the file). `CyPlot.setFeatureType(iFeature, iVariety)` is the call round 12 uses
(HzWorldwright.py 1377-1397); it has no legality test (SRC CvPlot.cpp 7821-7970) and redraws only when the feature
TYPE changes (12205-12240), which is why each density is its own Type.

Field look of a plot: Type by stage (`FILMS_A` 1, `FILMS_B` 2, `FILMS_C` 3-5); variety = bearing of the plot from the
centre, `int((atan2(dy, dx) + pi / 8) / (pi / 4)) % 8`, 0 = the plot lies east of the Sun (the modeller's file `_o0`).
Veil variety = plot index % 3.

## 5. Events handled (BUG `<events module="HzSunward"/>`; class `HzSunward.__init__(eventManager)` as HzVoyages.py 1620-)

| event | handler | facts |
|---|---|---|
| `unitBuildImprovement` (pUnit, iBuild, bFinished) | first line: `if iBuild != _B_FIELD and iBuild != _B_QUARRY: return` (two integer compares per build step of every unit). Finished field: `p = pUnit.plot()`, owner `pUnit.getOwner()`; if `p` holds `FILMS_NEW` and is not in `f`: `f[idx] = [owner, turn]`, first-field marker, stage check, `_setLook(p, stage look)`, beam of the owner now. Finished quarry: `q[idx] = [owner, turn]` | the event is posted at the end of EVERY `CvUnit::build` call (SRC CvUnit.cpp 11259; CvDllPythonEvents.cpp 729-733); BUG's `addEventHandler` adds it although `CvEventManager.py` 97 leaves it commented out (HzWorldwright.py 8-10, 1773, in the game since round 12); a consumed unit is only marked for a delayed death, so owner and plot are readable (CvUnit.cpp 11246-11250, 1468-1597) |
| `unitBuilt` (pCity, pUnit) | a Collector Cohort of a human: `m -= MASS_PER_FIELD`; `_feed` | `CvEventManager.py` 89 |
| `OnLoad`, `GameStart` | `resetCaches()`, `_hook()` (section 9) | as HzVoyages.py 1606-1618 |
| `ModNetMessage` | the dial in a network game (section 11) | live users: `Afforess\ANewDawnSettings.py` 105-125 |

No handler for city events: the capital's change is seen in the pulse (`cap`), a city founded on a berth or a quarry
is seen by the audit.

**`_feed(iPlayer)`** (human only): the marker `BUILDING_HZ_SW_FEED_LEDGER` is in the capital exactly while
`m >= MASS_PER_FIELD` and an open berth exists (`n` minus fields > 0) and the team knows Swarm Orchestration.
`pCity.setNumRealBuilding(i, 0 or 1)` only on a change. Its `FreeBuilding` does the rest in C++
(SRC CvPlayer.cpp 13650-13672; CvCity.cpp 14781-14810; new cities 355-376). An AI never holds it, so an AI never
trains a Cohort it could not use.

## 6. The beam and its markers

```
fields  = own entries of f
P       = min(255, fields * STAGE_MULT[st] // 100)
share k = P * d[k] // 8 for the four uses; what rounding leaves over goes to the first use with d > 0
R = research points (0-255);  I = industry points // 4 (0-63);  M = mirror points // 8 (0-31);  S = sail points
```

`_beam` compares `[R, I, M]` with `mk` and swaps only the differing bits in the capital: `BEAM_R_B1..B128` (8),
`BEAM_I_B1..B32` (6), `BEAM_M_B1..B16` (5). When the capital's city id differs from `cap`: the 19 beam markers, the
feed marker, First Field, stage markers and Keystone are cleared in the old city if the player still owns it and set
in the new one (all are `bNeverCapture`, so a captured capital drops them and the next pulse re-seats them). No scan
over all cities, ever. A player without a city: nothing is set, `mk` stays, the next pulse tries again.
Marker effects are ordinary building effects: a modifier recalculation rebuilds them from the buildings (decision
2.5); nothing is re-applied by Python.

## 7. Stories and the Book

- `hzSunwardStory(argsList)` -> `HzSunward.storyCanDo`: `{trigger Type: rule key}` from the data table; a rule reads
  the record only (own fields, own quarries by stage, `chg`, `off`, others' fields, round 12's stage state through
  `HzWorldwright`'s record if present). Unknown trigger or any error: False. Model: HzVoyages.py 1473-.
- `HzHistory.registerFacts(fn)` (HzHistory.py 2424-2434): first own field, own fields 10 / 25 / 50, each stage with
  its turn, the Keystone. Registered behind `hasattr(HzHistory, "registerFacts")`, replacing an older copy of the
  function after a Python reload (the round-15 review finding, HzVoyages.py 1636-).

## 8. Rivals

`_rival(iPlayer)` for a living AI major whose `tk` is set, if `AI_ENABLED`:

1. `turn - tk >= sp(AI_LAG)` and `turn - ai >= sp(AI_PERIOD)`;
2. own fields * 100 < `AI_MAX_SHARE` * n, and all AI fields * 100 < `AI_TOTAL_SHARE` * n;
3. `pPlayer.getGold() >= cost`, cost = `COHORT_COST * AI_GOLD_PERCENT // 100`, scaled by speed percent;
4. an open berth: walk `ring` from a cursor; the plot holds `BERTH`, `_free(p)`, and its owner is this player or
   nobody (first pass: own plots only);
5. `changeGold(-cost)`, `f[idx] = [iPlayer, turn]`, `_setLook`, stage check, `ai = turn`, one message to the humans
   who have met the AI ("... has unfurled a collector field at the Sun").

AI dial `AI_SPLIT` (5, 3, 0, 0), set when the part is created. An AI accrues no mass, holds no feed marker, never
gets the Keystone. With no AI at the technology the function is never reached (the C++ gate of section 3).

## 9. The three hooks (in memory, every session, each behind its own try / except; `_hook()` is safe to call again)

**a. Round 15, laser sails.** No hook is installed: `_sails(iPlayer)` reads round 15's record through
`HzVoyages._load()` (370-378) and stores it with `HzVoyages._store` (382-383) - the same object SdToolKit holds, so
round 15 sees the change at its next read (it keeps no copy in memory; it computes every arrival from `L`, `T`, `D`
each turn, PYTHON_SPEC_R15 2). For each own entry in flight (`st == 0`, `turn < L + T`, no `"o"`):
`e["sc"] = e.get("sc", 0) + min(SAIL_CAP, S * SAIL_PCT)`; while `sc >= 100`, `T > 2`, `L + T > turn + 1` and
`sw < SAIL_MAX_OFF percent of (T + sw)`: `T -= 1`, `sw += 1`, `sc -= 100`, `off += 1`. Extra keys in an entry are
allowed (`_validEntry` tests only `L`, `T`, `D`, `st`: HzVoyages.py 386-392; ENGINE_SWARM E7.2). `HzVoyages` absent
or its record not a dict: nothing happens.

**b. Round 12, mirrors and shades.** `HzWorldwrightData.STAGES` is a tuple of dicts (HzWorldwrightData.py 108-169);
for the dicts with `"id"` in `("M1", "M2", "V1", "V2")`, append to the list `s["bonus"]`, for v in (1, 2, 4, 8, 16),
the row `(v * MIRROR_PCT, [("building", "BUILDING_HZ_SW_BEAM_M_B%d" % v)])` unless a row with that Type is already
there. The atom `("building", T)` is true when some living team owns the building (HzWorldwright.py 1118-1140);
`_mult` sums the rows and caps at `D.SOL["cap"]` (1160-1169), so also `SOL["cap"] = max(SOL["cap"], SOL_CAP 400)`.
Round 12 reads the multiplier every 10th turn (`SOL_BONUS_REFRESH`, 88 and 1459): the mirror beam acts with up to ten
turns' delay. The stage dictionary round 12 builds keeps a reference to the same list (1086), so no cache of round 12
is touched. The Sol process is the world's: any player's mirror beam speeds Mars and Venus for all.

**c. Round 8: the Keystone, the Epilogue, the destiny report.**
- Keystone rule (world step, stage 5, `key == -1`): among living HUMAN players, the largest field count; tie: the
  smaller `ff`. If count * 100 >= `KEYSTONE_FLOOR` 25 * n, or no berth is open: `setNumRealBuilding(KEYSTONE, 1)` in
  the capital, `key = player`, a message to all. At activation: every team in `old` (it held the Coordinator before
  round 16 ran) gets the Keystone in its leader's capital at once - nothing earned is taken.
  The victory itself is the engine's: every building's threshold for the victory must be met
  (SRC CvGame.cpp 7499-7510), so Coordinator AND Keystone.
- Epilogue: `HzCrescendo.swarmEpilogue` is a module function that the wrapper `hzSwarmEpilogue` looks up at call time
  (CvRandomEventInterface.py 7178-7179; HzCrescendo.py 1190-1219). `_hook` keeps the original and binds
  `_epilogue(argsList)`: if round 16 is active in this game and the player's team does not own the Keystone, False;
  in every other case, and on any error, the original's answer. The pattern is round 15's `_hook` for the Landfall
  rule (HzVoyages.py 1237-1256): never hook twice, never keep our own function as "the original".
- Destiny report: `HzCrescendoData.EXTRA_DESTINIES` (401-405) is rebound, only if it still equals the one-station
  tuple round 8 ships, to `(("SWARM", "VICTORY_DYSON_SWARM", ((1, "BUILDING_HZ_SW_FIRST_FIELD", "marker"),
  (2, "BUILDING_HZ_SW_KEYSTONE", "marker"), (3, "BUILDING_DYSON_SWARM_COORDINATOR", "finale"))),)`;
  `destinyReportTeam` reads it on every call (HzCrescendo.py 662-688).

## 10. The audit, save tolerance, removal

Audit (every 10th turn; also once after load):

| finding | action |
|---|---|
| a field of `f` whose plot shows no field feature | `_setLook` to the stage look (refused beside a city: the field still counts) |
| a field feature on a ring plot without an entry | entered for the plot's owner, else -1 (covers a lost event and WorldBuilder) |
| a ring plot with no feature, no improvement, `_free`, and `seed == 1` | a berth (a cleared Mirror Swarm, a razed city) |
| a quarry of `q` whose plot shows no cut feature | dropped (a city was founded on it, the terrain changed) |
| a cut feature without an entry | entered for the plot's owner; no owner: left alone |
| `n` | berths + fields counted on `ring`; if `n` falls, the stage stays (never lowered) |

Tolerance: no record -> made at the first pulse; a record that is not a dict or lacks `v` -> set aside under `"bad"`
and a new one made (round 15's rule); a missing Type -> dormant; rounds 8, 12, 15 or the History screen absent ->
that hook or tab is skipped, the rest works; a save from before round 16 -> activation at the first pulse of a
player who knows one of the two technologies.

Removal of round 16: the record stays unread; features and buildings of the module are dropped by the loader
(decision 1); the three hooks were in memory only; `EXTRA_DESTINIES` and the bonus lists are the files' own again;
round 15's entries keep their shortened `T` and two unread keys; the Dyson Swarm victory is round 8's again
(Coordinator alone) - a team that was waiting for the Keystone wins at the next victory test. No file of an older
round differs after removal.

## 11. The Swarm tab (`HzSunwardScreen.py`)

`HzHistory.registerTab(4, "HzSwarmTab", "Swarm", draw, handle)` behind `hasattr` (HzHistory.py 2424-2434), in
`HzSunward.__init__`. `draw(scr)` reads the record and draws (section G of the plan); every widget through
`scr.add(name)`. The chart: draw control and lines as `HzVoyagesScreen`'s sky chart; one dot per ring plot at its
offset from `c`, scaled to the panel. Widget names have letters only (the exe cuts a name at its first digit):
`HzSwDialResUp / ResDown / IndUp / IndDown / SailUp / SailDown / MirUp / MirDown`.
`handle(scr, name)`: map the name to (use, +1 or -1); single player: `HzSunward.setDial(iPlayer, use, step)` (changes
`d`, `chg += 1`, `_beam` at once, stores), then `scr.drawPage()`; network game
(`GC.getGame().isNetworkMultiPlayer()`): `CyMessageControl().sendModNetMessage(SW_NET_ID, iPlayer, use, step, 0)` and
the `ModNetMessage` handler calls `setDial` on every machine. `SW_NET_ID`: the author greps the ids in use first.
`setDial`: "+" takes one eighth from the use with the most eighths among the others; "-" gives it to research (from
research: to industry). Cost while the tab is closed: none.

## 12. Turn cost and its measurement

`STATS = {"pulse": [calls, seconds, worst], "world": [...], "story": [...], "event": [...]}` as HzVoyages.py 68 and
124-130; `HzSunward.report()` returns the lines the bench prints (ledger sizes, stage, queue length, STATS, hook state).

| part | work | expected |
|---|---|---|
| a player's pulse | record read, one pass over `f` (<= 120) and `q` (<= 60), integer arithmetic, 0-3 marker swaps on a change | under 1 ms |
| world step, ordinary turn | stage compare, empty queue | under 0.2 ms |
| world step while looks change | 40 `setFeatureType` | to be measured; round 12 runs the same budget every turn of a Sol stage |
| finding the Sun | 6,000 plot reads for 7 turns, once per game | about 10 ms each |
| `unitBuildImprovement` for other builds | two integer compares | not measurable |

Decision 2.6 (20 ms a turn for all players): the bench reports mean and worst per part over 50 turns with 1 human + 6
AIs past Swarm Orchestration, once idle and once through a stage change. If a veil turn exceeds the budget,
`FEATURES_PER_TURN` is lowered (the veil then closes over more turns); no other part can.

## 13. Tests under python24 (before any game run; harness as round 15's, fake `CyMap` / `CyPlot` / `CyPlayer`)

1. Finding: a 40 x 40 fake map with a 109-plot Sun -> `sun`, `c`, `ring` sizes; a second, detached Sun is ignored; a
   map with no Sun -> dormant.
2. Seeding skips improved plots, featured plots, city plots and the eight plots around a city.
3. `_setLook` is the only caller of `setFeatureType` (source grep) and refuses a plot beside a city.
4. Bearings: the eight neighbours of the centre give varieties 0-7 once each.
5. Field event: ledger entry, marker, look; a second event on the same plot changes nothing; a non-finished call
   and another build id cost nothing.
6. Stages at 104 and at 72 places: thresholds 1 / 16 / 42 / 73 / 94 and 1 / 11 / 29 / 51 / 65; never lowered when
   `n` falls.
7. Look queue: never more than 40 changes a turn; complete after three turns; resumes after a reload mid-way.
8. Mass: income by quarry age at speed 100 and 600, the cap, the charge at `unitBuilt`, the overdraw of one, the
   feed marker on / off at the threshold and when no berth is open.
9. Beam: every P from 0 to 255 and every dial of sum 8 -> shares sum to P; markers decode to `[R, I, M]`; only
   differing bits are swapped; capital change moves all markers.
10. Sails: credit, the 40% limit, `T >= 2`, never an arrival in the past; `HzVoyages` absent.
11. Mirrors: rows appended once however often `_hook` runs; cap raised, never lowered; `HzWorldwrightData` absent.
12. Keystone: leader with 25%; nobody at 25% with berths open -> waits; no berth open -> leader gets it; never an
    AI; a team in `old` gets it at activation. Epilogue wrapper: False without the Keystone, the original's answer
    with it, the original's answer on an error; double hook impossible.
13. Rivals: lag, period, gold, both caps, own plots first; `AI_ENABLED` 0; no AI part -> no call.
14. Record: missing, damaged, slot reused by another civilization, pickled and read back unchanged.
