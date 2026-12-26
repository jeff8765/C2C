# Round 6 "Atlas" - what changed in the pack's tools (2026-11-13)

The two commands are unchanged:

    python tools\assemble.py            (add --keep-going for a dry run that reports every failing step)
    python tools\integrate.py install

Backups of every tool from before this round: `tools\*.py.bak_r6t`, `art\build_art.py.bak_r6t` (the 3D engineer's
earlier edits of `integrate.py` / `test_stage.py` are kept in `*.bak_r6`). New: `tools\core_patch.py`.

## What changed and why

### `tools\hz_validate.py`

* **Natural wonders.** `*_CIV4FeatureInfos.xml` and `*_CIV4ArtDefines_Feature.xml` are new kinds; the old "the game will
  not load it" warning was wrong (ENGINE_FACTS_R6 A1). FeatureInfo checks:
  * tag paths against the live features (core + Pepper2000). `YieldChanges/iYield` is accepted: SetYields reads the
    values by position, whatever their names (CvXMLLoadUtilitySet.cpp 1980ff). `bCoastalOnly` / `bRequiresRiver` are
    read by the DLL too;
  * naming: `FEATURE_PLATY_HZ_NW_<NAME>`, `TXT_KEY_FEATURE_HZ_NW_<NAME>` / `_PEDIA`, `ART_DEF_FEATURE_HZ_NW_<NAME>`;
  * `<iAppearance>-1` is REQUIRED (bench finding: `CvGame::normalizeAddExtras` plants, around every start, the first
    feature with iAppearance > -1 and food + production > 0 - default 0 - and the Maelstrom appeared 17 times on one
    map). Food + production yield must be at least 1 (`normalizeRemoveBadFeatures` deletes a feature with neither near
    the starts);
  * forbidden tags `iDisappearance iGrowth iSpread bImpassable bAddsFreshWater`; tags outside the guide's list get a WARN;
  * terrains: each must be a live TerrainInfo; never TERRAIN_SUN / TERRAIN_ORBIT (or any impassable terrain), PEAK, HILL
    or NONE; no Earth terrain mixed with space terrain; one body per space wonder (WARN); water and land mixed (WARN);
    terrains of maps no longer in use (WARN);
  * yields: exactly three integers. The total gets a WARN outside the guide's range (Earth 2-5, peak-like up to 6,
    space 3-6);
  * the popup text: 70-120 words (WARN).
  The feature art-define file is XSD-validated. Its model, its buttons and every texture the .nif names must exist.
  Files are looked for in the game's art catalogue, the batch's own `Assets\art`, any staged batch's `Assets\art`,
  `final\Assets\art` and loose files in the mod. When the run includes generated art defines (final/), every feature
  needs its feature art define and its discovery picture `ART_DEF_MOVIE_HZ_NW_<NAME>`. Before pack_models.py has run,
  one WARN per file says the feature art defines are not staged yet.
