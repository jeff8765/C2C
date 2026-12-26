# Round 8 "Crescendo" - tests in the real game (bench owner `r8-bench`)

`HZ` = `<mod>\HorizonsDev`, `B` = `HZ\bench`, `S` = `B\scenarios`, `R8T` = `B\r8tools` (launcher `go.ps1 <key>`, watcher
`waitrun.py`, priority helper `boost.ps1`, UserSettings guard `usguard.py`, digest comparator `fpcmp.py`, open-file
lister `handles.py`), `V` = the session scratch folder `...\d822031d-68f0-4331-9349-c4b0ddb8ce38\scratchpad\saves`
(copies of the player's save and the saves the runs wrote). Brief: `HZ\content\r8\BENCH_BRIEF_R8.md`. Every check is
one line `R8 OK <test> ...` / `R8 FAIL <test> ...` in `B\out\<run>\bench.log`; `R8 <test> ...` is information.

## Status (2026-11-15 17:25): ROUND 8 INSTALLED (15:46, by r8-tools-int; engine `rebuilt7g`, sha1 e8f88e9b500d) - PART 1 DONE

Part 1: 5 runs, **57 OK / 3 FAIL in the game, 26 OK / 1 FAIL offline (with the corrected resmgr baseline; 2 more before
it) - every FAIL a test fault** (table at the end of Part 1). The round loads and holds: counts of all 28 kinds = the validator's totals, all 1,970 round-8 Types present, the
tree = the installed files = the weave, 1,140 of 1,140 technologies reachable, the six religions founded by their
technologies, nobody wins in 60 turns, the Destinies on the victory screen, the player's save loads clean with the two
new popups once each.

Since 15:46 there is no test stage: Stages 1 and 2 run on the real install, in three parts (coordinator). The engine stays
`rebuilt7g` (`batch.ps1` now puts back the engine that was in use at its start). Save copies: `bench\r8saves` (handed
to the game by its 8.3 short path). Results of the parts: "Round 8 installed" below.

## Part 3d - block E (2026-11-16 01:25-; second update installed 01:25: Irish elk texture, Salt Pans / Tundra Meadow / Boreal Woodland models)

**(1) The AI and the new technologies - nothing wrong.** How the AI picks: `CvPlayerAI::AI_bestTech` (`CvPlayerAI.cpp`
3964-4132) takes every technology it can research of its era + 1 within a short path, values each with
`AI_TechValueCached` (iAIWeight + leader flavour x tech flavour x 20 + what it unlocks + a share of what it leads to,
4195-4300, 4434-5400), and with 7 in 8 chance looks for a deeper "beeline" target; BBAI.log keeps every evaluation
(`r8tools\ai_tech_log.py`). The 200-turn game: **in 200 turns the AIs finished only 22 research choices in all (each
had 229 technologies from the Classical start, 233-240 at the end; 1-3 cities each) - all foundational live ones
(Classical Lifestyle, Literature, Iron Working, Mathematics ...), and NO round-7 technology either.** Round-8
technologies were examined in every evaluation (10 of them: Historiography 231, Paradise Gardens 207, Wind Rose 161,
Provincial Administration 159 ...; Window Glass, Puppetry, Memory Arts 0 - as live Confucianism, Taoism, Mosaic
Working); the median value per cost of the round-8 ones is 865 against 1,656 (live) and 2,009 (round 7) - the same
file (`Horizons_TX_CIV4TechInfos.xml`), the same kind of flavours (round 7 Academies: science 6 culture 3; round 8
Window Glass: growth 4 culture 2 science 2), no iAIWeight on either: the difference is what they unlock now. **Where
the AIs research at all - the player's save: 10 of 13 choices in r8p2_rule8b and 7 of 12 in r8s2_impr are round-8
technologies** (Historiography, Scholasticism, The Novel, Bon, The Dreaming, Water Closets, Public Museums,
Glasshouses ...): the AI takes them as soon as they are the gaps in front of it. The 200-turn result is a stagnant
small-empire game, not the weave; no tech-file change needed.
**(2) Black Propaganda - test fault, executed.** It shared its city with Sow Dissension; the engine allows one
city-unhappiness effect at a time (`CvPlayer::getEspionageMissionBaseCost` 16189-16197: cost -1 while the counter
runs). In a city of its own (r8p3_kinds2 of 01:28, both teams at war as its war-weariness part needs): done, 500
points, +6 unhappiness turns. **7 of 8 missions shown**; Raid the Design Bureau needs a technology the target has and
the spy's owner lacks (test limit).
**(3) Corporation city-maintenance term - left, as agreed.** With civics chosen explicitly (Bourgeois, Free Market)
the corporation was active (corporate tax 2 / 28 gold at 20 / 340 citizens, as before) but the test city stayed in
disorder (`isDisorder` true even with +2,000 happiness - another cause) and a city in disorder pays no maintenance
(`CvCity::updateMaintenance` 7637); the term is not read in the game. The DLL formula stands for the facts file.
**(4) Pictures: not possible now** - the session is locked (`deskstate.py`: locked, last input 2.7 hours ago).
**(5) Turn time on a fresh copy of the player's save (r8s2_time, 01:32-01:42, 4 turns, same mode as baseline c
r8b_time of 15-11 ~12:00):** whole game turns 175 / 91 / 92 s now against 237 / 151 / 170 s then; player 0's turn
44.0 / 9.6 / 13.9 s against 39.3 / 11.4 / 28.1 s (the first one, the loaded turn, carries round 8's one-time events:
Old Books, the Filters offer). **Round 8 costs no visible turn time** - the run is faster overall, but it is not a
clean A / B: the engine is rebuilt7g (then rebuilt6) and the PC load differs - while it ran: another agent's git and
Python (about one core), a Roblox client, OneDrive sync; then: other agents' work at 66-97 % total load.

## Part 3c - block D: Stage 2 items 2-9 (2026-11-15 22:47 - 11-16 01:20)

