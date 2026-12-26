# HorizonsDev

Sources and tools of the **Horizons** content pack (round 1 installed 2026-11-10, round 2 on 2026-11-11, round 3
"Orbitals", round 4 "Curiosities" and round 5 "Epics" on 2026-11-12, round 6 "Atlas" on 2026-11-13, round 7
"Tapestry" on 2026-11-14, round 8 "Crescendo" on 2026-11-15 15:46 with two art updates: 2026-11-15 21:09 and
2026-11-16 01:25, round 9 "Firmament" on 2026-11-16 15:01, round 10 "Strata" on 2026-11-17, round 11 "Grandeur" on
2026-11-29, round 12 "Worldwright" (Acts III History, II Skylines and I Earthworks) on 2026-12-02, updated 2026-12-03
- the dates and records of each act are in `content\r12\INSTALL_R12.md`; engine in use `rebuilt15b`, `rebuilt14`
again if Act I is removed). Rounds 10-12 are described in `content\ROUND10_GUIDE.md`, `ROUND11_GUIDE.md` and `ROUND12_GUIDE.md`. The game does
not read this folder; it can be deleted without affecting play, but then the pack can only be removed by hand.

## Remove the pack

    python tools\integrate.py uninstall

Restores every `*.pre-horizons.bak` and deletes the pack's own folders and files. Close the game first: install,
uninstall and remove refuse while `Civ4BeyondSword.exe` runs.
- Restored: P2K building infos, the module load file, three FutureBuildings building files, `PrivateMaps\C2C_Sol.py`, and
  the four Python files the pack patches:
  - `Assets\Python\EntryPoints\CvCultureLinkInterface.py` and `Assets\Python\Contrib\DynamicCivNames.py` (rounds 2 and 6:
    coordinates and female leaders of the new civilizations);
  - `Assets\Python\Platyping\NaturalWonders.py` and `Assets\Python\EntryPoints\CvRandomEventInterface.py` (round 6: the
    natural-wonder quota, the volcano guard, the event wrappers).
- Deleted: the eight `Horizons` folders under `Assets` (module XML, text, buttons, wonder pictures, event pictures, leader
  pictures, flags, `art\Terrain\Horizons` = the 3D natural-wonder and resource models), `Assets\Python\Contrib\HzAtlas.py`
  and (round 7) `Assets\Python\Contrib\HzTapestry.py`.
- Round 7 "Tapestry" also restores, each from its `*.pre-horizons.bak`:
  - `Assets\XML\Technologies\CIV4TechInfos.xml`, the mod's CORE tech file (the weave shifts grid columns and adds
    prerequisites to existing technologies). It is put back and compared with its backup BEFORE the module folder with
    the new technologies is deleted - the patched core file without the module tech file would crash the game at start;
  - `Assets\res\Fonts\GameFont.tga` and `GameFont_75.tga` (the glyphs of the new map resources);
  - `Assets\Python\Screens\Advisors\CvCivicsScreen.py` and `CvForeignAdvisor.py` (the two new civic categories), and the
    round-7 blocks in `CvRandomEventInterface.py` and `DynamicCivNames.py`.
- Round 8 "Crescendo" also restores `Assets\Python\Screens\CvVictoryScreen.py` (the destinies page) and deletes
  `Assets\Python\Contrib\HzCrescendo.py`, `HzCrescendoData.py` and `Assets\art\Units\Horizons` (the animal re-skins);
  its glyph cells go with the two font backups above.

Start a new game afterwards. **Saves and round 7:** a game saved after any team owned or queued one of the new
technologies cannot be loaded once the technologies are gone ("Unreadable Save Game", a one-way door of the engine:
`content\r7\ENGINE_FACTS_R7_TECH.md` section 5). Saves from before round 7 load with and without it. `uninstall` and
`remove TX ...` print this note. A "tombstone" mode that keeps the Types as disabled technologies is not built; its
place is marked in `remove_batches()` of `tools\integrate.py`.

To take out single batches only - for example a whole round - and keep the rest of the pack (remove the later rounds
first: a batch that stays must not name a Type of a removed one, and remove refuses until they go together):

    python tools\integrate.py remove BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK
                                                                             (round 9 - as a whole, see below)
    python tools\integrate.py remove CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB MC MD MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA KY
                                                                             (round 8 - as a whole, only after round 9)
    python tools\integrate.py remove TX TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TV TI TR ZA ZB ZC TY
                                                                             (round 7 - as a whole, only after round 8)
    python tools\integrate.py remove AN AS AB AV AW AY AP AQ AA AO AX AG     (round 6 - only after round 7)
    python tools\integrate.py remove SR SA SB SG                             (round 5)
    python tools\integrate.py remove QF QC QP QA QH QZ QG                    (round 4 - only after round 5: SR names a troupe)
    python tools\integrate.py remove OH OW OP OT OU OE OG                    (round 3 - only after round 5: SR names its ships)

(deletes those batches' XML and text from the game and, since round 7, also the pictures only they used and their
entries in the three shared generated art-define files - what any batch that stays still refers to is kept. Round 6
also loses its 3D model files, AY's Python patches are reverted and HzAtlas.py deleted, and AP / AQ's lines are taken
out of the two culture Python files. AV, AW, AO and AX call AY's Python function `hzAtlasStoryTurn`: `remove AY` is
refused while any of them stays. `--force` removes anyway. To keep a later `assemble` + `install` from bringing them
back, also take the codes out of `BATCHES` in `tools\integrate.py`.)

Round 7 goes as a whole: the removal above leaves the game exactly as it was after round 6 (proved byte for byte on a
copy, `tools\R7_TOOLS.md`). What `remove` does and refuses for it:
- `TX` (the weave) takes the patch off the core tech file FIRST, checks it against the backup, and only then deletes
  the module tech file, the Tapestry Python (`HzTapestry.py`, the four patched Python files) and the re-home entries.
  It is refused while any batch that stays names a `TECH_HZ_*` - that is every other round-7 batch.
- A thread batch (`TL` ... `TD`) carries the texts of its technologies: removing it while `TX` stays is refused (the
  tree would show raw text keys).
- `TR` (map resources) puts the two original game fonts back and deletes its models.
- Batches of earlier rounds that the re-homes moved onto new technologies are untouched files: their entries simply
  have their old technology again once `TX` is gone.
