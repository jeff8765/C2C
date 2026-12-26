# Round 13 "Deep Time" - standing decisions (coordinator)

The only place where the coordinator answers questions. Newest decision last. Read before you ask.

## 1. Theme and name (2026-12-05)

The player asked for "another expansion! Be creative!" and nothing else. Theme (a living map: Ice Age start, thaw,
climate epochs, Anthropocene), the name "Deep Time", the three acts and all numbers are the coordinator's choices.
Design: `content\ROUND13_GUIDE.md`.

## 2. State at the start (2026-12-05, checked by the coordinator)

Game closed; engine in use `rebuilt15b` (sha1 6e189f3f0a7f); no test stage; `integrate.py check` exit 0
(`files: 6648 {'same': 6648}`). The player has played since round 12: newest save 2026-12-04 15:11, "July 1,
BC-4580" (round 12 read the frontier at column 24 from a save of BC-8727). The cut-off column of round 13 is set
when Stage 1 has re-read the frontier.

## 3. Stage 1 (2026-12-05)

Three read-only research agents (opus), one paper each in `content\r13\research\`:
`r13-eng` -> ENGINE_MAP_CLIMATE.md, `r13-map` -> MAP_ICEAGE.md, `r13-census` -> CENSUS_R13.md +
SAVE_FRONTIER_R13.md. Nobody starts the game in Stage 1.

## 4. Scope fences (2026-12-05)

- No new technologies and no tech tree change in this round.
- No engine change unless a Stage 2 probe proves that Python on `rebuilt15b` cannot do it; the researcher lists
  what an engine patch would buy, the coordinator decides.
- Earth only. The other Sol bodies keep round 12's terraforming and are not touched by the climate.
- City plots never change. Nothing owned is destroyed without a warning several turns ahead.
- No hidden empire-wide yield modifiers: the climate acts through plots the player can see.

## 5. Cut-off (2026-12-05, from SAVE_FRONTIER_R13)

The player's game: turn 1887, technologies up to column 32, complete through 29. **Cut-off = column 34** (the last
Ancient column). Anything buildable of round 13 that is not gated on the Ice Age world sits at column 35 or later.
The frontier is re-read before every install (`_work_census\read_save.py` + `frontier.py`); if the player then
knows column 35 or more, the installing agent stops and reports.

## 6. Act I rule set (from MAP_ICEAGE)

- Parameter set **G2L** (cold lines shifted 13.5 nominal degrees with lobed margins, steppe belt 8, peaks iced
  from 35) and shelf rule **S3 bold**; per-plot band stepping (ice -> permafrost -> tundra -> taiga -> baseline).
- Hook **H2**: the end of `afterGeneration` in `C2C_Sol.py`. The Holocene map incl. bonuses and natural wonders is
  the baseline. Bonuses under new ICE stay where they are (nothing is hidden on land); sea bonuses and sea
  features on shelf plots are stored and come back with the sea. Natural-wonder plots and their neighbours never
  change. The Holocene generation itself is NOT changed (the v3 proofs stay valid; f = 0 must reproduce v3).
- **The Ice Age is a map option of C2C_Sol** ("World age": Ice Age (default) / Holocene), because it must be
  chosen before the map exists. Act I exists only on C2C_Sol in this round; there is NO generic pass for other
  map scripts (MAP_ICEAGE section E is not built). Acts II and III work on any map with a measurable cold zone.
- Three separate dials instead of one f: **cold** (1 = glacial maximum ... 0 = baseline; may go back up), **sea**
  (share of shelf land still dry; never goes back up), **green** (0 / 1: the humid subtropics of the late thaw).
  Pluvial lakes follow the cold dial as in the paper.
- Science correction adopted: the Sahara was DRY at the glacial maximum; the green subtropics belong to the late
  thaw (states T3-T5) and their drying is Act II's first epoch (L1).
- No capital on shelf land: `goodStartPlot` refuses shelf plots and plots with more than 3 shelf neighbours.

## 7. Exposed shelf = one new terrain (from CENSUS A4, ENGINE G)

`TERRAIN_HZ_SHELF` "Shelf Plain": land, 2 food 1 hammer 0 commerce, movement 1, cities may be founded (a city plot
never drowns - the city ends on an island). Its NAME is the warning (the hover shows only the name); its pedia
text says the sea returns. Because no core improvement lists the new terrain, little can be built on it: that is
intended - land to walk, hunt and work from a neighbouring city, not land to invest in. Art: its own art define
re-using existing textures. A picture probe decides: if it does not draw cleanly the fallback is ordinary
terrains by latitude plus the forecast overlay (decision 9). No other new terrain; land ice = `TERRAIN_ICE`.
Sea ice = the core `FEATURE_ICE` on polar water rows (the Sol script places none today): glacial states and cold
epochs add rows of it, warm ones remove them.

## 8. Worked land holds (replaces "Gentle rules" of guide version 0)

In Acts II and III a plot changes only if it has NO improvement and is not a city plot: people tend their land,
the wild shifts. That is the counter-play, and it means the climate never removes an improvement. Act I: the
thaw only ever improves land; the cold relapse (T2) and every drowning skip nothing except city plots - but
shelf land cannot carry improvements anyway (routes are lost; the forecast says so).
The one question (asked once, pattern of round 11's Surveyors): **Living** (everything), **Gentle** (forecasts,
stories and epoch-gated builds, but no map change after the thaw), **Still** (round 13 does nothing after the
thaw; the core global-warming event stays as it always was). An Ice Age map always thaws, whatever the answer.

## 9. Forecast, pace, overlay

- Whose progress: a state is keyed to a tech-tree column; it is scheduled the first time ANY living major team
  acquires a technology of that column or later (hook `techAcquired`; no per-turn scan). At activation in a
  running game every state whose key is not above the leading team's highest column is marked past, silently.
- Forecast: a message to every human when a state is scheduled, `FORECAST` turns ahead (8 at Normal, scaled by
  game speed, at most 24); a second message when it begins.
- A state does not jump: it plays out over `SPAN` turns (12 at Normal, scaled, at most 40), a fixed number of
  plots per turn in a deterministic order (nearest the new margin first). Drownings that would cut a land bridge
  or open a strait are collected and done on the pulse's last turn with ONE area recalculation.
- Forecast overlay: from the World page (and a hot key) the plots the scheduled or running state will change are
  coloured on the map (`CyEngine.addColoredPlotAlt`): blue = drowns, white = freezes, green = thaws / greens,
  sand = dries. No signs on the map.

## 10. Keys (tunable in the data module; first values)

Act I (only on an Ice Age map): T0 start (cold 1.0, sea 1.0); T1 The First Warmth col 6 (0.70, 0.75); T2 The
Cold Returns col 9 (0.85, 0.75); T3 Dawn of the Holocene col 12 (0.40, 0.40, green on); T4 The Great Drowning
col 15 (0.20, 0.0, green on); T5 The Climatic Optimum col 18 (0.0, 0.0, green on).
Act II: L1 The Drying col 24 (green off; on a map that never was green: dry +1); L2 The Great Drought col 29 (dry
+1); winter Thera col 31; L3 Bronze Age Crisis col 33 (dry +1, short); L4 The Roman Optimum col 38 (cold -1, dry
0); L5 The Dust Veil col 45 (cold +1); L6 The Medieval Warmth col 50 (cold -1, dry +1); winter Samalas col 57;
L7 The Little Ice Age col 58 (cold +1; deep phase col 66: +2); winter Tambora col 76; L8 The Modern Warming col
80 (cold 0, dry 0). Offsets are plot rows against the baseline, on unimproved non-city plots. A winter is cold
+1 for `WINTER` turns (6 at Normal, scaled) and then back. A drying plot beside a river gets flood plains where
the feature is valid (people gather on the rivers).
The player's running game (leading column 32) therefore meets Thera only if column 31 is not complete (it is
not: skipped anyway, key below the leading column), then L3 at column 33, L4 at 38.

## 11. Gates

- "Ice Age world" = marker building `BUILDING_HZ_MARK_ICE_AGE` in every city of a game whose record says the map
  was generated glacial (granted at city founding / acquisition; never in a game without that record - this is
  how Act I content is inert in the running game). Epoch markers `BUILDING_HZ_MARK_EPOCH_<id>` in every city
  while the epoch lasts (and afterwards where the item says "because it happened": a second marker
  `..._SEEN_<id>`). Stories: `PythonCanDo` on the module's cached state; never `bPickPlot` / terrain triggers.
- The core global-warming event: its trigger gets a Python guard that refuses it while the game's answer is
  Living or Gentle (Act III takes its place); under Still it is untouched.

## 12. Act III is built from what exists

No new sea-defence or mitigation content unless a gap shows: core Levee / Seawalls / Dutch Dike / Advanced
Floodwall, the pack's Storm Surge Barrier, Thames Barrier, Delta Works, MOSE, Montreal Protocol, Paris
Agreement, direct air capture, the L1 sunshade, Pleistocene Park and rewilding all exist. Act III connects them:
an emission index (sum of city air pollution, read on a slow beat) drives warming states W1-W4 with forecasts;
mitigation items lower the index; a city with a sea-defence building protects its work area from the sea. Act
III is specified after Acts I and II run in the game.

## 13. Act 0 - repairs found on the way

- The pack's own megafauna spawn rules (Irish Elk, Woolly Rhinoceros, Diprotodon; round 8 batch WA) are written
  in real degrees and never fire on the Sol map (Earth's pole is at engine latitude about 14): rescale them
  through WA's generator. Needed for the Ice Age to have its beasts.
- "Why are the AIs at one city each after 1,887 turns?" - `r13-rivals` -> `research\RIVALS_ONE_CITY.md`. A cheap
  remedy goes into this round; an expensive one is reported to the player.

## 14. Batches and owners

| code | content | owner |
|---|---|---|
| DT | `HzDeepTime.py` (run time), `HzDeepTimeData.py`, XML: shelf terrain + art define, markers, the question and pulse triggers, texts; World page in the History screen | `r13-eng` (resumed as the core engineer) |
| DM | `mapfix\v4\C2C_Sol.py` (map option, glacial pass) and `HzDeepTimeRules.py` (pure rules shared by map script and run time; Python 2.4, no imports beyond the standard library) + emulator proofs | `r13-map` (resumed) |
| FD | Act I stories and Ice Age wonders | author `r13-fd` |
| YA | Act II stories and epoch builds | author `r13-ya` |
| NC | Act III (later) | - |
| DX | guide pages | tools |
| tools | registry `tools\hz_r13.py`, integrate / assemble / validate / test stage for round 13, map v4 install and revert, WA regeneration | `r13-census` (resumed as `tools`) |
| bench | the only agent that starts the game | `r13-bench` |

Interfaces between DT and DM are written by their owners into `content\r13\INTERFACE_DT_DM.md` (DM writes the
rules API first; DT reads it). Questions between agents go through that file, not through messages.

## 15. Stories and the DT module (2026-12-05)

Story batches (FD, YA) follow round 12's KE exactly (trigger + events, pure XML, one shared `PythonCanDo`
wrapper). Each author delivers `staging\<B>\stories_<B>.tsv` with the columns `trigger`, `state` (T0-T5, L1-L8,
W_THERA, W_SAMALAS, W_TAMBORA), `phase` (`during` = while the state lasts, `after` = any time once it has
happened), `rank` (story order inside the state). The DT generator reads these tables into `HzDeepTimeData.py`;
the `PythonCanDo` name for every round-13 story is `canDoHzDeepTimeStory` (DT provides the wrapper; it reads the
trigger's Type from the argument, as KE's does). Buildables name their gate by marker Type (decision 11):
`BUILDING_HZ_MARK_ICE_AGE`, `BUILDING_HZ_MARK_DROWNED_LAND`, `BUILDING_HZ_MARK_EPOCH_<state>`,
`BUILDING_HZ_MARK_SEEN_<state>` - DT creates every marker an author's table names (column `gate` in the batch's
building table; authors list them in `staging\<B>\_work\markers_for_DT.tsv`).

## 16. Content plan (2026-12-05)

| batch | stories | buildables |
|---|---|---|
| FD (Act I) | 24: four per state T0-T5 | 8 World Wonders + 2 National Wonders of the Ice Age world, each gated on `BUILDING_HZ_MARK_ICE_AGE` (one National Wonder on `..._DROWNED_LAND`: the legend of the drowned land, told through real flood traditions). Prehistoric / early Ancient technologies are allowed HERE ONLY (rule 14 exemption). |
| YA (Act II) | 30: three per epoch L1-L8, two per winter | 12: about 8 World Wonders, 2 National Wonders, 2 ordinary buildings that can only be built while an epoch lasts; all at column 35 or later; at least 9 of the 12 gated on L4-L8 or the Samalas / Tambora winters, so that the running game meets them |

Story rewards are small and local, in KE's range; no story destroys anything. Costs follow the house style of
the wonder rebalance (`tools\wonder_rebalance.py`: core era median for World Wonders).

## 17. Shelf Plain details (2026-12-05, after DT STEP 1)

- Fresh-water shelf plots (river mouths, lake edges) can carry the farm / cottage line: accepted. Building there
  is a knowing gamble - the terrain's name warns, and the forecast message of every drowning names how many of
  the player's own improvements and routes stand on plots about to drown. Decision 8's sentence "shelf land
  cannot carry improvements" is corrected to "mostly cannot".
- Animals: the pack's own cold-steppe spawn rules (Woolly Rhinoceros, Irish Elk; batch WA, which the tools agent
  regenerates for decision 13) list `TERRAIN_HZ_SHELF` as well. Core spawn rules are not merged.
- No feature on the shelf (a bare plain): no FeatureInfo merge.

## 18. Rivals (2026-12-05, from RIVALS_ONE_CITY)

The one-city AIs are mostly C2C's own design plus the player's difficulty: no settler unit before Tribalism
(column 13; the player needed 840 turns), and the game handicap (the player's Chieftain) penalises every AI.
The pack is not guilty. Changing when the Tribe can be trained (remedy 1) or what Chieftain means for the AIs
(remedy 2) changes the base game's design and difficulty: the PLAYER decides those (asked in the coordinator's
report; nothing is changed until they answer). What IS a fault: AIs that have Tribalism and free land but never
train a Tribe, and a Tribe waiting 280 turns for an escort. The bench runs the paper's test A to find the cause;
a targeted fix (Python remedy 3, or a small engine patch) is decided after that.

## 19. `HzDeepTimeRules.py` installs with DT (2026-12-05, after DM was built)

The run-time module needs the rules in every game, also where the map script is not v4 (the running game, other
map scripts). So in the registry the file belongs to batch **DT** (installed and removed with it); `r13-map`
stays its author and its source stays where it is (`staging\DM\Python\Contrib\HzDeepTimeRules.py`) - the tools
agent makes DT's file list take it from there (or copies it at assembly; its choice, written into
`R13_TOOLS.md`). Batch DM is then the map script alone, and DM needs DT (`NEEDS['DM'] = ('DT',)`): without DT
the script falls back to Holocene anyway. DT's per-turn plot budget must allow for stages of up to about 1,900
plot changes at Giant (sea ice and coast terrain count): the budget is "stage size / SPAN", not a fixed number.

## 20. Dials of Act II, exactly (2026-12-05; replaces the dry values in decision 10)

Absolute dials per state (cold rows / dry steps against the baseline): L1 0 / 0 (green off), L2 0 / +1, L3 0 / +2
for a short time and then back to L2's 0 / +1, L4 -1 / 0, L5 +1 / 0, L6 -1 / +1, L7 +1 / 0 (deep phase +2 / 0),
L8 0 / 0. A winter adds one cold row to the running epoch for WINTER turns; the sum may reach +3 (Tambora in the
deep Little Ice Age) if the rules module confirms rows 3, otherwise it is capped at +2.
The sentence "on a map that never was green: dry +1" is dropped: on such a map L1 changes nothing on the map
(its stories still play).
Mid-game activation: the map as it is, is the baseline, and the dials of the state that is current at activation
count as zero - every later state's dials are taken MINUS that state's dials, never below zero for dry. (The
player's game, activated in L2's time: L3 = dry +1 for a short time, then 0; L4 = cold -1, dry 0.)

## 21. No city is ever cut off by the sea (2026-12-05, the PLAYER's concern - binding)

The player: "I'm a little worried about changing sea levels, especially in the early game. In game cities can't
be moved once placed ... you could potentially end up with your capitol surrounded by water with no real
mechanism to prevent it." Three guarantees, told to the player; they replace the "island city" sentences of
decisions 7 and 8 and of MAP_ICEAGE trap 8:

1. **Capitals are chosen as if the sea were already high** (DM): a start plot must pass `goodStartPlot` and the
   script's other start rules with every shelf plot counted as WATER (i.e. on the Holocene land), and the
   Holocene land area it stands on must be at least as large as a v3 start could have had (measure the smallest
   start area in the v3 proofs and use it as the floor; never below 40 land plots). The old rule (not on shelf,
   at most 3 shelf neighbours) stays as well.
2. **No city can be founded on Shelf Plain** (DT XML): `TERRAIN_HZ_SHELF` gets `bFound` 0 (and no coast /
   fresh-water found flags). Check in the engine source that this also stops the AI and the start normaliser.
3. **A city holds its doorstep** (DT run time): the eight plots around ANY city (any owner, barbarians too)
   never drown and never turn to water in any act - Act I shelf drownings, pluvial lakes, Act III sea rise. The
   hold is tested when the plot's turn comes (a city founded yesterday holds; a razed city no longer does - its
   doorstep rejoins the list at the next pulse). When Act I ends (T5 complete) every Shelf Plain plot still dry
   becomes `TERRAIN_PLAINS` and that is its new baseline; the forecast text says that settled shore is kept.
   The forecast message of a drowning counts, per human player, the plots of their cities' work areas that will
   go, so nobody learns it from the map.
What a city can still lose: Shelf Plain plots in its outer rings, which become workable coast.

## 22. Epoch builds and the end of an epoch (2026-12-05, from review_YA section 3)

The engine drops a build from the queue when its marker goes and freezes the hammers. So: every World Wonder and
National Wonder of YA is gated on `BUILDING_HZ_MARK_SEEN_<state>` (granted when the state BEGINS, never
withdrawn): it can be built from its epoch on, because it happened. Only the two ordinary buildings (Northern
Vineyard, Frost Fair) keep `..._EPOCH_<state>` - "only while it lasts" - and their help lines say that unfinished
work stops when the epoch ends (review fix Y6 stays). DT gets no queue rule. The two National Wonders keep their
numbers (review section 4).

## 23. The pace of a state is a time budget (2026-12-05, from bench Stage A2; replaces SPAN in decision 9)

Measured on the player's save (164 x 164): a land terrain change costs nothing in the DLL but about 115 ms of
redraw per plot; a drowning about 0.3 s per plot; a feature change about 1 ms; one `recalculateAreas` 2.5-3 s.
The whole thaw is therefore about ten minutes of redraw over a whole game - acceptable, but it must never come
as a hang. So a state plays out by COST, not by a fixed span: each turn the module spends at most `TURN_BUDGET`
cost units (terrain change with redraw = 1, drowning = 3, feature-only change = 0.02; first value 14 units,
about 1.6 s on this PC), in the rules' order, until the state's list is done. The area cuts still wait for the
state's last turn (one recalculation). All changes keep `bGfx` True (the picture must never lie). A state that
is not finished when the next one is scheduled simply continues into it (the new target list is diffed from the
map as it is). `SPAN` stays only as the MINIMUM number of turns of a state (so that small states do not snap).
The forecast message gives no turn count for the length of a state.

## 24. Rivals: a small engine patch, `rebuilt16` (2026-12-05, from bench Stage A1 / test A)

Proven in the game: no AI city ever reaches the settler block (0 "settler needed" lines; production goes to
hunters, workers, buildings first), sites exist for 10 of 17 AIs, money is not the cause, and Carthage's Tribe
idles without a logged reason. This is an AI fault, not a balance question, so it is repaired without waiting
for the player's answer on decision 18's two options: `r13-rivals` writes `content\r13\engine\apply_patches16rivals.py`
(on a copy of the `c2cbuild15` tree, round 12's method in `content\r12\engine\ENGINE_BUILD_R15.md`): (a) while an
AI has fewer than 4 cities, knows a settler-kind unit, has a city site and no settler alive or in production,
the settler block is evaluated before the hunter / worker / building branches (with the escort it needs); (b)
a settler-kind unit that has waited more than about 10 turns (scaled by game speed) founds without an escort
when its site is inside or next to its own borders, or walks with whatever defender the city can spare; (c) the
cause of Carthage's idle Tribe, if it is found, is fixed at its root. No save-format change. The build is
`rebuilt16-rc1` under `content\r13\engine\dll\`; nothing is swapped into the game except by the bench on a test
run. Test: the save copy, 150 turns of full autoplay, rebuilt15b against the rc: cities founded per AI, settler
units built, turn time; and 50 turns of a new game for sanity. The human player's cities are never touched by
the patch (AI seats only).

## 25. Answers to the bench's Stage A / B questions (2026-12-05)

- `TERRAIN_HZ_SHELF`: `bFound` 0 is right (decision 21); the interface file's older line is stale.
- Shelf plots as the map script makes them are always FLAT land made from water and carry NO bonus (sea bonuses
  and sea features are stored and return with the sea). The bench's hand test retiled existing land, which is
  why it saw hills and bonuses; C1 checks the real thing: no hill, peak or bonus on any Shelf Plain plot.
- The turn-305 exit gets its own investigation (bench item A5).
- Pictures: NO foreground session until a decision here says the player has agreed (asked twice, no answer yet).
  The texture verdict on the shelf terrain, the hover text, the World page and the overlay stay OWED until then;
  background pictures that come out white are not evidence. The round can be installed without them only if
  the coordinator says so here.

## 26. Volcanic winters stay partial (2026-12-05)

Under the time budget a winter cannot finish its one-row frost inside its few turns: its end overtakes it, so
the player sees the frost bite part of the margin and then ease. Accepted as it is - a winter is a brief shock,
not an epoch, and the cheaper for it. No larger budget, no longer `WINTER`.

## 27. Shelf Plain yields 1 / 0 / 1 (2026-12-05, from bench Stage C1; replaces the yields in decision 7)

Found in the game: `CvGame::normalizeRemoveBadTerrain` (CvGame.cpp 1622-1677) replaces poor terrain around every
capital with ANY land terrain of food > 0 and food + production > 1, walking all terrain infos - so the engine
itself laid Shelf Plain (2 / 1 / 0, the last index) beside capitals, on Holocene maps too, and would on every
other map script once DT is installed. Fix without an engine change: **Shelf Plain yields 1 food, 0 production,
1 commerce**, which the loop can never pick (and `normalizeAddGoodTerrain` neither: food below a citizen's
consumption). Side effects, both wanted: shelf plots inside a capital's work radius are themselves "poor
terrain", so the normaliser turns them into good permanent land (DT leaves a plot alone when it no longer holds
the value the map script wrote); and the shelf is poor land - nothing of value drowns. Safety net in DT: at
activation and at every load, a `TERRAIN_HZ_SHELF` plot with no stored baseline becomes `TERRAIN_PLAINS`.

## 28. Act III is deferred to its own round (2026-12-05; closes decision 12 for this round)

Round 13 ships Acts 0, I and II. Reasons: Acts I and II plus the rivals engine patch are a full round; the
player's running game is in the Ancient era and a new Snail game reaches the Industrial era thousands of turns
from now, so nothing of Act III could be seen or tested by play soon; usage is short. What this round already
does for the late game and KEEPS: L8 "The Modern Warming" (column 80) with its stories and builds; under Living /
Gentle the core's UNANNOUNCED global-warming event stays switched off (it drowns coast without warning - against
decision 21's spirit), under Still it runs as the core wrote it. The guide says so in one sentence. The Act III
design in decision 12 (emission index, W1-W4, mitigation, sea defences) stands as the starting point of a later
round; batch code NC stays reserved.

## 29. A deeper ice sheet: G2L `shift10` 135 -> 180 (2026-12-05, from the real game's map)

`content\r13\pictures\game_T0_T5_sheet.png` (rendered from the bench's saves) shows the game's Earth as one large
continent (3,956 Holocene land plots, not the emulator's ~2,930) on which the northern ice is only a coastal
strip. Measured on that map by `r13-map`: `shift10` 180 gives ice 22.8 % / cold 33.2 % of land (135: 17.6 / 28.3;
220: 27.0 / 37.7). 180 is taken: a sheet that reads, without making more than a third of the land poor for the
whole Prehistoric era while the AIs are still weak (bench C4 measures exactly that and may move the number
again). Known limits kept as they are: rivers still show on the ice (the rules never touch rivers); a bay sealed
by shelf reads as a lake until the sea returns.

## 30. Decision 21, fourth guarantee: a city keeps its land road (2026-12-05, from the code review, note 1)

The review showed the gap between decision 21's title and its three rules: a city founded (by anyone, capital or
not, also a capital walked away from its start plot) on a small Holocene island that the shelf joins to the
mainland would end on a 9-plot island. Closed with a fourth rule that makes the title true:
**at the end of the thaw every city stands on a land area at least as large as `CITY_AREA_FLOOR` = 40 plots, or
on the land area it was founded on if that never was larger.** Mechanism: when a city is founded on Earth during
Act I, and again at each state's begin, DT reads the city's FINAL land area from the rules' target map (with the
plots already held counted as land); if it is below the floor and the city's live land area is larger, the
shortest path of shelf plots from the city's final land to the nearest final land area of at least the floor is
HELD exactly like a doorstep (never drowns; Shelf Plain on it becomes `TERRAIN_PLAINS` at the end of Act I): a
causeway. The forecast overlay shows held plots in their own colour, and the begin message says "a land road to
<city> is kept" once per city. A city on an island that never had a shelf bridge is what it always was. The
forecast sentence about the doorstep gains "... and no city loses its land road to the mainland".
The review's other findings (`content\r13\review\review_DT.md`): M1, M2, S1-S6 and notes 2, 3, 5, 7, 8, 10, 11
are all to be fixed before the install; notes 4 and 6 are measured by the bench.

## 31. Units never hold land; only cities do (2026-12-05, from the review's second look)

A unit standing on a plot that is due to change is never a reason to keep the plot (one scout could hold a land
bridge for ever). Ladder for a unit on a drowning plot: (1) the nearest plot it may legally enter with no enemy
on it, searched over the WHOLE map by distance, not 6 rings; (2) its owner's nearest city; (3) only a unit of
an NPC seat (animals, barbarians) with neither is removed. The owner is told where a unit was moved when it
went further than 6 plots. At the end of Act I a plot is kept as Plains ONLY when it is held at that moment for
a decision 21 / 30 reason (doorstep, land road); everything else drowns, and the number of plots kept without
such a reason is logged (it must be 0).

## 32. Rivals patch, final shape (2026-12-05, after bench Stage R and the code review; adds to decision 24)

The gate is: AI seat, 1-3 cities, era Classical or earlier (the era limit is the engineer's and is kept). Lending
(R3) may never weaken a city: only where the city is not in danger and its STAYING garrison still passes the city
AI's own defence tests, loans in progress subtracted. New R4: a settler waiting for an escort that cannot be lent
makes its city build one defender next. R1 only for a reachable site. The build that may be installed as
`rebuilt16` is the first release candidate with no open must-fix in `review\review_ENGINE16.md` AND a clean bench
re-test (Stage R2): no AI city lost for lack of lent defenders, AI expansion clearly above rebuilt15b's.

## 33. Ice depth stays at `shift10` 180 (2026-12-05, after bench C4)

Bench C4 (Giant, Snail, 18 civs, Chieftain, 300 turns, glacial turns 0-176 then T1): the AIs in the Ice Age world
were AHEAD of the Holocene baseline A5 at every 50-turn mark (techs min/med/max 17/20/24 against 14/17/21 at turn
300), turns were faster (3.0 s against 7.2 s), and every capital placed by the map script's rule lived. The one
death (Netherlands, turn 59) was a civ the test scenario added on a free plot, not a start of the map script. So
the ice does not starve the AI: `shift10` stays 180, no adaptive target. Known limit, for the guide: the ice share
differs by seed (20.8 - 42.2 % of land in four measured worlds); the warm-ring capital rule is what protects a
start on an icy seed. `Regenerate Map` gives another seed.

## 34. Last fixes before the install (2026-12-05, from bench Stage C part 2)

a. Units on the MAIN drowning path: the engine's `reshape` sends a player's unit next to its owner's city (33 and
   44 plots in r13_M2d) and nobody is told. DT must move every unit off a land plot with its own ladder
   (decision 31) BEFORE it calls `reshape` on that plot, on every path, so the engine's jump never has a unit to
   move; the "moved further than 6 plots" message then covers every path.
b. Story pacer: a story the engine would refuse (population 2-8 needed and so on) is not a candidate. The pacer
   reads the trigger's own requirements for the player (or asks the engine where it can) and takes the next
   candidate instead of losing the turn; bounded work per turn.
c. Guide pages: Civ4 cuts a Description at ':' - the two concept titles use a dash.
d. DT's cost on a turn with nothing to do (the save copy showed +0.3 to +0.7 s inside ~1 s noise): measured
   offline per handler; anything above a few ms on an idle turn is removed.

## 35. Names cut at a colon: fixed in round 13 and in rounds 1-12 (2026-12-05)

The engine shows a `<Description>` only up to its first ':' (CvInfos.cpp 116-125; event option buttons and vote
names go the same way). Round 13: DT's 17 texts, FD's one and DX's titles are reworded with a dash; generators
and `validate_r13.py` (rule R13-COLON) now fail on it. Rounds 1-12 as installed have 116 such names (105 event
option buttons that lose their effect text, 7 votes, 4 concept pages; list `tools\r13proof\colon_r1_12.txt`).
They are repaired with the round-13 install: text only, " - " in place of ": ", in the staged batch text the
module is assembled from, by one tool with a manifest and an undo; no key, type or number changes, so saves are
not affected. The bench reads three of the old names in the game before and after (Stage C8d).

## 36. `rebuilt16` = `rebuilt16-rc3` (2026-12-05, after bench Stage R2)

Decision 32's two conditions are met: no open must-fix in `review\review_ENGINE16.md`, and Stage R2 is clean (27
new AI cities in 150 turns against 6; no AI city lost; 213 watched loans, lending city never empty; identical to
rebuilt15b outside the gate; cross-loads both ways; human seat untouched by R3 / R4). rc3 (sha1 dfdc436ff5e3) is
installed as `rebuilt16`, as its own step after the content install. Open for a later engine build, not blocking:
a settler that waits INSIDE its own city never gets its escort (the R4 unit takes a city-defence job; Maya, Nubia),
escort churn (the same unit lent to the same settler up to 8 times), and why Netherlands / Tibet / Mongolia never
expand. R1 was not shown for a human seat in the game (the gate is one shared test with R3 / R4, which were).

## 37. Act I stories fire in one-pop cities (2026-12-05, after bench C8b)

C8b: the fixed pacer no longer loses turns on refused stories, but in state T2 every story needs a city of 2 or
more, and at Snail speed cities stay at 1 population for hundreds of turns (C4: 17 cities, 17 population at turn
300) - so a whole state passes without a story. Rule: every FD story of the Act I states T0-T5 has minimum
population 1 (no minimum), unless its text is about a large town, in which case it moves to a later state or
keeps at most 2. YA and the epoch stories keep their numbers. Changed at the source (`gen_fd.py`), DT's
`STORY_REQ` table regenerated from it. Accepted on the offline proofs: the mechanism was shown in the game with
the T0 stories (68 of 68 story turns fired).

## 38. Patch 13.1 from the picture run (2026-12-06, bench Stage P; pictures `content\r13\pictures\game\INDEX.md`)

To fix in DT (r13-eng), text and logic only, no new types, no save change:
a. The land-road message ("A land road to <city> is kept") is marked sent but was not on screen after a real
   founding: find why (sent during the founding / naming popup, wrong player, or dropped) and send it so the
   owner sees it - at the next start of that player's turn if need be.
b. Forecast overlay: cyan means "held as it is for a city" for every held change (the picture shows held FREEZE
   changes around a city on ice, and the text says "kept dry"): word it truthfully, or give kept-dry plots and
   other held plots two colours if that is cheap. The freeze colour (white) is invisible on ice and at far zoom:
   pick a colour that reads on white ground and on the minimap view.
c. The climate question: all three answers must be visible without scrolling (shorter question text; the long
   explanation moves to the guide page / the answers' hover).
d. Ohalo II (and every other Ice Age wonder) shows "Requires Ice Age world" in red in the splash and the
   Civilopedia although the world is one: the red line must not appear where the requirement is met, or the
   requirement is shown as plain wording instead of a missing building.
e. World tab: in a game that got Deep Time after it began, past epochs are listed without a date (or "before this
   save"), not all at the load date; game dates are labelled so they do not read as real dates next to "years ago".
f. Civilopedia: Shelf Plain page (yield icons, text cut after two lines); Woolly Rhinoceros / Irish Elk pages say
   "Cannot enter Ice" and "Enters all cities peacefully" - fix what is ours to fix (unit flags that are wrong for
   an animal), leave what is the core's animal template.
Art (r13-art), only what is cheap and safe: sea ice against ice sheet (they look alike; dead-straight sea-ice
edges), the new coast's missing light band. No new models. Anything that needs more than texture / art-define
work is written down as a known limit instead.
Installed as a small patch in a window agreed with the round-14 session, then 6 check pictures.
**38, addition (art report):** the three look problems are not in art we own (core `TERRAIN_ICE`, core
`FEATURE_ICE` models, core coast water) - known limits as art. Two rule changes in DM instead (r13-map,
`HzDeepTimeRules.py`): g. no sea ice on a water plot that touches land ice or any land (an open lead shows the
coastline); h. the sea-ice edge is ragged: the latitude threshold varies per plot by a noise that is a pure
function of the plot's coordinates (never a random draw - the rules are recomputed at every load and must give the
same target). Both for every state that has sea ice; the dark coast water stays a known limit.
