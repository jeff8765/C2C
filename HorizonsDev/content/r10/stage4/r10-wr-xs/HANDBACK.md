# Round 10 "Strata" - batches GX and GS + validate_r10.py (agent r10-wr-xs) - hand-back, written as the work goes

STATUS: DONE 2026-11-16 ~23:45 - GX and GS staged and generated, validator written; validate_r10.py GX GS: 2 ERRORS that
are only batch GW's missing Offshore Wind Farm (0 with a GW stand-in). Nothing installed.

## 0. Facts read for the job (file and line)
- Land-use conflict is SYMMETRIC: `isLandUseConflict(A,B)` = A carries what B refuses OR B carries what A refuses
  (`R10\engine\apply_patches8core2.py` 114-122). A Type that only CARRIES a mark never keeps a same-mark Type off its
  tile by itself.
- `bForceOverwrite` is generic for every info class: the module loader skips `copyNonDefaults` and replaces the old
  object (`HZ\engine\c2c\Sources\CvXMLLoadUtilitySet.cpp` 1583-1584, 1638-1643).
- The loader is Xerces with `Val_Auto` (`CvXMLLoadUtility.cpp` 61, 266) and validation errors are not fatal in a
  release DLL (64-70). Our module files carry the XDR header `xmlns="x-schema:..."`, which gives Xerces no grammar.
- Schema content model of `ImprovementInfo` (live `Assets\XML\Schema\C2C_CIV4TerrainSchema.xml`, unchanged since
  2024-08-11): ... `iUpgradeTime` after `iFeatureGrowth`, `ImprovementPillage`, `ImprovementUpgrade` after
  `BonusTypeStructs`, `bForceOverwrite` 4th; the generators write tags in that order.
- `ART_DEF_IMPROVEMENT_SOLAR_PANELS` is shared: the live Colony Solar Array uses it too
  (`Assets\Modules\Pepper2000\P2K_CIV4ImprovementInfos.xml` 3838).

## 1. Batch GX - what is made (regenerate: `python -I HZ\staging\GX\_work\gen_gx.py`)
- `R10\LAYERS_R10.tsv` **version 2** (119 rows: 22 complementary, 97 primaries with marks), written by
  `R10\stage4\r10-wr-xs\make_layers_v2.py` from `R10\LAYERS_R10.v1.tsv` (version 1, kept byte for byte) + plan
  section 8 + decision 24. Columns 1-8 unchanged in position (the plot-art generator reads them by position); four
  columns appended: `upgrade_to upgrade_time pillage_to entry` (entry GS = the solar Types GS writes).
- `staging\GX\Modules\Horizons\zDepend_Horizons_GX_CIV4ImprovementInfos.xml` - 113 sparse merge entries (layer flag,
  marks, live PropertyManipulators restated). 
- `staging\GX\Modules\Horizons\zDepend_Horizons_GX_Edges_CIV4ImprovementInfos.xml` - 3 entries that also carry the
  new edges: Sea Mill -> Offshore Wind Farm (20), Tide Mill -> Tidal Harness (20), Tidal Harness pillage -> Tide Mill.
