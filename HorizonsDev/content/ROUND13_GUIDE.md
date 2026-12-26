# Round 13 "Deep Time" - the round's reference, VERSION 2 (2026-12-06, written by the tools agent for the coordinator)

Version 0 (the intent, written before any research) is kept as `content\ROUND13_GUIDE.v0.md`; version 1 (the round as
staged, 2026-12-05 evening) as `content\ROUND13_GUIDE.md.v1_before_install`. Version 2 describes the round AS
INSTALLED: decisions 1-37 of `content\r13\DECISIONS_R13.md` (a later decision overrides an earlier one),
`content\r13\BENCH_R13.md` (what the bench saw, through Stage C8 and Stage R2), `content\r13\INSTALL_R13.md` (the
install and its Log), `content\r13\engine\ENGINE_BUILD_R16.md` and `tools\R13_TOOLS.md`. Where this guide and a
decision differ, the decision rules. What no test has shown yet is marked **OWED**; the bench's smoke on the installed
game (Stage D) was running when this version was written. What a person should look at: `content\r13\SMOKE_R13.md`.

Status (2026-12-06): Acts 0, I and II **INSTALLED 2026-12-06 01:09-01:28** (INSTALL_R13.md Log: I1 146 files, V1
6,769 files byte for byte, map script v4 live, N2 "the game: 0 old, 120 new"), engine **`rebuilt16` installed 01:24**
(DLL sha1 `dfdc436ff5e3`, = rebuilt16-rc3, decision 36). Act III deferred to its own round (decision 28). Fingerprint
after the install: `tools\fingerprint_after_install_r13.json` (9,366 files; against before: 121 added, 30 changed).
The bench's smoke on the installed game (Stage D) is running; "ROUND 13 CLOSED" waits for it.
What went in after version 1: the bench's Stage C part 2 (C0, C2+, C3+, C4-C7, M2), Stage R2 (rc3) and Stage C8;
decisions 32-37 - the rivals patch's final shape (32) and its build (36), the ice depth kept (33), the last fixes
from Stage C part 2 (34: units on every drowning path, the story pacer, dash titles, idle cost), names cut at a colon
repaired in rounds 1-12 too (35, 120 names), Act I stories in one-pop cities (37). Proofs before the install:
`test_dt.py` 0 of 504 (Python 3.11) / 1 of 501 (2.4.1: the idle timing check only, PC noise), `validate_r13.py` ERRORS
0 / WARNINGS 34, `prove_r13.py` ALL PASS 40. The catalogue page was rebuilt from the installed game (2026-12-06).

## The request and the shape

