# Round 11 "Grandeur" - tools (2026-11-28, first tools engineer)

All read-only for the game. Run from `HZ` (`python` = 3.11). The round's batch registry, technology plan / draft and
cut-off are read at RUN time from `content\r11` (`tools\hz_r11.py`; `python tools\hz_r11.py status` shows them).

## The two commands

```
python tools\names_r11.py --mine <B> "<display name>" BUILDING_HZ_X="<name>" ...    exit 1 on an exact clash
python tools\names_r11.py --batch <B>                                                 every name / Type of staging\<B>
python tools\validate_r11.py staging\<B> [staging\<B2> ...]                           last line ERRORS: n  WARNINGS: m
python tools\validate_r11.py --rules
```

`names_r11.py` = round 8's search (`content\r8\research\coordinator\names_r8.py`, imported read-only) over
`content\r11\names_existing_r11.tsv` (23,172 rows: the game AS INSTALLED, rounds 1-10 + XB + XR, all kinds; checked with
Glaser's Powersat (BX), Heliopause (BR), Centre-Pivot Irrigation (GL)), every staged batch of `BATCHES_R11.tsv` that is
not `dropped` (except `--mine` / `--batch`), and the round-11 technologies of `TECH_PLAN_R11.tsv`, else
`TECH_DRAFT_R11.tsv`. Exact clash (Type, or display name of any kind; leading "The", case, punctuation and markup
ignored) = exit 1; near misses are listed. A registry code that an installed batch already uses is skipped with a NOTE.

`validate_r11.py` = the whole validator stack (`validate_r10.teach()` -> `validate_r9` -> `validate_r8` ->
`hz_validate_r8` / `hz_validate_r7` / `hz_validate`), imported read-only and run in one process, judged against the
installed game WITH the Horizons module (`HZ_EXCLUDE` cleared; base `tools\hz_refs_r11_installed.json`, built by
`tools\build_refs_r11.py` - the round-9 cache predates the round-10 install). The stack judges every kind at the
generic level (loader paths, GameText schema, tag paths against the live corpus incl. the DLL-read exceptions and the
round-10 layer tags, identifiers, texts, art files, Python hooks, new and unique Types, the cost table at `cost_col`,
unit art defines, civic live-only lists and new-category defaults, merge targets). Its round rule sets R8-* / R9-* act
on their own rounds' codes only. Plus part B (`validate_r10_layers.py` C1-C4) for folders with improvements / builds,
and R10-N1 (great-person name texts).

Rebuild after every install: `python tools\build_refs_r11.py` (15 s; the validator notes a stale cache) and
`python tools\build_names_r9.py --out content\r11\names_existing_r11.tsv` (8 s).

Proof: `python content\r11\tools_wip\selftest_r11.py` (33 cases in about 130 s, fixtures in a TEMP folder from
installed entries of column 25+; table `content\r11\tools_wip\SELFTEST_R11.txt`).

## The round-11 rules

| id | level | rule |
|---|---|---|
| R11-F1 | ERROR | the folder is an active (not `dropped`) code of `BATCHES_R11.tsv` and no installed batch uses it |
| R11-F2 | ERROR | every module / text file is `Horizons_<B>_...` or `zDepend_Horizons_<B>_...` with the folder's code |
| R11-F3 | WARN | a TechInfo in a batch (technologies come from the weave) |
| R11-K1 | WARN | a technology only in `TECH_DRAFT_R11.tsv` (column and cost unchecked); in neither plan, draft nor game = the base's "unknown tech" ERROR |
| R11-CUT | ERROR | DECISIONS_R11 3: main technology at live column 25+ (building / unit / build / heritage `PrereqTech`; promotion, civic, project, religion, corporation `TechPrereq` (a corporation without one: its headquarters' `PrereqTech`, CvGame.cpp 10913); bonus `TechReveal` AND `TechCityTrade`; improvement / route: own `PrereqTech`, else its staged builds; event trigger: max(AND techs, min(OR techs)), else a required round-11 building); NONE / missing = ERROR. Exemptions (printed as `R11-CUT exemption X..`): X1 tech-less default civic of a NEW category; X2 `iCost -1` building / unit; X3 promotion on `TECH_DUMMY`; X4 merge entry that only adds `UnitUpgrades` (+ restated loss-prone tags); X5 merge entry whose every tag links NEW round-11 Types (Builds, `ReplacementBuildings`, bonus structs ...); X6 building / unit gated by a religion / corporation: judged by that one's technology. Any other merge entry for a live Type is judged by the live Type's technology (`names_existing_r11.tsv` column `tech`) |
| R11-LANG | ERROR | DECISIONS_R11 1: a `CIVICOPTION_LANGUAGE` civic has gold AND research `CommerceModifiers` above every language civic (live: core + Horizons module; staged round 11) of an earlier column and below every one of a later column; WARN for the same column or an unknown column |
| R11-TEXT | ERROR | PRIMER 5: no `%` (format codes `%s1` / `%d1` fine, `%%` not), no `&lt; &gt; &amp;`, no typographic entities (dashes, curly quotes, ellipsis, bullets, no-break space); raw non-ASCII bytes are the base's ERROR |
| R11-WORDS | WARN | pedia windows buildings 90-160 (space 60-110), techs 120-200, civics 90-150; Strategy 1-2 sentences without digits; tech quote <= 220 characters |
| R11-NAME | ERROR | display name of ANY kind taken (registry, round-11 techs, other staged round-11 batches; the base compares round-11 names with buildings only - its message is folded into this one) |
| R11-A1 | WARN | a missing picture under a Horizons art folder (painted later; request it in `art_<B>.tsv`) |
| R11-C1 | WARN | a civic / option outside the "civics" group (round 7's "TV, TI only" and `CIVICS_PLAN_R7.tsv` checks are dropped for round 11) |
| R11-R8 | WARN | an R8-* rule firing on a round-11 file is advice (its tables are round 8's) |
| R11-P1 | INFO | a hook defined in the INSTALLED `CvRandomEventInterface.py` is known (DA's wrappers are no staged core-patch script) |
| R11-T1 | INFO | the four texts of a round-11 technology are not "unreferenced" |
| R11-SPACE | ERROR (round 9's level per line) | round 9's space rules on every off-Earth round-11 building (tools-B, below) |
| R11-F4 | WARN | a round-11 batch names a non-fixed Type of another staged round-11 batch |
| R11-FIX | WARN | a fixed Type (capstone, tradition, new civic category) its owner batch has not staged yet |

## Second tools engineer (tools-B), 2026-11-28 - Part 1 (validator and names gaps), DONE

Backups before the first edit: `tools\validate_r11.py.bak_r11`, `names_r11.py.bak_r11`, `hz_r11.py.bak_r11`,
`content\r11\tools_wip\selftest_r11.py.bak_r11`. New: `tools\rehome_check_r11.py`.

- **2026-11-28 a. Space caps - DONE.** `validate_r11.py` rule **R11-SPACE**: every round-11 BuildingInfo buildable only off
  Earth (MapCategoryTypes with CISLUNAR / SOLAR_SYSTEM / LUNAR / MARTIAN / VENUSIAN / TITANIC / JOVIAN and no EARTH /
  AQUATIC / SUBTERRANEAN) runs through round 9's own code (`validate_r9.R9.building` + `batch_rules`, imported, not
  copied): price R9-C1 / C2 (cost table at cost_col, megastructure <= 1.5 x rule_WW ending 55), shape R9-S1..S6,
  effects R9-E1..E16 with round 9's per-era caps (a technology before Nanotech is judged with the Nanotech caps, the
  line says so), R9-P1, R9-GB1 / GB2, R9-K2, R9-M3, R9-W6. Lines read `R11-SPACE R9-xx ...` at round 9's level. Not
  applied: R9-K1 (R11-CUT judges the tech), R9-S7, W1-W5, L*, E15 and the batch-specific BS / BM / BI / BE / BC / BG /
  BZ / BR rules. Decision 10 (PH): a named-world category is a NOTE (`round 11 note: R11-SPACE X lists the named
  world(s) LUNAR ...`), R9-M1 (one orbital category, no gate) a WARNING (the Earth Ring), GALACTIC or any category
  beyond Sol an ERROR; RY's per-citizen happiness <= 2 percent on an ordinary space building a WARNING (BH exception).
  Per-batch counts (wonder per-citizen commerce <= 2, GBEC wonders <= 4, trade routes) count per round-11 batch.
  R11-WORDS: a space WORLD WONDER may have 60-160 words (decision 10), an ordinary space building 60-110; "space" is
  now the same test as R11-SPACE (an AQUATIC-only building is judged as an Earth building). Today: PH 0 errors (6
  warnings incl. the Earth Ring's M1 and its C2 megastructure price), RY 0 errors (the Habitat Planning Office warning).
- **2026-11-28 b. City names - DONE.** The old validator's check (`hz_validate.py` lines 703-744, file `tools\hz_names.json`
  of 2026-11-14) compares a display name with EVERY short English text of the game - city names included (3,226 keys;
  "Fasil Ghebbi" = `TXT_KEY_CITY_NAME_FASIL_GHEBBI`). Leaders, civilizations (+ short / adjective), great-person
  names, units, techs ... are already rows of `names_existing_r11.tsv`; city names were the gap. `hz_r11.load_city_names()`
  reads every `TXT_KEY_CITY_NAME_*` text of the installed game (core + module GameText, about 7,000, 1-3 s);
  `names_r11.py` lists them as kind `city-name` (exact = exit 1) and R11-NAME reports them. A city-name clash prints two
  ERRORs (R11-NAME and the base's "already used in the mod by TXT_KEY_CITY_NAME_..."): one fix clears both.
- **2026-11-28 c. Plan states - DONE.** `hz_r11.load_tech_plan` behaves in all three states (proved by selftest cases):
  no round-11 plan row -> the draft, must AND spare rows, all `draft` (R11-K1 WARN); partial plan (rows, no
  `content\r11\TECH_PLAN_R11.final`) -> placed rows with column + the unplaced MUST rows as draft (a spare row the
  architect has not placed is "unknown tech" in the validator; `names_r11.py` still reserves every draft name, must and
  spare, until the marker exists - DECISIONS_R11 4: draft names are final); marker present -> the plan alone (a
  draft-only Type is "unknown tech"). A half-written plan file no longer crashes a run (read error -> as absent).
  `python tools\hz_r11.py status` prints the state (`plan state: partial (47 placed, 165 draft-only ...)`).
  **Re-homes onto round-11 techs: `python tools\rehome_check_r11.py <Type> <TECH> | --table staging\<B>\rehome_<B>.tsv
  | --all`** (round 7's judge + round 8's wrapper, read-only; adds the round-11 plan techs: position cost_col + 0.5 in an
  inserted column, else cost_col; FORBIDDEN if the item's present tech is at live column <= 24 or owned in the save
  (`research\save_techs.tsv`); round 8's acceptance rule with d measured in `weave\grid_after.tsv`; every verdict marked
  PROVISIONAL until the marker exists; a draft-only tech = "cannot be answered", exit 3). `--all` writes
  `content\r11\tools_wip\rehome_all_r11.tsv`; today 21 rows of 11 tables: SAFE 8 (Sun Tzu -> Military Treatises
  SAFE-LATER), 13 waiting for their technology's cell.
- **2026-11-28 d. Cross-batch visibility - DONE.** Staged round-11 batches already SEE each other's Types (the base's
  `external_defs` reads every staged folder; RW's `PROMOTION_HZ_TRADITION_SWORD` resolves to staged NA today). New:
  `hz_r11.fixed_types()` = the shared Types (per thread `BUILDING_HZ_CAPSTONE_<W>` owned by the thread and
  `PROMOTION_HZ_TRADITION_<W>` owned by NA, W = the registry title without "the"; `CIVICOPTION_HZ_FAMILY / _CITIES /
  _DOCTRINE` from the civics rows' note cells). **R11-FIX**: a fixed Type its owner has not staged yet is a WARNING
  ("accepted until NA stages it"); once the owner has staged module files a missing one is the base's ERROR again.
  **R11-F4** (WARN): naming any OTHER Type of another staged round-11 batch - allowed without a warning are only the
  fixed Types, unit-batch-to-unit-batch `UnitUpgrades` (the units plan's UB -> UC edge) and the guide batch KZ. A civic
  naming a round-11 building stays the base's ERROR (round 7 trap 5: civics may name LIVE Types only).
- **2026-11-28 e. Selftest - DONE**: `content\r11\tools_wip\selftest_r11.py` 33 -> 45 cases (a fifth donor: BS's Laser
  Ranging Station, a space building; a `NOT` expectation): space good / flat commerce / named world / galactic / shape /
  pedia window, city name, fixed Type unstaged / staged, cross-batch name, plan partial / final. Result in
  `SELFTEST_R11.txt`: **cases: 45 as expected, 0 not; 346 s** (2026-11-28). Not covered by a case: a space WORLD
  WONDER's 60-160 window (a one-line table entry, `WORDS['building-space-wonder']`).

## What the validator does NOT know yet (honest list)

- **Space buildings**: DONE 2026-11-28 (R11-SPACE above). Still not: round 9's round-level test R9-E15 and the slot
  plan; the per-batch counts are per round-11 batch, not per round.
- **Stories** (EA EB EC): round 7's story rules (once per civ, one cost-free choice, `ObsoleteTechs` two eras on, the
  pacer slot) act on round-7 / round-8 story codes only; a round-11 pacer does not exist yet (PRIMER 4.12).
- **Balance**: World Wonder era-median value (4.3), capstone 1.5 x rule (4.2), civic sidegrade / AI weight, unit
  diff against its clone (4.4), upgrade-hiding role scan, corporation resource exclusivity: none checked.
- **Technologies**: costs on a DRAFT tech are unchecked (no `cost_col`); a plan tech is priced by its `cost_col`
  only if the plan has one. Thread texts (`techs_<B>.tsv`, the four keys per tech) are not checked; the weave's
  `check` must enforce the cut-off for new columns and new prerequisites (PRIMER 3, weave step 3).
- **Round-10 layers**: part B compares with round-10 tables (`LAYERS_R10.tsv`, `CONTENT_R10.tsv`): new round-11
  improvements may get C2 / C4 findings that only mean "not in the round-10 table"; the KFM rule R10-K1 (part C) is
  not run (the plot-art generator knows round-10 batches only).
- **Live gates** of merge entries come from `names_existing_r11.tsv` (one technology per Type; a Type missing there
  is a WARNING). A live corporation has no `TechPrereq`: an X6 building gated by one is a WARNING, judged by hand.
- **Language ladder** reads core + `Modules\Horizons` civic files only (no other module has language civics today).
- **Hooks**: a new Python hook is known only through a staged core-patch script in `staging\<B>\_work` (base rule);
  `staging\GU` and `staging\GX` core-patch scripts fail on the scratch copy today (pre-existing, printed by the base).

## tools-B Part 3, 2026-11-28

- **2026-11-28 R11-HQ - DONE.** A corporation headquarters (BuildingInfo with `<FoundsCorporation>` not NONE and
  `<iCost>-1`, built by a great person) no longer gets the base's "iCost -1 breaks the mod cost table" ERROR; the run
  prints `R11-CUT exemption HQ <Type>: ...` instead. Round 8 (validate_r8.py Report8) dropped the message for EVERY
  iCost -1 building; round 11 only for headquarters - another iCost -1 building with a technology keeps the error.
  `validate_r11.py staging\JC`: **ERRORS: 0 WARNINGS: 13** (was 5 errors). Selftest cases "headquarters iCost -1" (0
  errors, the exemption line) and "iCost -1 not a headquarters" (1 error) pass.

- **2026-11-28 WN / improvements - DONE.** Part B now runs `tools\validate_r10_layers.py --r11` (new switch; without it the
  tool is round 10's, proved: its run on the G batches is identical line for line to the `.bak_r11` copy's): C4 reports a
  NEW improvement of a non-G batch as INFO ("not in CONTENT_R10.tsv (round 10's table) - not judged here"), REF knows the
  round-11 plan / draft technologies. New **part C** of `validate_r11.py` for folders with improvements: **R11-ART** - every
  new ImprovementInfo is PRIMARY (no `bSecondaryLayer` 1) and its art define is a tag-for-tag copy of a LIVE improvement
  art define (only Type and Button may differ; core + every module file, round 10's GX overrides included) or a live
  define itself; then round 10's KFM rule R10-K1 (`validate_r10.part_c`, the plot-art file generated now). `validate_r11.py
  staging\WN`: **ERRORS: 0 WARNINGS: 15** (was 23); part C names each donor (Summer Pasture = Hunting Camp's define = Nomadic
  Herd's, Cattle Ranch = Steppe Farmstead ...), KFM rule 45 ArtRefs, 0 errors. Selftest: "improvement: primary copy of a
  live define" (0 errors, no C4 line), "art define not a copy" (1 R11-ART error), "round-11 draft technology" (no REF).
  notes_WN.md section 4: round 10's tables need nothing (agreed: a primary needs no row).
- **2026-11-28 the older tools know round-11 technologies - DONE (tolerant of the partial plan; off with HZ_NO_R11=1).**
  `hz_r11.py`: `cost_rows()` (placed technologies: cost_col, pos = cost_col + 0.5 in an inserted column), `tech_name()`
  (plan, else draft incl. spare), `patch_cost_view(hz_r7)` (as hz_r9's for round 8), `no_r11()`. `hz_r7_techs.extend` adds
  the placed round-11 technologies (only Types the reference lacks: the old guide generators gen_xx / xy / og / qg / sg /
  ag write what they wrote unless a page names one). `validate_r8.py` load_refs adds plan / draft round-11 technologies
  (`TEACH_R11`, switched off by validate_r11 - which adds them itself; on staging\TL the output is identical but one
  info line: "other staged batches read ...: 6909 Types" instead of 6697). `gen_ty.py` / `gen_ky.py`: a round-11
  technology's name from the plan / draft; gen_ty leaves a round-7 thread building re-homed onto a round-11 technology off
  its thread page with a note (instead of stopping). `build_refs_r11.py` applies `patch_cost_view` (after the install the
  round-11 technologies are live and need their frozen cost columns). `build_cost_columns.py --r11 [--check]` writes
  `content\r11\cost_columns_r11.tsv` (74 placed today, 138 draft-only; NOT written yet - run after the marker); the r7 file
  is untouched (`--check`: up to date). NOT changed, on purpose: `hz_r7.PLAN / THREADS / EXPECTED_TECHS` and `hz_r8.PLAN /
  THREADS` - gen_ty / gen_ky / validate_r8 read them as ROUND 7's / ROUND 8's (thread pages, plan finality, story rules);
  pointing them at round 11 would put round-11 threads on round-7 / round-8 pages.
- **2026-11-28 re-validation after the install - DONE.** `validate_r11.py` **R11-REINST**: a Type or text key the INSTALLED
  file of the same name defines, and a registry name of the same batch (names_existing_r11.tsv rebuilt after the install),
  is the batch's earlier copy, not a clash (a note counts them). `assemble.py` skips round 11's validation when every
  staged round-11 file equals the installed one (round 9's rule). Unproved until round 11 is installed.
- **2026-11-28 batch LG - DONE as LG delivers it** (notes_LG.md 7): `PACK_FILES['Python/Contrib/HzGrandeurData.py'] = 'LG'`,
  `PATCH_PAYLOAD['LG'] = ('wrappers_LG.py', 'patch_screens_LG.md')` (optional: its script falls back to staging), its staged
  `apply_core_patch_lg.py` is found and takes `--root` (checked); it patches three CORE files (CvRandomEventInterface,
  CvForeignAdvisor, CvCivicsScreen - each with an existing `.pre-horizons.bak`), no pack file, so no `gather_final()`
  (integrate prints "taken to patch core files only"); remove reverts it like BA's. `rehome_model.PACK_PY +=
  hzgrandeurdata.py`. A gather / install / remove run with LG on a sandbox is part of INSTALL_PLAN section 0 (needs the
  final plan).
- **2026-11-28 batch KZ - `tools\gen_kz.py` DONE** (pattern of gen_bk / gen_ky; assemble's guide slot runs it). Reads at run
  time the registry, the plan / draft, the staged round-11 batches, `HzGrandeurData.py`, `language_ladder.py`'s v2 column;
  writes `staging\KZ` (concepts "Grandeur 1..10": overview, the thirty threads with their technologies - "column to come"
  and no link while unplaced - capstones and what each thread stages, Ages of Glory, civics with the three new
  categories, the new civics in live categories and the language ladder, then units / promotions / wonders by region /
  projects / great companies / stories / map resources / improvements; 63 hints; notes_KZ.md). `validate_r11.py
  staging\KZ`: **ERRORS: 0 WARNINGS: 0**. It prints a WARNING when the ladder does not rise at every rung - today it does
  not (TI / VB still carry decision 1's values until INSTALL_PLAN step L2; IE's new rungs have no column yet): run it again
  after L2 and the marker.
- **2026-11-28 R11-GLOBAL - DONE.** Engine (read): `CvPlayer::canEverResearch` (CvPlayer.cpp 8361-8368) refuses a
  `bGlobal` technology to every player once ANY team knows it (`countKnownTechNumTeams(eTech) > 0`) and always to NPCs;
  no game option is involved in that test (`GAMEOPTION_RELIGION_LIMITED`, the next test, only adds a limit for
  players who cannot found a religion). A trade needs the receiver's `canResearch` (CvPlayer.cpp 5280), which asks
  canEverResearch first - so exactly one team ever holds such a technology (35 in the game: the religion-founding
  ones, core and pack). Rule: an ERROR for a round-11 entry whose main technology (R11-CUT's list) is bGlobal, and for
  an event trigger with a bGlobal AND technology; exempt: an entry gated by the religion / corporation that technology
  founds (X6, and an entry naming it in PrereqReligion / ReligionType / StateReligion / PrereqCorporation /
  FoundsCorporation) and religions themselves. Selftest: "global technology" (1 error), "... gated by its religion" (0).
- **2026-11-28 R11-MAP (batch WM) - DONE.** A BonusInfo of a batch of group "map" is a MAP resource: the live
  manufactured-bonus messages (placement tags; TechReveal = TechCityTrade) are dropped and counted in a note - round 9's
  exemption for BR. `validate_r11.py staging\WM`: the 76 errors are gone. NEW **R11-FONT** (ERROR): a negative
  FontButtonIndex must be an allowed, EMPTY cell of both ORIGINAL textures, claimed by no installed or other staged bonus
  - WM's first request -75 ... -69 was not empty (row 14 columns 0-6 hold live glyphs); WM's reviewer moved the 14
  resources to -68 ... -55 (glyphs_WM.tsv + the bonus XML): **`validate_r11.py staging\WM` ERRORS: 0 WARNINGS: 7**.
  R11-FONT also checks that a batch's `glyphs_<B>.tsv` asks exactly the cell its art define has (never a hard-coded
  range: the art defines and the request table are read), and the character-code cells of round-11 religions /
  corporations (`core_units.font_plan_codes` over the installed pack's files + the batch's: a used cell of the original
  textures or a cell another religion / corporation takes is an ERROR). `staging\JC`: ERRORS: 0 (18 free cells); a copy
  with iTGAIndex 31 -> 5 gives 2 R11-FONT errors (codes 8660 / 8661 used). The install path refuses the same way:
  `integrate.py fonts` returns the number of FONT PROBLEMs (assemble's fonts step fails on any). Selftest: "map resource
  in a map batch (WM)" (0), "... in a thread batch" (6), "font cell not empty" (1), "font cell claimed by another
  batch" (1).
- **2026-11-28 civic categories (batch IE) - DONE.** `hz_validate_r7.live_civic_options()` also reads the INSTALLED pack's
  `Assets\Modules\Horizons\*_CIV4CivicOptionInfos.xml` (Foreign Affairs, Justice, Purpose), and a civic option counts as NEW
  only when the run's own files define it or it is neither live nor staged elsewhere (IA / IB / IC's categories are
  staged categories for ID / IE). Selftest "civic in an installed pack category" (0).
- **2026-11-28 R11-LANG on decision 6.4 - DONE.** Every language civic (live + staged) is placed on the NEW grid
  (`weave\grid_after.tsv`; round-11 techs by the plan; an unplaced draft between its 6.4 neighbours, WARN), decision 6.4's
  values are dealt out by position (SWAP), a staged round-11 rung must carry exactly its position's value; a language
  civic outside 6.4's table is an ERROR. The validator prints the ladder; it AGREES with `staging\IE\_work\verify_ie.py`'s
  ladder_IE.txt on all 19 rungs (positions, columns, values; today Codified / Auxiliary Language swap: 34/35 and
  38/38). `validate_r11.py staging\IE`: **ERRORS: 0** (was 14). Selftest: ladder good, step under +3, wrong side of a
  neighbour, civic outside 6.4 (a case's own `LADDER_64.tsv` in HZ_R11_DIR, proofs only).
- **2026-11-28 21:41-22:00 UTC, every staged round-11 batch validated alone** (plan FINAL): table
  `content\r11\tools_wip\STAGING_STATE_R11.tsv` (batch, last line, error kinds, R11-GLOBAL hits). 35 of 58 end ERRORS: 0;
  R11-GLOBAL hits nothing. The rest: wrong prices after the final plan's cost columns ("iCost ... breaks the mod cost
  table", R11-SPACE R9-C1) in 19 thread batches; technologies the final plan dropped (decision 18: RU MATERIALS_HANDLING,
  RO STEAM_DREDGING, RQ CREWED_OUTER_PLANET_EXPEDITIONS, WN CRYOGENIC_DEPOTS / INTERSPECIES_COMMUNICATION); KZ's link to a
  removed IE civic (KZ regenerated at once: ERRORS 0). Selftest 58 / 58 (896 s).
- **Proofs after Part 3 (2026-11-28):** selftest **50 of 50** (`SELFTEST_R11.txt`; 1,162 s - part C generates the plot-art
  file once per improvement case); `integrate.py check --deep` on the real game exit 0, 4,687 of 4,687 same (one new
  informational line: LG's staged core-patch script "not applied by install" while final/ does not carry LG).
- **Part 4 (the sandbox proof, INSTALL_PLAN section 0) NOT run:** `content\r11\TECH_PLAN_R11.final` did not exist when
  Part 3 ended.
- Registry note: in BATCHES_R11.tsv every thread row has its status glued to its note ("chosenart of war: ..."); hz_r11,
  integrate and build_art now treat a status STARTING with "dropped" as dropped, gen_kz reads the domain from the status's
  tail. The coordinator may want to put the tab back.

## Second tools engineer (tools-B), 2026-11-28 - Part 2 (the install path), DONE except the items marked OPEN

The command sequence for a test stage, its removal, the real install and the removal of round 11: **`tools\INSTALL_PLAN_R11.md`**.
Backups before the first edit (`.bak_r11`): `tools\integrate.py`, `assemble.py`, `test_stage.py`, `core_units.py`,
`rehome_model.py`, `language_ladder.py`, `art\build_art.py`. New: `tools\rehome_check_r11.py` (Part 1),
`tools\rehome_apply_r11.py`, `tools\language_ladder_v2_pack.py`.

- **`integrate.py`** - `BATCHES += ` the codes of `BATCHES_R11.tsv` read at import in its order (every row: a `dropped`
  code stays in the list so that a removal never loses it, but `staged()` is False for it, so it is never gathered;
  fallback = the registry of 2026-11-28); `R10_BATCHES` ends before them, `R11_BATCHES` = the rest. The literal list stays
  rounds 1-10 (`hz_r11.installed_codes()` reads it). `no_r11()` (`--no-r11` / `HZ_NO_R11=1`), `r11_plan_problem()` (the
  marker; `HZ_R11_PLAN_PROVISIONAL=1` only together with `HZ_MOD_ROOT`), `unit_round_for()` -> 11, `SAVE_NOTE_R11`,
  `PACK_FILES['Python/Contrib/HzGrandeur.py'] = 'LG'`, `PATCH_PAYLOAD['LG'] = ('wrappers_LG.py',)` OPTIONAL (gather names
  what is missing; a staged `staging\LG\_work\apply_core_patch_lg.py` is found like BA's and runs last; if it edits a pack
  file it defines `gather_final(final_assets_dir, payload_dir)`, which gather calls - BA's rule), `REHOME_OWNERS['r11'] =
  'LG'`. gather: round 11 only with a final plan, on top of the whole of rounds 9 + 10, the round-11 unit
  (`content\r11\weave\out`), every shared Type (`PROMOTION_HZ_TRADITION_*`, `BUILDING_HZ_CAPSTONE_*`, `CIVICOPTION_HZ_*`)
  defined by a gathered file, delivered art never on a path of the round-10 game. install: onto the WHOLE installed round
  10 only, refuses without the final plan / a sound `tools\tech_units\r8` / `tools\fingerprint_before_install_r11.json`;
  archives the round-10 files it replaces in `backups\r10_state` (`archive_r10_state`, keyed on that fingerprint; NOT
  into `r9_state`), engine as recorded. remove: no round 7-10 batch while a round-11 batch is installed; the last
  round-11 batch out puts `r10_state` back, then the archived round-8 unit (`swap_target()` -> 'r8', `unit_dir()`;
  round 8's 'r7' path unchanged) and checks the unit is r8 and whole (exit 1 otherwise). check: a round-11 block (only
  when round 11 is in final/, in the game or archived - a round-10 game prints exactly what it printed before), `!!!`
  for a non-final plan in final/, a damaged r8 archive, installed round-11 files without the round-11 unit, a shared Type
  without its owner. uninstall: `r10_state` dropped, `SAVE_NOTE_R11`.
- **`core_units.py`** - `R11_WEAVE_OUT`, `R8_UNIT` (`tools\tech_units\r8`), `weave_out(rnd=11)` (`HZ_WEAVE_OUT_R11`),
  `unit_round()`: 'r8' = the archived round-8 module file, 'r11' = more technologies than its 316; `check --r11`; the
  round-8 archive's problems printed.
- **`assemble.py`** - `WEAVE_R11`; with staged round-11 batches (and no `--no-r11` / `--no-r10`): a failing step "round
  11 technology plan" while the marker is missing; round 11's weave `emit` + `verify` INSTEAD of round 8's; re-homes
  `rehome_apply_r11.py accept` + `apply` after rounds 7 and 8; guide slot `tools\gen_kz.py` (skipped while missing);
  `validate_r11.py` over every staged round-11 batch together; round 10 not validated again when its staged files equal
  the installed ones (round 9's rule since round 10); `--no-r11` reaches gather and the art pack.
- **`test_stage.py`** - any round-11 batch (or `--r11`): the round-11 unit SWAPPED for the installed round-8 unit (round
  8's swap mechanism: the r8 module file kept and put back last, the core file watched; remove also compares both with
  `tools\tech_units\r8` and prints VERIFIED); refuses without the final plan (proved: `REFUSED: round-11 batches (RW): the
  round-11 technology plan is not final ...` on an empty sandbox), without rounds 9 + 10 installed, for a dropped code,
  and for a shared Type neither staged nor in the game (`--force` warns); any subset may be staged; painted round-11
  pictures packed by `build_art.pack_subset`.
- **`art\build_art.py`** (ART_BRIEF_R11 section 9) - `R11_BATCHES` from the registry (dropped left out), items loaded with
  round 9's id kinds unless `--no-r11` / `HZ_NO_R11=1`; `pack` takes a round-11 item only for a batch the assembled folder
  carries; `STANDIN_BATCHES += R11`; collision base `r10_game_files()` (`fingerprint_before_install_r11.json`, until then
  `..._after_install_r10.json`); `status --r11` (painter modules per id from `scene_registry()`), `render --r11`,
  `collisions` reports round 11 (today: 1,055 pictures, 0 renamed, 0 BAD); `plan_techs()` knows the round-11 plan;
  `pack_subset(all_techs)` gives a round-11 stage every round-11 tech button. No `glyphs_r11.py` (painters' job).
- **`rehome_model.py`** - `REHOME_MERGE_FILES += 'zdepend_horizons_lg_'`, `PACK_PY += 'hzgrandeur.py'`.
- **Re-homes, owner choice**: ONE round-level owner, batch **LG**, as rounds 7 (TX) and 8 (DA) did - `tools\rehome_apply_r11.py
  accept | check | apply | revert` (merge entries `staging\LG\Modules\Horizons\zDepend_Horizons_LG_CIV4*Infos.xml`, own-mode
  lines marked `hz-rehome r11`, ledger `content\r11\rehome_applied_r11.tsv`; apply refuses while the plan is not final, a
  Type an earlier round re-homed, and a FORBIDDEN cut-off row). Why LG and not each thread: one merge file per kind (no
  two zDepend files restating one Type), the mark names no batch so it needs one owner, and the moves go exactly with
  LG (the round-11 unit only leaves with the last round-11 batch). Unproved (no accepted table yet).
- **Language ladder, decision 6.4 (prepared, NOT applied)**: `tools\language_ladder.py` knows three states (old / v1 /
  v2): no flag = v1 (as before), `--v2` = decision 6.4, `--undo` = old = the backup's bytes, `--root` for copies. Proved
  on a copy of the installed file: v1 -> v2 (10 numbers) -> v1 = the installed bytes -> v2 -> `--undo` = the backup byte
  for byte -> v1 = the installed bytes; the real file: `--check` "v1 applied already". Pack part
  `tools\language_ladder_v2_pack.py check | apply | revert [--staging <dir>]`: 9 exact edits in `gen_ti.py`, `verify_ti.py`,
  `gen_vb.py`, `verify_vb.py`, `selftest_vb.py` (Vernacular 25/26, Multilingualism 47/47, Academies 31/32, Plain Language
  53/53); proved on a staging copy: apply -> revert = original bytes; gen_ti / gen_vb on the patched copy change exactly
  the 7 numbers in the two civic files and no text. Real staging: `check` = "v1 (decision 1)".
- **Proofs** (2026-11-28): `integrate.py check --deep` on the real game with the edited tools: exit 0, 4,687 of 4,687
  same, output IDENTICAL line for line to the old tool's (`.bak_r11` run beside it). gather old vs new (`--no-r11`) into
  scratch folders: 849 files byte-identical (only the plot-art report's own output-path line differs), logs identical;
  against the real `HZ\final`: 847 of 849 equal, the two others are `final\strata`'s report / json naming the
  `.pre-horizons.bak` as source (the game now carries the generated file) - same hashes. gather with round 11 staged:
  REFUSED (plan not final), nothing gathered. Art pack on copies of that gathered folder: old `build_art.py` vs new
  without a flag (round 11 loaded, filtered by the carried batches) - `diff -r` 0 differences over 4,682 files; new with
  `--no-r11` - its 3,846 packed files byte-identical to the old tool's. Validator selftest 45 / 45.
- **OPEN (not done, with the consequence)**:
  * `hz_r7.py` / `hz_r8.py` (WEAVE_SETUP 8, first bullets: PLAN, COLUMNS, TECHWEAVE, EXPECTED_TECHS, THREADS, DRAFT),
    `gen_ty.py` / `gen_ky.py`, `build_cost_columns.py`, `rehome_dryrun.py`: not taught round 11. Today nothing breaks (no
    round-11 tech in an earlier batch). Once rehome_apply_r11 marks an EARLIER batch's line (own mode, e.g. Kalpana One in
    OW) or a guide page names a re-homed building, `validate_r8.py` (which assemble runs on rounds 6-7) and the round 7 / 8
    guide generators meet a round-11 technology they do not know: expect errors there (assemble `--keep-going`) until
    taught. Recommended before the real install.
  * Once round 11 is INSTALLED, `validate_r11.py`'s base (rebuilt after the install) holds round 11 itself - a later
    re-assembly needs round 9 / 10's "byte-identical to the installed files = not validated again" rule for round 11 too
    (not built).
  * WN (improvements / routes): the round-10 plot-art generator reads only `staging\G*`; round-11 improvements draw only
    through their own art defines, the KFM rule (decision 40) is not run on them. Unproved.
  * Every round-11 path in a game copy (test stage with the swap, install, removal, interruptions): NOT proved on a
    sandbox - impossible today without a final plan and an emitted `content\r11\weave\out`. The functions are round 8's
    (swap_unit, tech_apply / tech_revert, the stage's swap copy), proved in R8_TOOLS; the round-11 wiring is new and must
    be proved by the install engineer on a sandbox first (INSTALL_PLAN_R11 section 0).

## Still to do for the install (first engineer's list; see the section above for what tools-B did)

- `tools\integrate.py` `BATCHES` (line ~138): append the round-11 codes; add `R11_BATCHES = BATCHES[BATCHES.index(<first>):]` and end `R10_BATCHES` before it (today `BATCHES[BATCHES.index('GX'):]` runs to the end).
- `integrate.py` `r9_state` / `archive_r9_state` / `restore_r9_state` pattern: an `r10_state` / `archive_r10_state` / `restore_r10_state` of the files round 11 replaces, keyed on a FRESH `fingerprint_before_install_r11.json` (XR, rebalance, capstone, governor and the language ladder changed files after round 10).
- `integrate.py` `remove_batches`: the "rounds go back in order" refusals (pattern `r10_here`, `r9_all_gone`, `r10_all_gone`) for round 11; `SAVE_NOTE_R11` (pattern `SAVE_NOTE_R10`).
- `integrate.py` `gather` / `gather_r10`, `check`, `install`: round-11 slices (pattern `r10g`, `r10f`, `lack9`); `unit_round_for` and `swap_back_needed` for a third tech-unit generation (r11).
- `integrate.py` `PACK_FILES`, `PATCH_PAYLOAD`, `TOOL_PATCHES`: `HzGrandeur.py` of batch LG and its wrappers / core-patch script.
- `integrate.py` `REHOME_OWNERS`: an `'r11'` owner batch for round-11 re-home merge entries; `DONOR_MODELS` if round 11 shares live models.
- `tools\assemble.py`: a round-11 block (pattern of the round-9 / round-10 blocks at lines ~198-330): `WEAVE_R11` (in place of `WEAVE_R8`'s emit / verify), the round-11 guide generator (KZ), and `validate_r11.py` over every staged round-11 batch together.
- `tools\test_stage.py`: round-11 codes in `watch_files` / the `need_r8` test (line ~172) and any round-11 DLL / core-patch needs.
- `art\build_art.py`: an `R11_BATCHES` tuple and `R11_PAINTERS` / `painter_of()` for the round-11 painter modules, `STANDIN_BATCHES` += round 11, and `game_files_before()` (collision base) must include the round-10 state.
- `tools\rehome_model.py` `REHOME_MERGE_FILES` (+ `zdepend_horizons_<owner>_`) and `PACK_PY` (+ `hzgrandeur.py`).
- `tools\core_units.py`: `archive-r8` into `tools\tech_units\r8` (pattern `archive_r7`), `R11_WEAVE_OUT`, `weave_out(wdir, rnd=11)`, `unit_round()` knowing 'r11'; `TECH_BATCH` stays TX unless the weave stages elsewhere.
- Names registry: done (`names_r11.py`, this page). Validator: done (`validate_r11.py`).

## tools-B Part 4, 2026-11-29 - the sandbox proof of INSTALL_PLAN_R11 section 0 (DONE; logs C:\Users\jeffr\HorizonsStore\r11proof)

Result and the exact sequence: `tools\INSTALL_PLAN_R11.md` sections 0, S, 1-4. Fixes made on the way (every edited
file has a `.bak_r11`; none in a staged batch, nothing written to the game):
* `tools\proofs_r11\sbx11.py` (new): `make` = sbx.py make + round 10's core / engine files (sbx10.EXTRA) + the core
  civic file and its ladder backup + the engine record + the DLL variant in the sandbox's variants home + the r7 / r8 /
  r9 state archives, AS THEY ARE (the round-10 game of today); `snap`.
* `tools\proofs_r7\devclone.py`: also copies art\out\r11_*\icon|splash|event, art3d\out\hz_r8_* (re-skin manifests
  the gather checks), engine\c2c\Sources and Assets\res\Fonts (R11-FONT reads the original textures).
* `art\build_art.py promote [--check]` (new): the round-11 painters render into art\out\r11_<painter>\<mode>, the pack
  reads art\prod\<mode> - nobody copied them (1,510 masters). Skips r11_sample; size-checked; lists unpainted ids.
* `tools\rehome_model.py` (VERSION 8): batch XR's bForceOverwrite restatements of core buildings (RESTATE_FILES) no
  longer make the Type "the pack's own" - round 7 / 8 re-home apply had refused 4 + 2 rows and rewritten the installed
  TX / DA merge files (any assembly since 2026-11-18). TX / DA now come out byte-identical to the installed files.
* `tools\validate_r8.py`: own-mode "hz-rehome r11" marks keep their iCost checked at the old technology (as r8 marks);
  "ObsoleteTech is DISABLED" for a building of content\balance\replace\mapping.tsv whose replacement is disabled FTL
  content -> WARNING naming the row (content ruling for the coordinator).
* `tools\assemble.py`: `unmark_r11()` - an earlier round's file that differs from the installed one only by round-11
  re-home marks counts as validated at its install; `same_text_keys()` - a regenerated guide text file with exactly the
  installed keys, ASCII, too (printed); after "retrofit splashes" the three balance plans (wonder_rebalance,
  capstone_plan, replace_apply) are applied to final\Assets\Modules - retrofit writes FutureBuildings files from their
  pre-pack backups, so FutureBuildings10 carried pre-rebalance values and the install would have put them back.
* `tools\gen_bk.py`: round-11 technology names (as gen_ky). `tools\gen_xx.py`: the legacy rewards as the capstone buff
  of 2026-11-18 made them (CRADLE, ROME, LETTERS, CANALS, COMPUTING, FLIGHT, CONSERVATION, OBSERVATORIES; list checks
  where it was None). `tools\gen_ag.py`: ObsoletesToBuilding / ReplacementBuildings are life-cycle tags, not effects.
* `tools\validate_r11.py`: all round-11 batches in ONE call - a civic naming another round-11 batch's building is not
  an ERROR "staged by this very batch" (R11-F4 warns it, as per batch).