* **Cross-batch identifiers.** Types and text keys defined by the OTHER staged batches (`staging\<XX>`) count as known.
  A Type or text key defined in two batches is an ERROR. When the run is `final\` this is off, because final is
  complete on its own. Text keys used only by a batch's own Python (`staging\AY\Python`, `final\Assets\Python`) count
  as referenced.
* **Python hooks** (`PythonCanDo`, `PythonCallback`, `PythonHelp` ... on events and triggers): the function must be a
  top-level function of `CvRandomEventInterface.py` AFTER the staged core-patch scripts have run on a scratch copy of
  the mod's Python (`integrate.patched_hooks`). The copy is built from the `.pre-horizons.bak` originals, so neither
  the installed pack nor a test install counts; each script runs `apply --root <scratch>` and the patched file is
  read. So the patch itself is asked: a function that only an older version of the patch added (AY keeps those in
  OLD_PATCHES), or that a failing patch would add, is an error, and the message names a script that failed. Scripts
  without a `--root` option (round 2's `apply_core_patch_ld.py` takes a positional root) are never run there.
  Text keys named inside embedded `<Python>` code count as referenced.
* **core_patch_<B>.tsv**: each row is checked (coord row: a staged or live civilization, numeric and in-range
  coordinates; female row: a staged or live leader). A civilization with a coord row no longer gets the
  Culturally Linked Starts warning.
* Proof. I ran the old validator (`.bak_r6t`) and the new one on all 39 installed batches and on final/. The new one
  reports nothing new, final/ is unchanged (0 errors, the same 44 warnings), and 666 cross-batch false errors are gone
  from per-batch runs (e.g. HL 26, XX 275, OG 88 -> 0). A deliberately broken copy of the spike batch triggers every
  new check (18 errors, see "Proofs").

### `art\build_art.py`

* The manifest reads `staging\<B>\art_<B>.tsv` (`id kind subject brief`) for AN AS AB AV AW AY AP AQ AA AO AX AG. The
  item kind comes from the batch's own XML: FEATURE_PLATY_ / BUILDING_ / UNIT_ / LEADER_ / CIVILIZATION_ / PROJECT_ /
  MISSION_ + the id. Without the XML it is guessed from the kinds requested.
* **Natural wonders** (`feature`): the painted icon goes to `Art/Interface/Buttons/Horizons/hz_nw_<name>.dds` (the
  feature art defines written by pack_models.py point at it, for new models and fallbacks alike). Until it is painted,
  the model's render `art3d\out\hz_nw_<name>\hz_nw_<name>_button.png` is packed there as a stand-in; pack lists it
  among the missing renders and status shows "model render stands in". The splash goes to `Art/Movies/Horizons/hz_nw_<name>.dds`,
  with `ART_DEF_MOVIE_HZ_NW_<NAME>` in `Horizons_CIV4ArtDefines_Movie.xml`. `model` rows are only reported; the
  models are made by `art3d\pack_models.py`.
* **Aliases** (subject or brief starting with `= <id>`) are never painted:
  * a building's icon alias (AB's 46 "Wonder of Nature" buildings): the building's art define gets the `<Button>` of
    the target wonder's feature art define (pack_models.py), else the target's painted button. artcheck then checks
    that file;
  * an event alias (AV / AW): the centred square of the target's splash master, scaled to 256 x 256 and packed as
    DXT1. A painted `prod\event\<id>.png` overrides it;
  * other icon or splash aliases: a copy of the target's picture.
* AP / AQ: portrait + 64 px button cut from it, flag, and a civilization button painted as an icon with the
  civilization's id. These are the same files and paths as LD's, and they match AP / AQ's own art defines.
* `status --r6 [batches] [--tsv file]` lists, per batch and kind, each picture as rendered / scene written but not
  rendered / missing, with every missing id named. Aliases show as ready or waiting (for what); models show as packed /
  in art3d/out / falling back. `render <id>` says why an id is skipped (alias, wrong PAINT_MODE, no scene, not in any
  table) and prints the png it wrote. `crop <ids or id-list files>` writes the 256 x 256 square the pack will cut from
  each wonder splash (`out\crop_<id>.png` + `out\crop_sheet.png`), so painters can check both compositions.
  `HZ_ART_PROD=<dir>` makes status, render and pack use another prod folder, for
  tests.

### `tools\integrate.py`

* `BATCHES` += AN AS AB AV AW AY AP AQ AA AO AX AG.
* `PACK_FILES` lists the pack's own single files outside the Horizons folders: `Python/Contrib/HzAtlas.py` (AY).
  gather copies `staging\<B>\Python\...` to `final\Assets\Python\...` and refuses a Python file that is not
  registered. install copies it without a backup. uninstall deletes it.
* `install`:
  1. refuses while Civ4BeyondSword.exe runs;
  2. runs `apply_core_patch_ay.py check` and `core_patch.py check` first, and changes nothing if either fails;
  3. installs the files;
  4. `apply_core_patch_ay.py apply` (natural-wonder quota, volcano guard, event wrappers);
  5. `core_patch.py apply`.
  Both patch scripts keep `*.pre-horizons.bak`, so uninstall restores the originals. `check` shows the state of both
  patches.
* `uninstall`: refuses while the game runs; also deletes PACK_FILES.
* `remove <batches> [--force]`:
  * refuses when an installed batch that stays names a Type of a removed batch (e.g. `remove AN` while AB / AV stay;
    nothing is changed), or calls a Python function that only a removed batch's core patch provides (`remove AY` while
    AV, AW, AO or AX stay: their -1 triggers call AY's `hzAtlasStoryTurn` and would never fire). Proven on a sandbox:
    `remove AY` is refused, naming the four trigger files; `remove AY AV AW AO AX` goes through, and the wrapper and
    HzAtlas.py are gone;
  * deletes the 3D-model files the removed batches ship and the folders that become empty;
  * removing AY runs `apply_core_patch_ay.py revert`, which removes its blocks and deletes HzAtlas.py; removing AP / AQ
    takes their core_patch blocks out.
* `artcheck` counts the textures named inside a pack model as used, and requires them to exist (49 false
  "unreferenced" files before).
* `HZ_MOD_ROOT=<folder>` makes install / uninstall / remove and both patch scripts work on a copy (proofs).

* **Model files are never left damaged** (bench finding: a truncated or corrupt .nif crashes the game at start with no
  log line):
  * every copy by gather and install goes to `<file>.hz-tmp`, is compared with its source (size + sha256), and is then
    renamed over the real name in one step. On a difference the temporary file is deleted, the old file stays and the
    command stops. An interrupted install can therefore only leave `*.hz-tmp` files, which the next install deletes and
    names;
  * at the end, install checks every file of `final\Assets` byte for byte in the game, and every installed file under
    `Assets\art\Terrain\Horizons` against the staged copy pack_models.py verified. It lists exactly what is incomplete
    and why ("installed copy damaged: run install again" or "final/ older than staging: run assemble"), and exits 1;
  * `artcheck` re-reads every gathered model with `art3d\nifkit.py verify` and reports a damaged one as a problem.

### `tools\core_patch.py` (new)

`check | apply | revert [--root R] [batches]` applies `staging\<B>\core_patch_<B>.tsv` the way round 2 did for LD:
* `coord` rows -> guarded `coords.append(...)` lines at the end of `InitCoordinatesDictionary`, after LD's lines;
* `female` rows -> the top of the `femaleLeaders` tuple.

Details:
* one block per batch between `# Horizons (batch <B>) begin/end` lines;
* apply rebuilds every managed block in batch order, so it is idempotent and a changed table replaces its block;
* entries already present (LD's, or live ones) are not repeated;
* LF / CRLF and the file's own indentation are kept; files are handled as latin-1 bytes;
* the backup is made once (LD's `.pre-horizons.bak` of both files is kept);
* apply and revert refuse while the game runs.

### `tools\assemble.py`

Order:
1. the old generators;
2. `tools\gen_ag.py` (only if it exists);
3. `art3d\pack_models.py` (when AN or AS is staged);
4. **every staged round-6 batch validated on its own** (the failing batch is named);
5. gather, pack art, retrofit, art check, validate final, map, install plan.

It still stops at the first failure and names the step and, where it can tell, the batch. `--keep-going` runs every
step and lists all failures at the end (dry runs).

### `tools\test_stage.py`

* Natural-wonder batches without a staged feature art define get one from `pack_models.py --only <B>` (finished models
  where they verify, game models for the rest) before anything is copied.
* `ART_DEF_MOVIE_HZ_NW_*` gets stand-ins, and so do leader pictures and TeamColor flags / buttons.
* The batches' PACK_FILES (HzAtlas.py) are copied, and `apply_core_patch_ay.py apply` / `core_patch.py apply <batches>`
  are run. A copy of the four patchable Python files is kept in `tools\test_stage_manifest.files\` beforehand.
* `remove` runs both reverts, then checks each touched file byte for byte against its copy (and restores the copy if
  not identical), and deletes the `.bak` files the test created.
* Every file is copied to a temporary name, compared (size + sha256) with its staged source and only then renamed. A
  model is never left damaged under its real name, and `remove` also deletes temporary files an interrupted install
  left.
* The manifest is now `{created, patched, batches, ...}`; the older plain list (the spike's) is still understood. New
  command: `status`. `HZ_MOD_ROOT` works here too.

## Proofs (all on copies; the game and `Assets` were never touched)

Sandboxes are copies of the live `Assets\Modules\Horizons`, Horizons text, `Assets\Python`, the six Horizons art
folders, FutureBuildings, the MLF, P2K building infos and `PrivateMaps\C2C_Sol.py`, each with its `.pre-horizons.bak`
(about 1,270 files). The scripts are in the session scratch folder (`sbx.py`, `cmp_validate.py`, `neg_fixture.py`,
`pack_sandbox.py`, `check_uninstall.py`).

| what | result |
|---|---|
| core_patch apply / apply again / revert AP AQ | first run: 2 files changed (16 coordinates, 3 female leaders); second run: 0 changes; revert: tree byte-identical to before (1,277 files) |
| test_stage install AN AS AB AV AW AY AP AQ AA AO AX, then remove | 292 files created, 4 Python files patched, 2 AY backups made -> after remove: 1,266 of 1,266 files identical, 19 empty art folders removed |
| test_stage remove of an old-format (list) manifest | identical tree afterwards |
| integrate install (round 6 on top of rounds 1-5), install again | 132 files added, 6 changed (2 generated art defines, 4 patched Python); second install: 0 changes |
| integrate remove AN alone | REFUSED (AB, AV name its 28 features), 0 changes |
| integrate remove of all round-6 batches | identical to before the install except the two shared generated art-define files (stale round-6 entries, harmless, as for every earlier round) |
| integrate install + uninstall | CvCultureLinkInterface.py, DynamicCivNames.py, MLF, P2K, C2C_Sol.py = their pre-pack originals; NaturalWonders.py, CvRandomEventInterface.py = as before the install; HzAtlas.py, all Horizons folders and all backups gone |
| build_art render (temporary scene, sandbox prod) | icon and splash of hz_nw_grand_canyon rendered; alias / wrong mode / unknown ids explained |
| build_art pack (sandbox prod with test masters) | wonder-of-nature button -> the wonder's button; ART_DEF_MOVIE_HZ_NW_TYCHO -> hz_nw_tycho.dds; AW crop 256 x 256 is the centre of the splash (colour-coded test); painted override used; AP portrait / button / flag / civ button written |
| validator old vs new on 39 installed batches + final | 0 new findings |
| install from a fresh gather; then an installed model truncated to half and a `.hz-tmp` left behind | verification names the file ("installed copy damaged"), exit 1; install again deletes the temp file, restores the model (196,568 bytes = staged) and verifies 279 of 279 files |
| artcheck on a copy of final with one model 300 bytes short | "DAMAGED MODEL hz_nw_tycho.nif"; 42 models verified, 1 damaged |
| the LIVE test install (11 batches, 357 files, 4 Python files patched, made 2026-11-13 by the coordinator) removed on a sandbox copy of the live tree (manifest paths rewritten) | 1,266 files remain = the tree before it; all 4 Python files byte-identical to their kept copies; the AY backups removed; a new install + remove cycle on that copy: identical |
| `core_patch.py check` on the live files and on LD's `.pre-horizons.bak` originals | both: 16 coordinates + 3 female leaders would be added, exit 0. The anchor "global CoordinatesDictionary" occurs twice in the file (lines 346 and 354), so it is searched only inside `InitCoordinatesDictionary` |

The sandbox proofs ignore a running game (`HZ_MOD_ROOT` set: no game reads the copy). Against the real mod folder,
install, uninstall, remove and test_stage still refuse while Civ4BeyondSword.exe runs.

Not exercised: the branch of test_stage that runs pack_models.py itself (AN and AS already have their art defines
staged; running it would only rewrite r6-3d's output).

## Re-install of two models (2026-11-13, 22:14, exit 0, 19 s)

r6-3d's pack of 22:02 changes Tiger Stripes and Triton Geysers only. Assembly: 0 errors, 46 of 46 models verified.
Against the 21:12 tree: 0 added, 1 removed (`hz_nw_tiger_stripes.dds`), 5 changed, all under `art\Terrain\Horizons`.
* `install`: 5 files refreshed, 1 pruned (copy in `backups\pruned_20261113_221412\`), verification 1,499 of 1,499.
* `check` afterwards: 1,499 same, 0 to prune.
* New baseline `tools\fingerprint_after_install_r6c.json` (4,074 files; against r6b: -1 / ~5).
* Ways back, each followed by `python tools\integrate.py install`:
  * `python backups\r6_install2\restore.py` = the 21:12 state;
  * `python backups\r6_install1\restore.py` = the first install (~15:50).

## Re-install with the fixed models (2026-11-13, 21:12, exit 0, 26 s)

r6-3d's pack of 20:40 (24 models reworked) was assembled with `assemble.py v3 --no-pack-models`: 0 errors, 46 of 46
models verified, no missing picture. Against the first install's final\: 3 added, 1 removed, 47 changed, all under
`art\Terrain\Horizons`.
* `install`: "installed 50 files (0 mod files replaced with backup, 47 pack files refreshed)", 1 file pruned
  (`hz_nw_shangri_la.dds`, copy in `backups\pruned_20261113_211215\`), Python patches and map already in place.
  Verification: 1,500 files byte for byte, and nothing else in the pack's folders.
* `check` afterwards: 1,500 same, 0 to prune.
* The 50 new or changed files were checked one by one against final\.
* New baseline `tools\fingerprint_after_install_r6b.json` (4,075 files). Against the first baseline: +3 / -1 / ~47,
  all under `art\Terrain\Horizons`.
* Going back to the first models: `python backups\r6_install1\restore.py`, then `python tools\integrate.py install`.

## Re-installs: stale files are pruned (added 2026-11-13 evening, before the model fixes)

`install` used to copy and overwrite only, so a file that a new assembly no longer carries (a texture a reworked model
dropped, a renamed module file the game would still load) stayed in the game.
* `install` now makes each of the pack's eight own folders (the ones uninstall deletes: Modules\Horizons, the
  Horizons text, buttons, movies, event pictures, leader pictures, TeamColor, art\Terrain\Horizons) hold exactly the
  files of final\Assets. Each pruned file is copied to `backups\pruned_<date_time>\` first.
* `check` lists what would be pruned. The end-of-install verification fails on any stale file left.
* `install` refuses while a test stage is installed (its files would be pruned) and when final\ is missing.
* Checked before the change: the live folders held exactly final's files (0 extra). Sandbox test: three planted stale
  files (a texture, a whole model folder, a module XML) were pruned, the empty folder removed, and the verification
  passed.

Going back to the models of the first install: `python backups\r6_install1\restore.py`, then
`python tools\integrate.py install`. The folder holds the installed final\ and the staged pack (both models and
art-define files) as of 2026-11-13 20:00. restore.py mirrors them back into staging\AN, staging\AS and final\; tested on
a scratch copy.

## Install (2026-11-13, about 15:50, `python tools\integrate.py install`, exit 0, 171 s)

* `installed 472 files (0 mod files replaced with backup, 2 pack files refreshed)`: 470 new plus the two generated
  art-define files.
* `verified: all 1498 files of final/Assets are installed byte for byte; model files equal their staged copies`.
* Map: `PrivateMaps\C2C_Sol.py` = `mapfix\v3\C2C_Sol.py`; its pre-pack backup (2026-07-12) kept.
* AY: NaturalWonders.py and CvRandomEventInterface.py patched, backups `*.pre-horizons.bak` created; HzAtlas.py =
  the staged copy.
* core_patch: CvCultureLinkInterface.py (+16 coordinates) and DynamicCivNames.py (+3 female leaders) changed; their
  backups from 2024 (the pre-pack originals) kept.
* `integrate.py check` afterwards: 1,498 same, map same, AY 6 of 6 applied, core_patch unchanged.
* Fingerprint of Assets\ + PrivateMaps after the install, the new baseline: `tools\fingerprint_after_install_r6.json`
  (4,073 files; `python tools\fingerprint.py take <out>` / `diff <a> <b>`). Against the fingerprint just before the
  install: 472 added (470 pack files, 2 backups), 7 changed (the 2 art defines, the 4 Python files, the map), nothing
  else.

## Final assembly (2026-11-13, 14:39-14:48, `python tools\assemble.py v3 --no-pack-models`, no install)

Inputs: r6-3d's "pack is final (second)" (46 of 46 new models, 0 fallbacks, 118 files), "AY is final (third)", the
guide from the current gen_ag.py. Every step passed (exit 0):

| step | result |
|---|---|
| generators rounds 1-6 | ok (gen_ag.py: 11 pages, 16 hints, 44 names) |
| 3D models | `--no-pack-models`: the staged pack used as is |
| validation per batch | 0 errors in all 12 round-6 batches. Warnings: AP 1, AQ 1 (leader names that are also great people), AA 30, AX 6 (event-only buildings without PrereqTech); all others 0 |
| gather | 289 files, every model copy size + sha256 checked |
| pack art | 566 icons, 290 splashes, 223 event pictures, 29 leader pictures, 20 flags, 92 alias pictures; no render missing |
| art check | 0 problems; 46 of 46 models re-read with nifkit, 0 damaged; 918 art defines, 1,370 art paths, 1,319 files, 0 unreferenced |
| validate final | 0 errors, 82 warnings (44 of earlier rounds + the 38 above) |
| map | `mapfix\v3\C2C_Sol.py` staged |
| install plan | 1,498 files: 470 new, 2 changed (pack-owned generated art defines), 1,026 same; map CHANGE; AY check ok (6 patches pending, HzAtlas.py NEW); core_patch check ok |

After the run: a fresh gen_ag.py gave all four guide files byte-identical to final\. verify_ag printed "2681 checks
(506 facts recomputed from the staged XML), 11 pages ..., 16 hints, 44 names - all passed". Assets\ and PrivateMaps
were fingerprinted before and after (3,601 files): the only change was the bench hook `Assets\Python\Contrib\HorizonsBench.py`,
edited by the bench owner at 15:00 (not pack content).

Changed against the rehearsal tree (13:35): the AG guide (NewConceptInfos, GameText - the survey's three choices
and the reserve rules), AY's HzAtlas.py and AY text (choice 3, coast test, help line), and the Richat and Valhalla
models (nif + dds, lifted rings). 8 of 1,499 files; the rest identical.

## Dry run of the whole pipeline (2026-11-13, `assemble.py --keep-going`, no install)

Every step passed except **art check**: 394 missing art files, all of them pictures that have not been painted yet.
`final\` was put back to the installed round-5 tree afterwards; the dry-run tree is kept in the session scratch folder.

| step | result |
|---|---|
| generators rounds 1-5 | ok |
| gen_ag.py | does not exist yet - skipped |
| pack_models.py | AN 23 new models + 5 fallbacks (Salar de Uyuni, Galapagos, Maelstrom, Dallol, Great Blue Hole); AS 10 + 8 (Loki Patera, Conamara Chaos, Triton Geysers, Valhalla, Valles Marineris, Olympus Mons, Arrokoth, Halley); both files schema-valid |
| validation per batch | 0 errors in all 11 staged round-6 batches |
| gather | 251 files, including 82 model files and HzAtlas.py |
| pack art | the old pictures packed again; 331 round-6 renders missing |
| art check | FAILED - 394 missing art files (below); 0 unreferenced files |
| validate final | 0 errors, 84 warnings (44 old + 40 round 6) |
| install plan | 130 new files, 2 changed (generated art defines); AY patch 4 x pending, core_patch 16 coordinates + 3 female leaders pending; map unchanged |

### Problems per batch (for the coordinator)

| batch | errors | to do / to know |
|---|---|---|
| AN | 0 | warnings: Heaven Lake 122 words, Kailash 121 (guide: 70-120). Pictures: 28 icons + 28 splashes (the feature buttons point at the icons, so the art check fails until they exist). 5 wonders on game-model fallbacks |
| AS | 0 | pictures: 18 icons + 18 splashes; 8 wonders on fallbacks |
| AB | 0 | 7 icons to paint; the 46 Wonder of Nature buttons are the AN / AS icons (aliases) |
| AV / AW | 0 | 46 event pictures are crops of the AN / AS splashes: they come by themselves once those exist |
| AY | 0 | 1 event picture (hz_great_survey). The patch script checks cleanly against the live files (4 patches pending) |
| AP / AQ | 0 | warnings: Hiram I and Enrico Dandolo are also great people (accepted precedent). Pictures: 17 portraits, 16 flags, 16 civilization buttons |
| AA | 0 | 30 warnings "no PrereqTech" on the event-only spirits (the round-4/5 pattern). Pictures: 30 icons + 10 events |
| AO | 0 | pictures: 6 icons, 6 splashes, 15 events |
| AX | 0 | 6 warnings "no PrereqTech" (event-only memorials). Pictures: 14 icons (incl. hz_depart, the Depart mission button), 1 splash, 8 events |
| AG | - | not staged; `tools\gen_ag.py` does not exist (assemble skips it) |

### Found in passing (older rounds)

* README's `remove OH OW OP OT OU OE OG` (round 3) and `remove QF QC QP QA QH QZ QG` (round 4) are now REFUSED: round
  5's `Horizons_SR_CIV4EventTriggerInfos.xml` names five round-3 units (colony ark, emigrant liner, exodus fleet,
  habitat seedship, swarm seeder) and one round-4 unit (zero-g acrobats). Before this round, those commands would have
  left SR naming units that no longer exist. Remove round 5 first, or pass `--force`. The README text should say so.
* The installed `final\` is the record of what is installed: the dry run was put back, so it still is.
