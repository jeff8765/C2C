# Round 14 "Cavalcade" - standing decisions

The coordinator answers questions only here. Newest decision last.

## 0. The request (2026-12-05, the player's words)

"Let's do another addition in the spirit of C2C! More civics, more techs, more buildings, more wonders, spread
across all eras, but for now nothing before the tech level of my current save. In addition, let's consider new
interstellar content, I'm not sure if that bit should be added or not, or how to do it if it is, but let's
consider it."

## 1. Round 14 waits behind round 13 (2026-12-05)

Round 13 is being finished by another coordinator session (peer `caveman2cosmos-d6`). It owns the game, the
bench, `tools`, `staging`, `final`, `backups`, the engine swap and the catalogue. Round 14 is READ ONLY outside
`content\r14` until a decision below says "round 13 is installed and the tools are free". Stage 1 (research and
design) needs nothing else.

## 2. Shape (2026-12-05; the coordinator's choice, told to the player)

A volume round in the classic C2C mould - more is more: new technologies WOVEN into the main tree (existing
technologies must depend on them; never optional side branches), new civics, buildings, National and World
Wonders, from the cut-off column to the end of the tree, every era served. No new system, no engine change, no
map change. Numbers are set after the census (memory, turn time and the tech screen are the limits, not ideas).

## 3. Cut-off (2026-12-05, provisional)

Round 13 read the newest save (2026-12-04, turn 1887): frontier column 32, cut-off 34, content from column 35.
Round 14 uses the same rule (frontier + 2) and re-reads the save before the plan is final and again before the
install.

## 4. Interstellar content is a QUESTION first (2026-12-05)

The player is unsure whether it should exist and how. History: in July 2026 the player's own redesign removed
faster-than-light play (119 technologies disabled) and ended the game inside the Solar System (Dyson Swarm
victory); round 8 added the Voyage destiny. Round 14 writes an options paper (`research\INTERSTELLAR_OPTIONS.md`),
the coordinator recommends, the PLAYER decides. Nothing interstellar is written in volume before that answer; if
it is built it is its own act with its own batch codes, removable alone.

## 5. Interstellar: the coordinator's recommendation, put to the player (2026-12-05 21:10)

Paper: `research\INTERSTELLAR_OPTIONS.md`. Finding: the game already has a large slower-than-light programme
(Voyage destiny, 12 one-way ships to real stars, about 20 techs, precursor wonders, about 40 report events), but
the story stops at departure, nothing ever arrives or reports back, and the AI never launches. Recommended to the
player: Option A1 "finish the Voyage" (per-ship ledger, arrivals, daughter worlds that send back information at
light speed, a tab in the History screen) plus AI launches by Python; a few far-future techs and wonders inside
the volume round; NOT a map ring (B: new games only, AI-blind, memory) and NOT the old disabled content (C: 17
FTL + about 85 fantasy techs, 359 of 374 buildings need plots the Sol map does not have). STATUS: waiting for
the player's answer. Until then nothing interstellar is written; the volume round does not depend on it.

## 6. Stage 1 is done; the design is `content\ROUND14_GUIDE.md` version 0 (2026-12-05 21:35)

Census accepted. Budget level: between "middle" and "high" of CENSUS_R14 E - about 120 techs in 26 threads, about
390 ordinary buildings (260 thread + 130 infill), about 100 World Wonders (52 thread + 48 by date), 26 capstone
National Wonders, about 54 civics. No units, promotions, events, projects, resources, improvements, Python,
engine or map change. Expected cost: about +0.8 s per turn, +50-80 MB.

## 7. Cut-off with a margin: nothing of round 14 before COLUMN 40 (2026-12-05)

Frontier 32 (SAVE_FRONTIER_R14), but the player can reach column 37 in about 50 turns and plays hundreds of turns
between sessions. Round 14 plans from column 40. The save is re-read before the install; if the player then
knows column 38 or later, the earliest items are re-homed two columns past the frontier. This replaces the
provisional figure in decision 3.

## 8. Round 14 has its own staging tree until round 13 is closed (2026-12-05)

