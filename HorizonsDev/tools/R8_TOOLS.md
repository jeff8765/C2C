# Round 8 "Crescendo" - what changed in the pack's tools (2026-11-15)

Integration engineer `r8-tools-int`. The validator, `hz_r8.py`, `rehome_check_r8.py` and their self-test are
`r8-tools-val`'s (moved by them into `tools\` at 09:10; their own notes: `content\r8\tools_wip\VALIDATOR_R8.md`).
Everything here was proven on a SANDBOX copy of the round-7 game; nothing under `<mod>\Assets` was written, the game
was never started. Backups of every tool from before this round: `tools\*.py.bak_r8t`, `art\build_art.py.bak_r8t`.

The commands are unchanged:

    python tools\assemble.py [--keep-going] [--no-pack-models] [--no-weave] [--no-rehome] [--standins]
    python tools\integrate.py install | check [--deep] | remove <batches> [--force] | uninstall

## Stage A (items 1-4, 6, 9 and the stand-ins of 8)

### 1. Batches and kinds

* `integrate.BATCHES` += the 56 round-8 codes (`R8_BATCHES`: CA..CN, DS DV DG DC DK DF DA, VP VA VB, ZD-ZG, MA-MU,
  NS NT NV, FA FB FC, YP YS YE, WA WC WI WT, JA, XA, KY); `R7_BATCHES` stops before them. `art\build_art.py` has the
  same list (`status --r8` says when the two differ).
* New file kinds need nothing in the install path: gather copies every `*.xml` of a batch's `Modules\Horizons` and
  GameText folders; the kinds are the validator's business. ONE exception: the heritage loader reads only a file
  called exactly `HeritageInfos.xml` (WA renamed its file so) - `SPECIAL_FILES = {'heritageinfos.xml': 'WA'}` makes
  install, check and remove count it as WA's.
