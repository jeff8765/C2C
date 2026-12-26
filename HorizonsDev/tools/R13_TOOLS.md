# Round 13 "Deep Time" - what the tools do for round 13, and the proofs (tools agent)

Started 2026-12-05. Every tool edited here has a `.bak_r13` copy taken before its first edit. Nothing was run against
the live game: proofs use sandbox roots (`HZ_MOD_ROOT`) and scratch finals (`HZ_FINAL_ROOT`).

## A. Registry (`content\r13\BATCHES_R13.tsv`, `tools\hz_r13.py`)

| code | act | kind | content |
|---|---|---|---|
| DT | I (ships with every act) | core | `HzDeepTime.py`, `HzDeepTimeData.py`; XML: `TERRAIN_HZ_SHELF` + its terrain art define, markers, question / pulse triggers, texts; core patches by `tools\apply_core_patch_dt.py` |
| DM | I | map | `HZ\mapfix\v4\C2C_Sol.py` ALONE (decision 19; not staged: its one source is mapfix) |
| FD | I | xml | Act I stories, Ice Age wonders (gate `BUILDING_HZ_MARK_ICE_AGE`) |
| DX | I | guide | guide pages |
| YA | II | xml | Act II stories, epoch builds (column 35 or later + an epoch marker) |
| NC | III | xml | reserved |

`hz_r13.py` holds: `CODES`, `ACT_OF`, `DROPPED`, `staged()` (DM is staged only when `mapfix\v4\C2C_Sol.py` exists
too), `pack_source()` (round 12's two layouts: `staging\<B>\<path below Assets>` or `staging\<B>\Assets\<path>`,
never both), `CORE_BATCH = 'DT'` + `with_core()` (any round-13 assembly takes DT), `NEEDS` (every batch needs DT; DM
too since decision 19), `lacking()`, `REMOVE_ORDER` (NC YA FD DX DM DT), `PACK_FILES` (all DT: HzDeepTime.py,
HzDeepTimeData.py, HzDeepTimeRules.py, under `Python/Contrib`; `SOURCE_OF` = HzDeepTimeRules.py is read from
`staging\DM` - decision 19), `TOOL_PATCHES = {'DT':
('apply_core_patch_dt.py',)}`, `PATCH_PAYLOAD = {'DT': ('wrappers_DT.py', 'patch_init_DT.md')}`, `OPTIONAL_PAYLOAD =
{'DT': ('patch_history_DT.md',)}`, `EXTRA_WATCH = {'DT': ('Config/init.xml',)}`, `CUTOFF_COLUMN = 34`,
`ICE_AGE_MARKER`, `EPOCH_MARKER_PREFIX`, `SHELF_TERRAIN`, `STORY_SHIFTS_TAKEN` (0 r7, 2 r11, 3 r12, 4 r8: free 1 5 6
7), and the map facts: `MAP_VERSION = 'v4'`, `BASE_MAP = 'v3'`, `map_source()`, `map_name(path)` (which
`mapfix\<dir>` a map script is, by sha1; "the original (pre-Horizons)" when it equals its `.pre-horizons.bak`).
`python tools\hz_r13.py` prints the registry and the live map version (today: every batch unstaged, map v4 not
written yet, live map = mapfix/v3).

Codes checked free against every earlier round (census `_work_census\codes.py`). `HZ_R13_DIR=<folder>` reads another
registry (proofs).

## B. integrate / assemble / test stage for round 13

Backups taken first: `integrate.py.bak_r13`, `assemble.py.bak_r13`, `test_stage.py.bak_r13`,
`apply_core_patch_kp.py.bak_r13`. `integrate.py check` on the live game after the edits: exit 0, 6648 files same,
`map script: same (live: mapfix/v3; final/: mapfix/v3)` (read only).

### `tools\integrate.py`
* `BATCHES += hz_r13.CODES` (R13_BATCHES, R13_ACT1/2/3, R13_DROPPED; R11's slice stops before round 12 as before);
  PACK_FILES / PATCH_PAYLOAD / TOOL_PATCHES take round 13's; `NEW_LAYOUT` = rounds 12 + 13 (pack files under
  `staging\<B>\Assets\...`, payload in `_work\blocks`, Python-only batches staged / in final / core scripts).
* `staged()` = `hz_r13.staged` (DM only with `mapfix\v4\C2C_Sol.py`). `no_r13()` (`--no-r13`, `HZ_NO_R13=1`),
  `r13_acts()` (`--r13-acts=I,II,III`, `HZ_R13_ACTS`, default all), `r13_wanted()` (DT is wanted whenever any wanted
  act has a staged batch), `r13_installed()`.