Authors write to `content\r14\staging\<code>\` (with `_work` inside, as always). Nobody of round 14 writes to
`HZ\staging`: round 13's assembly snapshots and restores that folder. Batch codes: two capital letters, not in
`research\pack_batches_r14.tsv`, not a folder name in `HZ\staging`; the plan's `BATCHES_R14.tsv` is the registry.

## 9. Borderline names (2026-12-05, from the census's questions)

Rockefeller Center: allowed (a place name of long standing, named for a dead person). Tokyo Skytree: not used
(a living company's branded tower). Guggenheim Museum Bilbao: allowed (a museum, like the Louvre). The late
wonder gap (only 28 free real candidates after 1990) is filled with real proposals and studies named as such,
as buildings; where a thing is a campaign rather than a place it is still a World Wonder building in this round
(no projects).

## 10. Plan B accepted (Parts II, III, IV); rulings and batch codes (2026-12-05 21:45)

Tables: `plan\wonders_r14.tsv`, `plan\civics_r14.tsv`, `plan\infill_r14.tsv`, notes `plan\PLAN_B_NOTES.md`.
- Batch codes (the placeholders in the tables map so): infill F1..F6 = **ZI ZJ ZK ZL ZM ZN**; wonders W1..W6 =
  **ZP ZQ ZR ZS ZT ZU**; civics V1..V3 = **ZV ZW ZX**. These are final whatever `BATCHES_R14.tsv` reserved.
- Thread wonders win: when `plan\wonders_taken_by_threads.tsv` exists, a Part III row it lists is dropped and
  the batch's reserve takes its place (`plan\_work_b\check_b.py` flags them).
- Civic screen: a category may reach 21 rungs (core categories already have 21 live and the player's list
  display shows them). No category goes past 21: the civic author drops the weakest new row where a category
  would reach 22.
- Loose tech homes flagged in the tables' `note` column: the author may move the item to a better LIVE tech at
  the same or a later column (never earlier than column 40, never `bGlobal`, never disabled) and says so in the
  notes. Nikko Toshogu goes to a tech at column 70 or later.
- Einstein Telescope is not used (two gravitational-wave wonders are live); W6's reserve takes its place.
- Every source and every date in the plan tables is UNVERIFIED until its author has fetched a page for it.

## 11. Author tools are ready; civic rulings (2026-12-05 22:00)

- `R14_TOOLS.md` section A is in force: `tools\names_r14.py`, `validate_r14.py`, `cost_r14.py` under
  `content\r14\tools`. Authors of Parts II, III, IV start now; thread authors start when the tech plan is in.
- Military is full (21 rows in the XML, counting its two dead rows): the two Military rows of
  `plan\civics_r14.tsv` are NOT written. In their place the civic author may add up to two rows in categories
  with room (Immigration, Garbage, Justice, Foreign Affairs, Purpose), at columns 100-137, by the plan's rules.
  The validator's 21-rung count is the judge for every category.
- The one Language rung is written; the validator's warning about the language ladder table is expected until
  tools Stage B extends the table. Its numbers follow DECISIONS_R11 22 (between its two neighbours).
- Who writes what: `r14-infill-a` ZI ZJ ZK ZN, `r14-infill-b` ZL ZM, `r14-wonder-a` ZP ZQ ZR, `r14-wonder-b`
  ZS ZT ZU, `r14-civics` ZV ZW ZX.

## 12. The thread plan is accepted as written (2026-12-05 22:20)

`CONTENT_PLAN_R14.md`, `plan\techs_r14.tsv` (112 techs), `plan\threads_r14.tsv`, `plan\thread_buildings_r14.tsv`
(260 buildings, 52 WW, 26 capstones), `BATCHES_R14.tsv` (thread codes; art GA; spares ZH ZY ZO).
- 112 technologies, not 120: accepted. No takeovers of pack arrows; Information keeps 8 and Nanotech 4 new
  technologies (those eras are served by Parts II-IV).
- Seven new columns (after live 46, 60, 77, 95 and three after 119; tree 181 -> 188): accepted.
- The ten technologies that sit later than their real date stay where they are. But a WORLD WONDER whose real
  date lies more than one era before its thread technology (the plan names Onkalo and Freshkills Park; the
  author checks the others) is homed on a LIVE technology of the right era instead (column 40 or later, not
  `bGlobal`, not disabled) and priced there; it still counts for its thread's capstone. Ordinary buildings stay
  on their thread technology.
- The plan's wonder dates and facts are UNVERIFIED: the thread author fetches each.
- Technology rows (Type, cell, prerequisites, weave edge, cost column) are the plan's and are never changed by
  an author; the real tech file is cut from the plan by the tools in Stage B. Thread authors write the
  technologies' texts and quotes in the form of the model batch (`techs_<B>.tsv`).
- Thread authors: `r14-th1` JD JM JV, `r14-th2` JT JL JF, `r14-th3` JI JP JH, `r14-th4` JY JQ JO, `r14-th5`
  JE JN JU, `r14-th6` JS NP NM, `r14-th7` NX JR JG, `r14-th8` NF NH NK, `r14-th9` NL NR.

## 13. Rulings on the first wonder batches (ZP ZQ ZR) and for all wonder authors (2026-12-05 22:35)

- A public museum, library, university or observatory may name a wonder even if it still exists (Library of
  Congress: yes). A book or a deed may be a World Wonder building (decision 9; On the Origin of Species: yes).
- Religious gates in the house shape of round 11 (a religion and its temple) are fine.
- An effect the value model scores at zero - a free building in every city and the like - is judged by hand: it
  needs a live precedent of the same era, and the wonder's other effects are cut so that the whole stays inside
  the wonder rule. The reviewer decides and fixes (REVIEW_BRIEF_R14 step 5).
- Loose tech fits noted by an author stay unless the reviewer finds a better live home.

## 14. Rulings on ZS ZT ZU (2026-12-05 22:40)

- "Desertec" is not used as an item name (a living foundation and a trademark). The wonder becomes
  **"Trans-Mediterranean Solar Interconnection (study)"**, after the German Aerospace Center's TRANS-CSP study
  of 2006 (fetch it; the text may say that the idea was later promoted under other names, without naming a
  living body as the item). Because no picture is painted yet, the reviewer of ZU renames the Type, the text
  keys and the art ids through the generator this once, releases the old name claim and claims the new one.
- The Antarctic Treaty (ZS) and IceCube (ZT) both need polar terrain: accepted (the Sol map has it).
- A period in a name ("Vera C. Rubin Observatory") is fine; only ':' cuts a Description.
- Moon Village: the text follows the fetched source (2015).

## 15. Round 14 installs as one unit; cross-batch references are allowed (2026-12-05 22:50)

All batches of round 14 are installed and removed together, so a round-14 batch may name a building of another
round-14 batch (upgrade or obsolescence targets, `PrereqOrBuildings`), provided the name is in
`tools\claims_r14.tsv` and the reference is listed in the batch notes under "needs batch <X>". ZK: the Film
Archive points forward to ZL's `BUILDING_HZ_TELEVISION_ARCHIVE` (author `r14-infill-a`, or the reviewer).
Where the plan asked for an effect the game has no tag for, the author's substitute stands unless the reviewer
finds a closer one.

## 16. NL and NR accepted as the author changed them; thread reviewers (2026-12-05 23:00)

The author's changes to the plan (wonder homes by decision 12, one wonder per technology, the two renames, the
dropped cross-city replacement, food effects converted, corrected facts) stand. Capstones are valued by the
house rule (10 cities) as round 11's are; no change for large empires.
Thread reviewers and their lists (each reviews what is finished, in list order, and is woken again for the
rest): `r14-rev-t1` NL NR NF NH NK JG; `r14-rev-t2` JD JM JV JT JL JF; `r14-rev-t3` JI JP JH JY JQ JO;
`r14-rev-t4` JE JN JU JS NP NM NX JR. Wonders: `r14-rev-w` (ZP-ZU). Infill: `r14-rev-f` (ZI-ZN). Civics: one
reviewer when ZV ZW ZX are written.

## 17. Capstones sit where their real date is (2026-12-05 23:05)

Decision 12's date rule also holds for capstone National Wonders: a capstone named for a real institution whose
date lies more than one era after (or before) its plan technology moves to the thread technology of the right
era (normally the thread's last one) and is re-priced by the capstone rule there. JF: the Wool Exchange
(Bradford, 1864-67) moves from its Medieval technology to the thread's Industrial one. The reviewer applies it;
every thread author and reviewer checks their own capstones. JT JL JF otherwise stand as the author changed
them (dropped same-technology chain, effect substitutes). A quote whose translator cannot be named is replaced
by one that can be sourced completely.

## 18. Wonder batches ZP-ZU are REVIEWED; painters start (2026-12-05 23:15)

- Painters work by `ART_BRIEF_R14.md`: modules `HZ\art\icons_r14_<b>.py`, output `HZ\art\out\r14_<b>\`; no
  promote, no pack. Art request tables are read from `staging\<B>\_work\art_<B>.tsv` or `staging\<B>\art_<B>.tsv`.
  `r14-art-w1` paints ZP ZQ ZR, `r14-art-w2` ZS ZT ZU.
- Gibraltar Tunnel beside the live Bering Strait Crossing on the same technology: accepted.
- OPEN FIX (list `FIXLIST_R14.md`): the Library of Congress loses its free Library in every city (the live
  National Library Service already gives one) and gets local research of the same hand-judged value instead.

## 19. Living persons in texts; `PrereqOrTerrain` (2026-12-05 23:25)

- Texts name no living person, public or private: say the work, the body and the year instead ("the low-energy
  transfer studies of 1987-1991"). Dead persons are named as usual. Reviewers apply it in every batch.
- `PrereqOrTerrain` (hills / peaks gate) is live in about 450 buildings: its XML shape and its place in the tag
  order are taken from a LIVE building that has it (print one), not from the schema file. The reviewer of JP
  checks the emitter's output against such a building; the bench loads it in the game later.

## 20. JY JQ JO stand as written (2026-12-05 23:30)

Two wonders of a thread may share a technology when their real dates put them there (the First Folio stays on
Punchcutting). A plan's empire-wide effect made city-only by the author stands. Second-hand quotes are verified
against a primary printing by the reviewer or replaced.

## 21. Civics ZV ZW ZX written (51 civics); rulings (2026-12-05 23:35)

- Dropping Deposit Return and not writing the two optional rows stands: round 14 has 51 civics.
- Living persons named in civic texts are swapped out (decision 19).
- "Race to the Moon" as the display name is fine. One new attitude text key for Development Assistance is fine.
- The Language ladder table gets its row for Language Revitalization (56 / 57, column 137) in tools Stage B.
- AI: a ladder rung the AI rates below the rung before it is a fault of the same kind round 11 met; the civic
  reviewer sets `iAIWeight` (per city) by round 11's method so that the AI climbs the three pack ladders and
  does not skip a rung; Language Revitalization may stay as the live Universal Translator is (same known limit).
  Sidegrades the value model under-rates because it ignores crime, pollution, disease, attitude and farm yields
  are judged by hand against their neighbours, not raised to please the model.
- Civic reviewer: `r14-rev-c` (ZV ZW ZX).

## 22. The food rule, stated exactly (2026-12-05 23:40; corrects the author and review briefs' "no food gifts")

The house rule (PRIMER_R11 4.2 and 8) is: SPACE buildings give no food; nothing gives free population; events
never use `iFood`. An EARTH building or wonder may give flat food as its live neighbours on the same technology
do (a wonder at most about +4). So NH's reading is right and stands. Authors who turned a plan's food effect on
an Earth building into something else (NL, NR, ZP's Si-o-se-pol and others) need not change it back; where food
was the thing's whole point (fisheries, oyster reefs, protein plants) the reviewer may restore it.
- Billingham Protein Plant (for the brand name Pruteen): accepted.
- A public research institute may name a wonder even if it still exists (as museums, libraries, universities
  and observatories may, decision 13): Institute of Biomedical Problems stays.

## 23. Capstone strength: the inclusive bar, applied in ONE capstone pass at the end (2026-12-05 23:50)

The player wants capstones worth a lot (PRIMER 4.2). For round 14's thread capstones the bar is
`1.5 x era target x (own iCost + iCost of each distinct building named in its PrereqAmountBuildings gate) / 1000`
("inclusive bar"; `capstone_plan.py` counts prerequisite WONDERS, a thread capstone is gated on ordinary
buildings, so the tool's own-cost bar alone is too low). Every capstone ends between 1.00 and 1.15 of the
inclusive bar. JD JM JV were designed so and stand. Authors and reviewers do NOT rework the other capstones
now: one agent does a capstone pass over all 26 threads at the end (through the generators), when
`cost_r14.py` reports the inclusive bar. Listed in `FIXLIST_R14.md`.

## 24. ZI ZJ ZK ZN and JD JM JV: rulings (2026-12-05 23:50)

- ZK and ZL install together (decision 15): the Film Archive keeps its link to the Television Archive.
- A building may be replaced by a pack building (Lamplighters' Depot -> Arc Light Station). The Watch House's
  fold into the core Sheriff's Office is a replacement-chain step for tools Stage B (`tools\replace_apply.py`).
- Faster growth (`iPopulationgrowthratepercentage`) on an Earth building is not a food gift (decision 22).
- The reviewer decides: Wakala against the live Funduq (make it differ in kind or drop it), "Dike Reeve",
  the Napoleonic Cadastre (trim to 1.6 times the median or below), and variety of quotes (five King James
  verses in one thread is too many: keep the best two, replace the rest by other primary documents).

## 25. Decision 23 made exact: the inclusive bar COUNTS COPIES (2026-12-06 00:00)

Investment = own iCost + sum over the gate's buildings of (iCost x the number of copies the gate needs). That
is what a player really pays, and what JD's notes use (1160 + 2 x 380 + 2 x 580 = 3080). `cost_r14.py check`
prints this figure on each capstone line as "counting copies": THAT ratio must end between 1.00 and 1.15. Until
the tools agent switches the CAPSTONE-LOW / CAPSTONE-HIGH flags to it (Stage B), ignore the flags and read the
"counting copies" ratio. JD JM JV stand (1.14, 1.11, 1.03).

## 26. JS NP NM: rulings (2026-12-06 00:05)

- NP's two wonder renames (Jerusalem Truce Supervision, Namibia Transition Mission) are accepted; the plan
  tables keep the old Types as history - the batch's notes and `tools\claims_r14.tsv` are the truth.
- A capstone named for a KIND of institution (Monuments Commission) is not bound by decision 17: it stays on
  Digital Heritage with its gate.
- No building hands over its successor for free: chains work by obsolescence and replacement only (the Signal
  Box and the Interlocking Tower lose the free hand-over; the reviewer applies it).

## 27. NX JR JG stand as written (2026-12-06 00:15)

Freedom House Ambulance Service (Pittsburgh, 1967-75) replaces the plan's flying-doctor wonder (a live pack
wonder already covers it). Document epigraphs (a report's title, a trial record) are an accepted quote form when
wording, document and year are given. Second-hand quotes go to the reviewer (decision 20).

## 28. Infill ZI-ZN is REVIEWED (124 buildings) (2026-12-06 00:25)

The six rows the reviewer dropped as duplicates of live buildings are not replaced. The growth-rate lines the
reviewer removed from ZK stay removed (they were allowed by decision 24, but the buildings stand without
them). ZK and ZL install together (decision 15). No live building is edited for round 14's sake (the Mirror
Maker's Workshop stays as it is). Painters: `r14-art-f1` ZL ZI, `r14-art-f2` ZM ZJ ZK ZN.

## 29. All 41 batches are WRITTEN (2026-12-06 00:45)

JE JN JU go to the capstone pass like the others (decision 23). A small `iHealRateChange` the value model does
not count may stay. Second-hand quotes go to the reviewer (decision 20).

## 30. Civics ZV ZW ZX are REVIEWED (51 civics) (2026-12-06 00:50)

`iAIWeight` 1 on Functional City and Flexible Response is accepted (the only value between their live
neighbours). For the bench's AI soak (Stage B list): does an AI climb each pack ladder without stalling; do AIs
ever pick Four-Day Week, Hazardous Waste Manifests, Race to the Moon; is Detente's free military upkeep too
strong. Seven categories are now full at 21 rungs. Painter: `r14-art-c`.

## 31. Threads JT JL JF JD JM JV are REVIEWED (2026-12-06 00:55)

JL's capstone stays on National Symbols. JV's capstone display name "Hall of the Secret Ballot" is accepted
(Type unchanged). JT's capstone waits for the capstone pass. Painters: `r14-art-t2` JT JL JF, `r14-art-t3`
JD JM JV.

## 32. Threads JI JP JH JY JQ JO are REVIEWED (2026-12-06 01:00)

A translation made by the reviewer and marked as such in the source note is accepted; so is the Poincare line
(French checked). JO's wonder keeps its Type but its display name becomes "Munsell's Atlas of Color" (the 1915
book; the system's name is a living trade name) - on the fix list. Painters: `r14-art-t4` JI JP JH,
`r14-art-t5` JY JQ JO.

## 33. Technology icons of round 14 carry no thread seal (2026-12-06 01:10)

The kit has thread seals only for rounds 7-12. Round 14's technology icons are painted without a seal; a
painter who drew one of its own may leave it if it is small and wordless. Not a fix-pass item.

## 34. ALL 41 BATCHES ARE REVIEWED (2026-12-06 01:15)

JS NP NM JE JN JU NX JR reviewed by `r14-rev-t4`. The Freedom House wonder is approved (decision 27). Index
Medicus at 1.42 times the bar is accepted (the model counts three hospital types, one is ever active).
Painters for the last eight threads: `r14-art-f2` JS NP, `r14-art-w2` NM JE, `r14-art-w1` JN JU, `r14-art-f1`
NX JR. Capstone pass: `r14-th1` (twelve threads, running), `r14-th7` (JS NP NM JE JN JU NX JR).

## 35. ROUND 13 IS CLOSED - Stage B proper may start (2026-12-06 02:00)

`content\r13\INSTALL_R13.md` ends with "ROUND 13 CLOSED" (read by the coordinator; no game process). In the game:
rounds 1-13 (Acts I + II), map v4, engine rebuilt16. Tech generation UNCHANGED from round 12, so the plan's
cells stand. `assemble.py` now stops on a ':' in any Description / option text. Batch code NC is reserved for
round 13's deferred Act III - never use it. From now the shared tools, `HZ\staging`, `HZ\final`, the art build,
the bench and the game are round 14's: `r14-tools` owns the tools and the staging tree; ONE bench agent at a
time owns the game. The player's saves stay untouched (copies only); never `/ALTROOT`. Nothing is installed
into the live game before the coordinator says so in this file.

## 36. Rulings on the Stage B preparation (2026-12-06 02:16)

1. The real round-14 weave FREEZES rounds 7-12: no installed technology loses or gains a prerequisite except the
   weave edges the plan lists (`required_by`). River Basin Planning keeps Perennial Irrigation.
2. The Watch House fold is DROPPED: no change to the XR definitions of Sheriff's Office / Police Station /
   Police Precinct. The Watch House retires into the Sheriff's Office as written; removing round 14 must never
   need a change to an older round's files. (This overrides the "replacement-chain step" in the Stage B message.)
3. The Language ladder table entry of STAGE_B_PREP 5b is approved.

## 37. Stage B proper is accepted; the bench starts (2026-12-06 03:10)

`r14-tools`' Stage B (INSTALL_R14.md) is accepted: weave r14 real, assembly as one unit, 799 pictures promoted,
sandbox proof 20 of 20, live game untouched. `r14-bench` (brief `BENCH_BRIEF_R14.md`) owns the game and the test
stage from now; nobody else starts the game or runs `test_stage.py`. No install before a decision here.

## 38. INSTALL ROUND 14 (2026-12-06 06:45) - the go-ahead of decision 35 / 37

Bench verdict INSTALL (`BENCH_R14.md`: T1-T8 pass; frontier column 32, cut-off 40 holds, lowest re-linked tech at
column 48; late-game turn cost +0.67 s, +1.3 s at the end of the soak; memory +29 MB). `r14-tools` installs by
`INSTALL_R14.md` section 7, exactly, and writes the Log there; game closed, no test stage. After it: `r14-bench`
runs ONE live-game load proof (menu, a copy of the player's save, logs), then the coordinator flips the
catalogue switch and publishes.

Not blockers, each its own follow-up:
1. ENGINE - `recalculateModifiers()` doubles `GlobalBuildingExtraCommerces` in cities processed after the source
   city (pre-existing since before the pack: 83 core buildings use the tag). Follow-up engine build `rebuilt17`
   by its own agent and proof, right after the install.
2. AI UPTAKE - round-14 buildings chosen about a fifth as often as installed ones in the soak (0.8 against 4.3
   percent of buildable pairs; the soak's AIs had 1-4 cities and a granted tree). An AI-value look later; flavors
   and prices can change without breaking a save.
3. Civics never chosen in the soak: Hazardous Waste Manifests, Race to the Moon, Detente (its free upkeep
   unjudged). Same later look.

## 39. Engine rebuilt17 (2026-12-06 06:25)

`r14-engine`'s build is accepted for TESTING: `HZ\engine\dll\rebuilt17\` (sha1 0c6e281e9dce...), +14 lines in
`CvCity::recalculateModifiers` only, save format unchanged; paper `ENGINE_R17.md`. Order: (1) `r14-tools` teaches
`tools\hz_r12.py` ENGINE_PREFIX and `tools\strata_unit.py` DLL_PREFIX the name `rebuilt17` (rebuilt16 stays
accepted; nothing is installed by that); (2) after T10 `r14-bench` runs tests (a)-(f) of ENGINE_R17.md on the
staged DLL by the paper's swap / revert commands and restores rebuilt16 at the end; (3) the coordinator decides
the install here. `verify_dll.py` closes Steam at its end - never run it while a bench run is alive. Separate,
NOT part of this build: any recalculation loses values Python wrote into cities (e.g. the Nazca Lines bonus).

## 40. Rulings on T10, the AI value analysis (2026-12-06 08:00)

`BENCH_R14.md` section T10 is accepted: the low uptake of the soak is mostly the soak (26 turns of anarchy after
the grant, a defence wave, a backlog of ~800 buildings judged production-first), not round 14's numbers; in the
AI's value function round 14 is priced and valued like the pack.

1. **The uniform price clamp is DECLINED for round 14 alone.** Reasons: round 14 is priced by the pack's rule
   (1.00 against pack neighbours), so the 1.41 / 1.47 against core in Atomic / Transhuman is a property of the
   pack's price rule, not of this round; clamping 100 thread and infill buildings would also move the unlock
   investment of the capstones (26 costs to redo) and needs a re-install - for no change in uptake (7 of 8
   cities unchanged). Kept as an OPEN ITEM for a later, pack-wide look: ordinary building prices against core in
   the Atomic and Transhuman eras, rounds 7-14 together.
2. **No flavor pass** (flavor is not in the build choice).
3. **Engine follow-up, `rebuilt18` (candidate):** the AI's building value never reads
   `GlobalBuildingExtraCommerces` - the whole effect of round 14's 26 capstones, of the older capstones, and a
   tag of 83 core buildings: all valued at 0. `r14-engine` adds that term to the AI's building value on top of
   `rebuilt17` (same weights the function gives a building's own commerce, times the copies the player owns;
   read only for buildings that carry the tag; no save change), staged as `HZ\engine\dll\rebuilt18\`, NOT
   installed; paper `ENGINE_R18.md`. `r14-bench` tests it after T11. The production-first cascade itself is NOT
   changed.
4. Install order: if T11 says INSTALL and `rebuilt18` passes its tests, only `rebuilt18` is installed; if
   `rebuilt18` drags or fails, `rebuilt17` is installed alone.

## 41. `rebuilt18`: the second term is IN (2026-12-06 08:30)

`ENGINE_R18.md` is accepted as far as it goes (+16 lines in `CvCityAI::getBuildingCommerceValue`, precedent
`GlobalReligionCommerce`). Its open point is decided: the reverse direction is part of `rebuilt18` - a TARGET
building valued in a city that does not have it yet also counts the per-building commerce its owner already
pays on that building (`kOwner.getBuildingCommerceChange(B, c)` when the city lacks B). Without it the AI builds
the capstone and then still undervalues the thread's buildings. `r14-engine` rebuilds and restages the SAME
folder `HZ\engine\dll\rebuilt18\` (the first build, sha1 b1864e65..., was never run or installed). The tools
accept the name `rebuilt18` (coordinator, `tools\hz_r12.py` ENGINE_PREFIX, `tools\strata_unit.py` DLL_PREFIX).
`r14-bench` tests it after T11 by ENGINE_R18.md section 4.

## 42. The game goes to round 13's picture run after T11 (2026-12-06 08:40)

Round 13's session (`caveman2cosmos-d6`) has the player's approval for its owed FOREGROUND picture run and
asked for about 90 minutes: no Civ4 process of ours, engine `rebuilt16`. Granted from the end of T11. The
`rebuilt18` tests (ENGINE_R18.md section 4) are HELD until d6 hands the game back; `r14-bench` is not given a
new job before that. The interstellar question is answered (the full programme): it is round 15,
`HZ\content\r15\DECISIONS_R15.md`.

## 43. T11 accepted: `rebuilt17` may be installed (2026-12-06 09:25)

`BENCH_R14.md` T11: verdict INSTALL - the capstones and Index Medicus count each bonus once in every position
of the source city, the player's save copy differs from `rebuilt16` only by the removed second copies (63
buildings in 25 cities, all explained), saves load both ways, turn time within noise (6.20 s against 6.36 s on
a busy PC); (h) not testable (no `BuildingCommerceChanges` in the XML); (k) unchanged. By decision 40.4 the
install waits for `rebuilt18`'s tests, which wait for round 13's picture run (decision 42: the window opened
09:25, engine `rebuilt16`, no game process of ours). If the `rebuilt18` tests cannot run today, install
`rebuilt17` alone (ENGINE_R17.md steps, `integrate.py check --dll rebuilt17` after).

## 44. Order of the shared game from here (2026-12-06 10:50)

Round 13's picture run ended 10:40 (restored; 52 pictures, nothing wrong from round 14). Round 13 will send a
small patch 13.1 (five staged files in DT, WA, DM: texts, Python, two unit lines; no type, no save change).
Order: (1) `r14-bench` T12 = the `rebuilt18` tests (running); (2) the engine install, decided here; (3)
`r14-tools` installs patch 13.1 with round 14's procedure once round 13 has sent the file list with sha1s and
the live paths (one owner of the assembly state; round 14 changed none of those files); (4) round 13's
20-minute window for six check pictures; (5) round 15's Stage B proper, bench and install (its own decisions
file).

## 45. Engine `rebuilt18` is INSTALLED (2026-12-06 13:20)

`BENCH_R14.md` T12: verdict INSTALL rebuilt18 - recalculation checks and capstone spot check equal to
rebuilt17 line for line, saves load both ways, 40 AI turns without error (America 2 tag carriers against 1),
3,457 of 3,466 first-turn value lines identical (the 9 others follow the first changed choice). NOT measured:
the carriers' own value lines (no city reached a call that scores a limited wonder in 80 logged turns) and a
clean turn-time pair (the PC was loaded by other programs; the one usable pair 9.38 s against 9.43 s). Accepted
on the code review (+25 lines, one function, untagged buildings bit-identical) and these functional tests.
Installed by the coordinator, game closed: `integrate.py engine use rebuilt18` -> in use rebuilt18 (sha1
436ee9b6258d...), `integrate.py check --dll rebuilt18` exit 0. `verify_dll.py` NOT run (it closes Steam; the
interface is proven by `pecompare.py` and the bench's own runs). Every restore check from now on reads
`rebuilt18`; the benches' reference fingerprint changes by the one DLL. Revert: `python tools\integrate.py
engine use rebuilt16`. In the player's game: answer the recalculation question (or Ctrl+Shift+R) once.

13.1 INSTALL WINDOW OPEN (13:20): no game process, no bench run alive, engine in use `rebuilt18`.

## 46. Patch 13.1 is ADOPTED by this session and goes in (2026-12-06 15:30)

Round 13's session (`caveman2cosmos-d6`) was cleared and moved to other work; it can no longer vouch for patch
13.1. The patch is complete on paper and in `HZ\staging` (decision 38 of `content\r13\DECISIONS_R13.md` with
additions g, h; "Patch 13.1" in `staging\DT\_work\notes_DT.md`; its tests 0 of 518 failed; hand-over
`PATCH_13_1_HANDOVER.md`), it fixes defects seen in round 13's picture run, adds no type and changes no save.
This coordinator takes it over: (a) the word "magenta" after white in the guide's overlay key is accepted;
(b) the DX guide page is regenerated from the new data - SIX live files change; (c) the two tool patches
(`patch_assemble_p131.py`, `patch_gen_dx_p131.py`) are approved. `r14-tools` runs step 2 now (engine
`rebuilt18`). Round 13's six check pictures have no owner any more: they are OWED, with round 14's and round
15's pictures, to a foreground session the player has to allow; the load of the player's save copy with 13.1 is
checked by the next bench run. Round 14 closes with this install; the tools and the game pass to round 15.

## 47. The player confirms the take-over of round 13 (2026-12-06 15:40)

Asked about the adopted patch 13.1, the player answered: "Oh sorry about that, yeah you can take over." Round
13's open items are this session's from now on (patch 13.1, its six check pictures, the deferred Act III).