- `staging\GX\Modules\Horizons\zDepend_Horizons_GX_CIV4UnitInfos.xml` - `BUILD_LISTENING_NODE` for SOLARSAIL_WORKER,
  MAGSAIL_WORKER, NANOWORKER (decision 24 item 9; the plan had given this to GO - GL/GW/GO's writer should NOT
  add it again; a second copy would only be united away, but it is mine now as the lead's brief says).
- `staging\GX\_work\apply_core_patch_gx.py` - the three schema tags as a core patch (check | apply | revert --root,
  `write <file>`); `staging\GX\_work\schema\C2C_CIV4TerrainSchema.xml` = live schema + the blocks (identical to
  core1's test file apart from the comment lines: diff checked).
- `staging\GX\_work\gx_report.txt` - families derived from the edges (live + new), all equal to the table's family
  column; no FAMILY SPLIT left (tide is one family now); no LOAD ORDER problem; no primary-only flag on a C row.

### How a core schema file is installed by the pack's tools
`integrate.py` copies only module / text / art / PACK_FILES files; a CORE file is changed by a batch's core-patch
script: every staged `staging\<B>\_work\apply_core_patch_*.py` that takes `--root` is found by
`integrate.core_scripts()` (`tools\integrate.py` 258-296), its `check` must exit 0 before anything is copied
(1505-1513), `apply` runs after the files are in place (1801-1806), `remove` runs `revert` (2425-2428), and
`uninstall` restores the `.pre-horizons.bak` the script wrote. `apply_core_patch_gx.py` follows AY's / TX's form:
fenced insertions after unique anchors, backup once, idempotent, byte-exact revert, refuses while the game runs, and
REFUSES when the schema already declares the tags outside its fence (the bench's Phase-B copy of core1's file):
put the live schema back before an install. Proved on a scratch copy: check, apply, apply again ("already
applied"), revert = byte-identical to the live file and backup removed; refusal on core1's copy (exit 1).
Needed in the tools (patch note, not done by me): `GX GS GL GW GO ...` in `integrate.BATCHES` (a round-10 slice),
and `art\build_art.py` the same. `_batch_file` already matches `zDepend_Horizons_GX_Edges_...` (regex
`(zDepend_)?Horizons_GX_.*\.xml`).

## 2. Batch GS - what is made (regenerate: `python -I HZ\staging\GS\_work\gen_gs.py`)
Numbers from `R10\CONTENT_R10.tsv` (rows of batch GS; the generator checks built + tech lines = the table's "every
technology" column and that every tech column of the table equals the live tree), marks of the live Types from
`LAYERS_R10.tsv` v2 (checked equal to the content table for Solar Panels and the Colony Solar Array).
- `Modules\Horizons\Horizons_GS_CIV4ImprovementInfos.xml` - Photovoltaic Park, Tandem-Cell Solar Park, Airborne Wind
  Station (new, complementary, `iAdvancedStartCost` -1, edges PV -> Tandem 30, pillage Tandem -> PV -> Solar Panels).
- `Modules\Horizons\zDepend_Horizons_GS_CIV4ImprovementInfos.xml` - `IMPROVEMENT_SOLAR_PANELS` FULL `bForceOverwrite`
  entry (built from the live entry tag by tag; changed: 0/14/12, 15 terrains, `bRequiresFlatlands` dropped,
  `iPillageGold` 40, `iUpgradeTime` 20 + edge to the PV park, own art define, the three layer tags; the six live tech
  lines restated unchanged, the generator refuses if the table's lines differ); `IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY` FULL
  `bForceOverwrite` entry (see 2.1); `IMPROVEMENT_COLONY_SOLAR_ARRAY` sparse merge (own art define A4, complementary,
  carries SOLAR, refuses CROPLAND PASTURE WOODLAND PRESERVE WATER_SURFACE; yields / build / builders live; it has no
  PropertyManipulators).
- `Modules\Horizons\Horizons_GS_CIV4BuildInfos.xml` - BUILD_HZ_PHOTOVOLTAIC_PARK 1600 / 90, BUILD_HZ_TANDEM_SOLAR_PARK
  2200 / 200 (both with the live BUILD_SOLAR_PANELS `FeatureStructs` block verbatim: 35 entries, 32 with bRemove 1),
  BUILD_HZ_AIRBORNE_WIND 1200 / 60 (no FeatureStructs: removes no feature). No ObsoleteTech, no HotKey.
- `Modules\Horizons\zDepend_Horizons_GS_CIV4BuildInfos.xml` - BUILD_SOLAR_PANELS FULL entry, iTime 1200, iCost 40.
- `Modules\Horizons\zDepend_Horizons_GS_CIV4UnitInfos.xml` - the three builds for UNIT_CLONES, UNIT_HZ_ROBOTIC_WORK_CREW,
  UNIT_WORKER_ANDROID, UNIT_WORKER_MODERN (= the live carriers of BUILD_VERTICAL_FARM, read; none has a tag a merge
  loses; FormationType restated).
- `Modules\Horizons\Horizons_GS_CIV4ArtDefines_Improvement.xml` - five NEW art defines `ART_DEF_IMPROVEMENT_HZ_SOLAR_PANELS`,
  `_HZ_PHOTOVOLTAIC_PARK`, `_HZ_TANDEM_SOLAR_PARK`, `_HZ_COLONY_SOLAR_ARRAY`, `_HZ_AIRBORNE_WIND` (new defines, because
  the live `ART_DEF_IMPROVEMENT_SOLAR_PANELS` is shared by the Colony Solar Array; the live define is left alone).
- `XML\GameText\Modules\Horizons\Horizons_GS_CIV4GameText.xml` - 9 keys: name, first pedia line (the table's
  `pedia`), "Build a/an [LINK]name[\LINK]" for the three new Types (the round-9 per-batch form; GU may rewrite the
  pedia texts IN `gen_gs.py`'s source table or override them - no other key of a live Type is touched).
- `_work\gs_report.txt` - checks, stand-ins, the arithmetic below.

### 2.1 The Solar Fuel Array (decision 24 item 4) - numbers and arithmetic
Marks: carries SOLAR + INDUSTRY and **also refuses SOLAR**: the conflict test is symmetric (carried & refused, either
way: `apply_patches8core2.py` 122) and no rung refuses SOLAR, so a SOLAR mark alone would NOT keep the ladder off
its tile. Refusing it is the smaller change (the rungs keep their marks; the Rectenna refuses SOLAR anyway).
Numbers (in `gen_gs.py` `SFA_RETUNE`; **please add them to `CONTENT_R10.tsv` as a GS row** - the table has no row
for the SFA): when built 0/11/2 -> **0/36/18**; Weather Control (146) 0/1/1 -> **0/2/2**; everything else live
(Artificial Photosynthesis, column 138; DESERT DUNES SALT_FLATS BARREN, hills too; air pollution -3 near; build
2500 / 250; art). Energy = production + commerce, improvement alone (`gs_report.txt`):

| column | best rung + Wind Turbine | SFA + Wind Turbine | ratio |
|---|---|---|---|
| 138 (SFA arrives) | Tandem 0/32/28 = 60 + 0/8/7 = 15 -> 75 | 0/36/18 = 54 + 15 -> 69 | 0.920 |
| 146 (every technology) | 0/34/30 = 64 + 0/9/9 = 18 -> 82 | 0/38/20 = 58 + 18 -> 76 | 0.927 |

Within 10 percent at both columns, a little below on purpose: the SFA is the PRIMARY, so its tile keeps a second
complementary place free (turbine + Airborne Wind / Pumpjack / Carbon Capture), which the rung tile does not.
Worker value at 138: SFA 396 against the Tandem park's 424. Live it was 13 -> 15 energy.

### 2.2 The ladder against the turbine (same report; = plan 3.3)
95: 26 vs 13 (2.00); 108: 40 vs 13 (3.08); 114: 42 vs 13 (3.23); 127: 54 vs 13 (4.15); 129: 57 vs 15; 132: 60 vs 15
(4.00); 146: 64 vs 18 (3.56). The turbine's numbers are READ from the live entry.

### 2.3 Art and buttons
Model names agreed through the plan's ids (I could not message the model makers; `gen_gs.py` `MODEL` is one line per
Type if they choose otherwise): A1 `hz_impr_solar_panels`, A2 `hz_impr_photovoltaic_park`, A3
`hz_impr_tandem_solar_park`, A4 `hz_impr_colony_solar_array` (r10-art-a), E8 `hz_impr_airborne_wind` (r10-art-e),
delivered as `staging\GS\Assets\art\Terrain\Horizons\<name>\<name>.nif` (the round-9 BR form). The art define then
reads `Art/Terrain/Horizons/<name>/<name>.nif`, fScale 1.0 - re-run `gen_gs.py` after delivery. Until then all five
are STAND-INS (`gs_report.txt`): solar -> the live Solar Panels model `Art/Structures/Improvements/Solar/soltown.nif`
(1.0), airborne wind -> the live Wind Turbine `windmill_mod.nif` + `.kfm` (1.3). Buttons used: the live
`Art/electricity/Art/solarvoltplant.dds` (solar) and `Art/Interface/Buttons/Builds/BuildWindgenerator.dds` (wind).
Painted buttons owed (later job, `PAINTED_BUTTONS = True` then): `hz_impr_solar_panels`, `hz_impr_photovoltaic_park`,
`hz_impr_tandem_solar_park`, `hz_impr_colony_solar_array`, `hz_impr_airborne_wind`. The plot-art file draws a
complementary Type with its art define's NIF (`make_layer_lsystem.py` docstring item 3; the live
`CIV4PlotLSystem.xml` has no solar entry), so the new defines are what the proxies will show.

## 3. The validator `R10\stage4\r10-wr-xs\validate_r10.py` (read-only)
`python -I validate_r10.py [staging dirs]` (default GX GS GL GW GO; missing ones skipped; `--pairs` lists the plots).
Model = live improvements in module load order + the staged files in Horizons-folder order, with the loader's
bForceOverwrite / merge rules. C1 edge targets exist and are complementary (ERROR); C2 every legal same-home pair of
different families (no mark between them, places overlap) against plan section 2's accepted list - WARN for a pair
on plain plots that the plan does not list, INFO for accepted pairs and for "rare" pairs that need a feature,
resource or river; C3 marks are the 16 (ERROR); C4 a new build removes features only where `build_extra` says so
(ERROR; the reverse WARN). Extra: well-formed XML, every TECH_ / TERRAIN_ / FEATURE_ / BONUS_ / IMPROVEMENT_ /
BUILD_ / UNIT_ / ROUTE_ / PROPERTY_ name resolves (ERROR), text keys (WARN), family column vs derived (WARN).
Proved on fixtures in the scratchpad: a bad mark, a complementary -> primary edge, a feature-removing build the table
says removes none, an unknown tech: all 4 ERRORs caught; an inn + mast pair on hills: the WARN.

**Results (2026-11-16 ~23:40):**
- `python -I validate_r10.py GX GS` -> **ERRORS: 2, WARNINGS: 0**: both are the Sea Mill's edge to
  `IMPROVEMENT_HZ_OFFSHORE_WIND_FARM`, which batch GW has not staged yet (C1 + REF). With a stand-in GW fixture
  holding that Type as complementary: **ERRORS 0, WARNINGS 0**. 25 complementary Types; 9 legal same-home pairs:
  4 accepted (Airborne Wind + each lookout, NW), 5 rare INFO (the two dig sites with each other and with the
  Watermill / Hydro Dam, CN: only on ruins, relics, fossil beds or tar pits by a river).
- `GL`, `GW`, `GO`: GL held only `_work` files at the time of the run, GW / GO did not exist. Predicted from the
  table when GL lands: **Wayside Inn + Broadcast Mast (NW) on hills is a legal common pair the plan does not list**
  (inn refuses MINING INDUSTRY PRESERVE, mast refuses AIRSPACE; neither carries what the other refuses).

## 4. What may go in under the old DLL `rebuilt7g`, and what must wait for `rebuilt8`
Basis: rebuilt7g reads none of the three tags (they are not in its `CvImprovementInfo::read`; it asks for tags by name,
so an unread tag is skipped). The "validating loader rejects unknown tags" premise: the parser is Xerces with
`Val_Auto` and non-fatal validation in a release DLL (`CvXMLLoadUtility.cpp` 61-77, 266); our module files carry
the XDR header `xmlns="x-schema:..."`, which gives Xerces no grammar, so they are not validated at all (memory
`c2c-xml-validation-gotchas`: only files with `xsi:schemaLocation`, the text files, are). I did not prove that in a
game; the safe order stays "schema with or before the tags" (core1 paper says UNVERIFIED how loudly).

| file | under rebuilt7g | why |
|---|---|---|
| `GX\_work\apply_core_patch_gx.py` (the schema lines) | **harmless** | only optional elements added; no file needs them under 7g |
| `GX\...\zDepend_Horizons_GX_CIV4ImprovementInfos.xml` | **harmless (inert)** | Type + restated PropertyManipulators (the merge would otherwise drop them) + three tags 7g never reads: every live Type stays exactly as it is. With the schema patch |
| `GX\...\zDepend_Horizons_GX_Edges_CIV4ImprovementInfos.xml` | **WAIT** | needs batch GW (Offshore Wind Farm, else an unresolved type); and under 7g the Tide Mill would grow into the Tidal Harness as a PRIMARY (a play change) |
| `GX\...\zDepend_Horizons_GX_CIV4UnitInfos.xml` | **WAIT** | under 7g the Listening Node is a primary: its build would replace a habitat |
| every GS file | **WAIT** | under 7g the retuned Solar Panels (0/14/12 on 15 terrains, hills too), both new rungs and the Airborne Wind Station would be PRIMARIES that replace mines and farms, and the Solar Fuel Array would quadruple. The art-define and text files alone are harmless but useless |

## 5. Where I left the plan or the table, and why
1. **Solar Fuel Array refuses SOLAR** as well as carrying it (decision 24 item 4 says "carries"; carrying alone
   would not keep the ladder off: the test is symmetric). Its numbers are not in `CONTENT_R10.tsv`: please add a GS
   row (0/36/18; Weather Control 0/2/2) - they live in `gen_gs.py` `SFA_RETUNE` until then.
2. The SFA keeps its INDUSTRY mark (plan section 8) beside SOLAR (decision 24): so Apiary, shrine, inn, hedges,
   Terraces and pivot refuse it too.
3. Five **new art defines** instead of changing `ART_DEF_IMPROVEMENT_SOLAR_PANELS` (shared with the Colony Solar
   Array, so A1 and A4 could not both be shown otherwise). The Colony array's merge entry therefore also sets its
   `ArtDefineTag`.
4. Solar Panels builders: the table names 7 incl. UNIT_STEAMPUNK_WORKER; the live game has 6 carriers of
   BUILD_SOLAR_PANELS - the Steampunk worker lives in `Modules\Alt_Timelines\Steampunk`, which the module list does
   not load. Nothing written for builders (live, unchanged). GL's "T7" sets have the same 6 in a running game.
5. Solar Panels keeps its live `iAdvancedStartCost` 35 (the full entry restates every live tag; complementary Types
   cost -1 in advanced start anyway, decision 13 G10). New Types -1.
6. The Listening Node's build is in GX (the lead's brief, decision 24 item 9), not GO (plan section 5.3).
7. GX is split in three files so that the inert part can be told apart (section 4).
8. LAYERS v2 homes use the plan's CN / CW / CE.

## 6. Patch notes for shared tools (not edited by me)
- `R10\engine\gfx\make_layer_lsystem.py` (r10-eng-probe): `HOME` / `DEFAULT_SCALE` know only `NE NW C BAND`; on
  LAYERS v2 it stops with "unknown home 'CN'". Add `'CN': (0, 4)` (= old C), `'CW': (-4, 0)`, `'CE': (4, 0)` (low
  compact, scale as C); `OVERRIDE['GROUNDWATER_WELL']` translates the well to the north (-3.3, 0.6): move it to CW.
  Until then run it with `--table=<R10>\LAYERS_R10.v1.tsv`. It will also draw the Listening Node now (NW).
- `R10\engine\core2\make_layer_merge.py`: its default table is now v2; it writes every row incl. the three GS rows
  and ignores the edge columns - it remains a TEST generator; the batch generator is `staging\GX\_work\gen_gx.py`.
- `tools\integrate.py` / `art\build_art.py`: a round-10 slice in `BATCHES` (GX GS GL GW GO GU GK ...); nothing else -
  `core_scripts()` finds `apply_core_patch_gx.py` by itself, `_batch_file` matches the GX file names.

## 7. What a game test must look at (rebuilt8, GX + GS + GW installed, schema patched)
1. Load without an XML error; `Xml_MissingTypes.log` without HZ_OFFSHORE_WIND_FARM / PHOTOVOLTAIC / TANDEM / AIRBORNE.
2. Python: `gc.getImprovementInfo(SOLAR_PANELS)`: secondary, marks SOLAR / 5 refused, upgrade PV park 20,
   `isRequiresFlatlands()` False, yields 0/14/12; Solar Fuel Array 0/36/18, carries SOLAR INDUSTRY, refuses SOLAR,
   air pollution -3 still there; Sea Mill, Tide Mill, Harness edges; Listening Node secondary; the four PV/Tandem/
   Airborne builds on WORKER_MODERN / CLONES / ANDROID / ROBOTIC_WORK_CREW, BUILD_LISTENING_NODE on the space workers.
3. Rules: rung 1 refused on a Farm tile and beside an SFA; rung 1 on a desert hill with a mine and a turbine; a
   worked rung-1 tile grows into the PV park 20 turns after Renewable Energy; a worker builds the Tandem park over
   rung 1 ("replaces, same family"); solar on a forest tile clears the forest (and is refused when a Lumberjack
   primary needs it - decision 24 item 2 guard); Airborne Wind beside a Hybrid Forest removes nothing.
4. Pictures: the five stand-in models at the BAND / NW homes (soltown.nif shrunk), then the real ones.
5. Measures M1 (plan 6) before the install; the SFA tile against Tandem + turbine in a late desert city.

## 8. What I could not do
- No game run, no DLL (by the rules). The x-schema / no-validation reading is from source + memory, not from a game.
- GL / GW / GO were not staged when the validator ran; it must be run again when they are (`python -I
  R10\stage4\r10-wr-xs\validate_r10.py`).
- No painted buttons, no models (later jobs, listed in 2.3).

## 9. Update 2026-11-17: the finished solar models are staged in GS
- `gen_gs.py` `stage_models()` (round 9's `_r9_pack.py copy` form): for every Type of `MODEL` whose
  `HZ\art3d\out\r10\<name>\` holds the combined NIF and the three pieces `_sw / _s / _se`, it copies those four NIFs +
  the texture they name into `staging\GS\Assets\art\Terrain\Horizons\<name>\` (only when the bytes differ) and
  verifies the COPIES (byte comparison, `nifkit.verify`, `texkit.verify_dds`). Staged: A1 `hz_impr_solar_panels`
  (792 / 264 x 3 tris), A2 `hz_impr_photovoltaic_park` (830 / 280, 280, 270), A3 `hz_impr_tandem_solar_park`
  (828 / 270, 288, 270), A4 `hz_impr_colony_solar_array` (936 / 312 x 3), each 256 x 256 DXT1: 20 files. No path is
  already in the game's `Assets\art\Terrain\Horizons`. A re-run copies 0 files.
- The four art defines now read `Art/Terrain/Horizons/<name>/<name>.nif`, fScale 1.0, no KFM. The Airborne Wind
  Station (E8, not delivered) stays on the Wind Turbine stand-in; it switches by itself once its four NIFs exist.
- The pieces are named by nothing in GS: the plot-art generator must emit three leaves per Type (r10-art-a's
  hand-back section 3); until it does, the combined model would be drawn shrunk at 0.45 at `0,-4` (their warning).
- Validators: `validate_r10.py` (all five staged batches GX GS GL GW GO): **ERRORS 0, WARNINGS 7** after one fix
  (open-space terrains are never hills: 5 false WARNs gone). The 7 are real same-home pairs plan section 2 does
  not list: Groundwater Well + Centre Pivot (CW, barren / desert), Broadcast Mast + Wayside Inn (NW, hills),
  Carbon Capture + Seismic Survey (CE, any land), Wayside Inn + each of the four lookouts (NW; human-only towers).
  `GX GS` alone: 2 errors, the Sea Mill edge to GW's type (expected). `tools\validate_r9.py staging\GX staging\GS`:
  **433 ERRORS, 1 WARN, all of one kind**: the round-9 validator knows no live use of `bSecondaryLayer`,
  `LandUseMarks`, `RefusedLandUseMarks`, the 16 `LANDUSE_*` names or `bForceOverwrite` on improvements / builds
  (the loader reads it for every class, `CvXMLLoadUtilitySet.cpp` 1583); the WARN is `_work\schema\...` (not a
  game file, gather does not take `_work`). It needs a round-10 rule set (patch note); no other finding.

## 10. Update 2026-11-17: texts
- Solar Panels' full entry now names `TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA` (text in batch GU); the live key
  stays with the Colony Solar Array, which shares it.
- "Wind Turbine": no GS / GX text names the turbine at all (GS's nine keys are the two parks and the Airborne Wind
  Station); the generated XML comments already say "Wind Turbine". Nothing else to change.
- `validate_r10.py GX GS GL GW GO GU`: ERRORS 0, WARNINGS 7 (the seven same-home pairs of section 9). Without GU the
  run also warns that the new pedia key has no text.

## 11. Update 2026-11-17: the Airborne Wind Station's model
- E8 `hz_impr_airborne_wind` (one model, 628 tris, 256 DXT5; no band pieces: `PIECES_OF` in `gen_gs.py`) copied into
  `staging\GS\Assets\art\Terrain\Horizons\hz_impr_airborne_wind\` (.nif + .dds), copies verified. Its art define now
  reads that NIF, fScale 1.0, no KFM (the turbine's animation file is gone). No stand-in model left in GS.
- Its painted button `hz_impr_airborne_wind_button.dds` exists in `art3d\out\r10` but is NOT used: buttons still the
  live ones until the button job (`PAINTED_BUTTONS`), where it can be taken.
- `validate_r10.py GX GS GL GW GO GU`: ERRORS 0, WARNINGS 7 (unchanged: the seven same-home pairs).

## 12. Update 2026-11-17: the dig-site models staged in GX (decision 27, R10_TOOLS.md section 3)
- `gen_gx.py` `stage_models()` copies r10-art-e's E1 `hz_impr_archaeological_site` (344 tris) and E2
  `hz_impr_fossil_dig_site` (360 tris), NIF + its 256 x 256 texture each, into `staging\GX\Assets\art\Terrain\Horizons\
  <name>\` = the paths `R10\engine\gfx\layer_models.tsv` names (checked by the generator); copies verified. The two live
  art defines stay (ForestPreserve.nif): the models reach the game through the plot-art file only. No such path is in the
  game today. GX is their home by the tools' rule (live Types without a content batch; the edges / tags batch).
- Validators: `content\r10\stage4\r10-wr-xs\validate_r10.py GX GS GL GW GO GU` ERRORS 0, WARNINGS 7; `tools\validate_r10.py
  staging\GX ... staging\GK` part A 0 / 0, part B 0 / 7, total ERRORS 0, WARNINGS 7 (the seven same-home pairs).
- Dry gather (R10_TOOLS.md gives only the clone + sandbox dry run; I used `HZ_FINAL_ROOT=<scratchpad>\final_dry python
  tools\integrate.py gather`, which writes only into that folder and a temp copy of the Python): exit 0, 822 files;
  round-10 delivered art 41 files, no round-9 path; 3D kit 140 models / 168 textures, 0 problems; plot-art file
  generated, 45 Types drawn, 0 skipped, 53 models named, 23 pack models - "all in final/" (the dig sites among them).
  HZ\final and the game were not touched; the scratch final was deleted afterwards.

## 13. Update 2026-11-17: the Tandem park cut (decision 38) and the new models (decision 37)
- `CONTENT_R10.tsv` Tandem-Cell Solar Park: **was 0/30/24 when built, 0/34/30 with every technology; now 0/26/20 and
  0/30/26** (the three tech lines and rungs 1-2 unchanged; worker value 384 -> 328). The Solar Fuel Array FOLLOWS:
  after the cut it would have stood at 1.03 of Tandem + turbine (69 vs 67 at column 138, 76 vs 74 at 146), above the
  ladder although its tile keeps a complementary place free, and against M1's direction. Cut the same way (-4 / -4):
  **0/36/18 -> 0/32/14 when built, 0/34/16 with every technology** (Weather Control line 0/2/2 unchanged): 61 vs 67 =
  0.910 at 138, 68 vs 74 = 0.919 at 146. `gen_gs.py` now reads the SFA's numbers from its table row (the
  `SFA_RETUNE` constant is gone). Plan section 3.4 still quotes the old 0/36/18 and 92.0 / 92.7 (the table wins).
- Models re-copied / added through the generators' copy check: GS A1 / A3 / A4 deeper pieces (1,056 / 1,044 / 1,248
  tris), A2 re-copied (same tris, new bytes); GX `hz_impr_wind_turbine` (90 tris) and `hz_impr_groundwater_well` (196),
  128 x 128 each, at the paths of r10-art-a's section 0.3 (live Types MODERN_WINDMILL, GROUNDWATER_WELL -> GX). The
  `hz_impr_offshore_turbine` is NOT in GX: Sea Mill's row names it too, but GW owns and stages the model (its Offshore Wind Farm; staged there already).
- Validators: mine (GX GS GL GW GO GU) 0 / 7; `tools\validate_r10.py` all eight batches: part A 0 / 0, part B 0 / 7.
- Dry gather (`HZ_FINAL_ROOT=<scratchpad>\final_dry python tools\integrate.py gather`, nothing live written; scratch
  deleted): **exit 0**, 828 files; round-10 delivered art 47 files, no round-9 path; 3D kit 143 models / 171 textures,
  0 problems; plot-art file 45 Types drawn, 0 skipped, 52 models named, 26 pack models - all in final/. The Sea Mill's
  row is served by GW's staged `hz_impr_offshore_turbine` (same path; gather takes it once): GX ships no second copy
  (one path from two batches would only be a duplicate).