Status 01:20: block D done (E waits for the coordinator's word). No content fault found in D; open: (1) no round-8
technology researched by any AI in 200 Classical turns (item 9); (2) 12 late VA / VB civics far below live outliers
(item 7, design question); (3) the corporation's city-maintenance term still unmeasured: r8p3_kinds2 kept the city
content (the earlier zero was also disorder, `CvCity.cpp` 7637) but read 0 throughout - the civics the script chose so
that corporations work (Primitive / Subsistence, the first allowed ones) evidently pay no city maintenance; next
try with chosen civics. Leftovers done in r8p3_kinds2 (01:16-01:20): **Cyberattack executed** once the target city had
power (6 of the 8 missions now shown; Raid the Design Bureau needs a technology the target has and the spy's owner
lacks; Black Propaganda stays "impossible" (cost -1) even with both teams at war - a condition of its base cost not
yet found); Reindeer Camp built by a worker again; 15 of 20 promotion lines.

**The `Xml_MissingTypes.log` lines are harness lines (test fault, closed).** The game rewrites that file only when a
lookup fails, and `bench.py finish` copies it into every run folder with its old time: every copy since 19:49 is the
same file of 19:49:00, written by `crescendo_p2k.py` (the run r8p2_kinds3, before its terrain name was replaced at
20:09); the copy in r8p2_dest3 is of 18:37 (r8p2_kinds, the same scenario). Plain new game DIAG1 (20:09) and every
later run wrote no line. The three `EVENTTRIGGER_HZ_OLD_BOOKS` lines in r8p1_a are of 2026-11-14 17:37 (round 7): the
round-7 helper `tapestry_lib.tapestry()` asks for that name (line 497).

**Item 2 - every new building (r8s2_bld, 22:55-23:01, `tapestry_buildings.py` with round 8's lists:
`scenarios\make_r8_lists.py` -> `r8_lists.tsv`, 570 buildings): 1,593 OK / 153 FAIL, none a content fault found.**
* B1: 437 of 571 buildable once given what the XML asks. The 134 others (`r8tools\b1_classify.py`): 69 never
  buildable by design (markers, rewards, lessons, Preparedness levels, corporation HQs - cost -1 / none: correct), 36
  need a religion, 8 a corporation, 14 a feature / improvement / terrain the sweep does not set up, 6 a resource in the
  radius the home city had no plot for (setup line: not every 'in the radius' resource found a plot) or
  `PrereqVicinityBonuses` (Shepherd's Fold needs sheep; the lists do not read that tag) - test limits.
* B1e 11 / B1r 5: small differences beside the stated effects (gold -3 or +3, happiness / health +1 from other
  mechanics of the city) - not judged as content faults (as in round 7).
* B2 2/2, B3 32/32 (population gates), B4 35/35 (capstone counts), B5 136/137 (Mammoth Steppe Reserve buildable in the
  plain inland city: its tundra plot is a 'raw vicinity' resource of the radius, which the plain city happened to
  have), B6 20/21 (the five new monasteries are obsolete with every technology known: their
  `SPECIALBUILDING_MONASTERY` carries `ObsoleteTech TECH_MODERN_PHYSICS`, as for every live monastery - by design),
  C1 2/2, **RH1 69/69: every accepted re-home has the game's technology of the table**, RH2 1/1.
**Item 6 - stories (r8s2_sto, 23:01-23:07, `crescendo_stories.py` = round 7's sweep for ZD ZE ZF ZG): 68 OK / 1 FAIL.**
63 stories; **the pacer `hzCrescendoStoryTurn` passes every story exactly on its slot 8 r + 4 over 224 turns (14,112
calls, 0 wrong), never on round 7's slots**; every story fired by the engine (64/64): held one turn off its slot,
fired on it, each choice applied once as the XML states. The FAIL: three choices carry a `PythonCanDo` the round-7 test
does not know (Thirty Days, Calling All Stations, Short Notice) - test limit.
**Item 3 - units (r8s2_units, 23:07-23:19, baseline a repeated, `r8tools\units_cmp.py`): ever trainable 1,404 -> 1,510;
the 106 new ones are all round-8 Types; NO live unit vanished.**
**Item 5 - automated workers (r8s2_impr, 23:32-00:23, a fresh copy of the player's save, 20 turns of AI play with
player 0's automated units, `impr_diff.py`): no round-8 improvement and no round-8 route took any plot (52 improvement
changes, all live types: Suburbs, Shaft Mine, Hybrid Forest, Vertical Farm ...; 228 route changes, Maglev -> Vactrain);
the baseline of 15-11-12 had 35 / 228 of the same kinds. PythonErr empty.** Turn times of that run 134 s against
167.5 s in the baseline run (rebuilt6, other load on the PC) - not an A/B; that is block E.
**Item 8 - the player's game options (r8s2_opt, a fresh copy, read at load): Advanced Espionage is ON** (20 options on:
Advanced Diplomacy / Espionage / Nukes / Routes, United Nations, Permanent Alliances, no tech trading / brokering ...).
**Item 7 - civics:** the AI game of baseline c repeated (r8s2_ai, Sol Standard, Industrial start, 60 turns): 228 civic
changes (baseline 215), **every civilization left the "Purpose" default (11 changes: Eternal City, Mercantile
Ambition, Holy Mission), nobody stuck**, anarchy 0-6 turns each, PythonErr empty. `AI_civicValue` (r8s2_civ +
r8s2_civ2, `tapestry_civics.py`, 3 leaders x 2 / 10 / 30 cities x 6 eras, `r8tools\civvals.py`): all 48 round-8
civics measured; 4 are the category's best somewhere (Workshop of the World, High Frontier, Manifest Destiny, Plain
Language ...); **12 late ones of VA / VB are worth about 100 while the live best of their category is worth 10,000 to
83,000** (Rule: Machine Rule 82,813 vs Polycentric Governance / Open Government; Education: Online 17,765 vs Mass
Higher Education / Lifelong Learning; Government: Totalitarianism 10,767 vs Demarchy / Futarchy; Power, Society,
Religion likewise): the AI will never take them while those live civics exist - the live values are the outliers, not
a fault of round 8's numbers; for the coordinator.
**Item 9 - 200-turn AI game (r8s2_ai200, Sol Standard, Classical start):** the first try vanished at +151 (no dump, no
error, no log line - like baseline run r8b_ai at +50 before round 8 was in); the second ran 200 turns, PythonErr empty.
The six empires stayed at 1-3 cities (two were eliminated); every one owns 17 round-8 technologies (all from the start),
9-14 round-8 buildings, 0-2 round-8 units; **no round-8 technology was researched in 200 turns, so none of the six new
religions was founded and no corporation came** - open: the AIs researched only live technologies (233-240 known at
the end); worth one probe of the AI's technology choice before it is called a fault.

## Part 3b (2026-11-15 21:10-): the follow-up update (installed 21:09)

**(A) Load proof - r8p3_load (21:15-21:19): the game loads and starts a new game; PythonErr empty; `resmgr.log` has
one line, `Wheat_farm_base.dds failed to load` (base game, no `hz_` file); every one of the 24
`UNITCOMBAT_HZ_CULTURE_*` is now carried by its unit and named "Culture Units (<people>)" (e.g. Bhayangkara Guard -
"Culture Units (Majapahit)"); all 18 re-skinned animals x 3 and the 13 improvements placed without error.** One line in
`Xml_MissingTypes.log`: `info type 'TERRAIN_MARTIAN_HIGHLANDS' not found, Current XML file is:
modules\Horizons\Horizons_WA_CIV4SpawnInfos.xml` - a CONTENT fault of batch WA (a spawn entry names a terrain that does
not exist; the 19:50 line the coordinator saw was this one too, my scenario's own use of the name is removed).

**(B) Pictures** (session unlocked, `ctl:front=1` brought the game to the front each time - the credential prompt was
not there): `bench\out\r8p3_pictures\` (frames by animal / improvement in the engineers' order, `sheets\` = contact
sheets). Animals: donor (left), `UNIT_HZ_<X>` (middle), `UNIT_SUBDUED_HZ_<X>` (right), Earth land / ocean, zoom 0.28
(the game's default) and 0.06, two frames a second apart. Improvements: on flat `TERRAIN_GREEN_MARS` (Earth land turned
into it: Mars itself was too small for six 3 x 3 blocks), `TERRAIN_GREEN_MOON`, coast with a live Fishing Boats plot
beside each 3 x 3, Venus; same zooms. First tries: r8p3_animals_diplo (a first-contact diplomacy screen over every
frame - fixed: everybody met beforehand), r8p3_animals_1 (natural-wonder discovery popups over the first five animals -
units of player 0 revealed them; re-run with the animal player owning all three), r8p3_impr_a (Mars blocks missing).

**(C) Leftovers.** r8p3_kinds (22:11-22:16): **a new improvement built by a worker - Reindeer Camp by a Gatherer in 1
turn** (and Hop Network again); the 24 culture combats carried; Assault Lander and Volatiles Tanker still did not move
(not even two plots away; most culture units placed by script did not move either - not investigated further: placed,
not trained, units); the corporation's city-maintenance term still not measured (the target city lost its free
resources; the term is applied by `updateMaintenance` at turn processing, so it needs a reading one turn after the
change - next try).
r8p3_commons (22:16-22:26, the Concord run with player 0 kept on the Sol Commons, 160 turns): 5 OK / 0 FAIL - again
only Customs Union (t15) and Nuclear-Free (t27); **the AI First Speaker never proposed Common Heritage although its own
team ran the Commons**, so the forced civic cannot be shown by AI play either (human First Speaker needed); Open Skies
granted t25 (open borders came by themselves), no NPC player in the Assembly, nobody won, PythonErr empty; the
Assembly removed in t145 switched the vote source off.
The player's game's Advanced Espionage option: the line is now written by `crescendo_r8save.py` at load; read in the
player's-save run of block D.

**Picture status 22:47:** all 16 animals (leopard from re-run r8p3_leopard) and all 19 improvement sites, 4 frames
each (one Pioneer Crust default frame was rejected as identical to the previous one), 140 frames, 9 contact sheets in
`bench\out\r8p3_pictures\sheets`. Not done yet: blocks D (Stage 2 sweeps) and E.

## Part 3a (2026-11-15 20:00-): the harness fault, the Part 2 leftovers, the Concord's long run

**The harness fault of 19:24-19:50.** Four runs (r8p2_reload2, r8p2_kinds3, twice each): the game loaded, started its
game (ab.py's throw-away new game / bench.py's new game + the scenario's onStart) and was gone about a minute later,
before any turn (no `T` line; BBAI.log / C2C.log untouched). The driver then said "GAME EXITED" 60 s after it last saw
the process (`bench.py` 429-432 / `ab.py` 78-80). Ruled out: a crash (no dump in `%LOCALAPPDATA%\CrashDumps`, no WER
/ Application-error entry, no System resource-exhaustion entry), the engine and the scenario (DIAG1 = plain new game
without scenario ran clean at 20:09; r8p2_reload2 failed without its scenario ever being loaded), Assets (nothing under
`<mod>\Assets` changed since 18:08), tasklist (40 of 40 calls answer in ~1 s), the guard (no action logged), OneDrive
(only two of the player's own old saves are online-only; nothing the harness reads). Commit charge is high (about 7.5
of 67.8 GB free, pagefile 4 GB) but no low-memory event was logged. The WBQuickSave of 19:22:53 is the engine's own
scratch file of run r8p2_kinds2 (its driver output names it). **Cause not found; it did not come back**: since 20:08
DIAG1, r8p2_reload2 and r8p2_kinds3 ran normally. Watch added: `R8T\procmon.py` logs every 3 s what the driver's
process query returns, a toolhelp snapshot and the commit headroom (`runs\procmon.log`).

**P16, compared as data (r8p2_reload2, 20:16-20:21): OK** - the record after save / load equals the one written
before the save (810 characters, only the dictionaries' order differs). In the same reload a fresh cache answered
"buildable" for the Voyage finale in both space cities; the mate's "no" was the cache again (the diagnosis' own first
query cached it before the script gave the stations).

**The new kinds, re-run (r8p2_kinds3 / 4 / 5, 20:21-20:49; scenario faults fixed in each: actions in the owner's
ACTIVE turn and after its BeginGameTurn work, spies against a player who cannot see them, corporations allowed):**
r8p2_kinds5 14 OK / 4 FAIL.
* **Unit moves**: 4 of the 6 space unit-combat units moved one plot (Patrol Corvette, Flagship Korolev, Planetary
  Infantry ...; Assault Lander and Volatiles Tanker did not); upgrade by command works (Cislunar Infantry -> Swarm
  Guardian). The 24 culture combats: no unit type (WC, being fixed).
* **Promotion lines: 14 of 20 lines took level 1 AND level 2** (all six space lines, all five VETERAN tradition lines,
  Itinerancy, Groundwork, Triage). Not shown: Watermen, Caravaneer, Strolling Players, Fieldcraft (their test units
  were gone by the active turn), Constabulary (refused by the engine although `canAcquirePromotion` was true), Wayfinding
  (no unit at hand) - test limits, not seen as content faults.
* **Religion**: Mithraism founded by its technology; its own missionary (Mithraic Initiate) spread it in 1 try; the
  Mithraeum is buildable only after the spread. (Missions start only in the owner's active turn,
  `CvSelectionGroup.cpp` 1224.)
* **Corporation**: founded by its HQ; the executive spread it in 1 try **once the AI's civics allowed corporations**
  (it ran Immaterial / Planned, `bNoCorporations` in the core XML: the AI's choice, not round 8). Upkeep measured in
  the Earth city at 20 / 340 citizens: **the "corporate tax" term `calcCorporateMaintenance` = 2 / 28 gold** (game
  average 53 / 88 citizens per city; formula with the base 2 HQ gold + 20 x 3 resources x 500 % = 500 hundredths:
  500 x 20 / 53 = 1.9, 500 x 340 / 88 = 19.3 before the player's corporation-upkeep modifiers). The city-maintenance
  term (x (17 + pop) / 18, the facts doc's formula: 10.3 / 99 gold expected) read 0 with and without the corporation
  in this test city, and the corporation's own commerce / yields read 0 at once - not confirmed here; for the
  facts file: BOTH terms exist in the DLL, the second one is measured.
* **Espionage: 5 of the 6 missions possible in this game executed once each** (Agents Provocateurs +3 unhappiness
  turns, Read Dispatches, Blind Satellites, Quantum Safe, Sow Dissension +4), each in a city of its own (the engine
  allows one unhappiness / revolt / counter-espionage effect at a time). Raid the Design Bureau needs a technology the
  target has and the spy's owner lacks (none: player 0 knows everything) - test limit; Black Propaganda and
  Cyberattack need the Advanced Espionage game option (off here; owner to say whether the player's game has it).
* **Workers**: the new route (Hop Network) built in 1 turn; the new improvement (Aerostat Habitat on Venus, 8
  workers ordered in the active turn) was not built in 11 turns (the AI takes autoplay workers over, or the build is
  long) - not shown; a 1-turn Earth improvement (Salt Pans) is the next try.
* Again OK: tradition promotion, JA project, specialists, Preparedness levels / P5b / P8, PythonErr empty.

**The Concord's long run (r8p2_concord, 20:49-21:05, C2C_Sol Duel, 250 turns of AI play; key P2C, mode concord of
`S\crescendo_p2.py`):** player 0 (every technology, 5 cities, ~84 % of the votes) holds the Envoys and the General
Assembly of Sol; two Atomic-era civilizations of their own teams; peace kept by script, open borders left to the AI.
* **First Speaker t3 (team 0, re-elected throughout); Charter articles passed: 2 of 6 in 250 turns - Customs Union t9,
  Nuclear-Free t21, then nothing for 230 turns.** The Charter marker correctly never came (< 4), Open Skies neither
  (the AI signed no open borders), so no Concord finale / Epilogue; the forced civic never came into force. Removing
  the Assembly's wonder (t242) switched the vote source off. Mastery on: nobody won; PythonErr empty.
* Why: the AI's First Speaker proposes only articles its OWN team votes yes on (`CvTeamAI::AI_chooseElection`,
  `CvTeamAI.cpp` 909-957), and it never wanted Navigation, Transit, Common Defence or Common Heritage. **In an AI-only
  game the Concord stops at the Speaker; the Charter needs a human First Speaker** (who proposes, and with a majority
  passes, any article). What can still show the rest without a person: a variant in which player 0 already runs the
  Sol Commons (its AI then votes for Common Heritage - the forced civic binds / ends test) and has open borders with
  everyone; Navigation / Transit / Defence stay AI-dependent. About 20 minutes per 250 turns.
* FAIL SETUP (a note line with no team mate - scenario fault, fixed); FAIL "NPC player 50 holds Assembly votes" = test
  fault: `CvPlayer::getVotes` counts any player's population (`CvPlayer.cpp` 24020-24064), membership is decided by
  the vote loops; no error came from any NPC player.

## Status (2026-11-15 19:58): PART 2 DONE AS FAR AS THE BENCH ALLOWED - engine `rebuilt7g`, nothing installed or removed

Part 2 (13 runs 17:37-19:50): **the destinies, the Swarm, rule a / rule b / rule 8 (also in the player's save), the
non-Mastery victory, the Great Filters, P13-P15 all hold with the REAL Python; no content fault found in them.** Best
runs: r8p2_dest3 28 OK / 2 FAIL, r8p2_rule8b 12 / 0, r8p2_filters 6 / 1, r8p2_kinds2 11 / 7 (every FAIL classed below).
Open: (1) the Concord's Charter, finale, Epilogue and forced civic cannot be driven by script (no Python call casts a
vote; the AI passed 1-2 of 6 articles); (2) since 19:24 every game exits about a minute after it starts (r8p2_kinds3
and r8p2_reload2, twice each; the reload even starts a new game instead of the save; no crash record, Assets
unchanged, guard idle) - the fixed kinds scenario (missions in the owner's active turn) and the P16 data check are
waiting for it; Part 3 starts by finding that out.

| FAIL | class | owner |
|---|---|---|
| 24 `UNITCOMBAT_HZ_CULTURE_*` carried by no unit type | content? (to confirm) | WC |
| corporation upkeep: second charge `calcCorporateMaintenance` (pop / average pop) missing from the facts doc | doc | FC / faith research |
| finale buildable only one turn after its last marker (player can-construct cache) | engine behaviour | DA (optional remedy) |
| Charter never granted (votes) | test limit | - |
| all other FAILs (pop 40, wonder limit, countdown before turn 11, give-backs, open-borders tech, capstones in the save, filter 10 alternatives, missions outside the active turn, API signatures) | test faults, fixed and re-run | bench |

## Round 8 installed - Part 2 (Stage 1.3 - 1.6; engine `rebuilt7g`; session locked: no pictures)

Scenarios `S\crescendo_p2.py` (destinies, modes destiny / garden / reload), `S\crescendo_r8save.py` mode rule8 (the
Hall of the Ages in a copy of the player's save), `S\crescendo_p2f.py` (Great Filters), `S\crescendo_p2k.py` (new
kinds); keys P2D, P2G, P2R8, P2D2, P2LD, P2F, P2K in `R8T\go.ps1`. (0) the catalogue's help dump = run `dump8`
(17:25-17:29, clean, reported in Part 1's turn).

### Run r8p2_dest (17:37-17:49, C2C_Sol Duel, Mastery on, 55 turns of AI play): the destinies by the REAL pulse

Turn 1 by script: every station that is BUILT (6) into the capital, then every marker's condition: 4 Departure Halls,
20 capstones, 52 World Wonders over 13 eras, open borders with the other team, the General Assembly of Sol, 3
Terraformed worlds, all 25 Martian land plots green and owned; a second player joined to player 0's team.
* The pulse granted, one NEW marker per turn and to BOTH team members each time: Fleet Away t2, First Speaker t3,
  Living Worlds t4, Green Mars t5 (its scan turn), Crafts t6, Wonders t7, Landfall t42 (= Fleet Away + 40 x 100%).
* No finale buildable before the stations, none with the built stations only (OK x2).
* Rule a: the Fleet Away marker taken from the capital in t3 was back in t4; the capital destroyed in t12 (palace moved
  first): all 8 tracked buildings back in the new capital in t13 (OK).
* Epilogues: Garden finale t5 -> its Epilogue t6 with the Gardeners' Covenant; Chronicle finale t7 -> Epilogue t8 with
  Possession for All Time; each once (OK). Swarm: Coordinator given in t20 -> round 1's three-choice event t21, the DS
  Epilogue t26 (5 x 100% turns later, never the same turn) (OK). Mastery on: nobody won in 55 turns (OK). PythonErr empty.
* FAILs of this run, all TEST faults (fixed for r8p2_dest2): (1) "Garden finale buildable in NO city": the finales'
  `ConstructCondition` is population GREATER than 40, the test capital had exactly 40 (the Chronicle finale WAS
  buildable in the two cities above 40); (2) "countdown -1" read the turn after the finale: `CvGame::testVictory` runs
  only after SpeedPercent / 10 elapsed turns (`CvGame.cpp` 7436), so the first read must come after turn 10; (3) RULE8
  and five MARKER "granted twice": the give-backs after the capital's destruction were counted as new grants (they
  are rule a); (4) Charter and Open Skies never granted: the test destroyed the capital that held the Assembly in t12
  (vote source inactive after it; only Customs Union had passed). r8p2_dest2 destroys the capital only in t47.

### Run r8p2_dest2 (18:21-18:27, the same with the test faults fixed: capital 50 citizens, capital destroyed in t47, give-backs told apart, countdown read every turn, peace / open borders restored every turn, the Assembly logged; 57 turns)

23 OK / 7 FAIL. Held: the same grants (Fleet Away t2, Speaker t3, Living Worlds t4, Green Mars t5, Crafts t6, Wonders t7,
Landfall t42), **each exactly once, one new marker per team per turn (RULE8 OK), both members** (TEAM OK); rule a both
ways (marker t3 -> back t5; capital destroyed t47 -> all 11 tracked buildings back t48, OK); **three finales (Garden t5,
Chronicle t7, Voyage t42): the victory's countdown 0 from game turn 11 (Garden, Chronicle) and 43 (Voyage), nobody won
in 57 turns (Mastery on)**; three Epilogues once each with their rewards (Long Conversation, Gardeners' Covenant,
Possession for All Time); Swarm t20 -> t21 / t26 again; PythonErr empty. The game saved in t30 for P16 (`r8saves\p2_dest`).
FAILs:
* FINALE Garden (t5) and Voyage (t42) "buildable in NO city", and TEAM x3 "the mate can build the finale: NO city" -
  under investigation in r8p2_reload (diagnosis per city). Known so far (DLL source): the finales are World Wonders
  and `CvCity::isWorldWondersMaxed` (culture level's MaxWorldWonders, `CvCity.cpp` 2134-2154) - the test capital held
  52 World Wonders, so it can build none (TEST fault); `PrereqAmountBuildings` counts the PLAYER's own buildings
  (`CvPlayer.cpp` 6851-6862) and the built stations are national (iMaxPlayerInstances 1), so the mate must build its
  own Institute / Hall / Cartography ... before it can build a finale - the test gave it none (TEST fault; the probe
  P14 "the second can build the finale" holds only after that); the Voyage finale is space-only (Cislunar / Solar
  System). Why neither space city could build the Voyage finale in t42: pending.
* MARKER Charter, MARKER Open Skies: never granted. Open Skies: the script's `signOpenBorders` never took (OB restored
  "every turn" = never signed: the other team lacks the open-borders trading technology) - TEST fault. Charter: the
  AI passed 2 of the 6 articles in 45 turns (Customs Union t9, Nuclear-Free t15; First Speaker t3, re-elected t27)
  and **no Python call can propose or cast a vote** (CyGame has getters only; CyMessageControl has no election
  sender) - the Charter, the Concord finale, its Epilogue and the forced Commons civic are NOT testable by script.
  Assembly: vote source active t2 with members 0, 1, 2; inactive after its city fell (t48); no vote ended the game.

### Run r8p2_dest3 (18:45-18:51, World Wonders in a city of their own, the mate with its own built stations and a space city, the other team given Writing so that open borders can be signed; 57 turns)

**28 OK / 2 FAIL.** All of r8p2_dest2 held again, and now also: **Open Skies granted t6** (after Green Mars t5, before
Crafts t7 and Wonders t8 - rule 8), **every finale buildable where it should be** (Garden in Rome t5; Voyage in Ostia and
Signia t42) and **rule b / P14: the mate, with its own built stations, can build all three finales** (Tigranakert,
Artashat) - TEAM 4/4. Three finales, countdowns 0 from t11 / t11 / t43, nobody won, Epilogues once, Swarm, rule a, P13.
* FAIL FINALE Chronicle t8 "buildable in NO city" (also r8p2_dest2's Voyage t42): ENGINE behaviour, not content - the
  per-city diagnosis shows Rome and Signia buildable "ignoring cost" but not "as played", and the player-level answer
  False: `CvPlayer::canConstruct` caches its default-parameter answer per building (`CvPlayer.cpp` 6684-6702);
  `changeBuildingCount` clears only the cache of the building whose count changed (13895), so a finale cached as
  "no" earlier in the turn stays "no" until `doUpdateCacheOnTurn` (24008) at the next turn. Effect in play: **the
  finale appears in the build list one turn after its last marker** (in the reload of t30 both space cities could
  build the Voyage finale). Optional remedy for DA (owner's call): after a grant, clear the player's cache - Python
  has no direct call for it.
* FAIL MARKER Charter: as above (votes cannot be cast by script; the AI passed Nuclear-Free only, t9).

### Run r8p2_garden (17:46-17:53, Mastery OFF: `VictoryConditions=111111111011111`)

Garden road only: Living Worlds t3, Green Mars t5, finale built t5 -> **the game ended in game turn 11 with
VICTORY_HZ_GARDEN for team 0** (the first turn testVictory runs) (OK). The FINALE-buildable FAIL = test fault (1).

### Run r8p2_filters (18:27-18:36, C2C_Sol Duel, 35 turns): the Great Filters with the REAL Python

6 OK / 1 FAIL (test fault). Player 0 (AI, Atomic era): **the offer came once (t1) and was accepted** (the AI never
declines: decline is human-only); **its first warning came t27 = 26 turns after the offer** (FILTER_GAP 25 from the turn
the pulse recorded the answer; the trial is due 10 turns later, after the 35 watched turns). Three added players: U
(accepted, unprepared - the filters' technology alternatives taken away -, no gold), P (accepted, given every
technology alternative), D (declined). In t2 every one of the twelve trials was fired by script (record set as if
warned 10 turns ago, `CyPlayer.trigger`, the trial's own PythonCanDo decides): **U took "endure it" in all 12, population
+0 each time; P took "we were ready" in 11 and got the filter's lesson building (Hotline, Surveillance, Grid, Circuit
Breakers, Debris, Biosafety, Tipping, Asteroid, Off Switch, Broadcast, Last Term)**; every trial recorded by
hzFilterRecord. FAIL "P endured filter 10" = test fault: Blowout has no technology alternative (only buildings and
Preparedness 300), so P was not prepared for it. **D: nothing of the Filters ever fired in 35 turns, not even when
all 12 warnings and trials were triggered by script.** No AI chose the "price" answer (U had no gold, P was ready).
PythonErr empty.

### Runs r8p2_kinds / r8p2_kinds2 (18:36-18:42, 19:18-19:24, C2C_Sol Duel, 13 turns): one of each new kind

The first run had scenario faults only (API signatures, city lookup); results of r8p2_kinds2, **11 OK / 7 FAIL**:
* OK: **a capstone's tradition promotion** (Arena capstone in the capital: a Warlord trained there through the queue has
  PROMOTION_HZ_TRADITION_ARENA, one trained elsewhere has not); **a JA project** (all 14 creatable with every
  technology; Astronomical Diaries completed through the queue, count 0 -> 1); **the three specialists** assignable
  (slots from Cuju Field / Police Radio Room / Legation; a Warden adds +1 production at once); **Preparedness P5b**
  (Lifeboat Moorings only in the Cislunar city, Bulkhead Compartments only in Inner Solar System, District Air
  Reserves only on Mars, none on Earth), **its levels** (Earth city set to 350 / -1000 / 0 / 150 / 700 / 1200 / 2500
  / -200 -> Prepared / Exposed / none / Watchful / Prepared / Resilient / Unshakable / none; space city of 340
  citizens: the same good levels and never a negative one), **P8** (one Warden: change per turn +2); **a new route**
  (Hop Network built by a Martian worker in 1 turn); the corporation **founded** by its HQ; PythonErr empty.
* FAIL, all with a test cause: unit moves, promotions, religion and corporation spread and the espionage missions
  did nothing - **a mission is refused while its owner's turn is not active** (`CvSelectionGroup::startMission`,
  `CvSelectionGroup.cpp` 1224) and the scenario pushed them in BeginGameTurn; the improvement order picked an older
  round's build on the route's plot; two space cities went over to a new player (Revolution; test cities of 340
  citizens built from nothing) and took the corporation's target with them.
* Found: **the 24 culture unit combats `UNITCOMBAT_HZ_CULTURE_*` (batch WC) are carried by NO unit type** (neither main
  nor sub-combat; the six `UNITCOMBAT_HZ_SPACE_*` are carried by 7-70 types each) - for WC to confirm whether that
  is intended. Upgrade by command works (Cislunar Infantry -> Swarm Guardian); the space hull / escort / capital /
  carrier / civil types cannot be trained in the bare test cities (missing yards; the upgrade-hiding rule).
* Corporation costs, from the DLL source (to compare with `ENGINE_FACTS_R8_FAITH.md` 4.2): a city with a corporation
  pays TWO charges - the city maintenance part `calculateCorporationMaintenanceTimes100` x (17 + pop) / 18 (the
  facts doc's formula) AND the player's "corporate maintenance" `CvCity::calcCorporateMaintenance` (`CvCity.cpp`
  21539-21584, summed by `CvPlayer::getCorporateMaintenance`, expense line `CvPlayer.cpp` 8069) = the same base x
  population / the game's AVERAGE city population - **the facts doc misses the second one**; at 340 citizens in a game
  whose cities average 20 it is 17 x the base.

### Run r8p2_reload (18:40-18:45): the turn-30 save of r8p2_dest2 loaded (P16, diagnosis)

* P16: the SdToolKit record after load has the same length (810 characters) as the one written before the save
  (`r8saves\p2_record.txt`) and the same entries in the part the log shows, in another order (a dictionary after
  unpickling) - holds by eye; the data comparison of r8p2_reload2 did not run (the game did not load the save, see
  Status). selfCheck 0, PythonErr empty. The record also shows the pulse's pacing: filter 8 warned in t27 for both
  team members.
* Diagnosis of the finales: Rome (capital) held **57 World Wonders of 14 allowed** at its culture level (Monumental)
  -> no finale possible there (test fault, see above). With the Voyage's last marker given: **Ostia (Inner Solar
  System, 162 citizens) and Signia (Cislunar, 182) CAN build the Voyage finale**; Circeii (green Mars) and Velitrae
  (Earth) cannot (the Voyage finale is Cislunar / Solar System only). The mate's new space city (45 citizens, its own
  Cartography + Precursors, markers Fleet Away + Landfall): CANNOT build it - and in r8p2_dest2 in t42 no city could,
  although Ostia and Signia can in this save. Re-check with a finer diagnosis (city / visible / ignoring cost /
  player level) in r8p2_dest3 and r8p2_reload2.

### Run r8p2_rule8 (17:53-18:21, fresh copy of the player's save, 8 turns of AI play): the Hall of the Ages (DA 8b)

At load (game turn 3310) the Hall of the Ages into the capital (Washington D.C.). The load checks of Part 1 all held
again (nothing of round 8 owned, the three default civics on all 12 players, 15 victories valid, selfCheck 0). The pulse
granted **The Wonders Kept in game turn 3315** (player 0's first fifth turn; `HzCrescendo: BUILDING_HZ_CHRONICLE_WONDERS
granted to player 0 (turn 3315)` = the only HzCrescendo line in PythonDbg.log) and **no Crafts** - FAIL of the probe as
written, but a TEST fault: The Crafts Remembered needs 20 round-7/8 capstones and the player's game has fewer (the probe
assumed it had them). Rule 8 itself is proven in r8p2_dest (Green Mars t5, Crafts t6, Wonders t7 - three due on t5).
Re-run r8p2_rule8b tops the capstones up to 20 at load, so that Crafts and Wonders fall due on the same fifth turn.
Turns took 115-337 s (whole round, 12 players, 189 cities; PC busy with other work at 69-97 %).

### Run r8p2_rule8b (18:51-19:18, fresh copy; the player owned 0 round-7 and 0 round-8 capstones, 20 round-8 ones given)

**12 OK / 0 FAIL. DA probe 8b holds in the player's save: The Crafts Remembered granted ALONE in game turn 3315 (player
0's fifth turn), The Wonders Kept in 3316; one event each (`EVENT_HZ_DK_CRAFTS_2`, `EVENT_HZ_DK_WONDERS_2`), no second
line** (PythonDbg: exactly the two `HzCrescendo: ... granted` lines). Again: load checks, Old Books once per player and
never a founding technology, the Filters offer answered at most once (player 0 accepted), PythonErr empty. Player 0
researched TECH_HZ_BON and TECH_HZ_THE_DREAMING itself during these 6 turns.

## Round 8 installed - Part 1 (load proof, Stage 1.1, 1.2, 1.7)

Tools: `S\crescendo_p1.py` (modes check / v60 / vpic), `S\crescendo_r8save.py` (the player's save: modes ai / human),
`R8T\r8_counts.py` (the validator's totals of the installed game: `hz_validate_r8.live_by_type` per kind = core +
switched-on modules, and every Type the 56 round-8 staging folders define - `out\r8p1_ref\kinds_expected.tsv`,
`r8_types.tsv`), `R8T\r8_offline.py t1 | logs <run>`; keys P1A P1V P1PIC P1SA P1SH in `R8T\go.ps1`.

**(a) Load proof - run `r8p1_a` (16:05-16:10), a new game, C2C_Sol Duel: the game loads, no message box, 25 OK / 0
FAIL in the game, 11 OK / 0 FAIL offline.**

    python -u bench.py run r8p1_a turns=5 timeout=2400 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\crescendo_p1.py" ctl:scn_mode=check "ctl:scn_ref=B\out\r8p1_ref"
    python R8T\r8_offline.py logs r8p1_a ; python R8T\r8_offline.py t1 r8p1_a

* Logs: `xml.log` 1,550 read / load lines (284 of them round-8 files), none FAILED; `Xml_MissingTypes.log` NOT written in
  this run (the copy is the left-over of 2026-11-14 17:37); `PythonErr.log` empty; `resmgr.log` empty.
* Counts: **28 of 28 kinds equal the validator's totals** of the installed XML: Victory 15, Property 8, Specialist 42,
  VoteSource 4, Religion 35, Route 24, UnitCombat 1,098, PromotionLine 354, Corporation 31, EspionageMission 37,
  GameOption 95, Terrain 102, Promotion 1,304, Project 64, Vote 37, Improvement 290, Build 330, Feature 147, Building
  6,814, Unit 2,235, Event 2,290, EventTrigger 974, Bonus 950, Civic 301, CivicOption 18, Mission 176, Heritage 119, Tech
  1,260 (Spawn, Outcome and RouteModel have no `getNum...` for Python). **Every one of the 1,970 Types the round-8 batches
  define is in the engine.** `HzCrescendo.selfCheck()` = 0.
* Victories: 15; VICTORY_HZ_VOYAGE / GARDEN / CONCORD / CHRONICLE at indices 11-14 with 5 / 5 / 5 / 4 threshold buildings
  (the stations and the finale of each road); all 15 valid in a new game.
* Defaults: every living player (8, NPC included) holds Blood Feud (Justice), Isolation (Foreign Affairs) and
  **Endurance in the new category Purpose** (option 17, civic 287).

**(b) Stage 1.1 - the tree (same run).** Offline against the installed files and the weave: 1,260 technologies (944 core
+ 316 of the pack); the installed module tech file is byte for byte the weave's emit (09:37) and `TECH_PLAN_R8.tsv` is
the plan it read; **the engine = the installed files** (cell, era, cost, disabled flag, OR and AND list of all 1,260, indices
in file order: 0 differences) and **= the weave** (944 core technologies from the original core file + `core_patch_techs.json`:
681 moved, 259 lists changed; 316 from the plan, 175 of them round 8's: 0 differences); 1,140 enabled cells in columns 1-164,
none shared. Reachability: a test civilization (Armenia, added) gave itself everything `canResearch(t, True, False)`
allowed - **1,140 of 1,140 enabled technologies in 141 rounds**, every one after its AND prerequisites and after one OR
prerequisite (0 violations); the capstone became researchable in round 141. **The six founding technologies** (The
Dreaming, Bon, Manichaeism, Mithraism, Spiritism, Gaianism - rounds 14, 29, 38, 41, 75, 99), researched first with
`bFirst`, **each founded its religion with the holy city in the test civilization's city; no technology requires any of
them.**

**(c) Stage 1.2 - victories.** Run `r8p1_v60` (16:10-16:16, C2C_Sol Duel, Rome and Scandinavia, AI play, all 15
victories enabled): **nobody won** - at each of the 60 BeginGameTurn events 0-59 no winner, game state ON, no victory
event, no running countdown (59 whole turns, far past turn 11); 8 OK / 0 FAIL; PythonErr.log empty. Picture run
`r8p1_vpic` (16:16-16:23, session unlocked, `wake` + `front`, Chrome in front before and after): **the victory screen,
Mastery table, shows the block "Destinies"** - The Voyage "0 of 5 stations" with Institute of Stellar Cartography,
Precursor Probe Program, The Fleet Is Away, Word of Landfall, Beacon of the Daughter Worlds; The Garden (Institute of
Planetary Ecology, The Great Restoration, The Greening of Mars, Three Living Worlds, The Garden of Worlds); The Concord
(School of Interplanetary Envoys, First Speaker of Sol, The Charter of Sol, Open Skies, The Concord of Sol); the
Chronicle and the Dyson Swarm below the fold (`HzCrescendo.destinyRows` gave 25 rows); no Python error
(`out\r8p1_vpic\shots\victory_screen.png`).

**(d) Stage 1.7 - the player's save, two fresh copies (`bench\r8saves\p_p1sa`, `p_p1sh`, checked byte-identical to the
original).**

    python -u ab.py r8p1_sa <copy> turns=13 ctl:scenario=S\crescendo_r8save.py ctl:scn_mode=ai ctl:scn_turns=10 "ctl:scn_ref=B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=10800
    python -u ab.py r8p1_sh <copy> turns=4 ctl:killhuman=0 ctl:scenario=S\crescendo_r8save.py ctl:scn_mode=human ctl:scn_wait=15 "ctl:scn_savefile=<r8saves>\pop_r8.CivBeyondSwordSave" "ctl:scn_ref=B\out\r8p1_ref" "stop=^R8 SAVE DONE" maxwait=5400
    python R8T\savepopups.py bench\r8saves\pop_r8.CivBeyondSwordSave

* **At load (both copies):** the save loads (no message box); every living player (12, NPC included) holds Endurance
  (Purpose), Blood Feud and Isolation; **nothing of round 8 is owned** (175 technologies, 570 buildings, 182 units, 29
  projects, 47 civics besides Endurance, 6 religions, 8 corporations - none); all 15 victories valid (the save holds 10
  switches, E1 adds the rest), Mastery on; `selfCheck()` 0.
* **Copy A, the AI answers (`r8p1_sa`, 16:23-17:01, player 0 on AI autoplay without its units, 10 game turns).** The
  books: each of the six players entered them exactly once - the five AIs in the loaded turn 3310 (5, 7, 7, 3, 13
  technologies), player 0 at the start of 3311 (**92 technologies**); no founding technology was in anybody's books
  (`booksReport` at load). The Filters offer: player 0 accepted once (3311, BUILDING_HZ_FILTERS_ACCEPTED); the AIs are
  not in the Atomic era (no offer). 10 turns of autoplay: `PythonErr.log` empty, `Xml_MissingTypes.log` not written,
  `xml.log` clean, `resmgr.log` only lines the game without round 8 writes too.
* **Copy B, the human seat (`r8p1_sh`, 17:01-17:19, units kept, as baseline d).** **Human first:** while player 0 (human
  from the AI turns of 3310 on) had not chosen, no AI entered its books (3310 and 3311). **First-turn popups: 29**
  (baseline d: 30) - 1 recalculation question + 28 events: the 26 of baseline d (Spirit of the Age, Great Survey, four
  firsts, six saga starts, twelve world races, round 7's Old Books, Prospectors) **plus EVENTTRIGGER_HZ_DA_OLD_BOOKS_2 and
  EVENTTRIGGER_HZ_DF_OFFER, once each**; baseline d's tech splash / civic change / choose-tech popups are absent only
  because no research finished in 3311 this time. **The human's accept** - emulated by calling the first choice's own
  callback `HzCrescendo.doOldBooks` for player 0 (Python cannot press a popup button): **98 technologies entered in 24.0 s
  (team 0: 708 -> 806), all of round 8, none announced, 0 splash screens, none of the six founders.** Then the AIs took
  their books in 3311, after the human. The second choices (defer the books, decline the Filters) exist for humans only
  (`PythonCanDo`) and cannot be pressed unattended; for the human they stand unanswered in the popup queue.
* **"169 technologies":** 169 is the POOL (175 round-8 technologies minus the six founders). `booksReport` at load gives
  player 0 **97** (98 at the emulated grant): 21 of the pool are of the Stellar era (only for a player in that era) and 51
  hang below technologies the team does not own - mostly round-7 technologies that round 7's own Old Books (offered in
  the same turn) enters, e.g. Fresco Painting lacks Lime Mortar and Dyeing, Historiography Geography, Mineral Acids
  Distillation; the list is in `out\r8p1_sh\bench.log` ("does NOT get now"). In copy B the AI, once at the controls
  (3312), took both volumes and then entered 21 more of round 8.
* **Turn time** against baseline c (same procedure: AI seat, player 0's units removed): whole game turns **318 / 186 /
  187 s** for 3310-3312 (baseline 237 / 151 / 170 s); player 0's own turn 69.5 s at 3311 (the grant of 92; baseline 39.3 s
  with round 7's grant), 19.6 / 27.7 s after (baseline 11.4 / 28.1 s); later turns 172-333 s, player 0 104 s and 71 s at
  3314 / 3315. The PC was busier than for the baseline (93 against 76 percent): about +10 to +35 percent, not a clean
  comparison. Game memory 1.35 GB private, 3.0 GB virtual (32-bit process).

**FAIL lines of Part 1 (all test faults; the checks are corrected for Parts 2 / 3):**

| run | line | verdict |
|---|---|---|
| `r8p1_sa` | `R8 FAIL BOOKS the six founding technologies were not granted (nobody owns one): [(0, THE_DREAMING), (0, BON)]` | test fault: player 0's AI RESEARCHED them (BBAI.log: "Non-beeline tech choice is The Dreaming"); the check now looks at what each grant entered (`doOldBooks` wrapped) |
| `r8p1_sh` | `R8 FAIL BOOKS nobody entered the books twice: ... (0, 98) ... (0, 21)` | test fault: the emulated accept cannot record the human's choice, so when the AI took player 0's seat (3312) its trigger came again and the AI entered 21 more (newly grantable after round 7's books) |
| `r8p1_sh` | `R8 FAIL BOOKS ... founding technologies ...: [(3, THE_DREAMING)]` | test fault: player 3 researched it (as above) |
| `r8p1_sa`, `r8p1_sh` (offline) | `R8 FAIL LOG resmgr.log ...` | test fault: textures the game without round 8 misses too (Grain_Elevator, Laborer_A, RRT_Env_map ... - all in the Stage 0 runs on the same save); the check now takes every Stage 0 run's resmgr lines as the baseline |
| `r8p1_v60` (offline) | 16 resmgr lines not in any Stage 0 run: axeman, berseker, heavyaxe, horns, lotr_shield, Mongol_Swordsman, wcape textures | not round 8: Scandinavia's base units on that map (no Stage 0 game had them on screen); no round-8 art define names those models |

**The catalogue's help dump (Stage 2.1's last item, on r8-catalog's request) - run `dump8` (17:24-17:29), a new game,
Duel, the hook's dump + `HZ\catalog\dump_r8.py` (reads infos and help texts only):**

    python bench.py run dump8 turns=2 timeout=900 autorun=1 quickstart=1 WorldSize=WORLDSIZE_DUEL "ctl:dump=HZ\catalog\help_dump.tsv" "ctl:scenario=HZ\catalog\dump_r8.py"

Hook: building 1,346, unit 226, project 39, bonus 58, leader 29, civ 20, feature 46 items, 1,033 symbols, 0 errors.
Catalogue scenario: tech 316, civic 118, promotion 101, unitcombat 30, religion 6, corporation 8, specialist 3,
improvement 29, route 3, heritage 6 - **0 help texts with a raw TXT_KEY**, 31 corporation symbols, 0 errors;
`PythonErr.log` empty. Files: `catalog\help_dump.tsv` (1,150,025 bytes), `catalog\help_dump_more.tsv` (138,346 bytes).

## Status of Stage 0 (2026-11-15 15:40): DONE. Engine then `rebuilt6`; nothing of round 8 installed then

* 47 game runs (09:13-15:35; `B\out\r8s0_*`, `r8b_*`, `r8t_*`; `r8b_units` twice - the first launch died in the
  disk incident; the last six are the F0 picture runs): **196 R8 OK / 4 R8 FAIL lines; all 4 FAILs are test faults** (table at the end of
  Stage 0); PythonErr.log empty and 0 HOOKERROR in every run. Bench clean (`dirty False`), no game running,
  UserSettings identical to the snapshot of 09:12, the player's Saves folder unchanged in every run ("0 new / 0 changed
  / 0 missing" apart from the engine autosave and scratch file the harness restores).
* **Recommendation: install `rebuilt7g`.** E1, F1 and G1 work as designed and every state digest of rebuilt7 and
  rebuilt7g equals rebuilt6 (the player's game: load + one whole turn, save round trip; two fixed-seed AI games of 60
  and 50 turns). F0: the live religion / corporation signs are invisible today in the 2D interface (advisors, help
  texts, pedia) and visible with the right emblems with rebuilt7g - glyph-width test AND real pictures (the session was
  unlocked after 14:55); the city bar on the map shows them with both DLLs. Timing: no cost measurable on this busy PC.
* Baselines 4a-4d are in `B\out\r8base\` (below). Two incidents: the C: drive ran full at 11:43 (not the bench; one
  run's driver died, settings restored by hand, nothing lost) and one AI game vanished at +50 turns (the identical
  rerun went through) - see "Incident" and 4c.
* Background helpers stopped at the end (stop files `R8T\runs\boost.stop`, `loadlog.stop`, `guard.stop` stay; start
  them again with `python R8T\helper_restart.py boost|loadlog|guard`). The Steam client the bench started on
  2026-11-14 18:57 is still running (`python B\bench.py steamstop` closes it).

## Stage 0 - engine variants and baselines on today's game (round 7 installed, nothing of round 8)

Conditions: the Windows session was LOCKED until about 14:55 (`deskstate.py`: lock locked, logonui running), so F0
was first done script-side; the picture runs came after it was unlocked. Painters were rendering (python processes busy) during every run unless noted: timings
are indicative. The game ran at priority AboveNormal (`R8T\boost.ps1`, as in round 7).

The player's save: `Saves\single\jeffr March 21, AD-0895` (turn 3310, 161 cities; sha256 82a6a09cfa19c84e...), a
fresh copy per run (`go.ps1 Fresh`), never the original.

### Runs (commands: `R8T\go.ps1 <key>`; several keys in a row: `R8T\batch.ps1 -Keys a,b,c`, watched by `waitbatch.py`)

| key | run | DLL | save | what | result |
|---|---|---|---|---|---|
| (R0, first try) | `r8s0_r0` | rebuilt6 | copy of the player's save | as R0 + a save written AT LOAD (`ctl:savetest`) that the run then played on | the game VANISHED ~10 s after the load (no crash report, no log line); the save it wrote (`V\s10`) is fine - see "Harness findings" |
| R0 | `r8s0_r0b` | rebuilt6 | copy of the player's save | E1-1, F0 + glyph sweep, after player 0's turn: Coordinator (E1C), F1 | 11 OK / 0 FAIL |
| V1 | `r8s0_v1` | rebuilt6 | S10 = the same game saved at load today by rebuilt6 (10 victory switches) | as R0 | 11 OK / 0 FAIL; digests = R0 (18 lines, 378 city rows): S10 is the player's game |

    python -u ab.py r8s0_r0b <copy> dll=rebuilt6 ctl:fingerprint=2 ctl:scenario=S\crescendo_s0.py ctl:scn_mode=e1 ctl:scn_after=1 ctl:scn_sweep=1 ctl:scn_dll=rebuilt6 ctl:scn_savevic=10 "stop=^R8 S0 DONE" maxwait=1800
    python R8T\fpcmp.py fp r8s0_r0b r8s0_v1        -> PASS (18 / 18 digest lines up to "FP t3311 player=0", 378 / 378 city rows)

| MK11 | `r8s0_mk11` | rebuilt7 | S10 | writes S11 at load, run ends at the save | `save_victories.py V\s11`: **11 switches, all ON** (E1-3) |
| V2 | `r8s0_v2` | rebuilt7 | S10 | as R0 | 10 OK / 1 FAIL (E1C, test fault - see E1); digests = V1 |
| V3 | `r8s0_v3` | rebuilt7g | S10 | as R0 + glyph widths | 10 OK / 1 FAIL (E1C, the same); digests = V1 |

| V4 | `r8s0_v4` | rebuilt6 | S11 (11 switches, written by rebuilt7) | E1 read-only, digests to `FP t3311 player=0` | 6 OK / 0 FAIL; Dyson Swarm valid - E1-4: rebuilt6 reads the longer array |
| V5 | `r8s0_v5` | rebuilt7 | S11 | the same | 6 OK / 0 FAIL; digests = V4 |
| V6 | `r8s0_v6` | rebuilt7g | S11 | the same | 6 OK / 0 FAIL; digests = V4 |
| MK11B / MK11C | `r8s0_mk11b` / `_mk11c` | rebuilt7 / rebuilt7g | S11 | write S11b / S11c at load (11 switches each) | saved |
| V7 / V8 | `r8s0_v7` / `_v8` | rebuilt6 | S11b / S11c | round trip: what the variants wrote, read by rebuilt6 | 6 OK / 0 FAIL each; digests = V4 |

### Item 2 - the engine variants rebuilt7 (E1 + F1) and rebuilt7g (+ G1)

**E1 (victories added after a save was made).** The player's save holds 10 victory switches (all ON); the XML has 11.

| test | run | result |
|---|---|---|
| E1-1 rebuilt6, player's save | `r8s0_r0b`, `r8s0_v1` | 0-9 ON, **10 DYSON_SWARM off** (the defect); Mastery (index 9) ON |
| E1-2 rebuilt7 / rebuilt7g, same game | `r8s0_v2` / `r8s0_v3` | all 11 ON; the ten old ones unchanged; Mastery ON |
| E1-3 rebuilt7 saves it | `r8s0_mk11` -> `S11` | `save_victories.py`: count 11, all ON (S11b / S11c of the variants: 11 too) |
| E1-4 rebuilt6 loads that save | `r8s0_v4` | all 11 ON (format unchanged) |
| E1-6 verify, save step on S11 (E1 a no-op there) | V4 / V5 / V6 | **rebuilt7 = rebuilt6, rebuilt7g = rebuilt6**: 18 / 18 digest lines (load digests of all 12 players, every player's turn 3310, player 0's turn 3311), 378 / 378 city rows (every building owned / active / buildable in all 189 cities) |
| E1-6 round trip | MK11B + V7, MK11C + V8 | the save rebuilt7 / rebuilt7g wrote, loaded by rebuilt6 = V4 (18 / 378) |
| E1-6 on S10 (10 switches: E1 extends them) | V1 / V2 / V3 | **identical** too (V1 = V2 = V3 = V4 = R0): over the load and one whole game turn the extra valid victory changes no digest - there was no E1 difference to explain (the "switched off by script" comparison is not possible, see Harness findings; S11 serves instead: rebuilt6 with the victory ON (V4) = rebuilt7 extending it (V2)) |

| E1-6 det1 (new game, Classical start, Standard, 60 turns, fixed seeds; per-turn digest of all cities) | `r8s0_d1r6` / `_d1r7` / `_d1r7g` | **60 / 60 turn lines identical** for rebuilt7 and rebuilt7g against rebuilt6 |
| E1-6 det2 (Industrial start, seeds 777 / 31337, 50 turns) | `r8s0_d2r6` / `_d2r7` / `_d2r7g` | **50 / 50 turn lines identical** for rebuilt7 and rebuilt7g |
| E1C rebuilt6, S10, every condition of the Dyson Swarm Coordinator given by script (TECH_KARDASHEV_ASCENSION, a Matrioshka Brain, 5 McKendree Cylinders, a Dyson Sphere in every city) | `r8s0_e1r6` | buildable in none of the 161 cities, not even "visible"; ALSO not in a test city of 120 citizens with a Dyson Sphere on TERRAIN_INNER_SOLAR_SYSTEM (0, 88) - the victory switch blocks it (CvPlayer.cpp 6834-6840) |

| E1 long: rebuilt7, a fresh copy of the player's save, AI autoplay for player 0 (its units removed in memory, `killhuman=1`) | `r8s0_l1` (34 min) | Dyson Swarm valid, Mastery ON, the ten old ON every turn; **no winner, game state ON, no victory event, no running countdown** at each of the 10 BeginGameTurn events 3310-3319 (the hook delivers one for the loaded turn 3310 too, so that is the rest of the loaded turn + 9 whole game turns; 175-310 s per game turn on the busy PC) |
| E1C rebuilt7, same run, conditions given as above | `r8s0_l1` | player 0's cities: nowhere (map category); the test city on solar-system terrain: **"visible" True** (rebuilt6: False - the victory gate is open) but not buildable: a new city's culture level allows no further world wonder (`CvCity::isWorldWondersMaxed`). Repeat with culture given: runs `r8s0_e1r7` / `r8s0_e1r6b` (below) |

| E1C with the test city given culture (50,000,000: culture level 17) | `r8s0_e1r7` (rebuilt7) / `r8s0_e1r6b` (rebuilt6), fresh copies of the player's save | **rebuilt7: the Coordinator is buildable there (canConstruct True)**; rebuilt6: not buildable, not even visible. E1 does what it should; nothing else in the city differs |

Note on the player's map: the Coordinator stands only on MAPCATEGORY_SOLAR_SYSTEM terrain (inner / outer solar
system, asteroid, gas giants and their moons, Kuiper belt). The player's 161 cities stand on Earth, cislunar, lunar,
Martian and Venus terrain - none of them can ever hold it; the map does have such plots (a test city was founded on
one). Players who want the Dyson Swarm victory in that game need a city out there.
| E1-5 new game, rebuilt7 / rebuilt7g | the det runs | all 11 victories ON, as with rebuilt6 |

    python -u bench.py run r8s0_d1r7 timeout=1800 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=60 Era=C2C_ERA_CLASSICAL ctl:scenario=S\crescendo_s0.py ctl:scn_mode=e1 ctl:scn_dll=rebuilt7 ctl:scn_savevic=11
    python R8T\fpcmp.py det r8s0_d1r6 r8s0_d1r7      -> PASS 60 / 60 turn lines

`fpcmp.py fp` was checked first on the round-1 runs (`ref_fp` = `ver_rebuilt2_fp` / `ver_rebuilt5_fp`: PASS, as
verify_dll found then; `ref_det1` vs `ref_det2`: DIFFERENT). Reference DLL here is rebuilt6, not "original":
`verify_dll.py` always compares with the ORIGINAL DLL and its cached run `bench\out\ref_fp` (made 2026-11-11 with the
content of rounds 1-2), and the original DLL cannot load today's XML (it does not know AUTOMATE_PERFORM, dllswap
warns). rebuilt6 itself is the installed, state-identical successor of the original (rounds 1-5 verified, round 6
human-only). Interface: `pecompare.py rebuilt6 -> rebuilt7 / rebuilt7g`: "compatible at the interface level".

**F1 (food of a megacity; Washington D.C., food box 0, same city state in every run).**

| DLL | 1,000 citizens: foodConsumption / foodDifference | 1,100 citizens: foodConsumption / foodDifference |
|---|---|---|
| rebuilt6 (`r8s0_r0b`, `_v1`) | 203,846 / -199,475 | **-183,215 / +187,659** (overflow: the city "feeds itself") |
| rebuilt7 (`r8s0_v2`) | 203,846 / -199,475 | 246,281 / -241,837 |
| rebuilt7g (`r8s0_v3`) | 203,846 / -199,475 | 246,281 / -241,837 |

Equal below the overflow point; above it the eaten part is 245,960 (= 100 P x (360 + 20 P) / 10000) plus the health
term 321, exactly as NOTES_REBUILT7 3 computes; rebuilt6's -183,215 = -183,536 + 321.

### Item 1 - F0: religion and corporation font signs (script-side; the session is locked, no pictures)

`CyInterface().determineWidth(u"<font=2>" + unichr(code))` measures what the game's text engine would draw. It
discriminates: every real icon (gold 275, food 256, PROPERTY_CRIME 550, HAPPY_CHAR 625, wheat 694, the first round-7
resource cell 908) is 17 px, an unmapped code (0xE000, 0xFFF0, 60000) 0 px, the letter A 12 px. The sweep of every
code 240-1100 and 8440-8800 (`B\out\r8s0_r0\glyph_widths.tsv`): drawn 240-258, 275-278, 300-311, **325-540**,
550-565, 600-606, 625-657, 675-924; **nothing at all in 8440-8800**.

| | rebuilt6 (today; runs `r8s0_r0b`, `r8s0_v1`) | rebuilt7g (run `r8s0_v3`) |
|---|---|---|
| religion chars / holy city | 8550 + 2t / 8551 + 2t (Judaism 8550 ... Scientology 8606) | 325 + 2t / 326 + 2t (Judaism 325 ... Scientology 381 / 382) |
| corporation chars / HQ | 8650 + 2t / 8651 + 2t (... Ultimate Soldier 8694 / 8695) | 425 + 2t / 426 + 2t (... 469 / 470) |
| width of the religions' own codes | **0 px for all 29 (both codes)** - not drawn | **17 px for all 29** |
| width of the corporations' own codes | **0 px for all 23** - not drawn | **17 px for all 23** |
| cells 325-382 / 425-470 | 17 px (glyphs exist there) | the same cells, now used |
| unchanged classes (F1b) | yields 256-258, commerce 275-278, properties 550-554 / 562 / 564, HAPPY 625, bonuses 675-924 (wheat 694), 17 round-7 cells 908-924 | identical |

**Verdict F0: the live religion and corporation signs are invisible today** (the city bar, the religion advisor and
every help line that writes a religion or corporation character draw nothing for it), as ENGINE_FACTS_R8_FAITH 3.3
inferred; with rebuilt7g every one of them is drawn, and nothing else moves. Python's own hard-wired pedia codes
(8483-8485, 8850-8853) are 0 px too (separate, pre-existing Python problem, unchanged by any DLL).

**Pictures (15:00-15:10, the session was unlocked by then; `ctl:wake=1 ctl:front=1`, Chrome was in front before and
got the foreground back after each run).** `S\crescendo_f0pic.py`: a new game, one city of the human player with
Judaism (holy city), Christianity, Islam, Hinduism and the headquarters of CORPORATION_1 (Cereal Mills), 1600 x 900;
runs `r8s0_f0p_r6` / `r8s0_f0p_r7g`, pictures in `B\out\<run>\shots\`:

| picture | rebuilt6 | rebuilt7g |
|---|---|---|
| `f0_religion_advisor_*` (city table) | the four religion columns of the header and of Rome's row are EMPTY | header: Star of David, cross, crescent, Om; Rome's row: the same four, Judaism's with the small holy-city star - **the right emblem for each religion** |
| `f0_corporation_advisor_*` (city list) | "(capital star) Rome" - no corporation sign | "(capital star) (Cereal Mills' C with the HQ star) Rome" - the emblem of CORPORATION_1, as its button above |
| `f0_pedia_religion_building_*` (Ark of the Covenant) | "This building requires  in the city.", "Some features only function if  is your State ...", "... requires  to be your State ..." - the religion sign missing three times | the Star of David in all three places |
| resource and yield signs in the same pictures (F1b) | drawn | drawn, identical |

| `f0_citybar_close_*` (third pair of runs, 15:23-15:35: natural wonders and tribal villages within seven plots taken off the map first, and the religions given while the AI held the seat - the first two pairs had a natural-wonder discovery popup and "You have founded Islam" in front of the city) | Rome's bar: happy face, Star of David with the holy-city star, cross, crescent, Om, Cereal Mills' C, then "+45%" - **all drawn** | **the same, identical** |

So F0 and F1 of NOTES_REBUILT7 4 hold for the 2D interface (advisors, help texts, pedia): invisible today, visible
and correct with rebuilt7g. **Correction to ENGINE_FACTS_R8_FAITH 3.3:** the city bar on the map (the 3D billboard,
`CvGameTextMgr::buildCityBillboardIconString` 32400-32438, the same `getChar` / `getHolyCityChar` /
`getHeadquarterChar`) draws the religion and corporation signs correctly with BOTH DLLs - its text engine maps the
vanilla codes 8550+ and the codes 325+ alike; the city bar neither needs G1 nor is broken by it. Not tested: the small
2D font at a low resolution (`GameFont_75.tga`, F1c - the window was 1600 x 900 only). **Recommendation: install
`rebuilt7g`.**

### Item 4 - baselines for round 8 (rebuilt6, today's XML; files in `B\out\r8base\`)

**4a trainable units** - run `r8b_units` (11:57-12:05), `S\crescendo_units.py`:

    python -u bench.py run r8b_units turns=3 timeout=2400 quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_DUEL "ctl:scenario=S\crescendo_units.py" "ctl:scn_out=B\out\r8base"

New game; a test civilization AMERICA / LINCOLN (the player's civilization; player 2, added in a free slot), one city
(Washington D.C., (30, 3), coastal on a water body of 1,056 tiles, 50 citizens) given every building (6,145 given, 99
came free with others, 1 does not stay: BUILDING_SAFETY_MAXIMUM_SECURITY_PRISON), a free unit of every bonus (399 of
926 then count as connected - the rest are bonuses a city cannot hold that way), all 29 religions, every corporation
(7 of 23 stay; the others compete). Then for each of the **148 tech columns (1-149)** exactly the enabled technologies
with grid x <= column (the 3 starting techs taken away first; nothing handed out on top later; techs owned = techs
given in every column) and `CyCity.canTrain(u, False, False, False, False)` for all 2,053 units. Result: 32 units
trainable in column 1, 571 in the last; **1,404 units trainable in some column, 833 of them gone again by column 149**
(upgrade hiding, obsolescence). Files: `units_by_column.tsv` (column, techs given / owned, count, unit Types),
`units_span.tsv` (per unit: first / last column, columns, gaps, "gone from"), `tech_columns.tsv` (grid x / y, era,
disabled of every tech - round 8 moves columns, so Stage 2 should compare by unit and by the technologies owned, not by
column number alone), `units_setup.txt`. Limits of the method (the same in Stage 2): units that need a bonus in the
city's vicinity or a resource a city cannot hold as a free bonus never show; the city is on Earth (no space units).

**4b improvements** - run `r8b_impr` (12:05-13:03), `S\crescendo_save.py` mode `impr`:

    python -u ab.py r8b_impr <fresh copy> dll=rebuilt6 turns=22 ctl:killhuman=auto ctl:census=1 ctl:scenario=S\crescendo_save.py ctl:scn_mode=impr ctl:scn_turns=20 "ctl:scn_out=B\out\r8base" "stop=^R8 SAVE DONE" maxwait=14400

Player 0 on AI autoplay (kept on it every turn), its units removed in memory EXCEPT the automated ones (`killhuman=auto`;
census at load: 684 units, 105 automated - 102 of automation type 0, 1 of type 3, 2 of type 4 - all kept). 20
BeginGameTurn events 3310-3329 = the rest of the loaded turn + 19 whole game turns (the hook delivers one for the loaded
turn; the same procedure must be used in Stage 2). Player 0's plots 5,313 -> 5,338; improved 2,943 -> 2,964 (55 types);
with a route 3,135 -> 3,140. On the same plots (`R8T\impr_diff.py`, `out\r8base\improvements_transitions.txt`): 35
improvement changes - nothing -> Suburbs 12, nothing -> Hybrid Forest 7, **Tree Farm -> Vertical Farm 6**, Tree Farm ->
Wildlife Sanctuary 2, Tree Farm -> Modern Mine 1, Tree Farm -> Hybrid Forest 1, Hybrid Forest -> Modern Mine 1, Mine ->
Hybrid Forest 1, nothing -> Mountain Mine 1, Vertical Farm -> Fossil Dig Site 1, Modern Mine -> Hybrid Forest 1, Modern
Mine -> Shaft Mine 1; types with fewer plots at the end: Tree Farm 169 -> 159, Mine 28 -> 27. Routes: **Maglev ->
Vactrain 222**, Trail -> Vactrain 2, none -> Vactrain 2, Maglev -> Road 1, Path -> Road 1. So today's workers already
replace live improvements (tree farms) and upgrade routes in bulk: Stage 2 must judge round 8 plot by plot against
these transitions, not by "no type may lose a plot". Files: `plots_load.tsv`, `plots_end.tsv` (every plot of player 0:
terrain, feature, bonus, improvement, route), `improvements_by_turn.tsv` (count per type at load and each turn).
Turn times in this run (automated units moving, renders running): 126-264 s per game turn.

**4d first-turn popups** - run `r8b_pop` (13:03-13:07), `S\crescendo_save.py` mode `popups`, then offline:

    python -u ab.py r8b_pop <fresh copy> dll=rebuilt6 ctl:killhuman=0 ctl:scenario=S\crescendo_save.py ctl:scn_mode=popups ctl:scn_wait=15 "ctl:scn_savefile=V\pop_r6.CivBeyondSwordSave" "stop=^R8 SAVE DONE" maxwait=3600
    python R8T\savepopups.py V\pop_r6.CivBeyondSwordSave

The AI ends the loaded turn 3310 for player 0 (units kept); from the moment the first AI player starts its turn
processing, player 0 is human again (`setAIAutoPlay(0, 0)`), so everything the AI turns and player 0's turn 3311 bring
is queued as for the player; 15 s after player 0's turn processing the game is saved and the popups are read from the
save. **Player 0 holds 30 popups** after its first turn:
* 1 MODIFIER_RECALCULATION (the question at load),
* 1 tech splash (HZ_CARAVAN_TRADE, acquired in turn 3311), 1 CHANGECIVIC (option 8, civic 190), 1 CHOOSETECH,
* **26 EVENT popups, all of the pack**: EVENTTRIGGER_HZ_AGE_TRANSHUMAN, _GREAT_SURVEY, _FIRST_CISLUNAR_HABITAT,
  _FIRST_LUNAR_BASE, _FIRST_MARS_COLONY, _FIRST_VENUS_COLONY, the saga starts _SA_LIBRARY / _SA_STARS / _SA_FLIGHT /
  _SB_SILK / _SB_MAP / _SB_HEAL, twelve world races _SR_ROUND_LIBYA, _CITY_OF_A_MILLION, _THULE, _OPEN_OCEAN,
  _LONGITUDE, _AROUND_THE_WORLD, _SOUTH_POLE, _ORTEIG_PRIZE, _NORTH_POLE, _EVEREST, _CHESS_MACHINE, _ASTEROID, and
  _OLD_BOOKS, _PROSPECTORS (all triggered in turn 3311).

Before that, while the AI held the seat in the loaded turn, Python made 13 more popups for player 0 that the engine
drops for an AI seat (`CyPopupInfo.addPopup` wrapped): 11 tech splashes (team 0 received 11 technologies there - the
round-7 tech sharing of TAPESTRY_TESTS F1: HZ_RESEARCH_UNIVERSITIES ... HZ_TERRACE_FARMING, and the player's own
research ARTIFICIAL_PHOTOSYNTHESIS) and 2 wonder movies. A player who loads the save and plays that turn himself sees
those as well: **about 43 popups in all** (30 counted in the save + 13 dropped ones). `savepopups.py` resolves an
EVENT popup's triggered-data id to its trigger through the save's EventTriggeredData records and class map.

**4c turn time of the save** - run `r8b_time` (13:20-13:33), mode `time`, player 0 on AI autoplay without its units
(`killhuman=1`, as every ab.py timing), renders running (about 3 cores busy):

| game turn | whole turn (T line) | player 0's turn processing |
|---|---|---|
| 3310 (the loaded turn's rest + all other players) | 237.0 s | (3311:) 39.3 s - with the AI in the seat the Old Books grant runs here |
| 3311 | 151.2 s | (3312:) 11.4 s |
| 3312 | 169.9 s | (3313:) 28.1 s |

**4c AI game** - run `r8b_ai` (13:33-13:48), `S\crescendo_ai.py`:

    python -u bench.py run r8b_ai turns=62 timeout=7200 quickstart=1 Map=C2C_Sol WorldSize=WORLDSIZE_STANDARD Era=C2C_ERA_INDUSTRIAL "ctl:scenario=S\crescendo_ai.py" ctl:scn_turns=60 "ctl:scn_out=B\out\r8base"

The bench's fixed seeds give the leaders of round 7's Sol run `r7s8`: Rome / Hadrian, Scandinavia / Ragnar, Korea /
Wang Kon, Hittites / Puduhepa, Kongo / Mvemba a Nzinga, Mapuche / Lautaro, Japan / Meiji, Shawnee / Tecumseh; start
turn 740. **The game process vanished after game turn 790 (+50, 877 s)** - no message box, no Windows error report,
no log line (C2C.log / BBAI.log end in the turn processing of 791: flexible-difficulty checks, trade calculations of
player 0). Turn times up to then 16-22 s. The civics at +20 / +40 were taken but the tables were only written at the
end (fixed: written at every mark now). (Round 7's `r7s8`, Sol Standard from a CLASSICAL start, ran 150 turns.)

**Rerun `r8b_ai2` (14:26-14:40): 60 turns, complete.** The game is deterministic: its 51 turn lines up to 790 are
identical to `r8b_ai`'s, and it went on past 791 without trouble - so the vanishing of the first run was not caused
by the game state (an outside cause or a non-reproducible crash; the C: drive had 30 GB free then). The game's memory
grew slowly (private 1.19 -> 1.26 GB, virtual 2.85 -> 2.91 GB of the 32-bit address space over the last 15 turns).
Turn time: mean 8.80 s, median 8.91 s, max 16.6 s (60 turns, 528 s; `SUMMARY` line). Revolutions in 60 turns: Rome 1,
Scandinavia 4, Korea 4, Hittites 7, Kongo 9, Mapuche 2, Japan 2, Shawnee 1; turns in anarchy 0-5. Files:
`r8base\civics_at.tsv` (every civilization's civic in each of the 17 categories at +20 / +40 / +60),
`r8base\civic_changes.tsv` (every change with its turn). At +60: Monarchy 7 of 8, Feudal 8, Gold Standard 8,
Incentivized 8, Trade 6, Vassalage 5, Separation of Power 5; round-7 civics held: Settler Charters 6, Balance of Power
6, Inquisitorial Courts 6, Grain Dole 5, Sacred Language 3, Palace Economy 2, Mass Mobilization 2, Rag and Bone 2,
Vernacular / Treaty Diplomacy / Tribute / Written Codes / Jury Trial 1 each.

### Item 3 - timing: the player's turn, rebuilt6 against rebuilt7g (A / B / A / B)

`python ab.py r8t_<key> <fresh copy> dll=<variant>` (ab.py's standard: player 0's units removed in memory, stop at
"P 0 end"; player 0 is human again when its turn 3311 is processed, so no Old Books grant here); `R8T\timing.py`:

| run | DLL | P 0 end | AI players, loaded turn | load -> P 0 end | load on the PC |
|---|---|---|---|---|---|
| `r8t_t6a` | rebuilt6 | 4.36 s | 5.86 s | 24.5 s | 74 percent, renders on about 3 cores |
| `r8t_t7ga` | rebuilt7g | 4.87 s | 5.71 s | 23.8 s | 70 percent, the same |
| `r8t_t6b` | rebuilt6 | 4.38 s | 5.53 s | 24.8 s | 74 percent, the same |
| `r8t_t7gb` | rebuilt7g | 4.95 s | 6.43 s | 26.1 s | 73 percent, the same |

Player 0's turn processing was 0.5 s (11 percent) longer with rebuilt7g in both pairs; the rest of the wait is within
the noise. Second series, all three DLLs, 13:48-14:26, while the PC's load swung between 74 and 100 percent:

| run | DLL | P 0 end | AI players | load -> P 0 end | load on the PC |
|---|---|---|---|---|---|
| `r8t_t6c` | rebuilt6 | 11.75 s | 18.43 s | 66.4 s | 100 percent |
| `r8t_t7c` | rebuilt7 | 9.07 s | 10.64 s | 43.2 s | 98 percent |
| `r8t_t7gc` | rebuilt7g | 7.38 s | 9.14 s | 36.1 s | 86 percent |
| `r8t_t6d` | rebuilt6 | 5.05 s | 7.37 s | 27.4 s | 87 percent |
| `r8t_t7d` | rebuilt7 | 7.01 s | 6.05 s | 27.7 s | 75 percent, renders nearly idle |
| `r8t_t7gd` | rebuilt7g | 5.38 s | 7.41 s | 27.5 s | 74 percent, renders nearly idle |

The second series is dominated by the load and decides nothing. Then the sampling profiler (`ab.py ... sample=12
"sampleat=^P 0 begin"`, 12 s from the start of player 0's turn processing, about 800 samples each; runs `r8t_prof7g`,
`r8t_prof6`, files `out\<run>\profile.txt`): `CvCity::getFoodConsumedByPopulation` and the 64-bit division helper
(`_alldiv`) do not appear at all in the rebuilt7g profile; the only food function, `CvCityAI::AI_foodAvailable`, has
the same share in both (1.8 / 1.6 percent inclusive); and in these two runs "P 0 end" was 5.47 s (rebuilt7g) against
6.74 s (rebuilt6). **Verdict: no cost of rebuilt7g is measurable on this PC.** The one steady pair series showed +0.5 s
(+10 percent) for rebuilt7g, the profile shows no hot spot that could cause it, and the same turn took 4.4-11.8 s on
the SAME DLL during the day. A firm number needs a quiet PC (the series command is in `R8T\go.ps1`, keys T6a ... T7gd).

### The four FAIL lines of Stage 0 (all test faults)

| run | line | verdict |
|---|---|---|
| `r8s0_r0` | `R8 FAIL F1b unchanged classes ... wheat 675` | test fault: wheat is 694 in this install (the bonus range starts at 675, as NOTES said - wheat is not the first); check corrected; OK in every later run |
| `r8s0_v2`, `r8s0_v3` | `R8 FAIL E1C victory valid ...: the Coordinator is buildable where its conditions hold (0 of 13 cities with 100+ citizens)` | test fault: the player's cities all stand on terrain without MAPCATEGORY_SOLAR_SYSTEM, which the Coordinator needs; check extended by a test city on solar-system terrain |
| `r8s0_l1` | `R8 FAIL E1C ...: the test city on solar-system terrain: False` | test fault: a new city's culture level allows no further world wonder ("visible" was True); with culture given: OK (`r8s0_e1r7`) |

### Files of Stage 0

| file | what |
|---|---|
| `S\crescendo_lib.py` | helpers shared by the round-8 scenarios (R8 OK / FAIL lines, players, logs) |
| `S\crescendo_s0.py` | E1 victory switches, F0 glyph widths, F1b, E1C Coordinator, F1 food, E1 long autoplay (modes `e1`, `long`) |
| `S\crescendo_units.py` | 4a trainable units per tech column (Stage 2.3 repeats it) |
| `S\crescendo_save.py` | the player's save: `impr` (4b), `time` (4c), `popups` (4d) |
| `S\crescendo_ai.py` | 4c / Stage 2.7 AI game: civics at marks, changes, revolutions, anarchy |
| `R8T\go.ps1`, `batch.ps1`, `waitbatch.py`, `waitrun.py` | launcher (one key per run), queue, watchers (a game dialog box stops the run cleanly) |
| `R8T\guard.ps1`, `boost.ps1`, `loadlog.ps1`, `helper_restart.py` | safety net (full disk / dead driver -> finish), game priority, PC load and game memory every 30 s |
| `R8T\fpcmp.py`, `timing.py`, `savepopups.py`, `impr_diff.py`, `usguard.py`, `handles.py`, `py24_r8.py` | digest comparison (verify_dll's checks between any two runs), timings, popups of a save (offline), worker transitions, UserSettings guard, open files of the game, Python 2.4 syntax check of the scenarios |
| `B\out\r8base\` | baselines: `units_by_column.tsv`, `units_span.tsv`, `tech_columns.tsv`, `units_setup.txt` (4a); `plots_load.tsv`, `plots_end.tsv`, `improvements_by_turn.tsv`, `improvements_transitions.txt` (4b); `civics_at.tsv`, `civic_changes.tsv` (4c); `pop_r6.CivBeyondSwordSave` (4d: the save with player 0's 30 popups) |
| `B\out\r8s0_r0\glyph_widths.tsv` | width of every character code 240-1100 / 8440-8800 in the game font (F0) |

### Incident 11:43-11:50: drive C: full

At 11:43 the C: drive had **0 bytes free** (not the bench: the game logs were 0.1-2 MB, the pagefile 4 GB unchanged;
free space then swung between 0 and 700 MB for some minutes and was back at 31 GB at 11:50 - another process wrote
and freed large files). Effects: the driver of run `r8b_units` (baseline 4a, just launched) died on a failed print
(`OSError: [Errno 28] No space left on device`) and left the bench DIRTY (the player's ini / profile swapped); no
game process was left. `bench.py finish` by hand at 11:47 (after freeing 31 MB of my own `Checksum.log` copies):
"settings restored; saves checked: 4079 files, 0 new, 0 changed, 0 missing"; `usguard.py check`: UserSettings
identical (30 files). Cause (the coordinator, later): another project filled the drive; the coordinator deleted
the session scratch folder (`V`, the save copies S10 / S11 / S11b / S11c) while freeing space - all runs that needed
them had finished; later runs use fresh copies. Since then, and **for every later stage (coordinator's decision)**:
`R8T\guard.ps1` (if the bench is dirty and no driver is alive for 60 s, or free space < 400 MB during a run: stop the
batch, stop the drivers, `bench.py finish`) and `batch.ps1` starts no run with less than 3 GB free.

### Harness findings

* **A save written in the load event (`ctl:savetest=`) must be the run's end.** `verify_dll.py` always stops right after
  it (`stop=^SAVETEST 2`); run `r8s0_r0` played on after it and the game process vanished within seconds of the
  scenario's start (no Windows error report, no log line, `PythonErr.log` empty). The identical run without the save
  (`r8s0_r0b`) finished normally. The file written is sound (`r8s0_v1` loads it into exactly the state of the player's
  save). Since then every save is written by a run that ends at the save (`go.ps1` keys MK...).
* **Popups can be counted offline.** `R8T\savepopups.py <save>` inflates a save (after the uncompressed init core the
  game part is one zlib stream cut into `[int length][64 KB]` chunks) and reads player 0's `CvPlayer::numPopups` and the
  popup records (`CvPlayer.cpp` 20126-20153, `CvPopupInfo.cpp` 224-247). Proof: the player's own save holds 0 popups;
  S10 (saved at load) holds 1, `MODIFIER_RECALCULATION` - the question the player sees at load.
* `CyGame` has no `setVictoryValid` for Python (`CyGameInterface.cpp` 202 exports `isVictoryValid` only), so "the Dyson
  Swarm victory switched off by script" is not possible; the same proof is made with saves instead (E1 below).