* gather: round 13 only on top of the WHOLE staged round 12 (no `--r12-acts` subset with round 13); `hz_r13.NEEDS`
  enforced (FD DX YA NC without DT = refused); DT's optional payload `patch_history_DT.md` copied when staged; a
  round-13 tools-side script that defines `gather_final(final_assets, payload_dir)` (DT's does) patches final's
  copy of the pack file it edits (JK's `HzHistory.py`), so `verify_installed` compares the right bytes.
* install: round 13 onto the whole installed round 12; an installed round-13 batch that final/ lacks = REFUSED
  (remove it first); final/ carries `mapfix\v4` exactly when it carries DM (else REFUSED); before `install_map()`
  replaces the map for DM, the live map script is kept once in `HZ\backups\r13_map\` (`C2C_Sol.py` + `r13_map.json`
  with sha1 / size / version; sandbox: `<root>\backups_r13_map`).
* remove: nothing of round 12 or earlier while round 13 is in; a staying round-13 batch whose NEEDS would go =
  REFUSED (so DT goes last; order NC YA FD DX DM DT); `remove DM` puts the kept map script back after the pack files
  went (`r13_map_back`: verified by sha1, record deleted; prints the version, = `mapfix/v3` today); no record and
  v4 live -> mapfix/v3 copied; a failed put-back = exit 1, run remove again. SAVE_NOTE_R13 for DT FD DX YA NC.
* uninstall: DT's script reverted BEFORE round 12's (DT's blocks sit after KP's and inside JK's HzHistory.py), then
  the `*.pre-horizons.bak` restore (map = the 10,131-byte original), the round-13 map record dropped.
* check: `map script: <state> (live: <version>; final/: <version>)[; kept before round 13: <version>]` (versions by
  sha1 against `HZ\mapfix\*\C2C_Sol.py`), plus `round 13 act I/II/III: final/ ...; installed ...` when any is in.

### `tools\assemble.py`
`--r13-acts=` / `--no-r13` (passed on to gather). With DM in the assembly the map is v4 by default; naming another
map with DM, or `v4` without DM, is refused. `validate_r13.py` runs over the staged wanted round-13 batches (skipped
when every staged file equals the installed one, as rounds 9-12). build_art is NOT taught round 13 (no round-13 art
is planned yet; FD / YA buildings get the test stage's stand-in art defines - say so if a batch stages pictures).

### `tools\test_stage.py`
* any round-13 batch: DT must be on the stage (`hz_r13.NEEDS`; DM alone is allowed), round 12 in the game, no
  dropped code; DM without `mapfix\v4\C2C_Sol.py` = REFUSED;
* pack files of `hz_r13.PACK_FILES` (missing = REFUSED), DT's `tools\apply_core_patch_dt.py` joins the stage's core
  patches (check before anything, apply after the files, revert first at remove; `Assets\Python` and `Assets\Config`
  watched, `hz_r13.EXTRA_WATCH`);
* DM: `PrivateMaps\C2C_Sol.py` kept (copy + sha1, manifest `map`) BEFORE anything is copied, replaced by
  `mapfix\v4` after the files; `remove` puts it back FIRST and verifies it (nothing else is removed while that fails);
  `status` names the live and the before version.

### `tools\apply_core_patch_dt.py` (new, tools-side, KP's rules, fence `horizons-deeptime`)
Payload for `r13-eng` (in `staging\DT\Python\` or `staging\DT\_work\blocks\`):
* `wrappers_DT.py` (required): ONE fenced `# horizons-deeptime begin ... # horizons-deeptime end` block of functions
  for CvRandomEventInterface.py; it goes after the rounds 8 / 9 / 11 / 12 blocks, before TX's and AY's.
* `patch_init_DT.md` (required): exactly one untyped ``` code block = `\t<!-- horizons-deeptime begin -->`,
  `\t<events module="HzDeepTime"/>`, `\t<!-- horizons-deeptime end -->` (LF); goes after WoodlandCycle + JK's + KP's.
* `patch_history_DT.md` (optional): the World tab - round 11's LG format (```file
  `Assets/Python/Contrib/HzHistory.py`, then pairs of ```anchor / ```insert-after or ```insert-before); each inserted
  text is EXACTLY one fenced `# horizons-deeptime` block, no blank lines outside the fences; anchors unique at a line
  start. HzHistory.py is JK's pack file: no backup; final/ carries it patched (`gather_final`).
KP's script got one line (`LATER_TAGS = ('deeptime',)`): its init.xml line no longer counts DT's block as part of the
run it goes behind, so KP stays "applied" with DT in (live KP check unchanged: both files applied).
Proof `tools\r13proof\prove_dt_blocks.py` (copies of the live REI, init.xml, HzHistory.py + a stand-in payload;
log `prove_dt_blocks.log`): **16 / 16 PASS** - apply / applied / idempotent; REI order `... grandeur worldwright
deeptime tapestry atlas`; KP "applied" with DT in; gather_final = the applied HzHistory.py; revert without a payload
byte-identical (3 files) and no backup left; KP and DT in both orders byte-exact; a broken fence = apply and revert
refuse that file, nothing changed.

(SETTLED by decision 19, see "Decision 19" below.) Open for B was: the INTERFACE file `content\r13\INTERFACE_DT_DM.md` does not exist yet (checked 2026-12-05); if
`HzDeepTime.py` imports `HzDeepTimeRules.py`, DT needs DM's pack file and Act II alone would lack it - then either
`NEEDS['DT'] = ('DM',)` (the v4 map is harmless in a running game) or the rules module moves to DT. Decide when the
interface is written; the validator flags it (R13-IMP).

## C. `tools\validate_r13.py`, `tools\names_r13.py`

`tools\r13_as_r11.py` (new shim, on top of `r12_as_r11.py` so the cost view knows rounds 11 + 12): registry
BATCHES_R13.tsv, cut-off 34 (R11-CUT: "column 35 or later"), an EMPTY technology plan (round 13 adds none), plan final.
Judging base = the game as installed: `tools\hz_refs_r11_installed.json` (rebuilt 2026-12-02 14:01, holds round 12)
and `content\r11\names_existing_r11.tsv` (2026-12-02 09:56, holds round 12).

`python tools\validate_r13.py HZ\staging\<B> ...` (`--rules` prints the table; last line `ERRORS: n WARNINGS: m`,
exit 1 on an error) = validate_r11 with those facts + the R13 rules:
| rule | level | what |
|---|---|---|
| R13-ICE | E | every buildable FD entry (building, unit, project, build, improvement, civic, promotion ...) names `BUILDING_HZ_MARK_ICE_AGE` in a Prereq tag; then its R11-CUT / R11-GLOBAL lines are not counted (the gate holds instead of the column) |
| R13-EPOCH | E | every buildable YA entry names a `BUILDING_HZ_MARK_EPOCH_*` marker in a Prereq tag (column 35+ is R11-CUT's) |
| R13-STORY | E | every round-13 trigger has `<PythonCanDo>` naming a function of DT's `wrappers_DT.py` (or the live REI); no `bPickPlot 1`, no TerrainsRequired / FeaturesRequired / ImprovementsRequired / BonusesRequired / RoutesRequired / PlotType. A FD trigger with a DT hook is not judged by R11-CUT |
| R13-TERR | E | `TERRAIN_HZ_SHELF` is the only new terrain and DT's; its ArtDefineTag is a TerrainArtInfo DT stages; each texture path exists loose or is used by a live terrain art define; LayerOrder reported, WARN when a live terrain has the same |
| R13-ASCII | E | every byte of a staged XML is ASCII; no `%` in an English text |
| R13-PY | E | staged Python = pack files of hz_r13.PACK_FILES (or DT payload next to `Python\`), staged once |
| R13-IMP | W | a round-13 module imports a pack file of another batch that is not in its NEEDS (DT importing DM's HzDeepTimeRules) |
| R13-SHIFT | E | `STORY_SHIFT = n` not one of the taken shifts 0 / 2 / 3 / 4 (free 1 5 6 7) |
| R13-NEEDS | W | a staged batch whose NEEDS batch is not staged |
| R13-NAME | W | a display name equal to a census candidate that has near live items |
| R13-MARK | I | DT's markers without a technology are not counted |
Base false positives taken out for round 13 (facts): R11-F4 "only fixed Types are shared" for DT's Types (terrain,
markers: shared by design, NEEDS); "file name does not match any known kind" / "unknown identifier ART_DEF_TERRAIN_*"
for a module `*_CIV4ArtDefines_Terrain.xml` - it IS loaded: `CvXMLLoadUtilitySet.cpp` 630 loads root
"CIV4ArtDefines_Terrain" through `LoadGlobalClassInfo`, whose module search is `modules\*_<root>.xml` / the MLF list
(1816-1875); R13-TERR judges it instead.
Test (`tools\r13proof\make_stubs.py <root> [--bad]` writes stand-in DT DM FD from live entries; logs
`r13proof\validate_r13_bad_stubs.log`, `validate_r13_ok_stubs.log`): with `--bad` every R13 rule fires as written
(R13-ICE on the ungated building, R13-STORY x3 on the bad trigger, R13-ASCII x2, R13-SHIFT, R13-IMP, R13-TERR
LayerOrder note) and the gated building's R11-CUT line is dropped (R13-ICE 1); the clean stubs give no R13 line, the
5 remaining errors are stand-in gaps (marker text keys, a copied MovieDefineTag).

`python tools\names_r13.py "<name>" | TYPE="name" | --batch <B> | --mine <B>` = names_r11's search with round 13's
facts + CENSUS lines from `content\r13\research\candidate_names_r13.tsv` (not a clash by itself: the author says why
the new item is no duplicate). Tried: "Mammoth Steppe Reserve" = CLASH (round 8's DG building), "Beringia" free +
CENSUS (Bering Strait Crossing), "Doggerland" free + CENSUS (2 texts).

## D. Act 0 repair: WA's latitude windows (decision 13) - STAGED 2026-12-05

**The scale the core uses.** The installed core rules are raxo2222's "Rescaled Latitude Limits": equator 0, pole 14
(`content\r7\ENGINE_FACTS_R7_BONUS.md` 186 and 328-336: "one unit = 6.4 real degrees"; core `CIV4SpawnInfos.xml`
iMaxLatitude values reach 13, core `CIV4BonusInfos.xml` 10). The Sol map is built on it: `PrivateMaps\C2C_Sol.py` 600
`RESCALED_POLE = 14`, `poleLatitude()` 602 detects the rescaled bonus XML, `edgeLatitude()` 622 puts Earth's pole at 14
(`MAP_ICEAGE.md` 62-70: Earth plots get engine latitude 0-14). The engine truncates (`CvPlot::getLatitude` =
abs(minutes / 60), CvPlot.cpp 6571-6579). Factor used: **14 / 90**, rounded half away from zero.

**Through WA's own generator** `staging\WA\_work\gen_wa.py` (backup `gen_wa.py.bak_r13`): new `SOL_POLE = 14`,
`LAT_RESCALED = ("IRISH_ELK", "WOOLLY_RHINOCEROS", "DIPROTODON")`, `rescale_lat()`; `build_spawns` writes those three
windows rescaled (the ANIMALS table keeps true degrees); the file's header comment says so. Longitudes unchanged.
Check before the change: the unchanged generator reproduced all 7 staged WA files byte for byte, and staged = installed.
After: the generator changes ONE file, and in it only the comment and these six numbers:
| rule | bLatitudeAbs | before | after |
|---|---|---|---|
| SPAWN_HZ_IRISH_ELK | 0 | 40 .. 65 | 6 .. 10 |
| SPAWN_HZ_WOOLLY_RHINOCEROS | 0 | 40 .. 75 | 6 .. 12 |
| SPAWN_HZ_DIPROTODON | 0 | -40 .. -10 | -6 .. -2 |
`python tools\validate_r8.py staging\WA`: ERRORS 0, WARNINGS 0.

**Installed files that change:** exactly one - `<mod>\Assets\Modules\Horizons\Horizons_WA_CIV4SpawnInfos.xml`
(sha1 67d38b1ca1ae... -> ca6448295bc8...). It goes in at the NEXT install of anything: gather takes every staged
round-8 batch in every assembly (integrate.py gather `take`), and assemble validates WA with validate_r8.py (clean,
above). It is a pack file of round 8: no `.pre-horizons.bak`, and removing a round-13 act does NOT undo it. No Type
added or removed (16 SpawnInfos as before). Undo: copy `tools\r13proof\wa_before_r13\Horizons_WA_CIV4SpawnInfos.xml`
back to `staging\WA\Modules\Horizons\` (and `gen_wa.py.bak_r13` over `gen_wa.py`), then assemble and install.

**Other pack latitudes (checked: every `<iMinLatitude>` / `<iMaxLatitude>` under `<mod>\Assets`):**
* The other **13 WA spawn rules are true degrees too** (gen_wa.py was written so: notes_WA.md 131-134, decision 7.2
  of round 8). On the pole-14 scale they are too wide or shifted. Rescaled values, if the coordinator wants them
  (add the keys to `LAT_RESCALED` and regenerate; nothing else changes):
  LEOPARD -35..45 -> -5..7; PUMA -55..60 -> -9..9; COYOTE 8..70 -> 1..11 (today: only north of engine 8);
  WILD_YAK 27..45 -> 4..7 (today: NEVER - Sol engine latitudes reach 24 at most, MAP_ICEAGE.md 69); ANDEAN_CONDOR
  -55..12 -> -9..2; GREEN_ANACONDA -25..12 -> -4..2; RESPLENDENT_QUETZAL 5..22 -> 1..3; DODO -30..-5 -> -5..-1;
  WHITE_STORK -35..60 -> -5..9; PANGOLIN -30..30 -> -5..5; sea (bLatitudeAbs 1): ELEPHANT_SEAL 25..70 -> 4..11 (today: NEVER, same reason),
  SPERM_WHALE 0..70 -> 0..11, COMMON_OCTOPUS 0..50 -> 0..8.
* Pack bonuses: `Horizons_TR_CIV4BonusInfos.xml` (ginseng 5-, oysters -9, red coral 3-7, sturgeon 6-11) and
  `Horizons_WM_CIV4BonusInfos.xml` (cedar 4-, alfalfa 3-, cowrie -3, herring 7-11, trepang -3, eider 8-) are already
  on the rescaled scale. No other pack file carries a latitude. (The core module Megafauna's buildings, 6-7, are
  rescaled as well.)

## E. Sandbox proof: install -> check -> remove (Acts I and II) and the test stage (REAL content, 2026-12-05 11:20)

`python tools\r13proof\prove_act1_r13.py <work dir>` (log `tools\r13proof\prove_act1_r13.out.txt`; the game is never
touched: HZ_MOD_ROOT = a `proofs_r12\sbx12.py make` copy of the game as it is, HZ_FINAL_ROOT = copies of HZ\final).
Content: everything staged at 11:00 - DT (STEP 2: 6 module files, texts, HzDeepTime.py, HzDeepTimeData.py, payload
wrappers_DT.py + patch_init_DT.md + patch_history_DT.md), HzDeepTimeRules.py (staging\DM, DT's since decision 19), FD,
YA, and mapfix/v4 frozen at sha1 6b57d4ecfc7a (r13-map may edit v4 while a proof runs: `HZ_R13_MAPFIX=<dir>` in
hz_r13.py, proofs only). **ALL PASS (36 checks):**
* HZ\final = the game; `gather --r13-acts=I` takes DT DM FD; DT's `gather_final` puts the World-tab insertions into
  final's HzHistory.py; `check`: 14 new files, map "CHANGE (live: mapfix/v3; final/: mapfix/v4)".
* Act I `install`: map v4 live, the kept record names v3, deeptime blocks in REI / init.xml / HzHistory.py;
  `check --deep` clean; a second install = 0 files.
* `remove DM` alone: map back to v3 byte for byte, record gone, DT and its blocks stay. `remove DT` while FD stays:
  REFUSED. `remove DT FD`: no block left. Fingerprint = start except the earlier rounds' files this final changes
  (below). Install again + `remove DT DM FD` at once: the same.
* Act II alone (`gather --r13-acts=II` = DT + YA, no DM): map stays v3, HzDeepTimeRules.py is installed with DT
  (decision 19), `r13_installed()` = DT YA (DM not counted); `remove YA DT` -> no rules module, no block, start.
* Test stage on the clean copy: `test_stage.py install DT DM` (map v4, DT's three core patches, the 3 pack files incl.
  the rules module from staging\DM) -> `status` names the map -> `remove` -> fingerprint **0 / 0 / 0**; killed after
  the map step (HZ_TEST_KILL_AT=map) -> `remove` -> **0 / 0 / 0**. (Config\init.xml is not hashed by fingerprint.py:
  compared byte for byte with the game.)
* Earlier rounds' files the next install changes: the Act 0 WA file (part D). A BARE gather also gives 5 files that
  differ from the game (PH buildings, WN builds + improvements, KX + KZ texts): their installed bytes come from
  assemble's re-home step (`<!-- hz-rehome r12: ... -->` lines), which a bare gather does not run - assemble.py makes
  them as installed. Not a round-13 change.
* Found and fixed on the way: `integrate.py remove` of a round-13 batch was refused by round 12's guard ("remove round
  12 first"); round-13 batches are now exempt from it.
Validator on the real batches: see the C addendum below (ERRORS 0). New for DT's real files: R13-OVR (DT's restated
core EVENTTRIGGER_GLOBALWARMING must equal the live entry plus its PythonCanDo hook - it does), Civ4 format codes
(%s1 %d2 ...) are not "%", a DT-hook trigger is exempt from R11-CUT, an import inside `try:` is a note.

## Ready for the test stage

The bench can stage DT + DM in the real game (proven in the sandbox above; no test stage is in the game now:
`tools\test_stage_manifest.json` does not exist). With the game CLOSED, from HZ:

    python tools\test_stage.py install DT DM
    python tools\test_stage.py status
    (bench run: a NEW game on C2C_Sol, World age = Ice Age)
    python tools\test_stage.py remove

`install` keeps `PrivateMaps\C2C_Sol.py` (mapfix/v3) and puts the mapfix/v4 that exists AT THAT MOMENT live (its sha1
is in the manifest; `status` names it); it copies HzDeepTimeRules.py with DT. `remove` puts v3 back first, byte for
byte, then the rest. FD / YA may be named too (`install DT DM FD YA`; validated, ERRORS 0, but not yet staged in a
proof - plain module XML + texts, the oldest path). Real install later: `python tools\assemble.py --r13-acts=I` (map
v4 is chosen when DM is staged; `--r13-acts=I,II` for both acts), then `python tools\integrate.py install`;
`python tools\integrate.py remove DM` puts v3 back.

## Decision 19 folded in (2026-12-05, 10:55): the rules module goes with DT, DM is the map script alone

Choice: DT's file list reads the file from its author's folder - no copy. `hz_r13.py`: `PACK_FILES` names
`Python/Contrib/HzDeepTimeRules.py` as DT's; new `SOURCE_OF = {that file: 'DM'}`, and `pack_source()` reads such a file
from `staging\DM\Python\Contrib\` (so gather, the test stage, `integrate.py check` and the remove lists all treat it
as DT's: installed and removed with DT, in every act, also with Act II alone); `NEEDS['DM'] = ('DT',)`;
`staged('DM')` = `mapfix\v4\C2C_Sol.py` exists. `integrate.py`: gather skips the file in DM's own Python walk
(gathered with DT); `in_final('DM')` = final's map script is mapfix/v4; `installed_batches()` counts DM while the
kept-map record exists or the live map script is mapfix/v4 (DM owns no file any more). `validate_r13.py` R13-PY
accepts the file in `staging\DM`; DT's import of it is now inside its own batch.

## C, addendum (10:50): YA gates - SEEN markers and OR lists (fault reported by the YA author)

R13-EPOCH accepted only `BUILDING_HZ_MARK_EPOCH_<id>` in a Prereq tag. Now (decisions 11 + 15) a YA buildable is
gated by `BUILDING_HZ_MARK_EPOCH_<id>` OR `BUILDING_HZ_MARK_SEEN_<id>`, named in an AND-type Prereq list
(PrereqInCityBuildings ...) or in a Prereq OR list (PrereqOrBuildings ...) whose EVERY value is such a marker (an OR
with any other building would open the gate without the marker - still an error). R13-ICE uses the same OR-list rule
for FD. The stand-in test has two new YA entries: SEEN marker in PrereqInCityBuildings = clean; PrereqOrBuildings of
EPOCH_L4 + BUILDING_PALACE = R13-EPOCH error (log `r13proof\validate_r13_bad_stubs.log`).
Base refreshed: `tools\hz_refs_r11_installed.json` was older than the installed module (14:01 vs 22:45 on 12-02, the
last round-12 install); rebuilt with `build_refs_r11.py` at 10:50 (old copy `.bak_r13`; no test stage in the game).
Result on the real batches: `validate_r13.py staging\FD staging\YA` = ERRORS 0, WARNINGS 0;
`validate_r13.py staging\DT staging\FD staging\YA` = ERRORS 0, WARNINGS 31 (unreferenced text keys HzDeepTime.py
reads, short marker pedias) - log `r13proof\validate_r13_DT_FD_YA.log`. YA's Northern Vineyard
(PrereqOrBuildings EPOCH_L4 / EPOCH_L6) passes.

## F. Follow-ups of 2026-12-05 (afternoon): Act 0 complete, round-13 art, the full-set proof

### F1. Act 0: every WA spawn rule on the core latitude scale; the shelf in two spawn rules (decision 17)

* `staging\WA\_work\gen_wa.py` (backup `.bak_r13`): `LAT_RESCALED` now holds all 16 rules (the 3 of decision 13 + the
  other 13, Wild Yak and Elephant Seal included); factor 14/90 (pole at 14, `C2C_Sol.py` RESCALED_POLE line 600), half
  away from zero. Re-generated: only `Horizons_WA_CIV4SpawnInfos.xml` changed (sha1 4bc59f2cc36b; the installed file is
  67d38b1ca1ae, so the NEXT install replaces it - it is one of the "earlier rounds' files" every proof allows).
  Windows: Leopard -5..7, Puma -9..9, Coyote 1..11, Wild Yak 4..7, Irish Elk 6..10, Woolly Rhinoceros 6..12,
  Diprotodon -6..-2, Elephant Seal 4..11, Sperm Whale 0..11, Common Octopus 0..8, Andean Condor -9..2, Green Anaconda
  -4..2, Resplendent Quetzal 1..3, Dodo -5..-1, White Stork -5..9, Pangolin -5..5. `validate_r8.py staging\WA`: 0 / 0.
  The file before: `tools\r13proof\wa_before_r13\`.
* CHOICE for the shelf: WA does NOT name `TERRAIN_HZ_SHELF` (WA must load without DT). DT owns
  `staging\DT\Modules\Horizons\zDepend_Horizons_DT_CIV4SpawnInfos.xml`: WA's SPAWN_HZ_WOOLLY_RHINOCEROS and
  SPAWN_HZ_IRISH_ELK restated WHOLE + `<TerrainType>TERRAIN_HZ_SHELF</TerrainType>`. Why whole: a later entry of the
  same Type replaces the earlier one (CvXMLLoadUtilitySet.cpp 1650-1656), and CvSpawnInfo::copyNonDefaults copies only
  the spawn condition (CvInfos.cpp 7498-7512); `zDepend_` sorts after `Horizons_` (FindFirstFile order,
  CvXMLLoadUtilitySetMod.cpp 243ff). Installed / removed with DT; without DT, WA's own rules stand.
* Generator `tools\r13_shelf_spawns.py write|check` (re-run after any `gen_wa.py` run). Drift guard: validator rule
  R13-SPAWN (validate_r13 on staging\DT compares the file with what the generator would write; error when it differs).

### F2. Round-13 art

* `art\build_art.py` (backup `.bak_r13`), as round 12: `R13_BATCHES` from `content\r13\BATCHES_R13.tsv`,
  `r13_wanted()` (`--no-r13` / `HZ_NO_R13=1`), `r13_carried()` (module / text file or a `hz_r13.PACK_FILES` file in
  the assembled folder), the manifest loop, `status --r13`, `render ... --r13`, `promote --r13 [--batch=..] [--check]`
  (masters `art\out\r13_*\<mode>\`), STANDIN_BATCHES, the pack filter. NEW `own_building_defines(batch)`: a building
  whose `ART_DEF_<Type>` the batch defines in its OWN staged `*_CIV4ArtDefines_Building.xml` (DT's 13 climate markers)
  gets its button packed but NO second define in the shared `Horizons_CIV4ArtDefines_Building.xml`.
* NEW request table `staging\DT\art_DT.tsv`: hz_terrain_shelf (icon), hz_mark_ice_age (icon), hz_dt_question (event).
* DT wired: `staging\DT\_work\gen_dt.py` (backup `.bak_r13`, authorised): MARKER_BUTTON = DROWNED_BUTTON =
  `Art/Interface/Buttons/Horizons/hz_mark_ice_age.dds` (all 13 markers), the question gets
  `<EventArt>Art/Event_Images/Horizons/hz_dt_question.dds</EventArt>` (schema order: after TriggerTexts). Re-run;
  `test_dt.py`: 0 of 229 checks failed under Python 3.11.7 AND under the game's python 2.4.1 (`run_py24.ps1`). The
  hand-written terrain art define now has `<Button>Art/Interface/Buttons/Horizons/hz_terrain_shelf.dds</Button>`
  (staged files before: `tools\r13proof\dt_before_art\`). Validator R13-TERR learned that a button of
  `art_DT.tsv` is packed (warning while its master is not promoted).
* FD and YA art defines: nothing to make by hand - pack writes ART_DEF_BUILDING_HZ_<X> (button) and ART_DEF_MOVIE_HZ_<X>
  (splash) from the request rows, as for KB; events name `Art/Event_Images/Horizons/<id>.dds`, as KE. Checker
  `tools\r13proof\art_wiring_r13.py [DT FD YA]` (read only): every icon row's building has ArtDefineTag
  ART_DEF_<Type>, every splash row's MovieDefineTag ART_DEF_MOVIE_<X>, every event row an EventArt naming it, and every
  Horizons picture path in the XML comes from a request row. RESULT: 0 problems (DT 3 ids, FD 34 ids / 10 buildings,
  YA 42 ids / 12 buildings).
* PROMOTED: DT + FD (47 pictures), and YA (52 pictures; `art\out\r13_ya\WEAK.md` was there - it lists 8 weaker
  pictures, all usable). `promote --r13 --check`: 99 requested, 99 in art\prod, 0 not painted.
  Re-promote after a repaint: `python art\build_art.py promote --r13 --batch=YA` (or `--batch=DT,FD`).
* Validation of everything staged: `validate_r13.py staging\DT staging\DM staging\FD staging\YA`: ERRORS 0, WARNINGS 34.

### F3. Sandbox proof of the full set DT DM FD YA (Acts I + II) - ALL PASS, 39 checks (2026-12-05 afternoon)

`python tools\r13proof\prove_r13.py <work dir>` (log `tools\r13proof\prove_r13.out.txt`; supersedes
`prove_act1_r13.py`, which stays). Sandbox = `proofs_r12\sbx12.py make` (the game copied, any bench test stage undone in
the copy); ONE frozen copy of the map scripts (HZ_R13_MAPFIX; v4 sha1 6b57d4ecfc7a). Finals: HZ\final + `gather
--r13-acts=I,II` + v4 + `build_art.py pack --no-manifest --standins --skyline=VK,VL` (the skyline batches as
assemble.py 711-713 - without them the shared building art define loses round 12's wonder models), and the same for Act
II alone. All 99 pictures were promoted, so pack used painted masters (no stand-ins needed).
* A: install DT DM FD YA; map v4, rules module, DT's three core blocks, FD + YA files; `r13_installed` = DM DT FD YA;
  DT's painted buttons in the game; the shared building art define does NOT define DT's 13 markers again; check --deep
  exit 0; install again = 0 files; remove YA ALONE (Act I whole, map v4); remove DM alone (map v3 byte for byte, rules
  + DT stay); remove DT while FD stays = REFUSED; remove FD DT -> fingerprint = start except the earlier rounds' files
  this final changes (WA's spawn file of Act 0; PH, WN x2, KX, KZ from a bare gather's re-home step); the shared
  building + movie art defines byte for byte the start's.
* B: install all, remove DT DM FD YA at once -> the same. B2: Act II alone (DT YA, map stays v3, rules module in,
  `r13_installed` = DT YA), remove -> the same.
* C: `test_stage.py install DT DM FD YA` -> "120 files (99 pictures: 99 painted, 0 stand-ins ...; 22 buildings, 20
  splashes - 42 of them with their painted picture)"; status; remove -> fingerprint 0 / 0 / 0. D: the same killed
  after the map step -> remove -> 0 / 0 / 0.
Tool fixes this proof needed (backups `.bak_r13`):
* `tools\proofs_r12\sbx12.py` unstage(): the game NOW HOLDS A BENCH TEST STAGE of DT DM (tools\test_stage_manifest.json,
  11:13 - not mine); round 13's `map` record was not undone in the copy (the sandbox kept map v4). It now puts the kept
  map script back in the COPY (sha1-checked) or deletes it when the stage created it.
* `tools\test_stage.py`: round-13 batches now get their PAINTED pictures on the stage (build_art.pack_subset), as rounds
  8-12; before, every round-13 picture was a stand-in. NOTE: the live DT DM stage of 11:13 was made before this and
  before DT's art wiring - re-stage it to see the painted buttons / question picture.
* The proof compares the unhashed Assets/Config files with the SANDBOX's start (not the game, which holds a stage).

## G. Batch DX - the guide pages of round 13 (2026-12-05, evening)

* Generator `tools\gen_dx.py` (model: round 12's `gen_kx.py`; no argument). Writes `staging\DX\Modules\Horizons\
  Horizons_DX_CIV4NewConceptInfos.xml` (CONCEPT_HZ_DEEPTIME_ICE_AGE "Deep Time - the Ice Age and the thaw", 6,904
  characters; CONCEPT_HZ_DEEPTIME_SEASONS "Deep Time - the long seasons", about 7,600), `Horizons_DX_CIV4Hints.xml` (8
  hints, TXT_KEY_HZ_DEEPTIME_HINT_1..8), `XML\GameText\Modules\Horizons\Horizons_DX_CIV4GameText.xml`, `notes_DX.md`,
  an empty `art_DX.tsv`. No climate number is typed into it: the calendar, columns, dials, real dates, FORECAST / SPAN
  / WINTER / SHORT and their caps, DROWNED_LAND_MIN, ASK_AFTER, the overlay colours and KIND_WORDS, story counts are
  read from `staging\DT\Python\Contrib\HzDeepTimeData.py`; the shelf's yields / movement / bFound from DT's terrain
  XML; the three answers' help texts and names from DT's texts; the wonders, their technologies and gates from FD /
  YA's BuildingInfos (it stops if an FD item lacks the Ice Age marker or YA does not have exactly two only-while
  buildings); the option "World age", its values and MIN_START_AREA from `mapfix\v4\C2C_Sol.py`; live names from
  `content\r11\names_existing_r11.tsv`. It stops on a percent sign or a non-ASCII character.
* Content follows DECISIONS_R13 (21-26 over the earlier ones): page 1 = the map option (Sol only, default Ice Age, older
  games = Holocene), Shelf Plain and its name (2 / 1 / 0, flat, no resource, no city, farms / cottages only on fresh
  water - decision 17), decision 21's three guarantees (start = as if the sea had risen, land area at least 40 plots;
  no city on the shelf; the doorstep, razed city releases it, Plains for good at the end), T0-T5 with column, cold,
  shelf still dry, green and the real model, the pace (SPAN minimum), forecast / World page / Alt+Ctrl+F key, the 10
  Ice Age wonders (Cantre'r Gwaelod also needs DROWNED_LAND_MIN lost shelf plots). Page 2 = the question (asked from
  ASK_AFTER turns on; Living until answered; no human = Living; the three DT help texts verbatim), global warming off
  under Living / Gentle, on under Still, "The late game's own warming is not part of this version"; L1-L8, the
  winters and L7's deep phase with column, dials in words and real dates (winters partial, decision 26; mid-game
  baseline, decision 20); land changes only under Living; worked land holds; the 10 epoch wonders "from their epoch
  on" (SEEN markers, decision 22) and that Still never offers those of epochs ahead; the two only-while buildings.
* Engine fact used: a terrain's button is its ART DEFINE's (CvTerrainInfo::getButton, engine/c2c/Sources/CvInfos.cpp
  14419-14423) - the `<Button>` of DT's TerrainInfo (DuneGraben) is not shown; section F2's art-define wiring is the
  one that counts. (DT's terrain comment "no spawn rule lists it" is stale since F1: two WA rules list it via DT's
  zDepend file - DT owner's file, not edited.)
* Registered: `content\r13\BATCHES_R13.tsv` DX row (act I, kind guide; note: companion of Acts I AND II);
  `tools\hz_r13.py` docstring; `tools\integrate.py` r13_wanted(): DX (hz_r13.GUIDE_BATCH) is wanted when Act I or II
  is (so an Act II alone assembly carries it: DT DX YA); NEEDS DX -> DT and REMOVE_ORDER were already there;
  `tools\assemble.py` (backup `.bak_r13`): runs `gen_dx.py` before validating round 13 when the guide is wanted, as
  round 12 ran gen_kx.
* Checked: `validate_r13.py staging\DT staging\DM staging\FD staging\DX staging\YA`: ERRORS 0, WARNINGS 34 (the same 34
  as without DX); every text key of DX's XML defined, no unused key; all 24 [LINK] targets resolve (staged or live);
  ASCII, no percent sign, well-formed.
* Sandbox proof `tools\r13proof\prove_r13.py` now takes DX in every step (see the result line below).
* RESULT (2026-12-05 evening): ALL PASS, 40 checks, with DX in every step - install DT DM FD DX YA, the guide text in the
  game, remove YA alone (DX stays with Act I), remove FD DX DT, remove all at once, Act II alone = DT DX YA, test stage
  DT DM FD DX YA (123 files, 99 painted pictures) -> 0 / 0 / 0, killed stage -> 0 / 0 / 0. Log r13proof\prove_r13.out.txt.

## H. The engine rebuilt16 in the tools; the catalogue during a bench stage (2026-12-05, late)

From the bench's Stage R (`content\r13\BENCH_R13.md`). Copies before the first round-13 edit: `*.bak_r13` beside each
file (`integrate.py.bak_r13b` = integrate.py just before this step; `.bak_r13` was taken earlier in round 13).

* `engine\dllswap.py`: the AUTOMATE_PERFORM warning reads the DLL's own bytes (`knows_automate(data)`: the name is a
  literal in every DLL that registers it - rebuilt6 and later carry it once, the mod's own DLL and rebuilt5 never), in
  place of the name list + `rebuilt15*` waiver. rebuilt16-rc1 no longer warns; a DLL without the name still does.
* `tools\hz_r12.py`: `ENGINE_PREFIX = ('rebuilt15', 'rebuilt16')` (every use is `str.startswith` or a "%s").
* `tools\strata_unit.py`: `DLL_PREFIX` ends with 'rebuilt16'; `R13_DLL_SRC = content\r13\engine\dll` is a variant source
  (`DLL_SOURCES`), so `engine use` / `install --dll` copy a round-13 variant into `engine\dll\<name>` themselves.
* `tools\integrate.py`: `engine_names()` for the messages ("rebuilt15 / rebuilt16"); `engine use <v>` with Act I
  installed now also writes <v> into `backups\r12_engine.json` (before: only round 10's record followed, so a later
  install without --dll went back to the Act I record's rebuilt15b). The record's "before" (rebuilt14) never changes.
  `test_stage.py` needs no change (it uses the same prefix).
* Proof `tools\r13proof\prove_engine_r13.py <work> [<variant>]` on a sandbox copy of the game (sbx12; the bench's
  stage undone in the copy), log `r13proof\prove_engine_r13.out.txt`: check / install / remove / engine use with
  rebuilt15b and with rebuilt16-rc1, refusals kept, the warning still given for a rebuilt16-named DLL without the name,
  Act I removed and re-installed with rc1, then the start's fingerprint again. RESULT: ALL PASS, 23 checks (work dir
  C:\Users\jeffr\HorizonsStore\r13_engine_proof).
* Full proof re-run on the fixed files (DT after "Review fixes and decision 30" + "Second look fixes", mapfix\v4 with
  decision 29 and the warm-ring rule): `prove_r13.py` ALL PASS (40 checks, same C1 counts 6769 / 6639 / 9 / 121),
  `validate_r13.py` (5 batches) ERRORS 0 WARNINGS 34, `art_wiring_r13.py` 0 problems.
* Catalogue: while the bench holds a test stage, the game's Assets carry round 13 as if installed. `content\r11\
  catalog_wip\make_catroot.py <dir>` copies Assets\Modules, Python, XML, the DLL and PrivateMaps to <dir> and undoes the
  stage in the copy (sbx12.unstage); `CAT_ROOT=<dir>` makes `run13.sh` and `check_r13.py` read it. `build_data.py`
  now takes DEV from its own place (identical for the game). <dir> must not contain "Horizons" (build_data skips such
  folders). `build_r13.py` reads Stage R's verdict line and `MIN_WARM_RING` from mapfix\v4.

## I. Decision 34 c: no colon in a Description (2026-12-05, late)

* Civ4 reads a Description through `getObjectText` (engine\c2c\Sources\CvInfos.cpp 116-125), which splits it into
  forms at each colon: both guide pages were titled just "Deep Time". `tools\gen_dx.py` (copy `gen_dx.py.bak_r13`):
  the titles are "Deep Time - the Ice Age and the thaw" / "Deep Time - the long seasons"; the five hints with a colon
  were reworded; `clean(s, desc=True)` now stops the run on a colon in a title or hint. It also knew no word for
  decision 30's COLOR_CYAN (held plots) and stopped - the overlay key now reads "cyan: kept dry for a city (its
  doorstep or land road)". Batch DX regenerated; validate_r13 (5 batches) ERRORS 0 WARNINGS 34.
* Other round-13 Descriptions with a colon (not mine, listed for their owners; event option buttons use
  `CvEventInfo::getDescription()`, CvDLLButtonPopup.cpp 2361/2366, so they are cut too): DT markers
  TXT_KEY_BUILDING_HZ_MARK_SEEN_* ("Remembered: ...", 8) and _EPOCH_L4/L6/L7 ("Epoch: ...", 3); DT events
  TXT_KEY_EVENT_HZ_DT_LIVING / _GENTLE / _STILL (the question's answers would read "Living", "Gentle", "Still");
  FD event TXT_KEY_EVENT_HZ_FD_T0_FOOTPRINTS_BY_LAKE_OTERO_2 ("Read the tracks: who passed, and when.").
* Proof after the DX change: `prove_r13.py` ALL PASS (39 checks = the 40 less "sandbox made": the sandbox
  C:\Users\jeffr\HorizonsStore\r13_proof_dx2 was made by hand first, because the game had rebuilt16-rc3 in use
  outside the records - sbx12 copies the live DLL, which the sandbox then could not name, so check / removal
  failed on the DLL alone (first run r13_proof_dx). The sandbox got rebuilt15b, the DLL the records name.)
* FD (lead's authority, this one line): `staging\FD\_work\gen_fd.py` line 142 "Read the tracks - who passed, and
  when."; gen_fd.py re-run (self-check OK): only that text and its row of `_work\stories_table_FD.tsv` changed (copy
  of the batch before: scratchpad, not kept). DT's 17 texts were fixed by r13-eng in gen_dt.py.
* New rule R13-COLON (ERROR) in `validate_r13.py` (copy `.bak_r13`): a ":" outside markup tags in the <Description>,
  <ShortDescription> or <Adjective> of any entry (HintInfo excepted: hints are read with getText). A colon inside
  [PARAGRAPH:1] is not judged (18 core quest events carry it; UNVERIFIED whether the engine splits there). Proof:
  a copy of FD with the old text and a literal "Literal: name" -> 2 R13-COLON errors; the staged five batches: 0.
* Rounds 1-12 as installed (read only, no fix): 116 of 6,158 name texts carry a colon outside markup - 105 event
  option buttons (AA 30, SB 21, SA 19, SR 10, AO 7 ...), 7 votes of DC ("Charter of Sol, Article 1: Freedom of
  Navigation" -> "Charter of Sol, Article 1"), 4 concept pages (DV "Destiny: the Voyage", KX x2, OG). Full list:
  `tools\r13proof\colon_r1_12.txt`.

## J. Decision 35: the names of rounds 1-12 with a colon, repaired with the round-13 install (2026-12-05, night)

Count: **120**, not 116 (the 116 of section I came from rows of `colon_r1_12.txt` cut at 230 characters: four SR quest
texts have their colon after [PARAGRAPH:1], beyond the cut). 120 keys in 20 GameText files, English only (no other
language row on any of them), each key defined once: AA 30, SB 21, SA 19, SR 14, AO 7, DC 7, OE 4, ZF 3, DF 2, KX 2,
ZD 2, AY DV EA KE OG QH QZ ZB ZE 1 each - 112 event option buttons / quest texts, 7 votes (DC), 4 concept titles
(DV, KX x2, OG).
* `tools\colon_fix.py` (new): `plan` (writes `tools\colon_fix_table.tsv` from the game as installed, read only:
  key, batch, staged source, auto / hand, old, new), `apply` / `apply --undo` (manifest `tools\colon_fix_manifest.json`:
  every row's old and new text, sha1 of every file before and after; undo refuses unless it gives the bytes from
  before), `status` (old / new count in the staged sources, the two generators, final\ and the game), `scan`.
  Rule: ": " -> " - " outside markup ([PARAGRAPH:1], [LINK=..], [NUM1:..] untouched); a bare ":" outside markup stops
  the plan. No key, Type or number changes. By hand (a plain dash would give two dashes in one title): KX "Worldwright 8
  - New worlds (Mars, the Moon, Venus)", KX "Worldwright 10 - Settings, caps and automation", OG "Orbital 3 - Districts
  (People Are the Resource)". The other 117 read well with the dash (checked by eye, all 120; e.g. "Charter of Sol,
  Article 1 - Freedom of Navigation (...)", "The Library (1 of 6) - The King's Tablets", "Trust the field and the
  granary - +1 health in every city.").
* APPLIED 2026-12-05 to the staged sources (preparation; NOT installed): the staged GameText file of the 20 batches,
  and - because the assembly regenerates OG and KX - the title literals in `tools\gen_og.py` 352 and `tools\gen_kx.py`
  293 / 327 (copies `.bak_r13`). `colon_fix.py status`: staged sources 0 old / 120 new; final\ and the game 120 old.
* Knock-on tool edits (copies `.bak_r13`): `tools\gen_sg.py` chapter_title cuts "(1 of 6):" or "(1 of 6) -" alike
  (its chapter lines stay byte-identical); `tools\gen_ag.py` 895 cuts the AY survey option at ":" or " - " (the Atlas
  page stays byte-identical). Two generated pages QUOTE the names and change with them, word for word
  (`colon_fix.QUOTES`): SG's TXT_KEY_CONCEPT_HZ_EPICS_RACES_PEDIA (the SR quest texts) and KX's
  TXT_KEY_CONCEPT_HZ_WORLDWRIGHT_OVERVIEW_PEDIA (the page titles).
* `tools\assemble.py`: 'DX' added to ASM_WRITERS (gen_dx.py is an assembly writer since round 13; without it every
  round-13 assembly printed "staging: 2 paths changed DURING the assembly" for DX and left DX's regenerated files in
  staging); a new step "no colon in a name, every staged batch (tools/validate_r13.py --colon-all)" after the
  generators, before gather - the GUARD.
* `tools\validate_r13.py`: R13-COLON now runs on EVERY batch given (not only round 13's); `--colon-all [roots]` runs
  R13-COLON alone over every staged batch (231): before the fix 120 errors (= the table), after 0.
* `tools\test_stage.py` stage code **CF**: `python tools\test_stage.py install CF` (alone or with others, e.g.
  `install DT DM FD YA DX CF`): the game's 20 installed text files get the table's new texts (bytes from
  `colon_fix.live_rewrite`, nothing else in the files), swapped with the Stage G1 machinery (originals in
  `test_stage_manifest.files\over`, put back FIRST by `remove`, sha1 + sha256 verified); `status` lists them as
  "swapped (CF)". Refused when a name in the game is neither old nor new.
* Proofs (sandboxes under C:\Users\jeffr\HorizonsStore\r13_colon; the game untouched):
  - three sandbox assemblies `--r13-acts=I,II --dll rebuilt15b`: final_a WITHOUT the fix, final_b / final_c WITH it
    (final_c after the gen_ag edit). `tools\r13proof\colon_diff.py final_a final_c`: 21 files differ - exactly the 120
    table values (old -> new, nothing else in their 20 files, nothing outside the <TEXT> blocks) + the 2 quoting pages;
    `integrate check` (sandbox): files 6769 {same 6644, CHANGE 4, new 121} without -> {same 6623, CHANGE 25, new 121}
    with (+20 text files, +SG).
  - against the LIVE game's 20 text files: `colon_diff.py <game> final_c --only-text-files`: exactly the 120 values
    + KX's overview page.
  - test_stage CF in a sandbox (sbx_ts): install CF -> 120 names in 20 files, colon_fix status "the game: 0 old, 120
    new", colon_diff game vs sandbox = exactly 120; remove -> 20 files VERIFIED byte-identical, fingerprint 0 / 0 / 0
    (6967 files); install DT DM FD YA DX CF -> 123 files + 20 swapped, remove -> fingerprint 0 / 0 / 0.
  - prove_r13.py with HZ_R13_FINAL_SRC (new option: the round-12 final to start from) = HZ\final + the fix:
    ALL PASS (39 checks; prove13\prove.out.txt) - the 20 text files are among "earlier rounds' files
    this final changes (they stay)" after every removal (A, B, B2), as Act 0's WA file.
  - the round-12 assembly (no round 13): `assemble.py --r12-acts=I,II,III --no-r13` (final_r12): exit 0, "assembly complete",
    R13-COLON 0, the real staging byte-identical before / after (stagefp: rounds 1-11 and 12 added 0, removed 0,
    changed 0); check: 6648 files {same 6626, CHANGE 22}; `colon_diff.py HZinal final_r12`: the 120 values + the 2
    quoting pages, and WA's spawn file (Act 0, staged in WA, not this fix).
* Generators that WOULD write a colon back if re-run (none is run by assemble.py; not edited - the guard catches
  them): `staging\<B>\_work\gen_<b>.py` of AA, AO, AY, DC, DF, DV, EA, KE, OE, QH, QZ, SA (also writes the "(n of 6):"
  form SB uses), SB, SR, ZB, ZD, ZE, ZF; and checkers that hold the old texts and would call the new ones wrong:
  `staging\ZF\_work\verify_zf.py`, `staging\SR\_work\test_verify_sr.py`, `staging\VP\_work\verify_vp.py` (DV's title).
* Knock-on outside the tools (not mine, reported): JK's `HzHistory.py` (staging\JK\Assets\Python\Contrib, ~line 1932)
  cuts an event choice at ": " followed by "+", "-" or a digit; Python's getDescription() is form 0
  (CvInfos.h 66), so until now it received only "Trust the field and the granary" and the cut never fired. After the
  fix it receives the whole "Trust the field and the granary - +1 health in every city." and lists it (<= 90
  characters) in the History screen. The cut would need " - " as well to keep the old look.

## K. Decision 37 (Act I stories in one-pop cities) and decision 36 (rebuilt16 registered) - 2026-12-05/06 night

* Decision 37, the lead's authority over FD for this change: `staging\FD\_work\gen_fd.py` 55 MIN_POP = 1 for every
  Act I state (was T0 1, T1 1, T2 2, T3 2, T4 3, T5 3; copy `gen_fd.py.bak_d37`). The 16 story texts of T2-T5 were
  read: none speaks of a large town (foragers, gatherers, hunters, elders, wise ones, fishers, well-diggers, watchers;
  Atlit Yam is "a village") - so none keeps 2, none moves. gen_fd.py re-run (self-check OK): only the 16
  <iMinPopulation> lines of Horizons_FD_CIV4EventTriggerInfos.xml and _work\stories_table_FD.tsv changed.
  `staging\DT\_work\gen_dt.py` re-run unchanged: only Python\Contrib\HzDeepTimeData.py changed - 16 STORY_REQ rows
  (min population 2/3 -> 1). test_dt.py: Python 3.11 0 of 504 failed; Python 2.4.1 (run_py24.ps1): 0 of 501 failed
  in 1 of 6 runs, 1 of 501 in the other 5 (out_py24.txt holds one of those) - always the timing check IDLE "decision 34 d - every per-turn handler under 3 ms"
  (storyCanDo 3.0-5.3 ms). NOT this change: an A/B with the old HzDeepTimeData.py swapped back (3 runs each,
  alternating) gave old 3.97 / 3.79 / 8.25 ms, new 3.93 / 5.27 / 4.79 ms - the PC was slower tonight than at the
  2.03 ms of the earlier pass (the old and the new data cost the same within the noise). validate_r13 DT DM FD DX YA: ERRORS 0, WARNINGS 34; --colon-all ERRORS 0; art_wiring 0
  problems; prove_r13.py (HZ_R13_FINAL_SRC = HZ\final + the colon fix): ALL PASS (40 checks),
  C:\Users\jeffr\HorizonsStore\r13_d37.
* Decision 36: `engine\dll\rebuilt16\` made from `content\r13\engine\dll\rebuilt16-rc3\` (DLL sha1 dfdc436ff5e3, PDB
  7aa14157d554; NOTE_R13.txt in the folder); `engine\dll\rebuilt16-rc3\` REMOVED (byte-identical to the content
  source and to rebuilt16 - dllswap names a DLL by sha1); `engine\dll\rebuilt16-rc1\` kept (other bytes,
  f77dcc507c44). `dllswap.py status`: "available: rebuilt16 ... dfdc436ff5e3", in use rebuilt15b.
  `verify_dll.py rebuilt16 <save copy> steps=iface`: iface PASS, exports 1302 vs 1302 (its "finally" runs `dllswap use
  rebuilt15b` - the DLL already in use; same bytes after, 6e189f3f0a7f).
