# Round 7 "Tapestry" - what changed in the pack's tools (2026-11-14)

Two engineers worked on the tools in this round. This file has one section each:

* **Install** (below; engineer for installation and the art pipeline): `integrate.py`, `assemble.py`, `test_stage.py`,
  `core_patch.py`, `fingerprint.py`, `art\build_art.py`, new `tools\core_units.py`, `art\make_r7_ids.py`,
  `tools\proofs_r7\`.
* The validator, the reference and names tools and the re-home tools (`hz_validate.py`, `hz_r7.py`, `build_refs.py`,
  `rehome_*.py`) are the other engineer's: the second section, "Validator, names and re-home tools".

---

# Install

The two commands are unchanged:

    python tools\assemble.py            (add --keep-going for a dry run that reports every failing step)
    python tools\integrate.py install

Backups of every tool from before this round: `tools\*.py.bak_r7t`, `art\build_art.py.bak_r7t`.

## The two core units (`tools\core_units.py`, new)

Round 7 is the first round that changes two kinds of CORE files of the mod. Both are handled as units with one state
each; `python tools\core_units.py check [--root R] [--weave DIR]` prints both.

### The tech unit (batch TX)

The module tech file `Assets\Modules\Horizons\Horizons_TX_CIV4TechInfos.xml` (141 new technologies) and the patch of
the core file `Assets\XML\Technologies\CIV4TechInfos.xml` (681 grid shifts, 151 changed prerequisite lists) only work
together (`content\r7\ENGINE_FACTS_R7_TECH.md` (a)):

| core file | module tech file | game | what the tools call it |
|---|---|---|---|
| patched | present | intended | `installed` |
| original | absent | without the technologies | `absent` |
| original | present | loads; the new technologies sit on old cells and nothing requires them | `HALF STATE (the game loads)` |
| patched | absent | core technologies name unknown types: crash at start, no message | `CRASH STATE` |

* **One source.** Both halves come from the weave output `content\r7\weave\out` (written by `techweave.py emit`): the
  module tech file, `apply_core_patch_techs.py` + `core_patch_techs.json`, and the placeholder texts. A tech file in a
  batch's staging folder is refused by `gather` and by `test_stage` (unless it is byte-identical to the weave's): a
  tech file never travels without its patch.
* **Safe order, in every tool path.** Install = module file first, then the patch. Removal = the patch off first, then
  the module file. So an interruption can only leave the half state with which the game loads; no order of events
  in the tools produces the crash state.
* **Preflight before the game is touched** (`core_units.tech_preflight`): the whole cycle is played on a scratch copy
  that holds the ORIGINAL core file (the `.pre-horizons.bak` once the pack is installed) and the module tech file -
  the script's `check`, `apply`, a second `apply` (same bytes), `revert` (the original bytes). After `apply` both
  files are parsed, and every name in every `<OrPreReqs>` / `<AndPreReqs>` must be a technology one of the two
  defines (also an empty name or `NONE`); the list and order of the core technologies must be unchanged; no
  technology may be defined by both. Anything else = refused, nothing changed.
* **`apply`** (`tech_apply`) refuses unless the module tech file in the game is the weave's current file, runs the
  script, and compares the result with the bytes the preflight produced.
* **`revert`** (`tech_revert`) holds the backup's bytes in memory first, runs the script's own revert, and whatever
  the script did or left writes the original back, restores its time stamp and removes the backup. Without a backup
  it lets the script undo its edits (the script checks the result against the hash of the original it recorded).
* **State** (`tech_state`): parses the core file and every module tech file below `Assets\Modules`; names the four
  states above, a technology defined twice, and any stray `*_CIV4TechInfos.xml` in `XML\Technologies` (the game would
  load it as a second core file).
* **Names.** `unknown_techs()` lists every `TECH_HZ_*` that module XML names and no tech file of the same folder
  defines. `gather` stops on it, `install` refuses on it (final), `check` and the install verification report it for
  the game, `test_stage` refuses a batch that names one (`--force` overrides).

### The font unit (batch TR)

* The new map resources show their glyph through `<FontButtonIndex>` 233-249: empty cells of the last row of
  `Assets\res\Fonts\GameFont.tga` and `GameFont_75.tga` (`ENGINE_FACTS_R7_BONUS.md` 3.2).
* **Only loose files.** I read the index of every archive (`C2C0-3.FPK`, `C2CPatch0.FPK`): all 31,863 entries are
  under `art\`; the only "gamefont" names in them are 18 small per-resource source pictures under
  `art\terrain\resources\`. The font textures exist loose only (the mod's two files override the copies in
  `Beyond the Sword\Assets\res\Fonts`). Nothing but the two loose files is patched.
* **How.** `python tools\integrate.py fonts` (an assemble step after `pack art`) reads every
  `*_CIV4ArtDefines_Bonus.xml` in `final\`, takes each index that is an EMPTY cell in both ORIGINAL textures, and
  paints the glyph of the first resource that names it and has a picture:
  1. a painted glyph `art\prod\glyph\hz_glyph_<name>.png` (batch TR's `glyph` rows; `hz_bonus_<name>.png` is taken
     too): square RGBA with a transparent background. The 17 real masters are drawn by `art\glyphs_r7.py` at
     20 x 20, with `hz_glyph_<name>_16.png` at 16 x 16 for the small texture; both are pasted as they are (a larger
     master would be reduced, a missing `_16` made from the big one);
  2. else the icon `art\prod\icon\hz_bonus_<name>.png` with its 4 px frame cut off, reduced, corners eased.
  An index that already holds a glyph is shared (the 17 goods of rounds 1-3 on cell 104) and left alone; an index
  outside the grid is reported and not used. A cell without any picture is a `FONT PROBLEM` (exit 1): the texture is
  written with the cells that have one.
* The textures are made by `content\r7\bonus_probe\font_patch.py` (its `patch()`; only its source folder is pointed
  at the originals), which checks that no pixel outside the new cells changes and keeps header, extension area and
  footer. They are always built from the originals, so the result does not depend on what is installed:
  `final\Assets\res\Fonts\GameFont.tga` and `GameFont_75.tga`.
* `install` replaces the mod's two files like any other mod file (original kept once as `*.pre-horizons.bak`); a
  `final\` without font textures puts the originals back. `uninstall` and `remove TR` restore both and delete the
  backups; `check` has a line per texture (original / patched; equal to the assembled texture or not).

## `tools\test_stage.py`

    python tools\test_stage.py install TX TV TI TR TL ... [--weave <dir>] [--tech-unit] [--force]
    python tools\test_stage.py status | remove

* **Batch TX** (or `--tech-unit` without any batch): the tech unit from the weave output (`--weave <dir>` or
  `HZ_WEAVE_OUT` for a probe folder) - preflight, module file (the first file copied), patch. `remove` takes the
  patch off first, deletes the module file last - and keeps it, with a message, should the core file still name its
  technologies - and prints `core tech file: VERIFIED byte-identical to before the test install`.
* **Placeholder texts** (`Horizons_TX_placeholder_CIV4GameText.xml` of the weave output): only the keys that would
  otherwise be undefined after THIS test install are written - a key defined by the GameText of the batches being
  installed, or already in the game's Horizons text folder, is left out.
* **Unknown technologies**: a batch that names a `TECH_HZ_*` which neither the game nor the unit being installed
  defines is refused before anything is copied.
* **Batch TR**: models are copied verified (size + sha256, temporary name); both fonts get the new glyph cells
  (painted glyph, else reduced icon, else a coloured disc so that the cell shows something); `remove` puts both back
  and verifies them. A model the art define names that is not staged is reported, not replaced.
* **Stand-in pictures** for every button, event picture or splash path under the Horizons art folders that does not
  exist yet: technology, civic and resource buttons are such paths. Buttons take turns through the existing pictures
  so that a tree full of stand-ins can be told apart.
* **Core patches** are found generically: every `staging\<B>\_work\apply_core_patch_*.py` that takes `--root` (AY, TX)
  plus `core_patch.py` tables; each is checked first.
* **Everything a patch or unit may change is watched**: all of `Assets\Python`, `Assets\XML\Technologies` and
  `Assets\res\Fonts` are hashed and copied to `tools\test_stage_manifest.files\before\` before anything runs.
  `remove` runs the reverts and then compares every changed file with its hash from before; a file that differs is
  put back from its copy. The core tech file and the two fonts are always compared. A file somebody else changed
  during the test is saved to `tools\test_stage_conflict_<time>\` first.
* **The manifest is written before the first copy** (every planned file) and after each step (`state: installing |
  complete | failed`), so `remove` also cleans up after an install that was killed. A copy of the weave output is
  kept with it: `remove` works even if `content\r7\weave\out` has been rebuilt meanwhile.
* Files that exist already are never overwritten: all clashes are listed and nothing is changed.
* **Re-homes in a test stage**: the three merge files of TX (existing buildings, units and bonuses of the MOD moved
  onto new technologies) are ordinary TX files and are installed. The re-homes of the PACK's own earlier buildings
  are not: they are marked lines inside files of earlier batches, and a test stage never overwrites a file (26 lines
  in 15 files today: the World Wide Web, the Royal Society, the Dhow ...). They reach the game with the real
  install only.
* Older manifests (round 6 dict, the plain list before it) are still understood.

## `tools\integrate.py`

* `BATCHES` += `TX`, the 19 threads `TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD`, `TV TI`, `TR`,
  `ZA ZB ZC`, `TY`. `PACK_FILES` += `Python/Contrib/HzTapestry.py` (TX).
* Core-patch scripts are no longer named one by one: `core_scripts()` = every staged batch's
  `_work\apply_core_patch_*.py` that takes `--root`, in `BATCHES` order (today AY, then TX).
* **Only what `final\` carries is patched in.** install, check and the preflight run a batch's patch script, its
  `core_patch_<B>.tsv` table and the staged-model comparison only when `final\` holds files of that batch. Before,
  a staged batch was enough: an install of the round-6 `final\` (the `backups\r6_install*\restore.py` way back)
  would have applied TX's Python patches to a game without round 7. `check` names such a batch ("staged, but
  final/ does not carry batch TX - not applied by install").
* **`gather`**: the module tech file from the weave output; a copy of the whole weave output into `final\weave` (the
  patch script and its data exactly as assembled - `install` uses that copy, not whatever `weave\out` holds later);
  the placeholder texts filtered to the keys no gathered batch defines (a WARN names how many; no file when none is
  left); stops when a gathered file names a `TECH_HZ_*` that the gathered tech file does not define.
* **`fonts`** (new command): see "The font unit".
* **`check [--deep]`**: also the state of every core-patch script, the tech unit (state, preflight of what `final\`
  carries, whether the installed core file and module file are what `final\` gives) and the fonts. **Exit code 1**
  on a half or crash state, on a preflight failure, or when installed files name an undefined technology.
* **The plan is quick, the verification is deep.** The PC is busy during a round (every core in use: one file-system
  call took 5-25 ms on 2026-11-14, and the old plan - three calls and two reads per file - needed 4 minutes for
  1,744 files). `planned()` now lists each folder once (`os.scandir` hands out size and time with the listing) and
  counts a file as the same when it has the size AND the time stamp of final's copy (install copies every file with
  its time stamp); every other file is read and compared. The same `check` took 85 s. `check --deep` and the
  verification at the end of every install still compare every byte, and a file that had the size and time of
  final's copy but other bytes is copied then ("repaired").
* **`install`**:
  1. refuses while the game runs, while a test stage is installed, without `final\`;
  2. preflight: every core-patch script's `check` (round 2's LD script too), `core_patch.py check`, the names rule on
     `final\`, the tech unit on a scratch copy - nothing is changed if any fails;
  3. if the installed core patch is not exactly what `final\` gives (another weave output, or no tech unit in
     `final\` any more), it is taken off BEFORE any file changes;
  4. files - the module tech file FIRST, so that no file naming a new technology is ever in the game without it;
     mod files with a backup - then pruning, MLF, map;
  5. Python patches: round 2's `staging\LD\_work\apply_core_patch_ld.py` (new: it was applied by hand in round 2 and
     no tool ran it since, so an uninstall followed by a new install left LD's four civilizations without their
     Culturally Linked Starts coordinates; on a game that has the lines it changes nothing), then AY, TX,
     `core_patch.py`;
  6. the core tech patch, compared with the preflight's bytes;
  7. fonts back to the originals if `final\` carries none;
  8. verification: every file byte for byte, nothing stale, models = staged copies, tech unit whole and equal to the
     preflight's result, no undefined technology.
* **`uninstall`**: the tech unit and the fonts first, each verified against its backup, then the general restore of
  every `*.pre-horizons.bak`, then the folders and pack files. Prints the saves note.
* **`remove <batches>`** is now exact:
  * the pictures and models that only the removed batches use are deleted, and the three shared generated art-define
    files (`Horizons_CIV4ArtDefines_Building.xml`, `_Movie.xml`, `_Bonus.xml`) lose exactly the entries that only
    the removed batches refer to. What any file that stays (other batches, FutureBuildings, the texts, the pack's
    own Python) refers to is kept. A model goes with its whole folder (its textures are named inside the .nif);
  * batch TX: patch off first (stop if that fails), then the files - the module tech file LAST -, Python revert,
    `HzTapestry.py`. The re-homes go with it, both kinds:
    * the three merge files `zDepend_Horizons_TX_CIV4BuildingInfos.xml`, `..._CIV4UnitInfos.xml` and
      `..._CIV4BonusInfos.xml` are ordinary files of batch TX: gathered, installed and deleted like its other XML
      (a `zDepend_` file never counts as defining its Types, so they block no removal);
    * every line that `rehome_apply.py` changed in the pack's own earlier batches - marked on the line,
      `<PrereqTech>TECH_HZ_NEW</PrereqTech><!-- hz-rehome r7: was TECH_OLD -->`, likewise `TechReveal` and
      `TechCityTrade` of the pack's own bonuses; any tag is taken - is put back in the installed files, and those
      lines do not count against the removal.
    (`staging\` and `final\` still carry the re-homes: a later install is refused - "technologies named in final/
    are defined by no tech file" - until `python tools\rehome_apply.py revert` and a new assembly);
  * batch TR: the original fonts come back;
  * refused: a batch that stays names a Type of a removed one (so TX can only go with every batch that names a
    `TECH_HZ_*`), calls a Python hook only a removed batch provides, or (new) a removed batch carries the texts of
    technologies that stay (`remove TL` while TX stays). `--force` overrides. A Type that the game also defines
    outside the removed batches does not count: the removed entry was a merge entry (TR's entries for the live
    improvements; before this round `IMPROVEMENT_FARM` would have blocked `remove TR`);
  * what the removed files referred to is written to `tools\remove_journal.json` before the first deletion: a removal
    that is interrupted and run again still removes their pictures and art-define entries.
* Hook questions ("which Python functions does a batch's patch add?") use ONE scratch copy of the mod's Python for
  all batches (`hooks_by_batch()`), no longer one per batch with a script.
* **Saves** (`ENGINE_FACTS_R7_TECH.md` section 5): a game saved after any team owned or queued a round-7 technology
  cannot be loaded once the technologies are removed. `remove TX ...` and `uninstall` print that. A tombstone mode
  (keep the Types as disabled technologies so that such saves load) is not built; the place is marked in
  `remove_batches()` with what it would have to do.
* `HZ_MOD_ROOT=<folder>` as before; `HZ_TEST_KILL_AT=<point>` (only together with `HZ_MOD_ROOT`) ends an install
  on the spot at `reverted | copy | copied | scripts | tech` (a removal at `removing`) for the interruption proofs.

## `tools\assemble.py`

Order: old generators; `tools\gen_ty.py` (if it exists); 3D models; **`techweave.py emit`** and **`verify`**
(`--no-weave`: use `weave\out` as it is; verify still runs); **`rehome_apply.py apply`** (`--no-rehome` to skip);
validation of every staged round-6 and round-7 batch; gather; pack art; retrofit; **fonts**; art check; validate
final; map; install plan. A staged batch folder that is not in `BATCHES` is named in a WARNING at the start.

* Every step reads the staged files as they are at that moment; nothing is cached between runs except the DXT
  compression of unchanged pictures.
* Without `content\r7\rehome_accepted.tsv` the re-home step is skipped with a note (rehome_apply.py exits 1 without
  its table - a decision still open is not a failure of the assembly); what `staging\TX` holds stays as it is.
* `rehome_apply.py apply` edits the staged XML of EARLIER batches (the marked lines) and writes the three merge
  files into `staging\TX`: after an assembly `staging\` carries the re-homes, and `final\` with it.
* It still stops at the first failing step; `--keep-going` runs everything and lists all failures (dry runs).
  On a quiet PC the whole assembly of round 7 took 9 minutes (15:56).

## `art\build_art.py` and `art\make_r7_ids.py`

* The manifest reads `staging\<B>\art_<B>.tsv` of all round-7 batches. What an id is comes from its name:

  | id | kind of row | what it is | packed as |
  |---|---|---|---|
  | `hz_tech_<name>` | icon | technology `TECH_HZ_<NAME>` | `Art/Interface/Buttons/Horizons/hz_tech_<name>.dds` (the path the tech file names) |
  | `hz_civic_<name>` | icon | civic `CIVIC_HZ_<NAME>` | `.../Buttons/Horizons/hz_civic_<name>.dds` (the civic's `<Button>`) |
  | `hz_bonus_<name>` | icon | map resource `BONUS_HZ_<NAME>` | `.../Buttons/Horizons/hz_bonus_<name>.dds`; NO art define is generated (batch TR ships its own with model and glyph cell); pack and status say so if its `<Button>` is another path or the define is missing |
  | `hz_glyph_<name>` | glyph | the font glyph of `BONUS_HZ_<NAME>` | not packed: `integrate.py fonts` paints it into the textures |
  | `hz_bn_<name>` | model | the resource's 3D model | only reported (staged by the modeller in `staging\TR\Assets\art\Terrain\Horizons\hz_bn_<name>\`) |
  | `hz_<name>` | icon / splash / event | building, unit, event as before; a wonder's splash is `ART_DEF_MOVIE_HZ_<NAME>` | as in round 6 |

* `python art\build_art.py status --r7 [batches] [--tsv file]`: every picture per batch and kind (rendered / scene
  written / missing, each missing id named), resource models staged or not, and per resource where its font glyph
  comes from (painted glyph / reduced icon / no picture yet).
* The glyph masters are drawn by `art\glyphs_r7.py` (20 x 20 `prod\glyph\hz_glyph_<name>.png` and 16 x 16
  `hz_glyph_<name>_16.png`, each size for itself), not by a scene function. **Defect, fixed 15:17:** from 11:23 to
  15:17 on 2026-11-14 my scene registry read a module attribute `GLYPHS` as a table of glyph scenes;
  `icons_h2.py` and `icons_r4_qc.py` use that name for data, so `build_art.py status` and `render` stopped with
  `TypeError: unhashable type: 'list'`. The registry reads `ICONS` only again.
* **`render` is gentle on the PC**: at most 4 scenes at a time (`--procs N` or `HZ_ART_PROCS=N`; it was 12 per
  call, and about twenty render processes at once exhausted the page file). A scene that fails - out of memory, or
  its process died, which used to hang the pool - is rendered once more, alone; one that fails twice is listed with
  its traceback and the exit code is 1.
* **`pack` survives a busy PC**: every conversion is retried on a MemoryError (six attempts, 15 s apart); a master
  that cannot be read (half-written by a painter at that moment) or has the wrong size no longer ends the pack with
  a traceback - everything else is packed, the bad masters are listed at the end (`BAD MASTERS`), exit code 1.
* **`pack` does not compress the same picture twice**: the DXT compression of splashes, event and leader pictures
  is nearly all of a pack's time. It goes through `art\prod\.packcache\` (key: sha256 of `dxt.py`, size, options
  and the picture's RGB bytes; a hit is a file copy). An assembly after a text fix repacks nothing.
  `HZ_NO_PACKCACHE=1` switches it off; the folder can be deleted at any time. `pack <dir> --no-manifest` leaves
  `prod\manifest.json` alone (trial packs).
* `python art\make_r7_ids.py [--groups name=B1,B2 ...] [--missing] [--dry]`: the painters' id lists
  `art\r7_ids_<group>_<kind>.txt` from the staged tables (default: one group per batch; `--missing` = only ids
  without a master yet). Technology icons are requested by the thread that owns the technology.

## `tools\fingerprint.py`

`Assets\res` (the fonts) is hashed too. `diff` tells a CHANGED file (`~`: other size or bytes) from a TOUCHED one
(`t`: same bytes, other time - a file a patch script wrote back) and from `?` (no hash on one side, only the time
differs: older fingerprints have no hash for `Assets\res`). `HZ_MOD_ROOT` fingerprints a copy.

## Proof tools (`tools\proofs_r7\`)

| script | what |
|---|---|
| `sbx.py make / snap / diff / same` | a sandbox copy of everything the pack can touch (1,748 files: the pack's folders, all of `Assets\Python`, MLF, P2K, FutureBuildings, `XML\Technologies`, `res\Fonts`, the Sol map) and sha256 snapshots of it |
| `devclone.py <parent>` | a working copy of HorizonsDev (tools, staging, content, art, art3d, mapfix, survey) plus a read-only copy of the live `Assets\XML`, `Python`, `Modules` beside it, so that every tool - also those that find the game from their own location - runs on the copy and writes the copy's `final\` |
| `standin_weave.py <dir>` | a stand-in weave output from the real plan files (same contract; `--only N` for a small probe; `--break dangling / revert / apply` for the negative tests). It refuses to write into `content\r7\weave\out` |
| `standin_batches.py <clone>` | three small stand-in batches in a CLONE's staging (a thread TL, map resources TR with model, glyph cells and an improvement merge entry, a story batch ZA) and plain masters for every unpainted round-7 picture; refuses the real HorizonsDev |
| `prove_install.py <clone> <work> [A D E B C F U] [--sandbox DIR --snap JSON]` | the install proofs below on ONE sandbox: every group starts from the round-6 state, and each "= round-6 state" is a sha256 comparison of every file |

`devclone.py` options: `--refresh-tools` (the tool scripts again, after an edit), `--refresh-content` (staging,
content, tools and art as they are in the real folder now), `--refresh-mod` (the copy of the live XML, Python and
Modules - not while a test stage is installed in the game). Keep sandboxes outside the clone's parent folder.
To repeat everything: `sbx.py make S` + `sbx.py snap S S.json` (with the game in the round-6 state and no test
stage), `devclone.py C`, `python C\HorizonsDev\tools\assemble.py --keep-going --no-pack-models` with
`HZ_MOD_ROOT=S`, then `prove_install.py C\HorizonsDev W --sandbox S --snap S.json`.

## Painters' notes (round 7)

* **Requests**: `staging\<B>\art_<B>.tsv` (`id  kind  subject  brief`). What an id is follows from its name (table
  above): `hz_tech_<name>`, `hz_civic_<name>`, `hz_bonus_<name>` are icons of a technology, civic, map resource;
  `hz_<name>` is a building, unit or event; a wonder has an `icon` and a `splash` row with the same id (one scene
  function, rendered in two modes).
* **Scenes**: one module per batch, `art\icons_r7_<batch>.py`, with `ICONS = {id: scene function}`. The registry
  reads `ICONS` (and `PORTRAIT_BUTTON_CROP`) of every `art\icons_*.py` and nothing else - any other module-level
  name is yours.
* **Which ids**: `python art\make_r7_ids.py` writes `art\r7_ids_<batch>_<kind>.txt` (`--missing`: only ids without a
  master; `--groups name=TL,TH ...`: several batches for one painter; `--dry`: print only).
* **Rendering**: `set PAINT_MODE=icon` (or `splash`, `event`), then
  `python art\build_art.py render --batch=TL` (your batch), `render <id> <id>` (single scenes, always rendered) or
  `render --r7` (the whole round). A plain `render` also re-renders every master of an EARLIER round that is older
  than its scene module - use `--r7` or `--batch`. At most four scenes are rendered at a time (`--procs N` or
  `HZ_ART_PROCS=N` - keep the total over all painters low: each process holds numpy, scipy and a supersampled
  canvas). A scene that fails is rendered once more, alone; if it fails again its traceback is printed and the exit
  code is 1. Masters go to `art\prod\<mode>\<id>.png` (icon 64 x 64, splash 720 x 480, event 256 x 256).
* **What is missing**: `python art\build_art.py status --r7 [TL TH ...]` - per batch and kind: rendered / scene written
  but not rendered / no scene, every missing id named; for TR also the models and where each font glyph comes from.
* **Font glyphs** (batch TR): `python art\glyphs_r7.py` draws all 17 in both sizes into `art\prod\glyph\`
  (`hz_glyph_<name>.png` 20 x 20, `hz_glyph_<name>_16.png` 16 x 16; transparent background, the glyph inside the
  cell). Which cell a glyph goes to is the `<FontButtonIndex>` of the resource's art define in batch TR, not the
  painter's business. `python tools\integrate.py fonts` (an assemble step) paints the cells.
* **Resource models** (batch TR): `staging\TR\Assets\art\Terrain\Horizons\hz_bn_<name>\hz_bn_<name>.nif` and its
  textures beside it (the names inside the .nif). The art define is TR's own XML. gather and install copy every
  file through a temporary name with a size + hash check; artcheck re-reads every model with `art3d\nifkit.py
  verify` and requires every texture the .nif names.
* **A renamed or dropped id** (batch TU's hackerspace became `hz_preprint_server`): pack only packs ids of the
  tables, so the old master simply stays unused in `art\prod`; the old .dds leaves the game at the next install
  (a file of the pack's folders that `final\` no longer carries is pruned, with a copy in `backups\pruned_<time>`).
* **pack** never needs a painter: it is an assemble step. It lists every missing master (`MISSING renders`) and every
  unreadable or wrong-sized one (`BAD MASTERS`, exit 1); artcheck then fails on each picture the XML names and the
  pack did not write.

## Proofs (all on copies; the game and `Assets` were never written)

**Sandbox** (`sbx.py make`): a copy of everything the pack can touch - 1,748 files: the pack's eight folders, all
of `Assets\Python`, the module load file, the P2K and FutureBuildings building files, `XML\Technologies`,
`res\Fonts`, the Sol map, each with its backups. Taken from the live game at 11:26 (round 6c plus the coordinator's
CvTechChooser fix). "= round-6 state" always means: the sha256 of every file equals the snapshot taken before.

**Clones** (`devclone.py`): the tools run from a working copy of HorizonsDev with `HZ_MOD_ROOT=<sandbox>`.
* Clone 1, stand-in content: rounds 1-6, the real TX / TV / TI, three stand-in batches (a thread with a wonder, map
  resources with two models and two new glyph cells and an improvement merge entry, a story) and the architect's
  real weave output; a plain master for every round-7 picture.
* Clone 2, real content: the real staging as it was at 16:31 - all 27 round-7 batches, the accepted re-home table
  applied by `rehome_apply.py` (121 rows: 95 merge entries in the three zDepend files of TX - 82 buildings, 3 units,
  5 bonuses - and 26 marked lines in 15 files of earlier rounds), the 17 real models and glyphs, the round-7
  pictures as far as they were rendered then (179 icons).

### `integrate.py`: install, check, remove, uninstall

`python tools\proofs_r7\prove_install.py <clone>\HorizonsDev <work> A D E B C F U --sandbox <dir> --snap <json>`.
Both runs: **24 proofs, 0 failed, 42 tool runs** (stand-in content 16:09, repeated for A, D, U with the final code
at 16:24; real content 17:03, 19 minutes).

| | proof | stand-in content | real content |
|---|---|---|---|
| A1 | install on the round-6 state | 247 files; verification byte for byte, tech unit whole | 307 files (17 pack files refreshed: 15 re-homed files, 2 generated art defines) |
| A2 | `check --deep` afterwards | 1,744 same, core file = final's patch, both fonts = the assembled textures | 1,789 same, the same |
| A3 | install again | 0 files | 0 files |
| A4 | what changed against round 6 | 248 added, 9 changed: 2 generated art-define files, 4 Python files, the core tech file, 2 fonts | 293 added, 24 changed: those 9 and 15 files of earlier rounds that differ ONLY by 26 re-home marks |
| A5 | remove all of round 7 | **= round-6 state, 1,748 of 1,748** | **= round-6 state, 1,748 of 1,748** (69 files, 415 art-define entries, 218 pictures removed, 26 lines put back) |
| D1 | remove TX alone | refused (every round-7 batch names its technologies) | refused |
| D2 | remove thread TL alone | refused: it carries 28 texts of technologies that stay | refused |
| D3 | remove AN alone (round-6 rule) | refused: AB names its 28 features | refused |
| D4 | install from a `final\` without its tech file | refused: 39 technologies undefined | refused: 141 |
| D5 | state after the four refusals | unchanged | unchanged |
| D6 | remove TR alone | fonts = originals, no TR file, model, resource button or font backup left | the same |
| E | module tech file deleted by hand under the patched core file | `check` exit 1: "CRASH STATE: 159 prerequisite names resolve to no technology ... DO NOT START THE GAME"; install takes the patch off, copies, patches: whole | the same |
| B | install killed after 10 files / after the Python patches / after the tech patch | `check` exit 1 "HALF STATE (the game loads)" (after the tech patch: installed, exit 0); install again completes and verifies | the same |
| B | removal killed after the patch came off and three files went | `check` exit 1 "HALF STATE"; remove again ("continuing a removal that was interrupted") = round-6 state | the same |
| C0 | weave output changed, second install killed after the old patch came off | core file = the original, `check` exit 1 "HALF STATE" | the same |
| C1-C2 | install with the changed weave output; back to the first | old patch off, files, new patch on (core file sha 0caa9f5c -> ce86b859 -> 0caa9f5c) | the same |
| C3 | remove round 7 afterwards | = round-6 state | = round-6 state |
| F1 | remove rounds 7 and 6 together | no file of those batches left | the same |
| F2 | install again, remove round 7 | = round-6 state | = round-6 state |
| U1 | install, uninstall | core tech file and both fonts = their pre-pack bytes; no backup, no pack file left; CvCivicsScreen / CvForeignAdvisor as before | the same |
| U2 | after the uninstall: install the whole pack (1,744 / 1,789 files; round 2's LD patch applied again), remove round 7 | = round-6 state | = round-6 state |

Further:

| what | result |
|---|---|
| groups A and U once more with the real content of 17:10 (balance changes, the renamed TU building, 535 round-7 icons and 19 splashes rendered: `final\` = 2,164 files) | 7 proofs, 0 failed: install 682 files, `check --deep` 2,164 same, install again 0 files, remove round 7 = round-6 state (1,748 of 1,748); uninstall; the whole pack installed again (2,164 files) and round 7 removed = round-6 state |
| the REAL tools with the REAL `final\` of today (round 6c, no round 7) on the sandbox | install: 0 files, exit 0; sandbox identical (1,748). `check` says "TX ... staged, but final/ does not carry batch TX - not applied by install" |
| `check` on the real game with the real `final\` (read-only, 16:15) | 1,499 same, 0 to prune, map same, LD / AY / core_patch ok, tech unit absent, fonts original |
| `core_units.py check` with the architect's real weave output | preflight ok: 141 technologies, core technologies require 136 of them, 1,106,602 -> 1,113,000 bytes, apply twice = same bytes, revert = original bytes |
| three deliberately broken weave outputs (a prerequisite nobody defines; a revert that does not restore; an apply that fails) | each refused at the preflight, sandbox untouched |
| the weave's own `emit` + `verify` with the core tech file patched (a re-assembly after the install) | emit: all four files byte-identical to the last run; verify: 55 checks, 0 failed, "patched and current" |
| quick plan against the deep one (same sandbox, same `final\`) | identical counts (1,497 same, 4 change, 243 new); 85 s instead of 5 minutes on the busy PC |

### `test_stage.py`

| what | result |
|---|---|
| install TX TV TI - the real staged batches and the architect's real weave output (11:20) - then remove | 226 files created, 5 mod files changed (4 Python files, the core tech file); after remove 1,748 of 1,748 identical, "core tech file: VERIFIED byte-identical" |
| install TX TL TV TI TR ZA (clone 1), then remove; repeated at 16:10 with the final code | 247 files (215 stand-in pictures, 3 stand-in art defines), 7 mod files changed (4 Python, core tech file, 2 fonts: cell 233 from a reduced icon, 234 from a painted glyph, 15 shared); identical afterwards |
| install of ALL 27 real round-7 batches (clone 2, 17:08; the three re-home merge files of TX among them), then remove | 401 files (285 stand-in pictures; stand-in art defines for 308 buildings and 107 splashes; 39 model files; 17 glyph cells from the real glyph masters), 7 mod files changed; identical afterwards |
| the same install killed at five points (after 10 copies, after all copies, after the Python patches, after the tech patch, after the fonts) | `status` says "state: installing" and names the half state; remove gives the original bytes each time |
| `--tech-unit` with a 3-technology weave output | 6 files (module tech file, 12 placeholder texts, 3 stand-in buttons, the backup) + the core file; identical after remove |
| TV without TX; TX + TV with the 3-technology probe | REFUSED, naming the 10 technologies TV needs; nothing changed |
| during a test install: two mod files edited by someone else, the weave output replaced by one whose revert is broken | both foreign versions saved to `test_stage_conflict_<time>\`, the pre-test bytes put back; the weave copy kept at install was used |
| the eleven round-6 batches on a sandbox without round 6: install, remove | 167 files, 4 Python files patched; identical afterwards (1,577 files) |
| manifests written by the round-6 tool (dict and plain list), removed by the new tool | identical afterwards |

### `assemble.py`

| what | result |
|---|---|
| real content, 15:56 (clone 2, no accepted re-home table yet), `--keep-going`, 9 minutes | generators, weave emit + verify (141 technologies, all with author data, 0 placeholder keys needed), 26 round-7 batches (TX included) validated with 0 errors, gather 387 files, pack (old pictures from the cache), fonts 17 cells, final validation 0 errors / 86 warnings, map, install plan ok. Failing: TY alone (401 link targets - the validator's gap, closed since), art check (700 pictures not rendered, 4 models not staged then) |
| real content, 16:31, with the accepted table | re-homes: 121 rows applied, 0 refused; install plan: 288 new, 19 changed (2 generated art defines, 2 fonts, 15 re-homed files of earlier rounds - no guide page of an earlier round changes). Failing, all content in flux at that minute: `gen_ty.py` ("BONUS_BAUXITE_ORE is listed twice": a bonus has a reveal row and a trade row), TY alone, 2 links to the renamed BUILDING_HZ_HACKERSPACE in the final validation, art check (pictures being rendered) |
| real content, 17:10 | EVERY step passes except the art check: generators incl. `gen_ty.py`, weave, re-homes (121 rows, the three merge files: 82 buildings, 3 units, 5 bonuses), all 27 round-7 batches and `final\` validated with 0 errors, pack (1,101 icons, 309 splashes; 19 pictures compressed, 588 from the cache), fonts, install plan (663 new, 19 changed). Art check: 146 problems = the splashes and event pictures the production render had not reached yet; 63 models verified, 0 damaged |
| stand-in content (clone 1) | every step that does not need the unpainted pictures passes; art check 0 problems with the stand-in masters, 48 models verified |

### `build_art.py`

| what | result |
|---|---|
| pack of the real masters into a scratch folder (15:32), against the game | all 1,203 pictures byte-identical to the installed ones: earlier rounds pack exactly as before |
| second pack | 0 pictures compressed, 588 from the cache, output identical; 85 s instead of 8 minutes |
| render test (clone 1): a scene without memory at its first attempt, a scene whose process dies, a scene with a bug, a good one; `--procs 2` | the first two rendered at the second attempt, alone; the third "failed twice" with its traceback; exit 1; `--r7` rendered nothing of an earlier round |
| `status --r7` on the real folder (15:49) | every round-7 picture has a scene function; 0 were rendered then; 17 glyphs present |
| fonts from the real TR art defines and the 17 real glyph masters | 17 cells (233-249) painted, cell 104 left shared; 709,389 and 490,437 bytes; no pixel outside the cells changed (font_patch.py checks) |

Not proven, because it needs the running game (tests of the bench owner): that the exe shows the new glyph cells
(ENGINE_FACTS_R7_BONUS G2), that a module tech file loads (T1), everything about saves.

---

# Validator, names and re-home tools

Engineer for validation, 2026-11-14. Everything in this section was written or changed by me; nothing under
`<mod>\Assets` was touched and the game was never started.

| file | state | what |
|---|---|---|
| `tools\hz_validate.py` | changed (backup `.bak_r7t`) | the validator; round 7 hooks in, the round-7 checks live in the next two files |
| `tools\hz_validate_r7.py` | new | checks of round 7: plan technologies, thread tables, civics, re-home tables, stories, the weave batch |
| `tools\hz_validate_r7_bonus.py` | new | batch TR: map resources, their art defines, improvement merge entries |
| `tools\hz_r7.py` | new | the round's tables: plan, batch registry, eras, gateways, cost columns (`python tools\hz_r7.py status`) |
| `tools\build_refs.py` | changed (backup `.bak_r7t`) | reference cache `hz_refs.json`; costs now come from the frozen columns |
| `tools\build_names_r7.py` | new | `content\r7\names_existing_r7.tsv` from the live game |
| `tools\build_cost_columns.py` | new | `content\r7\cost_columns.tsv` (`--check`) |
| `tools\build_rehome_accepted.py` | new | `content\r7\rehome_accepted.tsv` from the thread batches' tables (`--check`) |
| `tools\rehome_model.py` | new | the game + the staged round-7 batches as the re-home tools see them (cached) |
| `tools\rehome_check.py` | new | "what happens if this building / unit / bonus only arrives at that technology?" |
| `tools\rehome_apply.py` | new | `check / apply / revert` of the accepted re-homes |
| `tools\r7_selftest.py` | new | 238 single-fault cases against the validator, in scratch batches |
| `tools\rehome_selftest.py` | new | `rehome_apply.py` in a sandbox, 65 checks |
| `tools\rehome_dryrun.py` | new | the REAL accepted table applied to a copy of the staging folder, validated before and after |
| `tools\r7_compare_old_new.py` | new | the validator of round 6 against today's on every installed batch |

Data files: `content\r7\names_existing_r7.tsv`, `content\r7\cost_columns.tsv`, `content\r7\rehome_accepted.tsv`,
`content\r7\BENCH_ADDITIONS_TOOLS.md`; `tools\hz_refs.json` and `tools\hz_names.json` rebuilt (old ones kept as
`.bak_r7t`); `tools\rehome_model.cache.json` (a cache, may be deleted at any time).

## The commands

    python tools\hz_validate.py staging\TK              one batch (any spelling of the path; from any folder)
    python tools\hz_validate.py staging\TX [--no-weave] the weave batch; runs content\r7\weave\techweave.py verify
    python tools\hz_r7.py status                        plan, cost columns, civics plan, planned names against the game
    python tools\build_cost_columns.py --check          is cost_columns.tsv what graph + plan say?
    python tools\rehome_check.py BUILDING_X TECH_HZ_Y   verdict for one move (BONUS_X: both of its technologies)
    python tools\rehome_check.py --table staging\TK\rehome_TK.tsv [--brief]
    python tools\build_rehome_accepted.py [--check]     the accepted table from the batches' tables
    python tools\rehome_apply.py check | apply | revert
    python tools\rehome_dryrun.py [work]                the accepted table on a COPY of staging: apply, validate, revert
    python tools\r7_selftest.py [work] [--jobs 3]       every new check is hit by a fault made for it (8 minutes on a
                                                        quiet PC, 25 on a busy one)
    python tools\rehome_selftest.py [work]              apply / validate / damage / revert in a sandbox (3 minutes)
    python tools\r7_compare_old_new.py [work] [--jobs 2]

## Names

`content\r7\names_existing_r7.tsv` (columns as round 6: `kind type name source hz_batch tech_era state`) is written
by `tools\build_names_r7.py` from the LIVE game: core files, then the module folders in load order (Horizons rounds
1-6 with their batch code), then switched-off modules as `NOT LOADED: <folder>`.

* 19,100 rows in 76 kinds. All 15,986 rows of `content\r6\names_existing_r6.tsv` are reproduced exactly, with two
  intended differences: `tech_era` of bonuses is now filled from `TechReveal` (510 rows), and 7 great-people units
  name batch AG as a second source. No kind has fewer rows than in round 6 (`build_names_r7.py --compare`).
* New since round 6: building +96 (AA 30, AB 53, AO 6, AX 7), civilization (name, short name, adjective) +16 each
  (AP 8, AQ 8), concept +11 (AG), event +232, eventtrigger-title +79, feature +46 (AN 28, AS 18), greatperson-name
  +44, leader +17, unit +6 (AX), route +12 (core routes the old builder missed), and 48 kinds the old file did not
  have (civicoption 15, concept-basic 70, specialbuilding 36, unitcombat 1,073, promotionline 334, mission 172,
  outcome 136, vote 30, goody 56, property 7, gameoption 95 ...).
* Rules: a merged entry is `core (+merge A,B)`; `bForceOverwrite` makes the overwriting file the definer; event
  choices longer than 70 characters are left out (sentences, not names); `state` is `disabled`,
  `gated:tech-disabled(X)` or `gated:TECH_DUMMY`.
* The validator's name collision check reads `tools\hz_names.json`: refreshed with `tools\build_names.py` from the
  game as installed (22,788 -> 25,193 names; all 2,405 added ones have a `_HZ_` key, i.e. are the pack's own of
  rounds 1-6). Batches of rounds 1-6 ignore those keys - they are compared with the mod's names exactly as when they
  were installed - and round-7 batches are compared with all of them.
* `python tools\hz_r7.py status` also compares the PLANNED names (141 technologies, 70 civics) with every name of the
  game: 0 taken.

## Frozen cost columns

The mod prices a building by the grid column of its technology (`survey\house_cost_rule.txt`). The weave inserts
columns, so after round 7 a live `iGridX` no longer indexes that table. `content\r7\cost_columns.tsv`
(`type cost_col pos source note`, 1,085 rows: 944 old technologies from `tech_graph.tsv`, 141 new ones from the
plan's `cost_col`) freezes the old numbering:

* `cost_col` (whole number) is the ONLY thing used for a cost check - by `hz_validate.py` and `build_refs.py`,
  whenever the file exists; a live technology without a row is an ERROR ("iCost cannot be checked ..."), never a
  silent fall-back to the grid;
* `pos` (old-column units; a technology in the k-th of m columns inserted after old column a sits at a + k/(m+1))
  is used only for "earlier / later" (ObsoleteTech after PrereqTech, the re-home verdicts);
* old rows are frozen (the file wins over a re-read of the game), plan rows follow the plan;
  `build_cost_columns.py --check` and a note in every validator summary say when the file is behind the plan.

`tools\hz_refs.json` was rebuilt with the new `build_refs.py` (`HZ_EXCLUDE=Horizons`): every field it had is
identical, the technologies gained `gx` (live grid column) and `pos`.

## `tools\hz_validate.py`: what is new

Policy, unchanged: ERROR = would break or silently misbehave in the game, or breaks a binding rule of the guide;
WARN = to be fixed or consciously accepted.

**Everywhere**

* every `TECH_HZ_*` of `content\r7\TECH_PLAN_R7.tsv` is a known, enabled technology with its era wherever a
  technology is named; a `[LINK=TECH_HZ_...]` in any text is a valid link (found by the guide's author: 401 false
  errors on `staging\TY`, now 0 errors, 0 warnings); a name that only the draft plan had is an unknown technology;
* building costs at the frozen cost column, ordering by `pos`; a building of the pack that `rehome_apply.py`
  moved keeps its iCost and is checked at its OLD technology (one WARN says so);
* new kinds by file name: `*_CIV4CivicInfos.xml`, `*_CIV4CivicOptionInfos.xml`, `*_CIV4TechInfos.xml`; the loader's
  literal root / list / entry element names are checked (a misnamed root loads nothing, without a message);
* engine-read tags no live entry uses twice are allowed where the source reads them (`ENGINE_OK`, with file and
  line): `iAIWeight` on civics, `MapCategoryTypes` on bonuses, the technology effect tags, `Strategy` / `Help` on
  technologies; the plot types the DLL registers itself (`PLOT_PEAK / HILLS / LAND / OCEAN`);
* names: a display name equal to a planned technology's or civic's name is an ERROR for round-7 batches; a new
  civic CATEGORY title equal to an existing name is a WARN (live categories do that: "Agriculture");
* the batch registry (`hz_r7.BATCHES`): 19 threads, TV TI (civics), TR (map resources), TX (weave, re-homes,
  Python), TY (guide), ZA ZB ZC (stories); a file of batch A in the folder of batch B is an ERROR;
* Python hooks named by events must be added by a staged core-patch script run on a scratch copy; a missing
  `hzTapestry*` hook is reported once per file with the script that should add it.

**Thread batches** (`techs_<B>.tsv`, texts, `rehome_<B>.tsv`, `gp_names_<B>.tsv`, `hints_<B>.json`, `art_<B>.tsv`)

* `techs_<B>.tsv`: exact header; exactly the thread's technologies, each once; advisor and flavours live types,
  flavour values 1-10, two to four of them (WARN), `FLAVOR_MILITARY` above 3 (WARN); effects only from the guide's
  whitelist, in its ranges, one per technology, on at most a third of the thread; `bGoodyTech` only in the first
  three eras; `DomainExtraMoves` only `DOMAIN_SEA=1`; `iPower` only with a military unit (WARN); a quotation source;
* four texts per technology (`TXT_KEY_<TYPE>`, `_PEDIA`, `_QUOTE`, `_STRATEGY`) in the batch's own text file; the
  name equal to the plan's (binding); pedia 120-200 words (WARN); the quotation at most 220 characters, in the
  form `"Quotation." - Author`, no square brackets;
* a building on another thread's technology (WARN), a technology that unlocks nothing in its batch (WARN);
* `rehome_<B>.tsv`: kinds `building`, `unit`, `bonus-reveal`, `bonus-trade`; the Type live (or staged elsewhere),
  not of this very batch, not proposed by two batches; `old_tech` = the technology it has today in that tag;
  `new_tech` a technology of this thread; no technology today or `TECH_DUMMY` is an ERROR; `why` with the verdict
  word of `rehome_check.py` (FORBIDDEN is an ERROR, RISKY a WARN, none a WARN - the twin row of a bonus may lean on
  the other row's verdict);
* `gp_names_<B>.tsv`: 8-12 names, a live great-person unit Type (the guide's wrong Types are named with the right
  one), not in the game yet, not in another batch, ASCII; `hints_<B>.json`: two strings, no percent sign, ASCII;
* `art_<B>.tsv`: an icon row per technology, building, unit, civic, map resource; a splash row per wonder; an event
  row per story; ids lower-case `hz_...`; a brief of real sentences (WARN).

**Civics, batches TV and TI** (`ENGINE_FACTS_R7_CIVIC.md`, `CIVICS_PLAN_R7.tsv`)

* exactly the plan's civics with the plan's names and categories; `CivicOptionType` present and known (trap 4);
* the new category: exactly one option entry with `Type` and `Description` only, its short title text, at least
  one civic; its FIRST civic is the tech-less default with no effect, no upkeep, no anarchy (traps 2 and 8); never
  a tech-less civic in an OLD category;
* tags: forbidden and dead ones are ERRORs, tags outside the whitelist WARNs, a misspelt tag an ERROR; lists that
  the engine reads by position must be in the engine's order; every Type in a list must be LIVE (not staged in
  another round-7 batch: an unknown name lands on another building silently, trap 5) and of the right kind;
  sane ranges by era (WARN); no line the AI can see (WARN); no upkeep (WARN);
* an entry for a LIVE civic - same Type or a `zDepend` file - is an ERROR (the merge loses data, trap 6).

**Stories, batches ZA ZB ZC** (guide, "Stories")

* Type `EVENTTRIGGER_HZ_Z?_E<nn>_<NAME>` with choices `EVENT_..._1` to `_3`; `<nn>` = the era number of the one
  required `TECH_HZ_*`, which must belong to a thread this batch tells; `PythonCanDo` `hzTapestryStoryTurn`,
  `iWeight` -1, not recurring; `ObsoleteTechs` = the gateway two eras later (none in the last two eras); one choice
  that costs nothing; no `iTechPercent`; only live Types; a picture and its art-table row; three per thread (WARN).

**Map resources, batch TR** (`ENGINE_FACTS_R7_BONUS.md`; the trap numbers are in the messages)

* class MISC or SEAFOOD only, placement order 0-15 (9 expected), `iConstAppearance` above 0, no `bNormalize`,
  exactly `MAPCATEGORY_EARTH`, a terrain rule on live Earth terrains, relief flags, plain and variant water
  terrains, latitudes on the installed scale, three plot yields, health / happiness at most 1 (WARN);
* the art define must be in the run (a bonus without one crashes the game at start), glyph cell in range, the
  model staged (WARN until it is) or existing;
* improvement merge entries: only `Type`, `BonusTypeStructs` for the batch's own resources and the live
  `PropertyManipulators` restated verbatim exactly where the live improvement has them (an improvement merge DROPS
  them otherwise - the opposite of a bonus merge, see below).

**The weave batch TX**

* `content\r7\weave\techweave.py verify` is run and its verdict reported (`--no-weave` skips it). Three outcomes:
  passed (its last line goes into the summary); **STALE** - the plan, an author table or staged texts changed after
  the last `emit` - is ONE WARN that says "run emit"; a real failure is ERRORs. The validator never runs `emit`
  itself: it writes nothing.
* a generated tech file in the run is compared with the plan (cell, era, cost, naming, needed tags, completeness);
* the re-home merge files `zDepend_Horizons_TX_CIV4BuildingInfos.xml / UnitInfos / BonusInfos` may hold only what
  `rehome_apply.py` writes (next sections) and must agree with the ledger and with `rehome_accepted.tsv`;
* `rehome_accepted.tsv` is compared with the thread batches' tables (WARN with the rows that differ).

**Switches and parallel runs**

* `--no-weave`; environment `HZ_STAGING` (another staging folder) and `HZ_R7_DIR` (another plan folder) - for the
  self-tests only.
* The validator WRITES NOTHING, so any number of runs may go side by side. What it borrows: a private temp copy of
  the mod's Python per run for the hook question (removed at the end); only for `staging\TX`: the weave tool's
  scratch tree (one per process) and the re-home model cache (replaced atomically; any change in any staged
  round-7 XML makes the next TX run rebuild it, a few seconds). One caveat: a run that reads ANOTHER batch while its
  generator rewrites it skips the half-written file; if this run names a Type of that batch it reports a false
  "unknown identifier". The summary then says "... could not be read just now ... run the validator again".
* A fault of mine, fixed 11:40: with a RELATIVE path a batch's own great-people names and hints were taken for
  another batch's (12-14 false ERRORs per thread). Paths are compared as absolute paths now, and the self-test
  validates every valid fixture with an absolute path, a relative path and "." .

## Re-home tools

A "re-home" gives an EXISTING thing a new technology of the plan: a building or unit its `PrereqTech`, a bonus its
`TechReveal` and / or `TechCityTrade`.

### `tools\rehome_check.py`

Prints the present and the new technology with their columns, what the item itself needs, and every building,
unit, project and technology that needs the item - or a bonus the item provides - and would wait LONGER than it
waits today (STRANDED) or shorter (helped). Columns are the frozen ones. The last line is the verdict:

    VERDICT: SAFE-EARLIER | SAFE-SAME | SAFE-LATER (nothing stranded) | RISKY (list) | FORBIDDEN (reason)

* stranded = `max(its own column, what it needs)` gets later; a need with alternatives (one of several buildings,
  a bonus other buildings or the map also give) is as late as its earliest alternative; a World Wonder is no
  alternative provider (one civilization has it); within one column counts as SAFE-SAME;
* how a bonus requirement is met (engine source): `Bonus` / `PrereqBonuses` - the city "has" the bonus, which needs
  the bonus's `TechCityTrade` (CvCity.cpp 13160-13169); `VicinityBonus` - the same AND (the plot, or an active
  provider building of the city: 20836-20908); `RawVicinityBonus` - the plot or a provider building, NO technology
  (20918-20985). Until 14 November 15:00 the tool left the two vicinity kinds out; they are judged now.
  All 121 accepted rows were re-judged both ways: no verdict changed;
* FORBIDDEN: no technology today, `TECH_DUMMY`, a disabled technology, religious, palace / capital / government
  centre, a civilization's free building, named in the mod's Python (outside `Screens\Debug`), staged round-7
  content; RISKY also for an ObsoleteTech that would not be later and for a replacement / upgrade chain turned round;
* bonuses: both rows of a bonus are judged together; a bonus without that technology today is FORBIDDEN; a
  manufactured bonus whose two technologies would differ gets a note (the mod keeps them equal);
* **TOGETHER**: a table (`--table`, and `rehome_apply.py`) is also judged with all its rows applied at once. A row
  that is RISKY alone because a dependant waits for it is harmless when the dependant moves too, and two safe moves
  can strand something when they are the two alternatives of one requirement. The TOGETHER lines name what would
  really wait a column or more longer, and (apart) what waits less than one column;
* limits: one level deep (a need counts from its own technologies, not from what IT needs in turn); boolean
  expressions (`ConstructCondition`, `TrainCondition`) that name the item are listed "check by hand"; the
  Python rule is deliberately strict. Exit code 0 safe, 1 RISKY, 2 FORBIDDEN, 3 cannot answer. Read-only.

### `tools\rehome_apply.py`

`check` (default, writes nothing) / `apply` / `revert`, from `content\r7\rehome_accepted.tsv`. Per row:

* **merge** - a Type of the mod (core or another module): one sparse entry in
  `staging\TX\Modules\Horizons\zDepend_Horizons_TX_CIV4BuildingInfos.xml` (`..._CIV4UnitInfos.xml`,
  `..._CIV4BonusInfos.xml`): `Type`, the moved tag(s), and the tags a merge entry would otherwise LOSE, restated with
  the value the live entry really has (next section). A bonus with two rows gets one entry;
* **own** - a Type of the pack itself: never a merge. The line in the staged XML of its batch is changed in place
  and marked on the same line, `<PrereqTech>TECH_HZ_NEW</PrereqTech><!-- hz-rehome r7: was TECH_OLD -->`; `revert`
  restores the bytes. The building keeps its iCost;
* **refused**, with the reason: unknown Type, staged round-7 content, `old_tech` not the present technology,
  `new_tech` not in the final plan, FORBIDDEN, a Type defined - or the tag set again - by a module that loads after
  Horizons (only `UNIT_GREAT_FARMER` of NotSoGood is defined later today), the staged file or line not found.
  A RISKY row is applied (the table is the coordinator's decision) and says what the TOGETHER view makes of it;
* ledger `staging\TX\_work\rehome_applied.tsv` (`type kind old_tech new_tech mode file restated verdict`);
  `apply` is idempotent (a second run changes nothing); exit code 1 when a row was refused.

### The accepted table (`tools\build_rehome_accepted.py`, `content\r7\rehome_accepted.tsv`)

The coordinator's rule: every row of every `staging\T?\rehome_T?.tsv` is accepted. The builder puts them together
in thread order with a sixth column `batch`; it writes nothing if a Type is listed twice or a kind is unknown;
`--check` says whether the table is still what the batches say (the validator says the same when it validates TX).

State 2026-11-14 16:30, `python tools\rehome_apply.py check`:

* 121 rows from 19 tables: 104 building, 7 unit, 5 bonus-reveal, 5 bonus-trade
  (TL 3, TH 6, TN 1, TC 3, TK 3, TQ 4, TM 4, TS 8, TJ 4, TP 6, TA 3, TF 5, TG 17, TW 4, TU 6, TB 4, TE 4, TO 21, TD 15);
* 95 merge (82 buildings, 3 units, 10 bonus rows = 5 bonuses), 26 in the pack's own XML (22 buildings, 4 units, in
  14 earlier batches: AO 2, AX 3, FW 1, HC 1, HI 1, HL 1, HN 2, HR 2, HT 1, OP 4, OW 2, QP 1, RS 4, UA 1), 0 refused;
* restated: `GreatPeopleUnitType` on 8 buildings, `iDCMAirbombMission` on 6, `FormationType` on the 3 units;
* verdicts: 71 SAFE-EARLIER, 12 SAFE-SAME, 36 SAFE-LATER (nothing stranded), 2 RISKY, and the verdict word in every
  row's `why` is the verdict the tool gives today;
* the 2 RISKY rows are RISKY only alone: Svalbard Global Seed Vault (strands `BUILDING_HZ_LEGACY_CONSERVATION`) and
  the Worldship Yard (strands the two worldships) - the stranded things are moved to the same technology by other
  rows. TOGETHER: nothing waits a column or more longer than today; 2 units wait half a column (Food Caravan and
  Supply Caravan need the Caravan Post, which moves into the inserted column right after theirs); 62 things become
  usable earlier;
* NOT applied to the real staging by me: `assemble.py` runs `rehome_apply.py apply`.

## Sparse merge entries (what the engine does with them)

Source: `HorizonsDev\engine\c2c\Sources` (the source of the installed DLL). Established by reading, and backed by
the merge entries the game already runs with; what only the game can confirm for OUR entries is on the bench list
(`content\r7\BENCH_ADDITIONS_TOOLS.md`).

**The loader.** A module entry whose `Type` exists already is read into a NEW object; unless it says
`bForceOverwrite`, `copyNonDefaults(old)` fills every field the new object left at its default from the old one;
the new object replaces the old one at the same index (CvXMLLoadUtilitySet.cpp 1631-1643). Technologies load at
line 799, bonuses 811, improvements 816, buildings 833, units 842 - so a `TECH_HZ_*` of the module tech file is known
when the merge entries are read. Buildings, units and civics have a third pass (`readPass3`, 884-888 for buildings)
that resolves names kept as text.

So a tag survives a merge only if `copyNonDefaults` has a line for it AND that line can tell "not given" from a
value. Compared tag by tag (`read` against `copyNonDefaults`):

| class | source | LOST unless the entry restates it | what the tool does |
|---|---|---|---|
| building | CvBuildingInfo.cpp: read 2005-3223, readPass3 3225-3278, copyNonDefaults 3280-4267 | `GreatPeopleUnitType` (read 2087-2088 as text for pass 3; line 3331 copies the old value into the still unresolved -1, then pass 3, line 3271, resolves the MERGE entry's own empty text); `PropertySpawnUnit` (2998-2999, 3273, copy 4069: the same); `bFreshWater` (read 2098, no copy line); `iDCMAirbombMission` (read 2106, no copy line) | restates each one the live building has, verbatim |
| unit | CvUnitInfo.cpp: read 4036-4993, copyNonDefaults 4995-5874, readPass3 5876-5898 | `FormationType` (read 4362; line 5854 takes the old value over only when the new one is the text `FORMATION_TYPE_DEFAULT`); `CivilizationNames` (pass-3 text of the merge entry only, 4407-4432, 5879-5895); `ExtraHoverText` (4060), `iAttackCombatModifier`, `iDefenseCombatModifier` (4451-4452): no copy line | always restates `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>` (inherits whatever the unit has), the others where the unit has them |
| bonus | CvBonusInfo.cpp: read 386-492, copyNonDefaults 493-585 | nothing: every tag read has its copy line. The only block without one, `AfflictionCommunicabilityTypes`, is not compiled (`// #define OUTBREAKS_AND_AFFLICTIONS`, CvGameCoreDLL.h 223) | restates NOTHING |
| civic | ENGINE_FACTS_R7_CIVIC.md, trap 6 | `UnitProductionModifiers`, the texts of `CivicAttitudeChanges`, and later switches go unbalanced | no entry for a live civic, ever (validator ERROR) |
| improvement | ENGINE_FACTS_R7_BONUS.md, T5 | `PropertyManipulators` | TR restates the live block verbatim (validator checks it) |