The player, 2026-12-05: "You've done a lot of great work on the mod, let's do another expansion! Be creative!" The
coordinator chose the theme (decision 1): **the world itself becomes a character with a history.** Caveman2Cosmos
begins in the Pleistocene, so a new game can begin in an Ice Age and thaw into the Holocene; afterwards the climate
keeps moving through the real epochs of history. The map changes only through plots the player can see, every change
is forecast, city plots never change, and no city is ever cut off by the sea (decision 21, the PLAYER's concern).

Scope fences (decision 4): no new technologies and no tech-tree change; Earth only (the other Sol bodies keep round
12's terraforming); no hidden empire-wide modifiers. One engine change came after all - the rivals patch, which is not
part of the climate (decision 24). Cut-off (decision 5): the player's game knew columns up to 32; nothing buildable of
round 13 sits at column 34 or earlier unless it is gated on the Ice Age world.

| act | what | status |
|---|---|---|
| 0 | repairs found on the way: WA's megafauna on the core latitude scale; AIs that stop at one city; 120 names of rounds 1-12 cut at a colon (decision 35) | INSTALLED 2026-12-06: WA's 16 spawn rules, the 120 names; engine `rebuilt16` (rc3; Stage R2: 27 new AI cities against 6) |
| I | The Thaw - Ice Age start on the Sol map, six states T0-T5 | INSTALLED 2026-12-06: DT DM FD (+ DX) |
| II | The Long Seasons - epochs L1-L8 and three volcanic winters, in every game | INSTALLED 2026-12-06: YA (+ DT, DX) |
| III | The Anthropocene | DEFERRED to a later round (decision 28); batch code NC reserved |

## Act 0 - repairs

- **Megafauna latitudes (decisions 13, 17).** Round 8's batch WA wrote its 16 spawn rules in real degrees; on the Sol
  map Earth's pole is at engine latitude 14, so most never fired. All 16 are rescaled by 14 / 90 through WA's generator
  (`staging\WA\_work\gen_wa.py`): e.g. Woolly Rhinoceros 6..12, Irish Elk 6..10, Diprotodon -6..-2 (full list in
  `tools\R13_TOOLS.md` F1). The Woolly Rhinoceros and the Irish Elk also spawn on Shelf Plain - through a DT-owned
  merge file `zDepend_Horizons_DT_CIV4SpawnInfos.xml` (both rules restated whole), so WA never names a terrain that
  exists only with DT.
- **Rivals (decisions 18, 24).** The bench proved that no AI city ever reached the settler block and that Carthage's
  Tribe waited for an escort request nobody could answer. Engine `rebuilt16-rc1` = rebuilt15b + three AI items, gated
  to AI seats with 1-3 cities in eras up to 2 (never a human seat, also not on autoplay): R1 early settler first, R2 a
  settler that waited more than max(10, 10 x speed percent / 100) turns founds or walks with what it has, R3 the escort
  request asks for a city defender when the seat has no escort-type unit (the root cause). No save-format change: saves
  move freely between rebuilt15b and rebuilt16. DLL sha1 `f77dcc507c44...`, `content\r13\engine\dll\rebuilt16-rc1\`.
  Test (bench Stage R, BENCH_R13.md "Stage R verdict"): on the player's save, 150 turns, rc1 against rebuilt15b: 24 new
  AI cities (rebuilt15b: 6), 14 of 17 AIs grew (4); Carthage's stuck Tribe founds at once (T1904; rebuilt15b T1932);
  turns not slower (mean 9.74 s against 13.44 s; new game 1.19 against 1.19 s); no error; saves load both ways. Verdict:
  safe to install as rebuilt16, with notes: the human half of the gate was not exercised by a seat with fewer than 4
  cities; one Maya settler with no reachable site waits for ever (R2 log line every turn, harmless); Inca lost its
  capital to barbarians under rc1 (whether an R3 escort took its defender away is UNVERIFIED); R1 logs "found no
  settler-kind unit" 25 times (harmless).
- **The installed engine: `rebuilt16` = rc3 (decisions 32, 36).** rc3 keeps R1-R3 with decision 32's limits (R1 only
  for a reachable site; R3 lends only where the city is not in danger and its STAYING garrison still passes the city
  AI's own defence tests) and adds **R4: a settler waiting for an escort no city can lend makes its city train one
  defender next** (ENGINE_BUILD_R16.md section 10; installed from `engine\dll\rebuilt16\` = `content\r13\engine\dll\rebuilt16-rc3\`, DLL sha1 `dfdc436ff5e3`,
  10,457,088 bytes). Bench Stage R2 (BENCH_R13.md 731-809), the player's save, 150 turns: **27 new AI cities (rc1 24,
  rebuilt15b 6), 13 of 17 AIs grew**; no city changed hands, no AI lost a city (Qosqo kept 7-18 defenders and stood);
  213 loans watched, the lending city's garrison never 0; a new small game identical to rebuilt15b's on 60 of 60
  turns; saves cross-load both ways with no recalculation question; turns 11.0 s mean (the identical game re-run gave
  17.1 s: PC load, not the build). Human seat: 0 "(Horizons r16" lines for a human seat with 1 city and a Tribe in 12
  turns while every AI seat logged R3 / R4. Open, not blocking (decision 36): **four AIs that still do not expand -
  Netherlands, Tibet and Mongolia never found a second city, and Maya's settler waits inside its own city and never
  gets its escort (Nubia's the same; the R4 unit takes a city-defence job)**; escort churn (the same unit lent to the
  same settler up to 8 times); R1 never seen for a human seat in the game. **OWED** to a later engine build.
  Decision 18's two balance options (when the Tribe can be trained; what Chieftain means for AIs) wait for the player.
- **Names cut at a colon (decision 35).** The engine shows a `<Description>` only up to its first ':' (CvInfos.cpp
  116-125). Round 13's own names use a dash; 120 names of rounds 1-12 (105 event option buttons that lost their
  effect text, 7 votes, 4 concept pages and others - `tools\colon_fix_table.tsv`) now read " - " in place of ": ",
  text only (no key, type or number changed; saves unaffected). Tool `tools\colon_fix.py` (plan / apply / undo /
  status); the assembly stops on any new colon (`validate_r13.py --colon-all`). Bench C8d / D1: every repaired name
  read in full from the game.

## Act I - The Thaw (new games on the Sol map)

**The map option (decision 6).** `C2C_Sol.py` revision 4 (`mapfix\v4`, batch DM) has a second custom option, "World
age": **Ice Age (the world thaws as history advances)** (default) or **Holocene (today's Earth)**. The Holocene map
the script generates is the baseline; the glacial pass (parameter set G2L, shelf rule S3 bold) runs at the end of
`afterGeneration` and stores every changed plot's baseline in its script data for DT. A game set up before revision 4
reports Holocene. The option can be set only on the custom-game setup screen (no ini key; the engine does not expose
it to Python). Other map scripts start in today's world; Act II works on any map.

**The depth of the ice (decision 29).** On the game's own Earth (one large continent, 3,956 Holocene land plots) the
first sheet was only a coastal strip in the north. The cold lines now move `shift10` = 180 (was 135) towards the
equator at the glacial maximum (`HzDeepTimeRules.py` line 17): ice on 22.8 percent and the cold zone on 33.2 percent
of the land, measured by the map agent on that map (135 gave 17.6 / 28.3); the map agent re-proved v4 with 180
(`mapfix\v4\CHANGES.md`): the Holocene option identical to v3, no bad capital, 0 fallbacks; on the player's setup (very
low sea) the emulator's 8 Giant seeds give ice 28.2-43.1 percent and cold 40.4-57.6 percent of the land at T0 - usually
more than the third decision 29 aims at, while the game's own map gives 22.8 / 33.2. Decision 33 (after bench C4: Giant,
Snail, 18 civs, 300 turns): the depth STAYS at 180 - the AIs of the Ice Age world were ahead of the Holocene baseline at
every 50-turn mark (techs 17 / 20 / 24 against 14 / 17 / 21 at turn 300), turns were faster (3.0 s against 7.2 s) and
every capital placed by the map script lived. The game's own maps at 180 (bench C0, the player's setup, three seeds
and one Regenerate): **ice 20.8 / 26.0 / 28.1 / 42.2 percent of Earth land, cold land 33.6-52.7 percent** (median
ice 27 percent); the ice share differs by seed (see Known limits).

**Shelf Plain (decisions 7, 17, 21, 25, 27).** `TERRAIN_HZ_SHELF`, the only new terrain: the dry continental shelf.
Land, **1 food, 0 production, 1 commerce** (decision 27, replacing 2 / 1 / 0), movement 1, `bFound` 0 - no city can
be founded on it (verified for the human and the AI, bench C2a). Its name is the warning; the pedia tells the real
story (Beringia, Doggerland, Sunda, Sahul, the Colinda's antler point). Always flat, no bonus, no feature. Only
fresh-water shelf plots (river mouths, lake edges) take the farm / cottage line; they are lost when the plot drowns,
and the forecast counts them. Its button and the markers' button are painted (`hz_terrain_shelf`, `hz_mark_ice_age`).

**Four guarantees: no city is ever cut off by the sea (decisions 21 and 30, binding).**
1. Starts are chosen as if the sea had already risen: `goodStartPlot` counts every shelf plot as WATER, and the
   Holocene land area of the start must have at least `MIN_START_AREA` = 40 plots (v3's smallest start area on the
   proof maps was 8). The old rule (not on shelf, at most 3 shelf neighbours) stays. Warm-ring rule (map script v4,
   after decision 29): on an Ice Age map a start also needs `MIN_WARM_RING` = 12 of the 24 plots of rings 1-2 to be
   warm land on the T0 map (not water, peak, ice, permafrost, tundra, jagged, Shelf Plain or dry shelf); else 8
   (`MIN_WARM_RING_LOW`), else the best available, each step counted as a fallback. Proof on the player's setup: the
   worst capital 2-7 -> 12-13 warm plots, 0 fallbacks; Holocene starts unchanged. Whether the real found value picks
   well inside the warm set: bench C0 (three worlds, 18 majors each): no start plot below 12 warm plots (worst 13, 0
   fallbacks), none on shelf, ice or permafrost, no Shelf Plain without a water neighbour beside a start. An AI that
   founds its capital a plot or two away from its start can end below 12 (India 10, Netherlands 11 in world 3) - the
   rule covers the start plot, not where the AI walks.
2. No city on Shelf Plain (`bFound` 0; `CvPlayer::canFound`, the AI's found values and every start search refuse it).
3. A city holds its doorstep: the eight plots around ANY city (any owner) never drown and never turn to water; a razed
   city releases them. When T5 is complete every Shelf Plain still dry becomes `TERRAIN_PLAINS` for good. A city can
   still lose Shelf Plain in its outer rings, which become workable coast.
4. A city keeps its land road (decision 30, from the review): at the end of the thaw every city stands on a land area of
   at least `CITY_AREA_FLOOR` = 40 plots, or on the land area it was founded on if that never was larger. When a city
   is founded during Act I, and at each state's begin, DT reads the city's final land area from the rules' target map;
   if it is too small, the shortest path of shelf plots to the nearest large final land area is HELD like a doorstep (a
   causeway; Shelf Plain on it becomes Plains at the end of Act I). The overlay shows held plots in their own colour,
   the begin message says "a land road to <city> is kept". BUILT (notes_DT.md; tests X1-X5 on five islands of the test
   map). **OWED: the land road has never been seen in a real game** - bench C2+ found no map of the player's settings
   with the case (very low sea: the widest dry shelf is 2 plots from final land, and a city that close reaches the
   land through its own doorstep), so the held path, its overlay colour and the message "a land road to <city> is
   kept" are shown only by the offline tests. In the game the bench saw the right answer for that map: no road held,
   the forecasts' sentence "... and no city loses its land road to the mainland", the test city on a land area of
   3,981 plots at the end of Act I (smoke test D16).

**Units never hold land (decision 31).** A unit on a plot that is due to drown never keeps it: it goes to the nearest
plot it may legally enter with no enemy on it, searched over the whole map; else to its owner's nearest city; only an
NPC unit (animal, barbarian) with neither is removed. The owner is told when a unit went further than 6 plots. At the
end of Act I a plot stays Plains only when it is held for a doorstep or a land road; the log counts plots kept without
such a reason (it must be 0; bench C2+: 0). Decision 34 a: the ladder runs on EVERY drowning path - also before the
engine's `reshape` on the main path, whose own jump had sent a player's unit 33 and 44 plots to its city (bench
r13_M2d). Bench C8a, after the fix: a gatherer on the main path went 5 plots to open land (not its city, no message);
two clubmen boxed in went 7 plots and the player was told once per group; a clubman on a one-plot island went 2 plots;
no hostile pair made in any run. **OWED (offline only):** the far-move message's total over a turn (a unit moved twice,
4 + 4 plots, told once - `_movedFrom`, S-D34-1) and the ladder's last step (no legal plot on the whole map -> the
owner's city; an NPC unit with neither removed) - no test copy can close every plot of the map.

**The states (decision 10; values of `staging\DT\Python\Contrib\HzDeepTimeData.py`).** Cold: 1 = glacial maximum,
0 = baseline, may go back up. Sea: share of the shelf still dry, never goes back up. Green: the humid subtropics.

| state | name | key column | cold | sea | green | real model |
|---|---|---|---|---|---|---|
| T0 | The Glacial Maximum | start | 1.00 | 1.00 | - | Last Glacial Maximum, 26,000-19,000 years ago |
| T1 | The First Warmth | 6 | 0.70 | 0.75 | - | Bolling-Allerod, Meltwater Pulse 1A |
| T2 | The Cold Returns | 9 | 0.85 | 0.75 | - | Younger Dryas |
| T3 | Dawn of the Holocene | 12 | 0.40 | 0.40 | on | 11,700 years ago; Bering bridge cut |
| T4 | The Great Drowning | 15 | 0.20 | 0.00 | on | 8.2-kiloyear event, Lake Agassiz, Doggerland |
| T5 | The Climatic Optimum | 18 | 0.00 | 0.00 | on | Holocene thermal maximum, African Humid Period |

An Ice Age map always thaws, whatever the answer to the question.

**Schedule, pace, forecast (decisions 9, 23).** A state is scheduled the first time any living major team acquires a
technology of its column or later (hook `techAcquired`, no per-turn scan); it begins `FORECAST` = 8 turns later at
Normal (scaled by game speed, at most 24). It plays out by COST, not by a fixed span: each turn at most `TURN_BUDGET`
= 14 units (terrain change with redraw 1, drowning 3, feature-only change 0.02; about 1.6 s on the player's PC), at
least `SPAN` = 12 turns at Normal (scaled, at most 40). Drownings that would cut a land bridge or open a strait wait for
the state's last turn and ONE area recalculation. A state still running when the next begins is overtaken (the new
target is diffed from the map as it is). Messages: the forecast (with, before a drowning, the count of plots within
reach of the player's cities and of their improvements and routes) and the begin. The forecast overlay (Alt+Ctrl+F,
also on the World page): blue = drowns / lake fills, magenta = freezes / sea ice forms (white until patch 13.1), green = thaws, greens, emerges,
sea ice melts, lake falls dry, yellow = dries. Drowned shelf plots without a stored sea bonus get a fishing bonus by
plot hash (250 per mille).

**The question (decision 8).** Asked once to a human seat, from `ASK_AFTER` = 2 turns after activation: **Living**
(everything), **Gentle** (forecasts, stories and epoch builds, but no map change after the thaw), **Still** (nothing
after the thaw; the core global-warming event as the core wrote it). Until answered, and with no human seat: Living.

**Markers and gates (decisions 11, 15, 22).** Hidden marker buildings granted by DT in every city: `..._ICE_AGE` (a game
that began glacial; never otherwise - this keeps Act I content inert in the running game), `..._DROWNED_LAND` (a player
who lost at least 6 owned shelf plots), `..._EPOCH_<state>` (while it lasts), `..._SEEN_<state>` (once it began or was
marked past). 13 marker Types are staged (those the authors' tables name).

**FD - Act I content (decision 16).** 8 World Wonders + 2 National Wonders of the Ice Age world, all gated on
`BUILDING_HZ_MARK_ICE_AGE` (Prehistoric / early Ancient technologies allowed here only): Ohalo II, Xianren Cave,
Chauvet Cave, Mammoth-Bone Huts of Mezhyrich, Sungir Burials, Shigir Idol, Cave of Swimmers, Star Carr (World);
Yana Rhinoceros Horn Site, Cantre'r Gwaelod (National; Cantre'r Gwaelod also needs DROWNED_LAND). 24 stories, four
per state T0-T5 (50 event choices), story lane game turn mod 8 = 5 (`STORY_SHIFT`). **Every Act I story comes to any
city, even one of a single citizen** (decision 37, `iMinPopulation` 1 on all 24: at Snail speed cities stay at 1 for
hundreds of turns - bench C4: 17 cities, 17 population at turn 300); no T2-T5 story speaks of a large town.

**The story pacer (decision 34 b).** A story the engine would refuse (population, an obsolete technology, no city to
pick) is never a candidate: the pacer reads each trigger's requirements (`HzDeepTimeData.STORY_REQ`, generated from
the FD / YA trigger XML) and the lane turn goes to the next eligible story. Bench C8b2 (an Ice Age world, cities of
1): 68 lane turns with a story due, 68 picked, 68 fired; C8b3 (T2 with the old minimum of 2): the pacer picked none
and lost none (before the fix the engine refused every pick).

## Act II - The Long Seasons (every game, from where it stands)

**The epochs (decisions 10, 20).** Rows = cold offset in plot rows against the baseline (+ colder: ice, tundra and
tree line toward the equator); dry = desert steps. Mid-game activation: the map as it is is the baseline, the
current epoch's dials count as zero, later ones are taken minus them (dry never below zero).

| state | name | column | rows / dry | real model |
|---|---|---|---|---|
| L1 | The Drying | 24 | 0 / 0, green off (nothing on a map that never was green) | end of the African Humid Period |
| L2 | The Great Drought | 29 | 0 / +1 | 4.2-kiloyear event, about 2200 BC |
| W | The Winter of Thera | 31 | +1 row for `WINTER` turns | Thera, about 1600 BC |
| L3 | The Bronze Age Crisis | 33 | 0 / +2 for `SHORT` = 24 turns (scaled, max 72), then L2's 0 / +1 | the drought decades around 1200 BC |
| L4 | The Roman Optimum | 38 | -1 / 0 | Roman Warm Period |
| L5 | The Dust Veil | 45 | +1 / 0 | AD 536 and the Late Antique Little Ice Age |
| L6 | The Medieval Warmth | 50 | -1 / +1 | Medieval Climate Anomaly |
| W | The Winter of Samalas | 57 | +1 row for `WINTER` turns | Samalas, 1257 |
| L7 | The Little Ice Age | 58 | +1 / 0; deep phase L7D at column 66: +2 / 0 | 1300-1850; Maunder Minimum |
| W | The Year Without a Summer | 76 | +1 row for `WINTER` turns | Tambora 1815 / 1816 |
| L8 | The Modern Warming | 80 | 0 / 0 | since about 1850 |

`WINTER` = 6 turns at Normal (scaled, at most 18). A winter stays partial (decision 26): under the cost budget its end
overtakes its frost; the player sees the frost bite part of the margin and ease. A drying plot beside a river gets
flood plains where the feature is valid. The player's running game (leading column 32 at the census) meets L3 at
column 33 first; Thera is marked past silently.

**Worked land holds (decision 8).** In Acts II and III a plot changes only if it has NO improvement and is not a city
plot: the climate never removes an improvement. That is the player's counter-play.

**YA - Act II content (decisions 16, 22).** 12 buildables at column 35 or later: 8 World Wonders and 2 National Wonders
gated on `BUILDING_HZ_MARK_SEEN_<state>` ("because it happened": buildable from the epoch on, never withdrawn) - Nilometer
of Roda (L2), Temple of Ramesses III (L3), Via Claudia Augusta (L4), Brattahlid and L'Anse aux Meadows (L6), The Hunters
in the Snow and the Ice Palace of Saint Petersburg (L7), Summit Station (Samalas), Hohenheim Academy (Tambora, National),
Glacier Survey (L8, National); and 2 ordinary buildings only while the epoch lasts (`..._EPOCH_`): Northern Vineyard (L4
or L6) and Frost Fair (L7) - unfinished work stops when the epoch ends. 30 stories, three per epoch and two per winter
(65 event choices). Under Still no new epoch begins, so nothing of the epochs ahead is offered. The epoch stories keep
a town size (decision 37): the smallest city a story may come to is 3 in L1, L2, Thera and L3, 4 in L4 and L5, 5 in
L6, Samalas and L7, 6 in Tambora and 8 in L8 (`HzDeepTimeData.STORY_REQ`). The player's game (column 32, 26 cities,
population 274 at the census) meets them all.

**The core global-warming event (decisions 11, 28).** DT restates `EVENTTRIGGER_GLOBALWARMING` with a Python guard: it
cannot fire under Living or Gentle (or before the answer), and runs as the core wrote it under Still.

**The World page.** DT patches round 12's History screen (`HzHistory.py`) with a World tab: the climate now and its real
model, the forecast, the running change ("N of M plots"), the answer, a cold curve, what the climate has done, the
player's drowned plots, and the past states with their years.

## Act III - deferred (decision 28)

Round 13 ships Acts 0, I and II. Kept for the late game: L8 with its stories and builds, and the guard on the core
global-warming event. Decision 12's design (emission index, warming states W1-W4, mitigation, sea defences from
existing content) is the starting point of a later round. The guide pages say "The late game's own warming is not part
of this version."

## Batches (installed 2026-12-06; the installed module files are byte-identical to the staged ones - V1 check --deep)

| code | act | content | counts |
|---|---|---|---|
| DT | all | run time `HzDeepTime.py` (92,480 bytes) + `HzDeepTimeData.py` (generated by `_work\gen_dt.py`) + `HzDeepTimeRules.py` (authored in `staging\DM`, decision 19); Shelf Plain + art define; markers; the question; global-warming guard; two shelf spawn rules; texts; three core patches by `tools\apply_core_patch_dt.py` (init.xml events line, CvRandomEventInterface wrappers, World tab in HzHistory.py) | 1 terrain, 13 markers + 13 art defines, 2 triggers, 3 events, 2 spawn rules, 91 texts, 3 pictures |
| DM | I | `mapfix\v4\C2C_Sol.py` alone (57,642 bytes, sha1 `fef746fb37a0`; v3 = `f0e068244afe`, 45,848 bytes); needs DT | 1 map script |
| FD | I | Ice Age wonders and stories | 10 buildings, 24 triggers, 50 events, 138 texts, 34 picture ids (44 pictures) |
| DX | I + II | guide pages and hints (`tools\gen_dx.py`, every number read from DT / FD / YA / the map script) | 2 Concepts pages, 8 hints, 12 texts |
| YA | II | epoch builds and stories | 12 buildings, 30 triggers, 65 events, 173 texts, 42 picture ids (52 pictures) |
| WA | 0 (round 8) | the regenerated spawn file only | 16 spawn rules rescaled |
| CF | 0 (rounds 1-12) | decision 35: the staged text files of earlier rounds, " - " for ": " (`tools\colon_fix.py`) | 120 names in 21 text files |
| NC | III | reserved | - |

Pictures: 99 masters promoted to `art\prod` (DT 3, FD 44, YA 52); painter's notes of weaker pictures in
`art\out\r13_fd\WEAK.md` (9 items) and `art\out\r13_ya\WEAK.md` (8 items) - **OWED** (see Known limits).

## What the bench measured (BENCH_R13.md; Giant 164 x 164, Snail, 18 civs unless said)

- **Cost per plot** (Stage A2, the player's save): a terrain change costs 0.02-0.05 ms in the DLL and 112-117 ms with
  the redraw (the exe's `RebuildPlot`); a feature change about 1 ms; a drowning 0.2-0.35 s mean (max 2.65 s), with or
  without graphics; one `recalculateAreas` 2.5-3.0 s, maintenance identical before and after (round 12's E2 holds);
  0 of 115 units lost on drowned or cut plots. These numbers set decision 23's cost units.
- **An Ice Age map** (Stage C1, the game's own generation, with the sheet of before decision 29 - every land / ice
  number of this item changes with `shift10` 180; the game's own numbers at 180 are bench C0's, in decision 29's
  paragraph: ice 20.8-42.2 percent, 179-260 Shelf Plain, 584-1,192 sea-ice plots): land 3,956 -> 4,275 plots at T0, ice 17.2 percent of land,
  cold zone 27.7 percent, 336 dry shelf plots (166 Shelf Plain), 17 pluvial lake plots, 1,165 sea-ice plots; 2,962
  plots stored by DT, nothing left in plot script data; save / reload identical. Capitals: none on shelf, ice or
  permafrost; Kongo's AI moved its first city one plot (3 shelf neighbours - the AI's first move can undo part of
  guarantee 1). Memory peak 2,948 MB at turn 3, 3,100 MB in the long run (largest free block at least 938 MB).
- **The whole thaw** (Stage C3, every key column given at once): T1 1,386 plot changes, T2 558, T3 1,733, T4 1,201, T5
  302; turns 27-499 = 472 turns of thaw at Snail, 336 of them pulse turns. A pulse turn costs about +1.2 to +1.9 s
  over the quiet turns around it; the held (last) turn of T1 / T3 / T4 +5 to +10 s once per state; maintenance
  identical around every area rebuild. Guarantee 3 in the game: a test city with 3 shelf neighbours kept all eight
  (they became Plains), 0 drownings next to any city in the whole thaw, Shelf Plain on the map at the end: 0.
- **End of the thaw** (C23c): of 3,114 stored plots 3,096 at the target, 1 held, 12 changed by others, **5 unexplained**
  (2 JAGGED -> ROCKY, 1 hills where the target is flat, 2 coast-family water terrains). Something outside DT re-terrains
  plots (also 1 BARREN -> ROCKY in a Holocene run) - UNVERIFIED what.
- **The normaliser fault (C23, decision 27).** `CvGame::normalizeRemoveBadTerrain` (CvGame.cpp 1622-1677) replaced poor
  terrain around capitals with ANY land terrain of food > 0 and food + production > 1, last index wins - so it laid the
  2 / 1 / 0 Shelf Plain beside capitals, also on Holocene maps and on every map script once DT is installed. Fix
  without an engine change: Shelf Plain 1 / 0 / 1, which that loop (and `normalizeAddGoodTerrain`) can never pick;
  plus DT's safety net: a Shelf Plain plot without a stored baseline becomes Plains at activation and at every load.
  Re-check with 1 / 0 / 1: in the Ice Age worlds of bench C0 no Shelf Plain without a water neighbour beside any start
  or capital and none on a hill, peak or bonus (the normaliser's mark). **OWED: a Holocene game with round 13 installed
  was not re-run in the game** (the safety net is proved offline in `test_dt.py`; smoke test D19).
- **A5** (the silent end of the 305-turn rivals baseline run r13_A1e): re-run with saves every 25 turns, it did NOT
  recur - the same game (identical per-turn state lines on turns 0-304) ran on to turn 400 and ended by its scenario;
  no player died or was born, PythonErr.log empty, memory peak 3,067 MB. The first end stays unexplained (a
  non-deterministic engine fault or the process ended from outside - UNVERIFIED). It did not recur: C4a ran its 300
  turns and stopped at its own limit, and none of the later long runs (C2+ 486 turns, C5a 167, R2 150) ended silently.
- **The thaw again, on the fixed files** (C2+ / C3+, an Ice Age world at the player's settings, T1-T5 by column
  grants): T1 begins 27 (1,204 changes), T2 131 (579), T3 195 (1,581), T4 315 (1,299), T5 409 (431); T5 complete at
  turn 489; **Shelf Plain left 0, plots kept without a reason 0, 0 drownings next to a city**; held pulses: area rebuilds
  1.87-2.04 s; 486 turns mean 3.21 s, max 8.73. Loading a save in the middle of a pulse: the first turn +1.2 s (Giant
  game) / +1.3 s (the player's save), "rules prepared" in 0.05 / 0.25 s, the pulse goes on with the same plots in the
  same order. DT's record in a save: 178-207 KB.
- **Regenerate Map (review M1, C0 world 3):** 233 s; DT drops the old map's record and activates on the new map; the
  thaw runs on it.
- **The player's game** (C5a / C5s / C7i, a copy of the newest save, turn 1887, every seat AI): DT activates with 0
  plots changed; the question once (2 turns after the load); one column-33 technology -> "Forecast: The Bronze Age
  Crisis will begin in 24 turns.", L3 begins 24 turns later; the AI reached column 38 by itself and L4 began; **478
  plots changed in 167 turns: 0 improved plots, 0 city plots, 0 city neighbours turned water**; answered Still: 0 plots
  changed in 47 turns, no forecast, the question never again. No Ice Age content (0 of 59 cities hold the marker).
  YA's story popup fires through DT's hook; FD's too in an Ice Age game (C7h).
- **Content in the game** (C7): every round-13 Type exists (193 of 193), every text key resolves (323 of 323); Ohalo II
  buildable in 18 of 18 cities of an Ice Age game at turn 114; both guide pages open from the pedia (with a human seat
  - the pedia in a background autoplay game crashes the exe, core pages too: a bench rule, not a fault of the round).
- **Quiet-turn cost (decision 34 d).** Offline, DT's Python on an idle turn of a 59-city game: under a few ms
  (storyCanDo 1-1.5 ms for 648 calls, the first turn of a session 0.39 s once). In the game the cost **could not be
  measured**: C8c's four back-to-back runs of the same 10 turns gave 11.77 s (no round 13) -> 13.54 (all) -> 13.51 (DT
  DM DX, no story triggers) -> 16.13 (no round 13 again) - the PC's load swamps an effect of a few tenths of a second;
  the 54 story triggers cost nothing visible. **OWED** (an exact number needs a quiet PC).
- **Memory:** peaks 2,948-3,324 MB virtual (R2, the player's save with rc3), the smallest largest-free block 717 MB;
  the exe stops near 3,846 MB.

## Known limits

- **OWED - pictures / look and feel (decision 25):** no foreground picture session has been agreed; the look of Shelf
  Plain and its seams, the ice margin, sea ice, rivers across ice, the real hover text, the World page, the forecast
  overlay (and the held-plot colour), the question's painting, the FD / YA story pictures and the wonders' splashes
  have not been seen (bench C6). Smoke test: `content\r13\SMOKE_R13.md`.
- **OWED - the land road** (decision 30): never seen in a real game; offline tests only (Act I, guarantee 4).
- **OWED - offline only:** the far-move message's total over a turn and the ladder's last step (decision 31 above).
- **OWED - quiet-turn cost:** not measurable in the game on this PC (C8c); offline a few ms.
- **OWED - four AIs that still do not expand** under `rebuilt16`: Netherlands, Tibet, Mongolia (never a second city)
  and Maya (its settler waits inside its own city and never gets an escort; Nubia's settler the same); escort churn.
  For a later engine build (decision 36).
- **OWED - weak art:** the painter's notes `art\out\r13_fd\WEAK.md` (9 items, e.g. Chauvet's cave lions) and `art\out\r13_ya\WEAK.md` (8
  pictures, e.g. the summit station's aircraft) - for a repaint round.
- **OWED - a Holocene game with round 13 installed** (decision 27's fix in a Holocene map) not re-run in the game.
- 5 unexplained plots at the end of the thaw (above); harmless to play, UNVERIFIED cause.
- World age can be chosen only on the setup screen; an existing game cannot be switched.
- The ice share differs by seed (decision 33): 20.8 to 42.2 percent of the land in four measured worlds, at the same
  `shift10` 180. The warm-ring capital rule protects a start on an icy seed; `Regenerate Map` gives another seed.
- Rivers still show on the ice (the rules never touch rivers); a bay sealed off by shelf reads as a lake until the sea
  returns (decision 29).
- A volcanic winter stays partial (decision 26).
- The AI's first move may put a capital beside more shelf than guarantee 1 allows (Kongo); guarantee 3 still holds.
- An AI may found its capital a plot or two from its start and end below the warm-ring figure (bench C0: 10 and 11 of 24).
- Shelf Plain spawn: the terrain XML's comment "no spawn rule lists it" is stale (two WA rules do, via DT's merge file).
- Saves made with round 13 installed hold round-13 Types and **cannot be loaded after DT, FD or YA is removed**
  (integrate prints the note). The running game: no Ice Age content (no record of a glacial map), Act II from its
  leading column.

## Install, remove

Done 2026-12-06 (INSTALL_R13.md, every step and its output in the Log; backup of the final tree before round 13:
`backups\final_r12_before_r13_0006`; the map script v3 kept in `backups\r13_map`). From `<mod>\HorizonsDev`, game
closed:

    python tools\assemble.py --no-pack-models --dll rebuilt15b --r13-acts=I,II
    python tools\integrate.py check --dll rebuilt15b
    python tools\integrate.py install --dll rebuilt15b          (I1 01:09: 146 files)
    python tools\integrate.py check --deep --dll rebuilt15b     (V1: 6,769 same, map v4)
    python tools\integrate.py engine use rebuilt16              (E4 01:24: sha1 dfdc436ff5e3)

**Remove** (game closed, from `<mod>\HorizonsDev`; any order on one command line is sorted, DT goes last):

    python tools\integrate.py remove YA                 (Act II's content alone)
    python tools\integrate.py remove DX                 (the guide pages and hints alone)
    python tools\integrate.py remove DM                 (the map script alone: v3 back, verified byte for byte)
    python tools\integrate.py remove DT DM FD DX YA     (all of round 13; DT's core patches are reverted)
    python tools\integrate.py engine use rebuilt15b     (the engine before round 13; a separate step)

What stays after removing everything: WA's rescaled spawn file (Act 0) and decision 35's 21 text files (the 120
names with a dash). The names with the colon back, only if wanted: take the colon guard (`validate_r13.py
--colon-all`) out of `tools\assemble.py` first, then `python tools\colon_fix.py apply --undo`, assemble and install
again (INSTALL_R13.md X3). Removal was proved in a sandbox copy of the installed game (Log: "removal check, dry run").

**Saves:** a save made while round 13 is installed holds round-13 Types and **cannot be loaded after DT, FD or YA is
removed**; a game started on an Ice Age map needs DT. Saves from before the round and new games are fine. A save
written by `rebuilt16` loads in `rebuilt15b` and back (bench R2c). The first load of an older save after the install
asks the recalculation question once (bench Stage D, r13_D3b: the XML changed, as after earlier rounds).

## The catalogue

Rebuilt 2026-12-06 from the INSTALLED game (`content\r11\catalog_wip`: `sh run13.sh`, `python build_images.py
<art\prod> --keep=r11_state/images.json`, `sh page13.sh`, `python check_r13.py` -> `CHECK_R13.md` ALL PASS);
`build_r13.py` reads the installed module (it refuses `--r13-staged` once round 13 is installed; `R13_STAGED=--r13-staged
sh run13.sh` only for a game without it). The page carries decisions 33-37: the rivals engine `rebuilt16` installed
with Stage R2's numbers, the remove commands, the stories' smallest city per state, and the 120 repaired names in the
earlier rounds' entries. The coordinator publishes it. While the bench holds a test stage in the game, the game is
read from a copy without it: `python make_catroot.py <dir>` (a path outside the mod without "Horizons" in it), then
`CAT_ROOT=<dir>` before `sh run13.sh` and `python check_r13.py`.

## Places

- Decisions: `content\r13\DECISIONS_R13.md`; bench: `content\r13\BENCH_R13.md`; interface DT / DM:
  `content\r13\INTERFACE_DT_DM.md`; epochs paper: `content\r13\EPOCHS_R13.md`; research: `content\r13\research\`.
- Tools: `tools\hz_r13.py` (registry), `tools\R13_TOOLS.md`, `tools\validate_r13.py`, `tools\gen_dx.py`,
  `tools\r13_shelf_spawns.py`, `tools\apply_core_patch_dt.py`, proofs in `tools\r13proof\`.
- Engine: `content\r13\engine\` (scripts, `ENGINE_BUILD_R16.md`, `dll\rebuilt16-rc1\` .. `rc3\`); the installed variant `engine\dll\rebuilt16\` (= rc3).
- Install record: `content\r13\INSTALL_R13.md` (Log), logs `content\r13\*_*.log`, fingerprints
  `tools\fingerprint_before_install_r13.json` / `tools\fingerprint_after_install_r13.json`.
- Names: `tools\colon_fix.py`, `tools\colon_fix_table.tsv`, `tools\colon_fix_manifest.json`.
- Map: `mapfix\v4\C2C_Sol.py`, notes `mapfix\v4\CHANGES.md`.