* `tools\fingerprint.py` hashes all of `Assets\Python`, `Modules`, `XML`, `res` already: unchanged.
* `assemble.py` with round-8 batches staged: DA's `gen_da_data.py` (HzCrescendoData.py), `gen_ky.py` once it exists,
  the ROUND-8 weave (`content\r8\weave\techweave.py emit` + `verify`; round 7's weave is not run then), round 7's
  `rehome_apply.py apply` then `rehome_apply_r8.py apply`, the round-8 batches validated TOGETHER by
  `tools\validate_r8.py` (one process), every r6 / r7 batch that carries a round-8 re-home mark also by
  `validate_r8.py` (the live validator does not know round-8 technologies), `final\` by `validate_r8.py`.

### 2. The tech unit: two generations, one set of file names

| generation | where | what |
|---|---|---|
| round 7 | `tools\tech_units\r7\` + `unit.json` | the ARCHIVED unit: exactly `final\weave` of the round-7 install (module file 5b0d9c2c, patch script 4e1a919f, data b448b6a2); proved at archiving against the live game (module file = installed, the patch applied to the original core file = the installed core file 0caa9f5c) and against `fingerprint_after_install_r7.json` |
| round 8 | `content\r8\weave\out` | the extended weave: 316 technologies (round 7's 141 unchanged), same file names |

* `python tools\core_units.py archive-r7` made the archive (once; `--force` to redo); `check` names the generation
  installed (`r7` / `r8` / `none`) and any archive damage; `check --r8` preflights the round-8 unit.
* gather takes the round-8 unit as soon as ANY round-8 batch is gathered, else the round-7 archive. Everything else
  of round 7's unit machinery holds unchanged: preflight on a scratch copy, the old patch off BEFORE any file
  changes, the module tech file copied FIRST, the patch last, compared with the preflight's bytes.
* install REFUSES a final\ with round-8 batches while the round-7 archive is missing or damaged (no way back).
* `remove <batches>` that leaves NO round-8 batch but keeps TX swaps back (`core_units.swap_unit`): the patch comes
  off FIRST, then the round-8 files go and the "hz-rehome r8" lines go back, DA's Python is reverted, and only then
  the archived round-7 module tech file comes back with its patch (the core file must hash to the archived
  0caa9f5c, else stop). An interruption leaves only "module file without patch" (the game loads): `check` exits 1
  with HALF STATE; the same remove command continues (also when it was killed after the module file came back).
  The round-8 module file's pictures (the round-8 technology buttons) go with it.
* Refused before anything changes: a file that stays would name a TECH_HZ_* the round-7 unit lacks; the text rule
  (a removed batch carries texts of technologies that stay) counts the ARCHIVED unit's technologies.
* checklist 16 ("anything gated on a missing round-8 technology is free from turn 0"): every path keeps the round-7
  rule - gather stops, install refuses, check / verification report when installed files name a TECH_HZ_* no
  installed tech file defines; the unit is installed module-file-first and removed patch-first.

### 3. Victories (checklist 5, 18)

* gather REFUSES batch DA unless DV DG DC DK are gathered with it.
* `victory_problems()` in gather, install preflight, install verification, `check` and `remove`: every
  `VICTORY_HZ_*` needs a building of the pack with a `VictoryThreshold` (iThreshold >= 1) for it (none = every team
  wins at turn 11), and `Horizons_DA_CIV4VictoryInfo.xml` is the ONLY module victory file (check searches every
  module folder). `remove DV` alone is refused for that reason. `check` lists each victory with its number of
  threshold buildings.

### 4. Python of batch DA (checklist 14, 15)

* `PACK_FILES` += `Python/Contrib/HzCrescendo.py`, `HzCrescendoData.py` (DA). DA's generator runs in assemble.
* `tools\apply_core_patch_da.py` (check | apply | revert --root R [--payload DIR]) is registered as DA's core-patch
  script (`TOOL_PATCHES`), run like a staged `_work\apply_core_patch_*.py`: checked before an install, applied after
  the files (after AY's and TX's), reverted when DA goes. Payload: `wrappers_DA.py`, `patch_victory_screen_DA.md`,
  `patch_hztapestry_DA.md`, gathered into `final\patches\DA` (what the install applies). Every insertion is fenced
  `# horizons-crescendo begin / end` at a unique line-start anchor; apply takes out an older DA block first
  ("upgrade"), all files or none; revert removes exactly the inserted text (built-in frames if no payload is left).
  * `EntryPoints\CvRandomEventInterface.py`: the 13 wrappers before the trailing TX + AY blocks (file order
    "original, DA, TX, AY", stable whichever script runs first);
  * `Screens\CvVictoryScreen.py`: the Destinies rows (backup created; revert deletes it when equal);
  * `Contrib\HzTapestry.py` (TX's pack file, no backup): three insertions. TX's own script rewrites this file with
    its staged copy at EVERY install, DA's script (after it) patches it again; gather writes final\'s copy already
    patched, so the byte-for-byte verification holds.
* Scratch-copy test: check, apply, apply again (no change), the gather-side patch = the applied file, revert =
  original bytes (also with the built-in frames).

### 6. Re-homes

* `rehome_check_r8.py --all` (r8-tools-val) judges every `staging\<B>\rehome_<B>.tsv` and applies the coordinator's
  acceptance rule (DECISIONS_R8, 09:10) into `content\r8\tools_wip\rehome_all_r8.tsv` (columns d_col, world_wonder,
  accepted).
* `python tools\rehome_apply_r8.py accept` copies EXACTLY the rows `accepted = yes` into
  `content\r8\rehome_accepted_r8.tsv` (09:30: 69 rows from 20 batches; 10 refused by the rule: Traffic Signals,
  EV Recharging Station, Deep Sea Mine, Anti-Missile Batteries, Bomb Shelters, UNESCO Heritage Site, Rewilderness,
  Debris Sentinel, Spaceguard, Greenhouse (veto)). `accept --check` says whether the table is current.
* `rehome_apply_r8.py check | apply | revert` = round 7's `rehome_apply.py`, imported unchanged, with round 8's
  places: merge entries (Type, PrereqTech and the restated loss-prone tags) in
  `staging\DA\Modules\Horizons\zDepend_Horizons_DA_CIV4BuildingInfos.xml` (`_Unit`, `_Bonus`) - DA's files; pack
  lines marked `<PrereqTech>NEW</PrereqTech><!-- hz-rehome r8: was OLD -->`; ledger `content\r8\rehome_applied_r8.tsv`.
  09:30: 55 merge, 13 own (AB AO FW HC HN HP HR OH OW UA), 1 "replaces-r7", 0 refused; TOGETHER nothing stranded.
* "The round-8 row REPLACES round 7's" (Svalbard): round 7's merge entry in `staging\TX\...\zDepend_Horizons_TX_
  CIV4BuildingInfos.xml` gets its line changed in place and marked r8 (a second entry in DA's file would depend on
  the load order of two zDepend files). Round 7's apply (run first) rewrites its file, this tool marks it again.
  A line round 7 marked itself would carry both marks, newest first; `integrate.py` puts r8 marks back with DA and
  r7 marks with TX, newest first.

### 8 (stand-ins). Art

* `art\build_art.py`: round-8 tables (`art_<B>.tsv` of R8_BATCHES), kinds `promo` (packed as an icon) and `reskin`
  (reported), ids `hz_proj_ / hz_promo_ / hz_ucombat_ / hz_rel_ / hz_corp_ / hz_spec_ / hz_impr_`; `hz_proj_<name>` is
  `PROJECT_HZ_<NAME>` with the splash `ART_DEF_MOVIE_HZ_<NAME>` (checklist 12); religion buttons get a greyed
  `<id>_D.dds` twin (`CvReligionInfo::getButtonDisabled`, CvInfos.cpp 17417); `status --r8` per batch and kind.
* `pack --standins` (assemble `--standins`; or `HZ_ART_STANDINS=1`): every round-8 icon / splash / event picture
  whose master is not painted gets a neutral stand-in (muted field in the colour of its kind, a ring or frame, the
  initials; drawn once into `art\prod_standin`, never into `prod`) and is listed in `final\STANDINS.txt`. Without
  the flag nothing changes. Proof clone 09:20: 1,435 stand-ins (1,118 icons, 195 splashes, 122 event pictures).
* A splash define an EARLIER item already uses: the round-8 item gets `ART_DEF_MOVIE_HZ_<NAME>_<BATCH>` (found:
  DC's `BUILDING_HZ_SOL_ASSEMBLY` vs FutureBuildings' `BUILDING_SOL_ASSEMBLY`, both `ART_DEF_MOVIE_HZ_SOL_ASSEMBLY` ->
  DC names `ART_DEF_MOVIE_HZ_SOL_ASSEMBLY_DC` since 10:25 (r8-dc); the validator's exception for it - hz_validate.py line 816 and R8-A1 - was asked of r8-tools-val). Any other duplicate is a BAD line (exit 1).
* `integrate.py artcheck` now also checks every model path (NIF, KFM, SHADERNIF, ModelFile) a round-8 art define
  names: delivered in final\ or in the game (`tools\art_catalog.json`: mod and base-game archives and loose art).
  Donor models are listed per batch in `final\MODEL_SUBSTITUTIONS.txt`. Clone 09:20: 530 donor paths (DS 6, DV 18,
  FA 9, FB 9, FC 24, MA 39, MB 38, MC 38, MD 44, MS 78, MU 52, WA 50, WC 79, WI 29, WT 17), 0 delivered, 0 missing.
  `remove` also removes a removed button's `_D` twin.

### 9. Engine

`engine\dllswap.py` already knows `rebuilt7` / `rebuilt7g` (r8-engine, 08:44: `KNOWS_AUTOMATE_PERFORM`); both
variant folders exist. Nothing changed by me.

### Saves

`remove <round-8 batches>` and `uninstall` print: saves made while round 8 was installed hold round-8 technology,
unit, building and other Types and CANNOT be loaded after the removal (for units a hard load error; no tombstones).

## Proofs (Stage A)

Sandbox: `tools\proofs_r7\sbx.py make` from the live game at 09:00 and again 09:52 (2,562 files: rounds 1-7
installed). Clone: `tools\proofs_r7\devclone.py` at 09:00 (all staged batches of that minute: the 20 threads incl.
CW / CG texts, DS DV DG DC DK DF DA, VP VA VB, ZD-ZG, MA-MU, NS NT NV, FA FB FC, YP YS YE, WA WC WI WT, JA, XA - 55 of 56;
KY not yet). In the clone the round-8 weave emitted 316 technologies (0 placeholder keys needed). Proof script:
`tools\proofs_r8\prove_install_r8.py <clone>\HorizonsDev <work> A D B U --sandbox S --snap S.json`.

Assembly in the clone (`assemble.py --keep-going --no-pack-models --standins`, HZ_MOD_ROOT = the sandbox, 09:00-09:22):
every tool step ran; gather 595 files (the round-8 unit, DA's payload, HzTapestry.py patched); pack 2,220 icons,
592 splashes, 402 event pictures (1,435 stand-ins); install plan 3,947 files (1,637 new, 14 changed), DA's patch
"pending", tech unit preflight ok (316 technologies; core technologies require 299 of them; 1,106,602 -> 1,122,932
bytes). Failing steps were CONTENT in flux (validator errors of the batches; 12 project movie defines the authors
renamed since). The proofs used that final\ with DC's Sol Assembly splash define set to the new rule by hand.

| | proof | result (run 3, 10:04-10:16, final code; U from run 2) |
|---|---|---|
| S0 | sandbox = round-7 state | 2,562 of 2,562 |
| A1 | install round 8 on the round-7 game | exit 0; 1,651 files; byte-for-byte verification; tech unit whole; core file 0caa9f5c -> 9c28ee51 |
| A2 | `check --deep` | exit 0; 3,947 of 3,947 same; generation r8; Voyage 5, Garden 5, Concord 5, Chronicle 4 threshold buildings |
| A3 | install again | 0 files |
| A4 | changed against round 7 | 1,638 added, 0 removed, 17 changed: 10 earlier batches' re-homed files (AB AO FW HC HN HP HR OH OW UA), the 2 generated art-define files, the module tech file, the core tech file, HzTapestry.py, CvRandomEventInterface.py, CvVictoryScreen.py (+ its new backup) - list in `tools\proofs_r8\A4_changed_against_r7.txt` |
| A5 | remove all 55 round-8 batches | **= round-7 state, 2,562 of 2,562** (194 files, 752 art-define entries, the pictures, 14 re-home lines, DA's Python; the archived round-7 unit back, core 0caa9f5c) |
| D1 | remove DV alone | refused: VICTORY_HZ_VOYAGE would have no threshold building |
| D2 | remove thread CA alone | refused: it carries 28 texts of technologies that stay |
| D3 | remove DA alone | refused: DC's buildings name VICTORY_HZ_CONCORD |
| D4 | state after the refusals | unchanged, 4,200 of 4,200 |
| B1 | install killed after 10 files | check exit 1 "HALF STATE (the game loads)"; install again completes and verifies |
| B2 | removal killed after the patch came off and 3 files went | check exit 1 HALF STATE; remove again = round-7 state, 2,562 of 2,562 |
| B3 | removal killed after the round-7 module file came back, before its patch | check exit 1 HALF STATE; remove again = round-7 state, 2,562 of 2,562 |
| U1 | install, uninstall | exit 0; every original back, no pack file or backup left; the round-8 saves note printed |

Results also in `tools\proofs_r8\RESULTS_stageA.md`. Earlier runs found and fixed: the round-8 technology buttons
stayed after the swap (now they go with the round-8 module file), a generated art-define entry no file names stayed
(now an entry whose picture the removed batches requested goes with them), the duplicate Sol Assembly define.
Not proven here (needs the game): that the round-8 unit loads, the DA screens and wrappers in play, the saves rule.
Also checked read-only on the REAL game with the real (round-7) final\: `integrate.py check` exit 0, "generation
installed: r7; final/ carries: r7 (round-7 archive ok)".

## Stage B (test stage, item 5 fonts, item 7 guide / names / hints) - 2026-11-15

### `tools\test_stage.py` for round 8

* Round-8 batches need the round-8 tech unit; on a game that holds round 7's unit the test stage SWAPS it in: the
  round-8 module tech file replaces round 7's (kept in `test_stage_manifest.files\swap\`), the round-8 patch is
  applied (it rebuilds from `CIV4TechInfos.xml.pre-horizons.bak`). `remove` reverts the patch, puts the kept core file
  and its backup back, deletes the stage's files and only THEN puts round 7's module file back (no moment without a
  module file for the technologies the core file names); core tech file and module file are verified byte for byte.
  `--r8` forces the round-8 unit without any round-8 batch.
* DA's Python (HzCrescendo*.py, the wrappers, the screen and HzTapestry patches) through `tools\apply_core_patch_da.py`
  (registered for DA); every patched file is in the watched folders and comes back from its copy.
* Religion buttons get a stand-in `_D` twin; the font cells of the staged religions / corporations / properties are
  painted onto the textures AS INSTALLED (round 7's resource cells stay), placeholder signs until the glyph masters
  exist; `remove` puts the kept textures back.

### The stage for the bench (owner `r8-bench`, on the coordinator's word)

The tech unit (swapped in automatically), DA with DS DV DG DC DK DF, and one batch of every NEW kind - with every
batch they name (dependency closure of the staged XML, 2026-11-15 10:40): 31 batches.

| new kind | batch |
|---|---|
| VictoryInfo | DA |
| VoteSourceInfos, VoteInfo | DC |
| ProjectInfo | JA (and the destinies) |
| PropertyInfos | YP |
| SpecialistInfos | YS |
| ReligionInfo | FA |
| CorporationInfo | FC |
| EspionageMissionInfo | YE |
| PromotionInfos, PromotionLineInfos, UnitCombatInfos | NS (with NT) |
| SpawnInfos, HeritageInfos (`HeritageInfos.xml`) | WA |
| ImprovementInfos, BuildInfos, RouteInfos, RouteModelInfos | WI |
| CivicOptionInfos | VP (with VB) |
| named by those | CB CT CL CF CM CV CD CR CU CP CG CC (capstones and stations the destinies name), NT, YS, YP, VB |

Commands, from `<mod>\HorizonsDev`, with the game CLOSED (test_stage refuses while it runs):

    python tools\fingerprint.py take tools\fp_before_teststage_r8.json
    python tools\test_stage.py install CB CT CL CF CM CV CD CR CU CP CG CC DS DV DG DC DK DF DA VP VB NS NT FA FC YP YS YE WA WI JA
    python tools\test_stage.py status
        ... the game tests ...
    python tools\test_stage.py remove
    python tools\fingerprint.py take tools\fp_after_teststage_r8.json
    python tools\fingerprint.py diff tools\fp_before_teststage_r8.json tools\fp_after_teststage_r8.json
    python tools\integrate.py check

Baseline after removal: the diff says `added 0, removed 0, changed 0` (lines "t" = same bytes, other time, are
harmless); `remove` itself ends with "core tech file: VERIFIED byte-identical", "the round-7 module tech file is back
(VERIFIED byte-identical)" and both fonts VERIFIED; `integrate.py check` exits 0 with "generation installed: r7".
`integrate.py install` refuses while a test stage is in place.

Proof on a sandbox of the round-7 game (10:38-10:58, the REAL tools and staging, `HZ_MOD_ROOT`): install of the 31
batches - unit swapped (316 technologies, core file patched), 561 files (439 stand-in pictures; stand-in art defines
for 352 buildings and 132 splashes), DA's patch applied, 23 font cells (FA's 3 religions x 2, FC's 8 corporations x 2,
Preparedness) - then `remove`: **sandbox = round-7 state, 2,562 of 2,562 files** (sbx.py same: added 0, removed 0,
changed 0).

### Item 5: the font cells of religions, corporations and Preparedness

* `tools\core_units.py` addresses cells by CHARACTER CODE (vanilla numbering, ENGINE_FACTS_R8_FAITH 3.1: symbol row r
  = codes 8475 + 25 r): religion TGA t -> 8550 + 2t and 8551 + 2t (holy city), corporation TGA t -> 8650 + 2t and
  8651 + 2t (headquarters), property -> 8775 + FontButtonIndex. The staged XML decides: FA / FB religions TGA 29-34
  (codes 8608-8619, row 5), FC corporations TGA 23-30 (8696-8711, rows 8-9), YP's Preparedness index 16 (8791, row 12
  cell 16) - 29 cells in each texture. A cell must be free in the base texture (the reserved white square, or
  transparent), else it is a problem; no pixel outside the cells may change (checked on the written bytes).
* Pictures: `art\prod\glyph\<id>.png` (20 x 20) + `<id>_16.png` (16 x 16) - ids `hz_rel_<name>`, `hz_corp_<name>`,
  `hz_glyph_preparedness`, round 7's interface (painter `r8-art-world-b`, `art\glyphs_r8.py`, told 10:36); the
  holy-city / headquarters cell takes `<id>_star.png` if painted, else the plain glyph with a small gold star. Until a
  master exists: a placeholder sign (disc / rounded square / diamond in a muted colour; the star cell with the star).
* `integrate.py fonts [--standins]` (assemble passes `--standins`): final's resource, religion, corporation and
  property cells; without `--standins` a placeholder is a FONT PROBLEM (exit 1, the textures are written anyway).
* Round 7's installed textures are archived (`tools\tech_units\r7_fonts`, checked against the round-7 fingerprint);
  `remove` of the last batch with religion / corporation / property cells puts them back (TR gone too: the
  originals); when some stay, the textures are built again from the originals with the cells of what stays.
* Checked: round 7's cells alone rebuild the archived round-7 textures byte for byte; the 29 round-8 cells are all
  free; a picture of rows 3-12 shows the placeholders in their cells.

### Item 7: guide pages, great-people names, hints

* `tools\gen_ky.py` writes batch KY (`staging\KY`, assemble runs it): 53 pages "Crescendo 1-53" (an overview with an
  index, the 20 threads, the 5 destinies, 24 pages of the new areas - units, promotions, faith and firms, society,
  the living world, projects, the Almanac, civics, the Great Filters - the stories and the re-homes); every item with
  the numbers of its staged XML (class, technology, cost, strength) and the first sentence of its own Strategy text;
  53 hints (the batches' `hints_<B>.json` and two of the guide); 227 great-people names (`gp_names_<B>.tsv`, merge
  entries as TY / AG; a name the game has would be left out - none today). `validate_r8.py staging\KY`: 0 errors,
  0 warnings (10:55).
* Older guide pages: `tools\hz_r7_techs.py` reads `content\r8\TECH_PLAN_R8.tsv` (316 technologies), so the generators
  of rounds 1-7 know the technologies of round-8 re-homes; assemble now runs the re-homes (rounds 7 and 8, round 8's
  `accept` then `apply`) BEFORE all guide generators, so a page that lists a re-homed building shows its new
  technology on the first assembly (pages of XX XY OG AG list the 13 re-homed pack buildings).
* Such pages are text no mark can describe: a round-8 install therefore ARCHIVES every file of an earlier round it
  replaces (`HZ\backups\r7_state\` + `state.json`; in a sandbox `<sandbox>\backups_r7_state`), and `remove` of the last
  round-8 batch puts each back byte for byte before round 7's tech unit returns; uninstall deletes the archive.
  To be proved in Stage C with the full assembly (the Stage A proof had no changed guide page).

### No round-8 picture replaces a file of the round-7 game (coordinator, 11:05)

* `art\build_art.py`: every round-8 picture's own path (button, `_D` twin, splash, event picture - painted or stand-in,
  the path is the same) is compared with the files of the round-7 game: its loose files
  (`tools\fingerprint_after_install_r7.json`) and what the archives and the base game hold (`tools\art_catalog.json`; a
  loose file would override those too). A building icon or a splash - whose art define the build generates - is then
  written as `<id>_<batch>.dds` and its define points at it; any other picture (its path is written in the batch's own
  XML: units, promotions, religions, corporations, events ...) is a BAD line of `pack` (exit 1) - the batch renames its
  id. `python art\build_art.py collisions` lists them.
* `integrate.py gather`: a file a round-8 batch delivers itself (`staging\<B>\Assets\art`: models ...) with the path of
  a round-7 file stops the gather (BAD). Fonts are the planned exception (the font unit).
* Found for the whole round, 11:10: 1,435 round-8 pictures checked against 49,681 files - **0 renamed, 0 BAD**; 0
  delivered art files yet. (The Sol Assembly picture never shared a file: the old one is `sol_assembly.dds`, DC's
  `hz_sol_assembly.dds`; only the define name clashed, settled with `_DC`.) Checked with fake round-7 files: a
  building's icon and splash are renamed `hz_sol_assembly_dc.dds`, an event picture and a religion button are BAD.

### What the tools write where, and how much (for the disk)

| step | where | about |
|---|---|---|
| test stage | the game: `Assets\Modules\Horizons`, `XML\GameText\...\Horizons`, `art\...\Horizons` (561 files), `Python\Contrib\HzCrescendo*.py`; `HZ\tools\test_stage_manifest*` (kept copies of Assets\Python, XML\Technologies, res\Fonts) | 30 MB in the game, 15 MB kept copies (estimated) |
| assemble | `HZ\final` (rebuilt each time), `HZ\staging\DA` (re-home merge files), `HZ\staging\KY`, `art\prod\.packcache`, `art\prod_standin` | final\ 200 MB; pack cache +60 MB; stand-ins 10 MB |
| real install | the game: +1,638 files in the pack's folders (today 133 MB for rounds 1-7), new backups (`CvVictoryScreen.py.pre-horizons.bak`); `HZ\backups\r7_state` (the files of earlier rounds it replaces) | +70 MB in the game, about 5 MB archive |
| art build (Stage C) | masters `art\prod\icon / splash / event / glyph` of about 1,450 round-8 pictures | about 120 MB |
| proofs | one sandbox (150 MB) and one working clone (1.1 GB with its final\) in the session scratchpad, deleted after each proof | 1.3 GB at the peak |

## Stage C, part 1 (the art build of what is painted) - 2026-11-15 11:10-11:45

* Rendered into `art\prod` with `build_art.py render --batch=... --procs 3` (finished modules only; CH CR CU CP CN CB CW
  CD DK DF stay stand-ins until their painters finish): **883 icons** (incl. promotions and unit combats) of NS NT NV
  VA VB VP MA MB MC MD MS MU FA FB FC YP YS WA WC WI WT JA XA CA CS CT CI CL CF CM CV CZ CG CC CO DS DV DG DC, 11:11-11:25,
  0 failures. Splashes: 3 of 137, events: 0 of 72 - STOPPED because C: fell below 1 GB free (11:30 and 11:37; the
  render runs under a guard that stops it at 1 GB: `scratchpad\render_r8b.ps1`). To finish (about 90 MB):
  `set PAINT_MODE=splash` + `python art\build_art.py render --batch=CA,CS,CT,CI,CL,CF,CM,CV,CZ,CG,CC,CO,DS,DV,DG,DC,FA,FB,WT,JA,XA --procs 3`,
  then `PAINT_MODE=event` with `--batch=ZD,ZE,ZF,ZG,DS,DV,DG,DC`.
* Glyphs: `art\glyphs_r8.py` had written its 58 files (15 signs, plain + star, 20 and 16 px) at 11:01; the font plan
  now takes all 29 cells from them (no placeholder left).
* Collision check after the render: 0 renamed, 0 BAD.
* `test_stage.py` now shows the PAINTED pictures of the staged round-8 batches: `build_art.pack_subset` packs them into
  a scratch folder exactly as `pack` would (buttons, `_D` twins, splashes with their generated movie defines, building
  button defines, events), and the test stage copies those instead of stand-ins (`--standins-only` keeps the old
  way); the scratch folder is deleted after the install. Its sandbox proof waits for disk space (about 250 MB).
* KY's guide pages need no picture (concept pages have none, as TY's). WA's re-skins and WI / WT's models are not
  made this round: the donor models stay (`final\MODEL_SUBSTITUTIONS.txt` of the Stage A run listed them).
* Written by part 1: `art\prod\icon` +11 MB (883 masters), `art\prod\splash` +2 MB (3 masters).

## Stage C (the whole art build, the bench stage with real pictures, the final assembly) - 2026-11-15 12:00-15:00

### The art build of all 18 painter modules

* `build_art.py render --batch=<every round-8 batch> --procs 3` per mode, under a guard that stops it below 1 GB free
  (`scratchpad\render_r8c.ps1`): icons 235 more (12:03-12:06; 883 earlier), splashes 189 (12:06-13:37), event pictures
  122 (13:37-14:17) - 0 errors. `build_art.py status --r8`: icons 1,138 needed = 1,118 rendered + 20 aliases ready;
  splashes 195 of 195; events 122 of 122; **no stand-in left**. Not painted by decision: WA's 18 re-skins and WI / WT's
  13 models - their art defines keep the game's donor models (all 530 donor paths exist, 0 missing).
* Font signs: `art\glyphs_r8.py` (58 files, 15 signs plain + star, 20 and 16 px) - all 29 cells take them.
* Collision check (`build_art.py collisions`): 1,435 round-8 pictures against 49,681 files of the round-7 game and its
  archives - 0 renamed, 0 BAD; 0 files delivered by the batches.
* Written: `art\prod\icon` +14 MB, `splash` +100 MB, `event` +12 MB (masters); `art\prod\.packcache` grows by the
  compressed copies at the next pack.

### The bench stage with real pictures and real glyphs

`test_stage.py` packs the PAINTED pictures of the staged round-8 batches - and the buttons of all 316 round-8
technologies, which the round-8 tech unit names - exactly as the art build packs them (`build_art.pack_subset`), and
installs those instead of stand-ins; the generated building and splash defines point at them. Font cells take the
painted glyphs.

Proof on a sandbox of the round-7 game (14:20-14:30), the bench's own command sequence with `HZ_MOD_ROOT`:
fingerprint 2,562 files; install of the 31 batches - 1,045 files, **923 pictures, all 923 painted, 0 stand-ins**, 484
generated art defines with their painted picture, the round-8 unit swapped in, DA's Python, 23 font cells; status;
remove - core tech file, round-7 module tech file and both fonts VERIFIED byte-identical; fingerprint again and
`fingerprint.py diff`: **added 0, removed 0, changed 0, unchanged 2,562**.

**For the bench owner (`r8-bench`), the moment of truth** - from `<mod>\HorizonsDev`, the game CLOSED:

    install:   python tools\test_stage.py install CB CT CL CF CM CV CD CR CU CP CG CC DS DV DG DC DK DF DA VP VB NS NT FA FC YP YS YE WA WI JA
    remove:    python tools\test_stage.py remove
    baseline:  python tools\fingerprint.py take tools\fp_before_teststage_r8.json            (BEFORE the install)
               python tools\fingerprint.py take tools\fp_after_teststage_r8.json             (AFTER the remove)
               python tools\fingerprint.py diff tools\fp_before_teststage_r8.json tools\fp_after_teststage_r8.json
               -> must end "added 0, removed 0, changed 0" (lines "t" = same bytes, other time, are harmless)

### The final assembly (14:22-14:41, the REAL HorizonsDev; nothing of the game written)

`python tools\assemble.py --keep-going --no-weave --no-pack-models` (the weave is final since 09:37; the round-6
models as staged). Every tool step ran: the re-homes (round 7 unchanged; round 8: 69 accepted rows - 55 merge entries
into `staging\DA`, 13 marked lines, Svalbard in round 7's merge entry), the guide pages (KY regenerated; AG OG XX now
show the round-8 technologies of the re-homed buildings), DA's tables, gather, pack (no MISSING, no BAD; the one
MOVIE DEFINE rename `ART_DEF_MOVIE_HZ_SOL_ASSEMBLY_DC`), fonts (17 resource cells + 29 round-8 cells, all painted),
**art check 0 problems** (63 models verified, 530 donor model paths, 0 unreferenced files), map, install plan.
Failing steps - content and validator, not the install:
* VP: `CIVIC_HZ_BEYOND_THE_CRADLE` names DV's staged seedships and dock (7 x R8-C1 "a civic may only name LIVE
  types": civics load before units - a name not yet loaded resolves to nothing or to another Type);
* TB (validated with `validate_r8.py`): Svalbard "proposed by two batches" - the round-8 row replaces round 7's by
  decision (r8-tools-val told);
* the validation of `final\` (534 errors: the validator is not calibrated for a final\ that holds the round-8 tech file
  and every batch at once - "technology is not in the round-7 plan" 175, "Type is also defined by staged batch" ...).
  The per-batch validations are the gate.
* assemble now validates EVERY earlier batch with `validate_r8.py` when round 8 is staged (AG's guide pages name
  round-8 technologies: 3 false errors with the live validator, 0 with validate_r8).

Install plan of that final\ against the live game: 3,952 files - 2,290 same, **1,642 new, 20 replaced**: the 10 files
of earlier batches with re-homed lines (AB AO FW HC HN HP HR OH OW UA), round 7's merge file
`zDepend_Horizons_TX_CIV4BuildingInfos.xml` (Svalbard), the two generated art-define files, the module tech file
(141 -> 316 technologies), HzTapestry.py, the guide texts of AG OG XX, and the two fonts (backups exist); 0 pruned.
Then the Python patches (DA: 14 wrappers, the victory screen, HzTapestry) and the core tech patch (944 core
technologies, 299 of them now require round-8 technologies; core file 1,106,602 -> 1,122,932 bytes).

### The Stage C proof (14:35-14:53): the REAL final\ on a sandbox of the round-7 game

`python tools\proofs_r8\prove_install_r8.py <HZ> <work> A D B U --sandbox S --snap S.json` - the real tools, the real
final\ of the final assembly, no clone. **15 proofs, 0 failed.** The install archived the 17 files of earlier rounds
it replaced (`backups_r7_state` in the sandbox); the removal put the three guide texts AG OG XX back from it ("back as
round 7 had it"; the other 14 were already back through their marks and DA's revert), the archived round-7 fonts and
the archived round-7 tech unit - **2,562 of 2,562 files identical**. Results: `tools\proofs_r8\RESULTS_stageC.md`,
`A4_changed_against_r7_stageC.txt`. The sandbox and every proof folder are deleted.

| proof | result | detail |
|---|---|---|
| S0 the sandbox is the round-7 state | PASS | 2562 of 2562 files identical |
| A1 install round 8 | PASS | exit 0; installed 1662 files; core tech file 0caa9f5c -> 9c28ee51 |
| A2 check --deep | PASS | exit 0; files: 3952  {'same': 3952}; generation generation installed: r8; final/ carries: r8; victories VICTORY_HZ_VOYAGE 5, VICTORY_HZ_GARDEN 5, VICTORY_HZ_CONCORD 5, VICTORY_HZ_CHRONICLE 4 |
| A3 install again | PASS | exit 0; installed 0 files |
| A4 what changed against round 7 | PASS | added 1661, removed 0, changed 23: Horizons_AB_CIV4BuildingInfos.xml, Horizons_AO_CIV4BuildingInfos.xml, Horizons_CIV4ArtDefines_Building.xml, Horizons_CIV4ArtDefines_Movie.xml, Horizons_FW_CIV4BuildingInfos.xml, Horizons_HC_CIV4BuildingInfos.xml, Horizons_HN_CIV4BuildingInfos.xml, Horizons_HP_CIV4BuildingInfos.xml, Horizons_HR_CIV4BuildingInfos.xml, Horizons_OH_CIV4BuildingInfos.xml, Horizons_OW_CIV4BuildingInfos.xml, Horizons_TX_CIV4TechInfos.xml, Horizons_UA_CIV4UnitInfos.xml, zDepend_Horizons_TX_CIV4BuildingInfos.xml ... |
| A5 remove every round-8 batch = round-7 state | PASS | exit 0; removed 199 files of batches; 2562 of 2562 files identical; tech unit swapped back |
| D1 remove DV alone | PASS | exit 1; victories: VICTORY_HZ_VOYAGE has no threshold building in the pack - every team would win it at turn 11 (batch DA ships only with DV DG DC DK) |
| D2 remove thread CA alone | PASS | exit 1; Horizons_CA_CIV4GameText.xml carries 28 texts of technologies that stay installed: TXT_KEY_TECH_HZ_BALL_GAMES, TXT_KEY_TECH_HZ_BALL_GAMES_PEDIA, TXT_KEY_TECH_HZ |
| D3 remove DA alone | PASS | exit 1; Horizons_DC_CIV4BuildingInfos.xml refers to 1 Types / Python functions of the removed batches: VICTORY_HZ_CONCORD |
| D4 state unchanged after the refusals | PASS | 4223 of 4223 files identical |
| B1 install killed after 10 files: check | PASS | kill exit 9; check exit 1; HALF STATE (the game loads): the module tech file Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos. |
| B1 install again completes | PASS | exit 0 |
| B2 removal killed after the patch came off and 3 files went; remove again = round-7 state | PASS | kill exit 9; check exit 1 (HALF STATE (the game loads): the module tech file Assets\Mod); remove again exit 0; 2562 of 2562 files identical |
| B3 removal killed after the round-7 module file came back (before its patch); remove again = round-7 state | PASS | kill exit 9; check exit 1 (HALF STATE (the game loads): the module tech file Assets\Mod); remove again exit 0; 2562 of 2562 files identical |
| U1 uninstall from round 8 | PASS | exit 0; 0 originals restored differently []; 0 pack files / backups left []; saves note printed |

### What the real install will change in the game (that final\, measured against the live game at 14:55)

* 1,642 NEW files, 61.4 MB, in the pack's folders (Modules, GameText, buttons, movies, event pictures) and
  `Python\Contrib\HzCrescendo.py`, `HzCrescendoData.py`; 20 files REPLACED (+0.4 MB): 13 module files of earlier
  rounds (re-homed lines, the generated art defines, the module tech file 141 -> 316 technologies, round 7's merge file),
  3 guide texts (AG OG XX), HzTapestry.py and the two fonts (their originals are kept as before).
* Patched in place: `EntryPoints\CvRandomEventInterface.py` (14 wrappers), `Screens\CvVictoryScreen.py` (+ a new
  `.pre-horizons.bak`), `XML\Technologies\CIV4TechInfos.xml` (round 8's patch: 1,113,000 -> 1,122,932 bytes; its
  backup stays the original).
* Outside the game: `HZ\backups\r7_state\` (the 17 replaced files of earlier rounds, a few MB), kept until round 8 is
  removed or the pack uninstalled.
* Saves made with round 8 cannot be loaded after a removal of round 8 (units: a hard load error) - remove, uninstall
  and this file say so. Engine: the round-8 victories need `rebuilt7` / `rebuilt7g` installed before a save with round
  8 is loaded (checklist 6); religion and corporation glyphs show only with `rebuilt7g` (G1).


### The clean final assembly (15:00)

`python tools\assemble.py --no-weave --no-pack-models` (WITHOUT `--keep-going`): **exit 0, "assembly complete"** after
the validator fixes of 14:36. One tool change: the validation of the assembled `final\` is skipped for round 8
(validate_r8.py is not calibrated for an assembled final\: 527 false errors on the proven assembly; every batch of
rounds 6, 7 and 8 is validated on its own, which is the gate). `final\` = the assembly of the Stage C proof except
ONE file: `Python\Contrib\HzCrescendoData.py`, whose header comment carries its generation time (14:23 -> 15:00;
with the old stamp put back the bytes are identical) - so the proof was not repeated. Install plan unchanged: 3,952
files, 1,642 new, 20 replaced.

## THE REAL INSTALL (2026-11-15 15:25, on the coordinator's GO)

* Preconditions: no Civilization IV process, `bench.py status` dirty False, C: 80 GB free, no test stage.
* Engine: `python engine\dllswap.py use rebuilt7g` - in use rebuilt7g (sha1 e8f88e9b500d; was rebuilt6).
* `tools\fingerprint_before_install_r8.json` (4,889 files), `python tools\integrate.py install` (exit 0, 2 min 17 s):
  round 7's core patch off, 17 files of earlier rounds archived in `HZ\backups\r7_state` (1.2 MB), 1,662 files copied
  (1,642 new, 20 replaced; fonts with backup), LD / AY / TX / DA / core-patch-table Python patches, the round-8 core
  patch (core tech file sha 9c28ee51, 1,122,932 bytes); verified 3,952 files byte for byte, tech unit whole.
* `python tools\integrate.py check --deep`: exit 0 - 3,952 of 3,952 same, generation r8, round-7 archive ok, fonts =
  the assembled textures, Voyage 5 / Garden 5 / Concord 5 / Chronicle 4 threshold buildings.
* `tools\fingerprint_after_install_r8.json` (6,532 files); diff: added 1,643, removed 0, changed 23 (the 20 replaced files,
  CvRandomEventInterface.py, CvVictoryScreen.py, CIV4TechInfos.xml; added = 1,642 + CvVictoryScreen.py.pre-horizons.bak).
* To take round 8 out again (game closed) - the round-7 state byte for byte, as proved on the sandbox:

      python tools\integrate.py remove CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB MC MD MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA KY

  (the engine separately: `python engine\dllswap.py use rebuilt6`). Saves made with round 8 do not load after it.

## The follow-up update: WA's 18 re-skins, WI / WT's 13 improvement models (2026-11-15 18:00-19:48; NOT installed)

**What it does to the game** (final\ against the kept 15:46 final, and `integrate.py check` against the live game:
new 72, CHANGE 4, prune 0 - the same lists):
* adds 72 files and 33 folders (`art\Units\Horizons`, its `Animals`, 31 model folders): 46 in 18 folders `Assets\art\Units\Horizons\Animals\<key>\` (WA: `hz_<key>.nif` +
  its textures; coyote, leopard, puma and sperm whale also an `_fx.nif`), 26 in 13 folders
  `Assets\art\Terrain\Horizons\hz_impr_<name>\` (WI 4, WT 9: one .nif + one .dds each). Every path:
  `tools\proofs_r8\U1_update_against_1546.txt`.
* replaces 4: `Modules\Horizons\Horizons_WA_CIV4ArtDefines_Unit.xml` (the 18 animals name their re-skins, NIF /
  SHADERNIF), `Horizons_WI_CIV4ArtDefines_Improvement.xml` + `Horizons_WT_CIV4ArtDefines_Improvement.xml` (13
  improvements: own model, fScale 1.0, no KFM), `XML\GameText\Modules\Horizons\Horizons_OG_CIV4GameText.xml` (two
  technology names in the orbital guide: the installed text says "Hz Ecopoiesis" / "Hz Cycler Orbits" because the
  guide generator read the names from the game before round 8 was in it; now "Ecopoiesis" / "Cycler Orbits". Its
  round-7 version stays archived in `HZ\backups\r7_state`; the install does not archive it again).
* removes nothing. Engine, tech unit, fonts and every Python patch unchanged (the install finds each "already applied").

**Tool changes for it:**
* `integrate.py gather`: before anything is copied, every delivered model and texture of every batch is checked by
  the 3D kit, and gather stops (BAD) on a failure: `nifkit.verify` on every .nif - a re-skin folder
  (`art/Units/Horizons/Animals/<key>`) instead with the re-skin kit's own check against its donor
  (`art3d\scenes\_r8_gfx_animals_common.check_reskin`: equal to `art3d\out\hz_r8_wa_<key>`, differs from the donor only
  in texture names / pixels, `nifkit.verify` finds exactly the donor's findings - skinned unit models have bone shapes
  without uv sets, which plain `verify` rejects in the game's own working donors -, every texture beside it); and
  `texkit.verify_dds` on every .dds. 19:41: 98 models (18 re-skin folders), 130 textures (37 round 8, 93 earlier), 0
  problems. Gather now also prints the collision line: "72 checked, none has the path of a file of the round-7 game or
  its archives (49,681 known)".
* `integrate.py artcheck`: re-skins checked against their donors (18, 0 failing); SHADERNIF counts as a reference;
  textures a re-skin names count as used. 0 problems, 0 unreferenced files.
* `integrate.py`: `HZ_FINAL_ROOT=<folder>` installs / checks another assembled final (default `HZ\final`); with it the
  install's last check does not compare the game with staging's (newer) models.
* `rehome_model.py` (VERSION 7): with round 8 installed, a re-home row's old_tech means the value before the installed
  `zDepend_Horizons_DA_*` entries too (as for TX's), and the pack's own Python (HzAtlas, HzTapestry, HzCrescendo,
  HzCrescendoData) is no longer "the mod's Python" (installed HzCrescendoData.py names the Lunar Ark). Without this the
  assembly refused 16 re-homes and forbade one.
* `assemble.py`: HzCrescendoData.py keeps its earlier bytes when only its time-stamp line changed.
* `HZ\backups\final_r8_1546` (200 MB): copy of the final installed at 15:46 (`check --deep` against the live game with
  `HZ_FINAL_ROOT` = it: 3,952 of 3,952 same).

**Assembly**: `python tools\assemble.py --no-weave --no-pack-models` exit 0 (19:48, no `--keep-going`; the same final
byte for byte as the proved one, 4,034 files).

**Proof** (19:22-19:28; `python tools\proofs_r8\prove_update_r8.py <work> --sandbox S`; a sandbox copied from the live
game, the real tools and final\): **5 proofs, 0 failed** (`tools\proofs_r8\RESULTS_update.md`). Sandbox and work
folder deleted.

| proof | result | detail |
|---|---|---|
| U0 the sandbox is the 15:46 install | PASS | 4,205 of 4,205 files as `fingerprint_after_install_r8.json` |
| U1 install the update | PASS | exit 0; check --deep exit 0 (4,024 same); added the 72, changed the 4, nothing else |
| U2 take the update back (`HZ_FINAL_ROOT` = the kept final; install) | PASS | exit 0; 72 pruned; check --deep exit 0; = U0 byte for byte (4,223 files); the 34 folders it made gone |
| U3 the update again | PASS | = U1 byte for byte |
| U4 remove every round-8 batch | PASS | = round 7 (`fingerprint_before_install_r8.json`): 2,562 of 2,562 files; folders gone; no archive, no journal |

**The real update** (on the coordinator's word: game closed, bench idle; from HorizonsDev):

    python tools\fingerprint.py take tools\fingerprint_before_update_r8.json
    python tools\integrate.py install
    python tools\integrate.py check --deep
    python tools\fingerprint.py take tools\fingerprint_after_update_r8.json

**Taking the update alone back** (to the 15:46 state; the 72 files go to `HZ\backups\pruned_<time>`), PowerShell:

    $env:HZ_FINAL_ROOT = "C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\backups\final_r8_1546"
    python tools\integrate.py install
    Remove-Item Env:HZ_FINAL_ROOT

`final\` stays the update: a later plain `install` brings it back. Removing round 8 works from either state (U4).

**20:05-20:34, WC rides along** (coordinator): WC's generator gave each of its 24 culture units its own
`UNITCOMBAT_HZ_CULTURE_<X>` sub-combat (24 `<SubCombatType>` lines, only `Horizons_WC_CIV4UnitInfos.xml`). Before:
the real game read-only - `check --deep` with `HZ_FINAL_ROOT` = the kept 15:46 final exit 0 (3,952 of 3,952 same)
and `fingerprint.py` against `fingerprint_after_install_r8.json`: 6,532 of 6,532 unchanged, nothing added or removed
(the installed files are the 15:46 install). Re-assembled without `--keep-going`: exit 0; final\ differs from the
19:48 one in that file alone. **The update is now 72 added + 5 replaced** (the 4 above + the WC unit file), nothing
removed. The whole proof again: **5 of 5 PASS** (U1 changed exactly those 5; U2 = the 15:46 state byte for byte; U4
= round 7, 2,562 files). `RESULTS_update.md` and `U1_update_against_1546.txt` are this run's; sandbox deleted.

**THE UPDATE IS INSTALLED (2026-11-15 21:09, coordinator's GO).** Preconditions: no game process, bench dirty False
and nothing running, 234 GB free, engine rebuilt7g (unchanged). `integrate.py install` exit 0 (43 s; 77 files: 72 new
+ 5 refreshed, 0 pruned, verified 4,024 byte for byte); `check --deep` exit 0 (4,024 same, generation r8, archive ok).
`tools\fingerprint_after_update_r8.json` (6,604 files) against `fingerprint_after_install_r8.json`: added 72 (= the
proved list), changed 5 (the WA / WC / WI / WT files and the OG guide text), removed 0; HzTapestry.py touched only
(same bytes, rewritten by the TX / DA patch steps). Take-back: the `HZ_FINAL_ROOT` commands above.

### The second update: 7 reworked art files (2026-11-15 22:50-23:23; NOT installed)

* `HZ\backups\final_r8_2109` (copy of the final installed at 21:09; `check --deep` against the game with it: 4,024 same).
* Re-assembled (exit 0, no `--keep-going`; 3D kit: 98 models, 130 textures, 0 problems). Against the 21:09 install:
  **7 replaced, 0 added, 0 removed** - hz_irish_elk_antlers.dds and the .nif + .dds of hz_impr_salt_pans,
  hz_impr_tundra_meadow, hz_impr_boreal_woodland (`tools\proofs_r8\U1_update2_against_2109.txt`).
* **Bug found by the proof and fixed**: `archive_r7_state` archived those 7 round-8 files as "round 7's" (no batch code
  in their names), so a removal of round 8 put them back (U4 FAIL, 23:18). It now archives only files the round-7
  game had (`tools\fingerprint_after_install_r7.json`; the 17 real archived files all qualify) and never a round-8
  delivered art file. The real game was never affected (the 21:09 install replaced no such file; archive still 17).
* Proof (`prove_update_r8.py <work> --sandbox S --kept HZ\backups\final_r8_2109 --base-fp
  fingerprint_after_update_r8.json`): **5 of 5 PASS** (`RESULTS_update2.md`): U0 = the 21:09 install (4,277 files);
  U1 changed exactly the 7; U2 take-back = U0 byte for byte; U4 removal = round 7 (2,562 files). Sandbox deleted.
* Install (word from the coordinator): `python tools\integrate.py install` + `check --deep`. Take-back to 21:09:
  `$env:HZ_FINAL_ROOT="<HZ>\backups\final_r8_2109"; python tools\integrate.py install; Remove-Item Env:HZ_FINAL_ROOT`.
* **INSTALLED 2026-11-16 01:25** (coordinator's GO; game closed, bench dirty False, engine rebuilt7g): game = the 21:09
  install before (check --deep with the kept final, exit 0); install exit 0 (7 files refreshed, 0 pruned, round-7
  archive still 17); `check --deep` exit 0 (4,024 same). `tools\fingerprint_after_update2_r8.json` against
  `fingerprint_after_update_r8.json`: 0 added, 0 removed, the 7 art files - 3 by size, 4 same-size ones "?" (art is not
  hashed there); sha256 shows all 7 differ from the 21:09 copies and equal final's; HzTapestry.py touched only.

## Open, and what the others should know

* Before the real install: VP's `CIVIC_HZ_BEYOND_THE_CRADLE` names DV's staged seedships and dock (7 x R8-C1); TB's
  Svalbard "proposed by two batches" (validator, r8-tools-val told). A real `assemble.py` without `--keep-going` stops
  at the first of them. Then `python tools\assemble.py --no-weave --no-pack-models` and, on the coordinator's word,
  `python tools\integrate.py install` with the game closed and no test stage in place.
* Round 7's guide (`gen_ty.py`, batch TY) is deliberately NOT told about round 8: it still says Svalbard comes with
  Conservation Biology; the KY page "Buildings that moved" says Gene Banks.
* `HeritageInfos.xml` (WA) merges live heritage Types: the live validator calls that an ERROR ("Type already exists").
* The validation of `final\` with `validate_r8.py` is not calibrated for round 8 (534 false errors at 14:40).
* 15:40 (r8-gfx-animals): WA now ships 46 re-skin files in `staging\WA\Assets\art\Units\Horizons\Animals\`. `integrate.py` has `art\Units\Horizons` in PRUNE_DIRS (install keeps it exactly final's; remove and art_refs know it) and in the folders `uninstall` deletes; `proofs_r7\sbx.py` copies it. Not installed yet (the live game has no such folder): a new assemble + install carries them when the coordinator adopts them. Collision check: 72 delivered files, 0 replace a round-7 file. 19:48: assembled and proved - see "The follow-up update" above.

## For the next round (round 9 builds on these tools)

What is hard-wired to round 8 (search for `R8_`, `r8`, `'DA'`, `'CA'`):
* `tools\integrate.py`: `R7_BATCHES` / `R8_BATCHES` are slices of `BATCHES` at `'TX'` and `'CA'` - a round 9 needs its
  own slice and every "earlier round" test reads `R7_BATCHES` + `R8_BATCHES`; `VICTORY_BATCH = 'DA'`,
  `VICTORY_CARRIERS`, `REHOME_OWNERS`, `PATCH_PAYLOAD` / `TOOL_PATCHES` (DA), `SAVE_NOTE_R8`, `PACK_FILES`
  (HzCrescendo*), `RESKIN_ROOT`. The earlier-round archive is ONE generation: `backups\r7_state` (`archive_r7_state`,
  `restore_r7_state`) = the files of round 7 that round 8 replaced; a round 9 needs `r8_state` (keyed on a round-8
  fingerprint) or a generic per-round archive. The tech unit knows two generations (`unit_round_for`,
  `swap_back_needed`, `core_units.weave_out(wdir, rnd)`, archive `tools\tech_units\r7`): archive round 8's unit
  (`core_units.py archive-r7` is the pattern) before a round 9 weave replaces it. Font cells: `core_units.FONT_KINDS`
  / `CODE_BASE` and the archived fonts `tools\tech_units\r7_fonts`.
* `tools\assemble.py`: the round-8 block (`gen_da_data.py`, `gen_ky.py`, the r8 weave in place of r7's,
  `rehomes(r7, r8)`, every earlier batch validated with `validate_r8.py`, the validation of `final\` skipped for round
  8 - it gives ~530 false errors).
* `tools\test_stage.py`: `--r8`, the unit swap, DA's patches, `_D` religion twins, `pack_subset` of round-8 batches.
* `tools\rehome_model.py`: `REHOME_MERGE_FILES = ('zdepend_horizons_tx_', 'zdepend_horizons_da_')` and `PACK_PY` -
  add a round-9 merge file and Python file, or rows read the installed re-home as "the present tech" and refuse.
* `art\build_art.py`: `R8_BATCHES`, `R8_MODES`, `R8_ID_KINDS`, `r7_game_files` (collision base =
  `tools\fingerprint_after_install_r7.json` + `tools\art_catalog.json`; for round 9 use the round-8 fingerprint).
  The gather collision check (`r7_art_files`) has the same base.
* Validator (`tools\validate_r8.py`, `hz_validate_r8.py`, `hz_r8.py`; r8-tools-val's): the round-8 plan of 175 new
  technologies and its rules; it judges without the installed `Horizons` module (`HZ_EXCLUDE`).
* `tools\hz_r7_techs.py`: PLAN switches to `content\r8\TECH_PLAN_R8.tsv` when it exists.

Lessons of 2026-11-15/16:
* **Bug fixed (second update, 23:18)**: `archive_r7_state` saved round-8 files that an update replaced (delivered
  models / textures carry no batch code in their names) into the round-7 archive as "round 7's", and a removal of
  round 8 then put them back. It now archives only files `tools\fingerprint_after_install_r7.json` knows and never a
  round-8 delivered art file. Any per-round archive must be keyed on what the earlier round really had.
* `tools\fingerprint.py` hashes only `Assets\Python`, `Modules`, `XML`, `res` and `PrivateMaps`: art files are
  compared by size and time, so a replaced texture of the same size shows as "?" - confirm such files with sha256
  against `final\` (as done for update 2) or add `assets/art/` to `DEEP` (slower: the art folders are large).
* A generated guide that reads names from the live game writes "Hz <Type>" for technologies of a round not yet
  installed (OG's guide at the first round-8 install; corrected by update 1) - read the staged texts too.
* An update is: keep a copy of the installed final (`backups\final_<round>_<hhmm>`), assemble, prove with
  `tools\proofs_r8\prove_update_r8.py <work> --sandbox S --kept <kept final> --base-fp <fingerprint of that install>`
  (U0-U4: base, install, take-back, again, removal = the round before), then install; take-back = `HZ_FINAL_ROOT`.
* Re-skins (copies of game unit models with other textures) fail plain `nifkit.verify` (bone shapes without uv sets):
  check them against their donor (`check_reskin`), as gather and `artcheck` now do.
* Bash heredocs and some writers turned `\a \b \f \r` in Markdown into control characters (R8_TOOLS.md and
  README.md were repaired on 2026-11-15/16): write such text with the Write / Edit tools.
