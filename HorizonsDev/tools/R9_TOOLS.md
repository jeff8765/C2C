# Round 9 "Firmament" - what changed in the pack's tools (2026-11-16, Stages 1 and 2)

Integration engineer `r9-tools`. Everything here was proven on SANDBOX copies of the round-8 game (rounds 1-8 with
round 8's two art updates); nothing under `<mod>\Assets` was written, the game was never started, the bench was never
run. Backups of every tool from before this round: `tools\*.py.bak_r9t`, `art\build_art.py.bak_r9t`. Before the first
edit `R8_TOOLS.md` was read with its "For the next round" list (it had not changed for five minutes at 01:54).

The commands are unchanged:

    python tools\assemble.py [--keep-going] [--no-pack-models] [--no-weave] [--no-rehome] [--standins]
    python tools\integrate.py install | check [--deep] | remove <batches> [--force] | uninstall

## 1. Batches (integrate.py, assemble.py, test_stage.py, build_art.py, fingerprint.py, rehome_model.py)

* `integrate.BATCHES` += `BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK` (`R9_BATCHES`); `R8_BATCHES` now ends before
  `BS`. `art\build_art.py` has the same list (`status --r9` says when the two differ).
* No technologies in round 9: `unit_round_for` asks for the round-8 tech unit for round-9 batches too (gather, the test
  stage); nothing of the tech unit changes in a round-9 install.
* **The round-8 state archive** (round 8's lesson: key on what the earlier round really had). A round-9 install onto
  the INSTALLED round-8 game first copies every round-8 file it will replace into `HZ\backups\r8_state` (sandbox:
  `<sandbox>\backups_r8_state`) with `state.json`: only files the round-8 game had (`fingerprint_after_update2_r8.json`),
  owned by the pack or the two fonts, never a round-9 file, never a tech file. `remove` of the last round-9 batch puts
  each back byte for byte and deletes the archive (also when an interrupted removal is run again - the command decides,
  not the files left). Round 7's archive `backups\r7_state` is not touched by a round-9 install. `uninstall` deletes
  `r8_state` too.
* **Order of the rounds**: `remove` REFUSES any round-8 (or round-7) batch while a round-9 batch is installed - even in
  the same command ("remove round 9 first"). Round-9 batches may name round-8 Types, and round 9's archive holds
  round-8 files.
* `check` prints a round-9 line (batches in final\, installed, the archive) and the number of stand-in pictures and
  models final\ carries.
* `SAVE_NOTE_R9` (remove / uninstall): saves made with round 9 hold round-9 building, resource and improvement Types -
  treat them as not loadable after a removal (NOT tested in the game).
* gather: a file a round-9 batch delivers (`staging\<B>\Assets\art`) may not have the path of a file of the round-8
  game or its archives (BAD); `art\build_art.py` applies the same rule to every round-9 picture (out_stem / collisions:
  499 round-9 pictures against 51,194 files - 0 renamed, 0 BAD).
* `tools\rehome_model.py`: `PACK_PY` += `hzfirmament.py` (BA's Python is the pack's own, not "the mod's").
* `tools\fingerprint.py take <out> --art` also hashes every file under `Assets\art` with a Horizons folder (round 8's
  second-update lesson: a replaced same-size texture showed only as "?").

## 2. The validator in tools (validate_r9.py and its kin)

Copied from `content\r9\tools_wip` (kept there as it was): `validate_r9.py`, `hz_r9.py`, `build_refs_r9.py`,
`slots_check_r9.py`, `names_r9.py`, `selftest_r9.py`, `gen_fixtures_r9.py`, `build_names_r9.py`, `prove_base_r9.py`,
`VALIDATOR_R9.md` (rewritten from the rule table), `VALIDATOR_R9_notes.md`, fixtures in `tools\fixtures_r9`. Paths:
`hz_r9.HZ` = the parent of `tools` there; the judging base `tools\hz_refs_r9_installed.json` was rebuilt at 01:59 (the
working copy was older than round 8's update 2).

New rules (83 now):
| rule | level | what |
|---|---|---|
| R9-P1 | ERROR | a `PropertySource` on `PROPERTY_FLAMMABILITY` (any per-turn form) - decision 22; the one-time `Properties` form passes |
| R9-GB1 | ERROR | `GlobalBuildingExtraCommerces` on a National / World Wonder above 5 commerce per copy (or negative), or on more than four wonders of one batch - decision 12; inside the limits no warning (it left R9-E13, which stays for ordinary buildings) |
| R9-GB2 | WARN | the partner building is not one of the wonder's own batch (decision 12 says "a partner building of its own batch") |
| R9-K2 | WARN | `iMilitaryProductionModifier` on a round-9 building - decision 21 |
| R9-Z2 | WARN (changed) | a feature-gated BZ building counts with the line of its place: ASTEROIDS, PLANETARY_RING, SMALL_MOON with "the belt and the giants" (BZ's own table counts its small-moon building there - the brief named ASTEROIDS only), OORT_CLOUD and SEDNOID with "the far dark"; a mixed gate is still counted apart |

Proof: `python tools\selftest_r9.py` - **106 cases caught as expected, 0 not; correct fixtures pass** (11 new cases:
P1 per-turn / one-time, GB1 seven per copy / five wonders / four wonders of 5 silent / no E13 inside the limits, GB2,
E13 on an ordinary building, K2, Z2 asteroid gate silent / Oort gate warns); table `tools\fixtures_r9\SELFTEST_R9.txt`.

All 13 batches together (`python tools\validate_r9.py staging\BS ... staging\BQ`, 02:56): **ERRORS: 0, WARNINGS: 72**
(R9-C2 15, R9-A2 14 - art not painted yet, R9-W6 14, R9-W4 12, R9-GB2 8, R9-L1 3, R9-K2 1, R9-G1 1, R9-BM2 1, plus 3 live
"requires ... unlocked well after"). No batch was edited. What the coordinator may want to look at:
* **R9-GB2, 8 wonders name a partner OUTSIDE their batch** (every copy of a LIVE building in the empire gains): BC
  Commons Broadcasting Trust -> `BUILDING_FB6_LIGHT_LAG_BROADCAST_RELAY`, High Court of the Habitats ->
  `BUILDING_HZ_FEDERAL_DELEGATION`; BX Mass Driver Tug -> `BUILDING_FB11_MASS_DRIVER_CATCHER`, Glaser's Powersat ->
  `BUILDING_HZ_POWERSAT_ASSEMBLY_YARD`; BY Heliogyro Fleet -> `BUILDING_HZ_LIGHTSAIL_FILM_WORKS`, Great Fresnel Lens ->
  `BUILDING_HZ_BEAMRIDER_TERMINAL`, Martian Polar Mirror -> `BUILDING_SPACE_COLONY_MARTIAN`, Mercury Quarry ->
  `BUILDING_HZ_MERCURIAN_MASS_DRIVER`. All within 5 per copy and four per batch (no R9-GB1).
* **R9-K2**: BI's Heavy Frame Works keeps `iMilitaryProductionModifier` 3 on purpose (walking infantry; REVIEW_BI).
* **R9-P1**: no staged building carries a per-turn flammability source any more.

## 3. Fonts: BR's 14 glyphs in font row 13

* `tools\core_units.py`: a bonus `FontButtonIndex` may be negative, **-100 ... -1** (rows 13, 14, 16 of the symbol
  grid: row = 17 + index // 25, column = index % 25), and only for a cell EMPTY in both original textures. Refused
  with a FONT PROBLEM: row 15 and row 16 columns 0-7 (the 33 extra symbols, `MAX_NUM_SYMBOLS`), anything below -100
  (row 12 and above: properties, religions, corporations), a used cell. `-364` stays "no icon". A bonus cell on the
  same square as a property / religion / corporation code cell is refused (row 13 = property ids 25-49). Negative
  cells go through `patch_cells` (font_patch.patch refuses them); the pixel-outside-the-cells check is unchanged.
* `integrate.py fonts --standins` (assemble passes it) gives a BR glyph without any picture a stand-in disc; without
  `--standins` it is a FONT PROBLEM. Picture order as round 7: painted `art\prod\glyph\hz_glyph_<name>.png`, else the
  reduced painted icon `hz_bonus_<name>`, else (stand-ins only) the disc.
* `remove BR` alone builds the fonts again for what stays (originals + every remaining cell); removing the last
  round-9 batch puts the archived round-8 textures back.
* Proof on COPIES (`python tools\proofs_r9\prove_fonts_r9.py`, 4 of 4 PASS): F1 the round-8 cells (17 resource + 29
  code cells of final\) rebuild the INSTALLED textures byte for byte; F2 round 8 + BR: 14 new cells = row 13 columns
  0-13, empty before, 5,600 / 3,584 pixels changed inside them and **0 outside** in GameFont.tga / GameFont_75.tga;
  F3 refusals (-40, -20, -101, -125, a used row-13 cell, the overlap with property code 8800) and a free row-14 cell
  taken; F4 picture `tools\proofs_r9\rows11-17_GameFont.png` / `_75.png` (stand-in discs in row 13).
* **Only the game can show**: whether the exe draws a negative-index glyph (character base + 125 + index) in every
  place a resource glyph appears (city screen, plot help, the resource bar, the pedia), at both font sizes - test
  BR-G2. If not: `USE_GLYPH_FALLBACK = True` in `staging\BR\_work\br_table.py`, run `gen_br.py`, assemble; the cells
  then simply stay empty (index 45 is a used, shared cell - nothing is painted).

## 4. The guide batch BK (tools\gen_bk.py)

`python tools\gen_bk.py` (assemble runs it when a round-9 batch is staged) reads the staged round-9 batches (and BA)
and writes `staging\BK`: 25 concept pages "Firmament 1-25" - the overview with an index, the charters with every step
and its population gate (more than 30 / 40 / 90 / 160 / 240 citizens, read from the XML), the lodes (where each
resource lies, what reveals it, its yield, its improvement and building, and how the resources reach a new map and a
running game: the one-time survey of BA, the first-copy guarantee, discovery on worked plots - decisions 11 and 20), the
four goods made in orbit (makers and users), one page per batch for every other building (era order, class,
technology, cost, first sentence of its Strategy) - all 374 buildings listed once; 4 hints (plus the batches'
`hints_<B>.json` when they exist); great-person names from `gp_names_<B>.tsv` (none staged). Re-runnable: unchanged
files are not rewritten. `validate_r8.py staging\BK`: 0 errors, 0 warnings.

## 5. The art build

* `art\build_art.py`: `R9_BATCHES`, the eight painter modules `R9_PAINTERS` (science BS BL; guard BM BI; port BE BH;
  agora BC BZ; charter BG BR; wonders_x BX; wonders_y BY; wonders_q BQ - `art\icons_r9_<name>.py`), `status --r9`
  (per batch and kind; how many of a batch's ids its painter module already has; BR's models and glyphs),
  `render --r9` / `--batch=...`. BI's four goods (`BONUS_HZ_*` staged by BI) are `bonus` items: icon packed, art define
  generated in `Horizons_CIV4ArtDefines_Bonus.xml` (Art/Empty.nif, shared glyph 104), as round 3's goods - without it
  the goods would have had NO art define (a resource without one crashes the game at start).
* Stand-ins (`pack --standins`, assemble `--standins`): every round-9 icon / splash not painted yet; 02:30: 403 icons +
  95 splashes listed in `final\STANDINS.txt`.
* **BR's 14 resource models** (not made yet): `gather --standins` writes final\'s copy of
  `Horizons_BR_CIV4ArtDefines_Bonus.xml` with donor models (`integrate.DONOR_MODELS`): the six "places" (Geostationary
  Arc, Lagrange Point, Graveyard Orbit, Low-Energy Corridor, Gravitational Focus, Heliopause) ->
  `Art/Terrain/Resources/Quantonium_Crystal/MarkerMana.nif` (a glowing marker); the eight bodies (Minimoon, Extinct
  Comet, Carbonaceous Asteroid, Earth Trojan, Trojan Swarm, Centaur Planetoid, Jupiter-Family Comet, Scattered-Disc
  Object) -> `Art/Terrain/Resources/HELIUM3/helium3.nif`. Both are live space resources with a static model and no KFM
  (BR's defines have an empty KFM). List: `final\MODEL_STANDINS.txt` (copy `tools\proofs_r9\MODEL_STANDINS_stage1.txt`).
  Without `--standins` the missing models are art-check problems. The test stage does the same. As soon as a model is
  delivered in `staging\BR\Assets\art\Terrain\Horizons\hz_bn_<name>\`, its define keeps its own path.
* Missing now (`python art\build_art.py status --r9`, 02:30): no round-9 master rendered yet; scenes written for BS, BM,
  BE, BC, BG fully, BL 11 of 34; none yet for BI, BH, BZ, BR, BX/BY partly; `icons_r9_wonders_q.py` not written; BR's 14
  glyphs and 14 models not made.

## 6. Proofs (sandbox copies of the round-8 game)

Sandbox `tools\proofs_r7\sbx.py make` from the live game (4,277 files), a working clone (`proofs_r7\devclone.py`; the
clone also needs `engine\c2c\Sources` - validate_r8's R8-G1 reads the loader source - and `art3d\out\hz_r8_wa_*`, the
re-skin manifests gather checks; staging\BA was taken out of the clone: Stage 2). Assembly in the clone,
`HZ_MOD_ROOT=<sandbox> python tools\assemble.py --keep-going --no-weave --no-pack-models --standins`: **exit 0, no
failed step** (round 9 validated together: 0 errors; BK 0 / 0; gather, pack, fonts 31 resource + 29 code cells, art
check 0 problems, install plan 4,558 files: 534 new, 5 replaced).

`python tools\proofs_r9\prove_install_r9.py <clone>\HorizonsDev <work> A D B U --sandbox S --snap S.json`: **13 of 13
PASS** (`tools\proofs_r9\RESULTS_stage1.md`):

| proof | result |
|---|---|
| S0 sandbox = round-8 state | 4,277 of 4,277 |
| A1 install round 9 | exit 0; 539 files; 5 round-8 files archived first |
| A2 check --deep | exit 0; 4,558 of 4,558 same; generation r8 |
| A3 install again | 0 files |
| A4 changed against round 8 | added 540 (534 + the archive), removed 0, changed 5: the three generated art-define files, both fonts |
| A5 remove every round-9 batch | **= round-8 state, 4,277 of 4,277**; 5 archived files back; save note |
| D1 / D2 remove KY while round 9 is installed | refused; nothing changed |
| D3 remove BR alone | fonts = the round-8 textures; only BR's files and entries go |
| D4 then the rest | = round-8 state |
| B1 install killed after 10 files | install again completes and verifies |
| B2 removal killed after 3 files | remove again = round-8 state |
| U1 install, uninstall | every original back; no pack file, backup or archive left; save note |

Test stage on a fresh sandbox (the clone's `test_stage.py install BS BL BM BI BE BH BC BG BZ BR BX BY BQ BK`, status,
remove): 64 files (25 stand-in pictures copied from existing ones; generated defines for 374 buildings, 4 goods, 95
splashes; BR's defines written with the donor models), 14 font cells painted ON TOP of the installed round-8 textures
(only row-13 pixels differ from the live fonts: 5,600 / 3,584, 0 outside); remove: fonts VERIFIED byte-identical,
**sandbox = round-8 state, 4,277 of 4,277**. (test_stage now always builds on the installed textures when the pack has
patched the fonts - from the originals the round-7 / round-8 cells would have vanished during the test.) Sandboxes,
clone and work folders deleted.

# Stage 2 (2026-11-16 03:00-03:50): BA, the real art, the final assembly, the proofs with the REAL final

## 7. Batch BA (the Lodes survey) in the tools - as `staging\BA\notes_BA.md` section 2 asks

* `BATCHES`: BA stands among the round-9 codes, i.e. after TX and DA (core-patch scripts run in BATCHES order).
* `PACK_FILES['Python/Contrib/HzFirmament.py'] = 'BA'`; `PATCH_PAYLOAD['BA'] = ('wrappers_BA.py',
  'patch_hztapestry_BA.md')` (gathered into `final\patches\BA`); the script stays STAGED
  (`staging\BA\_work\apply_core_patch_ba.py`, found by `patch_scripts()`; not in `TOOL_PATCHES`).
* gather: right after DA's block, BA's `patch_text` is applied to final\'s `HzTapestry.py` (so final\ carries the file as
  the install leaves it: TX's copy + DA + BA).
* `remove TX` (and any round-7 / round-8 batch) is REFUSED while BA or any round-9 batch is installed (decision 24).
* Validator: `hz_r9.SUPPORT_BATCHES` (BA python, BK guide) and rule **R9-F6** (ERROR): BA holds only its trigger, events,
  texts, its three registered Python files and its staged script; BK only concept pages, hints, texts and great-person
  merge entries. assemble validates ALL 15 round-9 batches together with `validate_r9.py`. Decision 25 is in R9-GB1 /
  GB2: a partner of another round-9 batch is an ERROR; a partner that is neither of the own batch nor in
  `orbital_buildings_now_r9.tsv` a WARN. `build_refs_r9.py` re-run (03:00). Selftest: **111 of 111 cases** (5 new: GB1
  partner of another round-9 batch, GB2 live orbital partner silent / non-orbital partner warns, F6 x3).
* Validation of the 15 batches (in the assembly): **ERRORS 0, WARNINGS 51** (R9-C2 15, W6 14, W4 12, L1 3, BM2 1, G1 1,
  K2 1, and **R9-GB2 1: BY's Martian Polar Mirror names `BUILDING_SPACE_COLONY_MARTIAN`, a colony core no orbital
  city builds** - decision 25 does not cover it; for the coordinator).

## 8. The art build

* `PAINT_MODE=icon|event|splash python art\build_art.py render --r9 --procs 4`: 403 icons (184 s), 1 event picture,
  95 splashes (1,163 s), 0 errors. Glyphs: the 28 files of `art\glyphs_r9.py` were in `art\prod\glyph` already.
* BR's 14 models (r9-gfx-lodes, `content\r9\MODELS_R9.md`): `python art3d\scenes\_r9_pack.py verify` ALL 14 OK, then
  `... copy staging\BR\Assets\art\Terrain\Horizons` ALL 14 OK (14 .nif + 25 .dds, 1.5 MB). No donor is used any more.
* `python art\build_art.py status --r9`: **nothing missing** - every icon, splash, the event picture and the 14 glyphs
  rendered, the 14 models staged; `collisions`: 0 renamed, 0 BAD (39 delivered model files checked against the round-8
  game too).
* `pack_subset` (test stages) now also returns the painted buttons of BI's goods; the test stage's generated goods
  defines use them.

## 9. The final assembly (the real `HZ\final`; nothing of the game written)

* First kept: `HZ\backups\final_r8_0125` = the installed round-8 final (`check --deep` with `HZ_FINAL_ROOT` = it:
  4,024 of 4,024 same).
* `python tools\assemble.py --no-weave --no-pack-models` (WITHOUT `--keep-going`, without `--standins`), 03:19-03:33:
  **"assembly complete", exit 0**. The guide batch BK regenerated (25 pages). gather: 39 round-9 delivered files, none
  with a round-8 path; the 3D kit verified 112 models / 155 textures, 0 problems; HzTapestry.py patched by DA then BA.
  pack: no MISSING, no stand-in (no `STANDINS.txt`, no `MODEL_STANDINS.txt`). fonts: 31 resource cells (TR 17 + BR 14,
  all painted glyphs) + 29 code cells. art check: 0 problems, 0 missing models. Install plan against the live game:
  **4,602 files - 4,018 same, 578 new, 6 replaced, 0 pruned**; core-patch checks LD AY TX DA BA ok; tech unit unchanged.

## 10. Proof with the REAL final on a sandbox of the round-8 game (03:36-03:40)

`python tools\proofs_r9\prove_install_r9.py <HZ> <work> A D B U --sandbox S --snap S.json` - the real tools, the real
final\: **16 of 16 PASS** (`tools\proofs_r9\RESULTS_stage2.md`, `A4_changed_against_r8_stage2.txt`):

| proof | result |
|---|---|
| S0 | sandbox = round-8 state, 4,277 of 4,277 |
| A1 install | exit 0; 584 files; 6 round-8 files archived first (3 art-define files, HzTapestry.py, 2 fonts) |
| A2 check --deep | exit 0; 4,602 of 4,602 same; 15 round-9 batches installed |
| A2b Python patches once each | CvRandomEventInterface.py: 1 firmament block, trailing blocks in the order crescendo, firmament, tapestry, atlas (= "original, DA, BA, TX, AY"); HzTapestry.py: 2 firmament + 3 crescendo insertions; HzFirmament.py present |
| A3 install again | 0 files; the three Python files byte-identical to after the first install |
| A4 against round 8 | added 585 (578 + the archive), changed 7 (the 6 replaced + CvRandomEventInterface.py patched) |
| A5 remove round 9 | **= round-8 state, 4,277 of 4,277**; the 6 archived files back; save note |
| D1 / D1b / D2 | `remove KY` and `remove TX` refused while round 9 is installed; nothing changed |
| D3 / D4 | `remove BR` alone: fonts = the round-8 textures, only BR goes; then the rest = round-8 state |
| B1 / B2 | install killed after 10 files -> install again completes; removal killed after 3 files -> remove again = round-8 state |
| U1 | uninstall: every original back, no pack file, backup or archive left |

## 11. What the real install changes in the game

* **578 new files** in the pack's own folders and one pack file: 15 module-XML batches' files (13 building files, BI's
  goods, BR's resources / improvements / builds / two art-define files / the workers' builds merge
  `zDepend_Horizons_BR_CIV4UnitInfos.xml`, BA's trigger and events, BK's pages and hints), 15 text files, 403 buttons,
  95 splashes, 1 event picture, 39 model files in `art\Terrain\Horizons\hz_bn_*\` (14 .nif, 25 .dds) and
  `Python\Contrib\HzFirmament.py`.
* **6 files replaced**: `Modules\Horizons\Horizons_CIV4ArtDefines_Building.xml`, `_Movie.xml`, `_Bonus.xml` (they gain the
  round-9 entries), `Python\Contrib\HzTapestry.py` (BA's two insertions after DA's), `res\Fonts\GameFont.tga` and
  `GameFont_75.tga` (14 painted glyphs in row 13; the originals stay as the existing `.pre-horizons.bak`). All six are
  archived first in `HZ\backups\r8_state`.
* **Patched in place**: `Python\EntryPoints\CvRandomEventInterface.py` (BA's 4 wrappers `hzFirmament*`, one fenced block
  after DA's; its `.pre-horizons.bak` exists already and stays the original). No core XML, tech file, map script, MLF
  or DLL change.

## 12. The test stage for the bench (proved 03:45 on a sandbox with exactly these commands, `HZ_MOD_ROOT` = sandbox)

From `<mod>\HorizonsDev`, game CLOSED, bench idle, round 9 NOT installed:

    python tools\fingerprint.py take tools\fp_before_teststage_r9.json --art
    python tools\test_stage.py install BS BL BM BI BE BH BC BG BZ BR BX BY BQ BA BK
    python tools\test_stage.py status
        ... the game tests ...
    python tools\test_stage.py remove
    python tools\fingerprint.py take tools\fp_after_teststage_r9.json --art
    python tools\fingerprint.py diff tools\fp_before_teststage_r9.json tools\fp_after_teststage_r9.json
        -> must end "added 0, removed 0, changed 0" ("t" lines - same bytes, other time - are harmless)

What the proof showed (`tools\proofs_r9\teststage_stage2\*.log`): install exit 0, 581 files - 499 PAINTED pictures, 0
stand-ins, generated defines for 374 buildings, 4 goods and 95 splashes with their painted pictures, the 39 model files,
BR's own defines with the real models; BA's script applied (1 firmament block in CvRandomEventInterface.py, 2 in
HzTapestry.py, HzFirmament.py copied); the 14 glyph cells painted on top of the installed fonts (only row-13 pixels
differ from the live textures, 0 outside). remove exit 0: fonts and the 6 changed Python / font files VERIFIED
byte-identical; fingerprint diff (with `--art`) **added 0, removed 0, changed 0, unchanged 4,277**; sandbox = round-8
state byte for byte. `integrate.py install` refuses while a test stage is in place.

## 13. The real install (on the coordinator's word)

    python tools\fingerprint.py take tools\fingerprint_before_install_r9.json --art
    python tools\integrate.py install
    python tools\integrate.py check --deep           -> exit 0; "round 9: final/ carries 15 ... installed 15"
    python tools\fingerprint.py take tools\fingerprint_after_install_r9.json --art
    python tools\fingerprint.py diff tools\fingerprint_before_install_r9.json tools\fingerprint_after_install_r9.json
        -> added 578 + HzFirmament.py is among them; changed 7 (the 6 replaced + CvRandomEventInterface.py)

final\ is assembled already (03:33; re-assemble only if a batch changed: `python tools\assemble.py --no-weave
--no-pack-models`). Then `python tools\build_refs_r9.py` (the validator's base follows the installed game).
**Removal of round 9** (= the round-8 state byte for byte, proved): `python tools\integrate.py remove BS BL BM BI BE BH
BC BG BZ BR BX BY BQ BA BK`. Kept installed round-8 final: `backups\final_r8_0125`.

## 14. Checklist for the install

1. No Civilization IV process; `bench.py status` dirty False; no `tools\test_stage_manifest.json` (a test stage removed
   first); C: well above 5 GB free (233 GB at 03:50).
2. final\ = the 03:33 assembly, or re-assembled without `--keep-going`, exit 0; `integrate.py check`: 578 new, 6 replaced,
   0 pruned, core patches LD AY TX DA BA ok; no `final\STANDINS.txt`, no `final\MODEL_STANDINS.txt`.
3. `python tools\validate_r9.py staging\BS ... staging\BK` ERRORS 0; `python tools\selftest_r9.py` 0 not caught.
4. Engine: unchanged (`rebuilt7g`).
5. After the install: `check --deep` exit 0; `backups\r8_state\state.json` lists the 6 archived files; fingerprint diff
   as in section 13.
6. In the game (the bench's job): BR-G2 the row-13 glyphs at both font sizes (fallback: `USE_GLYPH_FALLBACK` in
   `staging\BR\_work\br_table.py`, `gen_br.py`, assemble, install); the models at game zoom (`MODELS_R9.md`); BA's survey
   in the player's save (`notes_BA.md` section 5).
7. Saves made with round 9: treat them as not loadable after a removal (untested).


## 15. Re-assembly 2026-11-16 10:53-11:00 (after the bench's test stages)

Two staged changes: BA's fix (`isWorkingPlot` takes a plot object; `staging\BA` HzFirmament.py, notes_BA.md section 7)
and BR's models (three bodies moved clear of the condenser; `MODELS_R9_TWEAK_DONE.txt` 10:52, staged copies 10:51-10:52).
Before: no test stage, `bench.py status` dirty False / nothing running, no game process.
* `python art3d\scenes\_r9_pack.py verify`: ALL 14 OK. `python tools\validate_r9.py staging\BA staging\BR`: ERRORS 0,
  WARNINGS 0.
* `python tools\assemble.py --no-weave --no-pack-models` (no `--keep-going`): "assembly complete", exit 0; the 15 round-9
  batches ERRORS 0 / WARNINGS 51 (as before); 3D kit 112 models / 155 textures, 0 problems; art check 0 problems; plan
  against the live game unchanged in shape: 4,602 files, 578 new, 6 replaced, 0 pruned; core-patch checks ok.
  final\'s `HzFirmament.py` = the fixed staged file; the 14 BR models in final\ = the staged (tweaked) ones.
* Short proof with this final\ on a fresh sandbox of the round-8 game (`prove_install_r9.py ... A`): **7 of 7 PASS** -
  install 584 files (6 archived first), check --deep 4,602 same, BA's patches once each (order crescendo, firmament,
  tapestry, atlas), install again 0 files, remove = round-8 state 4,277 of 4,277 (`proofs_r9\RESULTS_reassembly_1101.md`).
  Sandbox deleted. **`HZ\final` = this 11:00 assembly; the install commands of section 13 apply unchanged.**

## 16. THE REAL INSTALL (2026-11-16 15:01:00-15:01:38, on the coordinator's GO)

* Preconditions (15:00): no Civ4BeyondSword.exe, `bench.py status` dirty False / nothing running, no test stage, C: 295 GB
  free; `integrate.py check` = 578 new, 6 replaced, 0 pruned, 0 round-9 batches installed; the game = round 8:
  `check --deep` with `HZ_FINAL_ROOT=backups\final_r8_0125` 4,024 of 4,024 same, and
  `tools\fingerprint_before_install_r9.json` (--art) against `fingerprint_after_update2_r8.json`: added 0, removed 0,
  changed 0. final\ = the 11:00 assembly (no file newer).
* `python tools\integrate.py install`: exit 0, 38 s - 6 round-8 files archived in `backups\r8_state`, 584 files installed
  (578 new, 2 mod files replaced with backup = the fonts, 4 pack files refreshed), 0 pruned; core patches LD AY TX DA BA,
  tables AP AQ, tech unit (unchanged); "verified: all 4602 files of final/Assets are installed byte for byte".
* `python tools\integrate.py check --deep`: exit 0 - 4,602 of 4,602 same, 0 stale; round 9 installed 15 batches; archive 6
  files; generation r8 (round-7 archive ok); fonts "= the assembled texture"; BA check ok (wrappers applied, HzTapestry
  insertions applied).
* Python: `CvRandomEventInterface.py` 1 firmament block, trailing order crescendo, firmament, tapestry, atlas;
  `HzTapestry.py` 2 firmament + 3 crescendo insertions; `HzFirmament.py` present. Fonts = final's, backups present.
* `tools\fingerprint_after_install_r9.json` (--art, 7,182 files) against the before: **added 578, removed 0, changed 7**
  (the three art-define files, HzTapestry.py, CvRandomEventInterface.py, both fonts).
* The game was not started. Removal (= the round-8 state, as proved): `python tools\integrate.py remove BS BL BM BI BE BH
  BC BG BZ BR BX BY BQ BA BK`.

## For the next round

* `integrate.py`: `R9_BATCHES` is the slice from `'BS'`; a round 10 needs its own slice, an `r9_state` archive keyed on a
  round-9 fingerprint (the pattern: `archive_r8_state` / `restore_r8_state`, `R8_FP_FILES`) and the "rounds go back in
  order" rule extended.
* `art\build_art.py`: `game_files_before(it)` decides the collision base per round; `STANDIN_BATCHES`.
* Validator: `tools\validate_r9.py` with `hz_r9.py` (registry of the 13 content batches + `SUPPORT_BATCHES` BA, BK);
  rebuild `tools\hz_refs_r9_installed.json` with `build_refs_r9.py` after every install.