The moved tag itself: a `PrereqTech` given in the entry replaces the live one (CvBuildingInfo.cpp 3321,
CvUnitInfo.cpp 5340: the old value is taken only when the new one is "none"); the AND lists (`TechTypes`) are UNITED
with the live ones (3325, 5308), so a re-home never removes another technology the item needs - `rehome_check.py`
prints them as "also needs".

Everything else of a building or unit is carried: the base class (CvInfos.cpp 171-221: type, texts, button), the
nine members of `getDataMembers` (CvBuildingInfo.cpp 1987-2000), the pass-3 civic lists (4035-4045), delayed
resolutions (registered only when the tag is present: CvXMLLoadUtility.h 163-177, CvGlobals.cpp 2854-2864), the
defaults that are not 0 (iCost -1, iConquestProb 50, iMaxLatitude 90, the instance limits -1: the copy tests the same
numbers), a unit's mesh groups and art (CvUnitInfo.cpp 5812-5858).

**Bonuses in detail** (the coordinator's question of 14 November). A merge entry of `Type` + `TechReveal` and / or
`TechCityTrade`:

* lost: nothing. Doubled: nothing as long as the entry restates nothing - `TerrainBooleans`, `FeatureBooleans`,
  `FeatureTerrainBooleans`, `MapCategoryTypes`, `Categories` are UNITED with the live lists (549-582), and
  `PropertyManipulators` are copied in by `CvPropertyManipulators::copyNonDefaults` (CvPropertyManipulators.cpp
  217-247), which ADDS the old sources to the new object: a restated block would be there twice (the expression
  objects are moved, not shared: CvPropertySource.cpp 98-115, 201-210). No live bonus has property manipulators.
  Reset: nothing (iMaxLatitude 90 and iPlacementOrder -1 are tested as such, 529-530);
* the glyph (`m_iChar`) and the "provided by improvement" cache are set after loading, on the merged object
  (CvGameTextMgr.cpp 34794-34896; `doPostLoadCaching`, CvGlobals.cpp 3061-3095, called at CvXMLLoadUtilitySet.cpp 960);
* a merge cannot REMOVE a technology: `NONE` or no tag reads as -1 and the old value is kept (507-508);
* live proof: `Assets\Modules\Pepper2000\P2K_CIV4BonusInfos.xml` 647-684 merges BONUS_BAUXITE_ORE, BONUS_IRON_ORE
  and BONUS_TITANIUM_ORE with `Type` + `TerrainBooleans` only, and they kept their class, technologies, yields and
  placement. All 909 live bonuses use only carried tags; no bonus is defined or merged by a module after Horizons;
* what the tags do in the game: see `rehome_check.py` above.

**Live precedent and live damage.** The game has 97 merge entries on buildings and 67 on units today.

* Buildings: the 82 entries of `FutureBuildings\zDepend_FutureBuildings_CIV4BuildingInfos.xml` (since August) change
  `PrereqTech` exactly as ours do; each carries a comment on its PrereqTech line, so a same-line marker is safe.
* Units: 32 of the 67 are the pack's own (`Assets\Modules\Horizons\zDepend_Horizons_PJ / OG / OT / QG / SG / AG
  _CIV4UnitInfos.xml`, rounds 2-6: great-people names, builds of the space workers). Each is `Type` + its tags +
  `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>`, the form `rehome_apply.py` writes, and they have run in
  the real game since round 2. New in round 7 is only that three entries also set `PrereqTech`.
* Bonuses: Pepper2000's three entries (above).

By the same reading some live entries of OTHER modules have been dropping tags all along - not caused by round 7,
not touched in round 7 (nothing under `Assets` may change), each a one-line fix (restate the tag in the entry):

* `FutureBuildings\zDepend_FutureBuildings_CIV4BuildingInfos.xml`: `GreatPeopleUnitType` of BUILDING_MITHRIL_IMPORTER
  (UNIT_ARTIST) and BUILDING_ORICHALCUM_FORGE (UNIT_GREAT_ENGINEER);
* the mod's own Megafauna zDepend: `iDCMAirbombMission` of BUILDING_STABLE, `FormationType` of 35 units; the Cultures
  zDepend: `GreatPeopleUnitType` of 3 buildings, `iDCMAirbombMission` of 3.

`rehome_model.py` knows them (`lost_live`): `rehome_check.py` says so for such an item, and `rehome_apply.py` does
not restate what the game no longer has. Live counts of the loss-prone tags: buildings `GreatPeopleUnitType` 784,
`iDCMAirbombMission` 256, `bFreshWater` 62, `PropertySpawnUnit` 26; units `FormationType` 2,014,
`iAttackCombatModifier` / `iDefenseCombatModifier` 5 each.

**Verdict per kind.** Building: SAFE (four tags restated; live precedent). Unit: SAFE (five tags restated; the
pack's own 32 live entries are the precedent for the form; one look at a re-homed ship is on the bench list, RH3,
as confirmation). Bonus: SAFE, nothing to restate; live precedent. Civic: never. Improvement: only as TR does it.

## Proofs

1. **The new validator against the old one** (`tools\r7_compare_old_new.py`; old = `hz_validate.py.bak_r7t` with
   the reference files it had, run from a scratch mirror whose `staging` and `final` are junctions to the real
   folders). 52 targets = the 51 installed batches and `final\`: report lines only in the new validator 0, only in
   the old 0, summaries that differ 0, crashes 0 (0 errors and 164 warnings on both sides, 82 of them in
   `final\`). Last run 14 November about 16:15, after the last change that can reach an installed batch. It is a
   comparison of the state BEFORE `rehome_apply.py apply` and before round 7 is assembled into `final\`: after
   that the earlier batches with a re-homed building and `final\` name `TECH_HZ_*`, which the old validator
   cannot know.
2. **Every new check is hit** (`tools\r7_selftest.py`). Four VALID scratch batches - a thread (TK, with re-home
   rows of all four kinds and links to a plan technology), the civics batch TV with all its planned civics, a story
   batch ZA with a stand-in hook script, a map-resource batch TR - validate with 0 errors and 0 warnings however
   the path is written. Then 238 cases, each a copy with ONE fault and the message it must produce: 186 ERROR,
   49 WARN, 3 summary notes; by group: civics 49 + civic option 7, map resource 30 + improvement merge 9, techs 28 +
   tech text 8 + tech id 3, stories 22, the weave batch 21, re-home rows 16 + bonus rows 10, art 11, great-people
   names 6, hints 6, plan 5, and 7 others. Result: 238 of 238 found, in one run (14 November 16:38). The complete
   list, with the message each fault produced, is the appendix.
3. **`rehome_check.py` on sixteen examples** (the four of the brief first):

       BUILDING_WATERCLOCK -> TECH_HZ_WATER_CLOCKS          SAFE-EARLIER   (column 40 -> 31)
       BUILDING_DYE_MAKER -> TECH_HZ_DYEING                 RISKY (2 stranded: BUILDING_TATTOOER, BUILDING_FRESCO_MURAL)
       BUILDING_OPERA_HOUSE -> TECH_HZ_OPERA                SAFE-EARLIER   (67 -> 52; restates iDCMAirbombMission)
       BUILDING_ATOMIC_CLOCK -> TECH_HZ_ATOMIC_TIMEKEEPING  SAFE-LATER (nothing stranded)   (76 -> 79)
       BUILDING_OLIVE_PRESS -> TECH_HZ_OIL_PRESSING         SAFE-SAME
       BUILDING_SKYHOOK -> TECH_HZ_SPACE_TETHERS            SAFE-LATER (nothing stranded)
       BUILDING_HZ_WORLD_WIDE_WEB -> TECH_HZ_HYPERTEXT      SAFE-EARLIER   (a building of the pack: own mode)
       UNIT_COG -> TECH_HZ_LATEEN_SAIL                      SAFE-EARLIER   (restates FormationType)
       UNIT_CARAVEL -> TECH_HZ_FULL_RIGGED_SHIPS            FORBIDDEN (the mod's Python names it)
       BUILDING_PALACE -> TECH_HZ_CITIZENSHIP               FORBIDDEN (no PrereqTech; palace; free building of 68 civilizations; Python)
       BUILDING_CHRISTIAN_TEMPLE -> TECH_HZ_MONASTICISM     FORBIDDEN (no PrereqTech; religious)
       BUILDING_SKYSCRAPER -> TECH_HZ_ELEVATORS             SAFE-EARLIER
       BUILDING_JAZZ_CLUB -> TECH_HZ_JAZZ                   SAFE-EARLIER
       BUILDING_BARRACKS -> TECH_HZ_CITIZENSHIP             FORBIDDEN (Python; alone it would also strand 6)
       BUILDING_CHARCOAL_BURNER -> TECH_HZ_CHARCOAL_BURNING SAFE-EARLIER
       BUILDING_BRICK_MASON -> TECH_HZ_BRICKMAKING          SAFE-EARLIER
       BONUS_BAUXITE_ORE -> TECH_HZ_ALUMINUM_SMELTING       SAFE-EARLIER   (both technologies, column 72 -> 65)
       BONUS_VULCANIZED_RUBBER -> TECH_HZ_VULCANIZATION     SAFE-SAME

   The Dye Maker in full shows the reasoning: it moves from column 6 to 25.5; it is one of three buildings that
   give BONUS_DYE and by far the earliest (the next, Factory (Dye), is at column 65); the Tattooer (column 10) and
   the Fresco Mural (column 20) need dye and would wait 15.5 and 5.5 columns more.
4. **`rehome_apply.py` in a sandbox** (`tools\rehome_selftest.py`: scratch copies of HN, AO, OP, AY and the plan, 23
   rows): `check` writes nothing and names 9 merge rows, 4 own rows and 10 refusals with their reasons; `apply`
   changes exactly seven files (three merge files, three own files, the ledger), every merge entry holds `Type`,
   its technology tag(s) and exactly the restated tags, each own file differs from before only in the marked
   lines; the scratch TX, HN, AO and OP validate with 0 errors; a second `apply` changes nothing; five kinds of
   damaged entries (an extra tag, a loss-prone tag left out, one restated that the live building does not have, an
   extra tag on a bonus, a technology other than the accepted one) are each reported by the validator; `revert`
   leaves every file byte-identical to the copy taken before. 65 checks, 0 failed.
5. **The real accepted table on a copy of the real staging folder** (`tools\rehome_dryrun.py`, 14 November 16:36;
   1,305 files copied, nothing real touched). `check`: 121 rows, 0 refused. Before: the 19 threads, TX and the 14
   earlier batches that hold a re-homed Type of the pack validate with 0 errors, 10 warnings. `apply`: 19 files
   change - three merge files (82 building, 3 unit, 5 bonus entries), 26 marked lines in 15 files of the pack's own
   batches, the ledger. After: 0 new errors in any of the 34 batches; 22 new warnings, all "re-homed ... keeps
   its iCost" (one per moved building of the pack), no other. Second `apply`: 0 changes. `revert`: 0 of 1,305
   files differ, nothing left behind.
6. **The real batches** (every staged round-7 batch and the weave's output folder, 14 November 16:28): 0 errors in
   the 19 threads, TV, TI, TR, TX, ZA, ZB, ZC and `content\r7\weave\out`. Warnings: the two RISKY re-home rows (TB,
   TD) and the weave lines of TX, nothing else. `staging\TG` with its 10 bonus rows: 0 errors, 0 warnings.
   `staging\TY`: 0 errors, 0 warnings at 16:05 after the link fix (401 false errors before); at 16:28 it shows 2
   TRUE errors - its text links to `BUILDING_HZ_HACKERSPACE`, which the review renamed in batch TU at 16:20: the
   guide generator has to be run again (the link check doing its job).

## Open, and what the others should know

* **Costs of re-homed buildings stay** (the rule: a re-home changes the technology only). Of the 104 building rows
  9 keep their cost column, 65 move by at most 3 columns, 11 by more than 10 - the widest: Rice Terrace and Terrace
  45 -> 27 (iCost 332 where their new neighbours cost 168), Opera House 67 -> 52 (770 / 425), Uranus Helium-3 Mine
  122 -> 104, Factory (Nylon) 66 -> 79 (740 / 1,280), Lofstrom Loop 112 -> 124, Human Rights Declaration 60 -> 78.
  A merge entry could carry an `iCost` too (a given value replaces the live one); it does not, by decision. To be
  decided by the coordinator if a price looks wrong in play.
* **Not seen in the game yet** (OUR entries; the mechanisms have live precedent): a re-homed core unit (formation,
  buttons), the bonus rows in play, old saves with buildings whose technology moved later.
  `content\r7\BENCH_ADDITIONS_TOOLS.md`, RH1-RH6.
* `staging\TY` must be generated again: it links to a building the review renamed (proof 5), and
  `rehome_accepted.tsv` now exists (the guide then lists the bonus rows too).
* **For the installation engineer**: (1) `rehome_apply.py apply` can now write a THIRD file,
  `zDepend_Horizons_TX_CIV4BonusInfos.xml`; (2) its exit code is 1 when a row is refused (none today);
  (3) `build_rehome_accepted.py --check` before it would catch a table that is behind the batches (the validator
  warns about the same when it validates TX); (4) `integrate.py`'s `REHOME_MARK` knows `<PrereqTech>` lines only -
  no accepted row re-homes a bonus OF THE PACK today (all 10 bonus rows are merge entries), but if one ever does,
  the marker also stands on `<TechReveal>` / `<TechCityTrade>` lines and `rehome_apply.py check` prints a note.
* **Live damage in other modules' merge entries** (previous section): 2 buildings of FutureBuildings and some of
  the mod's own. Not ours to change in this round.
* The story picture id: the validator takes the `<EventArt>` file name and warns if it is not the guide's
  `hz_<batch>_<name>`. The draft-plan support is still in the code (the plan is final; it costs nothing).
* `techweave.py verify` once failed with a missing file in its own scratch folder while two runs overlapped
  (11:30); alone it passes. The machine was short of commit memory all day (python `MemoryError`): the three
  self-test tools repeat a run that dies of it.

## Appendix: the 238 cases of `tools\r7_selftest.py`

One line per case: the level, what was broken, and the message the validator answered with (cut at 170 characters).

    ERROR techs: wrong header
          -> header must be exactly: type  advisor  flavors  effects  quote_source   (found: type  advisor  flavors  effects  source)
    ERROR techs: a technology of another thread
          -> [TECH_HZ_SPINNING] belongs to thread TL (the Loom), not to TK
    ERROR techs: not a technology of the plan
          -> [TECH_HZ_NOSUCH] is not a technology of the round-7 plan (thread TK has: TECH_HZ_WATER_CLOCKS, TECH_HZ_PENDULUM_CLOCK, TECH_HZ_MARINE_CHRONOMETER, TECH_HZ_STANDARD_TIM...
    ERROR techs: a technology of the thread without a row
          -> [TECH_HZ_STANDARD_TIME] technology of thread TK has no row
    ERROR techs: listed twice
          -> [TECH_HZ_STANDARD_TIME] listed twice
    ERROR techs: advisor not live
          -> [TECH_HZ_STANDARD_TIME] advisor ADVISOR_TIME is not a live advisor type (ADVISOR_CULTURE, ADVISOR_ECONOMY, ADVISOR_GROWTH, ADVISOR_MILITARY, ADVISOR_RELIGION, ADVISOR_...
    ERROR techs: no advisor
          -> [TECH_HZ_STANDARD_TIME] no advisor (a technology without one crashes the "what to research" popup)
    ERROR techs: flavour not live
          -> [TECH_HZ_STANDARD_TIME] flavour FLAVOR_FUN is not a live flavour type (FLAVOR_CULTURE, FLAVOR_ESPIONAGE, FLAVOR_GOLD, FLAVOR_GROWTH, FLAVOR_MILITARY, FLAVOR_PRODUCTION...
    ERROR techs: flavour value above 10
          -> [TECH_HZ_STANDARD_TIME] flavour FLAVOR_SCIENCE:11 - values run from 1 to 10
    ERROR techs: flavour value 0
          -> [TECH_HZ_STANDARD_TIME] flavour FLAVOR_SCIENCE:0 - values run from 1 to 10
    ERROR techs: flavour written without a value
          -> [TECH_HZ_STANDARD_TIME] flavour 'FLAVOR_SCIENCE' is not written FLAVOR_X:n
    ERROR techs: flavour given twice
          -> [TECH_HZ_STANDARD_TIME] flavour FLAVOR_SCIENCE given twice
    ERROR techs: no flavours
          -> [TECH_HZ_STANDARD_TIME] no flavours: the AI would see no reason to research it
    WARN  techs: one flavour only
          -> [TECH_HZ_STANDARD_TIME] 1 flavour; the guide asks for two to four
    WARN  techs: FLAVOR_MILITARY above 3
          -> [TECH_HZ_STANDARD_TIME] FLAVOR_MILITARY 5: above 3 an AI planning a war refuses to trade the technology (keep 3 or below unless it really is military)
    ERROR techs: effect outside the whitelist
          -> [TECH_HZ_WATER_CLOCKS] effect <iFirstFreeTechs> is not in the guide's whitelist (iTradeRoutes, iHealth, iHappiness, iWorkerSpeedModifier, iFeatureProductionModifier, i...
    ERROR techs: effect value not allowed
          -> [TECH_HZ_WATER_CLOCKS] effect iHealth:2 - the guide allows only 1
    ERROR techs: effect value outside its range
          -> [TECH_HZ_WATER_CLOCKS] effect iTradeMissionModifier:50 is outside the guide's 10 to 25
    ERROR techs: effect not written tag:value
          -> [TECH_HZ_WATER_CLOCKS] effect 'iHealth' is not written tag:value
    ERROR techs: two effects on one technology
          -> [TECH_HZ_WATER_CLOCKS] 2 effects; a technology may carry ONE small direct effect at most
    ERROR techs: more than a third of the technologies carry an effect
          -> 2 of 5 technologies carry a direct effect; at most a third may (1)
    ERROR techs: bGoodyTech on a late technology
          -> [TECH_HZ_STANDARD_TIME] bGoodyTech is for Prehistoric, Ancient and Classical technologies only (TECH_HZ_STANDARD_TIME is Industrial)
    ERROR techs: DomainExtraMoves with another value
          -> [TECH_HZ_WATER_CLOCKS] DomainExtraMoves may only be DOMAIN_SEA=1 (found DOMAIN_LAND=1)
    WARN  techs: DomainExtraMoves outside the ship thread
          -> [TECH_HZ_WATER_CLOCKS] DomainExtraMoves is for ship technologies only (thread TQ) - is TECH_HZ_WATER_CLOCKS one?
    WARN  techs: iPower without a military unit
          -> [TECH_HZ_WATER_CLOCKS] iPower only where the technology unlocks a military unit: no staged unit with combat strength has TECH_HZ_WATER_CLOCKS as its PrereqTech
    ERROR techs: quote_source empty
          -> [TECH_HZ_STANDARD_TIME] quote_source is empty: author, work and year of the quotation are needed for the fact check
    ERROR techs: the table is missing
          -> techs_TK.tsv is missing: a thread batch needs it (ROUND7_GUIDE "Files per thread batch")
    ERROR techs: file of another batch in the folder
          -> file of batch TL in the folder of batch TK
    ERROR tech text: name differs from the plan
          -> [TECH_HZ_STANDARD_TIME] name text is "Standard Times"; the plan's display name is "Standard Time" (binding)
    ERROR tech text: a text key is missing
          -> [TECH_HZ_STANDARD_TIME] text TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY is missing from the batch's GameText
    WARN  tech text: pedia too short
          -> [TECH_HZ_STANDARD_TIME] _PEDIA has 3 words; the guide asks for 120 to 200
    ERROR tech text: quote longer than 220 characters
          -> [TECH_HZ_STANDARD_TIME] _QUOTE has 303 characters; at most 220
    ERROR tech text: quote does not start with a double quote
          -> [TECH_HZ_STANDARD_TIME] _QUOTE must start with a double quote: "Quotation." - Author
    ERROR tech text: quote without " - Author
          -> [TECH_HZ_STANDARD_TIME] _QUOTE must have the form "Quotation." - Author (closing quote, blank, hyphen, blank)
    ERROR tech text: quote with square brackets
          -> [TECH_HZ_STANDARD_TIME] _QUOTE holds square brackets (the game reads them as markup; the weave adds its own)
    ERROR tech text: defined in another batch's text file
          -> [TECH_HZ_STANDARD_TIME] text TXT_KEY_TECH_HZ_STANDARD_TIME_STRATEGY is defined in Horizons_TL_CIV4GameText.xml, not in this batch's Horizons_TK_CIV4GameText.xml
    ERROR cost: iCost taken at the NEW grid column instead of the cost column
          -> [BUILDING_HZ_SELFTEST_PENDULUM_CLOCK_WORKS] iCost 555 breaks the mod cost table: TECH_HZ_PENDULUM_CLOCK has cost column 55 -> base 475 x1 = 475
    ERROR tech id: an unknown TECH_HZ_ as PrereqTech
          -> [BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS] unknown tech TECH_HZ_NOSUCH in <PrereqTech>
    ERROR tech id: a draft name that the plan renamed
          -> [BUILDING_HZ_SELFTEST_ATOMIC_TIMEKEEPING_WORKS] unknown tech TECH_HZ_ATOMIC_CLOCKS in <PrereqTech>
    ERROR tech id: a TECH_HZ_ of the plan as ObsoleteTech is accepted and ordered
          -> [BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS] ObsoleteTech TECH_HZ_WATER_CLOCKS (x31) is not later than PrereqTech TECH_HZ_STANDARD_TIME (x68.5)
    WARN  thread: a building on another thread's technology
          -> [BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS] PrereqTech TECH_HZ_SPINNING is not a technology of thread TK (guide rule 1: one of YOUR technologies)
    WARN  thread: a technology that unlocks nothing
          -> [TECH_HZ_STANDARD_TIME] no building or unit of this batch has it as PrereqTech (every technology must unlock something)
    ERROR names: a building named like a planned technology
          -> [BUILDING_HZ_SELFTEST_GREAT_CLOCK] English name "Spinning Wheel" is the name of TECH_HZ_SPINNING_WHEEL in the round-7 plan
    ERROR names: a building named like a wonder of the installed pack
          -> [BUILDING_HZ_SELFTEST_GREAT_CLOCK] English name "World Wide Web" is already used in the mod by TXT_KEY_BUILDING_HZ_WORLD_WIDE_WEB
    ERROR rehome: wrong header
          -> header must be exactly: type  kind  old_tech  new_tech  why   (found: type  kind  from  new_tech  why)
    ERROR rehome: neither live nor staged
          -> [BUILDING_NOSUCH] is neither a live nor a staged building
    ERROR rehome: old_tech is not the present PrereqTech
          -> [BUILDING_ATOMIC_CLOCK] old_tech is TECH_PHYSICS but its present PrereqTech is TECH_MODERN_PHYSICS (live)
    ERROR rehome: new_tech of another thread
          -> [BUILDING_ATOMIC_CLOCK] new_tech TECH_HZ_SPINNING is a technology of thread TL, not of TK
    ERROR rehome: new_tech is no technology of the thread
          -> [BUILDING_ATOMIC_CLOCK] new_tech TECH_PHYSICS is not a technology of thread TK (TECH_HZ_ATOMIC_TIMEKEEPING, TECH_HZ_MARINE_CHRONOMETER, TECH_HZ_PENDULUM_CLOCK, TECH_HZ...
    ERROR rehome: kind does not fit the Type
          -> [BUILDING_ATOMIC_CLOCK] kind unit does not fit the Type
    ERROR rehome: unknown kind
          -> [BUILDING_ATOMIC_CLOCK] kind must be building, unit, bonus-reveal or bonus-trade (found 'wonder')
    ERROR rehome: why is empty
          -> [BUILDING_ATOMIC_CLOCK] why is empty (say why it belongs there and give the verdict of tools\rehome_check.py)
    WARN  rehome: why without a verdict
          -> [BUILDING_ATOMIC_CLOCK] why carries no verdict of tools\rehome_check.py (SAFE-EARLIER | SAFE-SAME | SAFE-LATER | RISKY | FORBIDDEN)
    ERROR rehome: verdict FORBIDDEN
          -> [BUILDING_ATOMIC_CLOCK] rehome_check.py says FORBIDDEN: take the row out
    WARN  rehome: verdict RISKY
          -> [BUILDING_ATOMIC_CLOCK] rehome_check.py says RISKY: the coordinator decides
    ERROR rehome: listed twice
          -> [BUILDING_ATOMIC_CLOCK] listed twice
    ERROR rehome: a live unit, with its present technology
          -> [UNIT_CARAVEL] old_tech is TECH_SAILING but its present PrereqTech is TECH_COMPASS (live)
    ERROR rehome: a building of this very batch
          -> [BUILDING_HZ_SELFTEST_GREAT_CLOCK] is a building of this very batch: give it the right PrereqTech in your own XML
    ERROR rehome: proposed by two batches
          -> [BUILDING_ATOMIC_CLOCK] batch TL proposes to re-home it too: one technology per thing
    ERROR rehome: a table in a batch that is no thread
          -> only thread batches propose re-homes
    ERROR links: a link to a TECH_HZ_ that is not in the plan
          -> [TXT_KEY_TECH_HZ_WATER_CLOCKS_STRATEGY] link target TECH_HZ_NOSUCH does not exist
    ERROR rehome bonus: old_tech is not the present TechReveal
          -> [BONUS_ALUMINUM_WARES bonus-reveal] old_tech is TECH_PHYSICS but its present TechReveal is TECH_INDUSTRIALISM (live)
    ERROR rehome bonus: old_tech is not the present TechCityTrade
          -> [BONUS_ALUMINUM_WARES bonus-trade] old_tech is TECH_PHYSICS but its present TechCityTrade is TECH_INDUSTRIALISM (live)
    ERROR rehome bonus: a bonus kind on a building
          -> [BUILDING_ATOMIC_CLOCK bonus-trade] kind bonus-trade does not fit the Type
    ERROR rehome bonus: kind building on a bonus
          -> [BONUS_ALUMINUM_WARES] kind building does not fit the Type
    ERROR rehome bonus: the same row twice
          -> [BONUS_ALUMINUM_WARES] listed twice
    ERROR rehome bonus: not a bonus of the game
          -> [BONUS_NOSUCH bonus-reveal] is neither a live nor a staged bonus
    ERROR rehome bonus: a bonus that waits for no technology today
          -> [BONUS_ABORIGINE bonus-trade] has no TechCityTrade today: the bonus does not wait for a technology there, so there is nothing to re-home
    ERROR rehome bonus: new_tech of another thread
          -> [BONUS_ALUMINUM_WARES bonus-trade] new_tech TECH_HZ_SPINNING is a technology of thread TL, not of TK
    WARN  rehome bonus: neither row of a bonus carries a verdict
          -> [BONUS_ALUMINUM_WARES bonus-trade] why carries no verdict of tools\rehome_check.py (SAFE-EARLIER | SAFE-SAME | SAFE-LATER | RISKY | FORBIDDEN)
    ERROR rehome bonus: proposed by two batches
          -> [BONUS_ALUMINUM_WARES bonus-trade] batch TL proposes to re-home it too: one technology per thing
    ERROR gp names: the guide's wrong unit Type
          -> [Selftest Person Beta] unit UNIT_GREAT_SCIENTIST is not a live great-person unit - the Type is UNIT_SCIENTIST (live: UNIT_ARTIST, UNIT_DOCTOR, UNIT_GREAT_ADMIRAL, UNIT...
    ERROR gp names: already in the game
          -> [Aaron Burr] is already a name in the game: greatperson-name TXT_KEY_GREAT_PERSON_AARON_BURR
    ERROR gp names: listed twice
          -> [Selftest Person Alpha] listed twice
    WARN  gp names: too few
          -> 7 names; the guide asks for 8 to 12
    ERROR gp names: non-ASCII
          -> non-ASCII byte at line 3 (plain ASCII only: no accented letters, curly quotes or long dashes)
    ERROR gp names: also in another batch's table
          -> [Selftest Person Beta] is also in the great-people names of batch TL
    ERROR hints: not a list of strings
          -> must be a JSON list of strings (as staging\QG\_work\hints_QG.json)
    ERROR hints: not JSON
          -> is not readable JSON: Expecting value: line 2 column 1 (char 7)
    WARN  hints: three instead of two
          -> 3 hints; the guide asks for two
    ERROR hints: percent sign
          -> [hint 1] holds a percent sign (write "percent")
    ERROR hints: given twice
          -> [hint 2] is given twice
    ERROR hints: non-ASCII
          -> [hint 1] holds a non-ASCII character
    ERROR art: no icon row for a technology
          -> [hz_tech_standard_time] no icon row for technology TECH_HZ_STANDARD_TIME
    ERROR art: no icon row for a building
          -> [hz_selftest_standard_time_works] no icon row for building BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS
    ERROR art: a wonder without its splash
          -> [hz_selftest_great_clock] no splash row for wonder BUILDING_HZ_SELFTEST_GREAT_CLOCK (one painting, two formats)
    ERROR art: a national wonder without its splash
          -> [hz_selftest_horology_guild] no splash row for wonder BUILDING_HZ_SELFTEST_HOROLOGY_GUILD (one painting, two formats)
    ERROR art: id not lower-case hz_
          -> [HZ_Tech_Standard_Time] id must be lower-case hz_<name> (letters, digits, underscores)
    ERROR art: unknown kind
          -> [hz_tech_standard_time] kind 'button' is not one of icon, splash, event, portrait, flag, model, glyph
    ERROR art: requested twice
          -> [hz_tech_standard_time] icon requested twice
    WARN  art: an id that fits nothing in the batch
          -> [hz_tech_sundials] nothing in this batch has this art id (no technology, building, unit, civic, map resource or story)
    WARN  art: brief too short
          -> [hz_tech_standard_time] brief has 2 words: a painter who has never seen the thing needs two or three sentences
    ERROR art: wrong header
          -> header must be exactly: id  kind  subject  brief   (found: id  kind  brief)
    WARN  art: the table is not there yet
          -> art_TK.tsv is not there yet
    WARN  plan: a technology that is only in the draft
          -> TECH_HZ_STANDARD_TIME is only in the DRAFT plan (used 1 time): accepted, but it has no cost column until TECH_PLAN_R7.tsv holds it
    WARN  plan: cost of a building on a draft-only technology is not checked
          -> [BUILDING_HZ_SELFTEST_STANDARD_TIME_WORKS] iCost not checked: TECH_HZ_STANDARD_TIME is not in the final plan yet, so its cost column is unknown
    WARN  plan: the thread table says which technologies come from the draft
          -> the final plan (TECH_PLAN_R7.tsv) does not hold 1 of this thread's 5 technologies yet (TECH_HZ_STANDARD_TIME): they are taken from the draft, their cost column is unknown
    NOTE  plan: cost_columns.tsv behind the plan (the plan's cost_col is used, a note says so)
          -> round 7 note: content\r7\cost_columns.tsv is behind TECH_PLAN_R7.tsv (1 technologies new or changed): the plan's cost_col is used; refresh with python tools\build_cost...
    NOTE  plan: no cost_columns.tsv at all (says so in the summary)
          -> round 7: plan 141 technologies (141 final, 0 draft only); cost columns: NO cost_columns.tsv (live grid); civics: 0 (+0 options); technologies in this run: 0
    ERROR cost columns: a live technology without a frozen column
          -> [BUILDING_HZ_SELFTEST_WATER_CLOCKS_WORKS] iCost cannot be checked: TECH_CALENDAR has no row in content/r7/cost_columns.tsv (the live grid column is never used for cost...
    ERROR civics: a civic that is not in the plan
          -> [CIVIC_HZ_SELFTEST_EXTRA] not in CIVICS_PLAN_R7.tsv: the list of civics is fixed
    ERROR civics: a planned civic is missing
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] planned civic "Merchant Republic" (CIVICOPTION_GOVERNMENT) is missing
    ERROR civics: name differs from the plan
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] name text is "Selftest Wrong Name"; the plan's name is "Merchant Republic" (binding)
    ERROR civics: CivicOptionType differs from the plan
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] CivicOptionType is CIVICOPTION_GARBAGE; the plan says CIVICOPTION_GOVERNMENT
    ERROR civics: no CivicOptionType
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] no <CivicOptionType>: the engine would index option -1 (trap 4)
    ERROR civics: CivicOptionType unknown
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] CivicOptionType CIVICOPTION_NOSUCH is neither a live option nor a staged one
    ERROR civics: the first civic of the new option has a technology
          -> [CIVIC_HZ_BLOOD_FEUD] the FIRST civic of the new option CIVICOPTION_HZ_JUSTICE must be its default without a technology (found TechPrereq TECH_WRITING): no tech-less c...
    ERROR civics: no tech-less civic in the new option
          -> [CIVIC_HZ_BLOOD_FEUD] option CIVICOPTION_HZ_JUSTICE has 0 tech-less civics (none); exactly one, the default
    ERROR civics: two tech-less civics in the new option
          -> [CIVIC_HZ_BLOOD_FEUD] option CIVICOPTION_HZ_JUSTICE has 2 tech-less civics (CIVIC_HZ_BLOOD_FEUD, CIVIC_HZ_TRIAL_BY_ORDEAL); exactly one, the default
    ERROR civics: a tech-less civic that is not the first of its new option
          -> [CIVIC_HZ_TRIAL_BY_ORDEAL] a tech-less civic of a new option must be its first entry (the default is the first tech-less civic by index)
    ERROR civics: a tech-less civic in an OLD option
          -> [CIVIC_HZ_OLIGARCHY] no TechPrereq in the existing option CIVICOPTION_GOVERNMENT: a tech-less civic there is free from turn 0 and may become the default of civilizatio...
    ERROR civics: the default of the new option has an effect
          -> [CIVIC_HZ_BLOOD_FEUD] the default of a new option must have no effect, no upkeep and iAnarchyLength 0 (found <iCivicHappiness>): an old save receives it without its ef...
    ERROR civics: the default of the new option has an upkeep
          -> [CIVIC_HZ_BLOOD_FEUD] the default of a new option must have no effect, no upkeep and iAnarchyLength 0 (found <Upkeep>): an old save receives it without its effects bei...
    ERROR civics: a "Do NOT use" tag
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <iCityLimit> must not be used (with Overexpansion a civic whose limit is below the owner's city count cannot be adopted; ENGINE_FACTS_R7_C...
    ERROR civics: a dead tag
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <iLandmarkHappiness> must not be used (dead: overwritten by the next line the DLL reads; ENGINE_FACTS_R7_CIVIC (a))
    ERROR civics: a tag that no live civic uses (Do NOT use: untested)
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <bNoUnhealthyPopulation> must not be used (no live civic uses it: untested in this mod; ENGINE_FACTS_R7_CIVIC (a))
    WARN  civics: a live tag outside the whitelist
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <iHurryCostModifier> is not in the civic tag whitelist (ENGINE_FACTS_R7_CIVIC (a))
    ERROR civics: a misspelt tag
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] tag path <iCivicHapiness> is not used by any live CivicInfo (uses: 0) - misspelt, misplaced or unsupported
    WARN  civics: iAIWeight is accepted (whitelist) and range-checked
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] iAIWeight 50: use 2 to 10 (it is multiplied by the number of cities)
    ERROR civics: a building name that does not exist (trap 5)
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingType> names BUILDING_NOSUCH, which is not a Type of the installed game (an unknown name is dropped or lands on another building w...
    ERROR civics: a building of another round-7 batch
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingType> names BUILDING_HZ_SELFTEST_GREAT_CLOCK of round-7 batch TK: a civic may only name LIVE types (an unknown name lands on anot...
    ERROR civics: a list entry of the wrong kind
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingType> holds UNIT_WARRIOR, which is not a BUILDING type
    ERROR civics: a list read by position written value first
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingProductionModifier> must be <BuildingType> then <iProductionModifier> (lists are read by position: type first, value second); fou...
    WARN  civics: a list value outside the sane range
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingProductionModifiers> BUILDING_BARRACKS: 80 is outside the sane range 5..20
    ERROR civics: a building on a disabled technology
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <BuildingType> names BUILDING_ANDROMEDA_COLONY, a building whose technology is disabled (dead content)
    WARN  civics: CivicAttitudeChanges in the live three-part form is accepted; a civic of the batch may be named
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <CivicAttitudeChanges> CIVIC_HZ_CONSTITUTIONAL_MONARCHY: 9 is outside the sane range -3..5
    ERROR civics: YieldModifiers with two values
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <YieldModifiers> needs exactly 3 whole numbers (found 2, 0): the values are read by position
    WARN  civics: a yield line above the sane range
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <YieldModifiers> value 40 (position 2) is above the sane 6 for a middle civic
    WARN  civics: a plain number outside the sane range
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <iCivicHappiness> 12 is outside the sane range -2..3 for a middle civic (ENGINE_FACTS_R7_CIVIC (a))
    ERROR civics: growth modifier of -100
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] iPopulationgrowthratepercentage must stay above -100 (growth breaks, trap 12)
    WARN  civics: iInflation
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] iInflation 10: it dominates the AI's rating for a large empire; the guide keeps it 0
    ERROR civics: a property manipulator in another form
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <PropertyManipulators>: only the live form is allowed - PROPERTYSOURCE_CONSTANT / PropertyType / GAMEOBJECT_CITY / RELATION_ASSOCIATED / i...
    WARN  civics: a property amount outside the sane range
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] PROPERTY_CRIME -60 per turn is outside the sane range -25..10
    WARN  civics: only lines the AI cannot see
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] no line the AI can see (properties, capital and area lines do not count): add one, or iAIWeight 2-10
    WARN  civics: no upkeep
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] no <Upkeep>: a civic is a choice with a price
    ERROR civics: wrong Button path
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <Button> is Art/Interface/Buttons/Civics/x.dds; the naming rule needs Art/Interface/Buttons/Horizons/hz_civic_merchant_republic.dds
    ERROR civics: text key not by the naming rule
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] <Civilopedia> is TXT_KEY_CIVIC_HZ_MERCHANT_REPUBLIC_TEXT; the naming rule needs TXT_KEY_CIVIC_HZ_MERCHANT_REPUBLIC_PEDIA
    ERROR civics: Type without the CIVIC_HZ_ prefix
          -> [CIVIC_SELFTEST_PLAIN] Type must start with CIVIC_HZ_
    ERROR civics: TechPrereq unknown
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] unknown tech TECH_NOSUCH in <TechPrereq>
    ERROR civics: TechPrereq disabled
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] tech TECH_3D_PROJECTIONS in <TechPrereq> is DISABLED (dead content)
    WARN  civics: TechPrereq differs from the plan
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] TechPrereq is TECH_WRITING; the plan says TECH_HZ_BILLS_OF_EXCHANGE (allowed with a reason in the notes)
    WARN  civics: pedia too short
          -> [CIVIC_HZ_MERCHANT_REPUBLIC] _PEDIA has 2 words; the guide asks for 90 to 150
    ERROR civics: an entry for a LIVE civic (same Type)
          -> [CIVIC_MONARCHY] an entry for a LIVE civic (zDepend / same Type): the merge loses its UnitProductionModifiers and the texts of its CivicAttitudeChanges and unbalances ...
    ERROR civics: a zDepend file for a live civic
          -> [CIVIC_MONARCHY] an entry for a LIVE civic (zDepend / same Type): the merge loses its UnitProductionModifiers and the texts of its CivicAttitudeChanges and unbalances ...
    ERROR civics: wrong root element (the loader would read nothing)
          -> root element is <Civ4CivicsInfos>; the loader looks for <Civ4CivicInfos><CivicInfos><CivicInfo> and would read nothing
    ERROR civics: the list element misnamed
          -> unexpected <Civics> under <Civ4CivicInfos> (only <CivicInfos>)
    ERROR civic option: a second tag
          -> [CIVICOPTION_HZ_JUSTICE] <bPolicy>: a civic option holds Type and Description, nothing else
    ERROR civic option: not the option of the batch
          -> [CIVICOPTION_HZ_LAW] batch TV owns exactly one new option, CIVICOPTION_HZ_JUSTICE
    ERROR civic option: the short column title is missing
          -> [CIVICOPTION_HZ_JUSTICE] text TXT_KEY_CIVICOPTION_ABBR_HZ_JUSTICE (the short column title for the Foreign Advisor) is missing
    ERROR civic option: wrong Description key
          -> [CIVICOPTION_HZ_JUSTICE] <Description> must be TXT_KEY_CIVICOPTION_HZ_JUSTICE (found TXT_KEY_CIVICOPTION_JUSTICE_HZ)
    ERROR civic option: the option file is missing
          -> [CIVICOPTION_HZ_JUSTICE] batch TV must define the option CIVICOPTION_HZ_JUSTICE in Horizons_TV_CIV4CivicOptionInfos.xml
    ERROR civic option: no civic belongs to it
          -> [CIVICOPTION_HZ_JUSTICE] no civic of this run belongs to the option: every player would hold NO_CIVIC there (crash, trap 2)
    WARN  civic option: a title that is also another name is a WARN only
          -> [CIVICOPTION_HZ_JUSTICE] category title "Agriculture" is also the name of TXT_KEY_CIVICOPTION_AGRICULTURE, TXT_KEY_TECH_AGRICULTURE (live categories do that too, e.g. ...
    ERROR civics: art table without the icon of a civic
          -> [hz_civic_oligarchy] no icon row for civic CIVIC_HZ_OLIGARCHY
    WARN  civics: art table not there yet
          -> art_TV.tsv is not there yet (one icon row per civic)
    ERROR civics: a civic in a batch that is no civics batch
          -> [CIVIC_HZ_OLIGARCHY] civics belong to batches TV and TI only
    WARN  TX: the weave tool's verdict is part of the report (skipped here with --no-weave)
          -> not run (--no-weave)
    ERROR TX: a re-home merge entry with more than Type and PrereqTech
          -> [BUILDING_ATOMIC_CLOCK] re-home merge entry may hold only Type and PrereqTech (found iCost): every other tag would change the live entry
    ERROR TX: a re-home merge entry onto a technology outside the plan
          -> [BUILDING_ATOMIC_CLOCK] PrereqTech TECH_PHYSICS is not a technology of the round-7 plan
    ERROR TX: a re-home merge entry for a Horizons Type
          -> [BUILDING_HZ_SELFTEST_OLD_WONDER] a Horizons Type is re-homed in its own batch's XML, never by a merge entry
    WARN  TX: the weave tool says STALE (an input changed after the last emit): one warning, no error
          -> STALE, not broken: the plan, an author table or staged texts changed after the last emit (1 failed check, all of the stale kind) - run: python content/r7/weave/techwea...
    ERROR TX: the weave tool fails for real: errors
          -> techweave.py verify failed (exit 1)
    NOTE  TX: the weave tool passes: its last line is in the summary
          -> round 7 note: techweave.py verify: verify: 55 checks, 0 FAILED - the emitted files encode the plan, and revert gives back the original bytes
    WARN  TX: the accepted re-home table is not what the thread batches' tables say
          -> is not what the thread batches' tables say: 1 row only in the batches' tables (BUILDING_WATERCLOCK); 1 only in the accepted table (BUILDING_OPERA_HOUSE); 1 with anothe...
    ERROR TX: a bonus re-home merge entry with another tag
          -> [BONUS_ALUMINUM_WARES] re-home merge entry for a bonus may hold only Type, TechReveal and TechCityTrade (found iHealth): a restated value replaces the live one, a rest...
    ERROR TX: a bonus re-home merge entry onto a technology outside the plan
          -> [BONUS_ALUMINUM_WARES] TechCityTrade TECH_PHYSICS is not a technology of the round-7 plan
    ERROR TX: a bonus re-home merge entry without a technology
          -> [BONUS_ALUMINUM_WARES] re-home merge entry without <TechReveal> or <TechCityTrade>
    ERROR TX: a bonus re-home merge entry for a bonus that does not exist
          -> [BONUS_NOSUCH] zDepend patch targets a Type that does not exist
    ERROR TX: a bonus re-home merge entry for a bonus of the pack
          -> [BONUS_HZ_BEAMED_POWER] a Horizons Type is re-homed in its own batch's XML, never by a merge entry
    ERROR TX: a tech file with a wrong root
          -> root element is <Civ4TechInfo>; the loader looks for <Civ4TechInfos><TechInfos><TechInfo> and would read nothing
    ERROR TX: a generated tech entry that differs from the plan
          -> [TECH_HZ_WATER_CLOCKS] <iCost> is 999; the plan says 348
    ERROR TX: a generated tech entry in the wrong grid cell
          -> [TECH_HZ_WATER_CLOCKS] <iGridX> is 1; the plan says 32
    ERROR TX: a generated tech file that lacks technologies of the plan
          -> 140 technologies of the plan have no entry: TECH_HZ_SPINNING, TECH_HZ_DYEING, TECH_HZ_SPINNING_WHEEL, TECH_HZ_JACQUARD_LOOM, TECH_HZ_SYNTHETIC_DYES, TECH_HZ_SYNTHETIC_...
    ERROR TX: a tech entry with an unknown prerequisite technology
          -> [TECH_HZ_WATER_CLOCKS] unknown tech TECH_NOSUCH in <OrPreReqs/PrereqTech>
    ERROR TX: a tech entry with a misspelt tag
          -> [TECH_HZ_WATER_CLOCKS] tag path <iHapiness> is not used by any live TechInfo (uses: 0) - misspelt, misplaced or unsupported
    ERROR TX: a tech entry without a tag the engine needs in practice
          -> [TECH_HZ_WATER_CLOCKS] missing <Advisor> (ENGINE_FACTS_R7_TECH (c): needed in practice)
    ERROR TX: a technology that is not in the plan
          -> [TECH_HZ_SELFTEST_EXTRA] technology is not in the round-7 plan
    ERROR stories: the pacer hook is not provided by batch TX (one line for the whole file)
          -> Python function hzTapestryStoryTurn (in <PythonCanDo>) is neither in the mod's CvRandomEventInterface.py nor added by a staged core-patch script applied to a scratch c...
    ERROR stories: Type without the era number
          -> [EVENTTRIGGER_HZ_ZA_SELFTEST_TL_1] Type must be EVENTTRIGGER_HZ_ZA_E<nn>_<NAME>, <nn> = the two-digit era number of the story's technology, 00 Prehistoric .. 10 Stella...
    ERROR stories: the era number in the Type is not the era of the technology
          -> [EVENTTRIGGER_HZ_ZA_E03_SELFTEST_TL_1] the Type says era E03 but TECH_HZ_SPINNING is a technology of era 01 (Ancient): the pacer would put the story into the wrong cycle
    ERROR stories: the choices are not the three of the Type
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <Events> must be exactly EVENT_HZ_ZA_E01_SELFTEST_TL_1_1 .. _3 (found EVENT_HZ_ZA_E01_SELFTEST_TL_1_1, EVENT_HZ_ZA_E01_SELFTEST_...
    ERROR stories: another PythonCanDo
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <PythonCanDo> must be hzTapestryStoryTurn (the pacer; found none)
    ERROR stories: a weight other than -1
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <iWeight> must be -1 (the story fires on its own turn slot; found 500)
    ERROR stories: recurring
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] a story fires once per civilization: no <bRecurring>1
    ERROR stories: two technologies
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] a story requires exactly ONE technology (found TECH_HZ_SPINNING, TECH_WRITING)
    ERROR stories: a live technology instead of a TECH_HZ_
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] the required technology TECH_WRITING is not a TECH_HZ_* of the round-7 plan
    ERROR stories: a technology of a thread that another story batch tells
          -> [EVENTTRIGGER_HZ_ZA_E04_SELFTEST_TN_2] TECH_HZ_OPERA belongs to thread TS, which is told by batch ZB, not ZA
    ERROR stories: obsolete with the wrong gateway
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <ObsoleteTechs> must be TECH_MEDIEVAL_LIFESTYLE for a story of era 01 (found TECH_WRITING)
    ERROR stories: never obsolete although its era is early
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <ObsoleteTechs> must be TECH_MEDIEVAL_LIFESTYLE for a story of era 01 (found none)
    ERROR stories: a story of the last two eras that obsoletes
          -> [EVENTTRIGGER_HZ_ZA_E09_SELFTEST_TC_1] <ObsoleteTechs> must be absent (stories of the last two eras never obsolete) for a story of era 09 (found TECH_GALACTIC_LIFESTYLE)
    ERROR stories: a choice that touches research
          -> [EVENT_HZ_ZA_E01_SELFTEST_TL_1_1] <iTechPercent>: no choice of a story may give or take a share of research
    ERROR stories: no choice that costs nothing
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] no choice that costs nothing (every choice takes gold or needs a technology)
    ERROR stories: a building of another round-7 batch
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <Building> names BUILDING_HZ_SELFTEST_GREAT_CLOCK of round-7 batch TK: a story may name LIVE types only
    WARN  stories: no city picked
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] no <bPickCity>1: a story picks a city (by population) so that its effects stay local
    WARN  stories: the picture path is not the guide's art id
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] <EventArt> is Art/Event_Images/Horizons/hz_za_e01_selftest_tl_1.dds; the guide's art id is hz_za_selftest_tl_1 (Art/Event_Images...
    ERROR stories: no picture
          -> [EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1] no <EventArt> (Art/Event_Images/Horizons/hz_za_selftest_tl_1.dds)
    ERROR stories: art table without the picture of a story
          -> [hz_za_selftest_tl_1] no event row for story EVENTTRIGGER_HZ_ZA_E01_SELFTEST_TL_1
    WARN  stories: a thread with fewer than three stories
          -> thread TL (the Loom) has 2 stories; the guide asks for 3
    ERROR stories: an event of the batch outside the Type pattern
          -> [EVENT_HZ_ZA_SELFTEST_LOOSE] Type must be EVENT_HZ_ZA_E<nn>_<NAME>_1 .. _3
    ERROR map resource: a class with spacing (T1)
          -> [BONUS_HZ_SELFTEST_GINSENG] BONUSCLASS_LUXURY keeps 2 plots (plus world size) between its resources and the live ones fill that: a new resource there gets 0 copies, or...
    ERROR map resource: a class that is not for map resources
          -> [BONUS_HZ_SELFTEST_GINSENG] BONUSCLASS_MANUFACTURED is not a class for map resources (BONUSCLASS_MISC on land, BONUSCLASS_SEAFOOD at sea)
    ERROR map resource: no class (T6)
          -> [BONUS_HZ_SELFTEST_GINSENG] missing <BonusClassType>: the AI indexes an array with it, -1 writes outside the array (T6)
    ERROR map resource: placement order beyond 15 (T7)
          -> [BONUS_HZ_SELFTEST_GINSENG] <iPlacementOrder> must be 0..15 (found 16): -1 or nothing means "not a map resource", the placement loop runs 0..15 (T7)
    ERROR map resource: no placement order
          -> [BONUS_HZ_SELFTEST_GINSENG] <iPlacementOrder> must be 0..15 (found None): -1 or nothing means "not a map resource", the placement loop runs 0..15 (T7)
    WARN  map resource: an early placement order
          -> [BONUS_HZ_SELFTEST_GINSENG] <iPlacementOrder> 4; 9 is the tested value (after every live Earth resource, so that none loses a copy)
    ERROR map resource: iConstAppearance 0
          -> [BONUS_HZ_SELFTEST_GINSENG] <iConstAppearance> must be above 0 (found 0): it is what makes a bonus a map resource for the pedia and the trade screens
    ERROR map resource: bNormalize (T3)
          -> [BONUS_HZ_SELFTEST_GINSENG] <bNormalize>1: start normalisation takes the LAST fitting map resource - ours - and puts it beside every capital (T3)
    ERROR map resource: no MAPCATEGORY_EARTH
          -> [BONUS_HZ_SELFTEST_GINSENG] <MapCategoryTypes> must be exactly MAPCATEGORY_EARTH (found none): the second lock that keeps the resource off the Moon, Mars and space plots
    ERROR map resource: no terrain rule
          -> [BONUS_HZ_SELFTEST_GINSENG] no terrain rule (<TerrainBooleans>, or <FeatureBooleans> with <FeatureTerrainBooleans>): the resource can stand nowhere
    ERROR map resource: a feature rule without feature terrains
          -> [BONUS_HZ_SELFTEST_GINSENG] <FeatureBooleans> without <FeatureTerrainBooleans>: a feature only counts together with a listed feature terrain
    ERROR map resource: a terrain that is not on Earth
          -> [BONUS_HZ_SELFTEST_GINSENG] TERRAIN_LUNAR_DOME is not an Earth terrain: the new map resources are Earth only (section 1.6)
    ERROR map resource: an unknown terrain
          -> [BONUS_HZ_SELFTEST_GINSENG] unknown terrain TERRAIN_NOSUCH
    ERROR map resource: land without a relief flag
          -> [BONUS_HZ_SELFTEST_GINSENG] a land resource needs bHills, bFlatlands or bPeaks: with none of them it can stand nowhere
    ERROR map resource: sea terrains without the plain ones (T8)
          -> [BONUS_HZ_SELFTEST_OYSTERS] water terrains without TERRAIN_COAST / TERRAIN_OCEAN: when the map is made all water is still plain coast or ocean, so the resource would n...
    WARN  map resource: only the plain sea terrains (T8)
          -> [BONUS_HZ_SELFTEST_OYSTERS] only the plain water terrains are listed: in a running game the water is _POLAR / _TROPICAL / SEA / LAKE variants and canHaveBonus fails th...
    WARN  map resource: iMaxLatitude on land (T2)
          -> [BONUS_HZ_SELFTEST_GINSENG] <iMaxLatitude> on a land resource: on every map script but C2C_Sol the number is plain degrees and removes the resource from all but an equ...
    WARN  map resource: a latitude in degrees (T2)
          -> [BONUS_HZ_SELFTEST_GINSENG] <iMinLatitude> 60: the installed scale runs from 0 (equator) to about 14 (pole), 6.4 real degrees a unit (T2)
    ERROR map resource: two plot yields
          -> [BONUS_HZ_SELFTEST_GINSENG] <YieldChanges> needs exactly three whole numbers: food, production, commerce (found 0, 0)
    WARN  map resource: rich plot yields
          -> [BONUS_HZ_SELFTEST_GINSENG] plot yields sum to 9; 108 of the 118 live map resources sum to 3
    WARN  map resource: +2 happiness in every city (T11)
          -> [BONUS_HZ_SELFTEST_GINSENG] <iHappiness> 2: it counts once in EVERY city with access (T11); live map resources give 1 at most
    ERROR map resource: text key not by the naming rule
          -> [BONUS_HZ_SELFTEST_GINSENG] <Description> is TXT_KEY_BONUS_SELFTEST_GINSENG; the naming rule needs TXT_KEY_BONUS_HZ_SELFTEST_GINSENG
    ERROR map resource: no art define in the run (T4: crash at start)
          -> [BONUS_HZ_SELFTEST_GINSENG] art define ART_DEF_BONUS_HZ_SELFTEST_GINSENG is not in a *_CIV4ArtDefines_Bonus.xml of this run: a bonus without its art define crashes the...
    ERROR map resource: glyph index beyond the grid
          -> [ART_DEF_BONUS_HZ_SELFTEST_GINSENG] <FontButtonIndex> 300 lies beyond the glyph grid (0..249; 233..249 are the 17 free cells)
    WARN  map resource: the model is not staged yet
          -> [ART_DEF_BONUS_HZ_SELFTEST_GINSENG] model not staged yet: Art/Terrain/Horizons/hz_bonus_ginseng/hz_bonus_ginseng.nif (a bonus whose model is missing shows nothing on t...
    ERROR map resource: a model path that exists nowhere
          -> [ART_DEF_BONUS_HZ_SELFTEST_GINSENG] art file not found for <NIF>: Art/Terrain/Resources/Nosuch/nosuch.nif
    WARN  map resource: the button is not where the painted icon goes
          -> [ART_DEF_BONUS_HZ_SELFTEST_GINSENG] <Button> is Art/Interface/Buttons/Horizons/hz_bn_ginseng.dds; the painted icon goes to Art/Interface/Buttons/Horizons/hz_bonus_self...
    ERROR map resource: the art-define file breaks the schema (the game refuses the whole file)
          -> [line 7] schema (Caveman2Cosmos.xsd): Element 'bShadowCastor': This element is not expected. Expected is ( fInterfaceScale ).
    ERROR map resource: art table without its icon
          -> [hz_bonus_selftest_oysters] no icon row for bonus BONUS_HZ_SELFTEST_OYSTERS
    ERROR improvement merge: a tag besides the three allowed
          -> [IMPROVEMENT_FISHING_BOATS] <iPillageGold> in a merge entry for a live improvement: a restated tag REPLACES the live value - only Type, BonusTypeStructs and the verbat...
    ERROR improvement merge: the live PropertyManipulators not restated (T5)
          -> [IMPROVEMENT_PLANTATION] the live improvement has <PropertyManipulators> and the merge entry does not restate them: the merge would silently remove its pollution (T5) ...
    ERROR improvement merge: the restated PropertyManipulators differ (T5)
          -> [IMPROVEMENT_PLANTATION] the restated <PropertyManipulators> differ from the live block (they replace it): copy the live block verbatim (T5)
    ERROR improvement merge: PropertyManipulators where the live improvement has none
          -> [IMPROVEMENT_FISHING_BOATS] the live improvement has no <PropertyManipulators>; the merge entry would add some
    ERROR improvement merge: a live resource restated
          -> [IMPROVEMENT_FISHING_BOATS] BONUS_FISH is not a new resource of this batch: restating a live resource would change its values on the live improvement (the merge works ...
    ERROR improvement merge: for an improvement that is not live
          -> [IMPROVEMENT_NOSUCH_BOATS] Type must start with IMPROVEMENT_HZ_
    WARN  improvement merge: a later stage of the chain does not trade the resource
          -> [IMPROVEMENT_PLANTATION] grows into IMPROVEMENT_VERTICAL_FARM, which does not trade BONUS_HZ_SELFTEST_GINSENG: on these resources the improvement would never upgrade (...
    WARN  improvement merge: iDiscoverRand
          -> [IMPROVEMENT_FISHING_BOATS] BONUS_HZ_SELFTEST_OYSTERS: <iDiscoverRand> lets every such improvement without a resource roll for it each turn - a lever to be chosen on p...
    WARN  improvement merge: a resource that no improvement trades
          -> [BONUS_HZ_SELFTEST_OYSTERS] no improvement trades it (legal: its plot yield and RawVicinityBonus buildings work, but it is connected only by a city on the plot, a fort...
    ERROR map resource: a merge entry for a LIVE bonus is still refused
          -> [BONUS_FISH] Type already exists in the mod (a same-named entry would silently patch it)
