# Round 12 - standing decisions (read before you ask; newest at the end)

The coordinator answers questions here and nowhere else. If your question is not answered, take the choice that
the design guide (`content\ROUND12_GUIDE.md`) and common sense suggest, write down what you chose and why in your
paper, and go on.

## 1. The round (coordinator, 2026-12-01)

Name "Worldwright". Three acts - Earthworks (map works, engine `rebuilt15`), Skylines (wonder models in cities),
The Chronicle (history screen + almanac) - plus pay-back work on turn time and AI gaps. Acts are installable one
by one. No new ordinary per-city buildings unless a system needs one. State at the start: game closed, engine
`rebuilt14` (sha1 dcd90ab698c5), rounds 1-11 installed, `integrate.py check` exit 0, no test stage.

## 2. Stage 1 is research only (coordinator, 2026-12-01)

Five papers in `content\r12\research\`. Nothing is built, staged, installed or run in the game in Stage 1. A
paper ends with a section "What I would build" (a concrete, sized proposal: files, functions, line counts, risks,
the cheapest game probe that would prove the risky part) and a section "UNVERIFIED".

## 3. Rulings carried over from earlier rounds (coordinator, 2026-12-01)

- Exact replay parity with older engine builds is NOT required (the player's word, 2026-11-17): an engine change
  is accepted on review and functional tests.
- The player starts new games and also plays a running one (Giant C2C_Sol, Snail, America): both must work; the
  running game's save must still load. No catch-up machinery beyond what is cheap.
- Never `/ALTROOT`. Never edit `Assets\Python` while the game runs. Bench runs keep the game window behind the
  player's windows; pictures only in a declared picture session.

## 4. Act III is called "History", not "The Chronicle" (coordinator, 2026-12-01, after UI_MAP_CHRONICLE.md)

"Chronicle" is round 8's destiny victory; Almanac Office and Annals Office are live buildings. Act III is the
**History** screen: title "A History of <civilization>", two parts, the **Book** (the narrative) and the **Ledger**
(where the player stands in the pack's systems). Module `HzHistory`. Accepted from the paper: a main-interface
button AND the hot key Alt+Ctrl+H; no edit of `CvEventManager.py` or `CvScreensInterface.py` (one line in
`init.xml`, marked blocks in `CvMainInterface.py`); the read-only Python binding `getEventOccuredTurn` goes into
engine `rebuilt15` so that the pack's stories, races and sagas can be read back to turn 0. First probe: one bench
scenario on a copy of the save, no install (read times, the screen at 1366 / 1600 / 1920, a timed save).

## 5. Act II method (coordinator, 2026-12-01, after ENGINE_MAP_SKYLINE.md)

- Method: art define + model only (a model path, a generic lot size 2x2 / 3x3 / 4x4 and a scale above 0 in the
  wonder's building art define, through a table read by `art\build_art.py`). No change of the city layout file,
  the DLL or any building XML.
- Wonders at technologies the player already has MAY get a model: "nothing before the current save" is about
  content that changes play; a model changes none. The earliest wonders come first - they are what the running
  game shows.
- Wonder visibility priority is changed only if the crowded-city test shows a need.
- Probe first: Step Pyramid of Djoser (4x4), Stelae of Aksum (2x2), Pantheon (3x3) on a test stage, one bench run
  with pictures, including a copy of the player's save (do models appear on wonders already built?). Production
  (40-60 models, waves of about 15) only after the probe pictures are accepted.
- Act I art: a dug channel is a real river and looks like one; Green Mars is a terrain change (the live
  `TERRAIN_GREEN_MARS`), not a feature carpet; polders, dams, terraces are improvement models.

## 6. The cut-off column is 26 (coordinator, 2026-12-01, after SAVE_FRONTIER_R12.md)

The player's team knows columns 1-20 fully and 21-24 partly (newest save 2026-11-30, turn 1487: the same game as
round 11's turn-1500 save, replayed from an earlier point; both end at column 24). The census proposed 34 (what
400,000 beakers could reach). Ruling: **nothing of round 12 at column 26 or earlier**; content may start at
column 27. Reason: the hard rule is "nothing at a technology the player already has", not "nothing the player
could reach in a year of play"; a cut-off of 34 would put the first earthwork hundreds of Snail turns away and
take Irrigation (27), Terrace Farming (28) and Plumbing (30) from us, which are exactly the right homes for the
first ditch, terrace and channel. Columns 25-26 are the margin for the days the round takes. The frontier is read
again from the newest save right before each act's install (the offline reader of `research\_work_census` does it
in seconds); a carrier technology the player has reached by then is the coordinator's case to rule on.
Models of Act II are exempt (decision 5).

Also accepted from CENSUS_R12.md: batch codes KA-KN, KX (guide pages), JK-JS, VK-VW are round 12's; the
no-duplicates list is `research\earthworks_buildings.tsv` (146 live canals, dams, dikes, bridges ... - a map work
ties to the live wonder instead of copying it); the live build "Reclaim Land" only removes features, so the
round's water-to-land build needs another name; a river on the city plot opens 110 live buildings and a lake
beside a city counts as coast for 431 of 503 coastal buildings (this is what dug rivers and reservoirs are worth).

## 7. Design version 1 (coordinator, 2026-12-01 evening)

`content\ROUND12_GUIDE.md` is version 1; it names the engine scripts, the works, the batches and the probes.
**Correction of the agent rules:** `HZ\engine\c2c\Sources` holds rounds 1-7 only. The source of the installed
`rebuilt14` is `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14` (durable copy, READ ONLY). Engine work happens in
`C:\Users\jeffr\HorizonsStore\engine\c2cbuild15` (a copy of it).

## 8. Rulings on the papers' open questions (coordinator, 2026-12-01)

- Reclaimed land becomes `TERRAIN_MARSH` (Empolder; the live polder improvement is the next step) or plains (the
  later Land Fill). 
- A reservoir is refused where it would take the river side from a neighbouring city plot or from a neighbouring
  improvement that needs a river (watermill, hydro dam ...). The lake it makes is fresh water.
- A reshape is refused on a city plot and wherever it would trigger a whole-map area rebuild; after any full
  rebuild the engine repairs home areas and area maintenance (EARTH E2).
- The new works are OFF by default for the player's automated workers (EARTHAI B3).
- The AI digs channels, empolders and floods reservoirs through the valuation hook (EARTHAI B1) with its vetoes;
  it never builds canals and never levels hills.
- Sol terraforming is a paced Python process driven by world projects (EARTHAI B4), not a worker job. It ends on
  the live green terrains; no new terrain type.
- Engine: AIPERF items 1-8 go in (7 and 8 change AI behaviour on purpose: accepted). Items 9-10 only if the
  profile shows them. Not in round 12: AI training of action units (2.1 b), AI space settlement (2.1 c), the
  softer Speaker rule (2.3 b), `rebuilt12`'s stranded memory unless the profile shows it above 2 percent.

## 9. Who may use the game (coordinator, 2026-12-01)

Only the bench owner `r12-bench` starts the game, installs a test stage or swaps the DLL, and it restores the
installed state (`rebuilt14`, no test stage, `bench.py finish`) after EVERY single run. Bench runs keep the game
window behind the player's windows; no pictures until the coordinator declares a picture session (the player is
asked first). The first compile of the engine waits for the file `content\r12\research\PROFILE_DONE.flag` (the
turn profile needs a quiet processor), at most 90 minutes.

## 10. History, after the first Book sample (coordinator, 2026-12-01)

Read `staging\JK\_work\book_sample.txt` (the player's real game). Accepted as the basis. Rulings:
- Ledger: show what has BEGUN, plus one summary line per section ("50 capstones, none built yet"); a toggle
  "Show what lies ahead" lists every row.
- Event quotes as "the realm chose: ..." are accepted. The realm stays "the people of <name>".
- The button gets its own 64x64 book icon from the art pipeline before the install; the borrowed Writing icon is
  fine for the probe.
- Fixes to the prose: (1) the mod's culture buildings ("Culture (Neanderthal)", "C.Ad. Neanderthal", every
  `BUILDING_CULTURE_*` and similar pseudo wonders that the mod grants rather than builds) are not world or national
  wonders in the Book - leave them out or give them one sentence of their own ("the realm took in the ways of
  ..."); (2) the Palace is not news; (3) names need their article where English wants one ("the Cradle of
  Humankind", "the Fertility Festival") - a small rule (no article before a name that starts with "The", a
  personal name with 's, or a plural place) is enough; (4) "In all, N buildings were raised" in every paragraph
  reads like a log: say it once per chapter in "The age in numbers"; (5) a paragraph should lead with its most
  important event (a first city, a first-in-the-world discovery, a war, a faith founded, a golden age), not always
  with cities then wonders in the same order.
- File layout and `apply_core_patch_jk.py` are the tools agent's (`r12-tools`), as `INSTALL_JK.md` proposes.

## 11. The content plan is accepted (coordinator, 2026-12-01, after CONTENT_PLAN_R12.md)

`content\r12\CONTENT_PLAN_R12.md` with `plan\*.tsv` is the plan of Act I: 8 works, 22 technologies, 24 World
Wonders + 6 National Wonders with 17 markers and 40 feeds, the Sol stages (7 features, 6 world projects, 3 hand
builds), 2 optional units (both accepted), 30 stories. Rulings on its "Decisions wanted":
1. YES: the live Polder improvement and its build are re-homed from Coastal Engineering (116) to Dikes and
   Sluices (52) - outside the usual re-home band, accepted because polders are medieval and Empolder needs them.
2. Engine caps, both as GLOBAL DEFINES so that they can be tuned without a build: `HZ_CHANNEL_EDGES_PER_CITY`
   (river edges, natural or dug, in the 5 x 5 square round the nearest own city above which Dig Channel is
   refused) with default **12** (the designer asked for 8; the player likes rivers, and time and gold already
   hold it), and `HZ_RESERVOIR_MAX_LAKE` default **3** plots. A missing define means "no cap". E6b (barge canals
   only for early ships) is NOT built.
3. YES: stage 3 on a body is triggered by the live "Terraformed <body>" wonder or The First Sowing; the Garden
   victory gets easier - accepted; the knob is the stage-3 rate (a constant at the top of `HzWorldwright.py`).
4. YES to all smaller ones: 22 technologies; Green the Desert; no core patch for the Thames Barrier's event
   immunity; the Super-Greenhouse Works re-home (169 -> 160); channels start from FRESH water only.
5. Changed by the coordinator: Dig Channel costs **1200** time (not 1500): 67 Snail turns for one Worker, 17 for
   four. The first work must feel reachable in the player's running game.
Authors work from the plan's tables; a number in a table is binding unless a decision here changes it. History
lines, dates and quotations in the plan are IDEAS until the batch's fact check has confirmed them.

## 12. After the profile and the map probes (coordinator, 2026-12-01 18:45 local, BENCH_PROBES_R12.md)

Profile of the player's game (turn 12.6-16 s on a busy processor; shares hold): predator animals about 40 percent,
AI civilizations 23, barbarians + new turn 17, the player's 16 cities under AI 4. Rulings for `rebuilt15`:
- NEW ITEM 0, first in the perf script: the "best route" lookup in path searches (`CvGameCoreUtils.cpp` about
  2444 -> `CvPlayer.cpp` about 7773-7796) treats NO_ROUTE as "not computed", so a player that can build no route
  rescans every build type at every path step: about 27 percent of the turn. Cache "computed, none" separately
  (about 6 lines, same answers). 
- AIPERF item 9 (`AI_baseBonusVal`, 0.64 s per turn) goes in. Item 10 (`AI_safety`) goes in if it is clean. The AI
  research choice (1.1 s per turn) and the property solver (0.83 s): the engineer looks for an exact-result fix
  and builds it only if it is small and safe; otherwise a sized note.
- `rebuilt12`'s stranded memory stays out (1.4 percent).
- From the map probes into the earth script: a dug river must refresh the fresh-water health of the cities it
  touches (it stays stale even over a reload today); a polder or reservoir must drop the can-construct / build-list
  cache of the cities in range at once; after `setPlotType` to water the terrain must be set to the lake terrain
  (the engine makes salt coast); a full area rebuild costs 3.6 s on the Giant map and loses home areas (2-6
  percent maintenance for the AIs) - so E2's guard and repair are confirmed as necessary.
Map probes P1-P4, P6 PASSED as values (rivers of all four kinds, polder, reservoir, two-fort canal, save / reload).
Act I content may now be written in volume. Still unseen: how any of it DRAWS (picture session).
The no-autoplay timing is dropped (an AI trade offer opens the diplomacy screen; not worth a harness change).

## 13. Stories KE are staged; what other batches owe them (coordinator, 2026-12-01)

- KP: the triggers call `hzWorldwrightStoryTurn` - a wrapper function in `CvRandomEventInterface.py` (a marked
  block, as rounds 7 / 8 / 11 did) that passes to `HzWorldwright.storyTurn`; pacer data in
  `staging\KE\_work\stories_KE.tsv` (ranks 0-5 per era, period 48); `STORY_SHIFT = 6` is accepted.
- KB: the texts of the Zhengguo Canal, the Marib Dam and the Bedford Level must not retell KE's episodes (the spy,
  the repairs and last breach, the Fen Tigers) - overlaps listed in `staging\KE\_work\notes_KE.md`.
- KT: Building with Nature may stay where the architect put it; KE's story 30 falls back to the live Rewilding
  technology by itself.
- "Production" as a story effect = a free Engineer specialist (events have no one-off production effect): accepted.

## 14. Engine trees, after the first build (coordinator, 2026-12-01 19:10)

`rebuilt15-perf` is built (`content\r12\engine\dll\rebuilt15-perf\`, not installed). `c2cbuild14\Sources` is
confirmed as the rebuilt14 source, but its `Build\deps` is an incomplete stub: NEVER build in or from `c2cbuild14`
as is; the working tree `c2cbuild15` has the full toolkit (unpacked from `HZ\engine\c2c\Tools\deps.exe`; see
`engine\ENGINE_BUILD_R15.md` section 6). The player approved picture sessions at any time for this round.

## 15. The weave of generation r12 is accepted (coordinator, 2026-12-01 19:15, WEAVE_R12.md)

`content\r12\weave\` + `content\r12\TECH_PLAN_R12.tsv`: 22 technologies, no new column, columns 1-26 untouched,
25 installed technologies now require a new one. The cells and eras of WEAVE_R12.md section 2 are FINAL (ten moved
against the plan; arrows are layout arrows as in round 11 - "Ship Canals -> Artillery" is accepted as such).
`content\r12\plan\tech_types_KT.tsv` is the binding Type / column / era list; content is priced by the
`cost_col` of TECH_PLAN_R12.tsv, not by the plan's old columns (nine changed, the largest Albedo Modification
106 -> 85). Rulings:
- Living scientists: naming the author and year of a published paper as the source of a proposal is allowed (a
  citation). Nothing more about a living person: no biography, no characterisation, no quotation from them.
- The Coming Martian Spring (KS) requires Solar Geoengineering (147) AND Albedo Modification, so it keeps its
  Nanotech timing; Albedo Modification (now column 118, Atomic) must unlock something of its own at its column -
  KS proposes it (small and true to the 1973 papers: e.g. a survey project or a yield step on a live building).
- The Super-Greenhouse Works re-home is 169 -> 159.
- Tools: the round-12 tech unit REPLACES the installed one; archive the round-11 unit first
  (`tools\tech_units\r11`), removal of Act I puts it back; the module file also amends 8 installed pack entries
  (AND lists only).

## 16. The works KA are staged (coordinator, 2026-12-01 19:20)

Accepted deviations: "Land Fill" is shown as **Hydraulic Fill** (Type stays `BUILD_HZ_LAND_FILL`); Green the
Desert's placeholder has no `bFreshWaterMakesValid`; the canals are primary improvements drawn from their art
define at the tile centre (stand-in model until the canal tile models exist). Owed by others:
- Engine: the defines are read under exactly the names of decision 11.2 (`HZ_CHANNEL_EDGES_PER_CITY`,
  `HZ_RESERVOIR_MAX_LAKE`).
- Tools: `validate_r12.py` accepts `bCanMoveSeaUnits` on improvements; the Polder re-home is done by
  `tools\rehome_r12.py` from `staging\KA\rehome_KA.tsv`.
- KP: the DLL sends `unitBuildImprovement` but its handler line in `CvEventManager.py` is commented out - KP
  registers its own handler (or uses the engine's new map-work callback if `ENGINE_BUILD_R15.md` names one);
  the automation default is KP's.
- KX: the six placeholder works have no pedia entry of their own (graphical-only): the guide pages carry their
  texts.
- Bench (with rc1): does a module GlobalDefines file load; does a Barge Canal upgrade when nobody works the tile.

## 17. KB and KS are staged; reviews and pictures start (coordinator, 2026-12-01 19:30)

- KB: markers stay visible in the Pedia lists (as round 8's); a marker's NAME is its requirement in play terms
  ("3 reclaimed plots in this city's radius") because the game prints "Requires <name>". The Python call for
  granting a building is `CyCity.changeHasBuilding` (`setNumRealBuilding` does not exist in this engine). The
  added Great People lines and the canal's gold (KB notes, Deviations) are accepted subject to review.
- KS: second pass accepted (The Coming Martian Spring at Solar Geoengineering; new project Darkening the Polar
  Caps at Albedo Modification; stage durations as TARGET_TURNS, plots counted in the running game). The Sol map's
  Giant size is 164 x 164 (the ladder of 2026-11-17); 200 x 200 in older papers is the old ladder.
- Reviews: `r12-rev-m` (mechanics: KA, KS, then KP) and `r12-rev-h` (history, texts, balance: KB, KE, KT) write
  `content\r12\review\review_<B>.md`; a reviewer applies simple fixes through the batch's generator and lists them.
- Pictures: painters work from the batches' `art_<B>.tsv`; round 11's art brief and fix list apply
  (`content\r11\ART_BRIEF_R11.md`, `ART_FIXLIST_R11.md`).

## 18. After the mechanics review of KA, KS, KP (coordinator, 2026-12-01 20:05; review\review_KA / KS / KP.md)

No blocker. The reviewer's applied fixes are accepted. Rulings on its DECIDE items:
1. A reservoir MUST be possible beside a city - the lake beside an inland city is the point of the work. The
   engine rule "refused next to any city or river-side improvement" is too strict and is replaced by the exact
   rule of decision 8: refused only if a neighbouring city plot, or a neighbouring improvement that needs a river
   side, would be left with NO river side after the change (count the edges the flooded plot's own flags carry).
   The placeholder keeps `bRequiresRiverSide`. (Engineer.)
2. "Not the last water plot beside a city" for Empolder / Hydraulic Fill stays an AI-only rule; the player may do
   it. Help texts as the reviewer corrected them.
3. Module global defines: the bench checks with rc1 that both caps are read; if not, they go into
   `GlobalDefinesAlt.xml` through the core patch (tools).
4. The Moon's third stage leaves rille and mare plots alone everywhere (inside and outside city radii): later
   cities must still be able to build the Lunar Ark and the Tranquillity Helium Works. (KP adds the rule and the
   row in KS's process table.)
5. `STORY_SHIFT` 3 with KP's sharing rule is accepted (replaces the 6 of decision 13).
6. Under AI autoplay the player's seat must NOT be treated as an AI for map works: `isHumanPlayer(true)` instead
   of `isHuman()` in the earthai script - the AI never digs, floods or reclaims on the player's land. (Engineer.)
7. KP uses the engine's `mapWorkCompleted` event for the exact plot (behind `hasattr` / a fallback to its present
   inference on an older engine). (KP author; recipe in review_KP.md.)
Also noted: a Barge Canal grows into a Ship Canal only while the tile is worked (`CvPlot.cpp` 707) - say so in
the canal's help text (done by the reviewer).

## 19. After the history review of KB, KE, KT (coordinator, 2026-12-01 20:20; review\review_KB / KE / KT.md)

All fixes the reviewer applied are accepted (KB: the three texts that retold KE, the Canal Inspectorate's
quotation, the Tribunal of Waters text, the Upper Rhine Correction and Bedford Level back to the plan's values,
Marib Dam +4 and Dike of Nezahualcoyotl +3 flat food; KE: two wordings; KT: six). Rulings: the Tribunal of Waters
stays although the live Tribunal of the Commons has the same subject (different texts now); the five technology
pedias that repeat their wonder's figures are accepted for the install and trimmed in the art / text fix pass if
time allows. ALL SIX content batches of Act I (KA KB KE KS KT KP) are written and reviewed. Open before Act I can
be tested: engine `rebuilt15-rc1`, the tools (assemble / validate / stage for Act I), pictures of KB, the art fix
pass (painters' own weak lists, the Earthworks thread seal on the tech icons, `art_JK.tsv` + the art define of the
History button), KX guide pages, the 3D models (two canal tiles, seven stage features, two unit re-skins).

## 20. After the picture session (coordinator, 2026-12-01 20:35; BENCH_PROBES_R12.md section 5, 133 pictures)

SEEN IN THE REAL GAME: wonder models draw inside cities (Pantheon and Stelae of Aksum PASS on flat and hill
ground and in the player's own cities); river edges set at run time draw within seconds without a reload and
join the existing rivers; a plot turned to land gets beach and marsh and a clean coastline; a plot turned to
lake draws with the river running into it; the History screen draws at 1366 / 1600 / 1920 and a real
Alt+Ctrl+H opens it. The three risky ideas of the round all hold. Rulings:
- Skylines goes to production. **No 4x4 lots**: a city has few of them (a size-8 city drew only one of two 4x4
  wonders; the granted Step Pyramid did not draw at all in the crowded capital). Every model is 2x2 or 3x3.
  **No enclosure, court or platform that covers the lot**: on a hill it stands out as a raised slab with a dark
  skirt, and the city's fields grow through it. A model is the building itself on the city's ground.
  The Step Pyramid is redone as 3x3: the pyramid alone with at most a low fragment of wall.
- Order of production: FIRST the pack wonders the player ALREADY OWNS in the running game that have an
  architectural silhouette (the list is in the History fixture / `staging\JK\_work\book_sample.txt`: e.g. Colossus
  of Djehutihotep, Cleopatra's Needle, Great Bath of Mohenjo-daro, Catalhoyuk, Library of Nineveh, Hill of Tara,
  Botanical Garden of Thutmose - not the caves, footprints and small finds), then the candidates of
  `research\skyline_candidates.tsv` by column. Wave 1 = about 15 models in batches VK (continued) and VL.
- Wonder visibility priority stays unchanged for now (no engine change); looked at again when a city holds more
  models than lots.
- History: the caption under the painting gets its second line (panel one line taller); a second Alt+Ctrl+H
  closes the screen (the screen must handle the key itself while open). (`r12-history`.)
- The canal needs its own tile model and a fresh picture with rc1; the boat seen on the new lake is to be
  explained (city coastal art?) in the rc1 bench.

## 21. Canal tiles and stage features: variants chosen by Python (coordinator, 2026-12-01 21:10)

The first canal tile (a cross with four arms) joins in chains but every tile shows two side stubs: a chain looks
like a comb (`art3d\out\r12\hz_impr_barge_canal\preview_chains.png`). Ruling - three looks per canal, chosen by
Python from the neighbours, no engine work:
- KA: each canal improvement gets two hidden VARIANT improvements with identical rules and yields:
  `<existing canal Type>_NS` and `<existing canal Type>_EW` (not buildable by any build; same `bCanMoveSeaUnits`,
  layer, marks, pillage and upgrade behaviour - the Barge variants upgrade to the matching Ship variants; texts:
  the same name as the base type). The base Type keeps the cross model and is what the build places.
- Models (`r12-model-c`): a straight tile north-south and one east-west per canal (two arms only, same style);
  arm ends taper under the ground a little further so that they do not stand above a falling beach.
- KP: when a canal tile is completed, removed, pillaged or upgraded, look at that plot and its four neighbours and
  set each canal plot to its variant: both north and south neighbours are canal or water and neither east nor
  west is -> `_NS`; the mirror case -> `_EW`; everything else (bends, junctions, ends, single tiles) -> the base
  cross. A plot is "canal or water" if it is water or holds any of the six canal Types. The swap must not fire
  the build / marker counters again and must keep the improvement's upgrade progress if the API allows; cost:
  only on those events, never per turn.
- Stage features: each of the seven gets THREE layout varieties (same objects, different scatter, covering about
  half the plot) in its art define; KP places a feature with an explicit variety = plot index modulo 3
  (deterministic), so large fields do not repeat. `bGenerateRotations` is not used.
  CHANGED 2026-12-24 for the three covers of Venus: they hide roads (features are drawn after them), so each has 212 more
  varieties that carry a road; 0-2 stay plain looks, a plot with a road gets the variety with this
  road (`HzWorldwright.py` section 7, tables from gen_kp.py; why and how: `art3d\SCULPT_GUIDE.md`, "Covers that carry their roads").
  And for all seven features the plain look is no longer the index modulo 3 but comes from an uneven mixture (`LOOK_TILE`), because lakes
  stood in rows; the basins have three more plain looks without a lake (215-217).
  2026-12-25: the four covers of Mars and the Moon carry roads too, with the same numbers; thaw fields and lunar heath also have the looks 215-217 without
  water. Covers in old saves change on the first turn.
- The two unit re-skins are dropped: Mud Mill and Suction Dredger keep their stand-in models (the dredger with a
  slightly larger scale, as the modeller suggests).
- Tools: `validate_r11.py` rule R11-ART gets an exemption for models the pack itself delivers in the batch.

## 22. Stage D verdict and the word for Stage E (coordinator, 2026-12-02 08:20 local; BENCH_R12.md Stage D)

Acts II (17 wonder models, Lalibela held back) and III (History) are INSTALLED. Stage D on `rebuilt15-rc2` with
Act I staged: everything the PLAYER does works (all eight works by real units, caps from the module defines,
canal chains and looks, markers and wonders, automation default, nothing dug on the player's land under
autoplay, the Sol process, the repair in 0.4 s, History with the engine's bindings, save round trip; a save with
map works even loads under rebuilt14). Turn time with the stage 8.4 s against 13.3 s. One fault: **the AI never
chooses a map work** (about 350 legal works seen by a probe, none chosen - `hzConsiderMapWorks` never wins or
never runs). Rulings:
- **Act I is installed NOW with `rebuilt15-rc2` under the final name `rebuilt15`** (Stage E). An AI that leaves
  the works alone is safe for the player's game (the 14 AIs there have one city each and are far from the
  technologies), and the player gets Earthworks and the faster turns today. The AI's use of the works becomes an
  engine-only follow-up: the engineer finds the cause, builds `rebuilt15-rc3`, the bench tests the AI run and
  repeats the works scenario, and the DLL is swapped (no content change, no save-format change).
- Art polish of the Sol stage features (Roofed Vales read as flat glass panels, Carbon Snowfields as a grid of
  flakes, Thaw Fields' repeated blotch, bare Venus areas, varieties too alike) is NOT a gate: far-future content;
  the modeller reworks them and they go in with the rc3 swap or a later re-install.
- Before Stage E: the frontier is read again from the player's newest save (decision 6: nothing of Act I at a
  technology the player has); round 7's old `rehome_selftest.py` failures are confirmed as stale fixtures (run
  it on the pre-change checker); the engine gets its final name and record.
- Owed to a person (smoke-test list): the History button's hover text; a KE story popup with its picture; the
  player's automated workers with a new work switched on (only positive-value works).

## 23. Stage F verdict: rc3 is not swapped in; rc4 with a worker-side rule (coordinator, 2026-12-02 16:30 local; BENCH_R12.md Stage F)

Stage F on `rebuilt15-rc3`: safe (nothing on the player's land under autoplay 3 / 3, nothing changed back, turn time
equal, saves load both ways) but without effect - the city AI now CHOOSES a map work (Dig Channel in 2 of 5 cities),
yet no worker ever builds one in 60 + 120 turns: `CvUnitAI::AI_bestCityBuild` sends a worker to the city plot with the
highest best-build value, and a chosen work (value 12-45 = a gain) waits behind every unimproved plot (214-1,010 = full
plot values). Rulings:
1. **rc3 is NOT swapped in** (no visible change for the player; one swap is enough). `rebuilt15` (= rc2) stays.
2. **Item A5, "the works slot"** (engineer, `rebuilt15-rc4` = rc3 + A5): a chosen map work is a project of the city,
   not one more plot improvement. In `AI_bestCityBuild`, before the ordinary ranking: among the city's plots whose
   cached best build is a map work (`hzIsMapWork`, value > 0, the loop's own validity tests, `canBuild`), take the
   one of highest value IF (a) no other group already has a build mission on ANY map-work plot of this city (one
   work per city at a time), (b) the city keeps ordinary labour: it has at least one other worker, or the ordinary
   ranking finds nothing for this unit, (c) the plot can be reached and holds no visible enemy. Otherwise the
   ordinary ranking, unchanged. No change to the scoring of A4, to the purpose rules, to the vetoes, to decision
   18.6 (the hook does not run for a human seat under autoplay, so no map work is ever the cached best build there).
   The rule holds for the player's automated workers too: there a work is only ever chosen when the player has
   switched it on, and then it should really be built.
3. Tests for the bench (rc4): R2 again (new map, 60 and 120 turns: some `mapWorkCompleted` by AI players, every one
   on a plot with a CHOSEN line; one work per city at a time; nothing changed twice, no canal, no hill levelled),
   R3 (improved worked plots per city not below rc2's by more than a tenth; at most ~1 work per city per 20 turns),
   R4 (9c, 3 runs), R5 (turn time), saves both ways, and Stage D's automation test again (automated workers of the
   player: nothing with the switches off; with Dig Channel on, a positive-value channel gets built).
4. If rc4 passes it is installed under a NEW final name, `rebuilt16` (never two different files under one engine
   name), together with two content corrections in ONE small re-install: the Flood Reservoir help text (source
   `staging\KA\_work\texts_KA.tsv` corrected today to the exact rule of decision 18.1; KA and the guide KX are
   regenerated) and the Venus stage features (below). If rc4 fails, the two corrections go in alone with `rebuilt15`.
5. **Venus stage features** (installed pass of 12-02 08:18): Cooling Crust, Carbon Snowfields and Temperate Basins
   do not show on TERRAIN_VENUS (they do on Lowlands and Highlands). A defect, to be fixed now by the bench owner
   with pictures on a test stage. Green Mars = Green Moon (the same green terrain) stays as it is: a known limit.

**23, addendum (coordinator, 2026-12-02 17:40 local): `rebuilt15-rc4` is built** (sha1 a88cfc815fd0, `ENGINE_BUILD_R15.md`
6e). The engineer's two additions to A5 are ACCEPTED: (1) while a group holds a city's works slot, the ordinary
ranking skips that city's other map-work plots (ordinary builds never skipped); (2) the slot and the ordinary
ranking ignore cached map works for a human seat under autoplay (a stale cache can survive `setAIAutoPlay`). Also
accepted: the same slot for sea workers (`AI_improveLocalPlot`, the polder by work boat). Bench: decision 23.3's
tests after Stage G1.

**23.4 corrected (coordinator, 2026-12-02 17:50 local):** the final name of an accepted rc4 is **`rebuilt15b`**, not
`rebuilt16`: the tools tie Act I to a DLL whose name starts with `rebuilt15` (`hz_r12.ENGINE_PREFIX`; integrate.py
install / check / remove, test_stage.py), so this name needs no tools change and the removal of Act I still returns
to rebuilt14 through the round-12 engine record. Venus: Stage G1 (BENCH_R12.md) proved the cause by pictures (this
terrain is drawn over every alpha-BLENDED model part) and the fix (alpha test without blending, 9 nif files in
`staging\KS`); accepted, goes in with the small re-install ("Stage H").

## 24. Stage G2 verdict: rc4 works; one more filter, then install (coordinator, 2026-12-02 19:45 local; BENCH_R12.md Stage G2)

rc4: safe (9c 3 / 3, saves both ways, turn time equal, ordinary improvements not neglected - 61 % against 57 % of
worked plots improved) and for the first time an AI built a map work (a Dig Channel that made an improved farm
fresh-water); such works stay rare (1 in 120 turns over 5 cities), which is what "only where the potential rises"
means - accepted. One fault found, **present in the INSTALLED `rebuilt15` too**: `CvUnitAI::AI_irrigateTerritory`
picks the LONGEST build whose improvement carries irrigation for owned land outside city work areas; batch KA's
canal improvements carry irrigation, so an AI built two Ship Canals. Rulings:
1. **Item A6** (engineer, `rebuilt15-rc5` = rc4 + A6): outside the valuation hook (A1 / A4) and the works slot
   (A5) NO worker-AI routine may choose a round-12 map work or a canal: `AI_irrigateTerritory`, `AI_improveBonus`
   and every other routine that takes a build from a generic list skip builds with `hzIsMapWork()` and builds
   whose improvement has `isCanMoveSeaUnits()`. The engineer reads every such routine, not only the two named.
2. Bench after rc5: one 120-turn F2 run (no canal, the channel still gets built), one 9c run. Then Stage H with
   **`rebuilt15b` = rc5**.
3. F7 (the player's automated workers with a work switched on) could not be shown by the harness in Stage D or
   G2; it stays on the list for a person (W4). The player's own automated workers are safe from the canal fault:
   `CvUnit::canBuild` refuses a build whose automation switch is off, and the canal switches start off.
4. Risk until Stage H is done: under `rebuilt15` an AI civilization with the canal technology and idle workers
   may dig a canal on its own land. In the player's game the AIs are far from those technologies.

**24, addendum (coordinator, 2026-12-02 20:15 local): Lalibela pass 2 is ACCEPTED** (BENCH_R12.md Stage G3; I looked
at `G3_sheet_crops.png`): no block on the downhill side any more; on a hill it reads as a church on a rock outcrop
rather than in a pit - accepted. Its row is back in `staging\VL\_work\models_VL.tsv`; Stage H installs it (Act II
then has all 18 models). Stage H's word will say "with Lalibela": the building art define is then among the
predicted "will replace" lines and the model's two files are new.

## 25. rc5 and the word for Stage H (coordinator, 2026-12-02 20:40 local)

`rebuilt15-rc5` = rc4 + item A6 is built (sha1 6e189f3f0a7f, ENGINE_BUILD_R15.md 6f; the engineer's routine table is
accepted: the static build lists filtered at the source, `AI_betterPlotBuild` and the cached-build rankings skip
canals, the guard lives in the AI routines and not in `CvUnit::canBuild`, so a build the player ordered by hand
survives a switch to autoplay). The bench runs Stage G4 (one 120-turn run: no canal by a plot census; one 9c run).
**The word:** if both pass, the bench goes straight on to Stage H (`BENCH_BRIEF_R12_H.md`): engine `rebuilt15b` =
rc5, the Flood Reservoir help text, the 9 Venus models, Lalibela. If either fails: no Stage H.