- Should an install or a removal ever be interrupted, `python tools\integrate.py check` names the state of the tech
  unit (exit code 1) and `python tools\integrate.py install` repairs it. The only state an interruption can leave is
  "module tech file without the core patch", with which the game still loads.

Round 8 also goes as a whole and leaves the game exactly as round 7 had it (proved byte for byte on copies, after
the install and after each update; `tools\R8_TOOLS.md`): the round-8 tech unit is swapped back to the archived round-7
one (`tools\tech_units\r7`, fonts `tools\tech_units\r7_fonts`), DA's Python patches are reverted, and the 17 files of
earlier rounds that round 8 replaced come back from `backups\r7_state`. Saves made with round 8 do not load after
it. The engine is separate: `python engine\dllswap.py use rebuilt6` (round 7's engine).

**Taking back only an update of round 8** (game closed): install a kept earlier final.

    $env:HZ_FINAL_ROOT = "<HorizonsDev>\backups\final_r8_2109"     (= before update 2; final_r8_1546 = before update 1)
    python tools\integrate.py install
    Remove-Item Env:HZ_FINAL_ROOT

`final\` stays the latest assembly, so a later plain `install` brings the update back.

Round 9 goes as a whole too and leaves the game exactly as round 8 had it (proved byte for byte on copies of the
round-8 game with the real final; `tools\R9_TOOLS.md`): its files go, BA's Python patches are reverted, and the 6
round-8 files it replaced (the three generated art-define files, `HzTapestry.py`, both fonts) come back from
the archive `backups\r8_state`. While any round-9 batch is installed, `remove` REFUSES every round-8 and
round-7 batch (`TX` included) - round 9 goes first. Saves made with round 9 should be treated as not loadable after
its removal (untested). The kept final of the round-8 install is `backups\final_r8_0125`.

Rounds 10, 11 and 12 also go back newest first; each removal puts back what it replaced from its own state archive
(`backups\r9_state`, `r10_state`, `r11_state`) and is proved byte for byte on copies (`tools\R10_TOOLS.md`,
`R11_TOOLS.md`, `R12_TOOLS.md`):

    python tools\integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG
                                                                             (round 17 - as a whole, first of all)
    python tools\integrate.py remove JK                                      (round 12 Act III: the History screen)
    python tools\integrate.py remove VK VL                                   (round 12 Act II: the 18 wonder models)
    python tools\integrate.py remove KA KB KT KS KE KP KX                    (round 12 Act I: Earthworks)
    python tools\integrate.py remove RW RP RH RC RF RM RG RB RU RJ RK RO RD RA RT RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA UB UC UD UE UM UR NA NB PA PB PC PF PG PH IA IB IC ID IE JB JC EA EB EC WM WN LG KZ
                                                                             (round 11 - only after all of round 12)
    python tools\integrate.py remove GX GW GS GL GO GE GU GK                 (round 10 - only after round 11)

- **Round 12** goes act by act, in any order. Act III takes its four blocks out of `CvMainInterface.py` and its line out
  of `Config\init.xml` and deletes `HzHistory*.py`; Act II takes the models out of the shared building art define and
  deletes their files. **Act I** takes its batches out together: its blocks in `CvRandomEventInterface.py` and
  `init.xml`, the build-schema lines, the round-12 technologies (the tech unit goes back to round 11's,
  `tools\tech_units\r11`), the re-homes (Polder, Super-Greenhouse Works get their old technologies back), and **the engine
  goes back to `rebuilt14`** (recorded in `backups\r12_engine.json` at the install). **A save made while Act I was
  installed does not load after its removal** (it holds round-12 technologies, builds and features); Acts II and III
  leave nothing in a save.
- **Round 11** puts the round-8 tech unit back and needs round 12 out first; saves made with round 11 do not load
  after its removal. **Round 10** puts the engine back to the one recorded before it (`backups\r10_engine.json`).
- **Round 17** goes as a whole, and first. A single round-17 batch is refused, and so is every batch of round 16 or
  older (patch 16.1 included) while round 17 is in. The remove deletes its 36 module and text files and 422 pictures.
  It also takes its 96 movie defines out of the shared `Horizons_CIV4ArtDefines_Movie.xml`. The game is then byte for
  byte as before round 17 (proved on a copy, `content\r17\INSTALL_R17.md` sections 5 and 7; and in the live game, a
  save of turn 2046 loads and plays without it, `content\r17\BENCH_R17.md` T6). **A save made while round 17 was
  installed does not load after its removal**: it holds round-17 buildings. Afterwards run
  `python tools\integrate.py check --deep --dll rebuilt21`.

Two things outside the pack are separate and stay until removed on their own:

| what | why it is there | undo |
|---|---|---|
| `Assets\CvGameCoreDLL.dll` and `Assets\CvGameCoreDLL.pdb` | performance: the game engine rebuilt from the mod's own source with speed fixes (see "Engine work" below) | `python engine\dllswap.py use original` (the mod's own files are kept as `CvGameCoreDLL.dll.pre-horizons-perf.bak` and `CvGameCoreDLL.pdb.pre-horizons-perf.bak`) |
| one line in `Assets\Config\init.xml` and `Assets\Python\Contrib\HorizonsBench.py` | the test / benchmark hook; it does nothing unless `bench\control.txt` exists | restore `init.xml.pre-horizons2.bak`, delete the `.py` |

## Rebuild after editing content

(2026-11-18) World Wonders were raised to the core median of their era by `tools/wonder_rebalance.py` (applied to
`staging\` and `final\`; see `content\balance\README.md`). After regenerating any batch whose generator rewrites
building values, run `python tools\wonder_rebalance.py apply staging` before `assemble.py`.

(2026-12-13) 223 weak buildings of ours were raised to the core era median of their class by `tools/building_raise.py`
(applied to `staging\`, `final\`, `content\r14\staging\` and the installed `Assets\Modules\FutureBuildings`; see
`content\balance\raise\README.md`). After regenerating any batch whose generator rewrites building values, run
`python tools\wonder_rebalance.py apply staging` FIRST and then `python tools\building_raise.py apply staging` (and
`apply content\r14\staging` for a round-14 batch) before `assemble.py`. 7 of the raised buildings are World Wonders the
wonder plan also touched: `wonder_rebalance.py check` reports their new values as differences - that is expected.

    python tools\assemble.py        (fixes, guide pages, gather, art pack, validation, map staging)
    python tools\integrate.py install

Round 7 "Tapestry" (2026-11-14; what the tools do and their proofs: `tools\R7_TOOLS.md`):
- Before assembling, the round's pictures are rendered into `art\prod`: `set PAINT_MODE=icon` (then `splash`, then
  `event`) and `python art\build_art.py render --r7` (four render processes; `--r7` never touches a master of an
  earlier round). `python art\build_art.py status --r7` lists what is missing; the 17 font glyphs of the new map
  resources come from `python art\glyphs_r7.py`.
- `assemble.py` also runs the weave (`content\r7\weave\techweave.py emit` + `verify`: the module tech file with the
  141 technologies and the patch of the mod's core tech file), `tools\rehome_apply.py apply` (the accepted re-homes of
  `content\r7\rehome_accepted.tsv`), `tools\gen_ty.py` (guide pages) and `integrate.py fonts` (the two game font
  textures with the new resource glyphs).
- `python tools\integrate.py check` exits with code 1 when the tech unit is not whole ("HALF STATE": the game loads;
  "CRASH STATE": do not start the game) - `python tools\integrate.py install` repairs both.
  `python tools\core_units.py check` prints only the two core units (tech file, fonts).

Round 8 "Crescendo" (2026-11-15; everything the tools do, every proof and the install records: `tools\R8_TOOLS.md`):
- Pictures: `python art\build_art.py render --r8` / `status --r8` / `collisions` (18 painter modules
  `art\icons_r8_*.py`; glyphs `art\glyphs_r8.py`). No round-8 file may have the path of a round-7 game file.
- `python tools\assemble.py --no-weave --no-pack-models` (no `--keep-going`: it must pass) runs the round-8 weave
  (`content\r8\weave`, 316 technologies; the round-7 tech unit is archived in `tools\tech_units\r7`), DA's tables
  (`staging\DA\_work\gen_da_data.py`), the KY guide pages (`tools\gen_ky.py`), the re-homes
  (`tools\rehome_apply_r8.py accept` + `apply`), validates every batch with `tools\validate_r8.py`, and gather runs
  the 3D kit on every delivered model and texture (stops on a failure).
- Then `python tools\integrate.py install` (game closed, bench idle) and `python tools\integrate.py check --deep`
  (exit 0). Before and after: `python tools\fingerprint.py take tools\fingerprint_<when>.json` and `diff` (art files
  are compared by size and time only).
- Validator with the pack installed: `python tools\validate_r8.py staging\<B> ...` judges against the game WITHOUT the
  installed `Horizons` module (`HZ_EXCLUDE=Horizons` is its default; an empty value judges the installed game).

Round 9 "Firmament" (2026-11-16; tools, proofs and install record: `tools\R9_TOOLS.md`):
- No technologies (the tech unit stays round 8's). Pictures: `python art\build_art.py render --r9` / `status --r9` /
  `collisions` (8 painter modules `art\icons_r9_*.py`, glyphs `art\glyphs_r9.py`); BR's models: `art3d\scenes\_r9_pack.py
  verify` / `copy staging\BR\Assets\art\Terrain\Horizons` (`content\r9\MODELS_R9.md`). No round-9 file may have the path
  of a round-8 game file.
- `python tools\assemble.py --no-weave --no-pack-models` also writes the BK guide pages (`tools\gen_bk.py`) and validates
  the 15 round-9 batches together with `tools\validate_r9.py` (with `hz_r9.py`, `selftest_r9.py`, `names_r9.py`,
  `slots_check_r9.py`; rebuild its base with `tools\build_refs_r9.py` after any install). gather patches final's
  `HzTapestry.py` with DA's and then BA's insertions.
- `install` first archives the round-8 files it replaces in `backups\r8_state`; BR's 14 glyphs sit in font row 13
  (FontButtonIndex -100 ... -87). `python tools\fingerprint.py take <out> --art` also hashes the pack's art.

Round 17 "Mosaic" (installed 2026-12-20 01:50; 326 buildings and wonders for the 263 technologies that had fewer than
two worthwhile ones; player's guide `content\ROUND17_GUIDE.md`):
- The papers are in `content\r17\`:
  - `DECISIONS_R17.md`: the census and the rules;
  - `INSTALL_R17.md`: the unit, the tools, the sandbox proofs and the install record (section 8);
  - `R17_TOOLS.md`: the author tools;
  - `BENCH_R17.md`: the game tests;
  - `COUNTS_R17.md`: the numbers;
  - `SMOKE_R17.md`: the steps for a person's eyes;
  - `catalog\CATALOG_R17.md`: the catalogue page.
- The plan is `content\r17\research\thin_techs_r17.tsv`. The batches are FP FQ FH FL FM FR FI FT FU FO FS (by era,
  `content\r17\BATCHES_R17.tsv`) and FG (guide pages and hints). They are written under `content\r17\staging\<B>` and
  mirrored to `staging\<B>`.
- After editing a batch, run these:
  - `python -B content\r17\tools\gen_fg.py` (the guide pages);
  - `python -B content\r17\tools\_stageb\sync_staging_r17.py sync` (the mirror; it refuses while FG is stale);
  - `python -B content\r17\tools\_stageb\check_round_r17.py` (it must say WHOLE ROUND: CLEAN).
- Pictures:
  - `python art\build_art.py promote --r17`, which copies the painted masters of `art\out\r17_<b>` into `art\prod`;
  - `python -B content\r17\tools\_stageb\art_r17.py xref` / `masters` check them.
- Then `python -B tools\assemble.py --no-pack-models --dll rebuilt21 --r13-acts=I,II` and
  `python -B tools\integrate.py install --dll rebuilt21`.
- `tools\hz_r17.py` is round 17's registry for the shared tools. `python -B tools\test_stage.py install --r17-unit`
  stages the round for a bench run without installing it.

- `staging\<BATCH>\` - the content, one folder per batch.
  Round 1: HP HA HC HR HI HT HN = wonders by era, HL = legacy sets, IG = Uranus / Neptune, RS = trade goods, EV = events,
  UN = units, PD = Sol guide, XX = generated guide pages.
  Round 2: FW = future-era Earth wonders, EE / EL = events of the early / later ages, UA = units of the ages,
  PJ = projects, great-people names and hints, LD = leaders and civilizations, XY = generated guide pages.
  Round 3 "Orbitals" (cities in orbit become population-driven megacities): OH = habitat hulls, life support and
  per-citizen districts (generated by `staging\OH\_work\gen_oh.py`: one table holds every number), OW = wonders,
  OP = power beaming and trade goods, OT = tile improvements for open space, OU = seed ships and liners, OE = events,
  OG = generated guide pages "Orbital 1-5", hints and great-people names (`tools\gen_og.py`).
  Round 4 "Curiosities" (the strange, funny and wonderful side of real history): QF = follies, QC = cabinets of
  curiosity (wonders, three ordinary buildings, the Kunstkammer set), QP = travelling players (touring troupes with the
  Perform action: an outcome mission with embedded Python, own OutcomeInfos), QA = happy accidents, QH = hoaxes, manias
  and bloodless wars, QZ = famous animals (events and four memorial buildings that only an event can grant), QG =
  generated guide pages "Curiosities 1-4", hints and great-people names (`tools\gen_qg.py`; hints in
  `staging\QG\_work\hints_QG.json`, names in `gp_names_QG.tsv`). Every batch has its generator under `_work\`.
  Round 5 "Epics" (quests that run through history): SR = world races (a race opens for every civilization at once
  when the first one knows its technology; the first to reach the goal wins a one-of-a-kind trophy and the race closes
  for everybody else - global triggers and events, see `content\ROUND5_GUIDE.md` for the engine rules with DLL line
  numbers), SA and SB = sagas (chains of chapter quests from the first ages to the Sol era; each chapter's choices
  open the next chapter's quest, the last grants the saga's crown), SG = generated guide pages "Epics 1-4", hints and
  great-people names (`tools\gen_sg.py`; hints in `staging\SG\_work\hints_SG.json`, names in `gp_names_SG.tsv`).
  In-game test: `bench\scenarios\epics_check.py` (needs `ctl:scn_r5_lists=<...>\r5_lists.tsv` from
  `python bench\scenarios\make_r5_lists.py`; it lets the engine's own per-turn event pass fire every step and sets up
  one step per chain per turn; lines start with `R5`).
  Round 6 "Atlas" (installed 2026-11-13: 470 files - 46 natural wonders with 46 new 3D models, 53 landmark
  buildings, 46 wonder stories, 16 civilizations / 17 leaders, 30 spirits, outbound wonders, worldships, 11 guide
  pages; models re-installed at 21:12 and 22:14, see "Installs" below; the world itself gets wider; guide `content\ROUND6_GUIDE.md`, engine rules with DLL line numbers
  `content\r6\ENGINE_FACTS_R6.md`, what the tools do `tools\R6_TOOLS.md`):
  - AN = 28 natural wonders of the Earth and AS = 18 of the Solar System. Each is a map feature
    `FEATURE_PLATY_HZ_NW_<NAME>` with its own 3D model, a discovery picture and a button. The mod's own natural-wonder
    script places one copy of each on every new map. Rules: `iAppearance -1` (otherwise the engine plants copies
    around the starts), food + production at least 1.
  - AB = 53 landmark buildings: a "Wonder of Nature" for each new wonder (its button is the wonder's own) plus seven
    for any wonder nearby.
  - AV / AW = one true story per wonder (Earth / space), an event for the civilization that holds it.
  - AY = the Great Survey (a once-per-game decision that puts the wonders into a map that has none), its Python
    `Assets\Python\Contrib\HzAtlas.py`, and the patches of the mod's own natural-wonder and event Python.
  - AP / AQ = 16 civilizations and 17 leaders.
  - AA = Spirit of the Age: in each era every civilization chooses one of three spirits.
  - AO = great telescopes, probes and the reports that come back.
  - AX = the Worldship Yard and six worldships that leave for real stars (Depart action), with letters home.
  - AG = generated guide pages "Atlas", hints and great-people names (`tools\gen_ag.py`).

  The stories of AV, AW, AO and AX are paced by AY's `hzAtlasStoryTurn`, so they need AY installed.
  - **Core patches** (applied by `integrate.py install`, each file kept once as `*.pre-horizons.bak`, which uninstall
    restores; `remove` takes a batch's part out again):
    - `staging\AY\_work\apply_core_patch_ay.py` changes `Platyping\NaturalWonders.py` (the map-size quota of Earth
      wonders) and `EntryPoints\CvRandomEventInterface.py` (no new volcano on any natural wonder; five
      `hzAtlas*` wrappers);
    - `tools\core_patch.py` applies `staging\AP|AQ\core_patch_<B>.tsv` (Culturally Linked Starts coordinates in
      `CvCultureLinkInterface.py`, female leaders in `DynamicCivNames.py`, one marked block per batch after LD's lines).
  - **3D models**: the kit is `art3d\` (`art3d\README.md`, `NIF_NOTES.md`; one scene script per wonder in
    `art3d\scenes`, results in `art3d\out`). `python art3d\pack_models.py` (run by assemble) writes each wonder's art
    define and copies the verified models into `staging\AN|AS\Assets\art\Terrain\Horizons`; a wonder without a good
    model falls back to an existing model of the mod. A damaged .nif crashes the game at start without a log line:
    gather and install copy every file through a temporary name with a size + hash check, and artcheck re-reads every
    model with `art3d\nifkit.py verify`.
  - **Pictures in the game**: `bench\SHOTS.md` (window grabs from scenarios, the locked-session caveat),
    `bench\ATLAS_TESTS.md` (the round-6 game tests and their results), `bench\scenarios\atlas_check.py`,
    `atlas_save_probe.py`. Pictures:
    - `bench\out\r6pic_nw4\sheets`: all 46 wonders on the map before the model fixes;
    - `r6pic_fix1`, `r6pic_fix5`: after the fixes;
    - `r6pic_stage1b`: a new civilization's city and flag, popups, pedia pages.
  - **Installs** (each `python tools\integrate.py install`, verified byte for byte; details in `tools\R6_TOOLS.md`):
    - 2026-11-13 15:50: the whole round, 470 files.
    - 21:12: 24 models reworked after real in-game pictures showed square base plates and vertical rim walls that the
      offline preview had hidden. 3 textures added, 1 removed, 47 files changed.
    - 22:14: Tiger Stripes and Triton Geysers again; 1 texture removed, 5 files changed.
    Since the second install, `install` also deletes files of the pack's own folders that a new assembly no longer
    carries (copies in `backups\pruned_<time>`). Fingerprint of Assets + PrivateMaps after the last install:
    `tools\fingerprint_after_install_r6c.json` (4,074 files; `python tools\fingerprint.py take <out>` / `diff <a> <b>`).
  - **Going back to earlier models** (each followed by `python tools\integrate.py install` with the game closed):
    - `python backups\r6_install2\restore.py`: the 21:12 models;
    - `python backups\r6_install1\restore.py`: the first install's models.
    Each puts its model pack back into `staging\AN` / `staging\AS` and its tree into `final\`.
  - **Model fallback switch**: `python art3d\pack_models.py --fallback` (all wonders, or `--fallback AN` for one batch)
    puts every wonder on an existing, proven model of the mod. One wonder alone: `"fallback": true` in
    `art3d\out\hz_nw_<name>\meta.json`, then `python art3d\pack_models.py`. Then assemble + install.
    `pack_models.py --check` shows which wonder is on which.
  - **Remove round 6 alone**: `python tools\integrate.py remove AN AS AB AV AW AY AP AQ AA AO AX AG`.
  - **Still needs the player's eyes** (unattended runs cannot judge these; details in the memory note on smoke tests):
    - A1: the wonders at the player's own zoom; several still read as a low mound with a steep bank.
    - A2: space wonders at the edge of their small body can overhang space.
    - A3: event popups at the player's resolution; at 1600x900 the choice buttons are below the fold.
    - A4: the Great Survey's three choices in an existing game.
    - A5: a worldship's Depart action.
    - A6: the 16 civilizations and 17 leaders in Custom Game, with Culturally Linked Starts.
    - A7: the city screen with a Wonder of Nature building.
    - A8: the pace of stories and reports, and whether each Spirit of the Age is a real choice.
  Round 7 "Tapestry" (installed 2026-11-14 18:51: 2,310 files in `final\Assets`; the player asked for "an expansion
  that is even larger ... Buildings, techs, civics, wonders, and more" and for the new technologies to be woven INTO
  the tree; guide `content\ROUND7_GUIDE.md`, working papers `content\r7\`, what the tools do `tools\R7_TOOLS.md`,
  game tests `bench\TAPESTRY_TESTS.md`):
  - **The weave**: 141 new technologies in 19 threads (TL Loom, TH Hearth, TN Tally, TC Chart, TK Hour, TQ Keel, TM
    Remedy, TS Song, TJ Scales, TP Purse, TA Arch, TF Furrow, TG Forge, TW Word, TU Lamp, TB Naturalist, TE Engine, TO
    Orbit, TD Deep) stand inside the main tree: 146 existing technologies now require them, the tree has 149 columns
    (12 inserted). Plan `content\r7\TECH_PLAN_R7.tsv`; generator `content\r7\weave\techweave.py` (`check`, `emit`,
    `verify`; lever `COST_FACTOR` in `weave_emit.py`). The new technologies load from the module file
    `Horizons_TX_CIV4TechInfos.xml`; the changes to existing technologies are a scripted patch of the CORE file
    `Assets\XML\Technologies\CIV4TechInfos.xml` (backup `.pre-horizons.bak`). The two are one unit ("tech unit",
    `tools\core_units.py check`): a patched core file without the module file crashes the game at start.
  - Each thread batch: its technologies' texts and quotations (`techs_<B>.tsv`), ordinary buildings, World Wonders and
    one capstone National Wonder - 308 buildings in all (201 ordinary, 88 World Wonders, 19 National Wonders) - and its
    re-homes: `content\r7\rehome_accepted.tsv` moves 121 existing buildings, units and resources onto the new
    technologies (`tools\rehome_apply.py`: merge entries in `zDepend_Horizons_TX_*` for the mod's own things, marked
    lines in the pack's earlier batches; `tools\rehome_check.py` judges a move).
  - TV + TI = 70 civics, among them two new categories, Justice and Foreign Affairs (module civic-option files; the
    Foreign Advisor and civics screen are patched by TX). A new civic takes the anarchy length of the live civics of
    its category (C2C anarchy grows with the number of cities).
  - TR = 17 map resources (land: `BONUSCLASS_MISC`, placement order 9) with 3D models (`art3d\scenes\hz_bn_*.py`),
    medallions and font glyphs (cells 233-249 of the two game fonts = the "font unit": `GameFont.tga` and
    `GameFont_75.tga` are replaced with backups), and 22 buildings that need the resource in the city radius.
  - ZA ZB ZC = 57 true stories (events, paced by `hzTapestryStoryTurn`).
  - TX = the weave's files, `Assets\Python\Contrib\HzTapestry.py` ("The Old Books": a game begun before the round is
    offered the new technologies behind it once, humans before AI players; "The Prospectors": the new resources for
    an existing map; the story pacer), and the patches of four Python screens / entry points.
  - TY = generated guide pages "Tapestry 1-48", hints and great-people names (`tools\gen_ty.py`).
  - Checks that every batch passed: its own `verify_<b>.py`, `tools\hz_validate.py`, an independent fact check
    (`staging\<B>\_work\factcheck_<B>.md`, about 85 corrections) and one balance review of the whole round
    (`content\r7\REVIEW_R7.md`).
  - **Saves**: a game saved after any team owned or queued a round-7 technology cannot be loaded once the
    technologies are removed (`integrate.py remove ...` and `uninstall` print this).
  Round 8 "Crescendo" (installed 2026-11-15 15:46, 56 batches, 4,024 files in `final\Assets` after the two
  updates; guide `content\ROUND8_GUIDE.md`, working papers and standing decisions `content\r8\` (`DECISIONS_R8.md`,
  `INSTALL_CHECKLIST_R8.md`), reviews `content\r8\review\`, game tests `bench\CRESCENDO_TESTS.md` - finished, no
  content fault open):
  - 20 threads (C?) extend the round-7 weave to 316 technologies, each with buildings, wonders and a capstone; DS + four
    new victories ("destinies": DV Voyage, DG Garden, DC Concord, DK Chronicle - building thresholds, finale wonders,
    epilogues; DA = their Python `HzCrescendo.py` / `HzCrescendoData.py`, the victory-screen patch and the victories
    file); DF = 12 opt-in Great Filters; first-time areas: units (M?), promotions, religions and corporations (font
    cells by character code, engine `rebuilt7g`), a property, specialists, civics (V?), stories (Z?), animals and
    cultures (WA WC), improvements (WI WT), YP YS YE, JA, XA "Almanac", KY = guide pages, hints, great-people names.
  - 69 re-homes (`content\r8\rehome_accepted_r8.tsv`; merge entries in `zDepend_Horizons_DA_*`).
  - 3D follow-up (`content\r8\MODEL_BRIEF_R8.md`, kit `art3d\`): WA's 18 animal re-skins under
    `Assets\art\Units\Horizons\Animals\` and WI / WT's 13 improvement models under `art\Terrain\Horizons\hz_impr_*`
    came with update 1 (21:09); update 2 (2026-11-16 01:25) replaced 7 of those files after the game pictures.
  Round 9 "Firmament" (installed 2026-11-16 15:01, 15 batches, 584 files; guide `content\ROUND9_GUIDE.md`, working
  papers and standing decisions `content\r9\` (`DECISIONS_R9.md`), reviews `content\r9\review\`, game tests
  `bench\FIRMAMENT_TESTS.md`): about 375 buildings for orbital cities, so that a habitat has as much to build as an
  Earth city in the last three eras - BS instruments, BL laboratories, BM wardens, BI foundries (+ 4 trade goods made
  in orbit), BE harbours, BH commons, BC agora, BG charters (eight habitat charters, not exclusive, each with a line of
  four steps gated by city size), BZ reaches (place-bound lines), BX / BY / BQ = 55 World Wonders of the Nanotech,
  Transhuman and Stellar eras; BR = 14 map resources of open space with 11 improvements, the space workers' builds,
  one building each, 3D models and font glyphs; BA = the Lodes survey (`HzFirmament.py`: places BR's resources once in
  a game begun before the round; patches `HzTapestry.py` and `CvRandomEventInterface.py`); BK = guide pages
  "Firmament 1-25" and hints.
  `staging\REVIEW_LOG.md`, `staging\REVIEW_LOG_R2.md` and `staging\REVIEW_LOG_R3.md` list everything the reviews changed
  and why (round 4: `staging\REVIEW_LOG_R4.md`). Guides for authors: `content\AUTHOR_GUIDE.md`, `content\ROUND2_GUIDE.md`,
  `content\ROUND3_GUIDE.md`, `content\ROUND4_GUIDE.md`;
  `content\r3\showb.py` / `shows.py` print what a live / a staged entry does.
- `art\` - the procedural painter (`paint.py`, `kit*.py`), one scene function per picture (`icons_*.py`), rendered masters
  in `art\prod\` (icon, splash, event, portrait, flag). `python art\build_art.py status | render | sheets | pack`;
  guides `art\ART_GUIDE.md`, `art\ROUND2_ART.md`, `art\ROUND3_ART.md`, `art\ROUND4_ART.md`; contact sheets of chosen pictures:
  `python art\r2_sheet.py`. Round 6: `art\ROUND6_ART.md`, request tables `staging\<B>\art_<B>.tsv` (rows whose subject
  or brief starts with `= <id>` are aliases the pack makes from another picture), `build_art.py status --r6`,
  `build_art.py crop <ids>` (the square the wonder-story events cut from a wonder painting).
- `mapfix\v3\` - the Sol map script (revision 3, installed from round 6: the Horizons Earth wonders are placed after the
  climate fix, through HzAtlas; without HzAtlas it is revision 2 exactly), its change notes and offline proofs
  (`mapfix\v3\proofs\compare_v2_v3.txt`); `mapfix\v2\` = revision 2. `assemble.py` stages v3 unless given another.
- `tools\hz_validate.py <folders>` - the static validator used for every batch (`tools\build_refs.py` rebuilds its
  reference file; run it with `HZ_EXCLUDE=Horizons` so that the installed pack is not counted as existing content).
- `final\` - the exact tree that is installed (round 9 since 2026-11-16 15:01, the assembly of 11:00).
  Kept earlier finals: `backups\final_r8_1546` (round 8 as first installed), `backups\final_r8_2109` (after update
  1) and `backups\final_r8_0125` (round 8 after update 2, before round 9); `backups\r7_state` holds the round-7 files
  that round 8 replaced, `backups\r8_state` the round-8 files that round 9 replaced (each removal restores and deletes
  its archive).
- `tools\R9_TOOLS.md` - the round-9 tools, proofs (`tools\proofs_r9\`), install record and fingerprints
  (`tools\fingerprint_before_install_r9.json`, `fingerprint_after_install_r9.json`).
- `tools\R8_TOOLS.md` - the round-8 tools, proofs (`tools\proofs_r8\`: `prove_install_r8.py`, `prove_update_r8.py`,
  `RESULTS_*.md`), install records and fingerprints (`tools\fingerprint_*_r8.json`), and "For the next round".
- `catalog\` - builder of the Horizons Catalogue page (a web page listing every addition with its stats):
  `python catalog\build_data.py <mod root>`, `python catalog\build_images.py <mod root>\HorizonsDev\art\prod`,
  `python catalog\assemble_page.py` write `data.json`, `site\img\...` and `horizons-catalogue.html` next to the scripts
  (run `python catalog\splice_perf.py` first if `perf_view.js` changed). `node catalog\dryrun.js` is the smoke test of
  the page script, `python catalog\crosscheck.py <mod root>` compares every round-3, round-4 and round-5 item (buildings, troupes,
  events, world races and saga chapters - their goals against the quest lines - and guide pages) in the XML with the game's help
  text and the page; round 5 has its own tab "Epics" (`data['epics']`, read by the round-5 section of `build_data.py`);
  `changed_files_r3.txt` lists the pictures that differ from what was published last, and
  `python catalog\assemble_page.py --mark-published` resets that comparison after publishing. The builder stops on
  anything it does not know and on a missing or stale row of `help_dump.tsv` (rewrite it with a game run and `ctl:dump`).
  Round 8: `catalog\build_r8.py` and `catalog\crosscheck_r8.py`; pictures in sheets; the page is published with all
  eight rounds (`assemble_page.py --mark-published` after a publish).
  Balance update (2026-11-19): `catalog\merge_dump_balance.py <new dump>` takes the game's new help text only for the
  buildings the balance tools changed; `catalog\build_balance.py` (after build_data.py, before assemble_page.py) adds
  `data['balance']` for the Balance tab. Full rebuild: build_data.py `<mod root> --installed "16 November 2026"
  --r10-installed "17 November 2026"`, build_balance.py, assemble_page.py, `variant_r10.py "17 November 2026"`, `node
  dryrun.js`, publish `horizons-catalogue.installed.html` to https://claude.ai/artifact/VpwSQRfwRrvruXjEsBQML6.
  Bench runs before 2026-11-17 live in `%USERPROFILE%\HorizonsStore\bench_out_until_2026-11-17` (build_data.bench_out()).

## Testing in the real game (`bench\`)

    python bench\bench.py run <name> turns=10 autorun=1 quickstart=1 WorldSize=WORLDSIZE_LARGE

starts the game unattended in a small window with temporary settings (the player's `CivilizationIV.ini`, profile and
engine autosaves are backed up first and restored afterwards, and the save folder is compared before and after), lets
the AI play, and writes turn times, per-player times and the cost of every Python event handler to
`bench\out\<name>\bench.log`; the game's own logs are copied next to it. Useful extras:

- `ctl:loadfile=<save>` - play from a saved game (use a copy), `ctl:killhuman=1`, `ctl:livelog=1`
- `ctl:dump=<file>` - the game writes its own help text for every Horizons item (also a good crash test)
- `Map=C2C_Sol`, `maprandseed=N syncrandseed=M`, any other ini key
- `python bench\bench.py finish` - stop a run and put the player's settings back
- `ctl:scenario=<python file>` - a script that runs INSIDE the game once the game has started (Python 2.4; it is given
  `log(text)`, `cfg` and `fail(where)`; its `onStart()` runs once, `onTurn(iTurn)` every turn). `bench\scenarios\` has
  `megacity_probe.py` (cities of 50 to 500 citizens: turn times, food, happiness) and `orbitals_check.py` (the functional
  test of round 3: founds orbital cities with late techs and reports what the engine does with every new mechanic, in
  lines starting with `OC`; an error shows as `HOOKERROR` and a traceback) and `gold_trace.py` (the same run plus a line
  for every change of the player's gold and the game event at which it was noticed), and `orbitals_eras.py` (one turn:
  grants the technologies era by era and measures a newly founded orbital city at the end of each era - free
  buildings, food ceiling with and without the habitat buildings, happiness, yields; lines starting with `OE2`), and
  `curiosities_check.py` (the functional test of round 4; needs `ctl:scn_r4_lists=<...>\r4_lists.tsv`, written by
  `python bench\scenarios\make_r4_lists.py` from the staged batches: era by era it tests every building where it
  belongs, fires every trigger after setting up its conditions - required building, plot, a neighbouring civilization -
  and reports the choice the AI took and its effects, and lets every troupe perform at home and abroad; lines start
  with `R4`). Example: `python bench\bench.py run r3 turns=22 quickstart=1 Map=C2C_Sol
  WorldSize=WORLDSIZE_DUEL "ctl:scenario=<full path>\orbitals_check.py"`
- `epics_check.py` (round 5, see the round-5 entry above) and `r5_save_probe.py` (round 5 in a loaded save: every
  civilization's open round-5 quests, recent choices and round-5 buildings at load and at the end of player 0's first
  turn, then `R5S DONE`; run it with `ab.py ... "stop=^R5S DONE"`). It uses the hook's scenario callback
  `onPlayerEnd(iPlayer, iTurn)` (added 2026-11-12), called after each player's turn processing. A loaded save cannot be
  played on for several turns unattended: C2C asks "Should the modifiers be recalculated?" after any asset change and
  the hook's AI autoplay for player 0 is reset before player 0's next turn, so the game waits for input.
- `python tools\test_stage.py install OH OW ...` / `remove` / `status` - puts staged batches into the game with stand-in
  pictures for a test run before their artwork exists, and takes exactly those files out again (round 6: it also copies
  HzAtlas.py and applies the core patches, and `remove` reverts them and checks every touched Python file byte for byte
  against the copy it kept). Run `remove` before a real install.
- `python bench\ab.py <name> <save> [dll=original|onebyte|rebuilt|rebuilt2] [sample=SECONDS] [ctl:...]` - play a COPY of a
  saved game until the human player's turn has been processed (or until a line given with `stop=`); `ctl:fingerprint=2`
  writes digests of every city and player, `ctl:gaps=1` logs every stall of the main loop, `ctl:savetest=<file>`
  times a save. `python bench\series.py <prefix> <save> original rebuilt ...` runs a timing series.
- `powershell -File bench\sampler.ps1 -Seconds 30 -Out profile.txt` - sampling profiler for the running game
- pictures: scenarios can queue `look(x, y, zoom)`, `shot(name)`, `pedia(...)`, `splash(...)`, `city_screen(...)`
  (`bench\shotlib.py`); bench.py grabs the game window into `bench\out\<run>\shots\<name>.png` and rejects black /
  stale pictures. See `bench\SHOTS.md` - the game draws NO frames while the Windows session is locked.
- Round 8: results `bench\CRESCENDO_TESTS.md` (brief `content\r8\BENCH_BRIEF_R8.md`), its tools `bench\r8tools\`,
  engine baselines `bench\out\r8base`, game pictures `bench\out\r8p3_pictures`. `bench.py status` needs
  `PYTHONIOENCODING=utf-8` when the foreground window title has non-ASCII characters.

**Never start the game with `/ALTROOT`**: it moves the player's whole `My Games` folder into the alternate root.
**Never edit a file under `Assets\Python` while the game runs**: the game reloads Python and the session is broken.
**Every run opens the game in a small window** for one to five minutes, uses a processor core and the graphics card,
and timings taken while the PC does anything else are useless (the same turn took 18 s on a quiet PC and 32 s beside
another game); run comparisons back to back in mirrored order (`bench\series.py`).
**If a run is interrupted from outside** (the script is killed), the game settings file is still the temporary test
one: run `python bench\bench.py finish` at once. It waits for a game that Steam may still be starting, closes it and
only then puts the player's settings back; `python bench\bench.py steamstop` closes the Steam client if a run had to
start it.

## Engine work (`engine\`)

- `engine\c2c\` - the mod's own engine source for this exact build (git checkout of tag v44.BETA.8419, `Sources` and
  `Tools` only) with the performance fixes applied; `git -C engine\c2c diff` shows every changed line.
- `engine\apply_perf_patches.py` (round 1: four fixes) and `engine\apply_perf_patches2.py` (round 2: six more) - the
  fixes as scripts, each with the reasoning why it cannot change a result.
- Building: copy `engine\c2c` to a path without spaces or apostrophes, put its `Tools` folder on `PATH` (the batch
  files call each other by bare name), set `C2C_VERSION=v44.BETA.8419`, run `Tools\_MakeDLL.bat FinalRelease build`.
  It unpacks the Visual C++ 2003 toolkit the mod ships (`deps.exe`) and takes about 33 minutes, nearly all of it in
  the linker. The post-build "deploy" step is not run, so nothing is installed by a build.
- `engine\dll\<name>\` - built engine files (`rebuilt` = round 1, `rebuilt2` = rounds 1 and 2) with their symbol files
  and build logs; `rebuilt3` adds round 3 (automated workers, `engine\apply_perf_patches3.py`; it relies on what `Assets\Python\CvGameUtils.py canBuild` does today). `rebuilt4` adds round 4 (units on border patrol, `engine\apply_perf_patches4.py` - the one fix that changes behaviour slightly; `bench\patrol.py` is its test). **In use since 2026-11-11: `rebuilt4`.** All four passed `verify_dll.py`.
- `engine\apply_patches5.py` - round 5 (2026-11-12, not performance work): a city above about 300 citizens showed a
  negative "real population" (32-bit overflow in the Python interface and in the city-name hover), an event granting a
  percentage of the 6,000,000 capstone tech could wrap round and take research away, and the help line of the new
  per-citizen yields began with a stray comma. Built as variant `rebuilt5`, in use 2026-11-12 until round 6.
- `engine\apply_patches6.py` - round 6 (2026-11-12, user: "could you add an automate function to the touring
  groups?"): a new automation type `AUTOMATE_PERFORM` ("Automate Tour" button of the round-4 troupes; button entry
  `Modules\Horizons\Horizons_QP_CIV4AutomateInfos.xml` from batch QP), `CvUnit::canAutomate` and
  `CvUnitAI::AI_performAutomated` (rules in `staging\QP\notes_QP.md`), decisions logged to `Logs\HorizonsTour.log`.
  Human automation only - the AI never automates a unit, so AI play is unchanged. Built as variant `rebuilt6`
  (the build took 80-94 minutes on a PC busy with other work; the link alone needs about 50 CPU minutes). **In use
  since 2026-11-12.** Older variants do not know `AUTOMATE_PERFORM`: delete that AutomateInfos file before switching
  back (`dllswap.py` warns). Test: `bench\scenarios\troupe_auto_check.py` (lines `TA`), runs `ta5`, `tasave`.
- `engine\apply_patches7.py` / `apply_patches7g.py` - round 8 (notes `engine\NOTES_REBUILT7.md`): E1 (victories
  added after a save was made, e.g. the Dyson Swarm and the destinies, are switched on in it), F1 (a food overflow),
  G1 (religion / corporation font characters by code). Variants `rebuilt7` (E1 + F1) and `rebuilt7g` (+ G1). **In
  use since 2026-11-15: `rebuilt7g`.** `apply_patches7m.py` (a Mastery win reported as a score victory) is not built.
- Food eaten by a very large city (found by the round-3 review): `CvCity::getFoodConsumedByPopulation` multiplied two
  ints, 100 P x (360 + 20 P), which overflowed from 1,028 citizens. **Fixed** by item F1 of `engine\apply_patches7.py`
  (64-bit product, identical results below 1,028) in every engine since `rebuilt7` - confirmed in the source of
  `rebuilt14` by the round-12 engine paper (`content\r12\research\ENGINE_MAP_AIPERF.md` item 1).
- Later engines (rounds 10-12): `rebuilt8` ... `rebuilt14` (round 10's map-work and drawing engine plus save
  compaction, the NPC march, culture spread and trait fixes - `content\r10\engine\` and each round's guide) and
  **`rebuilt15`** (round 12: Earthworks builds - `PlotTypeChange`, `iRiverChannel`, canal chains - and turn-time items;
  `content\r12\engine\ENGINE_BUILD_R15.md`; = `rebuilt15-rc2`, `engine\dll\rebuilt15\README.txt`) and, in use
  since 2026-12-03, **`rebuilt15b`** (= `rebuilt15-rc5`: the AI chooses map works, one "works slot" per city, no AI
  canals - DECISIONS_R12 23-25, `engine\dll\rebuilt15b\README.txt`). Known limits of `rebuilt15b`: AI map works
  are rare (a city needs a spare worker); its turn time was compared only through rc4 (equal to `rebuilt15`).
- Later engines: `rebuilt16` (round 13: rivals R1-R4), `rebuilt17` / `rebuilt18` (round 14: recalculation fix, AI value
  of GlobalBuildingExtraCommerces), `rebuilt19` / `rebuilt19b` (round 16 patch 16.1: Sun Room grow), and **in use since
  2026-12-13: `rebuilt20`** = rebuilt19b + the city AI's building valuation fixes of the AI audit (property-control and
  investigator buildings choosable, education valued, maintenance modifiers valued, national wonders in the WONDEROK
  calls, global yield / production modifier / power / resource / local specialist values corrected; one file,
  CvCityAI.cpp; no save-format change). Script `engine\apply_patches20.py` (ITEMS; its REJECTED items P1 and W2 cost
  the AIs 40-50 % of their production on the bench), paper and bench `engine\NOTES_REBUILT20.md`, build
  `engine\dll\rebuilt20\RECIPE.txt`; the other candidates in `engine\dll\rebuilt20-rc*`. Way back: `python
  tools\integrate.py engine use rebuilt19b` (game closed; saves load both ways). The tools count rebuilt20 among the
  grow engines (`tools\hz_p161.py`, `hz_r12.py`, `strata_unit.py`).
- `engine\dllswap.py status | use original | use onebyte | use <name>` - chooses the engine file the game uses
  (and its symbol file); refuses while the game runs.
- `engine\verify_dll.py <name> <copy of a big save>` - checks that an engine file plays exactly the same game as the
  original: interface, one full turn of a late-game save city by city, save round trip, 110 turns of fixed-seed games.
- `engine\pecompare.py`, `engine\binpatch.py`, `engine\symaddr.ps1` - interface comparison; the one-byte patch of the
  original DLL that was used before the rebuild (it refuses to touch a rebuilt DLL).
- `catalog\perf_notes.md` - what was measured, what was changed, how it was checked.
